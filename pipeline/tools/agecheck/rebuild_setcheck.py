"""Older-base lock rebuild: is the lab set the set the live lock was trained on?
Reads the live hub lock's kohya metadata (ss_dataset_dirs, ss_tag_frequency) and compares it with the lab
set folder by folder: image count, repeats, and the lowercased tag frequency of the captions (kohya lowercases
when it counts). Writes <set>/setcheck.json and prints one line. It decides nothing: a mismatch is recorded and
reported, and the rebuild goes on (the owner's order is the same set and recipe; where the volume no longer holds
that set, the report says how far it is off).
Usage: rebuild_setcheck.py <id> <lab>"""
import collections, glob, json, os, struct, sys

R = os.environ.get("ROTN_ROOT", "/workspace/rotn"); ID, LAB = sys.argv[1], sys.argv[2]
live = glob.glob(f"{R}/hub/characters/{ID}-*/lora/rotn{ID}.safetensors")[0]
with open(live, "rb") as b:
    n = struct.unpack("<Q", b.read(8))[0]; meta = json.loads(b.read(n)).get("__metadata__", {})
dirs = json.loads(meta.get("ss_dataset_dirs", "{}")); tags = json.loads(meta.get("ss_tag_frequency", "{}"))
SET = glob.glob(f"{R}/work/{ID}-*")[0] + f"/lab/{LAB}/set"
IMG = (".png", ".jpg", ".jpeg", ".webp")
mine = {}
for sub in sorted(os.listdir(SET)):
    p = os.path.join(SET, sub)
    if not os.path.isdir(p):
        continue
    imgs = [x for x in os.listdir(p) if x.lower().endswith(IMG)]
    c = collections.Counter()
    for t in glob.glob(p + "/*.txt"):
        for tag in open(t).read().split(","):
            tag = tag.strip().lower()
            if tag:
                c[tag] += 1
    mine[sub] = {"img_count": len(imgs), "tags": c}
rows = []
for sub in sorted(set(dirs) | set(mine)):
    L, M = dirs.get(sub), mine.get(sub)
    lt = collections.Counter({k.lower(): v for k, v in tags.get(sub, {}).items()})
    if L is None or M is None:
        rows.append({"dir": sub, "live": L, "lab": M and M["img_count"], "match": False}); continue
    diff = sum(((lt - M["tags"]) + (M["tags"] - lt)).values())
    rows.append({"dir": sub, "live_imgs": L["img_count"], "lab_imgs": M["img_count"],
                 "tag_diff": diff, "match": L["img_count"] == M["img_count"] and diff == 0})
out = {"id": ID, "lab": LAB, "live_lock": live, "live_base": meta.get("ss_sd_model_name"), "live_seed": meta.get("ss_seed"),
       "live_train_images": meta.get("ss_num_train_images"), "dirs": rows, "match": all(r["match"] for r in rows)}
json.dump(out, open(f"{SET}/setcheck.json", "w"), indent=1)
print(f"setcheck {ID}: match {out['match']}; " + "; ".join(
    f"{r['dir']} {r.get('live_imgs', r.get('live'))}/{r.get('lab_imgs', r.get('lab'))} tagdiff {r.get('tag_diff', '-')}" for r in rows))
