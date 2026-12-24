# Independent checking of lean4-itree

**For Paul Mure, Joonhyup Lee and the MIT PLV group.** RLT-AC-001A, 23 December 2026. Prepared by D. Hawkley (RLT FRO) with Claude, which ran the checks and drafted this report. Subject: [mit-plv/lean4-itree](https://github.com/mit-plv/lean4-itree) at `7f48fefaa2f12f599e6c4aa2be1ef39d5466122b`, unmodified. Status: developer result, awaiting independent reproduction.

## Summary

All 51 theorems and lemmas in the source replay successfully in five separately developed proof checkers. They rest on at most Lean's three standard axioms, and `sorry` appears nowhere. We found no error in a proof.

Three things may be useful to you:

1. **`iter` carries one more silent step than the Rocq original.** The exact relation is proved below.
2. **The build leaves its Mathlib version open,** so a later checkout can resolve to different dependencies.
3. **The README says "using QPFs",** while the type is built directly from `PFunctor.M`.

## What the checkers say

We built the library with Lean 4.36.0-rc1 and Mathlib `625d8914199b`, a version-matched choice of ours. The elaborated environment holds 441 constants from the project. The export format leaves out 8 compiler-generated `unsafe` or `partial` ones; the other 433 were exported with everything they depend on.

| Checker lineage | Written in | Project constants accepted |
|---|---|---:|
| Lean kernel | C++ | 433 of 433 |
| lean4lean | Lean | 433 of 433 |
| Nanoda (three builds) | Rust | 433 of 433 |
| con-leche, and con-ron, its Rust port | Lean, Rust | 433 of 433 |
| OxiLean 0.1.7 | Rust | 420 of 433; 13 unsupported |

The 13 are tactic implementations in `PacoDefs.lean` whose dependencies use nested inductive types, which OxiLean declines. Every theorem is among the 420. No checker rejected anything.

**What the agreement rests on.** All five lineages read one export file, written by Lean's own exporter from an environment that Lean elaborated. They share Lean's type theory and the axioms `propext`, `Classical.choice` and `Quot.sound`. lean4lean and con-leche are also compiled by Lean and run on its runtime. How far each project drew on the reference kernel's source is unknown to us. Agreement therefore supports the proofs as exported. Whether a statement says what a reader expects is a separate question, taken up next.

## What the statements say

We compared ten descriptions in the README and docstrings with the formal statements. This is one reader's reading.

**Well supported.** Strong bisimilarity `IEq` is equality in both directions. The functor and monad laws hold as equality of trees, for arbitrary event and result types. The accumulation theorem behind `pcofix` is stated for every monotone function on a complete lattice.

**`iter`.** The Rocq library ([DeepSpec/InteractionTrees](https://github.com/DeepSpec/InteractionTrees), `ITreeDefinition.v`, commit `75837e417853`) puts its silent step inside the continuation. Here `iter` starts in state `iterS`, which emits one first. For every `step` and `i` we prove:

```lean
iter step i = tau (bind (step i) (fun | .done r => ret r | .recur l => iter step l))
```

If `c` satisfies the Rocq defining equation, then `iter step i = tau (c i)`. So the two differ by exactly one leading `tau`, and a loop that finishes in its first pass gives `tau (ret r)` instead of `ret r`. They agree up to weak bisimilarity, which the library does not define yet. Until it does, the usual unfolding law fails as an equality. If the extra step is intended, a sentence in the source would help. If parity is wanted, starting in `bindS (step i)` gives the Rocq equation.

**`iter` and `interp` have no stated laws.** Both are definitions only, so checking says nothing yet about their behavior.

**Smaller additions.** We also prove that `ret`, `tau` and `vis` are pairwise distinct and exhaustive, and that `infTau` is the only tree with `t = tau t`. All of these proofs are in [`a2/Correspondence.lean`](a2/Correspondence.lean) and are yours to use.

## Suggestions

- Add `rev` to the Mathlib requirement, and commit `lake-manifest.json`, which `.gitignore` currently excludes.
- Change the README line to mention `PFunctor.M`. No project constant depends on anything in the `QPF` namespace.
- Decide whether the leading `tau` in `iter` is intended.

## How good are auditors at this?

Kernel agreement cannot catch a correct proof of the wrong statement. We measured that gap on a separate synthetic corpus, unrelated to your library. Sixteen items each paired a claim in words with a Lean file that compiles. Eight had a planted mismatch, chosen by a secret draw and committed by hash before anyone audited.

| Auditor | Defects found | False alarms |
|---|---:|---:|
| Compile, plus axiom check | 0 of 8 | 0 of 8 |
| The same, plus transcript check | 1 of 8 | 0 of 8 |
| AI auditor A (same model as the item author) | 8 of 8 | 0 of 8 |
| AI auditor B (Claude Sonnet) | 8 of 8 | 0 of 8 |
| AI auditor C (Claude Haiku) | 6 of 8 | 0 of 8 |

This is a small pilot, and its main result is the first row: compiling and checking axioms found none of the eight. The auditors' figures carry wide uncertainty. For 8 of 8, the 95% interval runs from 63% to 100%. All three auditors and the item author come from one developer and may share blind spots.

One of the eight items is debatable, through our own error. Its definition departs from its description, as planted, yet its theorem still implies the claim. Auditor C pointed this out. Without that item the AI auditors score 7, 7 and 6 of 7.

## Checking it yourself

```sh
git clone -b rlt-ac-001a-candidate https://github.com/thinkthoughts/lean4-itree && cd lean4-itree
rlt-ac-001a/acceptance/run.sh ~/rlt-ac-001a-run
```

The full record, with every deviation, is in [`RESULTS.md`](RESULTS.md). The study was prompted by Adam Chlipala's essay "How to Believe Formal Proofs (Productive Signaling)", cited in the registration.
