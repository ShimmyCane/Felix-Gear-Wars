# Felix Gear Wars: version log

Newest first. The version number is `F.version` in `js/data.js`; the balance numbers are in `research/balance.md`.

## 0.26.0

- **Campaign 2 shows on the home screen.** Once campaign 1 is complete, the Gear Works is a card beside campaign 1. It used to sit under More, so it was easy to miss. Campaigns 3 and 4 show there too once they open; a locked campaign stays under More.
- **Campaign 2 has a copper look.** Its home card, map, story card, levels and results are copper, so it reads as a different version of the game. Campaigns 1 and 3 keep the colours of the culture you chose. The palette is `CAMP2` in `js/art.js`.
- **Play tracker.** For each person on this device: time by screen and by level (by day), level plays, wins, losses, quits and stars, button presses, and the settings picked. `tracker.html` (in ⚙️ Settings) shows it for 7 days, 30 days or all time, and copies or saves it as a file. Nothing is sent anywhere. The code is `js/tracker.js`.

## 0.25.0

- **The battle board moves.** `battle-board.html` has four ways to play with the children's drawing: their flower rules acted out, the drawing drawing itself, the whole board waking up, and a pad where their own lines wiggle, walk, spin or jump. The code is `js/battle_board.js`.

## 0.24.1

- **Each person has their own play timer.** Screen time (time used, plays, rests, added time, "end today" and the adult password) is kept for the person picked in "Who's playing?", not for the whole device. With nobody picked there is one shared timer. Head to head counts against the person picked. Timers start fresh on the day of this update.

## 0.24.0

- **No Start button.** The first thing the player does (place a gear or building, train, upgrade, merge) starts a 5 second count on the screen, then the first wave comes. In campaigns 2 and 3 the 30 second wait before the first wave is gone.
- **The ∞ button in campaign 2 spends for you.** It trains and upgrades until the resources run out: fighters first when you have few, the resource building you are short of when training is stuck, otherwise the buildings. ⚙️ has switches for unit buildings, resource buildings and training (on), and for buying new buildings (off). The rule is `autoSpend` in `js/sim.js`.
- **Head to head has a button**, under campaign 1 on the home page. It now counts toward screen time.
- **Fix: campaign 3 starts again.** Its page has no "coins on every tick" slider, and the start-up stopped there.

## 0.23.6

- **The battle board, checked against the game.** The crosses read as swords (not graves), the ✕ circles as blocked pegs, the stars as star levels. No rules changed.

## 0.23.5

- **The battle board.** A new page, `battle-board.html`, under ⚙️: the children's whiteboard drawing traced in code, their play talk, what the two seem to mean together, and ideas (a flower gear, a Queen of Death, a war cart). No rules changed.

## 0.23.4

- **"End today" for the add-time skill.** `/add-time everyone end` (or a name) stops play for the day on each signed-in device. A device that is playing gets a 2 minute countdown; one that isn't gets a "sorry, the game is done today" card at once. After that, the device says "Done for today" until tomorrow. Adding time later does not restart play.
## 0.23.3

- **Campaign 4 free play: animals never stand on a tree.** A seedling planted during a villager's walk could leave an animal on its square until the next step. The cleanup now runs at the end of each step too. The balance numbers are unchanged.

## 0.23.2

- **The player's name stays off the screen during play.** The "who is playing" chip is hidden while a level is on, so it never covers the merge button. It shows on the home, map and story pages again.

## 0.23.1

- **"End today" for the add-time skill, part 1 (SQL).** `fgw_time_grants` gets a `kind` column: `add` (1 to 120 minutes) or `end` (stops play for the day). Migration 005 is in `supabase/`, not applied yet.

## 0.23.0

- **Adult password (screen time).** A parent (Ying or Jimmy, role `parent` in the family roster) who is playing gets no limit for the day on that device. A kid (Felix or Athena) who types it gets 15 more minutes for the day, once; typing it again adds nothing.
- **Time for everyone or one person (`add-time` skill).** A grown-up adds minutes for today with `/add-time <who> <minutes>`, where who is `everyone` or a family member. Grants stack. They are stored in `fgw_time_grants` (Family database) and applied once on each device that is signed in, about once a minute.
- **The adult password and add-time grants stack on the new rules.** A grant adds to the day's total (weekdays) or to the next play or session. A play that is running gets the time at once.
- **Every merge bumps the version** (`F.version`, the `?v=` script strings and this log), so devices load the new code.

- **Screen time (per device).** Weekdays: 20 minutes of play a day, in up to 2 plays of 10 minutes, with a 15 minute rest between them. Weekends: up to 3 sessions a day, 15 minutes each, with a 15 minute rest between them. The timer sits in the top right, just left of "who is playing". A note comes up with two minutes left, and at the end a card sends Felix back to the map (the level is not lost). Levels start at ×2 during screen time (⚙️ Screen time sets it). The grown-up code lifts the limit for the day: set it once with `python3 -I tools/screen_code.py` (only a salted hash is in the repo). The rules are `F.SCREEN` in `js/data.js`; the timer is `js/screentime.js`. Campaigns 1 to 4 and books 2 and 3 all count. The game bar moved down to clear the chip row.
- **Head to head, a first test (`duel.html`).** Two players, one screen. Each in turn builds a pegboard, then the fight runs with both boards locked and small in the corners. It comes back to the pegboards every 2 minutes (1 to 10, on the start panel and under ⚙). Both players are offered the same gears in the same order. Each has 10 hearts: a fighter that crosses the far wall takes one, and at the end of each fight the weaker army's player loses 3. Specials, champions and the boss gear are left out. Campaign rules are unchanged.
- **Head to head, after the first try.** A speed button (×1, ×2, ×4, ×8). Coins for both players on every heart tick (⚙, 0 to 10, starts at 1). The field is twice as wide and scrolls (drag it, or use the strip at the bottom). Three towers on each side, and castles that also throw stones. A Merge all button on the pegboard screen. Catapults of level 2 and up aim at enemy catapults first, then archers and wizards, then the farthest fighter in range.
- **⚙ Coins on every tick** in the campaigns too (books 1 to 3), off unless the slider is moved.

