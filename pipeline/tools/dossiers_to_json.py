"""Build config/characters.json from the art-bible dossiers (13a-d) and the realm atlas (12).

Run from rotn-assets: python3 pipeline/tools/dossiers_to_json.py
The JSON is what the pod scripts read; the markdown stays the source of truth.
"""
import ast, json, re, pathlib, sys

def chk(name, ok, bad):
    return {"name": name, "ok": [ok] if isinstance(ok, str) else ok, "bad": [bad] if isinstance(bad, str) else bad}

# Hero reads for every companion, by CLIP on the head or face crop (pick.py, common.Checks). The
# identity lock needs the hair and a calm face: a covered head or a grin in the hero is copied into
# every later image or breaks the face match. The wordings were tuned on eleven labelled candidate
# pools (2026-12-09): the mouth read split every grin from every calm face; the head read never
# failed an uncovered head but passed 7 of 35 headwraps, and no wording told face paint from a clean
# face. So the reads rank candidates and raise warnings, and the lead approves each hero by eye.
GENERIC = [
    # Crowns and flowers are regalia, not covers. A feathered-headdress label was dropped: it fired
    # on 24 of 40 bare-headed Native American faces.
    chk("head uncovered", ["a woman with her hair uncovered", "a woman with a bare shaved head",
                           "a woman wearing a crown, tiara or flowers in her hair"],
        ["a woman wearing a turban or cloth headwrap", "a woman wearing a headscarf or hijab", "a woman wearing a hood",
         "a woman wearing a hat, cap or bonnet"]),
    # Vamika v1's hero grinned with open mouth; IP-Adapter carried it poorly (best ArcFace 0.48).
    dict(chk("calm mouth", ["a serious woman with closed lips", "a woman with a faint closed-lip smile"],
             ["a woman with a big smile showing her teeth", "a laughing woman with an open mouth"]), crop="face"),
]
# Per-companion checks where the dossier's hair or skin is distinctive and SDXL drifts to the
# heritage's default (each one records a rejected hero).
DARK = ["a woman with black hair", "a woman with dark brown hair"]
# Tuned on Varuni v1 (46 dark-haired candidates, highest read 0.27) and two white-haired pools.
WHITE = chk("white hair", ["a woman with white hair", "a woman with platinum blonde hair", "a woman with silver hair"],
            DARK + ["a woman with brown hair"])
HERO_CHECKS = {
    2: [chk("platinum bob", "a woman with a short platinum blonde bob haircut", ["a woman with long hair"] + DARK)],
    # Jvala v1: every candidate wore a silk headwrap ("raw silk wrap") over the undercut.
    6: [chk("red hair", "a woman with short bright red hair", DARK)],
    # Ushasvi v1: SDXL turned "petal pink" into copper-red on every candidate.
    7: [chk("pink hair", "a woman with pastel pink hair", ["a woman with red or auburn hair", "a woman with brown hair",
                                                           "a woman with blonde hair"])],
    # Raudri v1: "saffron quilt" became a saffron headwrap over the topknot. A topknot read was
    # dropped: it failed both true topknots of the preflight (0.24, 0.08); the head read covers her.
    10: [WHITE],
    # Mahati v1: a Tuareg headwrap over curls where the dossier has a shaved head.
    12: [chk("shaved head", "a woman with a shaved head",
             ["a woman with long hair", "a woman with curly hair", "a woman with braids or dreadlocks"])],
    14: [chk("green hair", "a woman with green hair", DARK)],
    18: [chk("teal hair", "a woman with teal blue hair", DARK)],
    # Varuni v1: dark curls where the dossier has seafoam-white hair.
    23: [WHITE],
    # Sachi v1 locked golden blonde and Vasha v1 black braids; both dossiers have white hair.
    24: [WHITE],
    33: [WHITE],
    # Varchas v1: "straight golden" hair came out dark brown on the hero. With the hair fixed, all six
    # preflight candidates were fair Northern Europeans in front of pyramids: blonde pulled the face.
    26: [chk("golden hair", "a woman with long golden blonde hair", DARK),
         chk("bronze skin", "an Egyptian woman with bronze brown skin", ["a fair-skinned Northern European woman"])],
    # Savitri v1 read pale and European against a red-brown Maya dossier.
    28: [chk("maya skin", "an Indigenous Maya woman with deep brown skin", "a light-skinned European woman"),
         chk("orange hair", "a woman with bright orange hair", DARK)],
    30: [chk("blue hair", "a woman with dark blue hair", DARK)],
    # Prakriti: with the face paint and feathers gone, the preflight faces read light-skinned and mixed.
    32: [chk("copper skin", "a Native American woman with copper-brown skin", ["a fair-skinned European woman"])],
}

