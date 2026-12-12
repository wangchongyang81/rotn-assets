"""Age calibration on skeleton renders, render-free, from the pair records (owner, after run 8: "fit the bias as the rate
was fitted, from records"). Reads pairs-run*.jsonl (a record repeated across runs counts once) and anchor_scores.json
(the live anchors' face-model reads); writes agecal.json beside the pairs data.

Per pair, all at the live anchor's seed except a re-draw, every read the face model's (integer years):
  live      the live anchor (live prompt, no skeleton)
  noskel    the no-skeleton control: today's prompt, no skeleton, the live angle
  control   the skeleton frontal control (framed to the re-posed draw)
  draws     the re-posed draws, each with its yaw
Splits (each per pair, then summarised by mean and range):
  prompt          noskel - live              what the prompt alone does
  skeleton_zero   control - noskel           the skeleton at (near) zero turn, against the same prompt
  control_live    control - live             the owner's comparison (it mixes the prompt with the skeleton)
  turn            draw - control             the turn, against the skeleton at zero; per degree of gain as the rate
  draw_spread     |draw 2 - draw 1|          two draws of the same pair (a retry): the read's own noise
The turn slope is fitted through the origin on every draw that turned (gain 10 deg or more; years per 10 deg of gain),
like the rate. Nothing here gates.
  python agecal.py <pairs data dir> <anchor_scores.json> [out.json]
"""
import glob, json, pathlib, sys


MIN_GAIN = 10.0   # degrees: CH02 face-34's draws (gains 3-4, the skeleton never turned her) are left out of the turn fit


def key(r):
    return (r["character"], r["anchor"], r.get("skeleton_scale") or 1.0,
            tuple((x["turn"], (x["row"] or {}).get("age_est")) for x in r["reposed"]))


def summary(xs):
    xs = [x for x in xs if x is not None]
    return {"n": len(xs), "mean": round(sum(xs) / len(xs), 2) if xs else None, "min": min(xs) if xs else None,
            "max": max(xs) if xs else None}


def main(data_dir, scores_path, out_path=None):
    live_age = {(a["character"], a["anchor"]): a.get("age_est") for a in json.load(open(scores_path))}
    seen, pairs = set(), []
    for f in sorted(glob.glob(str(pathlib.Path(data_dir) / "pairs-run*.jsonl"))):
        for line in open(f):
            r = json.loads(line); k = key(r)
            if k in seen:
                continue
            seen.add(k)
            ctl = next((x for x in r["controls"] if x["framed"]), None)
            c = (ctl or {}).get("row") or {}; nk = r.get("noskel") or {}; la = live_age.get((r["character"], r["anchor"]))
            draws = [{"yaw": (x["row"] or {}).get("yaw"), "age": (x["row"] or {}).get("age_est")} for x in r["reposed"]]
            p = {"character": r["character"], "anchor": r["anchor"], "skeleton_scale": r.get("skeleton_scale") or 1.0,
                 "run": pathlib.Path(f).stem.split("-")[-1], "live": la, "noskel": nk.get("age_est"),
                 "control": c.get("age_est"), "control_yaw": c.get("yaw"), "draws": draws}
            p["prompt"] = None if None in (p["noskel"], la) else p["noskel"] - la
            p["skeleton_zero"] = None if None in (p["control"], p["noskel"]) else p["control"] - p["noskel"]
            p["control_live"] = None if None in (p["control"], la) else p["control"] - la
            p["turn"] = []
            for d in draws:
                if None not in (d["age"], d["yaw"], p["control"], p["control_yaw"]):
                    g = abs(d["yaw"]) - abs(p["control_yaw"])
                    p["turn"].append({"gain": round(g, 1), "years": d["age"] - p["control"]})
            ages = [d["age"] for d in draws if d["age"] is not None]
            p["draw_spread"] = abs(ages[1] - ages[0]) if len(ages) == 2 else None
            pairs.append(p)
    turn = [t for p in pairs for t in p["turn"] if t["gain"] >= MIN_GAIN]   # a draw that did not turn says nothing of the turn
    den = sum(t["gain"] ** 2 for t in turn)
    out = {"pairs": pairs,
           "prompt": summary([p["prompt"] for p in pairs]),
           "skeleton_zero": summary([p["skeleton_zero"] for p in pairs]),
           "control_live": summary([p["control_live"] for p in pairs]),
           "turn_years": summary([t["years"] for t in turn]),
           "turn_per_10_through_origin": round(10 * sum(t["gain"] * t["years"] for t in turn) / den, 2) if den else None,
           "turn_per_10_per_draw": [round(10 * t["years"] / t["gain"], 2) for t in turn],
           "draw_spread": summary([p["draw_spread"] for p in pairs]),
           "note": "face-model reads are integers; one record per distinct pair (runs 3, 6 and 7 repeat some); nothing gates"}
    js = json.dumps(out, indent=1)
    if out_path:
        pathlib.Path(out_path).write_text(js + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "pairs"}, indent=1))
    return out


if __name__ == "__main__":
    main(*sys.argv[1:])
