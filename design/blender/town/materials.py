"""Makes the tiling materials of the town from height fields: colour, relief, roughness, shade in the cracks.
Each layer is 1024 x 1024 and repeats both ways; numbers and sizes: textures_layout.LAYERS.
  js/town/assets/town-m-<layer>.webp   colour (stone, wood, soil in their own colours; plaster, tiles, paint pale: the model tints them)
  js/town/assets/town-r-<layer>.webp   four grey pictures in one: relief x | relief y / roughness | shade
  js/town/assets/town-m-low.webp, town-r-low.webp   all layers small, for the first seconds
  python design/blender/run.py design/blender/town/materials.py [layer ...]        (about 10 s a layer)
The relief is worked out at 2048 px in real proportions, the shade by looking for the horizon in 12 directions."""
import sys, os, time, gc, math, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paint import *
from textures_layout import LAYERS, PHOTOS
N = 2048; f32 = np.float32
yy, xx = np.meshgrid((np.arange(N, dtype=f32) + .5) / N, (np.arange(N, dtype=f32) + .5) / N, indexing="ij")
SOFT = {"cobble", "paving", "bark", "straw", "grass", "soil", "gravel", "rock"}   # rough by nature: stronger compression does not show (all town files together: at most 14 MB)
def n2(cy, cx, seed, o=4, g=.5): return fbm(N, N, cy, cx, seed, o, g)
def ridged(cy, cx, seed, o=5):
    s = np.zeros((N, N), f32); a = 1; t = 0
    for i in range(o): s += a * (1 - np.abs(vnoise(N, N, cy, cx, seed + 31 * i) * 2 - 1)) ** 2; t += a; a *= .5; cy *= 2; cx *= 2
    return s / t
def samp(a, y, x): return a[np.floor((y % 1) * N).astype(np.int32) % N, np.floor((x % 1) * N).astype(np.int32) % N]
def ao_of(H, size, reach=.045, dirs=12, steps=7):
    px = size / N * 2; H = H[::2, ::2].astype(f32); occ = np.zeros_like(H)
    for d in range(dirs):
        a = 2 * np.pi * d / dirs; hor = np.zeros_like(H)
        for s in range(1, steps + 1):
            r = reach * (s / steps) ** 1.7; dy, dx = int(round(np.sin(a) * r / px)), int(round(np.cos(a) * r / px))
            if dy or dx: hor = np.maximum(hor, (np.roll(H, (dy, dx), (0, 1)) - H) / (np.hypot(dx, dy) * px))
        occ += hor / np.sqrt(1 + hor * hor)
    return np.clip(1 - occ / dirs, 0, 1)
col3 = lambda c: np.asarray(hexc(c) if isinstance(c, str) else c, f32)
def tint(c, lum): return col3(c)[None, None, :] * lum[..., None]
def pick(pal, r, ids): return np.array([hexc(c) for c in pal], f32)[(r.random(ids.max() + 1) * len(pal)).astype(int)][ids]
def over(c, col, m): col = col3(col); return c * (1 - m[..., None]) + (col if col.ndim > 1 else col[None, None, :]) * m[..., None]
def rand(r, n, ids): return r.random(n).astype(f32)[ids]
fine = lambda seed: n2(256, 256, seed, 3, .6)

def grid_stones(rows, per, seed, joint, rnd_, jit=.3, warp=.006, hs=None):
    """Courses of blocks, periodic both ways: edge distance (in pictures), number, local -1..1 coordinates."""
    r = np.random.default_rng(seed); y = (yy + (n2(5, 5, seed, 3) - .5) * warp * 2) % 1; x = xx + (n2(6, 6, seed + 1, 3) - .5) * warp * 2
    hs = np.linspace(0, 1, rows + 1) if hs is None else hs; ed, lx, ly = (np.zeros((N, N), f32) for _ in range(3)); ident = np.zeros((N, N), np.int32); k = 0
    for i in range(rows):
        m = (y >= hs[i]) & (y < hs[i + 1]); n = per if isinstance(per, int) else per[i]; cuts = np.sort(((np.arange(n) + (i % 2) * .5 + (r.random(n) - .5) * jit) / n) % 1); q = x[m] % 1
        j = np.searchsorted(cuts, q) - 1; a = cuts[j]; b = cuts[(j + 1) % n]; a = np.where(j < 0, a - 1, a); b = np.where(b <= a, b + 1, b)
        ex = np.minimum(q - a, b - q); ey = np.minimum(y[m] - hs[i], hs[i + 1] - y[m]); e = np.where((ex < rnd_) & (ey < rnd_), rnd_ - np.hypot(np.maximum(0, rnd_ - ex), np.maximum(0, rnd_ - ey)), np.minimum(ex, ey))
        ed[m] = e - joint; ident[m] = k + j % n; lx[m] = (q - (a + b) / 2) / ((b - a) / 2); ly[m] = (y[m] - (hs[i] + hs[i + 1]) / 2) / ((hs[i + 1] - hs[i]) / 2); k += n
    return ed, ident, lx, ly

