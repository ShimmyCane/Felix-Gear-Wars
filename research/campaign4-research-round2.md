# Campaign Four: second research round (Settlers, more games, gamebooks)

Status: research notes, not decisions. Follows `research/campaign4-games.md` (first round). Sources are web search snippets and reviews unless marked. Anything from memory is marked as such.

**Access note:** after the session's network allowlist was updated, the settlers2.net guides and the archive.org manual were read directly; the detail is in `research/campaign4-settlers-primary.md`. GameFAQs is behind a Cloudflare bot challenge and was not read. The Settlers points in section 1 below come from search snippets and are superseded by that file.

## 1. The Settlers (Blue Byte), from search snippets

Sources: [settlers2.net stock guide](https://settlers2.net/guides/stock/) and [roads guide](https://settlers2.net/guides/roads/) (snippets only), [allgameguides](https://allgameguides.com/games/the-settlers-ii-10th-anniversary/guides/tips/), [GameFAQs](https://gamefaqs.gamespot.com/pc/198587-the-settlers-ii/faqs/1683) (snippets only).

- **Transport is the core.** Carriers move goods one flag-to-flag segment at a time. Without roads, nothing moves.
- **More flags, shorter segments, more efficient carriers.** Long direct roads make each carrier walk far. Short segments work better.
- **Busy roads get help.** Pack donkeys (from a donkey breeder) double a busy segment's load; busy roads can upgrade to donkey trails.
- **Jams.** Near the headquarters, traffic is heaviest. When the HQ pushes out lots of goods, the flag can max out and jam.
- **Workers come from a carrier pool.** Each production chain has its own worker (woodcutter, stonemason, farmer, miller, baker, miner, iron founder, armorer). Builders build, planers level sites. If too many roads and buildings go up while carriers are at zero, new workers arrive slowly.
- **Why it is loved.** The pleasure is watching the carriers and the flows, as the user put it: the same world's pieces meeting each other.

**Design read for us:** the flag-and-carrier model is the joy to keep. The micromanagement (every road and flag) is the part to automate. Shorter segments and pack animals can become visible upgrades, chosen by the player, not required steps.

## 2. Caesar III and Pharaoh (Impressions), labour and housing

Sources: [Gamicus wiki](https://gamicus.fandom.com/wiki/City_Building_Series), [GOG forum on C3 mechanics](https://gog.com/forum/caesar_series/caesar_3_understanding_the_game_mechanics_experiments_and_general_infolinks), [Pharaoh guide on kosgames](https://kosgames.com/pharaoh-a-new-era-mechanics-troubleshooting-guide-and-faq-39718/). Community sources; not checked against the original manuals.

- **Walkers.** Workplaces send walkers to collect workers from housing. Walkers also deliver services to houses they pass within about two grid squares.
- **City labour pool.** Once an industry building has road access to housing, it can draw on the whole city's labour pool (Pharaoh's rule per the guide).
- **Housing evolves.** Houses are placed generically and grow into bigger homes when they get the goods they need. Growth pays tax but takes workers out of the labour pool, so players hold some houses back. That trade-off is the design point.
- **Flexible housing.** Pharaoh's water system lets housing take flexible shapes instead of fixed blocks around a fountain.
- **Fan mods removed the walker step.** Project Augustus (a Caesar III mod) added a global labour pool: buildings with road access are staffed if there are enough unemployed citizens. This is a player-requested simplification, which matches our watching-first pillar.

**Design read for us:** a city labour pool with no walkers gives the same feel without the micromanagement. Housing growth vs. labour is a good **law or choice** (section 3 of the plan): a tax benefit now, fewer workers later.

## 3. Timberborn (Mechanistry), water and automation

Sources: [PC Gamer on 1.0 automation](https://www.pcgamer.com/games/city-builder/beaver-themed-city-builder-timberborn-has-gnawed-its-way-out-of-early-access-and-surprise-it-has-factorio-style-automation-now), [PC Gamer, post-apocalyptic beavers with robots](https://www.pcgamer.com/au/the-post-apocalyptic-beavers-have-robots-now/), [GamePressure interview](https://www.gamepressure.com/newsroom/kindergarten-still-lives-in-my-memory-timberborn-devs-on-cut-feat/zf8ab4).

- **Water physics came late.** The first build did not simulate water. Physics-based water opened up many more options; dams and water physics arrived relatively late.
- **Automation as a response to players.** Repeated player requests for automation led to sluices and, at 1.0, a large automation layer. The team's first idea was wooden cogs and axles turning water wheels.
- **Reception.** Reviewers call the water flow easy to read and satisfying to control.

**Design read for us:** the water-style rule (one simple physical system that everyone can see) is the kind of "watch the world work" we want. Automation came from player requests: a useful signal to plan for in the first playtest.

## 4. Against the Storm (Eremite), scope

Sources: [Game Developer on scope](https://gamedeveloper.com/production/here-s-how-the-small-team-behind-against-the-storm-kept-project-scope-in-check), [GDC 2024 session page](https://schedule.gdconf.com/session/against-the-storm-postmortem/902655), [Game Developer on roguelite and city builder](https://www.gamedeveloper.com/road-to-igf-2023/how-against-the-storm-managed-to-mix-city-building-and-roguelite-play).

- **Market spreadsheet.** The team analysed other city builders in a spreadsheet to estimate timelines and budget. The method is specific to them and not a general rule (Game Developer's caveat).
- **Villagers are few.** Against the Storm keeps only a handful of villagers and a clear supply loop of forest → farm → camp → workshop.
- **Small team, steady updates.** Five people, updates every two weeks through early access.

**Design read for us:** a short market study before we commit to the economy size. Keep the number of villagers small in early levels so each one is watched.

## 5. Anno 117 and Anno 1800 (Ubisoft Mainz / Related Designs)

Sources: [Anno Union devblogs](https://www.anno-union.com/category/devblog-en), [Butwhytho interview on Anno 1800](https://butwhytho.net/2020/11/interview-anno-1800-land-of-lions-with-erwin-van-hoof-and-oliver-walz).

- **Two kinds of designer.** Systems designers handle economy and balance (much spreadsheet work); feature designers build specific features.
- **Needs are split.** Consumption needs (goods) and service needs (school, church). Players can pause needs; Anno 117 adds optional needs to suit newcomers and veterans.
- **Workforce by tier.** Each residence tier supplies its own workforce type. Shortages can be covered by longer working hours.
- **Plants by island.** Some goods only grow on certain islands, so trade and travel are part of the economy.

**Design read for us:** the split between "what people eat" and "what people need from services" is clear to a young reader. Optional needs let a child play the simple version and an older player the full one.

## 6. Manor Lords (Slavic Magic), economy and villagers

Sources: [PC Gamer on the trading rework](https://www.pcgamer.com/games/city-builder/manor-lords-dev-is-experimenting-with-a-new-trading-system-that-allows-for-deliberate-economic-strategies-including-establishing-monopolies-on-resources), [GamesRadar on farming and regions](https://gamesradar.com/games/city-builder/manor-lords-dev-suspects-players-think-farming-sucks-because-of-other-city-builders-and-isnt-sure-players-actually-understand-each-region-has-its-strengths), [PC Gamer, medievalist review](https://pcgamer.com/games/city-builder/a-medievalists-take-on-manor-lords-it-represents-medieval-peasants-and-their-lives-more-fully-than-most-games).

- **Monopolies are a risk.** The team is reworking trade so rival lords can compete; a community survey wanted the mechanic kept but moderated.
- **Getting families to move in is the hard part early.** A medievalist reviewer named staffing workplaces as the early struggle.
- **A productivity trade-off.** Large vegetable gardens look overpowered, but villagers work their assigned jobs less when plots are big. A good example of a trade-off that a young player can see.
- **Regions differ.** Each region's strengths are randomised at session start.

**Design read for us:** a monopoly check in trade (a fair-price rule), and a visible trade-off for big farms. Regional variety at session start fits the replay idea.

## 7. Choose-your-own-adventure and gamebooks

Sources: [Zagal and Lewis, gamebooks for teaching (PDF)](https://www.eng.utah.edu/~zagal/Papers/Zagal_Lewis-Gamebooks_for_teaching.pdf), [Analog Game Studies article (PDF)](https://journalpub.escholarship.org/analoggamestudies/article/65738/galley/50384/download/), [Gamebook overview (Wikipedia)](https://en.wikipedia.org/wiki/Gamebook), [Fighting Fantasy and Lone Wolf overview](https://wikiwand.com/en/articles/Adventure_gamebook), [Choose-Your-Own-Adventure, IF wiki](https://www.ifwiki.org/CYOA), [Stories with a page or number per node (Strange Horizons)](https://strangehorizons.com/wordpress/non-fiction/columns/open-book-insert-self/).

- **Bantam CYOA (about 1981 to 1995)** ran for ages 9 to 12, a page at a time. Each volume was playable on its own.
- **Stateless branching trees** are the simple model (CYOA). Each node offers choices that lead to other nodes.
- **Fighting Fantasy and Lone Wolf** added a game system (combat, skill tests, inventory) to the branching text, aimed at older tweens and teens. Livingstone noted the challenge of keeping the system simple.
- **Conditional links** ("if you have X, turn to Y") were the weak point in later Lone Wolf books. A fan critique (informal): many conditional links made the books hard to follow.
- **Teaching use.** Zagal and Lewis have students write a gamebook with a minimum number of nodes, to learn non-linear design.
- **Replayability.** A developer's blog (opinion, not a study) argues that varied story beats give players a reason to return to the same story along other routes.

**Design read for us:**

1. **Quick on-ramps.** A short first path (a few nodes) that a child can finish in one sitting, then a choice that opens more.
2. **Replay through starts and roles.** Different trades, starting health and knowledge give different first scenes, so the same book reads differently.
3. **Few conditions.** Use a small set of visible state (health, household, trust, stores) and keep conditional links rare. This is the Lone Wolf lesson.
4. **Standalone drop-in stories** for ages 6 to 8. Each is a short self-contained story in the same world (no need to have read the big book), with its own start and end. This matches the future idea the user described.
5. **Knots bring readers back.** The shared events (the portal, the Horde's people, the Heart's voice) are the replay hooks: the same event hits everyone, and each reader's answer is different.

## 8. What changes in the plan

- **Game (campaign4-plan.md):** keep automatic hauling and the watching pillar. Add: a city-wide labour pool (no walker step, like the Augustus mod), visible road-upgrade choices (short segments, pack animals) as player options, a monopoly check in trade, and a short market study before committing to economy size.
- **Book (campaign4-book.md):** add quick on-ramps, replay through starts and roles, a few-conditions rule, and the 6-to-8 drop-in stories as a later track (not part of the first book).

## 9. Still open

- Settlers II primary guides and manual: re-run the reads once settlers2.net, archive.org and gamefaqs.gamespot.com are allowed on the session's network.
- Children's gamebook reading levels and node counts: not found in this round; needs a targeted search or a look at published children's gamebooks.
- Against the Storm's GDC talk slides: not reachable via search snippets.
