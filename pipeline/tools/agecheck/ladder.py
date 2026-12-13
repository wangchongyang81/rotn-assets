"""The face ladder (handoff/PLAN-clothed.md step 5; owner rulings after run 8). Lab only: nothing is installed.

Anchors: every face-34 anchor under 30 deg at the yaw inventory, CH02 out (closed, a method test): 32 anchors, CH00 to CH33
without CH02 and CH28 (whose face-34 already reads 37.8). An anchor whose row is already in the cast held-count file is
skipped (CH09: held_skipped for her rebuild; and any anchor of an earlier ladder run, so a rerun resumes).

Per anchor, through anchors.py in lab mode (work/NN/lab/ladder), with the shot's own prompt and lock:
  draw 1     skeleton turned to the target, 33 deg (signed with the live yaw; CH00's face calibration, as the pairs)
  draw 2     (owner, 07:50; supersedes "the retry is a reseed, not a yaw effect") when draw 1 is outside the 30-38 band,
             a re-aim at the live seed + 1000: a swept character (turnsweep.py) aims at the sweep's bracket, the turn where
             yaw = 33 between the two adjacent swept turns that straddle it at one seed (the live seed's when both do),
             or is held bistable with no bracket (pose-control route, no more turns); an unswept one aims turn x 33 /
             |yaw of draw 1|, or is held bistable when that yaw is under 15 (08:4x: guard 3's fixed +10 is gone). Capped
             at 60, floored at 20. When draw 1 is in band but under the predicted bar (the live anchor standing in for the control),
             or gate 0 kept nothing, or the seed test: a plain reseed at the same turn. Draw 2 still outside the band: held
             on the turn, no second correction. (Before 07:50: always a reseed at the same turn; the first three anchors.)
  probe      (owner, 09:2x; CH12 on, PROBE_FROM) replaces draw 1: turnsweep.probe renders the live seed at the calibration
             turn (42.18) and 60. Yaw at 60, in the turn's direction, under 30: bistable, pose-control route, no draw and no
             control (the row says no_draw). Otherwise a full sweep (three turns, centred on the probe's estimate) at the
             live seed + 1000; draw 2 is aimed at the bracket there (the probe seed's as fallback; neither: bistable, no draw).
             Draw 1 is skipped. Draw 2 turned down by gate 0 or unread: a reseed at the same turn, seed + 2000. The
             mean-of-three anchors draw three at the bracket turn (seeds + 0, 1000, 2000). Draw 2 out of band: held on the
             turn, no second correction.
  used draw  the best in-band draw (higher ArcFace); with none in band, the draw nearest the band. All draws recorded,
             with their turn and how it was aimed, and the selection effect.
  control    skeleton frontal at the used draw's seed, framed to it (two tries, the second rescaled), then the low-yaw
             fallback (12 deg); the frame match and size test are the pairs'. No framed control: held_skipped, queued.
  The control is frontal by definition: it takes the used draw's seed and framing; the row records the used draw's turn.
Bar (repose_check.py rule "control"): max(0.55, control - 0.0032 x gain), gain = |yaw| - |control yaw|; CH09, CH14, CH27
take "control_exception" (0.50 in place of 0.55). States: kept (yaw 30-38, arc over the bar, gate 0, coverage 0.45), held
(in band and under the bar or coverage; or no draw in band after the correction, over 38 or under 30), held_skipped
(no row to score). Frontal is no longer written (it was CH01's state before 07:50).
Each row goes to the cast held-count file and repose_check.py runs after every anchor: the 11th held stops the run (exit 3).
Age: gate 0 runs on every render (anchors.py), unchanged. The 28-target read is recorded and flagged, not gated (owner:
the skeleton is not age-neutral, until an age calibration exists); kept anchors need an age pass before any install.
Third draw (owner, 07:4x after the seed test; CH01 closed frontal): the four anchors with under 0.04 of room, CH07,
CH08, CH22 and CH33, always render three draws (live seed, + 1000, + 2000) and are judged on the mean of the in-band
draws (out-of-band draws are logged, not averaged in). Draw 2 re-aims as above; draw 3 re-aims, same guards, from
whichever draw landed nearest the band (at that draw's turn when it is in band). The used draw (best in band) still gives the yaw and frames the control; the row's arc
is the mean (arc_best is the used draw's). An in-band third draw more than 0.05 from the mean of the in-band first two: draw-unstable,
held whatever the mean. A best-of-two over the bar whose mean of three is under it: held. CH07 is a predicted hold.
Yaw diagnostic (owner): every anchor logs its draws' yaw against the pair's yaw for the same anchor where a new-scale
pair exists (pairs/pairs.jsonl), read at the ladder's own turn (the pair's draws interpolated, or extrapolated from two
turns; one turn only counts within 0.5 deg). If two of the first three anchors this process renders read more than 3 deg
under the pair: stop, exit 10 (the ladder under-turns; the rate is re-derived before more anchors run). The miss from
the 33 target is logged for every anchor. Hold types (owner, 07:57), on every hold row: hold:cap (over 38),
hold:frontal (under 30 after the correction), hold:likeness (coverage under 0.45, in band or under the 30 floor; owner,
after phase 7), hold:identity (in band, under the bar, or the mean of three under it), hold:draw-unstable, and
hold:skipped (held_skipped). hold:likeness is not hold:identity: it does not count toward a phase's 3-identity stop. A
likeness row under the floor still reads frontal to the tripwires (reads_frontal), so typing it likeness hides no
under-turn. All count toward the 8; the stop at 8 breaks down by
type. Tripwire: 3 hold:frontal in the first five anchors from CH04 (the re-aim restart): stop, exit 11, report and wait.
Guard 7: a re-aimed turn under 20 is floored at 20. Guard 8: draw 1's yaw unreadable: a reseed at the same turn,
logged unreadable, no re-aim. Rows log every draw's turn and aim, and the re-aimed turn. Inert from 07:50 (owner): no new-scale pair remains for any anchor still to
run; kept in code for the record. At 8 held in the cast file (of the 10 allowed): stop, exit 9, report and wait.
Outputs: /workspace/rotn/ladder (ladder.jsonl, timing.jsonl, seed_test.json); rows into the cast file given.
  python ladder.py run <rows.jsonl>      ROTN_LADDER_LIMIT=N renders at most N anchors (a planned stop, exit 8)
"""
import datetime, json, os, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pairs as P   # noqa: E402  render, live, placement, calibration, framing and size checks: the pairs' own code
import turnsweep as TS   # noqa: E402  the turn sweep: guard 3's bracket

