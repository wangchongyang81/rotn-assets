"""Step 7: the anchor set and portraits from the locked LoRA (art-bible 07, 13d).
Companions: face x3, body x3, evening, portrait, bond; delivered npc-NN-evening, npc-NN-lock and npc-NN-bond
(800x1200 webp). npc-NN-bond is the higher-bond portrait (owner 2026-12-13): an elegant sleeveless nightgown, a relaxed pose and
a happy smile; it replaces the nude link for a companion on a full lock.
Player: face x3, body x3, and class portraits player-<class>-lock (683x1024 webp).
The -lock files are the clothed game slots (owner 2026-12-13): drawn from a full lock only, under new names, so the
game reads them only once rotn-src points a slot at them; the earlier npc-NN / player-<class> files stay as they were.
Masters are 1.5x hires-fixed PNGs. Usage: anchors.py <id>"""
import json, pathlib, re, shutil, sys, torch
from diffusers import StableDiffusionXLImg2ImgPipeline
from common import *
from body import Shape, neck_ok, neck_cap, NECK_CAP, NECK_NEG

# A redo with an unchanged prompt must not replay the same seeds (Raudri's evening redo came back
# pixel for pixel). redo_anchors.sh moves the seeds on by 100 for each earlier version it set aside.
SHIFT = int(os.environ.get("ROTN_ANCHOR_SEED_SHIFT", "0"))

c = character(sys.argv[1]); lora = cdir(c, "lora") / f"{c['trigger']}.safetensors"
# ROTN_ANCHOR_LORA=<lab lock>: draw with a lab lock instead of the live one (CH09 follow-on, 2026-12-13). Single-shot lab
# trials only, and the file must sit under a lab/ folder, so a live anchor can never be drawn with another lock.
LAB_LORA = os.environ.get("ROTN_ANCHOR_LORA")
if LAB_LORA:
    if not (os.environ.get("ROTN_ANCHOR_OUT") and len(sys.argv) > 2):
        sys.exit("ROTN_ANCHOR_LORA is for single-shot lab trials: set ROTN_ANCHOR_OUT and name the shot")
    if "/lab/" not in pathlib.Path(LAB_LORA).resolve().as_posix():
        sys.exit(f"ROTN_ANCHOR_LORA must be a lab lock (a path under lab/): {LAB_LORA}")
    lora = pathlib.Path(LAB_LORA)
if not lora.exists():
    sys.exit("no locked LoRA; run verify first")
pipe = load_sdxl(lora, 0.85); gate, face, outfit = Gate(), Face(), Outfit(c)
# Re-pose pairs (tools/agecheck/pairs.py, PLAN-clothed.md step 5), lab trials only:
#   ROTN_ANCHOR_POSE=<skeleton png>  draws the shot's first pass through the OpenPose ControlNet (posed.py's model)
#   ROTN_ANCHOR_SEED=<seed>          one try at that seed (the live anchor's) instead of the shot's seed range
# The prompt, negative, lock weight, refine pass and gate are the shot's own, unchanged. Both need
# ROTN_ANCHOR_OUT and a single shot, so a live anchor can never be drawn this way.
POSE, ONE_SEED = os.environ.get("ROTN_ANCHOR_POSE"), os.environ.get("ROTN_ANCHOR_SEED")
if (POSE or ONE_SEED) and not (os.environ.get("ROTN_ANCHOR_OUT") and len(sys.argv) > 2):
    sys.exit("ROTN_ANCHOR_POSE and ROTN_ANCHOR_SEED are for single-shot lab trials: set ROTN_ANCHOR_OUT and name the shot")
cpipe = pose_img = None
if POSE:
    from diffusers import StableDiffusionXLControlNetPipeline, ControlNetModel
    cn = ControlNetModel.from_pretrained(MODELS / "controlnet" / "openpose-sdxl", torch_dtype=torch.float16).to("cuda")
    cpipe = Long(StableDiffusionXLControlNetPipeline(**pipe.components, controlnet=cn)); cpipe.set_progress_bar_config(disable=True)
    pose_img = Image.open(POSE).convert("RGB")
POSE_SCALE = float(os.environ.get("ROTN_ANCHOR_POSE_SCALE", "0.8"))   # posed.py's conditioning scale
# The bond portrait's nightwear (owner 2026-12-13: an elegant sleeveless nightgown). One wording for every companion:
# opaque, floor-length, a closed crew neckline (a V or wrap drew too low for CH20); only the arms are bare.
NIGHT = ("an elegant sleeveless floor-length nightgown of soft opaque silk-satin with a high closed crew neckline "
         "at the collarbone and wide shoulder straps, gently draped")
