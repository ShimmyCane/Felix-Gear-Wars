#!/usr/bin/env node
// The free-play genealogy page: every round's settings in one place. It reads research/campaign4-pop-runs.json (the history) and
// the round files planning/campaign4/pop-maps/<tag>.json (the 30 s traces), and writes one self-contained page (no libraries):
// the mean time to 100 people per setting and round, the balance score and population over time for a chosen setting (its six
// valleys), the table of changed weights, and the JSON the charts were drawn from.
//   node tools/c4_genealogy_chart.js [--tags R1-...,R2-...] [--out planning/campaign4/pop-maps/genealogy.html]
'use strict';
const fs = require('fs');
const path = require('path');
const arg = (n, d) => { const i = process.argv.indexOf('--' + n); return i < 0 ? d : process.argv[i + 1]; };
const ROOT = path.join(__dirname, '..');
const hist = JSON.parse(fs.readFileSync(path.join(ROOT, 'research', 'campaign4-pop-runs.json'), 'utf8'));
const OUT = path.resolve(arg('out', path.join(ROOT, 'planning', 'campaign4', 'pop-maps', 'genealogy.html')));
const tags = arg('tags') ? arg('tags').split(',') : hist.sweeps.map(function (s) { return s.tag; }).filter(function (t) { return /^R\d/.test(t); });
const defaults = require('./c4_harness.js').D.ASSIST.tune;
const settingOf = function (n) { return String(n).split(' | ')[0]; };
const mean = function (a) { return a.length ? a.reduce(function (x, y) { return x + y; }, 0) / a.length : null; };
const changedOf = function (r) { if (r.changed) return r.changed; const c = {}; Object.keys(r.tune || {}).forEach(function (k) { if (r.tune[k] !== defaults[k]) c[k] = r.tune[k]; }); return c; };
const rows = [], runs = [];
tags.forEach(function (tag) {
  const s = hist.sweeps.find(function (x) { return x.tag === tag; });
  if (!s) return;
  const groups = {};
  s.rows.forEach(function (r) { const k = settingOf(r.name); (groups[k] = groups[k] || []).push(r); });
  Object.keys(groups).forEach(function (k) {
    const g = groups[k], t = g.map(function (r) { return r.t100; }).filter(function (x) { return x != null; });
    rows.push({ round: tag, setting: k, valleys: g.length, reached: t.length, meanT100: Math.round(mean(t)), worstT100: Math.max.apply(null, t),
      balanced: g.filter(function (r) { return r.balancedAt != null; }).length, meanScore: Math.round(mean(g.map(function (r) { return r.avgScore; }).filter(function (x) { return x != null; }))),
      changed: changedOf(g[0]), note: g[0].note || s.note || '' });
  });
  // the traces: from the round's file, every setting and valley (score and people every 30 s)
  const file = path.join(ROOT, 'planning', 'campaign4', 'pop-maps', tag + '.json');
  if (!fs.existsSync(file)) return;
  JSON.parse(fs.readFileSync(file, 'utf8')).variants.forEach(function (v) {
    runs.push({ round: tag, setting: settingOf(v.name), valley: (v.name.match(/w(\d)$/) || [, '?'])[1], t100: v.t100, balancedAt: v.balancedAt,
      trace: (v.trace || []).map(function (p) { return [p.t, p.score, p.people, p.wood, p.stone, p.planks, p.food]; }) });
  });
});
const data = JSON.stringify({ made: new Date().toISOString().slice(0, 10), rounds: tags, rows: rows, runs: runs });
const html = `<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Felix Gear Wars: free play genealogy, rounds</title>
<style>
body{margin:0;font:14px/1.4 Georgia,serif;background:#f3ead7;color:#3a2a14}
header{padding:12px 18px;background:#6b4a22;color:#fbf3df}h1{margin:0;font-size:20px}header p{margin:2px 0 0;font-size:13px;opacity:.9}
main{padding:12px 18px;max-width:1100px;margin:auto}h2{font-size:16px;margin:18px 0 6px;border-bottom:1px solid #c9b48a}
table{border-collapse:collapse;width:100%;font-size:13px}th,td{padding:4px 8px;border-bottom:1px solid #d9c9a3;text-align:right}th:first-child,td:first-child{text-align:left}
canvas{background:#fbf6e8;border:1px solid #c9b48a;border-radius:4px;max-width:100%}.note{font-size:12px;color:#6d5a3a}
select{font:inherit;padding:3px 6px;margin-left:6px}
.checks{font-size:13px;margin:6px 0;line-height:1.9}.checks label{margin-right:12px;white-space:nowrap}
pre{background:#fbf6e8;border:1px solid #c9b48a;border-radius:4px;padding:10px;max-height:420px;overflow:auto;font:12px/1.4 Menlo,Consolas,monospace;white-space:pre}
</style></head><body>
<header><h1>Felix Gear Wars: free play genealogy, rounds</h1>
<p>Each round's settings against the old defaults. Six valleys each, seed 0. Shorter bars are faster; the balance score is 100 when every resource is healthy.</p></header>
<main>
<h2>Settings <span class="note">(untick to hide a setting from the bars and the table)</span></h2>
<div id="settings" class="checks"></div>
<h2>Mean time to 100 people <span class="note">(a line through the settings, in round order; dashed: the worst valley)</span></h2>
<canvas id="bars" width="1060" height="420"></canvas>
<h2>Over time <span class="note">(pick a setting, then tick the valleys and the series to show)</span></h2>
<p>Setting: <select id="pick"></select></p>
<div class="checks" id="valleys"></div>
<div class="checks" id="series"></div>
<h2>Population (left) and resources (right) over time <span class="note">(thin: each valley; solid: the mean of the ticked valleys)</span></h2>
<canvas id="dual" width="1060" height="380"></canvas>
<div id="charts"></div>
<h2>Every setting, every round</h2>
<table id="tab"></table>
<h2>Training data (JSON)</h2>
<pre id="json"></pre>
</main>
<script>
var DATA = ${data}, R = DATA.rows, RUNS = DATA.runs, ROUNDS = DATA.rounds;
var COL = ['#8b5a2b','#2f7d4f','#3b6fb6','#b5472f','#7a4fa3','#c28a1f','#2a8f98','#555'];
// the stock and people are the fields of each sample: [t, score, people, wood, stone, planks, food]
var SERIES = [{k:'wood',i:3,max:null,on:true,col:'#8b5a2b'},{k:'stone',i:4,max:null,on:true,col:'#6d6d6d'},{k:'planks',i:5,max:null,on:false,col:'#b5472f'},
  {k:'food',i:6,max:null,on:true,col:'#2f7d4f'},{k:'people',i:2,max:null,on:true,col:'#3b6fb6'},{k:'score',i:1,max:100,on:true,col:'#7a4fa3'}];
var VALLEYS = [0,1,2,3,4,5].map(function(v){return {v:v,on:true}});
var SHOW = {};
function key(r){return r.round+'|'+r.setting}
R.forEach(function(r){SHOW[key(r)]=true});
function mmss(s){return s==null?'-':Math.floor(s/60)+':'+('0'+(s%60)).slice(-2)}
function roundName(t){return t.replace(/-genealogy.*/,'')}
function axes(c,x,y,w,h,maxY,fmt){c.strokeStyle='#c9b48a';c.fillStyle='#6d5a3a';c.font='11px Georgia';
  for(var i=0;i<=4;i++){var yy=y+h-h*i/4;c.beginPath();c.moveTo(x,yy);c.lineTo(x+w,yy);c.stroke();c.fillText(fmt(maxY*i/4),x-44,yy+3)}}
function roundColour(tag){return COL[ROUNDS.indexOf(tag)%COL.length]}
function bars(){
  // a line plot: each shown setting is a point (in round order), joined by a line; the dashed line is its worst valley
  var cv=document.getElementById('bars'),c=cv.getContext('2d');c.clearRect(0,0,cv.width,cv.height);
  var on=R.filter(function(r){return SHOW[key(r)]&&r.meanT100!=null});
  var x=60,y=20,w=cv.width-80,h=cv.height-90,maxY=Math.max.apply(null,on.map(function(r){return r.worstT100||0}).concat([1]))*1.05;
  axes(c,x,y,w,h,maxY,mmss);
  var px=function(i){return x+(on.length>1?w*i/(on.length-1):w/2)};
  var py=function(v){return y+h-h*v/maxY};
  c.lineWidth=2;c.strokeStyle='#6d5a3a';c.beginPath();
  on.forEach(function(r,i){i?c.lineTo(px(i),py(r.meanT100)):c.moveTo(px(i),py(r.meanT100))});c.stroke();
  c.setLineDash([5,4]);c.lineWidth=1;c.strokeStyle='#999';c.beginPath();
  on.forEach(function(r,i){i?c.lineTo(px(i),py(r.worstT100)):c.moveTo(px(i),py(r.worstT100))});c.stroke();c.setLineDash([]);
  on.forEach(function(r,i){c.fillStyle=roundColour(r.round);c.beginPath();c.arc(px(i),py(r.meanT100),4,0,7);c.fill();
    c.save();c.translate(px(i),y+h+8);c.rotate(-0.9);c.font='10px Georgia';c.fillStyle='#3a2a14';c.fillText(roundName(r.round)+' '+r.setting.slice(0,22),0,0);c.restore()});
  c.fillStyle='#6d5a3a';c.font='11px Georgia';c.fillText('mean time to 100 people (solid), worst valley (dashed). colour = round: '+ROUNDS.map(roundName).join(', '),x,14);
}
function settingsList(){
  document.getElementById('settings').innerHTML=R.map(function(r,i){return '<label><input type="checkbox" data-k="'+key(r)+'" '+(SHOW[key(r)]?'checked':'')+'> '+roundName(r.round)+' · '+r.setting+'</label>'}).join('');
  document.querySelectorAll('#settings input').forEach(function(b){b.onchange=function(){SHOW[b.dataset.k]=b.checked;bars()}});
}
function valleysList(){
  document.getElementById('valleys').innerHTML='<span class="note">valleys:</span> '+VALLEYS.map(function(v){return '<label><input type="checkbox" data-v="'+v.v+'" '+(v.on?'checked':'')+'> '+v.v+'</label>'}).join('');
  document.querySelectorAll('#valleys input').forEach(function(b){b.onchange=function(){VALLEYS[+b.dataset.v].on=b.checked;draw()}});
}
function seriesList(){
  document.getElementById('series').innerHTML='<span class="note">series:</span> '+SERIES.map(function(s){return '<label><input type="checkbox" data-s="'+s.k+'" '+(s.on?'checked':'')+'> '+s.k+'</label>'}).join('');
  document.querySelectorAll('#series input').forEach(function(b){b.onchange=function(){SERIES.forEach(function(s){if(s.k===b.dataset.s)s.on=b.checked});draw()}});
}
function chartsBox(){
  document.getElementById('charts').innerHTML=SERIES.map(function(s){return '<div id="box-'+s.k+'" style="'+(s.on?'':'display:none')+'"><h2 style="font-size:14px">'+s.k+'</h2><canvas id="c-'+s.k+'" width="1060" height="180"></canvas></div>'}).join('');
}
function current(){return document.getElementById('pick').value}
function drawSeries(s){
  var cv=document.getElementById('c-'+s.k);if(!cv)return;var c=cv.getContext('2d');c.clearRect(0,0,cv.width,cv.height);
  var x=60,y=18,w=cv.width-80,h=cv.height-44;
  var sel=RUNS.filter(function(r){return r.round+'|'+r.setting===current()&&VALLEYS[+r.valley].on});
  var mx=1,my=s.max||1;sel.forEach(function(r){r.trace.forEach(function(p){mx=Math.max(mx,p[0]);if(!s.max)my=Math.max(my,p[s.i]||0)})});
  if(!s.max)my=my*1.08||1;
  axes(c,x,y,w,h,my,function(v){return String(Math.round(v))});
  c.fillStyle='#6d5a3a';c.font='11px Georgia';c.fillText(s.k+(s.max?' (0 to 100)':''),x,y-6);
  for(var j=0;j<=6;j++){c.fillText(mmss(Math.round(mx*j/6)),x+w*j/6-12,y+h+14)}
  sel.forEach(function(r){var col=COL[+r.valley%COL.length];c.strokeStyle=col;c.lineWidth=1.5;c.beginPath();
    r.trace.forEach(function(p,k){var px=x+w*p[0]/mx,py=y+h-h*Math.min(p[s.i]||0,my)/my;k?c.lineTo(px,py):c.moveTo(px,py)});c.stroke();
    c.fillStyle=col;c.font='10px Georgia';c.fillText('v'+r.valley,x+w+4,y+h-h*((r.trace[r.trace.length-1]||[0,0,0,0,0,0,0])[s.i]||0)/my);});
  if(s.k==='people'){c.strokeStyle='#999';c.setLineDash([4,4]);var yy=y+h-h*100/my;c.beginPath();c.moveTo(x,yy);c.lineTo(x+w,yy);c.stroke();c.setLineDash([])}
}
function pickers(){
  var seen={},h='';RUNS.forEach(function(r){var k=key(r);if(!seen[k]){seen[k]=1;h+='<option value="'+k+'">'+roundName(r.round)+' · '+r.setting+'</option>'}});
  document.getElementById('pick').innerHTML=h;
  var fastest=R.filter(function(r){return r.meanT100!=null}).sort(function(a,b){return a.meanT100-b.meanT100})[0];
  if(fastest){document.getElementById('pick').value=key(fastest)}
  document.getElementById('pick').onchange=draw;
}
function table(){
  var h='<tr><th>round</th><th>setting</th><th>changed weights</th><th>mean to 100</th><th>worst to 100</th><th>balanced</th><th>score</th></tr>';
  R.forEach(function(r){var ch=Object.keys(r.changed).map(function(k){return k+' '+r.changed[k]}).join(', ')||'defaults';
    h+='<tr><td>'+roundName(r.round)+'</td><td>'+r.setting+'</td><td>'+ch+'</td><td>'+mmss(r.meanT100)+'</td><td>'+mmss(r.worstT100)+'</td><td>'+r.balanced+'/'+r.valleys+'</td><td>'+r.meanScore+'</td></tr>'});
  document.getElementById('tab').innerHTML=h;
}
// valueAt: the last sample at or before time t (the traces sample every 30 s)
function valueAt(tr,t,i){var v=0;for(var k=0;k<tr.length&&tr[k][0]<=t;k++){v=tr[k][i]||0}return v}
function dualChart(){
  var cv=document.getElementById('dual');if(!cv)return;var c=cv.getContext('2d');c.clearRect(0,0,cv.width,cv.height);
  var sel=RUNS.filter(function(r){return r.round+'|'+r.setting===current()&&VALLEYS[+r.valley].on});
  if(!sel.length)return;
  var on=function(k){var s=SERIES.filter(function(q){return q.k===k})[0];return s&&s.on};
  var left=[{k:'people',i:2,col:'#3b6fb6'}].filter(function(q){return on(q.k)});
  var right=[{k:'wood',i:3,col:'#8b5a2b'},{k:'stone',i:4,col:'#6d6d6d'},{k:'planks',i:5,col:'#b5472f'},{k:'food',i:6,col:'#2f7d4f'}].filter(function(q){return on(q.k)});
  var mx=1,ml=1,mr=1;
  sel.forEach(function(r){r.trace.forEach(function(p){mx=Math.max(mx,p[0]);left.forEach(function(q){ml=Math.max(ml,p[q.i]||0)});right.forEach(function(q){mr=Math.max(mr,p[q.i]||0)})})});
  ml*=1.08;mr*=1.08;
  var x=70,y=20,w=cv.width-150,h=cv.height-50;
  c.strokeStyle='#c9b48a';c.fillStyle='#6d5a3a';c.font='11px Georgia';
  for(var i=0;i<=4;i++){var yy=y+h-h*i/4;c.beginPath();c.moveTo(x,yy);c.lineTo(x+w,yy);c.stroke();
    c.fillText(String(Math.round(ml*i/4)),x-40,yy+3);c.fillText(String(Math.round(mr*i/4)),x+w+8,yy+3)}
  for(var j=0;j<=6;j++){c.fillText(mmss(Math.round(mx*j/6)),x+w*j/6-12,y+h+14)}
  c.fillStyle='#3b6fb6';c.fillText('population (left)',x,y-8);
  c.fillStyle='#6d5a3a';c.fillText('wood, stone, planks, food (right)',x+w-190,y-8);
  var all=left.map(function(q){return {q:q,ax:'L',m:ml}}).concat(right.map(function(q){return {q:q,ax:'R',m:mr}}));
  var grid=[];for(var t=0;t<=mx;t+=60)grid.push(t);
  all.forEach(function(d){
    var py=function(v){return y+h-h*v/d.m};
    sel.forEach(function(r){c.strokeStyle=d.q.col;c.globalAlpha=.25;c.lineWidth=1;c.beginPath();
      r.trace.forEach(function(p,k){var px=x+w*p[0]/mx,vy=py(p[d.q.i]||0);k?c.lineTo(px,vy):c.moveTo(px,vy)});c.stroke()});
    c.globalAlpha=1;c.strokeStyle=d.q.col;c.lineWidth=2.5;c.beginPath();
    grid.forEach(function(t,k){var m=0;sel.forEach(function(r){m+=valueAt(r.trace,t,d.q.i)});m/=sel.length;
      var px=x+w*t/mx,vy=py(m);k?c.lineTo(px,vy):c.moveTo(px,vy)});c.stroke();c.lineWidth=1;
    var lastT=grid[grid.length-1];var m2=0;sel.forEach(function(r){m2+=valueAt(r.trace,lastT,d.q.i)});m2/=sel.length;
    c.fillStyle=d.q.col;c.font='11px Georgia';c.fillText(d.q.k,x+w+(d.ax==='R'?8:-64),py(m2)+4);
  });
  c.globalAlpha=1;
}
function draw(){SERIES.forEach(function(s){var b=document.getElementById('box-'+s.k);if(b)b.style.display=s.on?'':'none';drawSeries(s)});dualChart()}
document.getElementById('json').textContent=JSON.stringify({made:DATA.made,rounds:DATA.rounds,rows:R},null,2);
settingsList();valleysList();seriesList();chartsBox();pickers();bars();table();draw();
</script></body></html>
`;
fs.mkdirSync(path.dirname(OUT), { recursive: true });
fs.writeFileSync(OUT, html);
console.log('chart written to ' + path.relative(process.cwd(), OUT) + ' (' + rows.length + ' settings, ' + runs.length + ' runs with traces, ' + tags.length + ' rounds)');
