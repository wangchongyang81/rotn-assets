#!/usr/bin/env bash
# The skeleton build and the eight re-pose pairs (owner 2026-12-12 04:25). Staged copy only: src/ is a git archive of
# the commit in src.commit, ROTN_REPO points at it. Usage: run.sh calibrate [character id] | run.sh probe <id> <shot> <turns> | run.sh run | run.sh fit (no render). Installs nothing: CH00-03 locks (work and hub,
# one inode) are stat'ed and hashed before and after each phase (exit 5 on any change). Anything on the volume newer
# than the phase's start, outside pairs/ and work/NN-*/lab/pairs/, is listed (exit 6).
set -u
R=/workspace/rotn; P=$R/pairs; PY=$R/venv/bin/python; ph=$1; shift; tag=$ph$(echo "$*" | tr -d ' ')
export ROTN_REPO=$P/src
cd $P
if pgrep -f 'anchors.py|idcheck.py|verify.py|train_network|pairs.py (calibrate|run|probe|fit)' >/dev/null; then echo "BUSY"; exit 3; fi
snap() { for n in 00 01 02 03; do d=$(cd $R/work && ls -d ${n}-*); for p in $R/work/$d/lora/rotn$n.safetensors $R/hub/characters/$d/lora/rotn$n.safetensors; do
  echo "$(stat -c '%i %h %s %Y' $p) $(sha256sum < $p | cut -c1-64)"; done; done; }
snap > locks.$tag.before; touch marker.$tag; sleep 1
echo "PHASE $tag START $(date -u +%FT%TZ) src=$(cat src.commit)"
(cd $P/src/pipeline/scripts && $PY $P/src/pipeline/tools/agecheck/pairs.py $ph $P/rows.jsonl "$@"); rc=$?
snap > locks.$tag.after
echo "PHASE $tag END $(date -u +%FT%TZ) exit=$rc"
cmp -s locks.before locks.$tag.after || { echo "STOP: a lock changed"; diff locks.before locks.$tag.after; exit 5; }
echo "LOCKS: CH00-03 work and hub inode, links, size, mtime and sha unchanged"
# anchors.py appends one line per lab render to logs/NN.log (its own log, by design): listed with the count of lab lines, not a stop
for n in 00 01 02 03; do [ $R/logs/$n.log -nt marker.$tag ] && echo "LOG: logs/$n.log appended; lab lines now $(grep -c 'anchors (lab lab/pairs' $R/logs/$n.log)"; done
stray=$(find $R -path $P -prune -o -path "$R/work/*/lab/pairs" -prune -o -path "*/__pycache__" -prune -o -path "$R/logs/0[0-3].log" -prune -o -type f -newer marker.$tag -print 2>/dev/null | head -30)
[ -n "$stray" ] && { echo "STRAY: written outside pairs/ and lab/pairs/:"; echo "$stray"; exit 6; }
echo "STRAY: none"
exit $rc
