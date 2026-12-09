"""Step 3: propose the hero. Hard rules: one clear face (detector >= 0.80, at least 120 px wide),
turned to the camera (yaw and pitch within 30 degrees), reading as the dossier heritage. The hero
reads (head uncovered, calm mouth, the dossier's hair) and CLIP prompt adherence rank what is left;
a read under 0.5 on the proposed hero, or one that most of the pool fails, is logged as a warning.
The hero's face crop (anchors/hero-face.png) is what the set engine and the training see, so it
must pass gate 0 as an image of its own, and its age read ranks with the frame's: a hero the age
classifier half doubts hands that doubt to its whole set (Raudri: 27 of 40 set images).
The pick is a proposal: nothing is trained on it until the lead approves it from
review/hero-card.jpg (hero.sh approve). Usage: pick.py <id> [seed-to-force]"""
import json, sys, shutil, textwrap, torch
import numpy as np
from PIL import ImageDraw
from transformers import CLIPModel, CLIPProcessor
from common import *

c = character(sys.argv[1]); d = cdir(c, "candidates"); face = Face(); gate = Gate()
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
scores, skipped, crops = [], {}, {}
for p in sorted(d.glob("cand-*.png")):
    img = Image.open(p).convert("RGB"); fs = face.app.get(np.array(img)[:, :, ::-1])
    if len(fs) != 1 or fs[0].det_score < 0.80 or fs[0].bbox[2] - fs[0].bbox[0] < MIN_FACE:
        skipped[p.name] = "face"; continue     # Mitali's 0.75 hero gave every later face a noisy target (best 0.41)
    f = fs[0]; det, width = float(f.det_score), float(f.bbox[2] - f.bbox[0])
    pitch, yaw = abs(float(f.pose[0])), abs(float(f.pose[1]))
    if yaw > MAX_TURN or pitch > MAX_TURN:
        skipped[p.name] = "turned"; continue
    # Gate 0 again: it may be stricter now than when the candidate was rendered, and a reject is deleted.
    ok, g = gate.check(img)
    if not ok:
        log(c, f"pick: gate0 reject {p.name} {g}"); p.unlink(); skipped[p.name] = "gate"; continue
    hp = heritage_prob(img)
    if hp < 0.5:
        skipped[p.name] = "heritage"; continue
    try:
        crop = face_crop(img, face); cok, cg = gate.check(crop)
    except RuntimeError as e:
        cok, cg = False, str(e)
    if not cok:     # the candidate stays in the pool (its own frame passed); it cannot be a hero
        log(c, f"pick: {p.name} cannot be the hero, its face crop fails gate 0 {cg}")
        skipped[p.name] = "crop"; continue
    crops[p.name] = crop; young, crop20 = max(g["under20"], g["face20"]), max(cg["under20"], cg["face20"])
    ps = checks.probs(img, f.bbox)
    inp = proc(text=[text], images=img, return_tensors="pt", padding=True, truncation=True).to("cuda")
    with torch.no_grad():
        s = model(**{k: (v.half() if v.dtype == torch.float32 else v) for k, v in inp.items()}).logits_per_image.item()
    low, mean = (min(ps), sum(ps) / len(ps)) if ps else (1.0, 1.0)
    scores.append({"file": p.name, "clip": round(s, 3), "det": round(det, 3), "heritage": round(hp, 3),
                   "checks": dict(zip(checks.names, ps)), "yaw": round(yaw, 1), "pitch": round(pitch, 1),
                   "face_px": int(width), "bbox": [int(v) for v in f.bbox], "under20": young, "crop20": crop20,
                   "age_est": g["age_est"],
                   # The reads weigh most, then a frontal, larger face. A hero the age classifier half
                   # doubts hands that doubt to every image of its set and lock test (Varuni: 4 of 6
                   # candidates rejected), so a clearly adult read ranks first. The cast reads 24-25:
                   # an age estimate past 28 costs half a point a year (Prakriti's first proposal was
                   # estimated 35 and read near 30; the face estimated 24 was the better hero).
                   "score": round(s + 10 * det + 10 * hp + 10 * low + 5 * mean - 10 * max(young, crop20)
                                  + 0.2 * min((g["age_est"] or 22) - 22, 6)
                                  - 0.5 * min(max((g["age_est"] or 22) - 28, 0), 10) - 0.1 * yaw - 0.05 * pitch
                                  + min(width, 300) / 60, 3)})
