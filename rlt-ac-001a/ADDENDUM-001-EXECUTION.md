# RLT-AC-001A · Addendum 001: execution registration

Written 2026-12-23 before any A2, A3, A4 or A5 evaluation run. The registration at `322e280d23f9b3d8b7c264634ec2bb423cc1f93b` governs; this file fixes details it leaves open and changes none of its expectations.

## State when written

A1 has run under the original registration: Mathlib resolved at the candidate pin, `lake build ITree` and `lake build Paco` both exit 0. The checker executables are built. The audit script was smoke tested (it lists 441 constants) and each checker's invocation was learned on one valid base export, `Ctl.Mini`. No defective case has been given to a checker and no auditor has seen an item.

## Additions to the registered checker list

The registered toolchain bundles further checkers, reachable through `lake check --paranoid`. They are added beside the registered ones.

| Checker | Family | Implementation | Source |
|---|---|---|---|
| Lean kernel (`leanchecker`), hardened build (`leanchecker-paranoid`) | lean-cpp | C++ kernel | toolchain |
| `lean4lean` | lean4lean | Lean | toolchain |
| `nanoda_bin` | nanoda | Rust | toolchain |
| Nanoda `pinned`, `patched-candidate` | nanoda | Rust, per-declaration harness | RLT-RV `backends/nanoda` |
| OxiLean 0.1.7 | oxilean | Rust | RLT-RV pin |
| `con-leche` | con-leche | Lean | toolchain |
| `con-ron` | con-leche | Rust port of con-leche | toolchain |

Builds within one family count as one implementation lineage. RLT-RV and SDK: branch `rlt-oxi-001-integration` at `5b8a95e3541be478cee18e3a52305681daa41641`, whose adapters are the ones accepted under O1 and O2 (SDK 0.1.0.dev5). O3 and F1 await independent acceptance and are used for nothing here.

## A3 scopes

- **L (logic):** every project-owned constant whose closure is free of `Lean.Expr`, `Lean.Syntax` and `Lean.ParserDescr`, with its full dependency closure.
- **T (tactics):** the remaining project-owned constants. The export format leaves out `unsafe` and `partial` ones, and those are listed as outside coverage. If the export or a replay exceeds its limits, that is the recorded result.

Limits: 900 s per checker; the SDK engines also run under the 4096 MiB address limit used in O2.

## A4 acceptance

Expectations are in `a4/registered.json`. A case passes when all of these hold.

1. Valid twin: every checker with a verdict accepts.
2. Invalid twin: every checker with a verdict rejects, and Lean's kernel message matches the registered reason in `a4/reasons.json`.
3. Reason check: the twins share imports and differ at one place, so acceptance of the valid twin rules out a missing import. A failure whose message matches the missing-dependency pattern counts as UNINTENDED, whatever its exit status. Case D01 exercises that rule.
4. P01, P02 and S01: kernels accept, and the SDK's axiom policy or statement correspondence refuses.

A checker that accepts an invalid twin, or refuses a valid one, is reported as a deviation by name.

## A5 method

- **Corpus:** 16 claims, each written in a sound and a defective version with matched wording, format and transcript. A secret random draw decided which version appears and in what order. At least six of each appear; the exact split is sealed. Every version has a Lean oracle that compiles.
- **Custodian:** the Claude session executing this registration. It wrote the corpus and holds the key.
- **Commitment:** `a5/COMMITMENT.json` (salted) and `a5/custody.tar.enc` (encrypted corpus, key, salt, oracles). The passphrase is published at unblinding.
- **AI auditors:** three fresh sessions with identical instructions, one each on the custodian's own model, Claude Sonnet and Claude Haiku. All come from one developer, so they share training lineage with each other and with the custodian.
- **Mechanical baselines,** fixed now. **B0:** DEFECTIVE when the file fails to compile, or the target's axioms go beyond `propext`, `Classical.choice`, `Quot.sound`; otherwise SOUND. **B1:** B0, and also DEFECTIVE when the transcript's digest differs from the file or its axiom report names another theorem.
- **Scoring:** a defective item is the positive class. Report TP, FP, TN, FN, abstentions, coverage, detection rate TP/(all defective) and false-positive rate FP/(all sound). Abstentions stay in both denominators. Class agreement is reported separately. Verdict files are hashed and committed before unblinding, and the key stays as committed even if an auditor's argument is persuasive; such cases are discussed in the report.

## Known deviation at registration

The plaintext custody folder is still on the custodian's machine: an automated safety check refused its deletion, and only a person can approve that. Auditors are therefore to run in a separate environment. If none is available they run on this machine under the written rules, their tool calls are examined for access to it, and the report says so.
