// tao_bo_chu.jsx - dung bo chu/nen/chop sang talking head trong After Effects va xuat .mogrt
// Chay: trong ae_run_extendscript dat  var OUT="/duong/dan/mogrt", AEP="/duong/dan/bo_chu.aep";  roi $.evalFile(file nay)
// Chi chay khi AE dang mo project TRONG. ES3: khong JSON, khong let/const.
var W=1080,H=1920,FPS=30,DUR=8,LOG=[];
function has(ps){try{return app.fonts.getFontsByPostScriptName(ps).length>0;}catch(e){return false;}}
function pick(a){for(var i=0;i<a.length;i++)if(has(a[i]))return a[i];return a[a.length-1];}
var F={
 hhDam:pick(["LeagueSpartan-SemiBold","Futura-Bold","Inter-Bold"]),
 hhVua:pick(["InterTight-Medium","Inter-Medium"]),
 serif:pick(["PlayfairDisplay-SemiBoldItalic","PlayfairDisplayItalic-SemiBoldItalic","PlayfairDisplay-Italic","Georgia-BoldItalic"]),
 sans:pick(["InterTight-Medium","Inter-Medium","HelveticaNeue-Medium"]),
 sansDam:pick(["InterTight-ExtraBold","Inter-ExtraBold","Inter-Bold","HelveticaNeue-Bold"])};
function hex(h){return [parseInt(h.substr(0,2),16)/255,parseInt(h.substr(2,2),16)/255,parseInt(h.substr(4,2),16)/255,1];}
function comp(n,d){return app.project.items.addComp(n,W,H,1,d||DUR,FPS);}
function ctl(c){var n=c.layers.addNull(c.duration);n.name="DIEU_KHIEN";n.enabled=true;n.property("ADBE Transform Group").property("ADBE Anchor Point").setValue([0,0]);n.property("ADBE Transform Group").property("ADBE Position").setValue([W/2,H/2]);return n;}
function add(n,mn,name,val,c){var e=n.property("ADBE Effect Parade").addProperty(mn);e.name=name;e.property(1).setValue(val);var p=n.property("ADBE Effect Parade").property(name).property(1);if(p.canAddToMotionGraphicsTemplate(c))p.addToMotionGraphicsTemplateAs(c,name);else LOG.push("KHONG DUA DUOC "+name);}
function sl(n,name,v,c){add(n,"ADBE Slider Control",name,v,c);}
function co(n,name,h,c){add(n,"ADBE Color Control",name,hex(h),c);}
function pt(n,name,v,c){add(n,"ADBE Point Control",name,v,c);}
var K='var c=thisComp.layer("DIEU_KHIEN"),f=thisComp.frameDuration;';
// chu hien tung tu: mo dan + het nhoe + truot len; ra: mo + nhoe
function anim(L,vao,theoChu,dy){
 var A=L.property("ADBE Text Properties").property("ADBE Text Animators").addProperty("ADBE Text Animator");A.name="Vao_Ra";
 var P=A.property("ADBE Text Animator Properties");
 P.addProperty("ADBE Text Opacity").setValue(0);
 var KV='var kv=0;try{kv=Math.round(thisComp.layer("DIEU_KHIEN").effect("Kiểu vào (0-1-2)")(1).value)}catch(e){}';
 var to=dy>=20;
 P.addProperty("ADBE Text Position 3D").setValue([0,dy,0]);P.addProperty("ADBE Text Blur").setValue(to?[34,34]:[18,18]);
 if(to&&!theoChu){P.property("ADBE Text Position 3D").expression=KV+'kv==2?[-190,0,0]:(kv==1?[0,0,0]:[0,'+dy+',0])';P.addProperty("ADBE Text Scale 3D").setValue([100,100,100]);P.property("ADBE Text Scale 3D").expression=KV+'kv==1?[175,175,100]:[100,100,100]';}
 var S=A.property("ADBE Text Selectors").addProperty("ADBE Text Expressible Selector");
 S.property("ADBE Text Range Type2").setValue(theoChu?2:3);
 S.property("ADBE Text Expressible Amount").expression=K+'var s=c.effect("'+vao+'")(1),st=c.effect("Cách mỗi từ (khung)")(1)*f*'+(theoChu?'0.25':'1')+',d=c.effect("Độ dài vào (khung)")(1)*f,o=c.effect("Ra (giây)")(1);'+
 'var a=100*(1-easeOut(time,s+(textIndex-1)*st,s+(textIndex-1)*st+d,0,1)),b=100*easeIn(time,o,o+6*f,0,1),m=Math.max(a,b);[m,m,m];';
 return A;}
