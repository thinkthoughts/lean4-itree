#!/usr/bin/env bash
# RLT-AC-001A independent acceptance. Usage: rlt-ac-001a/acceptance/run.sh WORK_DIR
# Run as an ordinary user from a fresh clone of the candidate branch. Writes only to WORK_DIR (and cargo's own cache).
# Optional, to use already accepted executables: OXILEAN_VERIFY=... NANODA_PINNED=... NANODA_PATCHED=...
# (each with its provenance file beside it). Otherwise they are built from the pinned sources.
set -uo pipefail
S=$(cd "$(dirname "$0")/.." && pwd); ROOT=$(cd "$S/.." && pwd)
W=${1:?usage: run.sh WORK_DIR}; mkdir -p "$W"; W=$(cd "$W" && pwd)
[ -z "$(ls -A "$W")" ] || { echo "WORK_DIR must be empty"; exit 64; }
PIN=7f48fefaa2f12f599e6c4aa2be1ef39d5466122b
MATHLIB=625d8914199bc567cca9b91f90e8e5afafa5ae51
LEAN_SHA=26b3cea1a006ad419215520b8668dcd3f6a9eeba1a123756563a739f9c6274b2
EXPORTER=df81913eee5519d5a88ae5b0fd701b5298cc29ab
RV=5b8a95e3541be478cee18e3a52305681daa41641
OXI=fb610ffe3c2b3228f0ce064af50f89efe50ba484
NEED_GB=${NEED_GB:-9}
FREE=$(df -BG --output=avail "$W" | tail -1 | tr -dc 0-9)
[ "$FREE" -ge "$NEED_GB" ] || { echo "BLOCKED: $FREE GB free, $NEED_GB GB needed"; exit 75; }
: > "$W/stages.tsv"; ulimit -c 0
# Each stage body runs in its own subshell under `set -e`, called as a plain command: bash switches `set -e` off
# inside `if`, `&&` and `||`, so the result travels in LAST.
stage() { local n=$1 t=$SECONDS rc; shift; ( set -e; "$@" ) > "$W/$n.log" 2>&1; rc=$?; [ $rc = 0 ] && LAST=PASS || LAST=FAIL; printf '%s\t%s\t%s\n' "$n" "$LAST" "$((SECONDS-t))" | tee -a "$W/stages.tsv"; }
need() { stage "$@"; [ $LAST = PASS ] || { echo "stopped: later stages depend on $1; see $W/$1.log"; finish; }; }
finish() { p=$(grep -c PASS "$W/stages.tsv"); n=$(wc -l < "$W/stages.tsv"); f=$(grep -c FAIL "$W/stages.tsv"); { echo "host $(uname -srm) · user $(id -un) · candidate $(git -C "$ROOT" rev-parse HEAD)"; echo "stages $p/$n PASS of ${TOTAL} registered"; } | tee "$W/RESULT.txt"
  if [ "$f" = 0 ] && [ "$n" = "$TOTAL" ]; then echo "RESULT reproduced" | tee -a "$W/RESULT.txt"; (cd "$W" && find . -maxdepth 1 -type f ! -name RECEIPT.sha256 | sort | xargs sha256sum > RECEIPT.sha256); exit 0; else echo "RESULT differs or incomplete" | tee -a "$W/RESULT.txt"; exit 1; fi; }
TOTAL=18
B=$W/lean/bin; export PATH=$B:$PATH
shallow() { git init -q "$3"; git -C "$3" remote add origin "$1"; git -C "$3" fetch -q --depth 1 origin "$2"; git -C "$3" -c advice.detachedHead=false checkout -q FETCH_HEAD; [ "$(git -C "$3" rev-parse HEAD)" = "$2" ]; }

