"""Self-test of ladder.py without a GPU: a stub common and a fake anchors.py at the process boundary (as pairs_selftest.py),
the real skeletons, pairs.py code and repose_check.py. Live yaws are the yaw inventory's. Usage:
python ladder_selftest.py normal|heldstop|resume
  normal    31 anchors run (CH09's row is already in the cast file); the first three re-draw for the seed test (recovery
            0.003: one draw); CH05's first draw is emptied by gate 0 (re-draw); CH06's first draw overshoots to 40 (re-draw,
            the in-band one used); CH07 has neither draw (held_skipped); CH14 and CH27 take the exception rule; CH17 (live
            -29.4) turns to -33; CH08 reads age 25 and is kept, flagged, not gated
  heldstop  every anchor under its bar: the 11th held (CH09's two counted) stops the run, exit 3
  resume    ROTN_LADDER_LIMIT=2: a planned stop after two anchors (exit 8); the rerun renders neither again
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
calls = []
def fake_anchors(c, shot, lab, env):
    tag = lab.split("/")[-1]; seed = int(env["ROTN_ANCHOR_SEED"]); posed = "ROTN_ANCHOR_POSE" in env
    calls.append((c["id"], tag, seed))
    t = fake_anchors.turn; cid = c["id"]; redraw = seed >= 8000
    if tag == "draw-1" and cid == "05": return None, (1536, 1920)          # gate 0 kept nothing
    if tag.startswith("draw") and cid == "07": return None, (1536, 1920)   # neither draw
    yaw = (0.8 * abs(t) + 2.0) * (1 if t >= 0 else -1)
    if tag == "draw-1" and cid == "06": yaw += 7.0 * (1 if t >= 0 else -1)   # overshoot past the 38 cap
    arc = 0.80 - 0.003 * abs(yaw) + (0.003 if redraw else 0)   # a drop under the cast rate: kept
    if MODE == "heldstop" and tag.startswith("draw"): arc -= 0.06   # the turned draws fall far under the control
    age = 25 if cid == "08" and tag.startswith("draw") else 33
    box = [430, 300, 600, 520]
    return {"arc": round(arc, 3), "yaw": round(yaw, 1), "box": [v * 1.5 for v in box], "covered": 0.6, "age_est": age}, (1536, 1920)
orig = P.S.skeleton
def spy(t, place, shot, size):
    fake_anchors.turn = t; return orig(t, place, shot, size)
P.S.skeleton = spy; P._anchors = fake_anchors
cast = root / "rows.jsonl"; cast.write_bytes((HERE.parents[3] / "handoff/agecheck/run2/repose_rows.jsonl").read_bytes())
ch09 = cast.read_bytes()
P.calibrate(str(cast)); n_cal = len(calls)   # CH00's face calibration, at the method scale
code = None
try:
    LD.run(str(cast))
except SystemExit as e:
    code = e.code
if MODE == "resume":
    assert code == 8, code; first = list(calls[n_cal:]); done = {k[0] for k in first}; assert done == {"00", "01"}, done
    try:
        LD.run(str(cast)); code = None
    except SystemExit as e:
        code = e.code
    assert code == 8 and not ({k[0] for k in calls[n_cal + len(first):]} & done), "an anchor rendered twice"
rows = [json.loads(l) for l in open(cast)]; recs = [json.loads(l) for l in open(LD.LOG)]
assert cast.read_bytes().startswith(ch09), "CH09's rows changed"
assert len({(r["character"], r["anchor"]) for r in rows}) == len(rows), "a row written twice"
by = {r["character"]: r for r in rows[2:]}; rb = {r["character"]: r for r in recs}
for r in recs:   # draw 1 at the live seed; any re-draw at the same turn and live seed + 1000; controls at the used seed
    d = r["draws"]; assert d[0]["seed"] == r["live"]["seed"], d
    if len(d) == 2: assert d[1]["turn"] == d[0]["turn"] and d[1]["seed"] == r["live"]["seed"] + 1000, d
    used = d[r["selected"]]["seed"]; cid = r["character"][2:]
    assert all(s == used for (c, tag, s) in calls if c == cid and tag.startswith(("frontal", "lowyaw"))), r["character"]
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
    assert rb["CH06"]["retry"] == "redraw_band" and rb["CH06"]["selected"] == 1 and by["CH06"]["yaw"] < 38, rb["CH06"]
    assert by["CH07"]["state"] == "held_skipped" and "neither draw" in by["CH07"]["reason"], by["CH07"]
    assert by["CH14"]["rule"] == by["CH27"]["rule"] == "control_exception" and by["CH04"]["rule"] == "control"
    assert by["CH17"]["yaw"] < -30 and rb["CH17"]["turn"] < 0, by["CH17"]
    assert by["CH08"]["state"] == "kept" and by["CH08"]["age_flag"] and by["CH08"]["age_est"] == 25, by["CH08"]
    k = [r for r in rows[2:] if r["state"] == "kept"]; assert len(k) == 30 and not any(r["installed"] for r in k), len(k)
    for r in k: assert r["bar"] == round(max(0.50 if r["rule"] == "control_exception" else 0.55,
                                            r["arc_control"] - 0.0032 * max(0, abs(r["yaw"]) - abs(r["yaw_control"]))), 3), r
    assert not list(root.glob("work/*/anchors/face-34-*")), "a live anchor was touched"
if MODE == "heldstop":
    held = [r for r in rows if r["state"] in ("held", "held_skipped")]
    assert code == 3 and len(held) == 11, (code, len(held))
print("OK", MODE, "| renders", len(calls) - n_cal, "| rows", len(rows), "| lab only, CH09's rows untouched")
