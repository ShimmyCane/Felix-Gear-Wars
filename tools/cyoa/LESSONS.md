# Lessons: writing a choose-your-own-adventure with a checker

Gathered while planning book 4 of Felix Gear Wars (50 written pages, then a 160-page framework). Each lesson cost something to learn.

## Shape
1. **Draw what the reader can do, not what the writer planned.** "Paths" drawn as lanes looked as if a reader could jump from soldier to
   wizard. A page tree (every page a box, every choice an arrow) shows the real rule: you move a step or two from where you are.
2. **Cap the longest road, not the book.** "50 pages" was the wrong limit. The right ones: a full life in 18 to 25 choice pages, and the
   book as big as the roads need (hundreds of pages, because most roads never cross).
3. **Choices: mostly two.** About 70% of pages with two choices, 20% with three, the rest more (knots, where a whole life is weighed).
4. **Many endings, of different kinds.** Life endings (one or two per trade), early ends, traps (tempting, then costly), small lives.
   Thirty to fifty in all, so no ending is everyone's.
5. **Knots bring roads back together.** Four of them carry a life through four acts; between knots most roads stay apart.
6. **Stubs make it a framework.** A stub has a title, a one-line plot and its choices, so the tree can be checked and drawn before a
   word of it is written. Numbers are never reused; written pages keep theirs, so recordings never break.

## The sheet
7. **Gates teach continuity.** A choice that needs "spear 2" can only be taken by someone who has been a soldier; that is what stops a
   reader jumping trades. Every gate must be reachable by someone, and the checker proves it.
8. **Walk every reader, not every page.** A page check misses readers whose sheet shuts every useful door. Exploring every reachable
   (page, sheet) found old soldiers who reached the last knot with only early endings open.
9. **Check every knot, not the first one.** A check that stopped at the first stuck knot hid two more.
10. **Give each trade a way through each knot.** Traders had no door at the gate (knot 2) until a sutler's wagon was added; a merchant's
    "go straight" led into a knot where nothing fitted them. Read each knot as each trade arriving.
11. **Memoise on (page, sheet).** Hundreds of thousands of roads come from tens of thousands of sheets; counting roads and chances on
    the memo takes seconds, not hours.

## Wording (the rubric)
12. **A choice's wording decides who takes it.** Score each choice for curiosity, reward, danger, doing right and staying safe; predict
    shares from the scores; warn when one choice wins easily (a dull decision) or a trap looks obvious.
13. **Rubric words can lie.** "Down" counted as curiosity, so "Lay down your work and rest" looked exciting. Read the pulls a choice
    is given, not only the totals.
14. **Momentum at knots.** A reader with their trade's road open usually takes it; without a bonus for roads that go on, a knot's
    "rest" ending drew far too many readers.
15. **Small endings offered early hog readers.** "Settle for good", offered right after the first knot, took a fifth of all readers.
    Put a page in front of it (a last look at what you are leaving) with one more road out.
16. **One ending reached from many places is everyone's ending.** "A Quiet Life" was open at every knot and took 40% of readers. Give
    each place its own small ending.
17. **Simulate to find where readers go.** Twenty thousand simulated readers answer "where is this ending's share coming from" in
    seconds; the exact walk gives the totals.

## Writing pages
18. **A page with many ways in must be true for each.** "You come home to the Keep" is wrong for a reader who marched an army on the
    gate. Read a shared page as each road arriving; endings that follow young and old lives give no age.
19. **Copy the choices from the plan, never type them twice.** The page text is written by hand; its choice lines come from the plan
    by script, so book and checker cannot drift.
20. **Name every speaking part.** A narrator voice tool cannot find "the woman with the scar"; give two speakers' lines different
    first words if a speaker fix keys on them.
21. **When a written page's choices change, its text needs an edit.** The plan says which; the checker compares the two.

## The map
22. **Lay out by act, not by longest road.** A longest-path layout put knots in shared columns and lost them. Columns by act (pages,
    then the act's knot in a column of its own) keep the four knots visible.
23. **Make diagrams from JSON.** One engine writes book.json and analysis.json; the HTML map, the SVG diagrams and the reports all read
    them, so nothing can show an old tree.

27. **Track only what the future reads.** Adding three items multiplied the sheets past 11 GB. Two readers who differ only in things no
    later choice checks have the same futures; keying the walk on each page's "live" sheet keys gave identical results with a fraction
    of the sheets.
28. **When a kind gets richer, find every place that tested the old one.** Endings became `end:life`, `end:early` and so on; the reader
    page still tested `kind === 'end'`, and every ending lost its buttons. The page test caught it.
29. **Write the busiest stubs first.** The heat map ranks stubs by how many readers reach them; writing that half in full put finished
    pages on most readers' roads at once.
30. **Cull fake choices.** A page whose two choices lead to the same place with the same effects is padding; if nobody reaches it
    either, cut it and retire its number.

## Status and editing
31. **Give every page a status, and let the map show it.** blank, sketch, outline, draft, polished: one word tells a writer what a page
    needs next, and colouring the tree by it shows at a glance which roads can be read and which are bare.
32. **Let a choice point at a page that does not exist yet.** It becomes a blank page: the road is planned, the walk counts it as
    unfinished, and the map shows where the book can grow.
33. **Edit the tree with a tool, not by hand.** Inserting a page by hand meant a new number, a choice on the parent, a page file, a
    check that the number was not retired, and remembering that the parent's text must change. The edit tool does all of it and
    leaves a flag for the part only a writer can do.
34. **Flags are the to-do list the tree writes for you.** Every edit records what it disturbed (a parent's text, a new page to write,
    a page left with one choice); the map shows them; a writer marks them done.
35. **Sync pages from the plan; never let them drift.** Page text is the writer's, titles and choice lines are the plan's. A sync that
    keeps one and rewrites the other made the scratch assemblers unnecessary.
36. **Let the writer be a reader inside the map.** Reading through with a chosen sheet (only open choices shown) and the expected stats
    beside it shows at once when a gate is too high for most readers who get there, or a reader is far ahead of the pack.
37. **Start simulated readers a little differently.** With every reader starting at the same numbers, "the usual range" was a single
    value; a small random nudge to each starting stat shows the real spread a gate has to allow for.

## Characters and balance
38. **Let readers build a character, and test with several.** Ten points spread evenly, or piled into two stats with the rest at zero,
    open very different roads. One walk from one start hides that; the audit walks from four sample characters at once and simulated
    readers each build their own.
39. **Set a budget for what a choice gives.** One or two points per choice (losses count against) and a thing carried now and then keeps
    growth steady; a choice that gives nothing feels like nothing happened. Count it, warn on the rest.
40. **A gate is only fair if some readers who get there can pass it.** Simulated readers show, for each gated choice, how many of those
    who reach the page can take it; a gate open to almost nobody is a wall, not a choice.
41. **Hide the numbers from readers, show them to writers.** Readers see only the roads their sheet allows; draft mode shows the sheet
    and the shut roads, greyed, with what they need.

## Naming roads
24. **Name a road by time and choice.** Letters for the eras of a life, two digits for each choice's place on its page: a code is short,
    readable ("a lot happened in C, nothing in E") and decodes to exactly one road. A bare letter shows an era slept through.
25. **Codes need the same care as page numbers.** Add choices at the end of a page, never reorder; an era only ever moves forward along
    a road. The audit checks the second; the habit protects the first.
26. **Set era boundaries where time jumps, not where the plot does.** Book 4 split one act into the Works years, the long road and the
    new Keep, so a forge apprentice who stays home really does sleep through the long road.
