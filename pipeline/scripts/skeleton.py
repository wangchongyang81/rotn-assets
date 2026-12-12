"""Synthetic OpenPose skeletons at a chosen head yaw, for the re-pose pairs (handoff/PLAN-clothed.md step 5).

A fixed 3D keypoint template (units: one head height, y down, z toward the camera, origin at the head's
centre) is turned about the vertical axis and projected. The head turns by `yaw`; the shoulders and body by
`body` (default 0.7 of the head's turn, a three-quarter stance). Placement is (cx, cy, unit): the head
centre in pixels and the pixels per head height. Two skeletons built with the same placement are framed
alike by construction, whatever their yaw: that is how the frontal control is framed to the re-posed frame.

Both shots draw the same skeleton (owner 2026-12-12, after run 4): head, neck, shoulders, arms and hips, legs dropped,
at the face's own scale (no ankle clamp). History: run 2 drew the full skeleton with the ankles clamped into the frame,
which drew CH00's body-34 head at about 0.59 of her live face (177 px a head against 302). Run 4 drew the head and the
neck only and the head did not turn at all (2.0, 1.8, -0.6 deg at turns 25/40/55): on a body shot the torso carries the
turn (at turn 40 the torso is drawn at 28 deg and the head follows), so taking the torso away took the turn with it.
That run is a recorded negative. Whether the 0.59 head caused the body offset is untested: the run that removed the
clamp also removed the torso, and with it the turn.

Points the turn takes behind the head (an ear, an eye) are left out, as OpenPose leaves out what it cannot
see. Positive yaw moves the nose toward the image's right. The drawing matches posed.py: OpenPose's limb
order and colours, limbs as ellipses at 0.6 of their colour, 4 px wide, joints as 4 px dots. numpy and PIL only.
"""
import math, os
import numpy as np
from PIL import Image, ImageDraw

# OpenPose's 18: 0 nose, 1 neck, 2-4 right arm, 5-7 left arm, 8-10 right leg, 11-13 left leg, 14/15 eyes, 16/17 ears.
# The subject's right is the image's left when she faces the camera, so right-side points have negative x.
# Adult proportions in head heights: eyes 0.29 apart, head 0.72 wide at the ears, shoulders 1.7 wide.
HEAD = {0: (0.0, 0.10, 0.50), 14: (-0.145, -0.05, 0.40), 15: (0.145, -0.05, 0.40), 16: (-0.36, 0.02, 0.0), 17: (0.36, 0.02, 0.0)}
BODY = {1: (0.0, 0.85, 0.0), 2: (-0.85, 0.95, 0.0), 3: (-1.0, 2.25, 0.05), 4: (-0.95, 3.35, 0.15),
        5: (0.85, 0.95, 0.0), 6: (1.0, 2.25, 0.05), 7: (0.95, 3.35, 0.15),
        8: (-0.55, 3.45, 0.0), 9: (-0.55, 5.25, 0.05), 10: (-0.55, 7.05, 0.0),
        11: (0.55, 3.45, 0.0), 12: (0.55, 5.25, 0.05), 13: (0.55, 7.05, 0.0)}
LIMBS = [(1, 2), (1, 5), (2, 3), (3, 4), (5, 6), (6, 7), (1, 8), (8, 9), (9, 10), (1, 11), (11, 12), (12, 13),
         (1, 0), (0, 14), (14, 16), (0, 15), (15, 17)]
COLOURS = [(255, 0, 0), (255, 85, 0), (255, 170, 0), (255, 255, 0), (170, 255, 0), (85, 255, 0), (0, 255, 0), (0, 255, 85),
           (0, 255, 170), (0, 255, 255), (0, 170, 255), (0, 85, 255), (0, 0, 255), (85, 0, 255), (170, 0, 255),
           (255, 0, 255), (255, 0, 170), (255, 0, 85)]
# Method calibration (owner 2026-12-12, after run 6), not a bug fix: every skeleton render drew the face 1.16-1.23x the
# size the skeleton asked (face-box height, controls and re-posed alike, both shots), so the whole skeleton (it is drawn
# in head units) is scaled by 1/1.2 to land renders at the asked size. ROTN_SKELETON_SCALE overrides it (1.0 = the
# scale of runs 1-6), for a test that must change one thing only.
SCALE = float(os.environ.get("ROTN_SKELETON_SCALE", 1 / 1.2))
HIDDEN = -0.15   # a head point whose turned depth falls below this (behind the head's centre plane) is not drawn


def _turn(p, deg):
    x, y, z = p; t = math.radians(deg)
    return (x * math.cos(t) + z * math.sin(t), y, -x * math.sin(t) + z * math.cos(t))


def points(yaw, cx, cy, unit, body=None, legs=True):
    """The 18 OpenPose points in pixels (None where hidden or left out) for a head turned `yaw` degrees."""
    body = 0.7 * yaw if body is None else body
    pts = [None] * 18
    for k, p in HEAD.items():
        x, y, z = _turn(p, yaw)
        pts[k] = None if (k != 0 and z < HIDDEN) else (cx + unit * x, cy + unit * y)
    for k, p in BODY.items():
        if not legs and k in (9, 10, 12, 13):
            continue
        x, y, _ = _turn(p, body)
        pts[k] = (cx + unit * x, cy + unit * y)
    return pts


def draw(pts, size):
    W, H = size; canvas = Image.new("RGB", (W, H)); d = ImageDraw.Draw(canvas)
    for (a, b), col in zip(LIMBS, COLOURS):
        if pts[a] is None or pts[b] is None:
            continue
        (x0, y0), (x1, y1) = pts[a], pts[b]
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2; half = math.hypot(x1 - x0, y1 - y0) / 2; ang = math.atan2(y1 - y0, x1 - x0)
        poly = [(mx + half * math.cos(t) * math.cos(ang) - 4 * math.sin(t) * math.sin(ang),
                 my + half * math.cos(t) * math.sin(ang) + 4 * math.sin(t) * math.cos(ang))
                for t in np.linspace(0, 2 * math.pi, 72, endpoint=False)]
        d.polygon(poly, fill=tuple(int(v * 0.6) for v in col))
    for p, col in zip(pts, COLOURS):
        if p is not None:
            d.ellipse([p[0] - 4, p[1] - 4, p[0] + 4, p[1] + 4], fill=col)
    return canvas


def placement(face_box, shot, size):
    """(cx, cy, unit) from a face box (x0, y0, x1, y1) in pixels: one head height = the box's height / 0.75
    (a detector's box covers brow to chin, about three quarters of the head), and the head's centre a tenth
    of a head above the box's centre (the box leaves out the crown), then the unit times SCALE (the method
    calibration above). The same for both shots: a body shot draws no ankles, so nothing shrinks the head away
    from the face it is placed on."""
    x0, y0, x1, y1 = face_box
    unit = (y1 - y0) / 0.75 * SCALE; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 - 0.1 * unit
    return cx, cy, unit


def skeleton(yaw, place, shot, size):
    """The drawn skeleton, the same for both shots: arms and hips kept, legs dropped, no ankle clamp. `shot` is kept
    in the signature for the callers; it no longer changes the drawing."""
    cx, cy, unit = place
    return draw(points(yaw, cx, cy, unit, legs=False), size)