NIGHT_NEG = ("lingerie, negligee, slip dress, spaghetti straps, sheer fabric, see-through, lace, cleavage, low neckline, "
             "plunging neckline, v-neck, deep v neckline, wrap dress, crossover bodice, off-shoulder, strapless, short nightgown, bare legs, slit, lying down, lying on a bed")
shape = Shape()      # necks (body.py): a try whose neck reads over her cap ranks behind one that does not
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
    "body-back": his_her(c, f"full body seen from behind, her back fully to the camera, face hidden, looking away into the distance, wearing {base_ward}, in {place}, {light}"),
}
deliver = {}
if c["kind"] == "player":
    for k, cl in c["classes"].items():
        shots[f"class-{k}"] = (f"environmental portrait, three-quarter body from head to mid-thigh, standing in "
                               f"{cl['setting']}, wearing {cl['wardrobe']}, holding {cl['props']}, eye level")
        deliver[f"class-{k}"] = (f"portraits/player-{k}-lock.webp", (683, 1024))
else:
    shots["evening"] = (f"environmental portrait, three-quarter body from head to mid-thigh, standing in {place}, "
                        f"wearing {c['evening']}, elegant evening light, sultry half-lidded gaze")
    deliver["evening"] = (f"portraits/npc-{int(c['id'])}-evening.webp", (800, 1200))
    # The clothed game portrait: the evening shot's framing (the slot is 800x1200) in her signature outfit and
    # setting. Last in the list, so every earlier shot keeps its seeds.
    shots["portrait"] = (f"environmental portrait, three-quarter body from head to mid-thigh, standing in {place}, "
                         f"wearing {base_ward}, {light}, warm composed expression, looking at the viewer")
    deliver["portrait"] = (f"portraits/npc-{int(c['id'])}-lock.webp", (800, 1200))
    # The higher-bond portrait: at home at night, opaque and floor-length, happy. Last again, so no earlier shot's seeds move.
    shots["bond"] = (f"environmental portrait, three-quarter body from head to mid-thigh, seated at ease on a cushioned "
                     f"window seat in her lamplit chamber at night, wearing {NIGHT}, warm lamplight, a happy open smile, "
                     f"relaxed, looking at the viewer")
    deliver["bond"] = (f"portraits/npc-{int(c['id'])}-bond.webp", (800, 1200))
only = sys.argv[2] if len(sys.argv) > 2 else None          # e.g. "class-" re-renders the class portraits only
# ROTN_ANCHOR_OUT=<path under work/NN> renders into a lab dir (a proof or a re-pose trial): the live
# anchors and the delivered portraits are not touched.
LAB_OUT = os.environ.get("ROTN_ANCHOR_OUT")
out = cdir(c, *LAB_OUT.split("/")) if LAB_OUT else cdir(c, "anchors")
dl = cdir(c, *LAB_OUT.split("/"), "deliver") if LAB_OUT else cdir(c, "deliver")
# anchors.json marks the set complete (run.sh); progress is kept in anchors-partial.json so a crash
# (e.g. out of memory beside the other lane) resumes at the first missing shot.
part = out / "anchors-partial.json"
rows = (json.loads((out / "anchors.json").read_text()) if only and (out / "anchors.json").exists()
        else json.loads(part.read_text()) if part.exists() else {})
# A redo (redo_anchors.sh) sets the earlier files aside in ROTN_ANCHOR_OLD. A shot it cannot replace
# keeps its earlier row here, and the script puts its file back.
OLD = pathlib.Path(os.environ["ROTN_ANCHOR_OLD"]) if os.environ.get("ROTN_ANCHOR_OLD") else None
prior = json.loads((OLD / "anchors.json").read_text()) if OLD and (OLD / "anchors.json").exists() else {}
failed = []
SCENE_NEG_CLOSE = SCENE_NEG + ", headshot, close-up, crowd, bystanders, other people in the background"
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
# An anchor shows the outfit its token names. Three evening shots (11, 15, 29) came out as strapless
# or strappy corsets under tokens that named sleeves and were redone by hand; gate 0 does not see a
# cut. Where the token names no bare cut, the outfit read (Outfit, loose) ranks the tries. It does
# not rank a token that is itself sleeveless, strapped or bare-shouldered (the art direction keeps
# those where the dossier has them), nor back views, where it missed two of three bare backs and
# called two covered ones backless. Every shot's read is recorded for the review.
BARE_CUT = re.compile(r"sleeveless|\bstraps?\b|\bbare (?!feet)|open back|low at the back|backless", re.I)
best = None
def keep(score, row, img, seed, fine):
    """Hold this try if it outranks the one held: an outfit that matches the token first, then its score."""
    global best
    if best is None or (fine, score) > (best[5], best[4]):
        best = (img, row.pop("arc"), seed, row, score, fine)

