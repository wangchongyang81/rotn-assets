#!/usr/bin/env bash
# Self-test for the CH09 follow-on code (no GPU, no pod): ch09_run.sh's gate and halts, its steps 3-4 with a stubbed
# rebuild and anchors.py, age_epoch.py, ch09_readout.py, and rebuild_setcheck.py on the by-design mismatch.
# Usage: ch09_selftest.sh <repo root>
set -uo pipefail
REPO=$(cd "$1" && pwd); TOOLS=$REPO/pipeline/tools/agecheck; RUN2=$REPO/handoff/agecheck/run2
W=$(mktemp -d); trap 'rm -rf $W' EXIT; fail=0
ok() { echo "ok   $1"; }; bad() { echo "FAIL $1"; fail=1; }
expect() { [ "$2" = "$3" ] && ok "$1 (exit $3)" || bad "$1: exit $3, wanted $2"; }

build() {  # a fake volume: 68 locks, cast file, base, expression set
  rm -rf $W/R; R=$W/R; mkdir -p $R/pairs $R/logs/rebuild/v4base $R/models/checkpoints/realvisxl-v4.0 $R/work/09-raudri/idset/expr
  for i in $(seq -w 0 33); do
    for top in work hub/characters; do mkdir -p $R/$top/$i-c$i/lora; echo "lock $i $top" > $R/$top/$i-c$i/lora/rotn$i.safetensors; done
  done
  mv $R/work/09-c09 $R/work/09-raudri.tmp; cp -r $R/work/09-raudri.tmp/. $R/work/09-raudri/; rm -rf $R/work/09-raudri.tmp
  ls $R/work/[0-3][0-9]-*/lora/rotn[0-3][0-9].safetensors $R/hub/characters/[0-3][0-9]-*/lora/rotn[0-3][0-9].safetensors \
    | sort | xargs sha256sum > $R/logs/rebuild/v4base/locks.after-26
  cp $RUN2/ladder/rows-after-retype.jsonl $R/pairs/rows.jsonl
  echo base > $R/models/checkpoints/realvisxl-v4.0/RealVisXL_V4.0_fp16.safetensors
  sha256sum $R/models/checkpoints/realvisxl-v4.0/RealVisXL_V4.0_fp16.safetensors > $R/models/checkpoints/realvisxl-v4.0.sha256
  python3 -c "
from PIL import Image; import sys
for i in range(14):
    Image.new('RGB',(8,8)).save(f'$R/work/09-raudri/idset/expr/09-expr-{i}.png'); open(f'$R/work/09-raudri/idset/expr/09-expr-{i}.txt','w').write('rotn09, smile')"
}
gate() { ROTN_ROOT=$W/R GATE_ONLY=1 DEADLINE=$(( $(date +%s) + 7200 )) bash $TOOLS/ch09_run.sh > $W/out 2>&1; echo $?; }

build; expect "gate passes on the clean volume" 0 $(gate)
grep -q "gate ok" $W/R/logs/rebuild/ch09v4/gate.txt && ok "gate.txt written" || bad "gate.txt"
[ $(wc -l < $W/R/logs/rebuild/ch09v4/expr.sha256) -eq 28 ] && ok "28 expression hashes recorded" || bad "expr hashes"
build; rm $W/R/work/09-raudri/idset/expr/09-expr-3.png; expect "13 png halts" 7 $(gate)
build; echo junk > $W/R/work/09-raudri/idset/expr/09-expr-3.png; expect "a png that does not open halts" 7 $(gate)
build; mv $W/R/work/09-raudri/idset/expr/09-expr-3.txt $W/R/work/09-raudri/idset/expr/09-other.txt; expect "unpaired caption halts" 7 $(gate)
build; echo x >> $W/R/hub/characters/05-c05/lora/rotn05.safetensors; expect "a changed live lock halts" 7 $(gate)
build; sed -i '1s/held_skipped/held/' $W/R/pairs/rows.jsonl; expect "changed CH09 lines halt" 7 $(gate)
build; echo x >> $W/R/pairs/rows.jsonl; expect "changed cast file halts" 7 $(gate)
build; echo y >> $W/R/models/checkpoints/realvisxl-v4.0/RealVisXL_V4.0_fp16.safetensors; expect "changed base halts" 7 $(gate)
build; gate > /dev/null; [ ! -e $W/R/logs/rebuild/ch09v4/HALT ] && ok "no HALT file on a pass" || bad "HALT on a pass"

# set check on the by-design mismatch: face,hero,expr lab set against a stage-1 live lock (40 face + hero) -> exit 0
build; python3 - $W/R/hub/characters/09-c09/lora/rotn09.safetensors <<'EOF'
import json, struct, sys
meta = {"ss_dataset_dirs": json.dumps({"1_face": {"n_repeats": 1, "img_count": 40}, "100_hero": {"n_repeats": 100, "img_count": 1}}),
        "ss_tag_frequency": json.dumps({"1_face": {"rotn09": 40}, "100_hero": {"rotn09": 1}})}
