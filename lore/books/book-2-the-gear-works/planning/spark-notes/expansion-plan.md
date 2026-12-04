# Book 2, The Long Road: the expansion plan (phase 4, agent F)

The brief for the two writers who grow `planning/revision-1/` into full scenes in `planning/revision-2/`. **G1 writes chapters 1 to 6, G2 writes chapters 7 to 11**, at the same time. Read this whole page and the brief's "Rules for every agent" before you start. Section 8 is the contract: anything in it must be word-for-word the same in both halves.

Sources: `planning/brief.md`, `spark-notes/revision-1-notes.md`, `bones.md`, `mara-hero-journey.md`, `book-2-spark-notes.md`, the eleven revision-1 chapters (read twice), the live text in `published/current/`, and `word-schedule.json`. Two later instructions from the author are folded in: **trading** (section 3b) and **a longer book** (the final length is now about 9,000, so this pass goes to about 10,500).

---

## 0. Targets

| Ch | Title (keep) | Rev-1 | Rev-2 target | Range |
|---|---|---|---|---|
| 1 | The Wagon Leaves the Valley | 563 | 950 | 800–1,100 |
| 2 | The Lantern at the First Stop | 513 | 870 | 800–1,100 |
| 3 | The Marsh Witch | 463 | 820 | 800–1,100 |
| 4 | The Granary on Wheels | 533 | 1,050 | 800–1,100 |
| 5 | The Forge at Night | 504 | 950 | 800–1,100 |
| 6 | The Wrong Road | 450 | 880 | 800–1,100 |
| 7 | Singing in the Dark | 540 | 980 | 800–1,100 |
| 8 | The Bronze Warden Counts | 494 | 1,000 | 800–1,100 |
| 9 | The Keeper's Choice | 548 | 950 | 800–1,100 |
| 10 | The Ford and the Keep | 707 | 1,200 | 900–1,400 |
| 11 | Epilogue: The New Works | 653 | 950 | 800–1,200 |
| | **Total** | **5,968** | **about 10,600** | about 10,500 |

G1's half comes to about 5,520, G2's to about 5,080. A writer may go over a target if a scene needs it (the brief allows this pass to run long); phase 5 cuts hard. Do not go under a range.

Check with (from the book folder):

```
python3 -I tools/review_book1.py --book 2 --dir planning/revision-2
node tools/review_book1.js --book 2 --dir planning/revision-2     # must match
python3 -I tools/lore_check.py
```

---

## 1. What "full scenes" means for this book

Revision-1 is a good skeleton that often tells. "Then they sang." "She said sorry to each of them, one at a time." "The trader drove on." "Juno roped the cracked spoke." Each of those is a scene in a sentence. Revision-2 opens them.

