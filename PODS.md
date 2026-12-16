# PODS

Superseded (2026-12-16): the volume `rotn-vol` this runbook mounts was retired, and the ComfyUI era it
describes ended before the identity pipeline. The pod recipe is `handoff/HANDOFF-VENICE.md` section 6.1
(the kit, no volume). The volume's old files are archived in the Hugging Face repo `rotn-legacy`. Kept
for the record only.

Bring-up runbook. Fastest correct path first, long form after.
Region EU-RO-1 only. RTX 4090 @ $0.89/hr. One pod, one name, `PODNAME`.

## Pins — canonical, do not drift
CFGPIN=5.0 SMPIN=dpmpp_2m SCH=karras STP=40 CNS=0.97 MAX=1, 832x1216, seed 7.
Export these once before any loop.sh call; the smoke call and every queue run inherit them.
Seed is the fourth positional to loop.sh, not an env var.
`MAX` is per-run, not exported: the smoke sets 1, a queue run takes loop.sh's 8.

export CFGPIN=5.0 SMPIN=dpmpp_2m SCH=karras STP=40 CNS=0.97

## Directories — fixed
`/workspace` is the volume mount. Never mount at `/workspace/ComfyUI`.
`/workspace/comfy/input` skels. `/workspace/comfy/output` renders.
`/workspace/hf` HF cache. `/workspace/logs` logs.
`/opt/ComfyUI/output` symlinks to `/workspace/comfy/output`.

## Variables — derived, never typed
`P` is read from live pod output. Nothing below needs an edit.

