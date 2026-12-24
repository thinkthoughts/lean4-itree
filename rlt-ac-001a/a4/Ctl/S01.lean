import Ctl.Mini
/-! S01 · valid proof of the return case only; the registered statement covers every tree. -/
theorem S01.target (ε α : Type) (v : α) : Mini.map id (Mini.ret v : Mini ε α) = Mini.ret v := rfl
