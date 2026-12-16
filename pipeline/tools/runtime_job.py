# /// script
# dependencies = ["huggingface_hub>=1.0", "requests"]
# ///
"""Files from a pod with no token to a Hub repo (2026-12-16): rotn-runtime's first fill, rotn-legacy, late backup
files. REPO names the repo (default rotn-runtime). Runs as a Hugging Face Job with the secrets HF_TOKEN and
SRC (https://<pod>-8000.proxy.runpod.net/<token>, a view of the files on the volume). Reads SRC/MANIFEST
(lines "sha256 size path"), pulls each file, checks its sha256, and commits them to REPO
at the same paths; files already on the Hub with that hash are skipped. Under pipeline/ the repo ends up holding
exactly the manifest's files. Later code goes up with `kit.py publish-code` and environments with
`kit.py publish-env`; this job is only needed while the files sit on a pod with no token."""
import hashlib, os, pathlib, time, requests
from huggingface_hub import CommitOperationAdd, CommitOperationDelete, HfApi
SRC = os.environ["SRC"].rstrip("/"); REPO = os.environ.get("REPO", "wangchongyang81/rotn-runtime"); tmp = pathlib.Path("/tmp/rt")
api = HfApi()

def get(path):
    for attempt in range(4):
        try:
            r = requests.get(f"{SRC}/{path}", stream=True, timeout=600)
            if r.status_code == 200:
                return r
        except requests.RequestException:
            pass
        time.sleep(10 * (attempt + 1))
    raise SystemExit(f"could not fetch {path}")

man = [l.split(None, 2) for l in get("MANIFEST").text.splitlines() if l.strip()]
have = {}
for f in api.list_repo_tree(REPO, recursive=True):
    if getattr(f, "lfs", None):
        have[f.path] = f.lfs.sha256
    elif hasattr(f, "blob_id"):
        have[f.path] = "git:" + f.blob_id
ops = []
for sha, size, path in man:
    data_path = tmp / path; data_path.parent.mkdir(parents=True, exist_ok=True)
    if have.get(path) == sha:
        continue
    h = hashlib.sha256()
    with get(path) as r, open(data_path, "wb") as o:
        for b in r.iter_content(1 << 22):
            o.write(b); h.update(b)
    if h.hexdigest() != sha or data_path.stat().st_size != int(size):
        raise SystemExit(f"{path} does not match the manifest")
    if int(size) < 10_000_000:
        data = data_path.read_bytes(); blob = "git:" + hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
        if have.get(path) == blob:
            continue
    ops.append(CommitOperationAdd(path, str(data_path)))
    print(f"ok {path} {size}", flush=True)
names = {p for _, _, p in man}
if REPO.endswith("/rotn-runtime"):                # the code mirror holds exactly the manifest's pipeline/
    ops += [CommitOperationDelete(p) for p in have if p.startswith("pipeline/") and p not in names]
if ops:
    api.create_commit(REPO, operations=ops, commit_message=os.environ.get("MSG", "files from the volume (runtime_job.py)"))
print(f"committed {len(ops)} operation(s); {len(man)} files in the manifest", flush=True)
after = {}                                       # read back: every file on the Hub with the manifest's hash
for f in api.list_repo_tree(REPO, recursive=True):
    after[f.path] = f.lfs.sha256 if getattr(f, "lfs", None) else None
missing = [p for p in names if p not in after]
wrong = [p for sha, _, p in man if after.get(p) not in (None, sha)]
print(f"read back: {len(names) - len(missing)} present, {len(missing)} missing, {len(wrong)} with another sha256")
if missing or wrong:
    raise SystemExit(f"missing {missing[:5]} wrong {wrong[:5]}")
