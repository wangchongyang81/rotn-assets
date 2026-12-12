"""The face ladder (handoff/PLAN-clothed.md step 5; owner rulings after run 8). Lab only: nothing is installed.

Anchors: every face-34 anchor under 30 deg at the yaw inventory, CH02 out (closed, a method test): 32 anchors, CH00 to CH33
without CH02 and CH28 (whose face-34 already reads 37.8). An anchor whose row is already in the cast held-count file is
skipped (CH09: held_skipped for her rebuild; and any anchor of an earlier ladder run, so a rerun resumes).

Per anchor, through anchors.py in lab mode (work/NN/lab/ladder), with the shot's own prompt and lock:
  draw 1     skeleton turned to the target, 33 deg (signed with the live yaw; CH00's face calibration, as the pairs)
  draw 2     a re-draw at the same turn with the live seed + 1000, when draw 1 misses the 30-38 band, or reads under the
             predicted bar (the bar with the live anchor standing in for the control: offsets are near zero), or gate 0 kept
             nothing. A reseed, not a yaw effect. The first three anchors run always re-draw: the seed-identity test.
  used draw  the best in-band draw (higher ArcFace); else the last. Both draws are recorded, and the selection effect.
  control    skeleton frontal at the used draw's seed, framed to it (two tries, the second rescaled), then the low-yaw
             fallback (12 deg); the frame match and size test are the pairs'. No framed control: held_skipped, queued.
Bar (repose_check.py rule "control"): max(0.55, control - 0.0032 x gain), gain = |yaw| - |control yaw|; CH09, CH14, CH27
take "control_exception" (0.50 in place of 0.55). States: kept (yaw 30-38, arc over the bar, gate 0, coverage 0.45), held
(in band and under the bar or coverage, or over 38), frontal (under 30 after two draws), held_skipped (no row to score).
Each row goes to the cast held-count file and repose_check.py runs after every anchor: the 11th held stops the run (exit 3).
Age: gate 0 runs on every render (anchors.py), unchanged. The 28-target read is recorded and flagged, not gated (owner:
the skeleton is not age-neutral, until an age calibration exists); kept anchors need an age pass before any install.
Outputs: /workspace/rotn/ladder (ladder.jsonl, timing.jsonl, seed_test.json); rows into the cast file given.
  python ladder.py run <rows.jsonl>      ROTN_LADDER_LIMIT=N renders at most N anchors (a planned stop, exit 8)
"""
import json, os, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pairs as P   # noqa: E402  render, live, placement, calibration, framing and size checks: the pairs' own code

SHOT = "face-34"
ANCHORS = ["00", "01", "03"] + [f"{n:02d}" for n in range(4, 34) if n != 28]   # 32: CH02 out, CH28 already turned
EXCEPTION = {"09", "14", "27"}
RATE_PER_DEG = P.CAST_RATE_PER_10 / 10
SEED_TEST_N = 3            # owner: the first three anchors test whether a reseed varies identity
SEED_TEST_EPS = 0.005      # re-draws recovering under this mean one draw (recorded)
AGE_TARGET = 28
OUT = P.ROOT / "ladder"; OUT.mkdir(parents=True, exist_ok=True)
LOG = OUT / "ladder.jsonl"
LIMIT = int(os.environ.get("ROTN_LADDER_LIMIT", "0") or 0)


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