SHOT = "face-34"
ANCHORS = ["00", "01", "03"] + [f"{n:02d}" for n in range(4, 34) if n != 28]   # 32: CH02 out, CH28 already turned
EXCEPTION = {"09", "14", "27"}
RATE_PER_DEG = P.CAST_RATE_PER_10 / 10
SEED_TEST_N = 3            # owner: the first three anchors test whether a reseed varies identity
SEED_TEST_EPS = 0.005      # re-draws recovering under this mean one draw (recorded)
AGE_TARGET = 28
THIRD = {"07", "08", "22", "33"}   # owner: under 0.04 of room; judged on the mean of three draws
PREDICTED_HOLD = {"07": "predicted hold: 0.004 of room against the 0.55 floor, under the 0.038 seed swing"}
THIRD_SEED_STEP = 2000
UNSTABLE = 0.05            # a third draw this far from the mean of the first two: draw-unstable, held
HOLD_REPORT = 10           # held rows in the cast file at which the ladder stops to report (exit 9). 8 until run 4; the
                           # owner (09:2x) resumed at 8 with two holds of room before the 11th: the stop moves to 10
PROBE_FROM = 12            # owner (09:2x): sweep-before-draw-1 from CH12 on (turnsweep.probe); draw 1 skipped
REAIM_MIN_YAW, REAIM_MAX, REAIM_MIN = 15.0, 60.0, 20.0   # owner: re-aim guards (turn in 20..60); the +10 bump is gone (08:4x)
POSE_ROUTE = "pose control (three-quarter reference), no more turns"
REENTER = ["03"]   # owner (09:0x): swept with a bracket, re-entered first; her new row replaces her old one in the count
RETYPE = ["04", "10"]   # owner (09:0x): swept bistable; out of the ladder, not re-rendered: a row retypes the old hold
                        # hold:bistable on the pose-control route (it replaces the old row; the count does not change)
# the frontal tripwire reads the first five anchors this process renders (on the 08:4x restart: CH03, CH04, CH10, CH11, CH12)
# on the 09:2x resume the window's last three slots: CH12, CH13, CH14 (CH03 and CH11 rendered in run 4)
PHASE_IDENTITY_STOP = 3     # owner (phase count): a phase stops at its 3rd hold:identity row (hold:likeness excluded)
TRIP_N, TRIP_FRONTAL = 3, 3   # 3 hold:frontal in those: report and wait (exit 11), before the hold stop
# Owner (11:3x), ladder phase 6: no rebuild; the ladder takes the 15 the probe typed ladder or cap, in this order, at the
# turns of probe-retype-final.jsonl (turn_for_33). Draw 1 skipped; draw 2 at the live seed + 1000 at the planned turn (a
# reseed at + 2000 when gate 0 kept nothing or no yaw read); CH01 and CH22 draw three (seeds + 0, 1000, 2000). A frontal
# control each. Out of band: held on the turn, no second correction; the draw's own yaw and the plan's bracket give the
# next aim, logged. Entries: (character, |turn|, kind, bracket [[turn, along], ...] or None, bracket width or None).
PHASE6 = [("18", 42.18, "in_band", None, None), ("21", 42.18, "in_band", None, None),
          ("27", 42.18, "in_band", None, None), ("30", 42.18, "in_band", None, None),
          ("20", 45.4, "reaim_up", [[42.18, 29.2], [60.0, 50.2]], 17.82),
          ("23", 50.68, "reaim_up", [[42.18, 29.9], [60.0, 36.4]], 17.82),
          ("01", 51.96, "reaim_up", [[42.18, 27.4], [60.0, 37.6]], 17.82),
          ("16", 31.64, "cap", [[0.0, 0.0], [42.18, 44.0]], 42.18), ("17", 32.91, "cap", [[0.0, 0.0], [42.18, 42.3]], 42.18),
          ("26", 36.53, "cap", [[0.0, 0.0], [42.18, 38.1]], 42.18), ("31", 33.95, "cap", [[0.0, 0.0], [42.18, 41.0]], 42.18),
          ("32", 29.74, "cap", [[0.0, 0.0], [42.18, 46.8]], 42.18),
          ("19", 44.69, "cap", [[42.18, 40.1], [60.0, -10.3]], 17.82), ("22", 50.11, "cap", [[42.18, 44.8], [60.0, 18.3]], 17.82),
          ("10", 44.12, "cap", [[42.18, -3.3], [44.7, 43.8]], 2.52)]
THIRD6 = {"01", "22"}           # owner: the two tight (the widest re-aim, and an inverted cap with an age climb)
AGE_FIRST = {"19", "10", "22"}  # cap re-entry past 42.18, where age is unmeasured: the age read at this turn, age pass first
# Owner (12:5x), phase 6 rerun: resume at CH20 in PHASE6 order, then re-aim three held at the end, at the next aims of
# their phase-6 draws, at the same seed (live + 1000) so the aim is read off that seed's own line. Each new row replaces
# its phase-6 row. CH30 is proportional off one point, clamped at 60. Entries as PHASE6.
PHASE6_REAIM = [("18", 36.53, "reaim_cap", [[0.0, 0.0], [42.18, 38.1]], 42.18),
                ("30", 60.0, "reaim_frontal", [[42.18, 21.5]], None),
                ("21", 34.71, "reaim_cap", [[0.0, 0.0], [42.18, 40.1]], 42.18)]
REAIM6_NOTE = {"18": "phase-6 draw 38.1 at 42.18 (seed + 1000), 0.1 over the cap; next aim 36.53 off the origin bracket",
               "30": "phase-6 draw 21.5 at 42.18 (seed + 1000); proportional 42.18 x 33 / 21.5 = 64.74, clamped to 60 "
                     "(owner 12:5x)",
               "21": "phase-6 draw 40.1 at 42.18 (seed + 1000); next aim 34.71 off the origin bracket"}
PHASE_TRIP_N = 5             # owner (12:5x): the tripwire reads the first five anchors the rerun renders
# Owner (14:1x), phase 7: re-aim six held rows at the next aims their phase-6 draws logged (rows-after-phase6b.jsonl), in
# this order, CH22 last. Same seed as that draw (live + 1000); CH22 draws three (+ 0, 1000, 2000), judged on the mean. A
# frontal control each. Its own phase count (stop at the 3rd hold:identity); tripwire on the first five. CH01 and CH26
# do not run (owner: each needs a route). Entries as PHASE6; the bracket is the pair the next aim was read off.
PHASE7 = [("16", 25.91, "reaim_cap", [[0.0, 0.0], [31.64, 40.3]], 31.64),
          ("31", 36.45, "reaim_frontal", [[33.95, 29.5], [42.18, 41.0]], 8.23),
          ("19", 42.61, "reaim_frontal", [[42.18, 40.1], [44.69, -1.0]], 2.51),
          ("10", 43.62, "reaim_cap", [[42.18, -3.3], [44.12, 45.5]], 1.94),
          ("21", 37.08, "reaim_frontal", [[34.71, 29.7], [42.18, 40.1]], 7.47),
          ("22", 44.27, "reaim_cap", [[42.18, 44.8], [50.11, 0.1]], 7.93)]
