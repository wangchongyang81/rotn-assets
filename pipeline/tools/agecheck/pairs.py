"""The eight re-pose pairs (handoff/PLAN-clothed.md step 5): skeleton build, then CH00-CH03, face-34 and body-34.

Per pair, all at the live anchor's seed, with the shot's own prompt and lock, through anchors.py in lab mode:
  re-posed   skeleton turned to the target (37.5 deg); one retry: if yaw misses 30-45 the turn is corrected
             by the calibration; if yaw is in band but the arc is under its bar, the turn is eased 3 deg
             toward the band's low end (a retry at the same seed and turn would draw the same image)
  frontal    skeleton at 0 deg with the re-posed skeleton's placement (framed to the re-posed frame);
             two tries, the second rescaled to the re-posed face box; then the fallback, a low-yaw
             skeleton (12 deg face, 30 deg body), two tries the same way
  noskel     no skeleton: the prompt control
Face boxes are read on the 1.5x masters and converted to the skeleton canvas (to_canvas) before any use.
Framing match (frontal against re-posed): face-box height within 5% and face-box vertical centre within 5% of
the frame height. The horizontal placement is fixed by construction, and a face box's horizontal centre moves
with yaw itself, so it is not used.
Measures: drop = frontal arc - re-posed arc; gain = |re-posed yaw| - |frontal yaw|.
Prompt-confounded (left out of the fit): |noskel arc - live arc| > 0.06.
Fit: least squares of drop on gain over the pairs left in; "tracks" = slope > 0.002 per degree and r >= 0.62.
Stops: two consecutive pairs failing the framing match (exit 4); six or more of the eight held (exit 7, after the fit).
Each pair's re-posed anchor is scored under the flat rule into pair_rows.jsonl, for the record only: the pairs do not
count toward the 11-held stop (owner 04:58) and the cast held-count file is only read. Pre-registered stop: six or more
of the eight held (or held_skipped) -> exit 7 after the fit, before anchor 9. A rerun resumes from pairs.jsonl.

  calibrate  python pairs.py calibrate <rows.jsonl>
  run        python pairs.py run <rows.jsonl>   (needs the calibration file)
Run from pipeline/scripts on the pod (ROTN_REPO pointing at the staged checkout). Writes under
work/NN/lab/pairs and /workspace/rotn/pairs; never a live anchor.
"""
import json, os, pathlib, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "scripts"))
from common import *          # noqa: E402  ROOT, character, cdir, Face, Image
import skeleton as S          # noqa: E402

PY = sys.executable; HERE = pathlib.Path(__file__).resolve(); SCRIPTS = HERE.parents[2] / "scripts"
OUT = ROOT / "pairs"; OUT.mkdir(parents=True, exist_ok=True)
CAL = OUT / "calibration.json"; LOG = OUT / "pairs.jsonl"
SIZE = {"face-34": (1024, 1280), "body-34": (1024, 1536)}
BAND, TARGET = (30.0, 45.0), 37.5
# low-yaw fallback target per shot (owner 04:58): face 12 deg; body 30 deg, because on body-34 a 12 deg target maps to
# turn 33, inside the step between turn 25 (-4.4) and turn 40 (30.5) where the small head ignores the skeleton
LOW = {"face-34": 12.0, "body-34": 30.0}
RETRY_CAP = 1.5   # owner 2026-12-12: a retry's turn may not exceed 1.5x the base turn; at the cap, no retry ("cap")
STOP_AFTER = os.environ.get("ROTN_PAIRS_STOP_AFTER", "")   # e.g. "CH02 body-34": a planned stop after that pair (exit 8)
HELD_STOP = 6   # pre-registered (owner 04:58): six or more of the eight pairs held -> the fit fails as a whole; stop before anchor 9
FRAME_H, FRAME_Y, PROMPT_TOL, FLOOR = 0.05, 0.05, 0.06, 0.55
PAIRS = [(cid, shot) for cid in ("00", "01", "02", "03") for shot in ("face-34", "body-34")]
face = Face()