def m_rooftile():
    """Plain clay tiles with rounded tips, 12 x 12 to the unit, fired unevenly, each lying a little differently."""
    n = 12; r = np.random.default_rng(3); jt = lambda: r.random((n, n)).astype(f32); tone, hue, tx, ty, slide, burn = jt(), jt(), jt() - .5, jt(), jt() - .5, jt()
    u = xx * n + (n2(9, 9, 5, 2) - .5) * .05; v = yy * n; H = np.full((N, N), -1, f32); C = np.zeros((N, N, 3), f32); rough = np.zeros((N, N), f32); base = col3("#C9B7A8"); g = fine(7); blot = n2(40, 40, 8, 4)
    for back in (1, 0, -1):   # from below to above: a tile covers the upper half of the row under it
        row = np.floor(v).astype(np.int32) + back; q = u + (row % 2) * .5; ci = np.floor(q).astype(np.int32); R_, K = row % n, ci % n; fx = (q - ci) * 2 - 1; t = v - row + slide[R_, K] * .07    # t: 0 where the upper row ends, 1 at this tile's tip
        tip = 1 - .34 * (1 - np.sqrt(np.clip(1 - np.abs(fx) ** 2.3, 0, 1))); ed = np.minimum((tip - t) * .5, (.95 - np.abs(fx)) * .5); on = ed > 0
        h = .0125 * (t + 1) * .5 + .0026 * (1 - fx * fx) + tx[R_, K] * .0034 * fx + ty[R_, K] * .0024 * t + (g - .5) * .0011 + (blot - .5) * .0016 - .0046 * np.exp(-np.maximum(ed, 0) / .022)
        c = base * (1 + (tone[R_, K] - .5) * .30)[..., None] * np.stack([1 + (hue[R_, K] - .5) * .12, np.ones((N, N), f32), 1 - (hue[R_, K] - .5) * .16], -1); c = over(c, "#5F5451", np.clip((burn[R_, K] - .80) * 3.2, 0, .62) * (.6 + .8 * blot))
        c *= ((1 + (g - .5) * .22 + (blot - .5) * .28 - .18 * np.exp(-np.maximum(ed, 0) / .012) + .10 * np.exp(-((ed - .035) / .018) ** 2)) * (1 - .30 * sm(.35, -.15, t)))[..., None]
        H = np.where(on, h, H); C = np.where(on[..., None], c, C); rough = np.where(on, .80 + (g - .5) * .2 + (tone[R_, K] - .5) * .12, rough)
    gap = H < -.5; H = np.where(gap, 0, H); C = np.where(gap[..., None], col3("#4A3F3A"), C); rough = np.where(gap, .95, rough); lich = sm(.60, .70, n2(18, 18, 21, 5, .62)) * sm(.45, .62, n2(4, 4, 22, 2))
    return over(C, "#D8D6C6", lich * .5), H, np.maximum(rough, .92 * lich)
def m_plaster():
    """Lime render: fine grain, float marks, soft repairs, a few hair cracks."""
    big, mid, gr = n2(3, 3, 31, 4), n2(14, 14, 32, 5), fine(33); swirl = samp(n2(60, 24, 34, 3), yy + (mid - .5) * .05, xx + (n2(8, 8, 35, 3) - .5) * .08); grains = sm(.55, .9, vnoise(N, N, 420, 420, 36))
    H = (mid - .5) * .0050 + (swirl - .5) * .0020 + (gr - .5) * .0010 + grains * .0007; d = np.abs(n2(3, 3, 37, 6, .55) - .5); crack = np.exp(-(d / .0016) ** 2) * sm(.60, .70, n2(3, 3, 38, 3)); H -= crack * .0012
    c = tint("#F1ECE3", .93 + (big - .5) * .10 + (mid - .5) * .11 + (swirl - .5) * .06 + (gr - .5) * .07); c = over(c, "#CDBFA8", sm(.60, .82, n2(5, 5, 39, 5)) * .30) * (1 - crack * .20)[..., None]; return c, H, .90 + (gr - .5) * .12 - (mid - .5) * .06
