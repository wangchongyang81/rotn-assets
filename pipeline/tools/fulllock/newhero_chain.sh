#!/usr/bin/env bash
# A character re-drawn from a new hero (owner, 2026-12-13: CH07) goes from first lock to a full-lock line
# without a hand in between. Run it on the pod whose run.sh lane is building her first lock.
# Usage (pod): ROTN_POD=<tag> newhero_chain.sh <id> "<variant> <variant> ..."
#   1. wait for her stage-1 lane to finish (work/NN/done); a blocked lane ends the chain (exit 3)
#   2. idset.py body and idset.py expr: the body and expression sets fulllock.sh trains on
#   3. re-baseline her own lines in logs/fulllock/locks.ref to the new first lock (the owner chose the new
#      hero, so her lock is meant to change; every other line is left as it is and checked to be unchanged)
#   4. append her line to queue.txt and start fl_queue.sh on this pod if no driver is running here
# Log: logs/fulllock/chain-NN.log.
set -uo pipefail
R=${ROTN_ROOT:-/workspace/rotn}; S=$R/rotn-assets/pipeline/scripts; PY=$R/venv/bin/python
ID=$1; VARS=$2; A=$R/logs/fulllock; LOG=$A/chain-$ID.log; TAG=${ROTN_POD:?ROTN_POD names this pod}
say() { echo "[$(date -u +%FT%TZ)] $*" | tee -a $LOG; }
say "$ID chain start on $TAG: $VARS"
while :; do
  W=$(ls -d $R/work/${ID}-* 2>/dev/null | head -1)
  [ -n "$W" ] && [ -f $W/done ] && break
  [ -f $R/logs/lane/blocked-$ID ] && { say "$ID lane blocked: $(cat $R/logs/lane/blocked-$ID); chain ends"; exit 3; }
  sleep 60
done
say "$ID first lock done: $(sha256sum $W/lora/rotn${ID}.safetensors | cut -c1-12)"
cd $S
[ -f $W/idset/body.json ] || { say "$ID idset body"; $PY idset.py $ID body >> $LOG 2>&1 || { say "$ID idset body failed"; exit 3; }; }
[ -f $W/idset/expr.json ] || { say "$ID idset expr"; $PY idset.py $ID expr >> $LOG 2>&1 || { say "$ID idset expr failed"; exit 3; }; }
REF=$A/locks.ref; cp $REF $A/locks.ref.before-$ID-newhero
NEW=$(ls $R/work/[0-3][0-9]-*/lora/rotn[0-3][0-9].safetensors $R/hub/characters/[0-3][0-9]-*/lora/rotn[0-3][0-9].safetensors \
      | sort | xargs sha256sum)
mine() { grep -e "/work/${ID}-" -e "/hub/characters/${ID}-"; }
rest() { grep -v -e "/work/${ID}-" -e "/hub/characters/${ID}-"; }
{ echo "$(cat $REF | rest)"; echo "$NEW" | mine; } | grep -v '^$' | sort -k2 > $REF.new && mv $REF.new $REF
say "$ID locks.ref re-baselined: $(echo "$NEW" | mine | cut -c1-12 | tr '\n' ' ')"
( flock 9; echo "$ID $VARS" >> $A/queue.txt ) 9>$A/queue.lock
say "$ID queued"
if [ "$(ps -eo args | grep -c '^bash /workspace/rotn/rotn-assets/pipeline/tools/fulllock/fl_queue.sh')" = 0 ]; then
  nohup setsid bash $R/rotn-assets/pipeline/tools/fulllock/fl_queue.sh $TAG > /tmp/flq.log 2>&1 < /dev/null &
  say "$ID driver started on $TAG"
fi
