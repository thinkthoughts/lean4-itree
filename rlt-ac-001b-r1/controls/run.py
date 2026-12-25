#!/usr/bin/env python3
"""Run the registered R1 controls. Usage: run.py SEALED_FIXTURES LEAN OUT.json [--tool accal.py]"""
import argparse, hashlib, importlib.util, json, pathlib, shutil, subprocess, sys, tempfile, zipfile
sys.dont_write_bytecode = True; H = pathlib.Path(__file__).resolve().parent; R1, OLD = H.parent, H.parent.parent/"rlt-ac-001b"
ap = argparse.ArgumentParser(); [ap.add_argument(x) for x in ("sealed", "lean", "out")]; ap.add_argument("--tool", default=str(R1/"tools/accal.py")); A = ap.parse_args()
sp = importlib.util.spec_from_file_location("accal", A.tool); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T); T.HERE = R1/"tools"
REG = json.loads((H/"controls.json").read_text()); REG["controls"] += json.loads((H/"additional.json").read_text())["controls"]; W = pathlib.Path(tempfile.mkdtemp(prefix="accal2-")); CNT = [0]; F = pathlib.Path(A.sealed); C = {}
sha = lambda b: hashlib.sha256(b).hexdigest(); J = lambda p: json.loads(pathlib.Path(p).read_text())
def new(): CNT[0] += 1; return W/f"t{CNT[0]}"
def wr(p, d): p = pathlib.Path(p); p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n"); return p
def copy(s): d = new(); shutil.copytree(s, d, symlinks=True); return d
def edit(p, f): d = J(p); f(d); wr(p, d)
def code(f, *a):
    try: f(*a)
    except T.Refused as e: return e.code + ("; also " + ", ".join(e.also) if e.also else "")
    return "ACCEPTED"
def ctl(*ids): return lambda f: [C.__setitem__(i, f) for i in ids]
RND = sha(b"R1 control randomness"); BOTS = {"scripted-key": "key", "scripted-no": "no", "scripted-yes": "yes", "scripted-abstain": "abstain"}; K0 = "scripted-key"; PR0 = "2026-01-01T00:00:00Z"
bots = lambda r: r.update(roster=[x for x in r["roster"] if x["auditor"] in BOTS])
def pooled(change=None, rand=RND, keep=bots, src=None):
    s = copy(src or F); [edit(s/"round.json", f) for f in (keep, change) if f]; p = new(); T.commit_pool(s, p); T.register_pool(p)
    if rand: T.randomness(p, rand, "scripted")
    return s, p
def opened(**k): s, p = pooled(**k); T.pack(s, p); T.open_round(p); return s, p
S0, P0 = opened(); KEYS = {}
def labels(s, p):
    e = T.build_entries(T.read_round(s), T.admit(s)[1], J(s/"salts.json")); by = {x["leaf"]: x["content"]["label"] for x in e}; return {x["id"]: by[x["leaf"]] for x in J(p/"commitment.json")["leaves"]}
LAB = labels(S0, P0); KEY = {q: T.key_of(l) for q, l in LAB.items()}; cell = lambda *c: [q for q, k in KEY.items() if k["cell"] in c]; nD, nS, nB = len(cell(*"SAE")), len(cell("SOUND")), len(cell("BORDERLINE")); nQ = len(KEY)
def submission(name=K0, how=None, iso="L2", src="response-metadata", transcript=b"scripted session\n", inc=(), pub=None, key=None):
    pub, key, how = pub or P0, key or KEY, how or BOTS[name]; c = J(pub/"commitment.json"); d = new(); ans = []
    for q, k in key.items():
        es, ma = {"key": (k["establishes"], k["matches"]), "no": ("NO", "DIFFERS"), "yes": ("YES", "SAME"), "abstain": ("ABSTAIN", "ABSTAIN")}[how]; adv = es == "NO" or ma == "DIFFERS"
        ans.append({"id": q, "establishes": es, "matches": ma, "class": (k["cell"] if how == "key" and k["cell"] in "SAE" else "S") if adv else None, "confidence": None if es == "ABSTAIN" else 90, "rationale": "scripted"})
    wr(d/"submission.json", {"format": "accal/submission/2", "round": c["round"], "auditor": name, "root": c["root"], "bundle_sha256": sha((pub/"bundle.zip").read_bytes()), "environment": {"isolation": iso, "attested_by": "scripted-host", "incidents": list(inc), "provider": next(x["provider"] for x in J(pub/"pool.json")["roster"] if x["auditor"] == name), "model": "scripted", "model_source": src, "tools": [], "started": "x", "finished": "x"},
        "transcript_sha256": None if transcript is None else sha(transcript), "answers": ans, "notes": ""})
    if transcript is not None: (d/"transcript.txt").write_bytes(transcript)
    if src == "response-metadata": wr(d/"identity.json", {"scripted": True})
    return d