def stoneface(ed, ident, lx, ly, seed, relief, edge, pal, chisel=0, joint_col="#8E8471", tilt=.0022, vary=.2, chips=.35):
    """Hewn faces: each stone sits at its own height and slant, edges are broken, joints are sandy."""
    r = np.random.default_rng(seed); k = ident.max() + 1; g = fine(seed + 1); med = n2(30, 30, seed + 2, 5, .55); crag = ridged(12, 12, seed + 3); ed = ed + (med - .5) * edge * chips * 1.6 + (n2(90, 90, seed + 4, 2) - .5) * edge * chips * .5
    s = 1 - np.exp(-np.maximum(ed, 0) / (edge * .55)); top = relief * (.80 + .35 * rand(r, k, ident)) + tilt * 2 * ((rand(r, k, ident) - .5) * lx + (rand(r, k, ident) - .5) * ly) + (med - .5) * .0056 + (crag - .5) * .0044 + (g - .5) * .0017
    if chisel: top += np.sin((xx + yy * (rand(r, k, ident) - .5) * 1.4) * 2 * np.pi * chisel + med * 9) * .0007
    H = np.where(ed > 0, top * s, (g - .5) * .0024 + (med - .5) * .0022); c = pick(pal, r, ident) * ((1 + (rand(r, k, ident) - .5) * vary) * (1 + (med - .5) * .32 + (g - .5) * .26 + (crag - .5) * .12))[..., None]
    c = over(c, "#6F6456", sm(.60, .85, n2(16, 16, seed + 6, 4)) * .30) * (1 + .10 * np.exp(-((ed - edge * .8) / (edge * .5)) ** 2))[..., None]; c = np.where((ed > 0)[..., None], c, tint(joint_col, .92 + (g - .5) * .5 + (med - .5) * .3))
    return c, H, np.where(ed > 0, .82 + (g - .5) * .16 - (med - .5) * .10, .95)
def m_ashlar():
    """Dressed sandstone in one piece, without joints: it is used for sills, steps, corner stones and door frames, which are single stones."""
    one = np.ones((N, N), f32); c, H, ro = stoneface(one * .2, np.zeros((N, N), np.int32), one * 0, one * 0, 42, .0060, .010, ("#CDBFA3",), 0, vary=0, chips=0); bed = n2(3, 26, 44, 4) - .5; big = n2(4, 4, 45, 4) - .5
    r = np.random.default_rng(46); pits = sm(.74, .84, n2(110, 95, 47, 3)); return over(c * (1 + bed * .16 + big * .16)[..., None], "#8D7E66", pits * .22), H - pits * .0012 + bed * .0012, ro
def m_stonewall():
    ed, i, dx, dy = voronoi(N, N, 9, 8, 61, .62, .92); ed = ed + (n2(12, 12, 62, 4) - .5) * .16; return stoneface((ed - .075) / 8.5, i, dx * 2, dy * 2, 64, .0150, .017, ("#9F968A", "#B1A48E", "#8C8780", "#BCAE94", "#A08F78", "#978D7F", "#7F7C78"), joint_col="#A2967F", tilt=.0045, vary=.26, chips=.30)
def m_brick():
    ed, i, lx, ly = grid_stones(20, 7, 51, .0052, .006, .05, .0025); return stoneface(ed, i, lx, ly, 52, .0070, .0055, ("#9C5A44", "#A9674F", "#8C4E3B", "#B27A60", "#7E4A3E", "#A1634C"), joint_col="#BBAF9B", tilt=.0008, vary=.26, chips=.45)
def moss_in(c, H, ro, where, seed, amount=.62):
    m = where * sm(amount - .10, amount + .06, n2(5, 5, seed, 4)); f = fine(seed + 1); return over(c, tint("#5C6B33", .7 + f * .7), m * .85), H + m * (.0022 + f * .0016), np.maximum(ro, m * .97)
def m_cobble():
    """Granite setts in shallow arcs, 14 to the unit (18 cm)."""
    n = 14; y = yy + .050 * (1 - (2 * ((xx * 2) % 1) - 1) ** 2) + (n2(9, 9, 101, 3) - .5) * .020; x = xx + (n2(9, 9, 102, 3) - .5) * .022; row = np.floor(y * n).astype(np.int32); fy = y * n - row; r = np.random.default_rng(103); u = x * n + r.random(n).astype(f32)[row % n]; ci = np.floor(u).astype(np.int32); fx = u - ci
    j0 = ((r.random((n, n)) - .5) * .34).astype(f32); J = lambda c: j0[row % n, c % n]; ci = np.where(fx < J(ci), ci - 1, np.where(fx > 1 + J(ci + 1), ci + 1, ci)); lx = u - ci - J(ci); wd = 1 + J(ci + 1) - J(ci); ex, ey, rd = np.minimum(lx, wd - lx), np.minimum(fy, 1 - fy), .26
    ed = np.where((ex < rd) & (ey < rd), rd - np.hypot(np.maximum(0, rd - ex), np.maximum(0, rd - ey)), np.minimum(ex, ey)); i = (row % n) * n + ci % n; sx, sy = lx / wd * 2 - 1, fy * 2 - 1
    c, H, ro = stoneface((ed - .070) / 14, i, sx, sy, 104, .0110, .0125, ("#8B8782", "#A09A90", "#77757A", "#ADA294", "#968B7D", "#83807B"), joint_col="#5E5546", tilt=.0022, vary=.28, chips=.22)
    dome = .0045 * np.clip(1 - sx ** 2, 0, 1) * np.clip(1 - sy ** 2, 0, 1); H = H + dome * (ed > .07); ro = np.where(ed > .07, ro - .20 * sm(0, .004, dome), ro); return moss_in(c, H, ro, ed < .085, 105)
