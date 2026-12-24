#!/usr/bin/env python3
"""Run every registered checker on one lean4export file and record one status per checker.

  run_checkers.py EXPORT OUT.json --bin TOOLCHAIN_BIN [--sdk-compare] [--timeout S] [--only a,b] [--axioms A,B]

Statuses: PASS (explicit acceptance of the whole export), FAIL (explicit rejection), UNSUPPORTED (declined),
TIMEOUT, ERROR (no usable verdict), BLOCKED (checker absent). An exit status alone is never PASS: the
registered acceptance text must also be present. Raw output is kept verbatim."""
import argparse, hashlib, json, os, pathlib, re, resource, signal, subprocess, tempfile, time

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("export"); ap.add_argument("out"); ap.add_argument("--bin", required=True)
    ap.add_argument("--timeout", type=int, default=900); ap.add_argument("--only"); a = ap.parse_args()
    B = pathlib.Path(a.bin); ex = str(pathlib.Path(a.export).resolve())
    cfg = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
    json.dump({"export_file_path": ex, "unsafe_permit_all_axioms": True, "unpermitted_axiom_hard_error": False,
               "nat_extension": True, "string_extension": True, "num_threads": 1, "stack_size_bytes": 512 << 20,
               "print_success_message": True}, cfg); cfg.close()
    # name: (argv, acceptance text, family, language)
    T = {
     "lean-kernel":   ([B/"leanchecker", "--from-export", ex], r"Lean default kernel accepts", "lean-cpp", "C++ kernel, Lean parser"),
     "lean-kernel-hardened": ([B/"leanchecker-paranoid", "--from-export", ex], r"kernel accepts", "lean-cpp", "same kernel source, hardened allocator"),
     "lean4lean":     ([B/"lean4lean", "--import", ex], r"checked \d+ declarations", "lean4lean", "Lean"),
     "nanoda-bundled":([B/"nanoda_bin", cfg.name], r"Checked \d+ declarations with no typechecker errors", "nanoda", "Rust"),
     "con-leche":     ([B/"con-leche", "--jobs=2", ex], r"con-leche: accepted \d+ declarations", "con-leche", "Lean"),
     "con-ron":       ([B/"con-ron", "--jobs=2", ex], r"con-ron: accepted \d+ declarations", "con-leche", "Rust port of con-leche"),
    }
    doc = {"schema": "rlt-ac-001a/checker-run/1", "export": os.path.basename(ex), "export_sha256": sha(ex),
           "export_bytes": os.path.getsize(ex), "timeout_s": a.timeout, "checkers": {}}
    for n, (argv, ok, fam, lang) in T.items():
        if a.only and n not in a.only.split(","): continue
        r = {"family": fam, "implementation": lang}
        doc["checkers"][n] = r
        if not argv[0].is_file(): r.update(status="BLOCKED", detail="checker absent"); continue
        r["executable_sha256"] = sha(argv[0]); r["argv"] = [argv[0].name] + ["EXPORT" if x == ex else "CONFIG" if x == cfg.name else str(x) for x in argv[1:]]
        t = time.time()
        p = subprocess.Popen([str(x) for x in argv], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True)
        try: out, _ = p.communicate(timeout=a.timeout); to = False
        except subprocess.TimeoutExpired: os.killpg(p.pid, signal.SIGKILL); out, _ = p.communicate(); to = True
        s = out.decode(errors="replace").replace(ex, "EXPORT").replace(cfg.name, "CONFIG")
        r.update(exit=p.returncode, wall_s=round(time.time() - t, 2), output=s if len(s) < 6000 else s[:3000] + "\n[...]\n" + s[-3000:])
        acc = re.search(ok, s) is not None
        if to: st = "TIMEOUT"
        elif p.returncode == 0 and acc: st = "PASS"
        elif p.returncode == 2 and fam == "con-leche": st = "UNSUPPORTED"
        elif p.returncode < 0 or p.returncode in (134, 137, 139) or (fam == "con-leche" and p.returncode == 3): st = "ERROR"
        elif p.returncode != 0: st = "FAIL"
        else: st = "ERROR"
        r["status"] = st
    os.unlink(cfg.name)
    pathlib.Path(a.out).write_text(json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n")
    print(os.path.basename(ex), " ".join(f"{k}={v['status']}" for k, v in doc["checkers"].items()))
if __name__ == "__main__": main()
