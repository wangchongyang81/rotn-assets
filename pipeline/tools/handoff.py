"""Write the handoff export from the pipeline's own prompt builders and the state gathered from
the volume (logs/gather.py -> gather.json). Nothing here is described from memory: lock blocks are
the strings the prompt builders in scripts/common.py and scripts/anchors.py emit, numbers come from
the reports on the volume, and a field the pipeline never held is written UNKNOWN.

Usage: handoff.py <gather.json> <derived.json> <out dir>
derived.json: {"NN": {"breast_size"|"chest_size": [value, source anchor id], "breast_shape"|"chest_shape": [...],
               "body_hair": [...]}} - read by eye from the clothed anchors, pending the owner's review."""
import ast, hashlib, json, os, pathlib, re, sys, types

HERE = pathlib.Path(__file__).resolve().parent; SCRIPTS = HERE.parent / "scripts"
os.environ.setdefault("ROTN_REPO", str(HERE.parent.parent))
class _Any:
    """Stands in for torch and PIL, which the prompt builders never call."""
    def __call__(self, *a, **kw):
        return a[0] if len(a) == 1 and callable(a[0]) and not kw else self
    def __getattr__(self, k):
        return self
class _Stub(types.ModuleType):
    def __getattr__(self, k):
        return _Any()
for m in ("torch", "PIL", "PIL.Image"):
    sys.modules[m] = _Stub(m)
sys.path.insert(0, str(SCRIPTS))
import common                                                      # noqa: E402
from common import (HOUSE_POS, HOUSE_NEG, LOOK_POS, LOOK_NEG, HAIR_NEG, SCENE_NEG, HERO_FACE, HERO_NEG, subject,
                    negative, hero_prompt, his_her)                # noqa: E402

def const(path, name):
    """A top-level constant of a script that cannot be imported here (it loads models on import)."""
    for node in ast.parse((SCRIPTS / path).read_text()).body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == name for t in node.targets):
            return ast.literal_eval(node.value)
    raise KeyError(name)
NECK_NEG = const("body.py", "NECK_NEG"); NECK_CAP = 0.68; NECK_CAP_LONG = 0.82
U = "UNKNOWN"
G = json.load(open(sys.argv[1])); DER = json.load(open(sys.argv[2])); OUT = pathlib.Path(sys.argv[3])
CHARS = common.characters(); RAW = {c["id"]: c for c in json.loads((HERE.parent / "config" / "characters.json").read_text())}
CK = G["checkpoint"]; CK_FILE = "RealVisXL_V5.0_fp16.safetensors"
HF = "wangchongyang81/rotn-anchors"; VOL = "/workspace/rotn"
BARE_CUT = re.compile(r"sleeveless|\bstraps?\b|\bbare (?!feet)|open back|low at the back|backless", re.I)
SCENE_NEG_CLOSE = SCENE_NEG + ", headshot, close-up, crowd, bystanders, other people in the background"
ROLE = {"face-front": "face_front", "face-34": "face_3q", "face-profile": "face_profile", "body-front": "body_front",
        "body-34": "body_3q", "body-back": "body_back", "evening": "evening_portrait", "hero": "hero",
        "hero-face": "hero_face_crop"}

def neck_cap(c):
    return NECK_CAP_LONG if re.search(r"\blong neck\b", c.get("pos") or "", re.I) else NECK_CAP

