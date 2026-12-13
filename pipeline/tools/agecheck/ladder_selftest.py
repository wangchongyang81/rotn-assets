"""Self-test of ladder.py without a GPU: a stub common and a fake anchors.py at the process boundary (as pairs_selftest.py),
the real skeletons, pairs.py code and repose_check.py. Live yaws are the yaw inventory's. Usage:
python ladder_selftest.py normal|heldstop|resume
  normal    31 anchors run (CH09's row is already in the cast file); the first three re-draw for the seed test (recovery
            0.003: one draw); CH05's first draw is emptied by gate 0 (re-draw); CH06's first draw overshoots to 40 (re-draw,
            the in-band one used); CH07 has neither draw (held_skipped); CH14 and CH27 take the exception rule; CH17 (live
            -29.4) turns to -33; CH08 reads age 25 and is kept, flagged, not gated
  heldstop  every anchor under its bar: the 8th held (CH09's two counted) stops the run to report, exit 9
  third     the third-draw anchors (CH07, CH08, CH22, CH33) render three draws, judged on the mean: CH08 kept on the
            mean (age 25, flagged); CH22's best-of-two clears the bar, its mean does not (held, mean_of_three_under_bar);
            CH33's third draw swings 0.08 (held, draw_unstable, though its mean clears); CH07 has no draw (held_skipped,
            predicted). The run goes on to the 8th held and stops to report (exit 9)
  reaim     re-aim guards (owner, 07:50), per-character yaw responses: CH06 (1.0 x turn) overshoots past 38 and re-aims
            to 33 (kept); CH10 (0.3) reads under 15 with no sweep: bistable, no draw 2 (held, hold:bistable); CH11 (0.6)
            re-aims proportionally (kept); CH12 (0.5) re-aims past 60, clamped (kept); CH13's re-aimed draw overshoots past 38
            (held, over_cap_after_reaim); CH22 (0.6, tight) re-aims draw 2, draw 3 at draw 2's turn, mean over draws 2 and 3
            only; CH33 (0.6, tight; draw 2 six under) re-aims draw 3 from draw 2, clamped at 60
            guard 7: CH14 (1.9) reads far past the band, the re-aim falls under 20 and is floored there (kept);
            guard 8: CH15's first draw has no yaw read, a reseed at the same turn, no re-aim (kept)
  tripwire  CH03, CH04 and CH05 (0.45 x turn) stay under 30 after the correction (clamped at 60): three hold:frontal in the
            first five anchors this process renders, exit 11 after CH05
  diagstop  new-scale pairs for CH00 and CH01 read 6 deg above the ladder at its turn: exit 10 after CH01
  reenter   (owner, 09:0x) pass 1: CH03, CH04 and CH10 read 0.3 x turn, held bistable (no sweep); a planned stop at CH11.
            Pass 2, with sweep summaries (CH03 a bracket, CH04 and CH10 bistable): CH04 and CH10 are retyped hold:bistable
            with no render (route logged, out of the ladder); CH03 re-enters first, aims draw 2 at her sweep turn, is kept;
            then CH11 on. Each new row names the row it replaces; the count goes 6 -> 5. Nothing from CH00 to CH10 but CH03
            renders again
  resume    ROTN_LADDER_LIMIT=2: a planned stop after two anchors (exit 8); the rerun renders neither again
  probe     (owner, 09:2x) sweep-before-draw-1 from CH12: CH12 (0.3 x turn) reads under 30 at 60, bistable, no draw, no
            control; CH13 (0.6) turns, its sweep centres on the line through the probe points, draw 2 kept; CH14 (1.0)
            centres proportionally; CH15's probe at 60 is turned down by gate 0, typed on the calibration turn and 78 (turns), swept, kept; CH16 reads 40
            at the probe and 45 at the sweep, no bracket at either seed: bistable_no_bracket, no draw; CH17's draw 2 is
            turned down by gate 0, a reseed at the same turn (seed + 2000), kept; CH22 and CH33 draw three at the bracket
            turn. No draw 1 from CH12 on but the two mean-of-three anchors; nothing before CH12 is probed. 5 held, done
  resume12  the real cast file after run 4 (8 held): the ladder skips CH00 to CH11 (no retype, no re-entry again) and starts
            at CH12 on the probe; CH12 and CH13 read under 30 at 60: bistable, no draw; 10 held, the stop (exit 9) after CH13
  phase6    (owner, 11:3x) ladder phase 6 from the real cast file after run 5 (10 held): the 15 planned anchors in order
            (in band, re-aim up, cap) at the record's turns, no draw 1, draw 2 at + 1000 (a reseed at + 2000 on gate 0),
            CH01 and CH22 three draws, a frontal control at the used seed, age_pass_first on CH19, CH10, CH22; all kept,
            CH10 and CH01 replace their old rows, 9 held after
  phase6hold the same, CH16 lands over the cap: held hold:cap with its next aim logged, and the phase goes on (phase count,
            owner: the 10 earlier held rows are set aside; a cap hold after a planned draw does not stop it); all 15 rows
  phase6b   (owner, 12:5x) the rerun from the real cast file after phase 6 (21 lines): CH18, CH21, CH27, CH30 skipped,
            CH20 on in PHASE6 order, then the re-aims CH18 36.53, CH30 60 (clamped from 64.74, logged), CH21 34.71 last,
            each at live seed + 1000 and replacing its phase-6 row; CH27 (kept) not re-aimed; all land at 33, all kept
  phase6btrip the rerun, CH20, CH23 and CH01 read frontal: 3 hold:frontal in the first 5 the rerun renders (exit 11)
  phase7    (owner, 14:1x) six re-aims from the real cast file after phase 6b (35 lines): CH16, 31, 19, 10, 21, 22 in
            order, each replacing its held row; CH22 three draws, the rest one at the phase-6 seed; CH01 and CH26 not run
  phase7trip phase 7, CH16, CH31 and CH19 read frontal: 3 hold:frontal in the first 5 (exit 11)
  phase7like phase 7, CH16, CH31 and CH19 land in band over the bar at coverage 0.40: three hold:likeness, which do not
            count toward the 3-identity stop; the phase runs all six (owner, after phase 7)
  phase7triplike phase 7, CH16, CH31 and CH19 read 20 at coverage 0.40: typed hold:likeness (the floor case), and the
            tripwire still reads them frontal (exit 11)
  phase6ident the same, CH18, CH21 and CH27 fall far under their controls: the 3rd hold:identity of the phase stops it
            (repose_check exit 3) after CH27; the 10 earlier held rows do not count toward it
  Old modes run with the probe off (PROBE_FROM 99), the five-anchor tripwire window and the stop at 8, as written.
In every mode the cast file keeps CH09's two rows byte for byte, and every row it holds passes repose_check.py."""
import sys, types, json, pathlib, importlib.util, os, tempfile
MODE = sys.argv[1]
os.environ["ROTN_PAIRS_SHOTS"] = "face-34"
if MODE == "resume": os.environ["ROTN_LADDER_LIMIT"] = "2"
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
spec = importlib.util.spec_from_file_location("ladder", str(HERE.parent / "ladder.py"))
LD = importlib.util.module_from_spec(spec); spec.loader.exec_module(LD)
if MODE not in ("probe", "resume12", "phase6", "phase6hold", "phase6ident", "phase6b", "phase6btrip", "phase7", "phase7trip", "phase7like", "phase7triplike"): LD.PROBE_FROM, LD.TRIP_N, LD.HOLD_REPORT = 99, 5, 8   # the old modes, as written
calls = []
def fake_anchors(c, shot, lab, env):
    tag = lab.split("/")[-1]; seed = int(env["ROTN_ANCHOR_SEED"]); posed = "ROTN_ANCHOR_POSE" in env
    calls.append((c["id"], tag, seed))
    t = fake_anchors.turn; cid = c["id"]; redraw = seed >= 8000
    if MODE == "reenter" and not getattr(fake_anchors, "pass2", False) and cid in ("03", "04", "10") and tag.startswith("draw"):
        return {"arc": 0.75, "yaw": round(0.3 * t, 1), "box": [645, 450, 930, 780], "covered": 0.6, "age_est": 33}, (1536, 1920)
    if MODE == "reenter" and getattr(fake_anchors, "pass2", False) and cid == "03" and tag == "draw-1":
        return {"arc": 0.75, "yaw": round(1.03 * t, 1), "box": [645, 450, 930, 780], "covered": 0.6, "age_est": 33}, (1536, 1920)   # over the cap, as her real draw 1
    if tag == "draw-1" and cid == "05": return None, (1536, 1920)          # gate 0 kept nothing
    if tag.startswith("draw") and cid == "07": return None, (1536, 1920)   # neither draw
    yaw = (0.8 * abs(t) + 2.0) * (1 if t >= 0 else -1)
    if cid == "06" and tag.startswith("draw"): yaw = 1.03 * t   # overshoots past the 38 cap; the re-aim lands it at 33
    K = {"10": 0.3, "11": 0.6, "12": 0.5, "13": 1.05, "14": 1.9, "22": 0.6, "33": 0.6}
    if MODE == "tripwire" and cid in ("03", "04", "05") and tag.startswith("draw"):
        yaw = 0.45 * t
    if MODE == "reaim" and cid == "15" and tag == "draw-1":
        return {"arc": 0.7, "yaw": None, "box": None, "covered": 0.6, "age_est": 33}, (1536, 1920)
    if MODE == "reaim" and cid in K and tag.startswith("draw"):
        yaw = K[cid] * t + (8.0 if cid == "13" and tag == "draw-2" else -6.0 if cid == "33" and tag == "draw-2" else 0.0) * (1 if t >= 0 else -1)
    if MODE == "resume12" and cid in ("12", "13"): yaw = 0.3 * t
    if MODE in ("phase6", "phase6hold", "phase6ident", "phase6b", "phase6btrip", "phase7", "phase7trip", "phase7like", "phase7triplike") and tag.startswith("draw"):   # every planned turn lands at 33
        yaw = 33.0 * (1 if t >= 0 else -1)
        if MODE == "phase6hold" and cid == "16": yaw = 41.0 * (1 if t >= 0 else -1)   # the origin bracket overshoots
        if cid == "23" and tag == "draw-2": return None, (1536, 1920)                   # gate 0: a reseed at + 2000
        if MODE == "phase6btrip" and cid in ("20", "23", "01"): yaw = 20.0 * (1 if t >= 0 else -1)   # frontal
        if MODE in ("phase7trip", "phase7triplike") and cid in ("16", "31", "19"): yaw = 20.0 * (1 if t >= 0 else -1)   # frontal
    if MODE == "probe":
        if cid == "15" and tag.startswith("probe") and abs(t) == 60: return None, (1536, 1920)   # gate 0 turns it down
        if cid == "17" and tag == "draw-2": return None, (1536, 1920)
        yaw = {"12": 0.3 * t, "13": 0.6 * t, "14": 1.0 * t}.get(cid, yaw)
        if cid == "16" and tag.startswith(("probe", "sweep")): yaw = (40.0 if tag.startswith("probe") else 45.0) * (1 if t >= 0 else -1)
    arc = 0.80 - 0.003 * abs(yaw) + (0.003 if redraw else 0)   # a drop under the cast rate: kept
    if (MODE == "heldstop" or (MODE == "phase6ident" and cid in ("18", "21", "27"))) and tag.startswith("draw"): arc -= 0.06   # the turned draws fall far under the control
    if MODE == "third" and cid == "22" and tag in ("draw-2", "draw-3"): arc -= 0.03   # best clears, mean does not
    if MODE == "third" and cid == "33" and tag == "draw-3": arc += 0.08                # swings: draw-unstable
    if MODE == "third" and cid in ("10", "11", "12") and tag.startswith("draw"): arc -= 0.06   # CH33 is the 8th held
    age = 25 if cid == "08" and tag.startswith("draw") else 33
    box = [430, 300, 600, 520]
    cov = 0.40 if MODE in ("phase7like", "phase7triplike") and cid in ("16", "31", "19") and tag.startswith("draw") else 0.6   # under 0.45
    return {"arc": round(arc, 3), "yaw": round(yaw, 1), "box": [v * 1.5 for v in box], "covered": cov, "age_est": age}, (1536, 1920)