def live(c, shot):
    """The live anchor's row (seed, arc, yaw) and its face box, read from the hub anchor."""
    d = ROOT / "hub" / "characters" / f"{c['id']}-{c['name'].lower()}" / "anchors"
    if not (d / "anchors.json").exists():
        d = ROOT / "work" / f"{c['id']}-{c['name'].lower()}" / "anchors"
    row = json.loads((d / "anchors.json").read_text())[shot]
    im = Image.open(d / f"{shot}.png").convert("RGB"); fs = face.all(im)
    if len(fs) != 1:
        sys.exit(f"FAIL LOUD: CH{c['id']} live {shot}: {len(fs)} faces; no placement")
    f = fs[0]
    return {"seed": row["seed"], "arc": row["arc"], "yaw": round(float(f.pose[1]), 1),
            "box": to_canvas([float(v) for v in f.bbox], im.size, shot), "master_box": [round(float(v), 1) for v in f.bbox]}


def to_canvas(box, master_size, shot):
    """A face box read on a master (1.5x hires-fixed, e.g. 1536x1920) in the skeleton canvas's pixels (SIZE, e.g. 1024x1280).
    The skeleton is drawn on the canvas, so placement and the framing match both work in canvas pixels."""
    W, H = SIZE[shot]
    if abs(master_size[0] / W - master_size[1] / H) > 0.01:
        sys.exit(f"FAIL LOUD: master {master_size} is not a uniform scale of the {shot} canvas {SIZE[shot]}")
    k = W / master_size[0]
    return [round(v * k, 1) for v in box]


def render(c, shot, tag, seed, pose=None):
    """One anchors.py lab render; returns its row (arc, yaw, box, gate fields) or None if gate 0 kept nothing."""
    lab = f"lab/pairs/{shot}/{tag}"
    env = {**os.environ, "ROTN_ANCHOR_OUT": lab, "ROTN_ANCHOR_SEED": str(seed)}
    env.pop("ROTN_ANCHOR_POSE", None)
    if pose is not None:
        p = cdir(c, *lab.split("/")) / "pose.png"; pose.save(p); env["ROTN_ANCHOR_POSE"] = str(p)
    stale = cdir(c, *lab.split("/")) / "anchors-partial.json"
    if stale.exists():   # an earlier run's row must never stand in for a render gate 0 emptied
        stale.unlink()
    t0 = time.time()
    row, master_size = _anchors(c, shot, lab, env)
    with (OUT / "timing.jsonl").open("a") as f:
        f.write(json.dumps({"character": c["id"], "shot": shot, "tag": tag, "seconds": round(time.time() - t0, 1)}) + "\n")
    if row is not None and row.get("box"):
        row["master_box"] = row["box"]; row["box"] = to_canvas(row["box"], master_size, shot)
    return row


def _anchors(c, shot, lab, env):
    """anchors.py itself: the shot's row as written (box in master pixels) and the master's size; (None, None) if gate 0 kept nothing."""
    r = subprocess.run([PY, str(SCRIPTS / "anchors.py"), c["id"], shot], env=env, cwd=SCRIPTS,
                       capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"FAIL LOUD: anchors.py exit {r.returncode} for CH{c['id']} {lab}\n{r.stderr[-1500:]}")
    d = cdir(c, *lab.split("/")); part = d / "anchors-partial.json"
    row = (json.loads(part.read_text()) if part.exists() else {}).get(shot)
    return (row, Image.open(d / f"{shot}.png").size) if row is not None else (None, None)


def framed(a, b, H):
    """Framing match of two face boxes: (ok, height ratio, vertical centre offset as a share of H)."""
    ha, hb = a[3] - a[1], b[3] - b[1]; ratio = hb / ha
    dy = abs((a[1] + a[3]) / 2 - (b[1] + b[3]) / 2) / H
    return abs(ratio - 1) <= FRAME_H and dy <= FRAME_Y, round(ratio, 3), round(dy, 3)


def calibrate(rows_path):
    """Skeleton build: CH00 at her live seeds, skeleton turns 25/40/55 deg, per shot; measured yaw against turn."""
    c = character("00"); cal = {}
    for shot in ("face-34", "body-34"):
        L = live(c, shot); place = S.placement(L["box"], shot, SIZE[shot]); pts = []
        for t in (25.0, 40.0, 55.0):
            r = render(c, shot, f"cal-{int(t)}", L["seed"], S.skeleton(t, place, shot, SIZE[shot]))
            y = None if r is None or r.get("yaw") is None else r["yaw"]
            pts.append([t, y]); print(json.dumps({"calibrate": shot, "turn": t, "yaw": y}), flush=True)
        good = [(t, y) for t, y in pts if y is not None]
        if len(good) < 2:
            sys.exit(f"FAIL LOUD: calibration {shot}: under two readable yaws {pts}")
        n = len(good); mx = sum(t for t, _ in good) / n; my = sum(y for _, y in good) / n
        a = sum((t - mx) * (y - my) for t, y in good) / sum((t - mx) ** 2 for t, _ in good); b = my - a * mx
        if abs(a) < 0.2:
            sys.exit(f"FAIL LOUD: calibration {shot}: the skeleton barely turns the head (slope {a:.2f}); {pts}")
        cal[shot] = {"points": pts, "a": round(a, 4), "b": round(b, 3),
                     "turn_for_target": round((TARGET * (1 if a > 0 else -1) - b) / a, 1)}
    CAL.write_text(json.dumps(cal, indent=1)); print(json.dumps(cal), flush=True)


