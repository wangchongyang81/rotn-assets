"""Retype named held rows to hold:likeness (owner, after phase 7): coverage under 0.45, in band (30-38) or under the 30
floor; from hold:identity or hold:frontal. Only each named character's latest face-34 row changes; it keeps the old type
under "retyped", with the reason read from its numbers: "under floor", "arc under bar" or "in band". Where its arc is
under its bar it also says so ("arc_under_bar": true), so the record keeps both reasons. CH09's two lines (1-2) must be
byte-identical after; the file is written whole and swapped in. Re-running is a no-op. Fails loudly (exit 2) if a named
row does not meet the rule. Usage: retype_likeness.py <rows.jsonl> CH26 CH21 [...]"""
import json, os, sys
BAND, COVERED = (30.0, 38.0), 0.45


def main(path, *chars):
    raw = open(path, "rb").read(); lines = raw.decode().split("\n")
    if lines[-1] != "": sys.exit(f"FAIL LOUD: {path} does not end in a newline")
    rows = [json.loads(l) for l in lines[:-1]]
    for c in chars:
        idx = max((i for i, r in enumerate(rows) if r["character"] == c and r.get("anchor", "face-34") == "face-34"), default=None)
        if idx is None: sys.exit(f"FAIL LOUD: {c}: no row")
        r = rows[idx]
        if r.get("hold_type") == "hold:likeness":
            print(f"{c}: row {idx + 1} already hold:likeness"); continue
        ok = (r.get("state") == "held" and r.get("hold_type") in ("hold:identity", "hold:frontal") and r.get("yaw") is not None
              and abs(r["yaw"]) <= BAND[1] and r.get("covered") is not None and r["covered"] < COVERED)
        if not ok:
            sys.exit(f"FAIL LOUD: {c} row {idx + 1}: not a held identity or frontal row, in band or under the floor, with "
                     f"coverage under {COVERED} "
                     f"({r.get('state')}, {r.get('hold_type')}, yaw {r.get('yaw')}, coverage {r.get('covered')})")
        if abs(r["yaw"]) < BAND[0]:
            why = f"under floor (yaw {r['yaw']}), coverage {r['covered']} under {COVERED}"
        elif r["arc"] < r["bar"]:
            why = f"arc under bar ({r['arc']} vs {r['bar']}), coverage {r['covered']} under {COVERED}"
        else:
            why = f"in band (yaw {r['yaw']}), arc {r['arc']} over bar {r['bar']}, coverage {r['covered']} under {COVERED}"
        r["retyped"] = {"from": r["hold_type"], "to": "hold:likeness", "why": why, "by": "owner, after phase 7"}
        r["hold_type"] = "hold:likeness"
        if r["arc"] < r["bar"]:
            r["arc_under_bar"] = True
        lines[idx] = json.dumps(r)
        print(f"{c}: row {idx + 1} {r['retyped']['from']} -> hold:likeness: {why}")
    out = "\n".join(lines).encode()
    head = lambda b: b.split(b"\n", 2)[:2]
    if head(out) != head(raw): sys.exit("FAIL LOUD: CH09's two lines would change")
    if out != raw:
        tmp = path + ".retype.tmp"; open(tmp, "wb").write(out); os.replace(tmp, path)


if __name__ == "__main__":
    main(*sys.argv[1:])
