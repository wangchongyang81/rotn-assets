"""Self-test of turnsweep.py and the ladder's guard-3 bracket without a GPU: a stub common and a fake anchors.py at the
process boundary (as ladder_selftest.py), the real skeletons, pairs.py, ladder.py and repose_check.py code. Yaw responses
are set per character, seed and |turn| (in the turn's own direction). Usage: python turnsweep_selftest.py <mode>
  bothseeds  1. both seeds bracket: the live seed's bracket is used, the turn interpolated, the choice logged
  oneseed    2. only the second seed brackets: that seed, logged
  bistable   3. neither seed brackets: bistable in the summary; the ladder draws once, aims no draw 2, holds bistable
  clamp      4. the interpolated turn is over 60: clamped, logged
  floor      5. the interpolated turn is under 20: floored, logged
  unread     6. draw 1's yaw is unreadable: a reseed at the same turn; the sweep is not consulted
  gatefail   7. a sweep render fails gate 0: no file left, its row says fail, it is not in the bracket
  gatebist   8. the only point past 33 fails gate 0: the survivors sit on one side, bistable
  control    9. the ladder's draw 2 aims at the sweep's turn at its own seed (live + 1000) while the bracket came from the
                live seed; the control renders at the used draw's seed (draw 2's), not the bracket's seed
  summary   10. a summary row for every character swept, bistable included
  probe3    11. (owner, 09:5x) the diagnostic probe, three points at the live seed (the calibration turn, 38.75 in the
                stub; 60; 78), no sweep, no draw, no row in the cast file: CH14 turns; CH15 flat; CH16 sign reversal;
                CH17 low peak, turn-back (CH13's shape); CH18 peaks past 60 and turns back under 30 at 78 (the hole the
                third point closes); CH19 turns back from above the band; CH20 slow, under 30 at 60; CH21 unread at 60 and
                78 (gate 0), not typed; CH22 over the cap at the calibration turn, turns; CH23 drops 0.5 at 78, inside the
                tolerance, turns. A planned stop (ROTN_PROBE_UNTIL) before the first character exits 8 with nothing rendered.
                The first-point read at report (owner, 10:2x, revised 10:3x): in band at the first point, ladder; over
                38, cap; under 30 with a pair straddling 33, ladder re-aim up; frontal under 30 throughout. The live
                records: CH16, CH17, CH19 cap; CH14, CH15 frontal; CH18, CH20, CH21 ladder. turn_for_33: the second
                point lower (CH19, 44.69), a bracket past the first (CH10, 44.12), the origin pair (CH16 31.64), none.
                retype's file order pinned both ways
  down30    12. (owner, 11:3x) the down-probe: one render at 30 at the live seed per character, nothing in the cast
                file: in band, recoverable; under 30, pose control; over 38, cap at 30; gate 0 empty, not typed. A planned
                stop before the first character exits 8 with nothing rendered
Every mode: no live anchor touched, CH09's two rows unchanged in any cast file used."""
import sys, types, json, pathlib, importlib.util, os, tempfile
MODE = sys.argv[1]
os.environ["ROTN_PAIRS_SHOTS"] = "face-34"
HERE = pathlib.Path(__file__).resolve(); root = pathlib.Path(tempfile.mkdtemp()); os.chdir(root)
INV = {json.loads(l)["ch"][2:]: json.loads(l)["face-34"][0]
       for l in open(HERE.parents[3] / "handoff/agecheck/run2/yaw_inventory.jsonl")}
fake = types.ModuleType("common"); fake.ROOT = root
class FaceStub:
    def all(self, img):
        cid = img.path.split("/work/")[1][:2]
        return [types.SimpleNamespace(pose=[0, INV[cid]], bbox=[645, 450, 900, 780])]
fake.Face = FaceStub
def _open(p):
    m = types.SimpleNamespace(size=(1536, 1920), path=str(p)); m.convert = lambda mode: m; return m
fake.Image = types.SimpleNamespace(open=_open)
fake.character = lambda i: {"id": i, "name": f"c{i}"}
def cdir(c, *parts):
    d = root / "work" / f"{c['id']}-{c['name']}" / pathlib.Path(*parts); d.mkdir(parents=True, exist_ok=True); return d
