"""Self-test of skeleton.py (numpy and PIL only): framing by construction, hidden far ear, mirror for negative yaw,
body shots drawn as the close-up is (arms and hips kept, legs dropped, no ankle clamp)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "scripts"))
import numpy as np
import skeleton as S
P = S.placement((400, 300, 620, 600), "face-34", (1024, 1280))
f, r, lo = (S.points(y, *P, legs=False) for y in (0, 37, 12))
assert f[1] == r[1] == lo[1] and f[2][1] == r[2][1]          # same neck and shoulder height: framed alike
assert f[16] and f[17] and r[17] is None and r[16]            # frontal: both ears; turned right: far ear hidden
assert r[0][0] > f[0][0] and abs(f[2][0] - f[1][0]) > abs(r[2][0] - r[1][0])   # nose moves right, shoulders narrow
assert abs((f[14][0] + f[15][0]) / 2 - f[0][0]) < 1e-6       # frontal head symmetric
MIRROR = {0: 0, 1: 1, 2: 5, 3: 6, 4: 7, 5: 2, 6: 3, 7: 4, 8: 11, 9: 12, 10: 13, 11: 8, 12: 9, 13: 10, 14: 15, 15: 14, 16: 17, 17: 16}
for y in (12, 25, 37.5, 50.7):                                # negative yaw (CH03) is the exact mirror of positive
    pos, neg = S.points(y, *P, legs=False), S.points(-y, *P, legs=False)
    for k, j in MIRROR.items():
        assert (neg[k] is None) == (pos[j] is None), (y, k)
        if neg[k]: assert abs(neg[k][0] - (2 * P[0] - pos[j][0])) < 1e-6 and abs(neg[k][1] - pos[j][1]) < 1e-6, (y, k)
PB = S.placement((403.5, 160.6, 574.7, 387.2), "body-34", (1024, 1536))   # CH00's live body-34 box, canvas pixels
assert abs(S.SCALE - 1 / 1.2) < 1e-9 and abs(PB[2] - (387.2 - 160.6) / 0.75 / 1.2) < 1e-6   # method calibration 1/1.2
assert abs(PB[1] - ((160.6 + 387.2) / 2 - 0.1 * PB[2])) < 1e-6 and PB == S.placement((403.5, 160.6, 574.7, 387.2), "face-34", (1024, 1280))
for y in (0, 28, 40):                                          # body shot = the close-up's skeleton at the face's own scale
    a = np.asarray(S.skeleton(y, PB, "body-34", (1024, 1536))); pts = S.points(y, *PB, legs=False)
    assert all(pts[k] for k in (2, 3, 4, 5, 6, 7, 8, 11)) and not any(pts[k] for k in (9, 10, 12, 13))   # arms, hips; no legs
    ys, xs = np.nonzero(a.sum(axis=2)); assert ys.max() <= max(p[1] for p in pts if p) + 5       # nothing below the hips
    assert ys.max() > PB[1] + 0.85 * PB[2] + 50                                                  # the torso is drawn
    fc = np.asarray(S.skeleton(y, PB, "face-34", (1024, 1536))); assert (a == fc).all()
assert S.skeleton(37, P, "face-34", (1024, 1280)).size == (1024, 1280)
print("skeleton self-test passes")
