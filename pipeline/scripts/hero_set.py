"""Step 5a: put the approved hero's own face into the training set. Usage: hero_set.py <id>

Kept images only have to sit >= 0.50 from the hero (0.40 for distant shots), and the hero itself was
never trained on, so a set of lookalikes could average out to a different face: 02, 06, 27 and 31
trained stable locks (mean 0.74-0.80 to their sets) that scored only 0.35-0.42 against the hero. The
tight hero crop (anchors/hero-face.png, mostly face, little clothing) goes in its own folder with REPEATS
repeats, about 7% of an epoch, so the lock is pulled toward the approved face. No gate changes."""
import sys
from common import *

# 30 repeats (~7% of an epoch) lifted 06 from 0.422 to 0.459 and 15 from 0.462 to 0.487 against the hero,
# but 12 and 21 still missed at 0.46 from sets topped up to 0.56. 100 repeats is ~20% of an epoch.
REPEATS = int(os.environ.get("ROTN_HERO_REPEATS", "100"))
c = character(sys.argv[1])
src = cdir(c, "anchors") / "hero-face.png"
if not src.exists():     # a restored set skips the dataset step, which is what writes the crop
    hero_face(c, Face())
for old in cdir(c, "dataset").glob(f"*_{c['trigger']}"):    # an earlier hero folder with another repeat count
    if old.name != f"{REPEATS}_{c['trigger']}" and not old.name.startswith("10_"):
        for f in old.glob("*"): f.unlink()
        old.rmdir()
out = cdir(c, "dataset", f"{REPEATS}_{c['trigger']}")
for stale in out.glob("*"):
    stale.unlink()
Image.open(src).convert("RGB").save(out / f"{c['id']}-hero.png")
(out / f"{c['id']}-hero.txt").write_text(
    f"{c['trigger']}, close-up head and shoulders photograph of {live_subject(c)}, facing the camera, "
    f"calm expression, {LOOK_POS}, {c['heritage']} face")
log(c, f"hero set: hero-face.png x{REPEATS} added to the training set")