## 0.22.0

- **Reader chip (top right).** Pick who is playing from the family roster. Each reader keeps their own progress on the device (`fgw.bundle.<member>`).
- **Progress syncs with the family database.** When signed in, each reader's game and lore progress is sent to `fgw_reader_progress`. The newer copy wins, as a whole record. Settings Sync also syncs progress and says so in words. Signed out, the game and lore work as before, with no network requests.
- **Home page: campaigns, then books.** Free-for-all is no longer on the home screen; campaign 1's Free-for-all sits on its map and opens when campaign 1 is complete. Locked books 1 to 3 are hidden until the book before them is read; draft mode still shows all. Book 4 is unchanged.
- **Settings:** the Campaign 4 link no longer overlaps its neighbours.
- **Free play (campaign 4):** animals stand on open ground near their trees, never on a tree. Hunters walk out with a bow.
- **Free play:** with 8 or more idle adults and wood or stone below 20, the AI sends one idle adult at a time to fell or quarry, once every workplace is staffed.
- **The market buys each material up to max(25, gold)**, so stock rises with gold.

## 0.21.0

- **All 54 champion moves are in the game.** A champion rolls one when it spawns. Level 1 rolls an A move (80 / 14 / 6% by rank); from level 2 it rolls a B move 50% of the time, then 60, 70, 80 and 90% at levels 3 to 6. B moves hit harder.
- Moves have effects: knock back, stun, burn, drain, heal, eat or swallow enemies, and the necromancer's claim of three. The move's name shows under the champion.
- Felix's blob no longer splits the moment it arrives: splitting is its A1 move.

## 0.20.0

- **Champions redrawn as jointed rigs** (`js/champ_art.js`): anticipation, strike, follow-through and recovery, with capes, tails, manes and wings that trail behind. Each has its own attack and its own special.
- A special now shows in the battle: chomp, rally, wheelie charge, dive, quake, rainbow, raising the dead, hammer smash, and the blob's burst.
- Dragon: chomp every 10 s swoops to the nearest enemy up to 220 ahead (at 70 it almost never happened), then triple fire for 6 s.
- Golem: a directional quake every 15 s; enemies are pushed back and knocked down where they stand.
- Wizards: pooled damage grows as the factorial of the team size (6x for three, 24x for four, capped).
- Champion viewer (`champions.html`): attack and special side by side.
- **Champions hit twice as hard and reach twice as far** (`F.CHAMP_BOOST`). Enemies and wave sizing are unchanged.
- Move picker (`moves.html`, `js/champ_moves.js`): three attack and three special ideas for each champion. The game does not play them yet.

## 0.19.9

- **Mushroom Queen (champion).** A big fighter in a red spotted mushroom cap. Basic attack: she throws mushrooms that burst on a crowd (area damage). From merge level 2 her mushroom sledgehammer smashes everyone beneath it every 6 seconds (`F.QUEEN`), and the enemies that can move are poisoned for 3 seconds: they cannot move or attack. Bosses are hit but not poisoned. She joins the boss gear's pool (`F.CHAMP_ORDER`).
- **Wizards teamwork.** Three or more wizards (mage, apprentice, battlemage) within 260 of each other charge one attack together (1.4 seconds), then unleash one chain of lightning (`F.WIZ`). It reaches 560 and jumps 240 between enemies, with 4 hits (plus 2 for each wizard beyond three, 12 at most). The team waits one full reload afterwards. A lone wizard still fires single shots.
- **Art:** the queen's drawing, the thrown mushroom, the chain of lightning (links flash one after another), the charging glow on wizards, and the poison spores over a paralysed fighter.

## 0.19.8

- **Campaign 2, notes of 6 Dec:**
  - **Endless rounds:** every round starts at speed ×1, and the next round starts by itself after five seconds. The star calls it sooner.
  - **Endless buildings:** output grows 1.25 times a level up to level 4, then 1.6 times a level (the high levels were too weak). The price is unchanged.
  - **Unit buildings:** each merge doubles the price (before, the resource buildings' curve).
  - **Base trickle:** each tick also gives one food, one wood and one rune, not only gold.
  - **Army cap:** the HUD shows the player's cap (twice the enemy's), and a gear's MAX label shows the same number.
  - **End screen:** coins earned are whole numbers.
- **Campaign 3, notes of 6 Dec:** a lane row above the unit tray. Pick the lane for the next unit (top, middle or bottom; the middle is the default, and the chosen lane is drawn brighter), then give that lane Attack or Defend. A fighter that comes out on a lane later follows its order.
- **Campaign 4:** version 0.3.16 (Settings, version log): fish is its own food, the market floor rises with gold, upgrades come first from a hundred people, no new huts or shacks from a hundred, homes cluster, and a clearer "needs" message.

## 0.19.7

- **Books have their own colour:** the home screen book cards and the Lore book tabs are a paler yellow (`--bookBtn` in `css/style.css`); the campaigns keep the gold.

## 0.19.6

