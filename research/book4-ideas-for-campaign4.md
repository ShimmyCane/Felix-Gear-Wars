# Ideas from the book 4 planning (for the settled valley)

Source: branch `claude/hopeful-fermat-0268m7`, `lore/books/book-4-the-newcomer/` (bible.md, arc.md, the outline-d file, planning/report.md) and `planning/schematics/book-4-d.svg`. The book is a 50-page choose-your-own-adventure; its Act 4 is "the settled valley" (pages 32 to 37), which is Campaign 4. Nothing here is built. Each idea says where it comes from and what it would take in and give out, so it can go into `js/c4-data.js` once you pick it.

## Buildings

| Idea | Book source | In the valley | Takes in | Gives out |
|---|---|---|---|---|
| Hospital | p35 The Hospital (healing 2 or speech 2) | Heals the hurt and the sick; a healer works here | herbs, remedy | healing (people recover faster; later, fewer deaths) |
| Brass works | p33 The Brass Works (ledger 2 and coins 4, or forge 3) | Makes brass fittings from copper and iron | copper, iron, coins | brass (a trade good, and needed for the big homes) |
| Water mill | p10 and p16 (the first water mill, a toolmaker's trade) | A mill on the stream that grinds without carrying grain | none (uses the stream) | flour, cheaper to run than the windmill |
| Plough house | p13/p16 (a farmer's plough) | Ploughs the farm's plots; a farm with a plough yields more | planks, iron | a faster farm (more plots per season) |
| Town watch | p32 The Old Wall (train the town watch) | Trains the guard for the wall and the gate | bread, tools | protection (the garrison amenity we have not built) |
| Garden wall | p32 (let the wall become a garden) | The old wall grows herbs and honey: a place for the apiary and herb garden | stone | herbs and honey |
| Town square | p37 The Town Square (charisma 2, horde 2 or works 2) | A square where the market, the council and the folk meet | planks, stone | a civic amenity: happiness across the valley |
| Trading post | p17 The Back Roads, p34 (ambassador to the Horde folk) | Trade with the neighbouring folk for goods we do not make | coins, cheese, cloth | goods we lack (ore, copper), at a price |
| Far ring (calendar) | p36 The Far Ring, p44 (listen to the second tick) | A ring of stone that keeps time with the Heart: the calendar of the valley | runes | the year (the Town hall's calendar from the earlier idea) |

## Roles (people, each with a trade)

| Role | Book source | In the valley |
|---|---|---|
| Town watch | p32 (spear, defence) | Guards the wall and the gate (with the town watch building) |
| Herbal alchemist | p146 The Herbal Alchemist (healing, runes) | Works the hospital and the apothecary |
| Toolmaker | p141 The Toolmaker (forge, plough) | Works the smithy and the plough house |
| Auditor | p153 Auditor of the Valley (ledger, stealth) | Works the counting house; sells surplus for coins |
| Trader | p155/p17 (trade, stealth) | Works the market and the trading post |
| Trainer of the green squads | p26 (speech) | Trains new people in the school |
| Rune scholar | p19 (runes) | Works the far ring and keeps its time |
| Clatter's riders (hired) | p24 Clatter's Pay | Hired riders who carry goods on the roads |

## Resources

| Resource | Book source | In the valley |
|---|---|---|
| Copper | p13/p39 (a copper gear) | From a copper mine; the brass works uses it |
| Brass | p33/p40 | Made from copper and iron; a trade good and a big-home material |
| Lantern oil | p48 (the lantern), p42 (the Lantern Penitent) | Made from honey or fish oil; lights the homes and the hospital at night |
| Runes | p19, p27 (rune scholars) | Mined at the rune stones; the far ring uses them |

## Mechanics

- **Cross-trades (p1 of the outline, "How trades cross over").** A worker who has two trades that match a building gets a bonus there: a clerk who is also a trader runs the market better, a farmer who is also a smith makes better tools. This is the "expertise" idea taken further: it rewards training in two things, not only one.
- **Trust.** The book uses trust with the Works and with the Horde folk. For the valley: trust with the neighbours opens the trading post; low trust closes it.
- **Alignment (lawful or chaotic; good or evil).** Some buildings suit some towns better (a town watch for a lawful town; a Reed Sea lord's court for an evil one). This is a later idea; it fits the endings more than the economy.
- **The sheet decides the doors.** Each home type and each trade building unlocks by what the valley has done (we already do this with amenities for cottages and manors).

## Notes for choosing

- The strongest fit with what we have: the hospital (heals the hurt; a use for herbs and remedies), the water mill (a cheaper flour route), the town watch (the protection amenity we had not built), and the far ring (the calendar the Town hall was meant to keep).
- Copper and lantern oil would be new resources. Brass would be the first resource made from two others.
- None of this is in the economy yet. The economy check (`tools/economy_table.py`) will say if a new input has no source or a new output is never used.

## Open

- Whether the Reed Sea, the dark court and the eleventh ring belong in Campaign 4 or only in book 4.
- Whether the book's endings (keeper of the wall, brass works master, healer, and so on) should show as valley achievements.
