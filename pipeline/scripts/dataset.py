"""Step 4: identity-locked training set. IP-Adapter Plus Face (SDXL) carries the hero's face into
varied poses, framings, places, props, light, wardrobe and expression (config/variations.json).
Each kept image must match the hero by ArcFace and pass gate 0.
Usage: dataset.py <id> [N=40]          build the set
       dataset.py <id> --topup         raise a built set's mean ArcFace to the hero (train.sh runs it)"""
import json, random, sys, torch
from common import *

TOPUP = "--topup" in sys.argv
args = [a for a in sys.argv[1:] if not a.startswith("--")]
c = character(args[0]); N = int(args[1]) if len(args) > 1 else 40
# 0.55 starved half the cast (29, 30, 32 peaked at 0.53-0.56 over 200 tries at adapter 0.85, while 05/06
# cleared 0.62). Since verify.py now locks on the dataset centroid (mean >= 0.55) plus a hero floor, a
# 0.50 entry bar no longer lets lookalikes through unchecked.
THRESH = float(os.environ.get("ROTN_DATASET_MIN_ARC", "0.50"))
FLOOR = 0.6   # a set of 24 of 40 trains a usable lock; verify decides
FAR_THRESH = float(os.environ.get("ROTN_DATASET_FAR_ARC", "0.40"))
# A set's mean ArcFace to the hero predicts the lock's hero score: every lock that held trained on a
# set at >= 0.536 (most ~0.58); 03, 06, 27, 31 failed the 0.50 hero floor from sets at 0.47-0.51.
# The top-up keeps rendering and swaps the weakest kept image for a closer one until the set reaches
# this mean or TOPUP_TRIES run out. No entry bar moves; the set only gets closer to the hero.
TARGET = float(os.environ.get("ROTN_DATASET_TARGET_MEAN", "0.56"))
TOPUP_TRIES = int(os.environ.get("ROTN_TOPUP_TRIES", N * 2))

def mean_arc(items):
    a = [m["arc"] for m in items if m.get("arc") is not None]
    return sum(a) / len(a) if a else 0.0

# The lock copies the set's average face, not the hero: verify's hero score ran at ~0.8 of the
# set centroid's ArcFace to the hero. Locks held from centroids at 0.622-0.645 (02, 13, 15, 30);
# 26 (0.532) and 31 (0.600) trained 45 min each and missed the 0.50 hero floor. A topped-up set whose
# centroid sits under CARRY is parked before training, so the hero is re-picked instead. A stricter
# pre-check; no gate moves.
CARRY = float(os.environ.get("ROTN_DATASET_CARRY", "0.61"))

def check_carry(face, hero_emb):
    import numpy as np
    embs = [e[0] for p in sorted(cdir(c, "dataset", f"10_{c['trigger']}").glob("*.png"))
            for e in [face.embed(Image.open(p))] if e is not None]
    if not embs:
        return
    m = np.mean(embs, axis=0); m = m / np.linalg.norm(m); got = cos(m, hero_emb)
    log(c, f"dataset: set centroid to hero {got:.3f} (needs {CARRY})")
    if got < CARRY:
        log(c, f"dataset: set does not carry the hero (centroid {got:.3f} < {CARRY}); re-pick the hero")
        print("set does not carry the hero", file=sys.stderr); sys.exit(3)

dj = cdir(c, "dataset") / "dataset.json"
if TOPUP:
    if not dj.exists():
        sys.exit(0)
    prev = json.loads(dj.read_text())
    if prev.get("topup") or mean_arc(prev["items"]) >= TARGET:
        face = Face(); check_carry(face, face.embed(hero_face(c, face))[0])
        sys.exit(0)                      # already done, or close enough

out = cdir(c, "dataset", f"10_{c['trigger']}")
if not TOPUP:
    for stale in out.glob("*"):           # a run that was cut short restarts clean: the tries replay the same seeds
        stale.unlink()
face, gate = Face(), Gate(); hero = hero_face(c, face); hero_emb = face.embed(hero)[0]
pipe = load_sdxl()
pipe.load_ip_adapter(str(MODELS / "ipadapter"), subfolder="sdxl_models",
                     weight_name="ip-adapter-plus-face_sdxl_vit-h.safetensors",
                     image_encoder_folder="models/image_encoder")
sizes = [(1024, 1024), (896, 1152), (832, 1216), (1152, 896), (768, 1344)]

def render(tries, rng):
    """One try: (img, pick, arc, close), or None for a gate-0 reject or a close shot without a face."""
    pick = sample_variation(c, rng); w, h = rng.choice(sizes)
    img = pipe(variation_prompt(c, pick), negative_prompt=f"{negative(c)}, {LOOK_NEG}, {HAIR_NEG}", ip_adapter_image=hero,
               width=w, height=h, num_inference_steps=30, guidance_scale=5.0,
               generator=torch.Generator("cuda").manual_seed(50000 + tries)).images[0]
    ok, g = gate.check(img)
    if not ok:
        log(c, f"dataset gate0 reject try {tries} {g}"); return None
    e = face.embed(img)
    close = pick["framing"].startswith(("extreme", "close", "head", "half", "profile"))
    if e is None:
        return None if close else (img, pick, None, close)
    return img, pick, cos(hero_emb, e[0]), close

