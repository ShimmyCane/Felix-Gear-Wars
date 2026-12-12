# Book 2, The Long Road: revision brief

The same approach as Book 1 (`lore/books/book-1-the-waking-heart/planning/lessons-learned.md`), done before any drafting this time. Every agent and every pass starts here.

## The book now

- Live text: `published/current/` (v003), ten chapters plus an epilogue, **12,090 words** (the review tool's count). The live text is not changed by this work. Nothing is published or recorded until the author asks.
- For ages 7 to 11 (second to fifth grade), read alone or aloud. Less silly than Book 1, with real work and real worry.
- Lead: Mara Quill, the bookkeeper. The Heart rides in a wagon from the flooding valley up the long road to the Battlemage Keep.
- Plan files: `arc.md`, `bible.md`, `beats.md`, `reviews/book-review.md`.

## What Book 2 is for (from the author)

Book 2 teaches, through story, the systems behind the game. Book 1 was about kindness at the scale of one wheel; Book 2 is about how a village and an army work. Each goal is carried by at least one chapter, as a story event with a reason, never a tutorial:

1. **Delayed satisfaction:** spend now to have more later (plant before you eat, build the mill before the bread, wait for the forge).
2. **A little economics:** the stores (food, wood, gold, runes) and what each is for; production chains (field, mill, bakery); trade; scarcity; what sharing or hoarding does to a store. The food sum must add up, because the sum is the lesson.
3. **Logistics:** armies and villages on the move travel on food and carts. The wagon is a supply train. Running out of food stops everyone.
4. **What an army is made of:** the roles (spears, archers, knights, shield casters, monks, wizards), why you need a mix, and that each takes time and stores to make.
5. **A little tactics:** terrain (the marsh slows, the pines block missiles), scouting, choosing where to stand (the ford), timing.
6. **Organisation and teamwork at scale:** roles, handing work on, a rota, trusting others to do their part.

7. **Giving is investing (from the author).** Managing resources is not only about not hoarding: it is about giving. Food given away is an investment in relationships and a network, and it comes back as a return. The community the village builds into comes back to support it, and that is one of the most rewarding things in the book. At least three give-and-return loops, each with the gift, the moment it returns in another form (help, tools, charcoal, bread, people at the ford), and someone noticing the link. The returns save them at the hard moments. The food sum still adds up, with gifts out and returns in.

8. **Trade (from the author).** Bring something of one value to someone who badly needs it, or needs it for their own purpose, and who will reward it greatly. What is easy to get in one place, for its own reason, can be scarce and wanted somewhere else (the marsh's reeds and rune-stones, the pines' resin and timber, Bramley Cross's charcoal, the Works' flour). At least one or two trade scenes where the wagon carries something cheap from one stop to a place where it is precious, and the characters see why. Echoes Book 4 p16 and p17.

**The heart of the book is Mara's inner journey:** her hardships, and learning about the work outside her own job. She counts everything, and learns what the numbers stand for, and that a system of people works when each is trusted. Her learning is how the reader learns the systems.

No two captains share a wound.

**Book 2 previews Book 4's choices.** Book 4 (a choose-your-own-adventure) sets its Act 2, pages 12 to 21, on Book 2's road. In Book 2 a character faces the same dilemma, both options are weighed aloud, and the reader sees the cost of the one chosen, so a Book 4 reader recognises it later. Book 2 stays an ordinary story. Matches (from `book-4-the-newcomer/planning/tree.md`): p16 share the grain with Bramley Cross or sell it; p18 make the part properly or rush and cut corners; p19 follow Juno to the lanterns or steal one; p15 hold the ford, take a blow for a friend, or save yourself; p17 honest books or no questions; p10 an honest ledger or skim the flour; p12 guard the wagon, guard Mara, or make soup for the gate; p11 who goes with the Heart and who stays. At least four, spread across the book.

## Targets (set once; the review tool reads them from `review-config.json`)

| Pass | Folder | Chapters | Ch 10 | Epilogue | Total |
|---|---|---|---|---|---|
| Short version | `planning/revision-1/` | 380–560 | 400–700 | 400–650 | about 5,500 |
| Full scenes | `planning/revision-2/` | 800–1,100 | 900–1,400 | 800–1,200 | about 10,500 |
| Harsh cut | `planning/revision-3/` | 500–750 | 600–950 | 550–850 | about 7,500 |
| Final (raised by the author) | `planning/revision-4/`, `polished/` | 700–950 | 800–1,200 | 700–1,100 | about 9,000 |

Same ratio as Book 1: cut to under half, then build back with only what earns its place. Check with:

```
python3 -I tools/review_book1.py --book 2 --dir planning/revision-1
node tools/review_book1.js --book 2 --dir planning/revision-1     # must match
python3 -I tools/lore_check.py
```

## Lessons from Book 1 to apply from the start

1. **The whole-story map comes first.** Book 2 must agree with `lore/books/OVERARCHING.md` and with Book 1 as it now stands (`book-1-the-waking-heart/planning/revision-4/`, the newest intent, not yet published).
2. **Name the antagonist, their want, and where the threat comes from in chapter 1.** Then check that every chapter moves toward or away from them.
3. **Write the hero's want, flaw, wound, obstacle and change on one line each** before any chapter. Show the flaw early, a failure in the middle, and the change on the page, not just in speech.
4. **Every game mechanic needs a story reason.** In Book 2 the mechanics are wanted (see the goals above), but each must be a story event that teaches something, not a tutorial line.
5. **Choose the word spine after the short draft**, from words that appear naturally (Book 2 has none yet). Gloss at most eight words.
6. **Vary chapter endings on purpose.** Book 2 ends every chapter on a ledger line. That is a device, and may be a tic: decide.
7. **Pay off every plant; cut every plant that is not paid off.**
8. **"very" is a signal, never a target** (Book 2 has about 6.5 per 1,000 against Book 1's 0.4). A person judges each use.
9. **One scene, one want per chapter** works best. Book 2 gives fifteen characters an arc in ten chapters. That is probably too many for this length.

## Known cross-book facts (from Book 1, revision-4)

- Ivo is they/them; Tin is a thumb-sized spearman; Nell rings the bell; Oda was Keeper before Ivo.
- **Tomas** is the bakery boy in Cogsworth Meadow who rang the bell and brought the stones in the goat cart. Book 2's bible calls him "the goat-keeper": reconcile, do not contradict.
- **Wend Tarrow** was a girl in the Whistling Wood in Book 1; Book 2 makes her captain of the archers (years later).
- The Rust King rests; the scouts (Rivet, Pocket, the Pike Lord) used his name; the far Horde comes from **over the mountains** in waves; the wall, the gate, the pegboard and the rota are the meadow's answers.
- Book 1 ends with a letter from the Gear Works ("If the Heart ever needs more hands than one meadow can give") and Ivo: "A Heart should live where the most people can keep it."
- The Battlemage King must not be confused with the Rust King (OVERARCHING, open thread).

## Rules for every agent

- Public repo: first names only; no photos, school or location details.
- Write only in `lore/books/book-2-the-gear-works/planning/` (and only the files your task names). Do not edit `published/`, `arc.md`, `bible.md`, Book 1 or the tools.
- Do not commit, push, publish or record. The lead session commits after each phase.
- British spelling and the voice of the live books: short sentences for reading aloud, warm, a little funny, no stock filler.

## The plan (each phase is done by agents; the lead session checks and commits between phases)

| Phase | Agents | Output |
|---|---|---|
| 1. Read | A: spark notes on the live text. B: cross-book continuity. (in parallel) | `spark-notes/book-2-spark-notes.md`, `spark-notes/cross-book-continuity.md` |
| 2. Bones | C: the bones, the hero's journey, the decisions, and a chapter-by-chapter plan for the short version with budgets | `spark-notes/bones.md`, `spark-notes/mara-hero-journey.md` |
| 3. Short version | D1, D2, D3 write chapters 1–4, 5–8, 9–11 from the bones (in parallel); then E makes one voice of them, picks the word spine and writes `word-schedule.json` | `revision-1/`, `word-schedule.json` |
| 4. Full scenes | F: the expansion plan; G1, G2 grow every chapter back into full scenes (chapters 1–6 and 7–11), well past the final length if a scene needs it; H reads it whole and fixes seams | `spark-notes/expansion-plan.md`, `revision-2/` (about 10,500) |
| 5. Harsh cut | I: a hard edit, scene by scene. Every line has to earn its place; cut to about 7,500 | `revision-3/`, `spark-notes/revision-3-notes.md` |
| 6. Flesh out again | J: grow back only what the cut showed was missing, to about 9,000 | `revision-4/` |
| 7. Reading passes | K, L: read the whole book straight through, again and again, each time with a different eye (story and Mara's arc; the learning goals and the giving loops; the sound read aloud and the sentences); edit after each read | `revision-4/`, `spark-notes/reading-passes.md` |
| 8. Polish | M: a polished version from revision-4, read whole, then cleaned up after a whole-book review | `polished/`, `spark-notes/polish-review.md` |
| 9. Publish | Lead: copy the polished text into `drafts/` as the next draft, publish with `tools/lore.py publish 2 "note"` (which archives v003 first and rebuilds the Lore page). **No audio**: nothing is recorded. Then merge the PR. | `published/current/` (v004), `published/archive/v003/` |

**Writing is fluid (from the author).** The book is not drafted once and fixed. It grows into full scenes, is cut hard, and is fleshed out again, and every pass starts by reading the whole book through, with the weak parts read again and again. Each pass is its own folder, so any earlier version can be gone back to.

Decisions an agent cannot settle go in an "Open decisions" list with a recommendation. The lead takes the recommendation and lists it for the author.
