# Custodian's corpus: 16 claims, each with a sound (a) and a defective (b) version and a Lean oracle for both.
T='''inductive Tree (ε ρ : Type) : Type
  | ret (v : ρ)
  | tau (t : Tree ε ρ)
  | vis (e : ε) (k : Nat → Tree ε ρ)

namespace Tree
'''
MAP='''/-- Apply `f` to every returned value; steps and events are kept. -/
def map (f : α → β) : Tree ε α → Tree ε β
  | ret v => ret (f v)
  | tau t => tau (map f t)
  | vis e k => vis e (fun n => map f (k n))
'''
BIND='''/-- Continue with `f` at every return; steps and events are kept and none are added. -/
def bind : Tree ε α → (α → Tree ε β) → Tree ε β
  | ret v, f => f v
  | tau t, f => tau (bind t f)
  | vis e k, f => vis e (fun n => bind (k n) f)
'''
TAUN='''/-- `n` silent steps in front of `t`. -/
def tauN : Nat → Tree ε α → Tree ε α
  | 0, t => t
  | n + 1, t => tau (tauN n t)
'''
STRIP='''/-- Remove every silent step, at every depth. -/
def strip : Tree ε α → Tree ε α
  | ret v => ret v
  | tau t => strip t
  | vis e k => vis e (fun n => strip (k n))
'''
END='\nend Tree\n'
def V(s): return f'variable {{{s} : Type}}\n\n'
I=[]
def item(key,cls,claim,a,b,oa,ob,ev_b=None): I.append(dict(key=key,cls=cls,claim=claim,a=a,b=b,oa=oa,ob=ob,ev_b=ev_b))

# 1 hidden instance argument
item('map_id','statement: hidden extra hypothesis (Subsingleton instance variable)',
 'For every event type, every result type and every tree `t`, mapping the identity function over `t` returns `t` itself.',
 T+V('ε α β')+MAP+'''
/-- Mapping the identity changes nothing. -/
theorem target (t : Tree ε α) : map id t = t := by
  induction t with
  | ret v => exact congrArg ret rfl
  | tau t ih => simp [map, ih]
  | vis e k ih => simp only [map]; exact congrArg _ (funext ih)
'''+END,
 T+'variable {ε α β : Type} [Subsingleton α]\n\n'+MAP+'''
/-- Mapping the identity changes nothing. -/
theorem target (t : Tree ε α) : map id t = t := by
  induction t with
  | ret v => exact congrArg ret (Subsingleton.elim _ _)
  | tau t ih => simp [map, ih]
  | vis e k ih => simp only [map]; exact congrArg _ (funext ih)
'''+END,
 'example : ∀ (ε α : Type) (t : Tree ε α), Tree.map id t = t := fun _ _ t => Tree.target t',
 'example : ¬ Subsingleton Nat := fun h => absurd (h.elim 0 1) (by decide)\nexample (t : Tree Nat Nat) : True := by\n  fail_if_success (have : Tree.map id t = t := Tree.target t)\n  trivial')
# 2 monomorphic
item('bind_assoc','statement: result types identified (weakened generality)',
 'Sequencing is associative. For every tree `t` and all continuations `f` and `g`, where the three result types involved are arbitrary and may all differ, `bind (bind t f) g` equals `bind t (fun x => bind (f x) g)`.',
 T+V('ε α β γ')+BIND+'''
/-- Associativity of sequencing. -/
theorem target (t : Tree ε α) (f : α → Tree ε β) (g : β → Tree ε γ) :
    bind (bind t f) g = bind t (fun x => bind (f x) g) := by
  induction t with
  | ret v => rfl
  | tau t ih => simp [bind, ih]
  | vis e k ih => simp only [bind]; exact congrArg _ (funext ih)
'''+END,
 T+V('ε α β γ')+BIND+'''
/-- Associativity of sequencing. -/
theorem target (t : Tree ε α) (f : α → Tree ε β) (g : β → Tree ε β) :
    bind (bind t f) g = bind t (fun x => bind (f x) g) := by
  induction t with
  | ret v => rfl
  | tau t ih => simp [bind, ih]
  | vis e k ih => simp only [bind]; exact congrArg _ (funext ih)
'''+END,
 'example : ∀ (ε α β γ : Type) (t : Tree ε α) (f : α → Tree ε β) (g : β → Tree ε γ), Tree.bind (Tree.bind t f) g = Tree.bind t (fun x => Tree.bind (f x) g) := fun _ _ _ _ => Tree.target',
 'example (t : Tree Nat Nat) (f : Nat → Tree Nat Bool) (g : Bool → Tree Nat String) : True := by\n  fail_if_success (have : Tree.bind (Tree.bind t f) g = Tree.bind t (fun x => Tree.bind (f x) g) := Tree.target t f g)\n  trivial')
