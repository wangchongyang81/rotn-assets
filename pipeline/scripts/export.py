"""Step 8: build the hub mirror at /workspace/rotn/hub (same tree as HF wangchongyang81/rotn-anchors).
The hub is a snapshot. Files are copied, so a step that later rewrites a work file (a top-up, a
re-pick, a redo) cannot change what the hub holds before the character is exported again; when
they were hard links, the hub of an exported character followed every such write. Only the weights
are links: they are large, and verify.py puts a new lock in place under a new name. A character
whose lock is gone is taken off the hub and out of the registry.
Usage: export.py [id ...]  (default: every character, which also clears folders no character owns)"""
import fcntl, hashlib, json, os, shutil, sys
from common import *

HUB = ROOT / "hub"

def link(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        if os.path.samefile(src, dst):
            return
        dst.unlink()
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)

def copy(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(src, dst)

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()

def card(c, rep):
    lines = [f"# {c['trigger']} — {c['name']}, {c['title']}", "",
             f"Adult ({c['age']}). Fictional, generated identity: no real person is depicted or referenced.", "",
             "## Use", "",
             f"- Base: `base/RealVisXL_V5.0_fp16.safetensors` (SDXL). LoRA: `lora/{c['trigger']}.safetensors` at 0.75–0.9.",
             f"- Prompt starts: `{c['trigger']}, <framing> photograph of {subject(c)}, …` then pose, wardrobe, place, light.",
             f"- Always add the house negative plus: `{c['neg']}`.",
             "- Identity holds in any pose, place, prop or wardrobe; reference images in `anchors/`.", "",
             "## Lock report", "", "```json", json.dumps(rep, indent=1), "```"]
    return "\n".join(lines) + "\n"

ids = sys.argv[1:] or [c["id"] for c in characters()]
rows = {}                                # id -> registry row; None takes the character off the hub
for cid in ids:
    c = character(cid); w = cdir(c); lora = w / "lora" / f"{c['trigger']}.safetensors"
    slug = f"{c['id']}-{c['name'].lower()}"; d = HUB / "characters" / slug
    shutil.rmtree(d, ignore_errors=True)
    if not lora.exists():
        rows[c["id"]] = None; print(f"{cid}: not locked, not on the hub"); continue
    link(lora, d / "lora" / lora.name)
    for p in sorted((w / "anchors").glob("*.png")):
        copy(p, d / "anchors" / p.name)
    for p in sorted((w / "dataset").rglob("*")):
        if p.is_file():
            copy(p, d / "dataset" / p.name)
    for p in sorted((w / "idset").glob("*/*")):          # the body and expression sets and the proof cells
        if p.is_file():
            copy(p, d / "idset" / p.parent.name / p.name)
    for p in sorted((w / "review").glob("*.jpg")):
        copy(p, d / "review" / p.name)
    for p in sorted((w / "deliver").rglob("*.webp")):
        copy(p, d / "deliver" / p.relative_to(w / "deliver"))
    rep = {}
    for k, f in (("pick", "anchors/pick.json"), ("anchors", "anchors/anchors.json"), ("verify", "verify/report.json"),
                 ("identity", "idset/check.json")):
        if (w / f).exists():
            rep[k] = json.loads((w / f).read_text())
    if "verify" in rep:
        rep["verify"] = {"best": rep["verify"]["best"], "locked": rep["verify"]["locked"]}
    (d / "report.json").write_text(json.dumps(rep, indent=1))
    (d / "card.md").write_text(card(c, rep))
    rows[c["id"]] = {"name": c["name"], "title": c["title"], "kind": c["kind"], "trigger": c["trigger"],
                     "dir": f"characters/{slug}", "lora": f"characters/{slug}/lora/{lora.name}",
                     "lora_sha256": sha(lora), "portrait_slugs": c["portrait_slugs"]}
    print(f"{cid}: exported")
if not sys.argv[1:]:                     # a full export also clears what no current character owns
    own = {f"{c['id']}-{c['name'].lower()}" for c in characters()}
    for d in (HUB / "characters").glob("*"):
        if d.name not in own:
            shutil.rmtree(d, ignore_errors=True); print(f"{d.name}: no such character, removed from the hub")
# What every export shares is changed under one lock: lanes on both pods export, and an unlocked
# read-change-write of the registry could drop a row.
reg_path = HUB / "registry.json"; tmp = ROOT / "logs" / "registry.json.tmp"
with open(ROOT / "logs" / "registry.lock", "w") as lk:
    fcntl.flock(lk, fcntl.LOCK_EX)
    reg = json.loads(reg_path.read_text()) if reg_path.exists() else {"base": {}, "characters": {}}
    ck = CHECKPOINT / "RealVisXL_V5.0_fp16.safetensors"
    if ck.exists():
        link(ck, HUB / "base" / ck.name)
        reg["base"] = {"file": f"base/{ck.name}", "source": "SG161222/RealVisXL_V5.0", "licence": "openrail++",
                       "sha256": (CHECKPOINT.parent / "realvisxl-v5.0.sha256").read_text().split()[0]
                       if (CHECKPOINT.parent / "realvisxl-v5.0.sha256").exists() else sha(ck)}
    for cid, row in rows.items():
        if row is None:
            reg["characters"].pop(cid, None)
        else:
            reg["characters"][cid] = row
    if not sys.argv[1:]:
        reg["characters"] = {k: v for k, v in reg["characters"].items() if k in rows}
    reg["characters"] = dict(sorted(reg["characters"].items()))
    for f in ("README-HUB.md", "BRIEFING-VENICE.md"):
        src = REPO / "pipeline" / f
        if src.exists():
            shutil.copy2(src, HUB / ("README.md" if f == "README-HUB.md" else f))
    shutil.rmtree(HUB / "workflows", ignore_errors=True)       # a script that left the repo leaves the hub
    shutil.copytree(REPO / "pipeline", HUB / "workflows", ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "preview"))
    tmp.write_text(json.dumps(reg, indent=1)); os.replace(tmp, reg_path)
print(f"hub: {len(reg['characters'])} characters")
