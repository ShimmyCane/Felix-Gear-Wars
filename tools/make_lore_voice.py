#!/usr/bin/env python3
"""Record the Lore chapters with a narrator and a voice for each character (Kokoro-82M, on this computer).

Reads each chapter's published text (lore/books/<book>/published/current/chapter-NN.md) and writes:
  audio/lore/<book>-chNN.mp3    the chapter, read aloud
  audio/lore/<book>-chNN.json   when each paragraph starts and ends, and where the sound cues are (the Lore page uses it to
                                follow along, to play the synthesized sounds, and to bring the music up in the pauses)

How a chapter is read:
- The narrator (bm_fable, British English) says the chapter title, then reads the narration.
- Words inside quotes are spoken by the character who says them, in that character's voice (tools/lore_voices.json).
  The speaker is worked out from the text ("said Oda", "Nell asked", "she said", who the paragraph is about, and whose
  turn it is). Where that guess is wrong, lore/books/<book>/speakers.json names the speaker: {"03": {"Who is that?": "Nell"}}
  (chapter, then the first words of the quote). "Narrator" there means the narrator reads it (a thought, a quoted word).
- Sound words that stand alone in italics (*Tick.*, *DING! DING!*) are not read out: the voice leaves a gap and the Lore page
  plays a synthesized sound there.
- Pauses: a short one between speakers, a longer one between paragraphs, longer still at a scene break (---), after the
  title, and before the last paragraph (the hook into the next chapter).

Setup: see the header of tools/make_voice.py (the model stays outside the repo).
Run:
  python3 -I tools/make_lore_voice.py --plan --book 1            # no model needed: shows who says each line, to check
  python3 -I tools/make_lore_voice.py --model <dir> --book 1 [--force] [chapters...]
A chapter is skipped when its text, its cast and this script's settings are unchanged (the hash is kept in the .json).
"""
import argparse, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice_lib as V  # noqa: E402

ROOT = V.ROOT
BOOKS = {1: ('book-1-the-waking-heart', 'book1'), 2: ('book-2-the-gear-works', 'book2'), 3: ('book-3-the-lanes', 'book3'),
         4: ('book-4-the-newcomer', 'book4')}     # book 4: one recording per page (the text before '## Choices')
VERSION = 3                    # bump when the way chapters are read changes, so every chapter is recorded again
PIECE_GAP = 0.12               # between two speakers inside a paragraph
PARA_GAP = 0.5                 # between paragraphs
TALK_GAP = 0.32                # between two paragraphs of back-and-forth dialogue
SCENE_GAP = 1.3                # at a scene break (---)
TITLE_GAP = 1.1                # after "Chapter 3. The Whistle Thief."
HOOK_GAP = 0.6                 # extra, before the last paragraph
VERBS = (r'said|asked|called|whispered|shouted|cried|gasped|grumbled|squeaked|breathed|muttered|rumbled|yelled|added|agreed|'
         r'sighed|replied|answered|laughed|sniffed|snapped|told|repeated|insisted|announced|roared|boomed|hissed|murmured|'
         r'admitted|offered|explained|declared|whimpered|snorted|chuckled|went on|began|sang|counted|croaked|puffed|wailed|'
         # the same in the present tense (book 4 is told in the present: "says Oda")
         r'says|asks|calls|whispers|shouts|cries|grumbles|mutters|adds|replies|answers|laughs|sniffs|snaps|tells|roars|'
         r'snorts|sighs|murmurs|goes on|sings|counts')


# ---- reading a chapter ---------------------------------------------------------------------------------------------
def read_chapter(path):
    """(title, [(paragraph, scene break before it)]). The paragraphs match tools/make_lore.py's, one for one."""
    lines = open(path, encoding='utf-8').read().split('\n## Choices')[0].split('\n')   # book 4: the choices are buttons, not read
    title = re.sub(r'^#\s*((Chapter|Page) \d+:\s*)?', '', lines[0]).strip()    # an epilogue keeps "Epilogue: ..." here
    out, scene = [], False
    for block in re.split(r'\n\s*\n', '\n'.join(lines[1:])):
        b = block.strip()
        if not b or b.startswith('*Read it aloud'):
            continue
        if set(b) <= set('-*_ '):
            scene = True
            continue
        out.append((' '.join(b.split()), scene))
        scene = False
    return title, out


