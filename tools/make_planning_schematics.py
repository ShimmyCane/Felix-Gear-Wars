#!/usr/bin/env python3
"""Schematic diagrams for the three campaigns and the three books, written to planning/schematics/.

Sources (read every run, nothing is typed in by hand):
  campaigns: js/data.js (F.CHAPTERS, F.B2_CHAPTERS, F.B3_CHAPTERS, F.B2_LV, F.B3_LV), read through Node
  book 1:    lore/books/book-1-the-waking-heart/arc.md ("Three acts", "The ten chapters at a glance")
  book 2:    lore/books/book-2-the-gear-works/arc.md (acts, gameplay echoes) and published chapter titles
  book 3:    lore/books/book-3-the-lanes/arc.md (acts, the chapter table) and published chapter titles
  lore workflow: tools/lore.py (the steps), CHANGELOG.md (0.17.0 and 0.18.0)
Also copies the art and music pipeline schematics from creative/schematics/ (run tools/make_assets.py first).

    python3 tools/make_planning_schematics.py
"""
import datetime, json, os, re, shutil, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from schematic_lib import Canvas, FILL, INK

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'planning', 'schematics')
TODAY = datetime.date.today().isoformat()
FOOT = 'Made by tools/make_planning_schematics.py on %s. Source: %s'


def read(rel):
    return open(os.path.join(ROOT, rel), encoding='utf-8').read()


def campaign_data():
    js = "require('./js/data.js');const F=globalThis.FGW;process.stdout.write(JSON.stringify({CH:F.CHAPTERS,B2:F.B2_CHAPTERS,B3:F.B3_CHAPTERS,B2_LV:F.B2_LV,B3_LV:F.B3_LV}))"
    out = subprocess.run(['node', '-e', js], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def save(name, svg):
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, name), 'w', encoding='utf-8').write(svg)


