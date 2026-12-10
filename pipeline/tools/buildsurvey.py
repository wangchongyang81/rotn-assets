"""Which characters have a build their first lock does not draw by itself? (identity audit, 2026-12-10)
Three retrains of 10 Vidhi and one of 18 Vama left the lock's own build where it was, so the body
check as written can only be passed by a character whose dossier build her lock already draws. This
counts them. For each character given it draws the body check's measuring figures with her live lock
(idcheck.py's words and seeds): told, with the dossier's build pushed (body.push), and alone, with
nothing named, until READS of each can be read or the tries are spent. It prints and records W told,
W alone, the gap between them, how many figures could be read and why the others could not, and how
many of the alone figures gate 0 would turn down, with the middle of their age read.
Nothing is kept: every figure is measured and thrown away.
Usage: buildsurvey.py <id> [<id> ...]     one JSON line per character is added to logs/audit/buildsurvey.jsonl"""
import json, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import numpy as np, torch
from common import *
from body import Shape, MEASURE, MEASURE_NEG, push, build_words

READS, TRIES, TRIES_TOLD, NEED, GAP = 12, 18, 36, 6, 0.10       # idcheck.py's
# ROTN_SURVEY_ARMS=1 names the lowered arms in the negative (body.MEASURE_NEG), as idcheck.py does since
# the first pass of this survey could not read the pushed figures of 09 and 11; rows then carry "arms": true
# and go to buildsurvey-arms.jsonl.
ARMS = os.environ.get("ROTN_SURVEY_ARMS") == "1"
out = ROOT / "logs" / "audit"; out.mkdir(parents=True, exist_ok=True)
pipe = load_sdxl(); shape, face, gate = Shape(), Face(), Gate()
for cid in sys.argv[1:]:
    c = character(cid); t0 = time.time()
    lora = cdir(c, "lora") / f"{c['trigger']}.safetensors"
    if not lora.exists():
        print(cid, "no lock"); continue
    pipe.unload_lora_weights(); pipe.load_lora_weights(str(lora), adapter_name="id"); pipe.set_adapters(["id"], adapter_weights=[0.85])
    lead, against = push(c); row = {"id": cid, "name": c["name"], "build": build_words(c), "lead": lead, "against": against}
    for told in ((True, False) if lead else (False,)):
        reads, why, turned, ages = [], {}, 0, []; n = 0
        for i in range(TRIES_TOLD if told else TRIES):
            if len(reads) >= READS:
                break
            n += 1
            text = (f"{c['trigger']}, full body photograph of {subject(c)}, " + (f"{lead}, " if told else "") + f"{his_her(c, MEASURE)}")
            img = pipe(text, negative_prompt=f"{negative(c)}, " + (f"{against}, " if told and against else "")
                       + (f"{his_her(c, MEASURE_NEG)}, " if ARMS else "") + f"cropped, close-up, {HAIR_NEG}",
                       width=832, height=1216, num_inference_steps=30, guidance_scale=5.5,
                       generator=torch.Generator("cuda").manual_seed(62000 + i)).images[0]
            ok, g = gate.check(img); turned += 0 if ok else 1; ages.append(g.get("age_est"))
            fs = face.all(img); r, w = shape.read(img, fs[0] if len(fs) == 1 else None)
            if r:
                reads.append(r["chest"] + r["waist"] + r["hip"])
            else:
                why[w] = why.get(w, 0) + 1
        ages = [a for a in ages if a is not None]
        row["told" if told else "alone"] = {"w": round(float(np.median(reads)), 3) if len(reads) >= NEED else None, "read": len(reads),
                                            "drawn": n, "not_read": why, "gate_turned_down": turned,
                                            "age": round(float(np.median(ages)), 1) if ages else None}
    t, a = row.get("told", {}).get("w"), row["alone"]["w"]
    row["gap"] = None if t is None or a is None else round(t - a, 3)
    row["has_gap"] = None if row["gap"] is None else bool(abs(row["gap"]) >= GAP)
    row["minutes"] = round((time.time() - t0) / 60, 1)
    row["arms"] = ARMS
    with (out / ("buildsurvey-arms.jsonl" if ARMS else "buildsurvey.jsonl")).open("a") as f:
        f.write(json.dumps(row) + "\n")
    print("SURVEY", cid, c["name"], "| build:", row["build"] or "none named", "| told", row.get("told"), "| alone", row["alone"],
          "| gap", row["gap"], "| has gap", row["has_gap"], flush=True)
print("BUILDSURVEY DONE")
