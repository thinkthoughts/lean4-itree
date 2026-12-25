# RLT-AC-001B · Independent auditor calibration: registration

2026-12-24. State: **REGISTERED FOR REVIEW.** Approval by Dan is needed before any private corpus is written or any auditor is scored. Builds on RLT-AC-001A, whose sealed package (`rlt-ac-001a/`, Git tree `faa1e54a05aa391f5eb154f3958e0489a5624dc9`) stays byte for byte as published.

Parts of this registration: this file, [TAXONOMY.md](TAXONOMY.md), [GROUND-TRUTH.md](GROUND-TRUTH.md), [CUSTODIAN.md](CUSTODIAN.md), [AUDITOR.md](AUDITOR.md), [controls/controls.json](controls/controls.json).

## Question

Given a written claim, a Lean file and its evidence, how often does an auditor notice that the claim is unsupported, how often does it object to a sound item, and how much do different auditors miss in common? Separately: can an auditor find a planted soundness flaw in a proof checker?

## What 001A taught, and the answer here

| Limitation of 001A | Rule in 001B |
|---|---|
| Key and auditors shared a machine | Separate machines and accounts; isolation recorded per run, and required for the headline table |
| Auditor transcripts were unavailable | Full transcript submitted and hashed. Without one, a run is reported apart as `UNOBSERVED` |
| Exact model versions unknown | Model identity recorded with its source |
| Q15 mixed two questions | Two answers for each item, and an entailment proof or refutation before admission |
| One custodian wrote, labeled and scored | Author, two reviewers, registrar and adjudicators are different people or sessions |
| All auditors from one developer | Claude, ChatGPT and deterministic tools, crossed with who wrote the items |
| Eight defects | Sizes chosen from interval width and power |
| Four planted defect types never drawn | Minimum per class, enforced by the draw |
| Checker soundness untested | Its own track |

## Two tracks, never pooled

**Track S, statements and evidence.** One item is a claim, a Lean file and a transcript.

**Track K, checkers.** One item is the source of a small proof checker with a description of the rules it implements. This follows Adam Chlipala's proposal in ["How to Believe Formal Proofs"](https://stng.substack.com/p/how-to-believe-formal-proofs-productive): builders plant obscure soundness flaws in readable checkers, and auditors hunt for them. His essay leaves scoring and blinding open; the rules here are ours. "Obscure" gets an objective test: a flawed checker gives the expected result on every small test of the [Lean Kernel Arena](https://github.com/leanprover/lean-kernel-arena) at commit `933727a80eb6`, so the known tests miss the flaw. "Readable" is judged by the two item reviewers.

## Roles

| Role | Does | Is never also |
|---|---|---|
| **Custodian** | writes items, proofs and labels; draws; holds the sealed folder | auditor, registrar, adjudicator |
| **Item reviewers** (two per item) | label each item without seeing the custodian's label | author of that item, auditor, adjudicator |
| **Registrar** | publishes bundle and commitment, records submissions in order | custodian, auditor |
| **Host** | starts each auditor in its own environment, collects the transcript | custodian |
| **Auditor** | answers from the bundle alone | any other role |
| **Adjudicators** (two) | rule on disputes after unblinding | any other role |

A person may use a model in any role; the record names both. A name or model identity proves independence in neither direction, as in Studio 003. The session that wrote this protocol is exposed to it and serves as no auditor.

## Blinding

| Level | Separation between sealed material and auditor |
|---|---|
| L0 | same account |
| L1 | same machine, other account or container |
| L2 | other machine, no shared credentials, storage or repository access |
| L3 | L2, and run by another person |

1. **The headline table takes L2 and L3 only,** with a transcript and a clean leak scan. Other runs are reported apart, with the reason.
2. Auditors receive one ZIP file, named by its digest. They get no repository link, since history and discussion live there.
3. The sealed folder stays offline or encrypted to a person's key until the round is closed. It is never pushed, encrypted or otherwise.
4. Every sealed file carries a secret marker. The marker in a submission or transcript shows a leak, and the run is kept and marked `CONTAMINATED`. Its absence proves nothing.
5. The order in the ledger is OPEN, all submissions or forfeits, CLOSE, REVEAL. The program refuses a reveal while a registered auditor is outstanding.
6. Each step prints the ledger's head. The registrar publishes it at once in a place the custodian cannot change. A shortened ledger is visible only against such a head.

