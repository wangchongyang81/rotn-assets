#!/bin/sh
# Lead ruling 07:45: decide CH26's base at CH08's result, before CH26's set is built; do not start CH26 on V4.0 by
# default. Stops the driver (pgid 1075) the moment CH08 is checkpointed. Nothing live is written between those points.
L=/workspace/rotn/logs/rebuild
while kill -0 1075 2>/dev/null; do
  if grep -aq '^08 trained and checkpointed' $L/v4base.log; then
    kill -TERM -1075; sleep 2; kill -0 1075 2>/dev/null && kill -KILL -1075
    echo "stopped before CH26 at $(date -u +%T) (lead ruling 07:45: CH26's base decided at CH08's result)" | tee -a $L/v4base.log; exit 0
  fi
  if grep -aq 'setcheck 26' $L/v4base.log; then echo 'CH26 reached before the stop; check' >> $L/v4base.log; kill -TERM -1075; exit 1; fi
  sleep 3
done
