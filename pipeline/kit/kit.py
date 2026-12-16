#!/usr/bin/env python3
"""The rotn kit: run the pipeline on a RunPod pod with no network volume (2026-12-16).

The network volume rotn-vol was retired on 2026-12-16. Hugging Face holds everything; a pod fetches what its
job needs into /workspace/rotn (the same paths the scripts always used, so no script changed), works, and
pushes what it made before it is deleted. HANDOFF-VENICE.md section 2 and 6 describe the layout and the loop.

Repos (private, wangchongyang81):
  rotn-runtime   env/*.tar.zst (the two Python environments, vendor, sd-scripts, the HF cache), env/SHA256SUMS,
                 pipeline/ (git's pipeline/ at the commit in pipeline/KIT-COMMIT)
  rotn-backup    models/, logs/, work/00 to work/29       } the close-out backup of the volume (2026-12-15);
  rotn-backup-2  work/30 to work/33, _demo, _retired     } frozen: the kit never writes to them
  rotn-work      everything made since: work/ and logs/ by the volume's paths, and kit/deleted.txt
  rotn-anchors   the hub (locks, anchors, deliveries, registry.json, workflows/); the kit pushes hub/ here

A work file is read from the backup repo that holds its path, then rotn-work's copy replaces it, and a path
listed in rotn-work kit/deleted.txt is removed. Every file fetched is checked against the Hub's hash (sha256
for LFS files, the git blob id for the rest) and the model weights against handoff/pins/models.sha256.

Commands (run by kit.sh with the kit's own Python; HF_TOKEN in the environment):
  boot render|full          environment, models and code (render: about 15 GB; full: about 40 GB)
  pull <id>... [--full]     a character's work folder (light: no lab/, lora2/, candidates/, epochs, check images;
                            lora/ keeps rotnNN and rotnNN-v1); refused while the pod has unpushed changes (--discard)
  push [-m message]         every new or changed file under work/, logs/ and hub/ since the pull
  status                    what was pulled and what push would send
  publish-code <repo-dir>   (a machine with a git checkout) git's pipeline/ to rotn-runtime/pipeline/
  publish-env <name>        (a pod that booted full) one env tarball to rotn-runtime/env/"""
import argparse, fnmatch, hashlib, json, os, pathlib, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from huggingface_hub import HfApi, snapshot_download, hf_hub_download, CommitOperationAdd, CommitOperationDelete
from huggingface_hub.hf_api import RepoFolder
from huggingface_hub.errors import EntryNotFoundError

O = "wangchongyang81"
RUNTIME, ANCHORS, WORK = f"{O}/rotn-runtime", f"{O}/rotn-anchors", f"{O}/rotn-work"
BACKUP, BACKUP2 = f"{O}/rotn-backup", f"{O}/rotn-backup-2"
ROOT = pathlib.Path(os.environ.get("ROTN_ROOT", "/workspace/rotn")); KIT = ROOT / ".kit"; STATE = KIT / "state.json"
ENVS = {"render": ["venv"], "full": ["venv", "venv-train", "vendor", "sd-scripts", "hf-cache"]}
MODELS = {"render": ["checkpoints/realvisxl-v5.0", "vae-fp16-fix", "gate", "insightface", "clip", "torch"],
          "full": ["checkpoints/realvisxl-v5.0", "vae-fp16-fix", "gate", "insightface", "clip", "torch",
                   "controlnet", "instantid", "ipadapter", "liveportrait"]}
BASE_FILE = "checkpoints/realvisxl-v5.0/RealVisXL_V5.0_fp16.safetensors"     # full only; kept in rotn-anchors base/
LIGHT_SKIP = ["lab/*", "lora2/*", "candidates/*", "train-logs/*", "verify*/*.png", "verify*/*.jpg", "verify*/*.webp"]
PUSH_SKIP = ["*.lock", "*.tmp", "*/__pycache__/*", "*.pyc", "*/.cache/*", "logs/lane/*"]
REPO_FILES_MAX = 20000          # the Hub's limit on files in one repo
api = HfApi()


def say(*a):
    print(f"[kit {time.strftime('%H:%M:%S')}]", *a, flush=True)


