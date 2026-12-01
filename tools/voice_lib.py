"""Shared narration helpers for tools/make_voice.py (story cards) and tools/make_lore_voice.py (the chapter books).

Everything here runs on this computer with Kokoro-82M (kokoro-onnx). Nothing is sent to a voice service.

- The cast and their voices live in tools/lore_voices.json (narrator per book, one voice per character, blends allowed).
- Text is cleaned for speaking: name respellings (PRONOUNCE in lore_voices.json), shouted CAPITALS made normal, markup removed.
- Sound words that stand alone in italics (*Tick.*, *DING! DING!*) become cues: the voice leaves a gap, and the Lore page
  plays a synthesized sound there (js/audio.js, 's_' sounds). No sound files are made.
- Each spoken piece is levelled to the same loudness, so the narrator and every character sound equally loud.
"""
import json, os, re, subprocess, tempfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SR = 24000
LANG = 'en-gb'                      # the narrator (bm_fable) is a British voice, and the books use British spelling
TARGET_RMS = 10 ** (-20 / 20)       # each piece is levelled to about -20 dBFS
PEAK = 10 ** (-1.5 / 20)            # and never peaks above -1.5 dBFS
CUE_GAP = 0.42                      # seconds between repeated cue sounds (DING! DING! DING!)
CUE_TAIL = 0.55                     # seconds of room after the last cue sound

# Sound words that become cues when they stand alone in italics. (pattern on the lower-cased words, cue name, the word counted)
CUES = [
    (r'(tick[-\s.,!]*)+', 'tick', 'tick'),
    (r'(click[\s.,!]*)+', 'click', 'click'), (r'(clack[\s.,!]*)+', 'click', 'clack'), (r'(clink[\s.,!]*)+', 'click', 'clink'),
    (r'(ding[\s.,!]*)+', 'bell', 'ding'),
    (r'(clap[\s.,!]*)+', 'clap', 'clap'),
    (r'(clang[\s.,!]*)+', 'clang', 'clang'),
    (r'z+-?honk[.!]*', 'snore', 'honk'),
    (r'(tap[\s.,!]*)+', 'tap', 'tap'),
    (r'(whump|thock|clonk|bump)[.!]*', 'thud', None),
    (r'crack[.!]*', 'crack', None),
    (r'(fizz[\s.,!]*)+', 'fizz', 'fizz'),
    (r'pff[.!]*', 'pff', None),
    (r'squelch[.!]*', 'squelch', None),
]


def load_cast():
    return json.load(open(os.path.join(HERE, 'lore_voices.json'), encoding='utf-8'))


def load_kokoro(model_dir):
    from kokoro_onnx import Kokoro
    return Kokoro(os.path.join(model_dir, 'model_q8.onnx'), os.path.join(model_dir, 'voices.npz'))


def cue_for(span):
    """'Tick.' -> ('tick', 1); 'DING! DING! DING!' -> ('bell', 3); not a sound -> None."""
    s = span.strip().lower()
    for pat, name, word in CUES:
        if re.fullmatch(pat, s):
            n = len(re.findall(word, s)) if word else 1
            return name, max(1, min(n, 4))
    return None


def respell(text, cast):
    """Make text ready to speak: names respelled, SHOUTED words made normal, markup and odd marks removed."""
    t = text.replace('“', '"').replace('”', '"').replace('‘', "'").replace('’', "'")
    t = re.sub(r'[*_]', '', t)
    t = t.replace('—', ', ').replace(' -- ', ', ')
    for k, v in cast.get('PRONOUNCE', {}).items():
        t = re.sub(r'(?<![\w-])' + re.escape(k) + r'(?![\w-])', v, t)
    t = re.sub(r'\b([A-Z]{2,})\b', lambda m: m.group(1).capitalize(), t)     # THE KEEP -> The Keep (Kokoro would shout or spell it)
    t = re.sub(r'\s+', ' ', t).strip()
    return t


def text_hash(*parts):
    import hashlib
    return hashlib.sha1('\x00'.join(str(p) for p in parts).encode('utf-8')).hexdigest()[:12]


# ---- voices ------------------------------------------------------------------------------------------------------
_styles = {}


def style(kokoro, spec):
    """'bm_fable' or a blend 'am_onyx:0.6+bm_george:0.4' -> what kokoro.create takes as voice."""
    if '+' not in spec and ':' not in spec:
        return spec
    if spec not in _styles:
        parts = [p.split(':') for p in spec.split('+')]
        total = sum(float(w) for _, w in parts)
        _styles[spec] = sum(kokoro.get_voice_style(v) * (float(w) / total) for v, w in parts).astype(np.float32)
    return _styles[spec]


def level(a):
    """Level a piece to the target loudness, with a peak cap."""
    if not len(a):
        return a
    rms = float(np.sqrt(np.mean(a.astype(np.float64) ** 2)))
    if rms < 1e-5:
        return a
    a = a * (TARGET_RMS / rms)
    peak = float(np.max(np.abs(a)))
    if peak > PEAK:
        a = a * (PEAK / peak)
    return a.astype(np.float32)


def speak(kokoro, text, voice, speed=1.0, pitch=0.0):
    """Say text in a voice. pitch is in semitones (+ higher, - lower); the length stays about the same."""
    p = 2 ** (pitch / 12.0)
    sp = max(0.5, min(2.0, speed / p))
    audio, sr = kokoro.create(text, voice=style(kokoro, voice), speed=sp, lang=LANG)
    audio = audio.astype(np.float32)
    if abs(pitch) > 0.01 and len(audio) > 2:
        n = max(2, int(round(len(audio) / p)))
        audio = np.interp(np.linspace(0, len(audio) - 1, n), np.arange(len(audio)), audio).astype(np.float32)
    return level(audio)


def silence(sec):
    return np.zeros(int(SR * max(0.0, sec)), dtype=np.float32)


def write_mp3(audio, out, bitrate='48k'):
    import soundfile as sf
    with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp:
        sf.write(tmp.name, audio, SR)
    try:
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp.name, '-ac', '1', '-b:a', bitrate, out], check=True)
    finally:
        os.unlink(tmp.name)
