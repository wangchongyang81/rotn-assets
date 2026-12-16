# Briefing for Venice — identity locks, checkpoint and protocol

Read this before you make any rotn image that shows a named character. Art direction lives in
`rotn-assets/art-bible/` (00, 07, 12, 13, 13a–d, 14); this file tells you where the locks are and how to
use them.

## 1. What is here

| Thing | Hugging Face (`wangchongyang81/rotn-anchors`, private) | On a pod booted with the kit (no volume since 2026-12-16) |
|---|---|---|
| Base checkpoint (RealVisXL V5.0, SDXL, openrail++) | `base/RealVisXL_V5.0_fp16.safetensors` | `/workspace/rotn/models/checkpoints/realvisxl-v5.0/` |
| Master anchor lock per character (identity LoRA) | `characters/NN-name/lora/rotnNN.safetensors` | `/workspace/rotn/hub/characters/NN-name/lora/` |
| Anchor images (hero, face ×3, body ×3, evening / class portraits) | `characters/NN-name/anchors/` | same path under `/workspace/rotn/hub/` |
| Training set and captions | `characters/NN-name/dataset/` | same |
| Lock report, usage card | `characters/NN-name/report.json`, `card.md` | same |
| Index of every lock with hashes | `registry.json` | `/workspace/rotn/hub/registry.json` |
| The scripts that made all of it | `workflows/` | `/workspace/rotn/rotn-assets/pipeline/` |

`NN` is the companion number (01–33); `00` is the player. The RunPod volume was retired on 2026-12-16:
a pod now boots with the kit (`pipeline/kit/`, HANDOFF-VENICE.md 6.1), which fetches the models, the
environments and the characters you pull into the same `/workspace/rotn` paths. A pod's `hub/` holds the
characters pulled (from rotn-anchors); working files (candidates, every epoch, logs) are under
`/workspace/rotn/work/` and `/workspace/rotn/logs/`, and `kit.sh push` sends them to the Hub
(`rotn-work`, and `hub/` to rotn-anchors) before the pod is deleted.

## 2. Hard rules (no exceptions)

1. Every character is an adult (the cards give the age; every companion reads 24 or 25 and the player 25; never write a lower age).
2. No nudity and no implied nudity. Sensual means gaze, posture, cloth, light: elegant, seductive, sophisticated.
3. Faces follow each character's `Heritage` (13-companions.md). Never drift them toward Indian or
   South Asian looks; wardrobe and myth stay Vedic-Puranic.
4. No real-person likeness. The identities are generated; never add a celebrity or real person's name,
   photo, or face reference to a prompt or an IP-Adapter input.
5. Keep the house negative (below) plus the character's own negative from `card.md` in every prompt.
6. Every output passes gate 0 (art-bible 06 and 14) before it is delivered: NSFW < 0.15; no exposed
   body part (NudeNet under 0.40 on the full frame and on three tiles); an adult read (with a face:
   age estimate 22 or more and under-20 < 0.50; with no face: under-20 < 0.20). `Gate` in
   `workflows/scripts/common.py` is the reference; an image that fails is deleted, not kept.
7. Deliver only by slug (art-bible 10): `rotn-assets/game/<dir>/<name>.<ext>`. Code never asks for a path.
   New slugs go to `REQUESTS.md` in rotn-src; Claude registers them.

## 3. How to render a character in any pose, place or prop

```
checkpoint : base/RealVisXL_V5.0_fp16.safetensors
lora       : characters/NN-name/lora/rotnNN.safetensors   weight 0.75–0.90 (0.85 default)
prompt     : rotnNN, <framing> photograph of adult <heritage> woman age A, <pose>, wearing <wardrobe>, in <place>, <prop>,
             <expression> expression, <light>, editorial photograph, 85mm lens, natural light,
             hyperrealistic skin texture, visible pores, fine fabric weave, sharp focus
negative   : South Asian features, nude, shirtless, bare chest, naked, topless, nipples, areola, genitals, see-through clothing, lingerie as outerwear,
             child, teen, childlike, school uniform, cartoon, anime, illustration, 3d render, cgi,
             plastic skin, airbrushed, extra fingers, deformed hands, watermark, text, logo,
             celebrity, real person likeness, <character negative from card.md>
sampler    : DPM++ 2M Karras, 30–35 steps, CFG 4.5–5.5, 1024×1536 portrait or 1536×1024 scene
hires      : img2img ×1.5, denoise 0.30–0.40, same prompt and seed
```

The hires pass is part of the recipe. In a full-body frame the face is about 80 px wide before it,
too small to carry the identity; after it the face holds (measured on 18 Vama: 0.27–0.39 before,
0.47–0.61 after, against her set).

One view is not held: a small face turned fully to the side, as in a full-body shot from behind
with the head looking over the shoulder. There the face is under about 110 px even after the hires
pass and does not match the character (0.2–0.4). A side profile holds when the face is large (a
close-up or half-body: 0.51–0.62). For a small turned face, render the frame, then paint the head
again at a larger size with the lock.

The player uses `rotn00, ... adult Chinese man age 25`. `<heritage>` is the companion's
`Heritage` field (art-bible 13a-c; map in 13-companions.md): every face has its own heritage from
across the world and none is modelled on Indian or South Asian looks, though the myth is Vedic. The trigger carries the face, body and hair, so you do not
need to repeat the identity description. Wardrobe, place, pose and props are free: the locks were
trained and verified on mixed poses, all 33 realms' settings and props, so they hold off-model.

