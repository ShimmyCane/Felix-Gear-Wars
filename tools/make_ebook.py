#!/usr/bin/env python3
"""Make an EPUB 3 ebook of each lore book (1-4), from the published text.

Reads lore/books/<book>/published/current/chapter-NN.md and writes ebook/<book>.epub.
Book 4 is a choose-your-own-adventure: each page is a file, and its choices become links to the
pages they lead to. The lines a reader does not see (read-aloud notes, effects) are left out.
No dependencies beyond the Python standard library.

Run:  python3 tools/make_ebook.py            (all four books)
      python3 tools/make_ebook.py 4          (one book)
"""
import glob, html, os, re, sys, uuid, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOKS = {
    1: ('book-1-the-waking-heart', 'The Waking Heart'),
    2: ('book-2-the-gear-works', 'The Gear Works'),
    3: ('book-3-the-lanes', 'The Lanes'),
    4: ('book-4-the-newcomer', 'The Newcomer'),
}
OUT_DIR = os.path.join(ROOT, 'ebook')

CONTAINER = ('<?xml version="1.0" encoding="UTF-8"?>\n'
             '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
             '<rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>'
             '</rootfiles></container>')

CSS = ('body{font-family:Georgia,serif;line-height:1.5;margin:1em;}'
       'h1{font-size:1.6em;margin:0.4em 0 0.8em;}h2{font-size:1.2em;margin-top:1.2em;}'
       'hr{border:0;border-top:1px solid #999;margin:1.5em 0;}'
       'ul.choices{list-style:none;padding:0;}ul.choices li{margin:0.5em 0;}'
       '.sound{font-style:italic;}')


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'\*(.+?)\*', r'<em>\1</em>', s)
    return s


def parse(path):
    """-> (title, [html blocks], [(target page number, label)])"""
    raw = open(path, encoding='utf-8').read()
    body, _, choices_part = raw.partition('\n## Choices')
    lines = body.split('\n')
    title = re.sub(r'^#\s*', '', lines[0]).strip()
    blocks = []
    for block in re.split(r'\n\s*\n', '\n'.join(lines[1:])):
        b = block.strip()
        if not b or b.startswith('*Read it aloud'):
            continue
        if re.fullmatch(r'-{3,}|\*{3,}|_{3,}', b):
            blocks.append('<hr/>')
            continue
        if b.startswith('## '):
            blocks.append('<h2>%s</h2>' % inline(b[3:].strip()))
            continue
        blocks.append('<p>%s</p>' % inline(' '.join(b.split('\n')).strip()))
    choices = []
    for m in re.finditer(r'^- \[(\d+)\] (.+?)(?: \{[^}]*\})?$', choices_part, re.M):
        choices.append((int(m.group(1)), m.group(2).strip()))
    return title, blocks, choices


def xhtml(title, inner):
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<!DOCTYPE html>\n'
            '<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="en">\n'
            '<head><meta charset="utf-8"/><title>%s</title>'
            '<link rel="stylesheet" type="text/css" href="style.css"/></head>\n'
            '<body>\n%s\n</body></html>\n') % (html.escape(title, quote=False), inner)


def build(num):
    folder, book_title = BOOKS[num]
    src = os.path.join(ROOT, 'lore', 'books', folder, 'published', 'current')
    files = sorted(glob.glob(os.path.join(src, 'chapter-*.md')))
    if not files:
        raise SystemExit('no published chapters in %s' % src)
    version = open(os.path.join(src, 'VERSION')).read().strip() if os.path.exists(os.path.join(src, 'VERSION')) else '1'
    is_cyoa = num == 4
    items = []  # (id, file name, title)
    pages = {}
    for f in files:
        n = int(re.search(r'chapter-(\d+)\.md', f).group(1))
        title, blocks, choices = parse(f)
        if is_cyoa:
            pages[n] = (title, blocks, choices)
        else:
            pages[n] = (title, blocks, [])
    chapter_numbers = sorted(pages)
    valid = set(chapter_numbers)
    manifest, spine, nav = [], [], []
    for n in chapter_numbers:
        title, blocks, choices = pages[n]
        fname = 'c%03d.xhtml' % n
        inner = '<h1>%s</h1>\n%s' % (inline(title), '\n'.join(blocks))
        if choices:
            lis = []
            for target, label in choices:
                text = inline(label)
                if target in valid:
                    lis.append('<li><a href="c%03d.xhtml">%s</a></li>' % (target, text))
                else:
                    lis.append('<li>%s</li>' % text)
            inner += '\n<h2>What do you do?</h2>\n<ul class="choices">\n%s\n</ul>' % '\n'.join(lis)
        items.append(('c%03d' % n, fname, title, xhtml(title, inner)))
        nav.append((fname, title))
    ident = 'urn:uuid:%s' % uuid.uuid5(uuid.NAMESPACE_URL, 'felix-gear-wars/' + folder)
    opf_items = ['<item id="css" href="style.css" media-type="text/css"/>',
                 '<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>']
    opf_spine = []
    for iid, fname, title, _ in items:
        opf_items.append('<item id="%s" href="%s" media-type="application/xhtml+xml"/>' % (iid, fname))
        opf_spine.append('<itemref idref="%s"/>' % iid)
    opf = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid">\n'
           '<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">'
           '<dc:identifier id="bookid">%s</dc:identifier>'
           '<dc:title>Felix Gear Wars: Book %d, %s</dc:title>'
           '<dc:language>en</dc:language><dc:creator>Felix Gear Wars</dc:creator>'
           '<meta property="dcterms:modified">2026-12-12T00:00:00Z</meta>'
           '<meta name="version" content="%s"/>'
           '</metadata>\n<manifest>\n%s\n</manifest>\n<spine>\n%s\n</spine>\n</package>\n') % (
        ident, num, html.escape(book_title, quote=False), html.escape(version), '\n'.join(opf_items), '\n'.join(opf_spine))
    toc_lis = '\n'.join('<li><a href="%s">%s</a></li>' % (f, html.escape(t, quote=False)) for f, t in nav)
    nav_xhtml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                 '<!DOCTYPE html>\n<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en">\n'
                 '<head><meta charset="utf-8"/><title>Contents</title></head><body>\n'
                 '<nav epub:type="toc" id="toc"><h1>%s</h1><ol>\n%s\n</ol></nav>\n</body></html>\n') % (
        html.escape(book_title, quote=False), toc_lis)
    os.makedirs(OUT_DIR, exist_ok=True)
    out = os.path.join(OUT_DIR, '%s.epub' % folder)
    with zipfile.ZipFile(out, 'w') as z:
        z.writestr(zipfile.ZipInfo('mimetype'), 'application/epub+zip', compress_type=zipfile.ZIP_STORED)
        z.writestr('META-INF/container.xml', CONTAINER, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr('OEBPS/content.opf', opf, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr('OEBPS/nav.xhtml', nav_xhtml, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr('OEBPS/style.css', CSS, compress_type=zipfile.ZIP_DEFLATED)
        for _, fname, _, body in items:
            z.writestr('OEBPS/' + fname, body, compress_type=zipfile.ZIP_DEFLATED)
    print('wrote %s: %d files, version %s' % (os.path.relpath(out, ROOT), len(items), version))
    return out


if __name__ == '__main__':
    nums = [int(a) for a in sys.argv[1:]] or sorted(BOOKS)
    for n in nums:
        build(n)
