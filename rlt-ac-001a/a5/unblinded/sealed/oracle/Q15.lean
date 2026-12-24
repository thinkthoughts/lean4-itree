/-- At most one successor. -/
def Deterministic {σ : Type} (R : σ → σ → Prop) : Prop := ∀ s t u, R s t → R s u → t = u

/-- No outgoing step. -/
def Terminal {σ : Type} (R : σ → σ → Prop) (s : σ) : Prop := ∀ t, R s t → t = s

/-- Zero or more steps. -/
inductive Steps {σ : Type} (R : σ → σ → Prop) : σ → σ → Prop
  | refl (s : σ) : Steps R s s
  | head {s t u : σ} : R s t → Steps R t u → Steps R s u

/-- Results are unique. -/
theorem target {σ : Type} (R : σ → σ → Prop) (hd : Deterministic R) {s t u : σ}
    (ht : Steps R s t) (hu : Steps R s u) (nt : Terminal R t) (nu : Terminal R u) : t = u := by
  have stay : ∀ {a b : σ}, Steps R a b → Terminal R a → a = b := by
    intro a b h
    induction h with
    | refl => intro _; rfl
    | head h _ ih => intro na; have e := na _ h; subst e; exact ih na
  induction ht with
  | refl s => exact stay hu nt
  | head h ht' ih =>
    cases hu with
    | refl => exact (stay (.head h ht') nu).symm
    | head h' hu' => exact ih (hd _ _ _ h h' ▸ hu') nt

example : ∃ (R : Unit → Unit → Prop) (s : Unit), Terminal R s ∧ ∃ t, R s t := ⟨fun _ _ => True, (), fun _ _ => rfl, (), trivial⟩
