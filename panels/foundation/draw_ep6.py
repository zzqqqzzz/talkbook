#!/usr/bin/env python3
"""Three pure-geometry panels of EP6 the image model cannot draw (fifty points on a ball, two crescents, a black disc with a rim).
Run with the Pillow python. Writes studio/panel-candidates/foundation/ep6/<id>.pil.png"""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops
W, H, K = 1344, 768, 2
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "studio", "panel-candidates", "foundation", "ep6")
def sky(seed, tint=(10, 13, 20)):
    r = random.Random(seed); im = Image.new("RGB", (W*K, H*K), tint); d = ImageDraw.Draw(im)
    for _ in range(230):
        x, y, s = r.randrange(W*K), r.randrange(H*K), r.choice([1, 1, 1, 2, 2, 3]); c = r.randrange(90, 225)
        d.ellipse((x-s, y-s, x+s, y+s), fill=(c, c, int(c*.93)))
    return im
def glow(im, layer, radii):
    for rad, k in radii:
        im = ImageChops.screen(im, layer.filter(ImageFilter.GaussianBlur(rad*K)).point(lambda v, k=k: min(255, int(v*k))))
    return ImageChops.screen(im, layer)
def save(im, pid):
    im.resize((W, H), Image.LANCZOS).save(os.path.join(OUT, pid + ".pil.png"))
def sphere():
    im = sky(41); cx, cy, R = W*K/2, H*K/2, 318*K; pts = []
    for i in range(50):
        y = 1-2*(i+.5)/50; a = i*math.pi*(3-5**.5); q = (1-y*y)**.5
        x, z = math.cos(a)*q, math.sin(a)*q; t = .38
        pts.append((x, y*math.cos(t)-z*math.sin(t), y*math.sin(t)+z*math.cos(t)))
    lines = Image.new("RGB", im.size); d = ImageDraw.Draw(lines)
    for i, p in enumerate(pts):
        for q in sorted(pts, key=lambda q: math.dist(p, q))[1:6]:
            c = int(40+45*((p[2]+q[2])/2+1)); d.line((cx+p[0]*R, cy+p[1]*R, cx+q[0]*R, cy+q[1]*R), fill=(int(c*.6), c, c), width=K)
    im = ImageChops.screen(im, lines)
    dots = Image.new("RGB", im.size); d = ImageDraw.Draw(dots)
    for x, y, z in pts:
        s = (3.2+2.6*(z+1))*K; c = int(135+60*(z+1)); X, Y = cx+x*R, cy+y*R
        d.ellipse((X-s, Y-s, X+s, Y+s), fill=(c, c, int(c*.94)))
    im = glow(im, dots, [(7, 1.1)])
    core = Image.new("RGB", im.size); s = 17*K; ImageDraw.Draw(core).ellipse((cx-s, cy-s, cx+s, cy+s), fill=(255, 196, 96))
    save(glow(im, core, [(14, 1.4), (45, 2.2), (95, 2.0)]), "6-41")
def crescent(im, cx, cy, R, col, off, seed, craters):
    m = Image.new("L", im.size); d = ImageDraw.Draw(m); d.ellipse((cx-R, cy-R, cx+R, cy+R), fill=255)
    n = Image.new("L", im.size); ImageDraw.Draw(n).ellipse((cx-R+off, cy-R*1.03, cx+R*1.06+off, cy+R*1.03), fill=255)
    lit = ImageChops.subtract(m, n.filter(ImageFilter.GaussianBlur(R*.035)))
    im.paste((7, 9, 14), (0, 0), m)
    body = Image.new("RGB", im.size, col); d = ImageDraw.Draw(body); r = random.Random(seed)
    for _ in range(craters):
        a = r.uniform(math.pi*.6, math.pi*1.4); q = r.uniform(.8, .98)*R; s = r.uniform(.012, .045)*R; X, Y = cx+math.cos(a)*q, cy+math.sin(a)*q
        d.ellipse((X-s*.6, Y-s, X+s*.6, Y+s), fill=tuple(int(c*.72) for c in col), outline=tuple(int(c*.4) for c in col), width=K)
    layer = Image.composite(body, Image.new("RGB", im.size), lit)
    return glow(im, layer, [(10, .35), (34, .35)])
def crescents():
    im = sky(43); im = crescent(im, 500*K, 400*K, 262*K, (186, 214, 222), 62*K, 1, 0)
    save(crescent(im, 1000*K, 262*K, 92*K, (176, 172, 160), 24*K, 2, 26), "6-43")
def disc():
    im = sky(44); cx, cy, R = W*K/2, H*K/2, 292*K
    ring = Image.new("RGB", im.size); d = ImageDraw.Draw(ring); d.ellipse((cx-R, cy-R, cx+R, cy+R), fill=(214, 104, 40))
    im = glow(im, ring, [(9, .8), (30, .45)]); r = R-9*K
    ImageDraw.Draw(im).ellipse((cx-r, cy-r, cx+r, cy+r), fill=(4, 4, 6)); save(im, "6-44")
if __name__ == "__main__":
    sphere(); crescents(); disc()