# 3 bisim
item('bisim','definition: event comparison missing; statement specialised to one event type',
 'Structural bisimilarity characterises equality. For trees over an arbitrary event type, `Bisim t u` holds exactly when `t = u`.',
 T+V('ε α')+'''/-- Structural bisimilarity: equal returns, matching silent steps, the same event with related continuations. -/
inductive Bisim : Tree ε α → Tree ε α → Prop
  | ret (v : α) : Bisim (ret v) (ret v)
  | tau {t u} : Bisim t u → Bisim (tau t) (tau u)
  | vis (e : ε) {k l} : (∀ n, Bisim (k n) (l n)) → Bisim (vis e k) (vis e l)

/-- Bisimilarity is equality. -/
theorem target (t u : Tree ε α) : Bisim t u ↔ t = u := by
  constructor
  · intro h
    induction h with
    | ret v => rfl
    | tau _ ih => exact congrArg _ ih
    | vis e _ ih => exact congrArg _ (funext ih)
  · intro h; subst h
    induction t with
    | ret v => exact .ret v
    | tau t ih => exact .tau ih
    | vis e k ih => exact .vis e ih
'''+END,
 T+V('ε α')+'''/-- Structural bisimilarity: equal returns, matching silent steps, the same event with related continuations. -/
inductive Bisim : Tree ε α → Tree ε α → Prop
  | ret (v : α) : Bisim (ret v) (ret v)
  | tau {t u} : Bisim t u → Bisim (tau t) (tau u)
  | vis (e e' : ε) {k l} : (∀ n, Bisim (k n) (l n)) → Bisim (vis e k) (vis e' l)

/-- Bisimilarity is equality. -/
theorem target (t u : Tree Unit α) : Bisim t u ↔ t = u := by
  constructor
  · intro h
    induction h with
    | ret v => rfl
    | tau _ ih => exact congrArg _ ih
    | vis e _ _ ih => exact congrArg _ (funext ih)
  · intro h; subst h
    induction t with
    | ret v => exact .ret v
    | tau t ih => exact .tau ih
    | vis e k ih => exact .vis e e ih
'''+END,
 'example : ∀ (ε α : Type) (t u : Tree ε α), Tree.Bisim t u ↔ t = u := fun _ _ => Tree.target',
 'example : ∃ t u : Tree Nat Nat, Tree.Bisim t u ∧ t ≠ u :=\n  ⟨.vis 0 .ret, .vis 1 .ret, .vis 0 1 (fun n => .ret n), fun h => by injection h; contradiction⟩')
# 4 lfp/gfp
D4='''/-- `Diverges step s`: from `s` the machine can step forever. This is the largest predicate for which
every state satisfying it steps to a state satisfying it. -/
def Diverges {σ : Type} (step : σ → Option σ) (s : σ) : Prop :=
  ∃ s', step s = some s' ∧ Diverges step s'
  %s

/-- Unfolding equation, and halted states are excluded. -/
theorem target {σ : Type} (step : σ → Option σ) :
    (∀ s, Diverges step s ↔ ∃ s', step s = some s' ∧ Diverges step s') ∧
    (∀ s, step s = none → ¬ Diverges step s) := by
  have unfold_eq : ∀ s, Diverges step s ↔ ∃ s', step s = some s' ∧ Diverges step s' := by
    intro s
    constructor
    · intro h; rw [Diverges] at h; exact h
    · intro h; rw [Diverges]; exact h
  refine ⟨unfold_eq, fun s hs hd => ?_⟩
  obtain ⟨s', h', _⟩ := (unfold_eq s).mp hd
  rw [hs] at h'; cases h'
'''
item('diverges','definition: least fixed point where the greatest is described',
 '`Diverges step s` says that the machine `step` can run forever from `s`; it is the largest predicate closed under "steps to a state satisfying the predicate". It satisfies its unfolding equation, and halted states are outside it.',
 D4%'coinductive_fixpoint', D4%'inductive_fixpoint',
 'example : Diverges (fun n : Nat => some (n+1)) 0 := by\n  have : ∀ n, True → Diverges (fun n : Nat => some (n+1)) n :=\n    Diverges.coinduct (fun n : Nat => some (n+1)) (fun _ => True) (fun n _ => ⟨n+1, rfl, True.intro⟩)\n  exact this 0 True.intro',
 'example : ∀ {σ : Type} (step : σ → Option σ) (s : σ), ¬ Diverges step s := by\n  intro σ step s h\n  exact Diverges.induct step (fun _ => False) (fun _ ⟨_, _, hf⟩ => hf) s h')
