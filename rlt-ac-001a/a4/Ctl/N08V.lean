import Ctl.Mini
import Ctl.Raw
/-! N08V · map. Twin construction; the kernel check at declaration time is skipped for both twins. -/
set_option debug.skipKernelTC true in
raw_def N08V.target : ∀ (ε α β : Type) (f : α → β) (t : Mini ε α), Mini ε β := fun (ε α β : Type) (f : α → β) (t : Mini ε α) => Mini.map f t
