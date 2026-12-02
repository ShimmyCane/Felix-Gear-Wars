#!/usr/bin/env python3
"""Build planning/story-editor.html for a book: the roads and knots as a map you can edit (move, add, delete, link pages, add small knots).

    python3 -I tools/make_story_editor.py            # book 4: reads planning/tree.md (and planning/story-map.json if you saved one)

The page works from file://. It saves in the browser and exports story-map.json (positions and all) and tree.md lines.
The source of truth stays planning/tree.md; paste the exported lines back there (the small knots are written as pages).
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'cyoa'))
import cyoa_lib as L

PLAN = os.path.join(os.path.dirname(HERE), 'lore', 'books', 'book-4-the-newcomer', 'planning')
SMALL = {209, 210, 211, 212}          # the v8 small knots (written to tree.md as pages)

def main():
    mp = os.path.join(PLAN, 'story-map.json')
    if os.path.exists(mp):
        data = json.load(open(mp, encoding='utf-8'))
    else:
        book = L.load(os.path.join(PLAN, 'tree.md'), os.path.join(PLAN, 'cyoa_config.json'))
        pages = []
        for n in sorted(book['pages']):
            p = book['pages'][n]
            pages.append(dict(id=n, title=p['title'], kind='smallknot' if n in SMALL else p['kind'], status=p['status'], plot=p['plot'],
                              choices=[dict(to=c['target'], text=c['text'], needs=c['needs'], effects=c['effects']) for c in p['choices']]))
        retired = [126, 135, 140, 142, 143, 145, 180, 186, 188, 190]
        data = dict(title='Book 4: The Newcomer', retired=retired, layout={}, pages=pages)
    ev = os.path.join(PLAN, 'endings-v8.json')          # unwired ending stubs (v8): they show up unlinked, ready to be linked in the editor
    if os.path.exists(ev) and not os.path.exists(mp):
        have = {p['id'] for p in data['pages']}
        for p in json.load(open(ev, encoding='utf-8'))['pages']:
            if p['id'] not in have:
                data['pages'].append({k: p[k] for k in ('id', 'title', 'kind', 'status', 'plot', 'choices', 'road', 'align') if k in p})
    # roads from the version 2 sidecar (story-meta.json) and the config's roads: each page gets its road and alignment
    cfgp = os.path.join(PLAN, 'cyoa_config.json')
    metap = os.path.join(PLAN, 'story-meta.json')
    if os.path.exists(cfgp) and os.path.exists(metap) and not os.path.exists(mp):
        al = {r['key']: r['alignment'].split(' ')[0] for r in json.load(open(cfgp, encoding='utf-8')).get('roads', [])}
        meta = json.load(open(metap, encoding='utf-8'))['pages']
        for p in data['pages']:
            m = meta.get(str(p['id']))
            if m and m.get('road') in al:
                p['road'] = m['road']; p['align'] = al[m['road']]
    tpl = open(os.path.join(HERE, 'story_editor_template.html'), encoding='utf-8').read()
    out = tpl.replace('/*DATA*/null/*END*/', json.dumps(data).replace('</', '<\\/'))
    path = os.path.join(PLAN, 'story-editor.html')
    open(path, 'w', encoding='utf-8').write(out)
    print('wrote', os.path.relpath(path), len(data['pages']), 'pages')

main()
