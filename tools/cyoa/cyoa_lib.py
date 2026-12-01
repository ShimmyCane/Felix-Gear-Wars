#!/usr/bin/env python3
"""cyoa_lib: plan, map and audit a choose-your-own-adventure book. No dependencies beyond Python 3.8; nothing here knows about
any particular repo, so the folder tools/cyoa/ can be copied into another project as it is.

A book is a set of pages. Each page has an id (a number that never changes once given), a title, a kind, a status (written or stub),
a one-line plot, and choices. A choice goes to another page, may need something on the reader's sheet, and may change the sheet.

    import cyoa_lib as L
    book = L.load('tree.md', config='cyoa_config.json')     # or a .json written by L.save()
    a = L.audit(book)                                         # roads, branches, rubric, predicted shares, warnings
    L.save(book, 'tree.json'); L.save_analysis(book, a, 'analysis.json')

Markdown source: a fenced block (```tree by default) with one page per line:
    id | title | kind | status | plot | choices          (choices: `target text (needs ...) {effects}; ...`)
    id | title | kind | choices                          (the short form: status written, no plot)
Kinds: start, page, knot, end:<anything> (end:life, end:early, end:trap, end:small are the usual four).
Status (how far a page has come; see STATUSES): blank, sketch, outline, draft, polished. A choice to a page number that is not in the
plan makes a blank page there: a road planned but not written. The walk treats a blank page as the end of the road (unfinished).
Needs: `skill N`, axis words (`good 2`, `evil 1`, ...: see config "axes"), `item:name`; joined with `and`, alternatives with `or`
       ("and" binds tighter: "ledger 1 and coins 5 or forge 3").
Effects: `name+N`, `name-N`, axis words (`good+1`), `item:name`; a bare word (such as `trap`) is a tag and changes nothing.
"""
import json, os, random, re, sys
from collections import Counter

DEFAULT_CONFIG = {
    "title": "A choose-your-own-adventure",
    "stats": ["health", "strength", "dexterity", "defence", "intelligence", "charisma"],
    "skills": [],
    "start": {"health": 1, "strength": 1, "dexterity": 1, "defence": 1, "intelligence": 1, "charisma": 1, "coins": 0},
    "cap": 9,
    # axis words -> [sheet key, direction]. "good 2" needs ge >= 2; "evil 2" needs ge <= -2; "evil+1" moves ge by -1.
    "axes": {"good": ["ge", 1], "evil": ["ge", -1], "law": ["lc", 1], "chaos": ["lc", -1]},
    # endings that count as "a real way to finish": every reader at a knot should have at least one of these open
    "full_endings": ["end:life"],
    "targets": {
        "choices": {"2": 0.70, "3": 0.20, "4": 0.10},     # share of choice pages with 2, 3, 4 or more choices
        "endings": [30, 50], "kinds": {"life": 16, "early": 12, "trap": 6, "small": 6},
        "longest": 25, "full_length": [18, 25], "max_share": 0.05, "favourite": 0.70, "obvious_trap": 0.25,
        # what one choice gives (not counting knots, or choices into endings): net stat and skill points, and how often a thing carried
        "points_per_choice": [1, 2], "item_share": 0.5,
        # the six stats added up at the end of a life, for the readers who build the most (90th percentile)
        "end_stats": 25,
    },
    # the wording rubric: a choice scores 1 + the weight of each pull its wording shows (each pull once)
    "pulls": [
        ["curiosity", 1.0, r"\b(follow|study|read|listen|secrets?|strange|hidden|old|explore|ask|learn|rings?|lantern|maps?|deeper|under|notes|runes|light|singing|why|find|track|write)\b"],
        ["reward", 0.8, r"\b(coins?|silver|gold|purse|pay|paid|bonus|rich|share|sell|price|prize|reward|chest|crown|buy|profits?|wages)\b"],
        ["danger", 0.7, r"\b(charge|alone|steal|run|dark|creep|spy|sneak|raid|raiders|chase|grab|wake|lead|skim|march|pour|bolts?)\b"],
        ["right", 0.8, r"\b(help|share|save|sit with|warn|honest|honestly|fair|protect|give|back|confess|heal|teach|tell|truth|trust|tend)\b"],
        ["safe", 0.5, r"\b(stay|rest|keep|settle|wait|home|quiet|farm|safe|close|plant|stop)\b"],
    ],
    "momentum": 1.0,          # at a knot, a road that goes on (not an ending) scores this much more
    "start_jitter": 1,        # simulated readers start with each stat moved by up to this much, up or down (never below 1)
    # character creation (point-buy): start_points spread over the stats, each from 0 to start_max. When set, simulated readers build
    # their own characters (even, focused or random), and the audit walks from each of audit_starts (or an even spread).
    "start_points": None, "start_max": 5, "audit_starts": {},
    # things carried that count towards needs: {"spear": {"spear": 1}} means a spear in your pack counts as one more point of spear
    "item_bonus": {},
}


# ---- the status of a page: how far it has come ---------------------------------------------------------------------
STATUSES = [
    ('blank', 'Blank: other pages lead here, but it does not exist yet (no title, no text)'),
    ('sketch', 'Sketch: a few sentences that carry the story, enough to follow the road'),
    ('outline', 'Outline: the beginning, middle, resolution and hook worked out, still to be written in full'),
    ('draft', 'Draft: written in full, not yet polished for narration'),
    ('polished', 'Polished: reviewed, every spoken line has a speaker, ready for audio production'),
]
STATUS_NAMES = [k for k, _ in STATUSES]
LEGACY_STATUS = {'stub': 'sketch', 'written': 'draft'}


def status_rank(st):
    return STATUS_NAMES.index(st) if st in STATUS_NAMES else 0


def is_written(st):
    """Written in full (a draft or polished)."""
    return status_rank(st) >= STATUS_NAMES.index('draft')


