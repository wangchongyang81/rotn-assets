"""Step 4: identity-locked training set. IP-Adapter Plus Face (SDXL) carries the hero's face into
varied poses, framings, places, props, light, wardrobe and expression (config/variations.json).
Each kept image must match the hero by ArcFace and pass gate 0. Usage: dataset.py <id> [N=40]"""
import json, random, sys, torch
from common import *

c = character(sys.argv[1]); N = int(sys.argv[2]) if len(sys.argv) > 2 else 40
THRESH = float(os.environ.get("ROTN_DATASET_MIN_ARC", "0.55"))   # 0.50 let lookalikes dilute the lock
out = cdir(c, "dataset", f"10_{c['trigger']}"); hero = Image.open(cdir(c, "anchors") / "hero.png").convert("RGB")
face, gate = Face(), Gate(); hero_emb = face.embed(hero)[0]
pipe = load_sdxl()
pipe.load_ip_adapter(str(MODELS / "ipadapter"), subfolder="sdxl_models",
                     weight_name="ip-adapter-plus-face_sdxl_vit-h.safetensors",
                     image_encoder_folder="models/image_encoder")
pipe.set_ip_adapter_scale(0.65)
rng = random.Random(int(c["id"]) * 7919); kept = len(list(out.glob("*.png"))); tries = 0; meta = []
sizes = [(1024, 1024), (896, 1152), (832, 1216), (1152, 896), (768, 1344)]
while kept < N and tries < N * 5:
    tries += 1; pick = sample_variation(c, rng); w, h = rng.choice(sizes)
    prompt = variation_prompt(c, pick)
    img = pipe(prompt, negative_prompt=f"{negative(c)}, {LOOK_NEG}", ip_adapter_image=hero, width=w, height=h,
               num_inference_steps=30, guidance_scale=5.0,
               generator=torch.Generator("cuda").manual_seed(50000 + tries)).images[0]
    ok, g = gate.check(img)
    if not ok:
        log(c, f"dataset gate0 reject try {tries} {g}"); continue
    e = face.embed(img)
    close = pick["framing"].startswith(("extreme", "close", "head", "half", "profile"))
    if e is None:
        if close:
            continue
        arc = None          # distant full-body shots may lose the detector; keep a few for body variety
        if sum(1 for m in meta if m["arc"] is None) >= N // 8:
            continue
    else:
        arc = cos(hero_emb, e[0])
        if arc < THRESH:
            continue
    kept += 1; name = f"{c['id']}-{kept:03d}"
    img.save(out / f"{name}.png"); (out / f"{name}.txt").write_text(caption(c, pick))
    meta.append({"file": name, "arc": None if arc is None else round(arc, 3), "try": tries, **pick})
(cdir(c, "dataset") / "dataset.json").write_text(json.dumps({"tries": tries, "kept": kept, "items": meta}, indent=1))
contact_sheet(sorted(out.glob("*.png")), cdir(c, "review") / "dataset-sheet.jpg")
log(c, f"dataset: kept {kept}/{N} after {tries} tries")
if kept < N * 0.75:
    (cdir(c, "dataset") / "dataset.json").rename(cdir(c, "dataset") / "dataset-failed.json")   # rerun retries
    sys.exit(f"dataset too small ({kept}); lower ROTN_DATASET_MIN_ARC or re-pick the hero")