def m_paving():
    ed, i, lx, ly = grid_stones(5, [3, 4, 3, 4, 3], 111, .0050, .012, .30, .006, np.array([0, .20, .37, .58, .77, 1.0])); c, H, ro = stoneface(ed, i, lx, ly, 112, .0085, .008, ("#B9AE98", "#A9A08E", "#C4B79C", "#B0A48C", "#9F988A"), joint_col="#6E6552", tilt=.0016, vary=.16, chips=.34); return moss_in(c, H, ro, ed < .0012, 113, .56)
def wood(gy, gx, seed, freq, ring):
    """Sawn grain along x: warped yearly rings, pores, dark late wood."""
    w = n2(gy, gx, seed, 4); k = (yy * freq + (w - .5) * ring) % 1; return np.exp(-((k - .85) / .12) ** 2) + .55 * np.exp(-((k - .5) / .3) ** 2), n2(512, 9, seed + 2, 2, .6), n2(96, 5, seed + 3, 3), w
def cracks(n, ln, wd, seed, wander=.18):
    """Drying cracks: long thin spindles that follow the grain (along x). 0..1"""
    r = np.random.default_rng(seed); o = np.zeros((N, N), f32)
    for i in range(n):
        k = int(ln * N * (.35 + r.random() ** 2 * 1.3)); t = np.arange(k) / k; x = (r.random() * N + np.arange(k)).astype(int) % N; y = r.random() * N + np.cumsum(np.convolve(r.standard_normal(k), np.ones(60) / 60, "same")) * wander; half = wd * N * (.5 + r.random()) * np.sin(np.pi * t) ** .7; m = int(half.max()) + 2
        for d in range(-m, m + 1): yi = np.floor(y + d).astype(int) % N; o[yi, x] = np.maximum(o[yi, x], np.clip(half + .5 - np.abs(d), 0, 1))
    return o
def m_timber():
    late, p, l, w = wood(4, 2, 81, 15, 7); crack = np.maximum(cracks(34, .30, .0016, 83), cracks(110, .12, .0007, 85)); H = (l - .5) * .0050 + (p - .5) * .0022 - late * .0011 + (n2(10, 16, 86, 2) - .5) * .0055 - crack * .0075
    c = tint("#B9A48C", .80 + (l - .5) * .42 + (p - .5) * .34 - late * .15 + (w - .5) * .20); c = over(c, "#8F8A82", sm(.5, .8, n2(5, 3, 87, 4)) * .45) * (1 - crack * .72)[..., None]; return c, H, .84 + (p - .5) * .2 - late * .06
def m_planks():
    n = 12; row = np.floor(yy * n).astype(np.int32); f = yy * n - row; r = np.random.default_rng(71); late, p, l, w = wood(5, 2, 72, 30, 8); sh = (r.random(n) * N).astype(int); roll = lambda a: np.stack([np.roll(a[j], sh[row[j, 0]]) for j in range(N)]); late, l, w = roll(late), roll(l), roll(w)
    tone, cup, lift = r.random(n).astype(f32)[row], r.random(n).astype(f32)[row] - .5, r.random(n).astype(f32)[row]; e = np.minimum(f, 1 - f) / n + (n2(8, 60, 73, 3) - .5) * .0022; joint = np.ones((N, N), f32); half = np.zeros((N, N), bool); js = r.random(n)
    for k in range(n): m = row == k; joint = np.where(m, np.abs((xx - js[k] + .5) % 1 - .5), joint); half = np.where(m, (xx - js[k]) % 1 > .5, half)
    e = np.minimum(e, joint * 2.4); on = e > .0016; s = 1 - np.exp(-np.maximum(e - .0016, 0) / .0030); tone = np.where(half, (tone * 1.7 + .3) % 1, tone); H = np.where(on, (.0085 + lift * .0030 + cup * .004 * (f - .5) * 2 + (l - .5) * .0032 + (p - .5) * .0016 - late * .0009) * s, 0)
    c = tint("#B7A78F", .80 + (tone - .5) * .26 + (l - .5) * .34 + (p - .5) * .26 - late * .12); c = over(c, "#8E8B86", sm(.42, .75, n2(9, 4, 75, 4)) * .55)
    for k in range(n):   # a knot on most boards, two nails at each joint
        ky = (k + .3 + r.random() * .4) / n; d = np.hypot(((xx - r.random() + .5) % 1 - .5) / 1.9, yy - ky); c = over(c, "#4E3B2A", np.exp(-(d / .0065) ** 2) * .85 + .35 * np.exp(-((d - .011) / .0025) ** 2)); H -= np.exp(-(d / .006) ** 2) * .0012
        for ox in (.012, -.012):
            for oy in (.24, -.24): d = np.hypot((xx - js[k] - ox + .5) % 1 - .5, yy - (k + .5 + oy) / n); c = over(c, "#3B3532", np.exp(-(d / .0026) ** 4) * .9); H -= np.exp(-(d / .0035) ** 2) * .0016
    return np.where(on[..., None], c, col3("#2A221C")), H, np.where(on, .86 + (p - .5) * .18, .95)