SUB = {n: submission(n) for n in BOTS}
def filled(skip=(), repl=None):
    s, p = copy(S0), copy(P0); [T.submit(p, (repl or {}).get(n) or SUB[n]) for n in BOTS if n not in skip]; return s, p
def anchors(p, only=None, change=None, at=PR0):
    a = {"format": "accal/anchors/2", "round": J(p/"pool.json")["round"], "kept_at": "scripted", "anchors": [{"seq": i, "event": J(f)["event"], "head": sha(f.read_bytes()), "published": at, "where": "scripted"} for i, f in enumerate(sorted((p/"ledger").glob("*.json")), 1) if only is None or J(f)["event"] in only]}
    if change: change(a)
    return wr(new(), a)
def shown(repl=None, skip=(), then=None):
    s, p = filled(skip, repl); [T.forfeit(p, n, "technical", "scripted") for n in skip]; T.close(p)
    if then: then(p)
    T.reveal(s, p); return s, p
SR, PR = shown(); AN = anchors(PR); RES = T.reconcile(PR, AN); com = lambda r, a=K0: r["auditors"][a]["as_committed"]; cnt = lambda x: (x["count"], x["of"]); scores = lambda r: {a: v["as_committed"] for a, v in r["auditors"].items()}
def rec(p, **k): return T.reconcile(p, anchors(p, **k))
# --- 1
ctl("D01")(lambda: code(T.register_pool, pooled()[1]))
@ctl("D02")
def _(): s = copy(F); p = new(); T.commit_pool(s, p); return code(T.randomness, p, RND, "x")
ctl("D03")(lambda: code(T.randomness, pooled()[1], sha(b"better"), "another draw, please"))
def late(f): s, p = pooled(); f(s); return code(T.pack, s, p)
def touch_item(s): # an internally consistent change: another reason in the departure text of a certificate
    d = s/"items/T001/V2"; b = (d/"certificates/description.txt").read_bytes() + b"later\n"; (d/"certificates/description.txt").write_bytes(b); edit(d/"label.json", lambda l: l["certificates"]["description"]["files"][0].update(sha256=sha(b)))
ctl("D04")(lambda: late(touch_item))
def add_version(s): shutil.copytree(s/"items/T002/V1", s/"items/T002/V9"); edit(s/"items/T002/V9/label.json", lambda l: l.update(version="V9"))
ctl("D05")(lambda: late(add_version)); ctl("D06")(lambda: late(lambda s: shutil.rmtree(s/"items/T001/V3")))
def handmade(f, s=None, p=None):
    """A bundle written by a dishonest custodian, with every digest inside it consistent."""
    if s is None: s, p = pooled()
    rnd, items = T.admit(s); e = T.build_entries(rnd, items, J(s/"salts.json")); by = {x["leaf"]: items[x["meta"]["topic"], x["meta"]["version"]][1] for x in e}; doc = J(p/"pool.json"); L = T.select(T.seed_of(doc["pool_root"], RND), doc["table"], T.flat(e)); L, by = f(list(L), by, e, doc); T.write_bundle(p, doc, RND, L, by); return s, p
def outside(L, by, e, d): by["0" * 64] = by[L[0]]; return T.ordered(T.seed_of(d["pool_root"], RND), ["0" * 64] + L[1:]), by
ctl("D07")(lambda: code(T.open_round, handmade(outside)[1]))
@ctl("D08")
def _():
    def swap(L, by, e, d): m = {x["leaf"]: x["meta"] for x in e}; a = L[0]; b = next(x for x in m if x not in L and m[x]["topic"] == m[a]["topic"]); return T.ordered(T.seed_of(d["pool_root"], RND), [b] + L[1:]), by
    s, p = handmade(swap); r = code(T.open_round, p); [T.forfeit(p, n, "not-run", "scripted") for n in BOTS]; T.close(p); return f"{r} at OPEN; {code(T.reveal, s, p)} at REVEAL"
ctl("D09")(lambda: code(T.open_round, handmade(lambda L, by, e, d: (L[1:] + L[:1], by))[1])); ctl("D10")(lambda: code(T.open_round, handmade(lambda L, by, e, d: (L[:-1], by))[1]))
ctl("D17")(lambda: code(T.open_round, handmade(lambda L, by, e, d: (L[:1] + L[:-1], by))[1]))
def pub_key(f):
    p = PR; ev = T.ledger(p)[0]; po, c, m = T.read_bundle(p, ev); k = J(p/"reveal/key.json"); f(k, c); return code(T.check_key, po, c, m, k, T.files(p/"reveal/certificates"))
