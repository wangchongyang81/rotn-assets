"""Identity extension, step 3: the body check, the expression check, the proof sheets and the decision
(art-bible 14, "Full identity"). Runs after verify.py has passed the retrained lock (lora2/) on the
face bars. Why each check is what it is: pipeline/AUDIT-IDENTITY-2026-12-10.md.

The body check asks one question: does the lock draw her body without being told what it is?
Figures are rendered three ways with the same seeds, all in the measuring pose (upright, facing the
camera, arms raised, fitted clothes), until READS of each can be read or TRIES are spent (TRIES_TOLD
for the first of them: a pushed build takes the pose less often):
  told    the first lock, with the dossier's build named and pushed (body.push), as the body set was
          drawn: the body the set shows. This is the reference.
  first   the first lock with nothing named: what that lock holds by itself.
  new     the retrained lock with nothing named.
Each figure's outline is read across the torso (body.Shape): chest, waist and hip widths as shares
of the torso's length. Their sum is the figure's width W; a lock's W is the median over its figures.
From seed to seed W moves by 0.07 to 0.09 on one prompt (bodylab calibrate: 0.068 over the 26 figures
of the six builds the checkpoint draws alike), so the median of twelve is good to about 0.03 and the
difference of two medians to about 0.04.
  Where the reference and the first lock alone sit GAP or more apart, the dossier's build is one the
  first lock does not hold by itself, and the new lock passes when it has closed at least half of
  that distance. Vidhi (broad-shouldered solid build): told 2.23, first lock alone 2.00.
  Where they sit closer than GAP, the first lock's own build is the dossier's as far as this read
  can tell (or the checkpoint cannot draw the dossier's build: from words alone it draws three, its
  own slim one (W 2.01), a curvier one 0.11 wider and a plus-size one 0.75 wider, and "muscular", "sturdy",
  "petite" and "lean" all come out as the first). Then the new lock passes when it has not moved
  away: within DRIFT of the reference.
What the check cannot see: builds the checkpoint draws alike, height, skin and marks. These renders
are measured and thrown away; nothing of them is written.

The expression check asks: can the lock show the eight named expressions and still be her? Each is
rendered twice as a head-and-shoulders portrait with the lock and read (expr.Reader). An expression
is held when one of its two renders shows it, is still her at the close-up bar and passes gate 0.
"Still her" is measured against her hero and against her own kept images of that expression
(idset/expr, each of which cleared the bar against the hero), whichever is nearer: the match to a
calm face falls by up to 0.2 when the same picture of her is given a broad smile (idset.py), so a
lock that laughs as her expression set does would otherwise be marked down for laughing. The new lock passes
when it holds at least HELD of the eight and no fewer than the first lock, which is rendered the same
way beside it. The first locks hold a smile and a laugh: their sets were nine tenths calm faces.
STAGE-AWARE (owner, 2026-12-12 03:55, see stage.py): HELD applies where the live lock is a stage-2 lock.
Where the live lock is still the first (v1) lock, the new lock must hold no fewer than the live lock,
with no tolerance and no floor of HELD. HELD is not lowered for stage 2.
ROTN_IDCHECK_LIVE=<file.json> measures only the live lock's expressions (the same renders and reads
as the check), writes that file and nothing else (no folder is made under work/, no line goes to her
log), and exits: the measured live count the v1 rule needs. It installs nothing.

The neck check asks: does the lock draw her neck in proportion? Eight figures standing to the camera
with their arms down are rendered with the first lock and with the new one, same seeds, and each
neck that can be read is measured (body.Shape.neck: chin to the shoulder line, as a share of the
face's height). The new lock passes when its median neck is not over her cap (body.neck_cap: 0.68;
from 0.70 up a neck looks stretched), or, where the first lock's own necks are over the cap, when it
is no longer than the first lock's: a retrain must not lengthen a neck. Fewer than four readable
necks is not a pass.

The age check asks: does the retrained lock read younger? Gate 0 is put to every whole figure the
body check and the neck check draw with nothing named (drafts at body size, measured and thrown
away). About half of them read 21 where the gate asks 22 with either lock, which is why a delivered
body shot gets a second pass and a gate after it. The retrained lock must not be turned down on
more than AGE_MORE of its figures above the first lock's share: 18 Vama's retrain lost 19 of 25
against 9 of 20 and read 21 in the middle against 22. With some twenty figures a side the share is
good to about 0.11, so a difference of 0.25 is not chance. Fewer than twelve figures a side is no test.

The proof sheets come from the new lock: a body sheet (three outfits by three poses, with the hires
pass every delivered body shot gets) and the expression sheet (the better render of each expression).
A cell that fails gate 0 is a grey tile and is never kept.

A lock that passes all three checks takes the first lock's place; the first lock stays beside it as
<trigger>-v1.safetensors, and the anchors made with it are set aside so the lane renders them again.
A lock that does not pass changes nothing: exit 3, and the first lock stands.
ROTN_IDCHECK_DRY=<lora file> reads that file the same way and writes the proof sheets and
idset/check-dry.json, and replaces nothing: for looking at a lock that missed the face bars.
ROTN_LAB=<name> does the same for the audit run in lab/<name>/ (its best epoch).

AS DECIDED BY THE OWNER ON 2026-12-10 ("Accept your recommendations and continue with pipeline
production", in answer to the three questions of AUDIT-IDENTITY-2026-12-10.md, section 8), three of
the checks above now read:
  expressions  "still her" is 0.50 for every character, the lock test's bar against the hero, in
               place of each character's set bar (0.50 for fourteen, 0.60 for twenty).
  body         the retrain must not change her body. A build that is not the checkpoint's default
               is drawn when it is named and is not learned by the lock (four retrains), so the
               build is carried by naming it in every prompt and the check asks two things: with
               nothing named the new lock's W is within DRIFT of the first lock's, and with the
               build named and pushed it is within DRIFT of what the first lock draws so named.
  neck         its figures are drawn as every set image and anchor is drawn, with the stretched
               neck named in the negative prompt (not for the dossier that names a long neck).
Usage: idcheck.py <id>"""
import hashlib, json, pathlib, random, shutil, sys, time, torch
from diffusers import StableDiffusionXLImg2ImgPipeline
from common import *
from body import Shape, MEASURE, MEASURE_NEG, push, middle, neck_cap, NECK_CAP, NECK_NEG
import numpy as np
from expr import EXPR, Reader, SHOWN, expressive
import stage

