"""Self-test of pairs.py without a GPU: a stub common, a fake anchors.py (yaw = 0.8 x turn + 2, arc falls 0.005 per degree)
that, like the real one, reports face boxes on 1.5x masters (1536 wide), real skeletons and the real repose_check.py.
The live anchor's box and every rendered box must reach the skeleton canvas (1024 wide) divided by 1.5.
The fake sits at the process boundary only (pairs._anchors, the anchors.py subprocess): everything pairs.py does with
what anchors.py writes (box conversion, retries, controls, rows) runs for real. Lesson of 2026-12-12: the first fake
replaced render() whole, conversion included, and so passed a bug that the first pod run found in three renders. Usage: python pairs_selftest.py normal|fallback|badframe|heldstop|resume
  normal    every frontal control frames; CH02 face-34 is prompt-confounded (shift 0.08); 8 pairs, 7 in the fit, all kept
  fallback  the frontal control never frames; the low-yaw control does (12 deg face, 30 deg body)
  badframe  no control frames; two pairs in, the run stops (exit 4)
  heldstop  every re-posed anchor misses its identity bar: 8 of 8 held, the fit is still written, then exit 7
  resume    the first run is killed mid-pair; the rerun keeps the finished pairs and renders none of them again
  noturn    CH02's head ignores the skeleton in her pairs (yaw 5 whatever the turn; her calibration had turned): the correction retry would pass 1.5x the base
            turn): the retry re-draws at the same turn with a new seed and turns no more; both CH02 pairs are
            skeleton-confounded and out of the fit
  stopafter ROTN_PAIRS_STOP_AFTER="CH00 body-34,CH02 body-34": exit 8 after two records; the rerun resumes and stops again
            after six
  calflat   CH00's body-34 head barely turns (2.0, 1.8, 2.2 at turns 25, 40, 50): the calibration stops before any pair, no calibration file
  calnonmono CH00's body-34 reads 15, 30, 25 (turns 25, 40, 50): the calibration stops (non-monotonic)
  nocal02   CH02's own calibration is missing: the run stops at her first pair, four records
  faceonly  ROTN_PAIRS_SHOTS=face-34: CH00 and CH02 calibrate face-34 only, the run renders face pairs only and stops
            (planned) after CH01 face-34; calibrating body-34 afterwards keeps the face entry; CH02 at a second seed
            (ROTN_CAL_SEED) writes its own file and leaves hers untouched
  oldscale  a calibration made at skeleton scale 1.0 (runs 1-6) is refused at the method scale 1/1.2
  chars03   ROTN_PAIRS_CHARS=03: only CH03's two pairs run
  carried   a normal run; then CH00 face-34's record moves to carried.jsonl as an old-scale pair (scale 1.0, its drop
            doubled): the rerun renders CH00 face-34 again, and the fit holds both, the carried one with a provisional
            offset, in the spread but not the new-scale pool, never in pair_rows or the held count
  bodyrule  CH01 and CH03 have no calibration of their own and CH00's body probes at 55 and 60 read 1.9 and 0.3: the
            three body pairs are skipped (listed in fit.json, never rendered); CH02's own passes and her body pair runs
  probe     body-34 probe at turns 50 and 60: 50 passes yaw and coverage (lives), 60 passes yaw and fails coverage (does not);
            a later probe at 55 merges into the same file
Every mode (but the calibration stops) also checks: CH02's face-34 skeleton is placed for a 0.22 face share (live 0.305;
her body-34 0.214 is within 5% and left), her pairs use her own calibration (the fake turns her head 0.6 deg a degree,
the others 0.8); CH03 (live yaw -20.2) takes the mirrored turn and lands at -33 (the target).
Re-draw retry (owner, after run 8): band 30-38, target 33; a retry keeps the turn and takes the live seed + 1000; both draws
are recorded, the pair uses the best in-band one and records the selection effect (heldstop: every pair re-draws). The fake generator is mirror-symmetric.
In every mode the cast held-count file (CH09's two rows) must come out byte for byte unchanged."""
import sys, types, json, pathlib, importlib, importlib.util, os
MODE = sys.argv[1]
if MODE == "stopafter": os.environ["ROTN_PAIRS_STOP_AFTER"] = "CH00 body-34,CH02 body-34"
if MODE == "chars03": os.environ["ROTN_PAIRS_CHARS"] = "03"
if MODE == "faceonly": os.environ["ROTN_PAIRS_SHOTS"] = "face-34"; os.environ["ROTN_PAIRS_STOP_AFTER"] = "CH01 face-34"
import tempfile; HERE = pathlib.Path(__file__).resolve(); root = pathlib.Path(tempfile.mkdtemp()); os.chdir(root)
fake = types.ModuleType("common")
fake.ROOT = root
LIVEBOX = {("02", "face"): [600, 400, 1000, 985.6], ("02", "body"): [600, 300, 950, 793.1]}   # CH02: shares 0.305 and 0.214
class FaceStub:
    def all(self, img):   # master pixels; CH03 looks left (live yaw -20.2)
        cid, shot = img.path.split("/work/")[1][:2], ("face" if "face" in img.path.rsplit("/", 1)[1] else "body")
        return [types.SimpleNamespace(pose=[0, -20.2 if cid == "03" else 8.0], bbox=LIVEBOX.get((cid, shot), [645, 450, 900, 780]))]
