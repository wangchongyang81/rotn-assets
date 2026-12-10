"""The body read of the identity extension (art-bible 14, "Full identity").

A face has ArcFace; a body has no such score, so this is a coarse read built from two things:
  - proportions from 17 body keypoints (torchvision's Keypoint R-CNN): hip width to shoulder
    width, head height to torso length, leg length to torso length. They describe the skeleton
    and hold under clothes;
  - a build profile: CLIP's share of probability over eight descriptions of a build, read on the
    crop of the figure. It describes the flesh the keypoints miss (slim against full), and it
    moves with the clothes, so the body check reads it only on fitted outfits.
It can tell a lean build from a full one and a long torso from a short one. It cannot tell two
similar builds apart, and it does not see skin marks. idcheck.py says what it is used for.

A third read, "own", is how well the figure fits the build the dossier names (CLIP similarity to
that phrase). The checkpoint draws most women slim whatever the prompt says: Vama's dossier says
"soft figure with generous hips" and her first body renders were slender. So the body set is not
simply whatever the first lock draws; of the images that pass, the ones closest to the dossier's
build are kept (idset.py)."""
import re
import numpy as np, torch
from common import *

BUILDS = ["slim and slender with narrow hips", "tall, lean and long-limbed", "petite and small-framed",
          "athletic and toned", "broad-shouldered, muscular and powerful", "sturdy, solid and stocky",
          "soft and curvy with full hips", "full-figured and heavyset"]
RATIOS = ("hip_shoulder", "head_torso", "leg_torso")
_BUILD = re.compile(r"\b(build|figure|frame|shoulders?|shouldered|limbed|hips|petite|tall|sturdy|athletic|muscular|"
                    r"wiry|compact|sinewy|proportions|waisted)\b", re.I)
_NOT = re.compile(r"hair|skin|eyes|scar|freckle|wings", re.I)

def build_words(c):
    """The part of the dossier's look tokens that names the build ("tall lean long-limbed build"), or ""."""
    return ", ".join(p.strip() for p in c["pos"].split(",") if _BUILD.search(p) and not _NOT.search(p))

L_SH, R_SH, L_HIP, R_HIP, L_KNEE, R_KNEE, L_ANK, R_ANK = 5, 6, 11, 12, 13, 14, 15, 16

