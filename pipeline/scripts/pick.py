"""Step 3: choose the hero. Auto-pick (owner may veto from the sheet): one clear face turned to the
camera, the dossier heritage, every hero check passed on the head crop, then prompt adherence by CLIP.
Usage: pick.py <id> [seed-to-force]"""
import json, sys, shutil, torch
import numpy as np
from transformers import CLIPModel, CLIPProcessor
from common import *

c = character(sys.argv[1]); d = cdir(c, "candidates"); face = Face()
model = CLIPModel.from_pretrained(MODELS / "clip", torch_dtype=torch.float16).to("cuda")
proc = CLIPProcessor.from_pretrained(MODELS / "clip")
text = f"photo of {subject(c)}, {c['pos']}"[:300]
who = "man" if c["kind"] == "player" else "woman"
labels = [f"a photo of a {c['heritage']} {who}", f"a photo of an Indian {who}", f"a photo of a South Asian {who}"]
lab = proc(text=labels, return_tensors="pt", padding=True).to("cuda")

def heritage_prob(img):
    """CLIP zero-shot: probability the face reads as the dossier heritage rather than South Asian."""
    inp = proc(images=img, return_tensors="pt").to("cuda")
    with torch.no_grad():
        out = model(input_ids=lab["input_ids"], attention_mask=lab["attention_mask"],
                    pixel_values=inp["pixel_values"].half())
    return out.logits_per_image.softmax(-1)[0, 0].item()

checks = Checks(c.get("pick_prefer", []))
# A hero turned away or far from the lens is a weak identity source: Vaishnavi's (yaw 37) and Mitali
# v4's (yaw 25, detection 0.75) sets failed, and a 100 px face gives ArcFace little to hold.
MAX_TURN, MIN_FACE = 30, 120
scores = []; fails = {"face": 0, "turned": 0, "heritage": 0, **{k["name"]: 0 for k in checks.checks}}
for p in sorted(d.glob("cand-*.png")):
    img = Image.open(p).convert("RGB"); fs = face.app.get(np.array(img)[:, :, ::-1])
    if len(fs) != 1 or fs[0].det_score < 0.80 or fs[0].bbox[2] - fs[0].bbox[0] < MIN_FACE:
        fails["face"] += 1; continue      # Mitali's 0.75 hero gave every later face a noisy target (best 0.41)
    f = fs[0]; det, width = float(f.det_score), float(f.bbox[2] - f.bbox[0])
    pitch, yaw = abs(float(f.pose[0])), abs(float(f.pose[1]))
    if yaw > MAX_TURN or pitch > MAX_TURN:
        fails["turned"] += 1; continue
    hp = heritage_prob(img)
    if hp < 0.5:
        fails["heritage"] += 1; continue
    ps = checks.probs(head_crop(img, f.bbox))
    bad = [k["name"] for k, q in zip(checks.checks, ps) if q < 0.5]
    for b in bad:
        fails[b] += 1
    if bad:
        continue
    inp = proc(text=[text], images=img, return_tensors="pt", padding=True, truncation=True).to("cuda")
    with torch.no_grad():
        s = model(**{k: (v.half() if v.dtype == torch.float32 else v) for k, v in inp.items()}).logits_per_image.item()
    pp = min(ps) if ps else 1.0
    scores.append({"file": p.name, "clip": round(s, 3), "det": round(det, 3), "heritage": round(hp, 3), "prefer": round(pp, 3),
                   "checks": ps, "yaw": round(yaw, 1), "pitch": round(pitch, 1), "face_px": int(width),
                   # frontal, larger faces first among candidates that already pass everything
                   "score": round(s + 10 * det + 10 * hp + 10 * pp - 0.1 * yaw - 0.05 * pitch + min(width, 300) / 60, 3)})
if not scores:
    log(c, f"pick: no candidate passed; failures by check {fails}")
    sys.exit(f"no candidate passed the hero checks {fails}; fix the dossier tokens and rerun candidates")
scores.sort(key=lambda r: -r["score"])
force = sys.argv[2] if len(sys.argv) > 2 else None
best = next((r for r in scores if force and r["file"] == f"cand-{force}.png"), scores[0])
hero = cdir(c, "anchors") / "hero.png"; shutil.copy(d / best["file"], hero)
(cdir(c, "anchors") / "hero-face.png").unlink(missing_ok=True)      # a re-pick must not keep the old crop
contact_sheet([d / r["file"] for r in scores], cdir(c, "review") / "candidates-sheet.jpg")
(cdir(c, "anchors") / "pick.json").write_text(json.dumps({"hero": best, "ranked": scores, "forced": bool(force),
                                                          "failed": fails}, indent=1))
log(c, f"hero: {best['file']} score {best['score']} heritage {best['heritage']} checks {best['checks']} yaw {best['yaw']} "
       f"({len(scores)} eligible; skipped by check {fails})")
