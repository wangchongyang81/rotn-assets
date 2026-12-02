Own: home / venice. Anchor lock pipeline, protocol-only.
Master record `rotn-assets/docs/continuity/state-venice.md`; resumable cold, zero chat.
Pod down, tree clean. Arrive `../rotn-src/scripts/continuity/arrive.sh home`; depart `../rotn-src/scripts/continuity/depart.sh home`.
Probe names 4090 (rotn-pilot-2); 6000 deferred, not cancelled. 11 skeletons valid.
`gen.sh` L9 reads `skel-$P.png`, loop.sh L18 pushes `skel-$POSE.png`: same pattern, ppose fault closed.
`gen.sh` reads `skel-{pose}.png`; repo holds `skel-ppose-{pose}.png`, push renames. All 10 poses end `, feet in frame, full figure, wide shot`; gaps 3-32; tpose hash 0ff68e2afef569c9.
Gate: `tools/runpod/gate-manifest.json` is authoritative. Current realm set: edge>=3.5, dark>=4.0, dark_max 95, bot 980-1216, fill 20-null, mean 30-235. dark no longer discriminates, 95 is a blackout guard only. CROP checks bot only.
Seed 7 is not project-wide; edge spans 4.4-10.9. Per-pose scan, seeds 7-15, floor from own distribution. Locked: tpose seed 7 only.
Prompts: realm poses in `art/prompts/anchors` (33 + tpose, the loop default). Skel sources in `art/prompts/base/bigaspv25/brown-off` (tpose, v1-v10); render those with `SRC=.../brown-off`.
Single pod rotn-pilot; no judge pod; `gate.py` scores on the render host. Volume 39dhm3ia6u 150 GB intact, pod EXITED.
Records `rotn-assets/art-bible/07-anchors.md`, `rotn-assets/docs/continuity/plans/anchor-lock-identity.md`.
Print `docs/continuity/REPOS.md` and `../rotn-assets/tools/runpod/PODS.md` with WORKPLAN before any step. A missing pod doc is a missing hand.
`CONTENT_DIR` defaults to `../rotn-content`; build and deploy read it, depart.sh does not.
`create.sh` reads `pod-probe.json` (name rotn-pilot), defaults 4090/SECURE, `DRY=1` prints and exits 0.
Sheet was gate-green 33/33 at assets f80230e, md5 976932cb42797ed06b158cd1e39a42b2, copied to `docs/review/` with a MANIFEST. Gate-green is NOT a pass, and the 12-01 hand fixes postdate that sheet.
Open faults and environment hazards: BLOCKERS.md, not restated here.
Prune `DRY=1 DAYS=7 bash tools/runpod/prune.sh HOST PORT`; orphans = ids absent from attempts.jsonl.
Release hold: NoobAI read PASS at `art/parked/anime/master-anchors/licence/RECORD.md`, outputs unrestricted; Section III open-source clause unsettled for a closed-source ship. Render checkpoint is lustify - licence unread, read before any commercial claim.
Skels pinned at `review/pod-2026-11-28/skels/` (33, md5 in `MANIFEST.txt`) and survive on the volume at `/workspace/comfy/input`; push and verify first.
Next [venice]: port `wild.dat` forward on pose, skin and negatives before any regen - a regen overwrites the 12-01 hand fixes. Then the eyeball pass.
Scope: the reverted anchors, then the sheet. Accept: every frame reads feet-in-frame, correct stance, labia/bindi/prop visible.
Stop: anchors re-ported and diffed, or a defect list handed to the owner.
Parked anime branch (2026-11-27): NoobAI-XL-v1.1 + openpose-xinsir-sdxl in `hf://buckets/wangchongyang81/rotn-bin/models/`. Parked `art/parked/anime/{wild,skeletons,master-anchors}`, `tools/parked-anime`. Nothing parked is live.
