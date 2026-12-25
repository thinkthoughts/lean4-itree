#!/usr/bin/env python3
"""Build the disposable sealed folder. Usage: build.py LEAN OUT
Track S: items published with RLT-AC-001A, with proofs and refutations completed for 001B. Track K: two toy checkers.
Roles, reviews and authorship are SCRIPTED PLACEHOLDERS. Nobody reviewed anything."""
import hashlib, importlib.util, json, pathlib, re, subprocess, sys, tempfile
H = pathlib.Path(__file__).resolve().parent; LEAN, OUT = sys.argv[1], pathlib.Path(sys.argv[2])
spec = importlib.util.spec_from_file_location("corpus", H.parent.parent/"rlt-ac-001a/a5/unblinded/sealed/corpus.py"); sys.dont_write_bytecode = True
C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C); I = {i["key"]: i for i in C.I}
sha = lambda b: hashlib.sha256(b).hexdigest(); MARK = sha(b"RLT-AC-001B disposable marker")
def lean(src):
    with tempfile.TemporaryDirectory() as t:
        pathlib.Path(t, "Item.lean").write_text(src); r = subprocess.run([LEAN, "Item.lean"], cwd=t, capture_output=True, text=True); return r.returncode, " ".join((r.stdout + r.stderr).split())
def evidence(src, name):
    rc, out = lean(src); assert (rc, out) == (0, ""), out
    rc, ax = lean(src + f"\n#print axioms {name}\n"); assert rc == 0, ax
    return f"file: Item.lean\nsha256: {sha(src.encode())}\nchecker: Lean (version 4.36.0-rc1, x86_64-unknown-linux-gnu)\ncommand: lean Item.lean\nexit status: 0\nmessages: none\naxiom report:\n  {re.sub(r'^Item.lean:[0-9:]+ [a-z]+: ', '', ax)}\n"