h = json.dumps({"__metadata__": meta}).encode(); open(sys.argv[1], "wb").write(struct.pack("<Q", len(h)) + h)
EOF
mv $W/R/hub/characters/09-c09 $W/R/hub/characters/09-raudri
for d in 1_face:40 100_hero:1 1_expr:14; do n=${d#*:}; s=$W/R/work/09-raudri/lab/ch09v4/set/${d%:*}; mkdir -p $s
  for i in $(seq $n); do touch $s/$i.png; echo rotn09 > $s/$i.txt; done; done
ROTN_ROOT=$W/R python3 $TOOLS/rebuild_setcheck.py 09 ch09v4 > $W/sc; rc=$?
expect "set check exits 0 on the by-design mismatch" 0 $rc
python3 -c "import json;d=json.load(open('$W/R/work/09-raudri/lab/ch09v4/set/setcheck.json'));assert d['match'] is False" \
  && ok "set check records match False (expr folder not in the live lock)" || bad "set check match"

# age_epoch.py on the five rebuilds' real epochs
python3 - $TOOLS $RUN2/rebuild <<'EOF' && ok "age_epoch.py picks" || { echo "FAIL age_epoch.py"; exit 1; }
import json, sys; sys.path.insert(0, sys.argv[1]); import age_epoch as a
def rep(n):
    d = json.load(open(f"{sys.argv[2]}/{n}.json")); return {"locked": d["verify_locked"], "best": d["best"], "epochs": d["epochs"]}
assert a.pick(rep("26"))[0]["lora"] == "lora-26-000006.safetensors"                        # locked: verify's best
assert a.pick(rep("06"))[0]["lora"] == "lora-06-000004.safetensors"                        # 10 faces, hero 0.494 (last epoch had 8)
assert a.pick(rep("08"))[0]["lora"] == "lora-08-000004.safetensors"                        # 10 faces, hero 0.491 over 0.466
assert a.pick(rep("07"))[0]["lora"] == "lora-07.safetensors"                               # 11 faces, hero 0.468
e = lambda l, f, h, m: {"lora": l, "faces": f, "hero_mean": h, "mean": m, "min": 0.4}
r = {"locked": False, "epochs": [e("a", 10, 0.5, 0.6), e("b", 10, 0.5, 0.7), e("c", 9, 0.6, 0.9)]}
assert a.pick(r)[0]["lora"] == "b"                                                         # tie on hero -> higher mean; 9 faces not eligible
r = {"locked": False, "epochs": [e("a", 8, 0.5, 0.6), e("b", 9, 0.55, 0.5)]}
p = a.pick(r); assert p[0]["lora"] == "b" and p[2] is True                                 # no 10-face epoch: highest hero, flagged
EOF

# ch09_readout.py
python3 - $TOOLS <<'EOF' && ok "ch09_readout.py rules" || { echo "FAIL ch09_readout.py"; exit 1; }
import sys; sys.path.insert(0, sys.argv[1]); import ch09_readout as c
F = lambda v, s, age, yaw, ok=True: {"view": v, "seed": s, "age_est": age, "yaw": yaw, "gate_ok": ok}
r = c.readout({"verify_locked": True, "frames": [F("front", 1020, 30, 1.0), F("front", 1520, 31, -2.0), F("3q", 1020, 33, 16), F("3q", 1520, 34, 18)]})
assert r["primary"] == "front" and r["reads"]["front"]["close_years"] == 2.0 and r["floor"]["pass"]
assert r["reads"]["3q"]["close_years"] == 3.5 and r["reads"]["all"]["close_years"] == 2.75
r = c.readout({"verify_locked": True, "frames": [F("front", 1020, 30, 6.1), F("front", 1520, 31, 0), F("3q", 1020, 33, 16), F("3q", 1520, 34, 18)]})
assert r["primary"] == "3q" and r["front_confounded_seeds"] == [1020]                      # a front frame over 5 degrees
r = c.readout({"verify_locked": True, "frames": [F("front", 1020, 27, 0), F("front", 1520, 35, 0), F("3q", 1020, 33, 0), F("3q", 1520, 34, 0)]})
assert not r["floor"]["pass"] and r["floor"]["under"][0]["age"] == 27                      # one frame at 27 fails the set (mean 32.25)
r = c.readout({"verify_locked": False, "frames": [F("front", 1020, None, 0, False), F("front", 1520, 30, 0), F("3q", 1020, 33, 0), F("3q", 1520, 34, 0)]})
assert r["frames_missing"] == [{"view": "front", "seed": 1020}] and r["note"]               # a reject is missing; unlocked noted
r = c.readout({"verify_locked": True, "frames": [F("front", 1, 33, 0), F("front", 2, 33, 0)]})
assert r["reads"]["front"]["closed"] is False                                              # at or above the comparator is no close
v = c.readout({"frames": []}, [{"arc": 0.60, "yaw": 20.0, "arc_live": 0.569, "yaw_live": 22.9, "rate": 0.0032},
                                {"arc": 0.60, "yaw": 35.2, "arc_live": 0.627, "yaw_live": 25.2, "rate": 0.0032},
                                {"arc": None, "yaw": None, "arc_live": 0.6, "yaw_live": 1, "rate": 0.0032}])["vehicle"]
assert v[0]["bar"] == 0.569 and v[0]["clears_bar"] and v[0]["gain"] == 0                    # no gain: bar is her live arc
assert v[1]["bar"] == 0.595 and v[1]["clears_bar"] and v[1]["in_band_30_45"]               # 10 degrees gain: 0.627 - 0.032
assert v[2]["state"].startswith("no draw")
EOF

# ch09_run.sh steps 3-4 with stubs: rebuild_v4.sh writes 09.json, anchors.py writes a partial row
build; mkdir -p $W/T $W/S; cp $TOOLS/ch09_run.sh $TOOLS/ch09_readout.py $W/T/
mkdir -p $W/R/hub/characters/09-raudri/anchors; mv $W/R/hub/characters/09-c09/lora $W/R/hub/characters/09-raudri/ 2>/dev/null; rmdir $W/R/hub/characters/09-c09 2>/dev/null
ls $W/R/work/[0-3][0-9]-*/lora/rotn[0-3][0-9].safetensors $W/R/hub/characters/[0-3][0-9]-*/lora/rotn[0-3][0-9].safetensors \
  | sort | xargs sha256sum > $W/R/logs/rebuild/v4base/locks.after-26
echo '{"face-34": {"seed": 7031}, "body-34": {"seed": 7041}}' > $W/R/hub/characters/09-raudri/anchors/anchors.json
cat > $W/T/rebuild_v4.sh <<EOF
A=\$ROTN_ROOT/logs/rebuild/ch09v4; L=\$ROTN_ROOT/work/09-raudri/lab/ch09v4/lora; mkdir -p \$L; touch \$L/lora-09.safetensors
[ "\$ROTN_PARTS" = face,hero,expr ] || exit 3
python3 -c "import json;d=json.load(open('$RUN2/rebuild/26.json'));d['id']='09';json.dump(d,open('\$A/09.json','w'))"
echo '{"path": "'\$L/lora-09.safetensors'"}' > \$A/09.age_epoch.json
EOF
cat > $W/S/anchors.py <<'EOF'
import json, os, pathlib, sys
assert os.environ["ROTN_ANCHOR_LORA"].endswith("lab/ch09v4/lora/lora-09.safetensors") and os.environ["ROTN_BASE"] == "realvisxl-v4.0"
d = pathlib.Path(os.environ["ROTN_ROOT"]) / "work/09-raudri" / os.environ["ROTN_ANCHOR_OUT"]; d.mkdir(parents=True, exist_ok=True)
shot = sys.argv[2]; row = {"seed": int(os.environ["ROTN_ANCHOR_SEED"]), "arc": 0.58, "yaw": 21.0, "nsfw": 0.01}
if shot == "body-34": row = None                                                  # gate 0 kept nothing
(d / "anchors-partial.json").write_text(json.dumps({shot: row} if row else {}))
EOF
ROTN_ROOT=$W/R ROTN_SCRIPTS=$W/S ROTN_PY=python3 DEADLINE=$(( $(date +%s) + 7200 )) bash $W/T/ch09_run.sh > $W/out 2>&1; rc=$?
expect "full run with stubs ends done" 0 $rc
grep -q "^done" $W/R/logs/rebuild/ch09v4/END && ok "END says done" || { bad "END"; tail -5 $W/out; }
python3 -c "
import json; r=json.load(open('$W/R/logs/rebuild/ch09v4/readout.json'))
v=r['vehicle']; assert v[0]['anchor']=='face-34' and v[0]['seed']==7031 and v[0]['bar']==0.569 and v[1]['state'].startswith('no draw')
assert r['primary']=='front' and r['reads']['front']['ages']==[26,26]" && ok "vehicle rows and read-out from the stub run" || bad "stub read-out"
ROTN_ROOT=$W/R ROTN_SCRIPTS=$W/S ROTN_PY=python3 DEADLINE=$(( $(date +%s) + 60 )) bash $W/T/ch09_run.sh > $W/out 2>&1; rc=$?
expect "vehicle not started past the deadline" 11 $rc

# anchors.py's lab-lock guard (static: the override is refused without a single-shot lab trial or outside lab/)
grep -q 'ROTN_ANCHOR_LORA is for single-shot lab trials' $REPO/pipeline/scripts/anchors.py && \
grep -q '"/lab/" not in pathlib.Path(LAB_LORA).resolve' $REPO/pipeline/scripts/anchors.py && ok "anchors.py guards present" || bad "anchors.py guards"
bash -n $TOOLS/rebuild_v4.sh && bash -n $TOOLS/ch09_run.sh && python3 -m py_compile $REPO/pipeline/scripts/anchors.py && ok "syntax" || bad "syntax"
[ $fail -eq 0 ] && echo "ch09 self-test: all passed" || { echo "ch09 self-test: FAILED"; exit 1; }
