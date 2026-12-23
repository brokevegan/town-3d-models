"""The ground of the town game land: eight surfaces that repeat both ways. Meadow, dry meadow, earth and the floor of the woods are painted by
numpy from height fields; gravel, cobbles, sand and rock are made from free CC0 photographs (design/blender/src/ph, see design/blender/src/SOURCES.md):
evened out, given our colours, their heights worked out from the normal map.
  python design/blender/run.py design/blender/nature/surfaces.py [layer ...] [pack]     (about 10 s a layer; no layer: all, then pack)
Each layer is painted at 1024 px and saved as work/<layer>.npy (512 px: colour 3, slope x, slope y, height, roughness, shade); "pack" puts them into
  js/town/assets/nature-c.webp   2048 x 1024  colour, 4 x 2 layers
  js/town/assets/nature-s.webp   2048 x 2048  grey: slope x (upper two rows), slope y (lower two rows)
  js/town/assets/nature-h.webp   2048 x 1536  grey: height (upper two rows of 512), then roughness and shade at 256
js/town/nature.js reads them. The order of LAYERS and the sizes there must stay the same as LAYERS in nature.js.
1 unit = 1 town cell = about 2.6 m. Colours are what the eye should see in even light; light directions are never painted."""
import sys, os, time, gc, bpy
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "town"))
from paint import np, sm, vnoise, fbm, voronoi, blur, down2, hexc, save, OUT
WORK = os.path.join(HERE, "work"); os.makedirs(WORK, exist_ok=True)
LAYERS = [("meadow", 1.3), ("dry", 1.5), ("soil", 1.2), ("path", 1.2), ("cobble", 1.08), ("sand", 1.4), ("rock", 2.6), ("forest", 1.4)]
N = 1024; f32 = np.float32
yy, xx = np.meshgrid((np.arange(N, dtype=f32) + .5) / N, (np.arange(N, dtype=f32) + .5) / N, indexing="ij")
n2 = lambda c, seed, o=4, g=.5: fbm(N, N, c, c, seed, o, g)
fine = lambda seed: n2(128, seed, 3, .65)
col = lambda c: np.asarray(hexc(c) if isinstance(c, str) else c, f32)
def tint(c, lum): return col(c)[None, None, :] * lum[..., None]
def over(C, c, m): c = col(c); return C * (1 - m[..., None]) + (c if c.ndim > 1 else c[None, None, :]) * m[..., None]
def samp(a, y, x): return a[np.floor((y % 1) * N).astype(np.int32) % N, np.floor((x % 1) * N).astype(np.int32) % N]
def ridged(c, seed, o=5):
    s = np.zeros((N, N), f32); a = 1; t = 0
    for i in range(o): s += a * (1 - np.abs(vnoise(N, N, c, c, seed + 31 * i) * 2 - 1)) ** 2; t += a; a *= .5; c *= 2
    return s / t

def blades(size, n, ln, wd, cols, seed, H, C, z, curve=1.2, light=.35, where=None, dirs=None):
    """Blades, stalks or needles lying across the picture (lengths in units), each hiding what lies lower."""
    r = np.random.default_rng(seed); k_ = N / size; X, Y = r.random(n) * N, r.random(n) * N
    if where is not None:
        keep = where[Y.astype(int) % N, X.astype(int) % N] > r.random(n); X, Y = X[keep], Y[keep]; n = len(X)
    A = r.random(n) * 6.2832 if dirs is None else dirs[0] + (r.random(n) - .5) * dirs[1]; L = ln * k_ * (.55 + .9 * r.random(n)); Z = z[0] + (z[1] - z[0]) * np.sort(r.random(n)); cv = (r.random(n) - .5) * curve
    pal = np.array([hexc(c) for c in cols])[(r.random(n) * len(cols)).astype(int)] * (.86 + .28 * r.random(n))[:, None]; W = max(1.2, wd * k_); m = int(np.ceil(W * .5)); o = np.arange(-m, m + 1)[None, :]
    for i in range(n):
        q = max(3, int(L[i])); t = np.arange(q) / q; a = A[i] + cv[i] * t; px = X[i] + np.cumsum(np.cos(a)); py = Y[i] + np.cumsum(np.sin(a)); half = np.maximum(.6, W * .5 * np.minimum(1, (1 - t) * 2.4) * np.minimum(1, t * 5 + .45))[:, None]
        sx, sy = -np.sin(a)[:, None], np.cos(a)[:, None]; xi = np.floor(px[:, None] + sx * o).astype(int) % N; yi = np.floor(py[:, None] + sy * o).astype(int) % N
        h = Z[i] * (.5 + .5 * np.sin(np.pi * np.minimum(1, t * 1.05 + .15)))[:, None] + wd * .28 * (1 - (o / half) ** 2); up = (np.abs(o) <= half) & (h > H[yi, xi])
        fold = 1 - .16 * np.exp(-(o / np.maximum(half, 1) / .3) ** 2)   # the fold along the middle
        H[yi[up], xi[up]] = np.broadcast_to(h, up.shape)[up]; C[yi[up], xi[up]] = (pal[i] * ((.62 + light * np.clip(h / z[1], 0, 1.2) + .10 * t[:, None]) * fold)[..., None])[up]

