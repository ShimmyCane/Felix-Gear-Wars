// Felix Gear Wars: screen time (family, per person on each device). The rules are in js/data.js (F.SCREEN, F.screenCheck, F.screenTick).
// This file keeps the state on this device, shows the timer in the upper right, the two minute note, the time-up card,
// and checks the grown-up code. The code is kept only as a salted SHA-256 hash (set it with tools/screen_code.py).
// SHA-256 is written out here so it works from file:// (Web Crypto is not always available there).
(function () {
  'use strict';
  var F = globalThis.FGW;
  // Each person has their own timer on this device. Who is playing is read once, as the page loads (switching reader reloads
  // the page, and the last save before the reload must still go to the person who was playing). Nobody chosen: a shared timer.
  var WHO = (function () { try { return localStorage.getItem('fgw.reader') || ''; } catch (e) { return ''; } })();
  var KEY = 'fgw.screen' + (WHO ? '.' + WHO : ''), GROWN = 'fgw.grownup' + (WHO ? '.' + WHO : '');
  function who() {
    try { var m = (JSON.parse(localStorage.getItem('fgw.roster') || '[]') || []).filter(function (x) { return x.id === WHO; })[0]; if (m && m.name) return m.name; } catch (e) { /* ignore */ }
    return 'The player';
  }
  var state = null, saveAt = 0, dirty = false, chip = null, note = null, out = null, lastKey = '';

  function $(id) { return document.getElementById(id); }
  function today() { return F.screenDay(new Date()); }
  function kind() { return F.screenKind(new Date()); }
  function load() {
    var st = null;
    try { st = JSON.parse(localStorage.getItem(KEY) || 'null'); } catch (e) { st = null; }
    return st && st.day === today() ? st : F.screenFresh(today());
  }
  function save() {
    try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) { /* storage blocked: the limit lasts this page only */ }
    dirty = false; saveAt = Date.now();
  }
  function fresh() { if (!state || state.day !== today()) { state = F.screenFresh(today()); save(); } return state; }
  function unlocked() { try { return localStorage.getItem(GROWN) === today(); } catch (e) { return false; } }
  function check() { return F.screenCheck(fresh(), Date.now(), kind()); }
  function mmss(s) { s = Math.max(0, Math.ceil(s)); return Math.floor(s / 60) + ':' + ('0' + (s % 60)).slice(-2); }
  function mins(s) { return Math.max(1, Math.ceil(s / 60)) + (Math.ceil(s / 60) === 1 ? ' minute' : ' minutes'); }

  // What the chip says, and its colour (warn when two minutes or less, out when play is over).
  function words() { var wk = kind() === 'weekday'; return { word: wk ? 'Play' : 'Session', of: wk ? F.SCREEN.wkdPlays : F.SCREEN.sessions }; }
  function label() {
    var R = F.SCREEN, w = words();
    if (unlocked()) return { t: 'Grown-up mode: no limit', cls: 'free' };
    var c = check();
    if (!c.ok && c.why === 'day') return { t: 'Done for today', cls: 'out' };
    if (!c.ok && c.why === 'rest') return { t: 'Rest: ' + w.word.toLowerCase() + ' ' + (c.sessionNo + 1) + ' in ' + mmss(c.restLeft), cls: 'out' };
    if (c.starts) return { t: w.word + ' ' + c.sessionNo + ' of ' + w.of + ' · ' + mmss(c.left) + ' ready', cls: '' };
    return { t: w.word + ' ' + c.sessionNo + ' of ' + w.of + ' · ' + mmss(c.left) + ' left', cls: c.left <= R.warn ? 'warn' : '' };
  }
  // The words for the time-up card.
  function message(c) {
    if (fresh().ended) return { h: 'Play is done for today', p: 'Sorry, the game is done for today. ' + who() + ' can play again tomorrow.' };
    var w = words();
    if (c.why === 'rest') return { h: 'Time for a rest', p: w.word + ' ' + c.sessionNo + ' of ' + w.of + ' is done. The next one can start in ' + mins(c.restLeft) + '.' };
    return { h: 'Play time is done for today', p: 'All the play for today is used. ' + who() + ' can play again tomorrow.' };
  }

  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; }
  function build() {
    chip = el('div', 'stChip'); chip.setAttribute('aria-live', 'polite');
    note = el('div', 'stNote'); note.setAttribute('role', 'status'); note.hidden = true;
    var ok1 = el('button', 'wideBtn', 'OK'); ok1.type = 'button';
    note.appendChild(el('p', '', '')); note.appendChild(ok1);
    ok1.addEventListener('click', function () { note.hidden = true; });
    out = el('div', 'stOut'); out.setAttribute('role', 'alertdialog'); out.hidden = true;
    var box = el('div', 'stBox');
    box.appendChild(el('h2', '', '')); box.appendChild(el('p', 'hint', ''));
    var ok2 = el('button', 'big go', 'OK'); ok2.type = 'button';
    box.appendChild(ok2); out.appendChild(box);
    ok2.addEventListener('click', function () { out.hidden = true; });
    document.body.appendChild(chip); document.body.appendChild(note); document.body.appendChild(out);
  }
  // The chip sits just left of "who is playing" (reader.js), in the same row at the top right.
  function place() {
    var rc = $('readerChip'), r = rc ? rc.getBoundingClientRect() : null;
    chip.style.right = (r && r.width ? Math.round(window.innerWidth - r.left + 8) : 8) + 'px';
  }
  function render() {
    if (!chip) return;
    place();
    var l = label(), key = l.t + '|' + l.cls;
    if (key === lastKey) return;
    lastKey = key; chip.textContent = l.t; chip.className = 'stChip' + (l.cls ? ' ' + l.cls : '');
  }
  function showNote() {
    note.querySelector('p').textContent = kind() === 'weekday' ? 'Two minutes left today. Finish this level, then it is time to rest.' : 'Two minutes left in this session.';
    note.hidden = false;
  }
  function showOut(c) {
    var m = message(c);
    out.querySelector('h2').textContent = m.h; out.querySelector('p').textContent = m.p;
    note.hidden = true; out.hidden = false;
  }

  // Count dt seconds of play (the game calls this only while a level is on screen and the page is visible).
  // Returns 'out' when the time is up (the game then leaves the level), or ''.
  function tick(dt) {
    if (!chip || unlocked()) return '';
    var ev = F.screenTick(fresh(), dt, Date.now(), kind());
    if (ev === 'warn') showNote();
    if (ev === 'out') { showOut(check()); save(); render(); return 'out'; }
    dirty = true;
    if (ev === 'warn' || Date.now() - saveAt > 5000) save();   // saved every 5 seconds of play, and at each warning
    render();
    return ev;
  }
  // The gate before a level starts: a session begins here (weekends), or the time-up card says why not.
  function gate() {
    if (unlocked()) return true;
    var c = check();
    if (!c.ok) { showOut(c); return false; }
    if (c.starts) { state.sessions = c.sessionNo; state.left = c.left; state.extra = 0; save(); }   // c.left: a session, plus any adult grant
    render(); return true;
  }
  // Can Felix play now? (no side effects: the story card uses it to grey out Play)
  function canPlay() { return unlocked() || check().ok; }

  // ---- the grown-up code (a salted SHA-256; the code itself is never stored) ----------------------
  function rotr(x, n) { return (x >>> n) | (x << (32 - n)); }
  var K = [0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2];
  function sha256(text) {
    var s = unescape(encodeURIComponent(text)), bytes = [], i, t;
    for (i = 0; i < s.length; i++) bytes.push(s.charCodeAt(i) & 255);
    var bits = bytes.length * 8;
    bytes.push(0x80);
    while (bytes.length % 64 !== 56) bytes.push(0);
    var hi = Math.floor(bits / 4294967296), lo = bits >>> 0;
    bytes.push((hi >>> 24) & 255, (hi >>> 16) & 255, (hi >>> 8) & 255, hi & 255, (lo >>> 24) & 255, (lo >>> 16) & 255, (lo >>> 8) & 255, lo & 255);
    var H = [0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19];
    for (var off = 0; off < bytes.length; off += 64) {
      var w = [];
      for (t = 0; t < 16; t++) w[t] = (bytes[off + 4 * t] << 24) | (bytes[off + 4 * t + 1] << 16) | (bytes[off + 4 * t + 2] << 8) | bytes[off + 4 * t + 3];
      for (t = 16; t < 64; t++) {
        var x = w[t - 15], y = w[t - 2];
        var s0 = rotr(x, 7) ^ rotr(x, 18) ^ (x >>> 3), s1 = rotr(y, 17) ^ rotr(y, 19) ^ (y >>> 10);
        w[t] = (w[t - 16] + s0 + w[t - 7] + s1) | 0;
      }
      var a = H[0], b = H[1], c = H[2], d = H[3], e = H[4], f = H[5], g = H[6], h = H[7];
      for (t = 0; t < 64; t++) {
        var S1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25), ch = (e & f) ^ (~e & g);
        var t1 = (h + S1 + ch + K[t] + w[t]) | 0;
        var S0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22), maj = (a & b) ^ (a & c) ^ (b & c);
        var t2 = (S0 + maj) | 0;
        h = g; g = f; f = e; e = (d + t1) | 0; d = c; c = b; b = a; a = (t1 + t2) | 0;
      }
      H[0] = (H[0] + a) | 0; H[1] = (H[1] + b) | 0; H[2] = (H[2] + c) | 0; H[3] = (H[3] + d) | 0;
      H[4] = (H[4] + e) | 0; H[5] = (H[5] + f) | 0; H[6] = (H[6] + g) | 0; H[7] = (H[7] + h) | 0;
    }
    return H.map(function (v) { return ('00000000' + (v >>> 0).toString(16)).slice(-8); }).join('');
  }
  // The adult password. With a parent (role "parent" in the family roster) chosen as the reader: no limit for today.
  // Otherwise (a kid is playing): 15 more minutes for today, once (a second time adds nothing). Returns the message to show.
  function unlock(code) {
    if (!F.SCREEN.codeHash) return 'No grown-up code is set yet. Run python3 tools/screen_code.py once to set one.';
    if (sha256(F.SCREEN.salt + code) !== F.SCREEN.codeHash) return 'That code is not right.';
    var who = window.Reader && Reader.member ? Reader.member(Reader.current()) : null;
    if (who && who.role === 'parent') {
      try { localStorage.setItem(GROWN, today()); } catch (e) { /* storage blocked: the code lasts this page only */ }
      return 'No limit for ' + who() + ' on this device today.';
    }
    if (!F.screenGrant(fresh(), kind())) return 'The 15 extra minutes were already added today.';
    save(); render();
    return '15 more minutes added for today.';
  }
  function lock() { try { localStorage.removeItem(GROWN); } catch (e) { /* ignore */ } }

  // The grown-up panel in the settings drawer (both game pages have it).
  function renderPanel(msg) {
    if (!$('stLocked')) return;
    var on = unlocked();
    $('stLocked').hidden = on; $('stOpen').hidden = !on;
    $('stStatus').textContent = msg || (on ? 'No limit for this player on this device today. Lock it again when testing is done.'
      : 'The limit is on. The rules: weekdays 20 minutes a day, in up to 2 plays of 10 minutes, with a 15 minute rest between them. Weekends: 3 sessions a day of 15 minutes each, with a 15 minute rest between them. The adult password gives no limit when a parent is playing, or 15 more minutes once a day for a kid.');
  }
  function bindPanel() {
    var b = $('stUnlock'); if (!b) return;
    b.addEventListener('click', function () { var code = $('stCode').value; $('stCode').value = ''; renderPanel(unlock(code)); render(); });
    $('stLock').addEventListener('click', function () { lock(); renderPanel(); render(); });
  }

  // Time a grown-up added with the add-time skill: today's rows for "everyone" and for the chosen reader. Each row is
  // applied once on this device, and the rows stack. Needs the family sign-in (the rows live in the Family database).
  function pullGrants() {
    if (!window.Family || !Family.signedIn() || !window.Reader) return Promise.resolve();
    var st = fresh(), rid = Reader.current(), midnight = new Date(); midnight.setHours(0, 0, 0, 0);
    var who = ['everyone'].concat(rid ? [rid] : []).join(',');
    var path = '/rest/v1/fgw_time_grants?select=id,minutes,kind&reader=in.(' + who + ')&granted_at=gte.' +
      encodeURIComponent(midnight.toISOString()) + '&order=granted_at.asc';
    return Family.db('GET', path).then(function (rows) {
      var changed = false, ended = false, wasPlaying = false;
      st.applied = st.applied || [];
      (rows || []).forEach(function (r) {
        if (st.applied.indexOf(r.id) >= 0) return;
        st.applied.push(r.id); changed = true;
        if (r.kind === 'end') { if (!st.ended) { ended = true; wasPlaying = st.left > 0; } F.screenEnd(st); }
        else F.screenApplyGrant(st, r.minutes * 60, kind());
      });
      if (changed) { save(); render(); }
      if (ended) showEnd(wasPlaying);
    }).catch(function () { /* no network or not signed in: the rows are read again on the next check */ });
  }

  // "End today" came from a grown-up. A play running gets a 2 minute countdown (the chip and the note); a device not playing
  // gets the sorry card at once. When the countdown runs out, the time-up card says the same.
  function showEnd(playing) {
    if (playing) { note.querySelector('p').textContent = 'The game ends in 2 minutes. It is done for today.'; note.hidden = false; return; }
    out.querySelector('h2').textContent = 'Play is done for today'; out.querySelector('p').textContent = 'Sorry, the game is done for today. ' + who() + ' can play again tomorrow.';
    note.hidden = true; out.hidden = false;
  }

  function init() {
    if (!document.body || chip) return;
    state = load(); build(); bindPanel(); renderPanel(); render();
    setInterval(render, 1000);
    setInterval(pullGrants, 60000);
    document.addEventListener('fgw-session', pullGrants);
    pullGrants();
    document.addEventListener('DOMContentLoaded', render);   // after reader.js has drawn "who is playing", so the chip lines up at once
    document.addEventListener('visibilitychange', function () { if (document.hidden) save(); });
    window.addEventListener('pagehide', function () { save(); });
  }
  init();

  window.ScreenTime = {
    who: who, tick: tick, gate: gate, canPlay: canPlay, free: unlocked, render: render, pullGrants: pullGrants,
    // the text and the words, for tests and the story card
    pace: function () {
      if (unlocked()) return null;
      try { var set = JSON.parse(localStorage.getItem('fgw.settings') || '{}'); if (set.timePace) return +set.timePace; } catch (e) { /* use the rule's pace */ }
      return F.SCREEN.pace;
    },
    label: label, message: function () { return message(check()); }, check: check,
    unlock: unlock, sha256: sha256, state: function () { return state; },
  };
})();