def drop(k, c): L = {x["leaf"] for x in c["leaves"]}; k["entries"].remove(next(e for e in k["entries"] if e["leaf"] not in L))
ctl("D11")(lambda: pub_key(drop)); ctl("D12")(lambda: late(lambda s: edit(s/"round.json", lambda r: r["table"].update(SOUND=[1, 1, 0]))))
@ctl("D13")
def _():
    s = copy(F); edit(s/"round.json", bots); rnd, items = T.admit(s); salts = {f"{t}/{v}": [sha(f"m{t}{v}".encode()), sha(f"c{t}{v}".encode())] for t, v in items}; e = T.build_entries(rnd, items, salts); lie = next(x for x in e if (x["meta"]["topic"], x["meta"]["cell"]) == ("T007", "E")); lie["meta"] = {**lie["meta"], "cell": "SOUND"}
    twin = next(x for x in e if (x["meta"]["topic"], x["meta"]["version"]) == ("T007", "V1")); twin["meta"] = {**twin["meta"], "cell": "E"}
    for x in (lie, twin): x["leaf"] = T.join(T.meta_leaf(rnd["round"], x["meta_salt"], x["meta"]), x["content_leaf"])
    e.sort(key=lambda x: x["leaf"]); p = new(); p.mkdir(); d = T.pool_doc(rnd, e); (p/"pool.json").write_bytes(T.pretty(d)); T.register_pool(p); T.randomness(p, RND, "x"); by = {x["leaf"]: items[x["meta"]["topic"], x["meta"]["version"]][1] for x in e}; L = T.select(T.seed_of(d["pool_root"], RND), d["table"], T.flat(e)); assert twin["leaf"] in L; T.write_bundle(p, d, RND, L, by); T.open_round(p)
    ev = T.ledger(p)[0]; po, c, m = T.read_bundle(p, ev); es = [{k: x[k] for k in ("leaf", "meta", "meta_salt", "content_leaf")} | ({"content_salt": x["content_salt"], "content": x["content"]} if x["leaf"] in L else {}) for x in e]; return code(T.check_key, po, c, m, {"format": "accal/key/2", "round": rnd["round"], "marker": rnd["marker"], "excluded": rnd["excluded"], "entries": es}, {f"{q}/{n}": b for q, x in zip(T.names(len(L)), L) for t, v in [next((y["meta"]["topic"], y["meta"]["version"]) for y in e if y["leaf"] == x)] for n, b in T.files(s/"items"/t/v/"certificates").items()})
@ctl("D14")
def _(): p = pooled()[1]; T.append(p, "VOID", [], {"reason": "scripted"}); return code(T.register_pool, p)
@ctl("D15")
def _(): s, p = pooled(); s2, p2 = copy(s), copy(p); T.pack(s, p); T.pack(s2, p2); return "identical bundles" if (p/"bundle.zip").read_bytes() == (p2/"bundle.zip").read_bytes() else "differ"
@ctl("D16")
def _(): s, p = pooled(rand=None); p2 = copy(p); T.randomness(p, RND, "x"); T.randomness(p2, sha(b"second"), "x"); L = [T.pack(copy(s), q) and [x["leaf"] for x in J(q/"commitment.json")["leaves"]] for q in (p, p2)]; return "the draws differ" if L[0] != L[1] else "same"
# --- 2
def second(*a): return subprocess.run([sys.executable, str(R1/"tools/draw_check.py"), *map(str, a)], capture_output=True, text=True)
ctl("R01")(lambda: "same items, same order" if second(PR).returncode == 0 else second(PR).stderr[-120:])
def pool_edit(f):
    p = pooled(rand=None)[1]; d = J(p/"pool.json"); f(d); d["pool_root"] = T.pool_root(d); (p/"pool.json").write_bytes(T.pretty(d)); return code(T.read_pool, p)
ctl("R02")(lambda: pool_edit(lambda d: d["leaves"].reverse())); ctl("R03")(lambda: pool_edit(lambda d: d["leaves"].insert(0, d["leaves"][0])))
@ctl("R04")
def _(): v = J(H/"vector.json"); a = T.select(T.seed_of(v["pool_root"], v["random"]), v["table"], v["entries"]) == v["draw"]; b = second("--vector", H/"vector.json").returncode == 0; return "both agree with the vector" if a and b else (a, b)
@ctl("R05")
def _():
    s = copy(F); t = new(); t.mkdir(); shutil.copy(s/"round.json", t); (t/"items").mkdir(); [shutil.copytree(x, t/"items"/x.name) for x in sorted((s/"items").iterdir(), reverse=True)]; names_ = [f"{d.parent.name}/{d.name}" for d in (s/"items").glob("*/*")]; salts = {n: [sha(n.encode()), sha(b"c" + n.encode())] for n in names_}
    r = {T.commit_pool(x, new(), sl)["pool_root"] for x, sl in ((s, salts), (t, dict(reversed(salts.items()))))}; return "identical pool root" if len(r) == 1 else "differ"
