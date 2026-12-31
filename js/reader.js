// Readers: who is playing on this device. The family roster comes from the Family database (table family_members) and is
// copied into fgw_readers on each load (the copy is keyed by source_id; family_members is never written).
// The chip in the top right shows the reader; a tap opens the list to switch. Signed out, the chip opens the Family sign-in.
// Progress is kept per reader on this device (fgw.bundle.<id>) and, when signed in, in fgw_reader_progress: two rows per
// reader, book 'game' and book 'lore'. Each section has "at", the time of its last change on a device. Newer wins, the
// whole section; nothing is merged. Storage: fgw.reader (the chosen member's id), fgw.sync (the two "at" times on this
// device), fgw.roster (a copy of the roster for offline use). Settings, notes, draft mode and speed stay on the device.
(function () {
  'use strict';
  var READER_KEY = 'fgw.reader', SYNC_KEY = 'fgw.sync', ROSTER_KEY = 'fgw.roster', BUNDLE = 'fgw.bundle.';
  var T_MEMBERS = '/rest/v1/family_members', T_READERS = '/rest/v1/fgw_readers', T_PROGRESS = '/rest/v1/fgw_reader_progress';
  var BOOKS = ['game', 'lore'], DEBOUNCE = 2000;
  // the progress keys by section (the campaign 4 saved games, fgw.c4save.<n>, are found on the device)
  var KEYS = {
    game: ['fgw.progress', 'fgw.c4', 'fgw.c4auto'],
    lore: ['fgw.lore.read', 'fgw.lore.open', 'fgw.lore.cyoa', 'fgw.lore.endings', 'fgw.lore.hero'],
  };
  var SAVE_PREFIX = 'fgw.c4save.';
  var roster = null, rowIds = {}, rosterReady = false, frozen = false, timer = null, lastSigned = null, ready = false;
  var chain = Promise.resolve(), chip = null, menu = null;

  function $(id) { return document.getElementById(id); }
  function get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function put0(k, v) { try { localStorage.setItem(k, v); return true; } catch (e) { return false; } }
  function del(k) { try { localStorage.removeItem(k); } catch (e) { /* storage blocked */ } }
  function warn(msg, e) { if (window.GW && GW.err) GW.err(msg, e); else if (window.console) console.warn(msg, e && e.message); }
  function signedIn() { return !!(window.Family && Family.signedIn()); }
  function current() { return get(READER_KEY) || ''; }
  function cachedRoster() { try { return JSON.parse(get(ROSTER_KEY) || 'null') || []; } catch (e) { return []; } }
  function memberOf(id) {
    var list = roster || cachedRoster();
    for (var i = 0; i < list.length; i++) if (list[i].id === id) return list[i];
    return null;
  }

  // ---- the progress keys on this device --------------------------------------------------------
  function keysOf(book) {
    var out = KEYS[book].slice();
    if (book === 'game') {
      try { for (var i = 0; i < localStorage.length; i++) { var k = localStorage.key(i); if (k && k.indexOf(SAVE_PREFIX) === 0) out.push(k); } } catch (e) { /* ignore */ }
    }
    return out;
  }
  function snap(book) {
    var o = {};
    keysOf(book).forEach(function (k) { var v = get(k); if (v !== null) o[k] = v; });
    return o;
  }
  // make the device's keys for this section exactly the given ones (a key not given is removed)
  function apply(book, o) {
    keysOf(book).forEach(function (k) { if (!Object.prototype.hasOwnProperty.call(o, k)) del(k); });
    Object.keys(o).forEach(function (k) { if (typeof o[k] === 'string') put0(k, o[k]); });
  }
  function readSync() {
    try { var v = JSON.parse(get(SYNC_KEY) || 'null') || {}; return { game: +v.game || 0, lore: +v.lore || 0 }; } catch (e) { return { game: 0, lore: 0 }; }
  }
  function writeSync(s) { put0(SYNC_KEY, JSON.stringify({ game: s.game, lore: s.lore })); }

  // Called by the pages' writers. Only a real change counts: the same text written again is not a new save.
  function put(book, key, value) {
    if (frozen || get(key) === value) return false;
    if (!put0(key, value)) return false;
    touch(book);
    return true;
  }
  function touch(book) {
    var s = readSync();
    s[book] = Math.max(Date.now(), s[book] + 1);
    writeSync(s);
    schedule();
  }
  function schedule() {
    if (!signedIn() || !current()) return;
    clearTimeout(timer);
    timer = setTimeout(function () { timer = null; syncAll().catch(function (e) { warn('Progress not synced', e); }); }, DEBOUNCE);
  }

  // ---- bundles: one per reader on this device ----------------------------------------------------
  function readBundle(id) { try { return JSON.parse(get(BUNDLE + id) || 'null'); } catch (e) { return null; } }
  function saveBundle(id) {
    var s = readSync(), b = {};
    BOOKS.forEach(function (book) { b[book] = { at: s[book], keys: snap(book) }; });
    put0(BUNDLE + id, JSON.stringify(b));
  }
  function loadBundle(id) {
    var b = readBundle(id) || {}, s = { game: 0, lore: 0 };
    BOOKS.forEach(function (book) {
      var sec = b[book] || {};
      apply(book, sec.keys || {});                     // no bundle yet: the reader starts with no progress
      s[book] = +sec.at || 0;
    });
    writeSync(s);
  }
  // Choose a reader: keep the device's progress for the reader who was playing, load the new reader's. Returns true when
  // the page should reload.
  function choose(id) {
    var prev = current();
    if (prev === id) return false;
    frozen = true;                                     // no save from this page after this point: the reload follows
    if (prev) saveBundle(prev);
    else if (!readBundle(id)) {
      // the progress on this device before anyone was chosen belongs to the first reader chosen
      var s = readSync(), now = Date.now();
      BOOKS.forEach(function (book) { if (!s[book] && Object.keys(snap(book)).length) s[book] = now; });
      writeSync(s);
      saveBundle(id);
    }
    loadBundle(id);
    if (!put0(READER_KEY, id)) { frozen = false; warn('Could not remember the reader on this device'); return false; }
    clearTimeout(timer);
    return true;
  }
  function switchTo(id) { if (choose(id)) location.reload(); }

  // ---- the roster in the family database -------------------------------------------------------
  async function ensureRoster() {
    if (rosterReady) return;
    var mem = (await window.Family.db('GET', T_MEMBERS + '?select=id,name,avatar,color,role,display_order&order=display_order.asc')) || [];
    roster = mem.map(function (m) { return { id: m.id, name: m.name, avatar: m.avatar, color: m.color || '', role: m.role || '', display_order: m.display_order || 0 }; });
    put0(ROSTER_KEY, JSON.stringify(roster));
    if (roster.length) {
      // copy the rows into fgw_readers (a copy: family_members is only read)
      var rows = (await window.Family.db('POST', T_READERS + '?on_conflict=source_id', roster.map(function (m) {
        return { source_id: m.id, name: m.name, avatar: m.avatar, role: m.role, display_order: m.display_order };
      }), 'resolution=merge-duplicates,return=representation')) || [];
      rows.forEach(function (r) { rowIds[r.source_id] = r.id; });
    }
    rosterReady = true;
  }
  async function readerRow(id) {
    await ensureRoster();
    if (!rowIds[id]) throw new Error('This reader is not on the family roster.');
    return rowIds[id];
  }

  // ---- sync: newer wins, whole section ---------------------------------------------------------
  function pushBook(rowId, book) {
    var state = { at: readSync()[book], keys: snap(book) };
    return window.Family.db('POST', T_PROGRESS + '?on_conflict=reader_id,book', [{
      reader_id: rowId, book: book, page: 0, state: state, updated_at: new Date().toISOString(),
    }], 'resolution=merge-duplicates');
  }
  async function runSync() {
    var id = current();
    if (!signedIn() || !id) return { state: 'off' };
    var rowId = await readerRow(id);
    var rows = (await window.Family.db('GET', T_PROGRESS + '?reader_id=eq.' + encodeURIComponent(rowId) + '&select=book,state')) || [];
    var remote = {};
    rows.forEach(function (r) { remote[r.book] = r; });
    var s = readSync(), pulled = [], pushed = 0;
    for (var i = 0; i < BOOKS.length; i++) {
      var book = BOOKS[i], r = remote[book], rat = r && r.state ? (+r.state.at || 0) : 0;
      if (r && rat > s[book]) pulled.push(book);
      else if (!r || s[book] > rat) { await pushBook(rowId, book); pushed++; }
    }
    if (pulled.length) {
      frozen = true;
      pulled.forEach(function (book) {
        var st = remote[book].state;
        apply(book, st.keys || {});
        s[book] = +st.at || 0;
      });
      writeSync(s);
      var kept = pulled.every(function (book) { return readSync()[book] === s[book]; });
      if (!kept) { frozen = false; return { state: 'blocked' }; }   // storage refused: do not reload into the same state
      return { state: 'pulled' };
    }
    return { state: pushed ? 'pushed' : 'same' };
  }
  function syncAll() {
    var p = chain.then(runSync, runSync);
    chain = p.catch(function () { /* keep the queue going */ });
    return p.then(function (r) {
      if (r.state === 'pulled') location.reload();
      return r;
    });
  }
  // The Sync button in Settings: returns the words to show.
  function syncNow() {
    if (!signedIn()) return Promise.resolve('Progress: sign in to sync it.');
    if (!current()) return Promise.resolve('Progress: choose who is playing (top right) to sync it.');
    var name = (memberOf(current()) || {}).name || 'this reader';
    return syncAll().then(function (r) {
      if (r.state === 'pulled') return 'Progress: newer progress from the family database is now on this device. Reloading…';
      if (r.state === 'blocked') return '⚠️ Progress: this device would not keep the newer progress. Check storage and try again.';
      return r.state === 'pushed' ? '✅ Progress for ' + name + ' is in the family database.' : '✅ Progress for ' + name + ' is up to date.';
    });
  }

  // ---- the chip and its list -------------------------------------------------------------------
  function openFamily() {
    var lore = $('loreSettings');
    if (lore) { if (lore.hidden && $('loreSetBtn')) $('loreSetBtn').click(); }
    else if ($('drawer') && $('drawer').hidden && $('gear')) $('gear').click();
    var form = $('familyForm');
    if (!form) return;
    var det = form.closest('details'); if (det) det.open = true;
    var panel = form.closest('.panel');
    if (panel && panel.getAttribute('data-collapsed') === 'true') panel.querySelector('.pHead').click();
    form.scrollIntoView({ block: 'center' });
    if ($('familyEmail')) $('familyEmail').focus();
  }
  function paint(btn, m) {
    var av = document.createElement('span'); av.className = 'rcAv'; av.textContent = m.avatar || '👤';
    var nm = document.createElement('span'); nm.className = 'rcName'; nm.textContent = m.name;
    if (m.color) nm.style.color = m.color;
    btn.appendChild(av); btn.appendChild(nm);
    return btn;
  }
  function render() {
    if (!chip) return;
    var av = chip.firstChild, nm = chip.lastChild, id = current();
    nm.style.color = '';
    if (!signedIn()) { av.textContent = '☁️'; nm.textContent = 'Sign in to sync'; chip.setAttribute('aria-label', 'Sign in to sync progress'); return; }
    if (!id) { av.textContent = '👤'; nm.textContent = "Who's playing?"; chip.setAttribute('aria-label', "Who's playing?"); return; }
    var m = memberOf(id);
    av.textContent = m ? m.avatar : '👤';
    nm.textContent = m ? m.name : 'Playing';
    if (m && m.color) nm.style.color = m.color;
    chip.setAttribute('aria-label', 'Playing: ' + (m ? m.name : 'reader') + '. Tap to switch.');
  }
  function closeMenu() {
    if (menu) menu.hidden = true;
    if (chip) chip.setAttribute('aria-expanded', 'false');
  }
  function openMenu() {
    if (!menu) {
      menu = document.createElement('div');
      menu.id = 'readerMenu'; menu.className = 'readerMenu'; menu.setAttribute('role', 'dialog'); menu.setAttribute('aria-label', 'Who is playing?');
      document.body.appendChild(menu);
    }
    menu.textContent = '';
    var h = document.createElement('h2'); h.textContent = 'Who is playing?'; menu.appendChild(h);
    var list = roster || cachedRoster();
    if (!list.length) {
      var p = document.createElement('p'); p.className = 'rmNote'; p.textContent = 'The family list is not here yet. Check the connection and tap again.'; menu.appendChild(p);
    }
    list.forEach(function (m) {
      var b = document.createElement('button'); b.type = 'button'; b.className = 'rmItem';
      paint(b, m);
      if (m.id === current()) b.setAttribute('aria-current', 'true');
      b.addEventListener('click', function () { closeMenu(); if (m.id !== current()) switchTo(m.id); });
      menu.appendChild(b);
    });
    var close = document.createElement('button'); close.type = 'button'; close.className = 'rmClose'; close.textContent = 'Close';
    close.addEventListener('click', closeMenu);
    menu.appendChild(close);
    menu.hidden = false;
    chip.setAttribute('aria-expanded', 'true');
  }
  function onChip() {
    if (!signedIn()) { openFamily(); return; }
    if (menu && !menu.hidden) { closeMenu(); return; }
    var go = rosterReady ? Promise.resolve() : ensureRoster();
    go.then(function () { render(); openMenu(); }, function (e) { warn('Could not read the family roster', e); openMenu(); });
  }
  function buildChip() {
    chip = document.createElement('button');
    chip.type = 'button'; chip.id = 'readerChip'; chip.className = 'readerChip';
    chip.setAttribute('aria-haspopup', 'dialog'); chip.setAttribute('aria-expanded', 'false');
    chip.appendChild(document.createElement('span')); chip.lastChild.className = 'rcAv';
    chip.appendChild(document.createElement('span')); chip.lastChild.className = 'rcName';
    chip.addEventListener('click', onChip);
    document.body.appendChild(chip);
  }
  function injectStyle() {
    var st = document.createElement('style');
    st.textContent =
      '.readerChip{position:fixed;top:max(8px,env(safe-area-inset-top));right:max(8px,env(safe-area-inset-right));z-index:35;' +
      'min-height:44px;min-width:44px;max-width:55vw;display:flex;align-items:center;gap:6px;padding:0 12px 0 6px;box-sizing:border-box;' +
      'border:2px solid #2b1a12;border-radius:22px;background:#2b1a12;color:#fff6e0;font:800 16px "Trebuchet MS",sans-serif;' +
      'box-shadow:0 3px 0 rgba(0,0,0,.35);cursor:pointer;touch-action:manipulation}' +
      '.readerChip .rcAv{font-size:22px;line-height:1}' +
      '.readerChip .rcName{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}' +
      '.readerMenu{position:fixed;top:60px;right:8px;z-index:36;width:min(300px,calc(100vw - 16px));max-height:70vh;overflow-y:auto;' +
      'box-sizing:border-box;padding:10px;border:2px solid #2b1a12;border-radius:16px;background:#fff6e0;color:#2b1a12;' +
      'box-shadow:0 6px 0 rgba(0,0,0,.25);font-family:"Trebuchet MS",sans-serif}' +
      '.readerMenu h2{margin:0 0 6px;font:900 20px Georgia,serif}' +
      '.readerMenu .rmItem{display:flex;align-items:center;gap:10px;width:100%;min-height:48px;margin:6px 0;padding:0 12px;box-sizing:border-box;' +
      'border:2px solid #2b1a12;border-radius:12px;background:#2b1a12;font:800 18px "Trebuchet MS",sans-serif;text-align:left;cursor:pointer}' +
      '.readerMenu .rmItem .rcAv{font-size:24px;line-height:1}' +
      '.readerMenu .rmItem[aria-current="true"]{box-shadow:inset 0 0 0 3px #fff6e0}' +
      '.readerMenu .rmClose{width:100%;min-height:44px;margin-top:6px;border:2px solid #2b1a12;border-radius:12px;background:#fff;color:#2b1a12;font:800 16px "Trebuchet MS",sans-serif;cursor:pointer}' +
      '.readerMenu .rmNote{margin:4px 0;font-size:15px}' +
      '@media (max-width:700px){.screenHead{padding-top:52px}}' +   // on a phone the chip has its own row above the title
      // in play the chip and its list are hidden, so they never sit over or block the merge button (the level is already played as the reader chosen on the home screen)
      'body[data-screen="play"] .readerChip,body[data-screen="play"] .readerMenu,body[data-screen="screenPlay"] .readerChip,body[data-screen="screenPlay"] .readerMenu{display:none !important}' +
      '@media print{.readerChip,.readerMenu{display:none !important}}';
    document.head.appendChild(st);
  }

  // Family sign-in changes (family.js fires fgw-session on each change of the form). Signed in: copy the roster and sync.
  document.addEventListener('fgw-session', function () {
    if (!ready) return;
    var now = signedIn();
    if (now === lastSigned) { render(); return; }
    lastSigned = now;
    closeMenu();
    if (!now) { render(); return; }
    ensureRoster().then(function () { render(); if (current()) return syncAll(); })
      .catch(function (e) { warn('Progress not synced', e); render(); });
  });

  document.addEventListener('DOMContentLoaded', function () {
    try { injectStyle(); buildChip(); render(); } catch (e) { warn('Reader chip not shown', e); return; }
    ready = true;
    lastSigned = signedIn();
    if (!lastSigned) return;                           // signed out: no requests at all
    ensureRoster().then(function () { render(); if (current()) return syncAll(); }, function (e) { warn('Could not read the family roster', e); })
      .catch(function (e) { warn('Progress not synced', e); render(); });
  });

  window.Reader = {
    put: put, touch: touch, syncNow: syncNow, current: current, member: memberOf,
  };
})();