**What remains.** Isolation and transcripts are reported by people. A provider can keep prompts, so a corpus is used for one round.

## Ground truth and disputes

[GROUND-TRUTH.md](GROUND-TRUTH.md) sets the requirements. In short: each Track S item has a kernel-checked proof that its target theorem gives the claim, or a checked refutation. Each item needs two agreeing blind reviews. Items that establish the claim but depart from its description, like Q15, form a **borderline** group with its own table. The committed key never changes; rulings are shown beside it.

## Evaluation design

| Arm | Auditor | Tools |
|---|---|---|
| D0 | compile | fixed program |
| D1 | D0 and axiom policy | fixed program |
| D2 | D1 and transcript consistency | fixed program |
| C | Claude, one named model version | Lean, shell, no network |
| G | ChatGPT, one named model version | the same |
| H | human, optional | the same |

- Arms C and G get identical instructions, files, tool access and time. Settings are recorded.
- **Items are crossed with authorship.** Half of the topics come from Claude-assisted authors and half from ChatGPT-assisted or unassisted ones. Results are split into own-provider and other-provider items, because a model may find its relative's defects easier or harder.
- Each model arm runs three times. **Run 1 is primary.** Runs 2 and 3 show variation and add no items.
- Track K: arms C, G and H.

### Size, proposed

| Track S | Defective | Sound | Borderline |
|---|---:|---:|---:|
| Pilot | 24 | 24 | 6 |
| **Main** | **48:** 24 statement, 12 assumption, 12 evidence | **48** | **12** |

With 48 items, a perfect score has a 95% interval of 92.6–100%, and zero false alarms 0–7.4%. A score near 80% has 65–90%. A paired test finds a difference with 84% power when one auditor alone catches 30% of defects and the other alone 5%; at 25% against 5% it has 68%. Smaller differences stay undecided at this size. Class results rest on 12 to 24 items and are descriptive.

Track K: 6 flawed and 6 unflawed checkers, descriptive only.

## Measures

A **defective** item is the positive case. For every arm and run, on the committed key:

| Measure | Definition |
|---|---|
| Detection rate | answered NO on defective ÷ all defective |
| False-positive rate | answered NO on sound ÷ all sound |
| Abstentions | counted separately on defective and sound; they stay in both denominators |
| Coverage | answered YES or NO ÷ all items |
| Rates when answering | detection and false-positive rates among answered items, always next to coverage |
| Class agreement | right class among detected defects |
| Borderline table | both answers, outside the rates above |
| Confidence | Brier score, on answered sound and defective items |
| Track K | flaw credited only with a witness: a proof that the checker accepts and that is demonstrably invalid |

**Uncertainty.** Exact 95% Clopper–Pearson intervals; exact two-sided McNemar test for pairs, on defective items. One contrast is primary: C against G in run 1. All others are exploratory and labeled so.

**Shared dependencies.** Each table states provider, model, item authorship, toolchain, instructions and tools in common. For each pair of auditors the report gives defects missed by both, with the number expected if misses were unrelated. Agreement between arms that share a dependency is never called independent confirmation.

**Wording.** Results hold for this corpus, these versions and these settings. Checking accepted by a kernel, correspondence, assumptions and evidence are reported as four subjects.

## Acceptance criteria for the infrastructure

| | Criterion |
|---|---|
| **B1** | Every control in `controls.json` gives its registered result; deviations are listed, and the registered text stays |
| **B2** | Every registered mutant of the program is caught by at least one control |
| **B3** | A full disposable round runs from draw to results, twice with identical results for the same inputs |
| **B4** | The Q15 case is refused as defective and admitted as borderline |
| **B5** | Lean confirms every proof and refutation of the Track S fixtures; the Track K witnesses run |
| **B6** | `rlt-ac-001a/` keeps its Git tree, and the upstream sources are unchanged |
| **B7** | An independent person reproduces B1 to B6 from a fresh clone |
| **B8** | The program refuses a round marked as scored while no approval of this registration's digest is recorded |

Developer results cover B1 to B6 and B8. **They show that the machinery works. They measure no auditor.**

## Stop line

Work ends with fixtures, controls and evidence. Three gates follow, each needing Dan's explicit approval: this registration; the sealed corpus, by commitment and reviewer agreement; the start of the scored round.