def backup_of(path):
    return BACKUP2 if path >= "work/30" else BACKUP


def load_state():
    return json.loads(STATE.read_text()) if STATE.exists() else {"files": {}, "chars": {}, "pulled_at": {}}


def save_state(s):
    KIT.mkdir(parents=True, exist_ok=True); tmp = STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps(s, indent=0, sort_keys=True)); os.replace(tmp, STATE)


def entry(p, sha=None):
    st = p.stat()
    return [sha or sha256(p), st.st_size, st.st_mtime_ns]


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""):
            h.update(b)
    return h.hexdigest()


def blob_id(p):
    data = pathlib.Path(p).read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def tree(repo, prefix=None):
    """{path: (kind, hash, size)} for every file under prefix; kind is 'lfs' (sha256) or 'git' (blob id)."""
    out = {}
    try:
        items = api.list_repo_tree(repo, path_in_repo=prefix, recursive=True)
        for f in items:
            if getattr(f, "lfs", None):
                out[f.path] = ("lfs", f.lfs.sha256, f.size)
            elif hasattr(f, "blob_id"):
                out[f.path] = ("git", f.blob_id, f.size)
    except Exception as e:                       # an empty repo or a missing folder lists nothing
        if "404" not in str(e) and "not found" not in str(e).lower():
            raise
    return out


def check(local_root, expect, workers=8):
    """Hash every expected file under local_root; return the sha256 of each and stop on any mismatch."""
    def one(item):
        path, (kind, h, size) = item
        p = local_root / path
        if not p.is_file():
            return path, None, "missing"
        if p.stat().st_size != size:
            return path, None, f"size {p.stat().st_size} != {size}"
        s = sha256(p)
        if kind == "lfs" and s != h:
            return path, None, "sha256 differs"
        if kind == "git" and blob_id(p) != h:
            return path, None, "git blob differs"
        return path, s, None
    with ThreadPoolExecutor(workers) as ex:
        res = list(ex.map(one, expect.items()))
    bad = [(p, e) for p, _, e in res if e]
    if bad:
        for p, e in bad[:20]:
            say("BAD", p, e)
        raise SystemExit(f"{len(bad)} file(s) failed the hash check; nothing was trusted")
    return {p: s for p, s, _ in res}


def pins():
    p = ROOT / ".kit" / "models.sha256"
    if not p.exists():
        f = hf_hub_download(BACKUP, "logs/pins/models.sha256", local_dir=KIT / "dl")
        shutil.copy(f, p)
    return {line.split()[1]: line.split()[0] for line in p.read_text().splitlines() if line.strip()}


