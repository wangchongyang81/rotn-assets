#!/usr/bin/env bash
# Self-test for fulllock.sh with stub pipeline scripts (no GPU): variant order, the full-lock rule (locked + accepted +
# 5 held), install only then, the r0 path, and the guards (another lock changed, her own lock changed early).
set -uo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); W=$(mktemp -d); trap 'rm -rf $W' EXIT; fail=0
ok() { echo "ok   $1"; }; bad() { echo "FAIL $1"; fail=1; }
build() {
  rm -rf $W/R; R=$W/R; mkdir -p $R/rotn-assets/pipeline/scripts $R/logs/fulllock
  for i in $(seq -w 0 33); do for top in work hub/characters; do mkdir -p $R/$top/$i-c$i/lora; echo "lock $i" > $R/$top/$i-c$i/lora/rotn$i.safetensors; done; done
  mkdir -p $R/work/07-c07/lora2; echo old > $R/work/07-c07/lora2/lora-07.safetensors
  ls $R/work/[0-3][0-9]-*/lora/rotn[0-3][0-9].safetensors $R/hub/characters/[0-3][0-9]-*/lora/rotn[0-3][0-9].safetensors | sort | xargs sha256sum > $R/logs/fulllock/locks.ref
  S=$R/rotn-assets/pipeline/scripts
  # stubs: behaviour per variant name comes from the lab name (fl-<name>)
  cat > $S/set2.py <<'EOF'
import os, sys; open(os.environ["ROTN_ROOT"] + "/calls", "a").write(f"set2 {os.environ['ROTN_LAB']} {os.environ['ROTN_EXPR_REPEATS']} face{os.environ['ROTN_FACE_REPEATS']} boost{os.environ.get('ROTN_EXPR_BOOST','')}\n")
EOF
  cat > $S/train.sh <<'EOF'
d=$(ls -d $ROTN_ROOT/work/$1-*)/lab/$ROTN_LAB/lora; mkdir -p $d; echo "trained $ROTN_LAB" > $d/lora-$1.safetensors
echo "train $ROTN_LAB $ROTN_LR $ROTN_EPOCHS" >> $ROTN_ROOT/calls
[ "${TOUCH_OTHER:-}" = "$ROTN_LAB" ] && echo x >> $ROTN_ROOT/work/05-c05/lora/rotn05.safetensors
[ "${TOUCH_OWN:-}" = "$ROTN_LAB" ] && echo x >> $ROTN_ROOT/work/07-c07/lora/rotn07.safetensors; exit 0
EOF
  cat > $S/verify.py <<'EOF'
import json, os, sys, glob
lab = os.environ["ROTN_LAB"]; d = glob.glob(os.environ["ROTN_ROOT"] + f"/work/{sys.argv[1]}-*")[0] + f"/lab/{lab}"
locked = lab != "fl-fa"; os.makedirs(d + "/verify", exist_ok=True)
best = {"lora": "lora-x", "mean": 0.7, "min": 0.5, "hero_mean": 0.52, "faces": 10}
eps = [best]
if lab in ("fl-fs", "fl-fz"):     # sweep: two more epochs pass the face bars, one does not
    eps += [{"lora": "lora-y", "mean": 0.66, "min": 0.45, "hero_mean": 0.51, "faces": 9},
            {"lora": "lora-z", "mean": 0.69, "min": 0.30, "hero_mean": 0.51, "faces": 9},
            {"lora": "lora-w", "mean": 0.60, "min": 0.42, "hero_mean": 0.50, "faces": 9}]
    for e in eps[1:]: open(d + "/lora/" + e["lora"], "w").write("epoch " + e["lora"])
json.dump({"locked": locked, "best": best, "epochs": eps}, open(d + "/verify/report.json", "w"))
if locked: open(d + f"/lora/rotn{sys.argv[1]}.safetensors", "w").write("best " + lab)
sys.exit(0 if locked else 3)
EOF
  cat > $S/idcheck.py <<'EOF'
import json, os, sys, glob
lab = os.environ["ROTN_LAB"]; d = glob.glob(os.environ["ROTN_ROOT"] + f"/work/{sys.argv[1]}-*")[0] + f"/lab/{lab}"
now = open(d + f"/lora/rotn{sys.argv[1]}.safetensors").read()
open(os.environ["ROTN_ROOT"] + "/calls", "a").write(f"idcheck {lab} {now}\n")
held = ["joy", "laughter", "anger", "fear"] + (["sorrow"] if lab in ("fl-fc", "fl-r0") or (lab == "fl-fs" and now == "epoch lora-w") else [])
json.dump({"accepted": lab != "fl-fb", "body_ok": True, "neck_ok": True, "expr_ok": True, "age_ok": True, "held_new": held,
           "held_first": ["joy"]}, open(d + "/check-dry.json", "w"))
EOF
  cat > $S/install_lab.py <<'EOF'
import glob, os, shutil, sys
R = os.environ["ROTN_ROOT"]; d = glob.glob(R + f"/work/{sys.argv[1]}-*")[0]
shutil.copy(d + f"/lab/{sys.argv[2]}/lora/rotn{sys.argv[1]}.safetensors", d + f"/lora/rotn{sys.argv[1]}.safetensors")
open(R + "/calls", "a").write(f"install {sys.argv[2]}\n"); print('{"installed": true}')
EOF
  cat > $S/idset.py <<'EOF'
import glob, os, sys
R = os.environ["ROTN_ROOT"]; d = glob.glob(R + f"/work/{sys.argv[1]}-*")[0] + f"/lab/{os.environ['ROTN_LAB']}/{sys.argv[2]}"
os.makedirs(d, exist_ok=True); open(d + "/x.png", "w").write("x")
open(R + "/calls", "a").write(f"idset {sys.argv[2]} {os.environ['ROTN_LAB']} {os.environ.get('ROTN_IDSET_N')}\n")
EOF
  cat > $S/anchors.py <<'EOF'
import os; open(os.environ["ROTN_ROOT"] + "/calls", "a").write("anchors\n")
EOF
  cat > $S/export.py <<'EOF'
import glob, os, shutil, sys
R = os.environ["ROTN_ROOT"]; i = sys.argv[1]
shutil.copy(glob.glob(R + f"/work/{i}-*")[0] + f"/lora/rotn{i}.safetensors", glob.glob(R + f"/hub/characters/{i}-*")[0] + f"/lora/rotn{i}.safetensors")
open(R + "/calls", "a").write("export\n")
EOF
}
run() { ROTN_ROOT=$W/R ROTN_FL_LOCAL=$W/R/local ROTN_POD=t bash -c "PY=python3; $(sed 's#PY=\$R/venv/bin/python#PY=python3#' $HERE/fulllock.sh)" fulllock.sh "$@" > $W/out 2>&1; echo $?; }

