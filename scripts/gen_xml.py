import json,sys,os,subprocess,urllib.parse
from xml.sax.saxutils import escape as X
# gen_xml.py edl.json out.xml: sinh timeline FCP7 XML cho Premiere, Resolve (thời gian tính bằng giây)
# edl: {root: thư mục dự án trên máy đang chạy, mac: cùng thư mục đó trên máy dựng, name, fps:[30000,1001], w, h,
#  items:[{f:"01_SOURCE/..", tl, dur, in, v:1 | a:1, sp:0.5, sc:100, sc2:110, fi, fo, db, auto:[[giây,dB]]}], markers:[[giây,tên,ghi chú]]}
J=json.load(open(sys.argv[1])); ROOT=os.path.expanduser(J['root']); MAC=J['mac']; N,D_=J.get('fps',[30000,1001])
FPS=N/D_; TB=round(FPS); fr=lambda t:int(round(t*FPS)); P={}; seen={}
rate=lambda tb,nt:f'<rate><timebase>{tb}</timebase><ntsc>{"TRUE" if nt else "FALSE"}</ntsc></rate>'
RATE=rate(TB,D_==1001)
def probe(f):
    if f not in P:
        j=json.loads(subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_type,r_frame_rate,width,height:format=duration','-of','json',ROOT+'/'+f],capture_output=True).stdout)
        v=[s for s in j['streams'] if s['codec_type']=='video']; a=[s for s in j['streams'] if s['codec_type']=='audio']
        n,d=map(int,(v[0]['r_frame_rate'] if v else f'{N}/{D_}').split('/'))
        P[f]=dict(dur=float(j['format'].get('duration',5)),fps=n/d,w=v[0]['width'] if v else 0,h=v[0]['height'] if v else 0,a=bool(a))
    return P[f]
def filex(f):
    if f in seen: return f'<file id="{seen[f]}"/>'
    seen[f]=f'file-{len(seen)+1}'; i=probe(f); tb=round(i['fps']); r=rate(tb,abs(i['fps']-tb)>.001); m=''
    if i['w']: m+=f'<video><samplecharacteristics>{r}<width>{i["w"]}</width><height>{i["h"]}</height><pixelaspectratio>square</pixelaspectratio></samplecharacteristics></video>'
    if i['a']: m+='<audio><samplecharacteristics><depth>16</depth><samplerate>48000</samplerate></samplecharacteristics><channelcount>2</channelcount></audio>'
    return f'<file id="{seen[f]}"><name>{X(os.path.basename(f))}</name><pathurl>file://localhost{urllib.parse.quote(MAC+"/"+f)}</pathurl>{r}<duration>{int(i["dur"]*i["fps"])}</duration><media>{m}</media></file>'
def par(pid,vals,mx,mn=0):
    return f'<parameter><parameterid>{pid}</parameterid><name>{pid}</name><valuemin>{mn}</valuemin><valuemax>{mx}</valuemax><value>{vals[-1][1]}</value>'+(''.join(f'<keyframe><when>{w}</when><value>{v}</value></keyframe>' for w,v in vals) if len(vals)>1 else '')+'</parameter>'
def eff(name,i,cat,med,body): return f'<filter><effect><name>{name}</name><effectid>{i}</effectid><effectcategory>{cat}</effectcategory><effecttype>{cat}</effecttype><mediatype>{med}</mediatype>{body}</effect></filter>'
def clip(n,e,k,ch=1):
    f=e['f']; i=probe(f); sp=e.get('sp',1); s,en=fr(e['tl']),fr(e['tl']+e['dur']); L=en-s; a=fr(e['in']/sp)
    if e['in']+e['dur']*sp>i['dur']+.02 and i['w'] and i['dur']>.1: print('THIEU SOURCE',f,e['tl'],'can',round(e['in']+e['dur']*sp,2),'co',round(i['dur'],2))
    F=link=st=''; fi,fo=fr(e.get('fi',0 if k=='v' else .06)),fr(e.get('fo',0 if k=='v' else .06))
    if k=='a':fi,fo=max(1,fi),max(1,fo) # 0 khung = hai key trung cho, Premiere se keo am luong tang dan ca clip
    if k=='v':
        if sp!=1: F+=eff('Time Remap','timeremap','motion','video',par('variablespeed',[(0,0)],1)+par('speed',[(0,f'{sp*100:g}')],100000,-100000)+'<parameter><parameterid>reverse</parameterid><name>reverse</name><value>FALSE</value></parameter><parameter><parameterid>frameblending</parameterid><name>frameblending</name><value>FALSE</value></parameter>')
        if 'sck' in e: F+=eff('Basic Motion','basic','motion','video',par('scale',[(a+fr(t),z) for t,z in e['sck']],1000)) # nhieu khoa: [[giay trong clip, %]]
        elif 'sc' in e: F+=eff('Basic Motion','basic','motion','video',par('scale',[(a,e['sc']),(a+L,e['sc2'])] if 'sc2' in e else [(0,e['sc'])],1000))
        if fi or fo: F+=eff('Opacity','opacity','motion','video',par('opacity',([(a,0),(a+fi,100)] if fi else [(a,100)])+([(a+L-fo,100),(a+L,0)] if fo else []),100))
    else:
        p=[(a,0),(a+fi,10**(e.get('db',0)/20))]+[(a+fr(t),10**(d/20)) for t,d in e.get('auto',[])]; p+=[(a+L-fo,p[-1][1]),(a+L,0)]
        F=eff('Audio Levels','audiolevels','audiolevels','audio',par('level',[(w,f'{x:.5f}') for w,x in p],3.98109)); st=f'<sourcetrack><mediatype>audio</mediatype><trackindex>{ch}</trackindex></sourcetrack>'
        link=''.join(f'<link><linkclipref>c{n}a{c}</linkclipref><mediatype>audio</mediatype><trackindex>{2*(e["a"]-1)+c}</trackindex><clipindex>1</clipindex><groupindex>1</groupindex></link>' for c in (1,2))
    return f'<clipitem id="c{n}{k}{ch}"'+(' premiereChannelType="stereo"' if k=='a' else '')+f'><name>{X(os.path.basename(f))}</name><enabled>TRUE</enabled><duration>{fr(i["dur"]/sp)}</duration>{RATE}<start>{s}</start><end>{en}</end><in>{a}</in><out>{a+L}</out>{filex(f)}{st}{F}{link}</clipitem>'
E=sorted(J['items'],key=lambda e:e['tl']); end='<enabled>TRUE</enabled><locked>FALSE</locked>'; V=A=''
for t in range(1,max([e.get('v',0) for e in E])+1): V+='<track>'+''.join(clip(n,e,'v') for n,e in enumerate(E) if e.get('v')==t)+end+'</track>'
for t in range(1,max([e.get('a',0) for e in E])+1):
    for c in (1,2): A+=f'<track currentExplodedTrackIndex="{c-1}" totalExplodedTrackCount="2" premiereTrackType="Stereo">'+''.join(clip(n,e,'a',c) for n,e in enumerate(E) if e.get('a')==t)+end+f'<outputchannelindex>{c}</outputchannelindex></track>'
M=''.join(f'<marker><comment>{X(c)}</comment><name>{X(n)}</name><in>{fr(t)}</in><out>-1</out></marker>' for t,n,c in J.get('markers',[]))
open(sys.argv[2],'w').write(f'<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n<xmeml version="4"><sequence id="seq1" explodedTracks="true"><name>{X(J["name"])}</name><duration>{max(fr(e["tl"]+e["dur"]) for e in E)}</duration>{RATE}<timecode>{RATE}<string>00:00:00:00</string><frame>0</frame><displayformat>NDF</displayformat></timecode>{M}<media><video><format><samplecharacteristics>{RATE}<width>{J.get("w",3840)}</width><height>{J.get("h",2160)}</height><anamorphic>FALSE</anamorphic><pixelaspectratio>square</pixelaspectratio><fielddominance>none</fielddominance><colordepth>24</colordepth></samplecharacteristics></format>{V}</video><audio><numOutputChannels>2</numOutputChannels><format><samplecharacteristics><depth>16</depth><samplerate>48000</samplerate></samplecharacteristics></format><outputs><group><index>1</index><numchannels>2</numchannels><downmix>0</downmix><channel><index>1</index></channel><channel><index>2</index></channel></group></outputs>{A}</audio></media></sequence></xmeml>')
print('OK',len(E),'item')