def anchor(cid, forced):
    c = P.character(cid); shot = SHOT; L = P.live(c, shot); place, rc = P.place_for(cid, L, shot)
    cal = P.cal_for(cid)
    if abs(cal[shot].get("skeleton_scale", 1.0) - P.S.SCALE) > 1e-4:
        sys.exit(f"FAIL LOUD: CH{cid} {shot}: calibration at skeleton scale {cal[shot].get('skeleton_scale', 1.0)}, "
                 f"running at {P.S.SCALE:.4f}")
    W, H = P.SIZE[shot]; sign = 1.0 if (L["yaw"] >= 0 or abs(L["yaw"]) < 3) else -1.0
    rule = "control_exception" if cid in EXCEPTION else "control"; floor = 0.50 if cid in EXCEPTION else P.FLOOR
    t = P.turn_for(cal, shot, sign * P.TARGET)
    rec = {"character": f"CH{cid}", "anchor": shot, "live": L, "sign": sign, "recrop": rc, "rule": rule,
           "target": P.TARGET, "band": list(P.BAND), "turn": round(t, 1), "skeleton_scale": round(P.S.SCALE, 4),
           "rate_per_deg": RATE_PER_DEG, "seed_test": forced}
    draws, retry = [], "not_needed"
    for k, sd in ((1, L["seed"]), (2, L["seed"] + P.REDRAW_SEED_STEP)):
        r = P.render(c, shot, f"draw-{k}", sd, P.S.skeleton(t, place, shot, (W, H)))
        inb = r is not None and r.get("yaw") is not None and P.BAND[0] <= abs(r["yaw"]) <= P.BAND[1]
        pred = round(max(floor, L["arc"] - RATE_PER_DEG * max(0.0, abs(r["yaw"]) - abs(L["yaw"]))), 3) if inb else None
        draws.append({"draw": k, "seed": sd, "turn": round(t, 1), "row": r, "in_band": inb, "predicted_bar": pred})
        if k == 2:
            break
        if forced:
            retry = "seed_test"; continue
        if inb and r["arc"] >= pred:
            break
        retry = "redraw_" + ("gate0" if r is None else "band" if not inb else "bar")
    inb = [i for i, d in enumerate(draws) if d["in_band"]]
    sel = max(inb, key=lambda i: draws[i]["row"]["arc"]) if inb else len(draws) - 1
    a0 = (draws[0]["row"] or {}).get("arc"); a1 = (draws[sel]["row"] or {}).get("arc")
    rec.update({"draws": draws, "retry": retry, "selected": sel,
                "selection_effect": round(a1 - a0, 3) if a0 is not None and a1 is not None else None})
    if len(draws) == 2 and all(d["row"] and d["row"].get("arc") is not None for d in draws):
        rec["redraw_recovery"] = round(draws[1]["row"]["arc"] - draws[0]["row"]["arc"], 3)
    rp = draws[sel]["row"]
    base = {"character": f"CH{cid}", "anchor": shot, "rule": rule, "arc_live": L["arc"], "yaw_live": L["yaw"],
            "source": "ladder", "lab": f"work/{cid}-{c['name'].lower()}/lab/ladder/{shot}/draw-{sel + 1}", "seed": draws[sel]["seed"],
            "turn": round(t, 1), "selected": sel, "selection_effect": rec["selection_effect"]}
    if rp is None or rp.get("yaw") is None or not rp.get("box"):
        why = "gate 0 kept neither draw; re-pose again" if rp is None else "no single face read on the used draw"
        rec["controls"] = []; return rec, {**base, "state": "held_skipped", "reason": why}
    ctl, matched = control_for(c, shot, sign, place, rp, draws[sel]["seed"])
    rec["controls"] = ctl; rec["framing_matched"] = matched is not None
    if matched is None or matched["row"].get("yaw") is None:
        return rec, {**base, "state": "held_skipped", "reason": "no framed control (frontal and low-yaw, two tries each)"}
    cr = matched["row"]; gain = max(0.0, abs(rp["yaw"]) - abs(cr["yaw"]))
    bar = round(max(floor, cr["arc"] - RATE_PER_DEG * gain), 3)
    rec.update({"offset": round(cr["arc"] - L["arc"], 3), "gain": round(gain, 1), "bar": bar, "control_kind": matched["kind"]})
    ah = P.asked_h(L, rc); cb = cr["box"]
    rec.update({"size_ratio": round((cb[3] - cb[1]) / ah, 3), "size_diff_px": round((cb[3] - cb[1]) - ah, 1),
                "size_tol_px": round(max(P.SIZE_TOL * ah, P.SIZE_FLOOR_PX), 1)})
    rec["size_ok"] = abs(rec["size_diff_px"]) <= rec["size_tol_px"]; rec["offset_bound"] = P.offset_bound(rec)
    cov = rp.get("covered"); cov_ok = cov is not None and cov >= P.COVERED
    turned = P.BAND[0] <= abs(rp["yaw"]) <= P.BAND[1]
    state = "kept" if (turned and rp["arc"] >= bar and cov_ok) else "held" if (turned or abs(rp["yaw"]) > P.BAND[1]) else "frontal"
    age = rp.get("age_est")
    row = {**base, "state": state, "yaw": rp["yaw"], "arc": rp["arc"], "bar": bar, "rate": RATE_PER_DEG, "gate_ok": True,
           "arc_control": cr["arc"], "yaw_control": cr["yaw"], "control_kind": matched["kind"], "gain": round(gain, 1),
           "covered": cov, "coverage_ok": cov_ok, "offset": rec["offset"], "offset_bound": rec["offset_bound"],
           "size_ratio": rec["size_ratio"], "age_est": age, "age_control": cr.get("age_est"),
           "age_28": "recorded, not gated (skeleton render; no age calibration yet)",
           "age_flag": age is not None and age < AGE_TARGET, "installed": False}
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


def run(rows_path):
    P.LAB_ROOT = "lab/ladder"; P.TIMING = OUT / "timing.jsonl"
    rows_path = pathlib.Path(rows_path); P.check_rows(rows_path)
    have = {(r["character"], r["anchor"]) for r in map(json.loads, rows_path.open())} if rows_path.exists() else set()
    recs = [json.loads(l) for l in LOG.open()] if LOG.exists() else []
    tested = sum(1 for r in recs if r.get("seed_test")); n = 0
    for cid in ANCHORS:
        if (f"CH{cid}", SHOT) in have:
            print(f"SKIP CH{cid} {SHOT}: its row is already in the cast file", flush=True); continue
        if LIMIT and n >= LIMIT:
            print(f"PLANNED STOP after {n} anchors (ROTN_LADDER_LIMIT); rerun to resume", flush=True); sys.exit(8)
        forced = tested < SEED_TEST_N
        rec, row = anchor(cid, forced); n += 1
        with LOG.open("a") as f:
            f.write(json.dumps(rec) + "\n")
        with rows_path.open("a") as f:   # the commit point: a rerun skips an anchor once its row is written
            f.write(json.dumps(row) + "\n")
        recs.append(rec); tested += forced
        print(json.dumps({k: row.get(k) for k in ("character", "state", "yaw", "arc", "bar", "arc_control", "yaw_control",
                                                  "selected", "selection_effect", "age_est", "age_flag", "reason")}), flush=True)
        if forced and tested == SEED_TEST_N:
            seed_test(recs)
        P.check_rows(rows_path)   # exit 3 at the 11th held, exit 2 on a bad row
    print("LADDER DONE", flush=True)


if __name__ == "__main__":
    {"run": run}[sys.argv[1]](*sys.argv[2:])
