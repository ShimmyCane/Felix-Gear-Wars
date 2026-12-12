# Book 4: audio plan (3 December 2026)

How the narration for Book 4 is made, what was changed in the text to make it work, and what is left to do. The recording tool is
`tools/make_lore_voice.py` (Kokoro-82M, a model kept outside the repo); a per-line script is in `audio-script.csv` for reading along.

## What changed in the text (show, do not say)

Narration with many voices works best when the listener can tell who speaks from the voice and the moment, not from "he said, she said".
Every page was edited with that rule:

- **195 paragraphs** lost a bare tag (`says Lew`, `asks the girl`, `said Pim`). The line now follows a small action beat: `Lew shrugs. "I'm not very good at telling them what to do."`
- **120 action beats** were added (a breath, a glance, a gesture), varied so no beat repeats on a page.
- Tags that carry meaning are kept: `says at last`, `whispers`, `in the slow speech of the Horde` (they tell the narrator how to read the line).
- The reader's own words (`"Yes," you say`) stay with the narrator; the reader is never given a voice.
- Result: **0 lines with an unknown speaker** on all 522 pages (it was 187 before this pass, 286 after the tags came out).
  How each line is attributed: 271 by a fix in `speakers.json`, 124 by the subject of the sentence before, 112 by the paragraph, 69 by a remaining tag, 32 by a pronoun.

## Runtime

98,000 words in 522 pages, about 12 hours of audio if every page were recorded. A reader meets only 15 to 25 pages (30 to 50 minutes).
Speech is about 6% of the words; the narrator carries the rest, so one voice (`bm_fable`, speed 0.92) is most of the sound and the cast is a seasoning.

## Voices

The narrator is `bm_fable` at 0.92. Each speaking character has a blend, speed and pitch in `tools/lore_voices.json` (book 4 section, 66 characters).
The 17 added this round: Hermit, Ferry girl, Corin, Hettie Corrow, Marlow, Dilly, Thin boy, Marsh Witch, Teodor, Hobb, Mott, Baron Brassback, Rust King,
Horde grandmother, Champion, Fence's daughter, Toll keeper. Most-speaking: Hermit, Juno, Bartle, Shadow Lisk, Captain Greaves, Crow, Bea, Mara.

Principles used for the cast: no two characters in the same scene share a voice family; the old and the Horde are slower and lower; the young are quicker
and higher; the Horde speak "in the slow speech", so their speed is 0.85 to 1.0. Listen to one scene with each pair that shares a page before recording the book.

## Pace and sound

- Pauses come from paragraph and scene breaks; a choice list is read after a longer pause.
- A **sound word alone in italics** (`*Tick.*`, `*Clink.*`) is a cue, not read as a word. The cues found: click, tick, tap, bell, clang, crack, squelch, clap. Most
  pages have none; the Heart's tick is the motif and should never be missing from the knots.
- Keep the narrator's italics for thoughts quiet (lower volume), not whispered.

## The reader's name and pronouns

Page 1 asks for a name and sex, but no page uses `{name}` yet, so **no name audio is needed today**. If pages start to use the name, plan: record a bank of
about 40 common names in the narrator voice, with a matching lead-in and tail, and stitch live (cut and stitch in the browser). Names outside the bank fall
back to "you". Pronoun-dependent sentences need two takes, or rewording to "you". Not built; decide before writing any page that says the name.

## How to record

1. Read `audio-script.csv` (page, paragraph, speaker, how attributed, text) for anything that sounds wrong; fix it with `speakers.json` (page, then the first words of the quote).
2. `python3 -I tools/lore_check.py` (0 errors) and `python3 -I tools/make_lore_voice.py --plan --guesses --book 4` (no `?`).
3. `python3 -I tools/make_lore_voice.py --model <dir> --book 4` records the pages whose text, cast or fixes changed. `python3 -I tools/audio_status.py` says which.
4. `python3 tools/make_lore.py` rebuilds the Lore page data.

All 522 pages are currently out of date (text changed, most never recorded). Record in road order, so each road can be listened to as it is finished.

## QA checklist (per road)

- No two voices sound alike in one scene; no voice change halfway through a speech.
- No glued lines (two speakers in one breath) and no beat read aloud twice.
- Names: Oda, Ivo, Mott, Corrow, Brassback, Greaves are pronounced as in the `PRONOUNCE` list.
- Levels: narrator, cast and cues about equal; a cue never drowns a word.
- Endings: the last line is followed by a longer pause; the "Why it ended this way" paragraph is read slowly.

## Still open before recording

- Review passes (age, completeness, writing, themes, joy) change the words again, so record **after** them; every edit moves the lines.
- 30 lines are attributed by a remaining guess rule (paragraph or pronoun) rather than a fix; skim them in the script first.
- Recording needs the model on a machine with enough memory (see the header of `tools/make_voice.py`); this cloud session does not have it.
- The dice hall (pages 164, 165, 250, 321) and the 60 chain/bridge pages are still placeholder-like; record them last.
