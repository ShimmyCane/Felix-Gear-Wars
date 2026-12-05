// The map page for tools/c4_pop_sweep.js: builds one self-contained HTML string (canvas, no libraries) from the sweep's results.
'use strict';
module.exports = function (variants, maxT, made, pop) {
  const P = pop || 100;   // the population the race was run to
  const data = JSON.stringify({ made: made || '', maxSeconds: maxT, pop: P, variants: variants });
  return `<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Felix Gear Wars: free play population race</title>
<style>
body{margin:0;font:14px/1.4 Georgia,serif;background:#f3ead7;color:#3a2a14}
header{padding:12px 18px;background:#6b4a22;color:#fbf3df}h1{margin:0;font-size:20px}header p{margin:2px 0 0;font-size:13px;opacity:.9}
main{padding:12px 18px;max-width:1100px;margin:auto}h2{font-size:16px;margin:18px 0 6px;border-bottom:1px solid #c9b48a}
table{border-collapse:collapse;width:100%;font-size:13px}th,td{padding:4px 8px;border-bottom:1px solid #d9c9a3;text-align:right}th:first-child,td:first-child{text-align:left}
tr.pick{background:#ead9ae;cursor:pointer}tr{cursor:pointer}tr:hover{background:#efe1ba}
canvas{background:#fbf6e8;border:1px solid #c9b48a;border-radius:4px;max-width:100%}
.row{display:flex;flex-wrap:wrap;gap:12px}.note{font-size:12px;color:#6d5a3a}
.sw{display:inline-block;width:10px;height:10px;margin-right:5px;border-radius:2px}
</style></head><body>
<header><h1>Free play: who reaches ${P} people fastest, and stays balanced</h1>
<p>Balanced = wood, stone, planks and food above their minimum for five minutes in a row after ${P} people. Health is 1 between "enough" and six times enough; short or hoarded stock scores lower.</p></header>
<main>
<h2>The runs <span class="note">(click a row to map it)</span></h2>
<table id="tab"></table>
<h2>Balance score over time, every run</h2><canvas id="lines" width="1060" height="300"></canvas>
<h2>Population over time, every run</h2><canvas id="pop" width="1060" height="220"></canvas>
<h2>Health map: <span id="which"></span> <span class="note">(drag to turn it)</span></h2>
<div class="row"><canvas id="surf" width="620" height="380"></canvas><canvas id="heat" width="420" height="380"></canvas></div>
<p class="note">3D: time runs left to right, the five resources go back in depth, and height is health (0 to 1). Heat grid: the same, from above: green healthy, red short, blue hoarded.</p>
<h2>Training data (JSON) <span class="note">(the settings and results of every run in this sweep; the 30 s traces are in the download)</span></h2>
<p><button id="dl" style="font:inherit;padding:4px 10px;background:#6b4a22;color:#fbf3df;border:0;border-radius:4px;cursor:pointer">Download the full JSON</button> <span class="note" id="jsonmeta"></span></p>
<pre id="json" style="background:#fbf6e8;border:1px solid #c9b48a;border-radius:4px;padding:10px;max-height:420px;overflow:auto;font:12px/1.4 Menlo,Consolas,monospace;white-space:pre"></pre>
</main>
<script>
var DATA = ${data}, V = DATA.variants, POP = DATA.pop || 100, RES =['wood','stone','planks','food','home'];
var COL = ['#8b5a2b','#2f7d4f','#3b6fb6','#b5472f','#7a4fa3','#c28a1f','#2a8f98','#555'];
var sel = 0, rotY = -0.7, rotX = 0.55;
function mmss(s){return s==null?'-':Math.floor(s/60)+':'+('0'+(s%60)).slice(-2)}
function table(){
  var h='<tr><th>variant</th><th>'+POP+' people</th><th>balanced for 5 min by</th><th>mean score</th><th>score after '+POP+'</th><th>people at end</th><th>markets</th></tr>';
  V.forEach(function(v,i){h+='<tr class="'+(i==sel?'pick':'')+'" onclick="pick('+i+')"><td><span class="sw" style="background:'+COL[i%COL.length]+'"></span>'+v.name+'</td><td>'+mmss(v.t100)+'</td><td>'+mmss(v.balancedAt)+'</td><td>'+(v.avgScore==null?'-':v.avgScore)+'</td><td>'+(v.scoreAfter100==null?'-':v.scoreAfter100)+'</td><td>'+v.people+'</td><td>'+v.markets+'</td></tr>'});
  document.getElementById('tab').innerHTML=h;
}
function pick(i){sel=i;table();draw()}
function axes(c,x,y,w,h,maxX,maxY,label){
  c.strokeStyle='#c9b48a';c.fillStyle='#6d5a3a';c.font='11px Georgia';
  for(var i=0;i<=4;i++){var yy=y+h-h*i/4;c.beginPath();c.moveTo(x,yy);c.lineTo(x+w,yy);c.stroke();c.fillText(Math.round(maxY*i/4),x-30,yy+3)}
  for(var j=0;j<=6;j++){var xx=x+w*j/6;c.fillText(mmss(Math.round(maxX*j/6)),xx-10,y+h+14)}
  c.fillText(label,x,y-6);
}
function lineChart(id,key,maxY,label){
  var cv=document.getElementById(id),c=cv.getContext('2d');c.clearRect(0,0,cv.width,cv.height);
  var x=40,y=22,w=cv.width-60,h=cv.height-50,mx=0;V.forEach(function(v){v.trace.forEach(function(p){mx=Math.max(mx,p.t)})});mx=mx||1;
  axes(c,x,y,w,h,mx,maxY,label);
  V.forEach(function(v,i){c.strokeStyle=COL[i%COL.length];c.lineWidth=i==sel?3:1.5;c.globalAlpha=i==sel?1:.6;c.beginPath();
    v.trace.forEach(function(p,k){var px=x+w*p.t/mx,py=y+h-h*Math.min(p[key],maxY)/maxY;k?c.lineTo(px,py):c.moveTo(px,py)});c.stroke();
    if(v.t100!=null){var tx=x+w*v.t100/mx;c.globalAlpha=.8;c.fillStyle=COL[i%COL.length];c.beginPath();c.arc(tx,y+h-h*Math.min(key=='people'?POP:100,maxY)/maxY,3,0,7);if(key=='people')c.fill()}
    c.globalAlpha=1;c.lineWidth=1});
  if(key=='people'){c.strokeStyle='#999';c.setLineDash([4,4]);var yy=y+h-h*POP/maxY;c.beginPath();c.moveTo(x,yy);c.lineTo(x+w,yy);c.stroke();c.setLineDash([])}
}
function heatColor(v){ // green healthy, red short; hoarding handled by the sign of the second channel
  var r=Math.round(220*(1-v)+40*v),g=Math.round(70*(1-v)+170*v),b=Math.round(60*(1-v)+80*v);return 'rgb('+r+','+g+','+b+')'}
function heat(){
  var cv=document.getElementById('heat'),c=cv.getContext('2d');c.clearRect(0,0,cv.width,cv.height);
  var tr=V[sel].trace;if(!tr.length)return;var x=60,y=20,w=cv.width-80,h=cv.height-60,cw=w/tr.length,ch=h/RES.length;
  RES.forEach(function(k,ri){tr.forEach(function(p,ti){var v=p.health[k];c.fillStyle=heatColor(v);
    if(k!='home'&&k!='planks'){var raw=p[k=='food'?'food':k],tgt={wood:30+.5*p.people,stone:30+.3*p.people,food:1.5*p.people}[k];if(raw/tgt>6)c.fillStyle='rgb(70,110,190)'}
    c.fillRect(x+ti*cw,y+ri*ch,cw+1,ch-2)});c.fillStyle='#3a2a14';c.font='12px Georgia';c.fillText(k,6,y+ri*ch+ch/2+4)});
  c.fillStyle='#6d5a3a';c.font='11px Georgia';for(var j=0;j<=4;j++){var tt=tr[tr.length-1].t*j/4;c.fillText(mmss(Math.round(tt)),x+w*j/4-10,y+h+16)}
  var tr2=V[sel];c.fillStyle='#3a2a14';c.fillText('red: short   green: healthy   blue: hoarded',x,cv.height-8);
}
function project(px,py,pz,cx,cy,s){ // x time, y height, z resource depth
  var ca=Math.cos(rotY),sa=Math.sin(rotY),cb=Math.cos(rotX),sb=Math.sin(rotX);
  var x1=px*ca-pz*sa,z1=px*sa+pz*ca,y1=py*cb-z1*sb,z2=py*sb+z1*cb;return [cx+x1*s,cy-y1*s,z2]}
function surf(){
  var cv=document.getElementById('surf'),c=cv.getContext('2d');c.clearRect(0,0,cv.width,cv.height);
  var tr=V[sel].trace;if(tr.length<2)return;var n=tr.length,cx=cv.width/2,cy=cv.height*.6,s=cv.width*.27;
  function pt(ti,ri,v){return project(ti/(n-1)*2-1,v*0.8,(ri/(RES.length-1))*2-1,cx,cy,s)}
  var lanes=RES.map(function(k,ri){return {ri:ri,z:pt(n/2,ri,0)[2]}}).sort(function(a,b){return b.z-a.z});
  lanes.forEach(function(L){var ri=L.ri,k=RES[ri];
    for(var ti=0;ti<n-1;ti++){var a=pt(ti,ri,tr[ti].health[k]),b=pt(ti+1,ri,tr[ti+1].health[k]),b0=pt(ti+1,ri,0),a0=pt(ti,ri,0);
      var raw=(tr[ti].health[k]+tr[ti+1].health[k])/2;c.fillStyle=heatColor(raw);c.strokeStyle=heatColor(raw);
      c.beginPath();c.moveTo(a0[0],a0[1]);c.lineTo(a[0],a[1]);c.lineTo(b[0],b[1]);c.lineTo(b0[0],b0[1]);c.closePath();c.fill();c.stroke()}
    c.strokeStyle='#3a2a14';c.lineWidth=1.5;c.beginPath();for(var t2=0;t2<n;t2++){var q=pt(t2,ri,tr[t2].health[k]);t2?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1])}c.stroke();c.lineWidth=1;
    var lab=pt(n-1,ri,0);c.fillStyle='#3a2a14';c.font='12px Georgia';c.fillText(k,lab[0]+8,lab[1]+4)});
  c.strokeStyle='#8a7550';var o=pt(0,0,0),e=pt(n-1,0,0),o2=pt(0,RES.length-1,0),e2=pt(n-1,RES.length-1,0);
  c.beginPath();c.moveTo(o[0],o[1]);c.lineTo(e[0],e[1]);c.lineTo(e2[0],e2[1]);c.lineTo(o2[0],o2[1]);c.closePath();c.stroke();
  c.fillStyle='#6d5a3a';c.font='11px Georgia';c.fillText('0:00',o[0]-10,o[1]+16);c.fillText(mmss(tr[n-1].t),e[0]-10,e[1]+16);
}
function draw(){document.getElementById('which').textContent=V[sel].name;lineChart('lines','score',100,'balance score');lineChart('pop','people',Math.max(Math.ceil(POP*1.2),Math.max.apply(null,V.map(function(v){return v.people}))),'people (dashed: '+POP+')');heat();surf()}
var drag=null,sc=document.getElementById('surf');
sc.onmousedown=function(e){drag=[e.clientX,e.clientY]};window.onmouseup=function(){drag=null};
window.onmousemove=function(e){if(!drag)return;rotY+=(e.clientX-drag[0])*.01;rotX=Math.max(.05,Math.min(1.4,rotX+(e.clientY-drag[1])*.01));drag=[e.clientX,e.clientY];surf()};
sc.addEventListener('touchstart',function(e){drag=[e.touches[0].clientX,e.touches[0].clientY]});
sc.addEventListener('touchmove',function(e){if(!drag)return;e.preventDefault();var t=e.touches[0];rotY+=(t.clientX-drag[0])*.01;rotX=Math.max(.05,Math.min(1.4,rotX+(t.clientY-drag[1])*.01));drag=[t.clientX,t.clientY];surf()},{passive:false});
// The training data as text: every run's settings and results, without the traces (the download has them).
function summary(){
  return {made:DATA.made,maxSeconds:DATA.maxSeconds,runs:V.map(function(v){return {name:v.name,tune:v.tune,scale:v.scale,t100:v.t100,balancedAt:v.balancedAt,avgScore:v.avgScore,scoreAfter100:v.scoreAfter100,people:v.people,markets:v.markets,caravans:v.caravans,coins:v.coins,error:v.error,traceSamples:v.trace.length}})};
}
function jsonView(){
  document.getElementById('json').textContent=JSON.stringify(summary(),null,2);
  document.getElementById('jsonmeta').textContent=V.length+' runs, sweep made '+(DATA.made||'(unknown)')+', '+DATA.maxSeconds+' s limit';
  document.getElementById('dl').onclick=function(){var a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(DATA,null,1)],{type:'application/json'}));a.download='training-results.json';a.click()};
}
table();draw();jsonView();
</script></body></html>
`;
};