# fa: not locked; fb: locked, not accepted; fc: locked, accepted, 5 held -> install
build; rc=$(run 07 fa:3:3:100:1e-4:8:2:0 fb:3:3:200:1e-4:8:2:0 fc:6:5:100:5e-5:12:2:0 fd:1:1:1:1e-4:8:2:0)
[ "$rc" = 0 ] && ok "fc installs (exit 0)" || { bad "exit $rc"; cat $W/out; }
grep -q "install fl-fc" $W/R/calls && ! grep -q "fl-fd" $W/R/calls && ok "install after the first full pass; no later variant run" || bad "order"
! grep -q "install fl-fa\|install fl-fb" $W/R/calls && ok "no install on not-locked or not-accepted" || bad "early install"
grep -q "train fl-fc 5e-5 12" $W/R/calls && ok "lab recipe knobs passed" || bad "knobs"
[ "$(cat $W/R/hub/characters/07-c07/lora/rotn07.safetensors)" = "best fl-fc" ] && ok "hub carries the installed lock" || bad "hub"
[ $(grep -c '"variant"' $W/R/logs/fulllock/07.jsonl) -eq 3 ] && ok "three variant records" || bad "records"
grep -q '"full_lock": false' $W/R/logs/fulllock/07.jsonl && ok "4 held is not a full lock" || bad "held rule"
# r0: her existing retrain, no training
build; rc=$(run 07 r0:0:0:0:0:0:0:0)
[ "$rc" = 0 ] && ! grep -q "^train" $W/R/calls && grep -q "install fl-r0" $W/R/calls && ok "r0 re-checks lora2 without training and installs" || { bad "r0 $rc"; cat $W/out; }
# no pass at all
build; rc=$(run 07 fa:3:3:100:1e-4:8:2:0 fb:3:3:200:1e-4:8:2:0)
[ "$rc" = 3 ] && ! grep -q install $W/R/calls && ok "no full lock: exit 3, nothing installed" || bad "no-pass $rc"
# guards
build; rc=$(TOUCH_OTHER=fl-fa run 07 fa:3:3:100:1e-4:8:2:0)
[ "$rc" = 7 ] && ok "another character's lock changed: halt 7" || bad "other guard $rc"
build; rc=$(TOUCH_OWN=fl-fa run 07 fa:3:3:100:1e-4:8:2:0)
[ "$rc" = 7 ] && ok "her own lock changed before install: halt 7" || bad "own guard $rc"
build; echo y >> $W/R/work/12-c12/lora/rotn12.safetensors; rc=$(run 07 fc:6:5:100:5e-5:12:2:0)
[ "$rc" = 0 ] && ok "another of the 13 installing in parallel does not halt" || bad "parallel $rc"
# pod disk: a failed variant leaves a volume dir of records only; the installed one keeps its lock; nothing dangles
build; rc=$(run 07 fa:3:3:100:1e-4:8:2:0 fc:6:5:100:5e-5:12:2:0)
L=$W/R/work/07-c07/lab
[ -d $L/fl-fa ] && [ ! -L $L/fl-fa ] && [ -f $L/fl-fa/verify/report.json ] && [ ! -e $L/fl-fa/lora ] && [ ! -e $W/R/local/07-fa ] \
  && ok "failed variant: records on the volume, weights gone with the pod disk" || bad "settle fail"
