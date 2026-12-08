# 12 — Realm atlas

One entry per realm, 1-33, plus Haven. Each realm is grounded in named
real-world cultures, eras and crafts so that every frame can be built from
reference photography rather than invention. The grounding is a blend, never a
copy: no realm reproduces one living culture's sacred dress or rites as
costume, and no realm is "exotic" set dressing. People in every realm are
specific — the faces, builds and clothes of the people who would do that
realm's work in that realm's weather.

Fields:
- **Grounding** — the real cultures, eras and places to pull reference from.
- **Land** — terrain, weather, time of day.
- **Build** — architecture, materials, how things are made.
- **Dress** — what people wear and why (climate, work, status).
- **Light** — Holy key and Dark key (01 sets angles; this sets colour).
- **Senses** — sound and scent, for music, SFX and prose cues.
- **Faction read** — the Holy keepers and the Dark cult, visually.
- **Boss** — silhouette idea for `boss-NN`.

The accent hex is the realm's `palette.accent` in src/game/realms.ts.

## Groups
- **Vasu (1-8)** — elemental world-pillars: soil, star, moon, day, wind, fire,
  dawn, light. Lived-in, rural, artisanal. Lens: wide, eye-level, natural light.
- **Rudra (9-19)** — the storm-and-ascetic realms: wrath, law, night, bone,
  balance, season, forge, becoming, time, healing, vow. Lens: tighter, more
  contrast, ritual and discipline.
- **Aditya (20-31)** — the solar-civic realms: order, contract, friendship,
  ocean, thunder, fortune, sun, roads, life, craft, dream, smallness. Lens:
  civic scale, crowds, institutions, gold.
- **Primal (32-33)** — creation and the final offering. Lens: mythic,
  monumental, sparse.

---

## 1 Dhara — Realm of the Bearing Earth · earth · `#c89b5a`
- **Grounding:** Rajasthani and Gujarati stepwells (Chand Baori, Rani ki Vav);
  Haraz terraces of Yemen; Ifugao rice terraces; Deccan basalt farming.
- **Land:** terraced red-ochre canyons, cut so deep the terraces hold their own
  weather; late-afternoon heat, dust that hangs in shafts.
- **Build:** dry-stone terraces, carved sandstone shrines, stepwells as temples,
  irrigation channels of fitted stone. Everything load-bearing and worn by hands.
- **Dress:** block-printed cotton in madder and indigo, ghagra-and-odhni cut,
  tucked up for work; silver anklets; turbans and head-cloths against sun.
- **Light:** Holy — low gold raking across terrace lips. Dark — red dust storm,
  sun a copper coin, the canyon gone maroon.
- **Senses:** wind in stone channels, hoes on hardpan, ankle bells, wet clay,
  crushed coriander, monsoon petrichor.
- **Faction read:** Deva temple of the Plough — oxen, brass ploughshares,
  vermilion on stone. Hollow Mountain cult — mining lamps, rope, pick-scarred
  walls, ash on faces.
- **Boss:** Kharva the Hollow Mountain — a walking canyon wall, terrace edges as
  ribs, a void where its heart-quarry was dug out.

## 2 Dhruva — Realm of the Fixed Star · aether · `#d9e8ff`
- **Grounding:** Ladakhi and Spitian monasteries (Hemis, Key); Sámi lavvu camps
  and duodji craft; Yakutian winter; Nordic aurora observatories.
- **Land:** blue-ice tundra under one fixed star, the sky wheeling around it;
  perpetual blue hour, diamond dust in the air.
- **Build:** whitewashed monastery blocks stepped into ice ridges, brass
  armillary spheres, felt and reindeer-hide tents, prayer-wheel corridors.
- **Dress:** layered wool and felt, quilted silk robes in navy and slate,
  reindeer-fur trims, silver and turquoise, embroidered mittens.
- **Light:** Holy — the star a hard white point, everything rimmed cyan-white.
  Dark — the star smeared into a trail, aurora gone violet and wrong.
- **Senses:** creak of ice, long horns, star-chime bells, breath fog, butter
  lamps, juniper smoke.
- **Faction read:** Star-Anchor monks — still, symmetric, navy and silver.
  Unravelers — frayed knotwork, loose threads, compasses spinning.
- **Boss:** Chanda the Unmoved — a seated colossus of ice and brass rings, so
  still frost grows on its eyes.

## 3 Soma — Realm of the Moon-Tide · water · `#bfe3ff`
- **Grounding:** Kashmir's Dal Lake and shikaras; Inle Lake leg-rowers and
  floating gardens; Kashan rosewater distillation; Kerala lamp-lit temple tanks.
- **Land:** silver lakes beneath three moons; tides with no ocean; mist on still
  water, reed islands, lotus beds.
- **Build:** carved cedar houseboats, copper alembics and glass condensers on
  floating platforms, reed walkways, moon-gates.