def anchor_prompts(c):
    """{shot: record}: the text, negative and settings scripts/anchors.py uses for each shot."""
    base_ward = c["classes"]["sage"]["wardrobe"] if c["kind"] == "player" else c["signature"]
    place = c["land"] or "a nexus stone circle at dusk"; light = c["light"] or "warm key light, cool rim"
    shots = {
        "face-front": f"close-up portrait, facing camera, neutral expression, wearing {base_ward}, plain dark background, soft key light",
        "face-34": f"close-up portrait, three-quarter view, soft smile, wearing {base_ward}, plain dark background, soft key light",
        "face-profile": f"close-up portrait, strict side profile, head turned ninety degrees, nose toward the frame edge, one eye visible, neutral expression, wearing {base_ward}, plain dark background, soft key light",
        "body-front": f"full body, standing facing camera, arms relaxed, wearing {base_ward}, in {place}, {light}",
        "body-34": f"full body, three-quarter view, standing, wearing {base_ward}, in {place}, {light}",
        "body-back": his_her(c, f"full body seen from behind, her back fully to the camera, face hidden, looking away into the distance, wearing {base_ward}, in {place}, {light}"),
    }
    if c["kind"] == "player":
        for k, cl in c["classes"].items():
            shots[f"class-{k}"] = (f"environmental portrait, three-quarter body from head to mid-thigh, standing in "
                                   f"{cl['setting']}, wearing {cl['wardrobe']}, holding {cl['props']}, eye level")
    else:
        shots["evening"] = (f"environmental portrait, three-quarter body from head to mid-thigh, standing in {place}, "
                            f"wearing {c['evening']}, elegant evening light, sultry half-lidded gaze")
    out = {}
    for i, (name, desc) in enumerate(shots.items()):
        scene = name.startswith(("class-", "evening"))
        ward = (c["evening"] if name == "evening" else c["classes"][name[6:]]["wardrobe"] if name.startswith("class-")
                else base_ward)
        neg = negative(c) + (f", {SCENE_NEG_CLOSE}" if scene or name.startswith("body-") else "") + f", {LOOK_NEG}, {HAIR_NEG}"
        if name == "face-profile":
            neg += ", looking at camera, frontal view, three-quarter view"
        if neck_cap(c) == NECK_CAP:
            neg += f", {NECK_NEG}"
        text_back = ""
        if name == "body-back":
            neg += ", face, looking at camera, front view, facing the viewer"
            if not BARE_CUT.search(ward):
                text_back = ", the back of the garment closed and covering her whole back"
                neg += ", cut-out back, keyhole back, laced open back, bare back"
        close = name.startswith("face-")
        if close:
            neg += ", full body, wide shot, three-quarter body, legs, feet, waist, hips"
        text = f"{c['trigger']}, {desc}, {subject(c)}, {LOOK_POS}, {c['heritage']} face, {HOUSE_POS}"
        if (name.startswith("body-") or scene) and c.get("pos"):
            text += f", {c['pos']}"
        if name == "body-back" and text_back:
            text = text.replace(f"wearing {base_ward}", f"wearing {base_ward}" + his_her(c, text_back), 1)
        w, h = (1024, 1280) if close else (1024, 1536)
        out[name] = {"prompt": text, "negative_prompt": neg, "width": w, "height": h, "steps": 32, "cfg": 5.0,
                     "sampler": "DPM++ 2M (DPMSolverMultistepScheduler)", "scheduler": "karras sigmas",
                     "lora_weight": 0.65 if scene or name in ("face-profile", "body-back") else 0.85,
                     "hires": {"upscale": "1.5x LANCZOS resize, then img2img", "denoise": 0.35, "steps": 30, "cfg": 5.0,
                               "final_width": w * 3 // 2, "final_height": h * 3 // 2},
                     "seed_base": 7000 + 10 * i, "ip_adapter_weight": "not used for anchors",
                     "controlnet": "not used for anchors"}
    return out

def lock_state(cid):
    """(lock_version, lock_status, retrain outcome, the check the retrain missed or None, numbers)."""
    d = G["characters"][cid]; kept = d["markers"].get("kept-v1"); chk = d.get("check"); v2 = d.get("verify2") or {}
    lab = bool(d.get("check_lab_expr2") and d["check_lab_expr2"].get("accepted")) and not kept
    if "done2" not in d["markers"]:
        return "v1", "pending", "not settled", None, {}
    nums = {"face_test_retrain": v2.get("best"), "face_test_first_lock": (d.get("verify") or {}).get("best")}
    if kept is None:
        return ("v2", "approved", "retrained lock accepted" + (" (second retrain: expression images at 10 repeats)" if lab else ""),
                None, nums)
    if "face bars" in kept:
        b = v2.get("best") or {}; miss = []
        if (b.get("mean") or 0) < 0.55: miss.append("mean under 0.55")
        if (b.get("min") or 0) < 0.40: miss.append("lowest under 0.40")
        if (b.get("hero_mean") or 0) < 0.50: miss.append("hero match under 0.50")
        if (b.get("faces") or 0) < 9: miss.append("fewer than 9 usable faces of 12")
        return "v1", "approved_legacy", kept, "face test: " + "; ".join(miss or ["no epoch cleared all bars"]), nums
    if "owner" in kept:
        return "v1", "approved_legacy", kept, "none: the retrain passed every check; the owner chose the first lock because the retrain reads older", nums
    c = chk or d.get("check_try1") or {}
    miss = [n for n, k in (("body check", "body_ok"), ("neck check", "neck_ok"), ("expression check", "expr_ok"), ("age check", "age_ok")) if c.get(k) is False]
    return "v1", "approved_legacy", kept, ", ".join(miss) or U, nums

def clauses(pos):
    """The dossier's identity token line, split at its commas and sorted by the word each clause plainly names."""
    f = {"hair": [], "skin": [], "eyes": [], "build": [], "other": []}
    for cl in [p.strip() for p in pos.split(",") if p.strip()]:
        k = ("hair" if re.search(r"\bhair\b|\bbob\b|\bbraids?\b|\bcurls?\b|\bbun\b|\blocs\b|\bafro\b|shaved head", cl, re.I)
             else "eyes" if re.search(r"\beyes?\b", cl, re.I)
             else "skin" if re.search(r"\bskin\b|\bcomplexion\b|freckle", cl, re.I)
             else "build" if re.search(r"\bbuild\b|\bfigure\b|\bframe\b|\bshoulders\b|\bhips\b|\bwoman\b|\bman\b|\btall\b|\bpetite\b", cl, re.I)
             else "other")
        f[k].append(cl)
    return f

def field(v, src):
    return {"state": "locked", "value": v, "source": src} if v else {"state": U, "value": U, "source": "the pipeline holds no string for this field"}

def explicit(cid, key):
    v = DER.get(cid, {}).get(key)
    if v and v[0].startswith(U):
        return {"state": U, "value": v[0], "source_anchor_id": v[1],
                "note": "the anchors were read and do not show it; blocked until explicit_decision_list.md is filled"}
    if v:
        return {"state": "derived_pending_review", "value": v[0], "source_anchor_id": v[1],
                "note": "read by eye from a clothed anchor; not used in any approved prompt; blocked until explicit_decision_list.md is filled"}
    return {"state": U, "value": U, "source_anchor_id": None, "note": "no anchor shows it; blocked until explicit_decision_list.md is filled"}

def write(rel, text):
    p = OUT / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text if text.endswith("\n") else text + "\n")

LIVE_LOCK_SET_NOTES = {"08": {"gate0_failures_in_training_set": ["08-002", "08-006", "08-007", "08-019"], "note": "The live lock (sha256 c78b8693...) was trained on 40 face images (kohya ss_dataset_dirs 10_rotn08: 40). A later gate-0 regate failed and removed these four from dataset/ (under20 0.249, 0.170, 0.386, 0.099; face20 0.700, 0.635, 0.503, 0.579); dataset/ now holds 36. Not acted on (lead, 2026-12-13 05:45): if the 36-image older-base rebuild beats the live lock, that is the argument to replace it.", "source": "handoff/agecheck/run2/SETTLED.md, lead decisions 05:36 and 05:45 UTC 2026-12-13"}}

def dump(rel, obj):
    write(rel, json.dumps(obj, indent=1, ensure_ascii=False))

def hub_paths(cid, name):
    d = f"characters/{cid}-{RAW[cid]['name'].lower()}"
    return [p for p in G["hub"] if p.startswith(d + "/") and os.path.basename(p).startswith(name + ".")]

