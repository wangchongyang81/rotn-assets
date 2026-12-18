"""Upper-body crops of the player class portraits for the game's small portrait boxes.

The full-figure portraits (art/player-portraits/player-<class>-lock.webp, 683x1024, the source; not shipped) are drawn into boxes about
100x124 to 100x150 CSS pixels. A full standing figure leaves the face about 12 px tall there, so the game
uses a 3:4 crop from the head to the waist, at 384x512 (enough for a 3x screen), as player-<class>-bust.webp.
Crop boxes were set by eye on a 64 px grid, head centred with a little headroom.
Run: python3 tools/player_busts.py
"""
from pathlib import Path
from PIL import Image

REPO = Path(__file__).resolve().parent.parent
SRC = REPO / "art" / "player-portraits"
ROOT = REPO / "game" / "portraits"
# class: (left, top) of a 480x640 box in the 683x1024 source.
BOXES = {"sage": (92, 40), "warrior": (95, 10), "merchant": (94, 40), "rogue": (110, 0)}
OUT = (384, 512)

for cls, (x, y) in BOXES.items():
    src = Image.open(SRC / f"player-{cls}-lock.webp").convert("RGB")
    assert src.size == (683, 1024), (cls, src.size)
    bust = src.crop((x, y, x + 480, y + 640)).resize(OUT, Image.LANCZOS)
    out = ROOT / f"player-{cls}-bust.webp"
    bust.save(out, "WEBP", quality=82, method=6)
    print(out.name, out.stat().st_size)
