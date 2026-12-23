"""Makes the surfaces of the rooms from height fields and from the approved free photos (../src/ph):
  js/town/assets/rooms/rooms-m.webp, rooms-h.webp   16 inside surfaces, 4 x 4 cells of 512 px: colour, and height
  js/town/assets/rooms/floor-<id>.webp, floor-<id>-h.webp   the five floors, 1024 px
  design/blender/rooms/surfaces.json   mean colours and real heights
  python design/blender/any.py --online design/blender/rooms/surfaces.py [names ... | floors | inside]
The app works out the relief from the heights when it loads. Only the lead runs this."""
import sys, os, json, time, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "town"))
import numpy as np
import paint
from paint import sm, mix, blur, voronoi, hexc, load, save
from materials import N, f32, yy, xx, n2, ridged, samp, col3, tint, over, rand, fine, grid_stones, small, strokes, PH
import layers
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "js", "town", "assets", "rooms")); os.makedirs(OUT, exist_ok=True); SHOTS = os.path.join(HERE, "shots"); os.makedirs(SHOTS, exist_ok=True)
one = np.ones((N, N), f32)

# ---------- wood ----------
_oak = {}
def oak(seed=5, F=30, warp=3.4):
    """A wide sheet of plain-sawn wood, grain along x: tone (0 pale early wood .. 1 dark late wood), pores, flecks, slow colour.
    Many narrow year rings that run almost straight, with a few long pointed arches where the saw met the heart."""
    if seed in _oak: return _oak[seed]
    w = n2(1, 3, seed, 3, .35); w2 = n2(5, 9, seed + 1, 3, .5); w3 = n2(40, 5, seed + 8, 2, .5); c = yy * F + (w - .5) * warp * 3.2 + (w2 - .5) * .9 + (w3 - .5) * .22; r = c % 1; ring = np.floor(c); band = samp(n2(1, 64, seed + 2, 2), (ring * .0713) % 1, xx); wide = n2(1, 5, seed + 9, 3)
    late = (np.clip(r, 0, 1) ** 1.6 * (1 - sm(.86, 1.0, r))) * (.35 + .9 * band); fib = n2(700, 11, seed + 3, 3, .62); fib2 = n2(300, 4, seed + 4, 3, .6); pores = sm(.66, .84, n2(560, 26, seed + 5, 2, .6)) * (.3 + .7 * sm(.6, .1, r)); fleck = sm(.74, .88, n2(60, 48, seed + 6, 2))
    _oak[seed] = tuple(np.asarray(a, f32) for a in (late, pores, fib * .55 + fib2 * .45, fleck, wide * .6 + n2(3, 2, seed + 7, 3) * .4)); return _oak[seed]
def boardwood(X, Y, tone, base, dark, seed=5, contrast=1.0):
    late, pores, fib, fleck, slow = (samp(a, Y, X) for a in oak(seed)); t = (late - .28) * .62 + (fib - .5) * .62 + (slow - .5) * .45
    c = over(tint(base, 1 + (tone - .5) * .26 - t * .24 * contrast), dark, np.clip(pores * .30 + late * .13, 0, .6) * contrast); c = over(c, "#F0D9AE", fleck * .10); return c, -late * .00030 - pores * .00060 + (fib - .5) * .00022, t