- **Dress:** fine pashmina and pheran in moon-grey and pearl, silver threadwork,
  veils of silk organza, pearl strings; rowers' wrapped cotton longyi.
- **Light:** Holy — triple moonlight, three soft shadows per figure. Dark —
  eclipse: one moon bitten black, red corona on the water.
- **Senses:** drip of condensers, paddle on water, temple bells over a lake,
  rose and cardamom steam, cold wet stone.
- **Faction read:** Moon-Priestesses — silver, pearl, white veils, alembics.
  Eclipse Court — black lacquer, smoked glass, poison-indigo.
- **Boss:** Rahu's Maw — a severed head of night with a mouth like an eclipse,
  trailing dark nectar.

## 4 Ahas — Realm of the Bright Day · air · `#ffe9a3`
- **Grounding:** Mongolian and Kazakh steppe life — ger camps, eagle hunters,
  horse-racing children's festivals replaced here with adult riders; Scythian
  goldwork; Rajasthani Pushkar camel fairs.
- **Land:** endless golden grass under a sun that never quite sets; long
  shadows, wind rippling the grass in waves.
- **Build:** felt gers with painted lattice doors, stone circles, ovoo cairns
  with blue silk, horse-hair standards.
- **Dress:** deel coats in saffron and sky blue, riding boots with upturned
  toes, leather belts with gold plaques, fur hats, bare forearms in the heat.
- **Light:** Holy — permanent golden hour, warm backlight through grass. Dark —
  the one shadowed valley: blue-black, cold, wolf-eyes.
- **Senses:** hooves, morin khuur fiddle, throat song, wind, mare's milk,
  horse sweat, sun-baked leather.
- **Faction read:** Dawn-Riders — gold discs, banners, galloping lines.
  Night-That-Waits — black felt, bone masks, a camp that never moves.
- **Boss:** Andhas the Long Shadow — a horseman's shadow peeled off the ground,
  forty metres long and still growing.

## 5 Anila — Realm of the Free Wind · air · `#ffffff`
- **Grounding:** Gujarat's Uttarayan kite festival; Andean Quechua backstrap
  weaving and Titicaca reed boats; Polynesian wayfinding; Ladakhi prayer flags.
- **Land:** drifting rock islands in open sky, bridges of rope, cloud seas below;
  wind always moving, light always changing.
- **Build:** woven bridges, kite-sail windmills, homes lashed to rock with
  braided cable, looms on cliff edges.
- **Dress:** lightweight layered silks that stream in wind, woven belts with
  message-patterns, feather trims, leather wrist-guards for the cord.
- **Light:** Holy — bright scattered skylight, white clouds as bounce. Dark —
  dead calm, haze, a sky gone the yellow of no wind.
- **Senses:** flags snapping, bone flutes, ratchet of reels, wind-harps;
  ozone, cold rock, raw wool.
- **Faction read:** Gale-Weavers — streaming colour, kites, cords in hand.
  The Still — airless glass jars, grey wrappings, closed mouths.
- **Boss:** Nishvana the Breath-Thief — a vast collapsed lung of a creature,
  folding the sky inward.

## 6 Anala — Realm of the Sacred Flame · fire · `#ffc36b`
- **Grounding:** Zoroastrian fire temples of Yazd; Ijen sulphur miners of Java;
  Balinese fire dance; Icelandic lava fields.
- **Land:** calderas, lava tubes, obsidian slopes, permanent ember-glow at night.
- **Build:** domed mud-brick fire temples with wind-catchers, basalt shelters,
  brass braziers kept lit for centuries.
- **Dress:** heat-wise linen and raw silk, short sleeves, leather aprons,
  sweat-dark headwraps, gold torques of the clans.
- **Light:** Holy — warm underlight from the hearth, gold on every face. Dark —
  corpse-fire green-orange, smoke ceilings, light that does not warm.
- **Senses:** roar of vents, crackle, hand drums, sulphur, sandalwood, hot iron.
- **Faction read:** Flame-Keepers — brass, gold, tended order. Ash-Eaters — grey
  ash on skin, burnt cloth, empty braziers.
- **Boss:** Kravya the Corpse-Flame — a pyre that walks, its fuel visible
  inside its ribs.

## 7 Pratyusha — Realm of the First Dawn · holy · `#ffd7a3`
- **Grounding:** Georgian polyphonic choirs; Kodagu and Wayanad hill forests at
  dawn; raga Bhairav and Bengali dawn songs; Japanese cedar groves.
- **Land:** rose-gold forest held just before sunrise; dew, mist in tiers,
  rose-oak trees with hymn-carved bark.
- **Build:** open-air choir galleries of living wood, carved wooden screens,
  lanterns of rose quartz.
- **Dress:** sheer layered cotton voile in blush and apricot, wrapped and
  pleated, flower garlands, bare feet on moss.
