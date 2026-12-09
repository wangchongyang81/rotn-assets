#!/usr/bin/env bash
# One-time (idempotent) setup of the rotn pipeline on the EU-RO-1 volume. Art-bible 14.
# Usage on the pod: bash /workspace/rotn/rotn-assets/pipeline/scripts/setup.sh
set -euo pipefail
R=/workspace/rotn
mkdir -p $R/{models,work,logs,hub,vendor} $R/models/{checkpoints,ipadapter,instantid,gate,insightface}
export HF_HOME=$R/models/.hf-cache HF_HUB_ENABLE_HF_TRANSFER=1

if [ ! -x $R/venv/bin/python ]; then
  python3 -m venv --system-site-packages $R/venv
fi
$R/venv/bin/pip install -q --upgrade pip
$R/venv/bin/pip install -q "diffusers==0.35.*" "transformers>=4.51,<4.57" accelerate safetensors "peft>=0.13" \
  "huggingface_hub[hf_transfer]" insightface onnxruntime-gpu opencv-python-headless pillow numpy

# Gate 0's exposed-body detector. --no-deps: it needs only onnxruntime, opencv and numpy, which are
# pinned above, and its own requirements would pull the CPU onnxruntime back in.
$R/venv/bin/pip install -q --no-deps "nudenet==3.4.2"
# insightface pulls CPU onnxruntime, which shadows the GPU build; keep only onnxruntime-gpu.
# Open: the newest onnxruntime-gpu (1.32 on 2026-12-08) is built for CUDA 13 and the image's torch
# ships CUDA 12.8, so its CUDA provider fails to load and insightface runs on the CPU (~0.2 s a
# read, about 5% of a try). A CUDA-12 build would lift that; none has been tested here yet.
if $R/venv/bin/pip show onnxruntime >/dev/null 2>&1; then
  $R/venv/bin/pip uninstall -q -y onnxruntime onnxruntime-gpu
  $R/venv/bin/pip install -q onnxruntime-gpu
fi
if [ ! -d $R/sd-scripts ]; then
  git clone -q https://github.com/kohya-ss/sd-scripts $R/sd-scripts
  git -C $R/sd-scripts checkout -q v0.9.1
fi
if [ ! -x $R/venv-train/bin/python ]; then
  python3 -m venv --system-site-packages $R/venv-train
  (cd $R/sd-scripts && $R/venv-train/bin/pip install -q -r requirements.txt)
fi
# sd-scripts pins an OpenCV built for NumPy 1; the image ships NumPy 2
$R/venv-train/bin/pip uninstall -q -y opencv-python 2>/dev/null || true
$R/venv-train/bin/pip install -q "opencv-python-headless>=4.10"

$R/venv/bin/python - <<'PY'
from huggingface_hub import snapshot_download as get
M = "/workspace/rotn/models"
get("SG161222/RealVisXL_V5.0", local_dir=f"{M}/checkpoints/realvisxl-v5.0",
    allow_patterns=["model_index.json", "scheduler/*", "tokenizer/*", "tokenizer_2/*", "*/config.json",
                    "*.fp16.safetensors", "RealVisXL_V5.0_fp16.safetensors", "README.md"])
get("h94/IP-Adapter", local_dir=f"{M}/ipadapter",
    allow_patterns=["sdxl_models/ip-adapter-plus-face_sdxl_vit-h.safetensors", "models/image_encoder/*"])
get("Falconsai/nsfw_image_detection", local_dir=f"{M}/gate/nsfw",
    allow_patterns=["config.json", "preprocessor_config.json", "model.safetensors"])
get("nateraw/vit-age-classifier", local_dir=f"{M}/gate/age",
    allow_patterns=["config.json", "preprocessor_config.json", "model.safetensors"])
get("madebyollin/sdxl-vae-fp16-fix", local_dir=f"{M}/vae-fp16-fix",
    allow_patterns=["config.json", "diffusion_pytorch_model.safetensors"])
get("openai/clip-vit-large-patch14", local_dir=f"{M}/clip",
    allow_patterns=["*.json", "*.txt", "model.safetensors"])
# The set engine (instantid.py): the IdentityNet ControlNet and its adapter weights.
get("InstantX/InstantID", local_dir=f"{M}/instantid",
    allow_patterns=["ControlNetModel/config.json", "ControlNetModel/diffusion_pytorch_model.safetensors", "ip-adapter.bin"])
print("models ok")
PY
# InstantID reads the hero with insightface's antelopev2 pack, the embedding it was trained on. The
# pack is not on the Hub; it comes from insightface's own release. Its licence, like buffalo_l's, is
# non-commercial research use: clear that before a commercial release (art-bible 14).
A=$R/models/insightface/models/antelopev2
if [ ! -f $A/glintr100.onnx ]; then
  T=$(mktemp -d)
  curl -fsSL -o $T/a.zip https://github.com/deepinsight/insightface/releases/download/v0.7/antelopev2.zip
  $R/venv/bin/python -c "import sys, zipfile; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])" $T/a.zip $T
  mkdir -p $A; find $T -name '*.onnx' -exec mv {} $A/ \;; rm -rf $T
fi
echo "4ab1d6435d639628a6f3e5008dd4f929edf4c4124b1a7169e1048f9fef534cdf  $A/glintr100.onnx" | sha256sum -c --quiet -
# The diffusers community pipeline for InstantID, vendored at the installed release and pinned by
# hash: it is code, and instantid.py imports it.
V=$R/vendor/pipeline_stable_diffusion_xl_instantid.py
if [ ! -f $V ]; then
  mkdir -p $R/vendor
  curl -fsSL -o $V https://raw.githubusercontent.com/huggingface/diffusers/v0.35.2/examples/community/pipeline_stable_diffusion_xl_instantid.py
fi
echo "8ae6b28eda98fd4e95cc62a52ae6a8896a01120baefed16c9d7c9fbf99bf6125  $V" | sha256sum -c --quiet -
# insightface buffalo_l downloads itself on first use into models/insightface
$R/venv/bin/python -c "
import sys; sys.path.insert(0,'$R/rotn-assets/pipeline/scripts'); from common import Face; Face(); print('insightface ok')"
sha256sum $R/models/checkpoints/realvisxl-v5.0/RealVisXL_V5.0_fp16.safetensors > $R/models/checkpoints/realvisxl-v5.0.sha256
echo "setup done"
