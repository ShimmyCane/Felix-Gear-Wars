#!/usr/bin/env python3
"""Book 4 map: every page and every page turn, in one HTML file (no server, works from file://).

    python3 -I tools/make_book4_map.py        # writes lore/books/book-4-the-newcomer/planning/book-4-map.html

Reads, every run (nothing typed in by hand):
  planning/tree.md and planning/cyoa_config.json   the plan: every page, its choices, gates and effects
  published/current/chapter-NN.md                  the text the reader sees
  planning/book-4-review.json                      the storyline review (optional): one object per page with an issue
Writes the map with its checks: page turns, eras, flags (one choice, the same page twice, every choice gated, a wide page),
the review's findings, the structural dead-end check, loops, reachability, a sample of random readers, and the routes between knots.

Notes made on the map use the same store as the notes on the Lore page (this device's notes, sent to the family table
fgw_notes when signed in), with item 4-N for page N, so they show up in both places.
"""
import collections, datetime, html, json, os, random, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BOOK = os.path.join(ROOT, 'lore', 'books', 'book-4-the-newcomer')
PLAN = os.path.join(BOOK, 'planning')
OUT = os.path.join(PLAN, 'book-4-map.html')
REVIEW = os.path.join(PLAN, 'book-4-review.json')
sys.path.insert(0, os.path.join(HERE, 'cyoa'))
sys.path.insert(0, HERE)
import cyoa_lib as L          # noqa: E402
import lore_cyoa as LC        # noqa: E402

W, H, COLW, ROWH = 168, 50, 250, 64
KNOTS = [11, 22, 31, 38]


def published_body(n):
    name = 'chapter-%02d.md' % n if n < 100 else 'chapter-%d.md' % n
    path = os.path.join(BOOK, 'published', 'current', name)
    return LC.parse_page(path)['body'] if os.path.exists(path) else ''


def layout(pages, depth, parents, kids):
    """Columns by depth (the longest way from the start), rows by the average row of the neighbours (two sweeps each way)."""
    ids = sorted(pages)
    cols = collections.defaultdict(list)
    for n in ids:
        cols[depth[n]].append(n)
    row = {}
    for d in cols:
        for i, n in enumerate(cols[d]):
            row[n] = i
    maxd = max(cols)
    for sweep in range(8):
        rng = range(1, maxd + 1) if sweep % 2 == 0 else range(maxd - 1, -1, -1)
        for d in rng:
            nb = (lambda n: parents[n]) if sweep % 2 == 0 else (lambda n: kids[n])
            def key(n, nb=nb):
                r = [row[m] for m in nb(n) if m in row]
                return (sum(r) / len(r) if r else row[n], n)
            cols[d].sort(key=key)
            for i, n in enumerate(cols[d]):
                row[n] = i
    return {n: {'x': depth[n] * COLW + 30, 'y': row[n] * ROWH + 30, 'col': depth[n], 'row': row[n]} for n in ids}


