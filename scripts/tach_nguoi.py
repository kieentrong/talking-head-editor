"""tach_nguoi  <thu_muc_viec> [--model resnet50|mobilenetv3]
Tach nguoi bang RobustVideoMatting, CHI o nhung doan co chu nam sau dau ("lop": "sau"). Ra mat_na/<clip>_<khung>.png."""
import argparse,os,urllib.request
import numpy as np,cv2
from chung import *
from hinh import Doc,anh_xa
a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawTextHelpFormatter);a.add_argument('viec');a.add_argument('--model',default='resnet50',choices=['resnet50','mobilenetv3']);a=a.parse_args()
D=viec(a.viec);P=doc(D,'du_an.json');M={}
for b in P['chu']:
    if b['lop']=='sau':
        for n in range(max(0,F(b['t'])-1),min(F(P['dai']),F(b['t']+b['d'])+1)):c,i=anh_xa(P,n);M.setdefault(c,set()).add(i)
if not M:raise SystemExit('Không có chữ sau đầu, không cần tách người.')
f=f'{KHO}/rvm_{a.model}_fp32.onnx'
if not os.path.exists(f):os.makedirs(KHO,exist_ok=True);print('Tải model tách người lần đầu...',flush=True);urllib.request.urlretrieve(f'https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_{a.model}_fp32.onnx',f+'.tai');os.replace(f+'.tai',f)
import onnxruntime as o
s=o.InferenceSession(f,providers=['CPUExecutionProvider']);os.makedirs(D+'/mat_na',exist_ok=True);tong=0;ty=np.array([.3],np.float32)
for c,I in M.items():
    I=sorted(i for i in I if not os.path.exists(f'{D}/mat_na/{c}_{i:06d}.png'));R=[]
    for i in I:
        if R and i-R[-1][1]<=12:R[-1][1]=i
        else:R.append([i,i])
    v=Doc(f'{D}/nguon/{c}.mp4')
    for u,w in R:
        r=[np.zeros((1,1,1,1),np.float32)]*4
        for i in range(max(0,u-8),w+1):                       # 8 khung chay da cho mang nho
            x=v.lay(i);_,al,*r=s.run(None,dict(src=(x.transpose(2,0,1)[None]/np.float32(255)),r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=ty))
            if i>=u:cv2.imwrite(f'{D}/mat_na/{c}_{i:06d}.png',(al[0,0]*255).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1]);tong+=1
print(f'Đã tách {tong} khung, {sum(map(len,M.values()))} khung cần dùng')
