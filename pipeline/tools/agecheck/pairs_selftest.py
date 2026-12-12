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
  noturn    CH02's head ignores the skeleton (yaw 5 whatever the turn): the correction retry would pass 1.5x the base
            turn, so no retry ("cap"); both CH02 pairs are skeleton-confounded and out of the fit
  stopafter ROTN_PAIRS_STOP_AFTER="CH02 body-34": exit 8 after that pair, six records
In every mode the cast held-count file (CH09's two rows) must come out byte for byte unchanged."""
import sys, types, json, pathlib, importlib, importlib.util, os
MODE = sys.argv[1]
if MODE == "stopafter": os.environ["ROTN_PAIRS_STOP_AFTER"] = "CH02 body-34"
import tempfile; HERE = pathlib.Path(__file__).resolve(); root = pathlib.Path(tempfile.mkdtemp()); os.chdir(root)
fake = types.ModuleType("common")
fake.ROOT = root
class FaceStub:
    def all(self, img): return [types.SimpleNamespace(pose=[0, 8.0], bbox=[645, 450, 900, 780])]   # master pixels
fake.Face = FaceStub
def _open(p):
    m = types.SimpleNamespace(size=(1536, 1920 if "face" in str(p) else 2304)); m.convert = lambda mode: m; return m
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
    r = fake_row(c, shot, tag, "ROTN_ANCHOR_POSE" in env)
    r["box"] = M(r["box"]); return r, MASTER[shot]
def fake_row(c, shot, tag, posed):
    if not posed:   # no-skeleton control: drawn at the live angle; CH02 face-34's prompt moves identity by 0.08
        return {"arc": 0.62 + (0.08 if (c["id"], shot) == ("02", "face-34") else 0.01), "yaw": 9.0, "box": [430, 300, 600, 520]}
    t = fake_anchors.turn
    yaw = 0.8 * t + 2.0
    if MODE == "noturn" and c["id"] == "02": yaw = 5.0
    framing_off = 1.12 if (MODE == "badframe" or (MODE == "fallback" and tag.startswith("frontal"))) else 1.0
    h = 220 * (framing_off if not tag.startswith("reposed") else 1.0)
    if MODE == "badframe" and not tag.startswith("reposed") and tag.endswith("-2"): h = 220 * 1.12  # rescale never fixes it
    arc = (0.72 - 0.005 * abs(yaw) if MODE == "heldstop" else 0.80 - 0.004 * abs(yaw)) - (0.02 if c["id"] == "03" else 0)
    return {"arc": round(arc, 3), "yaw": round(yaw, 1), "box": [430, 300, 600, 300 + h]}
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
fake_anchors.cal_calls = 0
P.calibrate(str(cast)); cal = json.loads(P.CAL.read_text()); print("CAL", cal["face-34"]["a"], cal["face-34"]["b"], cal["face-34"]["turn_for_target"])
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
print("EXIT", code)
print("renders", len(calls))
recs = [json.loads(l) for l in open(P.LOG)]
for r in recs: print(r["character"], r["anchor"], "framed", r["framing_matched"], [x["kind"] + ("*" if x["framed"] else "") + f"@{x['turn']:.1f}" for x in r["controls"]], "drop", r.get("drop"), "gain", r.get("gain"), "shift", r["prompt_shift"], "conf", r["prompt_confounded"], "fit", r["in_fit"], "reposed yaws", [x["row"]["yaw"] for x in r["reposed"]])
assert len({(r["character"], r["anchor"]) for r in recs}) == len(recs), "a pair recorded twice"
for r in recs:   # every box pairs.py used is in canvas pixels; the master box is kept beside it
    for x in r["reposed"] + r["controls"]:
        row = x["row"]
        if row: assert row["box"] == [round(v / 1.5, 1) for v in row["master_box"]], row
    for x in r["controls"]:   # low-yaw targets: 12 deg face, 30 deg body, through the calibration
        if x["kind"] == "lowyaw":
            want = P.turn_for(cal, r["anchor"], {"face-34": 12.0, "body-34": 30.0}[r["anchor"]])
            assert abs(x["turn"] - want) < 1e-6, (r["anchor"], x["turn"], want)
prows = [json.loads(l) for l in open(P.OUT / "pair_rows.jsonl")]
assert len(prows) == len(recs) and all(r["rule"] == "pair" and r["counts_toward_held_stop"] is False for r in prows)
assert cast.read_bytes() == before, "the cast held-count file changed"
fit = json.loads((P.OUT / "fit.json").read_text()) if (P.OUT / "fit.json").exists() else None
print("pair states", [r["state"] for r in prows], "| fit", fit and {k: fit.get(k) for k in ("in_fit", "pairs_held", "held_stop")})
want_code = {"normal": None, "fallback": None, "badframe": 4, "heldstop": 7, "resume": None, "noturn": None, "stopafter": 8}[MODE]
if MODE == "noturn":
    for r in recs:
        if r["character"] == "CH02":
            assert r["retry"] == "cap" and len(r["reposed"]) == 1 and r["skeleton_confounded"] and not r["in_fit"], r
            assert abs(r["retry_turn_wanted"]) > 1.5 * abs(r["reposed"][0]["turn"])
        else:
            assert r["retry"] == "not_needed" and not r["skeleton_confounded"] and r["in_fit"] == (r["prompt_shift"] <= 0.06)
    assert [l["skeleton_confounded"] for l in fit["labels"]].count(True) == 2
if MODE == "stopafter": assert len(recs) == 6 and recs[-1]["character"] == "CH02" and recs[-1]["anchor"] == "body-34"
assert code == want_code, (code, want_code)
if fit and fit.get("respec"):
    rs = fit["respec"]; assert all(abs(x["drop_from_live"] - (-x["offset"] + x["drop"])) < 0.0015 for x in rs["pairs"]), rs
    print("respec rate", rs["rate_per_10"], "spread", rs["rate_min"], rs["rate_max"], "offset mean", rs["offset_mean"])
if MODE == "heldstop": assert fit and fit["pairs_held"] == 8 and fit["held_stop"] and fit["in_fit"] == 7
print("OK", MODE, "| boxes in canvas pixels | pair rows apart from the cast file, which is unchanged")
