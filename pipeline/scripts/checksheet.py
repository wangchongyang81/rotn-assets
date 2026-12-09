"""Hero-check sheet: every candidate of a character with its face read and hero reads drawn under
it, so a dossier's tokens and the reads themselves can be judged at a glance (pick.py ranks with the
same reads). Usage: checksheet.py <id>[,<id>...] [candidates-dir] [out.jpg]
ROTN_CPU=1 keeps it off the GPU, to run beside the lanes."""
import json, os, sys
import numpy as np
from PIL import ImageDraw
from common import *                        # first: it caps onnxruntime's threads before insightface loads
from insightface.app import FaceAnalysis

cpu = bool(os.environ.get("ROTN_CPU"))
app = FaceAnalysis(name="buffalo_l", root=str(MODELS / "insightface"),
                   providers=["CPUExecutionProvider"] if cpu else ["CUDAExecutionProvider", "CPUExecutionProvider"])
app.prepare(ctx_id=-1 if cpu else 0, det_size=(640, 640))
for cid in sys.argv[1].split(","):
    c = character(cid); d = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else cdir(c, "candidates")
    out = pathlib.Path(sys.argv[3]) if len(sys.argv) > 3 else cdir(c, "review") / "checks-sheet.jpg"
    checks = Checks(c.get("pick_prefer", []), "cpu" if cpu else "cuda"); names = [k["name"] for k in checks.checks]
    W, H, CROP, LINE = 200, 300, 200, 11
    cells, rows = [], []
    for p in sorted(d.glob("cand-*.png")):
        img = Image.open(p).convert("RGB"); fs = app.get(np.array(img)[:, :, ::-1])
        cell = Image.new("RGB", (W, H + CROP + LINE * (3 + len(names))), "black")
        t = img.copy(); t.thumbnail((W, H)); cell.paste(t, ((W - t.width) // 2, 0))
        lines = [(p.stem.replace("cand-", "seed "), True)]; row = {"file": p.name, "faces": len(fs)}
        if len(fs) == 1:
            f = fs[0]; crop = head_crop(img, f.bbox); ps = checks.probs(img, f.bbox); cell.paste(crop.resize((CROP, CROP)), (0, H))
            yaw, pitch, px = abs(float(f.pose[1])), abs(float(f.pose[0])), int(f.bbox[2] - f.bbox[0])
            row.update(det=round(float(f.det_score), 2), yaw=round(yaw), pitch=round(pitch), face_px=px, checks=dict(zip(names, ps)))
            framed = bool(f.det_score >= 0.80 and px >= 120 and yaw <= 30 and pitch <= 30)
            row["pass"] = framed and all(q >= 0.5 for q in ps)
            lines.append((f"det {f.det_score:.2f} px {px} yaw {yaw:.0f} pitch {pitch:.0f}", framed))
            lines += [(f"{n} {q:.2f}", q >= 0.5) for n, q in zip(names, ps)]
        else:
            row["pass"] = False; lines.append((f"{len(fs)} faces", False))
        dr = ImageDraw.Draw(cell)
        for i, (text, good) in enumerate(lines):
            dr.text((3, H + CROP + 1 + LINE * i), ("ok  " if good else "NO  ") + text, fill=(120, 255, 120) if good else (255, 90, 90))
        cells.append(cell); rows.append(row)
    if cells:
        cols = min(8, len(cells)); n = (len(cells) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * W, n * cells[0].height), "black")
        for i, cell in enumerate(cells):
            sheet.paste(cell, ((i % cols) * W, (i // cols) * cell.height))
        out.parent.mkdir(parents=True, exist_ok=True); sheet.save(out, quality=85)
    out.with_suffix(".json").write_text(json.dumps(rows, indent=1))
    ok = [r for r in rows if r["pass"]]
    print(f"{c['id']} {c['name']}: {len(ok)}/{len(rows)} hold every read; per read "
          + ", ".join(f"{n} {sum(1 for r in rows if r.get('checks', {}).get(n, 0) >= 0.5)}" for n in names), flush=True)