ROOT = pathlib.Path(__file__).resolve().parents[2]
BIBLE = ROOT / "art-bible"

def field(block: str, name: str) -> str:
    m = re.search(r"\*\*" + re.escape(name) + r":\*\*(.*?)(?=\n- \*\*|\Z)", block, re.S)
    return " ".join(m.group(1).split()) if m else ""

def tokens(text: str):
    """Anchor tokens: + look, − negative, and optional prompt wording for the signature and evening
    wardrobe and the place (the dossier's Wardrobe and the atlas Land stay as designed; a lock prompt
    must not name a head covering or a face-worn item, so those are reworded here), and an optional
    age for the prompt to ask for where the dossier's own age renders younger than it reads."""
    def grab(mark):
        m = re.search(mark + r"\s*`([^`]*)`", text, re.S)
        return " ".join(m.group(1).split()) if m else ""
    return {"pos": grab(r"\+"), "neg": grab("−"), "signature": grab("signature"), "evening": grab("evening"),
            "place": grab("place"), "age": grab("prompt age")}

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
            **({"prompt_age": int(tok["age"])} if tok["age"] else {}),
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

# Wardrobe lint (art-bible 13, lock tokens): these words rendered as bare skin in the lock pools. The
# check reads the text the prompts get, after common.NEUTRAL: `sari` used to translate to a "draped
# silk wrap gown", which the raw tokens never showed, and Vamika's pool came out strapless.
_src = ast.parse((ROOT / "pipeline" / "scripts" / "common.py").read_text())
NEUTRAL = next(ast.literal_eval(n.value) for n in _src.body
               if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "NEUTRAL")
BANNED = re.compile(r"\brobes?\b|\bdraped?\b|\bsheer\b|\bslip\b|\bapron\b|strapless|plunging|backless|bandeau|"
                    r"cut low|low at the throat|off (one|the) shoulder|bare shoulders?|shoulder bare|over (one|her|the) shoulder\b|open (at )?the back|open-backed|low back|one-shoulder", re.I)
COVERED = re.compile(r"shirt|blouse|dress|tunic", re.I)      # an apron is fine over a named garment
DELIVERED = {"08", "25"}    # locked before the rule; their anchors were reviewed with these tokens, so they stay
bad = []
for c in chars:
    for k in ("signature", "evening") if c["kind"] == "companion" and c["id"] not in DELIVERED else ():
        text = c[k]
        for pat, rep in NEUTRAL:
            text = re.sub(pat, rep, text, flags=re.I)
        hits = sorted({m.group(0).lower() for m in BANNED.finditer(text)} - ({"apron"} if COVERED.search(text) else set()))
        if hits:
            bad.append(f"  {c['id']} {c['name']} {k}: {', '.join(hits)} in: {text}")
if bad:
    sys.exit("wardrobe lint failed (art-bible 13, lock tokens); nothing written:\n" + "\n".join(bad))

out = ROOT / "pipeline" / "config" / "characters.json"
out.write_text(json.dumps(chars, indent=1, ensure_ascii=False) + "\n")
print(f"{len(chars)} characters -> {out.relative_to(ROOT)}")
for c in chars:
    assert c["pos"] and c["neg"] and c["heritage"] and 24 <= c["age"] <= 25, c["id"]
    assert 24 <= c.get("prompt_age", 24) <= 29, c["id"]      # a prompt age stays in the twenties
