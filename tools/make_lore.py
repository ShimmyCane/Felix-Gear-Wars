#!/usr/bin/env python3
"""Build js/lore_data.js for lore.html from the chapter drafts (draft 3) and the narration in audio/lore/.

Run after tools/make_lore_voice.py: python3 tools/make_lore.py
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK = 'book-1-the-waking-heart'
BOOK_TITLE = 'The Keeper of the Wheel'
BOOK_ID = 'book1'
CHAPTERS = 10


def read_chapter(n):
    path = os.path.join(ROOT, 'lore', 'books', BOOK, 'drafts', 'chapter-%02d-draft-3.md' % n)
    lines = open(path, encoding='utf-8').read().split('\n')
    title = re.sub(r'^#\s*Chapter \d+:\s*', '', lines[0]).strip()
    paras = []
    for block in re.split(r'\n\s*\n', '\n'.join(lines[1:])):
        b = block.strip()
        if b and not b.startswith('*Read it aloud'):
            paras.append(b)
    return title, paras


def main():
    chapters = []
    for n in range(1, CHAPTERS + 1):
        title, paras = read_chapter(n)
        audio = 'audio/lore/%s-ch%02d.mp3' % (BOOK_ID, n)
        has_audio = os.path.exists(os.path.join(ROOT, audio))
        chapters.append({'n': n, 'title': title, 'paragraphs': paras, 'audio': audio if has_audio else None})
    data = {'book': BOOK_TITLE, 'bookNo': 1, 'chapters': chapters}
    body = '// Made by tools/make_lore.py from the chapter drafts. Do not edit by hand.\nwindow.FGW_LORE = %s;\n' % json.dumps(data, ensure_ascii=False, indent=1)
    with open(os.path.join(ROOT, 'js', 'lore_data.js'), 'w', encoding='utf-8') as f:
        f.write(body)
    print('chapters', len(chapters), 'with audio', sum(1 for c in chapters if c['audio']))


if __name__ == '__main__':
    main()