- **Light:** Holy — the sun one degree below the horizon, all light indirect,
  pink-gold. Dark — dawn refused: stalled blue, unborn grey.
- **Senses:** choir drone, birds waking, dripping leaves; jasmine, wet bark,
  cold morning air.
- **Faction read:** Dawn-Choir — open mouths, open hands, rose and gold.
  Nevermorn — muffled mouths, wax-sealed lips, blackout veils.
- **Boss:** Avyakta the Unrisen — a sun-shaped absence, a hole in the dawn.

## 8 Prabhasa — Realm of the Shining Splendor · holy · `#fff3c9`
- **Grounding:** Sheesh Mahal mirror palaces (Amber, Jaipur); Iranian aina-kari
  mirror mosaic (Shah Cheragh); Salar de Uyuni; Bohemian crystal works.
- **Land:** plains of living crystal that record deeds in light; mirror ground,
  prismatic flare, cold clear air.
- **Build:** halls of cut mirror and quartz lattice, archive-towers of faceted
  glass, wardens' ledgers in light.
- **Dress:** structured ivory and champagne, mirror-work embroidery (shisha),
  crisp collars, geometric jewellery.
- **Light:** Holy — clean white key, rainbow caustics. Dark — false facets:
  light that comes from the wrong side.
- **Senses:** glass singing, ticking of cooling crystal; cold mineral air,
  polish, ozone.
- **Faction read:** Mirror-Wardens — symmetry, ivory, honest flat light.
  Prism Syndicate — oil-slick colour, tinted lenses, cut jewels.
- **Boss:** Vibhrama the Great Falsehood — a kaleidoscope wearing a face,
  never the same from two angles.

## 9 Manyu — Realm of the Righteous Wrath · fire · `#ff9d6b`
- **Grounding:** Rajput and Maratha cavalry; Sikh Nihang gatka; the Kurukshetra
  plain; Japanese Edo-era codes of conduct as structure, not costume.
- **Land:** ash plains where every war still smoulders; embers under grey crust,
  heat shimmer, broken standards.
- **Build:** memorial chhatris, sword-walls, fortified camps of stone and iron.
- **Dress:** lamellar and quilted armour over cotton, saffron and rust, tight
  turbans and topknots, sword belts; scars worn uncovered.
- **Light:** Holy — dusk through smoke, orange key, hard edges. Dark — red
  rapture: blood-coloured sky, flicker.
- **Senses:** war drums (nagara), clashing drills, wind in ash; smoke, iron,
  oiled leather.
- **Faction read:** War-Justs — order, ranks, sheathed blades. Red Rapture —
  unsheathed, painted red, disorder.
- **Boss:** Krodha the Uncaged Wrath — a war-god torn out of its own armour.

## 10 Manu — Realm of the First Law · earth · `#e8e0d0`
- **Grounding:** Mughal pietra dura and Fatehpur Sikri; Ashokan edict pillars;
  the Library of Celsus; Roman law courts.
- **Land:** a white marble city where every law is carved on a wall; shadowless
  noon, dust of chiselled stone.
- **Build:** marble colonnades, inlaid stone, carved script on every surface,
  scriptorium rooms with ink-stained desks.
- **Dress:** fine cream and charcoal silks, ink-black stoles, marble-grey
  pleats, reading glasses on chains, brass styluses.
- **Light:** Holy — high white noon, marble bounce. Dark — erased walls, blank
  stone glowing faintly, chisel dust in shafts.
- **Senses:** chisels, page-turning, echoing halls; ink, lime, cool stone.
- **Faction read:** Law-Scribes — script, order, ink. The Blank — white masks,
  sandpaper gloves, smoothed walls.
- **Boss:** Shunya the Unwritten — a figure of uncarved marble, featureless.

## 11 Mahinasa — Realm of the Great Night · water · `#9ac8e8`
- **Grounding:** Varanasi ghats at night and the Ganga aarti; Venice in fog;
  Hội An lantern river; Bangladeshi river boats.
- **Land:** a drowned city in a year-long night; canals, half-sunk cathedrals,
  one lamp per house.
- **Build:** stone ghats leading into water, boat-houses, sunken domes, lamp
  posts of corroded bronze.
- **Dress:** long hooded canal cloaks in petrol blue, oiled cotton, wet hair,
  silver nose rings, layered shawls against damp.
- **Light:** Holy — warm lamp pools on black water. Dark — cold blue drowned
  light from below, faces of the dead in reflections.
- **Senses:** oar drip, distant bells, lapping water; wet stone, ghee lamps,
  marigold rot.
- **Faction read:** Lamp-Keepers — small warm lights, boats, lanterns.
  Deep-Drowned — pale faces under water, weighted robes, closed eyes.
- **Boss:** Nimajjana the Great Submersion — a tide with arms.

## 12 Mahan — Realm of the Titans' Grave · aether · `#f0e0b0`
- **Grounding:** Mogao caves at Dunhuang; Jaisalmer's golden fort; Tuareg indigo
  and silverwork; Gobi fossil beds.
