// ve.js: bo may ve chu dong, do hoa va may quay. Mot ma dung cho ca xem thu, xuat MP4 va xuat lop cho Premiere.
// VE.khung(ctx, P, t, V, o): ve khung tai giay t. P = du_an.json.
//   V = {nen: khung hinh goc, nguoi: nguoi da tach (co alpha), tram: khung cua canh tram dang chay}. Thieu cai nao thi bo qua.
//   o = {k: ti le, trong: nen trong suot, chi: 'chu' | 'canh' | id cum chu}
const VE=(()=>{
const W=1080,H=1920,FPS=30,TAU=Math.PI*2;
const kep=(x,a=0,b=1)=>x<a?a:x>b?b:x,noi=(a,b,p)=>a+(b-a)*p;
const ra=p=>1-Math.pow(1-kep(p),3),vao=p=>Math.pow(kep(p),3),em=p=>{p=kep(p);return p*p*(3-2*p)},nay=p=>{p=kep(p);const c=1.9;return 1+(c+1)*Math.pow(p-1,3)+c*Math.pow(p-1,2)};
const p01=(t,a,d)=>kep((t-a)/d);
// Bang mau. Moi mau 4 sac: hi (sang), nen (chinh), sau (dam), quang (quang sang). Dung ten co san, hoac ma #RRGGBB tuy y.
// Them "-dam" sau ten hoac ma mau ("cam-dam", "#ff7a3c-dam") de lay ban dam, dung khi chu nam tren nen sang.
const MAU={
 cam:{ten:'Cam',hi:'#ffe3cf',nen:'#ff9a62',sau:'#e0562a',quang:'#ff6a2b'},
 tim:{ten:'Tím',hi:'#efe4ff',nen:'#b18cff',sau:'#6f45ea',quang:'#8a55ff'},
 xanh:{ten:'Xanh neon',hi:'#d2ffe6',nen:'#3df5a0',sau:'#12b36a',quang:'#1fe28a'},
 lam:{ten:'Xanh dương',hi:'#e2f1ff',nen:'#62b0ff',sau:'#1f7be8',quang:'#4aa3ff'},
 vang:{ten:'Vàng',hi:'#fff4c2',nen:'#f7c93c',sau:'#c48a0a',quang:'#f2b81f'},
 do:{ten:'Đỏ',hi:'#ffdcd8',nen:'#ff6a5e',sau:'#c9241c',quang:'#ff3b30'},
 hong:{ten:'Hồng',hi:'#ffe0ef',nen:'#ff86ba',sau:'#d63384',quang:'#ff4f9e'},
 trang:{ten:'Trắng',hi:'#ffffff',nen:'#fbfaff',sau:'#cfc9e2',quang:'#ffffff'},
 toi:{ten:'Tối (nền sáng)',hi:'#4a3226',nen:'#2a1a12',sau:'#140b07',quang:'#ffffff'},
 'cam-dam':{ten:'Cam đậm',hi:'#ff8a50',nen:'#ea5a24',sau:'#a3300c',quang:'#7a2408'},
 'tim-dam':{ten:'Tím đậm',hi:'#9a72ff',nen:'#6a3df0',sau:'#38179c',quang:'#2c1280'}};
const pha=(h,to,p)=>'#'+[1,3,5].map(i=>Math.round(parseInt(h.substr(i,2),16)*(1-p)+to*p).toString(16).padStart(2,'0')).join('');
function mauCua(k){if(MAU[k])return MAU[k];const dam=/-dam$/.test(k),g=k.replace(/-dam$/,''),h=/^#[0-9a-f]{6}$/i.test(g)?g:MAU[g]&&MAU[g].nen;if(!h)throw Error('Màu không có trong bảng: '+k);
 return MAU[k]=dam?{ten:k,hi:pha(h,0,.12),nen:pha(h,0,.34),sau:pha(h,0,.62),quang:pha(h,0,.7)}:{ten:k,hi:pha(h,255,.76),nen:h,sau:pha(h,0,.3),quang:h}}
const choi=h=>[1,3,5].reduce((s,i,j)=>s+parseInt(h.substr(i,2),16)*[.299,.587,.114][j],0);
const FONT={
 serif:{ten:'Playfair nghiêng',f:s=>`italic 600 ${s}px "Playfair Display"`,sp:-.045},
 tron:{ten:'League Spartan',f:s=>`600 ${s}px "League Spartan"`,sp:-.045},
 dam:{ten:'Inter Tight đậm',f:s=>`800 ${s}px "Inter Tight"`,sp:-.05},
 net:{ten:'Inter Tight',f:s=>`500 ${s}px "Inter Tight"`,sp:-.04},
 bay:{ten:'Whisper',f:s=>`400 ${s}px "Whisper"`,sp:-.01}};
const tao=(w,h)=>{const c=typeof OffscreenCanvas!='undefined'?new OffscreenCanvas(Math.max(1,w|0),Math.max(1,h|0)):Object.assign(document.createElement('canvas'),{width:Math.max(1,w|0),height:Math.max(1,h|0)});return c};
const kho=new Map;const nho=(k,f)=>{let v=kho.get(k);if(!v){if(kho.size>500)kho.clear();v=f();kho.set(k,v)}return v};
const doc=tao(8,8).getContext('2d');
function kieu(c,font,s){c.font=FONT[font].f(s);c.letterSpacing=(FONT[font].sp*s).toFixed(2)+'px';c.textBaseline='alphabetic'}
function rong(txt,font,s){return nho('w|'+font+s+txt,()=>{kieu(doc,font,s);return {w:doc.measureText(txt).width}}).w}
const xoa=()=>kho.clear();
// mot tu = mot hinh dung san: quang sang + dai mau trong long chu + bong + chan mo
function hinhTu(txt,font,s,mau,sang,mo,gx,gw){
 return nho(['s',txt,font,s|0,mau,sang,mo,gx|0,gw|0].join('|'),()=>{
  const m=mauCua(mau),pd=Math.ceil(s*.55+40),w=rong(txt,font,s),c=tao(w+pd*2,s*1.7+pd*2),x=c.getContext('2d'),by=pd+s*1.12;
  kieu(x,font,s);
  // bong toi mem de doc duoc tren moi nen
  x.save();x.shadowColor='rgba(4,2,10,.72)';x.shadowBlur=s*.16+14;x.shadowOffsetY=s*.035+3;x.fillStyle='rgba(4,2,10,.55)';x.fillText(txt,pd,by);x.restore();
  // hai lop quang: rong va sat
  if(sang>0){x.save();x.globalCompositeOperation='lighter';x.fillStyle=m.quang;x.shadowColor=m.quang;
   x.globalAlpha=.5*sang;x.shadowBlur=s*.42+16;x.fillText(txt,pd,by);x.globalAlpha=.8*sang;x.shadowBlur=s*.12+7;x.fillText(txt,pd,by);x.restore()}
  // long chu: dai mau cheo, sang o tren trai, dam dan xuong duoi phai, trai deu tren ca dong
  const g=x.createLinearGradient(pd-gx,by-s*.85,pd-gx+gw*.92,by+s*.35);g.addColorStop(0,m.hi);g.addColorStop(.22,m.nen);g.addColorStop(.48,m.hi);g.addColorStop(.72,m.nen);g.addColorStop(1,m.sau);
  x.save();x.fillStyle=g;x.fillText(txt,pd,by);
  // anh sang canh tren
  x.globalCompositeOperation='source-atop';const v=x.createLinearGradient(0,by-s*.9,0,by+s*.28);v.addColorStop(0,'rgba(255,255,255,.34)');v.addColorStop(.45,'rgba(255,255,255,0)');v.addColorStop(1,mau=='trang'?'rgba(40,20,80,.16)':'rgba(20,0,60,.30)');x.fillStyle=v;x.fillRect(0,0,c.width,c.height);x.restore();
  if(mo>0){x.globalCompositeOperation='destination-out';const q=x.createLinearGradient(0,by-s*.34*mo-s*.1,0,by+s*.06);q.addColorStop(0,'rgba(0,0,0,0)');q.addColorStop(1,`rgba(0,0,0,${.94*Math.min(1,mo)})`);x.fillStyle=q;x.fillRect(0,by-s*.6,c.width,c.height)}
  return{c,pd,by,w}})}
function datHinh(x,h,px,py,a,mo,sc=1){if(a<=.003)return;x.save();x.globalAlpha*=a;if(mo>.4)x.filter=`blur(${mo.toFixed(1)}px)`;x.translate(px,py);x.scale(sc,sc);x.drawImage(h.c,-h.pd,-h.by);x.restore()}
const ngau=n=>{const s=Math.sin(n*127.1+31.7)*43758.5453;return s-Math.floor(s)};
// tinh cho dong: tra ve vi tri tung dong trong cum (goc = giua cum)
function xep(B){
 const L=B.dong.map(l=>{const font=l.font||(l.c=='khoa'?(B.font||'serif'):'net'),s=l.c=='khoa'?B.s*(l.s||1):B.s*.34*(l.s||1);return{...l,font,s,w:rong(l.x,font,s)}});
 let bw=Math.max(...L.map(l=>l.w)),k=bw>950?950/bw:1;if(k<1){L.forEach(l=>{l.s*=k;l.w=rong(l.x,l.font,l.s)});bw=Math.max(...L.map(l=>l.w))}
 let y=0;L.forEach((l,i)=>{const p=L[i-1];if(p)y+=p.c!='khoa'?(l.c=='khoa'?l.s*(/^[^ ]*[đấầẩẫậắằẳẵặếềểễệốồổỗộớờởỡợứừửữựíìỉĩóòỏõéèẻẽáàảãúùủũýỳỷỹâêôăơư]/i.test(l.x)?.92:.8):l.s*1.02):(l.c=='khoa'?l.s*.80:p.s*.2+l.s*.9);l.y=y;const r=l.dx??(L.length==1?.5:l.c=='khoa'?.5:i==0?.1:.92);l.px=-bw/2+(bw-l.w)*r});
 const top=L[0].y-L[0].s*.8,bot=y+L.at(-1).s*.25,off=(top+bot)/2;L.forEach(l=>l.y-=off);return{L,bw,h:bot-top}}
function hop(B){if(B.loai=='nhan'){const s=B.s,w=rong(B.dong[0].x,'dam',s);return{w:w+s*1.3,h:s*1.75}}if(B.loai=='cong')return{w:B.r*2,h:B.r*1.1};const q=xep(B);return{w:q.bw,h:q.h}}
function cum(x,B,t){
 const u=t-B.t;if(u<-.05||u>B.d)return;
 const out=em(p01(u,B.d-.2,.2));x.save();x.translate(B.x,B.y);x.rotate((B.xoay||0)*Math.PI/180);
 const tr=1+.022*u;x.scale(tr,tr); // cum chu troi nhe, khong dung im
 if(B.loai=='nhan'){const a=p01(u,0,.13),k=u<.16?noi(.55,1.08,ra(u/.16)):noi(1.08,1,em((u-.16)/.14)),s=B.s,tx=B.dong[0].x,w=rong(tx,'dam',s)+s*1.3,h=s*1.75,m=mauCua(B.mau||'cam');x.globalAlpha=a*(1-out);x.scale(k,k);x.save();x.shadowColor=m.quang;x.shadowBlur=34;const g=x.createLinearGradient(0,-h/2,0,h/2);g.addColorStop(0,m.nen);g.addColorStop(1,m.sau);x.fillStyle=g;x.beginPath();x.roundRect(-w/2,-h/2,w,h,h/2);x.fill();x.restore();x.strokeStyle='rgba(255,255,255,.45)';x.lineWidth=2;x.beginPath();x.roundRect(-w/2+2,-h/2+2,w-4,h-4,h/2);x.stroke();kieu(x,'dam',s);x.fillStyle=choi(m.nen)>185?'#14101c':'#fff';x.textAlign='center';x.fillText(tx,0,s*.36);x.restore();return}
 if(B.loai=='cong'){const s=B.s,R=B.r,tx=B.dong[0].x,F='net';let tot=rong(tx,F,s),ang=-tot/R/2;const Wd=tx.split(' ');let wi=0;for(let i=0;i<tx.length;i++){const ch=tx[i],w=rong(tx.slice(0,i+1),F,s)-rong(tx.slice(0,i),F,s);if(ch==' ')wi++;const p=ra(p01(u,wi*.1,.18));if(ch!=' '){x.save();x.rotate(ang+w/R/2);x.translate(-w/2,-R+(1-p)*16);datHinh(x,hinhTu(ch,F,s,B.mau||'trang',B.sang??.6,0,0,s*3),0,0,p*(1-out),(1-p)*12+out*14);x.restore()}ang+=w/R}x.restore();return}
 const q=xep(B);
 q.L.map((l,i)=>[l,i]).sort((a,b)=>(a[0].c=='khoa'?0:1)-(b[0].c=='khoa'?0:1)).forEach(([l,i])=>{const nx=q.L[i+1],mau=l.mau||(l.c=='khoa'?B.mau||'cam':B.maudan||'trang'),mo=l.c=='khoa'&&nx?(B.mo??.55):0,sang=(l.c=='khoa'?1:.55)*(B.sang??1);
  const wd=l.x.split(' ');let cx=0;
  wd.forEach((w,j)=>{const x0=rong(wd.slice(0,j).join(' ')+(j?' ':''),l.font,l.s),t0=(l.t||0)+(l.tt?l.tt[j]??j*.13:j*.12),kv=B.vao||'mo',h=hinhTu(w,l.font,l.s,mau,sang,mo,x0,l.w);
   if(kv=='roi'&&l.c=='khoa'){[...w].forEach((ch,k)=>{const ox=rong(w.slice(0,k),l.font,l.s),r=ngau(k*7+j*13+1),p=ra(p01(u,t0+r*.22,.24));datHinh(x,hinhTu(ch,l.font,l.s,mau,sang,mo,x0+ox,l.w),l.px+x0+ox,l.y+(1-p)*(ngau(k*3+5)>.5?-1:1)*l.s*.42,p*(1-out),(1-p)*16+out*16)});return}
   const p=ra(p01(u,t0,l.c=='khoa'?.26:.17));let dy=(1-p)*(l.c=='khoa'?34:16),dx=0,sc=1,bl=(1-p)*(l.c=='khoa'?26:14);
   if(kv=='phong'&&l.c=='khoa'){sc=noi(1.7,1,p);dy=0;bl=(1-p)*34}
   if(kv=='truot'&&l.c=='khoa'){dx=(1-p)*-170;dy=0;bl=(1-p)*30}
   const px=l.px+x0+dx,py=l.y+dy-out*10;datHinh(x,h,px,py,Math.min(1,p*1.25)*(1-out),bl+out*20,sc);
   // loe trang luc vua hien
   if(l.c=='khoa'&&mau!='trang'&&!/dam$|^toi$/.test(mau)){const f=1-p01(u,t0+.1,.36);if(f>.02&&p>.05)datHinh(x,hinhTu(w,l.font,l.s,'trang',1,mo,x0,l.w),px,py,f*p*.85*(1-out),bl,sc)}
  })});
 x.restore()}
// ---------- do hoa minh hoa ----------
const rr=(x,a,b,w,h,r)=>{x.beginPath();x.roundRect(a,b,w,h,r)};
function chu(x,s,a,b,o={}){x.save();x.globalAlpha*=o.a??1;kieu(x,o.f||'net',o.s||34);x.fillStyle=o.c||'#f4f0fb';x.textAlign=o.al||'left';if(o.g){x.shadowColor=o.g;x.shadowBlur=o.gb||24}x.fillText(s,a,b);x.restore()}
function troi(x,t,m1,m2,toi='#0b0812'){x.fillStyle=toi;x.fillRect(0,0,W,H);x.save();x.globalCompositeOperation='lighter';[[.25,.2,900,m1,.36,.23],[.85,.55,860,m2,.32,.31],[.3,.95,820,m1,.26,.19]].forEach(([a,b,r,c,o,v],i)=>{const cx=W*a+Math.sin(t*v*2+i*2)*130,cy=H*b+Math.cos(t*v*2.4+i)*150,g=x.createRadialGradient(cx,cy,0,cx,cy,r);g.addColorStop(0,c);g.addColorStop(1,'rgba(0,0,0,0)');x.globalAlpha=o;x.fillStyle=g;x.fillRect(0,0,W,H)});
 x.globalAlpha=.5;for(let i=0;i<34;i++){const y=(ngau(i)*H-t*(18+ngau(i+9)*40)+H*4)%H,r=1+ngau(i+3)*2.4;x.globalAlpha=.15+.35*Math.abs(Math.sin(t*1.3+i));x.fillStyle='#fff';x.beginPath();x.arc(ngau(i+50)*W,y,r,0,TAU);x.fill()}x.restore();
 const v=x.createRadialGradient(W/2,H*.45,500,W/2,H*.5,1250);v.addColorStop(0,'rgba(0,0,0,0)');v.addColorStop(1,'rgba(0,0,0,.62)');x.fillStyle=v;x.fillRect(0,0,W,H)}
function kinh(x,a,b,w,h,r,o=.1){x.save();x.shadowColor='rgba(0,0,0,.5)';x.shadowBlur=60;x.shadowOffsetY=26;const g=x.createLinearGradient(a,b,a+w,b+h);g.addColorStop(0,`rgba(255,255,255,${o+.08})`);g.addColorStop(1,`rgba(255,255,255,${o*.4})`);x.fillStyle='rgba(18,13,28,.82)';rr(x,a,b,w,h,r);x.fill();x.restore();x.save();x.fillStyle=g;rr(x,a,b,w,h,r);x.fill();const e=x.createLinearGradient(a,b,a+w,b+h);e.addColorStop(0,'rgba(255,255,255,.6)');e.addColorStop(.4,'rgba(255,255,255,.08)');e.addColorStop(1,'rgba(255,255,255,.3)');x.strokeStyle=e;x.lineWidth=2.5;rr(x,a+1,b+1,w-2,h-2,r);x.stroke();x.restore()}
const phu=(x,im,a,b,w,h)=>{if(!im)return;const k=Math.max(w/im.width,h/im.height),sw=w/k,sh=h/k;x.drawImage(im,(im.width-sw)/2,(im.height-sh)/2,sw,sh,a,b,w,h)};
const dongChu=(s,w,o)=>{const D=[];let l='';for(const t of s.split(' ')){const n=l?l+' '+t:t;if(l&&rong(n,o.f||'net',o.s)>w){D.push(l);l=t}else l=n}D.push(l);return D};
const vua=(s,f,sz,w)=>{const r=rong(s,f,sz);return r>w?sz*w/r:sz};
const sac=(c,P)=>{const m=mauCua(c.mau||P.mau||'cam');return{...m,nen2:c.nen2||pha(m.sau,20,.45)}};
// Canh do hoa va tram. che:1 = phu kin khung hinh, che:0 = noi tren mat nguoi. ve(x, giay trong canh, do dai, V, canh, P)
const CANH={
 tram:{ten:'Cảnh trám phủ kín (video hoặc ảnh)',che:1,ve(x,t,d,V,c){x.fillStyle='#000';x.fillRect(0,0,W,H);const z=1.02+(c.day??.05)*t/d;x.save();x.translate(W/2,H/2);x.scale(z,z);phu(x,V&&V.tram,-W/2,-H/2,W,H);x.restore();if(c.toi){x.fillStyle=`rgba(0,0,0,${c.toi})`;x.fillRect(0,0,W,H)}}},
 the:{ten:'Thẻ hình nổi cạnh người',che:0,ve(x,t,d,V,c,P){const im=V&&V.tram,w=c.w||760,h=c.h||(im?w*im.height/im.width:w*.6),k=nay(p01(t,0,.4)),o=1-em(p01(t,d-.2,.2));x.save();x.globalAlpha=kep(k)*o;x.translate(c.x??540,(c.y??1330)+(1-kep(k))*220);x.rotate(((c.xoay??-1.5)+Math.sin(t*.9)*.6)*Math.PI/180);x.scale(noi(.8,1,k),noi(.8,1,k));
  x.save();x.shadowColor='rgba(0,0,0,.6)';x.shadowBlur=70;x.shadowOffsetY=28;x.fillStyle='#111';rr(x,-w/2,-h/2,w,h,36);x.fill();x.restore();x.save();rr(x,-w/2,-h/2,w,h,36);x.clip();phu(x,im,-w/2,-h/2,w,h);x.restore();x.strokeStyle='rgba(255,255,255,.55)';x.lineWidth=3;rr(x,-w/2+1.5,-h/2+1.5,w-3,h-3,35);x.stroke();
  if(c.nhan){const s=34,r=rong(c.nhan,'dam',s)+44,m=sac(c,P);x.fillStyle=m.sau;rr(x,-w/2+22,-h/2-30,r,60,30);x.fill();chu(x,c.nhan,-w/2+22+r/2,-h/2+12,{f:'dam',s,al:'center',c:'#fff'})}x.restore()}},
 cuaso:{ten:'Quay màn hình trong khung cửa sổ',che:1,ve(x,t,d,V,c,P){const m=sac(c,P),im=V&&V.tram;troi(x,t,m.quang,m.nen2);const w=960,h=Math.min(1180,im?w*im.height/im.width:600)+64,k=ra(p01(t,0,.42)),z=noi(.86,1,k)*(1+(c.day??.02)*t),y=c.y??860;x.save();x.globalAlpha=k;x.translate(W/2,y+(1-k)*200);x.scale(z,z);kinh(x,-w/2,-h/2,w,h,34);
  ['#ff5f57','#febc2e','#28c840'].forEach((q,i)=>{x.fillStyle=q;x.beginPath();x.arc(-w/2+38+i*34,-h/2+33,10,0,TAU);x.fill()});if(c.nhan)chu(x,c.nhan,0,-h/2+44,{s:30,al:'center',a:.75});
  x.save();rr(x,-w/2+8,-h/2+64,w-16,h-72,[6,6,28,28]);x.clip();
  // phong vao dung cho can xem: diem = [x,y] tu 0 toi 1 tren man hinh, phong = so lan
  const g=em(p01(t,c.phong_luc??.5,.6))*((c.phong||1)-1)+1,[a,b]=c.diem||[.5,.5],iw=w-16,ih=h-72;x.translate(-iw/2+iw*a,-h/2+64+ih*b);x.scale(g,g);phu(x,im,-iw*a,-ih*b,iw,ih);x.restore();x.restore()}},
 nen:{ten:'Nền đồ hoạ chuyển động',che:1,ve(x,t,d,V,c,P){const m=sac(c,P);troi(x,t,m.quang,m.nen2)}},
 danhso:{ten:'Báo tên mục có số',che:1,ve(x,t,d,V,c,P){const m=sac(c,P);troi(x,t,m.quang,m.nen2);const p=ra(p01(t,0,.35));x.save();x.globalAlpha=.2*p;chu(x,c.so||'01',W/2,1190+(1-p)*120,{f:'dam',s:760,al:'center',c:m.nen});x.restore();
  if(c.nhan)chu(x,c.nhan,W/2,765,{s:52,al:'center',a:ra(p01(t,.08,.25))});const s=vua(c.chu||'','serif',190,930),q=ra(p01(t,.14,.3)),h=hinhTu(c.chu||'','serif',s,c.mau||P.mau||'cam',1,0,0,rong(c.chu||'','serif',s));datHinh(x,h,(W-h.w)/2,985+(1-q)*36,q,(1-q)*28)}},
 danhsach:{ten:'Danh sách hiện từng dòng',che:1,ve(x,t,d,V,c,P){const m=sac(c,P),n=c.dong.length,ds=c.dong.map(e=>dongChu(e.x||e,700,{s:48})),cao=ds.map(l=>l.length*60+52);let y=c.y??900-cao.reduce((a,b)=>a+b+22,0)/2;troi(x,t,m.quang,m.nen2);
  if(c.chu){const s=vua(c.chu,'serif',120,900),h=hinhTu(c.chu,'serif',s,'trang',.6,0,0,rong(c.chu,'serif',s)),q=ra(p01(t,0,.3));datHinh(x,h,(W-h.w)/2,y-70,q,(1-q)*20)}
  ds.forEach((l,i)=>{const q=nay(p01(t,c.dong[i].t??.2+i*Math.min(.5,(d-.8)/n),.36));if(q>0){x.save();x.globalAlpha=kep(q);x.translate((1-q)*160,0);kinh(x,70,y,940,cao[i],30,.1);x.fillStyle=m.sau;x.beginPath();x.arc(142,y+cao[i]/2,34,0,TAU);x.fill();chu(x,c.kieu=='dau'?'✓':String(i+1),142,y+cao[i]/2+14,{f:'dam',s:38,al:'center',c:'#fff'});l.forEach((s,j)=>chu(x,s,206,y+72+j*60,{s:48}));x.restore()}y+=cao[i]+22})}},
 sosanh:{ten:'So sánh hai bên',che:1,ve(x,t,d,V,c,P){const m=sac(c,P);troi(x,t,m.quang,m.nen2);const cao=Math.max(...[c.trai,c.phai].map(e=>(e.dong||[]).reduce((a,g)=>a+dongChu(g,370,{s:38}).length*50+26,0)))+230,nua=cao/2;[c.trai,c.phai].forEach((e,i)=>{const q=nay(p01(t,.05+i*.22,.4)),a=60+i*490,noiBat=c.chon==i&&t>d*.5;if(q<=0)return;x.save();x.globalAlpha=kep(q)*(c.chon!=null&&!noiBat&&t>d*.5?.45:1);x.translate(a+235,870+(1-kep(q))*160);const z=1+(noiBat?.05*nay(p01(t,d*.5,.35)):0);x.scale(z,z);kinh(x,-235,-nua,470,cao,40);if(noiBat){x.strokeStyle=m.nen;x.lineWidth=6;rr(x,-235,-nua,470,cao,40);x.stroke()}
  const s=vua(e.chu,'serif',86,410);chu(x,e.chu,0,-nua+110,{f:'serif',s,al:'center',c:i?m.nen:'#fff'});let y=-nua+215;(e.dong||[]).forEach((g,j)=>{const k=ra(p01(t,.4+i*.2+j*.16,.25));dongChu(g,370,{s:38}).forEach(l=>{chu(x,l,-195,y+(1-k)*18,{s:38,a:k*.92});y+=50});y+=26});x.restore()})}},
 conso:{ten:'Con số chạy',che:1,ve(x,t,d,V,c,P){const m=sac(c,P);troi(x,t,m.quang,m.nen2);const p=ra(p01(t,.05,Math.min(1.1,d*.6))),so=(c.tu||0)+((c.den||0)-(c.tu||0))*p,s0=(c.truoc||'')+so.toLocaleString('vi-VN',{minimumFractionDigits:c.le||0,maximumFractionDigits:c.le||0})+(c.sau||''),cuoi=(c.truoc||'')+(c.den||0).toLocaleString('vi-VN',{minimumFractionDigits:c.le||0,maximumFractionDigits:c.le||0})+(c.sau||''),s=vua(cuoi,'dam',330,930);
  x.save();x.shadowColor=m.quang;x.shadowBlur=70;chu(x,s0,W/2,1000,{f:'dam',s,al:'center',c:m.nen,a:kep(t/.12)});x.restore();if(c.nhan)dongChu(c.nhan,860,{s:56}).forEach((l,i)=>chu(x,l,W/2,1120+i*70,{s:56,al:'center',a:ra(p01(t,.3,.3))}))}}};
function chop(x,t){ // ro sang do cam, dinh trang trung vet cat (t=0)
 const u=t*30;if(u<-5||u>8)return;const a=u<0?kep((u+5)/5):kep(1-u/8),p=(u+5)/13;x.save();x.globalCompositeOperation='screen';const cx=noi(-200,W+200,p);const g=x.createRadialGradient(cx,H*.42,0,cx,H*.5,1500);g.addColorStop(0,`rgba(255,250,235,${a})`);g.addColorStop(.25,`rgba(255,190,90,${a*.95})`);g.addColorStop(.6,`rgba(230,70,20,${a*.7})`);g.addColorStop(1,`rgba(90,5,5,${a*.25})`);x.fillStyle=g;x.fillRect(0,0,W,H);if(Math.abs(u)<1.6){x.globalAlpha=.75;x.fillStyle='#fff4df';x.fillRect(0,0,W,H)}x.restore()}
function doanTai(P,t){let r=P.doan[0];for(const d of P.doan){if(d.t<=t+1e-4)r=d;else break}return r}
// May quay: phong tu z0 toi z1, dich x/y (px tren khung). Tu kep lai de khong bao gio ho mep hinh goc.
function mayQuay(P,t){const d=doanTai(P,t),g=P.canhquay.find(c=>t>=c.t-1e-4&&t<c.t+c.d-1e-4)||{t:0,d:1,z0:1,z1:1},p=kep((t-g.t)/g.d),e=g.kieu=='lui'?1-Math.pow(1-p,4):p,z0=Math.max(1,g.z0),z1=Math.max(1,g.z1),m=Math.min(z0,z1)-1;
 return{z:noi(z0,z1,e),x:kep(g.x||0,-W/2*m,W/2*m),y:kep(g.y||0,-H/2*m,H/2*m),src:d.i+(t-d.t),clip:d.clip}}
function khung(x,P,t,V,o={}){
 const K=o.k||1;V=V||{};VE.k=K;x.save();x.setTransform(K,0,0,K,0,0);x.globalAlpha=1;x.filter='none';
 const trong=(b,v)=>t>=b.t-1e-4&&t<b.t+b.d-1e-4,mot=o.chi&&!['chu','canh'].includes(o.chi),veChu=o.chi!='canh',c=o.chi&&o.chi!='canh'?null:P.canh.find(c=>trong(c)),che=c&&CANH[c.ten].che;
 const may=im=>{const m=mayQuay(P,t);x.save();x.translate(W/2+m.x,H/2+m.y);x.scale(m.z,m.z);x.drawImage(im,-W/2,-H/2,W,H);x.restore()};
 if(o.trong)x.clearRect(0,0,W,H);else if(!che){if(V.nen)may(V.nen);else{x.fillStyle='#17121f';x.fillRect(0,0,W,H)}}
 const B=veChu?P.chu.filter(b=>t>=b.t-.05&&t<=b.t+b.d&&(!mot||b.id==o.chi)):[];
 if(!che){B.filter(b=>b.lop=='sau').forEach(b=>cum(x,b,t));if(V.nguoi&&B.some(b=>b.lop=='sau'))may(V.nguoi)}
 if(c){x.save();CANH[c.ten].ve(x,t-c.t,c.d,V,c,P);x.restore()}
 B.filter(b=>b.lop!='sau'||che).forEach(b=>cum(x,b,t));if(!o.chi)P.chop.forEach(k=>chop(x,t-k.t));x.restore()}
return{W,H,FPS,MAU,FONT,CANH,mauCua,khung,mayQuay,doanTai,hop,xep,xoa,kep,cum,chop}})();
if(typeof module!='undefined')module.exports=VE;
if(typeof window!='undefined')window.VE=VE;
