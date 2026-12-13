#!/bin/sh
# Lead ruling 05:36/05:45 (SETTLED.md): CH09 is not trained in this pod; it is a follow-on with its own recipe.
# The driver's deadline check may now let CH09 start, so this stops the driver (pgid 1075) as soon as CH26 is
# checkpointed, before CH09's set is built. Nothing live is written between those two points.
L=/workspace/rotn/logs/rebuild
while kill -0 1075 2>/dev/null; do
  if grep -aq '^26 trained and checkpointed' $L/v4base.log; then
    kill -TERM -1075; sleep 2; kill -0 1075 2>/dev/null && kill -KILL -1075
    echo "stopped before CH09 at $(date -u +%T) (lead ruling: CH09 is a follow-on)" | tee -a $L/v4base.log; exit 0
  fi
  if grep -aq '^09 ' $L/v4base.log || grep -aq 'setcheck 09' $L/v4base.log; then echo 'CH09 reached before the stop; check' >> $L/v4base.log; kill -TERM -1075; exit 1; fi
  sleep 3
done
echo "driver ended on its own at $(date -u +%T)" >> $L/stop09.log