fake.cdir = cdir
fake.__all__ = ["ROOT", "Face", "Image", "character", "cdir"]
sys.modules["common"] = fake
for cid in INV:
    d = root / "work" / f"{cid}-c{cid}" / "anchors"; d.mkdir(parents=True, exist_ok=True)
    (d / "anchors.json").write_text(json.dumps({"face-34": {"seed": 7000 + int(cid), "arc": 0.62}}))
sys.path.insert(0, str(HERE.parent))
spec = importlib.util.spec_from_file_location("pairs", str(HERE.parent / "pairs.py"))
P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P); sys.modules["pairs"] = P
spec = importlib.util.spec_from_file_location("turnsweep", str(HERE.parent / "turnsweep.py"))
TS = importlib.util.module_from_spec(spec); spec.loader.exec_module(TS); sys.modules["turnsweep"] = TS
spec = importlib.util.spec_from_file_location("ladder", str(HERE.parent / "ladder.py"))
LD = importlib.util.module_from_spec(spec); spec.loader.exec_module(LD)

L0 = lambda cid: 7000 + int(cid)   # the stub's live seed
# yaw in the turn's direction, per (character, seed offset 0 or 1000) as a function of |turn|; GATE: renders gate 0 empties
RESP, GATE = {}, set()
lin = lambda k, b=0.0: (lambda t: k * t + b)
step = lambda at, lo, hi: (lambda t: lo if t < at else hi)
if MODE == "bothseeds":
    RESP = {("04", 0): lin(0.7), ("04", 1000): lin(0.6)}            # 0.7: 42.2-52.2 straddles; 0.6: 52.2-60
elif MODE == "oneseed":
    RESP = {("04", 0): lin(0.15, 2.0), ("04", 1000): lin(0.6)}      # live seed stays under 15: no bracket there
elif MODE in ("bistable", "summary"):
    RESP = {("10", 0): lin(0.06), ("10", 1000): step(40.0, 2.0, 50.0)}   # under 33 throughout / over 33 throughout
    if MODE == "summary":
        RESP.update({("04", 0): lin(0.7), ("04", 1000): lin(0.6)})
elif MODE == "clamp":
    RESP = {("04", 0): lin(0.5), ("04", 1000): lin(0.5)}            # turns 50, 70: 25 / 35, 33 at 66: clamped 60
elif MODE == "floor":
    RESP = {("04", 0): lin(2.0), ("04", 1000): lin(2.0)}            # turns 10, 25: 20 / 50, 33 at 16.5: floored 20
elif MODE == "unread":
    RESP = {("04", 0): lin(0.7), ("04", 1000): lin(0.6)}
elif MODE == "gatefail":
    RESP = {("04", 0): lambda t: {42.2: 25.0, 52.2: 40.0, 60.0: 45.0}[t], ("04", 1000): lin(0.15)}
    GATE = {("04", 0, 52.2)}   # without it the bracket is 42.2-52.2; with it, 42.2-60
elif MODE == "gatebist":
    RESP = {("04", 0): lambda t: {42.2: 25.0, 52.2: 40.0, 60.0: 30.0}[t], ("04", 1000): lin(0.15)}
    GATE = {("04", 0, 52.2)}   # the only point past 33 goes; 25 and 30 sit under it
elif MODE == "probe3":
    pts = lambda a, b, c: (lambda t: a if t < 50 else b if t < 70 else c)   # the calibration turn, 60, 78
    RESP = {("14", 0): lin(0.8, 2.0), ("15", 0): lin(0.15), ("16", 0): pts(-2.4, 6.4, 10.0), ("17", 0): pts(28.5, 21.1, 15.0),
            ("18", 0): pts(25.0, 36.0, 28.0), ("19", 0): pts(33.0, 45.0, 40.0), ("20", 0): lin(0.4),
            ("21", 0): lin(0.8, 2.0), ("22", 0): lin(1.1), ("23", 0): pts(33.0, 40.0, 39.5)}
    GATE = {("21", 0, 60.0), ("21", 0, 78.0)}
elif MODE == "down30":   # owner (11:3x): one render at 30, the live seed
    RESP = {("24", 0): lambda t: 31.0, ("13", 0): lambda t: 22.0, ("15", 0): lambda t: 40.0, ("25", 0): lin(0.8)}
    GATE = {("25", 0, 30.0)}
elif MODE == "control":
    RESP = {("04", 0): lin(0.7), ("04", 1000): lin(0.7, 0.5)}   # draw 2 at 8004 lands in band at the sweep's turn

