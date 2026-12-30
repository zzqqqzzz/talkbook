#!/usr/bin/env python3
"""Parts of the review redraw put together by hand (Pillow python): python3 panels/foundation/comp_review.py 4-29"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageChops, ImageFont
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); C = R + "/studio/panel-candidates/foundation/review/"
W, H = 1344, 768
def full(im): return im.crop((58, 48, W - 58, H - 44)).resize((W, H), Image.LANCZOS)
def cutout(path, thresh=40):
    im = Image.open(path).convert("RGB").crop((60, 110, 1284, 640)); m = im.copy()
    for p in ((2, 2), (im.width - 3, 2), (2, im.height - 3), (im.width - 3, im.height - 3)): ImageDraw.floodfill(m, p, (0, 255, 0), thresh=thresh)
    a = Image.new("L", im.size); a.putdata([0 if q == (0, 255, 0) else 255 for q in m.get_flattened_data()])
    a = a.filter(ImageFilter.MinFilter(11)).filter(ImageFilter.MaxFilter(11)); return im.crop(a.getbbox()), a.crop(a.getbbox())
def p4_29():
    im = Image.open(C + "4-29.t1.png").convert("RGB"); K = 4; x0, y0, n = 538, 202, 320
    b = im.crop((x0, y0, x0 + n, y0 + n)).resize((n*K, n*K), Image.LANCZOS); d = ImageDraw.Draw(b); cx, cy = 160*K, 160*K
    def star(r1, r2, dx, dy, fill, line=None):
        pts = []
        for i in range(32):
            a = math.pi*i/16 - math.pi/2; r = r1 if i % 2 == 0 else r2; pts.append((cx + dx + math.cos(a)*r*K, cy + dy + math.sin(a)*r*K))
        d.polygon(pts, fill=fill)
        if line: d.line(pts + pts[:2], fill=line, width=9, joint="curve")
    ink = (24, 20, 20); 
    d.ellipse((cx-130*K, cy-126*K, cx+140*K, cy+142*K), fill=(14, 15, 18)); d.ellipse((cx-134*K, cy-134*K, cx+134*K, cy+134*K), fill=(150, 104, 42), outline=ink, width=11)
    d.ellipse((cx-124*K, cy-124*K, cx+124*K, cy+124*K), fill=(62, 40, 30), outline=ink, width=7); star(118, 80, 0, 0, (226, 172, 52), ink)
    d.ellipse((cx-72*K, cy-72*K, cx+72*K, cy+72*K), fill=(240, 196, 78), outline=ink, width=9); d.ellipse((cx-60*K, cy-62*K, cx+46*K, cy+36*K), fill=(250, 216, 112))
    ship, a = cutout(R + "/assets/cast/cruiser/main_full.png"); w = 232*K; h = round(ship.height*w/ship.width)
    ship = ImageOps.colorize(ImageOps.autocontrast(ship.convert("L")), (40, 28, 18), (255, 244, 206), (190, 128, 44)).resize((w, h), Image.LANCZOS); a = a.resize((w, h), Image.LANCZOS)
    pos = (cx - w//2, cy - h//2); o = Image.new("L", b.size); o.paste(a, pos); b.paste(ink, (0, 0), o.filter(ImageFilter.MaxFilter(17))); b.paste(ship, pos, a)
    im.paste(b.resize((n, n), Image.LANCZOS), (x0, y0)); full(im).save(C + "4-29.pil.png")
def p2_06b():
    im = Image.open(C + "2-06b.t1.png").convert("RGB"); d = ImageDraw.Draw(im)      # one man too many in the doorway: painted out
    wall, floor = im.getpixel((366, 320)), im.getpixel((420, 575)); print(wall, floor)
    d.polygon([(374, 334), (458, 334), (469, 340), (469, 549), (361, 549), (361, 492), (377, 492), (386, 472), (386, 436), (384, 420), (380, 396)], fill=wall)
    d.polygon([(361, 436), (365, 436), (367, 458), (363, 476), (366, 492), (361, 492)], fill=wall)
    d.line((361, 551, 469, 551), fill=(140, 128, 108), width=2); im.save(C + "2-06b.pil.png")
def p3_40():
    a, b = (Image.open(C + "3-40.t%d.png" % k).convert("RGB") for k in (2, 1)); m = Image.new("L", (W, H)); ImageDraw.Draw(m).rectangle((0, 432, W, H), fill=255)
    a.paste(b, (0, 0), m.filter(ImageFilter.GaussianBlur(9))); a.save(C + "3-40.pil.png")
if __name__ == "__main__":
    for i in sys.argv[1:]: globals()["p" + i.replace("-", "_")]()
