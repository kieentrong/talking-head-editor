"""ra_premiere  <thu_muc_viec> [--chu mogrt|lop] [--duong_dan /duong/dan/tren/may/dung]
Ra thu muc premiere/ gom timeline.xml (File > Import trong Premiere, Resolve cung mo duoc) va cac lop da ve.
  --chu mogrt : chu la .mogrt go sua duoc, can MCP chay ExtendScript trong Premiere de chay chen_chu.jsx sau khi import XML (mac dinh)
  --chu lop   : chu la video nen trong suot, chi can import XML, muon doi chu thi sua kich_ban.json roi ra lai
--duong_dan   : khi thu muc du an tren may dung nam o cho khac voi may dang chay lenh nay"""
import argparse,base64,json,os,shutil,subprocess,sys
from chung import *
from hinh import *
import tieng
a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawTextHelpFormatter);a.add_argument('viec');a.add_argument('--chu',default='mogrt',choices=['mogrt','lop']);a.add_argument('--duong_dan');a=a.parse_args()
D=viec(a.viec);P=doc(D,'du_an.json');N=doc(D,'nguon.json');GD=os.path.dirname(D);MAC=(a.duong_dan or GD).rstrip('/');O=D+'/premiere';os.makedirs(O+'/lop',exist_ok=True);R='_talking_head/premiere/lop/'
I=[];VT=[];g30=lambda n:n/FPS;ngoai={k:os.path.relpath(v['f'],GD) for k,v in N.items()}
for k,v in ngoai.items():
    if v.startswith('..'):raise SystemExit(f'Clip {k} nằm ngoài thư mục dự án. Chép vào {GD} rồi chạy lại từ "chuan_bi" để timeline trỏ đúng file.')
def z(m,t):p=max(0,min(1,(t-m['t'])/m['d']));e=1-(1-p)**4 if m['kieu']=='lui' else p;u,v=max(1,m['z0']),max(1,m['z1']);return u+(v-u)*e
def may(u,v,nen):                                        # khoa phong hinh cua mot khuc [u,v) khung; nen = ti le de hinh vua khung
    m=next(m for m in reversed(P['canhquay']) if F(m['t'])<=u);K=5 if m['kieu']=='lui' else 2;q=min(max(1,m['z0']),max(1,m['z1']))-1
    y=max(-H/2*q,min(H/2*q,m['y']));x=max(-W/2*q,min(W/2*q,m['x']))
    return [[round((v-u)/FPS*(i/(K-1))**1.7 if K>2 else (v-u)/FPS*i,4),round(z(m,(u+(v-u)*((i/(K-1))**1.7 if K>2 else i))/FPS)*100*nen,2)] for i in range(K)],x,y
moc=sorted({F(m['t']) for m in P['canhquay']})
for i,d in enumerate(P['doan']):
    u=F(d['t']);v=F(P['doan'][i+1]['t']) if i+1<len(P['doan']) else F(P['dai']);C=[u]+[m for m in moc if u<m<v]+[v];n=N[d['clip']];nen=max(W/n['w'],H/n['h']);lech=-(n['w']*nen-W)/2*n.get('x',0)
    for s,t in zip(C,C[1:]):
        if t<=s:continue
        K,x,y=may(s,t,nen);I.append(dict(f=ngoai[d['clip']],tl=g30(s),dur=g30(t-s),**{'in':(F(d['i'])+s-u)/FPS},v=1,sck=K))
        if x or y or lech:VT.append([1,g30(s),round(.5+(x+lech*K[0][1]/100/nen)/W,5),round(.5+y/H,5)])
    I.append(dict(f='_talking_head/premiere/giong.wav',tl=g30(u),dur=g30(v-u),**{'in':g30(u)},a=1,fi=.0,fo=.0))
i,_=lufs(D+'/loi_cat.wav');chay(['ffmpeg','-nostdin','-v','error','-y','-i',D+'/loi_cat.wav','-af',f'volume={-15.5-i:.2f}dB,alimiter=limit=0.89:attack=4:release=80:level=0','-ar','48000','-c:a','pcm_s16le',O+'/giong.wav'])
import numpy as np,soundfile as sf
S=tieng.sfx();het={2:0,3:0,4:0}
for k in {s['k'] for s in P['sfx']}:sf.write(f'{O}/lop/sfx_{k}.wav',np.repeat(S[k][:,None],2,1),48000)
for s in P['sfx']:
    d=int(len(S[s['k']])/48000*FPS)/FPS;t=g30(F(s['t']));l=next((l for l in het if het[l]<=t+1e-6),4);d=min(d,P['dai']-t)
    if d>.03:het[l]=t+d;I.append(dict(f=f"{R}sfx_{s['k']}.wav",tl=t,dur=d,**{'in':0},a=l,db=round(20*np.log10(tieng.MUC[s['k']]),1),fi=.0,fo=.034))
