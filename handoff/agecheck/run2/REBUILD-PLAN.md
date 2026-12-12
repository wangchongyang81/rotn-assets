# Rebuild plan, face-34 (draft for approval; render-free, no pod)

Source: ladder/rows-after-retype.jsonl (41 lines; CH09 lines 1ba4743f), PILOT.md. Numbers are from the rows.

## Where it stands

- Held 14 of 63. The breaker trips at 11, with 10 allowed, so at least 4 rows must clear.
- The 14 by type:
  - identity 4: CH01, CH06, CH07, CH08
  - likeness 2: CH21, CH26
  - bistable 4: CH04, CH11, CH12, CH13
  - cap 2: CH10, CH22
  - skipped 2: CH09's two rows
- A lock rebuild fixes identity, not pose (PILOT, 09:5x ruling). So the scope is set by type, not by the count.

## 1. Lock rebuild: 6 characters, 7 held rows

- CH06 (arc 0.521), CH07 (0.433), CH08 (0.455): identity at an in-band turn. Lock work was decided GO for these
  three earlier (PILOT 09:5x). The 68 lock hashes show no new lock since, so it has not run.
- CH01: identity, mean of three 0.527 against 0.55. All three draws at 52.0 read yaw 31.5, so the turn is spent.
  Route: rebuild, then draw with pose control (a three-quarter reference), not another skeleton turn past 50.
- CH26: arc 0.537, 0.013 under 0.55, and coverage 0.382 (now hold:likeness, arc_under_bar kept on the row).
  Route: rebuild for the arc, plus the outfit route in section 2 for the coverage. Draw at its landed turn, 36.53.
- CH09: the older-base rebuild already decided (an age job; her two rows stay held_skipped until it lands).
- None of the 6 has a kept anchor in the cast file, so no keep depends on these locks. The other locks must hash
  unchanged before and after. Each rebuilt lock re-passes gate 0 and the age read. No lock bar is lowered.
- Not in the rebuild:
  - CH21: arc 0.647 passes its 0.55 bar, so a new lock would not change why it is held.
  - The 31-anchor cast-wide rebuild: still NO-GO. 6 of the 14 held rows are pose-side, and a lock does not move a head.

## 2. Outfit coverage (no rebuild): CH21, and CH26 after its lock

- CH21 is in band (34.3 at 37.08, seed 8010) and over its bar. It fails only on coverage: 0.371 against 0.45.
- Route: redraw at the same turn and seed with the outfit tokens enforced, plus a frontal control. 2 renders.
- Clothed only: coverage under 0.45 is never kept, whatever its arc.

## 3. Pose control (no rebuild, no more aims): 12 anchors

- Bistable 4: CH04, CH11, CH12, CH13.
- Frontal with no row yet, 6: CH14, CH15, CH24, CH25, CH29, CH33 (peaks 19.7 to 29.6; CH29 3.3). Routed to pose
  control at 12:5x.
- CH10: its seed 8010 reads -3.3 at 42.18 and -45.4 at 43.62. That is 42 degrees of yaw over 1.44 degrees of turn: a
  step, not a slope. The logged aim 43.25 sits inside the step. Route: pose control. All four of its rows since run
  1 (11, 13, 32, 39) are holds.
- CH22: 42.18 reads 44.8, 44.27 reads 41.9 (mean of three), 50.11 reads 0.1. The logged aim 42.76 lies between the
  first two, both over the 38 cap, so it interpolates to about 44: over the cap again. Her age climbs 13 years
  across the probe's points. Route: pose control, age pass first.
- I can name 12 pose-control anchors, not the owner's 14. Those 12 are the 10 frontal from the probe typing, plus
  CH10 and CH22. CH16, CH31 and CH19, held pose-side after phase 6b, were kept in phase 7.

## Projection

- If the rebuild clears its 7 rows: 14 - 7 = 7 held. That is under the line, with 3 to spare.
- If it clears 4 of the 7: 10 held, exactly at the limit. Clearing 3 or fewer leaves the breaker tripped.
- CH21's coverage redraw is one more row, independent of the rebuild.
- The pose-control anchors stay held until a pose-control draw keeps them. The 6 frontal have no rows yet, so each
  one held when it runs adds to the count. Pose control has to keep about as many as it adds.

## Cost (estimates)

- Lock training: one recorded run took 41 minutes (PILOT, 02:32 to 03:13). 6 locks: about 4.1 GPU hours, about 3.00
  dollars at 0.72 an hour, before proofs and the gate.
- Redraws at the rebuilt locks: about 5 anchors x 3 renders x 60 s, about 15 minutes, about 0.20 dollars.
- CH21: 2 renders. Pose control, 12 anchors: about 3 renders each, about 36 minutes, about 0.45 dollars.

## Order, if approved

1. At pod-up: run retype_likeness.py on the volume's cast file (CH26, CH21), then check the CH09 hash and hash all locks.
2. CH21's coverage redraw (the cheapest row).
3. Lock rebuilds: CH06, CH07, CH08 first (already GO), then CH01 and CH26. CH09 on its own decided track.
   Hash every lock before and after; only the rebuilt character's lock may change.
4. A draw at each rebuilt lock, with a frontal control: CH01 by pose control, the others at their landed turns.
5. Pose control for the 12, tripwire armed on the first 5.

## For approval

- Scope: lock rebuild for CH01, CH06, CH07, CH08 and CH26, with CH09 on its own track. Not cast-wide.
- Routes: CH21 gets an outfit redraw, with no rebuild. CH10 and CH22 go to pose control, with no more aims.
- Whether CH01 goes to pose control after the rebuild (proposed) or gets one more skeleton draw.
