"""xuat  <thu_muc_viec> [--khung 0.5,2.1,7 | --tung_cum] [--ra file] [--luong N]
Khong co --khung : xuat ca video ra xuat/<ten>.mp4
--khung          : chi ve anh tinh tai cac giay do, ghep thanh bang (xem nhanh truoc khi xuat)
--tung_cum       : moi cum chu mot anh luc da hien du chu"""
import argparse,math,os,re,subprocess,sys
import cv2,numpy as np
from chung import *
from hinh import *
import tieng
a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawTextHelpFormatter);a.add_argument('viec');a.add_argument('--khung');a.add_argument('--tung_cum',action='store_true');a.add_argument('--ra');a.add_argument('--luong',type=int,default=max(1,(os.cpu_count() or 2)//2));a.add_argument('--phan',help=argparse.SUPPRESS);a=a.parse_args()
D=viec(a.viec);P=doc(D,'du_an.json');N=F(P['dai']);os.makedirs(D+'/xuat',exist_ok=True);X=lambda k:f'{D}/xuat/_phan{k}.mp4'
if a.khung or a.tung_cum:
    T=[float(x) for x in a.khung.split(',')] if a.khung else [min(b['t']+b['d']-.25,b['t']+max(l['t'] for l in b['dong'])+.45) for b in P['chu']];s=Nguon(D,P);L=[]
    with trang(P) as g:
        for t in T:
            n=min(N-1,max(0,F(t)));f=cv2.imdecode(np.frombuffer(khung(g,n,s.hinh(n)),np.uint8),1);w=1080 if len(T)==1 else 300;f=cv2.resize(f,(w,w*16//9),interpolation=cv2.INTER_AREA);cv2.putText(f,f'{t:.2f}',(6,20),0,.55,(0,0,0),3);cv2.putText(f,f'{t:.2f}',(6,20),0,.55,(0,255,255),1);L.append(f)
    s.dong();c=min(6,len(L));o=0
    for i in range(0,len(L),24):
        q=L[i:i+24];q+=[np.zeros_like(L[0])]*(-len(q)%c);o+=1;f=a.ra or f"{D}/xuat/{'cum' if a.tung_cum else 'xem'}_{o:02d}.jpg";cv2.imwrite(f,np.vstack([np.hstack(q[j:j+c]) for j in range(0,len(q),c)]),[1,90]);print(f)
elif a.phan:
    k,n=map(int,a.phan.split('/'));u,v=N*k//n,N*(k+1)//n;s=Nguon(D,P)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','fast','-crf','17','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',X(k)],stdin=subprocess.PIPE)
    with trang(P) as g:
        for i in range(u,v):
            p.stdin.write(khung(g,i,s.hinh(i)))
            if k==0 and (i-u)%150==0:print(f'{100*(i-u)//(v-u)}%',flush=True)
    p.stdin.close();s.dong();sys.exit(p.wait())
else:
    n=max(1,min(a.luong,math.ceil(N/60)));Q=[subprocess.Popen([sys.executable,__file__,D,'--phan',f'{k}/{n}']) for k in range(n)]
    if any([q.wait() for q in Q]):raise SystemExit('Xuất hình bị lỗi, xem thông báo phía trên')
    i,p=tieng.tron(D,P,D+'/xuat/tieng.wav');o=a.ra or f"{D}/xuat/{re.sub(r'[^\w -]','',P['ten']).strip() or 'video'}.mp4";l=D+'/xuat/_ds.txt';open(l,'w').write(''.join(f"file '_phan{k}.mp4'\n" for k in range(n)))
    chay(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i',l,'-i',D+'/xuat/tieng.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',o])
    for k in range(n):os.remove(X(k))
    os.remove(l);print(f"Xong: {o}\n{do(o)['dai']:.1f}s, {i:.1f} LUFS, đỉnh {p:.1f} dBFS")
