"""The expression drivers for LivePortrait (livep.py): a small library of faces, a few for each of
the eight named expressions, each showing its expression plainly and facing the camera.

They are drawn by the checkpoint alone, of nobody: no lock, no reference picture, a generic adult.
A driver is kept when it passes gate 0, shows one face turned no more than 15 degrees, and both the
readers' rule (expr.Reader) and the lead's eye agree it shows the expression: the sheet this writes
(logs/audit/drivers.jpg) is looked at before the library is used, and a driver that reads wrong to
the eye is deleted by name. The library is made once and used for every character.
Usage: drivers.py [per expression, default 3]"""
import json, sys, torch
from common import *
from expr import EXPR, Reader, SHOWN, expressive

PER = int(sys.argv[1]) if len(sys.argv) > 1 else 3; TRIES = 12
out = MODELS / "liveportrait" / "drivers"; out.mkdir(parents=True, exist_ok=True)
for stale in out.glob("*"):
    stale.unlink()
gate, face, reader = Gate(), Face(wide=True), Reader(); pipe = load_sdxl()
NEG = (expressive(HOUSE_NEG) + f", {HAIR_NEG}, head turned, profile, looking away, tilted head, hands near the face, "
       "hair over the face")
rows = []; kept = []
for i, (name, phrase) in enumerate(EXPR.items()):
    found = []
    for t in range(TRIES):
        text = (f"head and shoulders portrait photograph of an adult woman age 30 {phrase}, facing the camera, head upright, "
                "hair tied back, wearing a plain high-necked long-sleeved top, plain grey background, even studio light, sharp focus")
        img = pipe(text, negative_prompt=NEG, width=1024, height=1024, num_inference_steps=30, guidance_scale=6.5,
                   generator=torch.Generator("cuda").manual_seed(65000 + 100 * i + t)).images[0]
        ok, g = gate.check(img); fs = face.all(img)
        if not ok or len(fs) != 1:
            continue
        yaw = abs(float(fs[0].pose[1])) if getattr(fs[0], "pose", None) is not None else 0.0
        shows, tops = reader.shows(name, img, fs[0].bbox)
        print(name, t, "shows", shows, tops, "yaw", round(yaw), "age", g["age_est"], flush=True)
        if yaw <= 15 and shows >= SHOWN:
            found.append((shows, t, img, tops))
    found.sort(key=lambda x: -x[0])
    for k, (shows, t, img, tops) in enumerate(found[:PER]):
        fn = out / f"{name}-{k + 1}.png"; img.save(fn); kept.append(fn)
        rows.append({"file": fn.name, "expression": name, "shows": shows, "reads": tops, "seed": 65000 + 100 * i + t})
    print("DRIVERS", name, f"{min(PER, len(found))} kept of {len(found)} that showed it in {TRIES} tries", flush=True)
(out / "drivers.json").write_text(json.dumps({"words": EXPR, "drivers": rows}, indent=1))
(ROOT / "logs" / "audit").mkdir(parents=True, exist_ok=True)
contact_sheet(kept, ROOT / "logs" / "audit" / "drivers.jpg", cols=PER)
print("DRIVERS DONE", len(rows))
