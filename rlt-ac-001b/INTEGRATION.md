# Integration with RLT-RV and RLT Studio

Assessment of 2026-12-24. **RLT-RV, SDK and Studio code is unchanged:** 006 development is frozen, and Studio 003 waits for Studio 002's acceptance. Everything here lives in `rlt-ac-001b/`.

## What exists, and what 001B does with it

| Existing part | State | Use here |
|---|---|---|
| SDK workspace: canonical JSON, strict reading, digests (`rlt_sdk.workspace._io`, dev5) | accepted | **same rules.** Control P10 compares bytes with the accepted SDK. The code is separate because an auditor's machine has no SDK |
| SDK workspace: registration, event chain, freeze | accepted | same pattern. Its steps are acquire, execute, reconcile, freeze; it has no secret key, roster or late reveal, so the round has its own ledger |
| `rlt-sdk lean verify --challenge` | accepted | **another meaning of "challenge":** a reference statement. 001B says *round*, *bundle* and *item* |
| Studio 003 correspondence semantics, draft 3 | approved in meaning, bytes provisional | the split between fidelity and entailment, and the comparison words in the taxonomy. Referred to, never imported |
| Studio 003 review specification, part B; 006B2 and 006B3 reviewer challenges | registered, by hand | the same steps: list, seal, register the digest, run, then open. **These are tests of software; 001B measures auditors.** Their minimum counts and results stay their own |
| Amendment 003, adjudication | registered | separate, see GROUND-TRUTH.md |
| RLT-RV-009, persistent contradiction history | registered, unimplemented | overlaps with the ledger: both need a head kept outside. Once 009 is accepted, compare and keep one |
| 001A checkers, baselines and corpus | sealed | baselines became arms D0 to D2; the published items are fixtures |
| Lean Kernel Arena | external, pinned | base tests for Track K |

**No sealing program existed.** The reviewer challenges describe the steps and leave them to people. So the machinery here is new, and it duplicates none.

## Where it could go later

| Step | Waits for |
|---|---|
| Offer `pack`, `verify` and `reveal` to reviewers who seal a software challenge by hand today | Dan; a small case format; no contact with challenges already being prepared |
| Import a round's result into a research record as evidence by reference | Studio 004 |
| Show rounds in Studio, read-only | Studio 003 and 004 |
| Merge the ledger with persistent history | acceptance of RLT-RV-009 |

**Proposed requirement for the RLT-RV backlog, no ID assigned:** an auditor's verdict and an auditor's measured rates are separate evidence types. Neither changes a kernel verdict, a correspondence verdict or an acceptance.

## Limits that come from open work

- D1 reads axiom names from Lean's own report. An axiom with a standard name and another statement, code A4, passes D1 unseen. That is the subject of RV-DEV-017, whose acceptance is outstanding.
- The SDK's `verify` stays out of the deterministic arms until RV-DEV-017 and RV-DEV-018 are accepted.
- An arm that runs items written by others needs an isolated machine. The tool itself runs nothing from a bundle.
