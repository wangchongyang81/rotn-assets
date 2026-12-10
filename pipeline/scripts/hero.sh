#!/usr/bin/env bash
# The lead's side of the approval gate (run.sh trains nothing on an unapproved hero).
#   hero.sh status                 every character in work/: state, proposed hero, warnings
#   hero.sh approve NN [NN ...]    approve the proposed hero of each character
#   hero.sh repick NN [SEED]       propose again (cand-SEED, or the best-ranked candidate); what the old hero built is set aside
#   hero.sh face NN SEED [COUNT]   render new candidates with cand-SEED's face under the dossier's hair (hero_from_face.py),
#                                  then propose again from the whole pool; waits in line for a GPU slot
#   hero.sh hair NN SEED '#rrggbb' [COUNT] ['#now']   repaint cand-SEED's hair in that colour, the face untouched
#                                  (hero_hair.py; '#now' names the hair's present colour where a crown hides the hairline),
#                                  then propose again from the whole pool; waits in line for a GPU slot
#   hero.sh rebuild NN [NN ...]    keep the approved hero; set aside its set, lock and anchors so the lane builds them again
#   hero.sh retire NN              move the whole work folder to work/_retired (after a token fix: fresh candidates)
#   hero.sh hold NN [NN ...]       stop the lanes working on a character once its current step ends
#   hero.sh unblock NN             let the lane retry a parked step, or release a hold
# repick, face, hair, rebuild and retire refuse while a lane is working on the character.
set -uo pipefail
R=/workspace/rotn; S=$R/rotn-assets/pipeline/scripts; PY=$R/venv/bin/python; L=$R/logs/lane
export HF_HOME=$R/models/.hf-cache PYTHONUNBUFFERED=1
mkdir -p $L $R/work/_retired
wdir() { ls -d $R/work/$1-* 2>/dev/null | head -1; }
held() { exec 7>$R/logs/id-$1.lock; flock -n 7 || { echo "$1 is being worked by a lane; try again when its step ends"; exit 1; }; }
slot() {    # run a command under one of the pod's two GPU slots, waiting in line with the lanes (as redo_anchors.sh does)
  local s r
  while :; do
    for s in 1 2; do
      exec 6>$R/logs/gpu${ROTN_POD:-}-$s.lock
      if flock -w 20 6; then (cd $S && "$@"); r=$?; exec 6>&-; return $r; fi
      exec 6>&-
    done
  done
}
aside() {   # move everything built on a hero into _old-<time>; the hero, its crop, the pick and the approval stay
  local W=$1 old=$1/_old-$(date -u +%m%d%H%M); mkdir -p $old
  # deliver and the sheets go too: left behind, an old portrait or lock-test sheet ships with the next lock
  for d in dataset lora verify train-logs deliver done; do [ -e $W/$d ] && mv $W/$d $old/; done
  for f in $W/anchors/* $W/review/dataset-sheet.jpg $W/review/verify-*.jpg $W/review/anchors-sheet.jpg; do
    [ -e $f ] || continue
    case $(basename $f) in hero.png|hero-face.png|pick.json|approved) ;; *) mv $f $old/ ;; esac
  done
  rmdir $old 2>/dev/null
  local n=${W##*/}; (cd $S && $PY export.py ${n%%-*} | tail -n 2)   # no lock now: export.py takes the character off the hub
}
cmd=${1:-status}; shift || true
case $cmd in
  status)
    for W in $R/work/[0-9]*/; do
      W=${W%/}; n=$(basename $W); id=${n%%-*}; st=review
      [ -f $W/anchors/hero.png ] || st=new
      [ -f $W/anchors/approved ] && st=approved
      [ -f $W/dataset/dataset.json ] && st=set
      [ -f $W/lora/lora-$id.safetensors ] && st=trained
      [ -f $W/lora/rotn$id.safetensors ] && st=locked
      [ -f $W/anchors/anchors.json ] && st=anchors
      [ -f $W/done ] && st=done
      [ -f $L/blocked-$id ] && st="BLOCKED:$(cat $L/blocked-$id)"
      hero=$([ -f $W/anchors/pick.json ] && $PY -c "import json,sys; p=json.load(open(sys.argv[1])); print(p['hero']['file'][5:9], ('WARN ' + '; '.join(p['warn'])) if p.get('warn') else '')" $W/anchors/pick.json 2>/dev/null)
      printf '%-16s %-16s cand %-2s %s\n' $n "$st" "$(ls $W/candidates 2>/dev/null | grep -c png)" "$hero"
    done ;;
  approve)
    for id in "$@"; do
      W=$(wdir $id); [ -n "$W" ] && [ -f $W/anchors/pick.json ] || { echo "$id has no proposed hero"; continue; }
      $PY -c "import json,sys; print(json.load(open(sys.argv[1]))['hero']['file'])" $W/anchors/pick.json > $W/anchors/approved
      echo "[$(date -u +%FT%TZ)] approved $id $(cat $W/anchors/approved)" | tee -a $R/logs/approvals.log
    done ;;
  repick)
    id=$1; seed=${2:-}; W=$(wdir $id); [ -n "$W" ] || { echo "$id has no work folder"; exit 1; }
    # The pick comes first: a seed that cannot be the hero (no such candidate, a turned face) changes
    # nothing, where setting the old build aside first left its approval in place and the lane
    # rebuilt the rejected hero. pick.py removes the old crop and the approval when it succeeds.
    held $id
    (cd $S && $PY pick.py $id $seed) || { echo "$id keeps its hero"; exit 1; }
    aside $W; rm -f $L/blocked-$id $L/fail-$id-*; echo "repicked $id (awaits approval)" ;;
  face)
    id=$1; seed=$2; W=$(wdir $id); [ -n "$W" ] || { echo "$id has no work folder"; exit 1; }
    held $id
    export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
    slot sh -c "$PY hero_from_face.py $id $seed ${3:-24} && $PY pick.py $id" || { echo "$id keeps its hero"; exit 1; }
    aside $W; rm -f $L/blocked-$id $L/fail-$id-*; echo "proposed $id again from the face of cand-$seed (awaits approval)" ;;
  hair)
    id=$1; seed=$2; hex=${3#\#}; W=$(wdir $id); [ -n "$W" ] || { echo "$id has no work folder"; exit 1; }
    held $id
    export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
    now=${5:-}; now=${now#\#}
    slot sh -c "$PY hero_hair.py $id $seed $hex ${4:-6} $now && $PY pick.py $id" || { echo "$id keeps its hero"; exit 1; }
    aside $W; rm -f $L/blocked-$id $L/fail-$id-*; echo "proposed $id again with the hair of cand-$seed repainted #$hex (awaits approval)" ;;
  rebuild)
    for id in "$@"; do
      W=$(wdir $id); [ -n "$W" ] && [ -f $W/anchors/approved ] || { echo "$id has no approved hero"; continue; }
      held $id; aside $W
      rm -f $L/blocked-$id $L/fail-$id-* && echo "[$(date -u +%FT%TZ)] rebuild $id: set, lock and anchors set aside" | tee -a $R/logs/approvals.log
    done ;;
  retire)
    id=$1; W=$(wdir $id); [ -n "$W" ] || { echo "$id has no work folder"; exit 1; }
    held $id
    n=$(( $(ls -d $R/work/_retired/$(basename $W)-v* 2>/dev/null | wc -l) + 1 ))
    mv $W $R/work/_retired/$(basename $W)-v$n && rm -f $L/blocked-$id $L/fail-$id-* && echo "retired $(basename $W) as v$n"
    (cd $S && $PY export.py $id | tail -n 2) ;;
  hold)
    for id in "$@"; do
      echo hold > $L/blocked-$id; echo "[$(date -u +%FT%TZ)] hold $id" | tee -a $R/logs/approvals.log
    done ;;
  unblock)
    rm -f $L/blocked-$1 $L/fail-$1-* && echo "unblocked $1" ;;
  *) sed -n '2,10p' $0 ;;
esac
