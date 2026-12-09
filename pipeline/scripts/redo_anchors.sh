#!/usr/bin/env bash
# Re-render one character's anchor set with the current anchors.py, sharing the two GPU slots and
# the character lock with run.sh, then re-export. The old set is kept in anchors/v-<time>/.
# Usage on the pod: nohup bash redo_anchors.sh 33 [shot] >> /workspace/rotn/logs/redo.log 2>&1 &
# With a shot name (e.g. evening) only that shot is re-rendered; the others and anchors.json stay.
# A shot the redo cannot replace (no try passed gate 0) keeps its earlier image and row.
set -uo pipefail
R=/workspace/rotn; ID=$1; ONLY=${2:-}; PY=$R/venv/bin/python
export HF_HOME=$R/models/.hf-cache PYTHONUNBUFFERED=1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
cd $R/rotn-assets/pipeline/scripts
W=$(ls -d $R/work/${ID}-*)
exec 7>$R/logs/id-$ID.lock; flock 7
while :; do
  for s in 1 2; do
    exec 6>$R/logs/gpu${ROTN_POD:-}-$s.lock
    # Wait in line for the slot. A lane frees its slot and takes it again within milliseconds between
    # steps, so a poll every 20 s starved behind two busy lanes; a waiter is served at the hand-over.
    if flock -w 20 6; then
      echo "[$(date -u +%FT%TZ)] $ID anchors redo ${ONLY:-all} (slot $s)"
      old=$W/anchors/v-$(date -u +%m%d%H%M%S); mkdir -p $old
      export ROTN_ANCHOR_SEED_SHIFT=$(( 100 * $(ls -d $W/anchors/v-* | wc -l) ))   # fresh seeds for each redo
      export ROTN_ANCHOR_OLD=$old
      for k in face-front face-34 face-profile body-front body-34 body-back evening $(ls $W/anchors | grep '^class-' | sed 's/.png$//'); do
        [ -n "$ONLY" ] && [ "${k#$ONLY}" = "$k" ] && continue
        [ -f $W/anchors/$k.png ] && mv $W/anchors/$k.png $old/
      done
      if [ -n "$ONLY" ]; then cp $W/anchors/anchors.json $old/ 2>/dev/null; else
        [ -f $W/anchors/anchors.json ] && mv $W/anchors/anchors.json $old/; fi
      $PY anchors.py $ID $ONLY; rc=$?
      exec 6>&-
      # A run that crashed part-way leaves no anchors.json: the lane finishes the set from what is there.
      [ -f $W/anchors/anchors.json ] || { rm -f $W/done; echo "[$(date -u +%FT%TZ)] $ID redo crashed (exit $rc); handed back to the lane"; exit $rc; }
      $PY export.py $ID
      [ $rc -eq 0 ] && echo "[$(date -u +%FT%TZ)] $ID redo done" || echo "[$(date -u +%FT%TZ)] $ID redo incomplete (exit $rc): see logs/$ID.log"
      exit $rc
    fi
    exec 6>&-
  done
done
