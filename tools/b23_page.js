// Builds the self-contained chart page for a tools/b23_harness.js sweep (no server, opens from file://).
// Sections: summary per variant, win rate by level (one line per variant, per book and policy), the level table, traces
// (when the sweep was run with --trace), and the training data as JSON with a download button.
'use strict';
module.exports = function (data) {
  var slim = JSON.parse(JSON.stringify(data));
  slim.variants.forEach(function (v) { v.rows.forEach(function (r) { delete r.sample; }); });
  var text = JSON.stringify(slim, null, 1);
  var html = '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Campaign 2 and 3 harness: ' + data.tag + '</title>' +
    '<style>body{font:14px system-ui,sans-serif;margin:16px;max-width:1100px;background:#f6f0e0;color:#2b2218}h1{font-size:20px}h2{font-size:16px;margin-top:26px}table{border-collapse:collapse;font-size:12px}td,th{border:1px solid #c9b98f;padding:2px 6px;text-align:right}th{background:#e8dcb8}td:first-child,th:first-child{text-align:left}' +
    'svg{background:#fffaf0;border:1px solid #c9b98f;max-width:100%}select,button{font:inherit}pre{background:#fffaf0;border:1px solid #c9b98f;padding:8px;max-height:260px;overflow:auto;font-size:11px}.key span{display:inline-block;margin-right:14px}.key i{display:inline-block;width:12px;height:12px;vertical-align:-1px;margin-right:4px}</style></head><body>' +
    '<h1>Campaign 2 and 3 harness: ' + data.tag + '</h1><p>' + (data.note || '') + '<br>Made ' + data.made + ', mode ' + data.mode + ', ' + data.seeds + ' seeds per level, policies ' + data.policies.join(', ') + ', ' + data.seconds + ' s to run. A policy is a fixed, simple way of playing; a result is what a steady player gets, not a limit.</p>' +
    '<h2>Summary</h2><div id="sum"></div><h2>Win rate by level</h2><p>Choose the book and policy. Each line is one variant; the x axis is the level in order (the boss is every fifth).</p>' +
    '<p><select id="book"></select> <select id="pol"></select> <select id="metric"><option value="win">win rate</option><option value="leak">share of lives lost</option><option value="powerRatio">your power / wave power</option><option value="idle">idle unit buildings</option></select></p><div class="key" id="key"></div><div id="chart"></div>' +
    '<h2>Level table</h2><div id="tbl"></div><h2>Traces</h2><div id="traces"></div>' +
    '<h2>Training data (JSON)</h2><p>The settings and results of every run, without traces. <button id="dl">Download the full JSON</button></p><pre id="json"></pre>' +
    '<script id="D" type="application/json">' + JSON.stringify(data).replace(/</g, '\\u003c') + '</script><script id="T" type="text/plain">' + text.replace(/</g, '\\u003c') + '</script>' +
    '<script>(function(){var D=JSON.parse(document.getElementById("D").textContent),$=function(i){return document.getElementById(i)},COL=["#2a5d9f","#c8571f","#2e8b57","#8b3a8b","#b8860b","#555","#c0392b","#16a085"];' +
    '$("json").textContent=document.getElementById("T").textContent;$("dl").onclick=function(){var a=document.createElement("a");a.href=URL.createObjectURL(new Blob([JSON.stringify(D)],{type:"application/json"}));a.download="harness-results.json";a.click()};' +
    'var sum="<table><tr><th>variant</th><th>book/policy</th><th>win</th><th>boss win</th><th>lives lost</th><th>stars</th><th>idle</th><th>power ratio</th></tr>";' +
    'D.variants.forEach(function(v){Object.keys(v.summary).forEach(function(k){var s=v.summary[k];sum+="<tr><td>"+v.name+"</td><td>"+k+"</td><td>"+Math.round(s.win*100)+"%</td><td>"+Math.round(s.boss*100)+"%</td><td>"+Math.round(s.leakShare*100)+"%</td><td>"+s.stars.toFixed(2)+"</td><td>"+Math.round(s.idle*100)+"%</td><td>"+s.powerRatio+"</td></tr>"})});$("sum").innerHTML=sum+"</table>";' +
    'var books=[],pols=D.policies;D.variants[0].rows.forEach(function(r){if(books.indexOf(r.book)<0)books.push(r.book)});' +
    'books.forEach(function(b){$("book").add(new Option("campaign "+b,b))});pols.forEach(function(p){$("pol").add(new Option(p,p))});' +
    'function val(r,m){return m==="win"?r.win:m==="leak"?r.leaks/r.lives:m==="powerRatio"?r.powerRatio:r.idle}' +
    'function draw(){var b=+$("book").value,p=$("pol").value,m=$("metric").value,W=1000,H=300,L=40,B=30,mx=0,n=0,out="";' +
    'var ser=D.variants.map(function(v){var rs=v.rows.filter(function(r){return r.book===b&&r.policy===p});n=Math.max(n,rs.length);rs.forEach(function(r){mx=Math.max(mx,val(r,m))});return rs});mx=m==="win"||m==="leak"||m==="idle"?1:Math.max(1,mx*1.1);' +
    'for(var g=0;g<=4;g++){var y=H-B-(H-B-10)*g/4;out+="<line x1="+L+" x2="+W+" y1="+y+" y2="+y+" stroke=#ddd /><text x=4 y="+(y+4)+" font-size=11>"+(mx*g/4).toFixed(m==="powerRatio"?1:2)+"</text>"}' +
    'ser.forEach(function(rs,i){var pts=rs.map(function(r,j){return(L+(W-L-10)*j/Math.max(1,n-1)).toFixed(1)+","+(H-B-(H-B-10)*val(r,m)/mx).toFixed(1)}).join(" ");out+="<polyline fill=none stroke-width=2 stroke="+COL[i%COL.length]+" points=\\""+pts+"\\" />"});' +
    'rs0=ser[0]||[];rs0.forEach(function(r,j){if(r.lv===1)out+="<text x="+(L+(W-L-10)*j/Math.max(1,n-1))+" y="+(H-10)+" font-size=10>"+r.ch+"</text>"});' +
    '$("chart").innerHTML="<svg viewBox=\\"0 0 "+W+" "+H+"\\" width="+W+">"+out+"</svg>";$("key").innerHTML=D.variants.map(function(v,i){return"<span><i style=background:"+COL[i%COL.length]+"></i>"+v.name+"</span>"}).join("");' +
    'var t="<table><tr><th>level</th>";D.variants.forEach(function(v){t+="<th>"+v.name+"</th>"});t+="</tr>";var first=D.variants[0].rows.filter(function(r){return r.book===b&&r.policy===p});' +
    'first.forEach(function(r0,j){t+="<tr><td>"+r0.ch+"."+r0.lv+(r0.boss?" boss":"")+"</td>";D.variants.forEach(function(v){var r=v.rows.filter(function(x){return x.book===b&&x.policy===p})[j];if(!r){t+="<td></td>";return}var w=r.win,bg="rgb("+Math.round(255-w*90)+","+Math.round(150+w*80)+","+Math.round(140)+")";t+="<td style=background:"+bg+" title=\\"leaks "+r.leaks+"/"+r.lives+", power ratio "+r.powerRatio+", idle "+Math.round(r.idle*100)+"%, enemy levels "+JSON.stringify(r.enemyLv)+"\\">"+Math.round(w*100)+"% ("+r.leaks+")</td>"});t+="</tr>"});$("tbl").innerHTML=t+"</table>"}' +
    '["book","pol","metric"].forEach(function(i){$(i).onchange=draw});draw();' +
    'var tr="";D.variants.forEach(function(v,vi){v.rows.forEach(function(r,ri){if(r.sample)tr+="<option value=\\""+vi+","+ri+"\\">"+v.name+" | "+r.book+"."+r.ch+"."+r.lv+" "+r.policy+"</option>"})});' +
    'if(!tr)$("traces").textContent="Run the sweep with --trace to add the wave log and the 15 s trace of the first seed.";else{$("traces").innerHTML="<select id=ts>"+tr+"</select><div id=tc></div>";' +
    'var show=function(){var a=$("ts").value.split(","),r=D.variants[a[0]].rows[a[1]],s=r.sample,W=1000,H=260,L=40,B=24,mx=1,T=s.trace;T.forEach(function(x){mx=Math.max(mx,x.allyPower,x.foePower)});var tm=T.length?T[T.length-1].t:1,out="";' +
    '[["allyPower","#2a5d9f"],["foePower","#c8571f"]].forEach(function(k){out+="<polyline fill=none stroke-width=2 stroke="+k[1]+" points=\\""+T.map(function(x){return(L+(W-L-10)*x.t/tm).toFixed(1)+","+(H-B-(H-B-10)*x[k[0]]/mx).toFixed(1)}).join(" ")+"\\" />"});' +
    'var h="<p><span style=color:#2a5d9f>blue: your power on the field</span> <span style=color:#c8571f>orange: enemy power on the field</span> (seconds in, 15 s steps; max "+Math.round(mx)+")</p><svg viewBox=\\"0 0 "+W+" "+H+"\\" width="+W+">"+out+"</svg><table><tr><th>wave</th><th>t</th><th>size</th><th>enemy star</th><th>wave power</th><th>your power</th><th>allies</th><th>leaks</th></tr>";' +
    's.waveLog.forEach(function(w){h+="<tr><td>"+w.n+(w.boss?" boss":"")+"</td><td>"+w.t+"</td><td>"+w.size+"</td><td>"+w.lvl+"</td><td>"+w.wavePower+"</td><td>"+w.allyPower+"</td><td>"+w.allies+"</td><td>"+w.leaks+"</td></tr>"});$("tc").innerHTML=h+"</table>"};$("ts").onchange=show;show()}' +
    '})();</script></body></html>';
  return html;
};