class Cast:
    def __init__(self, book_cast):
        self.chars = book_cast['cast']
        self.narrator = book_cast['narrator']
        names = {}
        for name, c in self.chars.items():
            names[name] = name
            for a in c.get('aliases', []):
                names[a] = name
        self.names = names
        alts = sorted(names, key=len, reverse=True)
        self.name_re = '(' + '|'.join(('[Tt]he ' + re.escape(a[4:])) if a.startswith('the ') else re.escape(a) for a in alts) + ')'

    def pron(self, name):
        return self.chars.get(name, {}).get('pron')

    def mentioned(self, text):
        """Cast members named in text, in order."""
        return [self.name(m.group(1)) for m in re.finditer(r'(?<![\w])' + self.name_re + r'(?![\w])', text)]

    def name(self, found):
        """The cast name for a name found in the text ('The wall' -> 'Walking Wall')."""
        return self.names.get(found) or self.names.get('the ' + found[4:], found)


def split_cues(text):
    """Replace stand-alone sound words in italics with cue markers \x01name:n\x01."""
    def rep(m):
        before = text[:m.start()]
        tail = re.split(r'[.!?]["\s]*\s|^', before)[-1]          # what comes before it in the same sentence
        c = V.cue_for(m.group(1))
        if c and not re.search(r'\w', tail):
            return '\x01%s:%d\x01' % c
        return m.group(0)
    return re.sub(r'\*([^*]+)\*', rep, text)


def attribute(paras, cast, overrides):
    """For each paragraph: a list of pieces ('narr', text) / ('voice', name, text, how) / ('cue', name, n)."""
    history = []                                                 # speakers so far in this chapter, in order
    prev_names = []                                              # who the last paragraph's narration was about
    result = []
    for text, scene in paras:
        t = split_cues(text.replace('“', '"').replace('”', '"'))
        parts = re.split(r'("[^"]*")', t)
        quotes = [i for i, p in enumerate(parts) if p.startswith('"') and p.endswith('"') and len(p) >= 2]
        who = {}
        narr_all = ' '.join(p for i, p in enumerate(parts) if i not in quotes)
        for qi in quotes:
            q = parts[qi][1:-1].strip()
            after = parts[qi + 1] if qi + 1 < len(parts) else ''
            before = parts[qi - 1] if qi > 0 else ''
            key = next((k for k in overrides if re.sub(r'\s+', ' ', q).startswith(k)), None)
            if key:
                who[qi] = (overrides[key], 'override'); continue
            m = re.match(r'^\s*[,.!?]?\s*(?:' + VERBS + r')\s+(?:\w+\s+)?' + cast.name_re + r'(?![\w])', after) or \
                re.match(r'^\s*[,.!?]?\s*' + cast.name_re + r'\s+(?:\w+\s+)?(?:' + VERBS + r')\b', after)
            if m:
                who[qi] = (cast.name(m.group(1)), 'said'); continue
            m = re.search(r'(?:^|[.!?]\s+)(?:(?:Then|And|But|So)\s+)?' + cast.name_re + r'(?![\w])[^."!?]*\b(?:' + VERBS + r')\b[^."!?]*$', before)
            if m:
                who[qi] = (cast.name(m.group(1)), 'said'); continue
            m = re.match(r'^\s*[,.!?]?\s*(he|she|they|it)\s+(?:\w+\s+)?(?:' + VERBS + r')\b', after, re.I) or \
                re.match(r'^\s*[,.!?]?\s*(?:' + VERBS + r')\s+(he|she|they|it)\b', after, re.I) or \
                re.search(r'(?:^|[.!?]\s+)(?:(?:Then|And|But|So)\s+)?(he|she|they|it)\b[^."!?]*\b(?:' + VERBS + r')\b[^."!?]*$', before, re.I)
            pron = m.group(1) if m else None
            if pron:
                pron = pron.lower()
                cands = [n for n in reversed(cast.mentioned(''.join(parts[:qi]))) if cast.pron(n) == pron] + \
                        [n for n in reversed(prev_names) if cast.pron(n) == pron] + \
                        [n for n in reversed(history) if cast.pron(n) == pron]
                if cands:
                    who[qi] = (cands[0], 'pronoun'); continue
        # quotes with no attribution: same speaker as the paragraph's other lines, then who the paragraph is about, then turns
        for qi in quotes:
            if qi in who:
                continue
            near = [who[j][0] for j in sorted(who, key=lambda j: abs(j - qi))]
            if near:
                who[qi] = (near[0], 'paragraph'); continue
            lead = ' '.join(p for i, p in enumerate(parts[:qi]) if i not in quotes)
            subj = [cast.name(m.group(1)) for m in re.finditer(r'(?:^|[.!?]\s+)(?:(?:Then|And|But|So)\s+)?' + cast.name_re + r'(?![\w])', lead.strip())]
            if subj:
                who[qi] = (subj[0], 'subject'); continue
            if len(history) >= 2 and history[-2] != history[-1]:
                who[qi] = (history[-2], 'turn'); continue
            who[qi] = (None, 'unknown')
        pieces = []
        for i, p in enumerate(parts):
            if i in quotes:
                name, how = who[i]
                pieces.append(('voice', name, p[1:-1], how))
                if name and name != 'Narrator' and (not history or history[-1] != name):
                    history.append(name)
            else:
                for j, s in enumerate(p.split('\x01')):
                    if j % 2 == 1:
                        n, c = s.split(':'); pieces.append(('cue', n, int(c)))
                    elif re.search(r'\w', s):
                        pieces.append(('narr', s))
        result.append((pieces, scene, bool(quotes) and parts[0].strip() == ''))
        prev_names = cast.mentioned(narr_all) or prev_names if not quotes else cast.mentioned(narr_all)
    return result


