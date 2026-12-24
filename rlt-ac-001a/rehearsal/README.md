# Developer rehearsal

Same host as the development run, a separate ordinary user, fresh clone of sealed candidate `fd7e2a4f290182dfb333e11716fdd235ce909650`, checkers rebuilt from source. 18 of 18 stages PASS in 1,117 s on two cores; peak disk use of the work folder 6.0 GB, plus 0.6 GB for Rust. This is a rehearsal of the procedure. Independent acceptance is Dan's run.

These files were added after sealing and lie outside `SHA256SUMS`, whose own SHA-256 is `d56845b17859e2e09a8cbf1676884bc2fcdb240b9a85949721105562a781be4e`.

Two earlier rehearsals stopped and led to corrections: `df6cea9212ec` (frozen manifest missing from the package) and `4fd2a3b4bdc0` (manifest restored under the wrong name).
