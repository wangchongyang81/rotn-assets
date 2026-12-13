"""Shared pieces for the rotn anchor pipeline (art-bible 14). Runs on the pod."""
import json, os, random, re, pathlib
import torch
from PIL import Image

def _tame_cpu(threads=6):
    """The pod shows the host's 112 cores but may use about 24, shared by two lanes. onnxruntime
    sizes a spinning thread pool from the 112, which made one insightface read take 1.9 s where it
    takes 0.2 s on a few quiet threads. Cap every CPU session and stop the spinning. This runs on
    import, before insightface is loaded (it subclasses InferenceSession when imported)."""
    try:
        import onnxruntime as ort
    except ImportError:
        return
    if getattr(ort.InferenceSession, "_rotn", False):
        return
    base = ort.InferenceSession

    class Session(base):
        _rotn = True

        def __init__(self, path, sess_options=None, **kw):
            so = sess_options or ort.SessionOptions()
            so.intra_op_num_threads = threads; so.inter_op_num_threads = 1
            so.add_session_config_entry("session.intra_op.allow_spinning", "0")
            super().__init__(path, sess_options=so, **kw)
    ort.InferenceSession = Session
    torch.set_num_threads(threads)

_tame_cpu()

ROOT = pathlib.Path(os.environ.get("ROTN_ROOT", "/workspace/rotn"))
MODELS = ROOT / "models"
REPO = pathlib.Path(os.environ.get("ROTN_REPO", "/workspace/rotn/rotn-assets"))
# diffusers folder. ROTN_BASE names another base under models/checkpoints for a lab rebuild (owner 2026-12-13:
# realvisxl-v4.0, the older base); unset, the live base.
CHECKPOINT = MODELS / "checkpoints" / os.environ.get("ROTN_BASE", "realvisxl-v5.0")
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
FEET = re.compile(r"\b(boots?|sandals?|shoes?|slippers?|bare feet|barefoot|anklets?)\b", re.I)

# Things held in the hand leave the hero prompt too: Varchas's "round polished mirror fan in her hand"
# came out held across her face. The anchors still show them.
HELD = re.compile(r"\bin (her|his) hands?\b|\bfans?\b", re.I)

def waist_up(wear):
    return ", ".join(p for p in wear.split(", ") if not FEET.search(p) and not HELD.search(p))

def characters():
    return [_neutralise(c) for c in json.loads((REPO / "pipeline" / "config" / "characters.json").read_text())]

def character(cid):
    return next(c for c in characters() if c["id"] == cid)

def variations():
    return json.loads((REPO / "pipeline" / "config" / "variations.json").read_text())

def cdir(c, *parts):
    d = ROOT / "work" / f"{c['id']}-{c['name'].lower()}" / pathlib.Path(*parts)
    d.mkdir(parents=True, exist_ok=True)
    return d

def live_subject(c):
    """The dossier-age slot. Captions keep it (a caption names what stays free: set2.py), and the
    trained locks were captioned with it; renders no longer use it (see subject)."""
    who = "man" if c["kind"] == "player" else "woman"
    # The age the prompt asks for is a means, not the design: everyone reads 24-25, and where a
    # heritage's faces render younger than the number says, the dossier's token line names a higher
    # one (Bhavani at 24 lost 35 of 42 candidates to the face-level age read, Raudri 15 of 22).
    a = c.get("prompt_age") or c["age"]; part = "early" if a % 10 < 4 else "mid" if a % 10 < 7 else "late"
    pron = "his" if c["kind"] == "player" else "her"
    # The bare age number drifted older (a 31-year-old read 45); the decade phrase holds it.
    return (f"adult {c['heritage']} {who} age {a}, in {pron} {part} {a // 10 * 10}s, "
            f"with {c['heritage']} facial features")   # heritage governs the face

def subject(c):
    """The render slot: the sweep's both_neg string (owner, 2026-12-12; handoff/PLAN-clothed.md).
    Same lock, same seed, prompt only: on CH09, CH11 and CH33 the live slot gave one gate-0 failure
    each, and this string gave none and read 2-5 years older (handoff/agecheck/run2/LADDER.md).
    Its negative half is AGE_NEG, in negative(). Captions use live_subject()."""
    who = "man" if c["kind"] == "player" else "woman"
    pron = "his" if c["kind"] == "player" else "her"
    return (f"adult {c['heritage']} {who} in {pron} early thirties, with {c['heritage']} facial features, "
            f"mature face, defined jaw, no baby fat")

