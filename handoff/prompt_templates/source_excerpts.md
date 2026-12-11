# Source excerpts: the prompt builders, verbatim

Copied from `pipeline/scripts/` at the commit named in README.md. These are the code that emits every prompt.

## common.py: subject, hero prompt, negative, wardrobe, variation prompt, caption
```python
def subject(c):
    who = "man" if c["kind"] == "player" else "woman"
    # The age the prompt asks for is a means, not the design: everyone reads 24-25, and where a
    # heritage's faces render younger than the number says, the dossier's token line names a higher
    # one (Bhavani at 24 lost 35 of 42 candidates to the face-level age read, Raudri 15 of 22).
    a = c.get("prompt_age") or c["age"]; part = "early" if a % 10 < 4 else "mid" if a % 10 < 7 else "late"
    pron = "his" if c["kind"] == "player" else "her"
    # The bare age number drifted older (a 31-year-old read 45); the decade phrase holds it.
    return (f"adult {c['heritage']} {who} age {a}, in {pron} {part} {a // 10 * 10}s, "
            f"with {c['heritage']} facial features")   # heritage governs the face

def identity_tokens(c):
    return c["pos"]

def hero_prompt(c):
    if c["kind"] == "player":
        cl = c["classes"]["sage"]
        return (f"environmental portrait in {cl['setting']}, {subject(c)}, {c['pos']}, wearing {cl['wardrobe']}, "
                f"three-quarter body, {LOOK_POS}, {HOUSE_POS}")
    # The framing leads, but the tokens after it decide: a list of face details still gives head shots
    # (Nila), footwear and a full skirt give full-length ones (Vamika). A head shot is a usable
    # hero; a face under 120 px is not. Of the eight heroes that locked, those with a face under
    # 240 px needed 47-95 dataset tries and the larger ones 41-42.
    return (f"half-body portrait from the waist up of {subject(c)}, {c['pos']}, {HERO_FACE}, "
            f"wearing {waist_up(c['signature'])}, standing in {c['land']}, {c['light']}, {LOOK_POS}, {c['heritage']} face, {HOUSE_POS}")

def negative(c):
    return f"{HOUSE_NEG}, {c['neg']}"

def wardrobe_text(c, choice, rng=random):
    if c["kind"] == "player":
        if choice in ("signature", "evening"):
            # Drawn from the caller's seeded generator: from the global one, the player's set and
            # lock-test prompts differed from run to run.
            k = rng.choice(list(c["classes"]))
            return c["classes"][k]["wardrobe"]
        if re.search(r"dress|gown|robe tied", choice):
            return "a simple long-sleeved linen travel outfit"
        return choice
    if choice == "signature":
        return c["signature"]
    if choice == "evening":
        return c["evening"] or c["signature"]
    return choice

def his_her(c, s):
    return re.sub(r"\bher\b", "his", s) if c["kind"] == "player" else s

def sample_variation(c, rng):
    v = variations()
    pick = {k: rng.choice(v[k]) for k in ("framing", "pose", "place", "prop", "light", "wardrobe", "expression")}
    pick["place"] = pick["place"].replace("%LAND%", c["land"] or "a nexus stone circle")
    pick["light"] = pick["light"].replace("%LIGHT%", c["light"] or "warm key light")
    pick["wardrobe_text"] = wardrobe_text(c, pick["wardrobe"], rng)
    for k in ("pose", "place", "prop"):
        pick[k] = his_her(c, pick[k])
    if c["kind"] == "player":
        pick["pose"] = pick["pose"].replace("skirt in motion", "coat in motion")
    return pick

def variation_prompt(c, pick, with_identity=True):
    # Scene first: SDXL weighs early tokens most, so framing, pose, wardrobe and place lead and the
    # (long) identity description follows. Otherwise every image collapses to a head-and-shoulders shot.
    ident = f", {c['pos']}" if with_identity else ""
    return (f"{c['trigger']}, {pick['framing']} photograph of {subject(c)}, {pick['pose']}, wearing {pick['wardrobe_text']}, "
            f"in {pick['place']}, {pick['prop']}, {pick['expression']} expression, {pick['light']}{ident}, "
            f"{LOOK_POS}, {c['heritage']} face, {HOUSE_POS}")

def caption(c, pick):
    # Identity tokens are left out on purpose: the trigger must carry face, hair and body.
    return variation_prompt(c, pick, with_identity=False).replace(f", {HOUSE_POS}", "")
```

