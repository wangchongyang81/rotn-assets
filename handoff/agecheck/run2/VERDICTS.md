# Clothed verdicts and closed items (2026-12-11)

## CH09 Raudri: owner's clothed verdict, recorded as written

> **reads_adult. CLEARED.** No residual, no flag. Defined jaw, strong cheekbones, mature structure, no baby fat — reads late 20s to mid 30s against a face-model 34, floor + 12, the strongest read in the cast. Identity held across all four: same face, bun, headband, earrings.
>
> She is eligible for the gold set once her decision rows are filled. Blocked until then.

**Record correction (owner, 2026-12-11).** The "face-model 34" quoted in the verdict is the **`both_neg` frames' read** (frames 34 / 31 / 28 / 34), not her hero's. **Her hero reads 28**, the bottom of the 28–31 residual band.

| Read | Face model | Prompt |
|---|---|---|
| Hero, no string (`cand-1020.png`, live slot "age …, in her … s") | **28** | live hero prompt |
| Verdict frames, with the string | **34** best (34, 31, 28, 34) | `both_neg` subject string + extra negative |

**Dependency:** her clearance is **string-dependent**: 34 with the string, 28 without, and 28 is the bottom of the residual band. The verdict stands as written; this table says which number is which.

Frames: `review/agecheck-2026-12-11/CH09-clothed.jpg`. All four use the `both_neg` string and the live lock (v1). Scores are in `verdict/clothed/CH09/scores.json`.

| Frame | Face model | Classifier face / frame | Yaw |
|---|---|---|---|
| front 1020 | 34 | 0.101 / 0.052 | 17.5° |
| front 1520 | 31 | 0.086 / 0.058 | 20.6° |
| "3q" 1020 | 28 | 0.147 / 0.057 | 17.5° |
| "3q" 1520 | 34 | 0.306 / 0.157 | 14.4° |

## Three-quarter defect: hero check

The question was whether the hero's three-quarter view turns. Yaw is from insightface head pose, as `anchors.py` and `pick.py` measure it. The face-model read is shown with each.

| Image | Yaw | Face model |
|---|---|---|
| CH09 hero | 15.6° | 28 |
| CH09 face-front anchor | 11.3° | 32 |
| CH09 **face-34** anchor | **22.9°** | **29** |
| CH09 **body-34** anchor | **25.2°** | **27** |
| CH09 verdict "3q" frames | 17.5°, 14.4° | 28, 34 |
| CH09 verdict front frames | 17.5°, 20.6° | 34, 31 |

**Answer: CH09's three-quarter anchors are turned, though modestly** (23–25°, short of a full 30–45° three-quarter). **The verdict frames are not**: their "3q" rows are no more turned than their "front" rows. The defect is in the verdict wording, not inherited from her hero.

- **Cause:** `verdict.py` puts the turn inside a long framing clause ("half-body three-quarter view portrait from the waist up, body and head turned thirty degrees to one side, of …") at the start of the hero prompt, followed by `HERO_FACE` ("looking into the camera"), which pulls the face back to frontal. `anchors.py` leads with a short "three-quarter view" and has no looking-at-camera clause.
- **Fix, not applied yet:** use the anchors' "three-quarter view" phrasing and drop "looking into the camera" for the 3q view.
- **Why not yet:** CH11's ladder must render the same four frames on every rung for like-for-like deltas, so the wording stays frozen until R3b ends. The fix goes in after attempt 2.

**CH11 precondition (logged, not a rung).** CH11's own three-quarter anchors are frontal (face-34 −9.2°, body-34 −6.4°). That defect is inherited from her anchor set.
- It is logged as a precondition, not a ladder rung, and is not fixed mid-ladder.
- Like-for-like still holds: R1 and R3b both render with the same frozen wording, so the frames are equally near-frontal on every rung.
- Post-ladder, and only if she clears: re-render her three-quarter anchors with the fixed wording and re-score the clothed three-quarter frames.
- I do no nude work, so the "nude 3q" use the owner named for this precondition is not mine to act on.

## Cast yaw inventory (no renders)

The live hub anchors were measured with insightface head pose (`f.pose[1]`), one detection per image. The script is `pipeline/tools/agecheck/yaw_inventory.py`; the output is `yaw_inventory.jsonl` here. Each value is yaw with the face-model read in brackets.

**Bands:** **frontal** |yaw| < 10°; **partial** 10–15°; **turned** ≥ 15°. For reference, CH09's anchors (23–25°) are turned and CH11's (6–9°) are frontal. A true three-quarter view is 30–45°, and only CH10, CH17, CH21, CH28 and CH32 reach 30° on any anchor.

**Counts, other 32 characters (CH09 and CH11 excluded):**

| Anchor | Frontal | Partial | Turned |
|---|---|---|---|
| face-34 | 19 | 4 | 9 |
| body-34 | 16 | 6 | 10 |

