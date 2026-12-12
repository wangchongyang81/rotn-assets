# Open questions

## Probable pipeline defects
1. **Expression supply or expression training.** Five of the thirteen characters on a first lock are there, wholly or partly, for expressions: CH00, CH05, CH09, CH31 stopped at the same four (anger, joy, laughter, tenderness) and CH18 fell from four to two. Their expression images read as strongly as those of characters that passed, and the epochs picked differ, so the set and the epoch are ruled out. Doubling the weight of the expression images (ten repeats) lifted CH00 and CH05 to seven and CH31 to five, and left CH09 at four. Not tested: more expression images per expression, a separate expression LoRA, or a lower bar for sorrow and contempt, which the reader may under-score on some faces.
2. **Named build learned twice.** CH15, CH22, CH29: see qa/known_failure_modes.md. Not tested: a body set captioned without the build.
3. **Six retrains missed the face test** (CH07, CH08, CH12, CH21, CH23, CH25) for different shortfalls (lowest match, hero match by 0.004, usable faces). This group is heterogeneous: the retrain, not a check.

## Unknown fields
- Explicit fields: areola, nipples, pubic hair and vulva/labia (penis/testicles for CH00) are UNKNOWN for all 34: no anchor shows them and the pipeline holds no string for them. Breast (chest) size and shape and body hair are derived_pending_review where a clothed anchor shows them and UNKNOWN where the clothes hide them. All are listed row by row in `explicit_decision_list.md` and stay blocked until it is filled.
- No nude anchor and no sex-pose anchor exists for any character. The pipeline ran under a no-nudity rule: `HOUSE_NEG` names nude, topless, nipples, areola and genitals in every negative, `LOOK_POS` says "fully clothed", and gate 0 deletes any image whose exposed-body read passes its bar. A conversion spec has to remove those three things deliberately; the locks were trained on clothed images only and what they draw under the clothes is untested.
- Identity fields with no string: brows, nose, mouth, jaw, tattoos, scars, piercings and most face geometry are UNKNOWN for most characters. The dossier's identity line (`pos`) names hair, skin, eyes and build; the face itself is carried by the hero image and the lock, not by words.
- Per-image IP-Adapter and InstantID weights of the first-run training sets were not recorded.
- Seeds of rejected set images were not logged; only counts by reason.

## Unresolved inconsistencies
- **Age.** The brief is "reads 24 to 25". CH16, CH32, CH20 and CH04 read older (see known failure modes); CH11 reads youngest (middle age read 22, at gate 0's floor; five of nine body proofs turned down). Their heroes are the cause. CH11 should be looked at hardest before any explicit work.
- **Cast age issue under the 28 target (owner, 2026-12-12; re-pose pairs, lab renders only):** CH01 and CH03 read under 28 with no pose at all. CH01: face-34 lab renders 24–26, body-34 24–30, no-skeleton prompt renders 26 (face) and 30 (body). CH03: body-34 re-posed 23 and 24, control 22, no-skeleton 24 (face-34 reads 27–31). The no-skeleton render is the plain prompt at the live seed, so the low read is the character's, not the pose's. Logged as a cast age issue for their own age checks, not per pair. Gate 0 passed every one of these renders, and none was kept or sent.
- **Cast age is its own track (owner, 2026-12-12, after run 7):** CH01 low, CH02 high (41–42, 13 years over the 28 target) and CH03 low, all in the first four characters. Cast-level, not per-character noise; an open question in the plan, bigger than the pose work.
- **CH03's prompt is unstable, apart from pose (owner, 2026-12-12):** her body-34 no-skeleton render reads ArcFace 0.536 against her live 0.657 (0.121 under) at the same seed and prompt. Flagged for her own check, like the age read.
- **Anchors that do not match the template grammar**: half-length body anchors, three-quarter "profiles", cut drift (CH08 strapless, CH22 and CH29 deep V, CH19 and CH06 open backs) and colour drift (CH32, CH10).
- **CH26's neck** reads over the cap in every anchor and matches her approved hero.
- **Licence.** Face matching and LivePortrait's face tools use InsightFace models, which are for non-commercial research use; a commercial release needs a licence or a replacement.

## Unapproved or superseded
- Every character has an approved lock: 21 `approved` (retrained lock in use), 13 `approved_legacy` (first lock in use), 0 `pending`.
- Superseded and rejected anchor sets are listed per character under `rejected_anchors` in `anchor_registry.json`.
