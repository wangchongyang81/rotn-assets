#!/usr/bin/env bash
# Lane orchestrator, idempotent: each step is skipped once its output exists. Art-bible 14.
# Usage on the pod: nohup bash run.sh 01 02 03 > /workspace/rotn/logs/run.log 2>&1 &
#   ROTN_SIDE=1 starts a second lane beside the main one; give it the same ids in reverse order.
#
# A hero is only a proposal until the lead approves it (hero.sh approve NN), so a lane does two kinds
# of work: it renders candidates and proposes the hero of any character that has none, and it
# finishes approved heroes (set, training, lock test, anchors, export). Proposals go first: one
# takes about five minutes and then waits on the lead, and behind a queue of approved heroes a
# retired character sat unrendered for hours. With nothing to do it waits for approvals. A step that crashes twice, or reports a result that a rerun
# cannot change (exit 3: no usable candidate, a hero that does not carry, a lock that failed), parks
# the character under logs/lane/blocked-NN until hero.sh clears it. A character the lead holds
# (hero.sh hold NN) is left alone from its next step on. The lane ends when every character is done.
set -uo pipefail
R=/workspace/rotn; S=$R/rotn-assets/pipeline/scripts; PY=$R/venv/bin/python; L=$R/logs/lane
# Pods share the volume. Each pod has its own card, so the GPU slots, the training lock and the main
# lane lock carry the pod's tag (ROTN_POD, empty on the first pod); character locks (id-NN) and the
# lane markers stay shared, so two pods never work the same character.
P=${ROTN_POD:-}
export HF_HOME=$R/models/.hf-cache PYTHONUNBUFFERED=1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
mkdir -p $L; cd $S
if [ -z "${ROTN_SIDE:-}" ]; then
  exec 9>$R/logs/run$P.lock
  flock -n 9 || { echo "another run.sh is active; stop it first"; exit 1; }
fi
say() { echo "[$(date -u +%FT%TZ)] $*"; }
wdir() { ls -d $R/work/$1-* 2>/dev/null | head -1; }
# Two GPU slots shared by every lane: a heavy step waits for a free slot, so three jobs never meet
# on the 32 GB card (a third, memory-gated lane OOMed twice).
gpu() {
  while :; do
    for s in 1 2; do
      exec 6>$R/logs/gpu$P-$s.lock
      if flock -n 6; then "$@"; local r=$?; exec 6>&-; return $r; fi
      exec 6>&-
    done
    sleep 20
  done
}
# try <id> <step> <command...>: 0 done, 1 failed or held, 2 deferred (the step asked to be run later)
try() {
  local id=$1 name=$2; shift 2
  [ -f $L/blocked-$id ] && { say "$id held before $name"; return 1; }
  say "$id $name"
  "$@"; local rc=$?
  [ $rc -eq 0 ] && { rm -f $L/fail-$id-$name; return 0; }
  [ $rc -eq 75 ] && { say "$id $name deferred"; return 2; }
  if [ $rc -eq 3 ] || [ -f $L/fail-$id-$name ]; then
    echo "$name" > $L/blocked-$id; rm -f $L/fail-$id-$name; say "$id BLOCKED at $name (exit $rc)"
  else
    touch $L/fail-$id-$name; say "$id $name failed (exit $rc); one retry left"
  fi
  return 1
}
state() {   # done | blocked | new (no hero yet) | review (hero awaits approval) | approved
  local W; W=$(wdir $1)
  [ -f $L/blocked-$1 ] && { echo blocked; return; }
  [ -n "$W" ] || { echo new; return; }
  [ -f $W/done ] && { echo done; return; }
  [ -f $W/anchors/hero.png ] || { echo new; return; }
  [ -f $W/anchors/approved ] && echo approved || echo review
}
propose() {   # candidates and the hero proposal
  local ID=$1 W; W=$(wdir $ID)
  [ -n "$W" ] && [ -f $W/candidates/candidates.json ] || try $ID candidates gpu $PY candidates.py $ID || return 1
  try $ID pick gpu $PY pick.py $ID || return 1
  say "$ID hero proposed; awaits approval"
}
# Training runs one at a time (train.sh holds logs/train.lock; two trainings do not fit the card).
train_busy() { exec 5>$R/logs/train$P.lock; if flock -n 5; then exec 5>&-; return 1; fi; exec 5>&-; return 0; }
finish() {    # everything after an approved hero; returns 2 when its training must wait for the other lane's
  local ID=$1 W; W=$(wdir $ID)
  [ -f $W/dataset/dataset.json ] || try $ID dataset gpu $PY dataset.py $ID || return 1
  if [ ! -f $W/lora/lora-${ID}.safetensors ]; then
    train_busy && return 2            # do other work meanwhile instead of holding a GPU slot idle
    try $ID train gpu bash train.sh $ID || return $?    # 2: the other lane took the training lock first
  fi
  [ -f $W/lora/rotn${ID}.safetensors ] || try $ID verify gpu $PY verify.py $ID || return 1
  [ -f $W/anchors/anchors.json ] || try $ID anchors gpu $PY anchors.py $ID || return 1
  try $ID export $PY export.py $ID || return 1
  touch $W/done; say "$ID done"
}
# work <state> <function>: run the function on the first character in that state that the other
# lane is not holding and that is not deferred. Returns 1 when there was none.
work() {
  local ID r
  for ID in "${IDS[@]}"; do
    [ "$(state $ID)" = "$1" ] || continue
    exec 7>$R/logs/id-$ID.lock
    flock -n 7 || { exec 7>&-; continue; }
    r=0; [ "$(state $ID)" = "$1" ] && { $2 $ID; r=$?; }     # the state is read again under the lock
    exec 7>&-
    [ $r -eq 2 ] && continue          # deferred: look for other work
    return 0
  done
  return 1
}
IDS=("$@"); last=""
while :; do
  work new propose && continue
  work approved finish && continue
  left=""; for ID in "${IDS[@]}"; do st=$(state $ID); [ $st = done ] || left="$left $ID:$st"; done
  [ -z "$left" ] && break
  [ "$left" = "$last" ] || { say "waiting:$left"; last=$left; }
  sleep 30
done
say "lane finished: ${IDS[*]}"
