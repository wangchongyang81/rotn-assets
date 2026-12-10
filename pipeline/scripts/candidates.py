"""Step 1-2: 48 hero candidates per character, gate 0 on each. Usage: candidates.py <id>[,<id>...] [count]
A count below 48 is a prompt preflight: it renders the first seeds only and leaves the step open, so
checksheet.py can show whether the dossier's tokens give the dossier's look before a lane commits.
Several ids share one model load."""
import json, sys, torch
from common import *

gate = Gate(); pipe = load_sdxl(); count = int(sys.argv[2]) if len(sys.argv) > 2 else 48
for cid in sys.argv[1].split(","):
    c = character(cid); out = cdir(c, "candidates")
    prompt, neg, rows = hero_prompt(c), f"{negative(c)}, {SCENE_NEG}, {LOOK_NEG}, {HAIR_NEG}, {HERO_NEG}", []
    # A pool belongs to one prompt, and images are resumed by name. After a token fix, a preflight's
    # images of the earlier prompt stayed and mixed into the new pool. A preflight's images are
    # replaced; a full pool of another prompt stops the step, because its hero may be in use.
    stamp = out / "prompt.txt"; text = f"{prompt}\n{neg}\n"; full = out / "candidates.json"
    was = (stamp.read_text() if stamp.exists() else "{prompt}\n{negative}\n".format(**json.loads(full.read_text()))
           if full.exists() else text)
    if was != text and full.exists():
        log(c, f"candidates: the pool was rendered from another prompt; hero.sh retire {cid}, then run again")
        sys.exit(3)
    if was != text:
        stale = list(out.glob("cand-*.png")); [p.unlink() for p in stale]
        log(c, f"candidates: the prompt changed; {len(stale)} preflight images of the earlier prompt removed")
    stamp.write_text(text)
    for seed in range(1000, 1000 + count):
        p = out / f"cand-{seed}.png"
        if not p.exists():
            img = pipe(prompt, negative_prompt=neg, width=1024, height=1536, num_inference_steps=32,
                       guidance_scale=5.0, generator=torch.Generator("cuda").manual_seed(seed)).images[0]
            ok, g = gate.check(img)
            if not ok:
                log(c, f"gate0 reject seed {seed} {g}"); rows.append({"seed": seed, "ok": False, **g}); continue
            part = p.with_suffix(".part"); img.save(part, format="PNG"); os.replace(part, p)   # a killed run leaves no cut-off PNG to resume on
        rows.append({"seed": seed, "ok": True})
    if count >= 48:
        (out / "candidates.json").write_text(json.dumps({"prompt": prompt, "negative": neg, "rows": rows}, indent=1))
    log(c, f"candidates: {sum(r['ok'] for r in rows)} of {count} passed gate 0")
