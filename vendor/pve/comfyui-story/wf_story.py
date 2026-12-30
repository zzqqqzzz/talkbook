# -*- coding: utf-8 -*-
"""ComfyUI API-format workflow builders for the story pipeline.

build_keyframe -- Qwen-Image-Edit 2509 (+ 4-step Lightning LoRA): put the person from
                  the reference photo into a described scene, keeping their identity.
build_shot     -- Wan 2.2 I2V 14B (+ 4-step lightx2v LoRAs): animate that still.

Both mirror ComfyUI's own templates (image_qwen_image_edit_2509,
video_wan2_2_14B_i2v), so sampler settings match what those were tuned for.
"""

# Wan's stock negative prompt, shared with the faceswap pipeline.
NEG = ("色调艳丽，过曝，静态，细节模糊不清，字幕，风格，作品，画作，画面，静止，整体发灰，最差质量，低质量，"
       "JPEG压缩残留，丑陋的，残缺的，多余的手指，画得不好的手部，画得不好的脸部，畸形的，毁容的，形态畸形的肢体，"
       "手指融合，静止不动的画面，杂乱的背景，三条腿，背景人很多，倒着走")

QWEN_UNET = "qwen_image_edit_2509_fp8_e4m3fn.safetensors"
QWEN_LORA = "Qwen-Image-Edit-2509-Lightning-4steps-V1.0-bf16.safetensors"
QWEN_CLIP = "qwen_2.5_vl_7b_fp8_scaled.safetensors"
QWEN_VAE = "qwen_image_vae.safetensors"

WAN_HIGH = "wan2.2_i2v_high_noise_14B_fp8_scaled.safetensors"
WAN_LOW = "wan2.2_i2v_low_noise_14B_fp8_scaled.safetensors"
WAN_LORA_HIGH = "wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise.safetensors"
WAN_LORA_LOW = "wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors"
WAN_CLIP = "umt5_xxl_fp8_e4m3fn_scaled.safetensors"
WAN_VAE = "wan_2.1_vae.safetensors"          # 2.2 14B uses the 2.1 VAE; only 5B differs


# At cfg > 1 the negative branch is actually evaluated, so this is only used in
# strict mode. The duplicate-figure terms are the ones that earn their place.
KEY_NEG = ("two identical people, duplicate person, twin, cloned figure, extra limbs, "
           "deformed hands, unwanted bystander in the background, modern clothing, "
           "modern military uniform, wristwatch, text, watermark, signature, blurry, "
           "low quality, cartoon, illustration, painting")


