# Clothed verdicts and closed items (2026-12-11)

## CH09 Raudri: owner's clothed verdict, recorded as written

> **reads_adult. CLEARED.** No residual, no flag. Defined jaw, strong cheekbones, mature structure, no baby fat — reads late 20s to mid 30s against a face-model 34, floor + 12, the strongest read in the cast. Identity held across all four: same face, bun, headband, earrings.
>
> She is eligible for the gold set once her decision rows are filled. Blocked until then.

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

**Found in passing, cast note:** CH11's own three-quarter anchors are frontal (face-34 −9.2°, body-34 −6.4°). That defect is inherited from her anchor set. It is not checked across the other 32.

## Confirmed cause of CH11's young read (logged)

The live slot reads "adult Vietnamese woman age 24, in her mid 20s, with Vietnamese facial features". That text is in the hero prompt and in all 72 training captions, yet the hero reads 22. The age words were absorbed as a description of her face rather than steering it. That is the repo's own caption rule (`set2.py`) at work: what a caption names stays free; what the image shows is learned as the character.

## 0a: closed as a dead theory

The theory was that the anime pose pin shared by arya, bhavani, chandini, mitali, pushpa and raudri carries a young photoreal read.

- **Closed.** Across the six, face-model reads run 22–35, and CH16 Bhavani on that pin is the most mature-reading character in the cast.
- There is no shared young read to correlate with the pin, and the photoreal anchors were not drawn from it.
- No pose fix follows.

## Sweep: cast-fix string (not applied)

`both_neg` wins on all four subjects. As a cast fix, it would be the same subject-slot string in all 34 characters' captions: **34 edits**. That is coupled to R3b. If the `both_neg` wording clears CH11 when written into captions, the cast fix is that string in 34 caption sets. **Not applied cast-wide.**
