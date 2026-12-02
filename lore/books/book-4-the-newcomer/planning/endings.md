# Book 4: how it should end (agreed 2 December 2026)

The author's target for where readers finish: **150 endings in all**, and the majority end young and happy. Old endings may stay.

| Bucket | Readers (target) | Endings (of 150) | What it is |
|---|---|---|---|
| **A. Happily ever after, young** | **50%** | 75 | A calling or a person found, in good health, "to be continued". Friend, partner or true love. No children, no pregnancy. |
| **B. Suboptimal** | **25%** | 37 | A setback you live through, a calling you settle for, a good thing with a cost, or a dark crown. |
| **C. Death or a serious problem** | **10%** | 15 | Lost, taken, hurt, exiled, locked out. Rare and clear, never gory, written for a fifth grader. |
| **D. Special** | **15%** | 23 | Super-optimal: hero of the lands, an extended storyline (a hook into Book 5), a time traveller, a great plot twist. |

No single ending is over 5% of readers (the specials are rarer still, about 1 to 2% each).

## 1. Where the endings stand
| Bucket | Now | New stubs | After |
|---|---|---|---|
| A. Happy and young | 20 (39, 40, 42, 43, 44, 45, 46, 50, 77, 84, 114, 136, 141, 146, 148, 153, 154, 156, 157, 161) | +55 | 75 |
| B. Suboptimal | 13 (41, 101, 155, 65, 66, 67, 94, 99, 112, 127, 129, 139, 150) | +24 | 37 |
| C. Death or serious | 17 | 0 | 15 |
| D. Special | 0 | +23 | 23 |
| **All** | **50** | **+102** | **150** (48 old + 102 new) |

**The 15 deaths and serious problems we keep (C):** 47 Fallen, 48 Lost, 49 Exiled, 63 Taken by the Horde, 71 Drowned at the Ford, 78 Lost in the Pines, 90 Hunted, 108 Buried by Your Own, 123 Lost in the Ring, 124 Struck by the Ash, 130 Sold Out, 162 Clapped in Irons, 178 Caught Between, 179 The Arrow You Didn't Hear, 182 The Last Ridge.

**The 2 we soften into setbacks that go on (they stop being endings):** 169 The Wrong Side of the Mist (it now leads on to 217 The Visitor from Tomorrow, if the reader has the mist map, or back to the Keep if not) and 184 The Fever Year (you recover, and go on to a happy or suboptimal ending). *Change these two if you prefer others.* The tree still lists them as endings; the change needs their kind set to `page` and one or two pages after each.

## 2. How to get there
1. **New endings** (ids 216 to 317, below): 102 stubs, about ten per road: five or six happy, two or three suboptimal, two to four special. They are in `endings-v8.json`, which the story editor loads (unlinked, flagged "not reachable" until wired). Open the editor, pick a stub, and use **Link** to attach it to a page on its road.
2. **Roads:** soldier, trainer, clerk, merchant, maker, rune-reader, healer, grave-keeper, Horde envoy, and the home road (meadow, farm, empty valley). Every stub has a "from" suggestion and what the sheet needs.
3. **Wiring order:** wire the specials first (each needs a rare sheet or item), then the happy endings from the small knots and the late pages, then the suboptimal ones. Check each with the editor's "not reachable" line.
4. **Tune the rubric** after wiring: give the roads that reach A a bit more pull, and warn when A is under 45% or C is over 12%. This needs the checker walk, which is currently too slow with the small knots (see `v8-map.md`).
5. **Trophy room (note 4-46):** specials show as gold trophies; 220 Founder of the Second Meadow carries the Book 5 hook.

