# Editing a children's book: approaches, and what to hand to scripts

A short research note on how children's picture books and early readers get edited, what is easy to automate, and what still needs a person. Written for Book 1 (read-aloud, ages 5 to 8) and reusable for Books 2 to 4.

## What the sources say

- **Read it aloud, and have someone else read it.** Practitioners agree that a picture book is a spoken text, so the manuscript should be read aloud throughout revision. A listener who stumbles or pronounces a word differently is pointing at a fix. ([Writer's Digest, 6 Tips for Revising Picture Books](https://writersdigest.com/whats-new/6-tips-for-revising-picture-books); [Ahrens, Revising Picture Books](https://ira.lib.polyu.edu.hk/bitstream/10397/90446/1/Ahrens_Revising_Picture_Books.pdf))
- **Breath test.** If you run out of breath mid-clause, rewrite the line. Some guides add a "5x read-aloud" test: read the whole text aloud five times in a row. ([Writers.com, how to write a children's picture book](https://writers.com/how-to-write-a-childrens-picture-book); [Juliet Clare Bell, editing a picture book manuscript](https://www.goodreads.com/author_blog_posts/2692710-the-clue-is-in-the-name-editing-your-picture-book-manuscript-making-ev))
- **Developmental edit first, line edit second.** The common order is story core first (a logline to keep focus), then structure, then sentences. Line-level cleanup before the story is settled is wasted effort. ([Writer's Digest](https://writersdigest.com/whats-new/6-tips-for-revising-picture-books); [Reedsy, rewriting children's books](https://reedsy.com/blog/rewriting-childrens-books/))
- **Cut hard.** Editors often push a first draft down by about half. Picture-book length guides cluster well under 1,000 words, and many successful books are under 500. These are rules of thumb, not standards; check each publisher. ([Writers.com](https://writers.com/how-to-write-a-childrens-picture-book); [Reedsy](https://reedsy.com/blog/how-to-write-a-childrens-picture-book/))
- **Compare with what is published.** One children's editor's advice is to read current books for the age group and weigh voice, plot, length and theme above sentence structure and vocabulary. (for a general list of traps, see [Dummies, editing out common writing traps](https://dummies.com/article/academics-the-arts/language-language-arts/writing/edit-out-common-writing-traps-in-your-childrens-book-manuscript-169861))
- **Readability scores measure the wrong thing for read-alouds.** Scores like those in Word or Hemingway measure word frequency and sentence length. They do not measure decodability or whether a child can follow the meaning. Use them as a flag, not a grade. ([Education Week, 2026](https://www.edweek.org/teaching-learning/how-should-teachers-select-books-for-young-readers-hint-its-not-just-decodability/2026/06); [Scholastic, decodable books](https://education.scholastic.com/content/dam/education/resources/decodable-books-evidence-based-literacy.pdf))
- **New words need support in context.** The usual advice is to allow higher words as long as the sentence around them explains them. A decodable text only works if the child has been taught the pattern; a read-aloud does not have that constraint. ([Colorado literacy, decodable text](https://www.cde.state.co.us/coloradoliteracy/decodable_leveled_text); [Writer's Digest, stories children can actually read](https://writersdigest.com/be-inspired/how-to-create-stories-that-children-can-actually-read))
- **Rhyme and page turns.** Sloppy or forced rhyme undermines the read-aloud, and picture-book text shares the page with illustrations. One guide suggests that a page-turn beat should fall on most of a 14-spread book's spreads, so the turns carry the story. ([Writers Digest](https://writersdigest.com/whats-new/6-tips-for-revising-picture-books); [Publishers Weekly tips](https://www.publishersweekly.com:443/picbooktips))

The sources are mostly author blogs and vendor pages. The research strands (read-aloud, decodability) are firmer than the editing advice, which is anecdotal.

## The approaches, roughly in the order they pay off

1. **Read-aloud pass (human).** Read the chapter out loud, once, with a child if possible. Mark every place you stop to breathe, trip, or re-read. This cannot be outsourced, but the script can point at the marks: long sentences, long clauses, and stacked "and"s.
2. **Structure pass (human, with a checklist).** Is the story's want stated early? Does each chapter change something? Does the ending pay off the start? This is judgement. The script can count the chapter-end patterns and the repeated devices (see below), so the human looks at the right places.
3. **Line pass (mostly scripted).** Counts, long sentences, stock words, repeated phrases, repeated words within a page, names and pronouns. Most of this is mechanical.
4. **Vocabulary pass (scripted, then human).** Track taught words, their callbacks, and gloss sentences. The schedule already does this for Book 1.
5. **Continuity pass (scripted).** Names, objects, and who has what. A small script can list every named object and where it appears.
6. **Audio pass (human, last).** Record only after the text is settled. Check the narration file list is current.

## What to hand to scripts first (easy, repeatable, checkable)

These are the approaches that are cheap to automate, and they need no judgement to run. Most already exist in `tools/review_book1.py` and `.js`.

| Check | What it does | Status |
|---|---|---|
| Word count per chapter | Against the target range | Done (review tool) |
| Long sentences | Sentences over 30 words, shown with their first 80 characters | Done |
| "very" and stock words | Counts, as a signal only (the review passes say "a signal, not a target") | Done |
| Word spine | Taught and callback placement per word | Done |
| Gloss sentences | Counts "X is/are Y" sentences that define a word; flags when there are more than the brief allows | Next |
| Chapter-end devices | Looks at the last sentence of each chapter for distant-sound or "far away" endings and counts repeats | Next |
| Repeated words on a page | Flags a content word used twice in one paragraph (for example "glow" twice in one sentence) | Next |
| Dialogue tags | Counts "said" versus other tags and flags runs of three or more lines with no tag | Next |
| Readability flag | Flesch-Kincaid grade and average sentence length per chapter, as a flag only | Next |
| Motif counter | Counts a chosen image word across the book (bell, lantern, gear) and lists where it appears | Next |
| Names and pronouns | Lists named characters with their first chapter and the pronouns used near them | Next |
| Spread splitter | Splits the text into likely page spreads (about 30 to 40 words each) and shows where page turns fall | Later |
| Read-aloud text export | Writes a plain text file with breath marks at long sentences, for reading out loud | Later |

## What stays with a person

- Whether the story's want and cost are clear.
- Whether a joke lands, and whether a line is kind or cute.
- Whether a gloss sounds like a character or a dictionary.
- Whether a child follows a scene by ear.
- Whether a chapter is short because it is done or because it is thin.

## Suggested order to build

1. **Gloss and chapter-end checks.** They match the problems in the spark notes (18 gloss sentences; faraway endings in ten chapters) and can run on the revision today.
2. **Repeated-word and dialogue-tag checks.** Quick to write, and they catch small clumsy sentences that a read-aloud reveals.
3. **Motif counter and names check.** They support the continuity list.
4. **Readability flag and spread splitter.** Useful later, when the text is close to final.

Each script should print signals only, never change the text, and write a CSV next to the book's planning files, as the review tool does. The shared word schedule stays the single source for word rules, so the Python and Node versions can produce the same output.

## Next step

I can write the first two (gloss and chapter-end checks) in both Python and Node, with the same output, and run them on `planning/revision-1`. Nothing is published, and the live text does not change.