fake.Face = FaceStub
def _open(p):
    m = types.SimpleNamespace(size=(1536, 1920 if "face" in str(p) else 2304), path=str(p)); m.convert = lambda mode: m; return m
fake.Image = types.SimpleNamespace(open=_open)
names = {"00": "player", "01": "a", "02": "b", "03": "c"}
fake.character = lambda i: {"id": i, "name": names[i]}
def cdir(c, *parts):
    d = root / "work" / f"{c['id']}-{c['name']}" / pathlib.Path(*parts); d.mkdir(parents=True, exist_ok=True); return d
fake.cdir = cdir
fake.__all__ = ["ROOT", "Face", "Image", "character", "cdir"]
sys.modules["common"] = fake
for cid, n in names.items():   # live anchors
    d = root / "work" / f"{cid}-{n}" / "anchors"; d.mkdir(parents=True, exist_ok=True)
    (d / "anchors.json").write_text(json.dumps({"face-34": {"seed": 7010, "arc": 0.62}, "body-34": {"seed": 7030, "arc": 0.60}}))
sys.path.insert(0, str(HERE.parents[2] / "scripts"))
sys.argv = ["pairs.py"]
P = importlib.import_module("pairs") if False else None
spec = importlib.util.spec_from_file_location("pairs", str(HERE.parent / "pairs.py"))
P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
calls = []
MASTER = {"face-34": (1536, 1920), "body-34": (1536, 2304)}
def M(box): return [v * 1.5 for v in box]   # canvas pixels -> master pixels, as anchors.py writes them
class Killed(Exception): pass
KILL_AT = [17] if MODE == "resume" else []   # the 17th render of the run (mid CH01 face-34) never returns
def fake_anchors(c, shot, lab, env):
    tag = lab.split("/")[-1]; calls.append((c["id"], shot, tag))
    if KILL_AT and len(calls) - fake_anchors.cal_calls == KILL_AT[0]: KILL_AT.pop(); raise Killed()
    r = fake_row(c, shot, tag, "ROTN_ANCHOR_POSE" in env, int(env["ROTN_ANCHOR_SEED"]))
    r["box"] = M(r["box"]); return r, MASTER[shot]
