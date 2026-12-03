# Book 4, versions 8 to 15: lessons learned (2 December 2026)

What changed in this stretch: the book moved from "one life, many trades, years pass" to a year-long book of ten major roads (three good,
three neutral, three evil, one dancer), 162 endings in four buckets, redemption and softened-warrior arcs, 20 side branches, special endings
at the end of two branches, a story editor, a reading copy, and the sampled version 2 report. From 185 pages to 502, all of them readable.

## What went wrong, and the fix

1. **A loop shipped for four versions.** Page 184 (The Fever Year) went back to small knot 211, which is before knot 31, and page 184 sits after
   it, so a reader could circle for ever. It was in v11 to v14. The full road walk would have found it, but the walk had become too slow to run,
   and 30 random headless readers never happened to circle. *Fix:* `tools/cyoa/cyoa_v2.py` now looks for loops directly (`find_cycle`) and the
   report says `LOOP:` if there is one. Every rewire gets a loop check, and a back-link always goes to a page the reader has not passed.
2. **The exact check stopped being usable, and nothing replaced it for a while.** The full walk grew with every knot (over ten minutes, then out of
   memory). *Fix:* version 2 samples readers (seconds) and checks reachability, dead ends and loops separately. Keep the exact walk for small books.
3. **Reserved ids collided.** The road outlines reserved ids 340 up for side branches, then 340 to 353 were used for new endings. *Fix:* when a
   range is reserved, write it down in one place and check new ids against it; the first branches moved to 540 to 547. (A `reserved` list in the
   config would let the editor refuse a clash.)
4. **Shell backticks ate words from a document.** A heredoc with backticks ran the file names in them as commands, so `endings.md` lost
   `endings-v8.json` and `v8-map.md`. *Fix:* write documents with the Write tool or a quoted heredoc (`<<'E'`), never an unquoted one, and read back a sample.
5. **Invented names clashed with retired ones.** A new character was called Wren, which `tools/lore_check.py` keeps on its RETIRED list. *Fix:* check
   a new name against `RETIRED`, `lore/cast.md` and `tools/lore_voices.json` before writing it (the check caught it before publishing).
6. **Stale speaker fixes blocked a publish twice.** Rewriting pages 115 and 66 left old narrator fixes pointing at lines that no longer existed.
   *Fix:* after rewriting a page, search `speakers.json` for its number.
7. **Gating the special endings behind branches collapsed them to under 1% of readers.** The first design put the rare endings at the end of one
   side branch: each step had a small exit chance, and they multiplied. *Fix:* work backwards from a funnel (entries, then each step's pass rate,
   then the ending), make the chain pages have no exits, give the way on two differently worded choices against one way back, and give the entry more
   doors. Plan the share and the length together: more pages in a chain lowers the share unless the pass rate rises.
8. **Moving readers moved the other buckets.** Every softening or redemption door lifted the happy bucket and lowered the rest. *Fix:* change one
   lever at a time and re-read the whole table; tags (the `arcs` in the config) beat guessing.
9. **Placeholder choice text is not a stub.** The first 80 side-branch pages had generic wording ("Take the careful way: ...") and placeholder
   stat effects. They read as stubs, which is the point, but they are not ready for audio. *Fix:* mark them as sketches (done) and write them before recording.
10. **Ambiguous words in dictated messages cost turns.** "Red" meant read, "Jason" meant JSON, "notes" meant nodes, "the order of games" probably meant the
    page order, and "call the options B and C" meant the buckets. *Fix:* state the reading in the first line of the reply and carry on; ask only when the
    two readings lead to different work.
11. **A long command chained after a publish was interrupted.** Publishing, then regenerating four artifacts, then a headless run was one command; the
    publish ran and the rest did not. *Fix:* run a publish alone, check it, then regenerate.
12. **An artifact that fetched its own data file got a 403 for the reader.** The "taste" page loaded `pages.json` beside it; it worked from a local server
    and failed in the published viewer. *Fix:* make a shared page self-contained (data inline in the HTML) unless the viewer is known to serve sibling files, and
    test the published link, not only a local server. `tools/make_archive.py` builds the self-contained copy.
13. **Two buttons to one page.** On the third page of each side branch both choices led to the same next page and only changed the character; the labels were
    generic and, on page 486, did not match the text. *Fix:* a choice should change what happens, or it should not be a choice. The bolder button now leads to its own short
    consequence page with a way back (version 20). When a choice has only a stat effect, say so in the wording (or merge the buttons).
14. **A word in a button can quietly move the numbers.** The reader model gives a choice more pull when its words include "back", "give" or "share" (doing right). Changing "Go back to"
    to "Return to" lifted the special endings from 8% to 16% of readers. *Fix:* when a mix moves for no reason, read the wording of the buttons involved.

## What worked well

- **Measure, then change.** Sampling readers gave the bucket table in seconds, which made it possible to tune redemption (22% to 58%) and softening
  (55% to 65%) by wiring and needs rather than by argument.
- **Tags in a sidecar.** `story-meta.json` (road, bucket, arc, branch) let one file drive the report, the schematics, the editor colours and the
  reading copy.
- **Generated artifacts.** The reading copy, the roads schematic, the branch chart and the report all come from scripts, so they cannot drift from the tree.
- **A map you can edit.** The story editor made moving, linking and adding pages quick for the author, and exports the tree back.
- **Showing it.** Headless screenshots caught the awkward layout (the wrong act column for pages with shortcuts) before the chart was shown.
- **Small, named PRs, merged only when asked.**

## Process to keep

- After any wiring change: loop check, reachability, dead ends, then the bucket and arc tables (`python3 -I tools/lore_cyoa.py v2`).
- Reserve id ranges in a file and check new ids against it.
- Write documents with the Write tool; print a sample back.
- Check new names against RETIRED, the cast and the voices file.
- One lever per tuning step; re-read all of the table.
- Publish alone, check, then regenerate.
- State the reading of an ambiguous request in one line, then act.

## Still open

- Write the 20 side branches (and their 60 chain pages and 20 bridge pages) in full; they are stubs.
- Wire the 13 proposed minor knots (`branch-chart.md`) once chosen.
- Record narration: most of the 502 pages have none.
- Refresh the old tree and charts schematics (they need the full walk).