calls, deleted = [], []
def fake_anchors(c, shot, lab, env):
    tag = lab.split("/")[-1]; seed = int(env["ROTN_ANCHOR_SEED"]); posed = "ROTN_ANCHOR_POSE" in env
    calls.append((c["id"], tag, seed, round(fake_anchors.turn, 1)))
    cid = c["id"]; t = fake_anchors.turn; at = round(abs(t), 1); off = seed - L0(cid)
    d = cdir(c, *lab.split("/")); img = d / "face-34.png"; img.write_text("x")
    if (cid, off, at) in GATE:   # anchors.py deletes what gate 0 turns down
        img.unlink(); deleted.append((cid, seed, at)); return None, (1536, 1920)
    if tag.startswith(("frontal", "lowyaw")):
        yaw = 0.8 * abs(t) * (1 if t >= 0 else -1)
    elif MODE == "unread" and tag == "draw-1":
        return {"arc": 0.7, "yaw": None, "box": None, "covered": 0.6, "age_est": 33}, (1536, 1920)
    elif (cid, off) in RESP:
        yaw = RESP[(cid, off)](at) * (1 if t >= 0 else -1)
    else:
        yaw = (0.8 * abs(t) + 2.0) * (1 if t >= 0 else -1)
    arc = 0.80 - 0.003 * abs(yaw)
    return {"arc": round(arc, 3), "yaw": round(yaw, 1), "box": [645, 450, 900, 780], "covered": 0.6, "age_est": 33}, (1536, 1920)
orig = P.S.skeleton
def spy(t, place, shot, size):
    fake_anchors.turn = t; return orig(t, place, shot, size)
P.S.skeleton = spy; P._anchors = fake_anchors
cast = root / "rows.jsonl"; cast.write_bytes((HERE.parents[3] / "handoff/agecheck/run2/repose_rows.jsonl").read_bytes())
ch09 = cast.read_bytes()
P.calibrate(str(cast)); n_cal = len(calls)
P.LAB_ROOT = "lab/sweep"; P.TIMING = TS.OUT / "timing.jsonl"
consulted = []
_ls = TS.latest_summary
def spy_ls(cid):
    consulted.append(cid); return _ls(cid)
TS.latest_summary = spy_ls

def sweep(cid, turns):
    return TS.sweep(cid, turns)
def rows_of(cid):
    return [r for r in map(json.loads, TS.LOG.open()) if r["character"] == f"CH{cid}" and r["kind"] == "render"]
def ladder(cid):
    P.LAB_ROOT = "lab/ladder"; P.TIMING = LD.OUT / "timing.jsonl"; consulted.clear()
    rec, row = LD.anchor(cid, False)
    with cast.open("a") as f:
        f.write(json.dumps(row) + "\n")
    P.check_rows(cast)
    return rec, row
sign04 = TS.sign_for(P.live(P.character("04"), "face-34")); sign10 = TS.sign_for(P.live(P.character("10"), "face-34"))
S = [42.2, 52.2, 60.0]

if MODE == "bothseeds":
    s = sweep("04", S)
    assert s["chosen_seed"] == L0("04") and s["seed_choice"] == "both_seeds_bracket_live_seed_used", s
    b = s["per_seed"][str(L0("04"))]["bracket"]; (ta, ya), (tb, yb) = b["pair"]   # yaws as read (0.1 deg)
    want = ta + (33 - ya) * (tb - ta) / (yb - ya); assert abs(ya - 29.5) < 0.06 and abs(yb - 36.5) < 0.06, b
    assert b["pair"][0][0] == 42.2 and b["pair"][1][0] == 52.2 and abs(s["turn_interpolated"] - want) < 0.02, (s, want)
    assert s["per_seed"][str(L0("04") + 1000)]["bracket"]["pair"][0][0] == 52.2 and s["how"] == "interpolated"
    assert abs(s["turn"] - sign04 * round(want, 1)) < 0.06 and len(rows_of("04")) == 6, s
if MODE == "oneseed":
    s = sweep("04", S)
    assert s["per_seed"][str(L0("04"))]["bracket"] is None and s["chosen_seed"] == L0("04") + 1000, s
    assert s["seed_choice"] == "bracket_at_second_seed_only" and not s["bistable"], s
