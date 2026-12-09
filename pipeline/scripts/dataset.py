"""Step 4: identity-locked training set. An engine carries the hero's face into varied poses,
framings, places, props, light, wardrobe and expression (config/variations.json): InstantID
(instantid.py), or IP-Adapter Plus Face with ROTN_SET_ENGINE=ipadapter. Each kept image must match
the hero by ArcFace and pass gate 0.
Usage: dataset.py <id> [N=40]          build the set
       dataset.py <id> --topup         raise a built set's mean ArcFace to the hero (train.sh runs it)"""
import json, random, sys, time, torch
from common import *

TOPUP = "--topup" in sys.argv
args = [a for a in sys.argv[1:] if not a.startswith("--")]
c = character(args[0]); N = int(args[1]) if len(args) > 1 else 40
dj = cdir(c, "dataset") / "dataset.json"
prev = json.loads(dj.read_text()) if TOPUP and dj.exists() else None
if TOPUP and prev is None:
    sys.exit(0)
# A set is topped up by the engine that built it. Sets from before the InstantID engine name none.
ENGINE = prev.get("engine", "ipadapter") if prev else os.environ.get("ROTN_SET_ENGINE", "instantid")
# Per engine: the ArcFace bars a kept image must clear against the hero (close framings, body
# framings), the mean the top-up raises a set to, the set centroid a set must reach before it is
# trained on, the adapter strength the engine starts at and may rise to, and the median of the
# scored faces under which the build stops because the hero does not carry.
BARS = {
    # 0.55 starved half the cast (29, 30, 32 peaked at 0.53-0.56 over 200 tries at adapter 0.85, while
    # 05/06 cleared 0.62), so the bar sat at 0.50 and verify.py's hero floor caught what it let through.
    # Every lock that held trained on a set whose mean was >= 0.536 (most ~0.58), hence the 0.56 target.
    "ipadapter": dict(close=0.50, far=0.40, target=0.56, carry=0.61, start=0.65, top=0.85, stop=0.42),
    # Probes sat at 0.63-0.78 a face. At a median of 0.50 the body shots still pass (0.45) but few
    # close ones do (0.60), so the set fills its body half and then runs every remaining try.
    "instantid": dict(close=0.60, far=0.45, target=0.65, carry=0.75, start=0.8, top=1.0, stop=0.50),
}[ENGINE]
THRESH = float(os.environ.get("ROTN_DATASET_MIN_ARC", BARS["close"]))
FLOOR = 0.6   # a set of 24 of 40 trains a usable lock; verify decides
FAR_THRESH = float(os.environ.get("ROTN_DATASET_FAR_ARC", BARS["far"]))
# The top-up keeps rendering and swaps the weakest kept image for a closer one until the set reaches
# this mean or TOPUP_TRIES run out. No entry bar moves; the set only gets closer to the hero.
TARGET = float(os.environ.get("ROTN_DATASET_TARGET_MEAN", BARS["target"]))
TOPUP_TRIES = int(os.environ.get("ROTN_TOPUP_TRIES", N * 2))

def mean_arc(items):
    a = [m["arc"] for m in items if m.get("arc") is not None]
    return sum(a) / len(a) if a else 0.0

# The lock copies the set's average face, not the hero: verify's hero score ran at ~0.8 of the
# set centroid's ArcFace to the hero. Locks held from centroids at 0.622-0.645 (02, 13, 15, 30);
# 26 (0.532) and 31 (0.600) trained 45 min each and missed the 0.50 hero floor. A topped-up set whose
# centroid sits under CARRY is parked before training, so the hero is re-picked instead. A stricter
# pre-check; no gate moves.
CARRY = float(os.environ.get("ROTN_DATASET_CARRY", BARS["carry"]))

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

if TOPUP and (prev.get("topup") or mean_arc(prev["items"]) >= TARGET):
    face = Face(); check_carry(face, face.embed(hero_face(c, face))[0])
    sys.exit(0)                          # already done, or close enough

out = cdir(c, "dataset", f"10_{c['trigger']}")
if not TOPUP:
    for stale in out.glob("*"):           # a run that was cut short restarts clean: the tries replay the same seeds
        stale.unlink()
face, gate, outfit = Face(), Gate(), Outfit(c); hero = hero_face(c, face); hero_emb = face.embed(hero)[0]
# Tries dropped because the outfit shows more skin than the caption says: on the draft, before the
# face pass is spent on it, and on the finished image.
t0 = time.time(); bare = {"draft": 0, "final": 0}

class IPAdapterPlusFace:
    """The hero's face crop as a CLIP image prompt. Per image it sat at 0.50-0.60 to the hero and
    the sets' centroids at 0.53-0.68, too loose for 18 of the 34 faces to lock from."""
    def __init__(self, hero):
        self.pipe = load_sdxl(); self.hero = hero
        self.pipe.load_ip_adapter(str(MODELS / "ipadapter"), subfolder="sdxl_models",
                                  weight_name="ip-adapter-plus-face_sdxl_vit-h.safetensors",
                                  image_encoder_folder="models/image_encoder")

    def render(self, prompt, negative_prompt, width, height, seed, scale, accept=None):
        self.pipe.set_ip_adapter_scale(scale)             # one pass, so there is no draft to accept
        return self.pipe(prompt, negative_prompt=negative_prompt, ip_adapter_image=self.hero, width=width,
                         height=height, num_inference_steps=30, guidance_scale=5.0,
                         generator=torch.Generator("cuda").manual_seed(seed)).images[0]