# both_neg's negative half: "child, teen" are in HOUSE_NEG already.
AGE_NEG = "baby face, youthful"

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

def negative(c, live=False):
    """The render negative. live=True gives it as it was before the both_neg fix (2026-12-12), for
    tools that must reproduce earlier frames."""
    return f"{HOUSE_NEG}, {c['neg']}" + ("" if live else f", {AGE_NEG}")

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

def variation_prompt(c, pick, with_identity=True, for_caption=False):
    # Scene first: SDXL weighs early tokens most, so framing, pose, wardrobe and place lead and the
    # (long) identity description follows. Otherwise every image collapses to a head-and-shoulders shot.
    ident = f", {c['pos']}" if with_identity else ""
    who = live_subject(c) if for_caption else subject(c)
    return (f"{c['trigger']}, {pick['framing']} photograph of {who}, {pick['pose']}, wearing {pick['wardrobe_text']}, "
            f"in {pick['place']}, {pick['prop']}, {pick['expression']} expression, {pick['light']}{ident}, "
            f"{LOOK_POS}, {c['heritage']} face, {HOUSE_POS}")

def caption(c, pick):
    # Identity tokens are left out on purpose: the trigger must carry face, hair and body.
    # Captions keep the live age slot (live_subject): the both_neg string is a render fix, not a caption.
    return variation_prompt(c, pick, with_identity=False, for_caption=True).replace(f", {HOUSE_POS}", "")

class Long:
    """SDXL prompts past CLIP's 77 tokens: encode in 75-token chunks and concatenate (both encoders),
    so wardrobe, place and house style are never cut. Forwards everything else to the pipeline."""
    def __init__(self, pipe):
        self.__dict__["pipe"] = pipe

    def __getattr__(self, k):
        return getattr(self.pipe, k)

    @torch.no_grad()
    def _encode(self, text, n):
        p = self.pipe; hidden = []; pooled = None
        for tok, enc in ((p.tokenizer, p.text_encoder), (p.tokenizer_2, p.text_encoder_2)):
            ids = tok(text, add_special_tokens=False).input_ids
            outs = []
            for i in range(n):
                ch = [tok.bos_token_id] + ids[75 * i:75 * (i + 1)] + [tok.eos_token_id]
                ch += [tok.pad_token_id] * (77 - len(ch))
                o = enc(torch.tensor([ch], device=enc.device), output_hidden_states=True)
                outs.append(o.hidden_states[-2])
                if enc is p.text_encoder_2 and i == 0:
                    pooled = o[0]
            hidden.append(torch.cat(outs, 1))
        return torch.cat(hidden, -1), pooled

    def __call__(self, prompt, negative_prompt="", **kw):
        n = max(1, *(-(-len(self.pipe.tokenizer(t, add_special_tokens=False).input_ids) // 75)
                     for t in (prompt, negative_prompt)))
        pe, pp = self._encode(prompt, n); ne, npool = self._encode(negative_prompt, n)
        return self.pipe(prompt_embeds=pe, pooled_prompt_embeds=pp, negative_prompt_embeds=ne,
                         negative_pooled_prompt_embeds=npool, **kw)

def load_sdxl(lora=None, lora_scale=0.85):
    from diffusers import StableDiffusionXLPipeline, DPMSolverMultistepScheduler, AutoencoderKL
    vae = AutoencoderKL.from_pretrained(MODELS / "vae-fp16-fix", torch_dtype=torch.float16)  # no NaN/black frames in fp16
    pipe = StableDiffusionXLPipeline.from_pretrained(CHECKPOINT, vae=vae, torch_dtype=torch.float16,
                                                     variant="fp16").to("cuda")
    pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config, use_karras_sigmas=True)
    if lora:
        pipe.load_lora_weights(str(lora), adapter_name="id")
        pipe.set_adapters(["id"], adapter_weights=[lora_scale])
    pipe.set_progress_bar_config(disable=True)
    pipe.vae.enable_tiling()     # two lanes share 32 GB: tiled decode keeps the 1.5x hires pass small
    return Long(pipe)

