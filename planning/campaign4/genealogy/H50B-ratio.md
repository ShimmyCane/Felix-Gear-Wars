# H50B-ratio: building ratio scales, one at a time, to 50 people

Campaign 4 free play (chapter 7), the race to 50 people, then five minutes balanced. Sweep tag `H50B-ratio` (4 Dec, `research/campaign4-pop-runs.json`), map `pop-maps/H50B-ratio.html`, data `pop-maps/H50B-ratio.json`.

- Ten settings, 24 games each: seeds 0 to 3 and valleys (worlds) 0 to 5. 240 games, no errors.
- Control: the free play defaults with no ratio scale.
- Each other setting scales one building's ratio table (`D.ASSIST.ratio`): the people threshold of every step is multiplied by the scale. Above 1 means that building's huts come later; below 1 means they come sooner.
- Limit 4200 game seconds. Unbalanced (or not reached) runs count as 4200 in every mean and worst case.
- "Balanced" means the five-minute hold after 50 people was completed (`balancedAt`). "To 50" is the first time the population reached 50 (`t100` in the rows; the sweep was run with `--pop 50`, so the report tool's "100" headings mean 50 for this sweep).
- Differences are against the control in the same 24 games (same seeds and valleys).

## Table

Sorted by mean time to balanced.

| Setting | Balanced (of 24) | Reached 50 | Mean to balanced | Mean to 50 | Worst to 50 | Balanced vs control | Mean to balanced vs control (s) | Mean to 50 vs control (s) | Mean score |
|---|---|---|---|---|---|---|---|---|---|
| forester x1.25 | 24/24 | 24/24 | 49:14 (2954 s) | 32:25 | 51:58 | +1 | -143 | +1 | 67.0 |
| mason x0.5 | 23/24 | 24/24 | 50:09 (3009 s) | 31:33 | 53:37 | 0 | -88 | -51 | 66.2 |
| forester x0.75 | 24/24 | 24/24 | 50:16 (3017 s) | 33:12 | 55:58 | +1 | -81 | +48 | 64.8 |
| mason x0.75 | 23/24 | 24/24 | 50:31 (3032 s) | 32:21 | 58:57 | 0 | -66 | -3 | 66.5 |
| mason x1.5 | 24/24 | 24/24 | 51:05 (3065 s) | 32:26 | 52:58 | +1 | -32 | +2 | 66.5 |
| forester x1.5 | 23/24 | 24/24 | 51:06 (3066 s) | 32:08 | 52:58 | 0 | -31 | -16 | 67.1 |
| sawmill x1.5 | 23/24 | 24/24 | 51:11 (3072 s) | 32:24 | 58:57 | 0 | -26 | 0 | 66.9 |
| **control** | 23/24 | 24/24 | 51:37 (3097 s) | 32:24 | 58:57 | 0 | 0 | 0 | 66.8 |
| sawmill x0.5 | 23/24 | 24/24 | 52:55 (3175 s) | 32:43 | 58:57 | 0 | +78 | +19 | 65.5 |
| forester x0.5 | 20/24 | 22/24 | 59:15 (3555 s) | 41:33 | 70:00 (2 not reached) | -3 | +458 | +549 | 60.4 |

## What it says

- **Best setting: forester x1.25.** 24 of 24 balanced, mean 2954 s to balanced (143 s faster than the control), and the same time to 50 as the control (+1 s). Its worst case to 50 is 51:58 against the control's 58:57.
- **Mason x0.5 is fastest to 50** (31:33 mean), but only 23 of 24 balanced, so it is not the pick on the balance test.
- **The other single changes are within noise of the control.** Apart from forester x0.5, every setting is within one balanced game of the control, and the mean time to balanced spans only 2954 to 3175 s (about 4 minutes) across the nine. One game moves a mean by a minute or more, so the gains of 30 to 90 s (mason x1.5, forester x0.75, mason x0.5) are not separable from noise on 24 games.
- **Forester x0.5 is a clear loss.** Two games never reached 50 (valley 3, seeds 1 and 2): the population stayed at 8 people with one house for all 4200 s. The other 22 are slower too (mean to 50 41:33). More huts early did not help here.
- **Balanced counts** differ by at most one game, except forester x0.5.

## Notes

- The original variants file for this sweep was not kept. `pop-maps/H50B-ratio.variants.json` was rebuilt from the sweep's rows in `research/campaign4-pop-runs.json` (name, note, scale, seed, world; `tune` is empty in every row, so none is lost).
- The chart page is `pop-maps/H50B-ratio.html`, with the full data in `pop-maps/H50B-ratio.json`.
- The combination of forester x1.25 and mason x1.5 is in `planning/campaign4/genealogy/H50B-combo.md`.
