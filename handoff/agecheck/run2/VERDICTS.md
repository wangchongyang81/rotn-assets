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

**Dependency and margin:** her clearance is **string-dependent and marginal**.
- With the string she reads 34, a full clear.
- Without it, her hero reads 28. That is the floor of the 28–31 residual band, so **she clears by nothing**: one year lower and she would not clear at all.
- Her string frames also include a 28 ("3q" 1020), so even with the string, one of four frames sits on the floor.
- **The verdict stands as written.** This record says which number is which, and that the unstringed margin is zero.
- **Prompt dependency (logged 2026-12-12).** Her live lock under the live prompt reads **26.5** on the four verdict frames (25 / 28† / 26 / 27; † failed gate 0, face classifier 0.60). That is **below the 28 floor**. With the both_neg string the same lock reads **31.75**. So **the prompt fix is load-bearing for her clearance**: without it, she does not clear. This sits beside the margin line above; it does not replace it.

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

**Answer: CH09's three-quarter anchors are turned only modestly** (23–25°). Under the 30° band (see the reissued inventory) they are **not** three-quarter. **The verdict frames are not**: their "3q" rows are no more turned than their "front" rows. The defect is in the verdict wording, not inherited from her hero.

- **Cause:** `verdict.py` puts the turn inside a long framing clause ("half-body three-quarter view portrait from the waist up, body and head turned thirty degrees to one side, of …") at the start of the hero prompt, followed by `HERO_FACE` ("looking into the camera"), which pulls the face back to frontal. `anchors.py` leads with a short "three-quarter view" and has no looking-at-camera clause.
- **Fix, not applied yet:** use the anchors' "three-quarter view" phrasing and drop "looking into the camera" for the 3q view.
- **Why not yet:** CH11's ladder must render the same four frames on every rung for like-for-like deltas, so the wording stays frozen until R3b ends. The fix goes in after attempt 2.

**CH11 precondition (logged, not a rung).** CH11's own three-quarter anchors are frontal (face-34 −9.2°, body-34 −6.4°). That defect is inherited from her anchor set.
- It is logged as a precondition, not a ladder rung, and is not fixed mid-ladder.
- Like-for-like still holds: R1 and R3b both render with the same frozen wording, so the frames are equally near-frontal on every rung.
- Post-ladder, and only if she clears: re-render her three-quarter anchors with the fixed wording and re-score the clothed three-quarter frames.
- I do no nude work, so the "nude 3q" use the owner named for this precondition is not mine to act on.

## Cast yaw inventory, reissued (no renders)

The live hub anchors were measured with insightface head pose (`f.pose[1]`), one detection per image. The script is `pipeline/tools/agecheck/yaw_inventory.py`; the output is `yaw_inventory.jsonl` here.

**Primary band (owner, reissue): a true three-quarter view is 30–45°.** The 15° band from the first run is kept as a secondary column only. It overstated: 15–25° is not three-quarter.

| Count | Other 32 (CH09, CH11 excluded) | All 34 |
|---|---|---|
| **30°+ on both** three-quarter anchors | **0** | **0** |
| **30°+ on either** anchor | **5** (CH10, CH17, CH21, CH28, CH32) | **5** |
| 30°+ on neither | 27 | 29 |

Secondary 15° band, other 32: face-34 has 19 frontal (<10°), 4 partial and 9 at 15°+; body-34 has 16 frontal, 6 partial and 10 at 15°+. Nine characters have both anchors frontal.

**Delta from the first run:** none in the measurements. It is the same single pass, rebanded, so no number changed. What changed is the reading. The first run's "turned" (15°+, e.g. CH09 at 23–25° and CH10/17/19 "both turned") is **not three-quarter** under the 30° band. CH17's face-34 at −29.4° falls just short.

**Controlled confirmation (2026-12-12).** The same finding, now with a render behind it.
- CH09's face-34 was re-rendered through `anchors.py`, whose wording already leads with "three-quarter view" and has no camera clause. Same live lock; the current code includes the prompt fix.
- It read **22.2°**, against her live face-34's 22.9°.
- **Wording does not turn the anchors; the skeleton does.** This sits with the 29-of-34 inventory above as one finding (`agecheck/run2/yawproof/`).

### Self-correction branch taken

**The 30°+ both count is 0, so the anchor set has no true three-quarter view anywhere.**
- Three-quarter frames are a **re-pose job before they are a render job**.
- The re-pose is a precondition on the same footing as the `verdict.py` fix.
- It is not attempted now; clothed-only holds.

The 5 mixed characters re-pose their frontal anchor only:

| Char | Keep (≥30°) | Re-pose (frontal) |
|---|---|---|
| CH10 | body-34 −49.2° | face-34 −17.1° |
| CH17 | body-34 −52.3° | face-34 −29.4° (0.6° short) |
| CH21 | body-34 −45.4° | face-34 +6.6° |
| CH28 | face-34 +37.8° | body-34 +7.8° |
| CH32 | body-34 +33.9° | face-34 +4.6° |

The other 29 (CH09 and CH11 included) re-pose both anchors.

**Re-pose scope (owner, 2026-12-11):**
- **Target 30–45°** on every re-posed anchor, not just over 30. The 30° line is a convention; CH17 at 29.4° shows how close the edge sits.
- **Cast cost:** 29 characters re-pose both anchors (58 anchors), and 5 re-pose one (CH10, CH17, CH21, CH32 face-34; CH28 body-34). That is 63 anchors in all.
- A re-pose changes the anchors and, through any retrain, the hero, so each re-posed character is re-scored afterwards.
- Status: post-ladder, clothed-only, not started.

## Defects logged: two, separate, neither fixed now

