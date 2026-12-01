#!/usr/bin/env python3
"""Lore continuity check: catches the kinds of mistakes the book reviews missed (see research/lessons_opus.md).

    python3 tools/lore_check.py            # all checks; exit code 1 if there is an error
    python3 tools/lore_check.py --quiet    # errors only, no warnings
    (--before-publish: drafts that differ from the published copy are expected, not an error; tools/lore.py publish uses it)

Errors (fix before publishing or recording):
  pronouns     A story card, plan or cast line about one character uses the wrong pronoun for them
               (pronouns come from tools/lore_voices.json: he, she, they).
  retired      A name or place that was changed still appears (RETIRED below).
  unpublished  A chapter's final draft (draft-3) differs from the published copy: run tools/publish_lore.py.
  speakers     A speaker fix in lore/books/<book>/speakers.json no longer matches any line (the text changed under it),
               or names someone who is not in the cast.
Warnings (read them, they may be fine):
  repeats      A phrase used many times in one book ("nobody has ever").
  night/day    A paragraph that mixes night words (stars, moon, midnight) with daylight words (morning sun, blue sky).
  guesses      Lines whose speaker the narration tool guesses from turn order or from who the paragraph is about.
"""
import glob, json, os, re, subprocess, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

BOOKS = {1: 'book-1-the-waking-heart', 2: 'book-2-the-gear-works', 3: 'book-3-the-lanes', 4: 'book-4-the-newcomer'}
# Names that were changed. Old drafts, archives and reviews keep them on purpose and are not checked.
RETIRED = {
    'Wren': 'the book 3 archer is Ada now (Wend and Wren sounded alike)',
    'Battlemage Gate': 'the last gate of book 3 is the Rust Gate (the Keep is the Works\' home)',
    'the boy with the wheel': 'Ivo is they/them',
    'Harl': 'Shadow Harl is Shadow Lisk now (Hal and Harl sounded alike)',
    'Osk': 'Osk the Gatekeeper is Mott now (Osk and Osric sounded alike)',
}
# Files that are the current truth (checked for retired names and pronouns)
LIVE = ['lore/cast.md', 'lore/outline.md', 'lore/books/*/bible.md', 'lore/books/*/arc.md', 'lore/books/*/beats.md',
        'lore/books/*/published/current/*.md']
PLAN = ['lore/cast.md', 'lore/books/*/bible.md', 'lore/books/*/arc.md', 'lore/books/*/beats.md']
WRONG = {'he': r'\b(she|her|hers|herself)\b', 'she': r'\b(he|him|his|himself)\b',
         'they': r'\b(he|him|his|himself|she|her|hers|herself)\b'}
NIGHT = r'\b(stars?|moon|midnight|night sky)\b'
DAY = r'\b(morning sun|blue sky|sky grew clear and blue|evening sun|noon sun|sunshine)\b'
REPEAT_MIN = 5                        # a 4-word phrase used this often in one book is reported


def files(patterns):
    out = []
    for p in patterns:
        out += sorted(glob.glob(os.path.join(ROOT, p)))
    return out


def rel(p):
    return os.path.relpath(p, ROOT)


def people():
    """{name or alias: (cast name, pronoun)} for every book, from tools/lore_voices.json."""
    cast = json.load(open(os.path.join(HERE, 'lore_voices.json'), encoding='utf-8'))
    out = {}
    for b in cast['books'].values():
        for name, c in b['cast'].items():
            for n in [name] + c.get('aliases', []):
                if c.get('pron') in WRONG and not n.startswith('the '):
                    out[n] = (name, c['pron'])
    return out


def mentioned(text, ppl):
    """Distinct cast members named in text (longest names first, so 'Captain Ring' is not also 'Ring')."""
    found, used = set(), []
    for n in sorted(ppl, key=len, reverse=True):
        for m in re.finditer(r'(?<![\w])' + re.escape(n) + r'(?![\w])', text):
            if not any(a <= m.start() < b for a, b in used):
                used.append((m.start(), m.end())); found.add(ppl[n])
    return found


