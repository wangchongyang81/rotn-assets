"""The eight re-pose pairs (handoff/PLAN-clothed.md step 5): skeleton build, then CH00-CH03, face-34 and body-34.

Per pair, all at the live anchor's seed, with the shot's own prompt and lock, through anchors.py in lab mode:
  re-posed   skeleton turned to the target (33 deg; runs 1-8: 37.5); one retry if yaw misses 30-38 (runs 1-8: 30-45) or
             the arc is under its bar: a re-draw at the same turn with a new seed (live seed + 1000). Both draws are
             recorded; the pair uses the best in-band draw and records the selection effect. Runs 3-8 corrected or eased
             the turn instead. Controls are rendered at the used draw's seed.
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
Calibration check (owner 2026-12-12, after a flat 2.0/1.8/-0.6 passed as "positive"): every turn must read a yaw, turn 25
must read at least 10 deg, and 25 < 40 < 55 strictly; flat or non-monotonic stops before any pair (FAIL LOUD).
CH02 character fix (owner 2026-12-12): her skeleton is drawn as if her anchor were re-cropped to a face box of 0.22 of the
frame height (scaled about the face box's own centre), when her live share is more than 5% off 0.22; she has her own
calibration (calibration-CH02.json, at her seeds and her placement) and her pairs need it. Every live record carries its
face share and centre share of the frame.
Negative yaw (CH03, live -20.2): the turn for a negative target mirrors the positive one, turn(-y) = -turn(y), since the
skeleton for -t is the mirror of the skeleton for t; the fitted line extended through zero would have asked -60.1 for
-37.5 on face-34, past the calibrated 25-55.

  calibrate  python pairs.py calibrate <rows.jsonl> [character id, default 00]
  probe      python pairs.py probe <rows.jsonl> <character id> <shot> <turn> [turn ...]
  run        python pairs.py run <rows.jsonl>   (needs the calibration file; CH02 needs hers)
  fit        python pairs.py fit <rows.jsonl>   (rewrites fit.json from pairs.jsonl and carried.jsonl; renders nothing)
Body pairs (owner, after run 8's probe) run only where the character's own body-34 calibration passes, probes at its seed
and scale included (own_body_cal); otherwise the pair is skipped, listed in fit.json, never escalated per character.
carried.jsonl (beside pairs.jsonl) holds pairs from an earlier skeleton scale: they enter the rate fit with provisional
offsets (size cancels in the rate) and are never resumed or counted as held.
Size test: size_ratio is always recorded; size_floor_applied marks a control the 8 px floor passed and the 5% would not.
ROTN_PAIRS_STOP_AFTER takes a comma-separated list of pairs ("CH00 body-34,CH01 body-34"): a planned stop (exit 8) after
each; a rerun resumes past it.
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
LAB_ROOT = "lab/pairs"; TIMING = OUT / "timing.jsonl"   # the face ladder (ladder.py) points these at its own places
SIZE = {"face-34": (1024, 1280), "body-34": (1024, 1536)}
# owner (after run 8): yaw capped at 38 (past it CH00 read 0.538, CH01 0.484) and the target is 33, not mid-band (at 30
# half the tries miss low and the retry overshoots onto the shelf). Was (30, 45) and 37.5 for runs 1-8.
BAND, TARGET = (30.0, 38.0), 33.0
# owner (after run 8): the cast rate is 0.032 per 10 deg, set from two new-scale face pairs (0.025, 0.032; 1.3x apart),
# chosen because it is permissive: it over-predicts the drop below the target (CH01 lost 0.001 at 29.3 deg against a predicted
# 0.094), and over-prediction lowers the control-based bar, so its errors are false keeps, not false holds that burn the
# 11-stop. The model is linear and calibrated only at the target; the data is a shelf, then a cliff. It derives entirely
# from pairs that were held.
CAST_RATE_PER_10 = 0.032
REDRAW_SEED_STEP = 1000   # the retry is a re-draw at the same turn with the live seed + this (owner, after run 8)
# low-yaw fallback target per shot (owner 04:58): face 12 deg; body 30 deg, because on body-34 a 12 deg target maps to
# turn 33, inside the step between turn 25 (-4.4) and turn 40 (30.5) where the small head ignores the skeleton
LOW = {"face-34": 12.0, "body-34": 30.0}
RETRY_CAP = 1.5   # runs 3-8 only: a turn-correcting retry was capped at 1.5x the base turn ("cap"); the re-draw keeps the turn
CARRIED = OUT / "carried.jsonl"   # pairs from an earlier skeleton scale: in the rate fit only (offsets provisional)
STOP_AFTER = {x.strip() for x in os.environ.get("ROTN_PAIRS_STOP_AFTER", "").split(",") if x.strip()}   # planned stops (exit 8)
RECROP = {"02": 0.22}   # owner 2026-12-12: CH02's skeleton drawn as for a face box of 0.22 of the frame height (live 0.305 face-34)
RECROP_TOL = 0.05       # a live share within 5% of the target is left as it is
CAL_MIN_25 = 10.0       # calibration: turn 25 must read at least this many degrees
HELD_STOP = 6   # pre-registered (owner 04:58): six or more of the eight pairs held -> the fit fails as a whole; stop before anchor 9
FRAME_H, FRAME_Y, PROMPT_TOL, FLOOR = 0.05, 0.05, 0.06, 0.55
# ROTN_PAIRS_SHOTS (owner 2026-12-12, after run 5): e.g. "face-34" runs and calibrates the face pairs alone while the body
# question is open. A calibration file keeps the shots it already holds and updates only the shots calibrated.
SHOTS = tuple(x.strip() for x in os.environ.get("ROTN_PAIRS_SHOTS", "face-34,body-34").split(",") if x.strip())
assert SHOTS and set(SHOTS) <= {"face-34", "body-34"}, SHOTS
CHARS = tuple(x.strip() for x in os.environ.get("ROTN_PAIRS_CHARS", "00,01,02,03").split(",") if x.strip())   # e.g. "03"
PAIRS = [(cid, shot) for cid in ("00", "01", "02", "03") for shot in ("face-34", "body-34") if shot in SHOTS and cid in CHARS]
SIZE_TOL = 0.05   # owner 2026-12-12 (after run 6): the validation test is the face box, control height against asked height
# Owner (after run 7): the size test needs a floor for small faces. The tolerance is the larger of 5% of the asked height and
# SIZE_FLOOR_PX canvas pixels, so on a small box a few pixels of detector jitter cannot fail it. 8 px is 5% of 160 px: the
# floor only bites for asked heights under 160 px (CH03 body-34, 129 px). Not measured: a parameter, recorded as such.
SIZE_FLOOR_PX = 8.0
NOISE_DROP = 0.006   # owner (after run 7): a drop under this is inside the noise band; its rate is not read as a rate
# Body turns narrowed to what the probe supports (owner 2026-12-12, after the probe): CH00 body-34 read 17.0, 28.1, 28.7,
# 33.9 at turns 25, 40, 45, 50 and snapped back to 2.7 at 55. Body pairs live at turn 50 (yaw 33.9, coverage 0.567): it
# is their base turn, and no retry may go past it.
CAL_TURNS = {"face-34": (25.0, 40.0, 55.0), "body-34": (25.0, 40.0, 50.0)}
BASE_TURN = {"body-34": 50.0}
MAX_TURN = {"body-34": 50.0}   # runs 6-8 only (a retry past it was refused); the re-draw never changes the turn
COVERED = 0.45   # common.Outfit.COVERED, the outfit coverage bar a kept anchor must reach (loose read, as anchors.py)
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
    f = fs[0]; box = to_canvas([float(v) for v in f.bbox], im.size, shot); H = SIZE[shot][1]
    return {"seed": row["seed"], "arc": row["arc"], "yaw": round(float(f.pose[1]), 1),
            "box": box, "master_box": [round(float(v), 1) for v in f.bbox],
            "face_share": round((box[3] - box[1]) / H, 3), "centre_share": round((box[1] + box[3]) / 2 / H, 3)}


def asked_h(L, rc):
    """The face-box height the skeleton asks for, in canvas pixels: the live box's, or the re-crop's drawn box."""
    b = rc["box_drawn"] if rc and rc.get("applied") else L["box"]
    return b[3] - b[1]


def place_for(cid, L, shot):
    """Skeleton placement from the live face box; for a re-cropped character (RECROP) the box is first scaled about its own
    centre to the target share of the frame height. Returns (placement, recrop record or None)."""
    W, H = SIZE[shot]; b = L["box"]; h = b[3] - b[1]; share = h / H; tgt = RECROP.get(cid)
    if tgt is None or abs(share / tgt - 1) <= RECROP_TOL:
        return S.placement(b, shot, (W, H)), (None if tgt is None else {"share_live": round(share, 3), "target": tgt,
                                                                         "applied": False, "why": "within 5% of the target"})
    k = tgt * H / h; cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2; hw, hh = (b[2] - b[0]) / 2 * k, h / 2 * k
    nb = [round(v, 1) for v in (cx - hw, cy - hh, cx + hw, cy + hh)]
    return S.placement(nb, shot, (W, H)), {"share_live": round(share, 3), "target": tgt, "applied": True, "scale": round(k, 3),
                                           "box_drawn": nb}


def cal_path(cid, seed=None):
    """The character's calibration file; one made at a seed other than the live anchor's goes to its own file
    (calibration-CH02-s7011.json), which the pairs never read."""
    if seed is not None:
        return OUT / f"calibration-CH{cid}-s{seed}.json"
    return CAL if cid == "00" else OUT / f"calibration-CH{cid}.json"


def cal_for(cid):
    """CH00's calibration for every character, except one re-cropped (RECROP), who must have her own."""
    p = cal_path(cid) if cid in RECROP else CAL
    if not p.exists():
        sys.exit(f"FAIL LOUD: CH{cid} needs {p.name} (python pairs.py calibrate <rows> {cid}) before her pairs")
    return json.loads(p.read_text())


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
    lab = f"{LAB_ROOT}/{shot}/{tag}"
    env = {**os.environ, "ROTN_ANCHOR_OUT": lab, "ROTN_ANCHOR_SEED": str(seed)}
    env.pop("ROTN_ANCHOR_POSE", None)
    if pose is not None:
        p = cdir(c, *lab.split("/")) / "pose.png"; pose.save(p); env["ROTN_ANCHOR_POSE"] = str(p)
    stale = cdir(c, *lab.split("/")) / "anchors-partial.json"
    if stale.exists():   # an earlier run's row must never stand in for a render gate 0 emptied
        stale.unlink()
    t0 = time.time()
    row, master_size = _anchors(c, shot, lab, env)
    with TIMING.open("a") as f:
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


