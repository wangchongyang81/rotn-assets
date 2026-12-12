"""Validate re-posed anchor rows and run the held-count circuit breaker (PLAN-clothed.md step 5).
Every row must name the rule it was scored under, and the bar must be the bar that rule gives.
Rules (the higher bar wins inside each):
  flat            bar = max(0.55, live)                      floor plus the like-for-like per-anchor rule
  cast_allowance  bar = max(0.55, live - rate x gain)        the eight-pair fit adopted an allowance
  exception       bar = max(0.50, live - rate x gain)        CH09, CH14, CH27: 0.50 stop plus allowance
gain = max(0, |yaw| - |yaw_live|), rate per degree.
States:
  kept            cleared its bar (and yaw 30-45, gate 0)
  held            closed hold: two tries, still under its bar
  held_skipped    skipped for cause (e.g. CH09's rebuild trigger): did not clear, stays OPEN and queued
                  for rebuild; no render, so no yaw or arc; needs a reason
  frontal         yaw under 30 after two tries: logged, not held
held and held_skipped both count toward the stop: the 11th stops the run (exit 3).
A missing or unknown rule, state or field, a bar that does not match its rule, or a state that does not
match the numbers fails loudly (exit 2). Nothing defaults.
Usage: repose_check.py <rows.jsonl>"""
import json, sys
FLOOR, STOP, YAW, STOP_AT = 0.55, 0.50, (30.0, 45.0), 11
RULES = {"flat", "cast_allowance", "exception"}
STATES = {"kept", "held", "held_skipped", "frontal"}
def fail(msg):
    print("FAIL LOUD:", msg, file=sys.stderr); sys.exit(2)
def need(r, k, who):
    if k not in r or r[k] is None: fail(f"{who}: no {k} (got {r.get(k, 'missing')!r})")
    return r[k]
held = []
for n, line in enumerate(open(sys.argv[1]), 1):
    if not line.strip(): continue
    r = json.loads(line); who = f"row {n} {r.get('character')} {r.get('anchor')}"
    rule, state = need(r, "rule", who), need(r, "state", who)
    if rule not in RULES: fail(f"{who}: unknown rule {rule!r}")
    if state not in STATES: fail(f"{who}: unknown state {state!r}")
    live = need(r, "arc_live", who)
    if state == "held_skipped":
        need(r, "reason", who); held.append(f"{who} (skipped for cause: {r['reason']}; open, queued for rebuild)")
        print(f"{who}: held_skipped | rule {rule} | {r['reason']}")
    else:
        yaw, arc, ylive, bar = need(r, "yaw", who), need(r, "arc", who), need(r, "yaw_live", who), need(r, "bar", who)
        rate = need(r, "rate", who) if rule != "flat" else 0.0
        gain = max(0.0, abs(yaw) - abs(ylive))
        want = max(FLOOR, live) if rule == "flat" else max(FLOOR if rule == "cast_allowance" else STOP, live - rate * gain)
        if abs(want - bar) > 0.0005: fail(f"{who}: bar {bar} does not match rule {rule} (expected {want:.3f})")
        turned, cleared = YAW[0] <= abs(yaw) <= YAW[1], arc >= bar and r.get("gate_ok") is True
        if state == "kept" and not (turned and cleared): fail(f"{who}: kept but yaw {yaw} / arc {arc} vs bar {bar:.3f}")
        if state == "held" and cleared and turned: fail(f"{who}: held but it clears its bar")
        if state == "frontal" and turned: fail(f"{who}: frontal but yaw {yaw} is in 30-45")
        if state == "held": held.append(f"{who} (arc {arc} under bar {bar:.3f}, rule {rule})")
        print(f"{who}: {state} | rule {rule}" + (f" rate {rate}/deg" if rule != "flat" else "")
              + f" | yaw {yaw} (live {ylive}, gain {gain:.1f}) | arc {arc} vs bar {bar:.3f} (live {live})")
    if len(held) >= STOP_AT:
        print(f"STOP: {len(held)} anchors held (limit 10 of 63); the rule is over-tight, report before continuing")
        for h in held: print("  held:", h)
        sys.exit(3)
print(f"held so far: {len(held)} of the 10 allowed")
