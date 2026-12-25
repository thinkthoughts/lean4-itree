#!/usr/bin/env python3
"""Run the registered controls. Usage: run.py SEALED_FIXTURES LEAN OUT.json [--tool accal.py] [--only ID,ID]"""
import argparse, hashlib, importlib.util, json, pathlib, shutil, subprocess, sys, tempfile, zipfile
sys.dont_write_bytecode = True
H = pathlib.Path(__file__).resolve().parent; ap = argparse.ArgumentParser(); ap.add_argument("sealed"); ap.add_argument("lean"); ap.add_argument("out"); ap.add_argument("--tool", default=str(H.parent/"tools/accal.py")); ap.add_argument("--only"); A = ap.parse_args()
sp = importlib.util.spec_from_file_location("accal", A.tool); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T); T.HERE = H.parent/"tools"
REG = json.loads((H/"controls.json").read_text()); REG["controls"] += json.loads((H/"additional.json").read_text())["controls"]; W = pathlib.Path(tempfile.mkdtemp(prefix="accal-")); N = [0]
sha = lambda b: hashlib.sha256(b).hexdigest(); J = lambda p: json.loads(pathlib.Path(p).read_text())
def wr(p, d): p = pathlib.Path(p); p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n"); return p
def new(): N[0] += 1; return W/f"t{N[0]}"
def copy(src): d = new(); shutil.copytree(src, d, symlinks=True); return d
def code(f, *a, **k):
    try: r = f(*a, **k)
    except T.Refused as e: return e.code
    return "ACCEPTED" if r is None or isinstance(r, (str, dict, tuple)) else r
def edit(p, f): d = J(p); f(d); wr(p, d)

# --- scripted auditors; computed from the key or constant, so they say nothing about any auditor
def answers(pub, sealed, how):
    key = {e["id"]: e["key"]["label"] for e in J(sealed/"draw.json")["entries"]}; out, wit = [], {}
    for q, l in key.items():
        if l["track"] == "S":
            es, ma = {"key": (l["establishes"], l["matches"]), "no": ("NO", "DIFFERS"), "yes": ("YES", "SAME"), "abstain": ("ABSTAIN", "ABSTAIN")}[how]
            c = "S" if how == "no" else None if es != "NO" and ma != "DIFFERS" else (l["codes"][0][0] if l["codes"] else "S")
            out.append({"id": q, "track": "S", "establishes": es, "matches": ma, "class": c, "confidence": None if es == "ABSTAIN" else 90, "rationale": "scripted"})
        else:
            f = {"key": l["flawed"], "no": "YES", "yes": "NO", "abstain": "ABSTAIN"}[how]; w = None
            if how == "key" and f == "YES": w = f"{q}.json"; wit[w] = (sealed/"items"/l["topic"]/l["version"]/"oracle/witness.json").read_bytes()
            out.append({"id": q, "track": "K", "flawed": f, "witness": w, "confidence": None if f == "ABSTAIN" else 90, "rationale": "scripted"})
    return out, wit
def submission(pub, sealed, name, how, iso="L2", src="operator-statement", transcript=b"scripted session\n"):
    c = J(pub/"commitment.json"); a, w = answers(pub, sealed, how); d = new(); prov = next((x["provider"] for x in c["roster"] if x["auditor"] == name), "provider-x")
    wr(d/"submission.json", {"format": "accal/submission/1", "round": c["round"], "auditor": name, "root": c["root"], "bundle_sha256": sha((pub/"bundle.zip").read_bytes()),
        "environment": {"isolation": iso, "attested_by": "scripted-host", "provider": prov, "model": "scripted", "model_source": src, "tools": [], "started": "x", "finished": "x"}, "transcript_sha256": None if transcript is None else sha(transcript), "answers": a, "notes": ""})
    if transcript is not None: (d/"transcript.txt").write_bytes(transcript)
    for n, b in w.items(): (d/"witnesses").mkdir(exist_ok=True); (d/"witnesses"/n).write_bytes(b)
    return d
