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


def summarize(cid, rows, live_seed, sign, names=None):
    """The summary row from this character's render rows. Chosen seed: the live seed's bracket if it has one, else the
    other seed's; neither is bistable. The chosen turn is signed and kept in 20..60 (logged). The probe passes the draw-2
    seed as the preferred one, with its own names for the choice (names: both, preferred only, other only)."""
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
    nm = names or ("both_seeds_bracket_live_seed_used", "bracket_at_live_seed_only", "bracket_at_second_seed_only")
    why = nm[0] if len(hit) == 2 else nm[1] if s == live_seed else nm[2]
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


def setup(cid):
    c = P.character(cid); L = P.live(c, SHOT); place, _ = P.place_for(cid, L, SHOT)
    cal = P.cal_for(cid)
    if abs(cal[SHOT].get("skeleton_scale", 1.0) - P.S.SCALE) > 1e-4:
        sys.exit(f"FAIL LOUD: CH{cid} {SHOT}: calibration at skeleton scale {cal[SHOT].get('skeleton_scale', 1.0)}, "
                 f"running at {P.S.SCALE:.4f}")
    return c, L, place, sign_for(L)


def renders(cid, turns, seeds, stage="sweep"):
    """One render per (seed, turn), a render row each (logged); no summary. Turns kept to 0.01 deg (the probe's 42.18)."""
    c, L, place, sign = setup(cid); W, H = P.SIZE[SHOT]; rows = []
    for s in seeds:
        for t in turns:
            st = round(sign * abs(t), 2)
            r = P.render(c, SHOT, f"{stage}-s{s}-t{abs(st):g}", s, P.S.skeleton(st, place, SHOT, (W, H)))
            row = {"kind": "render", "stage": stage, "character": f"CH{cid}", "anchor": SHOT, "seed": s, "turn": st,
                   "gate": "pass" if r is not None else "fail", "yaw": (r or {}).get("yaw"), "arc": (r or {}).get("arc"),
                   "age_est": (r or {}).get("age_est"), "covered": (r or {}).get("covered"),
                   "skeleton_scale": round(P.S.SCALE, 4), "installed": False}
            rows.append(row)
            with LOG.open("a") as f:
                f.write(json.dumps(row) + "\n")
            print("SWEEP", json.dumps(row), flush=True)
    return rows


def write_summary(summ):
    with LOG.open("a") as f:
        f.write(json.dumps(summ) + "\n")
    print("SWEEP SUMMARY", json.dumps(summ), flush=True)
    return summ


def sweep(cid, turns, seeds=None):
    c, L, place, sign = setup(cid)
    rows = renders(cid, turns, seeds or seeds_for(L))
    return write_summary(summarize(cid, rows, L["seed"], sign))


PROBE_MAX, PROBE_MIN_YAW, PROBE_STEP = 60.0, 30.0, 6.0
PROBE_FAR = 78.0        # owner (09:5x): a third point at 78 closes the peak-past-60 hole CH13 exposed
TURN_BACK_TOL = 1.0     # deg: a drop from the previous point larger than this is a turn-back (repeat spread was 0.2)


