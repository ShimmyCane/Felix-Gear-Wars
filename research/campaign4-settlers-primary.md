# Settlers II: primary-source notes (for Campaign Four)

Read on 30 Nov 2026 from three sources. Quotes are short phrases; each point says where it comes from. The fan site is not Blue Byte's own documentation, but the manual is the game's own text.

- **Stock guide:** [settlers2.net, stock management](https://settlers2.net/guides/stock/) (Feb 2023 page, fan-written)
- **Roads guide:** [settlers2.net, road and waterway tips](https://settlers2.net/guides/roads/) (Feb 2023 page, fan-written)
- **Manual:** The Settlers II Manual, [archive.org text](https://archive.org/stream/The_Settlers_II_Manual/The_Settlers_II_Manual_djvu.txt) (the game's printed manual)
- **Not read:** the [GameFAQs walkthrough](https://gamefaqs.gamespot.com/pc/198587-the-settlers-ii/faqs/23599) is behind a Cloudflare bot challenge from this session, so it was not fetched.

## 1. How goods move (carriers, flags, roads)

- **Flags are the nodes; carriers move between them.** Manual: "The flags designate the nodes of your pathway network. The distribution of goods is performed by the carriers who transport merchandise between these two flags. The shorter this path is the faster the carrier is back again to take on another bundle of goods." (Manual)
- **One carrier per road section.** Roads guide: since "carriers only move stuff between flag poles and there is only one carrier (and a donkey) for each of these sections", a long road with no flags is inefficient. Road length is not enforced. (Roads guide)
- **Add flags to relieve jams.** Manual: check "whether you can insert more flags into an existing stretch of road. This way the transportation capacity of this road can be increased many times over." (Manual)
- **Donkeys double busy roads.** Manual: donkeys go automatically "on your heavily burdened transportation paths to double the transportation capacity there." Roads guide: pack donkeys are needed to keep shortest-road networks working. (Manual; Roads guide)
- **Shortest roads.** Roads guide: "The shortest distance you can have between two flag poles is two nodes." This makes every carrier walk the same distance, but it costs discipline and donkeys. (Roads guide)
- **Three-node roads.** Roads guide: fewer donkeys and goods spend more time moving, but throughput drops; compensate with double roads. (Roads guide)
- **Double roads at busy points.** Roads guide: use them at headquarters and storehouses. A carrier who delivers to HQ walks all the way in, and HQ's flag can hit its item limit, so keep bypass routes so HQ does not jam. (Roads guide)
- **Road direction and space.** Roads guide: a grid of horizontal roads mixed with bottom-left to top-right roads makes the best use of building space. (Roads guide)
- **Waterways.** Roads guide: each waterway carries one boat carrier, a strong limit, so use double routes and several crossings. (Roads guide)

## 2. Priorities and the transport window (manual)

- **Transport priority per item.** Manual: "you can decide which of two items lying near a flag will be transported first." If logs are needed urgently, raise wood in the transport queue. The game ships with a sequence that "normally avoids bottlenecks", with a default button. (Manual)

## 3. Global stock and goods (stock guide)

- **Global stock as a check.** Stock guide: the stock window "lists all the resources that you possess, including ones that are not in any storehouse but on its way to be consumed." Use it to balance supply and use. (Stock guide)
- **Halt production when flags fill.** Stock guide: "if you see flag poles filling up with stuff you will certainly want to halt a few woodcutters!" A surplus of tools is wasteful, so halt that production and direct iron to weapons. (Stock guide)
- **Basics first.** Stock guide: "The most important aspect of early game resource management is to ensure you have wood and stones." Food surplus is fine; a shortage of food is worse. (Stock guide)
- **Late game is people.** Stock guide: late game, global stock is "more useful for checking on people", especially the military. (Stock guide)

## 4. Workers and jobs (stock guide, workers table)

- **Workers come from the carrier pool, and each job has a worker.** Carriers, builders, planers, woodcutters, foresters, stonemasons, fishers, hunters, carpenters, farmers, pig breeders, donkey breeders, millers, bakers, butchers, brewers, miners, iron founders, and more. Each worker has a tool made at the metalworks (axe for woodcutter, pick-axe for miner, and so on). (Stock guide)
- **Tools are inputs too.** A worker needs the matching tool before the building can run; the tool is a good with its own chain. (Stock guide, goods summary)
- **A carrier pool limits growth.** From the earlier round: if too many buildings and roads go up while carriers are at zero, new workers are slow to arrive. (Search snippets, allgameguides; not re-checked here)

## 5. What this means for Campaign Four

Keep:

- **Carriers on flag-to-flag segments.** It is the visible heart of the joy, and it reads well for young players.
- **Priorities, not trips.** The manual's transport window is a short list of priorities. This matches our rule that the player sets priorities and the people do the trips.
- **Shorter segments and donkeys as choices.** These are good visible upgrades, not required steps.
- **Global stock as the place to check.** A single overview answers "what is running short?", which suits a young player.

Automate:

- **Route building.** The "shortest roads" discipline and grid layouts are the micromanagement the user wants lighter. Make them an option (a helper that lays roads cleanly), not a requirement.
- **Jams.** Warn the player when a flag fills, rather than making them find it. Suggest the "halt this" action in plain words.
- **Tool chains.** Tools as an input is nice for a chain, but cut the number of tools in the first chapters.

Open for a playtest:

- **Labour pool and carrier pool.** Settlers ties worker growth to carriers; Caesar uses a city-wide labour pool. Decide which one feels right when watched.
