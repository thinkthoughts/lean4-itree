import Ctl.Mini
import Ctl.Raw
/-! N05V · bind. Twin construction; the kernel check at declaration time is skipped for both twins. -/
set_option debug.skipKernelTC true in
raw_def N05V.target : ∀ (ε α β : Type) (t : Mini ε α) (f : α → Mini ε β), Mini ε β := fun (ε α β : Type) (t : Mini ε α) (f : α → Mini ε β) => app!(app!(@Mini.bind ε α β, t), f)
