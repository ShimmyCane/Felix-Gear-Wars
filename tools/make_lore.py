#!/usr/bin/env python3
"""Build js/lore_data.js for lore.html from the published chapters (published/current) and the narration in audio/lore/.

Run after tools/make_lore_voice.py: python3 tools/make_lore.py
Each chapter with a recording also gets its timing (audio/lore/<book>-chNN.json): when each paragraph is read, and the sound cues.
"""
import json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lore_cyoa

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOKS = [
    dict(no=1, folder='book-1-the-waking-heart', id='book1', title='The Keeper of the Wheel'),
    dict(no=2, folder='book-2-the-gear-works', id='book2', title='The Long Road'),
    dict(no=3, folder='book-3-the-lanes', id='book3', title='The Lanes'),
    dict(no=4, folder='book-4-the-newcomer', id='book4', title='The Newcomer', cyoa=True),   # one page per file, choices at the end
]
CHAPTERS = 10
try:
    META = json.load(open(os.path.join(ROOT, 'lore', 'books', 'book-4-the-newcomer', 'planning', 'story-meta.json'), encoding='utf-8'))['pages']
except (OSError, ValueError):
    META = {}


def read_chapter(folder, n):
    path = os.path.join(ROOT, 'lore', 'books', folder, 'published', 'current', 'chapter-%02d.md' % n)
    text, _, choices = open(path, encoding='utf-8').read().partition('\n## Choices')   # book 4: the choices are buttons
    lines = text.split('\n')
    epilogue = bool(re.match(r'^#\s*Epilogue\b', lines[0]))
    title = re.sub(r'^#\s*(Chapter \d+|Page \d+|Epilogue):\s*', '', lines[0]).strip()
    paras = []
    for block in re.split(r'\n\s*\n', '\n'.join(lines[1:])):
        b = block.strip()
        if b and not b.startswith('*Read it aloud') and not set(b) <= set('-*_ '):
            paras.append(b)
    return title, paras, epilogue, [lore_cyoa.parse_choice(l[2:]) for l in choices.split('\n') if l.startswith('- ')]


def read_intent(folder):
    """The chapter intent for the editing mode on lore.html: the Start, Middle and End lines of each chapter in
    lore/books/<folder>/beats.md, as short lines (for example 'Start: Oda is poorly ...'). Chapters with no outline get none."""
    path = os.path.join(ROOT, 'lore', 'books', folder, 'beats.md')
    if not os.path.exists(path):
        return {}
    text = open(path, encoding='utf-8').read()
    out = {}
    for m in re.finditer(r'^## (\d+)\. [^\n]*\n(.*?)(?=^## |\Z)', text, re.S | re.M):
        lines = []
        for l in m.group(2).split('\n'):
            mm = re.match(r'^- \*\*(Start|Middle|End):\*\*\s*(.+)$', l.strip())
            if mm:
                lines.append(mm.group(1) + ': ' + mm.group(2).strip())
        if lines:
            out[int(m.group(1))] = lines
    return out


def read_prompts(folder):
    """Image prompts per chapter from lore/books/<folder>/illustrations.md.
    [style guide] and [character sheet: ...] are replaced by the full text, so each prompt can be pasted as it is."""
    path = os.path.join(ROOT, 'lore', 'books', folder, 'illustrations.md')
    if not os.path.exists(path):
        return {}
    text = open(path, encoding='utf-8').read()
    style = re.search(r'## Style guide[^\n]*\n(.*?)\n\n', text, re.S)
    sheet = re.search(r'## Character sheet[^\n]*\n(.*?)\n\n', text, re.S)
    style_text = ' '.join(style.group(1).split()) if style else ''
    sheet_text = ' '.join(l.strip()[2:] if l.strip().startswith('- ') else l.strip() for l in sheet.group(1).split('\n') if l.strip()) if sheet else ''
    sheet_text = sheet_text.replace('**', '')
    out = {}
    for m in re.finditer(r'^## (\d+)\. (.+?)\n+(.*?)\*\*Prompt:\*\*\s*(.+?)(?=\n\s*\n|\Z)', text, re.S | re.M):
        n, title, _, prompt = int(m.group(1)), m.group(2).strip(), m.group(3), ' '.join(m.group(4).split())
        prompt = re.sub(r'\[style guide\]\s*', style_text + ' ', prompt)
        prompt = re.sub(r'\[character sheet:[^\]]*\]\s*', 'Characters (keep the same looks): ' + sheet_text + ' ', prompt)
        out.setdefault(n, []).append({'title': title, 'text': prompt.strip()})
    return out


