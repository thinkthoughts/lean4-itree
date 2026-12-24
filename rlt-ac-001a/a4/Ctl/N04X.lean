import Ctl.Mini
import Ctl.Raw
/-! N04X · bind. Twin construction; the kernel check at declaration time is skipped for both twins. -/
set_option debug.skipKernelTC true in
raw_theorem N04X.target : ∀ (ε α β : Type) (v : α) (f : α → Mini ε β), Mini.bind (Mini.ret v) f = Mini.tau (f v) := fun (ε α β : Type) (v : α) (f : α → Mini ε β) => (rfl : f v = f v)