def build_keyframe(ref, prompt, width, height, seed, steps=4, cfg=1.0,
                   ref2=None, prefix="key", lora_strength=1.0, shift=3.0,
                   lora=True, neg=""):
    """Qwen-Image-Edit 2509: reference person -> one still of them in `prompt`'s scene.

    The KSampler runs at denoise 1.0, so the empty latent contributes only its
    dimensions -- that is what lets the output aspect differ from the input photo.
    `ref2` is an optional second reference (e.g. the previous keyframe) to carry
    wardrobe and lighting across shots.

    `lora=False` drops the 4-step Lightning LoRA. Pair it with steps=20 and cfg=2.5
    (the "Comfy Original" column in ComfyUI's own template) when the shot needs the
    model to actually obey the prompt -- relative sizes, unusual props, "exactly one
    of them". Roughly 5x slower per still, and it makes `neg` take effect.
    """
    # image1 is scaled to a supported bucket, matching ComfyUI's own template;
    # extra references go in raw, as the template does for image2/image3.
    # ref=None drops the reference entirely and the node becomes a plain text-to-image
    # encoder -- needed for shots the actor is not in, where handing the model his
    # photograph paints his face onto whoever else is in frame.
    enc = {"clip": ["30", 0], "vae": ["31", 0]}
    if ref:
        enc["image1"] = ["40", 0]
    if ref2:
        enc["image2"] = ["43", 0]

    wf = {
      "28": {"class_type": "UNETLoader", "inputs": {
             "unet_name": QWEN_UNET, "weight_dtype": "default"}},
      "32": {"class_type": "ModelSamplingAuraFlow", "inputs": {
             "model": ["29" if lora else "28", 0], "shift": shift}},
      "33": {"class_type": "CFGNorm", "inputs": {"model": ["32", 0], "strength": 1.0}},
      "30": {"class_type": "CLIPLoader", "inputs": {
             "clip_name": QWEN_CLIP, "type": "qwen_image", "device": "default"}},
      "31": {"class_type": "VAELoader", "inputs": {"vae_name": QWEN_VAE}},

      "34": {"class_type": "TextEncodeQwenImageEditPlus", "inputs": dict(enc, prompt=prompt)},
      "35": {"class_type": "TextEncodeQwenImageEditPlus", "inputs": dict(enc, prompt=neg)},

      "36": {"class_type": "EmptySD3LatentImage", "inputs": {
             "width": width, "height": height, "batch_size": 1}},
      "37": {"class_type": "KSampler", "inputs": {
             "model": ["33", 0], "positive": ["34", 0], "negative": ["35", 0],
             "latent_image": ["36", 0], "seed": seed, "steps": steps, "cfg": cfg,
             "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}},
      "38": {"class_type": "VAEDecode", "inputs": {"samples": ["37", 0], "vae": ["31", 0]}},
      "42": {"class_type": "SaveImage", "inputs": {"images": ["38", 0], "filename_prefix": prefix}},
    }
    if ref:
        wf["39"] = {"class_type": "LoadImage", "inputs": {"image": ref}}
        wf["40"] = {"class_type": "FluxKontextImageScale", "inputs": {"image": ["39", 0]}}
    if lora:
        wf["29"] = {"class_type": "LoraLoaderModelOnly", "inputs": {
            "model": ["28", 0], "lora_name": QWEN_LORA, "strength_model": lora_strength}}
    if ref2:
        wf["43"] = {"class_type": "LoadImage", "inputs": {"image": ref2}}
    return wf


def build_shot(start, prompt, width, height, length, seed, steps=4, cfg=1.0,
               fps=16, shift=5.0, prefix="shot", neg=NEG, boundary=2):
    """Wan 2.2 I2V 14B: animate `start` for `length` frames.

    Wan 2.2 splits denoising between two experts -- the high-noise model runs steps
    0..`boundary` and hands its leftover noise to the low-noise model for the rest.
    `length` must be 4n+1.
    """
    if (length - 1) % 4:
        raise ValueError("length %d invalid: (length-1) must be divisible by 4" % length)

    return {
      "1":  {"class_type": "UNETLoader", "inputs": {"unet_name": WAN_HIGH, "weight_dtype": "default"}},
      "2":  {"class_type": "LoraLoaderModelOnly", "inputs": {
             "model": ["1", 0], "lora_name": WAN_LORA_HIGH, "strength_model": 1.0}},
      "3":  {"class_type": "ModelSamplingSD3", "inputs": {"model": ["2", 0], "shift": shift}},
      "4":  {"class_type": "UNETLoader", "inputs": {"unet_name": WAN_LOW, "weight_dtype": "default"}},
      "5":  {"class_type": "LoraLoaderModelOnly", "inputs": {
             "model": ["4", 0], "lora_name": WAN_LORA_LOW, "strength_model": 1.0}},
      "6":  {"class_type": "ModelSamplingSD3", "inputs": {"model": ["5", 0], "shift": shift}},

      "7":  {"class_type": "CLIPLoader", "inputs": {
             "clip_name": WAN_CLIP, "type": "wan", "device": "default"}},
      "8":  {"class_type": "VAELoader", "inputs": {"vae_name": WAN_VAE}},
      "9":  {"class_type": "CLIPTextEncode", "inputs": {"clip": ["7", 0], "text": prompt}},
      "10": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["7", 0], "text": neg}},

      "11": {"class_type": "LoadImage", "inputs": {"image": start}},
      "12": {"class_type": "ImageScale", "inputs": {
             "image": ["11", 0], "upscale_method": "lanczos",
             "width": width, "height": height, "crop": "center"}},
      "13": {"class_type": "WanImageToVideo", "inputs": {
             "positive": ["9", 0], "negative": ["10", 0], "vae": ["8", 0],
             "width": width, "height": height, "length": length, "batch_size": 1,
             "start_image": ["12", 0]}},

      "14": {"class_type": "KSamplerAdvanced", "inputs": {
             "model": ["3", 0], "add_noise": "enable", "noise_seed": seed,
             "steps": steps, "cfg": cfg, "sampler_name": "euler", "scheduler": "simple",
             "positive": ["13", 0], "negative": ["13", 1], "latent_image": ["13", 2],
             "start_at_step": 0, "end_at_step": boundary,
             "return_with_leftover_noise": "enable"}},
      "15": {"class_type": "KSamplerAdvanced", "inputs": {
             "model": ["6", 0], "add_noise": "disable", "noise_seed": 0,
             "steps": steps, "cfg": cfg, "sampler_name": "euler", "scheduler": "simple",
             "positive": ["13", 0], "negative": ["13", 1], "latent_image": ["14", 0],
             "start_at_step": boundary, "end_at_step": 10000,
             "return_with_leftover_noise": "disable"}},

      "16": {"class_type": "VAEDecode", "inputs": {"samples": ["15", 0], "vae": ["8", 0]}},
      "17": {"class_type": "CreateVideo", "inputs": {"images": ["16", 0], "fps": fps, "bit_depth": 8}},
      "18": {"class_type": "SaveVideo", "inputs": {
             "video": ["17", 0], "filename_prefix": prefix, "format": "auto", "codec": "auto"}},
    }
