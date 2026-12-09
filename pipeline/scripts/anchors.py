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
hero_emb = face.embed(hero_face(c, face))[0]
who = f"{c['trigger']}, {subject(c)}"
base_ward = c["classes"]["sage"]["wardrobe"] if c["kind"] == "player" else c["signature"]
place = c["land"] or "a nexus stone circle at dusk"; light = c["light"] or "warm key light, cool rim"
shots = {
    "face-front": f"close-up portrait, facing camera, neutral expression, wearing {base_ward}, plain dark background, soft key light",
    "face-34": f"close-up portrait, three-quarter view, soft smile, wearing {base_ward}, plain dark background, soft key light",
    "face-profile": f"close-up portrait, strict side profile, head turned ninety degrees, nose toward the frame edge, one eye visible, neutral expression, wearing {base_ward}, plain dark background, soft key light",
    "body-front": f"full body, standing facing camera, arms relaxed, wearing {base_ward}, in {place}, {light}",
    "body-34": f"full body, three-quarter view, standing, wearing {base_ward}, in {place}, {light}",
    "body-back": f"full body seen from behind, her back fully to the camera, face hidden, looking away into the distance, wearing {base_ward}, in {place}, {light}",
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
# anchors.json marks the set complete (run.sh); progress is kept in anchors-partial.json so a crash
# (e.g. out of memory beside the other lane) resumes at the first missing shot.
part = out / "anchors-partial.json"
rows = (json.loads((out / "anchors.json").read_text()) if only and (out / "anchors.json").exists()
        else json.loads(part.read_text()) if part.exists() else {})
SCENE_NEG_CLOSE = SCENE_NEG + ", headshot, close-up"
_clip = {}
def back_prob(img):
    """CLIP zero-shot: P(the figure is seen from behind) against facing the camera."""
    if not _clip:
        from transformers import CLIPModel, CLIPProcessor
        _clip["m"] = CLIPModel.from_pretrained(MODELS / "clip", torch_dtype=torch.float16).to("cuda")
        _clip["p"] = CLIPProcessor.from_pretrained(MODELS / "clip")
        who = "man" if c["kind"] == "player" else "woman"
        _clip["t"] = _clip["p"](text=[f"a photo of a {who} seen from behind, back to the camera, face not visible",
                                      f"a photo of a {who} facing the camera"], return_tensors="pt", padding=True).to("cuda")
    m, pr, tx = _clip["m"], _clip["p"], _clip["t"]
    inp = pr(images=img, return_tensors="pt").to("cuda")
    with torch.no_grad():
        o = m(input_ids=tx["input_ids"], attention_mask=tx["attention_mask"], pixel_values=inp["pixel_values"].half())
    return o.logits_per_image.softmax(-1)[0, 0].item()
for i, (name, desc) in enumerate(shots.items()):
    if only and not name.startswith(only):
        continue
    if not only and name in rows and (out / f"{name}.png").exists():
        continue                         # done before a crash
    scene = name.startswith(("class-", "evening"))
    neg = negative(c) + (f", {SCENE_NEG_CLOSE}" if scene or name.startswith("body-") else "") + f", {LOOK_NEG}, {HAIR_NEG}"
    if name == "face-profile":
        neg += ", looking at camera, frontal view, three-quarter view"
    if name == "body-back":
        neg += ", face, looking at camera, front view, facing the viewer"
    # A full-strength lock also drags in the hero's studio framing; scene portraits run it lighter and
    # lead with the setting, so place, wardrobe and props survive while the face still matches.
    # The full-strength lock also pins the training set's head turn: profile and back shots run it
    # lighter, like scene portraits (Nila's redo still gave a three-quarter "profile" and a front "back").
    pipe.set_adapters(["id"], adapter_weights=[0.65 if scene or name in ("face-profile", "body-back") else 0.85])
    close = name.startswith("face-")
    if close:   # the lock learned three-quarter framing; lead with the crop and forbid the body
        neg += ", full body, wide shot, three-quarter body, legs, feet, waist, hips"
    # Framing leads every prompt: after the trigger and subject it was ignored (Mitali v1 face shots were full body).
    text = (f"{c['trigger']}, {desc}, {subject(c)}, {LOOK_POS}, {c['heritage']} face, {HOUSE_POS}")
    # Body shots run with the face small or hidden, so the lock's hair cue fades: Vasha's back and
    # three-quarter shots went black-haired against her snow-white dossier. Name the look there too.
    if name.startswith("body-") and c.get("pos"):
        text += f", {c['pos']}"
    W, H = (1024, 1280) if close else (1024, 1536)
    best = None
    tries = 10 if name in ("face-profile", "body-back") else 6   # the hard angles get more seeds
    for seed in range(7000 + 10 * i, 7000 + 10 * i + tries):
        g = torch.Generator("cuda").manual_seed(seed)
        img = pipe(text, negative_prompt=neg, width=W, height=H,
                   num_inference_steps=32, guidance_scale=5.0, generator=g).images[0]
        img = refine(text, negative_prompt=neg, image=img.resize((W * 3 // 2, H * 3 // 2), Image.LANCZOS),
                     strength=0.35, num_inference_steps=30, guidance_scale=5.0, generator=g).images[0]
        ok, gr = gate.check(img); e = face.embed(img)
        if name == "face-profile" and e is not None:
            import numpy as np
            fs = face.app.get(np.array(img.convert("RGB"))[:, :, ::-1])
            yaw = abs(float(fs[0].pose[1])) if len(fs) == 1 and getattr(fs[0], "pose", None) is not None else 0
            if yaw < 50:                 # Nila v1's "profile" was a three-quarter view
                if ok and best is None:
                    best = (img, cos(hero_emb, e[0]) - 1, seed, gr)   # fallback only, ranked below real profiles
                continue
            if ok and cos(hero_emb, e[0]) >= 0.40:
                best = (img, cos(hero_emb, e[0]), seed, gr); break
        arc = cos(hero_emb, e[0]) if e is not None else (0.5 if name == "body-back" else 0)
        if ok and (best is None or arc > best[1]) and name != "body-back":
            best = (img, arc, seed, gr)
        if name == "body-back":
            # "No face detected" also passes a small front-facing figure (Bhagya v1's back shot faced the
            # camera). CLIP must read the view as from behind; the best-scoring clean image is the fallback.
            pb = back_prob(img)
            if ok and (best is None or best[3].get("back", -1) < pb):
                best = (img, arc, seed, {**gr, "back": round(pb, 3)})
            if ok and e is None and pb >= 0.7:
                break
            continue
        if ok and arc >= 0.55:           # first good match wins: max-ArcFace alone favours close-ups
            break
    if best is None:
        log(c, f"anchor {name}: no image passed gate 0"); continue
    img, arc, seed, gr = best; img.save(out / f"{name}.png")
    rows[name] = {"seed": seed, "arc": round(arc, 3), **gr}
    if name in deliver:
        rel, size = deliver[name]; p = dl / rel; p.parent.mkdir(parents=True, exist_ok=True)
        img.resize(size, Image.LANCZOS).save(p, "WEBP", quality=90, method=6)
    part.write_text(json.dumps(rows, indent=1))
(out / "anchors.json").write_text(json.dumps(rows, indent=1)); part.unlink(missing_ok=True)
contact_sheet(sorted(out.glob("*.png")), cdir(c, "review") / "anchors-sheet.jpg", cols=6)
log(c, f"anchors: {len(rows)}/{len(shots)} " + ", ".join(f"{k} {v['arc']}" for k, v in rows.items()))
