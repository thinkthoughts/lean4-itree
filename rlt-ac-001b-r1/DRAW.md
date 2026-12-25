# Pool commitment and draw: exact rules

All digests are SHA-256, written as 64 lowercase hexadecimal digits. `canonical(x)` is UTF-8 JSON with sorted names, separators `,` and `:`, unescaped characters and whole numbers only. `"…\n"` is text ending in a line feed. `+` joins bytes; digests are joined as text.

## Pool

Topics are named `T001` and versions `V1`, so that names give nothing away. For each admitted version:

```
meta    = {"topic", "version", "cell", "authorship"}        cell: SOUND, BORDERLINE, S, A or E
content = {"label": the whole label, "public": [{"path", "sha256", "bytes"}, …] sorted by path}
meta_leaf    = sha256("accal/meta/2\n"    + canonical({"round", "salt": meta_salt,    "meta"}))
content_leaf = sha256("accal/content/2\n" + canonical({"round", "salt": content_salt, "content"}))
leaf         = sha256("accal/leaf/2\n" + meta_leaf + "\n" + content_leaf)
```

Both salts are 32 random bytes. `pool.json` lists the leaves in ascending order, which hides topics and versions. It also holds round, table, roles, roster, exclusions (number and digest), marker digest and registration digest. `pool_root = sha256("accal/pool/2\n" + canonical(pool.json without pool_root))`.

## Random number

After `POOL` is in the ledger and its head is published, the registrar supplies 32 random bytes as 64 digits, for instance from `openssl rand -hex 32`.

```
seed = sha256("accal/seed/2\n" + pool_root + "\n" + random)
```

## Selection

For attempt t = 0, 1, 2, …, 9999, with no topic used at the start of an attempt:

1. Take the cells in the order `BORDERLINE`, `A`, `E`, `S`, `SOUND`, and within each the kinds `chatgpt-assisted`, `claude-assisted`, `unassisted`.
2. Rank the versions of that cell and kind by `sha256("accal/pick/2\n" + seed + "\n" + t + "\n" + leaf)`, ascending.
3. Take them in rank order, skipping topics already used, until the number in the table is reached. A topic gives one item.
4. If a number is out of reach, the attempt fails and the next begins.

The first successful attempt is the draw.

**Freedom.** At the commitment the program repeats the selection for the 600 trial numbers `sha256("accal/trial/2\n" + i)`, i = 0 … 599, used as seeds, and lists the versions that none of them selects. A scored pool with such versions is refused.

## Order

Selected items are sorted by `sha256("accal/order/2\n" + seed + "\n" + leaf)`, ascending, and named `Q01`, `Q02`, …. This step needs no secret, so anybody can check it when the round opens.

## What each cheat runs into

| Attempt | Found at | How |
|---|---|---|
| second pool or second random number | at once | the ledger allows one of each |
| changing, adding or removing a version after the commitment | packing | digests differ from `pool.json` |
| an item from outside the pool | `OPEN` | its leaf is missing there |
| leaving one out, showing one twice, or another order | `OPEN` | count, repetition, order |
| another committed item in place of a drawn one | `REVEAL` | the repeated selection differs |
| opening only part of the pool | `REVEAL` | every leaf needs its entry |
| false cell or authorship for a drawn item | `REVEAL` | entry and certificates disagree |
| giving up a round after seeing the draw | at once | `VOID` stays in the ledger |

**What stays open.** Contents of versions that were not drawn remain sealed, so their cell and authorship rest on the custodian's word. The result states their number. A custodian and a registrar who work together can still choose the draw. Items left out before the commitment are visible only as a number with reasons.

## Test vector

`controls/vector.json` holds a synthetic pool, a random number and the resulting draw. Both implementations must reproduce it.
