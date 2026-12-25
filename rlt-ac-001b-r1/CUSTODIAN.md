# Custodian instructions, R1

**Start only after Dan has approved R1 and the roles are filled.** These replace 001B's custodian instructions. You write or collect the items, hold the key, and choose nothing once the pool is committed.

1. **Work apart.** Your machine and account serve no auditor and no host. Keep the folder offline or encrypted to a person's key, and commit it nowhere.
2. **Topics** are named `T001`, `T002`, …; versions `V1`, `V2`, …. Leave meaning out of the names, and put the versions in no fixed order. Each topic has a sound and at least one defective version, with the same `CLAIM.md`, file names, author and assistance.
3. **Four certificates** for each version, each with its own files, as in [AMENDMENT-R1.md](AMENDMENT-R1.md) section 2. Enter the verdicts and the code; the program derives cell and key and refuses a contradiction. For every defective S item, first try to prove the claim.
4. **Reviews:** give reviewers `public/` only, for every version, and record their answers unchanged. A version on which they disagree leaves the pool; list its topic and reason under `excluded` in `round.json`.
5. **Commit everything at once:**
   ```sh
   python3 tools/accal.py admit SEALED
   python3 tools/accal.py commit-pool SEALED PUBLIC
   ```
   Send `PUBLIC` to the registrar and change nothing in `SEALED` from here on.
6. **After the registrar's random number:** `python3 tools/accal.py pack SEALED PUBLIC` makes the bundle. Return `PUBLIC`.
7. **After `CLOSE`:** `python3 tools/accal.py reveal SEALED PUBLIC` opens the whole pool: contents of the drawn versions, and cell and assistance of all others.

Report any slip at once. A shown item or a hint voids the round, and the record stays.