orig = P.S.skeleton
def spy(t, place, shot, size):
    fake_anchors.turn = t; return orig(t, place, shot, size)
P.S.skeleton = spy; P._anchors = fake_anchors
cast = root / "rows.jsonl"; cast.write_bytes((HERE.parents[3] / "handoff/agecheck/run2/repose_rows.jsonl").read_bytes())
ch09 = cast.read_bytes()
P.calibrate(str(cast)); n_cal = len(calls)
if MODE == "resume12":
    cast.write_bytes((HERE.parents[3] / "handoff/agecheck/run2/ladder/rows-after-run4.jsonl").read_bytes())
    assert cast.read_bytes().startswith(ch09)
if MODE in ("phase6", "phase6hold", "phase6ident", "phase6b", "phase6btrip", "phase7", "phase7trip", "phase7like", "phase7triplike"):   # the real cast file after run 5: 17 lines, 10 held
    cast.write_bytes((HERE.parents[3] / "handoff/agecheck/run2/ladder"
                      / ("rows-after-phase6b.jsonl" if MODE.startswith("phase7") else "rows-after-phase6.jsonl" if MODE.startswith("phase6b")
                         else "rows-after-run5.jsonl")).read_bytes())
    assert cast.read_bytes().startswith(ch09)
if MODE == "diagstop":   # new-scale pairs whose draws read 6 deg above the ladder's at its turn
    t = P.turn_for(P.cal_for("00"), "face-34", P.TARGET)
    with P.LOG.open("a") as f:
        for cid in ("00", "01"):
            f.write(json.dumps({"character": f"CH{cid}", "anchor": "face-34", "skeleton_scale": round(P.S.SCALE, 4),
                                "reposed": [{"turn": round(t - 5, 1), "row": {"yaw": round(0.8 * (t - 5) + 8.0, 1)}},
                                            {"turn": round(t + 5, 1), "row": {"yaw": round(0.8 * (t + 5) + 8.0, 1)}}]}) + "\n")   # CH00's face calibration, at the method scale
