#!/usr/bin/env python3
"""Record the Lore chapters (book 1, The Keeper of the Wheel) with the narrator voice, the same Kokoro setup as tools/make_voice.py.

Reads each chapter's published text (lore/books/<book>/published/current/chapter-NN.md) and writes audio/lore/<book>-chNN.mp3.
Each paragraph is spoken on its own, with a short pause between paragraphs, so a long chapter stays steady.
Setup: see the header of tools/make_voice.py (the model stays outside the repo).

Run: python3 -I tools/make_lore_voice.py --model <dir with model_q8.onnx and voices.npz> [--book 1|2] [--force] [--speed 0.9] [chapters...]
"""
import argparse, glob, os, re, subprocess, tempfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SR = 24000
BOOKS = {1: ('book-1-the-waking-heart', 'book1'), 2: ('book-2-the-gear-works', 'book2')}
PAUSE = 0.45


def paragraphs(path):
    text = open(path, encoding='utf-8').read()
    out = []
    for block in re.split(r'\n\s*\n', text):
        b = block.strip()
        if not b or b.startswith('#') or b.startswith('*Read it aloud') or set(b) <= set('-*_ '):
            continue
        b = re.sub(r'[*_]', '', b)           # speak the words, not the markup
        out.append(b)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', required=True)
    ap.add_argument('--voice', default='bm_fable')
    ap.add_argument('--speed', type=float, default=0.9)
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--book', type=int, default=1, choices=sorted(BOOKS))
    ap.add_argument('chapters', nargs='*', type=int)
    a = ap.parse_args()
    BOOK, BOOK_ID = BOOKS[a.book]
    from kokoro_onnx import Kokoro
    import soundfile as sf
    kokoro = Kokoro(os.path.join(a.model, 'model_q8.onnx'), os.path.join(a.model, 'voices.npz'))
    os.makedirs(os.path.join(ROOT, 'audio', 'lore'), exist_ok=True)
    chapters = a.chapters or list(range(1, 11))
    for n in chapters:
        src = os.path.join(ROOT, 'lore', 'books', BOOK, 'published', 'current', 'chapter-%02d.md' % n)
        out = os.path.join(ROOT, 'audio', 'lore', '%s-ch%02d.mp3' % (BOOK_ID, n))
        stamp = out + '.src'
        text = '\n'.join(paragraphs(src))
        if not a.force and os.path.exists(out) and os.path.exists(stamp) and open(stamp).read() == text:
            print('skip', out); continue
        parts = []
        gap = np.zeros(int(SR * PAUSE), dtype=np.float32)
        for p in paragraphs(src):
            audio, sr = kokoro.create(p, voice=a.voice, speed=a.speed, lang='en-us')
            parts += [audio.astype(np.float32), gap]
        audio = np.concatenate(parts)
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp:
            sf.write(tmp.name, audio, SR)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp.name, '-ac', '1', '-b:a', '48k', out], check=True)
        os.unlink(tmp.name)
        open(stamp, 'w').write(text)
        print('recorded', out, round(len(audio) / SR, 1), 's', flush=True)


if __name__ == '__main__':
    main()
