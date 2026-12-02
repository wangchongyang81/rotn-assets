# PODS

Bring-up runbook. Fastest correct path first, long form after.
Region EU-RO-1 only. RTX 4090 @ $0.89/hr. A100-SXM4-80GB @ $2.19/hr for batch.

## Pins — canonical, do not drift
CFGPIN=5.0 SMPIN=dpmpp_2m SCH=karras STP=40 CNS=0.97 MAX=1, 832x1216, seed 7.

## Directories — fixed
`/workspace` is the volume mount. Never mount at `/workspace/ComfyUI`.
`/workspace/comfy/input` skels. `/workspace/comfy/output` renders.
`/workspace/hf` HF cache. `/workspace/logs` logs.
`/opt/ComfyUI/output` symlinks to `/workspace/comfy/output`.

## Variables — derived, never typed
`P` is read from live pod output. Nothing below needs an edit.

export VOL=39dhm3ia6u REGION=EU-RO-1 GPU="NVIDIA GeForce RTX 4090"
export K=$HOME/.ssh/id_ed25519
export PID=$(runpodctl pod list | awk 'NR==2{print $1}')
export R=$(bash tools/runpod/sshinfo.sh "$PID" | cut -d" " -f1)
export P=$(bash tools/runpod/sshinfo.sh "$PID" | cut -d" " -f2)
C() { scp -q -o StrictHostKeyChecking=no -i $K -P $P "$1" root@$R:"$2"; }
S() { ssh -o StrictHostKeyChecking=no -i $K -p $P root@$R "$1"; }

## Quick path
Top to bottom. Do not skip a verify line.

set -euo pipefail
[ -n "$(runpodctl pod list | awk 'NR==2{print $1}')" ] && echo "pod up, skip create" || \
runpodctl create pod --name rotn --gpuType "$GPU" --gpuCount 1 --region "$REGION" \
  --imageName runpod/pytorch:2.4.0-py3.11-cuda12.4.1-devel-ubuntu22.04 \
  --containerDiskSize 40 --volumeSize 0 --volumeMountPath /workspace \
  --networkVolumeId "$VOL" --ports "8188/http,22/tcp"
runpodctl pod list
export R=$(bash tools/runpod/sshinfo.sh "$PID" | cut -d" " -f1)
export P=$(bash tools/runpod/sshinfo.sh "$PID" | cut -d" " -f2)
printf 'port %s\n' "$P"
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
[ -d /workspace/ComfyUI ] || git clone --depth 1 https://github.com/comfyanonymous/ComfyUI /workspace/ComfyUI
cd /workspace/ComfyUI
pip install -q --upgrade pip
pip install -q torch==2.8.0 torchvision torchaudio --index-url https://download.pytorch.org/whl/cu128
pip install -q -r requirements.txt
pip install -q runpod "huggingface_hub[hf_transfer]"
mkdir -p /opt/ComfyUI && ln -sfn /workspace/comfy/output /opt/ComfyUI/output
ln -sfn /workspace/comfy/output /workspace/ComfyUI/output
echo provision-ok
EOS

## Checkpoints
Verify before every session. Both must be present.

S 'ls -l /workspace/ComfyUI/models/checkpoints /workspace/ComfyUI/models/controlnet'

Expect one SDXL checkpoint and openpose-xinsir-sdxl.safetensors. If either is missing:

export CKPT_REPO=<org>/<sdxl-repo> CKPT_FILE=<sdxl.safetensors>
export CN_REPO=Fannovel16/comfyui_controlnet_aux CN_FILE=openpose-xinsir-sdxl.safetensors
export HF_TOKEN=$(cat /workspace/hf/token 2>/dev/null || echo "")
[ -n "$HF_TOKEN" ] && printf 'token loaded\n' || printf 'token EMPTY, gated repos will 401\n'

S "CKPT_REPO=$CKPT_REPO CKPT_FILE=$CKPT_FILE CN_REPO=$CN_REPO CN_FILE=$CN_FILE bash -s" <<'EOS'
set -euo pipefail
export HF_ENDPOINT=https://hf-mirror.com HF_HOME=/workspace/hf HF_HUB_ENABLE_HF_TRANSFER=1
export HF_HUB_DISABLE_XET=1
if [ -n "${HF_TOKEN:-}" ]; then export HF_TOKEN; fi
mkdir -p /workspace/ComfyUI/models/checkpoints /workspace/ComfyUI/models/controlnet
hf download "$CKPT_REPO" "$CKPT_FILE" --local-dir /workspace/ComfyUI/models/checkpoints
hf download "$CN_REPO" "$CN_FILE" --local-dir /workspace/ComfyUI/models/controlnet
echo ckpt-ok
EOS

## Start ComfyUI
`--fp16-unet` is required on a 4090. `--highvram` only on A100.

S 'cd /workspace/ComfyUI && nohup python main.py --listen 0.0.0.0 --port 8188 --fp16-unet >/workspace/logs/c.log 2>&1 &'
S 'sleep 8; curl -sf localhost:8188/system_stats | head -c 200; echo'

## Sync inputs
C /tmp/skels/skel-gauri.png /workspace/comfy/input/
C /tmp/skels/skel-arya.png /workspace/comfy/input/
S 'ls -l /workspace/comfy/input'

## Smoke test
One image, seed 7, before any queue run. `FAIL` or no `kept` means stop.

CFGPIN=5.0 SMPIN=dpmpp_2m SCH=karras STP=40 CNS=0.97 MAX=1 \
  bash tools/runpod/loop.sh "$R" "$P" gauri smoke 7 2>&1 | grep -E '^a1 |EMPTY|kept'
printf 'smoke %s\n' "$(ls review/smoke-* 2>/dev/null | wc -l) files"

## Teardown
Bills while idle. Remove the pod the moment the run ends.

export PID=$(runpodctl pod list | awk 'NR==2{print $1}')
printf 'pod %s\n' "$PID"
runpodctl remove pod "$PID"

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