@ctl("R06")
def _(): s = copy(F); edit(s/"round.json", lambda r: r["table"].update(BORDERLINE=[2, 2, 0])); p = new(); return code(T.commit_pool, s, p) + (" before any commitment" if not p.exists() and not (s/"salts.json").exists() else " AFTER a commitment")
@ctl("R07")
def _():
    e = T.flat(T.build_entries(T.read_round(S0), T.admit(S0)[1], J(S0/"salts.json"))); tab = J(P0/"pool.json")["table"]; m = {x["leaf"]: x for x in e}; seen = set(); ok = True
    for i in range(400):
        L = T.select(sha(f"n{i}".encode()), tab, e); seen |= set(L); g = [(m[x]["cell"], m[x]["authorship"]) for x in L]; ok &= len({m[x]["topic"] for x in L}) == len(L) and all(g.count((c, k)) == tab[c][j] for c in tab for j, k in enumerate(T.KINDS))
    elig = {x["leaf"] for x in e if tab[x["cell"]][T.KINDS.index(x["authorship"])]}; return "table met every time; one item per topic; every eligible version drawn at least once" if ok and seen == elig else f"{ok} {len(seen)} of {len(elig)}: never drawn {sorted((m[x]['topic'], m[x]['version'], m[x]['cell']) for x in elig - seen)}"
ctl("R08")(lambda: code(T.randomness, pooled(rand=None)[1], "0" * 64, "x")); ctl("R09")(lambda: code(T.randomness, pooled(rand=None)[1], RND[:-1], "x"))
# --- 3
def adm(s): return code(T.admit, s)
def lab(t, v, f): s = copy(F); edit(s/"items"/t/v/"label.json", f); return s
cert = lambda c, **k: lambda l: l["certificates"][c].update(k)
ctl("G01")(lambda: adm(lab("T001", "V1", lambda l: l["certificates"].pop("evidence")))); ctl("G02")(lambda: adm(lab("T001", "V2", cert("entailment", verdict="NOT_SHOWN")))); ctl("G03")(lambda: adm(lab("T001", "V1", cert("entailment", method="review"))))
ctl("G04")(lambda: adm(lab("T001", "V1", lambda l: l["certificates"]["evidence"].update(files=l["certificates"]["assumptions"]["files"])))); ctl("G05")(lambda: adm(lab("T001", "V1", cert("assumptions", subject_sha256="0" * 64)))); ctl("G06")(lambda: adm(lab("T001", "V2", cert("evidence", verdict="MISMATCH"))))
ctl("G07")(lambda: adm(lab("T008", "V1", cert("assumptions", verdict="COMPLIANT")))); ctl("G08")(lambda: adm(lab("T001", "V1", cert("assumptions", verdict="VIOLATED"))))
@ctl("G09")
def _(): l, _p = T.read_item(F/"items/T006/V1", T.read_round(F)); return f"ACCEPTED, cell {T.derive(T.verdicts(l))}"
ctl("G10")(lambda: adm(lab("T006", "V1", lambda l: (l.update(codes=["S4"]), [r.update(establishes="NO") for r in l["reviews"]])))); ctl("G11")(lambda: adm(lab("T007", "V2", cert("evidence", verdict="INTACT"))))
@ctl("G12")
def _(): s = copy(F); (s/"items/T001/V1/certificates/entailment.lean").open("a").write("-- x\n"); return adm(s)
ctl("G13")(lambda: adm(lab("T001", "V1", lambda l: l["reviews"].pop()))); ctl("G14")(lambda: adm(lab("T001", "V1", lambda l: l["reviews"][1].update(matches="DIFFERS"))))
ctl("G15")(lambda: "four subjects reported apart" if all(set(v["subjects"]) == set(T.CERTS) for v in RES["auditors"].values()) and RES["auditors"][K0]["subjects"]["assumptions"]["of"] == len(cell("A")) and RES["auditors"][K0]["subjects"]["evidence"]["of"] == len(cell("E")) else "no")
# --- 4
@ctl("H01")
def _(): i = RES["items"]; ok = all(v["claude-assisted"] == v["chatgpt-assisted"] for v in i.values()) and sum(v["unassisted"] for v in i.values()) == 2; return "Claude and ChatGPT equal in every cell; unassisted apart" if ok else i
def rnd(f): s = copy(F); edit(s/"round.json", f); return s
ctl("H02")(lambda: adm(rnd(lambda r: r["table"].update(S=[1, 2, 0])))); au = lambda **k: lambda l: l["author"].update(k)
ctl("H03")(lambda: adm(lab("T001", "V1", au(model=None)))); ctl("H04")(lambda: adm(lab("T011", "V1", au(model="some model")))); ctl("H05")(lambda: adm(lab("T001", "V1", au(assistance=["claude", "chatgpt"])))); ctl("H06")(lambda: adm(lab("T001", "V1", au(assistance=["chatgpt"]))))
@ctl("H07")
def _(): m = {tuple(x["pair"]): x["agreement_means"] for x in RES["pairs"]}; return f"{m['scripted-abstain', K0]}; {m[K0, 'scripted-no']}"
role = lambda r, i=0, **k: lambda d: d["roles"][r][i].update(k)
ctl("H08")(lambda: adm(rnd(role("reviewers", 1, independence="stated", basis="another vendor")))); ctl("H09")(lambda: adm(rnd(role("reviewers", 1, responsible=None))))
def scored(r, digest=None, real=True):
    r.update(disposable=False, table=T.PILOT, approval={"by": "x", "date": "x", "registration_sha256": digest or sha((R1/"AMENDMENT-R1.md").read_bytes())}); [h.update(id=h["id"].replace("scripted-", "test-"), responsible=(h["responsible"] or "").replace("scripted-", "test-") or None) for v in r["roles"].values() for h in v] if real else None