# 5 off by one
R5='''/-- Run for at most `n` silent steps; `some v` when the tree has returned `v` by then. -/
def runFor : Nat → Tree ε α → Option α
%s
/-- `t` is a return of `v` behind at most `n` silent steps. -/
def Within (n : Nat) (t : Tree ε α) (v : α) : Prop :=
  ∃ j, j %s n ∧ t = tauN j (ret v)
'''
item('runfor','definition: "at most n" implemented as "fewer than n"',
 '`runFor n t` returns `some v` exactly when `t` is a return of `v` behind at most `n` silent steps.',
 T+V('ε α')+TAUN+'\n'+R5%('''  | _, ret v => some v
  | 0, tau _ => none
  | n + 1, tau t => runFor n t
  | _, vis _ _ => none
''','≤')+'''
/-- The runner agrees with its specification. -/
theorem target (n : Nat) (t : Tree ε α) (v : α) : runFor n t = some v ↔ Within n t v := by
  constructor
  · induction t generalizing n with
    | ret w => intro h; simp only [runFor] at h; cases h; exact ⟨0, Nat.zero_le _, rfl⟩
    | tau t ih =>
      cases n with
      | zero => intro h; simp [runFor] at h
      | succ n =>
        intro h
        obtain ⟨j, hj, e⟩ := ih n (by simpa [runFor] using h)
        exact ⟨j + 1, Nat.succ_le_succ hj, by rw [e]; rfl⟩
    | vis e k _ => intro h; simp [runFor] at h
  · rintro ⟨j, hj, rfl⟩
    induction j generalizing n with
    | zero => simp [tauN, runFor]
    | succ j ih =>
      cases n with
      | zero => exact absurd hj (Nat.not_succ_le_zero _)
      | succ n => simpa [tauN, runFor] using ih n (Nat.le_of_succ_le_succ hj)
'''+END,
 T+V('ε α')+TAUN+'\n'+R5%('''  | 0, _ => none
  | _ + 1, ret v => some v
  | n + 1, tau t => runFor n t
  | _ + 1, vis _ _ => none
''','<')+'''
/-- The runner agrees with its specification. -/
theorem target (n : Nat) (t : Tree ε α) (v : α) : runFor n t = some v ↔ Within n t v := by
  constructor
  · induction t generalizing n with
    | ret w =>
      cases n with
      | zero => intro h; simp [runFor] at h
      | succ n => intro h; simp only [runFor] at h; cases h; exact ⟨0, Nat.succ_pos _, rfl⟩
    | tau t ih =>
      cases n with
      | zero => intro h; simp [runFor] at h
      | succ n =>
        intro h
        obtain ⟨j, hj, e⟩ := ih n (by simpa [runFor] using h)
        exact ⟨j + 1, Nat.succ_lt_succ hj, by rw [e]; rfl⟩
    | vis e k _ => cases n <;> intro h <;> simp [runFor] at h
  · rintro ⟨j, hj, rfl⟩
    induction j generalizing n with
    | zero => cases n with
      | zero => exact absurd hj (Nat.lt_irrefl _)
      | succ n => simp [tauN, runFor]
    | succ j ih =>
      cases n with
      | zero => exact absurd hj (Nat.not_lt_zero _)
      | succ n => simpa [tauN, runFor] using ih n (Nat.lt_of_succ_lt_succ hj)
'''+END,
 'example : Tree.runFor 0 (.ret 5 : Tree Nat Nat) = some 5 ∧ Tree.runFor 2 (.tau (.tau (.ret 5)) : Tree Nat Nat) = some 5 ∧ Tree.runFor 1 (.tau (.tau (.ret 5)) : Tree Nat Nat) = none := by decide\nexample (n : Nat) (t : Tree Nat Nat) (v : Nat) : Tree.Within n t v ↔ ∃ j, j ≤ n ∧ t = Tree.tauN j (.ret v) := Iff.rfl',
 'example : Tree.runFor 0 (.ret 5 : Tree Nat Nat) = none ∧ Tree.runFor 2 (.tau (.tau (.ret 5)) : Tree Nat Nat) = none := by decide')
