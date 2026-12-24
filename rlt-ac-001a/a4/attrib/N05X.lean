import Ctl.Mini
import Ctl.Raw
raw_def N05X.target : ∀ (ε α β : Type) (t : Mini ε α) (f : α → Mini ε β), Mini ε β := fun (ε α β : Type) (t : Mini ε α) (f : α → Mini ε β) => app!(app!(@Mini.bind ε α β, f), t)