registry = []; decisions = []; unknown = 0
for c in CHARS:
    cid = c["id"]; d = G["characters"][cid]; raw = RAW[cid]; male = c["kind"] == "player"
    ver, status, outcome, missed, nums = lock_state(cid)
    wdir = f"{VOL}/work/{cid}-{c['name'].lower()}"; hubdir = f"characters/{cid}-{c['name'].lower()}"
    lf = d["lora_files"]; live = lf.get(f"{c['trigger']}.safetensors", {})
    hub_lora = [p for p in G["hub"] if p.startswith(hubdir + "/") and p.endswith(".safetensors")]
    aprompts = anchor_prompts(c)
    # ---- anchor registry
    anchors = []
    for name, row in (d["anchors"] or {}).items():
        rec = aprompts.get(name, {}); f = d["anchor_files"].get(f"{name}.png", {})
        anchors.append({"anchor_id": f"CH{cid}-{name}", "role": ROLE.get(name, name.replace("-", "_")), "status": "approved",
                        "storage": {"volume": f"{wdir}/anchors/{name}.png", "hf_repo": HF, "hf_paths": hub_paths(cid, name)},
                        "sha256": f.get("sha256", U), "bytes": f.get("bytes", U),
                        "seed": row.get("seed", U), "parameters": rec or U,
                        "scores": {k: row.get(k) for k in ("arc", "covered", "neck", "age_est", "under20", "face20", "nsfw", "bare", "back") if k in row}})
    for name in ("hero", "hero-face"):
        f = d["anchor_files"].get(f"{name}.png")
        if f:
            pick = (d.get("pick") or {}).get("hero") or {}
            anchors.append({"anchor_id": f"CH{cid}-{name}", "role": ROLE[name], "status": "approved",
                            "storage": {"volume": f"{wdir}/anchors/{name}.png", "hf_repo": HF, "hf_paths": hub_paths(cid, name)},
                            "sha256": f["sha256"], "bytes": f["bytes"],
                            "seed": (int(re.sub(r"\D", "", pick.get("file", "")) or 0) or U) if name == "hero" else "crop of the hero",
                            "parameters": ({"prompt": hero_prompt(c), "negative_prompt": f"{negative(c)}, {HERO_NEG}", "width": 1024, "height": 1536,
                                            "steps": 32, "cfg": 5.0, "sampler": "DPM++ 2M (DPMSolverMultistepScheduler)", "scheduler": "karras sigmas",
                                            "lora_weight": "none (the hero precedes the lock)", "note": "candidate file name carries the seed; the negative also took SCENE_NEG where candidates.py adds it: see prompt_templates/source_excerpts.md"}
                                           if name == "hero" else "crop of the hero image (common.face_crop)"),
                            "scores": {k: pick.get(k) for k in ("clip", "det", "heritage", "yaw", "pitch", "face_px", "age_est", "under20", "score") if k in pick}})
    for it in ((d.get("idset_expr") or {}).get("items") or []):
        anchors.append({"anchor_id": f"CH{cid}-{it['file']}", "role": f"expression_{it['expression']}", "status": "approved (training image of the expression set; not a rendered anchor)",
                        "storage": {"volume": f"{wdir}/idset/expr/{it['file']}.png", "hf_repo": HF,
                                    "hf_paths": [p for p in G["hub"] if p.startswith(hubdir + "/") and it["file"] in p]},
                        "sha256": (d.get("expr_files") or {}).get(it["file"], U), "seed": "none: LivePortrait moves the expression of a driver image onto the hero crop",
                        "parameters": {"source": it.get("source"), "driver": it.get("driver"), "move": it.get("move")},
                        "scores": {"arc": it.get("arc"), "shows": it.get("shows"), "reads": it.get("reads")}})
    rejected = []
    for key, why in (("anchors_v1", "superseded: rendered with the first lock before the retrained lock was accepted"),
                     ("anchors_v2_notused", "rejected: rendered with the retrained lock the owner did not take (reads older)")):
        if d.get(key) and not (key == "anchors_v1" and ver == "v1"):
            for name, row in d[key].items():
                rejected.append({"anchor_id": f"CH{cid}-{name}-{key.replace('anchors_', '')}", "role": ROLE.get(name, name), "status": "rejected",
                                 "rejection_reason": why, "storage": {"volume": f"{wdir}/anchors/{key.replace('anchors_', '').replace('_', '-')}/{name}.png"},
                                 "seed": row.get("seed", U), "scores": {k: row.get(k) for k in ("arc", "covered", "neck", "age_est") if k in row}})
    registry.append({
        "character_id": f"CH{cid}", "display_name": c["name"], "kind": c["kind"], "approval_status": status,
        "lock_version": ver, "lock_status": status, "retrain_outcome": outcome, "retrain_missed_check": missed,
        "checkpoint": {"id": "RealVisXL V5.0 (fp16)", "file": CK_FILE, "sha256": CK[CK_FILE]["sha256"], "bytes": CK[CK_FILE]["bytes"],
                       "volume": f"{VOL}/models/checkpoints/realvisxl-v5.0/", "hf_path": "base/" + CK_FILE,
                       "unet_sha256": CK["unet/diffusion_pytorch_model.fp16.safetensors"]["sha256"]},
        "lora": {"id": c["trigger"], "trigger_tokens": c["trigger"], "weight": 0.85, "weight_scene_profile_back": 0.65,
                 "volume": f"{wdir}/lora/{c['trigger']}.safetensors", "sha256": live.get("sha256", U), "bytes": live.get("bytes", U),
                 "hf_repo": HF, "hf_paths": hub_lora,
                 "other_versions": {k: v for k, v in lf.items() if k != f"{c['trigger']}.safetensors"},
                 "unused_retrain": d["lora2_files"] if ver == "v1" else {}},
        "ip_adapter_weight": "not used at generation time with the lock; identity is carried by the LoRA. The first-run training set was drawn from the hero with IP-Adapter FaceID or InstantID (bars in params.yaml); per-image weights: " + U,
        "controlnet_stack": "none for anchors. posed.py: OpenPose SDXL ControlNet at 0.8 (pose-control demo only)",
        "anchors": anchors, "rejected_anchors": rejected,
        "nude_anchor": {"state": U, "note": "none exists: the pipeline was run under a no-nudity rule and gate 0 deletes exposed images"},
        "sex_pose_anchor": {"state": U, "note": "none exists"}})
    unknown += 2 + sum(1 for a in anchors if a.get("sha256") == U)
    # ---- identity lock
    cl = clauses(c["pos"]); src = "config/characters.json 'pos' after common.neutral(); used verbatim in hero, body, scene and lock-test prompts"
    keys = (("chest_size", "chest_shape", "body_hair", "areola", "nipples", "pubic_hair", "penis_testicles") if male else
            ("breast_size", "breast_shape", "body_hair", "areola", "nipples", "pubic_hair", "vulva_labia"))
    ex = {k: explicit(cid, k) for k in keys}
    lock = {
        "character_id": f"CH{cid}", "display_name": c["name"], "title": c.get("title"), "kind": c["kind"],
        "lock_version": ver, "lock_status": status, "retrain_outcome": outcome, "retrain_missed_check": missed,
        "trigger": c["trigger"],
        "prompt_strings_verbatim": {
            "subject": subject(c), "identity_tokens": c["pos"], "identity_tokens_dossier_original": raw["pos"],
            "negative": negative(c), "character_negative": c["neg"], "signature_wardrobe": c.get("signature"),
            "evening_wardrobe": c.get("evening"), "land": c.get("land"), "light": c.get("light"),
            "classes": c.get("classes"), "hero_prompt": hero_prompt(c),
            "anchor_prompt_face_front": aprompts["face-front"]["prompt"], "anchor_prompt_body_front": aprompts["body-front"]["prompt"]},
        "fields": {
            "age": {"state": "locked", "value": c["age"], "prompt_age": c.get("prompt_age") or c["age"], "source": "config/characters.json; the prompt phrase is in prompt_strings_verbatim.subject"},
            "heritage": field(c["heritage"], "config/characters.json 'heritage'"),
            "face_geometry": field(", ".join(x for x in cl["other"] if re.search(r"cheek|jaw|face|features|chin|brow|nose|lips|mouth", x, re.I)), src),
            "eyes": field(", ".join(cl["eyes"]), src),
            "brows": field(", ".join(x for x in cl["other"] if re.search(r"brow", x, re.I)), src),
            "nose": field(", ".join(x for x in cl["other"] if re.search(r"\bnose\b", x, re.I)), src),
            "mouth": field(", ".join(x for x in cl["other"] if re.search(r"lips|mouth", x, re.I)), src),
            "jaw": field(", ".join(x for x in cl["other"] if re.search(r"jaw|chin", x, re.I)), src),
            "hair": field(", ".join(cl["hair"]), src),
            "skin": field(", ".join(cl["skin"]), src),
            "marks": field(", ".join(x for x in cl["other"] + cl["skin"] if re.search(r"mark|mole|freckle|birthmark|clay|ash|paint", x, re.I)), src),
            "tattoos": field(", ".join(x for x in cl["other"] if re.search(r"tattoo|ink", x, re.I)), src),
            "scars": field(", ".join(x for x in cl["other"] if re.search(r"scar", x, re.I)), src),
            "piercings": field(", ".join(x for x in cl["other"] if re.search(r"pierc|stud|nose ring|earring", x, re.I)), src),
            "height": field(", ".join(x for x in cl["build"] if re.search(r"tall|petite|short|height", x, re.I)), src),
            "build": field(", ".join(cl["build"]), src),
            "hips_thighs": field(", ".join(x for x in cl["build"] + cl["other"] if re.search(r"hips?|thighs?", x, re.I)), src),
            "identity_props": field(", ".join(x for x in cl["other"] if not re.search(r"cheek|jaw|face|features|chin|brow|nose|lips|mouth|scar|tattoo|ink|mark|mole", x, re.I)), src),
            "unsorted_identity_clauses": cl["other"],
            **ex},
        "explicit_fields_blocked": True,
        "explicit_fields_note": "Every explicit field is derived_pending_review or UNKNOWN until explicit_decision_list.md is filled by the owner. Nothing generates before then.",
        "lora": registry[-1]["lora"], "checkpoint_sha256": CK[CK_FILE]["sha256"]}
    if cid in LIVE_LOCK_SET_NOTES:      # a fact about the live lock's training set that must survive a regenerate
        lock = {**{k: v for k, v in lock.items() if k != "checkpoint_sha256"}, "live_lock_training_set": LIVE_LOCK_SET_NOTES[cid],
                "checkpoint_sha256": lock["checkpoint_sha256"]}
    unknown += sum(1 for v in lock["fields"].values() if isinstance(v, dict) and v.get("state") == U)
    dump(f"identity_locks/CH{cid}.json", lock)
    for k in keys:
        e = ex[k]; kind = "DERIVE" if k in keys[:3] else "ASSIGN"
        decisions.append((kind, f"CH{cid}", k, e["state"], e["value"], e.get("source_anchor_id") or "none", ""))
    # ---- qa
    dump(f"qa/CH{cid}.json", {
        "character_id": f"CH{cid}", "lock_version": ver, "lock_status": status, "retrain_outcome": outcome, "retrain_missed_check": missed,
        "markers": d["markers"], "first_lock_face_test": d.get("verify"), "retrain_face_test": d.get("verify2"),
        "acceptance_checks": d.get("check"), "acceptance_checks_first_retrain": d.get("check_try1"),
        "acceptance_checks_weighted_expression_retrain": d.get("check_lab_expr2"),
        "body_set": {k: v for k, v in (d.get("idset_body") or {}).items() if k != "items"} or U,
        "expression_set": {k: v for k, v in (d.get("idset_expr") or {}).items() if k != "items"} or U,
        "first_run_dataset_images": d.get("dataset_count"), "hero_pick": d.get("pick"),
        "anchor_scores": d.get("anchors"),
        "failed_seeds": "lock-test images with no usable face are the null entries of 'arcs' in the face tests, in the order of 'tests'; "
                        "set images lost are counted by reason in body_set.lost and expression_set.lost; per-seed logs of rejected set images were not kept: " + U})

