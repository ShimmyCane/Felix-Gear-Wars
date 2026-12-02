# Book 4: how it should end (agreed 2 December 2026)

The author's target for where readers finish. "Old endings are fine" (they can stay), but the **majority end young and happy**.

| Bucket | Readers (target) | What it is |
|---|---|---|
| **A. Happily ever after, young** | **50%** | A calling or a person found, in good health, "to be continued". Friend, partner or true love. No children, no pregnancy. |
| **B. Suboptimal** | **25%** | Not bad, not what you hoped: a setback you live through, a calling you settle for, a good thing with a cost, or a dark crown. |
| **C. Death or a serious problem** | **10%** | A real ending: lost, taken, hurt, exiled, or locked out of the valley. Rare and clear, never gory, written for a fifth grader. |
| **D. Special cases** | **15%** | Super-optimal: more than happy. Hero of the lands, an extended storyline (a hook into the next book), a time traveller, or a great plot twist. |

Each special case is reachable by a distinct, rarer road (high sheet, a carried item, or a knot choice), so no single ending is over 5% of readers (as before).

## 1. Where the 50 endings stand now (by count; reader shares need the checker walk)
| Bucket | Endings now | Count | Target by share |
|---|---|---|---|
| A. Happy and young | 39, 40, 42, 43, 44, 45, 46, 50, 77, 84, 114, 136, 141, 146, 148, 153, 154, 156, 157, 161 | 20 | 50% |
| B. Suboptimal | 41, 101, 155, and the traps that do not kill: 65, 66, 67, 94, 99, 112, 127, 129, 139, 150 | 13 | 25% |
| C. Death or serious | 47, 48, 49, 63, 71, 78, 90, 108, 123, 124, 130, 162, 169, 178, 179, 182, 184 | 17 | 10% |
| D. Special | none | 0 | 15% |

**Gaps:** too many early ends (17, and v7 predicted 27% of readers reaching them, against 10% wanted). No special endings at all.

## 2. How to get there
1. **Soften the early ends.** Keep about 6 of the 17 as real endings (47 Fallen, 63 Taken by the Horde, 71 Drowned at the Ford, 108 Buried by Your Own, 123 Lost in the Ring, 162 Clapped in Irons). The other 11 become setbacks that go on to a suboptimal or happy ending: 48 Lost, 49 Exiled, 78 Lost in the Pines, 90 Hunted, 124 Struck by the Ash, 130 Sold Out, 169 The Wrong Side of the Mist, 178 Caught Between, 179 The Arrow You Didn't Hear, 182 The Last Ridge, 184 The Fever Year. (These ids stay; their kind changes to `page`, with one or two new pages after each.)
2. **Grow the happy and young bucket.** Add one more happy ending for each trade that has only one (maker, merchant, rune-reader, grave-keeper), and make the "stay" roads at each small knot lead to a person found. The knots already offer 7 of these.
3. **Add the special endings** (seeds below) at about 2% of readers each, 8 of them. They hang off the small knots and the late pages, and need a rarer sheet or an item.
4. **Tune the rubric.** Give the roads that reach A a bit more pull, and warn when A is under 45% or C is over 12%. This is a number change in `cyoa_config.json` and `targets.md`; it needs the walk to check.

## 3. Special endings (seeds, ids 216 to 223; not wired into the tree yet)
| Id | Title | Kind | Needs | The special thing |
|---|---|---|---|---|
| 216 | Hero of the Lands | special | spear 3 and good 3, or item:scar and defence 3 | The valley sings about you; the gate is named after you. Hero, not just a keeper. |
| 217 | The Visitor from Tomorrow | special | runes 3 and item:mistmap | Time traveller: you step through the mist, and come out the morning before you first arrived, and you are the one who rings the bell. |
| 218 | The Remembered | special | intelligence 4 | You learn who you were: the family you forgot is looking for you, and finds you. Answers the lost-child opening. |
| 219 | The King's Own Chair | special | horde 3 and speech 2 | Great plot twist: the sleeping Rust King was a newcomer once, and hands you his chair. |
| 220 | Founder of the Second Meadow | special | runes 3 and item:heartbook | Extended storyline: you begin a new Heart on the far side, with "Book 5" as the hook. |
| 221 | The Mender of the Rings | special | forge 4 and runes 2 | You rebuild a ring that was broken, and it carries more than four squads. |
| 222 | Both Sides of the Bridge | special | works 3 and horde 3 | Everyone you ever helped is at the bridge. The two peoples name a day after you. |
| 223 | The Keeper of Second Chances | special | good 3 and healing 3 | You heal the Rust King, and the Horde goes home with a song. Great reversal. |

## 4. What this needs next
- Decide the exact reader shares with the walk once it can run (see `v8-map.md`: the walk is too slow with the small knots).
- Write the seeds as tree stubs when you pick which to keep; each special also needs a road to it from a small knot.
- Update the trophy room (note 4-46): specials show as gold trophies with a hook ("to be continued in Book 5" for 220).
