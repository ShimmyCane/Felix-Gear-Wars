# Speed read for the Lore books (research and build notes)

Status: built on the Lore page (all four books), tested headless at 390, 768 and 1180 px. Not yet tested with readers or on an iPad.

## What the reader asked for

- Words shown one at a time, in a fixed place, so the eyes do not have to travel.
- One letter in each word marked (red, and/or underlined), where the eye should land.
- A guide line under the word, as an option.
- Each option switched on or off on its own.
- It is its own mode, separate from the narration: the words go at a set speed, from slow to fast.

## Research behind the approach

- **Rapid serial visual presentation (RSVP)** shows one word at a time in the same place. It removes eye travel between words. The reading-app patents and articles all rely on it. Sources: [Rapid serial visual presentation, Wikipedia](https://en.wikipedia.org/wiki/Rapid_serial_visual_presentation).
- **Optimal recognition point (ORP)**: normal fixations tend to land near the centre or slightly left of a word. Apps such as Spritz centre each word on that letter. Sources: Di Nocera and Ricciardi, 2018 ([PDF](https://iris.uniroma1.it/retrieve/e3835320-f382-15e8-e053-a505fe0a3de9/Di-Nocera_Rapid_2018.pdf)).
- **The position rule in the build**: about a third of the way in, in whole letters. Longer words sit further along. This follows the patent summaries, which say that the optimal position is left of centre for words longer than three letters, and that the right side should stay short for long words. Source: [US8903174B2](https://patents.google.com/patent/US8903174B2/OSRAM). The patent says the word-position work was not applied to RSVP, so treat the rule as a starting point to test, not a settled fact.
- **Comprehension is the risk.** Di Nocera et al. (2018) compared conventional RSVP with a Spritz-style app on a whole novel, measuring comprehension, fatigue and eye behaviour. Their title says inferential comprehension suffers as speed rises. Source: the same PDF.
- **Speed limits**: Primativo et al. (2016) note that Carver proposed about 300 words a minute as an optimal rate after long practice, and that RSVP reading-speed estimates vary a lot between studies. Source: [Primativo et al., 2016](https://discovery-pp.ucl.ac.uk/id/eprint/1491263/1/Primativo%20et%20al%202016%20Perceptual%20and%20Cognitive%20Factors%20Imposing%20Speed%20%20Limits%20on%20Reading%20Rate%20VOR.pdf).
- **Unverified**: a paper titled "Modern Speed-Reading Apps Do Not Foster Reading Comprehension" is cited on the RSVP Wikipedia page. It was not opened, so its findings are unknown here.

Take-away: the approach is well supported for quick reading of short text. Whether it helps understanding of a whole story for children is not established. Keep it as an option, default off, and check with the readers.

## What was already in the family

- **Voice** (speed read on the story shelf): one word at a time, the focus letter in red, a progress bar, sentence-level back step, and a words-a-minute slider from 100 to 600. Its delays add time for long words and for sentence and paragraph ends. Code: `js/app.js` in the Voice repo, the speed-read section.
- **Lore reader**: paragraph times from the narration (`audio/lore/<book>-chNN.json`). The words inside each paragraph were not timed before.

## What was built (Lore page, `lore.html`)

- **Settings, "Speed read" panel**: the on/off switch, red letter (on by default), guide line (on by default), and words a minute (100 to 500, default 250). All remembered on the device.
- **Panel above the text**: the word in three parts, the focus letter in red and the guide line under it, and buttons for word back, play or pause, and word forward. It sticks to the top while the reader scrolls.
- **Timer**: the words go at the set speed, with extra time for long words, sentence ends and new paragraphs. Play and pause control it, and word back and forward step through it.
- **Narration and speed read do not run together.** Turning speed read on pauses the narration. Starting the narration turns speed read off.
- **A tap on a paragraph** starts the words at its first word.

## Limits

- The speed is a set rate, not the reader's own pace. Long words get a little more time, but nothing else adjusts to the page.
- The panel's sticky position depends on the page's layout, which was only checked in headless Chromium.
- No one has read with it yet. Ask the readers whether the red letter, the guide line and the speed feel right, and whether the default 250 words a minute is too fast for them.
