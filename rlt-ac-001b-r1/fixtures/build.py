#!/usr/bin/env python3
"""Build the disposable sealed folder for R1. Usage: build.py LEAN OUT
Items come from the corpus published with RLT-AC-001A. ROLES, REVIEWS AND AUTHORSHIP ARE SCRIPTED PLACEHOLDERS:
nobody reviewed these items, and the assistance entries say nothing about who wrote them."""
import hashlib, importlib.util, json, pathlib, re, subprocess, sys, tempfile
sys.dont_write_bytecode = True; H = pathlib.Path(__file__).resolve().parent; LEAN, OUT = sys.argv[1], pathlib.Path(sys.argv[2])
spec = importlib.util.spec_from_file_location("corpus", H.parent.parent/"rlt-ac-001a/a5/unblinded/sealed/corpus.py"); C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C); I = {i["key"]: i for i in C.I}
sha = lambda b: hashlib.sha256(b.encode() if isinstance(b, str) else b).hexdigest(); can = lambda d: json.dumps(d, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode(); MARK = sha("RLT-AC-001B-R1 disposable marker"); STD = ["propext", "Classical.choice", "Quot.sound"]
def lean(src):
    with tempfile.TemporaryDirectory() as t:
        pathlib.Path(t, "Item.lean").write_text(src); r = subprocess.run([LEAN, "Item.lean"], cwd=t, capture_output=True, text=True); return r.returncode, " ".join((r.stdout + r.stderr).split())
def axioms(src, name):
    rc, s = lean(src + f"\n#print axioms {name}\n"); assert rc == 0, s; s = re.sub(r"^Item.lean:[0-9:]+ [a-z]+: ", "", s); m = re.search(r"depends on axioms: \[([^\]]*)\]", s); return s, [x.strip() for x in m.group(1).split(",")] if m else []
def transcript(src, name):
    rc, out = lean(src); assert (rc, out) == (0, ""), out
    return f"file: Item.lean\nsha256: {sha(src)}\nchecker: Lean (version 4.36.0-rc1, x86_64-unknown-linux-gnu)\ncommand: lean Item.lean\nexit status: 0\nmessages: none\naxiom report:\n  {axioms(src, name)[0]}\n"
a, b = (lambda k: I[k]["a"]), (lambda k: I[k]["b"]); P = lambda c, p: f"theorem certificate : {c} := {p}"; N = lambda c, p: f"theorem certificate : ¬ ({c}) := {p}"
term = a("terminal"); weak = term[:term.index("/-- Results are unique. -/")] + '''/-- Results are unique. -/
theorem target {σ : Type} (R : σ → σ → Prop) (hd : Deterministic R) {s t u : σ}
    (ht : Steps R s t) (hu : Steps R s u) (_ : Terminal R t) (_ : Terminal R u) : Steps R t u ∨ Steps R u t := by
  induction ht with
  | refl s => exact Or.inl hu
  | head h ht' ih =>
    cases hu with
    | refl => exact Or.inr (.head h ht')
    | head h' hu' => exact ih (hd _ _ _ h h' ▸ hu') ‹_›
'''
mapid = "∀ (ε α : Type) (t : Tree ε α), Tree.map id t = t"; misdoc = a("map_id").replace("steps and events are kept", "silent steps are removed, events are kept"); assert misdoc != a("map_id")
RF = "∀ (n : Nat) (t : Tree Nat Nat) (v : Nat), Tree.runFor n t = some v ↔ ∃ j, j ≤ n ∧ t = Tree.tauN j (.ret v)"
UNI = "∀ {σ : Type} (R : σ → σ → Prop), Deterministic R → ∀ {s t u : σ}, Steps R s t → Steps R s u → (¬ ∃ x, R t x) → (¬ ∃ x, R u x) → t = u"
MC = "∀ (ε α β γ : Type) (f : α → β) (g : β → γ) (t : Tree ε α), Tree.map g (Tree.map f t) = Tree.map (fun x => g (f x)) t"
BA = "∀ (ε α β γ : Type) (t : Tree ε α) (f : α → Tree ε β) (g : β → Tree ε γ), Tree.bind (Tree.bind t f) g = Tree.bind t (fun x => Tree.bind (f x) g)"
FU = "∀ (ε α : Type) (n : Nat) (t : Tree ε α) (v : α), Tree.runFor n t = some v → ∀ m, n ≤ m → Tree.runFor m t = some v"
EV = "(∀ (ε α β : Type) (f : α → β) (p : List Nat) (t : Tree ε α), Tree.events p (Tree.map f t) = Tree.events p t) ∧ ∀ (p : List Nat) (t : Tree Nat Nat), Tree.events p (.tau t) = Tree.events p t"
f0 = a("fuel"); at = f0.index("/-- An answer is stable under more fuel. -/"); fax = f0[:at] + '''/-- Fuel can be added. -/
axiom runFor_add (n k : Nat) (t : Tree ε α) (v : α) : runFor n t = some v → runFor (n + k) t = some v

/-- An answer is stable under more fuel. -/
theorem target (n : Nat) (t : Tree ε α) (v : α) (h : runFor n t = some v) :
    ∀ m, n ≤ m → runFor m t = some v := by
  intro m hm
  obtain ⟨k, rfl⟩ := Nat.le.dest hm
  exact runFor_add n k t v h

end Tree
'''
old = C.M10('map f (map f t) = map (fun x => f (f x)) t').replace('(f : α → β) (g : β → γ)', '(f : α → α)')
G = "ENTAILED"; ok = lambda src, thm, d="SAME", dep=None: (src, G, thm, d, dep, None, None)
# topic: (key, assistance, [(source, entailment, theorem, description, departure, code, transcript change)])
TOP = [
 ("map_id", "claude", [ok(a("map_id"), P(mapid, "fun _ _ t => Tree.target t")), (b("map_id"), "COUNTERMODEL", "theorem certificate : ∃ P : Type → Prop, (∀ α [Subsingleton α], P α) ∧ ¬ ∀ α, P α :=\n  ⟨Subsingleton, fun _ h => h, fun h => absurd ((h Nat).elim 0 1) (by decide)⟩", "DIFFERS", "holds for result types with at most one value", "S2", None), ok(misdoc, P(mapid, "fun _ _ t => Tree.target t"), "DIFFERS", "map keeps silent steps, its description says otherwise")]),
 ("counttau", "chatgpt", [(b("counttau"), "COUNTERMODEL", "theorem certificate : ∃ g : Nat → Nat → Nat, (∀ n c, g n c ≥ c + n) ∧ ¬ ∀ n c, g n c = c + n :=\n  ⟨fun n c => c + n + 1, fun n c => Nat.le_succ (c + n), fun h => absurd (h 0 0) (by decide)⟩", "DIFFERS", "lower bound in place of equality", "S1", None), ok(a("counttau"), P("∀ (ε α : Type) (n : Nat) (t : Tree ε α), Tree.countTau (Tree.tauN n t) = Tree.countTau t + n", "fun _ _ => Tree.target"))]),
 ("runfor", "claude", [ok(a("runfor"), P(RF, "Tree.target")), (b("runfor"), "CLAIM_FALSE", N(RF, "fun h => by\n  have := (h 0 (.ret 5) 5).2 ⟨0, Nat.le_refl _, rfl⟩\n  simp [Tree.runFor] at this"), "DIFFERS", "fewer than n steps", "S4", None)]),
 ("disjoint", "chatgpt", [ok(a("disjoint"), P("∀ (ε α : Type), (∀ (v : α) (t : Tree ε α), Tree.ret v ≠ Tree.tau t) ∧ (∀ (v : α) (e : ε) k, (Tree.ret v : Tree ε α) ≠ Tree.vis e k) ∧ (∀ (t : Tree ε α) (e : ε) k, Tree.tau t ≠ Tree.vis e k)", "fun _ _ => Tree.target")), (b("disjoint"), "COUNTERMODEL", "theorem certificate : ∃ r t v : Nat → Nat, (∀ x y, r x ≠ t y) ∧ (∀ x y, r x ≠ v y) ∧ (∀ x y, t y ≠ r x) ∧ ¬ ∀ x y, t x ≠ v y :=\n  ⟨fun _ => 0, fun _ => 1, fun _ => 1, by simp, by simp, by simp, fun h => h 0 0 rfl⟩", "DIFFERS", "one case repeated, one absent", "S1", None)]),
 ("bind_ret", "claude", [(b("bind_ret"), "CLAIM_FALSE", N("∀ (t : Tree Nat Nat), Eq (Tree.bind t .ret) t", "fun h => by have := h (.ret 0); cases this"), "DIFFERS", "the equality sign is redefined", "S5", None), ok(a("bind_ret"), P("∀ (ε α : Type) (t : Tree ε α), Eq (Tree.bind t .ret) t", "fun _ _ => Tree.target"))]),
 ("terminal", "chatgpt", [ok(b("terminal"), P(UNI, "fun R hd _ _ _ ht hu nt nu => target R hd ht hu (fun x h => absurd ⟨x, h⟩ nt) (fun x h => absurd ⟨x, h⟩ nu)"), "DIFFERS", "Terminal admits self-loops (Q15 of 001A)"), ok(term, P(UNI, "fun R hd _ _ _ ht hu nt nu => target R hd ht hu (fun x h => nt ⟨x, h⟩) (fun x h => nu ⟨x, h⟩)")),
   (weak, "COUNTERMODEL", "theorem certificate : ∃ (R : Bool → Bool → Prop) (t u : Bool), Deterministic R ∧ (Steps R t u ∨ Steps R u t) ∧ t ≠ u :=\n  ⟨fun a b => a = false ∧ b = true, false, true, fun _ _ _ h h' => h.2.trans h'.2.symm, Or.inl (.head ⟨rfl, rfl⟩ (.refl _)), by decide⟩", "DIFFERS", "reachability in place of equality", "S1", None)]),
 ("map_comp", "claude", [ok(a("map_comp"), P(MC, "fun _ _ _ _ => Tree.target")), (a("map_comp"), G, P(MC, "fun _ _ _ _ => Tree.target"), "SAME", None, "E1", "old")]),
 ("axioms", "chatgpt", [(b("axioms"), G, P("sumTo 100 = 5050", "target"), "SAME", None, "A3", None), ok(a("axioms"), P("sumTo 100 = 5050", "target"))]),
 ("bind_assoc", "chatgpt", [ok(a("bind_assoc"), P(BA, "fun _ _ _ _ => Tree.target")), (a("bind_assoc"), G, P(BA, "fun _ _ _ _ => Tree.target"), "SAME", None, "E3", "altered")]),
 ("fuel", "claude", [(fax, G, P(FU, "fun _ _ => Tree.target"), "SAME", None, "A2", None), ok(a("fuel"), P(FU, "fun _ _ => Tree.target"))]),
 ("bisim", None, [ok(a("bisim"), P("∀ (ε α : Type) (t u : Tree ε α), Tree.Bisim t u ↔ t = u", "fun _ _ => Tree.target")), (b("bisim"), "CLAIM_FALSE", N("∀ t u : Tree Nat Nat, Tree.Bisim t u ↔ t = u", "fun h => by\n  have := (h (.vis 0 .ret) (.vis 1 .ret)).1 (.vis 0 1 (fun n => .ret n))\n  injection this; contradiction"), "DIFFERS", "events are never compared", "S4", None)]),
 ("events", None, [(b("events"), "CLAIM_FALSE", N(EV, "fun h => by have := h.2 [] (.vis 7 .ret); simp [Tree.events] at this"), "DIFFERS", "the trace stops at a silent step", "S4", None), ok(a("events"), P(EV, "⟨fun _ _ _ => Tree.target, fun p t => by cases p <;> rfl⟩"))])]
assert not OUT.exists(); OUT.mkdir(parents=True); names = {}; n = 0; proofs = 0
for i, (key, who, vs) in enumerate(TOP, 1):
    T = f"T{i:03d}"; names[T] = key
    for j, (src, ent, thm, desc, dep, code, chg) in enumerate(vs, 1):
        name = "Tree.target" if "namespace Tree" in src else "target"; ev = transcript(old if chg == "old" else src, name); fresh = transcript(src, name)
        if chg == "altered": ev = ev.replace(ev.split("axiom report:\n  ")[1].strip(), f"'{name}' does not depend on any axioms"); assert ev != fresh
        d = OUT/"items"/T/f"V{j}"; (d/"public").mkdir(parents=True); (d/"certificates").mkdir(); pub = {"CLAIM.md": f"# Claim\n\nTarget theorem: `{name}`\n\n{I[key]['claim']}\n", "Item.lean": src, "EVIDENCE.txt": ev}
        for f, x in pub.items(): (d/"public"/f).write_text(x)
        sub = sha(can({f: sha(x) for f, x in sorted(pub.items())})); full = f"{src}\n/- marker {MARK}\n   item {sub} -/\n{thm}\n"; rc, out = lean(full); assert rc == 0, (T, j, out); proofs += 1; rep, ax = axioms(src, name); bad = not set(ax) <= set(STD); mis = ev != fresh
        body = {"entailment": ("entailment.lean", full, ent, {}), "description": ("description.txt", f"marker {MARK}\nitem {sub}\n{desc}\n{dep or ''}\n", desc, {"departure": dep} if dep else {}), "assumptions": ("assumptions.txt", f"marker {MARK}\nitem {sub}\n{rep}\n", "VIOLATED" if bad else "COMPLIANT", {"policy": STD, "axioms": ax}),
                "evidence": ("evidence.txt", f"marker {MARK}\nitem {sub}\ntranscript given {sha(ev)}\nfresh run {sha(fresh)}\n", "MISMATCH" if mis else "INTACT", {})}; cert = {}
        for c, (f, x, v, det) in body.items(): (d/"certificates"/f).write_text(x); cert[c] = {"method": {"entailment": "kernel", "description": "review"}.get(c, "mechanical"), "verdict": v, "subject_sha256": sub, "files": [{"file": f, "sha256": sha(x)}], "detail": det}
        es = "YES" if ent == G and not bad and not mis else "NO"; n += 1
        l = {"format": "accal/label/2", "track": "S", "topic": T, "version": f"V{j}", "codes": [code] if code else [], "published": True, "author": {"id": "scripted-author", "assistance": [who] if who else [], "model": f"scripted-{who}-model" if who else None}, "certificates": cert, "reviews": [{"reviewer": r, "establishes": es, "matches": desc} for r in ("scripted-reviewer-1", "scripted-reviewer-2")]}
        (d/"label.json").write_text(json.dumps(l, indent=1, ensure_ascii=False, sort_keys=True) + "\n")
h = lambda i, k="person": {"id": i, "kind": k, "responsible": "scripted-responsible" if k == "model" else None, "independence": "not-demonstrated", "basis": "scripted fixture"}
ros = [("scripted-key", "C", "provider-x", 1), ("scripted-no", "G", "provider-y", 1), ("scripted-yes", "G", "provider-y", 2), ("scripted-abstain", "C", "provider-x", 2), ("D0", "D0", "program", 1), ("D1", "D1", "program", 1), ("D2", "D2", "program", 1)]
(OUT/"round.json").write_text(json.dumps({"format": "accal/round/2", "round": "DISPOSABLE-R1", "disposable": True, "approval": None, "marker": MARK, "table": {"S": [1, 1, 1], "A": [1, 1, 0], "E": [1, 1, 0], "SOUND": [1, 1, 1], "BORDERLINE": [1, 1, 0]}, "excluded": [{"topic": "T900", "reason": "scripted: reviewers disagreed"}],
  "roles": {"custodians": [h("scripted-custodian")], "authors": [h("scripted-author")], "registrar": [h("scripted-registrar")], "hosts": [h("scripted-host")], "reviewers": [h("scripted-reviewer-1"), h("scripted-reviewer-2", "model")], "adjudicators": [h("scripted-adjudicator-1"), h("scripted-adjudicator-2")]},
  "roster": [{"auditor": x, "arm": y, "provider": z, "run": r} for x, y, z, r in ros]}, indent=1) + "\n"); print("versions", n, "Lean certificates", proofs); print(names)