def fake_row(c, shot, tag, posed, seed=0):
    if not posed:   # no-skeleton control: drawn at the live angle; CH02 face-34's prompt moves identity by 0.08
        return {"arc": 0.62 + (0.08 if (c["id"], shot) == ("02", "face-34") else 0.01), "yaw": 9.0, "box": [430, 300, 600, 520]}
    t = fake_anchors.turn
    slope = 0.6 if (c["id"] == "02" or shot == "body-34") else 0.8   # body at turn 50 lands at 32, inside the 30-38 band
    redraw = seed >= 8000 and tag.startswith("reposed")   # a re-draw (live seed + 1000) lands 1 deg further
    yaw = (slope * abs(t) + 2.0 + (1.0 if redraw else 0.0)) * (1 if t >= 0 else -1)   # mirror-symmetric
    if MODE == "noturn" and c["id"] == "02" and not tag.startswith("cal-"): yaw = 5.0   # her calibration turned; her pairs do not
    if c["id"] == "00" and shot == "body-34" and tag.startswith("cal-"):
        if MODE == "calflat": yaw = {"cal-25": 2.0, "cal-40": 1.8, "cal-50": 2.2}[tag]
        if MODE == "calnonmono": yaw = {"cal-25": 15.0, "cal-40": 30.0, "cal-50": 25.0}[tag]
    framing_off = 1.12 if (MODE == "badframe" or (MODE == "fallback" and tag.startswith("frontal"))) else 1.0
    h = 220 * (framing_off if not tag.startswith("reposed") else 1.0)
    if MODE == "badframe" and not tag.startswith("reposed") and tag.endswith("-2"): h = 220 * 1.12  # rescale never fixes it
    arc = (0.72 - 0.005 * abs(yaw) if MODE == "heldstop" else 0.80 - 0.004 * abs(yaw)) - (0.02 if c["id"] == "03" else 0)
    if redraw and MODE == "heldstop": arc += 0.01   # the re-draw reads a little higher: the selection effect
    return {"arc": round(arc, 3), "yaw": round(yaw, 1), "box": [430, 300, 600, 300 + h], "covered": round(0.76 - 0.006 * abs(t), 3) if MODE == "probe" else 0.6,
            "age_est": 33}
orig_skel = P.S.skeleton
def spy(t, place, shot, size):
    fake_anchors.turn = t; return orig_skel(t, place, shot, size)
P.S.skeleton = spy
P._anchors = fake_anchors
L = P.live(fake.character("00"), "face-34")
assert L["box"] == [430.0, 300.0, 600.0, 520.0], L      # master 645..900 x 450..780 -> canvas
assert L["master_box"] == [645.0, 450.0, 900.0, 780.0], L
cast = pathlib.Path("rows.jsonl"); cast.write_bytes((HERE.parents[3] / "handoff/agecheck/run2/repose_rows.jsonl").read_bytes())
before = cast.read_bytes()
fake_anchors.cal_calls = 10 ** 9   # no kill while calibrating; set to the count once the calibrations are done
if MODE == "probe":
    P.probe(str(cast), "00", "body-34", "50", "60"); pr = json.loads(next(P.OUT.glob("probe-CH00-body-34-s7030-x0.833.json")).read_text())
    a, b = pr["probes"]; print("PROBE", a, b)
    assert a["yaw_ok"] and a["coverage_ok"] and a["lives"] and a["gap"] == 15.0, a
    assert b["yaw_ok"] and not b["coverage_ok"] and not b["lives"] and b["gap"] == 18.0, b
    assert pr["living_turns"] == [50.0] and not P.CAL.exists() and cast.read_bytes() == before
    P.probe(str(cast), "00", "body-34", "55"); pr = json.loads(P.probe_path("00", "body-34", 7030).read_text())
    assert [x["turn"] for x in pr["probes"]] == [50.0, 55.0, 60.0], pr   # a later probe merges by turn, never overwrites
    print("OK probe | a turn that passes yaw and fails coverage does not live; no calibration written"); sys.exit(0)
if MODE in ("calflat", "calnonmono"):
    try:
        P.calibrate(str(cast)); raise AssertionError("the calibration passed")
    except SystemExit as e:
        print("EXIT", e.code); assert "FAIL LOUD: calibration CH00 body-34: " + ("flat" if MODE == "calflat" else "non-monotonic") in str(e.code)
    assert not P.CAL.exists() and not P.LOG.exists() and cast.read_bytes() == before
    print("OK", MODE, "| the calibration stops before any pair; no calibration file"); sys.exit(0)
P.calibrate(str(cast)); cal = json.loads(P.CAL.read_text()); print("CAL", cal["face-34"]["a"], cal["face-34"]["b"], cal["face-34"]["turn_for_target"])
if MODE == "oldscale":
    c0 = json.loads(P.CAL.read_text()); c0["face-34"]["skeleton_scale"] = 1.0; P.CAL.write_text(json.dumps(c0))
    try:
        P.run(str(cast)); raise AssertionError("ran on a calibration at the old scale")
    except SystemExit as e:
        assert "calibrated at skeleton scale 1.0" in str(e.code), e.code
    assert not P.LOG.exists(); print("OK oldscale | a calibration at the old skeleton scale is refused"); sys.exit(0)
