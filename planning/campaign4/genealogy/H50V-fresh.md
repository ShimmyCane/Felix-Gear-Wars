# Validation H50V-fresh: the generation 2 winners on fresh seeds (people 50)

The search (generations 1 and 2) ranked its candidates on seeds 0 to 3. This round plays the control and the three best generation 2 settings on seeds 4 to 7, which the search never used: 4 seeds x 6 valleys = 24 games each, `--pop 50 --max 4200`. Sweep tag `H50V-fresh` (pop-maps/H50V-fresh.html, .json, .variants.json). No errors.

| setting | balanced (of 24) | mean to balanced | sd (s) | reached 50 | mean to 50 | worst to 50 | paired vs control (same seed and valley) |
|---|---|---|---|---|---|---|---|
| control (carry 0.3, slack 2, hoard 100, par 3, chain 1) | 23/24 | 52:58 | 589 | 24/24 | 33:26 | 46:56 | - |
| g2.3 (carry 0.21, slack 2, hoard 100, par 1, chain 1) | 24/24 | 44:16 | 467 | 24/24 | 32:50 | 49:10 | -8:43 (se 85 s) |
| g2.6 (carry 0.21, slack 3, hoard 100, par 2, chain 1) | 24/24 | 47:07 | 396 | 24/24 | 31:00 | 45:57 | -5:52 (se 88 s) |
| g2.1 (carry 0.21, slack 2, hoard 100, par 2, chain 1) | 24/24 | 47:27 | 463 | 24/24 | 32:49 | 49:10 | -5:31 (se 102 s) |

What it shows:

- All three winners balance 24 of 24 games on fresh seeds; the control balances 23 of 24.
- The paired gains (same seed and valley) are 5 to 9 minutes to balanced, about three to six standard errors. That is not noise. The control's unbalanced game is counted at 70:00, so part of each gap is that one game (about 50 s of the mean).
- The search's own numbers were optimistic. g2.6 went from 43:57 on the search seeds to 47:07 here, and the control from 51:37 to 52:58. Expect the real gain to be somewhat below the search's.
- g2.3 balances fastest; g2.6 reaches 50 people fastest (31:00) and has the best worst-case to 50 (45:57). Both are 24 of 24.

Not decided here: which setting goes into the free-play assist (`js/c4-data.js`, `ASSIST.tune`). That changes the shipped game, so it waits for the owner. The chapter objectives are a separate step (see the train-ai-harness skill).

Claude-Session: https://claude.ai/code/session_013zgJjjh2qVC8zAzkJjLUYz
