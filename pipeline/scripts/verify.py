"""Step 6: lock test. A saved epoch renders a 12-cell matrix of poses, places (including other
realms) and props the LoRA never saw together; ArcFace vs hero, gate 0. An epoch locks if, against
the identity the dataset defines (mean ArcFace of its images), mean >= 0.55 and min >= 0.40 on at
least 9 faces, and the mean against the hero itself stays >= 0.50 so the lock cannot drift from the
hero. Every saved epoch is tested and, of those that lock, the one closest to the hero is taken.
(With IP-Adapter sets the hero score rose with training, so epochs were tested last first and the
first lock taken. On the first InstantID set it fell: 0.518, 0.483, 0.495, 0.476 at epochs 2 to 8,
and only epoch 2 locked, 0.042 above the last one. A rule that skipped the earlier epochs when the
last sat 0.05 under the floor would have missed such a lock, so it is gone.)
A cell whose face is narrower than SMALL is measured after the 1.5x refine every anchor gets
(anchors.py): that is how a body shot is delivered, and under that width ArcFace reads pixels its
own resize made. The first lock on an InstantID set (18 Vama) scored 0.67-0.82 to its set on every
face of 144 px or more and 0.34, 0.39 and 0.27 on the three full-body cells, whose faces were 79 to
90 px wide; refined, the same three cells showed faces of 119 to 135 px and scored 0.47, 0.61 and
0.57. The earlier locks passed those cells without rendering them: they pulled every framing in to
their set's, and 25 Bhagya's "full body" cells show faces 143 to 218 px wide. No bar moves.
Usage: verify.py <id>"""
import json, random, shutil, sys, torch
from diffusers import StableDiffusionXLImg2ImgPipeline
from common import *

c = character(sys.argv[1]); face, gate = Face(), Gate()
hero_emb = face.embed(hero_face(c, face))[0]
# Dataset images sit only >= 0.55 from the hero (mean ~0.59), so a LoRA that copies them perfectly
# still scores ~0.53 against the hero. Score identity against the dataset centroid instead.
import numpy as np
embs = [e[0] for p in sorted(cdir(c, "dataset").glob("*/*")) if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")
        for e in [face.embed(Image.open(p))] if e is not None]
ident = np.mean(embs, axis=0); ident = ident / np.linalg.norm(ident)
others = [x for x in characters() if x["id"] not in (c["id"], "00")]
rng = random.Random(4242); tests = []
for i in range(12):
    pick = sample_variation(c, rng)
    if i % 3 == 0:                       # another realm's land and light: generalisation test
        o = rng.choice(others); pick["place"] = o["land"]; pick["light"] = o["light"]
    tests.append(pick)
HERO = 0.50
SMALL = 112     # the width of ArcFace's own input
W, H = 896, 1152
def locks(r):
    return r["mean"] >= 0.55 and r["min"] >= 0.40 and r["faces"] >= 9 and r["hero_mean"] >= HERO

report = {"tests": tests, "epochs": []}
# "lora-NN.safetensors" (the last epoch) sorts after "lora-NN-000006.safetensors".
pipe = load_sdxl()                       # one checkpoint load; each epoch's LoRA is swapped in
refine = Long(StableDiffusionXLImg2ImgPipeline(**pipe.components))    # the same UNet, so the same LoRA
for lora in sorted(cdir(c, "lora").glob("lora-*.safetensors"), reverse=True):
    pipe.load_lora_weights(str(lora), adapter_name="id"); pipe.set_adapters(["id"], adapter_weights=[0.85])
    arcs = []; heros = []; files = []; refined = []
    for i, pick in enumerate(tests):
        text = caption(c, pick) + f", {HOUSE_POS}"; neg = f"{negative(c)}, {LOOK_NEG}"
        gen = torch.Generator("cuda").manual_seed(9000 + i)
        img = pipe(text, negative_prompt=neg, width=W, height=H, num_inference_steps=30, guidance_scale=5.0,
                   generator=gen).images[0]
        seen = face.all(img)             # every detection: a stray second one must not hide a small face
        if seen and max(f.bbox[2] - f.bbox[0] for f in seen) < SMALL:
            img = refine(text, negative_prompt=neg, image=img.resize((W * 3 // 2, H * 3 // 2), Image.LANCZOS),
                         strength=0.35, num_inference_steps=30, guidance_scale=5.0, generator=gen).images[0]
            refined.append(i)
        ok, g = gate.check(img); e = face.embed(img)
        arcs.append(None if (e is None or not ok) else round(cos(ident, e[0]), 3))
        heros.append(None if (e is None or not ok) else round(cos(hero_emb, e[0]), 3))
        f = cdir(c, "verify", lora.stem) / f"t{i:02d}.png"
        if not ok:      # a gate-0 reject is never kept: the sheets are exported, so its cell is a grey tile
            log(c, f"verify gate0 reject {lora.stem} t{i:02d} {g}"); img = Image.new("RGB", img.size, (70, 70, 70))
        img.save(f); files.append(f)
    got = [a for a in arcs if a is not None]; gh = [a for a in heros if a is not None]
    row = {"lora": lora.name, "arcs": arcs, "mean": round(sum(got) / max(1, len(got)), 3),
           "hero_mean": round(sum(gh) / max(1, len(gh)), 3),
           "min": min(got) if got else 0, "faces": len(got), "refined": refined}
    report["epochs"].append(row); contact_sheet(files, cdir(c, "review") / f"verify-{lora.stem}.jpg", cols=6)
    pipe.unload_lora_weights()
    log(c, f"verify: {lora.stem} mean {row['mean']} min {row['min']} hero {row['hero_mean']} faces {row['faces']}"
           + (f" (small faces refined: cells {refined})" if refined else ""))
del pipe; torch.cuda.empty_cache()
best = max(report["epochs"], key=lambda r: (locks(r), r["faces"] >= 9, r["hero_mean"]))
report["best"] = best; report["dataset_faces"] = len(embs)
report["locked"] = locks(best)
(cdir(c, "verify") / "report.json").write_text(json.dumps(report, indent=1))
if report["locked"]:
    # Under a new name, then renamed: a copy cut short would leave a broken file that reads as a lock,
    # and the hub's link to an earlier lock must keep the earlier file.
    tmp = cdir(c, "lora") / f"{c['trigger']}.safetensors.part"
    shutil.copy(cdir(c, "lora") / best["lora"], tmp); os.replace(tmp, cdir(c, "lora") / f"{c['trigger']}.safetensors")
log(c, f"verify: best {best['lora']} mean {best['mean']} min {best['min']} hero {best['hero_mean']} faces {best['faces']} locked {report['locked']}")
if not report["locked"]:
    print("not locked", file=sys.stderr); sys.exit(3)        # 3: a result, not a crash; run.sh parks the character