if MODE != "nocal02":
    P.calibrate(str(cast), "02"); cal02 = json.loads(P.cal_path("02").read_text())
    print("CAL CH02", cal02["face-34"]["a"], cal02["face-34"]["turn_for_target"], cal02["face-34"]["recrop"])
if MODE != "bodyrule":   # body pairs need her own calibration (owner, after run 8's probe): CH01 and CH03 calibrate too
    P.calibrate(str(cast), "01"); P.calibrate(str(cast), "03")
else:   # CH00's body falls back to frontal past her calibrated turns, as on the pod (1.9 at 55, 0.3 at 60)
    cb = cal["body-34"]; pp = P.probe_path("00", "body-34", cb["seed"])
    pp.write_text(json.dumps({"probes": [{"turn": 55.0, "yaw": 1.9}, {"turn": 60.0, "yaw": 0.3}]}))
fake_anchors.cal_calls = len(calls)
code = None
try:
    P.run(str(cast))
except Killed:
    print("KILLED mid-run after", len(calls) - fake_anchors.cal_calls, "renders; rerunning")
    first = len(calls)
    try:
        P.run(str(cast))
    except SystemExit as e:
        code = e.code
    rendered_twice = [k for k in set(calls[fake_anchors.cal_calls:first]) if k[2] == "noskel" and k in calls[first:]]
    assert not rendered_twice, rendered_twice   # a pair finished before the kill is never rendered again
    print("resume: pairs finished before the kill rendered again:", len(rendered_twice))
except SystemExit as e:
    code = e.code
if MODE == "faceonly":
    assert code == 8 and [(r["character"], r["anchor"]) for r in map(json.loads, open(P.LOG))] == [("CH00", "face-34"), ("CH01", "face-34")], code
    assert set(json.loads(P.CAL.read_text())) == {"face-34"} and set(json.loads(P.cal_path("02").read_text())) == {"face-34"}
    assert not [k for k in calls if k[1] == "body-34"], "a body render in a face-only run"
    P.SHOTS = ("body-34",); P.calibrate(str(cast)); assert set(json.loads(P.CAL.read_text())) == {"face-34", "body-34"}
    assert json.loads(P.CAL.read_text())["face-34"] == cal["face-34"], "the face entry changed"
    before02 = P.cal_path("02").read_bytes(); os.environ["ROTN_CAL_SEED"] = "7011"; P.SHOTS = ("face-34",)
    P.calibrate(str(cast), "02"); os.environ.pop("ROTN_CAL_SEED")   # a second seed: its own file, the pairs' file untouched
    s2 = json.loads(P.cal_path("02", 7011).read_text()); assert s2["face-34"]["seed"] == 7011 and P.cal_path("02").read_bytes() == before02
    assert ("02", "face-34", "cal-25-s7011") in calls
if MODE == "stopafter":
    assert code == 8 and len(open(P.LOG).readlines()) == 2, code
    print("first planned stop after", len(open(P.LOG).readlines()), "records; rerunning"); first = len(calls)
    try:
        P.run(str(cast))
    except SystemExit as e:
        code = e.code
    assert not [k for k in calls[first:] if k[0] == "00"], "a pair finished before the stop was rendered again"
