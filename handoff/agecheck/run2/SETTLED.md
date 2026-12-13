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

## Settled before the training pod rendered (owner, 2026-12-13)

- Recipe: the same set and recipe as each live lock, on the older base, all six. Base: RealVisXL V4.0.
- In lab, no install (no install before the proof frame). The 68 live locks hash unchanged before and after each lock.

## Lead decisions at 05:36 UTC (pod lockrebuild, kzapvjb0pycif8)

- CH09 is a named follow-on, not in this pod: a short pod after this one, CH09 alone, its own cap. The driver stops
  before CH09 as built (55-minute allowance against the 10:05 finish).
  - Recipe (lead, 05:45): the older base plus her expression set, not the 40-face set alone. A genuine rebuild, so
    its lock test is a rebuild comparison and is not read against the other five (those are base swaps on an
    unchanged set). Her live lock is stage 1 (40 face images plus the hero folder).
  - The expression set exists: /workspace/rotn/work/09-raudri/idset/expr, 14 images with 14 captions, LivePortrait,
    7 of 8 expressions (contempt short), 0 lost to gate 0, match to hero 0.614 to 0.851 (idset/expr.json). The set is
    set2.py's lab set with parts face,hero,expr (no body set; idset/body, 24 images, also exists and is not used).
    If the set is gone at that pod-up, fall back to the 40-face set and log the recipe change on the row.
  - Her two rows stay held_skipped until it lands.
- CH08 trains on 36, not the live lock's 40. The 4-image delta goes on its result, and its lock test is read as a
  set-mismatch comparison, not a clean base comparison. A fail does not count against the rebuild.
  - The four are 08-002, 08-006, 08-007, 08-019. regate removed them from dataset/ because each fails gate 0
    (under20 0.249, 0.170, 0.386, 0.099; face20 0.700, 0.635, 0.503, 0.579). They exist nowhere on the volume
    under work/08-prabha and are not in git. Under the standing rule a gate-0 failure is deleted, never used, so they
    are not restored: 36 is the gate-0-clean set, and the "re-run when restored" path does not exist.
  - The live CH08 lock was trained on those four. Recorded on its lock card (handoff/identity_locks/CH08.json,
    live_lock_training_set; handoff.py keeps it on a regenerate). Not acted on: if the 36-image rebuild beats the
    live lock, that is the argument to replace it.
- The deadline (settled 05:55): 10:05 is a finish deadline, applied at each lock's start. The driver starts a lock
  only if start plus 55 minutes is at or before 10:05, so the latest start is 09:10. Projected (47 minutes a lock,
  CH01 done about 06:13): CH06 done about 07:00, CH07 about 07:47, CH08 about 08:34, CH26 starts about 08:34 and is
  done about 09:21 (allowance to 09:29), inside the deadline with 36 minutes to spare. CH09 would start about 09:21,
  past 09:10, so the driver stops before it; CH09 is the named follow-on above. If the locks run slow enough that
  CH26 would start after 09:10, the driver stops before CH26 and CH26 becomes a named follow-on on the same terms.
- Accepted: 1.26 it/s, 32 minutes of training (41 on record), about 47 minutes a lock, five locks by about 09:20,
  about 2.82 dollars projected under the 3.60 cap. ONNX on CPU as in phases 6b and 7. The 55-minute guard stays.

## After CH01 (lead, 06:16 UTC)

- CH01: rebuild spent. The old base matched the live lock (mean 0.765 vs 0.766, hero 0.554 both, min 0.662 vs 0.620,
  10 faces vs 11). CH01 is a draw problem; do not rebuild it again. Route: pose control.
- CH01 lock-test cell t00 turned down by gate 0 for exposure at epochs 6 and 8 (bare 0.43, 0.47): stable, on the row.
- Open item for the age track: this run's age reads are gate-0 only, not comparative.
  - The volume has no both_neg frames from the live locks of CH01, CH06, CH07, CH08 or CH26 (logs/agecheck2/verdict
    holds none), so there is no baseline. No baseline frames are added in this run.
  - verdict.py's "3q" wording does not turn the head: CH01's two 3q frames read yaw -3.6 and 5.6. So all four frames
    are frontal and the three-quarter age read is missing.
  - CH09 does have live both_neg frames (verdict/clothed/CH09: ages 34, 31, 28, 34, mean 31.75; fix3q/CH09 with the
    fixed 3q wording: 34, 31, 35, 39), so the CH09 follow-on's age read can be comparative.

