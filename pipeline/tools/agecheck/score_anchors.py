"""0a + 0d: gate 0 scores on every live clothed anchor in the hub (no renders). Pass is not evidence of adult."""
import json, pathlib, sys
sys.path.insert(0, "/workspace/rotn/rotn-assets/pipeline/scripts")
from common import *
gate = Gate(); H = pathlib.Path("/workspace/rotn/hub/characters"); rows = []
for d in sorted(H.iterdir()):
    for p in sorted((d / "anchors").glob("*.png")):
        if p.name == "hero-face.png":
            continue
        ok, g = gate.check(Image.open(p).convert("RGB"))
        r = {"character": "CH" + d.name[:2], "dir": d.name, "anchor": p.stem, "gate_ok": ok, **g}
        rows.append(r); print(json.dumps(r), flush=True)
json.dump(rows, open("/workspace/rotn/logs/agecheck2/anchor_scores.json", "w"), indent=1)
print("done")
