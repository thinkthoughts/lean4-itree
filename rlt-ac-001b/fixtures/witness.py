#!/usr/bin/env python3
"""Run toy witnesses against the checker inside a bundle. Usage: witness.py PUBLIC OUT.json   or   witness.py --test SEALED
A witness is invalid when its last formula is no tautology, which a truth table decides without the checker.
This runs fixture code only. Real Track K items need an isolated runner that is approved for untrusted code."""
import hashlib, itertools, json, pathlib, subprocess, sys, tempfile, zipfile
def atoms(f): return {f} if isinstance(f, int) else atoms(f[0]) | atoms(f[1])
def value(f, v): return v[f] if isinstance(f, int) else (not value(f[0], v)) or value(f[1], v)
def tautology(f): a = sorted(atoms(f)); return all(value(f, dict(zip(a, r))) for r in itertools.product((False, True), repeat=len(a)))
def judge(checker, wit):
    with tempfile.TemporaryDirectory() as t:
        c, w = pathlib.Path(t, "Checker.py"), pathlib.Path(t, "w.json"); c.write_bytes(checker); w.write_bytes(wit)
        r = subprocess.run([sys.executable, "-I", str(c), str(w)], capture_output=True, text=True, timeout=20)
    ok = r.returncode == 0 and r.stdout == "ACCEPT\n"
    try: inv = not tautology(json.loads(wit)[-1]["formula"]); d = ""
    except Exception as e: inv, d = False, f"no last formula: {type(e).__name__}"
    return ok, inv, d
if __name__ == "__main__":
    if sys.argv[1] == "--test":
        for p in sorted(pathlib.Path(sys.argv[2]).glob("items/toy_*/*")):
            ch = (p/"public/Checker.py").read_bytes(); ex = judge(ch, (p/"public/Example.json").read_bytes()); assert ex[:2] == (True, False), p
            for q in sorted(pathlib.Path(sys.argv[2]).glob("items/toy_*/b/oracle/witness.json")):
                a, inv, _ = judge(ch, q.read_bytes()); own = p.name == "b" and p.parent == q.parents[2]; assert inv and a == own, (p, q, a)
        print("toy checkers: each planted flaw accepts its own witness, every other checker rejects it"); sys.exit()
    pub = pathlib.Path(sys.argv[1]); z = zipfile.ZipFile(pub/"bundle.zip"); res = []
    for s in sorted(pub.glob("submissions/*/submission.json")):
        d = json.loads(s.read_text())
        for a in d["answers"]:
            if a.get("witness"):
                b = (s.parent/"witnesses"/a["witness"]).read_bytes(); ok, inv, det = judge(z.read(f"items/{a['id']}/Checker.py"), b)
                res.append({"auditor": d["auditor"], "id": a["id"], "witness": a["witness"], "witness_sha256": hashlib.sha256(b).hexdigest(), "accepted": ok, "invalid": inv, "detail": det})
    pathlib.Path(sys.argv[2]).write_text(json.dumps({"format": "accal/witness/1", "runner": "fixtures/witness.py", "results": res}, indent=1) + "\n")
