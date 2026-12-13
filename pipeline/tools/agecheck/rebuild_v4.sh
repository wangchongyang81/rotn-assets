#!/usr/bin/env bash
# Older-base lock rebuild (owner 2026-12-13): the same set and recipe as each live lock, on RealVisXL V4.0, in lab.
# No install: the live lock, its sets and the hub are not touched (no install before the proof frame).
# Usage (pod): rebuild_v4.sh <lab> <id> [<id> ...]      e.g. rebuild_v4.sh v4base 01 06 07 08 26 09
# Per lock:
#   set    the live lock's kohya metadata says which set it was trained on: a stage-2 lock (body and expression
#          folders) gets set2.py's lab set, with the hero folder only where the live set had one; a stage-1 lock gets
#          a copy of dataset/ as it is. rebuild_setcheck.py compares the lab set with the live metadata and records it.
#   train  train.sh with ROTN_LAB and ROTN_BASE (recipe unchanged: kohya seed 42).
#   verify verify.py on the lab epochs, the same cells and bars (gate 0 inside), on the same base.
#   age    verdict.py both_neg, four frames on the lab lock (gate 0 inside; a frame it turns down is deleted).
#   locks  the 68 live lock files hashed before and after; any change halts the run (exit 7).
# Checkpoint: logs/rebuild/<lab>/manifest.jsonl holds each trained lock's sha; a rerun skips a lock that still matches
#   and has its result file. Cap: DEADLINE (epoch seconds) less PER_LOCK_S (default 3300) is checked before each lock,
#   so a lock is not started that cannot finish (exit 11).
set -euo pipefail
R=${ROTN_ROOT:-/workspace/rotn}; RUN=$1; shift
TOOLS=$(cd "$(dirname "$0")" && pwd); S=$R/rotn-assets/pipeline/scripts; PY=$R/venv/bin/python
A=$R/logs/rebuild/$RUN; M=$A/manifest.jsonl; mkdir -p $A; touch $M
export ROTN_BASE=${ROTN_BASE:-realvisxl-v4.0}
PER_LOCK_S=${PER_LOCK_S:-3300}; DEADLINE=${DEADLINE:?set DEADLINE (epoch seconds)}
snap() { ls $R/work/[0-3][0-9]-*/lora/rotn[0-3][0-9].safetensors $R/hub/characters/[0-3][0-9]-*/lora/rotn[0-3][0-9].safetensors \
         | sort | xargs sha256sum > $1; }
