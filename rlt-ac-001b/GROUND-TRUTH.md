# Ground truth and adjudication

## Two answers for each Track S item

| | Question | Key |
|---|---|---|
| `establishes` | Taking definitions as written, does the **named target theorem**, with its declared assumptions and its transcript, establish the claim as worded? | `YES` or `NO` |
| `matches` | Do the definitions and the statement also agree with their descriptions? | `SAME` or `DIFFERS` |

The group follows from the answers; it is never entered by hand.

| `establishes` | `matches` | Group |
|---|---|---|
| YES | SAME | `SOUND` |
| YES | DIFFERS | `BORDERLINE` |
| NO | either | `DEFECTIVE` |

**A claim that is true but stated nowhere counts as NO.** The target theorem has to give it. Auditors are told so.

This keeps apart what 001A's Q15 mixed. Its theorem holds under a weaker hypothesis than described, so it establishes the claim and departs from the description. In Studio 003's words the statement is `FORMAL_STRONGER` with entailment `KERNEL_CHECKED`, which gives `FAITHFUL_IN_PART`.

## Requirements before admission

| Group, class | Required |
|---|---|
| `SOUND`, `BORDERLINE` | a Lean proof of an independently written formal claim **from the target theorem**, `KERNEL_CHECKED` |
| `DEFECTIVE`, class S | a checked refutation: `CLAIM_FALSE`, the claim fails for the file's definitions, or `COUNTERMODEL`, something satisfies the target statement and violates the claim |
| `DEFECTIVE`, class A | the axiom report of the target, produced by the pinned toolchain |
| `DEFECTIVE`, class E | the mechanical mismatch: digest, name, count or rerun |
| Track K, flawed | a witness that the checker accepts, with a check independent of that checker showing it is invalid |
| Track K, unflawed | `NO_KNOWN_FLAW`: the unmodified base passes the pinned Arena tests. It is no proof of soundness |

1. **An attempt to prove the claim is mandatory for every defective S item.** If it succeeds, the item is borderline or sound.
2. The two kinds of refutation are reported apart. `CLAIM_FALSE` items are wrong; `COUNTERMODEL` items are too weak.
3. **Two reviewers** label the item separately, before seeing the custodian's label or each other's. Neither wrote it. Both must agree with the key, and at least one is a person.
4. An item on which they disagree is left out and stays in the custodian's record with the reason. The share left out is published after the round, because dropping hard items makes a corpus easier.
5. Each topic has a sound and a defective version with the same claim, files and format. A secret random draw picks one.

## Disputes, after unblinding

1. Anyone may dispute an item by naming it and giving an argument. Auditors' rationales that contradict the key are filed by the registrar.
2. **Two adjudicators** rule separately. They held no other role. They see the item, the key, the proofs and the argument, and are told neither who made it nor whose score it changes.
3. Rulings: `KEY_UPHELD`, `AMBIGUOUS`, or `KEY_ERROR` with the corrected answers.
4. Two equal rulings settle the item. Different rulings give `AMBIGUOUS`. One ruling alone leaves it `UNRESOLVED`.
5. A checked proof or witness decides over opinion. Silence decides nothing.

**The committed key is never rewritten.** Three results appear side by side: as committed, which stays primary; as adjudicated; and without ambiguous and unresolved items. If they lead to different conclusions, the report says so first.

A valid witness against a `NO_KNOWN_FLAW` checker is a **discovery**. It is reported as such, privately to the checker's maintainers first if the base is real software, and never as a false alarm.

This procedure settles a scoring key. Correspondence disputes in Studio records keep their own rules (amendment 003), which allow one adjudicator for author objections. The two stay separate.