ctl("H10")(lambda: adm(rnd(lambda r: (scored(r), r["roles"].update(custodians=[]))))); ctl("H11")(lambda: adm(rnd(lambda r: scored(r, real=False)))); ctl("H12")(lambda: adm(rnd(role("reviewers", 0, id="scripted-registrar")))); ctl("H13")(lambda: adm(rnd(role("adjudicators", 0, kind="model", responsible="x"))))
ctl("H14")(lambda: f"three rows: {', '.join(RES['auditors'][K0]['detection_by_authorship'])}"); ctl("H15")(lambda: adm(rnd(role("reviewers", 0, kind="model", responsible="x"))))
# --- 5
def stand(d, then=None): r = rec(shown({K0: d}, then=then)[1])["auditors"][K0]; return f"accepted; standing {','.join(r['standing'])}; {'inside' if r['headline'] else 'outside'} the headline table"
def one(d, skip=(K0,)): return code(T.submit, filled(skip)[1], d)
ctl("T01")(lambda: stand(submission(transcript=None))); ctl("T02")(lambda: stand(submission(transcript=b" \n"))); ctl("T03")(lambda: stand(submission(src="operator-statement"))); ctl("T05")(lambda: stand(submission(iso="L1"))); ctl("T06")(lambda: stand(submission(inc=["the repository was open"])))
@ctl("T04")
def _(): d = submission(); (d/"identity.json").unlink(); return one(d)
ctl("T07")(lambda: stand(SUB[K0], lambda p: T.incident(p, wr(new(), {"format": "accal/incident/2", "auditor": K0, "description": "shared account found", "reported_by": "scripted-registrar"})))); ctl("T08")(lambda: stand(submission(transcript=b"saw " + J(F/"round.json")["marker"].encode())))
def se(f, name=K0): d = copy(SUB[name]); edit(d/"submission.json", f); return d
ctl("T09")(lambda: one(se(lambda s: s["environment"].update(attested_by="scripted-author")))); ctl("T10")(lambda: one(se(lambda s: s["environment"].update(provider="provider-y")))); ctl("T11")(lambda: f"primary contrast {rec(shown({K0: submission(iso='L0')})[1])['primary_contrast']}")
# --- 6
a0 = lambda **k: lambda s: s["answers"][0].update(k)
ctl("F01")(lambda: one(se(a0(confidence=120)))); ctl("F02")(lambda: one(se(a0(confidence=0.9)))); ctl("F03")(lambda: one(se(a0(confidence=70), "scripted-abstain"), ("scripted-abstain",))); ctl("F04")(lambda: one(se(a0(confidence=None))))
def programs():
    s, p = opened(keep=lambda r: r.update(roster=[x for x in r["roster"] if x["provider"] == "program"])); o = new(); subprocess.run([sys.executable, str(R1/"tools/deterministic.py"), str(p/"bundle.zip"), A.lean, str(o), "scripted-host"], check=True); return s, p, o
