"""Draws the sheet of flowers, leaves and twigs for js/town/nature.js: 512 x 640, 4 x 5 pictures of 128, with a clear background.
  python design/blender/nature/sheet.py        (needs only Pillow, not Blender)
Order (nature.js, PLANTS): 0 daisy 1 buttercup 2 clover blossom 3 dandelion / 4 cornflower 5 poppy 6 clover leaf 7 foxtail grass
  8 beech leaf 9 oak leaf 10 birch leaf 11 maple leaf / 12 twig 13 fir cone 14 plantain 15 stem /
  16 meadow grass with a loose head 17 cocksfoot 18 yarrow 19 (empty).  Flowers are seen from above, 2, 7, 13, 16, 17 from the side; the three
  grasses are whole stalks, twice as tall as wide on the meadow."""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter
OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "js", "town", "assets", "nature-f.webp"))
B = 1024; Z = 128; R = random.Random(5)
hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
mul = lambda c, k: tuple(max(0, min(255, int(v * k))) for v in c)
mix = lambda a, b, t: tuple(int(x + (y - x) * t) for x, y in zip(a, b))
def new(): im = Image.new("RGBA", (B, B), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def shape(d, pts, c): d.polygon([(x, y) for x, y in pts], fill=c + (255,))
def petal(x, y, a, L, w, tip=0.5, notch=0.0, n=26):
    """Outline of a petal from its foot (x, y) in direction a: widest at share tip of its length."""
    o = []
    for s in (1, -1):
        for i in range(n + 1):
            t = i / n if s > 0 else 1 - i / n; q = t / tip * .5 if t < tip else .5 + (t - tip) / (1 - tip) * .5; v = math.sin(math.pi * q) ** .72 * w * s; u = t - (notch * math.exp(-(v / (w * .35 + 1e-6)) ** 2) * (t > .82)); o.append((x + math.cos(a) * u * L - math.sin(a) * v * L, y + math.sin(a) * u * L + math.cos(a) * v * L))
    return o
def flower(petals, L, w, tone, dark, tip=.6, notch=0, foot=60, rows=1, jit=.06, veins=3):
    im, d = new(); c = B / 2
    for q in range(rows):
        for i in range(petals):
            a = (i + (q % 2) * .5) / petals * 6.2832 + R.uniform(-jit, jit); l = L * R.uniform(.92, 1.04) * (1 - .16 * q); x, y = c + math.cos(a) * foot, c + math.sin(a) * foot; k = R.uniform(.90, 1.04)
            shape(d, petal(x, y, a, l * 1.02, w * 1.12, tip, notch), mul(dark, k)); shape(d, petal(x, y, a, l, w, tip, notch), mul(tone, k))
            for v in range(veins): b = a + (v - (veins - 1) / 2) * w * .55; d.line([(x + math.cos(b) * l * .12, y + math.sin(b) * l * .12), (x + math.cos(b) * l * .80, y + math.sin(b) * l * .80)], fill=mul(mix(tone, dark, .55), k) + (255,), width=7)
    return im, d
def dots(d, x, y, r, n, cols, s):
    for i in range(n): q = r * math.sqrt((i + .5) / n); a = i * 2.39996; k = 1 - .30 * (q / r) ** 2; c = mul(hx(cols[i % len(cols)]), k * R.uniform(.88, 1.1)); px, py = x + math.cos(a) * q, y + math.sin(a) * q; d.ellipse([px - s, py - s, px + s, py + s], fill=c + (255,))
def daisy(): im, d = flower(19, 370, .115, hx("#F6F4EC"), hx("#CFCFD2"), .72, .05, 90, 2, .05, 2); d.ellipse([B / 2 - 135, B / 2 - 135, B / 2 + 135, B / 2 + 135], fill=hx("#C9921F") + (255,)); dots(d, B / 2, B / 2, 128, 110, ("#F0BE2E", "#E6A922", "#F7CE4A"), 14); return im
def buttercup(): im, d = flower(5, 420, .43, hx("#F4CB1E"), hx("#C99512"), .66, .05, 30, 1, .05, 5); d.ellipse([B / 2 - 95, B / 2 - 95, B / 2 + 95, B / 2 + 95], fill=hx("#C9A21C") + (255,)); dots(d, B / 2, B / 2, 150, 60, ("#E8C02A", "#F6DC58", "#A8B03A"), 15); return im
def blossom():
    im, d = new(); c = (B / 2, B / 2); d.ellipse([230, 250, 794, 790], fill=hx("#C795AC") + (255,))
    for i in range(150):
        t = i / 150; ph = math.acos(1 - 1.86 * t); a = i * 2.39996; x, y = math.sin(ph) * math.cos(a), -math.cos(ph)
        if math.sin(ph) * math.sin(a) < -.25: continue
        px, py = c[0] + x * 330, c[1] - y * -330 * .92; dx, dy = x, y * .92 - .22; g = math.atan2(dy, dx); tone = mix(hx("#F1DDE4"), hx("#C98AA6"), max(0, min(1, (y + .5) * .55 + R.uniform(-.1, .1)))); shape(d, petal(px - math.cos(g) * 70, py - math.sin(g) * 70, g, 200, .16, .6), mul(tone, R.uniform(.84, 1.04)))
    return im
def dandelion():
    im, d = new()
    for q, (n, L) in enumerate(((34, 440), (30, 370), (26, 290), (20, 200), (14, 120))):
        for i in range(n): a = (i + q * .37) / n * 6.2832 + R.uniform(-.05, .05); shape(d, petal(B / 2, B / 2, a, L * R.uniform(.94, 1.04), .055 + .01 * q, .78, .06), mul(mix(hx("#D9980F"), hx("#F7CE2C"), .30 + q * .17), R.uniform(.92, 1.05)))
    return im
def cornflower():
    im, d = new()
    for i in range(9):
        a = i / 9 * 6.2832 + R.uniform(-.08, .08)
        for j, s in enumerate((-.24, 0, .24)): shape(d, petal(B / 2 + math.cos(a) * 70, B / 2 + math.sin(a) * 70, a + s, 390 * (1 if s == 0 else .9), .105, .78), mul(hx(("#3F5FC4", "#5474D6", "#3654B4")[j]), R.uniform(.9, 1.1)))
    dots(d, B / 2, B / 2, 135, 40, ("#4A3B8E", "#6B4FA8", "#2F2C6E"), 20); return im
def poppy():
    im, d = new()
    for i, a in enumerate((.3, .3 + math.pi, .3 + math.pi / 2, .3 - math.pi / 2)): shape(d, petal(B / 2, B / 2, a, 470, .60, .66, .03, 40), mul(hx("#C9301C" if i > 1 else "#A82414"), 1)); shape(d, petal(B / 2, B / 2, a, 430, .54, .66, .03, 40), hx("#DA3E26" if i > 1 else "#BA2C1A")); [d.line([(B / 2, B / 2), (B / 2 + math.cos(a + s * .16) * 380, B / 2 + math.sin(a + s * .16) * 380)], fill=hx("#B02A18") + (255,), width=8) for s in (-2, -1, 0, 1, 2)]
    d.ellipse([B / 2 - 110, B / 2 - 110, B / 2 + 110, B / 2 + 110], fill=hx("#2A1512") + (255,)); dots(d, B / 2, B / 2, 120, 26, ("#3B2A20", "#1B1110"), 13); d.ellipse([B / 2 - 48, B / 2 - 48, B / 2 + 48, B / 2 + 48], fill=hx("#8E9C5A") + (255,)); return im
def clover():
    im, d = new()
    for i in range(3):
        a = i * 2.0944 - math.pi / 2; x, y = B / 2 + math.cos(a) * 40, B / 2 + math.sin(a) * 40; shape(d, petal(x, y, a, 440, .47, .60, .09, 40), hx("#4C6E2C")); shape(d, petal(x, y, a, 418, .44, .60, .09, 40), hx("#658B3C")); q = petal(x, y, a, 300, .33, .62, 0, 30); d.line(q[4:-4], fill=hx("#A9C084") + (255,), width=26, joint="curve"); d.line([(x, y), (x + math.cos(a) * 380, y + math.sin(a) * 380)], fill=hx("#527632") + (255,), width=10)
    return im
def stalk(d, bend, w=22, top=70):
    """A thin stalk that leans over at the top; returns where it is at height y and which way it points."""
    X = lambda y: 512 + bend * (1 - (y - top) / (1024 - top)) ** 2.2; pts = [(X(y), y) for y in range(top, 1025, 12)]; d.line(pts, fill=hx("#A3AA6E") + (255,), width=w, joint="curve"); d.line([(x - w * .2, y) for x, y in pts], fill=hx("#C9CB93") + (255,), width=max(6, w // 3), joint="curve")
    return X, lambda y: math.atan2(-24, X(y - 12) - X(y + 12))
SEED = ("#B7AE7C", "#A39B69", "#C9C090", "#9A9A6A", "#AE9C86")
def ear():
    """Foxtail: a soft, slim brush."""
    im, d = new(); X, A = stalk(d, 120, 24, 90)
    for i in range(210): t = i / 210; y = 90 + t * 420; w = 58 * math.sin(math.pi * (.10 + .84 * t)) ** .6; s = R.uniform(-1, 1); a = A(y) + s * .85; x = X(y) + s * w * .6; shape(d, petal(x, y + 26, a, R.uniform(58, 92), .13, .45), mul(hx(R.choice(SEED)), R.uniform(.84, 1.12)))
    return im
def panicle():
    """Meadow grass: thin branches in whorls with small seeds, light and open."""
    im, d = new(); X, A = stalk(d, 150, 20, 60)
    for q in range(9):
        y = 90 + q * 52; L = 60 + 250 * (q / 8) ** .8
        for s in (-1, 1, -.55, .6):
            a = A(y) + s * R.uniform(.75, 1.15); l = L * R.uniform(.7, 1.05); x0, y0 = X(y), y + R.uniform(-14, 14); x1, y1 = x0 + math.cos(a) * l, y0 + math.sin(a) * l * .8 + l * .10; d.line([(x0, y0), (x1, y1)], fill=hx("#B4B482") + (255,), width=11)
            for k in range(int(3 + l / 42)): u = R.uniform(.35, 1.02); px, py = x0 + (x1 - x0) * u + R.uniform(-16, 16), y0 + (y1 - y0) * u + R.uniform(-14, 14); shape(d, petal(px, py + 18, a * .5 - .78 + R.uniform(-.4, .4), R.uniform(44, 62), .24, .45), mul(hx(R.choice(SEED)), R.uniform(.86, 1.12)))
    return im
def cocksfoot():
    """A few dense tufts, most of them to one side."""
    im, d = new(); X, A = stalk(d, -90, 24, 110)
    for y, s, L in ((120, 0, 0), (190, .5, 60), (270, -.4, 46), (350, .9, 130), (470, 1.0, 210)):
        x0 = X(y); a = A(y) + s; x1, y1 = x0 + math.cos(a) * L, y + math.sin(a) * L * .6; d.line([(x0, y + 20), (x1, y1)], fill=hx("#AEB27C") + (255,), width=14)
        for k in range(26): b = -math.pi / 2 + R.uniform(-.9, .9); shape(d, petal(x1 + R.uniform(-34, 34), y1 + R.uniform(-30, 44), b, R.uniform(52, 84), .17, .45), mul(hx(R.choice(SEED)), R.uniform(.82, 1.12)))
    return im
def yarrow():
    im, d = new()
    for i in range(46):
        q = 400 * math.sqrt((i + .5) / 46) * R.uniform(.86, 1.05); a = i * 2.39996; x, y = B / 2 + math.cos(a) * q, B / 2 + math.sin(a) * q; k = R.uniform(.82, 1.0)
        for j in range(5): b = j * 1.2566 + a; r = 27; px, py = x + math.cos(b) * 30, y + math.sin(b) * 30; d.ellipse([px - r, py - r, px + r, py + r], fill=mul(hx("#EFEDE2"), k) + (255,))
        d.ellipse([x - 17, y - 17, x + 17, y + 17], fill=mul(hx("#CFC27A"), k) + (255,))
    return im
def leaf(out, c1, c2, vein, stalk=120, veins=7, spread=.75):
    im, d = new(); pts = [(B / 2 + x * 860, 930 - stalk - y * (900 - stalk)) for x, y in out]; shape(d, pts, hx(c1)); m = Image.new("L", (B, B), 0); ImageDraw.Draw(m).polygon(pts, fill=255); lay = Image.new("RGBA", (B, B), hx(c1) + (255,)); g = ImageDraw.Draw(lay)
    for i in range(500): x, y, r = R.uniform(0, B), R.uniform(0, B), R.uniform(12, 70); g.ellipse([x - r, y - r, x + r, y + r], fill=mul(mix(hx(c1), hx(c2), R.random()), R.uniform(.88, 1.08)) + (255,))
    lay = lay.filter(ImageFilter.GaussianBlur(9)); g = ImageDraw.Draw(lay); g.line([(B / 2, 960), (B / 2, 60)], fill=hx(vein) + (255,), width=17)
    for i in range(veins): y = 930 - stalk - (i + .6) / veins * (820 - stalk); [g.line([(B / 2, y), (B / 2 + s * 400, y - 400 * spread)], fill=hx(vein) + (255,), width=9) for s in (-1, 1)]
    im.paste(lay, (0, 0), m); ImageDraw.Draw(im).line([(B / 2, 1000), (B / 2, 930 - stalk - 190)], fill=hx(vein) + (255,), width=20); return im
def outline(f, n=80): r = [(f(i / n), i / n) for i in range(n + 1)]; return r + [(-x, y) for x, y in reversed(r)]
beech = outline(lambda t: .30 * math.sin(math.pi * t ** .85) ** .8 + .006 * math.cos(t * 50)); birch = outline(lambda t: .36 * (math.sin(math.pi * min(1, t ** .55)) ** .9) + .012 * math.cos(t * 90)); oak = outline(lambda t: (.13 + .22 * math.sin(math.pi * min(1, t * .95 + .02)) ** .8) * (.72 + .34 * math.cos(t * 6.2832 * 3.6 + 2.6)) * min(1, (1 - t) * 9) * min(1, t * 6 + .15))
def star():
    o = []
    for i in range(140):
        a = i / 140 * 6.2832; f = abs(((a / 6.2832 * 7) % 1) - .5) * 2; r = .20 + .30 * f ** 1.5 + .035 * math.cos(a * 35); r *= .55 + .45 * abs(math.sin(a / 2)) ** .5; o.append((math.sin(a) * r * -1, .40 - math.cos(a) * r * -1.05 * -1))
    return [(x, y) for x, y in o]
def twig():
    im, d = new()
    def br(x, y, a, L, w, n):
        for i in range(int(L / 12)):
            t = i * 12 / L; a += R.uniform(-.05, .05); x2, y2 = x + math.cos(a) * 14, y + math.sin(a) * 14; q = w * (1 - .7 * t); d.line([(x, y), (x2, y2)], fill=mul(hx("#6B543C"), R.uniform(.8, 1.15)) + (255,), width=max(8, int(q))); d.line([(x, y - q * .22), (x2, y2 - q * .22)], fill=mul(hx("#94795A"), R.uniform(.85, 1.1)) + (255,), width=max(3, int(q * .3)))
            if n and R.random() < .045: br(x2, y2, a + R.choice((-1, 1)) * R.uniform(.5, .9), L * (1 - t) * R.uniform(.3, .6), q * .6, n - 1)
            x, y = x2, y2
    br(40, 560, -.05, 940, 44, 2); return im
def cone():
    im, d = new()
    for i in range(15):
        y = 110 + i * 56; w = 270 * math.sin(math.pi * min(1, (i + 1.6) / 17)) ** .6
        for j in range(-2, 3): x = 512 + (j + (i % 2) * .5 - .25) * w * .46; s = w * .34; k = 1 - abs(x - 512) / 620; shape(d, [(x - s, y - 30), (x + s, y - 30), (x + s * .85, y + 50), (x, y + 92), (x - s * .85, y + 50)], mul(hx("#5E3F28"), k)); shape(d, [(x - s * .8, y - 20), (x + s * .8, y - 20), (x + s * .62, y + 40), (x, y + 70), (x - s * .62, y + 40)], mul(hx(R.choice(("#8E643F", "#7E5736", "#9A7048"))), k * R.uniform(.9, 1.08)))
    return im
def plantain():
    im, d = new()
    for q, n in ((0, 7), (1, 6)):
        for i in range(n):
            a = (i + q * .5) / n * 6.2832 + R.uniform(-.1, .1); L = (470, 330)[q]; c = mul(hx(("#54722F", "#6A8A3E")[q]), R.uniform(.88, 1.08)); shape(d, petal(B / 2, B / 2, a, L, .27, .62), mul(c, .82)); shape(d, petal(B / 2, B / 2, a, L * .96, .245, .62), c)
            for s in (-.12, 0, .12): d.line([(B / 2, B / 2), (B / 2 + math.cos(a + s) * L * .84, B / 2 + math.sin(a + s) * L * .84)], fill=mul(c, 1.22) + (255,), width=8)
    return im
def stem():
    im, d = new(); d.polygon([(480, 0), (544, 0), (556, 1024), (468, 1024)], fill=hx("#6C8440") + (255,)); d.polygon([(480, 0), (506, 0), (500, 1024), (468, 1024)], fill=hx("#829A50") + (255,))
    for y, s, L in ((640, 1, 330), (760, -1, 360), (420, -1, 230)): a = -math.pi / 2 + s * .75; shape(d, petal(512, y, a, L, .11, .5), hx("#5C7636")); shape(d, petal(512, y, a, L * .95, .085, .5), hx("#71903F"))
    return im
made = [daisy(), buttercup(), blossom(), dandelion(), cornflower(), poppy(), clover(), ear(), leaf(beech, "#93602F", "#B98443", "#6B4423"), leaf(oak, "#7E5228", "#A6743A", "#5B3A1E", veins=6), leaf(birch, "#C09A3C", "#D9BC5C", "#8D6C2A", 170, 6), leaf(star(), "#B8622A", "#D49038", "#7E3F1C", 60, 3, 1.1), twig(), cone(), plantain(), stem(), panicle(), cocksfoot(), yarrow()]
sheet = Image.new("RGBA", (4 * Z, 5 * Z))
for i, im in enumerate(made):
    a = im.getchannel("A"); small = a.resize((Z, Z), Image.LANCZOS); w = a.resize((1, 1), Image.BOX).getpixel((0, 0)) / 255; flat = Image.new("RGB", (B, B)); flat.paste(im.convert("RGB"), (0, 0), a); m = flat.resize((1, 1), Image.BOX).getpixel((0, 0)); mean = tuple(min(255, int(v / max(w, .01))) for v in m)
    bg = Image.new("RGB", (B, B), mean); bg.paste(im.convert("RGB"), (0, 0), a); near = bg.filter(ImageFilter.GaussianBlur(24)); near.paste(im.convert("RGB"), (0, 0), a); tile = near.resize((Z, Z), Image.LANCZOS).convert("RGBA")
    edge = Image.new("L", (Z, Z), 0); edge.paste(small.crop((2, 2 if i != 15 else 0, Z - 2, Z - 2 if i not in (7, 15, 16, 17) else Z)), (2, 2 if i != 15 else 0)); tile.putalpha(edge); sheet.paste(tile, (i % 4 * Z, i // 4 * Z))
sheet.save(OUT, quality=86, method=6, exact=True); print("saved", OUT, os.path.getsize(OUT) // 1024, "KB")