# ---------------------------------------------------------------------------------------------------- boot
def boot(profile):
    t0 = time.time(); KIT.mkdir(parents=True, exist_ok=True); report = {"profile": profile, "steps": {}}

    def env_part():
        sums = dict(l.split()[::-1] for l in pathlib.Path(hf_hub_download(
            RUNTIME, "env/SHA256SUMS", local_dir=KIT / "dl")).read_text().splitlines() if l.strip())
        for name in ENVS[profile]:
            t = time.time(); fn = f"{name}.tar.zst"
            if (KIT / f"env-{name}.ok").exists():
                continue
            f = pathlib.Path(hf_hub_download(RUNTIME, f"env/{fn}", local_dir=KIT / "dl"))
            if sha256(f) != sums[fn]:
                raise SystemExit(f"env/{fn} does not match env/SHA256SUMS")
            subprocess.run(f"zstd -dc -T0 '{f}' | tar -C '{ROOT}' -xf - --no-same-owner", shell=True, check=True)
            f.unlink(); (KIT / f"env-{name}.ok").write_text(sums[fn])
            report["steps"][f"env {name}"] = round(time.time() - t)
            say(f"env {name} in {time.time() - t:.0f}s")

    def model_part():
        t = time.time(); pats = [f"models/{m}/*" for m in MODELS[profile]]
        snapshot_download(BACKUP, allow_patterns=pats, local_dir=ROOT, max_workers=16)
        exp = {}
        for m in MODELS[profile]:
            exp.update(tree(BACKUP, f"models/{m}"))
        if profile == "full":
            snapshot_download(ANCHORS, allow_patterns=[f"base/{pathlib.Path(BASE_FILE).name}"], local_dir=KIT / "base")
            src = KIT / "base" / "base" / pathlib.Path(BASE_FILE).name; dst = ROOT / "models" / BASE_FILE
            if not dst.exists():
                os.replace(src, dst)
            b = tree(ANCHORS, "base")[f"base/{dst.name}"]; exp[f"models/{BASE_FILE}"] = b
        got = check(ROOT, exp)
        # Every fetched weight must match its pin. The pins were written before the close-out cleanup, which
        # removed RealVisXL V4.0 and the expression-vit2 training checkpoints (handoff/cleanup-2026-12-15.md):
        # those pins name files the backup does not hold, and are listed, not fetched.
        pin = pins(); n = 0; retired = []
        for path, want in pin.items():
            if path in got:
                n += 1
                if got[path] != want:
                    raise SystemExit(f"{path} differs from handoff/pins/models.sha256")
            elif any(path.startswith(f"models/{m}/") for m in MODELS[profile]) \
                    and (profile == "full" or not path.endswith(pathlib.Path(BASE_FILE).name)):
                retired.append(path)
        unexpected = [p for p in retired if "realvisxl-v4.0" not in p and "/checkpoint-" not in p]
        if unexpected:
            raise SystemExit(f"pinned but not in the backup: {unexpected[:5]}")
        report["steps"]["models"] = round(time.time() - t); report["models_files"] = len(got); report["pinned_ok"] = n
        report["pins_retired_at_closeout"] = len(retired)
        say(f"models: {len(got)} files hash-checked, {n} against the pins ({len(retired)} pins name files retired "
            f"at close-out), in {time.time() - t:.0f}s")

    def code_part():
        t = time.time(); dst = ROOT / "rotn-assets"
        snapshot_download(RUNTIME, allow_patterns=["pipeline/*"], local_dir=dst, max_workers=16)
        exp = tree(RUNTIME, "pipeline"); check(dst, exp)
        extra = [p for p in (dst / "pipeline").rglob("*") if p.is_file() and str(p.relative_to(dst)) not in exp
                 and "__pycache__" not in p.parts]
        for p in extra:
            p.unlink()
        report["code_commit"] = (dst / "pipeline" / "KIT-COMMIT").read_text().strip()
        report["steps"]["code"] = round(time.time() - t); say(f"code at {report['code_commit']}")

    with ThreadPoolExecutor(3) as ex:
        for f in [ex.submit(env_part), ex.submit(model_part), ex.submit(code_part)]:
            f.result()
    for d in ("work", "logs", "hub", "logs/lane", "logs/fulllock"):
        (ROOT / d).mkdir(parents=True, exist_ok=True)
    smoke(profile, report)
    report["seconds"] = round(time.time() - t0); report["at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    (KIT / "boot.json").write_text(json.dumps(report, indent=1))
    say(f"boot {profile} done in {report['seconds']}s")


def smoke(profile, report):
    py = ROOT / "venv" / "bin" / "python"
    out = subprocess.run([str(py), "-c", "import torch, diffusers, transformers, insightface, nudenet, onnxruntime, peft;"
                          "assert torch.cuda.is_available(), 'no CUDA';"
                          "print(torch.__version__, diffusers.__version__, transformers.__version__, "
                          "torch.cuda.get_device_name(0))"], capture_output=True, text=True)
    if out.returncode:
        raise SystemExit("venv smoke failed:\n" + out.stderr[-2000:])
    report["venv"] = out.stdout.strip(); say("venv:", report["venv"])
    if profile == "full":
        out = subprocess.run([str(ROOT / "venv-train" / "bin" / "python"), "-c",
                              "import sys; sys.path.insert(0, '.'); import accelerate, library.train_util, "
                              "library.sdxl_model_util; print(accelerate.__version__)"],
                             capture_output=True, text=True, cwd=ROOT / "sd-scripts")
        if out.returncode:
            raise SystemExit("venv-train smoke failed:\n" + out.stderr[-2000:])
        report["venv_train"] = out.stdout.strip(); say("venv-train: accelerate", report["venv_train"])


# ---------------------------------------------------------------------------------------------------- pull
def slug_of(cid):
    for repo in (backup_of(f"work/{cid}"), WORK):
        for f in tree_dirs(repo, "work"):
            name = f.split("/")[-1]
            if name.split("-")[0] == cid:
                return name
    raise SystemExit(f"no work folder for {cid}")


def tree_dirs(repo, prefix):
    try:
        return [f.path for f in api.list_repo_tree(repo, path_in_repo=prefix) if isinstance(f, RepoFolder)]
    except Exception:
        return []


def deleted_list():
    """Work paths removed since the backups. Only a missing file means none: any other failure stops the kit,
    because push rewrites this list from what it read and must not drop earlier removals."""
    try:
        return set(pathlib.Path(hf_hub_download(WORK, "kit/deleted.txt", local_dir=KIT / "dl",
                                                force_download=True)).read_text().split())
    except EntryNotFoundError:
        return set()


def paths_info(repo, paths):
    out = {}
    try:
        for f in api.get_paths_info(repo, paths):
            if getattr(f, "lfs", None):
                out[f.path] = ("lfs", f.lfs.sha256, f.size)
            elif hasattr(f, "blob_id"):
                out[f.path] = ("git", f.blob_id, f.size)
    except Exception as e:
        if "404" not in str(e):
            raise
    return out


def fetch(prefixes, skip, keep, gone):
    """Files under the prefixes: the backup's, then rotn-work's over them, less kit/deleted.txt. -> expected hashes"""
    exp = {}
    for pre in prefixes:
        base = backup_of(pre)

        def wanted(path):
            return path not in gone and (path in keep or not any(fnmatch.fnmatch(path, x) for x in skip))
        b = {p: v for p, v in tree(base, pre).items() if wanted(p)}
        w = {p: v for p, v in tree(WORK, pre).items() if wanted(p)}
        if b:
            snapshot_download(base, allow_patterns=[f"{pre}/*", pre], ignore_patterns=skip or None,
                              local_dir=ROOT, max_workers=16)
            ks = [k for k in keep if k.startswith(pre + "/") and k in b]
            if ks:
                snapshot_download(base, allow_patterns=ks, local_dir=ROOT, max_workers=16)
        if w:
            snapshot_download(WORK, allow_patterns=list(w), local_dir=ROOT, max_workers=16)
        exp.update(b); exp.update(w)
        for p in list(gone):
            if p.startswith(pre + "/") and (ROOT / p).is_file():
                (ROOT / p).unlink()
        for p in (ROOT / pre).rglob("*") if (ROOT / pre).is_dir() else ():
            rel = str(p.relative_to(ROOT))
            if p.is_file() and rel not in exp and not any(fnmatch.fnmatch(rel, x) for x in skip):
                p.unlink()                         # a file the effective copy does not hold (deleted, or skipped)
    return exp


def pull(ids, full, discard=False):
    st = load_state()
    if st["files"] and not discard:
        # A pull rewrites the pulled folders, logs/fulllock and hub/registry.json from the Hub, so unpushed work
        # there would be lost without a word. Push first (or pull every character you need before working).
        new, gone = changes(st)
        if new or gone:
            for rel in sorted(new)[:10] + sorted(gone)[:5]:
                say(("  + " if rel in new else "  - ") + rel)
            raise SystemExit(f"{len(new)} changed and {len(gone)} removed file(s) not pushed: push first, "
                             "or pull --discard to drop them")
    gone = deleted_list()
    for cid in ids:
        t = time.time(); slug = slug_of(cid); pre = f"work/{slug}"
        skip = [] if full else [f"{pre}/{p}" for p in LIGHT_SKIP] + [f"{pre}/lora/*"]
        # The live lock and, where a retrain replaced it, the first lock: idcheck reads -v1 to tell a retrained lock
        # from a first one (stage.live_is_v1), so without it a light pull would apply the first-lock rule.
        keep = {f"{pre}/lora/rotn{cid}.safetensors", f"{pre}/lora/rotn{cid}-v1.safetensors"}
        exp = fetch([pre], skip, keep, gone)
        exp.update(fetch(["logs/fulllock"], [], set(), gone))
        exp.update({p: v for p, v in fetch_files([f"logs/{cid}.log"]).items()})
        got = check(ROOT, exp)
        hub = tree(ANCHORS, f"characters/{slug}"); hub.update(paths_info(ANCHORS, ["registry.json"]))
        snapshot_download(ANCHORS, allow_patterns=[f"characters/{slug}/*", "registry.json"], local_dir=ROOT / "hub",
                          max_workers=16)
        hgot = check(ROOT / "hub", hub)
        for p, s in got.items():
            st["files"][p] = entry(ROOT / p, s)
        for p, s in hgot.items():
            st["files"]["hub/" + p] = entry(ROOT / "hub" / p, s)
        st["chars"][cid] = {"slug": slug, "full": full}; st["pulled_at"][cid] = time.time()
        (KIT / "registry.base.json").write_text((ROOT / "hub" / "registry.json").read_text())
        size = sum((ROOT / p).stat().st_size for p in got) / 1e9
        say(f"{cid} {slug}: {len(got)} files ({size:.2f} GB), {len(hgot)} hub files, "
            f"{'full' if full else 'light'}, {time.time() - t:.0f}s")
    save_state(st)


def fetch_files(paths):
    """Single files (a character's run log): the backup's, or rotn-work's when it has one."""
    exp = {}
    for p in paths:
        w = paths_info(WORK, [p]); b = paths_info(backup_of(p), [p]) if not w else {}
        for repo, info in ((WORK, w), (backup_of(p), b)):
            if info:
                hf_hub_download(repo, p, local_dir=ROOT); exp.update(info)
    return exp


# ---------------------------------------------------------------------------------------------------- push
def changes(st):
    """New or changed files under work/, logs/ and hub/ (hashed only when size or mtime moved), and pulled files
    that are gone."""
    known = st["files"]; new, gone = {}, []
    for top in ("work", "logs", "hub"):
        for p in (ROOT / top).rglob("*"):
            if not p.is_file():
                continue
            rel = str(p.relative_to(ROOT))
            if any(fnmatch.fnmatch(rel, x) for x in PUSH_SKIP):
                continue
            k = known.get(rel); stt = p.stat()
            if k and k[1] == stt.st_size and k[2] == stt.st_mtime_ns:
                continue
            s = sha256(p)
            if not k or s != k[0]:
                new[rel] = s
            else:
                k[2] = stt.st_mtime_ns            # touched, not changed
    for rel in known:
        if not (ROOT / rel).exists():
            gone.append(rel)
    return new, gone


def merge_registry(st):
    """hub/registry.json: rows this pod changed go onto the Hub's current copy, so two pods never drop a row."""
    local = ROOT / "hub" / "registry.json"; basef = KIT / "registry.base.json"
    if not local.exists():
        return None
    mine = json.loads(local.read_text()); base = json.loads(basef.read_text()) if basef.exists() else {}
    remote = json.loads(pathlib.Path(hf_hub_download(ANCHORS, "registry.json", local_dir=KIT / "dl",
                                                     force_download=True)).read_text())
    for k in ("characters",):
        b, m, r = base.get(k, {}), mine.get(k, {}), remote.setdefault(k, {})
        for cid in set(b) | set(m):
            if b.get(cid) != m.get(cid):
                if cid in m:
                    r[cid] = m[cid]
                else:
                    r.pop(cid, None)
        remote[k] = dict(sorted(r.items()))
    if base.get("base") != mine.get("base"):
        remote["base"] = mine.get("base")
    return json.dumps(remote, indent=1)


def push(message):
    st = load_state(); new, gone = changes(st)
    reg = merge_registry(st) if "hub/registry.json" in new else None
    ops = {WORK: [], ANCHORS: []}; mirrored = []
    # A hub character folder that export.py rebuilt on this pod is a mirror: what it no longer holds goes.
    remote_hub = tree(ANCHORS)
    for cid, c in st["chars"].items():
        d = ROOT / "hub" / "characters" / c["slug"]
        if (d / "report.json").exists() and (d / "report.json").stat().st_mtime > st["pulled_at"][cid]:
            have = {str(p.relative_to(ROOT / "hub")) for p in d.rglob("*") if p.is_file()}
            for p in remote_hub:
                if p.startswith(f"characters/{c['slug']}/") and p not in have:
                    ops[ANCHORS].append(CommitOperationDelete(p)); mirrored.append(p)
    wf = ROOT / "hub" / "workflows"
    if wf.exists() and any(r.startswith("hub/workflows/") for r in new):
        have = {str(p.relative_to(ROOT / "hub")) for p in wf.rglob("*") if p.is_file()}
        ops[ANCHORS] += [CommitOperationDelete(p) for p in remote_hub if p.startswith("workflows/") and p not in have]
    for rel, s in new.items():
        if rel.startswith("hub/"):
            dest = rel[4:]
            r = remote_hub.get(dest)
            if r and ((r[0] == "lfs" and r[1] == s) or (r[0] == "git" and r[1] == blob_id(ROOT / rel))):
                continue                        # the Hub already holds it (a weight export.py linked again)
            if dest == "registry.json" and reg is not None:
                ops[ANCHORS].append(CommitOperationAdd(dest, reg.encode())); continue
            ops[ANCHORS].append(CommitOperationAdd(dest, str(ROOT / rel)))
        else:
            ops[WORK].append(CommitOperationAdd(rel, str(ROOT / rel)))
    dels = [r for r in gone if r.startswith("work/")]
    for r in gone:
        if r.startswith("hub/") and r[4:] in remote_hub and r[4:] not in mirrored:
            ops[ANCHORS].append(CommitOperationDelete(r[4:]))
    if dels:
        cur = deleted_list() | set(dels)
        cur -= {r for r in new if r.startswith("work/")}
        ops[WORK].append(CommitOperationAdd("kit/deleted.txt", ("\n".join(sorted(cur)) + "\n").encode()))
        remote_work = tree(WORK, "work")
        ops[WORK] += [CommitOperationDelete(r) for r in dels if r in remote_work]
    elif any(r.startswith("work/") for r in new):
        cur = deleted_list(); keep = cur - set(new)
        if keep != cur:
            ops[WORK].append(CommitOperationAdd("kit/deleted.txt", ("\n".join(sorted(keep)) + "\n").encode()))
    msg = message or f"kit push {time.strftime('%Y-%m-%d %H:%M', time.gmtime())} UTC"
    for repo, o in ops.items():
        if not o:
            continue
        n = len(tree(repo)) + sum(isinstance(x, CommitOperationAdd) for x in o)
        if n > REPO_FILES_MAX - 500:
            say(f"WARNING {repo} would hold about {n} files; the Hub stops at {REPO_FILES_MAX}. Add a repo in kit.py.")
        for i in range(0, len(o), 1000):
            api.create_commit(repo, operations=o[i:i + 1000], commit_message=msg)
        say(f"{repo}: {sum(isinstance(x, CommitOperationAdd) for x in o)} added or changed, "
            f"{sum(isinstance(x, CommitOperationDelete) for x in o)} removed")
    for rel, s in new.items():
        st["files"][rel] = entry(ROOT / rel, s)
    for r in gone:
        st["files"].pop(r, None)
    now = time.time()
    for cid in st["pulled_at"]:
        st["pulled_at"][cid] = now
    if (ROOT / "hub" / "registry.json").exists():
        (KIT / "registry.base.json").write_text(reg or (ROOT / "hub" / "registry.json").read_text())
        if reg:
            (ROOT / "hub" / "registry.json").write_text(reg)
            st["files"]["hub/registry.json"] = entry(ROOT / "hub" / "registry.json")
    save_state(st)
    if not any(ops.values()):
        say("nothing to push")


def status():
    st = load_state(); new, gone = changes(st)
    boot = json.loads((KIT / "boot.json").read_text()) if (KIT / "boot.json").exists() else {}
    say(f"boot: {boot.get('profile', 'not booted')} code {boot.get('code_commit', '?')}")
    for cid, c in sorted(st["chars"].items()):
        say(f"pulled {cid} {c['slug']} ({'full' if c['full'] else 'light'})")
    say(f"push would send {len(new)} file(s) and record {len(gone)} removal(s)")
    for r in sorted(new)[:40]:
        print("  +", r)
    for r in sorted(gone)[:40]:
        print("  -", r)


# ---------------------------------------------------------------------------------------------------- publish
def publish_code(repo_dir):
    """git's pipeline/ (tracked files only) to rotn-runtime/pipeline/, with the commit in pipeline/KIT-COMMIT."""
    rd = pathlib.Path(repo_dir).resolve()
    if subprocess.run(["git", "-C", rd, "status", "--porcelain", "pipeline"], capture_output=True,
                      text=True).stdout.strip():
        raise SystemExit("pipeline/ has uncommitted changes: commit and push first")
    commit = subprocess.run(["git", "-C", rd, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    files = subprocess.run(["git", "-C", rd, "ls-files", "pipeline"], capture_output=True, text=True).stdout.split()
    remote = tree(RUNTIME, "pipeline")
    ops = [CommitOperationAdd(f, str(rd / f)) for f in files if remote.get(f, ("", ""))[1] != blob_id(rd / f)]
    ops.append(CommitOperationAdd("pipeline/KIT-COMMIT", (commit + "\n").encode()))
    ops += [CommitOperationDelete(p) for p in remote if p not in files and p != "pipeline/KIT-COMMIT"]
    api.create_commit(RUNTIME, operations=ops, commit_message=f"pipeline at {commit[:12]}")
    say(f"published pipeline/ at {commit[:12]}: {len(ops) - 1} file operation(s)")


def publish_env(name):
    """One environment as env/<name>.tar.zst, from this pod's /workspace/rotn, and the new SHA256SUMS line."""
    src = {"hf-cache": ["models/.hf-cache/hub"]}.get(name, [name]); out = KIT / f"{name}.tar.zst"
    subprocess.run(f"tar --numeric-owner --exclude='models/.hf-cache/hub/.locks' -C '{ROOT}' -cf - "
                   f"{' '.join(src)} | zstd -q -T0 -6 -o '{out}' -f", shell=True, check=True)
    sums = dict(l.split()[::-1] for l in pathlib.Path(hf_hub_download(
        RUNTIME, "env/SHA256SUMS", local_dir=KIT / "dl", force_download=True)).read_text().splitlines() if l.strip())
    sums[out.name] = sha256(out)
    text = "".join(f"{h}  {n}\n" for n, h in sorted(sums.items()))
    api.create_commit(RUNTIME, operations=[CommitOperationAdd(f"env/{out.name}", str(out)),
                                           CommitOperationAdd("env/SHA256SUMS", text.encode())],
                      commit_message=f"env {name}")
    say(f"published env/{out.name} ({out.stat().st_size / 1e9:.2f} GB)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    b = sp.add_parser("boot"); b.add_argument("profile", choices=sorted(ENVS))
    p = sp.add_parser("pull"); p.add_argument("ids", nargs="+"); p.add_argument("--full", action="store_true")
    p.add_argument("--discard", action="store_true", help="pull even though this pod has unpushed changes (they are lost)")
    u = sp.add_parser("push"); u.add_argument("-m", "--message", default="")
    sp.add_parser("status")
    c = sp.add_parser("publish-code"); c.add_argument("repo_dir")
    e = sp.add_parser("publish-env"); e.add_argument("name", choices=ENVS["full"])
    a = ap.parse_args()
    if not os.environ.get("HF_TOKEN"):
        raise SystemExit("HF_TOKEN is not set (a RunPod secret: see HANDOFF-VENICE.md 6.1)")
    {"boot": lambda: boot(a.profile), "pull": lambda: pull([i.zfill(2) for i in a.ids], a.full, a.discard),
     "push": lambda: push(a.message), "status": status, "publish-code": lambda: publish_code(a.repo_dir),
     "publish-env": lambda: publish_env(a.name)}[a.cmd]()
