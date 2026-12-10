"""The eight named expressions: how each is asked for, and how a face is read for it (art-bible 14,
"Full identity"; the evidence is in pipeline/AUDIT-IDENTITY-2026-12-10.md).

Asking. The words below are the ones the checkpoint drew as that expression most often, without
any lock, in the audit's wording test (tools/exprlab.py words: seventeen wordings, three renders
each, looked at and read). Wordings that did not work: "mouth open in an O" came out as a woman
putting on lipstick, "recoiling" turned the head away, "gasping in surprise, jaw dropped" and
"frightened, wide fearful eyes" were mild, and a scowl was read by nothing. A smirk of disdain is
the picture of contempt to the eye, but no reader can tell it from a smile, so contempt is asked
for as a sneer of disgust, which one can.

Reading. Two classifiers look at the face crop, both trained on the seven basic classes (angry,
disgust, fear, happy, neutral, sad, surprise):
  a  models/gate/expression        trpakov/vit-face-expression (Apache-2.0)
  b  models/gate/expression-vit2   dima806/facial_emotions_image_detection (Apache-2.0)
Set against the eye on the audit's lab tiles (about a hundred): a is right on a smile, a laugh, anger and sorrow; it
called frightened faces "angry". b called those "surprise" or "fear" but called shouting faces "happy"
or "fear", so it is only asked about alarm. Neither has a class for contempt or tenderness. So:
  joy, laughter, tenderness   a reads a smile (happy). Which smile it is, the words decide.
  anger                       a reads angry.
  sorrow                      a reads sad.
  fear, surprise              either reads fear or surprise, and neither reads a calm face. The two
                              classes are not told apart by either reader; the words decide.
  contempt                    a reads disgust or angry: a sneer strong enough to be read. A mild one
                              is not kept, because nothing here can tell it from a calm face.
A read counts from SHOWN up. The proof sheets go to a person: this read filters, it does not judge."""
from transformers import pipeline as hf_pipeline
from common import MODELS, head_crop

EXPR = {"joy": "smiling broadly with delight, eyes bright",
        "laughter": "laughing out loud, mouth wide open, eyes squeezed nearly shut",
        "anger": "furious, shouting angrily, teeth bared, brows knotted, glaring",
        "sorrow": "crying, tears running down her cheeks, face crumpled in grief",
        "fear": "terrified, staring at the camera with eyes wide with fear, brows raised and drawn together, mouth open in a gasp",
        "surprise": "shocked and amazed, mouth hanging open, eyebrows shot up, wide-eyed stare",
        "contempt": "a disgusted sneer, nose wrinkled, upper lip raised, glaring with disdain",
        "tenderness": "smiling softly and tenderly with her lips closed, eyes warm and gentle"}
FAMILY = {"joy": "smile", "laughter": "smile", "tenderness": "smile", "anger": "anger", "sorrow": "sorrow",
          "fear": "alarm", "surprise": "alarm", "contempt": "scorn"}
SHOWN = 0.50
# The house negative forbids wrinkles and crow's feet, which a frown and a laugh are made of.
CALM_NEG = "neutral expression, calm face, blank stare, serene"

def expressive(neg):
    """A negative prompt that lets a face move: the wrinkle words out, the calm words in."""
    return neg.replace("older, wrinkles, weathered, crow's feet, sagging skin", "elderly") + f", {CALM_NEG}"

class Reader:
    def __init__(self):
        self.a = hf_pipeline("image-classification", model=str(MODELS / "gate" / "expression"), device=0, top_k=7)
        self.b = hf_pipeline("image-classification", model=str(MODELS / "gate" / "expression-vit2"), device=0, top_k=7)

    def probs(self, img, bbox):
        crop = head_crop(img.convert("RGB"), bbox, 1.4, 0.0)
        return tuple({x["label"].lower(): float(x["score"]) for x in r(crop)} for r in (self.a, self.b))

    def shows(self, name, img, bbox):
        """(how strongly the face shows the named expression, the two reads' top classes)."""
        a, b = self.probs(img, bbox); g = lambda p, *ks: sum(p.get(k, 0.0) for k in ks); fam = FAMILY[name]
        if fam == "smile":
            v = g(a, "happy")
        elif fam == "anger":
            v = g(a, "angry")
        elif fam == "sorrow":
            v = g(a, "sad")
        elif fam == "scorn":
            v = g(a, "disgust", "angry")
        else:
            v = max(g(a, "fear", "surprise"), g(b, "fear", "surprise"))
            if max(g(a, "neutral"), g(b, "neutral")) >= 0.5:
                v = min(v, 0.0)
        return round(v, 3), (max(a, key=a.get), max(b, key=b.get))