export VOL=39dhm3ia6u REGION=EU-RO-1 GPU="NVIDIA GeForce RTX 4090"
export PODNAME=rotn-pilot
export K=$HOME/.ssh/id_ed25519
C() { scp -q -o StrictHostKeyChecking=no -i $K -P $P "$1" root@$R:"$2"; }
S() { ssh -o StrictHostKeyChecking=no -i $K -p $P root@$R "$1"; }
rotnid() { runpodctl pod list -o json 2>/dev/null | python3 -c '
import json,sys
try: P=json.load(sys.stdin)
except Exception: sys.exit(0)
P=P if isinstance(P,list) else P.get("pods",[])
m=[x for x in P if x.get("name","").startswith("rotn")
   and x.get("desiredStatus") in ("RUNNING","EXITED")]
m.sort(key=lambda x: x.get("desiredStatus")!="RUNNING")
print(m[0]["id"] if m else "")'; }
rotnall() { runpodctl pod list -o json 2>/dev/null | python3 -c '
import json,sys
try: P=json.load(sys.stdin)
except Exception: sys.exit(0)
P=P if isinstance(P,list) else P.get("pods",[])
for x in P:
    if x.get("name","").startswith("rotn"): print(x["id"])'; }
rotnstat() { runpodctl pod list -o json 2>/dev/null | python3 -c '
import json,sys
try: P=json.load(sys.stdin)
except Exception: sys.exit(0)
P=P if isinstance(P,list) else P.get("pods",[])
print(next((x.get("desiredStatus","") for x in P if x.get("id")==sys.argv[1]),""))' "$1"; }

## Volume
`rotn-vol`, id `39dhm3ia6u`, 150 GB, EU-RO-1. Mount is `/workspace` and nowhere else.
The volume outlives pods: teardown deletes pods, never the volume. Never recreate it.
A pod created outside EU-RO-1 cannot mount it — the create fails or comes up empty.
Models live at `comfy/models/checkpoints` and `comfy/models/controlnet` on the volume.

## Access
`sshinfo.sh ID` prints `IP PUBLIC`, read from `runtime.ports` private 22. Runtime is null while
EXITED, so resolve only after RUNNING — the start step below does that.
`100.65.x` addresses are pod-internal and do not route. `ssh.runpod.io` rejects this key.
Key is `$K`. The exec API is 403 with it; ssh is the only route.

## Quick path
Top to bottom. Do not skip a verify line.

set -euo pipefail
[ -n "$(rotnid)" ] && echo "pod up, skip create" || \
runpodctl create pod --name "$PODNAME" --gpuType "$GPU" --gpuCount 1 --region "$REGION" \
  --imageName runpod/pytorch:2.4.0-py3.11-cuda12.4.1-devel-ubuntu22.04 \
  --containerDiskSize 40 --volumeSize 0 --volumeMountPath /workspace \
  --networkVolumeId "$VOL" --ports "8188/http,22/tcp"
runpodctl pod list
for _ in $(seq 1 12); do
  PID=$(rotnid)
  if [ -n "$PID" ]; then break; fi
  sleep 5
done
[ -n "$PID" ] || { echo "pod never appeared in the pod list"; exit 1; }
export PID
st=$(rotnstat "$PID")
if [ "$st" = EXITED ]; then
  echo "pod $PID is EXITED, starting"
  runpodctl pod start "$PID"
fi
for _ in $(seq 1 60); do
  if [ "$(rotnstat "$PID")" = RUNNING ]; then break; fi
  sleep 5
done
[ "$(rotnstat "$PID")" = RUNNING ] || { echo "pod $PID still $(rotnstat "$PID") after 300s"; exit 1; }
export R=$(bash tools/runpod/sshinfo.sh "$PID" | cut -d" " -f1)
export P=$(bash tools/runpod/sshinfo.sh "$PID" | cut -d" " -f2)
[ -n "$R" ] && [ -n "$P" ] || { echo "sshinfo empty for $PID"; exit 1; }
printf 'pod %s port %s\n' "$PID" "$P"
S 'nvidia-smi --query-gpu=name,memory.total --format=csv,noheader'

## Provision — mirrors and dependencies
Tuna mirrors for apt and pip, hf-mirror for HF. Run once per pod.

S 'bash -s' <<'EOS'
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
export HF_ENDPOINT=https://hf-mirror.com
export HF_HOME=/workspace/hf
export HF_HUB_ENABLE_HF_TRANSFER=1
export PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple
export PIP_TRUSTED_HOST=pypi.tuna.tsinghua.edu.cn
sed -i 's|http://archive.ubuntu.com|https://mirrors.tuna.tsinghua.edu.cn|g' /etc/apt/sources.list
sed -i 's|http://security.ubuntu.com|https://mirrors.tuna.tsinghua.edu.cn|g' /etc/apt/sources.list
apt-get update -qq
apt-get install -y -qq git curl ffmpeg libgl1 libglib2.0-0
mkdir -p /workspace/hf /workspace/logs
mkdir -p /workspace/comfy/input /workspace/comfy/output
# restore-first: the 11-21/11-30 snapshots are the proven app, git is the fallback (pod-runbook 1)
if [ -s /workspace/images/comfy-app-LATEST.tar.gz ]; then
  tar xzf /workspace/images/comfy-app-LATEST.tar.gz -C /workspace
  if [ -d /workspace/comfy-app ] && [ ! -e /workspace/ComfyUI ]; then
    ln -sfnT /workspace/comfy-app /workspace/ComfyUI
  fi
fi
[ -d /workspace/ComfyUI ] || git clone --depth 1 --branch v0.47.0 https://github.com/Comfy-Org/ComfyUI /workspace/ComfyUI
cd /workspace/ComfyUI
pip install -q --upgrade pip
pip install -q -r requirements.txt
# torch trio LAST so ComfyUI's own requirements cannot leave a different build behind. Upstream now
# states cu130 for 20-series and up and torch 2.7 minimum, so the 4090 is inside that floor; cu128
# is below it but is the only recipe that has ever passed. Do not move the torch version and the
# cuda index in the same step. The trio is pinned because unpinned torchvision/torchaudio resolve
# to suit the newest torch and drag the build off 2.8.0. typing_extensions is pinned with it: 4.12
# lacks TypeIs and broke the import proof on 11-30.
pip install -q "typing_extensions>=4.13"
pip install -q torch==2.8.0 torchvision==0.23.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu128
pip install -q runpod "huggingface_hub[hf_transfer]"
python -c 'import torch,torchvision; assert torch.__version__.startswith("2.8.0"),torch.__version__; assert torchvision.__version__.startswith("0.23"),torchvision.__version__; assert torch.cuda.is_available(); print("TORCH",torch.__version__,torchvision.__version__)'
ln -sfnT /workspace/ComfyUI /opt/ComfyUI
ln -sfn /workspace/comfy/output /workspace/ComfyUI/output
echo provision-ok
EOS

## Checkpoints
Verify before every session. Both must be present.

S 'ls -l /workspace/ComfyUI/models/checkpoints /workspace/ComfyUI/models/controlnet'

Expect one SDXL checkpoint and openpose-xinsir-sdxl.safetensors. If either is missing:

export BUCKET=wangchongyang81/rotn-bin CKPT_SRC=models/lustify_v9_finalsdxl_.safetensors
export CKPT_FILE=lustify_v9_finalsdxl_.safetensors
export CN_REPO=Fannovel16/comfyui_controlnet_aux CN_FILE=openpose-xinsir-sdxl.safetensors
export HF_TOKEN=$(cat /workspace/hf/token 2>/dev/null || echo "")
[ -n "$HF_TOKEN" ] || { printf 'token EMPTY, bucket copy will 401\n'; exit 1; }
# HF_TOKEN is an OAuth token, expires 2026-12-19. Re-set from `hf auth token` before then.

S "BUCKET=$BUCKET CKPT_SRC=$CKPT_SRC CKPT_FILE=$CKPT_FILE CN_REPO=$CN_REPO CN_FILE=$CN_FILE HF_TOKEN=$HF_TOKEN bash -s" <<'EOS'
set -euo pipefail
export HF_ENDPOINT=https://hf-mirror.com HF_HOME=/workspace/hf HF_HUB_ENABLE_HF_TRANSFER=1
export HF_HUB_DISABLE_XET=1
[ -n "${HF_TOKEN:-}" ] || { echo "HF_TOKEN empty, bucket read will 401"; exit 1; }
mkdir -p /workspace/ComfyUI/models/checkpoints /workspace/ComfyUI/models/controlnet
hf buckets ls "$BUCKET/models" | grep -q "$CKPT_FILE" || { echo "checkpoint not in bucket"; exit 1; }
hf buckets cp "hf://buckets/$BUCKET/$CKPT_SRC" "/workspace/ComfyUI/models/checkpoints/$CKPT_FILE"
[ -s "/workspace/ComfyUI/models/checkpoints/$CKPT_FILE" ] || { echo "checkpoint copy failed"; exit 1; }
hf download "$CN_REPO" "$CN_FILE" --local-dir /workspace/ComfyUI/models/controlnet
echo ckpt-ok
EOS

## Start ComfyUI
`--fp16-unet` is required. The README's troubleshooting says to drop all command-line flags, but that
advice targets the perf flags; `--fp16-unet` is a memory flag and is the documented OOM fix, so it stays.

S 'cd /workspace/ComfyUI && nohup python main.py --listen 0.0.0.0 --port 8188 --fp16-unet >/workspace/logs/c.log 2>&1 &'
S 'sleep 8; curl -sf localhost:8188/system_stats | head -c 200; echo'

## Sync inputs
Every character uses pose `m`. The filename is `skel-<character>.png`, one file per character, pose
implied. A second pose exists only where a stance overrides `m`, as `skel-<character>-<pose>.png`.
`MANIFEST.txt` holds one md5 per file; 13 files are byte-identical twins on purpose, so a
per-character edit cannot reach its twin. Source is `art/skeletons/`, never `/tmp`.

export SKEL_CHARS="gauri arya"
for c in $SKEL_CHARS; do
  f=art/skeletons/skel-$c.png
  [ -s "$f" ] || { printf "missing %s\n" "$f"; exit 1; }
  C "$f" /workspace/comfy/input/skel-$c.png
  S "test -s /workspace/comfy/input/skel-$c.png" || { echo "copy failed $c"; exit 1; }
done
echo skels-ok

## Smoke test
One image, seed 7, before any queue run. `FAIL` or no `kept` means stop.

MAX=1 bash tools/runpod/loop.sh "$R" "$P" gauri smoke 7 2>&1 | grep -E '^a1 |EMPTY|kept'
printf 'smoke %s\n' "$(ls review/smoke-* 2>/dev/null | wc -l) files"

## Close — snapshot before teardown
Run the moment renders stop, before Teardown. `close_pod.sh` tars the app to the
volume, points `comfy-app-LATEST` at the newest, syncs models and snapshots to
`rotn-bin`, then size-verifies. It prints `MIRROR VERIFIED - safe to terminate`;
anything else stops the departure.

bash tools/close_session.sh "$PID"

## Teardown
Bills while idle. Remove the pod the moment the run ends.

ids=$(rotnall)
[ -n "$ids" ] || { echo "no pod named rotn"; exit 1; }
printf 'deleting %s\n' $ids
for id in $ids; do runpodctl pod delete "$id"; done
left=$(rotnall)
[ -z "$left" ] || { echo "still alive: $left"; exit 1; }
echo teardown-ok

## Do not
Do not use GraphQL, `runpodctl` only.
Do not mount the volume anywhere but `/workspace`.
Do not run without `--fp16-unet` on a 4090.
Do not leave the pod idle, it bills.
Do not write renders outside `/workspace/comfy/output`.
Do not skip the smoke test to save a minute.
Do not run the provision block twice, it reinstalls torch.
Do not let `P` go stale, re-derive it after any pod change.
Do not commit the token, it lives in `/workspace/hf/token`.