def chapter_plan(book, n, cast_all):
    folder, _ = BOOKS[book]
    path = os.path.join(ROOT, 'lore', 'books', folder, 'published', 'current', 'chapter-%02d.md' % n)
    title, paras = read_chapter(path)
    spk = os.path.join(ROOT, 'lore', 'books', folder, 'speakers.json')
    overrides = (json.load(open(spk, encoding='utf-8')) if os.path.exists(spk) else {}).get('%02d' % n, {})
    cast = Cast(cast_all['books'][str(book)])
    return title, paras, attribute(paras, cast, overrides), cast, overrides


def show_plan(book, chapters, cast_all, only_guesses):
    for n in chapters:
        title, paras, plan, cast, _ = chapter_plan(book, n, cast_all)
        print('\n=== Book %d, chapter %d: %s' % (book, n, title))
        for k, (pieces, scene, _) in enumerate(plan):
            for p in pieces:
                if p[0] == 'voice' and (not only_guesses or p[3] in ('subject', 'turn', 'unknown')):
                    print('  p%-3d %-18s %-9s "%s"' % (k + 1, p[1] or 'NARRATOR?', p[3], p[2][:70]))
                elif p[0] == 'cue' and not only_guesses:
                    print('  p%-3d [cue %s x%d]' % (k + 1, p[1], p[2]))


# ---- recording ----------------------------------------------------------------------------------------------------
def spoken(text, cast_all):
    s = V.respell(text, cast_all).strip()
    s = re.sub(r'^[\s,.;:!?)]+', '', s)
    s = re.sub(r',\s*$', '.', s)                                  # "I'm tired," said Oda: the line ends as a sentence
    return s


def chapter_files(book, n):
    folder, bid = BOOKS[book]
    out = os.path.join(ROOT, 'audio', 'lore', '%s-ch%02d.mp3' % (bid, n))
    return out, out[:-4] + '.json'


def chapter_hash(book, n, cast_all, overrides):
    """What a recording depends on: the text, the cast, the respellings, the speaker fixes, and this tool's settings."""
    folder, _ = BOOKS[book]
    src = open(os.path.join(ROOT, 'lore', 'books', folder, 'published', 'current', 'chapter-%02d.md' % n), encoding='utf-8').read()
    return V.text_hash(VERSION, V.LANG, src, json.dumps(cast_all['books'][str(book)], sort_keys=True),
                       json.dumps(cast_all.get('PRONOUNCE', {}), sort_keys=True), json.dumps(overrides, sort_keys=True))


def chapter_status(book, n, cast_all):
    """'ok', 'missing' or 'stale' (the recording no longer matches what it was made from)."""
    out, meta_path = chapter_files(book, n)
    if not os.path.exists(out):
        return 'missing'
    try:
        old = json.load(open(meta_path)).get('hash') if os.path.exists(meta_path) else None
    except ValueError:
        old = None
    _, _, _, _, overrides = chapter_plan(book, n, cast_all)
    return 'ok' if old == chapter_hash(book, n, cast_all, overrides) else 'stale'


