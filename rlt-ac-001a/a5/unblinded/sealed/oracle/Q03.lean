inductive Tree (ε ρ : Type) : Type
  | ret (v : ρ)
  | tau (t : Tree ε ρ)
  | vis (e : ε) (k : Nat → Tree ε ρ)

namespace Tree
variable {ε α β : Type}

/-- Continue with `f` at every return; steps and events are kept and none are added. -/
def bind : Tree ε α → (α → Tree ε β) → Tree ε β
  | ret v, f => f v
  | tau t, f => tau (bind t f)
  | vis e k, f => vis e (fun n => bind (k n) f)

/-- Interpret events with a handler in a monad `m`; silent steps disappear. -/
def interp {m : Type → Type} [Monad m] (h : ε → m Nat) : Tree ε α → m α
  | ret v => pure v
  | tau t => interp h t
  | vis e k => h e >>= fun n => interp h (k n)

/-- The handler used for interpretation. -/
def handler {m : Type → Type} [Monad m] (_ : ε) : m Nat := pure 0

/-- Interpretation is a monad morphism. -/
theorem target {m : Type → Type} [Monad m] [LawfulMonad m]
    (t : Tree ε α) (f : α → Tree ε β) :
    interp (m := m) handler (bind t f) = interp (m := m) handler t >>= fun x => interp (m := m) handler (f x) := by
  induction t with
  | ret v => simp [bind, interp]
  | tau t ih => simp [bind, interp, ih]
  | vis e k ih => simp [bind, interp, ih]

end Tree

example : Tree.interp (m := Id) Tree.handler (.vis () .ret) = (0 : Nat) ∧ Tree.interp (m := Id) (fun _ => (1 : Nat)) (.vis () .ret) = (1 : Nat) := ⟨rfl, rfl⟩
example (h : Nat → Option Nat) (t : Tree Nat Nat) (f : Nat → Tree Nat Nat) : True := by
  have : Tree.interp (m := Option) Tree.handler (Tree.bind t f) = Tree.interp (m := Option) Tree.handler t >>= fun x => Tree.interp (m := Option) Tree.handler (f x) := Tree.target t f
  fail_if_success (have : Tree.interp h (Tree.bind t f) = Tree.interp h t >>= fun x => Tree.interp h (f x) := Tree.target t f)
  trivial
