# Sourced by run.sh when ROTN_STAGE=2: the identity extension (art-bible 14, "Full identity").
# A character enters when its first lock is done. Its steps:
#   set    idset.py body, idset.py expr           the body set and the expression set
#   train  train.sh (stage 2)                     the same recipe on face, body and expression sets, into lora2/
#   close  verify.py (stage 2), idcheck.py,       the face bars, the body check and the proof sheets; then, only
#          anchors.py, export.py                  if both passed, the anchors again from the new lock
# A retrained lock that misses the face bars or the body check is a result, not a block: the
# character is marked done with work/NN/kept-v1 naming the reason, and its first lock stands.
state() {   # done | blocked | review (first lock not finished: wait) | approved
  local W; W=$(wdir $1)
  [ -f $L/blocked-$1 ] && { echo blocked; return; }
  [ -n "$W" ] && [ -f $W/done ] || { echo review; return; }
  [ -f $W/done2 ] && echo done || echo approved
}
stage() {
  local W; W=$(wdir $1)
  [ -f $W/idset/body.json ] && [ -f $W/idset/expr.json ] || { echo set; return; }
  [ -f $W/lora2/lora-$1.safetensors ] && echo close || echo train
}
build() {   # a set that comes out too thin is a result: her first lock stands and nothing is trained
  local W; W=$(wdir $1)
  [ -f $W/idset/body.json ] || try $1 idset-body $PY idset.py $1 body \
    || { settled $1 $W/idset/body-failed.json '"kept"' "the body set came out too small or with too few outfits"; return 1; }
  # The owner allowed LivePortrait on pod A (2026-12-10), so the expression set is made there and
  # nowhere else: a lane on a tagged pod leaves a character without one for later (2: deferred).
  [ -f $W/idset/expr.json ] || [ -z "$P" ] || return 2
  [ -f $W/idset/expr.json ] || try $1 idset-expr $PY idset.py $1 expr \
    || { settled $1 $W/idset/expr-failed.json '"kept"' "the expression set shows fewer than four expressions"; return 1; }
}
train() {
  train_busy && return 2
  try $1 train2 bash train.sh $1
}
# tidy <id>: a retrain leaves four epoch files of 170 MB; once the character is settled only the one
# the lock test chose is of use (the volume filled up on 2026-12-10). The first lock is not touched.
tidy() {
  local W best; W=$(wdir $1); [ -d $W/lora2 ] || return 0
  best=$(python3 -c "import json, sys; print(json.load(open(sys.argv[1]))['best']['lora'])" $W/verify2/report.json 2>/dev/null)
  [ -n "$best" ] && [ -f "$W/lora2/$best" ] || return 0
  for f in $W/lora2/lora-$1*.safetensors; do [ "$(basename $f)" = "$best" ] || rm -f $f; done
}
# settled <id> <report> <text> <reason>: the step ended with exit 3 and its report says why
settled() {
  [ -f $L/blocked-$1 ] && grep -q "$3" "$2" 2>/dev/null || return 1
  rm -f $L/blocked-$1; echo "$4" > $(wdir $1)/kept-v1; touch $(wdir $1)/done2; tidy $1
  say "$1 keeps her first lock: $4"
}
close() {
  local ID=$1 W; W=$(wdir $ID)
  if [ ! -f $W/lora2/rotn${ID}.safetensors ]; then
    try $ID verify2 $PY verify.py $ID || { settled $ID $W/verify2/report.json '"locked": false' "the retrained lock misses the face bars"; return 1; }
  fi
  if [ ! -f $W/idset/check.json ] || grep -q '"accepted": false' $W/idset/check.json; then
    try $ID idcheck $PY idcheck.py $ID || { settled $ID $W/idset/check.json '"accepted": false' "the retrained lock misses the body, neck, expression or age check"; return 1; }
  fi
  [ -f $W/anchors/anchors.json ] || try $ID anchors $PY anchors.py $ID || return 1
  try $ID export $PY export.py $ID || return 1
  touch $W/done2; tidy $ID; say "$ID done (full identity)"
}
