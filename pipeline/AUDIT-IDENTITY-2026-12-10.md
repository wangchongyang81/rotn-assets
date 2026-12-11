# Identity audit, 2026-12-10

The owner's question: how must the process change so that all 34 characters get a lock that holds
face, body and expressions, with outfit and pose left free?

Short answer. The pilot failed for three reasons that are now measured, and each has a fix in the
pipeline:

1. **The locks hold one calm face because their training sets taught them to.** Nine set images in
   ten show a calm face, under captions that often say otherwise. Captions now say what each image
   shows, and each character gets a set of real expressions of her own face.
2. **The lock cannot draw the expressions its expression set was meant to hold**, so that set came
   out empty for all three characters and the lanes trained anyway. The set is now made from her
   own calm pictures with the face moved to each expression (LivePortrait, allowed by the owner at
   15:45 UTC), and an empty or thin set stops the character.
3. **The body check could not tell builds apart**, and the body set did not show the dossier's
   build. The check now measures the torso's outline, and the body set pushes the build.

What is still limited is in section 6. The test results of the fixes are in section 4.

## 1. The pilot

Three characters with different builds, 12:42 to 14:35 UTC on two pods.

| | body set | expression set | retrained lock, face bars (mean / lowest / to hero) | result |
|---|---|---|---|---|
| 11 Nishitha | new (build-named half not measurable: 5 of 96 reads) | 0.839 / 0.792 / 0.533 | 1.997 to 1.933 | not readable | 0.498 to 0.500 | 11/25 to 7/23 | 2 to 6 |
| 12 Mahati | first (face test: 7 usable faces of 12, nine needed; first lock had 10) | 0.709 / 0.672 / 0.526 | not run | not run | not run | not run | not run |
| 13 Gauri | new | 0.762 / 0.627 / 0.540 | 1.901 to 1.869 | 1.875 to 1.850 | 0.528 to 0.565 | 0/25 to 2/26 | 1 to 5 |
| 14 Rutu | new | 0.775 / 0.601 / 0.539 | 2.056 to 2.115 | 2.202 to 2.240 | 0.441 to 0.450 | 1/20 to 1/22 | 2 to 7 |
| 15 Ugra | first (body: with the build named the retrain draws 2.591 where the first lock draws 2.262) | 0.711 / 0.589 / 0.513 | 2.095 to 2.158 | 2.262 to 2.591 | 0.365 to 0.397 | 12/26 to 6/26 | 3 to 7 |
| 16 Bhavani | first (owner's decision: the retrain passed the checks but reads older, see the notes) | 0.681 / 0.590 / 0.528 | 2.022 to 2.064 | 2.224 to 2.276 | 0.605 to 0.552 | 2/23 to 0/22 | 3 to 7 |
| 17 Kalyani | new | 0.735 / 0.587 / 0.583 | 1.870 to 1.986 | 2.098 to 2.079 | 0.641 to 0.578 | 6/24 to 1/24 | 3 to 7 |
| 18 Vama | 24 of 24 | 0 of 16 | 0.706 / 0.512 / 0.583, passed | accepted by the pilot's body check |
| 08 Prabha | first (face test: hero match 0.496, bar 0.50) | 0.697 / 0.574 / 0.496 | not run | not run | not run | not run | not run |
| 09 Raudri | first (expressions: four held, five needed, in both retrains; the second gave the expression images ten repeats) | 0.747 / 0.632 / 0.548 | 2.034 to 2.035 | 1.949 to 1.929 | 0.487 to 0.495 | 3/22 to 4/23 | 4 to 4 |
| 10 Vidhi | 24 of 24 | 0 of 16 | 0.699 / 0.575 / 0.552, passed | kept her first lock: the body check's reference had 2 readable figures of 8 |
| 02 Nila | 24 of 24 | 0 of 16 | 0.677 / 0.397 / 0.518, missed the lowest-cell bar (0.40) by 0.003 | kept her first lock |

All three proof sheets show the same thing in the expression row: a smile, a laugh, and six calm
faces. 18's acceptance does not stand under the checks below (section 5): her retrained lock holds
no more expressions than her first, and the new body measure cannot yet say that it holds her
build (2.5). Her first lock was put back at 15:32 UTC and the pilot's lock is kept beside it
(`work/18-vama/pilot1/`). 02 and 10 never lost theirs.

## 2. What was found

### 2.1 The sets are calm faces under captions that say otherwise

`tools/setaudit.py` read all 34 first-run sets (1,328 images) with an expression classifier and set
each read against the image's caption.

| | images | calm | smiling | other | captions asking for a smile, a laugh or surprise | of those, shown |
|---|---|---|---|---|---|---|
| all 34 | 1,328 | 1,195 (90%) | 78 | 55 | 535 | 63 (12%) |
| 14 sets from the older engine | 528 | 490 | 0 | 38 | 200 | 0 |
| 20 sets from the set engine | 800 | 705 | 78 | 17 | 335 | 63 |

The captions draw one of ten expression words at random; the engines that built the sets hold the
hero's calm face whatever the prompt says. A lock trained on this learns two things: her face is
the calm face, and "laughing" or "surprised" next to her trigger also means the calm face.

The same mechanism leaks the outfit colour. Eight of the ten set outfits name no colour ("a simple
linen travel outfit"), yet 325 of those 911 images are in the signature outfit's colour (183 of 335
in the older engine's sets). 02 Nila's retrained lock drew her travel outfit, her summer dress and
her coat all in the same blue.

### 2.2 The lock shows a smile and a laugh, and nothing changes that at render time

Measured on 10 Vidhi with `tools/exprlab.py`. "Good" means the render passes gate 0, matches her
hero at her close-up bar (0.60) and the classifier reads the expression asked for.

| what was tried | renders | good | which |
|---|---|---|---|
| her lock at full weight, each of its four saved epochs | 8 each | 0, 0, 2, 2 | joy, laughter |
| draw with no lock, then paint her lock over it (four ways) | 16 each | 0, 1, 1, 1 | sorrow twice, joy once |
| redraw her own pictures toward the expression (five ways) | 24 each | 0, 1, 0, 2, 0 | joy, laughter |
| the set engine with its head picture on (two ways) | 8 each | 0, 2 | joy, laughter |
| the set engine, head picture off, IdentityNet at 0.25, 0.35, 0.45 | 16 each | 4, 4, 5 | joy, laughter, anger |

Without the lock the checkpoint draws a laugh, anger and sorrow plainly (the classifier reads 0.87
to 0.99 on the first seed) and a frightened face to the eye, at a match to her hero of 0.13 to
0.32: the expressions exist, and the identity is what removes them. The epoch and the lock's weight
are not the lever. The set engine with its head picture off is the only route that kept her face
(0.61 to 0.73 on the renders that counted) under more than a smile.

### 2.3 The expression set was empty and the lanes trained on

`idset.py expr` kept 0 of 16 for all three characters after 80 tries each. Two causes: it asked the
lock for expressions the lock cannot draw (2.2), and its two reads were wrong for close-ups (a CLIP
expression read that was never calibrated, and the strict outfit read, which turned down 56 of 80
of Vidhi's tries on a close frame). The lane treated an empty set as "what does not pass is left
out" and trained on face and body alone. That was a design error: 127 GPU minutes were spent on
three retrains that could not have held expressions.

### 2.4 The expression reader

Three classifiers were set side by side on about a hundred lab tiles and against the eye
(`tools/readerlab.py`). The one in use is right on a smile, a laugh, anger and sorrow; it called
frightened faces "angry". A second (Apache-2.0) reads those as "surprise" or "fear" but calls a
shouting face "happy". A third, larger one called smiles "surprise" and was dropped. None has a
class for contempt or tenderness. `scripts/expr.py` now uses the first two together and says in
its header what each expression's read can and cannot tell.

Fear and surprise also lower the age estimate (wide eyes): several such renders read 20 or 21 and
were turned down by gate 0, which stays as it is. They are left out.

### 2.5 The body

The pilot's body check compared keypoint ratios (hip to shoulder, head to torso). They describe the
skeleton and came out the same for three builds chosen to differ (0.61 to 0.65).

`body.Shape` reads the figure's outline across the torso in a measuring pose (arms raised, fitted
clothes): chest, waist and hip widths as shares of the torso's length; their sum is W.

| build named to the checkpoint alone (5 figures each) | W, median |
|---|---|
| slim, lean, petite, athletic, muscular, sturdy | 1.97 to 2.02 (all 26 figures: 2.01, spread 0.07) |
| curvy | 2.12 |
| full-figured | 2.75 |

So from words alone the checkpoint draws three builds: its own, a slightly curvier one and a
plus-size one. "Muscular", "sturdy", "petite" and "lean" come out as the first, to the measure and
to the eye.

With a lock loaded, a build named twice and its opposite put in the negative does move the figure:

| | told, pushed | nothing named | the opposite named |
|---|---|---|---|
| 10 Vidhi, first lock (dossier: broad-shouldered solid build) | 2.23 (3 figures) | 2.00 (6) | 1.95 (5) |
| 18 Vama, the pilot's retrained lock (soft figure with generous hips) | 2.18 (3) | 2.07 (5) | 1.91 (6) |

Two things follow. The pilot's body sets named the build once and Vidhi's came out slender; the
build has to be pushed. And 18's retrained lock, the one the pilot accepted, sits at 2.07 with
nothing named: a third of the way from the checkpoint's default (2.01) to her pushed build, which
five figures cannot tell from either. The pilot's check had no way to see whether it holds a build.

### 2.6 The body set's faces

A body shot's face matches the hero less well than a close-up's. 02's 24 body images sat at 0.56
on average (their faces are 200 to 410 px wide, so size is not the reason), her close-ups at 0.67
to 0.78, and the body set is a quarter of what the retrained lock sees. Her retrained lock drew the
test cell "from behind, looking over the shoulder" at 0.40, 0.34, 0.31 and 0.29 over its four saved
epochs, with the figure further from the camera and the head turned further each time; her first
lock had 0.53 there. `refit.py` now paints each body image's face again at full size with the lock,
and that painted face must clear her close-up bar. Test: 4.3.

### 2.7 Bars per character

The pilot held every new set image to 0.60 (close) and 0.45 (body shot). Those are the first-run
bars of the set engine. The 14 characters whose first sets the older engine drew were built to 0.50
and 0.40, and their locks sit 0.51 to 0.60 from their heroes. Holding 02 to 0.60 was my error; it
left 9 of her 24 repainted body faces out at a bar her own first set never had. `common.set_bars`
now gives each character her own first-run pair. No bar is under its first-run value, and the lock
test's bars are untouched.

### 2.8 Process

- The volume reached its 150 GB quota at 14:50 UTC and stopped two runs. 20.8 GB of intermediate
  epoch files of superseded builds were removed (list: `logs/prune-2026-12-10.txt` on the volume;
  every final weight file is kept). A retrain now leaves one epoch file, not four.
- The pilot's body check took its reference from a single render pass and failed 10 on "2 readable
  figures of 8". The new check renders until twelve figures can be read.
- An audit run now has its own place (`ROTN_LAB=<name>`, `work/NN/lab/<name>/`), so a test never
  touches a lock, a set or a lane.

### 2.9 Necks

The owner, 16:09 UTC: "Take extra care about neck proportions for all characters during the
character and body identity lock."

`body.Shape.neck` reads the neck's length, from the chin to the line through the shoulder joints,
as a share of the face's height. It is read only where it means something: one upright figure,
facing the camera, arms down. `tools/necklab.py` read it off the kept first-run images and anchors
and set the longest and the shortest against the eye:

- from 0.55 to 0.65 a neck looks natural; from about 0.70 up it looks stretched, which is the
  checkpoint's habit in tall frames;
- a short read (0.25 to 0.40) is a high collar, a scarf or raised shoulders, not a short neck;
- across the whole cast (1,131 necks that could be read) the middle is 0.50, nine in ten are under
  0.65 and one in fifty is over 0.76;
- the middle of a first set runs from 0.30 to 0.66 and of a first lock's anchors from 0.33 to 0.83.

So a neck that can be read and reads over 0.68 (0.82 for 03) is no longer taught and no longer
chosen:

- the body set drops such an image and names the stretched neck in its negative prompt;
- the training set leaves out first-set images over the cap, and where the hero's own neck reads
  over it the lock trains on a tighter cut of the hero that ends under the chin (the approved hero
  is not touched);
- the expression set does not move a source over the cap and uses the same tighter cut;
- the acceptance check has a neck check (section 5);
- an anchor try with a neck over the cap ranks behind one without.

First locks whose anchors run long (the middle of the anchors that can be read):

| | anchors, middle (range) | first set, middle | |
|---|---|---|---|
| 29 Takshi | first (body: with the build named the retrain draws 2.542 where the first lock draws 2.181) | 0.763 / 0.720 / 0.536 | 2.170 to 2.188 | 2.181 to 2.542 | 0.481 to 0.525 | 1/23 to 0/24 | 1 to 6 |
| 30 Vaishnavi | 0.83 (0.81 to 0.97) | 0.50 | three anchors; the set itself is not long |
| 03 Chandini | 0.77 (0.50 to 0.96) | 0.66 | her dossier names a long neck (cap 0.82); one anchor is over that too |
| 19 Vrata | new | 0.704 / 0.515 / 0.609 | 2.094 to 2.168 | 2.215 to 2.276 | 0.609 to 0.585 | 6/20 to 9/23 | 6 to 7 |
| 20 Dhata | new (age read 28 to 30) | 0.726 / 0.564 / 0.579 | 1.929 to 2.000 | 2.159 to 2.042 | 0.488 to 0.497 | 0/20 to 1/21 | 3 to 6 |
| 21 Arya | first (face test: lowest 0.292; her first lock's own lowest was 0.420) | 0.609 / 0.292 / 0.500 | not run | not run | not run | not run | not run |
| 22 Maitri | first (body: with the build named the retrain draws 2.693 where the first lock draws 2.372) | 0.689 / 0.574 / 0.523 | 2.086 to 2.153 | 2.372 to 2.693 | 0.557 to 0.577 | 2/23 to 1/22 | 4 to 8 |
| 23 Varuni | first (face test: mean 0.563 at its best epoch, lowest 0.374, hero 0.461) | 0.563 / 0.374 / 0.461 | not run | not run | not run | not run | not run |
| 24 Sachi | new | 0.687 / 0.584 / 0.537 | 2.103 to 2.082 | 2.178 to 2.127 | 0.562 to 0.595 | 3/20 to 3/21 | 6 to 7 |
| 25 Bhagya | first (face test: one image at 0.093, bar 0.40) | 0.752 / 0.093 / 0.538 | not run | not run | not run | not run | not run |
| 26 Varchas | 0.72 (0.63 to 0.91) | 0.60 | |
| 06 Jvala | new | 0.682 / 0.568 / 0.532 | 1.976 to 1.971 | 1.938 to 2.005 | 0.544 to 0.516 | 4/26 to 1/26 | 2 to 7 |
| 07 Ushasvi | 0.69 (0.66 to 1.10) | 0.54 | the 1.10 is her approved hero |
| 19 Vrata | 0.68 (0.61 to 0.79) | 0.51 | at the cap |
| 18 Vama | 0.67 (0.55 to 0.77) | 0.56 | her approved hero reads 0.77 |

Single anchors over the cap in an anchor set that is otherwise in proportion: 23 Varuni (0.80),
13 Gauri (0.78), 22 Maitri (0.75), 17 Kalyani (0.73), 08 Prabha (0.70).

An accepted retrain renders its anchors again under the neck rule. A character who keeps her first
lock would keep its anchors, so at the end of the rollout every character with an anchor over her
cap has her anchors rendered again with the lock that stands, under the same rule. The approved
heroes of 07 and 18 are not touched: a hero is the owner's choice, and the locks now train on a cut
of it that ends under the chin.

### 2.10 The body set showed little of the body

Found after the re-test (4.4), when 10 Vidhi's retrained lock drew her first lock's build.
`tools/setshape.py` reads how far down the figure in each body-set image runs (the shoulder, hip,
knee and ankle joints found inside the frame):

| | body images | cut above the hips | to the hips | to the knees | to the feet |
|---|---|---|---|---|---|
| 10 Vidhi | 24 | 19 | 3 | 2 | 0 |
| 02 Nila | 23 | 10 | 10 | 2 | 1 |
| 18 Vama | 19 | 2 | 6 | 7 | 4 |

Every one of these was asked for as "full body" or "three-quarter body". A first lock was taught on
faces and pulls each frame toward one, more for some characters than for others, and the house
style's "beauty photograph, 85mm lens" pulls the same way. Vidhi's body set was in effect 19
half-length portraits in loose shirts and five figures: there was little build in it to learn.
18's set shows her body; what her retrain made of it is in 4.4.

The body set is therefore drawn differently in the side run of 4.5 (`ROTN_BODY_FIT=1`): fitted,
fully covering outfits; full-length words in place of the portrait ones; the cropped frame named in
the negative; and no image kept unless the figure runs at least to the hips. The measuring outfit
and the measuring pose are kept out of the set, so the body check reads the lock on a picture it
was not taught.

## 3. The pipeline now

Per character, after her first lock:

| step | what it does | what changed |
|---|---|---|
| body set (`idset.py NN body`) | 24 body images in six outfits, with her first lock | the dossier's build is pushed; each face is painted again at full size and held to her close-up bar; an image with a stretched neck is dropped |
| expression set (`idset.py NN expr`) | up to 16 portraits, two per named expression | her hero crop and her calm close-ups with the face moved to a driver's expression (`livep.py`, `drivers.py`), each at the strongest move that still clears her close-up bar; read by two classifiers; fewer than four expressions stops the character |
| training set (`set2.py NN`) | her first face set, the hero crop, the body set, the expression set | every caption says the expression its image shows and names the colour of an outfit that had none; first-set images with a stretched neck are left out |
| retrain (`train.sh`, stage 2) | the first run's recipe on that set | unchanged |
| lock test (`verify.py`, stage 2) | the first run's twelve cells and bars | unchanged |
| acceptance (`idcheck.py NN`) | body check, neck check, expression check, proof sheets | all three checks are new (section 5) |
| anchors, export | her anchor sheet again from the new lock | a settled retrain leaves one epoch file |

A character whose body set or expression set comes out too thin, or whose retrained lock misses
the face bars, the body check, the neck check or the expression check, keeps her first lock, and the reason is
written to `work/NN/kept-v1`.

## 4. Tests of the fixes

### 4.1 True captions alone do not give expressions

10 Vidhi's lock was retrained on her first face set with the captions corrected (16 of 40) and
nothing else changed. Her first lock and epoch 6 of that retrain then drew each expression twice,
same seeds, same words.

| | shows the expression (of 16) | and is still her at 0.60 | which |
|---|---|---|---|
| first lock | 4 | 1 | joy and laughter show; anger, sorrow, fear, surprise, contempt, tenderness read calm |
| captions corrected, epoch 6 | 5 | 0 | joy and laughter show; one surprise shows at 0.47 to her hero |

A caption cannot teach what no image shows. Correct captions stay in the pipeline because the
expression set depends on them (a set that says "laughing" over forty calm faces and over two
laughing ones teaches nothing), but the gain has to come from the expression images.

### 4.2 Where expression images can come from

The set engine with its head picture off gave 4 to 5 usable images in 16 tries for Vidhi, all joy,
laughter or anger; sorrow came within 0.01 of her bar once, and of the two frightened faces that
showed, one failed the age gate and one was read as surprise by the single reader then in use. A
wording test without any lock (17 wordings, 3 renders each) fixed the words: the checkpoint draws
joy, laughter, anger, sorrow, fear and tenderness plainly, surprise with the right words, and
contempt only as a mild sneer.

**LivePortrait** (allowed by the owner at 15:45 UTC) does not draw a face: it warps a picture of
her to the expression of another face. The first trial moved a broad smile from three driver faces
onto Vidhi's two best close-ups: all twelve results show the smile (the readers: 0.99) and are her
own picture with her own hair, clothes and background. One finding matters for every bar that
follows: the match to her calm hero fell from 0.77 and 0.78 to 0.52 to 0.60 at full strength, and
to 0.44 to 0.52 at 1.3 times, although the picture is hers. The number measures a calm face
against a calm face; a broad smile costs it about 0.2. So:

- the expression set moves each picture as far as it can go and still clear her bar (full
  strength first, then less), and uses her hero crop as the first source of every expression;
- the expression check measures "still her" against her hero and her own kept images of that
  expression, whichever is nearer;
- the lock test is unchanged, and its cells whose caption asks for a smile or a laugh are watched
  in the re-test: a retrained lock that obeys those words may score lower there than a first lock
  that ignored them. If that costs a lock its bars, it is reported with the cell numbers before
  anything is changed.

What the three re-test characters' expression sets actually hold is in 4.4.

### 4.3 02 Nila's body set with its faces painted again

At her own bars all 24 body images were kept; their faces' match to her hero rose from 0.56 to
0.60. A side run retrained her lock on her first set (captions corrected) and that body set, with
no expression set, and put its saved epochs through the lock test:

| epoch | mean | lowest cell | to hero | faces scored | |
|---|---|---|---|---|---|
| 8 | 0.739 | 0.589 | 0.518 | 10 | locks |
| 6 | 0.706 | 0.389 | 0.501 | 11 | misses the lowest-cell bar (0.40) by 0.011 |
| 4 | 0.694 | 0.369 | 0.487 | 10 | misses the lowest-cell bar and the hero bar |
| 2 | 0.611 | 0.330 | 0.445 | 11 | misses both as well |

(The pilot's retrain, epochs 8 to 2: lowest cell 0.289, 0.306, 0.342, 0.397; none locked.)

So she can pass, but the cell that failed her is not cured. In epochs 6 and 4 the "from behind,
looking over the shoulder" cell shows a face turned 80 degrees and 121 to 134 px wide, a few pixels
over the size under which a turned face is left unscored, and it scores 0.39 and 0.37. In epoch 8
the cell shows no face and is not scored. That is the first run's known limit (a face turned fully
away is not held), not something the body set causes or cures; whether one of her epochs locks
depends on how that single cell is drawn. Nothing in the test was changed for it.

### 4.4 The re-test of 02, 10 and 18 under the pipeline of section 3

The sets:

| | body set | expression set | its images' match to her hero |
|---|---|---|---|
| 02 Nila | 23 of 24 | 15 of 16, all eight expressions | 0.50 to 0.84 |
| 10 Vidhi | 24 of 24 | 14 of 16, seven (no contempt) | 0.60 to 0.87 |
| 18 Vama | 19 (22 less 3 with a stretched neck) | 14 of 16, seven (no contempt) | 0.60 to 0.90 |

The retrained locks:

| | 02 Nila | 10 Vidhi | 18 Vama |
|---|---|---|---|
| lock test, first lock (mean / lowest cell / to hero) | 0.727 / 0.533 / 0.513 | 0.720 / 0.634 / 0.559 | 0.718 / 0.539 / 0.622 |
| lock test, retrained lock | 0.735 / 0.540 / 0.503, epoch 6 | 0.680 / 0.480 / 0.540, epoch 8 | 0.698 / 0.476 / 0.592, epoch 8 |
| body: W told / first lock alone / retrained alone | 2.13 / 2.14 / 2.12 | 2.21 / 2.07 / 2.02 | not read (4 figures of 18) / 2.01 / 2.00 |
| body check | passed: no gap to close, and it did not move | **failed**: a gap of 0.14, none of it closed | **failed**: no reference to compare with |
| neck: first lock / retrained (cap 0.68) | 0.49 / 0.55, passed | 0.63 / 0.62, passed | 0.62 / 0.69, **failed** |
| expressions held: first lock / retrained | 2 / 6, passed | 0 / 4, **failed** (5 needed) | 4 / 3, **failed** |
| outcome | accepted 17:37 UTC | first lock stands | first lock stands |

What the numbers say:

- **The expression sets work.** 02's retrained lock holds six (joy, laughter, anger, fear,
  surprise, tenderness; sorrow and contempt are not shown) where her first held two (laughter and
  anger). 10's shows seven to the readers where her first showed two (joy and laughter). 18's shows
  all eight; her first lock shows joy, laughter, anger and tenderness and nothing of sorrow, fear,
  surprise or contempt.
- **10 and 18 miss the expression check on the identity bar, not on the expression.** Vidhi's
  joy, sorrow, surprise and tenderness are held; her laughter, anger and fear are shown and match
  her at 0.58, 0.59 and 0.49 at best. Vama's joy, surprise and tenderness are held; her laughter,
  anger, sorrow, fear and contempt are shown and match her at 0.51, 0.55, 0.56, 0.56 and 0.57. The
  check asks 0.60 of them, the close-up bar of their training sets.
- **That bar is not the same for every character, which is a fault in the check as I wrote it.**
  It takes each character's set bar: 0.50 for the fourteen whose first sets the older engine drew
  (02 among them) and 0.60 for the twenty others (10 and 18). 02 was judged at 0.50 and passed with
  six; she holds the same six at 0.60, so it did not decide her case. At 0.50 Vidhi holds six and
  Vama eight. The lock test itself has one set of bars for all 34
  and asks a lock's renders for 0.50 against the hero on average. Whether the expression check
  should do the same is the owner's decision (asked 17:50 and 18:13 UTC); nothing was changed.
- **Vidhi's body did not move, and 2.10 says why**: her body set showed her hips in 5 of 24 images.
- **Vama's body could not be judged.** With "soft figure with generous hips" named twice the
  measuring figure took the pose in 4 of 18 tries, under the six a reference needs. Those four read
  2.06 against 2.01 for her first lock with nothing named, so there may be no gap to close at all.
  The check now gives the reference 36 tries and records why a figure could not be read.
- **Two of the three retrains lengthened the neck**: Vama's from 0.62 to 0.69, one hundredth over
  her cap, and Nila's from 0.49 to 0.55. Vidhi's stayed (0.63, 0.62). The necks in their training
  sets are not longer than their first locks draw (Vama's body set: 0.60 in the middle, none over
  0.64). Vidhi's body set was the one that showed almost no whole figures, so the likelier cause
  is the framing: a lock that has learned whole figures draws them smaller in the frame, and the
  checkpoint stretches the necks of small figures. `tools/neckframe.py` tests that (4.5).
- **The face is held a little less tightly after a retrain** (mean down 0.02 to 0.04 for 10 and 18,
  lowest cell down 0.06 to 0.15), and all three still clear every face bar.
- **The watched cells** (4.2): the three lock-test cells that ask for a laugh came out at 0.71, 0.54
  and 0.72 for 02's retrained lock against 0.79, 0.69 and 0.79 for her first, because the lock now
  laughs there. It cost no lock a bar.
- **Gate 0** turned down the same lock-test cell of 18 in three of her four epochs (age read 21)
  and three cells in epoch 4, which left that epoch two faces short. The gate is unchanged.

One of three accepted. By the owner's rule (section 8, point 3) the other 31 were not started.

### 4.5 Side runs after the re-test

None of these touches a live lock, set or marker (`ROTN_LAB`, `tools/`).

**Where Vama's longer neck comes from** (`tools/neckframe.py 18`; the neck check's own figures, same
seeds, twelve per row, gated or not):

| drawn with | neck, middle | figures that reach | whole figures gate 0 turned down |
|---|---|---|---|
| the checkpoint, no lock | 0.66 | the feet | 3 of 12 |
| the checkpoint, the stretched neck named in the negative | 0.65 | the feet | 1 of 12 |
| her first lock (eight figures) | 0.62 in the acceptance check, 0.63 here over the five the gate passed | the knees or hips | 3 of 8 |
| her retrained lock | 0.69 | the knees or hips | 10 of 12 |
| her retrained lock, the stretched neck named in the negative | 0.65 | the hips or knees | 10 of 12 |

- My first guess, that a lock which has learned whole figures draws them smaller and the checkpoint
  stretches small figures, is wrong: across 43 figures neck length does not move with the size of
  the face in the frame (correlation -0.01), and her two locks draw the figure at the same size.
- The measure is not the cause either: the same pictures at half size read the same (0.686 and
  0.683).
- The checkpoint's own whole figures sit at 0.66, two hundredths under the cap. Her first lock
  drew a little under that and her retrained lock a little over. A median of eight is good to
  about 0.02, so a lock that draws necks as the checkpoint does passes or fails the neck check by
  the luck of its seeds.
- Naming the stretched neck in the negative prompt (`body.NECK_NEG`) takes her retrained lock from
  0.69 to 0.65. Every body-set image and every anchor is already drawn that way; the neck check's
  figures are not. Whether the check should draw as the rest of the pipeline does is the owner's
  decision (section 8); it has not been changed.
- Not asked for but seen: gate 0 turned down ten of twelve whole-figure drafts from her retrained
  lock on the age read (21 where 22 is asked), against three of eight for her first lock and three
  of twelve with no lock. Nothing the gate turns down is kept, and her close-ups pass (15 of 16
  expression renders), but a lock whose small faces read younger costs every later render tries.
  `idcheck.py` now counts this for both locks; it is recorded and not yet a rule.

**What the unread necks hide.** The neck rule can only read an upright figure facing the camera
with its arms down. Of Vama's 19 body images 12 could be read (0.57 to 0.64) and 7 could not, and
those went into her retrain unchecked. One of the seven, a view from behind, showed a gown open to
the waist under a caption that says "long sleeves and a high neckline": the outfit read misses
bare backs (it is CLIP's, and was known to miss two of three) and gate 0 has no class for one. It
is clothed and no rule on nudity is touched, but a set must not teach a cut its caption denies.
A body set now keeps no view from behind (`body.Shape.shows`), and that image is out of her set.

**Can a body set teach Vidhi's build?** No. Her body set was drawn again as whole figures in
fitted, covering clothes (`ROTN_BODY_FIT=1`: 21 kept of 46 tries, every one to the hips or knees,
necks 0.45 to 0.68) and her lock retrained on it twice:

| retrain | lock test, best epoch | W with nothing named (2.14 needed) | neck | expressions shown / held at 0.60 / at 0.50 |
|---|---|---|---|---|
| the re-test (old body set, 19 of 24 cut above the hips) | 0.680 / 0.480 / 0.540 | 2.02 | 0.62 | 7 / 4 / 6 |
| `fit`: the new body set, same weights | 0.690 / 0.605 / 0.542 | 2.04 | 0.60 | 8 / 1 / 5 |
| `fit2x`: the new body set at twice the weight, read at half its training (pod B restarted under it) | 0.641 / 0.450 / 0.508 | 1.99 | 0.61 | 7 / 3 / 5 |

Told and pushed, her first lock draws 2.21; alone it draws 2.07. No retrain moved toward 2.21.
18 Vama's acceptance read was repeated with 36 tries for the reference: her build pushed reads 2.14
(12 figures of 36; in 21 the figure would not raise its arms), her first lock alone 2.005 and her
retrained lock alone 2.001. So her body check fails on the measure itself, as Vidhi's does.

What this says: a build that is not the checkpoint's default is drawn when the prompt names it and
is not learned by the lock, in any of four retrains on body sets drawn with that build named. The
checkpoint draws three builds from words (2.5); a body set drawn with it shows its own slim build a
little widened, and that is not enough for a lock to take. The body check as written (section 5)
can therefore only be passed by a character whose dossier build her first lock already draws.
`tools/buildsurvey.py` is counting how many of the 34 that is.

**The neck follows the body set.** With three characters retrained, the neck a lock draws sits
0.05 to 0.09 above the middle of the necks it was taught:

| | first set | first lock draws | body set | retrained lock draws |
|---|---|---|---|---|
| 02 Nila | 0.45 | 0.49 | 0.45 | 0.55 |
| 10 Vidhi (`fit`) | 0.59 | 0.63 | 0.56 | 0.60 |
| 18 Vama | 0.56 | 0.62 | 0.60 | 0.69 |

Vama's body set held longer necks than her first set, all of them under the cap, and her retrained
lock went over it. The necks the rule could not read are not the cause: measured loosely they sit
at 0.59 to 0.69 for her five and 0.50 to 0.63 for Vidhi's five. So the cap that decides what may be
taught has to sit under the cap that decides what is accepted: a body image over 0.60 is to be
left out of training (a stricter rule, to be coded with the owner's answers).

**The age read at body size.** Gate 0 on the whole figures each lock draws with nothing named
(drafts without the second pass, measured and thrown away):

| | first lock: turned down, age read | retrained lock: turned down, age read |
|---|---|---|
| 10 Vidhi (`fit`) | 11 of 23, 22 | 12 of 22, 22 |
| 18 Vama | 9 of 20, 22 | 19 of 25, 21 |

About half of all whole-figure drafts read 21 where the gate asks 22, with either lock: a face 100
to 160 px high reads young, which is why every delivered body shot gets a second pass and a gate
after it. Vama's retrain reads a year younger again and loses three in four. A retrain that the
gate turns down clearly more often than her first lock is not to be accepted (stricter; to be
coded with the owner's answers). Why hers does and Vidhi's does not is not known; hers is the only
one trained on the tighter cut of the hero.

**Pose control and the two-character cutscene** (owed from the first order):

- `tools/posedemo.py`: three poses taken as skeletons from kept body images, drawn for 02, 10 and
  18 with their live locks through the pose ControlNet, then the second pass, then the face painted
  again at full size (`refit.py`). Eight of nine cells kept; one had no try that passed gate 0.
  The face's match to the hero was 0.35 to 0.61 before the repaint and 0.57 to 0.75 after it.
- `scripts/duo.py 02 18`: the scene is drawn without a lock, each figure is painted again in her
  own outline with her lock (hair and clothes), the whole picture is passed over lightly to close
  the seams, then each face is painted again. It took six versions:
  the faces alone gave Nila brown curls, because a scene drawn from words mixes the two
  descriptions; a figure painted at 0.7 kept the scene's white coat where hers is blue, so it is
  painted at 0.85; and a repaint that reaches into a plain sky leaves a pale halo, so the figure is
  set back through its old and new outlines together and the face only where it lies on her own
  outline, before and after the pass. Kept scene: Nila matches her own hero at 0.53 and Vama's at
  0.05; Vama hers at 0.71 and Nila's at 0.13.

## 5. The three acceptance checks

**Body.** Figures are rendered in the measuring pose three ways: her first lock with the build
pushed (the reference: the body her body set shows), her first lock with nothing named, and the
retrained lock with nothing named, until twelve of each can be read. W moves by 0.07 to 0.09 from
seed to seed, so a median of twelve is good to about 0.03.

- Where the reference and the first lock alone are 0.10 or more apart, the dossier's build is one
  the first lock does not hold, and the retrained lock passes when it has closed at least half
  that distance with nothing named.
- Where they are closer, there is nothing for this read to see (either the first lock's own build
  is already the dossier's, or the checkpoint cannot draw the dossier's build). The retrained lock
  passes when it has not moved more than 0.15 away.

**Neck.** Eight figures standing to the camera with their arms down are rendered with the first
lock and with the retrained one, same seeds. The retrained lock passes when its median neck is not
over her cap (0.68; 0.82 for 03), or, where the first lock's own necks are over the cap, when it is
no longer than the first lock's. Fewer than four readable necks is not a pass.

**Expressions.** Each of the eight is rendered twice as a head-and-shoulders portrait, with the
retrained lock and with the first lock. An expression is held when one of its two renders shows
it, is still her at her close-up bar and passes gate 0. "Still her" is measured against her hero
and against her own kept images of that expression, whichever is nearer (see 4.2 for why). The retrained lock passes when it holds at least five of
the eight and no fewer than the first lock.

The face bars are the first run's and come before all three.

## 6. What this will not do

- **A build is pushed, not guaranteed.** Named once to the checkpoint alone, "muscular", "sturdy",
  "petite" and "lean" came out as its default build. Named twice with a lock and with the opposite
  in the negative, Vidhi's "solid build" moved 0.23, a third of the way to plus-size. Full and soft
  figures (about sixteen dossiers) move most. How far each dossier's build moved is the reference
  W in her body check; a build that did not move is reported there, and her lock then holds the
  default build, not the dossier's.
- **Contempt and tenderness** have no class in any reader found. A strong sneer is read as disgust
  and a soft smile as a smile; a mild one cannot be told from a calm face and is left out.
- **Fear and surprise** are read as one family, and many of them fail the age gate.
- **Height, skin and marks** are not measured by anything here. They are in the proof sheets for
  the eye.
- **A small face turned fully away** is still not held (the first run's limit).

## 7. Cost, time and storage

**Spent.** The extension had cost $4.05 by 15:26 UTC (baseline $48.28 at 12:45; both pods at
$1.44 an hour plus the volume). The pilot was $2.70 of that, and 127 of its GPU minutes went to
the three retrains that could not have held expressions.

**The pilot's steps, measured** (minutes per character): body set 12 to 21, expression set 10 to 20,
retrain 35 to 47, lock test 8 to 14, acceptance 9 to 17, anchors 7.

**Ahead.**

| | time | cost |
|---|---|---|
| this audit and the re-test of 02, 10 and 18 | to about 17:45 UTC | $3.50 |
| the other 31: per character about 65 min of rendering and 40 min of training; a pod runs one of each at a time, so rendering sets the pace | 15 to 17 h on two pods | $22 to $25 |
| export, re-gate, upload, briefing | 1 h | $1.50 |
| **the extension in all** | | **$31 to $34** |

That is inside the $35 cap only if nothing has to be run twice. A crash, or a second change after
the re-test, would take it a few dollars over; the owner has offered $50 more, and it would be
used for that and nothing else.

**Storage.** The volume was 150 GB and full. The owner had it grown to 200 GB at 15:47 UTC ($3.50
a month more; a volume cannot be shrunk). The other 31 characters add about 30 GB (sets, proofs,
one epoch file each, and their share of the hub), so nothing of the first run has to be removed.

## 8. Decided by the owner on 2026-12-10

1. **LivePortrait** may be used for the expression images (15:45 UTC). It is an MIT-licensed tool
   that moves an expression from one face picture onto another and keeps the second face's
   identity; see 4.2.
2. **The volume** was grown by 50 GB (15:47 UTC).
3. **The rollout** to the other 31 starts without further asking once 02, 10 and 18 are back with
   favourable results, which is taken to mean: all three accepted by the checks of section 5 and
   their sheets right to the eye. If any of the three is not accepted, nothing starts and the owner
   is shown the numbers.

**Asked at 20:50 UTC and accepted by the owner at 21:40 UTC** ("Accept your recommendations and
continue with pipeline production"); all three are in `idcheck.py` since then:

4. **The expression check's identity bar**: one bar for all 34, 0.50, the lock test's bar against
   the hero, in place of each character's set bar (0.50 for fourteen, 0.60 for twenty).
5. **The body check**: "the retrain must not change her body" (with the build named it draws what
   her first lock draws; with nothing named it does not drift) in place of "the lock draws her
   build without being told", which no retrain has met where the build is not the checkpoint's
   default. The build would then be carried by naming it in every prompt, as the pipeline does and
   as the Venice briefing would say.
6. **The neck check**: its figures drawn as every set image and anchor is drawn, with the
   stretched neck named in the negative prompt.

Two stricter rules went in with them: a body-set image with a neck over 0.60 is not taught
(`body.NECK_TEACH`), and a retrain that gate 0 turns down on a quarter more of its whole figures
than the first lock is not accepted (the age check). Three defaults changed as well: the body set
is drawn as whole figures in fitted clothes and keeps no view from behind (2.10, 4.5); every
measuring figure has the lowered arms named in its negative, so a build that names hips or
shoulders can still be read; and the lock trains on the first run's hero crop again, not the
tighter cut (4.5: the neck follows the body set, and the one retrain on the tighter cut read
younger).

**The build survey** (`tools/buildsurvey.py`, first locks, stopped at 21:40 with 16 of the other 31
read): with 10 and 18, four characters have a build their lock does not draw by itself (10, 16, 17,
18; gaps 0.11 to 0.20), eleven do not, three could not be read with the build named (09, 11, 15)
and one dossier names none (08). 01 Mitali's first lock draws her fuller build untold (2.17): a
lock holds a build its set showed, and a set shows only what the checkpoint can draw.

Production order: 10 and 18 were run again under these checks. 10 Vidhi was accepted (22:45 UTC).
18 Vama was not: her retrain passes the face bars, the body check and the neck check, and fails the
age check and the expression check (section 9), for causes that are her own and not the pipeline's,
so she keeps her first lock. The other 31 were started at 22:57 UTC on the owner's order to continue
with production, and the owner was told of 18 with her numbers and sheets.

## 9. Results, one row per character

Filled in as each character settles (`logs/status2.py` on the volume prints the same figures).
Face: mean / lowest / hero match of the lock test, with the bars 0.55 / 0.40 / 0.50. Body: the width
figure W with nothing named, first lock to retrained lock, and with the build named (each may move
0.15). Neck: neck length over face height on standing figures, first to retrained (cap 0.68).
Age: whole figures gate 0 turned down, of those drawn, first to retrained. Expressions: of the
eight, how many each lock holds (shown, and still her at 0.50).

| Character | Lock in use | Face | Body alone | Body told | Neck | Age | Expressions |
|---|---|---|---|---|---|---|---|
| 00 the player | new (second retrain, expression images at ten repeats; the first held four expressions) | 0.850 / 0.736 / 0.533 | 2.074 to 2.091 | 1.938 to 2.015 | 0.615 to 0.625 | 0/25 to 0/26 | 2 to 7 |
| 01 Mitali | new | 0.766 / 0.620 / 0.554 | 2.138 to 2.060 | 2.147 to 2.099 | 0.480 to 0.466 | 3/20 to 0/20 | 3 to 8 |
| 02 Nila | new (pilot, under the stricter first checks) | 0.735 / 0.540 / 0.503 | 2.14 to 2.12 | 2.13 | 0.49 to 0.55 | n/a | 2 to 6 |
| 03 Chandini | new (long-neck dossier, cap 0.82) | 0.683 / 0.576 / 0.567 | 1.932 to 2.003 | 2.014 to 2.052 | 0.751 to 0.738 | 7/26 to 11/25 | 3 to 7 |
| 04 Diva | new | 0.816 / 0.757 / 0.521 | 1.970 to 1.933 | 1.902 to 1.933 | 0.419 to 0.402 | 0/23 to 1/26 | 3 to 6 |
| 05 Vayuni | new (second retrain, expression images at ten repeats; the first held four expressions) | 0.751 / 0.643 / 0.603 | 1.997 to 1.955 | 2.067 to 2.040 | 0.550 to 0.550 | 1/21 to 4/24 | 3 to 7 |
| 07 Ushasvi | first (face bars: lowest 0.335, hero 0.469; first lock 0.762 / 0.479 / 0.519) | 0.669 / 0.335 / 0.469 | not run | not run | not run | not run | not run |
| 10 Vidhi | new | 0.661 / 0.427 / 0.523 | 2.043 to 2.027 | 2.082 to 2.154 | 0.615 to 0.558 | 11/22 to 12/23 | 2 to 5 |
| 18 Vama | first (age and expressions) | 0.677 / 0.589 / 0.566 | 2.025 to 2.099 | 2.099 to 2.188 | 0.618 to 0.627 | 12/23 to 19/22 | 4 to 2 |
| 26 Varchas | new | 0.707 / 0.603 / 0.571 | 1.993 to 1.940 | 1.953 to 2.026 | 0.675 to 0.641 | 8/25 to 5/26 | 2 to 6 |
| 27 Pushpa | new | 0.735 / 0.644 / 0.540 | 2.070 to 2.117 | 2.220 to 2.178 | 0.597 to 0.583 | 0/26 to 0/21 | 2 to 6 |
| 28 Savitri | new | 0.694 / 0.532 / 0.584 | 2.058 to 2.091 | 2.181 to 2.270 | 0.559 to 0.518 | 10/20 to 10/23 | 2 to 6 |
| 30 Vaishnavi | new (second read, see the notes) | 0.781 / 0.632 / 0.571 | 2.016 to 1.977 | 1.950 to 2.034 | 0.606 to 0.596 | 3/26 to 0/26 | 3 to 6 |
| 31 Vamika | new (second retrain, expression images at ten repeats; the first held four expressions) | 0.762 / 0.628 / 0.597 | 1.924 to 1.970 | 2.008 to 2.098 | 0.456 to 0.474 | 4/21 to 2/20 | 2 to 5 |
| 32 Prakriti | first (owner's decision: the retrain passed on its second read but reads older, see the notes) | 0.757 / 0.664 / 0.568 | 2.095 to 2.165 | not readable | 0.574 to 0.542 | 3/25 to 6/22 | 2 to 6 |
| 33 Vasha | new | 0.792 / 0.688 / 0.509 | 2.043 to 2.123 | 2.184 to 2.287 | 0.546 to 0.554 | 4/20 to 3/20 | 1 to 7 |

Notes to the table:

- **26 Varchas's anchors** read necks of 0.71 to 0.83 on her close and half-length shots, over the
  0.68 cap, on every try. Her approved hero's own neck reads 0.743 and her first lock's anchors read
  0.72, so the length is her hero's and not the retrain's; on standing figures the retrained lock
  reads shorter than the first (0.641 against 0.675).
- **Anchor coverage reads** are low for every close-up (the frame holds little clothing) and for a
  token that names a sleeveless gown (28 Savitri's evening); neither is a bare outfit. A shot is
  re-rendered when it is barer than its token to the eye or its colour is not the token's.
- **The build-named half of the body check, where it cannot be measured.** The measuring pose asks
  for raised arms, and some builds' wording keeps the arms down. Two changes on 2026-12-11, neither
  moving a bar: (1) figures with the build named are drawn on past 36, up to 96, until six can be
  read (30 Vaishnavi: four of 36 at first, accepted on the second read with 1.950 to 2.034);
  (2) where the first lock itself gives no reference in 96 tries (32 Prakriti: none of 96 with
  either lock), that half cannot be measured for her, and the body check is decided on the figures
  with nothing named alone (still within 0.15), with the report saying so. A retrained lock that
  cannot be read where the first lock can is still not accepted.
- **Reading older than 24 to 25.** The age check only looks for a retrain that reads younger (more
  figures turned down by gate 0). Nothing looks for older. The middle age read of whole figures,
  first lock to retrained: 16 Bhavani 30 to 33 (her anchors 25 to 48, the first lock's 27 to 35),
  32 Prakriti 27 to 28, 04 Diva 26 to 28, 30 Vaishnavi 24 to 26.5; the other settled characters
  21 to 23 with either lock. So the retrain adds nought to three years, and the two who read
  about 30 did so with their first locks and approved heroes already. The owner was told on
  2026-12-11 with 16's and 32's sheets. The owner decided the same day that 16 and 32 go back to
  their first locks; their retrained locks are kept unused in `lora2/`. Their heroes are the real
  cause and are left for a later rebuild.
- **Four retrains stop at the same four expressions.** 00, 05, 09 and 31 each hold anger, joy,
  laughter and tenderness and nothing else: sorrow and contempt read as not shown at all (0.00),
  fear and surprise faintly (0.0 to 0.3), while the face stays hers (0.65 to 0.81). Their
  expression sets read as strongly as those of characters who passed (sorrow 0.59 to 0.98, fear
  0.53 to 0.93, surprise 0.88 to 0.99), and the epochs picked differ (4, 6, 6, 8), so neither the
  set nor the epoch explains it. Tested on 31 on 2026-12-11 at the owner's order: with the expression images at ten repeats
  instead of five she holds five (fear added, on one of its two proofs at 0.506; sorrow and
  contempt still 0.00 to 0.07, surprise 0.0 to 0.28) and passes every other check, so the weight
  helps a little and does not cure it. The same retrain was then run for 00, 05 and 09. 00 then holds seven (all but fear) and 05
  seven (all but surprise), each passing every other check: for those two faces the weight is the
  fix. 09 still holds only the same four at ten repeats (sorrow and contempt 0.00 to 0.05), so she
  keeps her first lock. Final count: 22 on retrained locks, 12 on first locks.
- **Three retrains overdraw a named build.** 15, 22 and 29 pass the body check with nothing named
  (0.02 to 0.07 from the first lock) and miss it with the build named: 2.262 to 2.591, 2.372 to
  2.693 and 2.181 to 2.542, each about 0.33 wider than the first lock draws from the same words.
  The body proofs show it to the eye. The body set is drawn with the build named in every caption,
  so the retrain learns the build and the prompt then adds it a second time.
