#!/usr/bin/env bash
# Ladder phase 6 rerun (owner, 12:5x). Lab only, installs nothing. Lives in ladder/ on the volume.
# ladder.py phase pairs/rows.jsonl: resumes at CH20 in PHASE6 order (rows already written are skipped), then the re-aims
# CH18 36.53, CH30 60 (clamped from 64.74), CH21 34.71 last. ROTN_LADDER_UNTIL=HH:MM is the planned stop (exit 8).
# Stops: 3 hold:identity in the phase (repose_check exit 3, ladder exit 9), 3 hold:frontal in the first 5 anchors this
# run renders (exit 11), a bad row (exit 2). No down-probe (retired, owner 12:5x).
# Locks stat'ed and hashed before and after (exit 5 on change); anything newer than the start outside pairs/, ladder/,
# work/NN-*/lab/ladder and the logs is listed (exit 6). CH09's two rows checked against 1ba4743f before and after (exit 7). Every ending writes ladder/END.<tag>, so a check-in reads one file.
set -u
R=/workspace/rotn; P=$R/pairs; L=$R/ladder; PY=$R/venv/bin/python
export ROTN_REPO=$P/src ROTN_PAIRS_SHOTS=face-34
mkdir -p $L; cd $L
if pgrep -f 'anchors.py|idcheck.py|verify.py|train_network|pairs.py (calibrate|run|probe|fit)|ladder.py (run|phase)|turnsweep.py (run|probe|down)' >/dev/null; then
  echo "BUSY"; echo "BUSY $(date -u +%FT%TZ)" > $L/CHAIN_REFUSED; exit 3; fi
snap() { for d in $(cd $R/work && ls -d [0-3][0-9]-*); do n=${d%%-*}; for p in $R/work/$d/lora/rotn$n.safetensors $R/hub/characters/$d/lora/rotn$n.safetensors; do
  [ -e $p ] && echo "$p $(stat -c '%i %h %s %Y' $p) $(sha256sum < $p | cut -c1-64)"; done; done; }
tag=phase6b$(date -u +%H%M); snap > locks.$tag.before; touch marker.$tag; sleep 1
end() { echo "$1 $(date -u +%FT%TZ)" > $L/END.$tag; echo "END $1"; exit $2; }
ch09() { h=$(head -2 $P/rows.jsonl | sha256sum | cut -c1-8); [ "$h" = 1ba4743f ] || { echo "STOP: CH09's rows changed ($h)"; end "ch09=$h" 7; }; echo "CH09: rows 1ba4743f"; }
ch09
echo "PHASE $tag START $(date -u +%FT%TZ) src=$(cat $P/src.commit) locks=$(wc -l < locks.$tag.before) ladder_until=${ROTN_LADDER_UNTIL:-none}"
(cd $P/src/pipeline/scripts && $PY $P/src/pipeline/tools/agecheck/ladder.py phase $P/rows.jsonl); lrc=$?
echo "LADDER END $(date -u +%FT%TZ) exit=$lrc"
snap > locks.$tag.after
echo "PHASE $tag END $(date -u +%FT%TZ) ladder=$lrc"
cmp -s locks.$tag.before locks.$tag.after || { echo "STOP: a lock changed"; diff locks.$tag.before locks.$tag.after; end "ladder=$lrc locks=CHANGED" 5; }
echo "LOCKS: $(wc -l < locks.$tag.after) lock files, inode, links, size, mtime and sha unchanged"
stray=$(find $R -path $P -prune -o -path $L -prune -o -path "$R/work/*/lab/ladder" -prune -o -path "*/__pycache__" -prune -o -path "$R/logs/*.log" -prune -o -type f -newer marker.$tag -print 2>/dev/null | head -30)
[ -n "$stray" ] && { echo "STRAY: written outside pairs/, ladder/ and lab/ladder/:"; echo "$stray"; end "ladder=$lrc locks=ok stray=YES" 6; }
echo "STRAY: none"
ch09
end "ladder=$lrc locks=ok stray=none" $lrc
