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
                        "sha256": U, "seed": "none: LivePortrait moves the expression of a driver image onto the hero crop",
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
