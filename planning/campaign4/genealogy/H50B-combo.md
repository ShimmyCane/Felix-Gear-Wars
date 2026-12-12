# H50B-combo: forester x1.25 together with mason x1.5, to 50 people

Campaign 4 free play (chapter 7), the race to 50 people, then five minutes balanced. Sweep tag `H50B-combo` (4 Dec, `research/campaign4-pop-runs.json`), map `pop-maps/H50B-combo.html`, data `pop-maps/H50B-combo.json`, settings `pop-maps/H50B-combo.variants.json`.

- One combination, 24 games: seeds 0 to 3 and valleys (worlds) 0 to 5, `--pop 50`, `--max 4200`, `--jobs 2`. No errors.
- The two best single changes from `H50B-ratio.md` (the best setting in each building's table): forester x1.25 (24/24 balanced, 2954 s) and mason x1.5 (24/24, 3065 s).
- The sweep has no control variant of its own, so its own `vsControl` columns compare the combination with itself and are zero. The comparisons below use the control and the single changes from `H50B-ratio`, which ran the same 24 seed and valley pairs.

## Table

| Setting | Balanced (of 24) | Reached 50 | Mean to balanced | Mean to 50 | Worst to 50 | Balanced vs control | Mean to balanced vs control (s) | Mean to 50 vs control (s) | Mean score |
|---|---|---|---|---|---|---|---|---|---|
| **forester x1.25 + mason x1.5** | 24/24 | 24/24 | 50:38 (3038 s) | 32:39 | 51:58 | +1 | -59 | +15 | 67.3 |
| forester x1.25 (single) | 24/24 | 24/24 | 49:14 (2954 s) | 32:25 | 51:58 | +1 | -143 | +1 | 67.0 |
| mason x1.5 (single) | 24/24 | 24/24 | 51:05 (3065 s) | 32:26 | 52:58 | +1 | -32 | +2 | 66.5 |
| control | 23/24 | 24/24 | 51:37 (3097 s) | 32:24 | 58:57 | 0 | 0 | 0 | 66.8 |

## Against the better single change

- The combination is **not** better than forester x1.25 alone. Its mean time to balanced is 84 s longer (3038 s against 2954 s), and it is 14 s slower to 50 people. Both balanced counts are 24/24.
- Per game, against forester x1.25 in the same 24 pairs: the same balanced second in 15 games, the combination faster in 4, slower in 5. The mean difference of +84 s has a standard deviation of 434 s per game, so its standard error is about 89 s. The gap is within one standard error: noise.
- Against mason x1.5 it is 27 s faster on average (faster in 12 of 24 games, same in 1), also noise (standard deviation 581 s).
- Against the control it is 59 s faster (faster in 15 of 24, median -94 s), and the same is true: noise.
- The combination does not clear the bar of more than two minutes or a balanced game against the better single change. Adding mason x1.5 to forester x1.25 left the balanced second unchanged in 15 of 24 games, and it made the time to 50 about 14 s slower on average.

## Per valley

Mean time to balanced over the four seeds (s), per valley:

| Valley | Control | Forester x1.25 | Mason x1.5 | Combination |
|---|---|---|---|---|
| 0 | 3093 | 3455 | 3000 | 3300 |
| 1 | 3314 | 2574 | 3105 | 2574 |
| 2 | 3044 | 2998 | 3296 | 2718 |
| 3 | 3074 | 3061 | 2922 | 3099 |
| 4 | 3216 | 2892 | 3280 | 3519 |
| 5 | 2842 | 2743 | 2790 | 3020 |

The single changes swing by several hundred seconds per valley in both directions (forester x1.25 is slowest in valley 0, mason x1.5 is fastest in valley 3). Against forester x1.25 alone, the combination is 627 s slower in valley 4 and 277 s slower in valley 5, and 280 s and 155 s faster in valleys 2 and 0. Its mean deficit of 84 s is the net of those swings.

## Read

- No combination gain. Forester x1.25 remains the best single change in this sweep; adding mason x1.5 to it does not improve on it, so the two do not stack.
- Forester x1.25 is the only setting so far that is 24/24 balanced and faster than the control in the same games. It is a candidate, not a kept setting. No rule or default was changed.
