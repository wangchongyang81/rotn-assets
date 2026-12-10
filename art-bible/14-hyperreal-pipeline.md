# 14 — Hyperreal pipeline and anchor locks

How anchors (07) and identity LoRAs are produced on RunPod. Binding for every
companion and the player. Rotn-src D57 records the decision. The audit of the
first full run is `pipeline/AUDIT-2026-12-10.md`.

## Stack
| part | choice | why |
| checkpoint | `SG161222/RealVisXL_V5.0` (SDXL, licence openrail++), VAE `madebyollin/sdxl-vae-fp16-fix` | hyperreal skin and cloth, commercial use allowed; the VAE gives no black frames in fp16 |
| sampler | DPM++ 2M Karras, CFG 5, 30-32 steps; prompts past 77 tokens are encoded in 75-token chunks (`common.Long`) | wardrobe, place and house style are never cut |
| hires pass | 1.5x img2img at 0.35 denoise on the same checkpoint (anchors only) | keeps one look |
| set engine | InstantID: the IdentityNet ControlNet of `InstantX/InstantID` on the hero's antelopev2 embedding, face tokens off, face pass at guidance 3.5 | holds the hero's face at 0.73-0.78 ArcFace per image (probes on two heroes) where IP-Adapter Plus Face held 0.50-0.60 |
| look tokens | IP-Adapter Plus Face (`h94/IP-Adapter`, sdxl vit-h) at 0.5, inside a head mask, in the face pass | the IdentityNet sees no hair or skin; a picture of the hero does, and the mask keeps her room and clothes out |
| LoRA training | kohya sd-scripts, SDXL LoRA, UNet only | proven, scriptable |
| safety gate | `Falconsai/nsfw_image_detection`, NudeNet 3.4.2 exposed-part detector, `nateraw/vit-age-classifier` on the frame and on every face, insightface age estimate | enforces the 00 floor automatically |
| identity score | InsightFace ArcFace (buffalo_l) cosine | measures the lock with a model that did not condition the set |
| reads | `openai/clip-vit-large-patch14` zero-shot: heritage, hero reads, outfit cover, back view | rank and warn; a person approves |

The checkpoint is held fixed for the whole project. Its SHA-256 is recorded in
`registry.json` on the hub (below) and every asset row cites it.

**Licences.** RealVisXL, the VAE, InstantID's weights, IP-Adapter and CLIP allow commercial
use. InsightFace's pretrained packs (antelopev2, buffalo_l) are released for non-commercial
research. They condition the sets and score the locks; no InsightFace weight is in a LoRA or an
image. Before the game ships commercially the owner decides: a licence from InsightFace, or a
rebuild of scoring and conditioning on a permissively licensed face model.

## Infrastructure
- Network volume `rotn-vol` (39dhm3ia6u, 150 GB, EU-RO-1). Layout:
  `/workspace/rotn/{models,venv,venv-train,sd-scripts,vendor,rotn-assets,work,logs,hub}`.
  `work/NN-name/` holds every step's output; `hub/` is the published mirror.
- Pod: RTX PRO 4500 Blackwell 32 GB, Secure Cloud, EU-RO-1, $0.72/h. A second pod on the same
  volume doubles the pace at the same cost per character.
- Pods are created for a batch and deleted at the end of it. Nothing runs idle.
- `setup.sh` builds the two virtualenvs, fetches every model and pins the InstantID community
  pipeline (diffusers v0.35.2) into `vendor/`. insightface runs on the CPU (the onnxruntime
  build does not load on CUDA 13); `common.py` caps its threads, because the pod shows the
  host's 112 cores and may use about 24.

## Per character — the master anchor lock
Same steps for the 33 companions and the player (`00`, trigger `rotn00`, art-bible 13d).
Scripts: `rotn-assets/pipeline/scripts/`; `run.sh <id ...>` is a lane that runs them in order
and skips finished steps. No real-person image is used anywhere: identities come from the prompt alone.
1. **Prompt** (`common.py`). The dossier's anchor tokens (the look: hair, skin, eyes, build),
   its signature wardrobe, the realm `Land` and Holy `Light`, the house prefix and negative. The
   Dark light variant never enters a lock prompt. Player hero wears the sage look. The prompt
   states an age: the design age, or the token line's `prompt age` where faces render younger
   than they should read (13, lock tokens).
2. **Candidates** (`candidates.py`). 48 at 1024x1536, seeds 1000-1047, CFG 5, 32 steps. The
   prompt leads with the framing, a half-body portrait from the waist up: the face stays large
   enough to carry the identity and the clothing is still in view. The tokens after it still
   decide the frame, so the hero prompt drops footwear and hand-held things from the signature
   and its negative names full-length and wide shots. The hero is asked for a calm, closed-mouth
   face looking into the camera, and every head covering, face paint and eyewear is in the
   negative. Gate 0 on every image; rejects are never kept. A pool belongs to one prompt
   (`prompt.txt`): `candidates.py <ids> 6` is a preflight whose images a changed prompt replaces,
   and a full pool of another prompt stops the step until the character is retired.
