# Publishing the chapter books

## Two kinds of text
- **Internal:** everything in `drafts/` and `reviews/`, plus the outline drafts and schematics. These are working files. Talk
  about them freely here, and they stay here.
- **Published:** everything in `published/current/`. This is what the Lore page shows and what the narrator reads. Each
  publish is kept.

## Publishing
```
python3 tools/publish_lore.py 1 --note "what changed and why"
python3 tools/publish_lore.py 2 --note "..."
python3 tools/publish_lore.py 1 --dry-run     # see which chapters would change, without publishing
python3 tools/publish_lore.py 1 --list        # the history of published versions
```

A publish takes each chapter's final draft (`drafts/chapter-NN-draft-3.md`) and makes it the current published version. The
version being replaced moves into `published/archive/vNNN/`, and a line is added to `published/history.md`. Nothing is
deleted. If nothing has changed, the tool says so and does nothing.

## Going back in time
- `published/history.md` lists every version with its date and note.
- `published/archive/vNNN/` holds the full text of that version.
- Git history holds the same texts too, if you want the diff.

## Audio
Audio is recorded from the published text (`tools/make_lore_voice.py`). It is expensive, so it is safe to throw it away and
record again after a publish. The narrator re-records any chapter whose text has changed.

## Order of work
1. Draft and review inside `drafts/` and `reviews/` (internal).
2. Publish with a note. This archives the old version.
3. Rebuild the Lore page data (`python3 tools/make_lore.py`).
4. Record audio if the text changed (`python3 -I tools/make_lore_voice.py --model <dir> --book N`).
