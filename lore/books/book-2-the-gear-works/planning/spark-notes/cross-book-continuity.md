# Book 2: cross-book continuity (phase 1B)

What Book 2 (the live text, `published/current/`, v003, and its `arc.md`, `bible.md`, `beats.md`) has to agree with, and where it does not. Fixed points, in order: Book 1 `planning/revision-4/` (chapters 1 to 11), then `lore/books/OVERARCHING.md`. Books 3 and 4 are published, so Book 2 bends to them where it can; where they are wrong about each other, the fix goes to OVERARCHING (section 5).

Read for this note: the Book 2 brief, arc, bible, beats and all eleven live chapters; OVERARCHING; Book 1 revision-4 (all eleven) and Book 1's bible; Book 3's arc, bible and the names in its published chapters; Book 4's README, arc, bible and pages 1, 10 to 22, 97, 159, 172 and 212; `lore/cast.md`; `js/data.js` (Campaign 2: `F.B2_CHAPTERS`, `F.B2_STORIES`, `F.B2_BOSS`). `research/story.md` covers Campaign 1 only; Campaign 2 lives in `js/data.js`.

`python3 -I tools/lore_check.py`: 0 errors, 15 warnings. The only Book 2 item is "20 lines have a guessed speaker" (check with `python3 -I tools/make_lore_voice.py --plan --guesses --book 2` once the new text exists). No retired names, and no pronoun errors in Book 2.

Short forms: B1 = Book 1 revision-4, B2 = Book 2 live text, B3 = Book 3 published, B4 = Book 4 published, OV = OVERARCHING.md.

---

## The timeline this note works from

Nothing states it in one place, so here it is. Every fix below fits it.

| When | What | Evidence |
|---|---|---|
| Year 0 | Book 1. Ivo is about twelve; Wend is a girl; Tomas works at the bakery | B1 bible; B1 ch 3, 9 |
| Year 0, late autumn, to about year 1 | The wall, the pegboard, the rota. The letter from the Gear Works. The Heart is lifted out of its hill and taken to the Works. The King stays, asleep by the empty wheel | B1 ch 11 ("when Tin was still exactly the same size"); B4 p11 ("one season"); B3 ch 10 |
| About year 20 | Book 2. Mara (small when the Heart came) is a grown bookkeeper; Pim is eleven; Ivo is about thirty-two; Wend about thirty | B2 ch 1; B4 p12 |
| Year 20 to 22 | Book 2's epilogue: the first year at the Keep, the waves at the ford, Ada at thirteen, the ring in the cellar | B2 ch 11 |
| About year 35 to 40 | Book 3. Mara and Ivo grey; Pim grown; Tobin twenty-three | B3 bible ("Years after book 2"); B3 ch 1 |

Twenty years between Books 1 and 2 is the smallest gap that lets Mara go from "small" to a grown bookkeeper, and it keeps Oda (a grandmother in Book 1) alive but very old, which B2 ch 1 needs. Book 4 says its whole story fits in "about a year"; that cannot be true alongside Books 2 and 3 (see item 20), and Book 4's own page 12 says "year after year".

---

## 1. Conflicts and gaps

### (a) Book 2 against Book 1 revision-4