READS, TRIES = 12, 18
TRIES_TOLD = 36   # a pushed build is read less often (18 Vama's "generous hips": 4 of 18, and no reference)
TRIES_SHORT = 96  # where a build's wording pulls the arms down (30 Vaishnavi's "languid": 4 reads in 36, every other
                  # check passed), drawing goes on past TRIES_TOLD until NEED can be read; the bar does not move
NEED = 6          # readable figures a lock's median needs
GAP = 0.10        # two to three times the error of a difference of two medians of twelve
DRIFT = 0.15      # a build and a half: further than the curvier build sits from the slim one
HELD = stage.HELD  # stage 2 only; v1 lives get the no-regression rule (stage.py)
AGE_MORE = 0.25   # see the age check below
STILL_HER = 0.50  # the lock test's bar against the hero, for all 34 (the owner, 2026-12-10 21:40 UTC)
c = character(sys.argv[1]); t0 = time.time()
LIVE_OUT = os.environ.get("ROTN_IDCHECK_LIVE"); LIVE_ONLY = bool(LIVE_OUT)
def wpath(*parts):
    """cdir without making folders in live-only mode: that mode writes nothing under work/."""
    return ROOT / "work" / f"{c['id']}-{c['name'].lower()}" / pathlib.Path(*parts) if LIVE_ONLY else cdir(c, *parts)
CLOSE = set_bars(c)[0]      # the close-up bar her face set was built to
live = wpath("lora") / f"{c['trigger']}.safetensors"; new = wpath("lora2") / f"{c['trigger']}.safetensors"
# The first lock, for comparison: where a retrained lock was accepted before (the pilot's 18), it is the -v1 file.
v1 = wpath("lora") / f"{c['trigger']}-v1.safetensors"; first = v1 if v1.exists() else live
V1_LIVE = stage.live_is_v1(live, v1)   # decided before any install below creates a -v1 file
DRY = os.environ.get("ROTN_IDCHECK_DRY"); LAB = os.environ.get("ROTN_LAB")
if LAB and not DRY:
    DRY = str(cdir(c, "lab", LAB, "lora") / f"{c['trigger']}.safetensors")
if DRY:
    new = pathlib.Path(DRY)