def leaves(size, n, ln, cols, seed, H, C, R, z, shape, where=None, ro=.62):
    """Leaves lying flat, a little curled. shape(u 0..1, v) -> how far inside (> 0) in shares of the length; veins are drawn in."""
    r = np.random.default_rng(seed); k_ = N / size; pal = np.array([hexc(c) for c in cols])
    for i in range(n):
        x, y, a, L = r.random() * N, r.random() * N, r.random() * 6.2832, ln * k_ * (.65 + .7 * r.random())
        if where is not None and where[int(y) % N, int(x) % N] < r.random(): continue
        m = int(np.ceil(L * .72)); gy, gx = np.mgrid[-m:m + 1, -m:m + 1].astype(f32); u = (gx * np.cos(a) + gy * np.sin(a)) / L + .5; v = (-gx * np.sin(a) + gy * np.cos(a)) / L
        d = shape(u, v); on = d > 0
        if not on.any(): continue
        vein = np.exp(-(v / .012) ** 2) + .55 * np.exp(-(((u * 7 - np.abs(v) * 6) % 1 - .5) / .13) ** 2) * (np.abs(v) > .02); curl = (r.random() - .5) * 1.2; bow = r.random() * .8
        h = z[0] + (z[1] - z[0]) * (i / n) + L / k_ * (.10 * bow * np.abs(v) * 2 + .06 * curl * (u - .5) + .012 * np.exp(-d / .02) * -1) ; xi = (gx + x).astype(int) % N; yi = (gy + y).astype(int) % N
        up = on & (h > H[yi, xi]); c = pal[int(r.random() * len(pal))] * (.78 + .44 * r.random()); shade = (.86 + .22 * np.minimum(1, d / .08) - .20 * vein + .10 * (r.random() - .5) + .30 * (samp(FINE, yi / N, xi / N) - .5))
        spots = 1 - .35 * sm(.62, .74, samp(BLOT, yi / N, xi / N)); H[yi[up], xi[up]] = h[up]; C[yi[up], xi[up]] = (c[None, None] * (shade * spots)[..., None])[up]; R[yi[up], xi[up]] = ro
oval = lambda w: (lambda u, v: np.where((u > 0) & (u < 1), w * np.sin(np.pi * np.clip(u, 0, 1) ** .85) ** .8 - np.abs(v), -1))
lobed = lambda w: (lambda u, v: np.where((u > 0) & (u < 1), w * np.sin(np.pi * np.clip(u, 0, 1) ** .7) ** .7 * (.74 + .30 * np.cos(u * 6.2832 * 3.5)) - np.abs(v), -1))

def pebbles(H, C, ro, cells, seed, share, rad_, pal, height, sink=.35, asp=1.3, where=None):
    """Small round stones bedded in the ground."""
    ed, i, dx, dy = voronoi(N, N, cells, cells, seed, .74); r = np.random.default_rng(seed); k = cells * cells; g = lambda: r.random(k).astype(f32)[i]
    on = g() < (share if where is None else share * where); rad = rad_[0] + (rad_[1] - rad_[0]) * g() ** 1.6; a = g() * 3.14; u, v = dx * np.cos(a) + dy * np.sin(a), -dx * np.sin(a) + dy * np.cos(a); q = 1 + (asp - 1) * g()
    d = np.hypot(u, v * q) / (rad * (1 + (n2(cells * 2, seed + 1, 2) - .5) * .34)); dome = np.sqrt(np.clip(1 - d ** 2.2, 0, 1)); m = on & (d < 1); f = fine(seed + 2); rim = np.exp(-(np.maximum(d, 1) - 1) * rad / .06) * on
    P = np.array([hexc(c) for c in pal], f32)[(r.random(k) * len(pal)).astype(int)][i] * (.8 + .4 * g())[..., None]; tall = height * (.6 + .7 * g())
    H2 = np.where(m, H + tall * (dome - sink), H - .10 * height * rim); C = np.where(m[..., None], P * (.76 + .30 * dome + (f - .5) * .34)[..., None], C * (1 - .38 * rim)[..., None]); return np.where(m, np.maximum(H, H2), H2), C, np.where(m, .66 + (f - .5) * .2, ro)