if ENGINE == "instantid":
    from instantid import InstantID
    engine = InstantID(hero)
else:
    engine = IPAdapterPlusFace(hero)
# A set records what built it, and a top-up with other settings would mix two looks in one set.
SETTINGS = getattr(engine, "settings", {})
if TOPUP and prev.get("settings", {}) != SETTINGS:
    log(c, f"dataset top-up: the set was built with other {ENGINE} settings ({prev.get('settings', {})}); left as it is")
    del engine; torch.cuda.empty_cache(); check_carry(face, hero_emb)
    sys.exit(0)
sizes = [(1024, 1024), (896, 1152), (832, 1216), (1152, 896), (768, 1344)]

def render(tries, rng):
    """One try: (img, pick, arc, close), or None for no image, a gate-0 reject, an outfit barer than
    its caption, a second person in the frame or a close shot without a face."""
    pick = sample_variation(c, rng); w, h = rng.choice(sizes)
    # The caption names the wardrobe, so what the image shows beyond it is learned as the character:
    # a sleeveless render under a "long-sleeved" caption teaches the trigger bare arms. Bare arms
    # pass only where the caption names them (some signatures are sleeveless); strapless, strappy,
    # backless, cropped and plunging cuts never do.
    strict = not Outfit.SLEEVELESS.search(pick["wardrobe_text"])
    covered = lambda im, box: outfit.covered(im, box, strict) >= Outfit.COVERED
    img = engine.render(variation_prompt(c, pick), f"{negative(c)}, {LOOK_NEG}, {HAIR_NEG}", w, h, 50000 + tries, scale,
                        accept=covered)
    if img is None:
        return None
    if img is False:
        bare["draft"] += 1; return None
    ok, g = gate.check(img)
    if not ok:
        log(c, f"dataset gate0 reject try {tries} {g}"); return None
    found = face.all(img)
    if len(found) > 1:                   # the caption describes one person; "no face" used to cover this too
        return None
    f = found[0] if found else None
    if not covered(img, None if f is None else f.bbox):
        bare["final"] += 1; return None
    close = pick["framing"].startswith(("extreme", "close", "head", "half", "profile"))
    if f is None:
        return None if close else (img, pick, None, close)
    return img, pick, cos(hero_emb, f.normed_embedding), close

def save(name, img, pick, arc, close, tries, scale):
    img.save(out / f"{name}.png"); (out / f"{name}.txt").write_text(caption(c, pick))
    return {"file": name, "arc": None if arc is None else round(arc, 3), "close": close, "try": tries,
            "ip_scale": scale, **pick}

if TOPUP:
    meta, tries, arcs_seen = prev["items"], prev["tries"], prev["arcs_seen"]
    before = mean_arc(meta)
    # A step more face adapter than the set was built with: the replacements must beat the weakest.
    scale = min(BARS["top"], round(prev["ip_scale"] + 0.1, 2))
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
    del engine; torch.cuda.empty_cache(); check_carry(face, hero_emb)
    sys.exit(0)

scale = BARS["start"]
arcs_seen = []   # every scored face, for the log: a failed set must say how far off it was
rng = random.Random(int(c["id"]) * 7919); kept = 0; tries = 0; meta = []
while kept < N and tries < N * 8:
    tries += 1
    # Some faces carry weakly at the starting strength (Mitali v3 kept 0 of ~190 faces at IP-Adapter
    # 0.65). Every 30 tries, if fewer than a quarter of the scored faces were kept, push the face
    # adapter up a step. Tries lost to gate 0 or a bare outfit say nothing about the face.
    if tries % 30 == 1 and tries > 1 and kept < len(arcs_seen) / 4 and scale < BARS["top"]:
        scale = round(scale + 0.1, 2)
        log(c, f"dataset: yield {kept}/{tries - 1}, face adapter -> {scale}")
    # A hero that does not carry never fills the set: Pushpa's ran 320 tries (1.8 h) at a median of
    # 0.40. Once 30 faces are scored, stop if their median is that low and say so, so the hero is
    # re-picked instead. (Tries lost to gate 0 or the outfit read score no face, so the count of
    # tries alone could pass the one check it used to get.)
    if tries % 30 == 1 and len(arcs_seen) >= 30 and sorted(arcs_seen)[len(arcs_seen) // 2] < BARS["stop"]:
        log(c, f"dataset: hero does not carry (median ArcFace {sorted(arcs_seen)[len(arcs_seen) // 2]} over {len(arcs_seen)} faces)")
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
dj.write_text(json.dumps({"engine": ENGINE, "settings": SETTINGS, "tries": tries, "kept": kept, "bare": bare, "ip_scale": scale, "arcs_seen": arcs_seen,
                          "minutes": round((time.time() - t0) / 60, 1), "items": meta}, indent=1))
contact_sheet(sorted(out.glob("*.png")), cdir(c, "review") / "dataset-sheet.jpg")
top = sorted(arcs_seen)[-5:]
log(c, f"dataset: kept {kept}/{N} after {tries} tries in {(time.time() - t0) / 60:.0f} min ({ENGINE} {scale}; "
       f"outfit barer than its caption: {bare['draft']} drafts, {bare['final']} renders; best arcs {top}; "
       f"mean {mean_arc(meta):.3f})")
if kept < N * FLOOR:
    dj.rename(cdir(c, "dataset") / "dataset-failed.json")   # rerun retries
    print(f"dataset too small ({kept}); re-pick the hero", file=sys.stderr)
    sys.exit(3)                              # 3: a result, not a crash; run.sh parks the character
