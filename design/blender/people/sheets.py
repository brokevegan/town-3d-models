# Town people: the pictures all people share, painted by script as height maps (any map can be replaced by a photo or a
# bake of the same size later; only this file knows where a picture comes from).
#   micro   16 tiling close-ups (core.MICRO): weave, knit, leather grain, pores …      256 px each
#   folds    8 sheets of creased cloth (core.SHEETS), laid out in cloth coordinates    512 px each
#   hair     strands for the hair cards (hair.py uses STRIPS)                          1024 x 1024
# Every channel is stored as its own grey tile, because grey keeps full sharpness in a webp: slope across, slope up, shade.
#   python design/blender/run.py design/blender/people/sheets.py micro|folds|hair     -> out/people-<name>.webp  (and out/view-<name>.png to look at)
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from core import *
rng = np.random.default_rng(7); pi2 = 2 * math.pi
def blur(a, s, wrap_=True):
    """Gaussian blur (s in pixels)."""
    if s <= 0: return a
    k = np.fft.fftfreq(a.shape[0])[:, None] ** 2 + np.fft.rfftfreq(a.shape[1])[None] ** 2
    if not wrap_: n = int(s * 3) + 1; b = np.pad(a, n, mode="edge"); return blur(b, s)[n:-n, n:-n]
    return np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * (math.pi * s) ** 2 * k), a.shape)
def noise(n, s, sx=None, seed=0):
    """Tiling soft noise, s = size of its blobs in pixels (sx: another size across), scaled to about -1..1."""
    r = np.random.default_rng(seed).standard_normal((n, n)); k = (np.fft.fftfreq(n)[:, None] * s) ** 2 + (np.fft.rfftfreq(n)[None] * (sx or s)) ** 2; a = np.fft.irfft2(np.fft.rfft2(r) * np.exp(-6 * k), (n, n)); return a / (a.std() * 2.5)
def cells(n, k, seed=0, jitter=.8):
    """Tiling cells: distance to the nearest and second nearest of k x k points."""
    r = np.random.default_rng(seed); Y, X = np.mgrid[0:n, 0:n] / n * k; d1, d2 = np.full((n, n), 9.), np.full((n, n), 9.); O = r.random((k, k, 2)) * jitter + (1 - jitter) / 2; iy, ix = Y.astype(int), X.astype(int)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1): j, i = iy + a, ix + b; o = O[j % k, i % k]; d = np.hypot(Y - j - o[..., 0], X - i - o[..., 1]); d2 = np.where(d < d1, d1, np.minimum(d2, d)); d1 = np.minimum(d1, d)
    return d1, d2
