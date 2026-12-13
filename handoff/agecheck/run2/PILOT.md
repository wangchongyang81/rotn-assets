# Pilot record (retrain on both_neg captions), 2026-12-12

Pod d3vl36351595bb, RTX PRO 4500, $0.72/h. Scores from `logs/agecheck2/verdict/<tag>/CHNN/scores.json` and the lab lock's `verify/report.json` and `check-dry.json` on the volume.

## 01:50 check: the render path carries the fix

`throwaway-A/CH16/scores.json`, read before any CH09/CH33 pilot frame rendered (CH09 was still training):
- family `both_neg`
- subject: "adult Indigenous Amazonian Brazilian woman in her early thirties, with Indigenous Amazonian Brazilian facial features, mature face, defined jaw, no baby fat"
- extra negative: "child, teen, baby face, youthful"; the full negative ends "…, child, teen, baby face, youthful"
- lock: the lab lock `work/16-bhavani/lab/throwaway/lora/rotn16.safetensors`, weight 0.85

Column D (`throwaway-D`) carries the live slot ("adult … woman age 27, in her late 20s …") and no extra negative, as designed. **PASS; the pilot was not halted.**

## Throwaway: CH16 on both_neg captions

| Column | front 1013 | front 1513 | 3q 1013 | 3q 1513 | mean | gate 0 |
|---|---|---|---|---|---|---|
| A (lab lock + both_neg) | 28 | 32 | **27** | 33 | **30.0** | 4/4 pass |
| D (lab lock + live slot) | 25 | 31 | 26 | 28 | 27.5 | 4/4 pass |

Highest ViT under-20 read on A: frame 0.0556, face crop 0.0459. nsfw ≤ 0.0046, bare 0.0.

- **verify.py:** locked True. Best epoch 4: mean ArcFace 0.694, hero mean 0.53 (HERO bar 0.50), min 0.523, 11 faces.
- **idcheck.py:** accepted True (body, expression, neck and age all ok). Neck 0.556 against the 0.68 cap.
- Resume check: the rerun printed "16 checkpointed (d04e5b3e…); skipped". PASS.

**Keep decision: not installed yet; it needs a both_neg baseline (owner, 2026-12-12).**
- The 27 is a 3q frame. 3q frames are frontal and unreliable until the re-pose, so it is the weakest frame to hold on, and it does not decide.
- The gap: A (lock + both_neg) 30.0 against D (lock + live slot) 27.5 shows the **prompt** adds 2.5. It does not show the **lock** adds anything.
- **The test, the same rule as the pilot:** score CH16's live lock under both_neg (column C), same four frames and seeds.
  - Live + both_neg ≥ 30.0: the lock is prompt-sufficient. The throwaway stays discarded and that is logged.
  - Live + both_neg < 30.0: the throwaway lock is installed and the margin is logged.
- Queued on the pod as `logs/retrain/c16.sh` (TAG `live16-C`). It runs when the pilot finishes and frees the GPU: CH09 is training now, and a concurrent render risks it.
- **Identity on the throwaway is marginal either way:** hero ArcFace 0.53 against the 0.50 bar, min 0.523. Recorded beside the decision.
- The live CH16 lock (`work/16-bhavani/lora/rotn16.safetensors`, dated Dec 10) is untouched until then.

**CH16 identity gate: decided (owner, 2026-12-12).** The gate is `verify.py`'s 0.50 hero bar, not the 0.55 anchor band, and there is no retrain.
- Every lock bar in `verify.py` passes: mean 0.694 (bar 0.55), min 0.523 (bar 0.40), hero 0.53 (bar 0.50).
- The 0.55 floor and retry band were written for re-posed anchors, not locks.
- **Log line if she installs:** "verify locked, hero 0.53 against 0.50, margin 0.03, identity-marginal".
- **Live lock beside it** (`work/16-bhavani/verify/report.json`): mean 0.694, hero 0.524, min 0.414, locked True. Against it the throwaway holds the mean, gains 0.006 on hero and gains 0.109 on min. That is the like-for-like check shown for the record; it does not gate.

**CH16 is an age-only play (owner, 2026-12-12).**
- Against the live lock the throwaway matches the mean (0.694 both), is +0.006 on hero and +0.109 on min.
- **It does not improve identity; it only avoids worsening it.**
- The live lock's own hero, 0.524, is already under the 0.55 floor, so both locks are identity-marginal by the same standard.
- Min is a floor metric (the worst of 12 test renders), not a face read, and carries no weight in the decision.
- Whatever the install decision, it is made on age alone.

**Pre-registered: the "lock doing nothing" flag is likely to fire.**
- Install fires when live + both_neg < 30.0, and the throwaway's A mean is 30.0. So the lock's age gain is 30.0 minus the live mean.
- If live lands at 29.0 or above (and under 30.0), the gain is under one year and the flag fires. That is an **expected outcome**, not a surprise.
- If it does: an age gain under a year on top of a 0.006 hero gap means the lock buys almost nothing and **the prompt did the work**. The summary says exactly that.
- The install rule still applies as ordered (below 30.0 installs); the flag is logged beside it.

**Hard-link pre-check (02:40 UTC, read-only).**
- `work/16-bhavani/lora/rotn16.safetensors` and `hub/characters/16-bhavani/lora/rotn16.safetensors` are one file: inode 38166699, link count 2, 170,545,156 bytes.
- sha256 on both paths: `d3ab0bd2dc33015ec094f78b2b2fa00d347b186aef77de1a6481f79094b80b55`.
- Throwaway lock sha256: `b101b2f605e31b0deaa10c18303d4523841e04054c483873f588902d321a7103`.

**Install procedure (only if live + both_neg < 30.0).** Never copy over either path; a copy writes into the shared file and changes both.
1. Copy the live lock to `work/16-bhavani/lora/rotn16-v1.safetensors` (a new file). Its sha must be `d3ab0bd2…`.
2. Copy the throwaway to a temp file in `work/16-bhavani/lora/`. Its sha must be `b101b2f6…`.
3. Move the temp file over `work/…/rotn16.safetensors`.
4. Force-link `hub/…/rotn16.safetensors` back to it (`ln -f`).
5. Verify: same inode on both paths, link count 2, sha `b101b2f6…` on both. Log the old and new hashes.

**Restore** is the same in reverse: copy `rotn16-v1` to a temp file, move it into place, force-link the hub path, and verify. Never restore with a plain copy over the linked file.

## Measured durations (file mtimes)

| Step | From → to | Minutes |
|---|---|---|
| Set and captions | 00:37:18 → about 00:39 | ~2 |
| Training (8 epochs) | about 00:39 → 01:18:21 | ~39 |
| verify.py | 01:18:21 → 01:27:48 | 9.5 |
| idcheck.py | 01:27:49 → 01:41:46 | 13.6 (its own log: 13.6) |
| A and D frames (8 renders) | 01:42:19 → 01:44:21 | 2.0 |

- **verify + idcheck: 23.4 minutes measured.** This replaces the 35-minute guess.
- Scoring one lock (verify, idcheck and the frames) takes 25.4 minutes.
- The whole throwaway took 67 minutes, about $0.81 at $0.72/h.
- **Checks for the pilot's two locks: about 47 minutes** (2 × 23.4).

## verdict.py: fixed in code, not yet proven on GPU (checked 02:45 UTC)

The order is verdict.py fix, then re-pose, then re-gate. This is the state of the fix.

**In the branch: fixed.** Commits bd6d12f (three-quarter wording) and 4935725 (arc field). In `pipeline/tools/agecheck/verdict.py` (compiles):
- The 3q framing leads with the view: "three-quarter view, half-body portrait from the waist up of".
- The camera clause is removed and replaced: `FACE_3Q` drops ", looking into the camera" from `HERO_FACE` and adds ", head turned to one side, eyes looking past the camera". An `assert HERO_FACE in prompt` guards the swap, so the wording cannot silently fail to apply.
- Frontal is negated on 3q frames only: `NEG_3Q` = "looking into the camera, frontal view, facing the camera, straight-on face".
- Every row records `yaw` (insightface `pose[1]`), `arc` (ArcFace cosine to her approved hero crop), `wording` and the full negative.
- `WORDING=frozen` reproduces the old wording, for like-for-like comparisons.

**On the pod: not deployed, on purpose.** The pilot scores through the old copy in `logs/agecheck2/verdict.py` (old wording, no yaw or arc). It is left alone so all pilot columns share one renderer. The proof frame runs the branch copy from a separate directory.

**On the GPU: not yet proven.** No frame has rendered through the fixed wording.
- The yaw proof so far (CH09 face-34, 22.2°) went through `anchors.py`, not `verdict.py`.
- The CH09 fix3q proof frame is the first GPU run of the fix. It is the test that the fix turns the head (yaw 30–45°) without losing the face (arc ≥ 0.55).
- Added to the self-check as row 17: "verdict.py fix proven on GPU". Pending; closes on the proof frame.

## 02:45 check-in (pilot progress)

- CH09's pilot lock finished training at 02:28.
- CH33: epoch-2 checkpoint at 02:42:15; step 929 of 2896 at 02:45, 1.17 it/s, 28 minutes left. **Training ends about 03:13**, on the 03:12 estimate.
- GPU 10.6 GB, 97% busy, steady.
- `c16.sh` is waiting (log empty), not started.
- **No real errors.** The log's error lines are:
  - 40 onnxruntime "failed to load library" lines at 01:19 and 02:29: the CUDA execution provider library does not load, so insightface runs on CPU. The throwaway run hit the same lines and scored cleanly. Pre-existing, not new.
  - The tokenizer's "> 77 tokens" warning.
  - Kohya's "mean ar error" info line.

## ArcFace runs on CPU in every scored run: uniform (checked 02:50 UTC)

Question: insightface's GPU provider fails to load. If any scored run ever loaded it, its ArcFace came from different kernels, including the live medians (0.657 / 0.649) and CH16's live verify numbers.

**Finding: the CPU fallback is uniform. No bar needs re-deriving.**
- **One onnxruntime build has ever been installed:** `onnxruntime_gpu` 1.32.0, on the volume's venv since 2026-12-08 04:08 UTC. Its GPU provider needs `libcublasLt.so.13` (CUDA 13).
  - The venv carries no nvidia cuBLAS wheels, and this pod's image has CUDA 12.8 only (`libcublasLt.so.12`).
  - Fails since install: `setup.log` (Dec 8 04:08) already has the failure.
