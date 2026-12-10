"""How much of the body a body set shows (identity audit, 2026-12-10, after 10 Vidhi's retrained lock
did not take her build). For each image of a character's body set: how far down the figure runs
(body.Shape.shows: shoulders, hips, knees or feet), the share of the picture's height its face takes,
and the outfit, pose and framing its prompt asked for. Prints a line per image and the count by
reach and by framing asked for. Reads only; writes nothing.
Usage: setshape.py <id> [folder under work/NN, default idset/body]"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
from collections import Counter
from common import *
from body import Shape

c = character(sys.argv[1]); sub = sys.argv[2] if len(sys.argv) > 2 else "idset/body"
src = cdir(c) / sub; meta = src.parent / f"{src.name}.json"
items = {m["file"]: m for m in json.loads(meta.read_text())["items"]} if meta.exists() else {}
shape, face = Shape(), Face()
reach, asked = Counter(), Counter()
for p in sorted(src.glob("*.png")):
    img = Image.open(p).convert("RGB"); fs = face.all(img); m = items.get(p.stem, {})
    to, torso, behind = shape.shows(img)
    share = round(float(fs[0].bbox[3] - fs[0].bbox[1]) / img.height, 3) if len(fs) == 1 else None
    reach[to] += 1; asked[(m.get("framing", "?"), to)] += 1
    print(f"{p.stem} {img.width}x{img.height} to {to:<9}{' BEHIND' if behind else ''} torso {torso or 0:>4.0f}px face {share} | {m.get('framing', '?')} | "
          f"{m.get('wardrobe', '?')[:40]} | {m.get('pose', '?')[:40]}", flush=True)
print("REACH", dict(reach)); print("ASKED", {f"{k[0]} -> {k[1]}": v for k, v in sorted(asked.items())})
