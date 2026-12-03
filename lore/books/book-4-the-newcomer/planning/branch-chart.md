# Book 4: how branches work, and minor knots (2 December 2026)

Chart: `planning/schematics/book-4-branches.svg` (made by `python3 -I tools/make_branch_chart.py`).

## How the branches work today
- **Big knots (11, 22, 31, 38):** every road passes through; what you have learned decides which doors are open.
- **Small knots (209 to 212):** one gathering before each big knot; they introduce people by who you sit with.
- **Side branches (20, four pages each):** a branch hovers over a page on its road, takes you through four pages, and rejoins the same road; no new road is created. The Warden has two (the Pine Hermit, the Ferryman's Daughter), and so does every other road.
- **Crossings:** a few choices carry a reader from one road to a neighbouring one (a guard to a trainer, a clerk to a smuggler). There are 59 today, concentrated in two pairs.

## Opportunities for minor knots (proposed, not wired)
A minor knot is a **shared stretch of two or three pages** where roads that do not meet today walk together for a while, then part. It is smaller than a small knot (which is a single page) and sits inside an act. Reserved ids 550 to 600.

| # | Minor knot | Act | Roads that meet | Where it sits | What they share | How they part |
|---|---|---|---|---|---|---|
| 1 | **The Bell Rope Night** | 1 | Warden, Sage-Healer, Voice | after The First Wave (5), before 209 | Everyone is on the hill when the bell will not stop: spears to the wall, bandages to Ivo, news to the square. | the wall, the wounded, the crowd |
| 2 | **Linnet's Oven** | 1 | Counting House, Broker, Voice, Sage-Healer | after Bartle's Book (60) and The Inn's Back Door (61) | The bakery after the wave: who pays for the flour, who is owed, who just wants bread. | honest sacks, back door, a warm word, a sore hand |
| 3 | **The Hill and the Field** | 1 | Rune-Reader, Grave Lord, Maker | between Under the Hill (64), Crow's Shovel (57) and The Pegboard (7) | The three odd corners of the meadow share one evening: the old tower, the grave field, the pegboard; Oda, Crow and Cogsworth's notes. | the book, the shovel, the gear |
| 4 | **The Ford Crossing** | 2 | Warden, Iron Captain, Go-Between, Sage-Healer | around The Ford (15) and The Ferry Rope (544) | One bank, four ways to stand on it: hold, raid, bargain, carry the wounded across. | hold, raid, bargain, heal |
| 5 | **Brassback's Table** | 2 | Broker, Counting House, Go-Between, Iron Captain | after The Baron's Brass (110) and Brassback's Dinner (320) | The Baron's long supper: clerk, smuggler, envoy and raiding captain at one table, each with something to sell. | books, brass, the truce, the raid |
| 6 | **The Fever Wagons** | 2 | Sage-Healer, Rune-Reader, Go-Between, Grave Lord | around The Fever Camp (102) | Fever on the road: the healer boils the water, the rune-reader tries a cure, the envoy crosses to the Horde camp, the grave-keeper digs. | water, rune, bridge, spade |
| 7 | **The Forge Opens** | 2 | Maker, Warden, Voice, Rune-Reader | around The Forge on the Hill (93) and The Apprentice (95) | The Keep's first forge lights: a smith, a guard, a teacher and a wizard each need something made. | crossbows, a whistle, a rune plate, a gear |
| 8 | **The Night Before the Gate** | 3 | Warden, Iron Captain, Voice, Grave Lord | before The Last Hill (116) | The fire the night before the Rust Gate: the squad, the mercenaries, the trainers and the one with the lantern, all awake. | the line, the pay, a song, the dead |
| 9 | **The Quartermaster's Tent** | 3 | Counting House, Broker, Sage-Healer, Maker | after The Army's Ledger (117) and The Foundry Fire (195) | Wagons, boots, bandages and brass: the army's supplies pass through one tent, and every road has a hand in it. | the count, the skim, the cure, the cart |
| 10 | **The Mist Field** | 3 | Rune-Reader, Grave Lord, Iron Captain, Go-Between | around The Mist Sortie (168) | The field where the Horde steps out of the air: runes to read, bones underfoot, a marsh road to hold, a stranger to talk to. | the rune, the dead, the road, the word |
| 11 | **The Council Hall** | 4 | Go-Between, Counting House, Voice, Broker | around The Vote (149) and The Council's Debt (187) | The council meets: a seat for the Horde, a loan on the table, a speech to make, a purse in a drawer. | the vote, the loan, the speech, the purse |
| 12 | **The Hospital Garden** | 4 | Sage-Healer, Grave Lord, Voice, Rune-Reader | around The Hospital (35) and The Dark Court (34) | A walled garden with a lantern in it: the healer's herbs, the grave-keeper's roses, a class on the lawn, a tower window. | herbs, roses, lessons, light |
| 13 | **The Brass Works Floor** | 4 | Maker, Counting House, Broker, Warden | around The Brass Works (33) and The Ladle (137) | The works at midday: pourers, a ledger, a hidden share and a guard at the gate. | the ladle, the wage, the share, the gate |

## Pairs of roads that never cross today, and the minor knot that would join them
| Pair | Minor knot that joins them |
|---|---|
| Warden and Maker | The Forge Opens; The Brass Works Floor |
| Warden and Rune-Reader | The Forge Opens |
| Warden and Broker | The Brass Works Floor |
| Warden and Grave Lord | The Night Before the Gate |
| Voice and Counting House | Linnet's Oven; The Council Hall |
| Voice and Rune-Reader | The Forge Opens; The Hospital Garden |
| Voice and Grave Lord | The Night Before the Gate; The Hospital Garden |
| Sage-Healer and Rune-Reader | The Fever Wagons; The Hospital Garden |
| Sage-Healer and Broker | Linnet's Oven; The Quartermaster's Tent |
| Sage-Healer and Iron Captain | The Ford Crossing |
| Sage-Healer and Go-Between | The Ford Crossing; The Fever Wagons |
| Counting House and Iron Captain | Brassback's Table |
| Counting House and Go-Between | Brassback's Table; The Council Hall |
| Maker and Broker | The Quartermaster's Tent; The Brass Works Floor |
| Maker and Grave Lord | The Hill and the Field |
| Rune-Reader and Grave Lord | The Hill and the Field; The Fever Wagons; The Mist Field; The Hospital Garden |
| Rune-Reader and Iron Captain | The Mist Field |
| Rune-Reader and Go-Between | The Fever Wagons; The Mist Field |
| Grave Lord and Go-Between | The Fever Wagons; The Mist Field |

24 pairs never cross today. The 13 minor knots join 19 of them; the remaining 5 are pairs with little in common (a candidate for a later knot or none).

## Design rules for a minor knot
- Two or three pages, then every road leaves through its own door; nobody is forced to meet anyone.
- Each road gets one page of its own inside the stretch (so a reader keeps their trade) and one shared page where the roads see each other.
- The shared page sets one small flag ("you met X") that a later ending or side branch can read. Flags are cheap; crossings of whole roads are not.
- A minor knot never needs a sheet; it opens to everyone on the roads it joins, so it adds readers' variety, not walls.
- Keep them to about one a book-third per act so the four big knots still read as the big ones.
