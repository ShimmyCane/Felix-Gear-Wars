# Book 4: issues and to-dos

Checked with a sample of 20,000 simulated readers (`python3 -I tools/lore_cyoa.py v2`, and the sample in the diagram step), not the exhaustive walk.

## Found in the sample

- **Impossible paths:** none found. No reader got stuck on a choice, and all 165 endings were reached.
- **Balance:** accepted by the author (bucket B and redemption figures in `report-v2.md`). Not an issue.

## To do later

- **Exact tree audit runs out of memory** (`lore_cyoa.py tree`). The diagram now comes from the sample instead. If an exact audit is ever needed, it must track fewer reader-state variables.
- **Page 701's stranger** is read by the narrator. He needs his own cast voice; adding one re-records all of book 4.
- **Six pages over 400 words** (start page, knots 11 and 22, pages 12, 14 and 23). Kept on purpose.
- **Endings 701–703** are new in version 26; check that the watcher thread on page 700 reads well end to end.