## CH09 follow-on age comparator (lead, 06:21 UTC)

- Comparator: render with the fixed 3q wording (verdict.py's default, WORDING unset; the wording CH01's frames
  used in this run) and compare against verdict/fix3q/CH09: live lock, both_neg, seeds 1020 and 1520, ages front
  34, 31 and 3q 35, 39, mean 34.75. Not against verdict/clothed/CH09 (the older 3q wording, mean 31.75).
- The two sets differ only in the 3q frames: the front frames are byte-identical prompts and read 34 and 31 in
  both; the 3q frames read 28, 34 on the older wording and 35, 39 on the fixed one (+6 on the 3q mean, +3 on the
  four-frame mean). Comparing across wordings would read a false climb.
- High baseline: her prompt slot asks age 27 ("late 20s"); her live baseline on the comparator already reads 34.75,
  over the 28 bar of the age task. The follow-on's age read is against a high baseline, not a neutral one.
  (24.5 is CH33's both_neg baseline, PILOT line 468, not CH09's age.)
- The fixed wording turned her head to yaw 15.2 and 17.7 on fix3q, not to 30. A three-quarter read there is partial.

## Open item: the 3q age wording does not turn heads (no action this run)

- CH01 this run: 3q frames at yaw -3.6 and 5.6. CH09 fix3q: 15.2 and 17.7. So the age track has no three-quarter
  evidence at an in-band turn (30 to 38) on any lock.

## CH09 follow-on: how its age read is taken (lead, 06:26 UTC, with two corrections)

- Turn confound: the comparator's 3q frames turned only to yaw 15.2 and 17.7. Any age change on the follow-on is
  turn-confounded until its yaw is matched against those. Every frame reports its yaw beside its age.
  - Direction, from the record: the cast calibration is -0.85 years per 10 degrees through the origin, but noisy
    (range -13 to +8, PILOT line 1345), and CH22 climbed +7.9 per 10 degrees. CH09's own pairs climbed: front 34 to
    3q 35 at seed 1020 (yaw 17.7), front 31 to 3q 39 at seed 1520 (yaw 15.2). So a turn can move her read either
    way; the confound is recorded without a sign.
- The age task's 28 is a floor (a read must be at least 28: CH33's 24.5 is "under the task's 28" and not sufficient;
  CH09's 31.75 is "prompt fix sufficient", PILOT line 468). CH09's comparator at 34.75 is 6.75 over that floor, so the
  bar is already met on her baseline, not missed. The follow-on's age read is comparative only: a lower read that
  stays at or over 28 does not fail the age task, and a read under 28 would.

## CH09 follow-on purpose (lead, 06:31 UTC; purpose superseded 06:36, see below)

- SUPERSEDED 06:36: "judged on turn and identity; age is a guard only". The owner's wording stands: age job only.
- Her turn numbers, from her rows: face-34 yaw_live 22.9 (arc 0.569), body-34 yaw_live 25.2 (arc 0.627), both under
  the 30 floor; fix3q's 3q frames 15.2 and 17.7. (28.5 is CH13's peak, at 42.18, PILOT line 1573, not CH09's.)
- The turn measure is the re-pose on the new lock, as her rows already say ("re-pose on the new base"): face-34 and
  body-34 re-posed on the V4.0 lock, yaw against 22.9 and 25.2, arc against her bar, age at or over 28.
- REBUILD-PLAN also records that "a lock does not move a head", so a turn gain on the re-pose would be a finding,
  not an expectation.

## CH09 follow-on purpose, final (lead, 06:36 UTC): the owner's wording stands

- Age job only (owner 03:55, as her rows read). The lead's 06:31 pose-job recast is withdrawn.
- Why: her prompt asks 27; her comparator reads 34.75. Clearing the 28 floor is not meeting the ask, so the job is to
  close 34.75 down toward the floor.
- Target 28 (lead, 06:41). The 28 floor binds and is the pass criterion; she is cast, so she is not exempt. The
  prompt's 27 is the ask, not the target, and it sits under the floor (a read of 27 fails). Room to close: 34.75 down
  to 28, 6.75 years.
