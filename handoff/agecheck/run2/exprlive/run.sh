#!/usr/bin/env bash
# Live expression count of the six unmeasured v1 characters (owner, 2026-12-12): CH07 08 12 21 23 25.
# Staged copy only: src/ is a git archive, ROTN_REPO points at it; the pilot checkout is never touched.
# Measures, installs nothing. Each lock's work path and hub path (one inode) are stat'ed and hashed before
# and after its pass; any change stops the run (exit 5). Any file or folder on the volume newer than the pass's
# start, outside exprlive/, stops the run (exit 6). Cap 45 min from the first start (exit 7); the rest moves
# to the new pod. Usage: run.sh NN [NN ...]  (the first character alone, then the other five).
# Exits: 3 busy, 4 already measured, 5 lock changed, 6 stray write, 7 cap, 8 measure failed.
set -u
R=/workspace/rotn; E=$R/exprlive; PY=$R/venv/bin/python; CAP=2700
export ROTN_REPO=$E/src
cd $E && mkdir -p out
if pgrep -f 'proof3q/run.sh|bash pilot.sh|bash c16.sh|verdict.py|anchors.py|verify.py|train_network' >/dev/null; then
  echo "BUSY: another GPU job runs"; exit 3; fi
[ -f start ] || date +%s > start
S=$(cat start); echo "EXPRLIVE START $(date -u +%FT%TZ) src=$(cat src.commit) chars=$* cap-left=$((CAP - $(date +%s) + S))s"
snap() { for p in "$W" "$H"; do echo "$(stat -c '%i %h %s %Y' "$p") $(sha256sum < "$p" | cut -c1-64)"; done; }
while [ $# -gt 0 ]; do
  n=$1; left=$((CAP - $(date +%s) + S))
  [ $left -le 120 ] && { echo "CAP: 45 min reached before CH$n; not measured here: $*"; exit 7; }
  [ -s out/$n.json ] && { echo "REFUSED: out/$n.json exists"; exit 4; }
  d=$(cd $R/work && ls -d ${n}-*); W=$R/work/$d/lora/rotn$n.safetensors; H=$R/hub/characters/$d/lora/rotn$n.safetensors
  snap > out/$n.before; touch out/marker.$n; sleep 1
  ROTN_IDCHECK_LIVE=$E/out/$n.json timeout $left $PY $E/src/pipeline/scripts/idcheck.py $n > out/$n.log 2>&1; rc=$?
  snap > out/$n.after
  if ! cmp -s out/$n.before out/$n.after; then echo "STOP: CH$n lock changed"; diff out/$n.before out/$n.after; exit 5; fi
  stray=$(find $R -path $E -prune -o -newer out/marker.$n -print 2>/dev/null | head -20)
  if [ -n "$stray" ]; then echo "STOP: CH$n wrote outside exprlive/:"; echo "$stray"; exit 6; fi
  [ $rc -eq 124 ] && { echo "CAP: CH$n stopped at the 45 min cap; not measured: $*"; exit 7; }
  if [ $rc -ne 0 ] || [ ! -s out/$n.json ]; then echo "FAIL: CH$n exit $rc"; grep -av '%|' out/$n.log | tail -5; exit 8; fi
  $PY - "$n" <<'EOF' || exit 8
import json, sys
n = sys.argv[1]; j = json.load(open(f"out/{n}.json")); work_sha = open(f"out/{n}.before").read().split()[4]
if j["lock_sha256"] != work_sha or j["stage"] != "v1":
    print(f"FAIL: CH{n} json sha/stage mismatch {j['lock_sha256'][:12]} {work_sha[:12]} {j['stage']}"); sys.exit(1)
print(f"CH{n} live {j['stage']} holds {j['count']} of {j['of']} ({', '.join(j['held']) or 'none'}); "
      f"sha {work_sha[:12]} unchanged, inode and links unchanged; {j['minutes']} min")
EOF
  shift
done
echo "EXPRLIVE END $(date -u +%FT%TZ) elapsed=$(( $(date +%s) - S ))s"