- **Book 4 endings: a celebration and a trophy room.** Reaching an ending shows a celebration at the bottom of the page, and a trophy room lists every ending: reached endings first (with the number of choices it took), the rest faded with "? ? ?". Kept on this device.
- **Narrative notes:** story and narration notes from readers are in `research/lessons_narrative.md`.

## 0.19.5

- **Sync button:** the family sign-in has a **Sync** button (it replaces Check database). Sync sends the notes not yet in the family database and brings in the others.
- **Sync dots:** each note in the notes list has a dot in its upper right corner: **green** when it is in the family database, **orange** when it is not yet.

## 0.19.4

- **Books: draft-mode notes reach the family database** when you are signed in (they were kept on the device only).
- **Hook for notes:** a prompt hook reminds Claude to read the notes table by story, progression history, time, hearts and other comments (`.claude/hooks/notes_reminder.py`).

## 0.19.3

- **Books: the Settings button is a round gear**, centred in its circle, in the bottom right corner (as on the game's gear).

## 0.19.2

- **Books, book 4: the phone's back gesture goes back a page.** Each page of book 4 is now a history entry that keeps the reader's sheet and path, so back returns to the page before and its choices.
- **Books: the Settings button** stays in the bottom right corner (see 0.19.1).

## 0.19.1

- **Books: settings in the corner.** The Settings button sits in the bottom right corner, with the play button above it (as on the game's gear).
- **Books: the settings drawer** now has the family sign-in (sign in, check the database, sign out), the notes list (save, copy, open or all, done) and the version log (the app version and each book's version).
- **Notes sync:** the notes list re-reads the shared store before each change, so draft notes from the Books pages and game notes stay together.

## 0.19.0

- **Home screen.** The game opens on a home screen with campaigns and books.
  - **Campaigns:** Campaign 1 is shown; **More** shows campaigns 2, 3 and 4 under it. Each one opens its own campaign map (campaigns 3 and 4 open their own pages). Campaign 2 is locked until campaign 1 is complete, 3 until 2, 4 until 3.
  - **Books:** Books 1 to 4 are listed. Books 2 to 4 are locked until the book before is read in the Lore (the Lore saves which books are open). Book 4 is the choose-your-own-adventure: its button opens the Lore at book 4, where the character is made first.
  - **Draft mode** (⚙️ Settings, top of "Levels and books", default Off): On opens every campaign and every book, for testing and drafts. It replaces the old Preview switch.
- **Lore scrolling fixed.** The Lore page could not scroll because the shared stylesheet locked the page root; the root now scrolls on the Lore page.
- **Lore reading and scrolling:** while the narration plays, scrolling moves the page and leaves the audio alone, and the highlight follows the narration. Paused, a scroll moves the resume point to the paragraph nearest the top of the page; Play starts there.
- **Lore "Draft mode" is now "Page ratings"** (the page-rating switch), so the name no longer clashes with the game's Draft mode.

## 0.18.2

- **Book 4: characters and balance.**
  - **Making a character:** you begin by spending 10 points on the six stats (0 to 5 in each; spread them, focus them, or press
    "Surprise me").
  - **What a choice gives:** every ordinary choice now gives 1 or 2 points, and many give a thing to carry (some take one away). Some
    things count towards a need: a spear in your pack is one more point of spear.
  - **Hidden numbers:** outside draft mode, the sheet and the stat requirements are hidden, and a road your sheet does not allow simply
    isn't shown. Draft mode shows the sheet, and greys out the roads you can't take yet with what they need.
  - **Testing:** the audit walks from four sample characters (even, fighter, scholar, rogue) in parallel; simulated readers build their
    own characters. Targets are 1 to 2 points per choice, a thing carried on about half of the choices, and about 25 for the six stats
    added up at the end of a life (for the readers who build most). The map's reader panel uses the same 10-point character.

- **Read as a reader, in the storyline map** (`planning/tree.html`):
  - choose your starting stats, or nudge them at random, then read page by page; each choice changes your sheet, and only the choices
    your sheet allows are shown;
  - beside your sheet are the expected stats for that page: the average and usual range of simulated readers, who now start with
    slightly randomized stats (`start_jitter`);
  - clicking any page shows the same expected stats.

- **A status for every book 4 page:** blank, sketch, outline, draft, polished. 50 pages are polished, 56 are drafts and 79 are sketches.
  - **On the Lore page:** each status but polished shows a badge.
  - **In the map (`tree.html`):** a "Colour by status" switch, a border style for each status, a pages-by-status chart, and a Flags tab.
  - **In the diagrams:** a new status diagram, `planning/schematics/book-4-status.svg`.
  - A choice to a page that doesn't exist yet makes a blank page: a road planned but not written.
- **Editing the story with a tool:** `cyoa.py insert | cull | retarget | status | flags | done`, wrapped for book 4 as
  `lore_cyoa.py edit ...` and `lore_cyoa.py sync`. Each edit rewrites the tree, gives a new page the next free number (retired numbers
  are refused), keeps the page files in line, and records creative flags for what a writer must look at.
- **`SKILLS_SCHEMATIC.md`:** every skill and tool built for this repo, what each runs and what it makes, with diagrams. The `write`
  skill now covers book 4's workflow; there are new lessons in `tools/cyoa/LESSONS.md` and `research/lessons_opus.md`.

- **Book 4 on the Lore page is now the framework tree** (published v004, 185 pages).
  - **The written pages:** the 50 written pages are re-fitted to their new choices. 56 more are written in full: the stubs that
    simulated readers reach most, plus five life endings, about 15,000 words. So 106 pages are written.
  - **Stubs:** 79 are short drafts of a few sentences, shown with a "Draft page" badge, so the whole story can be followed and rated
    in draft mode.
  - **Changes to the tree:** 30 new stubs, among them Act 4's first early ends, setbacks that don't end the story, and returning
    characters. 5 pages with fake choices were culled; their numbers are retired.
  - **Review:** `reviews/v3-review.md` covers every written page against the new tree and every fix.
  - **Fixed on the Lore page:** pages are found by number, not position (book 4's numbers have gaps), and the new ending kinds
    (`end:life` and so on) show their "go back" and "start again" buttons.
- **`tools/cyoa`: the walker tracks only what matters.** On each page it keeps only the parts of the sheet that a later choice reads.
  The results are the same; at 185 pages it explores a fraction of the sheets, where the full walk ran out of memory.

- **Draft mode on the Lore page** (on by default; turn it off in ⚙️ Settings). At the very bottom of every chapter and every book 4 page:
  - rate it from 1 to 5 stars, write a quick note, and Save;
  - your earlier notes on that page are listed under it, and your rating is remembered;
  - notes go into the game's notes (`fgw.notes`, the same format as ⚙️ notes in the game), labelled with the book, page and version,
    and are sent to the family database the next time the game is opened while signed in. No database change: the rating is part
    of the note's text.

- **Book 4's framework (version 2)** in `lore/books/book-4-the-newcomer/planning/`. It is 160 pages: the 50 written pages and 110 stubs,
  each with a title, a one-line plot and choices. There are 45 endings (16 lives, 12 early, 10 traps, 7 small lives). The longest road
  is 21 choice pages, and choices are 2 on 78% of pages. `targets.md` has the agreed targets, `roads.md` the plot of every trade's road,
  and `tree.md` the pages.
- **`tools/cyoa/`, portable choose-your-own-adventure tools** (no packages; copy the folder into any repo):
  - `cyoa.py build | audit | sim | json | md | html | new`;
  - the engine `cyoa_lib.py`: load a markdown or JSON plan, the reader's sheet, every road, a wording rubric that predicts which choice
    readers take, simulated readers, the audit, the layout;
  - `cyoa_html.py` writes an interactive map from `book.json` and `analysis.json`: the tree (click, search, heat map, zoom), charts,
    endings and audit, working from `file://`;
  - `LESSONS.md` holds 23 lessons for writing one.

  - **road codes:** every road has a name. Letters stand for the eras of the life, with two digits for each choice made in that era; a bare letter is an era slept through (`A0302B04C0103D02EF10...`). The codes are decoded by `cyoa.py road`, listed by `cyoa.py roads`, and highlighted in the map when you paste one in. Book 4 has ten eras.

  `python3 -I tools/lore_cyoa.py tree` builds book 4's JSON, HTML and report. The diagrams `book-4-tree.svg` and `book-4-charts.svg`
  are drawn from the same JSON.
- **Book 4, The Newcomer, is written and published** (v001): a choose-your-own-adventure of fifty pages, every page a decision,
  15,463 words. You arrive in the meadow knowing nothing and live a whole life through books 1 to 3: four acts, four knots, twelve endings
  (eight lives, four early ends). What you choose adds to a hidden sheet (stats, skills, coins, things carried, trust, good and evil,
  law and chaos), and the sheet opens or shuts the roads ahead; no dice. Told in the second person, present tense.
  - **The Lore page reads it:** each page ends in choice buttons; a road you cannot take is greyed with what it needs; "Your sheet"
    shows the numbers in words; an ending offers "go back to the last knot" or "start a new life". Kept on the device.
  - **`tools/lore_cyoa.py`** walks every reader through the plan and the pages: no page unreachable, no choice untakeable, nobody
    stranded at a knot with only an early end, the written pages match the plan. `lore.py test 4` runs it.
  - **The page tree** replaces the lanes diagram (`planning/schematics/book-4-d.svg`): every page a box, every choice an arrow.
  - **Narration ready to record:** a voice for every speaker (`tools/lore_voices.json`, book 4: returning voices kept), speaker fixes
    in `lore/books/book-4-the-newcomer/speakers.json`, present-tense "says" understood by the narration tool, "Page N" read as the title.
    Not recorded yet.
  - The publishing, page-data, continuity and test tools all know book 4. Fixed on the Lore page: the chapter buttons now change when
    you switch books.

- **The `write` skill** (`.claude/skills/write/SKILL.md`). It covers writing for the lore with its narration and tests, from the lessons in `research/lessons_opus.md`: find the newest plan; outline first and show it; draft so the narrator gets it right; review; publish; add an epilogue if needed; narration (cast, speakers, a sample recording); test; follow every file that draws the story; finish.
- **`tools/write_check.py`** (`python3 -I tools/lore.py test N --page`) tests a book end to end. It fails on:
  - continuity errors;
  - a line with no speaker;
  - stale Lore page data;
  - a recording that no longer fits its text;
  - a chapter that will not load at phone width.

  It warns on guessed speakers, lengths, repeated formulas, gaps in the game table and a missing epilogue. All three books pass.

- **Book 4: three outline drafts for review** (`lore/books/book-4-the-newcomer/outline-drafts/`): A, The Long Life (one life across Campaigns One to Four); B, Four Lives (four short lives, one per campaign, linked by things left behind); C, The Town Desk (the new keeper of the settled town, solving its problems through other people's memories). Each has a branch-and-knot map drawn from the outline (`planning/schematics/book-4-a.svg`, `-b`, `-c`).
- **Book 4: Option D chosen** (`outline-d-one-life-many-trades.md`). It builds on A:
  - one life, many trades, with skills that cross over;
  - a character sheet (body, mind, skills, inventory, wealth, trust) that opens and shuts doors;
  - two-axis alignment;
  - ten paths to the end and twenty branches that end, loop back or switch path;
  - a tracking plan so new branches grow where readers go.

  The diagram is drawn as lanes (`planning/schematics/book-4-d.svg`).

## 0.18.1

- **An epilogue for each of books 1 to 3** (chapter 11 of each; each book is now published as v003). The games do things the books never
  showed, so each epilogue shows what its campaign adds, and leads into the next book:
  - Book 1, *The Wall and the Wheel*, bridges to Campaign 1. Waves come to the wall, and Oda shows Ivo the pegboard, where every gear makes a fighter. It covers gear prices, merging, the special gears, the champion, the travellers from eight lands, the monks and the shield casters. A stranger who asks questions arrives (book 4's newcomer), and the Works asks for the Heart.
  - Book 2, *The New Works*, bridges to Campaign 2. It covers Pim's first year building the Works at the Keep: food first, the four stores, buildings that train fighters, upgrades and terrain. The Horde comes out of nowhere at the ford. Ada arrives, and the ring of gears is found in the new cellar.
  - Book 3, *The Roads Stay Open*, bridges to Campaign 3 and then Campaign 4. The lanes stay busy after the truce: the castle sends a hero, the buildings are already up, and flanking is taught as a promise. Then the war becomes a valley. Lisk finds a portal that ticks in time with the Heart, and Teodor's missing story hands over to book 4: "It could be yours."
- **The Lore page handles an epilogue.** It shows as an "Epilogue" button after chapter 10, and chapter 10's Next leads to it. A book still opens when the ten chapters before it are read, so the new epilogues lock nobody out.
- **The tools handle an epilogue too.** `publish_lore.py` and `make_lore.py` find the chapters on disk, and the narrator reads the title as "Epilogue. ...".
- **Series outline** (`lore/outline.md`) has the four-book shape: a child meets the world; a keeper grows into the job; into the Horde's own land; one newcomer's own story.

## 0.18.0

- **Story fixes, books 1 and 2** (published as v002 of each; v001 is archived):
  - Book 1: the King was the Heart's first keeper and Captain Cogsworth its maker; Oda's first-chapter line now matches the notebook; Pocket's claim and the Pike Lord's count add up; Ivo is never called a boy; each chapter's last line points at the right next captain; night scenes stay at night; Fogblade's little gear fits beside the copper one at the end; Clatter's three prizes are given out; Ivo gives the Wall their own blanket; fewer "nobody has ever" lines; Nell's fear of the dark is set up before the tower.
  - Book 2: Sela and Brother Anselm travel with the wagon; Hesper gave Mara the key before the start; why the Heart moves (the valley floods, so the Works moves to the Keep, which becomes home); the goats come all the way; the night forge is at Bramley Cross; Wend and the Whistle Thief remember making up in book 1; Mara's question mark asks whether the Keep will be home; Sela sleeps before the last two knights; less game talk.
- **Book 3 plan fixes:** the squad is six plus Tobin; Osk is they/them throughout; Tobin takes the whistle from Pell in chapter 1 and gives it back in chapter 10; the missing plants are in the beats; the last gate is the Rust Gate (the Keep is home now); the Rust King has a new turn; Captain Ring brings her own bell; the archer Wren is now Ada, the girl at the well in book 2 (Wend and Wren sounded alike).
- **Cast and outline** (`lore/cast.md`, `lore/outline.md`) match the books.
- **Story cards:** the Whistle Thief, Fogblade, Captain Clatter, the Bronze Warden, Frostmane Vell and the Iron Captain have the right pronouns; the Battlemage Keep is in one place; book 3's bosses have their names (`F.B3_BOSS`); campaign 3 chapter 8 is "The Rust Gate".
- **Narration:**
  - British English for the narrator (it was set to American).
  - A voice for every character (`tools/lore_voices.json`); the speaker of each line is worked out from the text, with fixes in `lore/books/<book>/speakers.json`.
  - The chapter title is read.
  - Longer pauses at scene breaks and before the last paragraph.
  - Each book has its own pace.
  - Names are respelled for the voice.
  - Every piece is levelled to the same loudness.
  - A chapter is re-recorded when its cast or settings change, not only its text.
  - Shared code in `tools/voice_lib.py`.
- **Lore page:**
  - Follows along exactly, using each chapter's timing file.
  - Plays synthesized story sounds (tick, bell, clap and more) where the text has them.
  - Has quiet music that lifts in the long pauses, and shows *italics*.
  - Music and sounds can each be switched off in ⚙️ Settings.
- **New checks:** `tools/lore_check.py` (pronouns on cards and plan lines, retired names, unpublished drafts, speaker fixes that no longer match; warnings for repeated phrases, night/day mix-ups and guessed speakers) and `tools/audio_status.py` (which chapters and cards need recording again). Lessons from this work: `research/lessons_opus.md`.
- **One command for the chapter books:** `tools/lore.py` (check, publish, voices, record, status), with a diagram of the workflow before and after (`planning/schematics/lore-workflow.svg`). Book 3 is known to the publish and Lore-page tools.
- **Book 3 is The Gate War** (published v002; v001, an earlier captain-a-chapter version, is archived):
  - It follows the later planning (outline draft C, the tactics research, the world bible), as outline draft D, approved with changes.
  - Each of the ten chapters is a Campaign 3 chapter, with its boss and its new units.
  - A gate in the Keep's cellar carries four squads a turn at first. Three armies take three roads: Tobin on the Ash Road, Dunya on the Reed Road, and Wend on the Hill Road.
  - The army grows and shrinks. Allies are found, mercenaries are hired, and green trainees come through new portals. People leave too: hurt, settling down, unpaid, or on their own quests.
  - Mostly old characters, given an update: Captain Rivet, Pocket, Captain Clatter, Fogblade, the Ash Wizard, the Bell Keeper, the Whistle Thief, the Bronze Warden.
  - New characters: Bea, a trainee, and Corra, a battlemage.
  - The plan was reviewed first (`reviews/plan-review.md`), then the chapters (`reviews/book-review.md`).
  - Speaker fixes and voices are ready for narration.
  - The fifty Campaign 3 story cards and the chapter titles are rewritten to match.
  - The world bible and the animated world map (`planning/world/`) follow the book. The map now counts days, not months, the Keep is home again, and the health check passes 220 of 220.
  - The book 3 diagram is drawn from the new arc.
- Recorded so far with the new narration: book 1 chapter 1 (a sample). Everything else, and the story cards, need `tools/make_lore_voice.py` and `tools/make_voice.py` run again.

## 0.17.0

- **Campaign 3 has its own page** (`campaign3.html`). It shows only the Lanes levels, with a link back to the main page. The main page links to it once campaign 2 is complete. Progress is shared, so the unlock rule is the same on both pages.
- The locked note now names campaigns, not books.

## 0.16.0

- **Book 2 is written** (The Long Road, for second to fifth grade): ten chapters, each drafted, reviewed twice, and finalised (`lore/books/book-2-the-gear-works/drafts/chapter-NN-draft-3.md`). Reviews are in `reviews/`, and a book-level consistency review is in `reviews/book-review.md`. Secondary arcs: Dov, Hesper, Sela, Pim, Tam, Wend, the Whistle Thief, Brother Anselm, the Bell Keeper, the Warden, the Lord of the Pines, the Marsh Witch and the Battlemage King.
- **Each chapter echoes a part of the game** (the four stores, marsh mud, runes, the market, the queue of six, pines, the church, bronze shield casters, the battlemage).
- **Books unlock in order.** In the game, book 2 shows after book 1's last level is beaten and book 3 after book 2's. On the Lore page, book 2 shows after every chapter of book 1 has been read. Preview (for testing) is off by default and opens everything.
- **Lore page** now holds two books: `lore.html#1-3` is book 1 chapter 3, `lore.html#2-3` is book 2 chapter 3.
- **Narration:** `tools/make_lore_voice.py --book 2` records book 2 from its finals. `tools/make_lore.py` builds the page data for both books.

## 0.15.0

- **Lore page** (`lore.html`, linked from the home page). The Keeper of the Wheel, read one chapter at a time with previous and next, a chapter row, `#3`-style links, and narration for each chapter.
- **Book 1 chapters 1 to 10** are drafted (draft 2 marked up, draft 3 clean) under `lore/books/book-1-the-waking-heart/drafts/`, and narrated (`audio/lore/`).
- **Book 2:** five outline drafts (`outline-drafts/`) and a narrative schematic for each (`schematics/`).
- **Book 3:** unchanged in draft form.
- Tools: `tools/make_lore_voice.py` (narration), `tools/make_lore.py` (page data), `tools/make_schematics.py` (schematics).

## 0.14.0

- **Book 3 has no building plots for the player.** The lanes come with their buildings already up: four resource buildings (two farms, two sawmills, a mine and a market) and up to eight unit buildings whose units are unlocked in that chapter. The castle plot stays empty. You train from the buildings and upgrade them with gold and wood; you no longer place buildings or refresh a tray. (`F.b3Prebuilt`, `F.B3_RES_BUILDINGS`, `F.B3_UNIT_PLOTS` in `js/data.js`.)
- **Book 3 tuning for the prebuilt set.** Output of its resource buildings is 1.6 times the book 2 rate (`F.B3_RES_RATE`), and the wave sizing counts each unit building at half its power (`F.B3_PREBUILT_POWER`), because they are all up from the start. Without these, the bot starved for food and the waves were sized to a full board. The bot never flanks, so its book 3 numbers are a floor, not a measure of a player who flanks.
- **Cards for every level of books 2 and 3.** Books 2 and 3 had generic text; each of their 125 levels now has its own cap, short and story card (`F.B2_STORIES`, `F.B3_STORIES`), with the squad and the Gear Works voice from `lore/`.
- **Book 3 trains from unit pictures.** The chapter's units show as pictures above the order buttons. A tap queues one at the prebuilt building with the shortest queue; the number in the corner counts how many are waiting.
- **Training line** in books 2 and 3 sits under the army line instead of on top of it.
- **Chapter books** (`lore/books/`): for each book, a bible (characters, places, history, rules), a beat sheet with tension, pace, plants, payoffs and director's notes (borrowed from the Voice repo), and chapter 1 as a sample.
- **Book 1 cards are unchanged.** They were checked against the expanded levels and match the mechanics.
- **Narration** records the book 2 and book 3 cards too (`tools/make_voice.py` now reads them).
- **Lore folder** (`lore/`): outline and two drafts for review. Nothing is wired into the game yet.

## 0.13.0

- **Notes from the in-game review are built** (the open notes in `fgw_notes`):
  - **The shuriken no longer hits enemy fortresses or towers.**
  - **Campaign enemies have the same army limit as yours** (the sum of their unit caps), and the top of the screen shows `Army n/cap · Horde n/cap`.
  - **Endless books: a queen's hall and more buildings.** The tray offers the buildings still missing (each resource building once, each unit building once). When every unit building is up, a queen's hall (trains the elite twice as fast) and extra copies of unit buildings come up. Endless unit buildings keep upgrading past level 3. Endless resource buildings grow more slowly (1.25 times a level, the price 1.4 times).
  - **The Horde climbs over the first 30 endless waves** instead of starting at full strength.
  - **Battlefield pan buttons** either side of the minimap. The minimap and the pan now work in books 2 and 3 (they were blocked by the building drag).
  - **Mage rain on catapults.** A mage's fireball can rain on an enemy catapult within 600 (past the catapult's 560), at a cost of 35% of the mage's health.
  - **Play-time break.** After 10 minutes of play the next level is tougher (enemy health and attack 1.4 times). Losing a tougher level starts a 15 minute break on the story screen.
- Checked, no change needed: fighters stall rather than block other gears (the bot never passes the army cap); heart ticks, base gold trickle and kill rewards by level behave as the notes asked.
- **Not changed:** book 2 chapter difficulty (the bot still flags chapters 3 and 10 as hard and 6, 9, 14 and 15 as easy, as before). This needs a play-test pass, not a bot re-tune.

## 0.12.0

- **Book 3 allies have 2.5 times their hit points**, so they last through a wave. (A test at 4 and 6 times gave no more gain: the armies are still limited by how many units the buildings make.)
- **The castle is always plot 1 in book 3.** Nothing is built there. The castle sends a hero every 90, 150 or 240 seconds (easy, medium, hard).
- **Hero.** Tough (1,200 hit points) and it guards the castle until you give an order. Attack sends every ally forward. Defend brings them back to the castle. Lane up and Lane down move the hero a lane. Allies in the hero's lane and within 360 fight at 1.2 times attack and defence.
- **Book 3 battle uses book 1's side view.** The three lanes show as dashed lines, and units stand at their lane's depth. Tap targets follow the drawing.
- **Book 2 and 3 unit buildings show book 1's gear art** on their plots.
- **Resource buildings upgrade without a cap.** Each level multiplies output by 1.4 (level 5 gives 3.8 times, level 10 gives 21 times). The upgrade price grows by 1.25 per level, so the economy keeps up with harder enemies. Unit buildings still stop at level 3.
- Book 2 and 3 press numbers re-tuned for the upgrade economy.

## 0.11.0

- **Units cost four things in books 2 and 3.** Each unit takes food, wood, gold and runes to train (the table is `F.TRAIN` in `js/data.js`). Ranged units lean on wood, magic units on runes, the rest on gold. The training popup shows every cost, and a short one shows in red.
- **Six units can queue in a building** (was three). The popup shows how many are waiting.
- **Fixed: some units took 55 seconds to train.** Units added after book 1 were missing from the tier list, so they fell back to the slowest time. Every unit now has its own time.
- **Headless balance report.** `python3 tools/balance_report.py` runs the book bot on every level of books 2 and 3 and prints a line per chapter (win rate, boss win rate, leaks, and a flag when a chapter is outside the band). `--book`, `--mode`, `--runs` and `--chapters` choose what runs.
- Press numbers re-tuned for the new costs (`tools/balance_tune.js`); the bot has since changed, so book 2 is due another re-tune.
- **Each book has its own training table** (`F.TRAIN_BOOK`). `tools/balance_book2.py` and `tools/balance_book3.py` price each book from its units' power and role, play every level with the bot, and report the army, idle buildings and leftover stock per chapter. `--write` saves the table.
- **The bot builds one of each resource first, buys upgrades for resource buildings, and reports army and stock** (`node tools/bot2.js json`).

## 0.10.0

- **Books 2 and 3 have five levels per chapter.** The boss is on level 5. Beating a level opens the next one, as before.
- **More plots.** Book 2 has twelve plots (a 6 by 2 grid): enough for the five unit buildings, the four resource buildings and three spare. Book 3 has fifteen (five per lane): enough for its eight unit buildings, four resource buildings and three spare.
- **Kills pay more at higher levels** (books 2 and 3). A level-2 kill pays 1.5 times, level 6 pays 3.5 times.
- **Base gold trickle** (books 2 and 3). One coin every eight seconds, even between waves. A new slider in the settings (log scale, half a second to one minute) sets the time, for testing.
- **Five level buttons fit on a phone.** The fifth (boss) button of each book 2 and 3 chapter ran off the card.
- **Notes name the book 2 and 3 chapters** (they read "undefined" before).
- Book 2 and 3 press numbers re-tuned for five levels (`tools/balance_tune.js`, `BOOK=2` or `BOOK=3`).

## 0.9.1

- **Books 2 and 3 are easy to find.** The settings open with a Levels and books panel: Book 2 and Book 3 buttons jump straight to their levels. The map has Book 1, 2 and 3 tabs at the top. A Preview switch (on by default) opens every level of books 2 and 3; Locked makes them wait for the book before.
- **The coin cheat grows with prices.** It adds about the price of one new gear or building (at least 25) instead of a flat 25.
- Script files carry the version in their address, so a browser cannot keep an old copy.

## 0.9.0

- **Book 3 is map first.** The battlefield fills the screen. Building is behind a Build button. Tap a unit to select it, then choose Move (tap the map; the lane follows the tap), Attach (tap a friendly unit to follow and fight beside it), Hide (retreat behind the castle, where enemies cannot target the unit) or Clear. Units without orders fight on their own.
- Book 3 press values re-tuned for the five new characters.

## 0.8.0

- **Book 3 introduces five new characters:** the freezer (slows the nearest three enemies in its lanes every five seconds; from level three it chooses the most dangerous), the summoner (summons a stoneguard every ten seconds, two at a time), the stoneguard (a defensive creature that keeps summoning after its summoner falls; at level four or more it traps the enemies near it when it falls), the builder (places spike walls ahead in its lane), and the flanker (flanks again after 1.5 seconds). Three new buildings: foundry, ice house, shrine.
- **Endless play for each book.** Book 2 and book 3 have an endless mode with every unit of the book. The best wave is kept per book.

## 0.7.0

- **Book 2: The Gear Works.** Fifteen chapters, one new unit each (nine units by chapter 9, twelve by chapter 12, fifteen by 15). Five unit buildings (barracks, archery workshop, wizards tower, stables, church) train up to three units each from food over a timer. Resource buildings (farm, sawmill, mine, market) upgrade to level 3. No pegboard: buildings go on six plots. Terrain per chapter: trees halve missile damage, marsh slows, hills slow melee and boost ranged damage. Opens after book 1 chapter 10.
- **Book 3: The Lanes.** Ten chapters seen from above, in three lanes. Nine plots, one per lane slot. Fighters can flank into the next lane (6 second cooldown). Opens after book 2 chapter 15.
- Book 2 and 3 have their own press numbers (`tools/balance_tune.js` with `BOOK=2` or `BOOK=3`), and `tools/bot2.js` plays them.

## 0.6.0

- **At most eight champions on the map** for the player. The crown gear waits while you have eight.
- **Settings slider** for the champion limit (1 to 8, default 8).

## 0.5.0

- **Multipliers cost four times as much.** The 1X, 2X, 4X and 8X prices are now 60, 160, 440 and 1,200 (were 15, 40, 110 and 300).
- **4X and 8X are a tenth as strong down the chain.** Every gear after a 4X or 8X runs 1.3 times faster (or 1.7 times for 8X), not 4 or 8 times.
- **1X and 2X only reach their neighbours.** A 2X doubles the gears right next to it, and does not pass the boost on. A 1X has no effect (its value is 1).
- **Loops no longer compound.** Boosts flow outward from the heart, so a loop of gears around a multiplier counts its boost once.

## 0.4.0

- **The shop matches your money.** Each gear is offered at the highest level (up to 4) whose price is at most a tenth of your coins, so a bigger bank does not mean a lot of merging. The tray shows the level pips.
- **Free-for-all waves climb to a real challenge.** A wave's value is a share of your army's value, climbing over 25 waves to 1x (easy), 2x (medium) or 3x (hard). The enemy army can be 1x, 2x or 3x the size of yours.
- **Free-for-all army limit.** 25 by default, with a settings slider up to 50.
- **Champions.** The crown gear now picks its champion from all of them, most often the most valuable. Beyond five champions in your army it turns 5 turns slower for each extra champion, up to 100 turns.

## 0.3.0

From the notes in the family notes table (versions 0.1.0 and 0.2.0).

- **The heart ticks.** Gears fill in whole ticks, only when the heart ticks, and the heart and gears snap a quarter turn each time (they no longer turn continuously).
- **Army size is clear.** The HUD shows the army cap for the level (the caps of its kinds added up, 5 in chapter 1), and a gear whose kind is at its cap shows `MAX n`.
- **Opponents have the same limit.** Each kind of enemy is capped like each kind of fighter (bosses and champions are exempt).
- **Re-tuned difficulty** for easy, medium and hard, since the caps and ticks change the balance.

## 0.2.0

Book 1 grows and gets harder. Changes since 0.1.0, grouped by pull request.

- **PR #1: review notes.** Multipliers join the tray by chapter (1X, 2X, 4X) and cost more. Chains cap at 8x and gears fed above 2x need more ticks per unit. Splash hits the nearest five soldiers in full and spreads the rest. Castles have archers only before chapter 2. Enemy gears train up the fun curve. Refresh costs 5 coins plus 5 per five gears. The fun curve is hidden until switched on.
- **PR #2: speed, merging, pegs, levels.** Speed steps 0.5x to 8x (drawn every 0.1 s from 4x). Auto-merge button in the top right. Blocked pegs cost more each time to clear. Level 5 (a star) and level 6 (a crown, a boss-sized fighter). Unit caps from 5 to 50 by tier. Monk and shield caster.
- **PR #3: positioning.** Level 2 fighters wait for their group. Level 4 fighters fall back when badly hurt. Level 5 fighters heal out of battle. Endless levels get more coins.
- **PR #4: champions.** The boss gear turns 20 times per boss turn (was 100). Champions have 2.5 times the health and regenerate. Necromancer raises fallen enemies. Blob splits into ten bits and reforms after five kills.
- **PR #5: book 2 plan.** `research/book2.md`. Nothing built.
- **Chapters 9 and 10.** The monk and the shield caster each get a chapter.
- **Single-use moves** from merge level 3 for every unit. Knights crash for 3x and dodge stones. Crown gears fill faster on harder modes. After chapter 10: endless chapters with every unit.
- **Difficulty.** Medium and hard are tuned against the bot (`tools/balance_tune.js`). Hard reaches the press ceiling and wins about 42% of bot games against a 35% target.

## 0.1.0

The first version: book 1 chapters 1 to 8, with the easy mode, the gear board, the fun curve and the narrated story cards.
