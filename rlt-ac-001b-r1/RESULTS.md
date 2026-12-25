# RLT-AC-001B-R1 · Developer results

2026-12-25. **State: registered for review. No private item exists, no auditor has been scored, nothing has been unblinded.** All figures come from scripted answers on disposable, published items. They show that the machinery works and measure no auditor.

| | Criterion | Developer result |
|---|---|---|
| R1 | registered controls | **118 of 119** as registered; R07 deviates. Six added later: 6 of 6 |
| R2 | mutants caught by their named control | **32 of 32:** 28 registered, 4 added |
| R3 | second implementation of the draw | same items, same order, on rounds and on the vector |
| R4 | certificates of the fixtures | 26 versions with four each; Lean confirms all 26 entailment certificates |
| R5 | anchored round by command line | complete, reconciled twice with identical bytes |
| R6 | 001A, 001B, upstream | unchanged |
| R7 | scored round without approval, with another table, an unfilled role or a placeholder | refused each time |
| R8 | independent reproduction | **outstanding** |

Protocol, controls and mutants were committed at `cb2f32279e35` before the program was written.

## Deviations and findings

1. **R07 deviates, and is right to.** It expected every eligible version to be drawn at least once in 400 draws. The fixture pool has no spare topics, so 8 of 26 versions can never be drawn. The registered text stays. The finding became rule Q6: a scored pool without freedom is refused.
2. **Four further gaps found by the developer** after the registered controls had passed: a model reviewer for whom the custodian answers; one person behind both reviews; metadata that never name the model; a random number before `POOL` is anchored. Shown first in `evidence/controls-before-correction.json`, then corrected.
3. **First run: 117 of 119** (`evidence/controls-first-run.json`). Beside R07, D13 deviated through a fault in its test, which passed no certificate files. The program was right.
4. **Two tests were repaired before they counted:** R11's "tight" pool still left freedom, and the first patch for M21 was no valid Python.
5. **U03** is reconciled in [U03.md](U03.md), with its text and result unchanged in 001B.
6. The controls and both draw programs come from one author and may share blind spots.

## What the draw protects, and what it leaves

After the commitment the custodian can neither redraw nor substitute, reorder or omit without being found. Two of these show only at `REVEAL`: another committed item in place of a drawn one, and a false cell. **Still possible:** custodian and registrar acting together; false entries for versions never drawn, whose number the result states; items left out before the commitment, visible only as a number with reasons. Anchors are worth as much as the place where they are kept.

## Decisions for Dan

1. **Approve, change or reject** [AMENDMENT-R1.md](AMENDMENT-R1.md), readings Q1 to Q8 included, by its SHA-256.
2. **Fill the roles.** One of eight is filled; six persons are needed in all.
3. **Model identity, Q3:** runs in a chat window would stay outside the headline table. Both arms then need access that returns metadata, in practice the providers' APIs.
4. **Place of the anchors,** outside every repository that development sessions can write to.
5. **001C:** approve stage C0, the survey, now or later?