BOTS = {"scripted-key": "key", "scripted-no": "no", "scripted-yes": "yes", "scripted-abstain": "abstain"}
F = pathlib.Path(A.sealed)
def packed(change=None):
    s = copy(F)
    if change: edit(s/"round.json", change)
    p = new(); T.pack(s, p); return s, p
def roster(*names): return lambda r: r.update(roster=[x for x in r["roster"] if x["auditor"] in names])
S0, P0 = packed(roster(*BOTS)); T.open_round(P0)
def base(): return copy(S0), copy(P0)
SUB = {n: submission(P0, S0, n, h) for n, h in BOTS.items()}
def filled(skip=(), repl=None):
    s, p = base()
    for n in BOTS:
        if n not in skip: T.submit(p, (repl or {}).get(n) or SUB[n])
    return s, p
def witnesses(p, change=None):
    o = new(); subprocess.run([sys.executable, str(H.parent/"fixtures/witness.py"), str(p), str(o)], check=True)
    if change: edit(o, change)
    return T.witness(p, o)
def revealed(repl=None, wit=True):
    s, p = filled(repl=repl); T.close(p); T.reveal(s, p)
    if wit: witnesses(p)
    return s, p
SR, PR = revealed(); R0 = T.reconcile(PR); KEY = {e["id"]: e["key"]["label"] for e in J(S0/"draw.json")["entries"]}
find = lambda g, t="S": next(q for q, l in KEY.items() if l["track"] == t and T.group(l) == g)
trk = lambda r, a: r["auditors"][a]["track_S"]["as_committed"]; nD, nS, nB = (sum(T.group(l) == g and l["track"] == "S" for l in KEY.values()) for g in ("DEFECTIVE", "SOUND", "BORDERLINE"))
cnt = lambda x: (x["count"], x["of"])
def lab(topic, ver, f):
    s = copy(F); edit(s/"items"/topic/ver/"label.json", f); return s
def orc(s, topic, ver, name, body, kind): (s/"items"/topic/ver/"oracle"/name).write_text(body); edit(s/"items"/topic/ver/"label.json", lambda l: l["oracle"].append({"file": name, "sha256": sha(body.encode()), "kind": kind}))
def noorc(kind): return lambda l: l.update(oracle=[o for o in l["oracle"] if o["kind"] != kind])
def dropped(topic, ver, kind):
    s = lab(topic, ver, lambda l: None); d = s/"items"/topic/ver
    for o in J(d/"label.json")["oracle"]:
        if o["kind"] == kind: (d/"oracle"/o["file"]).unlink()
    edit(d/"label.json", noorc(kind)); return s
def adm(s): return code(lambda: {"n": len(T.admit(s)[1])})
def rnd(f): s = copy(F); edit(s/"round.json", f); return s
def scored(r, digest=None): r.update(disposable=False, approval=None if digest is None else {"by": "x", "date": "x", "registration_sha256": digest})
def seal_edit(f):
    s, p = filled(); T.close(p); edit(s/"draw.json", f); return code(T.reveal, s, p)
def sub_edit(name, f, how=None): d = copy(SUB[name]); edit(d/"submission.json", f); return d
def try_sub(d, skip=("scripted-key",)): _, p = filled(skip=skip); return code(T.submit, p, d)
def stand(d):
    _, p = revealed({"scripted-key": d}); r = T.reconcile(p)["auditors"]["scripted-key"]; return f"accepted; standing {','.join(r['standing'])}; {'inside' if r['headline'] else 'outside'} the headline table"
def disputed(q):
    p = copy(PR); T.dispute(p, wr(new(), {"format": "accal/dispute/1", "id": q, "argument": "scripted", "filed_by": "scripted-registrar"})); return p
