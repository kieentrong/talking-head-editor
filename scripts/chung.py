"""chung.py: duong dan, doc ghi JSON, ffmpeg va cac ham dung chung."""
import json,os,re,subprocess,sys
GOC=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KHO=os.path.expanduser(os.environ.get('TH_KHO','~/.talking-head'))   # model tai ve nam o day
FPS=30;W,H=1080,1920
def viec(p):
    p=os.path.abspath(os.path.expanduser(p))
    if not os.path.isdir(p):raise SystemExit(f'Không thấy thư mục {p}. Chạy "chuan_bi" trước.')
    return p
def doc(*p):
    f=os.path.join(*p)
    if not os.path.exists(f):raise SystemExit(f'Thiếu file {f}')
    try:return json.load(open(f,encoding='utf-8'))
    except json.JSONDecodeError as e:raise SystemExit(f'{f} sai cú pháp JSON: {e}')
def ghi(d,*p):
    with open(os.path.join(*p),'w',encoding='utf-8') as f:json.dump(d,f,ensure_ascii=False,indent=1)
def chay(a,**k):
    r=subprocess.run(a,capture_output=True,text=True,**k)
    if r.returncode:raise SystemExit(f'Lỗi khi chạy {a[0]}:\n{r.stderr[-1500:]}')
    return r
def do(f):
    """thong so file: dai, w, h (da tinh xoay), fps, co tieng, duong truyen mau"""
    j=json.loads(chay(['ffprobe','-v','error','-show_streams','-show_format','-of','json',f]).stdout)
    v=next((s for s in j['streams'] if s['codec_type']=='video' and not s.get('disposition',{}).get('attached_pic')),None);a=any(s['codec_type']=='audio' for s in j['streams'])
    if not v:return dict(dai=float(j['format'].get('duration',0)),w=0,h=0,fps=0,tieng=a,mau='')
    q=next((int(s['rotation']) for s in v.get('side_data_list',[]) if 'rotation' in s),0);w,h=v['width'],v['height']
    if abs(q)%180==90:w,h=h,w
    n,d=map(int,v['r_frame_rate'].split('/'))
    return dict(dai=float(j['format'].get('duration') or v.get('duration') or 0),w=w,h=h,fps=n/(d or 1),tieng=a,mau=v.get('color_transfer',''))
LA_ANH=re.compile(r'\.(jpe?g|png|webp|bmp)$',re.I)
F=lambda t:round(t*FPS)              # giay -> khung
def lufs(f):
    s=subprocess.run(['ffmpeg','-nostdin','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;s=s[s.rindex('Summary'):]
    return float(s.split('I:')[1].split()[0]),float(s.split('Peak:')[1].split()[0])
chuan=lambda w:re.sub(r'[^\w%]','',w.lower())