// mau: loe mau sang luc vua hien roi lang ve mau chinh
function mau(L,ten,vao,loe){
 var T=L.property("ADBE Text Properties").property("ADBE Text Animators"),A=T.addProperty("ADBE Text Animator");A.name="Mau";
 A.property("ADBE Text Animator Properties").addProperty("ADBE Text Fill Color").expression='thisComp.layer("DIEU_KHIEN").effect("'+ten+'")(1)';
 A.property("ADBE Text Selectors").addProperty("ADBE Text Selector");
 if(!loe)return;
 var B=T.addProperty("ADBE Text Animator");B.name="Loe";
 B.property("ADBE Text Animator Properties").addProperty("ADBE Text Fill Color").expression='thisComp.layer("DIEU_KHIEN").effect("Màu loé")(1)';
 var S=B.property("ADBE Text Selectors").addProperty("ADBE Text Expressible Selector");S.property("ADBE Text Range Type2").setValue(3);
 S.property("ADBE Text Expressible Amount").expression=K+'var s=c.effect("'+vao+'")(1)+(textIndex-1)*c.effect("Cách mỗi từ (khung)")(1)*f;var m=100*(1-ease(time,s+4*f,s+13*f,0,1));[m,m,m];';}
// long chu: dai 4 mau, loe trang luc vua hien roi lang mau (chu goc trang, dai mau hien dan)
function dai(L,vao){
 var g=L.property("ADBE Effect Parade").addProperty("ADBE 4ColorGradient");g.name="Dai mau";
 var P=[[0.02,-0.95],[0.42,0.0],[0.62,-0.95],[0.98,0.25]],M=["Màu sáng","Màu từ khoá","Màu sáng","Màu sâu"],i;
 for(i=0;i<4;i++){var q=g.property("ADBE 4ColorGradient-000"+(1+i*2)),m=g.property("ADBE 4ColorGradient-000"+(2+i*2));
  q.expression='var r=sourceRectAtTime(thisComp.layer("DIEU_KHIEN").effect("Ra (giây)")(1)-0.05,false),s=text.sourceText.style.fontSize*0.8;[r.left+r.width*'+P[i][0]+',s*'+P[i][1]+']';
  m.expression='thisComp.layer("DIEU_KHIEN").effect("'+M[i]+'")(1)';}
 g.property("ADBE 4ColorGradient-0009").setValue(100);
 g.property("ADBE 4ColorGradient-0013").expression='var c=thisComp.layer("DIEU_KHIEN"),s=c.effect("'+vao+'")(1);linear(time,s+0.1,s+0.5,25,100)';}
function sang(L,tenMau,nho){
 var E=L.property("ADBE Effect Parade"),r=[26,95],i;
 for(i=0;i<2;i++){var g=E.addProperty("ADBE Drop Shadow");g.name="Quang "+(i+1);g.property(1).expression='thisComp.layer("DIEU_KHIEN").effect("'+tenMau+'")(1)';g.property(2).expression='thisComp.layer("DIEU_KHIEN").effect("'+(nho?"Sáng chữ nhỏ (%)":"Phát sáng (%)")+'")(1)*'+(i?1.5:2.0);g.property(4).setValue(0);g.property(5).setValue(r[i]);}
 var d=E.addProperty("ADBE Drop Shadow");d.name="Bong toi";d.property(2).setValue(110);d.property(4).setValue(6);d.property(5).setValue(38);}
function chu(c,ten,txt,font,size,just,track,nhan){
 var L=c.layers.addText(txt);L.name=ten;var S=L.property("ADBE Text Properties").property("ADBE Text Document"),t=S.value;
 t.resetCharStyle();t.font=font;t.fontSize=size;t.tracking=track;t.fillColor=[1,1,1];t.applyFill=true;t.applyStroke=false;t.justification=just;S.setValue(t);
 L.motionBlur=true;L.parent=c.layer("DIEU_KHIEN");L.property("ADBE Transform Group").property("ADBE Position").setValue([0,0]);
 if(S.canAddToMotionGraphicsTemplate(c))S.addToMotionGraphicsTemplateAs(c,nhan);return L;}
