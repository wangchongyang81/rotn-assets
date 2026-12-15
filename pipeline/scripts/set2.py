"""Identity extension, step 3a: the training set of the retrained lock (art-bible 14, "Full identity").

What a caption names stays free; what an image shows and its caption leaves out is learned as the
character. The first run's captions drew an expression word at random and the set engines drew a
calm face under almost all of them (tools/setaudit.py, 2026-12-10: of 535 captions that asked for a
smile, a laugh or surprise, 63 images showed one). A lock trained on that learned two things: that
her face is the calm face, and that "laughing" or "surprised" beside her trigger means the calm face
too. It then showed joy and little else. So here every caption says what its image shows.
  face   the first set's images, as copies (the first lock's set is not touched). An expression word
         the image contradicts is replaced by the classifier's read of the face.
  hero   the hero crop and its repeats, as in the first run ("calm expression": true as written).
  body   idset/body. The same correction where the face is large enough to read; where it is not,
         the caption says nothing about the expression.
  expr   idset/expr. Its captions name the expression and idset.py kept only images that show it.
The same goes for the colour of her clothes. Only the signature and evening outfits name one; the
other eight are "a simple linen travel outfit" and the like, and the engines drew many of them in
the signature's colour all the same (325 of 911 such images, 183 of 335 in the older engine's sets).
02 Nila's retrained lock then drew a travel outfit, a summer dress and her coat all in her blue. So
where a caption's outfit names no colour and the colour of the clothes can be read, it is named.
The read is taken against her own resting face: a class her hero already reads as is "neutral" for
her, so a face that rests sad or stern is not captioned as sorrow or anger in every image.
Necks (body.py): a first-set image whose neck can be read and reads over her cap is left out of
this set (the first set keeps it), and where the hero's own neck reads over the cap the hero folder
gets the tighter cut of the hero, which ends under the chin.
With ROTN_LAB=<name> the set is written to work/NN/lab/<name>/set for an audit run; otherwise to
dataset2/. Where the audit run has a body or expression set of its own (lab/<name>/body, written by
idset.py under the same name), that set is used in place of the live one.
ROTN_TRUTH=0 copies the captions as they are (the pilot's set, for comparison).
Usage: set2.py <id> [face,hero,body,expr]"""
import json, re, shutil, sys
from transformers import CLIPModel, CLIPProcessor, pipeline as hf_pipeline
from common import *
from body import Shape, neck_ok, hero_source

c = character(sys.argv[1]); parts = (sys.argv[2] if len(sys.argv) > 2 else "face,hero,body,expr").split(",")
LAB = os.environ.get("ROTN_LAB"); TRUTH = os.environ.get("ROTN_TRUTH", "1") != "0"
# ROTN_HERO_CUT=wide keeps the first run's hero crop even where the hero's neck reads over the cap: 18 Vama's
# retrain on the tighter cut read a year younger at body size, and her first lock, taught on the wide
# crop of the same hero, drew necks at 0.62. An audit run tells the two apart.
HERO_CUT = os.environ.get("ROTN_HERO_CUT", "wide")
out = cdir(c, "lab", LAB, "set") if LAB else cdir(c, "dataset2")
REPEATS = {"hero": int(os.environ.get("ROTN_HERO_REPEATS", "100")), "body": int(os.environ.get("ROTN_BODY_REPEATS", "6")),
           "expr": int(os.environ.get("ROTN_EXPR_REPEATS", "5"))}
# ROTN_FACE_REPEATS (full-lock push, 2026-12-14): the first set's face images train at 10 repeats, as in the first
# lock. Where the expression and body sets outweigh them (07, 21 lost the face bars on every full-lock recipe) a
# higher count gives the face back its share. Unset, the set is built as before.
FACE_REPEATS = int(os.environ.get("ROTN_FACE_REPEATS", "10"))
# ROTN_EXPR_BOOST (full-lock push, 2026-12-14), "sorrow+surprise*3": those expressions' images go to a folder of
# their own at that many times the expression repeats. The audit of 09, 15, 21 and 23 found her face held in every
# expression read (arc 0.6-0.8) but sorrow, surprise and contempt drawn as her calm face (shown 0.00-0.04): the
# calm face and hero images outweigh four images of each. Unset, the set is built as before.
# Groups split by "/" take a multiplier each (2026-12-15, CH21): "fear*2/surprise*5". Boosting fear with surprise
# at one multiplier drew her surprise as her calm face (shown 0.00) on every fear-boosted epoch, so surprise needs
# more weight than fear. A single group reads as before.
BOOST = {e: (int(g.split("*")[1]) if "*" in g else 3)
         for g in os.environ.get("ROTN_EXPR_BOOST", "").split("/") for e in g.split("*")[0].split("+") if e}
