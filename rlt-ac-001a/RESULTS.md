# RLT-AC-001A · Results record

Developer result, 2026-12-23, awaiting independent acceptance. Registration `322e280d23f9`; Addendum 001 and frozen challenge `bfeec9d5489d`; verdicts frozen `6f7e0361a2ea`; unblinding after that commit. Upstream `main` is untouched, and so is the registered branch `rlt-ac-001a`.

## Stages

| Stage | Result | Basis |
|---|---|---|
| A1 clean build | **PASS** | ITree 1,540 jobs, Paco 8 jobs, both exit 0. The only edit is the Mathlib `rev` line. Nine package commits frozen |
| A2 environment audit | **PASS** | 441 constants: 263 definitions, 144 theorems, 16 constructors, 9 inductives, 9 recursors. No project axiom, no `sorryAx`. 51 source theorems map one to one |
| A3 checkers | **PASS on accepted scope; coverage partial** | No rejection. OxiLean: 13 constants UNSUPPORTED. 8 constants outside the export format. Sandboxed `lake check` BLOCKED here |
| A4 negative controls | **PASS, 5 of 24 cases with deviations** | Valid twins 90 of 90 verdicts accept. Invalid twins: 88 reject, 2 give no verdict, 0 accept |
| A5 calibration | **COMPLETE, with deviations** | Commitment verified; five verdict files frozen before unblinding |
| A6 evidence | **SEALED** | Independent run requested |

## Four observables, kept apart

**Kernel agreement.** 433 of 433 exported project constants pass in the Lean kernel, lean4lean, Nanoda and con-leche lineages. OxiLean passes 420. Record level: scope L 934 of 934 in both SDK engines; scope T 12,115 in Nanoda, and 10,735 in OxiLean with 1,380 unsupported (5 nested inductives, 1,375 dependents). Fresh native replays of `ITree.Monad`, `ITree.EffectAlgebra` and `Paco.Paco`, imports included, exit 0.

**Statement correspondence.** Ten claims read by one reader: 6 supported, 1 supported in parts, 2 definition only (`iter`, `interp`), 1 documentation difference (QPF). See `evidence/a2/claims.json`. A second reader is wanted.

**Auditor effectiveness.** Defective is the positive class; all five covered 16 of 16 with no abstention.

| Auditor | TP | FN | TN | FP | Detection, 95% interval | Class right |
|---|---:|---:|---:|---:|---|---:|
| B0 compile and axioms | 0 | 8 | 8 | 0 | 0/8, 0–37% | – |
| B1 B0 and transcript | 1 | 7 | 8 | 0 | 1/8, 0–53% | 1/1 |
| A, custodian's model | 8 | 0 | 8 | 0 | 8/8, 63–100% | 7/8 |
| B, Sonnet | 8 | 0 | 8 | 0 | 8/8, 63–100% | 8/8 |
| C, Haiku | 6 | 2 | 8 | 0 | 6/8, 35–97% | 6/6 |

A false-positive count of 0/8 has a 95% interval of 0–37%. C missed Q10 (transcript from another revision; the digest was there to compare) and Q15.

**Q15 is contestable.** "No outgoing step" was defined so that self-loops pass. That departs from its description, so it is defective under the instructions. The hypothesis is weaker, however, and the item's theorem implies the claim (`evidence/a5/q15.lean`, no axioms). C gave this argument. The committed key stands. Sensitivity: without Q15, A 7/7, B 7/7, C 6/7. With Q15 counted as sound, the same detection, and A and B each have 1 false alarm in 9.

The draw left four planted defects unused, among them the locally redefined `=` and the least-for-greatest fixed point. Two auditors at the ceiling means the pilot cannot rank them.

**Shared dependencies.**

| Shared by | Dependency |
|---|---|
| All checkers | Lean's type theory; `propext`, `Classical.choice`, `Quot.sound` |
| All export replays | One elaboration, one exporter (`lean4export` `df81913eee55`), the same bytes |
| lean4lean, con-leche | Lean compiler and runtime, as in the native checker |
| Three Nanoda builds | One lineage; the bundled revision is unidentified and differs in line numbers from ours |
| con-leche, con-ron | One design; con-ron is a port |
| Auditors A–C and custodian | One developer |

Unknown: how far each checker drew on the reference kernel's source, and the exact upstream revisions of the bundled checkers. RLT's own kernel took no part, since these statements lie outside its language.

## Deviations and negative results

1. **Custody.** The plaintext key folder stayed on the custodian's machine, because an automated check refused its deletion. Access times on all 42 files show no read before unblinding.
2. **Auditor location.** Separate remote environments were refused in this session, so auditors ran on the same machine in their own folders. This is the fallback in Addendum 001.
3. **Auditor transcripts.** Addendum 001 promised to examine the auditors' tool calls. Those transcripts were unavailable, so the check was not done; the access times are the only evidence. Exact model versions for B and C are unrecorded for the same reason.
4. **Q15,** above: custodian design error.
5. **Scope rule.** Lean's `autoParam` puts `Lean.Syntax` into the closure of ordinary theorems, so the monad laws landed in the "tactics" scope T. Both scopes were replayed in full.
6. **`leanchecker` crash.** Given more than one module, the 4.36.0-rc1 `leanchecker` ended with a segmentation fault: 10 of 10 runs on `ITree.Basic ITree.Monad`, and 10 of 10 on two Mathlib modules alone. One earlier run of the first pair passed. Single-module runs passed. The Mathlib control places the fault in the tool. Recorded as ERROR for that mode.
7. **`lake check --paranoid`** needs `bwrap`, which could not be installed here: BLOCKED. On one valid test export it ran with its sandbox switched off; the project itself went through each checker directly.
8. **N09X** (theorem whose type is data). Nanoda states the right reason, "must be `Prop`", through `Result::unwrap()`. RLT-RV's accepted harness files that message as an internal error, so two builds count as ERROR and the bundled build as FAIL. The effect is conservative: a missing rejection, never a false PASS.
9. **P01, P02.** con-leche and con-ron decline proofs that use `sorryAx` or an added axiom, where the registration expected kernels to accept. The SDK's axiom policy refused both as registered.
10. **Reason patterns.** lean4lean prints "Unknown constant `ident`" while formatting other errors, which matches our missing-dependency pattern in N05X and N09X. OxiLean writes `UnknownConstant`, which the pattern misses in D01. Read by eye, every message gives the intended reason.
11. **Executables.** OxiLean and Nanoda were built here from the accepted sources. Their digests differ from those accepted on the VPS under O1.
12. **Timing of scripts.** A4 expectations were registered before the runs. The scripts that run and evaluate A4 were written afterwards and apply those expectations literally.
13. **Toolchain digest.** Pinned from our own download; no second source confirmed it.
14. **First rehearsal failed.** The upstream `.gitignore` excludes `lake-manifest.json`, so the frozen manifest was missing from the first sealed candidate, `df6cea9212ec`, and the seal stage stopped the run. The file is now `lake-manifest.frozen.json`.
15. **Motivating essay.** We could not open it from here and rely on the registration's citation.

## Proposals for the RLT-RV backlog (no ID assigned)

- Classify Nanoda's `Result::unwrap()` on a named kernel reason as a rejection, with N09X as the fixture.
- Record checker lineage beside engine name, so that builds of one lineage are counted once.
- Match missing-dependency reasons on structured error fields rather than message text.

## Next step

Dan's independent run, [`ACCEPTANCE.md`](ACCEPTANCE.md). Sending the report upstream is a separate decision.
