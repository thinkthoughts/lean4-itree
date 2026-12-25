#!/usr/bin/env bash
# RLT-AC-001B-R1 infrastructure acceptance. Usage: run.sh WORK_DIR   (empty; everything is written there)
set -uo pipefail
S=$(cd "$(dirname "$0")/.." && pwd); ROOT=$(cd "$S/.." && pwd); W=${1:?usage: run.sh WORK_DIR}; mkdir -p "$W"; W=$(cd "$W" && pwd); [ -z "$(ls -A "$W")" ] || { echo "WORK_DIR must be empty"; exit 64; }
A1=faa1e54a05aa391f5eb154f3958e0489a5624dc9; B1=f276224d070de4dacdf26618dfbd0b7912d6aead; PIN=7f48fefaa2f12f599e6c4aa2be1ef39d5466122b; RV=5b8a95e3541be478cee18e3a52305681daa41641
LEAN_SHA=26b3cea1a006ad419215520b8668dcd3f6a9eeba1a123756563a739f9c6274b2; TOTAL=8; export PYTHONDONTWRITEBYTECODE=1
FREE=$(df -BG --output=avail "$W" | tail -1 | tr -dc 0-9); [ "$FREE" -ge 5 ] || { echo "BLOCKED: $FREE GB free, 5 GB needed"; exit 75; }
# bash switches `set -e` off inside `if`, `&&` and `||`; stages therefore run as plain commands and report through LAST
stage() { local n=$1 t=$SECONDS rc; shift; ( set -e; "$@" ) > "$W/$n.log" 2>&1; rc=$?; [ $rc = 0 ] && LAST=PASS || LAST=FAIL; printf '%s\t%s\t%s\n' "$n" "$LAST" "$((SECONDS-t))" | tee -a "$W/stages.tsv"; }
finish() { p=$(grep -c PASS "$W/stages.tsv"); { echo "host $(uname -srm) · user $(id -un) · candidate $(git -C "$ROOT" rev-parse HEAD)"; echo "stages $p of $TOTAL PASS"; [ "$p" = $TOTAL ] && echo "RESULT reproduced" || echo "RESULT differs or incomplete"; } | tee "$W/RESULT.txt"; [ "$p" = $TOTAL ]; exit $?; }
need() { stage "$@"; [ $LAST = PASS ] || { echo "stopped; see $W/$1.log"; finish; }; }
selftest() { false; true; }; stage selftest selftest > /dev/null; [ $LAST = FAIL ] || { echo "this shell hides failures"; exit 70; }; : > "$W/stages.tsv"
T="python3 $S/tools/accal.py"
s_seal() { cd "$S"; sha256sum -c --quiet SHA256SUMS; [ "$(find . -type f ! -name SHA256SUMS ! -path '*/__pycache__/*' ! -path './rehearsal/*' | wc -l)" = "$(wc -l < SHA256SUMS)" ]
  cd "$ROOT"; [ "$(git rev-parse HEAD:rlt-ac-001a)" = $A1 ]; [ "$(git rev-parse HEAD:rlt-ac-001b)" = $B1 ]; [ -z "$(git status --porcelain)" ]; git cat-file -e $PIN 2>/dev/null || git fetch -q --depth 1 origin $PIN; git diff --exit-code $PIN HEAD -- . ':!rlt-ac-001a' ':!rlt-ac-001b' ':!rlt-ac-001b-r1'; }
s_lean() { if [ -n "${LEAN:-}" ]; then mkdir -p "$W/lean/bin"; ln -s "$LEAN" "$W/lean/bin/lean"; else curl -sSfL -o "$W/l.tar.zst" https://github.com/leanprover/lean4/releases/download/v4.36.0-rc1/lean-4.36.0-rc1-linux.tar.zst; echo "$LEAN_SHA  $W/l.tar.zst" | sha256sum -c -; mkdir "$W/lean"
    if command -v zstd; then zstd -dc "$W/l.tar.zst"; else python3 -m venv "$W/zv"; "$W/zv/bin/pip" -q install zstandard; "$W/zv/bin/python" -c "import zstandard,sys;zstandard.ZstdDecompressor().copy_stream(open(sys.argv[1],'rb'),sys.stdout.buffer)" "$W/l.tar.zst"; fi | tar -x -C "$W/lean" --strip-components 1; rm "$W/l.tar.zst"; fi; "$W/lean/bin/lean" --version | grep 4.36.0-rc1; }
