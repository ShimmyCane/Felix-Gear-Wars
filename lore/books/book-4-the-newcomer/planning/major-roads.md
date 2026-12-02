# Book 4: the ten major roads (agreed direction, 2 December 2026)

The author's design: **ten major roads**: three good, three neutral, three evil, and one dancer. Each road is built around a **dimension**
(wisdom, charisma, attacker, spellcaster, financier, expert craftsman). The nine trades already in the tree become the roads; two new
ones (the Shadow Broker and the Iron Captain) fill the evil side. The 150 endings are shared out so each road has about 15.

## 1. The ten roads
| # | Road | Dimension | Alignment | Entry (from the trades in the tree) |
|---|---|---|---|---|
| 1 | **The Warden** | Attacker | Good | soldier: the wall (2), the watch, the Iron Wall (23), the old wall (32) |
| 2 | **The Voice** | Charisma | Good | trainer: the scar, Lew's squad, Bea's batch (26), the Ash Road (121) |
| 3 | **The Sage-Healer** | Wisdom | Good | healer: the wounded (8), the hall (20), the bell road (25), the hospital (35) |
| 4 | **The Counting House** | Financier | Neutral | clerk and honest trader: the miller's ledger (10, 60), the count (16), the brass works (33) |
| 5 | **The Master Maker** | Expert craftsman | Neutral | maker: the pegboard (7), Sela's forge (18), the foundry (30) |
| 6 | **The Rune-Reader** | Spellcaster | Neutral | runes: Cogsworth's notes (55), the tower (19), the far ring (36) |
| 7 | **The Shadow Broker** | Financier | Evil | skimmer and smuggler: the flour (61), the paymaster's chest (58), the Baron's brass (110), the shadow trading house |
| 8 | **The Grave Lord** | Spellcaster | Evil | grave runes: Crow's shovel (57), the grave field (21), the rusted army (28), the dark court (34) |
| 9 | **The Iron Captain** | Attacker | Evil | raider and mercenary: the raiders' guide (86), the ford (15, letting the line break), the marsh road, the Rival Court (189) |
| 10 | **The Go-Between** | Charisma | **Dancer** | envoy and spy: among the scouts (6), Brassback's wagons (68), the envoy (113), the vote (149) |

**Dimensions at a glance:** two attackers (Warden good, Captain evil), two charisma (Voice good, Go-Between dancer), two spellcasters
(Rune-Reader neutral, Grave Lord evil), two financiers (Counting House neutral, Broker evil), one wisdom (Sage-Healer good), one craftsman
(Maker neutral). The gaps, if you want them filled later: an evil craftsman (a weapon-smith) and a neutral or evil sage.

## 2. How alignment works (uses the sheet that already exists)
The sheet already counts `good` and `evil` (and `law` and `chaos`). So:
- **Good road:** the road's own choices lean good; its endings need good at 3 or more and evil at 1 or less.
- **Evil road:** the same the other way: evil 3 or more, good 1 or less.
- **Neutral road:** a choice at each act lets you lean good *or* evil, and the next one lets you lean back. The neutral endings open when good and evil stay within 2 of each other and you have played at least 3 of them. A neutral reader can **dance**: a good act, an evil act, a good act, and the road still holds.
- **The Go-Between (the dancer):** only road where the endings need **good 3 and evil 3 together**. Every page on it has one good and one evil door, and the best endings ask for both.
- A road is chosen by the trade you choose in the first acts; alignment is chosen by how you answer on the way. The same trade can sometimes be walked good or evil (the clerk who skims is the Broker, the clerk who counts honestly is the Counting House).

## 3. Endings per road (target about 15; mix 50% happy, 25% suboptimal, 10% serious, 15% special)
Counts include the old endings (re-tagged) and the 102 new stubs in `endings-v8.json` (21 of them re-written for the two new evil roads).
Specials need the dimension at 3, and the Go-Between's and the evil roads' specials are twists (a hidden hero, a forgiven tyrant, a Book 5 hook).

| Road | Dimension | Alignment | Entry | Happy | Sub | Serious | Special | All |
|---|---|---|---|---|---|---|---|---|
| The Warden | Attacker | Good | soldier, the wall, the watch | 8 | 3 | 4 | 2 | 17 |
| The Voice | Charisma | Good | trainer, teacher, speaker | 8 | 3 | 0 | 2 | 13 |
| The Sage-Healer | Wisdom | Good | healer, scholar | 8 | 5 | 2 | 2 | 17 |
| The Counting House | Financier | Neutral | clerk, honest trader | 8 | 2 | 2 | 2 | 14 |
| The Master Maker | Expert craftsman | Neutral | forge, pegboard, bridges | 8 | 4 | 0 | 3 | 15 |
| The Rune-Reader | Spellcaster | Neutral | runes, rings | 8 | 4 | 3 | 3 | 18 |
| The Shadow Broker | Financier | Evil | smuggler, skimmer | 7 | 4 | 1 | 2 | 14 |
| The Grave Lord | Spellcaster | Evil | grave runes | 6 | 6 | 1 | 2 | 15 |
| The Iron Captain | Attacker | Evil | raider, mercenary | 7 | 3 | 2 | 3 | 15 |
| The Go-Between | Charisma | Dancer | envoy, spy | 7 | 4 | 1 | 2 | 14 |
| **All** | | | | **75** | **38** | **16** | **23** | **152** |

After softening two serious endings into setbacks (169 and 184, see `endings.md`) the totals are 75 happy, 37 suboptimal, 15 serious,
23 special: **150**.

**Still uneven** (fix when wiring): the Voice and Maker have no serious ending (add one each, or move one from the Warden, who has 4);
the Rune-Reader has 18 (move one to the Sage-Healer); the Counting House, Broker and Go-Between are a stub or two short of 15.

## 4. What the evil roads need that the tree does not have yet
Pages for the two new roads, hung off existing ones, each a short sketch:
- **Broker (7):** the silent partner at the trading house (133), the gambling dice at the crossroads post (85), the toll road (158), the Baron's brass (110), the Brass Hills contract (170).
- **Captain (9):** the free spears (a mercenary company), the duel at the ford (15), the Iron Captain (23), the Pines (73), the Rival Court (189), the mist (168).
- Both need an early choice that tips a reader onto them (skimming flour at 61, taking the paymaster's chest at 58, the raiders' guide at 86), which exist now.

## 5. Next
1. Tag every existing page with its road(s) in `tree.md` (a `road` field in the story editor, so the map can colour by road and show the alignment).
2. Write the page stubs for the Broker and the Captain and wire the 102 ending stubs (`endings.md`).
3. Add the alignment rules to `cyoa_config.json` (needs for each ending) and check shares when the walk can run.
4. Trophy room: each trophy shows its road and its dimension, and gold for specials.
