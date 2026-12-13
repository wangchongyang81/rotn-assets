"""CH09 follow-on read-out (handoff/agecheck/run2/CH09-PLAN.md, pre-registered; lead rulings 2026-12-13).

Age, three comparators, every frame with its yaw:
  front pair  against 32.5   primary, but only while each front frame sits within FRONT_YAW (5 degrees) of 0; a front
                             frame over that is confounded, and then the 3q pair carries the read (lead fix 3)
  3q pair     against 37.0   confounded (fix3q's 3q frames sat at yaw 15.2 and 17.7)
  four-frame  against 34.75  the set mean
Floor: 28 on every frame and on the mean; one frame under 28 (27 included) fails the set. A frame gate 0 turned down
has no read: it is deleted, listed and counted as missing; the set is then read on what remains and says so.
Success: the close in years from each comparator toward 28 (comparator - read); at or above the comparator is no close.
Vehicle rows (record only): rule exception, bar = max(0.50, arc_live - rate x gain), gain = max(0, |yaw| - |yaw_live|).
Usage: ch09_readout.py <NN.json from rebuild_v4.sh> [vehicle.jsonl] > readout.json"""
import json, sys

FLOOR, FRONT_YAW = 28, 5.0
COMP = {"front": 32.5, "3q": 37.0, "all": 34.75}


def readout(res, vehicle=()):
    fr = res["frames"]
    ok = [f for f in fr if f["gate_ok"] and f.get("age_est") is not None]
    missing = [{"view": f["view"], "seed": f["seed"]} for f in fr if f not in ok]
    by = {v: [f for f in ok if f["view"] == v] for v in ("front", "3q")}
    mean = lambda xs: round(sum(xs) / len(xs), 2) if xs else None
    front_confounded = [f["seed"] for f in by["front"] if f["yaw"] is None or abs(f["yaw"]) > FRONT_YAW]
    reads = {}
    for k, frames in (("front", by["front"]), ("3q", by["3q"]), ("all", ok)):
        m = mean([f["age_est"] for f in frames])
        reads[k] = {"ages": [f["age_est"] for f in frames], "yaws": [f["yaw"] for f in frames], "mean": m,
                    "comparator": COMP[k], "close_years": None if m is None else round(COMP[k] - m, 2),
                    "closed": m is not None and m < COMP[k]}
    under = [{"view": f["view"], "seed": f["seed"], "age": f["age_est"]} for f in ok if f["age_est"] < FLOOR]
    floor_ok = not under and reads["all"]["mean"] is not None and reads["all"]["mean"] >= FLOOR
    primary = "3q" if (front_confounded or not by["front"]) else "front"
    out = {"epoch": res.get("age_epoch"), "locked": res.get("verify_locked"), "frames_missing": missing,
           "front_confounded_seeds": front_confounded, "primary": primary, "reads": reads,
           "floor": {"value": FLOOR, "under": under, "mean": reads["all"]["mean"], "pass": floor_ok},
           "note": None if res.get("verify_locked") else "age read on an unlocked lock: reported as such, cannot be installed"}
    rows = []
    for v in vehicle:
        if v.get("arc") is None:
            rows.append({**v, "state": "no draw (gate 0 or no face)"}); continue
        gain = max(0.0, abs(v["yaw"]) - abs(v["yaw_live"])) if v.get("yaw") is not None else 0.0
        bar = round(max(0.50, v["arc_live"] - v["rate"] * gain), 3)
        rows.append({**v, "gain": round(gain, 1), "bar": bar, "clears_bar": v["arc"] >= bar,
                     "yaw_gain_vs_live": None if v.get("yaw") is None else round(abs(v["yaw"]) - abs(v["yaw_live"]), 1),
                     "in_band_30_45": v.get("yaw") is not None and 30 <= abs(v["yaw"]) <= 45})
    out["vehicle"] = rows
    return out


if __name__ == "__main__":
    res = json.load(open(sys.argv[1]))
    veh = [json.loads(l) for l in open(sys.argv[2])] if len(sys.argv) > 2 else []
    print(json.dumps(readout(res, veh), indent=1))