if MODE == "bistable":
    s = sweep("10", [44.7, 47.2, 49.7])
    assert s["bistable"] and s["chosen_seed"] is None and s["turn"] is None and s["route"].startswith("pose control"), s
    rec, row = ladder("10")   # draw 1 at the calibration turn reads 0.06 x 42 = 2.5: out of band, no bracket
    assert len(rec["draws"]) == 1 and rec["retry"] == "bistable" and rec["bistable"] == "bistable_no_bracket", rec
    assert row["state"] == "held" and row["hold_type"] == "hold:bistable" and row["hold_reason"] == "bistable_no_bracket"
    assert row["route"].startswith("pose control") and row["sweep"]["bistable"] and row["reaim_turn"] is None, row
    assert not [c for c in calls if c[1] == "draw-2"], "a draw 2 was aimed for a bistable character"
if MODE == "clamp":
    s = sweep("04", [50.0, 70.0])
    assert abs(s["turn_interpolated"] - 66.0) < 0.02 and abs(s["turn"]) == 60.0 and s["how"] == "interpolated_clamped_60", s
if MODE == "floor":
    s = sweep("04", [10.0, 25.0])
    assert abs(s["turn_interpolated"] - 16.5) < 0.02 and abs(s["turn"]) == 20.0 and s["how"] == "interpolated_floored_20", s
if MODE == "unread":
    s = sweep("04", S); assert not s["bistable"]
    rec, row = ladder("04")
    d = rec["draws"]; assert d[1]["aim"] == "same_turn_reseed_yaw_unreadable" and d[1]["turn"] == d[0]["turn"], d
    assert rec["retry"] == "redraw_unreadable" and "sweep" not in rec and "04" not in consulted, (rec["retry"], consulted)
if MODE == "gatefail":
    s = sweep("04", S)
    r = [x for x in rows_of("04") if x["seed"] == L0("04") and abs(x["turn"]) == 52.2][0]
    assert r["gate"] == "fail" and r["yaw"] is None and r["arc"] is None, r
    assert not (root / "work/04-c04/lab/sweep/face-34" / f"sweep-s{L0('04')}-t52.2" / "face-34.png").exists(), "a gate-0 image stayed"
    assert ("04", L0("04"), 52.2) in deleted and [L0("04"), r["turn"]] in s["gate_failed"], s
    b = s["per_seed"][str(L0("04"))]; assert [abs(p[0]) for p in b["points"]] == [42.2, 60.0], b
    assert [p[0] for p in b["bracket"]["pair"]] == [42.2, 60.0] and s["chosen_seed"] == L0("04"), s
    assert abs(s["turn_interpolated"] - (42.2 + 8 * 17.8 / 20)) < 0.02, s
if MODE == "gatebist":
    s = sweep("04", S)
    assert s["bistable"] and all(v["bracket"] is None for v in s["per_seed"].values()), s
    assert [L0("04"), sign04 * 52.2] in s["gate_failed"], s
if MODE == "control":
    s = sweep("04", S); assert s["chosen_seed"] == L0("04"), s   # the bracket comes from the live seed
    rec, row = ladder("04")   # draw 1 at 42.2 reads 0.7 x 42.2 = 29.5: out of band; draw 2 at the sweep's turn
    d = rec["draws"]; assert len(d) == 2 and d[1]["seed"] == L0("04") + 1000 and d[1]["turn"] == s["turn"], d
    assert d[1]["aim"].startswith("reaim_sweep_interpolated_seed_7004_both_seeds"), d[1]["aim"]
    assert d[1]["in_band"] and rec["selected"] == 1 and row["seed"] == L0("04") + 1000 and row["turn"] == s["turn"], row
    ctl = [c for c in calls if c[0] == "04" and c[1].startswith(("frontal", "lowyaw"))]
    assert ctl and all(c[2] == L0("04") + 1000 for c in ctl), ctl   # the used draw's seed, not the bracket's 7004
    assert all(c[3] == 0.0 for c in ctl if c[1].startswith("frontal")), ctl   # a turned control is not a control
    assert row["sweep"]["chosen_seed"] == L0("04") and row["reaim_turn"] == s["turn"], row
