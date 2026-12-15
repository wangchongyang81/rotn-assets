# Rotn anchor-lock handoff

Newer: `HANDOFF-VENICE.md` (2026-12-15) is the close-out handoff. Since this export, the 13 `approved_legacy`
characters below got full locks, and every character is on a full lock. Read that file first.

Export of the anchor-lock and LoRA pipeline as it stood on 2026-12-11. State only: nothing here is new work.

## State
- 34 characters (CH00 the player, CH01 to CH33 companions). All 34 have an approved identity lock (a LoRA on RealVisXL V5.0) and an anchor set.
- 21 `approved`: the identity-extension retrain (face + body + expression sets) is in use (`lock_version` v2).
- 13 `approved_legacy`: the first lock is in use (`lock_version` v1) because the retrain missed a check or the owner chose the first lock. The check is named per character.
- 0 `pending`. 0 rejected characters. Rejected and superseded anchor sets are listed in `anchor_registry.json`.
- Everything was made under a no-nudity rule. There are no nude or explicit anchors and no explicit prompt strings. Explicit fields are `derived_pending_review` or `UNKNOWN` and are blocked by `explicit_decision_list.md` (238 rows).

## Storage roots
- RunPod network volume (EU-RO-1): `/workspace/rotn` (`work/` per character, `hub/` the export tree, `models/`).
- Hugging Face (private): `wangchongyang81/rotn-anchors`, a mirror of `hub/`: `base/RealVisXL_V5.0_fp16.safetensors`, `characters/NN-name/`, `registry.json`.
- Git: rotn-assets, branch `claude/great-edison-t5igty`: `pipeline/` (scripts, config, audit), `handoff/` (this export).
- Checkpoint: `RealVisXL_V5.0_fp16.safetensors`, SHA-256 `6a35a7855770ae9820a3c931d4964c3817b6d9e3c6f9c4dabb5b3a94e5643b80`.

## Files
`anchor_registry.json` (34 records), `identity_locks/CH00..CH33.json` (34), `explicit_decision_list.md` (238 rows), `prompt_templates/` (templates, house strings, variation lists, source excerpts), `params.yaml`, `qa/` (34 records, summary, known failure modes), `naming.md`, `open_questions.md`, `manifest.json`.

## Known gaps
- No explicit data of any kind (see above and `open_questions.md`).
- Words lock hair, skin, eyes, build and wardrobe; the face is locked by the hero image and the LoRA, so most face-geometry fields are UNKNOWN as strings.
- Two probable pipeline defects (expressions, named build learned twice) and the age and anchor inconsistencies are in `open_questions.md`.
- Source of truth for every string: `pipeline/config/characters.json` and `pipeline/scripts/common.py`; this export was written by `pipeline/tools/handoff.py` from those and from `logs/gather.json` on the volume.
