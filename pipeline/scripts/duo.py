"""A cutscene with two locked characters.
Two locks loaded together blend their faces, so the scene is drawn without any lock and each face
is then painted again in its own region with its own lock:
  1. the scene, from the prompt alone: two figures, each described by her dossier's look and outfit;
  2. the faces are found and ordered left to right; for each, the square around the head is cut out,
     painted again at 1024 px with that character's lock (the outline of the head and the light stay,
     the face becomes hers) and blended back through a soft mask.
The finished picture passes gate 0 or is not kept. Each face's match to its own hero is printed, and
its match to the other's, which must be the lower one.
Usage: duo.py <left id> <right id> "<what they are doing, where, in what light>" <out.png> [seed]"""
import sys, numpy as np, torch
from diffusers import StableDiffusionXLInpaintPipeline
from PIL import ImageDraw, ImageFilter
from common import *
from body import neck_cap, NECK_CAP, NECK_NEG

a, b = character(sys.argv[1]), character(sys.argv[2]); scene, out = sys.argv[3], sys.argv[4]
seed = int(sys.argv[5]) if len(sys.argv) > 5 else 66000
gate, face = Gate(), Face()
heroes = [face.embed(hero_face(c, face))[0] for c in (a, b)]
who = lambda c: "man" if c["kind"] == "player" else "woman"
LOOK = "attractive, healthy clear skin, well-groomed, fully clothed"
neg = f"{HOUSE_NEG}, {a['neg']}, {b['neg']}, {LOOK_NEG}, {HAIR_NEG}, three people, crowd, extra person"
if all(neck_cap(c) == NECK_CAP for c in (a, b)):      # necks (body.py): the stretched neck is named, as in every set image and anchor
    neg += f", {NECK_NEG}"
text = (f"wide photograph of two adults, {scene}, on the left an adult {a['heritage']} {who(a)} with {a['pos']}, "
        f"wearing {a['signature']}, on the right an adult {b['heritage']} {who(b)} with {b['pos']}, wearing {b['signature']}, "
        f"both faces clearly visible, three-quarter body, {LOOK}, {HOUSE_POS}")
pipe = load_sdxl(); paint = Long(StableDiffusionXLInpaintPipeline(**pipe.components))
W, H = 1216, 832; base = None
for s in range(seed, seed + 8):           # a scene with exactly two faces, large enough to paint
    img = pipe(text, negative_prompt=neg, width=W, height=H, num_inference_steps=30, guidance_scale=5.0,
               generator=torch.Generator("cuda").manual_seed(s)).images[0]
    found = face.all(img)
    if len(found) == 2 and min(f.bbox[2] - f.bbox[0] for f in found) >= 60 and gate.check(img)[0]:
        base = img; break
if base is None:
    sys.exit("no scene with two clear faces passed gate 0 in eight tries")
img = base.copy(); boxes = [f.bbox for f in sorted(found, key=lambda f: f.bbox[0])]
for c, box in zip((a, b), boxes):
    x0, y0, x1, y1 = (float(v) for v in box); fw, fh = x1 - x0, y1 - y0
    side = int(min(2.6 * max(fw, fh), W, H)); left = int(min(max((x0 + x1) / 2 - side / 2, 0), W - side))
    top = int(min(max((y0 + y1) / 2 - 0.15 * fh - side / 2, 0), H - side))
    crop = img.crop((left, top, left + side, top + side)).resize((1024, 1024), Image.LANCZOS)
    k = 1024 / side; mask = Image.new("L", (1024, 1024), 0)      # the face and a margin of hair, soft at the edge
    ImageDraw.Draw(mask).ellipse(((x0 - left - 0.35 * fw) * k, (y0 - top - 0.55 * fh) * k,
                                  (x1 - left + 0.35 * fw) * k, (y1 - top + 0.30 * fh) * k), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(24))
    pipe.unload_lora_weights(); pipe.load_lora_weights(str(cdir(c, "lora") / f"{c['trigger']}.safetensors"), adapter_name="id")
    pipe.set_adapters(["id"], adapter_weights=[0.9])
    new = paint(f"{c['trigger']}, close-up portrait photograph of {subject(c)}, {c['pos']}, {LOOK}, {c['heritage']} face, {HOUSE_POS}",
                negative_prompt=f"{negative(c)}, {LOOK_NEG}, {HAIR_NEG}", image=crop, mask_image=mask, strength=0.6,
                width=1024, height=1024, num_inference_steps=30, guidance_scale=5.0,
                generator=torch.Generator("cuda").manual_seed(seed + 100)).images[0]
    new = Image.composite(new, crop, mask).resize((side, side), Image.LANCZOS)
    img.paste(new, (left, top))
pipe.unload_lora_weights()
ok, g = gate.check(img)
if not ok:
    sys.exit(f"gate 0 turned the finished scene down {g}; nothing kept")
got = sorted(face.all(img), key=lambda f: f.bbox[0])
if len(got) != 2:
    sys.exit(f"the finished scene shows {len(got)} faces; nothing kept")
img.save(out)
for c, f, own, other in zip((a, b), got, heroes, heroes[::-1]):
    print(f"duo {c['id']} {c['name']}: match to her own hero {cos(own, f.normed_embedding):.3f}, to the other's {cos(other, f.normed_embedding):.3f}")
print(f"duo: kept {out}")
