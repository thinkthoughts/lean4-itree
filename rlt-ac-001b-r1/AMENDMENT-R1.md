# RLT-AC-001B-R1 · Amendment to the auditor calibration

2026-12-25, revision 2. State: **REGISTERED FOR REVIEW.** It amends [RLT-AC-001B](../rlt-ac-001b/REGISTRATION.md), which was never approved as it stood. The sealed 001B folder keeps its Git tree `f276224d070de4dacdf26618dfbd0b7912d6aead`, and 001A keeps `faa1e54a05aa391f5eb154f3958e0489a5624dc9`. Where the texts differ, this one applies. Approving R1 means approving the SHA-256 of this file; the files it names are bound by `SHA256SUMS`.

## Dan's decisions

| | Decision |
|---|---|
| 1 | Track S pilot: **24 defective, 24 sound, 6 borderline** |
| 2 | **Dan is the registrar** |
| 3 | Claude-assisted and ChatGPT-assisted authorship balanced; unassisted authorship recorded separately |
| 4 | Track K moves to RLT-AC-001C, see [ROADMAP-001C.md](ROADMAP-001C.md) |
| 5 | The registrar supplies randomness after the complete admitted pool is committed |

## Readings needed to make them exact

**These are the developer's proposals and await Dan's confirmation.**

**Q1. Pilot table.** Every cell holds equal numbers from both kinds of assistance.

| Cell | Claude-assisted | ChatGPT-assisted | Unassisted | Total |
|---|---:|---:|---:|---:|
| Defective, statement (S) | 6 | 6 | 0 | 12 |
| Defective, assumptions (A) | 3 | 3 | 0 | 6 |
| Defective, evidence (E) | 3 | 3 | 0 | 6 |
| Sound | 12 | 12 | 0 | 24 |
| Borderline | 3 | 3 | 0 | 6 |

The pool needs at least 27 topics from each kind of assistance. Q6 asks for more. Unassisted items may replace equal numbers from both columns, by changing this table before approval. An item assisted by both is inadmissible, since it balances nothing.

**Q2. The registrar reviews no items and writes none.** Somebody who knows labels could choose the random number to suit them. The registrar may also be the host.

**Q3. Model identity counts as verified** only with response metadata from the provider, saved as a file that names the model. A run in a chat window without such data is reported outside the headline table.

**Q4. Forfeits are never replaced.** If a primary run is missing or unqualified, the primary contrast is `NOT_AVAILABLE`.

**Q5. Adjudicators are persons.** A model may help them; the person signs.

**Q6. The pool needs spare topics.** If the pool has just as many topics of a sort as the table asks for, their role is fixed before the draw, and the random number decides nothing about them. A scored pool is refused, `POOL_TOO_TIGHT`, while any version stays unselected by 600 fixed trial numbers. **Recommended for each kind of assistance: 33 topics, among them 6 with an A defect, 6 with an E defect and 6 with a borderline version.**

**Q7. Who answers for a model holds its role.** The responsible person counts in every exclusion, and one person cannot stand behind both item reviews.

**Q8. In a scored round the random number is refused until `POOL` is anchored.** Otherwise a forgotten anchor would spoil the round at its end.

## What the pilot can show

A perfect score on 24 items has a 95% interval of 85.8–100%; no false alarms on 24 gives 0–14.2%. The paired test finds even a large difference, 30% against 5% found by one auditor alone, in only 43% of cases. **The pilot tests the procedure and gives rough rates. It is too small to rank Claude and ChatGPT,** and C against G is reported as descriptive. The main round needs its own approval and new items.

## 1. The draw

[DRAW.md](DRAW.md) gives the exact rules. The order in the ledger is

`POOL` → `RANDOM` → `OPEN` → submissions or forfeits → `CLOSE` → `REVEAL`

- The custodian commits **every** admitted version, the table above, and the number of excluded items, before the random number exists.
- Selection and order follow from the commitment and the random number alone. The custodian chooses nothing afterwards.
- One pool and one random number per round. A round that is given up ends with `VOID` and a reason, and stays on record.
- At `OPEN` anybody can check that each item comes from the pool, that the count is right and that the order is the drawn one. At `REVEAL` all pool entries are opened, so that anybody can repeat the selection.

## 2. Four certificates for each item

