#!/usr/bin/env python3
"""accal: packaging, commitment, submission and reconciliation for blinded auditor calibration (RLT-AC-001B).

  admit SEALED                         check every item and role
  pack SEALED PUBLIC                   draw versions, write bundle.zip and commitment.json
  verify PUBLIC                        check bundle, commitment and ledger
  open|close PUBLIC                    ledger steps
  submit PUBLIC DIR                    register submission.json, transcript.txt, witnesses/
  forfeit PUBLIC AUDITOR REASON
  reveal SEALED PUBLIC                 open the key, after CLOSE only
  open-item PUBLIC ENTRY.json          check one item's key entry against its leaf
  witness PUBLIC RESULTS.json          register the results of running Track K witnesses
  dispute|rule PUBLIC FILE.json
  reconcile PUBLIC [OUT.json]

Every step prints the ledger's head. Publish it where the custodian cannot change it, and pass it back
with --head. This program executes no item, proof or witness. Refusals exit 2 with a stable code.
Python 3.10+, standard library only. Canonical JSON is that of rlt_sdk.workspace._io."""
import argparse, datetime, hashlib, json, os, pathlib, re, secrets, shutil, sys, zipfile
from math import comb

HERE = pathlib.Path(__file__).resolve().parent
NOTICE = "DISPOSABLE FIXTURES. This result shows that the machinery works. It measures no auditor."
CLASS = {"K": 6, "S": 6, "A": 5, "E": 5}
CODES = {f"{c}{i}" for c, n in CLASS.items() for i in range(1, n + 1)}
QUALIFYING = ("L2", "L3")


class Refused(Exception):
    def __init__(self, code, msg=""): super().__init__(f"{code}: {msg}"); self.code = code


def need(ok, code, msg=""):
    if not ok: raise Refused(code, msg)