READABLE = 80       # px: under this width a face is too small for the classifier to be trusted
SURE = 0.50
WORD = {"neutral": "neutral expression", "happy": "smiling", "sad": "sad expression", "angry": "angry expression",
        "fear": "frightened expression", "surprise": "surprised expression", "disgust": "disgusted expression"}
# The first run's caption words, by what a face must show for them to be true.
CALM = ("neutral", "serious", "sultry half-lidded gaze", "determined", "thoughtful")
HAPPY = ("soft smile", "laughing", "tender", "playful smirk")
ASKED = re.compile(r", (" + "|".join(CALM + HAPPY + ("surprised",)) + r") expression,")

COLOURS = ["white", "cream", "black", "grey", "brown", "red", "orange", "yellow", "gold", "green", "teal",
           "blue", "indigo", "purple", "pink"]
NAMED = re.compile(r"\b(" + "|".join(COLOURS + ["ivory", "beige", "tan", "silver", "navy", "violet", "crimson", "scarlet",
                                                "emerald", "turquoise", "saffron", "ochre", "rust", "copper", "bronze",
                                                "rose", "lilac", "lavender", "amber", "azure", "cobalt", "charcoal", "khaki",
                                                "olive", "maroon", "magenta", "coral", "peach", "mint", "jade", "plum"]) + r")\b", re.I)
WORN = re.compile(r"wearing (.+?), in ")
clip = CLIPModel.from_pretrained(MODELS / "clip", torch_dtype=torch.float16).to("cuda").eval()
proc = CLIPProcessor.from_pretrained(MODELS / "clip")
with torch.no_grad():
    t = proc(text=[f"a photo of a person wearing {k} clothes" for k in COLOURS], return_tensors="pt", padding=True).to("cuda")
    T_COL = clip.text_projection(clip.text_model(**t)[1]); T_COL = T_COL / T_COL.norm(dim=-1, keepdim=True)

@torch.no_grad()
def worn(img, box):
    """The colour of the clothes under the face (a box four face widths wide and three high), or None
    when the box is cut off or no colour takes half the read."""
    x0, y0, x1, y1 = (float(v) for v in box); side = max(x1 - x0, y1 - y0); cx = (x0 + x1) / 2
    b = (int(max(cx - 2 * side, 0)), int(min(y1 + 0.4 * side, img.height - 2)), int(min(cx + 2 * side, img.width)),
         int(min(y1 + 3.4 * side, img.height)))
    if b[3] - b[1] < 0.8 * side:
        return None
    px = proc(images=img.crop(b), return_tensors="pt")["pixel_values"].to("cuda", clip.dtype)
    f = clip.visual_projection(clip.vision_model(pixel_values=px)[1]); f = f / f.norm(dim=-1, keepdim=True)
    p = (clip.logit_scale.exp().item() * f @ T_COL.T).float().softmax(-1)[0]
    return COLOURS[int(p.argmax())] if float(p.max()) >= 0.5 else None

face = Face(); fer = hf_pipeline("image-classification", model=str(MODELS / "gate" / "expression"), device=0, top_k=7)
shape = Shape()
def probs(img, bbox):
    return {x["label"]: x["score"] for x in fer(head_crop(img.convert("RGB"), bbox, 1.4, 0.0))}
hero_img = hero_face(c, face); found = face.all(hero_img)
rest = probs(hero_img, found[0].bbox) if found else {"neutral": 1.0}
resting = max(rest, key=rest.get)       # what the classifier calls her resting face

def shown(img, fs):
    """What the face in this image shows: a class, "neutral" for her resting face, or None (not readable)."""
    if len(fs) != 1 or fs[0].bbox[2] - fs[0].bbox[0] < READABLE:
        return None
    p = probs(img, fs[0].bbox); top = max(p, key=p.get)
    if p[top] < SURE:
        return None
    return "neutral" if top in ("neutral", resting) else top

