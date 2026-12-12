"""Read a fixed-wording verdict run and judge its three-quarter frames on the two-part bar.
Bar per 3q frame: |yaw| 30-45 degrees AND ArcFace to her approved hero >= 0.55 (floor), both read from
the same row. A turned frame under 0.55 holds as a floor miss; under 0.50 it holds as below the absolute
stop (same action, the skeleton; different severity). Reported against the 0.657 face target and the front frame's ArcFace at the same seed.
The front frame at the same seed is the control: same run, same lock, same seed, only the wording
differs. With a reference run (the 31.75 both_neg run, `clothed`), each front frame must reproduce the
reference front frame's age read at the same seed, or the comparison is not like-for-like.
A missing or null yaw or arc, a row not rendered with the fixed wording, no 3q rows, a 3q frame with no
front control, or a front control that does not reproduce the reference fails loudly (exit 2); nothing
defaults. Exit 0 = every 3q frame passes; exit 1 = hold (reason printed).
Usage: proof3q.py <scores.json> [<reference scores.json>]"""
import json, sys
FLOOR, STOP, TARGET, YAW = 0.55, 0.50, 0.657, (30.0, 45.0)
def fail(msg):
    print("FAIL LOUD:", msg, file=sys.stderr); sys.exit(2)
rec = json.load(open(sys.argv[1]))
rows = rec["frames"]
def need(r, k):
    if k not in r or r[k] is None:
        fail(f"{r.get('view')} seed {r.get('seed')} has no {k} (got {r.get(k, 'missing')!r})")
    return r[k]
q = [r for r in rows if r["view"] == "3q"]
if not q: fail("no 3q rows")
front = {r["seed"]: r for r in rows if r["view"] == "front"}
if len(sys.argv) > 2:                                   # the front frames must reproduce the reference run
    ref = {r["seed"]: r for r in json.load(open(sys.argv[2]))["frames"] if r["view"] == "front"}
    for sd, f in sorted(front.items()):
        if sd not in ref: fail(f"front seed {sd} has no reference frame")
        a, b = f.get("age_est"), ref[sd].get("age_est")
        if a is None or a != b: fail(f"front seed {sd} read {a}, reference {b}: control not reproduced")
        print(f"control front seed {sd}: age {a} = reference {b} (reproduced)")
verdicts = []
for r in q:
    if need(r, "wording") != "fixed": fail(f"seed {r['seed']} wording {r['wording']!r}, not fixed")
    yaw, arc = need(r, "yaw"), need(r, "arc")          # same row, same face
    f = front.get(r["seed"])
    if f is None: fail(f"3q seed {r['seed']} has no front control at the same seed")
    farc = need(f, "arc")
    turns, keeps = YAW[0] <= abs(yaw) <= YAW[1], arc >= FLOOR
    v = "PASS" if turns and keeps and r["gate_ok"] else \
        "HOLD gate 0 turned it down" if not r["gate_ok"] else \
        "HOLD below the 0.50 absolute stop (not a near miss): wording not used alone, skeleton" if turns and arc < STOP else \
        "HOLD floor miss (0.50 to 0.55): wording not used alone, skeleton" if turns else \
        f"HOLD yaw {yaw} outside 30-45"
    verdicts.append(v.startswith("PASS"))
    print(f"3q seed {r['seed']}: yaw {yaw} (front {f.get('yaw')}) | arc {arc} (floor {FLOOR}, target {TARGET}, "
          f"gap to target {arc - TARGET:+.3f}) | front arc {farc} (3q minus front {arc - farc:+.3f}) | age {r.get('age_est')} | {v}")
print("PROOF", "PASS" if all(verdicts) else "HOLD", f"({sum(verdicts)} of {len(verdicts)} 3q frames pass)")
sys.exit(0 if all(verdicts) else 1)
