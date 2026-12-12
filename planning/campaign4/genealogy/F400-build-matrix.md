# Free play to 400 people: build matrix and build order (F400)

Settings: 12 games each (seeds 0 and 1, six valleys), 40000 s limit (666 min), people rules as of commit 4ee5eba (adulthood at nine).
Source: planning/campaign4/pop-maps/F400-*.json (the 30 s traces). The pages in pop-maps show the same runs.

## F400-control: control (the current assist weights)

Games reaching each population: 25: 12/12, 50: 12/12, 75: 12/12, 100: 10/12, 150: 4/12, 200: 0/12, 300: 0/12, 400: 0/12.
Final people per game (mean 113): 103, 155, 89, 147, 74, 96, 80, 112, 145, 106, 165, 85.

Building count at each population (mean over the games that reached it):

| building | at 25 | at 50 | at 75 | at 100 | at 150 | at 200 | at 300 | at 400 | at end (all games) |
|---|---|---|---|---|---|---|---|---|---|
| apothecary | 0.0 | 0.0 | 0.0 | 0.0 | 0.5 | - | - | - | 0.2 |
| bakery | 0.1 | 2.0 | 2.1 | 2.1 | 4.3 | - | - | - | 3.8 |
| bar | 0.0 | 0.0 | 1.8 | 1.9 | 2.0 | - | - | - | 2.0 |
| barn | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | - | - | - | 1.0 |
| brewery | 0.0 | 0.1 | 1.0 | 1.0 | 1.0 | - | - | - | 1.0 |
| butcher | 0.0 | 0.0 | 0.0 | 0.0 | 0.5 | - | - | - | 0.2 |
| chandlery | 0.0 | 0.0 | 0.0 | 0.0 | 0.5 | - | - | - | 0.2 |
| cheesemaker | 0.0 | 0.1 | 1.0 | 1.0 | 1.0 | - | - | - | 1.0 |
| cottage | 0.0 | 0.0 | 1.3 | 1.6 | 2.3 | - | - | - | 1.8 |
| farm | 1.3 | 3.5 | 3.6 | 3.7 | 7.5 | - | - | - | 6.8 |
| fishery | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | - | - | - | 1.0 |
| forester | 3.1 | 4.1 | 5.3 | 6.3 | 9.8 | - | - | - | 7.6 |
| herbs | 0.0 | 0.0 | 0.0 | 0.0 | 0.5 | - | - | - | 0.2 |
| house | 8.6 | 13.5 | 19.6 | 26.7 | 46.5 | - | - | - | 42.5 |
| hunting | 0.1 | 2.0 | 2.0 | 2.0 | 2.0 | - | - | - | 2.0 |
| keep | 0.0 | 0.0 | 0.0 | 0.0 | 0.5 | - | - | - | 0.2 |
| mason | 1.0 | 2.9 | 4.8 | 7.4 | 14.5 | - | - | - | 11.0 |
| mill | 0.4 | 2.0 | 2.1 | 2.1 | 4.3 | - | - | - | 3.8 |
| pasture | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | - | - | - | 1.0 |
| sawmill | 1.0 | 1.0 | 1.3 | 1.6 | 2.3 | - | - | - | 1.7 |
| school | 0.0 | 0.0 | 0.5 | 1.0 | 1.0 | - | - | - | 1.0 |
| shack | 0.0 | 0.0 | 0.3 | 0.4 | 2.0 | - | - | - | 1.3 |
| sheepfold | 0.0 | 0.0 | 1.0 | 1.0 | 1.0 | - | - | - | 1.0 |
| store | 0.0 | 0.3 | 0.8 | 1.6 | 2.0 | - | - | - | 1.9 |
| sty | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | - | - | - | 1.0 |
| tailor | 0.0 | 0.0 | 0.9 | 1.0 | 1.0 | - | - | - | 1.0 |
| townhall | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | - | - | - | 1.0 |
| weaver | 0.0 | 0.0 | 0.9 | 1.0 | 1.0 | - | - | - | 1.0 |

