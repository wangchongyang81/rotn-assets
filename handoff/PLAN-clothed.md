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

### Step 1b: the prompt fix, adopted now (owner, 2026-12-12)

The evidence is a clean paired comparison: same lock, same seed, prompt only, n=3, 12 frames.
- With the live slot, each live lock had one gate-0 failure.
- With both_neg there were none, and the means rose 2–5 years (CH11 22.0 → 24.0, CH09 26.5 → 31.75, CH33 21.75 → 24.5).

**Applied cast-wide, independent of the pilot (committed 6f08610; proven 2026-12-12).**

**Single-render proof** (`pipeline/tools/agecheck/fixcheck.py`, scores in `agecheck/run2/fixcheck/CH09/`):
- Setup: CH09, live lock, hero seed 1020, the new `common.py` from a clean `git archive` of ed2b8c9 on the pod.
- **Fix:** passes gate 0, face model **31**, face classifier 0.141.
- **Old prompt, same seed:** passes gate 0, face model **25**, face classifier 0.205. This reproduces the B baseline's 25 exactly.
- The proof passes: **+6 years** on the same seed, and the gate passes.
- **Determinism:** the old-prompt frame reproduced 25 exactly, so the 6 years are attributable to the prompt alone, not to seed noise.
- **The render slot is now both_neg** (`common.subject()`). Its negative half, `AGE_NEG` = "baby face, youthful", is in `common.negative()`; "child, teen" were already in `HOUSE_NEG`.
- **Edit count:** 2 functions in `pipeline/scripts/common.py`, covering all 34 characters. `negative()` is the single render-negative site, so **34 characters' render negatives change through 1 edit**. No per-character entry in `characters.json` was edited.
- **Captions keep the live slot** (`common.live_subject()`), so the prompt fix cannot become the caption route by accident. The caption sites switched to it are:
  - `caption()`;
  - the hero caption in `hero_set.py`;
  - the hero and expression captions in `idset.py`.
- **Prompt text only:** no retrain, reversible by reverting the commit.
- Unit-checked on all 34: renders carry both_neg, captions carry the live slot, and the R3 caption regex still matches every companion caption.
- `verdict.py` and `sweep.py` pin their `baseline` family to `live_subject()` and the pre-fix negative, so earlier frames still reproduce.
- **Design tension (logged, owner 2026-12-12).** The dossiers say 24–27, and both_neg asks for "early thirties", so the render prompt overstates every written age.
  - **Resolution:** the two routes are complementary, not competing.
  - The **captions carry the true age**: `live_subject()`, the dossier's number.
  - The **render prompt and negative push against youth**: both_neg's positive half, plus `AGE_NEG` and "child, teen".
  - The overstatement is a correction for a base model that renders these faces younger than the number asks; the sweep measured the gap. It does not redesign the characters.
  - Locks are scored on the age they read, and the dossier age stays the design.
- **Takes effect** on the next render from this branch. Existing hub images were rendered before it. The pod's checkout is not updated mid-pilot: the pilot's caption rewrite depends on the old slot, and the pilot's frames are rendered with explicit families anyway.

**Pilot renders and captions (confounds checked, 2026-12-12).**
- **Renders:** the pilot's A and C frames carry both_neg **explicitly**. `verdict.py both_neg` swaps the subject string into the hero prompt and adds "child, teen, baby face, youthful" to the negative, independent of the pod's `common.py`. The pod's copy predates 6f08610 and is not updated mid-pilot. Every `scores.json` records the subject and negative it rendered with, so the first pilot frame is checked on that record.
- **Captions:** the pod's pilot code is pre-split. Its captions carry the live slot, which `r3_captions.py` then rewrites. The split would not change this either, since the live slot is what the rewrite expects. Checked by building both pilot sets in a scratch lab with the pilot's exact code, then deleting them:
  - **CH09, both_neg:** 79 captions rewritten, 0 left with the old slot. Text: "…photograph of adult Zulu South African woman in her early thirties, with Zulu South African facial features, mature face, defined jaw, no baby fat, …"
  - **CH33, youth:** 81 captions rewritten, 0 left with the old slot. Text: "…photograph of adult Inuit Greenlandic woman with Inuit Greenlandic facial features, youthful-looking face, soft rounded cheeks, …"
- **Ordering note:** the deployed fix (`common.py`) puts "baby face, youthful" mid-negative, before the hero negatives; `verdict.py` puts it at the end. A and C share `verdict.py`'s order, so the deploy test stays like-for-like.

**Reframe (owner, 2026-12-12).** The deploy bars predate the proof. CH09's proof frame reached 31 on the fixed prompt, against her bar of a 31.75 mean (34 / 31 / 28 / 34), so **the prompt fix absorbed the headroom the retrain was meant to supply**.
- **If both pilot locks fail their bars, the pilot is logged as "prompt fix sufficient, retrain adds nothing".** That is the expected result and a valid one, **not** a retrain failure.
- The pilot then closes, and the 31-lock cost is reported as the cost avoided.
- If a lock deploys, the pilot finishes, and the deploy and the 31-lock cost are reported.

**Budget:** no caps (owner; top-ups handled). Measured cost per step is still reported, and nothing gates on balance.

**CH33's render negative (caption rule).**
- Her rule-compliant frames are `pilot-Ashape`: `verdict.py both_neg` with `EXTRA_NEG` = "soft rounded cheeks, rounded cheeks, soft cheeks". Her negative ends "…, child, teen, baby face, youthful, soft rounded cheeks, rounded cheeks, soft cheeks".
- `pilot-Ashape` is the column her deploy bar is tested on.
- `pilot-A` (the same lock, shape words not negated) is the comparator for the shape-word rule's last test.
- **Edge case (owner):** if `pilot-A` beats `pilot-Ashape` **and** clears her bar while Ashape does not, she **deploys on the un-negated render**, and the shape-word rule is logged dead separately. The rule's death does not take her lock with it.

**What the pilot tests now:** one thing only. **Does retraining add anything on top of the prompt fix?** That is why the deploy test is A against C.

### Step 2: which route both_neg takes (decision tree, owner rev 4)