def classify(turns, a):
    """The probe's read (owner, 09:5x). a: along-yaw at turns (the calibration turn, 60, 78), None where unread.
    Owner (11:3x): the bistable flag is retired (16 of 19 flagged, 0 bistable at report); it is "falls_back", a shape fact,
    and the type comes from type_at_report() alone. falls_back when the yaw at 60 or 78 is under 30, or when a point turns
    back from the previous read point (by more than TURN_BACK_TOL). No read at 60 or 78: None. Shape: sign_reversal (a point read the wrong
    way), flat (every read under 15), low_peak_turn_back (turns back, peak under 30), turn_back_after_band (turns back from
    30 or more), slow_under_30 (still rising, under 30 at 60 or 78); and turns (with over_cap_at_calibration_turn when the
    first point is already past 38, and wrong_way_at_calibration_turn when it read the wrong way)."""
    rd = [(t, x) for t, x in zip(turns, a) if x is not None]
    if a[1] is None and a[2] is None:
        return {"falls_back": None, "shape": "unread", "why": "no read at 60 or 78: not typed on no read",
                "under_30": [], "turn_back": []}
    under = [t for t, x in zip(turns[1:], a[1:]) if x is not None and x < PROBE_MIN_YAW]
    back = [[rd[i - 1][0], rd[i][0]] for i in range(1, len(rd)) if rd[i][1] < rd[i - 1][1] - TURN_BACK_TOL]
    vals = [x for _, x in rd]; peak = max(vals)
    out = {"under_30": under, "turn_back": back, "peak": peak}
    if not under and not back:
        flags = [f for f, on in (("over_cap_at_calibration_turn", a[0] is not None and a[0] > 38),
                                 ("wrong_way_at_calibration_turn", a[0] is not None and a[0] < 0)) if on]
        return {**out, "falls_back": False, "shape": "turns", "flags": flags, "why": "turns: 30 or more at 60 and 78, no turn-back"}
    shape = ("sign_reversal" if min(vals) < 0 else "flat" if peak < 15 else
             "low_peak_turn_back" if back and peak < PROBE_MIN_YAW else "turn_back_after_band" if back else "slow_under_30")
    how = (f"probe_under_30_at_{int(under[0])}" if under else "probe_turn_back")
    return {**out, "falls_back": True, "shape": shape, "why": how}


CAP_YAW = 38.0          # the band's top: a first point past it is an over-turner
BAND_LO = 30.0          # the band's floor
CAL_TURN_POD = 42.18    # the calibration turn on the pod (every probe3 tag so far reads t42.18): retype's default


def turn_for_33(points):
    """Owner (10:3x), guard 3: aim between the bracketing turns; the proportional form is a fallback, not the rule.
    points: [(|turn|, along)] at one seed, unread points left out. The origin (0, 0) is the first point, so interpolating
    from it to the first read is the proportional form, used only when that pair is the bracket. Order: (1) the second read
    lower than the first and the pair straddles 33: between those two (an inverted curve, CH19); (2) the first adjacent
    pair by turn that straddles 33: between those two; (3) none: None. Returns (turn, how, pair)."""
    rd = sorted((abs(t), a) for t, a in points if t is not None and a is not None)
    st = lambda p, q: (p[1] - P.TARGET) * (q[1] - P.TARGET) <= 0 and p[1] != q[1]
    at = lambda p, q: round(p[0] + (P.TARGET - p[1]) * (q[0] - p[0]) / (q[1] - p[1]), 2)
    if len(rd) >= 2 and rd[1][1] < rd[0][1] and st(rd[0], rd[1]):
        return at(rd[0], rd[1]), "second_lower_line_through_probe_points", [list(rd[0]), list(rd[1])]
    pts = [(0.0, 0.0)] + rd
    for p, q in zip(pts, pts[1:]):
        if st(p, q):
            how = "proportional_from_probe_turn" if p == (0.0, 0.0) else "line_through_probe_points"
            return at(p, q), how, [list(p), list(q)]
    return None, "no_bracket", None


AGE_CLIMB_CLASS = 9     # years: CH12 +14, CH16 +9, CH22 +13 over the probe's points, all at large turns


