# Face-34 settled state, before the training pod (2026-12-13)

This is the state to carry into the emit. Sources: ladder/rows-after-retype.jsonl (CH09 lines 1ba4743f),
REBUILD-PLAN.md (8631ee1), PILOT.md.

## Owner's corrections (once each)

- CH21: "under floor" read row 35 (yaw 29.7, phase 6b), which row 40 supersedes. Row 40 is current: yaw 34.3 at 37.08,
  in band, arc 0.647 over its 0.55 bar, coverage 0.371. Likeness on coverage alone. The floor case stays in the rule
  because the self-test shows the tool would type row 35 "under floor"; CH21 is not its example.
- CH10 and CH22: 44.12 and 50.11 are phase-6 skeleton turns, not pose-control landings. Both are cap anchors, not
  frontal. Their routes are draws, not an acceptance rule.
- The four rows typed hold:bistable: the probe found no bistable, so the label is stale. They are frontal by yaw,
  CH04, CH11, CH12, CH13, under 30 at every turn tried. Pose control is 12: the 10 frontal plus CH10 and CH22.
- Kept: the tripwire safeguard. A likeness hold under 30 still counts frontal to both tripwires
  (ladder.py reads_frontal), so the floor case cannot hide an under-turn.

## Owed on the volume

- The retype is applied to the git copy only. At the next pod-up, before any render:
  retype_likeness.py /workspace/rotn/pairs/rows.jsonl CH26 CH21. Then check CH09's rows (1ba4743f) and that rows
  27 (CH26) and 40 (CH21) read hold:likeness.

## Likeness reasons on the rows

- CH21, row 40: "in band (yaw 34.3), arc 0.647 over bar 0.55, coverage 0.371 under 0.45".
- CH26, row 27: "arc under bar (0.537 vs 0.55), coverage 0.382 under 0.45"; arc_under_bar true.
- Counts: ladder6 2 held (1 identity CH01, 1 likeness CH26); ladder7 3 held (0 identity, 1 likeness CH21).
  Cast file 14 held of 63; the breaker trips at 11.

## Approved routes (owner, 2026-12-13)

- Lock rebuild: CH01, CH06, CH07, CH08, CH26; CH09 on its own track (older base, an age job).
- CH21: outfit redraw at row 40's turn and seed (37.08, 8010), with a frontal control. No rebuild.
- Pose control, in band only (yaw 30 to 38, arc over bar, coverage 0.45 or more, gate 0). A miss is held, typed by its yaw:
  - CH10: one draw at seed 8010, then one at 9010 if it misses; both miss, held, back to the owner.
  - CH22: the same two seeds, the age check first; a gate-0 failure is deleted, never sent.
  - Then CH04, CH11, CH12, CH13. The 6 frontal with no rows (CH14, CH15, CH24, CH25, CH29, CH33) run last.

## Projection

- 10 addressed rows: 7 by rebuild (CH01, CH06, CH07, CH08, CH26, CH09 x2), 1 outfit (CH21), 2 pose control
  (CH10, CH22).
- All 10 clear: 4 held (CH04, CH11, CH12, CH13). 4 clear: 10, at the limit. 3 clear: 11, the breaker trips.
- With the 4 frontal-by-yaw also kept: 0.
- The 6 frontal with no rows are separate additions, one each if held: all 10 clear plus all 6 held is 10; 4 clear
  plus 6 held is 16; nothing clears plus 6 held is 20.

## Open before the training pod renders anything

- No rebuild recipe is in the record for CH01, CH06, CH07, CH08 or CH26. train.sh's recipe is deterministic
  (kohya seed 42). Retraining the same set with it was pre-registered and recorded as "retrain adds nothing"
  (PILOT, the retrain pilot close).
- CH09's older base (R4 option a) is not named anywhere in the record. The volume's base is RealVisXL V5.0.