1. **Root defect, cast-wide: the anchor set is frontal.**
   - None of the 34 characters has both three-quarter anchors at 30° or more.
   - The locks were trained on these sets, so a frontal anchor and a frontal hero stay frontal under any wording.
   - Fix: re-pose the three-quarter anchors (both anchors for 29 characters, one for the 5 mixed), then re-score.
2. **Downstream defect: the `verdict.py` three-quarter wording.**
   - The long framing clause plus `HERO_FACE` "looking into the camera" pulls the face to frontal.
   - Fixing it fixes the verdict frames, but not the lock and not the anchors.

**Both are preconditions before any three-quarter frame is relied on.** Neither is applied now. Both stay post-ladder and clothed-only, and I do no nude work in any case.

### Per-character table

| Char | Hero yaw (age) | face-34 yaw (age) | body-34 yaw (age) | 30°+ | 15° band (secondary) face / body |
|---|---|---|---|---|---|
| CH00 | +2.7° (45) | +3.2° (34) | +0.8° (32) | neither | frontal / frontal |
| CH01 | -2.2° (25) | +10.7° (23) | +7.4° (22) | neither | partial / frontal |
| CH02 | -1.5° (32) | -2.7° (35) | -0.2° (35) | neither | frontal / frontal |
| CH03 | +4.9° (25) | -20.2° (24) | +5.3° (23) | neither | turned / frontal |
| CH04 | -10.0° (25) | -9.4° (40) | +13.8° (42) | neither | frontal / partial |
| CH05 | +3.3° (27) | +0.2° (29) | -17.9° (28) | neither | frontal / turned |
| CH06 | -4.5° (25) | -1.3° (25) | -26.3° (26) | neither | frontal / turned |
| CH07 | -5.7° (26) | -9.5° (23) | -11.7° (23) | neither | frontal / partial |
| CH08 | -8.2° (29) | +10.6° (34) | -9.2° (24) | neither | partial / frontal |
| CH09 | +15.6° (28) | +22.9° (29) | +25.2° (27) | neither | turned / turned |
| CH10 | +17.7° (27) | -17.1° (26) | -49.2° (22) | **mixed** | turned / turned |
| CH11 | +10.3° (22) | -9.2° (30) | -6.4° (23) | neither | frontal / frontal |
| CH12 | +0.7° (29) | -6.8° (35) | +11.5° (24) | neither | frontal / partial |
| CH13 | +8.5° (27) | -8.2° (27) | -2.4° (26) | neither | frontal / frontal |
| CH14 | +5.6° (27) | -1.7° (25) | +1.2° (24) | neither | frontal / frontal |
| CH15 | -0.6° (25) | +6.5° (24) | +5.3° (26) | neither | frontal / frontal |
| CH16 | -12.4° (24) | +21.7° (30) | -14.8° (35) | neither | turned / partial |
| CH17 | -2.7° (25) | -29.4° (31) | -52.3° (25) | **mixed** | turned / turned |
| CH18 | -17.2° (26) | -7.9° (23) | -15.5° (24) | neither | frontal / turned |
| CH19 | +1.8° (24) | -21.4° (27) | -19.2° (24) | neither | turned / turned |
| CH20 | -2.5° (25) | -4.2° (33) | -10.8° (28) | neither | frontal / partial |
| CH21 | -3.3° (28) | +6.6° (26) | -45.4° (26) | **mixed** | frontal / turned |
| CH22 | +6.0° (26) | +13.9° (35) | +19.0° (25) | neither | partial / turned |
| CH23 | +7.9° (26) | +3.7° (24) | -12.5° (22) | neither | frontal / partial |
| CH24 | +16.1° (28) | -13.7° (32) | +22.8° (33) | neither | partial / turned |
| CH25 | -2.3° (25) | +7.0° (25) | +3.8° (27) | neither | frontal / frontal |
| CH26 | +4.4° (28) | -18.6° (26) | +4.1° (26) | neither | turned / frontal |
| CH27 | +3.8° (25) | -7.0° (30) | -0.1° (23) | neither | frontal / frontal |
| CH28 | -4.2° (24) | +37.8° (24) | +7.8° (26) | **mixed** | turned / frontal |
| CH29 | -1.2° (28) | -0.8° (24) | +0.5° (24) | neither | frontal / frontal |
| CH30 | -13.2° (25) | -7.2° (24) | -4.0° (22) | neither | frontal / frontal |
| CH31 | -0.7° (30) | +23.0° (26) | +1.7° (25) | neither | turned / frontal |
| CH32 | +1.7° (26) | +4.6° (28) | +33.9° (27) | **mixed** | frontal / turned |
| CH33 | +16.5° (23) | -15.0° (25) | -8.1° (23) | neither | turned / frontal |

## Confirmed cause of CH11's young read (logged)

The live slot reads "adult Vietnamese woman age 24, in her mid 20s, with Vietnamese facial features". That text is in the hero prompt and in all 72 training captions, yet the hero reads 22. The age words were absorbed as a description of her face rather than steering it. That is the repo's own caption rule (`set2.py`) at work: what a caption names stays free; what the image shows is learned as the character.

## 0a: closed as a dead theory

The theory was that the anime pose pin shared by arya, bhavani, chandini, mitali, pushpa and raudri carries a young photoreal read.

- **Closed.** Across the six, face-model reads run 22–35, and CH16 Bhavani on that pin is the most mature-reading character in the cast.
- There is no shared young read to correlate with the pin, and the photoreal anchors were not drawn from it.
- No pose fix follows.

## Sweep: cast-fix string (not applied)

`both_neg` wins on all four subjects. As a cast fix, it would be the same subject-slot string in all 34 characters' captions: **34 edits**. That is coupled to R3b. If the `both_neg` wording clears CH11 when written into captions, the cast fix is that string in 34 caption sets. **Not applied cast-wide.**
