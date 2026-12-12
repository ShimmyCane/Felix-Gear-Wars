# Book 4: review passes

Five passes to edit and review the stories before the narrative annotation (speakers, voices, sound cues) and the recording. Each pass asks one
question of every page and every road, has a short checklist, and says what "done" means. Numbers come from `python3 -I tools/review_pass.py`
(`review-metrics.md`, `review-metrics.csv`); a person reads the page and decides. Progress is tracked in `review-tracker.csv` (one row a page).

## The reader and the goals

**Target reader:** a fifth grader, about ten or eleven years old, reading alone or being read to. **Reading level:** grade 4 to 6 (the metrics
use a Flesch-Kincaid grade). A page may be easier than that; it should rarely be harder.

**What the child should take away.** The four things that matter most to the author:
1. **Love**: friends, found family and partners are good, warm and unforced; being loved does not have to be earned.
2. **Care**: looking after people is real work (soup, herbs, lanterns, teaching, a seat kept) and is respected.
3. **Trust**: being honest, keeping and returning things, being believed, and what it costs to lose it and to win it back.
4. **Self-esteem**: small and unsure people matter; mistakes can be mended; you are enough; you can be good at one thing and learn the rest.

**What Book 4 is for.** A broad, kind introduction to **how the world works outside the family**, in a medieval-like setting: work and trades,
money and fairness, law and the watch, medicine, travel and roads, strangers and borders, councils and votes, rumours, tolls, apprenticeships,
war and peace, belonging. The reader meets all of it in small, concrete, human scenes, and is never lectured.

## How to run a pass
- Work a road or an act at a time (a batch of 20 to 30 pages), reading in page order through the road, so the story is judged as a story.
- Read each page aloud once, in your head or out loud. If it trips you, it will trip the narrator.
- Record a result per page in `review-tracker.csv`: `ok`, `fix` (and what) or `rewrite`. Fix on the spot when it is small; log it when it is big.
- Run `python3 -I tools/review_pass.py` at the start and end of a batch to see the numbers move.
- Order: **1 and 2 first** (they can change the story), then **3 and 5 together** (they change the words), then **4** over the finished text.
  Annotation for narration comes after all five, because every edit moves the speaker lines.

---

## Pass 1: age appropriateness
**Question:** is every page right for a fifth grader (and safe for a younger sibling listening in)?