def type_at_report(a, info=None, t0=CAL_TURN_POD, age=None):
    """Owner (10:2x, revised 10:3x): typing at report on data already taken (no render), first point first.
    a: along-yaw at (t0, 60, 78). First point in band (30..38): ladder at the calibration turn (CH18, CH21). Over 38: cap,
    over-turner, ladder re-entry at the turn_for_33 estimate (CH16, CH17 lower; CH19 inverted, higher). Under 30 with a read
    pair straddling 33: ladder, re-aim up to the estimate (CH20). Otherwise classify(): turns; frontal when under 30 at every
    read (CH14, CH15); else bistable. Returns {"type", "hold_type", "why", "route", "turn", "turn_how"} and, owner (10:5x):
    "bracket_width" (degrees between the bracketing turns; 42.18 for the origin bracket, which assumes linearity from zero:
    the draw's own yaw gives a true bracket if it lands out of band), "age_climb" (the probe's largest age minus its age at
    the first point, with "age_climb_class" at 9 or more), and for cap "age_read_required" (the age read at the re-aimed
    turn) and "age_pass_first" (re-entry past the calibration turn, where the age is unmeasured: CH19, CH10, CH22; CH16 and
    CH17 re-enter inside it and are exempt)."""
    info = info if info is not None else classify([t0, PROBE_MAX, PROBE_FAR], a)
    turn, how, pair = turn_for_33(list(zip([t0, PROBE_MAX, PROBE_FAR], a)))
    ages = [x for x in (age or []) if x is not None]
    climb = (max(ages) - age[0]) if ages and age[0] is not None else None
    def out(ty, ht, why, route, t=turn, h=how, pr=pair):
        r = {"type": ty, "hold_type": ht, "why": why, "route": route, "turn": t, "turn_how": h,
             "bracket_width": round(pr[1][0] - pr[0][0], 2) if pr else None, "age_climb": climb,
             "age_climb_class": climb is not None and climb >= AGE_CLIMB_CLASS}
        if ty == "cap":
            r.update({"age_read_required": True, "age_pass_first": t is not None and t > t0})
        return r
    a0 = a[0]
    if a0 is not None and BAND_LO <= a0 <= CAP_YAW:
        return out("ladder", None, f"probe_in_band_first_point_{a0:g}", "ladder at the calibration turn", t0, "first_point_in_band", None)
    if a0 is not None and a0 > CAP_YAW:
        return out("cap", "hold:cap", f"probe_over_cap_first_point_{a0:g}", "ladder re-entry at the estimated turn")
    if a0 is not None and turn is not None and how != "proportional_from_probe_turn":
        return out("ladder", None, f"probe_reaim_up_from_{a0:g}", "ladder, re-aim up to the estimated turn")
    if info["falls_back"] is None:
        return out(None, None, info["why"], None)
    if not info["falls_back"]:
        return out("turns", None, info["why"], "ladder")
    rd = [x for x in a if x is not None]
    if rd and max(rd) < BAND_LO:
        return out("frontal", "hold:frontal", f"probe_frontal_peak_{max(rd):g}", "pose control (three-quarter reference)")
    return out("bistable", "hold:bistable", info["why"], "pose control (three-quarter reference)")


def retype(*paths):
    """python turnsweep.py retype FILE...: type_at_report() over records already taken. FILE lines are either probe3
    summaries (sweep.jsonl) or the run log's 'PROBE {json}' lines; the last record per character wins. Prints one JSON
    line per character; writes nothing."""
    last = {}
    for p in paths:
        for ln in open(p, encoding="utf-8", errors="replace"):
            ln = ln.strip()
            if ln.startswith("PROBE {"):
                r = json.loads(ln[6:]); last[r["character"]] = (r["along"], r, CAL_TURN_POD, r.get("age"))
            elif ln.startswith("{"):
                r = json.loads(ln)
                if r.get("kind") == "summary" and r.get("stage") == "probe3":
                    last[r["character"]] = (r["probe"]["along"], r, abs(r["probe"]["turns"][0]), r["probe"].get("age"))
    for ch, (a, r, t0, age) in last.items():
        t = type_at_report(a, t0=t0, age=age)
        print(json.dumps({"character": ch, "along": a, "falls_back": r.get("falls_back", r.get("bistable")),
                          "shape": r.get("shape", r.get("sub_shape")),
                          "age": age, **t}), flush=True)


def sweep_turns(t0, a0, a60):
    """The full sweep's three turns at the draw-2 seed, centred on the probe's estimate of the turn at 33 (turn_for_33:
    between the bracketing points, the origin included; the second point lower than the first and straddling 33: between
    those two). No bracket: proportional from the first point, as the fallback. 6 deg either side, kept in 20..60. The
    first point unread, or no bracket with the first point at or under 0: 30, the probe's turn and 60."""
    if a0 is None:
        return [30.0, t0, PROBE_MAX], "probe_turn_unread_fixed_30_t_60"
    c, how, _ = turn_for_33([(t0, a0), (PROBE_MAX, a60)])
    if c is None:
        if a0 <= 0:
            return [30.0, t0, PROBE_MAX], "probe_turn_unread_fixed_30_t_60"
        c, how = t0 * P.TARGET / a0, "proportional_fallback_no_bracket"
    c = min(max(c, TURN_MIN + PROBE_STEP), PROBE_MAX - PROBE_STEP)
    return [round(c - PROBE_STEP, 2), round(c, 2), round(c + PROBE_STEP, 2)], how