if not LIVE_ONLY and not new.exists():
    sys.exit("no retrained lock; run verify.py with ROTN_STAGE=2 first")
where = wpath("lab", LAB) if LAB else wpath("idset"); tag = f"lab-{LAB}-" if LAB else ""
proof = wpath("lab", LAB, "proof") if LAB else wpath("idset", "proof")
pipe = load_sdxl(); refine = Long(StableDiffusionXLImg2ImgPipeline(**pipe.components))
gate, face, shape, reader = Gate(), Face(wide=True), Shape(), Reader()
hero_emb = face.embed(hero_face(c, face))[0]
refs = {}       # her kept images of each expression, as further references for "still her"
for q in sorted(wpath("idset", "expr").glob("*-expr-*.png")):
    e = face.embed(Image.open(q))
    if e is not None:
        refs.setdefault(q.stem.split("-expr-")[1].rsplit("-", 1)[0], []).append(e[0])
LOOK = "attractive, healthy clear skin, well-groomed, fully clothed"
neg = f"{negative(c)}, {LOOK_NEG}, {HAIR_NEG}"; neg_x = f"{expressive(negative(c))}, {LOOK_NEG}, {HAIR_NEG}"
G = lambda seed: torch.Generator("cuda").manual_seed(seed)

def use(lora):
    pipe.unload_lora_weights(); pipe.load_lora_weights(str(lora), adapter_name="id"); pipe.set_adapters(["id"], adapter_weights=[0.85])

# The body check.
lead, against = push(c)
unread = {}
turned = {}      # whole figures gate 0 would turn down, per pass: [turned down, drawn, the age read of each]. Recorded,
                 # not yet a check: 18 Vama's retrained lock had 10 of 12 such figures turned down on the age read
                 # (21 where 22 is asked) against 3 of 8 for her first.
def gated(key, img):
    ok, g = gate.check(img); t = turned.setdefault(key, [0, 0, []]); t[1] += 1; t[0] += 0 if ok else 1
    t[2].append(g.get("age_est") if isinstance(g, dict) else None)
def figures(told):
    """The measuring-pose figures of the lock now loaded: the silhouette reads of those that can be read.
    Why the others could not be read is counted in `unread`."""
    reads = []; why = unread.setdefault("told" if told else "alone", {})
    # Nothing named: TRIES as before, and past it only while fewer than NEED figures can be read, up to TRIES_SHORT
    # (25 Bhagya, 12-13: arms stay down and extra figures come in, so neither her first lock nor a retrain gave NEED
    # in 18). The first TRIES seeds are unchanged, so a lock read at NEED or more in TRIES reads exactly as before.
    for i in range(TRIES_SHORT):
        if len(reads) >= READS or (i >= (TRIES_TOLD if told else TRIES) and len(reads) >= NEED):
            break
        text = (f"{c['trigger']}, full body photograph of {subject(c)}, " + (f"{lead}, " if told and lead else "")
                + f"{his_her(c, MEASURE)}")
        img = pipe(text, negative_prompt=f"{negative(c)}, " + (f"{against}, " if told and against else "")
                   + f"{his_her(c, MEASURE_NEG)}, cropped, close-up, {HAIR_NEG}",
                   width=832, height=1216, num_inference_steps=30, guidance_scale=5.5, generator=G(62000 + i)).images[0]
        gated("told" if told else "alone", img)
        found = face.all(img); r, w = shape.read(img, found[0] if len(found) == 1 else None)
        if r:
            reads.append(r)
        else:
            why[w] = why.get(w, 0) + 1
    return reads
def width(reads):
    """The lock's W: the median over its figures of chest + waist + hip; None under NEED figures."""
    return round(float(np.median([r["chest"] + r["waist"] + r["hip"] for r in reads])), 3) if len(reads) >= NEED else None

