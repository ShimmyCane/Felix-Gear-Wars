// The play tracker: where each person spends their time, and how their levels go. It is kept on this device only, one record
// per person (fgw.track.<reader id>, or fgw.track.shared when nobody is picked in the reader chip). The record holds whole
// seconds by day and by area (a screen, a level), level plays and results, button presses and the settings each person
// picks. Nothing is sent anywhere. tracker.html shows it to grown-ups and copies or saves it as JSON for design notes.
// Time counts while the page is visible and someone is using it: a menu with no touch for two minutes does not count, a
// level being played does. The record is written about every 10 seconds, and when the page is hidden or closed.
(function () {
  'use strict';
  var PREFIX = 'fgw.track.', SHARED = 'shared', KEEP_DAYS = 90, IDLE_MS = 120000, SAVE_MS = 10000;
  // the area of a page that has no game screen of its own ('off' counts nothing: the tracker page itself)
  var PAGE_AREA = { 'campaign4.html': 'campaign4', 'duel.html': 'duel', 'campaign3.html': 'map:3', 'tracker.html': 'off' };
  var cur = { key: '', data: null, dirty: false, area: 'home', last: Date.now(), timer: null };
  var lastInput = Date.now();

  function get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function put(k, v) { try { localStorage.setItem(k, v); return true; } catch (e) { return false; } }   // storage full or blocked: the tracker stops saving, play goes on
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function dayOf(d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }
  function blank() { return { v: 1, first: '', days: {}, levels: {}, acts: {}, looks: {} }; }
  function parse(k) { try { var d = JSON.parse(get(k) || 'null'); return d && d.v === 1 ? d : blank(); } catch (e) { return blank(); } }
  function keyNow() { return PREFIX + (get('fgw.reader') || SHARED); }

  function save() {
    if (cur.data && cur.key && cur.dirty) {
      var cutoff = new Date(); cutoff.setDate(cutoff.getDate() - KEEP_DAYS); var old = dayOf(cutoff);
      Object.keys(cur.data.days).forEach(function (d) { if (d < old) delete cur.data.days[d]; });
      put(cur.key, JSON.stringify(cur.data));
    }
    cur.dirty = false;
  }
  // the record of the person using the device now (the reader chip); when the chip changes, the old record is saved first
  function rec() {
    var k = keyNow();
    if (!cur.data || k !== cur.key) { save(); cur.key = k; cur.data = parse(k); }
    return cur.data;
  }
  function touch() {
    cur.dirty = true;
    if (!cur.timer) cur.timer = setTimeout(function () { cur.timer = null; save(); }, SAVE_MS);
  }

  // the clock: one second at a time, a late timer counts at most 5 seconds
  setInterval(function () {
    var now = Date.now(), dt = Math.min(5, (now - cur.last) / 1000);
    cur.last = now;
    if (document.hidden || cur.area === 'off') return;
    if (cur.area.indexOf('play:') !== 0 && now - lastInput > IDLE_MS) return;   // a menu nobody touches does not count
    var sec = Math.round(dt); if (sec < 1) return;
    var d = rec(), day = dayOf(new Date());
    var row = d.days[day] || (d.days[day] = { s: 0, a: {} });
    row.s += sec; row.a[cur.area] = (row.a[cur.area] || 0) + sec;
    if (!d.first) d.first = day;
    touch();
  }, 1000);

  ['pointerdown', 'keydown', 'touchstart'].forEach(function (ev) {
    document.addEventListener(ev, function () { lastInput = Date.now(); }, { passive: true, capture: true });
  });
  document.addEventListener('visibilitychange', function () { if (document.hidden) save(); });
  window.addEventListener('pagehide', save);

  // ---- what the game tells the tracker -----------------------------------------------------------
  function area(name) { if (name) cur.area = name; }                       // the screen now: home, map:1, story:c1l1, play:c1l1, paused, result ...
  function act(name) { var d = rec(); d.acts[name] = (d.acts[name] || 0) + 1; touch(); }        // a button or a move: place gear, train, call wave ...
  function look(key, value) { var d = rec(), k = key + '=' + value; d.looks[k] = (d.looks[k] || 0) + 1; touch(); }   // a setting picked
  function level(id) { var d = rec(); return d.levels[id] || (d.levels[id] = { plays: 0, wins: 0, losses: 0, quits: 0, stars: 0, waves: 0 }); }
  function started(id) { level(id).plays++; touch(); }
  function outcome(id, win, stars, waves) {
    var r = level(id);
    if (win) { r.wins++; r.stars = Math.max(r.stars, stars || 0); } else r.losses++;
    if (waves) r.waves = Math.max(r.waves, waves);
    touch();
  }
  function quit(id) { level(id).quits++; touch(); }                         // left a level before it ended

  // ---- for the tracker page ------------------------------------------------------------------------
  function all() {
    if (cur.dirty) save();
    var out = [];
    try { for (var i = 0; i < localStorage.length; i++) { var k = localStorage.key(i); if (k && k.indexOf(PREFIX) === 0) out.push({ id: k.slice(PREFIX.length), data: parse(k) }); } } catch (e) { /* storage blocked */ }
    return out;
  }
  function forget(id) {
    try { localStorage.removeItem(PREFIX + id); } catch (e) { /* ignore */ }
    if (cur.key === PREFIX + id) { cur.data = null; cur.key = ''; cur.dirty = false; }
  }

  window.Track = { area: area, act: act, look: look, started: started, outcome: outcome, quit: quit, all: all, forget: forget, save: save };
  var here = location.pathname.split('/').pop() || 'index.html';
  if (PAGE_AREA[here]) area(PAGE_AREA[here]);
})();