- Turn is the vehicle, not the purpose: face-34 and body-34 re-posed on the V4.0 lock, yaw against 22.9 and 25.2,
  arc against her bar, every frame with yaw beside age (turn confound, no sign).
- A lock does not move a head (REBUILD-PLAN): a turn gain would be a finding. If she does not turn, the route after is
  pose control, as for CH10 and CH22.

## After CH06 (lead, 07:05 UTC; one ruling not taken)

- Not taken: "accept epoch 8 as locked". The lock test needs 9 scored faces; epoch 8 scored 8. Recording it as locked
  would lower a lock bar, which the standing rule and this run's order forbid ("no bar is lowered"). CH06's rebuilt
  lock stays NOT LOCKED on the record. It is a lab lock and is not installed either way, so nothing waits on it.
- Facts for the owner's call on the test set:
  - The 9-face bar is reachable on CH06: her live V5.0 stage-2 lock scored 10 faces at epochs 4 and 2 (locked at 2),
    and this V4.0 lock scored 10 at epoch 4 (hero 0.494, under 0.50).
  - t10 is cell-driven too, not this run's artifact: the live lock's test also left t10 unscored as a small turned
    face at epochs 8, 6 and 4. With t09 and t11 (age-floor rejects on both bases), three of the twelve cells fail on
    their prompts, and at the later epochs on both bases only 8 faces remain (live epochs 8 and 6 also scored 8).
  - Open item (test-set defect): restated at 07:19 below, with t04 named as the root.
- CH06: rebuild spent, no route to its row (arc 0.521 at an in-band turn, a draw problem). Do not rebuild CH06 again.
  Route is the lead's.
- Age: CH06's prompt asks 25 ("mid 20s"). Her frames read 26, 25, 23: under the 28 floor by 2 to 5, and the prompt
  itself asks 3 under it. Gate 0's own age floor (under20) passed on all three. No live baseline, so whether V4.0
  reads younger than V5.0 is unknown. Four of the six prompts in this rebuild ask under 28: CH01 24, CH06 25, CH07 24,
  CH08 25 (CH26 and CH09 ask 27). A cast-level question for the age track, not this run's.
- First in-band age frame of the track: CH06 3q seed 1029, yaw 30.8, arc 0.564, age 25.

## CH06's lock test, what the numbers show (lead, 07:13 UTC, with one correction)

- Unscored cells per epoch, V4.0 lab lock: epoch 8 t04, t09, t10, t11 (8 faces, hero 0.520); epoch 6 t04, t08, t09,
  t10 (8, 0.534); epoch 4 t04, t10 (10, 0.494); epoch 2 t04, t09, t11 (9, hero 0.458, min 0.106).
  Live V5.0 stage-2 lock: epoch 8 t04, t08, t09, t10 (8); epoch 6 t04, t09, t10, t11 (8); epoch 4 t04, t10 (10);
  epoch 2 t04, t09 (10, hero 0.532, locked).
- So on the V4.0 lock the face-count bar and the hero bar pull opposite ways: faces fall at later epochs as the
  age-floor rejects (t09, t11) come in, hero rises. Epoch 4 is its only 10-face epoch and misses hero by 0.006. No
  epoch of this lock meets both. The live V5.0 lock met both at epoch 2, so it is this lock, not the character.
- Correction: the unusable cells are not a fixed 3 of 12. t04 is unscored at every epoch on both bases (no gate-0
  reject logged, so no scorable face); t10 is a small turned face at 3 of 4 epochs on both; t09 and t11 are age-floor
  rejects at some epochs only (V4.0: t09 at 8, 6, 2; t11 at 8, 2). At best the bar is 9 of 10 scorable; at the later
  epochs 9 of 8, out of reach.
- CH06 route: rebuild spent and not repeated because the lock does not address the row (arc 0.521 at an in-band
  turn, a draw problem), not because the bar is out of reach. On the row: the V4.0 lock's 0.006 hero near-miss at
  epoch 4, in case the row route ever needs the lock.
- Age (cast-level, age track): the 28 floor sits above what most prompts ask (CH01 24, CH06 25, CH07 24, CH08 25).
  Either the floor or those prompts are wrong for them. Frames under 28 from those characters are not typed as
  failures on that alone.