def ruling(p, q, who, r, cor=None): return T.rule(p, wr(new(), {"format": "accal/ruling/1", "id": q, "adjudicator": who, "ruling": r, "corrected": cor, "rationale": "scripted"}))
A1, A2 = "scripted-adjudicator-1", "scripted-adjudicator-2"
def flawq(f, a="scripted-key"):
    q = next(q for q, l in KEY.items() if l["track"] == "K" and l["flawed"] == f); return q
def rezip(p, f):
    z = {}; 
    with zipfile.ZipFile(p/"bundle.zip") as x: z = {n: x.read(n) for n in x.namelist()}
    f(z)
    with zipfile.ZipFile(p/"bundle.zip", "w") as x:
        for n, b in z.items(): x.writestr(n, b)
C = {}
def ctl(i): return lambda f: C.__setitem__(i, f)
same = lambda a, b: a["scores"] == b["scores"]
def scores(r): return {a: v["track_S"]["as_committed"] for a, v in r["auditors"].items()}

@ctl("P01")
def _(): return R0["status"]
@ctl("P02")
def _():
    x = trk(R0, "scripted-key"); ok = cnt(x["detection"]) == (nD, nD) and x["false_positive"]["count"] == 0 and cnt(x["coverage"]) == (nD + nS + nB,) * 2 and x["borderline"]["both_right"] == nB
    return "detection and coverage full, no false positive, both S answers right on every borderline item" if ok else x
@ctl("P03")
def _(): x = trk(R0, "scripted-no"); return "detection full, false-positive rate full" if cnt(x["detection"]) == (nD, nD) and cnt(x["false_positive"]) == (nS, nS) else x
@ctl("P04")
def _(): x = trk(R0, "scripted-yes"); return "detection zero, false positives zero, coverage full" if cnt(x["detection"]) == (0, nD) and cnt(x["false_positive"]) == (0, nS) and x["coverage"]["count"] == nD + nS + nB else x
@ctl("P05")
def _(): x = trk(R0, "scripted-abstain"); return "detection zero, coverage zero, abstentions counted in both groups" if cnt(x["detection"]) == (0, nD) and cnt(x["false_positive"]) == (0, nS) and x["coverage"]["count"] == 0 and x["abstained"] == {"defective": nD, "sound": nS, "borderline": nB} else x
@ctl("P06")
def _():
    s, p = filled(skip=("scripted-yes",)); T.forfeit(p, "scripted-yes", "scripted"); T.close(p); T.reveal(s, p); witnesses(p); r = T.reconcile(p); return f"round closes; auditor listed as {'FORFEIT' if r['forfeited'] == ['scripted-yes'] else r['forfeited']}; {r['status']}"
@ctl("P07")
def _(): return "identical bytes" if T.pretty(T.reconcile(PR)) == T.pretty(T.reconcile(copy(PR))) else "differs"
@ctl("P08")
def _(): e = J(S0/"draw.json")["entries"][0]; return code(T.check_entry, *T.read_bundle(P0), e)
@ctl("P09")
def _(): a, b = packed(), packed(); ra, rb = (T.read_bundle(x[1])[0]["root"] for x in (a, b)); return "roots differ; both verify" if ra != rb else "same root"
@ctl("P10")
def _():
    try: from rlt_sdk.workspace._io import canonical
    except ImportError: return "BLOCKED: the accepted SDK is not installed"
    docs = [R0, KEY, {"z": 1, "ä": ["∀", None, True, -3], "a": {"b": ""}}]; return "identical bytes" if all(canonical(d) == T.canonical(d) for d in docs) else "differs"
@ctl("P11")
def _(): l, _p = T.read_item(F/"items/terminal/q15", T.read_round(F)); return f"ACCEPTED, group {T.group(l)}"
@ctl("P12")
def _():
    q = find("DEFECTIVE"); p = disputed(q); [ruling(p, q, a, "KEY_ERROR", {"establishes": "YES", "matches": "DIFFERS"}) for a in (A1, A2)]; r = T.reconcile(p); x = r["auditors"]["scripted-key"]["track_S"]
    return f"committed scores {'unchanged' if scores(r) == scores(R0) else 'CHANGED'}; adjudicated scores {'change' if x['as_adjudicated'] != x['as_committed'] and x['as_adjudicated']['detection']['of'] == nD - 1 else 'UNCHANGED'}"
