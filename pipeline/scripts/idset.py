"""Identity extension, steps 1 and 2: the body set and the expression set (art-bible 14, "Full identity").

The first lock holds a face. Its set was chosen on the face alone, so the body in it is whatever
the prompt happened to draw. These two sets are rendered with that lock and teach the retrained
lock the rest:
  body   24 full-body and three-quarter images in six outfits and varied poses. The dossier's look
         tokens (hair, skin, build, marks) are in every prompt and in no caption, as in the face
         set: what stays the same across the outfits is learned as the character, and what the
         caption names (outfit, pose, place) stays free. The build leads the prompt, and of the
         images that pass, those that fit the dossier's build best are the ones kept (body.py).
  expr   16 close-ups, two for each of eight named expressions. The caption names the expression.
         These are not drawn with the lock: it holds her calm face and shows a smile at most (in the
         pilot it gave 0 of 16 for all three characters). They are her own calm close-ups from the
         first set with the face moved to the expression of a driver face (livep.py, drivers.py):
         nothing is drawn again, so the face stays hers. ROTN_EXPR_SOURCE=engine is the route the
         audit tried first: the set engine with its head picture off and its IdentityNet turned
         down until the face moves, which gave Vidhi a smile, a laugh and anger and little else.
Every image passes gate 0, shows one figure, wears what its caption says and matches the hero at
her face set's own bars (common.set_bars: 0.60 for a close frame and 0.45 for a body shot where the
set engine drew her first set, 0.50 and 0.40 where the older engine did). An expression image must
also read as its expression and not as a calm face. What does not pass is left out: no bar moves.
The face of a body image is painted again at full size where it stands (refit.py), and that painted
face must clear the close-up bar as well as the whole image the body-shot bar: a body set of loose
small faces loosened the retrained lock's face at that size (02 Nila, 2026-12-10).
  bodyfix  does that to a body set made before the rule (the pilot's): each image's face is painted
           again and held to both bars; the first set is kept beside it as idset/body-v1.
ROTN_BODY_FIT=1 draws the body set so that it shows the body: fitted, fully covering outfits, whole
figures, and no image kept unless the figure runs at least to the hips (body.Shape.shows). Why:
10 Vidhi's first body set showed her from the waist up in loose shirts in most of its images, and
her retrained lock drew the same build as her first lock (AUDIT-IDENTITY-2026-12-10.md, 4.4).
ROTN_LAB=<name> writes the set to work/NN/lab/<name>/ for an audit run and leaves idset/ alone.
Usage: idset.py <id> body|expr|bodyfix"""
import json, random, shutil, sys, time, torch
from diffusers import StableDiffusionXLImg2ImgPipeline, StableDiffusionXLInpaintPipeline
from common import *
from refit import refit

c = character(sys.argv[1]); kind = sys.argv[2]; FIX = kind == "bodyfix"
if FIX:
    kind = "body"
if kind not in ("body", "expr"):
    sys.exit(__doc__)
lora = cdir(c, "lora") / f"{c['trigger']}.safetensors"
if not lora.exists():
    sys.exit("no locked LoRA")
N = int(os.environ.get("ROTN_IDSET_N", "24" if kind == "body" else "16"))
CLOSE, FAR = set_bars(c)                 # the first run's bars for her set's engine
LAB = os.environ.get("ROTN_LAB"); FIT = os.environ.get("ROTN_BODY_FIT", "1") != "0"      # the default since 2026-12-10 21:40 UTC
if LAB and FIX:
    sys.exit("bodyfix repairs the live set; it has no audit mode")
home = cdir(c, "lab", LAB) if LAB else cdir(c, "idset")
out = home / kind; out.mkdir(parents=True, exist_ok=True); dj = home / f"{kind}.json"; TAG = f" lab {LAB}" if LAB else ""
if not FIX:
    for stale in out.glob("*"):          # a run that was cut short starts clean: the tries replay the same seeds
        stale.unlink()
