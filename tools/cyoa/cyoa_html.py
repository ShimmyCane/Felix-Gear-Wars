#!/usr/bin/env python3
"""cyoa_html: write one self-contained HTML page (no server, no libraries, works from file://) from a book's JSON files.

    python3 -I tools/cyoa/cyoa_html.py book.json analysis.json out.html

book.json comes from cyoa_lib.save(), analysis.json from cyoa_lib.save_analysis(). The page has four views:
  Tree     every page in place (columns by act, gold knots, endings coloured by kind, stubs dashed, era letters); paste a road code to
           light up its road; click a page for its plot,
           choices, needs, effects, the rubric's prediction and what simulated readers did; heat mode shades pages by readers;
           search by number or title; zoom.
  Charts   choices per page, endings by kind, road lengths, readers at each ending, each against its target.
  Endings  every ending with its roads, lengths and predicted readers.
  Audit    failures, warnings and the summary.
"""
import html, json, sys

TEMPLATE = r'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
:root{--paper:#f4e7c4;--panel:#f8edd0;--ink:#2b1a12;--soft:#6b5642;--gold:#f0c85a;--line:#2b1a12;--red:#b5482f;
 --k-start:#c9d9a4;--k-page:#f8edd0;--k-knot:#f0c85a;--k-life:#cdb8a0;--k-early:#e9b3a0;--k-trap:#d9c0e3;--k-small:#cfe0c0;--k-other:#e8d7a0;
 --s-blank:#ffffff;--s-sketch:#f3e3c0;--s-outline:#cfe0ef;--s-draft:#f0d488;--s-polished:#a9cf8e}
@media (prefers-color-scheme: dark){:root{--paper:#1f1915;--panel:#2a221c;--ink:#f1e6cf;--soft:#c2b096;--line:#d8c7a6;
 --k-start:#56653a;--k-page:#3a2f26;--k-knot:#8a6a1e;--k-life:#6b5845;--k-early:#7e3d2c;--k-trap:#5d4569;--k-small:#4a5a3f;--k-other:#5b4d33;
 --s-blank:#1a1512;--s-sketch:#4a3d2c;--s-outline:#2f4a5e;--s-draft:#7a6420;--s-polished:#3f6b2c}}
*{box-sizing:border-box}html,body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.45 Georgia,"Times New Roman",serif}
header{padding:14px 16px 6px}h1{margin:0 0 4px;font-size:24px}.sub{color:var(--soft);margin:0}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0}.chip{border:1.5px solid var(--line);border-radius:999px;padding:2px 10px;background:var(--panel);font-size:13px}
nav{display:flex;gap:6px;padding:0 16px;flex-wrap:wrap}nav button,.tools button,.tools input{font:inherit;min-height:38px;border:2px solid var(--line);border-radius:10px;background:var(--panel);color:var(--ink);padding:0 12px}
nav button[aria-selected=true]{background:var(--gold);color:#2b1a12;font-weight:700}
section{display:none;padding:12px 16px 30px}section.on{display:block}
.tools{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-bottom:8px}.tools label{display:flex;gap:6px;align-items:center}
#treeWrap{display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:12px}
@media (max-width:900px){#treeWrap{grid-template-columns:minmax(0,1fr)}}
#treeBox{overflow:auto;border:2px solid var(--line);border-radius:12px;background:var(--panel);height:72vh;touch-action:pan-x pan-y}
#side{border:2px solid var(--line);border-radius:12px;background:var(--panel);padding:12px;max-height:72vh;overflow:auto}
#side h2{margin:0 0 4px;font-size:18px}#side .plot{font-style:italic;margin:6px 0 10px}
.ch{border-top:1px dashed var(--soft);padding:8px 0}.ch b{cursor:pointer;text-decoration:underline}.meta{font-size:13px;color:var(--soft)}
.rd input[type=number]{width:64px;min-height:34px;font:inherit;border:2px solid var(--line);border-radius:8px;background:var(--paper);color:var(--ink);padding:0 6px}
.rd .row{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:3px 0}.rd button{font:inherit;min-height:40px;border:2px solid var(--line);border-radius:10px;background:var(--gold);color:#2b1a12;padding:0 12px;margin:4px 4px 4px 0;font-weight:700}
.rd .opt{display:block;width:100%;text-align:left;background:var(--panel);color:var(--ink);font-weight:600}.rd .opt.locked{opacity:.5}.rd table{font-size:13px}.rd td.hi{font-weight:700}
.rd .lo{color:var(--red)}.rd .up{color:#3f6b2c}
.bar{height:8px;background:var(--gold);border:1px solid var(--line);border-radius:4px;margin-top:4px}
svg text{fill:var(--ink);font-family:Georgia,serif}
.node rect{stroke:var(--line);stroke-width:1.3}.node.st-blank rect{stroke-dasharray:2 3}.node.st-sketch rect{stroke-dasharray:6 3}
.node.st-outline rect{stroke-dasharray:9 3 2 3}.node.st-polished rect{stroke-width:2.6}.node{cursor:pointer}.node.sel rect{stroke-width:3.5}
.node.dim{opacity:.25}.node.onroad rect{stroke-width:3.5;stroke:var(--red)}.edge.road{opacity:1;stroke:var(--red);stroke-width:3}
.era{font-size:9px;fill:var(--soft)}code{font-size:13px;overflow-wrap:anywhere}.step{padding:3px 0;border-top:1px dotted var(--soft);font-size:13px}.edge{fill:none;stroke:var(--line);stroke-width:1;opacity:.45}.edge.bad{stroke:var(--red)}.edge.hot{opacity:1;stroke-width:2.4}.edge.dim{opacity:.08}
table{border-collapse:collapse;width:100%;font-size:14px}th,td{text-align:left;padding:5px 6px;border-bottom:1px solid color-mix(in srgb,var(--line) 30%,transparent)}th{border-bottom:2px solid var(--line)}
.legend{display:flex;flex-wrap:wrap;gap:10px;font-size:13px;margin:8px 0}.legend span{display:inline-flex;gap:5px;align-items:center}.sw{width:16px;height:12px;border:1px solid var(--line);display:inline-block}
.charts{display:grid;grid-template-columns:repeat(auto-fit,minmax(420px,1fr));gap:14px}.card{border:2px solid var(--line);border-radius:12px;background:var(--panel);padding:10px 12px}
.card.wide{grid-column:1/-1}.card h3{margin:0 0 2px}.card p{margin:0 0 6px;color:var(--soft);font-size:13px}
ul.audit li{margin-bottom:4px}.fail{color:var(--red);font-weight:700}
</style></head><body>
<header><h1 id="title"></h1><p class="sub">A choose-your-own-adventure, mapped and audited by tools/cyoa.</p><div class="chips" id="chips"></div></header>
<nav role="tablist"><button data-v="tree" aria-selected="true">Tree</button><button data-v="charts">Charts</button><button data-v="endings">Endings</button><button data-v="flags">Flags</button><button data-v="audit">Audit</button></nav>
<section id="v-tree" class="on">
 <div class="tools"><input id="find" placeholder="Find a page: number or words" aria-label="Find a page"><button id="zin">Zoom in</button><button id="zout">Zoom out</button>
  <button id="readBtn" title="Choose your starting stats and read through the map">Read as a reader</button>
  <input id="roadIn" placeholder="Road code, e.g. A0102B01CD03" aria-label="Road code" size="30"><button id="roadGo">Show road</button>
  <label><input type="checkbox" id="heat"> Heat: shade by readers</label><label><input type="checkbox" id="bystatus"> Colour by status</label><label><input type="checkbox" id="stubs" checked> Show unfinished pages</label></div>
 <div class="legend" id="legend2"></div>
 <div class="legend" id="legend"></div>
 <div id="treeWrap"><div id="treeBox"><svg id="tree"></svg></div><aside id="side"><h2>Click a page</h2><p class="meta">Its plot, its choices, what each needs and does, the rubric's prediction, and what simulated readers did.</p></aside></div>
</section>
<section id="v-charts"><div class="charts" id="charts"></div></section>
<section id="v-endings"><table id="endTable"></table></section>
<section id="v-flags"><div id="flagBox"></div></section>
<section id="v-audit"><div id="auditBox"></div></section>
<script id="book" type="application/json">__BOOK__</script>
<script id="analysis" type="application/json">__ANALYSIS__</script>
<script>
(function(){
var B=JSON.parse(document.getElementById('book').textContent), A=JSON.parse(document.getElementById('analysis').textContent);
var P={}; B.pages.forEach(function(p){P[p.id]=p;});
var KINDS={'start':'start','page':'a page with a choice','knot':'a knot (every road alive passes through)','end:life':'a life ending','end:early':'an early end','end:trap':'a trap','end:small':'a small life'};
function kc(k){var m={'start':'--k-start','page':'--k-page','knot':'--k-knot','end:life':'--k-life','end:early':'--k-early','end:trap':'--k-trap','end:small':'--k-small'};return 'var('+(m[k]||'--k-other')+')';}
function el(t,a,txt){var e=document.createElementNS('http://www.w3.org/2000/svg',t);for(var k in a)e.setAttribute(k,a[k]);if(txt!==undefined)e.textContent=txt;return e;}
function h(t,txt,cls){var e=document.createElement(t);if(txt!==undefined)e.textContent=txt;if(cls)e.className=cls;return e;}
function pct(v){return (Math.round(v*1000)/10)+'%';}
document.getElementById('title').textContent=B.title; document.title=B.title;
var chips=document.getElementById('chips'), ends=B.pages.filter(function(p){return p.kind.indexOf('end')===0;});
[B.pages.length+' pages'].concat((A.statuses||[]).map(function(s){return s.count+' '+s.name;})).concat([
 ends.length+' endings', (A.roads_total||0).toLocaleString()+' roads', 'longest '+(A.longest||'?')+' choice pages', (A.flags||[]).length+' open flags', A.fail.length+' failed', A.warn.length+' warnings']).forEach(function(t){chips.appendChild(h('span',t,'chip'));});
Array.prototype.forEach.call(document.querySelectorAll('nav button'),function(b){b.addEventListener('click',function(){
 Array.prototype.forEach.call(document.querySelectorAll('nav button'),function(x){x.setAttribute('aria-selected',x===b?'true':'false');});
 Array.prototype.forEach.call(document.querySelectorAll('section'),function(s){s.classList.toggle('on',s.id==='v-'+b.getAttribute('data-v'));});});});
var lg=document.getElementById('legend');Object.keys(KINDS).forEach(function(k){var s=h('span');var w=h('i','', 'sw');w.style.background=kc(k);s.appendChild(w);s.appendChild(document.createTextNode(KINDS[k]));lg.appendChild(s);});
var ST={blank:'blank: other pages lead here, not written',sketch:'sketch: a few sentences',outline:'outline: beginning, middle, end and hook',draft:'draft: written in full',polished:'polished: ready for audio'};
var BORDER={blank:'2px dotted',sketch:'2px dashed',outline:'2px dashed',draft:'1.5px solid',polished:'3px solid'};
var lg2=document.getElementById('legend2');Object.keys(ST).forEach(function(k){var s=h('span');var w=h('i','','sw');w.style.background='var(--s-'+k+')';w.style.border=BORDER[k]+' currentColor';s.appendChild(w);s.appendChild(document.createTextNode(ST[k]));lg2.appendChild(s);});
// ---- tree ----
var svg=document.getElementById('tree'), BW=118, BH=44, GX=34, GY=10, zoom=1, sel=null;
var AP=A.pages||{}, maxCol=0, minRow=0, maxRow=0;
Object.keys(AP).forEach(function(k){var q=AP[k];if(q.col===undefined)return;maxCol=Math.max(maxCol,q.col);if(!q.knot_column){minRow=Math.min(minRow,q.row);maxRow=Math.max(maxRow,q.row);}});
var H=(maxRow-minRow+1)*(BH+GY)+40, W=(maxCol+1)*(BW+GX)+40, TOP=20;
function X(id){return 20+AP[id].col*(BW+GX);} function Y(id){var q=AP[id];return q.knot_column?TOP+H/2:TOP+(q.row-minRow)*(BH+GY)+BH/2+(H-(maxRow-minRow+1)*(BH+GY))/2;}
var edges=[], nodes={};
function written(st){return st==='draft'||st==='polished'||st==='written';}
function draw(){
 svg.textContent=''; svg.setAttribute('width',W*zoom); svg.setAttribute('height',(H+40)*zoom); svg.setAttribute('viewBox','0 0 '+W+' '+(H+40));
 var showStubs=document.getElementById('stubs').checked, heat=document.getElementById('heat').checked, gE=el('g'), gN=el('g'); edges=[]; nodes={};
 B.pages.forEach(function(p){ if(p.kind==='knot'&&AP[p.id]){var g=el('g',{'class':'node st-'+p.status,'data-id':p.id});
   g.appendChild(el('rect',{x:X(p.id),y:TOP,width:BW,height:H,rx:10,fill:kc('knot')}));
   var t=el('text',{transform:'translate('+(X(p.id)+BW/2+5)+','+(TOP+H/2)+') rotate(-90)','text-anchor':'middle','font-size':15,'font-weight':700},p.id+'  '+p.title);g.appendChild(t);
   g.addEventListener('click',function(){pick(p.id);});gN.appendChild(g);nodes[p.id]=g;}});
 B.pages.forEach(function(p){ if(!AP[p.id]||AP[p.id].col===undefined)return; (p.choices||[]).forEach(function(c,i){ var t=P[c.to]; if(!t||!AP[c.to])return;
   if(!showStubs&&(!written(t.status)||!written(p.status)))return;
   var x1=X(p.id)+BW, x2=X(c.to)-2, y2=t.kind==='knot'?Y(p.id):Y(c.to), y1=p.kind==='knot'?y2:Y(p.id), m=(x1+x2)/2;
   var bad=t.kind==='end:early'||t.kind==='end:trap'; var e=el('path',{d:'M'+x1+' '+y1+' C'+m+' '+y1+','+m+' '+y2+','+x2+' '+y2,'class':'edge'+(bad?' bad':'')});
   e._from=p.id; e._to=c.to; gE.appendChild(e); edges.push(e);});});
 var vmax=0; Object.keys(AP).forEach(function(k){if(P[k]&&P[k].kind!=='start')vmax=Math.max(vmax,AP[k].visit||0);});
 var bys=document.getElementById('bystatus').checked;
 B.pages.forEach(function(p){ if(p.kind==='knot'||!AP[p.id]||AP[p.id].col===undefined)return; if(!showStubs&&!written(p.status))return;
   var g=el('g',{'class':'node st-'+p.status,'data-id':p.id}), x=X(p.id), y=Y(p.id)-BH/2;
   var r=el('rect',{x:x,y:y,width:BW,height:BH,rx:7,fill:bys?'var(--s-'+p.status+')':kc(p.kind)});
   if(heat){var v=(AP[p.id].visit||0)/(vmax||1);r.setAttribute('fill','rgba(181,72,47,'+(0.08+0.85*Math.sqrt(v)).toFixed(3)+')');}
   g.appendChild(r); var words=(p.id+' '+p.title).split(' '), lines=[''], i;
   for(i=0;i<words.length;i++){ if((lines[lines.length-1]+' '+words[i]).length>20&&lines[lines.length-1])lines.push(words[i]); else lines[lines.length-1]=(lines[lines.length-1]+' '+words[i]).trim(); }
   lines.slice(0,3).forEach(function(l,k){g.appendChild(el('text',{x:x+BW/2,y:y+14+k*11.5,'text-anchor':'middle','font-size':10,'font-weight':k?600:700},l));});
   if(AP[p.id].period)g.appendChild(el('text',{x:x+BW-4,y:y+BH-4,'text-anchor':'end','class':'era'},AP[p.id].period));
   var ttl=el('title',{},p.id+' '+p.title+' ('+(KINDS[p.kind]||p.kind)+', '+p.status+') readers '+pct(AP[p.id].visit||0)); g.appendChild(ttl);
   g.addEventListener('click',function(){pick(p.id);}); gN.appendChild(g); nodes[p.id]=g;});
 svg.appendChild(gE); svg.appendChild(gN); if(sel)mark(sel); else if(road)mark(null);
}
function mark(id){ Object.keys(nodes).forEach(function(k){nodes[k].classList.remove('sel');nodes[k].classList.remove('dim');nodes[k].classList.remove('onroad');});
 edges.forEach(function(e){e.classList.remove('road');e.classList.remove('hot');e.classList.remove('dim');});
 if(id===null&&road){ var on={}; road.road.forEach(function(st){on[st[0]]=1;}); on[road.end]=1; var steps={}; road.road.forEach(function(st){steps[st[0]+'>'+P[st[0]].choices[st[1]].to]=1;});
  edges.forEach(function(e){var r=steps[e._from+'>'+e._to]; e.classList.toggle('road',!!r); e.classList.toggle('dim',!r);});
  Object.keys(nodes).forEach(function(k){ if(on[k])nodes[k].classList.add('onroad'); else nodes[k].classList.add('dim'); }); return; }
 if(id===null)return;
 var near={}; near[id]=1; edges.forEach(function(e){var on=e._from==id||e._to==id; e.classList.toggle('hot',on); e.classList.toggle('dim',!on); if(on){near[e._from]=1;near[e._to]=1;}});
 Object.keys(nodes).forEach(function(k){ if(!near[k])nodes[k].classList.add('dim'); }); if(nodes[id])nodes[id].classList.add('sel'); }
function pick(id){ sel=id; road=null; mark(id); document.getElementById('side').className=''; var p=P[id], q=AP[id]||{}, side=document.getElementById('side'); side.textContent='';
 side.appendChild(h('h2',p.id+'. '+p.title)); side.appendChild(h('div',(KINDS[p.kind]||p.kind)+' · '+(ST[p.status]||p.status)+(q.period?' · era '+q.period+(ERA[q.period]?' ('+ERA[q.period]+')':''):'')+' · simulated readers who pass here: '+pct(q.visit||0),'meta'));
 if(p.plot)side.appendChild(h('p',p.plot,'plot'));
 var into=B.pages.filter(function(x){return (x.choices||[]).some(function(c){return c.to===id;});});
 if(into.length){var d=h('div','','meta');d.appendChild(document.createTextNode('Reached from: '));into.forEach(function(x,i){var b=h('b',x.id+' '+x.title);b.style.cursor='pointer';b.addEventListener('click',function(){pick(x.id);focus(x.id);});d.appendChild(b);if(i<into.length-1)d.appendChild(document.createTextNode(' · '));});side.appendChild(d);}
 (p.choices||[]).forEach(function(c,i){ var box=h('div','','ch'), b=h('b','→ '+c.to+'  '+c.text); b.addEventListener('click',function(){pick(c.to);focus(c.to);}); box.appendChild(b);
  var t=P[c.to]; box.appendChild(h('div','to '+(t?t.title+' ('+(KINDS[t.kind]||t.kind)+')':'a missing page'),'meta'));
  if(c.needs)box.appendChild(h('div','needs: '+c.needs,'meta')); if(c.effects&&c.effects.length)box.appendChild(h('div','does: '+c.effects.join(', '),'meta'));
  var pl=(q.pulls||[])[i]||[]; box.appendChild(h('div','rubric: '+(pl.length?pl.join(', '):'no pull')+' · predicted '+pct((q.shares||[])[i]||0)+' · simulated '+pct((q.taken||[])[i]||0),'meta'));
  var bar=h('div','','bar'); bar.style.width=Math.max(2,Math.round(100*((q.taken||[])[i]||0)))+'%'; box.appendChild(bar); side.appendChild(box); });
 var ex=q.expect||{}, ek=Object.keys(ex); if(ek.length){ side.appendChild(h('h3','Readers who reach this page')); var et=document.createElement('table');
  ek.forEach(function(k){ var e=ex[k], r=h('tr'); r.appendChild(h('td',k)); r.appendChild(h('td',e[0]+' ('+e[1]+(e[1]!==e[2]?' to '+e[2]:'')+')')); et.appendChild(r); });
  side.appendChild(et); side.appendChild(h('div','Average, and the usual range (10th to 90th percentile) of simulated readers, who start with slightly different stats.','meta')); } }
var ERA={}; (A.periods||[]).forEach(function(e){ERA[e.letter]=e.name;});
var START=(B.pages.find(function(p){return p.kind==='start';})||{}).id, road=null;
function decode(code){ var n=START, out=[], re=/([A-Z])(\d*)/g, m, txt=code.trim().toUpperCase();
 if(!/^([A-Z]\d*)+$/.test(txt))throw 'A road code is letters (eras) each followed by two-digit choices.';
 while((m=re.exec(txt))){ var L=m[1], d=m[2]; if(d.length%2)throw 'Era '+L+': choices are two digits each.';
  for(var k=0;k<d.length;k+=2){ var i=parseInt(d.substr(k,2),10)-1, p=P[n];
   if((AP[n]||{}).period!==L)throw 'Page '+n+' ('+p.title+') is in era '+(AP[n]||{}).period+', but the code is at era '+L+'.';
   if(!p.choices[i])throw 'Page '+n+' ('+p.title+') has no choice '+d.substr(k,2)+'.';
   out.push([n,i]); n=p.choices[i].to; } }
 return {road:out,end:n}; }
function showRoad(code){ var side=document.getElementById('side'); side.textContent=''; var r;
 try{ r=decode(code); }catch(e){ side.appendChild(h('h2','Not a road')); side.appendChild(h('p',String(e),'meta')); return; }
 road=r; sel=null; mark(null);
 side.appendChild(h('h2','A road')); var cd=h('code',code.trim().toUpperCase()); side.appendChild(cd);
 var e=P[r.end]; side.appendChild(h('p','ends at '+e.id+' '+e.title+' ('+(KINDS[e.kind]||e.kind)+'), after '+r.road.length+' choices','meta'));
 var cur=null; r.road.forEach(function(st){ var p=P[st[0]], c=p.choices[st[1]], L=AP[st[0]].period;
  if(L!==cur){cur=L; side.appendChild(h('div',L+'  '+(ERA[L]||''),'meta'));}
  var d=h('div','','step'); var b=h('b',p.id+' '+p.title); b.style.cursor='pointer'; b.addEventListener('click',function(){pick(p.id);focus(p.id);});
  d.appendChild(b); d.appendChild(document.createTextNode('  '+('0'+(st[1]+1)).slice(-2)+' → '+c.text)); side.appendChild(d); });
 focus(r.end); }
// ---- read as a reader: starting stats (chosen, nudged at random), effects applied, only the choices your sheet allows ----
var CFG=B.config||{}, R=null, showLocked=false;
function startSheet(){ var s={}; (CFG.skills||[]).forEach(function(k){s[k]=0;}); Object.keys(CFG.start||{}).forEach(function(k){s[k]=CFG.start[k];});
 Object.keys(CFG.axes||{}).forEach(function(a){var k=CFG.axes[a][0]; if(s[k]===undefined)s[k]=0;}); s.items=[]; return s; }
function needsOk(s,needs){ if(!needs)return true; return needs.split(/\s+or\s+/).some(function(alt){ return alt.split(/\s+and\s+/).every(function(part){
  part=part.trim(); if(part.indexOf('item:')===0)return s.items.indexOf(part.slice(5))>=0; var w=part.split(' '), name=w[0], num=+(w[1]||1);
  if(CFG.axes&&CFG.axes[name])return (s[CFG.axes[name][0]]||0)*CFG.axes[name][1]>=num; return (s[name]||0)+itemBonus(s,name)>=num; }); }); }
function itemBonus(s,name){ var b=0, ib=CFG.item_bonus||{}; s.items.forEach(function(i){ b+=((ib[i]||{})[name]||0); }); return b; }
function applyFx(s,fx){ s=JSON.parse(JSON.stringify(s)); var cap=CFG.cap||9; (fx||[]).forEach(function(e){
  if(e.indexOf('item:')===0){ if(s.items.indexOf(e.slice(5))<0)s.items.push(e.slice(5)); return; }
  if(e.indexOf('lose:')===0){ s.items=s.items.filter(function(x){return x!==e.slice(5);}); return; }
  var m=/^([a-z_]+)([+-])(\d+)$/.exec(e); if(!m)return; var d=(m[2]==='+'?1:-1)*(+m[3]), k=m[1];
  if(CFG.axes&&CFG.axes[k]){d*=CFG.axes[k][1]; k=CFG.axes[k][0];} s[k]=Math.max(-cap,Math.min(cap,(s[k]||0)+d)); }); return s; }
function codeOf(path){ var g={}, letters=(A.periods||[]).map(function(x){return x.letter;}); path.forEach(function(st){var L=(AP[st[0]]||{}).period||'A'; (g[L]=g[L]||[]).push(st[1]+1);});
 var used=Object.keys(g).sort(); if(!used.length)return ''; var last=used[used.length-1], out='';
 for(var i=0;i<letters.length&&letters[i]<=last;i++){ out+=letters[i]+(g[letters[i]]||[]).map(function(v){return ('0'+v).slice(-2);}).join(''); } return out; }
function readerSetup(){ R=null; road=null; sel=null; mark(null); var side=document.getElementById('side'); side.textContent=''; side.className='rd';
 var PB=CFG.start_points||0, MX=CFG.start_max||5, stats=CFG.stats||[];
 side.appendChild(h('h2','Read as a reader')); side.appendChild(h('p',(PB?'Make a character: spend '+PB+' points on the stats (0 to '+MX+' each), evenly, at random or by hand. ':'Choose your starting stats, or nudge them at random. ')+'Then begin: each choice changes your sheet, and only the choices your sheet allows are shown.','meta'));
 var keys=PB?stats.slice():stats.concat(['coins']), inputs={}, left=h('div','','meta');
 function even(){ var a={}; stats.forEach(function(k,i){a[k]=Math.floor(PB/stats.length)+(i<PB%stats.length?1:0);}); return a; }
 var init=PB?even():null;
 keys.forEach(function(k){ var r=h('div','','row'); r.appendChild(h('span',k.charAt(0).toUpperCase()+k.slice(1))); var inp=document.createElement('input'); inp.type='number'; inp.min=0; inp.max=PB?MX:(CFG.cap||9);
  inp.value=PB?init[k]:((CFG.start||{})[k]!==undefined?CFG.start[k]:0); inp.setAttribute('aria-label',k); inp.oninput=count; inputs[k]=inp; r.appendChild(inp); side.appendChild(r); });
 function used(){ return stats.reduce(function(t,k){return t+(parseInt(inputs[k].value,10)||0);},0); }
 var j=CFG.start_jitter||1, b1=h('button',PB?'Surprise me':'Randomize slightly (\u00b1'+j+')'), b2=h('button','Begin at page '+START), b3=h('button',PB?'Spread evenly':'Reset');
 function count(){ if(!PB)return; var u=used(); left.textContent=(PB-u)+' of '+PB+' points left'+(u>PB?' (too many)':''); b2.disabled=u!==PB||stats.some(function(k){return (parseInt(inputs[k].value,10)||0)>MX;}); }
 b1.onclick=function(){ if(PB){ var a={}; stats.forEach(function(k){a[k]=0;}); var n=0; while(n<PB){ var k=stats[Math.floor(Math.random()*stats.length)]; if(a[k]<MX){a[k]++;n++;} } stats.forEach(function(k){inputs[k].value=a[k];}); count(); return; }
  stats.forEach(function(k){ var base=(CFG.start||{})[k]||1; inputs[k].value=Math.max(1,base+Math.floor(Math.random()*(2*j+1))-j); }); };
 b3.onclick=function(){ var a=PB?even():null; keys.forEach(function(k){ inputs[k].value=PB?a[k]:((CFG.start||{})[k]||0); }); count(); };
 b2.onclick=function(){ var s=startSheet(); keys.forEach(function(k){ s[k]=Math.max(0,Math.min(CFG.cap||9,parseInt(inputs[k].value,10)||0)); }); R={sheet:s,page:START,path:[],hist:[]}; readerShow(); };
 side.appendChild(left); side.appendChild(b1); side.appendChild(b3); side.appendChild(b2); count(); }
function readerShow(){ var side=document.getElementById('side'); side.textContent=''; side.className='rd'; var p=P[R.page], q=AP[R.page]||{}, ex=q.expect||{};
 road={road:R.path,end:R.page}; sel=null; mark(null); if(nodes[R.page])nodes[R.page].classList.add('sel'); focus(R.page);
 side.appendChild(h('h2',p.id+'. '+p.title)); side.appendChild(h('div',(KINDS[p.kind]||p.kind)+' \u00b7 '+(ST[p.status]||p.status)+(q.period?' \u00b7 era '+q.period:''),'meta'));
 if(p.plot)side.appendChild(h('p',p.plot,'plot'));
 var code=codeOf(R.path); if(code){ var c=h('div','Your road so far: ','meta'); c.appendChild(h('code',code)); side.appendChild(c); }
 // the sheet: yours against the readers who reach this page (average, and the usual range: 10th to 90th percentile)
 var keys=(CFG.stats||[]).concat(['coins']).concat((CFG.skills||[]).filter(function(k){return R.sheet[k]||(ex[k]&&ex[k][2]);}));
 Object.keys(CFG.axes||{}).forEach(function(a){var k=CFG.axes[a][0]; if(keys.indexOf(k)<0)keys.push(k);});
 ['works','horde'].forEach(function(k){ if(keys.indexOf(k)<0&&(R.sheet[k]||ex[k]))keys.push(k); });
 var t=document.createElement('table'), hr=h('tr'); ['','You','Readers here: average (usual range)'].forEach(function(x){hr.appendChild(h('th',x));}); t.appendChild(hr);
 var AXN={ge:'good (+) / evil (\u2212)', lc:'law (+) / chaos (\u2212)'};
 keys.forEach(function(k){ var r=h('tr'), you=R.sheet[k]||0, e=ex[k]; r.appendChild(h('td',AXN[k]||k)); var td=h('td',String(you)); td.className='hi'+(e?(you<e[1]?' lo':you>e[2]?' up':''):''); r.appendChild(td);
  r.appendChild(h('td',e?e[0]+' ('+e[1]+(e[1]!==e[2]?' to '+e[2]:'')+')':(P[R.page].choices.length?'\u2014':'')));
  t.appendChild(r); });
 side.appendChild(t); if(R.sheet.items.length)side.appendChild(h('div','Carrying: '+R.sheet.items.join(', '),'meta'));
 side.appendChild(h('div','Red: below most readers here; green: above them.','meta'));
 if(p.choices&&p.choices.length){ side.appendChild(h('h3','What do you do?'));
  var shown=0; p.choices.forEach(function(c,i){ var ok=needsOk(R.sheet,c.needs); if(!ok&&!showLocked)return; shown++;
   var b=h('button','\u2192 '+c.text,'opt'+(ok?'':' locked')); if(c.effects&&c.effects.length)b.appendChild(h('div',c.effects.join(', '),'meta'));
   if(!ok){ b.disabled=true; b.appendChild(h('div','needs '+c.needs,'meta')); } else b.onclick=function(){ R.hist.push({sheet:R.sheet,page:R.page}); R.path.push([R.page,i]); R.sheet=applyFx(R.sheet,c.effects); R.page=c.to; readerShow(); };
   side.appendChild(b); });
  var hidden=p.choices.filter(function(c){return !needsOk(R.sheet,c.needs);}).length;
  if(hidden){ var lk=document.createElement('label'); var cb=document.createElement('input'); cb.type='checkbox'; cb.checked=showLocked; cb.onchange=function(){showLocked=cb.checked; readerShow();};
   lk.appendChild(cb); lk.appendChild(document.createTextNode(' Show the '+hidden+' choice'+(hidden>1?'s':'')+' your sheet does not allow yet')); side.appendChild(lk); } }
 else side.appendChild(h('h3', p.status==='blank'?'This road is not written yet.':'The end'));
 var bk=h('button','Back one step'); bk.disabled=!R.hist.length; bk.onclick=function(){ var hh=R.hist.pop(); R.path.pop(); R.sheet=hh.sheet; R.page=hh.page; readerShow(); };
 var rs=h('button','Start again'); rs.onclick=readerSetup; side.appendChild(bk); side.appendChild(rs); }
function focus(id){ var box=document.getElementById('treeBox'); if(!AP[id])return; box.scrollTo({left:Math.max(0,X(id)*zoom-box.clientWidth/2),top:Math.max(0,Y(id)*zoom-box.clientHeight/2),behavior:'smooth'}); }
document.getElementById('zin').onclick=function(){zoom=Math.min(2.5,zoom*1.25);draw();}; document.getElementById('zout').onclick=function(){zoom=Math.max(0.25,zoom/1.25);draw();};
document.getElementById('readBtn').onclick=function(){ document.querySelector('nav button[data-v=tree]').click(); readerSetup(); };
document.getElementById('roadGo').onclick=function(){showRoad(document.getElementById('roadIn').value);};
document.getElementById('roadIn').addEventListener('keydown',function(e){if(e.key==='Enter')showRoad(this.value);});
document.getElementById('heat').onchange=draw; document.getElementById('stubs').onchange=draw; document.getElementById('bystatus').onchange=draw;
document.getElementById('find').addEventListener('keydown',function(e){ if(e.key!=='Enter')return; var v=this.value.trim().toLowerCase(); if(!v)return;
 var hit=B.pages.find(function(p){return String(p.id)===v;})||B.pages.find(function(p){return p.title.toLowerCase().indexOf(v)>=0||(p.plot||'').toLowerCase().indexOf(v)>=0;}); if(hit){pick(hit.id);focus(hit.id);} });
draw();
// ---- charts ----
var C=document.getElementById('charts'), T=A.targets||{};
function card(title,note,wide){var c=h('div','',wide?'card wide':'card');c.appendChild(h('h3',title));if(note)c.appendChild(h('p',note));C.appendChild(c);return c;}
function hbars(c,rows,maxv,fmt){ var bh=20, lw=190, w=560, s=el('svg',{viewBox:'0 0 '+w+' '+(rows.length*(bh+6)+6),width:'100%'});
 rows.forEach(function(r,i){var y=4+i*(bh+6), bw=(w-lw-70)*r.v/(maxv||1); s.appendChild(el('text',{x:lw-6,y:y+bh-6,'text-anchor':'end','font-size':12},r.label));
  s.appendChild(el('rect',{x:lw,y:y,width:Math.max(1,bw),height:bh,rx:3,fill:r.fill||'var(--gold)',stroke:'var(--line)'})); s.appendChild(el('text',{x:lw+bw+5,y:y+bh-6,'font-size':12},fmt(r.v)));
  if(r.t!==undefined){var tx=lw+(w-lw-70)*r.t/(maxv||1);s.appendChild(el('line',{x1:tx,x2:tx,y1:y-2,y2:y+bh+2,stroke:'var(--line)','stroke-width':3}));}});
 c.appendChild(s); }
if(A.dist){ var ncp=(+A.dist['2'])+(+A.dist['3'])+(+A.dist['4']); var tc=T.choices||{};
 hbars(card('Choices per page',ncp+' choice pages. Bar: the book; line: the target.'),[{label:'2 choices',v:A.dist['2']/ncp,t:tc['2']},{label:'3 choices',v:A.dist['3']/ncp,t:tc['3']},{label:'4 or more',v:A.dist['4']/ncp,t:tc['4']}],1,pct);
 var tk=T.kinds||{}, ks=Object.keys(tk); Object.keys(A.kinds||{}).forEach(function(k){if(ks.indexOf(k)<0)ks.push(k);});
 hbars(card('Endings by kind',ends.length+' endings (target '+(T.endings||[]).join(' to ')+').'),ks.map(function(k){return {label:k,v:A.kinds[k]||0,t:tk[k],fill:kc('end:'+k)};}),Math.max.apply(null,ks.map(function(k){return Math.max(A.kinds[k]||0,tk[k]||0);}))*1.15,function(v){return String(v);});
 hbars(card('Pages by status','How far each page has come: blank, sketch, outline, draft, polished.'),(A.statuses||[]).map(function(s){return {label:s.name,v:s.count,fill:'var(--s-'+s.name+')'};}),Math.max.apply(null,(A.statuses||[{count:1}]).map(function(s){return s.count;}))*1.15||1,function(v){return String(v);});
 var lc=card('Road lengths','Every road a reader can walk ('+(A.roads_total||0).toLocaleString()+'), by choice pages from the start, coloured by the kind of ending. Dashed: a full life begins; the longest allowed.');
 var Ls=A.lengths||{}, maxd=Math.max(T.longest||25, A.longest||0)+1, tot=A.roads_total||1, peak=0, kinds=['life','small','trap','early'];
 Object.keys(Ls).forEach(function(d){var s=0;Object.keys(Ls[d]).forEach(function(k){s+=Ls[d][k];});peak=Math.max(peak,s/tot);});
 var w=560,gh=200,s=el('svg',{viewBox:'0 0 '+w+' '+(gh+40),width:'100%'}), bw=(w-20)/(maxd+1);
 for(var d=0;d<=maxd;d++){ var yb=gh; kinds.concat(Object.keys(Ls[d]||{}).filter(function(k){return kinds.indexOf(k)<0;})).forEach(function(k){ var v=((Ls[d]||{})[k]||0)/tot, hh=gh*0.92*v/(peak||1); if(hh>0){s.appendChild(el('rect',{x:10+d*bw+1,y:yb-hh,width:bw-2,height:hh,fill:kc('end:'+k),stroke:'var(--line)','stroke-width':.5}));} yb-=hh;});
  if(d%2===0)s.appendChild(el('text',{x:10+d*bw+bw/2,y:gh+14,'text-anchor':'middle','font-size':10},String(d))); }
 [[(T.full_length||[18])[0],'full life'],[T.longest||25,'longest']].forEach(function(l){var x=10+(l[0]+0.5)*bw;s.appendChild(el('line',{x1:x,x2:x,y1:0,y2:gh,stroke:'var(--line)','stroke-dasharray':'5 4'}));s.appendChild(el('text',{x:x+3,y:12,'font-size':11,'font-weight':700},l[1]));});
 lc.appendChild(s);
 var ec=card('Readers at each ending','Predicted by the wording rubric (bar) against the cap of '+pct(T.max_share||0.05)+' (line).',true);
 hbars(ec,(A.endings||[]).map(function(e){return {label:(e.id+' '+e.title).slice(0,28),v:e.predicted,t:T.max_share,fill:kc(e.kind)};}),Math.max(0.1,Math.max.apply(null,(A.endings||[{predicted:0}]).map(function(e){return e.predicted;}))*1.05),pct);
}
// ---- endings ----
var et=document.getElementById('endTable'), hr=h('tr');['Page','Ending','Kind','Status','Roads','Shortest','Longest','Predicted','Simulated','A typical road (click)'].forEach(function(t){hr.appendChild(h('th',t));});et.appendChild(hr);
(A.endings||[]).forEach(function(e){var r=h('tr');[e.id,e.title,e.kind.replace('end:',''),e.status,e.roads.toLocaleString(),e.shortest,e.longest,pct(e.predicted),pct(e.simulated)].forEach(function(v){r.appendChild(h('td',String(v)));});
 var tc=h('td'); if(e.typical){var cc=h('code',e.typical);tc.appendChild(cc);} r.appendChild(tc);
 r.style.cursor='pointer';r.addEventListener('click',function(){document.querySelector('nav button[data-v=tree]').click(); if(e.typical){document.getElementById('roadIn').value=e.typical;showRoad(e.typical);} else {pick(e.id);focus(e.id);}});et.appendChild(r);});
var eh=document.createElement('p'); eh.className='meta'; eh.textContent='Road codes: each era of the life is a letter, followed by the choices made in it (two digits: the choice\'s place on its page). A bare letter is an era slept through. Eras: '+(A.periods||[]).map(function(x){return x.letter+' '+x.name;}).join(' · ');
et.parentNode.insertBefore(eh,et);
// ---- flags ----
var fb=document.getElementById('flagBox'), FL=A.flags||[];
fb.appendChild(h('p','Creative flags: pages that need a writer\'s attention because the tree changed (made by cyoa.py insert, cull, retarget, status, and by sync). Mark one done with: cyoa.py done PLAN NUMBER.','meta'));
if(!FL.length)fb.appendChild(h('p','No open flags.'));
var ft=document.createElement('table'); var fhr=h('tr'); ['Page','Kind','Note','Since'].forEach(function(t){fhr.appendChild(h('th',t));}); ft.appendChild(fhr);
FL.forEach(function(f){var r=h('tr');[String(f.page)+(P[f.page]?' '+P[f.page].title:''),f.kind,f.note,f.at].forEach(function(v){r.appendChild(h('td',v));});
 r.style.cursor='pointer'; r.addEventListener('click',function(){document.querySelector('nav button[data-v=tree]').click(); if(P[f.page]){pick(f.page);focus(f.page);}}); ft.appendChild(r);});
if(FL.length)fb.appendChild(ft);
// ---- audit ----
var ab=document.getElementById('auditBox');[['Failures',A.fail,'fail'],['Warnings',A.warn,''],['Summary',A.info,'']].forEach(function(s){ab.appendChild(h('h3',s[0]+' ('+s[1].length+')'));var u=h('ul','','audit');(s[1].length?s[1]:['None.']).forEach(function(t){u.appendChild(h('li',t,s[2]));});ab.appendChild(u);});
})();
</script></body></html>
'''


def render(book_json, analysis_json):
    def safe(d):
        return json.dumps(d, ensure_ascii=False).replace('</', '<\\/')
    return (TEMPLATE.replace('__TITLE__', html.escape(book_json.get('title', 'Book'))).replace('__BOOK__', safe(book_json))
            .replace('__ANALYSIS__', safe(analysis_json)))


def write(book_path, analysis_path, out_path):
    b = json.load(open(book_path, encoding='utf-8'))
    a = json.load(open(analysis_path, encoding='utf-8'))
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(render(b, a))


if __name__ == '__main__':
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    write(*sys.argv[1:])
