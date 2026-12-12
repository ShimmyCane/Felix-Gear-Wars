// Notes for improvement (from 02 Refs/Skills/feedback_notes.md).
// Saved on this device first. When signed in to the family database they are also sent there (see family.js).
// Each note carries the mode it is about, the time, and the app version.
(function () {
  'use strict';
  var KEY = 'fgw.notes';
  var where = { page: 'index.html', item: '', label: '' };
  var notes = [];
  try { notes = JSON.parse(localStorage.getItem(KEY) || '[]'); } catch (e) { notes = []; }
  function save() { try { localStorage.setItem(KEY, JSON.stringify(notes)); } catch (e) { /* storage full or blocked */ } }
  // Other parts of a page (the Books page's draft notes) write to the same key: read it again before each change.
  function load() { try { var v = JSON.parse(localStorage.getItem(KEY) || 'null'); if (Array.isArray(v)) notes = v; } catch (e) { /* keep what we have */ } }
  function $(id) { return document.getElementById(id); }
  function setContext(ctx) { where = Object.assign({}, where, ctx); }
  // A full date that reads the same everywhere: 4 Dec 2026, 14:02 GMT+10 (not 12/4/2026, which reads as April in some places).
  function fullDate(d) { return new Date(d).toLocaleString('en-GB', { day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit', timeZoneName: 'short' }); }

  function render() {
    load();
    var filter = $('noteFilter').value, list = $('noteList');
    list.textContent = '';
    notes.filter(function (n) { return filter === 'all' || n.status === 'open'; })
      .sort(function (a, b) { return a.at < b.at ? 1 : -1; })
      .forEach(function (n) {
        var li = document.createElement('li');
        li.className = n.status === 'done' ? 'done' : '';
        li.style.position = 'relative'; li.style.paddingRight = '28px';
        var dot = document.createElement('span');
        dot.className = 'syncDot';
        dot.title = n.synced ? 'In the family database' : 'Not yet in the family database';
        dot.setAttribute('aria-label', dot.title);
        dot.style.cssText = 'position:absolute;top:8px;right:8px;width:12px;height:12px;border-radius:50%;border:1px solid rgba(0,0,0,.35);background:' + (n.synced ? '#2e9e4f' : '#e8871e');
        li.appendChild(dot);
        var btn = document.createElement('button');
        btn.type = 'button'; btn.className = 'doneBtn';
        btn.textContent = n.status === 'done' ? 'Reopen' : 'Done';
        btn.addEventListener('click', function () { setStatus(n.id, n.status === 'done' ? 'open' : 'done'); });
        var text = document.createElement('div');
        text.textContent = (n.status === 'done' ? '✅ ' : '📝 ') + (n.where && n.where.label ? n.where.label + ' · ' : '') +
          fullDate(n.at) + '\n' + n.text;
        li.appendChild(btn); li.appendChild(text);
        list.appendChild(li);
      });
  }
  // green when the note is in the family database, orange when it is not yet
  function markSynced(ids) {
    load();
    var changed = false;
    notes.forEach(function (n) { if (ids.indexOf(n.id) >= 0 && !n.synced) { n.synced = true; changed = true; } });
    if (changed) { save(); render(); }
  }
  function setStatus(id, status) {
    load();
    notes.forEach(function (n) { if (n.id === id) n.status = status; });
    save(); render();
    if (window.Family && Family.signedIn()) Family.setStatus(id, status).catch(function (e) { GW.err('Could not update the note in the family database', e); });
  }
  function addNote() {
    var box = $('noteText'), text = box.value.trim();
    if (!text) return;
    var note = { id: 'n-' + Date.now() + '-' + Math.random().toString(36).slice(2, 7),
      at: new Date().toISOString(), status: 'open', synced: false, text: text, where: where, version: (window.GW && GW.version) || '' };
    load();
    notes.push(note);
    box.value = ''; save(); render();
    if (window.Family && Family.signedIn()) {
      Family.pushNotes([note]).catch(function (e) { GW.err('Note not sent to the family database', e); });
    }
  }
  // Rows from the family table: update the status of notes we have, and add notes we do not (saved on another device).
  function merge(rows) {
    var byId = {}, changed = false;
    notes.forEach(function (n) { byId[n.id] = n; });
    rows.forEach(function (r) {
      var n = byId[r.id];
      if (n) {
        if (r.status && n.status !== r.status) { n.status = r.status; changed = true; }
        if (!n.synced) { n.synced = true; changed = true; }          // it is in the table, so it is synced
        if (r.status === 'done' && r.text && n.text !== r.text && /^Done- /.test(r.text)) { n.text = r.text; changed = true; }
      } else {
        notes.push({ id: r.id, at: new Date(r.noted_at).toISOString(), status: r.status || 'open', synced: true, text: r.text,
          where: { page: r.page || '', item: r.item || '', label: r.label || '' }, version: r.version || '' });
        changed = true;
      }
    });
    if (changed) { save(); render(); }
  }
  document.addEventListener('DOMContentLoaded', function () {
    $('noteSave').addEventListener('click', addNote);
    $('noteFilter').addEventListener('change', function () {
      render();
      if (window.Family && Family.signedIn()) Family.pullNotes().catch(function (e) { GW.err('Could not read the family notes', e); });
    });
    $('noteCopy').addEventListener('click', function () {
      var out = JSON.stringify(notes, null, 2);
      if (navigator.clipboard) navigator.clipboard.writeText(out).catch(function () { window.prompt('Copy the notes:', out); });
      else window.prompt('Copy the notes:', out);
    });
    render();
  });
  window.AppNotes = { fullDate: fullDate, setContext: setContext, add: addNote, merge: merge, markSynced: markSynced, all: function () { load(); return notes.slice(); } };
})();