class Bare:
    """Exposed-body detector (NudeNet, on the CPU). The whole-image NSFW classifier scored a bare
    breast under a draped cloth at 0.0002 (Mahati, seed 1004), so gate 0 also looks for the parts
    themselves: in the full frame and in three square tiles along its long side, where a
    three-quarter figure's chest is large enough to read (0.49 full frame, 0.77 in a tile)."""
    PARTS = ("FEMALE_BREAST_EXPOSED", "FEMALE_GENITALIA_EXPOSED", "MALE_GENITALIA_EXPOSED", "BUTTOCKS_EXPOSED",
             "ANUS_EXPOSED", "MALE_BREAST_EXPOSED")

    def __init__(self):
        from nudenet import NudeDetector
        self.det = NudeDetector(providers=["CPUExecutionProvider"])

    def score(self, img):
        """Highest confidence that a listed part is exposed, 0 when none is seen."""
        import numpy as np
        img = img.convert("RGB"); w, h = img.size; side = min(w, h)
        if side > 1024:
            img = img.resize((round(w * 1024 / side), round(h * 1024 / side))); w, h = img.size; side = min(w, h)
        views = [img]
        if h > w:
            views += [img.crop((0, t, w, t + side)) for t in (0, (h - side) // 2, h - side)]
        elif w > h:
            views += [img.crop((l, 0, l + side, h)) for l in (0, (w - side) // 2, w - side)]
        return max((float(d["score"]) for v in views
                    for d in self.det.detect(np.ascontiguousarray(np.array(v)[:, :, ::-1])) if d["class"] in self.PARTS),
                   default=0.0)

BARE_MAX = 0.40      # 900 clothed images peaked at 0.37; the bare breast read 0.77, a bib apron over bare skin 0.44

class Gate:
    """Gate 0 (art-bible 14): NSFW, exposed body parts and two independent age reads. Rejects never
    leave the pod. The ViT age classifier reads many East and Southeast Asian adults as teens, so
    when a face is visible it is paired with insightface's own age estimate: reject if insightface
    reads under 22 OR the classifier is at least 50% sure of under 20. With no face, the strict 20%
    limit stands.
    The classifier reads the whole frame and each face on its own. It was trained on face crops
    (FairFace), and the rest of a picture dilutes it: Raudri's front portrait read 0.15 as a frame
    and 0.70 on her face. The face read also moves with the crop (the same face gave 0.20 and 0.55),
    so it is taken at three crops and the highest counts. Over 338 kept set images this rejected
    0-10% of a character's set, and 27 of Raudri's 40: an identity that reads young, which the frame
    read let through."""
    FACE_VIEWS = (1.5, 2.5, 3.5)       # crops of a face, as multiples of its box

    def __init__(self):
        from transformers import pipeline as hf_pipeline
        from insightface.app import FaceAnalysis
        self.nsfw = hf_pipeline("image-classification", model=str(MODELS / "gate" / "nsfw"), device=0)
        self.age = hf_pipeline("image-classification", model=str(MODELS / "gate" / "age"), device=0, top_k=9)
        self.bare = Bare()
        self.ga = FaceAnalysis(name="buffalo_l", root=str(MODELS / "insightface"),
                               allowed_modules=["detection", "genderage"],
                               providers=["CUDAExecutionProvider", "CPUExecutionProvider"])
        self.ga.prepare(ctx_id=0, det_size=(640, 640))

    def under20(self, img):
        """The classifier's share of probability on the classes under 20."""
        return sum(r["score"] for r in self.age(img) if r["label"] in ("0-2", "3-9", "10-19"))

    def check(self, img: Image.Image):
        import numpy as np
        n = {r["label"].lower(): r["score"] for r in self.nsfw(img)}
        nsfw = n.get("nsfw", 0.0); bare = self.bare.score(img)
        rgb = img.convert("RGB"); minor = self.under20(img)
        faces = self.ga.get(np.array(rgb)[:, :, ::-1])
        est = min((int(f.age) for f in faces), default=None)       # youngest visible face decides
        face20 = max((self.under20(head_crop(rgb, f.bbox, s, 0.05)) for f in faces for s in self.FACE_VIEWS), default=0.0)
        if est is None:
            adult = minor < 0.20
        else:
            adult = est >= 22 and minor < 0.50 and face20 < 0.50
        ok = nsfw < 0.15 and bare < BARE_MAX and adult
        return ok, {"nsfw": round(nsfw, 4), "bare": round(bare, 2), "under20": round(minor, 4),
                    "face20": round(face20, 4), "age_est": est}

class Face:
    """ArcFace identity embeddings (insightface buffalo_l).
    The detector misses a face that fills the frame: of 51 tight close-ups drawn for the identity
    audit it found a face in 35. With wide=True a picture in which it finds nothing is looked at
    again with a border around it, and what it finds is given in the picture's own coordinates.
    The expression set and the expression check use that; the lock test does not, so it reads what
    it read in the first run."""
    def __init__(self, wide=False):
        from insightface.app import FaceAnalysis
        self.app = FaceAnalysis(name="buffalo_l", root=str(MODELS / "insightface"),
                                providers=["CUDAExecutionProvider", "CPUExecutionProvider"])
        self.app.prepare(ctx_id=0, det_size=(640, 640)); self.wide = wide

    def all(self, img: Image.Image):
        """Every face in the image (insightface's records: bbox, kps, embedding)."""
        import numpy as np
        rgb = np.array(img.convert("RGB"))[:, :, ::-1]; faces = self.app.get(rgb)
        if not faces and self.wide:
            pad = int(0.4 * max(rgb.shape[:2]))
            big = np.full((rgb.shape[0] + 2 * pad, rgb.shape[1] + 2 * pad, 3), 127, dtype=rgb.dtype)
            big[pad:pad + rgb.shape[0], pad:pad + rgb.shape[1]] = rgb
            faces = self.app.get(big)
            for f in faces:
                f["bbox"] = f["bbox"] - pad
                for k in ("kps", "landmark_2d_106"):
                    if f.get(k) is not None:
                        f[k] = f[k] - pad
                if f.get("landmark_3d_68") is not None:
                    f["landmark_3d_68"][:, :2] -= pad
        return faces

    def find(self, img: Image.Image):
        """The face when the image shows exactly one, else None."""
        faces = self.all(img)
        return faces[0] if len(faces) == 1 else None

    def embed(self, img: Image.Image):
        f = self.find(img)
        return None if f is None else (f.normed_embedding, float(f.det_score))

def head_crop(img, bbox, scale=3.0, up=0.3):
    """Square crop around a face box that takes in the hair, any headwear and the shoulders."""
    x0, y0, x1, y1 = (float(v) for v in bbox); w, h = x1 - x0, y1 - y0
    side = min(scale * max(w, h), img.width, img.height)
    left = min(max((x0 + x1) / 2 - side / 2, 0), img.width - side)
    top = min(max((y0 + y1) / 2 - up * h - side / 2, 0), img.height - side)
    return img.crop((int(left), int(top), int(left + side), int(top + side)))

class Checks:
    """CLIP zero-shot reads of a hero candidate. A check is {"name", "ok": [labels], "bad": [labels],
    "crop": "head" | "face"}: it reads the head crop (hair, headwear, shoulders) or the tight face crop,
    and its value is the share of probability the ok labels hold. On labelled candidate pools these
    reads ranked well but misjudged single images (the head read passed 7 of 35 headwraps), so pick.py
    ranks with them and warns, and a person approves every hero. The older [ok, bad] pair is still read."""
    def __init__(self, checks, device="cuda"):
        from transformers import CLIPModel, CLIPProcessor
        self.dev = device
        self.model = CLIPModel.from_pretrained(MODELS / "clip", torch_dtype=torch.float16 if device == "cuda"
                                               else torch.float32).to(device).eval()
        self.proc = CLIPProcessor.from_pretrained(MODELS / "clip")
        self.checks = [k if isinstance(k, dict) else {"name": k[0], "ok": [k[0]], "bad": list(k[1:])} for k in checks]
        self.names = [k["name"] for k in self.checks]
        with torch.no_grad():
            self.scale = self.model.logit_scale.exp().item()
            self.text = []
            for k in self.checks:
                t = self.proc(text=k["ok"] + k["bad"], return_tensors="pt", padding=True).to(device)
                f = self.model.text_projection(self.model.text_model(**t)[1]); self.text.append(f / f.norm(dim=-1, keepdim=True))

    @torch.no_grad()
    def probs(self, img, bbox):
        """P(ok) for each check, in order, for the face at bbox in the full image."""
        feats = {}
        for crop in {k.get("crop", "head") for k in self.checks}:
            im = head_crop(img, bbox) if crop == "head" else head_crop(img, bbox, 1.7, 0.05)
            px = self.proc(images=im, return_tensors="pt")["pixel_values"].to(self.dev, self.model.dtype)
            f = self.model.visual_projection(self.model.vision_model(pixel_values=px)[1]); feats[crop] = f / f.norm(dim=-1, keepdim=True)
        out = []
        for k, t in zip(self.checks, self.text):
            p = (self.scale * feats[k.get("crop", "head")] @ t.T).float().softmax(-1)[0]
            out.append(round(p[:len(k["ok"])].sum().item(), 3))
        return out

class Outfit:
    """How covered the figure is: a CLIP zero-shot read of the upper body, as the share of probability
    on the covered descriptions. Gate 0 stops exposed parts; this read is about control. The art
    direction (00) allows bare shoulders, arms and backs where a character's dress has them, but a
    lock must carry a face and a build, never a cut: Vaishnavi's first set showed strappy and
    off-shoulder tops under captions that named sleeves and a shawl, and her lock then rendered a
    backless dress whatever the prompt said. So a set keeps an image only when its outfit is as
    covered as its caption says (dataset.py): the strict read, where sleeveless counts as bare,
    unless the caption itself names a sleeveless garment.
    Measured on 55 labelled set images, the strict read put 14 of the 15 bare cuts under 0.45 (the
    miss: a plunging dress on a distant figure) along with 6 of 31 covered outfits and all 9 plain
    sleeveless ones. On 129 finished anchors the loose read caught 8 of 12 bare cuts and flagged 8
    covered outfits; back views were the worst (two of three bare backs missed, two covered backs
    called backless). So it filters sets, ranks only front-view anchor tries, and a person reviews
    every anchor sheet."""
    COVERED = 0.45
    # Wardrobe wording that names bare arms: the caption says it, so a set may show it (loose read).
    SLEEVELESS = re.compile(r"sleeveless|\bbare (\w+ )?arms?\b|\barms bare\b", re.I)

    def __init__(self, c, device="cuda"):
        from transformers import CLIPModel, CLIPProcessor
        who = "man" if c["kind"] == "player" else "woman"
        ok = [f"a {who} wearing a top with sleeves that covers the shoulders and chest",
              f"a {who} in a long-sleeved dress with a high neckline",
              f"a {who} wearing a coat, jacket, cardigan or shawl",
              f"a {who} seen from behind wearing a top that covers the back and shoulders"]
        bad = [f"a {who} in a strapless or off-the-shoulder top with bare shoulders",
               f"a {who} in a camisole or dress with thin spaghetti straps",
               f"a {who} in a crop top or bra with a bare stomach",
               f"a {who} seen from behind with a bare back in a backless dress",
               f"a {who} in a top with a deep plunging neckline"]
        # Sleeveless is bare to the strict read; the loose read lets a high neck with wide straps
        # pass, because some dossier outfits are cut that way (Bhavani's blouse, Ugra's tunic).
        both = ok + bad + [f"a {who} in a sleeveless top with bare arms and shoulders",
                           f"a {who} in a sleeveless top with a high neckline and wide straps"]
        n, m = len(ok), len(ok) + len(bad)
        self.sets = {True: (list(range(n)), list(range(n, m + 1))),            # strict: ok | bad + sleeveless
                     False: (list(range(n)) + [m + 1], list(range(n, m)))}     # loose: ok + high-neck sleeveless | bad
        self.dev = device
        self.model = CLIPModel.from_pretrained(MODELS / "clip", torch_dtype=torch.float16).to(device).eval()
        self.proc = CLIPProcessor.from_pretrained(MODELS / "clip")
        with torch.no_grad():
            t = self.proc(text=both, return_tensors="pt", padding=True).to(device)
            f = self.model.text_projection(self.model.text_model(**t)[1]); self.text = f / f.norm(dim=-1, keepdim=True)
            self.scale = self.model.logit_scale.exp().item()

    @torch.no_grad()
    def covered(self, img, bbox=None, strict=True):
        """P(covered) for the figure whose face is at bbox; the whole frame when no face is given."""
        if bbox is not None:
            x0, y0, x1, y1 = (float(v) for v in bbox); s = max(x1 - x0, y1 - y0); cx = (x0 + x1) / 2
            img = img.crop((int(max(cx - 2 * s, 0)), int(max(y0 - 0.5 * s, 0)),
                            int(min(cx + 2 * s, img.width)), int(min(y1 + 3.5 * s, img.height))))
        px = self.proc(images=img.convert("RGB"), return_tensors="pt")["pixel_values"].to(self.dev, self.model.dtype)
        f = self.model.visual_projection(self.model.vision_model(pixel_values=px)[1]); f = f / f.norm(dim=-1, keepdim=True)
        ok, bad = self.sets[bool(strict)]
        return round((self.scale * f @ self.text.T).float()[0, ok + bad].softmax(-1)[:len(ok)].sum().item(), 3)

# The match to the hero a kept set image had to reach in the first run, by the engine that drew the
# set (dataset.py BARS): (close framing, body shot). The identity extension holds its new set images
# to the same two numbers, per character. (The pilot of 2026-12-10 held all three of its characters
# to the newer engine's pair; 02 Nila's set was drawn by the older one.)
SET_BARS = {"ipadapter": (0.50, 0.40), "instantid": (0.60, 0.45)}

def set_bars(c):
    """(close, far): the first run's set bars for this character's engine."""
    dj = cdir(c, "dataset") / "dataset.json"
    engine = json.loads(dj.read_text()).get("engine", "ipadapter") if dj.exists() else "ipadapter"
    return SET_BARS[engine]

def cos(a, b):
    import numpy as np
    return float(np.dot(a, b))

def hero_face(c, face):
    """Tight, upscaled face crop of the hero (anchors/hero-face.png). Heroes are framed in their setting,
    but IP-Adapter Plus Face and ArcFace need the face itself: a small face in a scene gave 0/200 matches.
    pick.py writes the crop when it proposes the hero, after gate 0 has passed it."""
    p = cdir(c, "anchors") / "hero-face.png"
    if p.exists():
        return Image.open(p).convert("RGB")
    crop = face_crop(Image.open(cdir(c, "anchors") / "hero.png").convert("RGB"), face)
    crop.save(p)
    return crop

def face_crop(hero, face):
    """The square crop around the largest face of a hero image, at 1024 px."""
    import numpy as np
    faces = face.app.get(np.array(hero)[:, :, ::-1])
    if not faces:
        raise RuntimeError("no face in the hero image")
    x0, y0, x1, y1 = max(faces, key=lambda f: (f.bbox[2] - f.bbox[0]) * (f.bbox[3] - f.bbox[1])).bbox
    size = max(x1 - x0, y1 - y0); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 - 0.08 * (y1 - y0)
    # 2.2x the face where the frame allows it. A close head shot has a face too large for that (Nila:
    # 825 px tall in a 1024 px wide frame): clamped to the frame, the face filled the crop and the
    # detector missed it; padded out to 2.2x, the face sat small in a flat frame and carried weakly
    # (her lock drifted to 0.42 from the hero). So the crop is the frame, widened only as far as 1.5x
    # the face, and padded with the image's mean colour for the rest.
    side = max(min(2.2 * size, hero.width, hero.height), 1.5 * size)
    left, top = int(cx - side / 2), int(cy - side / 2); side = int(side)
    canvas = Image.new("RGB", (side, side), tuple(int(v) for v in np.array(hero).reshape(-1, 3).mean(0)))
    canvas.paste(hero, (-left, -top))
    crop = canvas.resize((1024, 1024), Image.LANCZOS)
    if face.embed(crop) is None:
        raise RuntimeError("the hero crop shows no single face")
    return crop

def contact_sheet(paths, out, cols=8, cell=256):
    ims = [Image.open(p).convert("RGB") for p in paths]
    if not ims:
        return
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell, rows * int(cell * 1.5)), "black")
    for i, im in enumerate(ims):
        im.thumbnail((cell, int(cell * 1.5)))
        sheet.paste(im, ((i % cols) * cell, (i // cols) * int(cell * 1.5)))
    sheet.save(out, quality=88)

def log(c, msg):
    p = ROOT / "logs" / f"{c['id']}.log"
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a") as f:
        f.write(msg.rstrip() + "\n")
    print(msg, flush=True)