dump("anchor_registry.json", registry)
rows = ["| character_id | field | state | proposed value | source anchor id | confirm |", "|---|---|---|---|---|---|"]
body = ["# Explicit decision list", "",
        "The blocking artifact. One row per character per field, 34 characters x 7 fields = 238 rows. No house defaults.",
        "DERIVE rows carry a value read by eye from a clothed anchor: confirm or correct it. ASSIGN rows have no source in any anchor: they need a value.",
        "Until every row is confirmed, every explicit field in identity_locks/ stays derived_pending_review or UNKNOWN and nothing generates.", ""]
for kind in ("DERIVE", "ASSIGN"):
    part = [r for r in decisions if r[0] == kind]
    body += [f"## {kind} ({len(part)} rows)", ""] + rows + [f"| {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} | {r[6]} |" for r in part] + [""]
write("explicit_decision_list.md", "\n".join(body))

json.dump({"unknown_fields": unknown, "decision_rows": len(decisions), "characters": len(registry)}, open(OUT / ".counts.json", "w"))
print("characters", len(registry), "decision rows", len(decisions), "unknown", unknown)

# ---------------------------------------------------------------- static deliverables
def excerpt(path, start, end):
    """Lines of a script from the first that starts with `start` to the line before the first that starts with `end`."""
    ls = (SCRIPTS / path).read_text().splitlines(); i = next(k for k, l in enumerate(ls) if l.startswith(start))
    j = next((k for k in range(i + 1, len(ls)) if ls[k].startswith(end)), len(ls))
    return "\n".join(ls[i:j]).rstrip()