if MODE == "probe3":
    os.environ["ROTN_PROBE_UNTIL"] = "00:00"
    try:
        TS.probe_run("CH14"); code = None
    except SystemExit as e:
        code = e.code
    assert code == 8 and len(calls) == n_cal, (code, len(calls) - n_cal)
    del os.environ["ROTN_PROBE_UNTIL"]
    ids = [f"CH{n}" for n in range(14, 24)]
    TS.probe_run(*ids)
    sm = {r["character"]: r for r in map(json.loads, TS.LOG.open()) if r["kind"] == "summary"}
    assert list(sm) == ids and all(r["stage"] == "probe3" for r in sm.values()), list(sm)
    assert len(calls) - n_cal == 30 and not [c for c in calls[n_cal:] if not c[1].startswith("probe3")], calls[n_cal:]
    want = {"CH14": (False, "turns"), "CH15": (True, "flat"), "CH16": (True, "sign_reversal"),
            "CH17": (True, "low_peak_turn_back"), "CH18": (True, "turn_back_after_band"), "CH19": (True, "turn_back_after_band"),
            "CH20": (True, "slow_under_30"), "CH21": (None, "unread"), "CH22": (False, "turns"), "CH23": (False, "turns")}
    for c, (b, shp) in want.items():
        assert (sm[c]["falls_back"], sm[c]["shape"]) == (b, shp), (c, sm[c])
    assert [abs(t) for t in sm["CH14"]["probe"]["turns"]][1:] == [60.0, 78.0], sm["CH14"]["probe"]
    assert sm["CH16"]["how"] == "probe_under_30_at_60" and sm["CH17"]["how"] == "probe_under_30_at_60", (sm["CH16"], sm["CH17"])
    assert sm["CH18"]["how"] == "probe_under_30_at_78" and sm["CH18"]["probe"]["turn_back"], sm["CH18"]   # past 60: 78 catches it
    assert sm["CH19"]["how"] == "probe_turn_back" and sm["CH19"]["probe"]["under_30"] == [], sm["CH19"]
    assert sm["CH21"]["probe"]["gate"] == ["pass", "fail", "fail"] and ("21", 7021, 60.0) in deleted, sm["CH21"]
    assert "over_cap_at_calibration_turn" in sm["CH22"]["probe"]["flags"] and sm["CH23"]["probe"]["turn_back"] == [], sm["CH23"]
    assert all(r["installed"] is False for r in sm.values())
    # owner (10:2x): the first-point read at report. Over 38 at the calibration turn: cap; bistable under 30 throughout: frontal
    rep = {c: sm[c]["at_report"]["type"] for c in ids}
    # revised 10:3x: in band at the first point is ladder (CH14, CH19, CH21, CH23); under 30 with a pair straddling 33 is
    # ladder, re-aim up (CH18: 25 then 36); CH20 (peak 31.2, no straddle) stays bistable
    assert rep == {"CH14": "ladder", "CH15": "frontal", "CH16": "frontal", "CH17": "frontal", "CH18": "ladder",
                   "CH19": "ladder", "CH20": "bistable", "CH21": "ladder", "CH22": "cap", "CH23": "ladder"}, rep
    assert sm["CH22"]["at_report"]["route"] == "ladder re-entry at the estimated turn", sm["CH22"]["at_report"]
    assert sm["CH22"]["at_report"]["turn_how"] == "proportional_from_probe_turn" and sm["CH22"]["at_report"]["turn"] < 38.75
    assert sm["CH18"]["at_report"]["turn_how"] == "line_through_probe_points" and 38.75 < sm["CH18"]["at_report"]["turn"] < 60
    # the live records (10:1x): CH16 and CH17 over the cap at the calibration turn; CH14 and CH15 under 30 throughout
    live = {"CH14": [19.7, 19.6, 18.9], "CH15": [27.5, 23.8, 21.2], "CH16": [44.0, 64.0, 54.9], "CH17": [42.3, 57.5, 8.4]}
    got = {c: TS.type_at_report(a) for c, a in live.items()}
    assert {c: g["type"] for c, g in got.items()} == {"CH14": "frontal", "CH15": "frontal", "CH16": "cap", "CH17": "cap"}, got
    assert got["CH16"]["why"] == "probe_over_cap_first_point_44" and got["CH17"]["hold_type"] == "hold:cap", got
    assert TS.type_at_report([38.0, 40.0, 40.5])["type"] == "ladder"      # 38 is in band: ladder at the calibration turn
    assert TS.type_at_report([38.0, 31.0, 30.5])["turn"] == 42.18         # in band, then turns back: still the first point
    # the owner's re-types (10:3x) on the live records, the calibration turn 42.18
    lv = {"CH18": [37.0, 5.7, 11.7], "CH19": [40.1, -10.3, -22.2], "CH20": [29.2, 50.2, 12.5], "CH21": [37.3, 44.2, 45.8]}
    g = {c: TS.type_at_report(a) for c, a in lv.items()}
    assert (g["CH18"]["type"], g["CH18"]["turn"]) == ("ladder", 42.18), g["CH18"]                       # in band at 37.0
    assert (g["CH19"]["type"], g["CH19"]["turn"], g["CH19"]["turn_how"]) == ("cap", 44.69, "second_lower_line_through_probe_points"), g["CH19"]
    assert (g["CH20"]["type"], g["CH20"]["turn"], g["CH20"]["turn_how"]) == ("ladder", 45.4, "line_through_probe_points"), g["CH20"]
    assert g["CH21"]["type"] == "ladder" and got["CH16"]["turn"] == 31.64 and got["CH17"]["turn"] == 32.91, (g, got)
    # owner (10:5x): the bracket width on every estimate; the age-climb class; cap rows read age at the re-aimed turn, and
    # those re-entering past the calibration turn (age unmeasured there) go to the age pass first
    ag = {"CH16": ([44.0, 64.0, 54.9], [30, 32, 39]), "CH17": ([42.3, 57.5, 8.4], [29, 29, 31]),
          "CH19": ([40.1, -10.3, -22.2], [30, 32, 33]), "CH22": ([44.8, 18.3, 21.8], [30, 43, 35])}
    w = {c: TS.type_at_report(a, age=y) for c, (a, y) in ag.items()}
    assert [w[c]["bracket_width"] for c in ag] == [42.18, 42.18, 17.82, 17.82], w
    assert [w[c]["age_climb"] for c in ag] == [9, 2, 3, 13] and [w[c]["age_climb_class"] for c in ag] == [True, False, False, True], w
    assert all(w[c]["type"] == "cap" and w[c]["age_read_required"] for c in ag), w
    assert [w[c]["age_pass_first"] for c in ag] == [False, False, True, True] and w["CH22"]["turn"] == 50.11, w
    assert "age_pass_first" not in g["CH18"] and g["CH18"]["bracket_width"] is None and g["CH20"]["bracket_width"] == 17.82, g
    assert TS.turn_for_33([(42.18, -3.3), (44.7, 43.8)])[2] == [[42.18, -3.3], [44.7, 43.8]]   # CH10's window: 2.52 wide
    # turn_for_33, both branches and the fallback. CH10: the run-3 draw (-3.3 along: +3.3 the wrong way at -42.2) and the
    # live-seed sweep (44.7 43.8, 47.2 42.4, 49.7 41.5): a narrow window, between 42.18 and 44.7, not 42.18 x 33 / 3.3
    t10 = TS.turn_for_33([(42.18, -3.3), (44.7, 43.8), (47.2, 42.4), (49.7, 41.5)])
    assert t10[:2] == (44.12, "line_through_probe_points") and t10[2] == [[42.18, -3.3], [44.7, 43.8]], t10
    assert TS.turn_for_33([(42.18, 3.3), (44.7, 43.8)])[0] == 44.03                    # read as +3.3, the owner's 44.0
    assert TS.turn_for_33([(42.18, 40.1), (60.0, -10.3)])[1] == "second_lower_line_through_probe_points"   # not 34.7
    assert TS.turn_for_33([(42.18, 44.0), (60.0, 64.0)])[:2] == (31.64, "proportional_from_probe_turn")   # the bracket is 0..42.18
    assert TS.turn_for_33([(42.18, 19.7), (60.0, 19.6), (78.0, 18.9)]) == (None, "no_bracket", None)
    # sweep_turns: a bracket is aimed between its turns; the proportional form only without one
    assert TS.sweep_turns(42.18, 40.1, -10.3) == ([38.69, 44.69, 50.69], "second_lower_line_through_probe_points")
    assert TS.sweep_turns(42.18, 3.3, 43.8)[1] == "line_through_probe_points"          # proportional would be 421.8: outside
    assert TS.sweep_turns(42.18, 20.0, 25.0)[1] == "proportional_fallback_no_bracket"
    assert TS.sweep_turns(42.18, -2.4, -6.4)[1] == "probe_turn_unread_fixed_30_t_60"
    log = root / "probe-run.log"   # the live PROBE lines for CH14-CH17; TS.LOG holds the stub's CH14-CH23 summaries
    log.write_text("".join(f'PROBE {json.dumps({"character": c, "bistable": True, "sub_shape": "x", "along": a})}\n'
                           for c, a in live.items()) + "noise line\n")
    import io, contextlib
    def rt_of(*files):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            TS.retype(*map(str, files))
        return {r["character"]: r for r in map(json.loads, buf.getvalue().splitlines())}
    # stub order pinned (10:3x): the file read last wins per character. Summaries then log: the live records win for
    # CH14-CH17; log then summaries: the stub's. Both orders are asserted so a change to either regresses loudly.
    rt = rt_of(TS.LOG, log)
    assert {c: rt[c]["type"] for c in ("CH14", "CH15", "CH16", "CH17")} == \
        {"CH14": "frontal", "CH15": "frontal", "CH16": "cap", "CH17": "cap"}, rt
    assert rt["CH16"]["falls_back"] is True and len(rt) == 10 and rt["CH22"]["type"] == "cap", rt
    assert rt["CH23"]["type"] == "ladder" and rt["CH16"]["along"] == [44.0, 64.0, 54.9], rt
    rs = rt_of(log, TS.LOG)
    assert {c: rs[c]["type"] for c in ("CH14", "CH15", "CH16", "CH17")} == \
        {"CH14": "ladder", "CH15": "frontal", "CH16": "frontal", "CH17": "frontal"}, rs
    assert rs["CH16"]["along"] == [-2.4, 6.4, 10.0] and len(rs) == 10, rs
    assert cast.read_bytes() == ch09, "the probe wrote to the cast file"