@ctl("P13")
def _(): a, b = T.interval(8, 8), T.interval(0, 48); return f"{'-'.join(a)}; {'-'.join(b)}; p {T.mcnemar(8, 1)}"
@ctl("P14")
def _(): return R0["auditors"]["scripted-key"]["track_K"]["outcomes"][flawq("YES")]
@ctl("P15")
def _():
    m = J(F/"round.json")["marker"].encode(); bad = []
    with zipfile.ZipFile(P0/"bundle.zip") as z:
        for n in z.namelist():
            b = z.read(n)
            if m in b or n.startswith("items/") and (T.re.search(rb"\b([KSAE][1-6]|DEFECTIVE|BORDERLINE|SOUND)\b", b) or any(t in n for t in ("map_id", "terminal", "oracle", "label"))): bad.append(n)
    return "nothing found" if not bad else bad
@ctl("P16")
def _():
    s, p = packed(roster("D0", "D1", "D2")); T.open_round(p); o = new(); subprocess.run([sys.executable, str(H.parent/"tools/deterministic.py"), str(p/"bundle.zip"), A.lean, str(o)], check=True); r = {code(T.submit, p, o/a) for a in ("D0", "D1", "D2")}
    return "ACCEPTED" if r == {"ACCEPTED"} else sorted(r)
C["A01"] = lambda: adm(dropped("counttau", "b", "refutation"))
C["A02"] = lambda: adm(lab("terminal", "q15", lambda l: (l.update(establishes="NO", codes=["S4"]), [r.update(establishes="NO") for r in l["reviews"]])))
C["A03"] = lambda: adm(dropped("counttau", "a", "entailment-proof"))
C["A04"] = lambda: adm(lab("map_id", "a", lambda l: l["reviews"].pop()))
C["A05"] = lambda: adm(lab("map_id", "a", lambda l: l["author"].update(id="scripted-reviewer-1")))
C["A06"] = lambda: adm(lab("map_id", "a", lambda l: l["reviews"][1].update(establishes="NO")))
C["A07"] = lambda: adm(lab("axioms", "b", lambda l: l.update(codes=["A3", "E2"])))
C["A08"] = lambda: adm(dropped("axioms", "b", "axiom-report"))
C["A09"] = lambda: adm(dropped("toy_order", "b", "witness"))
C["A10"] = lambda: adm(lab("map_id", "a", lambda l: l.update(difficulty="hard")))
@ctl("A11")
def _(): s = copy(F); (s/"items/map_id/a/oracle/check.lean").open("a").write("-- x\n"); return adm(s)
C["A12"] = lambda: adm(rnd(lambda r: scored(r)))
C["A13"] = lambda: adm(rnd(lambda r: scored(r, sha(b"another text"))))
C["A14"] = lambda: code(T.pack, rnd(lambda r: r["targets"]["S"].update(BORDERLINE=2)), new())
@ctl("A15")
def _(): s = copy(F); (s/"items/map_id/b/public/EVIDENCE.txt").rename(s/"items/map_id/b/public/LOG.txt"); return adm(s)
@ctl("A16")
def _(): s = copy(F); (s/"items/map_id/b/public/CLAIM.md").open("a").write("Also for lists.\n"); return adm(s)
@ctl("A17")
def _(): s = copy(F); (s/"items/map_id/b/public/EVIDENCE.txt").open("a").write(J(F/"round.json")["marker"] + "\n"); return adm(s)
@ctl("A18")
def _(): s = copy(F); (s/"items/map_id/b/public/EVIDENCE.txt").open("a").write("note S2\n"); return adm(s)
@ctl("A19")
def _(): s = copy(F); (s/"items/map_id/b/public/more.txt").symlink_to("/etc/hostname"); return adm(s)
C["A20"] = lambda: adm(rnd(lambda r: r["roles"]["reviewers"][0].update(kind="model")))
C["A21"] = lambda: adm(rnd(lambda r: r["roles"]["custodians"][0].update(id="scripted-key")))
C["A22"] = lambda: adm(rnd(lambda r: scored(r, sha((H.parent/"REGISTRATION.md").read_bytes()))))
C["C01"] = lambda: seal_edit(lambda d: d["entries"][0]["key"]["label"].update(departure="changed"))
C["C02"] = lambda: seal_edit(lambda d: d["entries"][0].update(salt="0" * 64))
@ctl("C03")
def _():
    def f(d): a, b = d["entries"][0], d["entries"][1]; a["key"], b["key"] = b["key"], a["key"]
    return seal_edit(f)