Build order (median time each type first appears; in how many games it appears):

1. townhall at 0:00 (in 12/12 games)
2. forester at 0:21 (in 12/12 games)
3. sawmill at 0:30 (in 12/12 games)
4. mason at 2:35 (in 12/12 games)
5. barn at 3:57 (in 12/12 games)
6. farm at 4:10 (in 12/12 games)
7. pasture at 5:02 (in 12/12 games)
8. house at 5:38 (in 12/12 games)
9. sty at 7:10 (in 12/12 games)
10. mill at 17:04 (in 12/12 games)
11. hunting at 18:05 (in 12/12 games)
12. bakery at 21:31 (in 12/12 games)
13. fishery at 22:04 (in 12/12 games)
14. cheesemaker at 42:23 (in 12/12 games)
15. bar at 44:01 (in 12/12 games)
16. sheepfold at 44:34 (in 12/12 games)
17. weaver at 45:20 (in 12/12 games)
18. tailor at 45:46 (in 12/12 games)
19. brewery at 46:14 (in 12/12 games)
20. cottage at 53:31 (in 12/12 games)
21. shack at 58:16 (in 6/12 games)
22. store at 59:37 (in 12/12 games)
23. school at 62:31 (in 12/12 games)
24. herbs at 70:11 (in 2/12 games)
25. apothecary at 70:17 (in 2/12 games)
26. butcher at 70:24 (in 2/12 games)
27. chandlery at 70:38 (in 2/12 games)
28. keep at 70:38 (in 2/12 games)

## F400-g2.3: g2.3 (freeCarryShare 0.21, freeHomeSlack 2, parallel 1)

Games reaching each population: 25: 12/12, 50: 12/12, 75: 9/12, 100: 0/12, 150: 0/12, 200: 0/12, 300: 0/12, 400: 0/12.
Final people per game (mean 71): 63, 73, 62, 71, 63, 71, 53, 78, 64, 84, 86, 81.

Building count at each population (mean over the games that reached it):

| building | at 25 | at 50 | at 75 | at 100 | at 150 | at 200 | at 300 | at 400 | at end (all games) |
|---|---|---|---|---|---|---|---|---|---|
| bakery | 0.0 | 2.0 | 2.1 | - | - | - | - | - | 2.1 |
| bar | 0.0 | 0.0 | 2.0 | - | - | - | - | - | 2.0 |
| barn | 1.0 | 1.0 | 1.0 | - | - | - | - | - | 1.0 |
| brewery | 0.0 | 0.0 | 1.0 | - | - | - | - | - | 1.0 |
| cheesemaker | 0.0 | 0.2 | 1.0 | - | - | - | - | - | 1.0 |
| cottage | 0.0 | 0.0 | 1.1 | - | - | - | - | - | 1.3 |
| farm | 1.3 | 3.4 | 3.7 | - | - | - | - | - | 3.5 |
| fishery | 0.0 | 0.8 | 1.0 | - | - | - | - | - | 1.0 |
| forester | 3.0 | 3.9 | 4.8 | - | - | - | - | - | 4.8 |
| house | 8.8 | 13.8 | 18.2 | - | - | - | - | - | 21.5 |
| hunting | 0.0 | 1.8 | 2.0 | - | - | - | - | - | 2.0 |
| mason | 1.3 | 3.1 | 5.7 | - | - | - | - | - | 6.6 |
| mill | 0.5 | 2.0 | 2.1 | - | - | - | - | - | 2.1 |
| pasture | 1.0 | 1.0 | 1.0 | - | - | - | - | - | 1.0 |
| sawmill | 1.0 | 1.0 | 1.1 | - | - | - | - | - | 1.2 |
| school | 0.0 | 0.0 | 1.0 | - | - | - | - | - | 1.0 |
| shack | 0.0 | 0.0 | 0.6 | - | - | - | - | - | 1.1 |
| sheepfold | 0.0 | 0.0 | 1.0 | - | - | - | - | - | 1.0 |
| store | 0.0 | 0.2 | 1.6 | - | - | - | - | - | 1.8 |
| sty | 1.0 | 1.0 | 1.0 | - | - | - | - | - | 1.0 |
| tailor | 0.0 | 0.0 | 1.0 | - | - | - | - | - | 1.0 |
| townhall | 1.0 | 1.0 | 1.0 | - | - | - | - | - | 1.0 |
| weaver | 0.0 | 0.0 | 1.0 | - | - | - | - | - | 1.0 |

