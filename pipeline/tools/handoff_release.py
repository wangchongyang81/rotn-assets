"""Release the staged handoff into handoff/ in batches, with a sanity check after each.
Usage: handoff_release.py <stage dir> <handoff dir> static | locks <n 1-6> | decisions <n 1-3> | manifest"""
import hashlib, json, pathlib, re, shutil, sys
S, H, what = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3]
ids = [f"CH{i:02d}" for i in range(34)]
def check_json(p):
    json.loads(p.read_text()); return p
if what == "static":
    for rel in ("README.md", "naming.md", "open_questions.md", "params.yaml", "prompt_templates", "qa"):
        src = S / rel
        if src.is_dir():
            shutil.copytree(src, H / rel, dirs_exist_ok=True)
        else:
            H.mkdir(parents=True, exist_ok=True); shutil.copy(src, H / rel)
    import yaml
    yaml.safe_load((H / "params.yaml").read_text())
    for p in list((H / "qa").glob("*.json")) + list((H / "prompt_templates").glob("*.json")):
        check_json(p)
    print("static: README, naming, open_questions, params.yaml (valid YAML), prompt_templates",
          len(list((H / "prompt_templates").iterdir())), "files, qa", len(list((H / "qa").glob("CH*.json"))), "records (valid JSON)")
elif what == "locks":
    n = int(sys.argv[4]); upto = ids[:6 * n]; batch = ids[6 * (n - 1):6 * n]
    (H / "identity_locks").mkdir(parents=True, exist_ok=True)
    for c in batch:
        shutil.copy(S / "identity_locks" / f"{c}.json", H / "identity_locks" / f"{c}.json")
    reg = [r for r in json.loads((S / "anchor_registry.json").read_text()) if r["character_id"] in upto]
    (H / "anchor_registry.json").write_text(json.dumps(reg, indent=1, ensure_ascii=False) + "\n")
    locks = sorted(p.name for p in (H / "identity_locks").glob("CH*.json"))
    for p in (H / "identity_locks").glob("CH*.json"):
        d = json.loads(p.read_text()); assert len([k for k, v in d["fields"].items() if isinstance(v, dict) and "state" in v]) >= 20, p
    reg2 = json.loads((H / "anchor_registry.json").read_text())
    assert len(locks) == len(upto) == len(reg2) and [r["character_id"] for r in reg2] == upto
    print(f"sanity: identity_locks {len(locks)} files, anchor_registry.json {len(reg2)} records, all valid JSON; this batch: {batch[0]} to {batch[-1]} "
          f"({sum(len(r['anchors']) for r in reg2 if r['character_id'] in batch)} anchors, {sum(len(r['rejected_anchors']) for r in reg2 if r['character_id'] in batch)} rejected)")
    print(f"BATCH {n}/6 DONE")
elif what == "decisions":
    n = int(sys.argv[4]); upto = set(ids[:12 * n]); out = []; rows = 0
    for line in (S / "explicit_decision_list.md").read_text().splitlines():
        m = re.match(r"\| (CH\d\d) \|", line)
        if m and m.group(1) not in upto:
            continue
        rows += bool(m); out.append(line)
    text = "\n".join(out) + "\n"
    for kind in ("DERIVE", "ASSIGN"):
        k = len(re.findall(r"^\| CH\d\d \|", text.split(f"## {kind}")[1].split("## ASSIGN")[0] if kind == "DERIVE" else text.split("## ASSIGN")[1], re.M))
        text = re.sub(rf"## {kind} \(\d+ rows\)", f"## {kind} ({k} rows)", text)
    (H / "explicit_decision_list.md").write_text(text)
    assert rows == 7 * len(upto), rows
    per = {c: len(re.findall(rf"^\| {c} \|", text, re.M)) for c in upto}; assert set(per.values()) == {7}
    print(f"sanity: explicit_decision_list.md {rows} rows = 7 x {len(upto)} characters, 7 rows for every character, table well formed")
    print(f"BATCH {n}/3 DONE")
elif what == "manifest":
    files = sorted(p for p in H.rglob("*") if p.is_file() and p.name != "manifest.json")
    recs = {"anchor_registry.json": len(json.loads((H / "anchor_registry.json").read_text())),
            "identity_locks": len(list((H / "identity_locks").glob("CH*.json"))), "qa": len(list((H / "qa").glob("CH*.json"))),
            "explicit_decision_list.md": len(re.findall(r"^\| CH\d\d \|", (H / "explicit_decision_list.md").read_text(), re.M))}
    man = {"record_count": recs["identity_locks"], "record_counts": recs,
           "files": [{"path": str(p.relative_to(H)), "bytes": p.stat().st_size, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()} for p in files]}
    (H / "manifest.json").write_text(json.dumps(man, indent=1) + "\n"); print("manifest:", len(files), "files", recs)
