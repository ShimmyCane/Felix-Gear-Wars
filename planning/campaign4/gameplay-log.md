# Campaign 4 gameplay log

The AI assist playing each level alone (saved plans), 2026-12-03, commit d60f7da. Made by `python3 -I tools/c4_assist_check.py --all --log`.
A time is game minutes:seconds; par is in brackets. STALLED means the level did not finish in its time limit (three times par, 15 to 40 minutes).

| Chapter | Sub-level 1 | Sub-level 2 | Sub-level 3 | Chapter total | Stalls and issues |
|---|---|---|---|---|---|
| 1 | 0:10 (0:30) | 1:26 (2:10) | 2:00 (5:40) | 3:36 | none |
| 2 | 4:06 (7:50) | 9:06 (17:00) | 6:24 (12:50) | 19:35 | **2-1**: house site waited 2:40 for wood and stone; left unbuilt at the end: house<br>**2-2**: mason site waited 2:43 for wood; left unbuilt at the end: fishery, house<br>**2-3**: mason site waited 6:24 for wood; left unbuilt at the end: mason, mill |
| 3 | 3:32 (6:40) | 11:02 (22:10) | 7:59 (15:30) | 22:33 | **3-2**: left unbuilt at the end: house<br>**3-3**: left unbuilt at the end: hunting |
| 4 | 16:22 (7:00) | 13:28 (8:00) | 22:02 (9:00) | 51:52 | **4-1**: stalled at 12:21 (no goal done for 5 minutes); cottage site waited 3:58 for stone; left unbuilt at the end: farm, mill, bakery<br>**4-2**: cottage site waited 2:06 for stone<br>**4-3**: stalled at 16:36 (no goal done for 5 minutes); cottage site waited 3:10 for wood; left unbuilt at the end: house |
| 5 | 26:02 (15:00) | 2:34 (7:30) | 10:06 (18:20) | 38:42 | **5-1**: stalled at 7:03 (no goal done for 5 minutes); farm site waited 1:13 for builders; hunting site waited 4:46 for stone<br>**5-3**: stalled at 5:41 (no goal done for 5 minutes); mason site waited 4:23 for wood; left unbuilt at the end: mason, mill |
