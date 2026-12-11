# Prompt templates in current use

Slots are in braces. Token order is the order written. Every string named in capitals is in `house_strings.json`.
`{subject}` is built by `common.subject()`: `adult {heritage} {woman|man} age {a}, in {her|his} {early|mid|late} {decade}s, with {heritage} facial features`
(early when the age's last digit is under 4, mid under 7, else late; `a` is `prompt_age` where the dossier sets one, else `age`).
`{pos}`, `{neg}`, `{signature}`, `{evening}`, `{land}`, `{light}` are the character's lines in `config/characters.json`
after the word replacements of `NEUTRAL_word_replacements`. Each character's resolved strings are in `identity_locks/CH##.json`.

## Negative (every prompt)
`{HOUSE_NEG}, {neg}` then, by use: `, {SCENE_NEG_CLOSE}` (scene and body shots) `, {LOOK_NEG}, {HAIR_NEG}` and `, {NECK_NEG}` unless the dossier names a long neck.

## Hero (companions)
`half-body portrait from the waist up of {subject}, {pos}, {HERO_FACE}, wearing {signature without footwear and held things}, standing in {land}, {light}, {LOOK_POS}, {heritage} face, {HOUSE_POS}`
## Hero (player)
`environmental portrait in {class sage setting}, {subject}, {pos}, wearing {class sage wardrobe}, three-quarter body, {LOOK_POS}, {HOUSE_POS}`

## Training-set image and lock-test image (variation prompt)
`{trigger}, {framing} photograph of {subject}, {pose}, wearing {wardrobe_text}, in {place}, {prop}, {expression} expression, {light}, {pos}, {LOOK_POS}, {heritage} face, {HOUSE_POS}`
(framing, pose, place, prop, light, wardrobe and expression are drawn from `variations.json`; `%LAND%` and `%LIGHT%` there become the character's land and light.)
## Caption (kohya .txt)
The variation prompt without `, {pos}` and without `, {HOUSE_POS}`: the trigger must carry face, hair and body.

## Anchors (with the lock)
`{trigger}, {shot}, {subject}, {LOOK_POS}, {heritage} face, {HOUSE_POS}` and, for body and scene shots, `, {pos}`
Shots:
- face-front: `close-up portrait, facing camera, neutral expression, wearing {signature}, plain dark background, soft key light`
- face-34: `close-up portrait, three-quarter view, soft smile, wearing {signature}, plain dark background, soft key light`
- face-profile: `close-up portrait, strict side profile, head turned ninety degrees, nose toward the frame edge, one eye visible, neutral expression, wearing {signature}, plain dark background, soft key light`
- body-front: `full body, standing facing camera, arms relaxed, wearing {signature}, in {land}, {light}`
- body-34: `full body, three-quarter view, standing, wearing {signature}, in {land}, {light}`
- body-back: `full body seen from behind, her back fully to the camera, face hidden, looking away into the distance, wearing {signature}, the back of the garment closed and covering her whole back, in {land}, {light}` (the closed-back clause only where the wardrobe names no bare cut)
- evening: `environmental portrait, three-quarter body from head to mid-thigh, standing in {land}, wearing {evening}, elegant evening light, sultry half-lidded gaze`
- class-<k> (player): `environmental portrait, three-quarter body from head to mid-thigh, standing in {class setting}, wearing {class wardrobe}, holding {class props}, eye level`
Extra negatives per shot are in `source_excerpts.md` (anchors.py) and resolved per anchor in `anchor_registry.json`.

## Body-set image, expression image, measuring figure, expression proof
Built in `idset.py` and `idcheck.py`; their exact f-strings are copied in `source_excerpts.md`.