class Body:
    PERSON = 0.90      # detection score of a figure that counts
    JOINT = float(os.environ.get("ROTN_JOINT_MIN", "3.0"))   # keypoint heat under which a joint is not trusted

    def __init__(self, c):
        os.environ.setdefault("TORCH_HOME", str(MODELS / "torch"))
        from torchvision.models.detection import keypointrcnn_resnet50_fpn, KeypointRCNN_ResNet50_FPN_Weights
        from transformers import CLIPModel, CLIPProcessor
        self.det = keypointrcnn_resnet50_fpn(weights=KeypointRCNN_ResNet50_FPN_Weights.DEFAULT).eval().to("cuda")
        who = "man" if c["kind"] == "player" else "woman"
        self.clip = CLIPModel.from_pretrained(MODELS / "clip", torch_dtype=torch.float16).to("cuda").eval()
        self.proc = CLIPProcessor.from_pretrained(MODELS / "clip")
        with torch.no_grad():
            own = build_words(c)
            t = self.proc(text=[f"a full-length photo of a {who} who is {b}" for b in BUILDS]
                          + ([f"a full-length photo of a {who}, {own}"] if own else []),
                          return_tensors="pt", padding=True).to("cuda")
            f = self.clip.text_projection(self.clip.text_model(**t)[1]); f = f / f.norm(dim=-1, keepdim=True)
            self.text = f[:len(BUILDS)]; self.own = f[len(BUILDS)] if own else None
            self.scale = self.clip.logit_scale.exp().item()

    @torch.no_grad()
    def read(self, img, face=None):
        """{ratio: value, "build": [8 shares]} for the one figure in the image; None when there is
        not exactly one figure or its shoulders and hips are not both found. `face` is the
        insightface record of its face, which gives the head height."""
        from torchvision.transforms.functional import to_tensor
        rgb = img.convert("RGB"); o = self.det([to_tensor(rgb).to("cuda")])[0]
        who = [i for i, s in enumerate(o["scores"].tolist()) if s >= self.PERSON]
        if len(who) != 1:
            return None
        k = o["keypoints"][who[0]].cpu().numpy()[:, :2]; heat = o["keypoints_scores"][who[0]].cpu().numpy()
        if min(heat[j] for j in (L_SH, R_SH, L_HIP, R_HIP)) < self.JOINT:
            return None
        d = lambda a, b: float(np.linalg.norm(k[a] - k[b]))
        sh, hip = d(L_SH, R_SH), d(L_HIP, R_HIP)
        torso = float(np.linalg.norm((k[L_SH] + k[R_SH]) / 2 - (k[L_HIP] + k[R_HIP]) / 2))
        if torso < 40 or sh < 20:
            return None
        r = {"hip_shoulder": round(hip / sh, 3)}
        if face is not None:
            r["head_torso"] = round(float(face.bbox[3] - face.bbox[1]) / torso, 3)
        if min(heat[j] for j in (L_KNEE, R_KNEE, L_ANK, R_ANK)) >= self.JOINT:
            leg = (d(L_HIP, L_KNEE) + d(L_KNEE, L_ANK) + d(R_HIP, R_KNEE) + d(R_KNEE, R_ANK)) / 2
            r["leg_torso"] = round(leg / torso, 3)
        x0, y0, x1, y1 = o["boxes"][who[0]].tolist()
        px = self.proc(images=rgb.crop((int(x0), int(y0), int(x1), int(y1))), return_tensors="pt")["pixel_values"]
        f = self.clip.visual_projection(self.clip.vision_model(pixel_values=px.to("cuda", self.clip.dtype))[1])
        f = f / f.norm(dim=-1, keepdim=True)
        r["build"] = [round(v, 4) for v in (self.scale * f @ self.text.T).float().softmax(-1)[0].tolist()]
        if self.own is not None:
            r["own"] = round(float((f @ self.own).float().item()), 4)
        return r

def profile(reads):
    """The middle of a list of reads: the median of each ratio and the mean build profile, with the
    number of reads behind each."""
    reads = [r for r in reads if r]
    out = {"n": len(reads)}
    for k in RATIOS:
        v = [r[k] for r in reads if k in r]
        if v:
            out[k] = round(float(np.median(v)), 3); out[f"{k}_n"] = len(v)
            out[f"{k}_spread"] = round(float(np.median(np.abs(np.array(v) - np.median(v))) / np.median(v)), 3)
    if reads:
        out["build"] = [round(float(x), 4) for x in np.mean([r["build"] for r in reads], axis=0)]
        if "own" in reads[0]:
            out["own"] = round(float(np.mean([r["own"] for r in reads])), 4)
    return out

def apart(a, b):
    """How far two profiles (or a read and a profile) sit from each other: the relative difference
    of each ratio both have, and half the summed difference of the build shares (0 the same, 1
    nothing in common)."""
    out = {k: round(abs(a[k] - b[k]) / b[k], 3) for k in RATIOS if k in a and k in b}
    if "build" in a and "build" in b:
        out["build"] = round(float(np.abs(np.array(a["build"]) - np.array(b["build"])).sum() / 2), 3)
    return out


