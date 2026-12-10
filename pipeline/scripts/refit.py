"""A face painted again in its own region (art-bible 14, "Full identity").

A lock holds a face that has pixels. On a body shot the face is 60 to 110 px wide even after the
hires pass, and it matched the hero at 0.25 to 0.58 on 02 Nila's body proofs while her close-ups sat at
0.67 to 0.78. Her body set was made of such images (kept at 0.45 or more), and the lock retrained on
it drew her "from behind" test cell at 0.40, 0.34, 0.31 and 0.29 over its four saved epochs, where
her first lock had 0.53 (pipeline/AUDIT-IDENTITY-2026-12-10.md has the test of that link).
So the face of a body image is painted again where it stands: the square around the head is cut out,
painted at 1024 px with the lock (only an ellipse over the face and the hair beside it, soft at its
edge, so the head's outline, the light and the rest of the picture stay) and set back. The painted
square is returned too: at that size the face can be held to the close-up bar.
duo.py does the same for the two faces of a cutscene."""
import torch
from PIL import ImageDraw, ImageFilter
from common import *

def refit(paint, c, img, f, seed, strength=0.5, expression="neutral expression"):
    """(img with the face record f painted again, the 1024 px square it was painted at). `paint` is an
    SDXL inpaint pipeline on the UNet that has the character's lock loaded."""
    W, H = img.size
    x0, y0, x1, y1 = (float(v) for v in f.bbox); fw, fh = x1 - x0, y1 - y0
    side = int(min(2.6 * max(fw, fh), W, H)); left = int(min(max((x0 + x1) / 2 - side / 2, 0), W - side))
    top = int(min(max((y0 + y1) / 2 - 0.15 * fh - side / 2, 0), H - side))
    crop = img.crop((left, top, left + side, top + side)).resize((1024, 1024), Image.LANCZOS)
    k = 1024 / side; mask = Image.new("L", (1024, 1024), 0)
    ImageDraw.Draw(mask).ellipse(((x0 - left - 0.25 * fw) * k, (y0 - top - 0.35 * fh) * k,
                                  (x1 - left + 0.25 * fw) * k, (y1 - top + 0.20 * fh) * k), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(20))
    yaw = abs(float(f.pose[1])) if getattr(f, "pose", None) is not None else 0.0
    view = "in profile" if yaw > 55 else "in three-quarter view" if yaw > 25 else "facing the camera"
    text = (f"{c['trigger']}, close-up portrait photograph of {subject(c)}, {view}, {expression}, {c['pos']}, "
            f"attractive, healthy clear skin, well-groomed, {c['heritage']} face, {HOUSE_POS}")
    new = paint(text, negative_prompt=f"{negative(c)}, {LOOK_NEG}, {HAIR_NEG}", image=crop, mask_image=mask,
                strength=strength, width=1024, height=1024, num_inference_steps=30, guidance_scale=5.0,
                generator=torch.Generator("cuda").manual_seed(seed)).images[0]
    new = Image.composite(new, crop, mask)
    out = img.copy(); out.paste(new.resize((side, side), Image.LANCZOS), (left, top))
    return out, new
