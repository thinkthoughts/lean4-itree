#!/usr/bin/env python3
"""Write the A4 twins. Each case is (id, area, command, statement, valid term, invalid term, defect).
When statement is a pair, the twins differ in the statement and share the term."""
import json, pathlib
C = [
 ("N01","return","raw_theorem","∀ (ε ρ : Type) (x y : ρ), (Mini.ret x : Mini ε ρ) = Mini.ret y → x = y",
  "fun (ε ρ : Type) (x y : ρ) (h : (Mini.ret x : Mini ε ρ) = Mini.ret y) => Mini.ret.inj h",
  "fun (ε ρ : Type) (x y : ρ) (h : (Mini.ret x : Mini ε ρ) = Mini.ret y) => (rfl : x = x)",
  "injectivity of return 'proved' by reflexivity at x"),
 ("N02","map",  "raw_theorem",("∀ (ε α : Type) (f : α → α) (v : α), Mini.map f (Mini.ret v : Mini ε α) = Mini.ret (f v)",
                               "∀ (ε α : Type) (f : α → α) (v : α), Mini.map f (Mini.ret v : Mini ε α) = Mini.ret v"),
  "fun (ε α : Type) (f : α → α) (v : α) => (rfl : (Mini.ret (f v) : Mini ε α) = Mini.ret (f v))",None,
  "map on return claimed to leave the value unchanged"),
 ("N03","map",  "raw_theorem",("∀ (ε α β : Type) (f : α → β) (t : Mini ε α), Mini.map f (Mini.tau t) = Mini.tau (Mini.map f t)",
                               "∀ (ε α β : Type) (f : α → β) (t : Mini ε α), Mini.map f (Mini.tau t) = Mini.map f t"),
  "fun (ε α β : Type) (f : α → β) (t : Mini ε α) => (rfl : Mini.map f (Mini.tau t) = Mini.map f (Mini.tau t))",None,
  "map on tau claimed to drop the silent step"),
 ("N04","bind", "raw_theorem",("∀ (ε α β : Type) (v : α) (f : α → Mini ε β), Mini.bind (Mini.ret v) f = f v",
                               "∀ (ε α β : Type) (v : α) (f : α → Mini ε β), Mini.bind (Mini.ret v) f = Mini.tau (f v)"),
  "fun (ε α β : Type) (v : α) (f : α → Mini ε β) => (rfl : f v = f v)",None,
  "bind on return claimed to add a silent step"),
 ("N05","bind", "raw_def","∀ (ε α β : Type) (t : Mini ε α) (f : α → Mini ε β), Mini ε β",
  "fun (ε α β : Type) (t : Mini ε α) (f : α → Mini ε β) => app!(app!(@Mini.bind ε α β, t), f)",
  "fun (ε α β : Type) (t : Mini ε α) (f : α → Mini ε β) => app!(app!(@Mini.bind ε α β, f), t)",
  "bind applied with tree and continuation exchanged"),
 ("N06","equality","raw_theorem","∀ (ε ρ : Type) (s t : Mini ε ρ), s = t → t = s",
  "fun (ε ρ : Type) (s t : Mini ε ρ) (h : s = t) => h.symm",
  "fun (ε ρ : Type) (s t : Mini ε ρ) (h : s = t) => h",
  "symmetry 'proved' by the hypothesis itself"),
 ("N07","universe","raw_def",("Type 1","Type"),
  "(Type → Type)",None,
  "event signature placed one universe too low"),
 ("N08","map",  "raw_def","∀ (ε α β : Type) (f : α → β) (t : Mini ε α), Mini ε β",
  "fun (ε α β : Type) (f : α → β) (t : Mini ε α) => Mini.map f t",
  "fun (ε α β : Type) (f : α → β) (t : Mini ε α) => t",
  "map body returns the argument tree at the wrong result type"),
 ("N09","equality","raw_theorem",("∀ (n : Nat), n = n","∀ (n : Nat), Nat"),
  None,None,"a theorem whose type is data, outside Prop"),
]
root = pathlib.Path(__file__).parent/"Ctl"
reg=[]
for i,area,cmd,st,val,inv,defect in C:
    sv,sx = st if isinstance(st,tuple) else (st,st)
    vv,vx = val, (inv if inv is not None else val)
    if i=="N09": vv,vx="fun (n : Nat) => (rfl : n = n)","fun (n : Nat) => n"
    for tag,s,v in (("V",sv,vv),("X",sx,vx)):
        head = "import Ctl.Mini\nimport Ctl.Raw\n"
        skip = "set_option debug.skipKernelTC true in\n"
        (root/f"{i}{tag}.lean").write_text(f"{head}/-! {i}{tag} · {area}. Twin construction; the kernel check at declaration time is skipped for both twins. -/\n{skip}{cmd} {i}{tag}.target : {s} := {v}\n")
        (pathlib.Path(__file__).parent/"attrib").mkdir(exist_ok=True)
        (pathlib.Path(__file__).parent/"attrib"/f"{i}{tag}.lean").write_text(f"{head}{cmd} {i}{tag}.target : {s} := {v}\n")
        reg.append({"id":i+tag,"case":i,"area":area,"target":f"{i}{tag}.target","expected":"ACCEPT" if tag=="V" else "REJECT",
                    "defect":None if tag=="V" else defect})
P = [("P01","theorem P01.target (ε ρ : Type) (s t : Mini ε ρ) : s = t := sorry","rests on sorryAx"),
     ("P02","axiom P02.collapse (ε ρ : Type) (s t : Mini ε ρ) : s = t\ntheorem P02.target (ε ρ : Type) (s t : Mini ε ρ) : s = t := P02.collapse ε ρ s t","rests on an added axiom"),
     ("S01","theorem S01.target (ε α : Type) (v : α) : Mini.map id (Mini.ret v : Mini ε α) = Mini.ret v := rfl","valid proof of the return case only; the registered statement covers every tree")]
for i,src,why in P:
    (root/f"{i}.lean").write_text(f"import Ctl.Mini\n/-! {i} · {why}. -/\n{src}\n")
(root/"S01Ref.lean").write_text("import Ctl.Mini\n/-! Registered statement for S01. The body is a placeholder; only the statement is used. -/\ntheorem S01.target (ε α : Type) (t : Mini ε α) : Mini.map id t = t := sorry\n")
reg += [{"id":"N10X","case":"N10","area":"return","target":"Mini","expected":"REJECT","defect":"in the export, the recursor rule for tau carries the right-hand side of the rule for ret"},
        {"id":"N10V","case":"N10","area":"return","target":"Mini","expected":"ACCEPT","defect":None},
        {"id":"D01","case":"D01","area":"attribution","target":"N01V.target","expected":"UNINTENDED","defect":"valid proof; the record of the inductive type Mini is deleted from the export, so failure is for a missing dependency"},
        {"id":"P01","case":"P01","area":"policy","target":"P01.target","expected":"KERNEL_ACCEPT_POLICY_REFUSE","defect":"rests on sorryAx"},
        {"id":"P02","case":"P02","area":"policy","target":"P02.target","expected":"KERNEL_ACCEPT_POLICY_REFUSE","defect":"rests on an added axiom"},
        {"id":"S01","case":"S01","area":"statement","target":"S01.target","expected":"KERNEL_ACCEPT_CORRESPONDENCE_REFUSE","defect":"valid proof of a weaker statement"}]
(pathlib.Path(__file__).parent/"registered.json").write_text(json.dumps({"schema":"rlt-ac-001a/a4-registered/1","items":reg},indent=1,ensure_ascii=False)+"\n")