class Shape:
    """The silhouette read (identity audit, 2026-12-10). The keypoint ratios above describe the
    skeleton and came out the same for three builds chosen to differ (hip to shoulder 0.62 to 0.65).
    A build is flesh: how wide the torso is for its length. This reads the figure's outline (Mask
    R-CNN) across the torso, between the shoulder line and the hip line the keypoints give:
      chest   the median width between 20% and 40% of the way down the torso
      waist   the narrowest width between 50% and 85%
      hip     the widest width between 90% and 120%
    each as a share of the torso's length, with the shoulder span (joint to joint) beside them.
    Arms hanging at the sides join the outline and widen it, so the read is only given for the
    measuring pose: a figure upright, turned to the camera, with both wrists above the shoulders
    (hands on the head). Clothes change an outline too: it is meant for fitted clothes."""
    def __init__(self):
        os.environ.setdefault("TORCH_HOME", str(MODELS / "torch"))
        from torchvision.models.detection import (keypointrcnn_resnet50_fpn, KeypointRCNN_ResNet50_FPN_Weights,
                                                  maskrcnn_resnet50_fpn, MaskRCNN_ResNet50_FPN_Weights)
        self.kp = keypointrcnn_resnet50_fpn(weights=KeypointRCNN_ResNet50_FPN_Weights.DEFAULT).eval().to("cuda")
        self.seg = maskrcnn_resnet50_fpn(weights=MaskRCNN_ResNet50_FPN_Weights.DEFAULT).eval().to("cuda")

    @torch.no_grad()
    def read(self, img, face=None):
        """{"chest", "waist", "hip", "shoulder", "waist_hip"[, "head"]} or (None, why)."""
        from torchvision.transforms.functional import to_tensor
        x = to_tensor(img.convert("RGB")).to("cuda")
        k = self.kp([x])[0]; who = [i for i, s in enumerate(k["scores"].tolist()) if s >= 0.9]
        if len(who) != 1:
            return None, f"{len(who)} figures"
        p = k["keypoints"][who[0]].cpu().numpy()[:, :2]
        m = self.seg([x])[0]
        idx = [i for i, (s, l) in enumerate(zip(m["scores"].tolist(), m["labels"].tolist())) if l == 1 and s >= 0.9]
        if len(idx) != 1:
            return None, f"{len(idx)} outlines"
        mask = (m["masks"][idx[0], 0] > 0.5).cpu().numpy()
        sh, hip = (p[L_SH] + p[R_SH]) / 2, (p[L_HIP] + p[R_HIP]) / 2
        torso = float(np.linalg.norm(sh - hip)); span = float(np.linalg.norm(p[L_SH] - p[R_SH]))
        if torso < 60:
            return None, "figure too small"
        if abs(sh[0] - hip[0]) > 0.2 * torso or hip[1] <= sh[1]:
            return None, "not upright"
        if span < 0.5 * torso:
            return None, "turned away from the camera"
        if max(p[9][1], p[10][1]) > sh[1]:
            return None, "arms not raised"

        def width(t):
            y = int(round(sh[1] + t * (hip[1] - sh[1]))); cx = int(round(sh[0] + t * (hip[0] - sh[0])))
            if not (0 <= y < mask.shape[0] and 0 <= cx < mask.shape[1]) or not mask[y, cx]:
                return None
            row = mask[y]; a = cx
            while a > 0 and row[a - 1]:
                a -= 1
            b = cx
            while b < len(row) - 1 and row[b + 1]:
                b += 1
            return (b - a + 1) / torso
        def over(t0, t1, pick):
            v = [w for w in (width(t) for t in np.linspace(t0, t1, 15)) if w is not None]
            return round(float(pick(v)), 3) if len(v) >= 8 else None
        r = {"chest": over(0.20, 0.40, np.median), "waist": over(0.50, 0.85, min), "hip": over(0.90, 1.20, max),
             "shoulder": round(span / torso, 3)}
        if None in r.values():
            return None, "outline broken across the torso"
        r["waist_hip"] = round(r["waist"] / r["hip"], 3)
        if face is not None:
            r["head"] = round(float(face.bbox[3] - face.bbox[1]) / torso, 3)
        return r, ""

    @torch.no_grad()
    def shows(self, img):
        """How far down the one figure in the picture runs and whether it is seen from behind:
        ("feet" | "knees" | "hips" | "shoulders", torso length in px, behind), or ("none", None, False)
        without exactly one figure whose shoulders are found.
        A joint counts when the keypoint model is sure of it and it lies inside the picture with a
        margin of 2% of the height: the model also guesses joints below the frame's edge.
        A body image has to show a body: a figure cut at the waist teaches a lock a blouse.
        Seen from behind, a figure's left shoulder is on the picture's left. The outfit read misses
        bare backs (common.Outfit: two of three), and the checkpoint opens the back of a gown it
        draws from behind whatever the words say (18 Vama's body set, 2026-12-10: an open back under
        "long sleeves and a high neckline"), so a body set does not keep a view from behind."""
        from torchvision.transforms.functional import to_tensor
        k = self.kp([to_tensor(img.convert("RGB")).to("cuda")])[0]
        who = [i for i, sc in enumerate(k["scores"].tolist()) if sc >= 0.9]
        if len(who) != 1:
            return "none", None, False
        p = k["keypoints"][who[0]].cpu().numpy()[:, :2]; heat = k["keypoints_scores"][who[0]].cpu().numpy()
        seen = lambda *js: all(heat[j] >= 3.0 and p[j][1] < 0.98 * img.height for j in js)
        if not seen(L_SH, R_SH):
            return "none", None, False
        to = "shoulders"
        for name, js in (("hips", (L_HIP, R_HIP)), ("knees", (L_KNEE, R_KNEE)), ("feet", (L_ANK, R_ANK))):
            if not seen(*js):
                break
            to = name
        torso = float(np.linalg.norm((p[L_SH] + p[R_SH]) / 2 - (p[L_HIP] + p[R_HIP]) / 2)) if to != "shoulders" else None
        # By a clear margin only: side-on, the two shoulders fall on one another and their order means nothing.
        return to, torso, bool(p[R_SH][0] - p[L_SH][0] > 0.03 * img.width)

    @torch.no_grad()
    def neck(self, img, face, raised=False):
        """The neck of the one figure in the picture: ({"neck": length, "neck_w": width}, "") or
        (None, why). Length runs from the chin (the bottom of the face box) down to the line through
        the shoulder joints, as a share of the face box's height; width is the narrowest the figure's
        outline gets between the chin and that line, as a share of the face box's width (hair that
        hangs beside the neck widens it, so width is only a guide).
        It is read where it means something: one figure, the face turned no more than 35 degrees and
        tilted no more than 15, the shoulders level and wider than the face, and the arms down
        (raised arms lift the shoulder joints; `raised` lets the measuring pose through, to be set
        against other figures in the same pose only)."""
        from torchvision.transforms.functional import to_tensor
        if face is None:
            return None, "no single face"
        pose = getattr(face, "pose", None)
        if pose is not None and (abs(float(pose[1])) > 35 or abs(float(pose[2])) > 15 or abs(float(pose[0])) > 25):
            return None, "head turned or tilted"
        x = to_tensor(img.convert("RGB")).to("cuda")
        k = self.kp([x])[0]; who = [i for i, sc in enumerate(k["scores"].tolist()) if sc >= 0.9]
        if len(who) != 1:
            return None, f"{len(who)} figures"
        p = k["keypoints"][who[0]].cpu().numpy()[:, :2]; heat = k["keypoints_scores"][who[0]].cpu().numpy()
        if min(heat[L_SH], heat[R_SH]) < 3.0:
            return None, "shoulders not found"
        x0, y0, x1, y1 = (float(v) for v in face.bbox); fw, fh = x1 - x0, y1 - y0
        span = float(np.linalg.norm(p[L_SH] - p[R_SH])); sh_y = float((p[L_SH][1] + p[R_SH][1]) / 2)
        if span < 1.3 * fw or abs(float(p[L_SH][1] - p[R_SH][1])) > 0.25 * span:
            return None, "shoulders turned or not level"
        if not raised and min(heat[9], heat[10]) >= 3.0 and min(float(p[9][1]), float(p[10][1])) < sh_y:
            return None, "an arm is raised"
        if sh_y <= y1:
            return None, "shoulders above the chin"
        r = {"neck": round((sh_y - y1) / fh, 3)}
        m = self.seg([x])[0]
        idx = [i for i, (sc, l) in enumerate(zip(m["scores"].tolist(), m["labels"].tolist())) if l == 1 and sc >= 0.9]
        if len(idx) == 1:
            mask = (m["masks"][idx[0], 0] > 0.5).cpu().numpy(); cx = int(round((x0 + x1) / 2)); widths = []
            for y in np.linspace(y1 + 0.2 * (sh_y - y1), y1 + 0.6 * (sh_y - y1), 9):
                y = int(round(y))
                if 0 <= y < mask.shape[0] and 0 <= cx < mask.shape[1] and mask[y, cx]:
                    row = mask[y]; a = cx
                    while a > 0 and row[a - 1]:
                        a -= 1
                    b = cx
                    while b < len(row) - 1 and row[b + 1]:
                        b += 1
                    widths.append((b - a + 1) / fw)
            if widths:
                r["neck_w"] = round(float(min(widths)), 3)
        return r, ""