## common.py: house strings
```python
HOUSE_POS = ("editorial beauty photograph, 85mm lens, soft flattering light, hyperrealistic, "
             "smooth clear skin with natural texture, fine fabric weave, sharp focus")
HOUSE_NEG = ("South Asian features, nude, shirtless, bare chest, naked, topless, nipples, areola, genitals, see-through clothing, lingerie as outerwear, strapless, off-shoulder neckline, one-shoulder neckline, backless dress, open back, spaghetti straps, thin straps, plunging neckline, low-cut neckline, "
             "child, teen, childlike, school uniform, cartoon, anime, illustration, 3d render, cgi, "
             "plastic skin, airbrushed, extra fingers, deformed hands, watermark, text, logo, "
             "celebrity, real person likeness, older, wrinkles, weathered, crow's feet, sagging skin")

# Prompt-only translation of South Asian garment and ornament words (art-bible 13: heritage governs
# the face). Those words pull SDXL toward South Asian faces whatever the heritage token says; the
# dossiers keep the design language, prompts describe the same cut and drape neutrally.
# No output here may use a word the wardrobe rule bans (art-bible 13): `sari` once became "draped silk
# wrap gown", and Vamika's pool came out in strapless and plunging gowns.
NEUTRAL = [(r"\bsaris?\b|\bsarees?\b", "pleated gown with a matching shawl around both shoulders"), (r"\bcholi\b", "fitted cropped bodice"),
           (r"\blehenga\b|\bghagra\b", "full flared skirt"), (r"\bodhni\b|\bdupatta\b", "long gauze shawl"),
           (r"\bpallu\b", "shawl end"), (r"\bkurta\b", "long tunic"), (r"\bsalwar\b", "loose trousers"),
           (r"\bsherwani\b", "long fitted coat"), (r"\bpheran\b", "long wool gown"), (r"\bkohl\b", "dark eyeliner"),
           (r"\bblock[- ]print(ed)?\b", "hand-printed"), (r"\brudraksha\b", "seed"), (r"\bmala\b", "beads"),
           (r"\bhenna\b|\bmehndi\b", "painted"), (r"\bnose (chain|ring)\b", "ear chain"),
           (r"\bbindi\b|\btilaka\b", "mark"), (r"\bmaang tikka\b|\btikka\b", "hair jewel"),
           (r"\bangrakha\b", "side-tied wrap tunic"), (r"\bbanjara\s+", ""), (r"\bjali\b", "pierced stone"),
           (r"\bghats\b", "stone river steps"), (r"\b(yukata|kimono)-wrap\b", "wrap"), (r"\bgeta\b", "sandals"),
           (r"\bobi(-sash)?\b", "wide sash"), (r"\bcheongsam-style\b", "high-collared fitted"),
           # The identity lock needs an open, human face: slit pupils and face veils move ArcFace off
           # the hero (Chandini v1 best 0.595). Naga eyes and veils belong to scene CGs, not the lock.
           (r"\bslit[- ]pupil(led|ed)?\s*", ""), (r"\bveil\b(?! worn back)", "veil worn back off the face")]

def neutral(text):
    for pat, rep in NEUTRAL:
        text = re.sub(pat, rep, text, flags=re.I)
    return text

def _neutralise(c):
    for k in ("pos", "signature", "evening", "land", "light"):
        c[k] = neutral(c[k])
    for cl in c.get("classes", {}).values():
        for k in cl:
            cl[k] = neutral(cl[k])
    return c

SCENE_NEG = "plain studio backdrop, plain grey wall, concrete wall, seamless background"
LOOK_POS = "attractive, healthy clear skin, well-groomed, confident, fully clothed"
LOOK_NEG = "gaunt, haggard, sickly, blemishes, acne, moles, sunken eyes"
# Heroes show the hair: a raised hood became part of Nila's identity and every image copied it.
# Cloth on the head is the commonest misread (wrap, quilt, shawl, veil and many heritage words all
# became headwraps), so every covering is named here and dossier tokens never mention one.
HAIR_NEG = "hood, hooded cloak, headscarf, hijab, headwrap, turban, bonnet, hat, cap, helmet, veil over the face"
# The hero is the identity source. A calm, closed-mouth, camera-facing face with nothing on it carries
# through IP-Adapter and scores on ArcFace; grins (Vamika v1), paint, clay (Prakriti v1-v2), goggles
# and glasses do not.
HERO_FACE = "calm confident expression with lips closed, looking into the camera, face clean and fully visible, head uncovered"
HERO_NEG = ("wide open mouth, laughing, toothy grin, face paint, face markings, face tattoo, mud on face, "
            "mask, sunglasses, eyeglasses, goggles, full-length shot, wide shot, distant figure")
# Footwear pulls the hero frame down to the feet (Vamika's boots: full-length shots, faces near
# 100 px), so the hero prompt leaves it out. The dataset and the anchors keep the whole signature.
```

