#!/usr/bin/env bash
# Close-out cleanup of the volume (task 44, 2026-12-15): removes what no step of the pipeline reads and no record
# needs, and writes what it removed to logs/cleanup/. Usage: closeout_clean.sh [--apply]  (without it: a dry run)
#   1. root scratch from finished experiments (age-check probes, ladders, stage dirs, pairs, exprlive, one-off .py);
#      their results are in git (pipeline/AUDIT-*.md, tools/agecheck/)
#   2. lab/fl-<name> of every full-lock variant that was not installed: its images, sets, proofs and epochs go,
#      its json records stay (verify/report.json, check-dry*.json, expr.json); the installed lab and the
#      expression sets (fl-xset*) stay whole; lab links whose pod disk is gone are removed
#   3. lab/bondtry: bond-portrait seed trials, once the pick is installed in anchors/ (anchors.json names it)
#   4. _old-* folders: attempts set aside before a hero was replaced (hero.sh aside); their file lists are kept
#   5. serve/ batches (download staging copies)
set -uo pipefail
R=${ROTN_ROOT:-/workspace/rotn}; APPLY=${1:-}; C=$R/logs/cleanup; mkdir -p $C
LIST=$C/removed-$(date -u +%m%d%H%M).txt; : > $LIST
gone() { for p in "$@"; do [ -e "$p" ] || [ -L "$p" ] || continue
           echo "$(du -s --apparent-size --block-size=1M "$p" 2>/dev/null | cut -f1)M $p" >> $LIST
           [ "$APPLY" = "--apply" ] && rm -rf "$p"; done; }
cd $R
gone __pycache__ agesweep.py cropgate.py epochs.py eqcheck.py lookcheck.py outfit_anchors.py outfit_dbg.py \
     outfit_sheet.py probe.py probe-run.sh probe ladder ladder-run.sh ladder-run.log ladder-run2.log sweep-run.sh \
     stage10a stage223 stage570 stage615 stage61d stageb08 proof3q pairs exprlive fixcheck-src
for W in work/*-*/; do
  W=${W%/}
  for L in $W/lab/fl-*; do
    [ -L "$L" ] && { [ -e "$L" ] || gone "$L"; continue; }
    [ -d "$L" ] || continue
    case $(basename $L) in fl-xset*) continue ;; esac
    [ -f $L/installed.json ] && continue
    gone $L/proof $L/expr $L/set $L/body $L/lora
    for f in $L/verify/*; do case $f in *.json) ;; *) gone "$f" ;; esac; done
  done
  [ -d $W/lab/bondtry ] && grep -q '"picked"' $W/anchors/anchors.json 2>/dev/null && gone $W/lab/bondtry
  for O in $W/_old-*; do [ -d "$O" ] || continue
    (cd "$O" && find . -type f -printf '%s %p\n') > $C/$(basename $W)-$(basename $O).files; gone "$O"; done
done
gone serve/*/*/
awk '{s+=$1} END {printf "%d entries, %.1f GB%s\n", NR, s/1024, "'"${APPLY:+ removed}"'"}' $LIST