## The test-set defect, restated, and the base finding (lead, 07:19 UTC)

- Root: cell t04 is unscorable at every epoch on both bases with no gate-0 reject logged; it never produced a
  scorable face. Beside it, t10 is a small turned face at 3 of 4 epochs on both bases, so it is out at most epochs too.
- Ceiling: 9 of 10 scorable at best (epoch 4 on both bases: t04 and t10 out). Any further reject makes it 9 of 8, out
  of reach; t09 and t11 (age-floor rejects at some epochs) are those further rejects. Without t04 the ceiling would be
  11, so one further reject would still leave the bar reachable.
- Fix is in the cells, not the bar: replace t04 (and look at t10), or make the bar proportional to scorable images.
  The owner's call, not this run.
- Base finding: V4.0 matched the live lock on CH01 and is worse on CH06 (same set, same bars; it does not reach what
  V5.0 reached). V4.0 is not uniformly equivalent to V5.0. A not-locked result on CH07, CH08 or CH26 is ambiguous
  between the character and the base. The run is not changed; every result row carries its base (NN.json "base":
  "realvisxl-v4.0") and each PILOT entry names it.

## After CH07 (lead, 07:45 UTC)

- CH07: not locked on hero alone (0.468, 0.454, 0.461, 0.441 by epoch; live V5.0 0.519), with an exact set match and
  10 to 11 faces at every epoch. V4.0 is 0.051 worse on hero on CH07. Base tally on exact sets: CH01 match, CH06 short,
  CH07 short.
- CH07: rebuild spent, no route to its row (arc 0.433), as CH01 and CH06. Do not rebuild CH07 again.
- t04 unscored at every epoch on CH01, CH06 and CH07, and on the live tests of CH06 and CH07: the cell defect is
  confirmed on three characters. The fix stands: replace t04.
- CH26 is the decision point: at CH08's result, before CH26's set is built, the lead decides whether CH26 runs on
  V4.0 or the run stops and the base is re-planned. CH26 does not start on V4.0 by default: a watcher
  (logs/rebuild/stop_before_26.sh) stops the driver the moment CH08 is checkpointed. If the run stops there, the pod
  comes down after CH08's pull and push.
- CH08 is a set-mismatch comparison (36 against 40, lead 05:36), so its result is weaker base evidence than CH06's
  and CH07's.

## CH26 pre-committed (lead, 07:48 UTC)

- CH26 runs on V4.0 whatever CH08 shows: it is the fourth exact-set point, and the base question gates CH09's
  follow-on (planned on V4.0). Projected about 3.10 dollars against the 3.60 cap.
- Done as a continuation, not a relaunch: the stop-before-26 watcher was cancelled at 07:49, so the driver goes from
  CH08 into CH26 with no gap. The stop before CH09 stays armed.
- Expectation: CH26's row is arc 0.537 against 0.55 (0.013 short) plus coverage 0.382. The arc is identity, the part
  a lock can move; coverage needs the outfit route; a lock does not move a head. A lab lock is not installed (no
  install before the proof frame), so this run cannot address the row whatever the lock does. A lock result is not
  read as a row route; CH26's rebuild is likely spent too.

## Plan-level finding (lead, 07:48 UTC), against REBUILD-PLAN section 1

- Three rebuilds, three lab locks, zero rows addressed. CH01 matched the live lock and changed nothing; CH06 and
  CH07 did not lock.
- The plan's premise was that a new lock would lift the identity holds (CH06 0.521, CH07 0.433, CH08 0.455, CH26
  0.537 against 0.55). On this evidence the V4.0 locks score no higher identity than the live V5.0 locks (hero
  equal on CH01, lower on CH06 and CH07), so they could not lift those arcs; the rows read as draw problems.
- This bears on whether the remaining rebuild rows (CH08, CH26) and CH09's follow-on are worth their spend.
- Mechanism in this run: install-gating. Rebuilt locks are not installed before the proof frame, so no row is redrawn
  on a new lock here.
- Boundary (lead 07:51): the finding is about these locks, not locks in principle. It holds while a V4.0 lock scores at
  or below the live V5.0 lock on identity. Where a later lock scores higher, revisit it for that character.

## After CH08 (lead, 08:17 UTC, with one correction)

