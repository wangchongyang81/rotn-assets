"""Step 7: the anchor set and portraits from the locked LoRA (art-bible 07, 13d).
Companions: face x3, body x3, evening, and portrait npc-NN-evening (800x1200 webp).
Player: face x3, body x3, and class portraits player-<class> (683x1024 webp).
Masters are 1.5x hires-fixed PNGs. Usage: anchors.py <id>"""
import json, sys, torch
from diffusers import StableDiffusionXLImg2ImgPipeline
from common import *

c = character(sys.argv[1]); lora = cdir(c, "lora") / f"{c['trigger']}.safetensors"
if not lora.exists():
    sys.exit("no locked LoRA; run verify first")
pipe = load_sdxl(lora, 0.85); gate, face = Gate(), Face()
refine = Long(StableDiffusionXLImg2ImgPipeline(**pipe.components))
hero_emb = face.embed(Image.open(cdir(c, "anchors") / "hero.png").convert("RGB"))[0]
who = f"{c['trigger']}, {subject(c)}"
base_ward = c["classes"]["sage"]["wardrobe"] if c["kind"] == "player" else c["signature"]
place = c["land"] or "a nexus stone circle at dusk"; light = c["light"] or "warm key light, cool rim"
shots = {
    "face-front": f"close-up portrait, facing camera, neutral expression, wearing {base_ward}, plain dark background, soft key light",
    "face-34": f"close-up portrait, three-quarter view, soft smile, wearing {base_ward}, plain dark background, soft key light",
    "face-profile": f"close-up portrait, side profile, neutral expression, wearing {base_ward}, plain dark background, soft key light",
    "body-front": f"full body, standing facing camera, arms relaxed, wearing {base_ward}, in {place}, {light}",
    "body-34": f"full body, three-quarter view, standing, wearing {base_ward}, in {place}, {light}",
    "body-back": f"full body from behind, looking over shoulder, wearing {base_ward}, in {place}, {light}",
}
deliver = {}
if c["kind"] == "player":
    for k, cl in c["classes"].items():
        shots[f"class-{k}"] = (f"environmental portrait, three-quarter body from head to mid-thigh, standing in "
                               f"{cl['setting']}, wearing {cl['wardrobe']}, holding {cl['props']}, eye level")
        deliver[f"class-{k}"] = (f"portraits/player-{k}.webp", (683, 1024))
else:
    shots["evening"] = (f"environmental portrait, three-quarter body from head to mid-thigh, standing in {place}, "
                        f"wearing {c['evening']}, elegant evening light, sultry half-lidded gaze")
    deliver["evening"] = (f"portraits/npc-{int(c['id'])}-evening.webp", (800, 1200))
only = sys.argv[2] if len(sys.argv) > 2 else None          # e.g. "class-" re-renders the class portraits only
out = cdir(c, "anchors"); dl = cdir(c, "deliver")
rows = json.loads((out / "anchors.json").read_text()) if only and (out / "anchors.json").exists() else {}
SCENE_NEG = "plain studio backdrop, plain grey wall, concrete wall, seamless background, headshot, close-up"
LOOK_POS = "attractive, healthy clear skin, well-groomed, confident"
LOOK_NEG = "gaunt, haggard, sickly, blemishes, acne, moles, sunken eyes"
for i, (name, desc) in enumerate(shots.items()):
    if only and not name.startswith(only):
        continue
    scene = name.startswith(("class-", "evening"))
    neg = negative(c) + (f", {SCENE_NEG}" if scene or name.startswith("body-") else "") + f", {LOOK_NEG}"
    # A full-strength lock also drags in the hero's studio framing; scene portraits run it lighter and
    # lead with the setting, so place, wardrobe and props survive while the face still matches.
    pipe.set_adapters(["id"], adapter_weights=[0.65 if scene else 0.85])
    text = (f"{c['trigger']}, {desc}, {subject(c)}, {LOOK_POS}, {c['heritage']} face, {HOUSE_POS}" if scene
            else f"{who}, {desc}, {LOOK_POS}, {c['heritage']} face, {HOUSE_POS}")
    best = None
    for seed in range(7000 + 10 * i, 7000 + 10 * i + 6):       # up to six tries per shot
        g = torch.Generator("cuda").manual_seed(seed)
        img = pipe(text, negative_prompt=neg, width=1024, height=1536,
                   num_inference_steps=32, guidance_scale=5.0, generator=g).images[0]
        img = refine(text, negative_prompt=neg, image=img.resize((1536, 2304), Image.LANCZOS),
                     strength=0.35, num_inference_steps=30, guidance_scale=5.0, generator=g).images[0]
        ok, gr = gate.check(img); e = face.embed(img)
        arc = cos(hero_emb, e[0]) if e is not None else (0.5 if name == "body-back" else 0)
        if ok and (best is None or arc > best[1]):
            best = (img, arc, seed, gr)
        if ok and arc >= 0.55:           # first good match wins: max-ArcFace alone favours close-ups
            break
    if best is None:
        log(c, f"anchor {name}: no image passed gate 0"); continue
    img, arc, seed, gr = best; img.save(out / f"{name}.png")
    rows[name] = {"seed": seed, "arc": round(arc, 3), **gr}
    if name in deliver:
        rel, size = deliver[name]; p = dl / rel; p.parent.mkdir(parents=True, exist_ok=True)
        img.resize(size, Image.LANCZOS).save(p, "WEBP", quality=90, method=6)
(out / "anchors.json").write_text(json.dumps(rows, indent=1))
contact_sheet(sorted(out.glob("*.png")), cdir(c, "review") / "anchors-sheet.jpg", cols=6)
log(c, f"anchors: {len(rows)}/{len(shots)} " + ", ".join(f"{k} {v['arc']}" for k, v in rows.items()))
