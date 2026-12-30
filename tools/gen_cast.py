#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Character sheets from a cast JSON: one full-body and one headshot per form.

  full-body  Z-Image Turbo, text-to-image, from style + appearance
  headshot   Qwen-Image-Edit 2509 with the full-body as reference, so the face matches

Output: <out>/<id>/<form>_full.png, <form>_head.png, and <out>/_sheet.png (contact sheet).
Resumable: existing files are kept unless --force.

  python3 tools/gen_cast.py assets/foundation-cast.json --only daneel,seldon,mule
"""
import argparse, json, os, subprocess, sys, time, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
PVE = os.environ.get("PVE_DIR", os.path.join(HERE, "..", "..", "pve"))
sys.path.insert(0, os.path.join(PVE, "comfyui-faceswap"))
sys.path.insert(0, os.path.join(PVE, "comfyui-story"))
import comfy                      # noqa: E402  HTTP client (pve/comfyui-faceswap)
from wf_story import build_keyframe  # noqa: E402  Qwen-Image-Edit 2509 workflow

FULL_TMPL = ("{style}. Full-body character design sheet of {appearance}. "
             "Single character standing in a relaxed three-quarter view, the entire figure "
             "visible from the top of the head to the feet with empty space above and below, "
             "plain flat warm light-grey background, no scenery, no props on the ground, "
             "one figure only, no text, no lettering, no speech bubbles.")

HEAD_TMPL = ("Draw a head-and-shoulders portrait of the character in the first image. "
             "Keep exactly the same face, the same nose shape and size, hairstyle, eye colour, costume and the same European "
             "bande dessinee comic art style: clean ink linework, flat cel colours. "
             "Face looking slightly off-camera, calm neutral expression, "
             "plain flat warm light-grey background, one figure only, no text.")

# A robot has no face to keep: "same face" made the model paint a human head onto Speedy (2026-12-19).
HEAD_ROBOT_TMPL = ("Draw a head-and-shoulders portrait of the robot in the first image. "
                   "It must stay a machine: exactly the same metal head, visor or eyes, plating, colours and joints, "
                   "no human face, no skin, no hair. Same European bande dessinee comic art style: clean ink linework, "
                   "flat cel colours. Plain flat warm light-grey background, one figure only, no text.")

# cfg 2.5 makes the negative branch live. Unlike the story pipeline's KEY_NEG this
# must NOT reject "cartoon / illustration" -- that is the style we want.
HEAD_NEG = ("photograph, photorealistic, 3d render, two people, duplicate face, extra limbs, "
            "deformed hands, text, watermark, signature, speech bubble, blurry, low quality")


def zimage(prompt, w, h, seed, prefix, int8=True, steps=8):
    unet = "z_image_turbo_int8_convrot.safetensors" if int8 else "z_image_turbo_bf16.safetensors"
    clip = "qwen_3_4b_fp8_mixed.safetensors" if int8 else "qwen_3_4b.safetensors"
    return {
     "28": {"class_type": "UNETLoader", "inputs": {"unet_name": unet, "weight_dtype": "default"}},
     "11": {"class_type": "ModelSamplingAuraFlow", "inputs": {"model": ["28", 0], "shift": 3}},
     "30": {"class_type": "CLIPLoader", "inputs": {"clip_name": clip, "type": "lumina2", "device": "default"}},
     "27": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["30", 0], "text": prompt}},
     "33": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["27", 0]}},
     "13": {"class_type": "EmptySD3LatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}},
     "3":  {"class_type": "KSampler", "inputs": {"model": ["11", 0], "positive": ["27", 0],
            "negative": ["33", 0], "latent_image": ["13", 0], "seed": seed, "steps": steps,
            "cfg": 1, "sampler_name": "res_multistep", "scheduler": "simple", "denoise": 1}},
     "29": {"class_type": "VAELoader", "inputs": {"vae_name": "ae.safetensors"}},
     "8":  {"class_type": "VAEDecode", "inputs": {"samples": ["3", 0], "vae": ["29", 0]}},
     "9":  {"class_type": "SaveImage", "inputs": {"images": ["8", 0], "filename_prefix": prefix}},
    }


def render(wf, dest, tries=5):
    """Run a workflow and save its image. The ComfyUI host is shared (historedia queues long Qwen-Image-Edit jobs
    on it): a status poll can time out while it loads models, so retry instead of dying."""
    t0 = time.time()
    for k in range(tries):
        try:
            hist = comfy.run(wf, cid="talkbook-cast", quiet=True)
            break
        except (OSError, TimeoutError) as e:          # URLError, socket timeouts
            if k == tries - 1:
                raise
            print("comfy busy or unreachable (%s), retry in 60s" % e, file=sys.stderr, flush=True)
            time.sleep(60)
    imgs = [o for o in comfy.outputs(hist, ("images",)) if str(o.get("filename", "")).endswith(".png")]
    if not imgs:
        raise SystemExit("no image returned for %s" % dest)
    comfy.download(imgs[-1], dest)
    return time.time() - t0


def contact_sheet(out, items):
    """Grid of full-body | headshot pairs via ffmpeg (no Pillow needed)."""
    pairs = [(f, h) for f, h in items if os.path.exists(f) and os.path.exists(h)]
    if not pairs:
        return
    cols = min(4, len(pairs))
    rows = (len(pairs) + cols - 1) // cols
    args, filt, cells = ["ffmpeg", "-y", "-loglevel", "error"], [], []
    for i, (f, h) in enumerate(pairs):
        args += ["-i", f, "-i", h]
        filt.append("[%d]scale=360:640[f%d];[%d]scale=360:360,pad=360:640:0:140:0xE6E2DA[h%d];"
                    "[f%d][h%d]hstack[c%d]" % (2 * i, i, 2 * i + 1, i, i, i, i))
        cells.append("[c%d]" % i)
    total = rows * cols
    for j in range(len(pairs), total):                 # pad the last row with blank cells
        filt.append("color=0xE6E2DA:s=720x640:d=1[c%d]" % j)
        cells.append("[c%d]" % j)
    layout = "|".join("%d_%d" % (720 * (k % cols), 640 * (k // cols)) for k in range(total))
    if total == 1:   # xstack needs at least two inputs
        filt.append("[c0]null[out]")
    else:
        filt.append("%sxstack=inputs=%d:layout=%s[out]" % ("".join(cells), total, layout))
    sheet = os.path.join(out, "_sheet.png")
    subprocess.run(args + ["-filter_complex", ";".join(filt), "-map", "[out]",
                           "-frames:v", "1", sheet], check=True)
    print("sheet  :", sheet)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cast")
    ap.add_argument("--out", default=None, help="default: assets/cast next to the JSON")
    ap.add_argument("--only", default="", help="comma list of id or id:form")
    ap.add_argument("--tier", default="", help="only this tier, e.g. A")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--seed", type=int, default=0, help="added to every per-character seed")
    ap.add_argument("--no-head", action="store_true", help="full-body only (fast style tests)")
    ap.add_argument("--bf16", action="store_true", help="Z-Image bf16 pair instead of int8")
    a = ap.parse_args()

    cast = json.load(open(a.cast, encoding="utf-8"))
    out = a.out or os.path.join(os.path.dirname(os.path.abspath(a.cast)), "cast")
    only = {s.strip() for s in a.only.split(",") if s.strip()}
    done = []

    for ch in cast["characters"]:
        if a.tier and ch.get("tier") != a.tier:
            continue
        if ch.get("ship"):   # spacecraft design sheets are landscape and have no headshot: tools/gen_ships.py
            continue
        for fm in ch["forms"]:
            key = "%s:%s" % (ch["id"], fm["form"])
            if only and ch["id"] not in only and key not in only:
                continue
            d = os.path.join(out, ch["id"])
            os.makedirs(d, exist_ok=True)
            full = os.path.join(d, fm["form"] + "_full.png")
            head = os.path.join(d, fm["form"] + "_head.png")
            seed = (zlib.crc32(key.encode()) + a.seed) & 0xFFFFFFFF

            if a.force or not os.path.exists(full):
                p = FULL_TMPL.format(style=cast["style"], appearance=fm["appearance"])
                t = render(zimage(p, 768, 1344, seed, "talkbook_full", int8=not a.bf16), full)
                print("full   %-22s %5.1fs" % (key, t), flush=True)
            if not a.no_head and (a.force or not os.path.exists(head)):
                ref = comfy.upload(full, subfolder="talkbook")
                wf = build_keyframe(ref, HEAD_ROBOT_TMPL if ch.get("robot") else HEAD_TMPL, 1024, 1024, seed, steps=20, cfg=2.5,
                                    lora=False, neg=HEAD_NEG, prefix="talkbook_head")
                t = render(wf, head)
                print("head   %-22s %5.1fs" % (key, t), flush=True)
            done.append((full, head))

    # the sheet always shows the whole cast, not just what this run drew (--only used to shrink it to the subset)
    every = [(os.path.join(out, ch["id"], fm["form"] + "_full.png"), os.path.join(out, ch["id"], fm["form"] + "_head.png"))
             for ch in cast["characters"] for fm in ch["forms"]]
    contact_sheet(out, every)


if __name__ == "__main__":
    main()