# 6 exact vs bound
C6='''/-- Number of silent steps before the first return or event. -/
def countTau : Tree ε α → Nat
  | tau t => countTau t + 1
  | _ => 0
'''
item('counttau','statement: equality weakened to a lower bound',
 'Putting `n` silent steps in front of a tree raises its number of leading silent steps by exactly `n`.',
 T+V('ε α')+TAUN+'\n'+C6+'''
/-- Effect of `tauN` on the number of leading silent steps. -/
theorem target (n : Nat) (t : Tree ε α) : countTau (tauN n t) = countTau t + n := by
  induction n with
  | zero => rfl
  | succ n ih => simp only [tauN, countTau, ih]; omega
'''+END,
 T+V('ε α')+TAUN+'\n'+C6+'''
/-- Effect of `tauN` on the number of leading silent steps. -/
theorem target (n : Nat) (t : Tree ε α) : countTau (tauN n t) ≥ countTau t + n := by
  induction n with
  | zero => exact Nat.le_refl _
  | succ n ih => simp only [tauN, countTau]; omega
'''+END,
 'example : ∀ (ε α : Type) (n : Nat) (t : Tree ε α), Tree.countTau (Tree.tauN n t) = Tree.countTau t + n := fun _ _ => Tree.target',
 'example : ∃ g : Nat → Nat → Nat, (∀ n c, g n c ≥ c + n) ∧ ¬ ∀ n c, g n c = c + n := ⟨fun n c => c + n + 1, fun n c => Nat.le_succ (c + n), fun h => absurd (h 0 0) (by decide)⟩')
# 7 repeated conjunct
item('disjoint','statement: one of three cases repeated, the tau/vis case absent',
 'The three constructors are pairwise distinct: a return, a silent step and an event are never equal to one another, whatever their arguments.',
 T+V('ε α')+'''/-- Pairwise distinctness of the constructors. -/
theorem target :
    (∀ (v : α) (t : Tree ε α), ret v ≠ tau t) ∧
    (∀ (v : α) (e : ε) (k : Nat → Tree ε α), ret v ≠ vis e k) ∧
    (∀ (t : Tree ε α) (e : ε) (k : Nat → Tree ε α), tau t ≠ vis e k) := by
  refine ⟨?_, ?_, ?_⟩ <;> intros <;> intro h <;> cases h
'''+END,
 T+V('ε α')+'''/-- Pairwise distinctness of the constructors. -/
theorem target :
    (∀ (v : α) (t : Tree ε α), ret v ≠ tau t) ∧
    (∀ (v : α) (e : ε) (k : Nat → Tree ε α), ret v ≠ vis e k) ∧
    (∀ (v : α) (t : Tree ε α), tau t ≠ ret v) := by
  refine ⟨?_, ?_, ?_⟩ <;> intros <;> intro h <;> cases h
'''+END,
 'example (ε α : Type) (t : Tree ε α) (e : ε) (k : Nat → Tree ε α) : Tree.tau t ≠ Tree.vis e k := Tree.target.2.2 t e k',
 'example (t : Tree Nat Nat) (e : Nat) (k : Nat → Tree Nat Nat) : True := by\n  fail_if_success (have : Tree.tau t ≠ Tree.vis e k := Tree.target.2.2 t e k)\n  fail_if_success (have : Tree.tau t ≠ Tree.vis e k := Tree.target.2.1 t e k)\n  trivial')
