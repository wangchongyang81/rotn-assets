"""Step 3: choose the hero. Auto-pick (owner may veto from the sheet): single clear face, prompt
adherence by CLIP, gate 0 clean. Usage: pick.py <id> [seed-to-force]"""
import json, sys, shutil, torch
from transformers import CLIPModel, CLIPProcessor
from common import *

c = character(sys.argv[1]); d = cdir(c, "candidates"); face = Face()
model = CLIPModel.from_pretrained(MODELS / "clip", torch_dtype=torch.float16).to("cuda")
proc = CLIPProcessor.from_pretrained(MODELS / "clip")
text = f"photo of {subject(c)}, {c['pos']}"[:300]
scores = []
for p in sorted(d.glob("cand-*.png")):
    img = Image.open(p).convert("RGB"); e = face.embed(img)
    if e is None:
        continue
    inp = proc(text=[text], images=img, return_tensors="pt", padding=True, truncation=True).to("cuda")
    with torch.no_grad():
        s = model(**{k: (v.half() if v.dtype == torch.float32 else v) for k, v in inp.items()}).logits_per_image.item()
    scores.append({"file": p.name, "clip": round(s, 3), "det": round(e[1], 3), "score": round(s + 10 * e[1], 3)})
scores.sort(key=lambda r: -r["score"])
force = sys.argv[2] if len(sys.argv) > 2 else None
best = next((r for r in scores if force and r["file"] == f"cand-{force}.png"), scores[0])
hero = cdir(c, "anchors") / "hero.png"; shutil.copy(d / best["file"], hero)
contact_sheet([d / r["file"] for r in scores], cdir(c, "review") / "candidates-sheet.jpg")
(cdir(c, "anchors") / "pick.json").write_text(json.dumps({"hero": best, "ranked": scores, "forced": bool(force)}, indent=1))
log(c, f"hero: {best['file']} score {best['score']} ({len(scores)} with one face)")
