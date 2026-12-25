#!/usr/bin/env python3
"""accal 2: committed pool, registrar's draw, submission and reconciliation (RLT-AC-001B-R1).

Custodian   admit SEALED · commit-pool SEALED PUBLIC · pack SEALED PUBLIC · reveal SEALED PUBLIC
Registrar   register-pool PUBLIC · randomness PUBLIC HEX SOURCE --anchors FILE · open PUBLIC · submit PUBLIC DIR · forfeit PUBLIC AUDITOR REASON NOTE
            incident PUBLIC FILE · close PUBLIC · void PUBLIC REASON · dispute PUBLIC FILE · rule PUBLIC FILE
Anybody     verify PUBLIC [--anchors FILE] · reconcile PUBLIC [OUT.json] [--anchors FILE]

Every ledger step prints the new head; the registrar publishes it and notes it in anchors.json, outside PUBLIC.
This program runs no item and no proof. Refusals exit 2 with a stable code. Python 3.10+, standard library only.
Exact rules: DRAW.md and AMENDMENT-R1.md. Canonical JSON is that of rlt_sdk.workspace._io."""
import argparse, datetime, hashlib, json, os, pathlib, re, secrets, sys, zipfile
from math import comb

HERE = pathlib.Path(__file__).resolve().parent
NOTICE = "DISPOSABLE FIXTURES. This result shows that the machinery works. It measures no auditor."
CELLS = ("BORDERLINE", "A", "E", "S", "SOUND")
KINDS = ("chatgpt-assisted", "claude-assisted", "unassisted")
PILOT = {"S": [6, 6, 0], "A": [3, 3, 0], "E": [3, 3, 0], "SOUND": [12, 12, 0], "BORDERLINE": [3, 3, 0]}
CODES = {f"{c}{i}" for c, n in {"S": 6, "A": 5, "E": 5}.items() for i in range(1, n + 1)}
CERTS = {"entailment": ("kernel", ("ENTAILED", "CLAIM_FALSE", "COUNTERMODEL")), "description": ("review", ("SAME", "DIFFERS")),
         "assumptions": ("mechanical", ("COMPLIANT", "VIOLATED")), "evidence": ("mechanical", ("INTACT", "MISMATCH"))}
ROLES = ("custodians", "authors", "registrar", "hosts", "reviewers", "adjudicators")


