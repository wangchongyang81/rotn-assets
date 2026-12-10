"""A cutscene with two locked characters.
Two locks loaded together blend their faces, so the scene is drawn without any lock and each
character is then painted again in her own region with her own lock:
  1. the scene, from the prompt alone: two figures, each described by her dossier's look and outfit;
  2. each figure, in her own outline (Mask R-CNN), painted again with her lock, her look and her
     signature outfit: a scene drawn from words alone mixes the two descriptions (the first try gave
     02 Nila brown curls and the other's beads, 2026-12-10), and this is what makes the hair and the
     clothes hers;
  3. the whole picture once more, lightly and with no lock, to close the seams. (A figure is painted
     at 0.85: at 0.7 Nila's blue coat stayed the scene's white. It is painted through a wide mask
     and set back through its own new outline, so the sky around it is not repainted.)
  4. each face, in the square around the head, painted again at 1024 px with her lock (the outline of
     the head and the light stay, the face becomes hers) and blended back through a soft mask.
The finished picture is kept only when it passes gate 0, shows two faces, and each face matches its
own hero at her body-shot bar and better than it matches the other's. Up to eight scenes are tried.
Usage: duo.py <left id> <right id> "<what they are doing, where, in what light>" <out.png> [seed]"""
import sys, numpy as np, torch
from diffusers import StableDiffusionXLImg2ImgPipeline, StableDiffusionXLInpaintPipeline
from PIL import ImageChops, ImageDraw, ImageFilter
from torchvision.transforms.functional import to_tensor
from common import *
from body import Shape, neck_cap, NECK_CAP, NECK_NEG

a, b = character(sys.argv[1]), character(sys.argv[2]); scene, out = sys.argv[3], sys.argv[4]
seed = int(sys.argv[5]) if len(sys.argv) > 5 else 66000
gate, face, shape = Gate(), Face(), Shape()
heroes = [face.embed(hero_face(c, face))[0] for c in (a, b)]
who = lambda c: "man" if c["kind"] == "player" else "woman"
LOOK = "attractive, healthy clear skin, well-groomed, fully clothed"
necks = lambda c: f", {NECK_NEG}" if neck_cap(c) == NECK_CAP else ""     # the stretched neck is named, as in every set image and anchor
neg = f"{HOUSE_NEG}, {a['neg']}, {b['neg']}, {LOOK_NEG}, {HAIR_NEG}, three people, crowd, extra person" + (necks(a) and necks(b))
text = (f"wide photograph of two adults, {scene}, on the left an adult {a['heritage']} {who(a)} with {a['pos']}, "
        f"wearing {a['signature']}, on the right an adult {b['heritage']} {who(b)} with {b['pos']}, wearing {b['signature']}, "
        f"both faces clearly visible, three-quarter body, {LOOK}, {HOUSE_POS}")
pipe = load_sdxl(); paint = Long(StableDiffusionXLInpaintPipeline(**pipe.components))
blend = Long(StableDiffusionXLImg2ImgPipeline(**pipe.components))
W, H = 1216, 832
# How far a figure is painted again. At 0.7 the hair became hers and the coat kept the scene's colour
# (02 Nila's blue coat stayed white); at 0.85 the coat is hers. ROTN_DUO_FIGURE sets it for a try,
# ROTN_DUO_BLEND the strength of the pass that closes the seams (0 leaves it out).
FIGURE = float(os.environ.get("ROTN_DUO_FIGURE", "0.85")); BLEND = float(os.environ.get("ROTN_DUO_BLEND", "0.3"))
G = lambda s: torch.Generator("cuda").manual_seed(s)

@torch.no_grad()
def outlines(img):
    """The outlines of the figures in the picture, left to right."""
    m = shape.seg([to_tensor(img.convert("RGB")).to("cuda")])[0]
    idx = [i for i, (s, l) in enumerate(zip(m["scores"].tolist(), m["labels"].tolist())) if l == 1 and s >= 0.9]
    masks = [(m["masks"][i, 0] > 0.5).cpu().numpy() for i in idx]
    return sorted(masks, key=lambda k: float(np.argwhere(k)[:, 1].mean()))

def use(c, weight):
    pipe.unload_lora_weights(); pipe.load_lora_weights(str(cdir(c, "lora") / f"{c['trigger']}.safetensors"), adapter_name="id")
    pipe.set_adapters(["id"], adapter_weights=[weight])

