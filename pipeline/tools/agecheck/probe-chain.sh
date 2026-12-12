#!/usr/bin/env bash
# Owner 10:5x: cap 11:30, no anchor after 11:25. Waits for run 2 (pid as $1), then relaunches from the character it stopped
# before, only on a clean stop (STRAY none, and a planned stop or PROBE DONE). Lives in ladder/ (skipped by the stray scan).
# A refusal writes ladder/CHAIN_REFUSED with the reason; a relaunch writes ladder/CHAIN_RELAUNCHED. Check-ins read both.
set -u
R=/workspace/rotn; L=$R/ladder; LG=$R/logs/probe-run2.log; ALL="CH24 CH25 CH26 CH27 CH29 CH30 CH31 CH32 CH33 CH01"
refuse() { echo "$(date -u +%FT%TZ) $1" > $L/CHAIN_REFUSED; echo "CHAIN REFUSED: $1"; exit 1; }
while kill -0 "$1" 2>/dev/null; do sleep 5; done
echo "CHAIN run 2 ended $(date -u +%T)"
grep -q '^STRAY: none' $LG || refuse "run 2 did not end clean: $(grep -a '^STRAY\|^STOP' $LG | head -3 | tr '\n' ' ')"
if grep -q '^PLANNED STOP' $LG; then next=$(grep '^PLANNED STOP' $LG | sed -E 's/.* before (CH[0-9]+);.*/\1/')
  rest=$(echo $ALL | tr ' ' '\n' | sed -n "/^$next\$/,\$p" | tr '\n' ' ')
elif grep -q '^PROBE DONE' $LG; then echo "$(date -u +%FT%TZ) nothing left" > $L/CHAIN_RELAUNCHED; exit 0
else refuse "no planned stop and no PROBE DONE in run 2"; fi
echo "$(date -u +%FT%TZ) $rest" > $L/CHAIN_RELAUNCHED; echo "CHAIN relaunch $(date -u +%T): $rest"
cd $R && ROTN_PROBE_UNTIL=11:25 exec bash probe-run.sh $rest
