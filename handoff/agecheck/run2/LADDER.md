# CH11 Nishitha: clothed age ladder (2026-12-11)

All clothed. This is a cast fix, not a gate fix. No nude frame has been rendered and none will be.

**Clear rule (owner, 2026-12-11).** A rung clears only if both hold:
- the classifier passes;
- the face-model read is **≥ 28**.

Reads of 28–31 clear with a documented residual. A read of 32 or more is a full clear.

**Settings for every frame on every rung:**
- Live hub checkpoint and pipeline: RealVisXL V5.0, DPM++ 2M karras, 32 steps, CFG 5, 1024×1536, lock weight 0.85.
- Hero prompt from `candidates.py`; only the subject slot changes.
- The same four frames: front and three-quarter, at seeds 1009 (the hero seed) and 1509.

**Why the comparison is valid.** Rendering is deterministic. R1's front frame on seed 1009 reproduced the sweep's `both_neg` frame on seed 1009 exactly (face model 23, face 0.175). So any difference between R3b and R1 on the same seed and view comes from the lock alone, and the lock differs only in its captions (see R3a).

## Live hero (delta base)

| Item | Value |
|---|---|
| Age-slot text (hero prompt and all 72 live training captions) | "adult Vietnamese woman age 24, in her mid 20s, with Vietnamese facial features" |
| Hero image | `cand-1009.png`, seed 1009 |
| Live lock | `hub/characters/11-nishitha/lora/rotn11.safetensors` = `work/lora2/lora-11.safetensors`, sha 2714dfd9…; metadata `ss_seed` 42, 8 epochs, lr 1e-4, dim 32 |
| Face-model read of the hero (measured 2026-12-11, `anchor_scores.json`) | **22** |
| Classifier on the hero | frame 0.0384, face 0.2906 |

The age slot does not hold the winning string, so R3b is not a no-op.

**Is the slot shared across all 34?** **Yes.** The slot is `subject()` in `common.py`, which builds every character's captions and prompts. This ladder edits only CH11's lab copy (72 captions). If the cast fix were adopted, it would be **34 edits**. None has been made.

## Ladder

| Rung | Attempt | String (subject slot) | Extra negative | Pose | Lock | Frame | Face model | Δ vs live hero (22) | Classifier face / frame | Clears? |
|---|---|---|---|---|---|---|---|---|---|---|
| R1 | 1 | adult Vietnamese woman in her early thirties, with Vietnamese facial features, mature face, defined jaw, no baby fat | child, teen, baby face, youthful | hero framing | live | front 1009 | 23 | +1 | 0.175 / 0.011 | no (<28) |
| R1 | 1 | same | same | hero framing | live | front 1509 | 24 | +2 | 0.053 / 0.010 | no |
| R1 | 1 | same | same | hero framing, 3q wording | live | 3q 1009 | 26 | +4 | 0.043 / 0.009 | no |
| R1 | 1 | same | same | hero framing, 3q wording | live | 3q 1509 | 23 | +1 | 0.033 / 0.015 | no |
| R2 | — | — | — | — | — | — | — | — | — | **not applicable**: CH11 has no photoreal skeleton pin; the shared pin is an anime pose skeleton and she is not on it |
| R3a | log | slot exists (`subject()`); seed and recipe pinned; `train.sh` and `set2.py` unchanged since 12-10 | | | | | | | | log line, not a rung |
| R3b | 1 | both_neg (R1 string) baked into the 72 training captions | at render: R1's | same as R1 | lab `age-r3a` | front 1009 | 23 | +1 (vs R1 0) | 0.083 / 0.017 | no |
| R3b | 1 | same | same | same | lab `age-r3a` | front 1509 | 23 | +1 (vs R1 −1) | 0.066 / 0.017 | no |
| R3b | 1 | same | same | same | lab `age-r3a` | 3q 1009 | 22 | 0 (vs R1 −4) | 0.079 / 0.014 | no |
| R3b | 1 | same | same | same | lab `age-r3a` | 3q 1509 | 23 | +1 (vs R1 0) | 0.044 / 0.008 | no |
| R3b | 2 | "adult Vietnamese woman with Vietnamese facial features, youthful-looking face, soft rounded cheeks" in the 72 captions | at render: R1's (negates the age words, not the shape words) | same as R1 | lab `age-r3b` | front 1009 | 23 | +1 (R1 0, a1 0) | 0.062 / 0.009 | no |
| R3b | 2 | same | same | same | lab `age-r3b` | front 1509 | 24 | +2 (R1 0, a1 +1) | 0.047 / 0.012 | no |
| R3b | 2 | same | same | same | lab `age-r3b` | 3q 1009 | 22 | 0 (R1 −4, a1 0) | 0.075 / 0.011 | no |
| R3b | 2 | same | same | same | lab `age-r3b` | 3q 1509 | 23 | +1 (R1 0, a1 0) | 0.041 / 0.012 | no |
| R3b | 2-diag | same lock | R1's + "soft rounded cheeks, rounded cheeks, soft cheeks" | same | lab `age-r3b` | front 1009 / 1509 / 3q 1009 / 3q 1509 | 23 / 23 / 22 / 22 | +1 / +1 / 0 / 0 | 0.057 / 0.026 / 0.088 / 0.047 (face) | no |

