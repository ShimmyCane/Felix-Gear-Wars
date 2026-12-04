#!/usr/bin/env node
// Chart of the free-play rounds (the genealogy): reads research/campaign4-pop-runs.json and writes one self-contained page
// (no libraries) with a bar chart of each setting's mean time to 100 people, its table, and the JSON it was drawn from.
//   node tools/c4_genealogy_chart.js [--tags R1-...,R2-...] [--out planning/campaign4/pop-maps/genealogy.html]
'use strict';
const fs = require('fs');
const path = require('path');
const arg = (n, d) => { const i = process.argv.indexOf('--' + n); return i < 0 ? d : process.argv[i + 1]; };
const hist = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'research', 'campaign4-pop-runs.json'), 'utf8'));
const OUT = path.resolve(arg('out', path.join(__dirname, '..', 'planning', 'campaign4', 'pop-maps', 'genealogy.html')));
const tags = arg('tags') ? arg('tags').split(',') : hist.sweeps.map(function (s) { return s.tag; }).filter(function (t) { return /^R\d/.test(t); });
const settingOf = function (n) { return String(n).split(' | ')[0]; };
// rows from before the change tracking carry only tune: the changed weights are tune against the file's defaults
const defaults = require('./c4_harness.js').D.ASSIST.tune;
const changedOf = function (r) { if (r.changed) return r.changed; const c = {}; Object.keys(r.tune || {}).forEach(function (k) { if (r.tune[k] !== defaults[k]) c[k] = r.tune[k]; }); return c; };
const mean = function (a) { return a.length ? a.reduce(function (x, y) { return x + y; }, 0) / a.length : null; };
const rows = [];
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
});
const data = JSON.stringify({ made: new Date().toISOString().slice(0, 10), rounds: tags, rows: rows });
const html = `<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Felix Gear Wars: free play genealogy, rounds</title>
<style>
body{margin:0;font:14px/1.4 Georgia,serif;background:#f3ead7;color:#3a2a14}
header{padding:12px 18px;background:#6b4a22;color:#fbf3df}h1{margin:0;font-size:20px}header p{margin:2px 0 0;font-size:13px;opacity:.9}
main{padding:12px 18px;max-width:1100px;margin:auto}h2{font-size:16px;margin:18px 0 6px;border-bottom:1px solid #c9b48a}
table{border-collapse:collapse;width:100%;font-size:13px}th,td{padding:4px 8px;border-bottom:1px solid #d9c9a3;text-align:right}th:first-child,td:first-child{text-align:left}
canvas{background:#fbf6e8;border:1px solid #c9b48a;border-radius:4px;max-width:100%}.note{font-size:12px;color:#6d5a3a}
pre{background:#fbf6e8;border:1px solid #c9b48a;border-radius:4px;padding:10px;max-height:420px;overflow:auto;font:12px/1.4 Menlo,Consolas,monospace;white-space:pre}
</style></head><body>
<header><h1>Free play genealogy: time to 100 people, round by round</h1>
<p>Mean over six valleys (seed 0). Shorter bars are faster. Each bar is one setting in one round; the colour is the round.</p></header>
<main>
<h2>Mean time to 100 people <span class="note">(the bar; the tick is the worst valley)</span></h2>
<canvas id="bars" width="1060" height="420"></canvas>
<h2>Balance score by setting</h2>
<canvas id="score" width="1060" height="260"></canvas>
<h2>Every setting, every round</h2>
<table id="tab"></table>
<h2>Training data (JSON)</h2>
<pre id="json"></pre>
</main>
<script>
var DATA = ${data}, R = DATA.rows, ROUNDS = DATA.rounds;
var COL = ['#8b5a2b','#2f7d4f','#3b6fb6','#b5472f','#7a4fa3','#c28a1f','#2a8f98','#555'];
function mmss(s){return s==null?'-':Math.floor(s/60)+':'+('0'+(s%60)).slice(-2)}
function axes(c,x,y,w,h,maxY){c.strokeStyle='#c9b48a';c.fillStyle='#6d5a3a';c.font='11px Georgia';
  for(var i=0;i<=4;i++){var yy=y+h-h*i/4;c.beginPath();c.moveTo(x,yy);c.lineTo(x+w,yy);c.stroke();c.fillText(mmss(Math.round(maxY*i/4)),x-44,yy+3)}}
function bars(){
  var cv=document.getElementById('bars'),c=cv.getContext('2d');c.clearRect(0,0,cv.width,cv.height);
  var x=60,y=20,w=cv.width-80,h=cv.height-70,maxY=Math.max.apply(null,R.map(function(r){return r.worstT100||0}))*1.05||1;
  axes(c,x,y,w,h,maxY);
  var n=R.length,bw=w/n;
  R.forEach(function(r,i){var col=COL[ROUNDS.indexOf(r.round)%COL.length];var bx=x+i*bw+bw*.15,bh=h*(r.meanT100||0)/maxY;
    c.fillStyle=col;c.fillRect(bx,y+h-bh,bw*.7,bh);
    var wy=y+h-h*(r.worstT100||0)/maxY;c.fillStyle='#3a2a14';c.fillRect(bx,wy-1,bw*.7,2);
    c.save();c.translate(bx+bw*.35,y+h+8);c.rotate(-0.9);c.font='10px Georgia';c.fillStyle='#3a2a14';c.fillText(r.setting.slice(0,24),0,0);c.restore();
    c.fillStyle='#3a2a14';c.font='10px Georgia';c.fillText(mmss(r.meanT100),bx,y+h-bh-4)});
  c.fillStyle='#6d5a3a';c.font='11px Georgia';c.fillText('rounds: '+ROUNDS.join(', '),x,14);
}
function scores(){
  var cv=document.getElementById('score'),c=cv.getContext('2d');c.clearRect(0,0,cv.width,cv.height);
  var x=60,y=20,w=cv.width-80,h=cv.height-70;axes(c,x,y,w,h,100);
  var n=R.length,bw=w/n;
  R.forEach(function(r,i){var col=COL[ROUNDS.indexOf(r.round)%COL.length];var s=r.meanScore||0;var bh=h*s/100,bx=x+i*bw+bw*.15;
    c.fillStyle=col;c.fillRect(bx,y+h-bh,bw*.7,bh);c.fillStyle='#3a2a14';c.font='10px Georgia';c.fillText(String(s),bx,y+h-bh-4)});
  c.fillStyle='#6d5a3a';c.font='11px Georgia';c.fillText('balance score (100 is best)',x,14);
}
function table(){
  var h='<tr><th>round</th><th>setting</th><th>changed weights</th><th>mean to 100</th><th>worst to 100</th><th>balanced</th><th>score</th></tr>';
  R.forEach(function(r){var ch=Object.keys(r.changed).map(function(k){return k+' '+r.changed[k]}).join(', ')||'defaults';
    h+='<tr><td>'+r.round+'</td><td>'+r.setting+'</td><td>'+ch+'</td><td>'+mmss(r.meanT100)+'</td><td>'+mmss(r.worstT100)+'</td><td>'+r.balanced+'/'+r.valleys+'</td><td>'+r.meanScore+'</td></tr>'});
  document.getElementById('tab').innerHTML=h;
}
document.getElementById('json').textContent=JSON.stringify(DATA,null,2);
bars();scores();table();
</script></body></html>
`;
fs.mkdirSync(path.dirname(OUT), { recursive: true });
fs.writeFileSync(OUT, html);
console.log('chart written to ' + path.relative(process.cwd(), OUT) + ' (' + rows.length + ' settings in ' + tags.length + ' rounds)');
