"""hinh.py: doc khung hinh, mo trinh duyet an va ve khung."""
import base64,contextlib,http.server,os,shutil,subprocess,threading
import cv2,numpy as np
from chung import *
class Doc:
    """doc khung RGB theo so khung. Doc tien thi nhanh, nhay xa thi tua lai."""
    def __init__(s,f,w=W,h=H,vf='',dau=0):s.f,s.w,s.h,s.vf,s.dau=f,w,h,vf,dau;s.p=None;s.n=-1;s.cuoi=None
    def mo(s,i):
        s.dong();s.p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-ss',f'{max(0,s.dau+(i-.5)/FPS):.5f}','-i',s.f,'-an','-vf',(s.vf or f'fps={FPS}')+f',scale={s.w}:{s.h}:in_color_matrix=bt709','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,bufsize=1<<22);s.n=i-1
    def lay(s,i):
        if s.p is None or i<s.n or i>s.n+45:s.mo(i)
        while s.n<i:
            b=s.p.stdout.read(s.w*s.h*3)
            if len(b)<s.w*s.h*3:
                if s.cuoi is None:raise SystemExit(f'Không đọc được khung {i} của {s.f}')
                break
            s.cuoi=np.frombuffer(b,np.uint8).reshape(s.h,s.w,3);s.n+=1
        return s.cuoi
    def dong(s):
        if s.p:s.p.kill();s.p.stdout.close();s.p.wait();s.p=None
def anh_xa(P,n):
    """khung timeline n -> (ma clip, khung cua clip)"""
    d=next(d for d in reversed(P['doan']) if F(d['t'])<=n);return d['clip'],F(d['i'])+n-F(d['t'])
url=lambda a,k='.jpg',q=94:f"data:image/{'png' if k=='.png' else 'jpeg'};base64,"+base64.b64encode(cv2.imencode(k,a,[cv2.IMWRITE_PNG_COMPRESSION,1] if k=='.png' else [cv2.IMWRITE_JPEG_QUALITY,q])[1]).decode()
class Nguon:
    """lay dung cac hinh ma khung n can"""
    def __init__(s,D,P):s.D,s.P,s.v,s.t=D,P,{},{};s.thieu=False
    def hinh(s,n,mat=True):
        P,D,t=s.P,s.D,n/FPS+1e-4;I={};c=next((c for c in P['canh'] if c['t']<=t<c['t']+c['d']),None)
        if mat and not(c and c['ten']!='the'):
            k,i=anh_xa(P,n);v=s.v.setdefault(k,Doc(f'{D}/nguon/{k}.mp4'));a=v.lay(i);b=cv2.cvtColor(a,cv2.COLOR_RGB2BGR);I['nen']=url(b)
            if any(b_['lop']=='sau' and b_['t']-.05<=t<=b_['t']+b_['d'] for b_ in P['chu']):
                m=cv2.imread(f'{D}/mat_na/{k}_{i:06d}.png',0)
                if m is None:s.thieu=True
                else:I['nguoi']=url(cv2.merge([*cv2.split(b),cv2.LUT(m,LUT)]),'.png')
        if c and c.get('f'):I['tram']=s.tram(c,n)
        return I
    def tram(s,c,n):
        f=os.path.join(s.D,'..',os.path.expanduser(c['f']))
        if c['id'] not in s.t:
            if LA_ANH.search(f):
                a=cv2.imread(f)
                if a is None:raise SystemExit(f'Không đọc được ảnh {f}')
                k=min(1,2160/max(a.shape[:2]));s.t[c['id']]=url(cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA) if k<1 else a)
            else:m=do(f);k=min(1,1920/max(m['w'],m['h']));s.t[c['id']]=Doc(f,int(m['w']*k)//2*2,int(m['h']*k)//2*2,f"setpts=PTS/{c.get('sp',1)},fps={FPS}",c.get('in',0))
        v=s.t[c['id']]
        return v if isinstance(v,str) else url(cv2.cvtColor(v.lay(max(0,n-F(c['t']))),cv2.COLOR_RGB2BGR))
    def dong(s):
        for v in [*s.v.values(),*s.t.values()]:
            if isinstance(v,Doc):v.dong()
        if s.thieu:print('LƯU Ý: có chữ sau đầu nhưng chưa tách người, chữ đang đè lên mặt. Chạy "tach_nguoi".')
LUT=np.array([int((lambda v:v*v*(3-2*v))(min(1,max(0,(i/255-.2)/.72)))*255) for i in range(256)],np.uint8)
@contextlib.contextmanager
def trang(P):
    """mo render.html trong Chrome an, tra ve page"""
    from playwright.sync_api import sync_playwright
    class Tay(http.server.SimpleHTTPRequestHandler):
        def translate_path(s,p):p=p.split('?')[0].lstrip('/');return os.path.join(GOC,'assets/fonts',os.path.basename(p)) if p.startswith('font/') else os.path.join(GOC,'engine',os.path.basename(p))
        def log_message(s,*a):pass
    sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Tay);threading.Thread(target=sv.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as p:
            b=None;e=os.environ.get('TH_CHROME') or shutil.which('google-chrome') or shutil.which('chromium')
            for k in([dict(executable_path=e)] if e else [])+[dict(channel='chrome'),{}]:
                try:b=p.chromium.launch(**k);break
                except Exception as x:loi=x
            if not b:raise SystemExit('Không mở được Chrome. Cài Google Chrome, hoặc chạy lại cai_dat.sh.\n'+str(loi)[:300])
            g=b.new_page();g.on('pageerror',lambda m:print('LỖI TRANG',m));g.goto(f'http://127.0.0.1:{sv.server_port}/render.html');g.evaluate('p=>san(p)',P);yield g;b.close()
    finally:sv.shutdown()
def khung(g,n,I,**o):return base64.b64decode(g.evaluate('([t,I,o])=>ve(t,I,o)',[n/FPS+1e-4,I,o]).split(',',1)[1])
