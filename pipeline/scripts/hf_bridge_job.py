# /// script
# dependencies = ["huggingface_hub[hf_transfer]>=0.34", "requests"]
# ///
"""Runs as a Hugging Face Job. Pulls the hub mirror from the pod (SRC = https://<pod>-8000.proxy.runpod.net/<token>)
and uploads it to REPO. Skips files already on the repo with the same size."""
import os, pathlib, requests
from huggingface_hub import HfApi
SRC, REPO = os.environ["SRC"].rstrip("/"), os.environ.get("REPO", "wangchongyang81/rotn-anchors")
api = HfApi(); have = {f.path: f.size for f in api.list_repo_tree(REPO, recursive=True) if hasattr(f, "size")}
dst = pathlib.Path("/tmp/hub"); n = 0
for f in requests.get(f"{SRC}/manifest.json", timeout=60).json():
    if have.get(f["path"]) == f["size"]:
        continue
    p = dst / f["path"]; p.parent.mkdir(parents=True, exist_ok=True)
    with requests.get(f"{SRC}/{f['path']}", stream=True, timeout=600) as r:
        r.raise_for_status()
        with open(p, "wb") as o:
            for b in r.iter_content(1 << 22):
                o.write(b)
    n += 1
print(f"pulled {n} files")
if n:
    api.upload_large_folder(repo_id=REPO, repo_type="model", folder_path=str(dst))
print("uploaded")
