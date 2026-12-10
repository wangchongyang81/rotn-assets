"""Body experiments for the identity audit (2026-12-10): is there a read that tells builds apart,
and can a build be drawn on purpose?
Every cell is the measuring pose: one figure, upright, facing the camera, hands on the head, in a
fitted top and slim trousers. The silhouette read (body.Shape) gives the torso's widths as shares of
its length. A cell is gated before its picture is kept; a cell that fails gate 0 is a grey tile.
Usage:
  bodylab.py calibrate [seeds]      the checkpoint alone, eight builds named in the prompt
  bodylab.py lock <id> [seeds]      a character's lock: with her dossier build named and pushed,
                                    with nothing named, and with the opposite build named
Writes logs/audit/bodylab-<what>.json and .jpg; prints one line per cell and a table."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import torch
from common import *
from body import Shape, SHAPE, spread, build_words

BUILDS = {"slim": "very slim and slender with narrow hips", "lean": "tall, lean and long-limbed",
          "petite": "petite and small-framed", "athletic": "athletic and toned",
          "muscular": "broad-shouldered, muscular and powerful", "sturdy": "sturdy, solid and stocky",
          "curvy": "soft and curvy with a full bust and wide full hips", "full": "full-figured, plus-size and heavyset"}
POSE = ("standing upright facing the camera with both arms raised and her hands resting on top of her head, "
        "wearing a fitted long-sleeved jersey top tucked into slim trousers, in a plain sunlit courtyard, overcast diffuse light")
LOOK = "neutral expression, fully clothed, sharp focus, full body photograph from head to feet"
THIN = "slim, slender, skinny, thin, narrow shoulders, narrow hips, petite"
HEAVY = "heavy, plus-size, wide hips, broad shoulders, muscular, stocky"
G = lambda seed: torch.Generator("cuda").manual_seed(seed)
what = sys.argv[1]; shape, gate, face = Shape(), Gate(), Face()
out = ROOT / "logs" / "audit"; out.mkdir(parents=True, exist_ok=True); tiles = []; table = {}

def cell(pipe, tag, text, neg, seed):
    img = pipe(text, negative_prompt=neg, width=832, height=1216, num_inference_steps=30, guidance_scale=5.5,
               generator=G(seed)).images[0]
    ok, g = gate.check(img); fs = face.all(img)
    r, why = shape.read(img, fs[0] if len(fs) == 1 else None)
    tiles.append(img.resize((208, 304)) if ok else Image.new("RGB", (208, 304), (70, 70, 70)))
    print(tag, seed, "gate", ok, r if r else f"no read: {why}", flush=True)
    return r

def finish(name, cols):
    sheet = Image.new("RGB", (cols * 208, -(-len(tiles) // cols) * 304), "black")
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % cols) * 208, (i // cols) * 304))
    sheet.save(out / f"bodylab-{name}.jpg", quality=88)
    for tag, reads in table.items():
        print("TABLE", f"{tag:<22}", spread(reads), flush=True)
    (out / f"bodylab-{name}.json").write_text(json.dumps({t: {"reads": r, "spread": spread(r)} for t, r in table.items()}, indent=1))
    print("BODYLAB DONE")

if what == "calibrate":
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 5; pipe = load_sdxl()
    for tag, build in BUILDS.items():
        heavy = tag in ("muscular", "sturdy", "curvy", "full")
        text = f"full body photograph of an adult woman age 27, {build}, {POSE}, {LOOK}"
        neg = f"{HOUSE_NEG}, {THIN if heavy else HEAVY}, cropped, close-up, {HAIR_NEG}"
        table[tag] = [r for r in (cell(pipe, tag, text, neg, 67000 + i) for i in range(n)) if r]
    finish("calibrate", n)
elif what == "lock":
    c = character(sys.argv[2]); n = int(sys.argv[3]) if len(sys.argv) > 3 else 6
    pipe = load_sdxl(cdir(c, "lora") / f"{c['trigger']}.safetensors", 0.85); own = build_words(c)
    heavy = any(w in own for w in ("full", "sturdy", "solid", "broad", "muscular", "hips", "soft", "curv", "square"))
    base = f"{c['trigger']}, full body photograph of {subject(c)}"
    ways = {"named and pushed": (f"{base}, {own}, {own}, {his_her(c, POSE)}, {LOOK}", THIN if heavy else HEAVY),
            "nothing named": (f"{base}, {his_her(c, POSE)}, {LOOK}", ""),
            "opposite named": (f"{base}, {BUILDS['slim'] if heavy else BUILDS['full']}, {his_her(c, POSE)}, {LOOK}", HEAVY if heavy else THIN)}
    for tag, (text, push) in ways.items():
        neg = f"{negative(c)}, {push + ', ' if push else ''}cropped, close-up, {HAIR_NEG}"
        table[tag] = [r for r in (cell(pipe, tag, text, neg, 67100 + i) for i in range(n)) if r]
    print("dossier build:", own, "| heavy side:", heavy)
    finish(f"lock-{c['id']}", n)
else:
    sys.exit(__doc__)