REAIM7_NOTE = {"16": "phase-6 draw 40.3 at 31.64 (seed + 1000); next aim 25.91 proportional off the origin",
               "31": "phase-6 draw 29.5 at 33.95 (seed + 1000); next aim 36.45 off the 33.95-42.18 line",
               "19": "phase-6 draw 1.0 at 44.69 (seed + 1000); next aim 42.61 off the lower line, 2.51 wide",
               "10": "phase-6 draw 45.5 at 44.12 (seed + 1000); next aim 43.62 off the 42.18-44.12 line, 1.94 wide",
               "21": "re-aim draw 29.7 at 34.71 (seed + 1000); next aim 37.08 off the 34.71-42.18 line",
               "22": "phase-6 mean of three 38.2 at 50.11; next aim 44.27 off the lower line, 7.93 wide; three draws again"}
PLAN_NOTE = {"26": "first point 38.1, 0.1 over the cap, inside the 4.1-8.1 seed noise; run as cap (owner 11:3x)",
             "16": "origin bracket 42.18 wide (linear from zero); this draw is its first real test",
             "17": "origin bracket 42.18 wide (linear from zero); this draw is its first real test",
             "10": "narrow window: -3.3 at 42.18 (+3.3 the wrong way) to 43.8 at 44.7"}
DIAG_DEG, DIAG_N, DIAG_STOP = 3.0, 3, 2   # ladder yaw under the pair's by over 3 deg on 2 of the first 3: exit 10
OUT = P.ROOT / "ladder"; OUT.mkdir(parents=True, exist_ok=True)
LOG = OUT / "ladder.jsonl"
LIMIT = int(os.environ.get("ROTN_LADDER_LIMIT", "0") or 0)
UNTIL = os.environ.get("ROTN_LADDER_UNTIL")   # "HH:MM" UTC: no anchor starts at or after it (a planned stop, exit 8)


def control_for(c, shot, sign, place, rp, seed):
    """The pairs' control: frontal framed to the used draw (two tries, the second rescaled), then the low-yaw fallback."""
    W, H = P.SIZE[shot]; ctl, matched = [], None
    for kind, ang in (("frontal", 0.0), ("lowyaw", P.turn_for(P.cal_for("00"), shot, sign * P.LOW[shot]))):
        pl = place
        for k in (1, 2):
            r = P.render(c, shot, f"{kind}-{k}", seed, P.S.skeleton(ang, pl, shot, (W, H)))
            ok, ratio, dy = (P.framed(rp["box"], r["box"], H) if r is not None and r.get("box") else (False, None, None))
            ctl.append({"kind": kind, "turn": round(ang, 1), "place": [round(v, 1) for v in pl], "row": r, "framed": ok,
                        "height_ratio": ratio, "dy": dy})
            if ok:
                return ctl, ctl[-1]
            if r is not None and r.get("box"):
                cx, cy, unit = pl; rb, cb = rp["box"], r["box"]
                unit *= (rb[3] - rb[1]) / (cb[3] - cb[1]); cy += (rb[1] + rb[3]) / 2 - (cb[1] + cb[3]) / 2
                pl = (cx, cy, unit)
    return ctl, matched


def band_dist(yaw):
    y = abs(yaw)
    return 0.0 if P.BAND[0] <= y <= P.BAND[1] else min(abs(y - P.BAND[0]), abs(y - P.BAND[1]))


def reaim(turn, yaw, origin="from_draw_1"):
    """Proportional re-aim (owner, 07:50): turn x 33 / |yaw|, assuming linearity through the origin; a one-step correction
    bounds the error. Capped at 60 (guard 2), floored at 20 (guard 7). The sign of the turn is kept. Returns the turn and how
    it was found (logged)."""
    sign = 1.0 if turn >= 0 else -1.0
    nt, how = abs(turn) * P.TARGET / abs(yaw), "proportional"
    if nt > REAIM_MAX:
        nt, how = REAIM_MAX, how + "_clamped_60"
    if nt < REAIM_MIN:   # owner, guard 7: a draw 1 far past the band on a high-rate character
        nt, how = REAIM_MIN, how + "_floored_20"
    return sign * nt, f"reaim_{how}_{origin}"


def aim_next(cid, turn, yaw, origin="from_draw_1"):
    """The re-aim for a draw outside the band (owner, 08:4x: guard 3 replaced). A swept character aims at the sweep's
    bracket (the two adjacent swept turns whose yaws straddle 33 at one seed, interpolated; clamp 60, floor 20, in the
    summary). A sweep with no bracket at either seed: bistable, no further draw. No sweep: the proportional re-aim, unless
    the yaw in the turn's direction is under 15, where it is unreliable: bistable (no sweep to bracket), no further draw.
    Returns (turn or None, aim, sweep summary or None)."""
    sw = TS.latest_summary(cid)
    if sw is not None:
        if sw["bistable"]:
            return None, "bistable_no_bracket", sw
        return sw["turn"], f"reaim_sweep_{sw['how']}_seed_{sw['chosen_seed']}_{sw['seed_choice']}", sw
    if TS.along(turn, yaw) < REAIM_MIN_YAW:
        return None, "bistable_under_15_no_sweep", None
    t, aim = reaim(turn, yaw, origin)
    return t, aim, None


def hold_type(row):
    """Owner (07:57): every hold row is typed; all count toward the 8 and the report at 8 breaks down by type. Rows written
    before the typing (CH03) are typed from their yaw. held_skipped keeps its own type (no row to score)."""
    if row.get("hold_type"):
        return row["hold_type"]
    if row["state"] == "held_skipped":
        return "hold:skipped"
    if row["state"] != "held":
        return None
    y = abs(row.get("yaw") or 0.0)
    if str(row.get("hold_reason") or "").startswith("bistable"):
        return "hold:bistable"
    if y > P.BAND[1]:
        return "hold:cap"
    low_cov = row.get("covered") is not None and row["covered"] < P.COVERED
    if y < P.BAND[0]:   # owner (after phase 7): under the floor with coverage under 0.45 is likeness, as in band
        return "hold:likeness" if low_cov else "hold:frontal"
    if row.get("hold_reason") == "draw_unstable":
        return "hold:draw-unstable"
    if low_cov:   # owner (after phase 7): in band, coverage under 0.45; not counted toward the 3-identity stop
        return "hold:likeness"
    return "hold:identity"


def reads_frontal(row):
    """For the tripwires: a hold under the 30 floor, whether typed hold:frontal or hold:likeness (coverage under 0.45)."""
    t = hold_type(row)
    return t == "hold:frontal" or (t == "hold:likeness" and row.get("yaw") is not None and abs(row["yaw"]) < P.BAND[0])


def hold_breakdown(rows):
    out = {}
    for r in rows:
        t = hold_type(r)
        if t:
            out.setdefault(t, []).append(r["character"])
    return out