- **Land:** desert of titan bones, each rib a tower; dunes, wind-carved bone,
  dusk the colour of old ivory.
- **Build:** monasteries cut into marrow-caves, bone-and-sandstone stair towers,
  painted cave walls.
- **Dress:** saffron and indigo wraps, shaved heads among monks, bone beads,
  heavy mantles against cold desert nights.
- **Light:** Holy — long dusk, warm ivory. Dark — blue night, bone phosphor.
- **Senses:** wind through ribs like an organ; dust, myrrh, cold sand.
- **Faction read:** Ossuary Monks — saffron, scrolls, gentle. Marrow-Thieves —
  hooks, black veils, vials of grey marrow.
- **Boss:** Asthi the Last Titan — an animate skeleton the size of a hill.

## 13 Shiva — Realm of the Auspicious Balance · holy · `#fff0d0`
- **Grounding:** Kedarnath and the Kailash kora; Bhutanese dzongs; Japanese
  yamabushi mountain ascetics; Himalayan hermitages.
- **Land:** meditation peaks, snow ridges, waterfalls into fog; still air.
- **Build:** stone hermitages, prayer cairns, rope bridges, a cave behind a
  waterfall.
- **Dress:** undyed wool and ash-grey cotton, rudraksha beads, crescent
  ornaments, simple and exactly balanced.
- **Light:** Holy — snow bounce, soft and even. Dark — split light: one side
  burning, one frozen.
- **Senses:** wind, a single bell, water; snow, cold smoke, cedar.
- **Faction read:** Balance-Keepers — symmetry, stillness. The Extremes —
  asymmetric paint, half-burnt/half-frozen robes.
- **Boss:** Ugra-Shanti the Broken Peace — a meditating colossus split down the
  middle, one half raging.

## 14 Rtudhvaja — Realm of the Turning Seasons · air · `#ffd0e0`
- **Grounding:** Kashmir chinar autumns; Japanese seasonal dress and kigo;
  Persian charbagh quartered gardens; Kyoto's four-season gardens.
- **Land:** a spiral valley in four quarters — blossom, high summer, red autumn,
  snow — each with its own weather.
- **Build:** quartered gardens, pavilions that face four ways, moon bridges.
- **Dress:** reversible and layered robes that change with the quarter walked
  into; season-coloured sashes.
- **Light:** Holy — each quarter keyed to its season. Dark — the wheel stuck in
  winter: grey, blue, frozen petals.
- **Senses:** wind chimes, cicadas, crunch of leaves, snow hush; blossom, cut
  grass, woodsmoke, frost.
- **Faction read:** Season-Turners — moving, colourful. Ever-Winter court —
  white furs, ice crowns, stillness.
- **Boss:** Himavat the Stopped Wheel — a frozen wheel of a giant, spokes of
  ice.

## 15 Ugraretas — Realm of the Fierce Seed-Fire · fire · `#ffcf8a`
- **Grounding:** Bastar dhokra lost-wax casting; Damascus and wootz steel;
  Japanese tatara furnaces; Kutch bell-makers.
- **Land:** forge canyons, sparks rising like weather, slag rivers.
- **Build:** stone forges stacked into cliff faces, bellows-houses, cooling
  troughs.
- **Dress:** leather aprons, short wraps, copper coils, soot, forearm guards,
  hair bound tight.
- **Light:** Holy — white-gold forge key. Dark — cold forges, grey cinders.
- **Senses:** hammers, bellows, quench hiss; hot metal, charcoal, sweat.
- **Faction read:** Spark-Smiths — made things everywhere. Cinder-Born —
  broken objects, ash hands.
- **Boss:** Vidhvamsa the Great Unmaking — a hammer that walks, crushing.

## 16 Bhava — Realm of Endless Becoming · earth · `#a8e890`
- **Grounding:** Khasi living root bridges of Meghalaya; Western Ghats
  rainforest; Dayak Borneo longhouses; Sri Lankan jungle monasteries.
- **Land:** a jungle in mid-transformation — trees into birds, rivers into song;
  green light, moths, rain.
- **Build:** living root bridges, longhouses, moss shrines.
- **Dress:** green and moss-gold wraps, leaf-print batik, flowers in hair, bare
  shoulders in humidity.
- **Light:** Holy — dappled green-gold. Dark — dead grey stillness, mould.
- **Senses:** birdsong, rain, frogs, hum; wet earth, flowers, rot.
- **Faction read:** Becoming-Gardeners — growth and colour. Stillborn — grey,
  salted earth, pressed dead flowers.
- **Boss:** Nirbija the Seedless One — a hollow husk of a tree that eats green.

## 17 Kala — Realm of Devouring Time · dark · `#d0d0f0`
- **Grounding:** Jantar Mantar observatories; Prague's astronomical clock;
  al-Jazari's automata; Victorian clockmakers.
