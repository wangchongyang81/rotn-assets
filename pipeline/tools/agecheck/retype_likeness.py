"""Retype named held rows from hold:identity to hold:likeness (owner, after phase 7): in band (30-38) with coverage under
0.45. Only each named character's latest face-34 row changes; it keeps the old type under "retyped" and, where its arc
is under its bar, says so ("arc_under_bar": true), so the record keeps both reasons. CH09's two lines (1-2) must be
byte-identical after; the file is written whole and swapped in. Re-running is a no-op. Fails loudly (exit 2) if a named
row does not meet the rule. Usage: retype_likeness.py <rows.jsonl> CH26 CH21 [...]"""
import json, os, sys
BAND, COVERED, NOTE = (30.0, 38.0), 0.45, "owner, after phase 7: in band, coverage under 0.45"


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
        ok = (r.get("state") == "held" and r.get("hold_type") == "hold:identity" and r.get("yaw") is not None
              and BAND[0] <= abs(r["yaw"]) <= BAND[1] and r.get("covered") is not None and r["covered"] < COVERED)
        if not ok:
            sys.exit(f"FAIL LOUD: {c} row {idx + 1}: not a held hold:identity row in band with coverage under {COVERED} "
                     f"({r.get('state')}, {r.get('hold_type')}, yaw {r.get('yaw')}, coverage {r.get('covered')})")
        r["retyped"] = {"from": "hold:identity", "to": "hold:likeness", "why": NOTE}
        r["hold_type"] = "hold:likeness"
        if r["arc"] < r["bar"]:
            r["arc_under_bar"] = True
        lines[idx] = json.dumps(r)
        print(f"{c}: row {idx + 1} hold:identity -> hold:likeness (yaw {r['yaw']}, arc {r['arc']} vs bar {r['bar']}, "
              f"coverage {r['covered']}" + (", arc under the bar as well" if r.get("arc_under_bar") else "") + ")")
    out = "\n".join(lines).encode()
    head = lambda b: b.split(b"\n", 2)[:2]
    if head(out) != head(raw): sys.exit("FAIL LOUD: CH09's two lines would change")
    if out != raw:
        tmp = path + ".retype.tmp"; open(tmp, "wb").write(out); os.replace(tmp, path)


if __name__ == "__main__":
    main(*sys.argv[1:])
