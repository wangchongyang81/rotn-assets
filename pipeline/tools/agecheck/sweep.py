"""0c: clothed age-string sweep. A CAST fix, not a gate fix: it asks which subject phrasing makes a
character read older under the same lock, seeds and settings; gate 0 scores are recorded per frame.
Hero prompt and negative from candidates.py with the subject phrase swapped per family; live hub lock
at 0.85; DPM++ 2M karras, 32 steps, CFG 5, 1024x1536; the same four seeds in every family (the first
is the hero seed). A frame gate 0 turns down is deleted (standing rule); its scores are kept."""
import json, pathlib, sys, torch
sys.path.insert(0, "/workspace/rotn/rotn-assets/pipeline/scripts")
from common import *
OUT = pathlib.Path("/workspace/rotn/logs/agecheck2/sweep")
SUBJ = {"10": 1003, "11": 1009, "18": 1002, "27": 1035}       # id -> hero seed (cand-<seed>.png)
FEAT = "mature face, defined jaw, no baby fat"; YOUTH = "child, teen, baby face, youthful"
gate, face = Gate(), Face()
H = pathlib.Path("/workspace/rotn/hub/characters")
for cid in sys.argv[1:] or SUBJ:
    c = character(cid); hs = SUBJ[cid]; seeds = [hs, hs + 500, hs + 1000, hs + 1500]
    d0 = next(H.glob(f"{cid}-*")); lora = d0 / "lora" / f"{c['trigger']}.safetensors"
    hero = face.embed(Image.open(d0 / "anchors" / "hero-face.png").convert("RGB"))[0]
    h = c["heritage"]; base = subject(c)   # the slot hero_prompt carries; swapped per family
    fam = {"baseline": (live_subject(c), ""),   # the pre-fix live slot
           "numeric": (f"adult {h} woman in her early thirties, with {h} facial features", ""),
           "feature": (f"adult {h} woman with {h} facial features, {FEAT}", ""),
           "both_neg": (f"adult {h} woman in her early thirties, with {h} facial features, {FEAT}", YOUTH)}
    prompt0 = hero_prompt(c); assert base in prompt0
    neg0 = f"{negative(c, live=True)}, {SCENE_NEG}, {LOOK_NEG}, {HAIR_NEG}, {HERO_NEG}"
    pipe = load_sdxl(lora, 0.85); d = OUT / f"CH{cid}"; d.mkdir(parents=True, exist_ok=True)
    rec = {"character": f"CH{cid}", "lock": str(lora), "lora_weight": 0.85, "sampler": "DPM++ 2M karras",
           "steps": 32, "cfg": 5.0, "size": [1024, 1536], "hero_seed": hs, "seeds": seeds,
           "prompt_template": prompt0.replace(base, "{subject}"), "negative": neg0,
           "families": {k: {"subject": v[0], "extra_negative": v[1]} for k, v in fam.items()}, "frames": []}
    for k, (subj, extra) in fam.items():
        neg = neg0 + (f", {extra}" if extra else "")
        for s in seeds:
            img = pipe(prompt0.replace(base, subj), negative_prompt=neg, width=1024, height=1536,
                       num_inference_steps=32, guidance_scale=5.0, generator=torch.Generator("cuda").manual_seed(s)).images[0]
            ok, g = gate.check(img); f = face.find(img)
            row = {"family": k, "seed": s, "gate_ok": ok, **g,
                   "face_match_to_hero": None if f is None else round(cos(hero, f.normed_embedding), 3)}
            if ok:
                img.save(d / f"{k}-{s}.png"); row["file"] = f"{k}-{s}.png"
            else:
                row["file"] = None; row["deleted"] = "turned down by gate 0"
            rec["frames"].append(row); print(cid, json.dumps(row), flush=True)
            json.dump(rec, open(d / "scores.json", "w"), indent=1, ensure_ascii=False)
    del pipe; torch.cuda.empty_cache()
print("done")