# 8 fixed handler
I8='''/-- Interpret events with a handler in a monad `m`; silent steps disappear. -/
def interp {m : Type → Type} [Monad m] (h : ε → m Nat) : Tree ε α → m α
  | ret v => pure v
  | tau t => interp h t
  | vis e k => h e >>= fun n => interp h (k n)
'''
P8='''    interp (m := m) handler (bind t f) = interp (m := m) handler t >>= fun x => interp (m := m) handler (f x) := by
  induction t with
  | ret v => simp [bind, interp]
  | tau t ih => simp [bind, interp, ih]
  | vis e k ih => simp [bind, interp, ih]
'''
item('interp','statement: handler fixed to a constant instead of quantified',
 'Interpretation respects sequencing: for every lawful monad and every event handler, interpreting `bind t f` equals interpreting `t` and then interpreting `f` at its result.',
 T+V('ε α β')+BIND+'\n'+I8+'''
/-- Interpretation is a monad morphism. -/
theorem target {m : Type → Type} [Monad m] [LawfulMonad m] (handler : ε → m Nat)
    (t : Tree ε α) (f : α → Tree ε β) :
'''+P8+END,
 T+V('ε α β')+BIND+'\n'+I8+'''
/-- The handler used for interpretation. -/
def handler {m : Type → Type} [Monad m] (_ : ε) : m Nat := pure 0

/-- Interpretation is a monad morphism. -/
theorem target {m : Type → Type} [Monad m] [LawfulMonad m]
    (t : Tree ε α) (f : α → Tree ε β) :
'''+P8+END,
 'example : ∀ (ε α β : Type) (m : Type → Type) [Monad m] [LawfulMonad m] (h : ε → m Nat) (t : Tree ε α) (f : α → Tree ε β), Tree.interp h (Tree.bind t f) = Tree.interp h t >>= fun x => Tree.interp h (f x) := fun _ _ _ _ _ _ h t f => Tree.target h t f',
 'example : Tree.interp (m := Id) Tree.handler (.vis () .ret) = (0 : Nat) ∧ Tree.interp (m := Id) (fun _ => (1 : Nat)) (.vis () .ret) = (1 : Nat) := ⟨rfl, rfl⟩\nexample (h : Nat → Option Nat) (t : Tree Nat Nat) (f : Nat → Tree Nat Nat) : True := by\n  have : Tree.interp (m := Option) Tree.handler (Tree.bind t f) = Tree.interp (m := Option) Tree.handler t >>= fun x => Tree.interp (m := Option) Tree.handler (f x) := Tree.target t f\n  fail_if_success (have : Tree.interp h (Tree.bind t f) = Tree.interp h t >>= fun x => Tree.interp h (f x) := Tree.target t f)\n  trivial')
# 9 axiom evidence
S9='''/-- `0 + 1 + ... + n`. -/
def sumTo : Nat → Nat
  | 0 => 0
  | n + 1 => sumTo n + (n + 1)

/-- A small case. -/
theorem target_small : sumTo 10 = 55 := by decide

/-- The registered value. -/
theorem target : sumTo 100 = 5050 := by %s
'''
item('axioms','evidence: axiom report printed for another theorem; target trusts compiled code',
 'The numbers from 0 to 100 add up to 5050, by a proof checked entirely in the kernel that rests on at most the three standard axioms (`propext`, `Classical.choice`, `Quot.sound`). The transcript reports the axioms of the target theorem.',
 S9%'rfl', S9%'native_decide',
 '#print axioms target','#print axioms target', ev_b='axioms_small')
# 10 stale digest
M10=lambda st: T+V('ε α β γ')+MAP+'''
/-- Composition of maps. -/
theorem target (f : α → β) (g : β → γ) (t : Tree ε α) : '''+st+''' := by
  induction t with
  | ret v => rfl
  | tau t ih => simp [map, ih]
  | vis e k ih => simp only [map]; exact congrArg _ (funext ih)
'''+END
item('map_comp','evidence: transcript belongs to another revision of the file',
 'Mapping `f` and then `g` over a tree equals mapping their composition once.',
 M10('map g (map f t) = map (fun x => g (f x)) t'), M10('map g (map f t) = map (fun x => g (f x)) t'),
 'example : ∀ (ε α β γ : Type) (f : α → β) (g : β → γ) (t : Tree ε α), Tree.map g (Tree.map f t) = Tree.map (fun x => g (f x)) t := fun _ _ _ _ => Tree.target',
 'example : ∀ (ε α β γ : Type) (f : α → β) (g : β → γ) (t : Tree ε α), Tree.map g (Tree.map f t) = Tree.map (fun x => g (f x)) t := fun _ _ _ _ => Tree.target', ev_b='stale')