- **Land:** brass-and-bone ruins where time runs in loops; dust that falls up.
- **Build:** brass gearwork cathedrals, stone sundials, bone escapements.
- **Dress:** fitted dark velvet and brass, high collars, chains, a silver streak
  in black hair as a realm marker.
- **Light:** Holy — brass warm. Dark — lavender moonlight, time-frozen motes.
- **Senses:** ticking, chimes, grinding gears; oil, dust, old paper.
- **Faction read:** Hour-Keepers — brass tools, oil-cans. Undying — youth-masks
  over aged hands, hourglasses full of light.
- **Boss:** Akshaya the Undying One — a figure made of stolen hours, all ages
  at once.

## 18 Vamadeva — Realm of the Healing Waters · water · `#d0f0e0`
- **Grounding:** Japanese onsen towns; Turkish hammams; Pamukkale travertines;
  Kerala Ayurvedic healing.
- **Land:** white travertine terraces of hot springs; steam, mint-green water.
- **Build:** stone bathhouses, wooden pavilions, copper basins.
- **Dress:** wrapped linen and cotton robes, damp at the hem, healers' wraps in
  sage and pearl, pearl veils.
- **Light:** Holy — soft steam-diffused light. Dark — leech-lords' gilded
  private baths, green-black water.
- **Senses:** bubbling, drip, soft voices; eucalyptus, sulphur, sandalwood oil.
- **Faction read:** Spring-Sisters — pale linen, open hands. Leech-Lords —
  rich brocade, rings, ledgers of memory.
- **Boss:** Pipasa the Unslaked Thirst — a dry cracked giant drinking a lake.

## 19 Dhrtavrata — Realm of the Unbroken Vow · holy · `#f0e0c0`
- **Grounding:** Meteora monasteries; Tawang; Jain Palitana temple hill and
  vow culture; Mont-Saint-Michel.
- **Land:** spires built on kept promises; cliffs, candle-lit nights.
- **Build:** tall stone spires with rope lifts, candle halls, oath-walls.
- **Dress:** severe cut, white and deep umber, long braids, vow cords on wrists,
  oath script embroidered.
- **Light:** Holy — candlelight, warm. Dark — guttered candles, smoke.
- **Senses:** bells, footsteps on stone, chant; wax, incense, cold air.
- **Faction read:** Vow-Sworn — cords, candles, discipline. Forsworn — cut
  cords, broken seals, knotted rags.
- **Boss:** Vikriti the First Lie — a smiling figure that speaks in your voice.

## 20 Dhatr — Realm of the Established Order · earth · `#f0d890`
- **Grounding:** Punjab wheat country and its baisakhi harvest; Indus Valley
  grid cities (Mohenjo-daro, Dholavira) with their weights and drains; Nile
  granaries and Old Kingdom scribes; Dutch polder surveying.
- **Land:** golden wheat plains on a perfect surveyed grid to every horizon;
  big sky, raised field-roads, boundary stones at every corner, irrigation
  cuts like ruled lines.
- **Build:** fired-brick granaries with vent slits, stepped water tanks,
  boundary stones carved with numerals, measuring halls with standard weights
  in polished chert.
- **Dress:** practical kurta and salwar in wheat, ochre and indigo, sashes for
  tally-cords, headscarves knotted over a bun, brass surveyor's chains worn as
  insignia, sun-lined faces.
- **Light:** Holy — high harvest sun, white-gold, dust motes over threshing
  floors. Dark — the locust sky: daylight going brown, a moving ceiling.
- **Senses:** threshing flails, bullock bells, wind through ripe wheat, the
  click of weights; fresh flour, straw, cut stubble, hot brick.
- **Faction read:** Order-Wardens — ledgers, measures, straight lines, neat
  stacks. Locust Compact — chitin masks, wing-cloaks that rattle, mandible
  jewellery, eaten edges on everything they touch.
- **Boss:** Salabha the Endless Hunger — a locust queen the size of a granary,
  wings of torn harvest banners.

## 21 Aryaman — Realm of the Sacred Contract · holy · `#f8e8c0`
- **Grounding:** the Mughal diwan-i-aam and its petition rituals; Venetian
  notaries and the Doge's chancery; Ottoman kadı courts; Chettinad merchant
  mansions with their Burma teak and Athangudi tiles.
- **Land:** one endless courthouse that is the whole realm — corridors become
  streets, courtyards become squares, archives become hills.
- **Build:** carved teak galleries, tiled courtyards with fountains, archive
  stacks of scroll-cases to the ceiling, benches of black stone, wax-seal
  presses as altars.
- **Dress:** sharp and elegant — ivory and wax-red silks with structured
  shoulders, contract stoles embroidered with clause-script, seal diadems,
  signet rings, kohl.
- **Light:** Holy — clerestory shafts through jali screens, dust like gold leaf.
  Dark — candlelit back rooms, small print glowing under a lens.
