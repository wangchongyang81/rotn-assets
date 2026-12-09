"""InstantID on the project checkpoint (art-bible 14, step 4): the hero's ArcFace embedding conditions
a face-keypoint ControlNet (the IdentityNet), so a render holds the hero's face far more tightly than
IP-Adapter Plus Face, which only sees a CLIP view of the crop. Over 16 tries each, Bhavani's set
centroid sat 0.838 from her hero (IP-Adapter: 0.652) and Vrata's 0.822, whose hero IP-Adapter could
not carry at all (median 0.318). IP-Adapter Plus Face still runs beside it for what the IdentityNet
does not see: the hero's hair and skin.
A try is two passes on the same weights and seed: a short plain-SDXL draft of the prompt gives the
composition and the face keypoints, then InstantID renders the prompt with the hero's face there.
The draft is never saved. Models: setup.sh (InstantX/InstantID, insightface antelopev2)."""
import importlib.util, os
import numpy as np
import torch
import torch.nn.functional as F
from common import MODELS, ROOT, Long, load_sdxl

VENDOR = ROOT / "vendor" / "pipeline_stable_diffusion_xl_instantid.py"   # diffusers community pipeline, pinned in setup.sh
DRAFT_STEPS = 14
# The face tokens' strength in the UNet as a share of the IdentityNet's, and the face pass's guidance.
# InstantID's own defaults (tokens at 0.8, guidance 5) gave a hard, over-contrasted look that a lock
# would learn, and on these faces the identity sits in the IdentityNet: one Bhavani render scored
# 0.827 to the hero with the tokens, 0.806 without, and 0.805 without at guidance 3.5, where the light
# went back to the house look. Over 16 tries the set centroid was 0.827 at the defaults and 0.838 with
# the tokens off at guidance 3.5. So the tokens are off; ROTN_IID_ADAPTER turns them back on.
ADAPTER = float(os.environ.get("ROTN_IID_ADAPTER", "0"))
GUIDANCE = float(os.environ.get("ROTN_IID_CFG", "3.5"))
# The IdentityNet holds the face and nothing else: Mahati's shaved head came out with hair in 18 of
# 18 kept images, and buns and chignons varied from image to image. IP-Adapter Plus Face reads the
# hero's head crop as a picture, so it carries the hair, its colour and the skin, as it did when it
# was the whole engine. It runs beside the IdentityNet, in both passes, at this strength.
LOOK = float(os.environ.get("ROTN_IID_LOOK", "0.5"))
_spec = importlib.util.spec_from_file_location("rotn_instantid_vendor", VENDOR)
vendor = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(vendor)


class _Pipeline(vendor.StableDiffusionXLInstantIDPipeline):
    def check_inputs(self, prompt, prompt_2, image, callback_steps, negative_prompt, negative_prompt_2, prompt_embeds,
                     negative_prompt_embeds, pooled_prompt_embeds, negative_pooled_prompt_embeds, scale, start, end, tensors):
        # The community pipeline passes these by position, in an order diffusers 0.35 has since changed
        # (two IP-Adapter arguments now sit before the negative pooled embeds): hand them over by name.
        super().check_inputs(prompt, prompt_2, image, callback_steps, negative_prompt, negative_prompt_2, prompt_embeds,
                             negative_prompt_embeds, pooled_prompt_embeds,
                             negative_pooled_prompt_embeds=negative_pooled_prompt_embeds,
                             controlnet_conditioning_scale=scale, control_guidance_start=start,
                             control_guidance_end=end, callback_on_step_end_tensor_inputs=tensors)


