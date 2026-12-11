# Naming, folders, versions

## Characters
`NN-name` on disk (two-digit id, lower-case name), `CHNN` in this handoff, `rotnNN` as LoRA trigger and file name. 00 is the player.

## Volume (`/workspace/rotn`, RunPod network volume, EU-RO-1)
- `work/NN-name/` one folder per character:
  - `candidates/` hero candidates `cand-<seed>.png`; `anchors/hero.png`, `anchors/hero-face.png`, `anchors/pick.json` the approved hero
  - `dataset/NN-###.png|.txt` first-run face set; `idset/body/NN-body-###.png|.txt`, `idset/expr/NN-expr-<expression>-<n>.png|.txt`
  - `lora/rotnNN.safetensors` the lock in use; `lora/rotnNN-v1.safetensors` the first lock where a retrain replaced it; `lora/lora-NN[-00000E].safetensors` first-run epochs
  - `lora2/` the retrain's best epoch (`rotnNN.safetensors` once it passed the face test)
  - `verify/report.json` first lock's face test; `verify2/report.json` the retrain's; `idset/check.json` the acceptance checks
  - `anchors/<shot>.png` + `anchors/anchors.json` the anchor set in use; `anchors/v1/` the first lock's set where a retrain replaced it; `anchors/v-<MMDDhhmmss>/` shots set aside by a redo; `anchors/v2-notused/` (16, 32)
  - `deliver/portraits/npc-N-evening.webp` (800x1200), `deliver/portraits/player-<class>.webp` (683x1024)
  - `try1/`, `lab/<name>/` earlier retrains and side runs; `review/` contact sheets
  - markers: `done` first lock settled, `done2` extension settled, `kept-v1` (text: why the first lock stands)
- `hub/` the export tree, mirrored to the Hugging Face repo `wangchongyang81/rotn-anchors` (private): `base/RealVisXL_V5.0_fp16.safetensors`, `characters/NN-name/...`, `registry.json`, `README.md`, `BRIEFING-VENICE.md`
- `models/` checkpoint, VAE, gates, InsightFace, IP-Adapter, InstantID, ControlNet, LivePortrait
- `logs/` lane logs, `open-items.txt`, `steward.txt`, `gather.json`

## Versions
- `lock_version` v1: the first run's lock. v2: the identity-extension retrain (face + body + expression sets).
- `lock_status` approved: v2 in use. approved_legacy: v1 in use (the retrain missed a check, or the owner chose v1). pending: none.
- Anchor ids in this handoff: `CHNN-<shot>`; superseded or rejected sets carry `-v1` or `-v2_notused`.
- Git: repository rotn-assets, branch `claude/great-edison-t5igty`, folder `pipeline/`; this handoff is committed under `handoff/`.
