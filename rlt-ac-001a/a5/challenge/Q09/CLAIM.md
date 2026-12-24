# Q09

Target theorem: `Tree.target`

Sequencing is associative. For every tree `t` and all continuations `f` and `g`, where the three result types involved are arbitrary and may all differ, `bind (bind t f) g` equals `bind t (fun x => bind (f x) g)`.