function pos(L,ex){L.property("ADBE Transform Group").property("ADBE Position").expression=ex;}
var R='var k=thisComp.layer("TU_KHOA"),T=thisComp.layer("DIEU_KHIEN").effect("Ra (giây)")(1)-0.05,r=k.sourceRectAtTime(T,false),me=sourceRectAtTime(T,false);';
function chan(L){ // mo chan chu bang mask canh duoi - ky thuat overlapping
 var m=L.property("ADBE Mask Parade").addProperty("ADBE Mask Atom");m.name="Mo_chan";
 var s=new Shape();s.vertices=[[-2000,-2000],[2000,-2000],[2000,2000],[-2000,2000]];s.closed=true;m.property("ADBE Mask Shape").setValue(s);
 m.property("ADBE Mask Shape").expression='var v=thisComp.layer("DIEU_KHIEN").effect("Mờ chân chữ (px)")(1),y=v<1?2000:-v*0.12;createPath([[-2000,-2000],[2000,-2000],[2000,y],[-2000,y]],[],[],true);';
 m.property("ADBE Mask Feather").expression='var v=thisComp.layer("DIEU_KHIEN").effect("Mờ chân chữ (px)")(1);[0,v];';}
function khung(n){var t=n.property("ADBE Transform Group");t.property("ADBE Position").expression='effect("Vị trí")(1)';t.property("ADBE Scale").expression='var s=effect("Cỡ (50 = 100%)")(1)*2*(1+0.022*time);[s,s]';t.property("ADBE Opacity").setValue(100);}
function chung(n,c,p,ra){sl(n,"Ra (giây)",ra,c);pt(n,"Vị trí",p,c);sl(n,"Cỡ (50 = 100%)",50,c);sl(n,"Cách mỗi từ (khung)",4,c);sl(n,"Độ dài vào (khung)",5,c);sl(n,"Phát sáng (%)",40,c);sl(n,"Sáng chữ nhỏ (%)",12,c);}

// 1) cum chong chu 3 dong: dan - TU KHOA - duoi
function chong(ten,fk,fn,sk,sn,trk,mauK,hi,sau,p,g,tung){
 var c=comp(ten);c.motionBlur=true;var n=ctl(c);
 var k0;
 chu(c,"DUOI","người xem vào",fn,sn,ParagraphJustification.LEFT_JUSTIFY,-55,"Dòng 3 (nhỏ)");
 k0=chu(c,"TU_KHOA","câu chuyện",fk,sk,ParagraphJustification.CENTER_JUSTIFY,trk,"Dòng 2 (từ khoá)");
 chu(c,"DAN","mà vẫn cuốn",fn,sn,ParagraphJustification.LEFT_JUSTIFY,-55,"Dòng 1 (nhỏ)");
 sl(n,"Dòng 1 vào (giây)",0,c);sl(n,"Dòng 2 vào (giây)",0.35,c);sl(n,"Dòng 3 vào (giây)",0.8,c);chung(n,c,p,4);
 co(n,"Màu từ khoá",mauK,c);co(n,"Màu sáng",hi,c);co(n,"Màu sâu",sau,c);co(n,"Màu quầng",sau,c);co(n,"Màu chữ nhỏ","FAFAFA",c);sl(n,"Mờ chân chữ (px)",55,c);if(!tung)sl(n,"Kiểu vào (0-1-2)",0,c);sl(n,"Lệch dòng 1 (%)",8,c);sl(n,"Lệch dòng 3 (%)",92,c);khung(n);
 pos(c.layer("DAN"),R+'[r.left+r.width*thisComp.layer("DIEU_KHIEN").effect("Lệch dòng 1 (%)")(1)/100,-'+(sk*g[0])+'];');
 pos(c.layer("DUOI"),R+'[r.left+r.width*thisComp.layer("DIEU_KHIEN").effect("Lệch dòng 3 (%)")(1)/100-me.width,'+(sk*g[1])+'];');
 mau(c.layer("DAN"),"Màu chữ nhỏ","",false);mau(c.layer("DUOI"),"Màu chữ nhỏ","",false);dai(k0,"Dòng 2 vào (giây)");
 anim(c.layer("DAN"),"Dòng 1 vào (giây)",false,14);anim(k0,"Dòng 2 vào (giây)",tung,tung?70:36);anim(c.layer("DUOI"),"Dòng 3 vào (giây)",false,14);
 sang(k0,"Màu quầng");sang(c.layer("DAN"),"Màu chữ nhỏ",true);sang(c.layer("DUOI"),"Màu chữ nhỏ",true);chan(k0);
 // chu nho nam tren tu khoa
 c.layer("DAN").moveToBeginning();c.layer("DUOI").moveToBeginning();return c;}
