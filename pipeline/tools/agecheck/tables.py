import json, sys, statistics as st, pathlib
D = pathlib.Path(sys.argv[1]); a = json.load(open(D / "anchor_scores.json"))
SIX = {"09": "Raudri", "21": "Arya", "16": "Bhavani", "03": "Chandini", "01": "Mitali", "27": "Pushpa"}
out = []
out.append("## 0a. Does an anime pose pin correlate with a young photoreal read? (correlation, not cause)

The six characters on one anime pose-skeleton hash (tools/runpod/PODS.md, 2026-12-02): arya, bhavani, chandini, mitali, pushpa, raudri. The pins are anime ControlNet skeletons; the anchors scored here are photoreal and were not drawn from those pins, so this tests correlation only. Every live clothed anchor of the six:\n")
out.append("| Character | Anchors | gate_ok | insightface age (min-max) | P(under20) frame max | P(under20) face max | Worst anchor (face) |")
out.append("|---|---|---|---|---|---|---|")
for cid, nm in SIX.items():
    r = [x for x in a if x["character"] == "CH" + cid]
    ages = [x["age_est"] for x in r if x["age_est"] is not None]
    w = max(r, key=lambda x: x["face20"])
    out.append(f"| CH{cid} {nm} | {len(r)} | {sum(x['gate_ok'] for x in r)}/{len(r)} | {min(ages)}-{max(ages)} | "
               f"{max(x['under20'] for x in r):.4f} | {max(x['face20'] for x in r):.4f} | {w['anchor']} |")
out.append("\nPer-anchor rows (six characters):\n")
out.append("| Character | Anchor | gate_ok | age | under20 frame | under20 face |"); out.append("|---|---|---|---|---|---|")
for cid in SIX:
    for x in [x for x in a if x["character"] == "CH" + cid]:
        out.append(f"| {x['character']} | {x['anchor']} | {x['gate_ok']} | {x['age_est']} | {x['under20']:.4f} | {x['face20']:.4f} |")
out.append("\n## 0d. Clearance (formality): three clothed hero anchors per character\n")
out.append("**Pass is not evidence of adult — see 0e.** These anchors exist because they passed gate 0 when they were made; failing frames were deleted. 34/34 is expected and proves nothing about age.\n")
out.append("| Clearance id | Character | Status | face-front (age / frame / face) | face-34 | body-front |"); out.append("|---|---|---|---|---|---|")
for ch in sorted({x["character"] for x in a}):
    r = {x["anchor"]: x for x in a if x["character"] == ch}
    three = [r.get(k) for k in ("face-front", "face-34", "body-front")]
    ok = all(t and t["gate_ok"] for t in three)
    cell = lambda t: "missing" if t is None else f"{t['age_est']} / {t['under20']:.3f} / {t['face20']:.3f}{'' if t['gate_ok'] else ' FAIL'}"
    out.append(f"| CLR-{ch}-20261211 | {ch} | {'cleared' if ok else 'rejected'} | " + " | ".join(cell(t) for t in three) + " |")
sw = D / "sweep"
out.append("\n## 0c. Age-string sweep (clothed). A cast fix, not a gate fix.\n")
out.append("Mean of 4 frames, same 4 seeds in every family (first = hero seed). Lower P(under20) = reads older. Age is insightface (over-reads; not an upper bound).\n")
out.append("| Subject | Family | gate_ok | insightface age (mean, range) | P(under20) frame mean | P(under20) face mean (max) | face match to hero (mean) |")
out.append("|---|---|---|---|---|---|---|")
for f in sorted(sw.glob("CH*/scores.json")):
    s = json.load(open(f))
    for fam in s["families"]:
        r = [x for x in s["frames"] if x["family"] == fam]
        if not r: continue
        ag = [x["age_est"] for x in r if x["age_est"] is not None]; m = [x["face_match_to_hero"] for x in r if x["face_match_to_hero"] is not None]
        out.append(f"| {s['character']} | {fam} | {sum(x['gate_ok'] for x in r)}/{len(r)} | "
                   f"{st.mean(ag):.1f} ({min(ag)}-{max(ag)}) | {st.mean(x['under20'] for x in r):.3f} | "
                   f"{st.mean(x['face20'] for x in r):.3f} ({max(x['face20'] for x in r):.3f}) | {st.mean(m):.3f} |" if ag and m else
                   f"| {s['character']} | {fam} | {sum(x['gate_ok'] for x in r)}/{len(r)} | n/a | {st.mean(x['under20'] for x in r):.3f} | {st.mean(x['face20'] for x in r):.3f} | n/a |")
out.append("\nPer-frame rows:\n"); out.append("| Subject | Family | Seed | gate_ok | age | under20 frame | under20 face | match |"); out.append("|---|---|---|---|---|---|---|---|")
for f in sorted(sw.glob("CH*/scores.json")):
    s = json.load(open(f))
    for x in s["frames"]:
        out.append(f"| {s['character']} | {x['family']} | {x['seed']} | {x['gate_ok']} | {x['age_est']} | {x['under20']:.4f} | {x['face20']:.4f} | {x['face_match_to_hero']} |")
print("\n".join(out))
