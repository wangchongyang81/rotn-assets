#!/usr/bin/env bash
# The face ladder (owner, after run 8). Staged copy only: src/ is a git archive of the commit in src.commit (in the pairs
# directory, as for the pairs), ROTN_REPO points at it. Usage: ladder-run.sh [limit]. Lab only: installs nothing. Every
# character's lock (work and hub, one inode) is stat'ed and hashed before and after (exit 5 on any change). Anything on the
# volume newer than the start, outside pairs/, ladder/, work/NN-*/lab/ladder/ and the anchors.py logs, is listed (exit 6).
# The rows go to the cast held-count file, pairs/rows.jsonl; repose_check.py runs after every anchor (exit 3 at 11 held).
set -u
R=/workspace/rotn; P=$R/pairs; L=$R/ladder; PY=$R/venv/bin/python
export ROTN_REPO=$P/src ROTN_PAIRS_SHOTS=face-34
[ $# -ge 1 ] && export ROTN_LADDER_LIMIT=$1
mkdir -p $L; cd $L
if pgrep -f 'anchors.py|idcheck.py|verify.py|train_network|pairs.py (calibrate|run|probe|fit)|ladder.py run' >/dev/null; then echo "BUSY"; exit 3; fi
snap() { for d in $(cd $R/work && ls -d [0-3][0-9]-*); do n=${d%%-*}; for p in $R/work/$d/lora/rotn$n.safetensors $R/hub/characters/$d/lora/rotn$n.safetensors; do
  [ -e $p ] && echo "$p $(stat -c '%i %h %s %Y' $p) $(sha256sum < $p | cut -c1-64)"; done; done; }
tag=ladder$(date -u +%H%M); snap > locks.$tag.before; touch marker.$tag; sleep 1
echo "PHASE $tag START $(date -u +%FT%TZ) src=$(cat $P/src.commit) locks=$(wc -l < locks.$tag.before)"
(cd $P/src/pipeline/scripts && $PY $P/src/pipeline/tools/agecheck/ladder.py run $P/rows.jsonl); rc=$?
snap > locks.$tag.after
echo "PHASE $tag END $(date -u +%FT%TZ) exit=$rc"
cmp -s locks.$tag.before locks.$tag.after || { echo "STOP: a lock changed"; diff locks.$tag.before locks.$tag.after; exit 5; }
echo "LOCKS: $(wc -l < locks.$tag.after) lock files, inode, links, size, mtime and sha unchanged"
stray=$(find $R -path $P -prune -o -path $L -prune -o -path "$R/work/*/lab/ladder" -prune -o -path "*/__pycache__" -prune -o -path "$R/logs/*.log" -prune -o -type f -newer marker.$tag -print 2>/dev/null | head -30)
[ -n "$stray" ] && { echo "STRAY: written outside pairs/, ladder/ and lab/ladder/:"; echo "$stray"; exit 6; }
echo "STRAY: none"
exit $rc