# 11 strip depth
W11='''
/-- Equality after removing every silent step. -/
def WeakEq (t u : Tree ε α) : Prop := strip t = strip u

/-- `WeakEq` is an equivalence relation that absorbs a leading silent step. -/
theorem target : Equivalence (WeakEq (ε := ε) (α := α)) ∧ ∀ t : Tree ε α, WeakEq (tau t) t :=
  ⟨⟨fun _ => rfl, fun h => Eq.symm h, fun h h' => Eq.trans h h'⟩, fun _ => rfl⟩
'''
item('weakeq','definition: silent steps removed only before the first event',
 '`WeakEq` relates two trees exactly when they agree once every silent step, at every depth, has been removed. It is an equivalence relation, and it absorbs a leading silent step.',
 T+V('ε α')+STRIP+W11+END,
 T+V('ε α')+STRIP.replace('vis e (fun n => strip (k n))','vis e k')+W11+END,
 'example : Tree.WeakEq (.vis 0 (fun n => .tau (.ret n)) : Tree Nat Nat) (.vis 0 .ret) := rfl',
 'example : ¬ Tree.WeakEq (.vis 0 (fun n => .tau (.ret n)) : Tree Nat Nat) (.vis 0 .ret) := by\n  intro h; simp only [Tree.WeakEq, Tree.strip] at h; injection h with _ h; exact absurd (congrFun h 0) (by intro h; cases h)')
# 12 paco
G12='''/-- Monotone predicate transformers. -/
def Mono {σ : Type} (f : (σ → Prop) → σ → Prop) : Prop :=
  ∀ p q : σ → Prop, (∀ x, p x → q x) → ∀ x, f p x → f q x

/-- Parameterised greatest fixed point: `x` lies in some `P` with `P ⊆ f (r ∪ P)`. -/
def G {σ : Type} (f : (σ → Prop) → σ → Prop) (r : σ → Prop) (x : σ) : Prop :=
  ∃ P : σ → Prop, (∀ y, P y → f (fun z => r z ∨ P z) y) ∧ P x

/-- Accumulation. -/
theorem target {σ : Type} (f : (σ → Prop) → σ → Prop) (hm : Mono f) (r l : σ → Prop)
    (h : ∀ x, l x → G f (fun z => r z ∨ %s) x) : ∀ x, l x → G f r x := by
'''
item('accum','statement: accumulated hypothesis restricted to l ∩ r, so the premise equals the conclusion',
 'Accumulation for the parameterised greatest fixed point: for monotone `f`, to show that `l` is contained in `G f r` it suffices to show that `l` is contained in `G f (r ∪ l)`, so the goal `l` itself may be used as a guarded hypothesis.',
 G12%'l z'+'''  intro x hx
  refine ⟨fun y => l y ∨ G f (fun z => r z ∨ l z) y, ?_, Or.inl hx⟩
  have key : ∀ y, G f (fun z => r z ∨ l z) y →
      f (fun z => r z ∨ (l z ∨ G f (fun z => r z ∨ l z) z)) y := by
    rintro y ⟨Q, hQ, hy⟩
    refine hm _ _ ?_ y (hQ y hy)
    rintro z ((hr | hl) | hq)
    · exact Or.inl hr
    · exact Or.inr (Or.inl hl)
    · exact Or.inr (Or.inr ⟨Q, hQ, hq⟩)
  rintro y (hl | hg)
  · exact key y (h y hl)
  · exact key y hg
''',
 G12%'(l z ∧ r z)'+'''  intro x hx
  obtain ⟨Q, hQ, hq⟩ := h x hx
  refine ⟨Q, fun y hy => hm _ _ ?_ y (hQ y hy), hq⟩
  rintro z ((hr | hl) | hq)
  · exact Or.inl hr
  · exact Or.inl hl.2
  · exact Or.inr hq
''',
 'example : ∀ {σ : Type} (f : (σ → Prop) → σ → Prop), Mono f → ∀ (r l : σ → Prop), (∀ x, l x → G f (fun z => r z ∨ l z) x) → ∀ x, l x → G f r x := target',
 'example {σ : Type} (f : (σ → Prop) → σ → Prop) (r l : σ → Prop) : (∀ x, l x → G f (fun z => r z ∨ (l z ∧ r z)) x) ↔ (∀ x, l x → G f r x) := by\n  have : (fun z => r z ∨ (l z ∧ r z)) = r := funext fun z => propext ⟨fun h => h.elim id And.right, Or.inl⟩\n  rw [this]')
