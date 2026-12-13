# Audit: the 34 identity locks and portraits, record part (2026-12-13, no pod)

Owner's request (2026-12-13): check that all 34 characters' face, body and expression identity locks and their LoRAs
are fully usable; then make their clothed game portraits and link them in their slots. This file is the part that
needs no render. It reads the records in git, file names and sizes only (no art opened). The on-volume part (each lock
loads and draws) needs a pod and goes in the portrait plan.

## 1. Lock files: all 34 present and unchanged
- Every lock sha in identity_locks/CH00..CH33.json equals the hub and work copy on the volume (locks.close,
  lockrebuild 09:00). 68 files, 34 locks, no mismatch.
- Lab locks (CH01 v4base, CH26 v4base, the CH09 run under way) are not installed and are not part of this count.

## 2. What each lock carries: 21 full, 13 face-only
- v2, approved (face + body + expression set): 21, the player and 20 companions. CH00, 01, 02, 03, 04, 05, 06, 10,
  11, 13, 14, 17, 19, 20, 24, 26, 27, 28, 30, 31, 33.
- v1, approved_legacy (the first, face-only lock): 13 companions. The retrained lock missed a bar, or the owner kept
  the first lock:
  - face bars missed: CH07, CH08, CH12, CH21, CH23, CH25
  - body check missed: CH15, CH22, CH29
  - expression or age check missed: CH09, CH18
  - retrain passed, owner kept the first lock because the retrain reads older: CH16, CH32
- So "a full face, body and expression lock" is true for 21 of 34 (player included), not all 34. The 13 v1 locks are
  usable for faces. Their body and expression come from the prompt, not the lock.

## 3. Anchors and sets: complete on every character
- Every character has face-front, face-34, face-profile, body-front, body-34, body-back, the hero and its face crop.
- Expression sets: 7 expressions on every character; contempt on 20 (it is short on the rest, as recorded).
- Evening portrait: 33 companions. The player has four class portraits (sage, warrior, merchant, rogue) instead.
- Every rendered anchor is recorded as approved and passed gate 0 when drawn.

## 4. Open rows (re-pose, latest state per anchor)
- 27 rows: 13 kept, 12 held, 2 held_skipped.
- Held: face-34 of CH01, 04, 06, 07, 08, 10, 11, 12, 13, 21, 22, 26. CH09 face-34 and body-34 are held_skipped (her
  rebuild).
- A held row is a three-quarter anchor that missed its bar under re-pose. It does not stop a front-facing portrait,
  but it means those locks are not proven at three-quarter.

## 5. Portrait slots (rotn-src) and what fills them now
- Slots by slug: portraits/npc-<realm> (clothed, 33), portraits/player-<class> (4), and portraits/npc-<realm>-nude
  (33).
- rotn-assets/game/portraits has three files per companion:
  - npc-N.webp, dated 12-08: the clothed slot reads this file. It predates the locks: legacy art, not lock-drawn.
  - npc-N-evening.webp, dated 12-10: the locked evening portraits (800x1200). No slot reads them today.
  - npc-N-nude.webp, dated 12-08: legacy.
- player-<class>.webp, dated 12-10: lock-drawn class portraits, linked.
- So the 33 clothed companion slots show pre-lock art. The lock-drawn portraits exist but are not linked.

## 6. Not done and not to be done
- The nude slot and its 31 legacy files fall under the standing order that nude and explicit work is permanently out.
  No nude portrait will be made or linked. Whether the slot and the legacy files are removed is the owner's call.

## 7. What the portrait job needs (for its plan and price)
- A pod: load each of the 34 locks once and draw a test frame (gate 0), so "usable" is shown, not assumed.
- Choice for the owner and the lead:
  - (a) link the 33 existing lock-drawn evening portraits to the clothed slots (no render), or
  - (b) draw fresh clothed portraits from each lock at the slot's framing, gate 0 on every image, then link them.
- Linking changes which file a slot reads (rotn-src assets.ts and the registry entry), or replaces the npc-N.webp
  files. If those files are Venice's art, replacing them is Venice's call; the code path is not.