class _FaceAttn(torch.nn.Module):
    """Cross-attention over the prompt tokens, InstantID's face tokens and IP-Adapter Plus Face's look
    tokens, on scaled_dot_product_attention. `state` is shared by every layer: InstantID's tokens are
    off for the draft pass and on with a scale for the face pass; the look tokens (a pair: for the
    unconditional and the conditional half of the batch) run in both. The vendored InstantID
    processor builds full attention maps instead: the same image to within 0.6 of 255 per pixel, in
    9.5 s where this takes 7.1 s."""
    def __init__(self, src, look, state):
        super().__init__()
        self.to_k_ip, self.to_v_ip, self.n, self.state = src.to_k_ip, src.to_v_ip, src.num_tokens, state
        self.k_look, self.v_look = look

    def __call__(self, attn, hidden_states, encoder_hidden_states=None, attention_mask=None, temb=None, **kw):
        b, heads = hidden_states.shape[0], attn.heads
        split = lambda t: t.view(b, -1, heads, t.shape[-1] // heads).transpose(1, 2)
        q = split(attn.to_q(hidden_states)); text = encoder_hidden_states; on = self.state["on"]
        if on:
            text, ip = text[:, :-self.n], text[:, -self.n:]
        out = F.scaled_dot_product_attention(q, split(attn.to_k(text)), split(attn.to_v(text)))
        if on and self.state["scale"]:
            out = out + self.state["scale"] * F.scaled_dot_product_attention(q, split(self.to_k_ip(ip)), split(self.to_v_ip(ip)))
        if self.state["look"]:
            tok = self.state["tokens"][-b:]
            out = out + self.state["look"] * F.scaled_dot_product_attention(q, split(self.k_look(tok)), split(self.v_look(tok)))
        out = out.transpose(1, 2).reshape(b, -1, attn.to_q.out_features)
        return attn.to_out[1](attn.to_out[0](out)) / attn.rescale_output_factor


class InstantID:
    def __init__(self, hero_crop):
        from diffusers import ControlNetModel
        from diffusers.models.attention_processor import AttnProcessor2_0
        from insightface.app import FaceAnalysis
        self.draft = load_sdxl(); p = self.draft.pipe
        # diffusers loads IP-Adapter Plus Face and projects the hero crop to its 16 look tokens. The
        # tokens and each layer's key and value maps are kept; diffusers' own adapter plumbing then
        # comes out again, because the UNet runs on the processors set below.
        p.load_ip_adapter(str(MODELS / "ipadapter"), subfolder="sdxl_models",
                          weight_name="ip-adapter-plus-face_sdxl_vit-h.safetensors",
                          image_encoder_folder="models/image_encoder")
        with torch.no_grad():
            seen = p.prepare_ip_adapter_image_embeds(hero_crop, None, "cuda", 1, True)
            tokens = p.unet.encoder_hid_proj(seen)[0][:, 0]      # [2, 16, 2048]: a blank image, then the hero
        look = {k: (a.to_k_ip[0], a.to_v_ip[0]) for k, a in p.unet.attn_processors.items() if hasattr(a, "to_k_ip")}
        p.unload_ip_adapter()
        net = ControlNetModel.from_pretrained(MODELS / "instantid" / "ControlNetModel", torch_dtype=torch.float16).to("cuda")
        pipe = _Pipeline(
            vae=p.vae, text_encoder=p.text_encoder, text_encoder_2=p.text_encoder_2, tokenizer=p.tokenizer,
            tokenizer_2=p.tokenizer_2, unet=p.unet, controlnet=net, scheduler=p.scheduler)
        pipe.set_progress_bar_config(disable=True)
        pipe.load_ip_adapter_instantid(str(MODELS / "instantid" / "ip-adapter.bin"))
        self.state = {"on": False, "scale": 0.8, "look": LOOK, "tokens": tokens}
        p.unet.set_attn_processor({k: _FaceAttn(a, look[k], self.state) if hasattr(a, "to_k_ip") else AttnProcessor2_0()
                                   for k, a in p.unet.attn_processors.items()})
        self.pipe = Long(pipe)
        # antelopev2's glintr100 is the embedding InstantID was trained on; buffalo_l (common.Face) keeps
        # scoring, so the set is measured by a model that did not condition it.
        self.app = FaceAnalysis(name="antelopev2", root=str(MODELS / "insightface"),
                                allowed_modules=["detection", "recognition"],
                                providers=["CUDAExecutionProvider", "CPUExecutionProvider"])
        self.app.prepare(ctx_id=0, det_size=(640, 640))
        faces = self.app.get(np.array(hero_crop.convert("RGB"))[:, :, ::-1])
        if not faces:
            raise RuntimeError("InstantID: no face in the hero crop")
        self.emb = max(faces, key=lambda f: (f.bbox[2] - f.bbox[0]) * (f.bbox[3] - f.bbox[1])).embedding

    def face(self, img):
        """(box, five keypoints) of the face when the image shows exactly one, else None."""
        boxes, kps = self.app.det_model.detect(np.array(img.convert("RGB"))[:, :, ::-1], max_num=0, metric="default")
        return (boxes[0][:4], kps[0]) if len(boxes) == 1 else None

    def render(self, prompt, negative_prompt, width, height, seed, scale=0.8, steps=30, accept=None):
        """One image. None when the draft shows no face or more than one; False when accept(draft, box)
        turns the draft down, which saves the face pass (two thirds of a try) on a composition the
        caller would drop anyway."""
        kw = dict(negative_prompt=negative_prompt, width=width, height=height)
        self.state["on"] = False
        draft = self.draft(prompt, num_inference_steps=DRAFT_STEPS, guidance_scale=5.0,
                           generator=torch.Generator("cuda").manual_seed(seed), **kw).images[0]
        found = self.face(draft)
        if found is None:
            return None
        box, kps = found
        if accept is not None and not accept(draft, box):
            return False
        self.state.update(on=True, scale=scale * ADAPTER)
        try:
            return self.pipe(prompt, image=vendor.draw_kps(draft, kps), image_embeds=self.emb,
                             controlnet_conditioning_scale=scale, num_inference_steps=steps, guidance_scale=GUIDANCE,
                             generator=torch.Generator("cuda").manual_seed(seed), **kw).images[0]
        finally:
            self.state["on"] = False
