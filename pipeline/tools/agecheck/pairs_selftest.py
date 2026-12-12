"""Self-test of pairs.py without a GPU: a stub common, a fake renderer (yaw = 0.8 x turn + 2, arc falls 0.005 per degree),
real skeletons and the real repose_check.py. Usage: python pairs_selftest.py normal|fallback|badframe
  normal    every frontal control frames; CH02 face-34 is prompt-confounded (shift 0.08); 8 pairs, 7 in the fit
  fallback  the frontal control never frames; the 12 deg low-yaw control does
  badframe  no control frames; two pairs in, the run stops (exit 4)"""
import sys, types, json, pathlib, importlib, importlib.util, os
MODE = sys.argv[1]
import tempfile; HERE = pathlib.Path(__file__).resolve(); root = pathlib.Path(tempfile.mkdtemp()); os.chdir(root)
fake = types.ModuleType("common")
fake.ROOT = root
class FaceStub:
    def all(self, img): return [types.SimpleNamespace(pose=[0, 8.0], bbox=[430, 300, 600, 520])]
fake.Face = FaceStub
fake.Image = types.SimpleNamespace(open=lambda p: types.SimpleNamespace(convert=lambda m: None))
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
def fake_render(c, shot, tag, seed, pose=None):
    calls.append((c["id"], shot, tag))
    import numpy as np
    if pose is None:   # no-skeleton control: drawn at the live angle; CH02 face-34's prompt moves identity by 0.08
        return {"arc": 0.62 + (0.08 if (c["id"], shot) == ("02", "face-34") else 0.01), "yaw": 9.0, "box": [430, 300, 600, 520]}
    a = np.asarray(pose).sum(axis=2); ys, xs = np.nonzero(a)
    # recover the turn from the drawing: nose shift is not available, so read the tag's turn from the pairs log via closure
    t = fake_render.turn
    yaw = 0.8 * t + 2.0
    framing_off = 1.12 if (MODE == "badframe" or (MODE == "fallback" and tag.startswith("frontal"))) else 1.0
    h = 220 * (framing_off if not tag.startswith("reposed") else 1.0)
    if MODE == "badframe" and not tag.startswith("reposed") and tag.endswith("-2"): h = 220 * 1.12  # rescale never fixes it
    arc = 0.72 - 0.005 * abs(yaw) - (0.02 if c["id"] == "03" else 0)
    return {"arc": round(arc, 3), "yaw": round(yaw, 1), "box": [430, 300, 600, 300 + h]}
orig_skel = P.S.skeleton
def spy(t, place, shot, size):
    fake_render.turn = t; return orig_skel(t, place, shot, size)
P.S.skeleton = spy
P.render = fake_render
rows = pathlib.Path("rows.jsonl"); rows.write_text("")
P.calibrate(str(rows)); cal = json.loads(P.CAL.read_text()); print("CAL", cal["face-34"]["a"], cal["face-34"]["b"], cal["face-34"]["turn_for_target"])
try:
    P.run(str(rows))
except SystemExit as e:
    print("EXIT", e.code)
print("renders", len(calls))
for l in open(P.LOG): r = json.loads(l); print(r["character"], r["anchor"], "framed", r["framing_matched"], [x["kind"] + ("*" if x["framed"] else "") for x in r["controls"]], "drop", r.get("drop"), "gain", r.get("gain"), "shift", r["prompt_shift"], "conf", r["prompt_confounded"], "fit", r["in_fit"], "reposed yaws", [x["row"]["yaw"] for x in r["reposed"]])
print(open(rows).read().count("\n"), "rows")