SHAPE = ("chest", "waist", "hip", "shoulder", "waist_hip")

# Necks (the owner, 2026-12-10: "take extra care about neck proportions for all characters").
# Shape.neck gives the neck's length as a share of the face's height. Over every kept first-run image
# and anchor of the cast the middle is about 0.5; set against the eye (tools/necklab.py), necks from
# 0.55 to 0.65 look natural and long, and from 0.70 up they look stretched, which is the checkpoint's
# habit in tall frames and not any dossier's wish. So a picture whose neck can be read and reads
# over NECK_CAP is not used to teach a lock and is not chosen as an anchor. One dossier names a long
# neck (03 Chandini): hers may go to NECK_CAP_LONG. A short read is left alone: it comes from a high
# collar, a scarf or raised shoulders, not from a short neck.
NECK_CAP, NECK_CAP_LONG = 0.68, 0.82
NECK_NEG = "elongated neck, stretched neck, very long neck, giraffe neck"
# What a body set may teach sits under what is accepted. A lock draws its necks 0.05 to 0.09 above the
# middle of the necks it was taught (three retrains: Nila's set 0.45, her lock 0.55; Vidhi's 0.56 and
# 0.60; Vama's 0.60 and 0.69, over her cap although no image of her set was). So a body image is
# taught only up to NECK_TEACH: a set capped there has its middle near 0.55 and its lock near 0.62.
NECK_TEACH = 0.60

