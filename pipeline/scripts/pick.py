"""Step 3: choose the hero. Auto-pick (owner may veto from the sheet): single clear face, prompt
adherence by CLIP, gate 0 clean. Usage: pick.py <id> [seed-to-force]"""
import json, sys, shutil, torch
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

prefer = [proc(text=pair, return_tensors="pt", padding=True).to("cuda") for pair in c.get("pick_prefer", [])]

def prefer_prob(img):
    """CLIP zero-shot on the dossier's hero checks (e.g. hair and beard): the weakest P(first label)."""
    if not prefer:
        return 1.0
    inp = proc(images=img, return_tensors="pt").to("cuda"); ps = []
    with torch.no_grad():
        for t in prefer:
            o = model(input_ids=t["input_ids"], attention_mask=t["attention_mask"], pixel_values=inp["pixel_values"].half())
            ps.append(o.logits_per_image.softmax(-1)[0, 0].item())
    return min(ps)

scores = []; skipped = 0
for p in sorted(d.glob("cand-*.png")):
    img = Image.open(p).convert("RGB"); e = face.embed(img)
    if e is None or e[1] < 0.80:     # Mitali's 0.75 hero gave every later face a noisy target (best 0.41)
        skipped += e is not None; continue
    hp, pp = heritage_prob(img), prefer_prob(img)
    if hp < 0.5 or pp < 0.5:
        skipped += 1; continue
    inp = proc(text=[text], images=img, return_tensors="pt", padding=True, truncation=True).to("cuda")
    with torch.no_grad():
        s = model(**{k: (v.half() if v.dtype == torch.float32 else v) for k, v in inp.items()}).logits_per_image.item()
    scores.append({"file": p.name, "clip": round(s, 3), "det": round(e[1], 3), "heritage": round(hp, 3), "prefer": round(pp, 3),
                   "score": round(s + 10 * e[1] + 10 * hp + 10 * pp, 3)})
if not scores:
    sys.exit(f"no candidate passed the heritage and dossier checks ({skipped} skipped); rerun candidates")
scores.sort(key=lambda r: -r["score"])
force = sys.argv[2] if len(sys.argv) > 2 else None
best = next((r for r in scores if force and r["file"] == f"cand-{force}.png"), scores[0])
hero = cdir(c, "anchors") / "hero.png"; shutil.copy(d / best["file"], hero)
contact_sheet([d / r["file"] for r in scores], cdir(c, "review") / "candidates-sheet.jpg")
(cdir(c, "anchors") / "pick.json").write_text(json.dumps({"hero": best, "ranked": scores, "forced": bool(force)}, indent=1))
log(c, f"hero: {best['file']} score {best['score']} heritage {best['heritage']} "
       f"({len(scores)} eligible, {skipped} skipped by heritage or dossier checks)")
