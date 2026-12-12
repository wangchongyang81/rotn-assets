"""Self-test of skeleton.py (numpy and PIL only): framing by construction, hidden far ear, mirror, body fit."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "scripts"))
import skeleton as S
P = S.placement((400, 300, 620, 600), "face-34", (1024, 1280))
f, r, lo = (S.points(y, *P, legs=False) for y in (0, 37, 12))
assert f[1] == r[1] == lo[1] and f[2][1] == r[2][1]          # same neck and shoulder height: framed alike
assert f[16] and f[17] and r[17] is None and r[16]            # frontal: both ears; turned right: far ear hidden
assert r[0][0] > f[0][0] and abs(f[2][0] - f[1][0]) > abs(r[2][0] - r[1][0])   # nose moves right, shoulders narrow
assert abs((f[14][0] + f[15][0]) / 2 - f[0][0]) < 1e-6       # frontal head symmetric
m = S.points(-37, *P, legs=False); assert m[16] is None and m[17] and m[0][0] < f[0][0]
PB = S.placement((470, 150, 560, 270), "body-34", (1024, 1536)); assert S.points(37, *PB)[10][1] <= 0.97 * 1536 + 1e-6
assert S.skeleton(37, P, "face-34", (1024, 1280)).size == (1024, 1280)
print("skeleton self-test passes")
