# Campaign 4: lessons from the assist harness

Status: written 3 Dec 2026, after the first merge of the campaign 4 branch into main (PR #62). This is a working log: add to it as the harness is refined. The standing brief is `research/campaign4-assist-brief.md`.

## The tools

| Tool | What it answers |
|---|---|
| `tools/c4_optimize.js` | The quickest build order for each sub-level, chained (writes plans and layouts with `--write`) |
| `tools/c4_replay.js` and `.py` | Each saved plan replays to a finish, the same way twice |
| `tools/c4_assist_check.js` and `.py` | The assist, with no player, on each chapter 1 to 3 level. `--no-plan` ignores the saved plans |
| `tools/c4_free_check.js` | The assist on free play for a set time: people, buildings, stock, idle time |
| `tools/c4_assist_diag.js` | One level at a time: each goal, stock, buildings, sites, queue, strategy and stall notes. `--workplaces` and `--resources` add detail |
| `tools/c4_balance_inputs.py` | A static estimate of materials, housing and food for a plan |

## What stalls a valley (in order of how often it bit)

1. **The stockpile gets packed.** The planner put new buildings nearest the stockpile, so the stockpile ended up walled in, and then every later placement was refused ("would cut part of the valley off"). The assist now keeps a ring of three cells round the stockpile and waits rather than falling back to the nearest square.
2. **A cost can never be paid.** Three examples: the stone mason cost nine stone in a valley whose stone rocks were used up; a forester costs wood, and a valley with no wood never builds one; a smithy paid in planks needs a sawmill, which needs wood. The fix each time was to make the first maker of the missing input come first, or to make the cost payable.
3. **Carriers run out before production does.** Full buffers stay full because every adult has a workplace. Carriers now scale with the workplaces (one for every four, and a tenth of the people), held back from the job board.
4. **A site waits for materials, and everything else waits behind it.** The one-site-at-a-time rule stops new building while a stuck site is open. While stalled, the assist now queues the maker of what the stuck site lacks.
5. **A default hides the behaviour.** The forester's auto mode only plants stumps away from the town, and in these valleys every stump is near it, so auto looked stuck. Auto now plants new saplings when there's nothing to fell or replant.
6. **An empty result can look like a bug.** A harness that prints "stalled" hides why. The diagnostic (`c4_assist_diag.js`) was what found each of the causes above.

## Measurement traps

- **The step size changes the answer.** The optimiser and replay step the sim at 0.1 s; the page steps at 0.05 s. The saved 1-3 plan took 688 s at 0.1 s and 1072 s at 0.05 s. Pick one step for every check, and say which.
- **The same page, two runs, two answers.** Playing 1-1 first and then 1-3 in one page did not finish 1-3 in 1600 s, while a fresh page finished it in 915 s. Not explained yet; treat any page run after another level with suspicion.
- **Check the sim's own functions, not a re-derived rule.** A flood-fill I wrote treated trees and rocks as walls, which the sim does not. The sim walks through them (`openCell`), but its placement check (`wallsOff`) keeps every tree and rock reachable. Read the function before writing a test against it.
- **The harness exits 1 when a level stalls.** That is correct, but a background run that prints nothing until the end looks identical to a hang. Check the process, not only the output file.

## Changing one number moves everything

- Raising hunting and fishing by 50% changed the timing of every level. Level 2-1 stopped finishing with its saved plan. The saved plans have to be re-optimised after any rate change.
- Main's footprint change (1x2 workplaces) slowed 1-2 from 69 s to 94 s and dropped 2-1 to one star, with no change to the balance rules.
- A tier gate applied to goal buildings stopped the market, smithy and tailor goals. Goals must never go through a tier or availability gate of the balancer's own.

## Design decisions that worked

- A dissection of each objective into the buildings it needs (prerequisites first, planks need a sawmill, each input needs its maker) gave the assist a strategy when no plan was saved. With no saved plan, 2-2 went from stalled to finishing.
- A reserve of carriers and of builders, switched on only while the assist runs, kept the player's own game unchanged.
- Making the test fail loudly (the harness reports refusals, stalls and stuck sites with the goal still unmet) was more useful than any single number.

## Open items (carry these forward)

- **2-2:** with its saved plan, the mill and two shacks stay stuck, and the cheese goal is not met. With no plan it finishes at 643 s with one star.
- **3-2:** "Make 4 tools" is not met. The forge and smithy are built, and ore is piling up. The charcoal kiln needs wood, and the wood chain (foresters, trees, sawmill) needs its first forester built early enough.
- **3-3:** "Make 4 clothing" is not met. Cloth gets made (24) but does not reach the tailor: the weaver's and the mill's full buffers are not carried out fast enough.
- **1-2 and 2-1 after the merge:** slower and one star, because of the larger footprints. Re-optimise chapter 2 and check star counts.
- **Star counts:** 2-1 and 3-3 finish with one star. Pars were set as twice the optimiser's best time, which is probably too tight for the assist.
- **Free play:** the valley grows, the food holds, but population growth stops at about 30 to 40 people. Births are the limit (the sim's birth rule), not the balancer.

## Habits for the next session

- Run `c4_assist_diag.js <level> --no-plan --resources --workplaces` before changing a rule. It takes a few minutes for a 2400-second level.
- After any rule change: `c4_replay.py`, then `c4_assist_check.py` for chapters 1 to 3, then the level-one check. Record the table in the commit message.
- Commit each fix that passes, and keep the commit message's numbers honest about what still fails.
