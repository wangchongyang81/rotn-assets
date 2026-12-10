"""Which expression reader can be trusted (identity audit, 2026-12-10)?
The first reader (models/gate/expression, trained on FER-2013) called a face that the eye reads as
frightened "angry". This runs every reader found under models/gate/expression* over the tiles of an
exprlab sheet and prints them side by side, one line per tile, so the reads can be set against the
picture. The tiles are the gated ones the lab kept; a grey tile is skipped.
Usage: readerlab.py <exprlab json> [more json ...]"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
from transformers import pipeline as hf_pipeline
from common import *

# The BEiT reader's config names its classes LABEL_0..6; its card lists them in this order.
BEIT = ["angry", "disgust", "fear", "happy", "neutral", "sad", "surprise"]
ALIAS = {"anger": "angry", "happiness": "happy", "sadness": "sad"}
face = Face(); readers = {}
for d in sorted((MODELS / "gate").glob("expression*")):
    if (d / "config.json").exists():
        readers[d.name.replace("expression", "") or "-fer"] = hf_pipeline("image-classification", model=str(d), device=0, top_k=7)

def read(name, crop):
    out = {}
    for x in readers[name](crop):
        k = x["label"].lower()
        k = BEIT[int(k.split("_")[1])] if k.startswith("label_") else ALIAS.get(k, k)
        out[k] = x["score"]
    return out

for jf in sys.argv[1:]:
    jf = pathlib.Path(jf); rows = json.loads(jf.read_text())["rows"]; sheet = Image.open(jf.with_suffix(".jpg")).convert("RGB")
    cols = sheet.width // 256; agree = {n: 0 for n in readers}; seen = 0
    print(f"== {jf.name}: {len(rows)} tiles, {cols} to a row; readers {list(readers)}")
    for i, r in enumerate(rows):
        if not r.get("gate") or "arc" not in r:
            continue
        tile = sheet.crop(((i % cols) * 256, (i // cols) * 256, (i % cols) * 256 + 256, (i // cols) * 256 + 256))
        fs = face.all(tile)
        if len(fs) != 1:
            print(i, r["tag"][:28], r["expr"], "no single face on the tile"); continue
        crop = head_crop(tile, fs[0].bbox, 1.4, 0.0); line = []; seen += 1
        for n in readers:
            p = read(n, crop); top = sorted(p, key=p.get, reverse=True)[:2]
            line.append(f"{n} {top[0]} {p[top[0]]:.2f} / {top[1]} {p[top[1]]:.2f}")
            agree[n] += top[0] == r["top"]
        print(f"{i:3d} {r['tag'][:30]:<30} {r['expr']:<10} full-size read {r['top']:<8} | " + " | ".join(line), flush=True)
    print("tops equal to the full-size read:", agree, "of", seen)
