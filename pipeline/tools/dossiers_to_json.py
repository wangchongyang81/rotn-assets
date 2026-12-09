"""Build config/characters.json from the art-bible dossiers (13a-d) and the realm atlas (12).

Run from rotn-assets: python3 pipeline/tools/dossiers_to_json.py
The JSON is what the pod scripts read; the markdown stays the source of truth.
"""
import json, re, pathlib

def chk(name, ok, bad):
    return {"name": name, "ok": [ok] if isinstance(ok, str) else ok, "bad": [bad] if isinstance(bad, str) else bad}

# Hero checks every companion must pass, read by CLIP on the head crop (pick.py, common.Checks).
# The identity lock needs the hair and a clean, calm face: a covered head, paint, clay, glasses or a
# grin in the hero is copied into every later image or breaks the face match.
GENERIC = [
    # The old pair ("hair uncovered" against "a hood or headscarf") passed turbans and headwraps with
    # hair showing (Jvala, Raudri, Pushpa, Mahati). Crowns and flowers are regalia, not covers.
    chk("head uncovered", ["a woman with her hair uncovered", "a woman with a bare shaved head",
                           "a woman wearing a crown, tiara or flowers in her hair"],
        ["a woman wearing a turban or cloth headwrap", "a woman wearing a headscarf or hijab", "a woman wearing a hood",
         "a woman wearing a hat, cap or bonnet", "a woman wearing a large feathered headdress"]),
    chk("clean face", "a woman with a clean bare face",
        ["a woman with paint or tribal markings on her face", "a woman with mud, clay or soot on her face",
         "a woman wearing glasses or goggles", "a woman wearing a mask or a veil over her face"]),
    # Vamika v1's hero grinned with open mouth; IP-Adapter carried it poorly (best ArcFace 0.48).
    chk("calm mouth", ["a woman with a calm expression and closed lips", "a woman with a gentle closed-mouth smile"],
        ["a woman laughing with her mouth wide open", "a woman with a wide toothy grin"]),
]
# Per-companion checks where the dossier's hair or skin is distinctive and SDXL drifts to the
# heritage's default (each one records a rejected hero).
DARK = ["a woman with black hair", "a woman with dark brown hair"]
HERO_CHECKS = {
    2: [chk("platinum bob", "a woman with a short platinum blonde bob haircut", ["a woman with long hair"] + DARK)],
    # Jvala v1: every candidate wore a silk headwrap ("raw silk wrap") over the undercut.
    6: [chk("red hair", "a woman with short bright red hair", DARK)],
    # Ushasvi v1: SDXL turned "petal pink" into copper-red on every candidate.
    7: [chk("pink hair", "a woman with pastel pink hair", ["a woman with red or auburn hair", "a woman with brown hair",
                                                           "a woman with blonde hair"])],
    # Raudri v1: "saffron quilt" became a saffron headwrap over the topknot.
    9: [chk("topknot", "a woman with her hair tied up in a topknot or bun",
            ["a woman with a shaved head or very short cropped hair", "a woman with long loose hair"])],
    10: [chk("white hair", "a young woman with platinum white hair",
             ["an elderly woman with white hair", "a woman with golden blonde hair"] + DARK)],
    # Mahati v1: a Tuareg headwrap over curls where the dossier has a shaved head.
    12: [chk("shaved head", "a woman with a shaved head",
             ["a woman with long hair", "a woman with curly hair", "a woman with braids or dreadlocks"])],
    14: [chk("green hair", "a woman with green hair", DARK)],
    18: [chk("teal hair", "a woman with teal blue hair", DARK)],
    # Varuni v1: dark curls where the dossier has seafoam-white hair.
    23: [chk("white hair", "a young woman with long white hair", ["an elderly woman with white hair"] + DARK)],
    # Varchas v1: "straight golden" hair came out dark brown on the hero.
    26: [chk("golden hair", "a woman with long golden blonde hair", DARK)],
    # Savitri v1 read pale and European against a red-brown Maya dossier.
    28: [chk("maya skin", "an Indigenous Maya woman with deep brown skin", "a light-skinned European woman"),
         chk("orange hair", "a woman with bright orange hair", DARK)],
    30: [chk("blue hair", "a woman with dark blue hair", DARK)],
}

ROOT = pathlib.Path(__file__).resolve().parents[2]
BIBLE = ROOT / "art-bible"

def field(block: str, name: str) -> str:
    m = re.search(r"\*\*" + re.escape(name) + r":\*\*(.*?)(?=\n- \*\*|\Z)", block, re.S)
    return " ".join(m.group(1).split()) if m else ""

