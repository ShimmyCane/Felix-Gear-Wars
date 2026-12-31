// Editing mode for the Books page (lore.html): change the words of a chapter, saved as the current draft.
// A draft is never published from here, and never shown to other readers: the page keeps showing the published text.
// Each draft is kept on this device (localStorage) at once, and sent to the family database (see supabase/003_fgw_drafts.sql)
// when signed in: one file per session, where the session is the reader's IP address and the calendar day.
// Words only: no spelling or grammar checks. The chapter's intent (from beats.md) shows in italics above the text.
(function () {
  'use strict';
  var ON_KEY = 'fgw.lore.editing', DRAFTS_KEY = 'fgw.editor.drafts', RPC = '/rest/v1/rpc/fgw_save_draft';
  var LOCAL_MS = 300, REMOTE_MS = 2500, RETRY_MS = 30000, HILITE = '#ffe26a';
  var editOn = false, drafts = {}, current = null, dirty = false, localTimer = 0, remoteTimer = 0, sending = false, onToggle = null, onOpen = null;
  var card = null, box = null, intentBox = null, statusBox = null;

  function $(id) { return document.getElementById(id); }
  function esc(s) { return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  // the calendar day on this device (YYYY-MM-DD): the session is the IP address plus this day
  function today() { var d = new Date(); return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }
  function clock(iso) { return new Date(iso).toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' }); }
  function signedIn() { return !!(window.Family && Family.signedIn()); }
  function setStatus(t) { if (statusBox) statusBox.textContent = t; }

  // ---- the drafts on this device: { "<book>-<chapter>": { paras: [html], at, base, day, label, sent } } ----
  function readAll() { try { var v = JSON.parse(localStorage.getItem(DRAFTS_KEY) || 'null'); return v && typeof v === 'object' && !Array.isArray(v) ? v : {}; } catch (e) { return {}; } }
  function writeAll(all) { try { localStorage.setItem(DRAFTS_KEY, JSON.stringify(all)); } catch (e) { /* storage full or blocked: the family copy still goes */ } drafts = all; }

  // ---- HTML of a paragraph: only <em> (italic), <strong> (bold), <mark> (highlight) and <br> are kept ----
  function fromPlain(t) { return esc(t).replace(/\*([^*]+)\*/g, '<em>$1</em>'); }
  function isHilite(el) {
    var st = (el.getAttribute && el.getAttribute('style')) || '';
    return /background(-color)?\s*:/i.test(st) && !/background(-color)?\s*:\s*(transparent|none|initial|inherit)/i.test(st);
  }
  function ser(node) {
    if (node.nodeType === 3) return esc(node.nodeValue);
    if (node.nodeType !== 1) return '';
    var tag = node.tagName.toLowerCase();
    if (tag === 'br') return '<br>';
    var inner = Array.prototype.map.call(node.childNodes, ser).join('');
    if (!inner) return '';
    if (tag === 'b' || tag === 'strong') return '<strong>' + inner + '</strong>';
    if (tag === 'i' || tag === 'em') return '<em>' + inner + '</em>';
    if (tag === 'mark' || isHilite(node)) return '<mark>' + inner + '</mark>';
    return inner;                                     // anything else (span, font, div) is just its text
  }
  function clean(html) {
    var t = document.createElement('template');       // inert: nothing in it loads or runs
    t.innerHTML = html;
    return Array.prototype.map.call(t.content.childNodes, ser).join('');
  }
  // the paragraphs now in the card, as stored
  function readCard() {
    var out = [];
    Array.prototype.forEach.call(card.childNodes, function (node) {
      if (!(node.textContent || '').replace(/\s+/g, '')) return;   // an empty line is not a paragraph
      var html = node.nodeType === 1 && /^(P|DIV)$/.test(node.tagName)
        ? Array.prototype.map.call(node.childNodes, ser).join('') : ser(node);
      out.push(html);
    });
    return out;
  }
  function render(paras) {
    card.textContent = '';
    paras.forEach(function (h) { var p = document.createElement('p'); p.innerHTML = clean(h); card.appendChild(p); });
  }
  function sameParas(a, b) { return JSON.stringify(a || []) === JSON.stringify(b || []); }

  // ---- the chapter intent, in italics above the text ----
  function renderIntent(lines) {
    intentBox.textContent = '';
    if (!lines || !lines.length) { intentBox.textContent = 'No intent written for this chapter yet.'; return; }
    lines.forEach(function (l, i) {
      if (i) intentBox.appendChild(document.createElement('br'));
      intentBox.appendChild(document.createTextNode(l));
    });
  }

  // ---- saving: on this device at once (a short pause), then the family database for this session ----
  function savedText(entry) {
    var s = 'Saved on this device at ' + clock(entry.at) + '.';
    if (entry.sent) s += ' In the family drafts.';
    else if (!signedIn()) s += ' Sign in (Settings: Family sign-in) to keep it in the family drafts too.';
    else s += ' Waiting to reach the family drafts.';
    if (current && entry.base && current.version && entry.base !== current.version) {
      s += ' The published text has changed since this draft (version ' + entry.base + ' to ' + current.version + ').';
    }
    return s;
  }
  function saveLocal() {
    localTimer = 0;
    if (!current) return;
    var paras = readCard(), all = readAll(), prev = all[current.key];
    dirty = false;
    if (prev && sameParas(prev.paras, paras)) return;
    var entry = { paras: paras, at: new Date().toISOString(), base: current.version || 0, day: today(), label: current.label, sent: false };
    all[current.key] = entry;
    writeAll(all);
    setStatus(savedText(entry));
    scheduleRemote(REMOTE_MS);
  }
  function scheduleRemote(ms) { clearTimeout(remoteTimer); remoteTimer = setTimeout(pushPending, ms); }
  // send every draft not yet in the family database, one session file per calendar day, then bring in newer copies
  async function pushPending() {
    remoteTimer = 0;
    if (sending) return;
    var all = readAll(), byDay = {}, any = false;
    Object.keys(all).forEach(function (key) {
      var e = all[key];
      if (e && e.sent === false) { any = true; (byDay[e.day || today()] = byDay[e.day || today()] || []).push(key); }
    });
    if (!any) return;
    if (!signedIn()) { if (current) setStatus(savedText(all[current.key] || {})); return; }
    sending = true;
    try {
      for (var day in byDay) {
        var doc = {};
        byDay[day].forEach(function (key) {
          var e = all[key];
          doc[key] = { paras: e.paras, at: e.at, base: e.base, day: e.day, label: e.label };
        });
        var merged = await Family.db('POST', RPC, { p_day: day, p_doc: doc });
        var fresh = readAll();
        byDay[day].forEach(function (key) { if (fresh[key] && fresh[key].at === doc[key].at) fresh[key].sent = true; });
        Object.keys(merged || {}).forEach(function (key) {
          var m = merged[key], mine = fresh[key];
          if (!mine || String(m.at || '') > String(mine.at || '')) fresh[key] = Object.assign({}, m, { sent: true });
        });
        writeAll(fresh);
      }
      sending = false;
      if (current && drafts[current.key]) setStatus(savedText(drafts[current.key]));
    } catch (e) {
      sending = false;
      if (window.GW && GW.err) GW.err('Draft not sent to the family database', e);
      if (current) setStatus('Not in the family drafts yet (' + e.message + '). Kept on this device; it will try again.');
      scheduleRemote(RETRY_MS);
    }
  }
  function changed() {
    if (!current) return;
    dirty = true;
    clearTimeout(localTimer);
    localTimer = setTimeout(saveLocal, LOCAL_MS);
    setStatus('Saving\u2026');
  }

  // ---- entering and leaving a chapter ----
  function hide() {
    if (box) box.hidden = true;
    if (card) { card.contentEditable = 'false'; card.classList.remove('editing'); }
  }
  // info: { key: "<book>-<chapter>", label, intent: [lines], published: [raw paragraphs], version }
  // Returns true when the chapter is open for editing.
  function enter(info) {
    current = null; dirty = false;
    if (!editOn) { hide(); return false; }
    drafts = readAll();
    var entry = drafts[info.key];
    var paras = entry && Array.isArray(entry.paras) ? entry.paras : info.published.map(fromPlain);
    current = info;
    box.hidden = false;
    renderIntent(info.intent);
    render(paras);
    card.contentEditable = 'true';
    card.classList.add('editing');
    try { document.execCommand('defaultParagraphSeparator', false, 'p'); } catch (e) { /* the browser keeps its own */ }
    setStatus(entry ? savedText(entry) : 'Not edited yet. Type to start; it saves as you go.');
    return true;
  }
  // flush the chapter on screen (a change is never lost), then stop editing it
  function leave() {
    if (dirty && current) { clearTimeout(localTimer); saveLocal(); }
    current = null;
    hide();
  }

  // ---- the toolbar: bold, italic, highlight, clear, undo, redo ----
  function inCard(node) { return !!node && card.contains(node.nodeType === 1 ? node : node.parentNode); }
  function selectionInCard() {
    var sel = window.getSelection();
    return !!sel && sel.rangeCount > 0 && inCard(sel.anchorNode);
  }
  function unwrap(el) {
    var parent = el.parentNode;
    while (el.firstChild) parent.insertBefore(el.firstChild, el);
    parent.removeChild(el);
  }
  function hiliteAround(node) {
    for (var el = node.nodeType === 1 ? node : node.parentNode; el && el !== card; el = el.parentNode) {
      if (el.tagName === 'MARK' || isHilite(el)) return el;
    }
    return null;
  }
  function toggleHilite() {
    if (!selectionInCard()) return;
    var sel = window.getSelection(), mk = hiliteAround(sel.anchorNode);
    if (mk) { unwrap(mk); return; }
    if (sel.isCollapsed) return;
    document.execCommand('styleWithCSS', false, true);
    if (!document.execCommand('hiliteColor', false, HILITE)) document.execCommand('backColor', false, HILITE);
  }
  function clearFormat() {
    if (!selectionInCard()) return;
    var sel = window.getSelection();
    Array.prototype.slice.call(card.querySelectorAll('mark, span, font')).forEach(function (el) {
      if (isHilite(el) || el.tagName === 'MARK') { if (sel.containsNode(el, true)) unwrap(el); }
    });
    document.execCommand('removeFormat');
  }
  function command(cmd) {
    if (!current) return;
    if (cmd === 'highlight') toggleHilite();
    else if (cmd === 'clear') clearFormat();
    else if (cmd === 'bold' || cmd === 'italic') { if (selectionInCard()) document.execCommand(cmd); }
    else if (cmd === 'undo' || cmd === 'redo') document.execCommand(cmd);
    changed();
  }

  // ---- saved drafts in the family database: pick one to open it here ----
  // Each session file holds chapters as { "<book>-<chapter>": entry }. The newest copy of each chapter is listed.
  async function listSaved() {
    if (!signedIn()) throw new Error('Sign in under Family sign-in to see the saved drafts.');
    var rows = await Family.db('GET', '/rest/v1/fgw_drafts?select=day,updated_at,doc&order=updated_at.desc&limit=100');
    var best = {};
    (rows || []).forEach(function (r) {
      var doc = (r && r.doc) || {};
      Object.keys(doc).forEach(function (key) {
        var e = doc[key];
        if (!e || !Array.isArray(e.paras)) return;
        if (!best[key] || String(e.at || '') > String(best[key].at || '')) best[key] = Object.assign({}, e, { sent: true });
      });
    });
    return best;
  }
  function savedLabel(key, e) {
    var when = new Date(e.at).toLocaleString('en-GB', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });
    return (e.label || ('Chapter ' + key)) + ' \u00b7 saved ' + when;
  }
  function fillSaved() {
    var sel = $('editSavedPick'), msg = $('editSavedStatus');
    if (!sel) return;
    sel.textContent = '';
    listSaved().then(function (best) {
      var keys = Object.keys(best).sort(function (a, b) { return String(best[b].at).localeCompare(String(best[a].at)); });
      if (!keys.length) { msg.textContent = 'No drafts in the family database yet.'; return; }
      keys.forEach(function (key) {
        var o = document.createElement('option'); o.value = key; o.textContent = savedLabel(key, best[key]); sel.appendChild(o);
      });
      msg.textContent = keys.length + ' saved chapter(s). Pick one and press Open.';
    }).catch(function (e) { msg.textContent = e.message; });
  }
  function openSaved() {
    var sel = $('editSavedPick'), msg = $('editSavedStatus'), key = sel ? sel.value : '';
    if (!key) { msg.textContent = 'Pick a draft first (press Refresh).'; return; }
    listSaved().then(function (best) {
      var server = best[key], all = readAll(), mine = all[key];
      if (!server) { msg.textContent = 'That draft is no longer in the database. Press Refresh.'; return; }
      if (!mine || String(server.at) > String(mine.at)) {
        all[key] = server; writeAll(all);
        msg.textContent = 'Opened the family copy.';
      } else {
        msg.textContent = 'This device has a newer copy, so that one is opened.';
      }
      if (onOpen) onOpen(key);
    }).catch(function (e) { msg.textContent = e.message; });
  }

  function init(opts) {
    onToggle = opts && opts.onToggle || null;
    onOpen = opts && opts.onOpen || null;
    card = $('loreCard'); box = $('editBox'); intentBox = $('editIntent'); statusBox = $('editStatus');
    var opt = $('optEdit');
    try { editOn = localStorage.getItem(ON_KEY) === '1'; } catch (e) { editOn = false; }
    drafts = readAll();
    if (opt) {
      opt.checked = editOn;
      opt.addEventListener('change', function () {
        editOn = opt.checked;
        try { localStorage.setItem(ON_KEY, editOn ? '1' : '0'); } catch (e) { /* storage blocked: this visit only */ }
        if (current) leave();
        if (onToggle) onToggle();
      });
    }
    // the toolbar keeps the selection: pressing a button does not clear it
    var bar = $('editBar');
    if (bar) {
      Array.prototype.forEach.call(bar.querySelectorAll('button[data-cmd]'), function (b) {
        b.addEventListener('mousedown', function (ev) { ev.preventDefault(); });
        b.addEventListener('click', function () { command(b.getAttribute('data-cmd')); });
      });
    }
    card.addEventListener('input', changed);
    card.addEventListener('blur', function () { if (dirty) { clearTimeout(localTimer); saveLocal(); } });
    card.addEventListener('keydown', function (ev) {
      if ((ev.ctrlKey || ev.metaKey) && ev.shiftKey && (ev.key === 'h' || ev.key === 'H')) { ev.preventDefault(); command('highlight'); }
    });
    // pasted text comes in plain, so the page does not take on another page's styles
    card.addEventListener('paste', function (ev) {
      ev.preventDefault();
      var t = (ev.clipboardData || window.clipboardData).getData('text/plain');
      document.execCommand('insertText', false, t);
    });
    var det = $('editSaved'), pick = $('editSavedOpen'), again = $('editSavedRefresh');
    if (det) det.addEventListener('toggle', function () { if (det.open) fillSaved(); });
    if (again) again.addEventListener('click', fillSaved);
    if (pick) pick.addEventListener('click', openSaved);
    window.addEventListener('pagehide', function () { if (dirty) saveLocal(); });
    document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'hidden') { if (dirty) saveLocal(); pushPending(); } });
    document.addEventListener('fgw-session', function () { if (signedIn()) pushPending(); });   // signing in sends what is waiting
  }

  window.LoreEdit = {
    init: init,
    on: function () { return editOn; },
    enter: enter,
    leave: leave,
    // for the page's tests and the family sync: this device's drafts, and sending the waiting ones
    drafts: readAll,
    sendWaiting: pushPending,
    saved: listSaved,
  };
})();
