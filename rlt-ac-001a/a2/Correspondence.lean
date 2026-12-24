import ITree
import Paco
/-! RLT-AC-001A, exploratory statement correspondence for lean4-itree at the upstream pin.
Every theorem here is ours. It records how the audited definitions relate to their descriptions. -/
namespace RLTAC
open ITree
universe u v w

/-- The three constructors are pairwise distinct (used by the library through a tactic, stated here). -/
theorem disjoint {ε : Type u → Type v} {ρ : Type w} :
    (∀ (r : ρ) (t : ITree ε ρ), ret r ≠ tau t) ∧
    (∀ (r : ρ) (α : Type u) (e : ε α) (k : α → ITree ε ρ), ret r ≠ vis e k) ∧
    (∀ (t : ITree ε ρ) (α : Type u) (e : ε α) (k : α → ITree ε ρ), tau t ≠ vis e k) := by
  refine ⟨?_, ?_, ?_⟩ <;> intros <;> intro h <;> itree_elim h

/-- Every tree is a return, a silent step or an event. -/
theorem exhaustive {ε : Type u → Type v} {ρ : Type w} (t : ITree ε ρ) :
    (∃ r, t = ret r) ∨ (∃ c, t = tau c) ∨ (∃ (α : Type u) (e : ε α) (k : α → ITree ε ρ), t = vis e k) :=
  dMatchOn (motive := fun t => (∃ r, t = ret r) ∨ (∃ c, t = tau c) ∨ (∃ (α : Type u) (e : ε α) (k : α → ITree ε ρ), t = vis e k)) t
    (fun r h => Or.inl ⟨r, h⟩) (fun c h => Or.inr (Or.inl ⟨c, h⟩)) (fun α e k h => Or.inr (Or.inr ⟨α, e, k, h⟩))

/-- `infTau` is the only tree equal to its own silent step. -/
theorem infTau_unique {ε : Type u → Type v} {ρ : Type w} (t : ITree ε ρ) (h : t = tau t) : t = infTau := by
  rw [← ieq_iff_eq]
  refine IEq.coinduct (fun a b => a = tau a ∧ b = tau b) ?_ t infTau ⟨h, infTau_eq⟩
  rintro a b ⟨ha, hb⟩
  rw [ha, hb]
  exact IEqF.tau a b ⟨ha, hb⟩

variable {ε : Type u → Type v} {ρ ι : Type w}

/-- The body of the library's `iter`, copied so that its `bindS` states can be named. -/
def loop (step : ι → ITree ε (IterState ι ρ)) (s : IterMode (ε := ε) (ρ := ρ) (ι := ι)) : ITree ε ρ :=
  .corec' (fun rec (s : IterMode) =>
    match s with
    | .bindS t =>
      match t.dest with
      | ⟨.ret v, _⟩ =>
        match v with
        | .done r => .inl <| ret r
        | .recur l => .inr <| tau' <| rec <| .bindS (step l)
      | ⟨.tau, c⟩ => .inr <| tau' <| rec <| .bindS <| c 0
      | ⟨.vis _ e, k⟩ => .inr <| vis' e <| fun a => rec <| .bindS <| k a
    | .iterS i => .inr <| tau' <| rec <| .bindS (step i)
  ) s

theorem iter_is_loop (step : ι → ITree ε (IterState ι ρ)) (i : ι) : iter step i = loop step (.iterS i) := rfl