Checklist:
- **Reading level.** Page grade 4 to 6 (flag above 6). Average sentence under 16 words; no sentence over 30 (over 25 is worth a look). New words are fine when the sentence explains them.
- **Violence.** Fighting can be named; injury can be named briefly; nothing graphic. No gore, no cruelty for its own sake, no mocking of wounds.
- **Death and loss.** Allowed, and handled gently: a clear cause, a sense of care around it, no horror. The serious endings (bucket C) are rare and never lingering. An epilogue says why it ended, without shame.
- **Fear.** Spooky is fine (the dead, the marsh, the mist) when the tone is quiet and a kind character is near. No jump scares, no lingering dread.
- **Alcohol and gambling.** The reader never drinks or gambles. Inns and taverns are places to eat; "drunk" and beer are avoided; the dice hall (pages 164, 165, 250, 321) is a risk to review and may become a games or puzzle hall.
- **Romance.** A friend, a partner or a true love is fine and gentle: tea, a bench, a shared bowl. No kissing, no wedding scenes, no bodies, no children or pregnancy (the author's rule).
- **Bullying, cheating, theft.** Shown as wrong and with consequences, then a way back. The child sees the mending as well as the mistake.
- **Gender and difference.** The reader is "you"; sex changes only the pronouns; nobody is mocked for how they look, how old they are or where they are from.
- **Language.** No insults beyond the gentle ("fool", "stupid" in a friend's mouth is a flag). No swearing.

Done when: every flagged page is read and either cleared or changed; the metrics show no page over grade 6.
Baseline (version 18): average grade 3.1 and no page over 6 (the text is simple, which is fine); 158 sentences over 30 words; the content-word signals are
violence 76 pages, fear 31, alcohol and gambling 11, romance 7 (see `review-metrics.md` for the pages).

## Pass 2: completeness
**Question:** is it a complete story, and does it make sense?

Checklist, per page:
- **Beginning, middle, end.** Something happens, and the page ends on a choice that follows from it.
- **The choices match the text.** What the last paragraph offers is what the buttons say. No two choices that mean the same thing.
- **Cause and effect.** The reader can say why the next page follows.

Per ending:
- **Closure.** Every ending closes: a happy image, a cost with a way forward, or a clear reason it ended.
- **The epilogue rule.** Every ending that is not happy says **why** it ended that way (the "Why it ended this way:" paragraph). 51 now have one; check the sentence is true to the page.
- **The go-back hint.** From a "go back to the last knot" button, the page may hint at a different ending that is open to the reader at that moment; the hint is a nudge, never a name.

Per road (read the whole road):
- **The thread is closed.** Every promise, object and person that is introduced comes back or is let go on purpose. Threads to check: Corin and the flour (197 to 202, 400 to 403), Mab (95, 203 to 205), the tank (176, 206 to 208), Crow's black book (480 to 483), the Horde runner's letter (62), Bea and the whistle (360 to 363), Grub's village (166, 520 to 523), the Marsh Witch's lights (97, 440 to 443), the iron crown (125, 189), Oda's tin (380 to 383), Pim's ledger (83, 323), the thin boy's name (500 to 503).
- **Items.** An item the reader receives is used, or can be, later (the branch items open the special endings).
- **No loops, no dead ends, nothing unreachable.** `python3 -I tools/lore_cyoa.py v2` (it reports `LOOP:` and unreachable endings).
- **Time.** The year runs forward (first weeks to the turn of the year); nothing says "years" for the reader, and nobody grows old.

Done when: each road reads start to finish without a gap, and each thread above has a close.

## Pass 3: well written
**Question:** could it be shorter, and are the grammar and words good?

Checklist:
- **Length.** A page is 120 to 220 words; over 260 is a candidate to cut (91 pages are). Cut a page by cutting a sentence that repeats an image, not by cutting the feeling.
- **Grammar and spelling.** British spelling. Straight quotes for speech. Present tense, second person. No comma splices in dialogue.
- **Vocabulary.** Concrete, strong verbs, one good adjective rather than two. Avoid stock filler: phrases that add nothing and that a reader skims past. **"Very"** is one example of this, not a word to hunt down or a number to hit: the tool counts it as a signal only, and a person decides each use. Other examples: "a very long time", "it is a very", "the best thing you have ever", "quite", "rather", "somewhat". Judge by reading aloud. A word that carries a voice (a child's "very tired", a joke) is not filler.
- **Stock endings.** The closing "You could X. Or you could Y." is the house shape; vary the second sentence so it does not repeat the first.
- **Rhythm.** Mix short and long sentences; end paragraphs on a strong word.
- **Speaker tags.** For narration, a spoken line should say who speaks ("says Oda") near it; 187 lines still have no clear speaker (this is the annotation job).
- **Sound cues.** A sound word alone in italics is a cue (*Tick.*, *Clank.*); keep them to one or two a page.
- **Choice buttons.** Under about 14 words; start with a verb; unique on the page; no repeated stock wording across pages.
- **Names.** Check new names against the cast, the retired list and each other (no two that sound alike).

Done when: the metrics are inside the targets and the page reads cleanly aloud.

## Pass 4: themes and motifs
**Question:** is it consistent, high quality, rich and tastefully done, and does it carry love, care, trust and self-esteem?

Score each page 0 to 3 for each of the four goals (0 absent, 1 present, 2 clear, 3 moving) and note the strongest. A road should touch every goal at least
twice; the whole book should not be heavy on one.

Look for:
- **Love**: a friend who stays, a partner found, a seat kept, a letter answered.
- **Care**: soup, herbs, lanterns, tea, teaching, mending, carrying someone.
- **Trust**: confessions that are met with kindness, debts paid, promises kept, strangers taken at their word.
- **Self-esteem**: Bea finding her voice, Mab the apprentice, Corin the quiet one, the thin boy; mistakes that can be mended; "you are enough".
- **How the world works**: each road teaches its corner honestly (a wage, a toll, a ledger, a fever ward, a vote, a watch). Check it is accurate for a medieval-like setting and kind in tone.
- **Motifs, used consistently:** the Heart's tick (*Tick.*), bread and soup, lanterns and light, bells, "point goes towards them", counted twice, the second verse, the empty chair, the ribbon, the key.
- **Taste.** Show, do not preach. The reasons in the epilogues are plain and gentle; no one is shamed; no one is a villain without a way back (the redemption rule).
- **Richness.** Each road has its own look, sound and food; no two roads read the same.

Done when: each road scores at least 2 on every goal somewhere, the motifs are used the same way throughout, and nothing is preachy.

## Pass 5: playful, and does it spark joy
**Question:** is it fun to read, and does it make a child smile?

Checklist:
- **A smile a page.** At least one funny detail, kind surprise or silly name on most pages (the goat that eats the hat, the Spoons, the goose tank, the cat on the counter).
- **Warmth.** Food, weather, animals, small kindnesses, a noise or two.
- **Spice, not sugar.** A sad page can have one bright thing in it; a funny page can have one true thing.
- **Humour is kind.** Nobody is laughed at for their body, age or fear; the joke is on the situation.
- **Variety.** No more than two heavy pages in a row; a light page after each knot; a surprise in each act.
- **Endings leave a good picture,** even a hard one: a lamp lit, a bowl on the step, a door left open.

Baseline: 1.5 joy words a page; 32 pages have no joy word, no sound cue and no exclamation mark (read these first); endings average 1.9 joy words.

Done when: no page is flat, and a read-aloud has at least a few real laughs.

---

## Already done in this round (versions 18 to 20)
- Endings that were abrupt now say why: a "Why it ended this way" epilogue on 51 serious and somewhat-happy endings.
- No two choices on the branch pages point at the same place for the same reason; each way back names where it goes back to.
- The third page of each side branch is a real fork: the bolder choice now leads to a short consequence page (the boy turns to the wall, the soup goes cold) with a way to put it right, instead of to the same next page.
- The "go back to the last knot" button shows a hint of a redemption or special ending that is open to the reader at that moment, when there is one.

## Known open items going in
1. The dice hall pages (164, 165, 250, 321): decide to keep, soften or rename (pass 1).
2. 187 lines with no clear speaker (annotation, after the passes).
3. "Very" and the stock endings across the new pages (pass 3).
4. The 20 side-branch chains share one shape; vary the quiet hours (passes 2 and 5).
5. Entry choices and bridge walks read as placeholders (pass 3).
6. Pairs of choices that share a next page: 138 pages still have one (60 of them are the chain and bridge pages of the side branches, where both buttons are a way of taking the same step; the rest are older pages). Each pair should differ in meaning, not just wording (pass 2). The third page of every side branch used to have such a pair; it now has a real fork (version 20).
7. Page 169 (The Wrong Side of the Mist) has a single way on, because its special-ending choice was moved out; give it a second real option or accept it (pass 2).

## Decisions for the author
- Is **grade 4 to 6** the right band, or should Book 4 sit at 3 to 5? The current text averages 3.1 and could take a little more texture.
- Keep the **dice hall**, or make it a puzzle or games hall?
- Should the **epilogue** be a fixed phrase ("Why it ended this way:") or vary?
- Should **redemption hints** appear on every ending's go-back button, or only on the sad ones?
