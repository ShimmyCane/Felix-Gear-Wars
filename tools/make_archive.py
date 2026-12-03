#!/usr/bin/env python3
"""Archive Book 4's generated HTML pages in one folder, so the Lore page's settings panel can show them: lore/books/book-4-the-newcomer/archive/.

    python3 -I tools/make_archive.py

  taste-of-the-story.html   twenty random pages, one at a time (the artifact), with all pages inline so it works anywhere (from tools/taste_template.html)
  reading-copy.html         every page in one file (tools/make_reading_copy.py)
  story-editor.html         the map you can edit (tools/make_story_editor.py)
  roads.svg, branches.svg   the roads schematic and the branch chart (tools/make_roads_schematic.py, tools/make_branch_chart.py)
Run the tools above first (or let this script run the cheap ones), then this; the Lore page's settings list what is here.
"""
import json, os, re, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'cyoa'))
import cyoa_lib as L

ROOT = os.path.dirname(HERE)
B4 = os.path.join(ROOT, 'lore', 'books', 'book-4-the-newcomer')
PLAN = os.path.join(B4, 'planning')
OUT = os.path.join(B4, 'archive')
ROAD = {'warden': 'The Warden', 'voice': 'The Voice', 'sage': 'The Sage-Healer', 'counting': 'The Counting House', 'maker': 'The Master Maker',
        'rune': 'The Rune-Reader', 'broker': 'The Shadow Broker', 'grave': 'The Grave Lord', 'captain': 'The Iron Captain', 'goBetween': 'The Go-Between'}
BK = {'A': 'a happy ending', 'B': 'a somewhat happy ending (with a scar)', 'C': 'a serious ending', 'D': 'a special ending'}


def pages_data():
    book = L.load(os.path.join(PLAN, 'tree.md'), os.path.join(PLAN, 'cyoa_config.json')); P = book['pages']
    M = json.load(open(os.path.join(PLAN, 'story-meta.json'), encoding='utf-8'))['pages']
    out = []
    for n in sorted(P):
        p = P[n]; m = M.get(str(n), {})
        txt = open(os.path.join(B4, 'published', 'current', 'chapter-%02d.md' % n), encoding='utf-8').read().split('\n## Choices')[0].split('\n')[1:]
        paras = [x.strip() for x in re.split(r'\n\s*\n', '\n'.join(txt)) if x.strip()]
        end = p['kind'].startswith('end')
        out.append(dict(id=n, title=p['title'], kind='ending' if end else 'knot' if p['kind'] == 'knot' else 'start' if p['kind'] == 'start' else 'page',
                        road=ROAD.get(m.get('road'), ''), bucket=BK.get(m.get('bucket'), '') if end else '', arc=m.get('arc', ''), branch=bool(m.get('branch')),
                        status=p['status'], paras=paras, choices=[dict(to=c['target'], text=c['text'], needs=c['needs']) for c in p['choices']]))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    data = pages_data()
    tpl = open(os.path.join(HERE, 'taste_template.html'), encoding='utf-8').read()
    j = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
    html = tpl.replace('/*DATA*/[]/*END*/', j).replace('/*N*/', str(len(data)))
    open(os.path.join(OUT, 'taste-of-the-story.html'), 'w', encoding='utf-8').write(html)
    for src, dst in [(os.path.join(B4, 'reading-copy', 'book-4-reading-copy.html'), 'reading-copy.html'),
                     (os.path.join(PLAN, 'story-editor.html'), 'story-editor.html'),
                     (os.path.join(ROOT, 'planning', 'schematics', 'book-4-roads.svg'), 'roads.svg'),
                     (os.path.join(ROOT, 'planning', 'schematics', 'book-4-branches.svg'), 'branches.svg')]:
        if os.path.exists(src):
            shutil.copyfile(src, os.path.join(OUT, dst))
        else:
            print('missing', src)
    print('archived', sorted(os.listdir(OUT)), '(%d pages)' % len(data))


main()
