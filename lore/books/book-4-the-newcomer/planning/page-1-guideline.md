# Page 1: a guideline for writing it yourself

This is a checklist and the facts the rest of the book depends on. It is not a draft. You write the words in
`drafts/chapter-01-draft-3.md`, and the checks below tell you when they fit.

Draft 3 still holds my last version (451 words, a clean shirt, a family line). Replace it entirely, or start from the
published v22 (`published/current/chapter-01.md`), which is what the Lore page shows now.

## The job of page 1

One feeling carries the reader in: fear. The beats you described, in order:

1. Asleep under a tree. A rumble far off, from the distance. (sound first)
2. Fear decides for you. You go the other way, a little faster than you meant to.
3. A village. You see a little, not all of it: people, a cart, a wall far off.
4. The bells start. The bells, not a word from anyone, tell you the Horde is bigger than you thought.
5. A feeling of eyes on you. A scout, perhaps. You may be the one who looks out of place. Never confirmed here.
6. Water, and something to eat from a baker or a friend, and a short pause to look around.
7. The three choices. Each one should look like what fear would pick.

Don't name the feeling. Make the reader feel it through what happens to them.

## Fixed: these are used by pages 2 to 4

The choices are the tree's (`planning/tree.md`, row 1). Targets and effects must stay the same. Labels may change, but
then the tree row changes too.

| Choice | Target | Effects | What pages 2 to 4 already assume |
|---|---|---|---|
| Run to the wall, where spears are handed out | 2 | strength+1, spear+1, item:spear | A woman with a scar on her chin hands you a spear. Page 2 names her Thorne. |
| Follow the old woman with the oil can up the hill | 3 | intelligence+1 | Page 3 says "her name is Oda, you learn that from the people who wave." Don't name her on page 1. |
| Stay in the market, where the bread is | 4 | dexterity+1, coins+1, item:bread | Page 4: "You have not eaten properly in three days. The tray is right there." Linnet gives you bread. |

**The food rule:** if page 1 gives food from a baker or a friend, page 4's hunger line stops making sense. Recommendation:
page 1 gives water only. Bread stays the reward for choice 4.

**Names:** do not name the old woman, Linnet or Bartle on page 1. Page 2 can name Thorne. Rook appears on page 2. Oda,
Linnet and Bartle are for pages 3 and 4.

**The Horde:** page 2 starts "You have heard of it. Everyone has heard of it." So page 1 may say the word once, from
a character, and not explain it.

**The Heart:** page 2 says the Heart makes the small brass fighters. Page 3 has the great golden gear. On page 1 you
may show it turning, and let no one explain it.

## The rules for the words

- Second person, present tense. The reader has no name, no gender and no age in numbers.
- Every spoken line gets a "says Name" or "said Name" tag, so the voice can be found. "The bell girl" is a role, not a
  name, and the voice tool guesses at roles. Either name her or expect a speaker fix at publish.
- A sound word alone on its line, in italics, becomes a sound cue: `*Tick.*`, `*DING! DING!*`, `*Clang.*`,
  `*Clonk.*`, `*Click.*`, `*Crack.*` (the list is in `tools/voice_lib.py`). Inside a sentence it is read aloud.
- A scene break is a line with `---`.
- Straight quotes for speech. British spelling. First names only.
- Short sentences. A five-year-old and a seven-year-old should be able to read along.
- Everyday words: 2000s language, with a little of today's. No "nobody has ever" formula. No one introduces themselves
  to the reader.
- Explain nothing. Show the rumble, the tree, the bells, the wall and the red crowd. The reader can work out the rest.
- Nothing from books 1 to 3. The page starts from scratch.
- No gore on page 1.
- Length: 250 to 400 words, heading included.

## Things to decide before you write (the sharp edges)

1. **Family.** Your note says "don't even mention your parents or family", and also "fuzzy memories of your parents".
   Pick one. Options: nothing on page 1; one faint half-line with no names and no faces; or a memory that comes back
   later in the book. My recommendation: one half-line at most, so fear stays the only feeling.
2. **The shirt.** After nine days on foot a clean shirt is not believable. Make the bag, the clothes and the boots show
   the walk, or leave the bag out.
3. **Rumble or Heart.** The rumble could be the Horde (wheels, feet, drums) and the tick the Heart. Keep both, or
   retitle the page, which is currently "The Morning the Heart Ticked".
4. **The sinister reading.** The reader could be a spy or someone sent from beyond the hills. The bible has the
   newcomer as a kid learning a trade, so this is new. If you want it, plant it on page 1 only as something an
   observant reader can notice: a stranger's look, a detail no one else remarks on. Don't state it.
5. **The hidden road.** The option to go somewhere other than the wall when the bells ring, revealed later as the reader
   becomes passive, is a fourth choice. It needs a new page number (never reuse one), a gate (something the reader must
   have), and a tree edit: `python3 -I tools/lore_cyoa.py edit insert --after 1 --choice "..." --title "..." --plot "..."`.
   The Lore page greys a choice it cannot take and says what it needs; it cannot hide one yet. Decide whether the road
   opens on page 1 or first on a later page. Ask before you build it.
6. **The baker and the old woman.** Your note says their roles seem contrived. Give each of them a job they would do
   anyway (the baker closing up, the old woman going to her post), and let the reader notice it, not be shown it.

## Before you say page 1 is done

- Word count 250 to 400 (`sed '/^## Choices/,$d' drafts/chapter-01-draft-3.md | wc -w`).
- Three choices, targets 2, 3 and 4, labels and effects as in `planning/tree.md` row 1.
- Every spoken line has a tag (`says Name` or `said Name`).
- Sound cues stand alone on their lines.
- Nothing names the old woman, Linnet or Bartle, and nothing refers to books 1 to 3.
- Set the tree status to draft while you write: `python3 -I tools/lore_cyoa.py edit status 1 draft`. It is "polished" now.
- `python3 -I tools/lore.py check`. Until it is published it will say the draft is unpublished; that is expected.
- Publish only when you say so.
