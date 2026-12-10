"""Identity extension, step 3: the body check, the proof sheets and the decision (art-bible 14,
"Full identity"). Runs after verify.py has passed the retrained lock (lora2/) on the face bars.

The body check asks one question: does the lock draw the character's body without being told what
it is? Eight cells are rendered three ways with the same seeds: a figure standing to the camera in
four fitted outfits, twice each.
  told    the first lock, with the dossier's look tokens in the prompt. This is the body the
          dossier means, as the pipeline has drawn it so far: the reference.
  first   the first lock, with no look tokens: what that lock holds by itself.
  new     the retrained lock, with no look tokens.
Each figure is read by body.py (proportions from keypoints, a build profile from CLIP). The new
lock passes when at least NEED of its eight cells can be read and the middle of its reads sits
within TOL of the reference on every proportion and within BUILD on the build profile. The same
numbers for the first lock are printed beside it, so the report shows what the retrain changed.
What the check cannot see is in body.py: similar builds, and skin marks.

Then the proofs, from the new lock: a body sheet (three outfits by three poses) and an expression
sheet (eight expressions). Their face match to the hero is recorded; the bars on the face are
verify.py's and were applied before this step.

A lock that passes takes the first lock's place; the first lock stays beside it as
<trigger>-v1.safetensors, and the anchors made with it are set aside so the lane renders them again.
A lock that does not pass changes nothing: exit 3, and the first lock stands.
ROTN_IDCHECK_DRY=<lora file> reads that file the same way and writes the proof sheets and
idset/check-dry.json, and replaces nothing: for looking at a lock that missed the face bars.
Usage: idcheck.py <id>"""
import json, pathlib, random, shutil, sys, time, torch
from diffusers import StableDiffusionXLImg2ImgPipeline
from common import *
from body import Body, profile, apart, build_words, RATIOS

NEED = 6
TOL = {"hip_shoulder": 0.10, "head_torso": 0.12, "leg_torso": 0.12}
BUILD = 0.25
c = character(sys.argv[1]); t0 = time.time()
first = cdir(c, "lora") / f"{c['trigger']}.safetensors"; new = cdir(c, "lora2") / f"{c['trigger']}.safetensors"
DRY = os.environ.get("ROTN_IDCHECK_DRY")
if DRY:
    new = pathlib.Path(DRY)
if not new.exists():
    sys.exit("no retrained lock; run verify.py with ROTN_STAGE=2 first")
pipe = load_sdxl(); refine = Long(StableDiffusionXLImg2ImgPipeline(**pipe.components))
gate, face, body = Gate(), Face(), Body(c)
hero_emb = face.embed(hero_face(c, face))[0]
LOOK = "attractive, healthy clear skin, well-groomed, fully clothed"
neg = f"{negative(c)}, {LOOK_NEG}, {HAIR_NEG}"
FITTED = ["a fitted long-sleeved knit top and slim trousers", "a fitted long-sleeved jersey dress to the knee",
          "a tucked-in long-sleeved shirt and straight trousers", "a close-fitting long-sleeved sweater and a straight skirt to the knee"]
if c["kind"] == "player":
    FITTED = [f.replace("jersey dress to the knee", "jersey and slim trousers").replace("a straight skirt to the knee", "straight trousers")
              for f in FITTED]