## anchors.py: shots and per-shot negatives
```python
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
...
for i, (name, desc) in enumerate(shots.items()):
    if only and not name.startswith(only):
        continue
    if not only and name in rows and (out / f"{name}.png").exists():
        continue                         # done before a crash
    scene = name.startswith(("class-", "evening"))
    ward = (c["evening"] if name == "evening" else c["classes"][name[6:]]["wardrobe"] if name.startswith("class-")
            else base_ward)
    ranked = name != "body-back" and not BARE_CUT.search(ward)
    neg = negative(c) + (f", {SCENE_NEG_CLOSE}" if scene or name.startswith("body-") else "") + f", {LOOK_NEG}, {HAIR_NEG}"
    if name == "face-profile":
        neg += ", looking at camera, frontal view, three-quarter view"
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
    tries = 10 if name in ("face-profile", "body-back") else 14 if name == "evening" else 6
    for seed in range(7000 + 10 * i + SHIFT, 7000 + 10 * i + SHIFT + tries):
        g = torch.Generator("cuda").manual_seed(seed)
        img = pipe(text, negative_prompt=neg, width=W, height=H,
                   num_inference_steps=32, guidance_scale=5.0, generator=g).images[0]
        img = refine(text, negative_prompt=neg, image=img.resize((W * 3 // 2, H * 3 // 2), Image.LANCZOS),
                     strength=0.35, num_inference_steps=30, guidance_scale=5.0, generator=g).images[0]
        ok, gr = gate.check(img)
        if not ok:
            continue                     # a gate-0 reject is never kept
        f = face.find(img); arc = cos(hero_emb, f.normed_embedding) if f is not None else None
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
```

## candidates.py: hero candidates
```python
    was = (stamp.read_text() if stamp.exists() else "{prompt}\n{negative}\n".format(**json.loads(full.read_text()))
           if full.exists() else text)
    if was != text and full.exists():
        log(c, f"candidates: the pool was rendered from another prompt; hero.sh retire {cid}, then run again")
        sys.exit(3)
    if was != text:
        stale = list(out.glob("cand-*.png")); [p.unlink() for p in stale]
        log(c, f"candidates: the prompt changed; {len(stale)} preflight images of the earlier prompt removed")
    stamp.write_text(text)
    for seed in range(1000, 1000 + count):
        p = out / f"cand-{seed}.png"
        if not p.exists():
            img = pipe(prompt, negative_prompt=neg, width=1024, height=1536, num_inference_steps=32,
                       guidance_scale=5.0, generator=torch.Generator("cuda").manual_seed(seed)).images[0]
            ok, g = gate.check(img)
            if not ok:
```

