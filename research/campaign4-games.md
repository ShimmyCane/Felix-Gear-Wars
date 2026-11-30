# Campaign 4: what we can learn from other games (research)

Status: early research, not a decision. Companion to `research/campaign4-plan.md`.

Scope: city builders and economy sims that are peaceful or mostly peaceful, from the classic era (the games Jimmy grew up with, as remembered) to recent releases. Recent sources were checked with web search in November 2026; classic entries are from general knowledge and are marked as such where a specific claim matters. Nothing here copies a game's names, art or levels (project rule). We only take mechanics and lessons.

## 1. Classic builders (the "train one soldier" era)

| Game | What it did | Take | Avoid |
|---|---|---|---|
| **Caesar III** (1998) and **Pharaoh** (1999) | Houses grow when they have food, goods and a service; industry needs workers that walk from housing. Trade routes, storage, monuments. | The chain is visible: a worker walks, a cart walks, a house grows. Growth is a reward you earn by feeding the right things. | Hidden timers that fail the level with no warning. Many small mandatory checks. |
| **Stronghold** (2001) and **Crusader** (2002) | Castle walls, a lord's economy, and a slow but very readable fight. Crusader was built on the same engine and refined for about a year of play and balance (per Firefly, via Hooked Gamers). | Building a castle is itself a satisfying job. Sieges can be a set piece, not the whole game. | Tiny unit numbers that take ages to recruit. The "effort per soldier" feel is a love, but a child feels it as waiting. |
| **The Settlers** series (Blue Byte, from 1993) | Carriers, roads and a settler per job; the map is a web of flags and roads. Combat is a side part. | Roads and carriers make the logistics visible, and watching them meet is the joy. Every settler is a little worker. | Flags and roads needing exact placement; a lot of micro-management, which keeps the player busy instead of watching. Keep hauling automatic in our game. |
| **SimCity 2000** (1993) | Zoning, utilities, the city as a system with a dashboard. | A "why is this building not growing" panel is the most useful thing a builder can show. | Disasters and fiddly budgets as the main way to lose. |
| **Anno 1602 to Anno 1404** (Max Design and Related Design, from 1998) | A trade island map: a production chain for each good, with a few goods per tier. | Tiers of goods (basic, then food, then luxury) give a clear sense of progress. Anno 1404 is often named the series' best (per GameStar, via PC Games). | Dozens of goods in one screen. |

## 2. Recent builders (2024 to 2026)