def turn_for(cal, shot, want):
    """Skeleton turn for a measured yaw of `want` (signed)."""
    return (want - cal[shot]["b"]) / cal[shot]["a"]


def check_rows(rows_path):
    """repose_check.py on the cast held-count file, read only (the pairs never write to it)."""
    r = subprocess.run([PY, str(HERE.parent / "repose_check.py"), str(rows_path)], capture_output=True, text=True)
    print("cast held-count file:", r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "", flush=True)
    if r.returncode:
        print(r.stdout + r.stderr, flush=True); sys.exit(r.returncode)


def label(rec):
    """Skeleton-confounded: the re-posed render never turned (final |yaw| under the band), so the pair has no gain to
    measure, whatever its prompt shift. Non-monotonic: the retry asked for more turn and got less (or the other side)."""
    ys = [x["row"]["yaw"] for x in rec["reposed"] if x["row"] and x["row"].get("yaw") is not None]
    rec["skeleton_confounded"] = bool(ys) and abs(ys[-1]) < BAND[0]
    tr = rec["reposed"]
    rec["non_monotonic"] = (len(tr) == 2 and len(ys) == 2 and abs(tr[1]["turn"]) > abs(tr[0]["turn"])
                            and (abs(ys[1]) < abs(ys[0]) or ys[1] * ys[0] < 0))
    rec.setdefault("retry", "recorded before the retry field")
    return rec


def pair_row(rec):
    """The pair's own re-posed anchor, scored under the flat rule for the record. It does NOT count toward the
    11-held stop (owner 04:58): a held pair still yields yaw and ArcFace and still enters the fit unless
    prompt-confounded, so it is a measurement, not a cast anchor. Written to pair_rows.jsonl, never the cast file."""
    L = rec["live"]; rp = rec["reposed"][-1]["row"] if rec["reposed"] else None
    bar = round(max(FLOOR, L["arc"]), 3)
    base = {"character": rec["character"], "anchor": rec["anchor"], "rule": "pair", "counts_toward_held_stop": False,
            "in_fit": rec["in_fit"], "arc_live": L["arc"]}
    if rp is None or rp.get("yaw") is None:
        return {**base, "state": "held_skipped",
                "reason": "gate 0 kept no re-posed render" if rp is None else "no single face read on the re-posed render"}
    yaw = rp["yaw"]; turned = BAND[0] <= abs(yaw) <= BAND[1]
    state = "kept" if turned and rp["arc"] >= bar else "held" if turned or abs(yaw) > BAND[1] else "frontal"
    return {**base, "state": state, "yaw": yaw, "yaw_live": L["yaw"], "arc": rp["arc"], "bar": bar, "gate_ok": True}


