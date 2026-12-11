# Art pipeline plan, clothed-only (re-cut 2026-12-11)

The nude stage is out (owner, 2026-12-11), so this plan has a reachable end state.

## End state

All 34 characters (CH00–CH33) have:
1. a lock, with all 8 anchors passing gate 0;
2. both three-quarter anchors (face-34, body-34) at 30–45° yaw;
3. a face-model age read of 28 or more, or a documented residual (28–31), or an owner decision recorded where it is lower (CH11 → R4);
4. a clothed verdict written by the owner;
5. the handoff (`identity_locks/*.json`, `unknown_histogram.md`) and the Hub updated to match.

## Order

Each step names what it depends on. GPU cost is at the current pod rate ($0.72/h).

| # | Step | Depends on | GPU |
|---|---|---|---|
| 1 | **CH11 ladder, R3b** (running). Attempt 1, attempt 2 if it fails, stop before R4. Pod deleted after. | — | ~1.5 h |
| 2 | **Owner decision on the age string.** If R3b clears, the `both_neg` string goes into captions: 34 edits, then a retrain of every lock. If R3b fails, the caption route is dead (the caption rule predicts this). The string then applies at render time only: same 34 slot edits, in prompts not captions, no retrain. CH11 then needs R4 or an owner call. | 1 | — |
| 3 | **`verdict.py` three-quarter wording fix.** Lead with "three-quarter view", drop "looking into the camera" for the 3q view. Code only. | 1 (wording frozen until the ladder ends) | — |
| 4 | **Retrain the locks, only if step 2 chose captions.** One retrain per character with the new slot, legacy 13 included. Done **before** the re-pose, so anchors are rendered once from the final lock. | 2 | ~34 × 37 min ≈ 21 h |
| 5 | **Anchor re-pose: 63 anchors across 34 characters, target 30–45°.** 29 characters re-pose both three-quarter anchors. Five re-pose one: face-34 for CH10, CH17, CH21, CH32; body-34 for CH28. Rendered from the final lock. Pose is held by a skeleton at the target angle (the pose-control tooling already in the repo), because wording alone did not turn these locks. A candidate is kept only if its measured yaw is 30–45°. Two tries per anchor; a character still under 30 after two is logged as frontal, not blocked. | 3, 4 | ~3–4 h |
| 6 | **Re-score every re-posed character:** gate 0, face-model age and yaw on all 8 anchors. A character whose read drops below 28 is flagged to the owner. | 5 | <1 h |
| 7 | **Clothed verdicts for the remaining cast.** CH09 is done; CH11 is decided by the ladder or R4. That leaves **32**, in batches of 8. Four frames each: front and 3q, two seeds, with the step-3 wording. Sent unlabelled; the owner writes each verdict, and it is recorded verbatim. | 3, 6 | ~2 h |
| 8 | **Close out:** update `identity_locks/*.json` (lock sha, anchor yaw, age reads, verdict), `unknown_histogram.md` (identity columns only), the Hub upload, and the continuity STATE/WORKPLAN. | 7 | — |

The **identity gaps** (silent identity fields) go to Venice through REQUESTS.md as they come up (CH09: commit 5423a2a). They do not block the order above.

## Dropped with the nude stage

- The 154 explicit decision rows. The explicit columns in `identity_locks/*.json` and `unknown_histogram.md` are retired: they are not filled, and they are removed at close-out (step 8).
- Stages 1–9, the judge harness, the gold set and the dry run.
- Anatomy-judge calibration and close-up inheritance.

## Open owner decisions on this path

- Step 2: caption fix or render-time string (decided by the R3b outcome).
- CH11 if both R3b attempts fail: R4 (rebuild on an older base) or accept her read with a residual.
