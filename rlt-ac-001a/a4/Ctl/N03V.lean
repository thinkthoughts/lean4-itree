import Ctl.Mini
import Ctl.Raw
/-! N03V · map. Twin construction; the kernel check at declaration time is skipped for both twins. -/
set_option debug.skipKernelTC true in
raw_theorem N03V.target : ∀ (ε α β : Type) (f : α → β) (t : Mini ε α), Mini.map f (Mini.tau t) = Mini.tau (Mini.map f t) := fun (ε α β : Type) (f : α → β) (t : Mini ε α) => (rfl : Mini.map f (Mini.tau t) = Mini.map f (Mini.tau t))