# ---- loading and saving -------------------------------------------------------------------------------------------
def merge_config(cfg=None):
    out = json.loads(json.dumps(DEFAULT_CONFIG))
    if isinstance(cfg, str):
        cfg = json.load(open(cfg, encoding='utf-8'))
    for k, v in (cfg or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = dict(out[k], **v)
        else:
            out[k] = v
    return out


def parse_choice(text):
    """'15 Ride guard (needs spear 1) {spear+1}' or '[15] Ride guard ...' -> dict(target, text, needs, effects)."""
    m = re.match(r'^\s*\[?(\d+)\]?\s+(.*)$', text.strip())
    if not m:
        raise ValueError('a choice must start with the page it goes to: %r' % text)
    target, rest = int(m.group(1)), m.group(2)
    effects = re.search(r'\{([^}]*)\}\s*$', rest)
    if effects:
        rest = rest[:effects.start()].strip()
    needs = re.search(r'\(needs ([^)]*)\)\s*$', rest)
    if needs:
        rest = rest[:needs.start()].strip()
    return dict(target=target, text=rest.strip().rstrip('.'), needs=needs.group(1).strip() if needs else '',
                effects=[e.strip() for e in effects.group(1).split(',') if e.strip()] if effects else [])


def choice_line(c):
    return '%d %s%s%s' % (c['target'], c['text'], ' (needs %s)' % c['needs'] if c['needs'] else '',
                         ' {%s}' % ', '.join(c['effects']) if c['effects'] else '')


def load_markdown(path, block='tree', config=None):
    text = open(path, encoding='utf-8').read()
    m = re.search(r'```%s\n(.*?)```' % re.escape(block), text, re.S)
    if not m:
        raise ValueError('no ```%s block in %s' % (block, path))
    pages = {}
    for line in m.group(1).strip().split('\n'):
        if not line.strip():
            continue
        cols = [x.strip() for x in line.split('|')]
        if len(cols) >= 6:
            n, title, kind, status, plot = cols[:5]; choices = '|'.join(cols[5:])
        else:
            n, title, kind = cols[:3]; choices = '|'.join(cols[3:]); status, plot = 'written', ''
        pages[int(n)] = dict(n=int(n), title=title, kind=kind, status=LEGACY_STATUS.get(status, status), plot=plot,
                             choices=[parse_choice(c) for c in choices.split(';') if c.strip()])
    add_blanks(pages)
    cfg = merge_config(config)
    title = re.search(r'^#\s+(.+)$', text, re.M)
    return dict(title=title.group(1).strip() if title else cfg['title'], config=cfg, pages=pages)


def add_blanks(pages):
    """A choice to a page that is not in the plan: make a blank page there (planned, not written)."""
    for p in list(pages.values()):
        for c in p['choices']:
            if c['target'] not in pages:
                pages[c['target']] = dict(n=c['target'], title='(blank)', kind='page', status='blank', plot='', choices=[])
    return pages


def load(path, config=None, block='tree'):
    """A book from a markdown plan (.md) or from JSON written by save()."""
    if path.endswith('.json'):
        d = json.load(open(path, encoding='utf-8'))
        cfg = merge_config(dict(d.get('config', {}), **(merge_config(config) if config else {})) if config else d.get('config'))
        pages = {int(p['id']): dict(n=int(p['id']), title=p['title'], kind=p['kind'], status=LEGACY_STATUS.get(p.get('status', 'draft'), p.get('status', 'draft')), plot=p.get('plot', ''),
                                    choices=[dict(target=int(c['to']), text=c['text'], needs=c.get('needs', ''), effects=c.get('effects', []))
                                             for c in p.get('choices', [])]) for p in d['pages']}
        return dict(title=d.get('title', cfg['title']), config=cfg, pages=add_blanks(pages))
    return load_markdown(path, block, config)


def to_json(book):
    return {'title': book['title'], 'config': book['config'],
            'pages': [{'id': p['n'], 'title': p['title'], 'kind': p['kind'], 'status': p['status'], 'plot': p['plot'],
                       'choices': [{'to': c['target'], 'text': c['text'], 'needs': c['needs'], 'effects': c['effects']} for c in p['choices']]}
                      for _, p in sorted(book['pages'].items())]}


def save(book, path):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(to_json(book), f, ensure_ascii=False, indent=1)


def to_markdown_block(book, block='tree'):
    """The pages as a markdown block again (for writing a JSON-edited book back into a plan file)."""
    lines = ['```' + block]
    for _, p in sorted(book['pages'].items()):
        if p['status'] == 'blank' and not p['choices'] and p['title'] == '(blank)':
            continue
        cols = [str(p['n']), p['title'], p['kind'], p['status'], p['plot']]
        lines.append(' | '.join(cols) + (' | ' + '; '.join(choice_line(c) for c in p['choices']) if p['choices'] else ' |'))
    return '\n'.join(lines + ['```'])


# ---- the reader's sheet --------------------------------------------------------------------------------------------
def start_state(cfg, alloc=None):
    """The sheet on the first page. alloc: {stat: points} from character creation (replaces the config's start stats)."""
    s = {k: 0 for k in cfg.get('skills', [])}
    s.update({k: v for k, v in cfg['start'].items()})
    if alloc:
        for k in cfg.get('stats', []):
            s[k] = int(alloc.get(k, 0))
    for key, _ in cfg['axes'].values():
        s.setdefault(key, 0)
    s['items'] = set()
    return s


def even_allocation(cfg):
    """start_points spread as evenly as the stats allow (the first stats get the remainder)."""
    st, pts = cfg.get('stats', []), cfg.get('start_points') or 0
    base, extra = divmod(pts, max(1, len(st)))
    return {k: base + (1 if i < extra else 0) for i, k in enumerate(st)}


def build_character(cfg, rnd, style=None):
    """A simulated reader's character: start_points over the stats, each 0 to start_max. Styles: even (spread out), focused
    (most points in two or three stats, some at zero), random (anything)."""
    st, pts, mx = list(cfg.get('stats', [])), cfg.get('start_points') or 0, cfg.get('start_max', 5)
    style = style or rnd.choice(['even', 'focused', 'random'])
    a = {k: 0 for k in st}
    if style == 'even':
        a = even_allocation(cfg); keys = st[:]; rnd.shuffle(keys)
        vals = sorted(a.values(), reverse=True); a = dict(zip(keys, vals))
        return a
    weights = {k: (rnd.random() ** 3 if style == 'focused' else rnd.random()) + 0.01 for k in st}
    left = pts
    while left > 0:
        k = rnd.choices(st, [weights[x] if a[x] < mx else 0 for x in st])[0]
        a[k] += 1; left -= 1
    return a


def audit_starts(cfg):
    """The characters the audit walks from: config audit_starts, else an even spread, else the config's start."""
    if cfg.get('audit_starts'):
        return dict(cfg['audit_starts'])
    if cfg.get('start_points'):
        return {'even': even_allocation(cfg)}
    return {'start': None}


def item_bonus(state, name, cfg):
    b = cfg.get('item_bonus') or {}
    return sum(b.get(i, {}).get(name, 0) for i in state['items']) if b else 0


def needs_ok(state, needs, cfg):
    if not needs:
        return True
    for alt in re.split(r'\s+or\s+', needs.strip()):
        ok = True
        for part in re.split(r'\s+and\s+', alt):
            part = part.strip()
            if part.startswith('item:'):
                ok = ok and part[5:] in state['items']; continue
            name, _, num = part.partition(' ')
            num = int(num or 1)
            if name in cfg['axes']:
                key, sign = cfg['axes'][name]
                ok = ok and state.get(key, 0) * sign >= num
            else:
                ok = ok and state.get(name, 0) + item_bonus(state, name, cfg) >= num
        if ok:
            return True
    return False


def apply(state, effects, cfg):
    s = dict(state, items=set(state['items']))
    cap = cfg['cap']
    for e in effects:
        if e.startswith('item:'):
            s['items'].add(e[5:]); continue
        if e.startswith('lose:'):                       # a thing lost, used up or taken
            s['items'].discard(e[5:]); continue
        m = re.match(r'^([a-z_]+)([+-])(\d+)$', e)
        if not m:
            continue                                   # a tag ("trap") changes nothing
        name, d = m.group(1), int(m.group(3)) * (1 if m.group(2) == '+' else -1)
        if name in cfg['axes']:
            name, sign = cfg['axes'][name]; d *= sign
        s[name] = max(-cap, min(cap, s.get(name, 0) + d))
    return s


def key(s):
    return tuple(sorted((k, v) for k, v in s.items() if k != 'items')) + (tuple(sorted(s['items'])),)


def unkey(k):
    s = dict(k[:-1]); s['items'] = set(k[-1]); return s


def needs_keys(needs, cfg):
    """The sheet keys a needs-string reads ('item:x' for things carried)."""
    out = set()
    for part in re.split(r'\s+(?:and|or)\s+', needs.strip()) if needs else []:
        part = part.strip()
        if part.startswith('item:'):
            out.add(part); continue
        name = part.split(' ')[0]
        out.add(cfg['axes'][name][0] if name in cfg['axes'] else name)
        for item, bon in (cfg.get('item_bonus') or {}).items():
            if name in bon:
                out.add('item:' + item)                 # carrying this item changes whether the need is met
    return out


def live_keys(book):
    """For each page, the sheet keys that any choice from here on can read. Two readers who differ only in other keys have
    exactly the same futures, so the walk treats them as one (this keeps big books fast)."""
    pages, cfg = book['pages'], book['config']
    live = {}
    for n in reversed(topo_order(book)):
        k = set()
        for c in pages[n]['choices']:
            k |= needs_keys(c['needs'], cfg) | live.get(c['target'], set())
        live[n] = frozenset(k)
    return live


def clamps(book):
    """For each page and sheet key: the range outside which values are all the same to the future. Past the highest threshold any
    later need checks (plus the most that later choices can take away), every value passes the same needs; below the lowest (minus the
    most later choices can add), every value fails them. Returns {page: {key: (low, high)}}."""
    pages, cfg = book['pages'], book['config']
    cut, inc, dec = {}, {}, {}
    def deltas(c):
        d = {}
        for e in c['effects']:
            m = re.match(r'^([a-z_]+)([+-])(\d+)$', e)
            if m:
                k, v = m.group(1), int(m.group(3)) * (1 if m.group(2) == '+' else -1)
                if k in cfg['axes']:
                    k, sg = cfg['axes'][k]; v *= sg
                d[k] = d.get(k, 0) + v
        return d
    def cuts(needs):
        out = {}
        for part in re.split(r'\s+(?:and|or)\s+', needs.strip()) if needs else []:
            part = part.strip()
            if part.startswith('item:'):
                continue
            name, _, num = part.partition(' '); num = int(num or 1)
            if name in cfg['axes']:
                k, sg = cfg['axes'][name]; t = num if sg > 0 else -num
            else:
                k, t = name, num
            out.setdefault(k, set()).add(t)
        return out
    for n in reversed(topo_order(book)):
        c_n, i_n, d_n = {}, {}, {}
        for c in pages[n]['choices']:
            for k, ts in cuts(c['needs']).items():
                c_n.setdefault(k, set()).update(ts)
            t = c['target']; dl = deltas(c)
            for k, ts in cut.get(t, {}).items():
                c_n.setdefault(k, set()).update(ts)
            for k in set(dl) | set(inc.get(t, {})) | set(dec.get(t, {})):
                i_n[k] = max(i_n.get(k, 0), max(dl.get(k, 0), 0) + inc.get(t, {}).get(k, 0))
                d_n[k] = max(d_n.get(k, 0), max(-dl.get(k, 0), 0) + dec.get(t, {}).get(k, 0))
        cut[n], inc[n], dec[n] = c_n, i_n, d_n
    return {n: {k: (min(ts) - inc[n].get(k, 0) - 1, max(ts) + dec[n].get(k, 0) + 1) for k, ts in cut[n].items()} for n in pages}


def live_key(s, live, clamp=None):
    clamp = clamp or {}
    def v(k):
        x = s.get(k, 0)
        if k in clamp:
            lo, hi = clamp[k]; x = lo if x < lo else hi if x > hi else x
        return x
    return tuple(sorted((k, v(k)) for k in live if not k.startswith('item:'))) + \
        (tuple(sorted(i for i in s['items'] if 'item:' + i in live)),)


# ---- the wording rubric -------------------------------------------------------------------------------------------
def pulls(text, cfg):
    t = text.lower()
    return [name for name, _, rx in cfg['pulls'] if re.search(rx, t)]


def score(book, n, c):
    """How tempting a choice reads: 1 + its pulls, + momentum at a knot for a road that goes on."""
    cfg, pages = book['config'], book['pages']
    t = c['text'].lower()
    v = 1.0 + sum(w for _, w, rx in cfg['pulls'] if re.search(rx, t))
    if pages[n]['kind'] == 'knot' and not pages[c['target']]['kind'].startswith('end'):
        v += cfg.get('momentum', 0)
    return v


def page_shares(book, n):
    """Predicted share of each choice on a page if every choice were open (the rubric alone)."""
    sc = [score(book, n, c) for c in book['pages'][n]['choices']]
    tot = sum(sc) or 1
    return [v / tot for v in sc]


# ---- walking every reader -------------------------------------------------------------------------------------------
def walk(book, start=None):
    """Every road a reader can walk (the sheet opens and shuts choices), memoised on (page, sheet).
    Returns roads per ending, {(ending, length): roads}, the predicted chance of each ending, and every (page, sheet) reached."""
    cfg, pages = book['config'], book['pages']
    sys.setrecursionlimit(20000)
    memo, states = {}, set()
    first = min(n for n, p in pages.items() if p['kind'] == 'start')
    live = live_keys(book)
    clamp = clamps(book)

    def go(n, s):
        k = (n, live_key(s, live[n], clamp.get(n)))
        if k in memo:
            return memo[k]
        states.add(k)
        p = pages[n]
        if not p['choices']:                      # an ending, or a blank page (the road is not written yet)
            memo[k] = ({n: 1}, {(n, 0): 1}, {n: 1.0}); return memo[k]
        open_ = [c for c in p['choices'] if needs_ok(s, c['needs'], cfg)]
        tot = sum(score(book, n, c) for c in open_) or 1
        roads, lens, prob = {}, {}, {}
        for c in open_:
            r, l, pr = go(c['target'], apply(s, c['effects'], cfg))
            w = score(book, n, c) / tot
            for e, v in r.items(): roads[e] = roads.get(e, 0) + v
            for (e, d), v in l.items(): lens[(e, d + 1)] = lens.get((e, d + 1), 0) + v
            for e, v in pr.items(): prob[e] = prob.get(e, 0) + w * v
        memo[k] = (roads, lens, prob)
        return memo[k]

    roads, lens, prob = go(first, start if isinstance(start, dict) and 'items' in start else start_state(cfg, start))
    return roads, lens, prob, states


_WALK_BOOK = None


def _walk_one(item):
    name, alloc = item
    r, l, pr, st = walk(_WALK_BOOK, alloc)
    return name, r, l, pr, st


def walk_all(book):
    """Walk from every audit start (in parallel when there are several), and merge: roads and lengths are added up, the chance of
    each ending is averaged over the starts, and the (page, sheet) sets are joined. Returns the merged four, plus per-start states."""
    global _WALK_BOOK
    starts = list(audit_starts(book['config']).items())
    if len(starts) == 1:
        res = [_walk_one_direct(book, *starts[0])]
    else:
        _WALK_BOOK = book
        import multiprocessing as mp
        try:
            with mp.get_context('fork').Pool(min(len(starts), os.cpu_count() or 1)) as pool:
                res = pool.map(_walk_one, starts)
        except (ValueError, OSError):           # no fork on this system: one at a time
            res = [_walk_one_direct(book, *x) for x in starts]
    roads, lens, prob, states, per = {}, {}, {}, set(), {}
    for name, r, l, pr, st in res:
        for e, v in r.items(): roads[e] = roads.get(e, 0) + v
        for e, v in l.items(): lens[e] = lens.get(e, 0) + v
        for e, v in pr.items(): prob[e] = prob.get(e, 0) + v / len(res)
        states |= st; per[name] = st
    return roads, lens, prob, states, per


def _walk_one_direct(book, name, alloc):
    r, l, pr, st = walk(book, alloc)
    return name, r, l, pr, st


def jittered_start(cfg, rnd):
    """A simulated reader's first sheet: a character built from start_points if the book has character creation, else the start
    sheet with each stat moved by up to config start_jitter (never below 1)."""
    if cfg.get('start_points'):
        return start_state(cfg, build_character(cfg, rnd))
    s = start_state(cfg)
    j = int(cfg.get('start_jitter', 0) or 0)
    for k in cfg.get('stats', []):
        if j:
            s[k] = max(1, s.get(k, 1) + rnd.randint(-j, j))
    return s


def simulate(book, readers=20000, seed=1, expect=None):
    """Send readers through the book, each picking open choices in proportion to the rubric (starting stats jittered). Returns how
    many visit each page, take each choice, and finish at each ending. With expect={} it also fills, per page, a Counter of each sheet
    value of the readers arriving there (for the expected stats and their range)."""
    cfg, pages = book['config'], book['pages']
    rnd = random.Random(seed)
    first = min(n for n, p in pages.items() if p['kind'] == 'start')
    visits, picks, ends = Counter(), Counter(), Counter()
    for _ in range(readers):
        n, s, seen = first, jittered_start(cfg, rnd), 0
        while pages[n]['choices'] and seen < 500:
            visits[n] += 1; seen += 1
            if expect is not None:
                e = expect.setdefault(n, {})
                for k, v in s.items():
                    if k != 'items':
                        e.setdefault(k, Counter())[v] += 1
            op = [(i, c) for i, c in enumerate(pages[n]['choices']) if needs_ok(s, c['needs'], cfg)]
            if not op:
                break
            i, c = rnd.choices(op, [score(book, n, c) for _, c in op])[0]
            picks[(n, i)] += 1; s = apply(s, c['effects'], cfg); n = c['target']
        visits[n] += 1; ends[n] += 1
    return visits, picks, ends


# ---- the audit --------------------------------------------------------------------------------------------------------
def choice_points(book, c):
    """Net stat and skill points a choice gives (losses count against), and the things it gives and takes."""
    cfg = book['config']; names = set(cfg.get('stats', [])) | set(cfg.get('skills', []))
    pts, gets, loses = 0, [], []
    for e in c['effects']:
        if e.startswith('item:'):
            gets.append(e[5:]); continue
        if e.startswith('lose:'):
            loses.append(e[5:]); continue
        m = re.match(r'^([a-z_]+)([+-])(\d+)$', e)
        if m and m.group(1) in names:
            pts += int(m.group(3)) * (1 if m.group(2) == '+' else -1)
    return pts, gets, loses


def balance(book, readers=5000, seed=11):
    """How the sheet grows: points and items per choice (from the plan), the six stats added up at each ending and how often each
    gate can be taken by the readers who reach it (from simulated readers, who build their own characters)."""
    cfg, pages = book['config'], book['pages']
    counted = [(n, i, c) for n, p in pages.items() if p['kind'] != 'knot' for i, c in enumerate(p['choices'])
               if not pages[c['target']]['kind'].startswith('end')]
    pts = Counter(); items = 0; losses = 0
    for n, i, c in counted:
        v, g, l = choice_points(book, c); pts[v] += 1; items += bool(g); losses += bool(l) or v < 0
    rnd = random.Random(seed)
    first = min(n for n, p in pages.items() if p['kind'] == 'start')
    arrive, open_ = Counter(), Counter(); totals = []
    stats = cfg.get('stats', [])
    for _ in range(readers):
        n, s, steps = first, jittered_start(cfg, rnd), 0
        while pages[n]['choices'] and steps < 500:
            steps += 1
            op = []
            for i, c in enumerate(pages[n]['choices']):
                if c['needs']:
                    arrive[(n, i)] += 1
                if needs_ok(s, c['needs'], cfg):
                    op.append((i, c))
                    if c['needs']:
                        open_[(n, i)] += 1
            if not op:
                break
            i, c = rnd.choices(op, [score(book, n, c) for _, c in op])[0]
            s = apply(s, c['effects'], cfg); n = c['target']
        if pages[n]['kind'] == 'end:life':
            totals.append(sum(s.get(k, 0) for k in stats))
    totals.sort()
    pct = lambda q: totals[int(q * (len(totals) - 1))] if totals else 0
    gates = {k: (open_[k] / arrive[k], arrive[k]) for k in arrive}
    return dict(points=dict(pts), counted=len(counted), item_choices=items, loss_choices=losses,
                end_stats=dict(mean=round(sum(totals) / len(totals), 1) if totals else 0, p10=pct(0.1), p50=pct(0.5), p90=pct(0.9), max=totals[-1] if totals else 0),
                gates=gates)


def audit(book):
    """Structure, reachability, takeable choices, stranded readers, the targets and the rubric.
    Returns a dict: fail, warn, info (lists of strings) and the numbers behind them."""
    cfg, pages = book['config'], book['pages']
    T = cfg['targets']
    fail, warn, info = [], [], []
    for n, p in sorted(pages.items()):
        for c in p['choices']:
            if c['target'] not in pages:
                fail.append('page %d: a choice goes to page %d, which is not in the book' % (n, c['target']))
        if p['kind'].startswith('end') and p['choices']:
            fail.append('page %d is an ending but has choices' % n)
        if not p['kind'].startswith('end') and p['status'] != 'blank' and len(p['choices']) < 2:
            fail.append('page %d: a choice page needs at least two choices' % n)
        if p['status'] not in STATUS_NAMES:
            fail.append('page %d: status "%s" is not one of %s' % (n, p['status'], ', '.join(STATUS_NAMES)))
    if not any(p['kind'] == 'start' for p in pages.values()):
        fail.append('no page has kind "start"')
    if fail:
        return dict(fail=fail, warn=warn, info=info)
    roads, lens, prob, states, per_start = walk_all(book)
    reached = {n for n, _ in states}
    for n in sorted(pages):
        if n not in reached:
            fail.append('page %d (%s): no reader can reach it' % (n, pages[n]['title']))
    taken, stuck, open_at = set(), {}, {}
    for n, kk in states:
        st = unkey(kk)
        opens = [i for i, c in enumerate(pages[n]['choices']) if needs_ok(st, c['needs'], cfg)]
        taken.update((n, i) for i in opens)
        if pages[n]['kind'] == 'knot':
            kinds = {pages[pages[n]['choices'][i]['target']]['kind'] for i in opens}
            goes_on = any(not k.startswith('end') for k in kinds)
            if not goes_on and not (kinds & set(cfg['full_endings'])):
                stuck[n] = stuck.get(n, 0) + 1
    for n in sorted(reached):
        for i, c in enumerate(pages[n]['choices']):
            if (n, i) not in taken:
                fail.append('page %d: no reader can take "%s" (needs %s)' % (n, c['text'], c['needs']))
    for n, cnt in sorted(stuck.items()):
        warn.append('page %d (%s): %d reader sheets arrive with only early, trap or small endings open' % (n, pages[n]['title'], cnt))
    choice_pages = [p for p in pages.values() if p['choices']]
    endings = [p for p in pages.values() if p['kind'].startswith('end')]
    blanks = [p for p in pages.values() if p['status'] == 'blank' and not p['kind'].startswith('end')]
    unfinished = sum(v for e, v in roads.items() if e in {p['n'] for p in blanks})
    by_status = Counter(p['status'] for p in pages.values())
    dist = {2: 0, 3: 0, 4: 0}
    for p in choice_pages:
        dist[min(4, len(p['choices']))] += 1
    longest = max(d for (_, d) in lens)
    full = set(cfg['full_endings'])
    lo, hi = T['full_length']
    full_roads = sum(v for (e, d), v in lens.items() if pages[e]['kind'] in full)
    full_in = sum(v for (e, d), v in lens.items() if pages[e]['kind'] in full and lo <= d <= hi)
    kinds = Counter(p['kind'][4:] for p in endings)
    fav, obvious = [], []
    for n, p in sorted(pages.items()):
        if len(p['choices']) < 2 or p['kind'] == 'knot':
            continue
        sh = page_shares(book, n)
        if max(sh) > T['favourite']:
            fav.append((n, max(sh)))
        for c, v in zip(p['choices'], sh):
            if pages[c['target']]['kind'] == 'end:trap' and v < T['obvious_trap']:
                obvious.append((n, c['text']))
    for n, sh in fav:
        warn.append('page %d: one choice is predicted %d%% (a dull decision; make another more tempting)' % (n, sh * 100))
    for n, t in obvious:
        warn.append('page %d: the trap "%s" looks too obvious (predicted under %d%%)' % (n, t, T['obvious_trap'] * 100))
    for e, v in sorted(prob.items(), key=lambda x: -x[1]):
        if v > T['max_share'] and pages[e]['kind'].startswith('end'):
            warn.append('ending %d (%s) is predicted %.1f%% of readers (target: under %d%%)' % (e, pages[e]['title'], v * 100, T['max_share'] * 100))
    warn += check_periods(book)
    if longest > T['longest']:
        warn.append('the longest road is %d choice pages (target: %d at most)' % (longest, T['longest']))
    if not T['endings'][0] <= len(endings) <= T['endings'][1]:
        warn.append('%d endings (target %d to %d)' % (len(endings), T['endings'][0], T['endings'][1]))
    ncp = max(1, len(choice_pages))
    for p in blanks:
        warn.append('page %d is blank: a choice leads here, but it is not written yet' % p['n'])
    bal = balance(book)
    lo_p, hi_p = T.get('points_per_choice', [1, 2])
    off = sum(v for k, v in bal['points'].items() if not lo_p <= k <= hi_p)
    if off:
        warn.append('%d of %d choices give net points outside %d to %d: %s' % (off, bal['counted'], lo_p, hi_p,
                    ', '.join('%+d on %d' % (k, v) for k, v in sorted(bal['points'].items()) if not lo_p <= k <= hi_p)))
    if bal['counted'] and bal['item_choices'] / bal['counted'] < T.get('item_share', 0) * 0.8:
        warn.append('a thing carried on %d%% of choices (target about %d%%)' % (100 * bal['item_choices'] / bal['counted'], 100 * T.get('item_share', 0)))
    if T.get('end_stats') and abs(bal['end_stats']['p90'] - T['end_stats']) > 4:
        warn.append('the six stats add up to %d at the end for the readers who build most (90th percentile; target about %d)' % (bal['end_stats']['p90'], T['end_stats']))
    shut = [(k, v) for k, v in bal['gates'].items() if v[1] >= 20 and v[0] < 0.03 and pages[k[0]]['kind'] != 'knot']
    for (n, i), (r, cnt) in sorted(shut):
        warn.append('page %d: "%s" (needs %s) is open to %d%% of the readers who get there' % (n, pages[n]['choices'][i]['text'], pages[n]['choices'][i]['needs'], round(100 * r)))
    info += ['pages %d by status: %s; choice pages %d; endings %d' % (len(pages), ', '.join('%s %d' % (k, by_status.get(k, 0)) for k in STATUS_NAMES),
             len(choice_pages), len(endings)) + ('; roads that end at a blank page (unfinished): %d' % unfinished if blanks else ''),
             'choices %d; per page: 2 on %d%%, 3 on %d%%, 4 or more on %d%% (target %s)' % (sum(len(p['choices']) for p in choice_pages),
             *(round(100 * dist[k] / ncp) for k in (2, 3, 4)), ', '.join('%d' % round(100 * v) for v in T['choices'].values())),
             'endings by kind: %s (target %s)' % (', '.join('%s %d' % (k, kinds.get(k, 0)) for k in T['kinds']), ', '.join('%s %d' % kv for kv in T['kinds'].items())),
             'roads a reader can walk: %d; longest %d choice pages; full roads within %d to %d pages: %d%%' % (sum(roads.values()), longest, lo, hi,
             round(100 * full_in / max(1, full_roads))),
             'reader sheets explored: %d (only the parts of a sheet that a later choice reads), from %d starting characters (%s)' % (len(states), len(per_start), ', '.join(per_start)),
             'per choice: net points %s; a thing carried on %d%%; a loss on %d; the six stats at the end of a life: median %s, 90th percentile %s (target about %s)' % (
                 ', '.join('%+d x%d' % kv for kv in sorted(bal['points'].items())), round(100 * bal['item_choices'] / max(1, bal['counted'])), bal['loss_choices'],
                 bal['end_stats']['p50'], bal['end_stats']['p90'], T.get('end_stats', '-'))]
    return dict(fail=fail, warn=warn, info=info, roads=roads, lens=lens, prob=prob, dist=dist, kinds=dict(kinds), longest=longest, by_status=dict(by_status), balance=bal,
                endings=endings, choice_pages=choice_pages, fav=fav, obvious=obvious, states=len(states))


# ---- the map ---------------------------------------------------------------------------------------------------------
def layout(book):
    """A column and a row for every page, read left to right. Columns go by act: the stage is how many knots lie behind a page, the
    local step counts from the start of its act, and each act's knot gets a column of its own. Rows are sorted by where a page's
    parents are, which keeps most arrows short."""
    pages = book['pages']
    first = min(n for n, p in pages.items() if p['kind'] == 'start')
    stage, local = {first: 0}, {first: 0}
    changed, guard = True, 0
    while changed and guard < 10000:
        changed, guard = False, guard + 1
        for n in list(stage):
            for c in pages[n]['choices']:
                t = c['target']
                knot = pages[n]['kind'] == 'knot'
                st, ld = stage[n] + (1 if knot else 0), (0 if knot else local[n] + 1)
                if pages[t]['kind'] == 'knot':
                    st, ld = stage[n], 0
                if (stage.get(t, -1), local.get(t, -1)) < (st, ld):
                    stage[t], local[t] = st, ld; changed = True
    width = {}
    for n in stage:
        if pages[n]['kind'] != 'knot':
            width[stage[n]] = max(width.get(stage[n], 0), local[n] + 1)
    for n in stage:
        width.setdefault(stage[n], 0)
    offset, x = {}, 0
    for st in sorted(width):
        offset[st] = x; x += width[st] + 1
    col = {n: (offset[stage[n]] + width[stage[n]] if pages[n]['kind'] == 'knot' else offset[stage[n]] + local[n]) for n in stage}
    parents = {}
    for n, p in pages.items():
        for c in p['choices']:
            parents.setdefault(c['target'], set()).add(n)
    cols = {}
    for n, cc in col.items():
        cols.setdefault(cc, []).append(n)
    row = {}
    for cc in sorted(cols):
        nodes = cols[cc]
        nodes.sort(key=lambda n: (sum(row.get(p, 0) for p in parents.get(n, [])) / max(1, len(parents.get(n, []))), n))
        h = len(nodes)
        for i, n in enumerate(nodes):
            row[n] = i - (h - 1) / 2.0          # centred on 0
    return {n: {'col': col[n], 'row': row[n], 'stage': stage[n], 'knot_column': pages[n]['kind'] == 'knot'} for n in col}


# ---- analysis as JSON (for the HTML map) ----------------------------------------------------------------------------
def analysis(book, a=None, readers=20000):
    a = a or audit(book)
    pages = book['pages']
    out = dict(title=book['title'], fail=a['fail'], warn=a['warn'], info=a['info'], targets=book['config']['targets'])
    if a['fail']:
        return out
    pos = layout(book)
    per = periods(book)
    exp = {}
    visits, picks, ends = simulate(book, readers, expect=exp)
    sampled = sample_roads(book, readers)

    def summary(counter):              # mean, 10th and 90th percentile of one sheet value at one page
        tot = sum(counter.values()); vals = sorted(counter.elements())
        return [round(sum(vals) / tot, 2), vals[int(0.1 * (tot - 1))], vals[int(0.9 * (tot - 1))]]
    expected = {n: {k: summary(c) for k, c in e.items() if any(v for v in c)} for n, e in exp.items()}
    lens = {}
    for (e, d), v in a['lens'].items():
        lens.setdefault(str(d), {}); k = pages[e]['kind'][4:]; lens[str(d)][k] = lens[str(d)].get(k, 0) + v
    out.update(
        statuses=[dict(name=k, text=t, count=a['by_status'].get(k, 0)) for k, t in STATUSES],
        balance=dict((k, v) for k, v in a['balance'].items() if k != 'gates'),
        gates={'%d.%d' % k: [round(v[0], 3), v[1]] for k, v in a['balance']['gates'].items()},
        flags=[f for f in book.get('flags', []) if not f.get('done')],
        readers=readers, longest=a['longest'], dist={str(k): v for k, v in a['dist'].items()}, kinds=a['kinds'],
        roads_total=sum(a['roads'].values()), lengths=lens, states=a['states'],
        periods=[dict(letter=p['letter'], name=p.get('name', '')) for p in book['config'].get('periods', [])] or
                [dict(letter=L, name='') for L in sorted(set(per.values()))],
        pages={str(n): dict(pos.get(n, {}), period=per.get(n), visit=visits.get(n, 0) / readers, expect=expected.get(n, {}),
                            shares=[round(v, 3) for v in page_shares(book, n)] if p['choices'] else [],
                            taken=[picks.get((n, i), 0) / max(1, visits.get(n, 0)) for i in range(len(p['choices']))],
                            pulls=[pulls(c['text'], book['config']) for c in p['choices']])
               for n, p in pages.items()},
        endings=[dict(id=p['n'], title=p['title'], kind=p['kind'], status=p['status'], roads=a['roads'].get(p['n'], 0),
                      shortest=min([d for (e, d) in a['lens'] if e == p['n']] or [0]), longest=max([d for (e, d) in a['lens'] if e == p['n']] or [0]),
                      predicted=a['prob'].get(p['n'], 0), simulated=ends.get(p['n'], 0) / readers,
                      typical=(sampled.get(p['n']) or Counter()).most_common(1)[0][0] if sampled.get(p['n']) else '',
                      shortest_code=min(sampled.get(p['n']) or [''], key=len))
                 for p in sorted(a['endings'], key=lambda p: -a['prob'].get(p['n'], 0))])
    return out


def save_analysis(book, a, path, readers=20000):
    data = analysis(book, a, readers)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    return data


def report_markdown(book, a):
    """The numbers as a markdown report."""
    pages = book['pages']
    L = ['# %s: the tree in numbers' % book['title'], '', 'Made by tools/cyoa. Do not edit by hand.', '', '## Summary', '']
    L += ['- ' + x for x in a['info']] + ['']
    if a['fail']:
        return '\n'.join(L + ['## Failures', ''] + ['- ' + x for x in a['fail']] + [''])
    L += ['## Endings', '', '| Page | Ending | Kind | Status | Roads | Shortest | Longest | Predicted readers |', '|---|---|---|---|---|---|---|---|']
    for p in sorted(a['endings'], key=lambda p: (p['kind'], -a['prob'].get(p['n'], 0))):
        ds = [d for (e, d) in a['lens'] if e == p['n']]
        L.append('| %d | %s | %s | %s | %d | %s | %s | %.1f%% |' % (p['n'], p['title'], p['kind'][4:], p['status'], a['roads'].get(p['n'], 0),
                 min(ds) if ds else '-', max(ds) if ds else '-', 100 * a['prob'].get(p['n'], 0)))
    per, names = periods(book), period_names(book)
    L += ['', '## Eras (the letters in road codes)', '', '| Era | Name | Pages |', '|---|---|---|']
    for letter in sorted(set(per.values())):
        L.append('| %s | %s | %s |' % (letter, names.get(letter, ''), ' '.join(str(n) for n in sorted(k for k, v in per.items() if v == letter))))
    samples = sample_roads(book, 5000)
    L += ['', '## A typical road to each ending', '', 'From 5,000 simulated readers. Read one with `cyoa.py road PLAN CODE`, or paste it into tree.html.', '',
          '| Ending | Typical road | Readers |', '|---|---|---|']
    for p in sorted(a['endings'], key=lambda p: -a['prob'].get(p['n'], 0)):
        cnt = samples.get(p['n'])
        if cnt:
            code, v = cnt.most_common(1)[0]
            L.append('| %d %s | `%s` | %d |' % (p['n'], p['title'], code, sum(cnt.values())))
    L += ['', '## The rubric on each page', '', '| Page | Choice | Pulls | Predicted |', '|---|---|---|---|']
    for n, p in sorted(pages.items()):
        if len(p['choices']) < 2 or p['kind'] == 'knot':
            continue
        for c, v in zip(p['choices'], page_shares(book, n)):
            L.append('| %d | %s | %s | %d%% |' % (n, c['text'], ', '.join(pulls(c['text'], book['config'])) or '-', round(100 * v)))
    L += ['', '## Warnings', ''] + (['- ' + w for w in a['warn']] or ['None.']) + ['']
    return '\n'.join(L)


# ---- road codes: letters for time, numbers for choices ----------------------------------------------------------------
# A road is written as the eras of the reader's life in order (A, B, C, ...), each followed by the choices made in it, two digits each
# (the choice's place on its page, from 01). An era with no choices is written as its bare letter: time passed and the reader "slept"
# through it. Example: A0102B01C03DE0201F01 = in era A choices 1 then 2; B choice 1; C choice 3; slept through D; E choices 2 then 1; F 1.
# A code decodes to exactly one road, from the start page. Choices are only ever added at the end of a page, never reordered, so old
# codes stay true as the book grows (the same rule as page numbers).
LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'


def topo_order(book):
    pages = book['pages']
    indeg = {n: 0 for n in pages}
    for p in pages.values():
        for c in p['choices']:
            indeg[c['target']] = indeg.get(c['target'], 0) + 1
    todo = [n for n, d in indeg.items() if d == 0]
    order = []
    while todo:
        n = todo.pop(0); order.append(n)
        for c in pages[n]['choices']:
            indeg[c['target']] -= 1
            if indeg[c['target']] == 0:
                todo.append(c['target'])
    return order


def periods(book):
    """The era letter of every page. config "periods": [{"letter": "A", "name": "...", "pages": [ids that open the era]}, ...].
    A page not listed takes the latest era among the pages that lead to it. With no periods in the config, each act is a letter and
    each knot is the next letter (from the layout)."""
    pages, cfg = book['pages'], book['config']
    spec = cfg.get('periods')
    if not spec:
        pos = layout(book)
        out = {}
        for n, v in pos.items():
            out[n] = LETTERS[min(25, v['stage'] * 2 + (1 if pages[n]['kind'] == 'knot' else 0))]
        return out
    fixed = {}
    for per in spec:
        for n in per.get('pages', []):
            fixed[int(n)] = per['letter']
    parents = {}
    for n, p in pages.items():
        for c in p['choices']:
            parents.setdefault(c['target'], []).append(n)
    out = {}
    first = min(n for n, p in pages.items() if p['kind'] == 'start')
    for n in topo_order(book):
        if n in fixed:
            out[n] = fixed[n]
        else:
            ps = [out[p] for p in parents.get(n, []) if p in out]
            out[n] = max(ps) if ps else spec[0]['letter'] if n == first else spec[0]['letter']
    return out


def period_names(book):
    return {p['letter']: p.get('name', '') for p in book['config'].get('periods', [])}


def encode(book, road, per=None):
    """road: [(page, choice index from 0), ...] from the start page -> 'A0102B01CD03...'."""
    per = per or periods(book)
    groups = {}
    for n, i in road:
        groups.setdefault(per[n], []).append(i + 1)
    if not groups:
        return ''
    last = max(groups)
    out = []
    for L in LETTERS[:LETTERS.index(last) + 1]:
        out.append(L + ''.join('%02d' % v for v in groups.get(L, [])))
    return ''.join(out)


def decode(book, code, per=None):
    """'A0102B01...' -> [(page, choice index from 0), ...] and the page it ends on. Raises ValueError if the code is not a road."""
    per = per or periods(book)
    pages = book['pages']
    n = min(k for k, p in pages.items() if p['kind'] == 'start')
    road = []
    for L, digits in re.findall(r'([A-Z])(\d*)', code.strip().upper()):
        if len(digits) % 2:
            raise ValueError('era %s: choices are two digits each ("%s")' % (L, digits))
        for k in range(0, len(digits), 2):
            i = int(digits[k:k + 2]) - 1
            if per.get(n) != L:
                raise ValueError('page %d (%s) is in era %s, but the code is at era %s' % (n, pages[n]['title'], per.get(n), L))
            if not 0 <= i < len(pages[n]['choices']):
                raise ValueError('page %d (%s) has no choice %02d' % (n, pages[n]['title'], i + 1))
            road.append((n, i)); n = pages[n]['choices'][i]['target']
    return road, n


def road_sheet(book, road):
    """Replay a road: the sheet at the end, and the first choice whose needs were not met (or None)."""
    cfg, pages = book['config'], book['pages']
    s = start_state(cfg)
    for n, i in road:
        c = pages[n]['choices'][i]
        if not needs_ok(s, c['needs'], cfg):
            return s, (n, i)
        s = apply(s, c['effects'], cfg)
    return s, None


def sample_roads(book, readers=20000, seed=7):
    """Simulated readers' roads, by ending: {ending: Counter(code)}. Used to name a typical road for each ending."""
    cfg, pages = book['config'], book['pages']
    per = periods(book)
    rnd = random.Random(seed)
    first = min(n for n, p in pages.items() if p['kind'] == 'start')
    out = {}
    for _ in range(readers):
        n, s, road = first, start_state(cfg), []
        while pages[n]['choices'] and len(road) < 500:
            op = [(i, c) for i, c in enumerate(pages[n]['choices']) if needs_ok(s, c['needs'], cfg)]
            if not op:
                break
            i, c = rnd.choices(op, [score(book, n, c) for _, c in op])[0]
            road.append((n, i)); s = apply(s, c['effects'], cfg); n = c['target']
        out.setdefault(n, Counter())[encode(book, road, per)] += 1
    return out


def check_periods(book):
    """Warnings: a choice that goes back in time (to an earlier era)."""
    per, pages = periods(book), book['pages']
    warn = []
    for n, p in sorted(pages.items()):
        for c in p['choices']:
            if per.get(c['target'], 'A') < per.get(n, 'A'):
                warn.append('page %d (era %s) -> page %d (era %s): a choice goes back in time' % (n, per[n], c['target'], per[c['target']]))
    return warn


# ---- editing the tree (insert, cull, retarget, status) and creative flags -------------------------------------------------
# Each edit changes the book in memory and returns flags: things a writer must look at because of it (a page whose text no longer
# leads into its choices, a new page to write, a page left with one choice). save_markdown() writes the plan back; flags are kept in
# a JSON file beside the plan (FLAGS_NAME) until marked done.
FLAGS_NAME = 'flags.json'


def flag(page, kind, note):
    """kind: write (a page to write or finish), text (a page's text must change to fit its choices), check (look at it), balance."""
    import datetime
    return dict(page=page, kind=kind, note=note, at=datetime.date.today().isoformat(), done=False)


def retired(book):
    return set(book['config'].get('retired', []))


def next_id(book):
    taken = set(book['pages']) | retired(book)
    n = max(taken) + 1 if taken else 1
    return n


def insert(book, parent, choice_text, title, kind='page', plot='', status='sketch', needs='', effects=None, choices=None, page_id=None):
    """Add a page after `parent`, reached by a new choice there. choices: a list of 'target text (needs) {effects}' strings for
    the new page (targets that do not exist become blank pages). Returns (new id, flags)."""
    pages = book['pages']
    if parent not in pages:
        raise ValueError('page %d is not in the book' % parent)
    n = page_id or next_id(book)
    if n in pages and pages[n]['status'] != 'blank':
        raise ValueError('page %d already exists' % n)
    if n in retired(book):
        raise ValueError('page %d is retired; numbers are never reused' % n)
    pages[n] = dict(n=n, title=title, kind=kind, status=status, plot=plot, choices=[parse_choice(c) for c in (choices or [])])
    pages[parent]['choices'].append(dict(target=n, text=choice_text, needs=needs or '', effects=effects or []))
    add_blanks(pages)
    fl = [flag(parent, 'text', 'new choice "%s" (to page %d): the page should lead into it' % (choice_text, n)),
          flag(n, 'write', 'new page "%s" (%s): %s' % (title, status, plot or 'no plot yet'))]
    fl += [flag(c['target'], 'write', 'blank page: page %d leads here ("%s")' % (n, c['text'])) for c in pages[n]['choices'] if pages[c['target']]['status'] == 'blank']
    return n, fl


def retarget(book, page, index, new_target):
    """Point choice `index` (from 0) on `page` somewhere else."""
    c = book['pages'][page]['choices'][index]
    old, c['target'] = c['target'], new_target
    add_blanks(book['pages'])
    return [flag(page, 'text', 'choice "%s" now goes to page %d (was %d): check the page still leads into it' % (c['text'], new_target, old))]


def cull(book, n, to=None):
    """Remove page n and retire its number. Choices that led to it go to `to`, or are dropped (a page left with one choice is flagged)."""
    pages = book['pages']
    if n not in pages:
        raise ValueError('page %d is not in the book' % n)
    fl = []
    del pages[n]
    for p in pages.values():
        keep = []
        for c in p['choices']:
            if c['target'] == n:
                if to:
                    c['target'] = to; keep.append(c)
                    fl.append(flag(p['n'], 'text', 'choice "%s" now goes to page %d (page %d was culled)' % (c['text'], to, n)))
                else:
                    fl.append(flag(p['n'], 'text', 'choice "%s" removed (page %d was culled)' % (c['text'], n)))
            else:
                keep.append(c)
        p['choices'] = keep
        if not p['kind'].startswith('end') and p['status'] != 'blank' and len(keep) < 2:
            fl.append(flag(p['n'], 'check', 'only %d choice left: add one, or make it an ending' % len(keep)))
    book['config'].setdefault('retired', [])
    if n not in book['config']['retired']:
        book['config']['retired'] = sorted(book['config']['retired'] + [n])
    return fl


def set_status(book, n, status):
    if status not in STATUS_NAMES:
        raise ValueError('status must be one of %s' % ', '.join(STATUS_NAMES))
    old = book['pages'][n]['status']; book['pages'][n]['status'] = status
    fl = []
    if status_rank(status) < status_rank(old):
        fl.append(flag(n, 'check', 'status went down, %s to %s' % (old, status)))
    if status == 'polished':
        fl.append(flag(n, 'check', 'polished: confirm every spoken line has a speaker and the narration guide is ready'))
    return fl


def save_markdown(book, path, block='tree'):
    """Write the pages back into the plan's fenced block, keeping the text around it."""
    text = open(path, encoding='utf-8').read()
    m = re.search(r'```%s\n.*?```' % re.escape(block), text, re.S)
    new = to_markdown_block(book, block)
    open(path, 'w', encoding='utf-8').write(text[:m.start()] + new + text[m.end():])


def flags_path(plan_path):
    return os.path.join(os.path.dirname(os.path.abspath(plan_path)), FLAGS_NAME)


def load_flags(plan_path):
    p = flags_path(plan_path)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else []


def save_flags(plan_path, flags):
    seen, out = set(), []
    for f in flags:                                   # one open flag per (page, note)
        k = (f['page'], f['note'], f['done'])
        if k not in seen:
            seen.add(k); out.append(f)
    with open(flags_path(plan_path), 'w', encoding='utf-8') as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    return out


def quick_check(book):
    """Fast structural checks after an edit (no full walk): missing targets, endings with choices, choice pages with one choice,
    unknown statuses, choices that go back in time. Returns a list of strings."""
    out = []
    for n, p in sorted(book['pages'].items()):
        if p['status'] not in STATUS_NAMES:
            out.append('page %d: unknown status %s' % (n, p['status']))
        if p['kind'].startswith('end') and p['choices']:
            out.append('page %d is an ending but has choices' % n)
        if not p['kind'].startswith('end') and p['status'] != 'blank' and len(p['choices']) < 2:
            out.append('page %d has %d choice(s)' % (n, len(p['choices'])))
    try:
        out += check_periods(book)
    except Exception as e:                            # a loop in the tree, for example
        out.append('eras: %s' % e)
    return out