def f_holz():
    """Wide oak boards, 12 to the picture (21 cm), oiled, with fine bevels; every board from another place of the trunk."""
    n = 12; r = np.random.default_rng(11); row = np.floor(yy * n).astype(np.int32); f = yy * n - row; H = np.zeros((N, N), f32); C = np.zeros((N, N, 3), f32); ed = np.minimum(f, 1 - f) / n; ident = np.zeros((N, N), np.int32); X = np.zeros((N, N), f32); Y = np.zeros((N, N), f32); T = np.zeros((N, N), f32); hue = np.zeros((N, N), f32)
    for k in range(n):
        m = row == k; cuts = np.sort((r.random() + np.array([0, .5 + (r.random() - .5) * .22])) % 1); x = xx[m]; j = np.where((x >= cuts[0]) & (x < cuts[1]), 0, 1); d = np.minimum(np.abs((x - cuts[0] + .5) % 1 - .5), np.abs((x - cuts[1] + .5) % 1 - .5)); ed[m] = np.minimum(ed[m], d); a = r.random((2, 5)).astype(f32)
        X[m] = x * .9 * np.where(a[j, 4] > .5, 1, -1) + a[j, 0]; Y[m] = f[m] / n * 1.15 + a[j, 1]; T[m] = a[j, 2]; hue[m] = a[j, 3]
    C, h, t = boardwood(X, Y, T, "#C79A63", "#7A5230"); C *= np.stack([1 + (hue - .5) * .05, np.ones_like(hue), 1 - (hue - .5) * .14], -1)
    for _ in range(9):   # a few knots
        ky, kx = r.random(), r.random(); dx, dy = (xx - kx + .5) % 1 - .5, (yy - ky + .5) % 1 - .5; d = np.hypot(dx / 1.7, dy); C = over(C, "#5E3B20", np.exp(-(d / .0050) ** 2) * .8 + .30 * np.exp(-((d - .0085) / .0022) ** 2))
    g = .0011; s = sm(0, g * 2.6, ed); H = h + .0011 * s + (T - .5) * .0003; joint = ed < g * .55
    C = C * (.70 + .30 * sm(0, g * 3.2, ed))[..., None]; C = np.where(joint[..., None], col3("#4B3320"), C); return C, H, .40 + np.clip(-t, 0, 1) * .10 + (n2(6, 6, 31, 4) - .5) * .16 + joint * .4
def f_parkett():
    """Herringbone in smoked oak: blocks 7 x 49 cm, laid corner to corner, waxed."""
    q, m2 = 7, 3; m1 = q * m2; w = 1 / (m1 * math.sqrt(2)); a, b = (xx + yy) / math.sqrt(2) / w, (xx - yy) / math.sqrt(2) / w; i, j = np.floor(a).astype(np.int32), np.floor(b).astype(np.int32); fa, fb = a - i, b - j; kk = (i - j) % (2 * q); hor = kk < q
    along = np.where(hor, kk + fa, (2 * q - 1 - kk) + fb); across = np.where(hor, fb, fa); ca = np.where(hor, i - kk + q / 2, i + .5); cb = np.where(hor, j + .5, j - (2 * q - 1 - kk) + q / 2)
    cx, cy = ((ca + cb) / math.sqrt(2) * w) % 1, ((ca - cb) / math.sqrt(2) * w) % 1; ident = (np.round(cx * 997).astype(np.int64) % 997 * 1009 + np.round(cy * 997).astype(np.int64) % 997); u, ident = np.unique(ident, return_inverse=True); ident = ident.reshape(N, N); r = np.random.default_rng(21); k = len(u); R = r.random((k, 5)).astype(f32)
    X = along * w * .9 + R[ident, 0]; Y = across * w * 1.6 + R[ident, 1]; T = R[ident, 2]; C, h, t = boardwood(X, Y, T, "#A67042", "#54301A", 5, 1.1); sheen = np.where(hor, 1.035, .965); C *= (sheen * (1 + (R[ident, 3] - .5) * .12))[..., None]; C *= np.stack([1 + (R[ident, 4] - .5) * .06, one, 1 - (R[ident, 4] - .5) * .16], -1)
    ed = np.minimum(np.minimum(across, 1 - across), np.minimum(along, q - along)) * w; g = .0008; H = h * .8 + .0008 * sm(0, g * 2.5, ed) + (T - .5) * .00035; C *= (.72 + .28 * sm(0, g * 3, ed))[..., None]; joint = ed < g * .5; C = np.where(joint[..., None], col3("#33200F"), C); print("  blocks in the pattern:", k); return C, H, .32 + (n2(5, 5, 23, 4) - .5) * .16 + (R[ident, 3] - .5) * .08 + joint * .4