def grid(c, items, x0, y0, cols, bw, bh, gx=24, gy=34, fill_for=None, arrows=True, drawer=None):
    """Lay items out in rows of `cols`, left to right, with arrows along each row and a line down to the next row."""
    pos = []
    for i, it in enumerate(items):
        r, k = divmod(i, cols)
        x, y = x0 + k * (bw + gx), y0 + r * (bh + gy)
        pos.append((x, y))
        drawer(c, i, it, x, y, bw, bh)
        if arrows and k < cols - 1 and i + 1 < len(items):
            c.arrow(x + bw + 3, y + bh // 2, x + bw + gx - 3, y + bh // 2)
    for i in range(len(items) - 1):
        r1, k1 = divmod(i, cols); r2, k2 = divmod(i + 1, cols)
        if r2 != r1 and arrows:
            (xa, ya), (xb, yb) = pos[i], pos[i + 1]
            ymid = ya + bh + gy // 2
            c.path([(xa + bw // 2, ya + bh), (xa + bw // 2, ymid), (xb + bw // 2, ymid), (xb + bw // 2, yb)], colour=INK, dashed=False)
    return pos


# ---- campaigns ---------------------------------------------------------------------------------------
def campaign_1(d):
    chs = d['CH']
    c = Canvas(1100, 'Campaign 1: The Waking Heart', '%d chapters, %d levels each. Each chapter brings a new fighter.' % (len(chs), 3))
    def draw(c, i, ch, x, y, w, h):
        sub = 'Fighter: %s. Biome: %s. Boss: %s.' % (ch['fighter'], ch['biome'], ch['boss'])
        if ch.get('pool'): sub += ' Teaches: %s.' % ' and '.join(ch['pool'])
        if ch.get('special'): sub += ' Special: %s.' % ch['special']
        c.box(x, y, w, h, 'Chapter %d: %s' % (ch['n'], ch['title']), sub, FILL['home'] if i < 5 else FILL['open'], title_size=14, sub_size=12, extra=['3 levels'])
    grid(c, chs, 30, 100, 5, 188, 170, drawer=draw)
    c.band(30, 500, 1040, 80, ['Unlock', 'Campaign 2 opens when chapter %d, level 3 is beaten.' % len(chs), 'The stars on each level (1 to 3) do not change what is unlocked.'], FILL['gold'])
    c.h = 610
    return c.svg(FOOT % (TODAY, 'js/data.js (F.CHAPTERS)'))


def campaign_2(d):
    chs, lv = d['B2'], d['B2_LV']
    c = Canvas(1100, 'Campaign 2: The Gear Works', '%d chapters, %d levels each. Each chapter adds one unit and its terrain.' % (len(chs), lv))
    def draw(c, i, ch, x, y, w, h):
        kinds = sorted({t['kind'] for t in ch['terrain']}) or ['open ground']
        sub = 'New unit: %s. Terrain: %s.' % (ch['unit'], ', '.join(kinds))
        c.box(x, y, w, h, 'Chapter %d: %s' % (ch['n'], ch['title']), sub, FILL['home'] if ch['n'] <= 5 else (FILL['open'] if ch['n'] <= 10 else FILL['stone']), title_size=14, sub_size=12, extra=['%d levels, level %d has the crown' % (lv, lv)])
    grid(c, chs, 30, 100, 5, 188, 150, drawer=draw)
    c.band(30, 650, 1040, 80, ['Unlocks', 'Campaign 2 opens after campaign 1, chapter 10, level 3.', 'Campaign 3 opens after chapter %d, level %d of this campaign.' % (len(chs), lv)], FILL['gold'])
    c.h = 760
    return c.svg(FOOT % (TODAY, 'js/data.js (F.B2_CHAPTERS, F.B2_LV)'))


def campaign_3(d):
    chs, lv = d['B3'], d['B3_LV']
    c = Canvas(1100, 'Campaign 3: The Lanes', '%d chapters, %d levels each. Three lanes, and buildings that are placed for you.' % (len(chs), lv))
    def draw(c, i, ch, x, y, w, h):
        c.box(x, y, w, h, 'Chapter %d: %s' % (ch['n'], ch['title']), 'Three lanes. Prebuilt buildings you can upgrade.', FILL['home'] if i < 5 else FILL['open'], title_size=14, sub_size=12, extra=['%d levels' % lv])
    grid(c, chs, 30, 100, 5, 188, 150, drawer=draw)
    c.band(30, 470, 1040, 80, ['Unlocks', 'Campaign 3 opens after campaign 2, chapter %d, level %d.' % (len(d['B2']), d['B2_LV']), 'Chapter %d is the last chapter in the build.' % len(chs)], FILL['gold'])
    c.h = 580
    return c.svg(FOOT % (TODAY, 'js/data.js (F.B3_CHAPTERS, F.B3_LV)'))


# ---- books -------------------------------------------------------------------------------------------
def book_1():
    arc = read('lore/books/book-1-the-waking-heart/arc.md')
    chapters = {int(m.group(1)): (m.group(2), m.group(3).strip()) for m in re.finditer(r'^(\d+)\. \*\*(.+?)\.\*\* (.+)$', arc, re.M)}
    acts = [('Act one: the wheel wakes', 'Chapters 1 to 2', 1, 2), ('Act two: the captains on the road', 'Chapters 3 to 8', 3, 8), ('Act three: the old king', 'Chapters 9 to 10', 9, 10)]
    c = Canvas(1100, 'Book 1: The Waking Heart', 'Ten chapters. Ivo meets one captain at a time, and learns to share the wheel.')
    aw = 326
    for i, (t, s, a, b) in enumerate(acts):
        c.box(30 + i * (aw + 30), 90, aw, 96, t, s, FILL['gold'] if i == 1 else FILL['open'], title_size=15, sub_size=12)
    def act_of(n): return 0 if n <= 2 else (1 if n <= 8 else 2)
    def draw(c, i, item, x, y, w, h):
        n = i + 1
        title, desc = chapters[n]
        c.box(x, y, w, h, 'Chapter %d: %s' % (n, title), desc, FILL['home'] if act_of(n) != 1 else FILL['open'], title_size=13, sub_size=11, extra=[acts[act_of(n)][0].split(':')[0]])
    items = list(range(10))
    grid(c, items, 30, 230, 5, 188, 200, drawer=draw)
    c.h = 720
    return c.svg(FOOT % (TODAY, 'lore/books/book-1-the-waking-heart/arc.md'))


def book_2():
    arc = read('lore/books/book-2-the-gear-works/arc.md')
    echo = {int(m.group(1)): (m.group(2).strip(), m.group(3).strip()) for m in re.finditer(r'^\| (\d+) \| (.+?) \| (.+?) \|$', arc, re.M)}
    titles = {}
    for n in range(1, 11):
        first = read('lore/books/book-2-the-gear-works/published/current/chapter-%02d.md' % n).split('\n')[0]
        titles[n] = re.sub(r'^#\s*Chapter \d+:\s*', '', first).strip()
    acts = [('Act one: the road starts', 'Chapters 1 to 3: Mara counts alone', 1, 3), ('Act two: the road is hard', 'Chapters 4 to 8: Mara counts with the village', 4, 8), ('Act three: the road ends', 'Chapters 9 to 10: Mara lets others keep the count', 9, 10)]
    c = Canvas(1100, 'Book 2: The Long Road', 'Ten chapters. Each one shows a piece of how the Gear Works plays.')
    aw = 326
    for i, (t, s, a, b) in enumerate(acts):
        c.box(30 + i * (aw + 30), 90, aw, 96, t, s, FILL['gold'] if i == 1 else FILL['open'], title_size=15, sub_size=12)
    def act_of(n): return 0 if n <= 3 else (1 if n <= 8 else 2)
    def draw(c, i, item, x, y, w, h):
        n = i + 1
        story, game = echo.get(n, ('', ''))
        c.box(x, y, w, h, 'Chapter %d: %s' % (n, titles[n]), 'Game: ' + game, FILL['home'] if act_of(n) != 1 else FILL['open'], title_size=13, sub_size=11, extra=[acts[act_of(n)][0].split(':')[0]])
    grid(c, list(range(10)), 30, 230, 5, 188, 200, drawer=draw)
    c.h = 720
    return c.svg(FOOT % (TODAY, 'lore/books/book-2-the-gear-works/arc.md, published chapters, world.json'))


def book_3():
    """Book 3 from its arc (acts, the chapter table with each game chapter and boss) and the published chapter titles."""
    arc = read('lore/books/book-3-the-lanes/arc.md')
    echo = {int(m.group(1)): (m.group(2).strip(), m.group(3).strip()) for m in re.finditer(r'^\| (\d+) \| (.+?) \| (.+?) \|$', arc, re.M)}
    acts = [(m.group(1).capitalize(), int(m.group(2)), int(m.group(3)), ' '.join(m.group(4).split())) for m in
            re.finditer(r'^- \*\*(Act \w+, [^(]+?) \(chapters (\d+) to (\d+)\):\*\* (.+?)(?=\n- |\n\n|\Z)', arc, re.M | re.S)]
    titles = {}
    for n in range(1, 11):
        first = read('lore/books/book-3-the-lanes/published/current/chapter-%02d.md' % n).split('\n')[0]
        titles[n] = re.sub(r'^#\s*Chapter \d+:\s*', '', first).strip()
    c = Canvas(1100, 'Book 3: The Gate War', 'Ten chapters, one for each Campaign 3 chapter, with its boss and new units. Three roads; four squads a turn at first.')
    aw = 326
    for i, (name, a, b, text) in enumerate(acts):
        text = text[0].upper() + text[1:]
        sub = 'Chapters %d to %d. ' % (a, b) + (text if len(text) <= 330 else text[:327].rsplit(' ', 1)[0] + '...')
        c.box(30 + i * (aw + 30), 90, aw, 140, name, sub, FILL['gold'] if i == 1 else FILL['open'], title_size=15, sub_size=11)
    def act_of(n): return next((i for i, (_, a, b, _) in enumerate(acts) if a <= n <= b), 0)
    def draw(c, i, item, x, y, w, h):
        n = i + 1
        story, game = echo.get(n, ('', ''))
        part, boss = (game.rsplit(';', 1) + [''])[:2] if ';' in game else (game, '')
        m = re.match(r'(.+?) \((.+)\)$', boss.strip())
        boss = '%s, %s' % (m.group(2), m.group(1)) if m else boss.strip()
        units = part.split(':', 1)[1].strip() if ':' in part else ''
        c.box(x, y, w, h, 'Chapter %d: %s' % (n, titles[n]), story + ('. New: ' + units if units else ''), FILL['home'] if act_of(n) != 1 else FILL['open'], title_size=13, sub_size=11,
              extra=['Boss: ' + boss] if boss else None)
    grid(c, list(range(10)), 30, 260, 5, 188, 160, drawer=draw)
    c.h = 700
    return c.svg(FOOT % (TODAY, 'lore/books/book-3-the-lanes/arc.md, published chapters'))


def lore_workflow():
    """The chapter-book workflow: before version 0.18, now (tools/lore.py), and the story cards beside it.
    Source: tools/lore.py (the steps), CHANGELOG.md (0.17.0 and 0.18.0)."""
    for need in ['tools/lore.py', 'tools/lore_check.py', 'tools/audio_status.py', 'tools/lore_voices.json']:
        if not os.path.exists(os.path.join(ROOT, need)):
            raise SystemExit('lore-workflow.svg needs ' + need)
    W = 1300
    c = Canvas(W, 'Chapter books: how text becomes the Lore page', 'Before version 0.18, and now. Edit by hand; each step is one command.')
    gap, n = 30, 6
    bw = (W - 60 - gap * (n - 1)) // n

    def row(y, h, items, arrows=True, last_arrow=True):
        xs = []
        for i, (title, sub, fill) in enumerate(items):
            x = 30 + i * (bw + gap)
            c.box(x, y, bw, h, title, sub, fill, title_size=14, sub_size=12)
            if arrows and i and (last_arrow or i < len(items) - 1):
                c.arrow(x - gap + 2, y + h // 2, x - 4, y + h // 2)
            xs.append(x)
        return xs

    # ---- before ----
    c.text(30, 100, 'Before (0.17): five separate tools, no checks', 16, 700)
    row(112, 112, [
        ('Edit draft-3', 'drafts/chapter-NN-draft-3.md, by hand', FILL['plain']),
        ('publish_lore.py', 'copies drafts to published/, archives the old version', FILL['open']),
        ('make_lore_voice.py', 'one voice for everyone, American accent, sound words read out', FILL['red']),
        ('make_lore.py', 'builds the Lore page data', FILL['open']),
        ('Lore page', 'highlight guessed from paragraph length; no sounds, no music', FILL['stone']),
        ('Nothing checks', 'pronouns, old names and two-places mistakes reached the page', FILL['red']),
    ], arrows=True, last_arrow=False)

    # ---- now ----
    y = 270
    c.text(30, y - 12, 'Now (0.18): one command, tools/lore.py <step>', 16, 700)
    xs = row(y, 130, [
        ('1. Edit draft-3', 'the story, by hand, in each book\'s drafts folder: chapter-NN-draft-3.md', FILL['plain']),
        ('2. lore.py check', 'pronouns, retired names, unpublished drafts, stale speaker fixes', FILL['gold']),
        ('3. lore.py publish', 'checks, publishes, archives the old version, rebuilds the page', FILL['home']),
        ('4. lore.py voices', 'who says each line; only the guesses are shown', FILL['home']),
        ('5. lore.py record', 'a voice per character, British accent, sound cues, timing', FILL['home']),
        ('Lore page', 'exact follow-along, synthesized sounds, quiet music', FILL['home']),
    ])
    mid = lambda i: xs[i] + bw // 2
    # feedback loops (dashed red)
    c.path([(mid(1), y + 130), (mid(1), y + 150), (mid(0), y + 150), (mid(0), y + 132)], label='errors: fix the text', label_at=((mid(0) + mid(1)) // 2, y + 170))
    c.path([(mid(5), y), (mid(5), y - 22), (mid(4) + 30, y - 22), (mid(4) + 30, y - 2)], label='lore.py status: what to record again', label_at=(mid(4) + 40, y - 30))

    # inputs and outputs under the steps
    yi = y + 215
    c.text(30, yi + 20, 'Files the steps read and write', 14, 700)
    c.text(30, yi + 40, '(speakers.json and lore_voices.json', 13)
    c.text(30, yi + 58, 'are edited by hand too)', 13)
    files = [
        (3, 'speakers.json', 'lore/books/<book>/: who says a line, where the guess is wrong', FILL['open']),
        (4, 'lore_voices.json', 'tools/: the narrator and a voice for each character', FILL['open']),
        (2, 'published/', 'current/ is what the page and the voice read; archive/ keeps every version', FILL['stone']),
        (5, 'audio/lore/', 'chapter .mp3 plus a .json with paragraph times and cues', FILL['stone']),
    ]
    for col, title, sub, fill in files:
        x = xs[col]
        c.box(x, yi, bw, 104, title, sub, fill, title_size=13, sub_size=11)
    for col, target in [(3, 3), (4, 4)]:
        c.arrow(mid(col), yi - 2, mid(target), y + 134)            # read by the step above
    c.arrow(mid(2), y + 132, mid(2), yi - 4)                        # written by publish
    c.arrow(mid(4) + 40, y + 132, mid(5) - 20, yi - 4)              # record writes audio
    c.arrow(mid(5), yi - 2, mid(5), y + 134)                         # the page reads audio

    # story cards
    yc = yi + 150
    c.text(30, yc - 12, 'Story cards in the game (beside the books)', 14, 700)
    row(yc, 96, [
        ('Edit js/data.js', 'F.STORIES, F.B2_STORIES, F.B3_STORIES', FILL['plain']),
        ('lore.py check', 'card pronouns match the cast', FILL['gold']),
        ('make_voice.py', 'British accent, same loudness as the books', FILL['open']),
        ('Game story screen', 'the card is read aloud before a level', FILL['home']),
    ])

    yb = yc + 126
    c.band(30, yb, W - 60, 92, [
        'Going forward',
        'Edit the story only in drafts/chapter-NN-draft-3.md (never in published/: publishing copies over it). Then: check, publish, voices, record.',
        'A new book (book 3) uses the same steps: write the ten draft-3 chapters, add its cast to lore_voices.json, then lore.py publish 3.',
        'lore.py status (or tools/audio_status.py) lists what still needs recording; the old tools still work on their own.',
    ])
    c.h = yb + 92 + 50
    return c.svg(FOOT % (TODAY, 'tools/lore.py, CHANGELOG.md (0.17.0, 0.18.0)'), height=c.h)


def main():
    d = campaign_data()
    files = {
        'campaign-1.svg': campaign_1(d), 'campaign-2.svg': campaign_2(d), 'campaign-3.svg': campaign_3(d),
        'book-1.svg': book_1(), 'book-2.svg': book_2(), 'book-3.svg': book_3(),
        'lore-workflow.svg': lore_workflow(),
    }
    for name, svg in files.items():
        save(name, svg)
    for name in ['art-pipeline.svg', 'music-pipeline.svg']:
        src = os.path.join(ROOT, 'creative', 'schematics', name)
        if os.path.exists(src):
            shutil.copy(src, os.path.join(OUT, name))
    print('wrote', ', '.join(sorted(os.listdir(OUT))))


if __name__ == '__main__':
    main()
