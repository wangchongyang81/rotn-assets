"""Pose-control demo (the owner's order of 2026-12-10: "a pose-control workflow").
Each pose source is a picture that was already kept and gated; only its skeleton reaches a render
(scripts/posed.py). Each character is drawn in each pose with her live lock, in her own signature
outfit, land and light, with the second pass every delivered body shot gets, and her face is then
painted again at full size where it stands (scripts/refit.py): a whole figure's face is too small to
hold her by itself (the first tries without that step matched her at 0.37 to 0.49).
A cell is kept when it passes gate 0, its painted face matches her hero at her close-up bar, the
whole picture at her body-shot bar, and its neck is within her cap; up to TRIES seeds are tried and
the best such cell is the one shown. A cell with no passing try is a grey tile and nothing of it is kept.
Usage: posedemo.py <id,id,...> <pose source image> [<pose source image> ...]
Writes work/_demo/pose/<pose>-<id>.png, the skeletons beside them, logs/audit/posedemo.json and .jpg."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import torch
from diffusers import StableDiffusionXLImg2ImgPipeline, StableDiffusionXLInpaintPipeline
from common import *
from refit import refit
from posed import skeletons, posed_pipe
from body import Shape, neck_ok, neck_cap, NECK_CAP, NECK_NEG

TRIES = 3
ids = sys.argv[1].split(","); sources = [pathlib.Path(p) for p in sys.argv[2:]]
chars = [character(i) for i in ids]
out = ROOT / "work" / "_demo" / "pose"; out.mkdir(parents=True, exist_ok=True)
audit = ROOT / "logs" / "audit"; audit.mkdir(parents=True, exist_ok=True)
W, H = 832, 1216
poses = []
for k, src in enumerate(sources):
    pose, n = skeletons(Image.open(src), (W, H))
    if n != 1:
        sys.exit(f"{src} shows {n} figures; a pose source must show one")
    pose.save(out / f"pose{k + 1}.png"); poses.append(pose)
gate, face, shape = Gate(), Face(), Shape()
pipe = posed_pipe(cdir(chars[0], "lora") / f"{chars[0]['trigger']}.safetensors")
parts = {k: v for k, v in pipe.components.items() if k != "controlnet"}
refine = Long(StableDiffusionXLImg2ImgPipeline(**parts)); inpaint = Long(StableDiffusionXLInpaintPipeline(**parts))
LOOK = "attractive, healthy clear skin, well-groomed, fully clothed"
FULL = ("full-length fashion photograph, 35mm lens, whole figure in frame from head to feet, soft flattering light, "
        "hyperrealistic, smooth clear skin with natural texture, fine fabric weave, sharp focus")
rows, tiles = [], []
for k, pose in enumerate(poses):
    tiles.append(pose.resize((W * 3 // 8, H * 3 // 8)))
    for c in chars:
        pipe.unload_lora_weights()
        pipe.load_lora_weights(str(cdir(c, "lora") / f"{c['trigger']}.safetensors"), adapter_name="id")
        pipe.set_adapters(["id"], adapter_weights=[0.85])
        hero = face.embed(hero_face(c, face))[0]; close, far = set_bars(c)
        text = (f"{c['trigger']}, full body photograph of {subject(c)}, wearing {c['signature']}, in {c['land'] or 'a sunlit courtyard'}, "
                f"{c['light'] or 'soft window light'}, neutral expression, {LOOK}, {c['heritage']} face, {c['pos']}, {FULL}")
        neg = f"{negative(c)}, {LOOK_NEG}, {HAIR_NEG}" + (f", {NECK_NEG}" if neck_cap(c) == NECK_CAP else "")
        best = None
        for t in range(TRIES):
            g = torch.Generator("cuda").manual_seed(65000 + 100 * k + t)
            img = pipe(text, negative_prompt=neg, image=pose, controlnet_conditioning_scale=0.8, width=W, height=H,
                       num_inference_steps=30, guidance_scale=5.0, generator=g).images[0]
            img = refine(text, negative_prompt=neg, image=img.resize((W * 3 // 2, H * 3 // 2), Image.LANCZOS), strength=0.35,
                         num_inference_steps=30, guidance_scale=5.0, generator=g).images[0]
            ok, gg = gate.check(img); fs = face.all(img) if ok else []
            row = {"pose": k + 1, "id": c["id"], "try": t, "gate": ok, "faces": len(fs), "arc_before": None, "arc": None,
                   "arc_close": None, "neck": None}
            if len(fs) == 1:
                row["arc_before"] = round(float(cos(hero, fs[0].normed_embedding)), 3)
                for strength in (0.5, 0.65):          # as the body set does: stronger where half strength leaves her short
                    new, square = refit(inpaint, c, img, fs[0], 65500 + 100 * k + t, strength)
                    e = face.embed(square)
                    if e is not None and cos(hero, e[0]) >= close:
                        break
                row["arc_close"] = None if e is None else round(float(cos(hero, e[0])), 3)
                ok2, gg = gate.check(new); fs2 = face.all(new) if ok2 else []
                row["gate"] = bool(ok2)
                if len(fs2) == 1:
                    img = new; row["arc"] = round(float(cos(hero, fs2[0].normed_embedding)), 3)
                    fine, row["neck"] = neck_ok(c, shape, img, fs2[0]); row["neck_ok"] = fine
            row["kept"] = bool(row["gate"] and row["arc"] is not None and row["arc"] >= far and (row["arc_close"] or 0) >= close
                               and row.get("neck_ok", False))
            rows.append(row); print(row, flush=True)
            if row["kept"] and (best is None or row["arc"] > best[0]["arc"]):
                best = (row, img)
        if best is None:
            tiles.append(Image.new("RGB", (W * 3 // 8, H * 3 // 8), (70, 70, 70)))
        else:
            best[1].save(out / f"pose{k + 1}-{c['id']}.png"); tiles.append(best[1].resize((W * 3 // 8, H * 3 // 8)))
cols = len(chars) + 1
sheet = Image.new("RGB", (cols * (W * 3 // 8), len(poses) * (H * 3 // 8)), "black")
for i, t in enumerate(tiles):
    sheet.paste(t, ((i % cols) * (W * 3 // 8), (i // cols) * (H * 3 // 8)))
sheet.save(audit / "posedemo.jpg", quality=90)
(audit / "posedemo.json").write_text(json.dumps({"ids": ids, "sources": [str(s) for s in sources], "rows": rows}, indent=1))
print("POSEDEMO DONE", sum(1 for r in rows if r["kept"]), "kept tries of", len(rows))
