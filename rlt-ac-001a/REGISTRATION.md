# RLT-AC-001A — Source intake, kernel agreement, and auditor calibration

Status: source intake PASS; kernel replay and blinded evaluation PENDING.
Registered 2026-12-23. Motivated by Adam Chlipala, [How to Believe Formal Proofs (Productive Signaling)](https://stng.substack.com/p/how-to-believe-formal-proofs-productive), 2026-12-22. The upstream repository is MIT PLV's lean4-itree; its AUTHORS file credits Paul Mure and Joonhyup Lee, not Chlipala individually.

## Registered input

- Upstream: https://github.com/mit-plv/lean4-itree
- Fork: https://github.com/thinkthoughts/lean4-itree
- Both main refs checked at intake: `7f48fefaa2f12f599e6c4aa2be1ef39d5466122b`.
- Upstream tree: `b1ea56f395745f4b9e23be79e2ccba6f6e63b034`.
- Lean: `leanprover/lean4:v4.36.0-rc1`.
- Lake declares Mathlib by scope/name without a version. No lake-manifest.json is present in the pinned tree. This is a reproducibility gap, not a mathematical defect.
- Candidate resolution for a separate controlled build: Mathlib tag v4.36.0-rc1, commit `625d8914199bc567cca9b91f90e8e5afafa5ae51`. Its lean-toolchain was checked and matches upstream. This is a version-matched choice, not evidence of the authors' original dependency resolution. Preserve the original Lake configuration; record any pinning patch separately and freeze the complete resolved manifest and package commits.

## Executed source intake

All 14 tracked source blobs were fetched at the upstream pin using the GitHub API, independently recomputed as Git blob IDs from their bytes, and matched the pinned tree inventory. The separate Python intake utility was exercised on these downloaded bytes, not a compiled environment.

| Check | Observed |
|---|---:|
| Tracked blob IDs matching | 14/14 |
| Lean source files | 8 |
| Lean source lines (including comments/blanks) | 1,141 |
| Lexical theorem/lemma declaration pattern hits | 51 |
| Lexical sorry/admit/axiom/unsafe word hits | 0 |
| Intake controls (clean, altered byte, missing file, restored) | 4/4 expected outcomes |

The two negative intake controls deliberately appended a newline to ITree/Basic.lean and removed Paco.lean in temporary copies. Both returned failure. These controls test source-integrity checking, **not proof-checker soundness or auditor detection rate**. The lexical inventory is not an elaborated theorem count or an axiom audit.

Reproduce from a fresh clone of the fork branch:
```sh
git clone -b rlt-ac-001a https://github.com/thinkthoughts/lean4-itree.git
cd lean4-itree
python3 rlt-ac-001a/intake.py .
git diff --exit-code 7f48fefaa2f12f599e6c4aa2be1ef39d5466122b -- ITree ITree.lean Paco Paco.lean lakefile.toml lean-toolchain AUTHORS LICENSE README.md .gitignore
```

## Acceptance stages (registered before mathematical runs)

A1 — Clean build. Resolve the candidate Mathlib pin in a disposable checkout, preserve the patch and full dependency manifest. Record environment, dependency closure, build commands and exit codes. Build both ITree and Paco explicitly, even though only ITree is a default target. Refuse unexplained source edits or dependency drift.

A2 — Environment audit. Enumerate the actual project-owned declarations from the elaborated environment (including private/generated names where accessible); map public claims to names; report types, body status, transitive axioms, and any sorryAx dependence. Record unsupported declarations separately. Count source-level named theorems and compiled declarations separately.

A3 — Independent checkers. Use the existing RLT SDK/RV and verify their current invocation and capabilities from their actual pinned documentation rather than assuming version compatibility. Attempt fresh Lean replay and same-export Nanoda/OxiLean replay. Freeze export digest, selected declaration closure, checker commits/binaries/configuration/logs and statuses. Report PASS, FAIL, UNSUPPORTED, TIMEOUT, or BLOCKED per checker and declaration scope. Missing exports, omitted declarations or unsupported versions cannot count as success. Separate evidence of implementation independence from shared logical assumptions, export/translation dependencies and TCB components; report unknowns rather than assuming independence.

A4 — Negative controls. On disposable copies only, generate type/term defects in valid small analogues of ITree return, map, bind and equality properties. Register both valid and invalid examples before executing. Test that invalid terms are rejected and valid terms are accepted; independently verify that an expected rejection is for the intended reason and not a missing import or unrelated compilation failure. No attempt to change upstream production checker code, no claim that a rejected invalid theorem implies checker completeness.

A5 — Correspondence and auditor calibration. Separate from A4, develop a blinded challenge on a synthetic or isolated test corpus with valid controls and planted statement/definition/evidence mismatches, including valid proofs of weakened claims. Use at least six sound and six defective items as an initial pilot, with matched task constraints; do not publish the answer key with the challenge. A separate custodian must freeze a salted key commitment and oracle evidence before auditors see cases; each auditor submits a frozen verdict and rationale before unblinding. The public plan is not a blinded corpus. Report TP/FP/TN/FN, abstentions, coverage, detection rate and false-positive rate with raw denominators. Report tool/agent identity and common dependencies; independent sessions are not automatically independent implementations. A pilot of these sizes does not establish general detection rates for production kernel soundness bugs.

A6 — Evidence and reconciliation. Publish sealed registered inputs, actual evidence and deviations, versioned logs and hashes, a fresh replay command, and a concise report. Do not change acceptance expectations after results without a new registration. Request independent VPS reproduction of the sealed candidate.

## Claim boundaries

Kernel agreement, correspondence, and auditor effectiveness are different observables. The first can increase confidence in a scoped formal replay; the second asks whether the checked statement is the intended one; the third requires a known independently established ground truth and blinded evaluation. Agreement alone establishes none of the latter two.

Current limitations: Lean/Lake are not installed in the intake execution environment and direct Git transport failed certificate validation. No kernel replay, axiom inventory, production checker bug, or auditor detection-rate result is claimed. The intake is ready for the existing RLT/Claude development and independent VPS workflow.
