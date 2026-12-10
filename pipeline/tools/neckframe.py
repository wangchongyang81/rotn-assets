"""Where does a retrained lock's longer neck come from? (identity audit, 2026-12-10: 18 Vama's retrain read
0.69 on the neck check against her first lock's 0.62, and 02 Nila's 0.55 against 0.49.)
Draws the neck check's figures (idcheck.necks: same words, same seeds) three ways: with no lock, with the
first lock and with the retrained one. For each figure it prints how far down the figure runs
(Shape.shows), the share of the frame's height its face takes, its neck, and the neck read again on a
half-size copy of the same picture.
  - If a neck reads longer the smaller its face is in the frame, whichever lock drew it, the longer neck
    belongs to the framing (the checkpoint's habit with small figures) and the retrain only changed the
    framing.
  - If the half-size copy reads differently from the picture itself, part of it is the measure.
  - If the retrained lock reads longer at the same face size, the retrain taught it.
A figure that fails gate 0 is a grey tile in the sheet; it is measured and thrown away, as idcheck does.
With ROTN_NECK_NEG=1 the same figures are drawn with no lock and with the retrained one, each with and
without the stretched neck named in the negative prompt (body.NECK_NEG, as the body set and the anchors
are drawn): does naming it shorten the neck?
Usage: neckframe.py <id> [n figures, default 8] [lora to read as "new", default lora2/<trigger>.safetensors]
Writes logs/audit/neckframe-<id>[-neg].json and .jpg."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import numpy as np, torch
from common import *
from body import Shape, neck_cap, NECK_NEG

c = character(sys.argv[1]); n = int(sys.argv[2]) if len(sys.argv) > 2 else 8
live = cdir(c, "lora") / f"{c['trigger']}.safetensors"; v1 = cdir(c, "lora") / f"{c['trigger']}-v1.safetensors"
new = pathlib.Path(sys.argv[3]) if len(sys.argv) > 3 else cdir(c, "lora2") / f"{c['trigger']}.safetensors"
first = v1 if v1.exists() else live
if not new.exists():
    sys.exit(f"no retrained lock at {new}")
shape, face, gate = Shape(), Face(), Gate(); pipe = load_sdxl()
out = ROOT / "logs" / "audit"; out.mkdir(parents=True, exist_ok=True)
text = (f"{c['trigger']}, full body photograph of {subject(c)}, standing facing the camera, "
        + his_her(c, "arms relaxed at her sides") + ", wearing a fitted long-sleeved top with a round neckline and "
        "slim trousers, in a plain sunlit courtyard, overcast diffuse light, neutral expression, fully clothed, sharp focus")
neg = f"{negative(c)}, cropped, close-up, {HAIR_NEG}"
rows, tiles = [], []
NEG = os.environ.get("ROTN_NECK_NEG") == "1"; name = f"neckframe-{c['id']}" + ("-neg" if NEG else "")
conds = ([("none", None, ""), ("none+neg", None, f", {NECK_NEG}"), ("new", new, ""), ("new+neg", new, f", {NECK_NEG}")] if NEG
         else [("none", None, ""), ("first", first, ""), ("new", new, "")])
for tag, lora, extra in conds:
    pipe.unload_lora_weights()
    if lora is not None:
        pipe.load_lora_weights(str(lora), adapter_name="id"); pipe.set_adapters(["id"], adapter_weights=[0.85])
    for i in range(n):
        img = pipe(text, negative_prompt=neg + extra, width=832, height=1216, num_inference_steps=30, guidance_scale=5.5,
                   generator=torch.Generator("cuda").manual_seed(62500 + i)).images[0]
        ok, g = gate.check(img)      # a figure the gate turns down is measured like idcheck's and shown as a grey tile
        tiles.append(img.resize((208, 304)) if ok else Image.new("RGB", (208, 304), (70, 70, 70)))
        fs = face.all(img); f = fs[0] if len(fs) == 1 else None
        r, why = shape.neck(img, f); to, torso, _ = shape.shows(img)
        half = img.resize((img.width // 2, img.height // 2), Image.LANCZOS); hs = face.all(half)
        rh = shape.neck(half, hs[0] if len(hs) == 1 else None)[0]
        row = {"lock": tag, "seed": i, "gate": ok, "to": to, "face": round(float(f.bbox[3] - f.bbox[1]) / img.height, 3) if f else None,
               "neck": r["neck"] if r else None, "why": why, "neck_half": rh["neck"] if rh else None,
               "head_torso": round(float(f.bbox[3] - f.bbox[1]) / torso, 3) if f is not None and torso else None}
        rows.append(row); print(row, flush=True)
sheet = Image.new("RGB", (n * 208, len(conds) * 304), "black")
for i, t in enumerate(tiles):
    sheet.paste(t, ((i % n) * 208, (i // n) * 304))
sheet.save(out / f"{name}.jpg", quality=88)
med = lambda v: round(float(np.median(v)), 3) if v else None
for tag in [t for t, _, _ in conds]:
    mine = [r for r in rows if r["lock"] == tag]; got = [r for r in mine if r["neck"] is not None]
    both = [r for r in got if r["neck_half"] is not None]
    print("TABLE", f"{tag:<9}", "figures", len(mine), "passed gate 0", sum(1 for r in mine if r["gate"]), "necks read", len(got), "neck", med([r["neck"] for r in got]),
          "face share", med([r["face"] for r in mine if r["face"]]), "head/torso", med([r["head_torso"] for r in mine if r["head_torso"]]),
          "reach", {k: sum(1 for r in mine if r["to"] == k) for k in ("feet", "knees", "hips", "shoulders", "none")},
          "| same pictures: full size", med([r["neck"] for r in both]), "half size", med([r["neck_half"] for r in both]), flush=True)
got = [r for r in rows if r["neck"] is not None and r["face"]]
if len(got) >= 6:
    x = np.array([r["face"] for r in got]); y = np.array([r["neck"] for r in got])
    print("ALL", len(got), "necks; correlation of neck with face share", round(float(np.corrcoef(x, y)[0, 1]), 2),
          "| her cap", neck_cap(c), flush=True)
(out / f"{name}.json").write_text(json.dumps(rows, indent=1)); print("NECKFRAME DONE")
