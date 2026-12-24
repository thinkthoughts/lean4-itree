# Independent acceptance

Run as an ordinary user on the VPS, from a fresh clone:

```sh
git clone -b rlt-ac-001a-candidate https://github.com/thinkthoughts/lean4-itree rlt-ac-001a-clone
cd rlt-ac-001a-clone && git rev-parse HEAD     # compare with the commit you were given
nohup rlt-ac-001a/acceptance/run.sh ~/rlt-ac-001a-run > ~/rlt-ac-001a.out 2>&1 &
```

- **Disk and time:** measured in `rehearsal/`. The script stops before downloading anything if less than 9 GB is free. Under RLT-OPS-001 a run that goes below the 20 GB reserve needs a transitional budget approved by Dan first.
- **Needs:** git, curl, Python 3.10+ with venv, and Rust 1.97.0. To use the executables accepted under O1, set `OXILEAN_VERIFY`, `NANODA_PINNED` and `NANODA_PATCHED`; each needs its provenance file beside it.
- **Result:** the last line of `RESULT.txt` is `RESULT reproduced` when all 18 stages pass; exit status 0. Each stage has its own log. `RECEIPT.sha256` covers the run's top-level files.

**Eighteen stages.** Seal; upstream sources; altered copies refused; A5 commitments and score; toolchain; A5 oracles; baselines; dependencies; build; environment audit; correspondence proofs; exports; bundled checkers; SDK; backends; SDK engines; A4 controls; fresh Lean replay.

**What a pass shows.** The build, audit, exports, checker statuses, controls and scoring reproduce from the registered inputs. It leaves three things to a person: the reading of the ten claims, the judgement on Q15, and the auditors' blinding, which happened once and cannot be replayed.

**Optional, where `bwrap` is installed.** This closes the one BLOCKED mode:

```sh
cd ~/rlt-ac-001a-run/lib && PATH=~/rlt-ac-001a-run/lean/bin:$PATH lake check --paranoid
```

Remove the work folder afterwards with `rm -rf ~/rlt-ac-001a-run`, once the receipt and logs are archived.
