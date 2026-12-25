# RLT-AC-001B · Developer results for the infrastructure

2026-12-24. **State: registered for review. No private corpus exists and no auditor has been scored.** Every number here comes from scripted answers on disposable, already published items. It shows that the machinery works and measures no auditor.

## Result

| | Criterion | Developer result |
|---|---|---|
| B1 | registered controls | **88 of 88** as registered; of five added later, 4 pass and U03 deviates |
| B2 | mutants caught by their named control | **18 of 18** |
| B3 | complete disposable round, reconciled twice | identical bytes, also through the command line |
| B4 | Q15 | refused as defective, `ENTAILMENT_CONTRADICTS_LABEL`; admitted as borderline |
| B5 | Lean checks proofs and refutations; witnesses run | 15 files with proofs or refutations, and 2 witnesses, confirmed |
| B6 | 001A tree and upstream sources | unchanged |
| B7 | independent reproduction | **outstanding** |
| B8 | scored round without approval | refused, `REGISTRATION_NOT_APPROVED` |

Order of work: protocol, controls and mutants were committed at `cdc1b2a7a21d` before the program was written.

## Findings and deviations

1. **Four gaps found by the developer after all 88 controls had passed.** The program accepted a submission naming another provider than the roster, two contradictory results for one witness, and hand-made ledgers with a submission after CLOSE or an auditor outstanding. Demonstrated first (`evidence/controls-before-correction.json`), then corrected, with controls U01 to U04. *The registered controls had missed them, so others may exist.*
2. **U03 deviates.** Its ledger is refused with `SUBMISSIONS_PENDING` where `ORDER` was registered, because it also closes early. The text stays; U05 isolates the rule.
3. **M11, first version,** stopped the shared setup before reaching its control. It now changes the scoring step, as registered. The registered description is unchanged.
4. **Controls come from the program's author.** They share its blind spots.
5. **X05 is staged:** the witness result of a "discovery" is entered by hand, since no sound toy checker accepts an invalid proof.
6. **Reviews, roles and providers in the fixtures are placeholders.** Nobody reviewed those items.

## Limits of the design

- **The custodian could repeat the draw** until it suits them; the program prevents it only inside one folder. A remedy is ready to register if wanted: the custodian first publishes a digest of all admitted items, and the registrar then supplies a random number that fixes the draw.
- A ledger cut at the end looks complete unless its head was published (control L05).
- Isolation, model identity and transcripts are statements by the host. The program records them and proves none.
- The marker finds copied sealed files. It misses a paraphrased leak.
- Track K has been exercised on toy checkers. The Arena requirement for real ones is registered and untested here.
- D1 reads axioms by name, see [INTEGRATION.md](INTEGRATION.md).

## Correction to the framing of 001A

001A's report names Chlipala's essay as its motivation, on the registration's citation; the text could not be opened then. Read now, the essay proposes a contest about **soundness flaws in proof checkers**: a bug bounty and a track for deliberately flawed checkers. 001A measured something else, the audit of statements and evidence. Track K addresses the essay's subject. 001A stays unchanged; this note belongs with any use of its report.

## Decisions for Dan

1. **Approve, change or reject** the registration. Approval names the SHA-256 of `REGISTRATION.md`.
2. **Size of Track S:** pilot 24 + 24 + 6, or main round 48 + 48 + 12. Recommended: the pilot first, as its own round with its own items.
3. **People:** custodian, registrar, two item reviewers (at least one a person), host, two adjudicators. You can hold one of these roles. This session has written the protocol and serves as no auditor.
4. **Authorship:** half of the topics from ChatGPT-assisted or unassisted authors, as proposed?
5. **Track K** in the first round, or later? Recommended: later, after one real checker has been prepared against the Arena.
6. **Draw:** add the registrar's random number? Recommended.
