# Free play race: analysis

The AI assist plays the free play valley (chapter 7). The race: reach 100 people as fast as possible, then keep wood 30, stone 30, planks 10 and one food per person for five minutes in a row. A balance score (0 to 100, the mean health of wood, stone, planks, food and homes) is sampled every 30 game seconds. Data: `research/campaign4-pop-runs.json` (every sweep, one row per run). The map of the latest big sweep: `pop-race.html` (open it in a browser; click a row to map that run, drag the 3D graph). Make more with `node tools/c4_pop_sweep.js` and read them with `python3 -I tools/c4_pop_report.py <tag>`.

## What we learned

1. **The valley is a hidden variable.** Free play picks one of six valleys with `Math.random`. The first three sweeps played each variant on a different valley, so their numbers cannot be compared (kept in the history, marked). Everything below pins the valley (`C4_WORLD`) and uses all six or a fixed three.
2. **The old assist hoarded.** It built one thing at a time and, whenever three adults were idle, added another forester, mason, hunter or fisherman: about 45 raw huts by 100 people, with 1000+ wood, 700+ stone and 2000 food in stock. New people arrive only through homes with room, so homes were the limit, not resources. On the health map wood, stone and food are blue (hoarded) all game.
3. **Fixes that worked:** build up to three things at once while the stock is rich (`parallel` 3), and send idle hands to the next production chain (farm, mill, bakery, sawmill, store, school...) once the raw stock is hoarded (`idleChain`, hoard 150). Four at once is too many for the builders.
4. **A hoard threshold between 100 and 600 is touchy:** on one valley 150, 300 and 600 gave 38, 52 and 48 minutes. Only the six-valley mean says anything.
5. **A market** is a tier 3 building. A check that went through the tier rules never allowed it, so no early run built one. With the fix a market at 100 people grew the village to 164 (the other runs: about 125) but broke the balance for a while.
6. **Building homes ahead of need** (`homeSlack` 4) with three at once collapsed the balance score to 53: the homes ate the wood.

## Sweep B: six settings, six valleys (3300 s limit)

| setting | valleys | reached 100 | mean to 100 | worst to 100 | mean to balanced | balanced | mean score |
|---|---|---|---|---|---|---|---|
| 3 + chain 150 | 6 | 6/6 | 39:38 | 42:01 | 44:39 | 6/6 | 86 |
| 2 + chain 150 | 6 | 6/6 | 39:40 | 51:00 | 44:31 | 5/6 | 85 |
| 2 at once | 6 | 6/6 | 43:51 | 52:01 | 48:31 | 5/6 | 76 |
| 3 at once | 6 | 6/6 | 44:50 | 53:00 | 49:20 | 5/6 | 76 |
| baseline | 6 | 6/6 | 46:55 | 52:01 | 51:35 | 4/6 | 70 |
| 3 + chain 300 | 6 | 6/6 | 49:25 | 54:28 | 52:50 | 2/6 | 84 |

"3 + chain 150" (three at once, idle chain, hoard 150) is the new free play default: a mean 39:38 to 100 against 46:55 for the old rule, worst valley 42:01 against 52:01, balanced in all six valleys, score 86 against 70. Campaign levels are unchanged (the several-at-once rule is free play only: with it on, 5-3 got slower, 861 s against 438 s).

## Next dimensions (sweep C, three valleys)

Each against the new default, valleys 0, 2 and 4:

| Dimension | Settings | Why |
|---|---|---|
| Market timing | `marketAt` 60, 100, 140 | the caravan sells surplus and brings what is short: when does it help and when does it break the balance? |
| Homes ahead | `homeSlack` 2, 4 | growth needs homes with room; too many starved the wood |
| Carriers | labour 0.3 with carry share 0.2; both 0.1 | the carrier cap was the campaign's biggest lever |
| Layout | `district` 9; `hutReach` 8 and 24 | longer or shorter walks |
| Idle hoard | 100, 200 | the touchy threshold, at the new default |

Later: seeds (`seed`, another random stream on the same valley), a second market, tier 2 buildings from 50 people (the tavern and its chain), and the value-estimate idea: train a small model on traces to predict time to 100 from a snapshot (stock, homes, people) and let the assist pick actions by it.

## Sweeps C and D (4 Dec): the free play defaults updated

Sweep C (3 valleys) found homes queued 2 ahead, a hoard limit of 100 and carriers at 30% each beat the default; market timing (60/100/140) and hut reach changed nothing; hoard 200 and district 9 were worse; carriers 10% lost balance on one valley.
Sweep D (6 valleys, tag `D-combos-6-valleys`) combined them:

| Setting | Mean to 100 | Worst | Balanced | Score |
|---|---|---|---|---|
| homes 2 + hoard 100 + carriers 0.3 | 18:11 | 20:29 | 6/6 | 95 |
| hoard 100 | 28:27 | 37:00 | 6/6 | 92 |
| homes 2 | 30:19 | 34:30 | 6/6 | 88 |
| homes 2 + hoard 100 | 33:02 | 41:00 | 6/6 | 88 |
| old default | 39:38 | 42:01 | 6/6 | 86 |

The three together beat any pair (the carriers matter most once homes come early). Now the default for free play only (`freeCarryShare`, `freeHomeSlack`, `idleHoard`); with carriers 0.3 and homes 2 on the chapter levels, 2-2 and 2-3 slowed (1240 s, 738 s), so the levels keep 0.15 and 1. All 15 levels finish as before.