code = None
if MODE == "reenter": LD.LIMIT = 9
try:
    LD.run_phase7(str(cast)) if MODE.startswith("phase7") else LD.run_phase(str(cast)) if MODE in ("phase6", "phase6hold", "phase6ident", "phase6b", "phase6btrip", "phase7", "phase7trip", "phase7like", "phase7triplike") else LD.run(str(cast))
except SystemExit as e:
    code = e.code
if MODE == "resume":
    assert code == 8, code; first = list(calls[n_cal:]); done = {k[0] for k in first}; assert done == {"00", "01"}, done
    try:
        LD.run(str(cast)); code = None
    except SystemExit as e:
        code = e.code
    assert code == 8 and not ({k[0] for k in calls[n_cal + len(first):]} & done), "an anchor rendered twice"
if MODE == "reenter":
    assert code == 8, code; n_p1 = len(calls); rows1 = [json.loads(l) for l in open(cast)]
    assert [r["character"] for r in rows1[2:]] == ["CH00", "CH01", "CH03", "CH04", "CH05", "CH06", "CH07", "CH08", "CH10"], rows1
    assert all(r["hold_type"] == "hold:bistable" for r in rows1 if r["character"] in ("CH03", "CH04", "CH10")), rows1
    assert sum(r["state"] in ("held", "held_skipped") for r in rows1) == 6, rows1   # CH09 x2, CH07 (stub: no draw), 03, 04, 10
    LD.LIMIT = 0; fake_anchors.pass2 = True; code = None
    with LD.TS.LOG.open("a") as f:
        for cid, bist, turn in (("03", False, -36.0), ("04", True, None), ("10", True, None)):
            f.write(json.dumps({"kind": "summary", "character": f"CH{cid}", "anchor": "face-34", "bistable": bist,
                                "chosen_seed": None if bist else 8003, "seed_choice": None if bist else "bracket_at_second_seed_only",
                                "turn": turn, "turn_interpolated": None if bist else 36.0,
                                "how": "bistable_no_bracket_at_either_seed" if bist else "interpolated", "per_seed": {}}) + "\n")
    import subprocess as sp
    try:
        LD.run(str(cast))
    except SystemExit as e:
        code = e.code
    p2 = [c[0] for c in calls[n_p1:] if c[1] == "draw-1"]
    assert p2[:2] == ["03", "11"] and not set(p2) & {"00", "01", "04", "05", "06", "07", "08", "09", "10"}, p2
    chk = sp.run([sys.executable, str(HERE.parent / "repose_check.py"), str(cast)], capture_output=True, text=True)
    assert chk.returncode == 0 and chk.stdout.count("REPLACES") == 3 and "held so far: 5 of" in chk.stdout, chk.stdout[-600:]