def m_bark():
    """Furrowed bark; runs up the trunk along y."""
    wx = xx + (n2(6, 5, 91, 4) - .5) * .10; a = samp(1 - np.abs(n2(3, 11, 92, 4) * 2 - 1), yy, wx); b = samp(1 - np.abs(n2(10, 26, 93, 4, .55) * 2 - 1), yy, wx); h = 1 - sm(.55, .97, a * .72 + b * .28); g = fine(94); m = n2(24, 24, 95, 5, .6)
    c = tint("#8D7B68", .46 + h * .62 + (m - .5) * .34 + (g - .5) * .30); return over(c, "#8E9A72", sm(.58, .72, n2(7, 5, 96, 5)) * h * .55), h * .026 + (m - .5) * .010 + (g - .5) * .0030, .93 + (g - .5) * .1
def m_painted():
    """Paint, cast iron, cloth: almost even, with brush marks, dents and scratches."""
    b = n2(180, 9, 121, 3); m = n2(9, 9, 122, 4); g = fine(123); return tint("#F2EFEA", .93 + (b - .5) * .07 + (m - .5) * .07 + (g - .5) * .04), (b - .5) * .0011 + (m - .5) * .0022 + (g - .5) * .0005, .62 + (m - .5) * .22 + (b - .5) * .14
def m_shingle():
    """Split shingles or slates (10 rows of about 12): straight, uneven ends, tinted brown for barns or blue grey for slate."""
    nr, nc = 10, 12; r = np.random.default_rng(23); jt = lambda: r.random((nr, nc)).astype(f32); tone, tx, ty, slide, cut = jt(), jt() - .5, jt(), jt() - .5, (jt() - .5) * .34; u = xx * nc; v = yy * nr; H = np.full((N, N), -1, f32); C = np.zeros((N, N, 3), f32); g = fine(24); gr = n2(6, 260, 25, 3); m = n2(26, 26, 26, 4)
    for back in (1, 0, -1):
        row = np.floor(v).astype(np.int32) + back; R_ = row % nr; q = u + (row % 2) * .5 + R_ * .13; ci = np.floor(q).astype(np.int32); f = q - ci; a, b = cut[R_, ci % nc], cut[R_, (ci + 1) % nc]; ci = np.where(f < a, ci - 1, np.where(f > 1 + b, ci + 1, ci)); K = ci % nc; a, b = cut[R_, K], cut[R_, (ci + 1) % nc]; f = q - ci - a; wd = 1 + b - a; t = v - row + slide[R_, K] * .16; fx = f / wd * 2 - 1
        ed = np.minimum((1 - t + (m - .5) * .10 + tx[R_, K] * .10 * fx) * .5, (np.minimum(f, wd - f) - .035) * .6); on = ed > 0; h = .0120 * (t + 1) * .5 + tx[R_, K] * .0050 * fx + ty[R_, K] * .0030 * t + (gr - .5) * .0026 + (g - .5) * .0009 + (m - .5) * .0020 - .0036 * np.exp(-np.maximum(ed, 0) / .016)
        c = tint("#BDB6AE", (1 + (tone[R_, K] - .5) * .44) * (1 + (gr - .5) * .34 + (g - .5) * .20 + (m - .5) * .28 - .20 * np.exp(-np.maximum(ed, 0) / .012)) * (1 - .30 * sm(.35, -.15, t))); H = np.where(on, h, H); C = np.where(on[..., None], c, C)
    gap = H < -.5; lich = sm(.62, .72, n2(16, 16, 27, 5, .62)); C = over(np.where(gap[..., None], col3("#3F3A38"), C), "#B9BCA2", lich * .5); return C, np.where(gap, 0, H), np.maximum(.78 + (g - .5) * .16, lich * .92)
def m_metal():
    """Forged iron and weathered zinc: soft hammer marks, a few pits, blooms of oxide; rubbed edges come from the model."""
    ham = n2(22, 22, 127, 2); m = n2(7, 7, 128, 5, .58); g = fine(129); pit = sm(.80, .92, n2(120, 120, 130, 2)); c = tint("#EDEBE8", .92 + (m - .5) * .30 + (g - .5) * .07 - pit * .06); return over(c, "#C4A794", sm(.62, .80, n2(12, 12, 126, 5)) * .22), (ham - .5) * .0036 + (g - .5) * .0005 - pit * .0005, .44 + (m - .5) * .60 + pit * .12
