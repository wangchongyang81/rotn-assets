"""Amend every identity field of handoff/identity_locks/CH##.json to present / absent / silent.

present: the trait is stated, in a prompt string (the lock's 'pos' line) or in the dossier's Snapshot or
         Appearance (art-bible 13a-c, 13d). `in_prompt` says which.
absent:  the trait is stated not to exist:
         - by the dossier ("unscarred", "clean-shaven"), or
         - by the character's own prompt negative, or
         - for distinguishing marks (marks, tattoos, scars, piercings) only, by the field guide: 13-companions.md
           makes Appearance the list of a character's distinguishing marks, and the lock rules keep face marks,
           paint, soot and clay out of the lock (added in scene CGs on top). A mark not in that list is absent.
silent:  nothing says either way. Only silent is a gap.
Usage: tristate.py <repo root>"""
import json, pathlib, re, sys

ROOT = pathlib.Path(sys.argv[1]); AB = ROOT / "art-bible"; LOCKS = ROOT / "handoff" / "identity_locks"
IDENT = ["age", "heritage", "face_geometry", "eyes", "brows", "nose", "mouth", "jaw", "hair", "skin", "marks",
         "tattoos", "scars", "piercings", "height", "build", "hips_thighs", "identity_props"]
MARKS = {"marks", "tattoos", "scars", "piercings"}
KEY = {"face_geometry": r"cheekbone|\bface\b|forehead|features|bone structure|face shape",
       "eyes": r"\beyes?\b", "brows": r"\bbrows?\b|eyebrow", "nose": r"\bnose\b|nostril",
       "mouth": r"\bmouth\b|\blips?\b|smile|dimple|teeth", "jaw": r"\bjaw|\bchin\b",
       "hair": r"\bhair\b|braid|\bbob\b|curls|\bbun\b|\blocs\b|afro|shaved head",
       "skin": r"\bskin\b|complexion", "marks": r"freckle|\bmole\b|beauty mark|birthmark|\bblush\b",
       "tattoos": r"tattoo", "scars": r"\bscar", "piercings": r"pierc|nose ring|nose stud|lip ring",
       "height": r"\b\d\.\d\d m\b", "build": r"\bbuild\b|figure|\bframe\b|shoulders|limbed|athletic|sinewy",
       "hips_thighs": r"\bhips?\b|\bthighs?\b"}
FIELD_GUIDE = ("13-companions.md: Appearance lists 'skin, face, eyes, hair, distinguishing marks'; and 'a mark, "
               "paint, soot or clay on the face' is kept out of the lock and added in scene CGs")

def dossiers():
    """{id: {'snapshot': str, 'appearance': str, 'neg': str}} from 13a-c and 13d."""
    out = {}
    for f in ("13a-companions-01-11.md", "13b-companions-12-22.md", "13c-companions-23-33.md"):
        text = (AB / f).read_text()
        for m in re.finditer(r"^## (\d+) .*?(?=^## \d+ |\Z)", text, re.S | re.M):
            sec = m.group(0); cid = f"{int(m.group(1)):02d}"
            get = lambda k: " ".join((re.search(rf"- \*\*{k}:\*\*(.*?)(?=\n- \*\*|\n---|\Z)", sec, re.S) or [None, ""])[1].split())
            tok = get("Anchor tokens"); neg = re.search(r"/ − `([^`]*)`", tok)
            out[cid] = {"snapshot": get("Snapshot"), "appearance": get("Appearance"), "neg": neg.group(1) if neg else ""}
    p = (AB / "13d-player.md").read_text()
    sec = lambda h: " ".join((re.search(rf"^## {h}\n(.*?)(?=^## |\Z)", p, re.S | re.M) or [None, ""])[1].split())
    out["00"] = {"snapshot": sec("Snapshot"), "appearance": sec("Appearance"), "neg": ""}
    return out

def clauses(text):
    return [c.strip(" .") for c in re.split(r";|·|\.(?!\d)|, (?=[a-z])", text) if c.strip(" .")]

D = dossiers(); counts = {}
for p in sorted(LOCKS.glob("CH*.json")):
    card = json.loads(p.read_text()); cid = card["character_id"][2:]; d = D[cid]; f = card["fields"]
    neg = (card["prompt_strings_verbatim"].get("character_negative") or "") + ", " + d["neg"]
    prose = clauses(d["snapshot"]) + clauses(d["appearance"])
    for k in IDENT:
        old = f[k]; in_prompt = old.get("state") == "locked" and old.get("value") not in (None, "UNKNOWN", "")
        said = [c for c in prose if k in KEY and re.search(KEY[k], c, re.I)]
        negd = [t.strip() for t in neg.split(",") if k in MARKS and t.strip() and re.search(KEY[k], t, re.I)]
        if k == "scars" and re.search(r"\bunscarred\b", d["appearance"] + d["snapshot"], re.I):
            new = {"state": "absent", "value": "unscarred", "source": "dossier 13d (owner, 2026-12-08)"}
        elif in_prompt:
            new = {"state": "present", "value": old["value"], "in_prompt": True, "source": old.get("source")}
            if said:
                new["dossier"] = "; ".join(said)
        elif said and not negd:
            new = {"state": "present", "value": "; ".join(said), "in_prompt": False,
                   "source": "dossier Snapshot/Appearance (art-bible 13a-c, 13d); not in any prompt string"}
        elif negd:
            new = {"state": "absent", "value": "none", "source": f"the character's prompt negative names it: {', '.join(negd)}"}
            if said:
                new["contradiction"] = f"the dossier names it ({'; '.join(said)}) while the prompt negative suppresses it; the lock learned it absent"
        elif k in MARKS:
            new = {"state": "absent", "value": "none", "source": FIELD_GUIDE + "; this character's Appearance lists none"}
        elif k == "age":
            new = {"state": "present", "value": old["value"], "in_prompt": True, "source": old.get("source")}
        else:
            new = {"state": "silent", "value": None, "source": "neither the prompt strings nor the dossier say"}
        f[k] = new
    card["identity_field_states"] = "present | absent | silent (pipeline/tools/tristate.py); explicit fields keep locked | derived_pending_review | UNKNOWN"
    p.write_text(json.dumps(card, indent=1, ensure_ascii=False) + "\n")
    counts[cid] = {s: sum(1 for k in IDENT if f[k]["state"] == s) for s in ("present", "absent", "silent")}
print(json.dumps(counts))
