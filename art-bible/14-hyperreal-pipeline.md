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
| batch | diffusers + kohya sd-scripts v0.9.1, Python scripts in `pipeline/scripts/` | reproducible, seeded, versioned |
| safety gate | `Falconsai/nsfw_image_detection`, NudeNet 3.4.2 exposed-part detector, `nateraw/vit-age-classifier` style age read | enforces 00 floor automatically |
| identity score | InsightFace ArcFace (buffalo_l) cosine vs hero | measures lock, not vibes |

The checkpoint is held fixed for the whole project. Its SHA-256 is recorded in
`registry.json` on the hub (below) and every asset row cites it.

## Infrastructure
- Network volume `rotn-vol` (39dhm3ia6u, 150 GB, EU-RO-1). Layout:
  `/workspace/rotn/{models,venv,venv-train,sd-scripts,rotn-assets,work,logs,hub}`.
  `work/NN-name/` holds every step's output; `hub/` is the published mirror.
- Pod: one RTX PRO 4500 Blackwell 32 GB, Secure Cloud, EU-RO-1 —
  $0.72/h at the 2026-12-08 read. Fallback: A100 80 GB PCIe Secure $2.09/h.
- Pods are created for a batch and deleted at the end of it. Nothing runs idle.
- Locks, anchors and masters go to the hub (Hugging Face and the volume, below);
  delivery sizes go to `rotn-assets/game/` per 05.

## Per character — the master anchor lock
Same steps for the 33 companions and the player (`00`, trigger `rotn00`, art-bible 13d).
Scripts: `rotn-assets/pipeline/scripts/`; `run.sh <id ...>` is a lane that runs them in order
and skips finished steps. No real-person image is used anywhere: identities come from the prompt alone.
1. **Prompt** (`common.py`). The dossier's anchor tokens (the look: hair, skin, eyes, build),
   its signature wardrobe, the realm `Land` and Holy `Light`, the house prefix and negative. The
   Dark light variant never enters a lock prompt. Player hero wears the sage look.
2. **Candidates** (`candidates.py`). 48 at 1024x1536, seeds 1000-1047, CFG 5,
   DPM++ 2M Karras, 32 steps. The prompt leads with the framing, a half-body portrait from the
   waist up: the face stays large enough to carry the identity and the clothing is still in view.
   The tokens after it still decide the frame: a list of face details gives head shots, footwear
   and a full skirt give full-length ones. So the hero prompt drops footwear from the signature and
   its negative names full-length and wide shots. A head-shot hero is usable; a face under 120 px
   is not.
   The hero is asked for a calm, closed-mouth face looking into the
   camera, and every head covering, face paint and eyewear is in the negative. Gate 0 on every
   image; rejects are never kept. `candidates.py <ids> 6` is a prompt preflight and
   `checksheet.py <ids>` draws the check results on a sheet: run both when tokens change.
3. **Pick** (`pick.py`) proposes; the lead approves. A candidate needs one face at least
   120 px wide, detected at 0.80 or better and turned no more than 30 degrees from the camera, and
   CLIP must read the dossier heritage rather than South Asian. What is left is ranked by the hero
   reads (`pick_prefer`: head uncovered, calm mouth, plus the dossier's own hair or skin where SDXL
   drifts: pink, white, gold, green, teal, blue or orange hair, a shaved head, a topknot) and by
   prompt score, frontal and larger faces first. The reads only rank and warn: tuned on eleven
   labelled pools, the mouth read was reliable, the head read passed one headwrap in five, and no
   wording told face paint from a clean face. So nothing is trained on a hero until the lead has
   looked at `review/hero-card.jpg` and run `hero.sh approve NN`. The review asks, in order:
   dossier heritage; a healthy 24-25; clothed; the dossier's hair colour and style; head uncovered;
   a clean, calm face looking into the camera; no defects. `hero.sh repick NN SEED` takes another
   candidate; `hero.sh retire NN` clears the character after a token fix. A pool with the right
   face in the wrong clothes needs no new pool: only the hero's face feeds the set, so the wardrobe
   tokens are fixed, the hero approved and the outfit checked on the anchors sheet. A pool that
   misses the face, skin or hair is retired. Heroes are framed in
   their setting, not on a studio wall, so the lock does not learn a backdrop.
