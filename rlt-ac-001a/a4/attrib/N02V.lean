import Ctl.Mini
import Ctl.Raw
raw_theorem N02V.target : ∀ (ε α : Type) (f : α → α) (v : α), Mini.map f (Mini.ret v : Mini ε α) = Mini.ret (f v) := fun (ε α : Type) (f : α → α) (v : α) => (rfl : (Mini.ret (f v) : Mini ε α) = Mini.ret (f v))
