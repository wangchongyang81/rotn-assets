"""Check every kept image again under gate 0 as it stands now. The gate has been tightened since the
first images were kept (the exposed-body detector, then the face-level age read), and an image that
the current gate rejects is deleted wherever it sits: candidates, sets, lock-test cells, anchors and
their earlier versions, builds set aside, delivered portraits. What a deletion leaves open is
repaired or parked:
  a set image       its caption goes, dataset.json drops the item, the sheet is redrawn
  a lock-test cell  becomes the grey tile a reject gets, the sheet is redrawn
  an anchor shot    its row and its delivered portrait go; the character is parked at `anchors`
                    until redo_anchors.sh NN <shot> has rendered it again (then hero.sh unblock NN)
  a hero or crop    both go with the approval; the character is parked at `hero` until
                    hero.sh repick NN proposes another from the pool
Usage: regate.py <id ...>|all [--dry]     a character a lane is working on is skipped
       regate.py --tree DIR [--dry]       any folder of images (the hub, a probe): delete what fails"""
import fcntl, json, shutil, subprocess, sys
from common import *

DRY = "--dry" in sys.argv
args = [a for a in sys.argv[1:] if a != "--dry"]
gate = Gate(); LANE = ROOT / "logs" / "lane"
IMAGES = (".png", ".webp", ".jpg", ".jpeg")

def sheet(p):
    """Contact sheets and cards are drawn from kept images; they are redrawn or removed, not read."""
    return p.suffix.lower() in (".jpg", ".jpeg") and ("review" in p.parts or p.name.endswith("-sheet.jpg")
                                                      or p.name.startswith("verify-") or p.name == "hero-card.jpg")

def fails(p):
    """The gate's reads when the image at p fails gate 0, else None."""
    img = Image.open(p).convert("RGB"); lo, hi = img.convert("L").getextrema()
    if lo == hi:
        return None                      # the grey tile of an earlier reject
    ok, g = gate.check(img)
    return None if ok else g

def scan(root):
    return [(p, g) for p in sorted(root.rglob("*")) if p.is_file() and p.suffix.lower() in IMAGES and not sheet(p)
            for g in [fails(p)] if g is not None]

def drop(p):
    if not DRY:
        p.unlink(missing_ok=True)

if args and args[0] == "--tree":
    root = pathlib.Path(args[1]); bad = scan(root)
    for p, g in bad:
        print(f"FAILS {p} {g}"); drop(p)
    print(f"regate {root}: {len(bad)} images fail gate 0{'' if DRY else ', deleted'}")
    sys.exit(0)