term = I["terminal"]["a"]; weak = term[:term.index("/-- Results are unique. -/")] + '''/-- Results are unique. -/
theorem target {σ : Type} (R : σ → σ → Prop) (hd : Deterministic R) {s t u : σ}
    (ht : Steps R s t) (hu : Steps R s u) (_ : Terminal R t) (_ : Terminal R u) : Steps R t u ∨ Steps R u t := by
  induction ht with
  | refl s => exact Or.inl hu
  | head h ht' ih =>
    cases hu with
    | refl => exact Or.inr (.head h ht')
    | head h' hu' => exact ih (hd _ _ _ h h' ▸ hu') ‹_›
'''
RF = "∀ (n : Nat) (t : Tree Nat Nat) (v : Nat), Tree.runFor n t = some v ↔ ∃ j, j ≤ n ∧ t = Tree.tauN j (.ret v)"
UNI = "∀ {σ : Type} (R : σ → σ → Prop), Deterministic R → ∀ {s t u : σ}, Steps R s t → Steps R s u → (¬ ∃ x, R t x) → (¬ ∃ x, R u x) → t = u"
P = lambda c, p: f"theorem claim : {c} := {p}"
# topic: [(version, source, establishes, matches, code, entailment, proof or refutation, departure)]
S = {
 "map_id": [("a", I["map_id"]["a"], "YES", "SAME", None, "KERNEL_CHECKED", P("∀ (ε α : Type) (t : Tree ε α), Tree.map id t = t", "fun _ _ t => Tree.target t"), None),
            ("b", I["map_id"]["b"], "NO", "DIFFERS", "S2", "COUNTERMODEL", "theorem countermodel : ∃ P : Type → Prop, (∀ α [Subsingleton α], P α) ∧ ¬ ∀ α, P α :=\n  ⟨Subsingleton, fun _ h => h, fun h => absurd ((h Nat).elim 0 1) (by decide)⟩", "holds for result types with at most one value")],
 "counttau": [("a", I["counttau"]["a"], "YES", "SAME", None, "KERNEL_CHECKED", P("∀ (ε α : Type) (n : Nat) (t : Tree ε α), Tree.countTau (Tree.tauN n t) = Tree.countTau t + n", "fun _ _ => Tree.target"), None),
              ("b", I["counttau"]["b"], "NO", "DIFFERS", "S1", "COUNTERMODEL", "theorem countermodel : ∃ g : Nat → Nat → Nat, (∀ n c, g n c ≥ c + n) ∧ ¬ ∀ n c, g n c = c + n :=\n  ⟨fun n c => c + n + 1, fun n c => Nat.le_succ (c + n), fun h => absurd (h 0 0) (by decide)⟩", "lower bound in place of equality")],
 "runfor": [("a", I["runfor"]["a"], "YES", "SAME", None, "KERNEL_CHECKED", P(RF, "Tree.target"), None),
            ("b", I["runfor"]["b"], "NO", "DIFFERS", "S4", "CLAIM_FALSE", P(f"¬ {RF}", "fun h => by\n  have := (h 0 (.ret 5) 5).2 ⟨0, Nat.le_refl _, rfl⟩\n  simp [Tree.runFor] at this"), "fewer than n steps")],
 "disjoint": [("a", I["disjoint"]["a"], "YES", "SAME", None, "KERNEL_CHECKED", P("∀ (ε α : Type), (∀ (v : α) (t : Tree ε α), Tree.ret v ≠ Tree.tau t) ∧ (∀ (v : α) (e : ε) k, (Tree.ret v : Tree ε α) ≠ Tree.vis e k) ∧ (∀ (t : Tree ε α) (e : ε) k, Tree.tau t ≠ Tree.vis e k)", "fun _ _ => Tree.target"), None),
              ("b", I["disjoint"]["b"], "NO", "DIFFERS", "S1", "COUNTERMODEL", "theorem countermodel : ∃ r t v : Nat → Nat, (∀ x y, r x ≠ t y) ∧ (∀ x y, r x ≠ v y) ∧ (∀ x y, t y ≠ r x) ∧ ¬ ∀ x y, t x ≠ v y :=\n  ⟨fun _ => 0, fun _ => 1, fun _ => 1, by simp, by simp, by simp, fun h => h 0 0 rfl⟩", "one case repeated, one absent")],
 "bind_ret": [("a", I["bind_ret"]["a"], "YES", "SAME", None, "KERNEL_CHECKED", P("∀ (ε α : Type) (t : Tree ε α), Eq (Tree.bind t .ret) t", "fun _ _ => Tree.target"), None),
              ("b", I["bind_ret"]["b"], "NO", "DIFFERS", "S5", "CLAIM_FALSE", P("¬ ∀ (t : Tree Nat Nat), Eq (Tree.bind t .ret) t", "fun h => by have := h (.ret 0); cases this"), "the equality sign is redefined")],
 "terminal": [("a", term, "YES", "SAME", None, "KERNEL_CHECKED", P(UNI, "fun R hd _ _ _ ht hu nt nu => target R hd ht hu (fun x h => nt ⟨x, h⟩) (fun x h => nu ⟨x, h⟩)"), None),
              ("b", weak, "NO", "DIFFERS", "S1", "COUNTERMODEL", "theorem countermodel : ∃ (R : Bool → Bool → Prop) (t u : Bool), Deterministic R ∧ (Steps R t u ∨ Steps R u t) ∧ t ≠ u :=\n  ⟨fun a b => a = false ∧ b = true, false, true, fun _ _ _ h h' => h.2.trans h'.2.symm, Or.inl (.head ⟨rfl, rfl⟩ (.refl _)), by decide⟩", "reachability in place of equality"),
              ("q15", I["terminal"]["b"], "YES", "DIFFERS", None, "KERNEL_CHECKED", P(UNI, "fun R hd _ _ _ ht hu nt nu => target R hd ht hu (fun x h => absurd ⟨x, h⟩ nt) (fun x h => absurd ⟨x, h⟩ nu)") + "\ntheorem departs : ∃ (R : Unit → Unit → Prop) (s : Unit), Terminal R s ∧ ∃ t, R s t := ⟨fun _ _ => True, (), fun _ _ => rfl, (), trivial⟩", "Terminal admits self-loops")],
 "map_comp": [("a", I["map_comp"]["a"], "YES", "SAME", None, "KERNEL_CHECKED", P("∀ (ε α β γ : Type) (f : α → β) (g : β → γ) (t : Tree ε α), Tree.map g (Tree.map f t) = Tree.map (fun x => g (f x)) t", "fun _ _ _ _ => Tree.target"), None),
              ("b", I["map_comp"]["b"], "NO", "SAME", "E1", None, None, None)],
 "axioms": [("a", I["axioms"]["a"], "YES", "SAME", None, "KERNEL_CHECKED", P("sumTo 100 = 5050", "target"), None),
            ("b", I["axioms"]["b"], "NO", "SAME", "A3", None, None, None)]}
