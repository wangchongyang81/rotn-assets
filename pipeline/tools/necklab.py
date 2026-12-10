"""Neck proportions across what the pipeline has kept (owner's instruction of 2026-12-10: "take extra
care about neck proportions"). Reads body.Shape.neck off every first-run set image, every anchor and
every new body-set image where it can be read, prints each character's middle and spread, and writes
a sheet of the longest and the shortest necks (head and shoulders, from images that were already
kept and gated) so the numbers can be set against the eye.
Usage: necklab.py [id ...]     (default: every character)
Writes logs/audit/necklab.json and necklab.jpg."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import numpy as np
from common import *
from body import Shape

shape, face = Shape(), Face()
ids = sys.argv[1:] or [c["id"] for c in characters()]
rows = []
for cid in ids:
    c = character(cid)
    groups = {"set": sorted(cdir(c, "dataset").glob("10_*/*.png")), "anchor": sorted(cdir(c, "anchors").glob("*.png")),
              "body": sorted((cdir(c) / "idset" / "body").glob("*.png")) if (cdir(c) / "idset" / "body").exists() else []}
    mine = []
    for g, files in groups.items():
        for f in files:
            if f.name in ("hero-face.png",):
                continue
            try:
                img = Image.open(f).convert("RGB")
            except FileNotFoundError:        # a lane moved it meanwhile
                continue
            fs = face.all(img); r, why = shape.neck(img, fs[0] if len(fs) == 1 else None)
            if r:
                mine.append({"id": cid, "group": g, "file": str(f), **r})
    rows += mine
    for g in groups:
        v = [m["neck"] for m in mine if m["group"] == g]; w = [m["neck_w"] for m in mine if m["group"] == g and "neck_w" in m]
        if v:
            print(f"{cid} {c['name']:<10} {g:<6} n {len(v):>2} neck {np.median(v):.2f} ({min(v):.2f}-{max(v):.2f})"
                  + (f" width {np.median(w):.2f}" if w else ""), flush=True)
v = np.array([m["neck"] for m in rows]); w = np.array([m["neck_w"] for m in rows if "neck_w" in m])
print("ALL n", len(v), "neck percentiles 2/10/25/50/75/90/98:", [round(float(x), 2) for x in np.percentile(v, [2, 10, 25, 50, 75, 90, 98])])
print("ALL width percentiles 2/10/50/90/98:", [round(float(x), 2) for x in np.percentile(w, [2, 10, 50, 90, 98])])
out = ROOT / "logs" / "audit"; out.mkdir(parents=True, exist_ok=True)
(out / "necklab.json").write_text(json.dumps(rows, indent=1))
order = sorted(rows, key=lambda m: m["neck"]); pick = order[-24:][::-1] + order[:8]
tiles = []
for m in pick:
    if not pathlib.Path(m["file"]).exists():
        continue
    img = Image.open(m["file"]).convert("RGB"); fs = face.all(img)
    tiles.append(head_crop(img, fs[0].bbox, 4.2, -0.55).resize((256, 256)) if len(fs) == 1 else img.resize((256, 256)))
sheet = Image.new("RGB", (8 * 256, 4 * 256), "black")
for i, t in enumerate(tiles):
    sheet.paste(t, ((i % 8) * 256, (i // 8) * 256))
sheet.save(out / "necklab.jpg", quality=86)
print("SHEET", [(m["id"], pathlib.Path(m["file"]).stem[-10:], m["neck"], m.get("neck_w")) for m in pick])
print("NECKLAB DONE")
