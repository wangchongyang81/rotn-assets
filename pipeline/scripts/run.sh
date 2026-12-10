#!/usr/bin/env bash
# Lane orchestrator, idempotent: each step is skipped once its output exists. Art-bible 14.
# Usage on the pod: nohup bash run.sh 01 02 03 > /workspace/rotn/logs/run.log 2>&1 &
#   ROTN_SIDE=1 starts a second lane beside the main one; give it the same ids in reverse order.
#
# A hero is only a proposal until the lead approves it (hero.sh approve NN), so a lane does two kinds
# of work: it renders candidates and proposes the hero of any character that has none, and it
# finishes approved heroes (set, training, lock test, anchors, export).
#
# A lane takes one of the pod's two GPU slots, and only with the slot in its hand does it choose
# the next piece of work, in this order:
#   1. propose a hero: about five minutes, then it waits on the lead; behind a queue of approved
#      heroes a retired character once sat unrendered for hours;
#   2. train a set that is waiting, when the pod's training lock is free;
#   3. close a trained character: lock test, anchors, export;
#   4. build the next set.
# Training is the step everything waits on: one runs at a time on a card and it takes as long as a
# set, a lock test and an anchor set together. A lane used to walk one character from its set to
# its export and looked at the training lock only when its own character got there, so the lock
# stood free while both lanes built sets or closed characters: on 2026-12-10 pod A trained once in
# 2 h 20 min and then idled for 25 minutes with two finished sets waiting. Choosing after the slot
# is taken matters as much as the order: a lane that chose first and then queued for a slot started
# a 25-minute set on a choice made before the training beside it ended.
#
# With nothing to do a lane waits for approvals. A step that crashes twice, or reports a result
# that a rerun cannot change (exit 3: no usable candidate, a hero that does not carry, a lock that
# failed), parks the character under logs/lane/blocked-NN until hero.sh clears it. A character the
# lead holds (hero.sh hold NN) is left alone from its next step on. The lane ends when every
# character is done.
set -uo pipefail
R=${ROTN_ROOT:-/workspace/rotn}; S=$R/rotn-assets/pipeline/scripts; PY=$R/venv/bin/python; L=$R/logs/lane
NAP=${ROTN_NAP:-20}     # seconds between looks for a slot or for work (ROTN_ROOT and ROTN_NAP: dry runs)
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
# Two GPU slots shared by every lane and one-off on the pod, so three jobs never meet on the 32 GB
# card (a third, memory-gated lane OOMed twice). The lane holds its slot on fd 6 until it lets go.
take_slot() {
  while :; do
    for s in 1 2; do
      exec 6>$R/logs/gpu$P-$s.lock
      flock -n 6 && return 0
      exec 6>&-
    done
    sleep $NAP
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
stage() {   # what an approved character needs next: set | train | close (lock test, anchors, export)
  local W; W=$(wdir $1)
  [ -f $W/dataset/dataset.json ] || { echo set; return; }
  [ -f $W/lora/lora-$1.safetensors ] && echo close || echo train
}
at() {      # at <id> <state> [stage]
  [ "$(state $1)" = "$2" ] || return 1
  [ -z "${3:-}" ] || [ "$(stage $1)" = "$3" ]
}
# The steps. Each runs under the slot the lane already holds.
propose() {   # candidates and the hero proposal
  local ID=$1 W; W=$(wdir $ID)
  [ -n "$W" ] && [ -f $W/candidates/candidates.json ] || try $ID candidates $PY candidates.py $ID || return 1
  try $ID pick $PY pick.py $ID || return 1
  say "$ID hero proposed; awaits approval"
}
build() { try $1 dataset $PY dataset.py $1; }
# Training runs one at a time (train.sh holds logs/train.lock; two trainings do not fit the card).
train_busy() { exec 5>$R/logs/train$P.lock; if flock -n 5; then exec 5>&-; return 1; fi; exec 5>&-; return 0; }
train() {     # 2: the training lock is held, or the other lane took it first (train.sh exits 75)
  train_busy && return 2
  try $1 train bash train.sh $1
}
close() {     # lock test, anchors, export; each is skipped once its output exists
  local ID=$1 W; W=$(wdir $ID)
  [ -f $W/lora/rotn${ID}.safetensors ] || try $ID verify $PY verify.py $ID || return 1
  [ -f $W/anchors/anchors.json ] || try $ID anchors $PY anchors.py $ID || return 1
  try $ID export $PY export.py $ID || return 1
  touch $W/done; say "$ID done"
}
# work <state> <function> [stage]: run the function on the first character in that state (and at
# that stage) that no other lane is holding and that is not deferred. Returns 1 when there was none.
work() {
  local ID r
  for ID in "${IDS[@]}"; do
    at $ID "$1" "${3:-}" || continue
    exec 7>$R/logs/id-$ID.lock
    flock -n 7 || { exec 7>&-; continue; }
    r=0; at $ID "$1" "${3:-}" && { $2 $ID; r=$?; }     # read again under the lock
    exec 7>&-
    [ $r -eq 2 ] && continue          # deferred: look for other work
    return 0
  done
  return 1
}
# Stage 2, the identity extension (ROTN_STAGE=2): the same lane, slots and order of work; stage2.sh
# swaps in what a character's state means and what its three steps are.
[ "${ROTN_STAGE:-1}" = 2 ] && . $S/stage2.sh
IDS=("$@"); last=""
while :; do
  take_slot
  if work new propose || { ! train_busy && work approved train train; } \
     || work approved close close || work approved build set; then
    exec 6>&-; continue
  fi
  exec 6>&-
  left=""; for ID in "${IDS[@]}"; do st=$(state $ID); [ $st = done ] || left="$left $ID:$st"; done
  [ -z "$left" ] && break
  [ "$left" = "$last" ] || { say "waiting:$left"; last=$left; }
  sleep $NAP
done
say "lane finished: ${IDS[*]}"
