"""Generate raw music takes with ACE-Step 1.5 (MIT licence) on a Hugging Face Job.

Runs inside the ACE-Step Space image (hf.co/spaces/ACE-Music/Ace-Step-v1.5), which has the code and its
dependencies. Writes two takes per cue as 16-bit FLAC plus a JSON of the settings, and uploads them to a
private dataset repo. tools/music_loop.py then turns the best take into a loop.

    python3 tools/music_gen_job.py --print > /tmp/job.py   # the script the job runs (cues embedded)

The job needs HF_TOKEN (passed as a secret) and env RAW_REPO, e.g. <user>/rotn-music-raw.
"""
from __future__ import annotations

import json
import os
import sys

JOB = r'''
import json, os, sys, time, traceback
sys.path.insert(0, "/home/user/app")
sys.path.insert(0, "/home/user/app/acestep/third_parts/nano-vllm")
os.chdir("/home/user/app")
import torch, soundfile as sf
from huggingface_hub import HfApi
from acestep.handler import AceStepHandler
from acestep.llm_inference import LLMHandler
from acestep.inference import GenerationParams, GenerationConfig, generate_music

CUES = json.loads(%r)
ONLY = [c for c in os.environ.get("ONLY", "").split(",") if c]
# A rerun takes new seeds and new file numbers, so it never overwrites the takes already in the dataset.
SEED_BASE = int(os.environ.get("SEED_BASE", "1000"))
TAKE_OFFSET = int(os.environ.get("TAKE_OFFSET", "0"))
TAKES = int(os.environ.get("TAKES", "2"))
repo = os.environ["RAW_REPO"]
api = HfApi()
api.create_repo(repo, repo_type="dataset", private=True, exist_ok=True)
store = "/tmp/ace"
os.makedirs(store, exist_ok=True)
dit = AceStepHandler(persistent_storage_path=store)
lm = LLMHandler(persistent_storage_path=store)
status, ok = dit.initialize_service(project_root="/home/user/app", config_path="acestep-v15-turbo", device="cuda",
                                    use_flash_attention=dit.is_flash_attention_available(), offload_to_cpu=False)
print("dit", ok, status, flush=True)
status, ok = lm.initialize(checkpoint_dir=dit._get_checkpoint_dir(), lm_model_path="acestep-5Hz-lm-1.7B",
                           backend="pt", device="cuda", offload_to_cpu=False, dtype=dit.dtype)
print("lm", ok, status, flush=True)
out = "/tmp/out"
os.makedirs(out, exist_ok=True)
done = 0
for i, c in enumerate(CUES):
    if ONLY and c["cue"] not in ONLY:
        continue
    t0 = time.time()
    try:
        p = GenerationParams(caption=c["caption"], lyrics="[Instrumental]", instrumental=True, bpm=c["bpm"],
                             keyscale=c["key"], timesignature="4", duration=c["duration"], inference_steps=8, shift=3.0,
                             thinking=True, use_cot_caption=False, use_cot_metas=False, use_cot_language=False,
                             vocal_language="unknown")
        seeds = [SEED_BASE + 17 * i + k for k in range(TAKES)]
        cfg = GenerationConfig(batch_size=TAKES, use_random_seed=False, seeds=seeds, audio_format="flac")
        r = generate_music(dit, lm, p, cfg, save_dir="/tmp/ace-save")
        if not r.success:
            print("FAIL", c["cue"], r.error, flush=True)
            continue
        for k, a in enumerate(r.audios):
            wav = a["tensor"].float().clamp(-1, 1).numpy().T
            sf.write(f"{out}/{c['cue']}-{k + TAKE_OFFSET}.flac", wav, a["sample_rate"], subtype="PCM_16")
            meta = {"cue": c, "seed": a["params"].get("seed"), "sample_rate": a["sample_rate"]}
            json.dump(meta, open(f"{out}/{c['cue']}-{k + TAKE_OFFSET}.json", "w"), indent=1, default=str)
        done += 1
        print("OK", c["cue"], round(time.time() - t0, 1), "s", flush=True)
    except Exception:
        traceback.print_exc()
        print("FAIL", c["cue"], flush=True)
    if done and done %% 8 == 0:
        api.upload_folder(folder_path=out, repo_id=repo, repo_type="dataset", path_in_repo="takes")
api.upload_folder(folder_path=out, repo_id=repo, repo_type="dataset", path_in_repo="takes")
print("UPLOADED", done, flush=True)
'''


def main() -> int:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from music_cues import cues
    if "--print" in sys.argv:
        print(JOB % json.dumps(cues()))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