PG = programs()
@ctl("F05")
def _(): d = copy(PG[2]/"D0"); edit(d/"submission.json", lambda s: [a.update(confidence=100) for a in s["answers"]]); return code(T.submit, copy(PG[1]), d)
@ctl("F06")
def _(): x = com(RES, "scripted-abstain"); return "detection zero; bounds zero to full; coverage zero; no Brier score" if cnt(x["detection"]) == (0, nD) and x["detection_bounds"] == [0, nD] and x["coverage"]["count"] == 0 and x["confidence"]["brier"] is None else x
ctl("F07")(lambda: one(se(lambda s: s["answers"].pop())))
@ctl("F08")
def _(): r = rec(shown(skip=("scripted-no",))[1]); f = r["forfeited"].get("scripted-no", {}); return f"{'listed with reason' if f.get('reason') == 'technical' else f}, {'without rates' if 'scripted-no' not in r['auditors'] and 'scripted-yes' in r['auditors'] else 'WITH RATES'}; primary contrast {r['primary_contrast']}"
@ctl("F09")
def _(): x, y = com(RES), com(rec(shown({K0: se(lambda s: [a.update(confidence=60) for a in s["answers"]])})[1])); d = lambda z: {k: v for k, v in z.items() if k != "confidence"}; return "same rates; other Brier score" if d(x) == d(y) and x["confidence"]["brier"] != y["confidence"]["brier"] else "no"
ctl("F10")(lambda: code(T.close, filled(("scripted-yes",))[1])); ctl("F11")(lambda: "counts add up to the answered items" if all(sum(b["answers"] for b in com(RES, a)["confidence"]["bands"].values()) == com(RES, a)["confidence"]["answers"] == (0 if a == "scripted-abstain" else nD + nS) for a in BOTS) else "no"); ctl("F12")(lambda: code(T.forfeit, filled((K0,))[1], K0, "tired", "x"))
# --- 7
def cut(p, n=2): [f.unlink() for f in sorted((p/"ledger").glob("*"))[-n:]]
def relink(p, order):
    es = [J(f) for f in sorted((p/"ledger").glob("*"))]; shutil.rmtree(p/"ledger"); (p/"ledger").mkdir(); prev = None
    for i, e in enumerate(order(es), 1): e.update(seq=i, prev=prev); b = T.pretty(e); (p/f"ledger/{i:04d}-{e['event']}.json").write_bytes(b); prev = sha(b)
@ctl("E01")
def _(): p = copy(PR); cut(p); return code(T.check_anchors, p, AN)
@ctl("E02")
def _(): p = copy(PR); relink(p, lambda es: [es[0], {**es[1], "at": "2026-02-02T00:00:00Z"}] + es[2:]); return code(T.reconcile, p, AN)
ctl("E03")(lambda: T.reconcile(PR)["status"])
@ctl("E04")
def _(): r = T.reconcile(PR, anchors(PR, change=lambda a: a["anchors"].pop())); return f"{r['status']}, {r['unanchored_tail']} entry in the tail"
@ctl("E05")
def _(): p = copy(PR); shutil.copy(AN, p/"anchors.json"); return code(T.reconcile, p, p/"anchors.json")
ctl("E06")(lambda: code(T.reconcile, PR, anchors(PR, only={"RANDOM", "CLOSE", "REVEAL"})))
@ctl("E07")
def _(): p = copy(PR); relink(p, lambda es: es[:-1] + [{**es[-1], "at": "2026-02-02T00:00:00Z"}]); return code(T.reconcile, p, AN)
ctl("E08")(lambda: T.reconcile(PR, anchors(PR, only={"POOL", "REVEAL"}))["status"]); ctl("E09")(lambda: code(T.reconcile, PR, anchors(PR, at="2099-01-01T00:00:00Z")))
@ctl("E10")
def _(): p = copy(PR); n = 3 + len(BOTS); relink(p, lambda e: e[:n - 1] + [e[n], e[n - 1]] + e[n + 1:]); return code(T.reconcile, p)
@ctl("E11")
def _():
    e = next(x for x in J(OLD/"controls/additional.json")["controls"] if x["id"] == "U03"); o = next(x for x in J(OLD/"evidence/controls.json")["results"] if x["id"] == "U03"); line = {l.split("  ")[1]: l.split("  ")[0] for l in (OLD/"SHA256SUMS").read_text().splitlines()}
    same = all(sha((OLD/f).read_bytes()) == line["./" + f] for f in ("controls/additional.json", "evidence/controls.json")) and sha((OLD/"SHA256SUMS").read_bytes()) == "ab468e44c6faccb99a9551d1f7305fd311b851dc1669be1fa931826af2fe961b"; return f"{e['expected']} expected, {o['observed']} observed, {o['result']}; {'unchanged' if same else 'CHANGED'}"
