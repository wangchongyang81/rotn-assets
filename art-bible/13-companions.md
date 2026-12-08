# 13 — Companion dossiers

Thirty-three companions, one per realm. These dossiers are the character
bible: every portrait, sprite, CG, voice line and gift reaction must be
consistent with them. They extend the facts already in src/game/realms.ts
(name, title, disposition, favourite gift) and companions.ts (combat skill);
where a dossier and the code disagree, the code wins and the dossier is fixed.

Files: 13a (realms 1-11), 13b (12-22), 13c (23-33), 13d (the player).

## Rules that bind every dossier
- **Adults.** Every companion is an adult woman. The age read is stated and
  is never under 24. Faces, proportion and bearing are adult in every image.
- **Clothed.** 00-direction's floor applies: sensual, seductive, elegant and
  sophisticated; never nude, never implied-nude.
- **Archetypes, not people.** "Persona" names the real-world cultures, trades
  and eras a character is built from. No companion is modelled on, or trained
  from photographs of, an identifiable real person. Reference boards use
  licensed or public-domain photography of places, dress and craft.
- **Non-human traits** (naga scales, dryad bark, crystal facets, clay skin,
  moth wings) are rendered as hyperreal practical effects — the standard is a
  prestige-film prosthetic, not a costume-shop one. The face stays human and
  readable.
- **Succubus lineage** (realms.ts `succubus: true` — Chandini, Raudri, Kalyani,
  Varuni, Takshi) reads as allure and a supernatural glamour in the eyes and
  light, never as horns-and-latex cliché.

## Field guide
| field | what it fixes |
| Snapshot | age read, height, build, anchor variant, combat role, gift |
| Persona | real-world cultures, trades, eras behind her |
| Appearance | skin, face, eyes, hair, distinguishing marks |
| Stature & demeanor | how she stands, moves, occupies a room |
| Wardrobe | signature look, evening look, materials, palette hexes |
| Voice | register, pace, accent cue, verbal habits |
| Personality | traits; Big Five (O C E A N, 1-5); MBTI and Enneagram as shorthand |
| Psychology | core desire, core fear, wound, defence, attachment, arc |
| Beliefs & values | what she holds true and ranks highest |
| Attitudes | to the player, to Holy/Dark, to authority, to strangers |
| Likes / Dislikes | concrete — for gifts, dialogue and Haven objects |
| Orientation & romance | orientation, love language, flirting style, limits |
| Realm relations | standing with other realms and their companions |
| Sensual register | how the camera finds her allure, within the floor |
| Habits & quirks | small business for animation and prose |
| Anchor tokens | prompt tokens for 14-hyperreal-pipeline (pos / neg) |

Big Five scale: 1 low, 3 middling, 5 high.
