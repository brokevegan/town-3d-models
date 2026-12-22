"""Paints the sheet of leaves and plants: every leaf, needle, blade and petal is laid down with its own shape, veins, bend and depth.
  js/town/assets/town-l.webp   colour with holes (2048)      js/town/assets/town-l-n.webp   which way each leaf faces (1024)
  python design/blender/run.py design/blender/town/foliage.py [cell ...]     (without names: all; cells are kept in work/)
Only soft depth shading is painted in, never a light direction."""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paint import *
import layout
from math import pi, sin, cos, atan2, hypot
SS = 2
class Cell:
    def __init__(s, name, seed):
        x, y, w, h = layout.L[name]; s.w, s.h = w * SS, h * SS; s.C = np.zeros((s.h, s.w, 3), np.float32); s.Z = np.full((s.h, s.w), -9, np.float32); s.N = np.zeros((s.h, s.w, 2), np.float32); s.r = np.random.default_rng(seed); s.k = min(w, h) * SS   # places are given in parts of the shorter side; x from the middle, y up from the lower edge
    def u(s, a=0, b=1): return a + (b - a) * s.r.random()
    def pick(s, cols): return hexc(cols[int(s.r.random() * len(cols))])
    def leaf(s, x, y, ln, wd, ang, col, z=0, shape="ovate", cup=.5, droop=0, veins=7, vein=.16, curve=0, tip=None, gloss=0, serr=0, mid=.25):
        """A leaf from its stalk (x, y), pointing along ang (0 = right, pi/2 = up)."""
        k = s.k; X, Y, L_, W = s.w / 2 + x * k, s.h - y * k, ln * k, wd * k / 2; ca, sa = cos(ang), -sin(ang); e = max(L_, W) + abs(curve) * L_ + 3; cx, cy = X + ca * L_ / 2, Y + sa * L_ / 2; m = L_ / 2 + W + abs(curve) * L_ + 3
        x0, x1, y0, y1 = max(0, int(cx - m)), min(s.w, int(cx + m) + 1), max(0, int(cy - m)), min(s.h, int(cy + m) + 1)
        if x0 >= x1 or y0 >= y1: return
        py, px = np.mgrid[y0:y1, x0:x1].astype(np.float32); dx, dy = px - X, py - Y; u = (dx * ca + dy * sa) / L_; v = (dx * -sa + dy * ca); v = -(v - curve * L_ * np.clip(u, 0, 1) ** 2 * 1.0) if True else v; uc = np.clip(u, 1e-4, 1 - 1e-4)
        w = dict(ovate=lambda: np.clip(np.sin(pi * uc ** .72), 0, 1) ** .85, lance=lambda: np.sin(pi * uc ** .8), birch=lambda: np.where(uc < .3, np.sqrt(uc / .3), 1 - ((uc - .3) / .7) ** 1.15), heart=lambda: np.where(uc < .28, np.sqrt(uc / .28) * 1.0, np.clip(np.cos((uc - .28) / .72 * pi / 2), 0, 1) ** .8), blade=lambda: np.minimum(1, uc * 6) * (1 - uc) ** .55, needle=lambda: np.minimum(1, uc * 12) * np.minimum(1, (1 - uc) * 4),
                 round=lambda: np.sqrt(np.clip(1 - (2 * uc - 1) ** 2, 0, 1)), petal=lambda: np.clip(np.sin(pi * uc ** 1.5), 0, 1) ** .7, oak=lambda: (np.clip(np.sin(pi * uc ** 1.15), 0, 1) ** .8) * (.74 + .26 * np.cos(uc * 2 * pi * 3.6 + 2.6)), wavy=lambda: np.clip(np.sin(pi * uc ** .8), 0, 1) ** .6 * (.90 + .10 * np.sin(uc * 40)))[shape]()
        if serr: w = w * (1 - serr * ((uc * 14) % 1))
        q = v / np.maximum(W * w, 1e-3); on = (u > 0) & (u < 1) & (np.abs(q) <= 1); zz = z + (.5 - np.abs(q)) * .0 + uc * .02; on &= zz > s.Z[y0:y1, x0:x1]
        if not on.any(): return
        a = np.abs(q); lum = 1 - .10 * uc + .10 * (1 - a) * mid * 2; vn = np.exp(-(q * W / max(1.2, W * .07)) ** 2) * mid
        if veins: ph = (uc * veins - a * .9) % 1; vn = np.maximum(vn, np.exp(-((ph - .5) / .10) ** 2) * vein * (1 - a * .4))
        lum = lum * (1 + vn * .75) * (1 - .22 * np.clip((a - .82) / .18, 0, 1)); c = np.asarray(col, np.float32)[None, None] * lum[..., None]
        if tip is not None: t = np.clip(uc * 1.2 - .1, 0, 1)[..., None]; c = c * (1 - t) + np.asarray(tip, np.float32)[None, None] * lum[..., None] * t
        side, fwd = q * cup, (uc - .35) * droop - .05; nx = side * sa * 1 + fwd * ca; ny_ = -side * ca * 1 + fwd * sa * 1   # in pixels: down is +
        nx, ny_ = -side * sa + fwd * ca, side * ca + fwd * sa; A, B, D = s.C[y0:y1, x0:x1], s.Z[y0:y1, x0:x1], s.N[y0:y1, x0:x1]; A[on] = c[on]; B[on] = zz[on]; D[on] = np.stack([nx, -ny_], -1)[on]
    def stem(s, pts, wd, col, z=0, taper=.5):
        """A stalk through points, thinner towards the end."""
        k = s.k; P = np.array([(s.w / 2 + x * k, s.h - y * k) for x, y in pts], float); n = len(P)
        for i in range(n - 1):
            a, b = P[i], P[i + 1]; m = max(2, int(np.hypot(*(b - a)) / 1.0)); 
            for j in range(m):
                t = (i + j / m) / (n - 1); c = a + (b - a) * j / m; w = max(.9, wd * k / 2 * (1 - (1 - taper) * t)); x0, x1, y0, y1 = max(0, int(c[0] - w)), min(s.w, int(c[0] + w) + 2), max(0, int(c[1] - w)), min(s.h, int(c[1] + w) + 2)
                if x0 >= x1 or y0 >= y1: continue
                py, px = np.mgrid[y0:y1, x0:x1]; dx, dy = (px - c[0]) / w, (py - c[1]) / w; on = (dx * dx + dy * dy <= 1) & (z > s.Z[y0:y1, x0:x1] - .001); lum = 1 - .35 * (dx * dx + dy * dy); s.C[y0:y1, x0:x1][on] = (np.asarray(col)[None, None] * lum[..., None])[on]; s.Z[y0:y1, x0:x1][on] = z; s.N[y0:y1, x0:x1][on] = np.stack([dx * .7, -dy * .7], -1)[on]
    def dot(s, x, y, r, col, z, dome=.9, spots=0):
        k = s.k; X, Y, R = s.w / 2 + x * k, s.h - y * k, max(1.0, r * k); x0, x1, y0, y1 = max(0, int(X - R)), min(s.w, int(X + R) + 2), max(0, int(Y - R)), min(s.h, int(Y + R) + 2)
        if x0 >= x1 or y0 >= y1: return
        py, px = np.mgrid[y0:y1, x0:x1]; dx, dy = (px - X) / R, (py - Y) / R; d = dx * dx + dy * dy; on = (d <= 1) & (z > s.Z[y0:y1, x0:x1]); lum = 1.06 - .38 * d + (np.sin(px * 1.9 / SS) * np.sin(py * 2.3 / SS)) * spots; s.C[y0:y1, x0:x1][on] = (np.asarray(col)[None, None] * lum[..., None])[on]; s.Z[y0:y1, x0:x1][on] = z; s.N[y0:y1, x0:x1][on] = np.stack([dx * dome, -dy * dome], -1)[on]
    def bez(s, a, b, c, n=14): return [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * b[0] + t * t * c[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * b[1] + t * t * c[1]) for t in (i / (n - 1) for i in range(n))]
    def done(s, depth=.45, reach=.05):
        """Depth shade: what lies under other leaves is darker; colours run on under the holes, so that no dark edge shows."""
        A = (s.Z > -5).astype(np.float64); z = np.where(A > 0, s.Z, 0); r = max(2, int(reach * s.k)); near = blur(np.where(A > 0, z, 0), r, False) / np.maximum(.05, blur(A, r, False)); sh = 1 - depth * np.clip((near - z) * 2.6 + .12, 0, 1); C = s.C * sh[..., None]
        P = lambda a: (a[0::2, 0::2] + a[1::2, 0::2] + a[0::2, 1::2] + a[1::2, 1::2]) / 4; Am = P(A); Cm = P(C * A[..., None]) / np.maximum(1e-4, Am)[..., None]; Nm = P(s.N * A[..., None]) / np.maximum(1e-4, Am)[..., None]; D, W = Cm * Am[..., None], Am.copy()
        for q in (2, 5, 14, 40): b = blur(W, q, False)[..., None]; bc = np.stack([blur(D[..., i], q, False) for i in range(3)], -1); f = (Am < .5)[..., None] & (b > 1e-4) & (W[..., None] < .02); D = np.where(f, bc / np.maximum(b, 1e-6), D); W = np.where(f[..., 0], 1, W)
        col = np.where((Am > .02)[..., None], Cm, D); mean = (Cm * Am[..., None]).sum((0, 1)) / max(1, Am.sum()); col = np.where((W < .02)[..., None], mean, col); return np.concatenate([np.clip(col, 0, 1), Am[..., None], np.clip(Nm * .5 + .5, 0, 1) * (Am > .02)[..., None] + .5 * (Am <= .02)[..., None]], -1).astype(np.float32)

