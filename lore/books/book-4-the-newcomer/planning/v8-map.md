# Book 4, version 8: what we keep, what goes, and the new map (2 December 2026)

Source: the 12 reader notes (`todo.md`) and the author's decisions. v8 is a pass over the v7 tree: **every page id, trade, road, trap and knot stays**;
time, mood and the start change. Diagram read: `planning/schematics/book-4-d.svg` (the 50-page plan) and `book-4-tree.svg` (the whole tree).

## 1. The diagram, element by element
| Element in the diagram | Verdict | Why |
|---|---|---|
| Left-to-right shape: Start, Act 1 to Act 4, endings | **Keep** | It already maps one act to each campaign (1 to 4). The reader enters each campaign through a knot, which is what the author wants. |
| The four gold knots (11, 22, 31, 38) | **Keep the ids, rewrite the time** | Their texts open with "years pass", grey hair and aching knees. They become "a season later". A small knot is added before each (see 3). |
| Act pages (2 to 10, 51 to 67, 12 to 21, 68 to 112, 23 to 37, 113 to 189) | **Keep** | The roads, trades, traps and characters are the book. Only a few words of age need fixing (about 82 hits, mostly in the endings and the knots). |
| The sheet (six stats, ten points) and the road codes | **Keep** | Untouched by the timeline. Page 1 gets a setup panel (name, sex, stats, Randomize) in front of it. |
| Era letters A to J in `cyoa_config.json` (youth, the Works years, the long road, the settled valley) | **Relabel** | They read as years of a life. They become seasons: first week, first season, the road, the war's turn, the truce, the second voice. |
| Eight "life endings" (39 to 46) and the later life endings (136, 141, 146, 148, 153 to 156) | **Rewrite, keep ids** | They end in old age and death ("forty years", "when you die"). They become a calling or a person found, ending "to be continued". |
| Small lives (50, 77, 84, 101, 114, 157, 161) | **Rewrite, keep ids** | They read as retirement. They become "this is what I do" with a friend or partner. |
| Early ends and traps (47, 48, 49, 71, 78, 90, 108, 63 and the traps) | **Keep** | Not about age. |
| "Retire / rest" doors at knots (50, 114, 160, 161, 159) | **Reword** | "Grow old with the meadow" and "lay down your work and rest" become "keep a small calling at home" doors. |
| Stub ends of Bartle (60), the apprentice (95) and the tank (176) | **Extend** | The readers said they jump away. They get 3 to 5 new steps each (see 2). |
| The big knots alone introducing every character at once | **Add small knots** | See 3 (note 4-11). |

## 2. New stubs in `tree.md` (ids 197 to 215, all `sketch`)
| Thread | Pages | What it does |
|---|---|---|
| **Bartle's leak** (note 4-60) | 197 The Night in the Loft; 198 Corin's Cart; 199 Bartle's Answer; 200 The Mill's New Book; 201 The Wage; 202 A Second Hand in the Book | Both choices on page 60 now run 3 to 4 steps. The leak is Bartle's nephew Corin, who sells flour at cost to a hungry Horde village. It mirrors page 196 (the Horde girl who steals herbs). Return it later at 111, 166 and 153. |
| **Mab** (note 4-95) | 203 Mab's First Gear; 204 The Gear on the Pegboard; 205 The Quiet Forge | Teaching Mab, or not, has a consequence. She appears at the road fires (210) and, if taught, takes the hammer in ending 141. |
| **The tank** (note 4-176) | 206 Under the Arrows; 207 Osric's Tackle; 208 The Crew's Walk | The tank is dug out (and named The Goose) or the crew is saved; the crew remembers it at 32 and 134. |
| **Small knots** (note 4-11) | 209 Supper at the Bell; 210 The Road Fires; 211 The Long Table at the Keep; 212 The Lantern Evening | One small gathering before each big knot. Every page that led into a knot now leads into its small knot first. Characters are introduced by who you sit with, not all at once. |
| **Catch-up** (note 4-11) | 213 A Season at the Keep; 214 A Season at the Wall; 215 A Season on the Hill | A door on each of 210, 211 and 212 for a reader who lacks what the next knot needs: a season of learning, then on to the knot. It goes forward only (the checker cannot walk loops). |

## 3. Time in v8
| Act | Campaign | When | What changes |
|---|---|---|---|
| Start | 1 | The first week | Page 1 setup panel, then the lost morning. |
| Act 1 | 1 | The first month | Pages 2 to 10, 51 to 67. |
| Small knot 209 and knot 11 | 1 to 2 | End of the first season | "A season passes", not years. |
| Act 2 | 2 | The second season | The road, the Works, the long winter. |
| 210 and knot 22 | 2 to 3 | Late spring | The gate opens. |
| Act 3 | 3 | A summer | The Iron Wall, the war. |
| 211 and knot 31 | 3 to 4 | Autumn | The truce. |
| Act 4 | 4 | The next winter | The town, the hospital, the far ring. |
| 212 and knot 38 | 4 | The turn of the year | The second tick. |
| Endings | | About a year in | A calling or a person. To be continued. |

## 4. Endings, by mood (ids kept)
- **Calling:** 39 Keeper of the Wall, 40 Master of the Brass Works, 43 The Valley's Healer, 136 Captain of the Watch, 141 The Toolmaker, 146 The Herbal Alchemist, 148 Keeper of the Rings, 153 Auditor of the Valley.
- **A person found:** 42 The Lantern Penitent, 44 Through the Far Ring, 45 Voice of the Valley, 50 A Quiet Life, 77, 84, 157, 161.
- **Both:** 46 The Bridge Between, 154, 155, 156.
- **Dark:** 41 Dark Lord of the Reed Sea (alone, no one to share it).
- A trophy room (note 4-46) lists these by tag.

## 5. Still to do (not yet written)
- Rewrite the text of the endings and of knots 11, 22 and 31 on the published pages. Their choices changed, so each also gets a small text edit leading into the new small knot.
- Write the small-knot pages and the sketches above in full.
- Relabel the eras in `cyoa_config.json` and `roads.md`.
- Page 1 setup panel; the four recommended names; the audio name bank.
- Tag-light dialogue; the trophy room; the settings button and back trail in `lore.html`.