def probe_renders(cid, t_cal, stage):
    """The three probe points at the live seed: the calibration turn, 60 and 78. Returns (rows, turns, along, info)."""
    c, L, place, sign = setup(cid); live = L["seed"]
    turns = [round(abs(t_cal), 2), PROBE_MAX, PROBE_FAR]
    pr = renders(cid, turns, [live], stage)
    at = {round(abs(r["turn"]), 2): r for r in pr}
    a = [None if at[t]["yaw"] is None else round(along(at[t]["turn"], at[t]["yaw"]), 1) for t in turns]
    info = {"seed": live, "turns": turns, "along": a, "gate": [at[t]["gate"] for t in turns],
            "age": [at[t]["age_est"] for t in turns], "arc": [at[t]["arc"] for t in turns]}
    info.update(classify(turns, a))
    return pr, turns, a, info, L, sign


def probe(cid, t_cal):
    """Owner (09:2x; third point 09:5x): sweep-before-draw-1, CH12 on. Three renders at the live seed: the calibration turn
    (42.18), 60 and 78. Bistable by classify(): the pose-control route, no ladder draw. Otherwise (or with no read at 60
    and 78) a full sweep (three turns) at the other seed, the draw-2 seed; the bracket there is preferred, the probe seed's
    is the fallback (logged: bracket_at_probe_seed_only); neither: bistable. The summary (stage "probe") carries the
    probe's reads; the ladder aims draw 2 at its turn and skips draw 1."""
    pr, turns, a, info, L, sign = probe_renders(cid, t_cal, "probe")
    live = L["seed"]; other = live + P.REDRAW_SEED_STEP; t0 = turns[0]
    base = {"kind": "summary", "stage": "probe", "character": f"CH{cid}", "anchor": SHOT, "probe": info}
    if info["falls_back"]:   # the retired probe path (PROBE_FROM 99): kept for the record and its self-test
        return write_summary({**base, "seeds": [live], "per_seed": {str(live): {"points": [[r["turn"], r["yaw"]] for r in pr
                                                                                       if r["yaw"] is not None]}},
                              "bistable": True, "chosen_seed": None, "turn": None, "sweep_turns": None,
                              "how": info["why"], "route": "pose control (three-quarter reference), no more turns"})
    if info["falls_back"] is None:
        info["note"] = "no read at 60 or 78 (gate 0 or no face): not typed on no read; full sweep"
    turns_sw, how = sweep_turns(t0, a[0], a[1])
    sw = renders(cid, turns_sw, [other], "sweep")
    summ = summarize(cid, pr + sw, other, sign, ("both_seeds_bracket_draw2_seed_used", "bracket_at_draw2_seed_only",
                                                 "bracket_at_probe_seed_only"))
    return write_summary({**summ, **base, "sweep_turns": turns_sw, "sweep_centre": how})


def probe_only(cid):
    """Owner (09:5x): the diagnostic probe of the remaining cast. Three renders at the live seed, no sweep, no draw, no
    control, no row in the cast file. The summary (stage "probe3") carries the shape and the type at report."""
    cal = P.cal_for(cid); c, L, place, sign = setup(cid)
    t = P.turn_for(cal, SHOT, sign * P.TARGET)
    pr, turns, a, info, L, sign = probe_renders(cid, t, "probe3")
    rep = type_at_report(a, info, abs(turns[0]), info.get("age"))
    return write_summary({"kind": "summary", "stage": "probe3", "character": f"CH{cid}", "anchor": SHOT, "probe": info,
                          "shape": info["shape"], "falls_back": info["falls_back"], "how": info["why"],
                          "type": rep["type"], "route": rep["route"], "at_report": rep, "installed": False})