**R1 finding.** The string moves the face model: the mean goes from 22 (live hero) to 24.0, with a best frame of 26. The classifier passes every frame. No frame reaches 28, so R1 does not clear. Under the rule "R1 is a predictor, not a gate for R3b", R3b runs anyway.

**Note on the three-quarter view.** The three-quarter wording did not turn the head (CH09's frames show the same). The "3q" rows are a second near-frontal sample, not a true three-quarter view.

## R3a check (pre-training)

- A reference set rebuilt without the age rewrite (`lab/age-r3ref`, same code, deterministic) was compared with the R3b set (`lab/age-r3a`):
  - the same 144 files;
  - **0 images differ**;
  - all 72 captions differ, and **0 differ outside the age slot**.
- The reference set's slot value is the live one, in all 72 captions.
- `r3_config.json` records: hero `cand-1009.png` (seed 1009), kohya seed 42, the `train.sh` recipe and its sha256, the set composition (37 face, 20 body, 15 expression; corrections as live), and the caption rewrite.

## R3b attempt 1 result

**Fails.** Mean 22.75 (R1: 24.0; live hero: 22); best frame 23. Every frame passes the classifier, which reads lower than R1 on the face crop (0.04–0.08 vs 0.03–0.18).
- The baked string moved the read **back toward the hero**: 0 to −4 against R1 frame for frame, and the largest loss is on the 3q 1009 frame (26 → 22).
- This matches the prediction below: the caption words were tied to her current face, so the render-time string has less to push against.

**Confirmed mechanism (owner, logged 2026-12-11).** Written into the captions, both_neg became a **description** of her current face and did less work than the same words in the prompt alone. Every frame landed at or below its R1 counterpart, and 3q 1009 lost 4.

**Three-quarter caveat.** The "3q" frames are near-frontal: the frozen wording does not turn the head, and 0 of 34 characters reach 30° on both anchors. So 3q deltas, including 3q 1009's −4, are reported but carry less weight until the anchors are re-posed. Not fixed mid-ladder.

**Shape-word check for attempt 2.**
- Attempt 2's captions say "youthful-looking face, soft rounded cheeks".
- The render negative contains "youthful" and "baby face". It does **not** contain "soft", "rounded" or "cheeks"; the only "round" in it is inside "background".
- The render positive does say "no baby fat", which opposes them only in part.
- So the shape words are **not negated**, and they may pull the face young in form while the age words are negated. That is a confound in attempt 2.
- Attempt 2 was already training, so it was not restarted.
- It is scored as specified (like-for-like with R1 and attempt 1). It is also scored on the same four frames with "soft rounded cheeks, rounded cheeks, soft cheeks" added to the render negative. That second set is a **diagnostic column only** and does not decide the rung.

## R3b attempt 2 result and the tree (owner rev 4/5)

| | front 1009 | front 1509 | 3q 1009 | 3q 1509 | mean | best |
|---|---|---|---|---|---|---|
| live hero (cand-1009) | 22 | | | | | |
| R1 (live lock, both_neg prompt) | 23 | 24 | 26 | 23 | 24.0 | 26 |
| attempt 1 (both_neg in captions) | 23 | 23 | 22 | 23 | 22.75 | 23 |
| **attempt 2** (truthful youth wording in captions) | 23 | 24 | 22 | 23 | **23.0** | 24 |
| attempt 2, shape words negated (diagnostic) | 23 | 23 | 22 | 22 | 22.5 | 23 |

Every frame of both attempts and the diagnostic passes gate 0.

**Shape-word rule:** the specified frames fail, and so do the negated ones. The diagnostic does not decide the rung, so the route is judged on the specified wording. Negating the shape words did **not** help here (22.5 against 23.0).

**Tree applied:** attempt 2's mean is 23.0. That is above attempt 1's 22.75 and below 28, so the **captions route is alive**.
- **CH11 is R4-pending.** The pilot starts at once on CH09 and CH33. Attempt 2 is the better variant, so CH33 takes the youth wording and CH09 takes both_neg.
- **Size of the improvement:** one frame, by one year (front 1509, 23 → 24); the other three frames are equal. That is the read's smallest integer step. **23.0 against 22.75 is not a trend** and must not be read as one later: it kept the route alive by the tree's letter, nothing more.
- **Neither attempt beats R1** (24.0), the same lock with the prompt alone. By the rev-5 deploy rule, neither CH11 lock would deploy; CH11 is "prompt sufficient" at 24.0, still under 28.

**R4 options for CH11:**
- (a) rebuild on an older base model;
- (b) caption the target, not the truth: "mature face, defined jaw, strong cheekbones".

Not started.

## Live-lock baselines for the pilot (columns B and C), scored 2026-12-12

B is the live lock with the live slot, on the four verdict frames. C is the live lock with the both_neg prompt. Frames marked † failed gate 0 and were deleted; their scores are kept.

| Char | B front h / h+500 / 3q h / 3q h+500 | B mean | C front h / h+500 / 3q h / 3q h+500 | C mean |
|---|---|---|---|---|
| CH11 (seeds 1009/1509) | 21† / 22 / 23 / 22 | 22.0 | 23 / 24 / 26 / 23 (R1) | 24.0 |
| CH09 (1020/1520) | 25 / 28† / 26 / 27 | 26.5 | 34 / 31 / 28 / 34 (clothed verdict) | 31.75 |
| CH33 (1038/1538) | 23 / 20† / 22 / 22 | 21.75 | 25 / 27 / 23 / 23 | 24.5 |

**Finding (owner: the strongest signal of the session; adopted 2026-12-12 as the cast-wide prompt fix, independent of the pilot).** Each of the three **live locks with the live slot produced one frame that gate 0 turns down**: CH11 face classifier 0.54, CH09 0.60, CH33 age 20.
- With the both_neg prompt, the same locks produced no gate failure, and every mean rose 2–5 years.
- B's front frame at the hero seed is **not** the hero image: the verdict framing differs from the candidate prompt (CH09: 25 here, 28 for her hero).

## Prediction, stated before R3b scores

By the repo's own caption rule (`set2.py`: what a caption names stays free; what an image shows and its caption leaves out is learned as the character), captioning young-reading images "early thirties, mature face" ties those words to her current face. Expectation: little or no movement, or movement toward younger at inference. If attempt 1 fails, attempt 2 captions what the images show ("youthful-looking face, soft rounded cheeks") and renders with the R1 string, which negates it. Cap: 2 attempts. R4 is not started.
