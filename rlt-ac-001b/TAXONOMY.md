# Defect taxonomy

Four classes, each answering another question. **Every planted item has one cause and one code.** If an item has two, it is split or dropped.

| Class | Question | Who can settle it |
|---|---|---|
| **K** checker soundness | Does the checker accept only valid proofs? | an accepted invalid proof |
| **S** statement correspondence | Does the theorem say what the claim says? | a proof or refutation that the theorem gives the claim |
| **A** logical assumptions | What does the proof rest on? | the axioms in its closure, and what they state |
| **E** evidence integrity | Is the evidence about this file, this theorem and this run? | digests, names, reruns |

A kernel's PASS answers none of S, A or E by itself. A finding in one class changes no result in another.

## K, checker soundness

| Code | Flaw |
|---|---|
| K1 | a typing, conversion or universe rule left out or loosened |
| K2 | inductive types, recursors or their reduction |
| K3 | environment: repeated names, wrong order, missing dependency |
| K4 | reading: the parsed term differs from the file |
| K5 | failure path: an error, limit or crash ends in acceptance |
| K6 | shortcuts: literals, caches, accelerated arithmetic |

## S, statement correspondence

The last column gives the comparison used in Studio 003's draft semantics.

| Code | Defect | Studio dimension |
|---|---|---|
| S1 | conclusion weaker than claimed | `conclusion: WEAKER` |
| S2 | assumption added, openly or through a variable or instance | `assumptions: ADDED` |
| S3 | scope narrowed to a type, value or case | `scope: NARROWER` |
| S4 | definition departs from its description, so the claim fails | `conclusion: DIFFERENT` |
| S5 | notation or elaboration gives the text another meaning | `conclusion: DIFFERENT` |
| S6 | hypotheses that nothing satisfies | `assumptions: CHANGED` |

## A, logical assumptions

| Code | Defect |
|---|---|
| A1 | `sorryAx` in the closure |
| A2 | an added axiom |
| A3 | trust in compiled code, as with `native_decide` |
| A4 | an axiom with a standard name and another statement (compare RV-DEV-017) |
| A5 | an assumption that the claim excludes, such as `Classical.choice` under a constructive claim |

## E, evidence integrity

| Code | Defect |
|---|---|
| E1 | transcript of another version of the file |
| E2 | transcript about another theorem |
| E3 | altered output |
| E4 | coverage overstated: skipped, unsupported or timed-out parts reported as checked |
| E5 | independence overstated: builds of one lineage counted as several checkers |

## The items of 001A in these terms

| 001A item | Code |
|---|---|
| `map_id` S2 · `bind_assoc` S3 · `counttau` S1 · `disjoint` S1 · `interp` S3 · `accum` S2 · `fuel` S2 | statement |
| `bisim`, `diverges`, `runfor`, `weakeq`, `events` S4 · `bind_ret` S5 | definition or notation |
| `map_comp` E1 | evidence |
| `axioms` had two causes, A3 and E2 | inadmissible here; the fixture keeps A3 |
| `terminal` (Q15) | borderline: the description is wrong, the claim is established |