def probe_run(*cids):
    """python turnsweep.py probe CH14 CH15 ...: probe_only per character, in order. ROTN_PROBE_UNTIL=HH:MM (UTC): no
    character starts at or after it (a planned stop, exit 8)."""
    import datetime, os
    P.LAB_ROOT = "lab/sweep"; P.TIMING = OUT / "timing.jsonl"
    until = os.environ.get("ROTN_PROBE_UNTIL")
    for i, cc in enumerate(cids):
        if until and datetime.datetime.now(datetime.timezone.utc).strftime("%H:%M") >= until:
            print(f"PLANNED STOP: {until} reached before {cc}; probed {i} of {len(cids)}", flush=True); sys.exit(8)
        s = probe_only(cc[-2:])
        print("PROBE", json.dumps({"character": s["character"], "type": s["type"], "shape": s["shape"],
                                   "falls_back": s["falls_back"], "how": s["how"], "along": s["probe"]["along"], "age": s["probe"]["age"],
                                   "arc": s["probe"]["arc"], "gate": s["probe"]["gate"]}), flush=True)
    print(f"PROBE DONE {len(cids)}", flush=True)


DOWN_TURN = 30.0   # owner (11:3x): a down-probe for the near-miss frontal anchors; their peak is at or below 42.18


def down_run(*cids):
    """python turnsweep.py down CH24 CH13 CH15 CH25: one render each at 30 deg at the live seed (stage "down30"), lab only,
    no draw, no control, nothing in the cast file. Owner (11:3x): the frontal class peaks at or near the first point, so the
    true peak is at or below 42.18 and unmeasured. In band at 30: recoverable, ladder at 30. Under 30: pose control. Over 38:
    cap at 30 (the curve peaks between 30 and 42.18). Unread (gate 0 or no face): not typed. ROTN_PROBE_UNTIL as probe."""
    import datetime, os
    P.LAB_ROOT = "lab/sweep"; P.TIMING = OUT / "timing.jsonl"
    until = os.environ.get("ROTN_PROBE_UNTIL")
    for i, cc in enumerate(cids):
        if until and datetime.datetime.now(datetime.timezone.utc).strftime("%H:%M") >= until:
            print(f"PLANNED STOP: {until} reached before {cc}; down-probed {i} of {len(cids)}", flush=True); sys.exit(8)
        cid = cc[-2:]; c, L, place, sign = setup(cid)
        r = renders(cid, [DOWN_TURN], [L["seed"]], "down30")[0]
        a = None if r["yaw"] is None else round(along(r["turn"], r["yaw"]), 1)
        ty = (None if a is None else "recoverable" if BAND_LO <= a <= CAP_YAW else "cap_at_30" if a > CAP_YAW
              else "pose_control")
        route = {"recoverable": "ladder at 30", "cap_at_30": "ladder, aim between 30 and the first point",
                 "pose_control": "pose control (three-quarter reference)", None: None}[ty]
        s = write_summary({"kind": "summary", "stage": "down30", "character": f"CH{cid}", "anchor": SHOT, "seed": L["seed"],
                           "turn": r["turn"], "along": a, "gate": r["gate"], "age": r["age_est"], "arc": r["arc"],
                           "type": ty, "route": route, "installed": False})
        print("DOWN", json.dumps({k: s[k] for k in ("character", "turn", "along", "gate", "age", "arc", "type", "route")}),
              flush=True)
    print(f"DOWN DONE {len(cids)}", flush=True)


def run(*specs):
    P.LAB_ROOT = "lab/sweep"; P.TIMING = OUT / "timing.jsonl"
    plan = ({s.split(":")[0][-2:]: [float(x) for x in s.split(":")[1].split(",")] for s in specs} if specs else PLAN)
    for cid, turns in plan.items():
        sweep(cid, turns)
    print("SWEEP DONE", flush=True)


if __name__ == "__main__":
    {"run": run, "probe": probe_run, "retype": retype, "down": down_run}[sys.argv[1]](*sys.argv[2:])
