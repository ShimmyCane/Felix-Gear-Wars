#!/usr/bin/env python3
"""Builds the asset viewer (its own page) and the Campaign 4 level pages, from the asset files.

Writes:
  assets/viewer/index.html        the viewer: loads each asset when it is called (with its partners),
                                  previous and next, an index of every asset with icon and description,
                                  and links like index.html#asset=bunny&world=bunny-visit
  assets/viewer/index-data.js     the index: levels from each asset's kind, names, the list of worlds
  assets/viewer/data/<id>.js      one file per asset: its 10 and 20 voxel versions and its test worlds
  campaign4.html                  Campaign 4: the levels, their sub-levels (assets) and their worlds,
                                  and a settings drawer with the Asset viewer button

Run:  python3 tools/make_viewer.py        (after asset_starter, workwear, asset_scale, make_inspector)
Standard library only. Pages use the same engine as assets/inspector.html, and open from file://.
"""
import html as htmlmod
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_inspector as mi  # noqa: E402

ROOT = os.path.join(HERE, '..')
VIEWER = os.path.join(ROOT, 'assets', 'viewer')
DATA_DIR = os.path.join(VIEWER, 'data')
TEMPLATE = os.path.join(HERE, 'inspector_template.html')
CAMPAIGN = os.path.join(ROOT, 'campaign4.html')


def partners_of(aid, worlds):
    """Every other asset that a world of this asset places on the ground."""
    ids = set()
    for w in worlds:
        if w['asset'] != aid:
            continue
        for st in w['start']:
            if st['id'] != aid:
                ids.add(st['id'])
    return sorted(ids)


def write_packages(data):
    os.makedirs(DATA_DIR, exist_ok=True)
    for aid in data['order']:
        worlds = [w for w in data['worlds'] if w['asset'] == aid]
        assets = {aid: data['assets'][aid]}
        if aid + '@20' in data['assets']:
            assets[aid + '@20'] = data['assets'][aid + '@20']
        pkg = {'id': aid, 'assets': assets, 'worlds': worlds, 'partners': partners_of(aid, data['worlds'])}
        with open(os.path.join(DATA_DIR, aid + '.js'), 'w') as fh:
            fh.write('FGW_LOAD(' + json.dumps(pkg, separators=(',', ':')) + ');\n')


def write_index(data):
    idx = mi.index_data(data)
    idx.update({'lazy': True, 'assets': {}, 'worlds': []})
    with open(os.path.join(VIEWER, 'index-data.js'), 'w') as fh:
        fh.write('window.FGW_INDEX = ' + json.dumps(idx, separators=(',', ':')) + ';\n')
    with open(TEMPLATE) as fh:
        page = fh.read()
    page = page.replace('<!--__INDEX_SCRIPT__-->', '<script src="index-data.js"></script>')
    page = page.replace('__DATA__', 'window.FGW_INDEX')
    page = page.replace('<title>Asset inspector</title>', '<title>Asset viewer</title>')
    page = page.replace('<h1>Asset inspector</h1>',
                        '<h1><a href="../../campaign4.html" style="color:inherit">Asset viewer</a></h1>')
    with open(os.path.join(VIEWER, 'index.html'), 'w') as fh:
        fh.write(page)


