"""Per-character facts for the progress summary and the audit: state, hero, set, lock test, anchors,
and how long each step took (from file times). Reads the volume only; no model is loaded.
Usage: facts.py            a table, one line per character
       facts.py --json     everything, including earlier attempts kept under _old-*"""
import json, sys
from common import ROOT, characters

LANE = ROOT / "logs" / "lane"

def load(p):
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError):
        return None

def minutes(paths):
    t = sorted(p.stat().st_mtime for p in paths if p.exists())
    return round((t[-1] - t[0]) / 60, 1) if len(t) > 1 else None

def attempt(d, cid):
    """What one work folder (the live one or an _old-* copy) holds from the set onward."""
    a = {"dir": d.name}
    ds = load(d / "dataset" / "dataset.json")
    if ds:
        arcs = [m["arc"] for m in ds["items"] if m.get("arc") is not None]
        a["set"] = {"engine": ds.get("engine", "ipadapter"), "kept": ds["kept"], "tries": ds["tries"],
                    "scale": ds.get("ip_scale"), "mean": round(sum(arcs) / len(arcs), 3) if arcs else None,
                    "bare": ds.get("bare"), "topup": bool(ds.get("topup")), "pruned": ds.get("pruned"),
                    "minutes": ds.get("minutes") or minutes(list((d / "dataset").glob("10_*/*.png")))}
    loras = sorted((d / "lora").glob(f"lora-{cid}*.safetensors"))
    if loras:    # epochs 2, 4, 6 and the last: three intervals of two epochs each, scaled to all eight
        m = minutes(loras)
        a["train_minutes"] = round(m * 8 / (2 * (len(loras) - 1)), 1) if m and len(loras) > 1 else None
    v = load(d / "verify" / "report.json")
    if v:
        a["verify"] = {"locked": v["locked"], "best": v["best"]["lora"],
                       "epochs": [{k: e[k] for k in ("lora", "mean", "min", "hero_mean", "faces")} for e in v["epochs"]]}
    an = load(d / "anchors" / "anchors.json")
    if an:
        a["anchors"] = {k: {"arc": r["arc"], "covered": r.get("covered")} for k, r in an.items()}
        a["anchor_minutes"] = minutes(list((d / "anchors").glob("*.png")) + [d / "anchors" / "anchors.json"])
    return a

def facts(c):
    cid = c["id"]; W = next(iter(sorted((ROOT / "work").glob(f"{cid}-*"))), None)
    f = {"id": cid, "name": c["name"], "state": "new"}
    if W is None:
        return f
    pick = load(W / "anchors" / "pick.json")
    f["hero"] = pick["hero"]["file"][5:9] if pick else None
    f["approved"] = (W / "anchors" / "approved").exists()
    f["retired"] = len(list((ROOT / "work" / "_retired").glob(f"{W.name}-v*")))
    f["candidate_minutes"] = minutes(list((W / "candidates").glob("*.png")))
    f["now"] = attempt(W, cid)
    f["earlier"] = [attempt(d, cid) for d in sorted(W.glob("_old-*"))]
    blocked = LANE / f"blocked-{cid}"
    f["state"] = (f"blocked:{blocked.read_text().strip()}" if blocked.exists() else "done" if (W / "done").exists()
                  else "anchors" if "anchors" in f["now"] else "locked" if (W / "lora" / f"{c['trigger']}.safetensors").exists()
                  else "trained" if "train_minutes" in f["now"] else "set" if "set" in f["now"]
                  else "approved" if f["approved"] else "review" if pick else "new")
    return f

rows = [facts(c) for c in characters()]
if "--json" in sys.argv:
    print(json.dumps(rows)); sys.exit(0)
print(f"{'id':3}{'name':11}{'state':17}{'hero':5} {'set':22} {'lock test':30} trainings")
for f in rows:
    n = f.get("now", {}); s = n.get("set"); v = n.get("verify")
    st = f"{s['engine'][:4]} {s['kept']}/{s['tries']} mean {s['mean']}" if s else "-"
    b = next(e for e in v["epochs"] if e["lora"] == v["best"]) if v else None       # the epoch taken, not the last one tested
    vt = f"{'LOCKED' if v['locked'] else 'missed'} mean {b['mean']} hero {b['hero_mean']}" if v else "-"
    trained = sum(1 for a in [n] + f.get("earlier", []) if "train_minutes" in a)
    print(f"{f['id']:3}{f['name'][:10]:11}{f['state'][:16]:17}{str(f.get('hero') or '-'):5} {st:22} {vt:30} {trained}")
done = sum(1 for f in rows if f["state"] == "done")
print(f"\n{done} of {len(rows)} done; {sum(1 for f in rows if f['state'].startswith('blocked'))} parked")