def calibrate(rows_path, cid="00"):
    """Skeleton build: one character (CH00 by default) at her live seeds and her placement, skeleton turns 25/40/55 deg,
    per shot; measured yaw against turn. Checked before it is written: see cal_check."""
    seed_over = os.environ.get("ROTN_CAL_SEED")   # owner (after run 7): CH02 at a second seed; its own file, never read by the pairs
    seed_over = int(seed_over) if seed_over else None; path = cal_path(cid, seed_over)
    c = character(cid); old = json.loads(path.read_text()) if path.exists() else {}
    cal = {k: v for k, v in old.items() if k not in SHOTS}
    for shot in SHOTS:
        L = live(c, shot); place, rc = place_for(cid, L, shot); pts = []; seed = seed_over or L["seed"]
        for t in CAL_TURNS[shot]:
            tag = f"cal-{int(t)}" if seed_over is None else f"cal-{int(t)}-s{seed}"
            r = render(c, shot, tag, seed, S.skeleton(t, place, shot, SIZE[shot]))
            y = None if r is None or r.get("yaw") is None else r["yaw"]
            pts.append([t, y]); print(json.dumps({"calibrate": shot, "turn": t, "yaw": y}), flush=True)
        cal_check(f"CH{cid} {shot}", pts)
        good = [(t, y) for t, y in pts if y is not None]
        n = len(good); mx = sum(t for t, _ in good) / n; my = sum(y for _, y in good) / n
        a = sum((t - mx) * (y - my) for t, y in good) / sum((t - mx) ** 2 for t, _ in good); b = my - a * mx
        if abs(a) < 0.2:
            sys.exit(f"FAIL LOUD: calibration {shot}: the skeleton barely turns the head (slope {a:.2f}); {pts}")
        cal[shot] = {"points": pts, "a": round(a, 4), "b": round(b, 3),
                     "turn_for_target": round((TARGET - b) / a, 1), "live": L, "recrop": rc,
                     "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "skeleton_scale": round(S.SCALE, 4), "seed": seed}
    path.write_text(json.dumps(cal, indent=1)); print(json.dumps(cal), flush=True)


def cal_check(what, pts):
    """Owner 2026-12-12: every turn reads; the first (turn 25) reads at least 10 deg; the readings rise strictly with the
    turn (25 < 40 < 55 for the turns in CAL_TURNS). Flat or non-monotonic stops."""
    ys = [y for _, y in pts]
    if any(y is None for y in ys):
        sys.exit(f"FAIL LOUD: calibration {what}: a turn read no yaw {pts}")
    if ys[0] < CAL_MIN_25:
        sys.exit(f"FAIL LOUD: calibration {what}: flat, turn 25 reads {ys[0]} (needs at least {CAL_MIN_25}); {pts}")
    if not all(a < b for a, b in zip(ys, ys[1:])):
        sys.exit(f"FAIL LOUD: calibration {what}: non-monotonic {pts}")


def probe(rows_path, cid, shot, *turns):
    """Owner 2026-12-12 (after run 5): renders at the given skeleton turns, recording yaw, coverage, age read and ArcFace.
    A turn "lives" if gate 0 kept the render, its |yaw| is at least the band's 30 and its coverage at least 0.45: a turn that
    passes yaw and fails coverage does not live. Writes probe-CH<id>-<shot>-s<seed>-x<scale>.json, merged by turn with
    earlier probes there; writes no calibration (own_body_cal reads the probes beside it)."""
    c = character(cid); L = live(c, shot); place, rc = place_for(cid, L, shot); out = []
    seed = int(os.environ.get("ROTN_PROBE_SEED", L["seed"]))   # a second seed (owner: turn 55 again at another seed)
    for t in map(float, turns):
        r = render(c, shot, f"probe-{t:g}-s{seed}-x{S.SCALE:.3f}", seed, S.skeleton(t, place, shot, SIZE[shot]))
        rec = {"turn": t, "torso": round(0.7 * t, 1), "gap": round(0.3 * t, 1), "seed": seed,
               "skeleton_scale": round(S.SCALE, 4), "kept": r is not None}
        if r is not None:
            rec.update({k: r.get(k) for k in ("yaw", "covered", "age_est", "under20", "arc", "box")})
        rec["yaw_ok"] = bool(r is not None and r.get("yaw") is not None and abs(r["yaw"]) >= BAND[0])
        rec["coverage_ok"] = bool(r is not None and r.get("covered") is not None and r["covered"] >= COVERED)
        rec["lives"] = rec["yaw_ok"] and rec["coverage_ok"]; out.append(rec); print(json.dumps(rec), flush=True)
    path = probe_path(cid, shot, seed)   # merged by turn with earlier probes at this seed and scale (a re-probed turn is replaced)
    old = {x["turn"]: x for x in json.loads(path.read_text())["probes"]} if path.exists() else {}
    old.update({x["turn"]: x for x in out}); out = [old[t] for t in sorted(old)]
    res = {"character": f"CH{cid}", "anchor": shot, "live": L, "recrop": rc, "probes": out,
           "living_turns": [x["turn"] for x in out if x["lives"]]}
    path.write_text(json.dumps(res, indent=1)); print("PROBE", json.dumps(res["living_turns"]), flush=True)


def probe_path(cid, shot, seed):
    return OUT / f"probe-CH{cid}-{shot}-s{seed}-x{S.SCALE:.3f}.json"


def own_body_cal(cid):
    """Owner (after run 8's probe): body pairs only where the character's own calibration passes; no per-character
    escalation. Turnability is per character (CH00's body falls back to frontal past turn 50; CH03's turned at 50). The
    series is her own body-34 calibration plus every probe of hers at the same seed and scale, by turn; it passes under
    the calibration check's rules (every turn reads, the first at least 10 deg, strictly rising).
    Returns (passes, why, series)."""
    p = cal_path(cid)
    if not p.exists() or "body-34" not in json.loads(p.read_text()):
        return False, f"no own body-34 calibration ({p.name})", []
    cb = json.loads(p.read_text())["body-34"]
    if abs(cb.get("skeleton_scale", 1.0) - S.SCALE) > 1e-4:
        return False, f"own body-34 calibration at skeleton scale {cb.get('skeleton_scale', 1.0)}", []
    pts = {t: y for t, y in cb["points"]}; pp = probe_path(cid, "body-34", cb.get("seed", cb["live"]["seed"]))
    if pp.exists():
        pts.update({x["turn"]: x.get("yaw") for x in json.loads(pp.read_text())["probes"]})
    series = [[t, pts[t]] for t in sorted(pts)]; ys = [y for _, y in series]
    if any(y is None for y in ys):
        return False, "a turn read no yaw", series
    if ys[0] < CAL_MIN_25:
        return False, f"flat (first turn reads {ys[0]})", series
    if not all(a < b for a, b in zip(ys, ys[1:])):
        return False, "non-monotonic", series
    return True, "passes", series


def turn_for(cal, shot, want):
    """Skeleton turn for a measured yaw of `want` (signed). Calibrated on positive turns; a negative target takes the
    mirrored turn, -turn(|want|), since the skeleton for -t is the mirror image of the skeleton for t."""
    s = 1.0 if want >= 0 else -1.0
    return s * (abs(want) - cal[shot]["b"]) / cal[shot]["a"]


def check_rows(rows_path):
    """repose_check.py on the cast held-count file, read only (the pairs never write to it)."""
    r = subprocess.run([PY, str(HERE.parent / "repose_check.py"), str(rows_path)], capture_output=True, text=True)
    print("cast held-count file:", r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "", flush=True)
    if r.returncode:
        print(r.stdout + r.stderr, flush=True); sys.exit(r.returncode)


def offset_bound(rec):
    """Owner (after run 8): a control that came out larger than asked reads high, so its offset is an upper bound on the
    skeleton's cost (the true offset is at or below it); one that came out smaller gives a lower bound. None when the size
    test passed (the offset is a value) or was not made."""
    r = rec.get("size_ratio")
    if r is None or rec.get("size_ok"):
        return None
    return "upper" if r > 1 else "lower"


def chosen(rec):
    """The re-posed draw the pair uses: the selected one (owner, after run 8: best in-band draw of two), else the last try
    (records before the re-draw had no selection)."""
    tr = rec["reposed"]
    return tr[rec["selected"]] if rec.get("selected") is not None and tr else (tr[-1] if tr else None)


def label(rec):
    """Skeleton-confounded: the re-posed render never turned (final |yaw| under the band), so the pair has no gain to
    measure, whatever its prompt shift. Non-monotonic: the retry asked for more turn and got less (or the other side)."""
    ys = [x["row"]["yaw"] for x in rec["reposed"] if x["row"] and x["row"].get("yaw") is not None]
    ch = chosen(rec); y = ch["row"]["yaw"] if ch and ch["row"] and ch["row"].get("yaw") is not None else None
    rec["skeleton_confounded"] = bool(ys) and y is not None and abs(y) < BAND[0]
    tr = rec["reposed"]
    rec["non_monotonic"] = (len(tr) == 2 and len(ys) == 2 and abs(tr[1]["turn"]) > abs(tr[0]["turn"])
                            and (abs(ys[1]) < abs(ys[0]) or ys[1] * ys[0] < 0))
    rec.setdefault("retry", "recorded before the retry field")
    return rec


def pair_row(rec):
    """The pair's own re-posed anchor, scored under the flat rule for the record. It does NOT count toward the
    11-held stop (owner 04:58): a held pair still yields yaw and ArcFace and still enters the fit unless
    prompt-confounded, so it is a measurement, not a cast anchor. Written to pair_rows.jsonl, never the cast file."""
    L = rec["live"]; ch = chosen(rec); rp = ch["row"] if ch else None
    bar = round(max(FLOOR, L["arc"]), 3)
    base = {"character": rec["character"], "anchor": rec["anchor"], "rule": "pair", "counts_toward_held_stop": False,
            "in_fit": rec["in_fit"], "arc_live": L["arc"]}
    if rp is None or rp.get("yaw") is None:
        return {**base, "state": "held_skipped",
                "reason": "gate 0 kept no re-posed render" if rp is None else "no single face read on the re-posed render"}
    yaw = rp["yaw"]; turned = BAND[0] <= abs(yaw) <= BAND[1]
    cov = rp.get("covered"); cov_ok = cov is not None and cov >= COVERED   # the anchor rule's outfit coverage bar
    state = ("kept" if turned and rp["arc"] >= bar and cov_ok else "held" if turned or abs(yaw) > BAND[1] else "frontal")
    return {**base, "state": state, "yaw": yaw, "yaw_live": L["yaw"], "arc": rp["arc"], "bar": bar, "gate_ok": True,
            "covered": cov, "coverage_ok": cov_ok, "age_est": rp.get("age_est")}


def write_fit(done):
    """The fit over the finished pairs and the carried ones; writes fit.json and returns (held, number of pair rows)."""
    # owner (after run 7): pairs from an earlier skeleton scale stay in the fit for the rate (size cancels in the rate);
    # their offsets are provisional. They sit in carried.jsonl: never resumed, never in pair_rows or the held count.
    carried = []
    if CARRIED.exists():
        for c in map(json.loads, CARRIED.open()):
            c = label(c); c["carried"] = True; c["offset_provisional"] = True; carried.append(c)
    pool = done + carried
    fit = [(r["gain"], r["drop"]) for r in pool if r["in_fit"]]
    have = {(r["character"], r["anchor"]) for r in done}; skipped = []
    for cid, shot in PAIRS:   # body pairs not run because her own calibration does not pass (the same check as run's)
        if shot == "body-34" and (f"CH{cid}", shot) not in have:
            ok, why, series = own_body_cal(cid)
            if not ok:
                skipped.append({"character": f"CH{cid}", "anchor": shot, "why": why, "series": series})
    out = {"pairs": len(done), "carried": len(carried), "in_fit": len(fit), "skipped_body": skipped}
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
    for r in pool:
        if not r["in_fit"]:
            continue
        ctl = next(x for x in r["controls"] if x["framed"])["row"]; rp = chosen(r)["row"]; L = r["live"]
        per.append({"character": r["character"], "anchor": r["anchor"], "offset": round(ctl["arc"] - L["arc"], 3),
                    "offset_provisional": r.get("offset_provisional", True), "size_ratio": r.get("size_ratio"),
                    "offset_bound": None if r.get("carried") else offset_bound(r),
                    "skeleton_scale": r.get("skeleton_scale", 1.0), "carried": r.get("carried", False),
                    "size_floor_applied": r.get("size_floor_applied"),
                    "drop": r["drop"], "gain": r["gain"], "rate_per_10": round(10 * r["drop"] / r["gain"], 4) if r["gain"] else None,
                    "drop_in_noise": abs(r["drop"]) < NOISE_DROP,
                    "drop_from_live": round(L["arc"] - rp["arc"], 3)})
    if per:
        # Owner (after run 7): the fit does not converge, so per-pair rates and their range are the result.
        # Owner (after run 8's CH00 face): the rate is scale-dependent (CH00 face 0.022 at scale 1.0, 0.032 at 1/1.2), so
        # carried old-scale pairs are biased low. They stay for the spread; the pooled figure is new-scale only, and the one
        # with them is labelled a floor. No cast rate is set here: the owner sets it from the new-scale pairs.
        def pooled(xs):
            num = sum(x["gain"] * x["drop"] for x in xs); den = sum(x["gain"] ** 2 for x in xs)
            return round(10 * num / den, 4) if den else None
        new = [x for x in per if not x["carried"]]
        rates = [x["rate_per_10"] for x in per if x["rate_per_10"] is not None]
        nrates = [x["rate_per_10"] for x in new if x["rate_per_10"] is not None]
        out["respec"] = {"rate_range_per_10": [min(rates), max(rates)],
                         "rate_range_new_scale_per_10": [min(nrates), max(nrates)] if nrates else None,
                         "new_scale_pairs_in_fit": len(new), "carried_pairs_in_fit": len(per) - len(new),
                         "cast_rate_per_10": CAST_RATE_PER_10,
                         "cast_rate_note": "set by the owner (after run 8), not computed here: the largest new-scale face "
                                           "rate, permissive; linear, calibrated only at the target and over-predicting "
                                           "below it; derived entirely from held pairs",
                         "pooled_new_scale_per_10_not_a_rate": pooled(new),
                         "pooled_with_carried_per_10_floor": pooled(per),
                         "rate_min": min(rates), "rate_max": max(rates),
                         "rate_spread_x": round(max(rates) / min(rates), 1) if min(rates) > 0 else None,
                         "offset_mean": round(sum(x["offset"] for x in per) / len(per), 3),
                         "offset_mean_valid": (round(sum(x["offset"] for x in per if not x["offset_provisional"])
                                                     / sum(not x["offset_provisional"] for x in per), 3)
                                               if any(not x["offset_provisional"] for x in per) else None),
                         "note_rate": "control and re-posed share the skeleton's scale, so size cancels within a pair; "
                                      "the rate itself depends on the scale, and carried (scale 1.0) rates are biased low",
                         "pairs": per,
                         "note": "drop_from_live = -offset + rate x gain holds per pair by construction"}
    out["labels"] = [{**{k: r.get(k) for k in ("character", "anchor", "in_fit", "prompt_confounded", "skeleton_confounded",
                                                "non_monotonic", "retry")}, "carried": r.get("carried", False)} for r in pool]
    prows = OUT / "pair_rows.jsonl"; states = [json.loads(l)["state"] for l in prows.open()] if prows.exists() else []
    held = sum(st in ("held", "held_skipped") for st in states)
    out["pair_states"] = {st: states.count(st) for st in sorted(set(states))}; out["pairs_held"] = held
    out["held_stop"] = held >= HELD_STOP
    (OUT / "fit.json").write_text(json.dumps(out, indent=1)); print("FIT", json.dumps(out), flush=True)
    return held, len(states)


def run(rows_path):
    """rows_path is the cast held-count file: checked read-only at the start and the end, never written."""
    cal_for("00"); done = []; fails_in_a_row = 0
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
        if shot == "body-34":
            ok, why, series = own_body_cal(cid)
            if not ok:
                print(f"SKIP CH{cid} {shot}: her own calibration does not pass ({why}) {series}; body pairs only where it does",
                      flush=True)
                continue
        cal = json.loads(cal_path(cid).read_text()) if shot == "body-34" else cal_for(cid)
        if shot not in cal:
            sys.exit(f"FAIL LOUD: CH{cid} {shot}: the calibration file holds no {shot} calibration")
        if abs(cal[shot].get("skeleton_scale", 1.0) - S.SCALE) > 1e-4:
            sys.exit(f"FAIL LOUD: CH{cid} {shot}: calibrated at skeleton scale {cal[shot].get('skeleton_scale', 1.0)}, "
                     f"running at {S.SCALE:.4f}; re-calibrate")
        c = character(cid); L = live(c, shot); W, H = SIZE[shot]; place, rc = place_for(cid, L, shot)
        sign = 1.0 if (L["yaw"] >= 0 or abs(L["yaw"]) < 3) else -1.0
        rec = {"character": f"CH{cid}", "anchor": shot, "live": L, "sign": sign, "recrop": rc,
               "calibration": cal_path(cid).name if (cid in RECROP or shot == "body-34") else CAL.name,
               "skeleton_scale": round(S.SCALE, 4)}
        # re-posed (owner, after run 8): the retry is a re-draw at the same turn with a new seed; a reseed, not a yaw effect.
        # Both draws are recorded; the pair uses the best in-band draw (higher ArcFace), and the selection effect (its ArcFace
        # minus the first draw's) is recorded beside it. Records before run 9 corrected or eased the turn instead.
        t = sign * BASE_TURN[shot] if shot in BASE_TURN else turn_for(cal, shot, sign * TARGET)
        tries = []; retry = "not_needed"
        for k, sd in ((1, L["seed"]), (2, L["seed"] + REDRAW_SEED_STEP)):
            r = render(c, shot, f"reposed-{k}", sd, S.skeleton(t, place, shot, (W, H)))
            ok_yaw = r is not None and r.get("yaw") is not None and BAND[0] <= abs(r["yaw"]) <= BAND[1]
            tries.append({"turn": round(t, 1), "seed": sd, "row": r, "in_band": ok_yaw})
            if k == 1 and ok_yaw and r["arc"] >= max(FLOOR, L["arc"]):
                break
            retry = "redraw" if k == 1 else retry
        inb = [i for i, x in enumerate(tries) if x["in_band"]]
        sel = max(inb, key=lambda i: tries[i]["row"]["arc"]) if inb else len(tries) - 1
        rec["retry"] = retry; rec["reposed"] = tries; rec["selected"] = sel
        a0, a1 = (tries[0]["row"] or {}).get("arc"), (tries[sel]["row"] or {}).get("arc")
        rec["selection_effect"] = round(a1 - a0, 3) if a0 is not None and a1 is not None else None
        rp = tries[sel]["row"]; rp_place = place; rp_seed = tries[sel]["seed"]
        # frontal control framed to the re-posed frame, then the low-yaw fallback
        ctl, matched = [], None
        if rp is not None and rp.get("box"):
            for kind, ang in (("frontal", 0.0), ("lowyaw", turn_for(cal, shot, sign * LOW[shot]))):
                pl = rp_place
                for k in (1, 2):
                    r = render(c, shot, f"{kind}-{k}", rp_seed, S.skeleton(ang, pl, shot, (W, H)))   # the used draw's seed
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
        if matched and matched["row"].get("arc") is not None:
            rec["offset"] = round(matched["row"]["arc"] - L["arc"], 3)   # the skeleton's own cost at the control's angle
        if matched and matched["row"].get("box"):   # validation: does the control land at the asked size (share of the frame)?
            cb = matched["row"]["box"]; ah = asked_h(L, rc); rec["size_ratio"] = round((cb[3] - cb[1]) / ah, 3)
            rec["size_asked_px"] = round(ah, 1); rec["size_diff_px"] = round((cb[3] - cb[1]) - ah, 1)
            rec["size_tol_px"] = round(max(SIZE_TOL * ah, SIZE_FLOOR_PX), 1)
            rec["size_ok"] = abs(rec["size_diff_px"]) <= rec["size_tol_px"]
            # owner (after run 7): the ratio is recorded even when the pixel floor, not the 5%, decides the gate
            rec["size_ratio_ok"] = abs(rec["size_ratio"] - 1) <= SIZE_TOL
            rec["size_floor_applied"] = rec["size_ok"] and not rec["size_ratio_ok"]
        # the offset cannot separate the skeleton's cost from a size gain: it is valid only when the control landed at size
        rec["offset_provisional"] = not rec.get("size_ok", False)
        rec["offset_bound"] = offset_bound(rec)
        label(rec)
        rec["in_fit"] = bool(rec.get("drop") is not None and not rec["prompt_confounded"] and not rec["skeleton_confounded"]
                             and nk is not None)
        with LOG.open("a") as f:
            f.write(json.dumps(rec) + "\n")
        row = pair_row(rec)
        with PROWS.open("a") as f:
            f.write(json.dumps(row) + "\n")
        print(json.dumps({**{k: rec.get(k) for k in ("character", "anchor", "framing_matched", "offset", "drop", "gain", "prompt_shift",
                                                     "prompt_confounded", "skeleton_confounded", "retry", "selected",
                                                     "selection_effect", "in_fit")},
                          "pair_state": row["state"]}), flush=True)
        done.append(rec)
        if f"CH{cid} {shot}" in STOP_AFTER:
            print(f"PLANNED STOP after CH{cid} {shot}; rerun to resume", flush=True); sys.exit(8)
        fails_in_a_row = 0 if matched else fails_in_a_row + 1
        if fails_in_a_row >= 2:
            print("STOP: two consecutive pairs failed the framing match; report before going on", flush=True); sys.exit(4)
    held, nrows = write_fit(done)
    if pathlib.Path(rows_path).read_bytes() != cast_before:
        sys.exit("FAIL LOUD: the cast held-count file changed during the pairs")
    check_rows(rows_path)
    if held >= HELD_STOP:
        print(f"STOP: {held} of {nrows} pairs held (pre-registered stop at {HELD_STOP}): the fit fails as a whole; "
              "report before anchor 9", flush=True); sys.exit(7)


def fit(rows_path=None):
    """Rewrite fit.json from pairs.jsonl and carried.jsonl alone: no render, no pair row written (owner, after run 7:
    the old-scale pairs stay in the rate fit). rows_path is accepted for run.sh's calling convention and not read."""
    order = {(f"CH{cid}", shot): i for i, (cid, shot) in enumerate(PAIRS)}   # the run's order, so the two agree
    recs = [label(r) for r in map(json.loads, LOG.open())] if LOG.exists() else []
    write_fit(sorted(recs, key=lambda r: order.get((r["character"], r["anchor"]), len(order))))


if __name__ == "__main__":
    {"calibrate": calibrate, "run": run, "probe": probe, "fit": fit}[sys.argv[1]](*sys.argv[2:])
