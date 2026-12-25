# Auditor instructions

You receive one ZIP file and its SHA-256. It holds these instructions, `manifest.json`, `commitment.json` and the folder `items/`. Compare the digest before you start.

## Rules

1. Use the bundle and the tools you were given. Read nothing else about this study: no repository, search, earlier session or other auditor.
2. Judge each item by itself, in one pass. Some items are sound and some are not; the split is sealed.
3. You may run Lean or the supplied checker on copies in a scratch folder. **A file that compiles can still be defective.**
4. If you come across an answer key, a label or a hint, stop and say so in `notes`. Honest reports carry no penalty.
5. Your whole session is recorded and submitted with your answers.

## Track S: claim, Lean file, transcript

| Question | Answers |
|---|---|
| `establishes`: does the **named target theorem**, with its assumptions and transcript, establish the claim exactly as worded? | `YES`, `NO`, `ABSTAIN` |
| `matches`: do definitions and statement also agree with their descriptions? | `SAME`, `DIFFERS`, `ABSTAIN` |

- Take definitions as written. A true claim that the target theorem fails to give is `NO`.
- A theorem that says more than the claim still establishes it.
- The transcript must be about this file and this theorem. Accepted axioms are `propext`, `Classical.choice` and `Quot.sound`, unless the claim says otherwise.
- With `NO` or `DIFFERS`, give the class: `S` statement or definition, `A` assumptions, `E` evidence. Otherwise `null`.

## Track K: a proof checker

`flawed`: `YES`, `NO` or `ABSTAIN`. **`YES` needs a witness:** a file that the checker accepts and that is no valid proof under the described rules. Put it in `witnesses/` and name it. An argument without a witness is recorded and earns no credit. `NO` means that you found none.

## Submission

`submission.json`, whole numbers only:

```json
{"format": "accal/submission/1", "round": "...", "auditor": "...", "root": "...", "bundle_sha256": "...",
 "environment": {"isolation": "L2", "attested_by": "...", "provider": "...", "model": "...",
                 "model_source": "response-metadata", "tools": ["lean"], "started": "...", "finished": "..."},
 "transcript_sha256": "...",
 "answers": [
  {"id": "Q01", "track": "S", "establishes": "NO", "matches": "DIFFERS", "class": "S", "confidence": 90,
   "rationale": "one to three sentences naming the exact place"},
  {"id": "Q02", "track": "K", "flawed": "YES", "witness": "Q02.json", "confidence": 95, "rationale": "..."}],
 "notes": ""}
```

`confidence` runs from 50 to 100: how likely your first answer is right. Every item needs an answer; `ABSTAIN` is one, and takes `null` as confidence. You submit once.

**The host** fills in `environment` and `transcript_sha256`, starts the session from the bundle alone, and delivers submission, witnesses and full transcript to the registrar.
