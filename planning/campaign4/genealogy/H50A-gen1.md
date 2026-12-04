# Genealogy, generation 1 (people 50)

Sweep H50A-gen1 (pop-maps/H50A-gen1.html, .json, .variants.json). Fitness: balanced games out of 24 first, then the mean time to balanced (an unbalanced game counts as 70:00). Control: 23/24 balanced, mean time to balanced 51:37.

| rank | id | settings | balanced (of 24) | mean time to balanced | reached 50 | mean time to 50 | worst time to 50 | vs control | role |
|---|---|---|---|---|---|---|---|---|---|
| 1 | g1.4 | carry 0.21 slack 2 hoard 100 par 2 chain 1 | 24 | 45:01 | 24 | 31:35 | 52:58 | +1 balanced, -6:36 | mutant of g0.7 |
| 2 | g1.6 | carry 0.2 slack 2 hoard 80 par 3 chain 1 | 24 | 45:49 | 24 | 31:56 | 54:57 | +1 balanced, -5:48 | mutant of g0.1 |
| 3 | g1.1 | carry 0.2 slack 2 hoard 100 par 3 chain 1 | 24 | 47:06 | 24 | 31:58 | 54:57 | +1 balanced, -4:31 | parent g0.1 |
| 4 | g1.3 | carry 0.2 slack 2 hoard 100 par 3 chain 2 | 24 | 47:06 | 24 | 31:58 | 54:57 | +1 balanced, -4:31 | cross of g0.1 and g0.7, one gene moved |
| 5 | g1.2 | carry 0.3 slack 2 hoard 100 par 2 chain 1 | 24 | 48:54 | 24 | 32:24 | 58:57 | +1 balanced, -2:43 | parent g0.7 |
| 6 | g1.7 | carry 0.32 slack 2 hoard 100 par 2 chain 1 | 23 | 51:15 | 24 | 32:36 | 50:58 | +0 balanced, -0:22 | mutant of g0.7 |
| 7 | g1.0 | carry 0.3 slack 2 hoard 100 par 3 chain 1 | 23 | 51:37 | 24 | 32:24 | 58:57 | +0 balanced, 0:00 | control (the file defaults) |
| 8 | g1.5 | carry 0.3 slack 2 hoard 100 par 3 chain 2 | 23 | 51:37 | 24 | 32:24 | 58:57 | +0 balanced, 0:00 | cross of g0.1 and g0.7, one gene moved |

Repeat checks (the same genome run again; the games are deterministic):

- g1.0 repeats a gen 0 genome: same result
- g1.1 repeats a gen 0 genome: same result
- g1.2 repeats a gen 0 genome: same result