def pair_yaw_at(cid, turn):
    """The new-scale pair's yaw for this face anchor at the ladder's turn: the pair's draws (turn, yaw) interpolated, or
    extrapolated from two turns; one turn only within 0.5 deg. None when no such pair exists."""
    if not P.LOG.exists():
        return None
    pts = {}
    for l in P.LOG.open():
        r = json.loads(l)
        if r.get("character") != f"CH{cid}" or r.get("anchor") != SHOT or abs(r.get("skeleton_scale", 1.0) - P.S.SCALE) > 1e-4:
            continue
        for d in r.get("reposed") or []:
            if d.get("row") and d["row"].get("yaw") is not None:
                pts[round(d["turn"], 1)] = d["row"]["yaw"]
    if not pts:
        return None
    ts = sorted(pts, key=lambda x: abs(x - turn))
    out = {"pair_draws": [[t, pts[t]] for t in sorted(pts)]}
    if len(ts) == 1:
        out["pair_yaw"] = pts[ts[0]] if abs(ts[0] - turn) <= 0.5 else None
        out["how"] = "same turn" if out["pair_yaw"] is not None else "one pair turn, not at the ladder's turn"
        return out
    t0, t1 = ts[0], ts[1]
    out["pair_yaw"] = round(pts[t0] + (pts[t1] - pts[t0]) * (turn - t0) / (t1 - t0), 1)
    out["how"] = "interpolated" if min(t0, t1) <= turn <= max(t0, t1) else "extrapolated"
    return out


def yaw_diag(cid, turn, draws):
    ys = [abs(d["row"]["yaw"]) for d in draws if d["row"] and d["row"].get("yaw") is not None]
    out = {"ladder_yaws": [d["row"]["yaw"] if d["row"] else None for d in draws], "turn": round(turn, 1)}
    if ys:
        out["ladder_mean_abs"] = round(sum(ys) / len(ys), 1); out["miss_from_target"] = round(out["ladder_mean_abs"] - P.TARGET, 1)
    py = pair_yaw_at(cid, turn) or {}
    out.update(py)
    if ys and py.get("pair_yaw") is not None:
        out["ladder_minus_pair"] = round(out["ladder_mean_abs"] - abs(py["pair_yaw"]), 1)
        out["under_pair"] = out["ladder_minus_pair"] < -DIAG_DEG
    return out


