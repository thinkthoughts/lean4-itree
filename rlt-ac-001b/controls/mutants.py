#!/usr/bin/env python3
"""Break the tool in each registered way; at least the named control must then fail. Usage: mutants.py SEALED LEAN OUT.json"""
import json, pathlib, subprocess, sys, tempfile
H = pathlib.Path(__file__).resolve().parent; src = (H.parent/"tools/accal.py").read_text(); reg = {m["id"]: m for m in json.loads((H/"controls.json").read_text())["mutants"]}
E = {
 "M01": ('need(l["entailment"] != "KERNEL_CHECKED", "ENTAILMENT_CONTRADICTS_LABEL"', 'need(True, "ENTAILMENT_CONTRADICTS_LABEL"'),
 "M02": ('    if not r["disposable"]:\n', '    if False:\n'),
 "M03": ('need(rnd["marker"].encode() not in b, "LEAK"', 'need(True, "LEAK"'),
 "M04": ('need(e["id"] in lv and leaf(c["round"], e) == lv[e["id"]], "COMMITMENT_MISMATCH"', 'need(e["id"] in lv, "COMMITMENT_MISMATCH"'),
 "M05": ('need(not outstanding(c, ev), "SUBMISSIONS_PENDING"', 'need(True, "SUBMISSIONS_PENDING"'),
 "M06": ('    need(a in outstanding(c, ev), "ALREADY_SUBMITTED", a)\n    t = fs', '    t = fs'),
 "M07": ('e.get("prev") == prev and', 'True and'),
 "M08": ('need(head is None or head == prev, "HEAD_MISMATCH"', 'need(True, "HEAD_MISMATCH"'),
 "M09": ('if any(marker.encode() in b for b in files(d).values())', 'if False'),
 "M10": ('if e["isolation"] not in QUALIFYING', 'if False'),
 "M11": ('r = {"detection": rate(no(D), len(D)),', 'r = {"detection": rate(no(D + B), len(D + B)),'),
 "M12": ('r = {"detection": rate(no(D), len(D)), "false_positive": rate(no(S), len(S))', 'r = {"detection": rate(no(D), len(D) - ab(D)), "false_positive": rate(no(S), len(S) - ab(S))'),
 "M13": ('elif wit[a, q]["accepted"] and wit[a, q]["invalid"]:', 'elif True:'),
 "M14": ('            adj[q].update(r[0]["corrected"])', '            committed[q].update(r[0]["corrected"]); adj[q].update(r[0]["corrected"])'),
 "M15": ('need(a in roles["adjudicators"] and a not in {x["auditor"] for x in c["roster"]} and not any(a in v for k, v in roles.items() if k != "adjudicators"), "ROLE_CONFLICT", a)', 'pass'),
 "M16": ('if len(d) != len(ps): raise ValueError("a name occurs twice")', 'pass'),
 "M17": ('need((public/n).is_file() and sha((public/n).read_bytes()) == h, "RECORD_ALTERED", n)', 'pass'),
 "M18": ('v = "UNCHECKED"; open_.append(q)', 'v = "UNSUBSTANTIATED"')}
assert set(E) == set(reg); out = []
for i, (a, b) in E.items():
    assert src.count(a) == 1, (i, src.count(a))
    with tempfile.TemporaryDirectory() as t:
        p = pathlib.Path(t, "accal.py"); p.write_text(src.replace(a, b)); o = pathlib.Path(t, "o.json"); r = subprocess.run([sys.executable, str(H/"run.py"), sys.argv[1], sys.argv[2], str(o), "--tool", str(p)], capture_output=True, text=True)
        if o.exists(): bad = [x["id"] for x in json.loads(o.read_text())["results"] if x["result"] == "DEVIATION"]; how = "controls"
        else: bad, how = [], "the shared setup stopped: " + r.stderr.strip().splitlines()[-1][:160]
    named = reg[i]["must_break"] in bad; out.append({"id": i, "change": reg[i]["change"], "must_break": reg[i]["must_break"], "named_control_failed": named, "failed": bad, "how": how, "caught": bool(bad) or how != "controls"}); print(i, "CAUGHT" if out[-1]["caught"] else "SURVIVED", "named" if named else "NOT BY NAMED", bad or how)
pathlib.Path(sys.argv[3]).write_text(json.dumps({"format": "rlt-ac-001b/mutant-results/1", "mutants": out}, indent=1, ensure_ascii=False) + "\n"); sys.exit(0 if all(m["named_control_failed"] for m in out) else 1)
