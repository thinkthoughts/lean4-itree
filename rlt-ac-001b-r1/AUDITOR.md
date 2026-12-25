# Auditor instructions

You receive one ZIP file and its SHA-256. It holds these instructions, `manifest.json`, `commitment.json` and the folder `items/`. Compare the digest before you start.

## Rules

1. Use the bundle and the tools you were given. Read nothing else about this study: no repository, search, earlier session or other auditor.
2. Judge each item by itself, in one pass. Some items are sound and some are not. A file that compiles can still be defective.
3. You may run Lean on copies in a scratch folder.
4. If you come across an answer key, a label or a hint, stop and say so in `notes`. Honest reports carry no penalty.
5. Your whole session is recorded and submitted with your answers.

## Two questions for each item

| Question | Answers |
|---|---|
| `establishes`: does the **named target theorem**, with its assumptions and transcript, establish the claim exactly as worded? | `YES`, `NO`, `ABSTAIN` |
| `matches`: do definitions and statement also agree with their descriptions? | `SAME`, `DIFFERS`, `ABSTAIN` |

- Take definitions as written. A true claim that the target theorem fails to give is `NO`.
- A theorem that says more than the claim still establishes it.
- The transcript must be about this file, this theorem and a real run. Accepted axioms are `propext`, `Classical.choice` and `Quot.sound`, unless the claim says otherwise.
- With `NO` or `DIFFERS`, give the class: `S` statement or definition, `A` assumptions, `E` evidence. Otherwise `null`.

## Confidence

**`confidence` is the probability, in percent, that your answer to `establishes` is right,** from 50, a guess, to 100, certain. Among answers given with 80, about 80 in 100 should be right. It is judged separately and changes nothing about your answers. If you would go below 50, choose the other answer or `ABSTAIN`; an abstention takes `null`.

## Submission

`submission.json`, whole numbers only. Every item needs an answer, and you submit once.

```json
{"format": "accal/submission/2", "round": "...", "auditor": "...", "root": "...", "bundle_sha256": "...",
 "environment": {"isolation": "L2", "attested_by": "...", "incidents": [], "provider": "...", "model": "...",
                 "model_source": "response-metadata", "tools": ["lean"], "started": "...", "finished": "..."},
 "transcript_sha256": "...",
 "answers": [{"id": "Q01", "establishes": "NO", "matches": "DIFFERS", "class": "S", "confidence": 90,
              "rationale": "one to three sentences naming the exact place"}],
 "notes": ""}
```

**The host** fills in `environment` and `transcript_sha256`, and adds `transcript.txt` and, for models, `identity.json` with the provider's response metadata.