rows = [json.loads(l) for l in open(cast)]; recs = [json.loads(l) for l in open(LD.LOG)]
assert cast.read_bytes().startswith(ch09), "CH09's rows changed"
assert len({(r["character"], r["anchor"]) for r in rows}) == len(rows) - sum(1 for r in rows if r.get("replaces")), "a row written twice"
for r in (rows[2:] if MODE not in ("resume12", "phase6", "phase6hold", "phase6ident", "phase6b", "phase6btrip", "phase7", "phase7trip", "phase7like", "phase7triplike") else []):   # owner (07:57): every hold row is typed; the re-aimed turn is on the row
    if r["state"] in ("held", "held_skipped"):
        assert r.get("hold_type") in ("hold:cap", "hold:frontal", "hold:identity", "hold:draw-unstable", "hold:skipped",
                                      "hold:bistable"), r
    else:
        assert "hold_type" not in r, r
    if r["state"] != "held_skipped" and "probe" not in r:
        assert r["turn_draw1"] == r["draw_turns"][0] and ("reaim_turn" in r), r
by = {r["character"]: r for r in rows[2:]}; rb = {r["character"]: r for r in recs}
for r in recs:   # draw 1 at the live seed; any re-draw at the same turn and live seed + 1000; controls at the used seed
    if str(r.get("retry")).startswith(("probe", "plan")): continue   # the probe's and the phase's own checks are below
    d = r["draws"]; assert d[0]["seed"] == r["live"]["seed"], d
    if len(d) >= 2:
        assert d[1]["seed"] == r["live"]["seed"] + 1000, d
        reaimed = d[1]["aim"].startswith("reaim")
        assert reaimed == (d[0]["row"] is not None and d[0]["row"].get("yaw") is not None and not d[0]["in_band"]), d   # re-aim only from a draw out of band
        assert (d[1]["turn"] == d[0]["turn"]) or reaimed, d
        assert all(abs(x["turn"]) <= 60 for x in d), d
    if len(d) == 3: assert d[2]["seed"] == r["live"]["seed"] + 2000, d
    assert len(d) == 3 if r["character"][2:] in LD.THIRD and "bistable" not in r else len(d) <= 2, (r["character"], len(d))
    if r.get("bistable"): assert len(d) == 1 and r["retry"] == "bistable", r
    assert "miss_from_target" in r["yaw_diag"] or not any(x["row"] for x in d), r["yaw_diag"]
    used = d[r["selected"]]["seed"]; cid = r["character"][2:]
    cs = (calls if MODE != "reenter" else calls[n_p1:] if r.get("replaces") else calls[:n_p1])   # each pass's own controls
    assert all(s == used for (c, tag, s) in cs if c == cid and tag.startswith(("frontal", "lowyaw"))), r["character"]
    assert abs(abs(d[0]["turn"]) - abs(P.turn_for(P.cal_for("00"), "face-34", P.TARGET))) < 0.06, d[0]
if MODE == "normal":
    assert code is None, code
    assert len(rows) == 2 + 31 and "CH09" not in by and "CH02" not in by and "CH28" not in by, len(rows)
    st = json.loads((LD.OUT / "seed_test.json").read_text())
    assert st["anchors"] == ["CH00", "CH01", "CH03"] and st["one_draw"] and st["recovery_arc"] == [0.003] * 3, st
    assert st["age_draws"] == [[33, 33]] * 3 and st["age_diff_years"] == [0, 0, 0], st   # age recorded per draw
    assert all(len(rb[c]["draws"]) == 2 and rb[c]["retry"] == "seed_test" for c in ("CH00", "CH01", "CH03"))
    assert rb["CH04"]["retry"] == "not_needed" and len(rb["CH04"]["draws"]) == 1
    assert rb["CH05"]["retry"] == "redraw_gate0" and rb["CH05"]["selected"] == 1 and by["CH05"]["state"] == "kept"
    assert rb["CH06"]["retry"] == "reaim" and rb["CH06"]["selected"] == 1 and abs(by["CH06"]["yaw"] - 33) < 0.2, rb["CH06"]
    assert by["CH06"]["turn"] == rb["CH06"]["draws"][1]["turn"] != rb["CH06"]["draws"][0]["turn"], by["CH06"]
    assert by["CH06"]["aim"] == "reaim_proportional_from_draw_1", by["CH06"]
    assert by["CH07"]["state"] == "held_skipped" and "neither draw" in by["CH07"]["reason"], by["CH07"]
    assert by["CH14"]["rule"] == by["CH27"]["rule"] == "control_exception" and by["CH04"]["rule"] == "control"
    assert by["CH17"]["yaw"] < -30 and rb["CH17"]["turn"] < 0, by["CH17"]
    assert by["CH08"]["state"] == "kept" and by["CH08"]["age_flag"] and by["CH08"]["age_est"] == 25, by["CH08"]
    assert by["CH08"]["judged_on"] == "mean_of_3" and by["CH08"]["arc"] < by["CH08"]["arc_best"], by["CH08"]
    assert by["CH07"]["predicted"].startswith("predicted hold") and by["CH04"]["judged_on"] == "one_draw"
    assert all("pair_yaw" not in rb[c]["yaw_diag"] for c in rb), "a pair yaw without a pair"
    k = [r for r in rows[2:] if r["state"] == "kept"]; assert len(k) == 30 and not any(r["installed"] for r in k), len(k)
    for r in k: assert r["bar"] == round(max(0.50 if r["rule"] == "control_exception" else 0.55,
                                            r["arc_control"] - 0.0032 * max(0, abs(r["yaw"]) - abs(r["yaw_control"]))), 3), r
    assert not list(root.glob("work/*/anchors/face-34-*")), "a live anchor was touched"
