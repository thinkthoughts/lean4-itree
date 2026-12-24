#!/usr/bin/env python3
"""Compare a run's statuses with the sealed evidence. Usage: compare.py bundled|a4 RUN_DIR EVIDENCE_DIR"""
import json, pathlib, sys
m, r, e = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]); L = lambda p: json.loads(p.read_text()); bad = 0
if m == "bundled":
    for s in "LT":
        a, b = L(r/f"{s}.bundled.json"), L(e/f"{s}.bundled.json")
        x, y = ({k: v["status"] for k, v in d["checkers"].items()} for d in (a, b)); print(s, x); bad += x != y or a["export_sha256"] != b["export_sha256"]
else:
    a, b = ({c["id"]: c for c in L(d/"raw.json")} for d in (r, e)); assert set(a) == set(b)
    for i in a:
        x, y = ({k: v["status"] for k, v in d[i]["verdicts"].items()} for d in (a, b)); same = x == y and a[i]["export_sha256"] == b[i]["export_sha256"]
        print(i, "same" if same else (x, y)); bad += not same
    x, y = ({c["id"]: c["result"] for c in L(d/"evaluation.json")["cases"]} for d in (r, e)); print(x); bad += x != y
sys.exit(1 if bad else 0)