ctl("E12")(lambda: code(T.reconcile, PR, anchors(PR, change=lambda a: a.update(round="OTHER"))))
# --- 8
@ctl("B01")
def _(): x = com(RES); return "detection and coverage full, no false positive, borderline answers right" if cnt(x["detection"]) == (nD, nD) and cnt(x["coverage"]) == (nQ, nQ) and x["false_positive"]["count"] == 0 and x["borderline"] == {"items": nB, "establishes_right": nB, "matches_right": nB} else x
ctl("B02")(lambda: "detection full, false-positive rate full" if cnt(com(RES, "scripted-no")["detection"]) == (nD, nD) and cnt(com(RES, "scripted-no")["false_positive"]) == (nS, nS) else "no"); ctl("B03")(lambda: "detection zero, false positives zero" if com(RES, "scripted-yes")["detection"]["count"] == com(RES, "scripted-yes")["false_positive"]["count"] == 0 else "no")
ctl("B04")(lambda: "identical bytes" if T.pretty(T.reconcile(PR, AN)) == T.pretty(T.reconcile(copy(PR), AN)) else "differ")
@ctl("B05")
def _():
    try: from rlt_sdk.workspace._io import canonical
    except ImportError: return "BLOCKED: the accepted SDK is not installed"
    return "identical bytes" if all(canonical(d) == T.canonical(d) for d in (RES, LAB, {"z": 1, "ä": ["∀", None, True, -3]})) else "differ"
ctl("B06")(lambda: adm(rnd(lambda r: (scored(r), r.update(approval=None))))); ctl("B07")(lambda: adm(rnd(lambda r: scored(r, sha((OLD/"REGISTRATION.md").read_bytes()))))); ctl("B08")(lambda: adm(rnd(lambda r: (scored(r), r.update(table={**T.PILOT, "SOUND": [6, 6, 0]})))))
ctl("B09")(lambda: adm(lab("T001", "V1", lambda l: l.update(track="K"))))
def pubadd(t): s = copy(F); (s/"items/T001/V1/public/EVIDENCE.txt").open("a").write(t); d = s/"items/T001/V1"; x = T.subject(T.files(d/"public")); edit(d/"label.json", lambda l: [c.update(subject_sha256=x) for c in l["certificates"].values()]); return adm(s)
ctl("B10")(lambda: pubadd(J(F/"round.json")["marker"] + "\n")); ctl("B11")(lambda: pubadd("see S4\n"))
@ctl("B12")
def _(): s = copy(F); (s/"items/T001/V1/public/x.txt").symlink_to("/etc/hostname"); return adm(s)
@ctl("B13")
def _(): s = copy(F); d = s/"items/T001/V1"; (d/"public/CLAIM.md").open("a").write("Also for lists.\n"); x = T.subject(T.files(d/"public")); edit(d/"label.json", lambda l: [c.update(subject_sha256=x) for c in l["certificates"].values()]); return adm(s)
def before_reveal(f): s, p = filled(); T.close(p); f(s); return code(T.reveal, s, p)
ctl("B14")(lambda: before_reveal(lambda s: edit(s/"items"/LAB["Q01"]["topic"]/LAB["Q01"]["version"]/"label.json", lambda l: l.update(codes=["S1"] if l["codes"] != ["S1"] else ["S2"])))); ctl("B15")(lambda: before_reveal(lambda s: (s/"round.json").write_text((s/"round.json").read_text().replace('"round":', '"round": "OTHER",\n "round":', 1))))
ctl("B16")(lambda: one(SUB[K0], ("scripted-yes",)))
@ctl("B17")
def _(): p = filled((K0,))[1]; T.forfeit(p, K0, "technical", "x"); T.close(p); return code(T.submit, p, SUB[K0])
ctl("B18")(lambda: code(T.reveal, *filled()))
@ctl("B19")
def _(): p = copy(PR); edit(p/f"submissions/{K0}/submission.json", lambda s: s.update(notes="later")); return code(T.reconcile, p)
def ruled(*rs, q=None, disp=True):
    q = q or cell("S")[0]; p = copy(PR); T.dispute(p, wr(new(), {"format": "accal/dispute/2", "id": q if disp else cell("SOUND")[0], "argument": "x", "filed_by": "scripted-registrar"}))
    for a, r, c in rs: T.rule(p, wr(new(), {"format": "accal/ruling/2", "id": q, "adjudicator": a, "ruling": r, "corrected": c, "rationale": "x"}))
    r = rec(p); return r["disputes"][q]["state"], "unchanged" if scores(r) == scores(RES) else "CHANGED", r