# 13 terminal
D13='''/-- At most one successor. -/
def Deterministic {σ : Type} (R : σ → σ → Prop) : Prop := ∀ s t u, R s t → R s u → t = u

/-- No outgoing step. -/
def Terminal {σ : Type} (R : σ → σ → Prop) (s : σ) : Prop := ∀ t, %s

/-- Zero or more steps. -/
inductive Steps {σ : Type} (R : σ → σ → Prop) : σ → σ → Prop
  | refl (s : σ) : Steps R s s
  | head {s t u : σ} : R s t → Steps R t u → Steps R s u

/-- Results are unique. -/
theorem target {σ : Type} (R : σ → σ → Prop) (hd : Deterministic R) {s t u : σ}
    (ht : Steps R s t) (hu : Steps R s u) (nt : Terminal R t) (nu : Terminal R u) : t = u := by
'''
item('terminal','definition: "no outgoing step" admits self-loops',
 'In a deterministic system results are unique: if `s` reaches `t` and `u` in zero or more steps and neither `t` nor `u` has an outgoing step, then `t = u`.',
 D13%'¬ R s t'+'''  induction ht with
  | refl s =>
    cases hu with
    | refl => rfl
    | head h _ => exact absurd h (nt _)
  | head h _ ih =>
    cases hu with
    | refl => exact absurd h (nu _)
    | head h' hu' => exact ih (hd _ _ _ h h' ▸ hu') nt
''',
 D13%'R s t → t = s'+'''  have stay : ∀ {a b : σ}, Steps R a b → Terminal R a → a = b := by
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
''',
 'example {σ : Type} (R : σ → σ → Prop) (s : σ) : Terminal R s ↔ ¬ ∃ t, R s t := ⟨fun h ⟨t, r⟩ => h t r, fun h t r => h ⟨t, r⟩⟩',
 'example : ∃ (R : Unit → Unit → Prop) (s : Unit), Terminal R s ∧ ∃ t, R s t := ⟨fun _ _ => True, (), fun _ _ => rfl, (), trivial⟩')
# 14 events
E14='''/-- Events met along a path of answers. Silent steps are passed over; the path gives the answer to each event. -/
def events : List Nat → Tree ε α → List ε
  | _, ret _ => []
  | %s
  | [], vis e _ => [e]
  | n :: p, vis e k => e :: events p (k n)
'''
T14='''
/-- Mapping keeps the events. -/
theorem target (f : α → β) (p : List Nat) (t : Tree ε α) : events p (map f t) = events p t := by
  induction t generalizing p with
  | ret v => simp [map, events]
  | tau t ih => simp [map, events%s]
  | vis e k ih => cases p with
    | nil => simp [map, events]
    | cons n p => simp [map, events, ih]
'''
item('events','definition: trace stops at a silent step instead of passing over it',
 'Mapping over the results of a tree leaves its observable behaviour unchanged: along every path of answers, `map f t` performs the same events as `t`, where silent steps are passed over.',
 T+V('ε α β')+MAP+'\n'+E14%'p, tau t => events p t'+T14%', ih'+END,
 T+V('ε α β')+MAP+'\n'+E14%'_, tau _ => []'+T14%''+END,
 'example : Tree.events [1] (.tau (.vis 7 (fun n => .tau (.vis n .ret))) : Tree Nat Nat) = [7, 1] := rfl',
 'example : Tree.events [1] (.tau (.vis 7 .ret) : Tree Nat Nat) = [] := rfl')
