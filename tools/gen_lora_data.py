#!/usr/bin/env python3
"""Training images for a character LoRA, drawn from the cast sheet with Qwen-Image-Edit 2509 (4090 ComfyUI).

  python3 tools/gen_lora_data.py assets/foundation-cast.json hardin:young [--fast] [--force]

Writes lora/<work>/<id>-<form>/NN.png plus NN.txt captions ("<token>, <pose and setting>"). The caption names the
pose and the place but not the face, hair, build or clothes: those are what the LoRA must tie to the token.
Why LoRAs at all (2026-12-23): text descriptions drifted (Hardin drawn fat in five EP4 panels); Qwen-Edit with
several cast sheets as references mixed up who was who. One character per image here, so nothing can mix.
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_cast import render, comfy          # noqa: E402
from wf_story import build_keyframe         # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
# (pose and setting) -- varied angle, framing, expression and background so only the identity is constant
SHOTS = [
    "head-and-shoulders portrait, three-quarter view facing left, calm expression, plain warm grey background",
    "head-and-shoulders portrait, side profile facing right, thoughtful expression, plain teal background",
    "close-up of the face, looking straight at the viewer, slight wry smile, plain cream background",
    "waist-up, talking and gesturing with one open hand, in a plain office with a window",
    "full body, walking briskly toward the viewer along a stone corridor",
    "full body, sitting relaxed in a leather armchair, legs crossed, in a dim study",
    "waist-up, arms crossed, frowning, in front of a bookshelf",
    "waist-up, laughing heartily, head tilted back, plain ochre background",
    "full body seen from behind, turning his head to look over his shoulder, in a large hall",
    "waist-up, seated at a desk writing with a pen, lamp light from the side",
    "full body, standing and pointing at something off to the side, outdoors on a plaza at dusk",
    "low-angle view from below, waist-up, looking down with confidence, sky behind",
    "high-angle view from above, full body, standing alone in a bare stone room",
    "waist-up, holding a glass of wine, smiling slightly, at an evening reception",
    "head-and-shoulders, surprised expression, eyebrows raised, plain light-grey background",
    "full body, standing still with hands clasped behind his back, looking out of a tall window",
]
TMPL = ("Draw the same person as in image 1 in a new picture: exactly the same face, hair, age, body build and clothes as in "
        "image 1. {shot}. One person only. Same Franco-Belgian comic album art style as image 1: fine uniform black ink outlines, "
        "flat colour fills, muted teal, ochre, rust red and cream palette. No text.")
NEG = "photograph, photorealistic, 3d render, two people, duplicate person, extra limbs, deformed hands, text, watermark, blurry"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cast")
    ap.add_argument("look", help="id or id:form")
    ap.add_argument("--fast", action="store_true", help="4-step Lightning LoRA instead of 20 steps")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    cast = json.load(open(a.cast, encoding="utf-8"))
    work = os.path.basename(a.cast).replace("-cast.json", "")
    cid, _, form = a.look.partition(":")
    ch = next(c for c in cast["characters"] if c["id"] == cid)
    fm = next(f for f in ch["forms"] if f["form"] == form) if form else ch["forms"][0]
    sheet = os.path.join(ROOT, "assets", "cast", cid, fm["form"] + "_full.png")
    out = os.path.join(ROOT, "lora", work, "%s-%s" % (cid, fm["form"]))
    os.makedirs(out, exist_ok=True)
    token = "%s%stb" % (cid, fm["form"] if fm["form"] != "main" else "")
    ref = comfy.upload(sheet, subfolder="talkbook")
    for i, shot in enumerate(SHOTS):
        png, txt = os.path.join(out, "%02d.png" % i), os.path.join(out, "%02d.txt" % i)
        open(txt, "w", encoding="utf-8").write("%s, %s\n" % (token, shot))
        if os.path.exists(png) and not a.force:
            continue
        w, h = (1024, 1024) if ("portrait" in shot or "close-up" in shot or "head-and" in shot) else (832, 1216)
        wf = (build_keyframe(ref, TMPL.format(shot=shot), w, h, 100 + i, prefix="talkbook_lora")
              if a.fast else build_keyframe(ref, TMPL.format(shot=shot), w, h, 100 + i, steps=20, cfg=2.5,
                                            lora=False, neg=NEG, prefix="talkbook_lora"))
        t = render(wf, png)
        print("%s %02d %5.1fs  %s" % (token, i, t, shot[:50]), flush=True)
    print("token:", token, "->", out)


if __name__ == "__main__":
    main()
