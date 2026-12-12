"""Single-render proof of the both_neg prompt fix (commit 6f08610), clothed. Renders CH09 on her live lock
at her hero seed twice from the *new* common.py: once as the pipeline now renders (hero_prompt(c), with
negative(c) and candidates.py's hero negatives), once with the pre-fix slot and negative
(live_subject(c), negative(c, live=True)). Same lock, same seed, same sampler; only the age slot and
AGE_NEG differ. Gate 0 runs on both; a frame it turns down is deleted, its scores kept.
Usage (pod): ROTN_REPO=<checkout of the fix> fixcheck.py [id]"""
import json, os, pathlib, sys, torch
FIX = pathlib.Path(os.environ["ROTN_REPO"])
sys.path.insert(0, str(FIX / "pipeline" / "scripts"))
from common import *
cid = sys.argv[1] if len(sys.argv) > 1 else "09"
c = character(cid); H = pathlib.Path("/workspace/rotn/hub/characters"); d0 = next(H.glob(f"{cid}-*"))
hs = int(json.load(open(d0 / "report.json"))["pick"]["hero"]["file"].split("-")[1].split(".")[0])
OUT = pathlib.Path("/workspace/rotn/logs/agecheck2/fixcheck") / f"CH{cid}"; OUT.mkdir(parents=True, exist_ok=True)
tail = f", {SCENE_NEG}, {LOOK_NEG}, {HAIR_NEG}, {HERO_NEG}"      # candidates.py's hero negative after negative(c)
new_p, new_n = hero_prompt(c), negative(c) + tail
old_p, old_n = new_p.replace(subject(c), live_subject(c)), negative(c, live=True) + tail
assert subject(c) in new_p and live_subject(c) not in new_p and AGE_NEG in new_n and AGE_NEG not in old_n
pipe = load_sdxl(d0 / "lora" / f"{c['trigger']}.safetensors", 0.85); gate = Gate()
rec = {"character": f"CH{cid}", "seed": hs, "commit_files": str(FIX), "frames": []}
for name, p, n in (("fix", new_p, new_n), ("old", old_p, old_n)):
    img = pipe(p, negative_prompt=n, width=1024, height=1536, num_inference_steps=32, guidance_scale=5.0,
               generator=torch.Generator("cuda").manual_seed(hs)).images[0]
    ok, g = gate.check(img)
    row = {"prompt_kind": name, "subject_in_prompt": subject(c) if name == "fix" else live_subject(c),
           "negative_tail": n[-60:], "gate_ok": ok, **g}
    if ok:
        img.save(OUT / f"CH{cid}-{name}-{hs}.png"); row["file"] = f"CH{cid}-{name}-{hs}.png"
    else:
        row["file"] = None; row["deleted"] = "turned down by gate 0, not shown"
    rec["frames"].append(row); print(cid, json.dumps(row), flush=True)
json.dump(rec, open(OUT / "scores.json", "w"), indent=1, ensure_ascii=False)
print("fixcheck done")