def micro():
    n = 256; Y, X = (np.mgrid[0:n, 0:n] + .5) / n; S = lambda k, v: np.abs(np.sin(math.pi * k * v)); L = {}
    def weave(k, over=1, soft=.5, tw=0): # threads: k across; twill when tw
        i, j = np.floor(X * k), np.floor(Y * k); a, b = S(k, X), S(k, Y); up = ((i + j) % 2 == 0) if not tw else ((i + j) % 3 != 0); h = np.where(up, a ** .6 * (.55 + .45 * b), b ** .6 * (.42 + .38 * a)); return h
    yarn = noise(n, 5, 2, 1) * .5 + noise(n, 2, 6, 2) * .5
    L["plain"] = (noise(n, 18, seed=3) * .03, 1 + 0 * X, .0); d1, d2 = cells(n, 30, 4); e = np.clip((d2 - d1) * 2.4, 0, 1); L["skin"] = (blur(e, .8) * .55 - .6 * np.exp(-(d1 / .16) ** 2) + noise(n, 14, seed=5) * .25, .93 + .09 * blur(e, 1), .30)
    h = weave(36); L["cotton"] = (blur(h, .7) + .18 * yarn, .88 + .16 * blur(h, .7) + .03 * yarn, .55); h = weave(30, tw=1); fl = noise(n, 3, 5, 9) * .5 + .5; dg = np.sin(pi2 * 22 * (X + Y)) * .30; L["denim"] = (blur(h, .7) * .7 + dg + .22 * yarn, .72 + .24 * blur(h, .6) + .3 * dg + .16 * (fl - .5) + .05 * noise(n, 40, seed=8), .8)
    L["twill"] = (blur(weave(34, tw=1), .7) * .5 + dg + .12 * yarn, .86 + .18 * blur(weave(34, tw=1), .7), .6)
    def knit(k, v): # columns of little V-shaped stitches
        u = X * k; f = (u % 1) - .5; y = Y * v + np.abs(f) * 1.1; a = np.clip(1 - np.abs((y % 1) - .5) * 2.05, 0, 1) ** .55; return a * np.clip(1 - (np.abs(np.abs(f) - .25) / .27) ** 2, 0, 1) ** .5
    h = knit(12, 16); L["knit"] = (blur(h, 1.0) + .10 * yarn, .66 + .44 * blur(h, 1.2), 1.1); h = knit(16, 22) * .5 + .8 * np.clip(np.sin(pi2 * 8 * X) * 1.4, -1, 1) * .5; L["rib"] = (blur(h, 1.1), .72 + .36 * (blur(h, 2) - h.min()) / (h.max() - h.min()), 1.3)
    f = noise(n, 9, 9, 11) + noise(n, 4, 4, 12) * .7 + noise(n, 2, 7, 13) * .5; L["wool"] = (blur(f, .8) * .7, .90 + .10 * blur(f, 2), .6); d1, d2 = cells(n, 24, 14, .95); e = np.clip((d2 - d1) * 2.6, 0, 1) ** .6; b1, b2 = cells(n, 7, 15, .95); L["leather"] = (blur(e, .9) + .5 * noise(n, 30, seed=16) - .25 * np.exp(-((b2 - b1) / .05) ** 2), .80 + .22 * blur(e, 1.2) + .05 * noise(n, 60, seed=17), .75)
    L["suede"] = (noise(n, 3, seed=18) * .5 + noise(n, 10, seed=19) * .4, .92 + .10 * noise(n, 12, seed=20), .4); h = weave(18); L["canvas"] = (blur(h, .9) + .2 * yarn, .78 + .28 * blur(h, .9) + .05 * yarn, 1.0)
    def straw(k): i, j = np.floor(X * k / 2), np.floor(Y * k / 2); up = (i + j) % 2 == 0; a, b = S(k, X) ** .5, S(k, Y) ** .5; e = np.where(up, S(k / 2, Y) ** .3, S(k / 2, X) ** .3); return np.where(up, a, b) * e
    h = straw(16); L["straw"] = (blur(h, .9), .62 + .42 * blur(h, .8) + .06 * noise(n, 20, 4, 21), 1.2); u, v = X + Y, X - Y; h = (S(3, u) * S(3, v)) ** .45; L["quilt"] = (h * 3.2 + .12 * weave(48), .74 + .28 * h, 1.4)
    g = noise(n, 40, 5, 22) + .5 * noise(n, 60, 2.4, 23); L["wood"] = (g * .5, .86 + .13 * g, .7); f = noise(n, 7, seed=24); L["fleece"] = (np.abs(f) * -1.2 + .3 * noise(n, 3, seed=25), .92 - .13 * np.abs(f), .9); h = S(11, X) ** .6; L["corduroy"] = (h + .10 * noise(n, 6, 2, 26), .66 + .40 * h, 1.3)
    return [L[k] for k in MICRO]
# Cloth photographed from life (CC0, see src/SOURCES.md): which one stands for which surface, how strong its relief is
PHOTO = {"cotton": ("cotton_jersey", 1.5), "denim": ("denim_fabric", 1.7), "wool": ("poly_wool_herringbone", 1.4), "fleece": ("knitted_fleece", 1.4), "corduroy": ("ribbed_corduroy", 1.3), "canvas": ("rough_linen", 1.5), "leather": ("brown_leather", 1.3)}
def photo(name, k, n=256):
    """-> slope across, slope up, shade (threads, dirt and hollows without the photo's own colour), n x n, tiling"""
    import bpy
    def load(kind):
        d = os.path.join(HERE, "..", "src", "ph"); f = next(os.path.join(d, x) for x in sorted(os.listdir(d)) if x.startswith(name + "_" + kind)); im = bpy.data.images.load(os.path.abspath(f)); im.colorspace_settings.name = "Non-Color"; w, h = im.size; px = np.empty(w * h * 4, "f4"); im.pixels.foreach_get(px); bpy.data.images.remove(im); a = px.reshape(h, w, 4)[::-1, :, :3]; q = w // n; return a[:n * q, :n * q].reshape(n, q, n, q, 3).mean(axis=(1, 3))
    no, ar = load("nor_gl") * 2 - 1, load("arm"); co = load("diff" if name != "brown_leather" else "albedo").mean(axis=2); co = co / np.maximum(blur(co, 40), .02); nx, ny = (no[..., 0] - no[..., 0].mean()) * k, (no[..., 1] - no[..., 1].mean()) * k; ao = ar[..., 0] / max(ar[..., 0].mean(), .05); return np.clip(nx, -.9, .9), np.clip(ny, -.9, .9), np.clip(.97 * co ** .9 * ao ** .6, 0, 1.25) / 1.25
