#!/usr/bin/env bash
# One driver per pod: take the next character off logs/fulllock/queue.txt (under flock, so pods never take the same
# line) and run fulllock.sh on it, until the queue is empty or any run halts (exit 7 writes logs/fulllock/HALT, and
# every driver stops before taking another line).
# Queue line: <id> <variant> [<variant> ...]   (variants as fulllock.sh takes them)
# Usage (pod): fl_queue.sh <pod-tag>     log: logs/fulllock/pods.log; per character: logs/fulllock/<id>.log
set -uo pipefail
R=${ROTN_ROOT:-/workspace/rotn}; A=$R/logs/fulllock; Q=$A/queue.txt; T=$R/rotn-assets/pipeline/tools/fulllock
TAG=${1:?pod tag}
say() { echo "$(date -u +%FT%T) $TAG $*" >> $A/pods.log; }
say up
while [ ! -e $A/HALT ]; do
  LINE=$(flock $A/queue.lock bash -c "head -1 $Q; sed -i 1d $Q")
  [ -z "$LINE" ] && break
  ID=${LINE%% *}
  say "start $LINE"
  ROTN_POD=$TAG bash $T/fulllock.sh $LINE > $A/$ID.log 2>&1; rc=$?
  say "end $ID rc=$rc $(cat $A/$ID.END 2>/dev/null)"
  if [ $rc -eq 7 ]; then touch $A/HALT; say "HALT raised by $ID"; fi
done
say idle
