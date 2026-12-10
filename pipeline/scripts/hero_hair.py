"""Step 3c: a candidate's hair repainted in the dossier's colour. Where neither the prompt nor a held
face puts a hair colour on a heritage, the colour is painted in. Savitri's orange held on none of 14
candidates, and on none of 13 more rendered with her face held by the IdentityNet (hero_from_face.py):
each time the orange went to her gown and the light, and the hair stayed black.
The hair of one candidate is found (by its hue, its grain and its place on the head), tinted, and
rendered again inside that mask by the project checkpoint. Outside the mask the image is the
candidate's own pixels, so the face that was chosen is the face that is kept.
The new images join the pool as cand-4000 and up; pick.py ranks them with the rest, and the lead
approves as always. review/hair-<seed>.jpg shows the mask and the tint for that review.
The hair's present colour is read from the strip above the forehead. Under a crown that strip is the
crown (Varuni's coral: the mask became the crown's shadow line), so the colour to replace can be
named instead: with her dark roots named, only the roots are repainted to match her white curls.
Usage: hero_hair.py <id> <seed of the candidate> <#rrggbb> [count=6] [#rrggbb of the hair now]
       (count 0: the review image only; ROTN_HAIR_ZONE=top keeps the repaint above the eyes)"""
import re, sys
import cv2
import numpy as np
import torch
from diffusers import StableDiffusionXLInpaintPipeline
from common import *

c = character(sys.argv[1]); pool = cdir(c, "candidates"); src = pool / f"cand-{sys.argv[2]}.png"
rgb = lambda h: np.array([int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255
hexa = sys.argv[3].lstrip("#"); colour = rgb(hexa)
count = int(sys.argv[4]) if len(sys.argv) > 4 else 6
now = rgb(sys.argv[5]) if len(sys.argv) > 5 else None
if not src.exists():
    sys.exit(f"{src.name}: no such candidate")
img = Image.open(src).convert("RGB"); f = Face().find(img)
if f is None:
    sys.exit(f"{src.name}: not exactly one face")


def hair_mask(img, box, up, now=None):
    """The hair as a float map in 0..1. Tone alone cannot find it: behind Savitri's head the garden
    was as dark as her hair, a mask grown on tone took the whole background, and GrabCut, which
    models colour, gave her loose curls to the garden. Three things tell hair from what is behind
    it. Its hue (distance is measured mostly across the colour axes and little along lightness,
    which runs from shadow to highlight inside one head of hair); its grain (the house look is an
    85 mm lens, so hair is sharp strands and the background is blur); and its place, joined to the
    head. The face below the brow line is never hair: it holds the brows and the eyes, as dark and
    as sharp as the hair."""
    W, H = img.size; s = 512 / W                                   # half size is enough for a mask
    small = cv2.resize(np.asarray(img)[:, :, ::-1], (512, round(H * s)), interpolation=cv2.INTER_AREA)
    h, w = small.shape[:2]
    x0, y0, x1, y1 = (float(v) * s for v in box); bw, bh = x1 - x0, y1 - y0
    lab = cv2.cvtColor(small.astype(np.float32) / 255, cv2.COLOR_BGR2LAB)
    grain = cv2.GaussianBlur(np.abs(cv2.Laplacian(lab[:, :, 0], cv2.CV_32F, ksize=3)), (0, 0), 3)
    yy, xx = np.mgrid[0:h, 0:w]
    brow = y0 + 0.18 * bh                                          # a fringe above it is hair; below it, the face
    # A squared-off oval (fourth powers): an ellipse narrows toward the brow line and left the brows' ends out.
    inner = (((xx - (x0 + x1) / 2) / (0.50 * bw)) ** 4
             + ((yy - (brow + y1 + 0.06 * bh) / 2) / ((y1 + 0.06 * bh - brow) / 2)) ** 4) < 1
    root = ~inner & (xx > x0 - 0.2 * bw) & (xx < x1 + 0.2 * bw) & (yy > y0 - 0.3 * bh) & (yy < y0 + 0.5 * bh)
    weigh = np.array([0.35, 2.0, 1.5], np.float32)
    if now is None:
        strip = (slice(max(0, int(y0 - 0.30 * bh)), max(1, int(y0 - 0.05 * bh))), slice(int(x0 + 0.2 * bw), int(x1 - 0.2 * bw)))
        if lab[strip].size == 0:
            sys.exit("hero hair: the head touches the top of the frame; no hair to sample")
        tone = np.median(lab[strip].reshape(-1, 3), 0); rough = float(np.median(grain[strip]))
        dist = np.linalg.norm((lab - tone) * weigh, axis=2)
    else:
        tone = cv2.cvtColor(np.ascontiguousarray(now[::-1]).reshape(1, 1, 3), cv2.COLOR_BGR2LAB)[0, 0]
        dist = np.linalg.norm((lab - tone) * weigh, axis=2)
        if (root & (dist < 25)).sum() < 50:
            sys.exit("hero hair: no hair of the named colour at the hairline")
        rough = float(np.median(grain[root & (dist < 25)]))
    # Pinned-up hair ends at the nape and loose hair at the chest. The tighter frame matters: the line
    # of a shoulder against a dark garden has the hair's tone and an edge's grain.
    side, down = (0.8, 0.3) if up else (1.0, 2.5)
    near = (xx > x0 - side * bw) & (xx < x1 + side * bw) & (yy > y0 - 1.0 * bh) & (yy < y1 + down * bh)
    if os.environ.get("ROTN_HAIR_ZONE") == "top":                  # dark roots only: the lengths are already right,
        near &= yy < y0 + 0.45 * bh                                # and in shadow they have the roots' tone
    hair = (near & ~inner & (dist < 25) & (grain > 0.3 * rough)).astype(np.uint8)
    hair = cv2.morphologyEx(hair, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))      # a necklace or a neckline is a line; hair is a mass
    hair = cv2.morphologyEx(hair, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))     # strands with the background between them
    n, labels = cv2.connectedComponents(hair)
    keep = [i for i in range(1, n) if (labels[root] == i).sum() > 30]             # what grows from the hairline and the temples
    hair = np.isin(labels, keep).astype(np.float32)
    return cv2.GaussianBlur(cv2.resize(hair, (W, H), interpolation=cv2.INTER_LINEAR), (0, 0), 2.5)