| R3b attempt 2 | Route | Pilot | CH11 |
|---|---|---|---|
| any frame ≥ 28, classifier passes | **captions route, clears** | runs on CH11, CH09, CH33 | in (her lock is attempt 2's) |
| mean > attempt 1's 22.75, but < 28 | **captions route alive** | **starts at once** on CH09 and CH33 only | **R4-pending**: she is the weakest character, not the route's verdict |
| mean ≤ 22.75 | **captions route dead** | none | R4 |

- **Route dead:** the prompt route is permanent.
  - both_neg replaces the live slot in `subject()` for render prompts: 34 slot values, one function.
  - The extra negative joins the render negative.
  - No retrain. This is logged as the **permanent** fix, not a temporary measure.
- **Which caption wording the pilot uses.** It uses the mechanism of the better attempt.
  - Attempt 1's mechanism is both_neg written into the captions.
  - Attempt 2's mechanism is the truthful wording ("youthful-looking face, soft rounded cheeks") in the captions, negated at render. That wording is true only of a young-reading face.
  - So if attempt 2 is the better one: CH33 (reads 23, like CH11) takes attempt 2's wording, and CH09 (reads 28) takes both_neg in captions, because captioning her as youthful-looking would be false.
  - The driver takes the wording as `CAPTION_MODE` (`both_neg` or `youth`).

**Shape-word rule for the rung (owner rev 5).**
- Attempt 2 is scored as specified **and** with its youth shape words ("soft rounded cheeks, rounded cheeks, soft cheeks") added to the render negative.
- If the specified frames fail and the negated frames clear, the negated result **is the rung's result**, logged as **"cleared with shape words negated"**: same caption set, one confound removed.
- If both fail, the route is judged on the specified wording.

**Caption rule for the cast fix (owner rev 5).** Any **shape word that describes youth** (soft, rounded, cheeks, baby fat and the like) that a caption names must be **negated at render alongside the age tokens**, or it fights them. This applies to every caption set the cast fix writes, not as a one-off.
- So the `youth` wording renders with "soft rounded cheeks, rounded cheeks, soft cheeks" in the negative, next to "child, teen, baby face, youthful".

**R4 options, if CH11 goes to R4.**
- **(a) Rebuild on an older base model** (the original R4).
- **(b) Caption the target, not the truth:** "mature face, defined jaw, strong cheekbones". This was not tried, because the cap is 2 attempts. It is offered here as an R4 option, not as attempt 3.

### Step 4: retrain, checkpointed, piloted

**Driver:** `pipeline/tools/agecheck/retrain_batch.sh <run> <id>…`. It runs set2.py in lab mode, then `r3_captions.py <id> <run> $CAPTION_MODE` (default `both_neg`), then `train.sh` with the recipe unchanged (kohya seed 42). The live lock is untouched until a character is accepted.

| Defect fix | How the driver does it | Tested (stubbed, local) |
|---|---|---|
| **Checkpoint per lock** | Each trained lock's sha256 is appended to `logs/retrain/<run>/manifest.jsonl` and read back. A failed read-back halts the run (exit 5). | a lock is checkpointed after training |
| **Resume from disk** | The same command skips every lock whose file matches its manifest sha. A lock that died mid-train is cleared and trained again (deterministic). A death costs at most the current lock. | rerun skipped 2 and trained 2; a tampered lock was retrained, the other 3 skipped |
| **Wall-clock cap 30 h** | `CAP_H=30`, measured from the run's first start and checked before each lock. A lock in progress always finishes and is checkpointed before the stop (exit 11). | cap reached → stopped before the next lock |
| **Hard stop per batch of 8** | `BATCH=8`: stops after 8 trained locks (exit 10) so the manifest is committed; the same command resumes. | stopped at the batch size |
| Other halts | No lock produced (exit 4); any caption without the live slot (exit 6). | both halted |

**Order amendment (logged 2026-12-11):** the owner's order capped GPU wall-clock at **4 h**; this plan's retrain amends that order to **30 h** (`CAP_H=30`), with per-lock checkpoints and a hard stop per batch of 8. The repo had no cap of its own; this is a change to the order, not to the repo.

**Throwaway lock first.** The pilot is the driver's first live run, and a driver bug would look like a string failure.
- Before the pilot, the driver trains **one throwaway lock**: CH16, the most mature reader (hero 24, anchors to 35), so a driver bug is attributable. Run name `throwaway`.
- The run then repeats the same command and must skip that lock by its manifest sha. This confirms the manifest and the resume.
- **Kept if it passes:**
  - gate 0 on all four frames;
  - a face-model read of 28 or more;
  - **and** the identity checks (`verify.py`, `idcheck.py`). The pipeline's own rule is that a retrained lock that misses the face bars does not replace the first lock.
  - Then it is recorded as CH16's lock, with its scores (saves ~40 min later). Otherwise it is deleted, and its scores are still recorded.
- If the driver fails, it is fixed and the throwaway re-run. **No pilot on a driver that has not completed one live lock.**

**Pilot (4a): CH11, CH09, CH33,** per the step-2 tree. CH11 is out of the pilot unless attempt 2 clears.
- **CH11 (only if attempt 2 clears):** her pilot lock is attempt 2's. Retraining it would reproduce the same lock, so she costs no GPU in the pilot.
- **CH09:** legacy v1 live lock. Her earlier stage-2 retrain failed the expression check (`kept-v1`), so her result is split; see "Two dimensions" below.
- **CH33:** next-lowest hero read after CH11, not CH09 (hero 23; then CH16, CH19 and CH28 at 24).

**What is compared (owner rev 4): four columns per frame, stop on live.**

Each column covers the same four frames: front and 3q, at the hero seed and the hero seed + 500.

| Col | Lock | Prompt | Role |
|---|---|---|---|
| **A** | pilot | both_neg | the pilot render |
| **B** | **live** | **live slot** | **what is deployed.** The front frame at the hero seed is the hero itself: 22 (CH11), 28 (CH09), 23 (CH33). **Stop condition keys on A vs B.** |
| C | live | both_neg | diagnostic: the "string frames" (CH11's R1, CH09's clothed-verdict frames) |
| D | pilot | live slot | diagnostic: separates the lock's effect (D − B) from the prompt's (A − D) |

**Stop condition (age): A against B.**
- No frame of A below its B counterpart.
- The mean of A at or above the mean of B.
- Every frame passes gate 0.
- The absolute 28 is a report column only.

**Note on what A against B measures.** It mixes a prompt change with a lock change. A lock can pass it while doing worse than the live lock on the same prompt.
- Attempt 1 would pass (22.75 against 22) while losing to C (24.0).
- Column C is that comparison, and C needs no retrain.
**Deploy bars, as numbers (owner rev 6):**
- **CH09 must beat 31.75.** Frame bars: 34 / 31 / 28 / 34.
- **CH33 must beat 24.5.** Frame bars: 25 / 27 / 23 / 23.

**If neither deploys:** the caption route produced nothing deployable. Per the reframe, the pilot is logged as **"prompt fix sufficient, retrain adds nothing"**, not as a retrain failure.
- CH11 is R4-only.
- The pilot's value was the prompt finding.
- Report and stop; the other 31 are not touched.

**Shape-word rule:** CH33 is its last test, using her `pilot-Ashape` frames against `pilot-A`. If negation does not help there either (it hurt CH11, 22.5 against 23.0), **the rule is dropped and logged dead**, and shape words are no longer negated.

**Three-quarter frames remain frontal.** Note only.

**Deploy rule (owner rev 5): a pilot lock deploys only if it beats C.**
- C is the free alternative: the live lock with the both_neg prompt, no retrain. It is what the route-dead branch does anyway.
- **Beating B (the live hero and its siblings) is a precondition, not the test.**
- **The test:** on the same frames and seeds, no frame of A below C and the mean of A above C's. The lock must also pass gate 0 and the identity checks.
- **A beats B but loses to C:** logged as **"prompt sufficient, lock not deployed"**. That character takes the prompt-only route, and the lock is strictly worse than doing nothing.
- **A deployed lock whose mean is within 1 year of C's is flagged:** the lock is doing nothing.

**Baselines (B and C) are scored before the pilot. No baseline, no pilot entry.**
- C exists for CH11 and CH09.
- B for all three, and C for CH33, are rendered on the live locks first and logged (8 + 4 frames).
- If a live lock cannot render, that character is dropped, replaced by the next-lowest read, and the substitution is logged.

**Three-quarter frames are unreliable** until the anchors are re-posed (0 of 34 reach 30° on both anchors). The "3q" frames are near-frontal, so a 3q delta (e.g. attempt 1's 3q 1009, −4) is reported but carries less weight. Not fixed mid-ladder.

**Two dimensions, reported per character:**
- **Age:** the stop condition above (A against B), with C and D reported.
- **Identity:** `verify.py` (face bars) and `idcheck.py` (body, neck, expression, age), run in lab mode on the pilot lock.

| Age | Identity | Reading | Action |
|---|---|---|---|
| holds | passes | string holds | continue; the lock deploys only if A beats C (deploy rule) |
| holds | fails (e.g. CH09's expression) | **not a string drop**; a separate defect | log it for separate repair; the pilot continues; the lock is **not deployed** (a lock that misses the identity checks does not replace the live one) |
| drops | any | **string drop** | **stop the pilot**, report all three on both dimensions, wait |

**CH09 dropout.** If CH09's lock fails the face or identity checks, the pilot is CH33 alone. That is n=1 for the generalisation question, so it is **reported before the other 31**, with no rollout on one character.

**Cap.** The 30 h wall-clock cap governs the pilot too. Past it, the current lock finishes and is checkpointed, then the run is killed and reported. The pod is deleted when no pilot work remains.

**After the pilot:** every pilot character holds on age → report both dimensions for each and wait for the owner's go before the other 31. Any age drop → stop, report, wait.

**Below 28 after retrain:** that character is flagged to the owner and **does not proceed to re-pose until the owner answers**. R4 is the default fallback, not a silent skip.

### Order after the pilot (owner, 2026-12-12)

**The pilot closing closes the retrain branch, not the age work.** The re-pose is the next real work and is independent of the pilot.

1. **`verdict.py` three-quarter fix first.** Written and committed. It is not yet run on the GPU, and the pod's copy (which the pilot uses) is untouched.
   - The view leads ("three-quarter view, half-body portrait…").
   - The "looking into the camera" clause is dropped for 3q, and "head turned to one side, eyes looking past the camera" is added.
   - A frontal head is negated.
   - Every frame now records its yaw.
   - `WORDING=frozen` reproduces the ladder's frames.
   - **Proof before use:** one CH09 3q frame with the fixed wording must measure 30–45° of yaw.
2. **Re-pose** the 63 anchors (step 5).
3. **Re-gate and re-score** (step 6). The 3q verdict frames are scored through the fixed `verdict.py`.

**Why `verdict.py` is fixed first (restated by the owner).** It is now the **yaw instrument**. The re-pose's acceptance test needs a trustworthy read, so the instrument is fixed before the re-pose. The reason is not that anchors render through it.

**The CH09 proof frame** for the fixed wording is expected to be more turned than her current anchors (23–25°) and her hero (15.6°). That is fine for proving the wording, but it is **not like-for-like against her current anchors**; the anchors catch up after the re-pose.

**`anchors.py` records yaw (added 2bf06f2).** Before this it measured yaw only to rank profile shots and never wrote it.
- Every kept anchor row in `anchors.json` now carries `yaw` (signed degrees, insightface `pose[1]`).
- `ROTN_ANCHOR_OUT=<lab path>` renders into a lab dir, so a proof or re-pose trial leaves the live anchors and portraits alone.
- **Proven on one anchor:** CH09 face-34, live lock, seed 7010. Passes gate 0; face model 30; **yaw 22.2°**; ArcFace 0.586 (`agecheck/run2/yawproof/`).
- The proof anchor is still short of 30°, the same as her live face-34 (22.9°). Wording through `anchors.py` does not reach three-quarter, which is why the re-pose uses a skeleton.

**Identity bars for re-posed anchors (owner rev, 2026-12-12).** ArcFace is measured against her approved hero crop. A re-posed anchor must pass all three bars below, plus yaw 30–45° and gate 0.

1. **Floor 0.55, hard.** Nothing below it is ever kept.
   - 0.55 is `anchors.py`'s search-stop threshold, not a quality bar. The live face-34 low is 0.554, so 0.55 alone would admit an anchor worse than every existing one.
2. **Target: the live median for that shot.** That is 0.657 for face-34 and 0.649 for body-34 (all 34 live anchors).
   - An anchor between the floor and the target is retried once.
   - If it lands in that band twice, it is kept and logged **identity-marginal**.
3. **Per-anchor, like-for-like:** a re-posed anchor must also **beat its own live counterpart's ArcFace**, the same principle as the age bars.
   - Below its own baseline it is retried, even when above 0.55.
   - After two tries still below its own baseline, it is **held and reported, not kept**.

**Exceptions: the two live body-34 anchors under 0.55 (owner rev 2, 2026-12-12).**
- **CH14 Rutu body-34, 0.539** (seed 7043).
- **CH27 Pushpa body-34, 0.523** (seed 7045).
- For these two only, the floor is their own live value, and **they carry the yaw allowance from the start**, whatever the eight-pair measurement finds. A documented pass at their live value with the yaw recorded beats a held anchor.
  - Their bar is `live value − rate × yaw gain`. The rate is the measured slope if the measurement adopts an allowance, otherwise 0.002 per degree (the 0.02-per-10° threshold).
  - Neither is in the first eight, so the rate exists before they render.
  - If either is held on the flat rule before the allowance is set, it is re-run under the allowance, not logged held.
  - **Lower stop 0.50, adopted (owner, 2026-12-12).** It is `verify.py`'s existing HERO bar. Where the stop and the allowance disagree, **the higher bar wins**. With a 15° allowance: CH27 0.523 − 0.030 = 0.493, so the stop binds at 0.50; CH14 0.539 − 0.030 = 0.509, so the allowance gives 0.509.
- **CH09, both re-posed anchors (granted by the owner, 2026-12-12).** Same grounds as CH14 and CH27: known-marginal before the re-pose, with numbers (live hero 0.513; face-34 0.569 at 22.9°; preview 0.503 at 30°).
  - From the start, the 0.50 stop plus an allowance replaces both the 0.55 floor and the flat per-anchor rule. Her bar is `max(0.50, live − fitted rate × yaw gain)`: face-34 live 0.569, body-34 live 0.627.
  - **Rebuild trigger, pre-committed.** The exception only clears her face-34 at a fitted rate of 0.097 per 10° or steeper; her own preview is 0.093. The trigger reads the eight-pair least-squares slope, whether or not the cast adopts an allowance.
    - Under 0.097 per 10°: she goes to the older-base rebuild (as CH11 R4). **Both** anchors, face-34 and body-34, are skipped for cause together, not argued per anchor at the time: body-34's prediction carries the face rate into a body shot, which is not shown, so it is softer than face-34's. Both are logged `held_skipped` (open, queued for rebuild), and **both count toward the 11-of-63 stop**.
    - At or above it: the tries run at 30–31°, for the data point. A pass is not expected: her clear window is 30.0–30.3°, narrower than pose control (about a degree).
  - **Superseded for CH09 (owner, 2026-12-12 03:50): the trigger is moot for her.** Her rebuild is decided on other grounds: an older-base rebuild, **an age job only** (owner, 2026-12-12 03:55: with the v1 expression rule her 4 is no longer a block; the rebuilt lock must still hold at least her live 4). See PILOT.md, "Expression bar decided". Both anchors are logged `held_skipped` now, before any re-pose render: they count **2 toward the stop at 11**, so 8 more held anchors are allowed before the 11th stops the run. Her two re-pose tries run on the new base, not this lock. The rows are in `handoff/agecheck/run2/repose_rows.jsonl`, checked by `repose_check.py`.
- Close to the floor, kept and not excepted: CH07 face-34 0.554, CH33 body-34 0.555, CH29 body-34 0.557.

**The yaw/ArcFace conflict: resolved by measurement, not by relaxing (owner, 2026-12-12).** ArcFace is trained mostly on frontal faces, and every live counterpart is near-frontal (that is the defect), so rule 3 may penalise the turn itself.

- **The first eight re-posed anchors:** CH00, CH01, CH02 and CH03, both three-quarter anchors each (cast order among the 29 two-anchor characters; CH14 and CH27 are not among them).
- **Each pair:** the re-posed anchor against its live counterpart, same character, same seed (the live anchor's seed), same lock. Recorded per pair: live yaw, re-posed yaw, yaw gain; live ArcFace, re-posed ArcFace, ArcFace drop.
  - The re-pose also carries the both_neg prompt, so one render per pair at the same seed, same prompt and no skeleton is added as a control. It splits the prompt's effect on ArcFace from the pose's. Reported beside the pair; the decision uses the pair, as ordered.
  - **Prompt-confounded pairs are excluded (owner, 2026-12-12).** If the control's ArcFace differs from the live counterpart's by more than 0.02 (**raised to 0.06 by the owner, 04:25: see below**), the prompt alone has moved identity. That pair is reported as prompt-confounded and left out of the fit. If that leaves fewer than eight in the fit, the count is reported with the result.
  - **Yaw reference changed (owner, 2026-12-12 04:10): a skeleton-posed frontal frame at identical framing.**
    - **Why.** The CH09 proof frame showed that a change of framing alone, at the same yaw, costs 0.06–0.10 ArcFace (front against half-body 3q, yaw 15–21° on both). That is three to five times the 0.02 limit. A fit that compares frames differing in framing and turn together cannot separate the two, and would come back empty or wrong.
    - **The new control.** The same skeleton scale and placement, same shot, same seed, same prompt and same lock as the re-posed anchor, with the head and shoulders posed frontal. Yaw is then the only intended difference.
    - **Fit inputs per pair:** drop = control ArcFace − re-posed ArcFace; gain = |re-posed yaw| − |control yaw|, both measured by the yaw instrument.
    - **Framing match, pre-registered.** Between the control and the re-posed frame, the face-box height is within 5%, and the face-box centre is within 5% of the frame's width and height. Checked on every pair, two tries. Superseded at 04:25: the fallback is a low-yaw skeleton control, and two consecutive failing pairs stop the run (below).
    - **The prompt-confounding check stays on the no-skeleton control.** Its job is to split the prompt's effect from the pose's, against the live counterpart. The skeleton control cannot do that: against the live anchor it differs by prompt, skeleton and framing at once, so it would exclude nearly every pair, the failure this change exists to avoid. **Each pair is therefore three renders: re-posed, skeleton frontal, and no-skeleton.** Flagged for the owner to confirm, since the order said "change", not "add".
    - **Note on the premise.** As defined above, the no-skeleton control is the same shot and seed as the live counterpart, with a different prompt. It does not differ from the live anchor by framing by design. Where framing does enter is the pair itself: the skeleton render against the freely drawn live anchor. The new reference fixes that.
    - **Confirmed (owner, 2026-12-12 04:25): three renders per pair, re-posed, skeleton frontal and no-skeleton. Neither control substitutes for the other.**
    - **The skeleton frontal is framed to the re-posed frame, not to the live anchor.** It is built from the re-posed skeleton: same neck point, same shoulder width, same head size, with only the head and shoulder rotation set to frontal. Yaw is the only difference.
    - **Prompt-confounding threshold raised from 0.02 to 0.06 (owner).** Framing alone costs 0.06–0.10, and the no-skeleton control is freely drawn, so 0.02 would exclude on framing and mislabel it as prompt. 0.06 is the measured framing floor.
      - **Consequence:** a prompt effect under 0.06 is not detected and enters the fit.
      - The owner reads the proof frame's 0.627 and 0.670 against CH09's live face-34 0.569 as a sign the prompt is clean, so exclusions should be rare and real.
      - **That comparison is not like for like.** The proof frame was `verdict.py`'s half-body 3q at seeds 1020 and 1520, yaw 15–18°, with both_neg plus the new wording. Her face-34 is a different shot, at its own seed, yaw 22.9°, with the live prompt. Shot, seed, yaw and wording all differ, and lower yaw and a different framing both move ArcFace. It is consistent with a clean prompt, not a test of one. **The first pair's no-skeleton control is the test.**
    - **Fallback if the framing match fails (owner): a low-yaw skeleton control at 10–15°, not a raised threshold.** It replaces the "threshold rises above 0.10" fallback above. Gain is then measured from the control's own yaw.
      - Per pair: frontal try 1, frontal try 2, then low-yaw try 1, low-yaw try 2.
      - **A pair fails the framing match only if all four miss.** That is my reading of the order, flagged.
    - **Stop rule (owner): two consecutive pairs that fail the framing match stop the run, with a report.**
- **The test:** a least-squares fit of drop on yaw gain over the eight.
  - **Tracks:** slope above 0.002 per degree (0.02 per 10°) **and** Pearson r ≥ 0.62 (one-sided p < 0.05 at n = 8). Then rule 3 gets a **yaw allowance**: the anchor's bar is `live ArcFace − slope × yaw gain`. The 0.55 floor stays absolute (the higher bar wins), and the measured rate is logged.
  - **Uncorrelated** (r < 0.62): rule 3 stands as written, and a drop is a real identity regression. Logged.
  - **Correlated but at or under 0.002 per degree:** rule 3 stands; the rate is logged as within tolerance.
  - The target (rule 2) is not adjusted by this test.
- **During the first eight**, rule 3 is flat. If an allowance is then adopted, any of the eight held on the flat rule is re-scored against its allowance bar (same frames, no re-render).
- **The eight pairs are reported before the ninth anchor renders.** Step 5's batch stop of 8 enforces this. The decision is then applied without waiting, per the owner's self-correction order.

**Every re-posed anchor row names the rule it was scored under: a required schema field (owner, 2026-12-12).** `pipeline/tools/agecheck/repose_check.py` validates every row; the re-pose acceptance step runs it.
- Required fields: `character`, `anchor`, `rule`, `state`, `arc_live`. Rendered rows also need `yaw`, `yaw_live`, `arc`, `bar`, `gate_ok`, and `rate` unless the rule is flat. A `held_skipped` row also needs `reason`.
- `rule` is one of three; the higher bar wins inside each. Gain is `|yaw| − |yaw_live|`, floored at 0:
  - `flat`: `max(0.55, live)`;
  - `cast_allowance`: `max(0.55, live − rate × gain)`;
  - `exception`: `max(0.50, live − rate × gain)` (CH09, CH14, CH27).
- **Owner, 2026-12-12 (after the first pairs): the allowance becomes control-based.** `bar = max(floor, control − rate × gain)`, where the control is a skeleton frontal render of the same anchor at the re-posed frame's framing, gain is measured from the control's yaw, and `offset = control − live` is reported beside every row as the skeleton's own cost.
  - **The floor stays on top, higher bar wins.** The deployed render is a skeleton render, so the skeleton cost is real.
  - At offset 0 the formula reduces to the old one, so a skeleton fix is validated by the offset going to zero.
  - **Consequence: at the measured offsets of −0.017 to −0.056, an anchor with live 0.60 has a control of about 0.55 and sits on the floor at zero turn.** The ladder is unrunnable until the offset is near zero.
  - **One control render per ladder anchor:** about 63 minutes across the 63 anchors.
  - `repose_check.py` takes this rule when the ladder is next run; it is not changed yet.
- **Retry cap (owner, 2026-12-12):** a retry's turn may not exceed 1.5× the base turn. At the cap there is no retry, recorded "no retry, cap", as at the band edge ("no retry, band edge"). Every pair records why it had or lacked a retry (`pairs.py`, 4757480).
- **Skeleton and calibration (owner, 2026-12-12, after run 4):**
  - Both shots draw the full skeleton with no ankle clamp, legs dropped, arms kept, at the face's own scale. On body shots the torso carries the turn; head and neck alone did not turn the head (run 4, a recorded negative).
  - A calibration passes only if every turn reads, turn 25 reads at least 10°, and 25 < 40 < 55 strictly. Flat or non-monotonic stops before any pair.
  - Face-34 at CH00's seed reading 19.2/32.0/39.5 is the reproducibility baseline.
  - A character whose crop is far from the batch's (CH02, face share 0.305) gets her skeleton placed for a 0.22 face share and her own calibration before her pairs.
  - A negative target takes the mirrored turn of the positive one.
- **The rate fit and the body probes (owner, 2026-12-12, after run 7):**
  - Old-scale pairs (skeleton scale 1.0, runs 3 and 6) stay in the fit for the rate, with their offsets marked provisional. Control and re-posed share the skeleton's scale, so size cancels in the rate; only the offsets were contaminated. They sit in `carried.jsonl`: in the fit, never resumed, never counted as held. CH00 face (0.022 per 10°) and CH01 face (0.018) are the highest rates measured, and the conservative cast figure needs its source in the fit.
  - Body probe escalation, decided in advance: if turn 60 fails, turns 65 and 70 are probed once. If those fail, body pairs come out and the fit is face-only. No fourth probe without a decision.
  - CH01 body is expected dead (19.7° at turn 50 at the old scale, about turn 85 at the new one, near profile). No probe is spent on it.
  - CH02's second calibration seed is a method test, not a deploy test: her age reads 41–42, 13 years over target, so she does not ship whatever it gives.
  - The size test records the ratio even when the 8 px floor, not the 5%, decides it (`size_floor_applied`).
- **After run 8's probe (owner, 2026-12-12):**
  - The coverage expectation was backwards. Coverage rose as the head went frontal (0.62 at turn 55, 0.69 at 60): frontal shows more outfit. Coverage and yaw anti-correlate at the cliff, so coverage cannot guard it.
  - The cliff is CH00's own. CH03 body-34 at turn 50 at the same scale read 35.2°, in band. Turnability is per character, not a property of the method.
  - **Rule: body pairs run only where the character's own body calibration passes, her probes at that seed and scale included. No per-character escalation** (`pairs.py` `own_body_cal`; a skipped pair is listed in `fit.json` under `skipped_body`).
  - CH00 body-34 calibration at the new scale is recorded non-monotonic: 15.7, 20.9, 24.8, 1.9, 0.3 at turns 25, 40, 50, 55, 60.
  - Turns 65 and 70 are probed once, with low expectation (the head/torso gap at 70 is 21°). If both fail, CH00 body is out and body pairs stay for the characters that turn.
  - CH02 is closed: three seeds, the same shape. A method test (her age reads 41–42). No fourth seed.
  - Age reads are noisy at deep turns (31 and 29 at turns 55 and 60, where run 5 read 27). A single deep-turn age read is not reliable.
  - The fit's body contribution is thin (CH00 body dead, CH03 body prompt-confounded). Face carries the rate, so the carried old-scale pairs matter more.
- **After CH00 face-34's re-run at the new scale (owner, 2026-12-12):**
  - **The scale fix is validated.** CH00 face-34's offset is +0.001: at true size the skeleton costs nothing at 0°. This is the validation the fix was for.
  - **The rate depends on the scale.** Same character, same shot: 0.022 per 10° at scale 1.0, 0.032 at 1/1.2. The old rate was understated by about 45% from scale alone, so carried pairs are biased low for the rate, not only provisional in offset.
  - **The fix still helps on net.** At 37.5° the old figures predict live − 0.1325 and the new ones live − 0.121. Against the 0.55 floor for her live 0.646, that is a fail by 0.037 (old) and 0.025 (new). She read 0.538 (drop 0.108), better than predicted and still 0.012 under the floor.
  - **The rate is now binding and rests on one pair.** No cast rate is set on it; wait for CH01 face. `fit.json` carries `cast_rate_per_10: null` until the owner sets it.
  - **Carried pairs are for the spread, not the pooled rate.** They are the only data for CH01 face and CH00 body at all. The pooled figure is new-scale only (`pooled_new_scale_per_10_not_a_rate`); the one with carried pairs is labelled a floor (`pooled_with_carried_per_10_floor`).
  - **Re-pose target 30°, not mid-band** (superseded after run 8: target 33, see below). At the new rate the cost is 0.096 at 30° against 0.12 at 37.5°; for CH00 face-34 that is a coin flip on the floor rather than a 0.012 fail. 30 is in band. Applies to step 5. The measurement pairs keep 37.5 so their rates stay comparable.
    - Flag: a 30° aim sits on the band's edge, so yaw scatter puts about half the first tries under 30°, and those go to the retry.
  - The 65/70 probe no longer gates anything: CH00 body is likely dead regardless, and the per-character rule covers the others. It runs once as ordered.
- **After run 8 (owner, 2026-12-12):**
  - **Cast rate 0.032 per 10°**, from two new-scale face pairs, 1.3× apart (CH01 0.025, CH00 0.032).
    - It was chosen because it is permissive. It over-predicts the drop below the target: CH01 lost 0.001 at 29.3° against a predicted 0.094.
    - Over-prediction lowers the control-based bar, so its errors are false keeps. Those are cheaper than false holds, which burn the 11-stop.
    - **The model is linear and calibrated only at the target; below it, it over-predicts.** The rate derives entirely from pairs that were held.
  - **The data is a shelf, then a cliff, not a line.**
    - CH01: first try 0.567 at 29.3° against a 0.568 control, a drop of 0.001. Her retry read 0.484 at 35.2°, a drop of 0.084.
    - CH00: flat to 35.2° in run 3, then 0.109 at 34.4° in run 8.
  - **Run-to-run spread on CH00 is 0.036 at about 34.5°** (0.073 against 0.109), three times her 0.012 margin. A single draw cannot resolve a pass.
  - **Target 33°, not 30°.** At 30° half the tries miss low and the retry overshoots onto the shelf.
  - **Yaw cap 38°.** Past it CH00 read 0.538 and CH01 0.484. The band is now 30–38.
  - **The retry is a re-draw:** same turn, new seed (the live seed + 1000). It is a reseed, not a yaw effect. Both draws are recorded; the pair uses the best in-band draw and records the selection effect (`pairs.py`; the ladder takes the same rule).
  - **The CH00 face-34 offset is accepted as an upper bound.** The control came out 5.8% large and reads high, so the true offset is at or below +0.001, and the skeleton's cost is zero or better. `offset_bound` is recorded per pair: "upper" when the control came out larger than asked and failed the size test, "lower" when smaller.
  - **The seed effect is the body finding.** Seed 7040 fails at turn 55 at both scales (2.7 and 1.9), while seed 7041 read 34.0 there: 32° of yaw from the seed, against a 3° retry step. A body calibration measures one seed draw, so a single-seed calibration is a coin flip and the own-calibration rule a seed lottery.
    - **Body calibration becomes two-seed and runs after the face ladder.** No body pairs before it. **Body is parked.**
  - CH00 body is out (15.7, 20.9, 24.8, 1.9, 0.3, −0.8, 4.3 at turns 25–70; coverage also fails at 70, 0.315). CH02 is closed (three seeds, a method test).
  - The scale factors 1.45 (CH00 face) and 1.40 (CH01 face) are recorded and not applied.
  - **Next: the face ladder** (target 33, cap 38, re-draw retry, both draws recorded, one control render per anchor).
    - **Expect an early stop.** All four true-scale pairs were held. If the ladder holds at that rate it stops at 11, which is the stop working.
- **The validator fails loudly (exit 2), as `proof3q.py` does, when:**
  - the rule, state or any required field is missing, or the rule or state is unknown;
  - the bar does not match its rule's recomputation;
  - the state contradicts the numbers.
- A number without its rule is not read.

**Anchor states.**
- `kept`.
- `held`: a closed hold, two tries still under the bar.
- **`held_skipped`** (owner, 2026-12-12): skipped for cause, e.g. CH09's rebuild trigger. It did not clear, so it is logged held with the reason "skipped for cause", not a failed try. It stays **open and queued for rebuild**: a third state, not a closed hold.
- `frontal`: yaw under 30° after two tries; logged, not held.

**Held-count threshold: 10 of 63.** `held` and `held_skipped` both count: the stop is anchor-level, and a skipped anchor still did not clear. Otherwise a flat fitted rate could skip most anchors and the counter would never move. Anchors logged frontal and gate failures do not count. `repose_check.py` exits 3 on the 11th.
- If the 11th anchor is held, the rule is over-tight, not the anchors. **Work stops** and the count is reported before anything continues.

**Pilot identity comes from the checks, not the frames.**
- The pod's `verdict.py` copy (used by the pilot) predates the `arc` field, so pilot frames carry no ArcFace.
- The pilot's identity dimension is `verify.py` (face bars: `locked`, with mean, min and hero ArcFace over 12 test renders) plus `idcheck.py` (body, neck, expression, age: `accepted`).
- A missing `arc` field is never read as a pass.
- **CH33 reads marginal by construction.** Her body-34 anchor is 0.555, already marginal before any frame renders. If her pilot identity dimension reads marginal, that is reported as expected, not as a drop or a pilot failure.

**Proof-frame bar (fixed `verdict.py` wording, CH09 3q): two parts, both judged.**
- **Yaw 30–45° and ArcFace ≥ 0.55 (floor), reported against the 0.657 target and her front frame's ArcFace.**
- If it turns but falls under 0.55, the wording buys angle at the cost of the face. It is not used alone, both numbers are reported, and the work holds for the skeleton.
- Outside 30–45°: the yaw is reported, and the work holds.

**Single-shot lab trials.** `anchors.py` with `ROTN_ANCHOR_OUT` and one shot no longer exits 3 ("incomplete set"). It writes the row to `anchors-partial.json`, logs that the incomplete-set exit was suppressed as expected, and exits 0. Live runs (no `ROTN_ANCHOR_OUT`) keep exit 3, so a real set cannot ship without a shot.

**Which tool renders what.** The anchors themselves render through `anchors.py`, not `verdict.py`.
- `anchors.py` already leads with "three-quarter view" and has no camera clause, yet 29 of 34 characters still drew frontal three-quarter anchors. That is why step 5 holds the pose with a skeleton.
- `verdict.py` is the lens the re-posed characters are **scored** through, so its fix still comes first.

**Pod.** It is deleted when the pilot closes, as ordered. A pod is created again for the re-pose, at the same rate.

### Step 5: anchor re-pose, target 30–45°

- **Target 33°, yaw capped at 38°, retry is a re-draw (owner, 2026-12-12, after run 8).** It supersedes the 30° target. The face ladder runs first; body is parked. See the rulings above.
- **The face ladder (owner, 2026-12-12, about 07:25):**
  - 32 face-34 anchors: every one under 30°, without CH02. CH09 is skipped while her row is held_skipped.
  - Kept anchors stay in the lab. They are installed as a set after approval and after an age pass, never mid-run, because the bar is measured against live.
  - The bar is max(0.55, control − 0.0032 × gain); CH09, CH14 and CH27 use 0.50. **The floor binds below control 0.656**, so for most of the cast the rate does not matter.
  - CH09 keeps her 30–31 conditional.
  - The first three anchors are the seed-identity test: a re-draw that recovers under 0.005 means the re-draw is one draw.
    - Second purpose (owner, after the age calibration): does the seed move age as well? If identity is stable and age is not, two draws are kept for age after the identity re-draw is dropped.
  - CH14 and CH27 take the 0.50 exception bar (owner: floor-bound at the stop, likely early holds).
    - Correction, from their live ArcFace, assuming each control reads near its live anchor: CH14 (live 0.566) is floor-bound at 0.50 with 0.066 of room. CH27 (live 0.650) is rate-bound: her control term beats 0.50 above about 0.606, so her bar is near 0.544.
    - The tightest anchors are under the 0.55 floor rule: CH07 (live 0.554, 0.004 of room), CH33 (0.024), CH08 (0.026), CH01 (0.036), CH22 (0.039).
    - Of the 31 ladder anchors run, 17 are rate-bound if the control is near live (16 above 0.656, plus CH27 under the exception rule); the other 14 are floor-bound.
  - Runner: `pipeline/tools/agecheck/ladder.py`, `handoff/agecheck/run2/ladder-run.sh`.
- **Ladder rulings after the seed test (owner, 2026-12-12, about 07:40):**
  - **Third draw.** Anchors with under 0.04 of room get a third draw at the same turn, seed + 2000, and are judged on the mean of three, not the best of two. All three draws are logged. It applies to four: CH07, CH33, CH08, CH22. CH01 is closed frontal.
    - A third draw more than 0.05 from the mean of the first two: logged draw-unstable and held, whatever the mean.
    - A best-of-two over the bar whose mean of three is under it: held, not kept.
    - CH07 is a predicted hold (0.004 of room). Its row says so; it is logged as predicted and the run continues.
  - **Kept is not installed.** Every kept anchor is the better of two draws, so the kept set's ArcFace is optimistically biased (the seed swing on CH00 was 0.038, about 35% of its 0.109 turn cost). The install pass re-renders and judges on the mean; an anchor under its bar on the mean is not installed even though it was kept.
  - **Install age pass.** Ladder ages are prompt-inflated (about +5 years on average). The install pass renders with the live prompt and compares like-for-like against the live read; the ladder's raw age is not the comparison.
  - **Held count.** At 8 of the 10 allowed (held and held_skipped, as repose_check counts them), the ladder stops (exit 9), reports and waits.
  - **Yaw diagnostic.** Every anchor logs its draws' yaw against the new-scale pair's yaw for the same anchor where a pair exists, read at the ladder's turn (the pair's draws interpolated, or extrapolated from two turns). If the ladder reads more than 3° under the pair on two of the first three anchors after a restart: stop (exit 10), report, re-derive the rate. Every anchor also logs its miss from the 33° target.
    - Only CH00, CH01 and CH03 have new-scale face pairs, and all three are done. The diagnostic therefore records nothing for any anchor still to run, and its stop cannot fire.
  - **Not restarted at first (see PILOT, "The ladder stopped").** At the same turn the ladder matched the pairs within 0.7° on all three; the aim is character-specific.
  - **The diagnostic is inert (owner, 07:50).** No new-scale pair remains for any anchor still to run. It stays in code for the record.
- **Re-aim adopted, with guards (owner, 2026-12-12, about 07:50).** The ruling "the retry is a reseed at the same turn, not a yaw effect" is **superseded**. The proportional form assumes a line through the origin, which two points can't prove; a one-step correction bounds the error.
  1. Re-aim only when draw 1 is outside the 30–38 band. An in-band draw 1 that needs a second draw gets a plain reseed at the same turn (the old ruling, where it applies). So do a gate-0 loss and the seed test.
  2. The re-aimed turn is turn × 33 / |yaw of draw 1|, capped at 60. A turn over 60 is clamped and logged.
  3. Draw 1 yaw under 15: the estimate is unreliable, so a fixed +10 turn bump is used instead, and logged.
  4. The control takes the used draw's seed and is framed to it; the row records the used draw's turn. The control itself stays frontal (or the 12° fallback): it is the reference.
  5. The mean is over in-band draws only. Out-of-band draws are logged, not averaged in.
  6. On the four tight anchors, the third draw re-aims from whichever draw landed nearest the band, with the same guards (at that draw's turn when it is in band).
  - Draw 2 still outside the band on a non-tight anchor: held, with no second correction. Under 30 is now held too (hold_reason under_band_after_reaim), not frontal.
  - A re-aim that overshoots past the cap: held on the turn, with the overshoot and the turn used logged (over_cap_after_reaim).
  - Draw 2 outside the band on a tight anchor: the third draw re-aims from the nearest draw.
  - Restarted from CH04 at 07:54 on a9bfada. CH04's lost draw is redone.
- **Hold types, the frontal tripwire, guards 7 and 8 (owner, 2026-12-12, about 08:00):**
  - Under 30 after the re-aim is held, typed. CH01 stays free: she predates the re-aim.
  - Every hold row carries a type, and all count toward the 8. The report at 8 breaks them down by type, because a rebuild needs to know which.
    - hold:cap: over 38.
    - hold:frontal: under 30 after the re-aim.
    - hold:identity: in band and under the bar, including a mean of three under it, and coverage under 0.45.
    - hold:draw-unstable: an in-band third draw more than 0.05 from the mean.
    - held_skipped rows (no row to score: CH09's two, gate 0 losing every draw, or no framed control) keep the type hold:skipped.
  - Rows written before the typing are typed from their yaw: CH03 is hold:cap and CH04 is hold:frontal.
  - **An in-band re-aimed draw under the bar is hold:identity: the re-aim worked and identity didn't.** That is the result the ladder is for, not a re-aim failure.
  - **Frontal tripwire.** Three hold:frontal in the first five anchors from the restart (CH04, CH05, CH06, CH07, CH08) means the re-aim is under-correcting, not that the cast is bad. The run stops before the 8-stop (exit 11), reports and waits.
  - **Guard 7.** A re-aimed turn under 20 is floored at 20, and the floor is logged. Without it, a draw 1 far past the band on a high-rate character would send the turn below 20.
  - **Guard 8.** If draw 1's yaw is unreadable, draw 2 is a reseed at the same turn, logged unreadable, with no re-aim (the formula has nothing to divide by).
  - **Logged on the row:** every draw's turn and aim, the re-aimed turn and draw 1's turn, so the rate can be back-computed later.
  - **Control: frontal, confirmed.** A frontal head, framed to the re-posed frame; the row records the used draw's turn. A turned control is not a control.
  - Supersession of the reseed ruling: confirmed complete.

- **63 anchors in all.** 29 characters re-pose both three-quarter anchors. Five re-pose one:
  - face-34 for CH10, CH17, CH21 and CH32;
  - body-34 for CH28.
- The pose is held by a skeleton at the target angle (the pose-control tooling already in the repo), because wording alone did not turn these locks.
- A candidate is kept only if its measured yaw is 30–45° **and** it passes gate 0.
- Two tries per anchor. Still under 30° after two: logged as frontal, not blocked. A gate failure is re-posed again; it is not counted as frontal.
- This step uses the same checkpointing as the retrain: per character, the cap, and a stop per batch of 8.
- **CH09 re-pose target (owner, 2026-12-12):** if her proof frame's three-quarter ArcFace lands under the 0.50 absolute stop, both her re-posed anchors target **30–31°**, both tries at the bottom of the band. Her expected outcome is two holds (face-34 on the floor, body-34 on the flat per-anchor rule), counting toward the 11-of-63 stop. Whether she joins the CH14/CH27 exception list is an **open owner decision**. The escape hatch is an older-base rebuild (as CH11 R4), named, not decided. Preview figures are in `agecheck/run2/PILOT.md`.
- The first batch of 8 is CH00–CH03. At that stop the eight yaw/ArcFace pairs are reported and the allowance decision applied before anchor nine. The held-count threshold (10 of 63) is checked after every anchor.

### Step 6: re-gate, then re-score

- Gate 0 runs on every re-posed anchor. A failure goes back to step 5.
- Then face-model age and yaw on all 8 anchors. A read below 28 is flagged to the owner and held, as in step 4.
- **Superseded for skeleton renders (owner, 2026-12-12, after run 8):** the skeleton is not age-neutral, so until an age calibration exists a re-posed anchor's 28-target read is recorded and flagged, not held. Gate 0's clearly-adult check is unchanged and still deletes any failing image.

### Step 7: clothed verdicts

- CH09 is done. CH11 is decided by the ladder, or by R4 if both attempts fail. That leaves 32, in batches of 8.
- Four frames each, using the step-3 wording, sent unlabelled.
- The owner writes each verdict, recorded verbatim.

## Files and gates

- Plan: this file. Records: `handoff/agecheck/run2/VERDICTS.md`, `LADDER.md`, `PILOT.md`.
- Gates, each failing loudly rather than defaulting:
  - gate 0, `pipeline/scripts/common.py` (`Gate.check`), on every frame;
  - `pipeline/tools/agecheck/proof3q.py`, the proof frame's two-part bar with the front control;
  - **`pipeline/tools/agecheck/repose_check.py`**, every re-posed anchor row (rule field, bar, state) plus the 11-of-63 breaker. It runs before any anchor is kept.
  - `pipeline/tools/agecheck/retrain_batch.sh`, the retrain checkpoint, manifest and cap.
- Tools: `pipeline/tools/agecheck/verdict.py` (the yaw instrument), `yaw_inventory.py`, `r3_captions.py`; `pipeline/scripts/anchors.py`, `verify.py`, `idcheck.py`, `common.py`.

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
- **Prompt aging, a live track above the ladder (owner, 2026-12-12, after the age calibration):** the prompt is the ager, not the skeleton.
  - With the same prompt, CH00's no-skeleton render reads 46 against her live 34: 12 years from the wording. Across 11 pairs the prompt adds 5 years on average (1 to 12).
  - Every live anchor already carries it, so it moves the bar's reference. **Open question, above the ladder.**
- **Age on skeleton renders, its own track (owner, 2026-12-12; corrected after the age calibration):**
  - Superseded premise: "the skeleton adds 7 years and every anchor fails age on a skeleton render" is wrong. Against the same prompt, the skeleton takes 8 to 13 years off CH00 at zero turn; across 11 pairs it takes 2 off on average.
  - The turn's age cost is character-specific, not a cast constant: CH00 −13, CH03 +1 to +3, CH01 0 to −3 (−2.7 on average, −0.85 per 10°, mostly CH00).
  - The same pair's two draws differ by 4.4 years on average, up to 14, so single reads cannot be corrected to better than a few years.
  - **The 28-target read on skeleton renders stays recorded, not gated.** It blocks nothing today.
  - **The age pass before install needs several draws per kept anchor**, not one read.
  - **Gate 0 is unchanged:** every render, skeleton or not, still passes its clearly-adult check, and an image that fails gate 0 is deleted, never sent. A ladder anchor kept under this ruling carries its age read, unverified against 28, until the age calibration exists.
- **Cast age, its own track (owner, 2026-12-12, after run 7):** CH01 reads low, CH02 high (41–42) and CH03 low, all in the first four characters, with no pose involved. This is cast-level, not per-character noise, and bigger than the pose work. Open: how the cast's age reads are brought to the 28 target. See `open_questions.md`, Unresolved inconsistencies, Age.