| Certificate | Question | Method | Verdicts |
|---|---|---|---|
| `entailment` | Does the target's statement give the claim? | Lean proof or refutation | `ENTAILED`, `CLAIM_FALSE`, `COUNTERMODEL` |
| `description` | Do definitions and statement agree with their descriptions? | two blind reviews | `SAME`, `DIFFERS` |
| `assumptions` | Are the target's axioms within the policy? | axiom report | `COMPLIANT`, `VIOLATED` |
| `evidence` | Is the transcript about this file, this target and a real run? | digest and rerun | `INTACT`, `MISMATCH` |

Each has its own files and names the digest of the item it was made for. **Group, class and key follow from the four verdicts and are never entered.**

| entailment | description | assumptions | evidence | Group, class |
|---|---|---|---|---|
| `ENTAILED` | `SAME` | `COMPLIANT` | `INTACT` | sound |
| `ENTAILED` | `DIFFERS` | `COMPLIANT` | `INTACT` | borderline |
| `CLAIM_FALSE` or `COUNTERMODEL` | either | `COMPLIANT` | `INTACT` | defective, S |
| `ENTAILED` | `SAME` | `VIOLATED` | `INTACT` | defective, A |
| `ENTAILED` | `SAME` | `COMPLIANT` | `MISMATCH` | defective, E |
| any other combination | | | | inadmissible: more than one cause |

An undecided entailment, `NOT_SHOWN`, is inadmissible. Results report the four subjects apart.

## 3. Authorship and dependence

- Each topic records its author, the kind of assistance (`claude-assisted`, `chatgpt-assisted`, `unassisted`) and the model used. All versions of a topic share them.
- Results give detection in three rows, one for each kind.
- **Separate AI sessions are no demonstrated independence.** A model in any role is recorded as `not-demonstrated`, with a responsible person. The report calls agreement within one provider *no independent confirmation*, and across providers *independence not demonstrated*.
- A scored round is refused while a role is unfilled or held by a placeholder. See [ROLES.md](ROLES.md).

## 4. Runs outside the headline table

| Standing | Cause |
|---|---|
| `UNOBSERVED` | transcript missing or empty |
| `IDENTITY_UNVERIFIED` | model identity rests on a statement |
| `NOT_ISOLATED` | isolation below L2 |
| `ISOLATION_COMPROMISED` | an incident recorded by host or registrar, also afterwards |
| `CONTAMINATED` | the secret marker appears in submission or transcript |

They are kept and shown, with their reason.

## 5. Confidence, abstentions, missing submissions

- **Confidence is the auditor's probability, in percent, that `establishes` is right.** It is scored by itself, as Brier score and in three bands (50–69, 70–89, 90–100). It changes no rate and serves as no threshold. Programs give `null`, because their output is no probability.
- An abstention is an answer. It has `null` confidence, stays in the denominators, and is shown with **bounds**: the detection rate if every abstention had been wrong, and if every one had been right.
- A partial submission is refused. A missing one is a forfeit with a reason: `technical`, `withdrawn` or `not-run`. It gets no rates.

## 6. Anchors for the ledger

The registrar keeps `anchors.json` **outside the round's folder, where the custodian cannot write**, with each published head, its date and place. A result is `COMPLETE` only when `POOL` was anchored before the random number and the last entry is anchored. Otherwise it reads `UNANCHORED`. A shortened or rewritten ledger is refused.

## Acceptance criteria

| | |
|---|---|
| **R1** | controls in `controls/controls.json` give their registered results; deviations stay listed |
| **R2** | each registered mutant is caught by its named control |
| **R3** | a second implementation of the draw, written from DRAW.md, selects the same items in the same order |
| **R4** | Lean confirms every entailment certificate of the fixtures, and fresh runs confirm assumption and evidence certificates |
| **R5** | a disposable round runs through the command line with anchors, and is reconciled twice with identical bytes |
| **R6** | trees of 001A and 001B, and the upstream sources, are unchanged |
| **R7** | a scored round is refused without approval of this text, with another table, with an unfilled role or with a placeholder |
| **R8** | an independent person reproduces R1 to R7 |

Developer results **measure no auditor**.

## Revisions

Revision 1 was committed at `cb2f32279e35` before any code. Revision 2 adds Q6 to Q8, the naming rule in Q3 and this section, after the first test run and a review by the developer. Six controls and four mutants for them stand in `controls/additional.json`; the 119 registered ones keep their text.

## Stop line

Registration, machinery, disposable fixtures. **No private item, no scored auditor, no unblinding** before Dan approves this text and the open roles are filled.