def anchor(cid, forced, plan=None, reaim=False, phase="ladder6"):
    c = P.character(cid); shot = SHOT; L = P.live(c, shot); place, rc = P.place_for(cid, L, shot)
    cal = P.cal_for(cid)
    if abs(cal[shot].get("skeleton_scale", 1.0) - P.S.SCALE) > 1e-4:
        sys.exit(f"FAIL LOUD: CH{cid} {shot}: calibration at skeleton scale {cal[shot].get('skeleton_scale', 1.0)}, "
                 f"running at {P.S.SCALE:.4f}")
    W, H = P.SIZE[shot]; sign = 1.0 if (L["yaw"] >= 0 or abs(L["yaw"]) < 3) else -1.0
    rule = "control_exception" if cid in EXCEPTION else "control"; floor = 0.50 if cid in EXCEPTION else P.FLOOR
    t = P.turn_for(cal, shot, sign * P.TARGET) if plan is None else sign * plan[1]
    rec = {"character": f"CH{cid}", "anchor": shot, "live": L, "sign": sign, "recrop": rc, "rule": rule,
           "target": P.TARGET, "band": list(P.BAND), "turn": round(t, 1), "skeleton_scale": round(P.S.SCALE, 4),
           "rate_per_deg": RATE_PER_DEG, "seed_test": forced}
    planned = plan is not None
    third = (cid in THIRD6) if planned else (cid in THIRD)
    draws, retry, bistable, sweep_used = [], "not_needed", None, None

    def draw(k, sd, turn, aim):
        r = P.render(c, shot, f"draw-{k}", sd, P.S.skeleton(turn, place, shot, (W, H)))
        inb = r is not None and r.get("yaw") is not None and P.BAND[0] <= abs(r["yaw"]) <= P.BAND[1]
        pred = round(max(floor, L["arc"] - RATE_PER_DEG * max(0.0, abs(r["yaw"]) - abs(L["yaw"]))), 3) if inb else None
        draws.append({"draw": k, "seed": sd, "turn": round(turn, 1), "aim": aim, "row": r, "in_band": inb,
                      "predicted_bar": pred})
        return r, inb, pred

    probe_on = int(cid) >= PROBE_FROM and not planned
    if planned:   # owner (11:3x): draw 1 skipped, draw 2 at the planned turn; the tight two draw three there
        aim = f"plan_{plan[2]}_" + ("first_point_in_band" if plan[3] is None else "extrapolated_clamped" if plan[4] is None
                                    else f"bracket_{plan[4]:g}_wide"); retry = "plan"
        rec["plan"] = {"kind": plan[2], "turn": plan[1], "bracket": plan[3], "bracket_width": plan[4]}
        if third:
            for k, step in ((1, 0), (2, P.REDRAW_SEED_STEP), (3, THIRD_SEED_STEP)):
                draw(k, L["seed"] + step, t, aim)
        else:
            r2, _, _ = draw(2, L["seed"] + P.REDRAW_SEED_STEP, t, aim)
            if r2 is None or r2.get("yaw") is None:   # gate 0 kept nothing, or no yaw read: a reseed at the same turn
                draw(3, L["seed"] + THIRD_SEED_STEP, t, "same_turn_reseed_" + ("gate0" if r2 is None else "yaw_unreadable"))
                retry = "plan_redraw_" + ("gate0" if r2 is None else "unreadable")
    elif probe_on:   # owner (09:2x): the probe, then the full sweep; draw 2 aimed from the bracket, draw 1 skipped
        sweep_used = TS.probe(cid, t); retry = "probe"
        rec["sweep"] = {k: sweep_used.get(k) for k in ("chosen_seed", "seed_choice", "turn", "turn_interpolated", "how",
                                                       "bistable", "probe", "sweep_turns", "sweep_centre")}
        if sweep_used["bistable"]:   # no ladder draw, no control: the type and the route are the row
            why = ("bistable_" + sweep_used["how"] if sweep_used["how"].startswith("probe_")
                   else "bistable_no_bracket")   # bistable_probe_under_30_at_60 / _at_78 / bistable_probe_turn_back
            rec.update({"draws": [], "retry": "probe_bistable", "bistable": why, "controls": [],
                        "yaw_diag": yaw_diag(cid, t, [])})
            return rec, {"character": f"CH{cid}", "anchor": shot, "rule": rule, "arc_live": L["arc"], "yaw_live": L["yaw"],
                         "source": "ladder", "lab": f"work/{cid}-{c['name'].lower()}/lab/ladder/{shot}",
                         "state": "held", "hold_reason": why, "hold_type": "hold:bistable", "route": POSE_ROUTE,
                         "no_draw": True, "probe": sweep_used["probe"], "sweep": rec["sweep"], "draws_n": 0,
                         "installed": False}
        tb = sweep_used["turn"]
        aim = f"reaim_sweep_{sweep_used['how']}_seed_{sweep_used['chosen_seed']}_{sweep_used['seed_choice']}_probe"
        if third:   # the mean-of-three anchors keep three draws, all at the bracket's turn (draw 1 aimed, not calibrated)
            for k, step in ((1, 0), (2, P.REDRAW_SEED_STEP), (3, THIRD_SEED_STEP)):
                draw(k, L["seed"] + step, tb, aim)
        else:
            r2, _, _ = draw(2, L["seed"] + P.REDRAW_SEED_STEP, tb, aim)
            if r2 is None or r2.get("yaw") is None:   # gate 0 kept nothing, or no yaw read: a reseed at the same turn
                draw(3, L["seed"] + THIRD_SEED_STEP, tb, "same_turn_reseed_" + ("gate0" if r2 is None else "yaw_unreadable"))
                retry = "probe_redraw_" + ("gate0" if r2 is None else "unreadable")
    else:
        r1, in1, pred1 = draw(1, L["seed"], t, "calibration")
    if not probe_on and not planned and (forced or third or not in1 or r1["arc"] < pred1):
        if r1 is not None and r1.get("yaw") is not None and not in1:   # owner: re-aim only from a draw outside the band
            t2, aim, sweep_used = aim_next(cid, t, r1["yaw"]); retry = "reaim"
            if t2 is None:
                bistable, retry = aim, "bistable"
        elif r1 is not None and r1.get("yaw") is None:   # owner, guard 8: nothing to divide by
            t2, aim = t, "same_turn_reseed_yaw_unreadable"; retry = "redraw_unreadable"
        else:
            t2, aim = t, "same_turn_reseed"
            retry = "seed_test" if forced else "third_draw" if third else "redraw_" + ("gate0" if r1 is None else "bar")
        if bistable is None:
            draw(2, L["seed"] + P.REDRAW_SEED_STEP, t2, aim)
    if third and bistable is None and not probe_on and not planned:   # owner: the third draw re-aims from whichever draw landed nearest the band, same guards
        seen = [d for d in draws if d["row"] and d["row"].get("yaw") is not None]
        if not seen:
            t3, aim = t, "same_turn_no_yaw"
        else:
            near = min(seen, key=lambda d: band_dist(d["row"]["yaw"]))
            if near["in_band"]:
                t3, aim = near["turn"], f"same_turn_as_draw_{near['draw']}"
            else:
                t3, aim, sw3 = aim_next(cid, near["turn"], near["row"]["yaw"], f"from_draw_{near['draw']}")
                sweep_used = sweep_used or sw3
                if t3 is None:
                    bistable = aim
        if bistable is None:
            draw(3, L["seed"] + THIRD_SEED_STEP, t3, aim)
    inb = [i for i, d in enumerate(draws) if d["in_band"]]
    seen = [i for i, d in enumerate(draws) if d["row"] and d["row"].get("yaw") is not None]
    sel = (max(inb, key=lambda i: draws[i]["row"]["arc"]) if inb
           else min(seen, key=lambda i: band_dist(draws[i]["row"]["yaw"])) if seen else len(draws) - 1)
    a0 = (draws[0]["row"] or {}).get("arc"); a1 = (draws[sel]["row"] or {}).get("arc")
    if sweep_used is not None and not probe_on:
        rec["sweep"] = {k: sweep_used.get(k) for k in ("chosen_seed", "seed_choice", "turn", "turn_interpolated", "how", "bistable")}
    if bistable:
        rec["bistable"] = bistable
    rec.update({"draws": draws, "retry": retry, "selected": sel,
                "selection_effect": round(a1 - a0, 3) if a0 is not None and a1 is not None else None})
    if len(draws) == 2 and all(d["row"] and d["row"].get("arc") is not None for d in draws):
        rec["redraw_recovery"] = round(draws[1]["row"]["arc"] - draws[0]["row"]["arc"], 3)
    rec["yaw_diag"] = yaw_diag(cid, t, draws)
    if third and len(draws) == 3:   # owner: the mean is over in-band draws only; out-of-band draws are logged, not averaged in
        rec["arc_draws"] = [(d["row"] or {}).get("arc") for d in draws]
        ib = [d["row"]["arc"] for d in draws if d["in_band"]]
        rec["arc_mean"] = round(sum(ib) / len(ib), 3) if ib else None; rec["mean_n"] = len(ib)
        early = [d["row"]["arc"] for d in draws[:2] if d["in_band"]]
        rec["third_swing"] = (round(abs(draws[2]["row"]["arc"] - sum(early) / len(early)), 3)
                              if draws[2]["in_band"] and early else None)
        rec["draw_unstable"] = rec["third_swing"] is not None and rec["third_swing"] > UNSTABLE
    rp = draws[sel]["row"]
    base = {"character": f"CH{cid}", "anchor": shot, "rule": rule, "arc_live": L["arc"], "yaw_live": L["yaw"],
            "source": "ladder", "lab": f"work/{cid}-{c['name'].lower()}/lab/ladder/{shot}/draw-{draws[sel]['draw']}", "seed": draws[sel]["seed"],
            "turn": draws[sel]["turn"], "aim": draws[sel]["aim"], "selected": sel, "selection_effect": rec["selection_effect"],
            "draws_n": len(draws),
            "yaw_diag": rec["yaw_diag"]}
    if cid in PREDICTED_HOLD:
        base["predicted"] = PREDICTED_HOLD[cid]
    if rp is None or rp.get("yaw") is None or not rp.get("box"):
        why = "gate 0 kept neither draw; re-pose again" if rp is None else "no single face read on the used draw"
        rec["controls"] = []; return rec, {**base, "state": "held_skipped", "reason": why,
                                                                "hold_type": "hold:skipped"}
    ctl, matched = control_for(c, shot, sign, place, rp, draws[sel]["seed"])
    rec["controls"] = ctl; rec["framing_matched"] = matched is not None
    if matched is None or matched["row"].get("yaw") is None:
        return rec, {**base, "state": "held_skipped", "reason": "no framed control (frontal and low-yaw, two tries each)",
                     "hold_type": "hold:skipped"}
    cr = matched["row"]; gain = max(0.0, abs(rp["yaw"]) - abs(cr["yaw"]))
    bar = round(max(floor, cr["arc"] - RATE_PER_DEG * gain), 3)
    rec.update({"offset": round(cr["arc"] - L["arc"], 3), "gain": round(gain, 1), "bar": bar, "control_kind": matched["kind"]})
    ah = P.asked_h(L, rc); cb = cr["box"]
    rec.update({"size_ratio": round((cb[3] - cb[1]) / ah, 3), "size_diff_px": round((cb[3] - cb[1]) - ah, 1),
                "size_tol_px": round(max(P.SIZE_TOL * ah, P.SIZE_FLOOR_PX), 1)})
    rec["size_ok"] = abs(rec["size_diff_px"]) <= rec["size_tol_px"]; rec["offset_bound"] = P.offset_bound(rec)
    cov = rp.get("covered"); cov_ok = cov is not None and cov >= P.COVERED
    turned = P.BAND[0] <= abs(rp["yaw"]) <= P.BAND[1]
    judged = rec["arc_mean"] if third and rec.get("arc_mean") is not None else rp["arc"]
    third = third and len(draws) == 3   # a bistable tight anchor stops short of its third draw
    state = "kept" if (turned and judged >= bar and cov_ok) else "held"
    hold_reason = None
    if not turned and bistable:   # owner (08:4x): no bracket, so no further turn; the pose-control route
        hold_reason = bistable
    elif not turned:   # owner (07:50): no draw in band after the correction: held, on the turn, no second correction
        hold_reason = "over_cap_after_reaim" if abs(rp["yaw"]) > P.BAND[1] else "under_band_after_reaim"
    elif third and turned and rec.get("draw_unstable"):
        state, hold_reason = "held", "draw_unstable"
    elif third and turned and state == "held" and rp["arc"] >= bar and cov_ok:
        hold_reason = "mean_of_three_under_bar"
    age = rp.get("age_est")
    row = {**base, "state": state, "yaw": rp["yaw"], "arc": judged, "bar": bar, "rate": RATE_PER_DEG, "gate_ok": True,
           "arc_control": cr["arc"], "yaw_control": cr["yaw"], "control_kind": matched["kind"], "gain": round(gain, 1),
           "covered": cov, "coverage_ok": cov_ok, "offset": rec["offset"], "offset_bound": rec["offset_bound"],
           "size_ratio": rec["size_ratio"], "age_est": age, "age_control": cr.get("age_est"),
           "age_28": "recorded, not gated (skeleton render; no age calibration yet)",
           "age_flag": age is not None and age < AGE_TARGET, "installed": False,
           "judged_on": "mean_of_3" if third else "best_of_2" if len(draws) == 2 else "one_draw"}
    if third:
        row.update({"arc_best": rp["arc"], "arc_draws": rec["arc_draws"], "third_swing": rec["third_swing"],
                    "ages": [(d["row"] or {}).get("age_est") for d in draws]})
    if hold_reason:
        row["hold_reason"] = hold_reason
    if hold_reason and hold_reason.startswith("bistable"):
        row["route"] = POSE_ROUTE
    if sweep_used is not None:
        row["sweep"] = rec["sweep"]
    row["draw_turns"] = [d["turn"] for d in draws]; row["draw_aims"] = [d["aim"] for d in draws]
    re_t = [d["turn"] for d in draws if d["aim"].startswith("reaim")]
    row["reaim_turn"] = re_t[0] if re_t else None   # owner: the rate can be back-computed from the pair later
    row["turn_draw1"] = draws[0]["turn"] if draws[0]["draw"] == 1 and not probe_on and not planned else None
    if probe_on:
        row["probe"] = sweep_used["probe"]; row["draw1"] = "skipped (probe; owner 09:2x)" if not third else "aimed at the bracket"
    if planned:
        row.update({"phase": phase, "plan": rec["plan"], "draw1": "skipped (plan; owner 11:3x)" if not third
                    else "three at the planned turn"})
        if cid in PLAN_NOTE and not reaim:
            row["plan"]["note"] = PLAN_NOTE[cid]
        if reaim and phase == "ladder6":   # owner (12:5x): the re-aim after a phase-6 draw; its row replaces that draw's row
            row["reaim6"] = True; row["plan"]["note"] = REAIM6_NOTE[cid]
        elif reaim:   # owner (14:1x): phase 7, the same
            row["reaim7"] = True; row["plan"]["note"] = REAIM7_NOTE[cid]
        if cid in AGE_FIRST:   # owner (10:5x): the age read at the re-aimed turn; queued first for the age pass
            row.update({"age_pass_first": True, "age_at_turn": age})
        if not turned:   # owner (10:5x): the draw's own yaw gives a true bracket; the next aim is logged, not drawn
            pts = [(tt, aa) for tt, aa in (plan[3] or []) if tt > 0]
            pts += [(plan[1], TS.along(d["turn"], d["row"]["yaw"])) for d in draws   # every phase draw is at the planned turn
                    if d["row"] and d["row"].get("yaw") is not None]
            nt, nh, npair = TS.turn_for_33(pts)
            row["next_aim"] = {"turn": nt, "how": nh, "pair": npair,
                               "width": round(npair[1][0] - npair[0][0], 2) if npair else None}
    if state == "held":
        row["hold_type"] = hold_type(row)
    return rec, row