def grab(path, pattern, before=0, after=0):
    ls = (SCRIPTS / path).read_text().splitlines(); out = []
    for k, l in enumerate(ls):
        if re.search(pattern, l):
            out.append("\n".join(ls[max(0, k - before):k + after + 1]))
    return "\n...\n".join(out)

T = OUT / "prompt_templates"
write("prompt_templates/house_strings.json", json.dumps({
    "HOUSE_POS": HOUSE_POS, "HOUSE_NEG": HOUSE_NEG, "LOOK_POS": LOOK_POS, "LOOK_NEG": LOOK_NEG, "HAIR_NEG": HAIR_NEG,
    "SCENE_NEG": SCENE_NEG, "SCENE_NEG_CLOSE": SCENE_NEG_CLOSE, "HERO_FACE": HERO_FACE, "HERO_NEG": HERO_NEG, "NECK_NEG": NECK_NEG,
    "MEASURE": const("body.py", "MEASURE"), "MEASURE_NEG": const("body.py", "MEASURE_NEG"),
    "NEUTRAL_word_replacements": [list(x) for x in common.NEUTRAL]}, indent=1, ensure_ascii=False))
write("prompt_templates/variations.json", (HERE.parent / "config" / "variations.json").read_text())
write("prompt_templates/templates.md", f"""# Prompt templates in current use

Slots are in braces. Token order is the order written. Every string named in capitals is in `house_strings.json`.
`{{subject}}` is built by `common.subject()`: `adult {{heritage}} {{woman|man}} age {{a}}, in {{her|his}} {{early|mid|late}} {{decade}}s, with {{heritage}} facial features`
(early when the age's last digit is under 4, mid under 7, else late; `a` is `prompt_age` where the dossier sets one, else `age`).
`{{pos}}`, `{{neg}}`, `{{signature}}`, `{{evening}}`, `{{land}}`, `{{light}}` are the character's lines in `config/characters.json`
after the word replacements of `NEUTRAL_word_replacements`. Each character's resolved strings are in `identity_locks/CH##.json`.

## Negative (every prompt)
`{{HOUSE_NEG}}, {{neg}}` then, by use: `, {{SCENE_NEG_CLOSE}}` (scene and body shots) `, {{LOOK_NEG}}, {{HAIR_NEG}}` and `, {{NECK_NEG}}` unless the dossier names a long neck.

## Hero (companions)
`half-body portrait from the waist up of {{subject}}, {{pos}}, {{HERO_FACE}}, wearing {{signature without footwear and held things}}, standing in {{land}}, {{light}}, {{LOOK_POS}}, {{heritage}} face, {{HOUSE_POS}}`
## Hero (player)
`environmental portrait in {{class sage setting}}, {{subject}}, {{pos}}, wearing {{class sage wardrobe}}, three-quarter body, {{LOOK_POS}}, {{HOUSE_POS}}`

## Training-set image and lock-test image (variation prompt)
`{{trigger}}, {{framing}} photograph of {{subject}}, {{pose}}, wearing {{wardrobe_text}}, in {{place}}, {{prop}}, {{expression}} expression, {{light}}, {{pos}}, {{LOOK_POS}}, {{heritage}} face, {{HOUSE_POS}}`
(framing, pose, place, prop, light, wardrobe and expression are drawn from `variations.json`; `%LAND%` and `%LIGHT%` there become the character's land and light.)
## Caption (kohya .txt)
The variation prompt without `, {{pos}}` and without `, {{HOUSE_POS}}`: the trigger must carry face, hair and body.

## Anchors (with the lock)
`{{trigger}}, {{shot}}, {{subject}}, {{LOOK_POS}}, {{heritage}} face, {{HOUSE_POS}}` and, for body and scene shots, `, {{pos}}`
Shots:
- face-front: `close-up portrait, facing camera, neutral expression, wearing {{signature}}, plain dark background, soft key light`
- face-34: `close-up portrait, three-quarter view, soft smile, wearing {{signature}}, plain dark background, soft key light`
- face-profile: `close-up portrait, strict side profile, head turned ninety degrees, nose toward the frame edge, one eye visible, neutral expression, wearing {{signature}}, plain dark background, soft key light`
- body-front: `full body, standing facing camera, arms relaxed, wearing {{signature}}, in {{land}}, {{light}}`
- body-34: `full body, three-quarter view, standing, wearing {{signature}}, in {{land}}, {{light}}`
- body-back: `full body seen from behind, her back fully to the camera, face hidden, looking away into the distance, wearing {{signature}}, the back of the garment closed and covering her whole back, in {{land}}, {{light}}` (the closed-back clause only where the wardrobe names no bare cut)
- evening: `environmental portrait, three-quarter body from head to mid-thigh, standing in {{land}}, wearing {{evening}}, elegant evening light, sultry half-lidded gaze`
- class-<k> (player): `environmental portrait, three-quarter body from head to mid-thigh, standing in {{class setting}}, wearing {{class wardrobe}}, holding {{class props}}, eye level`
Extra negatives per shot are in `source_excerpts.md` (anchors.py) and resolved per anchor in `anchor_registry.json`.

## Body-set image, expression image, measuring figure, expression proof
Built in `idset.py` and `idcheck.py`; their exact f-strings are copied in `source_excerpts.md`.
""")
write("prompt_templates/source_excerpts.md", "# Source excerpts: the prompt builders, verbatim\n\nCopied from `pipeline/scripts/` at the commit named in README.md. These are the code that emits every prompt.\n\n"
      + "\n\n".join(f"## {name}\n```python\n{txt}\n```" for name, txt in (
          ("common.py: subject, hero prompt, negative, wardrobe, variation prompt, caption", excerpt("common.py", "def subject", "class Long")),
          ("common.py: house strings", excerpt("common.py", "HOUSE_POS", "FEET")),
          ("anchors.py: shots and per-shot negatives", excerpt("anchors.py", "who = ", "deliver = {}") + "\n...\n" + excerpt("anchors.py", "for i, (name, desc) in enumerate(shots.items()):", "    if best is None:")),
          ("candidates.py: hero candidates", grab("candidates.py", r"pipe\(prompt", 12, 3)),
          ("idset.py: body set outfits, poses, frames, prompt", excerpt("idset.py", "    OUTFITS", "    tries = 0") + "\n...\n" + grab("idset.py", r"text = ", 2, 4)),
          ("idcheck.py: measuring figures and expression proofs", excerpt("idcheck.py", "def figures", "def width") + "\n...\n" + excerpt("idcheck.py", "def faces", "            if save is not None")),
          ("expr.py: expression phrases, the bar for 'shown', the expressive negative", excerpt("expr.py", "EXPR = ", "class Reader")),
          ("verify.py: lock test", grab("verify.py", r"img = pipe\(text", 8, 6)),
          ("train.sh: LoRA training command", grab("train.sh", r"accelerate launch", 2, 10)))))
