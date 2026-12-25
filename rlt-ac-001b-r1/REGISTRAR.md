# Registrar instructions for Dan

You keep the ledger, supply the random number and publish each head. **See no item, label or review before `REVEAL`.** `A` stands for `python3 rlt-ac-001b-r1/tools/accal.py`.

## The anchor file

Keep `anchors.json` outside the round's folder, in a place that custodian, host and development sessions cannot write. This session can push to `thinkthoughts/lean4-itree`, so choose another place: for example a repository without shared access, plus a copy sent to a second person.

```json
{"format": "accal/anchors/2", "round": "...", "kept_at": "where this file is kept",
 "anchors": [{"seq": 1, "event": "POOL", "head": "...", "published": "2027-01-05T17:00:00Z", "where": "link or message"}]}
```

Every step prints `seq`, `event` and `head`. Publish the head, then add the line. Required: **`POOL` before the random number, and the last entry.** Recommended: every entry.

## Steps

| | Command | Note |
|---|---|---|
| 1 | `A register-pool PUBLIC` | then publish and anchor **before step 2** |
| 2 | `A randomness PUBLIC "$(openssl rand -hex 32)" "openssl on my Mac" --anchors FILE` | once. Refused while `POOL` is unanchored; a second number is refused too |
| 3 | send `PUBLIC` to the custodian, who packs the bundle | |
| 4 | `A open PUBLIC` | checks pool membership, count and order. Give the host `bundle.zip` and its SHA-256 only |
| 5 | `A submit PUBLIC DIR` for each auditor, or `A forfeit PUBLIC AUDITOR technical "note"` | reasons: `technical`, `withdrawn`, `not-run` |
| 6 | `A incident PUBLIC FILE` | whenever isolation is in doubt, also later |
| 7 | `A close PUBLIC`, anchor, then ask the custodian for the reveal | |
| 8 | `A verify PUBLIC --anchors FILE` and `python3 rlt-ac-001b-r1/tools/draw_check.py PUBLIC` | the second program repeats the draw by itself |
| 9 | `A dispute`, `A rule` for each disputed item, then anchor the last entry | |
| 10 | `A reconcile PUBLIC result.json --anchors FILE` | |

`A void PUBLIC "reason"` ends a round for good. A new round needs new items, a new id and a new folder.

A random number that you try out and replace, or that somebody suggests to you, would undo the purpose of your role. Take the first one.
