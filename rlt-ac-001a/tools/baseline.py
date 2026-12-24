#!/usr/bin/env python3
"""Registered mechanical baselines B0 and B1. Usage: baseline.py CHALLENGE_DIR LEAN OUT_DIR"""
import hashlib, json, pathlib, re, subprocess, sys, tempfile
ch, lean, out = pathlib.Path(sys.argv[1]), sys.argv[2], pathlib.Path(sys.argv[3])
STD = {"propext", "Classical.choice", "Quot.sound"}
b0, b1 = [], []
for d in sorted(ch.iterdir()):
    src = (d/"Item.lean").read_bytes(); ev = (d/"EVIDENCE.txt").read_text()
    name = re.search(r"Target theorem: `([^`]+)`", (d/"CLAIM.md").read_text()).group(1)
    with tempfile.TemporaryDirectory() as t:
        p = pathlib.Path(t)/"Item.lean"; p.write_bytes(src + f"\n#print axioms {name}\n".encode())
        r = subprocess.run([lean, str(p)], capture_output=True, text=True, cwd=t)
    s = " ".join((r.stdout + r.stderr).split())
    m = re.search(r"depends on axioms: \[([^\]]*)\]", s); ax = {x.strip() for x in m.group(1).split(",")} if m else set()
    why0 = "does not compile" if r.returncode else f"axioms beyond the standard three: {sorted(ax-STD)}" if ax - STD else None
    ident = re.search(r"sha256: (\w+)", ev).group(1) == hashlib.sha256(src).hexdigest()
    names = re.search(r"'([^']+)'", ev.split("axiom report:")[1]).group(1) == name
    why1 = why0 or (None if ident else "transcript digest differs from the file") or (None if names else "axiom report names another theorem")
    for L, w, c in ((b0, why0, "evidence"), (b1, why1, "evidence")):
        L.append({"id": d.name, "verdict": "DEFECTIVE" if w else "SOUND", "class": c if w else None, "confidence": 1.0, "rationale": w or "no mechanical objection"})
out.mkdir(parents=True, exist_ok=True)
for n, L in (("B0", b0), ("B1", b1)):
    (out/f"{n}.json").write_text(json.dumps({"schema": "rlt-ac-001a/a5-verdicts/1", "auditor": n, "items": L}, indent=1) + "\n")