if P.get('nhac'):
    m=P['nhac'];f=os.path.relpath(os.path.join(GD,os.path.expanduser(m['f'])),GD);dn=do(os.path.join(GD,f))['dai'];I.append(dict(f=f,tl=0,dur=min(P['dai'],dn-m.get('in',0)),**{'in':m.get('in',0)},a=5,db=m.get('db',-20),fi=.1,fo=1.2))
def ong(f,alpha):
    c='-c:v png -pix_fmt rgba' if alpha else '-vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -preset fast -crf 15 -g 15 -colorspace bt709 -color_primaries bt709 -color_trc bt709'
    return subprocess.Popen(f"ffmpeg -v error -y -f image2pipe -c:v {'png' if alpha else 'mjpeg'} -r {FPS} -i - {c}".split()+[f],stdin=subprocess.PIPE)
def ve(g,ten,u,v,alpha,hinh,**o):
    f=f"{O}/lop/{ten}.{'mov' if alpha else 'mp4'}";p=ong(f,alpha)
    for n in range(u,v):p.stdin.write(khung(g,n,hinh(n),**o,**({'trong':True} if alpha else {})))
    p.stdin.close()
    if p.wait():raise SystemExit('Lỗi khi ghi '+f)
    return R+os.path.basename(f)
Q=Nguon(D,P);MG=[]
with trang(P) as g:
    for c in P['canh']:
        u,v=F(c['t']),F(c['t']+c['d']);noi=c['ten']=='the';f=ve(g,f"canh_{c['id']}_{c['ten']}",u,v,noi,lambda n:Q.hinh(n,False),chi='canh');I.append(dict(f=f,tl=g30(u),dur=g30(v-u),**{'in':0},v=2))
    for k in P['chop']:                                   # chop sang: ve tren nen den, dat che do Screen
        u=max(0,F(k['t'])-5);v=min(F(P['dai']),F(k['t'])+9);p=ong(f"{O}/lop/chop_{k['id']}.mov",True)
        for n in range(u,v):p.stdin.write(base64.b64decode(g.evaluate("([t,k])=>{x.setTransform(1,0,0,1,0,0);x.clearRect(0,0,1080,1920);x.globalAlpha=1;VE.chop(x,t-k);return c.toDataURL('image/png')}",[n/FPS+1e-4,k['t']]).split(',')[1]))
        p.stdin.close();p.wait();I.append(dict(f=R+f"chop_{k['id']}.mov",tl=g30(u),dur=g30(v-u),**{'in':0},v=8))
    # lop nguoi da tach, chi o doan co chu sau dau
    cat=sorted({F(d['t']) for d in P['doan']}|set(moc))
    for b in P['chu']:
        if b['lop']!='sau':continue
        u,v=F(b['t']),F(b['t']+b['d']);C=[u]+[m for m in cat if u<m<v]+[v]
        for s,t in zip(C,C[1:]):
            k,i0=anh_xa(P,s);f=f"nguoi_{b['id']}_{s}.mov";p=ong(f'{O}/lop/{f}',True)
            for n in range(s,t):
                h=Q.hinh(n)
                if 'nguoi' not in h:raise SystemExit('Có chữ sau đầu nhưng chưa tách người. Chạy "tach_nguoi" trước.')
                p.stdin.write(base64.b64decode(h['nguoi'].split(',')[1]))
            p.stdin.close();p.wait();K,x,y=may(s,t,1);I.append(dict(f=R+f,tl=g30(s),dur=g30(t-s),**{'in':0},v=5,sck=K))
            if x or y:VT.append([5,g30(s),round(.5+x/W,5),round(.5+y/H,5)])
    BC=g.evaluate('boCuc()')
    if a.chu=='lop':
        het={6:0,7:0}
        for b in P['chu']:
            u,v=F(b['t']),min(F(P['dai']),F(b['t']+b['d'])+1);l=4 if b['lop']=='sau' else next((l for l in het if het[l]<=u),7)
            if l!=4:het[l]=v
            I.append(dict(f=ve(g,'chu_'+b['id'],u,v,True,lambda n:{},chi=b['id']),tl=g30(u),dur=g30(v-u),**{'in':0},v=l))