- CH08 epoch 8 (set mismatch, 36 against 40): clears mean 0.756, min 0.685 and hero 0.522 and fails only on faces,
  7 against 9. Lead: the lead example for the face-count bar as a defect.
  - Correction: of epoch 8's five unscored images, three are gate-0 rejects of the lock's own renders: t05 on the
    under-20 floor (0.504), t06 on exposure (0.54), t10 on the face-age read (0.0, no age). Only t04 and t08 are
    no-face cells. So it is two cells against three of the lock's own failures, one of them on the age floor. It is
    not a clean case of the bar being the defect; the age-floor reject is a mark against the lock.
  - Qualified (lead 08:21): the lead example holds only narrowly. Every scored face passed quality; the lock still
    lost three of its own images, one on age.
  - Margins, from gate 0's lines (common.py Gate.check): t05 under20 0.5042 against 0.50, 0.004 over (age_est 33,
    face20 0.387): MARGINAL. t10 found no face, so the no-face rule applies (under20 under 0.20): 0.2014, 0.0014 over:
    MARGINAL (its face20 0.0 means no face, not a read of 0). t06 exposure 0.54 against BARE_MAX 0.40, 0.14 over:
    clear. So of the lock's three, two are marginal and one is clear.
- Age variance inside one lock (age track, not a lock verdict): CH08's V4.0 age frames read 31.25, all four over the
  floor, while its test image t05 reads young on under20 (0.504, marginal) with age_est 33. The same lock gives old
  age frames and a marginally young test image.
- The broken cell is per-character: t04 on CH01, CH06 and CH07; t08 on CH08 (unscored at every epoch on both CH08
  locks; t04 scored on every live CH08 epoch). Revised fix: audit all twelve lock-test images per character. The
  owner's call, not this run.
- Age inversion (age track, not this run): CH08 asks 25 and reads 31, 29, 31, 34 (mean 31.25), all over 28; CH06
  (asks 25) and CH07 (asks 24) read under. The gap is not uniform and the prompt is not the only driver. Not typed as
  a pass on the floor alone.
- Base tally: exact sets CH01 match, CH06 short, CH07 short; set mismatch (lower weight) CH08 short. CH26 decides.
- CH08 epoch 8, consequences (lead 08:25, with one correction): both gate-0 rejects that decide its face count are
  age-floor calls within 0.004 of the line, so the count turns on near-line noise, not on the lock's quality. The
  test renders at fixed seeds (9000 + cell), so the same run reproduces it; the result is fragile to a seed change,
  not unreproducible. A run on other seeds that scores 9 would not contradict it.
- t10 on the audit list: a small turned face at most epochs on CH06 (both bases) and the low cell on CH07; on CH08 it
  found no face at epoch 8 only (it scored at epochs 6, 4 and 2). Audit list t04, t08, t10, per character.
