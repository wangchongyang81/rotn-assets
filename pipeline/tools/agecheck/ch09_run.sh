#!/usr/bin/env bash
# CH09 follow-on (handoff/agecheck/run2/CH09-PLAN.md; lead's second go 2026-12-13 with four fixes). Lab only, no install.
# Usage (pod): DEADLINE=<epoch s> ch09_run.sh            GATE_ONLY=1 runs the pod-up gate and stops.
# 1 gate, before the first render (exit 7 on any failure, HALT file written):
#     the 68 live locks equal lockrebuild's after-26 list (= its close list); cast file cf5629ac5744; CH09's lines 1ba4743f;
#     V4.0 base sha; the expression set 14 png + 14 txt, paired by name, every png opens; hashes kept as the record.
#   Not a gate: the set check against her live stage-1 metadata reads a mismatch by design (recorded, exit 0).
# 2 rebuild_v4.sh ch09v4 09 with ROTN_PARTS=face,hero,expr: set, train (V4.0, kohya seed 42), lock test (bars
#     unchanged), age frames on age_epoch.py's epoch; 68-lock hash before and after (exit 7 on change).
# 3 vehicle: face-34 and body-34 drawn once each on the same lock at the live anchors' seeds, no skeleton (anchors.py
#     lab mode, gate 0 inside, a reject is never kept); rows for the record only, the cast file is only read.
# 4 read-out (ch09_readout.py), close checks (locks, cast file, CH09's lines). Every ending writes $A/END.
set -euo pipefail
R=${ROTN_ROOT:-/workspace/rotn}; P=$R/pairs; T=$(cd "$(dirname "$0")" && pwd)
S=${ROTN_SCRIPTS:-$R/rotn-assets/pipeline/scripts}; PY=${ROTN_PY:-$R/venv/bin/python}
RUN=ch09v4; A=$R/logs/rebuild/$RUN; mkdir -p $A
REF=$R/logs/rebuild/v4base/locks.after-26; EXPR=$R/work/09-raudri/idset/expr
BASE=$R/models/checkpoints/realvisxl-v4.0; RATE=0.0032
export ROTN_BASE=realvisxl-v4.0
end() { echo "$1" > $A/END; echo "END: $1"; exit $2; }
halt() { echo "$1" > $A/HALT; end "halt: $1" 7; }
snap() { ls $R/work/[0-3][0-9]-*/lora/rotn[0-3][0-9].safetensors $R/hub/characters/[0-3][0-9]-*/lora/rotn[0-3][0-9].safetensors \
         | sort | xargs sha256sum > $1; }
cast() { c=$(sha256sum $P/rows.jsonl | cut -c1-12); [ "$c" = cf5629ac5744 ] || halt "cast file changed ($c)"
         h=$(head -2 $P/rows.jsonl | sha256sum | cut -c1-8); [ "$h" = 1ba4743f ] || halt "CH09 lines changed ($h)"; }
locks() { snap $A/locks.$1; [ $(wc -l < $A/locks.$1) -eq 68 ] || halt "lock list at $1 is not 68 files"
          cmp -s $REF $A/locks.$1 || halt "live locks changed at $1"; }
left() { [ $(( $(date +%s) + $1 )) -le ${DEADLINE:?set DEADLINE (epoch seconds)} ] || end "cap: $2 cannot finish before the deadline" 11; }
rm -f $A/END $A/HALT

# 1 gate
[ -s $REF ] || halt "no reference lock list $REF"
locks start; cast
want=$(cut -c1-64 $BASE.sha256); have=$(sha256sum $BASE/*.safetensors | cut -c1-64)
[ "$want" = "$have" ] || halt "V4.0 base sha $have is not $want"
np=$(ls $EXPR/*.png 2>/dev/null | wc -l); nt=$(ls $EXPR/*.txt 2>/dev/null | wc -l)
[ "$np" -eq 14 ] && [ "$nt" -eq 14 ] || halt "expression set is $np png + $nt txt, not 14 + 14"
python3 - $EXPR <<'EOF' || halt "expression set: a png does not open or lacks its caption"
import pathlib, sys
from PIL import Image
d = pathlib.Path(sys.argv[1])
for p in sorted(d.glob("*.png")):
    assert p.with_suffix(".txt").exists(), p.name
    Image.open(p).verify()
EOF
(cd $EXPR && sha256sum *.png *.txt) > $A/expr.sha256
echo "gate ok: 68 locks = after-26; cast cf5629ac5744; CH09 1ba4743f; base ${have:0:16}; expr 14 png + 14 txt" | tee $A/gate.txt
[ -z "${GATE_ONLY:-}" ] || end "gate only: ok" 0

# 2 rebuild (rebuild_v4.sh checks the deadline itself before the lock)
rc=0; ROTN_PARTS=face,hero,expr PER_LOCK_S=${PER_LOCK_S:-3600} DEADLINE=$DEADLINE bash $T/rebuild_v4.sh $RUN 09 || rc=$?
[ $rc -eq 0 ] || end "rebuild_v4.sh exit $rc" $rc
locks after-lock; cast
BEST=$(python3 -c "import json;print(json.load(open('$A/09.age_epoch.json'))['path'])")

# 3 vehicle
left ${VEHICLE_S:-900} "vehicle"
: > $A/vehicle.jsonl
AN=$R/hub/characters/09-raudri/anchors/anchors.json; [ -f $AN ] || AN=$R/work/09-raudri/anchors/anchors.json
for SHOT in face-34 body-34; do
  SEED=$(python3 -c "import json;print(json.load(open('$AN'))['$SHOT']['seed'])")
  OUT=lab/$RUN/vehicle/$SHOT; rm -rf $R/work/09-raudri/$OUT
  (cd $S && ROTN_ANCHOR_OUT=$OUT ROTN_ANCHOR_SEED=$SEED ROTN_ANCHOR_LORA=$BEST $PY anchors.py 09 $SHOT) \
    || end "anchors.py failed on $SHOT" 8
  python3 - $R/work/09-raudri/$OUT/anchors-partial.json $P/rows.jsonl $SHOT $SEED $BEST $RATE >> $A/vehicle.jsonl <<'EOF'
import json, os, sys
part, rows, shot, seed, lock, rate = sys.argv[1:7]
live = next(r for r in map(json.loads, open(rows)) if r["character"] == "CH09" and r["anchor"] == shot)
row = json.load(open(part)).get(shot) if os.path.exists(part) else None
out = {"character": "CH09", "anchor": shot, "rule": "exception", "rate": float(rate), "arc_live": live["arc_live"],
       "yaw_live": live["yaw_live"], "seed": int(seed), "lock": lock, "skeleton": None, "record_only": True,
       "arc": None if row is None else row["arc"], "yaw": None if row is None else row.get("yaw"),
       "gate": None if row is None else {k: row.get(k) for k in ("nsfw", "bare", "under20", "face20", "age_est", "covered")}}
print(json.dumps(out))
EOF
  locks after-$SHOT; cast
done

# 4 read-out and close
python3 $T/ch09_readout.py $A/09.json $A/vehicle.jsonl > $A/readout.json
locks close; cast
end "done: gate, lock, age, vehicle, read-out; 68 locks unchanged; cast file and CH09 lines unchanged" 0
