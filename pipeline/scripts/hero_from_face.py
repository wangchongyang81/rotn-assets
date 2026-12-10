"""Step 3b: hero candidates from a chosen face. Where a dossier's hair colour pulls the face away
from its heritage (blonde on an Egyptian, orange on a Maya), a pool holds the right face under the
wrong hair and the right hair over the wrong face, and no hero: Varchas's golden hair held on 4 of
21 usable candidates, all of them fair and young, and Savitri's orange on none of 14. This renders
new candidates with the face of one candidate, held by InstantID's IdentityNet, under the hero
prompt with the dossier's hair moved to the front. The look tokens stay off, because they would
carry the old hair, and the guidance is the plain pipeline's 5, because at the face pass's 3.5 the
prompt lost to the usual hair of a face (Mahati's shaved head came out long-haired 18 times of 18).
The new images join the pool as cand-3000 and up; pick.py ranks them with the rest, and the lead
approves as always. Usage: hero_from_face.py <id> <seed of the face> [count=24]"""
import sys
from common import *
from instantid import InstantID

c = character(sys.argv[1]); pool = cdir(c, "candidates"); src = pool / f"cand-{sys.argv[2]}.png"
count = int(sys.argv[3]) if len(sys.argv) > 3 else 24
if not src.exists():
    sys.exit(f"{src.name}: no such candidate")
face, gate = Face(), Gate()
crop = face_crop(Image.open(src).convert("RGB"), face); ok, g = gate.check(crop)
if not ok:
    sys.exit(f"{src.name}: its face crop fails gate 0 {g}")
tokens = c["pos"].split(", "); hair = [t for t in tokens if "hair" in t]
prompt = hero_prompt({**c, "pos": ", ".join(hair + [t for t in tokens if t not in hair])})
neg = f"{negative(c)}, {SCENE_NEG}, {LOOK_NEG}, {HAIR_NEG}, {HERO_NEG}"
engine = InstantID(crop); engine.state["look"] = 0
kept = 0
for seed in range(3000, 3000 + count):
    p = pool / f"cand-{seed}.png"
    if p.exists():
        kept += 1; continue
    img = engine.render(prompt, neg, 1024, 1536, seed, guidance=5.0)
    if img is None:                     # the draft showed no single face
        continue
    ok, g = gate.check(img)
    if not ok:
        log(c, f"hero from face: gate0 reject seed {seed} {g}"); continue
    part = p.with_suffix(".part"); img.save(part, format="PNG"); os.replace(part, p); kept += 1
log(c, f"hero from face: {kept} of {count} candidates with the face of {src.name} passed gate 0")
if not kept:
    sys.exit(3)
