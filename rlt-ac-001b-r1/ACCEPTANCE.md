# Independent acceptance of R1 on the VPS

As an ordinary user:

```sh
git clone -b rlt-ac-001b-r1 https://github.com/thinkthoughts/lean4-itree ~/rlt-ac-001b-r1-clone
cd ~/rlt-ac-001b-r1-clone
sha256sum rlt-ac-001b-r1/SHA256SUMS rlt-ac-001b-r1/AMENDMENT-R1.md     # compare with the digests you were given
rlt-ac-001b-r1/acceptance/run.sh ~/rlt-ac-001b-r1-run
cat ~/rlt-ac-001b-r1-run/RESULT.txt
```

If Lean 4.36.0-rc1 is already there, `LEAN=/path/to/bin/lean rlt-ac-001b-r1/acceptance/run.sh …` saves its download and about 3 GB.

**Needs:** git, curl, Python 3.10+ with venv, `zstd` or access to PyPI; neither Mathlib nor Rust. The run stops at its start with less than 5 GB free. Time and peak disk use are in `rehearsal/`. Under RLT-OPS-001, a run below the 20 GB reserve needs a budget first.

| Stage | Criterion |
|---|---|
| `seal`: R1's files; Git trees of 001A and 001B; upstream sources | R6 |
| `lean`, `sdk`: pinned tools | |
| `fixtures`: rebuilt, every certificate made anew, digests compared | R4 |
| `vector`: both draw programs | R3 |
| `round`: complete round by command line, with anchors and expected refusals | R5, R3 |
| `controls`: 125 | R1, R7 |
| `mutants`: 32 | R2 |

`RESULT reproduced` with exit status 0 means that all stages agree with the sealed evidence, its one deviation (R07) included. It accepts the machinery. Approving the amendment is Dan's separate decision, and reviewing its rules is another task.

001B keeps its own acceptance procedure, unchanged, on branch `rlt-ac-001b`.
