#!/usr/bin/env bash
# Orchestrator, idempotent: each step is skipped once its output exists. Art-bible 14.
# Usage on the pod: nohup bash run.sh 00 01 02 > /workspace/rotn/logs/run.log 2>&1 &
set -uo pipefail
R=/workspace/rotn; S=$R/rotn-assets/pipeline/scripts; PY=$R/venv/bin/python
export HF_HOME=$R/models/.hf-cache PYTHONUNBUFFERED=1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
cd $S
# One main queue per GPU. ROTN_SIDE=1 runs a second, short queue beside it (inference shares the
# card; train.sh serialises training on its own lock).
if [ -z "${ROTN_SIDE:-}" ]; then
  exec 9>$R/logs/run.lock
  flock -n 9 || { echo "another run.sh is active; stop it first"; exit 1; }
fi
# Two GPU slots shared by every lane: a heavy step waits for a free slot, so three jobs never meet
# on the 32 GB card (a third, memory-gated lane OOMed twice).
gpu() {
  while :; do
    for s in 1 2; do
      exec 6>$R/logs/gpu-$s.lock
      if flock -n 6; then "$@"; local r=$?; exec 6>&-; return $r; fi
      exec 6>&-
    done
    sleep 20
  done
}
for ID in "$@"; do
  W=$(ls -d $R/work/${ID}-* 2>/dev/null || echo none)
  step() { echo "[$(date -u +%FT%TZ)] $ID $1"; }
  # Two lanes (main forward, side backward) meet in the middle: a character is worked by one lane at a time.
  exec 7>$R/logs/id-$ID.lock
  flock -n 7 || { step "busy in the other lane; skipped"; continue; }
  [ -f $W/candidates/candidates.json ] || { step candidates; gpu $PY candidates.py $ID || continue; }
  W=$(ls -d $R/work/${ID}-*)
  [ -f $W/anchors/hero.png ] || { step pick; gpu $PY pick.py $ID || continue; }
  [ -f $W/dataset/dataset.json ] || { step dataset; gpu $PY dataset.py $ID || continue; }
  ls $W/lora/lora-${ID}.safetensors >/dev/null 2>&1 || { step train; gpu bash train.sh $ID || continue; }
  T=$(ls $W/lora/rotn${ID}.safetensors 2>/dev/null) || { step verify; gpu $PY verify.py $ID || { step "LOCK FAILED"; continue; }; }
  [ -f $W/anchors/anchors.json ] || { step anchors; gpu $PY anchors.py $ID || { sleep 120; step "anchors retry"; gpu $PY anchors.py $ID; } || continue; }
  step export; $PY export.py $ID
  step done
  exec 7>&-
done