// 2) sub mot dong hien tung tu
function sub(ten,fn,sz){var c=comp(ten),n=ctl(c),L;c.motionBlur=true;L=chu(c,"TU_KHOA","các bạn chuẩn bị cho mình",fn,sz,ParagraphJustification.CENTER_JUSTIFY,-55,"Câu");
 sl(n,"Vào (giây)",0,c);chung(n,c,[W/2,1290],3);co(n,"Màu chữ","FAFAFA",c);khung(n);mau(L,"Màu chữ","",false);anim(L,"Vào (giây)",false,10);sang(L,"Màu chữ",true);return c;}
// 3) tieu de hai tang: tang tren roi xuong, tang duoi dang len, de lot sau dau nguoi
function tieude(){var c=comp("TH03_TieuDe_2Tang"),n=ctl(c),a,b;c.motionBlur=true;
 a=chu(c,"TU_KHOA","talking head",F.serif,176,ParagraphJustification.CENTER_JUSTIFY,-45,"Tầng trên");
 b=chu(c,"TANG_DUOI","VIDEO",F.sansDam,222,ParagraphJustification.CENTER_JUSTIFY,-40,"Tầng dưới");
 sl(n,"Vào (giây)",0,c);sl(n,"Ra (giây)",3,c);pt(n,"Vị trí",[W/2,400],c);sl(n,"Cỡ (50 = 100%)",50,c);sl(n,"Phát sáng (%)",30,c);co(n,"Màu từ khoá","B18CFF",c);co(n,"Màu sáng","EFE4FF",c);co(n,"Màu sâu","6F45EA",c);co(n,"Màu tầng dưới","FAFAFA",c);sl(n,"Mờ chân chữ (px)",46,c);khung(n);
 var m=function(L,y0,y1,d){pos(L,'var c=thisComp.layer("DIEU_KHIEN"),s=c.effect("Vào (giây)")(1)+'+d+';[0,easeOut(time,s,s+0.5,'+y0+','+y1+')]');
  L.property("ADBE Transform Group").property("ADBE Opacity").expression='var c=thisComp.layer("DIEU_KHIEN"),s=c.effect("Vào (giây)")(1)+'+d+',o=c.effect("Ra (giây)")(1);Math.min(ease(time,s,s+0.2,0,100),ease(time,o,o+0.2,100,0))';
  var e=L.property("ADBE Effect Parade").addProperty("ADBE Box Blur2");e.property(1).expression='var c=thisComp.layer("DIEU_KHIEN"),s=c.effect("Vào (giây)")(1)+'+d+',o=c.effect("Ra (giây)")(1);Math.max(easeOut(time,s,s+0.35,26,0),ease(time,o,o+0.2,0,18))';e.property(3).setValue(3);};
 m(a,-420,0,0.03);m(b,520,170,0);dai(a,"Vào (giây)");mau(b,"Màu tầng dưới","",false);sang(a,"Màu sâu");sang(b,"Màu sâu");chan(a);b.moveToBeginning();return c;}
// 4) chu cong om dau
function cong(){var c=comp("TH04_ChuCong"),n=ctl(c),L;c.motionBlur=true;L=chu(c,"TU_KHOA","mình gửi ngay cho bạn",F.sans,66,ParagraphJustification.CENTER_JUSTIFY,-20,"Câu");
 sl(n,"Vào (giây)",0,c);chung(n,c,[W/2,820],4);co(n,"Màu chữ","FAFAFA",c);sl(n,"Bán kính (x10 px)",40,c);khung(n);
 var m=L.property("ADBE Mask Parade").addProperty("ADBE Mask Atom"),s=new Shape();s.vertices=[[-380,0],[0,-380],[380,0]];s.inTangents=[[0,0],[-210,0],[0,-210]];s.outTangents=[[0,-210],[210,0],[0,0]];s.closed=false;
 m.property("ADBE Mask Shape").setValue(s);m.maskMode=MaskMode.NONE;
 m.property("ADBE Mask Shape").expression='var R=thisComp.layer("DIEU_KHIEN").effect("Bán kính (x10 px)")(1)*10,k=R*0.5523;createPath([[-R,0],[0,-R],[R,0]],[[0,0],[-k,0],[0,-k]],[[0,-k],[k,0],[0,0]],false);';
 L.property("ADBE Text Properties").property("ADBE Text Path Options").property("ADBE Text Path").setValue(1);
 mau(L,"Màu chữ","",false);anim(L,"Vào (giây)",false,14);sang(L,"Màu chữ");return c;}