BARK_T = "#5B4A38"
def twig(s, greens, ln, wd, shape, n=5, leaves=9, spread=.95, size=(.85, 1.15), young=None, bend=.12, side=.42, **o):
    """The end of a branch: a stalk from the middle of the lower edge with side twigs, leaves on both sides, the nearest on top."""
    top = (s.u(-.06, .06), .90); mid = (s.u(-bend, bend), .45); main = s.bez((0, 0), mid, top, 20); s.stem(main, .016, hexc(BARK_T), 0); runs = [(main, .25, 1)]
    for i in range(n):
        t = .14 + .70 * i / n + s.u(-.03, .03); p = main[int(t * 19)]; sg = 1 if i % 2 else -1; a = pi / 2 - sg * s.u(.65, 1.15) * spread; l = side * (1.05 - .55 * abs(t - .35)) * s.u(.85, 1.1); e = (p[0] + cos(a) * l, p[1] + sin(a) * l); c = (p[0] + cos(a + sg * .35) * l * .5, p[1] + sin(a + sg * .35) * l * .5); b = s.bez(p, c, e, 14); s.stem(b, .009, hexc(BARK_T), .01); runs.append((b, .10, sg))
    todo = []
    for run, start, sg in runs:
        m = leaves if run is not main else int(leaves * 1.4)
        for j in range(m + 1):
            t = start + (1 - start) * j / m; i = min(len(run) - 2, int(t * (len(run) - 1))); p, q = run[i], run[i + 1]; d = atan2(q[1] - p[1], q[0] - p[0]); a = d + (0 if j == m else (1 if j % 2 else -1) * s.u(.55, 1.15)); todo.append((s.u(0, 1), p, a, (.72 + .28 * sin(pi * min(1, t * .9 + .1))) * s.u(*size)))
    for z, p, a, k in sorted(todo, key=lambda q: q[0]): fore = s.u(.72, 1); g = s.pick(young if young and s.u() < .22 else greens) * (.86 + .24 * s.u()); s.leaf(p[0], p[1], ln * k * fore, wd * k * s.u(.72, 1), a, g, .05 + z * .5, shape, cup=s.u(.25, .75) * (1 if s.u() < .8 else -1), droop=s.u(-.5, .7), curve=s.u(-.12, .12), **o)