scores.sort(key=lambda r: -r["score"])
force = sys.argv[2] if len(sys.argv) > 2 else None
best = next((r for r in scores if not force or r["file"] == f"cand-{force}.png"), None)
fails = {r: sum(1 for v in skipped.values() if v == r) for r in ("face", "turned", "gate", "heritage", "crop")}
if best is None and force:
    sys.exit(f"cand-{force}.png cannot be the hero: {skipped.get(f'cand-{force}.png', 'no such candidate')}")
if best is None:
    log(c, f"pick: no candidate has a usable face; skipped {fails}")
    print(f"no candidate has a usable face {fails}; fix the dossier tokens and rerun candidates", file=sys.stderr)
    sys.exit(3)
# Warnings for the reviewer: a read the proposed hero fails, and a read most of the pool fails (then
# the dossier's tokens are not giving the dossier's look and a re-pick will not help).
warn = [f"{n} {q}" for n, q in best["checks"].items() if q < 0.5]
if max(best["under20"], best["crop20"]) >= 0.3:
    warn.append(f"under-20 read {best['under20']} on the frame and face, {best['crop20']} on the hero crop")
if (best["age_est"] or 0) >= 31:
    warn.append(f"age estimate {best['age_est']}: check that the face reads 24-25")
pool = {n: sum(1 for r in scores if r["checks"][n] >= 0.5) for n in checks.names}
warn += [f"pool: {n} holds on {k} of {len(scores)}" for n, k in pool.items() if k < len(scores) / 4]

def card(out):
    """Review card: the proposed hero, its head crop with the reads and the dossier look, and the
    next six candidates in rank order."""
    hero = Image.open(d / best["file"]).convert("RGB")
    sheet = Image.new("RGB", (500 + 350 + 3 * 150, 750), "black"); dr = ImageDraw.Draw(sheet)
    sheet.paste(hero.resize((500, 750)), (0, 0)); sheet.paste(head_crop(hero, best["bbox"]).resize((350, 350)), (500, 0))
    lines = [f"{c['id']} {c['name']}   {best['file']}{'   (forced)' if force else ''}",
             f"{c['heritage']}, age {c.get('age', '')}",
             f"heritage {best['heritage']}  det {best['det']}  yaw {best['yaw']}  pitch {best['pitch']}  face {best['face_px']} px",
             f"{'LOW' if max(best['under20'], best['crop20']) >= 0.3 else 'ok '} adult read: under-20 {best['under20']} frame/face, {best['crop20']} crop  age est {best['age_est']}",
             f"{len(scores)} usable of {len(scores) + len(skipped)}; skipped {fails}"]
    lines += [f"{'ok ' if q >= 0.5 else 'LOW'} {n} {q}   (pool {pool[n]}/{len(scores)})" for n, q in best["checks"].items()]
    lines += [""] + textwrap.wrap("look: " + c["pos"], 56) + [""] + textwrap.wrap("wears: " + c["signature"], 56)
    for i, t in enumerate(lines[:35]):
        dr.text((505, 356 + 11 * i), t, fill=(255, 110, 110) if t.startswith("LOW") else (230, 230, 230))
    for i, r in enumerate([r for r in scores if r is not best][:6]):
        x, y = 850 + (i % 3) * 150, (i // 3) * 375; im = Image.open(d / r["file"]).convert("RGB")
        sheet.paste(im.resize((150, 225)), (x, y)); sheet.paste(head_crop(im, r["bbox"]).resize((150, 150)), (x, y + 225))
        dr.rectangle((x, y, x + 34, y + 12), fill="black"); dr.text((x + 2, y), r["file"][5:9], fill=(255, 255, 0))
    sheet.save(out, quality=88)

a = cdir(c, "anchors"); shutil.copy(d / best["file"], a / "hero.png")
(a / "approved").unlink(missing_ok=True)                    # a re-pick must not keep the old approval
crops[best["file"]].save(a / "hero-face.png")
contact_sheet([d / r["file"] for r in scores], cdir(c, "review") / "candidates-sheet.jpg")
card(cdir(c, "review") / "hero-card.jpg")
(a / "pick.json").write_text(json.dumps({"hero": best, "ranked": scores, "forced": bool(force), "skipped": skipped,
                                         "pool": pool, "warn": warn}, indent=1))
log(c, f"hero: {best['file']} score {best['score']} heritage {best['heritage']} reads {best['checks']} yaw {best['yaw']} "
       f"({len(scores)} usable; skipped {fails})" + (f" WARN {'; '.join(warn)}" if warn else "") + " -- awaits approval")
