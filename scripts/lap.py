"""lap  <thu_muc_viec>
Doc kich_ban.json (Claude viet, tro toi so thu tu tu trong cat.json) -> du_an.json (moi thu da doi ra giay). Xem references/kich-ban.md."""
import sys
from chung import *
D=viec(sys.argv[1]);K=doc(D,'kich_ban.json');C=doc(D,'cat.json');T=C['tu'];dai=C['dai'];DO=C['doan'];q=lambda t:round(round(t*FPS)/FPS,4);loi=[]
def giay(o,ten):
    """'tu': [dau, cuoi] theo so tu, hoac 't' + 'd' theo giay. Tra ve (bat dau, ket thuc)"""
    if 'tu' in o and o.get('ten')!='conso' or 'tu_loi' in o:
        v=o.get('tu_loi',o.get('tu'));a,b=(v if isinstance(v,list) else (v,v))
        if not(isinstance(a,int) and isinstance(b,int) and 0<=a<=b<len(T)):raise SystemExit(f'{ten}: số từ {v} không hợp lệ (0-{len(T)-1})')
        def dau(i):                                                 # tu dau doan: lay dung vet cat
            d=next(x for x in reversed(DO) if x['t']<=T[i]['t']+1e-3);s=T[i]['t']-.03;return d['t'] if s-d['t']<.2 else s
        return max(0,dau(a)),(dau(b+1) if b+1<len(T) else dai)
    if 't' in o:return o['t'],o['t']+o.get('d',1.5)
    raise SystemExit(f'{ten}: thiếu "tu_loi" hoặc "t"')
chu=[]
for i,o in enumerate(K.get('chu',[])):
    a,b=giay(o,f'chu[{i}]');b=min(dai,b+o.get('them',0));B=dict(id=f'c{i+1}',loai=o.get('loai','chong'),t=q(a),x=o.get('x',540),mau=o.get('mau',K.get('mau','cam')),vao=o.get('vao','mo'),lop=o.get('lop','truoc'))
    B['s']=o.get('s',{'nhan':50,'cong':66}.get(B['loai'],190));B['y']=o.get('y',{'nhan':1450,'cong':640}.get(B['loai'],300 if B['lop']=='sau' else 1260))
    if o.get('nen_sang'):B['mau']+='' if B['mau'].endswith('-dam') or B['mau']=='toi' else '-dam';B['mau']='toi' if B['mau']=='trang-dam' else B['mau'];B['maudan']='toi'
    for k in('r','font','sang','mo','xoay','maudan','som'):
        if k in o:B[k]=o[k]
    if B['loai']=='cong':B.setdefault('r',430)
    G=[]
    for n,l in enumerate(o['dong'] if isinstance(o['dong'],list) else [o['dong']]):
        l=[l] if isinstance(l,str) else l;x=l[0];c=l[1] if len(l)>1 else('khoa' if B['loai']!='chong' or len(o['dong'])==1 else 'dan')
        if c not in('dan','khoa'):raise SystemExit(f'chu[{i}] dòng {n+1}: loại dòng phải là "dan" hoặc "khoa"')
        if len(l)>2 and not(isinstance(l[2],int) and 0<=l[2]<len(T)):raise SystemExit(f'chu[{i}] dòng {n+1}: số từ {l[2]} không hợp lệ')
        if len(l)>2 and T[l[2]]['t']-.03<B['t']-.1:raise SystemExit(f'chu[{i}] dòng {n+1} "{x}": từ {l[2]} nằm trước lúc cụm bắt đầu, sửa tu_loi hoặc số từ')
        g=dict(x=x,c=c,t=round(max(0,T[l[2]]['t']-.03-B['t']),3) if len(l)>2 else (0 if not G else G[-1]['t']+.12))
        if len(l)>2:g['n']=l[2]
        G.append(g)
    B['dong']=G;B['d']=q(b)-B['t'];chu.append(B)