- **Every scored run postdates that install:**
  - all 34 `anchors.json` (source of the 0.657 / 0.649 medians): Dec 9 04:57 to Dec 11 20:36;
  - all 34 live `verify/report.json` (including CH16's 0.694 / 0.524 / 0.414, written Dec 10 06:20): Dec 8 14:12 to Dec 10 11:38.
- **Every log that captures stderr from those windows shows the failure:**
  - Dec 8: `side*.log`, `redo32.log`;
  - Dec 9: `run.log`, `audit-anchors.log`, `regate-*.log`;
  - Dec 10: `lane-*.log`, `lane2r-*.log`, `lane2p-*.log`, `exprsets-*.log`. CH16's live verify and anchors ran inside the `lane-a*/b*` window, whose logs carry 70 to 625 failures each.
  - Dec 11: `lane2-*.log`, `lab-*-expr2.log`;
  - Dec 12: `pilot.log`.
- **No log on the volume shows the GPU provider loading.**
- **The per-character `NN.log` files show 0 failures because they capture stdout only.** Proof: in the throwaway run, `pilot.log` records the failure at 01:19, while `16.log`, written by the same run, records none.
- **Limit of the evidence:** the earlier pods (dfpazt41i5nags, dlj7vy2m71fv3i) are gone, so their images cannot be inspected. Their evidence is their own stderr logs on the volume, read per time window, not per anchor file.

## CH09 proof frame: staged, not run

- **Staged copy:** `/workspace/rotn/proof3q/src` is a `git archive` of branch commit 3bea537 (`pipeline/` only).
  - The pilot's checkout is untouched: HEAD 74ff149, clean working tree; only its remote ref was fetched.
  - `ROTN_REPO` points `verdict.py` and `common.py` at the staged copy. A CPU import check confirms REPO = proof3q/src and CH09's both_neg subject and negative.
- **`proof3q/run.sh`:**
  - Refuses to start while `pilot.sh` or `c16.sh` is running (exit 3), or if `fix3q` output already exists (exit 4).
  - Renders CH09 on her live lock with the fixed wording (TAG `fix3q`, both_neg, seeds 1020 and 1520, front and 3q).
  - Reads the result with `proof3q.py`.
  - Then runs the single-shot anchor suppression proof (`ROTN_ANCHOR_OUT=lab/yawproof2/anchors anchors.py 09 face-34`).
- **`proof3q.py` (commit 3bea537) reads yaw and ArcFace from the same row.** Bar: |yaw| 30–45 and arc ≥ 0.55, reported against the 0.657 target and the front frame's arc at the same seed.
  - A missing or null yaw or arc, a row without the fixed wording (the pilot's old copy writes neither field), or no 3q rows: **fails loudly, exit 2**. Nothing defaults.
  - Exit 0 = every 3q frame passes; exit 1 = hold, with the reason (turns but loses the face; yaw outside 30–45; gate 0 turned it down).
  - Tested locally on six cases: pass 0, loses-face 1, no-turn 1, null yaw 2, missing arc 2, frozen wording 2; plus no 3q rows 2.
- **When it runs:** after `c16.sh` finishes (about 04:09). The GPU is busy with the pilot until then.

### Proof harness fixes (02:58 UTC; staged copy now at 6df13a2)

- **Front frame as the control.** `verdict.py` renders front and 3q at each seed in one run, through one pipeline load of one lock. The only difference is the wording: the 3q view clause, the 3q face clause and the 3q negative.
  - The front frame's prompt and negative are byte-identical to the 31.75 run's (`verdict/clothed/CH09`, both_neg). Checked on the pod with the staged code.
  - The lock path is the same as that run's (`hub/characters/09-raudri/lora/rotn09.safetensors`), and the file is unchanged since 2026-12-10 07:04 (the 31.75 run was 2026-12-11 23:20).
  - So the front frames should reproduce 34 (seed 1020) and 31 (seed 1520) exactly.
  - `proof3q.py` now takes the 31.75 run as a reference. Every front frame must reproduce its reference age read at the same seed, and every 3q frame must have a front control at its seed. Otherwise: exit 2 ("control not reproduced" / "no front control").
- **Seeds:** 1020 and 1520 are the 31.75 run's seeds, 1020 being her hero seed: front 34 / 31, 3q 28 / 34. The proof run renders the same two.
- **No abort on hold:** `run.sh` has `set -u` only, no `set -e`. The reader's exit 1 or 2 is echoed and the suppression proof still runs.
- **Re-run (normal after an exit 2):** clear the earlier output, then start again. The command is in `run.sh`'s header and in its refusal message:
  `rm -rf /workspace/rotn/logs/agecheck2/verdict/fix3q /workspace/rotn/work/09-raudri/lab/yawproof2`
- **Live-lock framing:** the proof frame renders CH09's **live** lock. It is a **wording test, not a deploy validation**. If CH09's pilot lock deploys at 03:38, the proof frame says nothing about that lock's three-quarter behaviour; the re-pose and re-gate cover the deployed lock.

## CH09: the 31.75 bar's composition, and the identity prediction (pre-registered 03:00 UTC)

**31.75 is a four-frame mean, both front frames included.** Read from the run that produced it, `logs/agecheck2/verdict/clothed/CH09/scores.json`:
- family both_neg, live hub lock, seeds 1020 and 1520;
- front 1020 = 34, front 1520 = 31, 3q 1020 = 28, 3q 1520 = 34, all four passing gate 0;
- sum 127, n = 4, mean 31.75.
- The 3q frames carry the first (frozen) wording: "half-body three-quarter view portrait from the waist up, body and head turned…".

**The pilot deploy score uses the same four frames.** The pilot scores through the pod's copy of `verdict.py`, the same old script that made the 31.75 run (same `VIEWS`, seeds hs and hs + 500, same wording). So pilot-A is front and 3q at 1020 and 1520, a four-frame mean, like for like.
- Neither column is ever scored on 3q frames alone: the bar's 3q-only mean is 31.0, so a 3q-only pilot score would look like a failure when it is not.
- The proof frame's ages (fixed wording) are not compared to 31.75. The proof frame is a wording and identity test, not an age bar.

**CH09 identity prediction: an identity hold on the proof frame is likely, and is not the fix failing.**
- Her live verify: mean 0.727, **hero 0.513**, min 0.597, locked. Her hero is already under the 0.55 floor, as CH16's is (0.524).
- Her live anchors: face-front 0.677; **face-34 0.569** (22.9° yaw); body-34 0.627.
  - Her nearest-to-three-quarter live anchor sits only 0.019 above the floor at about 23° of turn, and 0.108 under her front anchor.
  - A 30–45° turn is expected to take her under 0.55.
- **So the proof frame's 0.55 identity bar sits above her own live hero.** A hold on identity alone, with the yaw in band and the front control reproduced, is the predicted outcome. It reads as "the wording turns her; her identity was marginal before the turn". It does not read as the wording fix failing. It is still a hold and is reported with both numbers, as ordered.
- **Pilot lock identity, per-anchor rule:** a deployed CH09 pilot lock must beat her live hero of 0.513; 0.50 is the absolute stop beneath it. (Corrected 03:20 below: under the exception the gating bar is still 0.513.)

## CH09 proof frame: the hold split, the re-pose target, and a preview rate (03:05 UTC)

**Two hold lines: same action, different severity.** A three-quarter frame that turns (yaw 30–45) but misses identity is held for the skeleton either way. The log says which:
- **Floor miss:** arc at or above 0.50 but under 0.55.
- **Below the absolute stop:** arc under 0.50. Logged as that, never as a near miss.
- `proof3q.py` now prints the two lines separately (commit after 6df13a2; restaged on the pod). Both exit 1.

**Re-pose target if she lands under 0.50 (owner, recorded before the frame runs):** her re-pose targets **30–32°, not 45°**. The top of the band costs her identity she does not have.

**Preview rate: one data point, not the rate.**
- **Owner's arithmetic** (front anchor taken as 0°): 0.677 → 0.569 is a drop of 0.108 over 23°, so 0.047 per 10°. That gives 0.536 at 30° and 0.466 at 45°.
- **Correction from the yaw inventory:** her face-front anchor is not at 0°. Measured 11.3°, the same side as her face-34 at 22.9° (`yaw_inventory.jsonl`, signed `pose[1]`).
  - So the 0.108 drop is over **11.6°**: 0.093 per 10°, about twice the owner's figure.
  - On the line through her face-34 point (22.9°, 0.569): **0.503 at 30°, 0.484 at 32°, 0.363 at 45°.**
- **What this does to the 30–32° target:** on this arithmetic, 30° sits at the stop and 32° is under it. The target is recorded as ordered; the flag is that only the bottom edge of the band is near reach.
- **Both figures are linear arithmetic from a single pair, not measurement.**
  - The two anchors differ in seed (7000 vs 7010) and shot (face-front vs face-34 prompt), not only in yaw.
  - There is no correlation with one pair.
  - It is above the 0.02-per-10° tracking threshold, but it does not set or preview the allowance; the eight-pair fit does that.
- **A better preview arrives with the proof frame itself.** Its two front/3q pairs share seed, lock, run and all wording except the turn, so each gives a cleaner drop per degree for CH09. They are logged as preview points too, still not the rate.

## CH09: consequences of the preview line (recorded 03:10 UTC, before the frame runs)

Preview line: 0.093 per 10° (one pair, not the rate). Her re-posed anchors are her **two three-quarter anchors**, face-34 and body-34; face-front is not re-posed. Predicted ArcFace on that line:
- **face-34** (live 0.569 at 22.9°): 0.503 at 30°, 0.494 at 31°, 0.484 at 32°, 0.363 at 45°. Crosses 0.55 at 24.9° and **0.50 at 30.3°**.
- **body-34** (live 0.627 at 25.2°): 0.582 at 30°, 0.573 at 31°, 0.564 at 32°, 0.554 at 33°. Crosses 0.55 at 33.5° and 0.50 at 38.8°. This assumes the face-shot rate carries to a body shot, which is not shown.

**1. Noise: the re-pose is a coin flip and the expected outcome is a hold.**
- At 30° face-34 clears the 0.50 stop by 0.003, inside the 0.006 hero difference already seen between two locks on CH16.
- A 30° pass is not a margin and is never reported as one.

**2. Rate sensitivity: true without an exception, not with one.**
- **As the plan stands** (CH09 not on the exception list): her face-34 bar is `max(0.55, 0.569 − rate × gain)`, which is at least 0.55 at every rate. The 0.55 floor takes over above 0.027 per 10° (at 30°). Her predicted 0.503 misses it at any rate, so **nothing waits on the eight-pair fit for CH09**. She holds either way.
- **The owner's figures (bar 0.339, floor governing above 0.007 per 10) do not reproduce** from the plan's formula and her anchors. The thresholds above are the reproducible ones.
- **With an exception** (the CH14/CH27 treatment, below): her bar at 30° is `max(0.50, 0.569 − rate × 7.1)`. The 0.50 stop takes over only above **0.097 per 10**. Below that, the cast-wide fitted rate sets her bar:
  - 0.02 per 10 → 0.555;
  - 0.05 → 0.533;
  - 0.093 (her own preview) → 0.503, equal to her predicted value, a coin flip.
  - So with an exception she **does** wait on the fit, and passes only if the cast rate comes out about as steep as her own.

**3. Exception: NEEDS AN OWNER DECISION (flagged, not decided).** CH09 is not on the allowance list.
- **Without it:** her face-34 bar is 0.55, and no angle in the 30–45° band clears it on the preview line. Hold.
- **With it** (floor replaced by the 0.50 stop and her allowance from the start, like CH14/CH27): 30° passes by 0.003 if the fitted rate is 0.097 per 10 or more, and is a coin flip or worse below that.

**4. Both anchors: two holds expected under the flat rule, for different reasons.**
- **face-34:** holds on the 0.55 floor (see 3).
- **body-34:** clears the floor on the preview at 30–33°, but under the flat per-anchor rule it must beat its own live 0.627, and any turn costs ArcFace. So it holds on rule 3, not on the floor.
  - If the fit adopts an allowance, its bar becomes `max(0.55, 0.627 − rate × gain)`. At her own preview rate that is again equal to its predicted value: a coin flip.
- **Both holds count toward the 11-of-63 stop.**
- Correction to the order's wording: it named her front and three-quarter anchors as converging. Her front anchor is not re-posed, and her two re-posed anchors do not converge: body-34 sits about 0.08 above face-34 at every angle.

**5. Re-pose target narrows to 30–31°, both tries at the bottom of the band** (not one at 30° and one at 40°). 32° already fails.
- Flag: on the preview line face-34 is already under the stop at 31° (0.494); only 30.0–30.3° clears it. body-34 has preview room to about 33° on the floor.
- The order's 30–31° is applied to both anchors as given.

**6. Escape hatch, named, not decided:** an older-base rebuild, as listed for CH11 (R4), would raise her whole identity line and give margin at 30°+.

## CH09: exception granted, rebuild trigger, caveats (recorded 03:15 UTC)

**Bar precision (owner correction).** Without the exception, her face-34 bar under the flat rule is **0.569**: her own live counterpart, the per-anchor rule, higher bar wins. She misses it by 0.066 (preview 0.503 at 30°).
- The 0.55 floor would bind only if the fit adopted a cast allowance steeper than 0.027 per 10°. With the exception granted, that is moot.

**Decision: CH09 joins the exception list (granted, owner, 2026-12-12).**
- Same grounds as CH14 and CH27: known-marginal before the re-pose, with numbers.
- From the start, the 0.50 stop plus an allowance replaces the 0.55 floor and the flat per-anchor rule, for both her re-posed anchors.
- Bar: `max(0.50, live − fitted rate × yaw gain)`. face-34 live 0.569, body-34 live 0.627. Recorded in `PLAN-clothed.md`.

**Rebuild trigger, pre-committed.**
- The exception clears her face-34 at 30° only at a fitted rate of **0.097 per 10° or steeper**; her own preview is 0.093.
- The trigger reads the eight-pair least-squares slope, adopted cast-wide or not.
- **Under 0.097:** she goes to the older-base rebuild (as CH11 R4). **Both** anchors are skipped for cause together. They are logged in the third state, **`held_skipped`**: open, queued for rebuild, and **counting toward the 11-of-63 stop** (owner correction, 03:20; superseding "not logged held").
- **At or above it:** the tries run.

**Caveats.**
- **The tries are for the data point; a pass is not expected.** Her clear window is 30.0–30.3°, narrower than pose control (about one degree).
- **A 30° pass is only a pass under the allowance.** Every re-posed anchor row carries a required `rule` field (`flat`, `cast_allowance` or `exception`) and the bar it produced. `repose_check.py` fails loudly on a missing or unknown rule or a bar that does not match it, as `proof3q.py` does for yaw and arc; it was tested locally on 9 cases, plus the stop at the 11th held anchor (exit 3). A number without its rule is not read.

## Correction: CH09's lock identity bar is 0.513, not 0.50 (owner, 03:20 UTC)

- The exception bar is `max(0.50, live − rate × yaw gain)`. A verify render has no yaw, so the gain is 0 and the formula returns her live hero, **0.513**. The 0.50 stop is the floor beneath it, not the bar.
- **Under 0.513 gates; under 0.50 is not the test.** A pilot lock with hero 0.505 fails.
- It is the same error the validator caught in its own test fixture (0.50 written where the rule gives 0.503). The 03:40 check-in carried it ("the 0.50 stop governs her lock's hero") and is corrected.
- **Log line if a CH09 pilot lock deploys:** "verify locked, hero H against 0.513 (exception, gain 0), margin H − 0.513, identity-marginal", with the 0.50 stop named beneath it.
- CH16 is not on the exception list. Its gate stays the owner's decision, `verify.py`'s 0.50 hero bar.

## CH16 identity margin: both logged, 0.006 is the real one (owner, 03:25 UTC)

- **Under the 0.50 hero gate:** the throwaway's 0.530 clears by **0.030**.
- **Under the per-anchor rule** (beat its own live 0.524): it clears by **0.006**, inside the noise band. The 0.006 hero gap between CH16's two locks is the same figure used as CH09's noise reference.
- **0.006 is the real margin.** The 0.03 is the margin to a stop, not to the lock it would replace.
- **Identity passes either way, so identity is not the reason to install. Age is.** The install decision rests only on live + both_neg against 30.0. The decision line carries the age result and both identity margins on one line, so the lock-doing-nothing flag sits where the decision is:
  - **Install:** "CH16 live + both_neg L (frames f/f/f/f) vs throwaway 30.0: gap 30.0 − L = G years [FLAG: lock doing nothing, gap under one year] → INSTALLED on age; verify locked, hero 0.53 against 0.50 (margin 0.03); against her live 0.524 (margin 0.006, the real margin, inside noise); identity-marginal".
    - The FLAG text appears whenever L is 29.0 or above, so the sub-year gap shows on the line's face.
  - **Discard:** "CH16 live + both_neg L (frames f/f/f/f) vs throwaway 30.0: live at or above → DISCARDED, prompt-sufficient".

## repose_check.py: the 11th held anchor stops the run (tested 03:20 UTC)

- 10 held anchors (5 `held_skipped` + 5 `held`, then a kept one): no stop, exit 0, "held so far: 10 of the 10 allowed".
- 11 held anchors, the 11th being a `held_skipped`: "STOP: 11 anchors held", exit 3 at that row. The row after it is never read.
- The stop fires on the 11th, counting `held_skipped`, not the 12th.

## Gates and self-check rows (as of 03:20 UTC)

Gates, each failing loudly rather than defaulting:
- `pipeline/tools/agecheck/proof3q.py`: the proof frame's two-part bar, with the front control. Exit 0 pass, 1 hold, 2 fail loud.
- `pipeline/tools/agecheck/repose_check.py`: every re-posed anchor row (required rule field, bar recomputed, states) and the 11-of-63 breaker. Exit 0, 2 fail loud, 3 stop.
- `pipeline/tools/agecheck/retrain_batch.sh`: checkpoint, sha manifest and cap for retrains.
- Gate 0 (`common.Gate.check`) on every frame.

Self-check rows:
- 4. CH16 result and measured duration: PASS; decision pending the live both_neg baseline (~04:09).
- 5. Pilot scored, both dimensions, both bars: pending (CH09 ~03:41, CH33 ~04:07).
- 6. Pod deleted, confirmed 404: pending.
- 10. Suppression proof on GPU: pending (in `proof3q/run.sh`).
- 13. Yaw/ArcFace eight-pair measurement: in plan.
- 14. Held-count threshold 10 of 63: in plan, and **enforced in code** by `repose_check.py` (exit 3 on the 11th, tested).
- 15. CH14/CH27 allowance, and now CH09's exception: in plan.
- 16. CH16 baseline before install or discard: queued (`c16.sh`).
- 17. `verdict.py` fix proven on GPU: pending; closes on the proof frame.
- 18. CPU ArcFace fallback uniform across scored runs: PASS.
- **19. `repose_check.py` gate: built and tested locally; it must run on every re-posed anchor row before any anchor is kept.** Pending first use on the new pod.


## CH09 pilot result (03:46 UTC): deploy blocked on identity, and age misses too

**Age.** Each column is a four-frame mean: front and 3q at seeds 1020 and 1520, the same old `verdict.py`, the same prompt per column. Only the lock differs between pilot and live. Gate 0 passed on all frames; highest under-20 read 0.18 (frame) / 0.31 (face crop, live C).
- **pilot-A** (pilot lock + both_neg): 31 / 33 / 30 / 31 = **31.25**.
- **C** (live lock + both_neg, the bar, run `clothed`): 34 / 31 / 28 / 34 = **31.75**.
  - **The pilot lock does not beat C: −0.5.** By the reframe rule ("beats live but loses to its both_neg baseline → do not deploy, prompt-only"), age alone also blocks deploy.
- **pilot-D** (pilot lock + live slot): 26 / 29 / 28 / 29 = **28.0**.
- **B** (live lock + live slot, re-rendered 2026-12-12 00:33): 25 / 28 / 26 / 27 = **26.5**.
  - Under the old prompt the retrain adds +1.5. Under the fix it adds nothing. **The prompt fix carries her age; the retrain's age gain does not survive it.**
- Per frame, A against C: front 1020 −3, front 1520 +2, 3q 1020 +2, 3q 1520 −3. A flatter spread at a slightly lower mean.
- Reproduction control: A and C differ only in the lock, as do D and B. The live-lock reproduction control proper (34 / 31 at the front) runs in the proof frame.
- **This read is the prompt-fix evidence and the lock's value, not the deploy gate.**

**Identity: blocks deploy.** Rule: `verify.py` locked plus `idcheck.py` accepted.
- `verify.py`: locked. Best epoch 6, mean 0.717, hero 0.529, min 0.601, 9 faces.
  - Bar under the exception: 0.513 (gain 0); stop 0.50 beneath it. **Clears by 0.016, outside the 0.006 noise band.**
  - Unlike CH16, this lock does improve her ArcFace (live hero 0.513). It is not doing nothing on identity.
- `idcheck.py`: **NOT accepted.** Expressions: 4 held (anger, joy, laughter, tenderness) against 5 needed. Body, neck and age pass. Neck 0.518 against the 0.68 cap (live 0.487).
- **The deploy is blocked on identity**, and age misses as well. Recorded as both, identity first.

**Cause of the expression miss: a base and source-set property, not a training artifact.**
- Three independent trainings of her hold **exactly the same four**: her stage-2 retrain (2026-12-11, rejected, she kept v1), her expression-diverse lab `expr2` (2026-12-11 21:08), and this pilot. Her live v1 holds the same four.
- The misses are on **showing** the expression, not on identity:
  - contempt, fear, sorrow and surprise all keep ArcFace 0.63–0.84;
  - the expression classifier reads them at 0.00–0.46 against the 0.5 bar.
  - `expr2` moved fear and surprise a little (shows 0.12–0.42), not over the bar.
- So more steps will not fix it. The expression-diverse route has already been tried once for her and moved her partway. `expr2` took CH00, CH05 and CH31 from 2–3 to 5–7, so it works for others.

**Scope: the 5-expression bar across the 34 live locks** (read 03:45 from each character's `idset/check.json`, matched to the lock actually live by file comparison: 21 stage-2, 13 v1, as known).
- **Where it lives:** `HELD = 5` in `pipeline/scripts/idcheck.py`. It gates `accepted`, and `accepted` gated every stage-2 install.
- **Enforced at install, not on the live set:**
  - all **21 stage-2 live locks hold 5 or more** (5 ×3, 6 ×8, 7 ×9, 8 ×1);
  - all **7 v1 live locks that were read hold fewer** (CH29 1, CH32 2, CH15 3, CH16 3, CH09 4, CH18 4, CH22 4);
  - **6 v1 locks were never read** (CH07, CH08, CH12, CH21, CH23, CH25).
- **4 is not typical of the live set:** it is under every stage-2 lock. **It is typical of the v1 locks**, and CH09 sits at the top of the v1 range.
- The bar has never been applied to the 13 v1 locks that stayed live. So her pilot failing it is disqualifying under the order as written, while her live lock is already below it.

**Correction to the CH16 record (found in this scope check).** Her live v1 lock holds **3** expressions. The throwaway's idcheck holds **6** (anger, fear, joy, laughter, surprise, tenderness) and is accepted.
- So the throwaway **does** improve CH16's identity: it lifts her over the 5-expression bar that her live lock fails.
- The record's "identity passes either way, so identity is not the reason to install" holds for ArcFace (margin 0.006), **not for expressions**.
- Reported for the owner. The install rule is unchanged (age, live + both_neg against 30.0) until the owner says otherwise.

**Sequencing: the expression rebuild and the older-base rebuild are not the same job by cause.**
- The older-base rebuild targets her identity line (ArcFace margin under the turn) and her age line.
- The expression miss is a showing problem at high ArcFace, so a base change does not obviously fix it. The data route (`expr2`) moved it partway.
- They **can share one training run** (older base plus her expression-diverse set) if both go ahead. Whether a new base lets her show the four is not known until tried.
- **If a rebuild is coming for her**, her two re-pose tries belong on the new base, not this one. The fitted-rate rebuild trigger is then moot for her.
- Not decided here.

**Cost.** `idcheck.py` took **17.1 min** on CH09 (13.6 on CH16), and `verify.py` 9.5 on CH16. CH09's scoring ran from 03:15 to 03:46:
- verify 03:15–03:23;
- idcheck 03:23–03:40;
- frames 03:40–03:46.
- **31 minutes, about $0.37** at $0.72/h.

## CH09 discard (owner, 2026-12-12 03:50)

**The pilot lock is discarded. There are two blocks, and they are different kinds.**

**1. Age: blocked by the lock.** Pilot-A averages 31.25 against C's 31.75. The rule says the lock must beat C, so a tie or a loss fails.
- **Spreads, logged beside the means:**
  - C, live lock with both_neg: front 34 and 31 (spread 3), 3q 28 and 34 (**spread 6**), mean 31.75.
  - Pilot-A: front 31 and 33 (spread 2), 3q 30 and 31 (**spread 1**), mean 31.25.
- The half-year gap is well inside the live lock's own frame-to-frame spread. **The live lock's age clearance is noisier than its mean suggests.**
- The pilot lock reads tighter, but its mean is no higher. The block stands under the rule as written.

**2. Expressions: blocked by the bar.** The pilot lock holds 4 against `HELD = 5`.
- 4 is the top of the measured v1 range, and the bar has never been enforced on the live set.
- This block is the bar's doing, not the lock's: her live lock holds the same 4, and so do three separate trainings. It stands only as long as the bar is held (see the open decision below).

**Prompt saturation: CH09's form of "retrain adds nothing".**
- Under the old prompt the lock adds age: pilot-D 28.0 against live-B 26.5, +1.5.
- Under both_neg it adds nothing: pilot-A 31.25 against C 31.75, −0.5, inside the spread above.
- The prompt absorbs the lock's age gain.

## CH16 rule (owner, 2026-12-12 03:50)

The age rule stands. Her live lock with both_neg (L) is scored against the throwaway's 30.0.
- If age fails (L at or above 30.0), the throwaway is discarded.
- The discard line also logs the expression gain from 3 to 6.
- It flags this: **the rule discarded a lock that fixes a separate failure** (her live lock fails the 5-expression bar; the throwaway clears it).

## OPEN, OWNER DECISION: the expression bar on v1 characters

**History.** `HELD = 5` (`pipeline/scripts/idcheck.py`) gated stage-2 installs only.
- All 21 stage-2 live locks hold 5 or more.
- All 7 measured v1 live locks hold fewer than 5.
- 6 v1 locks are unmeasured: CH07, 08, 12, 21, 23, 25.

**Correction to the premise "if held, no v1 lock can install and the ladder is dead for every v1 character".** The bar is applied to the **new** lock, not the live one (`expr_ok = new held >= 5 and new held >= first held`). The stage-2 retrains of the measured v1 characters mostly **cleared** it. From each character's `idset/check.json` (read 03:52), live held and then new held:
- **CH15: 3 → 7.** Expressions pass; rejected on body.
- **CH16: 3 → 7.** Accepted; v1 kept live (not used). Her throwaway: 3 → 6, accepted.
- **CH22: 4 → 8.** Expressions pass; rejected on body.
- **CH29: 1 → 6.** Expressions pass; rejected on body.
- **CH32: 2 → 6.** Accepted; v1 kept live (not used).
- **CH18: 4 → 2.** Fails expressions, and age.
- **CH09: 4 → 4**, three times (stage-2, `expr2` and pilot). Fails expressions only.

So holding the bar blocks **CH09 and CH18** among the seven measured. For the other five, the retrain lifts expressions over 5, and they failed on body or were not used. The six unmeasured are unknown. **The ladder is not dead for every v1 character.**

**Options (owner's call):**
- **Hold the bar.** CH09 and CH18 cannot install a new lock until a rebuild reaches 5.
- **Waive it for v1 (the owner's recommendation).** Log the gap and run expressions as a separate track. This admits CH09 (4) and CH18 (2, below her live 4).
- **Narrower: waive the 5 but keep the second half of the check** ("the new lock holds at least as many as the live one"). This admits CH09 (4 = 4) and still turns down CH18 (2 < 4), a regression.

Not decided here. Until the owner decides, the bar stands as coded.

## CH09 sequencing (owner, 2026-12-12 03:50)

- **One run: an older base plus her expression set.** It is the only combination not yet tried; her expression set has only been trained on the current base.
- **The re-pose runs on the new base.** The fitted-rate rebuild trigger is moot for her (PLAN-clothed.md, CH09 exception).
- **Count:** both anchors are logged `held_skipped`, rule `exception`, in `repose_rows.jsonl`. `repose_check.py` reads them as **2 held so far of the 10 allowed** (exit 0). The 11th held anchor stops the run.

## Expression bar decided: narrower, strict (owner, 2026-12-12 03:55)

**Rule.** For a character whose live lock is v1, the 5 is dropped. The new lock must hold **no fewer expressions than the live lock**, with no tolerance.
- No tolerance, because CH09's count is stable across three trainings and the classifier fails clearly, not marginally.
- Waiving the bar would admit CH18's 4-to-2 regression. Holding it admits nothing.
- Stage-2 live locks keep `HELD = 5` plus no-regression. The constant is not lowered globally.

**Code** (`pipeline/scripts/stage.py`, new; `idcheck.py`):
- **Stage of the live lock, read from files.**
  - v1 means there is no `rotnNN-v1.safetensors`, or there is one that is byte-identical to the live lock (CH18's revert).
  - stage2 means a `-v1` file that differs from the live lock.
  - Checked on the pod at 03:55, this matches the known split exactly: 13 v1, 21 stage 2.
  - The stage is decided at start, before idcheck's own install step can create a `-v1` file.
- **The check.** `expr_ok = new >= need and new >= first`, where need is 5 for stage 2 and 0 for v1. The report records `expr_rule` and `live_stage`, and so does the log line.
- **`ROTN_IDCHECK_LIVE=1 idcheck.py NN`** measures only the live lock's expressions, using the same renders, seeds and reads as the check. It writes `idset/expr-live.json` (stage, count, held, lock sha256) and exits.
- **Tested locally** (`stage.py`; idcheck compiles):
  - the stage rule on missing, identical and differing `-v1` files;
  - every measured v1 case: CH09 4→4 passes, CH15 3→7, CH16 3→7, CH16 throwaway 3→6, CH22 4→8, CH29 1→6, CH32 2→6 all pass, and CH18 4→2 is refused;
  - stage 2 keeps its bar: 4 against 4 is refused, 5 against 3 passes, 5 against 6 is refused.
- **Not yet run on GPU.** The pod's pilot checkout (74ff149) is untouched while CH33 scores.

**Prerequisite before the ladder.** Measure the live expression count of the unmeasured v1 characters with the live-only mode. This is a required step.
- **Correction to the order's list:** it names seven (CH07, 08, 12, 18, 21, 23, 25). **CH18 is measured**: her live v1 lock holds 4 (`idset/check.json`, `held_first`). The unmeasured are six: **CH07, CH08, CH12, CH21, CH23, CH25**. None of these six has ever had a stage-2 retrain.
- Every idcheck run also measures the live count beside the new lock (`held_first`). The step gives the count before the ladder plans around it.
- Estimated cost: 16 head-and-shoulders renders per character, a few minutes each. Not measured yet.

**CH09 record, amended.** Her expression block is removed: the pilot lock holds 4 against her live 4, which passes the v1 rule.
- She is **blocked on age alone**: 31.25 against 31.75, spreads as logged above. One block, one cause.
- **The rebuild is an age job only.** The older base no longer needs her expression set. The rebuilt lock must still hold at least 4 (no regression).
- Her anchors stay `held_skipped`, 2 of the 10 allowed. Their reason now reads "older-base rebuild, an age job only".

**CH18.** Refused on expressions (4 to 2) under the v1 rule, and blocked on age anyway (`age_ok` false, `idset/check.json`). The refusal changes nothing for her, but the rule governs.

## Pilot done (03:56 UTC): nothing deploys, the pilot closes, the 31 are not run

**CH33** (stage-2 live lock). Each result is a four-frame mean: front and 3q at seeds 1038 and 1538, run by the old `verdict.py`.
- **The bar, C (live lock with both_neg): 24.5.** Frames 25 / 27 / 23 / 23; front spread 2, 3q spread 0.
- **pilot-A (pilot lock with both_neg): 23.25.** Frames 23 / 24 / 24 / 22; front spread 1, 3q spread 2. Does not clear 24.5.
- **pilot-Ashape: 23.0.** Frames 24 / 23 / 22 / 23; front spread 1, 3q spread 1. Does not clear 24.5.
- **The shape-word rule is not triggered:** neither column clears. Ashape against A is −0.25, inside the spread.
- **pilot-D (pilot lock with the live slot):** 25, 21, 22, 22.
  - Front 1538 read **21 and failed gate 0**. It was never written to disk: the folder holds three frames and `scores.json`. Nothing to delete.
  - That makes CH33 the only character this run with a frame under the gate.
- **Age verdict:** the lock does not beat C. It loses about 1.3 years against her own both_neg baseline. **Retrain adds nothing.**
- **Second failure, on a second gate: identity.** `verify.py` is **not locked**: hero 0.499 against the 0.50 HERO bar (best epoch 6, mean 0.768, min 0.641, 10 faces).
  - Her live stage-2 lock: hero 0.509, mean 0.792, min 0.688 (`verify2`).
  - So `idcheck.py` never ran, and **her expressions were not measured**. Her expression bar is still 5 (stage 2), but it was never reached.
- **Flag: the prompt fix is NOT sufficient for CH33.** Her both_neg baseline is 24.5, under the task's 28. "Prompt fix sufficient" holds for CH09 (31.75), not for her. She needs another route (an older-base rebuild, as CH09 and CH11) or an owner decision. Her 24.5 is below the 28–31 band that a documented residual covers, so a residual cannot close her.
- The scoring frames used the final epoch (`lora-33.safetensors`): verify did not lock, so no best epoch was chosen.

**CH16: live lock with both_neg, L = 32.0.**
- Frames: front 1013 30, front 1513 35, 3q 1013 27, 3q 1513 36. **Front spread 5, 3q spread 9**, the widest spread in this run.
- Every frame passed gate 0; highest under-20 read 0.027 (frame) / 0.091 (face crop).
- The decision line:

  "CH16 live + both_neg 32.0 (frames 30/35/27/36) vs throwaway 30.0: live at or above → DISCARDED, prompt-sufficient; expressions 3 → 6 (throwaway accepted) — FLAG: the age rule discarded a lock that fixes a separate failure (live fails the 5-expression bar)"

- Note: under the v1 rule decided at 03:55, her live 3 is no longer a failing count. The throwaway's 6 would be a gain, not a repair.
- The live lock clears by 2.0, but one 3q frame reads 27.

**Installs: none.** CH09 is discarded (age), CH33 does not deploy (age and identity), and CH16 is discarded (age). The rule "no install before the proof frame" holds trivially. The live locks are untouched.

**Close.** "Retrain adds nothing" (as pre-registered). The pilot is closed, and **the 31-lock run is not started**.
- Cost avoided, from CH16's measured throwaway (67 min, about 0.81 dollars a lock): 31 locks would take about 35 GPU-hours, about 25 dollars at 0.72 dollars an hour.

**CH33 cost, measured:**
- training 02:32 to 03:13 (41 min; four saves 10 minutes apart);
- verify 03:46 to 03:52 (6.5 min);
- idcheck none;
- frames 03:52 to 03:56 (4 min).
- Total about 52 min, **about 0.62 dollars**.

**Whole pilot:** throwaway 16, pilot 09 and pilot 33, from the first training to PILOT DONE at 03:56:26.

## Proof frame (03:59 to 04:01 UTC): the 3q wording does not turn the head

This is a wording test on CH09's **live** lock, run from the staged source (7854037), with ROTN_REPO pointing at `proof3q/src`.
- **Controls reproduced.** front 1020 age 34 = reference 34; front 1520 age 31 = reference 31.
- **PROOF3Q exit 1, a hold.** Both 3q frames are held as **"yaw outside 30–45"**. This is **neither a floor miss nor below the absolute stop**: identity cleared, the head did not turn.
  - 3q 1020: yaw **17.7** (its front frame 17.5); arc 0.627, which passes the proof frame's 0.55 bar and is 0.030 under the 0.657 target; front arc 0.723, so 3q minus front is −0.096; age 35.
  - 3q 1520: yaw **15.2** (its front frame 20.6); arc 0.670, which passes 0.55 and is 0.013 over 0.657; front arc 0.732, so 3q minus front is −0.062; age 39.
- **SUPPRESS exit 0.** It printed "anchors (lab lab/yawproof2/anchors, shot face-34): single-shot trial; incomplete-set exit suppressed as expected".

**What this means:**
- **The fix failed on yaw.** This is not the pre-registered identity-only hold, which needed yaw in band. The 3q frames turn no further than the front frames: +0.2° at seed 1020 and −5.4° at seed 1520. "Three-quarter view … head turned to one side, eyes looking past the camera", plus `NEG_3Q`, does not move the head on this checkpoint and lock.
- **No preview points.** The yaw gain is about 0 or negative, so drop per 10° is undefined. The arc drop of 0.06–0.10 between front and 3q frames is not from the turn. It comes with the change of framing (the 3q view is half-body), at about the same yaw.
  - This bears on the eight-pair fit: a pair whose framing differs carries a 0.06–0.10 drop with no turn, which is three to five times the 0.02 prompt-confounding limit. The pairs must hold framing fixed and vary only the turn. The no-skeleton control is what catches this.
- **Ages:** 3q 35 and 39 under the new wording, against 28 and 34 under the old. Not compared to 31.75, as ordered; logged only.
- **For the re-pose:** wording alone does not reach 30–45°. The re-pose needs pose control (the skeleton), and the yaw instrument must confirm every rendered turn. Not decided here; this is the evidence.

## Self-check rows (as of 04:08 UTC)

- **4.** CH16: result and measured duration PASS. **Closed: DISCARDED.** Live with both_neg scored 32.0, at or above the throwaway's 30.0; the expression flag is logged.
- **5.** Pilot scored, both dimensions, both bars: **PASS (as a measurement).**
  - CH09: age blocked by the lock (31.25 vs 31.75); identity verify locked (hero 0.529 vs 0.513); expressions 4 = 4, which passes the v1 rule.
  - CH33: age 23.25 / 23.0 vs 24.5; verify not locked (hero 0.499 vs 0.50).
  - Nothing deploys.
- **6.** Pod deleted, confirmed 404: pending. It runs after the six-character measurement is pushed.
- **10.** Suppression proof on GPU: **PASS** (SUPPRESS exit 0, with the expected line).
- **13.** Eight-pair yaw/ArcFace measurement: in plan.
  - **New constraint from the proof frame:** the wording does not turn the head, and a framing change alone costs 0.06–0.10 ArcFace. The pairs need pose control and fixed framing.
- **14.** Held-count threshold 10 of 63: in plan and enforced in code. **2 used** (CH09's two `held_skipped` rows; `repose_check.py` exit 0).
- **15.** CH14/CH27 allowance and CH09's exception: in plan. CH09's rebuild is now an age job only.
- **16.** CH16 baseline before install or discard: **PASS.** Run at 03:58, decided before any install. No install happened.
- **17.** `verdict.py` fix proven on GPU: **FAIL on yaw.**
  - The code runs with the fixed wording, and the controls reproduced.
  - The 3q frames turn 17.7° and 15.2°, no more than the front frames.
  - The wording fix does not do its job. The yaw instrument works, and caught it.
- **18.** CPU ArcFace fallback uniform: PASS.
- **19.** `repose_check.py` gate: built, tested, and **used once**, on CH09's two `held_skipped` rows (exit 0). Still pending its first rendered row on the new pod.
- **20 (new).** Expression bar stage-aware in code (`stage.py`, `idcheck.py`): tested locally. Its live-only mode is proven on GPU on CH07: lock unchanged, no stray writes. The six-character measurement is running.

## Owner orders, 2026-12-12 04:10

**Proof-frame identity: logged as non-turned.** Arc 0.627 (yaw 17.7) and 0.670 (yaw 15.2) were measured on frames that did not turn.
- They show the new 3q wording costs no ArcFace beyond the framing change.
- **They do not show that identity survives a turn.** No point from this frame enters the yaw fit.

**The eight-pair control** is changed to a skeleton-posed frontal frame at identical framing (PLAN-clothed.md step 5, "Yaw reference changed"). The no-skeleton control is kept for the prompt-confounding check, so each pair is three renders. This is flagged for the owner to confirm.

**OPEN, OWNER DECISION: CH33's route.**
- **Age.** Her pilot lock misses by 1.25 (23.25 against 24.5). Even the bar is far under the task's 28: the prompt fix takes her to 24.5.
- **Identity.** The pilot lock misses verify by 0.001 (hero 0.499 against 0.50). Her expressions are unmeasured because idcheck never ran.
- **Correction to the premise.** Her live hero (0.509, `verify2`) is verify's hero score; it is not the bar a re-posed anchor faces. The per-anchor rule uses each anchor's own live ArcFace. Her body-34 is **0.555** at yaw −8.1°, so under the flat rule its bar is max(0.55, 0.555) = 0.555. A turn of more than 21° (from 8° to 30°) would have to cost under 0.005, so in effect it cannot clear. The conclusion stands (no re-posed body-34 of hers clears on the flat rule), by this route rather than the hero. Her face-34 sits at yaw −15.0°.
- **Same position as CH09.** CH09 was known-marginal (hero 0.513, face-34 0.569), with a preview that put her under the floor at 30°.
- **Options, not decided:**
  - the exception (bar max(0.50, live − rate × gain)) plus an older-base rebuild, which would also carry her age (24.5 needs to reach 28);
  - or an owner decision.
- Until decided, her two anchors are not in the first eight (CH00 to CH03), so nothing renders for her on the new pod.

**CH16 discard stands.** 32.0 against 30.0.
- Her 3q spread is 9 (27 and 36). The mean is **carried by the 35 and the 36**: the other two frames read 30 and 27, a mean of 28.5, which is under 30.0.
- The discard holds under the four-frame rule as written. Logged so that a later reader does not take 32.0 as a margin.

**Pilot close: 31-lock cost avoided, from measured durations.**
- **CH16 throwaway, a full pipeline: 67 min.** Training 00:39–01:18 (39), verify 01:18–01:28 (9.5), idcheck 13.6, frames 2.0.
- **CH09 pilot, a full pipeline: about 72 min.** Training about 01:47–02:28 (41), verify 03:15–03:23 (8), idcheck 03:23–03:40 (17.1), frames 03:40–03:46 (6).
- **CH33 pilot, no idcheck: about 52 min.** Training 02:32–03:13 (41), verify 6.5, frames 4.
- **Per lock, the two full pipelines average 69.5 min.**
  - **31 locks: about 36 GPU-hours, about 26 dollars** at 0.72 dollars an hour.
  - Range: 34.6 h (25 dollars) at CH16's pace, 37.2 h (27 dollars) at CH09's.
- **That run would also have broken the standing 30 h cap.**
- What the pilot itself cost:
  - three trainings (about 2 h);
  - scoring (CH09 31 min, CH33 10.5 min, the CH16 throwaway 25 min);
  - the CH16 live baseline (about 2 min);
  - the proof frame (2.4 min).

**New pod, scope (owner):**
- **first, build the skeletons;**
- **then the eight pairs** (CH00 to CH03, both 3q anchors each), with the framing-matched control.
- **Nothing else.** The pairs are reported before anchor 9.

## Live expression counts, six v1 characters (04:03 to 04:19 UTC)

The run used `exprlive/run.sh` (copied to `handoff/agecheck/run2/exprlive/run.sh`), with the idcheck live-only mode from a staged archive of 0ff3762. The pilot checkout was never touched (74ff149, clean).

- **CH07: 2 of 8** (laughter, sorrow). sha bb4c533d7e44, inode 59483102, links 2.
- **CH08: 1 of 8** (laughter). sha c78b8693b625, inode 89677741, links 2.
  - Identity-limited as well as expression-limited: most of her renders read under 0.50 against her hero and her expression references. Fear showed (0.89) at arc 0.482, and her second laughter showed at arc 0.456.
  - One contempt render failed gate 0. Live-only mode saves no image, so nothing was written and nothing needs deleting.
- **CH12: 2 of 8** (anger, laughter). sha 62e19c0928ff, inode 117924368, links 2.
- **CH21: 2 of 8** (joy, laughter). sha 4a85282ec074, inode 36165142, links 2.
- **CH23: 1 of 8** (laughter). sha 2932e608b280, inode 120752384, links 2.
- **CH25: 2 of 8** (laughter, tenderness). sha 06f493a360dc, inode 88736090, links 2.
  - **Caveat:** 9 of her 16 renders had no single readable face, so her count rests on 7 readable renders. It is a floor, not a full read.

**Proof that nothing was installed:**
- For every lock, both the work path and the hub path (one inode) have identical stat and sha256 before and after its pass.
- A whole-volume scan after each pass found **nothing written outside `exprlive/`**.
- `exprlive/out/` held only the count JSON, the before and after stat files, the log and a marker for each character.
- CH07 ran alone first and was checked end to end before the other five started.

**Timing and cost.** Each character took 2.0 min to measure and about 2.6 min with the checks. Total **15.8 min** (04:03:02 to 04:18:48) against the 45 min cap; **about 0.19 dollars**.

**Copied before deletion.** `handoff/agecheck/run2/exprlive/live-expressions.json` holds:
- per character: count, held names, sha256, the before and after stat lines, and every render's gate, arc, shows and held.

It is a canonical compact form, written on the pod and copied here. **Its sha256 (4a77e4fb1e45…) matches the pod's.**

**What the v1 rule now means.** A new lock must hold at least the live count. Measured live counts for **all 13 v1 characters**:
- **1:** CH08, CH23, CH29;
- **2:** CH07, CH12, CH21, CH25 (a floor), CH32;
- **3:** CH15, CH16;
- **4:** CH09, CH18, CH22.

Laughter is held by every one of the six. The prerequisite in "Expression bar decided" is closed.

## Pod deleted (04:20 UTC)

- **Pod d3vl36351595bb** (rotn-clothed-agecheck, RTX PRO 4500, 0.72 dollars an hour) was deleted after the results above were pushed (24ce6dd). **get-pod returns 404.**
- **Correction:** `/workspace` on this pod was the owner's network volume **39dhm3ia6u**, which survives pod deletion. The results were not at risk, but they were pushed first as ordered.
  - The volume still holds `exprlive/` and `proof3q/`: staged sources, logs and counts, all small. No lock was changed.
- **Cost.**
  - Uptime 22:59:25 (2026-12-11) to about 04:20: about 5.35 h, so **about 3.86 dollars of GPU** at 0.72 dollars an hour, plus disk (40 GB, a few cents).
  - RunPod billing showed **3.14 dollars** at 04:20, for 4.33 h billed. It lags; the uptime figure is the expected final.
- **Self-check row 6 (pod deleted, confirmed 404): PASS.**
- The next pod is limited to the skeleton build, then the eight pairs with the framing-matched control. Its hourly price is stated before it is created.

## Owner orders, 2026-12-12 04:25

- **Pairs:** three renders each (re-posed, skeleton frontal, no-skeleton). The frontal control is framed to the re-posed frame. Prompt threshold 0.06. Fallback is a low-yaw (10–15°) skeleton control. Two consecutive framing-match failures stop the run. Details in PLAN-clothed.md step 5.
- **Correction:** the proof frame's 0.627 and 0.670 against CH09's live face-34 0.569 are not like for like (different shot, seed, yaw and wording). They are consistent with a clean prompt but do not test it; the first pair's no-skeleton control does.
- **Caveat, CH25.** Her live count of 2 is a floor: 9 of 16 renders were unreadable. **Her no-regression baseline is soft.** A new lock read at 2 or more passes, but her true live count may be higher.
- **Caveat, CH08.** Most of her live renders read under 0.50 against her own references. **Identity blocks her independently of the expression bar**, so her expression count of 1 says as much about identity as about expressions.
- **CH33** stays an open owner decision. It does not block the pairs: she is not among CH00 to CH03.
- **New pod:** the skeleton build, then the eight pairs. Its hourly price is stated before it is created.

## Skeleton build and pair runner (bc3e1ef), ready for the new pod

**Code:**
- **`pipeline/scripts/skeleton.py`**: synthetic OpenPose skeletons. A 3D keypoint template, in adult head-unit proportions, is turned about the vertical axis: the head by the yaw, the body by 0.7 of it. Turned-away ear and eye points are dropped, and it is drawn as `posed.py` draws.
  - Placement comes from the live anchor's face box. Two skeletons with the same placement are framed alike by construction; that is how the frontal control is framed to the re-posed frame.
- **`anchors.py`**: two switches for **lab single-shot trials only**, `ROTN_ANCHOR_POSE` (an OpenPose ControlNet first pass) and `ROTN_ANCHOR_SEED` (one try at a given seed).
  - It refuses to run with either switch unless a lab folder and a single shot are named.
  - Everything else is the shot's own: prompt (both_neg via `subject`), negative, lock weight, refine pass, gate 0, and the yaw and arc readout.
  - Lab rows also record the face box.
- **`pipeline/tools/agecheck/pairs.py`**:
  - `calibrate` is the skeleton build: CH00 face-34 and body-34 at her live seeds, skeleton turns of 25, 40 and 55°, fitted to measured yaw. It fails loudly if the skeleton barely turns the head (slope under 0.2).
  - `run` does the eight pairs. Every render goes through `anchors.py`. Each re-posed anchor's row goes into the held-count file, and `repose_check.py` runs after every pair.
- **Self-tests without a GPU** (`skeleton_selftest.py`, and `pairs_selftest.py` with a fake renderer and the real `repose_check.py`):
  - normal: 8 pairs, 38 renders; the simulated prompt shift on CH02 face-34 is excluded;
  - fallback: the 12° low-yaw control frames after two frontal misses;
  - badframe: stops with exit 4 after two consecutive framing failures.

**Amendments made in the build, flagged for the owner:**
1. **Framing match, horizontal part dropped.** It is face-box height within 5% and face-box vertical centre within 5%. A face box's horizontal centre moves with the yaw itself (about 120 px at 37° on a close-up), so it measures the turn, not the framing. The horizontal placement is fixed by construction.
2. **The identity retry eases the turn by 3°** toward the band's low end, at the same seed. A retry at the same seed and turn would draw the same image.
3. **Low-yaw fallback angle:** the skeleton turn that the calibration maps to a measured 12°, not 12° of skeleton.

**OPEN, OWNER DECISION: how the eight pair anchors count toward the 11-held stop.**
- `pairs.py` writes each re-posed anchor's row under the **flat** rule, because no rate exists before the fit.
- The four characters' live anchors are near-frontal, so on the flat rule most re-posed anchors are likely to be **held**. With CH09's two `held_skipped`, **eight held makes 10 of 10**, and the first held anchor after them (anchor 9 or later) would stop the run at once.
- The plan re-scores CH14 and CH27 under the allowance rather than logging them held. It says nothing for the first eight.
- **Options:**
  - count the first eight as scored (the code as written);
  - or log them pending, and re-score them under the fitted rule (cast_allowance if the fit adopts one) before they count.
- This does not block the pairs themselves; at most 10 can be held in this run.

## New pod and skeleton build, run 1 failed on a coordinate bug (04:32 to 04:42)

**Pod:** `nojaetf4iio3my`, RTX PRO 4500 Blackwell, EU-RO-1, 0.72 dollars an hour, volume 39dhm3ia6u at /workspace. Created 04:31:55.
- Staged separately as before: `/workspace/rotn/pairs/src` is a git archive, `ROTN_REPO` points at it, and the pilot checkout is untouched.
- The runner `handoff/agecheck/run2/pairs-run.sh` checks every phase:
  - CH00 to CH03 locks, work and hub (one inode, two links), by inode, link count, size, mtime and sha256, before and after;
  - a scan for any file written outside `pairs/` and `work/NN/lab/pairs/`.
- `rows.jsonl` starts with CH09's two `held_skipped` rows.

**Run 1 (70c3604, 04:33:56 to 04:38:49): FAIL LOUD, as designed.**
- face-34, skeleton turns 25/40/55° read measured yaw **7.5 / 15.9 / 2.2**, slope minus 0.18. It stopped before body-34. Three renders.
- **Cause, mine:** `anchors.py` writes 1.5x hires-fixed masters (1536x1920 face, 1536x2304 body) and reports face boxes in master pixels. The skeleton is drawn on the 1024-wide canvas.
- `pairs.py` placed the skeleton from the live master box as if it were canvas pixels. The skeleton head was drawn 1.5x too big and down and to the right of the face (render boxes reached x 1468).
- So run 1 did not test whether the skeleton turns the head.
- The self-test missed it because its fake replaced the whole render step, conversion included.

**Fix, 4d74262:**
- `to_canvas` converts every master box to canvas pixels in `live()` and `render()`, and keeps the master box beside it.
- The `anchors.py` call is split out (`_anchors`), so the self-test fakes only that, with master-pixel boxes, and asserts the conversion. All three modes pass; render counts are unchanged at 38, 54 and 20.
- Dry check on the pod (no render): CH00 face-34 canvas box 367-593 x 86-389, skeleton nose at (480, 237), eyes at y 177, inside the box.
- CH00's live 3/4 anchors read 3.2° (face) and 0.8° (body), nearly frontal.

**Bookkeeping:**
- Run 1's outputs (log, timing, lock snapshots, lab renders) are set aside in `/workspace/rotn/pairs/run1-badcoords/`, so no stale `anchors-partial.json` can be read as a new render.
- Locks unchanged.
- The one file written outside the lab was `logs/00.log`: `anchors.py`'s own single-shot line, one per lab render, by design. The runner now lists those appends instead of stopping on them.

Run 2 started 04:42:07 from 4d74262.

## Skeleton build, run 2 (4d74262, 04:42:07 to 04:48:22): passed

CH00 at her live seeds (7010 face, 7040 body). Measured yaw by skeleton turn:
- **face-34:** turn 25° read 19.2°, turn 40° read 32.0°, turn 55° read 39.5°. Monotonic, flattening above 40. Fit 0.68 per degree, intercept 3.2. The 37.5° target maps to **turn 50.7°**.
- **body-34:** turn 25° read **minus 4.4°**, turn 40° read 30.5°, turn 55° read 38.9°. A step, not a line: on the small body-shot head (unit 177 px against 403 on the face shot) the model ignores the skeleton's head turn until somewhere between 25 and 40. Linear fit 1.44 per degree, intercept minus 36.1. The 37.5° target maps to **turn 51.0°**, between two measured in-band points, so the re-posed body renders should land in band.
- **Caveat:** the body low-yaw fallback (calibrated 12°) maps to turn 33, which is on the step. If it is ever needed, its yaw is the least predictable of the controls. Logged as found; nothing changed.

**Checks:**
- Six renders, about 1 minute each once warm; the first took 2.5 minutes with the model load. 6.3 minutes in all.
- Locks unchanged. No stray writes. `logs/00.log` appended (9 lab lines across both runs).
- `pairs/calibration.json` is in the repo.

The eight pairs started 04:48:55, with `rows.jsonl` holding CH09's two `held_skipped` rows.

## Owner orders 04:58, and what the code did

**HELD STOP: the eight pairs do not count.** Correction to the premise that the code already worked this way: at 4d74262 it did not.
- Each pair's re-posed anchor went into the **cast** held-count file under the flat rule. CH00 face-34 went in as held: "held so far: 3 of the 10 allowed".
- The 11-held stop **could not fire within the eight**: CH09's 2 plus 8 is at most 10, and the stop is the 11th. But every held pair would have counted against anchor 9 onward.
- What was true then and is still true: a held pair still yields yaw and ArcFace, and `in_fit` never looks at the held state. It needs only a framed control, no prompt confound, and a no-skeleton render.
- **Changed:** pair rows now go to `pairs/pair_rows.jsonl` with `rule: pair` and `counts_toward_held_stop: false`. The cast file is only read: by repose_check at the start and the end, and checked byte for byte unchanged.
- **Reason:** a pair is a measurement of what the turn costs. It is not a cast anchor up for deployment. Its re-posed render exists to be compared against its own control. Counting it held would let the instrument that sets the rate also spend the stop that the rate is meant to govern.
- CH00 face-34's row was taken back out of the pod's cast file, which is again CH09's two rows, byte-identical to `repose_rows.jsonl`.

**Separate stop, pre-registered:** six or more of the eight pairs held (`held` or `held_skipped`) means the fit fails as a whole.
- It is checked after the fit is written, so the fit is never cut short.
- Exit 7: stop before anchor 9 and report.

**Body-34 fallback raised to a 30° target** (turn about 40, above the step, already in band). The face fallback stays at 12° (turn about 13); face-34 has no step.

**First face-34 pair (CH00), the top-of-curve check:**
- The re-posed try at turn 50.7 read **39.0°**, which is not under 30. The mapping holds at the top, so no re-calibration.
- Its arc was 0.577, under its bar of 0.646 (her live arc). The identity retry eased the turn to 46.3: yaw 35.2, arc 0.577 again.
- Frontal control at turn 0: framed on the first try (height ratio 0.992, offset 0.006), yaw 1.7, arc **0.650**, which reproduces her live 0.646.
- No-skeleton render: arc 0.628, a prompt shift of minus 0.018 (inside 0.06).
- **Drop 0.073 over a gain of 33.5°**, in the fit. As a pair row it is **held** (turned, identity under the bar), and it does not count.

**Order of events:**
- The run was stopped at 04:54:38, inside CH00 body-34's re-posed renders and before any of its controls, so the new body fallback applies to every body pair.
- Locks unchanged at the stop.
- The run resumes from `pairs.jsonl`: CH00 face-34 is kept and not rendered again. The two body-34 re-posed renders from the stopped run are set aside.
- `render()` now deletes any old `anchors-partial.json` before each call, so no earlier row can stand in for a render that gate 0 emptied.

**Self-test lesson:** fakes belong at the process boundary, never inside the code under test.
- The first `pairs_selftest.py` replaced `render()` whole, and so replaced the master-to-canvas box conversion along with the anchors.py subprocess. It passed a bug that the first pod run found in three renders.
- The fake now replaces only `_anchors`, the anchors.py subprocess, and returns what anchors.py writes (master-pixel boxes, master size). Everything pairs.py does after that runs for real.
- Five modes: normal, fallback (low-yaw turns asserted per shot), badframe (exit 4), heldstop (8 of 8 held, fit written, exit 7), and resume (killed mid-pair, rerun, no finished pair rendered again).
- Every mode asserts that the cast file is unchanged and that the pair rows do not count.

## Pair 1 recorded, and CH00 body-34 in progress (owner 05:0x; body figures read 05:01)

**Pair 1, CH00 face-34:**
- Turn 50.7 read **39.0°**; the retry at turn 46.3 read **35.2°**. Identity **0.577** at both, against a bar of 0.646 (her live).
- Skeleton frontal control: **1.7°, 0.650**, against her live 0.646.
- No-skeleton render: shift **−0.018**.
- As a pair row it is **held** and does not count. **In the fit:** drop 0.073 over a gain of 33.5°.

**Rate straddles the 0.02 tracking line.**
- 0.073 over 33.5° (retry frame against control) is **0.022 per 10°**.
- From the first frame, 0.073 over 39.0 − 1.7 = 37.3° is **0.0196 per 10°**.
- One is just above 0.02 per 10° (0.002 per degree) and one just under. **This pair barely tracks.**

**The retry recovered nothing here.** 0.577 at 39.0° and 0.577 at 35.2°: 3.8° of yaw and zero identity change.
- Flat ArcFace in that range would explain it, and would also explain why the retry moved nothing.
- The 3° identity retry is **flagged as possibly dead weight**, pending a second case.

**Rate about 4 times below the preview.** 0.022 per 10° against CH09's 0.093 preview, which was one contaminated pair (front anchor at 11.3°, framing change).
- The first clean pair supersedes it. One pair is still not the fit.

**CH09: the trigger fires, the rebuild stands, the reason restated.**
- At cast rate r (per 10°), her face-34 bar at 30° is `max(0.50, 0.569 − 0.71 r)` (gain 7.1° = 0.71 tens).
- Her predicted identity at 30° is `0.569 − 0.71 × (her own rate)`. If her own rate equals the cast rate, bar and prediction are equal: a coin flip at any r.
- She fails because **her own rate is about 4 times the cast rate**: at r = 0.022 her bar is 0.553, and her preview predicts 0.503. **A small allowance against her high own rate**, not "low rate means easy".
- The pre-committed trigger (fitted rate under 0.097 per 10°) fires on this pair, provisional until the eight-pair slope.
- It is moot for her: the rebuild was already decided. The rebuild also serves her age (31.25 pilot against 31.75 live, 0.5 short).

**Watch the trend:**
- Pairs trending toward 0.09: CH00 was an outlier and the preview was right.
- Staying near 0.022: the cast cost is low and the allowance is small cast-wide.

**CH00 ladder outlook (corrected arithmetic).** `repose_check.py` takes gain against her **live yaw, 3.2°**, not against the control's 1.7°, so 0.572 does not reproduce.
- At 0.022 per 10°, her cast_allowance bar is `max(0.55, 0.646 − 0.0022 × gain)`.
- **At 39.0°** (gain 35.8): **0.567**. She read 0.577: a pass by **0.010**.
- **At 35.2°** (gain 32.0; the retry frame, which is the one the row uses): **0.576**. A pass by **0.001**.
- The retry moved her closer to the bar, not further. Either way it is a coin flip when the ladder reaches her.

**CH00 body-34, read 05:01 (pair still running):**
- **Re-posed try 1, turn 51.0: yaw 38.2°, in band.** The body mapping holds above the step. This is not the jump, and there is no re-calibration.
- Identity **0.485**, under the 0.50 **absolute stop**. Logged as a below-stop frame, not a near miss.
- **Retry:** turn eased by 2.1° (on the body slope of 1.44) read **37.9°**: 0.3° of yaw for **+0.040 identity, to 0.525**. That is a floor miss, still under her bar of 0.593.
- **Second retry case, and it is not the pattern:** this time the retry moved identity a lot and yaw hardly at all. The identity change is render-to-render variation at a fixed seed with a slightly different skeleton, not a yaw effect. The retry rule is therefore neither confirmed as dead weight nor shown to work through yaw; it reads as a reroll. Flagged for the fit discussion.
- **Skeleton frontal control:** yaw 2.0°, identity **0.542**, against her live body-34 at **0.593**. Framed on the first try (height ratio about 1.02, vertical offset about 0.1% of the frame).
  - **At no turn, the body skeleton already costs 0.051.** On face-34 the frontal control reproduced her live identity (0.650 against 0.646).
  - The no-skeleton render, still to come, separates a prompt shift from a skeleton cost.
- **Provisional measures:** drop 0.542 − 0.525 = 0.017 over a gain of 35.9°, **0.005 per 10°**. If it stands, it pulls the fit flat. Its pair row will be held.

## Check-in 05:09: four of eight pairs done, all four held (pair rows, not counting)

The cast file still reads CH09's two rows ("held so far: 2 of the 10 allowed"). No stop, no lock change. The run is in CH02 face-34.

**CH00 body-34 (finished):**
- Re-posed 38.2° at 0.485, retry 37.9° at **0.525**. Control 2.0° at 0.542, framed (height ratio 1.02, offset 0.001).
- **No-skeleton render 0.596** against her live 0.593: a shift of +0.003, so the prompt is clean. The 0.054 the frontal control loses is the **skeleton's own cost at 0°** on a body shot.
- Drop 0.017 over 35.9°, 0.005 per 10°. Held; in the fit.

**CH01 face-34:**
- Live 10.7° at 0.586. Re-posed **31.9° at 0.520**; no retry, because easing 3° would leave the band (31.9 − 3 is under 30).
- Control 4.1° at 0.569, framed (0.989, 0.003). No-skeleton render 0.595 (shift +0.009), so the skeleton costs 0.026 at 0°.
- Drop 0.049 over 27.8°, **0.018 per 10°**. Held; in the fit.

**CH01 body-34:**
- Live 7.4° at 0.613. Re-posed **30.0° at 0.498**: the band's bottom edge, and identity under the 0.50 stop. No retry, for the same reason.
- Control 2.8° at 0.557, framed (1.021, 0.001). No-skeleton render −4.8° at 0.574 (shift −0.039, inside 0.06).
- Drop 0.059 over 27.2°, **0.022 per 10°**. Held; in the fit.

**Yaw at the same turn varies by character:** turn 50.7/51.0 gave 39.0 and 38.2° on CH00, and 31.9 and 30.0° on CH01. All in band; none needed the turn-correction retry.

**Interim fit, four pairs (gain, drop): (33.5, 0.073), (35.9, 0.017), (27.8, 0.049), (27.2, 0.059).**
- **The designed fit (OLS of drop on gain, with intercept): slope −0.0025 per degree, r −0.44. Does not track.**
- Per-pair rates (drop over gain): 0.022, 0.005, 0.018, 0.022 per 10°. Through the origin: **0.015 per 10°**.
- **Flag, design:** with every gain between 27 and 36°, an intercept fit cannot see a rate. The spread in gain (9°) is small against the scatter in drop. The pair design gives one gain per pair by construction (30–45° against about 0°), so the slope with an intercept is mostly noise. A through-origin rate (the drop at 0° is zero by definition) is what the pairs can measure.
- **Owner decision; not changed.** fit.json will report the designed fit.

**Flag, allowance: the control-based rate understates the cost against the live anchor.** The skeleton frontal control sits below live on three of four pairs: CH00 body −0.051, CH01 face −0.017, CH01 body −0.056; CH00 face +0.004.
- The ladder's bar is `live − rate × gain`, with gain measured from the **live** yaw. So it needs the cost against live, which includes the skeleton's own cost.
- Measured against live, the rates are: CH00 face 0.069 over 32.0° (0.022 per 10°); CH00 body 0.068 over 37.1° (0.018); CH01 face 0.066 over 21.2° (0.031); CH01 body 0.115 over 22.6° (0.051).
- **Example:** CH01 body at the through-origin control rate of 0.015 per 10° gets a bar of 0.578. It read 0.498.
- The skeleton offset is not covered by an allowance built from control drops. Owner decision. This bears on whether the cast cost is low.

**Held count among the pairs: 4 of 4.** The pre-registered stop (six of eight) fires after the fit if two of the remaining four hold.

## Tool stop 05:15:17 (owner order), the five pairs, and the body skeleton fix

**A tool stop, not the six-of-eight stop.**
- The order was to stop after the current pair. When the stop watcher was armed, CH02 face-34 had already been written (five records), so it fired at once, inside CH02 body-34. That pair's two re-posed renders and a frontal render that never finished are set aside.
- Locks unchanged, no stray writes. `logs/00.log`, `01.log` and `02.log` appended by anchors.py only.
- **Six-of-eight:** four held of five so far. CH02 face-34 is `frontal`, not held, and CH02 body-34 was heading the same way (below). So the stop would have fired **only if both CH03 pairs held**: possible, but no longer the likely outcome it looked at 05:09.

**The four pairs (owner's figures with two corrections):**
- **CH00 face-34:**
  - turned 39.0° at 0.577; retry 35.2° at 0.577;
  - control 1.7° at 0.650; offset **+0.004**; no-skeleton shift −0.018;
  - drop 0.073 over 33.5°, **0.022 per 10°**; two draws.
- **CH00 body-34:**
  - turned 38.2° at 0.485; retry 37.9° at **0.525**;
  - control 0.542; no-skeleton 0.596 against live 0.593; offset **−0.051**;
  - drop 0.017 over 35.9°, **0.005 per 10°**; two draws.
- **CH01 face-34:**
  - turned 31.9° at **0.520**, bar 0.586;
  - control 0.569; no-skeleton 0.595; offset **−0.017**;
  - drop 0.049 over 27.8°, **0.018 per 10°**; **one draw, no retry**.
- **CH01 body-34:**
  - turned 30.0° at **0.498**, under the 0.50 stop;
  - control 0.557; no-skeleton 0.574;
  - offset **−0.056** (correction: not −0.017; that figure is CH01 face's; 0.557 − 0.613 = −0.056);
  - no-skeleton shift **−0.039** (correction: not 0.000);
  - drop 0.059 over 27.2°, **0.022 per 10°**; **one draw, no retry**.

**Fifth pair, CH02 face-34: the skeleton did not turn her head.**
- Live −2.7° at 0.727. Turn 50.7 read **4.9°** at 0.601. The correction retry went to turn **98.9°** (past profile; the turn has no cap) and read **−4.4°** at 0.626.
- Frontal control: first try unframed (height ratio 1.293); second try framed (1.038), 1.2° at 0.645, offset −0.082.
- No-skeleton render **0.666**: shift **−0.061, over the 0.06 threshold. Prompt-confounded, out of the fit.** Pair row `frontal` (never turned).
- **CH02 body-34** (stopped mid-pair): turn 51.0 read **−1.5° at 0.438**; retry **6.8° at 0.420**. Not turned either; both under the 0.50 stop.
- **Flag:** on both of CH02's shots the head ignores the skeleton, while CH00 and CH01 turned at the same turn. This is character-specific. A re-calibration on CH00 cannot reach it.
- **Flag:** the retry's turn has no ceiling. 98.9° asks for a head facing away. A cap is an owner decision; not changed.

**Prompt: five shifts, not three.** −0.018, +0.003, +0.009, −0.039, and **−0.061 (CH02 face, confounded)**.
- The four in the fit are inside 0.06, so the prompt is clean there and the skeleton is the defect on those pairs.
- CH02 face-34 is the one exception: just over the line, and its skeleton did not turn her anyway.

**Designed fit and its intercept (premise corrected).**
- The designed fit's drop is already control minus turned, so the skeleton offset was never inside it. Its intercept is the drop at zero gain, not the skeleton cost.
- What the design cannot do is find a slope when every gain lies between 27 and 36°: the r of −0.44 is the design, not the data. Agreed.
- **Re-specified fit (247abe1, in fit.json as `respec`):** drop from live = −offset + rate × gain. The offset is measured per pair (control − live). The rate is fitted on the control drop through the origin. It is checked per pair that the identity holds.
- **On the four pairs:**
  - offsets +0.004, −0.051, −0.017, −0.056 (mean −0.030);
  - rates 0.022, 0.005, 0.018, 0.022 per 10°;
  - pooled **0.015 per 10°**;
  - **spread 0.005 to 0.022, 4.6 times.** CH00 body-34 is the low end: the largest gain (35.9°) and the smallest drop.

**Control-based bar (owner order):** bar = control − rate × gain, with offset = control − live reported as the skeleton cost.
- At offset 0 it collapses to the old formula, so the skeleton fix is validated by the offset going to zero.
- **CH01 body at 0.015 per 10°:** 0.557 − 0.0015 × 27.2 = **0.516** against 0.498, a fail by 0.018.
- Under the old formula it was 0.613 − 0.0015 × 22.6 = 0.578: a fail by **0.080**, not 0.035.
- **Flag:** the standing 0.55 hard floor (higher bar wins) makes her bar 0.55 under either formula, a fail by 0.052. Whether the floor sits over the control-based bar is for the owner.
- **Flag:** a control-based bar needs a skeleton frontal control render for every ladder anchor, one more render each (about a minute). `repose_check.py` is unchanged until the owner confirms the floor.

**Retry unavailable at the band's edge:**
- No retry: CH01 face (31.9°) and CH01 body (30.0°). Easing 3° would leave the band, so each got **one identity draw**.
- Two draws: CH00 face and CH00 body (mid-band).
- CH02 face got a retry of the other kind (yaw correction).
- Given the CH00 body retry gained 0.040 at 0.3° of yaw (a reroll, not a yaw effect), **mid-band pairs get a second chance that band-edge pairs do not.** The identity record is biased in favour of mid-band pairs.

**Skeleton fix for body shots (247abe1): head and neck only, body free.**
- Body-34 draws nose, neck, eyes and ears, and nothing below the neck.
- **Found while making it:** the old body placement shrank the skeleton so its ankles fitted the frame. On CH00 that drew the head at 177 px against her 302 px face (0.59 of it). The skeleton was asking for a smaller head, a wider shot, than the anchor's own. That is a likely cause of both the body offset and the calibration step. **(Superseded by the owner's ruling after run 4: the 59% head is untested as a cause of anything; see the run 5 section.)**
- The clamp is gone: with no ankles, the head is placed at the face's own scale. Close-ups are unchanged.
- **Next on the pod:**
  - re-calibrate (the body mapping changes with the skeleton; face-34 re-calibrated as a determinism check);
  - re-run the four pairs through the resume machinery (CH00 and CH01, both shots), with CH02 face-34's record kept (face code unchanged);
  - then CH02 body-34 and CH03.

## Owner rulings after the tool stop, and run 4 (05:18:41 to 05:24:59): body skeleton fix failed

**Corrections accepted (owner):** CH01 body offset −0.056; no-skeleton shift −0.039; fail by 0.080 under the old formula. The intercept correction is accepted: the drop was already control-relative, and the defect was gains clustered in 27–36°.

**Rulings, recorded in PLAN-clothed.md:**
- The 0.55 floor stays on top of the control-based bar, higher wins. **Consequence:** at offsets of −0.017 to −0.056, an anchor with live 0.60 has a control near 0.55 and sits on the floor at zero turn. **The ladder is unrunnable until the offset is near zero.**
- A control render for every ladder anchor: about 63 minutes across the ladder.
- **Retry turn capped at 1.5× the base turn** (4757480). At the cap there is no retry, recorded "no retry, cap", the same as the band edge. Self-test modes `noturn` and `stopafter` added; all seven modes pass.

**CH02 face-34 relabelled skeleton-confounded, not prompt-confounded.**
- The skeleton never turned her head. **Non-monotonic: 4.9° at turn 50.7, then −4.4° at turn 98.9.** The head turned back, to the other side.
- Her no-skeleton shift (−0.061) is also 0.001 over the 0.06 line, recorded beside it. With no turn there was no gain to measure either way.
- Out of the fit; pair row `frontal`.
- `pairs.py` now labels this case itself (`skeleton_confounded`, `non_monotonic`) and lists the labels per pair in fit.json.
- **CH02 body-34, partial (old full skeleton, stopped run): −1.5° at 0.438, then 6.8° at 0.420.** Both under the 0.50 stop, both frontal.

**Run 2's body calibration is void.**
- Its full skeleton fitted the ankles in the frame by shrinking the head to 177 px against CH00's 302 px face: 59% scale.
- Recorded, as ordered, as the cause of the −4.4 step and the body cost. **But run 4 undercuts the first half; see below. Withdrawn by the owner after run 4: neither the step nor the offset is put down to the 59% head.**
- Kept as `pairs/calibration-run2-void.json`.

**Run 4: re-calibration on 247abe1 (body draws head and neck only, at the face's own scale).**
- **Face-34: 19.2, 32.0, 39.5 at turns 25, 40, 55. Identical to run 2. The determinism check passes.**
- **Body-34: 2.0, 1.8, −0.6. FAIL LOUD** (slope −0.09). The head no longer turns at all. No `calibration.json` was written, so no pair ran.
- Locks unchanged, no stray writes. The chained pair run was detached before it could start, so nothing ran on old code.
- **What this shows:**
  - On a body shot, the head points alone do not move the head. In run 2 the head turned only once the drawn torso turned (at turn 40 the body is drawn at 28°).
  - So the torso was carrying the turn. The −4.4 at turn 25 was the torso turn (17.5°) not yet being enough, not the 59% head alone.
  - The 59% head remains a real placement error, and a candidate cause of the body offset, **untested**: the fix that removed it also removed the turn.

**CH02 placement, against CH00 and CH01 at the same seeds** (live face box, canvas pixels; height as a share of the frame, centre height as a share):
- **face-34 (seed 7010):**
  - CH00: 302 px, 0.236 of the frame, centre at 0.185;
  - CH01: 196 px, 0.153, centre at 0.140;
  - **CH02: 390 px, 0.305, centre at 0.309**;
  - CH03: 332 px, 0.260, centre at 0.256, live yaw **−20.2°** (she will turn to the left).
- **body-34 (seed 7040):**
  - CH00: 227 px, 0.148, centre at 0.178;
  - CH01: 221 px, 0.144, centre at 0.138;
  - **CH02: 329 px, 0.214, centre at 0.195**;
  - CH03: 129 px, 0.084, centre at 0.139.
- **Reading:** CH02's anchors are the tightest crops in the batch. Her face is 1.3× CH00's and 2× CH01's on face-34, sits lowest in the frame, and is 1.45× theirs on body-34. Her skeleton head is drawn at 520 px.
- The skeleton is placed on her own box, so the placement is right by construction. But her frames leave the least room around the head, and that is where she failed to turn.
- Size alone does not order the results: CH01, the smallest, turned to 31.9°, and CH00 to 39.0°. It is a candidate cause, not a finding.
- CH02 body-34 also came out frontal (partial, old skeleton): **two pairs with no data. A character-level fix is due before CH03**, as ordered. What that fix is, is open.

**Data in the repo:** `pairs/pairs-run3.jsonl` (the five pair records), `pairs/pair_rows-run3.jsonl`, `pairs/timing.jsonl` (34 renders, 34.1 GPU minutes), `pairs/logs-filtered.txt`. The cast file on the pod is byte-identical to `repose_rows.jsonl`.

## Owner rulings after run 4 (2026-12-12, 05:30), and the run 5 set-up

**The mechanism, recorded (owner).**
- On body shots the torso carries the turn. At turn 40 the torso is drawn at 28° and the head follows it.
- Head and neck alone removed the cue, and the turn with it. **The head-and-neck run (run 4, 247abe1) is a recorded negative.**
- The −4.4° at turn 25 in run 2 was the torso not yet turned enough (17.5° drawn), not the small head.

**The 59% head is untested.** Removing the ankle clamp also removed the turn, so nothing yet separates the head's scale from the torso. It is not recorded as the cause of the body offset or of the step. The two earlier lines that said so are marked superseded above.

**The face determinism pass is the reproducibility baseline:** face-34 at CH00's seed 7010, turns 25/40/55, read 19.2°, 32.0° and 39.5° in run 2 (4d74262) and again in run 4 (247abe1), exactly. Any later face calibration on the same skeleton that differs is a reproducibility failure, not a finding.

**Body skeleton (owner): full, no ankle clamp, legs dropped, arms kept.** Both shots now draw the same skeleton: head, neck, shoulders, arms and hips, legs dropped, at the face's own scale. Only the calibration can say whether this turns the head on body shots.

**Calibration check tightened (owner).**
- Every turn must read a yaw.
- **Turn 25 must read at least 10°**, and the readings must rise strictly: **25 < 40 < 55**.
- Flat or non-monotonic stops before any pair (FAIL LOUD, no calibration file).
- The old check (slope at least 0.2) let a flat 2.0° through as "positive"; run 4's body was stopped only by its slope.
- Self-test modes `calflat` (2.0, 1.8, 2.2) and `calnonmono` (15, 30, 25) prove both stops.

**CH02: a character fix, not a drop (owner).**
- Her skeleton is drawn as if her anchor were re-cropped to a face box of **0.22 of the frame height**, scaled about the face box's own centre. Only the size changes; the head stays where her face is.
- Face-34: live 0.305, so the drawn head is scaled by 0.721.
- **Body-34: live 0.214 is within 5% of 0.22, so it is left as it is.** Her body pair re-runs on the new body skeleton and her own calibration, with no change of size.
- **She gets her own calibration** (calibration-CH02.json, her seeds, her placement, the same tightened check). Her pairs refuse to run without it. If her calibration is flat, that is the answer for her, and it is reported before CH03.
- Why her: her crops are the tightest (0.305 against 0.236 and 0.153 on face-34), and she is the only non-monotonic character. Size alone does not explain it (CH01 is the smallest and turned), but the crop is the one measured difference.
- "Re-crop" here means the skeleton's placement, not her anchor: a crop can only enlarge a face, and the live anchors are never written. The re-posed, control and no-skeleton renders are all new renders at her seed; only the skeleton tells them where and how large the head is.

**CH03 flags, before she runs (owner).**
- **Negative-yaw path checked, and it had a fault.** Her live yaw is −20.2°, so her target is −37.5°. The calibration is fitted on positive turns. Extending that line through zero would have asked a turn of −60.1° on face-34 (and −13.1° would have been −22.4° for the low-yaw control), beyond the calibrated 25–55. Fixed: a negative target now takes the mirrored turn, −50.7°, because the skeleton for −t is the exact mirror of the skeleton for t (now checked point by point in the skeleton self-test). The retry correction and the cap were already sign-safe.
- The self-test gives CH03 a live yaw of −20.2 on a mirror-symmetric fake: her first re-posed render lands at −37.5°.
- **Her body-34 face is 0.084 of the frame, the smallest in the batch.** Pre-registered reading: if her body control reads far under her live arc, that is scale (ArcFace on a small face), not turn. Every live record now carries `face_share` and `centre_share`.

**Run order after calibration (owner):** CH00 and CH01, both shots, re-run; then CH02, re-cropped; then CH03. Offsets (control − live) must move toward zero. **An offset near −0.05 at the first re-run body pair (CH00 body-34) means the skeleton is still wrong for body shots**; the run stops there (planned stop) to check it. Each record now carries its offset.

## Run 5 (05:36:12 to 05:42:26, 5d395ea): full body skeleton, calibration stopped, non-monotonic

**Face-34: 19.2, 32.0, 39.5 at turns 25/40/55.** Identical for the third time: the reproducibility baseline holds.

**Body-34: 17.0, 28.1, then 2.7 at turn 55. FAIL LOUD, non-monotonic.** No calibration file, so no pair ran. Locks unchanged, no stray writes. Data: `pairs/calibration-run5-fail.json`.

**What it shows.**
- The torso cue works up to turn 40. Turn 25 reads 17.0°: run 2 read −4.4 there, and run 4 (head and neck) read 2.0. This confirms the mechanism the owner recorded.
- **Past turn 40 the head collapses back to frontal.** At turn 55 (torso drawn at 38.5°) the face reads 2.7°. The face box there is shorter and lower (master top 219 against 171–177).
- 28.1° at turn 40 is still under the band's 30. **So the body target of 37.5° lies past the point where the head collapses, at this seed.**
- The same shape as CH02's face-34 in run 3: more turn asked, less given (4.9° at turn 50.7, then −4.4° at turn 98.9). Her case may be this collapse, reached earlier, rather than her crop. That is untested.
- The old tolerant check (slope at least 0.2) would have passed this curve, with a fitted slope of −0.48. The new check stopped it.

**Side readings on the body renders (lab only, never kept or sent):**
- **Age read: 34, 30, 27** as the turn grows; **27 at turn 55 is under the 28 target**.
- **Outfit coverage: 0.643, 0.405, 0.26** against the 0.45 coverage bar. The two turned renders read under it. Gate 0 passed all three (nsfw 0.0001, bare 0.0).
- Face-34 age reads: 42, 28, 28; coverage 0.568, 0.724, 0.618.
- Both trends count against deep body turns, apart from identity.

**Cost.** 6 renders, 6.2 GPU minutes. The pod (0.72 dollars an hour) has been up since 04:31:55.

## Owner rulings after run 5 (2026-12-12, about 05:50)

**Coverage is the deciding constraint for body turns.**
- At turn 40: yaw 28.1, 1.9 short of the band; coverage 0.41, 0.04 short of 0.45.
- A deeper turn raises yaw and lowers coverage, so a yaw-only probe could find a turn that passes yaw and still fails coverage.

**Probe of turns 45 and 50, recording coverage** (`pairs.py probe`).
- A turn lives if gate 0 keeps the render, its yaw is at least 30 and its coverage is at least 0.45. Age read and ArcFace are recorded beside them.
- If either turn lives, body pairs live at that turn. If neither does, body pairs come out of the fit and the fit is face-only.

**Expected to fail; the mechanism to record.**
- The snap-back looks like a head/torso discrepancy effect. The torso is drawn at 0.7 of the head's turn, so the gap is 0.3 of the turn: 12° at turn 40 works, 16.5° at turn 55 breaks. Turns 45 and 50 sit at 13.5° and 15°, inside the break zone.
- If both fail, the next test is the torso at the head's own angle. That will not help coverage.

**Calibration check narrowed to what the probe supports.** 25 < 40 < 55 cannot pass while 55 is bad. The check now reads "the first turn at least 10, then strictly rising" over whatever turns `CAL_TURNS` names per shot. The body turns are set once the probe is in.

**The face pairs run now, independent of the body question:** CH00 and CH01 face-34, and CH02's face calibration (`ROTN_PAIRS_SHOTS=face-34`). A calibration file keeps the shots it holds and updates only those calibrated. CH00's face pair is on unchanged face code and seed, so it should reproduce run 3's record exactly; it is read as a pair-level determinism check.

**CH02: her crop stays the live theory, and her calibration is its test. Her body framing stays as built.**
- Owner's reasoning: her face readings cannot be the torso gap, because there is no torso on a face shot.
- **Correction to the premise, not the conclusion:** the face-shot skeleton does draw a torso. Neck, shoulders, arms and hips are drawn, with only the legs dropped, at 0.7 of the head's turn. On CH02's face-34 her drawn shoulders sit inside the frame.
- But the same gap does not break CH00's face shot: at turn 55 (gap 16.5°) her face-34 reads 39.5°. So the gap alone does not explain CH02's face readings, and the conclusion stands.

**Age and coverage side readings, recorded (owner)** on the run 5 body renders as the turn grows:
- age 34, 30, 27; 27 is under the 28 target;
- coverage 0.64, 0.41, 0.26;
- gate 0 passed all three.

## Probe of body turns 45 and 50 (05:49:40 to 05:51:56, 8ba561b): turn 50 lives

CH00 body-34, seed 7040, full skeleton, her own placement. Locks unchanged, no stray writes. Data: `pairs/probe-CH00-body-34.json`. Its boxes are in canvas pixels; run 5's file holds master pixels.

**Turn 45** (torso 31.5°, gap 13.5°):
- yaw **28.7**, 1.3 short of the band;
- coverage **0.577**, passes;
- age read 30, ArcFace 0.597.
- Does not live (yaw).

**Turn 50** (torso 35.0°, gap 15.0°):
- yaw **33.9**, in the band;
- coverage **0.567**, passes;
- age read 32, ArcFace 0.618.
- **Lives. On the owner's rule, body pairs live at turn 50.**

**The predicted failure did not come.**
- The body curve at this seed: 17.0, 28.1, 28.7, 33.9 at turns 25, 40, 45, 50, then 2.7 at 55.
- The snap-back sits between turns 50 and 55, between gaps of 15° and 16.5°. That is still consistent with a head/torso gap effect, but with a threshold in that narrow window, and one seed cannot tell a threshold from a single bad draw at 55.
- **Coverage does not fall steadily with the turn:** 0.643, 0.405, 0.577, 0.567, 0.26. Turn 40 was a low draw, not a trend. Only turn 55 (the snapped-back render) is far under the bar.
- Age reads: 34, 30, 30, 32, 27. Only the snapped-back render is under 28.

**Wired in (pairs.py):**
- Body pairs start at turn 50, signed (−50 for CH03), instead of the calibration's turn for 37.5. That would be about 54.7 on these readings, at the edge where the head snapped back.
- No retry goes past 50 ("no retry, max turn").
- The body calibration is narrowed to turns 25, 40 and 50 (17.0 < 28.1 < 33.9 on these readings). It still sets the retry correction and the low-yaw control's turn.
- **Pair rows now need coverage of at least 0.45 to count as kept, on both shots, as a kept anchor does.** Coverage and age read are recorded on every pair row.
- The body re-calibration re-renders those three turns, so it also checks body reproducibility.

## Face pairs and CH02's calibration (05:52 to 06:05:34, 8ba561b, face-34 only)

**CH00 face calibration: 19.2, 32.0, 39.5,** the fourth identical reading.

**CH00 face-34 pair reproduces run 3 exactly:**
- offset +0.004, drop 0.073, gain 33.5;
- prompt shift −0.018;
- retry taken; pair row held.
- **The pair-level determinism check passes.**

**CH01 face-34 pair reproduces run 3 exactly:**
- offset −0.017, drop 0.049, gain 27.8;
- prompt shift +0.009;
- no retry (band edge); pair row held.

**CH02 face calibration, skeleton placed for a 0.22 face share (scale 0.721): 16.6, −0.4, 3.2 at turns 25/40/55. FAIL LOUD, non-monotonic.** No calibration-CH02.json, so her pairs cannot run.
- Her head turns at 25 (16.6, close to CH00's 19.2), then falls back to frontal by turn 40. That is earlier than CH00's body, which held to turn 50.
- **The test did not reach 0.22.** The model drew her face larger than the skeleton asked: a face box of 348 canvas px at turn 25 and 341 at turn 40, about 0.27 of the frame, against the 282 px (0.22) the skeleton drew. CH00's body renders show the same overshoot, about 1.24×. So the crop moved from 0.305 to about 0.27, not to 0.22.
- As tested (0.305 down to about 0.27), the smaller crop did not make her turn. Whether a true 0.22 would is untested.
- Torso gap at turn 40 is 12°, which CH00 survives on both shots. So the gap does not explain her failure either.
- **Side readings, lab only:**
  - age read 47, 40, 37;
  - under-20 probability 0.084, 0.152, 0.183, rising with the turn;
  - coverage 0.989, 0.991, 0.933;
  - ArcFace 0.628, 0.658, 0.562.
  - Gate 0 passed all three.

## Run 6 body pairs (06:06:03 to 06:17:31, 4ff9618): CH00 kept at turn 50, CH01 does not turn

**Body calibration on turns 25/40/50: 17.0, 28.1, 33.9. It passes and reproduces run 5 and the probe exactly.** Slope 0.681, used only for retry corrections and the low-yaw control.

**CH00 body-34 (turn 50):**
- yaw **33.9**, ArcFace 0.618 against live 0.593, coverage 0.567, age read 32; no retry needed.
- Frontal control: 0.3°, ArcFace 0.638, framed (height ratio 1.034).
- **Offset +0.045** (run 3: −0.051). Drop 0.020 at a gain of 33.6 (0.006 per 10°).
- No-skeleton shift +0.003.
- **Pair row kept.** The first pair kept in any run.

**CH01 body-34 (turn 50):**
- yaw **19.7**, ArcFace 0.579 against live 0.613, coverage 0.805, **age read 24**.
- The correction retry wanted turn 76.1, past the 1.5× cap and the turn-50 ceiling: no retry ("cap").
- Frontal control 1.9°, ArcFace 0.618, framed. **Offset +0.005** (run 3: −0.056). Drop 0.039 at a gain of 17.8.
- No-skeleton shift −0.039 (the same as run 3).
- **Skeleton-confounded (under 30°): out of the fit; pair row frontal.**
- At this seed CH01's body turns less than CH00's at the same skeleton turn. In run 3 she had reached 30.0 on the old skeleton with its torso cue (turn 51.0, ankles clamped).

**Offsets moved toward zero and past it: body −0.051 to +0.045 (CH00) and −0.056 to +0.005 (CH01); face +0.004 and −0.017, unchanged.** On the owner's test (near −0.05 means the body skeleton is still wrong), the body skeleton passes.
- Caveat, untested: every skeleton render draws the face larger than the live anchor, by 1.16× to 1.23× in face-box height (controls and re-posed alike, both shots). The head unit (box/0.75) runs large. On body shots, where faces are small, a larger face may lift ArcFace by itself. So part of CH00's +0.045 may be scale, not pose. CH03's body face (0.084 of the frame) is where this matters most.

**Interim re-specified fit (three pairs in the fit: CH00 face, CH01 face, CH00 body):**
- per-pair rate per 10°: 0.022, 0.018, 0.006;
- pooled through-origin rate 0.015;
- offsets +0.004, −0.017, +0.045.
- CH02 face (run 3) and CH01 body are skeleton-confounded and out.

**Age reads on CH01's lab renders are low across all kinds:**
- face-34: re-posed 25, control 25, **no-skeleton 26**;
- body-34: re-posed 24, control 25, no-skeleton 30.
- The no-skeleton render is the plain prompt at her seed, so the low read is hers, not the pose's. Gate 0 passed all of them.
- This bears on the 28 target for CH01's cast anchors and is flagged for her own age check. These renders are lab only and are not sent.

**Coverage on frontal controls is often under 0.45:** CH00 face 0.393, CH00 body 0.347. Controls are measurements, not anchors, and are never kept.

**Run stopped before CH02 (planned stop after CH01 body-34).** CH02 has no calibration (failed, non-monotonic), so her pairs cannot run. CH03 waits behind her in the order.

**Data:** `pairs/pairs-run6.jsonl` (four records), `pairs/pair_rows-run6.jsonl`, `pairs/calibration-run6.json` (CH00 face and body), `pairs/probe-CH00-body-34-run6.json`, `pairs/timing-run6.jsonl` (24 renders, 24.2 GPU minutes: probe 2, face calibration 3, face pairs 7, CH02 calibration 3, body calibration 3, body pairs 6). The cast file on the pod is byte-identical to `repose_rows.jsonl` (sha 1ba4743f…). Locks were unchanged and no stray writes were found after every phase.

## Owner rulings after run 6 (2026-12-12, about 06:25)

**Scale fix before any more pairs. Recorded as a method calibration, not a bug fix.**
- Skeleton renders drew the face 1.16× to 1.23× the size the skeleton asked, so the skeleton is scaled by 1/1.2 (`skeleton.SCALE`).
- The skeleton is drawn in head units, so scaling the head means scaling the unit: the whole figure shrinks about the head's placement, and proportions are unchanged.
- Calibrations record their scale, and a calibration made at another scale is refused (FAIL LOUD).
- `ROTN_SKELETON_SCALE` overrides the scale, for a test that must change one thing only.

**The validation test becomes the face box.**
- The control's face-box height is compared with the height the skeleton asked for (the live box, or the re-crop's drawn box), as shares of the same frame. It must be within 5% (`size_ratio`, `size_ok`).
- The offset cannot separate the skeleton's cost from a size gain, so it is no longer the pass test. An offset counts only where the control landed at size; otherwise it is marked `offset_provisional`.

**Offset provisional, rate not.** Control and turned render share the skeleton's scale, so size cancels in the rate. CH00 body's 0.006 per 10° stands; only the offsets of runs 3 to 6 are contaminated.

**CH00 body-34 recorded as provisional:**
- yaw 33.9, ArcFace 0.618 against live 0.593, coverage 0.567, age read 32;
- offset +0.045, **provisional**; drop 0.020 at a gain of 33.6;
- kept.

**CH02's crop theory is untested, not weakened.** Her render landed at 0.27 because of the scale. After the fix, a 0.22 skeleton should land at 0.22 with no compensation. Her calibration runs after the fix; her body framing stays as built.

**CH03 after the fix.** Her body face is the smallest in the batch (0.084 of the frame). If her control reads far under live, that is scale. Any deliberate scale-up is recorded as a parameter.

**Second seed at turn 55, one render** (CH00 body-34, seed 7041, at the old scale 1.0, so that only the seed changes from run 5's draw):
- if it fails again, the snap-back is a threshold and 50 is near the edge;
- if it passes, run 5's turn 55 was a bad draw.
- At the new scale, turn 50 itself is re-checked by the body calibration (yaw) and by every body pair (yaw and coverage).

**CH01's low age read is hers.** Her lab renders read 24–26 on face and 24–30 on body, including the no-skeleton control, so the low read survives with no pose. Flagged for her age check.

**Control coverage is not comparable to kept-render coverage.** Frontal controls read low coverage (0.39, 0.35) and are never kept.

**The probe, recorded as ordered:**
- turn 45: yaw 28.7, coverage 0.577, age read 30; fails on yaw;
- turn 50: yaw 33.9, coverage 0.567, age read 32, ArcFace 0.618; lives;
- curve 17.0, 28.1, 28.7, 33.9, 2.7 at turns 25, 40, 45, 50, 55;
- coverage is not monotonic; turn 40 was a low draw.

**The new scale needs a new reproducibility baseline:** face 19.2/32.0/39.5 was the baseline at scale 1.0. The first face calibration at 1/1.2 becomes the new one.

## Run 7 (06:25:56 to 06:45:19, 77ec68b): scale fix in, second seed at 55, CH02 fails at true size, CH03 pairs

**Second seed at turn 55** (CH00 body-34, seed 7041, old scale 1.0, only the seed changed):
- yaw **34.0**, coverage 0.745, ArcFace 0.553, **age read 26** (under 28).
- **It lives. On the owner's reading, run 5's turn 55 (2.7°) was a bad draw, not a threshold.**

**The scale fix lands.** CH00 calibration renders at 1/1.2:
- face 0.245, 0.240, 0.233 of the frame against live 0.236;
- body 0.153, 0.148, 0.141 against live 0.148;
- at scale 1.0 the face was 0.284.

**New reproducibility baseline (scale 1/1.2), CH00:**
- face-34: **19.2, 29.9, 44.4** at turns 25/40/55, passes;
- body-34: **15.7, 20.9, 24.8** at turns 25/40/50, passes the check.
- **At this scale, body turn 50 gives CH00 only 24.8°: under the band.** The smaller torso cue turns her head less. Turn 50 "lived" at scale 1.0; at 1/1.2 it does not, for CH00.

**CH02 at true size: her crop theory is tested, and fails at this seed.**
- Her face calibration renders landed at 0.238, 0.220, 0.206 of the frame: on target.
- She read **14.4, −1.4, 4.5** at turns 25/40/55, non-monotonic: FAIL LOUD again.
- Her head turns at 25 and falls back by 40, at 0.305 (run 3), at 0.27 (run 6) and at 0.22 (now). **The crop is not what stops her turning.**
- Side readings: age 41, 41, 42; under-20 probability 0.18 to 0.22; coverage 0.97 to 0.99; gate 0 passed all three.
- She has no calibration, so her two pairs did not run.

**CH03 face-34** (live 0.691, yaw −20.2, face share 0.260):
- **Negative path works:** mirrored turn −47.5 gave −45.7°, just past the band. The correction retry, turn −37.8, gave **−35.0°** at ArcFace 0.603, coverage 0.725, age 31.
- Frontal control 0.7°, ArcFace 0.606. **Size ratio 0.923: fails the 5% size test**, so offset **−0.085 is provisional**.
- No-skeleton 0.687 (shift −0.004).
- Drop **0.003** at a gain of 34.3 (0.001 per 10°). In the fit; pair row held.
- At this seed the turn costs her almost nothing beyond the control. Her whole loss against live is the control's (provisional) offset.

**CH03 body-34** (live 0.657, yaw +5.3, face share 0.084):
- Turn 50 gave **35.2°** at ArcFace 0.542. In band, under the bar, so it was eased to 41.7, which gave 38.5° at 0.568 (coverage 0.918, **age 24**). Her body turns at 50 where CH00's no longer does.
- Frontal control 3.8°, ArcFace 0.605. **Size ratio 0.987: passes.** So **offset −0.052 is valid**: at the right size her control reads under live, and **that is skeleton cost, not scale**. No scale-up parameter is needed.
- **No-skeleton 0.536: shift −0.121, prompt-confounded, out of the fit.** Drop 0.037 at a gain of 34.7. Pair row held.
- **Age reads on her body renders: re-posed 23 and 24, control 22, no-skeleton 24. All under 28, including the no-skeleton render**, so the low read is hers, as with CH01. Flagged for her age check. Face reads: 29, 31, 28, 27.

**Six of eight pairs recorded; CH02's two have no data.**
- Pair rows: 1 kept (CH00 body), 4 held, 1 frontal. The held-stop needs 6.
- In the fit: CH00 face, CH01 face, CH00 body, CH03 face.
- Rates per 10°: 0.022, 0.018, 0.006, 0.001. Pooled through-origin rate **0.011**; spread 24×.
- **Only one valid offset so far (CH03 body, −0.052)**, and it is out of the fit (prompt-confounded). The four in-fit offsets are provisional: three at scale 1.0, and CH03 face failed the size test.

**Data:** `pairs/pairs-run7.jsonl` (all six records), `pair_rows-run7.jsonl`, `calibration-run7.json` (CH00 at 1/1.2), `cal-renders-run7.json` (CH00 and CH02 calibration rows), `probe-CH00-body-34-s7041-x1.000-run7.json`, `fit-run7-ch03.json` (the run's own fit over CH03 only), `timing-run7.jsonl` (18 renders, 18.1 GPU minutes). The cast file is byte-identical (sha 1ba4743f…); locks unchanged and no stray writes after every phase.

## Owner rulings after run 7 (2026-12-12, about 06:50)

**The fit is not converging.**
- Per-pair rates per 10°: 0.022 (CH00 face), 0.018 (CH01 face), 0.006 (CH00 body), 0.001 (CH03 face). The spread is 24×.
- CH03 face's 0.001 comes from a 0.003 drop, inside the 0.006 noise band.
- Face pairs alone still spread 22×.
- **No single cast rate exists in this data.** Report per-pair rates and the range. If a cast number is needed it is **0.022, recorded as conservative**. The pooled 0.011 is not the rate.
- `fit.json` now carries `rate_range_per_10`, `cast_rate_conservative_per_10` (the largest per-pair rate) and `pooled_per_10_not_a_rate`. Each pair carries `drop_in_noise` (drop under 0.006). The old `rate_per_10` key is gone.

**Probe of CH00 body at turns 55 and 60, true scale, coverage on both.**
- At the new scale the slope is about 0.5° of yaw per degree of turn, so 60 is the likely band floor.
- **If 60 fails, body pairs are dead at true scale and the fit is face-only.**

**CH02: one second seed, 3 renders** (face-34 calibration at seed 7011, her own file `calibration-CH02-s7011.json`, which the pairs do not read). Crop is ruled out at three sizes; the seed is the only variable left, and turn 55 proved seed sensitivity. **She is out if it fails.**

**Re-runs: face first.**
- CH00 and CH01 face-34 at the standard turns, at the new scale, give valid offsets now.
- Body re-runs wait until the probe settles the target.
- Expect CH01 body to be skeleton-confounded again: 19.7° at turn 50 on the old scale means roughly turn 85 on the new, near profile.

**CH03's prompt is unstable, apart from pose.** Her no-skeleton render reads 0.121 under live. Flagged for her own check, like the age read (`handoff/open_questions.md`).

**Age is now a cast-level issue.** CH01 and CH03 both read under 28 with no pose. Logged in `handoff/open_questions.md` as a cast age issue, not per pair.

**The size test gets a floor for small faces.**
- Each pair records the asked height in pixels, the difference in pixels, the tolerance in pixels and the ratio.
- The tolerance is the larger of 5% of the asked height and **8 canvas pixels**. 8 px is 5% of 160 px, so the floor bites only below 160 px (CH03 body-34 asks for 129 px). It is a parameter, not a measurement.
- **Correction to the premise:** CH03's face-34 box is not small. Her live face box is 333 canvas pixels (0.260 of the frame), larger than CH00's 302. Her control came out 307 px, 26 px short. The 5% tolerance there is 16.6 px, so the floor does not change her result, and her face offset stays provisional. The floor matters for her body shot.

**CH03 body-34, recorded:**
- Turn 50 gave 35.2°: in band but under the bar. Eased to 41.7, it gave 38.5° at ArcFace 0.568, coverage 0.918.
- Control passed size (0.987); offset −0.052 is valid.
- No-skeleton 0.121 under live: prompt-confounded, out of the fit; pair row held.
- Age reads: 23 and 24 re-posed, 22 control, 24 no-skeleton.

**CH03 face-34, recorded:**
- Negative path works: −45.7° first, then the retry gave −35.0° at ArcFace 0.603, age 31.
- Control failed size (0.923); offset −0.085 is provisional.
- Drop 0.003 at a gain of 34.3; in the fit; pair row held.

## Run 8 (2026-12-12, 06:53–07:10; src 500e517, fit at b1f451d; skeleton scale 1/1.2)

Data: `pairs/pairs-run8.jsonl`, `pair_rows-run8.jsonl`, `fit-run8.json` (combined, render-free), `fit-run8-run-only.json` (the run's own fit, CH00 and CH01 face only), `carried-run8.jsonl`, `probe-CH00-body-34-s7040-x0.833-run8.json` (turns 55–70 merged), `calibration-CH02-s7011-fail-run8.json`, `timing-run8.jsonl`. Every phase: locks unchanged, STRAY none.

**CH00 body-34 probe, seed 7040, at true scale: every turn fails on yaw.**
- Turn 55: yaw 1.9, coverage 0.621, ArcFace 0.570, age 31.
- Turn 60: yaw 0.3, coverage 0.693, ArcFace 0.594, age 29.
- Turn 65 (pre-decided escalation): yaw −0.8, coverage 0.617, ArcFace 0.572, age 34.
- Turn 70: yaw 4.3, coverage 0.315, ArcFace 0.570, age 32. It fails coverage as well: the face box sits 25 px lower, so the frame shows less outfit.
- **CH00 body-34's calibration at the new scale is non-monotonic: 15.7, 20.9, 24.8, 1.9, 0.3, −0.8, 4.3 at turns 25 to 70.** Past turn 50 the head falls back to frontal. **CH00 body is out.** Body pairs stay for characters whose own calibration passes (`fit.json` `skipped_body`).
- The coverage expectation was backwards (owner). Coverage rose as the head went frontal. Coverage and yaw anti-correlate at the cliff, so coverage cannot guard it.
- The cliff is CH00's own: CH03 body-34 read 35.2° at turn 50 at the same scale.
- Observation, not a proposal: run 5 (scale 1.0, seed 7040) also fell to 2.7 at turn 55, while seed 7041 at turn 55 read 34.0 (run 7). The fall at this seed holds at both scales.
- Age reads at these deep turns (31, 29, 34, 32, against 27 in run 5) are noise per the owner's ruling. A single deep-turn age read is not reliable.

**CH02, second seed (7011), face-34, a method test: FAIL LOUD, non-monotonic, 14.9 / −2.9 / 0.6.** Three seeds, the same shape (16.6/−0.4/3.2, 14.4/−1.4/4.5, 14.9/−2.9/0.6). **CH02 is closed**; her age reads 41–42, so she would not have shipped whatever the seed gave. No fourth seed.

**CH00 face-34, re-run at true scale (target 37.5):**
- Turn 47.5 gave 38.5° at ArcFace 0.555. In band but under her bar, so it was eased to 44.0, which gave 36.5° at 0.538 (coverage 0.801, age 25).
- Control 0.647 at 2.1° (age 38); no-skeleton shift −0.018.
- **Offset +0.001. Drop 0.109 at gain 34.4, 0.032 per 10°. Held, 0.012 under the 0.55 floor.**
- **Size check: the control came out 17.4 px over the asked 302.5 px (ratio 1.058) against a 15.1 px tolerance. By the pre-registered rule this offset is provisional.** The owner called +0.001 the validation of the scale fix. The control is 0.8% over the line, and a larger control face usually reads higher, so the true offset may be a little below zero. Flagged to the owner.

**CH01 face-34, re-run at true scale:**
- Turn 47.5 gave 29.3° at ArcFace 0.567 (age 27), 0.7° under the band. The correction retry at turn 57.3 gave 35.2° at **0.484, under the 0.50 absolute stop** (coverage 0.866, age 24). Lab render only, held, never kept or sent.
- Control 0.568 at 1.1° (age 27); no-skeleton shift +0.009.
- **Offset −0.018, valid** (size 1.038: 7.5 px over the asked 196.4, inside 9.8). Unchanged from −0.017 at the old scale. **Drop 0.084 at gain 34.1, 0.025 per 10°.** Held.
- Her first try supports the 30° target: just under 30° she stayed over the floor.

**Combined fit, render-free (`pairs.py fit`, from pairs.jsonl and carried.jsonl):**
- New-scale per-pair rates per 10°: **CH00 face 0.032, CH01 face 0.025, CH03 face 0.001** (drop 0.003, inside the 0.006 noise band). The range is 0.001–0.032; without the noise pair, 0.025–0.032.
- Carried pairs (scale 1.0; spread only, biased low): CH00 face 0.022, CH01 face 0.018, CH00 body 0.006. CH01 body is skeleton-confounded and not in the fit.
- **The scale factor repeats across characters: CH00 face 0.032/0.022 = 1.45, CH01 face 0.025/0.018 = 1.40.** An observation for the owner, not applied to anything.
- **No cast rate is set** (`cast_rate_per_10: null`); the owner sets it from the new-scale pairs. Pooled new-scale 0.019 (not a rate; it includes the noise pair). Pooled with carried pairs 0.017, labelled a floor.
- Valid offsets at true scale: CH01 face −0.018, CH03 body −0.052. Provisional: CH00 face +0.001, CH03 face −0.085.
- Pair rows at true scale: 4 of 4 held (CH00 face, CH01 face, CH03 face, CH03 body). Held stop not reached.
- Body pairs skipped by the own-calibration rule: CH00 (non-monotonic), CH01 and CH02 (no own body calibration). CH03 body's run 7 record stands as recorded: it used CH00's calibration before the rule, and it is prompt-confounded and out of the fit.

**Cost.** Run 8: 15 renders, 14.9 GPU minutes (probe 4, CH02 calibration 3, face pairs 8; the fit renders nothing). Pod nojaetf4iio3my (RTX PRO 4500, 0.72 dollars an hour) has been up since 04:31:55, about 1.95 dollars at 07:14. No deletion is scheduled.

## Owner rulings after run 8 (2026-12-12, about 07:20)

**Recorded as ordered:**
- CH00 face-34 re-run: offset +0.001, **accepted as an upper bound**. The control came out 5.8% large and reads high, so the true offset is at or below +0.001, and the skeleton's cost is zero or better; the direction is safe. Drop 0.109 at gain 34.4, 0.032 per 10°. Held, 0.012 under the floor.
- CH01 face-34 re-run: offset −0.018, valid at size 1.038. Drop 0.084 at gain 34.1, 0.025 per 10°. Her first try read 29.3° at 0.567 (above the floor, under the band); her retry read 35.2° at 0.484 (under the 0.50 stop, lab only). Held.
- CH00 body is out (series above; coverage also fails at 70), skipped under the own-calibration rule. CH02 is closed: three seeds, a method test. The scale factors 1.45 and 1.40 are recorded and not applied.

**Cast rate 0.032 per 10°** (`pairs.py` `CAST_RATE_PER_10`; `fit.json` `cast_rate_per_10`):
- It rests on two points, 1.3× apart, and was chosen because it is permissive: it over-predicts the drop everywhere below the target (CH01 lost 0.001 at 29.3° against a predicted 0.094).
- Over-prediction lowers the bar and gives false keeps, which are cheaper than false holds that burn the 11-stop.
- **The model is linear and calibrated only at the target; below it, it over-predicts. The rate derives entirely from pairs that were held.**

**The data is a shelf, then a cliff.**
- CH01: 0.001 at 29.3°, then 0.084 at 35.2°.
- CH00: flat to 35.2° in run 3, then 0.109 at 34.4° in run 8.

**Run-to-run spread:** CH00 0.073 against 0.109 at about 34.5°, 0.036, three times her 0.012 margin. A single draw cannot resolve a pass.
- Note on the comparison: the two draws differ in skeleton scale (1.0 and 1/1.2) as well as in draw. After run 7 the same 0.036 was read as a scale effect (the 1.45 factor). At the same seed and scale, renders reproduce exactly: the face determinism pass, and the run 3 pairs reproduced in run 6. So this spread is scale plus draw, not a same-condition variance. The seed effect on body yaw (below) is a measured draw variance.

**Target 33, yaw cap 38, retry by re-draw** (`pairs.py`, c47a5d6; self-tests 16 of 16):
- Target 33, not 30: at 30 half the tries miss low and the retry overshoots onto the shelf.
- Cap 38: past it CH00 read 0.538 and CH01 0.484. The band is now 30–38.
- The retry is a re-draw at the same turn with a new seed (the live seed + 1000): a reseed, not a yaw effect. Both draws are recorded; the pair uses the best in-band draw and records the selection effect (its ArcFace minus the first draw's). Controls are rendered at the used draw's seed.

**The seed effect is the body finding.** Seed 7040 fails at turn 55 at both scales (2.7 and 1.9); seed 7041 read 34.0 there. That is 32° of yaw from the seed against a 3° retry step. A body calibration measures one seed draw, so a single-seed calibration is a coin flip and the own-calibration rule is a seed lottery. **Body calibration becomes two-seed and runs after the face ladder; no body pairs before it. Body is parked.**

**Age on skeleton renders is its own track; it blocks nothing today.**
- The skeleton is not age-neutral. CH00's frontal control read 38 against her live 31; turned, she read 25. The skeleton adds about 7 years at zero turn and the turn takes 13 off, against the 28 target, so every anchor would fail the 28 read on a skeleton render whatever its identity. The control is not a valid age reference.
- Until an age calibration exists, the 28-target age read on skeleton renders is recorded, not gated.
- **Gate 0 is unchanged.** Every render still passes its clearly-adult check, and an image that fails gate 0 is deleted, never sent. No age bar is lowered.

**Next: the face ladder** (target 33, cap 38, re-draw retry, both draws recorded, one control render per anchor). **Expect an early stop:** all four true-scale pairs were held, and if the ladder holds at that rate it stops at 11, which is the stop working.

## The face ladder: rulings, build and age calibration (2026-12-12, from about 07:25)

**Owner rulings:**
- **Kept anchors go to the lab, not live.** The bar is measured against live, so installing mid-run would move the reference. Age is ungated, so nothing goes live with an unchecked read. **Install as a set after approval and after the age calibration;** the kept set needs an age pass before install (kept anchors can read 25 and still be kept).
- **CH09 keeps 30–31; the conditional stands.** The re-draw removes the overshoot that made 30 a trap; she is marginal and the shelf is her danger. In this ladder she is skipped: her face-34 row is already in the cast file (held_skipped for her rebuild).
- **The 0.036 correction is accepted.** At the same seed and scale renders reproduce exactly, so the CH00 gap is scale plus draw; the genuine draw variance is the body yaw effect.
  - The re-draw assumes that a new seed varies identity, which is untested. The first three anchors test it (both draws always rendered). **A re-draw recovering under 0.005 means one draw, recorded** (`seed_test.json`).
- **The age gate reading is confirmed.** Gate 0 runs on every render; only the 28 read is recorded, not gated.
- **Scope is 32, not 29.** The pairs were measurement at 37.5 with held rows, not kept anchors at 33, so CH00, CH01 and CH03 still need ladder anchors. Only CH02 is out (CH28's face-34 already reads 37.8 and was never in scope).
- **The floor binds, not the rate.** The bar is max(0.55, control − 0.0032 × gain). At gain 33 the control term beats the floor only above control 0.656, and with offsets near zero the control is about live. **Anyone under 0.656 live is floor-bound, and the rate is irrelevant to them.**
- The age calibration is render-free, from the records, built alongside the runner (below).

**Built (all self-tests green):**
- `repose_check.py` (cec067d): rules `control` and `control_exception`. The bar is max(0.55 or 0.50, control − rate × gain), with gain from the control's yaw; the band is 30–38; kept needs coverage 0.45. `repose_check_selftest.py` checks the floor binding under control 0.656, the cap, coverage and the stop at 11.
- `ladder.py` with `ladder-run.sh` (85cc4c6). It runs 32 face-34 anchors:
  - target 33 (CH00's face calibration, signed with the live yaw);
  - a re-draw at the same turn with the seed + 1000 when the first draw misses the band, reads under the predicted bar, or is emptied by gate 0;
  - the best in-band draw is used, both draws are recorded, and the selection effect beside them;
  - one control at the used draw's seed, framed to it (frontal, then low-yaw);
  - each row goes to the cast held-count file, with `repose_check.py` after every anchor, stopping at 11;
  - an anchor whose row is already in the cast file is skipped, so a rerun resumes;
  - lab only (`work/NN/lab/ladder`); every row carries `installed: false` and its age read with `age_flag` under 28.
  - The wrapper hashes every character's lock before and after and scans for stray writes.
  - `ladder_selftest.py` covers three modes: normal, the held stop at 11, and resume.

**Age calibration from the records** (`agecal.py`, `pairs/agecal.json`; 11 distinct pairs, runs 3–8; nothing gates):
- The prompt alone (no-skeleton minus live): **+5.0 years** on average, range +1 to +12.
- The skeleton at zero turn against the same prompt (control minus no-skeleton): **−2.0**, range −13 to +8.
- Control minus live (the comparison in the ruling, which mixes the prompt with the skeleton): **+3.0**, range −1 to +11.
- The turn (draw minus control, draws that turned): **−2.7 years** on average, range −13 to +8. Through the origin that is −0.85 years per 10° of gain.
- The same pair's two draws differ by **4.4 years** on average, up to 14 (CH00 face-34 in run 3: 27 at 39.0°, 41 at 35.2°).
- **Correction to the premise:**
  - CH00 face-34's live anchor reads 34 (`anchor_scores.json`), not 31. Her same-prompt no-skeleton render reads 46 and her control 38 (run 8) or 33 (run 3). So against the same prompt the skeleton took 8 to 13 years *off* at zero turn. The "+7" is the prompt's +12 net of the skeleton's −8.
  - The turn's −13 is hers (both run 8 draws). CH03 reads 1 to 3 years *older* turned (29 and 31 against a 28 control); CH01 moves 0 to −3.
  - The data do not support "every anchor fails age on a skeleton render whatever its identity": CH03 face-34 reads 29 and 31 turned.
  - What they do show is a draw noise of several years and a character-specific turn effect, so a single read cannot be corrected to better than a few years. The ruling (recorded, not gated) stands; this is the evidence for the age track.

**Owner, after the age calibration (2026-12-12, about 07:35):**
- **The age ruling is corrected.** The prompt is the ager, not the skeleton. CH00 live 34 against her no-skeleton render 46 with the same prompt: 12 years from the wording. The skeleton takes 8 to 13 back off at zero turn. "Every anchor fails age on a skeleton render" is wrong.
- **Prompt aging is a live track, an open question above the ladder.** +5 on average, +12 on CH00, carried by every live anchor already; it moves the bar's reference.
- The turn's age cost is character-specific (CH00 −13, CH03 +1 to +3, CH01 0 to −3), not a cast constant.
- Draw variance of 4.4 years on average, 14 at most: single reads cannot be corrected to better than a few years. Recorded-not-gated is confirmed. **The age pass before install needs several draws per kept anchor.**
- **The seed test gets a second purpose:** whether the seed moves age as well as identity. If identity is stable and age is not, two draws are kept for age after the identity re-draw is dropped. `ladder.py` now records both draws' age reads in `seed_test.json`, for later runs. The running ladder (3379b16) predates that change, so its seed test's age reads come from `ladder.jsonl`.
- **CH14 and CH27 at 0.50 (owner: floor-bound at the stop, the tightest anchors). Correction, from their live ArcFace on the pod, assuming each control reads near its live anchor:**
  - CH14, live 0.566: floor-bound at 0.50, with 0.066 of room.
  - CH27, live 0.650: not floor-bound. At gain 33 her control term beats 0.50 above about 0.606, so her bar is near 0.544 and the rate binds.
  - The tightest anchors are under the 0.55 floor rule: CH07 (live 0.554, 0.004 of room), CH33 (0.574, 0.024), CH08 (0.576, 0.026), CH01 (0.586, 0.036), CH22 (0.589, 0.039).
  - Of the 31 ladder anchors run, 17 are rate-bound if the control is near live (16 above 0.656, plus CH27 under the exception rule's 0.606); the other 14 are floor-bound.
- **Delete permission.** The block on deleting the pod came from auto mode's action check, not from a permission rule. Allow rules in a repository's `.claude/settings.json` are read only by single-repository sessions, and this session has three repositories, so it cannot be fixed from inside the session. When a delete is needed, it is made the last call of a turn, where the owner can approve it.
- First ladder anchor: **CH00 face-34 kept**. Yaw 33.5, ArcFace 0.593 against bar 0.55 (control 0.641 at 2.8°), age 33. The re-draw was the one used: a selection effect of +0.038, far over the 0.005 threshold.

## The ladder stopped after three anchors (2026-12-12, 07:29:47 to 07:40:31, src 3379b16)

The owner ordered a stop after CH03, before CH07. It stopped at 07:40:31, during CH04's first draw (one render lost; a resume redoes CH04). Locks: 68 files, inode, links, size, mtime and sha unchanged. Written outside the lab: only the run's own log, /workspace/rotn/ladder-run.log. Data: `agecheck/run2/ladder/` (ladder-run1.jsonl, rows-after-run1.jsonl, timing-run1.jsonl, ladder-run1.log, annotations.jsonl).

Results, all at turn 42.2 (CH00's calibration for 33°), draws at the live seed and + 1000:
- **CH00: kept, thin.** Yaw 36.1 then 33.5; ArcFace 0.555 then 0.593; age 25 then 33. Control 0.641 at 2.8°; bar 0.55 (0.641 minus 0.0032 × 30.7 is 0.543, the floor binds). 0.043 of room, on the better of two by 0.038. In the lab; the install pass judges it on the mean, and it may well fall.
- **CH01: frontal-untested-identity.** Yaw 27.3 then 26.1; ArcFace 0.553 then 0.490; age 26 then 24 (flagged under 28, recorded not gated; gate 0 passed). Lab only. She is 0.036 tight and never reached the identity test, so her tightness is unmeasured. Closed frontal.
- **CH03: held on aim.** Yaw −39.4 then −39.2, both over the 38 cap; ArcFace 0.594 then 0.521; age 29 then 26. Draw 1 read over its bar (0.55). The row shows draw 2's 0.521 because with no draw in band the last is used. Held count 3 of 10.

Seed test (complete): recovery 0.038, −0.063, −0.073; age moves +8, −2, −3 years between draws. The seed moves identity and age on all three, so two draws stay (and three for the tight four).

**The yaw diagnostic, applied to the three done anchors** (new-scale pairs from runs 7 and 8, same skeleton scale):
- CH01: the pair turned to 47.5 (yaw 29.3) and 57.3 (35.2), 0.60° of yaw per degree of turn. At the ladder's 42.2 that line gives 26.1; the ladder read 26.7 on average (+0.6).
- CH03: the pair turned to −37.8 (−35.0) and −47.5 (−45.7), 1.10° per degree. At 42.2 the line gives 39.9; the ladder read 39.3 (−0.6).
- CH00: the run 8 pair turned to 44.0 (36.5) and 47.5 (38.5). At 42.2 the line gives 35.5; the ladder read 34.8 (−0.7).
- So **the ladder is not under-turning against the measurement**. CH01's pair yaws were higher because the pair turned further: the pairs aimed at 37.5 then, and her retry went to 57.3.
- **The aim is character-specific.** The yaw a turn gives varies by character, from 0.60 to 1.10° per degree in these three. CH00's calibration puts CH01 about 6° short of 33 (frontal) and CH03 about 6° over (over the cap, held). From the pair lines, 33° needs about 53.6 for CH01 and 36.0 for CH03.
- CH00's own two draws at one turn differ by 2.6°, so the seed moves yaw too.
- The 0.032 rate is not in question from this. It is fitted per pair on yaw gain, at whatever yaw the pose reached.
- **Not restarted.** Re-run as it stands, every anchor that responds like CH03 lands over the cap and is held on aim, not identity, and uses up the allowance. Re-aiming the second draw (for example turn × 33 / |yaw of draw 1|, which gives 52.2 for CH01 and 35.4 for CH03, both in band on the pair lines) changes the ruling that the retry is a re-draw at the same turn. The owner decides.
- The pod is idle meanwhile, at 0.72 dollars an hour.

Restart code is ready (`ladder.py`, self-test modes normal, heldstop, resume, third and diagstop all pass; repose_check accepts a held row whose mean clears only when it is draw_unstable): third draw for CH07, CH08, CH22 and CH33; the yaw diagnostic with exit 10; the stop at 8 held (exit 9); CH07 flagged as a predicted hold.

**Delete permission, option 1 (owner, 07:40).** `.claude/settings.json` in rotn-assets now allows `mcp__runpod__delete-pod` and `mcp__runpod__exec-pod`. It is inert here, because this session has three repositories. It has not been tested against auto mode's action check: verify it in a future session with rotn-assets alone; do not assume it. Option 2 stays for this session: a delete is the last call of a turn, and the owner approves it on screen. The rule allows deleting any pod; that pods are touched only when this conversation created them stays a standing order the setting does not enforce.

Cost: the ladder ran 10.7 minutes, 9 renders at about 59 s each (8.9 GPU minutes, about 0.11 dollars). The pod has been up since 04:31:55, about 3.2 hours, about 2.35 dollars at 07:45.

## Re-aim adopted; the ladder restarts from CH04 (2026-12-12, 07:54, a9bfada)

- The owner adopted the re-aim with six guards (see the plan, step 5). **Superseded:** "the retry is a reseed, not a yaw effect".
- Under the new rule, a draw out of band after the correction is held, so an anchor under 30 now uses a hold where it used to log frontal for free. CH01's frontal row stands as written before the ruling.
- The yaw diagnostic is inert: no new-scale pair remains for any anchor still to run.
- CH03 is accepted as held on the turn, not on likeness: 3 of 10 used.
- The seed test is accepted: identity moved 0.038, −0.063 and −0.073; age moved +8, −2 and −3 years. Two draws stay, three for the four tight anchors.
- Deployed: ladder.py and repose_check.py, by hash (sha256 prefixes a1a3d36c and e0b0fe49). The 3379b16 copies are kept as pairs/*.3379b16. The cast file reads 3 of 10 held under the new repose_check.
- Self-test modes: normal, heldstop, resume, third, diagstop and reaim. The reaim mode covers a re-aim to 33, the bump under 15, the clamp at 60, an overshoot held over the cap, and the tight anchors' third draw from the nearest draw.

## Ladder from CH04 (07:54 on a9bfada; from 08:02:51 on 615a77a)

- **CH04: held, hold:frontal** (typed from its yaw; written before the typing). Live yaw −9.4.
  - Draw 1 at −42.2: yaw −14.5, under 15, so the +10 bump applied. ArcFace 0.622, age 43.
  - Draw 2 at −52.2: yaw −8.1, ArcFace 0.578, age 52. The extra turn gave less yaw.
  - The control read 0.580 at −1.4; bar 0.55. The draw nearest the band (draw 1) is the one recorded.
- **CH05: kept** on one draw. Yaw 37.3 at turn 42.2, ArcFace 0.617 against bar 0.55 (control 0.636 at 0.5°), coverage 0.94, age 31.
- **CH06: held, hold:identity** (typed from its yaw).
  - Draw 1: yaw 35.8, ArcFace 0.521, under its predicted bar, so draw 2 was a plain reseed at the same turn.
  - Draw 2: yaw 30.4, ArcFace 0.447. Ages 34 and 32.
  - Control 0.622 at 1.1°; bar 0.55.
- **The swap.** The typed-hold code was installed between anchors. The run stopped at 08:02:22, after CH06's row; nothing was lost. Hashes matched the repo (ladder.py b55814e4, repose_check.py a69fcfbf). The a9bfada copies are kept as pairs/*.a9bfada.
  - The 07:54 phase's locks are unchanged (68 files). Written outside the lab: only the run's own log, ladder-run2.log.
  - The run restarted at 08:02:51; CH07 is the first anchor on the new code.
- **Held: 5 of 10.** hold:skipped 2 (CH09), hold:cap 1 (CH03), hold:frontal 1 (CH04), hold:identity 1 (CH06).
- **Tripwire: 1 hold:frontal** in the first five from CH04 (CH04, CH05 and CH06 done).
- **CH07: held, hold:identity, as predicted** (the first anchor on 615a77a).
  - Three draws at −42.2, all in band: yaw −32.2, −30.8, −34.9; ArcFace 0.429, 0.434, 0.435; ages 27 (flagged), 28 and 32.
  - Mean 0.433 against bar 0.55. Third-draw swing 0.004, so stable.
  - The control itself read 0.514 at −3.8°, under the floor, so the hold is the lock, not the pose.
- **CH08: held, hold:identity.**
  - Draws at 42.2: yaw 33.2 (0.445, age 31), 25.1 (0.503, age 40, out of band, logged and not averaged), 30.3 (0.464, age 30).
  - Draw 3 was aimed at draw 1's turn, draw 1 being in band.
  - Mean of the in-band draws 0.455 against bar 0.55; swing 0.019. Control 0.606 at −8.9°.
  - This matches her recorded problem: most of her renders read under 0.50.
- **Held: 7 of 10.** hold:skipped 2, hold:cap 1, hold:frontal 1, hold:identity 3.
- **Tripwire window closed** (CH04 to CH08): 1 hold:frontal. Not fired.
- The cast file's first two rows (CH09's) still hash 1ba4743f, the same as the repo's repose_rows.jsonl. The ladder appends its rows after them by design.
- **CH10: held, hold:cap. The 8th hold; the run stopped itself (exit 9) at 08:14:52.**
  - Draw 1 at −42.2: yaw +3.3, under 15, so the +10 bump applied. ArcFace 0.539, age 29.
  - Draw 2 at −52.2: yaw −50.2, over the 38 cap; ArcFace 0.517, age 30. Held over_cap_after_reaim, no second correction.
  - The control needed one framing retry (height ratio 1.052, then 0.974): 0.573 at 1.6°. Bar 0.55 (floor; the rate term is 0.417 at gain 48.6).
  - Both draws also read under the bar, so in band she would likely have held on likeness too.
  - Response: 10° more turn moved her yaw by 53°. The proportional rule could not have helped from a near-frontal draw 1; the bump is the right rule, and it overshot.
- **Held: 8 of 10. The ladder stopped to report and wait.** By type: hold:skipped 2 (CH09 twice), hold:cap 2 (CH03, CH10), hold:frontal 1 (CH04), hold:identity 3 (CH06, CH07, CH08).
  - Kept: CH00 (thin) and CH05. CH01 frontal and free.
  - Locks unchanged (68 files: inode, links, size, mtime, sha). Stray writes: none.
  - The cast file's first two rows still hash 1ba4743f.
  - Data: ladder/ladder-run3.jsonl, rows-after-run3.jsonl, timing-run3.jsonl (all three runs, 30 renders, 29.3 GPU minutes), ladder-run3.log.
- **Owner's cause split of the 8** (08:30): pose-side 3 (CH03 cap, CH04 frontal, CH10 cap); lock-side 2 (CH07, CH08); gate-side 2 (CH09 twice, skipped); likeness-genuine 1 (CH06, 35.8 at 0.521).
  - One number against it: CH08's control read 0.606, 0.056 above the floor, not at or under it. Only CH07's (0.514) is under. CH08 lost 0.15 to the pose; that she is lock-side rests on her record (most of her renders under 0.50), not on the control.

## After the 8-stop: owner's read, corrections, lead's decisions (2026-12-12, about 08:40)

**Owner's read and recommendation.** Stop, do not grind. Do not restart as configured. Per-character turn calibration for the pose-side three; CH06, CH07 and CH08 out of the ladder to lock work; CH09's rebuild unchanged; guard 3 needs a smaller step or a two-step search; the 11-of-63 rule is met by projection, so the rebuild is the branch.

**Corrections, once each:**
- CH03 never ran the re-aim. Run 1 (3379b16) drew both at −42.2 (seeds 7010, 8010): −39.4 and −39.2. That is a 0.93 response, linear, 1.4° over the cap: not a cliff. A proportional re-aim sends her to 35.3.
- CH04 is not shown to under-follow monotonically. Draw 2 changed turn and seed together (7011 at −42.2 gave −14.5; 8011 at −52.2 gave −8.1). Seed alone at a fixed turn moved yaw 4.1 (CH07), 5.4 (CH06) and 8.1 (CH08); her 6.4 is inside that. Her slope is unmeasured.
- CH10's 53.5° is 6.6 times the largest seed swing: a real step.
- The 4.6 is all holds: 8 of 11 anchors projects to 45.8 of 63, against 10. The pose share alone projects to 17 (1.7 times).
- Without the predicted-tight (CH07, CH08) and CH09, 4 of 7 held, which projects to 36 of 63. Three of those four are pose-side. The rule is met mostly by pose, which a rebuild does not fix.

**Decisions:**
- Rebuild scope: GO for CH06, CH07 and CH08 (lock work); CH09 unchanged. NO-GO for a cast-wide rebuild on this projection.
- Turn calibration: CH04 and CH10 now. Two seeds (7010, 8010) at three turns each: CH04 at 42.2, 52.2 and 60; CH10 at 44.7, 47.2 and 49.7. 12 renders, about 12 GPU minutes, about 0.15 dollars.
- CH03 re-enters on the existing re-aim, with no sweep.
- Guard 3: the fixed +10 goes. Draw 2 interpolates between the two calibrated turns that bracket 33.
  - If no turn at either seed lands in 30 to 38, she is typed bistable and goes to a pose-control route (a three-quarter reference), not more turning.
- Proposed, not decided: the same sweep as a standing step before every remaining anchor's draw 1. About 6 renders per character, about 0.07 dollars.
- Pod: idles (0.72 dollars an hour). The sweep needs it within the hour; recreating it costs a boot and risks GPU availability. It comes down if the build runs past 10:00.
- Ladder: stays stopped until the sweep has run.

## Sweep tool and guard-3 replacement (2026-12-12, 08:24 to 08:31; 223fc61; no renders)

- `turnsweep.py`: one face-34 render per (seed, turn), gate 0 on each (anchors.py deletes a failing image; its row says fail, no yaw, and it never enters a bracket). It writes a render row each (seed, turn, yaw, ArcFace, age, coverage, gate) and a summary row per character (bracket per seed, chosen seed, turn at 33, or bistable) to `ladder/sweep.jsonl`.
- Bracket: the two adjacent turns at one seed whose yaws straddle 33, with yaw read in the turn's own direction (a wrong-way yaw counts as negative, as CH10's +3.3 at −42.2). Linear interpolation. Both seeds bracket: the live seed's, logged. One: that one, logged. Neither: bistable, pose-control route, no more turns. Clamp 60, floor 20.
- `ladder.py`: the +10 bump is gone. A swept character's draw 2 aims at the summary's turn, at its own seed (live + 1000); the control stays at the used draw's seed (guard 4). A sweep with no bracket: no draw 2, held hold:bistable. Guard 8 unchanged, and it does not consult the sweep.
- **Branch taken:** an unswept anchor whose draw 1 reads under 15 is held bistable (bistable_under_15_no_sweep), with no draw 2. Nothing is left to bracket, and the sweep-before-draw-1 is proposed, not decided. hold:bistable is a new type; it counts toward the 8.
- **Seeds:** the sweep uses the ladder's own two seeds, the live seed and +1000. That is 7010/8010 for CH10 and 7011/8011 for CH04 (her live seed is 7011). Her 42.2@7011 and 52.2@8011 renders repeat run 3's draws, so they double as a reproduction check.
- Self-test: 10 sweep modes pass, the 7 ladder modes pass (reaim and tripwire updated for the bump's removal), and repose_check passes.
- Locks: 68 unchanged since 08:14:52. Stray: only ladder-run3.log, the run's own log.
- **Before the restart:** CH03, CH04 and CH10's rows are in the cast file, so the ladder would skip them. The 8 held would stop it at once (exit 9). Branch to build: a re-entered anchor's new row supersedes its old one in the count, which brings the held count to 5 before re-entry. Not built yet.

## Sweep run 1 and the hold-count deploy (2026-12-12, 08:36:34 to 09:01:28)

Sweep (sweep0836, turnsweep.py at 223fc61): 18 renders, all passed gate 0, 19.3 GPU minutes. Exit 0. Locks: 68 unchanged. Stray: none.
- **CH03: bracket at 8010, turn −34.3.**
  - 7010: 30 → 33.1, 36 → 33.4, 42.2 → 39.5. No straddle; every point is past 33.
  - 8010: 30 → 29.8, 36 → 34.3, 42.2 → 39.2. Bracket 30–36, giving 34.27. Chosen on bracket_at_second_seed_only.
  - Ages at 8010: 25, 26, 25 (flagged, not gated). Likeness 0.593, 0.591, 0.523.
- **CH04: bistable.** Seed 7011: 42.2 → 14.3, 52.2 → 10.9, 60 → 9.1, so more turn gives less yaw, monotonic now that it is measured. Seed 8011: 14.7, 8.1, 10.4. Nothing reaches 30. Pose-control route.
- **CH10: bistable.** Seed 7010: 44.7 → 43.8, 47.2 → 42.4, 49.7 → 41.5. Seed 8010: 46.3, 47.9, 49.0. Every point is past the cap.
  - Her run-3 draw at 42.18 / 7010 read +3.3, so the step lies between 42.18 and 44.7. That draw is not a sweep point, so the rule does not see it. Rule unchanged.
- **Reproduction checks.** The sweep renders 42.2 and 52.2 exactly; the ladder rendered 42.182 and 52.182. Each repeat is therefore 0.018° off, and none is exact.
  - CH04 7011@42.2 vs run-3 draw 1: yaw −14.3 vs −14.5, likeness 0.607 vs 0.622, age 41 vs 43, coverage 0.972 vs 0.976.
  - CH04 8011@52.2 vs draw 2: yaw −8.1 vs −8.1, likeness 0.570 vs 0.578, age 52 vs 52, coverage 0.979 vs 0.978.
  - CH03 7010@42.2 vs run 1: −39.5 vs −39.4, likeness 0.579 vs 0.594, age 29 vs 29.
  - CH03 8010@42.2 vs run 1: −39.2 vs −39.2, likeness 0.523 vs 0.521, age 25 vs 26.
  - Spread across the four: yaw within 0.2, likeness within 0.015, age within 2.

Deploy (10a3bcb: ladder.py 90577a90, repose_check.py 1b33786a, turnsweep.py cc1c10f9; hashes match the repo; 615a77a copies kept as pairs/*.615a77a), 09:01:09 to 09:01:28.
- Locks: 68 unchanged. Stray: only the deploy's own log. CH09: 1ba4743f.
- Hold count, real file: 8.
- With CH03, CH04 and CH10 replaced by synthetic kept rows (a /tmp copy, validation only): 5. Each replacement is logged per anchor.
- **Projection for the restart.** CH04 and CH10 are bistable, so their re-entries hold again (hold:bistable). CH03 runs first.
  - If CH03 holds, the count stays at 8 and the ladder stops after her (exit 9).
  - If she is kept, the count reads 7 after the three, leaving one hold before the 8-stop from CH11 on.

## Ladder run 4: CH03 re-entry, CH04 and CH10 routed out (2026-12-12, 09:11:02 to 09:16:15; ladder0910, 61d2fd3)

- Start: held count 8. CH04's row 6 (hold:frontal) and CH10's row 11 (hold:cap) were retyped hold:bistable on their sweep summaries. Each new row names the old one and carries the route "pose control (three-quarter reference), no more turns". Neither was re-rendered, and the count stayed 8.
- **CH03: kept.** She replaces row 5 (held) in the count.
  - Draw 1: seed 7010, turn −42.2, aimed by calibration. Yaw −39.4, likeness 0.594, age 29, coverage 0.79. Out of band; it repeats run 1's −39.4.
  - Draw 2: seed 8010, turn −34.3, aimed at the sweep's interpolated turn (bracket_at_second_seed_only). Yaw −30.5, likeness 0.561, age 26, coverage 0.745. In band.
  - Control (frontal, seed 8010): yaw 2.3, likeness 0.648, age 33, framed, height ratio 1.02.
  - Bar: 0.648 − 0.0032 × 28.2 = 0.558. Likeness 0.561 clears it by 0.003. Judged best of two on draw 2 (selection effect −0.033).
  - Age flag set: 26 is under the target. Gate 0 passed. The sweep aimed this turn at 33; it read 30.5, 2.5 short and inside the band.
- **CH11: held, hold:bistable** (bistable_under_15_no_sweep). Draw 1: seed 7010, turn −42.2, yaw −6.8, likeness 0.551, age 29, coverage 0.919. She is unswept and her along-yaw is under 15, so there is no draw 2. Control: yaw 3.9, likeness 0.589, age 30. Bar 0.58.
- Count: 7 after CH03, 8 after CH11. **8-stop, exit 9.** By type: skipped 2 (CH09, CH09), bistable 3 (CH04, CH10, CH11), identity 3 (CH06, CH07, CH08).
- Tripwire window: two of five rendered (CH03 kept, CH11 bistable). No frontal holds.
- Gate 0: 5 renders, none failed, nothing deleted. About 5 GPU minutes (59 s each).
- Locks: 68 unchanged. Stray: none. CH09's two rows: 1ba4743f.
- Data: ladder-run4.jsonl, rows-after-run4.jsonl, timing-after-run4.jsonl, ladder-run4.log.

## After run 4: record notes and the probe (2026-12-12, 09:2x to 09:4x)

- **CH03's bar stays 0.558.** The rule takes gain from the used draw's read yaw, not the aim: |−30.5| − |2.3| = 28.2, so the bar is 0.648 − 0.0032 × 28.2 = 0.558 (repose_check.py recomputes it and passes). The 0.550 figure takes gain to the 33 aim (30.7, so 0.548, and the floor binds). Either way she is kept: by 0.003 on the rule, 0.011 on the aim. The row is unchanged.
- **CH03's coverage: 0.745** (draw 2), on the row as covered 0.745 and coverage_ok true. Kept needs at least 0.45.
- **The 8010 bracket fell 2.5 short.** It interpolated 30 → 29.8 and 36 → 34.3 at 34.27 for 33. The draw read 30.5, so the bracket is not linear either; the yaw dips between the swept points. The proportional re-aim assumes a line through the origin, and the bracket assumes a line between two points. Neither holds exactly, and the one-step correction bounded the error inside the band, which is guard 3's job. No change to the rule.
- **CH11** is typed bistable on one unswept draw: 6.8 at 42.2, under CH04's 14.3, the same more-turn-less-yaw shape. Defensible but single-point. She stays held. The probe would have settled it.

The probe (owner's order; adopted from CH12):
- Two renders at the live seed, at the calibration turn (42.18) and 60. If the yaw at 60, read in the turn's direction, is under 30, she is bistable: pose-control route, no ladder draw and no control. The row is held, hold:bistable, bistable_probe_under_30_at_60, no_draw.
- If she turns, a full sweep of three turns runs at the other seed (live + 1000, the draw-2 seed), and draw 2 is aimed at the bracket there. Draw 1 is skipped. Cost: 2 renders to save a draw and a wrong type.
- **Branches taken (logged):**
  - The full sweep is three turns 6° apart, centred on the probe's estimate of the turn for 33. Under 33 at 42.18, the estimate is the line through the two probe points; at or over 33, it is proportional from 42.18. It is kept within 20 to 60.
  - The draw-2 seed's bracket is preferred. The probe seed's is the fallback; if neither brackets, she is bistable (bistable_no_bracket) with no draw.
  - If the probe at 60 is turned down by gate 0 or reads no yaw, she is not typed on no read; the full sweep runs.
  - If draw 2 is turned down by gate 0 or unread, a reseed runs at the same turn (seed + 2000).
  - The mean-of-three anchors (CH22, CH33) draw three at the bracket turn, so the mean stands.
  - The hold stop moves from 8 to 10, so the run reports before the 11th hold (the rebuild trigger).
  - The tripwire window is three anchors (CH12, CH13, CH14).
  - ROTN_LADDER_UNTIL gives a planned stop (exit 8) before any anchor that would start at or after the given pod-clock time.
- A no-draw bistable row passes repose_check.py on its own branch: hold:bistable, the probe's reads, the route, and no bar.
- Self-test: the ladder's 8 old modes pass unchanged (probe off, window of 5, stop at 8). The new modes also pass:
  - probe: 21 anchors probed; CH12 and CH16 bistable with no draw; CH13, CH14, CH15 and CH17 kept; CH22 and CH33 three at the bracket.
  - resume12: the real cast file after run 4, starting at CH12; two probe holds give 10 held and exit 9.
  The 10 sweep modes and the deadline stop also pass.

## Ladder run 5: the probe, CH12 and CH13 bistable, the 10-hold stop (2026-12-12, 09:38:26 to 09:44:47; ladder0938, 570c48b)

- Start: 8 held. CH00 to CH11 skipped (rows in the cast file), CH12 on the probe. ROTN_LADDER_UNTIL=10:00. The 10:30 relaunch the owner ordered (if CH12 to CH14 were free of frontal holds) never came up.
- **CH12: held, hold:bistable, bistable_probe_under_30_at_60.** Seed 7010, live yaw −6.8. 2 renders, no draw, no control.
  - −42.18 read +2.4, which is 2.4 the wrong way. Likeness 0.729, age 28.
  - −60 read −6.4 (6.4 in the turn's direction). Likeness 0.654, age 42.
  - Sub-shape: **sign reversal.** She turns backwards at the nearer point; CH04 and CH11 only stay flat.
  - **Age climb:** +14 years over 17.8°, about 7.9 years per 10° against the calibration's 0.85 (about nine times). That is the second reason for pose control. Both notes are on her row (pose_notes).
- **CH13: held, hold:bistable, bistable_probe_under_30_at_60.** Seed 7010. 2 renders, no draw, no control.
  - −42.18 read −28.5 (in direction, 1.5 under the band floor). Likeness 0.615, age 27, coverage 0.999.
  - −60 read −21.1. Likeness 0.574, age 28.
  - Sub-shape: **turn-back.** Past 42.18, more turn gives less yaw. Age is flat.
  - The rate at the probe turn is 0.676° per degree, so a linear 33 would need about 48.8. The 60 point shows the line does not hold. No sweep ran. Notes are on her row.
- Count: 9 after CH12, 10 after CH13. **10-hold stop, exit 9.** By type: skipped 2 (CH09, CH09), bistable 5 (CH04, CH10, CH11, CH12, CH13), identity 3 (CH06, CH07, CH08). One more hold is the 11th, which triggers a rebuild.
- Tripwire: CH12 and CH13 bistable, no frontal hold; CH14 did not run. The window is unresolved.
- Probe-seed fallback: not used (no sweep ran).
- Timing: CH12's first probe render took 170.2 s, then 62.0, 60.0 and 59.4. Cold start versus contention is still open: the first render of a new process would settle it.
- Gate 0: 4 renders, none failed, nothing deleted.
- Locks: 68 unchanged at 09:44:47. Stray: none. CH09's two rows: 1ba4743f.
- The pose_notes were added to rows 16 and 17 after the run stopped, with no writer running. Rows 1 to 15 are byte-identical, and repose_check.py passes at 10 held.
- Cost: 4 renders, about 0.05 dollars.
- Data: ladder-run5.jsonl, rows-after-run5.jsonl (with the notes), sweep-after-run5.jsonl, timing-after-run5.jsonl, ladder-run5.log (onnxruntime CUDA-provider noise filtered).

## After run 5: sub-shapes, a probe limit, pod down (2026-12-12, 09:5x)

- **Bistable sub-shapes** (the type is hold:bistable for all five; the mechanism differs):
  - Flat: CH04 and CH11. Yaw stays low and falls slightly with more turn.
  - Sign reversal: CH12. +2.4 (the wrong way) at −42.18, −6.4 at −60. Her age climbs (28 to 42).
  - Low peak, then turn-back: CH13. 28.5 at 42.18, 21.1 at 60. The peak is at or just past 42.18 and under 33, so the hold is correct. Her age is flat (27 to 28).
  - Over the cap: CH10. Everything from 44.7 on is past 38, and a step lies between 42.18 and 44.7.
- **One-point rates do not survive.** The 48.8 estimate for CH13 (0.676° per degree from one point) failed at the second point. The yaw curve is not linear, and the probe caught it because 60 was past her peak.
- **Probe limit:** it only sees a turn-back inside 42.18 to 60. A character whose peak lies past 60 reads as turning, and goes to a sweep that finds no bracket (bistable_no_bracket after 5 renders, not 2). This run it saved 4 renders.
- **Owner's ruling: pod down.**
  - The rebuild is forced by the breakdown, not by an 11th hold. Of the 10 held, 5 are bistable, 3 identity and 2 skipped. A rebuild fixes the 3 identity holds and none of the 5 bistable.
  - CH14 cannot fire the tripwire: CH12 and CH13 are not frontal, so the 3-anchor window can hold at most 1 frontal.
  - The next step needs a code change and a fresh deploy anyway.
  - CH14 runs after the rebuild decision, on a fresh pod, if at all.
- Pod nojaetf4iio3my: deleted at about 09:5x pod clock, after this push. /workspace is the network volume (39dhm3ia6u, the user's) and stays. Total about 3.80 dollars (04:31:55 to about 09:51 at 0.72 an hour).

## Probe of the remaining face-34 cast (2026-12-12, 10:00:36 to 11:22:42; probe1000, probe1050, probe1056, b084e06)

- **Scope:** CH14 to CH33 without CH28 (19 anchors), then CH01 (the twelfth: frontal at 26.1 on one draw, never probed). Three renders each at the live seed (42.18, 60, 78), no draws, no controls, nothing written to the cast file. 60 renders, gate 0 pass on all 60.
- **Runs:** run 1 (cap 10:31) probed CH14 to CH23 and stopped as planned. Run 2 (cap 10:54) probed CH24. Run 3 (cap 11:25) probed CH25 to CH33 and CH01, PROBE DONE. Locks 68 unchanged and STRAY none on runs 2 and 3. CH09's rows 1ba4743f, cast file 17 lines.
- **The blind gap, 10:32:52 to 10:50:37:** run 1's stray scan flagged the chain script, written to /workspace/rotn at 10:07 after run 1's marker. The chain refused correctly and nothing surfaced it for 18 minutes (0.21 dollars, about 6 anchors' time). Fixes: the chain lives in ladder/ (skipped by the scan); a refusal writes ladder/CHAIN_REFUSED with the reason; the check-in after a planned stop is within 3 minutes of it.
- **Timing:** first render 168.2 s (run 1) and 170.4 s (run 2, 18 minutes after run 1 ended); run 3, relaunched 11 s after run 2 ended, paid none (61.9 s). The cold cost follows the idle gap, not the process. The other 57 renders average 58.3 s.
- **Typing at report (owner 10:2x, revised 10:3x and 10:5x; probe-retype-final.jsonl, db269e1):** first point in band, ladder at 42.18; over 38, cap, re-entry at the turn_for_33 estimate; under 30 with a pair straddling 33, ladder re-aim up; under 30 throughout, frontal; the rest bistable.
  - Ladder, in band at the first point: CH18 37.0, CH21 37.3, CH27 36.7, CH30 35.1.
  - Ladder, re-aim up: CH20 45.4, CH23 50.68, CH01 51.96 (bracket 17.82 wide, between 42.18 and 60).
  - Cap, origin bracket 42.18 wide: CH16 31.64, CH17 32.91, CH26 36.53 (38.1, 0.1 over), CH31 33.95, CH32 29.74.
  - Cap, inverted (the second point lower): CH19 44.69, CH22 50.11 (bracket 17.82).
  - Frontal: CH14, CH15, CH24, CH25, CH29, CH33 (peaks 19.7, 27.5, 29.6, 24.2, 3.3, 19.0).
  - Bistable: none.
- **Sub-shapes (classify(), kept on the rows):** turn_back_after_band 9, low_peak_turn_back 4, turns 3, sign_reversal 2, slow_under_30 1. The probe's bistable flag (16 of 19) mostly marks a fall-back at 60 or 78, past any turn the ladder uses.
- **The face-34 ladder cast, 31 anchors, three-way split:** turned into band 6 (CH00, CH03, CH05 kept; CH06, CH07, CH08 held on identity); ladder 7; cap 8 (CH10 at 44.12 plus the 7 above); frontal 10 (CH04, CH11, CH12, CH13 by yaw, plus the 6 above); bistable 0. Pose control is 10 of 31, 32%, against the 60% line.
- **Age climb (9 years or more over the probe's points):** CH12 +14, CH16 +9, CH22 +13, CH32 +10. Age pass first (cap re-entry past 42.18, age unmeasured there): CH19, CH10, CH22. CH22's 50.11 lies between her 30 at 42.18 and 43 at 60. CH16, CH17, CH26, CH31, CH32 re-enter under 42.18 and are exempt.
- **Pending:** none of the 19; CH01 probed. CH02 and CH09 are outside the face ladder; the body-34 anchors wait for a body calibration.
- Pod nbu98uxkxzwy4b: created 09:54:33, 0.72 dollars an hour, deleted after this push on the owner's approval.

## Ladder phase 6 (pod yr8dca36fv31pz, 12:04:44 to about 12:47, 0.72 dollars an hour)

Tools d46fb92 (phase count: the 10 earlier held rows set aside; a phase stops at its third hold:identity). Run 12:12:43
to 12:45:44. Renders took 128 to 186 s (first 320 s) against about 58 s on the probe pod: GPU at its 200 W cap, host load
about 27. The 12:38 ladder stop came before CH20 (exit 8); the 12:44 down-probe stop before CH15 (exit 8). Locks 68
unchanged, STRAY none, END marker ladder=8 down=8. Phase count: 3 held, 0 hold:identity.

- CH27 kept: yaw -33.0, arc 0.602, bar 0.50, coverage 0.863, age 30 (control 30).
- CH18 hold:cap: yaw -38.1 at 42.18, arc 0.632 over 0.55. Next aim 36.53 (origin bracket).
- CH21 hold:cap: yaw 40.1. Next aim 34.71. Arc 0.515 under 0.55 and coverage 0.416 under 0.45: not a keep in band either.
  Age 30 against control 26.
- CH30 hold:frontal: yaw -21.5, arc 0.648 over 0.598, coverage 0.429. No bracket for 33, no next aim.
- Down-probe at 30: CH24 23.9 and CH13 19.7, both pose control. CH15, CH25, CH14, CH33 not run.
- Not reached: CH20, CH23, CH01 (re-aim up) and the 8 cap anchors; age pass for CH19, CH10, CH22 still queued.
  A rerun of ladder.py phase resumes at CH20.
- Launch note: the first launch (12:11:56) refused itself; the busy check matched the launch command's own text. Marker
  kept as CHAIN_REFUSED.selfmatch-1211 on the volume.
Files: ladder/phase6.log (onnx load noise removed), rows6.jsonl, ladder6.jsonl, down30.jsonl, timing6.jsonl,
END.phase61212, locks.phase61212.before/after.

## Ladder phase 6b, rerun (pod xx1bb1es3cr5vf, 12:51:42 to delete, 0.72 dollars an hour)

Tools 6582e2b (ladder.py: re-aims CH18 36.53, CH30 60, CH21 34.71 after the phase-6 list; tripwire on the first 5;
down-probe retired, all 10 frontal go to pose control). Run 12:57:17 to 14:03:07, 40 renders in 65.2 min (first
229 s, then about 93 s). Ladder exit 0, PHASE DONE. Locks 68 unchanged and the same as phase 6's after-snapshot,
STRAY none, CH09 rows 1ba4743f before and after, first 21 cast lines unchanged. Tripwire window (CH20, CH23, CH01,
CH16, CH17) closed with 0 frontal. Phase count at the end: 8 held, 2 hold:identity (CH01, CH26), no stop.

- CH20 kept: yaw -35.9, arc 0.649, coverage 0.76.
- CH23 kept: yaw 35.5, arc 0.655 over 0.561, coverage 0.533.
- CH01 hold:identity: three draws at 52.0, mean yaw 31.5, arc 0.527 under 0.55. Replaces row 4 (frontal).
- CH16 hold:cap: yaw 40.3 at 31.6, next aim 25.91.
- CH17 kept: yaw -32.3, arc 0.634.
- CH26 hold:identity: yaw -32.4, arc 0.537 under 0.55, coverage 0.382.
- CH31 hold:frontal: yaw 29.5 at 34.0, arc 0.666, next aim 36.45.
- CH32 kept: yaw 35.3, arc 0.645 over 0.595.
- CH19 hold:frontal: yaw 1.0 at -44.7, next aim 42.61. Age pass first: 33 at the turn, control 31.
- CH22 hold:cap: three draws at 50.1, yaw 38.2, arc 0.445. Next aim 44.27. Age pass first: 40 at the turn, control 39.
- CH10 hold:cap: yaw -45.5 at -44.1, next aim 43.62. Replaces row 13 (bistable). Age pass first: 28, control 30.
- CH18 re-aim 36.53 kept: yaw -35.4, arc 0.620 over 0.555, coverage 0.88. Replaces row 18 (cap).
- CH30 re-aim kept at -60.0 (clamped from 64.74 = 42.18 x 33 / 21.5, logged as PLAN CH30): yaw -32.6, arc 0.720
  over 0.619, coverage 0.478, age 28 (control 26). Replaces row 21 (frontal).
- CH21 re-aim 34.71 hold:frontal: yaw 29.7, arc 0.546 under 0.55, coverage 0.397, age 30 (control 26). Next aim
  37.08. Replaces row 19 (cap).
Kept 6 of 14: CH20, CH23, CH17, CH32, CH18, CH30; with CH27 from phase 6, 7 kept this phase. Every age read clearly
adult. Files: ladder/phase6b.log (onnx load noise removed), rows6b.jsonl, ladder6b.jsonl, timing6b.jsonl,
rows-after-phase6b.jsonl (35 lines), END.phase6b1256, locks.phase6b1256.before/after.

## Ladder phase 7, six re-aims (pod 7xp1x4jkjadxsh, created 14:15:16, 0.72 dollars an hour, cap 45 minutes)

Tools 034f790 (ladder.py phase7; the rest as phase 6b). Order: CH16 25.91, CH31 36.45, CH19 42.61, CH10 43.62,
CH21 37.08, CH22 44.27 last with three draws (+ 0, 1000, 2000). Each re-aim at its phase-6 seed (live + 1000) and
replacing its held row; own phase count (stop at the 3rd hold:identity); tripwire on the first five. CH01 and CH26
not run (each needs a route).
- Image: the order's runpod/pytorch:2.4.0-py3.11 image cannot load the volume's venv (Python 3.12, system site
  packages). The pod was switched in place to runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404, the image of every
  earlier pod. Same id, same price; Python 3.12.3, torch 2.8.0+cu128, CUDA available.
- Before launch: 68 locks hashed, the same as locks.phase6b1256.after. CH09 rows 1ba4743f. Cast file 35 lines,
  repose_check: 9 held of the 10, phase ladder6 8 held, 2 hold:identity.
- CH30 (row 34) carries the owner's note: thinnest keep, kept at the clamp, coverage 0.478 over 0.45 by 0.028, age 28
  against control 26; no re-run. Only that line changed (checked against a copy).
- CH26 stays typed hold:identity: in band (yaw -32.4), arc 0.537 under its 0.55 bar, and coverage 0.382 under 0.45.
  It fails the bar as well as coverage, so it is not a coverage-only hold.
- Launched 14:18:47 (tag phase71418), ROTN_LADDER_UNTIL 14:50.
- Result: run 14:18:47 to 14:34:36, 14 renders in 15.6 min (about 60 s each, first 167 s). Ladder exit 0, PHASE DONE.
  Locks 68 unchanged (the same as before phase 6b), STRAY none, CH09 rows 1ba4743f before and after, first 35 cast lines
  unchanged. Tripwire window (CH16, CH31, CH19, CH10, CH21) closed with 0 frontal. Phase ladder7: 3 held, 1
  hold:identity, no stop. Cast file: 14 held of 63 (CH09's two included), down from 17.
- CH16 kept: yaw 34.6 at 25.9, arc 0.630, coverage 0.591, age 35 (control 35). Replaces row 25 (cap).
- CH31 kept: yaw 33.5 at 36.5, arc 0.617, coverage 0.953, age 32 (control 28). Replaces row 28 (frontal).
- CH19 kept: yaw -30.1 at -42.6, arc 0.667 over 0.585, age 26 at the turn (control 28). Replaces row 30 (frontal).
- CH10 hold:cap: yaw -45.4 at -43.6, arc 0.567, age 30 (control 30). Next aim 43.25. Its window stays under 1.5 deg
  wide (42.18 reads -3.3, 43.62 reads 45.4). Replaces row 32.
- CH21 hold:identity: yaw 34.3 at 37.1, arc 0.647 over 0.55, coverage 0.371 under 0.45, age 28 (control 26). In band
  and over the bar: a coverage-only hold, typed identity by the 07:57 rule. Replaces row 35 (frontal).
- CH22 hold:cap: three draws at 44.3, mean yaw 41.9, arc 0.542 under 0.55, coverage 0.467, age 29 at the turn
  (control 30). Next aim 42.76. Replaces row 31.
Files: ladder/phase7.log (onnx load noise removed), rows7.jsonl, ladder7.jsonl, timing7.jsonl, rows-after-phase7.jsonl
(41 lines), END.phase71418, locks.phase71418.before/after.

### Phase 7 by name (owner, after the pod went down)

- Kept 3: CH16 (at 25.91, row 36, replaces row 25), CH31 (at 36.45, row 37, replaces row 28), CH19 (at -42.61, row 38,
  replaces row 30).
- Held 3:
  - CH10, hold:cap, row 39: next aim 43.25 (off 43.62 reading -45.4; 42.18 reads -3.3, so the window is under 1.5 deg).
  - CH21, row 40: in band (34.3), arc 0.647 over 0.55, coverage 0.371 under 0.45. No next aim: the turn landed, so
    there is no turn to re-aim. Retyped hold:likeness in the next commit.
  - CH22, hold:cap, row 41: next aim 42.76 (mean of three 41.9 at 44.27).
- Not run in phase 7: CH01 (exhausted, three draws all at 52.0) and CH26 (parked). Neither has a route.

### hold:likeness (owner, after phase 7)

- New hold type: a held row in band (30-38) with coverage under 0.45. It counts as held (the 63-anchor count is
  unchanged) but not toward a phase's 3-identity stop. In ladder.py (hold_type, typed when the row is written) and
  repose_check.py (accepted; a likeness row out of band or at coverage 0.45 or more fails loudly; the phase line
  shows likeness apart).
- Retyped by retype_likeness.py (only the latest row changes; CH09's lines byte-identical; re-run a no-op):
  - CH21, row 40: yaw 34.3, arc 0.647 over 0.55, coverage 0.371.
  - CH26, row 27: yaw -32.4, coverage 0.382, and arc 0.537 under its 0.55 bar; the row carries arc_under_bar true,
    so the arc miss stays on the record.
- Counts after the retype: ladder6 2 held, 1 hold:identity (CH01), 1 likeness (CH26). ladder7 3 held, 0
  hold:identity, 1 likeness (CH21). Cast file 14 held of 63.
- Git copy: ladder/rows-after-retype.jsonl. The volume's cast file is not retyped yet (no pod): the first step at the
  next pod-up is retype_likeness.py on /workspace/rotn/pairs/rows.jsonl CH26 CH21, then the CH09 hash.
- Tests: all 18 ladder modes (new: phase7like, three likeness holds and no stop), all 12 turnsweep modes,
  repose_check_selftest (likeness held and not counted; identity still stops at 3; the retype on the real file).

### hold:likeness, the floor case (owner, after phase 7)

- Rule now: coverage under 0.45 types hold:likeness in band or under the 30 floor; over the 38 cap it stays hold:cap.
  ladder.py hold_type and repose_check.py (a likeness row over the cap, or at coverage 0.45 or more, fails loudly).
- Both tripwires now read reads_frontal(): a hold under the floor, typed frontal or likeness. So the floor case
  cannot hide an under-turn from the tripwire (self-test phase7triplike: three likeness holds at 20, exit 11).
- Row reasons, read from the numbers by retype_likeness.py:
  - CH26, row 27: "arc under bar (0.537 vs 0.55), coverage 0.382 under 0.45"; arc_under_bar true.
  - CH21, row 40: "in band (yaw 34.3), arc 0.647 over bar 0.55, coverage 0.371 under 0.45". Yaw 29.7 is CH21's
    phase-6b row 35, superseded by row 40 (phase 7, 34.3 at 37.08). Row 40 is the one that counts, and it is in band,
    so its reason does not read "under floor". Row 35 stays as written (hold:frontal). The self-test shows the
    tool would type it "under floor" if it were the latest row.
- rows-after-retype.jsonl regenerated with these reasons; CH09 1ba4743f; counts unchanged (ladder6 1 identity,
  1 likeness; ladder7 0 identity, 1 likeness; 14 held of 63).
- Tests: all 19 ladder modes (new: phase7triplike), all 12 turnsweep modes, repose_check_selftest (floor case
  accepted, frontal at coverage 0.60 typed likeness fails).

### Lock rebuild on the older base: pod lockrebuild (2026-12-13)

- Pod kzapvjb0pycif8, RTX PRO 4500 Blackwell, EU-RO-1, volume 39dhm3ia6u, 0.72 dollars an hour, created 05:15:45 UTC,
  container up 05:17:21. Cap 5 hours: down by 10:15:45, at most 3.60 dollars.
- Owner's answers: the older base for all six, RealVisXL V4.0; same set and recipe; in lab, no install.
- Code on the volume, checked by hash against git:
  - rotn-assets/pipeline/scripts common.py and train.sh at 9f15748 (ROTN_BASE; the both_neg render slot of 6f08610,
    which had not reached the volume; captions keep the live slot, so the training captions are unchanged).
  - pairs/src agecheck: ladder.py, repose_check.py, retype_likeness.py, rebuild_v4.sh, rebuild_setcheck.py at 7e93ed4.
  - The order named 8631ee1; these files are the same at 8631ee1 except ROTN_BASE (9f15748) and the driver (7e93ed4).
- Base: SG161222/RealVisXL_V4.0, single file RealVisXL_V4.0.safetensors (6938040706 bytes, fp16), saved as
  RealVisXL_V4.0_fp16.safetensors for train.sh, plus the fp16 diffusers folder. sha256 912c9dc74f585517...
- Before any render:
  - 68 locks: the sorted list is identical to locks.phase71418.after (path, inode, links, size, mtime, sha256).
  - Cast file: CH09 lines 1ba4743f. retype_likeness.py CH26 CH21 applied; the file is now byte-identical to the
    git copy rows-after-retype.jsonl (sha256 cf5629ac5744...; it was 68cb84294cdd..., rows-after-phase7.jsonl).
    Row 27 CH26 and row 40 CH21 read hold:likeness; repose_check passes (9 of 10 held so far in its count).
- Set provenance, from each live lock's kohya metadata (ss_dataset_dirs): stage 2 for CH01 (38 face, 24 body,
  16 expression, no hero folder), CH06 and CH26 (face, hero, body, expression); stage 1 for CH07 and CH09 (face and
  hero) and CH08 (40 face, no hero; the volume's dataset now holds 36). rebuild_setcheck.py compares each lab set
  with that metadata. CH01: match, 38/24/16, tag diff 0.
- Driver rebuild_v4.sh v4base 01 06 07 08 26 09, started 05:25:11, deadline 10:05 for the last lock's finish,
  55 minutes allowed a lock. At 52 minutes a lock, five fit; CH09 runs if the first five come in faster.
- CH01 (06:10, lab lock sha256 e8adc301...): set match (38/24/16, tag diff 0). Lock test locked: best the last
  epoch, mean 0.765, min 0.662, hero 0.554, 10 faces (the live stage-2 test: epoch 4, 0.766, 0.620, 0.554, 11).
  One test cell (t00) turned down by gate 0 on exposure (bare 0.47), grey tile, not kept. Age frames (both_neg,
  seeds 1030 and 1530): 4 of 4 pass gate 0, ages 25, 27, 26, 34, mean 28.0; no live both_neg frames for CH01 on the
  volume to compare. The two "3q" frames read yaw -3.6 and 5.6 (the wording does not turn her). Minutes: set 1.5,
  train 33.1, test 8.7, age 1.3. The 68 live locks unchanged after (rebuild/locks.after-01 = locks.start, path and
  sha identical to locks.phase71418.after). train.sh's echo says "stage 1" for every lab run; the set was stage 2.
  - CH01 cell t00 was turned down by gate 0 for exposure at epoch 8 (bare 0.47) and at epoch 6 (bare 0.43); epochs
    2 and 4 passed it. Stable across epochs, so the cell's prompt draws it, not one seed. Noted on the row (lead 06:16).
  - Lead 06:16: the rebuild yielded nothing for CH01 (the old base matches the live lock). CH01 is a draw problem;
    the rebuild is spent and is not run again; the route stays pose control.
- CH06 (07:02): set match (40 face, hero 1, 24 body, 14 expression; tag diff 0). Lock test NOT locked, bars
  unchanged. Best epoch 4: mean 0.680, min 0.522, hero 0.494 (under 0.50), 10 faces. Epochs 8 and 6 clear mean,
  min and hero (0.716/0.648/0.520; 0.715/0.620/0.534) but score 8 faces of the 9 needed: cells t09 and t11 turned
  down by gate 0 on the age floor (under20 0.673, 0.840 at epoch 8; 0.705 at epoch 6) and t10 a small turned face,
  unscored. Epoch 2: min 0.106. The live stage-2 test (V5.0): epoch 2, 0.682/0.568/0.532, 10 faces, locked. The
  live lock's own tests turned down the same cells on the same floor (verify t09 under20 0.75 to 0.86 at all four
  epochs; verify2 t09 0.38 to 0.55, t11 0.64), so t09 and t11 are cell-driven on both bases.
  Age frames: 3 of 4 pass gate 0; front 1029 turned down on exposure (bare 0.51), deleted, never sent. Ages 26
  (front 1529), 25 (3q 1029, yaw 30.8, arc 0.564), 23 (3q 1529, yaw 4.8); gate-0 only, no baseline. One 3q frame
  turned into the band. Minutes: set 1.1, train 40.0 (714 images a epoch against CH01's 604), test 9.3, age 1.2.
  The 68 live locks unchanged after (locks.after-06 = locks.start).
- Pace after CH06 (07:03): stage-1 sets are smaller (CH07 500, CH08 360 images an epoch against CH06's 714), so
  CH26 may finish about 09:05, and the driver's deadline check (start plus 55 at or before 10:05) would then let
  CH09 start on its live-lock set. The lead ruled CH09 out of this pod (a follow-on with its expression set), so a
  watcher (logs/rebuild/stop_before_09.sh) stops the driver's process group the moment "26 trained and checkpointed"
  is logged, before CH09's set is built. Nothing live is written between those points.
- CH07 (07:41, base V4.0): set match (40 face, hero 1; tag diff 0). Lock test NOT locked, bars unchanged. Hero under
  0.50 at every epoch: 8: mean 0.726, min 0.406, hero 0.468, 11 faces (best); 6: 0.700/0.236/0.454, 10; 4:
  0.681/0.081/0.461, 11; 2: 0.679/0.497/0.441, 10. The live stage-1 test (V5.0, last epoch only): 0.762/0.479/0.519,
  10 faces, locked. So V4.0 is 0.051 under the live lock on hero; face count is not the bind here. t04 unscored at
  every epoch again (the live test also left t04 unscored, with t06 turned down on exposure); t10 is the low cell
  (0.406, 0.236, 0.081). Epoch 6 t00 turned down by gate 0 (age_est 21; under20 0.044, bare 0), deleted.
  Age frames: 4 of 4 pass gate 0; ages 27, 28, 25, 26 (mean 26.5); yaw -10.6, -10.2 (front), -15.3, -12.8 (3q);
  arc 0.495, 0.419, 0.585, 0.469. Gate-0 only, no baseline; her prompt asks 24. Minutes: set 0.1, train 27.9,
  test 8.2, age 1.2. The 68 live locks unchanged after.
- CH08 set check: match False, 10_rotn08 40 live against 36 lab, tag diff 63 (the four gate-0 failures' captions),
  as ruled: a set-mismatch comparison.
- CH08 (08:12, base V4.0, SET MISMATCH: 36 face images against the live lock's 40; the four removed failed gate 0).
  Lock test NOT locked, bars unchanged. By epoch: 8: mean 0.756, min 0.685, hero 0.522, 7 faces; 6: 0.721/0.413/
  0.478, 9; 4: 0.711/0.302/0.491, 10 (best); 2: 0.643/0.237/0.466, 10. The live stage-1 test (V5.0, 40 images):
  2: hero 0.451, 10; 4: 0.499, 10; 6: 0.525, 11 (locked, best); 8: 0.525, 11. Epoch 8 here clears mean, min and hero
  but scores 7 faces: gate 0 turned down t05 (under20 0.504), t06 (exposure 0.54) and t10 (face20 0.0, no age read);
  t04 and t08 unscored. Earlier epochs: t04 turned down on face20 (0.61 to 0.91) at 6, 4 and 2, t01 on face20 0.52 at
  6. t08 is unscored at every epoch here and on every live epoch; t04 scored on every live epoch.
  Age frames: 4 of 4 pass gate 0; ages 31, 29, 31, 34 (mean 31.25), all over 28; prompt asks 25; yaw -15.3, -9.8,
  -16.6, -18.5; arc 0.585, 0.523, 0.522, 0.569. Gate-0 only, no baseline. Minutes: set 0.1, train 20.4, test 8.2,
  age 1.2. The 68 live locks unchanged after.
- CH26 set check: match (35 face, hero 1, 18 body, 14 expression; tag diff 0). Training from 08:13.
- CH26 (08:58, base V4.0): set match (35 face, hero 1, 18 body, 14 expression; tag diff 0). Lock test LOCKED, bars
  unchanged: best epoch 6, mean 0.678, min 0.449, hero 0.562, 10 faces. Other epochs: 8: 0.685/0.571/0.557, 8 faces;
  4: 0.644/0.420/0.520, 7; 2: 0.607/0.469/0.471, 9. The live stage-2 test (V5.0): best epoch 8, 0.707/0.603/0.571,
  10 faces (epoch 6 0.710/0.608/0.568, 10). So V4.0 locks, a little under the live lock (hero -0.009, mean -0.029,
  min -0.154). Gate-0 rejects in its test are on the year estimate (age_est 20 or 21 against the 22 line) while both
  probability reads pass: t06 at epochs 8, 4, 2 (under20 0.03 to 0.05, face20 0.04 to 0.06), t00 at 6 (0.146,
  0.084); t02 at 4 on exposure (0.50). t08 unscored at 8, 6 and 4; t00 a small turned face throughout.
  Age frames: 4 of 4 pass gate 0; ages 26, 26, 24, 26 (mean 25.5); prompt asks 27; yaw 3.3, 2.0, -0.7, -0.8 (the 3q
  wording did not turn her at all); arc 0.737, 0.778, 0.772, 0.711. Gate-0 only, no baseline. Minutes: set 1.0,
  train 35.8, test 9.2, age 1.2. The 68 live locks unchanged after.
- Stop before CH09 fired at 08:58:07, the moment CH26 was checkpointed; no CH09 lab set was built (work/09-raudri/lab
  holds expr2, pilot, yawproof, yawproof2 only). No process left on the pod.
- Close (09:00): the 68 locks hash identical to locks.phase71418.after (path, inode, size, mtime, sha256): no stray
  write in the run. Cast file unchanged since the retype (cf5629ac5744...), CH09 lines 1ba4743f. Files in
  rebuild/: NN.json and NN.setcheck.txt per lock, manifest.jsonl (five lab lock shas), locks.* snapshots, the
  driver log (progress bars stripped), the two stop watchers.
