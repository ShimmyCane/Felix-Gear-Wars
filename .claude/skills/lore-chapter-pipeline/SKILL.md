---
name: lore-chapter-pipeline
description: Take a lore chapter from draft to published text, to the Lore page and to narration audio, in Felix Gear Wars. Use when asked to draft, review, publish, record or update a chapter of a lore book (book 1, book 2, or the book 3 drafts), or to rebuild the Lore page data.
---

# Lore chapter pipeline

Chapters move through four stages. Each has one tool, and the stages do not skip ahead.

## Stages

1. **Draft and review (internal).** Work only in `lore/books/<book>/drafts/` and `reviews/`. Draft 2 and draft 3 are the usual passes; a review file sits next to each draft. Nothing here is published, and nothing here is read aloud.
2. **Publish.** `python3 tools/publish_lore.py <book> --note "what changed and why"`. It takes each `chapter-NN-draft-3.md`, archives the version it replaces to `published/archive/vNNN/`, and writes `published/current/` and `published/history.md`. Use `--dry-run` first to see which chapters would change, and `--list` for the history. A publish with no changes does nothing.
3. **Build the Lore page data.** `python3 tools/make_lore.py`. This reads `published/current`, the audio that exists, and the picture prompts (`illustrations.md`), and writes `js/lore_data.js`.
4. **Narrate.** `python3 -I tools/make_lore_voice.py --model <dir> --book <n> [--force] [chapters...]`. It records from the published text, one paragraph at a time, and skips chapters whose text has not changed. The model stays outside the repo (setup is in the header of `tools/make_voice.py`).

After stage 3 or 4, check the Lore page in a headless browser (see the `headless-page-check` skill): the chapter loads, the audio file exists, and the picture prompts show.

## Rules

- **Only published text is narrated and shown.** If a draft is fixed, publish it before recording.
- **Section breaks** (`---`, `***`) are not spoken and not shown as paragraphs. Both tools skip them.
- **Archives are history.** Never delete `published/archive/`. Going back in time means reading an archived version, not editing it.
- **Audio is cheap to redo.** It is safe to re-record a chapter after a publish; `make_lore_voice.py` skips the ones that did not change unless `--force` is passed. A new recording replaces the old one; never copy old clips into an archive folder (git keeps the past).
- **Book names:** "Book N" is correct for the lore. The game calls the same numbers "Campaign N"; do not mix them.
- **Privacy:** first names only, no real people or places.

## Checks before publishing

- The chapter reads at the right level for its book (book 1 for young readers; book 2 for second to fifth grade). The reading-level script is rough; use it as a guide.
- Names and facts match the bible (`lore/books/<book>/bible.md`) and the chapter before and after.
- Each chapter's game echo in the book's arc still holds after the edit.

## Where things live

- `lore/books/<book>/arc.md`, `bible.md`, `beats.md`: the plan.
- `lore/books/<book>/drafts/`, `reviews/`: internal.
- `lore/books/<book>/published/current/`, `published/history.md`, `published/archive/`: published.
- `lore/books/<book>/illustrations.md`: picture prompts (read by `make_lore.py`).
- `audio/lore/<book>-chNN.mp3`: narration.
- `lore/books/PUBLISHING.md`: the longer rules.