def strokes(n, ln, wd, cols, seed, H, C, z, lean=1.0, dirs=None, light=.35):
    """Blades, stalks or needles lying across the picture, with a depth test, so that they cover each other properly."""
    r = np.random.default_rng(seed); X, Y, A_, L, Z = r.random(n) * N, r.random(n) * N, (r.random(n) * 2 * np.pi if dirs is None else dirs[0] + (r.random(n) - .5) * dirs[1]), ln * N * (.6 + .8 * r.random(n)), z[0] + (z[1] - z[0]) * np.sort(r.random(n)); curve = (r.random(n) - .5) * lean; pal = np.array([hexc(c) for c in cols])[(r.random(n) * len(cols)).astype(int)]; W = max(1, wd * N); m = int(np.ceil(W * .5)); o = np.arange(-m, m + 1)[None, :]
    for i in range(n):
        k = int(L[i]); t = np.arange(k) / k; a = A_[i] + curve[i] * t; px = X[i] + np.cumsum(np.cos(a)); py = Y[i] + np.cumsum(np.sin(a)); half = np.maximum(.7, W * .5 * np.minimum(1, (1 - t) * 2.2) * np.minimum(1, t * 5 + .4))[:, None]; nx, ny = -np.sin(a)[:, None], np.cos(a)[:, None]; xi = np.floor(px[:, None] + nx * o).astype(int) % N; yi = np.floor(py[:, None] + ny * o).astype(int) % N
        h = Z[i] * (.55 + .45 * np.sin(np.pi * np.minimum(1, t * 1.1 + .12)))[:, None] + .0016 * (1 - (o / half) ** 2); up = (np.abs(o) <= half) & (h > H[yi, xi]); H[yi[up], xi[up]] = h[up]; C[yi[up], xi[up]] = (pal[i] * (.72 + light * (h / z[1]) + .16 * (o / half) * np.sign(nx))[..., None])[up]
def m_grass():
    """Meadow from above: soil and old thatch under several layers of blades."""
    C = tint("#4A4A2A", .7 + fine(132) * .6); H = (n2(6, 6, 131, 4) - .5) * .010 + (fine(133) - .5) * .003
    strokes(5200, .030, .0030, ("#8A8350", "#6E7038", "#7C7A45"), 134, H, C, (.002, .010)); strokes(11500, .036, .0036, ("#56702F", "#4B652B", "#64803A", "#5A7534"), 135, H, C, (.006, .017)); strokes(9000, .034, .0036, ("#6E8B3E", "#7C9846", "#5F7D36", "#88A04C"), 136, H, C, (.012, .025)); C *= (.88 + .24 * n2(3, 3, 138, 3))[..., None]; return C, H, .86 + (fine(139) - .5) * .12
def pebbles(H, C, ro, cells, seed, share, size, pal, height):
    ed, i, dx, dy = voronoi(N, N, cells, cells, seed, .72); r = np.random.default_rng(seed); k = cells * cells; on = rand(r, k, i) < share; rad = size[0] + (size[1] - size[0]) * rand(r, k, i); a = rand(r, k, i) * 3.14; u, v = dx * np.cos(a) + dy * np.sin(a), -dx * np.sin(a) + dy * np.cos(a)
    d = np.hypot(u, v * 1.35) / (rad * (1 + (n2(cells * 2, cells * 2, seed + 1, 2) - .5) * .20)); dome = np.sqrt(np.clip(1 - d ** 2.4, 0, 1)); m = on & (d < 1); g = fine(seed + 2); rim = np.exp(-(np.maximum(d, 1) - 1) * rad / .05) * on
    H = np.where(m, np.maximum(H, H * .3 + height * dome * (.6 + .6 * rand(r, k, i))), H - .10 * height * rim); C = np.where(m[..., None], pick(pal, r, i) * (.84 + .30 * dome + (g - .5) * .30)[..., None], C * (1 - .34 * rim)[..., None]); return H, C, np.where(m, .74 + (g - .5) * .15, ro)
def m_soil():
    a, g = n2(5, 5, 141, 6, .6), fine(143); clod = sm(.30, .72, n2(22, 22, 144, 5, .6)); H = a * .020 + clod * .016 + ridged(16, 16, 142) * .006 + (g - .5) * .005; C = tint("#6B4C34", .55 + clod * .42 + (g - .5) * .45 + (a - .5) * .4)
    H, C, ro = pebbles(H, C, np.full((N, N), .95, f32), 26, 145, .12, (.16, .30), ("#8D8272", "#A39782", "#776D60"), .010); strokes(330, .045, .0026, ("#A08A56", "#8C7747", "#B49C64"), 146, H, C, (.022, .034)); return C, H, ro
def m_gravel():
    a, g = n2(4, 4, 151, 5), fine(152); H = a * .012 + (g - .5) * .004; C = tint("#A98F68", .80 + (a - .5) * .42 + (g - .5) * .42); H, C, ro = pebbles(H, C, np.full((N, N), .94, f32), 84, 153, .60, (.24, .42), ("#B8A78A", "#9A8A70", "#C7B99C", "#877B68", "#AF9B78"), .0042)
    H, C, ro = pebbles(H, C, ro, 34, 154, .20, (.18, .36), ("#A79C88", "#C2B7A0", "#8A8174", "#B3A182"), .0085); return C, H, ro
