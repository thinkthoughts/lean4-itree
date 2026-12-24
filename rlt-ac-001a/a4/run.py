#!/usr/bin/env python3
"""A4: export every registered case, run every checker, attribute reasons, compare with registered.json.
Usage: run.py WORK_DIR --bin TOOLCHAIN_BIN --oxilean EXE --nanoda-pinned EXE --nanoda-patched EXE"""
import argparse, json, os, pathlib, re, shutil, subprocess, sys
H = pathlib.Path(__file__).resolve().parent
ap = argparse.ArgumentParser(); ap.add_argument("work", type=pathlib.Path); ap.add_argument("--bin", required=True)
for x in ("oxilean", "nanoda-pinned", "nanoda-patched"): ap.add_argument("--" + x, required=True)
a = ap.parse_args(); W = a.work.resolve(); W.mkdir(parents=True, exist_ok=True)
env = {**os.environ, "PATH": a.bin + ":" + os.environ["PATH"]}
prj = W/"project"
if not prj.exists(): shutil.copytree(H, prj, ignore=shutil.ignore_patterns(".lake"))
b = subprocess.run(["lake", "build", "Ctl"], cwd=prj, env=env, capture_output=True, text=True); (W/"build.log").write_text(b.stdout + b.stderr)
if b.returncode: sys.exit("corpus build failed")
from rlt_rv.backends import engines, lean_export
reg = json.loads((H/"registered.json").read_text())["items"]; rs = json.loads((H/"reasons.json").read_text()); miss = re.compile(rs["missing_dependency"])
X = W/"exports"; X.mkdir(exist_ok=True)
def export(mod, consts, name):
    r = subprocess.run(["lake", "env", "leanexport", mod, "--", *consts], cwd=prj, env=env, capture_output=True, text=True); assert r.returncode == 0, r.stderr
    p = X/f"{name}.ndjson"; p.write_text(r.stdout); return p
def mutate_rec(src, dst):
    out, n = [], 0
    for l in src.read_text().splitlines():
        d = json.loads(l)
        if "inductive" in d and len(d["inductive"]["ctors"]) == 3 and len(d["inductive"]["recs"]) == 1 and len(d["inductive"]["recs"][0]["rules"]) == 3:
            r = d["inductive"]["recs"][0]["rules"]; r[1]["rhs"] = r[0]["rhs"]; n += 1; l = json.dumps(d, separators=(",", ":"), ensure_ascii=False)
        out.append(l)
    assert n == 1, n; dst.write_text("\n".join(out) + "\n")
def drop_mini(src, dst):
    keep, n = [], 0
    for l in src.read_text().splitlines():
        d = json.loads(l)
        if "inductive" in d and len(d["inductive"]["ctors"]) == 3 and len(d["inductive"]["recs"][0]["rules"]) == 3: n += 1; continue
        keep.append(l)
    assert n == 1, n; dst.write_text("\n".join(keep) + "\n")
rows = []
for it in reg:
    i = it["id"]
    if i == "N10V": p = export("Ctl.Mini", ["Mini.bind", "Mini.map", "Mini.bind_tau"], i)
    elif i == "N10X": p = X/"N10X.ndjson"; mutate_rec(export("Ctl.Mini", ["Mini.bind", "Mini.map", "Mini.bind_tau"], "N10V"), p)
    elif i == "D01": p = X/"D01.ndjson"; drop_mini(export("Ctl.N01V", ["N01V.target"], "N01V"), p)
    else: p = export(f"Ctl.{i}", [it["target"]], i)
    j = W/f"{i}.json"; subprocess.run([sys.executable, str(H.parent/"tools"/"run_checkers.py"), str(p), str(j), "--bin", a.bin, "--timeout", "120"], check=True, capture_output=True)
    V = {k: {"status": v["status"], "message": v["output"].strip()[-600:]} for k, v in json.loads(j.read_text())["checkers"].items()}
    try: exp = lean_export.read(p)
    except Exception as e: exp = None; rd = f"{type(e).__name__}: {e}"
    for name, f in (("oxilean", lambda: engines.run_oxilean(a.oxilean, str(p), exp, timeout_s=120)),
                    ("nanoda-pinned", lambda: engines.run_nanoda(a.nanoda_pinned, str(p), exp, timeout_s=120)),
                    ("nanoda-patched-candidate", lambda: engines.run_nanoda(a.nanoda_patched, str(p), exp, timeout_s=120, name="nanoda-patched-candidate"))):
        if exp is None: V[name] = {"status": "ERROR", "message": "RLT export reader refused the file: " + rd}; continue
        r = f(); o = {}
        for rec, c in r.records.items(): o.setdefault(c["outcome"], []).append((rec, c["diagnostic"]))
        st = "FAIL" if "FAIL" in o else "PASS" if set(o) == {"PASS"} else next(k for k in ("TIMEOUT", "ERROR", "UNSUPPORTED", "NOT_RUN") if k in o)
        V[name] = {"status": st, "message": "; ".join(f"{n}: {d}" for n, d in o.get(st, []) if st != "PASS")[:600]}
    # Lean's own reason at declaration time, for the twins built with the kernel check on
    src = prj/"attrib"/f"{i}.lean"; attrib = None
    if src.exists():
        r = subprocess.run(["lake", "env", "lean", str(src)], cwd=prj, env=env, capture_output=True, text=True)
        attrib = {"exit": r.returncode, "message": "\n".join(l for l in (r.stdout + r.stderr).splitlines() if "warning" not in l)[:700] if r.returncode else ""}
    rows.append({**it, "export_sha256": __import__("hashlib").sha256(p.read_bytes()).hexdigest(), "verdicts": V, "declaration_time": attrib}); print(i, {k: v["status"] for k, v in V.items()}, flush=True)
(W/"raw.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n")