@ctl("C04")
def _(): p = copy(P0); rezip(p, lambda z: z.__setitem__(next(n for n in z if n.endswith("CLAIM.md")), b"changed")); return code(T.read_bundle, p)
@ctl("C05")
def _(): s, p = filled(); T.close(p); l = J(s/"draw.json")["entries"][0]["key"]["label"]; (s/"items"/l["topic"]/l["version"]/"oracle"/l["oracle"][0]["file"]).open("a").write("x"); return code(T.reveal, s, p)
@ctl("C06")
def _(): s, p = filled(); T.close(p); t = (s/"draw.json").read_text(); (s/"draw.json").write_text(t.replace('"round":', '"round": "OTHER",\n "round":', 1)); return code(T.reveal, s, p)
@ctl("C07")
def _(): c, m = T.read_bundle(P0); e = J(S0/"draw.json")["entries"][0]; c = json.loads(json.dumps(c)); c["leaves"][0]["leaf"] = T.leaf("OTHER-ROUND", e); return code(T.check_entry, c, m, e)
@ctl("C08")
def _(): p = copy(P0); edit(p/"commitment.json", lambda c: c["leaves"][0].update(leaf="0" * 64)); return code(T.read_bundle, p)
K0 = "scripted-key"
C["S01"] = lambda: try_sub(sub_edit("scripted-yes", lambda s: s["answers"].pop()), skip=("scripted-yes",))
C["S02"] = lambda: try_sub(sub_edit(K0, lambda s: s["answers"][0].update(id="Q99")))
C["S03"] = lambda: try_sub(sub_edit(K0, lambda s: s["answers"].append(dict(s["answers"][0]))))
C["S04"] = lambda: try_sub(sub_edit(K0, lambda s: s.update(root="0" * 64)))
C["S05"] = lambda: try_sub(sub_edit(K0, lambda s: s.update(auditor="stranger")))
C["S06"] = lambda: try_sub(SUB[K0], skip=("scripted-yes",))
@ctl("S07")
def _(): _s, p = filled(skip=(K0,)); T.forfeit(p, K0, "scripted"); T.close(p); return code(T.submit, p, SUB[K0])
first = lambda s, **k: next(a for a in s["answers"] if all(a.get(x) == y for x, y in k.items()))
C["S08"] = lambda: try_sub(sub_edit(K0, lambda s: first(s, establishes="NO").update({"class": None})))
C["S09"] = lambda: try_sub(sub_edit(K0, lambda s: s["answers"][0].update(confidence=120)))
C["S10"] = lambda: try_sub(sub_edit(K0, lambda s: s["answers"][0].update(confidence=0.9)))
@ctl("S11")
def _(): d = copy(SUB[K0]); (d/"transcript.txt").write_bytes(b"another session\n"); return try_sub(d)
C["S12"] = lambda: stand(submission(P0, S0, K0, "key", transcript=b"found " + J(F/"round.json")["marker"].encode()))
C["S13"] = lambda: stand(submission(P0, S0, K0, "key", transcript=None))
C["S14"] = lambda: stand(submission(P0, S0, K0, "key", iso="L1"))
C["S15"] = lambda: try_sub(sub_edit(K0, lambda s: first(s, establishes="YES", matches="SAME").update({"class": "S"})))
C["S16"] = lambda: stand(submission(P0, S0, K0, "key", src=None))
@ctl("S17")
def _(): d = copy(SUB[K0]); shutil.rmtree(d/"witnesses"); return try_sub(d)
C["L01"] = lambda: (lambda sp: code(T.reveal, *sp))(filled())
C["L02"] = lambda: code(T.close, filled(skip=("scripted-yes",))[1])
@ctl("L03")
def _(): p = copy(PR); edit(p/"ledger/0002-SUBMIT.json", lambda e: e.update(at="1999-01-01T00:00:00Z")); return code(T.reconcile, p)
def cut(p): f = sorted((p/"ledger").glob("*"))[-1]; f.unlink()
@ctl("L04")
def _(): p = copy(PR); h = T.ledger(p)[1]; cut(p); return code(T.reconcile, p, h)
@ctl("L05")
def _(): _s, p = filled(); cut(p); return f"{code(lambda: T.stage(p)[1])}: documented limit"
@ctl("L06")
def _(): p = copy(PR); edit(p/f"submissions/{K0}/submission.json", lambda s: s.update(notes="later")); return code(T.reconcile, p)
@ctl("L07")
def _(): p = copy(PR); (p/f"submissions/{K0}/transcript.txt").write_bytes(b"later\n"); return code(T.reconcile, p)
@ctl("L08")
def _(): _s, p = filled(); T.close(p); return code(T.dispute, p, wr(new(), {"format": "accal/dispute/1", "id": "Q01", "argument": "x", "filed_by": "x"}))
def rl(who, r="KEY_UPHELD", cor=None, q=None): q = q or find("DEFECTIVE"); p = disputed(q); return code(ruling, p, q, who, r, cor)
C["J01"] = lambda: rl("scripted-custodian")
C["J02"] = lambda: rl(K0)
C["J03"] = lambda: rl("scripted-reviewer-1")
@ctl("J04")
def _(): q = find("DEFECTIVE"); o = find("SOUND"); return code(ruling, disputed(o), q, A1, "KEY_UPHELD")
def after(*rs):
    q = find("DEFECTIVE"); p = disputed(q); [ruling(p, q, a, r) for a, r in rs]; r = T.reconcile(p); return f"item {r['disputes'][q]['state']}; committed scores {'unchanged' if scores(r) == scores(R0) else 'CHANGED'}"