# The expression check: two close-ups of each expression with the lock now loaded.
def faces(save):
    """{expression: [two rows]}; with `save`, each render is kept in `save` unless gate 0 turns it down."""
    rows = {}
    for i, (name, phrase) in enumerate(EXPR.items()):
        rows[name] = []
        for j in range(2):
            text = (f"{c['trigger']}, head and shoulders portrait photograph of {subject(c)} {his_her(c, phrase)}, "
                    f"wearing a plain high-necked long-sleeved top, plain dark background, soft key light, {LOOK}, "
                    f"{c['heritage']} face, candid documentary photograph, sharp focus")
            img = pipe(text, negative_prompt=neg_x, width=1024, height=1024, num_inference_steps=30, guidance_scale=6.0,
                       generator=G(64000 + 10 * j + i)).images[0]
            ok, g = gate.check(img); fs = face.all(img); row = {"gate": ok, "arc": None, "shows": 0.0}
            if len(fs) == 1:
                e = fs[0].normed_embedding; row["arc_hero"] = round(float(cos(hero_emb, e)), 3)
                row["arc"] = round(max([row["arc_hero"]] + [float(cos(x, e)) for x in refs.get(name, [])]), 3)
                row["shows"], row["reads"] = reader.shows(name, img, fs[0].bbox)
            row["held"] = bool(ok and row["arc"] is not None and row["arc"] >= STILL_HER and row["shows"] >= SHOWN)
            if save is not None:
                if not ok:
                    log(c, f"idcheck gate0 reject expr {name} {j + 1} {g}"); img = Image.new("RGB", img.size, (70, 70, 70))
                img.save(save / f"x-{i + 1}-{name}-{j + 1}.png")
            rows[name].append(row)
    return rows
held = lambda rows: sorted(n for n, two in rows.items() if any(r["held"] for r in two))

# The neck check: eight figures standing to the camera with their arms down, with the lock now loaded.
def necks():
    reads = []
    for i in range(8):
        text = (f"{c['trigger']}, full body photograph of {subject(c)}, standing facing the camera, "
                + his_her(c, "arms relaxed at her sides") + ", wearing a fitted long-sleeved top with a round neckline and "
                "slim trousers, in a plain sunlit courtyard, overcast diffuse light, neutral expression, fully clothed, sharp focus")
        img = pipe(text, negative_prompt=f"{negative(c)}, cropped, close-up, {HAIR_NEG}" + (f", {NECK_NEG}" if neck_cap(c) == NECK_CAP else ""),
                   width=832, height=1216, num_inference_steps=30, guidance_scale=5.5, generator=G(62500 + i)).images[0]
        gated("necks", img)
        found = face.all(img); r = shape.neck(img, found[0] if len(found) == 1 else None)[0]
        if r:
            reads.append(r["neck"])
    return reads

if LIVE_ONLY:
    use(live); x_live = faces(None); h_live = held(x_live)
    out = {"stage": "v1" if V1_LIVE else "stage2", "count": len(h_live), "held": h_live, "of": len(EXPR),
           "rule": stage.expr_rule(V1_LIVE), "lock": str(live),
           "lock_sha256": hashlib.sha256(live.read_bytes()).hexdigest(), "expressions": x_live,
           "minutes": round((time.time() - t0) / 60, 1)}
    pathlib.Path(LIVE_OUT).write_text(json.dumps(out, indent=1))
    print(f"idcheck live-only {c['id']}: {out['stage']} live lock holds {len(h_live)} of {len(EXPR)} ({', '.join(h_live) or 'none'})")
    sys.exit(0)
for stale in proof.glob("*"):
    stale.unlink()
use(first); ref = figures(True); alone = figures(False); x_first = faces(None); n_first = necks()
not_read = {"reference": dict(unread.get("told", {})), "first": dict(unread.get("alone", {}))}; unread.clear()
gate_first = {k: list(v) for k, v in turned.items()}; turned.clear()
# Where the first lock gives no reference with the build named (32 Prakriti: 0 of 96 figures raised the arms with
# either lock), that half of the body check cannot be measured for her. It is then decided on the figures with
# nothing named alone, and the report says so; the retrained lock's told figures are not drawn.
told_read = bool(lead) and len(ref) >= NEED
use(new); got = figures(False); got_told = figures(True) if told_read else []; x_new = faces(proof); n_new = necks()
not_read["new"] = dict(unread.get("alone", {})); not_read["new_told"] = dict(unread.get("told", {}))
gate_new = {k: list(v) for k, v in turned.items()}
share = lambda g: (sum(v[0] for k, v in g.items() if k != "told"), sum(v[1] for k, v in g.items() if k != "told"))
def age(g):
    v = [a for k, t in g.items() if k != "told" for a in t[2] if a is not None]
    return round(float(np.median(v)), 1) if v else None
