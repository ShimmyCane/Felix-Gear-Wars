#!/usr/bin/env python3
"""Art and music asset manifests, the illustrations file, and two pipeline schematics.

Reads the lore illustration prompts (lore/books/*/illustrations.md), the world bible (planning/world/world.json)
and the file list, then writes:
  planning/books/illustrations.MD        every picture prompt for books 1 and 2, in one file
  creative/art/assets.json               art assets: prompts, maps, battle maps, GIFs, diagrams, with status and links
  creative/music/assets.json             music themes and motifs, linked to the world bible, status (audio comes later)
  creative/schematics/art-pipeline.svg   how an art asset is made, from the world bible to the book pages and the game
  creative/schematics/music-pipeline.svg the same for music

Run it after changing a prompt, the world bible or a file: python3 tools/make_assets.py
"""
import json, os, sys
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_lore import read_prompts, BOOKS  # reuses the prompt parser from the lore builder

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORLD = json.load(open(os.path.join(ROOT, 'planning', 'world', 'world.json'), encoding='utf-8'))


def exists(rel):
    return os.path.exists(os.path.join(ROOT, rel))


def write_json(rel, data):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
        f.write('\n')


# ---- art ---------------------------------------------------------------------------------------------
def art_assets():
    out = []
    out.append({'id': 'art_style', 'kind': 'style guide', 'title': 'Art style guide', 'file': 'creative/art/style-guide.md',
                'status': 'draft', 'links': []})
    for b in BOOKS:
        prompts = read_prompts(b['folder'])
        for n in sorted(prompts):
            for i, pr in enumerate(prompts[n]):
                out.append({'id': 'art_b%d_c%02d_%d' % (b['no'], n, i + 1), 'kind': 'picture prompt',
                            'title': 'Book %d, chapter %d: %s' % (b['no'], n, pr['title']),
                            'file': 'planning/books/illustrations.MD', 'status': 'prompt', 'links': ['book%d' % b['no']]})
    out.append({'id': 'art_map_world', 'kind': 'animated map', 'title': 'World map of the Gate War (animated)', 'file': 'planning/world/world-map.html',
                'status': 'draft', 'links': ['book3']})
    out.append({'id': 'art_map_gif_ch3', 'kind': 'animation', 'title': 'Chapter 3: history and plans (GIF)', 'file': 'planning/world/ch3-history-and-plans.gif',
                'status': 'draft', 'links': ['book3']})
    out.append({'id': 'art_battle_ch1', 'kind': 'battle map', 'title': 'Chapter 1 battle, squad level', 'file': 'planning/battle-maps/ch01-plain-squad-level.svg',
                'status': 'draft', 'links': ['book3']})
    out.append({'id': 'art_schematic_b2', 'kind': 'diagram', 'title': 'Book 2 narrative schematics (outline drafts 1 to 5)', 'file': 'lore/books/book-2-the-gear-works/schematics/draft-5.svg',
                'status': 'draft', 'links': ['book2']})
    # earlier book 1 pictures: made, reviewed, and not wanted (kept as history)
    for name in ['ch01-vector.svg', 'ch01-bitmap.html', '3d/ch01-3d.html']:
        rel = os.path.join('lore/books/book-1-the-waking-heart/illustrations', name)
        out.append({'id': 'art_old_' + name.replace('/', '_').replace('.', '_'), 'kind': 'picture (rejected)', 'title': 'Early book 1 picture: ' + name,
                    'file': rel, 'status': 'rejected: not wanted', 'links': ['book1']})
    for a in out:
        a['exists'] = exists(a['file'])
    return out