for i, (name, desc) in enumerate(shots.items()):
    if only and not name.startswith(only):
        continue
    if not only and name in rows and (out / f"{name}.png").exists():
        continue                         # done before a crash
    scene = name.startswith(("class-", "evening", "portrait", "bond"))
    ward = (c["evening"] if name == "evening" else NIGHT if name == "bond"
            else c["classes"][name[6:]]["wardrobe"] if name.startswith("class-") else base_ward)
    ranked = name != "body-back" and not BARE_CUT.search(ward)
    neg = negative(c) + (f", {SCENE_NEG_CLOSE}" if scene or name.startswith("body-") else "") + f", {LOOK_NEG}, {HAIR_NEG}"
    if name == "face-profile":
        neg += ", looking at camera, frontal view, three-quarter view"
    if name == "bond":
        neg += f", {NIGHT_NEG}"
    if neck_cap(c) == NECK_CAP:
        neg += f", {NECK_NEG}"
    if name == "body-back":
        neg += ", face, looking at camera, front view, facing the viewer"
        # A token describes a garment from the front, and the back the model then invents is often cut
        # open: Vrata's high-necked, long-sleeved dress came out with a cut-out back on two renders, and
        # the outfit read is no judge of back views. Where the token names no bare cut, say it.
        if not BARE_CUT.search(ward):
            text_back = ", the back of the garment closed and covering her whole back"
            neg += ", cut-out back, keyhole back, laced open back, bare back"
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
    # Scene portraits run the lock lighter still (0.65) and lost it the same way: Vama's evening shot
    # came out brown-haired twice against her teal.
    if (name.startswith("body-") or scene) and c.get("pos"):
        text += f", {c['pos']}"
    if name == "body-back" and not BARE_CUT.search(ward):
        text = text.replace(f"wearing {base_ward}", f"wearing {base_ward}" + his_her(c, text_back), 1)
    W, H = (1024, 1280) if close else (1024, 1536)
    best = None
    # The hard angles get more seeds, and so does the evening shot: at the lighter lock weight a
    # retrained lock drew 10 Vidhi's high-necked gown as a plunging halter on all six tries (2026-12-10).
    tries = 10 if name in ("face-profile", "body-back", "portrait") else 14 if name in ("evening", "bond") else 6
    if POSE and pose_img.size != (W, H):
        sys.exit(f"pose {POSE} is {pose_img.size}; the shot {name} draws at {(W, H)}")
    seeds = [int(ONE_SEED)] if ONE_SEED else range(7000 + 10 * i + SHIFT, 7000 + 10 * i + SHIFT + tries)
    for seed in seeds:
        g = torch.Generator("cuda").manual_seed(seed)
        if POSE:
            img = cpipe(text, negative_prompt=neg, image=pose_img, controlnet_conditioning_scale=POSE_SCALE, width=W, height=H,
                        num_inference_steps=32, guidance_scale=5.0, generator=g).images[0]
        else:
            img = pipe(text, negative_prompt=neg, width=W, height=H,
                       num_inference_steps=32, guidance_scale=5.0, generator=g).images[0]
        img = refine(text, negative_prompt=neg, image=img.resize((W * 3 // 2, H * 3 // 2), Image.LANCZOS),
                     strength=0.35, num_inference_steps=30, guidance_scale=5.0, generator=g).images[0]
        ok, gr = gate.check(img)
        if not ok:
            continue                     # a gate-0 reject is never kept
        f = face.find(img); arc = cos(hero_emb, f.normed_embedding) if f is not None else None
        # Head yaw (insightface pose[1], signed degrees) on every kept row: the re-pose's acceptance test
        # (three-quarter anchors at 30-45 degrees, handoff/PLAN-clothed.md) reads it from anchors.json.
        gr["yaw"] = (round(float(f.pose[1]), 1) if f is not None and getattr(f, "pose", None) is not None
                     else None)
        if LAB_OUT:   # the face box, for the pairs' framing match (lab rows only)
            gr["box"] = None if f is None else [round(float(v), 1) for v in f.bbox]
        gr["covered"] = outfit.covered(img, None if f is None else f.bbox, strict=False)
        fine = not ranked or gr["covered"] >= Outfit.COVERED
        necked, gr["neck"] = neck_ok(c, shape, img, f)
        fine = fine and necked
        if name == "body-back":
            # "No face detected" also passes a small front-facing figure (Bhagya v1's back shot faced the
            # camera). CLIP must read the view as from behind; the best-scoring clean image is the fallback.
            gr["back"] = round(back_prob(img), 3)
            keep(gr["back"], {**gr, "arc": 0.5 if arc is None else arc}, img, seed, fine)
            if f is None and gr["back"] >= 0.7 and fine:
                break
            continue
        if arc is None:
            keep(0, {**gr, "arc": 0}, img, seed, fine); continue
        if name == "face-profile":
            yaw = abs(float(f.pose[1])) if getattr(f, "pose", None) is not None else 0
            if yaw < 50:                 # Nila v1's "profile" was a three-quarter view
                keep(arc - 1, {**gr, "arc": arc - 1}, img, seed, fine); continue   # fallback only, ranked below real profiles
            keep(arc, {**gr, "arc": arc}, img, seed, fine)
            if arc >= 0.40 and fine:
                break
            continue
        keep(arc, {**gr, "arc": arc}, img, seed, fine)
        if arc >= 0.55 and fine:         # first good match wins: max-ArcFace alone favours close-ups
            break
    if best is None:
        log(c, f"anchor {name}: no image passed gate 0"); failed.append(name)
        if name in prior and (OLD / f"{name}.png").exists():
            rows[name] = prior[name]
        else:
            rows.pop(name, None)
        continue
    img, arc, seed, gr, _, fine = best; img.save(out / f"{name}.png")
    rows[name] = {"seed": seed, "arc": round(arc, 3), **gr}
    if not fine:
        log(c, f"anchor {name}: on every clean try the outfit reads barer than its token ({gr['covered']}) or the neck "
               f"reads over her cap ({gr.get('neck')}); review it")
    if name in deliver:
        rel, size = deliver[name]; p = dl / rel; p.parent.mkdir(parents=True, exist_ok=True)
        img.resize(size, Image.LANCZOS).save(p, "WEBP", quality=90, method=6)
    part.write_text(json.dumps(rows, indent=1))
# anchors.json says the set is complete, and run.sh marks the character done on it. A shot with no
# clean image used to be skipped while the file was written all the same, so a set could ship
# without its portrait. Exit 3 is a result, not a crash: the lane parks the character.
absent = [n for n in shots if n not in rows]
if absent and LAB_OUT and only:
    # A lab trial of one shot (a proof or a re-pose trial) never has the full set; that is expected, not
    # a failure. Its row is in anchors-partial.json and the run exits 0. The suppression is logged.
    part.write_text(json.dumps(rows, indent=1))
    log(c, f"anchors (lab {LAB_OUT}, shot {only}): single-shot trial; incomplete-set exit suppressed as expected")
    sys.exit(0)
if absent:
    part.write_text(json.dumps(rows, indent=1))
    log(c, f"anchors: incomplete, no clean image for {', '.join(absent)}; render them with redo_anchors.sh {c['id']} <shot>")
    sys.exit(3)
(out / "anchors.json").write_text(json.dumps(rows, indent=1)); part.unlink(missing_ok=True)
for p in ([OLD / f"{n}.png" for n in failed] if OLD else []):      # the sheet shows the set as it will stand
    if p.exists() and not (out / p.name).exists():
        shutil.move(str(p), out / p.name)
contact_sheet(sorted(out.glob("*.png")), cdir(c, "review") / "anchors-sheet.jpg", cols=6)
log(c, f"anchors: {len(rows)}/{len(shots)} " + ", ".join(f"{k} {v['arc']}" for k, v in rows.items()))
if failed:
    log(c, f"anchors: the redo found no clean image for {', '.join(failed)}; the earlier one stands")
    sys.exit(3)