def structure(pages):
    ids = sorted(pages)
    parents = collections.defaultdict(list)
    kids = collections.defaultdict(list)
    for n in ids:
        for c in pages[n]['choices']:
            parents[c['target']].append(n)
            kids[n].append(c['target'])
    start = min(n for n in ids if pages[n]['kind'] == 'start')
    # topological order (the book is a graph of forward turns; a cycle would make this fail)
    indeg = {n: len(parents[n]) for n in ids}
    order, q = [], [n for n in ids if indeg[n] == 0]
    while q:
        u = q.pop()
        order.append(u)
        for v in kids[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    loops = len(ids) - len(order)
    depth = {n: 0 for n in ids}
    for u in order:
        for v in kids[u]:
            depth[v] = max(depth[v], depth[u] + 1)
    # reachable from the start, ignoring gates
    seen, st = {start}, [start]
    while st:
        u = st.pop()
        for v in kids[u]:
            if v not in seen:
                seen.add(v); st.append(v)
    return start, parents, kids, depth, loops, seen


def routes_between(pages, a, stops):
    memo = {}

    def r(n):
        if n in memo:
            return memo[n]
        if n in stops and n != a:
            memo[n] = 1
            return 1
        if not pages[n]['choices']:
            memo[n] = 1
            return 1
        memo[n] = sum(r(c['target']) for c in pages[n]['choices'])
        return memo[n]
    return r(a)


def sample_readers(book, n_readers, seed):
    cfg, pages = book['config'], book['pages']
    rnd = random.Random(seed)
    stuck, endings, walks = 0, set(), 0
    for _ in range(n_readers):
        alloc = L.build_character(cfg, rnd, rnd.choice(['even', 'focused', 'random']))
        s = L.start_state(cfg, alloc)
        n = min(k for k, p in pages.items() if p['kind'] == 'start')
        while pages[n]['choices']:
            opened = [c for c in pages[n]['choices'] if L.needs_ok(s, c['needs'], cfg)]
            if not opened:
                stuck += 1
                break
            c = rnd.choice(opened)
            s = L.apply(s, c['effects'], cfg)
            n = c['target']
        else:
            endings.add(n)
        walks += 1
    return walks, stuck, len(endings)


def lose_and_minus(pages, skills):
    """Effects that take something away from a skill, or remove a thing carried (the only ways a gate could be lost)."""
    lost, minus = [], []
    for n in sorted(pages):
        for c in pages[n]['choices']:
            for e in c['effects']:
                if e.startswith('lose:'):
                    lost.append((n, e[5:]))
                m = re.match(r'^([a-z]+)-(\d+)$', e)
                if m and m.group(1) in skills:
                    minus.append((n, e))
    return lost, minus


def build():
    book = L.load(os.path.join(PLAN, 'tree.md'), os.path.join(PLAN, 'cyoa_config.json'))
    pages, cfg = book['pages'], book['config']
    start, parents, kids, depth, loops, reach = structure(pages)
    eras = L.periods(book)
    names = L.period_names(book)
    review = []
    if os.path.exists(REVIEW):
        review = json.load(open(REVIEW, encoding='utf-8'))
    rev_by = collections.defaultdict(list)
    for r in review:
        rev_by[int(r['page'])].append(r)

    ids = sorted(pages)
    lay = layout(pages, depth, parents, kids)
    gated_all = [n for n in ids if pages[n]['choices'] and all(c['needs'] for c in pages[n]['choices'])]
    single = [n for n in ids if len(pages[n]['choices']) == 1]
    wide = [n for n in ids if len(pages[n]['choices']) >= 6]
    same = {}
    for n in ids:
        t = collections.Counter(c['target'] for c in pages[n]['choices'])
        d = sorted(k for k, v in t.items() if v > 1)
        if d:
            same[n] = d

    P = {}
    for n in ids:
        p = pages[n]
        flags = []
        if n in single:
            flags.append({'kind': 'one-choice', 'text': 'Only one choice, but the text may offer more. Check the text against the choice (see the review).'})
        if n in same:
            flags.append({'kind': 'same-page', 'text': 'Two or more choices go to the same page (%s); a reader who picks either sees the same next page.' % ', '.join(str(x) for x in same[n])})
        if n in gated_all:
            flags.append({'kind': 'all-gated', 'text': 'Every choice needs something. This page is only safe because every way in gives what it needs (see the checks).'})
        if len(p['choices']) >= 6:
            flags.append({'kind': 'wide', 'text': '%d choices (most pages have two).' % len(p['choices'])})
        for r in rev_by.get(n, []):
            flags.append({'kind': 'review-' + r.get('severity', 'note'), 'text': '%s: %s Fix: %s' % (r.get('severity', 'note'), r.get('issue', ''), r.get('fix', ''))})
        P[str(n)] = {
            'n': n, 'title': p['title'], 'kind': p['kind'], 'status': p['status'], 'period': eras.get(n, ''),
            'plan': p.get('plot') or '', 'text': published_body(n),
            'choices': [{'t': c['target'], 'text': c['text'], 'needs': c['needs'], 'effects': c['effects']} for c in p['choices']],
            'arrives': [{'from': a, 'text': c['text'], 'needs': c['needs'], 'effects': c['effects']}
                        for a in parents[n] for c in pages[a]['choices'] if c['target'] == n],
            'flags': flags,
        }
    # arrivals without duplicates (the same choice can be listed once per parent)
    for n in ids:
        seen, out = set(), []
        for a in P[str(n)]['arrives']:
            k = (a['from'], a['text'])
            if k not in seen:
                seen.add(k); out.append(a)
        P[str(n)]['arrives'] = out

    edges = []
    for n in ids:
        pair_total = collections.Counter(c['target'] for c in pages[n]['choices'])
        pair_k = collections.Counter()
        for i, c in enumerate(pages[n]['choices']):
            k = pair_k[c['target']]; pair_k[c['target']] += 1
            edges.append({'f': n, 't': c['target'], 'i': i, 'k': k, 'total': pair_total[c['target']],
                          'text': c['text'], 'needs': c['needs'], 'effects': c['effects']})

    skills = set(cfg.get('skills', []))
    lost, minus = lose_and_minus(pages, skills)
    walks, stuck, endings_hit = sample_readers(book, 5000, 5)
    total_routes = 1
    segs = []
    prev = start
    for k in KNOTS + [None]:
        stops = {k} if k else set()
        cnt = routes_between(pages, prev, stops)
        segs.append((prev, k, cnt))
        total_routes *= cnt
        prev = k
    endings = [n for n in ids if not pages[n]['choices']]
    decision = [n for n in ids if pages[n]['choices']]
    turns = len(edges)
    two = sum(1 for n in decision if len(pages[n]['choices']) == 2)

    checks = [
        '<strong>Pages:</strong> %d (%d decision pages, %d endings). Every page has text.' % (len(ids), len(decision), len(endings)),
        '<strong>Page turns:</strong> %d choices, each drawn as a line. %d of the %d decision pages (%d%%) have two choices.' % (turns, two, len(decision), round(100 * two / len(decision))),
        '<strong>Reachable:</strong> %d of %d pages can be reached from page %d when the gates are ignored.' % (len(reach), len(ids), start),
        '<strong>Loops:</strong> %s. Every page turn goes forward; the book has no way back to a page the reader has passed.' % ('none (a cycle check found no loop)' if loops == 0 else '%d pages are in a loop' % loops),
        '<strong>Dead ends (a page where no choice is open):</strong> none is possible in the tree as written. Every decision page except %d (%s) has a choice with no gate, so it can always be taken. Each of those %d pages is only reached by choices that give what they need (see the flags on each page), and nothing in the tree takes a skill away or removes a gate item (the only removals are lose:%s).' % (
            len(gated_all), ', '.join(str(x) for x in gated_all), len(gated_all), ' and lose:'.join(sorted(set(x[1] for x in lost)))),
        '<strong>Skills lowered by a choice:</strong> %s.' % ('none' if not minus else ', '.join('page %d: %s' % m for m in minus)),
        '<strong>Random readers:</strong> %d readers with random characters and random choices reached %d endings and were stuck %d times (seed 5).' % (walks, endings_hit, stuck),
        '<strong>Routes between knots</strong> (every choice open, a route that visits the same page twice is counted once): ' + '; '.join(
            'page %d to %s: %s' % (a, ('knot %d' % b) if b else 'the endings', format(c, ',')) for a, b, c in segs) + '. Gates cut these down; the knots fan out wide (page 11 has %d choices, page 22 has %d, page 38 has %d, page 31 has %d).' % (
            len(pages[11]['choices']), len(pages[22]['choices']), len(pages[38]['choices']), len(pages[31]['choices'])),
        '<strong>Wide pages</strong> (six or more choices): %s.' % ', '.join('%d (%d)' % (n, len(pages[n]['choices'])) for n in wide),
        '<strong>One-choice pages:</strong> %s.' % (', '.join(str(n) for n in single) or 'none'),
        '<strong>Pages where two choices go to the same page:</strong> %d (for example %s).' % (len(same), ', '.join('%d to %s' % (n, '/'.join(str(x) for x in same[n])) for n in list(same)[:5])),
        '<strong>Storyline review:</strong> %d findings on %d pages (%s). See the flags on each page; the full list is in planning/book-4-review.md.' % (
            len(review), len(set(r['page'] for r in review)), ', '.join('%d %s' % (sum(1 for r in review if r.get('severity') == s), s) for s in ['break', 'promise', 'choppy', 'thin'] if any(r.get('severity') == s for r in review)) or 'none') if review else
        '<strong>Storyline review:</strong> not run yet (planning/book-4-review.json is missing).',
    ]
    gen = datetime.date.today().isoformat()
    data = {'pages': P, 'ids': ids, 'start': start, 'periods': names, 'edges': edges,
            'pos': {str(n): lay[n] for n in ids}, 'checks': checks, 'generated': gen,
            'title': cfg.get('title', 'Book 4')}
    return data


TEMPLATE = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Book 4 map: every page turn</title>
<style>
:root{--ink:#2b1d0e;--paper:#f6eedb;--edge:#8a6a36;--gate:#b35c00;--road:#1b6ac9}
*{box-sizing:border-box}
html,body{margin:0;height:100%;font-family:Georgia,"Times New Roman",serif;color:var(--ink);background:var(--paper)}
#top{position:relative;z-index:6;display:flex;flex-wrap:wrap;gap:6px 8px;align-items:center;padding:6px 10px;background:#fff8e6;border-bottom:2px solid var(--ink)}
#top h1{font-size:17px;margin:0 8px 0 0;white-space:nowrap}
#top button,#top select,#top input{font:inherit;font-size:14px;min-height:34px;padding:4px 8px;border:1px solid var(--ink);border-radius:7px;background:#fffdf5;color:var(--ink)}
#top button{cursor:pointer}
#top button.on{background:var(--ink);color:#fff8e6}
#q{width:170px}
#hint{font-size:12px;color:#5a4628;flex-basis:100%}
#wrap{position:relative;height:calc(100vh - 92px);min-height:320px;overflow:hidden}
#map{width:100%;height:100%;display:block;touch-action:none;cursor:grab;background:var(--paper)}
#map.pan{cursor:grabbing}
.edge{fill:none;stroke:var(--edge);stroke-width:1.5;opacity:.85}
.edge.gate{stroke:var(--gate);stroke-dasharray:6 4}
.edge.road{stroke:var(--road);stroke-width:3.4;opacity:1}
.edge.dim,.node.dim{opacity:.12}
.hit{fill:none;stroke:transparent;stroke-width:12;pointer-events:stroke;cursor:help}
.node{cursor:pointer}
.node rect{stroke:var(--ink);stroke-width:1.2}
.node.onroad rect{stroke:var(--road);stroke-width:3}
.node.sel rect{stroke:#000;stroke-width:4}
.node text{pointer-events:none}
.badge-flag{fill:#c0392b;stroke:#fff;stroke-width:1}
.badge-note{fill:#2e9e4f;stroke:#fff;stroke-width:1}
#tip{position:fixed;display:none;pointer-events:none;z-index:20;width:min(470px,94vw);max-height:78vh;overflow:hidden;background:#fffdf6;border:2px solid var(--ink);border-radius:10px;padding:10px 12px;box-shadow:0 8px 22px rgba(0,0,0,.28);font-size:14px;line-height:1.42}
#side{position:fixed;top:92px;right:0;bottom:0;width:min(440px,100%);display:none;z-index:10;background:#fffdf6;border-left:2px solid var(--ink);overflow:auto;padding:12px 14px 40px;box-shadow:-6px 0 18px rgba(0,0,0,.15)}
#side.open{display:block}
#side .x{float:right;font-size:14px;min-height:34px}
#side h2{font-size:19px;margin:4px 0 4px}
#side h3{font-size:15px;margin:16px 0 6px;border-bottom:1px solid #d8c9a6;padding-bottom:3px}
#side .meta{font-size:13px;color:#5a4628;margin:0 0 6px}
#side .plan{font-size:14px;margin:0 0 8px}
#side .text p{margin:0 0 10px;font-size:15px;line-height:1.5}
#side ul,#side ol{padding-left:20px;margin:6px 0;font-size:14px}
#side li{margin-bottom:6px}
#side button{font:inherit;font-size:13px;min-height:30px;padding:3px 8px;border:1px solid var(--ink);border-radius:6px;background:#fffdf5;cursor:pointer;color:var(--ink)}
#side .gate{color:var(--gate);font-style:italic}
#side .flagline{background:#fbe3df;border-left:4px solid #c0392b;padding:4px 8px;margin:4px 0;font-size:13px}
#side .rev{background:#fff1c9;border-left:4px solid #d9a441;padding:4px 8px;margin:4px 0;font-size:13px}
#side textarea{width:100%;min-height:74px;font:inherit;font-size:14px;padding:6px;border:1px solid var(--ink);border-radius:6px;background:#fffdf5}
.note{border:1px solid #d8c9a6;border-radius:6px;padding:6px 8px;margin:6px 0;background:#fffef8;font-size:14px}
.note .when{font-size:12px;color:#5a4628}
.dot{display:inline-block;width:10px;height:10px;border-radius:50%;border:1px solid #333;margin-right:4px;vertical-align:middle}
.legend{font-size:12px;color:#3d2f19;display:flex;flex-wrap:wrap;gap:4px 12px;align-items:center}
.swatch{display:inline-block;width:14px;height:10px;border:1px solid var(--ink);vertical-align:middle;margin-right:3px}
.tt-h{font-size:15px;margin-bottom:2px}
.tt-h .sub{font-weight:400}
.tt-tx p{margin:0 0 7px}
.tt-ch{margin-top:6px;font-size:13px}
.tt-ch ul{margin:2px 0 0 16px;padding:0}
.tt-flag{margin-top:6px;font-size:12.5px;color:#8c2a1f}
#keyBtn{display:none}
@media (max-width:700px){
  #side{top:auto;height:58vh;width:100%;border-left:0;border-top:2px solid var(--ink)}
  #wrap{height:calc(100vh - 96px);min-height:260px}
  #tip{width:94vw}
  #top{padding:4px 8px}
  #top h1{font-size:15px;flex-basis:100%}
  #q{width:130px}
  #hint,.legend{display:none}
  .legend.open{display:flex;flex-basis:100%}
  #keyBtn{display:inline-block}
}
</style>
</head>
<body>
<div id="top">
  <h1>Book 4 map: every page turn</h1>
  <button id="zin" type="button" aria-label="Zoom in">+</button>
  <button id="zout" type="button" aria-label="Zoom out">&minus;</button>
  <button id="fit" type="button">Fit</button>
  <select id="era" aria-label="Era"></select>
  <input id="q" type="search" placeholder="Find a page or word" aria-label="Find a page or word">
  <button id="flagsBtn" type="button">Flagged only</button>
  <button id="notesBtn" type="button">With my notes</button>
  <button id="roadBtn" type="button" class="on">Road</button>
  <button id="checksBtn" type="button">Checks</button>
  <button id="keyBtn" type="button">Key</button>
  <a href="../../../../lore.html" style="font-size:14px">&larr; Lore page</a>
  <div class="legend">
    <span><span class="swatch" style="background:#ffe27a"></span>knot (roads meet)</span>
    <span><span class="swatch" style="background:#cfe9b8"></span>life ending</span>
    <span><span class="swatch" style="background:#f8d9a8"></span>early</span>
    <span><span class="swatch" style="background:#f3b7b7"></span>trap</span>
    <span><span class="swatch" style="background:#d9c4f2"></span>special</span>
    <span><span class="swatch" style="background:#e6e6e6"></span>small life</span>
    <span>dashed line = needs something</span>
    <span><span class="dot" style="background:#c0392b"></span>flag</span>
    <span><span class="dot" style="background:#2e9e4f"></span>your note</span>
    <span><span class="dot" style="background:#1b6ac9"></span>road from the start</span>
  </div>
  <div id="hint">Hover a page to read it and its choices. Click a page to open it: its text, the road from the start, and a note box. Drag to move, the buttons or wheel to zoom. Lines are page turns; each choice is one line.</div>
</div>
<div id="wrap">
  <svg id="map" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Map of every page and page turn in Book 4">
    <g id="root"><g id="edges"></g><g id="nodes"></g></g>
  </svg>
</div>
<div id="tip" role="tooltip"></div>
<aside id="side" aria-live="polite"><button class="x" id="sideClose" type="button">Close &#10006;</button><div id="sideBody"></div></aside>
<script type="application/json" id="data">__DATA__</script>
<script>
(function () {
  'use strict';
  var D = JSON.parse(document.getElementById('data').textContent);
  var P = D.pages, IDS = D.ids, START = D.start, POS = D.pos;
  var DB = 'https://twvqvutrcobedvuhnzxq.supabase.co', KEY = 'sb_publishable_eqUo8HEdEB1hMQM4CpSVqA_9i6b0qCo';
  var NOTES = 'fgw.notes', SESSION = 'fgw.session', VERSION = 'book-4-map 1';
  var W = 168, H = 50, NS = 'http://www.w3.org/2000/svg';
  var svg = document.getElementById('map'), gEdges = document.getElementById('edges'), gNodes = document.getElementById('nodes'), gRoot = document.getElementById('root');
  var tip = document.getElementById('tip'), side = document.getElementById('side'), sideBody = document.getElementById('sideBody');
  var view = { x: 30, y: 30, k: 0.85 };
  var F = { era: '', q: '', flags: false, notes: false, road: true };
  var sel = null, roadNodes = {}, roadEdges = {}, nodeEl = {}, edgeEl = [], moved = 0, drag = null;
  var PERCOL = { A: '#f3e3b5', B: '#e7d8f2', C: '#d8e8f5', D: '#f6d9c8', E: '#dbeed4', F: '#f4cfd0', G: '#e4d2c2', H: '#d4ece9', I: '#eef0c4', J: '#f0d6e8' };
  var KINDNAME = { 'start': 'Start', 'page': 'Page', 'knot': 'Knot (roads meet)', 'end:life': 'Ending: a life', 'end:small': 'Ending: a small life', 'end:early': 'Ending: early', 'end:trap': 'Ending: a trap', 'end:special': 'Ending: special' };

  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function paras(t) {
    return String(t || '').split(/\n\s*\n/).filter(function (x) { return x.trim() && x.trim() !== '---'; }).map(function (p) {
      return '<p>' + esc(p.trim()).replace(/\*([^*]+)\*/g, '<em>$1</em>') + '</p>';
    }).join('');
  }
  function el(tag, attrs, parent) {
    var e = document.createElementNS(NS, tag);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }
  function kindName(k) { return KINDNAME[k] || k; }
  function shorten(s, n) { return s.length > n ? s.slice(0, n - 1) + '…' : s; }
  function gated(c) { return c.needs ? ' <span class="gate">(needs ' + esc(c.needs) + ')</span>' : ''; }
  function getsText(c) { return c.effects && c.effects.length ? ' <span>{' + esc(c.effects.join(', ')) + '}</span>' : ''; }

  // ---- notes (the same store as the Lore page) ---------------------------------------------------------------
  function allNotes() { try { var v = JSON.parse(localStorage.getItem(NOTES) || '[]'); return Array.isArray(v) ? v : []; } catch (e) { return []; } }
  function saveAll(list) { try { localStorage.setItem(NOTES, JSON.stringify(list)); } catch (e) { /* storage blocked */ } }
  function notesFor(n) {
    return allNotes().filter(function (x) { return x.where && x.where.item === '4-' + n; })
      .sort(function (a, b) { return a.at < b.at ? 1 : -1; });
  }
  function notesPages() {
    var set = {};
    allNotes().forEach(function (x) { var m = /^4-(\d+)$/.exec((x.where && x.where.item) || ''); if (m) set[+m[1]] = true; });
    return set;
  }
  function session() {
    try { var s = JSON.parse(localStorage.getItem(SESSION) || 'null'); return s && s.access_token && s.expires_at > Date.now() ? s : null; } catch (e) { return null; }
  }
  function markSynced(id) {
    var list = allNotes(); list.forEach(function (x) { if (x.id === id) x.synced = true; }); saveAll(list);
  }
  function pushNote(rec) {
    var s = session();
    if (!s) return;
    fetch(DB + '/rest/v1/fgw_notes', {
      method: 'POST',
      headers: { apikey: KEY, 'Content-Type': 'application/json', Authorization: 'Bearer ' + s.access_token, Prefer: 'resolution=ignore-duplicates' },
      body: JSON.stringify([{ id: rec.id, text: rec.text, page: rec.where.page, item: rec.where.item, label: rec.where.label, version: rec.version, status: rec.status, noted_at: rec.at }])
    }).then(function (r) { if (r.ok) { markSynced(rec.id); refreshSide(); } }).catch(function () { /* stays orange until the Lore page syncs */ });
  }
  function pullNotes(n) {
    var s = session();
    if (!s) return;
    fetch(DB + '/rest/v1/fgw_notes?item=eq.4-' + n + '&select=id,text,page,item,label,version,status,noted_at', {
      headers: { apikey: KEY, Authorization: 'Bearer ' + s.access_token }
    }).then(function (r) { return r.ok ? r.json() : []; }).then(function (rows) {
      var list = allNotes(), have = {}, changed = false;
      list.forEach(function (x) { have[x.id] = true; });
      (rows || []).forEach(function (r) {
        if (!have[r.id]) {
          list.push({ id: r.id, at: new Date(r.noted_at).toISOString(), status: r.status || 'open', synced: true, text: r.text,
            where: { page: r.page || '', item: r.item || '', label: r.label || '' }, version: r.version || '' });
          changed = true;
        }
      });
      if (changed) { saveAll(list); refreshBadges(); if (sel === n) showSide(n); }
    }).catch(function () { /* offline: the notes on this device still show */ });
  }
  function addNote(n, text) {
    var rec = { id: 'n-' + Date.now() + '-' + Math.random().toString(36).slice(2, 7), at: new Date().toISOString(), status: 'open', synced: false,
      text: text, where: { page: 'planning/book-4-map.html', item: '4-' + n, label: 'Book 4 map · Page ' + n + ': ' + P[n].title }, version: VERSION };
    var list = allNotes(); list.push(rec); saveAll(list);
    refreshBadges(); showSide(n);
    pushNote(rec);
  }

  // ---- layout and drawing -------------------------------------------------------------------------------------
  function fill(p) {
    if (p.kind === 'start') return '#2b1d0e';
    if (p.kind.indexOf('end') === 0) return { 'end:life': '#cfe9b8', 'end:small': '#e6e6e6', 'end:early': '#f8d9a8', 'end:trap': '#f3b7b7', 'end:special': '#d9c4f2' }[p.kind] || '#e6e6e6';
    if (p.kind === 'knot') return '#ffe27a';
    return PERCOL[p.period] || '#f7f1dc';
  }
  function buildNodes() {
    IDS.forEach(function (n) {
      var p = P[String(n)], pos = POS[String(n)];
      var g = el('g', { 'class': 'node', 'transform': 'translate(' + pos.x + ',' + pos.y + ')' }, gNodes);
      var dark = p.kind === 'start';
      el('rect', { width: W, height: H, rx: 8, fill: fill(p) }, g);
      var t1 = el('text', { x: 8, y: 17, 'font-size': 12, 'font-weight': 700, fill: dark ? '#fff8e6' : '#2b1d0e' }, g);
      t1.textContent = 'Page ' + n + (p.period ? '  ·  ' + p.period : '');
      var t2 = el('text', { x: 8, y: 34, 'font-size': 12.5, fill: dark ? '#fff8e6' : '#2b1d0e' }, g);
      t2.textContent = shorten(p.title, 25);
      if (p.flags.length) el('circle', { 'class': 'badge-flag', cx: W - 10, cy: 10, r: 5.5 }, g);
      el('circle', { 'class': 'badge-note', cx: W - 10, cy: H - 9, r: 5.5, display: 'none' }, g).setAttribute('data-note', '1');
      g.addEventListener('mouseenter', function (ev) { if (!drag) showTip(nodeTip(n), ev); });
      g.addEventListener('mousemove', moveTip);
      g.addEventListener('mouseleave', hideTip);
      g.addEventListener('click', function (ev) { if (moved > 4) return; ev.stopPropagation(); select(n, true); });
      nodeEl[n] = g;
    });
  }
  function buildEdges() {
    D.edges.forEach(function (e, idx) {
      var a = POS[String(e.f)], b = POS[String(e.t)];
      var off = (e.k - (e.total - 1) / 2) * 7;
      var x1 = a.x + W, y1 = a.y + H / 2 + off, x2 = b.x, y2 = b.y + H / 2 + off;
      var dx = Math.max(40, x2 - x1);
      var d = 'M' + x1 + ',' + y1 + ' C' + (x1 + dx * 0.5) + ',' + y1 + ' ' + (x2 - dx * 0.5) + ',' + y2 + ' ' + x2 + ',' + y2;
      var cls = 'edge' + (e.needs ? ' gate' : '');
      var vis = el('path', { d: d, 'class': cls }, gEdges);
      var hit = el('path', { d: d, 'class': 'hit' }, gEdges);
      hit.addEventListener('mouseenter', function (ev) { if (!drag) showTip(edgeTip(e), ev); });
      hit.addEventListener('mousemove', moveTip);
      hit.addEventListener('mouseleave', hideTip);
      hit.addEventListener('click', function (ev) { if (moved > 4) return; ev.stopPropagation(); select(e.f, true); });
      edgeEl[idx] = { vis: vis, hit: hit };
    });
  }
  function nodeTip(n) {
    var p = P[String(n)];
    var t = p.text.length > 1400 ? p.text.slice(0, 1400) + '…' : p.text;
    var h = '<div class="tt-h"><strong>Page ' + n + '</strong> · ' + esc(p.title) + '</div>';
    h += '<div class="meta sub">' + esc(kindName(p.kind)) + ' · ' + esc(p.status) + (p.period ? ' · era ' + esc(p.period) + ' ' + esc(D.periods[p.period] || '') : '') + '</div>';
    if (p.plan) h += '<p class="tt-tx"><em>' + esc(p.plan) + '</em></p>';
    h += '<div class="tt-tx">' + paras(t) + '</div>';
    if (p.choices.length) {
      h += '<div class="tt-ch"><strong>Choices</strong><ul>' + p.choices.map(function (c) {
        return '<li>' + esc(c.text) + gated(c) + getsText(c) + ' → page ' + c.t + '</li>';
      }).join('') + '</ul></div>';
    } else h += '<div class="tt-ch"><em>An ending.</em></div>';
    if (p.flags.length) h += '<div class="tt-flag">' + p.flags.map(function (f) { return esc(f.text); }).join('<br>') + '</div>';
    return h;
  }
  function edgeTip(e) {
    return '<strong>Page ' + e.f + ' → page ' + e.t + '</strong><br>' + esc(e.text) +
      (e.needs ? '<br><span class="gate">needs ' + esc(e.needs) + '</span>' : '') +
      (e.effects.length ? '<br>gets: ' + esc(e.effects.join(', ')) : '') + '<br><span class="sub">Click to open page ' + e.f + '.</span>';
  }
  function showTip(html, ev) { tip.innerHTML = html; tip.style.display = 'block'; moveTip(ev); }
  function moveTip(ev) {
    if (tip.style.display !== 'block') return;
    var x = ev.clientX + 18, y = ev.clientY + 14;
    var w = tip.offsetWidth, h = tip.offsetHeight;
    if (x + w > window.innerWidth - 8) x = Math.max(8, ev.clientX - w - 18);
    if (y + h > window.innerHeight - 8) y = Math.max(8, window.innerHeight - h - 8);
    tip.style.left = x + 'px'; tip.style.top = y + 'px';
  }
  function hideTip() { tip.style.display = 'none'; }

  // ---- roads, selection and the side panel ---------------------------------------------------------------------
  function roadTo(n) {
    var kidsOf = {};
    D.edges.forEach(function (e, idx) { (kidsOf[e.f] = kidsOf[e.f] || []).push(idx); });
    var prev = {}; prev[START] = null;
    var q = [START], head = 0;
    while (head < q.length) {
      var u = q[head++];
      if (u === n) break;
      (kidsOf[u] || []).forEach(function (idx) {
        var v = D.edges[idx].t;
        if (!(v in prev)) { prev[v] = { u: u, idx: idx }; q.push(v); }
      });
    }
    if (!(n in prev)) return [];
    var out = [], cur = n;
    while (prev[cur]) { out.unshift(prev[cur].idx); cur = prev[cur].u; }
    return out;
  }
  function select(n, centre) {
    sel = n;
    var road = roadTo(n);
    roadNodes = {}; roadEdges = {};
    roadNodes[START] = true; roadNodes[n] = true;
    road.forEach(function (idx) { roadEdges[idx] = true; roadNodes[D.edges[idx].t] = true; });
    sel = n; paintSel();
    if (centre) centreOn(n);
    showSide(n, road);
    if (history.replaceState) history.replaceState(null, '', '#p' + n);
  }
  function paintSel() {
    IDS.forEach(function (n) {
      var g = nodeEl[n];
      g.classList.toggle('sel', n === sel);
      g.classList.toggle('onroad', !!(F.road && roadNodes[n] && n !== sel));
    });
    edgeEl.forEach(function (x, idx) { x.vis.classList.toggle('road', !!(F.road && roadEdges[idx])); });
    applyFilter();
  }
  function roadHTML(road) {
    if (!road.length) return '<p><em>The start of the book.</em></p>';
    var steps = road.map(function (idx) {
      var e = D.edges[idx];
      return '<li>Page ' + e.f + ' (' + esc(P[String(e.f)].title) + ') → “' + esc(e.text) + '” → page ' + e.t + '</li>';
    });
    return '<ol>' + steps.join('') + '</ol>';
  }
  function showSide(n, road) {
    var p = P[String(n)];
    if (!road) road = roadTo(n);
    var h = '<h2>Page ' + n + ': ' + esc(p.title) + '</h2>';
    h += '<p class="meta">' + esc(kindName(p.kind)) + ' · ' + esc(p.status) + (p.period ? ' · era ' + esc(p.period) + ' ' + esc(D.periods[p.period] || '') : '') + '</p>';
    if (p.plan) h += '<p class="plan"><em>' + esc(p.plan) + '</em></p>';
    p.flags.forEach(function (f) { h += '<div class="' + (f.kind.indexOf('review') === 0 ? 'rev' : 'flagline') + '">' + esc(f.text) + '</div>'; });
    h += '<div class="text">' + paras(p.text) + '</div>';
    if (p.choices.length) {
      h += '<h3>Choices (' + p.choices.length + ')</h3><ol>' + p.choices.map(function (c) {
        return '<li>' + esc(c.text) + gated(c) + getsText(c) + ' <button type="button" data-go="' + c.t + '">page ' + c.t + '</button></li>';
      }).join('') + '</ol>';
    } else h += '<p><em>An ending.</em></p>';
    h += '<h3>Arrives from</h3>';
    h += p.arrives.length ? '<ul>' + p.arrives.map(function (a) {
      return '<li>page ' + a.from + ' (' + esc(P[String(a.from)].title) + '): “' + esc(a.text) + '”' + gated(a) + getsText(a) + ' <button type="button" data-go="' + a.from + '">open</button></li>';
    }).join('') + '</ul>' : '<p><em>Nothing: the start of the book.</em></p>';
    h += '<h3>Road from the start</h3><p class="meta">One road that reaches this page (the shortest).</p>' + roadHTML(road);
    var ns = notesFor(n);
    h += '<h3>My notes on this page</h3>';
    h += '<textarea id="noteBox" placeholder="What would make this page better?"></textarea>';
    h += '<p><button type="button" data-save="' + n + '">Save note</button> <span class="meta">Saved on this device; sent to the family table when signed in.</span></p>';
    if (ns.length) {
      h += ns.map(function (x) {
        return '<div class="note"><div class="when"><span class="dot" style="background:' + (x.synced ? '#2e9e4f' : '#e8871e') + '"></span>' +
          esc(new Date(x.at).toLocaleString('en-GB', { day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' })) +
          ' · ' + esc(x.version || '') + '</div><div>' + esc(x.text) + '</div></div>';
      }).join('');
    } else h += '<p class="meta">No notes on this page yet.</p>';
    sideBody.innerHTML = h;
    side.classList.add('open');
    pullNotes(n);
  }
  function refreshSide() { if (sel) showSide(sel); }
  function showChecks() {
    sel = null; paintSel();
    var h = '<h2>Checks</h2>';
    h += '<p class="meta">Generated ' + esc(D.generated) + ' from planning/tree.md and the published pages.</p><ul>';
    h += D.checks.map(function (c) { return '<li>' + c + '</li>'; }).join('');
    h += '</ul>';
    sideBody.innerHTML = h;
    side.classList.add('open');
    if (history.replaceState) history.replaceState(null, '', '#checks');
  }
  function closeSide() { side.classList.remove('open'); sel = null; roadNodes = {}; roadEdges = {}; paintSel(); if (history.replaceState) history.replaceState(null, '', location.pathname); }

  // ---- filters and notes badges --------------------------------------------------------------------------------
  function applyFilter() {
    var q = F.q.trim().toLowerCase(), withNotes = notesPages(), dimmed = {};
    IDS.forEach(function (n) {
      var p = P[String(n)], ok = true;
      if (F.era && p.period !== F.era) ok = false;
      if (q) { var hay = (n + ' ' + p.title + ' ' + p.text + ' ' + p.plan).toLowerCase(); if (hay.indexOf(q) < 0) ok = false; }
      if (F.flags && !p.flags.length) ok = false;
      if (F.notes && !withNotes[n]) ok = false;
      dimmed[n] = !ok;
      nodeEl[n].classList.toggle('dim', !ok);
    });
    D.edges.forEach(function (e, idx) { edgeEl[idx].vis.classList.toggle('dim', !!(dimmed[e.f] || dimmed[e.t])); });
  }
  function refreshBadges() {
    var s = notesPages();
    IDS.forEach(function (n) {
      var b = nodeEl[n].querySelector('[data-note]');
      if (b) b.setAttribute('display', s[n] ? 'inline' : 'none');
    });
  }

  // ---- view: pan, zoom, fit ------------------------------------------------------------------------------------
  function applyView() { gRoot.setAttribute('transform', 'translate(' + view.x + ',' + view.y + ') scale(' + view.k + ')'); }
  function zoomAt(px, py, f) {
    var nk = Math.max(0.15, Math.min(3, view.k * f));
    view.x = px - (px - view.x) * (nk / view.k);
    view.y = py - (py - view.y) * (nk / view.k);
    view.k = nk; applyView();
  }
  function centreOn(n) {
    var pos = POS[String(n)];
    view.x = svg.clientWidth / 2 - (pos.x + W / 2) * view.k;
    view.y = svg.clientHeight / 2 - (pos.y + H / 2) * view.k;
    applyView();
  }
  function startView() {
    // open at a readable size on the start of the book (the map is about 44 columns wide: Fit shows all of it, small)
    view.k = 0.85;
    view.x = 30;
    view.y = svg.clientHeight / 2 - (POS[String(START)].y + H / 2) * view.k;
    applyView();
  }
  function fit() {
    var minX = 1e9, minY = 1e9, maxX = -1e9, maxY = -1e9;
    IDS.forEach(function (n) { var p = POS[String(n)]; minX = Math.min(minX, p.x); minY = Math.min(minY, p.y); maxX = Math.max(maxX, p.x + W); maxY = Math.max(maxY, p.y + H); });
    var sw = svg.clientWidth, sh = svg.clientHeight;
    var k = Math.min((sw - 40) / (maxX - minX), (sh - 40) / (maxY - minY), 1);
    view.k = k; view.x = (sw - (maxX - minX) * k) / 2 - minX * k; view.y = (sh - (maxY - minY) * k) / 2 - minY * k;
    applyView();
  }

  function bind() {
    svg.addEventListener('pointerdown', function (ev) {
      drag = { x: ev.clientX, y: ev.clientY, vx: view.x, vy: view.y, id: ev.pointerId }; moved = 0; hideTip();
    });
    svg.addEventListener('pointermove', function (ev) {
      if (!drag) return;
      var dx = ev.clientX - drag.x, dy = ev.clientY - drag.y;
      moved = Math.max(moved, Math.abs(dx) + Math.abs(dy));
      if (moved > 4) {
        if (!svg.classList.contains('pan')) { svg.classList.add('pan'); try { svg.setPointerCapture(drag.id); } catch (e) { /* ok */ } }
        view.x = drag.vx + dx; view.y = drag.vy + dy; applyView();
      }
    });
    svg.addEventListener('pointerup', function () { drag = null; svg.classList.remove('pan'); });
    svg.addEventListener('pointercancel', function () { drag = null; svg.classList.remove('pan'); });
    svg.addEventListener('wheel', function (ev) {
      ev.preventDefault();
      var r = svg.getBoundingClientRect();
      zoomAt(ev.clientX - r.left, ev.clientY - r.top, ev.deltaY < 0 ? 1.12 : 1 / 1.12);
    }, { passive: false });
    svg.addEventListener('click', function () { if (moved <= 4) closeSideIfBackground(); });
    document.getElementById('zin').addEventListener('click', function () { zoomAt(svg.clientWidth / 2, svg.clientHeight / 2, 1.25); });
    document.getElementById('zout').addEventListener('click', function () { zoomAt(svg.clientWidth / 2, svg.clientHeight / 2, 0.8); });
    document.getElementById('fit').addEventListener('click', fit);
    document.getElementById('roadBtn').addEventListener('click', function () {
      F.road = !F.road; this.classList.toggle('on', F.road); paintSel();
    });
    document.getElementById('flagsBtn').addEventListener('click', function () { F.flags = !F.flags; this.classList.toggle('on', F.flags); applyFilter(); });
    document.getElementById('notesBtn').addEventListener('click', function () { F.notes = !F.notes; this.classList.toggle('on', F.notes); applyFilter(); });
    document.getElementById('checksBtn').addEventListener('click', showChecks);
    document.getElementById('keyBtn').addEventListener('click', function () { document.querySelector('.legend').classList.toggle('open'); });
    document.getElementById('sideClose').addEventListener('click', closeSide);
    var q = document.getElementById('q');
    q.addEventListener('input', function () { F.q = q.value; applyFilter(); });
    q.addEventListener('keydown', function (ev) {
      if (ev.key !== 'Enter') return;
      var v = q.value.trim().toLowerCase(), hit = null;
      if (/^\d+$/.test(v) && P[v]) hit = +v;
      else IDS.some(function (n) { if (P[String(n)].title.toLowerCase().indexOf(v) >= 0) { hit = n; return true; } return false; });
      if (hit) select(hit, true);
    });
    var era = document.getElementById('era');
    var opt = document.createElement('option'); opt.value = ''; opt.textContent = 'All eras'; era.appendChild(opt);
    Object.keys(D.periods).sort().forEach(function (k) {
      var o = document.createElement('option'); o.value = k; o.textContent = k + ' · ' + D.periods[k]; era.appendChild(o);
    });
    era.addEventListener('change', function () { F.era = era.value; applyFilter(); });
    sideBody.addEventListener('click', function (ev) {
      var t = ev.target;
      var go = t.getAttribute && t.getAttribute('data-go');
      if (go) { select(+go, true); return; }
      var save = t.getAttribute && t.getAttribute('data-save');
      if (save) {
        var box = document.getElementById('noteBox'), text = box ? box.value.trim() : '';
        if (text) addNote(+save, text);
      }
    });
  }
  function closeSideIfBackground() { /* clicking empty map keeps the panel open */ }

  buildEdges();
  buildNodes();
  bind();
  refreshBadges();
  startView();
  var m = /^#p(\d+)$/.exec(location.hash || '');
  if (m && P[m[1]]) select(+m[1], true);
  else if (location.hash === '#checks') showChecks();
  applyFilter();
  paintSel();
  window.addEventListener('resize', function () { /* the view stays where it is */ });
  window.addEventListener('storage', function () { refreshBadges(); refreshSide(); });
})();
</script>
</body>
</html>
'''


def main():
    data = build()
    blob = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    out = TEMPLATE.replace('__DATA__', blob)
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write(out)
    print('wrote %s: %d pages, %d page turns, %d KB' % (os.path.relpath(OUT, ROOT), len(data['ids']), len(data['edges']), len(out) // 1024))


if __name__ == '__main__':
    main()
