#!/usr/bin/env python3
"""Numbers for the Book 4 review passes (planning/review-passes.md): reading level, sentence length, stock words, content words, joy words.

    python3 -I tools/review_pass.py            # writes lore/books/book-4-the-newcomer/planning/review-metrics.csv and review-metrics.md

Reads published/current (what the Lore page shows). These are signals, not verdicts: a person reads the page and decides.
  grade     Flesch-Kincaid grade level (target 4 to 6 for book 4, 5th grade)
  long      sentences over 30 words (target: none; over 25 is worth a look)
  very      count of the word "very": a signal only, never a target. A person decides whether each use is filler or voice (review-passes.md, pass 3)
  care      words to read for age fit (blood, die, drunk, kiss...), each used as a signal, never as a ban
  joy       words that show playfulness and warmth (laugh, grin, soup, song...)
  epilogue  an ending that is not happy should say why it ended that way ("Why it ended this way:")
"""
import csv, json, os, re, sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
B4 = os.path.join(ROOT, 'lore', 'books', 'book-4-the-newcomer')
PLAN = os.path.join(B4, 'planning')

CARE = {'violence': r'\b(blood|bleed\w*|kill\w*|dead|die[sd]?|dying|death|corpse|bones?|wound\w*|stab\w*|burn\w*|burns|slaughter\w*)\b',
        'alcohol': r'\b(beer|wine|ale|drunk|drunken|tavern|dice|gambl\w*)\b',
        'romance': r'\b(love[sd]?|kiss\w*|marr\w*|wedding|sweetheart|romanc\w*)\b',
        'fear': r'\b(ghost\w*|skeleton\w*|haunt\w*|scream\w*|terrif\w*|dungeon|grave\w*)\b'}
JOY = r'\b(laugh\w*|grin\w*|giggl\w*|smil\w*|song|sing\w*|sang|hum\w*|dance\w*|soup|bread|tea|cake\w*|biscuit\w*|goat|cat|dog|hat|spoon|lantern\w*|bell|honey|pie|pies|joke\w*|silly|cheer\w*)\b'


def syllables(w):
    w = w.lower(); w = re.sub(r'[^a-z]', '', w)
    if not w: return 0
    n = len(re.findall(r'[aeiouy]+', w))
    if w.endswith('e') and not w.endswith('le') and n > 1: n -= 1
    return max(1, n)


