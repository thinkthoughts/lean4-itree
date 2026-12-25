# Independent acceptance of the 001B infrastructure

Run as an ordinary user, from a fresh clone:

```sh
git clone -b rlt-ac-001b https://github.com/thinkthoughts/lean4-itree rlt-ac-001b-clone
cd rlt-ac-001b-clone && sha256sum rlt-ac-001b/SHA256SUMS      # compare with the digest you were given
rlt-ac-001b/acceptance/run.sh ~/rlt-ac-001b-run
```

**Needs:** git, curl, Python 3.10+ with venv, and `zstd` or access to PyPI. The script downloads Lean 4.36.0-rc1 by pinned digest, unless `LEAN` names that version's `lean`, and installs the accepted SDK from its pinned commit. It needs no Mathlib and no Rust. Measured disk use and time are in `rehearsal/`; the run stops at the start with less than 5 GB free.

| Stage | Criterion |
|---|---|
| seal, tree of `rlt-ac-001a/`, upstream sources | B6 |
| Lean, SDK, fixtures: rebuilt, every proof and refutation checked, digests compared | B5 |
| toy witnesses | B5 |
| round through the command line, reconciled twice | B3 |
| controls: 93, compared with the sealed results | B1, B4, B8 |
| mutants: 18 | B2 |

`RESULT reproduced` and exit status 0 mean that every stage agrees with the sealed evidence, its one deviation (U03) included. This accepts the machinery. **Reviewing the protocol is a separate task,** and so is approving it.

For the review, these questions matter most:

1. Do the two answers settle cases like Q15 for you, before you read the key?
2. Can you think of a way to learn an item's label from the bundle?
3. Can the custodian or the registrar gain from cheating in a way the record hides?