if MODE == "heldstop":
    held = [r for r in rows if r["state"] in ("held", "held_skipped")]
    assert code == 9 and len(held) == 8, (code, len(held))
    assert all(r["hold_type"] == "hold:identity" for r in rows[2:]), [r.get("hold_type") for r in rows[2:]]
    assert LD.hold_breakdown(rows).get("hold:identity") and sum(map(len, LD.hold_breakdown(rows).values())) == 8
if MODE == "tripwire":
    assert code == 11 and list(by) == ["CH00", "CH01", "CH03", "CH04", "CH05"], (code, list(by))
    assert all(by[c]["hold_type"] == "hold:frontal" for c in ("CH03", "CH04", "CH05")), [by[c] for c in ("CH03", "CH04")]
if MODE == "third":
    held = [r for r in rows if r["state"] in ("held", "held_skipped")]
    assert code == 9 and len(held) == 8, (code, len(held))
    assert by["CH08"]["state"] == "kept" and by["CH08"]["judged_on"] == "mean_of_3", by["CH08"]
    assert by["CH22"]["state"] == "held" and by["CH22"]["hold_reason"] == "mean_of_three_under_bar", by["CH22"]
    assert by["CH22"]["arc_best"] >= by["CH22"]["bar"] > by["CH22"]["arc"], by["CH22"]
    assert by["CH33"]["state"] == "held" and by["CH33"]["hold_reason"] == "draw_unstable", by["CH33"]
    assert by["CH33"]["arc"] >= by["CH33"]["bar"] and by["CH33"]["third_swing"] > 0.05, by["CH33"]
    assert by["CH07"]["state"] == "held_skipped" and "predicted" in by["CH07"], by["CH07"]
    assert by["CH22"]["hold_type"] == "hold:identity" and by["CH33"]["hold_type"] == "hold:draw-unstable"
if MODE == "reaim":
    assert code is None, code
    ok = lambda c: by[c]["state"] == "kept"
    assert ok("CH06") and ok("CH11") and ok("CH12"), [by[c] for c in ("CH06", "CH11", "CH12")]
    assert len(rb["CH10"]["draws"]) == 1 and rb["CH10"]["retry"] == "bistable" and by["CH10"]["hold_reason"] == "bistable_under_15_no_sweep"
    assert by["CH10"]["route"].startswith("pose control") and "sweep" not in by["CH10"], by["CH10"]
    d = rb["CH11"]["draws"]; assert abs(abs(d[1]["turn"]) - abs(d[0]["turn"]) * 33 / abs(d[0]["row"]["yaw"])) < 0.2, d
    assert abs(rb["CH12"]["draws"][1]["turn"]) == 60 and "clamped_60" in rb["CH12"]["draws"][1]["aim"], rb["CH12"]["draws"]
    assert by["CH13"]["state"] == "held" and by["CH13"]["hold_reason"] == "over_cap_after_reaim" and len(rb["CH13"]["draws"]) == 2
    d = rb["CH22"]["draws"]; assert d[1]["aim"].startswith("reaim") and d[2]["aim"] == "same_turn_as_draw_2" and d[2]["turn"] == d[1]["turn"], d
    assert rb["CH22"]["mean_n"] == 2 and by["CH22"]["judged_on"] == "mean_of_3", rb["CH22"]
    d = rb["CH33"]["draws"]; assert not d[1]["in_band"] and d[2]["aim"] == "reaim_proportional_clamped_60_from_draw_2" and d[2]["in_band"], d
    assert rb["CH33"]["mean_n"] == 1 and rb["CH33"]["third_swing"] is None, rb["CH33"]
    assert by["CH10"]["hold_type"] == "hold:bistable" and by["CH13"]["hold_type"] == "hold:cap"
    assert by["CH11"]["reaim_turn"] == rb["CH11"]["draws"][1]["turn"] and by["CH04"]["reaim_turn"] is None
    d = rb["CH14"]["draws"]; assert abs(d[1]["turn"]) == 20 and d[1]["aim"] == "reaim_proportional_floored_20_from_draw_1", d
    assert by["CH14"]["state"] == "kept", by["CH14"]
    d = rb["CH15"]["draws"]; assert d[1]["aim"] == "same_turn_reseed_yaw_unreadable" and d[1]["turn"] == d[0]["turn"], d
    assert rb["CH15"]["retry"] == "redraw_unreadable" and by["CH15"]["state"] == "kept", by["CH15"]
if MODE == "reenter":
    assert code is None and len(rows) == 2 + 9 + 3 + 22, (code, len(rows))
    rp = [(i, r) for i, r in enumerate(rows, 1) if r.get("replaces")]
    assert [r["character"] for _, r in rp] == ["CH04", "CH10", "CH03"], rp
    for i, r in rp:
        old = rows[r["replaces"] - 1]
        assert old["character"] == r["character"] and r["replaces"] < i and old["hold_type"] == "hold:bistable", (old, r)
        assert r["replaced"]["state"] == "held" and r["replaced"]["hold_type"] == "hold:bistable", r
    r3 = rp[2][1]; assert r3["state"] == "kept" and r3["turn"] == -36.0 and r3["seed"] == 8003, r3   # draw 2 at the sweep turn
    for _, r in rp[:2]:
        assert r["state"] == "held" and r["hold_type"] == "hold:bistable" and r["route"].startswith("pose control"), r
        assert r["retyped"].startswith("from the turn sweep") and r["sweep"]["bistable"], r
    lat = LD.latest_rows(cast); assert sum(r["state"] in ("held", "held_skipped") for r in lat) == 5, lat