| # | Topic | What each source says | Why it matters to a reader | Recommended fix (in Book 2) |
|---|---|---|---|---|
| 1 | **Tomas** | B1 ch 8: "Tomas from the bakery can ring the bell." B1 ch 9: "in his flour apron, holding Nell's bell". B1 ch 11: "Tomas brought the stones in the goat cart." B1 never gives his age. B4 p1: "Tomas, a man with a cart full of stones"; B4 p14 and p159: he stays in the emptying meadow with his stone cart. B2 bible: "the goat-keeper of Cogsworth Meadow (book 1), who comes all the way with the wagon's goats." B2 ch 1: he walks in "with six goats on ropes". | A Book 1 reader knows Tomas by his flour apron and the bell. "Goat-keeper" reads as a different man. If he walks all the way to the Keep, Book 4 (where he stays in the meadow) is contradicted. | Introduce him in ch 1 as **Tomas from the meadow bakery, who rang Nell's bell once and hauled the wall stones in the goat cart**, older now, flour still on his sleeves. He brings the goats and the old goat cart as the meadow's gift to the Works, and goes home with Ivo at the end of ch 1. Tam keeps the goats on the road (ch 4's "the goats eat a lot" moves to Tam). One fewer travelling character, which the brief asks for. *Alternative:* he travels all the way as the wagon's baker and relights Bramley Cross's oven in ch 4; then OV must place Book 4's meadow pages before Book 2. |
| 2 | **How many years have passed** | B2 ch 1: the Heart came "when Mara was small"; Mara is now the bookkeeper. B2 never says how long. Ivo appears with no sign of age. | Without a number, children picture Ivo still twelve beside a grown Mara. | Ch 1 shows time once, plainly: Ivo is "grown tall now", Tin "exactly the same size, as always". The bible records about twenty years. |
| 3 | **How and when the Heart moved** | B1 ch 11 ends with the letter: "If the Heart ever needs more hands than one meadow can give, it would be welcome here," and Ivo: "A Heart should live where the most people can keep it." B2 ch 1: "Many hands had lifted it out of its old hill on ropes, because Ivo had said a Heart should live where the most people could keep it." B4 p11 tells the lifting the same way. | This agrees. Keep it: it is the bridge from Book 1. | Keep B2 ch 1's paragraph almost word for word (ropes, many hands, Ivo's line, "when Mara was small"). Add one clause: the letter came "from the Works" and the Heart left the meadow "the year after the wall was built". |
| 4 | **Where the Rust King is** | B1 ch 10 and 11: the King dozes at the Keeping Wheel and takes "the evening turn, whenever he was awake". B3 ch 10 (Rivet): "Up there in the meadow, all on his own, asleep by that empty wheel. The Heart went off to the Keep years ago." B2 never says. | A Book 1 reader will ask where the King went when the Heart left. Book 3 needs him left behind. | Ch 1, from Ivo, two lines: the King stayed in the meadow, asleep in his chair by the empty wheel ("He says a king who is resting does not move house"), and Rivet walks up with biscuits on Sundays. This plants Book 3 ch 1 and ch 10. |
| 5 | **What the Heart needs** | B1: the Heart is wound, and "kept by many hands" (ch 8, ch 10, ch 11's rota). B2 ch 1: "Those are the four things the Heart drinks... If one of them runs out, the Heart gets sad." | Book 1's one rule is many hands on the wheel. A Heart that "drinks" bread and gold is a new rule with no reason, and it sounds like the game talking. | The Heart still needs winding and many hands. Food, wood, gold and runes are what **the Works** needs, because the Heart turns the gears of every workshop and the workshops make the fighters. Mara's line becomes "the four things the Works runs on". Show the rota (item 12). |
| 6 | **The Whistle Thief and Wend** | B1 ch 3: the Thief "had been an archer in this wood, long ago"; Wend, a girl, calls her a thief ("She has taken our song"); Wend sings the top, Ivo hums, the Thief hums underneath. B1 ch 11: the Thief now whistles at the meadow wheel every morning. B2 ch 6: "A friend who used to whistle along with me, when we were little." B2 ch 7: "you sang with us for one whole summer. Then you left the wood." | The Thief was a grown archer when Wend was a child, so "when we were little" is wrong. The rest of ch 7 fits Book 1 well: one summer of singing, then she left the wood (for the meadow, B1 ch 11), and Wend never clapped. | Change ch 6 to "a friend who whistled in our wood, the summer I was small". Keep ch 7's history as it is. Optional: Wend took up the bow the Thief had put down, which is how she became an archer. |
| 7 | **Wend: girl, then captain** | B1 bible: "a girl in the Whistling Wood". B2: captain of the archers. B3 ch 3: "Wend had been a girl in the Whistling Wood once. Now she was the captain of the archers." | It works if enough years pass (item 2). Twenty years makes her about thirty. | Ch 6 gives one line: Ivo clapped for the Thief when Wend was nine; "that was twenty years and a great many arrows ago". |
| 8 | **Ivo and Tin** | B1: Ivo they/them; Tin a thumb-sized spearman, he/him, salutes, counts (to 141). B2 ch 1: Ivo "they", Tin on the shoulder, counts the goats to seven. | This agrees. | Keep. Ivo leaves after ch 1. |
| 9 | **Oda** | B1: Ivo's grandmother, old by the epilogue. B2 ch 1: "Oda says the Heart needs a proper send-off." B4 p11: "very old". | Twenty years on she would be very old. A line that says she still gives orders is warm and fits Book 4. | Keep her off the page and alive: "Oda sent her oil can, and a message: *Be good to the gears.*" That gives a Book 1 reader the rule, and nobody has to say how old she is. |
| 10 | **Nell, Pocket, Rivet** | B1: Nell rings the bridge bell; Pocket is the scout with the notched stick and the brass gear (on a nail by the meadow gate); Rivet carries the King's word. B2: none appear. B2 ch 6: the Horde took the Lord's name "with their rust and their red coats and their counting sticks". | "Counting sticks" points straight at Pocket, who is kind in Book 1 and changes sides in Book 3. | Do not bring Nell or Pocket on the page. Rivet is named only in Ivo's biscuits line (item 4). In ch 6 change "counting sticks" to something that belongs to the antagonist (for example "their long brass snuffers", item 25). |
| 11 | **The pegboard** | B1 ch 11: Oda's pegboard; "Every wave needs an answer, and an answer needs hands." B2 ch 11: "There was no pegboard at the Keep, and no Keeping Wheel... the old way of putting gears on pegs had stayed behind in the meadow." B4 p11: "The pegboard stays behind." B4 p159: Oda's old gears still on their pegs in the meadow. | Books 2 and 4 agree; OV does not (item 14). | Keep the pegboard in the meadow. Give the reason in ch 1, in one line: "In the meadow, a gear on a peg made a spearman. At the Works, the Heart turns the workshops, and the workshops make them." That is the game's own change (`js/data.js`: "Buildings on plots instead of pegs"). |
| 12 | **The rota and the wall** | B1 ch 11: the wall and gate; the rota ("The Keeping Wheel needed more than one pair of hands"); the gate "open to anybody who would sit down and say what they wanted". B2: no rota for the Heart; no wall at the Keep. | These are the meadow's answers, and Book 2's theme (one counter becomes many) is the same idea. Leaving them out wastes the link. | Ch 1: Mara keeps a rota in the ledger for who checks the wheel and minds the Heart each morning (she writes every name, then takes most turns herself, which is her flaw). Ch 9: Pim reads the rota out and everyone takes a turn. Ch 11: the Works builds a wall and a gate at the ford, and keeps the meadow's gate rule. |
| 13 | **Where the far Horde comes from** | B1 ch 10: the scouts "came over the mountains"; Rivet: "Some of the companies came over the mountains... They never answered to the Throne." B1 ch 11: "the companies from over the mountains did not turn round... They kept coming, in waves." B2 ch 11: "Nobody knew where they had come from... as if the Horde had stepped out of nowhere." Wend: "They're not from anywhere I know." | A Book 1 reader knows exactly where they come from. "Nobody knew" undoes Book 1's ending. But tracks that stop in a field are a good plant for Book 3's portals. | Keep the tracks that stop, and give Wend the Book 1 answer: "They're the far companies, from over the mountains. The ones that never heard the King. But how they got this side of the pass, I can't tell you." |

### (b) Book 2 against OVERARCHING.md

| # | Topic | What each source says | Why it matters | Recommended fix |
|---|---|---|---|---|
| 14 | **The Works' first answers** | OV: "The pegboard, the wall, and the rota, which become the Works' first answers." B2 ch 11 and B4 p11: the pegboard stays in the meadow. | OV disagrees with two published books. | Book 2 as item 11 and 12 (wall, gate, rota at the Works; the pegboard stays). OV changes (section 5, edit 3). |
| 15 | **The antagonist and the series cause** | OV: the scouts come first, use the King's name, and the far Horde keeps coming. Brief, lesson 2: "Name the antagonist, their want, and where the threat comes from in chapter 1." B2: no antagonist; five lonely captains, each with a private grievance; the Horde shows up only as frozen soldiers (ch 7), old forges (ch 8) and the epilogue's waves. | Without a threat the long road is a string of visits. The series cause (scouts using others' names) does not reach Book 2 at all. | Section 2: a far-Horde scout, named in ch 1, who walks ahead of the wagon putting out the road's lanterns and setting each captain against the Works with a message in someone else's name. |
| 16 | **The Battlemage King against the Rust King** | OV: "Book 2 should say he is one of the far Horde's captains, or a neighbour of the Works, so the reader does not mix them up with the Rust King." B2 ch 10: a lonely showman; "The Horde comes up with its noise." B3 ch 10: he sends Corra, a battlemage, and "would very much like to be cheered for helping"; B3 bible: "The Battlemage King is a friend (book 2)." `lore/cast.md`: "To burn the whole valley so no one can be called a keeper." | Two kings at the end of two roads, one asleep and one on fire, is confusing. Book 3 needs him to be the Works' friend who trains battlemages. | Make him **a neighbour**: the last keeper of the old kingdom's watch-keep on the highest hill, which once guarded the road down from the mountains. He calls himself a king because the hill never objected. In ch 10 he says it outright: "I am not *that* King. That one is asleep in a meadow, I hear. I am the king of this hill." He is not of the Horde. The far Horde's scout told him the Works was coming to take his Keep, and that is why he threatens fire (section 2). He ends teaching battlemages, which plants Corra. |
| 17 | **The waves at the ford** | OV: "the Horde comes in waves at the ford"; "The waves that start after the King rests. Book 2 picks them up at the ford." B2: the ford appears only in the epilogue ("at the river ford, one evening in the autumn"). B4 p15: the Heart's wagon is attacked mid-river "at the ford" on the long road. Campaign 2 card 14: "The ford is the Works' oldest crossing." | Book 4 shows a fight at the ford on the way up; Book 2 shows none. The waves arrive only after the story is over, so the threat never touches Mara. | Put **the ford on the long road, at the foot of the Keep's hill**, the last crossing, where the road from over the mountains comes down. The first far-Horde wave meets the wagon there in ch 10, before the King's steps (this is Book 4 p15's fight, seen from the bench). The village holds it together, and the Battlemage King's fire helps. Ch 11's waves come back to the same ford. |
| 18 | **The lanterns that go out in one direction** | OV open thread: "Why the Witch's lanterns go out in one direction (Book 2, open)." B2 ch 2: they go out "always toward the pines". B2 ch 3: "The posts are old. Older than the wagon road," and a light "comes on by itself". B2 ch 10: they light "one after another, as the wagon came up the hill". B2 arc: "Who first lit the Witch's lanterns" is left open. B4 p19: "nobody knows who made them in the first place, or what they're for." B1 ch 9: the Ash Wizard kept the stars lit "for the travellers on the road" until the scouts told him to put them out. | It is the one thread OV gives Book 2 to close, and the answer can carry the antagonist. | Answer it in Book 2. **The lanterns are Captain Cogsworth's road-lights**, set along the old road to guide travellers to the Heart; they light when the Heart is near (which is why they light up ahead of the wagon). **They go out in one direction because someone is walking that way**: the far Horde's scout, going up the road ahead of the wagon toward the ford, snuffing each one, so the far companies can follow in the dark. It is the same trick the scouts played on the Ash Wizard. The Witch was not the cause. She keeps the lights she can save, because nobody lights her way (her published want survives). Book 4's later doubt ("nobody knows who made them") is a rune-reader's view before Book 2 and can stand. |
| 19 | **The book's title** | OV table: "2 The Gear Works". Brief and arc: "The Long Road". Folder: `book-2-the-gear-works`. | Small, but the series map should use the book's name. | Keep "The Long Road" in Book 2; OV changes its table (edit 1). |

### (c) Book 2 against Books 3 and 4

| # | Topic | What each source says | Why it matters | Recommended fix |
|---|---|---|---|---|
| 20 | **Book 4's time scale** | B4 bible: "The whole book runs over about a year, at the same time as Campaigns 1 to 3." B4 p12: "year after year"; Mara grows up. B4 p22: the gate opens "not long" after the Keep. B3 bible: "Years after book 2." | Cannot be solved in Book 2. Book 2 should not make it worse by giving dates that clash with Book 3. | Book 2 states its own gap (about twenty years after Book 1, item 2) and says nothing about the time to Book 3. OV records the timeline (edit 2) and lists Book 4 as the book to change. |
| 21 | **The first stop: three days or half a day** | B2 ch 1 (Tam): "Three days to the first stop." B2 ch 2: "The wagon reached the first stop just after noon." B4 p13: the rune-readers' tower is "at the edge of the Wizards' Marsh, half a day's walk away". | Two books say half a day; one line says three days. | Ch 1: "Half a day to the first stop." |
| 22 | **The ring of old gears** | B2 ch 11: "below the kitchens and the wine racks and the room where the old brooms lived... a ring of old gears, rusted and silent... taller than a door." B3 ch 1: the same words, "set on its edge like a great brass wheel"; "a cellar that nobody had used for a hundred years". B4 p22: "a ring of old gears, taller than a door, standing on its edge." | This agrees; Book 3 copied Book 2's words. | Keep the epilogue's wording exactly. Do not add a second ring anywhere in Book 2 (Book 3 finds the Pines ring and the Brass Hills ring, in the Horde's land). |
| 23 | **"No Keeping Wheel" at the Keep** | B2 ch 11: "There was no pegboard at the Keep, and no Keeping Wheel." B4 p212: "At the top of the hill, by the Keeping Wheel, Pim is waiting." B3 ch 11: the King sleeps "in a chair by the Heart" at the Keep. | Book 4 puts a Keeping Wheel at the Keep later. "No" in Book 2 is true at the time, but it reads as "never". | Soften to "The Keeping Wheel had stayed in the meadow, with the old King asleep beside it." This leaves Book 4 free to bring the wheel (and the King) later, which Book 3's ending already does. |
| 24 | **Wend in the epilogue** | B2 ch 6: Wend meets the wagon with twelve archers and walks the rest of the road. B2 ch 11: "Wend Tarrow, who had come up from the Whistling Wood to help, and had stayed." B3: Wend leads the Hill Road, Ada is her second, the Thief goes "wherever Wend went", and Wend goes home to the Whistling Wood at the end. | The epilogue contradicts ch 6, and Book 3 needs Wend, Ada and the Thief together at the Keep. | Ch 11: "Wend Tarrow, who had meant to go home to the wood after the road, and had stayed", with the Thief, who stays wherever Wend stays. |
| 25 | **The Lord of the Pines' name and "a hundred years"** | B2 ch 6: the Horde "came... A long time ago... They took my name"; "Nobody has said it in a hundred years." OV: the scouts came first, in Book 1, after the Heart had been stopped a hundred years. | "A hundred years" puts the Horde in the pines eighty years before the scouts came, which breaks the series cause. | The far Horde's scouts took his name "the year the Heart woke in the meadow" (about twenty years ago), and use it: they tell travellers "the Lord of the Pines says turn back". Keep "it feels like a hundred years". That is the series cause (scouts using others' names) on a small scale. |
| 26 | **The Bronze Warden's bronze** | B2 ch 8: "This bronze was made in the old Horde forges." B3 ch 8: the Warden sends shield casters through the Brass Hills portal; Teodor holds a ring of bronze shields. B1 ch 4: the Brass Hills. | "Horde forges" implies the Horde made things in the kingdom long ago, which OV does not say. | "Made in the old forges of the Brass Hills, before the Heart stopped." It links Book 1's Brass Hills and Book 3's portal. Keep her ring ("If one goes missing, the ring fails"), which plants her shield casters. |
| 27 | **The Bell Keeper** | B2 ch 7: steals the Crossing bell's tune, then sings. B3 bible: "a monk of the Silent Bell now". `lore/cast.md`: "To ring the bell for the Horde, so the monks cannot." | Book 3 needs a reason he becomes a monk; cast.md disagrees with the live text. | Ch 7 ends with Anselm offering him a place among the monks ("You will need a robe with more room for bells"). Fix cast.md later (section 5, last note). |
| 28 | **Ada's full name and her book** | B3 bible: "Ada Odell... keeps a tally (book 2's girl at the well)." B3 ch 3: "a bent notebook in her pocket". B2 ch 4: "Ada"; B2 ch 11: "a bent notebook in her pocket", "to keep a book like Mara's". B4 p16: the girl at the well is "about twelve". | This agrees, but Book 3 uses a surname Book 2 never gives. | Ch 4: "Her name was Ada Odell." Ch 4 or 11: she counts the sacks with Mara, which plants her tally. Keep "about the age of Pim" (eleven or twelve) and "about thirteen" in ch 11. |
| 29 | **The Works' guard on the road** | B4 p12 and p15: Captain Greaves (she/her) leads the Works' guard; Sergeant Holm (he/him) and Lew (he/him) walk with the Heart's wagon; Anselm walks "with his hand on the wood". B2: Wend's archers are the only guard. | Not a conflict, but Book 2 should not say there was no guard. | Optional: the Works' guard walks behind the wagon (unnamed, or Greaves once). Keep Anselm's hand on the wood (B2 ch 1 already has it). |
| 30 | **Mara as a child** | B4 p12: Mara "stood on a barrel to watch it come in". B3 and B4: spectacles on a string when old. | An easy echo that ties the books together. | Optional, ch 1: Mara remembers standing on a barrel to see the Heart arrive. |

---

## 2. The antagonist of Book 2

### Recommendation: Hush, a scout of the far Horde (she/her)

- **Who:** a scout from over the mountains, in a red coat with the bell taken off her hat so nobody hears her coming (the opposite of Rivet). She carries a long brass snuffer on a pole. "Hush" is the name the far Horde gave her, and it is what she wants for the Heart.
- **Want:** to make the long road dark and the Heart quiet, so the far companies can follow her up the road to the ford and take the Keep's hill. She was told what the Book 1 scouts were told: the Heart must go quiet. Asked why, she does not know (as Rivet did not in B1 ch 1).
- **Where the threat comes from:** over the mountains (B1 ch 10, ch 11; OV). She walks ahead of the wagon, up the same road, toward the ford.
- **Method (the series cause, using others' names):** she snuffs Cogsworth's road-lights one by one, always in the direction she walks (item 18), and at each stop she leaves a message in someone else's name. She tells the Witch "the Works is coming to take your lights"; she took Elleritha's name and uses it to turn travellers back; she tells the Warden "the Works' bronze is too shiny and should be yours"; she tells the Battlemage King "a village is coming to take your Keep, and you should burn the hill". Every captain's grievance in the live text survives, and now each has a cause the reader can follow.
- **Named in ch 1:** at dawn, Hesper (or Anselm) tells Mara that a scout in a red coat with a long pole was seen on the road at dusk, and that the first lantern by the marsh was out by morning. Juno's last image in ch 1 (the lantern "about to go out") already sets this up.
- **Each chapter moves toward or away from her:** ch 2 to 3, her trail of dark posts; ch 4, she has been through Bramley Cross ahead of them; ch 6, the name she stole; ch 7, her company frozen on the bridge; ch 8, her message to the Warden; ch 9, the lit posts behind them show the village is undoing her work; ch 10, she stands with the first wave at the ford and with the lie she told the King.
- **How it ends (for the bones agent to choose):** Book 1's way is to ask what she would like. A good ending: at the ford, after the wave is held, Mara asks her who sent her, and she cannot say, only "the Marshal, over the mountains" (which leaves the name for Book 3, as OV requires). Offered a seat by the fire, she goes back over the mountains to tell her company the road is lit. The far companies keep coming anyway, because they never answered to her either (ch 11).
- **Why this one:** it brings the series cause into Book 2, closes OV's lantern thread, keeps the Battlemage King a friend for Book 3, and leaves "who sent the scouts" to Book 3. The name is checked: no "Hush" character in Books 1 to 4. ("Snuff" was rejected: Book 4 p98 uses "snuff out her lanterns" as a choice.)

### Alternative: the Battlemage King as the far Horde's captain

He holds the Keep for the far Horde, his fire is seen on the highest hill from ch 1, and the scouts use his name ("the King on the hill wants the Heart") all along the road. In ch 10 he turns, and becomes the Works' friend, which still fits Book 3. *Against it:* two "kings" in one series, both tied to the Horde, is exactly the mix-up OV warns about. The ending would also have to carry both a turn and a homecoming, and he would be the Horde's man in Book 3's war, which Book 3 never mentions.

---

## 3. What Book 2 must set up for Books 3 and 4

| Chapter | Set-up | For |
|---|---|---|
| 1 | The Rust King stayed in the meadow, asleep by the empty Keeping Wheel; Rivet brings him biscuits | B3 ch 1 ("carried him off from his nap at the Keeping Wheel"), ch 10 |
| 1 | The pegboard stayed in the meadow; at the Works, workshops make the fighters | B4 p11, p159; Campaign 2 buildings |
| 1 | Hush named; the far Horde from over the mountains | B3 (who sent the scouts); OV |
| 1 | Ivo grown, Tin unchanged; Ivo lives in the meadow and visits | B3 ch 1 (Ivo grey, Tin on the shoulder), B3 ch 11 (Ivo told Teodor the newcomer's story) |
| 1 | Mara small when the Heart came (optional: the barrel) | B4 p12, p13 |
| 2 to 3 | The lanterns are Cogsworth's road-lights, which wake when the Heart is near. Juno's green ribbon; her father's marsh lore (optional: the marsh people's old plank roads) | OV thread; B3 ch 2 (Juno's ribbon, her father, the causeway); B4 p19, p97 (the Witch's lights) |
| 4 | Ada Odell, full name; she counts the sacks with Mara | B3 (Wend's second, keeps a tally) |
| 6 | Elleritha; Wend's grandmother's song | Book 2 only; keep it consistent if Book 3 mentions the pines |
| 7 | The Thief goes with Wend from now on; the Bell Keeper is offered a place among the monks; the far company on the bridge learns to sing | B3 ch 3 ("went wherever Wend went"), ch 5 (the Bell Keeper a monk), ch 8 to 9 (the Thief's signals) |
| 8 | The Warden's ring of shields; bronze from the Brass Hills | B3 ch 8 (shield casters through the Brass Hills portal) |
| 9 | Pim keeps the count and holds Hesper's key; Tam drives and (optional) starts a map of the road | B3 (Pim "keeper of the count", Tam's map "from the old stories") |
| 10 | The Battlemage King is a neighbour, not the Rust King, and will teach battlemages; he likes to be cheered for helping | B3 ch 10 (Corra: "He's still like that") |
| 10 | The first far-Horde wave at the ford, held | B4 p15; OV; ch 11 |
| 11 | The far companies, from over the mountains, whose tracks stop in a field | B3 open thread (where the portals come from) |
| 11 | Wall, gate and rota at the Works; buildings in place of pegs; the ford | Campaign 2; OV |
| 11 | Wend stays at the Keep with the Thief; Ada arrives to learn archery and keep a book | B3 (Hill Road, Ada) |
| 11 | The ring of old gears in the cellar, in the exact words now used | B3 ch 1; B4 p22 |
| 11 | Do not write that the Keep "never" had a Keeping Wheel | B4 p212 |

---

## 4. Canon checklist for the drafting agents

**Names and pronouns (Book 2 cast)**
- Mara Quill (she/her), bookkeeper. Small when the Heart came to the Works; about twenty-five now.
- Pim (they/them), eleven, apprentice; ink on their hands; pencil behind the ear.
- Juno Reyes (she/her), rune-reader of the marsh; green ribbon; her father made boats.
- Dov Halloran (he/him), miller; lost the old mill to the flood three winters ago.
- Hesper Vale (she/her), granary keeper; forty years with the iron key; stays in the valley and comes up later.
- Sela Brand (she/her), smith; twelve years making shields.
- Tam Greer (he/him), wagon driver.
- Brother Anselm (he/him), bell-ringer; thirty years at the Works; learned on the Crossing's bell as a boy; walks with a hand on the wagon.
- Wend Tarrow (she/her), captain of the archers of the Whistling Wood; a girl in Book 1; about thirty.
- The Whistle Thief (she/her), once an archer in the Whistling Wood (B1); wants a clap at the end of every song.
- Ada Odell (she/her), the girl at the well in Bramley Cross; about eleven or twelve, then thirteen in the epilogue.
- Ivo (they/them), grown; never "he" or "she", and never "the boy". Tin (he/him), thumb-sized spearman, same size as ever.
- Tomas (he/him), from the meadow bakery; once rang Nell's bell; hauled the wall stones in the goat cart. Not "the goat-keeper".
- Oda (she/her), very old, in the meadow, off the page. The Rust King (he/him), asleep in the meadow. Rivet (he/him), brings him biscuits.
- Captains: the Marsh Witch (she/her); the Lord of the Pines, Elleritha (he/him); the Bell Keeper (he/him); the Bronze Warden (she/her); the Battlemage King (he/him), a neighbour, never "the King" alone in a line where the Rust King could be meant.
- Antagonist (proposed): Hush (she/her), a scout of the far Horde.
- Names to avoid: anything close to Wend, Pim, Pell, Hal, Osric, Ada, Oda; the retired names in `tools/lore_check.py` (Wren, Harl, Osk, "Battlemage Gate", "the boy with the wheel").

**Places**
- Cogsworth Meadow: the Keeping Wheel, the bridge bell, the wall and gate, the pegboard. Three valleys from the Works (B4 p11).
- The Gear Works: a valley of mills, forge, granary and bell tower; floods more each year.
- The road (proposed final order): the Works → half a day → the first stop, a lantern post at the edge of the Wizards' Marsh → through the marsh → Bramley Cross (three roads, a well, a shut bakery; about day five) → the pines (Elleritha) → the Crossing (a wide brown river, an old grey bridge, a bell tower halfway) → the Bronze Hall (a round hall of 412 shields) → the high road and the pass (the sign "THE KEEP: THREE DAYS"; the whole kingdom below) → the ford at the foot of the Keep's hill → the Battlemage Keep on the highest hill.
- The Keep looks toward the mountains. The far Horde, and the Rust Throne, are over them (B1 ch 10). The Battlemage Keep is not the Rust Throne, and the long road is not Book 1's road.
- The Whistling Wood is Wend's home; the archers come from there. (Campaign 2's card puts it "past the mill" near the Works.)

**The Heart**
- Round and bronze, about as big as a barrel, in a nest of straw, wrapped in a blanket (B2 ch 1; B4 p11). It ticks; the wagon wheel's gear teeth click with it.
- It is kept by many hands, and checked every morning. It does not eat; the Works needs food, wood, gold and runes.
- The old rule, said the same way as Book 1: "Be good to the gears, and they will be good to you."

**Timeline**
- About twenty years after Book 1. The Heart left the meadow about a year after Book 1.
- The epilogue covers about a year and a half: autumn waves, winter, spring (Ada), summer (the cellar).
- Do not date Book 3; it is "years after".

**Things not to write**
- That nobody knows where the Horde comes from (they come over the mountains).
- That the Battlemage King is, serves, or is related to the Rust King.
- That the pegboard came to the Works.
- A second ring of gears, or the portals' origin (Book 3 keeps that).
- The name of whoever sent the scouts (Book 3's job; "the Marshal, over the mountains" at most).

---

## 5. Proposed edits to OVERARCHING.md (for the lead; this note does not edit it)

1. **The four books table:** rename Book 2 "The Long Road" (folder `book-2-the-gear-works`). In "What it adds", add "Hush, a far-Horde scout; Cogsworth's road-lights" after "the Horde comes in waves at the ford".
2. **Add a "Timeline" section:** Book 1 (year 0); the Heart leaves the meadow (about year 1); Book 2 (about year 20) and its epilogue (to about year 22); Book 3 (years later: Mara and Ivo grey, Tobin twenty-three). Note that Book 4's "about a year" (its bible's version 8 table) clashes with Books 2 and 3 and with its own page 12, and that Book 4 is the book to change.
3. **"What Book 1 owes the others", last line:** replace "The pegboard, the wall, and the rota, which become the Works' first answers" with "The wall, the gate and the rota, which become the Works' first answers. The pegboard stays in the meadow; at the Works the Heart turns the workshops, and the workshops make the fighters (Book 2, Book 4 page 11)." Make the same change to cause point 4 ("That is why the pegboard exists...").
4. **Open threads, the Battlemage King:** mark it settled. "He is a neighbour: the last keeper of the old kingdom's watch-keep on the highest hill, which once guarded the road down from the mountains. Not of the Horde. Book 2 chapter 10 says so; Book 3 keeps him as the Works' friend (Corra)."
5. **Open threads, the lanterns:** mark it owned and answered by Book 2. "They are Captain Cogsworth's road-lights, which wake when the Heart is near. They go out in one direction because a far-Horde scout (Hush) walks up the road ahead of the wagon snuffing them, as the scouts had the Ash Wizard put out the stars. The Witch keeps the ones she can save."
6. **Why the Horde attacks:** add a point between 3 and 4: "Book 2: a far-Horde scout, Hush, walks the long road ahead of the Heart's wagon. She darkens the road and turns each captain against the Works with a message in someone else's name. The first far wave meets the wagon at the ford below the Keep."
7. **Open threads, the Rust King's rest:** mark it settled. "When the Heart leaves the meadow, the King stays, asleep by the empty wheel; Rivet brings biscuits (Book 2 chapter 1). Years later Rivet carries him to the Rust Throne (Book 3 chapter 10), and Tobin brings him to the Keep (Book 3 epilogue)."
8. **The world, a geography line:** "The Works lies three valleys from the meadow. The long road runs from the Works through the Wizards' Marsh, Bramley Cross, the pines, the Crossing and the Bronze Hall, over a high pass, to the ford and the Battlemage Keep, which faces the mountains. The Rust Throne and the far Horde are over the mountains."
9. **Who sent the scouts:** add "Book 2 gives a title only ('the Marshal, over the mountains'); Book 3 names them."
10. **A "Cast across the books" note:** Tomas is from the meadow bakery (Book 1), a grown man with the stone cart and the goat cart (Books 2 and 4), and stays in the meadow; Wend is a girl (Book 1), captain of the archers at about thirty (Book 2), and leads the Hill Road (Book 3).
11. **Book 4 conflicts to list:** the Keeping Wheel at the Keep (page 212) needs a line saying when it was brought from the meadow; the gate opening "not long" after the Keep (page 22) clashes with Book 3's "years after book 2".

Outside OVERARCHING, for the lead to pass on: `lore/cast.md` disagrees with Book 2's live text and with this plan. The Battlemage King's want ("To burn the whole valley so no one can be called a keeper") should become "to be seen; a lonely neighbour who wants a crowd". The Lord of the Pines wants "his own name back", not his forest's. The Bell Keeper wants "someone to sing with", not "to ring the bell for the Horde". The Campaign 2 card for level 14 ("The ford is the Works' oldest crossing") could become "the ford below the Keep" once Book 2 is settled.

## Open decisions (with the recommendation)

- Tomas goes home after ch 1 (recommended) or travels as the baker (alternative, item 1).
- The antagonist's name and pronouns: Hush (she/her) recommended. The bones agent may rename, but must check Books 1 to 4 and `tools/lore_check.py`.
- How Hush ends: goes home over the mountains after the ford (recommended) or stays at the Works' gate (Book 1's thin captain did that, so it would repeat).
- Whether the first far-Horde wave comes in ch 10 (recommended, before the King's steps) or at the end of ch 9.