GRASS = [("#3F4A22", "#4A5627", "#394520", "#5A5A30"), ("#4F6A2C", "#5A7431", "#476126", "#627A38"), ("#6B873A", "#77923F", "#5F7C34", "#86994B"), ("#8CA24D", "#9BAE5C", "#7C9643")]
def m_meadow(s):
    """Meadow from above: thatch under several layers of blades, clover in patches."""
    C = tint("#46402A", .62 + fine(12) * .6); H = (n2(5, 11, 4) - .5) * .014 + (fine(13) - .5) * .004; patch = n2(4, 19, 3); R = np.full((N, N), .84, f32)
    blades(s, 7000, .060, .0050, ("#7D7547", "#6A6638", "#8B8354", "#5C5A33"), 14, H, C, (.002, .012)); blades(s, 12000, .070, .0062, GRASS[0], 15, H, C, (.006, .020)); blades(s, 11000, .075, .0066, GRASS[1], 16, H, C, (.013, .030))
    clover = sm(.54, .66, n2(5, 21, 3)); r = np.random.default_rng(22); k_ = N / s   # three round leaflets with a pale mark
    for i in range(1500):
        x, y = r.random() * N, r.random() * N
        if clover[int(y), int(x)] < r.random(): continue
        a0, q, z = r.random() * 6.28, k_ * (.011 + .008 * r.random()), .020 + .014 * i / 1500; c = hexc(("#5F7E38", "#567534", "#6E8A42")[int(r.random() * 3)]) * (.86 + .26 * r.random())
        for j in range(3):
            a = a0 + j * 2.094; m = int(q * 1.25) + 1; gy, gx = np.mgrid[-m:m + 1, -m:m + 1].astype(f32); cx, cy = x + np.cos(a) * q * .95, y + np.sin(a) * q * .95; u, v = (gx * np.cos(a) + gy * np.sin(a)) / q, (-gx * np.sin(a) + gy * np.cos(a)) / q
            d = 1 - np.hypot(u * .95, v) - .22 * np.exp(-((v / .22) ** 2)) * (u > 0) * u; h = z + .004 * d - .003 * np.exp(-(v / .14) ** 2); xi, yi = (gx + cx).astype(int) % N, (gy + cy).astype(int) % N; up = (d > 0) & (h > H[yi, xi]); mark = np.exp(-((np.hypot(u + 1, v) - 1.15) / .16) ** 2)
            H[yi[up], xi[up]] = h[up]; C[yi[up], xi[up]] = (c * (.78 + .34 * np.minimum(1, d * 2.5) + .26 * mark - .14 * np.exp(-(v / .09) ** 2))[..., None])[up]; R[yi[up], xi[up]] = .7
    blades(s, 7000, .080, .0068, GRASS[2], 17, H, C, (.022, .040)); blades(s, 2600, .085, .0064, GRASS[3], 18, H, C, (.030, .046), where=patch * 1.3); blades(s, 420, .09, .0042, ("#B3A365", "#A8975A", "#C2B47A"), 20, H, C, (.028, .046))
    C *= (.86 + .28 * n2(3, 23, 4))[..., None]; return C, H, R
