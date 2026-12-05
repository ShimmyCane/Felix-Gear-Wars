# Revision-1: notes from the voice pass (agent E)

The three drafts (ch 1–4, ch 5–8, ch 9–11) made into one book. Only the eleven chapter files, `planning/word-schedule.json` and this page were written.

## Final word counts (review tool; Python and Node print the same)

| Ch | Title | Before | After | Bones budget | Target |
|---|---|---|---|---|---|
| 1 | The Gate Opens | 749 | 700 | 640 | 500–750 |
| 2 | Through the Reed Sea | 670 | 620 | 580 | 500–750 |
| 3 | The Road That Ran Away | 727 | 673 | 620 | 500–750 |
| 4 | Lanterns on the River | 730 | 696 | 600 | 500–750 |
| 5 | The Bell Road | 749 | 714 | 690 | 500–750 |
| 6 | Shadows and Shields | 746 | 707 | 700 | 500–750 |
| 7 | The Iron Wall | 734 | 697 | 650 | 500–750 |
| 8 | Night on the Hill | 749 | 724 | 700 | 500–750 |
| 9 | Every Road at Once | 748 | 699 | 620 | 500–750 |
| 10 | The Stone Gate | 899 | 862 | 820 | 600–900 |
| Ep | The Roads Stay Open | 772 | 693 | 620 | 500–800 |
| | **Total** | **8,273** | **7,785** | 7,240 | about 7,000 |

Every chapter is in target. No narration sentence over 30 words. "very" 28 → 23, all but two from the bones' allowed or must-keep lines (ch 10 alone has seven must-keeps: "very tightly", "very tired, and very relieved", "very small voice", "very grand", "very nice rest", "very fast"). No word-spine problems. `lore_check.py`: 0 errors (its warnings are all on published books).

