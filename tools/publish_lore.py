#!/usr/bin/env python3
"""Publish a lore book's chapters, and keep every published version in an archive.

Internal work (drafts/ and reviews/) stays internal. Publishing copies each chapter's final draft (draft-3) into
lore/books/<book>/published/current/ (what the Lore page and the narration read). The previous current version is
moved into published/archive/vNNN/, so nothing is lost. Each publish adds a line to published/history.md.

Usage:
  python3 tools/publish_lore.py 1 --note "Revised the Pike Lord's counting scene"
  python3 tools/publish_lore.py 2 --note "..."        (add --dry-run to see what would change)
  python3 tools/publish_lore.py 1 --list               (list published versions)
"""
import argparse, datetime, hashlib, os, re, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOKS = {1: 'book-1-the-waking-heart', 2: 'book-2-the-gear-works', 3: 'book-3-the-lanes', 4: 'book-4-the-newcomer'}
CHAPTERS = 10          # books 1 to 3 have ten chapters, and an epilogue is chapter 11 (heading '# Epilogue: ...');
                       # book 4 is a choose-your-own-adventure: one file per page (chapter-01 to chapter-50, heading '# Page N: ...')


def chapter_numbers(no):
    """The chapters this book has final drafts for: 1 to 10, and 11 if it has an epilogue (book 4: its pages)."""
    d = os.path.join(book_dir(no), 'drafts')
    found = sorted(int(m.group(1)) for f in (os.listdir(d) if os.path.isdir(d) else []) for m in [re.match(r'chapter-(\d+)-draft-3\.md$', f)] if m)
    return sorted(set(range(1, CHAPTERS + 1)) | set(found))


def book_dir(no):
    return os.path.join(ROOT, 'lore', 'books', BOOKS[no])


def final_path(no, n):
    return os.path.join(book_dir(no), 'drafts', 'chapter-%02d-draft-3.md' % n)


def current_dir(no):
    return os.path.join(book_dir(no), 'published', 'current')


def sha(path):
    return hashlib.sha1(open(path, 'rb').read()).hexdigest()[:10]


def snapshot(no):
    """Return {chapter number: hash} of what is published right now."""
    d = current_dir(no)
    out = {}
    for f in (os.listdir(d) if os.path.isdir(d) else []):
        m = re.match(r'chapter-(\d+)\.md$', f)
        if m:
            out[int(m.group(1))] = sha(os.path.join(d, f))
    return out


def history(no):
    p = os.path.join(book_dir(no), 'published', 'history.md')
    return open(p, encoding='utf-8').read() if os.path.exists(p) else ''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('book', type=int, choices=sorted(BOOKS))
    ap.add_argument('--note', default='', help='what changed in this publish (shown in the history)')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--list', action='store_true')
    a = ap.parse_args()
    no = a.book

    if a.list:
        print(history(no) or 'No published versions yet.')
        return

    new = {n: final_path(no, n) for n in chapter_numbers(no)}
    missing = [n for n, p in new.items() if not os.path.exists(p)]
    if missing:
        raise SystemExit('No final draft (draft-3) for chapters %s' % missing)
    new_hashes = {n: sha(p) for n, p in new.items()}
    old_hashes = snapshot(no)
    changed = [n for n in new_hashes if old_hashes.get(n) != new_hashes[n]]
    if not changed:
        print('Nothing to publish: book %d is already up to date.' % no)
        return
    print('Book %d: chapters changing: %s' % (no, ', '.join(str(n) for n in changed)))
    if a.dry_run:
        return

    cur = current_dir(no)
    old_version = current_version(no)
    new_version = old_version + 1
    today = datetime.date.today().isoformat()
    if os.path.isdir(cur) and os.listdir(cur):
        # archive the version being replaced, under its own number, so history never disappears
        arch = os.path.join(book_dir(no), 'published', 'archive', 'v%03d' % old_version)
        if os.path.exists(arch):
            shutil.rmtree(arch)
        os.makedirs(os.path.dirname(arch), exist_ok=True)
        shutil.copytree(cur, arch)
    if os.path.isdir(cur):
        shutil.rmtree(cur)
    os.makedirs(cur)
    for n, src in new.items():
        shutil.copyfile(src, os.path.join(cur, 'chapter-%02d.md' % n))
    with open(os.path.join(cur, 'VERSION'), 'w') as f:
        f.write(str(new_version) + '\n')
    note = a.note or 'no note'
    line = '- **v%03d**, %s: %s. Chapters changed: %s.\n' % (new_version, today, note, ', '.join(str(n) for n in changed))
    hist = os.path.join(book_dir(no), 'published', 'history.md')
    head = '' if os.path.exists(hist) else '# Published versions: book %d\n\nEach publish is archived. Older versions are in `archive/`.\n\n' % no
    with open(hist, 'a', encoding='utf-8') as f:
        f.write(head + line)
    print('Published v%03d (%s). Previous versions are kept in published/archive/.' % (new_version, today))


def current_version(no):
    p = os.path.join(current_dir(no), 'VERSION')
    if os.path.exists(p):
        return int(open(p).read().strip())
    return 0


if __name__ == '__main__':
    main()