theorem loop_iterS (step : ι → ITree ε (IterState ι ρ)) (i : ι) :
    loop step (.iterS i) = tau (loop step (.bindS (step i))) := by
  conv => lhs; simp only [loop]; rw [PFunctor.M.unfold_corec']
  prove_unfold_lemma
theorem loop_done (step : ι → ITree ε (IterState ι ρ)) (r : ρ) : loop step (.bindS (ret (.done r))) = ret r := by
  conv => lhs; simp only [loop]; rw [PFunctor.M.unfold_corec']
  rfl
theorem loop_recur (step : ι → ITree ε (IterState ι ρ)) (l : ι) :
    loop step (.bindS (ret (.recur l))) = tau (loop step (.bindS (step l))) := by
  conv => lhs; simp only [loop]; rw [PFunctor.M.unfold_corec']
  prove_unfold_lemma
theorem loop_tau (step : ι → ITree ε (IterState ι ρ)) (c : ITree ε (IterState ι ρ)) :
    loop step (.bindS (tau c)) = tau (loop step (.bindS c)) := by
  conv => lhs; simp only [loop]; rw [PFunctor.M.unfold_corec']
  prove_unfold_lemma
theorem loop_vis (step : ι → ITree ε (IterState ι ρ)) {α : Type u} (e : ε α) (k : α → ITree ε (IterState ι ρ)) :
    loop step (.bindS (vis e k)) = vis e (fun a => loop step (.bindS (k a))) := by
  conv => lhs; simp only [loop]; rw [PFunctor.M.unfold_corec']
  prove_unfold_lemma

/-- What follows one pass of the loop, in the library's own terms. -/
def after (step : ι → ITree ε (IterState ι ρ)) : IterState ι ρ → ITree ε ρ
  | .done r => ret r
  | .recur l => iter step l

theorem loop_eq_bind (step : ι → ITree ε (IterState ι ρ)) (t : ITree ε (IterState ι ρ)) :
    loop step (.bindS t) = ITree.bind t (after step) := by
  rw [← ieq_iff_eq]
  refine IEq.coinduct (fun a b => a = b ∨ ∃ t, a = loop step (.bindS t) ∧ b = ITree.bind t (after step)) ?_ _ _ (Or.inr ⟨t, rfl, rfl⟩)
  rintro a b (rfl | ⟨t, rfl, rfl⟩)
  · rcases exhaustive a with ⟨r, rfl⟩ | ⟨c, rfl⟩ | ⟨α, e, k, rfl⟩
    · exact IEqF.ret r
    · exact IEqF.tau c c (Or.inl rfl)
    · exact IEqF.vis e k k (fun _ => Or.inl rfl)
  · rcases exhaustive t with ⟨v, rfl⟩ | ⟨c, rfl⟩ | ⟨α, e, k, rfl⟩
    · cases v with
      | done r => rw [loop_done, bind_ret]; exact IEqF.ret r
      | recur l =>
        rw [loop_recur, bind_ret]
        show IEqF _ _ (iter step l)
        rw [iter_is_loop, loop_iterS]
        exact IEqF.tau _ _ (Or.inl rfl)
    · rw [loop_tau, bind_tau]; exact IEqF.tau _ _ (Or.inr ⟨c, rfl, rfl⟩)
    · rw [loop_vis, bind_vis]; exact IEqF.vis e _ _ (fun a => Or.inr ⟨k a, rfl, rfl⟩)

/-- The library's `iter`, unfolded once: a silent step, then the step, then either the result or `iter` again. -/
theorem iter_unfold (step : ι → ITree ε (IterState ι ρ)) (i : ι) :
    iter step i = tau (ITree.bind (step i) (after step)) := by
  rw [iter_is_loop, loop_iterS, loop_eq_bind]

/-- Exact relation to the Rocq library's `iter`. Any `c` with the Rocq defining equation (silent step inside the
continuation) gives the Lean `iter` once one silent step is put in front, as an equality of trees. -/
theorem iter_eq_tau_rocq (step : ι → ITree ε (IterState ι ρ)) (c : ι → ITree ε ρ)
    (hc : ∀ i, c i = ITree.bind (step i) (fun | .done r => ret r | .recur l => tau (c l))) (i : ι) :
    iter step i = tau (c i) := by
  rw [iter_is_loop, loop_iterS, hc i]
  congr 1
  rw [← ieq_iff_eq]
  refine IEq.coinduct (fun a b => a = b ∨ ∃ t, a = loop step (.bindS t) ∧
    b = ITree.bind t (fun | .done r => ret r | .recur l => tau (c l))) ?_ _ _ (Or.inr ⟨step i, rfl, rfl⟩)
  rintro a b (rfl | ⟨t, rfl, rfl⟩)
  · rcases exhaustive a with ⟨r, rfl⟩ | ⟨c, rfl⟩ | ⟨α, e, k, rfl⟩
    · exact IEqF.ret r
    · exact IEqF.tau c c (Or.inl rfl)
    · exact IEqF.vis e k k (fun _ => Or.inl rfl)
  · rcases exhaustive t with ⟨v, rfl⟩ | ⟨d, rfl⟩ | ⟨α, e, k, rfl⟩
    · cases v with
      | done r => rw [loop_done, bind_ret]; exact IEqF.ret r
      | recur l => rw [loop_recur, bind_ret]; exact IEqF.tau _ _ (Or.inr ⟨step l, rfl, hc l⟩)
    · rw [loop_tau, bind_tau]; exact IEqF.tau _ _ (Or.inr ⟨d, rfl, rfl⟩)
    · rw [loop_vis, bind_vis]; exact IEqF.vis e _ _ (fun a => Or.inr ⟨k a, rfl, rfl⟩)

/-- A loop that finishes in its first pass is a different tree from its result: one silent step remains. -/
theorem iter_done (r : ρ) (i : ι) : iter (ε := ε) (fun _ : ι => ret (.done r)) i = tau (ret r) := by
  rw [iter_unfold, bind_ret, after]
theorem iter_done_ne (r : ρ) (i : ι) : iter (ε := ε) (fun _ : ι => ret (.done r)) i ≠ ret r := by
  rw [iter_done]; intro h; exact disjoint.1 r _ h.symm

/-- Hence the Rocq defining equation, read with equality of trees, fails for the Lean `iter`. -/
theorem iter_not_rocq_equation (r : ρ) (i : ι) :
    ¬ ∀ (step : ι → ITree ε (IterState ι ρ)) (i : ι),
      iter step i = ITree.bind (step i) (fun | .done r => ret r | .recur l => tau (iter step l)) := by
  intro h
  have := h (fun _ => ret (.done r)) i
  rw [bind_ret] at this
  exact iter_done_ne r i this

#print axioms disjoint
#print axioms exhaustive
#print axioms infTau_unique
#print axioms loop_eq_bind
#print axioms iter_unfold
#print axioms iter_eq_tau_rocq
#print axioms iter_not_rocq_equation
#print axioms iter_done_ne
example {ε : Type → Type} : MonadIter (ITree.{0,0,1} ε) := inferInstance
example {ε : Type → Type} : Monad (ITree.{0,0,1} ε) := inferInstance
end RLTAC