# ---- music -------------------------------------------------------------------------------------------
def music_assets():
    # book: which book the theme belongs to (None for the shared Heart); factions: ids in world.json
    themes = [
        ('mus_heart', 'The Heart: the tick', 'a low, round, single note felt more than heard', None, [], 'the heartbeat of every book'),
        ('mus_gears', 'The gears answer', 'four rising notes that answer the tick', None, [], 'the gears answering the Heart'),
        ('mus_b1_wheel', 'Book 1: the wheel', 'a simple folk melody, major key, wooden instrument', 1, ['works'], 'warm and hopeful'),
        ('mus_b2_works', 'Book 2: the Works and the count', 'a marching rhythm of hammers and mill wheels, with a counting pattern', 2, ['works'], 'the ledger'),
        ('mus_b3_gate', 'Book 3: the gate', 'a rising horn call, then a low drum march', 3, ['horde_main'], 'brighter when the routes meet'),
        ('mus_tobin', 'Tobin and the Ash Road', 'a steady march in a minor key that brightens when the route does well', 3, ['ash_road'], 'the march of the high road'),
        ('mus_dunya', 'Dunya and the Reed Road', 'slow and heavy with a held note; it lifts when reinforced', 3, ['reed_road'], 'the held note of the causeway'),
        ('mus_wend', 'Wend and the Hill Road', 'a bird-like figure for the archers, held back then released', 3, ['hill_road'], 'the release in the last battle'),
        ('mus_horde', 'The Horde', 'a clanking, off-beat rhythm for the grumpy captains', 3, ['horde_main'], 'the Horde line on every road'),
        ('mus_three_lane', 'The Three-Lane Captain', 'three voices, one per road, that argue and then agree', 3, ['three_lane'], 'the three voices'),
        ('mus_rust_king', 'The Rust King: rest', 'a low, slow, almost lullaby melody', 3, ['rust_king'], 'the theme of rest'),
        ('mus_whistle', 'The whistle (chapter 10)', 'three notes, one for each route, answering each other', 3, ['ash_road', 'reed_road', 'hill_road'], 'the three routes answering'),
        ('mus_lantern', 'The shared lantern (chapter 7)', 'a single held note that grows as more voices join', 3, ['ash_road', 'reed_road', 'hill_road'], 'the lantern on the hill'),
    ]
    out = []
    for id_, title, desc, book, factions, note in themes:
        out.append({'id': id_, 'title': title, 'description': desc, 'note': note, 'book': book, 'factions': factions,
                    'status': 'idea', 'audio': None})
    return out


# ---- illustrations file ------------------------------------------------------------------------------
def illustrations_file():
    lines = ['# Picture prompts for the lore books', '',
             'Every picture prompt for books 1 and 2, made by `tools/make_assets.py` from `lore/books/*/illustrations.md`.',
             'Each prompt includes the style guide and the character looks, so it can be pasted into an image generator as it is.', '']
    for b in BOOKS:
        lines += ['## Book %d: %s' % (b['no'], b['title']), '']
        prompts = read_prompts(b['folder'])
        for n in sorted(prompts):
            for pr in prompts[n]:
                lines += ['### Chapter %d: %s' % (n, pr['title']), '', pr['text'], '']
    rel = os.path.join('planning', 'books', 'illustrations.MD')
    os.makedirs(os.path.join(ROOT, 'planning', 'books'), exist_ok=True)
    open(os.path.join(ROOT, rel), 'w', encoding='utf-8').write('\n'.join(lines))
    return rel


# ---- schematics --------------------------------------------------------------------------------------
def wrap(text, width=24):
    words, lines, cur = text.split(), [], ''
    for w_ in words:
        if len(cur) + len(w_) + 1 > width and cur:
            lines.append(cur); cur = w_
        else:
            cur = (cur + ' ' + w_).strip()
    if cur: lines.append(cur)
    return lines


