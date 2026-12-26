"""bang_kiem  <thu_muc_viec> [video.mp4]
Hai bang tu kiem ban da xuat: kiem_moi_giay_XX.jpg (1 khung/giay) va kiem_vet_cat_XX.jpg (moi vet cat 1 hang, 8 khung quanh do)."""
import glob,os,sys
import cv2,numpy as np
from chung import *
D=viec(sys.argv[1]);P=doc(D,'du_an.json');v=sys.argv[2] if len(sys.argv)>2 else max(glob.glob(D+'/xuat/*.mp4'),key=os.path.getmtime,default=None)
if not v:raise SystemExit('Chưa có video, chạy "xuat" trước')
c=cv2.VideoCapture(v);N=int(c.get(7));w,h=180,320
def lay(n):
    n=max(0,min(N-1,n));c.set(1,n);ok,f=c.read();t=cv2.resize(f,(w,h),interpolation=3) if ok else np.zeros((h,w,3),np.uint8);s=f'{n/FPS:.2f}'
    cv2.putText(t,s,(4,16),0,.48,(0,0,0),3);cv2.putText(t,s,(4,16),0,.48,(0,255,255),1);return t
def luu(R,p):m=max(map(len,R));cv2.imwrite(p,np.vstack([np.hstack(r+[np.zeros((h,w,3),np.uint8)]*(m-len(r))) for r in R]),[1,88]);print(p)
T=[lay(round((i+.5)*FPS)) for i in range(max(1,N//FPS))];R=[T[i:i+10] for i in range(0,len(T),10)]
for i in range(0,len(R),4):luu(R[i:i+4],f'{D}/xuat/kiem_moi_giay_{i//4+1:02d}.jpg')
cat=sorted({F(x) for x in [m['t'] for m in P['canhquay']]+[d['t'] for d in P['doan']]+[t for k in P['canh'] for t in(k['t'],k['t']+k['d'])] if .05<x<P['dai']-.05});R=[[lay(n+d) for d in(-9,-6,-3,-1,0,1,3,6)] for n in cat]
for i in range(0,len(R),6):luu(R[i:i+6],f'{D}/xuat/kiem_vet_cat_{i//6+1:02d}.jpg')