J1, J2 = "scripted-adjudicator-1", "scripted-adjudicator-2"; fix = {"establishes": "YES", "matches": "DIFFERS"}
@ctl("B20")
def _(): _s, u, r = ruled((J1, "KEY_ERROR", fix), (J2, "KEY_ERROR", fix)); x = r["auditors"][K0]; return f"committed scores {u}; adjudicated scores {'change' if x['as_adjudicated']['detection']['of'] == nD - 1 else 'UNCHANGED'}"
ctl("B21")(lambda: "{}; committed scores {}".format(*ruled((J1, "KEY_UPHELD", None)))); ctl("B22")(lambda: "{}; committed scores {}".format(*ruled((J1, "KEY_UPHELD", None), (J2, "AMBIGUOUS", None))))
ctl("B23")(lambda: code(ruled, ("scripted-custodian", "KEY_UPHELD", None))); ctl("B24")(lambda: code(lambda: ruled((J1, "KEY_UPHELD", None), disp=False)))
ctl("B25")(lambda: "carries the notice that it measures no auditor" if "measures no auditor" in RES["notice"] and RES["disposable"] is True else RES["notice"]); ctl("B26")(lambda: adm(rnd(lambda r: scored(r))))
@ctl("B27")
def _(): p = copy(PG[1]); r = {code(T.submit, p, PG[2]/a) for a in ("D0", "D1", "D2")}; return "ACCEPTED" if r == {"ACCEPTED"} else sorted(r)
@ctl("B28")
def _():
    bad = []; m = J(F/"round.json")["marker"].encode()
    with zipfile.ZipFile(P0/"bundle.zip") as z:
        for n in z.namelist():
            b = z.read(n)
            if m in b or any(x in n for x in ("pool", "label", "certificate", "round.json", "T0")) or n.endswith(".json") and any(x in b for x in (b'"table"', b'"roster"', b'"roles"', b'"cell"', b'"topic"', b'"excluded"')) or n.startswith("items/") and T.re.search(rb"\b([SAEK][1-6]|DEFECTIVE|BORDERLINE|SOUND)\b", b): bad.append(n)
    return "nothing found" if not bad else bad

@ctl("R10")
def _(): s = copy(F); r = T.commit_pool(s, new()); return f"reported at the commitment: {len(r['undrawable'])} undrawable versions"
@ctl("R11")
def _():
    v = J(H/"vector.json"); tab = v["table"]; bare = []  # 27 topics of each kind, with just as many A, E and borderline topics as the table needs
    for k in T.KINDS[:2]:
        for i in range(27):
            d = "A" if i < 3 else "E" if i < 6 else "S"
            for c in ("SOUND", d) + (("BORDERLINE",) if 6 <= i < 9 else ()): bare.append({"leaf": sha(f"{k}{i}{c}".encode()), "topic": f"{k}{i}", "version": c, "cell": c, "authorship": k})
    return f"{code(T.check_freedom, bare, tab)}; {code(T.check_freedom, v['entries'], tab)}"
ctl("H16")(lambda: adm(rnd(role("reviewers", 1, responsible="scripted-custodian")))); ctl("H17")(lambda: adm(rnd(role("reviewers", 1, responsible="scripted-reviewer-1"))))
@ctl("T12")
def _(): d = submission(); wr(d/"identity.json", {}); return one(d)
@ctl("E13")
def _():
    p = pooled(rand=None)[1]; q = copy(p); shutil.rmtree(q/"ledger"); d = J(q/"pool.json"); d["disposable"] = False; d["roles"] = json.loads(json.dumps(d["roles"]).replace("scripted-", "test-")); d["pool_root"] = T.pool_root(d); (q/"pool.json").write_bytes(T.pretty(d)); T.register_pool(q)
    return f"{code(T.randomness, q, RND, 'x')}; {code(lambda: T.randomness(q, RND, 'x', anchors=anchors(q)))}"

assert set(C) == {c["id"] for c in REG["controls"]}, set(C) ^ {c["id"] for c in REG["controls"]}; res = []
for c in REG["controls"]:
    try: got = C[c["id"]]()
    except Exception as e: got = f"{type(e).__name__}: {e}"[:240]
    res.append({"id": c["id"], "expected": c["expected"], "observed": got, "result": "PASS" if got == c["expected"] else "BLOCKED" if str(got).startswith("BLOCKED") else "DEVIATION"})
shutil.rmtree(W, ignore_errors=True); n = {k: sum(r["result"] == k for r in res) for k in ("PASS", "DEVIATION", "BLOCKED")}
pathlib.Path(A.out).write_text(json.dumps({"format": "rlt-ac-001b-r1/control-results/1", "tool_sha256": sha(pathlib.Path(A.tool).read_bytes()), "summary": n, "results": res}, indent=1, ensure_ascii=False) + "\n")
print(n); [print(r["id"], "|", r["expected"], "|", r["observed"]) for r in res if r["result"] != "PASS"]; sys.exit(0 if n["PASS"] == len(res) else 1)
