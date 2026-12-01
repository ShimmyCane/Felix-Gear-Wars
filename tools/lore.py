#!/usr/bin/env python3
"""One command for the chapter books. Edit the text by hand, then use these steps (the diagram is
planning/schematics/lore-workflow.svg).

  python3 -I tools/lore.py check              # 1. is the text consistent? (pronouns, old names, speaker fixes)
  python3 -I tools/lore.py publish 3 "note"   # 2. publish book 3: checks first, archives the old version, rebuilds the Lore page
  python3 -I tools/lore.py voices 3           # 3. who says each line (only the guesses); fix wrong ones in lore/books/<book>/speakers.json
  python3 -I tools/lore.py record 3 --model <dir> [chapters]   # 4. record what changed, then rebuild the Lore page
  python3 -I tools/lore.py status             # what still needs recording (chapters and story cards)
  python3 -I tools/lore.py test 3 [--page]    # test the book end to end: words, narration, the Lore page (tools/write_check.py)
  Book 4 is a choose-your-own-adventure: one file per page; its plan is checked with tools/lore_cyoa.py (lore.py test 4 runs it).

Where to edit:
  the story          lore/books/<book>/drafts/chapter-NN-draft-3.md   (never published/: publishing copies over it)
  a character voice  tools/lore_voices.json
  who says a line    lore/books/<book>/speakers.json
  story cards        js/data.js (F.STORIES, F.B2_STORIES, F.B3_STORIES); record with tools/make_voice.py

Each step calls the tool that does the work (lore_check.py, publish_lore.py, make_lore_voice.py, make_lore.py, audio_status.py),
so those still work on their own.
"""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PY = [sys.executable, '-I']


def run(*args):
    print('$', ' '.join(os.path.basename(a) if a.endswith('.py') else a for a in args), flush=True)
    return subprocess.run(PY + [os.path.join(HERE, args[0])] + list(args[1:])).returncode


def main():
    a = sys.argv[1:]
    if not a or a[0] in ('-h', '--help', 'help'):
        print(__doc__); return 0
    step, rest = a[0], a[1:]
    if step == 'check':
        return run('lore_check.py', *rest)
    if step == 'publish':
        if not rest:
            raise SystemExit('Which book? python3 -I tools/lore.py publish 3 "what changed"')
        book, note = rest[0], ' '.join(rest[1:]) or 'no note'
        if run('lore_check.py', '--quiet', '--before-publish') not in (0,):
            raise SystemExit('Not published: fix the errors above first (python3 -I tools/lore.py check).')
        if run('publish_lore.py', book, '--note', note):
            return 1
        return run('make_lore.py')
    if step == 'voices':
        if not rest:
            raise SystemExit('Which book? python3 -I tools/lore.py voices 3')
        return run('make_lore_voice.py', '--plan', '--guesses', '--book', *rest)
    if step == 'record':
        if not rest:
            raise SystemExit('Which book? python3 -I tools/lore.py record 3 --model <dir>')
        if run('make_lore_voice.py', '--book', *rest):
            return 1
        return run('make_lore.py')
    if step == 'status':
        return run('audio_status.py', *rest)
    if step == 'test':
        return run('write_check.py', *(rest or ['all']))
    raise SystemExit('Unknown step "%s". Steps: check, publish, voices, record, status, test.' % step)


if __name__ == '__main__':
    sys.exit(main() or 0)
