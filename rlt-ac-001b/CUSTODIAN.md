# Custodian instructions

**Start only after Dan has approved this registration.** You write the items, hold the key and never audit.

## Set up

1. Work on a machine and account that no auditor uses. Keep the folder offline or encrypted to a person's key. Never commit it, encrypted or otherwise.
2. Write `round.json`: round id, tracks, target sizes, minimum per class, roster, everyone's role, and a fresh random marker. `"disposable": false` needs the recorded approval with this registration's SHA-256.
3. State in it which model, if any, helped to write each item.

## Write items

Each topic is a folder with at least two versions:

```
items/TOPIC/VERSION/public/   CLAIM.md  Item.lean  EVIDENCE.txt     what auditors see
items/TOPIC/VERSION/oracle/   proof, refutation, axiom report or witness
items/TOPIC/VERSION/label.json
```

- Same claim, file names and format in every version. One defect, one code from [TAXONOMY.md](TAXONOMY.md).
- Write new material. Published items, 001A's included, are fixtures only.
- Make the evidence by a real run. For class E, alter exactly one thing.
- Leave the marker in every oracle file. Keep it, labels and codes out of `public/`.
- **Try to prove the claim from each defective S item.** Success means the item is no defect.
- Track K: change the pinned base in one place, keep the code readable, run the pinned Arena tests, and keep the witness.

## Review, draw, commit

1. Send `public/` only to two reviewers, separately. Record their answers unchanged.
2. `python3 tools/accal.py admit SEALED` must accept every item.
3. `python3 tools/accal.py pack SEALED PUBLIC` draws versions and order, writes `bundle.zip` and `commitment.json`, and keeps salts and draw in `SEALED`.
4. Give `PUBLIC` to the registrar. Tell nobody the split.

## After CLOSE

`python3 tools/accal.py reveal SEALED PUBLIC` opens the key once every registered auditor has submitted or forfeited. Unused versions stay sealed and unpublished; list how many there are.

Report any slip at once: an item shown, a file synced, a hint given. The affected items or the round are then void, and the record stays.