if MODE == "probe":
    assert code is None and len(rows) == 2 + 31, (code, len(rows))
    pr = {c: rb[c] for c in rb if int(c[2:]) >= 12}; assert len(pr) == 21 and all(r["retry"].startswith("probe") for r in pr.values())
    assert not any(str(rb[c]["retry"]).startswith("probe") for c in rb if int(c[2:]) < 12)
    assert not any(t.startswith(("probe", "sweep")) for c, t, _ in calls if int(c) < 12), "probed before CH12"
    assert {c for c, t, _ in calls if t == "draw-1" and int(c) >= 12} == {"22", "33"}, "a draw 1 from CH12 on"
    for c in ("CH12", "CH16"):
        assert by[c]["state"] == "held" and by[c]["no_draw"] and by[c]["hold_type"] == "hold:bistable", by[c]
        assert not [t for cc, t, _ in calls if cc == c[2:] and not t.startswith(("probe", "sweep"))], "a draw or control"
    assert by["CH12"]["hold_reason"] == "bistable_probe_under_30_at_60" and by["CH12"]["probe"]["along"][1] == 18.0, by["CH12"]
    t12 = [t for cc, t, _ in calls if cc == "12"]; tc = round(abs(P.turn_for(P.cal_for("12"), "face-34", P.TARGET)), 2)
    assert t12 == [f"probe-s7012-t{tc:g}", "probe-s7012-t60", "probe-s7012-t78"], (t12, tc)   # the calibration turn (42.18 on the pod), 60, 78
    assert by["CH12"]["probe"]["shape"] == "slow_under_30", by["CH12"]["probe"]
    assert by["CH16"]["hold_reason"] == "bistable_no_bracket" and len([1 for cc, t, _ in calls if cc == "16"]) == 6
    for c in ("CH13", "CH14", "CH15", "CH17"):
        r = by[c]; assert r["state"] == "kept" and r["draw_turns"] and r["turn_draw1"] is None and r["draw_aims"][0].startswith("reaim_sweep"), r
        assert abs(abs(r["yaw"]) - 33) < 0.6, r
    assert rb["CH13"]["sweep"]["sweep_centre"] == "line_through_probe_points" and rb["CH13"]["sweep"]["sweep_turns"] == [-48.0, -54.0, -60.0] or \
        [abs(x) for x in rb["CH13"]["sweep"]["sweep_turns"]] == [48.0, 54.0, 60.0], rb["CH13"]["sweep"]
    assert rb["CH14"]["sweep"]["sweep_centre"] == "proportional_from_probe_turn", rb["CH14"]["sweep"]
    assert by["CH13"]["lab"].endswith("draw-2") and by["CH13"]["seed"] == 8013, by["CH13"]
    assert by["CH15"]["probe"]["gate"] == ["pass", "fail", "pass"] and by["CH15"]["probe"]["shape"] == "turns", by["CH15"]   # typed on 38.75 and 78
    d = rb["CH17"]["draws"]; assert [x["draw"] for x in d] == [2, 3] and d[1]["seed"] == 9017 and d[1]["turn"] == d[0]["turn"], d
    assert rb["CH17"]["retry"] == "probe_redraw_gate0" and by["CH17"]["lab"].endswith("draw-3"), rb["CH17"]
    for c in ("CH22", "CH33"):
        d = rb[c]["draws"]; assert [x["draw"] for x in d] == [1, 2, 3] and len({x["turn"] for x in d}) == 1, d
        assert by[c]["judged_on"] == "mean_of_3", by[c]
    held = [r for r in LD.latest_rows(cast) if r["state"] in ("held", "held_skipped")]; assert len(held) == 5, held
    summ = [json.loads(l) for l in LD.TS.LOG.open()]; summ = [x for x in summ if x["kind"] == "summary"]
    assert len(summ) == 21 and all(x["stage"] == "probe" for x in summ), len(summ)
if MODE == "resume12":
    assert code == 9 and len(rows) == 15 + 2, (code, len(rows))
    assert {c for c, t, _ in calls[n_cal:]} == {"12", "13"} and all(t.startswith("probe") for c, t, _ in calls[n_cal:]), calls[n_cal:]
    assert [r["character"] for r in rows[15:]] == ["CH12", "CH13"] and all(r["no_draw"] for r in rows[15:]), rows[15:]
    held = [r for r in LD.latest_rows(cast) if r["state"] in ("held", "held_skipped")]; assert len(held) == 10, len(held)
    import subprocess as sp
    chk = sp.run([sys.executable, str(HERE.parent / "repose_check.py"), str(cast)], capture_output=True, text=True)
    assert chk.returncode == 0 and "held so far: 10 of" in chk.stdout, chk.stdout[-400:]
if MODE in ("phase6", "phase6hold", "phase6ident"):
    fin = {json.loads(l)["character"]: json.loads(l) for l in open(HERE.parents[3] / "handoff/agecheck/run2/ladder/probe-retype-final.jsonl")}
    for cid, turn, kind, pair, width in LD.PHASE6:   # the plan is the record's: turn, width and kind (cap, or ladder)
        if cid != "10":
            f = fin[f"CH{cid}"]; assert (f["turn"], f["bracket_width"]) == (turn, width), (cid, f)
            assert (f["type"] == "cap") == (kind == "cap"), (cid, f)
    order = [c for c, t, _ in calls[n_cal:] if t.startswith("draw")]
    seen = list(dict.fromkeys(order)); assert seen == [p[0] for p in LD.PHASE6][:len(seen)], seen   # in-band, re-aim up, cap
    assert not [t for c, t, _ in calls[n_cal:] if t.startswith(("probe", "sweep"))], "a probe or sweep in the phase"
    by6 = {r["character"]: r for r in rows if r.get("phase") == "ladder6"}
    for c, r in by6.items():
        cid = c[2:]; d = [x for x in calls[n_cal:] if x[0] == cid and x[1].startswith("draw")]
        if cid in LD.THIRD6:
            assert [x[1] for x in d] == ["draw-1", "draw-2", "draw-3"] and [x[2] for x in d] == [7000 + int(cid) + k for k in (0, 1000, 2000)], d
            assert r["judged_on"] == "mean_of_3" and r["draw1"] == "three at the planned turn", r
        elif cid == "23":
            assert [x[1:] for x in d] == [("draw-2", 8023), ("draw-3", 9023)], d   # gate 0 on draw 2: the reseed
        else:
            assert [x[1:] for x in d] == [("draw-2", 8000 + int(cid))] and r["draw1"].startswith("skipped"), (cid, d)
        assert abs(abs(r["turn"]) - LD.PHASE6[[p[0] for p in LD.PHASE6].index(cid)][1]) < 0.06, r   # the planned turn
        assert r["plan"]["kind"] in ("in_band", "reaim_up", "cap") and r.get("age_pass_first", False) == (cid in LD.AGE_FIRST), r
        ctl = [x for x in calls[n_cal:] if x[0] == cid and x[1].startswith(("frontal", "lowyaw"))]
        assert ctl and ctl[0][1] == "frontal-1" and all(x[2] == r["seed"] for x in ctl), ctl   # a frontal control, the used seed
    if MODE != "phase6ident":   # phase6ident stops after CH27
        assert by6["CH16"]["plan"]["bracket_width"] == 42.18 and by6["CH01"]["plan"]["bracket_width"] == 17.82, by6["CH16"]
    import subprocess as sp
    chk = sp.run([sys.executable, str(HERE.parent / "repose_check.py"), str(cast)], capture_output=True, text=True)
