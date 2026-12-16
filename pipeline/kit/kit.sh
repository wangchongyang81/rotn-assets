#!/usr/bin/env bash
# The rotn kit's entry point on a pod (2026-12-16). Runs kit.py with its own small Python environment, kept apart
# from the pipeline's venv so nothing the kit installs can change what the pipeline imports.
# First run on a fresh pod (HF_TOKEN comes from the RunPod secret hf_token; see HANDOFF-VENICE.md 6.1):
#   curl -fsSL -H "Authorization: Bearer $HF_TOKEN" \
#     https://huggingface.co/wangchongyang81/rotn-runtime/resolve/main/pipeline/kit/kit.sh -o /root/kit.sh
#   bash /root/kit.sh boot render          # or: boot full
# After boot the kit is at /workspace/rotn/rotn-assets/pipeline/kit/: kit.sh pull 02 | push | status
set -euo pipefail
K=/root/.kitpy; R=${ROTN_ROOT:-/workspace/rotn}
[ -n "${HF_TOKEN:-}" ] || { echo "HF_TOKEN is not set: start the pod with HF_TOKEN={{ RUNPOD_SECRET_hf_token }}"; exit 2; }
if ! command -v zstd >/dev/null; then
  (apt-get update -qq && apt-get install -y -qq zstd) >/dev/null 2>&1 || { echo "could not install zstd"; exit 2; }
fi
if [ ! -x $K/bin/python ]; then
  python3 -m venv $K && $K/bin/pip install -q --disable-pip-version-check "huggingface_hub[hf_xet]==2.6.0"
fi
# The pipeline's venv uses the image's own torch (--system-site-packages): refuse any other image.
want="3.12.3 2.8.0+cu128"
have=$(python3 -c "import sys, torch; print(sys.version.split()[0], torch.__version__)" 2>/dev/null || echo none)
if [ "$have" != "$want" ] && [ -z "${ROTN_KIT_ANY_IMAGE:-}" ]; then
  echo "this image has python/torch '$have'; the kit needs '$want' (runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404)"; exit 2
fi
mkdir -p $R/.kit
KP=$R/rotn-assets/pipeline/kit/kit.py
if [ "${1:-}" = boot ] || [ ! -f $KP ]; then          # boot uses the newest kit.py on the Hub
  curl -fsSL -H "Authorization: Bearer $HF_TOKEN" -o $R/.kit/kit.py \
    https://huggingface.co/wangchongyang81/rotn-runtime/resolve/main/pipeline/kit/kit.py
  KP=$R/.kit/kit.py
fi
export HF_HUB_DISABLE_PROGRESS_BARS=1 HF_XET_HIGH_PERFORMANCE=1
exec $K/bin/python $KP "$@"