def main():
    books = []
    for b in BOOKS:
        if not os.path.exists(os.path.join(ROOT, 'lore', 'books', b['folder'], 'published', 'current', 'chapter-01.md')):
            continue                            # a book shows on the page once it is published
        chapters = []
        prompts = read_prompts(b['folder'])
        intents = read_intent(b['folder'])
        tree = lore_cyoa.tree_pages() if b.get('cyoa') and os.path.exists(lore_cyoa.TREE) else {}   # book 4: each page's kind and status
        cur = os.path.join(ROOT, 'lore', 'books', b['folder'], 'published', 'current')
        for n in sorted(int(m.group(1)) for f in os.listdir(cur) for m in [re.match(r'chapter-(\d+)\.md$', f)] if m):
            title, paras, epilogue, choices = read_chapter(b['folder'], n)
            audio = 'audio/lore/%s-ch%02d.mp3' % (b['id'], n)
            has_audio = os.path.exists(os.path.join(ROOT, audio))
            timing = None                       # from tools/make_lore_voice.py: paragraph times, sound cues
            tpath = os.path.join(ROOT, audio[:-4] + '.json')
            if has_audio and os.path.exists(tpath):
                tj = json.load(open(tpath))
                if len(tj.get('paras', [])) == len(paras):      # an old recording of different text keeps the estimate
                    timing = {'paras': tj['paras'], 'cues': tj.get('cues', []), 'duration': tj.get('duration')}
            ch = {'n': n, 'title': title, 'epilogue': epilogue, 'paragraphs': paras, 'audio': audio if has_audio else None, 'timing': timing, 'prompts': prompts.get(n, []), 'intent': intents.get(n, [])}
            if b.get('cyoa'):
                tp = tree.get(n, {})
                ch['kind'] = tp.get('kind') or ('end' if not choices else ('knot' if title.startswith('Knot') else 'page'))
                ch['status'] = tp.get('status', 'draft')        # blank, sketch, outline, draft or polished (tools/cyoa STATUSES)
                if ch['status'] == 'blank':
                    ch['kind'] = 'end:blank'                     # not written yet: the reader can only go back
                ch['choices'] = [{'to': c['target'], 'text': c['text'], 'needs': c['needs'], 'effects': c['effects']} for c in choices]
                mm = META.get(str(n), {})                       # version 2 tags: the ending's bucket, arc and a one-line hint for the "go back" button
                if mm.get('hint'):
                    ch['hint'] = mm['hint']
                if mm.get('arc') or mm.get('bucket') == 'D':
                    ch['special'] = mm.get('arc') or 'special'
            chapters.append(ch)
        vfile = os.path.join(ROOT, 'lore', 'books', b['folder'], 'published', 'current', 'VERSION')
        version = int(open(vfile).read().strip()) if os.path.exists(vfile) else 0
        book = {'no': b['no'], 'title': b['title'], 'version': version, 'chapters': chapters}
        if b.get('cyoa'):                       # the reader's character sheet: where it starts, and the early endings
            tcfg = json.load(open(lore_cyoa.CONFIG, encoding='utf-8')) if os.path.exists(lore_cyoa.CONFIG) else {}
            book['cyoa'] = {'start': lore_cyoa.START, 'stats': lore_cyoa.STATS, 'skills': lore_cyoa.SKILLS, 'cap': lore_cyoa.CAP,
                            'start_points': tcfg.get('start_points'), 'start_max': tcfg.get('start_max', 5), 'item_bonus': tcfg.get('item_bonus', {}),
                            'early': sorted(n for n, p in tree.items() if p['kind'] in ('end:early', 'end:trap')) or sorted(lore_cyoa.EARLY)}
        books.append(book)
    data = {'books': books}
    body = '// Made by tools/make_lore.py from the chapter drafts. Do not edit by hand.\nwindow.FGW_LORE = %s;\n' % json.dumps(data, ensure_ascii=False, indent=1)
    with open(os.path.join(ROOT, 'js', 'lore_data.js'), 'w', encoding='utf-8') as f:
        f.write(body)
    print('books', len(books), 'chapters', [sum(1 for c in b['chapters'] if c['audio']) for b in books], 'with audio')


if __name__ == '__main__':
    main()
