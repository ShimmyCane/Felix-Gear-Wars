# Campaign 4 gameplay log

The AI assist playing each level alone (saved plans), 2026-12-03, commit 32eba13. Made by `python3 -I tools/c4_assist_check.py --all --log`.
A time is game minutes:seconds; par is in brackets. STALLED means the level did not finish in its time limit (three times par, 15 to 40 minutes).

| Chapter | Sub-level 1 | Sub-level 2 | Sub-level 3 | Chapter total | Stalls and issues |
|---|---|---|---|---|---|
| 1 | 0:10 (0:30) | 1:26 (2:10) | 3:02 (5:40) | 4:38 | **1-3**: left unbuilt at the end: house |
| 2 | 5:58 (7:50) | 10:12 (17:00) | 5:41 (12:50) | 21:51 | **2-1**: shack site waited 3:21 for stone<br>**2-2**: hunting site waited 3:27 for stone; left unbuilt at the end: fishery<br>**2-3**: mason site waited 5:41 for wood; left unbuilt at the end: mason, hunting, mill |
| 3 | 3:07 (6:40) | 9:49 (22:10) | 7:47 (15:30) | 20:42 | **3-2**: left unbuilt at the end: forester<br>**3-3**: left unbuilt at the end: bakery |
| 4 | STALLED (7:00) | STALLED (8:00) | STALLED (9:00) | 0:00 + 3 stalled | **4-1**: stalled at 6:01 (no goal done for 5 minutes); goals not done: A sheepfold for wool; A cotton weaver for cloth; Weave 2 cloth; Build a cottage<br>**4-2**: stalled at 6:07 (no goal done for 5 minutes); goals not done: A sheepfold; A cotton weaver; Weave 2 cloth; Build 3 cottages<br>**4-3**: stalled at 6:01 (no goal done for 5 minutes); goals not done: A sheepfold; A cotton weaver; Weave 2 cloth; Build 5 cottages |
| 5 | STALLED (15:00) | 3:46 (7:30) | STALLED (18:20) | 3:46 + 2 stalled | **5-1**: stalled at 5:01 (no goal done for 5 minutes); goals not done: Build a school; Build 2 cottages<br>**5-3**: stalled at 5:01 (no goal done for 5 minutes); goals not done: Build 2 manors; 12 residents |
