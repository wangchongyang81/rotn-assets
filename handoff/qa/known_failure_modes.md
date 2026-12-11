# Known failure modes and drift patterns

Taken from `pipeline/AUDIT-IDENTITY-2026-12-10.md` (sections 2, 4, 8, 9), which holds the measurements.

## Cast-wide
- **Build not learned unless named.** A lock draws the checkpoint's default build unless the prompt names hers. Always name the build.
- **Named build overdrawn by a retrain.** CH15, CH22, CH29: with the build named the retrain draws about 0.33 wider than the first lock (2.262 -> 2.591, 2.372 -> 2.693, 2.181 -> 2.542). The body set's captions name the build, the retrain learns it, the prompt adds it again. Their retrains were not accepted.
- **Four-expression ceiling.** CH00, CH05, CH09, CH31 (and CH18's expression part) held only anger, joy, laughter, tenderness after the first retrain: sorrow and contempt read 0.00, fear and surprise 0.0 to 0.3. With the expression images at ten repeats CH00 and CH05 reached seven, CH31 five (fear at 0.506), CH09 stayed at four.
- **Whole figures read younger.** Gate 0's age read turns down about one whole-figure draft in two for some characters (CH10, CH18, CH11) while their close-ups pass. Turned-down images are deleted.
- **Reads older than 24 to 25.** CH16 (whole figures read 30 with the first lock, 33 with the retrain), CH32 (27 -> 28), CH20 (28 -> 30), CH04 (26 -> 28). CH16 and CH32 were put back on their first locks by the owner.
- **Neck.** A lock's neck sits 0.05 to 0.09 above the middle of the necks it was taught; the checkpoint alone draws whole figures at 0.66. Body-set images over 0.60 were not taught. CH26's hero itself reads 0.743 and her anchors 0.71 to 0.83. CH03's dossier names a long neck (cap 0.82). CH07's hero reads 1.10.
- **Face small in whole figures.** Body-shot faces match the hero 0.10 to 0.20 lower than close-ups until painted again (refit.py).
- **Profile anchors.** Many `face-profile` anchors are three-quarter views (recorded with a negative `arc`): the lock pins the training set's head turn.
- **Body anchors cut at the thigh or hip** for some first-lock sets (CH06, CH07, CH10, CH21, CH30 body-front and body-34 are half-length).
- **Outfit colour drift.** CH32's lock pulls every outfit toward clay tones (ochre asked, grey-olive drawn); CH28's evening gown came out teal twice before vermilion; CH10's evening gown white where charcoal is asked.
- **Cut drift against the house negative.** CH08's evening anchor is a strapless bodice; CH22's and CH29's evening anchors have deep V necklines; CH19's and CH06's from-behind anchors show an opening in the back. All are first-run or redo results that passed gate 0.
- **Measuring pose not followed.** With some builds named the figures keep the arms down (CH32: 0 of 96; CH11: 5 of 96; CH30: 4 of 36), so the build-named half of the body check could not be measured for CH11 and CH32.

## Per character
See `retrain_missed_check` and `retrain_outcome` in `anchor_registry.json` and the reports in `qa/CH##.json`.
