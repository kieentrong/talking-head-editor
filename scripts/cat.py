"""cat  <thu_muc_viec> [--bo A:3.20-4.55 B:0-1.2 ...] [--thu_tu B A] [--nghi 0.28] [--dem 0.09]
Bo cac doan ghi trong --bo (cho vap, noi lai) va khoang lang dai hon --nghi giay. Diem cat tu bat vao cho lang gan nhat theo muc am,
khong tin moc cua may boc loi (hay lech 0,1-0,3 giay). Ra cat.json va loi_cat.wav, in loi kem so thu tu tung tu."""
import argparse,re
import numpy as np,soundfile as sf
from chung import *
a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawTextHelpFormatter);a.add_argument('viec');a.add_argument('--bo',nargs='*',default=[]);a.add_argument('--thu_tu',nargs='*');a.add_argument('--nghi',type=float,default=.28);a.add_argument('--dem',type=float,default=.09);a=a.parse_args()
D=viec(a.viec);N=doc(D,'nguon.json');BO={}
for b in a.bo:
    m=re.fullmatch(r'(\w+):([\d.]+)-([\d.]+)',b)
    if not m or m[1] not in N or float(m[3])<=float(m[2]):raise SystemExit(f'--bo sai: {b} (mẫu A:3.2-4.55, mã clip có: {", ".join(N)})')
    BO.setdefault(m[1],[]).append((float(m[2]),float(m[3])))
doan=[];tu=[];tl=0;ra=[];q=lambda t:round(t*FPS)/FPS
for k in a.thu_tu or list(N):
    if k not in N:raise SystemExit(f'Không có clip {k}')
    x,r=sf.read(f'{D}/nguon/{k}.wav',dtype='float32',always_2d=True);W_=doc(D,'nguon',k+'.loi.json')['tu'];h=r//100;n=min(len(x)//h,int(N[k]['dai']*100))
    e=20*np.log10(np.sqrt((x[:n*h]**2).mean(1).reshape(n,h).mean(1))+1e-6);e=np.convolve(np.pad(e,1,'edge'),np.ones(3)/3,'valid');nen=np.percentile(e,8);dinh=np.percentile(e,92);ng=nen+min(9,max(3,(dinh-nen)*.35));noi_=e>ng
    if dinh-nen<15:print(f'LƯU Ý {k}: tiếng nền cao (giọng chỉ hơn nền {dinh-nen:.0f} dB), nên nghe kỹ các điểm cắt')
    gan=lambda t:(lambda u,v:(u+int(np.argmin(e[u:v])))/100 if v>u else t)(max(0,int((t-.15)*100)),min(n,int((t+.15)*100)))
    giu=noi_.copy()
    for u,v in BO.get(k,[]):giu[int(gan(u)*100):int(gan(v)*100) if v<N[k]['dai']-.2 else n]=False
    bo=np.zeros(n,bool)
    for u,v in BO.get(k,[]):bo[int(gan(u)*100):int(gan(v)*100) if v<N[k]['dai']-.2 else n]=True
    # cac khuc co tieng, noi lai neu khoang lang ngan
    P=[];i=0
    while i<n:
        if giu[i]:
            j=i
            while j<n and giu[j]:j+=1
            if P and i/100-P[-1][1]<a.nghi and not bo[int(P[-1][1]*100):i].any():P[-1][1]=j/100
            else:P.append([i/100,j/100])
            i=j
        else:i+=1
    P=[p for p in P if p[1]-p[0]>=.12]
    # moi tu thuoc ve khuc co tieng gan no nhat
    THUOC={}
    for w in W_:
        g=w['start']+min(.12,(w['end']-w['start'])/2)
        if not P or bo[min(n-1,int(g*100))]:continue
        i=min(range(len(P)),key=lambda i:max(P[i][0]-g,g-P[i][1],0))
        if i+1<len(P) and g-P[i][1]>.15 and P[i+1][0]-g<.6:i+=1         # roi vao khoang lang thi la tu mo dau khuc sau
        if g<P[i][0]-.6 or g>P[i][1]+.6:i=next((j for j,p in enumerate(P) if p[0]>g),i)   # may boc loi hay ghi tu dau cau roi som vao khoang lang dai
        THUOC.setdefault(i,[]).append(w)
    for i,(u,v) in enumerate(P):
        lo=P[i-1][1] if i else 0;hi=P[i+1][0] if i+1<len(P) else n/100
        u2=max(u-a.dem,(lo+u)/2 if i else 0);v2=min(v+a.dem+.04,(v+hi)/2 if i+1<len(P) else hi)
        if bo[int(u2*100):int(u*100)].any():u2=u
        if bo[int(v*100):int(v2*100)].any():v2=v
        s,t=q(u2),min(q(v2),int(N[k]['dai']*FPS)/FPS)
        if t-s<.1 or i not in THUOC:continue                      # khong co loi thi la tieng dong, bo
        for w in THUOC[i]:tu.append(dict(w=w['w'],t=round(tl+min(max(u-s,w['start']-s),t-s-.05),3)))
        doan.append(dict(id=f'd{len(doan)+1}',clip=k,i=round(s,4),d=round(t-s,4),t=round(tl,4)));tl+=t-s
        y=x[int(s*r):int(t*r)].copy();f=int(.006*r);y[:f]*=np.linspace(0,1,f)[:,None];y[-f:]*=np.linspace(1,0,f)[:,None];ra.append((doan[-1]['t'],y))
if not doan:raise SystemExit('Không còn đoạn nào có lời')
tu.sort(key=lambda w:w['t']);O=np.zeros((int(tl*r)+1,2),np.float32)
for t,y in ra:o=int(round(t*r));y=y[:len(O)-o];O[o:o+len(y)]+=y
sf.write(D+'/loi_cat.wav',O,r);ghi(dict(doan=doan,tu=tu,dai=round(tl,4)),D,'cat.json')
print(f"{sum(N[k]['dai'] for k in N):.1f}s -> {tl:.1f}s, {len(doan)} đoạn. Mỗi dòng: giây | đoạn | số.từ")
for d in doan:
    L=[f"{i}.{w['w']}" for i,w in enumerate(tu) if d['t']-1e-3<=w['t']<d['t']+d['d']-1e-3];print(f"{d['t']:6.2f} | {d['id']:>4} {d['clip']} {d['i']:.2f}-{d['i']+d['d']:.2f} | {' '.join(L)}")
