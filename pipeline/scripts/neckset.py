"""The neck rule (body.py) applied to a body set that was made before it: every image whose neck
can be read and reads over her cap is moved out to idset/body-neck/, and body.json is rewritten.
A set left with fewer than 18 images is a result (exit 3): it has to be built again with idset.py.
Usage: neckset.py <id>"""
import json, shutil, sys
from common import *
from body import Shape, neck_ok, neck_cap

c = character(sys.argv[1]); shape, face = Shape(), Face()
dj = cdir(c, "idset") / "body.json"; d = json.loads(dj.read_text()); src = cdir(c, "idset", "body"); gone = cdir(c, "idset", "body-neck")
kept, out = [], []
for m in d["items"]:
    p = src / f"{m['file']}.png"
    if not p.exists():
        continue
    img = Image.open(p).convert("RGB"); fs = face.all(img)
    fine, read = neck_ok(c, shape, img, fs[0] if len(fs) == 1 else None)
    m["neck"] = read
    if fine:
        kept.append(m)
    else:
        out.append(m)
        for q in (p, p.with_suffix(".txt")):
            if q.exists():
                shutil.move(str(q), gone / q.name)
reads = sorted(m["neck"] for m in kept if m["neck"] is not None)
d.update(items=kept, kept=len(kept), neck={"cap": neck_cap(c), "left_out": [(m["file"], m["neck"]) for m in out],
                                          "read": len(reads), "middle": reads[len(reads) // 2] if reads else None})
dj.write_text(json.dumps(d, indent=1))
contact_sheet(sorted(src.glob("*.png")), cdir(c, "review") / "idset-body-sheet.jpg")
log(c, f"neckset: {len(kept)} kept, {len(out)} left out for a neck over {neck_cap(c)} "
       f"({', '.join(str(m['neck']) for m in out) or 'none'}); necks read on {len(reads)}, middle {d['neck']['middle']}")
if len(kept) < 18:
    print("the body set is too small without them", file=sys.stderr); sys.exit(3)
