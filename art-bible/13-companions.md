# 13 — Companion dossiers

Thirty-three companions, one per realm. These dossiers are the character
bible: every portrait, sprite, CG, voice line and gift reaction must be
consistent with them. They extend the facts already in src/game/realms.ts
(name, title, disposition, favourite gift) and companions.ts (combat skill);
where a dossier and the code disagree, the code wins and the dossier is fixed.

Files: 13a (realms 1-11), 13b (12-22), 13c (23-33), 13d (the player).

## Rules that bind every dossier
- **Adults.** Every companion is an adult woman. The age read is stated and
  is 24 or 25 (owner, 2026-12-08); it is never under 24. Faces, proportion and bearing are adult in every image.
- **Clothed.** 00-direction's floor applies: sensual, seductive, elegant and
  sophisticated; never nude, never implied-nude.
- **Archetypes, not people.** "Persona" names the real-world cultures, trades
  and eras a character is built from. No companion is modelled on, or trained
  from photographs of, an identifiable real person. Reference boards use
  licensed or public-domain photography of places, dress and craft.
- **One world, many faces.** The game draws on Vedic and Puranic myth, but its
  people are not modelled on Indian or other South Asian looks. Each companion's
  `Heritage` field gives her look; the 33 heritages span every inhabited
  continent (table below) and no two repeat. Wardrobe, names and myth stay as
  designed; the heritage governs face, skin and hair. The player is Chinese
  (13d). Anchor negatives carry `South Asian features` to keep the model honest.
- **Non-human traits** (naga scales, dryad bark, crystal facets, clay skin,
  moth wings) are rendered as hyperreal practical effects — the standard is a
  prestige-film prosthetic, not a costume-shop one. The face stays human and
  readable.
- **Lock tokens state the look, plainly.** Anchor tokens feed the identity lock (14), not scenes.
  They give hair first, in plain colour and style words, then skin, eyes and build. They never name
  a head covering, a face-worn item (spectacles, goggles, veil), a mark, paint, soot or clay on the
  face, an age or expression word, or lighting: each of those was copied into a lock or broke one
  (Mahati's headwrap, Prakriti's clay mask, Vamika's grin, Pushpa's weathering). Fantasy skin
  undertones, brow marks, halos and scales near the face are added in scene CGs, on top of the lock.
  Where a dossier's Wardrobe or the atlas Land would trigger one of these, the token line carries
  prompt wording for `signature`, `evening` or `place`; the design text stays as written.
  Three more rules came out of the prompt preflight. Where a fantasy hair colour would pull the
  face away from the heritage (blonde on an Egyptian, orange on a Maya), skin and features lead and
  hair follows. A natural hair colour that the fantasy colour drifts to goes in the negative
  (blonde for white, brown for green, teal and red). And the prompt wardrobe names a garment that
  covers: `robe` rendered as a bathrobe, `apron` as an apron over bare skin, `draped` and
  `one shoulder bare` as a cloth that left a breast uncovered, so lock wardrobes say dress, tunic or
  gown with its neckline and sleeves. The evening wardrobe follows the same rule, because it is
  rendered as a game portrait: a bare back, bare arms or a slit stay, while `sheer`, `slip`,
  `off one shoulder`, `backless blouse` and `low at the throat` are written as a neckline and
  straps or sleeves. Where water is in the land, `swimsuit, bikini` go in the negative.
  The rule is checked on the text the prompt gets, after the garment translation in
  `common.NEUTRAL` (`sari` once became a "draped silk wrap gown", and a whole pool came out
  strapless): `pipeline/tools/dossiers_to_json.py` writes no `characters.json` while a signature or
  evening wardrobe still holds one of these words. The hero prompt leaves footwear out of the
  signature, because boots and bare feet pull the frame down to a full-length shot.
  Age is never a look token, but the prompt states one, and for some faces the dossier's own age
  renders younger than it reads: gate 0's face-level read (14) turned down 35 of Bhavani's 42
  candidates and 15 of Raudri's 22. Such a dossier's token line carries `prompt age`, a number in
  the twenties above the design age, and `baby face, round childish cheeks, teenage, adolescent,
  girlish` in the negative. The design age does not change: the hero must still read 24–25.
  With them Bhavani's next pool kept 15 of its first 18 candidates. Varuni and Varchas carry them
  too (their re-picked heroes read 0.31 and 0.42 under 20), and Varchas's gold shoulder freckles
  left her lock tokens, because the model put freckles on her face: scene CGs add them.