- Two age lines, not one (correction to the lead's 08:29 "one defect with two faces"):
  - gate 0's age floor (common.py Gate.check): a classifier probability that the image is under 20, under 0.50 with a
    face found (and the face crop's under 0.50, and the estimator's years at least 22), under 0.20 with no face.
    t05 and t10 failed this one, at 0.5042 and 0.2014.
  - the age task's 28: a target on the age estimator's years (age_est), not gated on renders. Four of six prompts here
    ask under it.
  - They disagree on the same image: t05 read age_est 33, five over the 28 target, while its under-20 probability
    was 0.504. So the summary links them as an age-measure disagreement for the age track, not as one floor.
- The finding is the divergence (lead 08:33), worked example t05 (CH08 V4.0 lock, epoch 8), with the three reads
  gate 0 takes: whole-image under-20 probability 0.5042 (over its 0.50 line: the reject); face-crop under-20
  probability (face20) 0.387 (under the line); year estimate 33 (over the 22 gate line and over the 28 target, which
  gate 0 never checks). The two face-level reads agree she reads adult; the whole-image read disagrees. The age-track
  question: why the whole-image classifier diverges from the face-level reads on the same image. No bar moves.
- Pattern (lead 08:37): the rejecting measure in this run's age-floor rejects is gate 0's whole-image under-20 read.
  - t05 (CH08): whole 0.5042, face crop 0.387, years 33 (marginal; both face-level reads say adult).
  - t10 (CH08 epoch 8): whole 0.2014 against the no-face line 0.20. No face was found, so there is no face-level read
    to agree or disagree; on t10 the whole-image read is the only age read gate 0 has.
  - Not marginal, same pattern: CH06 t09 and t11 on the V4.0 lock: whole 0.673 and 0.840 (epoch 8), face crop 0.045
    and 0.103, years 25 and 25. On the live V5.0 lock's first test, t09: whole 0.75 to 0.86, face crop 0.15 to 0.52,
    years 24 to 29. So the whole-image read rejects where the face-level reads pass, by wide margins as well as narrow.
- Fix direction (lead): the whole-image read not to reject alone where the face crop and the year read both pass
  (raise its ceiling, or make it advisory in that case). This would loosen gate 0's age floor. The standing rule is
  never to lower the age gate, so it is the owner's decision only; nothing changes in this run or without that word.
  It cannot apply to a no-face image such as t10, where the whole-image read is the only read.

## Run summary: lockrebuild, older base V4.0 (pod kzapvjb0pycif8, 2026-12-13 05:15:45 to about 09:06 UTC)

- Five lab locks trained on RealVisXL V4.0 with each live lock's own set and train.sh's recipe (kohya seed 42). None
  installed. CH09 not trained here: a named follow-on (her expression set, target 28, comparator fix3q 34.75).
- Lock test, bars unchanged, against the live V5.0 lock's test:
  - CH01 (exact set): LOCKED; 0.765/0.662/0.554, 10 faces; live 0.766/0.620/0.554, 11. Match.
  - CH06 (exact set): NOT LOCKED; no epoch meets faces and hero together (epoch 4: 10 faces, hero 0.494; epochs
    8, 6: hero 0.520, 0.534, 8 faces); live locked at epoch 2 (10 faces, hero 0.532). Short.
  - CH07 (exact set): NOT LOCKED on hero alone (0.441 to 0.468); live 0.519. Short by 0.051.
  - CH08 (SET MISMATCH, 36 against 40): NOT LOCKED; epoch 8 clears mean, min, hero (0.756/0.685/0.522) with 7 faces
    (two cells, three gate-0 rejects of which two are within 0.004 of the line); live locked at epoch 6 (hero 0.525,
    11). Short, lower weight.
  - CH26 (exact set): LOCKED; epoch 6 0.678/0.449/0.562, 10 faces; live 0.707/0.603/0.571, 10. Locks, a little under.
  - Base tally on exact sets: CH01 match, CH26 locks a little under, CH06 and CH07 short. With CH08 (lower weight):
    two lock, three do not. V4.0 is not equivalent to V5.0 on these sets; on none is it better.
- Rows: no held row is addressed. Install-gating keeps the lab locks off the rows, and no V4.0 lock scores higher
  identity than its live lock, so none could lift an arc if installed (the 07:48 finding and its 07:51 boundary).
  CH01, CH06, CH07 recorded spent; CH08 and CH26 the same on this evidence.
- Gate 0: every turned-down image deleted, never sent. Age frames (both_neg, 4 a lock, 20 in all): 19 pass, 1 turned
  down on exposure (CH06). Ages: CH01 28.0, CH06 24.7 (3 frames), CH07 26.5, CH08 31.25, CH26 25.5. Gate-0 only: no
  live both_neg baseline exists for these five. One frame reached the band (CH06, yaw 30.8); the 3q wording otherwise
  left heads frontal (CH26 within 1 degree).
- Open items for the owner and the age track (none acted on):
  - Lock-test images: audit the twelve per character (t04 on CH01, CH06, CH07; t08 on CH08 and CH26; t10 on CH06,
    CH07). The 9-of-12 face bar is not changed.
  - Age measures diverge both ways: the whole-image under-20 read rejects where both face reads pass (CH06 t09/t11
    wide; CH08 t05 marginal), and on CH26 the year estimate rejects (20 or 21 against 22) where both probability reads
    pass (t06, t00). Any change would loosen gate 0: the owner's word only.
  - The 28 target sits above most prompts (CH01 24, CH06 25, CH07 24, CH08 25) and gate 0 never checks it; CH08 reads
    over it at 25 asked, CH26 under it at 27 asked.
  - The 3q age wording does not turn heads: no in-band three-quarter age evidence beyond one CH06 frame.
- Integrity: the 68 live locks hash identical to phase 7's after-list at pod-up, before and after every lock, and at
  close (path, inode, size, mtime, sha256). Cast file unchanged since the retype; CH09 1ba4743f.
- Time and cost: CH01 47, CH06 50, CH07 39, CH08 31, CH26 47 minutes. Pod up about 3 hours 50 minutes at 0.72 dollars
  an hour: about 2.77 dollars against the 3.60 cap.

## CH09 follow-on: what the plan must carry (lead, after close; two corrections from the record)

- The go is two-stage: plan with the hourly price first, create only after a second go on that price.
- Expression set: check /workspace/rotn/work/09-raudri/idset/expr on volume 39dhm3ia6u (14 images expected; parts
  face, hero, expr). If it is absent, fall back to her live set (stage 1, 40 face + hero) on V4.0 and log the recipe
  change. That fallback is the base-only change already tried on five locks.
- Comparator correction: 34.75 is the four-frame mean of verdict/fix3q/CH09 (front 34, 31; 3q 35, 39). The 3q-only
  comparator is 37.0, the front-only one 32.5. The front frames are byte-identical only between the live lock's two
  runs (clothed and fix3q). On the V4.0 lock they are new renders at yaw near 0, the read with no turn confound. All
  three are reported: four-frame against 34.75, 3q against 37.0 with yaw, front against 32.5.
- Vehicle (06:36 record, not in the lead's list): face-34 and body-34 re-posed on the V4.0 lock, yaw against 22.9 and
  25.2, arc against her bar. Kept in the plan unless the lead drops it in words.
- Yaw beside age on every frame; a turn gain is a finding.
- Gate 0 on every draw, rejects deleted, never sent. CH09 rows 1ba4743f and the 68-lock hash before and after, any
  change halts. Lab only, no install. Cap and stop armed before start.
- 28 is the floor: a read under 28 fails, 27 included. Applied per frame and to the mean (the stricter reading). A
  read at or over 28 below the comparator is the close the job asks for, not a pass of a new bar.

## CH09 follow-on: rulings and the pre-create gate (lead, after close)

- Comparators: all three reported. Front pair against 32.5 is primary (V4.0 renders at yaw near 0, no turn confound);
  3q pair against 37.0 is the confounded one, yaw beside every frame; four-frame against 34.75.
- Vehicle stays: face-34 and body-34 re-posed on the V4.0 lock, yaw against 22.9 and 25.2, arc against her bar.
- 28 per frame and on the mean: one frame at 27 fails the set. Success is the close from the comparator toward 28.
- Pre-create gate, the expression set: the volume can only be read through a pod mounted on it, and none is up. The
  check that satisfies the gate is the live read on volume 39dhm3ia6u at 05:45:00 today, in pod kzapvjb0pycif8:
  idset/expr 14 png, 14 txt; idset/expr.json kept 14, expressions 7, source livep; idset/body 24 png, 24 txt.
  Since then the volume was attached only to that pod, whose driver stopped before CH09 and built no CH09 lab set;
  the pod was deleted about 09:05 and the volume has had no pod since. That read was a count, not a hash. The plan
  hashes the 14 at pod-up and halts before any training if the count or a file is off.
- If the set were absent, the pod would buy a re-run of a known null (base-only change: two of five locked, three
  did not, better on none); the plan would say so and price it. On the 05:45 read that case does not apply.

## CH09 follow-on: gate accepted, halt conditions (lead, after close)

- The 05:45 read is accepted as the pre-create gate; no check pod. Its provenance goes in the plan: pod kzapvjb0pycif8,
  05:45:00, idset/expr 14 png + 14 txt, expr.json kept 14 / 7 expressions / source livep, a count not a hash.
- The pod-up hash of the 14 runs before the first render, not only before training.
- On a count or file mismatch: kill every process in that turn, try a pod stop in the same turn (it ends GPU billing,
  the volume is kept), then put the delete as that turn's last call for approval. Report and wait. The owner's order
  that a delete waits for on-screen approval is not changed, so "stopped immediately" means no work and a stop, with
  the delete for approval in that same turn.
- No fallback runs without the lead's word; the fallback is a known null.
