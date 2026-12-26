"""tieng.py: tron tieng. Giong giu nguyen chat, chi nang am luong va chan dinh. SFX tu tong hop nen khong vuong ban quyen."""
import os
import numpy as np,soundfile as sf
from chung import *
R=48000;MUC={'vut':.16,'quet':.24,'cham':.30,'bat':.5,'dap':.42}
def sfx():
    from scipy.signal import butter,sosfilt
    g=np.random.default_rng(3);bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=R,output='sos'),x);T=lambda d:np.arange(int(d*R))/R
    def vut(d=.34,a=500,b=5000,m=.5):
        n=g.standard_normal(int(d*R));t=T(d)/d;k=np.zeros_like(n)
        for i in range(8):f=a*(b/a)**(i/7);k+=bp(n,f*.7,min(f*1.4,20000))*np.exp(-((t-(i+1)/10)/.13)**2)
        return m*k/np.abs(k).max()*np.sin(np.pi*t)**.7
    S={'vut':vut(),'quet':vut(.55,250,7000,.6)};t=T(.10);S['cham']=.20*np.sin(2*np.pi*(1500-3500*t)*t)*np.exp(-t*55)+.05*bp(g.standard_normal(len(t)),3000,9000)*np.exp(-t*90)
    t=T(.16);S['bat']=.34*np.sin(2*np.pi*(420+2600*t)*t)*np.exp(-t*26);t=T(.7);S['dap']=.75*np.sin(2*np.pi*(48*t+(75/18)*(1-np.exp(-18*t))))*np.exp(-t*7)+.18*bp(g.standard_normal(len(t)),200,2500)*np.exp(-t*30)
    for x in S.values():x[-200:]*=np.linspace(1,0,200)
    return S
def tron(D,P,ra,muc=-14.5):
    v,r=sf.read(D+'/loi_cat.wav',dtype='float32',always_2d=True);N=int(P['dai']*R)+1;m=np.zeros((N,2),np.float32);i,_=lufs(D+'/loi_cat.wav');n=min(N,len(v));m[:n]=v[:n]*10**((-16-i)/20);S=sfx()
    for e in P['sfx']:s=(S[e['k']]*MUC[e['k']])[:,None];q=int(e['t']*R);k=min(len(s),N-q);m[q:q+k]+=s[:k].astype(np.float32)
    if P.get('nhac'):
        a=P['nhac'];f=os.path.join(D,'..',os.path.expanduser(a['f']))
        if not os.path.exists(f):raise SystemExit(f'Không thấy nhạc {f}')
        t=D+'/nhac.wav';chay(['ffmpeg','-nostdin','-v','error','-y','-stream_loop','-1','-ss',str(a.get('in',0)),'-i',f,'-t',str(P['dai']),'-ac','2','-ar',str(R),t]);b,_=sf.read(t,dtype='float32',always_2d=True);j,_=lufs(t);b=b[:N]*10**((-16+a.get('db',-20)-j)/20);w=min(len(b),int(1.2*R));b[-w:]*=np.linspace(1,0,w)[:,None];m[:len(b)]+=b
    t=D+'/tron.wav';sf.write(t,m,R,'FLOAT');i,_=lufs(t);chay(['ffmpeg','-nostdin','-v','error','-y','-i',t,'-af',f'volume={muc-i:.2f}dB,alimiter=limit=0.84:attack=4:release=80:level=0','-c:a','pcm_s16le','-ar',str(R),ra]);os.remove(t);return lufs(ra)
