# Genealogy, generation 0 (people 50)

Sweep G50-gen0 (pop-maps/G50-gen0.html, .json, .variants.json). Fitness: balanced games out of 24 first, then the mean time to balanced (an unbalanced game counts as 70:00). Control: 24/24 balanced, mean time to balanced 49:36.

| rank | id | settings | balanced (of 24) | mean time to balanced | reached 50 | mean time to 50 | worst time to 50 | vs control | role |
|---|---|---|---|---|---|---|---|---|---|
| 1 | g0.1 | carry 0.2 slack 2 hoard 100 par 3 chain 1 | 24 | 48:05 | 24 | 33:24 | 39:59 | +0 balanced, -1:31 | one gene changed: carry 0.2 |
| 2 | g0.0 | carry 0.3 slack 2 hoard 100 par 3 chain 1 | 24 | 49:36 | 24 | 33:30 | 39:58 | +0 balanced, 0:00 | control (the file defaults) |
| 3 | g0.5 | carry 0.3 slack 2 hoard 60 par 3 chain 1 | 24 | 50:18 | 24 | 33:30 | 39:58 | +0 balanced, +0:42 | one gene changed: hoard 60 |
| 4 | g0.4 | carry 0.3 slack 3 hoard 100 par 3 chain 1 | 23 | 51:38 | 24 | 31:43 | 38:38 | -1 balanced, +2:02 | one gene changed: slack 3 |
| 5 | g0.7 | carry 0.3 slack 2 hoard 100 par 3 chain 1 scale f0.75 m1 s1 | 23 | 52:45 | 24 | 33:04 | 41:00 | -1 balanced, +3:09 | one gene changed: forester x0.75 |
| 6 | g0.3 | carry 0.3 slack 1 hoard 100 par 3 chain 1 | 23 | 54:32 | 24 | 35:27 | 44:25 | -1 balanced, +4:56 | one gene changed: slack 1 |
| 7 | g0.6 | carry 0.3 slack 2 hoard 160 par 3 chain 1 | 21 | 52:26 | 24 | 33:30 | 39:58 | -3 balanced, +2:50 | one gene changed: hoard 160 |
| 8 | g0.2 | carry 0.4 slack 2 hoard 100 par 3 chain 1 | 19 | 62:41 | 24 | 32:40 | 40:57 | -5 balanced, +13:05 | one gene changed: carry 0.4 |


## Correction (follow-up to 638f6d0)

The commit message of 638f6d0 says the single-gene founders "hoard 60 and slack 1 or 3 each cost 1 to 5 balanced games or a few minutes". The table above shows: hoard 60 cost no balanced games (24 of 24) and 0:42 of mean time; slack 1 and slack 3 each cost one balanced game (23 of 24), +4:56 and +2:02. Hoard 160 cost three balanced games and +2:50, which the message did not mention. The pushed commit message is not rewritten; this section is the corrected record.
