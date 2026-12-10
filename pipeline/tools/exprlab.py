"""Expression experiments for the identity audit (2026-12-10): which way of drawing a character
gives a face that both shows a named expression and is still hers.
Every render is read three ways and then gated: ArcFace to the hero (the face bar for a close-up is
0.60), the expression classifier (models/gate/expression), and gate 0. An image that fails gate 0 is
never written: its tile on the sheet is grey and only its numbers are kept.
Usage:
  exprlab.py <id> loras <weight> <lora file> [<lora file> ...]   each LoRA draws the eight expressions
  exprlab.py <id> epochs                                          the saved epochs of the first lock
  exprlab.py <id> repaint                                         draw without a lock, then paint her in
  exprlab.py <id> iid                                             the set engine, loosened in four ways
  exprlab.py <id> edit                                            change the expression of her own pictures
  exprlab.py <id> iid2 [seeds]                                    the set engine without the head picture, at three strengths
  exprlab.py <id> words [seeds]                                   which wording the checkpoint draws as each expression (no lock)
Writes logs/audit/exprlab-<id>-<mode>.json and .jpg; prints one line per render."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import torch
from diffusers import StableDiffusionXLImg2ImgPipeline
from transformers import pipeline as hf_pipeline
from common import *

EXPR = {"joy": "smiling broadly with delight, eyes bright",
        "laughter": "laughing out loud, head tilted back, mouth wide open, eyes squeezed nearly shut",
        "anger": "furious, shouting angrily, teeth bared, brows knotted, glaring",
        "sorrow": "crying, tears running down her cheeks, face crumpled in grief",
        "fear": "terrified, staring at the camera with eyes wide with fear, brows raised and drawn together, mouth open in a gasp",
        "surprise": "gasping in surprise, jaw dropped, eyebrows raised high, eyes wide open",
        "contempt": "a scornful sneer, one corner of her mouth pulled up, eyes narrowed, looking down her nose at the camera",
        "tenderness": "gazing tenderly with a soft closed-mouth smile, eyes gentle"}
# (Until 15:05 UTC on 2026-12-10 "surprise" asked for a "mouth open in an O", which the checkpoint drew as a
# woman putting on lipstick, "fear" ended in "recoiling", which turned the head away, and "contempt" was milder.
# The epochs, repaint, iid and edit runs of that day used those words.)
# The classifier's classes that count as the expression being shown.
SHOWN = {"joy": ("happy",), "laughter": ("happy",), "anger": ("angry",), "sorrow": ("sad",), "fear": ("fear",),
         "surprise": ("surprise",), "contempt": ("disgust", "angry"), "tenderness": ("happy",)}
FACE_BAR, SHOW_BAR = 0.60, 0.50

c = character(sys.argv[1]); mode = sys.argv[2]
face, gate = Face(), Gate()
fer = hf_pipeline("image-classification", model=str(MODELS / "gate" / "expression"), device=0, top_k=7)
hero_img = hero_face(c, face); hero = face.embed(hero_img)[0]
# The house negative forbids wrinkles and crow's feet, which a frown and a laugh are made of.
NEG = (negative(c).replace("older, wrinkles, weathered, crow's feet, sagging skin", "elderly")
       + f", neutral expression, calm face, blank stare, serene, {HAIR_NEG}")
G = lambda seed: torch.Generator("cuda").manual_seed(seed)
out = ROOT / "logs" / "audit"; out.mkdir(parents=True, exist_ok=True)
tiles, rows = [], []

def prompt(name, trigger=True):
    return ((f"{c['trigger']}, " if trigger else "") + f"close-up portrait photograph of {subject(c)} "
            f"{his_her(c, EXPR[name])}, {c['pos']}, wearing {c['signature'] if c['kind'] != 'player' else c['classes']['sage']['wardrobe']}, "
            f"plain dark background, candid documentary photograph, sharp focus")

def note(tag, name, img):
    """Read and gate one render; keep its numbers, and its picture only if gate 0 passes it."""
    ok, g = gate.check(img); fs = face.all(img); row = {"tag": tag, "expr": name, "gate": ok, "age_est": g["age_est"]}
    if len(fs) == 1:
        p = {x["label"]: x["score"] for x in fer(head_crop(img.convert("RGB"), fs[0].bbox, 1.4, 0.0))}
        row.update(arc=round(cos(hero, fs[0].normed_embedding), 3), shows=round(sum(p.get(k, 0) for k in SHOWN[name]), 3),
                   neutral=round(p.get("neutral", 0), 3), top=max(p, key=p.get))
        row["good"] = bool(ok and row["arc"] >= FACE_BAR and row["shows"] >= SHOW_BAR)
    rows.append(row); tiles.append(img.resize((256, 256)) if ok else Image.new("RGB", (256, 256), (70, 70, 70)))
    print(tag, name, {k: v for k, v in row.items() if k not in ("tag", "expr")}, flush=True)

def finish(cols):
    sheet = Image.new("RGB", (cols * 256, -(-len(tiles) // cols) * 256), "black")
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % cols) * 256, (i // cols) * 256))
    sheet.save(out / f"exprlab-{c['id']}-{mode}.jpg", quality=88)
    tags = list(dict.fromkeys(r["tag"] for r in rows)); summary = {}
    for t in tags:
        mine = [r for r in rows if r["tag"] == t]; read = [r for r in mine if "arc" in r]
        summary[t] = {"n": len(mine), "gate": sum(r["gate"] for r in mine), "good": sum(r.get("good", False) for r in mine),
                      "arc": round(sum(r["arc"] for r in read) / max(1, len(read)), 3),
                      "shown": sum(1 for r in read if r["shows"] >= SHOW_BAR),
                      "good_expr": sorted({r["expr"] for r in mine if r.get("good")})}
        print("SUMMARY", t, summary[t], flush=True)
    (out / f"exprlab-{c['id']}-{mode}.json").write_text(json.dumps({"rows": rows, "summary": summary}, indent=1))
    print("EXPRLAB DONE")

if mode in ("loras", "epochs"):
    if mode == "epochs":
        weight, files = 0.85, sorted(cdir(c, "lora").glob("lora-*.safetensors"))
    else:
        weight, files = float(sys.argv[3]), [pathlib.Path(p) for p in sys.argv[4:]]
    pipe = load_sdxl()
    for f in files:
        pipe.unload_lora_weights(); pipe.load_lora_weights(str(f), adapter_name="id")
        pipe.set_adapters(["id"], adapter_weights=[weight])
        tag = f"{f.parent.name}/{f.stem}@{weight}"
        for i, name in enumerate(EXPR):
            note(tag, name, pipe(prompt(name), negative_prompt=NEG, width=1024, height=1024, num_inference_steps=30,
                                 guidance_scale=6.0, generator=G(61500 + i)).images[0])
    finish(8)
elif mode == "repaint":
    pipe = load_sdxl(); paint = Long(StableDiffusionXLImg2ImgPipeline(**pipe.components))
    lora = cdir(c, "lora") / f"{c['trigger']}.safetensors"; SEEDS = int(os.environ.get("ROTN_LAB_SEEDS", "2"))
    pipe.load_lora_weights(str(lora), adapter_name="id")      # loaded once; a weight of 0 is the checkpoint alone
    def draw(name, seed, w):
        pipe.set_adapters(["id"], adapter_weights=[w])
        return pipe(prompt(name, bool(w)), negative_prompt=NEG, width=1024, height=1024, num_inference_steps=30,
                    guidance_scale=6.0, generator=G(seed)).images[0]
    def over(name, img, strength, seed):
        pipe.set_adapters(["id"], adapter_weights=[0.85])
        return paint(prompt(name), negative_prompt=NEG, image=img, strength=strength, num_inference_steps=30,
                     guidance_scale=6.0, generator=G(seed)).images[0]
    for s in range(SEEDS):
        for i, name in enumerate(EXPR):
            seed = 61500 + 10 * s + i
            base = draw(name, seed, 0); note("0 no lock", name, base)
            note("1 paint 0.40", name, over(name, base, 0.40, seed + 100))
            note("2 paint 0.50", name, over(name, base, 0.50, seed + 100))
            note("3 paint 0.45 then 0.30", name, over(name, over(name, base, 0.45, seed + 100), 0.30, seed + 200))
            note("4 lock at 0.35, then paint 0.40", name, over(name, draw(name, seed, 0.35), 0.40, seed + 100))
    finish(5 * len(EXPR))
elif mode == "iid":
    from instantid import InstantID, vendor, DRAFT_STEPS
    engine = InstantID(hero_img)
    def render(name, seed, scale, look, start, end):
        kw = dict(negative_prompt=NEG, width=1024, height=1024); engine.state["on"] = False
        draft = engine.draft(prompt(name, False), num_inference_steps=DRAFT_STEPS, guidance_scale=5.0, generator=G(seed), **kw).images[0]
        found = engine.face(draft)
        if found is None:
            return None
        box, kps = found
        engine.state.update(on=True, scale=0.0, look=look, mask=engine.head_mask(box, 1024, 1024))
        try:
            return engine.pipe(prompt(name, False), image=vendor.draw_kps(draft, kps), image_embeds=engine.emb,
                               controlnet_conditioning_scale=scale, control_guidance_start=start, control_guidance_end=end,
                               num_inference_steps=30, guidance_scale=5.0, generator=G(seed), **kw).images[0]
        finally:
            engine.state["on"] = False
    WAYS = {"A scale 0.25, no head picture": (0.25, 0.0, 0.0, 1.0), "B scale 0.8, identity for the first half": (0.8, 0.5, 0.0, 0.5),
            "C scale 0.8, identity from 30%": (0.8, 0.5, 0.3, 1.0), "D scale 0.5, no head picture, first 60%": (0.5, 0.0, 0.0, 0.6)}
    for tag, (scale, look, start, end) in WAYS.items():
        for i, name in enumerate(EXPR):
            img = render(name, 61700 + i, scale, look, start, end)
            if img is None:
                rows.append({"tag": tag, "expr": name, "gate": False}); tiles.append(Image.new("RGB", (256, 256), (20, 20, 20)))
                print(tag, name, "the draft shows no single face", flush=True); continue
            note(tag, name, img)
    finish(8)
elif mode == "iid2":
    # Way A of "iid" kept her face (0.59 to 0.69) and let four expressions through: the IdentityNet at a
    # quarter strength and no head picture (the picture is of her calm face). Here: how the yield moves
    # with that strength, and whether her lock, painted over lightly, lifts the match without calming the face.
    from instantid import InstantID, vendor, DRAFT_STEPS
    engine = InstantID(hero_img); SEEDS = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    paint = Long(StableDiffusionXLImg2ImgPipeline(**engine.draft.pipe.components))
    def render(name, seed, scale):
        kw = dict(negative_prompt=NEG, width=1024, height=1024); engine.state["on"] = False
        draft = engine.draft(prompt(name, False), num_inference_steps=DRAFT_STEPS, guidance_scale=5.0, generator=G(seed), **kw).images[0]
        found = engine.face(draft)
        if found is None:
            return None
        box, kps = found
        engine.state.update(on=True, scale=0.0, look=0.0, mask=engine.head_mask(box, 1024, 1024))
        try:
            return engine.pipe(prompt(name, False), image=vendor.draw_kps(draft, kps), image_embeds=engine.emb,
                               controlnet_conditioning_scale=scale, num_inference_steps=30, guidance_scale=5.0,
                               generator=G(seed), **kw).images[0]
        finally:
            engine.state["on"] = False
    lock = cdir(c, "lora") / f"{c['trigger']}.safetensors"
    for s in range(SEEDS):
        for i, name in enumerate(EXPR):
            seed = 61900 + 10 * s + i; kept = None
            for scale in (0.25, 0.35, 0.45):
                img = render(name, seed, scale)
                if img is None:
                    rows.append({"tag": f"identity {scale}", "expr": name, "gate": False})
                    tiles.append(Image.new("RGB", (256, 256), (20, 20, 20)))
                    print(f"identity {scale}", name, "the draft shows no single face", flush=True); continue
                note(f"identity {scale}", name, img)
                if scale == 0.25:
                    kept = img
            if kept is None:
                rows.append({"tag": "identity 0.25, then the lock at 0.25", "expr": name, "gate": False})
                tiles.append(Image.new("RGB", (256, 256), (20, 20, 20))); continue
            # The attention processors of the set engine stay in place with the engine off; the lock is a LoRA beside them.
            engine.draft.pipe.load_lora_weights(str(lock), adapter_name="id"); engine.draft.pipe.set_adapters(["id"], adapter_weights=[0.85])
            try:
                note("identity 0.25, then the lock at 0.25", name,
                     paint(prompt(name), negative_prompt=NEG, image=kept, strength=0.25, num_inference_steps=30,
                           guidance_scale=6.0, generator=G(seed + 100)).images[0])
            finally:
                engine.draft.pipe.unload_lora_weights()
    finish(4 * len(EXPR))
elif mode == "words":
    # No lock and no identity: what the checkpoint itself draws for each wording, read by both readers
    # (scripts/expr.py). The wording that shows most often is the one the set and the check should ask with.
    from expr import Reader, FAMILY, SHOWN
    WORDS = {"joy": ["smiling broadly with delight, eyes bright"],
             "laughter": ["laughing out loud, mouth wide open, eyes squeezed nearly shut"],
             "anger": ["furious, shouting angrily, teeth bared, brows knotted, glaring",
                       "scowling with rage, brows pulled low and together, jaw clenched, lips pressed thin"],
             "sorrow": ["crying, tears running down her cheeks, face crumpled in grief",
                        "weeping, eyes red and wet with tears, mouth turned down, brows drawn up in anguish"],
             "fear": ["terrified, staring at the camera with eyes wide with fear, brows raised and drawn together, mouth open in a gasp",
                      "screaming in terror, eyes wide, mouth wide open",
                      "frightened, wide fearful eyes, trembling parted lips, brows pinched upward"],
             "surprise": ["gasping in surprise, jaw dropped, eyebrows raised high, eyes wide open",
                          "shocked and amazed, mouth hanging open, eyebrows shot up, wide-eyed stare",
                          "a look of sudden astonishment, open-mouthed, wide eyes, raised eyebrows"],
             "contempt": ["a scornful sneer, one corner of her mouth pulled up, eyes narrowed, looking down her nose at the camera",
                          "a disgusted sneer, nose wrinkled, upper lip raised, glaring with disdain",
                          "smirking with disdain, one eyebrow raised, lip curled"],
             "tenderness": ["smiling softly and tenderly with her lips closed, eyes warm and gentle",
                            "a gentle loving closed-mouth smile, soft affectionate gaze, head tilted slightly"]}
    reader = Reader(); pipe = load_sdxl(); SEEDS = int(sys.argv[3]) if len(sys.argv) > 3 else 3; table = []
    for name, ways in WORDS.items():
        for wi, phrase in enumerate(ways):
            n = 0; ages = []
            for k in range(SEEDS):
                text = (f"close-up portrait photograph of {subject(c)} {his_her(c, phrase)}, {c['pos']}, wearing a plain high-necked "
                        f"long-sleeved top, plain dark background, candid documentary photograph, sharp focus")
                img = pipe(text, negative_prompt=NEG, width=1024, height=1024, num_inference_steps=30, guidance_scale=6.0,
                           generator=G(62100 + 100 * wi + 10 * k + list(WORDS).index(name))).images[0]
                ok, g = gate.check(img); fs = face.all(img); row = {"tag": f"{name} {wi + 1}", "expr": name, "gate": ok, "age_est": g["age_est"]}
                if len(fs) == 1:
                    row["shows"], row["reads"] = reader.shows(name, img, fs[0].bbox)
                    n += row["shows"] >= SHOWN; ages.append(g["age_est"])
                rows.append(row); tiles.append(img.resize((256, 256)) if ok else Image.new("RGB", (256, 256), (70, 70, 70)))
                print(name, wi + 1, {k2: v for k2, v in row.items() if k2 not in ("tag", "expr")}, flush=True)
            table.append((name, wi + 1, n, SEEDS, ages, phrase)); print("WORDS", name, wi + 1, f"shown {n} of {SEEDS}", "ages", ages, "|", phrase, flush=True)
    sheet = Image.new("RGB", (SEEDS * 256, len(table) * 256), "black")
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % SEEDS) * 256, (i // SEEDS) * 256))
    sheet.save(out / f"exprlab-{c['id']}-words.jpg", quality=88)
    (out / f"exprlab-{c['id']}-words.json").write_text(json.dumps({"rows": rows, "table": table}, indent=1))
    print("EXPRLAB DONE")
elif mode == "edit":
    # Her own pictures already hold her face: the hero crop and the two closest close-ups of her set.
    # The checkpoint alone (the lock at 0) redraws them toward the expression; the lock then goes over
    # the result lightly. A third way lets a weak lock take part in the redraw.
    pipe = load_sdxl(); paint = Long(StableDiffusionXLImg2ImgPipeline(**pipe.components))
    pipe.load_lora_weights(str(cdir(c, "lora") / f"{c['trigger']}.safetensors"), adapter_name="id")
    items = json.loads((cdir(c, "dataset") / "dataset.json").read_text())["items"]
    close = sorted((m for m in items if m.get("close") and m.get("arc")), key=lambda m: -m["arc"])[:2]
    sources = [("hero", hero_img.resize((1024, 1024)))] + [
        (m["file"], Image.open(cdir(c, "dataset", f"10_{c['trigger']}") / f"{m['file']}.png").convert("RGB")) for m in close]
    def redraw(name, img, strength, weight, seed):
        pipe.set_adapters(["id"], adapter_weights=[weight])
        return paint(prompt(name, weight > 0), negative_prompt=NEG, image=img, strength=strength, num_inference_steps=30,
                     guidance_scale=6.0, generator=G(seed)).images[0]
    for si, (label, src) in enumerate(sources):
        for i, name in enumerate(EXPR):
            seed = 61800 + 10 * si + i
            a = redraw(name, src, 0.50, 0.0, seed); note("1 redraw 0.50, no lock", name, a)
            note("2 redraw 0.50, then the lock at 0.30", name, redraw(name, a, 0.30, 0.85, seed + 100))
            b = redraw(name, src, 0.62, 0.0, seed); note("3 redraw 0.62, no lock", name, b)
            note("4 redraw 0.62, then the lock at 0.30", name, redraw(name, b, 0.30, 0.85, seed + 100))
            note("5 redraw 0.55 with the lock at 0.35", name, redraw(name, src, 0.55, 0.35, seed))
    finish(5 * len(EXPR))
else:
    sys.exit(__doc__)
