#!/usr/bin/env python3
"""Parts of the review redraw put together by hand (Pillow python): python3 panels/foundation/comp_review.py 4-29"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageChops, ImageFont
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); C = R + "/studio/panel-candidates/foundation/review/"
W, H = 1344, 768
Z335 = (996, 27, 1022, 52)     # the stray "Z" on Hummin's hair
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
OLD = R + "/studio/baseline/review/cut/"
def p3_35():
    im = Image.open(OLD + "3-35-old.png").convert("RGB"); x0, y0, x1, y1 = Z335; c = im.getpixel((x0 - 6, (y0 + y1)//2)); print(c)
    m = Image.new("L", im.size); ImageDraw.Draw(m).ellipse(Z335, fill=255); im.paste(c, (0, 0), m.filter(ImageFilter.GaussianBlur(1.5))); im.save(C + "3-35.pil.png")
def p4_34a():
    """K S P glowing on the back of the hand: seen only under ultraviolet light"""
    im = Image.open(C + "4-34a.t2.png").convert("RGB"); f = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 74)
    t = Image.new("L", (300, 110)); ImageDraw.Draw(t).text((150, 55), "K S P", font=f, fill=255, anchor="mm"); t = t.rotate(4, Image.BICUBIC, expand=True)
    m = Image.new("L", im.size); m.paste(t, (690 - t.width//2, 395 - t.height//2))
    im.paste((120, 60, 210), (0, 0), m.filter(ImageFilter.GaussianBlur(11)).point(lambda v: min(255, int(v*1.5)))); im.paste((60, 16, 140), (0, 0), m); im.save(C + "4-34a.pil.png")
def p3_28():
    """a second blade sticks out behind the right hand: cover it with the door just below"""
    im = Image.open(C + "3-28x.t1.png").convert("RGB"); src = Image.new("RGB", im.size); src.paste(im.crop((0, 56, W, H)), (0, 0)); m = Image.new("L", im.size)
    ImageDraw.Draw(m).polygon([(1019, 447), (1020, 432), (1044, 416), (1110, 390), (1118, 396), (1110, 411), (1042, 446)], fill=255)
    im.paste(src, (0, 0), m.filter(ImageFilter.GaussianBlur(1))); im.save(C + "3-28.pil.png")
def p4_17():
    """the whole city is dark: every lit window out, only the temple shines"""
    im = Image.open(C + "4-17.t2.png").convert("RGB"); px = im.load(); t = Image.new("L", im.size)
    ImageDraw.Draw(t).polygon([(466, 78), (478, 130), (492, 250), (518, 262), (520, 325), (424, 325), (426, 262), (444, 250), (456, 130)], fill=255); keep = t.load()
    for y in range(22, 330):
        for x in range(340 if y < 90 else 392 if y < 180 else int(358 + (y - 180)*.2), 662):
            r, g, b = px[x, y]
            if not keep[x, y] and (r > 92 or r > 48 and r > b*1.12): px[x, y] = (12, 14, 18)
    im.save(C + "4-17.pil.png")
def p5_34():
    """the Mule unchanged, his flat grey background replaced by the ruined campus of 5-33b"""
    old = Image.open(OLD + "5-34-old.png").convert("RGB"); m = old.copy()
    for p in ((3, 3), (W - 4, 3), (3, H - 4), (W - 4, H - 4), (W - 200, H - 4), (930, 735)): ImageDraw.floodfill(m, p, (0, 255, 0), thresh=30)
    a = Image.new("L", old.size); a.putdata([0 if q == (0, 255, 0) else 255 for q in m.get_flattened_data()])
    a = a.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(.7))
    bg = Image.open(C + "b_ruins.t2.png").convert("RGB").filter(ImageFilter.GaussianBlur(.8)); bg.paste(old, (0, 0), a); bg.save(C + "5-34.pil.png")
def p4_26():
    """the missionary: hair and forehead from one candidate, shaved chin and the plain uniforms from the other"""
    a, b = (Image.open(C + n + ".png").convert("RGB") for n in ("4-26w.t2", "4-26z.t2")); dx, dy = -11, -7; k = 6/7
    pts = [(150, 90), (362, 90), (392, 128), (386, 168), (376, 180), (374, 208), (312, 208), (296, 268), (284, 262), (272, 232), (240, 222), (226, 240), (236, 318), (185, 322), (145, 230)]
    m = Image.new("L", a.size); ImageDraw.Draw(m).polygon([(x*k + dx, y*k + 100 + dy) for x, y in pts], fill=255)
    s = Image.new("RGB", a.size); s.paste(b, (dx, dy)); a.paste(s, (0, 0), m.filter(ImageFilter.GaussianBlur(1.2)))
    a.save(C + "4-26.pil.png")
def p4_33():
    """the recording Mallow plays is the scene of 4-26: put the new 4-26 into the glowing cube"""
    im = Image.open(OLD + "4-33-old.png").convert("RGB"); sc = Image.open(C + "4-26.pil.png").convert("RGB").crop((0, 0, 1010, 768)).resize((620, 471), Image.LANCZOS)
    tint = ImageOps.colorize(sc.convert("L"), (8, 52, 62), (226, 255, 252), (92, 188, 192)); sc = Image.blend(tint, sc, .30)
    m = Image.new("L", im.size); ImageDraw.Draw(m).polygon([(163, 98), (240, 60), (400, 62), (560, 72), (676, 92), (670, 462), (560, 480), (240, 498), (163, 452)], fill=255)
    lay = Image.new("RGB", im.size, (120, 205, 205)); lay.paste(sc, (112, 45)); im.paste(lay, (0, 0), m.filter(ImageFilter.GaussianBlur(5)))
    e = Image.new("RGB", im.size); d = ImageDraw.Draw(e); c = (70, 150, 150)
    d.line([(580, 108), (580, 440), (680, 470)], fill=c, width=3); d.line([(150, 88), (580, 108), (690, 78)], fill=c, width=3); d.line([(150, 460), (580, 440)], fill=c, width=3)
    im = ImageChops.screen(im, e.filter(ImageFilter.GaussianBlur(1.2))); im.save(C + "4-33.pil.png")
def p4_45():
    """Barr in the corner wears his dark blue coat, not an imperial uniform"""
    im = Image.open(C + "4-45x.t1.png").convert("RGB"); m = Image.new("L", im.size); px = im.load()
    pts = [(0, 455), (50, 448), (58, 385), (76, 400), (110, 455), (180, 485), (245, 458), (300, 468), (388, 486), (424, 600), (345, 602), (112, 652), (58, 720), (44, 800), (0, 835)]
    ImageDraw.Draw(m).polygon([(x/3, y/3 + 360) for x, y in pts], fill=255); mk = m.load()
    for y in range(480, 645):
        for x in range(0, 145):
            r, g, b = px[x, y]
            if mk[x, y] and not min(r, g, b) > 120:
                v = min(1, r/165); px[x, y] = (int(8 + 30*v + g*.05), int(9 + 40*v + g*.06), int(12 + 66*v + g*.06))
    im.save(C + "4-45.pil.png")
def p3_53():
    """the last bit of the removed knife under the wrist"""
    im = Image.open(C + "3-53.t2.png").convert("RGB"); g = im.getpixel((255, 250)); m = Image.new("L", im.size)
    ImageDraw.Draw(m).polygon([(x/3 + 140, y/3 + 60) for x, y in [(282, 424), (318, 440), (355, 441), (388, 437), (406, 440), (406, 512), (360, 516), (300, 480), (270, 432)]], fill=255)
    im.paste(g, (0, 0), m.filter(ImageFilter.GaussianBlur(.7))); im.save(C + "3-53.pil.png")
if __name__ == "__main__":
    for i in sys.argv[1:]: globals()["p" + i.replace("-", "_")]()
