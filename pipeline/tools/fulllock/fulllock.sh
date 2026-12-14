#!/usr/bin/env bash
# Full-lock push for the 13 first-lock characters (owner 2026-12-13): try recipes in lab until one passes every check
# the other 21 passed, then install it, draw the anchors again from it and export it to the hub.
# Usage (pod): ROTN_POD=<tag> fulllock.sh <id> <variant> [<variant> ...]
#   variant  name:body_repeats:expr_repeats:hero_repeats:lr:epochs:save_every:fit[:keep[:expr_n[:face_repeats[:boost]]]]
#            expr_n > 0 trains on a larger expression set of her own (idset.py expr with ROTN_IDSET_N=expr_n, built
#            once into lab/fl-xset<expr_n>/ and reused by later variants and rounds) in place of idset/expr (16);
#            face_repeats sets the face images' repeats in the set (set2.py ROTN_FACE_REPEATS; default 10, as before);
#            boost, e.g. sorrow+surprise*3, trains those expressions' images at that many times expr_repeats
#            (set2.py ROTN_EXPR_BOOST; empty, as before);
#            keep = 1 reuses that variant's lab if its training finished (its final epoch file is there), and its
#            lock test too where report.json is already written (restart after the 12-13 volume-quota stop);
#            fit = 1 builds a fitted body set in the lab (idset.py body, ROTN_BODY_FIT), reused by later fit variants;
#            name r0 = re-check her existing retrained lock (lora2/) on today's pipeline, no training
#            name r1 = re-check her live first lock (lora/rotnNN) on today's pipeline, no training
# Per variant (all in work/NN/lab/fl-<name>/, nothing live is touched until install):
#   set2.py -> train.sh (live base V5.0) -> verify.py (same 12 cells and bars) -> idcheck.py dry (body, neck, expression,
#   age; gate 0 on every image) -> accepted and at least 5 expressions held (the stage-2 bar) -> install_lab.py ->
#   anchors.py (gate 0 inside) -> export.py -> hub copy hashed against the live lock.
# Epoch sweep (owner, 2026-12-14: every one must reach a full lock): verify.py chooses the epoch with the best face
# scores and idcheck.py reads only that one. When it is not a full lock, up to ROTN_FL_SWEEP (default 2) other epochs
# that pass the same face bars on their own (mean 0.55, min 0.40, hero 0.50, faces 9) are read by idcheck.py too,
# best mean first; the first that is a full lock becomes the lab's lock (lab/lora/rotnNN) and is installed. Bars,
# checks and gate 0 are unchanged; each epoch read leaves a record ("sweep") and its check-dry-<epoch>.json.
# Integrity: every lock of the other 33 characters is hashed before and after each step against locks.ref; any
# change halts (exit 7). Her own lock changes only at install, and the change is logged with both shas.
# Results: logs/fulllock/<id>.jsonl, one line per variant and one for the install; logs/fulllock/<id>.END.
# Disk (12-13, the volume hit its quota): a variant trains in the pod's own disk ($ROTN_FL_LOCAL, linked in as
# lab/fl-<name>). A variant that fails leaves only its records on the volume (verify report and proofs, check-dry);
# its epoch weights and training set go with the pod disk. An installed variant is copied to the volume in full but
# for the epoch files it did not install.
set -uo pipefail
R=${ROTN_ROOT:-/workspace/rotn}; S=$R/rotn-assets/pipeline/scripts; PY=$R/venv/bin/python
ID=$1; shift; DIR=$(ls -d $R/work/${ID}-*); TRIG=rotn$ID
A=$R/logs/fulllock; mkdir -p $A; J=$A/$ID.jsonl; REF=$A/locks.ref
export ROTN_POD=${ROTN_POD:-fl$ID}
LOCAL=${ROTN_FL_LOCAL:-/root/fl}
# settle <lab>: turn a pod-disk lab into a volume dir holding its records (and, with "lock", her installed lock).
settle() { local L=$1 T; [ -L $L ] || return 0; T=$(readlink $L); rm $L; mkdir -p $L
           for x in $T/*; do case $(basename $x) in lora|set|body) ;; *) cp -r $x $L/ ;; esac; done
           [ -f $T/body.json ] && cp $T/body.json $L/
           if [ "${2:-}" = lock ]; then mkdir -p $L/lora; cp $T/lora/$TRIG.safetensors $L/lora/; fi
           [ "$FITSRC" = "$T" ] || rm -rf $T; }
end() { echo "$1" > $A/$ID.END; echo "$ID END: $1"; exit $2; }
snap() { ls $R/work/[0-3][0-9]-*/lora/rotn[0-3][0-9].safetensors $R/hub/characters/[0-3][0-9]-*/lora/rotn[0-3][0-9].safetensors \
         | sort | xargs sha256sum > $1; }
