/-! RLT-AC-001A stage A4. A finite, self-contained analogue of ITree: return, map, bind, equality.
It needs only Lean core. It is a small analogue for exercising checkers and is separate from the audited library. -/
inductive Mini (ε ρ : Type) : Type
  | ret (v : ρ)
  | tau (t : Mini ε ρ)
  | vis (e : ε) (k : Bool → Mini ε ρ)

namespace Mini
variable {ε α β γ : Type}

def map (f : α → β) : Mini ε α → Mini ε β
  | ret v => ret (f v)
  | tau t => tau (map f t)
  | vis e k => vis e (fun b => map f (k b))

def bind : Mini ε α → (α → Mini ε β) → Mini ε β
  | ret v, f => f v
  | tau t, f => tau (bind t f)
  | vis e k, f => vis e (fun b => bind (k b) f)

theorem map_ret (f : α → β) (v : α) : map f (ret v : Mini ε α) = ret (f v) := rfl
theorem bind_ret (v : α) (f : α → Mini ε β) : bind (ret v) f = f v := rfl
theorem bind_tau (t : Mini ε α) (f : α → Mini ε β) : bind (tau t) f = tau (bind t f) := rfl
end Mini
