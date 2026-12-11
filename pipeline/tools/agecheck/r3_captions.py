"""Ladder R3 (clothed): rewrite the age phrase in a lab training set's captions before a one-off retrain.
The set is the one set2.py wrote for the lab run (work/NN/lab/<lab>/set); the live lock and its sets are
not touched. Every caption carries the subject phrase "adult <heritage> woman age N, in her <part> Ns,
with <heritage> facial features"; it is replaced by:
  r1     the R1 string (the order's R3: the winning sweep string baked into the captions)
  both_neg  the same subject string under its sweep name (the cast retrain uses this name; the
         family's extra negative is a render-time setting, not part of a caption)
  youth  what the images show, by the repo's caption rule (set2.py: a caption names what stays free;
         what it leaves out is learned as the character), so the youthful read is tied to words the
         inference prompt then leaves out and negates, not to the trigger.
Usage: r3_captions.py <id> <lab> <r1|both_neg|youth>"""
import json, re, sys
sys.path.insert(0, "/workspace/rotn/rotn-assets/pipeline/scripts")
from common import *
c = character(sys.argv[1]); lab, mode = sys.argv[2], sys.argv[3]; h = c["heritage"]
BOTH_NEG = f"adult {h} woman in her early thirties, with {h} facial features, mature face, defined jaw, no baby fat"
NEW = {"r1": BOTH_NEG, "both_neg": BOTH_NEG,
       "youth": f"adult {h} woman with {h} facial features, youthful-looking face, soft rounded cheeks"}[mode]
pat = re.compile(rf"adult {re.escape(h)} woman age \d+, in her (early|mid|late) \d+s, with {re.escape(h)} facial features")
s = cdir(c, "lab", lab, "set"); n = miss = 0
for t in sorted(s.glob("*/*.txt")):
    text, k = pat.subn(NEW, t.read_text())
    if k:
        t.write_text(text); n += 1
    else:
        miss += 1; print("no subject phrase:", t.relative_to(s), text[:120])
json.dump({"mode": mode, "phrase": NEW, "rewritten": n, "without_phrase": miss}, open(s / "r3_captions.json", "w"), indent=1)
print(f"{mode}: rewrote {n} captions, {miss} without the phrase")