print("EXIT", code)
print("renders", len(calls))
recs = [json.loads(l) for l in open(P.LOG)]
for r in recs: print(r["character"], r["anchor"], "framed", r["framing_matched"], [x["kind"] + ("*" if x["framed"] else "") + f"@{x['turn']:.1f}" for x in r["controls"]], "drop", r.get("drop"), "gain", r.get("gain"), "shift", r["prompt_shift"], "conf", r["prompt_confounded"], "fit", r["in_fit"], "reposed yaws", [x["row"]["yaw"] for x in r["reposed"]])
assert len({(r["character"], r["anchor"]) for r in recs}) == len(recs), "a pair recorded twice"
for r in recs:   # every box pairs.py used is in canvas pixels; the master box is kept beside it
    for x in r["reposed"] + r["controls"]:
        row = x["row"]
        if row: assert row["box"] == [round(v / 1.5, 1) for v in row["master_box"]], row
    cc = cal02 if r["character"] == "CH02" else cal
    for x in r["controls"]:   # low-yaw targets: 12 deg face, 30 deg body, through the character's calibration, signed
        if x["kind"] == "lowyaw":
            want = P.turn_for(cc, r["anchor"], r["sign"] * {"face-34": 12.0, "body-34": 30.0}[r["anchor"]])
            assert abs(x["turn"] - want) < 1e-6, (r["anchor"], x["turn"], want)
prows = [json.loads(l) for l in open(P.OUT / "pair_rows.jsonl")]
assert len(prows) == len(recs) and all(r["rule"] == "pair" and r["counts_toward_held_stop"] is False for r in prows)
assert cast.read_bytes() == before, "the cast held-count file changed"
fit = json.loads((P.OUT / "fit.json").read_text()) if (P.OUT / "fit.json").exists() else None
print("pair states", [r["state"] for r in prows], "| fit", fit and {k: fit.get(k) for k in ("in_fit", "pairs_held", "held_stop")})
for r in recs:
    if r["character"] == "CH02":   # her own calibration and, on face-34, the re-crop
        want = 50.0 if r["anchor"] == "body-34" else cal02[r["anchor"]]["turn_for_target"]
        assert r["calibration"] == "calibration-CH02.json" and abs(r["reposed"][0]["turn"] - want) < 0.06, r["reposed"][0]
        rc = r["recrop"]
        if r["anchor"] == "face-34": assert rc["applied"] and rc["share_live"] == 0.305 and abs(rc["scale"] - 0.22 / 0.305) < 0.002, rc
        else: assert not rc["applied"] and rc["share_live"] == 0.214, rc
    else:
        want_cal = f"calibration-{r['character']}.json" if (r["anchor"] == "body-34" and r["character"] != "CH00") else "calibration.json"
        assert r["calibration"] == want_cal and r["recrop"] is None, r["calibration"]
    if r["character"] == "CH03":   # negative yaw: the mirrored turn, landing on -37.5
        want = 50.0 if r["anchor"] == "body-34" else cal[r["anchor"]]["turn_for_target"]
        assert r["sign"] == -1 and r["live"]["yaw"] == -20.2 and abs(r["reposed"][0]["turn"] + want) < 0.06, r["reposed"][0]
        assert r["reposed"][0]["row"]["yaw"] < -30 and r["gain"] > 0, r
        if r["anchor"] == "face-34": assert abs(r["reposed"][0]["row"]["yaw"] + P.TARGET) < 0.2, r
    assert "face_share" in r["live"] and "centre_share" in r["live"]
    if r.get("drop") is not None: assert r["offset"] == round(next(x for x in r["controls"] if x["framed"])["row"]["arc"] - r["live"]["arc"], 3)
want_code = {"normal": None, "fallback": None, "badframe": 4, "heldstop": 7, "resume": None, "noturn": None, "stopafter": 8, "nocal02": "x", "faceonly": 8, "chars03": None, "carried": None, "bodyrule": None}[MODE]
if MODE == "nocal02":
    assert len(recs) == 4 and "calibration-CH02.json" in str(code) and code.startswith("FAIL LOUD"), (len(recs), code); code = "x"
if MODE == "noturn":
    for r in recs:
        if r["character"] == "CH02":
            assert r["retry"] == "redraw" and len(r["reposed"]) == 2 and r["skeleton_confounded"] and not r["in_fit"], r
            assert r["reposed"][0]["turn"] == r["reposed"][1]["turn"]   # a re-draw never changes the turn
        else:
            assert r["retry"] == "not_needed" and not r["skeleton_confounded"] and r["in_fit"] == (r["prompt_shift"] <= 0.06), r
    assert [l["skeleton_confounded"] for l in fit["labels"]].count(True) == 2
