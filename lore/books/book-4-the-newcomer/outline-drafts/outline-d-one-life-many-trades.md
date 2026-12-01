# Book 4, outline D: One Life, Many Trades

**One line:** one whole life, from the morning the Heart first ticks to the settled town. You pick up trades as the campaigns pass, the
skills of one trade feed the next, and a character sheet in the back decides which doors are open to you.

**Status:** chosen direction (built on outline A, with the author's changes of 1 December 2026): an in-app book of 50 pages, every page a
decision, no dice. Eight endings that reach the end of a life, four that end it early. More branches grow where readers go (see Tracking).

## How it differs from A
- **Trades, not one profession.** You learn the skills of several trades over a life, and they cross over (a rogue's quick hands and a
  clerk's ledger make an auditor; a farmer's seasons and a smith's forge make a toolmaker).
- **A character sheet.** Stats, skills, inventory and wealth decide which choices you can take. Some paths are steep and structured
  (rogue to wealthy manufacturer); some are easy and dark (the dark lord's road asks little and costs a lot).
- **Alignment.** Two axes, good to evil and lawful to chaotic, move with your choices. A few doors open only at one corner of the grid.
- **Many exits, and second chances.** A bad or weak choice can end the story or set you back; an injury can end one trade and start
  another. The knots still bring every path that is alive back together.

## The character sheet (kept in the back of the book, or on screen)
| Group | What it holds | Example use |
|---|---|---|
| **Body** | Health (hit points), Strength (damage), Dexterity, Defence | A wound lowers Health; at 0 the story ends with a "what you left behind" card |
| **Mind** | Intelligence, Charisma | Charisma 3 talks a captain out of a fight; Intelligence 3 reads the old runes |
| **Skills** | Weapons (spear, bow, blade, crossbow); tools (forge, plough, mill, saw, ledger, trade); magics (runes, frost, fire, summoning, grave runes); ways (stealth, healing, speech, song) | "Forge 2 and Ledger 2: you may open the brass works" |
| **Inventory** | Things you carry (a copper gear, a lantern, a lock-pick, a rune book) | Some stations ask "if you carry the lantern" (kept rare) |
| **Wealth** | Coins, debts, land | Buying a share of a mill; paying a mercenary; owing the Works |
| **Alignment** | Good, neutral or evil; lawful, neutral or chaotic (a 3 by 3 grid) | Only a lawful character is offered the town desk; only an evil one is offered the grave runes |
| **Trust** | With the Works, the Horde folk, the villages | Low trust closes the court's doors |

Stats start low (1 to 3) and rise by doing things, not by choosing numbers. The rules are few and written once, in a short table at the back.

## How trades cross over (first pass)
| Skills from | plus | open |
|---|---|---|
| Rogue (stealth, quick hands) | Clerk (ledger) | Auditor, or a smuggler who keeps honest books |
| Farmer (seasons, plough) | Smith (forge) | Toolmaker; the first water mill |
| Soldier (spear, defence) | Teacher (speech) | Trainer of the green squads |
| Healer (healing) | Rune scholar (runes) | Herbal alchemist; the town's hospital |
| Spy (stealth, speech) | Trader (trade) | Ambassador to the Horde folk |
| Grave runes (summoning) | Healer (healing) | The lantern penitent: the only way back from the dark road |

## The book: fifty pages, every page a decision
Decided on 1 December 2026: an in-app book of **50 pages**. Every page up to an ending is one decision ("turn to page 15"); the last 12
pages are endings. **You can't jump from one trade to another:** your trade grows out of what you have done, because each choice adds a
stat or a skill, and later doors open only if you have the right ones (a pickpocket needs a ledger before the brass works will have them;
a healer cannot wake the dead without the grave runes). No dice: a door is open or shut, and the page says why.

- **Act 1, Campaign One (pages 1 to 10):** you arrive, choose where to go (the wall, Oda's workshop, the market), and learn a first trade.
- **Knot 1 (page 11), the Heart leaves the meadow.** Years pass. The Works' guard or its halls take only those with the right skills; anyone can stay.
- **Act 2, Campaigns Two (pages 12 to 21):** the long road and the Works, years later again: the ford, the count, the back roads, the forge,
  the tower, the healers' hall, the grave field.
- **Knot 2 (page 22), the gate opens.** You are older now. Eight roles through the gate, each behind its own door; anyone can stay home.
- **Act 3, Campaign Three (pages 23 to 30):** the Iron Wall, Clatter's pay, the bell road, Bea's batch, the night on the hill, the rusted
  army, two masters, the foundry.
- **Knot 3 (page 31), the truce.** Six lives in the settled valley, each behind a door.
- **Act 4, Campaign Four (pages 32 to 37):** the old wall, the brass works, the dark court, the hospital, the far ring, the town square.
- **Knot 4 (page 38), the Heart's second voice:** your whole sheet decides which of eight endings you can reach.
- **Endings (pages 39 to 50):** eight that reach the end of a life (39 to 46) and four that end it early (47 Fallen, 48 Lost, 49 Exiled,
  50 A Quiet Life, which is also always open at a knot). An early ending offers "go back to the last knot".

**The sheet:** Health, Strength, Dexterity, Defence, Intelligence, Charisma; skills Spear, Forge, Ledger, Trade, Runes, Grave runes, Healing,
Stealth, Speech; Coins; things carried; alignment on two axes (good and evil; law and chaos); trust with the Works and with the Horde folk.
Everything starts at 1 (skills and alignment at 0) and moves only through choices.

**Plan syntax** (read by `tools/lore_cyoa.py`, which checks the plan and the written pages, and by the diagram tool):
`page | title | kind | target choice text (needs ...) {effects}; ...`. Needs: `skill N`, `and`, `or`, `evil N`, `good N`, `law N`,
`chaos N`, `item:name`. Effects: `skill+N`, `skill-N`, `good+N`, `evil+N`, `law+N`, `chaos+N`, `item:name`.

```pages
1 | The Morning the Heart Ticked | start | 2 Run to the wall, where spears are being handed out {strength+1, spear+1}; 3 Follow the old woman with the oil can up the hill {intelligence+1}; 4 Stay in the market, where the bread is {dexterity+1, coins+1}
2 | The Wall | page | 5 Take a spear and climb onto the wall {spear+1, defence+1, law+1}; 6 Volunteer to creep out and spy on the Horde's camp {stealth+1, dexterity+1}
3 | Oda's Workshop | page | 7 Learn the pegboard, gear by gear {forge+1, intelligence+1}; 8 Help Oda with the wounded {healing+1, good+1}
4 | The Meadow Market | page | 9 Lift the purse of a fat Horde paymaster {stealth+1, chaos+1}; 10 Carry sacks for the miller for honest pay {strength+1, trade+1, law+1}
5 | The First Wave | page | 11 Hold the line beside the gear-fighters {defence+1, good+1, works+1}; 47 Charge down the slope alone {strength+1}
6 | Among the Scouts | page | 11 Slip back and warn the wall {stealth+1, good+1, works+1}; 11 Stay by their fire and tell them about the wall {evil+1, horde+1, chaos+1}
7 | The Pegboard | page | 11 Carve a better gear {forge+1}; 11 Read Captain Cogsworth's old notes (needs intelligence 2) {runes+1, item:notes}
8 | The Wounded | page | 11 Sit with a dying soldier all night {healing+1, good+1}; 11 Take the grave-digger's coins and help him dig {coins+2, grave+1, evil+1}
9 | Quick Hands | page | 11 Empty the paymaster's chest (needs dexterity 2) {coins+3, stealth+1, chaos+1}; 11 Hand the purse back with a bow {charisma+1, good+1, law+1}; 49 Run for it with the purse
10 | The Miller's Sacks | page | 11 Learn to keep the mill's ledger {ledger+1, intelligence+1}; 11 Skim a little flour to sell on the side {coins+2, trade+1, chaos+1}
11 | Knot 1: The Heart Leaves the Meadow | knot | 12 Go with the Heart and join the Works' guard (needs spear 1 or defence 2); 13 Go with the Heart and take up a craft (needs forge 1 or runes 1 or healing 1 or ledger 1 or trade 1); 14 Stay behind in the emptying meadow
12 | The Works' Guard | page | 15 Ride guard on the Heart's wagon down the long road {spear+1, defence+1}; 16 Guard Mara Quill and learn her counting {ledger+1, law+1}
13 | The Works' Halls | page | 18 Work at Sela's forge (needs forge 1) {forge+1}; 19 Climb the wizards' tower (needs runes 1) {runes+1}; 20 Join the healers' hall (needs healing 1) {healing+1}; 16 Keep the stores with Mara (needs ledger 1 or trade 1) {ledger+1}
14 | The Empty Meadow | page | 17 Run goods along the back roads (needs stealth 1 or trade 1) {trade+1}; 21 Keep the grave field with the old digger (needs grave 1) {grave+1}; 15 Walk to the Works and sign on as a wagon guard (needs spear 1) {defence+1}; 50 Settle in the meadow for good
15 | The Ford | page | 22 Hold the ford against the Horde's wave {spear+1, defence+1, works+1}; 22 Take a blow meant for your friend {health-1, speech+1, good+1, item:scar}
16 | The Count | page | 22 Share the grain with hungry Bramley Cross {good+1, charisma+1, works+1, ledger+1}; 22 Sell the spare grain at a good price {coins+3, trade+1, ledger+1}
17 | The Back Roads | page | 22 Keep honest books, even for smuggled goods (needs ledger 1) {ledger+1, coins+2, law+1}; 22 Ride with the Horde's raiders against the Works' convoys {stealth+1, horde+1, evil+1}
18 | Sela's Forge | page | 22 Invent a better crossbow trigger (needs intelligence 2) {forge+1, intelligence+1}; 22 Rush the order and cut corners {coins+2, health-1}
19 | The Wizards' Tower | page | 22 Study the Heart's ticking (needs runes 2) {runes+1, intelligence+1}; 48 Steal a lantern from the marsh to study it
20 | The Healers' Hall | page | 22 Go with the healers on the long road {healing+1, good+1}; 50 Stay and run the hall for the rest of your days
21 | The Grave Field | page | 22 Speak the grave runes aloud (needs grave 1) {grave+1, evil+1}; 22 Burn the rune book {good+1, healing+1}
22 | Knot 2: The Gate Opens | knot | 23 Go through with a squad (needs spear 2 or defence 3); 24 Go through as the army's paymaster (needs ledger 2 or ledger 1 and coins 3); 25 Go through as a field healer (needs healing 2); 26 Train the green squads at the Keep (needs speech 1 or item:scar); 27 Go through as a battlemage (needs runes 2); 28 Go through and wake the rusted fallen (needs grave 2 and evil 1); 29 Go through as a spy for whoever pays (needs stealth 2 or stealth 1 and horde 1); 30 Stay and build the foundry (needs forge 2); 50 Keep a small farm and let the young ones go
23 | The Iron Wall | page | 31 Strike the wall's far end with everyone {defence+1, law+1, works+1}; 47 Charge Teodor's shield ring alone in the dark
24 | Clatter's Pay | page | 31 Pay the riders from your own purse (needs coins 3) {coins-3, charisma+1, good+1}; 31 Make them wait, and keep the books straight {law+1, ledger+1}; 49 Keep the pay for yourself
25 | The Bell Road | page | 31 Go forward with Sefa {healing+1}; 31 Stay with the wounded and the monks {good+1, charisma+1}
26 | Bea's Batch | page | 31 Send them to hold the road alone {speech+1, good+1}; 31 Keep them close and safe {law+1, speech+1}
27 | Night on the Hill | page | 31 Help the Ash Wizard lay his cloud {runes+1}; 48 Step into Lisk's strange ring early
28 | The Rusted Army | page | 31 March your army on the Stone Gate {grave+1, evil+1}; 31 Turn the army on the Horde, for the Works {good+3, works+2}
29 | Two Masters | page | 31 Confess everything to Tobin {good+1, law+1, works+1, charisma+1}; 31 Keep selling to both sides, carefully (needs stealth 3) {coins+3, horde+1, chaos+1}; 49 Sell the Works' plan to Gate Captain Teodor
30 | The Foundry | page | 31 Build the tanks {forge+1, coins+2}; 31 Build Osric's bridge {forge+1, good+1}
31 | Knot 3: The Truce | knot | 32 Keep the Stone Gate's wall (needs spear 2 or defence 3); 33 Buy a share of the brass works (needs ledger 2 and coins 4 or forge 3); 34 Hold the Reed Sea with your rusted army (needs grave 2 and evil 2); 35 Open a hospital and a school (needs healing 2 or speech 2); 36 Follow the far tick to Lisk's ring (needs runes 3); 37 Stand for the town council (needs charisma 2 or horde 2 or works 2); 50 Lay down your work and rest
32 | The Old Wall | page | 38 Train the town watch {law+1, speech+1, spear+1}; 38 Let the wall become a garden {good+1, charisma+2}
33 | The Brass Works | page | 38 Pay fair wages and take slower profits {good+1, law+1, coins+3}; 38 Squeeze every coin out of the works {evil+1, coins+5}
34 | The Dark Court | page | 38 Crown yourself lord of the Reed Sea {evil+2, grave+1}; 38 Light a lantern on your tower {good+3, healing+1}
35 | The Hospital | page | 38 Teach every newcomer what you know {speech+1, good+1}; 38 Heal the Horde folk first {horde+1, healing+1}
36 | The Far Ring | page | 38 Listen to the second tick {runes+1}; 38 Write down everything before you go {intelligence+1, speech+1}
37 | The Town Square | page | 38 Speak for the Horde folk {horde+1, charisma+1}; 38 Speak for the old villagers {works+1, charisma+1}
38 | Knot 4: The Heart's Second Voice | knot | 39 Keep the wall to the end (needs spear 2 and law 1 or spear 3); 40 Run the brass works to the end (needs ledger 2 and coins 6 or ledger 2 and good 2 or forge 4 or forge 3 and coins 5); 41 Rule the Reed Sea (needs grave 2 and evil 2); 42 Carry the lantern (needs grave 1 and good 1); 43 Heal and teach to the end (needs healing 2 or speech 2); 44 Answer the second voice (needs runes 3); 45 Speak for the whole valley (needs charisma 3 or works 3); 46 Stand between the two peoples (needs horde 2); 50 Sit by the Heart and rest
39 | Keeper of the Wall | end |
40 | Master of the Brass Works | end |
41 | Dark Lord of the Reed Sea | end |
42 | The Lantern Penitent | end |
43 | The Valley's Healer | end |
44 | Through the Far Ring | end |
45 | Voice of the Valley | end |
46 | The Bridge Between | end |
47 | Fallen | end |
48 | Lost | end |
49 | Exiled | end |
50 | A Quiet Life | end |
```

## Tracking (so the book grows where readers go)
- **Every station and every choice has a short id** (for example `c2-wagon-03`, choice `b`). The map is generated from the same ids.
- **When a reader makes a choice, the app records one line:** the station, the choice, the path tag, the knot reached, the alignment corner,
  and a random reader number for that reading (no names, no personal details; a family's children can be told apart only by the number).
  It goes into the Family Supabase project as a new table (SQL in `supabase/`, applied only when Jimmy asks, as with `fgw_notes`).
- **A heat map of the schematic:** the same diagram, with each path's line as thick as the number of readers on it, each exit marked with
  how many ended there, and each knot showing which corners of the alignment grid arrived. Made by the diagram tool from an export of the table.
- **How it grows:** after each round of reading, the busiest stations get new branches first, the never-taken ones are reviewed or cut,
  and a path that many readers almost finish (a popular loop) can become a new trunk.

## Game link
Campaign One is the first column, Campaigns Two and Three the next two, Campaign Four the last: the trades match each campaign's world
(the wall and the pegboard; the long road and the Works; the gate and the lanes; the settled town and its jobs).

## Open questions (with a recommendation)
1. **Book or app?** The character sheet and tracking point to an in-app book first. *Recommended:* in-app first; a printed edition later
   with the sheet as a page to copy.
2. **Dice?** Stats could decide some outcomes by chance. *Recommended:* no dice at first: thresholds only, so a child can see why.
3. **How dark the dark road goes** for middle-grade readers. *Recommended:* the "dark army" is the Horde's rusted armour, woken by grave runes
   (no gore); evil costs Trust and friends, shown plainly.
4. **The old "Supply Roads" idea:** fold its travelling map into P6 (the merchant's road)?