def f_fliesen():
    """Cream eight-sided floor tiles with small slate-blue squares set into the corners, 6 to the picture."""
    n = 6; r = np.random.default_rng(31); u, v = xx * n, yy * n; i, j = np.floor(u).astype(np.int32), np.floor(v).astype(np.int32); fx, fy = u - i, v - j; ci, cj = np.round(u).astype(np.int32), np.round(v).astype(np.int32); d = np.abs(u - ci) + np.abs(v - cj); s = .235; gr = .013
    inset = d < s; e = np.where(inset, (s - d) / 1.414 - gr, np.minimum(np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)), (d - s) / 1.414) - gr); R = r.random((n, n, 3)).astype(f32); R2 = r.random((n, n)).astype(f32); T = np.where(inset, R2[cj % n, ci % n], R[j % n, i % n, 0]); hue = R[j % n, i % n, 1]
    cl = n2(9, 9, 32, 5, .55); spk = sm(.72, .86, n2(210, 210, 33, 2)); vein = np.exp(-((samp(n2(5, 5, 34, 5), yy + T * .37, xx + hue * .61) - .5) / .018) ** 2)
    cream = tint("#E4DDCF", 1 + (T - .5) * .07 + (cl - .5) * .10); cream = over(cream, "#CDBD9F", np.clip(vein * .16 + spk * .10 + (hue - .5) * .10, 0, .4)); blue = tint("#5F7183", 1 + (T - .5) * .22 + (cl - .5) * .22); blue = over(blue, "#93A3AE", spk * .3)
    C = np.where(inset[..., None], blue, cream); on = e > 0; dome = np.exp(-np.maximum(e, 0) / .035); H = np.where(on, .0032 - .0022 * dome + (cl - .5) * .0003, .0002 + (fine(35) - .5) * .0006); C = np.where(on[..., None], C * (1 - .10 * dome)[..., None], tint("#B7AD9C", .92 + (fine(36) - .5) * .3 + (cl - .5) * .3)); return C, H, np.where(on, .16 + (cl - .5) * .10 + np.where(inset, .08, 0), .9)
def pile_(seed, tufts, ln, wd, cols, lean=(.35, 2.2)):
    C = tint(cols[0], .74 + fine(seed) * .12); H = (n2(90, 90, seed + 1, 2) - .5) * .002; strokes(tufts, ln, wd, cols, seed + 2, H, C, (.001, .012), .6, None, .42); H = blur(H.astype(np.float64), 1.2, True).astype(f32); m = C.mean((0, 1)); return m + (C - m) * .62, H
def f_teppich():
    """Fitted carpet: short dense tufts, a little trodden."""
    C, H = pile_(41, 60000, .010, .0034, ("#B7A8C9", "#A999BC", "#C4B6D4", "#B09FC4")); m = n2(4, 4, 45, 4); C *= (.93 + (m - .5) * .16 + (n2(60, 60, 46, 2) - .5) * .12)[..., None]; return C, H * .28, one
def f_stein():
    """Large honed limestone slabs in courses, narrow joints, soft clouds and a few veins."""
    ed, i, lx, ly = grid_stones(5, [3, 2, 3, 2, 3], 51, .0020, .004, .26, .0006, np.array([0, .19, .42, .60, .81, 1.0])); r = np.random.default_rng(52); k = i.max() + 1; T, a, b, hu = (rand(r, k, i) for _ in range(4)); X, Y = xx + a, yy + b
    cl = samp(n2(5, 7, 53, 6, .55), Y, X); fos = sm(.66, .80, samp(n2(46, 52, 54, 3, .55), Y, X)); v = samp(n2(4, 3, 55, 6, .52), Y, X); vein = np.exp(-((v - .5) / .008) ** 2) * sm(.45, .62, samp(n2(5, 5, 56, 2), Y, X)); g = fine(57)
    C = tint("#B7B0A4", 1 + (T - .5) * .16 + (cl - .5) * .34 + (g - .5) * .06); C = over(C, "#CFC2A9", np.clip((hu - .35) * .5, 0, .3)); C = over(C, "#DDD4C2", vein * .26); C = over(C, "#8D8374", fos * .20); on = ed > 0; s = 1 - np.exp(-np.maximum(ed, 0) / .0030)
    H = np.where(on, .0030 * s + (cl - .5) * .0005 + (T - .5) * .0004 - fos * .0002, (g - .5) * .0006); C = np.where(on[..., None], C * (.84 + .16 * s)[..., None], tint("#857B6B", .9 + (g - .5) * .4)); return C, H, np.where(on, .30 + (cl - .5) * .22 + fos * .12, .92)

