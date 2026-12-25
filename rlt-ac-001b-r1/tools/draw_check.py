#!/usr/bin/env python3
"""Second implementation of the draw, written from DRAW.md without using accal.py.
  draw_check.py PUBLIC          repeat the draw of an opened round
  draw_check.py --vector FILE   check the test vector
It comes from the same author as accal.py: it catches slips, and shows no independence."""
import hashlib, json, pathlib, sys
def h(s): return hashlib.sha256(s if isinstance(s, bytes) else s.encode()).hexdigest()
def can(o): return json.dumps(o, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
def draw(root, rnd, table, pool):
    seed = h("accal/seed/2\n%s\n%s" % (root, rnd)); wanted = []
    for cell in "BORDERLINE A E S SOUND".split():
        for col, kind in enumerate(("chatgpt-assisted", "claude-assisted", "unassisted")): wanted.append((cell, kind, table[cell][col]))
    attempt = 0
    while attempt < 10000:
        order = {leaf: h("accal/pick/2\n%s\n%d\n%s" % (seed, attempt, leaf)) for leaf in pool}; taken, topics, complete = [], [], True
        for cell, kind, number in wanted:
            ranked = [l for _, l in sorted((order[l], l) for l, m in pool.items() if (m["cell"], m["authorship"]) == (cell, kind))]; found = 0
            for l in ranked:
                if found == number: break
                if pool[l]["topic"] in topics: continue
                topics.append(pool[l]["topic"]); taken.append(l); found += 1
            if found < number: complete = False; break
        if complete: return [l for _, l in sorted((h("accal/order/2\n%s\n%s" % (seed, l)), l) for l in taken)]
        attempt += 1
    raise SystemExit("no draw meets the table")
if sys.argv[1] == "--vector":
    v = json.loads(pathlib.Path(sys.argv[2]).read_text()); got = draw(v["pool_root"], v["random"], v["table"], {e["leaf"]: e for e in v["entries"]}); assert got == v["draw"], "vector differs"; print("vector reproduced:", len(got), "items"); sys.exit()
d = pathlib.Path(sys.argv[1]); P, C, K = (json.loads((d/n).read_text()) for n in ("pool.json", "commitment.json", "reveal/key.json")); claimed = P.pop("pool_root")
assert h(b"accal/pool/2\n" + can(P)) == claimed == C["pool_root"], "pool root"; pool = {}
for e in K["entries"]:
    m = h(b"accal/meta/2\n" + can({"round": P["round"], "salt": e["meta_salt"], "meta": e["meta"]})); assert h("accal/leaf/2\n%s\n%s" % (m, e["content_leaf"])) == e["leaf"], "leaf"; pool[e["leaf"]] = e["meta"]
assert sorted(pool) == P["leaves"] and len(pool) == len(K["entries"]), "pool entries"; events = [json.loads(p.read_text()) for p in sorted((d/"ledger").glob("*.json"))]
number = [e["data"]["random"] for e in events if e["event"] == "RANDOM"]; assert number == [C["random"]], "random number"
got = draw(claimed, number[0], P["table"], pool); assert got == [x["leaf"] for x in C["leaves"]], "the bundle differs from the draw"; print("draw reproduced:", len(got), "of", len(pool), "versions, same items, same order")
