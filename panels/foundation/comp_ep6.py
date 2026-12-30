#!/usr/bin/env python3
"""EP6 6-69 and 6-70, put together from drawings made with the baselines (studio/baseline/comp/ep6). Pillow python."""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageEnhance
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); C = os.path.join(R, "studio/baseline/comp/ep6/"); D = os.path.join(R, "studio/panel-candidates/foundation/ep6/")
W, H = 1344, 768
# 6-69: Trevize (drawn on green) in the left foreground, not looking back at Daneel and the child
fg = Image.open(C + "6-69-s1a.png").convert("RGB"); r, g, b = fg.split()
key = ImageChops.subtract(g, ImageChops.lighter(r, b)).point(lambda v: 0 if v > 34 else 255 if v < 10 else int((34 - v) * 255 / 24))
g2 = ImageChops.darker(g, ImageChops.lighter(r, b)); fg = Image.merge("RGB", (r, g2, b))        # no green fringe
key = key.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.6))
box = (440, 0, 1070, H); fg, key = fg.crop(box), key.crop(box)
# the child looks at Trevize: head from 6-69-c1, a cleaned enlarged drawing of (400, 330, 850, 587) of the hall picture
bg = Image.open(C + "6-69-s2a.png").convert("RGB")
small = Image.open(C + "6-69-c1.png").convert("RGB").resize((450, 257), Image.LANCZOS)
fade = Image.new("L", small.size, 0); ImageDraw.Draw(fade).polygon([(134, 26), (262, 26), (268, 245), (112, 245), (128, 120)], fill=255)
bg.paste(small, (400, 330), fade.filter(ImageFilter.GaussianBlur(3)))
bg = bg.crop((60, 40, 1260, 726)).resize((W, H), Image.LANCZOS); shift = Image.new("RGB", (W, H))
shift = bg.filter(ImageFilter.GaussianBlur(.8))
shift.paste(ImageEnhance.Brightness(fg).enhance(.93), (-95, 0), key); shift.save(D + "6-69.pil.png")
# 6-70: only the eyes, edges and lower face sunk in shadow
im = Image.open(C + "6-70-s1b.png").convert("RGB").crop((250, 112, 1150, 626)).resize((W, H), Image.LANCZOS)
m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse((40, 130, W - 40, 690), fill=255); m = m.filter(ImageFilter.GaussianBlur(120))
dark = ImageChops.multiply(im, Image.new("RGB", (W, H), (34, 38, 62)))
Image.composite(ImageChops.multiply(im, Image.new("RGB", (W, H), (214, 206, 214))), dark, m).save(D + "6-70.pil.png")
# 6-34: Bander in profile, the egg-sized lobe behind the ear painted by hand, standing in the lit hall
K = 4
im = Image.open(C + "6-34-s1a.png").convert("RGB"); mark = im.copy()
for p in ((3, 3), (W - 4, 3), (W - 4, H - 4), (3, H - 4), (3, 400), (W - 4, 400)): ImageDraw.floodfill(mark, p, (0, 255, 0), thresh=26)
person = Image.new("L", (W, H)); person.putdata([0 if q == (0, 255, 0) else 255 for q in mark.get_flattened_data()])
person = person.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.6))
b = im.crop((540, 130, 640, 230)).resize((100*K, 100*K), Image.LANCZOS); d = ImageDraw.Draw(b); e = (29*K, 24*K, 68*K, 73*K)
shape = Image.new("L", b.size); ImageDraw.Draw(shape).ellipse(e, fill=255); ear = Image.new("L", b.size)
ImageDraw.Draw(ear).polygon([(73*K, 12*K), (66*K, 18*K), (69*K, 38*K), (76*K, 55*K), (90*K, 64*K), (100*K, 64*K), (100*K, 0)], fill=255)
shape = ImageChops.subtract(shape, ear); lobe = Image.new("RGB", b.size, (240, 182, 143)); ld = ImageDraw.Draw(lobe)
sh = Image.new("L", b.size, 255); ImageDraw.Draw(sh).ellipse((36*K, 20*K, 74*K, 66*K), fill=0)
lobe.paste((205, 143, 108), (0, 0), sh.filter(ImageFilter.GaussianBlur(3*K))); ld.ellipse((50*K, 32*K, 57*K, 41*K), fill=(250, 208, 176))
ImageDraw.Draw(lobe).ellipse(e, outline=(42, 28, 26), width=5); b.paste(lobe, (0, 0), shape)
im.paste(b.resize((100, 100), Image.LANCZOS), (540, 130))
hall = Image.open(os.path.join(R, "assets/cast/solaria/hall_full.png")).convert("RGB").resize((W, H), Image.LANCZOS)
r, g, bb = hall.split(); band = ImageChops.multiply(ImageChops.subtract(r, bb).point(lambda v: 255 if v > 95 else 0), g.point(lambda v: 255 if v > 165 else 0))
warm = Image.merge("RGB", (band, band.point(lambda v: int(v*.82)), band.point(lambda v: int(v*.42)))); hall = ImageEnhance.Brightness(hall).enhance(1.12)
for rad, k in ((6, 1.0), (28, 1.5), (80, 2.2)): hall = ImageChops.screen(hall, warm.filter(ImageFilter.GaussianBlur(rad)).point(lambda v, k=k: min(255, int(v*k))))
hall.paste(im, (60, 0), person); hall.save(D + "6-34.pil.png")
# 6-10: the light belongs under the hands: painted handprints out, the glow turned cyan
im = Image.open(C + "6-10.png").convert("RGB"); m = Image.new("L", im.size); ImageDraw.Draw(m).polygon([(676, 392), (700, 388), (905, 386), (905, 446), (700, 450), (676, 436)], fill=255)
im.paste((251, 238, 205), (0, 0), m.filter(ImageFilter.GaussianBlur(2)))
r, g, b = im.split(); cy = Image.merge("RGB", (b, g, r)); f = Image.new("L", im.size); ImageDraw.Draw(f).ellipse((560, 230, 900, 580), fill=255)
low = Image.new("L", im.size, 255); ImageDraw.Draw(low).polygon([(560, 330), (630, 355), (680, 385), (690, 400), (680, 440), (640, 452), (560, 445)], fill=0)
im.paste(cy, (0, 0), ImageChops.multiply(f.filter(ImageFilter.GaussianBlur(40)), low))
gl = Image.new("RGB", im.size); ImageDraw.Draw(gl).ellipse((585, 385, 730, 446), fill=(40, 190, 215))
gl = gl.filter(ImageFilter.GaussianBlur(16)); im = ImageChops.screen(im, gl); im.save(D + "6-10.pil.png")