Per character:
- **both three-quarter anchors frontal**, like CH11: **9** (CH00, 02, 13, 14, 15, 25, 27, 29, 30);
- **both turned**, like CH09: **3** (CH10, 17, 19);
- **mixed**: **20**.

| Char | Hero | face-34 | body-34 |
|---|---|---|---|
| CH00 | +2.7° (45) | +3.2° (34) frontal | +0.8° (32) frontal |
| CH01 | -2.2° (25) | +10.7° (23) partial | +7.4° (22) frontal |
| CH02 | -1.5° (32) | -2.7° (35) frontal | -0.2° (35) frontal |
| CH03 | +4.9° (25) | -20.2° (24) turned | +5.3° (23) frontal |
| CH04 | -10.0° (25) | -9.4° (40) frontal | +13.8° (42) partial |
| CH05 | +3.3° (27) | +0.2° (29) frontal | -17.9° (28) turned |
| CH06 | -4.5° (25) | -1.3° (25) frontal | -26.3° (26) turned |
| CH07 | -5.7° (26) | -9.5° (23) frontal | -11.7° (23) partial |
| CH08 | -8.2° (29) | +10.6° (34) partial | -9.2° (24) frontal |
| CH09 | +15.6° (28) | +22.9° (29) turned | +25.2° (27) turned |
| CH10 | +17.7° (27) | -17.1° (26) turned | -49.2° (22) turned |
| CH11 | +10.3° (22) | -9.2° (30) frontal | -6.4° (23) frontal |
| CH12 | +0.7° (29) | -6.8° (35) frontal | +11.5° (24) partial |
| CH13 | +8.5° (27) | -8.2° (27) frontal | -2.4° (26) frontal |
| CH14 | +5.6° (27) | -1.7° (25) frontal | +1.2° (24) frontal |
| CH15 | -0.6° (25) | +6.5° (24) frontal | +5.3° (26) frontal |
| CH16 | -12.4° (24) | +21.7° (30) turned | -14.8° (35) partial |
| CH17 | -2.7° (25) | -29.4° (31) turned | -52.3° (25) turned |
| CH18 | -17.2° (26) | -7.9° (23) frontal | -15.5° (24) turned |
| CH19 | +1.8° (24) | -21.4° (27) turned | -19.2° (24) turned |
| CH20 | -2.5° (25) | -4.2° (33) frontal | -10.8° (28) partial |
| CH21 | -3.3° (28) | +6.6° (26) frontal | -45.4° (26) turned |
| CH22 | +6.0° (26) | +13.9° (35) partial | +19.0° (25) turned |
| CH23 | +7.9° (26) | +3.7° (24) frontal | -12.5° (22) partial |
| CH24 | +16.1° (28) | -13.7° (32) partial | +22.8° (33) turned |
| CH25 | -2.3° (25) | +7.0° (25) frontal | +3.8° (27) frontal |
| CH26 | +4.4° (28) | -18.6° (26) turned | +4.1° (26) frontal |
| CH27 | +3.8° (25) | -7.0° (30) frontal | -0.1° (23) frontal |
| CH28 | -4.2° (24) | +37.8° (24) turned | +7.8° (26) frontal |
| CH29 | -1.2° (28) | -0.8° (24) frontal | +0.5° (24) frontal |
| CH30 | -13.2° (25) | -7.2° (24) frontal | -4.0° (22) frontal |
| CH31 | -0.7° (30) | +23.0° (26) turned | +1.7° (25) frontal |
| CH32 | +1.7° (26) | +4.6° (28) frontal | +33.9° (27) turned |
| CH33 | +16.5° (23) | -15.0° (25) turned | -8.1° (23) frontal |

This is a measurement only. No anchor was changed, and the wording fix is post-ladder.

## Confirmed cause of CH11's young read (logged)

The live slot reads "adult Vietnamese woman age 24, in her mid 20s, with Vietnamese facial features". That text is in the hero prompt and in all 72 training captions, yet the hero reads 22. The age words were absorbed as a description of her face rather than steering it. That is the repo's own caption rule (`set2.py`) at work: what a caption names stays free; what the image shows is learned as the character.

## 0a: closed as a dead theory

The theory was that the anime pose pin shared by arya, bhavani, chandini, mitali, pushpa and raudri carries a young photoreal read.

- **Closed.** Across the six, face-model reads run 22–35, and CH16 Bhavani on that pin is the most mature-reading character in the cast.
- There is no shared young read to correlate with the pin, and the photoreal anchors were not drawn from it.
- No pose fix follows.

## Sweep: cast-fix string (not applied)

`both_neg` wins on all four subjects. As a cast fix, it would be the same subject-slot string in all 34 characters' captions: **34 edits**. That is coupled to R3b. If the `both_neg` wording clears CH11 when written into captions, the cast fix is that string in 34 caption sets. **Not applied cast-wide.**
