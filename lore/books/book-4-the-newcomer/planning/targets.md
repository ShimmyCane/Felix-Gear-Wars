# Book 4: targets (agreed 1 December 2026)

Rough estimates, not rules. The longest road is about 25 choice pages; the whole book runs to a few hundred pages, because most roads
never cross. "Now" is the framework in `tree.md` as checked by `python3 -I tools/lore_cyoa.py tree` (numbers in `report.md`).

## 1. The shape of the book
| | Target (full book) | Now (framework) |
|---|---|---|
| Pages in all | about 220 (200 to 300) | 160 (50 written, 110 stubs) |
| Choice pages | about 175 | 115 |
| Endings | 40 (30 to 50) | 45 |
| Choices per page | 2 on about 70%, 3 on about 20%, more on about 10% | 2 on 78%, 3 on 17%, more on 5% |
| Choices in all | about 2.2 per page | 279 (2.4 per page) |
| Longest road | about 25 choice pages | 21 |
| A full life | 18 to 25 choice pages | 13 to 21; 70% of life roads within 18 to 25 |
| Early ends | 3 to 15 pages in, at least one in every act | 3 to 16 pages in, in acts 1 to 3 (none yet in act 4) |
| Trap endings | about 6, 8 to 20 pages in | 10 |
| Traps that do not end the story | about 20 | 4 so far (marked `trap`) |
| Where roads meet again | 4 knots; most other roads never cross | 4 knots (the knots may have more than three choices) |
| Roads a reader can walk | about 2,000 to 5,000 | 865,019 (many small differences of order; the count is not a goal) |

## 2. Endings, and how many readers reach each
No single ending above 5% of readers; none below 0.5% unless it is meant to be rare (the dark lord, the far ring).

| Kind | Count (target) | Readers (target) | Count now | Readers now (predicted) |
|---|---|---|---|---|
| Life endings, two for each of eight trades | 16 | about 55% | 16 | 16% |
| Early ends | 12 | about 20% | 12 | 27% |
| Trap endings | 6 | about 10% | 10 | 21% |
| Small lives | 6 | about 15% | 7 | 36% |

**The biggest gap:** too few readers reach a life ending. The framework has the endings; what it lacks is pull. When the stubs are
written: make the roads that go on more tempting than the small endings beside them, move two or three trap endings into non-ending
setbacks, and keep early ends rare per page.

## Characters and growth (agreed 1 December 2026)
| | Target | Now |
|---|---|---|
| Starting character | 10 points over the six stats, 0 to 5 each (even, focused, or random) | as targeted (`start_points` 10, `start_max` 5) |
| What a choice gives | 1 to 2 net points (losses count against), often a thing carried; losses and injuries now and then | +1 on 130, +2 on 118; a thing on 26%; 4 losses |
| The six stats at the end | about 25 for the readers who build most | median 19, 90th percentile 22 |
| What the reader sees | nothing of the numbers; only the roads their sheet allows (draft mode shows the sheet and greys out the rest) | as targeted |

## 3. The rubric (how likely a choice is, from its wording)
A choice scores 1, plus each pull its wording shows (each once):

| Pull | Weight | Words that show it (examples) |
|---|---|---|
| Curiosity | 1.0 | follow, study, read, listen, secret, strange, hidden, old, learn, ring, lantern, map, deeper, find, write |
| Reward | 0.8 | coins, silver, gold, purse, pay, share, sell, chest, crown, buy, profit, wages |
| Danger | 0.7 | charge, alone, steal, run, dark, creep, spy, raid, chase, grab, wake, lead, skim |
| Doing right | 0.8 | help, share, save, sit with, warn, honest, fair, protect, give back, confess, heal, teach, tell, truth |
| Staying safe | 0.5 | stay, rest, keep, settle, wait, home, quiet, farm, safe, plant, stop |
| Momentum | 1.0 | at a knot, a road that goes on rather than ending |

Readers pick open choices in proportion to their scores. Warnings: a decision one choice wins by more than 70% (dull); a trap
predicted under 25% (too obvious); an ending over 5% of readers. Real reader choices replace the guesses when tracking is turned on.