def beech0(s): twig(s, ("#566F2C", "#4C6528", "#607A33", "#6B843B"), .175, .112, "ovate", 9, 10, young=("#7F9A46", "#8AA44E"), veins=8)
def beech1(s): twig(s, ("#526B2B", "#5A7431", "#48602A", "#667F39"), .170, .108, "ovate", 9, 10, spread=1.1, young=("#7B9544", "#89A14B"), bend=.2, veins=8)
def linden(s): twig(s, ("#57732F", "#4E692B", "#638038", "#6D8A3E"), .160, .145, "heart", 8, 9, young=("#86A04C", "#7A9746"), veins=6, serr=.06)
def oak(s): twig(s, ("#4F6429", "#586E2F", "#465A26", "#637937"), .200, .125, "oak", 8, 9, young=("#7C8C42", "#73853C"), veins=6)
def birch(s): twig(s, ("#6B8A3C", "#5F7E36", "#789645", "#86A24F"), .110, .090, "birch", 10, 13, size=(.8, 1.2), young=("#98AF57", "#A3B860"), side=.40, veins=5, serr=.10)
def shrub(s): twig(s, ("#40592A", "#4A6430", "#37502A", "#54703A"), .105, .062, "ovate", 13, 15, young=("#6B8642", "#7A944B"), side=.44, spread=1.0, veins=5)
def hop(s): twig(s, ("#55702F", "#607C37", "#4B662B"), .19, .17, "heart", 5, 6, young=("#7F9A46",), veins=5, serr=.08)
def needles(s, run, z, ln, wd, cols, n, spread=1.0, side=True):
    for j in range(n):
        t = (j + s.u()) / n; i = min(len(run) - 2, int(t * (len(run) - 1))); p, q = run[i], run[i + 1]; f = t * (len(run) - 1) - i; d = atan2(q[1] - p[1], q[0] - p[0]); sg = 1 if j % 2 else -1; a = d + sg * s.u(.55, 1.05) * spread; k = (.55 + .45 * min(1, (1 - t) * 5)) * s.u(.8, 1.15); s.leaf(p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f, ln * k, wd, a, s.pick(cols) * (.80 + .35 * s.u()), z + s.u(0, .08), "needle", cup=.8, veins=0, curve=s.u(-.08, .04) * sg, mid=.35)
def fir(s):
    """A spruce twig: a stalk with side shoots of uneven length and air between them, light new tips."""
    main = s.bez((0, 0), (s.u(-.03, .03), .5), (s.u(-.03, .03), .92), 26); s.stem(main, .016, hexc("#5E4A36"), .3); old, new = ("#2F4A2E", "#385532", "#2A4230", "#41603A"), ("#5F7D45", "#6C8A4C", "#56743F")
    for i in range(17):
        t = .04 + .88 * (i + s.u(-.25, .25)) / 17; p = main[int(max(0, t) * 25)]
        for sg in (-1, 1):
            if s.u() < .06: continue
            l = (.40 * (1 - t) ** .75 + .05) * s.u(.62, 1.12); a = pi / 2 - sg * s.u(.72, 1.02); e = (p[0] + cos(a) * l, p[1] + sin(a) * l - .03 * l); c = (p[0] + cos(a + sg * .25) * l * .5, p[1] + sin(a + sg * .25) * l * .5); b = s.bez(p, c, e, 12); z = s.u(0, .3); s.stem(b, .007, hexc("#6B553C"), z); needles(s, b, z, .036, .0075, old, int(l * 230)); needles(s, b[-4:], z + .08, .033, .0075, new, 12)
            if l > .17:
                for q in (.38, .66):
                    g = b[int(q * 11)]; aa = a + (1 if s.u() < .5 else -1) * s.u(.5, .75); m = l * s.u(.26, .42); w = s.bez(g, (g[0] + cos(aa) * m * .5, g[1] + sin(aa) * m * .5), (g[0] + cos(aa) * m, g[1] + sin(aa) * m), 8); s.stem(w, .005, hexc("#6B553C"), z); needles(s, w, z + .02, .032, .0075, old, int(m * 230)); needles(s, w[-3:], z + .06, .030, .0075, new, 6)
    needles(s, main, .42, .036, .0075, old, 100); needles(s, main[-6:], .5, .034, .0075, new, 22)
