"""Validate re-posed anchor rows and run the held-count circuit breaker (PLAN-clothed.md step 5).
Every row must name the rule it was scored under, and the bar must be the bar that rule gives.
Rules (the higher bar wins inside each):
  flat            bar = max(0.55, live)                      floor plus the like-for-like per-anchor rule
  cast_allowance  bar = max(0.55, live - rate x gain)        the eight-pair fit adopted an allowance
  exception       bar = max(0.50, live - rate x gain)        CH09, CH14, CH27: 0.50 stop plus allowance
  control         bar = max(0.55, control - rate x gain)     the face ladder (owner, after run 8): control is a skeleton
                                                             frontal render of the same anchor at the used draw's seed,
                                                             framed to it; gain is measured from the control's yaw
  control_exception  bar = max(0.50, control - rate x gain)  the same, for CH09, CH14, CH27
gain = max(0, |yaw| - |yaw_live|) for the live-based rules, max(0, |yaw| - |yaw_control|) for the control rules; rate per
degree. The yaw band is 30-45 for the live-based rules and 30-38 for the control rules (owner, after run 8: yaw capped at
38). A control-rule row also needs its outfit coverage (covered), and kept needs coverage >= 0.45.
States:
  kept            cleared its bar (and yaw in the rule's band, gate 0; control rules: coverage)
  held            closed hold: two tries, still under its bar
  held (no draw)  typed bistable by the probe (yaw at 60 under 30) or its sweep (no bracket): no draw, no control, no bar;
                  needs no_draw, hold:bistable, the probe's reads and the route (owner, 09:2x)
  held_skipped    skipped for cause (e.g. CH09's rebuild trigger): did not clear, stays OPEN and queued
                  for rebuild; no render, so no yaw or arc; needs a reason
  frontal         yaw under 30 after two tries: logged, not held
held and held_skipped both count toward the stop: the 11th stops the run (exit 3).
Phase count (owner, after the probe): a row with a "phase" field is a planned draw and is set aside from the 11-held
count. Each phase stops on its own at its 3rd hold:identity row (exit 3): the bar check the guard exists for. Cap and
frontal holds after a planned draw are expected, log a next aim, and do not stop it. hold:likeness (owner, after phase 7:
coverage under 0.45, in band or under the 30 floor) is held and counts as held, but not toward the 3-identity stop. A
likeness row over the cap or at coverage 0.45 or more fails loudly (exit 2).
Re-entry (owner, 08:4x): a later row for the same character and anchor must name the row it replaces ("replaces": its
line number); only the latest row counts, and each replacement is logged. A repeat without "replaces" fails loudly.
A missing or unknown rule, state or field, a bar that does not match its rule, or a state that does not
match the numbers fails loudly (exit 2). Nothing defaults.
Usage: repose_check.py <rows.jsonl>"""
import json, sys
FLOOR, STOP, YAW, STOP_AT = 0.55, 0.50, (30.0, 45.0), 11
PHASE_IDENTITY_STOP = 3
YAW_CONTROL, COVERED = (30.0, 38.0), 0.45
CONTROL_RULES = {"control", "control_exception"}
RULES = {"flat", "cast_allowance", "exception"} | CONTROL_RULES
STATES = {"kept", "held", "held_skipped", "frontal"}
def fail(msg):
    print("FAIL LOUD:", msg, file=sys.stderr); sys.exit(2)
def need(r, k, who):
    if k not in r or r[k] is None: fail(f"{who}: no {k} (got {r.get(k, 'missing')!r})")
    return r[k]