def save(name, img, pick, arc, close, tries, scale):
    img.save(out / f"{name}.png"); (out / f"{name}.txt").write_text(caption(c, pick))
    return {"file": name, "arc": None if arc is None else round(arc, 3), "close": close, "try": tries,
            "ip_scale": scale, **pick}

if TOPUP:
    meta, tries, arcs_seen = prev["items"], prev["tries"], prev["arcs_seen"]
    before = mean_arc(meta)
    # A step more face adapter than the set was built with: the replacements must beat the weakest.
    scale = min(0.85, round(prev["ip_scale"] + 0.1, 2)); pipe.set_ip_adapter_scale(scale)
    rng = random.Random(int(c["id"]) * 7919 + 1); swaps = 0
    for _ in range(TOPUP_TRIES):
        if mean_arc(meta) >= TARGET:
            break
        tries += 1; r = render(tries, rng)
        if r is None or r[2] is None:
            continue
        img, pick, arc, close = r; arcs_seen.append(round(arc, 3))
        pool = [m for m in meta if m.get("arc") is not None and bool(m.get("close")) == close]
        if not pool or arc < (THRESH if close else FAR_THRESH):
            continue
        weak = min(pool, key=lambda m: m["arc"])
        if arc <= weak["arc"]:
            continue
        meta[meta.index(weak)] = save(weak["file"], img, pick, arc, close, tries, scale); swaps += 1
    dj.write_text(json.dumps({**prev, "tries": tries, "arcs_seen": arcs_seen, "items": meta,
                              "topup": {"from": round(before, 3), "to": round(mean_arc(meta), 3),
                                        "swaps": swaps, "ip_scale": scale}}, indent=1))
    contact_sheet(sorted(out.glob("*.png")), cdir(c, "review") / "dataset-sheet.jpg")
    log(c, f"dataset top-up: mean ArcFace {before:.3f} -> {mean_arc(meta):.3f} ({swaps} swaps, face adapter {scale})")
    del pipe; torch.cuda.empty_cache(); check_carry(face, hero_emb)
    sys.exit(0)

scale = 0.65; pipe.set_ip_adapter_scale(scale)
arcs_seen = []   # every scored face, for the log: a failed set must say how far off it was
rng = random.Random(int(c["id"]) * 7919); kept = 0; tries = 0; meta = []
while kept < N and tries < N * 8:
    tries += 1
    # Some faces carry weakly at 0.65 (Mitali v3 kept 0 of ~190 faces). Every 30 tries, if fewer
    # than a quarter were kept, push the face adapter up a step (max 0.85).
    if tries % 30 == 1 and tries > 1 and kept < (tries - 1) / 4 and scale < 0.85:
        scale = round(scale + 0.1, 2); pipe.set_ip_adapter_scale(scale)
        log(c, f"dataset: yield {kept}/{tries - 1}, face adapter -> {scale}")
    # A hero that does not carry never fills the set: Pushpa's ran 320 tries (1.8 h) at a median of
    # 0.40. Stop after 60 and say so, so the hero is re-picked instead.
    if tries == 61 and len(arcs_seen) >= 30 and sorted(arcs_seen)[len(arcs_seen) // 2] < 0.42:
        log(c, f"dataset: hero does not carry (median ArcFace {sorted(arcs_seen)[len(arcs_seen) // 2]} after 60 tries)")
        break
    r = render(tries, rng)
    if r is None:
        continue
    img, pick, arc, close = r
    if arc is None:
        # distant full-body shots may lose the detector; keep a few for body variety
        if sum(1 for m in meta if m["arc"] is None) >= N // 8:
            continue
    else:
        arcs_seen.append(round(arc, 3))
        # ArcFace is noisy on the small faces of body shots (half the framings): they get a lower bar
        # but may fill at most half the set, so the close shots still carry the identity.
        if arc < (THRESH if close else FAR_THRESH):
            continue
        if not close and arc < THRESH and sum(1 for m in meta if not m["close"]) >= N // 2:
            continue
    kept += 1
    meta.append(save(f"{c['id']}-{kept:03d}", img, pick, arc, close, tries, scale))
dj.write_text(json.dumps({"tries": tries, "kept": kept, "ip_scale": scale, "arcs_seen": arcs_seen, "items": meta}, indent=1))
contact_sheet(sorted(out.glob("*.png")), cdir(c, "review") / "dataset-sheet.jpg")
top = sorted(arcs_seen)[-5:]
log(c, f"dataset: kept {kept}/{N} after {tries} tries (face adapter {scale}; best arcs {top}; mean {mean_arc(meta):.3f})")
if kept < N * FLOOR:
    dj.rename(cdir(c, "dataset") / "dataset-failed.json")   # rerun retries
    print(f"dataset too small ({kept}); re-pick the hero", file=sys.stderr)
    sys.exit(3)                              # 3: a result, not a crash; run.sh parks the character
