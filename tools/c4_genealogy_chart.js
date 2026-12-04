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
      trace: (v.trace || []).map(function (p) { return [p.t, p.score, p.people]; }) });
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
pre{background:#fbf6e8;border:1px solid #c9b48a;border-radius:4px;padding:10px;max-height:420px;overflow:auto;font:12px/1.4 Menlo,Consolas,monospace;white-space:pre}
</style></head><body>
<header><h1>Felix Gear Wars: free play genealogy, rounds</h1>
<p>Each round's settings against the old defaults. Six valleys each, seed 0. Shorter bars are faster; the balance score is 100 when every resource is healthy.</p></header>
<main>
<h2>Mean time to 100 people <span class="note">(the bar; the tick is the worst valley)</span></h2>
<canvas id="bars" width="1060" height="420"></canvas>
<h2>Runs over time <span class="note">(pick a setting; its six valleys are drawn)</span>
  <select id="pick"></select></h2>
<h2>Balance score over time, the six valleys</h2><canvas id="score" width="1060" height="240"></canvas>
<h2>Population over time, the six valleys <span class="note">(dashed: 100)</span></h2><canvas id="pop" width="1060" height="240"></canvas>
<h2>Every setting, every round</h2>
<table id="tab"></table>
<h2>Training data (JSON)</h2>
<pre id="json"></pre>
</main>
<script>
var DATA = ${data}, R = DATA.rows, RUNS = DATA.runs, ROUNDS = DATA.rounds;
var COL = ['#8b5a2b','#2f7d4f','#3b6fb6','#b5472f','#7a4fa3','#c28a1f','#2a8f98','#555'];
function mmss(s){return s==null?'-':Math.floor(s/60)+':'+('0'+(s%60)).slice(-2)}
function axes(c,x,y,w,h,maxY,fmt){c.strokeStyle='#c9b48a';c.fillStyle='#6d5a3a';c.font='11px Georgia';
  for(var i=0;i<=4;i++){var yy=y+h-h*i/4;c.beginPath();c.moveTo(x,yy);c.lineTo(x+w,yy);c.stroke();c.fillText(fmt(maxY*i/4),x-44,yy+3)}}
function roundColour(tag){return COL[ROUNDS.indexOf(tag)%COL.length]}
function bars(){
  var cv=document.getElementById('bars'),c=cv.getContext('2d');c.clearRect(0,0,cv.width,cv.height);
  var x=60,y=20,w=cv.width-80,h=cv.height-90,maxY=Math.max.apply(null,R.map(function(r){return r.worstT100||0}))*1.05||1;
  axes(c,x,y,w,h,maxY,mmss);
  var bw=w/R.length;
  R.forEach(function(r,i){var bx=x+i*bw+bw*.15,bh=h*(r.meanT100||0)/maxY;
    c.fillStyle=roundColour(r.round);c.fillRect(bx,y+h-bh,bw*.7,bh);
    var wy=y+h-h*(r.worstT100||0)/maxY;c.fillStyle='#3a2a14';c.fillRect(bx,wy-1,bw*.7,2);
    c.save();c.translate(bx+bw*.35,y+h+8);c.rotate(-0.9);c.font='10px Georgia';c.fillStyle='#3a2a14';c.fillText(r.setting.slice(0,26),0,0);c.restore();
    c.fillStyle='#3a2a14';c.font='10px Georgia';c.fillText(mmss(r.meanT100),bx,y+h-bh-4)});
  c.fillStyle='#6d5a3a';c.font='11px Georgia';c.fillText('colour = round: '+ROUNDS.join(', '),x,14);
}
function current(){return document.getElementById('pick').value}
function lines(id,key,maxY,fmt,label){
  var cv=document.getElementById(id),c=cv.getContext('2d');c.clearRect(0,0,cv.width,cv.height);
  var x=60,y=22,w=cv.width-80,h=cv.height-50,sel=RUNS.filter(function(r){return r.round+'|'+r.setting===current()});
  var mx=1;sel.forEach(function(r){r.trace.forEach(function(p){mx=Math.max(mx,p[0])})});
  axes(c,x,y,w,h,maxY,fmt);
  c.fillStyle='#6d5a3a';c.font='11px Georgia';c.fillText(label,x,y-8);
  for(var j=0;j<=6;j++){c.fillText(mmss(Math.round(mx*j/6)),x+w*j/6-12,y+h+14)}
  sel.forEach(function(r){c.strokeStyle=COL[+r.valley%COL.length];c.lineWidth=1.5;c.beginPath();
    r.trace.forEach(function(p,k){var px=x+w*p[0]/mx,py=y+h-h*Math.min(key==1?p[1]:p[2],maxY)/maxY;k?c.lineTo(px,py):c.moveTo(px,py)});c.stroke();
    if(r.t100!=null&&key==2){c.fillStyle=COL[+r.valley%COL.length];c.beginPath();c.arc(x+w*r.t100/mx,y+h-h*Math.min(100,maxY)/maxY,3,0,7);c.fill()}});
  if(key==2){c.strokeStyle='#999';c.setLineDash([4,4]);var yy=y+h-h*100/maxY;c.beginPath();c.moveTo(x,yy);c.lineTo(x+w,yy);c.stroke();c.setLineDash([])}
}
function pickers(){
  var seen={},h='';RUNS.forEach(function(r){var k=r.round+'|'+r.setting;if(!seen[k]){seen[k]=1;h+='<option value="'+k+'">'+r.round.replace(/-genealogy.*/,'')+' · '+r.setting+'</option>'}});
  var fastest=R.filter(function(r){return r.meanT100!=null}).sort(function(a,b){return a.meanT100-b.meanT100})[0];
  document.getElementById('pick').innerHTML=h;
  if(fastest){document.getElementById('pick').value=fastest.round+'|'+fastest.setting}
  document.getElementById('pick').onchange=draw;
}
function table(){
  var h='<tr><th>round</th><th>setting</th><th>changed weights</th><th>mean to 100</th><th>worst to 100</th><th>balanced</th><th>score</th></tr>';
  R.forEach(function(r){var ch=Object.keys(r.changed).map(function(k){return k+' '+r.changed[k]}).join(', ')||'defaults';
    h+='<tr><td>'+r.round.replace(/-genealogy.*/,'')+'</td><td>'+r.setting+'</td><td>'+ch+'</td><td>'+mmss(r.meanT100)+'</td><td>'+mmss(r.worstT100)+'</td><td>'+r.balanced+'/'+r.valleys+'</td><td>'+r.meanScore+'</td></tr>'});
  document.getElementById('tab').innerHTML=h;
}
function draw(){lines('score',1,100,function(v){return Math.round(v)},'balance score');lines('pop',2,Math.max(120,Math.max.apply(null,RUNS.map(function(r){return Math.max.apply(null,r.trace.map(function(p){return p[2]}))}))),function(v){return Math.round(v)},'people')}
document.getElementById('json').textContent=JSON.stringify({made:DATA.made,rounds:DATA.rounds,rows:R},null,2);
pickers();bars();table();draw();
</script></body></html>
`;
fs.mkdirSync(path.dirname(OUT), { recursive: true });
fs.writeFileSync(OUT, html);
console.log('chart written to ' + path.relative(process.cwd(), OUT) + ' (' + rows.length + ' settings, ' + runs.length + ' runs with traces, ' + tags.length + ' rounds)');