held, seen = {}, {}   # held: (character, anchor) -> description, latest row only; seen: key -> (line, state)
phase_held = {}       # key -> (phase, hold_type, description) for rows with a phase field, latest row only
for n, line in enumerate(open(sys.argv[1]), 1):
    if not line.strip(): continue
    r = json.loads(line); who = f"row {n} {r.get('character')} {r.get('anchor')}"
    key = (r.get("character"), r.get("anchor"))
    if key in seen:
        if r.get("replaces") != seen[key][0]:
            fail(f"{who}: a second row for {key} must name the row it replaces ({seen[key][0]}), got {r.get('replaces')!r}")
        print(f"{who}: REPLACES row {seen[key][0]} ({seen[key][1]}; {seen[key][2]}): only this row counts now")
        held.pop(key, None); phase_held.pop(key, None)
    elif r.get("replaces") is not None:
        fail(f"{who}: replaces row {r['replaces']}, but no earlier row for {key}")
    seen[key] = (n, r.get("state"), r.get("hold_type"))
    rule, state = need(r, "rule", who), need(r, "state", who)
    if rule not in RULES: fail(f"{who}: unknown rule {rule!r}")
    if state not in STATES: fail(f"{who}: unknown state {state!r}")
    live = need(r, "arc_live", who)
    if state == "held" and r.get("no_draw") is True:   # owner (09:2x): typed bistable by the probe or its sweep, no draw
        if r.get("hold_type") != "hold:bistable" or r.get("hold_reason") not in ("bistable_probe_under_30_at_60", "bistable_probe_under_30_at_78", "bistable_probe_turn_back", "bistable_no_bracket"):
            fail(f"{who}: a no-draw hold must be hold:bistable (probe or no bracket), got {r.get('hold_type')!r} {r.get('hold_reason')!r}")
        need(r, "probe", who); need(r, "route", who)
        held[key] = f"{who} (bistable, no draw: {r['hold_reason']}; {r['route']})"
        print(f"{who}: held, no draw | {r['hold_reason']} | probe along-yaw {r['probe'].get('along')}")
    elif state == "held_skipped":
        need(r, "reason", who); held[key] = f"{who} (skipped for cause: {r['reason']}; open, queued for rebuild)"
        print(f"{who}: held_skipped | rule {rule} | {r['reason']}")
    else:
        yaw, arc, ylive, bar = need(r, "yaw", who), need(r, "arc", who), need(r, "yaw_live", who), need(r, "bar", who)
        rate = need(r, "rate", who) if rule != "flat" else 0.0
        if rule in CONTROL_RULES:
            ref, yref, band = need(r, "arc_control", who), need(r, "yaw_control", who), YAW_CONTROL
            cov = need(r, "covered", who); cov_ok = cov >= COVERED
            floor = FLOOR if rule == "control" else STOP
        else:
            ref, yref, band, cov_ok = live, ylive, YAW, True
            floor = FLOOR if rule in ("flat", "cast_allowance") else STOP
        gain = max(0.0, abs(yaw) - abs(yref))
        want = max(FLOOR, live) if rule == "flat" else max(floor, ref - rate * gain)
        if abs(want - bar) > 0.0005: fail(f"{who}: bar {bar} does not match rule {rule} (expected {want:.3f})")
        turned, cleared = band[0] <= abs(yaw) <= band[1], arc >= bar and r.get("gate_ok") is True and cov_ok
        if state == "kept" and not (turned and cleared): fail(f"{who}: kept but yaw {yaw} / arc {arc} vs bar {bar:.3f}"
                                                            + ("" if cov_ok else f" / coverage under {COVERED}"))
        if r.get("hold_type") not in (None, "hold:cap", "hold:frontal", "hold:identity", "hold:likeness", "hold:draw-unstable", "hold:skipped", "hold:bistable"):
            fail(f"{who}: hold_type {r.get('hold_type')!r}")
        if r.get("hold_type") == "hold:likeness" and not (state == "held" and abs(yaw) <= band[1] and r.get("covered", 1.0) < COVERED):
            fail(f"{who}: hold:likeness needs a held row in band or under the floor with coverage under {COVERED} "
                 f"(yaw {yaw}, coverage {r.get('covered')})")
        if r.get("hold_reason") not in (None, "draw_unstable", "mean_of_three_under_bar", "over_cap_after_reaim", "under_band_after_reaim", "bistable_no_bracket", "bistable_under_15_no_sweep"): fail(f"{who}: hold_reason {r.get('hold_reason')!r}")
        if state == "held" and cleared and turned and r.get("hold_reason") != "draw_unstable": fail(f"{who}: held but it clears its bar")
        if state == "frontal" and (turned or abs(yaw) > band[1]): fail(f"{who}: frontal but yaw {yaw} is not under {band[0]:g}")
        if state == "held":
            desc = f"{who} (arc {arc} under bar {bar:.3f}, rule {rule}, {r.get('hold_type')})"
            if r.get("phase"): phase_held[key] = (r["phase"], r.get("hold_type"), desc)
            else: held[key] = desc
        print(f"{who}: {state} | rule {rule}" + (f" rate {rate}/deg" if rule != "flat" else "")
              + f" | yaw {yaw} ({'control' if rule in CONTROL_RULES else 'live'} {yref}, gain {gain:.1f})"
              + f" | arc {arc} vs bar {bar:.3f} (live {live}" + (f", control {ref}" if rule in CONTROL_RULES else "") + ")")
    if len(held) >= STOP_AT:
        print(f"STOP: {len(held)} anchors held (limit 10 of 63); the rule is over-tight, report before continuing")
        for h in held.values(): print("  held:", h)
        sys.exit(3)
    by_phase = {}
    for ph, ht, d in phase_held.values():
        if ht == "hold:identity": by_phase.setdefault(ph, []).append(d)
    for ph, ds in by_phase.items():
        if len(ds) >= PHASE_IDENTITY_STOP:
            print(f"STOP: phase {ph}: {len(ds)} hold:identity rows (stop at {PHASE_IDENTITY_STOP}); report before continuing")
            for d in ds: print("  held:", d)
            sys.exit(3)
print(f"held so far: {len(held)} of the 10 allowed")
for ph in sorted({v[0] for v in phase_held.values()}):
    rows = [v for v in phase_held.values() if v[0] == ph]
    ident = sum(1 for v in rows if v[1] == "hold:identity"); like = sum(1 for v in rows if v[1] == "hold:likeness")
    print(f"phase {ph}: {len(rows)} held, {ident} hold:identity of the {PHASE_IDENTITY_STOP} that stop it"
          + (f", {like} hold:likeness (not counted)" if like else ""))
