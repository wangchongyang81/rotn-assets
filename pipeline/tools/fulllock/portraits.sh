#!/usr/bin/env bash
# Clothed game portraits from the full locks already installed (owner 2026-12-13): anchors.py's "portrait" shot for a
# companion (npc-N-lock.webp, 800x1200) and the class shots for the player (player-<class>-lock.webp, 683x1024), then
# export.py. Gate 0 runs inside anchors.py on every try; a shot with no clean try gets one more pass on fresh seeds.
# The 13 first-lock characters are refused here unless their full lock is installed.
# ROTN_PORTRAIT_SHOT=bond draws the higher-bond portrait instead (npc-N-bond.webp, 800x1200; companions only).
# Usage (pod): [ROTN_PORTRAIT_SHOT=bond] portraits.sh <id> [<id> ...]     log: logs/fulllock/portraits.jsonl
set -uo pipefail
R=${ROTN_ROOT:-/workspace/rotn}; S=$R/rotn-assets/pipeline/scripts; PY=$R/venv/bin/python; A=$R/logs/fulllock
FL13=" 07 08 09 12 15 16 18 21 22 23 25 29 32 "
for ID in "$@"; do
  DIR=$(ls -d $R/work/${ID}-*); TRIG=rotn$ID
  if [[ "$FL13" == *" $ID "* ]] && ! compgen -G "$DIR/lab/fl-*/installed.json" >/dev/null; then
    echo "{\"id\": \"$ID\", \"refused\": \"first lock only; no full lock installed\"}" >> $A/portraits.jsonl; continue
  fi
  before=$(sha256sum $DIR/lora/$TRIG.safetensors | cut -c1-64)
  WANT=${ROTN_PORTRAIT_SHOT:-portrait}
  if [ "$WANT" = bond ]; then
    [ "$ID" = 00 ] && { echo "{\"id\": \"00\", \"refused\": \"no bond portrait for the player\"}" >> $A/portraits.jsonl; continue; }
    SHOT=bond
  elif [ "$ID" = 00 ]; then SHOT=class-; mkdir -p $DIR/anchors/pre-lock-portraits
       cp -p $DIR/anchors/class-*.png $DIR/anchors/anchors.json $DIR/anchors/pre-lock-portraits/ 2>/dev/null
  else SHOT=portrait; fi
  rc=0; (cd $S && $PY anchors.py $ID $SHOT) || rc=$?
  if [ $rc -ne 0 ]; then rc=0; (cd $S && ROTN_ANCHOR_SEED_SHIFT=100 $PY anchors.py $ID $SHOT) || rc=$?; fi
  erc=0; (cd $S && $PY export.py $ID) || erc=$?
  after=$(sha256sum $DIR/lora/$TRIG.safetensors | cut -c1-64)
  SUF=$([ "$SHOT" = bond ] && echo bond || echo lock)
  python3 - $DIR $ID $SHOT $rc $erc $before $after $SUF >> $A/portraits.jsonl <<'EOF'
import json, sys, pathlib
d, i, shot, rc, erc, b, a, suf = sys.argv[1:]
rows = json.loads((pathlib.Path(d) / "anchors" / "anchors.json").read_text()) if (pathlib.Path(d) / "anchors" / "anchors.json").exists() else {}
got = {k: {f: v.get(f) for f in ("seed", "arc", "covered", "neck", "yaw")} for k, v in rows.items() if k.startswith(shot)}
files = sorted(str(p.relative_to(d)) for p in (pathlib.Path(d) / "deliver" / "portraits").glob(f"*-{suf}.webp"))
print(json.dumps({"id": i, "shot": shot, "anchors_rc": int(rc), "export_rc": int(erc), "rows": got, "files": files,
                  "lock_unchanged": a == b, "lock": a}))
EOF
  [ "$before" = "$after" ] || { echo "halt: $ID lock changed during portraits" >> $A/portraits.jsonl; exit 7; }
done