def slopes(h, k, wrap_=True):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2 if wrap_ else np.gradient(h, axis=1); gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2 if wrap_ else np.gradient(h, axis=0); nx, ny = -gx * k, gy * k; l = np.sqrt(nx * nx + ny * ny + 1); return nx / l, ny / l     # y runs down in the picture, up on the cloth

# ---------- creases ----------
class Cloth:
    """A sheet of cloth in body units. Folds are drawn as strokes: a ridge with a soft and a steep side and a valley next to it."""
    def __init__(s, name, n=512, seed=1):
        s.box = SHEET_BOX[name]; u0, u1, v0, v1 = s.box; s.n = n; Y, X = (np.mgrid[0:n, 0:n] + .5) / n; s.U, s.V = u0 + (u1 - u0) * X, v1 - (v1 - v0) * Y; s.h = np.zeros((n, n)); s.r = np.random.default_rng(seed); s.wu = (noise(n, 90, seed=seed + 50) * .05, noise(n, 90, seed=seed + 51) * .05)
    def fold(s, P, w, h, wrap_=None, lean=.35):
        """P: points (u, v) of the crease; w: width; h: height; wrap_: the sheet repeats after this distance across (once round the body)."""
        P = np.array([q[:2] for q in spline([(u, v, 0) for u, v in P], 4 * len(P))]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; m = 3 * w + .06
        for o in ((0,) if not wrap_ else (-wrap_, 0, wrap_)): # only the piece of the sheet round the stroke is touched
            u, v = s.U[0], s.V[:, 0]; ci = np.where((u > P[:, 0].min() + o - m) & (u < P[:, 0].max() + o + m))[0]; ri = np.where((v > P[:, 1].min() - m) & (v < P[:, 1].max() + m))[0]
            if not len(ci) or not len(ri): continue
            q = np.ix_(ri, ci); U, V = s.U[q] + s.wu[0][q] - o, s.V[q] + s.wu[1][q]; best = np.full(U.shape, 9.); side = np.zeros(U.shape); at = np.zeros(U.shape)
            for i in range(len(P) - 1):
                a, d = P[i], P[i + 1] - P[i]; l2 = d @ d; t = np.clip(((U - a[0]) * d[0] + (V - a[1]) * d[1]) / l2, 0, 1); x, y = U - a[0] - t * d[0], V - a[1] - t * d[1]; e = np.hypot(x, y); k = e < best; best = np.where(k, e, best); side = np.where(k, np.sign(x * d[1] - y * d[0]), side); at = np.where(k, (L[i] + t * (L[i + 1] - L[i])) / L[-1], at)
            x = best * side / w; x = x * (1 + lean * np.sign(x)); s.h[q] += h * np.sin(math.pi * at) ** .8 * (np.exp(-x * x) - .55 * np.exp(-((x - 1.25) / .75) ** 2))
        return s
    def fan(s, c, a0, a1, n, r0, r1, w, h, wrap_=None):
        """Creases spreading from a point (an armpit, a crotch, an elbow); angles in degrees, 0 = to the right, 90 = up."""
        for i in range(n):
            a = math.radians(lerp(a0, a1, (i + s.r.uniform(.15, .85)) / n)); l = s.r.uniform(.6, 1) * r1; b = a + s.r.uniform(-.25, .25); P = [(c[0] + math.cos(lerp(a, b, t)) * lerp(r0, l, t), c[1] + math.sin(lerp(a, b, t)) * lerp(r0, l, t)) for t in (0, .33, .66, 1)]; s.fold(P, w * s.r.uniform(.7, 1.3), h * s.r.uniform(.5, 1.1), wrap_)
        return s
    def bunch(s, v0, v1, n, w, h, span, tilt=.12, wrap_=None):
        """Cloth pushed together along its length: wavy creases across (at an elbow, behind a knee, above a shoe, at the waist)."""
        u0, u1 = s.box[0], s.box[1]
        for i in range(n):
            v = s.r.uniform(v0, v1); c = s.r.uniform(u0, u1); l = span * s.r.uniform(.5, 1.1); t = s.r.uniform(-tilt, tilt); P = [(c + (k - .5) * l, v + (k - .5) * t * l * 3 + s.r.uniform(-.03, .03)) for k in np.linspace(0, 1, 5)]; s.fold(P, w * s.r.uniform(.7, 1.3), h * s.r.uniform(.5, 1.1), wrap_)
        return s
    def drop(s, v0, v1, n, w, h, wrap_=None, drift=.08):
        """Folds that fall straight down (skirts, loose hems)."""
        for i in range(n): u = lerp(s.box[0], s.box[1], (i + s.r.uniform(0, 1)) / n); s.fold([(u + s.r.uniform(-drift, drift) * k, lerp(v0, v1 * s.r.uniform(.95, 1.05), k)) for k in np.linspace(0, 1, 5)], w * s.r.uniform(.7, 1.3), h * s.r.uniform(.5, 1.1), wrap_)
        return s
    def rough(s, size, h): px = s.n / (s.box[1] - s.box[0]); s.h += h * noise(s.n, size * px * (1 if s.box[1] - s.box[0] > 0 else 1), seed=int(s.r.integers(1e6))); return s
def folds():
    R = pi2 * .45; A, B = pi2 * .15, pi2 * .22; out = {}
    def trunk(name, seed, k=1, w=1): # armpits are at u = ±.71 (a quarter round), the front middle at 0
        c = Cloth(name, seed=seed); q = R / 4
        for s_ in (1, -1):
            c.fan((q * s_, 4.30), 200 if s_ > 0 else -20, 262 if s_ > 0 else -82, 5, .06, .85, .050 * w, .030 * k); c.fan((q * s_, 4.30), -20 if s_ > 0 else 200, -80 if s_ > 0 else 260, 4, .06, .75, .050 * w, .026 * k); c.fan((q * s_ * .8, 4.62), 185 if s_ > 0 else -5, 225 if s_ > 0 else -45, 3, .05, .5, .045 * w, .016 * k)
        c.bunch(3.35, 3.80, 12, .050 * w, .026 * k, .75, .16, R); c.bunch(2.95, 3.35, 6, .055 * w, .016 * k, .8, .10, R); c.drop(3.9, 3.1, 7, .075 * w, .018 * k, R, .16); return c.rough(.9, .010 * k).rough(.35, .004 * k)
    out["torso"] = trunk("torso", 3); out["jacket"] = trunk("jacket", 8, 1.05, 1.45); out["knit"] = trunk("knit", 12, .75, 1.7)
    def sleeve(name, seed, k=1, w=1): # v = 4.6 - distance along the arm; the elbow at 3.5, its inside at u = 0 … ±.47
        c = Cloth(name, seed=seed); c.bunch(3.30, 3.72, 13, .038 * w, .026 * k, .42, .25, A); c.bunch(2.55, 2.95, 9, .036 * w, .022 * k, .5, .16, A); c.bunch(4.15, 4.50, 6, .045 * w, .018 * k, .4, .5, A)
        for i in range(6): u = c.r.uniform(-.45, .45); c.fold([(u, 4.5), (u + .10, 4.1), (u + .06, 3.7)], .05 * w, .016 * k, A)
        for i in range(5): u = c.r.uniform(-.45, .45); c.fold([(u, 3.35), (u - .10, 3.0), (u - .05, 2.7)], .045 * w, .014 * k, A)
        return c.rough(.5, .006 * k)
    out["sleeve"] = sleeve("sleeve", 21); out["jsleeve"] = sleeve("jsleeve", 25, 1.1, 1.5)
    def leg(name, seed, k=1, w=1): # u = 0 is the front of the leg, the crotch at the inside (u < 0 for the left leg), knee at 1.65
        c = Cloth(name, seed=seed); c.fan((-.36, 2.92), 60, -55, 7, .03, .62, .042 * w, .026 * k, B); c.fan((-.40, 2.95), 120, 235, 5, .03, .5, .042 * w, .022 * k, B); c.bunch(1.45, 1.86, 9, .042 * w, .022 * k, .5, .16, B)
        for i in range(8): u = c.r.choice([-.69, .69]) + c.r.uniform(-.28, .28); v = c.r.uniform(1.42, 1.88); c.fold([(u - .2, v + .05), (u, v - .02), (u + .2, v + .05)], .036 * w, .028 * k, B)
        c.bunch(.32, .78, 14, .040 * w, .026 * k, .6, .12, B); c.drop(2.7, 1.9, 4, .07 * w, .012 * k, B); c.drop(1.4, .7, 5, .06 * w, .014 * k, B); return c.rough(.6, .006 * k)
    out["trousers"] = leg("trousers", 31, .9, 1.15); out["jeans"] = leg("jeans", 35, .85, .9)
    c = Cloth("skirt", seed=41); c.drop(3.35, .6, 13, .085, .055, R, .05); c.drop(3.3, 1.6, 11, .05, .022, R, .08); out["skirt"] = c.rough(1.0, .008)
    return [out[k] for k in SHEETS]

# ---------- strands ----------
STRIPS = {} # name: (u0, u1) across the picture; v = 0 root … 1 tip. Filled by hair().
KINDS = [("straight", 3), ("wavy", 2), ("curly", 2), ("coil", 1), ("wisp", 2), ("short", 2)]
def _strips():
    w = [(k if n == 1 else f"{k}{i}") for k, n in KINDS for i in range(n)]
    for i, k in enumerate(w): STRIPS[k] = (i / len(w), (i + 1) / len(w))
_strips()
def hair(n=1024):
    """Strands drawn one over the other, root at the top: brightness, slope across (roundness), opacity."""
    tone, slope, op = np.full((n, n), .45), np.zeros((n, n)), np.zeros((n, n)); r = np.random.default_rng(5); W_ = n // len(STRIPS); v = (np.arange(n) + .5) / n
    for name, (a, b) in STRIPS.items():
        kind = name.rstrip("0123456789"); x0, x1 = a * n + 3, b * n - 3; c, hw = (x0 + x1) / 2, (x1 - x0) / 2; N = {"wisp": 26, "short": 120, "coil": 90, "curly": 95}.get(kind, 105)
        K = {"straight": 4, "wavy": 4, "curly": 5, "coil": 7, "wisp": 2, "short": 5}[kind]; cl = np.linspace(-.74, .74, K) + r.uniform(-.07, .07, K); ce = r.uniform(.88, 1.0, K); cv = {"wisp": .25, "short": .50, "coil": .75, "curly": .70}.get(kind, .62)      # towards the tips the strands gather in a few wide locks
        for i in range(N):
            z = i / N; d = r.normal(0, .42) if kind != "wisp" else r.uniform(-.75, .75); d = np.clip(d, -.88, .88); wd = r.uniform(1.3, 3.0) * (1.35 - .5 * z); end = r.uniform(.72, 1.0) if kind != "short" else r.uniform(.55, .98); start = r.uniform(0, .05 + .09 * max(0, abs(d) - .35)) if kind != "wisp" else r.uniform(0, .25); j = int(np.argmin(np.abs(cl - d))); q_ = d - cl[j]; end = ce[j] * (1 - .16 * min(1, abs(q_) * K / 1.5) - r.uniform(0, .05)); t_ = np.clip((v - cv) / (1 - cv), 0, 1); d = lerp(d, cl[j] + q_ * .30, t_ * t_ * (3 - 2 * t_))
            amp, fr = {"straight": (.03, 1), "wavy": (.13, 2.2), "curly": (.24, 4.6), "coil": (.34, 11), "wisp": (.10, 1.4), "short": (.03, 1)}[kind]; ph = r.uniform(0, .9) + (i % 5) * .25; pinch = 1 - .20 * v ** 2.2
            x = c + hw * (d * pinch * (.80 + .2 * np.sin(v * 3 + d)) + amp * np.sin(pi2 * fr * v * (1 + .1 * d) + ph) * np.minimum(1, v * 5)); wd_ = wd * np.clip((end - v) * 11, 0, 1) ** .6 * (np.clip((v - start) * 9, 0, 1) if start else 1) * (W_ / 85); t = r.uniform(.30, .72) * (.75 + .25 * z) + .22 * z
            for y in range(n):
                w = wd_[y]
                if w < .25: continue
                lo, hi = max(int(x[y] - w - 1), int(a * n)), min(int(x[y] + w + 2), int(b * n)); X = np.arange(lo, hi) + .5
                if hi <= lo: continue
                q = (X - x[y]) / w; cov = np.clip((1 - np.abs(q)) * w, 0, 1); s_ = np.sqrt(np.clip(1 - q * q, 0, 1)); tone[y, lo:hi] = tone[y, lo:hi] * (1 - cov) + cov * t * (.62 + .38 * s_); slope[y, lo:hi] = slope[y, lo:hi] * (1 - cov) + cov * np.clip(q, -1, 1) * .8; op[y, lo:hi] = np.maximum(op[y, lo:hi], cov)
    return tone, slope, op

# ---------- pictures ----------
def picture(A, path, q=88, png=False):
    """A: grey (h, w) or colour (h, w, 3), 0..1, first row on top."""
    import bpy
    A = np.clip(A, 0, 1); A = np.repeat(A[..., None], 3, axis=2) if A.ndim == 2 else A; h, w = A.shape[:2]; im = bpy.data.images.new("p", w, h, alpha=False, float_buffer=False); im.colorspace_settings.name = "Non-Color"; px = np.ones((h, w, 4), "f4"); px[..., :3] = A[::-1]; im.pixels.foreach_set(px.ravel()); im.update()
    im.filepath_raw = path; im.file_format = "PNG" if png else "WEBP"; im.save(filepath=path, quality=q) if not png else im.save(); print(os.path.basename(path), w, "x", h, os.path.getsize(path) // 1024, "kB"); bpy.data.images.remove(im)
def grid(T, cols): r = [np.concatenate(T[i:i + cols] + [np.full_like(T[0], .5)] * (cols - len(T[i:i + cols])), axis=1) for i in range(0, len(T), cols)]; return np.concatenate(r, axis=0)
if __name__ == "__main__":
    what = sys.argv[sys.argv.index("--") + 1:] or ["micro", "folds", "hair"]; os.makedirs(OUT, exist_ok=True); lit = lambda nx, ny, sh: np.clip((nx * -.45 + ny * .5 + np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1)) * .74) * sh, 0, 1)
    if "micro" in what:
        T = []; [T.append((*slopes(h - h.mean(), 2.6 * k), np.clip(sh, 0, 1.25) / 1.25)) for h, sh, k in micro()]; T = [photo(*PHOTO[k]) if k in PHOTO else t for k, t in zip(MICRO, T)]; picture(grid([t for nx, ny, sh in T for t in (nx * .5 + .5, ny * .5 + .5, sh)], 12), os.path.join(OUT, "people-micro.webp"), 86); picture(grid([lit(a, b, c * 1.25) for a, b, c in T], 8), os.path.join(OUT, "view-micro.png"), png=True)
    if "folds" in what:
        T = []
        for c in folds():
            c.h = blur(c.h, 1.6, False); nx, ny = slopes(c.h, c.n / (c.box[1] - c.box[0]) * 1.0, False)[0], slopes(c.h, c.n / (c.box[3] - c.box[2]), False)[1]; px = c.n / (c.box[1] - c.box[0]); low = blur(c.h, .10 * px, False); sh = np.clip(1 + (c.h - low) * 9, .55, 1.12); T.append((nx, ny, sh))
        picture(grid([t for nx, ny, sh in T for t in (nx * .5 + .5, ny * .5 + .5, sh / 1.25)], 6), os.path.join(OUT, "people-folds.webp"), 88); picture(grid([lit(*t) for t in T], 4), os.path.join(OUT, "view-folds.png"), png=True)
    if "hair" in what: t, s, o = hair(); picture(np.concatenate([t, s * .5 + .5, o], axis=1), os.path.join(OUT, "people-strands.webp"), 86); picture(t * o + .75 * (1 - o), os.path.join(OUT, "view-hair.png"), png=True)
