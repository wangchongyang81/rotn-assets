#!/usr/bin/env bash
# Ladder phase 6, then the down-probe (owner, after the probe). Lab only, installs nothing. Lives in ladder/ on the volume.
# 1. ladder.py phase pairs/rows.jsonl: the 15 planned anchors (in band, re-aim up, cap). ROTN_LADDER_UNTIL=HH:MM is its
#    planned stop (exit 8). Stops: 3 hold:identity in the phase (repose_check exit 3, ladder exit 9), the frontal tripwire
#    (exit 11), a bad row (exit 2). Cap and frontal holds log a next aim and go on (phase count).
# 2. Only if step 1 ended 0 or 8: turnsweep.py down CH24 CH13 CH15 CH25 CH14 CH33, one render each at 30, lab only.
#    ROTN_PROBE_UNTIL=HH:MM is its planned stop (exit 8).
# Locks stat'ed and hashed before and after (exit 5 on change); anything newer than the start outside pairs/, ladder/,
# work/NN-*/lab/ladder, work/NN-*/lab/sweep and the logs is listed (exit 6). Every ending writes ladder/END.<tag> with the
# exit codes, so a check-in reads one file.
set -u
R=/workspace/rotn; P=$R/pairs; L=$R/ladder; PY=$R/venv/bin/python
export ROTN_REPO=$P/src ROTN_PAIRS_SHOTS=face-34
mkdir -p $L; cd $L
if pgrep -f 'anchors.py|idcheck.py|verify.py|train_network|pairs.py (calibrate|run|probe|fit)|ladder.py (run|phase)|turnsweep.py (run|probe|down)' >/dev/null; then
  echo "BUSY"; echo "BUSY $(date -u +%FT%TZ)" > $L/CHAIN_REFUSED; exit 3; fi
snap() { for d in $(cd $R/work && ls -d [0-3][0-9]-*); do n=${d%%-*}; for p in $R/work/$d/lora/rotn$n.safetensors $R/hub/characters/$d/lora/rotn$n.safetensors; do
  [ -e $p ] && echo "$p $(stat -c '%i %h %s %Y' $p) $(sha256sum < $p | cut -c1-64)"; done; done; }
tag=phase6$(date -u +%H%M); snap > locks.$tag.before; touch marker.$tag; sleep 1
end() { echo "$1 $(date -u +%FT%TZ)" > $L/END.$tag; echo "END $1"; exit $2; }
echo "PHASE $tag START $(date -u +%FT%TZ) src=$(cat $P/src.commit) locks=$(wc -l < locks.$tag.before) ladder_until=${ROTN_LADDER_UNTIL:-none} down_until=${ROTN_PROBE_UNTIL:-none}"
(cd $P/src/pipeline/scripts && $PY $P/src/pipeline/tools/agecheck/ladder.py phase $P/rows.jsonl); lrc=$?
echo "LADDER END $(date -u +%FT%TZ) exit=$lrc"
drc=skipped
if [ $lrc -eq 0 ] || [ $lrc -eq 8 ]; then
  (cd $P/src/pipeline/scripts && $PY $P/src/pipeline/tools/agecheck/turnsweep.py down CH24 CH13 CH15 CH25 CH14 CH33); drc=$?
  echo "DOWN END $(date -u +%FT%TZ) exit=$drc"
fi
snap > locks.$tag.after
echo "PHASE $tag END $(date -u +%FT%TZ) ladder=$lrc down=$drc"
cmp -s locks.$tag.before locks.$tag.after || { echo "STOP: a lock changed"; diff locks.$tag.before locks.$tag.after; end "ladder=$lrc down=$drc locks=CHANGED" 5; }
echo "LOCKS: $(wc -l < locks.$tag.after) lock files, inode, links, size, mtime and sha unchanged"
stray=$(find $R -path $P -prune -o -path $L -prune -o -path "$R/work/*/lab/ladder" -prune -o -path "$R/work/*/lab/sweep" -prune -o -path "*/__pycache__" -prune -o -path "$R/logs/*.log" -prune -o -type f -newer marker.$tag -print 2>/dev/null | head -30)
[ -n "$stray" ] && { echo "STRAY: written outside pairs/, ladder/, lab/ladder/ and lab/sweep/:"; echo "$stray"; end "ladder=$lrc down=$drc locks=ok stray=YES" 6; }
echo "STRAY: none"
end "ladder=$lrc down=$drc locks=ok stray=none" $lrc
