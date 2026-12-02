# Book 4: The Newcomer, bible

A choose-your-own-adventure in 50 pages (Option D, `outline-drafts/outline-d-one-life-many-trades.md`). The plan, every page and
every choice, is the `pages` block of that outline; `tools/lore_cyoa.py` checks the plan and the written pages against each other.

## How it is told
- **Second person, present tense:** "You hear it before you see anything." The reader is "you" and is never given a name, an age in
  numbers, or a pronoun. Everyone else is told about with "said Name" in the present: "says Oda".
- **The reader's own words** are few, and the narrator reads them (speakers.json marks them `Narrator`).
- **Every page ends in a choice.** The choices are buttons on the Lore page, not read aloud. A choice that needs something the reader
  does not have is shown greyed, with what it needs ("Needs spear 2, or defence 3").
- **The sheet is hidden numbers** (Health, Strength, Dexterity, Defence, Intelligence, Charisma; nine skills; coins; things carried; trust
  with the Works and with the Horde folk; good and evil, law and chaos). The page "Your sheet" shows it in words. No dice.
- **Gore is allowed, kept short:** a wound is named and the story moves on (pages 5, 25, 28, 47).
- **Endings:** eight that reach the end of a life (39 to 46), four that end it early (47 to 50). Every ending offers "go back to the
  last knot" and "start a new life".

## When, and how old you are (changed in version 8, 2 December 2026)
The newcomer is the same age from the first page to the last: a kid learning a trade. The whole book runs over about a year, at the same
time as Campaigns 1 to 3; nobody grows old, and a reader never dies of age. Endings are a calling or a person found, "to be continued".
| Pages | When | What the page says |
|---|---|---|
| 1 to 10, 51 to 67 | The first weeks, in Cogsworth Meadow | You are new; the wall, the pegboard, the market |
| 209, 11 | End of the first season | The Heart leaves the meadow for the Gear Works |
| 12 to 21, 68 to 112 | The second season | The Works; the long road to the Battlemage Keep |
| 210, 22 | High summer | The gate opens under the Keep |
| 23 to 30, 113 to 132 | A summer of war | The Gate War |
| 211, 31 | Autumn | The truce |
| 32 to 37, 133 to 189 | The next winter | The settled valley, the hospital, the far ring |
| 212, 38 | The turn of the year | The second tick; the lanterns on the hill |
| 39 to 46 and all endings | About a year in | A calling, or someone found; to be continued |

Book 3's epilogue says Teodor wrote that the newcomer came "on the morning the Heart first ticked". Page 1 answers it: "That is nearly
true. It is the first morning you hear it." Book 1's epilogue (the stranger at the gate who asked a great many questions) is page 1 seen
from the outside.

## People (new in book 4)
| Name | Pronouns | Page | Who |
|---|---|---|---|
| Sergeant Thorne | she/her | 2, 5, 11, 39 | Hands out spears at the meadow wall; a scar across her chin. "Point goes towards them. That's the whole lesson." |
| Captain Rook | he/him | 2, 6 | A young captain at the meadow wall who asks for a scout. |
| Linnet | she/her | 4, 10 | A girl with flour on her nose who shows the newcomer how to eat in the meadow. |
| Bartle | he/him | 4, 10 | The meadow's miller; a beard like a haystack; pays a penny a sack. |
| Grub | he/him | 6 | A young Horde scout, not very good at it. |
| Crow | he/him | 8, 14, 21 | Keeps the grave field behind the hill; keeps the black book of grave runes and never says them. |
| Arn | he/him | 8 | A soldier dying of an axe wound, who keeps asking if the wall held. |
| Captain Greaves | she/her | 12 | Captain of the Works' guard. |
| Sergeant Holm | he/him | 15 | A sergeant on the Heart's wagon. |
| Lew | he/him | 15 | A farm boy in the wagon guard. |
| The paymaster | he/him | 4, 9 | Baron Brassback's paymaster, buying bread for the friendly Horde companies. |
| Minor voices | | 13 to 43 | The girl in the yard (she), the raider (he), the quartermaster (he), the head healer (she), the trainee (she), the thin man (he), the pourer (she), the councillor's son (he), the old farmer (he), the young Horde man (he), the Horde captain (she), the young healer (she). |

## People who return (and where they are in book 4)
| Name | Pronouns | Pages | Where they are now |
|---|---|---|---|
| Ivo | they/them | 3, 8, 11 | Grown, beside Oda and the wounded; reads the Works' letter. |
| Oda | she/her | 3, 7, 11 | Keeps the Keeping Wheel; teaches the pegboard. Very old by page 11. |
| Tomas | he/him | 1, 14 | The man with the stone cart (book 1). |
| Mara Quill | she/her | 12, 13, 16, 24 | A small girl when the Heart reached the Works; then its bookkeeper (book 2); old, with spectacles on a string (book 3). |
| Sela Brand | she/her | 13, 18 | The Works' smith. |
| Juno Reyes | she/her | 19 | A rune-reader from the marsh (book 2). |
| Brother Anselm | he/him | 15 | Walks beside the Heart's wagon. |
| Pim | they/them | 22, 38 | Keeps the Works' ledger at the Keep; hears the second tick (book 3's epilogue). |
| Tobin, Hal, Ada, Dunya, Osric, Sefa, Pell | as book 3 | 23, 25, 29, 30, 32 | Book 3's squad; Hal stays on the bell road; Dunya keeps the Stone Gate after the truce. |
| Bea | she/her | 26 | The frozen trainee of book 3; here, in the newcomer's batch. |
| Captain Clatter | she/her | 24 | Her riders are hired by the Works (book 3). |
| The Ash Wizard | he/him | 27 | Lays the cloud for the night on the hill (book 3). |
| Shadow Lisk | he/him | 27, 36, 44 | Finds the rings; found by the newcomer at the twelfth. |
| The Iron Captain, Gate Captain Teodor | she/her; he/him | 23 | The Iron Wall, and Teodor's shield ring in the dark. |
| The Rust King, Captain Rivet | he/him | 31, 38 | The truce; the King asleep by the Heart, Rivet with the biscuits. |

## Places (new in book 4)
- **The grave field** behind the meadow hill, and the Horde's pit under the old battlefield below the wall.
- **The rune-readers' tower** at the edge of the Wizards' Marsh.
- **The Reed Sea:** a wide flat marsh past the Stone Gate, where nobody rules (the dark road's land).
- **The eleventh ring:** far out in the Horde's old land, of greenish stone, older than the gate: the one of Lisk's eleven that ticks in time with the Heart.

## Names said aloud
New names checked against every name in books 1 to 3: Thorne, Rook, Linnet, Bartle, Grub, Crow, Arn, Greaves, Holm, Lew. Greaves
replaced "Orla" (too close to Oda, one page apart).
