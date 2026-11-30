#!/usr/bin/env python3
"""Which narration needs recording again? No voice model needed.

    python3 -I tools/audio_status.py          # a summary, and the commands to run
    python3 -I tools/audio_status.py --list   # also every clip that is missing or out of date

Lore chapters (tools/make_lore_voice.py) are out of date when their text, cast, speaker fixes or the tool's settings changed.
Story cards (tools/make_voice.py) are out of date when their words, voice, speed or accent changed.
A chapter whose recording is out of date still plays, but the Lore page falls back to guessing where each paragraph starts
(tools/make_lore.py only uses a timing file that matches the text).
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import voice_lib as V  # noqa: E402
import make_lore_voice as L  # noqa: E402
import make_voice as C  # noqa: E402

ROOT = V.ROOT


def lore(cast_all):
    out = {}
    for book, (folder, _) in L.BOOKS.items():
        cur = os.path.join(ROOT, 'lore', 'books', folder, 'published', 'current')
        chs = sorted(int(m.group(1)) for f in (os.listdir(cur) if os.path.isdir(cur) else []) for m in [re.match(r'chapter-(\d+)\.md$', f)] if m)
        if chs:
            out[book] = {n: L.chapter_status(book, n, cast_all) for n in chs}
    return out


def cards(cast_all):
    nar = cast_all['cards']['narrator']
    manifest = C.load_manifest()
    out = {}
    for lid, st in C.load_stories().items():
        for tier, key in C.TIERS:
            e = manifest.get(lid, {}).get(tier)
            if not e or not os.path.exists(os.path.join(ROOT, e['src'])):
                out[(lid, tier)] = 'missing'
            else:
                out[(lid, tier)] = 'ok' if e.get('hash') == C.clip_hash(nar['voice'], nar['speed'], V.respell(st[key], cast_all)) else 'stale'
    return out


def main():
    show = '--list' in sys.argv
    cast_all = V.load_cast()
    todo = []
    for book, st in lore(cast_all).items():
        bad = [n for n, s in st.items() if s != 'ok']
        print('Lore book %d: %d of %d chapters up to date' % (book, len(st) - len(bad), len(st)))
        if show:
            for n in bad:
                print('   chapter %02d: %s' % (n, st[n]))
        if bad:
            todo.append('python3 -I tools/make_lore_voice.py --model <dir> --book %d %s' % (book, ' '.join(str(n) for n in bad) if len(bad) < len(st) else ''))
    cs = cards(cast_all)
    bad = sorted(k for k, s in cs.items() if s != 'ok')
    print('Story cards: %d of %d clips up to date' % (len(cs) - len(bad), len(cs)))
    if show:
        for lid, tier in bad:
            print('   %s %s: %s' % (lid, tier, cs[(lid, tier)]))
    if bad:
        todo.append('python3 -I tools/make_voice.py --model <dir>')
    if todo:
        todo.append('python3 tools/make_lore.py')
        print('\nTo bring them up to date (setup in the header of tools/make_voice.py):')
        for t in todo:
            print('  ' + t.strip())
    else:
        print('All narration is up to date.')


if __name__ == '__main__':
    main()