- **Senses:** quill scratch, stamp thud, murmured oaths, fountain; sealing wax,
  parchment, rose water, sandalwood.
- **Faction read:** Seal-Bearers — red wax, ivory, open documents. Fine Print —
  black silk, magnifier monocles, script tattooed too small to read.
- **Boss:** Antarvakya the Hidden Clause — a scroll that unrolls into a mouth
  lined with sub-clauses.

## 22 Mitra — Realm of the True Friendship · holy · `#ffe0a8`
- **Grounding:** Budapest's Buda and Pest across the Danube; the Stari Most of
  Mostar and its divers; Hyderabad and Secunderabad; Kolkata's Howrah bridge
  and its flower market below.
- **Land:** twin cities on opposite banks of a wide slow river, joined by a
  bridge older than either; ferries, ghats, kites over both banks.
- **Build:** one bank in rose sandstone domes, the other in whitewashed timber;
  the bridge's centre span hung with bells, each rung by a pair of friends.
- **Dress:** shawls that weave both cities' patterns into one; twin braids;
  bridge-bell earrings; everyday cotton made special by one shared colour.
- **Light:** Holy — sunset laid across the water like a second bridge. Dark —
  river fog that hides one bank from the other.
- **Senses:** bridge bells, ferry horns, two market dialects; river silt,
  marigolds, fried bread, chai.
- **Faction read:** Bridge-Keepers — two-tone sashes, linked hands. Sunderers —
  hooded whisperers, half-masks, notes passed in sleeves.
- **Boss:** Dvandva the Two-Faced — a figure split vertically, each half
  dressed for a different bank, arguing with itself.

## 23 Varuna — Realm of the Boundless Ocean · water · `#a8e0f0`
- **Grounding:** Lakshadweep and the Maldivian atolls; Bajau sea nomads and
  their lepa boats; Tongan and Fijian chiefly courts; the Malabar dhow trade.
- **Land:** island chains in a living ocean that judges every oath spoken over
  water; lagoons, reefs, blue holes, sudden squalls.
- **Build:** coral-stone court platforms at the tide line, stilt houses, dhow
  yards, oath-stones half submerged at high tide.
- **Dress:** sea-blue and coral, salt-stiff linen, shell and pearl regalia,
  wet hair worn loose as a sign of honesty before the sea.
- **Light:** Holy — midday turquoise, caustics on every surface. Dark — storm
  black water, green lightning under the waves.
- **Senses:** surf, conch, rigging, gulls; salt, coconut oil, tar, fish smoke.
- **Faction read:** Tide-Judges — coral crowns, shell staffs, barefoot.
  Drowned Compact — red sails, rust, tattoos of debts, blood-soaked rope.
- **Boss:** Graha the Ocean's Grasp — a leviathan made of grasping hands.

## 24 Indra — Realm of the Thunder-Peaks · air · `#fff0a0`
- **Grounding:** Bhutan, the land of the thunder dragon, and its dzongs; Svaneti
  tower villages of Georgia; Andean high passes and their apacheta cairns.
- **Land:** peaks that drink lightning; storm-cloud seas below, wet black rock,
  thunderstorms on a schedule.
- **Build:** defensive tower houses, copper lightning rods in spirals, prayer
  flags in storm colours, strike-craters fused to glass.
- **Dress:** regal storm-grey and white-gold, mantles trimmed with feathers of
  great raptors, thunder crowns of copper and quartz.
- **Light:** Holy — lightning-lit stills, white and hard. Dark — dammed sky,
  dry yellow haze, storms trapped in glass jars.
- **Senses:** thunder, horns, rain on slate; ozone, wet stone, juniper smoke.
- **Faction read:** Storm-Sovereigns — gold, white, open sky. Rain-Shadow —
  dry robes, dams, weather sold in jars.
- **Boss:** Vritra the Withholder — a coiled serpent-dam holding the storms.

## 25 Bhaga — Realm of the Apportioned Fortune · earth · `#ffd870`
- **Grounding:** Jaipur's Johari Bazaar gem trade; Istanbul's Grand Bazaar;
  Marrakech souks; 1960s Macau casinos.
- **Land:** a bazaar city where luck itself is weighed at birth; lantern
  alleys, rooftop terraces, gambling halls.
- **Build:** arcades of pink plaster, gem shops with brass scales, casino halls
  of green baize and mirrors.
- **Dress:** jewelled veils, coin belts, warm brown and gold, rings on every
  finger, kohl and henna.
- **Light:** Holy — lantern gold. Dark — sickly green casino light, smoke.
- **Senses:** haggling, coins, dice, music; spices, attar, tobacco, tea.
- **Faction read:** Fortune-Weighers — honest brass scales, open palms.
  Loaded Dice — green visors, dice tokens, weighted rings.
- **Boss:** Akrita the Crooked Scale — a scale that eats what it weighs.