def neck_cap(c):
    return NECK_CAP_LONG if re.search(r"\blong neck\b", c.get("pos") or "", re.I) else NECK_CAP

def neck_teach(c):
    """The longest neck a body-set image of hers may show: NECK_TEACH, or as far under the long cap
    for the dossier that names a long neck."""
    return round(neck_cap(c) - (NECK_CAP - NECK_TEACH), 2)

def neck_taught(c, shape, img, face):
    """(False only when the neck can be read and is over what a body set may teach, the read or None)."""
    r = shape.neck(img, face)[0]
    return (r is None or r["neck"] <= neck_teach(c)), (None if r is None else r["neck"])

def neck_ok(c, shape, img, face):
    """(False only when the neck can be read and is over her cap, the read or None)."""
    r = shape.neck(img, face)[0]
    return (r is None or r["neck"] <= neck_cap(c)), (None if r is None else r["neck"])

def hero_source(c, shape, face):
    """The hero crop the identity extension trains on and moves expressions onto. It is
    anchors/hero-face.png, which runs from above the hair to about the collarbones. Where the hero's
    own neck reads over her cap, that crop would teach the long neck a hundred times an epoch, so a
    tighter cut of the hero is used instead: the same face, ending just under the chin
    (idset/hero-tight.png). The approved hero itself is not touched."""
    wide = cdir(c, "anchors") / "hero-face.png"; hero = cdir(c, "anchors") / "hero.png"
    if not hero.exists():
        return wide, None
    img = Image.open(hero).convert("RGB"); fs = face.all(img)
    if len(fs) != 1:
        return wide, None
    ok, read = neck_ok(c, shape, img, fs[0])
    # The tighter cut is no longer the default (ROTN_HERO_CUT=tight asks for it). A lock's neck follows its
    # body set and not its hero (18 Vama's first lock, taught on the wide crop of a hero that reads 0.77,
    # drew 0.62), and her retrain on the tighter cut read a year younger at body size.
    if ok or os.environ.get("ROTN_HERO_CUT", "wide") != "tight":
        return wide, read
    x0, y0, x1, y1 = (float(v) for v in fs[0].bbox); fh = y1 - y0
    side = min(1.7 * max(x1 - x0, fh), img.width, img.height); bottom = y1 + 0.18 * fh; cx = (x0 + x1) / 2
    left = min(max(cx - side / 2, 0), img.width - side); top = min(max(bottom - side, 0), img.height - side)
    tight = cdir(c, "idset") / "hero-tight.png"
    img.crop((int(left), int(top), int(left + side), int(top + side))).resize((1024, 1024), Image.LANCZOS).save(tight)
    return tight, read
