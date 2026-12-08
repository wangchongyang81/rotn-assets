"""Step 1-2: 48 hero candidates per character, gate 0 on each. Usage: candidates.py <id>"""
import json, sys, torch
from common import *

c = character(sys.argv[1]); out = cdir(c, "candidates"); gate = Gate(); pipe = load_sdxl()
prompt, neg, rows = hero_prompt(c), f"{negative(c)}, {SCENE_NEG}, {LOOK_NEG}, {HAIR_NEG}", []
for seed in range(1000, 1048):
    p = out / f"cand-{seed}.png"
    if not p.exists():
        img = pipe(prompt, negative_prompt=neg, width=1024, height=1536, num_inference_steps=32,
                   guidance_scale=5.0, generator=torch.Generator("cuda").manual_seed(seed)).images[0]
        ok, g = gate.check(img)
        if not ok:
            log(c, f"gate0 reject seed {seed} {g}"); rows.append({"seed": seed, "ok": False, **g}); continue
        img.save(p)
    rows.append({"seed": seed, "ok": True})
(out / "candidates.json").write_text(json.dumps({"prompt": prompt, "negative": neg, "rows": rows}, indent=1))
log(c, f"candidates: {sum(r['ok'] for r in rows)} of 48 passed gate 0")