# ---------- surfaces that the model colours ----------
def i_painted(): b = n2(5, 5, 101, 4); g = fine(102); o = n2(60, 60, 103, 2); return tint("#F4F2EE", .97 + (b - .5) * .05 + (g - .5) * .02), (o - .5) * .00022 + (b - .5) * .0004 + (g - .5) * .00003, .5 + (b - .5) * .2
def i_timber():
    late, pores, fib, fleck, slow = oak(105, 24, 2.6); t = (late - .28) * .6 + (fib - .5) * .62 + (slow - .5) * .4; C = tint("#E6D9C4", 1 - t * .32); C = over(C, "#9A7A55", np.clip(pores * .30 + late * .14, 0, .5)); return C, -late * .0003 - pores * .0006 + (fib - .5) * .0003, .5 + late * .1 + pores * .2
def i_metal(): a, b = n2(700, 6, 111, 2, .6), n2(160, 3, 112, 3); m = n2(5, 5, 113, 4); return tint("#ECEBEA", .96 + (a - .5) * .10 + (b - .5) * .06 + (m - .5) * .06), (a - .5) * .00016 + (b - .5) * .0001, .42 + (a - .5) * .2 + (m - .5) * .2
def i_plaster(): o = n2(86, 86, 121, 3, .6); b = n2(6, 6, 122, 4); g = fine(123); return tint("#F2F0EC", .97 + (o - .5) * .05 + (b - .5) * .05 + (g - .5) * .02), (o - .5) * .0016 + (b - .5) * .0016 + (g - .5) * .0002, .9 + (o - .5) * .1
def i_pile(): C, H = pile_(131, 52000, .012, .0040, ("#D9D6D1", "#C9C5BF", "#E9E6E2", "#DDD9D3")); return C, H * .34, one
def i_walltile():
    n = 8; r = np.random.default_rng(141); u, v = xx * n, yy * n; i, j = np.floor(u).astype(np.int32) % n, np.floor(v).astype(np.int32) % n; fx, fy = u % 1, v % 1; R = r.random((n, n, 4)).astype(f32)[j, i]; gr = .022; rd = .06; ex, ey = np.minimum(fx, 1 - fx) - gr, np.minimum(fy, 1 - fy) - gr
    e = np.where((ex < rd) & (ey < rd), rd - np.hypot(np.maximum(0, rd - ex), np.maximum(0, rd - ey)), np.minimum(ex, ey)); on = e > 0; dome = np.exp(-np.maximum(e, 0) / .05); wav = n2(20, 20, 142, 3) - .5; tl = ((R[..., 1] - .5) * (fx - .5) + (R[..., 2] - .5) * (fy - .5)) * .0011
    C = tint("#F3F1EC", 1 + (R[..., 0] - .5) * .055 + wav * .03 - dome * .06); H = np.where(on, .0032 - .0024 * dome + wav * .0004 + tl, .0003 + (fine(143) - .5) * .0004); return np.where(on[..., None], C, tint("#CFC8BB", .95 + (fine(144) - .5) * .25)), H, np.where(on, .12, .9)
def i_wool():
    """Stocking stitch in thick yarn: rows of V, 16 across."""
    n, m = 16, 22; wob = (n2(7, 7, 151, 3) - .5) * .30; u = xx * n + wob; j0 = yy * m + (n2(7, 7, 152, 3) - .5) * .30; i = np.floor(u); f = u - i; side = np.where(f < .5, -1, 1); q = np.where(f < .5, f * 2, (1 - f) * 2); v = j0 - q * .95; jj = np.floor(v); g = v - jj   # q: 0 outside, 1 in the middle of the stitch
    body = np.sqrt(np.clip(1 - ((q - .52) / .56) ** 2, 0, 1)) * np.sqrt(np.clip(1 - ((g - .5) / .56) ** 2, 0, 1)); tw = np.sin((g * 1.4 + q * 2.2) * 2 * np.pi * 1.6) * .5 + .5; fz = fine(153); hair = n2(420, 420, 154, 2); T = np.random.default_rng(155).random((m, n)).astype(f32)[(jj % m).astype(int), (i % n).astype(int)]
    H = body * .0050 + tw * body * .0007 + (hair - .5) * .0008; return tint("#E4E0DA", .40 + body * .58 + (tw - .5) * .10 * body + (fz - .5) * .16 + (T - .5) * .07), H, one
