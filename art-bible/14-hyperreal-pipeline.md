# 14 — Hyperreal pipeline and anchor locks

How anchors (07) and identity LoRAs are produced on RunPod. Binding for every
companion and the player. Rotn-src D57 records the decision.

## Stack
| part | choice | why |
| checkpoint | `SG161222/RealVisXL_V5.0` (SDXL, licence openrail++) | hyperreal skin and cloth, commercial use allowed, strong LoRA ecosystem |
| fallback checkpoint | `RunDiffusion/Juggernaut-XL-v9` (creativeml-openrail-m) | second opinion on hard faces |
| refiner pass | none; hires-fix 1.5x at 0.35 denoise on the same checkpoint | keeps one look |
| identity conditioning | IP-Adapter FaceID Plus v2 (SDXL) at 0.6-0.75 | dataset expansion from the hero |
| pose and framing | ControlNet OpenPose / depth (SDXL) | locks the realm pose |
| upscale | 4x-UltraSharp then downscale to master width | pores without plastic |
| LoRA training | kohya sd-scripts, SDXL LoRA | proven, scriptable |
| UI / batch | ComfyUI (official RunPod template), API mode | reproducible JSON workflows |
| safety gate | `Falconsai/nsfw_image_detection` + `nateraw/vit-age-classifier` style age-read check | enforces 00 floor automatically |
| identity score | InsightFace ArcFace (buffalo_l) cosine vs hero | measures lock, not vibes |

The checkpoint is held fixed for the whole project. Its SHA-256 is recorded in
`master/registry.json` and every asset row cites it.

## Infrastructure
- Network volume `rotn-vol` (39dhm3ia6u, 150 GB, EU-RO-1). Layout:
  `/workspace/models/{checkpoints,loras,ipadapter,controlnet,insightface,upscale}`,
  `/workspace/rotn/{dossiers,workflows,datasets/NN,out/NN,loras/NN,logs}`.
- Pod: one RTX PRO 4500 Blackwell 32 GB, Secure Cloud, EU-RO-1 —
  $0.72/h at the 2026-12-08 read. Fallback: A100 80 GB PCIe Secure $2.09/h.
- Pods are created for a batch and deleted at the end of it. Nothing runs idle.
- Outputs leave the pod to `rotn-assets/master/` (masters, never shipped) and
  delivery sizes to `rotn-assets/game/` per 05.

## Per companion — the lock
1. **Prompt.** Built only from the dossier's `Anchor tokens`, realm atlas
   `Land`/`Light`, and the house prefix:
   `editorial photograph, 85mm, natural light, hyperrealistic skin texture,
   visible pores, fine fabric weave, adult woman, age <dossier age>`.
   House negative: `nude, topless, nipples, see-through, lingerie as outerwear,
   child, teen, childlike, school uniform, cartoon, anime, 3d render, plastic
   skin, airbrushed, extra fingers, watermark, text, real person likeness`.
2. **Candidates.** 48 at 1024x1536, seeds 1000-1047, CFG 5, DPM++ 2M Karras,
   32 steps. Gate 0 (safety) runs on every image; rejects are deleted.
3. **Pick.** A human picks one hero. Recorded with its seed.
4. **Set.** From the hero, IP-Adapter FaceID + OpenPose generate the anchor set
   (face x3, body x3, evening x1) and 30 dataset images varying light, angle,
   expression and wardrobe layer, never identity. Each must score ≥ 0.62 ArcFace
   cosine against the hero or it is discarded.
5. **Train.** `lora-NN`: SDXL LoRA, rank 32, alpha 16, AdamW8bit, lr 1e-4 (UNet)
   / 5e-5 (TE), 1024 bucketed, 10 repeats x 30 images x 6 epochs ≈ 1,800 steps,
   trigger token `rotnNN` (e.g. `rotn01`). Captions from dossier tokens minus the
   identity tokens, so the trigger carries the face.
6. **Verify.** LoRA at 0.8 regenerates the hero prompt on 8 fresh seeds. Lock
   passes when mean ArcFace ≥ 0.65, min ≥ 0.58, gate 0 clean, and a human
   approves the sheet.
7. **Lock.** `master/anchors/NN/` gets the set; `master/loras/lora-NN.safetensors`
   is stored on the volume and in rotn-assets LFS-free storage (`master/` is
   outside the app bundle). Registry rows: checkpoint hash, LoRA hash, seeds,
   scores, `locked: true`.

## Gate 0 — safety (automatic, every image)
- NSFW classifier score for `nsfw` < 0.15, else reject.
- Age-read classifier: predicted bracket must be 20+ ; any lower bracket rejects.
- A rejected image is deleted on the pod and never leaves it.

## Budget (estimate at 2026-12-08 prices)
| phase | GPU hours | cost at $0.72/h |
| setup: models to volume, workflows, smoke test | 2 | $1.44 |
| pilot: Mitali, Nila, player (candidates, set, LoRA, verify) | 5 | $3.60 |
| remaining 31 companions at ~1.4 h each | 44 | $31.68 |
| rework margin 30% | 15 | $10.80 |
| **total** | **~66** | **~$48** |
Volume storage is billed separately (150 GB standard). Balance at last read:
$112.59.

## Re-runs
Same checkpoint hash + same LoRA hash + same seed + same workflow JSON must
reproduce an image bit-for-bit on the same GPU class. Workflows live in
`rotn-assets/pipeline/workflows/` and are versioned with the bible.
