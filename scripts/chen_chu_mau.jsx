// Chay than ham nay bang MCP Premiere co lenh chay ExtendScript. Truoc do: import timeline.xml, mo sequence, tao du track V1..V8.
// Nhieu cum thi chia luot: dat $.global.TU, $.global.DEN truoc khi chay (vi du 0 va 15, roi 15 va 30).
var MG="__MG__",W=/*W*/,H=/*H*/,VIEC=[
/*VIEC*/
],VITRI=/*VITRI*/;
var s=app.project.activeSequence,TK=254016000000,log=[],i,j,m;
if(!s)return "Chua mo sequence";
var need=0;for(i=0;i<VIEC.length;i++)if(VIEC[i][3]>need)need=VIEC[i][3];
if(s.videoTracks.numTracks<need)return "Can "+need+" track video, dang co "+s.videoTracks.numTracks;
function esc(t){return t.replace(/\\/g,"\\\\").replace(/"/g,'\\"');}
function dat(p,v){var c=p.getValue();
 if(typeof v=="string"&&v.charAt(0)=="#"&&v.length==7){p.setColorValue(255,parseInt(v.substr(1,2),16),parseInt(v.substr(3,2),16),parseInt(v.substr(5,2),16),true);return;}
 if(typeof v=="string"){ // chu: gia tri la chuoi JSON, chi thay textEditValue va do dai run
  if(typeof c=="string"&&c.indexOf("textEditValue")>=0){c=c.replace(/("textEditValue"\s*:\s*)"(?:[^"\\]|\\.)*"/,function(a,b){return b+'"'+esc(v)+'"';}).replace(/("fontTextRunLength"\s*:\s*)\[[^\]]*\]/,function(a,b){return b+"["+v.length+"]";});p.setValue(c,true);}
  else p.setValue(v,true);return;}
 if(v instanceof Array){if(c&&c.length==2&&Math.abs(c[0])<=2&&Math.abs(c[1])<=2)v=[v[0]/W,v[1]/H];p.setValue(v,true);return;}
 p.setValue(v,true);}
if(typeof $.global.TU=="undefined"){$.global.TU=0;$.global.DEN=9999;}
for(i=TU;i<Math.min(DEN,VIEC.length);i++){var x=VIEC[i],t=new Time();t.ticks=String(Math.round(x[1]*30)*TK/30);
 var c=s.importMGT(MG+"/"+x[0]+".mogrt",t.ticks,x[3]-1,0);
 if(!c){log.push("LOI chen "+x[0]+" @"+x[1]);continue;}
 var e=new Time();e.ticks=String(Math.round((x[1]+x[2])*30)*TK/30);if(x[5]===0)c.end=e;
 var g=c.getMGTComponent();if(!g){log.push("LOI khong co tham so "+x[0]);continue;}
 for(j=0;j<x[4].length;j++){var ok=false;for(m=0;m<g.properties.numItems;m++){if(g.properties[m].displayName==x[4][j][0]){try{dat(g.properties[m],x[4][j][1]);ok=true;}catch(er){log.push("LOI "+x[0]+" "+x[4][j][0]+" "+er);}break;}}if(!ok)log.push("THIEU "+x[0]+" "+x[4][j][0]);}
 if(x[5]===1)for(m=0;m<c.components.numItems;m++)if(c.components[m].displayName=="Opacity"){c.components[m].properties[1].setValue(22,true);}
}
// dich vi tri clip mat nguoi va lop nguoi tach cho khop khung hinh
if(TU===0)for(i=0;i<VITRI.length;i++){var v=VITRI[i],tk=s.videoTracks[v[0]-1],ok2=false;for(j=0;j<tk.clips.numItems;j++){var cl=tk.clips[j];if(Math.abs(cl.start.seconds-v[1])<0.02){for(m=0;m<cl.components.numItems;m++)if(cl.components[m].displayName=="Motion"){cl.components[m].properties[0].setValue([v[2],v[3]],true);ok2=true;}break;}}if(!ok2)log.push("LOI vi tri V"+v[0]+" @"+v[1]);}
return VIEC.length+" muc; "+(log.length?log.join(" | "):"khong loi");
