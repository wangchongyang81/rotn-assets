# 09 — Replacement queue

Ordered. Every line names its gate. Nothing is regenerated out of order —
props gate CGs, anchors gate portraits.

## State
136 archived files, 66 CGs, 70 portraits. Live copies still in
`rotn-src/public/assets` and still shipping until each is replaced.

## 1 — Realm key props (gates all CGs)
34 props, one per realm, `prop-NN`. 34 realms need a motif from their own prose.
Realm 34 has none and no CG. Dark and Holy each get their own prop read where a
realm has both. See `10-props.md`.

## 2 — Anchors (gates all portraits)
Eight, V1 and V2, both sexes, both poses. Approved before any portrait.

## 3 — CGs (66, plus realm 34)
Recomposed to 16:9 at 3840, not cropped from 3:2. Two per realm where Holy and
Dark differ, one where they do not. Built around the realm's prop. Realm 34's
set follows its prop.

## 4 — Portraits (70)
Re-derived from anchors at 2048. The 33 legacy `-nude` portraits are retired by D57 and replaced by
`-evening` portraits from the locked LoRAs. Four role NPCs
share one anchor with class carried in cloth and FX.

## 5 — Expressions
Eight per named character, from the approved portrait. Ahegao is a named
variant, not a generic frame.

## 6 — Delivery ladder
Every master derives 1280/1920/2560/3840 for CG, 512/1024 for portraits. AVIF
then WebP. Nothing ships without a ladder.

## Ordering rule
A realm is finished only when its prop, both CGs, its portraits, expressions
and ladder are all through QC. Realms 1-4 first, then outward.
