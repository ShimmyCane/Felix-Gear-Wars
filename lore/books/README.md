# The chapter books

Each game book gets a chapter book. The game shows short cards for each level; the chapter book tells the same story in full,
at the reading level of its readers (book 1: young readers read along; book 2: middle readers; book 3: older readers).

Each book folder has three files:
- `bible.md`: characters (with pronouns), places, history, and the rules of this world that the book must keep.
- `beats.md`: the chapter-by-chapter plan. Each chapter has a **tension** score (1 to 5), a **pace** (quick or slow),
  the **plant** (something set up for later) and the **payoff** (where a plant pays off).
- `chapter-01.md`: the first chapter, drafted in full as a sample of the voice and pace.

## Director's notes (borrowed from the Voice repo)
The Voice stories carry director's notes: short notes per paragraph about **motivation** (why a character speaks), **acting** (how it
is read), **sound** (a cue), and **thought** (what a character is thinking). They are how Voice keeps a read-aloud steady. Here they are a
writing aid for the key moments of a chapter; the recording itself is steered by:
- `tools/lore_voices.json`: the narrator for each book, and a voice for each character (a character keeps their voice across books).
- `lore/books/<book>/speakers.json`: who says a line, where the narration tool would guess wrong. Check the guesses with
  `python3 -I tools/make_lore_voice.py --plan --guesses --book N`.
- Sound words alone in italics (`*Tick.*`, `*DING! DING!*`): the voice leaves a gap and the Lore page plays a synthesized sound.
  A sound word inside a sentence ("went *tick*, *tick*") is read out instead.

Kinds used here:
- `motivation`: why the character acts now.
- `acting`: the way the line is read.
- `sound`: a sound cue (the Heart ticking, a whistle, a bell).
- `thought`: what the character is thinking but not saying.
- `tension`: how tight the scene should feel, and what releases it.

## What makes a good chapter (the checklist each chapter must pass)
1. **Tension:** each chapter has a question the reader wants answered, and the answer is not given at the start.
2. **Pacing:** a quick chapter ends on a turn; a slow chapter has one moment of quiet before the turn.
3. **Payoff:** every plant has a payoff in the same book or the next one. Nothing is set up and dropped.
4. **Character:** each commander makes one choice that costs them something.
5. **Place:** the setting does work in the scene (the wood hums, the marsh drags, the lanes split). No scene could happen anywhere.
6. **Game link:** the chapter's fight matches the game's level for that chapter, and the boss is the one named in the game.