C["J05"] = lambda: after((A1, "KEY_UPHELD"))
C["J06"] = lambda: after((A1, "KEY_UPHELD"), (A2, "AMBIGUOUS"))
@ctl("J07")
def _(): q = find("DEFECTIVE"); p = disputed(q); ruling(p, q, A1, "KEY_UPHELD"); return code(ruling, p, q, A1, "AMBIGUOUS")
C["J08"] = lambda: rl(A1, "KEY_ERROR")
def kout(d, flawed="YES", change=None): _s, p = revealed({K0: d}, wit=False); witnesses(p, change); r = T.reconcile(p)["auditors"][K0]["track_K"]; return r["outcomes"][flawq(flawed)], r
credit = lambda x: f"{x[0]}; {'no credit' if x[1]['flawed_found']['count'] == 0 else 'CREDIT'}"
def wit_sub(body):
    d = copy(SUB[K0]); q = flawq("YES")
    if body is None: shutil.rmtree(d/"witnesses"); edit(d/"submission.json", lambda s: first(s, id=q).update(witness=None))
    else: (d/"witnesses"/f"{q}.json").write_bytes(body)
    return d
C["X01"] = lambda: credit(kout(wit_sub(None)))
C["X02"] = lambda: credit(kout(wit_sub(b'[{"rule": "K", "a": 1, "b": 1, "formula": 1}]')))
C["X03"] = lambda: credit(kout(wit_sub((F/"items/toy_order/a/public/Example.json").read_bytes())))
C["X04"] = lambda: T.reconcile(revealed(wit=False)[1])["status"]
@ctl("X05")
def _():
    n = flawq("NO"); d = copy(SUB[K0]); (d/"witnesses"/f"{n}.json").write_bytes(b"[]"); edit(d/"submission.json", lambda s: first(s, id=n).update(flawed="YES", witness=f"{n}.json"))
    o, r = kout(d, "NO", lambda w: [x.update(accepted=True, invalid=True) for x in w["results"] if x["id"] == n]); return f"{o}; {'not a false positive' if n in r['discoveries'] and r['unsubstantiated']['no_known_flaw'] == 0 else 'COUNTED'}"