count = {"kept": 0, "corrected": 0, "dropped": 0, "unreadable": 0, "colour_named": 0, "colour_unread": 0, "neck_left_out": 0}
def truthful(text, path):
    if not TRUTH:
        return text
    img = Image.open(path).convert("RGB"); fs = face.all(img)
    w = WORN.search(text)
    if w and not NAMED.search(w.group(1)):          # an outfit with no colour to its name
        colour = worn(img, fs[0].bbox) if len(fs) == 1 else None
        if colour:
            count["colour_named"] += 1; text = text.replace(w.group(0), f"wearing {w.group(1)} in {colour}, in ", 1)
        else:
            count["colour_unread"] += 1
    m = ASKED.search(text)
    if not m:
        return text
    asked, read = m.group(1), shown(img, fs)
    if read is None:                      # nothing can be said for it: the caption says nothing
        count["unreadable"] += 1; return text.replace(m.group(0), ",", 1)
    true = ((asked in CALM and read == "neutral") or (asked in HAPPY and read == "happy")
            or (asked == "surprised" and read == "surprise"))
    if true:
        count["kept"] += 1; return text
    count["corrected"] += 1
    return text.replace(m.group(0), f", {WORD[read]},", 1)

if out.exists():
    shutil.rmtree(out)
out.mkdir(parents=True); made = {}; face_made = False
def boosted(p):
    return any(f"-expr-{e}-" in p.name for e in BOOST)
def copy(src, name, fix, necks=False, only=None):
    dst = out / name; dst.mkdir(); n = 0
    for p in sorted(src.glob("*.png")):
        if only is not None and not only(p):
            continue
        t = p.with_suffix(".txt")
        if not t.exists():
            continue
        if necks and TRUTH:
            img = Image.open(p).convert("RGB"); fs = face.all(img)
            if not neck_ok(c, shape, img, fs[0] if len(fs) == 1 else None)[0]:
                count["neck_left_out"] += 1; continue
        shutil.copy(p, dst / p.name); text = t.read_text()
        (dst / t.name).write_text(truthful(text, p) if fix else text); n += 1
    made[name] = n

for d in sorted(cdir(c, "dataset").glob("*_*")):
    if not d.is_dir():
        continue
    is_hero = not d.name.startswith("10_")
    if is_hero and "hero" in parts:
        name = f"{REPEATS['hero']}_{c['trigger']}"; copy(d, name, False)
        cut, hero_neck = hero_source(c, shape, face) if TRUTH and HERO_CUT != "wide" else (None, None)
        if cut is not None and cut.name != "hero-face.png":          # the hero's neck reads long: the tighter cut
            for q in (out / name).glob("*.png"):
                Image.open(cut).convert("RGB").save(q)
            count["hero_cut"] = hero_neck
    elif not is_hero and "face" in parts:
        copy(d, f"{FACE_REPEATS}_{d.name.split('_', 1)[1]}", True, necks=True); face_made = True
for kind in ("body", "expr"):
    src = cdir(c, "idset", kind)
    if LAB and any((cdir(c) / "lab" / LAB / kind).glob("*.png")):      # an audit run with a set of its own
        src = cdir(c) / "lab" / LAB / kind; count[f"{kind}_from"] = f"lab/{LAB}/{kind}"
    if kind in parts and any(src.glob("*.png")):
        if kind == "expr" and BOOST and any(boosted(p) for p in src.glob("*.png")):
            copy(src, f"{REPEATS[kind]}_{kind}", True, only=lambda p: not boosted(p))
            for m in sorted(set(BOOST.values())):
                copy(src, f"{REPEATS[kind] * m}_exprboost{m if len(set(BOOST.values())) > 1 else ''}", True,
                     only=lambda p, m=m: any(f"-expr-{e}-" in p.name for e, k in BOOST.items() if k == m))
            count["boost"] = {e: BOOST[e] for e in sorted(BOOST)}
        else:
            copy(src, f"{REPEATS[kind]}_{kind}", True)      # an expression caption has no word to correct; its outfit's colour is named
(out / "set2.json").write_text(json.dumps({"parts": parts, "folders": made, "truthful": TRUTH, "resting": resting,
                                           "resting_read": {k: round(v, 3) for k, v in rest.items()}, "captions": count}, indent=1))
log(c, f"set2{' lab ' + LAB if LAB else ''}: {made}; her resting face reads {resting} ({rest[resting]:.2f}); "
       + (f"expression true as written {count['kept']}, corrected {count['corrected']}, face too small to read "
          f"{count['unreadable']}; outfit colour named {count['colour_named']}, not readable {count['colour_unread']}; "
          f"left out for a long neck {count['neck_left_out']}" + (f"; the hero's neck reads {count['hero_cut']}, tighter cut used" if "hero_cut" in count else "")
          if TRUTH else "captions copied as written"))
if not face_made and "face" in parts:
    sys.exit("no face set")