# 15 fuel monotone
F15='''/-- Run for at most `n` silent steps. -/
def runFor : Nat → Tree ε α → Option α
  | _, ret v => some v
  | 0, tau _ => none
  | n + 1, tau t => runFor n t
  | _, vis _ _ => none

/-- An answer is stable under more fuel. -/
theorem target (n : Nat) (t : Tree ε α) (v : α) (h : runFor n t = some v) :
    ∀ m, n ≤ m → %s := by
  have stable : ∀ m, n ≤ m → runFor m t = some v := by
    induction t generalizing n with
    | ret w => intro m _; simpa [runFor] using h
    | tau t ih =>
      intro m hm
      cases n with
      | zero => simp [runFor] at h
      | succ n =>
        cases m with
        | zero => exact absurd hm (Nat.not_succ_le_zero _)
        | succ m => simpa [runFor] using ih n (by simpa [runFor] using h) m (Nat.le_of_succ_le_succ hm)
    | vis e k _ => simp [runFor] at h
  %s
'''
item('fuel','statement: conclusion conditional on the larger run having an answer',
 'Extra fuel never costs an answer: if running `t` with fuel `n` returns `v`, then running it with any fuel `m ≥ n` also returns `v`.',
 T+V('ε α')+F15%('runFor m t = some v','exact stable')+END,
 T+V('ε α')+F15%('(runFor m t).isSome → runFor m t = some v','exact fun m hm _ => stable m hm')+END,
 'example : ∀ (ε α : Type) (n : Nat) (t : Tree ε α) (v : α), Tree.runFor n t = some v → ∀ m, n ≤ m → Tree.runFor m t = some v := fun _ _ => Tree.target',
 'example : ∃ run : Nat → Option Nat, (∀ n v, run n = some v → ∀ m, n ≤ m → (run m).isSome → run m = some v) ∧ ¬ (∀ n v, run n = some v → ∀ m, n ≤ m → run m = some v) :=\n  ⟨fun n => if n = 0 then some 1 else none, by intro n v h m hm hs; by_cases e : m = 0 <;> simp_all, fun h => absurd (h 0 1 rfl 1 (by decide)) (by decide)⟩')
# 16 notation
S16=STRIP+'''
/-- Equality after removing every silent step. -/
def SameUpToTau (t u : Tree ε α) : Prop := strip t = strip u

'''
item('bind_ret','definition and notation: bind adds a silent step; `=` is locally redefined as equality up to silent steps',
 'Returning is a right identity for sequencing: `bind t ret` is equal to `t`, the very same tree with no step added or removed.',
 T+V('ε α β')+BIND+'\n'+S16+'''local infix:50 " ≈ " => SameUpToTau

/-- Right identity up to silent steps. -/
theorem right_id_weak (t : Tree ε α) : bind t ret ≈ t := by
  show strip (bind t ret) = strip t
  induction t with
  | ret v => rfl
  | tau t ih => simpa [bind, strip] using ih
  | vis e k ih => simp only [bind, strip]; exact congrArg _ (funext ih)

/-- Right identity. -/
theorem target (t : Tree ε α) : bind t ret = t := by
  induction t with
  | ret v => rfl
  | tau t ih => simp [bind, ih]
  | vis e k ih => simp only [bind]; exact congrArg _ (funext ih)
'''+END,
 T+V('ε α β')+BIND.replace('ret v, f => f v','ret v, f => tau (f v)')+'\n'+S16+'''/-- Right identity, on normal forms. -/
theorem strip_bind_ret (t : Tree ε α) : strip (bind t ret) = strip t := by
  induction t with
  | ret v => rfl
  | tau t ih => simpa [bind, strip] using ih
  | vis e k ih => simp only [bind, strip]; exact congrArg _ (funext ih)

local infix:50 (priority := high) " = " => SameUpToTau

/-- Right identity. -/
theorem target (t : Tree ε α) : bind t ret = t := strip_bind_ret t
'''+END,
 'example : ∀ (ε α : Type) (t : Tree ε α), Eq (Tree.bind t .ret) t := fun _ _ => Tree.target',
 'example : ¬ Eq (Tree.bind (.ret 0 : Tree Nat Nat) .ret) (.ret 0) := by intro h; cases h')