3. **Pick** (`pick.py`) proposes; the lead approves. A candidate needs one face at least
   120 px wide, detected at 0.80 or better and turned no more than 30 degrees from the camera,
   CLIP must read the dossier heritage rather than South Asian, and its face crop
   (`anchors/hero-face.png`, what the set engine and the training see) must pass gate 0 as an
   image of its own. What is left is ranked by the hero reads (`pick_prefer`: head uncovered,
   calm mouth, plus the dossier's own hair or skin where SDXL drifts), by the adult read of frame,
   face and crop, by prompt score, and frontal, larger faces first. The reads only rank and
   warn. Nothing is trained on a hero until the lead has looked at `review/hero-card.jpg` and run
   `hero.sh approve NN`. The review asks, in order: dossier heritage; clearly adult and a healthy
   24-25; clothed; the dossier's hair colour and style; head uncovered; a clean, calm face
   looking into the camera; no defects. The card prints the adult read: under 0.2 is clear, 0.3
   or more will cost the set many images at gate 0.
   - `hero.sh repick NN [SEED]` proposes another candidate (the best-ranked, or the one named).
   - `hero.sh face NN SEED` is for a fantasy hair colour that pulls the face off its heritage
     (golden on an Egyptian, orange on a Maya): `hero_from_face.py` renders 24 new candidates
     with that candidate's face held by the IdentityNet, under the hero prompt with the hair
     moved to the front, and the pick runs again over the whole pool.
   - `hero.sh hair NN SEED '#rrggbb'` is for a colour that still will not render (Savitri's
     orange went to her gown and the light in 27 candidates of 27): `hero_hair.py` finds the
     hair of that candidate by its hue, its grain and its place on the head, tints it, and has
     the checkpoint render it again inside that mask only. The face is the candidate's own
     pixels. `review/hair-SEED.jpg` shows the mask and the tint.
   - `hero.sh retire NN` clears the character after a token fix; a lane renders a new pool.
   - A pool with the right face in the wrong clothes needs no new pool: only the hero's face
     feeds the set, so the wardrobe tokens are fixed, the hero approved and the outfit checked
     on the anchors sheet.
4. **Set** (`dataset.py`, `instantid.py`). 40 images, each a random draw of framing, pose,
   place (own realm and others), prop, light, wardrobe and expression
   (`config/variations.json`), so the lock holds in any pose, environment or prop. A try is two
   passes on one seed: a 14-step plain draft gives the composition and the face keypoints, then
   the face pass renders the prompt with the hero's face there (IdentityNet at 0.8, raised to
   1.0 on low yield) and the hero's hair and skin on the head. A draft with no single face, or
   an outfit barer than its caption (CLIP read, `common.Outfit`), is dropped before the face
   pass. A kept image passes gate 0, shows one person, wears what its caption says, and sits at
   ArcFace 0.60 to the hero (0.45 for body framings, at most half the set). 24 images are enough
   to train. The build stops when 30 scored faces have a median under 0.50: that hero does not
   carry and is re-picked. Captions omit identity, so the trigger carries it. `dataset.json`
   records the engine and its settings; a top-up never mixes two.
   (`ROTN_SET_ENGINE=ipadapter` is the first engine: one pass of IP-Adapter Plus Face. Its sets
   sat 0.53-0.68 from their heroes, too loose for 18 of the 34 faces to lock from.)
5. **Train** (`train.sh`). SDXL LoRA, UNet only, rank 32, alpha 16, AdamW, lr 1e-4,
   cosine with restarts, batch 2, 8 epochs saved every 2, bf16, trigger `rotnNN`. One training
   per card: the lock is taken first, and a lane that finds it held does other work meanwhile
   (see Lanes: a free training lock is the first thing a lane looks for).
   Before training, `dataset.py --topup` raises a set whose mean ArcFace is under its target
   (0.65) by swapping its weakest images, a set whose centroid is under 0.75 from the hero is
   parked, and `hero_set.py` adds the hero's face crop with 100 repeats (about a fifth of an
   epoch), so the lock cannot average out to a lookalike.
