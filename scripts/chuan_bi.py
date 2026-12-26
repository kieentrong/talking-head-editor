"""chuan_bi  <thu_muc_du_an>  clip1 [clip2 ...] [--x 0]
Tao <du_an>/_talking_head/, chuyen tung clip ve 1080x1920 30 hinh/giay de dung va xem thu. File goc khong bi dong toi.
Clip quay ngang duoc cat doc o giua; --x tu -1 (trai) toi 1 (phai) de doi cho cat."""
import argparse,os,shutil,string,subprocess
from chung import *
a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawTextHelpFormatter);a.add_argument('du_an');a.add_argument('clip',nargs='+');a.add_argument('--x',type=float,default=0);a=a.parse_args()
D=os.path.join(os.path.abspath(os.path.expanduser(a.du_an)),'_talking_head');os.makedirs(D+'/nguon',exist_ok=True);shutil.rmtree(D+'/mat_na',ignore_errors=True);N={}
co_z='zscale' in subprocess.run(['ffmpeg','-hide_banner','-filters'],capture_output=True,text=True).stdout
for i,c in enumerate(a.clip):
    c=os.path.expanduser(c);c=c if os.path.exists(c) else os.path.join(a.du_an,c)
    if not os.path.exists(c):raise SystemExit(f'Không thấy clip {c}')
    c=os.path.abspath(c);m=do(c);k=string.ascii_uppercase[i]
    if not m['w'] or not m['tieng']:raise SystemExit(f'{c}: cần có cả hình và tiếng')
    vf=f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}:(iw-ow)/2*(1+({a.x})):(ih-oh)/2';hdr=m['mau'] in('arib-std-b67','smpte2084')
    if hdr and co_z:vf='zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,'+vf
    elif hdr:print(f'LƯU Ý {k}: clip HDR nhưng ffmpeg thiếu zscale, màu bản xem thử sẽ nhạt. Cài ffmpeg có zimg, hoặc xuất clip sang Rec.709 trước.')
    chay(['ffmpeg','-nostdin','-v','error','-y','-i',c,'-map','0:v:0','-an','-vf',vf+',format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','17','-g','15','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',f'{D}/nguon/{k}.mp4'])
    chay(['ffmpeg','-nostdin','-v','error','-y','-i',c,'-map','0:a:0','-ac','2','-ar','48000','-af','aresample=async=1:first_pts=0','-c:a','pcm_s16le',f'{D}/nguon/{k}.wav'])
    N[k]=dict(f=c,dai=round(do(f'{D}/nguon/{k}.mp4')['dai'],3),w=m['w'],h=m['h'],x=a.x);print(f"{k}: {os.path.basename(c)}  {m['w']}x{m['h']} {m['fps']:.2f}fps {m['dai']:.1f}s"+('  HDR' if hdr else ''))
ghi(N,D,'nguon.json');print('Thư mục làm việc:',D)