chu.sort(key=lambda b:b['t'])
# hai cum cung lop, gan cung cho thi cum truoc phai tat truoc khi cum sau vao
for i,u in enumerate(chu):
    for v in chu[i+1:]:
        if u['loai']==v['loai']=='chong' and abs(u['y']-v['y'])<420 and v['t']<u['t']+u['d']-1e-4:u['d']=v['t']-u['t']
    u['d']=round(u['d'],4)
canh=[]
for i,o in enumerate(K.get('canh',[])):
    a,b=giay(o,f'canh[{i}]');c={k:v for k,v in o.items() if k not in('tu_loi','t','d')}
    if o.get('ten')!='conso':c.pop('tu',None)
    c.update(id=f's{i+1}',t=q(a),d=round(q(b)-q(a),4));canh.append(c)
    if 'dong' in c and c['ten']=='danhsach':c['dong']=[(lambda l:dict(x=l[0],**({'t':round(max(0,T[l[1]]['t']-.03-c['t']),3)} if len(l)>1 else {})))([l] if isinstance(l,str) else l) for l in c['dong']]
canh.sort(key=lambda c:c['t'])
may=[]
for i,o in enumerate(K.get('may',[])):
    a,_=giay(o,f'may[{i}]');may.append(dict(t=q(a),z0=o.get('z0',1),z1=o.get('z1',1.06),x=o.get('x',0),y=o.get('y',0),kieu=o.get('kieu','')))
if K.get('may_tu_dong',True):                                      # moi vet cat nhay deu doi co canh de khong giat
    if not any(m['t']<.05 for m in may):may.append(dict(t=0,z0=1.22,z1=1.02,x=0,y=0,kieu='lui'))
    lon=False;che=[c for c in canh if c['ten']!='the']
    for t in sorted({v['t'] for v in DO[1:]}|{c['t']+c['d'] for c in che}):          # het canh do hoa, quay lai mat nguoi cung doi co
        if t>dai-.3 or any(abs(m['t']-t)<.6 for m in may) or any(c['t']-.05<=t<c['t']+c['d']-.05 for c in che):continue
        tr=max((m for m in may if m['t']<=t),key=lambda m:m['t']);lon=(tr['z0']+tr['z1'])/2<1.09
        may.append(dict(t=q(t),z0=1.18 if lon else 1.0,z1=1.13 if lon else 1.05,x=0,y=0,kieu=''))
may.sort(key=lambda m:m['t'])
for u,v in zip(may,may[1:]+[dict(t=dai)]):u['d']=round(v['t']-u['t'],4)
may=[m for m in may if m['d']>.03];chop=[]
for i,o in enumerate(K.get('chop',[])):
    o={'tu_loi':o} if isinstance(o,int) else o;chop.append(dict(id=f'k{i+1}',t=q(giay(o,f'chop[{i}]')[0])))
sfx=[]
if K.get('sfx','tu_dong')=='tu_dong':
    for c in canh:sfx.append((c['t']-.12,'vut'))
    for k in chop:sfx.append((k['t']-.3,'quet'))
    for b in chu:
        m=next((l for l in b['dong'] if l['c']=='khoa'),None)
        if m:sfx.append((b['t']+m['t']-.02,'bat' if b['loai']!='chong' else 'dap' if b['lop']=='sau' or b['s']>=260 else 'cham'))
elif K['sfx']:sfx=[tuple(s) for s in K['sfx']]
P=dict(ten=K.get('ten','Talking head'),mau=K.get('mau','cam'),w=W,h=H,fps=FPS,dai=dai,doan=DO,canhquay=may,canh=canh,chu=chu,chop=chop,sfx=[dict(t=round(max(0,t),3),k=k) for t,k in sorted(sfx)],nhac=K.get('nhac'),tu=T)
ghi(P,D,'du_an.json');print(f"du_an.json: {dai:.1f}s, {len(chu)} cụm chữ, {len(canh)} cảnh, {len(may)} cú máy, {len(chop)} chớp, {len(sfx)} sfx")