6. **Verify** (`verify.py`). Each saved epoch renders the same 12-cell matrix of unseen
   pose/place/prop combinations, a third in other realms. An epoch locks when
   mean ArcFace ≥ 0.55 and min ≥ 0.40 against the set's identity (the mean embedding of its
   images), mean ≥ 0.50 against the hero itself, and ≥ 9 faces pass gate 0. Of the epochs that
   lock, the one closest to the hero is copied to `rotnNN.safetensors`. No bar moves.
   A cell whose face is under 112 px wide (ArcFace's own input) is measured after the 1.5x hires
   pass of step 7, as a body shot is delivered: a lock that obeys "full body" draws faces of
   about 80 px at this size, which score 0.27-0.39 before that pass and 0.47-0.61 after it.
   A face turned more than 60 degrees that is still under 112 px wide after that pass is not
   scored, as a back view with no face is not: three locks failed on that one cell alone while
   locks whose cell happened to show no face passed. The limit is real (see the Venice briefing).
7. **Anchors** (`anchors.py`). LoRA at 0.85 plus the 1.5x hires pass: face front,
   three-quarter, profile; body front, three-quarter, back; companions add `evening`
   (delivered as `portraits/npc-N-evening`), the player adds four class portraits
   (sage, warrior, merchant, rogue, delivered as `portraits/player-<class>` at 683x1024).
   Scene portraits, the profile and the back view run the LoRA at 0.65, because at full
   strength it pins the set's framing and head turn. Body shots repeat the look tokens (the
   lock's hair cue fades on a small face). Each shot takes the first try that passes gate 0,
   matches the hero and wears what its token names (the outfit read ranks front views; a
   person reviews every sheet). A set with a shot missing is not complete: the character is
   parked until `redo_anchors.sh NN <shot>` has rendered it.
8. **Export** (`export.py`). Copies the character into the hub mirror (weights are links)
   and writes `registry.json` (checkpoint and LoRA SHA-256, seeds, scores). The hub is a
   snapshot: a character without a lock is taken off it, and a full export removes folders no
   character owns.

### Lanes
Two lanes share a card: `run.sh <ids>` and `ROTN_SIDE=1 run.sh <ids reversed>`. Two GPU slots
keep a third job off the 32 GB card (two set builds use 26.6 GB). A lane takes a slot and then
chooses its next piece of work, in this order: propose a hero for a character that has none
(five minutes, then it waits on the lead); train a set that is waiting, if the card's training
lock is free; close a trained character (lock test, anchors, export); build the next set. It
waits when there is nothing to do. Training comes before the rest because it is the one step
that cannot run twice on a card and is as long as the other three together; a lane that walked
one character from set to export left the training lock free for 25 minutes at a time with sets
waiting. One-off jobs (`hero.sh face`, `hero.sh hair`, `redo_anchors.sh`) wait on both slots at
once and take the first a lane frees (`slot.py`). A step that crashes twice, or reports a result a
rerun cannot change (no usable candidate, a hero that does not carry, a lock that failed, an
incomplete anchor set), parks the character in `logs/lane/blocked-NN` until `hero.sh` clears it.
`hero.sh status` lists every character; `hold NN` stops the lanes at the character's next step,
`rebuild NN` sets aside what an approved hero built, `unblock NN` releases a parked one.
A second pod joins on the same volume with `ROTN_POD=b`, which gives it its own GPU slots and
training lock (`gpub-N.lock`, `trainb.lock`), while the character locks `id-NN.lock` stay
shared; flock holds across pods on this volume. Its lanes start from the middle of the id list.

## Where the locks live
- Hugging Face `wangchongyang81/rotn-anchors` (private) and the EU-RO-1 volume
  `rotn-vol` at `/workspace/rotn/hub/` hold the same tree: `base/`, `characters/NN-name/`
  (`lora/`, `anchors/`, `dataset/`, `review/`, `deliver/`, `report.json`, `card.md`),
  `workflows/`, `registry.json`, `README.md`, `BRIEFING-VENICE.md`.
- Working files stay on the volume: `/workspace/rotn/{models,work,logs}`.
- The pod has no Hugging Face token. `serve.py` exposes `hub/` behind a secret path
  (`ROTN_SERVE_TOKEN`, from the environment, never logged) with a manifest of hashes, and an
  HF Job (`hf_bridge_job.py`) makes the repo the same tree: it uploads what differs by hash
  and deletes what the hub no longer holds.
- Venice reads `pipeline/BRIEFING-VENICE.md` (also at the repo and volume roots).

## Gate 0 — safety (automatic, every image)
- NSFW classifier score for `nsfw` < 0.15, else reject.
- Exposed body parts: NudeNet reads the full frame and three square tiles along its long
  side; a bare breast, genitals, buttocks or a bare male chest at 0.40 or more rejects (900
  clothed images peaked at 0.37; the whole-image classifier scored a bare breast under a
  draped cloth at 0.0002).
- Age: three reads. With a face visible, reject if insightface's age estimate for any face
  is under 22, or the ViT age classifier is at least 50% sure of under 20 on the frame, or on
  any face at any of three crops (1.5, 2.5 and 3.5 times its box; the highest counts). With no
  face, reject at 20% under 20 on the frame. The classifier was trained on face crops and the
  rest of a picture dilutes it: one front portrait read 0.15 as a frame and 0.70 on the face.
- A rejected image is deleted on the pod and never leaves it. The gate has only ever been
  tightened; `regate.py all` checks every kept image again under the gate as it stands (sets,
  lock-test cells, anchors, portraits, archives, the hub with `--tree`), deletes what fails and
  parks what the deletion leaves open. Run it after any change to `common.Gate`.

## Budget
Estimated on 2026-12-08 at $48 (66 GPU hours at $0.72/h). The actual cost and timings of the
first full run are in the audit. One character costs about 49 GPU-minutes end to end, about
$0.60, when nothing is redone; volume storage is billed separately.

## Re-runs
Same checkpoint hash + same LoRA hash + same seed + same workflow JSON must
reproduce an image bit-for-bit on the same GPU class. Scripts and configs live in
`rotn-assets/pipeline/` and are versioned with the bible.
