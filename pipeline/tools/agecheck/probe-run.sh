#!/usr/bin/env bash
# Three-point probe of the remaining face-34 cast (owner, 09:5x). Lab only, no draws, no controls, nothing to the cast file.
# Locks stat'ed and hashed before and after (exit 5 on change); anything on the volume newer than the start outside pairs/,
# ladder/, work/NN-*/lab/sweep/ and the logs is listed (exit 6). ROTN_PROBE_UNTIL=HH:MM is the planned stop (exit 8).
set -u
R=/workspace/rotn; P=$R/pairs; L=$R/ladder; PY=$R/venv/bin/python
export ROTN_REPO=$P/src ROTN_PAIRS_SHOTS=face-34
mkdir -p $L; cd $L
if pgrep -f 'anchors.py|idcheck.py|verify.py|train_network|pairs.py (calibrate|run|probe|fit)|ladder.py run|turnsweep.py (run|probe)' >/dev/null; then echo "BUSY"; exit 3; fi
snap() { for d in $(cd $R/work && ls -d [0-3][0-9]-*); do n=${d%%-*}; for p in $R/work/$d/lora/rotn$n.safetensors $R/hub/characters/$d/lora/rotn$n.safetensors; do
  [ -e $p ] && echo "$p $(stat -c '%i %h %s %Y' $p) $(sha256sum < $p | cut -c1-64)"; done; done; }
tag=probe$(date -u +%H%M); snap > locks.$tag.before; touch marker.$tag; sleep 1
echo "PHASE $tag START $(date -u +%FT%TZ) src=$(cat $P/src.commit) locks=$(wc -l < locks.$tag.before) until=${ROTN_PROBE_UNTIL:-none}"
(cd $P/src/pipeline/scripts && $PY $P/src/pipeline/tools/agecheck/turnsweep.py probe "$@"); rc=$?
snap > locks.$tag.after
echo "PHASE $tag END $(date -u +%FT%TZ) exit=$rc"
cmp -s locks.$tag.before locks.$tag.after || { echo "STOP: a lock changed"; diff locks.$tag.before locks.$tag.after; exit 5; }
echo "LOCKS: $(wc -l < locks.$tag.after) lock files, inode, links, size, mtime and sha unchanged"
stray=$(find $R -path $P -prune -o -path $L -prune -o -path "$R/work/*/lab/sweep" -prune -o -path "*/__pycache__" -prune -o -path "$R/logs/*.log" -prune -o -type f -newer marker.$tag -print 2>/dev/null | head -30)
[ -n "$stray" ] && { echo "STRAY: written outside pairs/, ladder/ and lab/sweep/:"; echo "$stray"; exit 6; }
echo "STRAY: none"
exit $rc
