"""Step 4: identity-locked training set. IP-Adapter Plus Face (SDXL) carries the hero's face into
varied poses, framings, places, props, light, wardrobe and expression (config/variations.json).
Each kept image must match the hero by ArcFace and pass gate 0. Usage: dataset.py <id> [N=40]"""
import json, random, sys, torch
from common import *

c = character(sys.argv[1]); N = int(sys.argv[2]) if len(sys.argv) > 2 else 40
# 0.55 starved half the cast (29, 30, 32 peaked at 0.53-0.56 over 200 tries at adapter 0.85, while 05/06
# cleared 0.62). Since verify.py now locks on the dataset centroid (mean >= 0.55) plus a hero floor, a
# 0.50 entry bar no longer lets lookalikes through unchecked.
THRESH = float(os.environ.get("ROTN_DATASET_MIN_ARC", "0.50"))
FLOOR = 0.6   # a set of 24 of 40 trains a usable lock; verify decides
FAR_THRESH = float(os.environ.get("ROTN_DATASET_FAR_ARC", "0.40"))
out = cdir(c, "dataset", f"10_{c['trigger']}")
for stale in out.glob("*"):           # a run that was cut short restarts clean: the tries replay the same seeds
    stale.unlink()
face, gate = Face(), Gate(); hero = hero_face(c, face); hero_emb = face.embed(hero)[0]
pipe = load_sdxl()
pipe.load_ip_adapter(str(MODELS / "ipadapter"), subfolder="sdxl_models",
                     weight_name="ip-adapter-plus-face_sdxl_vit-h.safetensors",
                     image_encoder_folder="models/image_encoder")
scale = 0.65; pipe.set_ip_adapter_scale(scale)
arcs_seen = []   # every scored face, for the log: a failed set must say how far off it was
rng = random.Random(int(c["id"]) * 7919); kept = 0; tries = 0; meta = []
sizes = [(1024, 1024), (896, 1152), (832, 1216), (1152, 896), (768, 1344)]
while kept < N and tries < N * 8:
    tries += 1; pick = sample_variation(c, rng); w, h = rng.choice(sizes)
    # Some faces carry weakly at 0.65 (Mitali v3 kept 0 of ~190 faces). Every 30 tries, if fewer
    # than a quarter were kept, push the face adapter up a step (max 0.85).
    if tries % 30 == 1 and tries > 1 and kept < (tries - 1) / 4 and scale < 0.85:
        scale = round(scale + 0.1, 2); pipe.set_ip_adapter_scale(scale)
        log(c, f"dataset: yield {kept}/{tries - 1}, face adapter -> {scale}")
    # A hero that does not carry never fills the set: Pushpa's ran 320 tries (1.8 h) at a median of
    # 0.40. Stop after 60 and say so, so the hero is re-picked instead.
    if tries == 61 and len(arcs_seen) >= 30 and sorted(arcs_seen)[len(arcs_seen) // 2] < 0.42:
        log(c, f"dataset: hero does not carry (median ArcFace {sorted(arcs_seen)[len(arcs_seen) // 2]} after 60 tries)")
        break
    prompt = variation_prompt(c, pick)
    img = pipe(prompt, negative_prompt=f"{negative(c)}, {LOOK_NEG}, {HAIR_NEG}", ip_adapter_image=hero, width=w, height=h,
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
        arc = cos(hero_emb, e[0]); arcs_seen.append(round(arc, 3))
        # ArcFace is noisy on the small faces of body shots (half the framings): they get a lower bar
        # but may fill at most half the set, so the close shots still carry the identity.
        if arc < (THRESH if close else FAR_THRESH):
            continue
        if not close and arc < THRESH and sum(1 for m in meta if not m["close"]) >= N // 2:
            continue
    kept += 1; name = f"{c['id']}-{kept:03d}"
    img.save(out / f"{name}.png"); (out / f"{name}.txt").write_text(caption(c, pick))
    meta.append({"file": name, "arc": None if arc is None else round(arc, 3), "close": close, "try": tries,
                 "ip_scale": scale, **pick})
(cdir(c, "dataset") / "dataset.json").write_text(json.dumps({"tries": tries, "kept": kept, "ip_scale": scale,
                                                                   "arcs_seen": arcs_seen, "items": meta}, indent=1))
contact_sheet(sorted(out.glob("*.png")), cdir(c, "review") / "dataset-sheet.jpg")
top = sorted(arcs_seen)[-5:]
log(c, f"dataset: kept {kept}/{N} after {tries} tries (face adapter {scale}; best arcs {top})")
if kept < N * FLOOR:
    (cdir(c, "dataset") / "dataset.json").rename(cdir(c, "dataset") / "dataset-failed.json")   # rerun retries
    print(f"dataset too small ({kept}); re-pick the hero", file=sys.stderr)
    sys.exit(3)                              # 3: a result, not a crash; run.sh parks the character