def seed_test(recs):
    """Owner: re-draws recovering under 0.005 mean one draw. Written once the first three anchors have both draws.
    Second purpose (owner, after the age calibration): does the seed move age as well as identity? The face-model reads of
    both draws are recorded with their difference. If identity is stable and age is not, two draws are kept for age even
    once the identity re-draw is dropped. No threshold is applied here: the reads are integers with a 4.4-year draw spread."""
    t = [r for r in recs if r.get("seed_test")]
    rec = [r.get("redraw_recovery") for r in t]
    out = {"anchors": [r["character"] for r in t], "recovery_arc": rec,
           "yaw_draws": [[(d["row"] or {}).get("yaw") for d in r["draws"]] for r in t], "eps": SEED_TEST_EPS,
           "age_draws": [[(d["row"] or {}).get("age_est") for d in r["draws"]] for r in t]}
    out["age_diff_years"] = [a[1] - a[0] if len(a) == 2 and None not in a else None for a in out["age_draws"]]
    good = [abs(x) for x in rec if x is not None]
    out["complete"] = len(t) >= SEED_TEST_N
    out["one_draw"] = bool(good) and max(good) < SEED_TEST_EPS
    out["reading"] = ("re-draws recover under 0.005: a reseed does not vary identity here, the re-draw is one draw"
                      if out["one_draw"] else "a reseed moves identity by 0.005 or more on at least one anchor")
    (OUT / "seed_test.json").write_text(json.dumps(out, indent=1)); print("SEED TEST", json.dumps(out), flush=True)


def latest_rows(rows_path):
    """The cast file's rows, the latest per character and anchor (owner, 08:4x: a re-entered anchor's row replaces its
    old one in the hold count; repose_check.py counts the same way)."""
    out = {}
    for r in map(json.loads, rows_path.open()):
        out[(r["character"], r["anchor"])] = r
    return list(out.values())