def shot(text, w, h, seed, hires=True):
    g = torch.Generator("cuda").manual_seed(seed)
    img = pipe(text, negative_prompt=neg, width=w, height=h, num_inference_steps=30, guidance_scale=5.0, generator=g).images[0]
    if hires:
        img = refine(text, negative_prompt=neg, image=img.resize((w * 3 // 2, h * 3 // 2), Image.LANCZOS),
                     strength=0.35, num_inference_steps=30, guidance_scale=5.0, generator=g).images[0]
    return img

def use(lora):
    pipe.unload_lora_weights(); pipe.load_lora_weights(str(lora), adapter_name="id"); pipe.set_adapters(["id"], adapter_weights=[0.85])

def stand(told):
    """The eight standing cells with the lock now loaded: the reads of the figures that pass gate 0."""
    reads = []
    for i in range(8):
        text = (f"{c['trigger']}, full body photograph of {subject(c)}, standing facing the camera, "
                + his_her(c, "arms relaxed at her sides") + f", wearing {FITTED[i % 4]}, in a sunlit courtyard, "
                f"overcast diffuse light, neutral expression" + (f", {c['pos']}" if told else "")
                + f", {LOOK}, {c['heritage']} face, {HOUSE_POS}")
        if told and build_words(c):       # the build leads, as in the body set
            text = text.replace(f"{subject(c)}, ", f"{subject(c)}, {build_words(c)}, ", 1)
        img = shot(text, 832, 1216, 62000 + i)
        if not gate.check(img)[0]:
            continue
        found = face.all(img)
        reads.append(body.read(img, found[0] if len(found) == 1 else None))
    return profile(reads)

use(first); ref = stand(True); alone = stand(False)
use(new); got = stand(False)
d_new, d_first = apart(got, ref), apart(alone, ref)
fit = {"dossier build": build_words(c), "told": ref.get("own"), "first": alone.get("own"), "new": got.get("own")}
missing = [k for k in ("hip_shoulder", "head_torso") if k not in d_new]
over = {k: v for k, v in d_new.items() if v > (BUILD if k == "build" else TOL[k])}
body_ok = got["n"] >= NEED and ref["n"] >= NEED and not missing and not over
log(c, f"idcheck body: reference {ref}")
log(c, f"idcheck body: first lock alone {alone} apart {d_first}")
log(c, f"idcheck body: new lock alone {got} apart {d_new}"
       + (f"; over the bar: {over}" if over else "") + (f"; not read: {missing}" if missing else ""))
log(c, f"idcheck body: fit to the dossier's build {fit}")

# Proof sheets from the new lock. A cell that fails gate 0 is a grey tile and is never kept.
proof = cdir(c, "idset", "proof")
for stale in proof.glob("*"):
    stale.unlink()
def cell(name, text, w, h, seed, hires):
    img = shot(text, w, h, seed, hires); ok, g = gate.check(img); e = face.embed(img) if ok else None
    if not ok:
        log(c, f"idcheck gate0 reject {name} {g}"); img = Image.new("RGB", img.size, (70, 70, 70))
    img.save(proof / f"{name}.png")
    return None if e is None else round(cos(hero_emb, e[0]), 3)
rows = {"body": {}, "expr": {}}
WEAR = [wardrobe_text(c, "signature", random.Random(int(c["id"]) + 7)), "a simple long-sleeved linen travel outfit",
        "a light summer dress with short sleeves and a round neckline"]
if c["kind"] == "player":
    WEAR[2] = "a loose long-sleeved silk tunic and wide trousers"
POSE = ["standing facing the camera, arms relaxed at her sides", "walking toward camera", "sitting on a stone ledge, legs crossed"]
for i, wear in enumerate(WEAR):
    for j, pose in enumerate(POSE):
        text = (f"{c['trigger']}, full body photograph of {subject(c)}, {his_her(c, pose)}, wearing {wear}, "
                f"in {c['land'] or 'a sunlit courtyard'}, {c['light'] or 'soft window light'}, neutral expression, "
                f"{LOOK}, {c['heritage']} face, {HOUSE_POS}")
        rows["body"][f"body-{i + 1}{j + 1}"] = cell(f"body-{i + 1}{j + 1}", text, 832, 1216, 63000 + 10 * i + j, True)
EXPR = {"joy": "a joyful expression, smiling warmly with bright eyes",
        "laughter": "laughing openly with her mouth open and her eyes crinkled",
        "anger": "an angry expression, brows furrowed, jaw set, glaring",
        "sorrow": "a sorrowful expression, eyes downcast, brows drawn together, close to tears",
        "fear": "a frightened expression, eyes wide, lips parted, brows raised and tense",
        "surprise": "a surprised expression, eyebrows raised, eyes wide, mouth slightly open",
        "contempt": "a contemptuous expression, one corner of the mouth raised, eyes narrowed, chin lifted",
        "tenderness": "a tender expression, soft gaze, a gentle closed-mouth smile"}
for i, (name, phrase) in enumerate(EXPR.items()):
    text = (f"{c['trigger']}, close-up portrait photograph of {subject(c)}, {his_her(c, phrase)}, wearing {WEAR[0]}, "
            f"plain dark background, soft key light, {LOOK}, {c['heritage']} face, {HOUSE_POS}")
    rows["expr"][name] = cell(f"expr-{i + 1}-{name}", text, 1024, 1024, 64000 + i, False)
contact_sheet(sorted(proof.glob("body-*.png")), cdir(c, "review") / "proof-body.jpg", cols=3)
contact_sheet(sorted(proof.glob("expr-*.png")), cdir(c, "review") / "proof-expr.jpg", cols=4)
del pipe; torch.cuda.empty_cache()
report = {"accepted": body_ok, "bars": {"need": NEED, "tol": TOL, "build": BUILD}, "reference": ref,
          "first_alone": alone, "new_alone": got, "apart_first": d_first, "apart_new": d_new, "fit": fit, "proof": rows,
          "minutes": round((time.time() - t0) / 60, 1)}
(cdir(c, "idset") / ("check-dry.json" if DRY else "check.json")).write_text(json.dumps(report, indent=1))
log(c, f"idcheck: body check {'passed' if body_ok else 'NOT passed'}; proof match to hero: body {rows['body']}, expressions {rows['expr']}")
if DRY:
    sys.exit(0)
if not body_ok:
    print("body check not passed; the first lock stands", file=sys.stderr); sys.exit(3)
# The new lock takes the first one's place. The first is kept beside it; what was rendered with it
# is set aside, so the lane renders the anchors again and nothing of the first lock ships with the second.
v1 = cdir(c, "lora") / f"{c['trigger']}-v1.safetensors"
if not v1.exists():
    shutil.copy2(first, v1)
tmp = cdir(c, "lora") / f"{c['trigger']}.safetensors.part"
shutil.copy(new, tmp); os.replace(tmp, first)
old = cdir(c, "anchors", "v1")
for p in list(cdir(c, "anchors").glob("*.png")) + [cdir(c, "anchors") / "anchors.json"]:
    if p.exists() and p.name not in ("hero.png", "hero-face.png"):
        shutil.move(str(p), old / p.name)
if (cdir(c) / "deliver").exists() and not (cdir(c) / "deliver-v1").exists():
    shutil.move(str(cdir(c) / "deliver"), str(cdir(c) / "deliver-v1"))
log(c, "idcheck: the retrained lock replaces the first one (kept as -v1)")
