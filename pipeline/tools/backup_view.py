"""Close-out backup, pod side (task 44, 2026-12-15). Builds a read-only view of what goes to Hugging Face under
serve/<token>/ (symlinks to hub, work, models, logs) and writes its manifest: every file with size, sha256 and git
blob id, so the job (backup_job.py) can skip what the repos already hold and check every byte it pulls.
  hub/...                      -> rotn-anchors (the mirror; the job deletes there what hub no longer holds)
  work/..., models/..., logs/  -> rotn-backup
Left out: models/.hf-cache (a download cache), the expression classifier's training checkpoints
(models/gate/expression-vit2/checkpoint-*), RealVisXL V4.0 (not loaded by any live step; its hashes are in
handoff/pins/models.sha256) and the V5.0 single file (already in rotn-anchors/base).
The token is read from the environment (ROTN_VIEW_TOKEN) and is never written to a log.
Usage: ROTN_VIEW_TOKEN=<random> python3 backup_view.py"""
import hashlib, json, os, pathlib
R = pathlib.Path("/workspace/rotn"); T = os.environ["ROTN_VIEW_TOKEN"]
V = R / "serve" / T; V.mkdir(parents=True, exist_ok=True)
for name in ("hub", "work", "models", "logs"):
    link = V / name
    if not link.is_symlink():
        link.symlink_to(R / name)
SKIP = ("models/.hf-cache/", "models/checkpoints/realvisxl-v4.0/", "models/checkpoints/realvisxl-v5.0/RealVisXL_V5.0_fp16.safetensors")
def skip(rel):
    # The Hub refuses any path under a .cache/ folder; those are download metadata of hf_hub_download (2026-12-15).
    return rel.startswith(SKIP) or ("/expression-vit2/checkpoint-" in rel) or "/.cache/" in f"/{rel}"
out = []
for name in ("hub", "work", "models", "logs"):
    for d, _, fs in os.walk(R / name):
        for f in fs:
            p = pathlib.Path(d) / f; rel = str(p.relative_to(R))
            if skip(rel) or p.is_symlink():
                continue
            size = p.stat().st_size; s, g = hashlib.sha256(), hashlib.sha1(b"blob %d\0" % size)
            with open(p, "rb") as fh:
                for b in iter(lambda: fh.read(1 << 22), b""):
                    s.update(b); g.update(b)
            out.append({"path": rel, "size": size, "sha256": s.hexdigest(), "git": g.hexdigest()})
out.sort(key=lambda x: x["path"])
tmp = V / "manifest.json.part"; tmp.write_text(json.dumps(out)); tmp.rename(V / "manifest.json")
print(f"manifest: {len(out)} files, {sum(x['size'] for x in out) / 2**30:.1f} GiB", flush=True)
