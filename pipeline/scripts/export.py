"""Step 8: build the hub mirror at /workspace/rotn/hub (same tree as HF wangchongyang81/rotn-anchors).
Hard links, so the volume holds one copy. Usage: export.py [id ...]  (default: every locked character)"""
import hashlib, json, os, shutil, sys
from common import *

HUB = ROOT / "hub"

def link(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        dst.unlink()
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)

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
reg_path = HUB / "registry.json"
reg = json.loads(reg_path.read_text()) if reg_path.exists() else {"base": {}, "characters": {}}
ck = CHECKPOINT / "RealVisXL_V5.0_fp16.safetensors"
if ck.exists():
    link(ck, HUB / "base" / ck.name)
    reg["base"] = {"file": f"base/{ck.name}", "source": "SG161222/RealVisXL_V5.0", "licence": "openrail++",
                   "sha256": (CHECKPOINT.parent / "realvisxl-v5.0.sha256").read_text().split()[0]
                   if (CHECKPOINT.parent / "realvisxl-v5.0.sha256").exists() else sha(ck)}
for cid in ids:
    c = character(cid); w = cdir(c); lora = w / "lora" / f"{c['trigger']}.safetensors"
    if not lora.exists():
        print(f"{cid}: not locked, skipped"); continue
    slug = f"{c['id']}-{c['name'].lower()}"; d = HUB / "characters" / slug
    shutil.rmtree(d, ignore_errors=True)
    link(lora, d / "lora" / lora.name)
    for p in sorted((w / "anchors").glob("*.png")):
        link(p, d / "anchors" / p.name)
    for p in sorted((w / "dataset").rglob("*")):
        if p.is_file():
            link(p, d / "dataset" / p.name)
    for p in sorted((w / "review").glob("*.jpg")):
        link(p, d / "review" / p.name)
    for p in sorted((w / "deliver").rglob("*.webp")):
        link(p, d / "deliver" / p.relative_to(w / "deliver"))
    rep = {}
    for k, f in (("pick", "anchors/pick.json"), ("anchors", "anchors/anchors.json"), ("verify", "verify/report.json")):
        if (w / f).exists():
            rep[k] = json.loads((w / f).read_text())
    if "verify" in rep:
        rep["verify"] = {"best": rep["verify"]["best"], "locked": rep["verify"]["locked"]}
    (d / "report.json").write_text(json.dumps(rep, indent=1))
    (d / "card.md").write_text(card(c, rep))
    reg["characters"][c["id"]] = {"name": c["name"], "title": c["title"], "kind": c["kind"], "trigger": c["trigger"],
                                  "dir": f"characters/{slug}", "lora": f"characters/{slug}/lora/{lora.name}",
                                  "lora_sha256": sha(lora), "portrait_slugs": c["portrait_slugs"]}
    print(f"{cid}: exported")
for f in ("README-HUB.md", "BRIEFING-VENICE.md"):
    src = REPO / "pipeline" / f
    if src.exists():
        shutil.copy2(src, HUB / ("README.md" if f == "README-HUB.md" else f))
shutil.copytree(REPO / "pipeline", HUB / "workflows", dirs_exist_ok=True,
                ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
reg_path.write_text(json.dumps(reg, indent=1))
print(f"hub: {len(reg['characters'])} characters")
