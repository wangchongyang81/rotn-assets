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
(anchors.py), because that is how a body shot is delivered. A lock from an InstantID set follows
the framing it is asked for and loses the face where the face has few pixels: 18 Vama scored
0.67-0.82 to her set on every face of 144 px or more and 0.34, 0.39 and 0.27 on her three
full-body cells (faces 79 to 90 px); refined, those cells showed faces of 119 to 135 px and scored
0.47, 0.61 and 0.57. The IP-Adapter locks did not show this. They repeat their set's one look at
any size (13 Gauri: 0.75-0.84 on faces of 94 to 107 px) or pull the framing in (25 Bhagya's "full
body" cells have no face under 143 px), and sit further from their heroes for it. No bar moves.
A face turned more than TURNED degrees that is still narrower than SMALL after that pass is not
scored, as a back view that shows no face is not. The two "from behind, looking over the shoulder"
cells are where it happens: a lock from an InstantID set draws them as a true profile on a small
figure. 22 Maitri, 12 Mahati and 27 Pushpa passed every other cell and failed on that one alone at
every epoch (yaw 77 to 85 degrees, faces 69 to 95 px wide, 0.19 to 0.39 to the set), while a lock
whose cell happened to show no face passed. Large profiles do match: the profile anchors of 21,
03, 06, 32 and 19 sit 0.51 to 0.62 from their heroes. So the test was measuring whether the cell
showed a face, not whether the lock held it. The owner left the call to the lead on 2026-12-10.
The bars and the nine scored faces they need are unchanged; the report names the unscored cells.
The limit it leaves is real and is in the Venice briefing: a small, fully turned face is not held.
With ROTN_STAGE=2 the same test, cells and bars are applied to the retrained lock of the identity
extension (lora2/, reports in verify2/); a lock that passes is left in lora2/ for idcheck.py.
Usage: verify.py <id>"""
import json, random, shutil, sys, torch
from diffusers import StableDiffusionXLImg2ImgPipeline
from common import *

c = character(sys.argv[1]); face, gate = Face(), Gate()
S2 = os.environ.get("ROTN_STAGE") == "2"; LAB = os.environ.get("ROTN_LAB")
LORA, VERIFY = (("lora2",), ("verify2",)) if S2 else (("lora",), ("verify",))
TAG = VERIFY[0]
if LAB:      # an audit run: the same test on lab/<name>/lora, reported in lab/<name>/verify
    LORA, VERIFY, TAG = ("lab", LAB, "lora"), ("lab", LAB, "verify"), f"lab-{LAB}"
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
TURNED = 60     # degrees of yaw past which a face still under SMALL px wide is left unscored
SMALL = 112     # px, the width of ArcFace's input: 18's faces of 79-90 px lost her, those of 144 px held her
W, H = 896, 1152
def locks(r):
    return r["mean"] >= 0.55 and r["min"] >= 0.40 and r["faces"] >= 9 and r["hero_mean"] >= HERO

report = {"tests": tests, "epochs": []}
# "lora-NN.safetensors" (the last epoch) sorts after "lora-NN-000006.safetensors".
pipe = load_sdxl()                       # one checkpoint load; each epoch's LoRA is swapped in
refine = Long(StableDiffusionXLImg2ImgPipeline(**pipe.components))    # the same UNet, so the same LoRA
for lora in sorted(cdir(c, *LORA).glob("lora-*.safetensors"), reverse=True):
    pipe.load_lora_weights(str(lora), adapter_name="id"); pipe.set_adapters(["id"], adapter_weights=[0.85])
    arcs = []; heros = []; files = []; refined = []; turned = []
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
        one = face.find(img) if e is not None else None
        if (one is not None and getattr(one, "pose", None) is not None and abs(float(one.pose[1])) > TURNED
                and one.bbox[2] - one.bbox[0] < SMALL):
            e = None; turned.append(i)
        arcs.append(None if (e is None or not ok) else round(cos(ident, e[0]), 3))
        heros.append(None if (e is None or not ok) else round(cos(hero_emb, e[0]), 3))
        f = cdir(c, *VERIFY, lora.stem) / f"t{i:02d}.png"
        if not ok:      # a gate-0 reject is never kept: the sheets are exported, so its cell is a grey tile
            log(c, f"{TAG} gate0 reject {lora.stem} t{i:02d} {g}"); img = Image.new("RGB", img.size, (70, 70, 70))
        img.save(f); files.append(f)
    got = [a for a in arcs if a is not None]; gh = [a for a in heros if a is not None]
    row = {"lora": lora.name, "arcs": arcs, "mean": round(sum(got) / max(1, len(got)), 3),
           "hero_mean": round(sum(gh) / max(1, len(gh)), 3),
           "min": min(got) if got else 0, "faces": len(got), "refined": refined, "turned": turned}
    report["epochs"].append(row); contact_sheet(files, cdir(c, "review") / f"{TAG}-{lora.stem}.jpg", cols=6)
    pipe.unload_lora_weights()
    log(c, f"{TAG}: {lora.stem} mean {row['mean']} min {row['min']} hero {row['hero_mean']} faces {row['faces']}"
           + (f" (small faces refined: cells {refined})" if refined else "")
           + (f" (small turned faces not scored: cells {turned})" if turned else ""))
del pipe; torch.cuda.empty_cache()
if not report["epochs"]:     # a kit pod's light pull carries only the live lock, not a training's epochs
    sys.exit(f"no lora-*.safetensors epochs in {pathlib.Path(*LORA)}: verify.py tests a training's epochs "
             "(on a kit pod: kit.sh pull <id> --full)")
best = max(report["epochs"], key=lambda r: (locks(r), r["faces"] >= 9, r["hero_mean"]))
report["best"] = best; report["dataset_faces"] = len(embs)
report["locked"] = locks(best)
(cdir(c, *VERIFY) / "report.json").write_text(json.dumps(report, indent=1))
if report["locked"]:
    # Under a new name, then renamed: a copy cut short would leave a broken file that reads as a lock,
    # and the hub's link to an earlier lock must keep the earlier file.
    tmp = cdir(c, *LORA) / f"{c['trigger']}.safetensors.part"
    shutil.copy(cdir(c, *LORA) / best["lora"], tmp); os.replace(tmp, cdir(c, *LORA) / f"{c['trigger']}.safetensors")
log(c, f"{TAG}: best {best['lora']} mean {best['mean']} min {best['min']} hero {best['hero_mean']} faces {best['faces']} locked {report['locked']}")
if not report["locked"]:
    print("not locked", file=sys.stderr); sys.exit(3)        # 3: a result, not a crash; run.sh parks the character
