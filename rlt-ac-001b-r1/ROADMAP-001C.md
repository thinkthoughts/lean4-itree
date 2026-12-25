# Roadmap · RLT-AC-001C: checker soundness

2026-12-25. State: **ROADMAP ONLY.** Nothing is implemented or registered; no checker has been modified. Starting any stage needs Dan's approval.

## Subject

Adam Chlipala's essay ["How to Believe Formal Proofs"](https://stng.substack.com/p/how-to-believe-formal-proofs-productive) proposes a contest with two parts: a bounty for soundness bugs in proof checkers that people use, and a track in which contestants build readable checkers with obscure planted flaws for others to find. It leaves scoring and blinding open.

**Question for 001C:** can auditors find a soundness flaw in a proof checker that the existing public tests miss, and can they prove it?

001A and 001B ask whether a statement and its evidence are right. 001C asks whether the judge is right. Results are never pooled.

## What counts

| | Rule |
|---|---|
| **A flaw is shown by a witness** | a file that the checker accepts and that is demonstrably no valid proof. Strongest form: a closed proof of `False` within the axiom policy |
| Independent refutation | at least two checkers of other lineages reject the witness for the reason claimed, and the reason is explained by hand |
| **Obscure** | the flawed checker gives the expected result on the whole pinned [Lean Kernel Arena](https://github.com/leanprover/lean-kernel-arena) suite below 10 MB |
| **Readable** | one change against a pinned base, no misleading names or comments, judged by two reviewers before the commitment |
| No known flaw | the unmodified base. This is a state of knowledge and proves no soundness |

A witness against an unmodified base is a **discovery**. It goes privately to the maintainers first and is never a false alarm.

## Reused from R1

Pool commitment, registrar's draw, ledger, anchors, roles, forfeits, standings and adjudication. New are the item type, the witness record and an isolated runner. 001B's sealed program holds a first form of witness scoring, tried on toys only.

## Stages

| Stage | Work | Gate |
|---|---|---|
| **C0** survey | licenses, size and build of candidate bases; pin one Arena round by its archive and DOI; list published soundness bugs, since these are burned | Dan chooses base and round |
| **C1** registration | items, scoring, disclosure, controls and mutants, before any code | approval |
| **C2** runner | runs untrusted checkers and witnesses in an isolated machine without network or secrets, with limits; the result is a digest-bound record | independent acceptance |
| **C3** one disposable flaw | a flaw already published by others, put back into the base: does the machinery find, refute and score it? | review of difficulty and effort |
| **C4** private pool | several builders, each flaw with its witness and Arena record | R1's commitment and draw |
| **C5** round | auditors, blinded as in R1 | separate approval |

C2 comes before any item, because running strangers' checkers is the largest new risk.

## First thoughts on design, to be decided in C1

- **Base.** A checker small enough to read in one session. Candidates are to be compared in C0. con-leche and its Rust port con-ron share one design and count as one lineage.
- **Size.** Six flawed and six unmodified items give counts, no rates worth ranking: 6 of 6 has a 95% interval of 54–100%. Identical unmodified copies would give themselves away, so sound items need harmless changes of the same size.
- **Effort.** Auditors get equal time and compute, both recorded. "None found" is reported with the time spent.
- **Codes** K1 to K6 of 001B's taxonomy serve as a start.
- **Shared blind spots.** Bases that follow the reference kernel can share its errors. Two rejections by relatives count as one.

## Risks

| Risk | Answer |
|---|---|
| a planted flaw escapes and is used as a real checker | every flawed copy refuses to start outside the round's runner and names itself in its output after the reveal |
| a real, unknown flaw turns up | disclosure rule agreed in C1, before anybody audits |
| the Arena suite grows and later catches a planted flaw | the round is tied to one pinned suite |
| auditors recognize the base and compare it with its public source | allowed or forbidden in C1, equally for all. A comparison finds any single change, so **this decides what the round measures** |

## Decisions for Dan, later

1. Base and Arena round, after C0.
2. May auditors compare with the public source?
3. Is contact with the Arena's maintainers or with Adam Chlipala wanted before C1? A contest of theirs would be the better home for this track.
4. Who builds flaws, and who runs the isolated machine?