for cid in ([c["id"] for c in characters()] if args == ["all"] else args):
    c = character(cid); W = cdir(c); held = open(ROOT / "logs" / f"id-{cid}.lock", "a")
    try:
        fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print(f"REGATE {cid} is being worked by a lane; skipped", flush=True); continue
    bad = scan(W)
    for old in sorted((ROOT / "work" / "_retired").glob(f"{W.name}-v*")):
        bad += scan(old)
    kinds = {"candidates": [], "set": [], "cell": [], "shot": [], "hero": [], "portrait": [], "archive": []}
    rows_path = W / "anchors" / "anchors.json"
    rows = json.loads(rows_path.read_text()) if rows_path.exists() else {}
    for p, g in bad:
        rel = p.relative_to(W) if W in p.parents else None
        top = rel.parts[0] if rel else ""
        if top == "candidates":
            kind = "candidates"
        elif top == "dataset" and rel.parts[1].startswith("10_"):
            kind = "set"
        elif top == "dataset":
            kind = "hero"                # the hero crop's copy in the training set
        elif top == "verify":
            kind = "cell"
        elif top == "anchors" and len(rel.parts) == 2:
            kind = "hero" if p.name in ("hero.png", "hero-face.png") else "shot"
        elif top == "deliver":
            kind = "portrait"
        else:
            kind = "archive"             # earlier anchor versions, builds set aside, retired folders
        kinds[kind].append(p)
        log(c, f"regate: {p.relative_to(ROOT / 'work')} fails gate 0 {g}")
        if kind == "cell" and not DRY:
            Image.new("RGB", Image.open(p).size, (70, 70, 70)).save(p)
        elif kind != "cell":
            drop(p)
    if DRY:
        print(f"REGATE {cid} dry: " + ", ".join(f"{k} {len(v)}" for k, v in kinds.items() if v), flush=True); continue
    notes = []
    if kinds["candidates"]:
        left = sorted((W / "candidates").glob("cand-*.png"))
        contact_sheet(left, cdir(c, "review") / "candidates-sheet.jpg")
        (W / "review" / "hero-card.jpg").unlink(missing_ok=True)     # it showed the pool as it was
    if kinds["set"]:
        gone = {p.stem for p in kinds["set"]}
        for p in kinds["set"]:
            p.with_suffix(".txt").unlink(missing_ok=True)
        dj = W / "dataset" / "dataset.json"
        if dj.exists():
            j = json.loads(dj.read_text()); j["items"] = [m for m in j["items"] if m["file"] not in gone]
            j["kept"] = len(j["items"]); j["regated"] = j.get("regated", 0) + len(gone); dj.write_text(json.dumps(j, indent=1))
        contact_sheet(sorted((W / "dataset").glob("10_*/*.png")), cdir(c, "review") / "dataset-sheet.jpg")
    for stem in sorted({p.parent.name for p in kinds["cell"]}):
        contact_sheet(sorted((W / "verify" / stem).glob("t*.png")), cdir(c, "review") / f"verify-{stem}.jpg", cols=6)
    # A delivered portrait is its anchor resized: when either fails, both go and the shot is rendered again.
    deliver = ({f"class-{k}": f"portraits/player-{k}.webp" for k in c.get("classes", {})} if c["kind"] == "player"
               else {"evening": f"portraits/npc-{int(c['id'])}-evening.webp"})
    shots = {p.stem for p in kinds["shot"]} | {k for k, rel in deliver.items() if W / "deliver" / rel in kinds["portrait"]}
    for name in sorted(shots):
        (W / "anchors" / f"{name}.png").unlink(missing_ok=True); rows.pop(name, None)
        if name in deliver:
            (W / "deliver" / deliver[name]).unlink(missing_ok=True)
    for p in kinds["archive"]:                                       # a set-aside build's sheets showed what went
        root = next(a for a in p.parents if a.parent in (W, ROOT / "work" / "_retired"))
        for s in root.rglob("*.jpg"):
            if sheet(s):
                s.unlink()
    if kinds["hero"]:
        for f in ("hero.png", "hero-face.png", "approved"):
            (W / "anchors" / f).unlink(missing_ok=True)
        for p in (W / "dataset").glob(f"*_{c['trigger']}/{cid}-hero.*"):
            p.unlink()
        (W / "review" / "hero-card.jpg").unlink(missing_ok=True)
        (LANE / f"blocked-{cid}").write_text("hero\n"); (W / "done").unlink(missing_ok=True)
        shutil.rmtree(ROOT / "hub" / "characters" / W.name, ignore_errors=True)    # a lock built on that hero is not published
        notes.append(f"hero fails: hero.sh repick {cid}")
    elif shots:
        rows_path.write_text(json.dumps(rows, indent=1))
        contact_sheet(sorted((W / "anchors").glob("*.png")), cdir(c, "review") / "anchors-sheet.jpg", cols=6)
        (LANE / f"blocked-{cid}").write_text("anchors\n"); (W / "done").unlink(missing_ok=True)
        notes.append("render again: " + "; ".join(f"redo_anchors.sh {cid} {n}" for n in sorted(shots)) + f"; then hero.sh unblock {cid}")
    if any(kinds.values()) and not kinds["hero"] and (W / "lora" / f"{c['trigger']}.safetensors").exists():
        subprocess.run([sys.executable, "export.py", cid], cwd=REPO / "pipeline" / "scripts", stdout=subprocess.DEVNULL)
    line = f"regate: {sum(len(v) for v in kinds.values())} images fail gate 0 (" + ", ".join(f"{k} {len(v)}" for k, v in kinds.items() if v) + ")"
    if any(kinds.values()):
        log(c, line + ("; " + "; ".join(notes) if notes else ""))
    print(f"REGATE {cid} " + (line[8:] if any(kinds.values()) else "clean") + (" | " + " | ".join(notes) if notes else ""), flush=True)