| Game | Source | Design lessons | What it means for us |
|---|---|---|---|
| **Manor Lords** (2024) | [SI](https://videogames.si.com/reviews/manor-lords-early-access), [PC Gamer](https://www.pcgamer.com/games/city-builder/best-city-builder-2024-manor-lords), [GamesRadar](https://gamesradar.com/manor-lords-review) | Reviewers praised the "backyard economy": supply chains, labour and production together. Its settlement grows in rank and attracts more villagers. The combat was the weakest part; reviewers said it felt second-fiddle to the economy. | Strong case for dropping war as the focus. Villager arrival tied to a settlement rank is a simple, good goal. |
| **Anno 117: Pax Romana** (Nov 2025) | [PC Gamer](https://www.pcgamer.com/uk/games/city-builder/anno-117-pax-romana-review/), [AOL](https://www.aol.com/articles/anno-117-pax-romana-review-230324548.html), [Gamewatcher](https://www.gamewatcher.com/reviews/Anno-117-Pax-Romana-review/13470), [Galaxus](https://www.galaxus.ch/en/page/anno-117-review-reaching-a-flow-state-by-building-in-ancient-rome-40324) | Reviewers praised trade (luxury goods pull from two or three islands). Chains can be built "one at a time at a leisurely pace". Gamewatcher criticised chains hidden in separate menus, which means much clicking. Early cities have simpler chains; complexity arrives at the last population tiers. | Build chains one by one. Keep early chains short. Show the chain in one place. |
| **Farthest Frontier** (1.0, Oct 2025) | [PC Gamer](https://www.pcgamer.com/games/city-builder/farthest-frontier-review), [Entertainium](https://entertainium.co/2025/10/22/farthest-frontier-review/), [NoobFeed](https://noobfeed.com/reviews/farthest-frontier-review) | Deep farming and upgrade paths. Reviewers say it leans on Banished. Options let the player turn off raids and wildlife. Late-game performance and long walks are the complaints. | A "turn off the danger" option is a good model for a peaceful mode. Keep walking distances short on a small map. |
| **Banished** (2014) | referenced by the 2025 reviews above | The classic peaceful settlement: no enemies, the winter is the threat, population dies and is born. | The winter and the food stock as the only pressure is the calm feel we want. |
| **Timberborn** and **Against the Storm** | [Hon's review](https://adrianhon.substack.com/p/against-the-storm), [Nodal](https://nodal.gg/game/timberborn-1062090) | Villagers visibly carry goods between forests, farms, camps and workshops. Against the Storm is a roguelite: the choices are the game, and it keeps only a few villagers. Timberborn adds drought and flood as seasonal pressure. | Watching a worker carry a good is the best "why" view we could have. Seasons as the pressure. |
| **Foundation** (Polymorph, full release Jan 2025) | [Ginx](https://www.ginx.tv/en/foundation-review-polymorph-games), [NoobFeed](https://noobfeed.com/reviews/foundation-review) | Citizens walk the same paths every day, so roads form from use. Trade caravans come from factions off the map once conditions are met and a fee is paid. Reviewers called the economy simple and sometimes vague. | Trade as a visiting caravan on a timer is a cheap way to add trade before the big map. Paths formed by use are a nice plan-free layout idea. |
| **Captain of Industry** (early access, very positive on Steam) | [Steam](https://store.steampowered.com/app/1594320), [PC Gamer](https://pcgamer.com/factory-and-city-builder-captain-of-industry-also-gives-you-a-boat) | Factories feed a population that also needs food and goods; trucks do most transport. Players complained about the tutorial, pathfinding and weak automation. | Population needs and production share one economy. The tutorial is the warning: explain one chain at a time. |
| **Dorfromantik** and **Townscaper** (cozy) | [PC Gamer](https://pcgamer.com/cozy-city-builders-are-finally-letting-me-design-pretty-places-in-peace), [80.lv](https://80.lv/articles/how-dorfromantik-expands-its-cozy-world-through-minimalist-design) | No fail state. Dorfromantik's only pressure is a limited stack of tiles per round; its designer argues minimalist games can still have challenge. | The pace of a cozy builder is what Jimmy describes. The challenge can be a limited number of slots, not a loss. |

## 3. Practices and ideas that are worth more than the games

Ideas that show up across the list, with what they look like in our game.

1. **Show the flow, not just the stock.** Villagers carrying goods (Against the Storm, Timberborn) make a chain understandable without reading. For us: a cart or a worker on each link, and a small "why not?" sign over an idle building (no input, no worker, no room). Icons only, for the reading tiers we already have.
2. **One chain at a time.** Anno 117 and the Settlers both let a player finish one production chain before the next one unlocks. For us: each level adds one new good or one new building, never two.
3. **Quiet pressure.** Banished and Timberborn use weather and seasons. Caesar uses growing houses that want more. For us: seasons (planting, harvest, winter) set the pace, and houses that want more are the goal. No enemy has to arrive.
4. **Demand tied to people.** Manor Lords brings villagers when the town has a higher rank; Caesar houses grow only when fed. For us: a family arrives when the town has a tavern and a market, and they then want bread, ale and a shoe.
5. **Trade as visits, not a second map.** Foundation's caravans on a timer, and Anno's islands, are two ways to do trade without a full extra screen. For us: a trader arrives each season with a price list; the player sells surplus and buys what is missing.
6. **A turn-off for every danger.** Farthest Frontier lets the player switch off raids and wildlife. For a family game, that should be the default, not a setting: no danger in Campaign Four is ever a hard fail.
7. **No fail state, but a goal.** Dorfromantik, Townscaper and Banished all have a gentle goal (a shape, a size, a population) and never a hard loss. This matches the existing "fun curve" idea: the goal is a hill, not a cliff.
8. **Readable money.** Every good gets a price and a trend arrow; the market sells at the price, not a guess. Economic sims are hard to read at a small size, so prices should be short numbers.
9. **Let the player plan and then watch.** The Settlers' flags and Foundation's paths both let the player set something up and then watch it run. For us: a "plan" pause, then a "run" with a speed control. We already have speed and pause in the game.
10. **Explain the first chain well.** Captain of Industry was criticised for its tutorial. For us: the first level is one farm, one mill, one bakery and one hungry villager, and every step is a single card with a picture.

## 4. What we will not copy

- Anno's dozens of goods and island trade maps (too many numbers for Felix).
- Caesar's hidden labour walkers and invisible rules (hard to see when it goes wrong).
- Factorio-style logic gates and circuit networks (out of scope for the reading and age level).
- Any game's names, art, levels or exact tunings. Our own names, our own art, drawn in code.

## 5. Sources

Recent (checked by web search, November 2026):
- Manor Lords: [SI](https://videogames.si.com/reviews/manor-lords-early-access), [PC Gamer best city builder 2024](https://www.pcgamer.com/games/city-builder/best-city-builder-2024-manor-lords), [GamesRadar](https://gamesradar.com/manor-lords-review), [PC Gamer medievalist take](https://pcgamer.com/games/city-builder/a-medievalists-take-on-manor-lords-it-represents-medieval-peasants-and-their-lives-more-fully-than-most-games)
- Anno 117: [PC Gamer](https://pcgamer.com/games/city-builder/anno-117-pax-romana-review), [AOL](https://www.aol.com/articles/anno-117-pax-romana-review-230324548.html), [GamesRadar](https://www.gamesradar.com/games/strategy/anno-117-pax-romana-review), [Galaxus](https://www.galaxus.ch/en/page/anno-117-review-reaching-a-flow-state-by-building-in-ancient-rome-40324), [Gamewatcher](https://www.gamewatcher.com/Anno-117-Pax-Romana/review)
- Farthest Frontier: [PC Gamer](https://www.pcgamer.com/games/city-builder/farthest-frontier-review), [Entertainium](https://entertainium.co/2025/10/22/farthest-frontier-review/), [NoobFeed](https://noobfeed.com/reviews/farthest-frontier-review)
- Against the Storm and Timberborn: [Hon](https://adrianhon.substack.com/p/against-the-storm), [Nodal](https://nodal.gg/game/timberborn-1062090)
- Foundation: [Ginx](https://www.ginx.tv/en/foundation-review-polymorph-games), [NoobFeed](https://noobfeed.com/reviews/foundation-review)
- Captain of Industry: [Steam](https://store.steampowered.com/app/1594320), [PC Gamer](https://pcgamer.com/factory-and-city-builder-captain-of-industry-also-gives-you-a-boat)
- Dorfromantik and Townscaper: [PC Gamer](https://pcgamer.com/cozy-city-builders-are-finally-letting-me-design-pretty-places-in-peace), [80.lv](https://80.lv/articles/how-dorfromantik-expands-its-cozy-world-through-minimalist-design), [Kotaku](https://kotaku.com/best-cozy-games-disney-dreamlight-valley-chill-relaxing-1848255535/19)
- Series history: [Digital Production](https://digitalproduction.com/2023/02/15/das-gesetz-der-serie-retro-artikel/) and [PC Games Anno interviews](https://www.pcgames.de/Anno-1404-Spiel-17997/Specials/Die-grosse-Anno-Enzyklopaedie-Alles-ueber-die-deutsche-Erfolgsserie-690930/5/) (German).

Classic (general knowledge, not re-checked): Caesar III, Pharaoh, Stronghold, The Settlers, SimCity 2000, Anno 1602 and 1404, Banished. The search for Caesar and Pharaoh labour and tax rules returned only fan wikis that do not say which game they describe, so no specific rule from them is used here. Check the manuals before quoting a rule.

Open gaps: developer postmortems for Against the Storm and Timberborn, and the Settlers 2 economy. Worth a follow-up search when we start the prototype.