def run(rows_path):
    """rows_path is the cast held-count file: checked read-only at the start and the end, never written."""
    cal = json.loads(CAL.read_text()); done = []; fails_in_a_row = 0
    PROWS = OUT / "pair_rows.jsonl"; cast_before = pathlib.Path(rows_path).read_bytes(); check_rows(rows_path)
    # resume: a pair whose record is already in pairs.jsonl is not rendered again
    have = {(r["character"], r["anchor"]): r for r in map(json.loads, LOG.open())} if LOG.exists() else {}
    have_rows = {(r["character"], r["anchor"]) for r in map(json.loads, PROWS.open())} if PROWS.exists() else set()
    for cid, shot in PAIRS:
        if (f"CH{cid}", shot) in have:
            rec = label(have[(f"CH{cid}", shot)])   # labels recomputed in memory for records written before them
            if (rec["character"], shot) not in have_rows:
                with PROWS.open("a") as f:
                    f.write(json.dumps(pair_row(rec)) + "\n")
            print(f"RESUMED CH{cid} {shot} from pairs.jsonl (not rendered again)", flush=True)
            done.append(rec); fails_in_a_row = 0 if rec["framing_matched"] else fails_in_a_row + 1
            if fails_in_a_row >= 2:
                print("STOP: two consecutive pairs failed the framing match; report before going on", flush=True); sys.exit(4)
            continue
        c = character(cid); L = live(c, shot); W, H = SIZE[shot]; place = S.placement(L["box"], shot, (W, H))
        sign = 1.0 if (L["yaw"] >= 0 or abs(L["yaw"]) < 3) else -1.0
        rec = {"character": f"CH{cid}", "anchor": shot, "live": L, "sign": sign}
        # re-posed, one retry with the turn corrected
        t0 = t = turn_for(cal, shot, sign * TARGET); tries = []; retry = "not_needed"
        for k in (1, 2):
            r = render(c, shot, f"reposed-{k}", L["seed"], S.skeleton(t, place, shot, (W, H)))
            tries.append({"turn": round(t, 1), "row": r})
            if k == 2:
                break
            if r is None or r.get("yaw") is None:
                retry = "taken"; continue
            if BAND[0] <= abs(r["yaw"]) <= BAND[1]:
                if r["arc"] >= max(FLOOR, L["arc"]):
                    break
                if abs(r["yaw"]) - 3 < BAND[0]:
                    retry = "band_edge"; break       # easing 3 deg would leave the band: one identity draw
                t_new = t + (sign * (abs(r["yaw"]) - 3) - r["yaw"]) / cal[shot]["a"]
            else:
                t_new = t + (sign * TARGET - r["yaw"]) / cal[shot]["a"]
            if abs(t_new) > RETRY_CAP * abs(t0):
                retry = "cap"; rec["retry_turn_wanted"] = round(t_new, 1); break
            t = t_new; retry = "taken"
        rec["retry"] = retry
        rec["reposed"] = tries; rp = tries[-1]["row"]; rp_place = place
        # frontal control framed to the re-posed frame, then the low-yaw fallback
        ctl, matched = [], None
        if rp is not None and rp.get("box"):
            for kind, ang in (("frontal", 0.0), ("lowyaw", turn_for(cal, shot, sign * LOW[shot]))):
                pl = rp_place
                for k in (1, 2):
                    r = render(c, shot, f"{kind}-{k}", L["seed"], S.skeleton(ang, pl, shot, (W, H)))
                    ok, ratio, dy = (framed(rp["box"], r["box"], H) if r is not None and r.get("box") else (False, None, None))
                    ctl.append({"kind": kind, "turn": ang, "place": [round(v, 1) for v in pl], "row": r,
                                "framed": ok, "height_ratio": ratio, "dy": dy})
                    if ok:
                        matched = ctl[-1]; break
                    if r is not None and r.get("box"):   # rescale and shift to the re-posed face box for the second try
                        cx, cy, unit = pl; rb, cb = rp["box"], r["box"]
                        unit *= (rb[3] - rb[1]) / (cb[3] - cb[1]); cy += (rb[1] + rb[3]) / 2 - (cb[1] + cb[3]) / 2
                        pl = (cx, cy, unit)
                if matched:
                    break
        rec["controls"] = ctl; rec["framing_matched"] = matched is not None
        nk = render(c, shot, "noskel", L["seed"]); rec["noskel"] = nk
        # measures
        rec["prompt_shift"] = None if nk is None else round(nk["arc"] - L["arc"], 3)
        rec["prompt_confounded"] = rec["prompt_shift"] is not None and abs(rec["prompt_shift"]) > PROMPT_TOL
        if matched and rp is not None and rp.get("yaw") is not None and matched["row"].get("yaw") is not None:
            rec["drop"] = round(matched["row"]["arc"] - rp["arc"], 3)
            rec["gain"] = round(abs(rp["yaw"]) - abs(matched["row"]["yaw"]), 1)
        label(rec)
        rec["in_fit"] = bool(rec.get("drop") is not None and not rec["prompt_confounded"] and not rec["skeleton_confounded"]
                             and nk is not None)
        with LOG.open("a") as f:
            f.write(json.dumps(rec) + "\n")
        row = pair_row(rec)
        with PROWS.open("a") as f:
            f.write(json.dumps(row) + "\n")
        print(json.dumps({**{k: rec.get(k) for k in ("character", "anchor", "framing_matched", "drop", "gain", "prompt_shift",
                                                     "prompt_confounded", "skeleton_confounded", "retry", "in_fit")},
                          "pair_state": row["state"]}), flush=True)
        done.append(rec)
        if STOP_AFTER == f"CH{cid} {shot}":
            print(f"PLANNED STOP after CH{cid} {shot} (owner: check CH02 before CH03); rerun to resume", flush=True); sys.exit(8)
        fails_in_a_row = 0 if matched else fails_in_a_row + 1
        if fails_in_a_row >= 2:
            print("STOP: two consecutive pairs failed the framing match; report before going on", flush=True); sys.exit(4)
    fit = [(r["gain"], r["drop"]) for r in done if r["in_fit"]]
    out = {"pairs": len(done), "in_fit": len(fit)}
    if len(fit) >= 2:
        n = len(fit); mx = sum(g for g, _ in fit) / n; my = sum(d for _, d in fit) / n
        sxx = sum((g - mx) ** 2 for g, _ in fit); syy = sum((d - my) ** 2 for _, d in fit)
        sxy = sum((g - mx) * (d - my) for g, d in fit)
        slope = sxy / sxx if sxx else None; r = sxy / (sxx * syy) ** 0.5 if sxx and syy else None
        out.update({"slope_per_deg": None if slope is None else round(slope, 4), "per_10": None if slope is None else round(10 * slope, 3),
                    "r": None if r is None else round(r, 3),
                    "tracks": bool(slope is not None and r is not None and slope > 0.002 and r >= 0.62)})
        if slope is None or r is None:
            out["why_no_fit"] = "the gains (or the drops) do not vary across the pairs in the fit"
    else:
        out["why_no_fit"] = f"{len(fit)} pair(s) in the fit; two or more are needed"
    # re-specified fit (owner 2026-12-12): drop from live = skeleton offset + rate x gain. The offset is measured per pair
    # (control - live, the skeleton's own cost at 0 deg; it goes to 0 if the skeleton is fixed); the rate is fitted on the
    # control drop through the origin (a control cannot drop against itself). Bar for the ladder: control - rate x gain.
    per = []
    for r in done:
        if not r["in_fit"]:
            continue
        ctl = next(x for x in r["controls"] if x["framed"])["row"]; rp = r["reposed"][-1]["row"]; L = r["live"]
        per.append({"character": r["character"], "anchor": r["anchor"], "offset": round(ctl["arc"] - L["arc"], 3),
                    "drop": r["drop"], "gain": r["gain"], "rate_per_10": round(10 * r["drop"] / r["gain"], 4) if r["gain"] else None,
                    "drop_from_live": round(L["arc"] - rp["arc"], 3)})
    if per:
        num = sum(x["gain"] * x["drop"] for x in per); den = sum(x["gain"] ** 2 for x in per)
        rates = [x["rate_per_10"] for x in per if x["rate_per_10"] is not None]
        out["respec"] = {"rate_per_10": round(10 * num / den, 4) if den else None, "rate_min": min(rates), "rate_max": max(rates),
                         "rate_spread_x": round(max(rates) / min(rates), 1) if min(rates) > 0 else None,
                         "offset_mean": round(sum(x["offset"] for x in per) / len(per), 3), "pairs": per,
                         "note": "drop_from_live = -offset + rate x gain holds per pair by construction"}
    out["labels"] = [{k: r.get(k) for k in ("character", "anchor", "in_fit", "prompt_confounded", "skeleton_confounded",
                                             "non_monotonic", "retry")} for r in done]
    states = [json.loads(l)["state"] for l in PROWS.open()]
    held = sum(st in ("held", "held_skipped") for st in states)
    out["pair_states"] = {st: states.count(st) for st in sorted(set(states))}; out["pairs_held"] = held
    out["held_stop"] = held >= HELD_STOP
    (OUT / "fit.json").write_text(json.dumps(out, indent=1)); print("FIT", json.dumps(out), flush=True)
    if pathlib.Path(rows_path).read_bytes() != cast_before:
        sys.exit("FAIL LOUD: the cast held-count file changed during the pairs")
    check_rows(rows_path)
    if held >= HELD_STOP:
        print(f"STOP: {held} of {len(states)} pairs held (pre-registered stop at {HELD_STOP}): the fit fails as a whole; "
              "report before anchor 9", flush=True); sys.exit(7)


if __name__ == "__main__":
    {"calibrate": calibrate, "run": run}[sys.argv[1]](sys.argv[2])