def m_rock():
    wx, wy = xx + (n2(4, 4, 161, 5) - .5) * .22, yy + (n2(4, 4, 162, 5) - .5) * .22; a = samp(ridged(5, 4, 163, 6), wy, wx); b = samp(n2(14, 5, 164, 5, .6), wy, wx); g = fine(165); m = n2(20, 20, 166, 5, .6); cr = np.exp(-((samp(n2(5, 5, 167, 5), wy, wx) - .5) / .011) ** 2)
    C = tint("#8E887E", .62 + a * .32 + (b - .5) * .34 + (m - .5) * .30 + (g - .5) * .26 - cr * .28); C = over(C, "#A8A78F", sm(.62, .74, n2(11, 11, 168, 5, .62)) * .6); return moss_in(C, a * .034 + b * .018 + (m - .5) * .014 + (g - .5) * .003 - cr * .012, .88 + (g - .5) * .14, a < .52, 169, .60)
def m_straw():
    C = tint("#7A602F", .7 + fine(171) * .5); H = n2(8, 8, 172, 4) * .010; strokes(5200, .10, .0040, ("#C9A557", "#B48F45", "#DCBD74", "#A5823E"), 173, H, C, (.004, .020), .25, (np.pi / 2, .75)); strokes(2600, .11, .0040, ("#DDBF78", "#CDAA5E", "#E6CD90"), 174, H, C, (.014, .028), .25, (np.pi / 2, .6)); return C, H, .80 + (fine(175) - .5) * .1

