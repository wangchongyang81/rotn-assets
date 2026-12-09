"""Step 6: lock test. A saved epoch renders a 12-cell matrix of poses, places (including other
realms) and props the LoRA never saw together; ArcFace vs hero, gate 0. An epoch locks if, against
the identity the dataset defines (mean ArcFace of its images), mean >= 0.55 and min >= 0.40 on at
least 9 faces, and the mean against the hero itself stays >= 0.50 so the lock cannot drift from the
hero. Epochs are tested last first and the first that locks is taken: on the first seven locks the
last epoch held in five, so this tests 1.4 epochs on average instead of 4. When the last epoch sits
more than 0.05 under the hero floor the others are not tested: over 21 failed lock tests no earlier
epoch scored more than 0.040 above the last one against the hero. Usage: verify.py <id>"""
import json, random, shutil, sys, torch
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
def locks(r):
    return r["mean"] >= 0.55 and r["min"] >= 0.40 and r["faces"] >= 9 and r["hero_mean"] >= HERO

report = {"tests": tests, "epochs": []}
# "lora-NN.safetensors" (the last epoch) sorts after "lora-NN-000006.safetensors".
pipe = load_sdxl()                       # one checkpoint load; each epoch's LoRA is swapped in
for lora in sorted(cdir(c, "lora").glob("lora-*.safetensors"), reverse=True):
    pipe.load_lora_weights(str(lora), adapter_name="id"); pipe.set_adapters(["id"], adapter_weights=[0.85])
    arcs = []; heros = []; files = []
    for i, pick in enumerate(tests):
        img = pipe(caption(c, pick) + f", {HOUSE_POS}",
                   negative_prompt=f"{negative(c)}, {LOOK_NEG}", width=896, height=1152, num_inference_steps=30, guidance_scale=5.0,
                   generator=torch.Generator("cuda").manual_seed(9000 + i)).images[0]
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
           "min": min(got) if got else 0, "faces": len(got)}
    report["epochs"].append(row); contact_sheet(files, cdir(c, "review") / f"verify-{lora.stem}.jpg", cols=6)
    pipe.unload_lora_weights()
    if locks(row):
        break
    if len(report["epochs"]) == 1 and row["faces"] >= 9 and row["hero_mean"] < HERO - 0.05:
        log(c, f"verify: last epoch scores {row['hero_mean']} against the hero; earlier epochs cannot reach {HERO}")
        break
del pipe; torch.cuda.empty_cache()
best = max(report["epochs"], key=lambda r: (locks(r), r["faces"] >= 9, r["mean"]))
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