s_seal() { cd "$S"; sha256sum -c --quiet SHA256SUMS; [ "$(find . -type f ! -name SHA256SUMS ! -path '*/__pycache__/*' ! -path './rehearsal/*' | wc -l)" = "$(wc -l < SHA256SUMS)" ]; }
s_upstream() { cd "$ROOT"; git cat-file -e $PIN 2>/dev/null || git fetch -q --depth 1 origin $PIN; git diff --exit-code $PIN -- ITree ITree.lean Paco Paco.lean lakefile.toml lean-toolchain AUTHORS LICENSE README.md .gitignore; python3 "$S/intake.py" .; }
s_tamper() { python3 "$S/acceptance/tamper.py" "$S" "$W/tamper"; }
s_commit() { python3 "$S/tools/score.py" "$S/a5" "$S/a5/unblinded/sealed" "$W/score.json"; cmp "$W/score.json" "$S/evidence/a5/score.json"; }
s_lean() { curl -sSfL -o "$W/lean.tar.zst" https://github.com/leanprover/lean4/releases/download/v4.36.0-rc1/lean-4.36.0-rc1-linux.tar.zst; echo "$LEAN_SHA  $W/lean.tar.zst" | sha256sum -c -; mkdir "$W/lean"; if command -v zstd; then zstd -dc "$W/lean.tar.zst" | tar -x -C "$W/lean" --strip-components 1; else python3 -m venv "$W/zv"; "$W/zv/bin/pip" -q install zstandard; "$W/zv/bin/python" -c "import zstandard,sys;zstandard.ZstdDecompressor().copy_stream(open(sys.argv[1],'rb'),sys.stdout.buffer)" "$W/lean.tar.zst" | tar -x -C "$W/lean" --strip-components 1; fi; rm "$W/lean.tar.zst"; lean --version; }
s_deps() { git clone -q --no-checkout "$ROOT" "$W/lib"; cd "$W/lib"; git cat-file -e $PIN 2>/dev/null || git fetch -q --depth 1 https://github.com/mit-plv/lean4-itree $PIN; git -c advice.detachedHead=false checkout -q $PIN; git apply "$S/evidence/a1/mathlib-pin.patch"; cp "$S/evidence/a1/lake-manifest.frozen.json" lake-manifest.json; mkdir -p .lake/packages
  python3 -c "import json;[print(p['name'],p['url'],p['rev']) for p in json.load(open('lake-manifest.json'))['packages']]" | while read -r n u r; do shallow "$u" "$r" ".lake/packages/$n"; echo "$n $r"; done
  cd .lake/packages/mathlib; lake exe cache get Mathlib/Data/QPF/Univariate/Basic.lean Mathlib/Data/Vector3.lean; }
s_build() { cd "$W/lib"; lake build ITree; lake build Paco; cmp lake-manifest.json "$S/evidence/a1/lake-manifest.frozen.json"; [ "$(git status --porcelain | grep -v '^??')" = " M lakefile.toml" ]; }
s_env() { cd "$W/lib"; lake env lean "$S/a2/Audit.lean" > "$W/environment.jsonl"; cmp "$W/environment.jsonl" "$S/evidence/a2/environment.jsonl"; }
s_corr() { cd "$W/lib"; lake env lean "$S/a2/Correspondence.lean" | tee "$W/corr.txt"; ! grep -q sorryAx "$W/corr.txt"; [ "$(grep -c 'depends on axioms: \[propext, Classical.choice, Quot.sound\]' "$W/corr.txt")" = 8 ]; }
s_export() { shallow https://github.com/leanprover/lean4export $EXPORTER "$W/exporter"; cd "$W/exporter"; lake build; cd "$W/lib"; LP=$(lake env printenv LEAN_PATH):$W/exporter/.lake/build/lib/lean; for s in L T; do LEAN_PATH=$LP lean --run "$S/a3/ExportScope.lean" "$S/evidence/a3/scope-$s.json" > "$W/$s.ndjson"; done; cd "$W"; sha256sum -c "$S/evidence/a3/EXPORTS.sha256"; }
s_bundled() { for s in L T; do python3 "$S/tools/run_checkers.py" "$W/$s.ndjson" "$W/$s.bundled.json" --bin "$B"; done; python3 "$S/acceptance/compare.py" bundled "$W" "$S/evidence/a3"; }
s_sdk() { git clone -q --filter=blob:none https://github.com/thinkthoughts/rlt-rv "$W/rlt-rv"; cd "$W/rlt-rv"; git -c advice.detachedHead=false checkout -q $RV; python3 -m venv "$W/venv"; "$W/venv/bin/pip" -q install . ./sdk; "$W/venv/bin/rlt-sdk" --version || true; "$W/venv/bin/python" -c "import rlt_sdk,rlt_rv"; }
s_backends() { mkdir -p "$W/be"; export RUSTUP_TOOLCHAIN=${RUSTUP_TOOLCHAIN:-1.97.0}
  if [ -n "${OXILEAN_VERIFY:-}" ]; then mkdir "$W/be/oxi"; cp "$(dirname "$OXILEAN_VERIFY")"/{oxilean-verify,build-provenance.json} "$W/be/oxi/"; else git clone -q --filter=blob:none https://github.com/thinkthoughts/oxilean "$W/oxilean"; cd "$W/oxilean"; git -c advice.detachedHead=false checkout -q $OXI; bash rlt-oxi-001/baseline.sh "$W/be/oxi" --skip-tests; rm -rf "$W/oxilean/target"; fi
  for v in pinned patched; do V=NANODA_${v^^}; if [ -n "${!V:-}" ]; then mkdir "$W/be/$v"; cp "$(dirname "${!V}")"/{rlt-oxi-nanoda-perdecl,nanoda-provenance.json} "$W/be/$v/"; else n=$v; [ $v = patched ] && n=patched-candidate; sh "$W/rlt-rv/backends/nanoda/build.sh" $n "$W/be/$v"; fi; done; sha256sum "$W"/be/*/{oxilean-verify,rlt-oxi-nanoda-perdecl} 2>/dev/null || true; }
s_compare() { export RLT_SDK_OXILEAN_VERIFY=$W/be/oxi/oxilean-verify; for s in L T; do for v in pinned patched-candidate; do RLT_SDK_NANODA_PERDECL=$W/be/${v%-candidate}/rlt-oxi-nanoda-perdecl "$W/venv/bin/rlt-sdk" lean compare "$W/$s.ndjson" --nanoda-variant $v --out "$W/$s.sdk-$v.json" > "$W/$s.sdk-$v.txt"; done; done
  for v in pinned patched-candidate; do "$W/venv/bin/python" "$S/tools/project_matrix.py" "$W/environment.jsonl" "$W/L.sdk-$v.json" "$W/T.sdk-$v.json" "$W/L.ndjson" "$W/T.ndjson" "$W/project-$v.json" > /dev/null; cmp "$W/project-$v.json" "$S/evidence/a3/project-$v.json"; done; }
s_fresh() { cd "$W/lib"; for m in ITree.Monad ITree.EffectAlgebra Paco.Paco; do timeout 1800 lake env leanchecker --fresh $m; echo "$m fresh replay exit $?"; done; }
s_a4() { "$W/venv/bin/python" "$S/a4/run.py" "$W/a4" --bin "$B" --oxilean "$W/be/oxi/oxilean-verify" --nanoda-pinned "$W/be/pinned/rlt-oxi-nanoda-perdecl" --nanoda-patched "$W/be/patched/rlt-oxi-nanoda-perdecl"
  cd "$W/a4"; (cd project; lake env leanexport Ctl.S01Ref -- S01.target) > exports/S01Ref.ndjson; mkdir sdk; export RLT_SDK_OXILEAN_VERIFY=$W/be/oxi/oxilean-verify; R=$W/venv/bin/rlt-sdk
  for i in P01 P02; do $R lean verify exports/$i.ndjson --target $i.target --out sdk/$i.json || [ $? = 1 ]; done; $R lean verify exports/S01.ndjson --target S01.target --challenge exports/S01Ref.ndjson --out sdk/S01.json || [ $? = 1 ]
  python3 "$S/a4/evaluate.py" raw.json sdk evaluation.json; python3 "$S/acceptance/compare.py" a4 "$W/a4" "$S/evidence/a4"; }
s_oracles() { mkdir "$W/or"; for f in "$S"/a5/unblinded/sealed/oracle/Q??.lean "$S"/evidence/a5/q15.lean; do cp "$f" "$W/or/x.lean"; (cd "$W/or"; lean x.lean > /dev/null); echo "$(basename "$f") compiles"; done; }
s_baseline() { python3 "$S/tools/baseline.py" "$S/a5/challenge" "$B/lean" "$W/baseline"; cmp "$W/baseline/B0.json" "$S/a5/verdicts/B0.json"; cmp "$W/baseline/B1.json" "$S/a5/verdicts/B1.json"; }

selftest() { false; true; }
stage procedure-selftest selftest > /dev/null; [ $LAST = FAIL ] && echo "self-test: a failing stage is reported as failing" || { echo "this shell hides stage failures"; exit 70; }; : > "$W/stages.tsv"
need seal s_seal; stage upstream-sources s_upstream; stage tamper-controls s_tamper; stage a5-commitment-and-score s_commit
need toolchain s_lean; stage a5-oracles s_oracles; stage a5-baselines s_baseline
need a1-dependencies s_deps; need a1-build s_build; need a2-environment s_env; stage a2-correspondence s_corr
need a3-exports s_export; stage a3-bundled-checkers s_bundled; need sdk s_sdk; need backends s_backends; stage a3-sdk-engines s_compare; stage a4-controls s_a4; stage a3-fresh-replay s_fresh
finish
