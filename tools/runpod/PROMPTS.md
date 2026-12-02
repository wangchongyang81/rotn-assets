# Anchor prompts
status: live
dated: 2026-12-02

Positives live in the anchors: art/prompts/anchors/<name>.txt, one per realm, alphabetical.
art/prompts/anchors-INDEX.txt lists them. 34 tracked: 33 realms plus tpose.txt. tpose.txt is
the shared reference body — it carries a full M-spread tail so a realm can lift it, and it is
not a realm, not a POSE target, and never rendered alone. The realm set is complete.
push-anchor.sh L9 strips `positive:` and `negative:` from the anchor. This file owns the
shared negative tail, the skeleton and the token ladder. It does not duplicate the 33.
Do NOT run gen_anchor_prompts.py: it wipes every manual anchor edit (33/33 differed) and
has two bugs — drops `standing`, duplicates `warm brown skin`.

## M stance (cddfdbc, 2026-11-30)
Every realm is on skel `'m'`, feet clear at bot 50, w 535. Each positive ends:
`palms on thighs, hands resting on knees, bare head, full body head to feet,
feet in frame, full figure, wide shot`
The neg carries `(halo:1.6)`, the named ornaments `crown, tiara, circlet, veil,
headdress, head ornament`, plus `(hands over crotch:1.5), close-up, cropped head,
cropped feet`. Halo survived 1.4; if 1.6 plus names fails, strip `radiant` and
`crown` from the positives.

## Shared negative
mannequin, 3d render, faceless, four arms, extra arms, malformed hands, extra fingers,
distorted face, chibi, painterly, western comic, (ground shadow:1.5), watermark, clothing,
arms down, a-pose, cropped feet, out of frame, gradient shading, small head, long torso,
profile view, oversized breasts, kitten, cat, vignette

## Skeleton
Drawn at 832x1216 by drawskel.py. Head circle 146px on 1026px body = 1:7. Arms y=300
(f0.18), hips y=650, knees y=885, ankles y=1110. The preprocessor is skipped entirely:
pose1 detection gave a legs-only skeleton with no arms.

## Token ladder — vulva
Six averaged tokens down to three: `(pink pussy:1.5)`, `(lips separated:1.6)`,
`(fingertips on the labia:1.7)`. Judge the crop, not the frame. If still ribbon, drop
`(lips separated:1.6)` and keep two.

## Retired here
- `anime style, cel shading` — lustify is photoreal, the anime/cel tail is out.
- `(blue background:1.3)`, `(blue tint:1.3)`, cyan and teal — tpose alone carries
  `(solid pale grey background:1.52)` for dark headroom, nine are white 1.6.
- Seed 7, 28 steps, cfg 6.0, euler_ancestral — live is STP=40, CFG=4.0, SEED=8,
  tpose s1011, SMP=dpmpp_2m.
- `f0.18 810`, `h 1084`, `corners 255` — live gate is p90/bright/edge/sd.