m_ref, m_first, m_new = middle(ref), middle(alone), middle(got)
w_ref, w_first, w_new = width(ref), width(alone), width(got); w_new_told = width(got_told) if told_read else None
if None in (w_first, w_new):
    body_ok, why = False, "too few figures could be read with nothing named"
elif lead and not told_read:
    d_alone = abs(w_new - w_first); body_ok = d_alone <= DRIFT
    why = (f"with nothing named the new lock sits {d_alone:.3f} from the first lock; allowed {DRIFT}; with her build "
           f"named the first lock's figures could not be read ({len(ref)} of {TRIES_SHORT} tries), so that half was not measured")
elif lead and w_new_told is None:
    body_ok, why = False, "too few figures of the retrained lock could be read with her build named"
else:
    d_alone = abs(w_new - w_first); d_told = abs(w_new_told - w_ref) if lead else 0.0
    body_ok = d_alone <= DRIFT and d_told <= DRIFT
    why = (f"with nothing named the new lock sits {d_alone:.3f} from the first lock"
           + (f"; with her build named it draws {w_new_told} where the first lock draws {w_ref} ({d_told:.3f} apart)" if lead
              else "; her dossier names no build")
           + f"; allowed {DRIFT}"
           + (f" (the build named sits {abs(w_ref - w_first):.3f} from the first lock's own and is carried by the prompt)" if lead else ""))
h_first, h_new = held(x_first), held(x_new)
expr_ok = stage.expr_ok(len(h_new), len(h_first), V1_LIVE)
cap = neck_cap(c); mid = lambda v: round(float(np.median(v)), 3) if len(v) >= 4 else None
k_first, k_new = mid(n_first), mid(n_new)
neck_fine = k_new is not None and k_new <= max(cap, k_first or 0.0)
log(c, f"idcheck body: build pushed '{lead}' against '{against}'; reference W {w_ref} {m_ref}; figures not read: {not_read}")
log(c, f"idcheck body: first lock alone W {w_first} {m_first}")
log(c, f"idcheck body: new lock alone W {w_new} {m_new}; {why}; body check {'passed' if body_ok else 'NOT passed'}")
log(c, f"idcheck neck: first lock {k_first} over {len(n_first)} figures, new lock {k_new} over {len(n_new)}; her cap {cap}; "
       f"neck check {'passed' if neck_fine else 'NOT passed'}")
g0, g1 = share(gate_first), share(gate_new)
age_fine = not (g0[1] >= 12 and g1[1] >= 12 and g1[0] / g1[1] - g0[0] / g0[1] > AGE_MORE)
log(c, f"idcheck age: {'passed' if age_fine else 'NOT passed'}; gate 0 on the whole figures drawn with nothing named (measured, not kept): first lock turned down "
       f"{share(gate_first)[0]} of {share(gate_first)[1]} (age read, middle: {age(gate_first)}), new lock {share(gate_new)[0]} of "
       f"{share(gate_new)[1]} (age read, middle: {age(gate_new)})")
log(c, f"idcheck expressions: the first lock holds {len(h_first)} of {len(EXPR)} ({', '.join(h_first) or 'none'}); "
       f"the new lock holds {len(h_new)} ({', '.join(h_new) or 'none'}); rule {stage.expr_rule(V1_LIVE)} "
       f"({'v1' if V1_LIVE else 'stage-2'} live lock); expression check {'passed' if expr_ok else 'NOT passed'}")

# Proof sheets from the new lock (still loaded). The expression sheet shows the better render of each.
best = {}
for i, (name, two) in enumerate(x_new.items()):
    j = max((0, 1), key=lambda j: (two[j]["held"], two[j]["gate"], two[j]["shows"], two[j]["arc"] or 0))
    best[name] = proof / f"x-{i + 1}-{name}-{j + 1}.png"