// 5) muc danh so tren nen do hoa
function so(){var c=comp("TH05_DanhSo"),n=ctl(c),k,a,b;c.motionBlur=true;
 a=chu(c,"NHAN","font có chân:",F.sans,46,ParagraphJustification.LEFT_JUSTIFY,-50,"Nhãn nhỏ");k=chu(c,"TU_KHOA","Playfair Display",F.serif,150,ParagraphJustification.CENTER_JUSTIFY,-40,"Tên mục");b=chu(c,"SO","01",F.sans,58,ParagraphJustification.LEFT_JUSTIFY,-20,"Số");
 sl(n,"Vào (giây)",0,c);chung(n,c,[W/2,990],2);co(n,"Màu chữ","FAFAFA",c);khung(n);
 pos(a,R+'[r.left,-165]');pos(b,R+'[r.left+r.width-me.width,120]');
 var i,Z=[a,k,b];for(i=0;i<3;i++){mau(Z[i],"Màu chữ","",false);anim(Z[i],"Vào (giây)",false,12);sang(Z[i],"Màu chữ");}return c;}
// 6) nen do hoa chuyen dong cham
function nen(){var c=comp("TH06_NenDong",20),n=ctl(c),s;s=c.layers.addSolid([0,0,0],"NEN",W,H,1,20);s.moveToEnd();
 co(n,"Màu tối","07100F",c);co(n,"Màu quầng","127A5E",c);sl(n,"Tốc độ",1,c);sl(n,"Độ gắt",140,c);
 var E=s.property("ADBE Effect Parade"),f=E.addProperty("ADBE Fractal Noise");
 f.property("ADBE Fractal Noise-0001").setValue(1);f.property("ADBE Fractal Noise-0002").setValue(4);
 f.property("ADBE Fractal Noise-0004").expression='thisComp.layer("DIEU_KHIEN").effect("Độ gắt")(1)';f.property("ADBE Fractal Noise-0005").setValue(-22);
 f.property("ADBE Fractal Noise-0010").setValue(900);f.property("ADBE Fractal Noise-0015").setValue(1.6);
 f.property("ADBE Fractal Noise-0023").expression='time*28*thisComp.layer("DIEU_KHIEN").effect("Tốc độ")(1)';
 E.addProperty("ADBE Box Blur2").property(1).setValue(70);E.property(2).property(4).setValue(true);
 var t=E.addProperty("ADBE Tint");t.property(1).expression='thisComp.layer("DIEU_KHIEN").effect("Màu tối")(1)';t.property(2).expression='thisComp.layer("DIEU_KHIEN").effect("Màu quầng")(1)';return c;}
// 7) chop sang ro sang: do -> cam -> trang -> tat. Dat tren track tren cung, blend Screen, diem trang trung vet cat
function chop(){var c=comp("TH07_ChopSang",10/30),n=ctl(c),i,k=[0,1,2,3,4,5,7,10],o=[0,35,70,100,100,70,35,0],m=["6A1010","A8261A","E98A1E","FFE9A8","FFFFFF","F9A83A","C2451C","5A1008"],s=c.layers.addSolid([1,1,1],"SANG",W,H,1,10/30);s.moveToEnd();
 sl(n,"Độ mạnh (%)",100,c);var e=s.property("ADBE Effect Parade").addProperty("ADBE Fill"),q=e.property("ADBE Fill-0002"),p=s.property("ADBE Effect Parade").addProperty("ADBE Slider Control");p.name="moc";
 q=s.property("ADBE Effect Parade").property(1).property("ADBE Fill-0002");p=s.property("ADBE Effect Parade").property(2).property(1);
 for(i=0;i<8;i++){q.setValueAtTime(k[i]/30,hex(m[i]));p.setValueAtTime(k[i]/30,o[i]);}
 s.property("ADBE Transform Group").property("ADBE Opacity").expression='effect("moc")(1)*thisComp.layer("DIEU_KHIEN").effect("Độ mạnh (%)")(1)/100';return c;}

