#!/usr/bin/env bash
# The expression sets of several characters, one after another, on the pod LivePortrait was allowed
# on (pod A). It runs beside the lanes: a set takes about two minutes and little of the card, and
# reads only the character's first set and hero, so it does not wait for her body set. A character
# that has a set, or whose set came out too thin (idset/expr-failed.json), is skipped.
# Usage: nohup bash exprsets.sh 00 03 05 ... > /workspace/rotn/logs/exprsets.log 2>&1 &
set -uo pipefail
R=${ROTN_ROOT:-/workspace/rotn}; S=$R/rotn-assets/pipeline/scripts; PY=$R/venv/bin/python
[ -z "${ROTN_POD:-}" ] || { echo "expression sets are made on pod A only"; exit 1; }
cd $S
for ID in "$@"; do
  W=$(ls -d $R/work/$ID-* 2>/dev/null | head -1)
  [ -n "$W" ] && [ -f $W/done ] || { echo "[$(date -u +%FT%TZ)] $ID has no first lock; skipped"; continue; }
  [ -f $W/idset/expr.json ] || [ -f $W/idset/expr-failed.json ] && { echo "[$(date -u +%FT%TZ)] $ID has one"; continue; }
  echo "[$(date -u +%FT%TZ)] $ID idset-expr"
  $PY idset.py $ID expr > $R/logs/exprsets-$ID.log 2>&1; echo "[$(date -u +%FT%TZ)] $ID exit $?"
done
echo "[$(date -u +%FT%TZ)] expression sets finished: $*"