for r in recs:   # body pairs start at turn 50 (signed) and never go past it; face pairs from the calibration
    if r["anchor"] == "body-34":
        assert abs(r["reposed"][0]["turn"]) == 50.0 and all(abs(x["turn"]) <= 50.0 for x in r["reposed"]), r["reposed"]
for pr in prows: assert "covered" in pr or pr["state"] == "held_skipped", pr
if MODE == "chars03": assert {r["character"] for r in recs} == {"CH03"} and len(recs) == 2
for r in recs:   # size validation: control box height against the height the skeleton asked for
    if r.get("drop") is None: continue
    cb = next(x for x in r["controls"] if x["framed"])["row"]["box"]
    assert abs(r["size_ratio"] - round((cb[3] - cb[1]) / P.asked_h(r["live"], r["recrop"]), 3)) < 1e-9, r
    ah = P.asked_h(r["live"], r["recrop"]); assert r["size_tol_px"] == round(max(0.05 * ah, 8.0), 1), r
    assert r["size_ok"] == (abs(r["size_diff_px"]) <= r["size_tol_px"]) and r["offset_provisional"] == (not r["size_ok"]), r
    assert r["skeleton_scale"] == round(1 / 1.2, 4)
    assert r["size_ratio_ok"] == (abs(r["size_ratio"] - 1) <= 0.05) and r["size_floor_applied"] == (r["size_ok"] and not r["size_ratio_ok"]), r
    if MODE == "normal" and r["character"] in ("CH00", "CH01", "CH03"): assert r["size_ratio"] == 1.0 and r["size_ok"], r
    if MODE == "normal" and (r["character"], r["anchor"]) == ("CH02", "face-34"): assert r["size_ratio"] == round(220 / 281.6, 3), r
    if MODE == "normal" and (r["character"], r["anchor"]) == ("CH02", "body-34"): assert r["size_ratio"] == round(220 / 328.7, 3), r
if MODE == "normal":   # an in-band anchor over its bar but under the 0.45 coverage bar is held, not kept
    import copy; k = next(r for r in recs if P.pair_row(r)["state"] == "kept"); low = copy.deepcopy(k)
    P.chosen(low)["row"]["covered"] = 0.40; assert P.pair_row(low)["state"] == "held" and not P.pair_row(low)["coverage_ok"]
if MODE == "stopafter": assert len(recs) == 6 and recs[-1]["character"] == "CH02" and recs[-1]["anchor"] == "body-34"
assert code == want_code, (code, want_code)
if fit and fit.get("respec"):
    rs = fit["respec"]; assert all(abs(x["drop_from_live"] - (-x["offset"] + x["drop"])) < 0.0015 for x in rs["pairs"]), rs
    assert "rate_per_10" not in rs and rs["cast_rate_per_10"] == P.CAST_RATE_PER_10 == 0.032 and rs["rate_range_per_10"] == [rs["rate_min"], rs["rate_max"]]
    assert rs["new_scale_pairs_in_fit"] + rs["carried_pairs_in_fit"] == len(rs["pairs"])
    print("respec spread", rs["rate_min"], rs["rate_max"], "pooled new scale", rs["pooled_new_scale_per_10_not_a_rate"], "offset mean", rs["offset_mean"])
if MODE == "heldstop": assert fit and fit["pairs_held"] == 8 and fit["held_stop"] and fit["in_fit"] == 7
for r in recs:   # the re-draw: same turn, the live seed + 1000, both draws kept, the best in-band one used
    tr = r["reposed"]; assert tr[0]["seed"] == r["live"]["seed"] and r.get("selected") is not None, r
    if len(tr) == 2:
        assert r["retry"] == "redraw" and tr[1]["turn"] == tr[0]["turn"] and tr[1]["seed"] == r["live"]["seed"] + 1000, tr
        inb = [x for x in tr if x["in_band"]]
        if inb: assert P.chosen(r)["row"]["arc"] == max(x["row"]["arc"] for x in inb), r
        assert r["selection_effect"] == round(P.chosen(r)["row"]["arc"] - tr[0]["row"]["arc"], 3)
    else:
        assert r["retry"] == "not_needed" and r["selected"] == 0 and r["selection_effect"] == 0.0, r
