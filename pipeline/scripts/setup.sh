#!/usr/bin/env bash
# One-time (idempotent) setup of the rotn pipeline on the EU-RO-1 volume. Art-bible 14.
# Usage on the pod: bash /workspace/rotn/rotn-assets/pipeline/scripts/setup.sh
set -euo pipefail
R=/workspace/rotn
mkdir -p $R/{models,work,logs,hub} $R/models/{checkpoints,ipadapter,gate,insightface}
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
# insightface pulls CPU onnxruntime, which shadows the GPU build; keep only onnxruntime-gpu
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
print("models ok")
PY
# insightface buffalo_l downloads itself on first use into models/insightface
$R/venv/bin/python -c "
import sys; sys.path.insert(0,'$R/rotn-assets/pipeline/scripts'); from common import Face; Face(); print('insightface ok')"
sha256sum $R/models/checkpoints/realvisxl-v5.0/RealVisXL_V5.0_fp16.safetensors > $R/models/checkpoints/realvisxl-v5.0.sha256
echo "setup done"
