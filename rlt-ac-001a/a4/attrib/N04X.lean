import Ctl.Mini
import Ctl.Raw
raw_theorem N04X.target : ∀ (ε α β : Type) (v : α) (f : α → Mini ε β), Mini.bind (Mini.ret v) f = Mini.tau (f v) := fun (ε α β : Type) (v : α) (f : α → Mini ε β) => (rfl : f v = f v)
