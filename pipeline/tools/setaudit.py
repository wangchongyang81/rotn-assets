"""What a face set shows against what its captions say (identity audit, 2026-12-10).
A lock learns as "the character" whatever its images show and its captions do not explain. This
reads three such things off every kept set image:
  expression   a facial-expression classifier (models/gate/expression, 7 classes) against the
               expression word the caption carries;
  clothing     CLIP's reading of the clothing colour below the face, against the outfit the caption
               names (only the signature and evening outfits name a colour);
  hair         CLIP's reading of the hair colour, in close framings and in body framings.
It renders nothing and changes nothing. Usage: setaudit.py [id ...]   (default: every character)
Writes logs/audit/setaudit.json and prints one line per character."""
import collections, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import torch
from transformers import CLIPModel, CLIPProcessor, pipeline as hf_pipeline
from common import *

COLOURS = ["white", "cream", "black", "grey", "brown", "red", "orange", "yellow", "gold", "green", "teal",
           "blue", "indigo", "purple", "pink"]
HAIR = ["black", "dark brown", "brown", "auburn", "red", "orange", "blonde", "platinum blonde", "white",
        "silver grey", "blue", "teal", "green", "pink", "purple"]
# The caption's expression word, as the class the classifier would give it if the image showed it.
SAYS = {"neutral": "neutral", "serious": "neutral", "determined": "neutral", "thoughtful": "neutral",
        "sultry half-lidded gaze": "neutral", "tender": "neutral", "soft smile": "happy", "laughing": "happy",
        "playful smirk": "happy", "surprised": "surprise"}

face = Face()
fer = hf_pipeline("image-classification", model=str(MODELS / "gate" / "expression"), device=0, top_k=7)
clip = CLIPModel.from_pretrained(MODELS / "clip", torch_dtype=torch.float16).to("cuda").eval()
proc = CLIPProcessor.from_pretrained(MODELS / "clip")

def texts(lines):
    with torch.no_grad():
        t = proc(text=lines, return_tensors="pt", padding=True).to("cuda")
        f = clip.text_projection(clip.text_model(**t)[1])
        return f / f.norm(dim=-1, keepdim=True)

T_COL = texts([f"a photo of a person wearing {c} clothes" for c in COLOURS])
SCALE = clip.logit_scale.exp().item()

def top(img, feats, names):
    with torch.no_grad():
        px = proc(images=img, return_tensors="pt")["pixel_values"].to("cuda", clip.dtype)
        f = clip.visual_projection(clip.vision_model(pixel_values=px)[1]); f = f / f.norm(dim=-1, keepdim=True)
        p = (SCALE * f @ feats.T).float().softmax(-1)[0]
    return names[int(p.argmax())], round(float(p.max()), 3)

def below(img, box):
    """The clothes: a box under the chin, four face widths wide and three high."""
    x0, y0, x1, y1 = (float(v) for v in box); s = max(x1 - x0, y1 - y0); cx = (x0 + x1) / 2
    b = (int(max(cx - 2 * s, 0)), int(min(y1 + 0.4 * s, img.height - 2)), int(min(cx + 2 * s, img.width)),
         int(min(y1 + 3.4 * s, img.height)))
    return img.crop(b) if b[3] - b[1] >= 0.8 * s else None

ids = sys.argv[1:] or [c["id"] for c in characters()]
out = {}; total = collections.Counter()
for cid in ids:
    c = character(cid); dj = cdir(c, "dataset") / "dataset.json"
    if not dj.exists():
        continue
    who = "man" if c["kind"] == "player" else "woman"
    t_hair = texts([f"a photo of a {who} with {h} hair" for h in HAIR])
    rows = []
    for m in json.loads(dj.read_text())["items"]:
        p = cdir(c, "dataset", f"10_{c['trigger']}") / f"{m['file']}.png"
        if not p.exists():
            continue
        img = Image.open(p).convert("RGB"); fs = face.all(img)
        if len(fs) != 1:
            continue
        f = fs[0]; r = fer(head_crop(img, f.bbox, 1.4, 0.0))
        shown = {x["label"]: round(x["score"], 3) for x in r}
        row = {"file": m["file"], "says": m.get("expression"), "shows": r[0]["label"], "p": shown,
               "wardrobe": m.get("wardrobe"), "close": bool(m.get("close")), "px": int(f.bbox[2] - f.bbox[0]),
               "hair": top(head_crop(img, f.bbox, 2.4, 0.35), t_hair, HAIR)[0]}
        cl = below(img, f.bbox)
        row["colour"] = top(cl, T_COL, COLOURS)[0] if cl is not None else None
        rows.append(row)
    if not rows:
        continue
    n = len(rows); shows = collections.Counter(r["shows"] for r in rows)
    agree = sum(1 for r in rows if SAYS.get(r["says"]) == r["shows"])
    # The captions that name an expression other than a calm face, and how many of those images show it.
    asked = [r for r in rows if SAYS.get(r["says"]) in ("happy", "surprise")]
    kept = sum(1 for r in asked if SAYS[r["says"]] == r["shows"])
    sig = collections.Counter(r["colour"] for r in rows if r["wardrobe"] in ("signature", "evening") and r["colour"])
    other = [r for r in rows if r["wardrobe"] not in ("signature", "evening") and r["colour"]]
    own = sig.most_common(1)[0][0] if sig else None
    same = sum(1 for r in other if r["colour"] == own)
    hair = collections.Counter(r["hair"] for r in rows); main = hair.most_common(1)[0][0]
    close = [r for r in rows if r["close"]]; far = [r for r in rows if not r["close"]]
    hold = lambda g: f"{sum(1 for r in g if r['hair'] == main)}/{len(g)}"
    out[cid] = {"name": c["name"], "n": n, "shows": dict(shows), "caption_agrees": agree, "asked": len(asked),
                "asked_shown": kept, "signature_colour": own, "other_outfits": len(other), "other_in_signature_colour": same,
                "other_colours": dict(collections.Counter(r["colour"] for r in other)), "hair": dict(hair),
                "hair_main": main, "hair_close": hold(close), "hair_far": hold(far), "rows": rows}
    total.update({"n": n, "agree": agree, "asked": len(asked), "asked_shown": kept, "other": len(other), "same": same,
                  "neutral": shows.get("neutral", 0), "happy": shows.get("happy", 0)})
    print(f"{cid} {c['name']:<10} n {n:>2} | shows neutral {shows.get('neutral', 0):>2} happy {shows.get('happy', 0):>2} "
          f"other {n - shows.get('neutral', 0) - shows.get('happy', 0):>2} | caption asks for a smile, a laugh or surprise: "
          f"{len(asked):>2}, shown {kept:>2} | outfits without a named colour: {len(other):>2}, in the signature's "
          f"{own}: {same:>2} | hair {main}: close {hold(close)}, body {hold(far)}", flush=True)
d = ROOT / "logs" / "audit"; d.mkdir(parents=True, exist_ok=True)
(d / "setaudit.json").write_text(json.dumps(out, indent=1))
print(f"TOTAL n {total['n']} | neutral {total['neutral']} happy {total['happy']} | captions asking for an expression "
      f"{total['asked']}, shown {total['asked_shown']} | unnamed-colour outfits {total['other']}, in the signature colour {total['same']}")
print("SETAUDIT DONE")
