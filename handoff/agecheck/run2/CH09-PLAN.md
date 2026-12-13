# CH09 follow-on: plan and price (stage 1 of the two-stage go; nothing is created before the second go)

Purpose: an age job only (owner 03:55). Her prompt asks 27; her comparator reads 34.75; the 28 floor binds. The job is to
bring 34.75 down toward 28. Clearing 28 is not the job: her baseline already does that.

## Price (live catalog read, this turn)
- GPU: RTX PRO 4500 Blackwell, Secure Cloud, EU-RO-1 (the volume's data centre), stock MEDIUM, 0.72 dollars an hour.
  It is the same pod type as lockrebuild, so the timings below come from that run.
- Volume 39dhm3ia6u (rotn-vol, EU-RO-1, 200 GB): the user's; it is attached and mounted, never changed in size or deleted.
- Balance 54.52 dollars.
- Expected: about 70 minutes, about 0.85 dollars.
- Cap: 2 hours from create, 1.44 dollars. The driver checks the deadline before each step and does not start a step it
  cannot finish. A check-in is scheduled at pod-up; a backstop is scheduled 15 minutes before the cap.
- Worst case on a halt at pod-up: about 10 minutes (0.12 dollars), plus 0.72 dollars an hour until the delete is
  approved. Not confirmed: whether RunPod allows a stop on a pod with a network volume attached.

## Gate before create (met)
- The expression set was read live at 05:45:00 in pod kzapvjb0pycif8: idset/expr 14 png + 14 txt; expr.json kept 14,
  7 expressions, source livep. It was a count, not a hash. Since then the volume has had no pod; the lockrebuild
  driver stopped before CH09 and built no CH09 lab set.

## Code before create (no pod cost; committed and self-tested first)
- rebuild_v4.sh: a PARTS override, so CH09 gets set2.py's lab set with face,hero,expr instead of the live stage-1
  recipe. Its set check against the live metadata will read as a mismatch by design: a rebuild, not a base swap.
- anchors.py: a lab-lock override, accepted only with ROTN_ANCHOR_OUT and a single shot, as the seed override is
  today. A live anchor cannot be drawn with it.
- ch09_run.sh: the pod-up gate, the steps below and the halts; plus a re-pose scorer for yaw and arc (pairs.py's
  measures) that writes rows for the record only.

## Pod-up gate, before the first render (any failure halts)
1. Hash the 68 live locks. They must equal locks.close from lockrebuild.
2. Check the cast file sha cf5629ac5744 and CH09's two lines 1ba4743f.
3. Check the V4.0 base against realvisxl-v4.0.sha256 (912c9dc74f58...).
4. Hash the 14 expression images and 14 captions. Any count off, or a file that does not read as an image, halts.
   The hashes become the record from then on.
On a halt: in that same turn, kill every process, try a pod stop, then put the delete as the turn's last call for
approval. Report and wait. No fallback runs without the lead's word (the fallback is a known null).

## Run, in order
1. Set: set2.py 09 face,hero,expr in lab "ch09v4" (40 face + hero + 14 expr). The recipe change from the live stage-1
   set (40 face + hero) is recorded on the row.
2. Train: train.sh, ROTN_BASE=realvisxl-v4.0, recipe unchanged (kohya seed 42). About 30 to 36 minutes.
3. Lock test: verify.py, the same 12 cells and bars (mean 0.55, min 0.40, faces 9, hero 0.50), gate 0 inside. Every epoch
   is tested. Because the set changed, this is a rebuild comparison against her live lock's own record, not a base swap.
   About 9 minutes.
4. Age frames: verdict.py both_neg on the best epoch, or the last epoch if not locked (the same as the five).
   Fixed 3q wording (the default), seeds 1020 and 1520, front and 3q. Gate 0 on every frame. About 2 minutes.
5. Vehicle: face-34 and body-34 re-drawn on the same lock at the live anchors' seeds. The shot's own prompt; no
   skeleton, since a lock does not move a head. Yaw against 22.9 and 25.2. Arc under the exception rule:
   bar = max(0.50, live - rate x gain). Gate 0 on each draw. Rows for the record only: her rows stay held_skipped,
   because nothing is installed. About 5 minutes.
6. Hash the 68 locks after every step; any change halts (exit 7). Check the cast file and CH09's lines at close.
7. Pull the results, commit and push after the lock and again at close. About 10 minutes.

## Read-out, pre-registered
- Age, three comparators, every frame with yaw beside its age:
  - front pair against 32.5: the primary read, at yaw near 0, with no turn confound
  - 3q pair against 37.0: the confounded read; fix3q's 3q frames sat at yaw 15.2 and 17.7
  - four-frame mean against 34.75
- Floor: 28 on every frame and on the mean. One frame under 28 (27 included) fails the set.
- Success: the close from each comparator toward 28, in years. A read at the comparator or above is no close.
- A turn gain on the vehicle, or on the 3q frames, is a finding, not an expectation.
- Lock test: locked or not locked, bars unchanged, every epoch reported. An age read on an unlocked lock is reported as
  such and cannot be installed.
- Gate 0: every turned-down image is deleted, never sent. Clothed only.

## Close
- Results, every snapshot and the log go in handoff/agecheck/run2/ch09/. PILOT and SETTLED entries, push, one report.
- The pod delete is the last call of the closing turn, for approval. Lab only: no install before the proof frame.

## The lead's four fixes (second go, conditional; landed and self-tested before create)
1. Age epoch (tools/agecheck/age_epoch.py). If locked, verify.py's best. If not, the highest hero among epochs with
   10+ faces, tie to the higher mean. If no epoch has 10 faces, the highest hero outright, flagged in the report.
   Note: the five rebuilds' unlocked age reads were taken on the last epoch. Under this rule CH06 would read epoch 4
   (not 8) and CH08 epoch 4 (not 8); CH07 is unchanged (epoch 8). Those records stand as recorded; nothing is re-run.
   verify.py's own best uses the 9-face bar; the age pick uses 10 as the lead ruled.
2. Set mismatch is not a gate. rebuild_setcheck.py decides nothing and exits 0; its mismatch is recorded. The pod-up
   gate halts only on: the 14+14 count, a png that does not open or lacks its caption, the 68 locks, the cast file,
   CH09's lines, and the base sha. Self-tested: the face,hero,expr set against a stage-1 live lock exits 0, match False.
3. Front yaw. Every frame records its yaw. A front frame over 5 degrees is reported as confounded, and the 3q pair
   then carries the read (ch09_readout.py "primary"). The 32.5 comparator is the live V5.0 lock's fix3q front pair.
   The V4.0 front frames do not exist yet; their yaw is read, not assumed.
4. Vehicle arc. "Her bar" is the exception rule her rows already name (rows 1 and 2, rule "exception"):
   bar = max(0.50, arc_live - rate x gain), gain = max(0, |yaw| - |yaw_live|), rate 0.0032 per degree (the cast rate
   the ladder rows carry). With no turn gain the bar is her live arc: 0.569 face-34, 0.627 body-34.
Code: anchors.py (lab-lock override, guarded), rebuild_v4.sh (ROTN_PARTS, age epoch), age_epoch.py, ch09_run.sh,
ch09_readout.py, ch09_selftest.sh (21 checks pass, no GPU).
Deploy at pod-up: anchors.py replaces the volume's copy only if that copy's sha256 is git's pre-change 3ebbe955af77...;
otherwise it halts before any render.
