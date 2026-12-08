# 07 — Anchors

Amended 2026-12-08 under rotn-src D57. Anchors are clothed, hyperreal and
identity-locked. The nude base-body rule and its pose list are retired.

## Why anchors exist
Face, proportion, silhouette and stance must not be invented per illustration.
An anchor fixes them once, and every later asset references it.

## What an anchor is now
Per companion, one **anchor set** and one **identity LoRA**:
- `anchor-NN-hero` — the approved hero still: three-quarter, head to knee, in
  her signature wardrobe, in her realm, at her realm's Holy key light.
- `anchor-NN-face` — front, three-quarter, profile; neutral expression.
- `anchor-NN-body` — full length front, three-quarter and back, signature
  wardrobe, for proportion and stature (height marked against a 1.8 m rule).
- `anchor-NN-evening` — full length in her evening look.
- `rotnNN.safetensors` — the master anchor lock: identity LoRA (14-hyperreal-pipeline.md).
Master width 2048. Face, hands and feet in frame on the body sheet.

## Variants
- V1 plains — Mitali, Chandini, Diva, Vrata, Dhata, Arya, Maitri, Varuni, Bhagya, Pushpa, Savitri.
- V2 plateau — Nila, Ushasvi, Prabha.
- V3 high cold — Vayuni.
- V4 wet lowland — Nishitha, Vama.
- V5 forest — Rutu, Bhavani, Vamika.
- V6 kiln — Jvala, Raudri, Ugra, Takshi, Vasha.
- V7 earth — Vidhi, Mahati, Prakriti.
- V8 moon — Gauri, Vaishnavi.
- V9 day — Sachi, Varchas.
- V10 pole — Kalyani.
Variant still sets build family. Each dossier (13a-c) sets the individual
stature, build and marks on top of it.

## Player
Male only. One anchor set and one LoRA. Class reads in cloth, accessory, light
and FX — sage, merchant, warrior, rogue. The body does not change with class.

## Setting
No studio backdrop. Each hero still stands in the realm's own environment as
12-realm-atlas.md describes it: its ground, weather and light.

## Pose
The hero still shows the realm's own work, element or prop — Mitali kneeling at
a terrace wall with seed in her hand, Nila at an armillary sphere, Nishitha
standing in her boat with a lamp. A pose that could belong to any realm is a
reject. Poses are composed, confident and adult; they read elegant, never
explicit (00 floor).

## Sequence
1. Dossier tokens → candidate grid (48 candidates per companion).
2. Automatic pick of one hero candidate (CLIP and face score); the owner may veto
   and force another seed.
3. Hero → IP-Adapter identity conditioning → dataset of 40 in varied poses,
   places and props.
4. Dataset → `rotnNN` LoRA.
5. LoRA passes the unseen pose/place/prop matrix → locked.
6. Locked LoRA renders the anchor set (face, body, evening or class portraits).

## First batch
Pilot two companions, Mitali (V1) and Nila (V2), plus the player. The other 31
follow only after the pilot locks, so a pipeline error is caught on two
characters instead of thirty-three.

## Approval
Approved on face, proportion, silhouette, hands, wardrobe fidelity and the 00
floor. A rejected anchor is regenerated, never patched. Approved anchors go to
`characters/NN-name/anchors/` on the hub (art-bible 14) and get registry rows with `locked: true`, the checkpoint
hash, LoRA hash and seeds.

## Derivation
Portraits, busts, expression sheets, sprites and CGs cite the anchor id and
load `rotnNN.safetensors`. A CG whose face fails the identity score fails QC gate 2.

## Mobs and bosses
Unchanged: realms 1-33, one body per mob type and per boss, never shared.
Built from the realm variant and pushed away from it; silhouette first; one
master each in the realm environment; mobs 1024 wide, bosses 1536. Boss
silhouettes are seeded by the **Boss** line in 12-realm-atlas.md.

## Limit
Anchors fix identity, not scenes. A CG composes the anchor into its moment; it
never re-designs her.