write("params.yaml", f"""# Generation and training parameters in current use. Source: pipeline/scripts (file named per block).
checkpoint:
  id: RealVisXL V5.0 fp16 (SDXL)
  file: {CK_FILE}
  sha256: {CK[CK_FILE]['sha256']}
  unet_sha256: {CK['unet/diffusion_pytorch_model.fp16.safetensors']['sha256']}
  text_encoder_sha256: {CK['text_encoder/model.fp16.safetensors']['sha256']}
  text_encoder_2_sha256: {CK['text_encoder_2/model.fp16.safetensors']['sha256']}
vae:
  id: sdxl-vae-fp16-fix (loaded in place of the checkpoint's VAE; tiled decode)   # common.load_sdxl
  path: /workspace/rotn/models/vae-fp16-fix/diffusion_pytorch_model.safetensors
  sha256: {(G.get('vae') or {}).get('sha256', 'UNKNOWN')}
  checkpoint_vae_sha256: {CK['vae/diffusion_pytorch_model.fp16.safetensors']['sha256']}
clip_skip: 2   # the penultimate hidden state of both encoders (common.Long._encode, hidden_states[-2]); prompts are encoded in 75-token chunks
sampler: DPM++ 2M (diffusers DPMSolverMultistepScheduler)
scheduler: karras sigmas (use_karras_sigmas=True)
batch_size: 1
precision: fp16
lora:
  weight: 0.85
  weight_scene_profile_back: 0.65   # evening and class portraits, face-profile, body-back (anchors.py)
anchors:   # anchors.py
  steps: 32
  cfg: 5.0
  resolution_close: [1024, 1280]
  resolution_body_and_scene: [1024, 1536]
  hires: {{upscale: 1.5, resize: LANCZOS, denoise: 0.35, steps: 30, cfg: 5.0}}
  final_resolution_close: [1536, 1920]
  final_resolution_body_and_scene: [1536, 2304]
  tries_per_shot: {{default: 6, face-profile: 10, body-back: 10, evening: 14}}
  seed: 7000 + 10 * shot index + try (+100 for each redo)
hero_candidates: {{steps: 32, cfg: 5.0, resolution: [1024, 1536]}}   # candidates.py
lock_test: {{steps: 30, cfg: 5.0, hires_denoise: 0.35, images: 12, lora_weight: 0.85}}   # verify.py
body_set: {{steps: 30, cfg: 5.0, hires_denoise: 0.35, resolutions: [[832, 1216], [768, 1344]], face_refit_denoise: 0.5}}   # idset.py, refit.py
measuring_figures: {{steps: 30, cfg: 5.5, resolution: [832, 1216], seeds: "62000 + i"}}   # idcheck.py
expression_proofs: {{steps: 30, cfg: 6.0, resolution: [1024, 1024], seeds: "64000 + 10 * j + i"}}   # idcheck.py
aspect_ratios: ["4:5 (1024x1280)", "2:3 (1024x1536)", "13:19 (832x1216)", "4:7 (768x1344)", "1:1 (1024x1024)"]
upscaler: none beyond the 1.5x LANCZOS resize and img2img pass
ip_adapter:
  use: first-run training sets only (identity from the hero image); not loaded with a lock
  set_bars: {{ipadapter: [0.50, 0.40], instantid: [0.60, 0.45]}}   # common.SET_BARS: face match bars for close and body images
  per_image_weight: UNKNOWN   # varied per image by dataset.py and instantid.py; not recorded per image
controlnet:
  anchors: none
  pose_control: {{model: OpenPose SDXL (models/controlnet/openpose-sdxl), weight: 0.8, script: posed.py}}
  instantid: {{model: InstantID ControlNetModel (first-run sets of the instantid engine), weight: UNKNOWN}}
training:   # train.sh, kohya sd-scripts sdxl_train_network.py
  network: {{module: networks.lora, dim: 32, alpha: 16, unet_only: true}}
  optimizer: AdamW
  learning_rate: 1.0e-4
  lr_scheduler: cosine_with_restarts
  lr_warmup_steps: 100
  resolution: [1024, 1024]
  train_batch_size: 2
  max_train_epochs: 8
  save_every_n_epochs: 2
  mixed_precision: bf16
  save_precision: fp16
  noise_offset: 0.03
  min_snr_gamma: 5
  seed: 42
  max_token_length: 225
  repeats: {{face: 10, hero_crop: 100, body: 6, expression: 5, expression_second_retrain_00_05_31: 10}}
bars:
  face_test: {{mean: 0.55, lowest: 0.40, hero: 0.50, usable_faces_of_12: 9}}
  body_check: {{drift_allowed: 0.15, readable_figures_needed: 6}}
  neck_check: {{cap: 0.68, cap_long_neck_dossier: 0.82, body_set_cap: 0.60}}
  expression_check: {{shown: 0.50, still_her: 0.50, held_needed: 5}}
  age_check: {{more_turned_down_than_first_lock_allowed: 0.25}}
  gate0: see pipeline/scripts/common.py class Gate (adult-age read, exposed-body read, NSFW read)
""")
unk_yaml = 3
write("naming.md", f"""# Naming, folders, versions

## Characters
`NN-name` on disk (two-digit id, lower-case name), `CHNN` in this handoff, `rotnNN` as LoRA trigger and file name. 00 is the player.

## Volume (`/workspace/rotn`, RunPod network volume, EU-RO-1)
- `work/NN-name/` one folder per character:
  - `candidates/` hero candidates `cand-<seed>.png`; `anchors/hero.png`, `anchors/hero-face.png`, `anchors/pick.json` the approved hero
  - `dataset/NN-###.png|.txt` first-run face set; `idset/body/NN-body-###.png|.txt`, `idset/expr/NN-expr-<expression>-<n>.png|.txt`
  - `lora/rotnNN.safetensors` the lock in use; `lora/rotnNN-v1.safetensors` the first lock where a retrain replaced it; `lora/lora-NN[-00000E].safetensors` first-run epochs
  - `lora2/` the retrain's best epoch (`rotnNN.safetensors` once it passed the face test)
  - `verify/report.json` first lock's face test; `verify2/report.json` the retrain's; `idset/check.json` the acceptance checks
  - `anchors/<shot>.png` + `anchors/anchors.json` the anchor set in use; `anchors/v1/` the first lock's set where a retrain replaced it; `anchors/v-<MMDDhhmmss>/` shots set aside by a redo; `anchors/v2-notused/` (16, 32)
  - `deliver/portraits/npc-N-evening.webp` (800x1200), `deliver/portraits/player-<class>.webp` (683x1024)
  - `try1/`, `lab/<name>/` earlier retrains and side runs; `review/` contact sheets
  - markers: `done` first lock settled, `done2` extension settled, `kept-v1` (text: why the first lock stands)
- `hub/` the export tree, mirrored to the Hugging Face repo `{HF}` (private): `base/{CK_FILE}`, `characters/NN-name/...`, `registry.json`, `README.md`, `BRIEFING-VENICE.md`
- `models/` checkpoint, VAE, gates, InsightFace, IP-Adapter, InstantID, ControlNet, LivePortrait
- `logs/` lane logs, `open-items.txt`, `steward.txt`, `gather.json`

## Versions
- `lock_version` v1: the first run's lock. v2: the identity-extension retrain (face + body + expression sets).
- `lock_status` approved: v2 in use. approved_legacy: v1 in use (the retrain missed a check, or the owner chose v1). pending: none.
- Anchor ids in this handoff: `CHNN-<shot>`; superseded or rejected sets carry `-v1` or `-v2_notused`.
- Git: repository rotn-assets, branch `claude/great-edison-t5igty`, folder `pipeline/`; this handoff is committed under `handoff/`.
""")