def main():
    meta = json.load(open(os.path.join(PLAN, 'story-meta.json'), encoding='utf-8'))['pages']
    titles, kinds = {}, {}
    for line in open(os.path.join(PLAN, 'tree.md'), encoding='utf-8'):
        p = line.split(' | ')
        if len(p) > 3 and p[0].isdigit(): titles[int(p[0])] = p[1]; kinds[int(p[0])] = p[2]
    rows = []
    for n in sorted(titles):
        path = os.path.join(B4, 'published', 'current', 'chapter-%02d.md' % n)
        if not os.path.exists(path): continue
        text = open(path, encoding='utf-8').read().split('\n## Choices')[0]
        body = '\n'.join(text.split('\n')[1:])
        clean = re.sub(r'\*([^*]+)\*', r'\1', body)
        sents = [s.strip() for s in re.split(r'(?<=[.!?])\s+|\n+', clean) if s.strip() and re.search(r'[A-Za-z]', s)]
        words = re.findall(r"[A-Za-z']+", clean)
        if not words or not sents: continue
        syl = sum(syllables(w) for w in words)
        slen = [len(re.findall(r"[A-Za-z']+", s)) for s in sents]
        grade = 0.39 * len(words) / len(sents) + 11.8 * syl / len(words) - 15.59
        low = clean.lower()
        care = {k: len(re.findall(rx, low)) for k, rx in CARE.items()}
        m = meta.get(str(n), {})
        end = kinds[n].startswith('end')
        bucket = m.get('bucket', '') if end else ''
        rows.append(dict(id=n, title=titles[n], kind='end' if end else kinds[n], road=m.get('road', ''), bucket=bucket, words=len(words), sentences=len(sents),
                         avg_sentence=round(len(words) / len(sents), 1), longest=max(slen), long30=sum(1 for x in slen if x > 30), grade=round(grade, 1),
                         very=len(re.findall(r'\bvery\b', low)), exclaim=clean.count('!'), dialogue=len(re.findall(r'"[^"]+"', clean)),
                         sound=len(re.findall(r'^\*[^*]+\*$', body, re.M)), joy=len(re.findall(JOY, low)),
                         care_violence=care['violence'], care_alcohol=care['alcohol'], care_romance=care['romance'], care_fear=care['fear'],
                         epilogue=('yes' if 'Why it ended this way' in text else ('needed' if bucket in ('B', 'C') and not m.get('arc') else ''))))
    out = os.path.join(PLAN, 'review-metrics.csv')
    with open(out, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    def mean(k, rs): return sum(r[k] for r in rs) / float(len(rs)) if rs else 0
    tw = sum(r['words'] for r in rows)
    lines = ['# Book 4: review metrics (made by tools/review_pass.py)', '', 'Signals for the five review passes, from the published text (%d pages, %d words).' % (len(rows), tw), '',
             '## Reading level and length', '', '| Group | Pages | Avg words | Avg sentence | Reading grade | Pages over grade 6 | Sentences over 30 words | "very" per 1,000 words |', '|---|---|---|---|---|---|---|---|']
    groups = [('All pages', rows), ('Story pages', [r for r in rows if r['kind'] != 'end']), ('Endings', [r for r in rows if r['kind'] == 'end'])]
    for b, nm in [('A', 'Ending A (happy)'), ('B', 'Ending B (somewhat happy)'), ('C', 'Ending C (serious)'), ('D', 'Ending D (special)')]:
        groups.append((nm, [r for r in rows if r['bucket'] == b]))
    for nm, rs in groups:
        if not rs: continue
        wsum = sum(r['words'] for r in rs)
        lines.append('| %s | %d | %.0f | %.1f | %.1f | %d | %d | %.1f |' % (nm, len(rs), mean('words', rs), mean('avg_sentence', rs), mean('grade', rs), sum(1 for r in rs if r['grade'] > 6),
                                                                      sum(r['long30'] for r in rs), 1000.0 * sum(r['very'] for r in rs) / wsum))
    lines += ['', '## Pages to read first (highest reading grade)', '', '| Page | Title | Grade | Avg sentence | Longest sentence |', '|---|---|---|---|---|']
    for r in sorted(rows, key=lambda r: -r['grade'])[:15]:
        lines.append('| %d | %s | %.1f | %.1f | %d |' % (r['id'], r['title'], r['grade'], r['avg_sentence'], r['longest']))
    lines += ['', '## Content words to read for age fit', '', '| Signal | Pages that use it | Total uses | Most in one page |', '|---|---|---|---|']
    for k in ('violence', 'alcohol', 'romance', 'fear'):
        used = [r for r in rows if r['care_' + k]]
        top = max(rows, key=lambda r: r['care_' + k])
        lines.append('| %s | %d | %d | page %d (%d) |' % (k, len(used), sum(r['care_' + k] for r in rows), top['id'], top['care_' + k]))
    for k, nm in (('violence', 'violence'), ('alcohol', 'alcohol and gambling'), ('romance', 'romance'), ('fear', 'fear')):
        top = sorted(rows, key=lambda r: -r['care_' + k])[:6]
        lines.append('')
        lines.append('Highest for %s: %s.' % (nm, ', '.join('%d %s (%d)' % (r['id'], r['title'], r['care_' + k]) for r in top if r['care_' + k])))
    lines += ['', '## Playfulness and warmth', '', '| Group | Joy words per page | Sound cues per page | Exclamation marks per page | Dialogue lines per page |', '|---|---|---|---|---|']
    for nm, rs in groups[:3]:
        lines.append('| %s | %.1f | %.2f | %.2f | %.1f |' % (nm, mean('joy', rs), mean('sound', rs), mean('exclaim', rs), mean('dialogue', rs)))
    flat = [r for r in rows if r['joy'] == 0 and r['sound'] == 0 and r['exclaim'] == 0]
    lines += ['', '%d pages have no joy word, no sound cue and no exclamation mark at all. Read these first for pass 5.' % len(flat), '']
    need = [r for r in rows if r['epilogue'] == 'needed']
    lines += ['## Endings that are not happy', '', '%d have a "Why it ended this way" epilogue; %d still need one%s.' % (sum(1 for r in rows if r['epilogue'] == 'yes'), len(need),
              (': ' + ', '.join(str(r['id']) for r in need)) if need else ''), '']
    open(os.path.join(PLAN, 'review-metrics.md'), 'w', encoding='utf-8').write('\n'.join(lines))
    print('wrote review-metrics.csv and review-metrics.md;', len(rows), 'pages')


main()
