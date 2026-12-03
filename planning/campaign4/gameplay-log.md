# Campaign 4 gameplay log

The AI assist playing each level alone (saved plans), 2026-12-03, commit d79d1e7. Made by `python3 -I tools/c4_assist_check.py --all --log`.
A time is game minutes:seconds; par is in brackets. STALLED means the level did not finish in its time limit (three times par, 15 to 40 minutes).

| Chapter | Sub-level 1 | Sub-level 2 | Sub-level 3 | Chapter total | Stalls and issues |
|---|---|---|---|---|---|
| 1 | 0:10 (0:30) | 1:26 (2:10) | 2:00 (5:40) | 3:36 | none |
| 2 | 4:06 (7:50) | 9:06 (17:00) | 6:24 (12:50) | 19:36 | **2-1**: house site waited 2:40 for wood and stone; left unbuilt at the end: house<br>**2-2**: mason site waited 2:43 for wood; left unbuilt at the end: forester<br>**2-3**: mason site waited 6:24 for wood; left unbuilt at the end: mason, mill |
| 3 | 3:25 (6:40) | 9:27 (22:10) | 8:14 (15:30) | 21:06 | **3-2**: left unbuilt at the end: forester<br>**3-3**: left unbuilt at the end: house |
| 4 | 19:25 (7:00) | 14:20 (8:00) | 13:13 (9:00) | 46:58 | **4-1**: stalled at 12:07 (no goal done for 5 minutes); bakery site waited 4:49 for stone; left unbuilt at the end: house, fishery<br>**4-3**: cottage site waited 1:36 for builders |
| 5 | 15:30 (15:00) | 2:21 (7:30) | 7:35 (18:20) | 25:26 | **5-1**: stalled at 7:10 (no goal done for 5 minutes); forester site waited 1:03 for builders; cottage site waited 5:10 for stone; left unbuilt at the end: house<br>**5-3**: stalled at 5:41 (no goal done for 5 minutes); left unbuilt at the end: mason |