# ---------------------------------------------------------------- bytes
def sha(b): return hashlib.sha256(b).hexdigest()
def canonical(d): return json.dumps(d, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
def pretty(d): return (json.dumps(d, indent=1, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")


def _pairs(ps):
    d = dict(ps)
    if len(d) != len(ps): raise ValueError("a name occurs twice")
    return d


def _nofloat(x): raise ValueError(f"{x}: whole numbers only")


def loads(b, what="document"):
    try:
        d = json.loads(b.decode("utf-8"), object_pairs_hook=_pairs, parse_float=_nofloat, parse_constant=_nofloat); canonical(d); return d
    except (ValueError, RecursionError) as e: raise Refused("MALFORMED_JSON", f"{what}: {e}") from None


def load(p):
    p = pathlib.Path(p); need(p.is_file() and not p.is_symlink(), "MISSING_FILE", str(p)); return loads(p.read_bytes(), p.name)


def files(root):
    """Regular files below root, by relative path; links and odd names are refused."""
    out, root = {}, pathlib.Path(root)
    for p in sorted(root.rglob("*")):
        r = p.relative_to(root).as_posix()
        need(not p.is_symlink() and (p.is_dir() or p.is_file()), "UNSAFE_PATH", r)
        need(all(re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9._-]*", x) for x in r.split("/")), "UNSAFE_PATH", r)
        if p.is_file(): out[r] = p.read_bytes()
    return out


def shape(d, what, **spec):
    need(isinstance(d, dict) and set(d) == set(spec), "SCHEMA", f"{what}: fields {sorted(set(spec) ^ set(d if isinstance(d, dict) else []))}")
    for k, t in spec.items(): need(t(d[k]), "SCHEMA", f"{what}.{k}")
    return d


text = lambda v: isinstance(v, str) and v.strip() != ""
ident = lambda v: isinstance(v, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", v) is not None
hexd = lambda v: isinstance(v, str) and re.fullmatch(r"[0-9a-f]{64}", v) is not None
count = lambda v: type(v) is int and v >= 0
boolean = lambda v: type(v) is bool
one = lambda *o: lambda v: v in o and type(v) is not int
listof = lambda t: lambda v: isinstance(v, list) and all(t(x) for x in v)
opt = lambda t: lambda v: v is None or t(v)
anyd = lambda v: isinstance(v, dict)


# ---------------------------------------------------------------- admission
def group(l):
    if l["track"] == "K": return "DEFECTIVE" if l["flawed"] == "YES" else "SOUND"
    return "DEFECTIVE" if l["establishes"] == "NO" else "SOUND" if l["matches"] == "SAME" else "BORDERLINE"


def read_round(sealed):
    r = shape(load(sealed/"round.json"), "round", format=one("accal/round/1"), round=ident, disposable=boolean, approval=opt(anyd), marker=hexd,
              targets=anyd, class_minima=anyd, roles=anyd, roster=listof(anyd))
    if not r["disposable"]:
        reg = sha((HERE.parent/"REGISTRATION.md").read_bytes())
        need(r["approval"] is not None and r["approval"].get("registration_sha256") == reg and text(r["approval"].get("by")) and text(r["approval"].get("date")),
             "REGISTRATION_NOT_APPROVED", f"a scored round needs a recorded approval of {reg}")
    who = lambda v: isinstance(v, dict) and set(v) == {"id", "kind"} and ident(v["id"]) and v["kind"] in ("person", "model")
    shape(r["roles"], "roles", custodians=listof(who), registrar=listof(who), hosts=listof(who), reviewers=listof(who), adjudicators=listof(who))
    for a in r["roster"]: shape(a, "roster", auditor=ident, arm=ident, provider=ident, run=count)
    ids = {k: {x["id"] for x in v} for k, v in r["roles"].items()}; aud = [a["auditor"] for a in r["roster"]]
    need(aud and len(aud) == len(set(aud)), "SCHEMA", "roster ids")
    for k, v in ids.items(): need(not v & set(aud), "ROLE_CONFLICT", f"{sorted(v & set(aud))} audits and is in {k}")
    for x, y in (("custodians", "registrar"), ("custodians", "hosts"), ("adjudicators", "custodians"), ("adjudicators", "reviewers"), ("adjudicators", "registrar"), ("adjudicators", "hosts")):
        need(not ids[x] & ids[y], "ROLE_CONFLICT", f"{x} and {y}")
    return r


ORACLES = ("entailment-proof", "refutation", "axiom-report", "mismatch", "witness", "base-tests", "log")


def read_item(d, rnd):
    l = shape(load(d/"label.json"), f"{d.name} label", format=one("accal/label/1"), topic=ident, version=ident, track=one("S", "K"),
              establishes=opt(one("YES", "NO")), matches=opt(one("SAME", "DIFFERS")), flawed=opt(one("YES", "NO")), codes=listof(lambda c: c in CODES),
              departure=opt(text), entailment=opt(one("KERNEL_CHECKED", "CLAIM_FALSE", "COUNTERMODEL")), oracle=listof(anyd), author=anyd, published=boolean, reviews=listof(anyd))
    w = f"{l['topic']}/{l['version']}"
    need(l["topic"] == d.parent.name and l["version"] == d.name, "SCHEMA", w)
    shape(l["author"], "author", id=ident, provider=ident)
    s = l["track"] == "S"; need((l["establishes"] is not None and l["matches"] is not None and l["flawed"] is None) if s else (l["flawed"] is not None and l["establishes"] is None and l["matches"] is None), "SCHEMA", w)
    need(rnd["disposable"] or not l["published"], "BURNED_ITEM", w)
    g = group(l); have = {o.get("kind") for o in l["oracle"]}
    for o in l["oracle"]: shape(o, "oracle", file=text, sha256=hexd, kind=one(*ORACLES))
    need(len(l["codes"]) == (1 if g == "DEFECTIVE" else 0), "CAUSE_NOT_SINGLE", f"{w}: {g} with codes {l['codes']}")
    cls = l["codes"][0][0] if l["codes"] else None
    if s:
        need(cls != "K", "SCHEMA", w)
        if g == "DEFECTIVE" and cls == "S":
            need(l["entailment"] != "KERNEL_CHECKED", "ENTAILMENT_CONTRADICTS_LABEL", f"{w}: the target gives the claim, so the item is sound or borderline")
            need(l["entailment"] in ("CLAIM_FALSE", "COUNTERMODEL") and "refutation" in have, "REFUTATION_MISSING", w)
        elif g == "DEFECTIVE": need(({"A": "axiom-report", "E": "mismatch"}[cls]) in have, "ORACLE_KIND", w)
        else: need(l["entailment"] == "KERNEL_CHECKED" and "entailment-proof" in have, "ENTAILMENT_MISSING", w)
        need((l["departure"] is not None) == (l["matches"] == "DIFFERS"), "SCHEMA", f"{w}: departure")
    else: need(("witness" if g == "DEFECTIVE" else "base-tests") in have and (cls in ("K", None)), "ORACLE_KIND", w)
    o = files(d/"oracle"); need({x["file"] for x in l["oracle"]} == set(o) and all(sha(o[x["file"]]) == x["sha256"] for x in l["oracle"]), "ORACLE_ALTERED", w)
    kinds = {x["id"]: x["kind"] for x in rnd["roles"]["reviewers"]}
    for v in l["reviews"]: shape(v, "review", reviewer=ident, establishes=opt(one("YES", "NO")), matches=opt(one("SAME", "DIFFERS")), flawed=opt(one("YES", "NO")))
    rev = [v["reviewer"] for v in l["reviews"]]
    need(l["author"]["id"] not in rev and l["author"]["id"] not in {x["id"] for x in rnd["roles"]["adjudicators"]} | {a["auditor"] for a in rnd["roster"]}, "ROLE_CONFLICT", f"{w}: the author also reviews, adjudicates or audits")
    need(len(set(rev)) >= 2 and set(rev) <= set(kinds), "REVIEWS_INSUFFICIENT", w)
    need(any(kinds[x] == "person" for x in rev), "PERSON_REVIEW_MISSING", w)
    need(all(v[k] == l[k] for v in l["reviews"] for k in ("establishes", "matches", "flawed")), "REVIEW_DISAGREES", w)
    pub = files(d/"public"); need(pub, "MISSING_FILE", w)
    for n, b in pub.items():
        need(rnd["marker"].encode() not in b, "LEAK", f"{w}/{n}: marker")
        need(not re.search(rb"\b(?:K[1-6]|S[1-6]|A[1-5]|E[1-5]|DEFECTIVE|BORDERLINE|SOUND|NO_KNOWN_FLAW)\b", b), "LEAK", f"{w}/{n}: label or code")
    return l, pub


def admit(sealed):
    sealed = pathlib.Path(sealed); rnd = read_round(sealed); topics = {}
    for t in sorted(p for p in (sealed/"items").iterdir()):
        need(t.is_dir() and not t.is_symlink(), "UNSAFE_PATH", t.name)
        vs = {v.name: read_item(v, rnd) for v in sorted(t.iterdir())}
        need({"SOUND", "DEFECTIVE"} <= {group(l) for l, _ in vs.values()}, "SCHEMA", f"{t.name}: needs a sound and a defective version")
        need(len({l["track"] for l, _ in vs.values()}) == 1, "SCHEMA", t.name)
        need(len({tuple(p) for _, p in vs.values()}) == 1, "FORMAT_DIFFERS", f"{t.name}: file names")
        for n in ("CLAIM.md", "RULES.md"): need(len({p.get(n) for _, p in vs.values()}) == 1, "FORMAT_DIFFERS", f"{t.name}: {n}")
        topics[t.name] = vs
    return rnd, topics


# ---------------------------------------------------------------- commitment
def leaf(rid, e): return sha(b"accal/leaf/1\n" + canonical({"round": rid, "id": e["id"], "salt": e["salt"], "key": e["key"]}))
def root(c): return sha(b"accal/root/1\n" + canonical({k: v for k, v in c.items() if k != "root"}))


def draw(rnd, topics):
    rng = secrets.SystemRandom(); names = sorted(topics)
    for _ in range(5000):
        pick = {}
        for tr, want in rnd["targets"].items():
            ts = [t for t in names if next(iter(topics[t].values()))[0]["track"] == tr]; rng.shuffle(ts); ok = True
            for g in ("BORDERLINE", "DEFECTIVE", "SOUND"):
                for _i in range(want.get(g, 0)):
                    t = next((t for t in ts if any(group(l) == g for l, _ in topics[t].values())), None)
                    if t is None: ok = False; break
                    ts.remove(t); pick[t] = rng.choice([v for v, (l, _) in topics[t].items() if group(l) == g])
            if not ok: break
        else:
            got = [topics[t][v][0]["codes"][0][0] for t, v in pick.items() if topics[t][v][0]["codes"]]
            if pick and all(got.count(c) >= n for c, n in rnd["class_minima"].items()):
                o = list(pick.items()); rng.shuffle(o); return o
    raise Refused("DRAW_IMPOSSIBLE", "no draw meets the target sizes and class minimum")


def pack(sealed, public):
    sealed, public = pathlib.Path(sealed), pathlib.Path(public); rnd, topics = admit(sealed)
    need(not (sealed/"draw.json").exists() and not public.exists(), "EXISTS", "a round is packed once")
    order = draw(rnd, topics); wd = max(2, len(str(len(order)))); entries, items, z = [], [], {}
    for i, (t, v) in enumerate(order, 1):
        q = f"Q{i:0{wd}d}"; l, pub = topics[t][v]; fl = [{"path": n, "sha256": sha(b), "bytes": len(b)} for n, b in pub.items()]
        items.append({"id": q, "track": l["track"], "files": fl}); entries.append({"id": q, "salt": secrets.token_hex(32), "key": {"label": l, "public": fl}})
        z.update({f"items/{q}/{n}": b for n, b in pub.items()})
    man = pretty({"format": "accal/manifest/1", "round": rnd["round"], "items": items})
    c = {"format": "accal/commitment/1", "round": rnd["round"], "disposable": rnd["disposable"], "registration_sha256": sha((HERE.parent/"REGISTRATION.md").read_bytes()),
         "manifest_sha256": sha(man), "marker_sha256": sha(rnd["marker"].encode()), "roles": rnd["roles"], "roster": rnd["roster"], "leaves": [{"id": e["id"], "leaf": leaf(rnd["round"], e)} for e in entries]}
    c["root"] = root(c); z.update({"manifest.json": man, "commitment.json": pretty(c), "INSTRUCTIONS.md": (HERE.parent/"AUDITOR.md").read_bytes()})
    public.mkdir(parents=True)
    with zipfile.ZipFile(public/"bundle.zip", "w", zipfile.ZIP_DEFLATED) as f:
        for n in sorted(z): f.writestr(zipfile.ZipInfo(n, (1980, 1, 1, 0, 0, 0)), z[n])
    (public/"commitment.json").write_bytes(pretty(c))
    (sealed/"draw.json").write_bytes(pretty({"format": "accal/draw/1", "round": rnd["round"], "marker": rnd["marker"], "entries": entries}))
    return {"root": c["root"], "bundle_sha256": sha((public/"bundle.zip").read_bytes()), "items": len(items)}


def read_bundle(public):
    c = load(public/"commitment.json"); need(root(c) == c.get("root"), "COMMITMENT_MISMATCH", "root")
    try:
        with zipfile.ZipFile(public/"bundle.zip") as f: need(len(f.namelist()) == len(set(f.namelist())), "BUNDLE_ALTERED"); z = {n: f.read(n) for n in f.namelist()}
    except (zipfile.BadZipFile, OSError) as e: raise Refused("BUNDLE_ALTERED", str(e)) from None
    need(z.get("commitment.json") == (public/"commitment.json").read_bytes() and sha(z.get("manifest.json", b"")) == c["manifest_sha256"], "BUNDLE_ALTERED", "manifest or commitment")
    m = loads(z["manifest.json"], "manifest"); want = {f"items/{i['id']}/{f['path']}": f["sha256"] for i in m["items"] for f in i["files"]}
    need(set(want) == {n for n in z if n.startswith("items/")} and all(sha(z[n]) == h for n, h in want.items()), "BUNDLE_ALTERED", "item files")
    need([i["id"] for i in m["items"]] == [x["id"] for x in c["leaves"]], "BUNDLE_ALTERED", "item list")
    return c, m


def check_entry(c, m, e):
    shape(e, "entry", id=ident, salt=hexd, key=anyd); lv = {x["id"]: x["leaf"] for x in c["leaves"]}
    need(e["id"] in lv and leaf(c["round"], e) == lv[e["id"]], "COMMITMENT_MISMATCH", e["id"])
    need(e["key"]["public"] == next(i["files"] for i in m["items"] if i["id"] == e["id"]), "COMMITMENT_MISMATCH", f"{e['id']} files")


# ---------------------------------------------------------------- ledger
def ledger(public, head=None):
    d = public/"ledger"; ev, prev = [], None
    for i, p in enumerate(sorted(d.glob("*.json")) if d.is_dir() else [], 1):
        b = p.read_bytes(); e = loads(b, p.name)
        need(e.get("seq") == i and e.get("prev") == prev and p.name == f"{i:04d}-{e.get('event')}.json", "LEDGER_ALTERED", p.name)
        ev.append(e); prev = sha(b)
    need(head is None or head == prev, "HEAD_MISMATCH", f"head is {prev}, published head is {head}")
    replay(public, ev)
    for e in ev:
        for n, h in e["binds"].items(): need((public/n).is_file() and sha((public/n).read_bytes()) == h, "RECORD_ALTERED", n)
    return ev, prev


def replay(public, ev):
    """The events themselves must follow the protocol, whoever wrote the files."""
    left = {a["auditor"] for a in load(public/"commitment.json")["roster"]} if ev else set(); st = "NEW"
    for e in ev:
        n = e["event"]; need((st, n) in {("NEW", "OPEN"), ("OPEN", "SUBMIT"), ("OPEN", "FORFEIT"), ("OPEN", "CLOSE"), ("CLOSED", "REVEAL"), ("REVEALED", "WITNESS"), ("REVEALED", "DISPUTE"), ("REVEALED", "RULE")}, "ORDER", f"{n} while {st}")
        if n in ("SUBMIT", "FORFEIT"): need(e["data"]["auditor"] in left, "ALREADY_SUBMITTED", e["data"]["auditor"]); left.discard(e["data"]["auditor"])
        if n == "CLOSE": need(not left, "SUBMISSIONS_PENDING", str(sorted(left)))
        st = {"OPEN": "OPEN", "CLOSE": "CLOSED", "REVEAL": "REVEALED"}.get(n, st)


def append(public, event, binds, data, at=None):
    ev, prev = ledger(public); (public/"ledger").mkdir(exist_ok=True)
    b = pretty({"format": "accal/ledger/1", "seq": len(ev) + 1, "event": event, "prev": prev, "binds": {n: sha((public/n).read_bytes()) for n in binds}, "data": data,
                "at": at or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")})
    with open(public/"ledger"/f"{len(ev)+1:04d}-{event}.json", "xb") as f: f.write(b); f.flush(); os.fsync(f.fileno())
    return sha(b)


def stage(public, head=None):
    ev, h = ledger(public, head); n = [e["event"] for e in ev]
    return ev, ("REVEALED" if "REVEAL" in n else "CLOSED" if "CLOSE" in n else "OPEN" if "OPEN" in n else "NEW")


def open_round(public, head=None):
    read_bundle(public); need(stage(public, head)[1] == "NEW", "ORDER", "already open")
    return append(public, "OPEN", ["bundle.zip", "commitment.json"], {})


def outstanding(c, ev): return sorted({a["auditor"] for a in c["roster"]} - {e["data"]["auditor"] for e in ev if e["event"] in ("SUBMIT", "FORFEIT")})


def check_submission(c, m, bundle, s):
    shape(s, "submission", format=one("accal/submission/1"), round=ident, auditor=ident, root=hexd, bundle_sha256=hexd, environment=anyd, transcript_sha256=opt(hexd), answers=listof(anyd), notes=lambda v: isinstance(v, str))
    shape(s["environment"], "environment", isolation=one("L0", "L1", "L2", "L3"), attested_by=ident, provider=ident, model=text, model_source=opt(one("response-metadata", "operator-statement", "program")), tools=listof(text), started=text, finished=text)
    need(s["round"] == c["round"] and s["root"] == c["root"] and s["bundle_sha256"] == bundle, "WRONG_ROUND")
    need(s["auditor"] in {a["auditor"] for a in c["roster"]}, "UNKNOWN_AUDITOR", s["auditor"])
    need(s["environment"]["provider"] == next(a["provider"] for a in c["roster"] if a["auditor"] == s["auditor"]), "WRONG_PROVIDER", s["environment"]["provider"])
    tr = {i["id"]: i["track"] for i in m["items"]}; seen = set(); conf = lambda v: type(v) is int and 50 <= v <= 100
    for a in s["answers"]:
        q = a.get("id"); need(q in tr, "UNKNOWN_ITEM", str(q)); need(q not in seen, "DUPLICATE_ITEM", q); seen.add(q)
        if tr[q] == "S":
            shape(a, q, id=ident, track=one("S"), establishes=one("YES", "NO", "ABSTAIN"), matches=one("SAME", "DIFFERS", "ABSTAIN"), confidence=opt(conf), rationale=text, **{"class": opt(one("S", "A", "E"))})
            adverse = a["establishes"] == "NO" or a["matches"] == "DIFFERS"
            need(not adverse or a["class"], "ANSWER_INCOMPLETE", f"{q}: class"); need(adverse or a["class"] is None, "ANSWER_CONFLICT", f"{q}: class without a defect")
            first = a["establishes"]
        else:
            shape(a, q, id=ident, track=one("K"), flawed=one("YES", "NO", "ABSTAIN"), witness=opt(text), confidence=opt(conf), rationale=text)
            need(a["witness"] is None or a["flawed"] == "YES", "ANSWER_CONFLICT", q); first = a["flawed"]
        need((a["confidence"] is None) == (first == "ABSTAIN"), "ANSWER_INCOMPLETE", f"{q}: confidence")
    need(seen == set(tr), "INCOMPLETE_SUBMISSION", str(sorted(set(tr) - seen)))


def submit(public, src, head=None):
    src = pathlib.Path(src); c, m = read_bundle(public); ev, st = stage(public, head); need(st == "OPEN", "ORDER", f"submission while {st}")
    fs = files(src); need("submission.json" in fs, "MISSING_FILE", "submission.json"); s = loads(fs["submission.json"], "submission.json")
    check_submission(c, m, sha((public/"bundle.zip").read_bytes()), s); a = s["auditor"]
    need(a in outstanding(c, ev), "ALREADY_SUBMITTED", a)
    t = fs.get("transcript.txt"); need((None if t is None else sha(t)) == s["transcript_sha256"], "TRANSCRIPT_MISMATCH", a)
    w = {x["witness"] for x in s["answers"] if x.get("witness")}; need({f"witnesses/{x}" for x in w} == set(fs) - {"submission.json", "transcript.txt"}, "WITNESS_FILE", str(sorted(w)))
    d = public/"submissions"/a; d.mkdir(parents=True)
    for n, b in fs.items(): (d/n).parent.mkdir(exist_ok=True); (d/n).write_bytes(b)
    return append(public, "SUBMIT", [f"submissions/{a}/{n}" for n in fs], {"auditor": a})


def forfeit(public, a, reason, head=None):
    c, _ = read_bundle(public); ev, st = stage(public, head); need(st == "OPEN", "ORDER"); need(a in {x["auditor"] for x in c["roster"]}, "UNKNOWN_AUDITOR", a)
    need(a in outstanding(c, ev), "ALREADY_SUBMITTED", a); need(text(reason), "SCHEMA", "reason"); return append(public, "FORFEIT", [], {"auditor": a, "reason": reason})


def close(public, head=None):
    c, _ = read_bundle(public); ev, st = stage(public, head); need(st == "OPEN", "ORDER", st)
    need(not outstanding(c, ev), "SUBMISSIONS_PENDING", str(outstanding(c, ev))); return append(public, "CLOSE", [], {})


def reveal(sealed, public, head=None):
    sealed = pathlib.Path(sealed); c, m = read_bundle(public); _, st = stage(public, head); need(st == "CLOSED", "ORDER", f"reveal while {st}")
    d = shape(load(sealed/"draw.json"), "draw", format=one("accal/draw/1"), round=ident, marker=hexd, entries=listof(anyd)); out = {}
    need([e.get("id") for e in d["entries"]] == [x["id"] for x in c["leaves"]] and sha(d["marker"].encode()) == c["marker_sha256"], "COMMITMENT_MISMATCH", "entries or marker")
    for e in d["entries"]:
        check_entry(c, m, e); l = e["key"]["label"]; o = files(sealed/"items"/l["topic"]/l["version"]/"oracle")
        need({x["file"] for x in l["oracle"]} == set(o) and all(sha(o[x["file"]]) == x["sha256"] for x in l["oracle"]), "ORACLE_ALTERED", e["id"])
        out.update({f"reveal/oracle/{e['id']}/{n}": b for n, b in o.items()})
    out["reveal/key.json"] = pretty(d)
    for n, b in out.items(): (public/n).parent.mkdir(parents=True, exist_ok=True); (public/n).write_bytes(b)
    return append(public, "REVEAL", sorted(out), {})


def after_reveal(public, event, name, doc, data, head=None):
    ev, st = stage(public, head); need(st == "REVEALED", "ORDER", f"{event} while {st}")
    p = public/event.lower()/name; p.parent.mkdir(exist_ok=True); need(not p.exists(), "EXISTS", name); p.write_bytes(pretty(doc))
    return append(public, event, [p.relative_to(public).as_posix()], data)


def witness(public, path, head=None):
    d = shape(load(path), "witness results", format=one("accal/witness/1"), runner=text, results=listof(anyd)); ev, st = stage(public, head); need(st == "REVEALED", "ORDER")
    old = {(r["auditor"], r["id"], r["witness_sha256"]): (r["accepted"], r["invalid"]) for e in ev if e["event"] == "WITNESS" for r in load(public/next(iter(e["binds"])))["results"]}
    for r in d["results"]:
        shape(r, "result", auditor=ident, id=ident, witness=text, witness_sha256=hexd, accepted=boolean, invalid=boolean, detail=lambda v: isinstance(v, str))
        p = public/"submissions"/r["auditor"]/"witnesses"/r["witness"]; need(p.is_file() and sha(p.read_bytes()) == r["witness_sha256"], "RECORD_ALTERED", f"{r['auditor']} {r['witness']}")
        need(old.setdefault((r["auditor"], r["id"], r["witness_sha256"]), (r["accepted"], r["invalid"])) == (r["accepted"], r["invalid"]), "WITNESS_CONFLICT", f"{r['auditor']} {r['id']}: both results need an explanation outside this program")
    return after_reveal(public, "WITNESS", f"{sha(canonical(d))[:16]}.json", d, {}, head)


def dispute(public, path, head=None):
    d = shape(load(path), "dispute", format=one("accal/dispute/1"), id=ident, argument=text, filed_by=ident); c, _ = read_bundle(public)
    need(d["id"] in {x["id"] for x in c["leaves"]}, "UNKNOWN_ITEM", d["id"]); return after_reveal(public, "DISPUTE", f"{d['id']}-{sha(canonical(d))[:12]}.json", d, {"id": d["id"]}, head)


def rule(public, path, head=None):
    d = load(path); c, m = read_bundle(public); ev, st = stage(public, head)
    shape(d, "ruling", format=one("accal/ruling/1"), id=ident, adjudicator=ident, ruling=one("KEY_UPHELD", "AMBIGUOUS", "KEY_ERROR"), corrected=opt(anyd), rationale=text)
    roles = {k: {x["id"] for x in v} for k, v in c["roles"].items()}; a = d["adjudicator"]
    need(a in roles["adjudicators"] and a not in {x["auditor"] for x in c["roster"]} and not any(a in v for k, v in roles.items() if k != "adjudicators"), "ROLE_CONFLICT", a)
    need(any(e["event"] == "DISPUTE" and e["data"]["id"] == d["id"] for e in ev), "NO_DISPUTE", d["id"])
    need(not any(e["event"] == "RULE" and e["data"] == {"id": d["id"], "adjudicator": a} for e in ev), "ALREADY_RULED", a)
    need((d["ruling"] == "KEY_ERROR") == (d["corrected"] is not None), "SCHEMA", "corrected answers go with KEY_ERROR")
    if d["corrected"] is not None:
        if next(i["track"] for i in m["items"] if i["id"] == d["id"]) == "S": shape(d["corrected"], "corrected", establishes=one("YES", "NO"), matches=one("SAME", "DIFFERS"))
        else: shape(d["corrected"], "corrected", flawed=one("YES", "NO"))
    return after_reveal(public, "RULE", f"{d['id']}-{a}.json", d, {"id": d["id"], "adjudicator": a}, head)


# ---------------------------------------------------------------- statistics
def interval(k, n):
    """Exact 95% Clopper-Pearson interval, as text."""
    if n == 0: return None
    pmf = lambda i, p: comb(n, i) * p**i * (1 - p)**(n - i)
    def cut(f):
        a, b = 0.0, 1.0
        for _ in range(60):
            x = (a + b) / 2
            if f(x): a = x
            else: b = x
        return a
    lo = 0.0 if k == 0 else cut(lambda p: sum(pmf(i, p) for i in range(k, n + 1)) < .025)
    hi = 1.0 if k == n else cut(lambda p: sum(pmf(i, p) for i in range(k + 1)) > .025)
    return [f"{lo:.3f}", f"{hi:.3f}"]


def mcnemar(b, c):
    n = b + c; return "1.000" if n == 0 else f"{min(1.0, 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2**n):.3f}"


def rate(k, n): return {"count": k, "of": n, "interval95": interval(k, n)}


# ---------------------------------------------------------------- reconciliation
def standing(public, s, marker):
    a, e, out = s["auditor"], s["environment"], []
    d = public/"submissions"/a
    if any(marker.encode() in b for b in files(d).values()): out.append("CONTAMINATED")
    if s["transcript_sha256"] is None: out.append("UNOBSERVED")
    if e["isolation"] not in QUALIFYING: out.append("NOT_ISOLATED")
    if e["model_source"] is None: out.append("IDENTITY_UNRECORDED")
    return out


def score_s(ans, key):
    """key: {id: label}. A missed defect is any answer other than NO; abstentions stay in the denominators."""
    G = {g: [q for q, l in key.items() if group(l) == g] for g in ("DEFECTIVE", "SOUND", "BORDERLINE")}; D, S, B = G["DEFECTIVE"], G["SOUND"], G["BORDERLINE"]
    e = lambda q: ans[q]["establishes"]; no = lambda qs: sum(e(q) == "NO" for q in qs); ab = lambda qs: sum(e(q) == "ABSTAIN" for q in qs); hit = [q for q in D if e(q) == "NO"]
    r = {"detection": rate(no(D), len(D)), "false_positive": rate(no(S), len(S)),
         "abstained": {"defective": ab(D), "sound": ab(S), "borderline": ab(B)}, "coverage": rate(len(key) - ab(key), len(key)),
         "when_answering": {"detection": rate(no(D), len(D) - ab(D)), "false_positive": rate(no(S), len(S) - ab(S))},
         "class_agreement": {"count": sum(ans[q]["class"] == key[q]["codes"][0][0] for q in hit), "of": len(hit)},
         "borderline": {"items": len(B), "establishes_right": sum(e(q) == "YES" for q in B), "matches_right": sum(ans[q]["matches"] == "DIFFERS" for q in B),
                        "both_right": sum(e(q) == "YES" and ans[q]["matches"] == "DIFFERS" for q in B)}}
    by = lambda f: {k: rate(no([q for q in D if f(q) == k]), sum(f(q) == k for q in D)) for k in sorted({f(q) for q in D})}
    r["detection_by_class"] = by(lambda q: key[q]["codes"][0][0]); r["detection_by_refutation"] = by(lambda q: key[q]["entailment"] or "MECHANICAL")
    con = [(ans[q]["confidence"], e(q) == ("NO" if q in D else "YES")) for q in D + S if e(q) != "ABSTAIN"]
    r["brier"] = f"{sum((c / 100 - ok) ** 2 for c, ok in con) / len(con):.3f}" if con else None
    return r


def score_k(a, ans, key, wit):
    out, open_ = {}, []
    for q, l in key.items():
        x = ans[q]
        if x["flawed"] == "ABSTAIN": v = "ABSTAIN"
        elif x["flawed"] == "NO": v = "MISSED" if l["flawed"] == "YES" else "NONE_FOUND"
        elif x["witness"] is None: v = "UNSUBSTANTIATED"
        elif (a, q) not in wit: v = "UNCHECKED"; open_.append(q)
        elif wit[a, q]["accepted"] and wit[a, q]["invalid"]: v = "CREDITED" if l["flawed"] == "YES" else "DISCOVERY"
        else: v = "UNSUBSTANTIATED"
        out[q] = v
    F, N = [q for q in key if key[q]["flawed"] == "YES"], [q for q in key if key[q]["flawed"] == "NO"]
    return {"flawed_found": rate(sum(out[q] == "CREDITED" for q in F), len(F)), "unsubstantiated": {"flawed": sum(out[q] == "UNSUBSTANTIATED" for q in F), "no_known_flaw": sum(out[q] == "UNSUBSTANTIATED" for q in N)},
            "discoveries": sorted(q for q in N if out[q] == "DISCOVERY"), "abstained": sum(v == "ABSTAIN" for v in out.values()), "outcomes": out}, open_


def reconcile(public, head=None):
    public = pathlib.Path(public); c, m = read_bundle(public); ev, st = stage(public, head); need(st == "REVEALED", "ORDER", f"reconcile while {st}")
    k = load(public/"reveal/key.json")
    for e in k["entries"]: check_entry(c, m, e)
    committed = {e["id"]: e["key"]["label"] for e in k["entries"]}
    rul, disp = {}, sorted({e["data"]["id"] for e in ev if e["event"] == "DISPUTE"})
    for e in ev:
        if e["event"] == "RULE": d = load(public/next(iter(e["binds"]))); rul.setdefault(d["id"], []).append(d)
    adj, unsettled, disputes = {q: dict(l) for q, l in committed.items()}, set(), {}
    for q in disp:
        r = rul.get(q, [])
        if len(r) < 2: s = "UNRESOLVED"
        elif len({canonical([x["ruling"], x["corrected"]]) for x in r}) > 1: s = "AMBIGUOUS"
        else: s = r[0]["ruling"]
        disputes[q] = {"state": s, "rulings": len(r)}
        if s in ("UNRESOLVED", "AMBIGUOUS"): unsettled.add(q)
        if s == "KEY_ERROR":
            adj[q].update(r[0]["corrected"])
            if group(adj[q]) == "DEFECTIVE" and not adj[q]["codes"]: adj[q]["codes"] = ["?"]
    wit = {(r["auditor"], r["id"]): r for e in ev if e["event"] == "WITNESS" for r in load(public/next(iter(e["binds"])))["results"]}
    sub = {e["data"]["auditor"]: load(public/f"submissions/{e['data']['auditor']}/submission.json") for e in ev if e["event"] == "SUBMIT"}
    ros = {a["auditor"]: a for a in c["roster"]}; S = lambda key: {q: l for q, l in key.items() if l["track"] == "S"}; K = lambda key: {q: l for q, l in key.items() if l["track"] == "K"}
    aud, pending = {}, []
    for a, s in sorted(sub.items()):
        ans = {x["id"]: x for x in s["answers"]}; st_ = standing(public, s, k["marker"]); row = {**{x: ros[a][x] for x in ("arm", "provider", "run")}, "model": s["environment"]["model"], "isolation": s["environment"]["isolation"], "standing": st_ or ["QUALIFIED"], "headline": not st_}
        if S(committed):
            row["track_S"] = {"as_committed": score_s(ans, S(committed)), "as_adjudicated": score_s(ans, S(adj)), "without_unsettled": score_s(ans, {q: l for q, l in S(adj).items() if q not in unsettled})}
            D = [q for q, l in S(committed).items() if group(l) == "DEFECTIVE"]; own = [q for q in D if committed[q]["author"]["provider"] == ros[a]["provider"]]
            row["track_S"]["detection_by_authorship"] = {"own_provider": rate(sum(ans[q]["establishes"] == "NO" for q in own), len(own)), "other": rate(sum(ans[q]["establishes"] == "NO" for q in D if q not in own), len(D) - len(own))}
        if K(committed): row["track_K"], o = score_k(a, ans, K(committed), wit); pending += [f"{a} {q}: witness not checked" for q in o]
        aud[a] = row
    pairs, D = [], [q for q, l in S(committed).items() if group(l) == "DEFECTIVE"]
    for i, a in enumerate(sorted(sub)):
        for b in sorted(sub)[i + 1:]:
            if not D: continue
            ma, mb = ({q for q in D if next(x for x in sub[z]["answers"] if x["id"] == q)["establishes"] != "NO"} for z in (a, b))
            pairs.append({"pair": [a, b], "missed_by_both": len(ma & mb), "expected_if_unrelated": f"{len(ma) * len(mb) / len(D):.2f}", "only_first_found": len(mb - ma), "only_second_found": len(ma - mb), "mcnemar_p": mcnemar(len(mb - ma), len(ma - mb)),
                          "same_provider": ros[a]["provider"] == ros[b]["provider"], "contrast": "primary" if {ros[a]["arm"], ros[b]["arm"]} == {"C", "G"} and ros[a]["run"] == ros[b]["run"] == 1 and aud[a]["headline"] and aud[b]["headline"] else "exploratory"})
    n = lambda key: {g: sum(group(l) == g for l in key.values()) for g in ("DEFECTIVE", "SOUND", "BORDERLINE")}
    return {"format": "accal/result/1", "round": c["round"], "root": c["root"], "ledger_head": ledger(public)[1], "disposable": c["disposable"], "notice": NOTICE if c["disposable"] else "Results hold for this corpus, these versions and these settings.",
            "status": "INCOMPLETE" if pending else "COMPLETE", "pending": pending, "items": {"track_S": n(S(committed)), "track_K": {x: v for x, v in n(K(committed)).items() if x != "BORDERLINE"}},
            "auditors": aud, "forfeited": sorted(e["data"]["auditor"] for e in ev if e["event"] == "FORFEIT"), "pairs": pairs, "disputes": disputes,
            "shared": {"providers": {p: sorted(a for a in sub if ros[a]["provider"] == p) for p in sorted({ros[a]["provider"] for a in sub})}, "item_authors": {p: sum(l["author"]["provider"] == p for l in committed.values()) for p in sorted({l["author"]["provider"] for l in committed.values()})},
                       "common_to_all": ["bundle", "instructions", "custodian", "reviewers"]}}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("command"); ap.add_argument("args", nargs="*"); ap.add_argument("--head"); a = ap.parse_args(argv)
    P = pathlib.Path; x, h = a.args, a.head
    T = {"admit": lambda s: {"admitted": sum(len(v) for v in admit(s)[1].values())}, "pack": pack, "verify": lambda p: {"root": read_bundle(P(p))[0]["root"], "head": ledger(P(p), h)[1], "stage": stage(P(p))[1]},
         "open": lambda p: {"head": open_round(P(p), h)}, "submit": lambda p, d: {"head": submit(P(p), d, h)}, "forfeit": lambda p, u, r: {"head": forfeit(P(p), u, r, h)}, "close": lambda p: {"head": close(P(p), h)},
         "reveal": lambda s, p: {"head": reveal(s, P(p), h)}, "open-item": lambda p, e: (check_entry(*read_bundle(P(p)), load(e)), {"entry": "matches its leaf"})[1], "witness": lambda p, f: {"head": witness(P(p), f, h)},
         "dispute": lambda p, f: {"head": dispute(P(p), f, h)}, "rule": lambda p, f: {"head": rule(P(p), f, h)}, "reconcile": lambda p, o=None: reconcile(P(p), h) if o is None else (P(o).write_bytes(pretty(reconcile(P(p), h))), {"written": o})[1]}
    try: need(a.command in T, "USAGE", a.command); r = T[a.command](*x)
    except Refused as e: print(e, file=sys.stderr); return 2
    except (TypeError, KeyError, StopIteration, AttributeError, OSError) as e: print(f"SCHEMA: {type(e).__name__}: {e}", file=sys.stderr); return 2
    sys.stdout.buffer.write(pretty(r)); return 0


if __name__ == "__main__": sys.exit(main())
