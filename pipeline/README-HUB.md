# rotn-anchors

Identity locks for the game *rotn*: one SDXL identity LoRA per character (33 companions and the
player), the base checkpoint they were trained on, anchor images, training sets and lock reports.
All characters are fictional adults with generated faces; no real person is depicted.

Start with **BRIEFING-VENICE.md**. `registry.json` lists every lock with its SHA-256.

```
base/                         RealVisXL V5.0 fp16 (openrail++, SG161222/RealVisXL_V5.0)
characters/NN-name/
  lora/rotnNN.safetensors     the master anchor lock (trigger word rotnNN)
  anchors/                    hero, face ×3, body ×3, evening or class portraits (masters)
  dataset/                    training images and captions
  review/                     contact sheets
  deliver/                    game-ready files, by slug path
  report.json, card.md        lock scores and how to use it
workflows/                    the pipeline that made this (scripts, configs)
registry.json
```

The same tree lives on the RunPod EU-RO-1 volume `rotn-vol` at `/workspace/rotn/hub/`.
