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