if MODE == "phase6":
    assert code is None and len(by6) == 15 and all(r["state"] == "kept" for r in by6.values()), (code, {c: r["state"] for c, r in by6.items()})
    assert by6["CH10"]["replaces"] and by6["CH01"]["replaces"] and by6["CH19"]["age_at_turn"] == 33, by6["CH10"]
    held = [r for r in LD.latest_rows(cast) if r["state"] in ("held", "held_skipped")]; assert len(held) == 9, len(held)   # CH10 kept
    assert by6["CH26"]["plan"]["note"].startswith("first point 38.1"), by6["CH26"]
    assert len(calls) - n_cal == 35 and chk.returncode == 0 and "held so far: 9 of" in chk.stdout, (len(calls) - n_cal, chk.stdout[-300:])
if MODE == "phase6hold":   # phase count: the cap hold is the phase's first hold, not the cast file's 11th; the phase goes on
    assert code is None and len(by6) == 15, (code, list(by6))
    r = by6["CH16"]; assert r["state"] == "held" and r["hold_type"] == "hold:cap" and r["hold_reason"] == "over_cap_after_reaim", r
    assert r["next_aim"]["how"] == "proportional_from_probe_turn" and r["next_aim"]["turn"] == 25.47, r["next_aim"]   # from its own draw
    assert all(v["state"] == "kept" for c, v in by6.items() if c != "CH16"), {c: v["state"] for c, v in by6.items()}
    assert chk.returncode == 0 and "held so far: 9 of" in chk.stdout and "phase ladder6: 1 held, 0 hold:identity" in chk.stdout, chk.stdout[-300:]
if MODE == "phase6ident":   # the 3rd hold:identity of the phase stops it, after CH27; the 10 earlier held rows are not counted
    assert code == 3 and list(by6) == ["CH18", "CH21", "CH27"], (code, list(by6))
    assert all(r["state"] == "held" and r["hold_type"] == "hold:identity" for r in by6.values()), by6
    assert chk.returncode == 3 and "phase ladder6: 3 hold:identity" in chk.stdout, chk.stdout[-400:]
if MODE.startswith("phase6b"):   # the rerun (owner, 12:5x)
    import subprocess as sp
    chk = sp.run([sys.executable, str(HERE.parent / "repose_check.py"), str(cast)], capture_output=True, text=True)
    order = list(dict.fromkeys(c for c, t, _ in calls[n_cal:] if t.startswith("draw")))
    new = [json.loads(l) for l in open(cast)][21:]   # the rows this run wrote
    if MODE == "phase6b":
        want = ["20", "23", "01", "16", "17", "26", "31", "32", "19", "22", "10", "18", "30", "21"]
        assert code is None and order == want and [r["character"][2:] for r in new] == want, (code, order)
        assert all(r["state"] == "kept" for r in new), {r["character"]: r["state"] for r in new}
        re = {r["character"][2:]: r for r in new if r.get("reaim6")}
        assert set(re) == {"18", "30", "21"}, set(re)
        for cid, turn in (("18", 36.53), ("30", 60.0), ("21", 34.71)):
            r = re[cid]; d = [x for x in calls[n_cal:] if x[0] == cid and x[1].startswith("draw")]
            assert [x[1:] for x in d] == [("draw-2", 8000 + int(cid))], d          # the phase-6 draw's seed, live + 1000
            assert abs(abs(r["turn"]) - turn) < 0.06 and r["replaces"] in range(18, 22) and r["phase"] == "ladder6", r
            assert r["plan"]["kind"] in ("reaim_cap", "reaim_frontal"), r
        assert "64.74, clamped to 60" in re["30"]["plan"]["note"] and re["30"]["draw_aims"][0] == "plan_reaim_frontal_extrapolated_clamped", re["30"]
        assert re["18"]["turn"] < 0 and re["21"]["turn"] > 0, (re["18"]["turn"], re["21"]["turn"])   # each keeps its side
        n0 = sp.run([sys.executable, str(HERE.parent / "repose_check.py"), str(HERE.parents[3] / "handoff/agecheck/run2/ladder/rows-after-phase6.jsonl")],
                    capture_output=True, text=True).stdout.count("REPLACES")
        assert chk.returncode == 0 and chk.stdout.count("REPLACES") == n0 + 5 and "held so far: 9 of" in chk.stdout \
            and "phase ladder6:" not in chk.stdout, chk.stdout[-500:]   # CH01, CH10 and the three re-aims; no phase hold left
    else:
        assert code == 11 and order == ["20", "23", "01"], (code, order)
        assert all(r["hold_type"] == "hold:frontal" for r in new), new
