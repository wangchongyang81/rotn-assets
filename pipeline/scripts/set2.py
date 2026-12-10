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
The read is taken against her own resting face: a class her hero already reads as is "neutral" for
her, so a face that rests sad or stern is not captioned as sorrow or anger in every image.
With ROTN_LAB=<name> the set is written to work/NN/lab/<name>/set for an audit run; otherwise to
dataset2/. ROTN_TRUTH=0 copies the captions as they are (the pilot's set, for comparison).
Usage: set2.py <id> [face,hero,body,expr]"""
import json, re, shutil, sys
from transformers import pipeline as hf_pipeline
from common import *

c = character(sys.argv[1]); parts = (sys.argv[2] if len(sys.argv) > 2 else "face,hero,body,expr").split(",")
LAB = os.environ.get("ROTN_LAB"); TRUTH = os.environ.get("ROTN_TRUTH", "1") != "0"
out = cdir(c, "lab", LAB, "set") if LAB else cdir(c, "dataset2")
REPEATS = {"hero": int(os.environ.get("ROTN_HERO_REPEATS", "100")), "body": int(os.environ.get("ROTN_BODY_REPEATS", "6")),
           "expr": int(os.environ.get("ROTN_EXPR_REPEATS", "5"))}
READABLE = 80       # px: under this width a face is too small for the classifier to be trusted
SURE = 0.50
WORD = {"neutral": "neutral expression", "happy": "smiling", "sad": "sad expression", "angry": "angry expression",
        "fear": "frightened expression", "surprise": "surprised expression", "disgust": "disgusted expression"}
# The first run's caption words, by what a face must show for them to be true.
CALM = ("neutral", "serious", "sultry half-lidded gaze", "determined", "thoughtful")
HAPPY = ("soft smile", "laughing", "tender", "playful smirk")
ASKED = re.compile(r", (" + "|".join(CALM + HAPPY + ("surprised",)) + r") expression,")

face = Face(); fer = hf_pipeline("image-classification", model=str(MODELS / "gate" / "expression"), device=0, top_k=7)
def probs(img, bbox):
    return {x["label"]: x["score"] for x in fer(head_crop(img.convert("RGB"), bbox, 1.4, 0.0))}
hero_img = hero_face(c, face); found = face.all(hero_img)
rest = probs(hero_img, found[0].bbox) if found else {"neutral": 1.0}
resting = max(rest, key=rest.get)       # what the classifier calls her resting face

def shown(path):
    """What the face in this image shows: a class, "neutral" for her resting face, or None (not readable)."""
    img = Image.open(path).convert("RGB"); fs = face.all(img)
    if len(fs) != 1 or fs[0].bbox[2] - fs[0].bbox[0] < READABLE:
        return None
    p = probs(img, fs[0].bbox); top = max(p, key=p.get)
    if p[top] < SURE:
        return None
    return "neutral" if top in ("neutral", resting) else top

count = {"kept": 0, "corrected": 0, "dropped": 0, "unreadable": 0}
def truthful(text, path):
    m = ASKED.search(text)
    if not m or not TRUTH:
        return text
    asked, read = m.group(1), shown(path)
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
out.mkdir(parents=True); made = {}
def copy(src, name, fix):
    dst = out / name; dst.mkdir(); n = 0
    for p in sorted(src.glob("*.png")):
        t = p.with_suffix(".txt")
        if not t.exists():
            continue
        shutil.copy(p, dst / p.name); text = t.read_text()
        (dst / t.name).write_text(truthful(text, p) if fix else text); n += 1
    made[name] = n

for d in sorted(cdir(c, "dataset").glob("*_*")):
    if not d.is_dir():
        continue
    is_hero = not d.name.startswith("10_")
    if is_hero and "hero" in parts:
        copy(d, f"{REPEATS['hero']}_{c['trigger']}", False)
    elif not is_hero and "face" in parts:
        copy(d, d.name, True)
for kind in ("body", "expr"):
    src = cdir(c, "idset", kind)
    if kind in parts and any(src.glob("*.png")):
        copy(src, f"{REPEATS[kind]}_{kind}", kind == "body")
(out / "set2.json").write_text(json.dumps({"parts": parts, "folders": made, "truthful": TRUTH, "resting": resting,
                                           "resting_read": {k: round(v, 3) for k, v in rest.items()}, "captions": count}, indent=1))
log(c, f"set2{' lab ' + LAB if LAB else ''}: {made}; her resting face reads {resting} ({rest[resting]:.2f}); "
       + (f"captions true as written {count['kept']}, corrected {count['corrected']}, face too small to read "
          f"{count['unreadable']}" if TRUTH else "captions copied as written"))
if not any(k.startswith("10_") for k in made) and "face" in parts:
    sys.exit("no face set")