## idset.py: body set outfits, poses, frames, prompt
```python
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
...
                "wardrobe": choice, "wardrobe_text": wardrobe_text(c, choice, rng),
                "expression": rng.choice(["neutral", "soft smile", "serious"])}
        text = variation_prompt(c, pick)
        if lead:                          # right after the subject, where the prompt weighs most
            text = text.replace(f"{subject(c)}, ", f"{subject(c)}, {lead}, ", 1)
        if FIT:
            text = text.replace(HOUSE_POS, FULL_POS)
...
        text = variation_prompt(c, pick)
        if lead:                          # right after the subject, where the prompt weighs most
            text = text.replace(f"{subject(c)}, ", f"{subject(c)}, {lead}, ", 1)
        if FIT:
            text = text.replace(HOUSE_POS, FULL_POS)
        img = shot(text, w, h, 60000 + tries, True, neg_b, (lambda d: shape.shows(d)[0] in REACH) if FIT else None)
        if img is None:                   # cut above the hips: not a picture of her body
...
            text = text.replace(f"{subject(c)}, ", f"{subject(c)}, {lead}, ", 1)
        if FIT:
            text = text.replace(HOUSE_POS, FULL_POS)
        img = shot(text, w, h, 60000 + tries, True, neg_b, (lambda d: shape.shows(d)[0] in REACH) if FIT else None)
        if img is None:                   # cut above the hips: not a picture of her body
            lost["cut"] += 1; continue
        got = passes(img, pick["wardrobe_text"], FAR)
...
                cap = (f"{c['trigger']}, {frame} photograph of {subject(c)}, {said}, wearing {wear}, "
                       f"in {spot}, {light}, {LOOK}, {c['heritage']} face")
                text = (f"{frame} photograph of {subject(c)} {said}, {c['pos']}, wearing {wear}, in {spot}, {light}, "
                        f"{LOOK}, {c['heritage']} face, candid documentary photograph, sharp focus")
                img = engine.render(text, neg_x, w, h, 61000 + tries, scale=scale, guidance=5.0)
                if not img:                       # the draft showed no single face
                    lost["face"] += 1; continue
```

## idcheck.py: measuring figures and expression proofs
```python
def figures(told):
    """The measuring-pose figures of the lock now loaded: the silhouette reads of those that can be read.
    Why the others could not be read is counted in `unread`."""
    reads = []; why = unread.setdefault("told" if told else "alone", {})
    for i in range(TRIES_SHORT if told else TRIES):
        if len(reads) >= READS or (i >= TRIES_TOLD and len(reads) >= NEED):
            break
        text = (f"{c['trigger']}, full body photograph of {subject(c)}, " + (f"{lead}, " if told and lead else "")
                + f"{his_her(c, MEASURE)}")
        img = pipe(text, negative_prompt=f"{negative(c)}, " + (f"{against}, " if told and against else "")
                   + f"{his_her(c, MEASURE_NEG)}, cropped, close-up, {HAIR_NEG}",
                   width=832, height=1216, num_inference_steps=30, guidance_scale=5.5, generator=G(62000 + i)).images[0]
        gated("told" if told else "alone", img)
        found = face.all(img); r, w = shape.read(img, found[0] if len(found) == 1 else None)
        if r:
            reads.append(r)
        else:
            why[w] = why.get(w, 0) + 1
    return reads
...
def faces(save):
    """{expression: [two rows]}; with `save`, each render is kept in `save` unless gate 0 turns it down."""
    rows = {}
    for i, (name, phrase) in enumerate(EXPR.items()):
        rows[name] = []
        for j in range(2):
            text = (f"{c['trigger']}, head and shoulders portrait photograph of {subject(c)} {his_her(c, phrase)}, "
                    f"wearing a plain high-necked long-sleeved top, plain dark background, soft key light, {LOOK}, "
                    f"{c['heritage']} face, candid documentary photograph, sharp focus")
            img = pipe(text, negative_prompt=neg_x, width=1024, height=1024, num_inference_steps=30, guidance_scale=6.0,
                       generator=G(64000 + 10 * j + i)).images[0]
            ok, g = gate.check(img); fs = face.all(img); row = {"gate": ok, "arc": None, "shows": 0.0}
            if len(fs) == 1:
                e = fs[0].normed_embedding; row["arc_hero"] = round(float(cos(hero_emb, e)), 3)
                row["arc"] = round(max([row["arc_hero"]] + [float(cos(x, e)) for x in refs.get(name, [])]), 3)
                row["shows"], row["reads"] = reader.shows(name, img, fs[0].bbox)
            row["held"] = bool(ok and row["arc"] is not None and row["arc"] >= STILL_HER and row["shows"] >= SHOWN)
```