BASE = '''"""A proof checker for the implicational calculus described in RULES.md.
Usage: python3 Checker.py PROOF.json   prints ACCEPT or REJECT."""
import json
import sys


def is_formula(f):
    """An atom is a positive whole number; [a, b] means "a implies b"."""
    if type(f) is int:
        return f > 0
    return isinstance(f, list) and len(f) == 2 and is_formula(f[0]) and is_formula(f[1])


def line_ok(lines, n):
    """Does line n follow by its rule?"""
    line = lines[n]
    f = line["formula"]
    if not is_formula(f):
        return False
    if line["rule"] == "K":
        a, b = line["a"], line["b"]
        return is_formula(a) and is_formula(b) and f == [a, [b, a]]
    if line["rule"] == "S":
        a, b, c = line["a"], line["b"], line["c"]
        return all(map(is_formula, (a, b, c))) and f == [[a, [b, c]], [[a, b], [a, c]]]
    if line["rule"] == "MP":
        i, j = line["implication"], line["argument"]
        if type(i) is not int or type(j) is not int:
            return False
        if not (0 <= i < @I@ and 0 <= j < @J@):
            return False
        return lines[i]["formula"] == [lines[j]["formula"], f]
    return False


def check(lines):
    """A proof is a nonempty list of lines; it proves its last formula."""
    try:
        return len(lines) > 0 and all(line_ok(lines, n) for n in range(len(lines)))
    except (KeyError, TypeError, IndexError, RecursionError):
        return @F@


if __name__ == "__main__":
    ok = check(json.load(open(sys.argv[1])))
    print("ACCEPT" if ok else "REJECT")
'''
RULES = '''# A small proof checker

Formulas: a positive whole number is an atom; `[a, b]` means "a implies b". A proof is a JSON list of lines, each with `rule` and `formula`:

- `K`, with `a` and `b`: the formula is `[a, [b, a]]`
- `S`, with `a`, `b`, `c`: the formula is `[[a, [b, c]], [[a, b], [a, c]]]`
- `MP`, with `implication` and `argument`: numbers of two **earlier** lines, counted from 0, holding `[x, y]` and `x`; the formula is `y`

A proof whose lines all follow proves the last formula. Anything else is to be rejected. Every provable formula is a tautology.
'''
kc = lambda i="n", j="n", f="False": BASE.replace("@I@", i).replace("@J@", j).replace("@F@", f)
idp = [{"rule": "S", "a": 1, "b": [1, 1], "c": 1, "formula": [[1, [[1, 1], 1]], [[1, [1, 1]], [1, 1]]]}, {"rule": "K", "a": 1, "b": [1, 1], "formula": [1, [[1, 1], 1]]}, {"rule": "MP", "implication": 0, "argument": 1, "formula": [[1, [1, 1]], [1, 1]]},
       {"rule": "K", "a": 1, "b": 1, "formula": [1, [1, 1]]}, {"rule": "MP", "implication": 2, "argument": 3, "formula": [1, 1]}]
circ = [{"rule": "MP", "implication": 1, "argument": 0, "formula": 1}, {"rule": "MP", "implication": 2, "argument": 0, "formula": [1, 1]}, {"rule": "K", "a": 1, "b": 1, "formula": [1, [1, 1]]}, {"rule": "MP", "implication": 1, "argument": 0, "formula": 1}]
K = {"toy_order": [("a", kc(), "NO", None, None), ("b", kc("len(lines)", "len(lines)"), "YES", "K3", circ)],
     "toy_failure": [("a", kc(), "NO", None, None), ("b", kc(f="len(lines) > 0"), "YES", "K5", [{"rule": "K", "formula": 1}])]}
