# Campaign 4 gameplay log

The AI assist playing each level alone (saved plans), 2026-12-04, commit f5be7f9. Made by `python3 -I tools/c4_assist_check.py --all --log`.
A time is game minutes:seconds; par is in brackets. STALLED means the level did not finish in its time limit (three times par, 15 to 40 minutes).

| Chapter | Sub-level 1 | Sub-level 2 | Sub-level 3 | Chapter total | Stalls and issues |
|---|---|---|---|---|---|
| 1 | 0:10 (0:30) | 1:24 (2:10) | 2:13 (5:40) | 3:48 | **1-3**: left unbuilt at the end: house |
| 2 | 2:55 (7:50) | 7:21 (17:00) | 7:43 (12:50) | 17:59 | **2-1**: left unbuilt at the end: house<br>**2-2**: mill site waited 3:03 for stone; left unbuilt at the end: bakery, house<br>**2-3**: hunting site waited 2:41 for stone; left unbuilt at the end: mill, fishery, house |
| 3 | 4:14 (6:40) | 7:40 (22:10) | 8:26 (15:30) | 20:20 | **3-2**: left unbuilt at the end: forester<br>**3-3**: left unbuilt at the end: hunting |
| 4 | 12:12 (7:00) | 12:52 (8:00) | 13:45 (9:00) | 38:48 | **4-2**: stalled at 6:04 (no goal done for 5 minutes) |
| 5 | 22:28 (15:00) | 2:19 (7:30) | 8:42 (18:20) | 33:28 | **5-1**: stalled at 7:10 (no goal done for 5 minutes); hunting site waited 1:09 for builders; hunting site waited 3:49 for stone<br>**5-3**: stalled at 5:37 (no goal done for 5 minutes); manor site waited 3:43 for stone; left unbuilt at the end: mason |