def pine(s):
    """Pine: long needles in bunches at the ends of a few bare shoots."""
    main = s.bez((0, 0), (.03, .35), (0, .62), 14); s.stem(main, .022, hexc("#7C5B41"), 0)
    ends = [((0, .62), pi / 2)]
    for i in range(6): t = .30 + .60 * i / 6; p = main[int(t * 13)]; sg = 1 if i % 2 else -1; a = pi / 2 - sg * s.u(.6, 1.1); l = s.u(.18, .28); e = (p[0] + cos(a) * l, p[1] + sin(a) * l); s.stem([p, e], .013, hexc("#7C5B41"), .02); ends.append((e, a))
    for (x, y), a0 in ends:
        for i in range(120): z = s.u(0, 1); a = a0 + s.u(-1.5, 1.5); back = s.u(0, .09); s.leaf(x - cos(a0) * back, y - sin(a0) * back, s.u(.15, .24), .0085, a, s.pick(("#3E5C3A", "#4A6A43", "#35513A", "#587A4B")) * (.65 + .5 * z), .05 + z * .5, "needle", cup=.8, veins=0, curve=s.u(-.10, .10), mid=.3)
def blades(s, n, h, wd, cols, base=.36, lean=.5, tip=None, z0=0, z1=.6, low=.45):
    for i in range(n): z = i / n; x = s.u(-base, base) * (1 - .3 * z); a = pi / 2 - x / max(.01, base) * lean * s.u(.4, 1) + s.u(-.18, .18); g = s.pick(cols) * (.62 + .46 * z); s.leaf(x, -.01, h * s.u(low, 1), wd * s.u(.7, 1.3), a, g, z0 + z * (z1 - z0), "blade", cup=.7, veins=0, curve=s.u(-.30, .30), tip=g * 1.25 if tip is None else hexc(tip), mid=.4)