def finish(base, s):
    """The scene with both figures and both faces painted again, and the two face records; None with
    the reason printed when it cannot be kept."""
    img = base.copy(); shapes = outlines(img)
    if len(shapes) != 2:
        print(f"scene {s}: {len(shapes)} outlines"); return None
    for c, k in zip((a, b), shapes):              # 2. the figure: her hair and her clothes
        m = Image.fromarray((k * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.GaussianBlur(10))
        use(c, 0.85)
        new = paint(f"{c['trigger']}, three-quarter body photograph of {subject(c)}, wearing {c['signature']}, {c['pos']}, {LOOK}, "
                    f"{c['heritage']} face, {HOUSE_POS}", negative_prompt=f"{negative(c)}, {LOOK_NEG}, {HAIR_NEG}{necks(c)}",
                    image=img, mask_image=m, strength=FIGURE, width=W, height=H, num_inference_steps=30, guidance_scale=5.0,
                    generator=G(s + 50)).images[0]
        # Painted through a wide mask (the hair and the cut of the clothes may change), set back
        # through the old outline and the new one together: what the pass did to the sky further out
        # stays out (or she stands in a pale halo), and nothing of the old figure is left beside the new.
        mine = max(outlines(new), key=lambda q: int((q & k).sum()), default=None)
        if mine is not None and (mine & k).sum() > 0.5 * k.sum():
            m = Image.fromarray(((mine | k) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(4))
        img = Image.composite(new, img, m)
    if BLEND > 0:                                  # 3. the seams
        pipe.unload_lora_weights()
        img = blend(text, negative_prompt=neg, image=img, strength=BLEND, num_inference_steps=30, guidance_scale=5.0,
                    generator=G(s + 75)).images[0]
    found = sorted(face.all(img), key=lambda f: f.bbox[0])
    if len(found) != 2:
        print(f"scene {s}: {len(found)} faces after the figures were painted"); return None
    figures = outlines(img)
    for c, f in zip((a, b), found):               # 4. the face
        x0, y0, x1, y1 = (float(v) for v in f.bbox); fw, fh = x1 - x0, y1 - y0
        side = int(min(2.6 * max(fw, fh), W, H)); left = int(min(max((x0 + x1) / 2 - side / 2, 0), W - side))
        top = int(min(max((y0 + y1) / 2 - 0.15 * fh - side / 2, 0), H - side))
        crop = img.crop((left, top, left + side, top + side)).resize((1024, 1024), Image.LANCZOS)
        k = 1024 / side; mask = Image.new("L", (1024, 1024), 0)      # the face and a margin of hair, soft at the edge
        ImageDraw.Draw(mask).ellipse(((x0 - left - 0.35 * fw) * k, (y0 - top - 0.55 * fh) * k,
                                      (x1 - left + 0.35 * fw) * k, (y1 - top + 0.30 * fh) * k), fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(24)); use(c, 0.9)
        cx, cy = int((x0 + x1) / 2), int((y0 + y1) / 2)
        own = next((q for q in figures if q[min(cy, H - 1), min(cx, W - 1)]), None)
        new = paint(f"{c['trigger']}, close-up portrait photograph of {subject(c)}, {c['pos']}, {LOOK}, {c['heritage']} face, {HOUSE_POS}",
                    negative_prompt=f"{negative(c)}, {LOOK_NEG}, {HAIR_NEG}", image=crop, mask_image=mask, strength=0.6,
                    width=1024, height=1024, num_inference_steps=30, guidance_scale=5.0, generator=G(s + 100)).images[0]
        # Only her own pixels are set back: the ellipse reaches past the hair into the sky, and a
        # repainted patch of sky around the head is the same halo again. "Her own" is her outline
        # before this pass and her outline after it, together (a head painted a little larger must
        # keep its hair; held to the old outline alone it came out cropped at the crown).
        back = mask
        if own is not None:
            trial = img.copy(); trial.paste(Image.composite(new, crop, mask).resize((side, side), Image.LANCZOS), (left, top))
            after = next((q for q in outlines(trial) if q[min(cy, H - 1), min(cx, W - 1)]), None)
            both = own if after is None else (own | after)
            fig = Image.fromarray((both * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7)).crop((left, top, left + side, top + side))
            back = ImageChops.multiply(mask, fig.resize((1024, 1024), Image.LANCZOS).filter(ImageFilter.GaussianBlur(5)))
        new = Image.composite(new, crop, back).resize((side, side), Image.LANCZOS)
        img.paste(new, (left, top))
    pipe.unload_lora_weights()
    ok, g = gate.check(img)
    if not ok:
        print(f"scene {s}: gate 0 turned the finished scene down {g}"); return None
    got = sorted(face.all(img), key=lambda f: f.bbox[0])
    if len(got) != 2:
        print(f"scene {s}: the finished scene shows {len(got)} faces"); return None
    rows = [(c, round(float(cos(own, f.normed_embedding)), 3), round(float(cos(other, f.normed_embedding)), 3))
            for c, f, own, other in zip((a, b), got, heroes, heroes[::-1])]
    for c, own, other in rows:
        if own < set_bars(c)[1] or own <= other:
            print(f"scene {s}: {c['id']} matches her own hero at {own} (bar {set_bars(c)[1]}) and the other's at {other}"); return None
    return img, rows

for s in range(seed, seed + 8):           # a scene with exactly two faces, large enough to paint
    pipe.unload_lora_weights()
    base = pipe(text, negative_prompt=neg, width=W, height=H, num_inference_steps=30, guidance_scale=5.0, generator=G(s)).images[0]
    found = face.all(base)
    if len(found) != 2 or min(f.bbox[2] - f.bbox[0] for f in found) < 60 or not gate.check(base)[0]:
        print(f"scene {s}: not two clear faces, or gate 0 turned it down"); continue
    done = finish(base, s)
    if done:
        img, rows = done; img.save(out)
        for c, own, other in rows:
            print(f"duo {c['id']} {c['name']}: match to her own hero {own}, to the other's {other}")
        print(f"duo: kept {out} (scene {s})"); sys.exit(0)
sys.exit("no scene could be kept in eight tries; nothing kept")
