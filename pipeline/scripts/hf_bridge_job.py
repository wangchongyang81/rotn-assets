# /// script
# dependencies = ["huggingface_hub>=2.0", "requests"]
# ///
"""Runs as a Hugging Face Job. Makes REPO the same tree as the hub mirror on the pod
(SRC = https://<pod>-8000.proxy.runpod.net/<token>): pulls every file whose content differs from the
repo's, uploads them, and deletes from the repo what the hub no longer holds. Files are compared by
hash (serve.py's manifest), not by size. Run it with the job secrets HF_TOKEN and SRC."""
import os, pathlib, time, requests
from concurrent.futures import ThreadPoolExecutor
from huggingface_hub import CommitOperationDelete, HfApi
SRC, REPO = os.environ["SRC"].rstrip("/"), os.environ.get("REPO", "wangchongyang81/rotn-anchors")

def get(path, **kw):
    """GET with three tries. An error names the path only: the URL carries the secret."""
    for attempt in range(3):
        try:
            r = requests.get(f"{SRC}/{path}", **kw)
            if r.status_code == 200:
                return r
            err = f"HTTP {r.status_code}"
        except requests.RequestException as e:
            err = type(e).__name__
        time.sleep(5 * (attempt + 1))
    raise SystemExit(f"could not fetch {path}: {err}")

api = HfApi(); have = {f.path: f for f in api.list_repo_tree(REPO, recursive=True) if hasattr(f, "size")}
def same(f, m):
    if f is None:
        return False
    lfs = getattr(f, "lfs", None)
    return (lfs["sha256"] if isinstance(lfs, dict) else lfs.sha256) == m["sha256"] if lfs else f.blob_id == m["git"]

want = get("manifest.json", timeout=120).json(); dst = pathlib.Path("/tmp/hub")
def pull(m):
    """One file, checked against the manifest's size: a short body must not go up as the file."""
    p = dst / m["path"]; p.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(3):
        with get(m["path"], stream=True, timeout=600) as r, open(p, "wb") as o:
            for b in r.iter_content(1 << 22):
                o.write(b)
        if p.stat().st_size == m["size"]:
            return
    raise SystemExit(f"{m['path']} is not the size the manifest gives: the hub changed under serve.py; start it again")
# One file at a time took about 20 minutes for 1,394 files (3.6 GB) through the pod's proxy, eight at
# a time 165 s (2026-12-10); the pod's server answers each request on its own thread.
todo = [m for m in want if not same(have.get(m["path"]), m)]; n = len(todo)
t0 = time.time()
with ThreadPoolExecutor(8) as pool:
    list(pool.map(pull, todo))
print(f"pulled {n} of {len(want)} files in {time.time() - t0:.0f} s", flush=True)
if n:    # huggingface_hub 2 has no upload_large_folder; its upload_folder commits in parts and resumes
    api.upload_folder(repo_id=REPO, repo_type="model", folder_path=str(dst))
# The repo mirrors the hub: a character taken off the hub, or a file a later export no longer writes, goes.
# base/ is the exception. The checkpoint's card, licence note and checksum went up with it from its
# source repo and exist only on the Hub; the hub mirror holds the checkpoint alone.
gone = sorted(p for p in set(have) - {m["path"] for m in want} - {".gitattributes"} if not p.startswith("base/"))
if gone:
    for p in gone:
        print("removing", p)
    api.create_commit(repo_id=REPO, repo_type="model", commit_message="Remove files the hub no longer holds",
                      operations=[CommitOperationDelete(path_in_repo=p) for p in gone])
print(f"uploaded {n}, removed {len(gone)}")