if MODE == "down30":
    os.environ["ROTN_PROBE_UNTIL"] = "00:00"
    try:
        TS.down_run("CH24"); code = None
    except SystemExit as e:
        code = e.code
    assert code == 8 and len(calls) == n_cal, (code, len(calls) - n_cal)
    del os.environ["ROTN_PROBE_UNTIL"]
    TS.down_run("CH24", "CH13", "CH15", "CH25")
    sm = {r["character"]: r for r in map(json.loads, TS.LOG.open()) if r["kind"] == "summary"}
    assert list(sm) == ["CH24", "CH13", "CH15", "CH25"] and all(r["stage"] == "down30" for r in sm.values()), sm
    assert [c[1] for c in calls[n_cal:]] == [f"down30-s{L0(c)}-t30" for c in ("24", "13", "15", "25")], calls[n_cal:]
    assert all(abs(c[3]) == 30.0 and c[2] == L0(c[0]) for c in calls[n_cal:]), calls[n_cal:]   # the live seed, 30 deg
    assert {c: (r["along"], r["type"]) for c, r in sm.items()} == {"CH24": (31.0, "recoverable"), "CH13": (22.0, "pose_control"),
                                                                   "CH15": (40.0, "cap_at_30"), "CH25": (None, None)}, sm
    assert sm["CH24"]["route"] == "ladder at 30" and sm["CH25"]["gate"] == "fail" and ("25", 7025, 30.0) in deleted, sm
    assert all(r["installed"] is False for r in sm.values()) and cast.read_bytes() == ch09, "the down-probe wrote a row"
if MODE == "summary":
    sweep("04", S); sweep("10", [44.7, 47.2, 49.7])
    sm = [r for r in map(json.loads, TS.LOG.open()) if r["kind"] == "summary"]
    assert [r["character"] for r in sm] == ["CH04", "CH10"] and not sm[0]["bistable"] and sm[1]["bistable"], sm
    for r in sm:
        for k in ("seeds", "per_seed", "chosen_seed", "turn", "how", "bistable", "gate_failed"):
            assert k in r, (k, r)
    rr = [r for r in map(json.loads, TS.LOG.open()) if r["kind"] == "render"]
    assert len(rr) == 12 and all(set(r) >= {"seed", "turn", "yaw", "arc", "age_est", "covered", "gate"} for r in rr), len(rr)
assert cast.read_bytes().startswith(ch09), "CH09's rows changed"
assert not list(root.glob("work/*/anchors/face-34-*")), "a live anchor was touched"
print("OK", MODE, "| renders", len(calls) - n_cal, "| lab only, CH09's rows untouched")