GRASS = ("#50662B", "#5D7532", "#475C28", "#6B823B", "#7A8C45")
def grass0(s): blades(s, 95, .92, .030, GRASS); blades(s, 14, .8, .024, ("#9A9259", "#A89C62"), z0=.1, z1=.5)
def grass1(s): blades(s, 80, .80, .036, GRASS, lean=.8); [s.leaf(s.u(-.3, .3), s.u(.02, .2), .16, .10, s.u(.6, 2.5), s.pick(("#56702F", "#4C652B")), .5 + s.u(0, .2), "ovate", veins=5) for _ in range(12)]
def grass2(s):
    blades(s, 60, .62, .028, GRASS)
    for i in range(15): x = s.u(-.25, .25); a = x * 1.2 + s.u(-.1, .1); e = (x + a * .7, s.u(.68, .94)); b = s.bez((x, 0), (x, .5), e, 14); s.stem(b, .007, hexc("#9A9A5C"), .5 + i * .01); [s.leaf(b[-1 - j // 3][0], b[-1 - j // 3][1] - .012 * j, .045, .012, pi / 2 + (.5 if j % 2 else -.5), s.pick(("#B5A56B", "#A3935A", "#C2B27A")), .7, "lance", veins=0) for j in range(9)]
def fern(s):
    for f in range(8):
        a = pi / 2 + (f - 3.5) * .33 + s.u(-.08, .08); l = s.u(.72, .92); e = (cos(a) * l * .62, sin(a) * l * .92 - abs(f - 3.5) * .05); b = s.bez((0, 0), (cos(a) * .25, .55), e, 30); z = .1 + .08 * ((f * 5) % 8); s.stem(b, .008, hexc("#6B6A38"), z + .02); g = s.pick(("#5B7A34", "#4F6D2F", "#6A8A3D"))
        for i in range(3, 29):
            p, q = b[i], b[min(29, i + 1)] if i < 29 else b[29]; d = atan2(b[i][1] - b[i - 1][1], b[i][0] - b[i - 1][0]); m = .135 * sin(pi * min(1, (i / 29) * .82 + .10)) + .01
            for sg in (-1, 1): s.leaf(p[0], p[1], m, .026, d + sg * 1.15, g * (.85 + .3 * s.u()), z, "lance", cup=.5, veins=9, vein=.35)
def ivy(s):
    for i in range(6): x = s.u(-.4, .4); s.stem(s.bez((x, 0), (x + s.u(-.2, .2), .5), (x + s.u(-.2, .2), .98), 16), .010, hexc("#5A4B3A"), 0)
    for i in range(105): z = i / 105; s.leaf(s.u(-.48, .48), s.u(.02, .94), .125 * s.u(.7, 1.1), .125 * s.u(.7, 1.05), -pi / 2 + s.u(-.9, .9), s.pick(("#3B5328", "#45602D", "#324A26", "#527036")) * (.7 + .4 * z), .05 + z * .6, "heart", cup=.4, veins=4, vein=.45, serr=.0)
def heads(s, spots, draw, stalk="#5F7A38", wd=.011):
    for i, (x, y) in enumerate(spots): b = s.bez((x * .45, 0), (x * .6, y * .6), (x, y), 12); s.stem(b, wd, hexc(stalk), .30 + .01 * i, 1); draw(x, y, .5 + .03 * i, i)
def petals(s, x, y, r, n, col, z, wd=.8, shape="petal", squash=1, tip=None):
    a0 = s.u(0, 6)
    for j in range(n): a = a0 + 2 * pi * j / n; l = r * (1 if squash == 1 else hypot(cos(a), sin(a) * squash)); s.leaf(x, y, l, r * wd, atan2(sin(a) * squash, cos(a)), np.asarray(col) * s.u(.90, 1.06), z + .001 * j, shape, cup=.5, veins=0, tip=tip, mid=.10)
def tulip(s):
    for i in range(16): s.leaf(s.u(-.26, .26), -.01, s.u(.40, .64), .085, pi / 2 + s.u(-.45, .45), s.pick(("#6A8752", "#5C7A48", "#7A9560")) * s.u(.8, 1.05), .1 + .012 * i, "lance", cup=.8, veins=0, curve=s.u(-.25, .25))
    C = (("#B5312B", "#D0563F"), ("#D8A23A", "#E8C25A"), ("#B5312B", "#CF4A38"), ("#C9708A", "#E3A6B4"), ("#E3DCCB", "#F2EDE0"))
    def d(x, y, z, i): a, b = C[i % 5]; [s.leaf(x + o * .4, y - .025, .165, .085, pi / 2 - o * 5, hexc(a) * (.82 + .1 * q), z + .002 * q, "ovate", cup=.7, veins=0, tip=hexc(b)) for q, o in enumerate((-.045, .045, -.02, .022, 0))]
    heads(s, [(-.30, .62), (-.14, .78), (.02, .66), (.17, .80), (.31, .64), (.10, .56), (-.22, .52)], d, "#7A9458", .016)
def daisy(s):
    blades(s, 40, .5, .03, GRASS, z1=.3); [s.leaf(s.u(-.3, .3), 0, .28, .07, pi / 2 + s.u(-.9, .9), s.pick(("#567034", "#4B642E")), .2, "oak", veins=4) for _ in range(12)]
    def d(x, y, z, i): q = s.u(.55, 1); petals(s, x, y, .085, 15, hexc("#EDE9DF"), z, .30, "petal", q); s.dot(x, y + .006, .030, hexc("#D2A02F"), z + .03, spots=.12)
    heads(s, [(s.u(-.06, .06) + (i % 5 - 2) * .165, .42 + .13 * (i // 5) + s.u(-.05, .08)) for i in range(15)], d)
def lavender(s):
    blades(s, 45, .48, .020, ("#7C8A68", "#6C7C5A", "#8B9876"), lean=.7)
    for i in range(24):
        x = s.u(-.24, .24); e = (x * 1.75 + s.u(-.03, .03), s.u(.66, .92)); b = s.bez((x * .5, 0), (x * .8, .5), e, 20); z = .4 + i * .01; s.stem(b, .008, hexc("#7F8C62"), z, 1)
        for j in range(26): p = b[-1 - int(j / 26 * 6)]; s.leaf(p[0], p[1] + .02 - .0035 * j, .030, .020, pi / 2 + s.u(-1.1, 1.1), s.pick(("#6A5A9C", "#7C6BB0", "#594C88", "#8E7DBC")), z + .005, "ovate", veins=0)
def roseflower(s, x, y, r, col, z):
    for ring, n in ((1.0, 6), (.74, 5), (.48, 4), (.25, 3)):
        for j in range(n): a = 2 * pi * j / n + ring * 5; s.leaf(x + cos(a) * r * ring * .55 - cos(a) * r * .32, y + sin(a) * r * ring * .5 - sin(a) * r * .28, r * .72, r * .95, a, hexc(col) * (1.08 - .38 * (1 - ring)) * s.u(.92, 1.05), z + (1 - ring) * .05 + .001 * j, "round", cup=.9, veins=0, mid=.05)
def rose(s):
    for i in range(5): s.stem(s.bez((s.u(-.2, .2), 0), (s.u(-.4, .4), .4), (s.u(-.4, .4), .85), 14), .016, hexc("#5E5A36"), .02)
    for i in range(110): z = i / 110; s.leaf(s.u(-.44, .44), s.u(.02, .86), s.u(.09, .13), .07, s.u(-.6, 3.7), s.pick(("#3F5A2B", "#4A6731", "#35502A", "#5B7A3B")) * (.7 + .4 * z), .05 + .5 * z, "ovate", veins=6, serr=.08)
    for i, (x, y) in enumerate([(-.28, .62), (.02, .74), (.30, .60), (-.12, .44), (.18, .38), (-.34, .30), (.36, .24)]): roseflower(s, x, y, s.u(.075, .10), ("#A92F3F", "#B53A48", "#C4596A")[i % 3], .7 + i * .01)
def poppy(s):
    blades(s, 46, .70, .024, GRASS + ("#A79C63",), z1=.35)
    def red(x, y, z, i): petals(s, x, y, .092, 4, hexc("#B9301F"), z, 1.35, "round", .7); s.dot(x, y, .020, hexc("#2A2320"), z + .03)
    def blue(x, y, z, i): petals(s, x, y, .062, 11, hexc("#3F58A8"), z, .45, "petal", .75); s.dot(x, y, .018, hexc("#39306A"), z + .03)
    heads(s, [((i % 6 - 2.5) * .145 + s.u(-.05, .05), s.u(.48, .90)) for i in range(13)], lambda x, y, z, i: (red if i % 5 < 3 else blue)(x, y, z, i), "#6C7E45", .008)
def leafy(s):
    """Young carrots and the like: feathery green."""
    for f in range(16):
        a = pi / 2 + (f - 7.5) * .13 + s.u(-.08, .08); e = (cos(a) * .75, sin(a) * s.u(.6, .92)); b = s.bez((0, 0), (cos(a) * .15, .45), e, 18); z = .05 * ((f * 7) % 16) / 1.6; s.stem(b, .008, hexc("#6E8B3E"), z)
        for i in range(5, 18):
            for sg in (-1, 1): d = atan2(b[i][1] - b[i - 1][1], b[i][0] - b[i - 1][0]) + sg * .9; p = b[i]; m = .10 * (1.2 - i / 18); [s.leaf(p[0] + cos(d) * m * q, p[1] + sin(d) * m * q, .045, .013, d + w, s.pick(("#5F7F35", "#6E8F3E", "#51702E")), z + .01, "lance", veins=0) for q in (0, .4, .8) for w in (-.6, 0, .6)]
def potato(s):
    for i in range(6): x = s.u(-.2, .2); s.stem(s.bez((x * .4, 0), (x, .3), (x * 1.8, .62), 10), .018, hexc("#66803F"), .02)
    for i in range(85): z = i / 85; s.leaf(s.u(-.42, .42) * (1 - .15 * z), s.u(.04, .74), s.u(.11, .17), .10, s.u(-.4, 3.5), s.pick(("#4A652E", "#567336", "#415A2A")) * (.68 + .42 * z), .05 + z * .5, "ovate", veins=6, vein=.3)
    for x, y in ((-.15, .80), (.12, .86), (.26, .72)): petals(s, x, y, .045, 5, hexc("#E9E3EE"), .8, .9); s.dot(x, y, .014, hexc("#D9A62E"), .85)
def berry(s):
    for i in range(80): z = i / 80; s.leaf(s.u(-.44, .44), s.u(.02, .52), s.u(.10, .15), .11, s.u(.1, 3.0), s.pick(("#4A6A31", "#577A38", "#3F5D2B")) * (.68 + .42 * z), .05 + z * .4, "ovate", veins=7, vein=.3, serr=.12)
    for i in range(14): x, y = s.u(-.40, .40), s.u(.04, .40); s.leaf(x, y + .045, .085, .070, -pi / 2 + s.u(-.3, .3), hexc("#B2262A") * s.u(.85, 1.1), .6 + i * .01, "birch", cup=.8, veins=0, mid=0); [s.leaf(x, y + .045, .03, .014, -pi / 2 + w, hexc("#6E8F3E"), .8, "lance", veins=0) for w in (-1.3, -.6, .1, .7, 1.4)]
    for x, y in ((-.25, .50), (.10, .56), (.33, .47)): petals(s, x, y, .05, 5, hexc("#EFECE4"), .8, 1.0, "round"); s.dot(x, y, .016, hexc("#D9A62E"), .85)
def cabbage(s):
    for ring, n, l in ((0, 9, .46), (1, 8, .36), (2, 6, .26)):
        for j in range(n): a = pi * (j + .5) / n + s.u(-.1, .1); s.leaf(cos(a) * .03, .20 + ring * .03, l * s.u(.9, 1.1), l * .85, a if ring < 2 else pi / 2 + (a - pi / 2) * .8, hexc(("#5F7F55", "#79996A", "#A3BC86")[ring]) * s.u(.88, 1.06), .1 + ring * .2 + j * .002, "wavy", cup=.8 * (1 if a < pi / 2 else -1), veins=5, vein=.7, mid=.6)
    for j in range(6): a = pi * j / 5; s.leaf(0, .20, .32, .27, -a * .0 + (pi * .05 if j < 3 else pi * .95) + s.u(-.3, .1), hexc("#5B7B52") * s.u(.8, 1), .05 + j * .002, "wavy", veins=5, vein=.7, mid=.6)
    s.dot(0, .34, .13, hexc("#AFC590"), .62, .8)
def row_red(s):
    for i in range(190): z = i / 190; s.leaf(s.u(-1, 1), s.u(.0, .56), .115 * s.u(.7, 1.1), .125 * s.u(.7, 1), s.u(0, pi), s.pick(("#4C6B32", "#587A39", "#43602D", "#688946")) * (.66 + .42 * z), .05 + .4 * z, "round", veins=5, vein=.35, cup=.4)
    for i in range(20):
        x, y = -1 + (i + .5) / 10 + s.u(-.05, .05), s.u(.34, .84); s.stem([(x + s.u(-.05, .05), .2), (x, y)], .011, hexc("#6E8A46"), .5)
        for q in range(16): a, r = s.u(0, 6.3), .085 * s.u(0, 1) ** .5; c = s.pick(("#B3272C", "#C23A3A", "#A11F2A", "#CC5148")); petals(s, x + cos(a) * r, y + sin(a) * r * .8, .036, 5, c, .6 + .012 * i + q * .0006, 1.05, "round")
def row_mix(s):
    for i in range(190): z = i / 190; s.leaf(s.u(-1, 1), s.u(.0, .60), .10 * s.u(.7, 1.2), .06, s.u(0, pi), s.pick(("#4F6E33", "#5C7E3B", "#45632E", "#71924B")) * (.66 + .42 * z), .05 + .4 * z, "ovate", veins=5)
    P = ("#D9D3E2", "#7A5BA6", "#C9708E", "#E1B048", "#EDE8DC", "#A33C5E")
    for i in range(64): x, y = s.u(-.97, .97), s.u(.24, .84); c = hexc(P[int(x * 3 + 9 + s.u(0, 1.6)) % 6]); petals(s, x, y, s.u(.05, .068), 5, c, .5 + .004 * i, 1.2, "round", s.u(.7, 1), tip=c * 1.1); s.dot(x, y, .013, hexc("#D8B04A"), .5 + .004 * i + .003)
def moss(s):
    for i in range(420): z = i / 420; a = s.u(0, 6.3); r = .44 * s.u(0, 1) ** .5; s.leaf(cos(a) * r, .5 + sin(a) * r, .05, .02, s.u(0, 6.3), s.pick(("#5C6B2C", "#6E7F36", "#4C5A26", "#83914A")) * (.6 + .5 * z), z, "lance", veins=0)
def ear(s, x, y, a, l, cols, z, awn=0, wd=.05):
    n = int(l / .022)
    for j in range(n):
        for sg in (-1, 1): p = (x + cos(a) * j * .022, y + sin(a) * j * .022); s.leaf(p[0], p[1], .062, .026, a + sg * .38, s.pick(cols) * s.u(.88, 1.08), z + j * .0005, "ovate", cup=.8, veins=0, mid=.3); awn and s.leaf(p[0] + cos(a) * .04, p[1] + sin(a) * .04, awn, .006, a + sg * .14, hexc("#D9C07A"), z - .001, "needle", veins=0)
def wheat(s):
    blades(s, 34, 1.15, .032, ("#A89350", "#B8A15A", "#8F8A4A", "#C4AE68"), lean=.35, low=.35)
    for i in range(23): x = s.u(-.36, .36); y = s.u(1.30, 1.66); b = s.bez((x * .8, 0), (x, y * .6), (x * 1.12, y), 10); z = .5 + .015 * i; s.stem(b, .011, hexc("#BFA75E") * s.u(.8, 1.05), z - .3, .9); ear(s, x * 1.12, y - .02, pi / 2 + s.u(-.35, .35), .24, ("#C99C46", "#D8AF58", "#B98A3A"), z, .10)
def oats(s):
    blades(s, 34, 1.1, .034, ("#9D9A56", "#B1A862", "#8A8D4C"), lean=.4, low=.35)
    for i in range(20):
        x = s.u(-.34, .34); y = s.u(1.35, 1.80); b = s.bez((x * .8, 0), (x, y * .6), (x * 1.15, y), 16); z = .5 + .015 * i; s.stem(b, .009, hexc("#C0B06C"), z - .3, .8)
        for j in range(12): p = b[-1 - j // 2]; sg = 1 if j % 2 else -1; e = (p[0] + sg * s.u(.03, .09), p[1] - s.u(.02, .07)); s.stem([p, e], .004, hexc("#C0B06C"), z); s.leaf(e[0], e[1], .055, .026, -pi / 2 + sg * .3, s.pick(("#D8C384", "#C8B06C", "#E2D09A")), z + .002, "lance", veins=0)
def corn(s):
    for q, x in enumerate((-.10, .13)):
        z = q * .3; b = s.bez((x, 0), (x * 1.1, .9), (x * 1.25, 1.62), 24); s.stem(b, .036, hexc("#7C9448"), z + .1, .5)
        for i in range(10): p = b[2 + i * 2]; sg = 1 if i % 2 else -1; s.leaf(p[0], p[1], s.u(.46, .62), .085, pi / 2 - sg * s.u(.55, .9), s.pick(("#5B7A34", "#67883C", "#4F6C2E")) * s.u(.85, 1.08), z + .08 + .012 * i + (.05 if i % 3 == 0 else 0), "lance", cup=.8, veins=0, curve=sg * s.u(.25, .5), mid=.8)
        for j in range(14): a = pi / 2 + s.u(-.8, .8); s.leaf(b[-1][0], b[-1][1] - .02, s.u(.14, .26), .012, a, hexc("#C2A760"), z + .3, "needle", veins=0, curve=s.u(-.1, .1))
        for sg, h in ((1, .72), (-1, .92)):
            X = x + sg * .03; s.leaf(X, h, .30, .10, pi / 2 - sg * .30, hexc("#D3A93A"), z + .27, "lance", cup=.9, veins=0, mid=0); [s.leaf(X - sg * .005, h - .02, l, .075, pi / 2 - sg * a, hexc("#8AA354") * m, z + .28 + m * .01, "lance", cup=.7, veins=0) for l, a, m in ((.25, .12, .9), (.23, .50, 1.0))]; [s.leaf(X + sg * .085, h + .27, .09, .008, pi / 2 - sg * .3 + s.u(-.7, .7), hexc("#8A5A34"), z + .29, "needle", veins=0) for _ in range(8)]
def sunflower(s):
    for q, (x, y, r) in enumerate(((-.16, 1.62, .19), (.20, 1.32, .16))):
        b = s.bez((x * .5, 0), (x * .8, y * .6), (x, y), 22); z = q * .35; s.stem(b, .034, hexc("#6F8A42"), z + .1, .7)
        for i in range(8): p = b[3 + i * 2]; sg = 1 if i % 2 else -1; s.leaf(p[0], p[1], s.u(.24, .33), .22, pi / 2 - sg * s.u(1.0, 1.4), s.pick(("#55742F", "#628338", "#4A672A")) * s.u(.85, 1.05), z + .12 + .01 * i, "heart", cup=.6, veins=5, vein=.45, droop=.6, serr=.05)
        petals(s, x, y, r, 19, hexc("#D99A1E"), z + .25, .30, "lance", .94, hexc("#EDBB3A")); petals(s, x, y, r * .86, 17, hexc("#E0A526"), z + .28, .30, "lance", .94, hexc("#F0C548")); s.dot(x, y, r * .52, hexc("#4A2F1C"), z + .33, .7, .25); s.dot(x, y, r * .26, hexc("#6B4A28"), z + .34, .6, .3)
def reed(s):
    blades(s, 60, 1.80, .046, ("#6F7F42", "#5F7238", "#808C4E", "#9A9660"), base=.40, lean=.22, low=.5)
    for i in range(8): x = s.u(-.34, .34); y = s.u(1.30, 1.72); s.stem(s.bez((x * .8, 0), (x, y * .6), (x * 1.06, y), 10), .014, hexc("#8A8A52"), .65, .9); s.stem([(x * 1.06, y - .02), (x * 1.07, y + .20)], .052, hexc("#5B3D26"), .7 + i * .01, .92); s.stem([(x * 1.07, y + .20), (x * 1.075, y + .29)], .008, hexc("#A08A5A"), .7, .5)
def tomato(s):
    s.stem([(0, 0), (.02, 1.75)], .030, hexc("#9A7A52"), .02, .9); s.stem(s.bez((.03, 0), (-.08, .8), (.02, 1.62), 20), .022, hexc("#66803F"), .1)
    for i in range(100): z = i / 100; y = s.u(.12, 1.70); w = .40 * sin(pi * min(1, .12 + y / 2.0)) + .05; s.leaf(s.u(-w, w), y, s.u(.12, .19), .10, s.u(-.9, 4.0), s.pick(("#4C6A30", "#587A38", "#415C2A")) * (.66 + .42 * z), .15 + z * .4, "oak", veins=5, vein=.3)
    for i in range(17): y = .22 + 1.2 * i / 17; x = s.u(-.26, .26); r = s.u(.052, .068); s.dot(x, y, r, hexc(("#B4261E", "#C2382A", "#C97A2C", "#A9211C")[i % 4]), .7 + i * .005, 1.0); [s.leaf(x, y + r * .7, .045, .012, a, hexc("#64803A"), .8 + i * .005, "lance", veins=0) for a in (.3, 1.2, 2.0, 2.9, 4.2)]
def main():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; uniq = {}; [uniq.setdefault(v, n) for n, v in layout.L.items()]; W, H = layout.SIZE_L; fdir = os.path.join(WORK, "foliage"); os.makedirs(fdir, exist_ok=True)
    for (x, y, w, h), n in uniq.items():
        f = os.path.join(fdir, n.replace(":", "_") + ".npy")
        if a and n not in a and os.path.exists(f): continue
        t = time.time(); s = Cell(n, sum(map(ord, n)) * 7 + 1); globals()[n.replace(":", "_")](s); np.save(f, s.done().astype(np.float16)); print(f"  {n}: covered {float((np.load(f)[..., 3] > .5).mean()):.2f}, {time.time() - t:.1f} s", flush=True)
    img = np.zeros((H, W, 4), np.float32); nrm = np.full((H, W, 3), .5, np.float32)
    for (x, y, w, h), n in uniq.items(): c = np.load(os.path.join(fdir, n.replace(":", "_") + ".npy")).astype(np.float32); img[y:y + h, x:x + w] = c[..., :4]; nrm[y:y + h, x:x + w, :2] = c[..., 4:]
    save(os.path.join(OUT, "town-l.webp"), img[..., :3], img[..., 3], quality=80); save(os.path.join(OUT, "town-l-n.webp"), down2(nrm), quality=80)
if __name__ == "__main__":
    try: main()
    except Exception:
        import traceback; traceback.print_exc(); sys.exit(1)
