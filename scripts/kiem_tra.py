"""kiem_tra  <thu_muc_viec> -> bao loi quy tac dung. LOI phai sua, NHAC thi can nhac. Ma thoat 1 neu con LOI."""
import sys,os
from chung import *
D=viec(sys.argv[1]);P=doc(D,'du_an.json');E=[];C=[];dai=P['dai'];ten=lambda b:"'"+' / '.join(l['x'] for l in b['dong'])+"'"
CANH={'tram','the','cuaso','nen','danhso','danhsach','sosanh','conso'};SFX={'vut','quet','cham','bat','dap'}
for c in P['canh']:
    if c.get('ten') not in CANH:E.append(f"cảnh {c['id']}: không có loại '{c.get('ten')}', chỉ có {', '.join(sorted(CANH))}");continue
    if c['ten'] in('tram','the','cuaso'):
        f=os.path.join(D,'..',os.path.expanduser(c.get('f','')))
        if not c.get('f') or not os.path.exists(f):E.append(f"cảnh {c['id']} ({c['ten']}): không thấy file '{c.get('f','')}'")
        elif not LA_ANH.search(f) and do(f)['dai']<c.get('in',0)+c['d']-.1:E.append(f"cảnh {c['id']}: video trám ngắn hơn cảnh ({do(f)['dai']:.1f}s, cần {c.get('in',0)+c['d']:.1f}s)")
    if c['d']<.4:E.append(f"cảnh {c['id']} @{c['t']:.2f} chỉ dài {c['d']:.2f}s")
for a,b in zip(P['canh'],P['canh'][1:]):
    if a['t']+a['d']>b['t']+.02:E.append(f"hai cảnh chồng nhau @{b['t']:.2f}")
for s in P['sfx']:
    if s['k'] not in SFX:E.append(f"sfx '{s['k']}' không có, chỉ có {', '.join(sorted(SFX))}")
T=P['tu']
for b in P['chu']:
    K=[l for l in b['dong'] if l['c']=='khoa']
    if b['loai']=='chong':
        if len(b['dong'])>3:E.append(f"{ten(b)} có {len(b['dong'])} dòng, tối đa 3")
        for l in K:
            if len(l['x'].split())>3:E.append(f"từ khoá '{l['x']}' {len(l['x'].split())} từ, tối đa 3")
        if len(K)>1:C.append(f"{ten(b)} có {len(K)} từ khoá, mỗi cụm nên có 1")
    if b['d']<.45:E.append(f"{ten(b)} @{b['t']:.2f} chỉ hiện {b['d']:.2f}s, không kịp đọc")
    elif b['d']-max(l['t'] for l in b['dong'])<.4:C.append(f"{ten(b)}: dòng cuối chỉ đứng {b['d']-max(l['t'] for l in b['dong']):.2f}s")
    if b['loai']=='chong' and b['lop']!='sau' and not 230<=b['y']<=1640:C.append(f"{ten(b)} y={b['y']} dễ bị giao diện TikTok/Reels che (nên trong 250-1570)")
    for l in b['dong']:                                  # chu ghi tro toi mot tu thi tu dau dong nen la tu do
        if 'n' in l and l['n']<len(T):
            tre=b['t']+l['t']-T[l['n']]['t']
            if tre>.1:E.append(f"'{l['x']}' vào trễ {tre:.2f}s so với lời")
            v=[chuan(w['w']) for w in T[max(0,l['n']-1):l['n']+4]]
            if not b.get('som') and not any(chuan(w) in v for w in l['x'].split()):C.append(f"'{l['x']}' không giống từ đang nói ({' '.join(v)}), kiểm lại số từ")
moc=sorted({0,dai}|{m['t'] for m in P['canhquay']}|{x for c in P['canh'] for x in(c['t'],c['t']+c['d'])}|{b['t']+l['t'] for b in P['chu'] for l in b['dong']})
for a,b in zip(moc,moc[1:]):
    if b-a>2.5:E.append(f"{a:.2f}-{b:.2f}: {b-a:.1f}s không có gì mới (chữ, cảnh hay cú máy)")
if not any(b['t']+b['dong'][0]['t']<.6 for b in P['chu']):E.append('nửa giây đầu chưa có chữ')
mau={b['mau'].replace('-dam','') for b in P['chu']}-{'trang','toi'}
if len(mau)>2:E.append('dùng '+str(len(mau))+' màu nhấn: '+', '.join(sorted(mau))+'. Tối đa 2, tốt nhất 1')
elif len(mau)==2:C.append('đang dùng 2 màu nhấn ('+', '.join(sorted(mau))+'), chỉ nên khi hai màu đại diện hai phía')
che=[c for c in P['canh'] if c['ten']!='the'];p=0
for c in che+[dict(t=dai,d=0)]:
    if c['t']-p>11:C.append(f"mặt người nói một mình {p:.1f}-{c['t']:.1f} ({c['t']-p:.0f}s), nên chèn cảnh")
    p=c['t']+c['d']
if len(P['chop'])>max(1,round(dai/60*5)):C.append(f"{len(P['chop'])} chớp sáng trong {dai:.0f}s là nhiều")
print('\n'.join(['LOI  '+e for e in E]+['NHAC '+c for c in C]) or 'Đạt');sys.exit(bool(E))