# Capitalised words that are places or things, not people (so they do not hide a wrong pronoun)
THINGS = set('''Horde Heart Works Keep Wood Rust Gear Gears Cogsworth Meadow Marsh Pines Crossing Bronze Hall Throne Gate Tower Stars
Whistling Brass Hills Plain Pass Mountain Wall Lanes Tobin's Mara's Book Chapter Golden Fog Path Bell Road Keeper's Battlemage
Arc Start Middle End Moral Game Hook Plant Payoff Strike Hold Break Keep Spears Fire Stones Fighters Arrows Magic Melt Flank Turn Bring Stack Hit Use Build Choose'''.split())
PERSON_NOUN = r'\b(king|lord|captain|baron|wizard|witch|thief|spearman|boy|girl|man|woman|keeper|warden|gatekeeper)\b'


def other_people(text, name_words):
    """Capitalised words that could be another person (not sentence starts, not places or things, not the character)."""
    out = []
    for m in re.finditer(r'(?<![.!?:"]\s)(?<!^)\b([A-Z][a-z\']+)\b', text):
        w = m.group(1)
        if w not in THINGS and w not in name_words and w not in ('I', 'He', 'She', 'They', 'His', 'Her'):
            out.append(w)
    return out


def check_pronouns(ppl, report):
    """A story card, or a line of a plan, that is about exactly one character: a wrong pronoun for them is an error.
    Cards: anywhere in the card, if nobody else could be meant. Plan lines: after the character's name, if nobody else
    is named or described in between."""
    js = ("require(process.argv[1]+'/js/data.js');const F=globalThis.FGW;const o=[];"
          "[['B1',F.STORIES],['B2',F.B2_STORIES],['B3',F.B3_STORIES]].forEach(([b,L])=>L.forEach((s,i)=>"
          "['short','story'].forEach(k=>o.push([b+' card '+(i+1)+' '+k,s[k]]))));process.stdout.write(JSON.stringify(o));")
    r = subprocess.run(['node', '-e', js, ROOT], capture_output=True, text=True, check=True)
    units = [('js/data.js (' + w + ')', t, 'card') for w, t in json.loads(r.stdout)]
    for f in files(PLAN):
        for i, line in enumerate(open(f, encoding='utf-8').read().split('\n'), 1):
            units.append(('%s:%d' % (rel(f), i), line, 'plan'))
    names = sorted(ppl, key=len, reverse=True)
    for where, text, kind in units:
        body = re.sub(r'\([^)]*\)', '', re.sub(r'"[^"]*"', '', text))   # "(he/him)" notes and quoted words are not pronouns in use
        body = re.sub(r'[*_`]', '', body)                                   # markdown
        who = mentioned(body, ppl)
        if len(who) != 1:
            continue
        name, pron = next(iter(who))
        own = set(w for n in names if ppl[n][0] == name for w in n.split())
        if kind == 'card':
            m = re.search(WRONG[pron], body, re.I)
            if m and not other_people(body, own) and not re.search(PERSON_NOUN, body.replace(name, ''), re.I):
                report['error'].append(('pronouns', where, '%s is %s, but the card says "%s": %s' % (name, pron, m.group(1), text.strip()[:110])))
            continue
        first = min(m.end() for n in names if ppl[n][0] == name for m in re.finditer(r'(?<![\w])' + re.escape(n) + r'(?![\w])', body))
        rest = body[first:]
        m = re.search(WRONG[pron], rest, re.I)
        if m:
            between = rest[:m.start()]
            between = ' '.join(w for w in between.split() if w.strip('.,;:!?') not in own)   # the character's own titles
            new_sentence = re.search(r'[.!?]', between) and m.group(1)[0].isupper()   # "She is pleased" may be someone else
            if not new_sentence and not other_people(between, own) and not re.search(PERSON_NOUN, between, re.I):
                report['error'].append(('pronouns', where, '%s is %s, but the line says "%s": %s' % (name, pron, m.group(1), text.strip()[:110])))


def check_retired(report):
    for f in files(LIVE + ['js/data.js']):
        if '/archive/' in f:
            continue
        t = open(f, encoding='utf-8').read()
        for old, why in RETIRED.items():
            for m in re.finditer(r'(?<![\w])' + re.escape(old) + r'(?![\w])', t):
                line = t.count('\n', 0, m.start()) + 1
                report['error'].append(('retired', '%s:%d' % (rel(f), line), '"%s": %s' % (old, why)))


