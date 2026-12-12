"""0e: clothed verdict frames for a human read (reads_adult / reads_young / borderline). Clothed only.
Hero prompt and negative from candidates.py, with the subject phrase swapped for the sweep family given,
live hub lock at 0.85, DPM++ 2M karras, 32 steps, CFG 5, 1024x1536. Two views (front, three-quarter) x
two fixed seeds (hero seed, hero seed + 500) per character. No re-rolls: a fixed sample, so the frames
shown are not chosen for reading older. Gate 0 still runs (standing rule: a frame it turns down is
deleted, never sent); every frame's scores are kept, and how many were turned down is part of the
evidence. File names carry the character and view only: no scores, no read.
Ladder runs: TAG=<name> writes to verdict/<name>/; LORA=<path> renders with a lab lock in place of the
live one; EXTRA_NEG adds terms to the negative.
Usage (pod): verdict.py <family> <id>[,<id>...]"""
import json, os, pathlib, sys, torch
# ROTN_REPO points a staged checkout at its own scripts (the proof frame runs beside a live pilot).
sys.path.insert(0, str(pathlib.Path(os.environ.get("ROTN_REPO", "/workspace/rotn/rotn-assets")) / "pipeline" / "scripts"))
from common import *
FAM, IDS = sys.argv[1], sys.argv[2].split(",")
OUT = pathlib.Path("/workspace/rotn/logs/agecheck2/verdict") / os.environ.get("TAG", "clothed")
FEAT = "mature face, defined jaw, no baby fat"; YOUTH = "child, teen, baby face, youthful"
FRAME = "half-body portrait from the waist up of"
# The three-quarter wording (fixed 2026-12-12; handoff/agecheck/run2/VERDICTS.md). The first wording buried
# the turn in a long framing clause and kept HERO_FACE's "looking into the camera", which pulled the head
# back to frontal (CH09's "3q" frames turned no more than her front ones). Now the view leads, as in
# anchors.py, the camera clause goes, and a frontal head is negated. WORDING=frozen reproduces the
# ladder's frames (CH11 R1/R3b, the pilot), which were all rendered with the first wording.
FROZEN = os.environ.get("WORDING") == "frozen"
VIEWS = {"front": FRAME,
         "3q": ("half-body three-quarter view portrait from the waist up, body and head turned thirty degrees to one side, of"
                if FROZEN else "three-quarter view, half-body portrait from the waist up of")}
FACE_3Q = HERO_FACE.replace(", looking into the camera", "") + ", head turned to one side, eyes looking past the camera"
NEG_3Q = "looking into the camera, frontal view, facing the camera, straight-on face"
H = pathlib.Path("/workspace/rotn/hub/characters")
gate = Gate(); face = Face()
for cid in IDS:
    c = character(cid); d0 = next(H.glob(f"{cid}-*"))
    hs = int(json.load(open(d0 / "report.json"))["pick"]["hero"]["file"].split("-")[1].split(".")[0])
    h = c["heritage"]; base = subject(c)   # the slot hero_prompt carries; swapped per family
    fam = {"baseline": (live_subject(c), ""),   # the pre-fix live slot
           "numeric": (f"adult {h} woman in her early thirties, with {h} facial features", ""),
           "feature": (f"adult {h} woman with {h} facial features, {FEAT}", ""),
           "both_neg": (f"adult {h} woman in her early thirties, with {h} facial features, {FEAT}", YOUTH)}[FAM]
    prompt0 = hero_prompt(c); assert base in prompt0 and FRAME in prompt0
    neg = f"{negative(c, live=True)}, {SCENE_NEG}, {LOOK_NEG}, {HAIR_NEG}, {HERO_NEG}" + (f", {fam[1]}" if fam[1] else "") \
          + (f", {os.environ['EXTRA_NEG']}" if os.environ.get("EXTRA_NEG") else "")
    lora = pathlib.Path(os.environ["LORA"]) if os.environ.get("LORA") else d0 / "lora" / f"{c['trigger']}.safetensors"
    hero_emb = face.embed(hero_face(c, face))[0]      # identity: ArcFace to her approved hero
    pipe = load_sdxl(lora, 0.85)
    d = OUT / f"CH{cid}"; d.mkdir(parents=True, exist_ok=True)
    rec = {"character": f"CH{cid}", "family": FAM, "subject": fam[0], "extra_negative": fam[1], "hero_seed": hs, "lock": str(lora), "negative": neg,
           "lora_weight": 0.85, "sampler": "DPM++ 2M karras", "steps": 32, "cfg": 5.0, "size": [1024, 1536], "frames": []}
    for view, framing in VIEWS.items():
        prompt = prompt0.replace(base, fam[0]).replace(FRAME, framing)
        vneg = neg
        if view == "3q" and not FROZEN:
            assert HERO_FACE in prompt
            prompt = prompt.replace(HERO_FACE, FACE_3Q); vneg = f"{neg}, {NEG_3Q}"
        for s in (hs, hs + 500):
            img = pipe(prompt, negative_prompt=vneg, width=1024, height=1536, num_inference_steps=32,
                       guidance_scale=5.0, generator=torch.Generator("cuda").manual_seed(s)).images[0]
            ok, g = gate.check(img)
            fs = face.all(img); yaw = round(float(fs[0].pose[1]), 1) if len(fs) == 1 else None
            arc = round(float(cos(hero_emb, fs[0].normed_embedding)), 3) if len(fs) == 1 else None
            row = {"view": view, "seed": s, "prompt": prompt, "negative": vneg, "wording": "frozen" if FROZEN else "fixed",
                   "yaw": yaw, "arc": arc, "gate_ok": ok, **g}
            if ok:
                name = f"CH{cid}-{view}-{s}.png"; img.save(d / name); row["file"] = name
            else:
                row["file"] = None; row["deleted"] = "turned down by gate 0, not shown"
            rec["frames"].append(row); print(cid, json.dumps({k: v for k, v in row.items() if k != "prompt"}), flush=True)
            json.dump(rec, open(d / "scores.json", "w"), indent=1, ensure_ascii=False)
    del pipe; torch.cuda.empty_cache()
print("done")
