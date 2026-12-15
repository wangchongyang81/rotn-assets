# /// script
# dependencies = ["huggingface_hub>=1.0", "requests"]
# ///
"""Close-out backup, job side (task 44, 2026-12-15). Runs as a Hugging Face Job with the secrets HF_TOKEN and
SRC (https://<fl-serve>-8000.proxy.runpod.net/<token>, the view backup_view.py builds). Reads the view's manifest
and makes two repos match it:
  hub/<path>                         -> wangchongyang81/rotn-anchors/<path>  (the mirror; base/ is kept as it is)
  work/30-* and after (30 to 33, _demo, _retired)
                                     -> wangchongyang81/rotn-backup-2/<path>
  logs/, models/, work/00 to 29      -> wangchongyang81/rotn-backup/<path>
A Hub git repo holds at most 20,000 files (refused at 20,164 on 2026-12-15), so the backup is split by path
at work/30; both are private and were created beforehand.
Files the repo already holds with the same hash are skipped, so a second run only sends what changed. The rest
is pulled in parts of at most PART_GB and PART_N files, every file checked against the manifest's sha256, then
committed and deleted from the job's disk, so the job never holds more than one part. Last, each repo loses
the files the view no longer holds. Errors name paths only: the URL carries the token."""
import hashlib, os, pathlib, shutil, time, requests
from concurrent.futures import ThreadPoolExecutor
from huggingface_hub import CommitOperationAdd, CommitOperationDelete, HfApi
SRC = os.environ["SRC"].rstrip("/"); PART_GB, PART_N = 6, 1500
ROUTES = [("wangchongyang81/rotn-anchors", lambda p: p.startswith("hub/"), lambda p: p[4:]),
          ("wangchongyang81/rotn-backup-2", lambda p: p >= "work/30", lambda p: p),
          ("wangchongyang81/rotn-backup", lambda p: True, lambda p: p)]
def route(p):
    return next(r for r in ROUTES if r[1](p))
api = HfApi(); tmp = pathlib.Path("/tmp/part")

def get(path, **kw):
    for attempt in range(4):
        try:
            r = requests.get(f"{SRC}/{path}", **kw)
            if r.status_code == 200:
                return r
            err = f"HTTP {r.status_code}"
        except requests.RequestException as e:
            err = type(e).__name__
        time.sleep(10 * (attempt + 1))
    raise SystemExit(f"could not fetch {path}: {err}")

def pull(m):
    """One file into the part folder, kept only when its sha256 is the manifest's."""
    p = tmp / m["path"]; p.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(3):
        h = hashlib.sha256()
        try:
            with get(m["path"], stream=True, timeout=600) as r, open(p, "wb") as o:
                for b in r.iter_content(1 << 22):
                    o.write(b); h.update(b)
        except requests.RequestException:
            continue
        if h.hexdigest() == m["sha256"]:
            return
    raise SystemExit(f"{m['path']} does not match its manifest hash after three tries")

skipped = []
def commit(repo, files, msg, depth=0):
    """Commits files; a part the Hub refuses is split in halves down to the single files it refuses, which are
    skipped and listed at the end (2026-12-15: part 18 of rotn-backup was refused with BadRequestError)."""
    ops = [CommitOperationAdd(path_in_repo=m["dest"], path_or_fileobj=str(tmp / m["path"])) for m in files]
    err = None
    for attempt in range(2 if depth else 3):
        try:
            api.create_commit(repo_id=repo, repo_type="model", operations=ops, commit_message=f"{msg} ({len(files)} files)")
            return
        except Exception as e:      # the Hub's message names the path or rule; it never holds the token
            err = f"{type(e).__name__}: {str(e)[:400]}"
            print(f"  commit refused ({len(files)} files): {err}", flush=True); time.sleep(5 if depth else 30 * (attempt + 1))
    if len(files) == 1:
        skipped.append((files[0]["dest"], err))
        if len(skipped) > 40:     # a refusal of everything is not a few bad files: stop rather than crawl
            raise SystemExit("more than 40 files refused; read the messages above")
        return
    half = len(files) // 2
    commit(repo, files[:half], msg, depth + 1); commit(repo, files[half:], msg, depth + 1)

def same(f, m):
    if f is None:
        return False
    lfs = getattr(f, "lfs", None)
    return (lfs["sha256"] if isinstance(lfs, dict) else lfs.sha256) == m["sha256"] if lfs else f.blob_id == m["git"]

want = get("manifest.json", timeout=300).json()
print(f"manifest: {len(want)} files, {sum(m['size'] for m in want) / 2**30:.1f} GiB", flush=True)
for repo, _, dest in ROUTES:
    mine = [dict(m, dest=dest(m["path"])) for m in want if route(m["path"])[0] == repo]
    have = {f.path: f for f in api.list_repo_tree(repo, recursive=True) if hasattr(f, "size")}
    todo = [m for m in mine if not same(have.get(m["dest"]), m)]
    print(f"{repo}: {len(mine)} files, {len(todo)} to send ({sum(m['size'] for m in todo) / 2**30:.1f} GiB)", flush=True)
    parts, cur, size = [], [], 0
    for m in sorted(todo, key=lambda m: m["path"]):
        if cur and (size + m["size"] > PART_GB * 2**30 or len(cur) >= PART_N):
            parts.append(cur); cur, size = [], 0
        cur.append(m); size += m["size"]
    if cur:
        parts.append(cur)
    for i, part in enumerate(parts, 1):
        t0 = time.time(); shutil.rmtree(tmp, ignore_errors=True)
        with ThreadPoolExecutor(8) as pool:
            list(pool.map(pull, part))
        t1 = time.time()
        commit(repo, part, f"Back up part {i} of {len(parts)}")
        gib = sum(m["size"] for m in part) / 2**30
        print(f"  part {i}/{len(parts)}: {len(part)} files {gib:.2f} GiB, pull {t1 - t0:.0f} s, commit {time.time() - t1:.0f} s", flush=True)
    shutil.rmtree(tmp, ignore_errors=True)
    keep = {m["dest"] for m in mine} | {".gitattributes"}
    gone = sorted(p for p in set(have) - keep if not (repo.endswith("rotn-anchors") and p.startswith("base/")))
    if gone:
        for j in range(0, len(gone), 1000):
            api.create_commit(repo_id=repo, repo_type="model", commit_message="Remove files the volume no longer holds",
                              operations=[CommitOperationDelete(path_in_repo=p) for p in gone[j:j + 1000]])
    print(f"{repo}: sent {len(todo)}, removed {len(gone)}", flush=True)
for path, err in skipped:
    print(f"SKIPPED {path}: {err}", flush=True)
print(f"backup done, {len(skipped)} skipped", flush=True)