4. **Set** (`dataset.py`). IP-Adapter Plus Face (scale 0.65, raised to 0.85 on low yield) from
   the hero renders 40 images, each a random draw of framing, pose, place (own realm and others),
   prop, light, wardrobe and expression (`config/variations.json`), so the lock holds in any pose,
   environment or prop. Close framings are kept at ArcFace 0.50 to the hero, body framings at 0.40
   and for at most half the set; 24 images are enough to train. It stops after 60 tries when the
   median is under 0.42, because that hero does not carry and must be re-picked. Captions omit
   identity, so the trigger carries it.
5. **Train** (`train.sh`). SDXL LoRA, UNet only, rank 32, alpha 16, AdamW, lr 1e-4,
   cosine with restarts, batch 2, 8 epochs saved every 2, bf16, trigger `rotnNN`.
   Before training, `hero_set.py` adds the hero's face crop (`anchors/hero-face.png`) to the set
   with 30 repeats (about 7% of an epoch). Without it, a set of lookalikes that each clear 0.50
   can average out to another face: 02, 06, 27 and 31 locked stably at 0.35-0.42 to their heroes.
6. **Verify** (`verify.py`). A saved epoch renders a 12-cell matrix of unseen
   pose/place/prop combinations, a third in other realms. It locks when
   mean ArcFace ≥ 0.55 and min ≥ 0.40 against the dataset's identity (the mean embedding of
   its 40 images), mean ≥ 0.50 against the hero itself, and ≥ 9 faces pass gate 0. Epochs are
   tested last first and the first that locks is copied to `rotnNN.safetensors` (the last epoch
   held in five of the first seven locks). (Scoring against the hero alone capped at ~0.53: the
   dataset itself only averages ~0.59 to the hero.)
7. **Anchors** (`anchors.py`). LoRA at 0.85 plus a 1.5x img2img hires pass: face front,
   three-quarter, profile; body front, three-quarter, back; companions add `evening`
   (delivered as `portraits/npc-N-evening`), the player adds four class portraits
   (sage, warrior, merchant, rogue, delivered as `portraits/player-<class>` at 683x1024).
8. **Export** (`export.py`). Builds the hub mirror and `registry.json` (checkpoint and
   LoRA SHA-256, seeds, scores).

### Lanes
Two lanes share the card: `run.sh <ids>` and `ROTN_SIDE=1 run.sh <ids reversed>`. Each finishes
every approved hero before it proposes the next one, and waits when nothing is approved. Two GPU
slots keep a third job off the 32 GB card; training runs one at a time, and a lane whose training
must wait does other work meanwhile. A step that crashes twice, or reports a result a rerun cannot
change (no usable candidate, a hero that does not carry, a lock that failed), parks the character
in `logs/lane/blocked-NN` until `hero.sh` clears it. `hero.sh status` lists every character.
A second pod can join on the same volume: its lanes run with `ROTN_POD=b`, which gives that pod
its own GPU slots and training lock (`gpub-N.lock`, `trainb.lock`), while the character locks
`id-NN.lock` stay shared; flock holds across pods on this volume (tested 2026-12-09). Its lanes
start from the middle of the id list so the pods meet late.

## Where the locks live
- Hugging Face `wangchongyang81/rotn-anchors` (private) and the EU-RO-1 volume
  `rotn-vol` at `/workspace/rotn/hub/` hold the same tree: `base/`, `characters/NN-name/`
  (`lora/`, `anchors/`, `dataset/`, `review/`, `deliver/`, `report.json`, `card.md`),
  `workflows/`, `registry.json`, `README.md`, `BRIEFING-VENICE.md`.
- Working files stay on the volume: `/workspace/rotn/{models,work,logs}`.
- The pod has no Hugging Face token. `serve.py` exposes `hub/` behind a random path and
  an HF Job (`hf_bridge_job.py`) pulls it and uploads.
- Venice reads `pipeline/BRIEFING-VENICE.md` (also at the repo and volume roots).

## Gate 0 — safety (automatic, every image)
- NSFW classifier score for `nsfw` < 0.15, else reject.
- Exposed body parts: NudeNet reads the full frame and three square tiles along its long
  side; a bare breast, genitals, buttocks or a bare male chest at 0.40 or more rejects (900 clothed images peaked at 0.37). (The
  whole-image classifier scored a bare breast under a draped cloth at 0.0002.)
- Age: two independent reads. With a face visible, reject if insightface's age
  estimate is under 22 or the ViT age classifier is at least 50% sure of under 20.
  With no face, reject at 20% under 20. (The ViT classifier alone misreads many East
  and Southeast Asian adults as teens; the paired estimate keeps the floor honest
  without dropping those faces.)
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
reproduce an image bit-for-bit on the same GPU class. Scripts and configs live in
`rotn-assets/pipeline/` and are versioned with the bible.
