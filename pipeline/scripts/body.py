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