1. **On the page, not in summary.** If a moment changes someone, we see it: the hands, the words, the pause, the reply. Summary is for travel and time ("By the fourth evening the marsh was behind them") and for nothing that matters. Test: if a sentence reports that someone felt or decided something, ask whether the reader could have *watched* it instead.
2. **Each chapter has one want, and it is visible.** The want is in section 2 for every chapter. Someone wants something in the first third, we see them reach for it, and we see what it costs. Make the want something a child can point at (a light kept, nine sacks kept, a band done by dawn, a day made up).
3. **The goals are discovered, not explained.** The seven learning goals (brief) and the trade lesson reach the reader only when a character needs them right then. The test from bones 5.9 still rules: if the line were cut, would someone in the scene choose differently? If not, cut it. A character may say a rule once, in their own words, to make a choice. The narrator never lists rules. Best of all, a character *works it out*: Mara joins Juno's dots; Mara reads Bramley's broken chain like a column of numbers; Mara sees what two sacks of charcoal are worth at the Hall.
4. **Growth is mostly dialogue and action.** Where a beat grows, grow the exchange (two or three more lines between two people) and the action (what the hands do), not the description. One sharp picture per scene is plenty: the water line, the peeling B, the pot-shaped hall.
5. **Mara is in every chapter, doing something.** The live text lost her for four chapters (5 to 8). Revision-1 brought her back. Revision-2 must not lose her again while growing Sela, Wend, the Thief and the Warden.
6. **Voice.** Short sentences for reading aloud (aim under 20 words, never over 30). Warm, a little funny, real worry. British spelling. "very" only where bones allows it (about ten in the book). The "nobody comes" wound belongs to the Battlemage King alone: do not restore live lines like "Nobody had ever said that about him before" or "Nobody brings me bread". One question mark in the ledger, ever (beside *the Keep*). Tears at most once (the Battlemage King, optional).
7. **Endings stay varied.** Ledger-line endings only in ch 5, 9 and 10 (ch 1 ends on Mara's speech just after the question mark). The others end on speech or action, as listed per chapter.

---

## 2. Chapter by chapter

Each chapter: the want, the target, **what grows** (new or restored beats, with the reason and the goal or loop it serves; numbers refer to the brief's goals 1 to 7, T means the trade lesson), **revision-1 lines that must stay**, **live lines worth restoring** (quoted from `published/current/`; adapt only where marked), and the ending.

### Chapter 1: The Wagon Leaves the Valley (950) — G1

**Want:** Mara wants everything counted before the road starts, so that nothing runs out.

**What grows**
1. **The flood made visible (Mara's wound, shown).** Open on the count, then the river: high and brown, over the granary's bottom step twice since spring. On the bakehouse wall, a dark line at Mara's shoulder from the flood winter. Mara does not look at it; Dov does, and looks at her. Two or three sentences, no explanation. The reader learns what the line means only in ch 4. *Reason:* the wound is told once (ch 4) and never seen; "Counting once was how a village got surprised" now has a picture behind it. *Serves:* Mara's arc.
2. **Dov and Sela, in speech.** Restore Dov's worry about Sela (live, below) as the way Sela is introduced, before *Sela: one hammer*. *Reason:* plants ch 5 and lets Pim quote Dov there. *Serves:* 6.
3. **Pim's line about hearts.** Restore "Hearts don't get hungry. They get tired." *Reason:* plants the book's tiredness (Mara's, ch 5 to 9) with a joke. *Serves:* Mara's arc.
4. **The four columns as a small exchange with Tam,** plus "a spoke is only wood" with Tam's silence. Keep one plain sentence per store. Add Tam's quiet "Sacks don't mend wheels." (or similar) so the cost is felt before ch 2. *Serves:* 2, 3.
5. **The sum written while we watch.** Mara writes it as she says it: *22. One a day. Road 10. Keep 12.* Then the seed sack, which is not on any line. *Serves:* 2 (the sum).
6. **Hesper's scene breathes.** The key goes on its string round Mara's neck in scene; Hesper's dry nod "that means *I will be watching*" (live). Hush's visit as Hesper tells it, with one new detail: a small hole in Hush's hat where a bell used to be. *Serves:* antagonist named in ch 1.
7. **Tomas's choice spoken in full** (Book 4 p11), Tin's salute and seven goats, Ivo's "still ticking", Anselm's bell "like a hand waving goodbye" (live). Keep Ivo to two lines.
8. **Mara and the rota.** We see her write every name once, then go back and write her own over most mornings. Pim sees her do it.

**Revision-1 lines that must stay:** "Counting once was how a village got surprised, and Mara did not like surprises." · "Behind her, a very large man was pulling a very small cart." · *Sela: one hammer* and "The line meant *watch this*." · "*Tick*, it went, and every gear in the Works turned with it, for the last time in this valley." · the four columns, one sentence each · "If the bread runs out before the Keep, the road is too long." · Hesper: "Because you count," "Pass it on before you get tired of it. That is the only rule." and "the seed is not bread. You plant it." · "Hush is what you say to a baby," said Pim. / "Or a bell," said Hesper. · Tomas: "I could come and bake for you... But the meadow still needs bread. So I'll stay." · "honest but terrible" · "It is still ticking," they said. "Good." · "Back in the meadow, the old Rust King slept on in his chair." · "because a long road needs somebody to sing the hours" · "three weeks in a cold bath" · "I think it will hold if we check it every morning." · the new, empty book · *the Keep* and its small question mark · "Whether it will be home," she said. "I do not know yet."

**Live lines to restore:** "She counted them out loud, one finger at a time, while the lamp swung on its hook above her head." · "There was flour in his eyebrows, and he was not happy." · "Sela can fix anything," said Dov. "That is what worries me. She will hammer all day and forget to sleep." · "wrapped in a blanket like a sleeping baby" · "Many hands had lifted it out of its old hill on ropes, because Ivo had said a Heart should live where the most people could keep it." · "It's a heart," said Pim... "Hearts don't get hungry. They get tired." · "Each time the Heart ticked, the wheel gave a small click, like a knuckle cracking." · "Tin saluted everybody, including the wagon, which did not salute back." · "The goats were looking at the wagon with great suspicion." · "a small, dry nod, the kind that means *I will be watching*" · "The sound went out over the fields and rolled up the hills, like a hand waving goodbye." · "Then it is a new road," said Mara. "New roads are the best kind to count." · "That's a lot of counting," said Tam. / "Yes," said Mara. "That is why I like it."

**Do not restore:** "The river is low"; "the Brand boys"; "the other half"; the old store gloss; the closing narrator's hook.

**Ending:** Mara's speech after the question mark (as revision-1).

### Chapter 2: The Lantern at the First Stop (870) — G1

**Want:** Juno wants to be believed. Mara wants a number first.

**What grows**
1. **The spill as action.** The mud ("like a tired snail", live), the crack, the goat cart tipping, three sacks sliding into black water. Mara goes for the seed sack first, without thinking, and it is dry. Then the ledger line, which now shows the sum: *3 lost. 18 left.* and under Tam's name *a spare spoke*. *Serves:* 1 (seed), 2 (the sum), 3.
2. **Juno arrives as a person.** Green ribbon coming loose, mud to her knees; one clause that she sells rune-stones at the Works' market and Dov laughed at her lantern story. **New (trade plant):** a line in her own words that rune-stones are as common as pebbles in the marsh ("The mud makes them. I cut the runes. A copper each at your market."). *Serves:* T (paid in ch 11).
3. **Juno's choice weighed aloud** (Book 4 p19), as revision-1. Keep.
4. **The repair as a scene, not a sentence.** Juno's father made boats; ash should rest in the rain (live). Juno does the knots, Tam the peg. Tam hits his thumb, says nothing rude. Juno: "You did not run away." Tam does not believe her yet. *Reason:* Tam's arc needs one warm beat before the wrong road and the ford. *Serves:* 6, Tam.
5. **The wait at dusk.** The goats eat by the post; Dov asleep on the wagon steps with his mouth open (live); Pim beside Juno, asking questions and writing the answers down (live). *Reason:* Pim beginning to keep their own notes, before the ledger is theirs. Then the lights, the long thin thing on the skyline, "Now you believe me."

**Revision-1 lines that must stay:** "This is why it's ten days and not seven." · Mara grabs the seed sack first; "It was dry." · "Tam did not say *I told you*. He did not need to." · "Good," said a voice from the reeds... "A wagon, with witnesses. I need someone to see this." · the note in the Battlemage King's name, and the black thumbprint · "Lanterns go out," Tam said, a little too quickly. / "They do," Juno agreed. "But not in a line." · Juno's two options aloud · "All she had was her word, and a notebook full of dots" · "Like somebody walking," · "I have not decided yet," said Mara. "I am counting." · "It will hold. Perhaps. If we check it every morning." / "That's what I said." / "You did," said Dov. "I just didn't believe you." · "The valley floods... We cannot go back. We wait for dark, and we watch." · "There," whispered Juno. "Now you believe me." / "I do," said Mara. She folded the note into the ledger. · "Then we will bring bread."

**Live lines to restore:** "like a tired snail" · "Her hair was tied back with a green ribbon, and it was coming loose." · "My father made boats, you know. He used to say ash should always rest in the rain before you use it." · "You are doing well," Juno said kindly. / "I am not," Tam said. / "You are," Juno said. "You did not run away. Most people would have run away." (replace the live follow-up "Nobody had ever said that about him before" with something like "Tam looked at his thumb as if it might know.") · "pushing it gently, the way a baker tests a loaf" · "Dov sat on the wagon steps and fell asleep with his mouth open." · "Pim sat with Juno and watched the reeds, and asked a lot of questions, and wrote the answers down."

**Ending:** "Then we will bring bread." (a decision, in action).

### Chapter 3: The Marsh Witch (820) — G1

**Want:** the Witch wants to keep her lights safe.

**What grows**
1. **Pim's sting, seen.** Pim holds out a hand for the ledger; Mara tucks it under her arm with the bread basket. Pim's hand stays out a moment, then drops. *Reason:* the "before" of ch 9. *Serves:* Mara's flaw.
2. **The marsh at night** (live: cold pennies, *squelch*, the ground trying to keep her). One short paragraph. *Serves:* 5 (terrain: the marsh slows everyone).
3. **The Witch drawn** (live: fog cloak, straw hair, eyes the colour of the lantern). Her want grows into a short exchange: Hush's lie, and why the Witch believed it ("She knew the ticking. She knew the wagon. She knew more than I did.").
4. **The bench lesson discovered.** Mara does not lecture. She looks along the dark path back to the road, and works it out aloud, once: "A light kept on a bench lights one bench..." The Witch argues back one line ("Then people find me. I don't want people."); Mara: "You wanted bread." *Serves:* 2 (a hoarded store does no work), 7 (the first gift).
5. **The gift.** Half a loaf, and a post lit by hand with three matches (hands shaking). Then the Witch lights the rest herself, and on the walk back Mara says "I lit one for the road. She decided to light the rest." (live). *Serves:* 7, loop 2.

**Revision-1 lines that must stay:** "Somebody has to keep it, and it may as well be me." · "Pim went quiet, with nothing to hold." · "You can turn back... Nobody would blame you." / "I will not turn back," said Mara. "I would blame me." · "Two kinds of dark." · "Go away," she said, without looking up. · "a ticking thing that never stops. I can hear it from here." · "Bread," she said slowly, as if she had never heard the word before. · *Hush: says she is from us.* · "I say good night to them... Every single one. I'm very polite." · "You are counting *me*." / "No," said Mara. "I am counting the lanterns. You are the one who is keeping them." · "A light kept on a bench lights one bench. On a post, it lights the road. And the road is how people find you." · three matches · "Now there is a light here that is not stolen. It is yours, as long as you keep it lit." · "It's warm." / "Yes," said Juno. "Light usually is." · "Come back tomorrow... Bring more bread. And don't tell the lamps I said thank you. They'll get ideas."

**Live lines to restore:** "it smelled of old leaves and cold pennies. Every step made a wet sound, *squelch*, as if the ground was trying to keep her." · "Juno laughed, a quick bright laugh" · "a long grey cloak that looked like it had been woven out of fog. Her hair was the colour of dry straw, and it stuck out in all directions." · "Her eyes were the colour of the lantern, pale and bright." · "The Witch laughed, a sudden, cracked, delighted laugh, and then put her own tiny lantern down beside Mara's, and the two lights shone together." · "They walked back through the reeds in the dark. The path glowed gold behind them, one post at a time." · "You lit a lantern for her," said Juno softly. / "I lit one for the road," said Mara. "She decided to light the rest."

**Ending:** move the Witch's "They'll get ideas." to just before the walk back, and end on "She decided to light the rest." (speech). Or keep revision-1's order; G1 chooses. Not a ledger line.

### Chapter 4: The Granary on Wheels (1,050) — G1

**Want:** Mara wants to keep the nine sacks for the Keep. Ada wants her village fed without begging.

**What grows**
1. **The Witch keeps her word (loop 2, small).** Opening sentence or two: at dawn on day 2 Juno ran a second loaf back to the Witch's bench, as asked (from the day's bread; no sack). Since then the posts behind them have stayed lit and Juno lights each dark one ahead. *Serves:* 7.
2. **Bramley's broken chain** read like a column of numbers, as revision-1. **New:** the coppice woods and the charcoal kilns behind the mill, with sacks of charcoal stacked high and nobody to sell them to: no carts have come since the letter. Ada, one line: "We've charcoal to the roof. You can't eat charcoal." *Serves:* 2 (chains), T (plant: cheap here, because the woods are here and the buyers are not).
3. **The trader's scene grows into an exchange** (Book 4 p16). He explains his price as a fact of place, cheerfully: at the Works every valley mill is grinding, so flour is cheap there; here the wheat failed and the miller left, so the same sack is worth twice as much. Mara works out the rule aloud ("So a sack isn't worth a number. It's worth where it is."). Then she weighs gold for timber and tools at the Keep against bread for Bramley, aloud. *Serves:* 2 (trade, scarcity), T.
4. **The wound, told with weight.** Mara's "No" and the flood winter: the bakehouse, one count in a hurry, by herself, the bottom shelf the water had spoiled, nine days of thin soup. One concrete picture (the soup so thin you could see the bowl's crack through it, or the line on the wall at her shoulder, now explained). *Serves:* Mara's arc.
5. **Dov's answer.** Restore his lost-mill line before "I was at that bakehouse window too." *Serves:* 7 (Dov's "everybody brought soup" is the first hint that giving comes back).
6. **Counting together with Ada** (Pim the lamp, Tam the pencil, Juno the numbers, Ada's lips moving). Then Mara looks at Ada, not the page. *Serves:* 6.
7. **The choice and its cost,** as revision-1: six given, three kept, none sold. The trader shrugs and drives on, no hard feelings. The long table of planks and barrels (live), goat milk, the bakery chimney. The baker (unnamed, she/her) works all night. *Serves:* 7, loop 1.
8. Dov: "It will come back to us." "How?" "I don't know yet." "Why keep three?" "In case I am wrong."

**Revision-1 lines that must stay:** "No harvest, so nothing to mill. No mill, so no flour. No flour, so no bread. One breaks, and they all stop." · "she did not ask for anything at all, but her eyes went straight to the goat cart" · "Fifteen sacks, and the seed." / "Six days to go... Six for the road. Nine for the Keep." · "I'm Ada Odell" and the letter, thumbprinted · "So the king had not written his note either. Hush had." · "We did not write this." / "That is why nobody came out." · "Flour's scarce this year, so flour's dear" · "Nobody here can pay" · "He was only honest about his price." · Mara's gold-or-flour weighed aloud · "We could share," said Dov. / "No," · "I will not be wrong again." · "I was at that bakehouse window too... We got through because everybody brought soup. Not because of the count. Share it." · "Are you sure?" / "No," said Dov. "But I am tired of being sure of things I was afraid of." · "So Mara counted again, and this time not alone." · *hungry* · "Six to Bramley Cross... Given, not sold. Three kept for the Keep." · "The purse stayed small, and the Keep's spare was only three." · *Shared: 6 sacks. Eaten by many hands. Enough.* · "It will come back to us." / "How?" / "I don't know yet." · "In case I am wrong," said Mara.

**Live lines to restore:** "I know what it is to lose a mill," he said quietly. "It took everything I had." · "the way you might touch a sleeping dog" (Dov's hand on the top sack) · "He said it so loudly that a goat looked up from the grass." · "the people of Bramley Cross made a long table out of planks and barrels" · "the smell of bread came out of it, warm and brown and wonderful"

**Ending:** "In case I am wrong," said Mara. (quiet speech).

### Chapter 5: The Forge at Night (950) — G1

**Want:** Sela wants to finish the hard job herself before anybody wakes.

**What grows**
1. **The first return, carried by hand (loop 1).** Not "the village carried in charcoal": we see it. A line of Bramley people crossing the dark square with sacks on their backs, Ada at the front, the baker behind with flour to her elbows. Ada: "You shared your flour. We share our fire." Dov: "There. That's the first of it coming back." Then the villagers heave **two more sacks of charcoal onto the goat cart** "for your smith". Sela: "We'll not need it." Ada: "Somebody always needs a fire." Mara writes it in the Wood column: *Charcoal: 2 (Bramley, given).* *Serves:* 7, T (the cheap thing goes on the wagon).
2. **Hush, face to face (first meeting; section 5).** At midnight Mara crosses the square with the tea for Sela. The post at the edge of the square, which Juno relit at dusk, goes dark: a woman in a red coat has put it out with the brass cup on her pole. A short, flat exchange (about 180 words). Hush counts the wagon back to Mara: "Nine sacks. Six days of road. Three for a hill with nothing on it." She says: "Go home, Mara Quill. It would be easier." Mara: "Home is under water." Mara offers bread from her pocket. Hush: "No." Mara strikes a match and relights the post. Hush watches, does not put it out again, and walks up the hill road. Mara arrives at the forge door with cold hands and the tea still warm. *Reason:* the ford becomes a second meeting; the food sum is shown by the antagonist; Mara's sleeplessness has a cause. *Serves:* antagonist, 2, Mara's arc.
3. **The forge scene** as revision-1, with restored live texture (Sela not turning round; "Dov says a lot of things"; "Isn't he?"). Sela's choice aloud (Book 4 p18). Optional one line from bones for the army: "A knight takes a month of iron and a horse. A band takes a night." *Serves:* 1, 4, 6.
4. **The mirror** ("You write *sleep: none* for yourself too." / "That is different." / "Is it?"). Mara does not answer; she is thinking of Hush's "It would be easier".
5. **The lights up the hill road** go out one by one; Pim: "She's just ahead of us." Mara: "I know. I met her."
6. **The plant for ch 7 (section 8).** At noon, while Sela and Pim drop the band on and Tam harnesses the horses, Ada asks Tam: "Does anybody ever lift that chest?" Tam: "Not since the valley. It takes four of us." "Good," says Ada, and runs off. Nobody thinks about it again. (She and the baker tuck an oilcloth bundle into the straw under the chest. Do not show this.)
7. **Ending** as revision-1.

**Revision-1 lines that must stay:** "Sela Brand had a rule. If a job was hard, you did it yourself, and you did it before anybody else woke up." · "It won't get us up the high road," · "You shared your flour," said Ada. "We share our fire." · "There," said Dov. "That's the first of it coming back." · "Could I go and help Sela?" / "Yes," said Mara. / "That surprised everybody, Mara most." · "Mara writes *sleep: none* under your name," · "I can do it," said Sela. "I have always done it." · the tea: "It was too sweet, and it was warm, and Sela had not noticed how cold she was until it was in her hands." · Sela's two options aloud · "Half a day." / "Half a day." Then, as if each word weighed as much as the anvil: "I need help." · "Show me," said Pim. · "small and stained with ink, and they did not shake at all" · "Tap, never swing. The metal will tell you when it is ready." · the three taps · "When the metal says yes?" · *heat, time, two hands.* · "You write *sleep: none* for yourself too. Every night." / "That is different," said Mara. / Sela did not look up from the fire. "Is it?" · "She's just ahead of us," said Pim quietly. · "Water hissed, and the iron shrank tight." · "Did you do all that?" / "No," said Sela. She put her hand on Pim's shoulder. "We did." · *Sleep: some. Help: yes. Pim: yes.* · "On her own line, further down, she wrote nothing new."

**Live lines to restore:** "with sweat running down her face" · "Mara counts sleep too, does she?" Sela did not turn round. · "I know," said Pim. "That's what Dov says. He says you would hammer all day and forget to sleep." / "Dov says a lot of things." / "He's right, though," said Pim. "Isn't he?" · "Then show me how to get it right," said Pim. · "Sela smiled, which she had not done all week." · "She rubbed her eyes with the back of her wrist, which left a black smudge across her cheek." · "When the sun came up, Sela did something she had never done before. She put down her hammer... and lay down on a sack in the corner, and went to sleep." (adapt: the band unfinished)

**Do not restore:** the six knights, the queue, Juno's shine line, the loaf simile.

**Ending:** ledger line: "On her own line, further down, she wrote nothing new."

### Chapter 6: The Wrong Road (880) — G1

**Want:** Mara wants to make up time without asking anyone.

**What grows (the failure, felt)**
1. **Tiredness first, so the reader understands rather than blames.** Mara has not slept: Hush's "It would be easier" and "three for a hill with nothing on it" go round in her head with the numbers. Her eyes "full of sand". Only Tam awake. *Serves:* Mara's arc (bones gap: the failure must not look careless).
2. **The note** as revision-1: read once, not turned over, nobody woken, nobody sent to look. One more touch: the fork's own lantern is cold, with soot on the latch, and Mara does not notice it. (Hush trace; she would have noticed on any other morning.)
3. **The river road in scene.** Tam glad, even singing a little; flat and easy, then wet, then mud. **The water meadows:** brown water spreading, rising round the wheels; water comes up through the boards of the goat cart and in at the bottom of the grain chest. Mara freezes: it is the flood winter again, the water at her shoulder. Dov and Sela push; the goats complain one at a time; Pim carries the seed sack up onto the wagon bench without being asked. Nobody waiting. *Serves:* 3 (a lost day costs a sack), 5 (scouting, by its absence), Mara's wound.
4. **The fork at dark.** Pim turns the note over: the thumbprint. "You didn't ask me." Hold the silence after it.
5. **The honest ledger** (Book 4 p10, p17) as revision-1, both options aloud, then the line.
6. **Sorry, one at a time, on the page.** Show three of them, short: Tam (who says he was glad of the river road, and that makes it his too; Mara will not let him take it), Dov (who says "Well." and nothing else), and Pim, last and hardest. Pim does not say it is all right. Pim says: "I know you're sorry." That is all. *Reason:* "She said sorry to each of them" is the most important scene in revision-1 that is only summarised. *Serves:* Mara's arc, 6.
7. **The seed** as revision-1 (goal 1). **New, one line:** Dov, at the goat cart: "Water's in the chest." Mara: "In the morning. In the light." She says it like someone who once counted by lamplight in a hurry. (Pays off in ch 7.)
8. "You're tired." / "I'm not." Then Tam at the foot of the pines road.

**Revision-1 lines that must stay:** "Mara did not sleep that night either. There was the count to check, and then to check again, and somewhere in the middle the sky went grey." · the note, word for word: *PINES ROAD BLOCKED. TREES DOWN. TAKE THE RIVER ROAD. MEET YOU AT THE WATER MEADOWS. W.* · "W was for Wend Tarrow, captain of the archers, who was to meet them at the pines. It was on the road plan." · "Her eyes felt full of sand." · "She did not turn it over. She did not wake anyone, or send anyone up the pines road to look." · "It was flat and easy. Then it was wet. Then it was mud." · "A day gone." · "You didn't ask me," said Pim. They were not angry. It was worse than angry. · "I could leave today out... And every number after it would be wrong, all the way to the Keep." / "Or?" said Dov. / "Or I write it down, and everybody sees it." · *Lost: one day. One sack. Keep: 2.* · "I read it once," · "because a sorry said to everybody at once is not quite a sorry" · "So I remember," · "There's the seed sack." / "Seed is next year's bread... Eat it now, and next year there is nothing to eat." · "Dov nodded. He had only wanted somebody to say it." · "You're tired," he said. / "I'm not," said Mara. · "I would rather be scared on the right road," he said, "than comfortable on the wrong one."

**Ending:** Tam's line (speech). The chapter ends low: Keep 2, the pines dark.

### Chapter 7: Singing in the Dark (980) — G2

**Want:** Mara wants the wagon through the pines without losing another day. (Wend wants not to be hurt twice; the Thief wants to be heard.)

**What grows (more for Mara, not more quarrel)**
1. **Dawn, the wet chest (new; loop 1's return that feeds them).** Day 7, first light, at the fork. Mara asks Pim to help her look at every sack: "Will you help me? I want every sack looked at by two people." This is her first ask on the page, and her repair with Pim. One sentence of the flood winter to Pim ("I missed a shelf once."). Pim: "Then we'll look twice." They check each sack; one has a damp corner, none spoiled. To dry the cart floor, the chest must come out: it takes four (Dov, Sela, Tam, Pim; Mara has to ask them). Under it, dry in the straw, an oilcloth bundle: twice-baked road bread, a day's worth for everyone, and a scrap of paper in Ada's tally hand, *For when you are low. 1 day. Counted twice. Ada.* Tam remembers her question about the chest. **Mara names the link herself:** "I kept three in case I was wrong. I was wrong. And it was the six that came back." Dov, for once, says nothing. He does not need to. They eat it for the day's bread; no sack is opened. Mara writes beside *Keep: 2*: *Came back: one day's bread, from Bramley Cross. Keep: 3.* (about 230 words) *Serves:* 7 (the return at the low point; Mara writes a return herself), 2 (the sum), Mara's wound and arc.
2. **Wend at the pines' edge** as revision-1: cross with worry, "That's what scouts are for." The archers' own food; Mara checks it twice. The Thief apart. Ivo's line through Wend. "Keep your heads down... eyes up." The Thief's Hush report. *Serves:* 3, 5.
3. **Mara asks what archers need,** and sees Dov, Sela and Tam as more than mouths (revision-1). Let her look along the wagon and *see* one of them as a spear: Dov with the wagon pole over his shoulder, without knowing he looks like a spearman. *Serves:* 4.
4. **Dusk, the dark, the decision.** "Another lost day would undo Ada's bread." (replaces revision-1's "would leave the Keep one sack"). "We can't see. But we can hear." Wend explains the wood song in parts.
5. **The ask and the quarrel** as revision-1, with the restored "summer Wend was nine" line placing the years, and Wend's look back (live ch 6). Do not lengthen the quarrel beyond that.
6. **The song, heard.** Give the sound: the top line, the middle (Pim's voice wobbling, then steady), the hum under it that the horses' ears turn towards. Tam calls back "Root!" and "Left!"; the archers call front to back. Mara has no part to sing. She walks beside the wheel with one hand on it and listens for Pim's voice in the middle; she notices that the line everyone steers by is the one nobody hears. (One sentence. It plants ch 9's handover without saying it.) *Serves:* 6.
7. Out under the stars; the ledger line mid-scene; the clap.

**Revision-1 lines that must stay:** "Wend Tarrow and a handful of archers had been waiting at the edge of the pines since yesterday." · "The road was never blocked," she said crossly. "Never take a road nobody has walked first. That's what scouts are for." · "The archers carried their own food. Mara checked it twice." · "Ivo asked her to come... She pretended not to want to." · "Keep your heads down. And keep your eyes up." / "Why both?" · "The trunks stop arrows and stones, so nothing can shoot you... But nothing can see you coming either." · the Thief: "I'd have clapped if she'd done it with any style." · "Mara had asked a great many people how many. She had never asked anyone what they needed." · "One of each is no good. You want both." · *bows behind spears* · "She had only ever counted them as mouths." · "We go on... We can't see. But we can hear." · the old wood song: a top, a middle, a low hum · "Who sings the low part?"... "Would you?" · "Wend never wanted my hum," · "You left," ... "It was just tired." · "I am listening now," said Wend quietly. "Tell me what you wanted." · "To be heard," the Thief whispered. "By you. Ivo was kind, but you were my friend..." · "I did not know you minded... I thought you wanted to be the loudest one." / "I do," said the Thief, in a small voice. "But I also wanted you." · "Nobody was lost, because everybody could hear where everybody was." · *Through the pines. Lost: nothing.* · "Next time," said the Thief, "you have to clap." / "I will clap so loudly the trees will be jealous," · "And there in the dark, for the first time, she clapped."

**Live and bones lines to restore:** "That was the summer Wend was nine, twenty years and a great many arrows ago." (bones; one line) · "Wend looked back into the forest, the way somebody looks back at a house where they once lived." (live ch 6; use when the Thief says "You left the wood") · "The Thief's hat slipped sideways." (live ch 7) · "and when we sang, you always had the top line, and I always had the hum underneath, where nobody could hear it" (already in rev-1; keep)

**Optional, only if Mara stays central:** Anselm, taking the middle: "That is the hard part of keeping a song. You worry you will be the last one who knows it." (live ch 7). Mara hears it. If used, no reply from her.

**Ending:** the first clap (action and sound).

### Chapter 8: The Bronze Warden Counts (1,000) — G2

**Want:** the Warden wants never to make a mistake in the count. Mara wants through the gate today.

**What grows**
1. **The Hall placed (trade plant).** It stands across the road on bare rock at the head of the valley, above the last of the trees. Nothing grows up here but oats, on cold terraces below the gate. The wind has nothing to stop it. One short paragraph as they arrive. *Serves:* T, 5.
2. **The count and the ring,** with restored live texture (she does not stop when Dov says good morning or Tam drops a bucket). *Serves:* 4.
3. **The letter, the lock and the cost:** "One more day here, and the Keep would be back to two." Mara shows the "W." note and says her own mistake out loud to a stranger. Let it cost her: a pause, Pim's eyes on her. *Serves:* Mara's arc.
4. **"Count with me."** As revision-1, then the count on the page: the stick's taps, Mara and Pim aloud, Juno in her head. **New:** at about two hundred Mara loses her place (she is that tired); Pim's voice carries on without a break, and the Warden, who notices, does not stop. Mara picks it up again from Pim. Nobody says anything. *Reason:* "Count with me" works for Mara too, before she knows it; earns ch 9. *Serves:* 6, Mara's arc.
5. **The gift:** gate unlocked; the plainest shield; "A ring with a gap is not a ring"; "Share it well"; birds under the grime; "Count it." *Serves:* 7, loop 3.
6. **The trade (new; section 3b).** Through the gate, the Hall's forge is cold. Three shields in the ring have cracked rims. The Warden: no cart has brought charcoal up the road all year, since she locked the gate; there is no wood up here to burn. Mara looks at her own Wood column, *Charcoal: 2 (Bramley, given)*, and sees what the number stands for here. She offers it. The Warden: "Name your price." Mara works it out aloud, in two plain lines: at Bramley Cross they have charcoal to the roof and nobody to sell it to; up here there is no wood for a day's walk, but oats grow where nothing else will. One sack of oats for the two of charcoal. The Warden: "A cart would ask me twice that." Mara: "Then we'll come back with more." The Warden counts the charcoal sacks aloud (she would). Mara writes, on a different line from the shield: *Traded: 2 charcoal for 1 sack of oats. Keep: 4.* Then, after a moment, under *Shield: 1*, the word *given*. (A gift and a trade on two lines: the child sees they are not the same.) *Serves:* T, 2, 3, 7, Book 4 p16 and p17.
7. **The end thought** about the king's letter (revision-1), and the Warden counting again as they go. Restore "Polish them *properly*" as her call from the doorway, before "and one shared".

**Revision-1 lines that must stay:** "round, like a pot turned upside down, and every inch of its walls was covered in shields" · "a voice like a closed door" · "One," she said. *Tap*. "Two." *Tap*. · "She's counting them," whispered Pim. / "She's counting them *aloud*," said Mara. "That is much more alarming." · "Four hundred and twelve." · "Each shield covers the next, and a ring has no back to get round. If one goes missing, the ring fails, and the stones come through the gap." · the letter and "Your wagon stays here... until your village learns some manners." · "We did not write that... Two days ago a note like this sent me down the wrong road." · "Why do you count them aloud?" · "If I make a mistake in the count, there is nobody to tell me... So at least the walls can hear me." · "I made mine because I did not ask anybody," she said. "So nobody could tell me." / "She stopped, because she had heard herself. Then she said the rest anyway." / "Count with me. Then there is somebody." · "this time somebody said it with her" · "A ring with a gap is not a ring," she said, and took it down anyway. · "One. Share it well." · "a pattern of little birds around the rim" · "Do not thank me," said the Warden. "Count it." · "If Hush had written to the Warden in the Works' name, she had surely written to him too." · "Four hundred and eleven," she said, and then, after a moment, "and one shared."

**Live lines to restore:** "She did not stop when Dov said good morning, or when Tam dropped a bucket." · "She was not smiling, exactly. But something in her face had loosened, like a knot that had been pulled too tight for years." · "the Warden stood in the doorway with her stick under one arm, and watched them go" · "Polish them *properly*," she called.

**Do not restore:** the shine argument, Sela solving it, the side rack, the bird ending, "bring them back on time".

**Ending:** "and one shared." (the Warden's count; speech).

### Chapter 9: The Keeper's Choice (950) — G2

**Want:** Mara wants to get the sum right. What she needs is to stop doing it alone.

**What grows (the change, earned)**
1. **The sleep lines, as a list** (live: two hours, one and a half, none), ending on revision-1's line.
2. **The sign and the sum.** Day 9 morning: seven sacks (six flour, one oats). *THE KEEP: THREE DAYS.* "Three for the road. Four for the Keep." She cannot remember how to add three sacks to four. (Changed from "two sacks to three"; see section 4.)
3. **She says it.** The payoff of ch 6's "I'm not": before Pim comes forward, Mara says aloud, to nobody, "I am tired." Then she thinks of the Warden's hall and the place where she lost the count and Pim carried it. She turns to ask Pim, and Pim has already come.
4. **The handover** as revision-1, with the key "warm from Mara's neck" (bones) and Pim's "Oh," (live).
5. **The rota read aloud, with faces.** Each name, one morning each: Dov grumbles at his dawn; Tam is pleased to be trusted with the Heart; Mara's name comes once, like anybody's, and she does not correct it. *Serves:* 6.
6. **The climb.** The oats as porridge at dawn (no flour sack opened, one line). Pim calls the count at every bend; Juno: "Post six. Lit." (live); Tam drives; the band holds on the steepest bend: "Bramley charcoal," says Dov. Mara with empty hands; "It was not comfortable. It was not easy. But it was shared" (live); hand on the Heart. *Serves:* 1, 7 (loop 1), 6.
7. **The pass.** The lit road behind ("Half a loaf of bread," says Juno; loop 2 named); dark ahead to the ford; the far wave; Hush, small, with her pole; Anselm on the watch-keep; Wend's plan, with "That's what scouts are for" brought back in Wend's mouth or Mara's thought (scout callback). *Serves:* 3, 5.
8. **The test,** the count ("Two days. Six sacks, and the seed. Everyone here."), the reading, the sleep, the ledger line.

**Revision-1 lines that must stay:** "Mara had not slept properly since the valley." · *sleep: none, but the book was very well kept.* · *THE KEEP: THREE DAYS* · "found that she could not remember how to add [three sacks to four]" · "There were too many numbers, and she could not see the people behind them." · "*Count with me. Then there is somebody.* She had said it. She had not done it." · "I can keep the count," said Pim. "For a day. If you want." / "I was going to ask you," said Mara. · "I know what the question marks mean, mostly." / "Mostly," said Mara, and almost smiled. · "Hesper said to pass it on before I got tired of it... I think I am late." / "Then you are only a little late," said Pim. · "It is the village's," said Mara. "It always was. I only kept it for a while." · "Mara's came once, like anybody's." · "On the steepest bend, Sela's band held, where a rushed one would have cracked." · "Bramley charcoal," said Dov, patting the wheel. · "Her hands felt strange and empty." · "Still ticking," she said. "Good." · "Half a loaf of bread," said Juno. "That's what that cost." · "The Keep was the old kingdom's watch-keep... It watched that road." · "Then if the Works lives on that hill, the road is shut," said Mara. "That is why she doesn't want us there." · "An army that brings no food has to win the first night, or go home." · the ford, "the shallow place where you walk across" · "We only have to hold it one night." · "Mara's hand went out for the ledger. She stopped it halfway." / "Pim," she said. "What's the count?" · "Good," said Mara. · "Mara fell asleep halfway through, and nobody woke her." · *Sleep: Mara. Good.*

**Live lines to restore:** "*sleep: two hours*. Then *sleep: one hour and a half*. Then..." · "Oh," said Pim, very quietly. · "Post six," said Juno. "Lit." · "It was not comfortable. It was not easy. But it was shared, and every time someone called out a number, somebody else was there to hear it." · "Look," he said. "Look at all of it." (Tam, at the pass) · "She did not write anything at all." (at the pass, before Pim's count)

**Fix while there:** revision-1 has two quotations run together ("...go home." "So we stand at the ford...") in one paragraph; split them.

**Ending:** ledger line, *Sleep: Mara. Good.*

### Chapter 10: The Ford and the Keep (1,200) — G2

**Want:** Hush wants the road dark and the Heart quiet. The Battlemage King wants a crowd.

**What grows (room to breathe; keep Hush, cut nothing of hers)**
1. **The opening sum:** "four sacks in the chest, all for the Keep, and the seed. One more than Mara had kept in case she was wrong." (Do not explain why; ch 7 and 8 did.) The lit road behind.
2. **Pim's places** as revision-1. Mara beside Pim, not counting.
3. **The Battlemage King** comes down: "Thieves! ... I had your letter!" **Trade plant:** his fire is thin and wobbly; Juno notices the rune-stone in his crown is worn almost to nothing. One line, no explanation.
4. **"Hush now."** The village goes still; a hand goes to a lamp. Hold it a beat longer than revision-1.
5. **Tam's choice** (Book 4 p15), as revision-1.
6. **The cheer,** then the King cheered, his fire thrown high, the ford like noon. Keep his line short.
7. **The wave turns back** (revision-1).
8. **Hush, the second meeting.** Mara crosses the stones with the bread basket. Restore "Why must the Heart be quiet?" (she does not know; nobody told her; echo of Book 1's Rivet). Then the questions. Echo of ch 5, without saying it: at Bramley she told Mara to go home; now Mara asks what she would like, and she says "To go home." At Bramley she said "No" to bread; now she takes the half loaf (still no thank you). At the first post she lifts her pole, puts it down, walks on. Loop 5.
9. **On the near bank, Sela splints Tam's arm** with a spoon handle or a slat from the goat cart and a strip of Mara's ledger-cloth (bones; revision-1 notes item 7). Tam looks at the dent in the shield: the Warden's birds are still there. "She said share it well," he says. (Loop 3 named by Tam; Mara's "All of it" later ties it.)
10. **The notes,** "Same thumb," the King's two lines about letters, "I am not *that* King."
11. **The King's Sunday bread, as a scene** (revision-1 notes item 7). Up the hill: a small field of wheat, an old oven, loaves cooling on the wall, far too many for one man. He has baked for a crowd every Sunday for forty years, in case. It is Sunday. They eat on the steps; no sack is opened. Restore the sparks like tiny stars caught by the children, and the very bad joke about a candle. Dov: "Told you. It came back to us." Mara: "All of it." Loop 4.
12. **The roof:** the Heart's tick on every road; Pim's first line; the old ledger handed back without a word; *Home.*

**Revision-1 lines that must stay:** "Pim gave everyone a place, out loud." and the whole list, ending "All here." · "Mara stood beside Pim and did not count anything." · "Thieves! Come to take my hill! I had your letter!" · "Is he going to set something on fire?" / "Probably," said Pim. "But I think he is mostly lonely." · "Hush now," she called. The soft words you say to a baby, said like an order. "Put out your lamps." · "Tam, get behind the wagon!" shouted Dov. · "a ring with a gap is not a ring" (narration; ring callback) · "The blow cracked his arm. He did not step back." · "She wants us quiet," said Mara. "She always has. Juno. Would you cheer for Pim?" · "The Thief clapped for Wend so hard her hat fell off." · "Anselm began the old wood song, and the line held." · "And for the king of the hill! For coming down to see us!" · "It lit the ford like noon." · "The far company had been promised a dark road, a sleeping village and a wagon full of bread... They had brought nothing to eat. They stopped in the river, and turned back." · "Who sent you?" / "The Marshal. Over the mountains." / "What would you like?" / "To go home." / "What is your name?" / "Hush." / "That is not a name," said Mara. "That is a job." · "She gave her half a loaf. Hush took it, did not say thank you, and walked up the mountain road. At the first post she lifted her pole to the lamp, then put it down and walked on. The light stayed lit." · "Same thumb," · "I never write letters," said the Battlemage King. "I have nobody to write to." · "I am not *that* King. That one is asleep in a meadow, I hear. I am the king of this hill." · "Forty years I have watched that road, and nobody has ever come up the hill." · "Told you," said Dov. "It came back to us." / "All of it." · *Bread: enough. And everyone was counted.* · "Pim handed Mara the old ledger without a word." · *Home.*

**Live lines to restore:** "Nobody has ever cheered for me before" may become the live "Oh, nobody has ever cheered for me when I was not on fire." only if his fire is out at that moment; G2 chooses one, not both · "They fizzed up into the air like tiny stars, and drifted down over the village, and every child caught one in their hands, and laughed." · "told them a very bad joke about a candle, and everybody laughed, and he went pink with pleasure" · "the flat stone wall of the roof, which was still warm from the day's sun" · "They thought for a long time, the way Mara always did." · "She answered it at last with one word, written in the smallest and happiest letters of all." (adapt to the revision-1 shape)

**Do not restore:** the roll call of every captain; the Warden, Bell Keeper or Lord at the Keep; "There is bread. We have plenty now"; "You are the keeper now"; the King's face in his hands.

**Ending:** the double ledger ending, *Home.*

### Chapter 11: Epilogue, The New Works (950) — G2

**Want:** Pim wants to keep the Works well; Mara wants to help without taking it back.

**What grows**
1. *Now what?* and the carts. **Loop 2 returns:** the rest of the village comes up the road at night as easily as by day, because every post is lit, all the way back to the marsh. The first cart carries a lantern from the Witch with a note: *For the Keep. Do not tell it I said so.* Juno reads it and laughs. *Serves:* 7.
2. "Food first." The Keep's four sacks, the seed planted first, the hungry winter.
3. **Trade 2 (new; section 3b).** All winter the King's oven feeds them, and Juno pays for it: the King has made one rune-stone last for years, because there is no mud on a mountain and so no stones; Juno's box from the marsh, a copper each at home, is worth a winter of bread up here. Juno says why in one line; the King says it is the best bargain he has ever made, and asks if anybody saw his new sparks. (About 90 words.) *Serves:* T, 2.
4. The chain the other way round (field, mill, bakery), *Spend now, eat later.* (goal 1)
5. The purse and the choice: forge first (spears cost least and hold the line), Juno's tower later, the King teaching fire. Wall and gate at the ford, the rota on the gate with Mara's name once. **Optional, one line (trade as a network):** each autumn a cart goes down to Bramley for charcoal and up to the Bronze Hall with it, and comes home with oats. *Serves:* 4, T.
6. The far companies, Wend the Works' scout, the King looking round for cheers, Tam's scar, Hush's one light, Wend and the Thief.
7. **Ada and the diggers (loop 1, third return)** as revision-1. Pim writes *Came back: six pairs of hands.* Mara's store line.
8. The cellar, word for word. The closing line.

**Revision-1 lines that must stay:** "The first page of the new ledger said *Bread: enough.* The second page said *Now what?*" · "(The goats had already decided.)" · "Mara, who had promised not to keep the count any more but had not promised not to help." · "Food first," said Mara. "Always food first. Nobody builds anything on an empty stomach." · "the first thing they planted was the seed sack, though everybody was hungry for something faster" · *Spend now, eat later* · "Pim chose the forge, because spears cost least and hold the line while everything else is built." · the gate "open to anybody who would sit down and say what they wanted"; "the rota, with Mara's name once" · "Wend, the Works' scout now" · "They're the far companies, from over the mountains. The ones that never heard the Rust King's word." · "Somebody always was. Pim made sure of it." · "Tam drove the carts with a scar on his arm, and did not mind." · "Hush did not come back. On clear nights Juno saw one light, high on the mountain road" · "the Thief stayed wherever Wend stayed" · Ada, "a girl of about thirteen", "a bow over her shoulder and a bent notebook in her pocket", "six people from Bramley Cross, with spades" · "There's room," said Pim. · *Came back: six pairs of hands.* · "A store you keep feeds one wagon," said Mara. "A store you share comes back." · the whole cellar paragraph, word for word (Books 3 and 4 quote it) · "Mara," Pim said at last. "Come and look at this. I don't think it's for grain." · "But that is the beginning of another story."

**Live lines to restore:** "The Works had arrived at the Battlemage Keep with one wagon, one Heart, a cart of goats and a great deal of hope." · "by the end of the first week there were rows of green shoots" · "Pim looked at her for a long time, and then at Wend, who nodded." (before "There's room")

**Do not restore:** anything from the live epilogue's building list, costs, build orders, terrain rules, pegboard or "My brother cried".

**Ending:** the series' closing line.

---

## 3. The give-and-return loops, grown into full beats

Every loop has a gift on the page, a return in another form on the page, and someone who **names the link** in their own words. Two returns feed them on the road before the ford (Ada's bread, ch 7; the King's bread is at the Keep), and one trade does (ch 8, section 3b). The low point is after the wrong road (ch 6, *Keep: 2*): that is where the community they built into comes back for them.

| # | Gift | Ch given | Return | Ch returned | Who names the link | Effect on the food sum |
|---|---|---|---|---|---|---|
| 1a | Six sacks to Bramley Cross, given not sold (purse stays small; Keep's spare 3) | 4 | The village carries charcoal across the square to the cold forge, by hand; the proper band | 5 (band holds ch 9) | Ada: "You shared your flour. We share our fire." Dov: "That's the first of it coming back." Dov: "Bramley charcoal." (ch 9) | None (fire, not food) |
| 1b | (same gift) | 4 | Two more sacks of charcoal put on the goat cart "for your smith"; carried to the Hall and traded (3b) | 5, traded 8 | Ada: "Somebody always needs a fire." Mara, at the Hall, sees what the number stands for | +1 sack (oats) via the trade, ch 8 |
| 1c | (same gift) | 4 | Ada's twice-baked road bread, hidden under the chest, found at dawn after the wrong road, at the low point | planted 5, found 7 | **Mara:** "I kept three in case I was wrong. I was wrong. And it was the six that came back." Ledger: *Came back: one day's bread, from Bramley Cross. Keep: 3.* | +1 day's bread: no sack opened on day 7 |
| 1d | (same gift) | 4 | Ada and six people with spades dig the Works' second field; Ada comes to learn | 11 | Pim: *Came back: six pairs of hands.* Mara: "A store you share comes back." | After the road (the Keep's first year) |
| 2 | Half a loaf and a lit lantern to the Witch; a second loaf run back by Juno at dawn | 3 (and 4) | She relights the whole marsh; the road behind stays lit; the far company sees a lit road; the village's carts travel by night; a lantern for the Keep | 3, 9, 10, 11 | Mara: "She decided to light the rest." (3) Juno: "Half a loaf of bread. That's what that cost." (9) Juno laughs at the Witch's note (11) | None (from the day's bread) |
| 3 | Help to the Warden: "Count with me" | 8 | The plainest shield, "Share it well"; Tam takes the blow meant for Pim on it | 8, 10 | Tam, at the splint: "She said share it well." Mara: "All of it." | None |
| 4 | A cheer for the lonely Battlemage King | 10 | He lights the ford like noon; his Sunday bread | 10 | Dov: "Told you. It came back to us." | Supper on day 11: no Keep sack opened |
| 5 | Half a loaf to Hush (she refused bread in ch 5) | 10 | She leaves the first post lit; one light high on the mountain road | 10, 11 | Left quiet (for Book 3) | None (from the day's bread) |

**How Mara's words carry the loops:** "In case I am wrong" (4) → "It will come back to us." / "How?" / "I don't know yet." (Dov, 4) → she writes a return herself (7) and names it → "All of it" (10) → "A store you keep feeds one wagon. A store you share comes back." (11).

**Do not** let any return arrive without a gift we saw, or a gift go unanswered, except Hush's (left for Book 3).

## 3b. Trade (the author's new lesson)

The idea, for the writers: a thing is cheap where it is common and dear where it is rare, and each place has a reason. Carry something cheap from where it is common to someone who needs it badly, and they will reward it well. In the book it is always a story event, tied to **Mara learning what a number stands for**: *Charcoal: 2* in her Wood column means nothing at Bramley Cross and a mended ring at the Hall.

| # | What | Cheap at, and why | Precious at, and why | Ch | What was traded for what | Who sees why | Food sum | Book 4 echo |
|---|---|---|---|---|---|---|---|---|
| T0 | Flour (the lesson seen from the other side) | The Works: every valley mill grinding | Bramley Cross: the wheat failed and the miller left | 4 | The trader offers twice the price; Mara gives instead, sells none | The trader says it; Mara: "So a sack isn't worth a number. It's worth where it is." | −6 (given) | p16 share or sell at a good price |
| T1 | Charcoal | Bramley Cross: coppice woods and kilns; charcoal "to the roof", and no carts come to buy it since Hush's letter | The Bronze Hall: bare rock above the trees, no wood for a day's walk; no cart all year since the gate was locked; three cracked rims in the ring | 5 → 8 | 2 sacks of charcoal (a Bramley gift) for 1 sack of oats (oats grow on the Hall's cold terraces where nothing else will). The Warden offers more ("A cart would ask me twice that"); Mara: "Then we'll come back with more." | Mara works it out aloud; writes the trade on a different line from the gift | +1 sack (oats), eaten day 9 | p16 sell at a good price (Mara could ask a high price of someone desperate; she asks a fair one and starts a trade that lasts); p17 the back roads (honest books: the charcoal counted aloud by the Warden, the trade written plainly in the ledger) |
| T2 | Rune-stones | The marsh: the mud makes them; Juno cuts the runes; a copper each at the Works' market (plant ch 2) | The Keep: a mountain hill, no mud, no stones; the King has made one stone last for years (his thin fire, ch 10) | 2 → 10 → 11 | Juno's box for a winter of bread from the King's oven | Juno says why in one line (11) | Feeds the Keep's first winter (after the road sum) | p17 (fair dealing between neighbours) |

The optional epilogue line (a cart each autumn: charcoal down from Bramley, up to the Hall, oats home) shows trade as a network, which is goal 7 in another coat.

---

## 4. The food sum for revision-2 (it must add up; numbers on the page must match)

**Rule (ch 1):** a sack a day for the wagon, opened each morning for the day's bread. Archers carry their own food (ch 7). Goats eat grass. **A day fed by a return opens no sack.** A sack of oats counts as a sack. The seed sack is never food. Bread given from the day's loaves (the Witch, Hush, the bread in Mara's pocket) does not touch the sacks.

Piles: *Road* = days of road left including today if today's sack is not yet opened; *Keep* = the rest.

| Day | Ch | Event | Sacks after | Road + Keep | The line on the page |
|---|---|---|---|---|---|
| 1 dawn | 1 | 22 flour and the seed | 22 | 10 + 12 | "A sack a day: ten for the road, twelve for the Keep." and the ledger *22. One a day. Road 10. Keep 12.* |
| 1 | 2 | Day 1's sack opened; noon, 3 slide into the marsh | 18 | 9 + 9 | *3 lost. 18 left.* |
| 2–4 | 4 | One a day (days 2, 3, 4) | 15 | 6 + 9 | "Fifteen sacks, and the seed." "Six for the road. Nine for the Keep." |
| 4 eve | 4 | Six given to Bramley Cross; none sold | 9 | 6 + 3 | "Six to Bramley Cross... Given, not sold. Three kept for the Keep." *Shared: 6 sacks.* |
| 4–5 night | 5 | (Two sacks of charcoal put on the cart: Wood column, not food) | 9 | 6 + 3 | Hush: "Nine sacks. Six days of road. Three for a hill with nothing on it." |
| 5 | 5 | Day 5's sack | 8 | 5 + 3 | (optional) Mara at noon: *8.* |
| 6 | 6 | Day 6's sack; the day is lost; the road is now 11 days | 7 | 5 + 2 | *Lost: one day. One sack. Keep: 2.* |
| 7 | 7 | Ada's road bread is the day's bread; no sack opened | 7 | 4 + 3 | *Came back: one day's bread, from Bramley Cross. Keep: 3.* and "Another lost day would undo Ada's bread." |
| 8 | 8 | Day 8's sack | 6 | 3 + 3 | "One more day here, and the Keep would be back to two." |
| 8 eve | 8 | Trade: 2 charcoal for 1 sack of oats | 7 (6 flour, 1 oats) | 3 + 4 | *Traded: 2 charcoal for 1 sack of oats. Keep: 4.* |
| 9 morn | 9 | *THE KEEP: THREE DAYS* (before the day's sack) | 7 | 3 + 4 | "Three for the road. Four for the Keep." She cannot add **three sacks to four**. |
| 9 | 9 | The oats, as porridge, are day 9's sack | 6 | 2 + 4 | Pim: "Two days. Six sacks, and the seed. Everyone here." |
| 10 | (between) | Day 10's sack | 5 | 1 + 4 | — |
| 11 dusk | 10 | Day 11's sack opened that morning; half a loaf for Hush from the day's bread | 4 | 0 + 4 | "four sacks in the chest, all for the Keep, and the seed. One more than Mara had kept in case she was wrong." |
| 11 night | 10 | The Battlemage King's Sunday bread; no sack opened | 4 | — | *Bread: enough.* |
| Winter | 11 | The four sacks, the King's oven (paid in rune-stones), the carts' flour; the seed planted first | — | — | "Food first." |

**Check:** flour 22 − 3 spilled − 6 given − 9 opened (days 1–6, 8, 10, 11) = **4**. Oats +1 traded − 1 opened (day 9) = 0. Day 7 fed by Ada's bread. Eleven days fed: 9 flour + 1 oats + 1 returned day = 11. ✓ The seed is untouched.

**Two number lines change from revision-1, on purpose:** ch 9 "add two sacks to three" becomes "add three sacks to four" (the sentence otherwise word for word), and Pim's "Four sacks" becomes "Six sacks". Ch 10's "two sacks... both for the Keep" becomes "four sacks... all for the Keep". Ch 7's and ch 8's "one sack" lines change as in the table. Everything up to ch 6 is unchanged.

---

## 5. Hush

**One meeting before the ford: ch 5, midnight, Bramley Cross square** (section 2, ch 5, beat 2). Rules for the scene:
- She speaks in short, flat, polite sentences and never says thank you. Tired, good at her job, not frightening. No threats, no menace in the narration.
- She uses Mara's name (she read the road plan). She counts the wagon aloud, correctly. She says "Go home, Mara Quill. It would be easier." Mara: "Home is under water."
- Mara offers bread. Hush: "No."
- Hush puts out the post with the brass cup on her pole; Mara relights it with a match; Hush watches, does not put it out again, and walks up the hill road. That is the only thing she does on the page before the ford.
- Mara learns nothing she can use (not the Marshal, not the plan). Do not mention Wend, the fork or the pines. She must not be able to see the "W." note coming.
- The common word "hush" does not appear in this scene (only ch 1 and ch 10). Use her name, or "quiet", "still".

**Her traces, chapter by chapter**

| Ch | Hush | Kind |
|---|---|---|
| 1 | Hesper's report: red coat, a small hole in her hat where a bell used to be, a long brass pole; read Mara's road plan twice; said her name. The lane lamp out, a black thumbprint on the post | Reported |
| 2 | The cold lantern, door open, soot on the latch; the note in the Battlemage King's name, thumbprinted; the lights waking and going out in a line; a long thin shape on the skyline | Trace; glimpse |
| 3 | The Witch: a woman in a red coat with black on her thumbs said she came from the Works | Reported |
| 4 | Ada's letter "from the Gear Works", thumbprinted; Mara knows the thumb: "Hush had." The shut doors; no carts come to buy charcoal | Trace |
| 5 | **The meeting** at midnight; then the hill-road lights go out one by one: "She's just ahead of us." / "I know. I met her." | On the page |
| 6 | The "W." note, thumbprint on the back; the fork's lantern cold, which Mara does not notice | Trace (the failure) |
| 7 | Every light in the pines out; the Thief's report and her "with any style" | Reported |
| 8 | The Warden's letter, thumbprinted; the locked gate means no carts, so a cold forge (Hush's lie has a cost the trade undoes) | Trace |
| 9 | From the pass: one small figure with a long pole at the water's edge, the wave behind | Seen far off |
| 10 | **The second meeting** (section 2, ch 10, beat 8): "Hush now"; "Why must the Heart be quiet?" (she does not know); "To go home"; takes the half loaf this time; leaves the first post lit | On the page |
| 11 | She does not come back; one light high on the mountain road | Trace (for Book 3) |

---

## 6. Mara: what grows in her arc

The five lines stay (`mara-hero-journey.md`). What revision-2 adds, in order:

| Ch | Stage | What we now see |
|---|---|---|
| 1 | Wound, shown | The river over the granary step; the water line on the bakehouse wall at her shoulder; she does not look at it; Dov does. Her name over most of the rota, written while Pim watches |
| 2 | Refusal | "I am counting." The seed grabbed first, a reflex: she protects the future before herself |
| 3 | Threshold, flaw | Pim's hand out for the ledger, and Mara keeping it |
| 4 | Wound, told | The flood-winter speech, with one concrete picture; the line on the wall explained. She gives six, and keeps three "in case I am wrong" |
| 5 | Strain | Hush's "It would be easier" lands in a tired woman; "That is different." / "Is it?" She writes nothing new on her own line |
| 6 | **Failure, felt** | Tiredness first; the water meadows bring the flood back into the goat cart and she freezes; Pim's "You didn't ask me", held; the honest line; three sorrys on the page, Pim's last and hardest ("I know you're sorry."); "I'm not" |
| 7 | **More for her** | At dawn she asks Pim to help her check every sack: the wound met again and handled with someone. She has to ask four people to lift the chest. She finds the return and names it herself. She asks Wend what archers need, and sees a spearman in Dov. She asks the Thief. In the song she has no part and learns what the hum is for |
| 8 | Mirror | She tells a stranger her mistake. She loses the count at two hundred and Pim carries it. She sees what *Charcoal: 2* stands for, and trades fairly |
| 9 | **Change, earned** | "I am tired," said aloud for the first time (pays "I'm not"). She turns to ask Pim, and Pim has come. Key and ledger, warm from her neck; the rota with her name once; empty hands; the stopped hand at the pass |
| 10 | Proof | Beside Pim, not counting. She sees what Hush wants and what the King wants; she crosses the stones and asks. "All of it." *Home.* |
| 11 | After | "Food first" as advice. Her store line closes the giving theme |

The change in ch 9 is earned by four steps the reader has watched: she asked for help with the chest (7), she asked the Thief (7), Pim carried her count (8), and she said "Count with me" to someone else (8). Ch 9 is the first time she gives the whole job away.

---

## 7. The word spine (keep every taught chapter and callback)

From `word-schedule.json`. The review tool checks that each word appears in its taught chapter and in each callback chapter, inside its window. Growing a chapter must not remove one of these. The lines that carry them in revision-1 are listed; keep them, or put the word in another line of the same chapter.

| Word | Taught | Callbacks | Carrying lines in revision-1 |
|---|---|---|---|
| count | 1 | 2, 4 | ch 1 "counted the sacks", "Counting once"; ch 2 "I am counting"; ch 4 "counted again, and this time not alone" |
| ledger | 1 | 2, 5 | ch 1 "in the ledger"; ch 2 "She folded the note into the ledger."; ch 5 "Mara opened the ledger" |
| seed | 1 | 2, 6 | ch 1 the seed sack; ch 2 "Mara grabbed for the seed sack first"; ch 6 "Seed is next year's bread" |
| light | 2 | 3, 5 | ch 2 the road-lights; ch 3 "Light usually is", "A light kept on a bench"; ch 5 "the lights woke for the Heart" |
| share | 4 | 5, 8 | ch 4 "We could share", *Shared: 6 sacks*; ch 5 "We share our fire"; ch 8 "Share it well", "one shared" |
| scout | 7 | 9, 11 | ch 7 "That's what scouts are for"; ch 9 "the way a scout looks"; ch 11 "the Works' scout" |
| ring | 8 | 10, 11 | ch 8 the ring of shields; ch 10 "a ring with a gap is not a ring"; ch 11 "a ring of old gears" |
| ford | 9 | 10, 11 (late) | ch 9 "we stand at the ford"; ch 10 "They reached the ford"; ch 11 "At the ford they built a wall" |

Notes: "hush" stays out of the spine and out of the text except ch 1 and ch 10. Early uses of a spine word (a "ring of lanterns" in ch 3, "light the lamps" in ch 1) do no harm. Do not add glosses beyond "ford" (Wend, ch 9) and Sela's band in speech.

---

## 8. Shared facts (both writers keep these identical)

Everything in bones 5.1 to 5.9 and revision-1 still holds, except where this list changes it. New or changed canon:

**People and words**
1. Hush: red coat, a small hole in her hat where a bell used to be, a long brass pole with a little brass cup on the end (the word "snuffer" is not used), black lamp soot on her thumbs. She/her. Never says thank you.
2. The Bramley baker: unnamed, she/her, "flour to her elbows". Ada Odell: about Pim's age (eleven or twelve), keeps a tally; "about thirteen" in ch 11.
3. Tam's arm: cracked at the ford, splinted by Sela on the near bank (ch 10); the scar (ch 11).

**Ch 5 → ch 7 (G1 plants, G2 pays)**
4. At noon on day 5, Ada asks Tam: "Does anybody ever lift that chest?" Tam: "Not since the valley. It takes four of us." Ada: "Good." The hiding is not shown.
5. The bundle: oilcloth, in the straw under the grain chest in the goat cart. Inside: twice-baked road bread, "baked twice so it keeps", one day's bread for everyone on the wagon. The note, in Ada's tally hand: *For when you are low. 1 day. Counted twice. Ada.*
6. Ch 6: at the water meadows, water comes up through the goat cart's boards and in at the bottom of the grain chest. Pim carries the seed sack up onto the wagon bench. At the fork Dov says "Water's in the chest." Mara: "In the morning. In the light."
7. Ch 7, dawn of day 7: Mara and Pim check every sack; one damp corner, none spoiled. Lifting the chest takes four: Dov, Sela, Tam and Pim. Mara: "I kept three in case I was wrong. I was wrong. And it was the six that came back." Ledger: *Came back: one day's bread, from Bramley Cross. Keep: 3.*

**Trade**
8. Bramley Cross has coppice woods and charcoal kilns behind the mill; charcoal "to the roof"; no carts have come to buy it since Hush's letter. (This replaces revision-1's "the last of its charcoal" in ch 5.) Ada: "You can't eat charcoal."
9. Ch 5: two sacks of charcoal go on the goat cart "for your smith". Ada: "Somebody always needs a fire." Ledger, Wood column: *Charcoal: 2 (Bramley, given).*
10. The Bronze Hall stands on bare rock above the last of the trees; oats grow on cold terraces below the gate; its forge has been cold all year; three shields in the ring have cracked rims.
11. Ch 8 trade: 2 sacks of charcoal for 1 sack of oats. The Warden: "Name your price." / "A cart would ask me twice that." Mara: "Then we'll come back with more." Ledger: *Traded: 2 charcoal for 1 sack of oats. Keep: 4.* and, separately, *Shield: 1, given.*
12. The oats are eaten as porridge on day 9; that morning no flour sack is opened.
13. Rune-stones come out of the marsh mud; Juno cuts the runes; a copper each at the Works' market (ch 2). The Battlemage King's crown holds one rune-stone worn almost to nothing; his fire is thin (ch 10). In ch 11 Juno's box pays for a winter of the King's bread.

**Ch 1 and the wound**
14. The river has been over the granary's bottom step twice since spring. The water line on the bakehouse wall is at Mara's shoulder. The flood winter was three winters ago: one count, in a hurry, alone; the bottom shelf the water had spoiled; nine days of thin soup.
15. Pim, ch 1: "Hearts don't get hungry. They get tired."

**Hush's meeting (ch 5) → the ford (ch 10)**
16. Hush to Mara: "Nine sacks. Six days of road. Three for a hill with nothing on it." / "Go home, Mara Quill. It would be easier." Mara: "Home is under water." Bread offered; "No." The post relit by Mara with a match, left lit. In ch 10 Hush takes the half loaf and answers "To go home."

**The numbers on the page** (section 4): *3 lost. 18 left.* (2) · Fifteen; six and nine (4) · six given, three kept (4) · Hush's nine/six/three (5) · *Keep: 2* (6) · *Keep: 3* (7) · "back to two" and *Keep: 4* (8) · "Three for the road. Four for the Keep." "three sacks to four"; "Two days. Six sacks, and the seed." (9) · "four sacks in the chest, all for the Keep, and the seed" (10).

**Ledger lines in order** (for continuity): *Sela: one hammer* · *Hush* · *the Keep* ? · *3 lost. 18 left.* · *Tam: a spare spoke* · *Hush: says she is from us.* · *hungry* · *Shared: 6 sacks. Eaten by many hands. Enough.* · *Charcoal: 2 (Bramley, given).* · *heat, time, two hands.* · *Sleep: some. Help: yes. Pim: yes.* · *Lost: one day. One sack. Keep: 2.* · *Came back: one day's bread, from Bramley Cross. Keep: 3.* · *bows behind spears* · *Through the pines. Lost: nothing.* · *Traded: 2 charcoal for 1 sack of oats. Keep: 4.* · *Shield: 1, given.* · Mara's sleep lines · *Sleep: Mara. Good.* · *Bread: enough. And everyone was counted.* · *Home.* · *Now what?* · *Spend now, eat later* · *Came back: six pairs of hands.*

**Unchanged and easy to break:** Ivo and Pim are they/them; Hush, the Witch, the Warden, Wend, the Thief, Ada, Sela, Juno and the baker are she/her. "the Battlemage King" in full wherever the Rust King could be meant. The Book 4 choices stay as in revision-1-notes (p11, p19, p16, p18, p10/p17, p15), each with both options aloud and the cost on the page. No Book 4-only names (Lew, Bartle, Linnet, Thorne, Rook, Greaves, Holm). No Crossing, bridge, Bell Keeper or Lord of the Pines.

---

## 9. Seams between G1 and G2

- G1 ends ch 6 at night at the fork, with "Water's in the chest" said and Tam's line last. G2 opens ch 7 at dawn at the same fork.
- G2's ch 7 depends on G1's ch 5 (Ada's question) and ch 6 (wet chest). G2's ch 8 depends on G1's ch 5 (two charcoal sacks in the Wood column) and ch 4 (the trader's "worth where it is" thinking). G2's ch 10 and 11 depend on G1's ch 2 (rune-stones a copper each) and ch 5 (Hush's "Go home" and "No").
- If either writer must change a fact in section 8, write it at the top of a hand-off note for agent H; do not change it silently.

## 10. Open decisions (with recommendations)

1. **The Keep starts with four sacks, not two.** *Recommendation:* keep four. It makes the returns and the trade visible in the sum, and "one more than Mara had kept in case she was wrong" is the giving lesson in a number. The ford's tension was never about the Works' food; the King's bread still makes *Bread: enough.* true.
2. **"add two sacks to three" becomes "three sacks to four".** *Recommendation:* accept. The easier sum shows her tiredness more, not less.
3. **Rune-stones from marsh mud.** Bones calls them "Juno-made"; this plan says the mud makes the stones and Juno cuts the runes. *Recommendation:* the lead checks Book 3 ch 2 (Juno's father, the causeway) and Book 4 p19 before revision-2 is merged.
4. **Bramley's charcoal is plentiful** (was "the last of its charcoal"). *Recommendation:* accept; it is the reason the trade works and costs nothing in the plot.
5. **The optional epilogue trade line** and the **optional Anselm line in ch 7.** *Recommendation:* writers include them only if the chapter is under its upper range; phase 5 decides.