- **Succubus lineage** (realms.ts `succubus: true` — Chandini, Raudri, Kalyani,
  Varuni, Takshi) reads as allure and a supernatural glamour in the eyes and
  light, never as horns-and-latex cliché.

## Field guide
| field | what it fixes |
| Snapshot | age read, height, build, anchor variant, combat role, gift |
| Persona | real-world cultures, trades, eras behind her (craft, not ethnicity) |
| Heritage | the look of face, skin and hair; the first anchor token |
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
| Anchor tokens | prompt tokens for 14-hyperreal-pipeline: + look / − negative, optional signature / evening / place wording, optional prompt age |

## Heritage map
| # | companion | realm | heritage | look |
| 0 | Player | — | Chinese | East Asian, Han Chinese look |
| 1 | Mitali | Dhara | Filipina | Ifugao highland look |
| 2 | Nila | Dhruva | Sámi Norwegian | Arctic Nordic look |
| 3 | Chandini | Soma | Persian | Iranian look |
| 4 | Diva | Ahas | Kazakh | Central Asian steppe look |
| 5 | Vayuni | Anila | Quechua Peruvian | Andean look |
| 6 | Jvala | Anala | Javanese Indonesian | Javanese look |
| 7 | Ushasvi | Pratyusha | Georgian | Caucasus look |
| 8 | Prabha | Prabhasa | Czech | Central European look |
| 9 | Raudri | Manyu | Zulu South African | Southern African look |
| 10 | Vidhi | Manu | Italian | Roman Mediterranean look |
| 11 | Nishitha | Mahinasa | Vietnamese | Hội An look |
| 12 | Mahati | Mahan | Tuareg Amazigh | Saharan North African look |
| 13 | Gauri | Shiva | Japanese | Japanese look |
| 14 | Rutu | Rtudhvaja | Korean | Korean look |
| 15 | Ugra | Ugraretas | Yoruba Nigerian | West African look |
| 16 | Bhavani | Bhava | Indigenous Amazonian Brazilian | Amazon rainforest look |
| 17 | Kalyani | Kala | English | British look |
| 18 | Vama | Vamadeva | Turkish | Anatolian look |
| 19 | Vrata | Dhrtavrata | Greek | Aegean look |
| 20 | Dhata | Dhatr | Dutch | Low Countries look |
| 21 | Arya | Aryaman | Lebanese | Levantine look |
| 22 | Maitri | Mitra | Bosnian | Balkan look |
| 23 | Varuni | Varuna | Tongan | Polynesian look |
| 24 | Sachi | Indra | Irish | Celtic look |
| 25 | Bhagya | Bhaga | Cantonese Chinese | Macau look |
| 26 | Varchas | Vivasvan | Egyptian | Nile look |
| 27 | Pushpa | Pushan | Uzbek | Samarkand look |
| 28 | Savitri | Savitr | Maya Mexican | Yucatec look |
| 29 | Takshi | Tvashtr | Ethiopian Habesha | East African highland look |
| 30 | Vaishnavi | Vishnu | Khmer Cambodian | Khmer look |
| 31 | Vamika | Vamana | Afro-Caribbean Jamaican | Caribbean look |
| 32 | Prakriti | Prajapati | Pueblo Native American | Acoma potter's look |
| 33 | Vasha | Vashatkara | Inuit Greenlandic | Arctic look, keeper of the qulliq lamp |

Big Five scale: 1 low, 3 middling, 5 high.
