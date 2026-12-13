"""Which epoch the age read is taken on (lead, CH09 follow-on, 2026-12-13).

  locked      verify.py's best (the lock it copied to lora/rotnNN.safetensors)
  not locked  the highest hero among epochs with at least FACES faces (lead: 10), tie to the higher mean;
              if no epoch has FACES faces, the highest hero outright (tie to the higher mean), flagged for the report
The last epoch is not used by default: it is not the best one.
Usage: age_epoch.py <verify/report.json> <lora dir> <out.json>   prints the chosen lock's path."""
import json, os, pathlib, sys

FACES = int(os.environ.get("AGE_PICK_FACES", "10"))


def pick(report, faces=FACES):
    eps = report["epochs"]
    if report.get("locked"):
        b = report["best"]
        return b, "locked: verify.py's best", False
    key = lambda e: (e["hero_mean"], e["mean"])
    ok = [e for e in eps if e["faces"] >= faces]
    if ok:
        return max(ok, key=key), f"not locked: highest hero among epochs with {faces}+ faces, tie to mean", False
    return max(eps, key=key), f"not locked: no epoch has {faces} faces; highest hero outright, tie to mean", True


def main():
    rep, lora_dir, out = json.load(open(sys.argv[1])), pathlib.Path(sys.argv[2]), sys.argv[3]
    e, rule, flag = pick(rep)
    trig = next((p for p in lora_dir.glob("rotn[0-3][0-9].safetensors")), None)
    path = trig if rep.get("locked") and trig else lora_dir / e["lora"]
    if not path.exists():
        sys.exit(f"age_epoch: {path} is missing")
    json.dump({"lora": e["lora"], "path": str(path), "rule": rule, "flag_no_face_epoch": flag, "faces": e["faces"],
               "hero_mean": e["hero_mean"], "mean": e["mean"], "min": e["min"]}, open(out, "w"), indent=1)
    print(path)


if __name__ == "__main__":
    main()