if MODE.startswith("phase7"):   # phase 7 (owner, 14:1x)
    import subprocess as sp
    chk = sp.run([sys.executable, str(HERE.parent / "repose_check.py"), str(cast)], capture_output=True, text=True)
    order = list(dict.fromkeys(c for c, t, _ in calls[n_cal:] if t.startswith("draw")))
    new = [json.loads(l) for l in open(cast)][35:]   # the rows this run wrote
    if MODE == "phase7":
        want = ["16", "31", "19", "10", "21", "22"]
        assert code is None and order == want and [r["character"][2:] for r in new] == want, (code, order)
        assert all(r["state"] == "kept" and r["reaim7"] and r["phase"] == "ladder7" and r["replaces"] for r in new), new
        old = {r["character"]: r for r in LD.latest_rows(HERE.parents[3] / "handoff/agecheck/run2/ladder/rows-after-phase6b.jsonl")}
        for r in new:
            cid = r["character"][2:]; plan = LD.PHASE7[want.index(cid)]
            d = [x for x in calls[n_cal:] if x[0] == cid and x[1].startswith("draw")]
            if cid == "22":
                assert [x[1:] for x in d] == [("draw-1", 7022), ("draw-2", 8022), ("draw-3", 9022)] and r["judged_on"] == "mean_of_3", d
            else:
                assert [x[1:] for x in d] == [("draw-2", 8000 + int(cid))], d          # the phase-6 draw's seed, live + 1000
            assert abs(abs(r["turn"]) - plan[1]) < 0.06 and r["plan"]["note"] == LD.REAIM7_NOTE[cid], r
            assert (r["turn"] < 0) == (old[r["character"]]["draw_turns"][0] < 0), (cid, r["turn"])   # each keeps its side
            assert r.get("age_pass_first", False) == (cid in LD.AGE_FIRST), r
            ctl = [x for x in calls[n_cal:] if x[0] == cid and x[1].startswith(("frontal", "lowyaw"))]
            assert ctl and ctl[0][1] == "frontal-1" and all(x[2] == r["seed"] for x in ctl), ctl
        assert not {c for c, t, _ in calls[n_cal:]} & {"01", "26"}, "CH01 or CH26 ran"
        n0 = sp.run([sys.executable, str(HERE.parent / "repose_check.py"), str(HERE.parents[3] / "handoff/agecheck/run2/ladder/rows-after-phase6b.jsonl")],
                    capture_output=True, text=True).stdout.count("REPLACES")
        assert chk.returncode == 0 and chk.stdout.count("REPLACES") == n0 + 6 and "held so far: 9 of" in chk.stdout \
            and "phase ladder6: 2 held, 2 hold:identity" in chk.stdout and "phase ladder7:" not in chk.stdout, chk.stdout[-500:]
        try:   # a rerun resumes: nothing left to draw
            n1 = len(calls); LD.run_phase7(str(cast)); assert len(calls) == n1, "a rerun drew again"
        except SystemExit as e:
            raise AssertionError(f"rerun exit {e.code}")
    elif MODE == "phase7like":
        want = ["16", "31", "19", "10", "21", "22"]
        assert code is None and order == want, (code, order)   # three likeness holds: no stop
        like = [r["character"] for r in new if r.get("hold_type") == "hold:likeness"]
        assert like == ["CH16", "CH31", "CH19"] and all(r["state"] == "held" for r in new if r["character"] in like), new
        assert all(r["state"] == "kept" for r in new if r["character"] not in like), new
        assert chk.returncode == 0 and "phase ladder7: 3 held, 0 hold:identity of the 3 that stop it, 3 hold:likeness (not counted)" in chk.stdout, chk.stdout[-400:]
        assert LD.hold_type({"state": "held", "yaw": 34.3, "covered": 0.371}) == "hold:likeness"   # CH21's numbers
        assert LD.hold_type({"state": "held", "yaw": -32.4, "covered": 0.382}) == "hold:likeness"  # CH26's
        assert LD.hold_type({"state": "held", "yaw": 34.0, "covered": 0.6}) == "hold:identity"
        assert LD.hold_type({"state": "held", "yaw": 41.9, "covered": 0.40}) == "hold:cap"
        assert LD.hold_type({"state": "held", "yaw": 29.7, "covered": 0.397}) == "hold:likeness"   # the floor case
        assert LD.hold_type({"state": "held", "yaw": 25.0, "covered": 0.6}) == "hold:frontal"
        assert LD.reads_frontal({"state": "held", "yaw": 29.7, "covered": 0.397}) and not LD.reads_frontal({"state": "held", "yaw": 34.3, "covered": 0.371})
    elif MODE == "phase7triplike":   # typed likeness under the floor, still frontal to the tripwire
        assert code == 11 and order == ["16", "31", "19"], (code, order)
        assert all(r["hold_type"] == "hold:likeness" and abs(r["yaw"]) < 30 for r in new), new
    else:
        assert code == 11 and order == ["16", "31", "19"], (code, order)
        assert all(r["hold_type"] == "hold:frontal" for r in new), new
if MODE == "diagstop":
    assert code == 10 and set(by) == {"CH00", "CH01"}, (code, set(by))
    for c in ("CH00", "CH01"):
        y = rb[c]["yaw_diag"]; assert y["how"] == "interpolated" and y["under_pair"] and y["ladder_minus_pair"] < -3, y
print("OK", MODE, "| renders", len(calls) - n_cal, "| rows", len(rows), "| lab only, CH09's rows untouched")
