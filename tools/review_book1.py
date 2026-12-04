#!/usr/bin/env python3
"""Book 1 editing review: the numbers and checks for the passes in
lore/books/book-1-the-waking-heart/planning/review-passes.md.

    python3 -I tools/review_book1.py                  # the revision (planning/revision-1)
    python3 -I tools/review_book1.py --dir published/current   # the live text

Checks, per chapter:
  words     word count against the target (200 to 450; chapter 10, the climax, 200 to 650; the epilogue 400 to 550)
  long      narration sentences over 30 words (a signal: read the page aloud)
  very      the word "very" (a signal only, never a target: a person judges each use)
Checks, per word (planning/word-schedule.json, from word-spine.md):
  taught    the word appears in the chapter where it is explained
  callback  each listed chapter brings the word back, inside its window
Writes planning/review-metrics.csv in the book's planning folder.
Signals only. A person reads the page and decides.
"""
import argparse, csv, glob, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BOOK = os.path.join(ROOT, 'lore', 'books', 'book-1-the-waking-heart')
PLAN = os.path.join(BOOK, 'planning')
SCHEDULE = os.path.join(PLAN, 'word-schedule.json')


def chapter_files(folder):
    files = sorted(glob.glob(os.path.join(folder, 'chapter-*.md')))
    return [(int(re.search(r'chapter-(\d+)', f).group(1)), f) for f in files]


def narration(text):
    """Body text only: no headings, no the 'Read it aloud' note."""
    body = re.sub(r'^#.*$', '', text, flags=re.M)
    body = re.sub(r'^\*Read it aloud.*$', '', body, flags=re.M)
    return body


def sentences(body):
    for para in body.split('\n'):
        for s in re.split(r'(?<=[.!?])\s+', para):
            if re.search(r'[A-Za-z]', s):
                yield s


def words(s):
    return re.findall(r"[A-Za-z’']+", s)


def form_pattern(word):
    # the word and its common endings: shush, shushed, shushing, scowls
    return re.compile(r'\b' + re.escape(word) + r'(?:s|es|ed|ing|er)?\b', re.I)


def check_chapter(num, text):
    body = narration(text)
    n_words = sum(len(words(s)) for s in sentences(body))
    long_sentences = [s for s in sentences(body) if len(words(s)) > 30]
    very = len(re.findall(r'\bvery\b', body, flags=re.I))
    target = (400, 550) if num == 11 else (200, 650) if num == 10 else (200, 450)
    if n_words < target[0]:
        status = 'short'
    elif n_words > target[1]:
        status = 'long'
    else:
        status = 'in target'
    return {'chapter': num, 'words': n_words, 'target': status,
            'long': len(long_sentences), 'very': very,
            'long_examples': [s[:80] for s in long_sentences[:3]]}


def check_words(chapters_text, schedule):
    rows, problems = [], []
    for entry in schedule['words']:
        w, taught, cbs = entry['word'], entry['taught'], entry['callbacks']
        pat = form_pattern(w)

        def has(n):
            return n in chapters_text and bool(pat.search(chapters_text[n]))

        row = {'word': w, 'taught': taught, 'taught_ok': has(taught),
               'callbacks': cbs, 'callbacks_ok': []}
        if not row['taught_ok']:
            problems.append(f'{w}: not found in chapter {taught} (taught)')
        for i, cb in enumerate(cbs):
            lo, hi = (taught + 1, taught + 2) if i == 0 else (taught + 3, taught + 7)
            if entry.get('late') and i == 1:
                lo, hi = taught + 1, 11  # taught too late for the full window
            inside = lo <= cb <= hi
            ok = inside and has(cb)
            row['callbacks_ok'].append(ok)
            if not inside:
                problems.append(f'{w}: callback {i + 1} at ch {cb} is outside ch {lo}-{hi}')
            elif not has(cb):
                problems.append(f'{w}: callback {i + 1} missing from ch {cb}')
        rows.append(row)
    return rows, problems


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--dir', default=os.path.join(PLAN, 'revision-1'),
                    help='folder of chapter-NN.md files (default: planning/revision-1)')
    args = ap.parse_args()
    folder = args.dir if os.path.isabs(args.dir) else os.path.join(BOOK, args.dir)

    files = chapter_files(folder)
    if not files:
        raise SystemExit(f'no chapter-NN.md files in {folder}')
    texts = {n: open(f, encoding='utf-8').read() for n, f in files}
    schedule = json.load(open(SCHEDULE, encoding='utf-8'))

    chapter_rows = [check_chapter(n, texts[n]) for n in sorted(texts)]
    word_rows, problems = check_words(texts, schedule)

    print(f'Book 1 review: {os.path.relpath(folder, ROOT)}\n')
    print(f"{'ch':>3} {'words':>6} {'target':>9} {'long':>5} {'very':>5}")
    for r in chapter_rows:
        print(f"{r['chapter']:>3} {r['words']:>6} {r['target']:>9} {r['long']:>5} {r['very']:>5}")
        for ex in r['long_examples']:
            print(f'      long: {ex}...')
    total_w = sum(r['words'] for r in chapter_rows)
    total_v = sum(r['very'] for r in chapter_rows)
    print(f"\nTotal {total_w} words; 'very' {total_v} (signal only, about {total_v * 1000 / total_w:.1f} per 1,000)")

    print(f"\nWord spine: {len(word_rows)} words")
    for r in word_rows:
        cb = ', '.join(f"{c}{'' if ok else ' (!)'}" for c, ok in zip(r['callbacks'], r['callbacks_ok'])) or 'none (book ends)'
        mark = '' if r['taught_ok'] else '  (!) not found in taught chapter'
        print(f"  {r['word']:<6} taught ch {r['taught']}{mark}; callbacks: {cb}")
    if problems:
        print('\nProblems:')
        for p in problems:
            print('  -', p)
    else:
        print('\nNo word-spine problems.')

    label = re.sub(r'[^A-Za-z0-9]+', '-', os.path.relpath(folder, BOOK)).strip('-')
    out = os.path.join(PLAN, f'review-metrics-{label}.csv')
    with open(out, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['chapter', 'words', 'target', 'long_sentences', 'very'])
        for r in chapter_rows:
            w.writerow([r['chapter'], r['words'], r['target'], r['long'], r['very']])
    print(f'\nWrote {os.path.relpath(out, ROOT)}')


if __name__ == '__main__':
    main()
