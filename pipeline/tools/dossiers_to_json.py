"""Build config/characters.json from the art-bible dossiers (13a-d) and the realm atlas (12).

Run from rotn-assets: python3 pipeline/tools/dossiers_to_json.py
The JSON is what the pod scripts read; the markdown stays the source of truth.
"""
import json, re, pathlib

# Per-companion hero checks where the dossier's hair is distinctive and SDXL drifts from it.
HAIR_CHECKS = {2: [["a woman with a short platinum blonde blunt bob haircut", "a woman with long hair"]],
               # Vamika v1's hero grinned with open mouth; IP-Adapter carried it poorly (best ArcFace 0.48).
               31: [["a woman with a calm closed-mouth expression", "a woman with a wide open-mouthed smile"]],
               # Jvala v1: every candidate wore a silk headwrap ("raw silk wrap") over the undercut.
               6: [["a woman with short red undercut hair", "a woman with her hair wrapped in a cloth headwrap"]],
               # Raudri v1: "saffron quilt" became a saffron headwrap over the topknot.
               9: [["a woman with her black hair in a high topknot bun", "a woman wearing a cloth headwrap"]],
               # Ushasvi v1: SDXL turned "petal pink" into copper-red on every candidate.
               7: [["a woman with pastel pink hair", "a woman with red or auburn hair"]],
               # Varchas v1: "straight golden" hair came out dark brown on the hero.
               26: [["a woman with long golden blonde hair", "a woman with dark brown hair"]],
               # Savitri v1 read pale and European against a red-brown Maya dossier.
               28: [["an Indigenous Maya woman with deep brown skin", "a light-skinned European woman"]]}

ROOT = pathlib.Path(__file__).resolve().parents[2]
BIBLE = ROOT / "art-bible"

def field(block: str, name: str) -> str:
    m = re.search(r"\*\*" + re.escape(name) + r":\*\*(.*?)(?=\n- \*\*|\Z)", block, re.S)
    return " ".join(m.group(1).split()) if m else ""

def tokens(text: str):
    pos = re.search(r"\+\s*`([^`]*)`", text, re.S)
    neg = re.search(r"−\s*`([^`]*)`", text, re.S)
    norm = lambda s: " ".join(s.split()) if s else ""
    return norm(pos.group(1) if pos else ""), norm(neg.group(1) if neg else "")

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
        pos, neg = tokens(field(blk, "Anchor tokens"))
        her = re.search(r"`([^`]*)`", field(blk, "Heritage"))
        ward = field(blk, "Wardrobe")
        sig = re.search(r"Signature — (.*?)(?: Evening —|$)", ward)
        eve = re.search(r"Evening — (.*?)(?: Palette|$)", ward)
        chars.append({
            "id": f"{n:02d}", "name": m.group(2), "title": m.group(3).strip(), "kind": "companion",
            "age": age, "trigger": f"rotn{n:02d}", "heritage": her.group(1) if her else "", "pos": pos, "neg": neg,
            "signature": sig.group(1).strip() if sig else "", "evening": eve.group(1).strip() if eve else "",
            "land": atlas.get(n, {}).get("land", ""), "light": atlas.get(n, {}).get("light", ""),
            "portrait_slugs": [f"portraits/npc-{n}", f"portraits/npc-{n}-evening"],
            # Every hero shows the hair (Nila v4's hero wore a fur hood and the lock learned it).
            "pick_prefer": [["a woman with her hair uncovered", "a woman wearing a hood or headscarf"]]
                           + HAIR_CHECKS.get(n, []),
        })

p = (BIBLE / "13d-player.md").read_text()
ppos, pneg = tokens(p[p.index("## Anchor tokens"):])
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