def run(rows_path):
    P.LAB_ROOT = "lab/ladder"; P.TIMING = OUT / "timing.jsonl"
    rows_path = pathlib.Path(rows_path); P.check_rows(rows_path)
    lines = [json.loads(l) for l in rows_path.open()] if rows_path.exists() else []
    count = {}; line_of = {}
    for i, r in enumerate(lines, 1):
        k = (r["character"], r["anchor"]); count[k] = count.get(k, 0) + 1; line_of[k] = (i, r)
    recs = [json.loads(l) for l in LOG.open()] if LOG.exists() else []
    tested = sum(1 for r in recs if r.get("seed_test")); n = 0; diag_under = 0
    for cid in RETYPE:   # owner (09:0x): typed bistable from the sweep, out of the ladder, the route logged per anchor
        k = (f"CH{cid}", SHOT)
        if count.get(k) != 1:
            continue
        sw = TS.latest_summary(cid)
        if sw is None or not sw["bistable"]:
            sys.exit(f"FAIL LOUD: CH{cid} is to be retyped bistable, but its sweep summary is {sw and sw.get('how')}")
        i, old = line_of[k]
        row = {kk: v for kk, v in old.items() if kk not in ("hold_type", "hold_reason", "route", "sweep")}
        row.update({"state": "held", "hold_reason": "bistable_no_bracket", "hold_type": "hold:bistable", "route": POSE_ROUTE,
                    "replaces": i, "replaced": {"state": old["state"], "hold_type": hold_type(old),
                                                "hold_reason": old.get("hold_reason"), "yaw": old.get("yaw")},
                    "retyped": "from the turn sweep, no render; out of the ladder (owner 09:0x)",
                    "sweep": {kk: sw.get(kk) for kk in ("how", "bistable", "per_seed")}})
        with rows_path.open("a") as f:
            f.write(json.dumps(row) + "\n")
        count[k] = 2
        print(f"ROUTE CH{cid} {SHOT}: row {i} ({old['state']}, {hold_type(old)}) retyped hold:bistable, {POSE_ROUTE}; "
              f"out of the ladder", flush=True)
    if RETYPE:
        P.check_rows(rows_path)
    back = [a for a in REENTER if count.get((f"CH{a}", SHOT)) == 1]   # re-entries first, only when they hold an old row
    order = back + [a for a in ANCHORS if a not in back]; rendered = []
    for cid in order:
        k = (f"CH{cid}", SHOT); reentry = cid in REENTER and count.get(k) == 1
        if k in count and not reentry:
            print(f"SKIP CH{cid} {SHOT}: its row is already in the cast file", flush=True); continue
        if UNTIL and datetime.datetime.now(datetime.timezone.utc).strftime("%H:%M") >= UNTIL:
            print(f"PLANNED STOP: {UNTIL} pod clock reached before CH{cid} (ROTN_LADDER_UNTIL); rerun to resume",
                  flush=True); sys.exit(8)
        if LIMIT and n >= LIMIT:
            print(f"PLANNED STOP after {n} anchors (ROTN_LADDER_LIMIT); rerun to resume", flush=True); sys.exit(8)
        forced = tested < SEED_TEST_N
        rec, row = anchor(cid, forced); n += 1; rendered.append(cid)
        if reentry:   # owner (08:4x): the new row replaces the old one in the hold count; logged per anchor
            i, old = line_of[k]
            row["replaces"] = i; row["replaced"] = {"state": old["state"], "hold_type": old.get("hold_type"),
                                                    "hold_reason": old.get("hold_reason"), "yaw": old.get("yaw")}
            rec["replaces"] = row["replaces"]
            print(f"REPLACE CH{cid} {SHOT}: row {i} ({old['state']}, {old.get('hold_type')}) is replaced in the count by "
                  f"this row ({row['state']}, {row.get('hold_type')})", flush=True)
        with LOG.open("a") as f:
            f.write(json.dumps(rec) + "\n")
        with rows_path.open("a") as f:   # the commit point: a rerun skips an anchor once its row is written
            f.write(json.dumps(row) + "\n")
        recs.append(rec); tested += forced
        print(json.dumps({k: row.get(k) for k in ("character", "state", "yaw", "arc", "bar", "arc_control", "yaw_control",
                                                  "selected", "selection_effect", "age_est", "age_flag", "reason", "judged_on",
                                                  "arc_best", "arc_draws", "hold_reason", "hold_type", "predicted",
                                                  "draw_turns", "reaim_turn")}), flush=True)
        yd = rec["yaw_diag"]
        print("YAW DIAG", json.dumps({"character": row["character"], **yd}), flush=True)
        if forced and tested == SEED_TEST_N:
            seed_test(recs)
        P.check_rows(rows_path)   # exit 3 at the 11th held, exit 2 on a bad row
        if n <= DIAG_N and yd.get("under_pair"):
            diag_under += 1
            if diag_under >= DIAG_STOP:
                print(f"STOP: the ladder reads more than {DIAG_DEG:g} deg under the pair on {diag_under} of the first "
                      f"{n} anchors this run; the rate is re-derived before more anchors run", flush=True); sys.exit(10)
        allrows = latest_rows(rows_path)
        held = sum(1 for r in allrows if r["state"] in ("held", "held_skipped"))
        trip = rendered[:TRIP_N]
        frontal = [r["character"] for r in allrows if r["character"][2:] in trip and reads_frontal(r)]
        if len(frontal) >= TRIP_FRONTAL:
            print(f"STOP: {len(frontal)} hold:frontal in the first {TRIP_N} anchors after the restart ({frontal}); "
                  f"the re-aim is under-correcting; report and wait (owner). By type: "
                  + json.dumps(hold_breakdown(allrows)), flush=True); sys.exit(11)
        if held >= HOLD_REPORT:
            print(f"STOP: {held} held of the 10 allowed; report and wait (owner). By type: "
                  + json.dumps(hold_breakdown(allrows)), flush=True); sys.exit(9)
    print("LADDER DONE", flush=True)