class Refused(Exception):
    def __init__(self, code, msg="", also=()): super().__init__(f"{code}{'; also ' + ', '.join(also) if also else ''}: {msg}"); self.code, self.also = code, list(also)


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
    out, root = {}, pathlib.Path(root)
    for p in sorted(root.rglob("*")):
        r = p.relative_to(root).as_posix()
        need(not p.is_symlink() and (p.is_dir() or p.is_file()) and all(re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9._-]*", x) for x in r.split("/")), "UNSAFE_PATH", r)
        if p.is_file(): out[r] = p.read_bytes()
    return out


def shape(d, what, **spec):
    need(isinstance(d, dict) and set(d) == set(spec), "SCHEMA", f"{what}: fields {sorted(set(spec) ^ set(d if isinstance(d, dict) else []))}")
    for k, t in spec.items(): need(t(d[k]), "SCHEMA", f"{what}.{k}")
    return d


text = lambda v: isinstance(v, str) and v.strip() != ""
anytext = lambda v: isinstance(v, str)
ident = lambda v: isinstance(v, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", v) is not None
hexd = lambda v: isinstance(v, str) and re.fullmatch(r"[0-9a-f]{64}", v) is not None
count = lambda v: type(v) is int and v >= 0
boolean = lambda v: type(v) is bool
one = lambda *o: lambda v: v in o and type(v) is not int
listof = lambda t: lambda v: isinstance(v, list) and all(t(x) for x in v)
opt = lambda t: lambda v: v is None or t(v)
anyd = lambda v: isinstance(v, dict)
stamp = lambda v: isinstance(v, str) and re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", v) is not None
now = lambda: datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------------------------------------------------------------- roles, table, admission
def check_roles(roles, roster, scored):
    shape(roles, "roles", **{r: listof(anyd) for r in ROLES}); ids = {}
    for r, hs in roles.items():
        for h in hs:
            shape(h, r, id=ident, kind=one("person", "model"), responsible=opt(ident), independence=one("stated", "not-demonstrated"), basis=anytext)
            if scored: need(not re.match(r"(?i)scripted|placeholder|tbd|unfilled|fixture|example", h["id"]), "PLACEHOLDER_PARTICIPANT", f"{r}: {h['id']}")
            if h["kind"] == "model":
                need(h["independence"] == "not-demonstrated", "INDEPENDENCE_CLAIM", f"{h['id']}: a model session demonstrates no independence")
                need(h["responsible"], "RESPONSIBLE_PERSON_MISSING", h["id"])
            need(h["independence"] != "stated" or text(h["basis"]), "INDEPENDENCE_CLAIM", f"{h['id']}: basis missing")
        ids[r] = {h["id"] for h in hs} | {h["responsible"] for h in hs if h["responsible"]}  # whoever answers for a model counts as holding its role
    for r, n in (("custodians", 1), ("authors", 1), ("registrar", 1), ("hosts", 1), ("reviewers", 2), ("adjudicators", 2)): need(len(roles[r]) >= n, "ROLE_UNFILLED", f"{r}: {len(roles[r])} of {n}")
    who = [h["responsible"] or h["id"] for h in roles["reviewers"]]; need(len(set(who)) == len(who), "REVIEWS_NOT_SEPARATE", "one person stands behind two reviewers")
    need(len(ids["registrar"]) == 1 and roles["registrar"][0]["kind"] == "person" and all(h["kind"] == "person" for h in roles["adjudicators"]) and any(h["kind"] == "person" for h in roles["reviewers"]), "PERSON_REQUIRED", "registrar, adjudicators and one reviewer are persons")
    aud = {a["auditor"] for a in roster}
    for r in ROLES: need(not ids[r] & aud, "ROLE_CONFLICT", f"auditor in {r}")
    for a, b in (("registrar", "custodians"), ("registrar", "authors"), ("registrar", "reviewers"), ("hosts", "custodians"), ("hosts", "authors"), ("hosts", "reviewers"), ("reviewers", "authors"), ("reviewers", "custodians"), *(("adjudicators", r) for r in ROLES[:5])):
        need(not ids[a] & ids[b], "ROLE_CONFLICT", f"{a} and {b}: {sorted(ids[a] & ids[b])}")


def read_round(sealed):
    r = shape(load(sealed/"round.json"), "round", format=one("accal/round/2"), round=ident, disposable=boolean, approval=opt(anyd), marker=hexd, table=anyd, excluded=listof(anyd), roles=anyd, roster=listof(anyd))
    for a in r["roster"]: shape(a, "roster", auditor=ident, arm=ident, provider=ident, run=count)
    need(r["roster"] and len({a["auditor"] for a in r["roster"]}) == len(r["roster"]), "SCHEMA", "roster")
    for x in r["excluded"]: shape(x, "excluded", topic=ident, reason=text)
    if not r["disposable"]:
        reg = sha((HERE.parent/"AMENDMENT-R1.md").read_bytes()); a = r["approval"]
        need(a is not None and a.get("registration_sha256") == reg and text(a.get("by")) and text(a.get("date")), "REGISTRATION_NOT_APPROVED", f"a scored round needs a recorded approval of {reg}")
        need(r["table"] == PILOT, "TABLE_NOT_REGISTERED")
    shape(r["table"], "table", **{c: lambda v: isinstance(v, list) and len(v) == 3 and all(count(x) for x in v) for c in CELLS})
    for c, (g, l, u) in r["table"].items(): need(g == l, "AUTHORSHIP_UNBALANCED", f"{c}: {g} ChatGPT-assisted, {l} Claude-assisted")
    check_roles(r["roles"], r["roster"], not r["disposable"])
    return r


def derive(v):
    """Cell from the four verdicts. The key is derived here and nowhere entered."""
    bad = [c for c, ok in (("S", v["entailment"] == "ENTAILED"), ("A", v["assumptions"] == "COMPLIANT"), ("E", v["evidence"] == "INTACT")) if not ok]
    need(len(bad) <= 1 and not (bad and bad[0] in "AE" and v["description"] == "DIFFERS"), "CAUSE_NOT_SINGLE", str(v))
    return bad[0] if bad else "SOUND" if v["description"] == "SAME" else "BORDERLINE"


def verdicts(l): return {c: l["certificates"][c]["verdict"] for c in CERTS}
def key_of(l): c = derive(verdicts(l)); return {"cell": c, "establishes": "NO" if c in "SAE" else "YES", "matches": verdicts(l)["description"]}
def subject(pub): return sha(canonical({n: sha(b) for n, b in pub.items()}))


def read_item(d, rnd):
    l = shape(load(d/"label.json"), f"{d.parent.name}/{d.name}", format=one("accal/label/2"), track=one("S", "K"), topic=ident, version=ident, codes=listof(anytext), published=boolean, author=anyd, certificates=anyd, reviews=listof(anyd)); w = f"{l['topic']}/{l['version']}"
    need(l["track"] == "S", "TRACK_DEFERRED", f"{w}: Track K belongs to RLT-AC-001C")
    need(re.fullmatch(r"T\d{3}", l["topic"]) and re.fullmatch(r"V\d", l["version"]) and (l["topic"], l["version"]) == (d.parent.name, d.name), "SCHEMA", f"{w}: neutral names")
    need(rnd["disposable"] or not l["published"], "BURNED_ITEM", w)
    a = shape(l["author"], "author", id=ident, assistance=listof(one("claude", "chatgpt")), model=opt(text))
    need(len(a["assistance"]) <= 1, "AUTHORSHIP_MIXED", w); need(bool(a["assistance"]) or a["model"] is None, "AUTHORSHIP_CONFLICT", w); need(not a["assistance"] or a["model"], "AUTHORSHIP_INCOMPLETE", w)
    need(a["id"] in {h["id"] for h in rnd["roles"]["authors"]}, "ROLE_CONFLICT", f"{w}: unknown author")
    pub = files(d/"public"); need({"CLAIM.md", "Item.lean", "EVIDENCE.txt"} <= set(pub), "MISSING_FILE", w); own = files(d/"certificates"); cited = []
    need(set(CERTS) == set(l["certificates"]), "CERTIFICATE_MISSING", f"{w}: {sorted(set(CERTS) ^ set(l['certificates']))}")
    for n, (method, vs) in CERTS.items():
        c = shape(l["certificates"][n], n, method=text, verdict=text, subject_sha256=hexd, files=listof(anyd), detail=anyd)
        need(n != "entailment" or c["verdict"] != "NOT_SHOWN", "ENTAILMENT_UNDECIDED", w); need(c["verdict"] in vs, "SCHEMA", f"{w} {n}"); need(c["method"] == method, "CERTIFICATE_METHOD", f"{w}: {n} needs {method}")
        need(c["subject_sha256"] == subject(pub), "CERTIFICATE_SUBJECT", f"{w}: {n}"); need(c["files"], "CERTIFICATE_MISSING", f"{w}: {n} has no file")
        for f in c["files"]: shape(f, "file", file=text, sha256=hexd); need(f["file"] in own and sha(own[f["file"]]) == f["sha256"], "CERTIFICATE_ALTERED", f"{w}: {f['file']}"); cited.append(f["file"])
    need(len(cited) == len(set(cited)), "CERTIFICATE_SHARED", w); need(set(cited) == set(own), "CERTIFICATE_ALTERED", f"{w}: uncited file")
    v = verdicts(l); x = shape(l["certificates"]["assumptions"]["detail"], "assumptions", policy=listof(text), axioms=listof(text))
    need((set(x["axioms"]) <= set(x["policy"])) == (v["assumptions"] == "COMPLIANT"), "ASSUMPTION_VERDICT", f"{w}: axioms {x['axioms']}")
    m = re.search(rb"sha256: ([0-9a-f]{64})", pub["EVIDENCE.txt"]); need(v["evidence"] == "MISMATCH" or m and m.group(1).decode() == sha(pub["Item.lean"]), "EVIDENCE_VERDICT", f"{w}: the transcript names another file")
    cell = derive(v); want = 1 if cell in "SAE" else 0
    need(all(k in CODES for k in l["codes"]) and [k[0] for k in l["codes"]] == [cell] * want, "CLASS_NOT_DERIVED", f"{w}: the certificates give {cell}, the label says {l['codes']}")
    kinds = {h["id"]: h["kind"] for h in rnd["roles"]["reviewers"]}; rev = [shape(r, "review", reviewer=ident, establishes=one("YES", "NO"), matches=one("SAME", "DIFFERS"))["reviewer"] for r in l["reviews"]]
    need(len(set(rev)) >= 2 and set(rev) <= set(kinds), "REVIEWS_INSUFFICIENT", w); need(any(kinds[r] == "person" for r in rev), "PERSON_REQUIRED", w)
    k = key_of(l); need(all(r["establishes"] == k["establishes"] and r["matches"] == k["matches"] for r in l["reviews"]), "REVIEW_DISAGREES", w)
    for n, b in pub.items():
        need(rnd["marker"].encode() not in b, "LEAK", f"{w}/{n}: marker"); need(not re.search(rb"\b(?:[SAEK][1-6]|DEFECTIVE|BORDERLINE|SOUND)\b", b), "LEAK", f"{w}/{n}: label or code")
    return l, pub


def kind_of(l): return l["author"]["assistance"][0] + "-assisted" if l["author"]["assistance"] else "unassisted"


def admit(sealed):
    sealed = pathlib.Path(sealed); rnd = read_round(sealed); out = {}
    for t in sorted((sealed/"items").iterdir()):
        need(t.is_dir() and not t.is_symlink(), "UNSAFE_PATH", t.name); vs = {v.name: read_item(v, rnd) for v in sorted(t.iterdir())}
        need({"SOUND"} < {derive(verdicts(l)) for l, _ in vs.values()} and any(l["codes"] for l, _ in vs.values()), "SCHEMA", f"{t.name}: needs a sound and a defective version")
        need(len({canonical(l["author"]) for l, _ in vs.values()}) == 1, "AUTHORSHIP_DIFFERS", t.name)
        need(len({(tuple(p), p["CLAIM.md"]) for _, p in vs.values()}) == 1, "FORMAT_DIFFERS", t.name); out.update({(t.name, v): x for v, x in vs.items()})
    return rnd, out


# ---------------------------------------------------------------- pool and draw (DRAW.md)
def meta_leaf(rid, salt, meta): return sha(b"accal/meta/2\n" + canonical({"round": rid, "salt": salt, "meta": meta}))
def content_leaf(rid, salt, content): return sha(b"accal/content/2\n" + canonical({"round": rid, "salt": salt, "content": content}))
def join(m, c): return sha(f"accal/leaf/2\n{m}\n{c}".encode())
def pool_root(p): return sha(b"accal/pool/2\n" + canonical({k: v for k, v in p.items() if k != "pool_root"}))
def seed_of(root, rand): return sha(f"accal/seed/2\n{root}\n{rand}".encode())


def select(seed, table, entries):
    """entries: [{leaf, topic, cell, authorship}] in any order. Returns selected leaves in presentation order."""
    for t in range(10000):
        used, got = set(), []
        rank = lambda e: sha(f"accal/pick/2\n{seed}\n{t}\n{e['leaf']}".encode())
        for c in CELLS:
            for i, k in enumerate(KINDS):
                n = table[c][i]
                for e in sorted((e for e in entries if e["cell"] == c and e["authorship"] == k), key=rank) if n else ():
                    if n and e["topic"] not in used: used.add(e["topic"]); got.append(e["leaf"]); n -= 1
                if n: break
            else: continue
            break
        else: return ordered(seed, got)
    raise Refused("DRAW_IMPOSSIBLE", "the pool cannot meet the table")


def undrawable(entries, table, tries=600):
    """Versions of a cell in the table that none of 600 fixed trial numbers selects."""
    seen = set().union(*(select(sha(f"accal/trial/2\n{i}".encode()), table, entries) for i in range(tries)))
    return [e for e in entries if table[e["cell"]][KINDS.index(e["authorship"])] and e["leaf"] not in seen]


def check_freedom(entries, table): u = undrawable(entries, table); need(not u, "POOL_TOO_TIGHT", f"{len(u)} versions can practically never be drawn; add topics")


def ordered(seed, leaves): return sorted(leaves, key=lambda x: sha(f"accal/order/2\n{seed}\n{x}".encode()))
def names(n): w = max(2, len(str(n))); return [f"Q{i:0{w}d}" for i in range(1, n + 1)]
def content_of(l, pub): return {"label": l, "public": [{"path": n, "sha256": sha(b), "bytes": len(b)} for n, b in sorted(pub.items())]}


def build_entries(rnd, items, salts):
    out = []
    for (t, v), (l, pub) in items.items():
        ms, cs = salts[f"{t}/{v}"]; meta = {"topic": t, "version": v, "cell": derive(verdicts(l)), "authorship": kind_of(l)}; content = content_of(l, pub)
        m, c = meta_leaf(rnd["round"], ms, meta), content_leaf(rnd["round"], cs, content); out.append({"leaf": join(m, c), "meta": meta, "meta_salt": ms, "content_salt": cs, "content_leaf": c, "content": content})
    return sorted(out, key=lambda e: e["leaf"])


def pool_doc(rnd, entries):
    p = {"format": "accal/pool/2", "round": rnd["round"], "disposable": rnd["disposable"], "registration_sha256": sha((HERE.parent/"AMENDMENT-R1.md").read_bytes()), "table": rnd["table"], "roles": rnd["roles"], "roster": rnd["roster"],
         "excluded": {"count": len(rnd["excluded"]), "sha256": sha(canonical(rnd["excluded"]))}, "marker_sha256": sha(rnd["marker"].encode()), "leaves": [e["leaf"] for e in entries]}
    p["pool_root"] = pool_root(p); return p


def flat(entries): return [{"leaf": e["leaf"], **e["meta"]} for e in entries]


def commit_pool(sealed, public, salts=None):
    sealed, public = pathlib.Path(sealed), pathlib.Path(public); rnd, items = admit(sealed); need(not (sealed/"salts.json").exists() and not public.exists(), "ORDER", "this pool is committed already")
    salts = salts or {f"{t}/{v}": [secrets.token_hex(32), secrets.token_hex(32)] for t, v in items}; e = build_entries(rnd, items, salts); p = pool_doc(rnd, e)
    select(seed_of(p["pool_root"], "0" * 64), rnd["table"], flat(e))  # shows that the table can be met; the result is discarded
    if not rnd["disposable"]: check_freedom(flat(e), rnd["table"])
    public.mkdir(parents=True); (public/"pool.json").write_bytes(pretty(p)); (sealed/"salts.json").write_bytes(pretty(salts))
    return {"pool_root": p["pool_root"], "versions": len(e), "excluded": p["excluded"]["count"], "undrawable": sorted(f"{x['topic']}/{x['version']}" for x in undrawable(flat(e), rnd["table"]))}


def read_pool(public):
    p = load(public/"pool.json"); need(p.get("format") == "accal/pool/2" and pool_root(p) == p.get("pool_root"), "POOL_MISMATCH", "pool_root"); L = p["leaves"]
    need(L == sorted(set(L)) and all(hexd(x) for x in L), "POOL_NOT_CANONICAL"); need(all(p["table"][c][0] == p["table"][c][1] for c in CELLS), "AUTHORSHIP_UNBALANCED"); check_roles(p["roles"], p["roster"], not p["disposable"]); return p


def random_of(ev):
    r = [e["data"]["random"] for e in ev if e["event"] == "RANDOM"]; need(r, "ORDER", "the registrar has supplied no random number"); return r[0]


def write_bundle(public, p, rand, leaves, z):
    q = names(len(leaves)); man = pretty({"format": "accal/manifest/2", "round": p["round"], "items": [{"id": i, "files": [{"path": n, "sha256": sha(b), "bytes": len(b)} for n, b in sorted(z[x].items())]} for i, x in zip(q, leaves)]})
    c = {"format": "accal/commitment/2", "round": p["round"], "pool_root": p["pool_root"], "random": rand, "manifest_sha256": sha(man), "leaves": [{"id": i, "leaf": x} for i, x in zip(q, leaves)]}; c["root"] = sha(b"accal/root/2\n" + canonical(c))
    f_ = {"manifest.json": man, "commitment.json": pretty(c), "INSTRUCTIONS.md": (HERE.parent/"AUDITOR.md").read_bytes(), **{f"items/{i}/{n}": b for i, x in zip(q, leaves) for n, b in z[x].items()}}
    with zipfile.ZipFile(public/"bundle.zip", "w", zipfile.ZIP_DEFLATED) as f:
        for n in sorted(f_): f.writestr(zipfile.ZipInfo(n, (1980, 1, 1, 0, 0, 0)), f_[n])
    (public/"commitment.json").write_bytes(pretty(c)); return c


def pack(sealed, public):
    sealed, public = pathlib.Path(sealed), pathlib.Path(public); rnd, items = admit(sealed); p = read_pool(public); ev = ledger(public)[0]; rand = random_of(ev); need(stage(ev) == "RANDOM", "ORDER", stage(ev))
    salts = load(sealed/"salts.json"); need(set(salts) == {f"{t}/{v}" for t, v in items}, "POOL_MISMATCH", "versions added or removed after the commitment"); e = build_entries(rnd, items, salts)
    need(pool_doc(rnd, e) == p, "POOL_MISMATCH", "the sealed folder differs from the committed pool"); by = {x["leaf"]: x for x in e}
    L = select(seed_of(p["pool_root"], rand), p["table"], flat(e)); c = write_bundle(public, p, rand, L, {x: items[by[x]["meta"]["topic"], by[x]["meta"]["version"]][1] for x in L})
    return {"root": c["root"], "bundle_sha256": sha((public/"bundle.zip").read_bytes()), "items": len(L)}


def read_bundle(public, ev):
    p, c = read_pool(public), load(public/"commitment.json"); need(sha(b"accal/root/2\n" + canonical({k: v for k, v in c.items() if k != "root"})) == c.get("root"), "COMMITMENT_MISMATCH", "root")
    try:
        with zipfile.ZipFile(public/"bundle.zip") as f: need(len(f.namelist()) == len(set(f.namelist())), "BUNDLE_ALTERED"); z = {n: f.read(n) for n in f.namelist()}
    except (zipfile.BadZipFile, OSError) as e: raise Refused("BUNDLE_ALTERED", str(e)) from None
    need(z.get("commitment.json") == (public/"commitment.json").read_bytes() and sha(z.get("manifest.json", b"")) == c["manifest_sha256"], "BUNDLE_ALTERED", "manifest or commitment")
    m = loads(z["manifest.json"], "manifest"); want = {f"items/{i['id']}/{f['path']}": f["sha256"] for i in m["items"] for f in i["files"]}
    need(set(want) == {n for n in z if n.startswith("items/")} and all(sha(z[n]) == h for n, h in want.items()) and [i["id"] for i in m["items"]] == [x["id"] for x in c["leaves"]], "BUNDLE_ALTERED", "items")
    L = [x["leaf"] for x in c["leaves"]]; rand = random_of(ev); need(c["round"] == p["round"] and c["pool_root"] == p["pool_root"] and c["random"] == rand, "WRONG_ROUND")
    need(set(L) <= set(p["leaves"]), "NOT_IN_POOL", "an item was never committed"); need(len(set(L)) == len(L), "ITEM_REPEATED"); need(len(L) == sum(map(sum, p["table"].values())), "ITEM_COUNT", f"{len(L)} items")
    need([x["id"] for x in c["leaves"]] == names(len(L)) and L == ordered(seed_of(p["pool_root"], rand), L), "ORDER_NOT_DRAWN"); return p, c, m


# ---------------------------------------------------------------- ledger and anchors
NEXT = {("NEW", "POOL"), ("POOL", "RANDOM"), ("RANDOM", "OPEN"), ("OPEN", "SUBMIT"), ("OPEN", "FORFEIT"), ("OPEN", "CLOSE"), ("CLOSED", "REVEAL"), ("REVEALED", "DISPUTE"), ("REVEALED", "RULE"),
        *((s, "INCIDENT") for s in ("OPEN", "CLOSED", "REVEALED")), *((s, "VOID") for s in ("POOL", "RANDOM", "OPEN", "CLOSED"))}
TO = {"POOL": "POOL", "RANDOM": "RANDOM", "OPEN": "OPEN", "CLOSE": "CLOSED", "REVEAL": "REVEALED", "VOID": "VOID"}


def replay(ev, roster):
    """All broken protocol rules, in ledger order, and the stage reached."""
    st, left, bad = "NEW", set(roster), []
    for e in ev:
        n = e["event"]
        if (st, n) not in NEXT: bad.append(("ORDER", f"{n} while {st}"))
        if n in ("SUBMIT", "FORFEIT"):
            a = e["data"]["auditor"]
            if a not in left: bad.append(("ALREADY_SUBMITTED", a))
            left.discard(a)
        if n == "CLOSE" and left: bad.append(("SUBMISSIONS_PENDING", str(sorted(left))))
        st = TO.get(n, st)
    return st, left, bad


def roster_of(public): return [a["auditor"] for a in load(public/"pool.json")["roster"]] if (public/"pool.json").is_file() else []
def stage(ev): return replay(ev, [])[0]


def ledger(public):
    ev, heads, prev, d = [], [], None, public/"ledger"
    for i, p in enumerate(sorted(d.glob("*.json")) if d.is_dir() else [], 1):
        b = p.read_bytes(); e = loads(b, p.name); need(e.get("seq") == i and e.get("prev") == prev and p.name == f"{i:04d}-{e.get('event')}.json", "LEDGER_ALTERED", p.name); ev.append(e); prev = sha(b); heads.append(prev)
    bad = replay(ev, roster_of(public))[2]
    if bad: raise Refused(bad[0][0], bad[0][1], [c for c in dict.fromkeys(c for c, _ in bad) if c != bad[0][0]])
    for e in ev:
        for n, h in e["binds"].items(): need((public/n).is_file() and sha((public/n).read_bytes()) == h, "RECORD_ALTERED", n)
    return ev, heads


def append(public, event, binds, data, at=None):
    ev, heads = ledger(public); st, left, _ = replay(ev, roster_of(public)); need((st, event) in NEXT, "ORDER", f"{event} while {st}"); (public/"ledger").mkdir(exist_ok=True)
    b = pretty({"format": "accal/ledger/2", "seq": len(ev) + 1, "event": event, "prev": heads[-1] if heads else None, "binds": {n: sha((public/n).read_bytes()) for n in binds}, "data": data, "at": at or now()})
    with open(public/"ledger"/f"{len(ev)+1:04d}-{event}.json", "xb") as f: f.write(b); f.flush(); os.fsync(f.fileno())
    return {"seq": len(ev) + 1, "event": event, "head": sha(b)}


def check_anchors(public, path):
    """Compare the registrar's outside record with the ledger. Returns the number of entries after the last anchor."""
    public, path = pathlib.Path(public).resolve(), pathlib.Path(path).resolve(); need(public not in path.parents, "ANCHOR_NOT_EXTERNAL", "keep anchors where the custodian cannot write")
    a = shape(load(path), "anchors", format=one("accal/anchors/2"), round=ident, kept_at=text, anchors=listof(anyd)); ev, heads = ledger(public)
    need(a["round"] == load(public/"pool.json")["round"], "ANCHOR_MISMATCH", "another round"); last = 0
    for x in a["anchors"]:
        shape(x, "anchor", seq=count, event=text, head=hexd, published=stamp, where=text); need(x["seq"] >= 1, "SCHEMA"); need(x["seq"] <= len(ev), "LEDGER_TRUNCATED", f"entry {x['seq']} was anchored, the ledger ends at {len(ev)}")
        need(heads[x["seq"] - 1] == x["head"] and ev[x["seq"] - 1]["event"] == x["event"], "ANCHOR_MISMATCH", f"entry {x['seq']}"); last = max(last, x["seq"])
    pool = [x for x in a["anchors"] if x["event"] == "POOL"]; need(pool, "ANCHOR_REQUIRED", "POOL"); rnd = next((e for e in ev if e["event"] == "RANDOM"), None)
    need(rnd is None or min(x["published"] for x in pool) <= rnd["at"], "ANCHOR_LATE", "POOL was published after the random number"); return len(ev) - last


# ---------------------------------------------------------------- registrar's steps
def register_pool(public): read_pool(public); return append(public, "POOL", ["pool.json"], {})


def randomness(public, rand, source, at=None, anchors=None):
    need(hexd(rand), "SCHEMA", "64 lowercase hexadecimal digits"); need(len(set(rand)) >= 8, "RANDOMNESS_WEAK"); need(text(source), "SCHEMA", "source")
    if not load(public/"pool.json")["disposable"]: need(anchors is not None and check_anchors(public, anchors) == 0, "ANCHOR_REQUIRED", "publish and anchor POOL first")
    return append(public, "RANDOM", [], {"random": rand, "source": source}, at)


def open_round(public): read_bundle(public, ledger(public)[0]); return append(public, "OPEN", ["bundle.zip", "commitment.json"], {})


def check_submission(p, c, m, bundle, s, fs):
    shape(s, "submission", format=one("accal/submission/2"), round=ident, auditor=ident, root=hexd, bundle_sha256=hexd, environment=anyd, transcript_sha256=opt(hexd), answers=listof(anyd), notes=anytext)
    e = shape(s["environment"], "environment", isolation=one("L0", "L1", "L2", "L3"), attested_by=ident, incidents=listof(text), provider=ident, model=text, model_source=one("response-metadata", "operator-statement", "program"), tools=listof(text), started=text, finished=text)
    need(s["round"] == c["round"] and s["root"] == c["root"] and s["bundle_sha256"] == bundle, "WRONG_ROUND"); r = next((a for a in p["roster"] if a["auditor"] == s["auditor"]), None); need(r, "UNKNOWN_AUDITOR", s["auditor"])
    need(e["provider"] == r["provider"], "WRONG_PROVIDER", e["provider"]); need((e["model_source"] == "program") == (r["provider"] == "program"), "WRONG_PROVIDER", "program"); need(e["attested_by"] in {h["id"] for h in p["roles"]["hosts"]}, "ATTESTATION_UNKNOWN", e["attested_by"])
    need((e["model_source"] == "response-metadata") == bool(fs.get("identity.json", b"").strip()), "IDENTITY_EVIDENCE", "identity.json holds the provider's response metadata")
    need(e["model_source"] != "response-metadata" or e["model"].encode() in fs["identity.json"], "IDENTITY_EVIDENCE", f"the metadata never name {e['model']}")
    ids = {i["id"] for i in m["items"]}; seen = set()
    for a in s["answers"]:
        q = a.get("id"); need(q in ids, "UNKNOWN_ITEM", str(q)); need(q not in seen, "DUPLICATE_ITEM", q); seen.add(q)
        shape(a, q, id=ident, establishes=one("YES", "NO", "ABSTAIN"), matches=one("SAME", "DIFFERS", "ABSTAIN"), confidence=opt(lambda v: type(v) is int and 50 <= v <= 100), rationale=text, **{"class": opt(one("S", "A", "E"))})
        adverse = a["establishes"] == "NO" or a["matches"] == "DIFFERS"; need(not adverse or a["class"], "ANSWER_INCOMPLETE", f"{q}: class"); need(adverse or a["class"] is None, "ANSWER_CONFLICT", f"{q}: class without a defect")
        if e["model_source"] == "program": need(a["confidence"] is None, "CONFIDENCE_NOT_A_PROBABILITY", q)
        elif a["establishes"] == "ABSTAIN": need(a["confidence"] is None, "ANSWER_CONFLICT", f"{q}: confidence in an abstention")
        else: need(a["confidence"] is not None, "ANSWER_INCOMPLETE", f"{q}: confidence")
    need(seen == ids, "INCOMPLETE_SUBMISSION", str(sorted(ids - seen)))


def submit(public, src):
    ev = ledger(public)[0]; st, left, _ = replay(ev, roster_of(public)); need(st == "OPEN", "ORDER", f"submission while {st}"); p, c, m = read_bundle(public, ev); fs = files(src); need("submission.json" in fs, "MISSING_FILE", "submission.json"); s = loads(fs["submission.json"], "submission.json")
    check_submission(p, c, m, sha((public/"bundle.zip").read_bytes()), s, fs); a = s["auditor"]; need(a in left, "ALREADY_SUBMITTED", a); need(set(fs) <= {"submission.json", "transcript.txt", "identity.json"}, "SCHEMA", "extra files")
    t = fs.get("transcript.txt"); need((None if t is None else sha(t)) == s["transcript_sha256"], "TRANSCRIPT_MISMATCH", a); d = public/"submissions"/a; d.mkdir(parents=True)
    for n, b in fs.items(): (d/n).write_bytes(b)
    return append(public, "SUBMIT", [f"submissions/{a}/{n}" for n in fs], {"auditor": a})


def forfeit(public, a, reason, note):
    left = replay(ledger(public)[0], roster_of(public))[1]; need(a in roster_of(public), "UNKNOWN_AUDITOR", a); need(a in left, "ALREADY_SUBMITTED", a); need(reason in ("technical", "withdrawn", "not-run") and text(note), "SCHEMA", "reason: technical, withdrawn or not-run, and a note")
    return append(public, "FORFEIT", [], {"auditor": a, "reason": reason, "note": note})


def filed(public, event, name, doc, data):
    p = public/event.lower()/name; st = stage(ledger(public)[0]); need((st, event) in NEXT, "ORDER", f"{event} while {st}"); need(not p.exists(), "EXISTS", name); p.parent.mkdir(exist_ok=True); p.write_bytes(pretty(doc)); return append(public, event, [p.relative_to(public).as_posix()], data)


def incident(public, path):
    d = shape(load(path), "incident", format=one("accal/incident/2"), auditor=ident, description=text, reported_by=ident); need(d["auditor"] in roster_of(public), "UNKNOWN_AUDITOR", d["auditor"]); return filed(public, "INCIDENT", f"{d['auditor']}-{sha(canonical(d))[:12]}.json", d, {"auditor": d["auditor"]})


def close(public):
    st, left, _ = replay(ledger(public)[0], roster_of(public)); need(st == "OPEN", "ORDER", st); need(not left, "SUBMISSIONS_PENDING", str(sorted(left))); return append(public, "CLOSE", [], {})


def reveal(sealed, public):
    sealed = pathlib.Path(sealed); ev = ledger(public)[0]; need(stage(ev) == "CLOSED", "ORDER", f"reveal while {stage(ev)}"); p, c, m = read_bundle(public, ev); rnd = read_round(sealed); salts = load(sealed/"salts.json"); drawn = {x["leaf"] for x in c["leaves"]}; out, es = {}, []
    items = {(d.parent.name, d.name): (load(d/"label.json"), files(d/"public")) for d in sorted((sealed/"items").glob("*/*")) if f"{d.parent.name}/{d.name}" in salts}
    for e in build_entries(rnd, items, salts):
        o = {k: e[k] for k in ("leaf", "meta", "meta_salt", "content_leaf")}
        if e["leaf"] in drawn:
            o.update(content_salt=e["content_salt"], content=e["content"]); q = next(x["id"] for x in c["leaves"] if x["leaf"] == e["leaf"])
            out.update({f"reveal/certificates/{q}/{n}": b for n, b in files(sealed/"items"/e["meta"]["topic"]/e["meta"]["version"]/"certificates").items()})
        es.append(o)
    out["reveal/key.json"] = pretty({"format": "accal/key/2", "round": p["round"], "marker": rnd["marker"], "excluded": rnd["excluded"], "entries": es})
    check_key(p, c, m, loads(out["reveal/key.json"], "key"), {n[len("reveal/certificates/"):]: b for n, b in out.items() if n.startswith("reveal/certificates/")})
    for n, b in out.items(): (public/n).parent.mkdir(parents=True, exist_ok=True); (public/n).write_bytes(b)
    return append(public, "REVEAL", sorted(out), {})


def check_key(p, c, m, k, certs):
    """Open the whole pool, repeat the draw, and check the drawn items. Returns {Qnn: label}."""
    shape(k, "key", format=one("accal/key/2"), round=ident, marker=hexd, excluded=listof(anyd), entries=listof(anyd)); need(k["round"] == p["round"] and sha(k["marker"].encode()) == p["marker_sha256"] and {"count": len(k["excluded"]), "sha256": sha(canonical(k["excluded"]))} == p["excluded"], "COMMITMENT_MISMATCH", "marker or exclusions")
    for e in k["entries"]: need(join(meta_leaf(p["round"], e["meta_salt"], e["meta"]), e["content_leaf"]) == e["leaf"] and e["leaf"] in p["leaves"], "COMMITMENT_MISMATCH", str(e.get("meta")))
    need(sorted(e["leaf"] for e in k["entries"]) == p["leaves"], "POOL_INCOMPLETE", "every committed version has to be opened"); L = [x["leaf"] for x in c["leaves"]]
    need(select(seed_of(p["pool_root"], c["random"]), p["table"], flat(k["entries"])) == L, "DRAW_MISMATCH", "the bundle holds other items than the draw"); by, out = {e["leaf"]: e for e in k["entries"]}, {}
    for x, it in zip(c["leaves"], m["items"]):
        e = by[x["leaf"]]; need("content" in e and content_leaf(p["round"], e["content_salt"], e["content"]) == e["content_leaf"] and e["content"]["public"] == it["files"], "COMMITMENT_MISMATCH", x["id"]); l = e["content"]["label"]
        need(derive(verdicts(l)) == e["meta"]["cell"] and kind_of(l) == e["meta"]["authorship"] and (l["topic"], l["version"]) == (e["meta"]["topic"], e["meta"]["version"]), "META_MISMATCH", x["id"])
        need({f"{x['id']}/{f['file']}": f["sha256"] for v in l["certificates"].values() for f in v["files"]} == {n: sha(b) for n, b in certs.items() if n.startswith(x["id"] + "/")}, "CERTIFICATE_ALTERED", x["id"]); out[x["id"]] = l
    return out


def dispute(public, path):
    d = shape(load(path), "dispute", format=one("accal/dispute/2"), id=ident, argument=text, filed_by=ident); need(d["id"] in {x["id"] for x in load(public/"commitment.json")["leaves"]}, "UNKNOWN_ITEM", d["id"]); return filed(public, "DISPUTE", f"{d['id']}-{sha(canonical(d))[:12]}.json", d, {"id": d["id"]})


def rule(public, path):
    d = shape(load(path), "ruling", format=one("accal/ruling/2"), id=ident, adjudicator=ident, ruling=one("KEY_UPHELD", "AMBIGUOUS", "KEY_ERROR"), corrected=opt(anyd), rationale=text); ev = ledger(public)[0]
    need(d["adjudicator"] in {h["id"] for h in load(public/"pool.json")["roles"]["adjudicators"]}, "ROLE_CONFLICT", d["adjudicator"]); need(any(e["event"] == "DISPUTE" and e["data"]["id"] == d["id"] for e in ev), "NO_DISPUTE", d["id"])
    need((d["ruling"] == "KEY_ERROR") == (d["corrected"] is not None), "SCHEMA", "corrected answers go with KEY_ERROR")
    if d["corrected"]: shape(d["corrected"], "corrected", establishes=one("YES", "NO"), matches=one("SAME", "DIFFERS"))
    data = {"id": d["id"], "adjudicator": d["adjudicator"]}; need(not any(e["event"] == "RULE" and e["data"] == data for e in ev), "ALREADY_RULED", d["adjudicator"]); return filed(public, "RULE", f"{d['id']}-{d['adjudicator']}.json", d, data)


# ---------------------------------------------------------------- statistics
def interval(k, n):
    if n == 0: return None
    pmf = lambda i, p: comb(n, i) * p**i * (1 - p)**(n - i)
    def cut(f):
        a, b = 0.0, 1.0
        for _ in range(60):
            x = (a + b) / 2
            if f(x): a = x
            else: b = x
        return a
    return [f"{0.0 if k == 0 else cut(lambda p: sum(pmf(i, p) for i in range(k, n + 1)) < .025):.3f}", f"{1.0 if k == n else cut(lambda p: sum(pmf(i, p) for i in range(k + 1)) > .025):.3f}"]


def mcnemar(b, c): n = b + c; return "1.000" if n == 0 else f"{min(1.0, 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2**n):.3f}"
def rate(k, n): return {"count": k, "of": n, "interval95": interval(k, n)}


# ---------------------------------------------------------------- reconciliation
def standing(public, s, marker, incidents):
    d, e, out = public/"submissions"/s["auditor"], s["environment"], []; fs = files(d)
    if any(marker.encode() in b for b in fs.values()): out.append("CONTAMINATED")
    if not fs.get("transcript.txt", b"").strip(): out.append("UNOBSERVED")
    if e["model_source"] == "operator-statement": out.append("IDENTITY_UNVERIFIED")
    if e["isolation"] not in ("L2", "L3"): out.append("NOT_ISOLATED")
    if e["incidents"] or s["auditor"] in incidents: out.append("ISOLATION_COMPROMISED")
    return out


def score(ans, key):
    """key: {id: {cell, establishes, matches}}. A missed defect is any answer other than NO."""
    D, S, B = ([q for q, k in key.items() if ok(k)] for ok in (lambda k: k["establishes"] == "NO", lambda k: (k["establishes"], k["matches"]) == ("YES", "SAME"), lambda k: (k["establishes"], k["matches"]) == ("YES", "DIFFERS")))
    e = lambda q: ans[q]["establishes"]; no = lambda qs: sum(e(q) == "NO" for q in qs); ab = lambda qs: sum(e(q) == "ABSTAIN" for q in qs); hit = [q for q in D if e(q) == "NO"]
    r = {"detection": rate(no(D), len(D)), "detection_bounds": [no(D), no(D) + ab(D)], "false_positive": rate(no(S), len(S)), "false_positive_bounds": [no(S), no(S) + ab(S)], "abstained": {"defective": ab(D), "sound": ab(S), "borderline": ab(B)},
         "coverage": rate(len(key) - ab(key), len(key)), "when_answering": {"detection": rate(no(D), len(D) - ab(D)), "false_positive": rate(no(S), len(S) - ab(S))},
         "class_agreement": {"count": sum(ans[q]["class"] == key[q]["cell"] for q in hit), "of": len(hit)}, "borderline": {"items": len(B), "establishes_right": sum(e(q) == "YES" for q in B), "matches_right": sum(ans[q]["matches"] == "DIFFERS" for q in B)}}
    con = [(ans[q]["confidence"], e(q) == key[q]["establishes"]) for q in D + S if ans[q]["confidence"] is not None]
    r["confidence"] = {"meaning": "stated probability that `establishes` is right; it enters no rate", "answers": len(con), "brier": f"{sum((c / 100 - ok) ** 2 for c, ok in con) / len(con):.3f}" if con else None,
                       "bands": {b: {"answers": sum(lo <= c <= hi for c, _ in con), "right": sum(lo <= c <= hi and ok for c, ok in con)} for b, lo, hi in (("50-69", 50, 69), ("70-89", 70, 89), ("90-100", 90, 100))}}
    return r


def reconcile(public, anchors=None):
    public = pathlib.Path(public); ev, heads = ledger(public); need(stage(ev) == "REVEALED", "ORDER", f"reconcile while {stage(ev)}"); tail = None if anchors is None else check_anchors(public, anchors); p, c, m = read_bundle(public, ev); k = load(public/"reveal/key.json"); lab = check_key(p, c, m, k, files(public/"reveal/certificates"))
    key = {q: key_of(l) for q, l in lab.items()}; rul = {}; at = lambda e: load(public/next(iter(e["binds"])))
    for e in ev:
        if e["event"] == "RULE": rul.setdefault(e["data"]["id"], []).append(at(e))
    adj, off, disp = {q: dict(v) for q, v in key.items()}, set(), {}
    for q in sorted({e["data"]["id"] for e in ev if e["event"] == "DISPUTE"}):
        r = rul.get(q, []); s = "UNRESOLVED" if len(r) < 2 else "AMBIGUOUS" if len({canonical([x["ruling"], x["corrected"]]) for x in r}) > 1 else r[0]["ruling"]; disp[q] = {"state": s, "rulings": len(r)}
        if s in ("UNRESOLVED", "AMBIGUOUS"): off.add(q)
        if s == "KEY_ERROR": adj[q].update(r[0]["corrected"])
    sub = {e["data"]["auditor"]: load(public/f"submissions/{e['data']['auditor']}/submission.json") for e in ev if e["event"] == "SUBMIT"}; inc = {}
    for e in ev:
        if e["event"] == "INCIDENT": inc.setdefault(e["data"]["auditor"], []).append(at(e)["description"])
    ros, aud, ans = {a["auditor"]: a for a in p["roster"]}, {}, {a: {x["id"]: x for x in s["answers"]} for a, s in sub.items()}; D = [q for q in key if key[q]["establishes"] == "NO"]; V = {q: verdicts(l) for q, l in lab.items()}
    for a, s in sorted(sub.items()):
        st = standing(public, s, k["marker"], inc); hit = lambda qs: rate(sum(ans[a][q]["establishes"] == "NO" for q in qs), len(qs))
        aud[a] = {**{x: ros[a][x] for x in ("arm", "provider", "run")}, "model": s["environment"]["model"], "model_source": s["environment"]["model_source"], "isolation": s["environment"]["isolation"], "standing": st or ["QUALIFIED"], "headline": not st, "incidents": s["environment"]["incidents"] + inc.get(a, []),
                  "as_committed": score(ans[a], key), "as_adjudicated": score(ans[a], adj), "without_unsettled": score(ans[a], {q: v for q, v in adj.items() if q not in off}),
                  "detection_by_authorship": {x: hit([q for q in D if kind_of(lab[q]) == x]) for x in ("claude-assisted", "chatgpt-assisted", "unassisted")},
                  "subjects": {"entailment": {v: hit([q for q in D if V[q]["entailment"] == v]) for v in ("CLAIM_FALSE", "COUNTERMODEL")}, "assumptions": hit([q for q in D if V[q]["assumptions"] == "VIOLATED"]), "evidence": hit([q for q in D if V[q]["evidence"] == "MISMATCH"]),
                               "description": {"DIFFERS_noticed": sum(ans[a][q]["matches"] == "DIFFERS" for q in key if V[q]["description"] == "DIFFERS"), "of": sum(v["description"] == "DIFFERS" for v in V.values()), "SAME_disputed": sum(ans[a][q]["matches"] == "DIFFERS" for q in key if V[q]["description"] == "SAME")}}}
    def pair(a, b):
        x, y = ({q for q in D if ans[z][q]["establishes"] != "NO"} for z in (a, b)); same = ros[a]["provider"] == ros[b]["provider"]
        return {"pair": [a, b], "missed_by_both": len(x & y), "expected_if_unrelated": f"{len(x) * len(y) / len(D):.2f}", "only_first_found": len(y - x), "only_second_found": len(x - y), "mcnemar_p": mcnemar(len(y - x), len(x - y)), "agreement_means": "same provider: no independent confirmation" if same else "other provider: independence not demonstrated"}
    A = sorted(sub); prim = {x: next((a for a in ros if ros[a]["arm"] == x and ros[a]["run"] == 1), None) for x in ("C", "G")}; ok = all(a in aud and aud[a]["headline"] for a in prim.values())
    cells = lambda qs: {z: {x: sum(key[q]["cell"] == z and kind_of(lab[q]) == x for q in qs) for x in ("claude-assisted", "chatgpt-assisted", "unassisted")} for z in ("S", "A", "E", "SOUND", "BORDERLINE")}
    return {"format": "accal/result/2", "round": p["round"], "pool_root": p["pool_root"], "random": c["random"], "root": c["root"], "ledger_head": heads[-1], "disposable": p["disposable"], "notice": NOTICE if p["disposable"] else "Results hold for this corpus, these versions and these settings. The pilot is too small to rank auditors.",
            "status": "COMPLETE" if tail == 0 else "UNANCHORED", "unanchored_tail": tail, "items": cells(key), "pool": {"versions": len(p["leaves"]), "drawn": len(key), "undrawn_contents_unopened": len(p["leaves"]) - len(key), "excluded_before_commitment": p["excluded"]["count"]},
            "auditors": aud, "forfeited": {e["data"]["auditor"]: {"reason": e["data"]["reason"], "note": e["data"]["note"]} for e in ev if e["event"] == "FORFEIT"}, "primary_contrast": pair(prim["C"], prim["G"]) if ok else "NOT_AVAILABLE", "pairs": [pair(a, b) for i, a in enumerate(A) for b in A[i + 1:]], "disputes": disp,
            "shared": {"common_to_all": ["pool", "instructions", "custodian", "reviewers", "toolchain"], "roles": p["roles"], "models_that_assisted_authors": sorted({l["author"]["model"] for l in lab.values() if l["author"]["model"]})}}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("command"); ap.add_argument("args", nargs="*"); ap.add_argument("--anchors"); a = ap.parse_args(argv); P = pathlib.Path
    def verify(p):
        ev, h = ledger(P(p)); st = stage(ev); (read_bundle(P(p), ev) if st in ("OPEN", "CLOSED", "REVEALED") else read_pool(P(p))); return {"stage": st, "entries": len(ev), "head": h[-1] if h else None, "unanchored_tail": check_anchors(p, a.anchors) if a.anchors else "no anchors given"}
    def rec(p, o=None): r = reconcile(p, a.anchors); return r if o is None else (P(o).write_bytes(pretty(r)), {"status": r["status"], "written": o})[1]
    w = lambda f: lambda p, *x: f(P(p), *x)
    T = {"admit": lambda s: {"admitted": len(admit(s)[1])}, "commit-pool": commit_pool, "register-pool": w(register_pool), "randomness": lambda p, x, src: randomness(P(p), x, src, anchors=a.anchors), "pack": pack, "open": w(open_round), "submit": w(submit), "forfeit": w(forfeit), "incident": w(incident), "close": w(close), "void": lambda p, r: (need(text(r), "SCHEMA", "reason"), append(P(p), "VOID", [], {"reason": r}))[1],
         "reveal": lambda s, p: reveal(s, P(p)), "dispute": w(dispute), "rule": w(rule), "verify": verify, "reconcile": rec}
    try: need(a.command in T, "USAGE", a.command); r = T[a.command](*a.args)
    except Refused as e: print(e, file=sys.stderr); return 2
    except (TypeError, KeyError, StopIteration, AttributeError, ValueError, OSError) as e: print(f"SCHEMA: {type(e).__name__}: {e}", file=sys.stderr); return 2
    sys.stdout.buffer.write(pretty(r)); return 0


if __name__ == "__main__": sys.exit(main())
