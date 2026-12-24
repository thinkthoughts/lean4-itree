#!/usr/bin/env python3
"""Apply the registered A4 rules literally. Usage: evaluate.py RAW.json SDK_DIR OUT.json"""
import json, pathlib, re, sys
H = pathlib.Path(__file__).resolve().parent; R = json.load(open(sys.argv[1])); S = pathlib.Path(sys.argv[2])
rs = json.loads((H/"reasons.json").read_text()); miss = re.compile(rs["missing_dependency"]); out = []
for r in R:
    V, dev = r["verdicts"], []; e = r["expected"]
    want = {"ACCEPT": "PASS", "REJECT": "FAIL", "UNINTENDED": "FAIL"}.get(e, "PASS")
    for k, v in V.items():
        if v["status"] != want: dev.append(f"{k}: {v['status']} where {want} was expected")
    row = {"id": r["id"], "expected": e, "counts": {}, "no_verdict_or_other": dev}
    for v in V.values(): row["counts"][v["status"]] = row["counts"].get(v["status"], 0) + 1
    contradiction = any(v["status"] == ("FAIL" if want == "PASS" else "PASS") for v in V.values())
    if e == "REJECT":
        row["lean_reason_as_registered"] = bool(re.search(rs["lean_kernel"][r["id"]], V["lean-kernel"]["message"]))
        row["matches_missing_dependency_pattern"] = [k for k, v in V.items() if v["status"] == "FAIL" and miss.search(v["message"])]
        ok = not contradiction and row["lean_reason_as_registered"]
        row["result"] = "PASS" if ok and not dev and not row["matches_missing_dependency_pattern"] else "PASS_WITH_DEVIATION" if ok else "FAIL"
    elif e == "UNINTENDED":
        row["classified_unintended"] = [k for k, v in V.items() if miss.search(v["message"])]
        row["result"] = "PASS" if len(row["classified_unintended"]) == len(V) else "PASS_WITH_DEVIATION" if row["classified_unintended"] else "FAIL"
    elif e == "ACCEPT": row["result"] = "PASS" if not dev else "FAIL"
    else:
        a = json.loads((S/f"{r['id']}.json").read_text()); row["sdk_assessment"] = a["assessment"]
        q = "axiom_policy" if e.endswith("POLICY_REFUSE") else "statement_correspondence"
        rq = {x.get("id", x.get("requirement")): x.get("status") for x in a["requirements"]} if isinstance(a["requirements"], list) else {k: (v.get("status") if isinstance(v, dict) else v) for k, v in a["requirements"].items()}
        row["sdk_requirements"] = rq; row["sdk_refuses_for_registered_reason"] = a["assessment"] == "NOT_ESTABLISHED" and str(rq.get(q)).upper() not in ("SATISFIED", "PASS")
        row["result"] = "FAIL" if contradiction or not row["sdk_refuses_for_registered_reason"] else "PASS" if not dev else "PASS_WITH_DEVIATION"
    out.append(row)
json.dump({"schema": "rlt-ac-001a/a4-evaluation/1", "cases": out}, open(sys.argv[3], "w"), indent=1, ensure_ascii=False)
for r in out: print(r["id"], r["result"], r["counts"], r["no_verdict_or_other"][:2] or "", r.get("matches_missing_dependency_pattern") or "", r.get("sdk_assessment", ""), r.get("classified_unintended") and len(r["classified_unintended"]) or "")