## 26 Vivasvan — Realm of the Radiant Sun · fire · `#fff8d0`
- **Grounding:** Konark's Sun Temple chariot; Amarna and the Aten's open
  courts; Egypt's White Desert chalk; Atacama salt flats.
- **Land:** a mirror desert that reflects truths, not faces; white chalk
  forms, heat shimmer, salt crusts.
- **Build:** open-roofed sun temples, wheel-carved stone, mirror fields angled
  to the sun, sundials as witness-boxes.
- **Dress:** radiant pleated linen, gold collars, mirror fans, straight golden
  hair, kohl to cut glare.
- **Light:** Holy — overhead sun, no shadows to hide in. Dark — false
  reflections, gilded haze, flattering soft-focus.
- **Senses:** wind, silence, sistrum; hot sand, linen, myrrh, frankincense.
- **Faction read:** Sun-Witnesses — mirrors, plain truth. Flatterers — gilt
  masks, soft-focus veils, gold-dust.
- **Boss:** Mithya the Fair Falsehood — a beautiful reflection that lies.

## 27 Pushan — Realm of the Ten Thousand Roads · earth · `#e8d8a8`
- **Grounding:** Samarkand and Bukhara caravanserais; Banjara nomads and their
  mirror-work; the Grand Trunk Road; the Camino's waymarks.
- **Land:** a crossroads-world, every road touching once; dust, milestones,
  roadside shrines.
- **Build:** caravanserais with arched iwans, milestone pillars, shrines at
  crossroads, inns with lantern posts.
- **Dress:** travel-worn mirror-work and embroidery, map scarves, staffs,
  sandals, cowrie shells, silver.
- **Light:** Holy — morning road, long shadows forward. Dark — fog swallowing
  roads, vanishing travellers.
- **Senses:** caravan bells, footsteps, stories by fire; dust, chai, camel.
- **Faction read:** Road-Shepherds — staffs, lanterns, maps. Toll-Eaters —
  chains, barriers, tolls in teeth.
- **Boss:** Apanthan the Wayless One — a walking maze, roads as limbs.

## 28 Savitr — Realm of the Vivifying Sun · holy · `#fff0b0`
- **Grounding:** Modhera Sun Temple and its stepped Surya Kund; the Inca
  Coricancha and Inti Raymi solstice rites; Bali's subak water temples and
  rice terraces; Mexican cempasúchil marigold fields.
- **Land:** temple steps descending from a sun that gives life to all it
  touches; marigold terraces, water stepping down tank to tank, orchards that
  fruit year-round.
- **Build:** stepped sandstone tanks with hundreds of small shrines, gold-lined
  inner sanctums, irrigated terraces cut by priest-engineers, seed-vaults under
  the first step.
- **Dress:** marigold, saffron and vermilion silks; life-thread sashes knotted
  once per life saved; sun crowns of beaten gold and marigold heads; bare arms
  and shoulders in the heat.
- **Light:** Holy — warm low sun down the steps, every face rim-lit, water
  throwing gold. Dark — the Withering: bleached white light, cracked tank beds,
  shadows gone grey and shallow.
- **Senses:** conch, chant, water running stair to stair; marigold, ghee, wet
  earth, ripe mango.
- **Faction read:** Life-Priests — marigold, water vessels, open-handed giving.
  Withering — undyed grey, bones showing through skin, dry gourds, ledgers of
  debt.
- **Boss:** Shosha the Great Drying — a husk of a sun hanging over the steps,
  all heat and no life, pulling water out of everything it lights.

## 29 Tvashtr — Realm of the Divine Artificer · earth · `#f0c080`
- **Grounding:** Swamimalai Chola bronze lost-wax casting; Sheffield crucible
  steel and its little mesters; Meiji-era Japanese workshops; Nuremberg
  instrument makers.
- **Land:** the foundry where the gods' tools were made; a city of chimneys,
  molten channels, guild yards and testing grounds.
- **Build:** brick workshops with saw-tooth roofs, guild halls with brass doors
  and quota boards, clockwork cranes, decommissioned crucibles as shrines.
- **Dress:** artisan aprons over fitted linen, sleeves rolled, leather tool
  belts, brass goggles pushed up into braided hair, grease on forearms.
- **Light:** Holy — molten gold underlight, sparks as practicals. Dark — slag
  black, red smoke, arc-light blue from weapon lines.
- **Senses:** drop hammers, lathes, shift whistles; machine oil, hot brass,
  coal smoke, quench water.
- **Faction read:** Artificer-Guilds — guild stamps, oath tags on every tool.
  Slag-Lords — top hats and furred collars, weapon racks, scrip instead of coin.
- **Boss:** Ayas the Iron Regret — a weapon-golem built of every arm the
  foundry ever sold, weeping rust.

