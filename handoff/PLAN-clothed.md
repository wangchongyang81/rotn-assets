# Art pipeline plan, clothed-only (re-cut 2026-12-11, rev 2)

The nude stage is out (owner, 2026-12-11), so this plan has a reachable end state.

**Terms.** **both_neg** is the sweep's winning subject string:

> "adult {heritage} woman in her early thirties, with {heritage} facial features, mature face, defined jaw, no baby fat"

At render time it also carries the extra negative "child, teen, baby face, youthful". In captions it is the subject string alone, since a negative is not a caption. The **live slot** is the string both_neg replaces:

> "adult {heritage} woman age N, in her {early|mid|late} Ns, with {heritage} facial features"

## End state

All 34 characters (CH00–CH33) have:
1. a lock, with all 8 anchors **re-gated** (gate 0) after the re-pose; a re-posed anchor that fails the gate is re-posed again;
2. both three-quarter anchors (face-34, body-34) at 30–45° yaw, or logged as frontal after two tries;
3. a face-model age read of 28 or more, or a documented residual (28–31). Below 28 means the character is flagged to the owner and held, with R4 as the default fallback;
4. a clothed verdict written by the owner;
5. the handoff (`identity_locks/*.json`, `unknown_histogram.md`) and the Hub updated to match.

## Order

GPU cost is at the current pod rate ($0.72/h).

| # | Step | Depends on | GPU |
|---|---|---|---|
| 1 | **CH11 ladder, R3b** (running): attempt 1, then attempt 2 if it fails; stop before R4. The pod is deleted after. | — | ~1.5 h |
| 2 | **Route for both_neg**, set by the R3b outcome. | 1 | — |
| 3 | **`verdict.py` three-quarter wording fix.** Lead with "three-quarter view" and drop "looking into the camera" for the 3q view. Code only. | 1 | — |
| 4a | **Pilot retrain, 3 characters**, only on the captions route. | 2 | ~1.3 h |
| 4b | **Rollout retrain**, the remaining 31, only if all three pilot characters hold or improve. | 4a + owner | ~31 × 37 min ≈ 19 h |
| 5 | **Anchor re-pose:** 63 anchors across 34 characters, rendered from the final lock. | 3, 4 | ~3–4 h |
| 6 | **Re-gate and re-score** every re-posed character. | 5 | <1 h |
| 7 | **Clothed verdicts** for the remaining 32, in batches of 8. | 3, 6 | ~2 h |
| 8 | **Close-out:** handoff, Hub and continuity docs. | 7 | — |

### Step 2: which route both_neg takes

- **R3b clears → captions route.** The both_neg string replaces the live slot in the captions, and the locks are retrained (steps 4a, 4b).
- **R3b fails → prompt route, permanent.** The caption route is dead for this cast, as the caption rule predicts.
  - both_neg replaces the live slot in `subject()` for render prompts: 34 slot values, one function.
  - The extra negative joins the render negative.
  - No retrain. This is logged as the **permanent** fix, not a temporary measure.
  - CH11 then waits on the owner, with R4 as the default.

### Step 4: retrain, checkpointed, piloted

**Driver:** `pipeline/tools/agecheck/retrain_batch.sh <run> <id>…`. It runs set2.py in lab mode, then `r3_captions.py <id> <run> both_neg`, then `train.sh` with the recipe unchanged (kohya seed 42). The live lock is untouched until a character is accepted.

| Defect fix | How the driver does it | Tested (stubbed, local) |
|---|---|---|
| **Checkpoint per lock** | Each trained lock's sha256 is appended to `logs/retrain/<run>/manifest.jsonl` and read back. A failed read-back halts the run (exit 5). | a lock is checkpointed after training |
| **Resume from disk** | The same command skips every lock whose file matches its manifest sha. A lock that died mid-train is cleared and trained again (deterministic). A death costs at most the current lock. | rerun skipped 2 and trained 2; a tampered lock was retrained, the other 3 skipped |
| **Wall-clock cap 30 h** | `CAP_H=30`, measured from the run's first start and checked before each lock. A lock in progress always finishes and is checkpointed before the stop (exit 11). | cap reached → stopped before the next lock |
| **Hard stop per batch of 8** | `BATCH=8`: stops after 8 trained locks (exit 10) so the manifest is committed; the same command resumes. | stopped at the batch size |
| Other halts | No lock produced (exit 4); any caption without the live slot (exit 6). | both halted |

**Order amendment (logged 2026-12-11):** the owner's order capped GPU wall-clock at **4 h**; this plan's retrain amends that order to **30 h** (`CAP_H=30`), with per-lock checkpoints and a hard stop per batch of 8. The repo had no cap of its own; this is a change to the order, not to the repo.

