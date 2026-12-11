#!/usr/bin/env bash
# Ladder R3b (clothed): one lab retrain of a character's lock on the set r3_captions.py rewrote, then the
# four scored verdict frames on it. The live lock, its sets and the hub are not touched.
# The recipe is train.sh's, unchanged (kohya seed 42, the live stage-2 arguments); the hero is the
# approved hero crop set2.py copied (it is not re-picked). Both are written to r3_config.json first.
# Usage (pod): r3_train.sh <id> <lab> <family> [extra negative]
set -euo pipefail
R=/workspace/rotn; ID=$1; LAB=$2; FAM=$3; XNEG=${4:-}
DIR=$(ls -d $R/work/${ID}-*); SET=$DIR/lab/$LAB/set; A=$R/logs/agecheck2
[ -f $SET/set2.json ] && [ -f $SET/r3_captions.json ] || { echo "no rewritten lab set for $LAB"; exit 3; }
HERO=$(python3 -c "import json,glob;print(json.load(open(glob.glob('$R/hub/characters/${ID}-*/report.json')[0]))['pick']['hero']['file'])")
python3 - "$SET" "$HERO" <<'EOF'
import json, sys, hashlib, pathlib, re
s, hero = pathlib.Path(sys.argv[1]), sys.argv[2]
t = pathlib.Path("/workspace/rotn/rotn-assets/pipeline/scripts/train.sh").read_text()
args = re.search(r"sdxl_train_network.py \\\n(.*?)\n\[", t, re.S).group(1)
json.dump({"hero_file": hero, "hero_seed": int(re.search(r"\d+", hero).group()),
           "kohya_seed": int(re.search(r"--seed (\d+)", t).group(1)),
           "train_sh_sha256": hashlib.sha256(t.encode()).hexdigest(),
           "recipe": " ".join(args.split()), "set2": json.load(open(s / "set2.json")),
           "captions": json.load(open(s / "r3_captions.json"))}, open(s / "r3_config.json", "w"), indent=1)
EOF
ROTN_LAB=$LAB bash $R/rotn-assets/pipeline/scripts/train.sh $ID
L=$DIR/lab/$LAB/lora/lora-${ID}.safetensors; [ -f $L ] || { echo "no lock trained"; exit 4; }
cd $A && TAG=$LAB LORA=$L EXTRA_NEG="$XNEG" $R/venv/bin/python verdict.py $FAM $ID
echo "r3 done $LAB"