def cell(name, text, w, h, seed):
    g = G(seed)
    img = pipe(text, negative_prompt=neg, width=w, height=h, num_inference_steps=30, guidance_scale=5.0, generator=g).images[0]
    img = refine(text, negative_prompt=neg, image=img.resize((w * 3 // 2, h * 3 // 2), Image.LANCZOS),
                 strength=0.35, num_inference_steps=30, guidance_scale=5.0, generator=g).images[0]
    ok, gg = gate.check(img); e = face.embed(img) if ok else None
    if not ok:
        log(c, f"idcheck gate0 reject {name} {gg}"); img = Image.new("RGB", img.size, (70, 70, 70))
    img.save(proof / f"{name}.png")
    return None if e is None else round(float(cos(hero_emb, e[0])), 3)
WEAR = [wardrobe_text(c, "signature", random.Random(int(c["id"]) + 7)), "a simple long-sleeved linen travel outfit",
        "a light summer dress with short sleeves and a round neckline"]
if c["kind"] == "player":
    WEAR[2] = "a loose long-sleeved silk tunic and wide trousers"
POSE = ["standing facing the camera, arms relaxed at her sides", "walking toward camera", "sitting on a stone ledge, legs crossed"]
body_rows = {}
for i, wear in enumerate(WEAR):
    for j, pose in enumerate(POSE):
        text = (f"{c['trigger']}, full body photograph of {subject(c)}, {his_her(c, pose)}, wearing {wear}, "
                f"in {c['land'] or 'a sunlit courtyard'}, {c['light'] or 'soft window light'}, neutral expression, "
                f"{LOOK}, {c['heritage']} face, {HOUSE_POS}")
        body_rows[f"body-{i + 1}{j + 1}"] = cell(f"body-{i + 1}{j + 1}", text, 832, 1216, 63000 + 10 * i + j)
contact_sheet(sorted(proof.glob("body-*.png")), cdir(c, "review") / f"{tag}proof-body.jpg", cols=3)
contact_sheet([best[n] for n in EXPR], cdir(c, "review") / f"{tag}proof-expr.jpg", cols=4)
del pipe; torch.cuda.empty_cache()
accepted = bool(body_ok and expr_ok and neck_fine and age_fine)
report = {"accepted": accepted, "body_ok": bool(body_ok), "expr_ok": bool(expr_ok), "neck_ok": bool(neck_fine), "age_ok": bool(age_fine),
          "neck": {"cap": cap, "first": k_first, "new": k_new, "reads_first": n_first, "reads_new": n_new},
          "bars": {"reads": READS, "need": NEED, "gap": GAP, "drift": DRIFT, "close": STILL_HER, "shown": SHOWN, "held": HELD, "expr_rule": stage.expr_rule(V1_LIVE), "live_stage": "v1" if V1_LIVE else "stage2",
                   "age_more": AGE_MORE},
          "push": {"lead": lead, "against": against}, "reference": m_ref, "first_alone": m_first, "new_alone": m_new,
          "width": {"reference": w_ref, "first": w_first, "new": w_new, "new_told": w_new_told}, "body": why,
          "reads": {"reference": ref, "first": alone, "new": got}, "not_read": not_read,
          "gate_turned_down": {"first": gate_first, "new": gate_new},
          "held_first": h_first, "held_new": h_new, "expressions_first": x_first, "expressions_new": x_new,
          "proof_body": body_rows, "minutes": round((time.time() - t0) / 60, 1)}
(where / ("check-dry.json" if DRY else "check.json")).write_text(json.dumps(report, indent=1))
log(c, f"idcheck: {'accepted' if accepted else 'NOT accepted'} (body {body_ok}, neck {neck_fine}, expressions {expr_ok}, age {age_fine}); "
       f"proof body match to hero {body_rows}")
if DRY:
    sys.exit(0)
if not accepted:
    print("body, neck, expression or age check not passed; the first lock stands", file=sys.stderr); sys.exit(3)
# The new lock takes the first one's place. The first is kept beside it; what was rendered with it
# is set aside, so the lane renders the anchors again and nothing of the first lock ships with the second.
if not v1.exists():
    shutil.copy2(live, v1)
tmp = cdir(c, "lora") / f"{c['trigger']}.safetensors.part"
shutil.copy(new, tmp); os.replace(tmp, live)
old = cdir(c, "anchors", "v1")
for p in list(cdir(c, "anchors").glob("*.png")) + [cdir(c, "anchors") / "anchors.json"]:
    if p.exists() and p.name not in ("hero.png", "hero-face.png"):
        shutil.move(str(p), old / p.name)
if (cdir(c) / "deliver").exists() and not (cdir(c) / "deliver-v1").exists():
    shutil.move(str(cdir(c) / "deliver"), str(cdir(c) / "deliver-v1"))
log(c, "idcheck: the retrained lock replaces the first one (kept as -v1)")
