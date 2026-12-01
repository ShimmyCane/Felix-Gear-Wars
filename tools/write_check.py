#!/usr/bin/env python3
"""Test a lore book end to end: the words, the narration that goes with them, and the Lore page. Used by the `write` skill.

    python3 -I tools/write_check.py 3            # book 3
    python3 -I tools/write_check.py 3 --page     # also load every chapter of book 3 in headless Chromium
    python3 -I tools/write_check.py all --page   # every published book
    (also: python3 -I tools/lore.py test 3 --page)

FAIL (fix before you call the book done):
  - tools/lore_check.py errors (pronouns, retired names, unpublished drafts, stale speaker fixes)
  - a line nobody is set to say (the narration would read it in the narrator's voice by mistake): fix in speakers.json
  - the Lore page data (js/lore_data.js) is older than the published text: run tools/make_lore.py
  - a recording's timing file that no longer fits its chapter (the page would highlight the wrong paragraph): record it again
  - with --page: a chapter that does not load, shows the wrong number of paragraphs, or raises a page error
WARN (read, then decide):
  - book 4 (a choose-your-own-adventure): its pages must match the plan (tools/lore_cyoa.py), and with --page each page shows
    its choice buttons
  - lines whose speaker is a guess; a chapter outside the book's length range; a phrase used too often ("nobody has ever");
    a chapter 1 to 10 with no row in the arc's game table; the book has no epilogue; chapters still to record
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import make_lore_voice as M  # noqa: E402
import voice_lib as V  # noqa: E402

# Words per chapter, by book (the books' arc.md files): young read-aloud, middle readers, oldest readers. Epilogues are looser.
LENGTH = {1: (450, 1300), 2: (700, 1400), 3: (900, 2000), 4: (220, 500)}   # book 4: one page of a choose-your-own-adventure
EPILOGUE_MAX = 1600
FORMULA_BOOK = 4                       # this many uses across one book is a formula
FORMULA = [r'nobody has ever', r'nobody ever', r'no one has ever', r'for the first time in years']


def published(book):
    folder = M.BOOKS[book][0]
    cur = os.path.join(ROOT, 'lore', 'books', folder, 'published', 'current')
    return folder, cur, sorted(int(m.group(1)) for f in (os.listdir(cur) if os.path.isdir(cur) else []) for m in [re.match(r'chapter-(\d+)\.md$', f)] if m)


def page_data():
    js = "global.window={};eval(require('fs').readFileSync(process.argv[1],'utf8'));process.stdout.write(JSON.stringify(window.FGW_LORE));"
    r = subprocess.run(['node', '-e', js, os.path.join(ROOT, 'js', 'lore_data.js')], capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 and r.stdout else {'books': []}


def check_book(book, res, data, cast_all):
    folder, cur, chapters = published(book)
    if not chapters:
        res['info'].append('book %d: nothing published yet' % book); return
    say = lambda kind, msg: res[kind].append('book %d: %s' % (book, msg))
    # 1. narration: who says each line
    guesses = 0
    for n in chapters:
        _, _, plan, _, _ = M.chapter_plan(book, n, cast_all)
        for k, (pieces, _, _) in enumerate(plan):
            for p in pieces:
                if p[0] == 'voice' and p[3] == 'unknown':
                    say('fail', 'chapter %d paragraph %d: nobody is set to say "%s" (add it to speakers.json)' % (n, k + 1, p[2][:50]))
                elif p[0] == 'voice' and p[3] in ('turn', 'subject'):
                    guesses += 1
    if guesses:
        say('warn', '%d lines have a guessed speaker; read them: python3 -I tools/lore.py voices %d' % (guesses, book))
    # 2. the Lore page data matches what is published
    ver = open(os.path.join(cur, 'VERSION')).read().strip() if os.path.exists(os.path.join(cur, 'VERSION')) else '0'
    pb = next((b for b in data.get('books', []) if b.get('no') == book), None)
    if not pb:
        say('fail', 'not on the Lore page: run python3 tools/make_lore.py')
    else:
        if str(pb.get('version')) != ver.lstrip('0') and int(pb.get('version') or 0) != int(ver):
            say('fail', 'the Lore page has version %s, the published text is version %s: run python3 tools/make_lore.py' % (pb.get('version'), ver))
        if [c['n'] for c in pb['chapters']] != chapters:
            say('fail', 'the Lore page has chapters %s, published has %s: run python3 tools/make_lore.py' % ([c['n'] for c in pb['chapters']], chapters))
    # 3. each chapter: length, formula phrases, timing files
    texts, formula = {}, {}
    stubs = {}
    if book == 4:
        import lore_cyoa
        stubs = lore_cyoa.tree_pages()
    for n in chapters:
        text = open(os.path.join(cur, 'chapter-%02d.md' % n), encoding='utf-8').read()
        texts[n] = text
        epilogue = bool(re.match(r'#\s*Epilogue', text))
        words = len(re.findall(r"[A-Za-z']+", text))
        lo, hi = (300, EPILOGUE_MAX) if epilogue else LENGTH.get(book, (400, 2000))
        stub = book == 4 and stubs.get(n, {}).get('status') in ('blank', 'sketch', 'outline')   # not written in full yet: no length target
        if book == 4 and stubs.get(n, {}).get('kind') == 'knot':
            hi = 600                   # a knot covers years and lays out every road on from it
        if not stub and not lo <= words <= hi:
            say('warn', 'chapter %d has %d words (this book aims for %d to %d)' % (n, words, lo, hi))
        for f in FORMULA:
            c = len(re.findall(f, text, re.I))
            formula[f] = formula.get(f, 0) + c
            if c >= 2:
                say('warn', 'chapter %d says "%s" %d times (vary it)' % (n, f, c))
        tpath = os.path.join(ROOT, 'audio', 'lore', '%s-ch%02d.json' % (M.BOOKS[book][1], n))
        if os.path.exists(tpath):
            _, paras = M.read_chapter(os.path.join(cur, 'chapter-%02d.md' % n))
            tj = json.load(open(tpath))
            if len(tj.get('paras', [])) != len(paras):
                say('fail', 'chapter %d: its recording has %d paragraphs, the text has %d: record it again' % (n, len(tj.get('paras', [])), len(paras)))
    for f, c in formula.items():
        if c >= FORMULA_BOOK:
            say('warn', '"%s" appears %d times across the book (a formula: lesson 8 in research/lessons_opus.md)' % (f, c))
    # 4. game link and epilogue
    arc_path = os.path.join(ROOT, 'lore', 'books', folder, 'arc.md')
    arc = open(arc_path, encoding='utf-8').read() if os.path.exists(arc_path) else ''
    rows = {int(m.group(1)) for m in re.finditer(r'^\| (\d+) \|', arc, re.M)}
    missing = [n for n in chapters if n <= 10 and n not in rows]
    if missing and rows and book != 4:      # book 4's game link is by act (arc.md), not by page
        say('warn', 'chapters %s have no row in the arc\'s game table (each chapter should echo its game chapter)' % missing)
    if book == 4:                      # a choose-your-own-adventure: the pages must match the plan, and every reader must reach an ending
        r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'lore_cyoa.py'), 'pages'], capture_output=True, text=True)
        for line in r.stdout.splitlines():
            if line.startswith('FAIL'):
                say('fail', 'choices: ' + line[5:])
            elif line.startswith('warn'):
                say('warn', 'choices: ' + line[5:])
    elif not any(re.match(r'#\s*Epilogue', t) for t in texts.values()):
        say('warn', 'no epilogue: if the game campaign does things the book never shows, add one (the write skill, step 6)')
    st = [M.chapter_status(book, n, cast_all) for n in chapters]
    todo = sum(1 for s in st if s != 'ok')
    if todo:
        res['info'].append('book %d: %d of %d chapters still to record (python3 -I tools/lore.py status)' % (book, todo, len(chapters)))


PAGE_JS = r"""
const { chromium } = require('playwright');
(async () => {
  const a = process.argv.slice(-3);                      // node -e passes the arguments after the script
  const [book, chapters, root] = [+a[0], JSON.parse(a[1]), a[2]];
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 390, height: 844 } }); const out = [];
  let errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto('file://' + root + '/lore.html');
  await p.evaluate(() => { const r = []; for (const bk of [1, 2, 3, 4, 5]) for (let c = 1; c <= 60; c++) r.push(bk + '-' + c); localStorage.setItem('fgw.lore.read', JSON.stringify(r)); });
  for (const n of chapters) {
    errs = [];
    await p.goto('file://' + root + '/lore.html#' + book + '-' + n); await p.reload(); await p.waitForTimeout(150);
    const r = await p.evaluate(() => ({ title: document.getElementById('loreTitle').textContent, paras: document.querySelectorAll('#loreCard p').length, wide: document.documentElement.scrollWidth,
      choices: document.getElementById('loreChoices').hidden ? null : document.querySelectorAll('#loreChoices button').length,
      make: document.querySelectorAll('.makeRow').length }));
    out.push({ n, title: r.title, paras: r.paras, wide: r.wide, choices: r.choices, make: r.make, errs });
  }
  console.log(JSON.stringify(out)); await b.close();
})();
"""


def check_page(book, res, data):
    _, cur, chapters = published(book)
    pb = next((b for b in data.get('books', []) if b.get('no') == book), None)
    if not chapters or not pb:
        return
    r = subprocess.run(['node', '-e', PAGE_JS, str(book), json.dumps(chapters), ROOT], capture_output=True, text=True, cwd=ROOT)
    if r.returncode != 0:
        res['fail'].append('book %d: the headless page check could not run: %s' % (book, (r.stderr or r.stdout).strip()[-200:])); return
    want = {c['n']: len(c['paragraphs']) for c in pb['chapters']}
    buttons = {c['n']: len(c['choices']) or 2 for c in pb['chapters']} if pb.get('cyoa') else {}   # an ending: go back, start again
    for row in json.loads(r.stdout.strip().split('\n')[-1]):
        if row['errs']:
            res['fail'].append('book %d chapter %d: page errors %s' % (book, row['n'], row['errs'][:2]))
        if row['paras'] != want.get(row['n']):
            res['fail'].append('book %d chapter %d: the page shows %d paragraphs, expected %d' % (book, row['n'], row['paras'], want.get(row['n'])))
        ok_buttons = (1, 2) if buttons.get(row['n']) == 2 else (buttons.get(row['n']),)      # an ending: "go back" shows once a knot is passed
        if buttons and row.get('make'):
            pass                       # book 4 page 1 opens with making a character (spend the points), not the page's choices
        elif buttons and row['choices'] not in ok_buttons:
            res['fail'].append('book %d page %d: the page shows %s choice buttons, expected %d' % (book, row['n'], row['choices'], buttons[row['n']]))
        if row['wide'] > 390:
            res['fail'].append('book %d chapter %d: the page scrolls sideways at phone width (%dpx)' % (book, row['n'], row['wide']))
    res['info'].append('book %d: page loaded for %d chapters at phone width' % (book, len(chapters)))


def main():
    args = sys.argv[1:]
    page = '--page' in args
    which = [a for a in args if not a.startswith('--')] or ['all']
    books = sorted(M.BOOKS) if which[0] == 'all' else [int(which[0])]
    res = {'fail': [], 'warn': [], 'info': []}
    r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'lore_check.py'), '--quiet'], capture_output=True, text=True)
    for line in r.stdout.splitlines():
        if line.startswith('ERROR'):
            res['fail'].append('lore check: ' + line[5:].strip())
    data = page_data()
    cast_all = V.load_cast()
    for b in books:
        check_book(b, res, data, cast_all)
        if page:
            check_page(b, res, data)
    for kind, label in (('fail', 'FAIL'), ('warn', 'warn'), ('info', 'info')):
        for m in res[kind]:
            print('%-4s %s' % (label, m))
    print('write check: %d failed, %d warnings' % (len(res['fail']), len(res['warn'])))
    sys.exit(1 if res['fail'] else 0)


if __name__ == '__main__':
    main()