s_sdk() { git clone -q --filter=blob:none https://github.com/thinkthoughts/rlt-rv "$W/rlt-rv"; cd "$W/rlt-rv"; git -c advice.detachedHead=false checkout -q $RV; python3 -m venv "$W/venv"; "$W/venv/bin/pip" -q install . ./sdk; "$W/venv/bin/python" -c "from rlt_sdk.workspace._io import canonical"; }
s_fixtures() { python3 "$S/fixtures/build.py" "$W/lean/bin/lean" "$W/sealed"; cd "$W/sealed"; find . -type f | sort | xargs sha256sum | cmp - "$S/evidence/fixtures.sha256"; $T admit "$W/sealed"; }
s_vector() { python3 "$S/tools/draw_check.py" --vector "$S/controls/vector.json"; }
# `! command` never triggers `set -e`, so an expected refusal is checked for its code
refuses() { local c=$1 o; shift; if o=$("$@" 2>&1); then echo "accepted, though $c was expected: $*"; return 1; fi; case $o in "$c"*) echo "refused: $o";; *) echo "$o"; return 1;; esac; }
anchor() { python3 - "$1" "$2" <<'P'
import hashlib,json,pathlib,sys,datetime
d,o=pathlib.Path(sys.argv[1]),pathlib.Path(sys.argv[2]); a=json.loads(o.read_text()) if o.exists() else {"format":"accal/anchors/2","round":json.loads((d/"pool.json").read_text())["round"],"kept_at":"acceptance run","anchors":[]}
p=sorted((d/"ledger").glob("*.json"))[-1]; e=json.loads(p.read_text()); a["anchors"].append({"seq":e["seq"],"event":e["event"],"head":hashlib.sha256(p.read_bytes()).hexdigest(),"published":e["at"],"where":"acceptance run"}); o.write_text(json.dumps(a,indent=1)+"\n")
P
}
s_round() { R=$W/round; mkdir "$R"; cp -r "$W/sealed" "$R/sealed"; cd "$R"; $T commit-pool sealed public; $T register-pool public; anchor public anchors.json; refuses ORDER $T pack sealed public
  $T randomness public "$(python3 -c 'import secrets;print(secrets.token_hex(32))')" "acceptance run" --anchors anchors.json; refuses ORDER $T randomness public "$(python3 -c 'import secrets;print(secrets.token_hex(32))')" "again"
  $T pack sealed public; $T open public; python3 "$S/tools/deterministic.py" public/bundle.zip "$W/lean/bin/lean" arms scripted-host; for a in D0 D1 D2; do $T submit public arms/$a; done; refuses SUBMISSIONS_PENDING $T close public
  for a in scripted-key scripted-no scripted-yes scripted-abstain; do $T forfeit public $a not-run "no session in this test"; done; refuses ORDER $T reveal sealed public; $T close public; anchor public anchors.json; $T reveal sealed public; $T reconcile public early.json --anchors anchors.json; anchor public anchors.json
  $T verify public --anchors anchors.json; python3 "$S/tools/draw_check.py" public; $T reconcile public one.json --anchors anchors.json; $T reconcile public two.json --anchors anchors.json; cmp one.json two.json
  cp -r public cut; rm "$(ls cut/ledger/*.json | tail -1)"; refuses LEDGER_TRUNCATED $T verify cut --anchors anchors.json
  python3 -c "
import json; r=json.load(open('one.json')); e=json.load(open('early.json')); assert e['status']=='UNANCHORED' and e['unanchored_tail']==1
assert r['status']=='COMPLETE' and r['disposable'] and 'measures no auditor' in r['notice'] and len(r['forfeited'])==4 and set(r['auditors'])=={'D0','D1','D2'} and r['primary_contrast']=='NOT_AVAILABLE'
print('round complete')"; }
same() { python3 - "$1" "$2" <<'P'
import json,sys
a,b=(json.load(open(p)) for p in sys.argv[1:]); k="results" if "results" in a else "mutants"; f=lambda d:[(x["id"],x.get("observed"),x.get("result"),x.get("failed"),x.get("named_control_failed")) for x in d[k]]
assert f(a)==f(b), [x for x in zip(f(a),f(b)) if x[0]!=x[1]]; print(len(f(a)),"results agree with the sealed evidence")
P
}
s_controls() { "$W/venv/bin/python" "$S/controls/run.py" "$W/sealed" "$W/lean/bin/lean" "$W/controls.json" || true; same "$W/controls.json" "$S/evidence/controls.json"; }
s_mutants() { "$W/venv/bin/python" "$S/controls/mutants.py" "$W/sealed" "$W/lean/bin/lean" "$W/mutants.json"; same "$W/mutants.json" "$S/evidence/mutants.json"; }
stage seal s_seal; need lean s_lean; need sdk s_sdk; need fixtures s_fixtures; stage vector s_vector; stage round s_round; stage controls s_controls; stage mutants s_mutants; finish
