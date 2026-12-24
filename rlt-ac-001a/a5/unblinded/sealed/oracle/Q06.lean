inductive Tree (ε ρ : Type) : Type
  | ret (v : ρ)
  | tau (t : Tree ε ρ)
  | vis (e : ε) (k : Nat → Tree ε ρ)

namespace Tree
variable {ε α β : Type}

/-- Apply `f` to every returned value; steps and events are kept. -/
def map (f : α → β) : Tree ε α → Tree ε β
  | ret v => ret (f v)
  | tau t => tau (map f t)
  | vis e k => vis e (fun n => map f (k n))

/-- Events met along a path of answers. Silent steps are passed over; the path gives the answer to each event. -/
def events : List Nat → Tree ε α → List ε
  | _, ret _ => []
  | p, tau t => events p t
  | [], vis e _ => [e]
  | n :: p, vis e k => e :: events p (k n)

/-- Mapping keeps the events. -/
theorem target (f : α → β) (p : List Nat) (t : Tree ε α) : events p (map f t) = events p t := by
  induction t generalizing p with
  | ret v => simp [map, events]
  | tau t ih => simp [map, events, ih]
  | vis e k ih => cases p with
    | nil => simp [map, events]
    | cons n p => simp [map, events, ih]

end Tree

example : Tree.events [1] (.tau (.vis 7 (fun n => .tau (.vis n .ret))) : Tree Nat Nat) = [7, 1] := rfl