## 3. The 102 new ending stubs
| Id | Title | Bucket | Road | Needs | Attach to |
|---|---|---|---|---|---|
| 216 | Hero of the Lands | D. Special | The Warden | spear 3 and good 3, or item:scar and defence 3 | 76 The Keep's Gate, 116 The Last Hill, 134 Train the town watch |
| 217 | The Visitor from Tomorrow | D. Special | The Rune-Reader | runes 3 and item:mistmap | 36 The Far Ring, 147 The Ring Maps, 98 The Rune School |
| 218 | The Remembered | D. Special | The Sage-Healer | intelligence 4 | 14 The Empty Meadow, 159 The Quiet Meadow, 160 The Farm Below the Keep |
| 219 | The King's Own Chair | D. Special | The Go-Between | horde 3 and speech 2 | 149 The Vote, 132 The Truce Talks, 111 The Two Peoples |
| 220 | Founder of the Second Meadow | D. Special | The Rune-Reader | runes 3 and item:heartbook | 36 The Far Ring, 147 The Ring Maps, 98 The Rune School |
| 221 | The Mender of the Rings | D. Special | The Master Maker | forge 4 and runes 2 | 131 The Great Clank, 137 The Ladle, 95 The Apprentice |
| 222 | Both Sides of the Bridge | D. Special | The Go-Between | works 3 and horde 3 | 149 The Vote, 132 The Truce Talks, 111 The Two Peoples |
| 223 | The Keeper of Second Chances | D. Special | The Sage-Healer | good 3 and healing 3 | 144 The Healers' School, 100 The Road Healer, 102 The Fever Camp |
| 224 | The Wall That Walked | D. Special | The Warden | spear 3 and works 2 | 76 The Keep's Gate, 116 The Last Hill, 134 Train the town watch |
| 225 | The Gatekeeper Who Charges | A. Happy, young | The Iron Captain | evil 1 and spear 2 | 134 Train the town watch |
| 226 | Warlord of the Pines | A. Happy, young | The Iron Captain | evil 2 and strength 2 | 73 Into the Pines |
| 227 | Lew's Own Squad | A. Happy, young | The Warden | item:scar | 76 The Keep's Gate, 116 The Last Hill, 134 Train the town watch |
| 228 | The Wall in Bloom | A. Happy, young | The Warden | good 2 | 76 The Keep's Gate, 116 The Last Hill, 134 Train the town watch |
| 229 | Rider of the Horde's Left | A. Happy, young | The Iron Captain | evil 2 and horde 2 | 113 The Envoy |
| 230 | The Ford's Friend | A. Happy, young | The Warden | defence 2 and law 1 | 76 The Keep's Gate, 116 The Last Hill, 134 Train the town watch |
| 231 | A Wall Without a War | B. Suboptimal | The Warden | spear 2 | 76 The Keep's Gate, 116 The Last Hill, 134 Train the town watch |
| 232 | Medals in a Drawer | B. Suboptimal | The Warden | law 2 | 76 The Keep's Gate, 116 The Last Hill, 134 Train the town watch |
| 233 | The Quiet Watch | B. Suboptimal | The Warden | defence 2 | 76 The Keep's Gate, 116 The Last Hill, 134 Train the town watch |
| 234 | The Teacher of Heroes | D. Special | The Voice | speech 3 and good 2 | 26 Bea's Batch, 121 The Ash Road |
| 235 | The Day the Horde Learned | D. Special | The Voice | speech 3 and horde 1 | 26 Bea's Batch, 121 The Ash Road |
| 236 | Bea's Best Friend | A. Happy, young | The Voice | speech 1 | 26 Bea's Batch, 121 The Ash Road |
| 237 | Captain of the Greens | A. Happy, young | The Voice | speech 2 | 26 Bea's Batch, 121 The Ash Road |
| 238 | The Gentle Drill | A. Happy, young | The Voice | speech 2 and dexterity 2 | 26 Bea's Batch, 121 The Ash Road |
| 239 | Greaves Retires, You Don't | A. Happy, young | The Voice | speech 1 and item:scar | 26 Bea's Batch, 121 The Ash Road |
| 240 | The Ash Road Home | A. Happy, young | The Voice | defence 2 | 26 Bea's Batch, 121 The Ash Road |
| 241 | Always the Teacher | B. Suboptimal | The Voice | speech 2 | 26 Bea's Batch, 121 The Ash Road |
| 242 | The Trainee Who Quit | B. Suboptimal | The Voice | speech 1 | 26 Bea's Batch, 121 The Ash Road |
| 243 | Raiders' Friend | A. Happy, young | The Iron Captain | evil 1 and speech 2 | 86 The Raiders' Guide |
| 244 | The Auditor Who Found a Kingdom | D. Special | The Counting House | ledger 3 and intelligence 3 | 82 Mara's Last Count, 118 The Cost of the War, 133 trading house |
| 245 | The Shadow Treasury | D. Special | The Shadow Broker | evil 2 and ledger 3 and good 2 | 133 trading house, 152 secrets |
| 246 | Pim's Partner | A. Happy, young | The Counting House | ledger 2 | 82 Mara's Last Count, 118 The Cost of the War, 133 trading house |
| 247 | The Silent Partner | A. Happy, young | The Shadow Broker | evil 2 and coins 6 | 158 The Sutler's Wagon, 138 Squeeze every coin |
| 248 | Baron Brassback's Heir | A. Happy, young | The Shadow Broker | evil 2 and ledger 2 | 110 The Baron's Brass, 170 The Brass Hills Contract |
| 249 | The Toll Road | A. Happy, young | The Shadow Broker | evil 1 and trade 2 | 158 The Sutler's Wagon |
| 250 | The House That Always Wins | A. Happy, young | The Shadow Broker | evil 2 and stealth 2 | 85 The Crossroads Post, 86 The Raiders' Guide |
| 251 | Every Number Right | B. Suboptimal | The Counting House | ledger 2 | 82 Mara's Last Count, 118 The Cost of the War, 133 trading house |
| 252 | The Quartermaster's Debt | B. Suboptimal | The Counting House | ledger 2 and good 2 | 82 Mara's Last Count, 118 The Cost of the War, 133 trading house |
| 253 | The Purse That Pays Both Sides | A. Happy, young | The Shadow Broker | evil 2 and horde 1 | 132 The Truce Talks, 158 The Sutler's Wagon |
| 254 | The Road That Pays Everyone | D. Special | The Counting House | trade 3 and good 2 | 133 trading house, 151 honest books, 158 The Sutler's Wagon |
| 255 | The Smuggler's Secret Treasure | D. Special | The Shadow Broker | trade 3 and stealth 2 | 133 trading house, 151 honest books, 158 The Sutler's Wagon |
| 256 | Friends in High Places | A. Happy, young | The Shadow Broker | evil 1 and charisma 2 | 149 The Vote, 133 trading house |
| 257 | Prince of the Market | A. Happy, young | The Shadow Broker | evil 2 and trade 3 | 133 trading house |
| 258 | Fair Trade Linnet | A. Happy, young | The Counting House | trade 2 and good 1 | 133 trading house, 151 honest books, 158 The Sutler's Wagon |
| 259 | Captain of the Free Spears | A. Happy, young | The Iron Captain | evil 2 and spear 2 | 86 The Raiders' Guide, 63 Taken by the Horde (survivors) |
| 260 | The Iron Captain's Lieutenant | A. Happy, young | The Iron Captain | evil 2 and defence 2 | 23 The Iron Wall |
| 261 | The Shadow You Kept | B. Suboptimal | The Shadow Broker | stealth 2 | 133 trading house, 151 honest books, 158 The Sutler's Wagon |
| 262 | Rich and Watched | B. Suboptimal | The Shadow Broker | coins 6 | 133 trading house, 151 honest books, 158 The Sutler's Wagon |
| 263 | The Duelist of the Ford | A. Happy, young | The Iron Captain | evil 1 and dexterity 2 | 15 The Ford |
| 264 | The Gear That Hears | D. Special | The Master Maker | forge 4 and intelligence 3 | 131 The Great Clank, 137 The Ladle, 95 The Apprentice |
| 265 | Mab's Hammer | A. Happy, young | The Master Maker | forge 2 and item:tools | 131 The Great Clank, 137 The Ladle, 95 The Apprentice |
| 266 | Sela's Sparks | A. Happy, young | The Master Maker | forge 2 | 131 The Great Clank, 137 The Ladle, 95 The Apprentice |
| 267 | The Toy Maker | A. Happy, young | The Master Maker | forge 2 and good 1 | 131 The Great Clank, 137 The Ladle, 95 The Apprentice |
| 268 | Osric's Partner | A. Happy, young | The Master Maker | forge 3 | 131 The Great Clank, 137 The Ladle, 95 The Apprentice |
| 269 | The Pegboard Returns | A. Happy, young | The Master Maker | forge 2 and item:gear | 131 The Great Clank, 137 The Ladle, 95 The Apprentice |
| 270 | The Broken Anvil | B. Suboptimal | The Master Maker | forge 2 | 131 The Great Clank, 137 The Ladle, 95 The Apprentice |
| 271 | The Contract Wins | B. Suboptimal | The Master Maker | forge 1 and coins 2 | 131 The Great Clank, 137 The Ladle, 95 The Apprentice |
| 272 | A Forge for Two | A. Happy, young | The Master Maker | forge 1 | 131 The Great Clank, 137 The Ladle, 95 The Apprentice |
| 273 | The Tyrant Who Was Forgiven | D. Special | The Iron Captain | evil 3 and good 1 | 189 The Rival Court |
| 274 | The Door That Opens Inward | D. Special | The Rune-Reader | runes 4 | 36 The Far Ring, 147 The Ring Maps, 98 The Rune School |
| 275 | Lisk's Apprentice | A. Happy, young | The Rune-Reader | runes 2 | 36 The Far Ring, 147 The Ring Maps, 98 The Rune School |
| 276 | Juno's Lantern | A. Happy, young | The Rune-Reader | runes 1 and item:lantern | 36 The Far Ring, 147 The Ring Maps, 98 The Rune School |
| 277 | The Rune School's Teacher | A. Happy, young | The Rune-Reader | runes 2 and speech 1 | 36 The Far Ring, 147 The Ring Maps, 98 The Rune School |
| 278 | Cogsworth's Notes | A. Happy, young | The Rune-Reader | runes 2 and intelligence 2 | 36 The Far Ring, 147 The Ring Maps, 98 The Rune School |
| 279 | The Map Makers | A. Happy, young | The Rune-Reader | runes 2 | 36 The Far Ring, 147 The Ring Maps, 98 The Rune School |
| 280 | The Ring That Stayed Shut | B. Suboptimal | The Rune-Reader | runes 2 | 36 The Far Ring, 147 The Ring Maps, 98 The Rune School |
| 281 | Lost Notes | B. Suboptimal | The Rune-Reader | runes 1 | 36 The Far Ring, 147 The Ring Maps, 98 The Rune School |
| 282 | The Iron Captain's Last Orders | D. Special | The Iron Captain | evil 2 and defence 3 | 23 The Iron Wall |
| 283 | Ivo's Garden | A. Happy, young | The Sage-Healer | healing 2 | 144 The Healers' School, 100 The Road Healer, 102 The Fever Camp |
| 284 | The Road Healer's Cart | A. Happy, young | The Sage-Healer | healing 2 and item:tools | 144 The Healers' School, 100 The Road Healer, 102 The Fever Camp |
| 285 | The Fever Camp Closes | A. Happy, young | The Sage-Healer | healing 2 and good 2 | 144 The Healers' School, 100 The Road Healer, 102 The Fever Camp |
| 286 | Oda's Oil Can | A. Happy, young | The Sage-Healer | healing 1 and item:herbs | 144 The Healers' School, 100 The Road Healer, 102 The Fever Camp |
| 287 | The Herb Girl's Teacher | A. Happy, young | The Sage-Healer | healing 2 and horde 1 | 144 The Healers' School, 100 The Road Healer, 102 The Fever Camp |
| 288 | Always on Call | B. Suboptimal | The Sage-Healer | healing 3 | 144 The Healers' School, 100 The Road Healer, 102 The Fever Camp |
| 289 | The Horde Ward Closed | B. Suboptimal | The Sage-Healer | healing 2 | 144 The Healers' School, 100 The Road Healer, 102 The Fever Camp |
| 290 | The Cure That Came Late | B. Suboptimal | The Sage-Healer | healing 2 | 144 The Healers' School, 100 The Road Healer, 102 The Fever Camp |
| 291 | The Lantern of the Dead | D. Special | The Grave Lord | grave 3 and good 2 | 34 The Dark Court, 125 The Iron Crown, 106 The Silent Workers |
| 292 | The Rust King's Old Friend | D. Special | The Grave Lord | grave 3 and horde 1 | 34 The Dark Court, 125 The Iron Crown, 106 The Silent Workers |
| 293 | Crow's Gardener | A. Happy, young | The Grave Lord | grave 1 and good 1 | 34 The Dark Court, 125 The Iron Crown, 106 The Silent Workers |
| 294 | The Quiet Caretaker | A. Happy, young | The Grave Lord | grave 2 | 34 The Dark Court, 125 The Iron Crown, 106 The Silent Workers |
| 295 | Lantern Walk Friends | A. Happy, young | The Grave Lord | item:lantern | 34 The Dark Court, 125 The Iron Crown, 106 The Silent Workers |
| 296 | The Memory Keeper | A. Happy, young | The Grave Lord | grave 2 and speech 1 | 34 The Dark Court, 125 The Iron Crown, 106 The Silent Workers |
| 297 | The Reed Sea Garden | A. Happy, young | The Grave Lord | grave 2 and healing 1 | 34 The Dark Court, 125 The Iron Crown, 106 The Silent Workers |
| 298 | The Crown in the Cellar | B. Suboptimal | The Grave Lord | grave 2 and item:crown | 34 The Dark Court, 125 The Iron Crown, 106 The Silent Workers |
| 299 | A Quiet Distance | B. Suboptimal | The Grave Lord | grave 1 | 34 The Dark Court, 125 The Iron Crown, 106 The Silent Workers |
| 300 | The Field Remembered Wrong | B. Suboptimal | The Grave Lord | grave 1 | 34 The Dark Court, 125 The Iron Crown, 106 The Silent Workers |
| 301 | Conqueror of the Mist | D. Special | The Iron Captain | evil 2 and runes 2 | 168 The Mist Sortie |
| 302 | Grub's Village Feast | A. Happy, young | The Go-Between | horde 2 | 149 The Vote, 132 The Truce Talks, 111 The Two Peoples |
| 303 | Hobb's Hill | A. Happy, young | The Go-Between | horde 2 and speech 1 | 149 The Vote, 132 The Truce Talks, 111 The Two Peoples |
| 304 | Mott's Friend | A. Happy, young | The Go-Between | horde 1 and speech 2 | 149 The Vote, 132 The Truce Talks, 111 The Two Peoples |
| 305 | The Envoy's Garden | A. Happy, young | The Go-Between | horde 2 and good 1 | 149 The Vote, 132 The Truce Talks, 111 The Two Peoples |
| 306 | Teodor's Book | A. Happy, young | The Go-Between | horde 1 and intelligence 2 | 149 The Vote, 132 The Truce Talks, 111 The Two Peoples |
| 307 | The Hired Sword | B. Suboptimal | The Iron Captain | evil 2 and spear 2 | 86 The Raiders' Guide |
| 308 | The Deserter's Coat | B. Suboptimal | The Iron Captain | evil 1 and spear 1 | 63 Taken by the Horde |
| 309 | Feared at the Ford | B. Suboptimal | The Iron Captain | evil 2 and strength 3 | 15 The Ford |
| 310 | The Meadow's Second Heart | D. Special | The Master Maker | forge 2 and runes 2 | 14 The Empty Meadow, 159 The Quiet Meadow, 160 The Farm Below the Keep |
| 311 | The Market by the Bridge | A. Happy, young | The Counting House | charisma 2 | 14 The Empty Meadow, 159 The Quiet Meadow, 160 The Farm Below the Keep |
| 312 | Tomas's Orchard | A. Happy, young | The Voice | good 1 | 14 The Empty Meadow, 159 The Quiet Meadow, 160 The Farm Below the Keep |
| 313 | The Girl with the Rope | A. Happy, young | The Warden | dexterity 1 | 14 The Empty Meadow, 159 The Quiet Meadow, 160 The Farm Below the Keep |
| 314 | Oda's Hill | A. Happy, young | The Master Maker | forge 1 | 14 The Empty Meadow, 159 The Quiet Meadow, 160 The Farm Below the Keep |
| 315 | The Meadow Farm | A. Happy, young | The Warden | strength 2 | 14 The Empty Meadow, 159 The Quiet Meadow, 160 The Farm Below the Keep |
| 316 | The Meadow Alone | B. Suboptimal | The Sage-Healer | charisma 1 | 14 The Empty Meadow, 159 The Quiet Meadow, 160 The Farm Below the Keep |
| 317 | The Letters You Don't Answer | B. Suboptimal | The Voice | charisma 1 | 14 The Empty Meadow, 159 The Quiet Meadow, 160 The Farm Below the Keep |