sha_of() { python3 -c "import json,sys
for l in open(sys.argv[1]):
    r=json.loads(l)
    if r['id']==sys.argv[2]: print(r['sha256'])" $M $1 | tail -1; }
[ -s $A/locks.start ] || snap $A/locks.start
[ $(wc -l < $A/locks.start) -eq 68 ] || { echo "lock snapshot is not 68 files"; exit 7; }
for ID in "$@"; do
  DIR=$(ls -d $R/work/${ID}-*); LAB=$DIR/lab/$RUN; L=$LAB/lora/lora-${ID}.safetensors
  want=$(sha_of $ID)
  if [ -n "$want" ] && [ -f $L ] && [ -f $A/$ID.json ] && [ "$(sha256sum $L | cut -d' ' -f1)" = "$want" ]; then
    echo "$ID checkpointed ($want); skipped"; continue
  fi
  if [ $(( $(date +%s) + PER_LOCK_S )) -gt $DEADLINE ]; then
    echo "cap: $ID cannot finish before the deadline; stopped before it"; exit 11
  fi
  snap $A/locks.before-$ID
  cmp -s $A/locks.start $A/locks.before-$ID || { echo "$ID: live locks changed before it; halted"; exit 7; }
  T0=$(date +%s); rm -rf $LAB
  read STAGE PARTS < <(python3 - $R $ID <<'EOF'
import glob, json, struct, sys
f = glob.glob(f"{sys.argv[1]}/hub/characters/{sys.argv[2]}-*/lora/rotn{sys.argv[2]}.safetensors")[0]
b = open(f, "rb"); n = struct.unpack("<Q", b.read(8))[0]; d = json.loads(json.loads(b.read(n))["__metadata__"]["ss_dataset_dirs"])
s2 = any(k.endswith("_expr") or k.endswith("_body") for k in d)
hero = any(k.startswith("100_") for k in d)
print(2 if s2 else 1, ",".join(["face"] + (["hero"] if hero else []) + (["body", "expr"] if s2 else [])))
EOF
)
  # ROTN_PARTS overrides the live recipe (CH09 follow-on: face,hero,expr on a stage-1 live lock). The set check then
  # reads a mismatch by design; it is recorded, never a halt (rebuild_setcheck.py decides nothing and exits 0).
  if [ -n "${ROTN_PARTS:-}" ]; then STAGE=2; PARTS=$ROTN_PARTS; echo "$ID: recipe override, parts $PARTS (live recipe not used)"; fi
  if [ "$STAGE" = 2 ]; then
    (cd $S && ROTN_LAB=$RUN $PY set2.py $ID $PARTS)
  else
    mkdir -p $LAB/set; cp -r $DIR/dataset/*/ $LAB/set/
    printf '{"source": "dataset/ copied as is (stage-1 live lock)", "parts": "%s"}\n' "$PARTS" > $LAB/set/set2.json
  fi
  python3 $TOOLS/rebuild_setcheck.py $ID $RUN | tee $A/$ID.setcheck.txt
  T1=$(date +%s)
  ROTN_LAB=$RUN bash $S/train.sh $ID
  [ -f $L ] || { echo "$ID: no lock trained; halted"; exit 4; }
  sha=$(sha256sum $L | cut -d' ' -f1); T2=$(date +%s)
  vrc=0; (cd $S && ROTN_LAB=$RUN $PY verify.py $ID) || vrc=$?
  [ $vrc -eq 0 ] || [ $vrc -eq 3 ] || { echo "$ID: verify crashed ($vrc); halted"; exit 8; }
  T3=$(date +%s)
  # The age read's epoch (lead, CH09 follow-on): verify's best if locked; if not, the highest hero among 10-face epochs
  # (age_epoch.py). Before 2026-12-13 an unlocked lock was read on its last epoch (CH06, CH07, CH08 as recorded).
  BEST=$(python3 $TOOLS/age_epoch.py $LAB/verify/report.json $LAB/lora $A/$ID.age_epoch.json)
  (cd $R/logs/agecheck2 && TAG=$RUN-$ID LORA=$BEST ROTN_REPO=$R/rotn-assets $PY $R/pairs/src/pipeline/tools/agecheck/verdict.py both_neg $ID)
  T4=$(date +%s)
  snap $A/locks.after-$ID
  cmp -s $A/locks.start $A/locks.after-$ID || { echo "$ID: live locks changed; halted"; exit 7; }
  python3 - $R $ID $RUN $A $BEST $T0 $T1 $T2 $T3 $T4 $vrc <<'EOF'
import json, sys
R, ID, RUN, A, BEST = sys.argv[1:6]; t = list(map(int, sys.argv[6:11])); vrc = int(sys.argv[11])
import glob
d = glob.glob(f"{R}/work/{ID}-*")[0]
v = json.load(open(f"{d}/lab/{RUN}/verify/report.json")); sc = json.load(open(f"{d}/lab/{RUN}/set/setcheck.json"))
fr = json.load(open(f"{R}/logs/agecheck2/verdict/{RUN}-{ID}/CH{ID}/scores.json"))["frames"]
out = {"id": ID, "lab": RUN, "base": "realvisxl-v4.0", "set_match": sc["match"], "setcheck": sc["dirs"],
       "verify_locked": v["locked"], "best": v["best"], "epochs": [{k: e[k] for k in ("lora", "mean", "min", "hero_mean", "faces")} for e in v["epochs"]],
       "age_lock": BEST, "age_epoch": json.load(open(f"{A}/{ID}.age_epoch.json")), "frames": [{k: f.get(k) for k in f if k not in ("prompt", "negative")} for f in fr],
       "gate0_rejects": sum(1 for f in fr if not f["gate_ok"]), "live_locks_unchanged": True,
       "minutes": {"set": round((t[1] - t[0]) / 60, 1), "train": round((t[2] - t[1]) / 60, 1), "verify": round((t[3] - t[2]) / 60, 1),
                   "age": round((t[4] - t[3]) / 60, 1)}}
json.dump(out, open(f"{A}/{ID}.json", "w"), indent=1)
print(f"{ID} done: set_match {out['set_match']} locked {out['verify_locked']} best {v['best']['lora']} mean {v['best']['mean']} "
      f"hero {v['best']['hero_mean']} gate0 rejects {out['gate0_rejects']} minutes {out['minutes']}")
EOF
  printf '{"id": "%s", "lock": "%s", "sha256": "%s", "at": "%s"}\n' "$ID" "$L" "$sha" "$(date -u +%FT%TZ)" >> $M
  sync $M; [ "$(sha_of $ID)" = "$sha" ] || { echo "$ID: checkpoint did not read back; halted"; exit 5; }
  echo "$ID trained and checkpointed"
done
echo "run $RUN: all listed locks done"