def tokens(text: str):
    """Anchor tokens: + look, − negative, and optional prompt wording for the signature and evening
    wardrobe and the place (the dossier's Wardrobe and the atlas Land stay as designed; a lock prompt
    must not name a head covering or a face-worn item, so those are reworded here)."""
    def grab(mark):
        m = re.search(mark + r"\s*`([^`]*)`", text, re.S)
        return " ".join(m.group(1).split()) if m else ""
    return {"pos": grab(r"\+"), "neg": grab("−"), "signature": grab("signature"), "evening": grab("evening"),
            "place": grab("place")}

def holy(light: str) -> str:
    """The realm's own light. The Dark variant ("faces of the dead", "egg sacs", "private baths") is
    for corrupted-realm scenes and stays out of every lock prompt."""
    m = re.search(r"Holy — (.*?)\s*(?:Dark —|$)", light, re.S)
    return (m.group(1) if m else light).strip().rstrip(".")

atlas = {}
for blk in re.split(r"\n## ", (BIBLE / "12-realm-atlas.md").read_text())[1:]:
    m = re.match(r"(\d+) (\S+)", blk)
    if m:
        atlas[int(m.group(1))] = {"realm": m.group(2), "land": field(blk, "Land"), "light": field(blk, "Light")}

chars = []
for f in sorted(BIBLE.glob("13[abc]-*.md")):
    for blk in re.split(r"\n## ", f.read_text())[1:]:
        m = re.match(r"(\d+) (\S+) — ([^·]+)·", blk)
        if not m:
            continue
        n = int(m.group(1))
        snap = field(blk, "Snapshot")
        age = int(re.search(r"reads (\d+)", snap).group(1))
        tok = tokens(field(blk, "Anchor tokens"))
        her = re.search(r"`([^`]*)`", field(blk, "Heritage"))
        ward = field(blk, "Wardrobe")
        sig = re.search(r"Signature — (.*?)(?: Evening —|$)", ward)
        eve = re.search(r"Evening — (.*?)(?: Palette|$)", ward)
        chars.append({
            "id": f"{n:02d}", "name": m.group(2), "title": m.group(3).strip(), "kind": "companion",
            "age": age, "trigger": f"rotn{n:02d}", "heritage": her.group(1) if her else "", "pos": tok["pos"], "neg": tok["neg"],
            "signature": tok["signature"] or (sig.group(1).strip() if sig else ""),
            "evening": tok["evening"] or (eve.group(1).strip() if eve else ""),
            "land": tok["place"] or atlas.get(n, {}).get("land", ""), "light": holy(atlas.get(n, {}).get("light", "")),
            "portrait_slugs": [f"portraits/npc-{n}", f"portraits/npc-{n}-evening"],
            # Every hero shows the hair (Nila v4's hero wore a fur hood and the lock learned it).
            "pick_prefer": GENERIC + HERO_CHECKS.get(n, []),
        })

p = (BIBLE / "13d-player.md").read_text()
_pt = tokens(p[p.index("## Anchor tokens"):]); ppos, pneg = _pt["pos"], _pt["neg"]
pher = re.search(r"\*\*Heritage:\*\* `([^`]*)`", p).group(1)
classes = {}
for row in re.findall(r"^\| (sage|warrior|merchant|rogue) \| (.*?) \| (.*?) \| (.*?) \|$", p, re.M):
    classes[row[0]] = {"wardrobe": row[1], "props": row[2], "setting": row[3]}
chars.insert(0, {
    "id": "00", "name": "Player", "title": "the hero from Earth", "kind": "player", "age": 25,
    "trigger": "rotn00", "heritage": pher, "pos": ppos.replace("rotn00, ", ""), "neg": pneg,
    "signature": classes["sage"]["wardrobe"], "evening": "", "land": "", "light": "",
    "classes": classes, "portrait_slugs": [f"portraits/player-{c}" for c in classes],
    # Each pair must pass on its own (pick.py). No CLIP age pair: it failed 45/48 faces that plainly
    # read mid-twenties; gate 0 and the prompt hold age. Clean-shaven (owner, 2026-12-08).
    "pick_prefer": [["a man with short wavy hair swept back off his forehead",
                     "a man with long straight hair hanging past his shoulders"],
                    ["a clean-shaven man",
                     "a man with a beard"],
                    ["a clean-shaven man",
                     "a man with stubble"]],
})

out = ROOT / "pipeline" / "config" / "characters.json"
out.write_text(json.dumps(chars, indent=1, ensure_ascii=False) + "\n")
print(f"{len(chars)} characters -> {out.relative_to(ROOT)}")
for c in chars:
    assert c["pos"] and c["neg"] and c["heritage"] and 24 <= c["age"] <= 25, c["id"]