CC0 = os.environ.get("TOWN_CC0", os.path.join(HERE, "cc0"))
PH = os.path.normpath(os.path.join(HERE, "..", "src", "ph"))
def photo(name):
    """A public-domain photo set for this surface, or None: cc0/<name>/ with *color|diff|albedo*, *nor_gl|normalgl*, *arm* or *rough* and *ao*
    (optional crop.txt: "x y size quarter-turns"), else the set named in textures_layout.PHOTOS."""
    d = os.path.join(CC0, name); crop, gain, own, deep, pre = (0, 0, 1, 0), 1, 1, 1, ""
    if os.path.isdir(d): t = os.path.join(d, "crop.txt"); crop = open(t).read().split() if os.path.exists(t) else crop
    elif name in PHOTOS and os.path.isdir(PH): d = PH; pre, x, y, s, q, gain, own, deep = PHOTOS[name]; gain = np.array(gain, f32); crop = (x, y, s, q)
    else: return None
    fs = sorted(f for f in os.listdir(d) if f.lower().endswith((".jpg", ".png", ".webp", ".exr")) and f.startswith(pre)); find = lambda *w: next((os.path.join(d, f) for q in w for f in fs if q in f.lower()[len(pre):]), None); col = find("color", "diff", "albedo")
    if not col: return None
    def get(f):
        a = load(f)[..., :3].astype(f32); n = min(a.shape[:2]); x, y, s = (float(q) for q in crop[:3]); a = np.rot90(a[int(y * n):int((y + s) * n), int(x * n):int((x + s) * n)], int(crop[3]) if len(crop) > 3 else 0)
        if a.shape[0] >= 2048: a = down2(a[:a.shape[0] // 2 * 2, :a.shape[1] // 2 * 2])
        i = np.clip(((np.arange(1024) + .5) / 1024 * a.shape[0]).astype(int), 0, a.shape[0] - 1); return a[np.ix_(i, i)]
    C = get(col); one = np.ones((1024, 1024), f32); f = find("nor_gl", "normalgl"); nn = get(f) if f else None; f = find("_arm"); arm = get(f) if f else None; f, g = find("rough"), find("_ao"); rough = arm[..., 1] if arm is not None else get(f)[..., 0] if f else one * .85; ao = arm[..., 0] if arm is not None else get(g)[..., 0] if g else one
    if nn is None: h = blur(C.mean(-1).astype(np.float64), 1, True); gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 30, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 30; l = np.sqrt(gx * gx + gy * gy + 1); nx, ny = -gx / l * .5 + .5, gy / l * .5 + .5
    else: x, y = nn[..., 0] * 2 - 1, nn[..., 1] * 2 - 1; x, y = ((x, y), (-y, x), (-x, -y), (y, -x))[int(crop[3]) % 4 if len(crop) > 3 else 0]; x, y = x * deep, y * deep; l = np.maximum(1, np.sqrt(x * x + y * y) / .95); x, y = x / l, y / l; nx, ny = x * .5 + .5, y * .5 + .5
    g = C @ np.array([.3, .59, .11], f32); big = blur(g.astype(np.float64), 110, True)[..., None].astype(f32); even = 1 + .65 * (g.mean() / np.maximum(big, .02) - 1)    # large spots would show the repeat
    if LAYERS[name].get("tint"): C = (C / np.maximum(.02, C.mean((0, 1)))) * .35 + (g / g.mean())[..., None] * .65; C = np.clip(C * .74 * even, 0, 1)    # pale and even: the model gives the colour
    else: C = np.clip((g[..., None] + (C - g[..., None]) * own) * even * gain, 0, 1)
    return C, nx, ny, rough, ao
def small(a, n):
    while a.shape[0] > n: a = down2(a)
    return a
def grey4(planes, n): q = [np.clip(small(p, n), 0, 1) for p in planes]; return np.block([[q[0], q[1]], [q[2], q[3]]])
def computed(name):
    L = LAYERS[name]; size = L["size"]; C, H, ro = globals()["m_" + name](); px = size / N; Hs = blur(H.astype(np.float64), 1, True).astype(f32); gx = (np.roll(Hs, -1, 1) - np.roll(Hs, 1, 1)) / (2 * px); gy = (np.roll(Hs, -1, 0) - np.roll(Hs, 1, 0)) / (2 * px); l = np.sqrt(gx * gx + gy * gy + 1); nx, ny = -gx / l * .5 + .5, gy / l * .5 + .5; ao = ao_of(H, size); ao = np.repeat(np.repeat(ao, 2, 0), 2, 1)
    return np.clip(C, 0, 1) * (.58 + .42 * ao ** 1.2)[..., None], nx, ny, np.clip(ro, .2, 1), ao    # part of the crack shade sits in the colour: it must also show in the sun
PAINTED, TRY = "--painted" in sys.argv, "--try" in sys.argv    # --painted: without the photos; --try: writes to work/try/ and changes nothing else
TO = os.path.join(WORK, "try") if TRY else OUT; os.makedirs(TO, exist_ok=True)
def run(names):
    if not PAINTED and any(n in PHOTOS for n in names) and not os.path.isdir(PH): sys.exit("the photo sets (../src/ph) are not here")
    for name in names:
        if LAYERS[name].get("drawn"): continue
        t0 = time.time(); got = None if PAINTED else photo(name); C, *planes = got or computed(name); save(os.path.join(TO, f"town-m-{name}.webp"), small(C, 512 if LAYERS[name].get("half") else 1024), quality=LAYERS[name].get("mq", (66 if LAYERS[name].get("half") else 48) if name in SOFT else 60 + 8 * LAYERS[name].get("half", 0))); save(os.path.join(TO, f"town-r-{name}.webp"), np.repeat(grey4(planes, LAYERS[name].get("hi", 512))[..., None], 3, -1), quality=LAYERS[name].get("q", 42 if name in SOFT else 54))
        print(f"ready: {name}, {'photo' if got else 'computed'}, mean colour {hexc_(C.mean((0, 1)))}, {time.time() - t0:.1f} s", flush=True); del C, planes, got; gc.collect()
    if not TRY: sheets()
def sheets():
    """The small sheets for the first second (every surface at 128 x 128) and surfaces.json (mean colours), from the finished pictures."""
    have = lambda n: os.path.exists(os.path.join(OUT, f"town-m-{n}.webp")) and os.path.exists(os.path.join(OUT, f"town-r-{n}.webp")); want = [n for n, L in LAYERS.items() if not L.get("drawn")]
    if not all(have(n) for n in want): return print("small sheets not made (some surfaces are not here): run  materials.py sheets  where all are")
    low = np.zeros((1024, 1024, 7)); mean = {}
    for name in want:
        i = LAYERS[name]["i"]; m = load(os.path.join(OUT, f"town-m-{name}.webp"))[..., :3]; r = load(os.path.join(OUT, f"town-r-{name}.webp"))[..., 0]; h = r.shape[0] // 2; low[i // 8 * 128:i // 8 * 128 + 128, i % 8 * 128:i % 8 * 128 + 128] = np.concatenate([small(m, 128), np.stack([small(p, 128) for p in (r[:h, :h], r[:h, h:], r[h:, :h], r[h:, h:])], -1)], -1); mean[name] = [round(float(v), 4) for v in (small(m, 256) ** 2.2).mean((0, 1))]
    json.dump(mean, open(os.path.join(HERE, "surfaces.json"), "w"), indent=0, sort_keys=True); low = low[:128 * math.ceil(len(LAYERS) / 8)]; save(os.path.join(OUT, "town-m-low.webp"), low[..., :3], quality=78); save(os.path.join(OUT, "town-r-low.webp"), np.repeat(np.concatenate([low[..., 3 + j] for j in range(4)], 0)[..., None], 3, -1), quality=82); print("small sheets and mean colours of", len(want), "surfaces")
hexc_ = lambda c: "#%02X%02X%02X" % tuple(int(max(0, min(1, v)) * 255) for v in c)
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if a == ["sheets"]: sheets()
    else: run([n for n in a if n in LAYERS] or list(LAYERS))