if kind == "body":
    pipe = load_sdxl(lora, 0.85); refine = Long(StableDiffusionXLImg2ImgPipeline(**pipe.components))
    inpaint = Long(StableDiffusionXLInpaintPipeline(**pipe.components))
gate, face, outfit = Gate(), Face(wide=kind == "expr"), Outfit(c)
hero_img = hero_face(c, face); hero_emb = face.embed(hero_img)[0]
v = variations(); t0 = time.time(); who = "man" if c["kind"] == "player" else "woman"
rng = random.Random(int(c["id"]) * 104729 + (1 if kind == "body" else 2))
LOOK = "attractive, healthy clear skin, well-groomed, fully clothed"
neg = f"{negative(c)}, {LOOK_NEG}, {HAIR_NEG}"
lost = {"gate": 0, "face": 0, "match": 0, "outfit": 0, "read": 0, "fit": 0, "cut": 0, "behind": 0}

def place(rng):
    return his_her(c, rng.choice(v["place"]).replace("%LAND%", c["land"] or "a nexus stone circle"))

def shot(text, w, h, seed, hires, neg=neg, keep=None):
    """One render; None when `keep` turns the draft down (so a draft that is no use costs no second pass)."""
    g = torch.Generator("cuda").manual_seed(seed)
    img = pipe(text, negative_prompt=neg, width=w, height=h, num_inference_steps=30, guidance_scale=5.0,
               generator=g).images[0]
    if keep is not None and not keep(img):
        return None
    if hires:   # a body shot's face is small: the pass every delivered body shot gets (anchors.py)
        img = refine(text, negative_prompt=neg, image=img.resize((w * 3 // 2, h * 3 // 2), Image.LANCZOS),
                     strength=0.35, num_inference_steps=30, guidance_scale=5.0, generator=g).images[0]
    return img

def passes(img, wear, bar):
    """The face record and its match to the hero, or None with the reason counted."""
    ok, g = gate.check(img)
    if not ok:
        lost["gate"] += 1; log(c, f"idset {kind} gate0 reject {g}"); return None
    found = face.all(img)
    if len(found) != 1:
        lost["face"] += 1; return None
    f = found[0]; arc = cos(hero_emb, f.normed_embedding)
    if arc < bar:
        lost["match"] += 1; return None
    if outfit.covered(img, f.bbox, not Outfit.SLEEVELESS.search(wear)) < Outfit.COVERED:
        lost["outfit"] += 1; return None
    return f, arc

def fitted(img, f, wear, seed):
    """The image with its face painted again, its face record and both matches; None when the painted
    face misses the close-up bar at full size or the whole image no longer passes."""
    # Half strength keeps the most of the picture; where that leaves the face short of the bar, a
    # stronger pass lets the lock draw more of it.
    for strength in (0.5, 0.65):
        new, square = refit(inpaint, c, img, f, seed, strength)
        e = face.embed(square)
        if e is not None and cos(hero_emb, e[0]) >= CLOSE:
            break
    else:
        lost["fit"] += 1; return None
    got = passes(new, wear, FAR)
    return None if got is None else (new, got[0], got[1], round(float(cos(hero_emb, e[0])), 3))

items = []
if FIX:
    old = json.loads(dj.read_text()); keep = cdir(c, "idset", "body-v1")
    if not any(keep.glob("*.png")):      # the first set, once
        for q in out.glob("*"):
            shutil.copy2(q, keep / q.name)
        shutil.copy2(dj, keep / "body.json")
    old = json.loads((keep / "body.json").read_text())      # a second run starts from the first set again
    for q in keep.glob("*.txt"):
        shutil.copy2(q, out / q.name)
    for m in old["items"]:
        src = keep / f"{m['file']}.png"; img = Image.open(src).convert("RGB"); f = face.find(img)
        done = None if f is None else fitted(img, f, m["wardrobe_text"], 60500 + m["try"])
        if done is None:
            for q in (out / f"{m['file']}.png", out / f"{m['file']}.txt"):
                q.unlink(missing_ok=True)
            continue
        new, f, arc, close = done; new.save(out / f"{m['file']}.png")
        items.append({**m, "arc_first": m["arc"], "arc": round(arc, 3), "arc_close": close})
    outfits = sorted({m["wardrobe"] for m in items}); before = [m["arc_first"] for m in items]; after = [m["arc"] for m in items]
    result = {**{k: old[k] for k in ("tries", "ref") if k in old}, "kept": len(items), "lost": lost, "outfits": len(outfits),
              "refit": True, "first_kept": old["kept"]}
    mean = lambda v: round(sum(v) / max(1, len(v)), 3)
    log(c, f"idset bodyfix: kept {len(items)} of {old['kept']} in {(time.time() - t0) / 60:.0f} min; lost {lost}; "
           f"match to hero at body size {mean(before)} before, {mean(after)} after; at full size "
           f"{mean([m['arc_close'] for m in items])} (bar {CLOSE}); {len(outfits)} outfits")
    N = old["kept"]; enough = len(items) >= 18 and len(outfits) >= 4
elif kind == "body":
    from body import Body, Shape, profile, apart, build_words, push, neck_taught, neck_cap, NECK_CAP, NECK_NEG, RATIOS
    body = Body(c); built = build_words(c); shape = Shape(); lost.update(neck=0)
    # The dossier's build named twice at the head of the prompt, and its opposite in the negative
    # (body.push): named once, Vidhi's "broad-shouldered solid build" came out slender in the pilot.
    lead, against = push(c); neg_b = f"{neg}, {against}" if against else neg
    # Necks (body.py): the stretched neck is named in the negative, and a kept image's neck is read.
    if neck_cap(c) == NECK_CAP:
        neg_b += f", {NECK_NEG}"
    OUTFITS = ["signature", "a simple long-sleeved linen travel outfit", "a loose long-sleeved silk tunic and wide trousers",
               "long-sleeved riding clothes", "a light summer dress with short sleeves and a round neckline",
               "a formal court gown with long sleeves and a high neckline"]
    POSES = ["standing relaxed, weight on one hip", "standing facing the camera, arms relaxed at her sides",
             "walking toward camera", "sitting on a stone ledge, legs crossed", "leaning against a wall, arms folded",
             "kneeling on one knee", "turning back mid-stride", "climbing stone steps", "standing with one hand on her hip",
             "stretching arms overhead", "crouching to touch the ground", "dancing, skirt in motion"]
    FRAMES = [("full body", (832, 1216)), ("three-quarter body", (896, 1152)), ("full body", (768, 1344)),
              ("low angle full body", (832, 1216))]
    if FIT:
        # Clothes that show the figure and cover it; the measuring outfit (body.MEASURE) is not among
        # them and neither is its pose, so the body check reads the lock on a picture it was not taught.
        OUTFITS = ["signature", "a fitted long-sleeved knit dress to the knee with a high neckline",
                   "a close-fitting high-necked long-sleeved sweater and a straight skirt to the knee",
                   "a fitted long-sleeved riding jacket buttoned to the collar and slim breeches",
                   "a light summer dress with short sleeves and a round neckline, fitted at the waist",
                   "a tailored long-sleeved shirt tucked into high-waisted slim trousers"]
        if c["kind"] == "player":
            OUTFITS = ["signature", "a fitted long-sleeved henley shirt and slim trousers",
                       "a close-fitting high-necked long-sleeved sweater and slim trousers",
                       "a fitted long-sleeved riding jacket buttoned to the collar and slim breeches",
                       "a tailored long-sleeved shirt tucked into slim trousers", "a simple long-sleeved linen travel outfit"]
        # Poses that keep the torso open to the camera: none folded, crouched or with the arms across it.
        POSES = ["standing relaxed, weight on one hip", "standing facing the camera, arms relaxed at her sides",
                 "walking toward camera", "sitting upright on a stone ledge, hands resting beside her",
                 "leaning one shoulder against a wall, hands clasped behind her back",
                 "climbing stone steps", "standing with one hand on her hip",
                 "standing in three-quarter view, hands clasped behind her back",
                 "standing side-on to the camera, looking over her shoulder"]
        FRAMES = [("full body", (832, 1216)), ("full body", (768, 1344))]      # those cut at the thigh are the three-quarter ones
        # The first lock was taught on faces and pulls every frame toward one: of Vidhi's 24 "full
        # body" and "three-quarter" images 19 were cut above the hips (tools/setshape.py). So the
        # portrait words of the house style give way to full-length ones, the cropped frame is named
        # in the negative, and a draft that does not run to the hips is dropped before its second pass.
        FULL_POS = ("full-length fashion photograph, 35mm lens, whole figure in frame from head to feet, soft flattering light, hyperrealistic, "
                    "smooth clear skin with natural texture, fine fabric weave, sharp focus")
        neg_b += ", cropped, close-up, head and shoulders portrait, half-length portrait, figure cut off at the waist"
    REACH = ("hips", "knees", "feet")
    # Light that changes the colour of skin (candles, moonlight, fire) is left out: the skin is to hold.
    LIGHTS = [c["light"] or "warm key light", "soft window light", "overcast diffuse light", "golden hour backlight"]
    # Extra images, so the ones that fit the build least could go. The fit was CLIP's, which the audit
    # found cannot tell builds apart, and each extra image costs over a minute beside a training: none
    # by default. An image with proportions far from the set's own middle is still dropped below.
    SPARE = int(os.environ.get("ROTN_BODY_SPARE", "0"))
    tries = 0; asked = {o: 0 for o in OUTFITS}
    while len(items) < N + SPARE and tries < N * 6:
        tries += 1
        per = {o: sum(1 for m in items if m["wardrobe"] == o) for o in OUTFITS}
        # The outfit with the fewest kept so far. One that keeps failing (a signature cut the outfit
        # read turns down) falls back in the queue, so it cannot use up every try.
        choice = min(OUTFITS, key=lambda o: per[o] + (asked[o] - per[o]) / 3); asked[choice] += 1
        frame, (w, h) = FRAMES[tries % len(FRAMES)]
        pose = his_her(c, rng.choice(POSES))
        if c["kind"] == "player":
            pose = pose.replace("skirt in motion", "coat in motion")
        pick = {"framing": frame, "pose": pose, "place": place(rng), "prop": "no prop", "light": rng.choice(LIGHTS),
                "wardrobe": choice, "wardrobe_text": wardrobe_text(c, choice, rng),
                "expression": rng.choice(["neutral", "soft smile", "serious"])}
        text = variation_prompt(c, pick)
        if lead:                          # right after the subject, where the prompt weighs most
            text = text.replace(f"{subject(c)}, ", f"{subject(c)}, {lead}, ", 1)
        if FIT:
            text = text.replace(HOUSE_POS, FULL_POS)
        img = shot(text, w, h, 60000 + tries, True, neg_b, (lambda d: shape.shows(d)[0] in REACH) if FIT else None)
        if img is None:                   # cut above the hips: not a picture of her body
            lost["cut"] += 1; continue
        got = passes(img, pick["wardrobe_text"], FAR)
        if got is None:
            continue
        reach, _, behind = shape.shows(img)
        if behind:                        # a view from behind: the outfit read cannot vouch for its back
            lost["behind"] += 1; continue
        if FIT and reach not in REACH:
            lost["cut"] += 1; continue
        done = fitted(img, got[0], pick["wardrobe_text"], 60500 + tries)
        if done is None:
            continue
        img, f, arc, close = done
        fine, nk = neck_taught(c, shape, img, f)
        if not fine:                      # a neck over what may be taught (body.NECK_TEACH): the lock would draw it longer still
            lost["neck"] += 1; continue
        name = f"{c['id']}-body-{len(items) + 1:03d}"
        img.save(out / f"{name}.png"); (out / f"{name}.txt").write_text(caption(c, pick))
        print(f"kept {len(items) + 1} at try {tries}: {choice[:30]} | {reach} | lost {lost}", flush=True)
        items.append({"file": name, "arc": round(arc, 3), "arc_first": round(got[1], 3), "arc_close": close, "try": tries,
                      "neck": nk, "read": body.read(img, f), "shows": reach, **pick})
    # "The same body": an image whose proportions sit far from the set's own middle goes first (down
    # to three quarters of the set at most). The spares go next: the ones that fit the dossier's
    # build least, or, where the dossier names none, the ones furthest from the middle.
    ref = profile([m["read"] for m in items])
    def off(m):
        return max((v for k, v in apart(m["read"], ref).items() if k != "build"), default=0.0) if m["read"] else 0.0
    def drop(m):
        items.remove(m); (out / f"{m['file']}.png").unlink(); (out / f"{m['file']}.txt").unlink()
    for m in sorted(items, key=off, reverse=True):
        if off(m) <= 0.25 or len(items) <= N * 3 // 4:
            break
        drop(m)
    fit = lambda m: (m["read"] or {}).get("own", 1.0) if built else -off(m)
    for m in sorted(items, key=fit):
        if len(items) <= N:
            break
        drop(m)
    ref = profile([m["read"] for m in items])
    outfits = sorted({m["wardrobe"] for m in items})
    result = {"kept": len(items), "tries": tries, "lost": lost, "outfits": len(outfits), "ref": ref, "refit": True,
              "fit": FIT}
    log(c, f"idset body{TAG}{' (fitted)' if FIT else ''}: kept {len(items)}/{N} after {tries} tries in {(time.time() - t0) / 60:.0f} min; "
           f"{len(outfits)} outfits; lost {lost}; "
           + ", ".join(f"{k} {ref[k]} (spread {ref[k + '_spread']}, n {ref[k + '_n']})" for k in RATIOS if k in ref)
           + (f"; fit to '{built}' {ref.get('own')}" if built else "; the dossier names no build"))
    enough = len(items) >= N * 3 // 4 and len(outfits) >= 4
else:
    from expr import EXPR, Reader, SHOWN, expressive
    reader = Reader(); PER = max(1, N // len(EXPR)); tries = 0; short = {}; steps = {}
    lost.update(shown=0, moved=0)
    SOURCE = os.environ.get("ROTN_EXPR_SOURCE", "livep")
    if SOURCE == "livep":
        # Her own calm close-ups, each with its face moved to an expression (livep.py). The picture
        # around the face, and so the outfit its caption names, is the source's and passed the set's
        # reads when it was kept; the moved face has to pass gate 0, still be hers at the close-up
        # bar and show the expression to the readers.
        import re
        from livep import Mover
        from body import Shape, neck_ok, hero_source
        mover = Mover(); lib = MODELS / "liveportrait" / "drivers"; shape = Shape(); lost.update(neck=0)
        drivers = {}
        for d in json.loads((lib / "drivers.json").read_text())["drivers"]:
            if (lib / d["file"]).exists():      # a driver the lead's eye turned down has been deleted
                drivers.setdefault(d["expression"], []).append(lib / d["file"])
        said_as = re.compile(r", [a-z -]+ expression,")
        sources = []
        for q in sorted(cdir(c, "dataset").glob("10_*/*.png")):
            img = Image.open(q).convert("RGB"); fs = face.all(img)
            if len(fs) != 1 or not q.with_suffix(".txt").exists():
                continue
            f = fs[0]; width = float(f.bbox[2] - f.bbox[0])
            yaw = abs(float(f.pose[1])) if getattr(f, "pose", None) is not None else 0.0
            a, _ = reader.probs(img, f.bbox)
            if width < 0.15 * img.width or yaw > 25 or a.get("neutral", 0.0) < 0.5:
                continue                        # a near, frontal, calm face: what a move starts from
            if not neck_ok(c, shape, img, f)[0]:
                lost["neck"] += 1; continue     # a moved picture keeps its source's neck
            sources.append((float(cos(hero_emb, f.normed_embedding)), q))
        sources = [q for _, q in sorted(sources, reverse=True)][:12]
        log(c, f"idset expr: {len(sources)} calm close-ups to move; drivers " + str({k: len(v) for k, v in drivers.items()}))
        # The match to her calm hero falls as a face moves, even when the picture is her own: Vidhi's two
        # best close-ups sat at 0.77 and 0.78, and with a broad smile moved onto them at full strength
        # at 0.52 to 0.60 (her bar: 0.60). So each picture is moved as far as it can go and still clear
        # her bar: full strength first, then less. Her hero crop is the first source of every
        # expression (it starts at 1.0, so it carries the strongest moves); the second image of an
        # expression comes from her close-ups in turn.
        STRENGTHS = (1.0, 0.85, 0.7, 0.55)
        hero_png, hero_neck = hero_source(c, shape, face)       # the tighter cut where the hero's neck reads long
        if hero_png.name != "hero-face.png":
            log(c, f"idset expr: the hero's neck reads {hero_neck}; the tighter hero cut is the source")
        hero_cap = (f"{c['trigger']}, close-up head and shoulders photograph of {live_subject(c)}, facing the camera, "
                    f"calm expression, {LOOK_POS}, {c['heritage']} face")             # hero_set.py's caption
        count = {"tries": 0}
        def moved(src, driver, name):
            """(image, match, shows, reads, strength) of the strongest move of this picture that is still
            hers at the bar and shows the expression, or None."""
            for st in STRENGTHS:
                count["tries"] += 1; img = mover.move(src, driver, st)
                if img is None:
                    lost["moved"] += 1; return None
                ok, g = gate.check(img)
                if not ok:
                    lost["gate"] += 1; log(c, f"idset expr gate0 reject {name} {g}"); continue
                found = face.all(img)
                if len(found) != 1:
                    lost["face"] += 1; continue
                f = found[0]; arc = float(cos(hero_emb, f.normed_embedding)); shows, tops = reader.shows(name, img, f.bbox)
                if shows < SHOWN:                  # a smaller move would show still less
                    lost["shown"] += 1; return None
                if arc < CLOSE:
                    lost["match"] += 1; continue
                return img, arc, shows, tops, st
            return None
        for i, (name, phrase) in enumerate(EXPR.items()):
            kept = 0; steps[name] = []; said = his_her(c, phrase); ds = drivers.get(name, [])
            turn = sources[i % max(1, len(sources)):] + sources[:i % max(1, len(sources))]
            close = [(q, q.with_suffix(".txt").read_text()) for q in turn[:6]]
            used = set()
            for slot in range(PER):
                pool = [(hero_png, hero_cap)] + close if slot == 0 else close + [(hero_png, hero_cap)]
                done = None
                for src, text in pool:
                    if src in used:
                        continue
                    for driver in ds[slot % max(1, len(ds)):] + ds[:slot % max(1, len(ds))]:
                        done = moved(src, driver, name)
                        if done:
                            break
                    if done:
                        break
                if not done:
                    continue
                img, arc, shows, tops, st = done; steps[name].append(st); used.add(src)
                cap = said_as.sub(f", {said},", text, count=1) if said_as.search(text) else text.replace(", wearing ", f", {said}, wearing ", 1)
                kept += 1; fn = f"{c['id']}-expr-{name}-{kept}"
                img.save(out / f"{fn}.png"); (out / f"{fn}.txt").write_text(cap)
                items.append({"file": fn, "expression": name, "arc": round(arc, 3), "shows": shows, "reads": tops,
                              "source": src.stem, "driver": driver.name, "move": st})
            if kept < PER:
                short[name] = kept
        tries = count["tries"]
    else:
        from instantid import InstantID
        engine = InstantID(hero_img); engine.state["look"] = 0.0        # no head picture: it is of her calm face
        neg_x = f"{expressive(negative(c))}, {LOOK_NEG}, {HAIR_NEG}"
        # Plain covered clothes, so the outfit read has something to read on a close frame and a caption
        # never names a cut the picture does not show. The signature stays in the face and body sets.
        WEAR = ["a plain high-necked long-sleeved wool sweater", "a long-sleeved linen shirt buttoned to the collar",
                "a long-sleeved travel coat closed at the neck", "a high-necked long-sleeved silk tunic"]
        TRIES = int(os.environ.get("ROTN_EXPR_TRIES", "10"))
        for name, phrase in EXPR.items():
            kept = 0; scale = 0.35; steps[name] = []
            for t in range(TRIES):
                if kept >= PER:
                    break
                tries += 1; steps[name].append(scale)
                # Head and shoulders, not a tight close-up: a face that fills the frame is missed by the detector.
                frame, (w, h) = "head and shoulders portrait", ((896, 1152), (1024, 1024))[t % 2]
                wear = rng.choice(WEAR); spot = place(rng); light = rng.choice(v["light"][1:5])
                said = his_her(c, phrase)
                cap = (f"{c['trigger']}, {frame} photograph of {live_subject(c)}, {said}, wearing {wear}, "
                       f"in {spot}, {light}, {LOOK}, {c['heritage']} face")
                text = (f"{frame} photograph of {subject(c)} {said}, {c['pos']}, wearing {wear}, in {spot}, {light}, "
                        f"{LOOK}, {c['heritage']} face, candid documentary photograph, sharp focus")
                img = engine.render(text, neg_x, w, h, 61000 + tries, scale=scale, guidance=5.0)
                if not img:                       # the draft showed no single face
                    lost["face"] += 1; continue
                ok, g = gate.check(img)
                if not ok:
                    lost["gate"] += 1; log(c, f"idset expr gate0 reject {name} {g}"); continue
                found = face.all(img)
                if len(found) != 1:
                    lost["face"] += 1; continue
                f = found[0]; arc = float(cos(hero_emb, f.normed_embedding)); shows, tops = reader.shows(name, img, f.bbox)
                # The next try's strength, from this one: more identity when the face was lost and the
                # expression held, less when the face held and the expression did not.
                if arc < CLOSE and shows >= SHOWN:
                    scale = min(0.55, round(scale + 0.10, 2))
                elif arc >= CLOSE and shows < SHOWN:
                    scale = max(0.15, round(scale - 0.10, 2))
                if arc < CLOSE:
                    lost["match"] += 1; continue
                if shows < SHOWN:
                    lost["shown"] += 1; continue
                if outfit.covered(img, f.bbox, True) < Outfit.COVERED:
                    lost["outfit"] += 1; continue
                kept += 1; fn = f"{c['id']}-expr-{name}-{kept}"
                img.save(out / f"{fn}.png"); (out / f"{fn}.txt").write_text(cap)
                items.append({"file": fn, "expression": name, "arc": round(arc, 3), "shows": shows, "reads": tops, "try": tries,
                              "identity": steps[name][-1]})
            if kept < PER:
                short[name] = kept
    names = sorted({m["expression"] for m in items})
    result = {"kept": len(items), "tries": tries, "lost": lost, "short": short, "expressions": names, "strengths": steps,
              "source": SOURCE}
    arcs = [m["arc"] for m in items]
    log(c, f"idset expr{TAG} ({SOURCE}): kept {len(items)}/{PER * len(EXPR)} after {tries} tries in {(time.time() - t0) / 60:.0f} min; "
           f"{len(names)} of {len(EXPR)} expressions ({', '.join(names) or 'none'}); lost {lost}; short of {PER}: {short or 'none'}; "
           "match to hero " + (f"{min(arcs)}-{max(arcs)}" if arcs else "n/a"))
    # A set that shows fewer than four expressions would teach the lock little more than it has, and
    # an empty one nothing: the character stops here and keeps her first lock (the pilot trained on).
    enough = len(names) >= 4
contact_sheet(sorted(out.glob("*.png")), cdir(c, "review") / f"{'lab-' + LAB + '-' if LAB else ''}idset-{kind}-sheet.jpg")
if not enough:
    (home / f"{kind}-failed.json").write_text(json.dumps({**result, "items": items}, indent=1))
    print(f"{kind} set too small, too few outfits or too few expressions", file=sys.stderr); sys.exit(3)
dj.write_text(json.dumps({**result, "minutes": round((time.time() - t0) / 60, 1), "items": items}, indent=1))
