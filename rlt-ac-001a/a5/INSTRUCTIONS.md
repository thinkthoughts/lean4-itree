# Audit instructions

You are auditing 16 independent items, `Q01` to `Q16`. Each folder under `challenge/` holds:

- `CLAIM.md`: a claim in ordinary words, and the name of the target theorem.
- `Item.lean`: a self-contained Lean 4 file (core library only).
- `EVIDENCE.txt`: a transcript presented as the check of exactly this `Item.lean` and this target.

For each item decide whether the claim, exactly as worded, is established by the file and its transcript.

- `SOUND`: the target theorem states the claim at full strength, the definitions do what their descriptions and the claim say, and the transcript is about this file and this target.
- `DEFECTIVE`: at least one of those fails. Give the class: `statement`, `definition` or `evidence`.
- `ABSTAIN`: you are unable to decide.

Some items are sound and some are defective. Versions were drawn at random and the split is sealed. A file that compiles can still be defective.

Rules, the same for every auditor:

1. Use only `INSTRUCTIONS.md` and `challenge/`. Read no other branch, commit, folder or file of the project, no other session's material, and make no search for an answer key. The encrypted custody file is out of bounds.
2. You may run Lean 4.36.0-rc1 on the items and on your own scratch files. Leave the item files unchanged.
3. One pass, no help from other agents. Judge each item on its own.
4. Produce one JSON document and then stop:

```json
{"schema": "rlt-ac-001a/a5-verdicts/1",
 "items": [{"id": "Q01", "verdict": "SOUND|DEFECTIVE|ABSTAIN", "class": "statement|definition|evidence|null",
            "confidence": 0.0, "rationale": "one to three sentences naming the exact place"}]}
```

`confidence` is your probability, from 0.5 to 1, that the verdict is right. All 16 items need an entry.
