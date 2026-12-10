"""Pose control for cutscenes: draw a locked character in the pose of another picture.
The pose is read from the source picture as 17 body keypoints (the reader body.py uses), drawn as an
OpenPose skeleton and given to an SDXL pose ControlNet beside the character's lock. Nothing of the
source but the skeleton reaches the render: not its face, its clothes or its place.
The result passes gate 0 or is not kept, and its face match to the hero is printed.
Usage: posed.py <id> <pose source image> "<outfit>" "<place and light>" <out.png> [seed]
Model: models/controlnet/openpose-sdxl (setup: see art-bible 14, "Full identity")."""
import sys, numpy as np, torch
from common import *

# COCO's 17 keypoints to OpenPose's 18 (the neck is the middle of the shoulders), and OpenPose's limbs and colours.
OP = [0, None, 6, 8, 10, 5, 7, 9, 12, 14, 16, 11, 13, 15, 2, 1, 4, 3]
LIMBS = [(1, 2), (1, 5), (2, 3), (3, 4), (5, 6), (6, 7), (1, 8), (8, 9), (9, 10), (1, 11), (11, 12), (12, 13),
         (1, 0), (0, 14), (14, 16), (0, 15), (15, 17)]
COLOURS = [(255, 0, 0), (255, 85, 0), (255, 170, 0), (255, 255, 0), (170, 255, 0), (85, 255, 0), (0, 255, 0), (0, 255, 85),
           (0, 255, 170), (0, 255, 255), (0, 170, 255), (0, 85, 255), (0, 0, 255), (85, 0, 255), (170, 0, 255),
           (255, 0, 255), (255, 0, 170), (255, 0, 85)]

def skeletons(img, size, joint=2.0):
    """The OpenPose drawing, at `size`, of every figure in img; also how many figures it found."""
    import cv2, math
    from torchvision.models.detection import keypointrcnn_resnet50_fpn, KeypointRCNN_ResNet50_FPN_Weights
    from torchvision.transforms.functional import to_tensor
    os.environ.setdefault("TORCH_HOME", str(MODELS / "torch"))
    det = keypointrcnn_resnet50_fpn(weights=KeypointRCNN_ResNet50_FPN_Weights.DEFAULT).eval().to("cuda")
    with torch.no_grad():
        o = det([to_tensor(img.convert("RGB")).to("cuda")])[0]
    del det; torch.cuda.empty_cache()
    W, H = size; sx, sy = W / img.width, H / img.height; canvas = np.zeros((H, W, 3), np.uint8); n = 0
    for i, s in enumerate(o["scores"].tolist()):
        if s < 0.9:
            continue
        n += 1; k = o["keypoints"][i].cpu().numpy()[:, :2]; heat = o["keypoints_scores"][i].cpu().numpy()
        pts = []
        for j in OP:
            if j is None:
                pts.append(((k[5] + k[6]) / 2) if min(heat[5], heat[6]) >= joint else None)
            else:
                pts.append(k[j] if heat[j] >= joint else None)
        pts = [None if p is None else (float(p[0] * sx), float(p[1] * sy)) for p in pts]
        for (a, b), col in zip(LIMBS, COLOURS):
            if pts[a] is None or pts[b] is None:
                continue
            (x0, y0), (x1, y1) = pts[a], pts[b]; length = math.hypot(x1 - x0, y1 - y0)
            poly = cv2.ellipse2Poly((int((x0 + x1) / 2), int((y0 + y1) / 2)), (int(length / 2), 4),
                                    int(math.degrees(math.atan2(y1 - y0, x1 - x0))), 0, 360, 1)
            cv2.fillConvexPoly(canvas, poly, tuple(int(v * 0.6) for v in col))
        for p, col in zip(pts, COLOURS):
            if p is not None:
                cv2.circle(canvas, (int(p[0]), int(p[1])), 4, col, thickness=-1)
    return Image.fromarray(canvas), n

def posed_pipe(lora, scale=0.85):
    from diffusers import StableDiffusionXLControlNetPipeline, ControlNetModel
    base = load_sdxl(lora, scale).pipe
    cn = ControlNetModel.from_pretrained(MODELS / "controlnet" / "openpose-sdxl", torch_dtype=torch.float16).to("cuda")
    pipe = StableDiffusionXLControlNetPipeline(**base.components, controlnet=cn)
    pipe.set_progress_bar_config(disable=True)
    return Long(pipe)

if __name__ == "__main__":
    c = character(sys.argv[1]); src = Image.open(sys.argv[2]); wear, where, out = sys.argv[3:6]
    seed = int(sys.argv[6]) if len(sys.argv) > 6 else 65000
    W, H = (832, 1216) if src.height >= src.width else (1216, 832)
    pose, n = skeletons(src, (W, H))
    if n != 1:
        sys.exit(f"the pose source shows {n} figures; it must show one")
    pipe = posed_pipe(cdir(c, "lora") / f"{c['trigger']}.safetensors"); gate, face = Gate(), Face()
    text = (f"{c['trigger']}, full body photograph of {subject(c)}, wearing {wear}, in {where}, "
            f"attractive, healthy clear skin, well-groomed, fully clothed, {c['heritage']} face, {c['pos']}, {HOUSE_POS}")
    img = pipe(text, negative_prompt=f"{negative(c)}, {LOOK_NEG}, {HAIR_NEG}", image=pose, controlnet_conditioning_scale=0.8,
               width=W, height=H, num_inference_steps=30, guidance_scale=5.0,
               generator=torch.Generator("cuda").manual_seed(seed)).images[0]
    ok, g = gate.check(img)
    if not ok:
        sys.exit(f"gate 0 turned the render down {g}; nothing kept")
    e = face.embed(img); hero = face.embed(hero_face(c, face))[0]
    img.save(out); pose.save(str(out).rsplit(".", 1)[0] + "-pose.png")
    print(f"posed {c['id']}: kept {out}; face match to hero {None if e is None else round(cos(hero, e[0]), 3)}")