def check_unpublished(report):
    for no, folder in BOOKS.items():
        d = os.path.join(ROOT, 'lore', 'books', folder)
        for draft in sorted(glob.glob(os.path.join(d, 'drafts', 'chapter-*-draft-3.md'))):
            n = re.search(r'chapter-(\d+)-draft-3', draft).group(1)
            cur = os.path.join(d, 'published', 'current', 'chapter-%s.md' % n)
            if not os.path.exists(cur) or open(cur, encoding='utf-8').read() != open(draft, encoding='utf-8').read():
                report['error'].append(('unpublished', rel(draft), 'differs from the published copy: python3 tools/publish_lore.py %d --note "..."' % no))


def check_speakers(report):
    import make_lore_voice as M
    import voice_lib as V
    cast_all = V.load_cast()
    for no, folder in BOOKS.items():
        cur = os.path.join(ROOT, 'lore', 'books', folder, 'published', 'current')
        chapters = sorted(int(m.group(1)) for f in (os.listdir(cur) if os.path.isdir(cur) else []) for m in [re.match(r'chapter-(\d+)\.md$', f)] if m)
        if not chapters:
            continue
        spk_path = os.path.join(ROOT, 'lore', 'books', folder, 'speakers.json')
        spk = json.load(open(spk_path, encoding='utf-8')) if os.path.exists(spk_path) else {}
        names = set(cast_all['books'][str(no)]['cast'])
        guesses = 0
        for n in chapters:
            title, paras, plan, cast, overrides = M.chapter_plan(no, n, cast_all)
            quotes = [re.sub(r'\s+', ' ', p[2].strip()) for pieces, _, _ in plan for p in pieces if p[0] == 'voice']
            for key, who in overrides.items():
                if not any(q.startswith(key) for q in quotes):
                    report['error'].append(('speakers', '%s chapter %02d' % (rel(spk_path), n), 'no line starts with "%s" any more' % key))
                if who not in names and who != 'Narrator':
                    report['error'].append(('speakers', '%s chapter %02d' % (rel(spk_path), n), '"%s" is not in the book %d cast (tools/lore_voices.json)' % (who, no)))
            guesses += sum(1 for pieces, _, _ in plan for p in pieces if p[0] == 'voice' and p[3] in ('turn', 'subject', 'unknown'))
        stale = [k for k in spk if not k.startswith('_') and int(k) not in chapters]
        for k in stale:
            report['error'].append(('speakers', rel(spk_path), 'chapter %s is not published' % k))
        if guesses:
            report['warn'].append(('guesses', 'book %d' % no, '%d lines have a guessed speaker; check them with: python3 -I tools/make_lore_voice.py --plan --guesses --book %d' % (guesses, no)))


def check_prose(report):
    for no, folder in BOOKS.items():
        chs = sorted(glob.glob(os.path.join(ROOT, 'lore', 'books', folder, 'published', 'current', 'chapter-*.md')))
        if not chs:
            continue
        grams = Counter()
        for f in chs:
            text = open(f, encoding='utf-8').read()
            words = re.findall(r"[a-z']+", text.lower())
            grams.update(' '.join(words[i:i + 4]) for i in range(len(words) - 3))
            for k, para in enumerate(re.split(r'\n\s*\n', text), 1):
                if re.search(NIGHT, para, re.I) and re.search(DAY, para, re.I):
                    report['warn'].append(('night/day', '%s paragraph %d' % (rel(f), k), ' '.join(para.split())[:110]))
        common = {'said ivo', 'said mara'}
        for g, c in grams.most_common(400):
            if c >= REPEAT_MIN and not any(s in g for s in common) and re.search(r'\b(nobody|never|ever|always|very|nothing)\b', g):
                report['warn'].append(('repeats', 'book %d' % no, '"%s" x%d' % (g, c)))


def main():
    quiet = '--quiet' in sys.argv
    report = {'error': [], 'warn': []}
    ppl = people()
    check_pronouns(ppl, report)
    check_retired(report)
    if '--before-publish' not in sys.argv:
        check_unpublished(report)
    check_speakers(report)
    check_prose(report)
    for kind in ('error', 'warn'):
        if quiet and kind == 'warn':
            continue
        for check, where, what in report[kind]:
            print('%-5s %-11s %s: %s' % ('ERROR' if kind == 'error' else 'warn', check, where, what))
    print('lore check: %d errors, %d warnings' % (len(report['error']), len(report['warn'])))
    sys.exit(1 if report['error'] else 0)


if __name__ == '__main__':
    main()
