#!/usr/bin/env bash
# Cast retrain with the both_neg age slot in the captions (clothed), checkpointed per lock.
# Usage (pod): retrain_batch.sh <run> <id> [<id> ...]
#   e.g. pilot:  retrain_batch.sh agefix 11 09 33
# Per lock, in a lab dir (work/NN/lab/<run>; the live lock, its sets and the hub are not touched):
#   set2.py (ROTN_LAB=<run>)  ->  r3_captions.py <id> <run> $CAPTION_MODE (both_neg | youth; default both_neg)
#   ->  train.sh (recipe unchanged)
# Checkpoint: when a lock is trained, its sha256 goes into logs/retrain/<run>/manifest.jsonl and is
#   read back. On a rerun, a lock whose file still matches its manifest sha is skipped, so a pod death
#   costs at most the lock in progress (its lab dir is cleared and it is trained again; the recipe is
#   deterministic, seed 42). A checkpoint that does not read back halts the run (exit 5).
# Cap: CAP_H wall-clock hours (default 30) from the run's first start, checked before each lock, so a
#   lock in progress always finishes and is checkpointed before the run stops (exit 11).
# Batch: after BATCH locks (default 8) trained in one invocation the run stops (exit 10), so the
#   manifest can be committed; the same command resumes it.
# Halts (exit 4) if no lock came out, and (exit 6) if any caption lacked the age slot.
set -euo pipefail
R=${ROTN_ROOT:-/workspace/rotn}; RUN=$1; shift
TOOLS=$(cd "$(dirname "$0")" && pwd); S=$R/rotn-assets/pipeline/scripts
A=$R/logs/retrain/$RUN; M=$A/manifest.jsonl; mkdir -p $A; touch $M
CAP_H=${CAP_H:-30}; BATCH=${BATCH:-8}
[ -f $A/started_at ] || date +%s > $A/started_at
T0=$(cat $A/started_at); n=0
sha_of() { python3 -c "import json,sys
for l in open(sys.argv[1]):
    r=json.loads(l)
    if r['id']==sys.argv[2]: print(r['sha256'])" $M $1 | tail -1; }
for ID in "$@"; do
  DIR=$(ls -d $R/work/${ID}-*); LAB=$DIR/lab/$RUN; L=$LAB/lora/lora-${ID}.safetensors
  want=$(sha_of $ID)
  if [ -n "$want" ] && [ -f $L ] && [ "$(sha256sum $L | cut -d' ' -f1)" = "$want" ]; then
    echo "$ID checkpointed ($want); skipped"; continue
  fi
  if [ $(( $(date +%s) - T0 )) -ge $(( CAP_H * 3600 )) ]; then
    echo "cap ${CAP_H}h reached; stopped before $ID"; exit 11
  fi
  if [ $n -ge $BATCH ]; then
    echo "batch of $BATCH done; commit the manifest, then rerun the same command to resume"; exit 10
  fi
  rm -rf $LAB                      # a lock that died mid-train starts again from its set
  (cd $S && ROTN_LAB=$RUN $R/venv/bin/python set2.py $ID)
  $R/venv/bin/python $TOOLS/r3_captions.py $ID $RUN ${CAPTION_MODE:-both_neg}
  python3 -c "import json,sys; sys.exit(json.load(open(sys.argv[1]))['without_phrase'] > 0)" $LAB/set/r3_captions.json \
    || { echo "$ID: captions without the age slot; halted"; exit 6; }
  ROTN_LAB=$RUN bash $S/train.sh $ID
  [ -f $L ] || { echo "$ID: no lock trained; halted"; exit 4; }
  sha=$(sha256sum $L | cut -d' ' -f1)
  printf '{"id": "%s", "lock": "%s", "sha256": "%s", "at": "%s"}\n' "$ID" "$L" "$sha" "$(date -u +%FT%TZ)" >> $M
  sync $M
  [ "$(sha_of $ID)" = "$sha" ] || { echo "$ID: checkpoint did not read back; halted"; exit 5; }
  n=$((n + 1)); echo "$ID trained and checkpointed ($n this batch)"
done
echo "run $RUN: all listed locks checkpointed"