Q.dong()
if a.chu=='mogrt':
    het={6:0,7:0}
    for b,q in zip(P['chu'],BC):
        t,d=g30(F(b['t'])),g30(F(b['t']+b['d'])-F(b['t']));ra=round(d-.2,3);m=q['m'];co=lambda s,c:min(100,round(s/c*50,1));l=4 if b['lop']=='sau' else next((l for l in het if het[l]<=F(b['t'])),7)
        if l!=4:het[l]=F(b['t']+b['d'])
        dan='#2A1A12' if b.get('maudan')=='toi' else '#FAFAFA';X=b['dong'];kh=[x for x in X if x['c']=='khoa']
        if b['loai']=='nhan':T=['TH08_VienNhan',[['Chữ',X[0]['x']],['Ra (giây)',ra],['Vị trí',[b['x'],b['y']]],['Cỡ (50 = 100%)',co(b['s'],50)],['Màu nền',m['sau']]]]
        elif b['loai']=='cong':T=['TH04_ChuCong',[['Câu',X[0]['x']],['Vị trí',[b['x'],b['y']]],['Bán kính (x10 px)',min(100,b['r']/10)],['Cỡ (50 = 100%)',co(b['s'],66)],['Ra (giây)',ra],['Màu chữ',m['nen']]]]
        elif not kh:T=['TH02_Sub_TungTu',[['Câu',' '.join(x['x'] for x in X)],['Vị trí',[b['x'],round(b['y']+q['L'][0]['y'])]],['Cỡ (50 = 100%)',co(q['L'][0]['s'],50)],['Ra (giây)',ra],['Màu chữ',dan]]]
        else:
            i=X.index(kh[0]);e=q['L'][i];tr=X[i-1] if i else None;du=next((x for x in X[i+1:] if x['c']=='dan'),None);roi=b['vao']=='roi'
            T=['TH01D_ChongChu_RoiTungChu' if roi else {'dam':'TH01C_ChongChu_InterTight','tron':'TH01A_ChongChu_LeagueSpartan'}.get(b.get('font'),'TH01B_ChongChu_Playfair'),[['Dòng 1 (nhỏ)',tr['x'] if tr else ' '],['Dòng 2 (từ khoá)',' '.join(x['x'] for x in kh)],['Dòng 3 (nhỏ)',du['x'] if du else ' '],['Dòng 1 vào (giây)',tr['t'] if tr else 0],['Dòng 2 vào (giây)',kh[0]['t']],['Dòng 3 vào (giây)',du['t'] if du else 0],['Ra (giây)',ra],['Vị trí',[round(b['x']+e['px']+e['w']/2),round(b['y']+e['y'])]],['Cỡ (50 = 100%)',co(e['s'],190)],['Màu từ khoá',m['nen']],['Màu sáng',m['hi']],['Màu sâu',m['sau']],['Màu quầng',m['quang']],['Màu chữ nhỏ',dan],['Mờ chân chữ (px)',55 if du else 0]]+([] if roi else [['Kiểu vào (0-1-2)',{'phong':1,'truot':2}.get(b['vao'],0)]])]
        MG.append([T[0],t,d,l,T[1],0])
    js=open(GOC+'/scripts/chen_chu_mau.jsx',encoding='utf-8').read().replace('/*VIEC*/',',\n'.join(json.dumps(x) for x in MG)).replace('/*VITRI*/',json.dumps(VT)).replace('/*W*/',str(W)).replace('/*H*/',str(H)).replace('__MG__',MAC+'/_talking_head/premiere/mogrt')
    open(O+'/chen_chu.jsx','w',encoding='utf-8').write(js);shutil.copytree(GOC+'/assets/mogrt',O+'/mogrt',dirs_exist_ok=True)
ghi(dict(root=GD,mac=MAC,name=P['ten'],fps=[FPS,1],w=W,h=H,items=I,markers=[]),O,'edl.json')
print(chay([sys.executable,GOC+'/scripts/gen_xml.py',O+'/edl.json',O+'/timeline.xml']).stdout.strip());shutil.copytree(GOC+'/assets/fonts',O+'/fonts',dirs_exist_ok=True)
print(f'''Xong: {O}
1. Cài các font trong premiere/fonts.
2. Premiere: File > Import > timeline.xml, mở sequence "{P['ten']}".'''+(f'''
3. Thêm track cho đủ V8, rồi chạy chen_chu.jsx qua MCP Premiere ({len(MG)} cụm chữ). Kết quả phải là "khong loi".''' if a.chu=='mogrt' else '''
3. Chữ đã nằm sẵn trên V4, V6, V7.''')+'''
Track: V1 mặt người, V2 cảnh, V4 chữ sau đầu, V5 người đã tách, V6-V7 chữ, V8 chớp sáng. A1 thoại, A2-A4 SFX, A5 nhạc.''')