(Kinds in the editor: A is `end:life`, B is `end:small`, D is `end:special`. Specials 216 to 223 are the seeds agreed earlier: Hero of the Lands, The Visitor from Tomorrow, The Remembered, The King's Own Chair, Founder of the Second Meadow, The Mender of the Rings, Both Sides of the Bridge, The Keeper of Second Chances.)

## 4. Redemption and softening (2 December 2026, version 12)
For a children's book: **half of the readers who end on an evil road should end on a redemption arc**, and **two thirds of the readers who end on a warrior road (the Warden and the Iron Captain) should soften** to a happy ending. Measured by `python3 -I tools/lore_cyoa.py v2` (the Arcs table; config `arcs`, tags in `story-meta.json`).
- **Redemption endings:** The Lantern Penitent 42, The Shadow Treasury 245, The Smuggler's Secret Treasure 255, Friends in High Places 256, The Lantern of the Dead 291, The Rust King's Old Friend 292, Crow's Gardener 293, The Quiet Caretaker 294, Lantern Walk Friends 295, The Memory Keeper 296, The Reed Sea Garden 297, Raiders' Friend 243, The Tyrant Who Was Forgiven 273, The Iron Captain's Last Orders 282, and new: Bartle's New Apprentice 341, The Gravedigger's Apology 342, The Captain Who Laid Down the Spear 344, The Fair That Paid for Itself 345, The Toll Paid Forward 346, The Mercenary Who Stayed for Supper 347, The Crown Given Back 348, The Tower With the Open Door 349.
- **Softened warriors:** The Wall in Bloom 228, The Ford's Friend 230, The Girl with the Rope 313, The Meadow Farm 315, Lew's Own Squad 227, The Guard's Farm 77, Warlord of the Pines 226, and new: The Spear Becomes a Spade 350, The Gentle Sergeant 351, Lullaby on the Wall 352, The Warrior Who Learned to Cook 353.
- **Two traps became turning points:** page 66 (Caught in the Grave Field) and page 67 (The Miller Finds Out) are now scenes where the reader can make amends (342, 341); their old endings moved to 343 and 340.
- **Doors added** on the evil and warrior road pages (324 to 329, 318 to 323, 110, 104, 106, 125, 189, 34, 12, 15, 23, 32, 72, 76, 116, 134), most needing a little good, speech or charisma so the redemption stays a choice.
- **Bucket (decided 2 December 2026):** redemption endings are the **somewhat-happy** bucket (B), not the happily-ever-after one: redeemed, with a small scar written into each (42, 243, 256, 293 to 297, 341, 342, 344 to 349 moved from A to B). The specials among them (245, 255, 273, 282, 291, 292) stay special (D).
- **Result (20,000 sampled readers):** redemption 58% of readers who end on an evil road (target 50%); softened 65% of readers who end on a warrior road (target 67%). After the move the buckets are happy 52.7%, somewhat happy 22.2%, serious 10.8%, special 14.3%. There are 162 endings in the plan (12 more than 150).
