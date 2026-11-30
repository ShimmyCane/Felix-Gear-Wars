#!/usr/bin/env python3
"""Build js/lore_data.js for lore.html from the published chapters (published/current) and the narration in audio/lore/.

Run after tools/make_lore_voice.py: python3 tools/make_lore.py
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOKS = [
    dict(no=1, folder='book-1-the-waking-heart', id='book1', title='The Keeper of the Wheel'),
    dict(no=2, folder='book-2-the-gear-works', id='book2', title='The Long Road'),
]
CHAPTERS = 10


def read_chapter(folder, n):
    path = os.path.join(ROOT, 'lore', 'books', folder, 'published', 'current', 'chapter-%02d.md' % n)
    lines = open(path, encoding='utf-8').read().split('\n')
    title = re.sub(r'^#\s*Chapter \d+:\s*', '', lines[0]).strip()
    paras = []
    for block in re.split(r'\n\s*\n', '\n'.join(lines[1:])):
        b = block.strip()
        if b and not b.startswith('*Read it aloud') and not set(b) <= set('-*_ '):
            paras.append(b)
    return title, paras


def main():
    books = []
    for b in BOOKS:
        chapters = []
        for n in range(1, CHAPTERS + 1):
            title, paras = read_chapter(b['folder'], n)
            audio = 'audio/lore/%s-ch%02d.mp3' % (b['id'], n)
            has_audio = os.path.exists(os.path.join(ROOT, audio))
            chapters.append({'n': n, 'title': title, 'paragraphs': paras, 'audio': audio if has_audio else None})
        vfile = os.path.join(ROOT, 'lore', 'books', b['folder'], 'published', 'current', 'VERSION')
        version = int(open(vfile).read().strip()) if os.path.exists(vfile) else 0
        books.append({'no': b['no'], 'title': b['title'], 'version': version, 'chapters': chapters})
    data = {'books': books}
    body = '// Made by tools/make_lore.py from the chapter drafts. Do not edit by hand.\nwindow.FGW_LORE = %s;\n' % json.dumps(data, ensure_ascii=False, indent=1)
    with open(os.path.join(ROOT, 'js', 'lore_data.js'), 'w', encoding='utf-8') as f:
        f.write(body)
    print('books', len(books), 'chapters', [sum(1 for c in b['chapters'] if c['audio']) for b in books], 'with audio')


if __name__ == '__main__':
    main()
