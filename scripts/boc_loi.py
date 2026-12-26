"""boc_loi  <thu_muc_viec> [--may tu_dong|whisper|zipformer] [--ngon_ngu vi] [--model large-v3-turbo] [--so]
Boc loi tung tu cho moi clip -> nguon/<ma>.loi.json
  whisper   : faster-whisper, nhieu ngon ngu, co dau cau
  zipformer : sherpa-onnx, chi tieng Viet, nhe va nhanh, khong co dau cau
--so : nghe lai ban DA CAT roi so voi loi mong doi, de bat cho bi cut chu."""
import argparse,difflib,os,tarfile,urllib.request
import numpy as np,soundfile as sf
from chung import *
def mono(f):
    x,r=sf.read(f,dtype='float32',always_2d=True)
    x=x[:,0]
    if r!=16000:from scipy.signal import resample_poly;x,r=resample_poly(x,16000,r).astype(np.float32),16000
    return x,r                    # lay 1 kenh: hai kenh dien thoai hay lech pha, cong lai la mat tieng
class Zip:
    TEN='sherpa-onnx-zipformer-vi-2025-04-20'
    def __init__(s):
        import sherpa_onnx as S
        d=os.path.join(KHO,s.TEN)
        if not os.path.exists(d+'/tokens.txt'):
            os.makedirs(KHO,exist_ok=True);u=f'https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/{s.TEN}.tar.bz2';print('Tải model tiếng Việt lần đầu...',flush=True);t=os.path.join(KHO,'tai.tar.bz2');urllib.request.urlretrieve(u,t)
            with tarfile.open(t) as z:z.extractall(KHO,filter='data')
            os.remove(t)
        g=lambda k:next(os.path.join(d,f) for f in sorted(os.listdir(d)) if f.startswith(k) and f.endswith('.onnx') and 'int8' not in f)
        s.r=S.OfflineRecognizer.from_transducer(g('encoder'),g('decoder'),g('joiner'),d+'/tokens.txt',num_threads=os.cpu_count() or 2,decoding_method='modified_beam_search')
    def nghe(s,x,r):
        # cat khuc toi da ~14s tai cho lang nhat, nghe tung khuc
        h=r//50;e=np.sqrt(np.convolve(x**2,np.ones(h)/h,'same'))[::h] if len(x)>h else np.zeros(1);W_=[];a=0;n=len(x)
        while a<n:
            b=min(n,a+14*r)
            if b<n:u,v=(a+7*r)//h,b//h;b=(u+int(np.argmin(e[u:v])))*h
            t=s.r.create_stream();t.accept_waveform(r,np.pad(x[a:b],int(.3*r)));s.r.decode_stream(t);q=t.result;T=[]
            for w,m in zip(q.tokens,q.timestamps):
                m=max(0,a/r+m-.3+.08)            # may nay bao som khoang 0,1 giay
                if w.startswith((' ','▁')) or not T:T.append([w.strip(' ▁'),m])
                else:T[-1][0]+=w
            for i,(w,m) in enumerate(T):
                if w:W_.append(dict(w=w.lower(),start=round(m,3),end=round(min(T[i+1][1] if i+1<len(T) else b/r,m+.45),3)))
            a=b
        return W_
class Whi:
    def __init__(s,m,ng):from faster_whisper import WhisperModel;s.ng=ng;s.m=WhisperModel(m,device='auto',compute_type='auto',download_root=os.path.join(KHO,'whisper'))
    def nghe(s,x,r):
        g,_=s.m.transcribe(x,language=None if s.ng=='tu_dong' else s.ng,word_timestamps=True,vad_filter=True,condition_on_previous_text=False)
        return [dict(w=w.word.strip(),start=round(w.start,3),end=round(w.end,3)) for k in g for w in (k.words or []) if w.word.strip()]
def chon(may,ng,model):
    if may=='zipformer':return Zip()
    try:
        return Whi(model,ng)
    except Exception as e:
        if may=='whisper' or ng!='vi':raise SystemExit(f'Không mở được faster-whisper ({type(e).__name__}: {str(e)[:200]})')
        print('Không dùng được whisper, chuyển sang zipformer tiếng Việt');return Zip()
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawTextHelpFormatter);a.add_argument('viec');a.add_argument('--may',default='tu_dong',choices=['tu_dong','whisper','zipformer']);a.add_argument('--ngon_ngu',default='vi');a.add_argument('--model',default='large-v3-turbo');a.add_argument('--so',action='store_true');a=a.parse_args()
    D=viec(a.viec);m=chon(a.may,a.ngon_ngu,a.model)
    if a.so:
        C=doc(D,'cat.json');A=[w['w'] for w in C['tu']];x,r=mono(D+'/loi_cat.wav');B=[w['w'] for w in m.nghe(x,r)];s=difflib.SequenceMatcher(None,[chuan(w) for w in A],[chuan(w) for w in B],autojunk=False);n=0
        for k,i,j,u,v in s.get_opcodes():
            if k!='equal':n+=1;print(f"{C['tu'][min(i,len(A)-1)]['t']:6.2f}s  từ {i}-{max(i,j-1)}  chờ: {' '.join(A[i:j]) or '(không)'}  |  nghe: {' '.join(B[u:v]) or '(mất)'}")
        print(f'{n} chỗ lệch, giống {s.ratio()*100:.0f}%. Mất chữ ở đầu hoặc cuối câu là cắt quá sát: nới bằng "cat --dem".')
    else:
        for k in doc(D,'nguon.json'):
            x,r=mono(f'{D}/nguon/{k}.wav');t=m.nghe(x,r);ghi(dict(clip=k,tu=t),D,'nguon',k+'.loi.json');print(f'== {k}: {len(t)} từ');L=[]
            for i,w in enumerate(t):
                if L and (w['start']-t[i-1]['end']>.45 or len(L)>=16):print(f"[{t[i-len(L)]['start']:7.2f}] "+' '.join(L));L=[]
                L.append(w['w'])
            if L:print(f"[{t[len(t)-len(L)]['start']:7.2f}] "+' '.join(L))
