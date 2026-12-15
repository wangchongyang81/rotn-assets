# Draft: how the game calls up images and prose (slug wiring)

Draft section for the close-out handoff (task 44). Facts read from rotn-src on branch claude/great-edison-t5igty.

## The rule

Code asks for prose and art only by slug. Every slug the game can request is registered in
rotn-src `src/content/registry.ts`, which is built from game data (realms, classes, ingredients, icon keys, CG
file names, the lock lists), so it cannot drift from the code. `npm run slugs` writes `docs/slugs/SLUGS.md` and
`docs/slugs/slugs.json` (the delivery list) and `npm run slugs:check` fails the build gate when a required slug is
not delivered.

A slug is `kind/name`. A trailing `-*` names a family that needs at least `min` files with that prefix.
Each kind maps to a repo and a directory (`src/content/kinds.ts`): prose kinds live in rotn-content, art and
audio kinds in rotn-assets under `game/`. At build, `assets:copy` copies rotn-assets `game/` into
`dist/public/assets` (379 files at the last gate run).

## Prose (rotn-content)

- `realm/realm-NN`: realm name, description and point-of-interest text; read by `src/game/realm-text.ts` loadRealmText.
- `scene/realm-NN-*`: at least one scene per story realm; the first unseen scene auto-plays on arrival
  (`src/game/scene-text-loader.ts`).
- `quest/realm-NN-*`: quest copy, one per quest kind where possible (`src/game/quest-copy-loader.ts`).
- `romance/realm-NN`: planned, not yet read by code.
- Types for prose files: `src/generated/content-types.ts`.

## Portraits (rotn-assets game/portraits)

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

## Other asset slugs

- `cg/<file>`: companion event CGs, file names from `src/game/content-cg.js` (CG_FILENAMES), resolved by
  `cgAssetPath`.
- `sprites/hero-<class>`, `sprites/monster-<archetype>`, `sprites/nexus-emblem`.
- `realms/terrain-<id>`, `realms/environment-<key>`, `renders/*`, `textures/*`, `ui/*`.
- `icons/item-*`, `icons/ingredient-*`, `icons/skill-*`.
- `bgm/<cue>`, `bgm/realm-NN`, `sfx/<name>` (`src/game/music.ts`).

## Asking for a new slug

Venice requests a new slug or a changed brief in rotn-src `docs/continuity/REQUESTS.md`; the lead registers it in
`registry.ts` before code uses it.
