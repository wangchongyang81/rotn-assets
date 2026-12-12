"""Self-test of skeleton.py (numpy and PIL only): framing by construction, hidden far ear, mirror, body shots head and neck only."""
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
PB = S.placement((403.5, 160.6, 574.7, 387.2), "body-34", (1024, 1536))   # CH00's live body-34 box, canvas pixels
assert abs(PB[2] - (387.2 - 160.6) / 0.75) < 1e-6 and PB == S.placement((403.5, 160.6, 574.7, 387.2), "face-34", (1024, 1280))
import numpy as np                                                    # head unit = the face's own: no ankle clamp
for y in (0, 37):
    a = np.asarray(S.skeleton(y, PB, "body-34", (1024, 1536))).sum(axis=2); ys, xs = np.nonzero(a)
    hp = [p for k, p in enumerate(S.points(y, *PB, legs=False)) if k in S.HEAD_NECK and p]
    assert ys.max() <= max(p[1] for p in hp) + 5 and xs.min() >= min(p[0] for p in hp) - 5 and xs.max() <= max(p[0] for p in hp) + 5
assert ys.max() < PB[1] + 0.85 * PB[2] + 5                            # nothing drawn below the neck: the body is free
assert S.skeleton(37, P, "face-34", (1024, 1280)).size == (1024, 1280)
print("skeleton self-test passes")