def box(x, y, w, h, title, sub, fill):
    parts = ['<rect x="%d" y="%d" width="%d" height="%d" rx="12" fill="%s" stroke="#2b1a12" stroke-width="2"/>' % (x, y, w, h, fill),
             '<text x="%d" y="%d" text-anchor="middle" font-size="16" font-weight="700" fill="#2b1a12">%s</text>' % (x + w // 2, y + 28, escape(title))]
    for i, line in enumerate(wrap(sub)):
        parts.append('<text x="%d" y="%d" text-anchor="middle" font-size="12.5" fill="#2b1a12">%s</text>' % (x + w // 2, y + 52 + 16 * i, escape(line)))
    return ''.join(parts)


def arrow(x1, y1, x2, y2, dashed=False):
    dash = ' stroke-dasharray="6 5"' if dashed else ''
    return ('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#2b1a12" stroke-width="2"%s marker-end="url(#ah)"/>') % (x1, y1, x2, y2, dash)


def schematic(title, steps, loop_label, file_rel, colours):
    W, H = 1100, 560
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">' % (W, H, W, H),
             '<defs><marker id="ah" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#2b1a12"/></marker></defs>',
             '<rect width="%d" height="%d" fill="#f4e7c4"/>' % (W, H),
             '<text x="30" y="42" font-size="22" font-weight="700" fill="#2b1a12">%s</text>' % escape(title)]
    bw, bh, gap, y0 = 180, 130, 28, 150
    xs = [30 + i * (bw + gap) for i in range(len(steps))]
    for i, (t, s) in enumerate(steps):
        parts.append(box(xs[i], y0, bw, bh, t, s, colours[i % len(colours)]))
        if i < len(steps) - 1:
            parts.append(arrow(xs[i] + bw + 2, y0 + bh // 2, xs[i + 1] - 4, y0 + bh // 2))
    # the living loop: the health check and changes feed back into the bible
    loop_y = y0 + bh + 90
    parts.append('<path d="M %d %d L %d %d L %d %d L %d %d" fill="none" stroke="#b5482f" stroke-width="3" stroke-dasharray="8 6" marker-end="url(#ah)"/>' % (
        xs[-1] + bw // 2, y0 + bh, xs[-1] + bw // 2, loop_y, xs[0] + bw // 2, loop_y, xs[0] + bw // 2, y0 + bh + 6))
    parts.append('<text x="%d" y="%d" text-anchor="middle" font-size="15" font-weight="700" fill="#b5482f">%s</text>' % (W // 2, loop_y - 12, escape(loop_label)))
    parts.append('<text x="30" y="%d" font-size="13" fill="#2b1a12">Made by tools/make_assets.py and tools/world_health.py. Files: %s</text>' % (H - 24, escape(file_rel)))
    parts.append('</svg>')
    return '\n'.join(parts)


def main():
    ill = illustrations_file()   # first: the art list checks that this file exists
    art = art_assets()
    music = music_assets()
    write_json('creative/art/assets.json', {'_about': 'Art assets: prompts, maps, battle maps, animations and diagrams. Status: idea, prompt, draft, final, rejected. Made by tools/make_assets.py (the status and file fields can be edited).', 'assets': art})
    write_json('creative/music/assets.json', {'_about': 'Music themes and motifs, linked to the world bible. Audio comes later; status stays idea until a piece is recorded. Made by tools/make_assets.py.', 'themes': music})
    art_svg = schematic('Art pipeline: from the living world to the pictures',
                        [('World bible', 'world.json: factions, viewpoints, creatures, regions'),
                         ('Style', 'style guide, palette, the eight looks'),
                         ('Picture prompts', 'illustrations.MD, two per chapter'),
                         ('Art assets', 'creative/art/assets.json: status and links'),
                         ('Pages and game', 'lore pages, Settings prompts, world map')],
                        'Each change to the world (the health check) updates the prompts and the assets',
                        'creative/art/assets.json',
                        ['#c9d9a4', '#e8d7a0', '#f0c85a', '#cdb8a0', '#a9c7d6'])
    music_svg = schematic('Music pipeline: from the world to the themes',
                          [('World bible', 'factions and viewpoints, with their motivations'),
                           ('Motifs', 'the tick, the gears, the route themes'),
                           ('Music assets', 'creative/music/assets.json: status and links'),
                           ('Recordings', 'later: synth or recorded, one per theme'),
                           ('Game and lore', 'the menu, each route, the chapter moments')],
                          'When a faction changes, its theme changes a little too',
                          'creative/music/assets.json',
                          ['#c9d9a4', '#e8d7a0', '#f0c85a', '#cdb8a0', '#a9c7d6'])
    os.makedirs(os.path.join(ROOT, 'creative', 'schematics'), exist_ok=True)
    open(os.path.join(ROOT, 'creative', 'schematics', 'art-pipeline.svg'), 'w', encoding='utf-8').write(art_svg)
    open(os.path.join(ROOT, 'creative', 'schematics', 'music-pipeline.svg'), 'w', encoding='utf-8').write(music_svg)
    missing = [a['file'] for a in art if not a['exists']]
    print('art assets %d, music themes %d, prompts file %s' % (len(art), len(music), ill))
    if missing: print('missing files:', ', '.join(missing))


if __name__ == '__main__':
    main()