# ---------------------------------------------------------------- qa summary, open questions, readme, manifest
status = {r["character_id"]: r for r in registry}
n = {k: sum(1 for r in registry if r["lock_status"] == k) for k in ("approved", "approved_legacy", "pending")}
def one(cid):
    d = G["characters"][cid]; r = status["CH" + cid]; c = d.get("check") or d.get("check_try1") or {}
    b = (d.get("verify2") or {}).get("best") or {}; w = c.get("width") or {}
    return (f"| CH{cid} | {r['display_name']} | {r['lock_version']} | {r['lock_status']} | {r['retrain_missed_check'] or ''} | "
            f"{b.get('mean', '')} / {b.get('min', '')} / {b.get('hero_mean', '')} ({b.get('faces', '')}) | "
            f"{w.get('first', '')} -> {w.get('new', '')} | {w.get('reference', '')} -> {w.get('new_told', '')} | "
            f"{(c.get('neck') or {}).get('first', '')} -> {(c.get('neck') or {}).get('new', '')} | "
            f"{len(c.get('held_first') or [])} -> {len(c.get('held_new') or [])} ({', '.join(c.get('held_new') or [])}) |")
write("qa/summary.md", "\n".join([
    "# QA summary", "",
    "One row per character; the full records are in `qa/CH##.json`. Face test: mean / lowest / hero match (usable faces of 12) of the retrain's best epoch; bars 0.55 / 0.40 / 0.50 / 9.",
    "Body: the width figure W (chest + waist + hip widths over torso length), first lock -> retrain, with nothing named and with the build named; 0.15 allowed.",
    "Neck: neck length over face height on standing figures; cap 0.68 (0.82 for a long-neck dossier). Expressions: held of eight, first lock -> retrain.", "",
    "| id | name | lock_version | lock_status | check the retrain missed | retrain face test | body alone | body told | neck | expressions held |",
    "|---|---|---|---|---|---|---|---|---|---|"] + [one(c["id"]) for c in CHARS]))