if MODE == "heldstop":   # every pair re-draws; the re-draw reads higher here, so it is the one used: a positive selection effect
    assert all(len(r["reposed"]) == 2 for r in recs) and all(r["selected"] == 1 and r["selection_effect"] > 0 for r in recs
                                                            if r["character"] != "CH02"), [(r["selected"], r["selection_effect"]) for r in recs]
for r in recs:   # the offset bound: a control larger than asked bounds the cost from above
    if r.get("size_ratio") is not None:
        assert r["offset_bound"] == (None if r["size_ok"] else "upper" if r["size_ratio"] > 1 else "lower"), r
if MODE == "bodyrule":   # body pairs only where her own calibration passes; no escalation
    assert [(r["character"], r["anchor"]) for r in recs] == [("CH00", "face-34"), ("CH01", "face-34"), ("CH02", "face-34"),
                                                             ("CH02", "body-34"), ("CH03", "face-34")], recs
    sk = {x["character"]: x for x in fit["skipped_body"]}; assert set(sk) == {"CH00", "CH01", "CH03"}, sk
    assert sk["CH00"]["why"] == "non-monotonic" and [y for _, y in sk["CH00"]["series"]][-2:] == [1.9, 0.3], sk["CH00"]
    assert len(sk["CH00"]["series"]) == 5 and sk["CH01"]["why"].startswith("no own body-34 calibration"), sk
    assert not [k for k in calls[fake_anchors.cal_calls:] if k[1] == "body-34" and k[0] != "02"], "a skipped body pair rendered"
    before_fit = (P.OUT / "fit.json").read_text(); P.fit(str(cast)); assert (P.OUT / "fit.json").read_text() == before_fit
    print("bodyrule: skipped", {k: v["why"] for k, v in sk.items()})
if MODE == "carried":   # owner (after run 7): old-scale pairs stay in the rate fit, offsets provisional
    old = next(r for r in recs if (r["character"], r["anchor"]) == ("CH00", "face-34"))
    old["skeleton_scale"] = 1.0; old["offset_provisional"] = False; old["drop"] = round(2 * old["drop"], 3)
    P.CARRIED.write_text(json.dumps(old) + "\n")
    keep = [l for l in open(P.LOG) if (json.loads(l)["character"], json.loads(l)["anchor"]) != ("CH00", "face-34")]
    open(P.LOG, "w").writelines(keep)
    keep = [l for l in open(P.OUT / "pair_rows.jsonl") if (json.loads(l)["character"], json.loads(l)["anchor"]) != ("CH00", "face-34")]
    open(P.OUT / "pair_rows.jsonl", "w").writelines(keep); first = len(calls)
    P.run(str(cast))
    again = {(k[0], k[1]) for k in calls[first:]}; assert again == {("00", "face-34")}, again   # only the moved pair renders
    fit2 = json.loads((P.OUT / "fit.json").read_text()); rs = fit2["respec"]
    assert fit2["carried"] == 1 and fit2["pairs"] == 8 and fit2["in_fit"] == fit["in_fit"] + 1, fit2
    c = [x for x in rs["pairs"] if x["carried"]]; assert len(c) == 1 and c[0]["offset_provisional"] and c[0]["skeleton_scale"] == 1.0, c
    assert rs["rate_max"] == c[0]["rate_per_10"] and rs["rate_range_new_scale_per_10"][1] < c[0]["rate_per_10"], rs   # spread only
    assert rs["pooled_new_scale_per_10_not_a_rate"] < rs["pooled_with_carried_per_10_floor"], rs   # pooled is new-scale only
    assert len(open(P.OUT / "pair_rows.jsonl").readlines()) == 8 and sum(l["carried"] for l in fit2["labels"]) == 1
    assert cast.read_bytes() == before
    n = len(calls); before_fit = (P.OUT / "fit.json").read_text(); P.fit(str(cast))   # the render-free fit command
    assert len(calls) == n and (P.OUT / "fit.json").read_text() == before_fit, "fit rendered or disagreed with run"
    print("carried: rerendered", sorted(again), "| carried rate in the spread, not the pool", c[0]["rate_per_10"])
print("OK", MODE, "| boxes in canvas pixels | pair rows apart from the cast file, which is unchanged")