def m_dry(s):
    """Dry, thin grass: straw and moss over sandy earth."""
    f = fine(32); C = tint("#7B6A46", .68 + f * .55); H = (n2(6, 31, 5) - .5) * .020 + (f - .5) * .005; R = np.full((N, N), .9, f32); H, C, R = pebbles(H, C, R, 40, 33, .22, (.12, .32), ("#A39680", "#8C8170", "#B7A98E"), .010)
    gap = n2(11, 34, 4); w = .30 + .70 * sm(.32, .54, gap); blades(s, 9000, .070, .0050, ("#8E7F4C", "#7F7444", "#9C8C58", "#6E6A3C"), 35, H, C, (.004, .018), where=.35 + w); blades(s, 9000, .085, .0054, ("#B09E62", "#A39156", "#C0AE72", "#968A50"), 36, H, C, (.012, .030), where=w)
    blades(s, 6500, .075, .0060, ("#7D8544", "#6E7A3C", "#8B9250", "#5F6E35"), 37, H, C, (.014, .034), where=w * sm(.3, .6, n2(4, 38, 4))); blades(s, 2600, .10, .0050, ("#CDBB80", "#D9C98F", "#BBA869"), 39, H, C, (.026, .042), where=w); C *= (.84 + .32 * n2(3, 40, 4))[..., None]; return C, H, R
def m_soil(s):
    """Dark, crumbly earth with roots and little stones."""
    a, f = n2(5, 51, 6, .6), fine(53); H = (a - .5) * .040; C = tint("#5A4230", .70 + (a - .5) * .5)
    for cells, share, h, sd in ((18, .55, .030, 54), (38, .62, .017, 55), (80, .70, .008, 56)):
        ed, i, dx, dy = voronoi(N, N, cells, cells, sd, .85); r = np.random.default_rng(sd); on = r.random(cells * cells).astype(f32)[i] < share; q = r.random(cells * cells).astype(f32)[i]; d = np.hypot(dx, dy) / (.36 + .28 * q) * (1 + (n2(cells * 3, sd + 9, 2) - .5) * .8); dome = np.sqrt(np.clip(1 - d * d, 0, 1)) * on; H += dome * h * (.5 + .7 * q); C *= (1 + dome * .22 - .12 * on * np.exp(-((d - 1) / .2) ** 2) + (q - .5) * .12 * (dome > 0))[..., None]
    H += (f - .5) * .008; C *= (.82 + f * .36)[..., None]; H, C, R = pebbles(H, C, np.full((N, N), .93, f32), 24, 57, .16, (.10, .27), ("#8D8272", "#A39782", "#776D60"), .022); blades(s, 260, .11, .0042, ("#8D7650", "#A28A5E", "#6B563A"), 58, H, C, (.030, .050), curve=2.4); blades(s, 500, .05, .0050, GRASS[1], 59, H, C, (.026, .046), where=sm(.6, .75, n2(4, 60, 3))); return C, H, R
PH = os.path.join(HERE, "..", "src", "ph")
def photo(name, colour="diff"):
    """Colour, slope x, slope y (down), roughness, shade of one of the free photographs, 1024 x 1024."""
    def load(kind):
        im = bpy.data.images.load(os.path.join(PH, "%s_%s_1k.jpg" % (name, kind))); im.colorspace_settings.name = "Non-Color"; w, h = im.size; a = np.empty(w * h * 4, f32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)[::-1, :, :3].copy()
    C, n, arm = load(colour), load("nor_gl") * 2 - 1, load("arm"); z = np.maximum(n[..., 2], .25); return C, -n[..., 0] / z, n[..., 1] / z, arm[..., 1], arm[..., 0]
def heights(gx, gy):
    """The height field whose slopes (per point) are nearest to these; it repeats both ways."""
    k = np.fft.fftfreq(N) * 6.2831853; kx, ky = np.meshgrid(k, k); q = kx * kx + ky * ky; q[0, 0] = 1; F = (-1j * kx * np.fft.fft2(gx) - 1j * ky * np.fft.fft2(gy)) / q; F[0, 0] = 0; return np.real(np.fft.ifft2(F)).astype(f32)
def even(a, r, k):
    """Takes out large light and dark patches, which would show where the picture repeats."""
    b = blur(a.astype(np.float64), r, True).astype(f32); return a - (b - b.mean()) * k
def tone(C, to, colour=1.0, flat=.7, r=110, contrast=1.0):
    """Gives a photograph our mean colour (to); colour: how much of its own differences of colour stay; flat: how much of its large patches goes."""
    L = np.maximum(C @ np.array([.30, .59, .11], f32), .01); hue = C / L[..., None]; hue = 1 + (hue / hue.mean((0, 1)) - 1) * colour; L = np.exp(even(np.log(L), r, flat)); L = L / L.mean(); L = np.maximum(1 + (L - 1) * contrast, .05); t = col(to); return np.clip(hue * t * L[..., None], 0, 1)