**Throwaway lock first.** The pilot is the driver's first live run, and a driver bug would look like a string failure.
- Before the pilot, the driver trains **one throwaway lock**: CH16, the next-lowest read after the pilot picks, under run name `throwaway`.
- The run then repeats the same command and must skip that lock by its manifest sha. This confirms the manifest and the resume.
- The output is then deleted.
- If the throwaway fails, the driver is fixed and the throwaway re-run. **No pilot on a driver that has not completed one live lock.** Cost ~40 min.

**Pilot (4a): CH11, CH09, CH33.** The pilot runs only if R3b clears. If neither attempt clears, R3b has failed: no pilot, and both_neg goes into the prompts permanently (step 2).
- **CH11:** her pilot lock is **whichever R3b attempt clears**. Retraining it would reproduce the same lock, so she costs no GPU in the pilot.
- **CH09:** legacy v1 live lock. Her earlier stage-2 retrain failed the expression check (`kept-v1`), so her result is split; see "Two dimensions" below.
- **CH33:** next-lowest hero read after CH11, not CH09 (hero 23; then CH16, CH19 and CH28 at 24).

**Baselines before the pilot. No baseline, no pilot entry.**
- Each pilot character's live lock is scored on the same four frames the pilot renders: front and 3q, at her hero seed and hero seed + 500, both_neg render prompt, frozen `verdict.py` wording.
- **CH11:** R1 frames (`verdict/r1-a1`), seeds 1009 and 1509: 23 / 24 / 26 / 23, mean 24.0.
- **CH09:** clothed-verdict frames (`verdict/clothed`), seeds 1020 and 1520: 34 / 31 / 28 / 34, mean 31.75.
- **CH33:** no scored baseline yet. Her live lock is scored first and the result logged.
- If a live lock cannot render, that character is dropped, replaced by the next-lowest read, and the substitution is logged.

**Pass criterion: per frame, relative to her own live lock.**
- **No frame below its live-lock counterpart** (same view, same seed).
- **Mean at or above the live mean.**
- **Every frame passes gate 0.**
- The absolute 28 is a **report column, not a pass condition**: CH11 (22) and CH33 (23) would otherwise fail even if they improve.

**Two dimensions, reported per character:**
- **Age:** the criterion above.
- **Identity:** `verify.py` (face bars) and `idcheck.py` (body, neck, expression, age), run in lab mode on the pilot lock.

| Age | Identity | Reading | Action |
|---|---|---|---|
| holds | passes | string holds | continue |
| holds | fails (e.g. CH09's expression) | **not a string drop**; a separate defect | log it for separate repair; the pilot continues |
| drops | any | **string drop** | **stop the pilot**, report all three on both dimensions, wait |

**After the pilot:** all three hold on age → report both dimensions for all three and wait for the owner's go before the other 31. Any age drop → stop, report, wait.

**Below 28 after retrain:** that character is flagged to the owner and **does not proceed to re-pose until the owner answers**. R4 is the default fallback, not a silent skip.

### Step 5: anchor re-pose, target 30–45°

- **63 anchors in all.** 29 characters re-pose both three-quarter anchors. Five re-pose one:
  - face-34 for CH10, CH17, CH21 and CH32;
  - body-34 for CH28.
- The pose is held by a skeleton at the target angle (the pose-control tooling already in the repo), because wording alone did not turn these locks.
- A candidate is kept only if its measured yaw is 30–45° **and** it passes gate 0.
- Two tries per anchor. Still under 30° after two: logged as frontal, not blocked. A gate failure is re-posed again; it is not counted as frontal.
- This step uses the same checkpointing as the retrain: per character, the cap, and a stop per batch of 8.

### Step 6: re-gate, then re-score

- Gate 0 runs on every re-posed anchor. A failure goes back to step 5.
- Then face-model age and yaw on all 8 anchors. A read below 28 is flagged to the owner and held, as in step 4.

### Step 7: clothed verdicts

- CH09 is done. CH11 is decided by the ladder, or by R4 if both attempts fail. That leaves 32, in batches of 8.
- Four frames each, using the step-3 wording, sent unlabelled.
- The owner writes each verdict, recorded verbatim.

## Explicit columns: kept, parked

- The explicit columns in `identity_locks/*.json` and `unknown_histogram.md` **stay as they are** and are marked **parked**.
- Nothing is filled, and CH09's five stay empty.
- Removing them would be a separate job, and none is planned.
- The identity tri-state work (327 present, 119 absent, 166 silent) is unaffected.

Identity gaps go to Venice through REQUESTS.md as they come up (CH09: rotn-src 5423a2a).

## Dropped with the nude stage

- Filling the 154 explicit decision rows.
- Stages 1–9, the judge harness, the gold set and the dry run.
- Anatomy-judge calibration and close-up inheritance.

## Open owner decisions on this path

- Go/no-go after the pilot (step 4a → 4b).
- Any character below 28 after a retrain or re-pose: R4 by default.
- CH11 if both R3b attempts fail: R4 or a documented residual.
