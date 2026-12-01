# Book 4: the tree (framework, version 2)

Every page of the full book, written or not. This is the plan the book grows from: pages 1 to 50 are written (version 1, published);
the rest are **stubs**: a title, a one-line plot, and their choices, ready to be written, recorded and checked later. New pages take new
numbers (never reuse one), so recordings and links never break.

Checked by `python3 -I tools/lore_cyoa.py tree` (roads, branches, the choice rubric, predicted shares, the targets in `targets.md`).
Drawn by `python3 tools/make_planning_schematics.py` (`planning/schematics/book-4-tree.svg`, `book-4-charts.svg`).

**Line format:** `id | title | kind | status | plot | choices`
- kind: `start`, `page`, `knot`, `end:life`, `end:early`, `end:trap`, `end:small`
- status: `written` or `stub`
- choices: `target text (needs ...) {effects}`, separated by `;` (the same language as the version 1 plan; the effect `trap` marks a
  setback that does not end the story)

When a written page's choices change here (pages 5 to 10, 15, 17, 19, 20, 22 to 31, 36, 38), its text gets a small edit when it is
next published, so the page leads into its new roads.

```tree
1 | The Morning the Heart Ticked | start | written | You arrive in the meadow with nothing, as the Horde's wave comes up the road. | 2 Run to the wall, where spears are being handed out {strength+1, spear+1}; 3 Follow the old woman with the oil can up the hill {intelligence+1}; 4 Stay in the market, where the bread is {dexterity+1, coins+1}
2 | The Wall | page | written | Sergeant Thorne gives you a spear; Captain Rook wants a scout. | 5 Take a spear and climb onto the wall {spear+1, defence+1, law+1}; 6 Volunteer to creep out and spy on the Horde's camp {stealth+1, dexterity+1}
3 | Oda's Workshop | page | written | Oda shows you the pegboard; Ivo tends the wounded behind the wheel. | 7 Learn the pegboard, gear by gear {forge+1, intelligence+1}; 8 Help Oda with the wounded {healing+1, good+1}
4 | The Meadow Market | page | written | Linnet shows you the two ways to eat in the meadow. | 9 Lift the purse of a fat Horde paymaster {stealth+1, chaos+1}; 10 Carry sacks for the miller for honest pay {strength+1, trade+1, law+1}
5 | The First Wave | page | written | You push a ladder off the wall; a plumed captain stands alone on the slope. | 51 Hold the line and learn how the gear-fighters fight {defence+1, good+1, works+1}; 56 Help carry the wounded up the hill to Ivo {healing+1, good+1}; 47 Charge down the slope alone {strength+1}
6 | Among the Scouts | page | written | In the reeds you fall over Grub, a Horde scout who is bad at it. | 52 Slip back and warn the wall {stealth+1, good+1, works+1}; 53 Stay by their fire and tell them about the wall {evil+1, horde+1, chaos+1}
7 | The Pegboard | page | written | Oda teaches you the board; Captain Cogsworth's notes sit under the dust. | 54 Carve a better gear {forge+1}; 55 Read Captain Cogsworth's old notes (needs intelligence 2) {runes+1, item:notes}
8 | The Wounded | page | written | Arn is dying and asks if the wall held; Crow the grave-digger needs a hand. | 56 Sit with a dying soldier all night {healing+1, good+1}; 57 Take the grave-digger's coins and help him dig {coins+2, grave+1, evil+1}
9 | Quick Hands | page | written | The stolen purse holds the key to the paymaster's chest. | 58 Empty the paymaster's chest (needs dexterity 2) {coins+3, stealth+1, chaos+1}; 59 Hand the purse back and ask what the little key opens {charisma+1, good+1, law+1}; 49 Run for it with the purse
10 | The Miller's Sacks | page | written | Bartle offers his ledger; Linnet offers the scoop. | 60 Learn to keep the mill's ledger {ledger+1, intelligence+1}; 61 Skim a little flour to sell on the side {coins+2, trade+1, chaos+1}
51 | The Night Watch | page | stub | Thorne puts you on the east tower for the night; below, the guards dice for their pay, and a light moves on the slope. | 11 Stand the watch alone and count the Horde's fires {spear+1, intelligence+1, law+1}; 11 Join the guards' dice game {coins+2, charisma+1, chaos+1}; 62 Follow the light moving on the slope {stealth+1}
62 | The Light on the Slope | page | stub | The light is a Horde runner with a sealed letter, younger than you and very frightened. | 11 Bring him in to Captain Rook {law+1, works+1}; 11 Let him go, and read his sealed letter {horde+1, item:letter}; 63 Chase him into the dark when he bolts
63 | Taken by the Horde | end:early | stub | You chase too far; a Horde patrol takes you east, and the meadow never sees you again. |
52 | The Captain's Questions | page | stub | Rook wants every tent counted; you remember more than you saw. | 11 Tell him only what you saw {law+1, works+1}; 11 Keep one secret back to sell later {stealth+1, coins+1, chaos+1}
53 | Grub's Fire | page | stub | By the fire you learn the Horde's marching songs; a map of the camp lies in the captain's tent. | 11 Learn their songs and their words {horde+1, speech+1}; 11 Steal the map and creep home (needs dexterity 2) {stealth+1, works+1, item:map}; 63 Grab the map and run for it
54 | The Crooked Gear | page | stub | Your gear turns faster than any of Oda's; a trader from the Brass Hills wants to buy it. | 11 Show it to Oda {forge+1, good+1}; 11 Sell it to the trader for silver {coins+2, trade+1}
55 | Cogsworth's Notes | page | stub | The notes show a hidden stair under the Keeping Wheel, and a warning in tiny brown ink. | 64 Climb down the stair under the wheel {runes+1}; 11 Put the notes back and say nothing {law+1}
64 | Under the Hill | page | stub | Under the wheel is a great old gear, still and cold, and a dark way going further down. | 11 Climb back up and tell Oda what you found {good+1, runes+1}; 65 Go deeper into the dark
65 | The Bottom of the Hill | end:trap | stub | At the bottom is the thing book 1 never named; you stay down there with it for ever. |
56 | Ivo's Herbs | page | stub | Ivo shows you the herb shelf just as a fever spreads through the camp beds. | 11 Learn the herbs one by one {healing+1, intelligence+1}; 11 Brew a strong marsh-weed cure on your own {health-1, healing+1, trap}
57 | Crow's Shovel | page | stub | Crow digs and mutters strange words; the Horde's dead have brass buttons. | 11 Read the black book over Crow's shoulder {grave+1, intelligence+1}; 66 Dig up the brass buttons to sell {coins+2, evil+1}
66 | Caught in the Grave Field | end:trap | stub | Sergeant Thorne finds you with a sack of dead men's buttons; the meadow sends you down the road at dawn. |
58 | The Paymaster's Chest | page | stub | The chest is full of silver, and the paymaster is roaring in the square. | 11 Bury the silver and wait {coins+2, stealth+1}; 11 Buy Linnet a share in the bakery {good+2, charisma+1, coins-1}; 11 Spend it all at the fair {charisma+2, coins-2}
59 | Brassback's Thanks | page | stub | The paymaster laughs so hard his buttons pop, and offers you work. | 11 Run errands for Baron Brassback's companies {horde+1, trade+1}; 11 Ask him to teach you his counting {ledger+1}
60 | Bartle's Book | page | stub | The ledger shows sacks going missing every week. | 11 Find out where the sacks are going {ledger+1, law+1, intelligence+1}; 11 Ask for wages instead of thanks {coins+2}
61 | The Inn's Back Door | page | stub | The man at the inn wants more flour every week, and pays better every week. | 67 Sell him more and more {coins+3, chaos+1}; 11 Stop now and pay Bartle back {good+1, law+1, coins-1}
67 | The Miller Finds Out | end:trap | stub | Bartle counts the half-sacks; Linnet will not look at you; you leave the meadow with a bag of flour and no name. |
11 | Knot 1: The Heart Leaves the Meadow | knot | written | Years pass; the Heart goes to the Gear Works in a nest of straw. | 12 Go with the Heart and join the Works' guard (needs spear 1 or defence 2); 13 Go with the Heart and take up a craft (needs forge 1 or runes 1 or healing 1 or ledger 1 or trade 1); 68 Go with Baron Brassback's wagons to the Horde villages (needs horde 1 or item:letter); 14 Stay behind in the emptying meadow
12 | The Works' Guard | page | written | Years on the Works' gate; then the floods, and the move up the long road. | 15 Ride guard on the Heart's wagon down the long road {spear+1, defence+1}; 16 Guard Mara Quill and learn her counting {ledger+1, law+1}
13 | The Works' Halls | page | written | The forge, the tower, the healers' hall and the stores: a door for each craft. | 18 Work at Sela's forge (needs forge 1) {forge+1}; 19 Climb the wizards' tower (needs runes 1) {runes+1}; 20 Join the healers' hall (needs healing 1) {healing+1}; 16 Keep the stores with Mara (needs ledger 1 or trade 1) {ledger+1}
14 | The Empty Meadow | page | written | Half the meadow stays behind; old Crow is dying with his black book. | 17 Run goods along the back roads (needs stealth 1 or trade 1) {trade+1}; 21 Keep the grave field with the old digger (needs grave 1) {grave+1}; 15 Walk to the Works and sign on as a wagon guard (needs spear 1) {defence+1}; 12 Walk to the Works and learn the spear in the guard, for pay {strength+1, defence+1}; 159 Settle in the meadow for good
15 | The Ford | page | written | The Horde at the ford; an axe swings at young Lew. | 69 Hold the ford against the Horde's wave {spear+1, defence+1, works+1}; 70 Take a blow meant for your friend {health-1, speech+1, good+1, item:scar}; 71 Let the line break and save yourself
71 | Drowned at the Ford | end:early | stub | The river is faster than it looks; Lew lives, and you do not. |
69 | The Pine Road | page | stub | Raiders wait in the pines above the road; the sergeant wants them found. | 72 Lead the counter-charge up the slope {spear+1, defence+1}; 73 Track the raiders into the pines alone {stealth+1}
73 | Into the Pines | page | stub | The pines are older than the road, and somewhere in them someone is singing. | 72 Find their camp and bring back the count {stealth+1, works+1}; 78 Follow the singing deeper in
78 | Lost in the Pines | end:early | stub | The old forest closes behind you; the singing never stops and you never find the road. |
70 | The Scar | page | stub | Your arm heals crooked; Lew will not leave your side. | 72 Learn to fight with your other hand {dexterity+1, defence+1}; 75 Teach Lew everything you know {speech+1, charisma+1}
72 | Sergeant's Stripes | page | stub | The captain makes you sergeant of the wagon guard. | 76 Drill the guard hard every morning {law+1, spear+1}; 76 Let them sleep after the long march {charisma+1, good+1}
75 | Lew's Squad | page | stub | Lew and five farm boys want you to lead them. | 76 Train them your way {speech+1, spear+1}; 76 Hand them to the captain and go back to the wagon {law+1}
76 | The Keep's Gate | page | stub | The Works reaches the Battlemage Keep; the Horde comes out of nowhere and the new gate needs holding. | 22 Hold the new gate through the first winter {defence+1, works+1}; 22 Ride out after the Horde at the ford {spear+1, strength+1}; 77 Take your pay and buy a farm below the Keep {coins+2}
77 | The Guard's Farm | end:small | stub | You trade the spear for a plough; the war goes past your fence for the rest of your life. |
16 | The Count | page | written | Counting the stores with Mara; Bramley Cross is hungry. | 79 Share the grain with hungry Bramley Cross {good+1, charisma+1, works+1, ledger+1}; 80 Sell the spare grain at a good price {coins+3, trade+1, ledger+1}
79 | Bramley Cross | page | stub | The village needs hands for the planting, and the wagons are leaving. | 81 Stay the winter and help them plant {good+1, charisma+1, speech+1}; 82 Catch up with the wagons {ledger+1}
80 | The Silver Wagon | page | stub | The silver is in your bag, and Mara asks why the count is short. | 83 Hide the silver in a false line of the ledger {coins+2, stealth+1, chaos+1}; 82 Tell Mara what you did {law+1, charisma+1}
81 | The Well at Bramley | page | stub | You teach the children to count; the girl at the well writes everything down. | 82 Walk on to the Keep to learn from Pim {speech+1, works+1}; 84 Become Bramley's reeve and stay {law+1}
84 | Reeve of Bramley Cross | end:small | stub | A village of your own to count; nobody writes books about reeves, and you do not mind. |
83 | The Missing Line | page | stub | Pim finds the false line. | 82 Pay it back in secret {good+1, coins-2}; 82 Blame the cartwright {evil+2, coins+1}; 49 Run with the strongbox
82 | Mara's Last Count | page | stub | At the Keep, Mara hands the ledger to Pim and asks you to help. | 22 Keep the Keep's market books {trade+1, ledger+1}; 22 Help Pim with the new ledger {ledger+1, works+1}
17 | The Back Roads | page | written | Carrying goods on paths no map shows. | 85 Keep honest books, even for smuggled goods (needs ledger 1) {ledger+1, coins+2, law+1}; 86 Ride with the Horde's raiders against the Works' convoys {stealth+1, horde+1, evil+1}; 85 Carry whatever pays and ask no questions {coins+2, trade+1}
85 | The Crossroads Post | page | stub | You open a trading post where three roads meet. | 87 Sell bread at fair prices {good+1, charisma+1}; 87 Buy up all the salt before winter {coins+3, trade+1}
87 | The Long Winter | page | stub | Snow shuts the roads; the village is hungry, and you have the salt and the flour. | 22 Open your stores to the village {good+2, charisma+1, coins-2, works+1}; 22 Sell dear and get rich {coins+4, evil+1}; 22 Lend to the farmers against their harvest {coins+1, ledger+1}
86 | The Raiders' Guide | page | stub | The raiders want the Pine Road wagons on Thursday. | 88 Lead them to the wagons {coins+3, horde+1, evil+1}; 89 Lead them into the marsh instead {good+1, stealth+1}
88 | The Pine Road Raid | page | stub | The wagon is guarded by a boy you know from the meadow. | 90 Take your share and vanish {coins+3, chaos+1}; 89 Warn the boy at the last moment {good+1, works+1}
90 | Hunted | end:early | stub | Your face is on every inn door, and the raiders want their share back. |
89 | The Marsh Trick | page | stub | The raiders sink to their knees in the marsh and swear revenge. | 22 Go to the Works and confess {law+1, works+1}; 22 Hide among the Horde villages {horde+1, chaos+1}
18 | Sela's Forge | page | written | Bellows, tongs, hammer; a crossbow trigger that keeps jamming. | 91 Invent a better crossbow trigger (needs intelligence 2) {forge+1, intelligence+1}; 92 Rush the order and cut corners {coins+2, health-1}
91 | The New Trigger | page | stub | Your trigger works; the Brass Hills smiths offer gold for it. | 93 Give the design to Sela freely {good+1, forge+1}; 93 Sell it to the Brass Hills smiths {coins+3, trade+1}
92 | The Rushed Order | page | stub | Two of your crossbows crack at the test. | 93 Own up and remake the batch {law+1, forge+1, coins-1}; 94 Hide the bad batch in the wagon
94 | The Bow That Broke | end:trap | stub | At the ford your crossbows snap; a guard dies; Sela never says your name again. |
93 | The Forge on the Hill | page | stub | At the Keep you build the first forge on the hill. | 95 Make crossbows for the barracks {forge+1, works+1}; 95 Make ploughs and tools for the farms {forge+1, good+1}
95 | The Apprentice | page | stub | A girl with burnt fingers wants to learn the hammer. | 22 Teach her everything {speech+1, good+1}; 22 Work alone, and faster {forge+1, coins+1}
19 | The Wizards' Tower | page | written | The rune-readers' tower at the edge of the Wizards' Marsh; Juno and the lanterns. | 96 Study the Heart's ticking (needs runes 2) {runes+1, intelligence+1}; 97 Follow Juno out to the Marsh Witch's lanterns {runes+1, charisma+1}; 48 Steal a lantern from the marsh to study it
96 | The Heart's Words | page | stub | The Heart's tick is a rune, said over and over. | 98 Write a book of the Heart's runes {intelligence+1, runes+1}; 99 Try to make the Heart tick faster
99 | The Heart Skips | end:trap | stub | The Heart misses a beat, every gear in the Works stops for a breath, and the tower sends you away for ever. |
97 | The Marsh Witch | page | stub | The Witch hums to her lanterns and asks who you are. | 98 Talk with her until dawn {charisma+1, runes+1, horde+1}; 98 Snuff out her lanterns for the Works {law+1, works+1}
98 | The Rune School | page | stub | At the Keep, Juno opens a tower and needs a teacher. | 22 Teach battle runes {runes+1}; 22 Study the cold blue runes of the mine {runes+1, intelligence+1}; 157 Go back to the old marsh tower with your books
157 | The Old Tower | end:small | stub | You read in the crooked tower until you are very old, and the marsh lights come to your window. |
20 | The Healers' Hall | page | written | Herbs, stitches, staying up all night; the Works is moving. | 100 Go with the healers on the long road {healing+1, good+1}; 101 Stay and run the hall for the rest of your days
101 | Keeper of the Old Hall | end:small | stub | The hall in the empty valley is yours; the old and the sick who could not leave are glad of you. |
100 | The Road Healer | page | stub | Wounded from both sides come to your fire on the long road. | 102 Treat the Horde wounded too {horde+1, healing+1, good+1}; 102 Treat only the Works' people {law+1, works+1}
102 | The Fever Camp | page | stub | Fever runs through the wagons. | 103 Boil the water and burn the bedding {healing+1, intelligence+1}; 103 Try Juno's untested rune cure {runes+1, health-1, trap}
103 | The Hall on the Hill | page | stub | At the Keep you plant the first herb garden. | 22 Grow every herb in the books {healing+1}; 22 Train the young ones {speech+1, charisma+1}
21 | The Grave Field | page | written | Crow gives you the black book of grave runes. | 104 Speak the grave runes aloud (needs grave 1) {grave+1, evil+1}; 105 Burn the rune book {good+1, healing+1}
104 | The First Riser | page | stub | An old soldier climbs out of his grave and waits for orders. | 106 Make him dig for you {grave+1, evil+1}; 105 Lay him to rest again {good+1, healing+1}
105 | The Ashes | page | stub | With the book gone Crow dies easier; you have an empty field and a little skill. | 22 Walk to the Keep and join the healers {healing+1, works+1}; 22 Keep the field honestly and tend the graves {law+1, grave+1}
106 | The Silent Workers | page | stub | Your dead dig and carry and never tire; the villagers lock their doors. | 107 Raise the whole Horde pit {grave+2, evil+2}; 22 Stop before it is too late {good+1}
107 | The Pit Opens | page | stub | Hundreds of rusted dead climb out of the old battlefield. | 22 Command them to stand still and wait {grave+1, law+1}; 108 Let them march wherever they like
108 | Buried by Your Own | end:early | stub | They do not stop for you. |
68 | Brassback's Wagons | page | stub | You ride with the friendly Horde companies to their own villages. | 109 Learn the Horde's tongue {horde+1, speech+1}; 110 Smuggle brass for the Baron {coins+2, stealth+1}
109 | The Horde Villages | page | stub | The Horde at home: farmers, grandmothers, children, goats. | 111 Live among them as a friend {horde+1, charisma+1, good+1}; 111 Carry their news to the Works {works+1, stealth+1}
110 | The Baron's Brass | page | stub | The Baron's brass slips past the Works' tolls. | 111 Keep the Baron's books straight {ledger+1, law+1}; 112 Skim a little of the Baron's brass
112 | The Baron's Dungeon | end:trap | stub | The Baron counts everything twice too. |
111 | The Two Peoples | page | stub | The Horde villages and the Works begin to trade, and both trust you. | 22 Carry the first trade between them {trade+1, horde+1, works+1}; 22 Teach Horde children the Works' letters {speech+1, good+1}
22 | Knot 2: The Gate Opens | knot | written | The ring under the Keep turns silver; four squads a turn. | 23 Go through with a squad (needs spear 2 or defence 3); 24 Go through as the army's paymaster (needs ledger 2 or ledger 1 and coins 3); 25 Go through as a field healer (needs healing 2); 26 Train the green squads at the Keep (needs speech 1 or item:scar); 27 Go through as a battlemage (needs runes 2); 28 Go through and wake the rusted fallen (needs grave 2 and evil 1); 29 Go through as a spy for whoever pays (needs stealth 2 or stealth 1 and horde 1); 30 Stay and build the foundry (needs forge 2); 113 Go through as an envoy to the Horde captains (needs horde 2 or speech 2); 158 Follow the army with a trader's wagon (needs trade 2 or coins 4); 160 Keep a small farm and let the young ones go
158 | The Sutler's Wagon | page | stub | You follow the army through the gate with a wagon of boots, bread and needles. | 31 Sell to the squads at fair prices {good+1, trade+1, works+1}; 31 Sell to the Horde too, at night {coins+3, horde+1, chaos+1, trade+1}
159 | The Quiet Meadow | page | stub | The meadow is half empty; the still pegboard sits under its roof, gathering dust. | 50 Stay, and grow old with the meadow; 13 Take the old pegboard gears to the Works and learn their craft {forge+1, intelligence+1}
160 | The Farm Below the Keep | page | stub | A small farm on the slope; the squads march past your gate to the silver ring. | 114 Keep the farm and feed the squads when they come home {good+1}; 158 Load your cart and follow the army through the gate {trade+1, coins+1}
161 | A Rest Well Earned | end:small | stub | You put down your trade the day the war ends, and sit in the sun while the young ones build the valley. |
114 | Bread for the Squads | end:small | stub | You watch the squads go through the silver ring and come home tired; you feed them. |
23 | The Iron Wall | page | written | Tobin's squad at the Iron Wall; Teodor's shield ring in the dark. | 115 Find the wall's thin end and strike it with everyone {defence+1, law+1, works+1}; 47 Charge Teodor's shield ring alone in the dark
115 | The Thin End | page | stub | The wall breaks at its thin end and the Iron Captain falls back into the marsh. | 116 Hold the hill with Dunya {defence+1, good+1}; 116 Chase the Iron Captain into the marsh {spear+1, health-1, trap}
116 | The Last Hill | page | stub | The night on the hill before the Rust Gate. | 31 Guard Tobin's lantern on the hill {defence+1, good+1, works+1}; 31 Lead the last charge at dawn {spear+1, strength+1}
24 | Clatter's Pay | page | written | The money chest is short and Clatter's riders are at the door. | 117 Pay the riders from your own purse (needs coins 3) {coins-3, charisma+1, good+1}; 117 Make them wait, and keep the books straight {law+1, ledger+1}; 162 Keep the pay for yourself
117 | The Army's Ledger | page | stub | The riders ride; Pim asks you to count what the war really costs. | 118 Count every soldier's pay to the coin {ledger+1, law+1}; 118 Find the quartermaster who is stealing {ledger+1, intelligence+1, works+1}
118 | The Cost | page | stub | Your sums say the war cannot be paid for much longer. | 31 Tell Tobin the truth {charisma+1, works+1}; 31 Find the money somewhere, quietly {coins+2, chaos+1}
25 | The Bell Road | page | written | Sefa goes on; the monks of the Silent Bell keep both sides' wounded. | 119 Go forward with Sefa {healing+1}; 120 Stay with the wounded and the monks {good+1, charisma+1}
119 | Captain Ring's Bell | page | stub | The battle at the bell, and Sefa needs both your hands. | 31 Sit with a dying man until the bell stops {healing+1, good+1}; 31 Run the wounded back under the arrows {defence+1, works+1}
120 | The Silent Bell | page | stub | The monastery fills with wounded from both sides; Hal holds the road. | 31 Heal the Horde captain the monks carried in {horde+1, healing+1}; 31 Teach the monks to stitch {speech+1}
26 | Bea's Batch | page | written | Green trainees, and Bea who freezes; the Ash Road is open. | 121 Send them to hold the road alone {speech+1, good+1}; 121 Keep them close and safe {law+1, speech+1}
121 | The Ash Road | page | stub | Your trainees on the Ash Road; Bea freezes, and then she does not. | 31 Trust Bea to choose her moment {speech+1, charisma+1}; 31 Give every order yourself {law+1, defence+1}
27 | Night on the Hill | page | written | The Ash Wizard's cloud, and a gold ring humming in the grass. | 122 Help the Ash Wizard lay his cloud {runes+1}; 123 Step into Lisk's strange ring early
123 | Lost in the Ring | end:early | stub | The gold takes you somewhere with no name, and does not give you back. |
122 | The Ash Cloud | page | stub | Twenty runes at once; the cloud holds, then begins to tear. | 31 Hold your half of the cloud till dawn {runes+1, defence+1}; 124 Pull the whole cloud onto yourself
124 | Struck by the Ash | end:early | stub | The cloud holds, and the army wins the hill; you do not come down from it. |
28 | The Rusted Army | page | written | Hundreds of rusted dead wait for your word. | 125 March your army on the Stone Gate {grave+1, evil+1}; 126 Turn the army on the Horde, for the Works {good+3, works+2}
125 | The Iron Crown | page | stub | Your army takes the gate; the Horde kneels; someone offers you a crown. | 31 Take the crown and hold the gate {evil+2, grave+1}; 127 Wear the crown into the Rust Throne room
127 | The Crown That Rusted | end:trap | stub | The old King looks at you, very tired, and asks one question; your army falls to dust around you. |
126 | The Grave Allies | page | stub | Your rusted army fights beside Tobin's squads, and the squads will not stand near it. | 31 Lay them down when the war is won {good+1, healing+1}; 31 Keep them standing, just in case {grave+1}
29 | Two Masters | page | written | Selling to both sides; Tobin is watching you. | 128 Confess everything to Tobin {good+1, law+1, works+1, charisma+1}; 128 Keep selling to both sides, carefully (needs stealth 3) {coins+3, horde+1, chaos+1}; 129 Sell the Works' plan to Gate Captain Teodor
162 | Clapped in Irons | end:early | stub | Clatter counts her pay, then counts yours; you spend the rest of the war in the Keep's cellar, and the rest of your life explaining. |
129 | Teodor's Bargain | end:trap | stub | Teodor pays, then tells the King; nobody on either side trusts you again. |
128 | The Night Letter | page | stub | A letter lands in your tent: a trap laid for Tobin's squad. | 31 Carry it to Tobin before dawn {good+1, works+1}; 31 Use it to bargain with both sides {stealth+1, coins+2}; 130 Go to the meeting alone
130 | Sold Out | end:early | stub | The meeting was for you. |
30 | The Foundry | page | written | Tanks or Osric's bridge: the foundry can build one. | 131 Build the tanks {forge+1, coins+2}; 131 Build Osric's bridge {forge+1, good+1}
131 | The Great Clank | page | stub | Your work rolls through the gate or stands over the river. | 31 Go with it as its mechanic {forge+1, defence+1}; 31 Stay and keep the foundry running {forge+1, works+1}
113 | The Envoy | page | stub | You go to the Horde's captains as the Works' voice. | 132 Talk to Sir Hobb on his hill {speech+1, charisma+1}; 132 Wake Mott, who is always asleep {horde+1, speech+1}
132 | The Truce Talks | page | stub | The captains begin to listen, and Teodor sends for you. | 31 Carry the first word of a truce to the King {charisma+1, horde+1, good+1}; 31 Promise them anything to end it fast {chaos+1, speech+1}
31 | Knot 3: The Truce | knot | written | The King asks for a truce; the war turns into a valley. | 32 Keep the Stone Gate's wall (needs spear 2 or defence 3); 33 Buy a share of the brass works (needs ledger 2 and coins 4 or forge 3); 34 Hold the Reed Sea with your rusted army (needs grave 2 and evil 2); 35 Open a hospital and a school (needs healing 2 or speech 2); 36 Follow the far tick to Lisk's ring (needs runes 3); 37 Stand for the town council (needs charisma 2 or horde 2 or works 2); 133 Open a trading house in the new market (needs trade 2 or stealth 2); 161 Lay down your work and rest
32 | The Old Wall | page | written | The east tower at the Stone Gate; the companies stop coming. | 134 Train the town watch {law+1, speech+1, spear+1}; 135 Let the wall become a garden {good+1, charisma+2}
134 | The Town Watch | page | stub | The watch you trained keeps market day and the pig arguments. | 38 Keep the watch strict {law+1}; 136 Take the captain's badge (needs law 2) {law+1}
136 | Captain of the Watch | end:life | stub | Forty years of market days; nobody in the valley locks their door. |
135 | The Garden Wall | page | stub | Beans grow where soldiers marched. | 38 Plant the whole strip {good+1, charisma+1}; 38 Keep a little of the wall, in case {defence+1}
33 | The Brass Works | page | written | A share in the brass works: fair wages, or every coin. | 137 Pay fair wages and take slower profits {good+1, law+1, coins+3}; 138 Squeeze every coin out of the works {evil+1, coins+5}
137 | The Ladle | page | stub | The pouring ladle is cracked; fixing it stops the works for a month. | 38 Stop the works and mend the ladle yourself {good+1, coins-2, ledger+1, forge+1}; 141 Leave the works and make tools in a shop of your own (needs forge 2) {forge+1}; 139 Pour one more batch first
139 | The Pouring Accident | end:trap | stub | The ladle breaks; the burns are terrible; the works closes, and so does every door to you. |
141 | The Toolmaker | end:life | stub | Every plough and hinge in the valley has your mark; you never get rich and never want to. |
138 | The Strike | page | stub | Your workers put down their tools and stand at the gate. | 38 Meet them at the gate {charisma+1, good+1}; 38 Hire new workers from the Horde villages {horde+1, coins+2}
34 | The Dark Court | page | written | Your tower in the Reed Sea: an iron crown, or a lantern. | 142 Crown yourself lord of the Reed Sea {evil+2, grave+1}; 143 Light a lantern on your tower {good+3, healing+1}
142 | The Reed Throne | page | stub | The marsh bows, and so do the villages on its edge. | 38 Rule by fear {evil+1}; 38 Rule by hard law {law+2}
143 | The Lantern Window | page | stub | The valley sees your light from the Keep. | 38 Walk out into the valley with the lantern {good+1}; 38 Wait for someone to come {charisma+1}
35 | The Hospital | page | written | The hospital by the river; three people at the door. | 144 Teach every newcomer what you know {speech+1, good+1}; 145 Heal the Horde folk first {horde+1, healing+1}
144 | The Healers' School | page | stub | Your students want to go out into the valley. | 38 Send students to every village {speech+1, works+1}; 146 Make the herb medicines yourself (needs healing 3) {healing+1, intelligence+1}
146 | The Herbal Alchemist | end:life | stub | Your remedies go in every healer's bag in the valley, and one of them saves the old King's life. |
145 | The Horde Ward | page | stub | The Horde folk come from across the river. | 38 Open a second hospital across the river {horde+1, good+1}; 38 Make the council pay for both {charisma+1, law+1}
36 | The Far Ring | page | written | Lisk at the eleventh ring; the second tick. | 38 Listen to the second tick {runes+1}; 147 Write down everything before you go {intelligence+1, speech+1}
147 | The Ring Maps | page | stub | Your maps show every ring and where it opens. | 148 Stay and keep the rings for the valley (needs runes 3) {runes+1, law+1}; 38 Go back to Lisk with the maps {runes+1}
148 | Keeper of the Rings | end:life | stub | The rings open only when you say; travellers come from places nobody has heard of, and you write them all down. |
37 | The Town Square | page | written | The hall split down the middle; both sides think you are theirs. | 149 Speak for the Horde folk {horde+1, charisma+1}; 149 Speak for the old villagers {works+1, charisma+1}
149 | The Vote | page | stub | The council votes on a seat for the Horde folk. | 38 Give the Horde folk their seat {good+1, horde+1}; 38 Make them wait a year {law+1, works+1}; 150 Take the chair yourself and never give it up {evil+1, law+1}
150 | The Last Councillor | end:trap | stub | You keep the chair for ever; one day the hall is empty, and the valley meets somewhere else. |
133 | The Trading House | page | stub | In the new market you trade with the Horde villages and the far valleys. | 151 Keep honest books for everyone {ledger+1, law+1}; 152 Trade in secrets as well as salt {stealth+1, coins+2}
151 | The Valley's Books | page | stub | The council's books do not add up. | 153 Audit the council's books (needs ledger 3) {ledger+1, law+1}; 154 Keep trading honestly to the end {trade+1, good+1}
153 | Auditor of the Valley | end:life | stub | Every coin the valley spends passes under your pencil; counted twice. |
154 | The Honest Smuggler | end:life | stub | The back-roads trader who kept honest books; your house still trades, and still keeps them. |
152 | The Secret Trade | page | stub | Everybody needs to know things. | 155 Become the valley's broker of secrets (needs stealth 3) {stealth+1}; 151 Give it up and go straight {good+1, law+1}
155 | The Shadow Broker | end:life | stub | Nobody knows your face; everybody knows your price; the valley is safer than it knows. |
38 | Knot 4: The Heart's Second Voice | knot | written | Pim hears the answering tick; your whole life decides what is open. | 39 Keep the wall to the end (needs spear 2 and law 1 or spear 3); 40 Run the brass works to the end (needs ledger 2 and coins 6 or ledger 2 and good 2 or forge 4 or forge 3 and coins 5); 41 Rule the Reed Sea (needs grave 2 and evil 2); 42 Carry the lantern (needs grave 1 and good 1); 43 Heal and teach to the end (needs healing 2 or speech 2); 44 Answer the second voice (needs runes 3); 45 Speak for the whole valley (needs charisma 3 or works 3); 46 Stand between the two peoples (needs horde 2); 156 Go to the Horde lands as the valley's ambassador (needs horde 3 and speech 2); 50 Sit by the Heart and rest
156 | Ambassador to the Horde | end:life | stub | You live the rest of your life in the Horde's own land, the valley's friend among them. |
39 | Keeper of the Wall | end:life | written | The watch carries you along the wall one last time. |
40 | Master of the Brass Works | end:life | written | Forty years; counted twice. |
41 | Dark Lord of the Reed Sea | end:life | written | Everything, and alone. |
42 | The Lantern Penitent | end:life | written | Walking the valley with a lantern to put back what you took. |
43 | The Valley's Healer | end:life | written | Clean water first, always. |
44 | Through the Far Ring | end:life | written | Another meadow, another Heart. |
45 | Voice of the Valley | end:life | written | One empty chair kept for whoever comes next. |
46 | The Bridge Between | end:life | written | Nobody can tell which side is which. |
47 | Fallen | end:early | written | You charged alone. |
48 | Lost | end:early | written | The light was beautiful. |
49 | Exiled | end:early | written | Gone. Owed. |
50 | A Quiet Life | end:small | written | Beans, a goat, and soup for the neighbours. |
```