def without(C, others, bad, shift):
    """Puts a piece from elsewhere in the same picture wherever `bad` (0 … 1) is high."""
    m = np.clip(blur(bad.astype(np.float64), 7, True) * 2.6, 0, 1).astype(f32); return [a * (1 - (m[..., None] if a.ndim > 2 else m)) + np.roll(a, shift, (0, 1)) * (m[..., None] if a.ndim > 2 else m) for a in [C] + others]
green = lambda C, a=.01, b=.05: sm(a, b, C[..., 1] - np.maximum(C[..., 0], C[..., 2]))
RAW = {}   # surfaces that bring their own slopes, roughness and shade
def finish_photo(name, C, gx, gy, R, A, size, deep):
    """deep: how many times steeper than in the photograph's own relief."""
    h = heights(gx, gy) * (size / N); RAW[name] = (gx * deep, gy * deep, A); return C, h * deep, R
def m_path(s):
    """Grit and small stones, trodden: the way out, the banks of the stream, the paths in the forest."""
    C, gx, gy, R, A = photo("grass_path_2"); bad = green(C, .0, .03); C, gx, gy, R, A = without(C, [gx, gy, R, A], bad, (331, 407)); C, gx, gy, R, A = without(C, [gx, gy, R, A], green(C, .0, .03), (-213, 512)); return finish_photo("path", tone(C, "#96876C", .9, .85, 60, 1.05), gx, gy, R, A, s, 1.5)
def m_cobble(s):
    """Village paving: field stones in uneven rows. The moss of the photograph is taken out: nature.js puts moss where its large noise wants it."""
    C, gx, gy, R, A = photo("cobblestone_floor_04"); L = C @ np.array([.30, .59, .11], f32); g = green(C, -.005, .03); g = np.clip(blur(g.astype(np.float64), 2, True) * 1.4, 0, 1).astype(f32)[..., None]; C = C * (1 - g) + (col("#6E5E48") / .37 * np.minimum(L, .34)[..., None]) * g
    return finish_photo("cobble", tone(C, "#837C72", .55, .75, 90, 1.0), gx, gy, R, A, s, 1.25)
def m_sand(s):
    """The shore: pale sand with grit."""
    C, gx, gy, R, A = photo("coast_sand_01"); L = C @ np.array([.30, .59, .11], f32); bad = np.maximum(green(C, .0, .03), sm(.72, .5, L / blur(L.astype(np.float64), 40, True).astype(f32))); C, gx, gy, R, A = without(C, [gx, gy, R, A], bad, (287, 455)); return finish_photo("sand", tone(C, "#BFA67E", .7, .9, 50, .85), gx, gy, R, A, s, 1.2)
def m_rock(s):
    """Weathered limestone, broken along slanting cracks; no closed cells, so it does not read as paving."""
    C, gx, gy, R, A = photo("rock_face_03"); g, f = n2(9, 144, 5, .6), n2(70, 146, 3); C = tone(C, "#8D877B", .42, .75, 120, 1.15); H = heights(gx, gy); moss = sm(.60, .74, g - (H - H.mean()) / (H.std() * 14)); lich = sm(.66, .74, n2(17, 145, 5, .65)); C = over(C, "#A9A891", lich * .30)
    C = C * (1 - .55 * moss[..., None]) + tint("#5E6B3A", .55 + f * .8) * (.55 * moss)[..., None]; return finish_photo("rock", C, gx, gy, np.clip(R, .55, 1), A, s, 1.6)