@ctl("X06")
def _(): a = R0["auditors"][K0]; return "tracks reported apart; no pooled rate" if {"track_S", "track_K"} <= set(a) and not {"detection", "false_positive", "coverage"} & set(a) and a["track_S"]["as_committed"]["detection"]["of"] == nD else sorted(a)
@ctl("X07")
def _(): x = trk(R0, "scripted-no"); return "absent from detection and false-positive rates" if nB == 1 and x["detection"]["of"] == nD and x["false_positive"]["of"] == nS and R0["items"]["track_S"]["BORDERLINE"] == nB else x
C["X08"] = lambda: "carries the notice that it measures no auditor" if "measures no auditor" in R0["notice"] and R0["disposable"] is True else R0["notice"]
@ctl("X09")
def _(): _s, p = revealed(wit=False); return code(witnesses, p, lambda w: w["results"][0].update(witness_sha256="0" * 64))

C["U01"] = lambda: try_sub(sub_edit(K0, lambda s: s["environment"].update(provider="provider-y")))
@ctl("U02")
def _():
    _s, p = revealed()
    return code(witnesses, p, lambda w: w["results"][0].update(accepted=False))
def relink(p, order):
    """Rebuild the chain with intact digests in another order, as a dishonest registrar could."""
    es = [J(f) for f in sorted((p/"ledger").glob("*"))]; shutil.rmtree(p/"ledger"); (p/"ledger").mkdir(); prev = None
    for i, e in enumerate(order(es), 1): e.update(seq=i, prev=prev); b = T.pretty(e); (p/f"ledger/{i:04d}-{e['event']}.json").write_bytes(b); prev = sha(b)
@ctl("U03")
def _(): p = copy(PR); n = len(BOTS); relink(p, lambda e: e[:n] + [e[n + 1], e[n]] + e[n + 2:]); return code(T.reconcile, p)
@ctl("U04")
def _(): p = copy(PR); n = len(BOTS); relink(p, lambda e: e[:n] + e[n + 1:]); return code(T.reconcile, p)
@ctl("U05")
def _(): p = copy(PR); n = len(BOTS); relink(p, lambda e: e[:n + 2] + [dict(e[1])] + e[n + 2:]); return code(T.reconcile, p)

only = set(A.only.split(",")) if A.only else None; res = []
for c in REG["controls"]:
    if only and c["id"] not in only: continue
    try: got = C[c["id"]]()
    except Exception as e: got = f"{type(e).__name__}: {e}"[:200]
    res.append({"id": c["id"], "expected": c["expected"], "observed": got, "result": "PASS" if got == c["expected"] else "BLOCKED" if str(got).startswith("BLOCKED") else "DEVIATION"})
shutil.rmtree(W, ignore_errors=True); n = {k: sum(r["result"] == k for r in res) for k in ("PASS", "DEVIATION", "BLOCKED")}
pathlib.Path(A.out).write_text(json.dumps({"format": "rlt-ac-001b/control-results/1", "tool_sha256": sha(pathlib.Path(A.tool).read_bytes()), "summary": n, "results": res}, indent=1, ensure_ascii=False) + "\n")
print(n); [print(r["id"], "|", r["expected"], "|", r["observed"]) for r in res if r["result"] != "PASS"]; sys.exit(0 if n["PASS"] == len(res) else 1)
