#!/usr/bin/env python3
"""Join SDK comparison results to the project-owned constants. Usage: project_matrix.py ENV.jsonl L.json T.json OUT.json"""
import collections, json, sys
from rlt_rv.backends import lean_export
env, out = [json.loads(l) for l in open(sys.argv[1])], sys.argv[-1]
res = {"schema": "rlt-ac-001a/project-matrix/1", "scopes": {}}
for s, f, exp_path in (("L", sys.argv[2], sys.argv[4]), ("T", sys.argv[3], sys.argv[5])):
    exp = lean_export.read(exp_path); m = json.load(open(f)); rows = {r["record"]: r for r in m["rows"]}
    eng = [e["engine"] for e in m["engines"] if e["status"] != "not_run"]
    names = {k.replace("«", "").replace("»", ""): k for k in exp.declarations}
    tab, missing, bad = {e: collections.Counter() for e in eng}, [], []
    for r in env:
        if r["metaprogram"] != (s == "T"): continue
        n = r["name"].replace("«", "").replace("»", "")
        if n not in names: missing.append({"name": r["name"], "unsafe": r["unsafe"], "partial": r["partial"]}); continue
        row = rows[exp.record_of(names[n])]
        for e in eng:
            c = row["closure"][e]; tab[e][c["outcome"]] += 1
            if c["outcome"] != "PASS": bad.append({"name": r["name"], "module": r["module"], "kind": r["kind"], "engine": e, "local": row["cells"][e]["outcome"], "closure": c, "diagnostic": row["cells"][e]["diagnostic"]})
    loc = collections.Counter((e, r["cells"][e]["outcome"], r["cells"][e].get("subkind"), (r["cells"][e]["diagnostic"] or "")[:90] if r["cells"][e]["outcome"] != "PASS" else "") for r in m["rows"] for e in eng)
    res["scopes"][s] = {"export_sha256": m["export"]["sha256"], "records": len(m["rows"]), "row_classes": m["classes"],
        "project_constants": sum(r["metaprogram"] == (s == "T") for r in env), "project_closure_outcomes": {e: dict(c) for e, c in tab.items()},
        "project_constants_outside_export": missing, "project_not_pass": bad, "record_outcomes": [[*k, v] for k, v in sorted(loc.items(), key=str)]}
json.dump(res, open(out, "w"), indent=1, ensure_ascii=False)
for s, d in res["scopes"].items():
    print(s, d["project_constants"], d["project_closure_outcomes"], "outside", len(d["project_constants_outside_export"]), [x["name"] for x in d["project_constants_outside_export"]])
    for x in d["record_outcomes"]: print("   ", x)
    print("   theorems not PASS:", [(b["name"], b["local"], b["closure"]) for b in d["project_not_pass"] if b["kind"] == "theorem"][:60])