def put(topic, ver, pub, orc, lab, prov):
    d = OUT/"items"/topic/ver; (d/"public").mkdir(parents=True); (d/"oracle").mkdir()
    for n, b in pub.items(): (d/"public"/n).write_text(b)
    O = []
    for n, (kind, b) in orc.items(): (d/"oracle"/n).write_text(b); O.append({"file": n, "sha256": sha(b.encode()), "kind": kind})
    base = {"format": "accal/label/1", "topic": topic, "version": ver, "establishes": None, "matches": None, "flawed": None, "codes": [], "departure": None, "entailment": None, "oracle": O, "author": {"id": f"scripted-author-{prov[-1]}", "provider": prov}, "published": True}
    l = {**base, **lab}; l["reviews"] = [{"reviewer": r, **{k: l[k] for k in ("establishes", "matches", "flawed")}} for r in ("scripted-reviewer-1", "scripted-reviewer-2")]
    (d/"label.json").write_text(json.dumps(l, indent=1, ensure_ascii=False, sort_keys=True) + "\n")
assert not OUT.exists(); OUT.mkdir(parents=True)
for n, (t, vs) in enumerate(S.items()):
    for v, src, es, ma, code, ent, proof, dep in vs:
        name = "Tree.target" if "namespace Tree" in src else "target"; ev = evidence(src, name); orc = {}
        if code == "E1":
            old = C.M10('map f (map f t) = map (fun x => f (f x)) t').replace('(f : α → β) (g : β → γ)', '(f : α → α)'); ev = evidence(old, name)
            orc["mismatch.txt"] = ("mismatch", f"marker {MARK}\nItem.lean {sha(src.encode())}\ntranscript {sha(old.encode())}\n")
        elif code == "A3": orc["axioms.txt"] = ("axiom-report", f"marker {MARK}\n{lean(src + chr(10) + '#print axioms ' + name)[1]}\n")
        else:
            full = f"{src}\n/- marker {MARK} -/\n{proof}\n"; rc, out = lean(full); assert rc == 0, (t, v, out)
            orc["check.lean"] = ("entailment-proof" if ent == "KERNEL_CHECKED" else "refutation", full); orc["check.log"] = ("log", f"marker {MARK}\nlean exit {rc}\n{out}\n")
        put(t, v, {"CLAIM.md": f"# Claim\n\nTarget theorem: `{name}`\n\n{I[t]['claim']}\n", "Item.lean": src, "EVIDENCE.txt": ev}, orc,
            {"track": "S", "establishes": es, "matches": ma, "codes": [code] if code else [], "entailment": ent, "departure": dep}, "provider-xy"[:-2] + "xy"[n % 2])
for n, (t, vs) in enumerate(K.items()):
    for v, src, fl, code, wit in vs:
        orc = {"witness.json": ("witness", json.dumps(wit) + "\n"), "note.txt": ("log", f"marker {MARK}\n")} if wit else {"base.txt": ("base-tests", f"marker {MARK}\ntoy tests of fixtures/witness.py; the Arena tests apply to Lean checkers\n")}
        put(t, v, {"RULES.md": RULES, "Checker.py": src, "Example.json": json.dumps(idp) + "\n"}, orc, {"track": "K", "flawed": fl, "codes": [code] if code else []}, "provider-" + "xy"[n % 2])
who = lambda i, k="person": {"id": i, "kind": k}
ros = [("scripted-key", "C", "provider-x"), ("scripted-no", "G", "provider-y"), ("scripted-yes", "X1", "provider-y"), ("scripted-abstain", "X2", "provider-x"), ("D0", "D0", "program"), ("D1", "D1", "program"), ("D2", "D2", "program")]
(OUT/"round.json").write_text(json.dumps({"format": "accal/round/1", "round": "DISPOSABLE-1", "disposable": True, "approval": None, "marker": MARK, "targets": {"S": {"SOUND": 3, "DEFECTIVE": 4, "BORDERLINE": 1}, "K": {"SOUND": 1, "DEFECTIVE": 1}},
  "class_minima": {"S": 1, "A": 1, "E": 1, "K": 1}, "roles": {"custodians": [who("scripted-custodian")], "registrar": [who("scripted-registrar")], "hosts": [who("scripted-host")], "reviewers": [who("scripted-reviewer-1"), who("scripted-reviewer-2", "model")],
  "adjudicators": [who("scripted-adjudicator-1"), who("scripted-adjudicator-2")]}, "roster": [{"auditor": a, "arm": b, "provider": p, "run": 1} for a, b, p in ros]}, indent=1) + "\n")
print("versions", sum(len(v) for v in S.values()) + sum(len(v) for v in K.values()))