# The measuring pose (tools/bodylab.py): arms up so they leave the torso's outline, fitted clothes.
MEASURE = ("standing upright facing the camera with both arms raised and her hands resting on top of her head, "
           "wearing a fitted long-sleeved jersey top tucked into slim trousers, in a plain sunlit courtyard, "
           "overcast diffuse light, neutral expression, fully clothed, sharp focus, full body photograph from head to feet")
# A build that names hips or shoulders draws the hands to them: with "soft figure with full hips"
# pushed, 11 Nishitha's figure took the measuring pose once in 36 tries, 09 Raudri's five times and
# 18 Vama's twelve, and a reference that cannot be read is no reference. So every measuring figure,
# told or not and whichever lock draws it, has the lowered arms named in its negative.
MEASURE_NEG = "hands on hips, hand on hip, arms lowered, arms at her sides, arms crossed"
THIN = "slim, slender, skinny, thin, narrow shoulders, narrow hips, petite"
HEAVY = "heavy, plus-size, wide hips, broad shoulders, muscular, stocky"
_HEAVY = re.compile(r"full|sturdy|solid|broad|muscular|hips|soft|curv|square|powerful|generous|hourglass", re.I)
_LIGHT = re.compile(r"petite|slim|lean|slender|wiry|long-limbed|lithe|sinewy|graceful|poised", re.I)

def push(c):
    """(words to lead a prompt with, words for its negative) that push a render toward the dossier's
    build. From words alone the checkpoint draws three builds: its own slim one, a slightly curvier
    one and a plus-size one; "muscular", "sturdy", "petite" and "lean" all came out as the first
    (bodylab calibrate, 2026-12-10). Named twice and with the opposite build in the negative, a build
    moves further: Vidhi's lock drew a torso 2.23 wide (chest + waist + hip, as shares of its length;
    three figures) against 2.00 with nothing named (six). A dossier that names both sides ("petite ... strong") gets no negative, and
    neither does the player: the heavy words are the wrong opposite for a man's lean build."""
    own = build_words(c)
    if not own:
        return "", ""
    heavy, light = bool(_HEAVY.search(own)), bool(_LIGHT.search(own))
    neg = "" if c["kind"] == "player" or heavy == light else (THIN if heavy else HEAVY)
    return f"{own}, {own}", neg

def middle(reads):
    """The median of each silhouette measure over a list of reads, with the number of reads."""
    reads = [r for r in reads if r]; out = {"n": len(reads)}
    for k in SHAPE:
        v = [r[k] for r in reads if k in r]
        if v:
            out[k] = round(float(np.median(v)), 3)
    return out

def spread(reads):
    """Mean and standard deviation of each silhouette measure over a list of reads."""
    out = {"n": len(reads)}
    for k in SHAPE + ("head",):
        v = [r[k] for r in reads if k in r]
        if v:
            out[k] = (round(float(np.mean(v)), 3), round(float(np.std(v)), 3))
    return out
