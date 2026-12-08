"""Step 6: lock test. Each saved epoch renders a 12-cell matrix of poses, places (including other
realms) and props the LoRA never saw together; ArcFace vs hero, gate 0. Best epoch becomes the lock
if mean >= 0.55 and min >= 0.40. Usage: verify.py <id>"""
import json, random, shutil, sys, torch
from common import *

c = character(sys.argv[1]); face, gate = Face(), Gate()
hero_emb = face.embed(Image.open(cdir(c, "anchors") / "hero.png").convert("RGB"))[0]
others = [x for x in characters() if x["id"] not in (c["id"], "00")]
rng = random.Random(4242); tests = []
for i in range(12):
    pick = sample_variation(c, rng)
    if i % 3 == 0:                       # another realm's land and light: generalisation test
        o = rng.choice(others); pick["place"] = o["land"]; pick["light"] = o["light"]
    tests.append(pick)
report = {"tests": tests, "epochs": []}
for lora in sorted(cdir(c, "lora").glob("lora-*.safetensors")):
    pipe = load_sdxl(lora, 0.85); arcs = []; files = []
    for i, pick in enumerate(tests):
        img = pipe(f"{c['trigger']}, {subject(c)}, " + caption(c, pick).split(", ", 2)[2] + f", {HOUSE_POS}",
                   negative_prompt=negative(c), width=896, height=1152, num_inference_steps=30, guidance_scale=5.0,
                   generator=torch.Generator("cuda").manual_seed(9000 + i)).images[0]
        ok, g = gate.check(img); e = face.embed(img)
        arcs.append(None if (e is None or not ok) else round(cos(hero_emb, e[0]), 3))
        f = cdir(c, "verify", lora.stem) / f"t{i:02d}.png"; img.save(f); files.append(f)
    got = [a for a in arcs if a is not None]
    row = {"lora": lora.name, "arcs": arcs, "mean": round(sum(got) / max(1, len(got)), 3),
           "min": min(got) if got else 0, "faces": len(got)}
    report["epochs"].append(row); contact_sheet(files, cdir(c, "review") / f"verify-{lora.stem}.jpg", cols=6)
    del pipe; torch.cuda.empty_cache()
best = max(report["epochs"], key=lambda r: (r["faces"] >= 9, r["mean"]))
report["best"] = best; report["locked"] = best["mean"] >= 0.55 and best["min"] >= 0.40 and best["faces"] >= 9
(cdir(c, "verify") / "report.json").write_text(json.dumps(report, indent=1))
if report["locked"]:
    shutil.copy(cdir(c, "lora") / best["lora"], cdir(c, "lora") / f"{c['trigger']}.safetensors")
log(c, f"verify: best {best['lora']} mean {best['mean']} min {best['min']} faces {best['faces']} locked {report['locked']}")
if not report["locked"]:
    sys.exit("not locked")
