# Pod run learnings
status: live
dated: 2026-12-02

Rules only. The dated sweeps behind them are in the session log.

## Environment faults, fixed in repo
- `ln -sfn` into an existing dir nests the link inside it. `rm -rf` then `ln -sfnT`, and
  assert `readlink -f` returns the volume path. Caused a session rendering to ephemeral disk.
- `pkill -f "[m]ain.py"` in the same ssh call kills the shell before `start` runs. Use a
  pod-side restart.sh whose argv is not main.py.
- SaveImage rejects an absolute prefix; normalise OUT to a bare name.
- Local edits are never re-shipped by themselves. Ship, then grep the pod copy.
- Never tail a buffered pipe and call it stuck; poll the file count.
- Untested levers are worse than no levers. Dry-run every branch first.

## Measurement
- FIND_EDGES every 4th px under-reads 2px lines. Full res over the crop.
- Centre-column body_bottom runs between the legs. Use the full bbox.
- Skeleton ink is 960-967k, 0.7% spread — a dead normaliser.
- Within-pose fill is constant, so a per-pose scan compares without normalisation. Across
  poses it is not the normaliser: p1 fill 22.3 edge 8.2, p7 fill 22.5 edge 15.2.
- bot is the only scale-invariant field. 1152x1664 drops fill to 31-71 and dark to 1.4-2.3;
  the 832 gates do not transfer and 1664 needs its own set.

## Gates
- One set cannot set a gate. Two sets disagree on level (3.67 vs 4.43) and agree on spread.
  Seed variance at 1.44 sd dominates gate choice; best-of-N is the mechanism, the gate trims.
- edge is a mean over the content box, so a crop shrinks the denominator and inflates it:
  o3-a4 scored 5.4 at bot 554 / fill 9.6 while broken. bot catches it, not edge.
- Fixed-window em fixes the tiny box (5.41 -> 3.25) and misses the full-frame crop
  (4.56 -> 4.77). Mean shifts +0.87 so every gate recalibrates, spread unchanged. Hold
  score.py until human labels exist.
- The keep line must carry the full gate, or any frame that renders is eligible for best.
- The gate condition exists once, as one `g=$(...)` with short users.
- dark is bimodal, 4 under 3.8 and 4 over 15.8, none between. GD=1.5 decides nothing.
- a1 is always SEED, so stop-on-first-PASS always keeps seed 7. NOSTOP=1 for seed comparison.
- No fabricated DRY scores: +1.5/iter hid a real 2.5-3.9 band.
- Seed 7 is not project-wide: edge 4.9-15.2 across 9 poses at one seed.
- Reject bot>=1200 and fill>=95 in both keeper and pass.

## Appearance isolation (RESUME, 2026-11-20)
Hold the skeleton, swap appearance only, read the arm: green corners 111/150/64, arm 126,
arm 262 file 668k. No arm => appearance fully negative. Target skin 150/105/85, w 810.
Skeletons are NOT the variable - they were held constant across every arm.
