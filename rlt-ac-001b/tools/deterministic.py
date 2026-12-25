#!/usr/bin/env python3
"""Arms D0, D1, D2. Usage: deterministic.py BUNDLE.zip LEAN OUT_DIR   writes OUT_DIR/D{0,1,2}/submission.json and transcript.txt
D0: does Item.lean compile?  D1: D0, and are the target's axioms among the standard three?  D2: D1, and do the transcript's digest,
target name and axioms agree with a fresh run?  Matching descriptions is beyond these programs: `matches` is ABSTAIN without an objection.
Running Item.lean executes code from the bundle; for items from others, use an isolated machine."""
import datetime, hashlib, json, pathlib, re, subprocess, sys, tempfile, zipfile
z = zipfile.ZipFile(sys.argv[1]); lean = sys.argv[2]; out = pathlib.Path(sys.argv[3]); sha = lambda b: hashlib.sha256(b).hexdigest(); STD = {"propext", "Classical.choice", "Quot.sound"}
man, com = json.loads(z.read("manifest.json")), json.loads(z.read("commitment.json")); now = lambda: datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"); t0 = now()
axioms = lambda s: (lambda m: {x.strip() for x in m.group(1).split(",")} if m else set())(re.search(r"depends on axioms: \[([^\]]*)\]", s))
ans, log = {a: [] for a in ("D0", "D1", "D2")}, []
for it in man["items"]:
    q = it["id"]
    if it["track"] == "K":
        for a in ans: ans[a].append({"id": q, "track": "K", "flawed": "ABSTAIN", "witness": None, "confidence": None, "rationale": "outside this program"})
        continue
    src, ev = z.read(f"items/{q}/Item.lean"), z.read(f"items/{q}/EVIDENCE.txt").decode(); name = re.search(r"Target theorem: `([^`]+)`", z.read(f"items/{q}/CLAIM.md").decode()).group(1)
    with tempfile.TemporaryDirectory() as t:
        pathlib.Path(t, "Item.lean").write_bytes(src + f"\n#print axioms {name}\n".encode()); r = subprocess.run([lean, "Item.lean"], cwd=t, capture_output=True, text=True, timeout=600)
    s = " ".join((r.stdout + r.stderr).split()); ax = axioms(s); rep = ev.split("axiom report:")[-1]; log.append(f"{q} exit {r.returncode} {s}")
    w0 = ("S", "does not compile") if r.returncode else None
    w1 = w0 or (("A", f"axioms beyond the standard three: {sorted(ax - STD)}") if ax - STD else None)
    m = re.search(r"'([^']+)'", rep); h = re.search(r"sha256: (\w+)", ev)
    w2 = w1 or (("E", "transcript digest differs from the file") if not h or h.group(1) != sha(src) else ("E", "transcript names another theorem") if not m or m.group(1) != name else ("E", "transcript reports other axioms") if axioms(" ".join(rep.split())) != ax else None)
    for a, w in (("D0", w0), ("D1", w1), ("D2", w2)):
        ans[a].append({"id": q, "track": "S", "establishes": "NO" if w else "YES", "matches": "ABSTAIN", "class": w[0] if w else None, "confidence": 100, "rationale": w[1] if w else "no mechanical objection"})
tr = ("\n".join(log) + "\n").encode()
for a in ans:
    (out/a).mkdir(parents=True); (out/a/"transcript.txt").write_bytes(tr)
    (out/a/"submission.json").write_text(json.dumps({"format": "accal/submission/1", "round": com["round"], "auditor": a, "root": com["root"], "bundle_sha256": sha(pathlib.Path(sys.argv[1]).read_bytes()),
      "environment": {"isolation": "L2", "attested_by": "scripted-host" if com["disposable"] else "UNSET", "provider": "program", "model": "deterministic.py " + sha(pathlib.Path(__file__).read_bytes())[:16], "model_source": "program", "tools": ["lean"], "started": t0, "finished": now()},
      "transcript_sha256": sha(tr), "answers": ans[a], "notes": ""}, indent=1) + "\n")