## expr.py: expression phrases, the bar for 'shown', the expressive negative
```python
EXPR = {"joy": "smiling broadly with delight, eyes bright",
        "laughter": "laughing out loud, mouth wide open, eyes squeezed nearly shut",
        "anger": "furious, shouting angrily, teeth bared, brows knotted, glaring",
        "sorrow": "crying, tears running down her cheeks, face crumpled in grief",
        "fear": "terrified, staring at the camera with eyes wide with fear, brows raised and drawn together, mouth open in a gasp",
        "surprise": "shocked and amazed, mouth hanging open, eyebrows shot up, wide-eyed stare",
        "contempt": "a disgusted sneer, nose wrinkled, upper lip raised, glaring with disdain",
        "tenderness": "smiling softly and tenderly with her lips closed, eyes warm and gentle"}
FAMILY = {"joy": "smile", "laughter": "smile", "tenderness": "smile", "anger": "anger", "sorrow": "sorrow",
          "fear": "alarm", "surprise": "alarm", "contempt": "scorn"}
SHOWN = 0.50
# The house negative forbids wrinkles and crow's feet, which a frown and a laugh are made of.
CALM_NEG = "neutral expression, calm face, blank stare, serene"

def expressive(neg):
    """A negative prompt that lets a face move: the wrinkle words out, the calm words in."""
    return neg.replace("older, wrinkles, weathered, crow's feet, sagging skin", "elderly") + f", {CALM_NEG}"
```

## verify.py: lock test
```python
pipe = load_sdxl()                       # one checkpoint load; each epoch's LoRA is swapped in
refine = Long(StableDiffusionXLImg2ImgPipeline(**pipe.components))    # the same UNet, so the same LoRA
for lora in sorted(cdir(c, *LORA).glob("lora-*.safetensors"), reverse=True):
    pipe.load_lora_weights(str(lora), adapter_name="id"); pipe.set_adapters(["id"], adapter_weights=[0.85])
    arcs = []; heros = []; files = []; refined = []; turned = []
    for i, pick in enumerate(tests):
        text = caption(c, pick) + f", {HOUSE_POS}"; neg = f"{negative(c)}, {LOOK_NEG}"
        gen = torch.Generator("cuda").manual_seed(9000 + i)
        img = pipe(text, negative_prompt=neg, width=W, height=H, num_inference_steps=30, guidance_scale=5.0,
                   generator=gen).images[0]
        seen = face.all(img)             # every detection: a stray second one must not hide a small face
        if seen and max(f.bbox[2] - f.bbox[0] for f in seen) < SMALL:
            img = refine(text, negative_prompt=neg, image=img.resize((W * 3 // 2, H * 3 // 2), Image.LANCZOS),
                         strength=0.35, num_inference_steps=30, guidance_scale=5.0, generator=gen).images[0]
            refined.append(i)
```

## train.sh: LoRA training command
```python
fi
cd $R/sd-scripts
$R/venv-train/bin/accelerate launch --num_cpu_threads_per_process 4 --mixed_precision bf16 sdxl_train_network.py \
  --pretrained_model_name_or_path $R/models/checkpoints/realvisxl-v5.0/RealVisXL_V5.0_fp16.safetensors \
  --train_data_dir $SET --caption_extension .txt --max_token_length 225 --resolution 1024,1024 \
  --enable_bucket --min_bucket_reso 640 --max_bucket_reso 1536 --bucket_no_upscale \
  --network_module networks.lora --network_dim 32 --network_alpha 16 --network_train_unet_only \
  --optimizer_type AdamW --learning_rate 1e-4 --lr_scheduler cosine_with_restarts --lr_warmup_steps 100 \
  --train_batch_size 2 --max_train_epochs 8 --save_every_n_epochs 2 \
  --mixed_precision bf16 --save_precision fp16 --gradient_checkpointing --sdpa --cache_latents \
  --noise_offset 0.03 --min_snr_gamma 5 --seed 42 \
  --output_dir $OUT --output_name $NAME --save_model_as safetensors --logging_dir $DIR/train-logs
[ "$STAGE" = 2 ] && [ -z "$LAB" ] && rm -rf $SET
```