def commit_row(rows_path, cid, k, line_of, rec, row, rendered, phase):
    """Write one phase row (the commit point), then the checks: repose_check (exit 3 at the phase's 3rd hold:identity, 2 on
    a bad row), the frontal tripwire on the first PHASE_TRIP_N anchors rendered (exit 11), the phase's identity stop (9)."""
    if k in line_of:   # owner (08:4x): a re-entered anchor's new row replaces its old one in the hold count
        i, old = line_of[k]
        row["replaces"] = rec["replaces"] = i
        row["replaced"] = {"state": old["state"], "hold_type": old.get("hold_type"),
                           "hold_reason": old.get("hold_reason"), "yaw": old.get("yaw")}
        print(f"REPLACE CH{cid} {SHOT}: row {i} ({old['state']}, {old.get('hold_type')}) is replaced in the count by "
              f"this row ({row['state']}, {row.get('hold_type')})", flush=True)
    with LOG.open("a") as f:
        f.write(json.dumps(rec) + "\n")
    with rows_path.open("a") as f:   # the commit point: a rerun skips an anchor once its row is written
        f.write(json.dumps(row) + "\n")
    print(json.dumps({k2: row.get(k2) for k2 in ("character", "state", "yaw", "arc", "bar", "arc_control", "yaw_control",
                                                 "covered", "age_est", "age_control", "age_pass_first", "judged_on",
                                                 "arc_draws", "hold_reason", "hold_type", "draw_turns", "plan",
                                                 "next_aim", "replaces")}), flush=True)
    P.check_rows(rows_path)   # exit 3 at the phase's 3rd hold:identity (or an 11th held outside phases), 2 on a bad row
    allrows = latest_rows(rows_path)
    frontal = [r["character"] for r in allrows if r["character"][2:] in rendered[:PHASE_TRIP_N] and reads_frontal(r)]
    if len(frontal) >= TRIP_FRONTAL:
        print(f"STOP: {len(frontal)} hold:frontal in the first {PHASE_TRIP_N} anchors of the phase ({frontal}); report and "
              f"wait (owner). By type: " + json.dumps(hold_breakdown(allrows)), flush=True); sys.exit(11)
    ident = [r["character"] for r in allrows if r.get("phase") == phase and r["state"] == "held"
             and hold_type(r) == "hold:identity"]
    if len(ident) >= PHASE_IDENTITY_STOP:   # repose_check exits 3 first; this is the ladder's own copy of the stop
        print(f"STOP: {len(ident)} hold:identity in phase {phase} ({ident}); report and wait (owner). By type: "
              + json.dumps(hold_breakdown(allrows)), flush=True); sys.exit(9)


def run_phase(rows_path):
    """python ladder.py phase <rows.jsonl>: ladder phase 6 (owner, 11:3x), PHASE6 in order. An anchor with a row already
    written by this phase is skipped (a rerun resumes); CH01 and CH10, which hold rows from earlier runs, are re-entered and
    their new row replaces the old one in the count. ROTN_LADDER_UNTIL and the frontal tripwire as run(). Hold stop by phase
    count (owner, after the probe): the 10 earlier held rows are set aside; the phase stops only at its 3rd hold:identity
    row (exit 9, after repose_check's exit 3). Cap and frontal holds after a planned draw log a next aim and go on.
    Rerun (owner, 12:5x): after PHASE6, PHASE6_REAIM re-aims the three held phase-6 rows, last, each replacing its row;
    the frontal tripwire reads the first PHASE_TRIP_N (5) anchors this process renders."""
    P.LAB_ROOT = "lab/ladder"; P.TIMING = OUT / "timing.jsonl"
    rows_path = pathlib.Path(rows_path); P.check_rows(rows_path)
    lines = [json.loads(l) for l in rows_path.open()]
    line_of = {}; done = set()
    for i, r in enumerate(lines, 1):
        k = (r["character"], r["anchor"]); line_of[k] = (i, r)
        if r.get("phase") == "ladder6":
            done.add(k)
    rendered = []
    for plan, reaim in [(p, False) for p in PHASE6] + [(p, True) for p in PHASE6_REAIM]:
        cid = plan[0]; k = (f"CH{cid}", SHOT)
        if reaim:   # the line numbers move as this run writes rows: read them again
            line_of = {}
            for i, r in enumerate((json.loads(l) for l in rows_path.open()), 1):
                line_of[(r["character"], r["anchor"])] = (i, r)
            last = line_of.get(k, (None, {}))[1]
            if last.get("reaim6"):
                print(f"SKIP CH{cid} {SHOT}: its re-aim row is already in the cast file", flush=True); continue
            if last.get("phase") != "ladder6" or last.get("state") == "kept":
                print(f"SKIP CH{cid} {SHOT}: no held phase-6 row to re-aim ({last.get('state')})", flush=True); continue
            if plan[4] is None:
                print(f"PLAN CH{cid}: {REAIM6_NOTE[cid]}", flush=True)
        elif k in done:
            print(f"SKIP CH{cid} {SHOT}: its phase-6 row is already in the cast file", flush=True); continue
        if UNTIL and datetime.datetime.now(datetime.timezone.utc).strftime("%H:%M") >= UNTIL:
            print(f"PLANNED STOP: {UNTIL} pod clock reached before CH{cid} (ROTN_LADDER_UNTIL); rerun to resume",
                  flush=True); sys.exit(8)
        rec, row = anchor(cid, False, plan, reaim); rendered.append(cid)
        commit_row(rows_path, cid, k, line_of, rec, row, rendered, "ladder6")
    print("PHASE DONE", flush=True)


def run_phase7(rows_path):
    """python ladder.py phase7 <rows.jsonl>: phase 7 (owner, 14:1x), PHASE7 in order, each re-aiming a held row of phase 6
    and replacing it in the count. An anchor whose latest row is already phase 7's is skipped (a rerun resumes); one whose
    latest row is not held is skipped. ROTN_LADDER_UNTIL as run(); its own phase count; tripwire on the first five."""
    P.LAB_ROOT = "lab/ladder"; P.TIMING = OUT / "timing.jsonl"
    rows_path = pathlib.Path(rows_path); P.check_rows(rows_path)
    rendered = []
    for plan in PHASE7:
        cid = plan[0]; k = (f"CH{cid}", SHOT)
        line_of = {}
        for i, r in enumerate((json.loads(l) for l in rows_path.open()), 1):
            line_of[(r["character"], r["anchor"])] = (i, r)
        last = line_of.get(k, (None, {}))[1]
        if last.get("reaim7"):
            print(f"SKIP CH{cid} {SHOT}: its phase-7 row is already in the cast file", flush=True); continue
        if last.get("state") != "held":
            print(f"SKIP CH{cid} {SHOT}: no held row to re-aim ({last.get('state')})", flush=True); continue
        if UNTIL and datetime.datetime.now(datetime.timezone.utc).strftime("%H:%M") >= UNTIL:
            print(f"PLANNED STOP: {UNTIL} pod clock reached before CH{cid} (ROTN_LADDER_UNTIL); rerun to resume",
                  flush=True); sys.exit(8)
        print(f"PLAN CH{cid}: {REAIM7_NOTE[cid]}", flush=True)
        rec, row = anchor(cid, False, plan, True, "ladder7"); rendered.append(cid)
        commit_row(rows_path, cid, k, line_of, rec, row, rendered, "ladder7")
    print("PHASE DONE", flush=True)


if __name__ == "__main__":
    {"run": run, "phase": run_phase, "phase7": run_phase7}[sys.argv[1]](*sys.argv[2:])