[ ! -L $L/fl-fc ] && [ "$(cat $L/fl-fc/lora/rotn07.safetensors)" = "best fl-fc" ] && [ -f $L/fl-fc/check-dry.json ] \
  && ok "installed variant: settled on the volume with its lock" || bad "settle lock"
# keep: a finished lab is reused, not retrained (restart after the quota stop); verify reruns when no report
build; mkdir -p $W/R/work/07-c07/lab/fl-fc/lora; echo pre > $W/R/work/07-c07/lab/fl-fc/lora/lora-07.safetensors
rc=$(run 07 fc:6:5:100:5e-5:12:2:0:1)
[ "$rc" = 0 ] && ! grep -q "^train\|^set2" $W/R/calls && grep -q "install fl-fc" $W/R/calls && grep -q reused $W/R/logs/fulllock/07.jsonl \
  && ok "keep reuses the trained lab without set2 or training" || { bad "keep $rc"; cat $W/out; }
build; rc=$(run 07 fc:6:5:100:5e-5:12:2:0:1)
grep -q "^train fl-fc" $W/R/calls && ok "keep with no finished lab trains as usual" || bad "keep fallback"
# expr_n: the larger expression set is built once and copied into every variant that asks for it
build; rc=$(run 07 fa:3:3:100:1e-4:8:2:0:0:32 fb:3:3:200:1e-4:8:2:0:0:32 fc:6:5:100:5e-5:12:2:0:0:32)
[ "$rc" = 0 ] && [ $(grep -c "^idset expr fl-xset32 32" $W/R/calls) -eq 1 ] && [ -f $W/R/work/07-c07/lab/fl-xset32/expr/x.png ] \
  && [ -f $W/R/work/07-c07/lab/fl-fc/expr/x.png ] && ok "expr_n builds one larger expression set and reuses it" || { bad "expr_n $rc"; cat $W/out; }
build; rc=$(run 07 fc:6:5:100:5e-5:12:2:0)
! grep -q "^idset expr" $W/R/calls && ok "no expr_n: the live expression set, nothing built" || bad "expr_n default"
# sweep: the best epoch holds 4; of the others only y and w pass the face bars (z fails min); w holds 5 -> installed
build; rc=$(run 07 fs:1:8:150:1e-4:8:1:0)
[ "$rc" = 0 ] && grep -q "install fl-fs" $W/R/calls && [ "$(cat $W/R/work/07-c07/lora/rotn07.safetensors)" = "epoch lora-w" ] \
  && ! grep -q "idcheck fl-fs epoch lora-z" $W/R/calls && [ $(grep -c '"sweep"' $W/R/logs/fulllock/07.jsonl) -eq 2 ] \
  && ok "sweep reads the other face-passing epochs, best mean first, and installs the one that holds 5" || { bad "sweep $rc"; cat $W/out; cat $W/R/calls; }
build; rc=$(ROTN_FL_SWEEP=0 run 07 fs:1:8:150:1e-4:8:1:0)
[ "$rc" = 3 ] && ! grep -q '"sweep"' $W/R/logs/fulllock/07.jsonl && ok "ROTN_FL_SWEEP=0 reads the best epoch only" || bad "sweep off $rc"
build; rc=$(run 07 fz:1:8:150:1e-4:8:1:0)
[ "$rc" = 3 ] && [ $(grep -c '"sweep"' $W/R/logs/fulllock/07.jsonl) -eq 2 ] && ! grep -q install $W/R/calls \
  && ok "sweep with no full epoch: exit 3, nothing installed" || bad "sweep none $rc"
# face_repeats: passed to set2.py; 10 when the field is left out
build; rc=$(run 07 fa:3:3:100:1e-4:8:2:0 fc:1:8:300:1e-4:8:1:0:0:0:20)
grep -q "set2 fl-fa 3 face10 boost$" $W/R/calls && grep -q "set2 fl-fc 8 face20 boost$" $W/R/calls && ok "face_repeats reaches set2.py (default 10)" || { bad "face_repeats"; cat $W/R/calls; }
# boost: passed to set2.py; empty when the field is left out
build; rc=$(run 07 fb:1:8:150:1e-4:8:1:0:0:0:20:sorrow+surprise*3)
grep -q "set2 fl-fb 8 face20 boostsorrow+surprise\*3$" $W/R/calls && ok "boost reaches set2.py" || { bad "boost"; cat $W/R/calls; }
bash -n $HERE/fulllock.sh && ok "syntax" || bad "syntax"
[ $fail -eq 0 ] && echo "fulllock self-test: all passed" || { echo "fulllock self-test: FAILED"; exit 1; }