def i_wicker():
    """Basket weave: flat willow strands over and under."""
    n = 10; u, v = xx * n, yy * n; i, j = np.floor(u).astype(np.int32), np.floor(v).astype(np.int32); fx, fy = u - i, v - j; over_ = (i + j) % 2 == 0; r = np.random.default_rng(161)
    ha = np.cos((fx - .5) * np.pi) * .9 + .1; hb = np.cos((fy - .5) * np.pi) * .9 + .1; sa = np.sqrt(np.clip(1 - ((fy - .5) / .46) ** 2, 0, 1)); sb = np.sqrt(np.clip(1 - ((fx - .5) / .46) ** 2, 0, 1)); T1 = r.random((n, n)).astype(f32)[j % n, i % n]; gr1, gr2 = n2(420, 22, 162, 2), n2(22, 420, 163, 2)
    h = np.where(over_, ha * sa, hb * sb); g = np.where(over_, gr1, gr2); H = h * .0036 + (g - .5) * .0005; return tint("#DCCDB2", .60 + h * .40 + (g - .5) * .26 + (T1 - .5) * .18), H, .8 + (g - .5) * .2
def i_paper(): a, b = n2(210, 2, 171, 2, .7), n2(70, 1, 172, 2); return tint("#F1EBDD", .84 + (a - .5) * .34 + (b - .5) * .20), (a - .5) * .0011 + (b - .5) * .0008, one
def i_stone():
    ed, i, dx, dy = voronoi(N, N, 150, 150, 181, .9); r = np.random.default_rng(182); T = rand(r, i.max() + 1, i); cl = n2(8, 8, 183, 5); g = fine(184); C = tint("#D8D4CC", .84 + (T - .5) * .46 + (cl - .5) * .16 + (g - .5) * .12); C = over(C, "#8E867A", (T > .90) * .55); C = over(C, "#F7F4EE", (T < .08) * .7); return C, (T - .5) * .00006 + (cl - .5) * .0002, .28 + (T - .5) * .10
def i_clay(): m = n2(9, 9, 191, 5); g = fine(192); th = n2(120, 3, 193, 3); pit = sm(.78, .9, n2(130, 130, 194, 2)); return tint("#EAE3D8", .93 + (m - .5) * .22 + (g - .5) * .10 + (th - .5) * .10 - pit * .12), (m - .5) * .0014 + (th - .5) * .0012 + (g - .5) * .0004 - pit * .0006, .86 + (g - .5) * .1
def heightof(nx, ny, size):
    """The height field that has these slopes (Frankot and Chellappa), from a photo's relief picture."""
    n = nx.shape[0]; x, y = nx * 2 - 1, ny * 2 - 1; z = np.sqrt(np.clip(1 - x * x - y * y, .05, 1)); p, q = -x / z, y / z; fx, fy = np.meshgrid(np.fft.fftfreq(n) * 2 * np.pi, np.fft.fftfreq(n) * 2 * np.pi); d = fx ** 2 + fy ** 2; d[0, 0] = 1
    F = (-1j * fx * np.fft.fft2(p) - 1j * fy * np.fft.fft2(q)) / d; F[0, 0] = 0; h = np.real(np.fft.ifft2(F)) * size / n; h = h - blur(h, 9, True); lo, hi = np.percentile(h, .5), np.percentile(h, 99.5); return np.clip(h, lo, hi).astype(f32)
