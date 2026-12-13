#!/usr/bin/env bash
# Higher-bond portraits (owner 2026-12-13) for companions already on a full lock: waits until this pod's fl_queue
# driver has gone idle (one GPU job at a time), then takes ids off logs/fulllock/bond.txt under flock and runs
# ROTN_PORTRAIT_SHOT=bond portraits.sh on each. A HALT file stops it before the next id.
# Usage (pod): bond_run.sh <pod-tag>     log: logs/fulllock/pods.log, rows in logs/fulllock/portraits.jsonl
set -uo pipefail
R=${ROTN_ROOT:-/workspace/rotn}; A=$R/logs/fulllock; Q=$A/bond.txt; T=$R/rotn-assets/pipeline/tools/fulllock
TAG=${1:?pod tag}
say() { echo "$(date -u +%FT%T) $TAG bond $*" >> $A/pods.log; }
while pgrep -f "[f]l_queue.sh" >/dev/null || pgrep -f "[f]ulllock.sh" >/dev/null; do sleep 60; done
say up
while [ ! -e $A/HALT ]; do
  ID=$(flock $A/bond.lock bash -c "head -1 $Q; sed -i 1d $Q")
  [ -z "$ID" ] && break
  say "start $ID"
  ROTN_PORTRAIT_SHOT=bond bash $T/portraits.sh $ID > $A/bond-$ID.log 2>&1; rc=$?
  say "end $ID rc=$rc"
  if [ $rc -eq 7 ]; then touch $A/HALT; say "HALT raised by $ID"; fi
done
say idle
