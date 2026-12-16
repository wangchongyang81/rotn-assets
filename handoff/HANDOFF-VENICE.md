# Handoff to Venice: the rotn identity pipeline (2026-12-15, no-volume update 2026-12-16)

2026-12-16: the network volume is gone. Hugging Face holds everything and a pod fetches what it needs
with the kit (`pipeline/kit/`). Sections 2, 3 and 6 say how; every recipe and check in sections 4 and 5
runs unchanged, at the same paths. The test of every protocol on the kit is `handoff/kit-2026-12-16.md`.

The lead (Claude) is closing the lock work. This is everything you need to run the pipeline yourself:
where every file is, how each lock was made, the checks a lock and an image must pass, the
workflow that ran it, the backups, and how the game calls up images and prose by slug.

Read it with `pipeline/BRIEFING-VENICE.md` (how to render a character with her lock) and art-bible
`06-qc.md`, `07-anchors.md`, `14-hyperreal-pipeline.md`. Where this file and an older one disagree,
this file is newer.

## 1. State

- 34 characters: CH00 the player, CH01 to CH33 the companions. Every one has a master anchor lock
  (an SDXL LoRA on RealVisXL V5.0) and an anchor set.
- Every lock was accepted as a full identity lock: it passed the face bars and the body, neck, age
  and expression checks, holding at least five of the eight expressions when it was checked (see
  the re-measure below for the 21 retrained locks under today's check).
  - 21 got there with the identity-extension retrain (2026-12-10 and 11): 00, 01, 02, 03, 04, 05,
    06, 10, 11, 13, 14, 17, 19, 20, 24, 26, 27, 28, 30, 31, 33.
  - 13 got there in the full-lock push (2026-12-13 to 15): 07, 08, 09, 12, 15, 16, 18, 21, 22, 23,
    25, 29, 32. Their recipes are in section 4.3. Their first locks are kept beside the live lock
    as `rotnNN-v1.safetensors`.
- Re-measured 2026-12-16 (`handoff/expr-live-2026-12-16.json`): the 21 retrained locks were accepted
  on 2026-12-10 and 11, before the cast-wide negative-prompt fix of 2026-12-12 (6f08610) changed the
  expression check's draws. Run again under today's check on an RTX PRO 4500, every one of the 21 reads
  1 to 4 expressions fewer than at acceptance (the locks themselves are byte-identical to the registry):
  13 still hold five or more (00, 01, 03, 06, 11, 14, 17, 19, 20, 24, 28, 30, 33); eight hold fewer:
  02 (4), 04 (4), 05 (3), 10 (4), 13 (2), 26 (4), 27 (4), 31 (3). The 13 full-lock characters were
  measured under today's check when installed. Owner's ruling, 2026-12-16: no more full-lock rounds,
  for these eight or any lock. The locks stand as they are; treat the eight's weaker expressions as
  prompt-led, not lock-led, and do not retrain to chase them.
- Every companion's ages read 24 or more (the art bible's floor); the player is 25.
- Clothed game portraits drawn from the live lock are linked for every companion (section 7).
  The player's class portraits are linked too.
- Nothing nude or explicit exists in this pipeline. The legacy `npc-N-nude.webp` files in
  `rotn-assets/game/portraits/` were made before it, are not read by the game any more for any
  companion, and are never edited, deleted, copied or used as a reference.

## 2. Where everything is

### 2.1 No volume: Hugging Face is the store, pods are disposable (since 2026-12-16)
The network volume `rotn-vol` (39dhm3ia6u, EU-RO-1) was retired on 2026-12-16. Nothing lives on a pod between
jobs. A pod fetches what its job needs from Hugging Face into `/workspace/rotn` (the same paths the scripts
always used, so no script changed), works there, and pushes what it made back before it is deleted. The tool
that does this is the kit, `pipeline/kit/` (kit.sh and kit.py); section 6.1 is the recipe.

On a booted pod, `/workspace/rotn` looks exactly as the volume did:

```
models/          every model the pipeline loads (section 3 lists them with hashes)
  checkpoints/realvisxl-v5.0/   the base checkpoint as diffusers fp16 folders (the single file: full profile only)
  vae-fp16-fix/  clip/  gate/  insightface/  torch/            render profile
  controlnet/  instantid/  ipadapter/  liveportrait/           full profile adds these
  .hf-cache/     HF_HOME for the scripts (full profile; set HF_HOME to it)
venv/            Python for every script except training (torch 2.8 from the image, diffusers, insightface, ...)
venv-train/      Python for kohya sd-scripts (full profile)
sd-scripts/      kohya-ss sd-scripts, pinned (full profile)
vendor/          LivePortrait and other vendored code (full profile)
rotn-assets/pipeline/   git's pipeline/ at the commit in rotn-runtime pipeline/KIT-COMMIT
work/NN-name/    the characters pulled for this job (2.3)
hub/             those characters' hub folders and registry.json (a slice of rotn-anchors)
logs/            logs/fulllock/ and logs/NN.log of the characters pulled, plus what this pod writes
.kit/            the kit's state (what was pulled, with hashes) and boot.json
```

Two profiles:
- `render`: venv and the models for rendering and checking (portraits, anchors, verify.py, idcheck.py,
  gate 0, export.py). About 15 GB; boots in about 2 to 3 minutes.
- `full`: everything, for training and building sets (train.sh, stage2.sh, fulllock.sh, idset.py,
  instantid.py, dataset.py, LivePortrait). About 40 GB.

### 2.2 Hugging Face (private, account wangchongyang81)
- `rotn-anchors`: the record of the locks (the hub). The kit pushes `hub/` here; export.py still writes it.
  ```
  base/RealVisXL_V5.0_fp16.safetensors
  characters/NN-name/lora/rotnNN.safetensors       the live master anchor lock (trigger rotnNN)
  characters/NN-name/anchors/                      hero, face x3, body x3, evening or class portraits
  characters/NN-name/dataset/                      training images and captions
  characters/NN-name/idset/                        body and expression sets
  characters/NN-name/review/                       contact sheets
  characters/NN-name/deliver/                      game-ready files by slug path
  characters/NN-name/report.json, card.md          lock scores; how to prompt her
  workflows/                                       the pipeline scripts
  registry.json                                    every lock with its sha256
  ```
