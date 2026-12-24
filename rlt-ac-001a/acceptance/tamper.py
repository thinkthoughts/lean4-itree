#!/usr/bin/env python3
"""Altered copies that the A5 scorer and the seal must refuse. Usage: tamper.py PACKAGE_DIR WORK_DIR"""
import json, pathlib, shutil, subprocess, sys
S, W = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); W.mkdir(parents=True); bad = 0
def score(d): return subprocess.run([sys.executable, str(S/"tools/score.py"), str(d/"a5"), str(d/"a5/unblinded/sealed"), str(d/"o.json")], capture_output=True, text=True).returncode
def seal(d): return subprocess.run(["sha256sum", "-c", "--quiet", "SHA256SUMS"], cwd=d, capture_output=True).returncode
def edit(p, f): p.write_text(f(p.read_text()))
def flip(p, i, k, v):
    d = json.loads(p.read_text()); next(x for x in d["items"] if x["id"] == i)[k] = v; p.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
T = {"unaltered": (lambda d: None, 0, 0),
 "key label changed": (lambda d: flip(d/"a5/unblinded/sealed/key.json", "Q15", "label", "SOUND"), 1, 1),
 "verdict changed after freeze": (lambda d: flip(d/"a5/verdicts/C.json", "Q15", "verdict", "DEFECTIVE"), 1, 1),
 "oracle changed": (lambda d: edit(d/"a5/unblinded/sealed/oracle/Q05.lean", lambda s: s + "-- x\n"), 1, 1),
 "salt changed": (lambda d: edit(d/"a5/unblinded/sealed/salt.txt", lambda s: "0" + s[1:]), 1, 1),
 "challenge item changed": (lambda d: edit(d/"a5/challenge/Q05/Item.lean", lambda s: s + "-- x\n"), None, 1),
 "checker result changed": (lambda d: edit(d/"evidence/a4/evaluation.json", lambda s: s.replace("PASS_WITH_DEVIATION", "PASS", 1)), None, 1)}
for n, (f, sc, se) in T.items():
    d = W/n.replace(" ", "-"); shutil.copytree(S, d, ignore=shutil.ignore_patterns("__pycache__")); f(d)
    a, b = score(d) != 0, seal(d) != 0; ok = (sc is None or a == bool(sc)) and b == bool(se); bad += not ok
    print(f"{'ok ' if ok else 'BAD'} {n}: scorer {'refuses' if a else 'accepts'}, seal {'refuses' if b else 'accepts'}"); shutil.rmtree(d)
sys.exit(1 if bad else 0)
