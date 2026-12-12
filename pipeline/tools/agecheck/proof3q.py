"""Read a fixed-wording verdict run and judge its three-quarter frames on the two-part bar.
Bar per 3q frame: |yaw| 30-45 degrees AND ArcFace to her approved hero >= 0.55 (floor), both read from
the same row. Reported against the 0.657 face target and the front frame's ArcFace at the same seed.
A missing or null yaw or arc, a row not rendered with the fixed wording, or no 3q rows fails loudly
(exit 2); nothing defaults. Exit 0 = every 3q frame passes; exit 1 = hold (reason printed).
Usage: proof3q.py <scores.json>"""
import json, sys
FLOOR, TARGET, YAW = 0.55, 0.657, (30.0, 45.0)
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
verdicts = []
for r in q:
    if need(r, "wording") != "fixed": fail(f"seed {r['seed']} wording {r['wording']!r}, not fixed")
    yaw, arc = need(r, "yaw"), need(r, "arc")          # same row, same face
    f = front.get(r["seed"]); farc = need(f, "arc") if f else None
    turns, keeps = YAW[0] <= abs(yaw) <= YAW[1], arc >= FLOOR
    v = "PASS" if turns and keeps and r["gate_ok"] else \
        "HOLD gate 0 turned it down" if not r["gate_ok"] else \
        "HOLD turns but loses the face (arc under 0.55): wording not used alone, skeleton" if turns else \
        f"HOLD yaw {yaw} outside 30-45"
    verdicts.append(v.startswith("PASS"))
    print(f"3q seed {r['seed']}: yaw {yaw} | arc {arc} (floor {FLOOR}, target {TARGET}, gap to target {arc - TARGET:+.3f}) "
          f"| front arc {farc} (3q minus front {arc - farc:+.3f}) | age {r.get('age_est')} | {v}" if farc is not None else
          f"3q seed {r['seed']}: yaw {yaw} | arc {arc} | front arc missing | {v}")
print("PROOF", "PASS" if all(verdicts) else "HOLD", f"({sum(verdicts)} of {len(verdicts)} 3q frames pass)")
sys.exit(0 if all(verdicts) else 1)