CAMPAIGN_CSS = """
  :root { --paper: #f4ead6; --ink: #3f3224; --edge: #b99a6b; --card: #fffaf0; --pick: #f3d98a; --muted: #7a6a54; }
  @media (prefers-color-scheme: dark) {
    :root:not([data-theme="light"]) { --paper: #26221c; --ink: #f1e6d0; --edge: #7a6a4c; --card: #342f26; --pick: #6b5a2c; --muted: #b9a98a; }
  }
  html, body { margin: 0; background: var(--paper); color: var(--ink); font-family: system-ui, sans-serif; }
  body { padding: 16px 16px 90px; }
  h1 { font-size: 22px; margin: 0 0 4px; }
  h2 { font-size: 19px; margin: 22px 0 4px; border-bottom: 2px solid var(--edge); padding-bottom: 4px; }
  h3 { font-size: 16px; margin: 12px 0 2px; }
  .blurb, .muted { color: var(--muted); font-size: 14px; margin: 2px 0 6px; }
  .sub { background: var(--card); border: 2px solid var(--edge); border-radius: 12px; padding: 8px 12px; margin: 8px 0; }
  .worlds a { display: inline-block; margin: 4px 6px 0 0; padding: 6px 10px; border: 2px solid var(--edge); border-radius: 10px; color: var(--ink); text-decoration: none; background: var(--paper); font-size: 14px; }
  a.big { display: inline-block; padding: 8px 12px; border: 2px solid var(--edge); border-radius: 10px; color: var(--ink); text-decoration: none; background: var(--card); margin: 4px 0; }
  .gear { position: fixed; right: 12px; bottom: 12px; width: 52px; height: 52px; border-radius: 50%; border: 2px solid var(--edge); background: var(--card); font-size: 24px; cursor: pointer; }
  #drawer { position: fixed; right: 0; top: 0; bottom: 0; width: min(340px, 92vw); background: var(--card); border-left: 2px solid var(--edge); padding: 14px; box-sizing: border-box; overflow: auto; }
  #drawer[hidden] { display: none; }
  #drawer .row { display: flex; flex-direction: column; gap: 8px; }
  #drawer #closeDrawer { align-self: flex-end; width: auto; padding: 4px 10px; }
"""

CAMPAIGN_JS = """
  const drawer = document.getElementById('drawer');
  document.getElementById('gear').addEventListener('click', function () { drawer.hidden = !drawer.hidden; });
  document.getElementById('closeDrawer').addEventListener('click', function () { drawer.hidden = true; });
"""


def write_campaign(data):
    cats = mi.categorize(data['assets'], data['order'])
    n_assets = len(data['order'])
    n_worlds = len(data['worlds'])
    out = ['<!doctype html>', '<html lang="en"><head><meta charset="utf-8">',
           '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">',
           '<title>Felix Gear Wars: Campaign 4, The Settled Valley</title>',
           '<style>' + CAMPAIGN_CSS + '</style></head><body>',
           '<header><h1>Campaign 4: The Settled Valley</h1>',
           '<p class="blurb">Levels and sub-levels, made from the assets in the valley. A new asset joins the level for its kind '
           'automatically. %d assets, %d test worlds. <a href="index.html">Home</a> &middot; '
           '<a href="settled-valley.html">Town prototype</a></p></header>' % (n_assets, n_worlds)]
    for cat in cats:
        out.append('<section><h2>%s</h2><p class="blurb">%s (%d)</p>' % (
            htmlmod.escape(cat['name']), htmlmod.escape(cat['blurb']), len(cat['ids'])))
        for aid in cat['ids']:
            a = data['assets'][aid]
            worlds = [w for w in data['worlds'] if w['asset'] == aid]
            out.append('<div class="sub"><h3><a href="assets/viewer/index.html#asset=%s">%s</a></h3>'
                       '<p class="blurb">%s · v%s · %s</p>'
                       % (aid, htmlmod.escape(a['name']), htmlmod.escape(a['description']),
                          htmlmod.escape(a.get('version', '?')), htmlmod.escape(a.get('kind', ''))))
            out.append('<div class="worlds">')
            for w in worlds:
                out.append('<a href="assets/viewer/index.html#asset=%s&amp;world=%s">%s</a>'
                           % (aid, w['id'], htmlmod.escape(w['name'].split(': ', 1)[-1])))
            out.append('</div></div>')
        out.append('</section>')
    out.append('<button class="gear" id="gear" aria-label="Settings" aria-controls="drawer">⚙️</button>')
    out.append('<aside id="drawer" hidden><div class="row"><strong>Settings</strong>'
               '<button id="closeDrawer" type="button" aria-label="Close">✖</button>'
               '<a class="big" href="index.html">&larr; Back to Felix Gear Wars (home)</a>'
               '<a class="big" href="assets/viewer/index.html">Asset viewer</a>'
               '<a class="big" href="settled-valley.html">Town prototype</a></div></aside>')
    out.append('<script>' + CAMPAIGN_JS + '</script></body></html>')
    with open(CAMPAIGN, 'w') as fh:
        fh.write('\n'.join(out))


def main():
    data = mi.load_specs()
    write_packages(data)
    write_index(data)
    write_campaign(data)
    print('wrote the viewer (%d asset files, index) and campaign4.html (%d levels)' % (
        len(data['order']), len(mi.categorize(data['assets'], data['order']))))


if __name__ == '__main__':
    main()
