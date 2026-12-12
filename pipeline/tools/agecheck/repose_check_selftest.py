"""Self-test of repose_check.py's control rules (owner, after run 8): bar = max(floor, control - rate x gain) with gain from
the control's yaw, band 30-38, coverage on kept. Usage: python repose_check_selftest.py"""
import json, pathlib, subprocess, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent; RC = HERE / "repose_check.py"


def row(**kw):
    r = {"character": "CH04", "anchor": "face-34", "rule": "control", "arc_live": 0.62, "yaw_live": 9.0, "gate_ok": True,
         "rate": 0.0032, "arc_control": 0.66, "yaw_control": 1.0, "yaw": 33.0, "covered": 0.6}
    r.update(kw)
    floor = 0.55 if r["rule"] == "control" else 0.50
    r.setdefault("bar", round(max(floor, r["arc_control"] - r["rate"] * max(0.0, abs(r["yaw"]) - abs(r["yaw_control"]))), 3))
    return r


def check(rows):
    p = pathlib.Path(tempfile.mkdtemp()) / "rows.jsonl"; p.write_text("".join(json.dumps(r) + "\n" for r in rows))
    out = subprocess.run([sys.executable, str(RC), str(p)], capture_output=True, text=True)
    return out.returncode, out.stdout + out.stderr


# control 0.66 at 1 deg, yaw 33: bar = max(0.55, 0.66 - 0.0032 x 32) = 0.5576
k = row(arc=0.57, state="kept"); assert abs(k["bar"] - 0.558) < 1e-9, k
code, out = check([k]); assert code == 0 and "kept | rule control" in out and "control 0.66" in out, out
code, out = check([row(arc=0.57, state="held")]); assert code == 2 and "held but it clears" in out, out
code, out = check([row(arc=0.57, state="kept", bar=0.62)]); assert code == 2 and "does not match rule control" in out, out
code, out = check([row(arc=0.57, state="kept", covered=0.40)]); assert code == 2 and "coverage under 0.45" in out, out
code, out = check([row(arc=0.57, state="held", covered=0.40)]); assert code == 0, out          # held on coverage alone
code, out = check([row(arc=0.57, yaw=40.0, state="kept")]); assert code == 2, out              # over the 38 cap
code, out = check([row(arc=0.57, yaw=40.0, state="held")]); assert code == 0, out              # over the cap is held
code, out = check([row(arc=0.57, yaw=40.0, state="frontal")]); assert code == 2 and "frontal but" in out, out
code, out = check([row(arc=0.60, yaw=25.0, state="frontal")]); assert code == 0, out
# the floor binds below control 0.656 at gain 33 (owner): control 0.60 -> bar 0.55 whatever the rate
f = row(arc_control=0.60, yaw_control=0.0, yaw=33.0, arc=0.551, state="kept"); assert f["bar"] == 0.55, f
assert check([f])[0] == 0
x = row(rule="control_exception", arc_control=0.56, arc=0.51, state="kept"); assert x["bar"] == 0.5, x
assert check([x])[0] == 0
code, out = check([{k: v for k, v in row(arc=0.57, state="kept").items() if k != "arc_control"}]); assert code == 2 and "no arc_control" in out
code, out = check([{k: v for k, v in row(arc=0.57, state="kept").items() if k != "covered"}]); assert code == 2 and "no covered" in out
# eleven held stops the run (exit 3); legacy rows still read
held = [row(character=f"CH{n:02d}", arc=0.50, state="held") for n in range(4, 15)]
code, out = check(held); assert code == 3 and "STOP: 11 anchors held" in out, out
legacy = json.loads((HERE.parents[2] / "handoff/agecheck/run2/repose_rows.jsonl").read_text().splitlines()[0])
assert check([legacy, k])[0] == 0
print("OK repose_check control rules | floor binds under control 0.656 | cap 38 | coverage | stop at 11")
