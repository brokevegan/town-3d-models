"""Paints the shared textures of the town (see README notes in build.py):
  town-a.webp    1024 x 1024 strips that repeat across: roof tiles, plaster, ashlar, field stone, brick, planks, beam, paint
  town-a-n.webp  the matching relief (normal map)
  town-cobble / town-path / town-grass / town-paving (512, repeat both ways), relief for cobble and paving
Strips are painted in pale neutral tones: the building's own colours (walls, roof, wood) come from the vertices.
  blender --background --factory-startup --python design/blender/town/textures.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paint import *
rng = np.random.default_rng(7)

S = 2; W = 1024 * S
from textures_layout import STRIPS

def warm(g, k):  # grey tone -> colour, k > 0 warmer, < 0 cooler (arrays)
    return np.stack([g * (1 + 0.05 * k), g, g * (1 - 0.07 * k)], -1)

def tiles():
    h = 256 * S; n = 64 * S
    y, x = np.meshgrid(np.arange(h) + .5, np.arange(W) + .5, indexing="ij")
    r = np.random.default_rng(3); tone = r.random((5, 17)); hue = r.random((5, 17)); tilt = r.random((5, 17)) - .5; ln = r.random((5, 17))
    def lay(row):  # the tile of this row at every pixel
        off = (row % 2) * .5
        u = x / n + off; ci = np.floor(u).astype(int) % 16; fx = (u - np.floor(u)) * 2 - 1
        return ci, fx
    row = np.floor(y / n).astype(int); fy = y / n - row
    c0, f0 = lay(row)
    tip = 1 - 0.36 * (1 - np.sqrt(np.clip(1 - np.abs(f0) ** 2.4, 0, 1))) - 0.03 * ln[row % 4, c0]
    under = fy > tip
    r1 = np.where(under, row + 1, row)
    c1, f1 = lay(r1)
    f = np.where(under, f1, f0); c = np.where(under, c1, c0); rr = r1 % 4
    v = np.where(under, fy - 1, fy)            # 0 at the tile's visible top, 1 at its tip
    t = tone[rr, c]; dist = np.where(under, 1.0, tip - fy)
    # relief: every tile rises towards its tip and is a little rounded across
    H = 0.35 + 0.5 * np.clip(v, 0, 1) + 0.16 * (1 - f ** 2) + tilt[rr, c] * 0.16 * f
    H = np.where(under, 0.12 * (1 - f ** 2) , H)
    gap = sm(0.955, 0.99, np.abs(f)); H -= gap * 0.5
    g = 0.80 + (t - .5) * 0.22 + np.where(t > .93, .07, 0) - np.where(t < .08, .13, 0)
    g *= 1 - 0.40 * np.exp(-np.clip(v, 0, 1) * 7) * (~under)            # shade under the row above
    g = np.where(under, g * (0.52 + 0.25 * sm(0, .35, (fy - tip) * 2)), g)     # deep between the tips
    g *= 1 + 0.10 * np.exp(-((dist - .06) / .045) ** 2) * (~under)             # light on the lip
    g *= 1 - 0.38 * np.exp(-(dist / .022) ** 2) * (~under)                      # its dark edge
    g *= 1 - 0.42 * gap
    g *= 1 + 0.06 * (f * -0.8)                                                 # light from the left
    g *= 0.93 + 0.14 * fbm(h, W, 32, 128, 11, 3); g *= 0.95 + 0.10 * fbm(h, W, 3, 12, 12, 3)
    lichen = sm(.70, .78, fbm(h, W, 24, 96, 21, 3)) * sm(.5, .62, fbm(h, W, 3, 9, 22, 2))
    g = mix(g, np.minimum(1, g * 1.22), lichen * .7)
    return warm(g, (hue[rr, c] - .5) * 1.3 + .2), H * 7 * S

def plaster():
    h = 192 * S
    big = fbm(h, W, 2, 10, 31, 3); mid = fbm(h, W, 8, 42, 32, 4); fine = fbm(h, W, 96, 512, 33, 2)
    stroke = fbm(h, W, 48, 64, 34, 3)     # wide trowel marks
    g = 0.93 + (big - .5) * .09 + (mid - .5) * .07 + (fine - .5) * .05 + (stroke - .5) * .04
    H = mid * 1.6 + stroke * 1.3 + fine * .7
    d = np.abs(fbm(h, W, 3, 14, 35, 5) - .5); mask = sm(.62, .72, fbm(h, W, 2, 11, 36, 2))
    crack = np.exp(-(d / .0035) ** 2) * mask
    g -= crack * .16; H -= crack * 1.4
    return warm(g, (big - .5) * 1.5), H * S * .8

def courses(h, rows, per, seed, joint, vary, round_, jitter=.25, bond=.5):
    """Blocks in courses: (local fx, fy in -1..1, id, edge distance px)."""
    y, x = np.meshgrid(np.arange(h) + .5, np.arange(W) + .5, indexing="ij"); r = np.random.default_rng(seed)
    wob = (fbm(h, W, 4, 40, seed + 3, 2) - .5) * 3 * S; wob2 = (fbm(h, W, 5, 50, seed + 4, 2) - .5) * 3 * S
    yy = y + wob * .7; xx = x + wob2
    rh = h / rows; row = np.clip(np.floor(yy / rh).astype(int), 0, rows - 1)
    ed = np.full((h, W), 1e9); ident = np.zeros((h, W), int); fx = np.zeros((h, W)); fy = (yy - (row + .5) * rh) / (rh / 2)
    for k in range(rows):
        n = per; cuts = (np.arange(n) + (k % 2) * bond + (r.random(n) - .5) * jitter) * W / n
        cuts = np.sort(cuts % W); m = row == k; xs = xx[m] % W
        i = np.searchsorted(cuts, xs) - 1; a = cuts[i]; b = cuts[(i + 1) % n]
        a = np.where(i < 0, a - W, a); b = np.where(b <= a, b + W, b)
        ident[m] = k * n + (i % n); fx[m] = (xs - (a + b) / 2) / ((b - a) / 2)
        dx = np.minimum(xs - a, b - xs); dy = (1 - np.abs(fy[m])) * rh / 2
        q = np.maximum(0, round_ - dx) ** 2 + np.maximum(0, round_ - dy) ** 2
        ed[m] = np.where((dx < round_) & (dy < round_), round_ - np.sqrt(q), np.minimum(dx, dy))
    return fx, fy, ident, ed - joint

def stones(h, rows, per, seed, joint, round_, vary, soft, mortar=.62, jitter=.35, bump=5, base=.84):
    fx, fy, i, ed = courses(h, rows, per, seed, joint, vary, round_, jitter)
    r = np.random.default_rng(seed + 9); n = rows * per; t = r.random(n)[i]; hue = (r.random(n)[i] - .5) * 2
    grain = fbm(h, W, 24, 24 * W // h, seed + 5, 3)
    s = sm(-1 * S, soft, ed)
    g = base + (t - .5) * vary + (grain - .5) * .12
    g *= 1 + .07 * (-fy) * s - .03 * fx * s       # lit from above
    g *= 1 + .10 * np.exp(-((ed - soft * .9) / (soft * .5)) ** 2) * (fy < 0)
    m = mortar + (fbm(h, W, 32, 32 * W // h, seed + 6, 2) - .5) * .1
    k = sm(-.6 * S, .9 * S, ed)
    g = mix(m, g, k); g *= 1 - .22 * np.exp(-((ed + .2 * S) / (1.3 * S)) ** 2)
    return warm(g, hue * .45 + .1), (s * bump + grain * 1.2 * k) * S

def ashlar():
    return stones(128 * S, 2, 9, 41, 1.6 * S, 7 * S, .16, 7 * S)
def brick():
    return stones(128 * S, 4, 16, 51, 1.7 * S, 3 * S, .30, 3 * S, mortar=.97, jitter=.06, bump=3, base=.68)
def rubble():
    h = 128 * S
    y, x = np.meshgrid(np.arange(h) + .5, np.arange(W) + .5, indexing="ij")
    ed, i, dx, dy = voronoi(h, W, 3, 22, 61, .62, 1.0)
    r = np.random.default_rng(62); t = r.random(80)[i]; hue = (r.random(80)[i] - .5) * 2
    ed = ed + (fbm(h, W, 12, 96, 63, 3) - .5) * .12
    grain = fbm(h, W, 24, 192, 64, 3); s = sm(.06, .42, ed); k = sm(.05, .12, ed)
    g = .80 + (t - .5) * .28 + (grain - .5) * .16 - dy * .13 * s
    g = mix(.62 + (grain - .5) * .1, g, k) * (1 - .28 * np.exp(-((ed - .06) / .035) ** 2))
    g *= 1 + .10 * np.exp(-((ed - .22) / .08) ** 2) * (dy < 0)
    return warm(g, hue * .55 + .1), (s * 7 + grain * 1.5 * k) * S

def grain(h, seed, cy=8):
    a = fbm(h, W, cy, 5, seed, 3); lines = fbm(h, W, cy * 6, 10, seed + 1, 3)
    return a, lines
def planks():
    h = 96 * S; y, x = np.meshgrid(np.arange(h) + .5, np.arange(W) + .5, indexing="ij")
    b = 32 * S; row = np.floor(y / b).astype(int); f = (y / b - row) * 2 - 1
    r = np.random.default_rng(71); joint = r.random((3, 3)); t = r.random((3, 4))
    a, l = grain(h, 72, 9); g = .84 + (l - .5) * .26 + (a - .5) * .10
    dj = np.full((h, W), 1e9); piece = np.zeros((h, W), int)
    for k in range(3):
        for j in range(2):
            p = (joint[k, j] * .4 + j * .5) * W; d = np.abs((x - p + W / 2) % W - W / 2); m = row == k
            dj = np.where(m, np.minimum(dj, d), dj); piece = np.where(m & (x > p), piece + 1, piece)
    g += (t[row, piece % 2] - .5) * .16
    ed = np.minimum((1 - np.abs(f)) * b / 2, dj); s = sm(0, 3.5 * S, ed)
    g *= .58 + .42 * sm(0, 1.8 * S, ed); g *= 1 + .08 * np.exp(-((ed - 3 * S) / (1.4 * S)) ** 2) * (f < 0)
    for k in range(3):                                                  # nails and knots
        for j in range(5):
            px, py = r.random() * W, (k + .3 + r.random() * .4) * b; dd = np.hypot(((x - px + W / 2) % W - W / 2) / 2.2, y - py)
            g *= 1 - .30 * np.exp(-(dd / (2.6 * S)) ** 2) - .10 * np.exp(-((dd - 5 * S) / (1.2 * S)) ** 2)
    return warm(g, (a - .5) * 2), (s * 4 + l * 2.2) * S
def beam():
    h = 48 * S; y, x = np.meshgrid(np.arange(h) + .5, np.arange(W) + .5, indexing="ij")
    a, l = grain(h, 81, 4); g = .82 + (l - .5) * .34 + (a - .5) * .12; H = l * 3
    d = np.abs(fbm(h, W, 5, 7, 83, 3) - .5); m = sm(.5, .62, fbm(h, W, 2, 13, 84, 2)); c = np.exp(-(d / .012) ** 2) * m
    g -= c * .28; H -= c * 4
    e = np.minimum(y, h - y); g *= 1 + .10 * np.exp(-((e - 3 * S) / (3 * S)) ** 2)       # worn lighter edges
    return warm(g, (a - .5) * 2), H * S
def paintw():
    h = 24 * S; g = .93 + (fbm(h, W, 6, 12, 91, 3) - .5) * .09; return warm(g, g * 0), g * 6 * S
def plain():
    h = 24 * S; g = .95 + (fbm(h, W, 2, 40, 95, 3) - .5) * .04; return warm(g, g * 0), g * 0

def atlas_a():
    rgb = np.zeros((1024 * S, W, 3)); nrm = np.zeros((1024 * S, W, 3))
    for name, fn in (("tile", tiles), ("plaster", plaster), ("ashlar", ashlar), ("rubble", rubble), ("brick", brick), ("plank", planks), ("beam", beam), ("paint", paintw), ("plain", plain)):
        y0, h = STRIPS[name]; c, H = fn()
        rgb[y0 * S:(y0 + h) * S] = c; nrm[y0 * S:(y0 + h) * S] = normal_from_height(blur(H, S / 2), .55)
    save(os.path.join(OUT, "town-a.webp"), down2(rgb), quality=92)
    n = down2(nrm); v = n * 2 - 1; v /= np.linalg.norm(v, axis=-1, keepdims=True)
    save(os.path.join(OUT, "town-a-n.webp"), v * .5 + .5, quality=92)

# ---------- ground, repeats both ways ----------
G = 1024
def cobble():
    """Small granite setts laid in shallow arcs (Segmentbogen), 512 px = 1 cell."""
    y, x = np.meshgrid((np.arange(G) + .5) / G, (np.arange(G) + .5) / G, indexing="ij")
    rows, per = 14, 14
    arc = .055 * (1 - (2 * ((x * 2) % 1) - 1) ** 2)
    yy = y + arc + (fbm(G, G, 9, 9, 101, 2) - .5) * .016; xx = x + (fbm(G, G, 9, 9, 102, 2) - .5) * .018
    row = np.floor(yy * rows).astype(int); fy = yy * rows - row
    r = np.random.default_rng(103); sh = r.random(rows)[row % rows]
    u = xx * per + sh; ci = np.floor(u).astype(int); fx = u - ci
    j0 = (r.random((rows, per)) - .5) * .30; a = j0[row % rows, ci % per]; b = j0[row % rows, (ci + 1) % per]
    ci = np.where(fx < a, ci - 1, np.where(fx > 1 + b, ci + 1, ci)); a = j0[row % rows, ci % per]; b = j0[row % rows, (ci + 1) % per]
    lx = u - ci - a; wd = 1 + b - a
    ex = np.minimum(lx, wd - lx); ey = np.minimum(fy, 1 - fy); rd = .30
    q = np.sqrt(np.maximum(0, rd - ex) ** 2 + np.maximum(0, rd - ey) ** 2); ed = np.where((ex < rd) & (ey < rd), rd - q, np.minimum(ex, ey))
    ident = (row % rows) * per + ci % per; n = rows * per; t = r.random(n)[ident]; hue = r.random(n)[ident]
    g = fbm(G, G, 64, 64, 104, 3); s = sm(.05, .33, ed); k = sm(.055, .12, ed)
    pal = np.array([hexc(c) for c in ("#B9AF9F", "#A89F92", "#C6BCA9", "#A39A93", "#BFB09A", "#B0A79C")]); col = pal[(hue * 6).astype(int)]
    lum = 1 + (t - .5) * .20 + (g - .5) * .18 + (.5 - fy) * .16 * s + .10 * np.exp(-((ed - .26) / .08) ** 2) * (fy < .5)
    c = col * lum[..., None]
    joint = hexc("#756B5C") * (0.85 + .3 * g)[..., None]; moss = sm(.52, .66, fbm(G, G, 5, 5, 105, 3))[..., None]
    joint = mix(joint, hexc("#7C8B55") * (0.8 + .4 * g)[..., None], moss * .75)
    c = mix(joint, c, k[..., None]) * (1 - .25 * np.exp(-((ed - .055) / .03) ** 2))[..., None]
    c *= (0.93 + .14 * fbm(G, G, 2, 2, 106, 3))[..., None]
    return c, s * 11 + g * 2
def paving():
    """Large sandstone slabs for lots and squares."""
    y, x = np.meshgrid((np.arange(G) + .5) / G, (np.arange(G) + .5) / G, indexing="ij")
    r = np.random.default_rng(111); hs = np.array([0, .20, .37, .58, .76, 1.0]); xx = x + (fbm(G, G, 6, 6, 112, 2) - .5) * .012; yy = (y + (fbm(G, G, 6, 6, 113, 2) - .5) * .012) % 1
    ed = np.full((G, G), 1.0); ident = np.zeros((G, G), int); fyA = np.zeros((G, G)); k = 0
    for i in range(5):
        m = (yy >= hs[i]) & (yy < hs[i + 1]); n = [3, 4, 3, 4, 3][i]; cuts = np.sort((np.arange(n) / n + r.random() * .3 + (r.random(n) - .5) * .11) % 1); xs = xx[m] % 1
        j = np.searchsorted(cuts, xs) - 1; a = cuts[j]; b = cuts[(j + 1) % n]; a = np.where(j < 0, a - 1, a); b = np.where(b <= a, b + 1, b)
        ex = np.minimum(xs - a, b - xs); ey = np.minimum(yy[m] - hs[i], hs[i + 1] - yy[m]); rd = .035
        q = np.sqrt(np.maximum(0, rd - ex) ** 2 + np.maximum(0, rd - ey) ** 2); ed[m] = np.where((ex < rd) & (ey < rd), rd - q, np.minimum(ex, ey)); ident[m] = k + j % n; k += n
    t = r.random(k)[ident]; hue = r.random(k)[ident]; g = fbm(G, G, 40, 40, 114, 4); s = sm(.004, .022, ed); kk = sm(.004, .0085, ed)
    pal = np.array([hexc(c) for c in ("#DCCFB6", "#D3C5AB", "#E2D6C0", "#CFC3AF", "#D9C8A8")]); c = pal[(hue * 5).astype(int)] * (1 + (t - .5) * .10 + (g - .5) * .15)[..., None]
    c *= (1 + .07 * np.exp(-((ed - .016) / .006) ** 2))[..., None]
    joint = mix(hexc("#93876F"), hexc("#8B9660"), sm(.5, .62, fbm(G, G, 5, 5, 115, 3))[..., None]) * (.85 + .3 * g)[..., None]
    c = mix(joint, c, kk[..., None]); c *= (.95 + .1 * fbm(G, G, 2, 2, 116, 3))[..., None]
    return c, s * 9 + g * 2.5
def path():
    """Packed earth with fine gravel."""
    a = fbm(G, G, 3, 3, 121, 4); f = fbm(G, G, 90, 90, 122, 3); c = mix(hexc("#C4A06E"), hexc("#D8B985"), a[..., None]) * (.90 + .2 * f)[..., None]; H = f * 2 + a * 5
    for cells, seed, thr, cols in ((46, 123, .55, ("#E9D9B8", "#B8A17C", "#CDBB99", "#A89272")), (22, 124, .78, ("#D9CDB6", "#B3A58C", "#E6DCC8"))):
        ed, i, dx, dy = voronoi(G, G, cells, cells, seed, .7); r = np.random.default_rng(seed); n = cells * cells
        on = (r.random(n) > thr)[i]; rad = (.22 + r.random(n) * .13)[i]; d = np.hypot(dx, dy * 1.2); m = on * sm(rad, rad - .07, d); pal = np.array([hexc(q) for q in cols])[(r.random(n) * len(cols)).astype(int)[i]]
        sh = on * sm(rad + .10, rad, np.hypot(dx - .05, (dy - .08) * 1.2)) * (1 - m); c *= (1 - .28 * sh)[..., None]
        c = mix(c, pal * (1.02 - dy * .5)[..., None], m[..., None]); H += m * 5
    return c, H
def grass():
    """Soft meadow: layered short strokes in five greens, no hard spots, so it can repeat over a big field."""
    c = mix(hexc("#74A94F"), hexc("#8DBD60"), fbm(G, G, 3, 3, 131, 4)[..., None]); r = np.random.default_rng(132)
    greens = [hexc(q) for q in ("#6FA64B", "#83B957", "#97C968", "#7BB052", "#A7D276", "#639A45")]
    big = fbm(G, G, 4, 4, 133, 3)
    for n in range(15000):
        x, y = r.random() * G, r.random() * G; ln = 13 + r.random() * 22; lean = (r.random() - .5) * 13; b = big[int(y), int(x)]
        q = greens[int(np.clip((b - .5) * 5 + 2.5 + (r.random() - .5) * 4, 0, 5))]; al = .30 + r.random() * .35; k = int(ln)
        ts = np.arange(k) / k; ys = (y - ts * ln).astype(int) % G; wd = np.maximum(1, (2.7 * (1 - ts) + .4)); xs = x + lean * ts * ts
        for o in (-1, 0, 1, 2):
            m = np.abs(o) <= wd * .7; xi = (xs + o).astype(int) % G; a = (al * m * (.6 + .4 * ts))[:, None]; c[ys, xi] = c[ys, xi] * (1 - a) + q * (1 + .10 * (ts[:, None] - .4)) * a
    return c, None
def ground():
    for name, fn, rel in (("cobble", cobble, .5), ("paving", paving, .5), ("path", path, 0), ("grass", grass, 0)):
        c, H = fn(); save(os.path.join(OUT, f"town-{name}.webp"), down2(c), quality=90)
        if rel:
            n = down2(normal_from_height(blur(H, 1, True), rel, True)); v = n * 2 - 1; v /= np.linalg.norm(v, axis=-1, keepdims=True); save(os.path.join(OUT, f"town-{name}-n.webp"), v * .5 + .5, quality=88)

which = [a for a in sys.argv[sys.argv.index("--") + 1:]] if "--" in sys.argv else []
if not which or "a" in which: atlas_a()
if not which or "ground" in which: ground()