# The other 20 full locks and the player must not move at all. The 13 may change only by their own install (several
# pods install in parallel), so their lines are left out here and each install logs both shas.
FL13="07 08 09 12 15 16 18 21 22 23 25 29 32"
others() { local f=$1; for i in $FL13 $ID; do f=$(echo "$f" | grep -v -e "/work/${i}-" -e "/hub/characters/${i}-"); done; echo "$f"; }
own() { grep -e "/work/${ID}-" -e "/hub/characters/${ID}-" $1; }
INSTALLED=""
guard() { snap $A/$ID.locks.$1; [ "$(others "$(cat $REF)")" = "$(others "$(cat $A/$ID.locks.$1)")" ] || end "halt: another character's lock changed at $1" 7
          if [ -z "$INSTALLED" ]; then [ "$(own $REF)" = "$(own $A/$ID.locks.$1)" ] || end "halt: her own lock changed before any install, at $1" 7
          else [ "$(own $A/$ID.locks.$1 | cut -c1-64 | sort -u)" = "$INSTALLED" ] || end "halt: her lock is not the installed lock at $1" 7; fi; }
rec() { echo "$1" >> $J; }
[ -s $REF ] || end "halt: no reference lock list $REF" 7
rm -f $A/$ID.END; guard start
FITSRC=""
for V in "$@"; do
  IFS=: read -r NAME BR ER HR LR EP EV FIT KEEP XN FR BOOST <<< "$V"; LAB=fl-$NAME; L=$DIR/lab/$LAB; T0=$(date +%s)
  REUSE=""; [ "${KEEP:-0}" = 1 ] && [ -f $L/lora/lora-${ID}.safetensors ] && REUSE=1
  if [ -z "$REUSE" ]; then rm -rf $L $LOCAL/$ID-$NAME; mkdir -p $LOCAL/$ID-$NAME $DIR/lab; ln -s $LOCAL/$ID-$NAME $L; fi
  if [ -n "$REUSE" ]; then
    rec "{\"variant\": \"$NAME\", \"reused\": \"trained lab kept from the run stopped by the volume quota\"}"
  elif [ "$NAME" = r0 ]; then           # her existing retrained lock, re-checked as it is
    mkdir -p $L/lora; ls $DIR/lora2/lora-${ID}*.safetensors >/dev/null 2>&1 || { rec "{\"variant\": \"$NAME\", \"skipped\": \"no lora2 epoch files\"}"; continue; }
    cp $DIR/lora2/lora-${ID}*.safetensors $L/lora/
  elif [ "$NAME" = r1 ]; then           # her live first lock, re-checked as it is (installing it changes nothing)
    mkdir -p $L/lora; cp $DIR/lora/rotn${ID}.safetensors $L/lora/lora-${ID}.safetensors
  else
    if [ "$FIT" = 1 ]; then
      if [ -n "$FITSRC" ] && [ -d $FITSRC/body ]; then cp -r $FITSRC/body $FITSRC/body.json $L/
      else (cd $S && ROTN_LAB=$LAB ROTN_BODY_FIT=1 $PY idset.py $ID body) || { rec "{\"variant\": \"$NAME\", \"failed\": \"idset body\"}"; continue; }
           FITSRC=$(readlink -f $L); fi
    fi
    if [ "${XN:-0}" -gt 0 ]; then         # the larger expression set, built once on the volume
      XS=$DIR/lab/fl-xset$XN
      if ! ls $XS/expr/*.png >/dev/null 2>&1; then
        (cd $S && ROTN_LAB=fl-xset$XN ROTN_IDSET_N=$XN $PY idset.py $ID expr) || { rec "{\"variant\": \"$NAME\", \"failed\": \"idset expr $XN\"}"; continue; }
      fi
      rm -rf $L/expr; cp -r $XS/expr $L/; [ -f $XS/expr.json ] && cp $XS/expr.json $L/
    fi
    (cd $S && ROTN_LAB=$LAB ROTN_FACE_REPEATS=${FR:-10} ROTN_EXPR_BOOST=${BOOST:-} ROTN_BODY_REPEATS=$BR ROTN_EXPR_REPEATS=$ER ROTN_HERO_REPEATS=$HR $PY set2.py $ID face,hero,body,expr) \
      || { rec "{\"variant\": \"$NAME\", \"failed\": \"set2\"}"; continue; }
    guard set-$NAME
    (cd $S && ROTN_LAB=$LAB ROTN_LR=$LR ROTN_EPOCHS=$EP ROTN_SAVE_EVERY=$EV bash train.sh $ID) || { rec "{\"variant\": \"$NAME\", \"failed\": \"train\"}"; continue; }
  fi
  guard train-$NAME
  vrc=0
  if [ -n "$REUSE" ] && python3 -c "import json,sys; sys.exit(0 if json.load(open('$L/verify/report.json')).get('locked') is not None else 1)" 2>/dev/null; then
    python3 -c "import json,sys; sys.exit(0 if json.load(open('$L/verify/report.json')).get('locked') else 1)" || vrc=1
  else (cd $S && ROTN_LAB=$LAB $PY verify.py $ID) || vrc=$?; fi
  guard verify-$NAME
  crc=-; if [ $vrc -eq 0 ]; then crc=0; (cd $S && ROTN_LAB=$LAB $PY idcheck.py $ID) || crc=$?; guard idcheck-$NAME; fi
  python3 - $L "$V" $vrc $crc $T0 >> $J <<'EOF'
import json, os, sys, time
L, V, vrc, crc, t0 = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], int(sys.argv[5])
rep = json.load(open(f"{L}/verify/report.json")) if os.path.exists(f"{L}/verify/report.json") else {}
chk = json.load(open(f"{L}/check-dry.json")) if os.path.exists(f"{L}/check-dry.json") else {}
held = chk.get("held_new") or []
full = bool(rep.get("locked") and chk.get("accepted") and len(held) >= 5)
print(json.dumps({"variant": V, "locked": rep.get("locked"), "best": {k: rep.get("best", {}).get(k) for k in ("lora", "mean", "min", "hero_mean", "faces")},
                  "epochs": [{k: e[k] for k in ("lora", "mean", "min", "hero_mean", "faces")} for e in rep.get("epochs", [])],
                  "check": {k: chk.get(k) for k in ("accepted", "body_ok", "neck_ok", "expr_ok", "age_ok")}, "held_new": held,
                  "held_first": chk.get("held_first"), "width": chk.get("width"), "neck": {k: (chk.get("neck") or {}).get(k) for k in ("cap", "first", "new")},
                  "full_lock": full, "verify_rc": vrc, "idcheck_rc": crc, "minutes": round((time.time() - t0) / 60, 1)}))
EOF
  if [ $vrc -eq 0 ] && ! tail -1 $J | grep -q '"full_lock": true' && [ "${ROTN_FL_SWEEP:-2}" -gt 0 ]; then
    BEST=$(python3 -c "import json; print(json.load(open('$L/verify/report.json'))['best']['lora'])")
    [ -f $L/check-dry.json ] && cp $L/check-dry.json $L/check-dry-${BEST%.safetensors}.json
    for EPF in $(python3 - $L/verify/report.json "$BEST" ${ROTN_FL_SWEEP:-2} <<'EOF'
import json, sys
rep, best, k = json.load(open(sys.argv[1])), sys.argv[2], int(sys.argv[3])
ok = [e for e in rep.get("epochs", []) if e["lora"] != best and e["mean"] is not None and e["mean"] >= 0.55
      and (e["min"] or 0) >= 0.40 and (e["hero_mean"] or 0) >= 0.50 and (e["faces"] or 0) >= 9]
print(" ".join(e["lora"] for e in sorted(ok, key=lambda e: -e["mean"])[:k]))
EOF
); do
      [ -f $L/lora/$EPF ] || continue
      cp $L/lora/$EPF $L/lora/$TRIG.safetensors.part && mv $L/lora/$TRIG.safetensors.part $L/lora/$TRIG.safetensors
      rm -f $L/check-dry.json; crc=0; (cd $S && ROTN_LAB=$LAB $PY idcheck.py $ID) || crc=$?; guard sweep-$NAME
      [ -f $L/check-dry.json ] && cp $L/check-dry.json $L/check-dry-${EPF%.safetensors}.json
      python3 - $L "$V" "$EPF" $crc >> $J <<'EOF'
import json, os, sys
L, V, epf, crc = sys.argv[1:5]
rep = json.load(open(f"{L}/verify/report.json"))
e = next(e for e in rep["epochs"] if e["lora"] == epf)
chk = json.load(open(f"{L}/check-dry.json")) if os.path.exists(f"{L}/check-dry.json") else {}
held = chk.get("held_new") or []
full = bool(chk.get("accepted") and len(held) >= 5)
print(json.dumps({"variant": V, "sweep": epf, "locked": True, "best": {k: e[k] for k in ("lora", "mean", "min", "hero_mean", "faces")},
                  "check": {k: chk.get(k) for k in ("accepted", "body_ok", "neck_ok", "expr_ok", "age_ok")}, "held_new": held,
                  "held_first": chk.get("held_first"), "width": chk.get("width"), "neck": {k: (chk.get("neck") or {}).get(k) for k in ("cap", "first", "new")},
                  "full_lock": full, "idcheck_rc": crc}))
EOF
      tail -1 $J | grep -q '"full_lock": true' && break
    done
  fi
  if tail -1 $J | grep -q '"full_lock": true'; then
    (cd $S && $PY install_lab.py $ID $LAB) >> $J || end "install refused for $LAB" 9
    INSTALLED=$(sha256sum $L/lora/$TRIG.safetensors | cut -c1-64)
    settle $L lock; [ "$(sha256sum $L/lora/$TRIG.safetensors | cut -c1-64)" = "$INSTALLED" ] || end "settled lab lock is not the installed lock" 10
    (cd $S && $PY export.py $ID) || end "export failed after install ($LAB)" 10
    guard install
    arc=0; (cd $S && $PY anchors.py $ID) || arc=$?
    if [ $arc -ne 0 ]; then (cd $S && ROTN_ANCHOR_SEED_SHIFT=100 $PY anchors.py $ID) || arc=$?; fi
    (cd $S && $PY export.py $ID) || end "export failed after the anchors ($LAB)" 10
    live=$(sha256sum $DIR/lora/$TRIG.safetensors | cut -c1-64); hub=$(sha256sum $R/hub/characters/${ID}-*/lora/$TRIG.safetensors | cut -c1-64)
    [ "$live" = "$hub" ] || end "hub lock $hub is not the live lock $live" 10
    guard close
    rec "{\"installed\": \"$LAB\", \"sha256\": \"$live\", \"anchors_rc\": $arc}"
    end "full lock: $LAB installed ($live); anchors rc $arc" 0
  fi
  settle $L
done
end "no variant reached a full lock; her first lock stands" 3