def m_forest(s):
    """Under the trees: humus, needles, fallen leaves of beech, oak and birch, twigs, cushions of moss."""
    global FINE, BLOT
    FINE, BLOT = fine(151), n2(30, 152, 4, .6); a = n2(5, 153, 5, .6); H = (a - .5) * .034 + (FINE - .5) * .008; C = tint("#43321F", .60 + (a - .5) * .5 + FINE * .5); R = np.full((N, N), .93, f32); mo = sm(.55, .70, n2(10, 154, 4, .6)) * .85; fz = n2(120, 155, 3, .7); H += mo * (.016 + fz * .020); C = C * (1 - mo[..., None]) + tint("#5C7030", .42 + fz * .95) * mo[..., None]
    lit = 1 - mo * .75; blades(s, 9000, .042, .0036, ("#7A5530", "#8F6638", "#5F4226", "#A27A48"), 156, H, C, (.004, .020), curve=.5, where=lit)
    leaves(s, 330, .058, ("#8A5E30", "#A0713A", "#6F4A28", "#B08748", "#7D5A38"), 157, H, C, R, (.010, .026), oval(.27), lit); leaves(s, 170, .072, ("#8C6334", "#75502C", "#A47C46"), 158, H, C, R, (.018, .034), lobed(.24), lit); leaves(s, 120, .038, ("#C2A04C", "#B3924A", "#9A8A46"), 159, H, C, R, (.026, .040), oval(.36), lit)
    blades(s, 4200, .045, .0036, ("#94693A", "#B08650", "#6C4B2A"), 160, H, C, (.022, .042), curve=.5, where=lit); blades(s, 70, .22, .0085, ("#6A5440", "#57432F", "#82705A"), 161, H, C, (.036, .052), curve=.5); blades(s, 900, .055, .0052, GRASS[1], 162, H, C, (.024, .046), where=mo * .9); C *= (.86 + .28 * n2(3, 163, 4))[..., None]; return C, H, R

def ao_of(H, px, reach=.05, dirs=12, steps=7):
    """How much sky a point sees: the horizon in 12 directions."""
    occ = np.zeros_like(H)
    for d in range(dirs):
        a = 6.2832 * d / dirs; hor = np.zeros_like(H)
        for q in range(1, steps + 1):
            r = reach * (q / steps) ** 1.7; dy, dx = int(round(np.sin(a) * r / px)), int(round(np.cos(a) * r / px))
            if dy or dx: hor = np.maximum(hor, (np.roll(H, (dy, dx), (0, 1)) - H) / (np.hypot(dx, dy) * px))
        occ += hor / np.sqrt(1 + hor * hor)
    return np.clip(1 - occ / dirs, 0, 1)
def paint(name, size):
    t0 = time.time(); C, H, R = globals()["m_" + name](size); H = H.astype(f32); px = size / N
    if name in RAW: gx, gy, A = RAW.pop(name)
    else: Hs = blur(H.astype(np.float64), 1, True).astype(f32) * .6 + H * .4; gx, gy, A = (np.roll(Hs, -1, 1) - np.roll(Hs, 1, 1)) / (2 * px), (np.roll(Hs, -1, 0) - np.roll(Hs, 1, 0)) / (2 * px), None
    l = np.sqrt(gx * gx + gy * gy + 1); H5 = down2(H); ao = ao_of(H5, px * 2) if A is None else down2(A); C = down2(np.clip(C, 0, 1)); C = C * ((.60 + .40 * ao ** 1.2) if A is None else (.80 + .20 * ao))[..., None]
    lo, hi = np.percentile(H5, (1.5, 98.5)); out = np.concatenate([C, np.stack([down2(-gx / l) * .5 + .5, down2(-gy / l) * .5 + .5, np.clip((H5 - lo) / (hi - lo), 0, 1), np.clip(down2(R.astype(f32)), .1, 1), ao], -1)], -1).astype(f32); np.save(os.path.join(WORK, name + ".npy"), out)
    mean = (C ** 2.2).mean((0, 1)) ** (1 / 2.2); print("  %s: mean #%02X%02X%02X, height %.3f, shade %.2f, %.1f s" % (name, *(int(v * 255) for v in mean), hi - lo, ao.mean(), time.time() - t0), flush=True)
def small(a): return down2(a)
def pack():
    D = [np.load(os.path.join(WORK, n + ".npy")) for n, _ in LAYERS]; grid = lambda k, f=lambda a: a: np.block([[f(D[j * 4 + i][..., k]) for i in range(4)] for j in range(2)]); g3 = lambda a: np.repeat(a[..., None], 3, -1)
    save(os.path.join(OUT, "nature-c.webp"), np.concatenate([np.concatenate([D[j * 4 + i][..., :3] for i in range(4)], 1) for j in range(2)], 0), quality=84)
    save(os.path.join(OUT, "nature-s.webp"), g3(np.concatenate([grid(3), grid(4)], 0)), quality=46)
    row = lambda k: np.concatenate([small(d[..., k]) for d in D], 1); save(os.path.join(OUT, "nature-h.webp"), g3(np.concatenate([grid(5), row(6), row(7)], 0)), quality=60)
want = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FINE = BLOT = None
for n, s in LAYERS:
    if not want or n in want: paint(n, s); gc.collect()
if not want or "pack" in want: pack()