Build order (median time each type first appears; in how many games it appears):

1. townhall at 0:00 (in 12/12 games)
2. forester at 0:21 (in 12/12 games)
3. sawmill at 0:30 (in 12/12 games)
4. mason at 2:35 (in 12/12 games)
5. barn at 3:57 (in 12/12 games)
6. farm at 4:10 (in 12/12 games)
7. pasture at 5:02 (in 12/12 games)
8. house at 5:38 (in 12/12 games)
9. sty at 7:10 (in 12/12 games)
10. mill at 16:38 (in 12/12 games)
11. hunting at 16:43 (in 12/12 games)
12. bakery at 19:09 (in 12/12 games)
13. fishery at 22:28 (in 12/12 games)
14. cheesemaker at 36:40 (in 12/12 games)
15. sheepfold at 40:26 (in 12/12 games)
16. weaver at 41:05 (in 12/12 games)
17. bar at 41:07 (in 12/12 games)
18. tailor at 41:34 (in 12/12 games)
19. brewery at 42:24 (in 12/12 games)
20. store at 45:22 (in 12/12 games)
21. school at 46:20 (in 12/12 games)
22. cottage at 46:34 (in 12/12 games)
23. shack at 50:24 (in 6/12 games)

## F400-g2.6: g2.6 (freeCarryShare 0.21, freeHomeSlack 3, parallel 2)

Games reaching each population: 25: 12/12, 50: 12/12, 75: 12/12, 100: 10/12, 150: 0/12, 200: 0/12, 300: 0/12, 400: 0/12.
Final people per game (mean 94): 106, 71, 115, 104, 99, 88, 80, 103, 57, 68, 91, 146.

Building count at each population (mean over the games that reached it):

| building | at 25 | at 50 | at 75 | at 100 | at 150 | at 200 | at 300 | at 400 | at end (all games) |
|---|---|---|---|---|---|---|---|---|---|
| apothecary | 0.0 | 0.0 | 0.0 | 0.0 | - | - | - | - | 0.2 |
| bakery | 0.1 | 2.0 | 2.0 | 2.0 | - | - | - | - | 2.5 |
| bar | 0.0 | 0.0 | 1.7 | 1.7 | - | - | - | - | 1.9 |
| barn | 1.0 | 1.0 | 1.0 | 1.0 | - | - | - | - | 1.0 |
| brewery | 0.0 | 0.0 | 1.0 | 1.0 | - | - | - | - | 1.0 |
| butcher | 0.0 | 0.0 | 0.0 | 0.0 | - | - | - | - | 0.2 |
| chandlery | 0.0 | 0.0 | 0.0 | 0.0 | - | - | - | - | 0.2 |
| cheesemaker | 0.0 | 0.1 | 1.0 | 1.0 | - | - | - | - | 1.0 |
| cottage | 0.0 | 0.0 | 1.1 | 2.2 | - | - | - | - | 2.5 |
| farm | 1.1 | 3.7 | 3.7 | 3.8 | - | - | - | - | 4.7 |
| fishery | 0.0 | 0.8 | 1.0 | 1.0 | - | - | - | - | 1.0 |
| forester | 3.0 | 4.0 | 5.0 | 5.8 | - | - | - | - | 7.6 |
| herbs | 0.0 | 0.0 | 0.0 | 0.0 | - | - | - | - | 0.2 |
| house | 8.9 | 14.2 | 19.0 | 24.8 | - | - | - | - | 30.1 |
| hunting | 0.0 | 1.9 | 2.0 | 2.0 | - | - | - | - | 2.0 |
| keep | 0.0 | 0.0 | 0.0 | 0.0 | - | - | - | - | 0.2 |
| mason | 1.3 | 2.8 | 7.2 | 6.7 | - | - | - | - | 11.0 |
| mill | 0.4 | 2.0 | 2.0 | 2.0 | - | - | - | - | 2.5 |
| pasture | 1.0 | 1.0 | 1.0 | 1.0 | - | - | - | - | 1.0 |
| sawmill | 1.0 | 1.0 | 1.6 | 1.8 | - | - | - | - | 1.7 |
| school | 0.0 | 0.0 | 0.8 | 1.0 | - | - | - | - | 1.0 |
| shack | 0.0 | 0.0 | 0.3 | 0.4 | - | - | - | - | 0.3 |
| sheepfold | 0.0 | 0.0 | 1.0 | 1.0 | - | - | - | - | 1.0 |
| store | 0.0 | 0.3 | 1.3 | 1.6 | - | - | - | - | 2.0 |
| sty | 1.0 | 1.0 | 1.0 | 1.0 | - | - | - | - | 1.0 |
| tailor | 0.0 | 0.0 | 1.0 | 1.0 | - | - | - | - | 1.0 |
| townhall | 1.0 | 1.0 | 1.0 | 1.0 | - | - | - | - | 1.0 |
| weaver | 0.0 | 0.0 | 1.0 | 1.0 | - | - | - | - | 1.0 |

