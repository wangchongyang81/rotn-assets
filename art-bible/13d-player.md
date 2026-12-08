# 13d — The player

The player is the hero from Earth who walks the 33 realms. One identity, one
anchor set, one LoRA (`rotn00.safetensors`, trigger `rotn00`), four class portraits. The
body never changes with class; class reads in wardrobe, props, light and FX
(07). Slugs: `portraits/player-sage`, `-warrior`, `-merchant`, `-rogue`
(rotn-assets/game/portraits/player-<class>.webp), sprites `sprites/hero-<class>`.

## Snapshot
Reads 25 · 1.82 m · lean-athletic, long arms, a traveller's build rather than
a bodybuilder's · adult man · generated identity (no real person's likeness).

## Persona
An Earth-born field archaeologist-turned-wanderer: the curiosity of an
epigrapher, the endurance of a long-distance trekker, the manners of someone
who grew up between cultures. Chinese heritage (Han Chinese family, raised in
a port city among many languages): an East Asian face that still reads as a
traveller from anywhere — the right face for a man who crosses 33 worlds.

**Heritage:** `Chinese` — East Asian, Han Chinese look. Governs face, skin and
hair.

## Appearance
Warm light-golden skin; thick black hair with a slight wave, collar length,
usually swept back off the forehead; a short, full, well-kept beard covering
jaw and chin; dark brown eyes
under straight strong brows; monolid-leaning eyes with a calm, level gaze; a
defined jaw and high cheekbones; a small scar through the right side of the
upper lip; a leather cord at the throat with a single Earth coin (a worn
one-yuan piece) — his only object from home.

## Stature & demeanor
Easy, alert posture; weight on the back foot; looks at people's hands and
then their eyes; half-smile more than grin; reads inscriptions on everything.

## Voice
Warm baritone, measured, dry humour; asks good questions.

## Personality and psychology
Curious, principled, adaptable · O5 C4 E3 A4 N2 · ENFJ · Enneagram 9w1.
Desire — to find the way home and leave every realm better than he found it.
Fear — that home has moved on without him. Arc — learns that home is the
bonds he makes (Haven, realm 34).

## Class portraits — one face, four reads
All four: same anchor, same LoRA at 0.85, three-quarter, head to mid-thigh,
eye-level, 2048 master, delivered 1024 and 512 webp.

| class | wardrobe | props | light and setting |
| sage | layered undyed linen tunic, indigo outer robe with aether-blue embroidery at the hem, seed-and-quartz prayer beads, bare forearms with faint glowing elemental script | a carved staff of rose-oak with a floating aether shard; a palm-leaf manuscript at the belt | cool aether-blue rim light, warm key; a nexus-stone circle at dusk |
| warrior | quilted saffron gambeson under lamellar plates, rust sash, leather bracers, a round shield on his back | a broad curved sabre, war-drum strap across the chest | hard warm key, ember particles; an ash-plain fort wall |
| merchant | fitted deep-green brocade long coat over cream linen, gold buttons, a coin-belt and ledger satchel, rings | a brass balance scale and a sealed contract scroll | lantern-gold interior; a bazaar counter with silks |
| rogue | charcoal hooded wrap-jacket over a dark fitted tunic, soft boots, many small pouches, a scarf pulled down from the face | twin curved daggers, a coil of rope, lockpicks in a fold | low cool moonlight, warm lamp spill from a window; a rooftop above a sleeping city |

## Anchor tokens
+ `rotn00, bearded Chinese man with a short full beard covering jaw and chin,
thick black collar-length wavy hair swept back off the forehead, adult man age 25, warm
light-golden skin, dark brown eyes, straight strong brows, high cheekbones,
defined jaw, small scar right upper lip, leather cord with a worn coin, lean
athletic build`
− `South Asian features, short spiky hair, buzz cut, crew cut, thin moustache,
goatee, long straight hair, shoulder-length hair, centre parting, stubble, sparse
beard, wispy moustache, weathered, older, wrinkles, gaunt, teenager, boy, bodybuilder, clean-shaven, blond,
blue eyes, real person likeness`

Hero checks (pick.py): the hero must read as "collar-length wavy hair swept back
and a short full beard", not "short spiky hair and a thin moustache".
