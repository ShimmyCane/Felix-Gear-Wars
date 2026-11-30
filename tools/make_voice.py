#!/usr/bin/env python3
"""Record Felix Gear Wars' story cards with a narrator voice (Kokoro-82M, the same open model Adventure uses).

It runs on this computer: no account, no key, nothing is sent to a voice service.
Each level has three reading tiers (caption, short, story). Every tier is recorded, so the voice reads
exactly what the card shows. Output: audio/<level>.<tier>.mp3 and js/audio_manifest.js (what exists, how long).

Setup (once, outside the repo; the model files are not committed). The same steps as Adventure's tools/make_voice.py:
  python3 -m venv venv && . venv/bin/activate && pip install kokoro-onnx soundfile numpy
  npm pack kokoro-q8-shards kokoro-js && for f in *.tgz; do tar xzf $f --one-top-level; done
  cat kokoro-q8-shards-1.0.0/package/kokoro-q8.part*.bin > model_q8.onnx
  python3 -c "import glob,os,numpy as n; n.savez('voices.npz', **{os.path.basename(f)[:-4]:
      n.fromfile(f,dtype=n.float32).reshape(-1,1,256) for f in glob.glob('kokoro-js-1.2.1/package/voices/*.bin')})"
Run:
  python3 -I tools/make_voice.py --model <dir with model_q8.onnx and voices.npz> [--force] [--voice bm_fable] [--speed 0.92] [ids...]
Without ids every level and the free-for-all card are recorded. A clip is skipped when its text and voice are unchanged
(the text hash is kept in the manifest), unless --force.
The voice reads British English (en-gb, like the bm_fable voice), says names the way tools/lore_voices.json spells them, and
every clip is levelled to the same loudness as the Lore chapters (tools/voice_lib.py).
"""
import argparse, datetime, hashlib, json, os, subprocess, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice_lib as V  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SR = 24000
LEAD = 0.25
TIERS = [('cap', 'cap'), ('short', 'short'), ('story', 'story')]


def load_stories():
    js = ("require(process.argv[1]+'/js/data.js');const F=globalThis.FGW;const out={};"
          "F.STORIES.forEach((s,i)=>{out['c'+(Math.floor(i/3)+1)+'l'+(i%3+1)]=s;});"
          "F.B2_STORIES.forEach((s,i)=>{out['b2c'+(Math.floor(i/5)+1)+'l'+(i%5+1)]=s;});"
          "F.B3_STORIES.forEach((s,i)=>{out['b3c'+(Math.floor(i/5)+1)+'l'+(i%5+1)]=s;});"
          "out.free=F.freeConfig().story;"
          "process.stdout.write(JSON.stringify(out));")
    r = subprocess.run(['node', '-e', js, ROOT], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def load_manifest():
    path = os.path.join(ROOT, 'js', 'audio_manifest.js')
    if not os.path.exists(path):
        return {}
    js = "global.window={};eval(require('fs').readFileSync(process.argv[1],'utf8'));process.stdout.write(JSON.stringify(window.FGW_AUDIO||{}));"
    r = subprocess.run(['node', '-e', js, path], capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 and r.stdout else {}


def clip_hash(voice, speed, said):
    """What a card clip depends on: the voice, its speed, the accent and the words as spoken."""
    return hashlib.sha1((voice + str(speed) + V.LANG + said).encode()).hexdigest()[:10]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', required=True)
    cards = V.load_cast()['cards']['narrator']
    ap.add_argument('--voice', default=cards['voice'])
    ap.add_argument('--speed', type=float, default=cards['speed'])
    ap.add_argument('--force', action='store_true')
    ap.add_argument('ids', nargs='*')
    a = ap.parse_args()
    cast = V.load_cast()
    kokoro = V.load_kokoro(a.model)
    stories = load_stories()
    manifest = load_manifest()
    os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
    ids = a.ids or list(stories)
    for lid in ids:
        entry = manifest.get(lid, {})
        for tier, key in TIERS:
            text = stories[lid][key]
            said = V.respell(text, cast)
            h = clip_hash(a.voice, a.speed, said)
            rel = 'audio/%s.%s.mp3' % (lid, tier)
            out = os.path.join(ROOT, rel)
            if not a.force and entry.get(tier, {}).get('hash') == h and os.path.exists(out):
                continue
            audio = V.speak(kokoro, said, a.voice, a.speed)
            audio = np.concatenate([V.silence(LEAD), audio, V.silence(0.2)])
            fade = int(SR * 0.025); audio[:fade + int(SR * LEAD)] *= np.linspace(0, 1, fade + int(SR * LEAD))
            V.write_mp3(audio, out)
            entry[tier] = {'src': rel, 'duration': round(len(audio) / SR, 2), 'hash': h}
            print('recorded', rel, entry[tier]['duration'], 's')
        manifest[lid] = entry
    body = ('// Made by tools/make_voice.py (Kokoro %s, speed %s, %s). Which story clips exist and how long they are.\n'
            'window.FGW_AUDIO = %s;\n') % (a.voice, a.speed, V.LANG, json.dumps(manifest, indent=1, sort_keys=True))
    with open(os.path.join(ROOT, 'js', 'audio_manifest.js'), 'w') as f:
        f.write(body)
    print('manifest written, made', datetime.date.today())


if __name__ == '__main__':
    main()
