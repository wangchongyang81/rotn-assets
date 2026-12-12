"""Turn sweep (owner, 08:4x; replaces guard 3's fixed +10 bump). Lab only: nothing is installed.

Per character: one face-34 render per (seed, turn), with the ladder's own placement, sign, prompt and lock, through
anchors.py in lab mode (work/NN/lab/sweep). Gate 0 runs on every render; an image it turns down is deleted by anchors.py
(standing rule) and its sweep row says gate "fail", with no yaw, so it never enters a bracket.
Seeds: the live seed and the live seed + 1000, the ladder's draw 1 and draw 2 seeds (CH10 7010/8010; CH04 7011/8011).
Rows (ladder/sweep.jsonl):
  render   character, seed, turn (signed), yaw, arc (ArcFace), age_est, covered, gate pass/fail
  summary  per character: the bracketing pair per seed, the chosen seed, the interpolated turn (after guards 2 and 7), or
           bistable. Always written, bistable included.
Bracket (owner): at one seed, the two adjacent sweep turns (by |turn|, gate-0 survivors only) whose yaws straddle 33,
yaw read in the turn's own direction (a yaw that went the wrong way counts as negative). The turn where yaw = 33 by linear
interpolation. Both seeds bracket: the live seed's (draw 1's) is used, logged. Only the other: that one, logged. Neither:
bistable, the pose-control route (a three-quarter reference), no more turns. Clamp at 60 (guard 2), floor at 20 (guard 7).
  python turnsweep.py run CH04:42.2,52.2,60 CH10:44.7,47.2,49.7
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pairs as P   # noqa: E402

SHOT = "face-34"
TURN_MIN, TURN_MAX = 20.0, 60.0   # guards 7 and 2
OUT = P.ROOT / "ladder"; OUT.mkdir(parents=True, exist_ok=True)
LOG = OUT / "sweep.jsonl"
PLAN = {"04": [42.2, 52.2, 60.0], "10": [44.7, 47.2, 49.7]}   # owner: the two pose-side sweeps


def sign_for(L):
    return 1.0 if (L["yaw"] >= 0 or abs(L["yaw"]) < 3) else -1.0   # the ladder's sign rule


def seeds_for(L):
    return [L["seed"], L["seed"] + P.REDRAW_SEED_STEP]


def along(turn, yaw):
    """Yaw in the turn's own direction: a head that went the wrong way reads negative."""
    return yaw * (1.0 if turn >= 0 else -1.0)


def bracket_at(points):
    """points: [(turn, yaw)] at one seed, gate-0 survivors with a yaw. The first adjacent pair by |turn| that straddles
    33 and the interpolated |turn| at 33, or None."""
    pts = sorted(((abs(t), along(t, y)) for t, y in points), key=lambda p: p[0])
    for (ta, ya), (tb, yb) in zip(pts, pts[1:]):
        if (ya - P.TARGET) * (yb - P.TARGET) <= 0:
            t = ta if yb == ya else ta + (P.TARGET - ya) * (tb - ta) / (yb - ya)
            return {"pair": [[ta, round(ya, 1)], [tb, round(yb, 1)]], "turn_33": round(t, 2)}
    return None


def summarize(cid, rows, live_seed, sign):
    """The summary row from this character's render rows. Chosen seed: the live seed's bracket if it has one, else the
    other seed's; neither is bistable. The chosen turn is signed and kept in 20..60 (logged)."""
    seeds = sorted({r["seed"] for r in rows}, key=lambda s: (s != live_seed, s))
    per = {}
    for s in seeds:
        pts = [(r["turn"], r["yaw"]) for r in rows if r["seed"] == s and r["gate"] == "pass" and r["yaw"] is not None]
        per[str(s)] = {"points": [[t, y] for t, y in pts], "bracket": bracket_at(pts)}
    out = {"kind": "summary", "character": f"CH{cid}", "anchor": SHOT, "seeds": seeds, "per_seed": per,
           "gate_failed": [[r["seed"], r["turn"]] for r in rows if r["gate"] != "pass"]}
    hit = [s for s in seeds if per[str(s)]["bracket"]]
    if not hit:
        out.update({"bistable": True, "chosen_seed": None, "turn": None, "how": "bistable_no_bracket_at_either_seed",
                    "route": "pose control (three-quarter reference), no more turns"})
        return out
    s = hit[0]; t = per[str(s)]["bracket"]["turn_33"]
    why = ("both_seeds_bracket_live_seed_used" if len(hit) == 2 else
           "bracket_at_live_seed_only" if s == live_seed else "bracket_at_second_seed_only")
    how = "interpolated"
    if t > TURN_MAX:
        t, how = TURN_MAX, how + "_clamped_60"
    if t < TURN_MIN:
        t, how = TURN_MIN, how + "_floored_20"
    out.update({"bistable": False, "chosen_seed": s, "seed_choice": why, "turn_interpolated":
                per[str(s)]["bracket"]["turn_33"], "turn": round(sign * t, 1), "how": how})
    return out


def latest_summary(cid):
    """The ladder's read: this character's last summary row, or None (no sweep: guard 3 has nothing to bracket)."""
    if not LOG.exists():
        return None
    s = [r for r in map(json.loads, LOG.open()) if r.get("kind") == "summary" and r["character"] == f"CH{cid}"]
    return s[-1] if s else None


def sweep(cid, turns, seeds=None):
    c = P.character(cid); L = P.live(c, SHOT); place, _ = P.place_for(cid, L, SHOT)
    cal = P.cal_for(cid)
    if abs(cal[SHOT].get("skeleton_scale", 1.0) - P.S.SCALE) > 1e-4:
        sys.exit(f"FAIL LOUD: CH{cid} {SHOT}: calibration at skeleton scale {cal[SHOT].get('skeleton_scale', 1.0)}, "
                 f"running at {P.S.SCALE:.4f}")
    W, H = P.SIZE[SHOT]; sign = sign_for(L); seeds = seeds or seeds_for(L); rows = []
    for s in seeds:
        for t in turns:
            st = round(sign * abs(t), 1)
            r = P.render(c, SHOT, f"sweep-s{s}-t{abs(t):g}", s, P.S.skeleton(st, place, SHOT, (W, H)))
            row = {"kind": "render", "character": f"CH{cid}", "anchor": SHOT, "seed": s, "turn": st,
                   "gate": "pass" if r is not None else "fail", "yaw": (r or {}).get("yaw"), "arc": (r or {}).get("arc"),
                   "age_est": (r or {}).get("age_est"), "covered": (r or {}).get("covered"),
                   "skeleton_scale": round(P.S.SCALE, 4), "installed": False}
            rows.append(row)
            with LOG.open("a") as f:
                f.write(json.dumps(row) + "\n")
            print("SWEEP", json.dumps(row), flush=True)
    summ = summarize(cid, rows, L["seed"], sign)
    with LOG.open("a") as f:
        f.write(json.dumps(summ) + "\n")
    print("SWEEP SUMMARY", json.dumps(summ), flush=True)
    return summ


def run(*specs):
    P.LAB_ROOT = "lab/sweep"; P.TIMING = OUT / "timing.jsonl"
    plan = ({s.split(":")[0][-2:]: [float(x) for x in s.split(":")[1].split(",")] for s in specs} if specs else PLAN)
    for cid, turns in plan.items():
        sweep(cid, turns)
    print("SWEEP DONE", flush=True)


if __name__ == "__main__":
    {"run": run}[sys.argv[1]](*sys.argv[2:])
