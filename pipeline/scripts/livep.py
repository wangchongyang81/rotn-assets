"""An expression moved from one face onto another picture (LivePortrait, MIT licence; the owner
allowed it on 2026-12-10).

The identity audit found that nothing which draws a character's face can also make it move: her
lock and the set engine both hold the calm face of her hero. LivePortrait does not draw a face. It
takes a picture of her (the source), reads the expression off another face (the driver) and warps
the source's own face to it, so the identity stays the source's. Only the expression is moved
(animation_region "exp"): the head's pose, the hair, the clothes and the background stay as they
are in the source, and the moved face is set back into the full picture.

Code: vendor/LivePortrait (github.com/KwaiVGI/LivePortrait at commit 9b294b3). Weights:
models/liveportrait (huggingface.co/KlingTeam/LivePortrait). Its own Python packages sit in
vendor/lp-deps, beside the pipeline's environment and not in it. It finds faces with insightface,
as the rest of the pipeline does (the same non-commercial licence note applies).
Drivers: models/liveportrait/drivers (drivers.py)."""
import os, sys, tempfile
from common import ROOT, Image

VENDOR = ROOT / "vendor" / "LivePortrait"; DEPS = ROOT / "vendor" / "lp-deps"

class Mover:
    def __init__(self):
        for p in (str(DEPS), str(VENDOR)):          # appended: the pipeline's own modules and packages come first
            if p not in sys.path:
                sys.path.append(p)
        from src.config.argument_config import ArgumentConfig
        from src.config.inference_config import InferenceConfig
        from src.config.crop_config import CropConfig
        from src.live_portrait_pipeline import LivePortraitPipeline
        self.Args = ArgumentConfig; self.base = dict(animation_region="exp", flag_crop_driving_video=True)
        a = ArgumentConfig(**self.base)
        pick = lambda cls: cls(**{k: v for k, v in a.__dict__.items() if hasattr(cls, k)})
        self.pipe = LivePortraitPipeline(inference_cfg=pick(InferenceConfig), crop_cfg=pick(CropConfig))
        self.cfg = self.pipe.live_portrait_wrapper.inference_cfg
        self.tmp = tempfile.mkdtemp(prefix="livep-")

    def move(self, source, driver, strength=1.0):
        """The picture at `source` with the expression of the face at `driver`, or None when
        LivePortrait cannot use one of them (no face found). `strength` scales how far the face moves."""
        self.cfg.driving_multiplier = float(strength)
        args = self.Args(source=str(source), driving=str(driver), output_dir=self.tmp, **self.base)
        try:
            wfp, both = self.pipe.execute(args)
        except Exception as e:                      # it raises on a picture with no face
            print(f"livep: {type(e).__name__}: {e}", flush=True); return None
        img = Image.open(wfp).convert("RGB"); img.load()
        for f in (wfp, both):
            if f and os.path.exists(f):
                os.remove(f)
        return img
