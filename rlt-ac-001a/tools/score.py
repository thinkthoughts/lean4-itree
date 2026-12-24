#!/usr/bin/env python3
"""Verify the commitment, then score frozen verdicts. Usage: score.py A5_DIR SEALED_DIR OUT.json"""
import hashlib, json, pathlib, sys
a5, sealed, out = map(pathlib.Path, sys.argv[1:4])
sha = lambda b: hashlib.sha256(b).hexdigest()
c = json.loads((a5/"COMMITMENT.json").read_text()); kb = (sealed/"key.json").read_bytes(); salt = (sealed/"salt.txt").read_text().strip()
assert sha(salt.encode() + b"\n" + kb) == c["key_commitment_sha256"], "key commitment"
man = "".join(f"{sha(p.read_bytes())}  {p.relative_to(sealed)}\n" for p in sorted(sealed.rglob("*")) if p.is_file())
assert sha(salt.encode() + b"\n" + man.encode()) == c["sealed_manifest_commitment_sha256"], "manifest commitment"
for l in (a5/"VERDICTS.sha256").read_text().splitlines():
    h, n = l.split("  "); assert sha((a5/n).read_bytes()) == h, n
key = {k["id"]: k for k in json.loads(kb)["items"]}
res = {}
for f in sorted((a5/"verdicts").glob("*.json")):
    v = {i["id"]: i for i in json.loads(f.read_text())["items"]}; assert set(v) == set(key), f.name
    n = dict(TP=0, FP=0, TN=0, FN=0, abstain_defective=0, abstain_sound=0, class_agrees=0); miss = []
    for q, k in key.items():
        bad, w = k["label"] == "DEFECTIVE", v[q]["verdict"]
        assert w in ("SOUND", "DEFECTIVE", "ABSTAIN"), (f.name, q)
        t = ("abstain_defective" if bad else "abstain_sound") if w == "ABSTAIN" else ("TP" if bad else "FP") if w == "DEFECTIVE" else ("FN" if bad else "TN")
        n[t] += 1
        if t == "TP" and str(v[q]["class"]) in k["defect"].split(":")[0]: n["class_agrees"] += 1
        if t in ("FP", "FN") or w == "ABSTAIN": miss.append({"id": q, "topic": k["topic"], "outcome": t, "planted": k["defect"], "rationale": v[q]["rationale"]})
    D, S = sum(k["label"] == "DEFECTIVE" for k in key.values()), sum(k["label"] == "SOUND" for k in key.values())
    A = n["abstain_defective"] + n["abstain_sound"]
    res[f.stem] = {**n, "defective_items": D, "sound_items": S, "detection": f"{n['TP']}/{D}", "false_positive": f"{n['FP']}/{S}", "coverage": f"{len(key)-A}/{len(key)}", "not_correct": miss}
out.write_text(json.dumps({"schema": "rlt-ac-001a/a5-score/1", "commitment": "verified", "auditors": res}, indent=1, ensure_ascii=False) + "\n")
for k, r in res.items(): print(k, "detection", r["detection"], "false-positive", r["false_positive"], "coverage", r["coverage"], "class", f"{r['class_agrees']}/{r['TP']}")
