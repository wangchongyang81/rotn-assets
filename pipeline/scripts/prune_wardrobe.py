"""Drop training images whose outfit wording has since changed. Usage: prune_wardrobe.py <id> [--dry]

A set built before a wardrobe token fix still teaches the old cut: Vaishnavi's set (built with "open
at the back" and "a shawl over her shoulder") gave a lock whose anchors were backless and one-
shouldered even under the newer negatives. Each kept image records its wardrobe slot and text; an
image whose text no longer matches what the current tokens give for that slot is removed, with its
caption. The rest of the set stays, so the identity it carries is kept. The top-up mark is cleared,
so train.sh tops the set up again. Run it with the character's lock held, before training."""
import json, sys
from common import *

c = character(sys.argv[1]); dry = "--dry" in sys.argv
dj = cdir(c, "dataset") / "dataset.json"
j = json.loads(dj.read_text())
out = cdir(c, "dataset", f"10_{c['trigger']}")
keep, drop = [], []
# The player's signature slot is one of four class outfits, drawn per image: any of them is current.
now = lambda slot: ({cl["wardrobe"] for cl in c["classes"].values()} if c["kind"] == "player" and slot in ("signature", "evening")
                    else {wardrobe_text(c, slot)})
for m in j["items"]:
    (keep if m["wardrobe_text"] in now(m["wardrobe"]) else drop).append(m)
print(f"{c['id']}: {len(drop)} of {len(j['items'])} images have outdated wardrobe text")
for m in drop:
    print("  -", m["file"], "|", m["wardrobe_text"][:90])
if dry or not drop:
    sys.exit(0)
for m in drop:
    for ext in (".png", ".txt"):
        (out / f"{m['file']}{ext}").unlink(missing_ok=True)
j["items"] = keep; j["kept"] = len(keep); j.pop("topup", None)
j["pruned"] = j.get("pruned", 0) + len(drop)
dj.write_text(json.dumps(j, indent=1))
contact_sheet(sorted(out.glob("*.png")), cdir(c, "review") / "dataset-sheet.jpg")
log(c, f"dataset: pruned {len(drop)} images with outdated wardrobe text; {len(keep)} remain")
if len(keep) < 24:
    print(f"warning: only {len(keep)} images remain; consider rebuilding the set", file=sys.stderr)