Build order (median time each type first appears; in how many games it appears):

1. townhall at 0:00 (in 12/12 games)
2. forester at 0:21 (in 12/12 games)
3. sawmill at 0:30 (in 12/12 games)
4. mason at 2:35 (in 12/12 games)
5. barn at 3:57 (in 12/12 games)
6. farm at 4:10 (in 12/12 games)
7. pasture at 5:02 (in 12/12 games)
8. house at 5:38 (in 12/12 games)
9. sty at 7:10 (in 12/12 games)
10. hunting at 16:33 (in 12/12 games)
11. mill at 17:17 (in 12/12 games)
12. bakery at 20:04 (in 12/12 games)
13. fishery at 22:48 (in 12/12 games)
14. bar at 38:12 (in 12/12 games)
15. sheepfold at 39:15 (in 12/12 games)
16. cheesemaker at 39:27 (in 12/12 games)
17. weaver at 39:30 (in 12/12 games)
18. tailor at 39:36 (in 12/12 games)
19. brewery at 39:52 (in 12/12 games)
20. store at 42:14 (in 12/12 games)
21. shack at 43:02 (in 2/12 games)
22. school at 45:48 (in 12/12 games)
23. cottage at 47:17 (in 12/12 games)
24. apothecary at 82:25 (in 2/12 games)
25. herbs at 82:27 (in 2/12 games)
26. butcher at 82:53 (in 2/12 games)
27. chandlery at 82:57 (in 2/12 games)
28. keep at 83:19 (in 2/12 games)

## All games

- reached 25 people: 36 of 36 games
- reached 50 people: 36 of 36 games
- reached 75 people: 33 of 36 games
- reached 100 people: 20 of 36 games
- reached 150 people: 4 of 36 games
- reached 200 people: 0 of 36 games
- reached 300 people: 0 of 36 games
- reached 400 people: 0 of 36 games
- highest population in any game: 165

## What holds the population back

Adults with no job, as a share of the people (mean): 31% when the game reaches 100 (20 games), 40% at the end of every game.
Homes are full enough (health 1.00), but the other resources stay short at the end of the games (health 0 = empty, 1 = enough):

| resource | health at the end (mean) |
|---|---|
| wood | 0.07 |
| stone | 0.70 |
| planks | 0.13 |
| food | 0.07 |

At 100 people the assist has built, on average, 28.1 homes and 16.1 forester, mason, hunting or fishery buildings. Idle adults and short food point at too few places to work, not at too few homes.