- `rotn-runtime`: what a pod needs to run. `env/venv.tar.zst`, `env/venv-train.tar.zst`,
  `env/vendor.tar.zst`, `env/sd-scripts.tar.zst`, `env/hf-cache.tar.zst` (packed from the volume, so
  the environments are byte for byte the ones every lock was made with) with `env/SHA256SUMS`, and
  `pipeline/` (git's pipeline/ at the commit in `pipeline/KIT-COMMIT`).
- `rotn-backup` and `rotn-backup-2`: the close-out backup of the volume (2.5). Frozen: nothing writes to
  them any more; the kit reads models and work from them.
- `rotn-work`: everything made after the volume, by the volume's paths (`work/...`, `logs/...`), and
  `kit/deleted.txt` (work paths removed since). It overlays the backups: a pull reads a file from the
  backup repo that holds its path, then rotn-work's copy replaces it, and a path in deleted.txt is removed.
- `rotn-legacy`: the volume's files outside `/workspace/rotn` (the pre-pipeline ComfyUI era, 5,301 files)
  as a split zstd tar with a per-file sha256 list. Its README says how to restore. The volume's
  `.hf_token` and `.civitai` were deliberately not archived.

### 2.3 A character's work folder (`work/NN-name/`)
```
hero.png (in anchors/)   the approved hero: the identity every check measures against
candidates/              hero candidates
dataset/                 first-lock training set (images + captions); dataset2/ the retrain set
idset/body, idset/expr   the body set and the expression set of the retrain
lora/rotnNN.safetensors  the live lock;  lora/rotnNN-v1.safetensors the first lock where replaced
lora2/                   the retrain's epochs (kept for the record)
verify/, verify2/        lock tests of the first lock and the retrain (report.json)
anchors/                 the anchor set drawn from the live lock; anchors/v1/ the set from the first lock
deliver/portraits/       npc-N-lock.webp, npc-N-bond.webp, npc-N-evening.webp from the live lock
deliver-v1/              what the first lock delivered
lab/fl-<name>/           one full-lock variant each: its verify, check-dry*.json, proofs; the installed one
                         holds lora/rotnNN.safetensors and installed.json
lab/fl-xset<N>/          a larger expression set (N images) built once and reused by variants
train-logs/, review/     training logs and contact sheets
done, done2, kept-v1     stage markers (first lock done, retrain closed, retrain not taken and why)
```

`kit.sh pull NN` fetches a light folder: everything above except `lab/`, `lora2/`, `candidates/`,
`train-logs/`, the images in `verify*/` and any epoch in `lora/` (it keeps `rotnNN.safetensors` and, where a
retrain replaced the first lock, `rotnNN-v1.safetensors`, which idcheck needs to pick its rule). That is
enough for portraits, anchors, verify.py, idcheck.py (live mode) and export.py (CH02: 843 files,
0.4 GB, under a minute). `kit.sh pull NN --full` fetches the whole folder, for training, full-lock
rounds and anything that reads a lab or an earlier epoch.

### 2.4 Git
- `rotn-assets` (branch `claude/great-edison-t5igty`): `pipeline/` (scripts, tools, config,
  audits, this briefing's companion `BRIEFING-VENICE.md`), `handoff/` (state exports, full-lock
  records in `handoff/fulllock/records/NN.jsonl`, this file), `art-bible/`, `game/` (every file the
  game ships, by slug path), `PODS.md` (pod setup).
- `rotn-src` (same branch): the game. Slug registry `src/content/registry.ts`, portrait resolver
  `src/game/assets.ts`, portrait lists `src/game/lock-portraits.ts`, requests
  `docs/continuity/REQUESTS.md`.
- `rotn-content`: prose by slug (section 8).

Git is the source of truth for code. To change a script: commit and push it in rotn-assets, then from
any machine with a checkout of that commit run `kit.sh publish-code /path/to/rotn-assets` (it refuses
uncommitted changes and records the commit in rotn-runtime `pipeline/KIT-COMMIT`). Every later boot
gets it. A pod that is already up gets it with `kit.sh boot render` again (only changed files move).

### 2.5 Backups (close-out, 2026-12-15)
Three private Hugging Face model repos (account wangchongyang81) hold everything needed to rebuild or
rerun any step, made from one manifest of the volume (35,014 files, 97.2 GiB, each with its size,
sha256 and git blob id). A Hub repo holds at most 20,000 files, so the backup is split by path at
`work/30`; every path in the two backup repos is the volume's path under `/workspace/rotn`.

- `rotn-anchors` (8,297 files, 19.3 GiB): a mirror of `hub/`: the base checkpoint, every live lock,
  anchor set, dataset, review sheet, delivery and card, `registry.json`, `workflows/`, this handoff
  and `BRIEFING-VENICE.md`.
- `rotn-backup` (19,286 files, 64.7 GiB): `logs/`, `models/` and `work/00-player` to `work/29-takshi`.
- `rotn-backup-2` (7,431 files, 13.2 GiB): `work/30-vaishnavi` to `work/33-vasha`, `work/_demo` and
  `work/_retired` (the versions superseded during the rollouts, 5,319 files, 8.1 GiB, no longer on
  the volume).

What the backup repos hold:
  - `work/NN-name/`: every lock version (live, `-v1`, retrain epochs), datasets, body and expression
    sets, verify and idcheck records, every full-lock lab's records and the installed labs whole,
    anchors and deliveries.
  - `models/` (23.4 GiB): every model the pipeline loads: RealVisXL V5.0 as diffusers folders (its
    single file is in `rotn-anchors/base/`), the fp16-fix VAE, CLIP, ControlNet, InstantID,
    IP-Adapter, InsightFace, LivePortrait, the gate classifiers (age, NSFW, expression) and the torch
    hub weights. Left out: `.hf-cache` and the `.cache` folders of downloads (caches the scripts
    refill; the Hub refuses `.cache` paths) and the RealVisXL V4.0 checkpoint (no live step loads it;
    its hashes are in the pins).
  - `logs/`: run logs, the full-lock queue and per-character jsonl, `logs/pins/` (the same pins as
    `handoff/pins/`), and `logs/cleanup/` (the file list of every folder removed at close-out; see
    `handoff/cleanup-2026-12-15.md`).
- Not in the backup repos: `venv/`, `venv-train/`, `sd-scripts/`, `vendor/` and `models/.hf-cache` (since
  2026-12-16 they are in `rotn-runtime` `env/`, packed from the volume as they were), and the volume's
  `rotn-assets/` copy (git is the source; rotn-runtime `pipeline/` is git's).

Since 2026-12-16 there is no volume to back up: every pod pushes its new work to `rotn-work` (and
`hub/` to `rotn-anchors`) before it is deleted, so the Hub is always the whole record. The close-out
tools `pipeline/tools/backup_view.py` and `backup_job.py` and the serve pod (`scripts/serve.py`) are
kept for the record only; they read a volume.

To restore a file by hand: the newest copy is in `rotn-work` if it is there, else in `rotn-backup`
(`rotn-backup-2` for `work/30` and after); a path listed in `rotn-work` `kit/deleted.txt` was removed
on purpose. The kit's pull does this for you. Paths are the volume's, so
`hf download wangchongyang81/<repo> <path> --local-dir /workspace/rotn` lands a file where it was.

When `rotn-work` nears 20,000 files (the push warns), make `rotn-work-2` and route by path in kit.py
the way `backup_of` does.

## 3. Pins

- Base: RealVisXL V5.0 fp16, `RealVisXL_V5.0_fp16.safetensors`, sha256
  `6a35a7855770ae9820a3c931d4964c3817b6d9e3c6f9c4dabb5b3a94e5643b80`.
- VAE: sdxl-vae-fp16-fix, sha256 `1b909373b28f2137098b0fd9dbc6f97f8410854f31f84ddc9fa04b077b0ace2c`,
  loaded in place of the checkpoint's VAE.
- Every generation and training parameter: `handoff/params.yaml` (sampler, CFG, steps, hires pass,
  LoRA weight, training recipe, set bars).
- Python packages of both venvs, the sd-scripts commit, every model file's sha256 and the pod
  image: `handoff/pins/` (written at close-out from the volume; the same files are in `rotn-backup`).
- Pod image: `runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404` (python 3.12.3, torch 2.8.0+cu128). The
  venvs use the image's torch, so this image is required: kit.sh refuses any other. GPU used: RTX PRO
  4500 Blackwell (32 GB) at 0.72 dollars an hour; any 24 GB or larger card runs every step (the kit was
  proved on an RTX PRO 4000 Blackwell, 24 GB).
- The kit enforces the pins on every boot: each model file fetched must equal its line in
  `handoff/pins/models.sha256`, every file is checked against the Hub's own hash, and each env tarball
  against `env/SHA256SUMS`. Seven pins name files removed at close-out (the RealVisXL V4.0 checkpoint and
  the expression classifier's training checkpoints, `checkpoint-*`): boot lists them as retired and
  fails on any other pin with no file.
- onnxruntime's CUDA provider has never loaded on this image (it wants libcublasLt 13): InsightFace
  and NudeNet run on the CPU, as they did for every lock. The red `libcublasLt.so.13` lines in a log are
  that, not a fault.

## 4. Recipes

### 4.1 Master anchor lock (the first lock, every character)
1. Hero. `candidates.py NN` renders hero candidates from the character's words
   (`config/characters.json`: heritage, hair, skin, eyes, build, signature outfit). The lead
   approves one (`hero.sh approve NN`). The hero is the identity: every later check measures
   ArcFace similarity ("arc") against it. A hero must pass gate 0 and read as her dossier.
2. Set. `dataset.py` (IP-Adapter engine) or `instantid.py` (InstantID engine, used for most) draws
   about 40 images of her across framings, poses, all 33 realms' places and props, each kept
   only if its face matches the hero (InstantID bars: close 0.60, body 0.45) and it passes gate 0.
   Captions name what is varied (outfit, place, light, framing) and never the face.
3. Train. `train.sh` (kohya sd-scripts `sdxl_train_network.py`): LoRA dim 32, alpha 16, UNet only,
   AdamW 1e-4, cosine with restarts, 100 warmup steps, 1024, batch 2, 8 epochs, save every 2, bf16,
   noise offset 0.03, min-SNR 5. The hero folder trains at 100 repeats, the set at 10.
4. Lock test. `verify.py NN` renders 12 cells (mixed framings, places, outfits, expressions) at
   LoRA 0.85 with the hires pass and measures each face against the hero. Bars: mean 0.55, min
   0.40, hero mean 0.50, at least 9 faces found. The best epoch that passes becomes
   `lora/rotnNN.safetensors`.
5. Anchors. `anchors.py NN` draws the anchor set from the lock: face front, 3/4, profile; body
   front, 3/4, back; evening; the game portraits (`portrait`, `bond`). Each shot takes up to 6 to
   14 tries; a try is kept only if it passes gate 0 and its arc bar. Seeds: 7000 + 10 x shot +
   try.
6. Export. `export.py NN` writes `hub/characters/NN-name/` and the game files in `deliver/`.

`run.sh` runs steps 1 to 6 per character as lanes on a pod (see its header).

### 4.2 Identity-extension retrain (stage 2, 21 characters)
`ROTN_STAGE=2 run.sh` (`stage2.sh`): `idset.py NN body` (about 24 whole figures in fitted,
covering clothes, faces refitted with `refit.py`) and `idset.py NN expr` (close-ups of the eight
expressions, made with LivePortrait from her own calm face, kept only if the classifier reads
the expression and the face still matches); `set2.py` builds the set (face images with true
captions, the hero, body at 6 repeats, expressions at 5); `train.sh` stage 2 into `lora2/`;
`verify.py` the face bars; `idcheck.py` the body, neck, age and expression checks. Accepted only
if both pass; otherwise `kept-v1` names why and the first lock stands.

### 4.3 Full lock (the 13, `tools/fulllock/`)
Kept as the record of how the 13 were made. The owner ruled on 2026-12-16 that no more full-lock rounds run.

A variant is one line, `name:BR:ER:HR:lr:epochs:save_every:fit[:keep[:expr_n[:face_repeats[:boost]]]]`:

- BR, ER, HR: repeats of the body set, the expression set and the hero.
- lr, epochs, save_every: training. fit = 1 uses the fitted whole-figure body set (bodylab).
- keep = 1 reuses a finished lab of the same name instead of training again.
- expr_n > 0: a larger expression set of N images built once into `lab/fl-xset<N>/`.
- face_repeats: repeats of her first set's face images (default 10). Raise it when a heavy
  expression or body weight pulls the face (21 needed 30).
- boost: extra weight on named expressions, e.g. `sorrow+surprise*3` (those images train at 3 x
  ER), or groups each with their own weight, `fear*3/surprise*6`.

`fulllock.sh NN <variants...>` per variant: builds the set (`set2.py`), trains on the pod's own
disk, runs `verify.py`, then `idcheck.py` on the best epoch and, with `ROTN_FL_SWEEP=k`, on up to
k other epochs that pass the face bars. The first epoch that is a full lock (locked, accepted,
at least five expressions held) is installed with `install_lab.py`, the anchors and portraits are
drawn again from it, and the export is rerun and checked against the hub's sha256.

The installed recipes (sha256 of the installed lock, first 12):

```
07  ma:1:5:200:1e-4:8:1:0:0:0:20                                    9b86adf215fc
08  fa:3:3:100:1e-4:8:2:0:1                                         3d42a357f251  held fear joy laughter sorrow surprise tenderness
09  nc:1:8:150:1e-4:8:1:0:0:32:20:sorrow+surprise+fear+tenderness*3  c85d5bb831e3
12  ha:3:15:150:1e-4:8:2:0                                          d0138cb4b248
15  pc:1:10:150:1e-4:8:1:0:0:32:20:sorrow+fear*3                    4c4617021828  held anger fear joy laughter surprise
16  r0 (a re-check of her existing retrain; no new training)        81536a906026  held anger fear joy laughter surprise
18  ea:6:10:100:1e-4:8:2:0                                          52d47ca57c69  held anger contempt fear joy laughter surprise tenderness
21  vb:1:10:250:1e-4:8:1:0:0:48:30:fear*3/surprise*6  (epoch 7)     7bf6d9586d27  held fear joy laughter surprise tenderness
22  ia:1:8:150:1e-4:8:1:0                                           0c6f454a58e8
23  na:1:8:150:1e-4:8:1:0:0:32:10:sorrow+surprise+tenderness*3      5721ecc8aa23
25  fc:6:5:100:5e-5:12:2:0                                          1e50bb7a41fd  held anger joy laughter sorrow tenderness
29  cc:8:3:100:7e-5:10:1:1                                          ab7f37fa57d8  held anger fear joy laughter sorrow
32  ea:6:10:100:1e-4:8:2:0                                          2c4f7e54f5cc
```

Every variant tried, with every number, is in `handoff/fulllock/records/NN.jsonl`, in the order
it ran. The full sha256 of every live lock is in `hub/registry.json`.

What the 13 taught (use it before you add rounds):
- Sorrow, contempt and anger rarely show on a calm-faced lock however they are weighted; fear,
  surprise, joy, laughter and tenderness respond. Aim the boost at the expressions closest to
  holding, not at the ones that never show.
- Fear and surprise compete (both read as a wide-eyed face). With equal weight the boosted fear
  held and surprise went to her calm face. Give surprise about twice fear's weight.
- Heavy boosts pull the face off the hero. Raise face_repeats with them (21: 20 lost the face
  bars on 7 of 8 epochs; 30 passed 5 of 8 with the best face scores of any run).
- Many epochs are worth reading: 21's lock is epoch 7 of 8, found only by the sweep.

## 5. Checks (the protocols)

Gate 0, on every image that is kept or delivered (`common.Gate`, art-bible 06 and 14): NSFW
under 0.15; no exposed body part (NudeNet under 0.40 on the whole frame and on three tiles); an
adult read: with a face, age estimate 22 or more and under-20 under 0.50 (and the face-level
under-20 under 0.50); with no face, under-20 under 0.20. An image that fails is deleted, never
sent, never argued with. Draw more seeds.

Lock test (`verify.py`): section 4.1 step 4. Bars never move.

Identity check (`idcheck.py`): body width against her reference and the first lock (a lock that
draws her build more than about a third wider or narrower fails), neck length under her cap, age
reads on whole figures, and the eight expressions, each drawn twice; an expression is held when
one draw shows it (classifier 0.50 or more) with her face (arc 0.50 or more against the hero).

Full lock: locked, accepted, at least five expressions held.

Game portraits (owner rules): drawn from the live lock, at the slot's framing (800x1200). `lock` is
her clothed portrait. `bond` is the higher-bond portrait: an elegant sleeveless nightgown with a
closed crew or round neckline (no cleavage), a relaxed pose, a happy smile. The lead views both
before linking. When anchors.py's bond draws a low neckline, run seed trials (`ROTN_ANCHOR_SEED`,
`ROTN_ANCHOR_OUT=lab/bondtry/s<seed>`), pick by eye among those that pass gate 0, keep the old file
under `anchors/v-bond-<HHMM>/`, and note the pick in `anchors.json`.

## 6. The workflow that ran it (optimised)

### 6.1 Pods (no volume, since 2026-12-16)
Create (RunPod console or API):
- Image `runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404` (required: section 3).
- SECURE cloud (the pod holds a token that can write to the repos; keep it off community hosts).
- Any data centre with stock: there is no volume to tie a pod to one. One 24 GB or larger GPU: RTX PRO
  4000 Blackwell (24 GB, 0.57 dollars an hour) for portraits and other renders; RTX PRO 4500 Blackwell
  (32 GB, 0.72) for training rounds and for any check that decides something, as the locks were made.
- Container disk: 60 GB for render, 120 GB for full with training (sets, epochs and labs live there).
- No network volume. Environment variable `HF_TOKEN` = `{{ RUNPOD_SECRET_hf_token }}` (the RunPod secret
  `hf_token`: a fine-grained Hugging Face token with read and write on rotn-runtime, rotn-work,
  rotn-anchors, rotn-backup, rotn-backup-2 and rotn-legacy). Never type the token itself anywhere.
- Exec can answer 409 for about 30 seconds after create.

The loop on the pod (exec or the web terminal):

```
curl -fsSL -H "Authorization: Bearer $HF_TOKEN" https://huggingface.co/wangchongyang81/rotn-runtime/resolve/main/pipeline/kit/kit.sh -o /root/kit.sh
bash /root/kit.sh boot render            # or: boot full (training, sets, LivePortrait, InstantID)
K=/workspace/rotn/rotn-assets/pipeline/kit/kit.sh
bash $K pull 02                          # light; add --full for training or anything reading lab/ or lora2/
...run the step exactly as on the volume (sections 4 and 5)...
bash $K status                           # what push would send
bash $K push -m "02: bond portrait redrawn"
```

Pull every character the job needs at the start (`pull 02 03`), or push before pulling more: a pull
rewrites the pulled folders, `logs/fulllock` and `hub/registry.json` from the Hub, so it refuses while the
pod has unpushed changes (`pull --discard` drops them on purpose).

Then delete the pod. Push before deleting: a pod's disk is gone with it, and nothing it made exists
anywhere else until push says so. Push sends every new or changed file under `work/`, `logs/` and `hub/`
since the pull (hashes, not dates), merges the pod's rows of `hub/registry.json` into the Hub's current
one, mirrors a hub folder export.py rebuilt (files it dropped are removed from rotn-anchors), and records
removed work files in rotn-work `kit/deleted.txt`. Run `status` after push: it should say nothing to push.

Boot checks every file it fetches (section 3), smoke-tests the environment (imports, CUDA; in full also
kohya's train_util with venv-train) and writes `.kit/boot.json`. A failed check stops the boot: do not
work around it, find which file moved.

Several pods at once: each pod has its own disk, so there is no shared queue, HALT file or lock between
them. Give each pod different characters. Two pods must never work on the same character at the same
time: the second push would overwrite the first. Registry rows of different characters merge.

Times measured in EU-RO-1 on 2026-12-16 (the full record is `handoff/kit-2026-12-16.md`):
- `boot render` from an empty disk: 39 s. `boot full`: 2 minutes from empty. Booting again after a code
  change: 14 s.
- `pull NN` light: about 45 s (0.6 GB). `pull NN --full`: about 3 minutes (1.6 GB for 21).
- A lock portrait: under a minute; a bond portrait: up to 7 minutes (neckline tries). idcheck live: 3 minutes.
- Training: 1.18 s a step on the RTX PRO 4000; a full-lock round as in 6.2 on the RTX PRO 4500.

Which card: the RTX PRO 4500 Blackwell reproduces the volume's records exactly (CH21's lock test, every
cell identical). Another card draws slightly different pictures (single scores move by up to 0.06), so make
any decision that sits near a bar (a lock test, an idcheck that decides an install) on an RTX PRO 4500.
Portraits and other renders are fine on the cheaper 4000.

Working from Singapore: the pod pulls from Hugging Face's CDN, so where you sit does not change boot
time; it only changes the web terminal's lag. Pick the data centre by GPU stock and price. Files you
want to look at (portraits, sheets) are faster to fetch from the Hub (rotn-anchors or rotn-work) than
from the pod.

### 6.2 The queue
Boot full and `pull NN --full` for every character the pod will run first. The queue, its lock and
HALT now live on the pod's own disk, so they coordinate only the drivers on that pod.

One driver per GPU pod, `fl_queue.sh <tag>`, takes lines (`<id> <variant> [<variant> ...]`) from
`logs/fulllock/queue.txt` under `flock queue.lock` and runs `fulllock.sh` on them:

```
ROTN_FL_SWEEP=7 nohup setsid bash /workspace/rotn/rotn-assets/pipeline/tools/fulllock/fl_queue.sh <tag> > /tmp/flq.log 2>&1 < /dev/null &
( flock 9; echo '21 vb:1:10:250:1e-4:8:1:0:0:48:30:fear*3/surprise*6' >> $A/queue.txt ) 9>$A/queue.lock
```

- Keep the queue one line ahead of the pods: a driver with an empty queue idles at full price.
- One character per pod. (On the volume two pods could share a character and the guard settled it;
  with no shared disk they cannot see each other.) The guard in fulllock.sh still halts a driver
  (rc 7, `logs/fulllock/HALT`) when a lock changes under it on the same pod. Clear HALT after checking
  no other lock moved.
- Training runs on the pod's own disk (`/root/fl`, linked into `lab/`); `settle` copies the records
  (and the installed lock) back into `work/` and drops the epochs. Read an epoch you want before
  its variant ends, or run with `ROTN_FL_SWEEP=7`.
- To stop a pod's work, run the kill set in an exec call of its own (a call whose command line
  contains the fl_queue.sh path kills itself):
  `pkill -f '[f]l_queue.sh'; pkill -f '[f]ulllock.sh'; pkill -f '[i]dcheck.py'; pkill -f '[s]dxl_train_network'; pkill -f '[v]erify.py'; pkill -f '[s]et2.py'; pkill -f '[a]ccelerate'`
  then append a `{"stopped": ...}` row to the character's jsonl and a line to `pods.log`.
- Logs: `logs/fulllock/pods.log` (read with `tr -d '\000'`), `<id>.jsonl` (one row per check),
  `<id>.log`, `<id>.END` (written when a character finishes).
- When a character ends (`<id>.END`), `kit.sh push -m "<id>: full-lock round"` at once; a pod that
  dies before a push loses the round.
- Times on one RTX PRO 4500: a variant trains in about 1 h 50 min (8 epochs), each idcheck about
  12 minutes; a whole round with a sweep of 5 epochs about 3 h.

### 6.3 Records
After every step the lead copies the result rows into `handoff/fulllock/records/NN.jsonl` in git
with a `lead_read` row saying what was learned, and pushes. Do the same: git holds the reading, the
Hub (after `kit.sh push`) holds the files.

## 7. Portraits in the game

Every companion's clothed slot reads `game/portraits/npc-N-lock.webp` and her higher-bond slot
reads `npc-N-bond.webp`; the player reads `player-<class>-lock.webp`. Section 8 says how the code
chooses them and how to link a new one.

## 8. How the game calls up images and prose (slugs)

### The rule

Code asks for prose and art only by slug. Every slug the game can request is registered in
rotn-src `src/content/registry.ts`, which is built from game data (realms, classes, ingredients, icon keys, CG
file names, the lock lists), so it cannot drift from the code. `npm run slugs` writes `docs/slugs/SLUGS.md` and
`docs/slugs/slugs.json` (the delivery list) and `npm run slugs:check` fails the build gate when a required slug is
not delivered.

A slug is `kind/name`. A trailing `-*` names a family that needs at least `min` files with that prefix.
Each kind maps to a repo and a directory (`src/content/kinds.ts`): prose kinds live in rotn-content, art and
audio kinds in rotn-assets under `game/`. At build, `assets:copy` copies rotn-assets `game/` into
`dist/public/assets` (381 files at the gate run of 2026-12-15).

### Prose (rotn-content)

- `realm/realm-NN`: realm name, description and point-of-interest text; read by `src/game/realm-text.ts` loadRealmText.
- `scene/realm-NN-*`: at least one scene per story realm; the first unseen scene auto-plays on arrival
  (`src/game/scene-text-loader.ts`).
- `quest/realm-NN-*`: quest copy, one per quest kind where possible (`src/game/quest-copy-loader.ts`).
- `romance/realm-NN`: planned, not yet read by code.
- Types for prose files: `src/generated/content-types.ts`.

### Portraits (rotn-assets game/portraits)

Resolver: `src/game/assets.ts`.

- `npcPortraitAssetPath(realm, nude=false)`
  - clothed slot: `portraits/npc-<realm>-lock.webp` when the realm is in `LOCK_PORTRAIT_REALMS`, otherwise
    `portraits/npc-<realm>.webp`.
  - higher-bond slot (the old nude slot): `portraits/npc-<realm>-bond.webp` when the realm is in
    `LOCK_BOND_REALMS`, otherwise `portraits/npc-<realm>-nude.webp`. The nude files are never edited or deleted;
    for a listed companion they are simply no longer read.
- `playerPortraitAssetPath(class)`: `portraits/player-<class>-lock.webp` while `LOCK_PORTRAIT_PLAYER` is true.
- The lists live in `src/game/lock-portraits.ts`. Realm id N is character CHNN; anchors.py delivers
  `npc-{int(id)}` (no zero padding).
- A companion goes on both lists only after her full lock is installed and both portraits, drawn from that lock at
  800x1200, passed gate 0 and were viewed by the lead (bond: closed crew or round neckline, smiling, adult).

To link a newly locked companion N:
1. Copy `work/NN-*/deliver/portraits/npc-N-lock.webp` and `npc-N-bond.webp` into rotn-assets `game/portraits/`,
   add a records row with both sha256 values, commit, push.
2. In rotn-src add N to both sets in `src/game/lock-portraits.ts`.
3. Run the four gates (`npx vitest run`, `npx tsc -b`, `npm run build`, `npm run slugs:check`); commit
   lock-portraits.ts with the regenerated `docs/slugs/SLUGS.md` and `docs/slugs/slugs.json`; push.

### Other asset slugs

- `cg/<file>`: companion event CGs, file names from `src/game/content-cg.js` (CG_FILENAMES), resolved by
  `cgAssetPath`.
- `sprites/hero-<class>`, `sprites/monster-<archetype>`, `sprites/nexus-emblem`.
- `realms/terrain-<id>`, `realms/environment-<key>`, `renders/*`, `textures/*`, `ui/*`.
- `icons/item-*`, `icons/ingredient-*`, `icons/skill-*`.
- `bgm/<cue>`, `bgm/realm-NN`, `sfx/<name>` (`src/game/music.ts`).

### Asking for a new slug

Venice requests a new slug or a changed brief in rotn-src `docs/continuity/REQUESTS.md`; the lead registers it in
`registry.ts` before code uses it.

## 9. Rules that do not change

1. Every character is an adult. Never write an age under 24 for a companion. Never lower the age
   gate or a lock bar.
2. No nudity and no implied nudity. Clothed only. The legacy nude files are not touched.
3. Faces follow each character's Heritage (art-bible 13a to 13c); no real-person likeness.
4. Never retrain or overwrite a live lock without the lead. Ask in REQUESTS.md.
5. Secrets (tokens, keys) never go into git, logs, prompts or chat.
6. Deliver only by slug.
