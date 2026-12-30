#!/usr/bin/env python3
"""Choices of the review redraw (Pillow python). Default: writes <id>.pick.png beside the candidates and old/new comparison sheets.
--install copies them over the panels in use -- only after the user has agreed."""
import json, os, shutil, sys
from PIL import Image, ImageDraw, ImageFont
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); C = R + "/studio/panel-candidates/foundation/review/"
PICK = {"1-08": "1-08.t2", "1-12b": "1-12b.t1", "1-17": "1-17.t2", "1-53": "1-53x.t2", "1-54a": "1-54ay.t2", "1-56b": "1-56b.t2",
 "2-06b": "2-06b.pil", "2-06c": "2-06cy.t1", "2-07": "2-07.t2", "2-40": "2-40.t2",
 "3-08": "3-08.t1", "3-15": "3-15.t2", "3-21": "3-21x.t1", "3-26b": "3-26b.t1", "3-28": "3-28.pil", "3-32b": "3-32bw.t2", "3-35": "3-35.pil", "3-40": "3-40.pil",
 "3-45": "3-45z.t1", "3-53": "3-53.pil", "3-56": "3-56.t1", "3-57": "3-57.t1",
 "4-12": "4-12.t3", "4-17": "4-17.pil", "4-19": "4-19z.t2", "4-21": "4-21x.t2", "4-26": "4-26.pil", "4-29": "4-29.pil", "4-33": "4-33.pil", "4-34a": "4-34a.pil", "4-37": "4-37.t1",
 "4-38": "4-38w.t1", "4-39": "4-39w.t1", "4-40": "4-40.t1", "4-42": "4-42x.t1", "4-44": "4-44.t2", "4-45": "4-45.pil", "4-47": "4-47.t2", "4-48": "4-48.t2", "4-53": "4-53.t1", "4-58": "4-58w.t1", "4-62": "4-62.t2",
 "5-34": "5-34.pil", "5-38": "5-38.t2", "5-54": "5-54.t1"}
CROP = {"4-44": (0, 0, 1316, 752), "3-26b": (384, 140, 1344, 689), "3-21": (330, 120, 1240, 640)}          # people too small in the frame
def pick(p):
    im = Image.open(C + PICK[p] + ".png").convert("RGB"); w, h = im.size
    pale = lambda b: min(im.crop(b).resize((1, 1), Image.BOX).getpixel((0, 0))) > 205
    if p in CROP: im = im.crop(CROP[p]).resize((w, h), Image.LANCZOS)
    elif pale((0, 0, 8, h)) and pale((w - 8, 0, w, h)) and pale((0, 0, w, 6)) and pale((0, h - 6, w, h)): im = im.crop((58, 48, w - 58, h - 44)).resize((w, h), Image.LANCZOS)
    im.save(C + p + ".pick.png")
if __name__ == "__main__":
    ids = json.load(open(R + "/studio/baseline/old-review/ids.json")); assert set(ids) == set(PICK), set(ids) ^ set(PICK); ids = sorted(ids)
    if "--install" in sys.argv:
        only = [a for a in sys.argv[1:] if a[0] != "-"]; ids = [p for p in ids if not only or p in only]
        for p in ids: shutil.copy2(C + p + ".pick.png", R + "/panels/foundation/ep%s/%s.png" % (p[0], p))
        sys.exit("installed %d panels" % len(ids))
    F = ImageFont.truetype("/System/Library/Fonts/STHeiti Medium.ttc", 26); w, h = 640, 366; out = R + "/studio/baseline/old-review/"
    for p in ids: pick(p)
    for n in range(0, len(ids), 9):
        g = ids[n:n + 9]; im = Image.new("RGB", (2*w + 10, len(g)*(h + 8) + 40), "white"); d = ImageDraw.Draw(im); d.text((10, 5), "旧", fill="black", font=F); d.text((w + 20, 5), "新", fill="black", font=F)
        for k, p in enumerate(g):
            for c, f in enumerate((out + p + ".png", C + p + ".pick.png")): im.paste(Image.open(f).convert("RGB").resize((w, h), Image.LANCZOS), (c*(w + 10), 40 + k*(h + 8)))
            d.rectangle((0, 40 + k*(h + 8), 82, 74 + k*(h + 8)), fill="black"); d.text((5, 42 + k*(h + 8)), p, fill="yellow", font=F)
        im.save(out + "compare-%d.jpg" % (n//9 + 1), quality=88)