write("qa/known_failure_modes.md", """# Known failure modes and drift patterns

Taken from `pipeline/AUDIT-IDENTITY-2026-12-10.md` (sections 2, 4, 8, 9), which holds the measurements.

## Cast-wide
- **Build not learned unless named.** A lock draws the checkpoint's default build unless the prompt names hers. Always name the build.
- **Named build overdrawn by a retrain.** CH15, CH22, CH29: with the build named the retrain draws about 0.33 wider than the first lock (2.262 -> 2.591, 2.372 -> 2.693, 2.181 -> 2.542). The body set's captions name the build, the retrain learns it, the prompt adds it again. Their retrains were not accepted.
- **Four-expression ceiling.** CH00, CH05, CH09, CH31 (and CH18's expression part) held only anger, joy, laughter, tenderness after the first retrain: sorrow and contempt read 0.00, fear and surprise 0.0 to 0.3. With the expression images at ten repeats CH00 and CH05 reached seven, CH31 five (fear at 0.506), CH09 stayed at four.
- **Whole figures read younger.** Gate 0's age read turns down about one whole-figure draft in two for some characters (CH10, CH18, CH11) while their close-ups pass. Turned-down images are deleted.
- **Reads older than 24 to 25.** CH16 (whole figures read 30 with the first lock, 33 with the retrain), CH32 (27 -> 28), CH20 (28 -> 30), CH04 (26 -> 28). CH16 and CH32 were put back on their first locks by the owner.
- **Neck.** A lock's neck sits 0.05 to 0.09 above the middle of the necks it was taught; the checkpoint alone draws whole figures at 0.66. Body-set images over 0.60 were not taught. CH26's hero itself reads 0.743 and her anchors 0.71 to 0.83. CH03's dossier names a long neck (cap 0.82). CH07's hero reads 1.10.
- **Face small in whole figures.** Body-shot faces match the hero 0.10 to 0.20 lower than close-ups until painted again (refit.py).
- **Profile anchors.** Many `face-profile` anchors are three-quarter views (recorded with a negative `arc`): the lock pins the training set's head turn.
- **Body anchors cut at the thigh or hip** for some first-lock sets (CH06, CH07, CH10, CH21, CH30 body-front and body-34 are half-length).
- **Outfit colour drift.** CH32's lock pulls every outfit toward clay tones (ochre asked, grey-olive drawn); CH28's evening gown came out teal twice before vermilion; CH10's evening gown white where charcoal is asked.
- **Cut drift against the house negative.** CH08's evening anchor is a strapless bodice; CH22's and CH29's evening anchors have deep V necklines; CH19's and CH06's from-behind anchors show an opening in the back. All are first-run or redo results that passed gate 0.
- **Measuring pose not followed.** With some builds named the figures keep the arms down (CH32: 0 of 96; CH11: 5 of 96; CH30: 4 of 36), so the build-named half of the body check could not be measured for CH11 and CH32.

## Per character
See `retrain_missed_check` and `retrain_outcome` in `anchor_registry.json` and the reports in `qa/CH##.json`.
""")
write("open_questions.md", f"""# Open questions

## Probable pipeline defects
1. **Expression supply or expression training.** Five of the thirteen characters on a first lock are there, wholly or partly, for expressions: CH00, CH05, CH09, CH31 stopped at the same four (anger, joy, laughter, tenderness) and CH18 fell from four to two. Their expression images read as strongly as those of characters that passed, and the epochs picked differ, so the set and the epoch are ruled out. Doubling the weight of the expression images (ten repeats) lifted CH00 and CH05 to seven and CH31 to five, and left CH09 at four. Not tested: more expression images per expression, a separate expression LoRA, or a lower bar for sorrow and contempt, which the reader may under-score on some faces.
2. **Named build learned twice.** CH15, CH22, CH29: see qa/known_failure_modes.md. Not tested: a body set captioned without the build.
3. **Six retrains missed the face test** (CH07, CH08, CH12, CH21, CH23, CH25) for different shortfalls (lowest match, hero match by 0.004, usable faces). This group is heterogeneous: the retrain, not a check.

## Unknown fields
- Explicit fields: areola, nipples, pubic hair and vulva/labia (penis/testicles for CH00) are UNKNOWN for all 34: no anchor shows them and the pipeline holds no string for them. Breast (chest) size and shape and body hair are derived_pending_review where a clothed anchor shows them and UNKNOWN where the clothes hide them. All are listed row by row in `explicit_decision_list.md` and stay blocked until it is filled.
- No nude anchor and no sex-pose anchor exists for any character. The pipeline ran under a no-nudity rule: `HOUSE_NEG` names nude, topless, nipples, areola and genitals in every negative, `LOOK_POS` says "fully clothed", and gate 0 deletes any image whose exposed-body read passes its bar. A conversion spec has to remove those three things deliberately; the locks were trained on clothed images only and what they draw under the clothes is untested.
- Identity fields with no string: brows, nose, mouth, jaw, tattoos, scars, piercings and most face geometry are UNKNOWN for most characters. The dossier's identity line (`pos`) names hair, skin, eyes and build; the face itself is carried by the hero image and the lock, not by words.
- Per-image IP-Adapter and InstantID weights of the first-run training sets were not recorded.
- Seeds of rejected set images were not logged; only counts by reason.

## Unresolved inconsistencies
- **Age.** The brief is "reads 24 to 25". CH16, CH32, CH20 and CH04 read older (see known failure modes); CH11 reads youngest (middle age read 22, at gate 0's floor; five of nine body proofs turned down). Their heroes are the cause. CH11 should be looked at hardest before any explicit work.
- **Anchors that do not match the template grammar**: half-length body anchors, three-quarter "profiles", cut drift (CH08 strapless, CH22 and CH29 deep V, CH19 and CH06 open backs) and colour drift (CH32, CH10).
- **CH26's neck** reads over the cap in every anchor and matches her approved hero.
- **Licence.** Face matching and LivePortrait's face tools use InsightFace models, which are for non-commercial research use; a commercial release needs a licence or a replacement.

## Unapproved or superseded
- Every character has an approved lock: {n['approved']} `approved` (retrained lock in use), {n['approved_legacy']} `approved_legacy` (first lock in use), {n['pending']} `pending`.
- Superseded and rejected anchor sets are listed per character under `rejected_anchors` in `anchor_registry.json`.
""")
write("README.md", f"""# Rotn anchor-lock handoff

Export of the anchor-lock and LoRA pipeline as it stood on 2026-12-11. State only: nothing here is new work.

## State
- 34 characters (CH00 the player, CH01 to CH33 companions). All 34 have an approved identity lock (a LoRA on RealVisXL V5.0) and an anchor set.
- {n['approved']} `approved`: the identity-extension retrain (face + body + expression sets) is in use (`lock_version` v2).
- {n['approved_legacy']} `approved_legacy`: the first lock is in use (`lock_version` v1) because the retrain missed a check or the owner chose the first lock. The check is named per character.
- {n['pending']} `pending`. 0 rejected characters. Rejected and superseded anchor sets are listed in `anchor_registry.json`.
- Everything was made under a no-nudity rule. There are no nude or explicit anchors and no explicit prompt strings. Explicit fields are `derived_pending_review` or `UNKNOWN` and are blocked by `explicit_decision_list.md` (238 rows).

## Storage roots
- RunPod network volume (EU-RO-1): `/workspace/rotn` (`work/` per character, `hub/` the export tree, `models/`).
- Hugging Face (private): `{HF}`, a mirror of `hub/`: `base/{CK_FILE}`, `characters/NN-name/`, `registry.json`.
- Git: rotn-assets, branch `claude/great-edison-t5igty`: `pipeline/` (scripts, config, audit), `handoff/` (this export).
- Checkpoint: `{CK_FILE}`, SHA-256 `{CK[CK_FILE]['sha256']}`.

## Files
`anchor_registry.json` (34 records), `identity_locks/CH00..CH33.json` (34), `explicit_decision_list.md` (238 rows), `prompt_templates/` (templates, house strings, variation lists, source excerpts), `params.yaml`, `qa/` (34 records, summary, known failure modes), `naming.md`, `open_questions.md`, `manifest.json`.

## Known gaps
- No explicit data of any kind (see above and `open_questions.md`).
- Words lock hair, skin, eyes, build and wardrobe; the face is locked by the hero image and the LoRA, so most face-geometry fields are UNKNOWN as strings.
- Two probable pipeline defects (expressions, named build learned twice) and the age and anchor inconsistencies are in `open_questions.md`.
- Source of truth for every string: `pipeline/config/characters.json` and `pipeline/scripts/common.py`; this export was written by `pipeline/tools/handoff.py` from those and from `logs/gather.json` on the volume.
""")
