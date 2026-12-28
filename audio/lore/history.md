# Narration history: the Lore books

The clips in `audio/lore/` are the current narration. A new recording replaces the old one; git keeps the past.

The three older sets, kept in `audio/lore/archive/` until then, were removed on 2026-12-28. All three are still in git at
commit `1ef40aabce2c0a0d41496554b064042d5dcfd41f`, under the same paths.

| Version | Recorded | What it was |
|---|---|---|
| v001 | 2026-12-01 | Books 1 and 2, chapters 1 to 10, first recording (clips and text stamps) |
| v002 | 2026-12-01 | Books 1 and 2 again at text v003, and book 3 for the first time (chapters 1 to 11): a voice for each character, with timing files |
| v003 | 2026-12-02 | Book 4, first recording: the 106 pages written in full then (clips and timing files) |

To get one set back, outside the repo:

    git archive 1ef40aabce2c0a0d41496554b064042d5dcfd41f audio/lore/archive/v002 | tar -x -C <folder>