def record(kokoro, book, n, cast_all, force):
    title, paras, plan, cast, overrides = chapter_plan(book, n, cast_all)
    out, meta_path = chapter_files(book, n)
    h = chapter_hash(book, n, cast_all, overrides)
    if not force and chapter_status(book, n, cast_all) == 'ok':
        print('skip', out); return
    nar = cast.narrator
    chunks, t = [], 0.0

    def add(a):
        nonlocal t
        chunks.append(a); t += len(a) / V.SR

    def say(text, voice=None):
        s = spoken(text, cast_all)
        if not s:
            return
        if voice and voice in cast.chars:
            c = cast.chars[voice]
            add(V.speak(kokoro, s, c['voice'], nar['speed'] * c.get('speed', 1.0), c.get('pitch', 0)))
        else:
            add(V.speak(kokoro, s, nar['voice'], nar['speed']))

    add(V.silence(0.3))
    say(re.sub(r'^Epilogue:\s*', 'Epilogue. ', title) + '.' if title.startswith('Epilogue') else '%s %d. %s.' % ('Page' if book == 4 else 'Chapter', n, title))
    title_span = [0.3, round(t, 2)]
    add(V.silence(TITLE_GAP))
    spans, cues, last_talk = [], [], False
    for k, (pieces, scene, talk) in enumerate(plan):
        if k:
            gap = SCENE_GAP if scene else (TALK_GAP if (talk and last_talk) else PARA_GAP)
            if k == len(plan) - 1:
                gap += HOOK_GAP
            add(V.silence(gap))
        start = t
        for j, p in enumerate(pieces):
            if j:
                add(V.silence(PIECE_GAP))
            if p[0] == 'cue':
                cues.append([round(t + 0.05, 2), p[1], p[2]])
                add(V.silence(0.05 + (p[2] - 1) * V.CUE_GAP + V.CUE_TAIL))
            elif p[0] == 'voice':
                say(p[2], p[1])
            else:
                say(p[1])
        spans.append([round(start, 2), round(t, 2)])
        last_talk = talk
    add(V.silence(0.6))
    audio = __import__('numpy').concatenate(chunks)
    V.write_mp3(audio, out)
    meta = {'hash': h, 'duration': round(t, 2), 'title': title_span, 'paras': spans, 'cues': cues,
            'voices': sorted({p[1] for pieces, _, _ in plan for p in pieces if p[0] == 'voice' and p[1] and p[1] != 'Narrator'})}
    with open(meta_path, 'w') as f:
        json.dump(meta, f, separators=(',', ':'))
    old_stamp = out + '.src'
    if os.path.exists(old_stamp):
        os.unlink(old_stamp)                                     # the old text stamp; the .json's hash replaces it
    print('recorded', out, round(t, 1), 's,', len(meta['voices']), 'voices,', len(cues), 'cues', flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', help='folder with model_q8.onnx and voices.npz')
    ap.add_argument('--book', type=int, default=1, choices=sorted(BOOKS))
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--plan', action='store_true', help='show who says each line, without recording')
    ap.add_argument('--guesses', action='store_true', help='with --plan: only the lines whose speaker is a guess')
    ap.add_argument('chapters', nargs='*', type=int)
    a = ap.parse_args()
    folder, _ = BOOKS[a.book]
    cur = os.path.join(ROOT, 'lore', 'books', folder, 'published', 'current')
    have = sorted(int(m.group(1)) for f in (os.listdir(cur) if os.path.isdir(cur) else []) for m in [re.match(r'chapter-(\d+)\.md$', f)] if m)
    if not have:
        raise SystemExit('Book %d has no published chapters yet.' % a.book)
    chapters = a.chapters or have
    cast_all = V.load_cast()
    if a.plan:
        show_plan(a.book, chapters, cast_all, a.guesses); return
    if not a.model:
        raise SystemExit('--model is needed to record (or use --plan)')
    kokoro = V.load_kokoro(a.model)
    os.makedirs(os.path.join(ROOT, 'audio', 'lore'), exist_ok=True)
    for n in chapters:
        record(kokoro, a.book, n, cast_all, a.force)


if __name__ == '__main__':
    main()