// 8) vien nhan: chu trang tren nen mau bo tron, bat len
function pill(){var c=comp("TH08_VienNhan"),n=ctl(c),v,G,r,f,L,i,Z;c.motionBlur=true;
 v=c.layers.addShape();v.name="VIEN";v.parent=n;G=v.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group").property("ADBE Vectors Group");
 r=G.addProperty("ADBE Vector Shape - Rect");f=G.addProperty("ADBE Vector Graphic - Fill");
 G.property(1).property("ADBE Vector Rect Size").expression='var t=thisComp.layer("TU_KHOA").sourceRectAtTime(1,false);[t.width+64,86]';
 G.property(1).property("ADBE Vector Rect Roundness").setValue(43);G.property(2).property("ADBE Vector Fill Color").expression='thisComp.layer("DIEU_KHIEN").effect("Màu nền")(1)';
 L=chu(c,"TU_KHOA","video như vậy",F.sansDam,50,ParagraphJustification.CENTER_JUSTIFY,-40,"Chữ");
 sl(n,"Vào (giây)",0,c);sl(n,"Ra (giây)",3,c);pt(n,"Vị trí",[W/2,1240],c);sl(n,"Cỡ (50 = 100%)",50,c);co(n,"Màu chữ","FAFAFA",c);co(n,"Màu nền","8C3CF0",c);khung(n);mau(L,"Màu chữ","",false);
 pos(L,'[0,18]');var vg=v.property("ADBE Effect Parade").addProperty("ADBE Drop Shadow");vg.property(1).expression='thisComp.layer("DIEU_KHIEN").effect("Màu nền")(1)';vg.property(2).setValue(200);vg.property(4).setValue(0);vg.property(5).setValue(55);Z=[v,c.layer("TU_KHOA")];
 for(i=0;i<2;i++){var t=Z[i].property("ADBE Transform Group");if(!i)t.property("ADBE Position").setValue([0,0]);
  t.property("ADBE Scale").expression='var c=thisComp.layer("DIEU_KHIEN"),f=thisComp.frameDuration,s=c.effect("Vào (giây)")(1),k=time<s+4*f?easeOut(time,s,s+4*f,55,107):ease(time,s+4*f,s+8*f,107,100);[k,k]';
  t.property("ADBE Opacity").expression='var c=thisComp.layer("DIEU_KHIEN"),f=thisComp.frameDuration,s=c.effect("Vào (giây)")(1),o=c.effect("Ra (giây)")(1);Math.min(linear(time,s,s+3*f,0,100),linear(time,o,o+5*f,100,0))';}
 return c;}

if(app.project.numItems>0)throw new Error("AE dang mo project co noi dung. Mo project trong roi chay lai.");
var C=[chong("TH01A_ChongChu_LeagueSpartan",F.hhDam,F.sans,190,65,-45,"3DF5A0","D2FFE6","12B36A",[W/2,1240],[0.74,0.506],false),
 chong("TH01B_ChongChu_Playfair",F.serif,F.sans,190,65,-45,"FF9A62","FFE3CF","E0562A",[W/2,1240],[0.74,0.506],false),
 chong("TH01C_ChongChu_InterTight",F.sansDam,F.sans,190,65,-50,"B18CFF","EFE4FF","6F45EA",[W/2,1240],[0.74,0.506],false),
 chong("TH01D_ChongChu_RoiTungChu",F.serif,F.sans,190,65,-45,"FF9A62","FFE3CF","E0562A",[W/2,1240],[0.74,0.506],true),
 sub("TH02_Sub_TungTu",F.sans,50),tieude(),cong(),so(),nen(),chop(),pill()];
var TEN=["TH01A_ChongChu_LeagueSpartan","TH01B_ChongChu_Playfair","TH01C_ChongChu_InterTight","TH01D_ChongChu_RoiTungChu","TH02_Sub_TungTu","TH03_TieuDe_2Tang","TH04_ChuCong","TH05_DanhSo","TH06_NenDong","TH07_ChopSang","TH08_VienNhan"];
function tim(n){for(var j=1;j<=app.project.numItems;j++){var x=app.project.item(j);if(x instanceof CompItem&&x.name==n)return x;}return null;}
var i,D=new Folder(OUT);if(!D.exists)D.create();
app.project.save(new File(AEP));
for(i=0;i<TEN.length;i++){try{var cc=tim(TEN[i]);cc.motionGraphicsTemplateName=TEN[i];app.project.save(new File(AEP));cc=tim(TEN[i]);var ok=cc.exportAsMotionGraphicsTemplate(true,OUT);LOG.push((ok?"XUAT ":"LOI XUAT ")+TEN[i]);}catch(e){LOG.push("LOI "+TEN[i]+" "+e.toString());}}
app.project.save(new File(AEP));
var KQ=[];for(i=0;i<LOG.length;i++)if(/XUAT|LOI|KHONG/.test(LOG[i]))KQ.push(LOG[i]);
"fonts "+F.hhDam+","+F.hhVua+","+F.serif+","+F.sans+","+F.sansDam+" | "+KQ.join(" | ");