PHOTO = {"linen": ("rough_linen_diff", "rough_linen", 1.9), "corduroy": ("ribbed_corduroy_diff", "ribbed_corduroy", 2.2), "tweed": ("poly_wool_herringbone_diff", "poly_wool_herringbone", 2.0), "leather": ("brown_leather_albedo", "brown_leather", 1.2), "jersey": ("cotton_jersey_diff", "cotton_jersey", 1.5)}
def photo(name):
    """Cloth and leather from the free photos: made pale and even, contrast raised, relief turned into height."""
    a, b, con = PHOTO[name]; get = lambda f: load(os.path.join(PH, f))[:1024, :1024, :3].astype(f32); C, nn, arm = get(a + "_1k.jpg"), get(b + "_nor_gl_1k.jpg"), get(b + "_arm_1k.jpg"); g = C @ np.array([.3, .59, .11], f32); g = g / np.maximum(.02, blur(g.astype(np.float64), 60, True).astype(f32)); g = 1 + (g - 1) * con; ao = arm[..., 0]; ao = ao / ao.mean()
    return tint("#D9D6D1", np.clip(g * (.75 + .25 * ao), .35, 1.32)), heightof(nn[..., 0], nn[..., 1], layers.INSIDE[name]["size"]), arm[..., 1]

def finish(C, H, size):
    """Shade in the cracks goes into the colour; height is stretched to 0..1 (the real range is kept as a number)."""
    n = C.shape[0]; px = size / n; Hb = blur(H.astype(np.float64), max(2, int(.006 / px)), True).astype(f32); cav = np.clip((Hb - H) / .0026, 0, 1); C = np.clip(C, 0, 1) * (1 - .26 * cav)[..., None]; lo, hi = float(np.percentile(H, .2)), float(np.percentile(H, 99.8)); return C, np.clip((H - lo) / max(1e-7, hi - lo), 0, 1), hi - lo
HP = dict(stein=512, fliesen=512, holz=1024, parkett=1024); means = {}; MF = os.path.join(HERE, "surfaces.json")
if os.path.exists(MF): means = json.load(open(MF))
def floors(names):
    for n in names:
        t = time.time(); size = layers.FLOORS[n]["size"]; C, H, ro = globals()["f_" + n](); C, h, rng = finish(C, H * 1.0, size); px = dict(teppich=512).get(n, 1024); C = small(C, px); h = small(h, px if px < 1024 else HP.get(n, 1024))
        save(os.path.join(OUT, f"floor-{n}.webp"), C, quality=dict(teppich=46, stein=66, fliesen=70, parkett=60).get(n, 66)); save(os.path.join(OUT, f"floor-{n}-h.webp"), np.repeat(h[..., None], 3, -1), quality=dict(teppich=26, parkett=30, holz=36).get(n, 50)); means["floor-" + n] = dict(mean=[round(float(v), 4) for v in (C ** 2.2).mean((0, 1))], h=round(rng, 6)); save(os.path.join(SHOTS, f"floor-{n}.jpg"), small(C, 512), quality=88)
        print("ready: floor", n, means["floor-" + n], f"{time.time() - t:.0f} s", flush=True)
def inside():
    M, G = np.zeros((2048, 2048, 3), f32), np.zeros((2048, 2048), f32)
    for n, L in layers.INSIDE.items():
        t = time.time(); C, H, ro = photo(n) if n in PHOTO else globals()["i_" + n](); C, h, rng = finish(C, H, L["size"]); C, h = small(C, 512), small(h, 512); y, x = L["i"] // 4 * 512, L["i"] % 4 * 512; M[y:y + 512, x:x + 512] = C; G[y:y + 512, x:x + 512] = h; means[n] = dict(mean=[round(float(v), 4) for v in (C ** 2.2).mean((0, 1))], h=round(rng, 6)); print("ready:", n, means[n], f"{time.time() - t:.0f} s", flush=True)
    save(os.path.join(OUT, "rooms-m.webp"), M, quality=50); save(os.path.join(OUT, "rooms-h.webp"), np.repeat(G[..., None], 3, -1), quality=24); save(os.path.join(SHOTS, "inside-m.jpg"), small(M, 1024), quality=86); save(os.path.join(SHOTS, "inside-h.jpg"), np.repeat(small(G, 1024)[..., None], 3, -1), quality=86)
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; f = [n for n in a if n in layers.FLOORS] or (list(layers.FLOORS) if not a or "floors" in a else [])
    if f: floors(f)
    if not a or "inside" in a: inside()
    json.dump(means, open(MF, "w"), indent=0, sort_keys=True)
