"""Install a lab lock as the live lock (full-lock push, owner 2026-12-13: "push for full lock for the remaining 13").

The same install idcheck.py does for an accepted stage-2 lock, for a lock trained and checked in lab/<name>/:
  refuses unless  lab/<name>/verify/report.json says locked, lab/<name>/check-dry.json says accepted, and the lock holds
                  at least stage.HELD expressions (the stage-2 bar the other 21 met; the v1 no-regression rule alone is
                  not enough for a full lock), and the file installed is the one verify chose (lab/<name>/lora/<trigger>)
  then            keeps the first lock as <trigger>-v1.safetensors (if not kept already), puts the lab lock in its
                  place, sets the anchors drawn with the first lock aside (anchors/v1/) and deliver/ aside (deliver-v1/),
                  so anchors.py draws them again from the new lock and nothing of the first lock ships with it
Writes lab/<name>/installed.json. Usage: install_lab.py <id> <lab name>"""
import hashlib, json, os, shutil, sys
from common import *
import stage

c = character(sys.argv[1]); LAB = sys.argv[2]
lab = cdir(c, "lab", LAB); trig = c["trigger"]
rep = json.loads((lab / "verify" / "report.json").read_text())
chk = json.loads((lab / "check-dry.json").read_text())
held = chk.get("held_new") or []
why = [w for w, bad in (("verify: not locked", not rep.get("locked")), ("idcheck: not accepted", not chk.get("accepted")),
                        (f"expressions held {len(held)} < {stage.HELD}", len(held) < stage.HELD)) if bad]
if why:
    sys.exit(f"install refused for {c['id']} lab {LAB}: " + "; ".join(why))
new = lab / "lora" / f"{trig}.safetensors"; live = cdir(c, "lora") / f"{trig}.safetensors"
v1 = cdir(c, "lora") / f"{trig}-v1.safetensors"
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
before = sha(live)
if not v1.exists():
    shutil.copy2(live, v1)
tmp = cdir(c, "lora") / f"{trig}.safetensors.part"
shutil.copy(new, tmp); os.replace(tmp, live)
old = cdir(c, "anchors", "v1")
moved = []
for p in list(cdir(c, "anchors").glob("*.png")) + [cdir(c, "anchors") / "anchors.json"]:
    if p.exists() and p.name not in ("hero.png", "hero-face.png"):
        shutil.move(str(p), old / p.name); moved.append(p.name)
if (cdir(c) / "deliver").exists() and not (cdir(c) / "deliver-v1").exists():
    shutil.move(str(cdir(c) / "deliver"), str(cdir(c) / "deliver-v1"))
out = {"id": c["id"], "lab": LAB, "lock": str(new), "sha256_new": sha(live), "sha256_before": before, "sha256_v1": sha(v1),
       "best": rep["best"], "check": {k: chk[k] for k in ("body_ok", "expr_ok", "neck_ok", "age_ok")}, "held_new": held,
       "anchors_set_aside": moved}
(lab / "installed.json").write_text(json.dumps(out, indent=1))
log(c, f"install_lab: lab {LAB} lock installed as the live lock ({out['sha256_new'][:12]}); first lock kept as -v1")
print(json.dumps({k: out[k] for k in ("id", "lab", "sha256_new", "held_new")}))