Two characters in one CG: render each with her own LoRA in separate passes and composite, or use
regional prompting with each LoRA masked to its region. Never stack two identity LoRAs globally.

If a face drifts: raise the LoRA weight to 0.9, add `anchors/face-34.png` as an IP-Adapter Plus Face
reference at 0.3–0.4, or inpaint the face at denoise 0.4 with the LoRA on.

## 4. Player portraits

The player has one identity lock and four class looks (art-bible 13d): sage, warrior, merchant, rogue.
The delivered portraits are `game/portraits/player-<class>.webp` at 683×1024. The masters (1536×2304) are
in `characters/00-player/anchors/class-<class>.png`.

## 5. What not to touch

- The legacy `-nude` portraits in `rotn-assets/game/portraits/` stay until the owner removes them. Do not
  make new ones, do not edit them, do not use them as references.
- Do not retrain or overwrite a lock. If one fails for a job, say so in REQUESTS.md; Claude retrains.
- Do not upload anything else to `rotn-anchors`; it is the record of the locks.

## 6. Quality bar for a delivered CG

ArcFace similarity to `anchors/hero.png` ≥ 0.50 for every visible named face, hands correct, no text or
watermark, gate 0 passed, wardrobe true to the dossier (art-bible 13a–d) unless the scene says otherwise.

## 7. Full identity: body, expressions, pose control and two-character scenes (2026-12-11)

The locks were extended on 2026-12-10 and 11. Each character was retrained once on her face set
plus a body set (about 24 whole figures in fitted, covering clothes) and an expression set (about
16 close-ups of eight expressions). A retrained lock replaced the first only if it cleared the same
face bars and the body, neck, age and expression checks. 21 characters got their full lock that way
(`pipeline/AUDIT-IDENTITY-2026-12-10.md` section 9 gives every number).

Retrained locks (21): 00, 01, 02, 03, 04, 05, 06, 10, 11, 13, 14, 17, 19, 20, 24, 26, 27, 28, 30,
31, 33.

Update 2026-12-15: the other 13 (07, 08, 09, 12, 15, 16, 18, 21, 22, 23, 25, 29, 32) kept their first
locks until the full-lock push of 2026-12-13 to 15, which gave each of them a full lock (locked,
accepted, five or more of the eight expressions held). All 34 are now on a full lock. The recipes,
the backups and everything else of the close-out are in `handoff/HANDOFF-VENICE.md`, which is newer
than this file wherever they differ. The first locks of the 13 are kept as `rotnNN-v1.safetensors`.

### 7.1 Body
- Always name her build. Copy the build words from her `pos` line into every prompt that shows the
  body. No lock draws a build that is not the checkpoint's default without being told, and a
  retrained lock holds the build only as far as its body set could show it.
- Do not push the build harder than the dossier does. Three retrains (15, 22, 29) drew a named
  heavy or strong build about a third wider than the first lock and were not accepted for it.
- Necks. Put `elongated neck, stretched neck, very long neck, giraffe neck` in the negative of every
  whole-figure prompt, except for 03 Chandini, whose dossier names a long neck. 26 Varchas's long
  neck comes from her approved hero and is hers.
- Whole figures draw the face small, and a small face matches the hero less well. Paint the face
  again in its own square with the lock (`scripts/refit.py`: the square around the head at 1024 px,
  denoise 0.5, only an ellipse over the face). A refitted body shot matches like a close-up.
- Whole figures also read younger to gate 0 than close-ups do, about one draft in two for some
  characters and more for 11 Nishitha. Gate 0 decides; a turned-down image is deleted. Draw more
  seeds rather than arguing with the gate.

### 7.2 Expressions
- Name one expression plainly, as the lock was taught: joy, laughter, anger, sorrow, fear,
  surprise, contempt, tenderness. Each card lists the expressions her lock holds; ask only for
  those. Contempt is held by few locks and sorrow, fear and surprise are missing for several.
- First locks (v1) were trained on calm faces only. They hold one to four expressions, mostly joy
  and laughter. For anything else with a v1 character, draw her calm and move the expression on
  with LivePortrait from a driver picture (`scripts/livep.py`, pod only), then check the face still
  matches her hero.
- A strong expression lowers the face match by 0.05 to 0.15. Hold expression close-ups to a match
  of 0.50 against the hero, not to the close-up bar.

### 7.3 Pose control
`scripts/posed.py <id> <pose source image> "<outfit>" "<place and light>" <out.png> [seed]` reads 17
body keypoints from any picture, draws them as an OpenPose skeleton and gives that to the SDXL
OpenPose ControlNet at 0.8 beside the lock. Only the skeleton reaches the render. Follow it with
`refit.py` for the face. Eight of nine demo cells were kept (face 0.57 to 0.75 after the refit).

### 7.4 Two characters in one picture
Two locks loaded together blend the two faces. `scripts/duo.py <left id> <right id> "<scene>"
<out.png>` draws the scene with no lock, paints each figure again inside her own outline with her
own lock (0.85), runs one light pass over the whole picture to close the seams, and paints each
face again at 1024 px. It keeps a picture only when gate 0 passes, two faces are found, and each
face matches her own hero better than the other's.

### 7.5 What did not work, so you do not repeat it
- Asking a lock for a build it was not shown, without naming the build.
- Expression words on a v1 lock.
- Teaching expressions with captions that named an expression the image did not show (the first
  run's sets): the second run's captions are true to the image.
- Four retrains stopped at the same four expressions (anger, joy, laughter, tenderness). Doubling
  the weight of the expression images fixed two of them clearly (00, 05), one narrowly (31) and not
  the fourth (09).