**The total is about 785 over 7,000** (about 545 over the bones' own 7,240 plan). About 600 words were cut; about 110 went back in for seams (the 160 and 220 sums, 348, "eight places", Dunya reading the page, "What would you like?", attributions the cuts needed). What is left is almost all bones must-keep lines, the running count, the plants later chapters pay, and the four required Book 4 previews. Cutting to 7,000 would mean dropping beats; candidates for the lead if 7,000 is firm (about 300 words): ch 10 "What would you like?" and *I'll take the middle myself* (40); ch 9 the three voices' exit to one line (30); ch 7 the foundry flashback to one sentence (35, rank 5 may be lines in revision-1); ch 8 the moon debate to Pell's line (35); ch 6 Pim's *Six places a turn now* (8) and Pocket's farms line (15); ch 5 Ring's second song line (11); ch 3 Florian riding up late (9); ep Hush's light (9) and the Three-Lane Captain and Mott lines (12); ch 1 the cellar's Dov sentence (8) and Tam's three-roads line (12).

## What was cut (by kind)

- **Repeated tics and doubles:** Pim "wrote it down, and underlined it" twice in ch 3 (now once, at the end); Florian's horses eating grass (his coasting was shown three times in ch 3, now twice plus the late arrival); the second volley wording in ch 1 ("went up at once and came down at once"); Pocket's "Thirty. Three notches" stays twice on purpose (an echo). Hal's "He sat down in the road and could not get up" and "Hal steps forward... did not limp as he stepped forward" kept (must-keep).
- **Stock filler and gloss-y description:** "His legs had gone wobbly all at once" (ch 3); "the little rafts floated gently on", the boom "sagged" (ch 4); "dusty and pleased", Teodor "looked at the lantern", "between the army and the hill ran the river" (folded into Pell's line) (ch 8); "His voice was old, but the whole Horde heard it", "Rivet opened his mouth. Then he closed it.", "and his old face went soft" (ch 10); "Mills were going up beside the streams", "He turned his cap round in his hands", "Pim went still" (ep).
- **Roll-calls:** "Dunya, Wend, Pell, Bea" in Tobin's ch 9 speech (now "All of you"); the Ash Wizard's full costume to one clause; Hobb's silver buttons; Mara's spectacles (she has the pay book).
- **Tobin's coat** is no longer described in ch 1 (one line in revision-2); Ring's "broad and red-haired" gone.
- **The p22 touch** ("Everyone offered something: to pay, heal, train or build") cut for length (the hand-off's first cut). Restore in revision-2.

## Seams fixed

| Seam | Fix |
|---|---|
| "The knights' second squad" (ch 5) | Gone. Dunya chooses "two of the trainees. Not the shiny ones. The ones who were drilling..." Florian's knights stay twenty riders in two places (ch 3) |
| Tobin's broken promise | Broken once, clearly, in ch 3: Pim asks "And Dunya?", Tobin does not answer (the draft's "Tomorrow", which day 4's builders broke a second time, is gone). Ch 4: Pim copies *Reed Road: nothing this turn* to the top of the next page; **Dunya reads it first, says nothing**; Tobin "looked only at the number at the bottom". Ch 6 "I read it on Pim's page" now lands |
| "Eight places" never said | Ch 8: "Eight places a turn, then," said Tobin, when Lisk says the Brass Hills ring turns. "Six places a turn now. Nobody to fill them." (Pim's page, ch 6) kept |
| Ivo asks for the King; "Every place in the line is a promise" | Both already in ch 1; checked. Ep "as Ivo had asked" stands |
| Ep: "Ada had told her Tobin said that on the first day" (Ada was not there on day 1) | Now Hal told Bea (he was there, and he runs the flankers' school) |
| Ch 4: two speeches run together in one paragraph ("Thirty. Three notches." "Long time ago...") | Joined as one speech, "said Pocket" |
| Ch 8: Lisk's two speeches in one paragraph | Split, with Tobin's "eight places" between |
| Ch 8: Lisk goes with Pell to the crag but also leads the archers | "Lisk ran back to the army" |
| Ch 10: the King's two speeches back to back with no turn | "He turned to his Horde." |
| Ch 10: the King "stood" and then everyone else | Trimmed; he wakes and speaks |
| Clatter's late gold (ch 9 cut by its writer) | Ch 10: "Mara had Clatter's note" (*Gold received*), *paid* beside *owed*. Ch 7 plants Mara going home "to find a week's pay". The gold's journey is left unshown (revision-2: one line in ch 9) |
| Hush's light | Kept (epilogue 693, under the 800 target; nine words, pays Book 2) |
| "What would you like?" (Book 1 echo) | Placed in ch 10: Tobin asks the King, after Rivet "didn't ask him". "Nobody had asked the King that for a long time. 'To go home.'" The King's last line now opens "The King listened, and smiled" so "I should like" is not said twice |
| Ch 4: Hal's line had lost its speaker after a cut | "said Hal" |
| Ch 7: Clatter's speech had lost its speaker | "said Clatter" |
| Counts 160 and 220 only implied | Ch 2: "That made a hundred and sixty in the field." Ch 3: "That made two hundred and twenty in the field." Ch 8: "That made three hundred and forty-eight." |

## The word spine (`planning/word-schedule.json`)

| Word | Taught | Callbacks | The idea, and the line that teaches it |
|---|---|---|---|
| place | 1 | 2, 5 | the gate's places, which are people: "Four places a turn"; "Every place in the line is a promise" |
| promise | 1 | 2, 7 | promises to people: "Every place in the line is a promise" → "I promise" (2) → *Our promise: broken, by bad luck* (7); also 6, 10 (a truce), ep |
| choose | 1 | 3, 6 | the people you choose: "Tobin took his time to choose" → "quicker to say yes than to stop and choose" (3) → "Then choose the ones who turn up" (6); 9 "did not choose alone" |
| ground | 1 | 3, 8 | tactics: "I chose the ground" → "Tobin looked at the ground" (3) → "a stretch of ground before he crossed it" (8) |
| stay | 5 | 6, 10 | staying is brave: "A rearguard: the ones who stay"; "They only tried to stay" → "Stay. It's what we came for." (6) → "We're the best at staying"; "Stay. Just stay." (10); ep "better at staying" |
| ask | 6 | 8, 10 | asking before choosing: "I didn't ask you... So I stopped asking" → "sat everyone down round the fire, and asked" (8) → "Did you ask him?"; "What would you like?" asked Tobin (10) |
| gap | 6 | 8, 9 | the hole a missing person leaves: "Just a gap" → Lisk "found a gap in the brambles" (8) → "They held the gap at the farms" (9) |
| follow | 8 | 9, 11 | good people choose their leaders: "May I follow?" → "We'd rather follow somebody who already knows how" (9) → "I followed the rings" (ep) |

Why these: they are the book's own words for its five goals (tactics: ground; the people you choose: choose, place, follow; leading when there are never enough: ask, gap; an army changes: place; fairness and promises: promise; the thread "staying is brave": stay). None is Book 2's (count, ledger, seed, light, share, scout, ring, ford) or Book 1's (hush). Rejected: "turn" (the gate mechanic, but also "turn round", too loose for the tool), "squad" and "truce" (glosses, not ideas; truce is taught in ch 10, too late for two callbacks), "hold" (everywhere, so it teaches nothing). "ask" is used loosely from ch 1; ch 6 is where it gets its meaning. Glosses in speech: squad (1), boom (4), rearguard (5), truce (10).

## Plants and payoffs (checked on the page)

| Plant | Ch | Payoff | Ch |
|---|---|---|---|
| The Marshal, the soot thumb, the first snow | 1 | "the Marshal's man"; red coats that "never answered to the Throne"; the first snow, nobody comes | 10, ep |
| The ring ticks with the Heart | 1 | The answering tick | ep |
| "Not this turn" (Florian) | 1 | Two places in a hurry | 3 |
| Tobin places every archer himself; "It's quicker if I do" | 1 | "do it all himself. That was what he had always done." | 9 |
| "Every place in the line is a promise" | 1 | The empty place at the back (5); the gap (6); Bea teaches it (ep) | 5, 6, ep |
| Hal's limp "nothing" | 1 | "It isn't"; back on a stick | 5, 10 |
| Dunya's shield, one old dent | 1 | The plank road (2); a new dent beside the old one (9) | 2, 9 |
| Ivo: "Bring him home... blanket" | 1 | The blanket round his shoulders (10); "as Ivo had asked", Ivo tucks it in (ep) | 10, ep |
| The far bell | 1 | Rung for the hurt | 5 |
| *In the field: 80* | 1 | *everyone* | 10 |
| "Say it three times" | 2 | "You only had to say it once." | 7 |
| The promise; "who will you leave out?" | 2 | Broken (3); seen by Dunya (4); cost (5); owned (6); the choosing given away (9) | 3–9 |
| *Reed Road: nothing this turn* | 3 | Dunya reads it (4); "I read it on Pim's page" (6) | 4, 6 |
| "So that's where the tracks went" | 3 | Companies "stamping out of an old ring" | ep |
| The Larchwood ring, one gear missing | 3 | Gear fitted (5); six places (6) | 5, 6 |
| The Thief's wood song | 3 | Wend claps | 9 |
| "Was that fair?" | 4 | "Even the part you weren't sure of." | 10 |
| Osric: something that lasts | 4 | Tanks or bridge (7); half built (10); seven arches (ep) | 7, 10, ep |
| "I'd never lie to you. Or to Dunya." | 4 | The places he gave away without telling her | 6 |
| Bea frozen; "Just the one" | 5 | Gap (6), wall (7), lantern (8), road (9), teaching (ep) | 6–ep |
| The monks keep both sides' hurt | 5 | Sefa takes the hurt home (7); goes to the Silent Bell (ep) | 7, ep |
| Tam's sacks short | 5 | Lisk | 6 |
| "I'll be back for the end" | 6 | "Told you I'd be back for the end." | 10 |
| Lisk's second chance | 6 | Refuses the gold (8); handholds (10); the rings (ep) | 8, 10, ep |
| "Pay on the first of the month" | 6 | *Owed* (7); *paid* (10) | 7, 10 |
| "I'll come back" (Sefa) | 7 | Back with healers; "Did you ask him?" | 9, 10 |
| The Iron Captain's "Fall back. Once." | 7 | The crossbowmen | 9 |
| The Rust Gate, reader on a stool, the Brass Hills shine | 7 | Teodor; Lisk takes the ring | 8 |
| Wend told to wait | 7 | Her archers rise behind the ring | 8 |
| The gold ring, "Not yet" | 8 | The one that ticks | ep |
| The lantern, a hundred hands | 8 | Lights the climb; carried home | 10 |
| "May I follow? I'll only write it down." | 8 | Writing as he walks (10); the notebooks, "It could be yours" (ep) | 10, ep |
| The sleeping King seen from the hill | 9 | He wakes | 10 |

No plant is left unpaid. Paid without a plant: none. Book 4 previews on the page: rank 1 p26 (ch 9), 2 p24 (ch 7), 3 p25 (ch 5, 7), 4 p27 (ch 8), and 5 p30 (ch 7), 6 p29 (ch 8), 7 p23 (ch 7) in two or three lines each; touches p113 (Pocket's white flag, ch 4). p22's touch was cut (see above).

## The count, as it stands on the page

| Day | Ch | Change on the page | In the field | Shown as |
|---|---|---|---|---|
| 1 | 1 | Tobin's squad 20 ("With fifteen spears, that made twenty"); Ash Road archers 20; two squads of Dunya's shields 40 | 80 | *In the field: 80.* |
| 2 | 2 | Two squads of frost-throwers, two of spears (80) | 160 | "That made a hundred and sixty in the field." |
| 3 | 3 | Wend's archers, two places (40); Florian's twenty knights in two places (20); Dunya nothing | 220 | "That made two hundred and twenty in the field." |
| 4 | 4 | Osric's builders (20); six wagons, drivers not counted | 240 | *In the field: 240.* |
| 5 | 4 | Pocket's thirty | 270 | "the sum came out at 270" |
| 6 | 5 | Two more squads of shields (40); forty trainees | 350 | (Pim, ch 6) |
| 7 | 6 | Knights home −20; Hal −1 | 329 | *350. Knights: 20, home. Hal: home.* *329* *the one is Hal.* |
| 8–14 | 6 | Forty riders; one thief; fifteen stay on the farms | 355 | "Forty riders in, and one thief. Fifteen out" |
| 15 | 7 | Riders −40; Sefa and eight hurt −9; two tanks +2 | 308 | "Three hundred and fifty-five yesterday... *308.*" |
| 17 | 8 | Second batch, forty | 348 | "That made three hundred and forty-eight." |
| 18 | 9 | Sefa and twenty healers (21); thirty crossbowmen (30) | 399 | (Pim, ch 10) |
| 19 | 10 | Hal | 400 | *399*, *400* crossed out, *everyone* |

Every sum checks. Not counted: Mara, Pim, the drivers, the monks, Teodor.

## One voice: what was evened out

Past tense throughout; British spelling (no "toward", "color"); "said X" after the line; no "said Pell, who..."; Pim and Ivo without he or she; Mott they/them; Pell they/them; the Marshal without a pronoun. "The Rust Gate", "the Stone Gate" and "Gate Captain Teodor" in full where Tobin is near. Pim's dawn pages are the only digits in italics; narration sums are words (ch 2, 3, 7, 8) except the 270 Tobin writes down. Triple negatives only for Vell and the Iron Captain. Endings left as planned and varied: 1 ledger line and far bell; 2 an unanswered question; 3 a line Tobin has not read; 4 a question kept; 5 the low point; 6 warm dialogue; 7 a quarrel at dusk; 8 the three voices; 9 a ledger line crossed out; 10 the King's last line; ep "It could be yours."

## Open problems for the full-scenes pass (revision-2)

1. **The middle is told, not lived.** Ch 5's failure is a handful of lines ("Tobin opened his mouth... Hal was the nearest"). Grow Tobin's moment of choosing, and the empty place at the back, into a scene the reader sits inside.
2. **Dunya's arc is thin between 2 and 6.** She reads the page (4) and says nothing; give her a beat in 3 or 4 where she sees her people go without, and in 9–10 one more line of her own choosing (she picks who goes into the arch).
3. **Florian is a sketch.** Three appearances, all quick. Give him one charming scene (ch 3 at the gate, or ch 6 going home) so the coasting is likeable and the lesson kind.
4. **Hal's forgiveness and Tobin's sorry** are one line each. Ch 6 can show Tobin at the Larchwood ring longer.
5. **Pell's arc** (not heard → calls the time) has no middle after ch 4; one beat in 6 or 7.
6. **Wend** reads ground once (3) and waits once (7); her archers' moment (8) is two lines. Book 2's "the summer Wend was nine" and "a girl in the Whistling Wood once" can come back.
7. **Cut for length, worth restoring:** the p22 cellar offers; Tobin's coat in ch 1 (the look is only "the way he looked at all ground"); Tin saluting each squad; Pell's question in the cellar (never given); Osric's "Tomorrow I build a bridge" (ch 8); Teodor "not counted, a reader" (ch 8); Rivet's "You know what I mean"; Clatter's gold sent (ch 9, Mara's *Sorry it was late*); the soot-thumbed order soft as cloth (ch 6); the Iron Captain's crossbows (ch 7); the walk home with Hal named (ch 10); the valley turning to spades and mills (ep).
8. **The gate mechanics** are said in pieces (ch 1 rule, ch 3 knights take two each, ch 6 six places, ch 8 eight). Revision-2 should let one character puzzle the "more rings, more places" rule out on the page, so the reader discovers it.
9. **Tactics need room**: the frost road (2), the holding action (5), and the stone bridge (9) are all summary. Each wants the moment where a character sees the idea.
10. **"very" (23)** stays a signal: most are must-keeps; the reading passes should judge ch 10's seven.