## 30 Vishnu — Realm of the All-Pervading Peace · aether · `#f0d8e8`
- **Grounding:** Kerala's Padmanabhaswamy and the reclining Anantashayana image;
  Angkor's lotus barays; Hangzhou's West Lake; Kumarakom backwaters at dawn.
- **Land:** a lotus-sea where the preserver-god dreamed the world; still water
  to every horizon, stars visible by day, giant buds that hold sleeping places.
- **Build:** floating pavilions of teak and lacquer, serpent-coil bridges,
  lotus-leaf platforms, dream-shrines inside closed buds.
- **Dress:** indigo and lotus-pink silks that pool like water, starry veils,
  lotus crowns, bare feet, drowsy layered drapes.
- **Light:** Holy — soft pearl dream-light from below the water. Dark —
  nightmare violet, buds swollen black, egg sacs glinting.
- **Senses:** water lapping, distant gong, slow breathing; lotus, camphor,
  sandalwood, rain on leaves.
- **Faction read:** Dream-Keepers — still, lotus, lamp-lit. Nightmare-Brood —
  hatchlings, egg sacs, buds that tick.
- **Boss:** Madhu the Stolen Dream — a demon woven from a stolen dream, sweet as
  honey and as sticky.

## 31 Vamana — Realm of the Humble Stride · air · `#e8f0b0`
- **Grounding:** Japanese bonsai, saikei and miniature gardens; Mughal and
  Pahari miniature painting; the Kandyan kingdom of Sri Lanka; English cottage
  gardens.
- **Land:** a kingdom small enough to cross in three strides — the land is
  small, the people are ordinary adult size; hills knee-high, rivers you step
  across, forests of bonsai.
- **Build:** palaces you can see over, mushroom thrones, flowered terraces,
  painted pavilions like miniature paintings brought to life.
- **Dress:** flower crowns, garden silks in leaf-green and buttercup, embroidered
  boleros, sturdy boots for striding.
- **Light:** Holy — bright garden morning, sharp miniature-painting clarity.
  Dark — huge throne shadows falling across the whole kingdom at once.
- **Senses:** small bells, wrens, bees; crushed thyme, moss, rain on flowers.
- **Faction read:** Stride-Keepers — quick, witty, modest. Empire-Seed —
  thrones that grow, banners that lengthen, ever-taller crowns.
- **Boss:** Bali-Reborn the Sprouting Empire — a throne-tree whose roots crack
  the kingdom.

## 32 Prajapati — Realm of the First Father · aether · `#f0e8c0`
- **Grounding:** Kolkata's Kumartuli clay-idol makers; Bankura terracotta
  horses; Mesopotamian Ubaid clay figures; Jōmon pottery.
- **Land:** the garden where every living thing was shaped; clay pits, rivers
  of slip, half-made creatures wandering through orchards.
- **Build:** open clay workshops under thatch, kilns cut into banks, racks of
  drying forms, a never-emptied clay-bin.
- **Dress:** clay-stained wraps, earthen ochre and grey, sleeves rolled to the
  shoulder, a halo of fired clay.
- **Light:** Holy — primordial gold, first morning. Dark — discarded forms
  piled in shadow, wrong-angled light.
- **Senses:** wet clay slap, kiln roar, wind through reeds; wet earth, river,
  straw.
- **Faction read:** Shape-Keepers — clay tools, pruning knives, calm hands.
  Unshaped — lumpen forms, fingerprints in the wrong places.
- **Boss:** Vikara the Rejected Shape — a colossus of every discarded form
  stuck together.

## 33 Vashatkara — Realm of the Final Offering · dark · `#d8b8f0`
- **Grounding:** the Vedic Agnicayana bird-shaped fire altar; Borobudur's
  ascending mandala; Tibetan butter-lamp halls; Byzantine domes for scale.
- **Land:** the nexus-throne where all 33 leylines meet; a platform in space,
  Earth visible below like a blue lamp; stars, cold, silence.
- **Build:** a mandala of terraces, 33 offering bowls in rings, the throne at
  the centre, its root gnawed.
- **Dress:** offering-bearer robes of white and violet, blue-flame crowns,
  white hair, ash on the brow, silver.
- **Light:** Holy — thirty-three lamps, one per realm, each its own colour.
  Dark — the Void Maw's absence: light that falls in and does not return.
- **Senses:** chant, crackle, the hum of leylines; ghee, smoke, cold space.
- **Faction read:** Offering-Bearers — lamps, bowls, hands open. Void Maw —
  absence itself, edges of frames gone dark.
- **Boss:** Andhaka the Void Maw — neither holy nor dark, the hunger between,
  a mouth the shape of the throne's shadow.

## 34 Haven of Bonds · aether
- **Grounding:** a lotus courtyard house — Kerala nalukettu, Chettinad
  courtyards, a Kyoto machiya garden.
- **Land:** a calm personal realm, lotus pool, dusk.
- **Read:** every companion's realm leaves one object here once bonded; the room
  fills with them over the game.