hair = ", ".join(t for t in c["pos"].split(", ") if "hair" in t)
UP = re.compile(r"pinned up|bun\b|topknot|chignon|coiled|crown braid|cropped|shaved|bob\b|short", re.I)
mask = hair_mask(img, f.bbox, bool(UP.search(hair)), now); share = float((mask > 0.5).mean())
if not 0.003 < share < 0.40:
    sys.exit(f"hero hair: the mask covers {share:.1%} of the frame; not a head of hair")
a = np.asarray(img).astype(np.float32) / 255
# The tint keeps the hair's own light and shade: its darkest strands become a deep tone of the
# colour and its highlights the full colour, so the checkpoint is handed strands, not a flat patch.
# A pale colour gets a paler floor: white hair's shadows are light grey, not charcoal.
lum = a @ np.array([0.299, 0.587, 0.114], np.float32); lo, hi = np.percentile(lum[mask > 0.5], [5, 95])
floor = 0.45 + 0.3 * float(colour.min())
shade = floor + (1.1 - floor) * np.clip((lum - lo) / max(hi - lo, 1e-3), 0, 1)
tinted = a * (1 - mask[..., None]) + np.clip(colour * shade[..., None], 0, 1) * mask[..., None]
tinted = Image.fromarray((tinted * 255).round().astype(np.uint8))
# The render takes in a margin around the hair, so loose strands and the hairline are redrawn too.
wide = cv2.GaussianBlur(cv2.dilate(mask, np.ones((25, 25), np.uint8)), (0, 0), 6)
wide_img = Image.fromarray((np.clip(wide, 0, 1) * 255).astype(np.uint8))
review = Image.new("RGB", (img.width * 3 // 2, img.height // 2))
for i, im in enumerate((img, Image.fromarray((mask * 255).astype(np.uint8)).convert("RGB"), tinted)):
    review.paste(im.resize((img.width // 2, img.height // 2), Image.LANCZOS), (i * img.width // 2, 0))
review.save(cdir(c, "review") / f"hair-{sys.argv[2]}.jpg", quality=88)

if count == 0:        # the mask and the tint only, for a look before a GPU slot is taken
    sys.exit(0)
gate = Gate(); ok, g = gate.check(img)
if not ok:
    sys.exit(f"{src.name}: fails gate 0 {g}")
inpaint = StableDiffusionXLInpaintPipeline(**load_sdxl().pipe.components); inpaint.set_progress_bar_config(disable=True)
pipe = Long(inpaint)
prompt = f"{hair}, glossy healthy hair, close-up of {subject(c)}, {LOOK_POS}, {HOUSE_POS}"
neg = f"{negative(c)}, {LOOK_NEG}, {HAIR_NEG}"
kept = 0
for n in range(count):
    seed = 4000 + n; p = pool / f"cand-{seed}.png"
    if p.exists():
        kept += 1; continue
    # Three strengths in turn: the lowest stays closest to the tint, the highest lets the checkpoint
    # redraw the most. The lead picks by eye.
    out = pipe(prompt, neg, image=tinted, mask_image=wide_img, width=img.width, height=img.height,
               strength=(0.55, 0.65, 0.75)[n % 3], num_inference_steps=30, guidance_scale=5.0,
               generator=torch.Generator("cuda").manual_seed(seed)).images[0]
    out = np.asarray(out.convert("RGB").resize(img.size)).astype(np.float32) / 255
    out = Image.fromarray(((a * (1 - wide[..., None]) + out * wide[..., None]).clip(0, 1) * 255).round().astype(np.uint8))
    ok, g = gate.check(out)
    if not ok:
        log(c, f"hero hair: gate0 reject seed {seed} {g}"); continue
    part = p.with_suffix(".part"); out.save(part, format="PNG"); os.replace(part, p); kept += 1
log(c, f"hero hair: {kept} of {count} repaints of {src.name} in #{hexa} passed gate 0 (hair mask {share:.1%} of the frame)")
if not kept:
    sys.exit(3)
