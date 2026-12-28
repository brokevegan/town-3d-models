# Hats, second batch: all but the postman's cap and the baker's hat. blender -b --python hats_b.py -- beanie cap ...
# Most of them are one drawn line (radius, height) that is turned round the head and then bent: few triangles, a clean outline also far away, light that is always soft.
# Cloths that go round face and neck (hijab, hood) are sculpted. y = -(height in the drawing) / 100; r = 1 is the head at the edge of a hat.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from std import *
TAU = 2 * math.pi
NEAR, MID, FAR = 1, 2, 3


# ---------- forms from numbers: f(u, v) -> points; u goes round, v from the crown down, over the edge and inside ----------
def tilt(P, deg, y0=.7):
    a = math.radians(deg); y, z = P[..., 1] - y0, P[..., 2]; return np.stack([P[..., 0], y0 + y * math.cos(a) + z * math.sin(a), z * math.cos(a) - y * math.sin(a)], -1)


class Lathe:
    """The line prof = [(r, y)] turned round the head; warp(P, u, v) bends it, T leans it back."""
    def __init__(s, prof, a=.97, b=1.0, z0=-.03, T=3, warp=None, n=600):
        s.L = curve([(r, y, 0) for r, y in prof], n)[:, :2]; d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(s.L, axis=0), axis=1))]); s.t = d / d[-1]; s.a, s.b, s.z0, s.T, s.warp = a, b, z0, T, warp; s.u = (0, TAU)
    def __call__(s, u, v):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); r, y = np.interp(v, s.t, s.L[:, 0]), np.interp(v, s.t, s.L[:, 1])
        P = np.stack([r * s.a * np.sin(u), y, s.z0 + r * s.b * np.cos(u)], -1)
        if s.warp: P = s.warp(P, u, v, r)
        return tilt(P, s.T)
    def v(s, y, k=0):
        """Where the line has the height y (k = 0: the first time, from the crown down)."""
        g = s.L[:, 1] - y; i = np.nonzero(g[:-1] * g[1:] <= 0)[0]; i = i[min(k, len(i) - 1)]; return float(s.t[i])


class Fn:
    """Any other form, with its range of u."""
    def __init__(s, f, u=(0, TAU)): s.f, s.u = f, u
    def __call__(s, u, v): u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); return s.f(u, v)


def normals(f, u, v, e=2e-3):
    v = np.clip(v, 2 * e, 1 - 2 * e); n = np.cross(f(u, v + e) - f(u, v - e), f(u + e, v) - f(u - e, v)); l = np.linalg.norm(n, axis=-1, keepdims=True); return n / np.maximum(l, 1e-9)


def steps(f, m, rng=(0, 1)):
    """The m heights at which the outline needs a point most."""
    t = np.linspace(*rng, 241); U = np.linspace(f.u[0], f.u[1], 9)[:, None]; X = np.swapaxes(f(U, t[None]), 0, 1).reshape(len(t), -1); k = [0, len(t) - 1]
    while len(k) < m:
        k.sort(); w = (-1, 0)
        for a, b in zip(k[:-1], k[1:]):
            if b - a < 2: continue
            d = X[b] - X[a]; q = X[a + 1:b] - X[a]; s = np.clip(q @ d / (d @ d + 1e-12), 0, 1); h = np.linalg.norm(q - s[:, None] * d, axis=1) + 1e-4 * (b - a); i = int(h.argmax())
            if h[i] > w[0]: w = (h[i], a + 1 + i)
        k.append(w[1])
    return t[sorted(k)]


def put(p, q, P, N, I, slot, A_, U=None):
    g = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); I = I[np.linalg.norm(g, axis=1) > 1e-7]; g = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); f = (g * N[I].sum(1)).sum(1) < 0; I[f] = I[f][:, ::-1]
    U = np.stack([np.arctan2(P[:, 0], P[:, 2]) * .9, P[:, 1]], 1) if U is None else U; p.lv[q].append(dict(P=P, N=N, I=I, U=U, S=np.full(len(P), SLOTS.index(slot)), A=np.broadcast_to(np.asarray(A_, float), (len(P),)).copy(), G=np.zeros(len(P))))


def net(p, f, slot="hat", size=((28, 9), (16, 6), (9, 4)), tone=None, rng=(0, 1), at=None):
    """f as a net: size = (round, down) near, middle, far; tone(P, u, v, level) = light and shade painted on; at: heights near that must have a row."""
    for q, s in zip((NEAR, MID, FAR), size):
        if not s: continue
        n, m = s; n = 2 * round(n * .455) if q == NEAR and n >= 24 else n; V = np.array(sorted(set(steps(f, m, rng)) | set(at or []))) if q == NEAR and at else steps(f, m, rng); u = np.linspace(f.u[0], f.u[1], n + 1); U, W_ = np.meshgrid(u, V, indexing="ij"); P = f(U, W_); N = normals(f, U, W_); m = len(V)
        i, j = np.meshgrid(np.arange(n), np.arange(m - 1), indexing="ij"); a = (i * m + j).ravel(); I = np.vstack([np.stack([a, a + m, a + 1], 1), np.stack([a + 1, a + m, a + m + 1], 1)])
        t = 1.0 if tone is None else np.broadcast_to(tone(P, U, W_, q), U.shape).ravel(); put(p, q, P.reshape(-1, 3), N.reshape(-1, 3), I, slot, t, np.stack([U.ravel() * .9, P[..., 1].ravel()], 1))


def strip(p, f, path, w, slot="hat", tone=1.0, off=.012, levels=(NEAR,), n=8, wide_at=(1, 1)):
    """A painted line on f: path = [(u, v)], w = half its width."""
    c = curve([(a, b, 0) for a, b in path], n + 1)[:, :2]; P = f(c[:, 0], c[:, 1]); N = normals(f, c[:, 0], c[:, 1]); t = np.gradient(P, axis=0); b = np.cross(N, t); b /= np.linalg.norm(b, axis=1, keepdims=True) + 1e-9; h = np.interp(np.linspace(0, 1, n + 1), np.linspace(0, 1, len(wide_at)), wide_at)[:, None] * w
    X = np.empty((2 * n + 2, 3)); X[0::2] = P + N * off - b * h; X[1::2] = P + N * off + b * h; i = np.arange(n) * 2; I = np.vstack([np.stack([i, i + 1, i + 3], 1), np.stack([i, i + 3, i + 2], 1)])
    for q in levels: put(p, q, X, np.repeat(N, 2, 0), I.copy(), slot, tone)


def round_(p, f, v, w, slot="hat", tone=1.0, off=.012, levels=(NEAR,), n=28, u=None):
    """A line all the way round at the height v."""
    a, b = u or f.u; strip(p, f, [(a + (b - a) * k / 4, v) for k in range(5)], w, slot, tone, off, levels, n)


def mark(p, f, u, v, shape, slot="white", tone=1.0, off=.016, levels=(NEAR,), k=1.0):
    """A small flat picture on f: shape = [(to the right, up)] seen from outside, drawn as a fan from its middle."""
    N = normals(f, np.asarray(u, float), np.asarray(v, float)); r = np.cross(A(0, 1, 0), N); r /= np.linalg.norm(r) + 1e-9; h = np.cross(N, r); S = np.vstack([[0, 0], np.array(shape, float) * k]); e = 2e-3; J = np.stack([(f(u + e, v) - f(u - e, v)) / (2 * e), (f(u, v + e) - f(u, v - e)) / (2 * e)], 1); M = np.linalg.pinv(np.stack([r, h]) @ J); D = S @ M.T; U_, V_ = u + D[:, 0], np.clip(v + D[:, 1], 0, 1); N = normals(f, U_, V_); X = f(U_, V_) + N * off; m = len(S) - 1; i = np.arange(m)  # (it bends with the hat)
    for q in levels: put(p, q, X, N, np.stack([np.zeros(m, int), 1 + i, 1 + (i + 1) % m], 1), slot, tone)


star = lambda r, n=5, k=.45: [((r if i % 2 == 0 else r * k) * math.sin(i * math.pi / n), (r if i % 2 == 0 else r * k) * math.cos(i * math.pi / n)) for i in range(2 * n)]
oval = lambda a, b, n=12, deg=0: [(a * math.cos(t) * math.cos(math.radians(deg)) - b * math.sin(t) * math.sin(math.radians(deg)), a * math.cos(t) * math.sin(math.radians(deg)) + b * math.sin(t) * math.cos(math.radians(deg))) for t in [TAU * i / n for i in range(n)]]
diamond = lambda a, b: [(0, b), (a, 0), (0, -b), (-a, 0)]


def seen(f, x, y):
    """The place (u, v) of f that one sees from the front at (x, y)."""
    U, V = np.meshgrid(np.linspace(-1.5, 1.5, 161), np.linspace(.01, .99, 241), indexing="ij"); P = f(U, V); d = np.hypot(P[..., 0] - x, P[..., 1] - y) - .02 * P[..., 2]; i = np.unravel_index(d.argmin(), d.shape); return float(U[i]), float(V[i])


def ball(c, r, R=None, warp=None):
    """An egg: middle c, half axes r, turned by R; warp works on it before it is turned."""
    c, r = A(*c), np.asarray(r, float) * np.ones(3)
    def f(u, v):
        t = v * math.pi; X = np.stack([np.sin(t) * np.sin(u), np.cos(t), np.sin(t) * np.cos(u)], -1)
        if warp: X = warp(X, u, v)
        X = X * r; return (X if R is None else X @ R.T) + c
    return Fn(f)


def rope(pts, rad, flat=1.0, n=40, closed=False):
    """A cord along the points; it lies flat against the head (flat < 1)."""
    C = curve(pts, 160); k = np.linspace(0, 1, 160); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; O = C - A(0, .1, -.05); O -= (O * T).sum(1, keepdims=True) * T; O /= np.linalg.norm(O, axis=1, keepdims=True) + 1e-9; B = np.cross(T, O); rr = np.interp(k, np.linspace(0, 1, len(rad)), rad) if np.ndim(rad) else np.full(160, rad)
    ip = lambda M, v: np.stack([np.interp(v, k, M[:, i]) for i in range(3)], -1)
    def f(u, v): r = np.interp(v, k, rr)[..., None]; return ip(C, v) + r * (np.cos(u)[..., None] * ip(O, v) * flat - np.sin(u)[..., None] * ip(B, v))
    return Fn(f)


def cord(p, pts, rad, slot, size=((5, 14), (4, 8), None), flat=1.0, tone=1.0):
    f = rope(pts, rad, flat)
    for q, s in zip((NEAR, MID, FAR), size):
        if s: n, m = s; u = np.linspace(0, TAU, n + 1); V = np.linspace(0, 1, m); U, W_ = np.meshgrid(u, V, indexing="ij"); P = f(U, W_); c = P[:-1].mean(0, keepdims=True); N = P - c; N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9; i, j = np.meshgrid(np.arange(n), np.arange(m - 1), indexing="ij"); a = (i * m + j).ravel(); put(p, q, P.reshape(-1, 3), N.reshape(-1, 3), np.vstack([np.stack([a, a + m, a + 1], 1), np.stack([a + 1, a + m, a + m + 1], 1)]), slot, tone)


def peak(y, long, drop, wide=66, r=1.0, back=0, T=3, arch=.07, thick=.045, a=.97, b=1.0, z0=-.03):
    """The peak of a cap, in front or behind: v goes out above and back below."""
    W_ = math.radians(wide)
    def f(u, v):
        s = np.where(v < .5, v * 2, 2 - v * 2); up = np.where(v < .5, .5, -.5); s = np.clip(s, 0, 1); k = np.cos(np.clip(u / W_, -1, 1) * math.pi / 2) ** .62; L_ = long * k * s; edge = np.sqrt(np.clip(1 - s ** 6, 0, 1))
        x = r * a * np.sin(u) * (1 + .10 * s * k); z = z0 + r * b * np.cos(u) + L_; yy = y - drop * s ** 1.35 * (.35 + .65 * k) - arch * np.sin(u) ** 2 * s + thick * up * edge; P = np.stack([x, yy, z], -1)
        return tilt(P * A(-1, 1, -1) if back else P, T)
    return Fn(f, (-W_, W_))


grad = lambda y0, y1, lo=.80, hi=1.06: (lambda P, u, v, q: lerp(lo, hi, step(y0, y1, P[..., 1])))
def dome(y, top, s=1.02, sq=.76, low=()):
    """A soft crown as in dome() of the drawings."""
    h = lambda k: y + (top - y) * k; return [(0, top - .005), (sq * .44, h(.975)), (sq * .88, h(.86)), (s * .91, h(.62)), (s, h(.34)), (1.0, y), *low]


# ---------- the hats ----------
def knit(p, top, cuff=1.12):
    """The crown of a knitted hat and its turned-up edge with ribs."""
    f = Lathe(dome(.58, top, 1.04, .76, [(1.0, .50)]), T=2); ribs = lambda n, k: (lambda P, u, v, q: lerp(.84, 1.05, step(.6, 1.25, P[..., 1])) * (1 - (k * (.5 + .5 * np.cos(u * n)) if q == NEAR else 0)))
    net(p, f, "hat", ((32, 7), (14, 5), (9, 4)), ribs(16, .16)); g = Lathe([(1.02, .80), (1.085, .80), (1.12, .72), (1.125, .58), (1.115, .43), (1.07, .365), (1.0, .39)], T=3); net(p, g, "hat", ((48, 6), (16, 4), (9, 3)), lambda P, u, v, q: cuff * (1.03 - (.36 * (.5 + .5 * np.cos(u * 24)) if q == NEAR else .14)) * lerp(.86, 1, step(.40, .62, P[..., 1]))); return f


def beanie(): p = Part("hat:beanie"); knit(p, 1.45); p.meta = dict(edge=-38); p.save()


def cap():
    """A cap with a peak, seams, a button and a round badge."""
    p = Part("hat:cap"); f = Lathe(dome(.62, 1.45, 1.04, .78, [(1.03, .52), (.98, .50), (.92, .53)]), T=3); net(p, f, "hat", ((30, 9), (16, 6), (10, 4)), grad(.5, 1.25, .84, 1.06)); seams(p, f, .5)
    net(p, peak(.60, .48, .27), "hat", ((14, 7), (8, 5), (5, 4)), lambda P, u, v, q: np.where(v < .5, .80, .52)); net(p, ball((0, 1.475, -.03), (.075, .04, .075)), "hat", ((8, 4), (6, 3), None), lambda *a: .92)
    u, v = seen(f, 0, .97); mark(p, f, u, v, oval(.145, .145, 16), "white", .98, .012, (NEAR, MID)); mark(p, f, u, v, star(.10), "hat", 1.0, .020); p.meta = dict(edge=-46); p.save()


def seams(p, f, v0, us=(0, 60, 120, 180, 240, 300), turn=30, tone=.72):
    for d in us: a = math.radians(d + turn); strip(p, f, [(a, f.v(v0 + .06)), (a, f.v(.95)), (a, .06)], .012, "hat", tone, .008, n=7)


def sunhat():
    """A straw hat: a wide brim with rings of straw, a ribbon with a small bow."""
    p = Part("hat:sunhat"); T = 5; f = Lathe([(0, 1.41), (.45, 1.395), (.74, 1.32), (.90, 1.12), (.965, .92), (1.0, .60)], T=T); net(p, f, "hat", ((26, 7), (14, 5), (9, 4)), grad(.7, 1.3, .84, 1.06))
    wave = lambda P, u, v, r: np.stack([P[..., 0], P[..., 1] - .05 * np.clip(r - 1, 0, 1) * np.cos(2 * u) - .02 * np.clip(r - 1, 0, 1) * np.sin(3 * u), P[..., 2]], -1)
    b = Lathe([(.96, .645), (1.2, .615), (1.68, .555), (1.725, .535), (1.70, .51), (1.2, .565), (.93, .58)], T=T, warp=wave); net(p, b, "hat", ((36, 7), (20, 5), (13, 4)), lambda P, u, v, q: np.where(v > .53, .62, lerp(.80, 1.03, step(1.0, 1.35, np.hypot(P[..., 0], P[..., 2])))))
    for y in (1.29, 1.17, 1.05): round_(p, f, f.v(y), .013, "hat", .68, .008, n=24)
    for r in (.30, .40): round_(p, b, r, .013, "hat", .68, .008, n=32)
    band = Lathe([(.97, .87), (1.005, .85), (1.035, .66), (1.0, .60)], T=T); net(p, band, "acc", ((26, 4), (14, 3), (9, 2)), lambda P, u, v, q: lerp(.82, 1.02, step(.62, .82, P[..., 1]))); bow(p, band(math.radians(-30), .5), -30, .36, "acc", .085, .06); p.meta = dict(edge=-56); p.save()


def bow(p, at, deg, w, slot, knot=.07, lift=.05, turn=0):
    """Two loops and a knot, lying on the hat."""
    R = rot(0, deg, 0) @ rot(0, 0, turn); n = R @ A(0, 0, 1); c = at + n * lift
    for s in (-1, 1): net(p, ball(c + R @ A(s * w * .52, .02, 0), (w * .5, w * .34, .05), R @ rot(0, 0, s * 14), lambda X, u, v, s=s: np.stack([X[..., 0], X[..., 1] * lerp(.45, 1.1, step(-1, .6, s * X[..., 0])), X[..., 2]], -1)), slot, ((8, 5), (6, 3), None), lambda P, u, v, q, s=s: .84 if s > 0 else 1.0)
    net(p, ball(c + n * .02, (knot, knot * 1.1, .06), R), slot, ((8, 4), None, None), lambda *a: .94)


class Shape2:
    """The distance to a closed line in the picture plane (inside: below 0)."""
    def __init__(s, pts, n=72):
        c = curve([(*q, 0) for q in [*pts, pts[0]]], n + 1)[:, :2]; s.a, s.b = c[:-1], c[1:]
    def __call__(s, x, y):
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); d = np.full(x.shape, 9.0); w = np.zeros(x.shape, bool)
        for a, b in zip(s.a, s.b):
            e = b - a; px, py = x - a[0], y - a[1]; t = np.clip((px * e[0] + py * e[1]) / (e @ e + 1e-12), 0, 1); d = np.minimum(d, np.hypot(px - t * e[0], py - t * e[1])); c = (a[1] > y) != (b[1] > y); w ^= c & (x < a[0] + (y - a[1]) * e[0] / (e[1] if abs(e[1]) > 1e-9 else 1e-9))
        return np.where(w, -d, d)


both = lambda L: [*L, *[(-x, y) for x, y in L[::-1] if x > 1e-6]]


def hijab():
    """A cloth round head, neck and shoulders; the face is open from the forehead to the chin."""
    p = Part("hat:hijab"); S = skull(.145); C = Clay(); C.add(Prim(lambda x, y, z: smax(S(x, y, z), -.95 - y, .15), (-1.3, -1.1, -1.4), (1.3, 1.35, 1.2)))
    C.add(ell((0, .25, -.50), (1.02, 1.0, .88)), .2)                                   # the back of the head is full: hair lies under the cloth
    C.add(ell((0, -.72, -.60), (.74, .74, .52)), .2); C.add(ell((0, -1.02, -.16), (.80, .52, .86)), .16); C.add(ell((0, -1.52, -.20), (1.10, .46, .92)), .18); C.add(ell((0, -1.78, -.12), (1.14, .36, .80)), .16)  # throat, folds, the part that lies on chest and shoulders
    for y, a, b, z, r, d in ((-1.13, .74, .74, -.02, .16, .10), (-1.40, .90, .82, -.10, .17, .13), (-1.68, 1.03, .84, -.14, .16, .12)):
        t = np.linspace(0, TAU, 25); C.add(tube(np.stack([a * np.sin(t), y - d * np.cos(t), z + b * np.cos(t)], 1), r), .09)  # three soft folds, lower in front
    face = Shape2(both([(0, .60), (.36, .52), (.76, .26), (.885, -.14), (.83, -.52), (.62, -.86), (.30, -1.06), (0, -1.125)])); near_, far_ = skull(-.05), skull(-.16); deep_ = lambda x, y, z: np.where(np.asarray(y) < -.35, near_(x, y, z), lerp(near_(x, y, z), far_(x, y, z), step(-.35, .0, np.asarray(y))))
    hole = Prim(lambda x, y, z: smax(smax(np.broadcast_to(face(x, y), np.broadcast_shapes(np.shape(x), np.shape(y), np.shape(z))), -deep_(x, y, z), .02), .05 - z, .03), (-1, -1.2, 0), (1, .7, 1.4))
    v = Vox((-1.45, -2.25, -1.55), (1.45, 1.4, 1.2), .036).clay(C); v.cut(hole, .035)
    E = [(x * 1.05, y) for x, y in both([(0, .60), (.36, .52), (.76, .26), (.885, -.14), (.83, -.52), (.62, -.86), (.30, -1.06), (0, -1.125)])]; q = C.on(np.array([x for x, _ in E]), np.array([y for _, y in E]), -.034);
    v.add(tube(curve([*(q * A(1.05, 1, 1) - A(0, 0, .07)), q[0] * A(1.05, 1, 1) - A(0, 0, .07)], 40), .085), .05); v.smooth(1)  # a band under the rim, one piece with the cloth: no gap at the jaw
    p.form(v, "hat", (1080, 430, 230), relax=2, dirt=.55, tone=lambda P: lerp(.80, 1.05, step(-1.9, .9, P[:, 1])), keep=lambda P: np.exp(-(face(P[:, 0], P[:, 1]) / .07) ** 2) * (P[:, 2] > 0) * .9)
    cord(p, [*q, q[0]], .056, "hat", ((4, 30), (3, 16), None), tone=.62)  # the under-scarf: a darker rim
    line = lambda L: C.on(np.array([a for a, _ in L], float), np.array([b for _, b in L], float)); p.ribbons(C, [line([(.10, 1.16), (-.42, 1.0), (-.84, .52), (-.98, -.1)]), line([(.22, 1.14), (.66, .92), (.94, .42)]), line([(-.80, -.62), (-.60, -1.04), (-.1, -1.26), (.44, -1.18), (.76, -.90)])], .026, "hat", off=.012, seg=9, tone=.70, wide_at=(.1, 1, .9, .1)); p.meta = dict(edge=300, ears=1); p.save()


def vy(f, u, y):
    """v of the highest place with the height y in the direction u."""
    v = np.linspace(.01, .99, 400); return float(v[np.abs(f(np.full(400, float(u)), v)[:, 1] - y).argmin()])


def bobble():
    """Like the woolly hat, with a knitted row of small diamonds between two lines and a bobble."""
    p = Part("hat:bobble"); f = knit(p, 1.40)
    for y in (1.16, .88): round_(p, f, f.v(y), .018, "white", 1.0, .012, n=30)
    for i in range(13): mark(p, f, TAU * i / 13, f.v(1.02), diamond(.068, .082), "white", 1.0, .012)
    puff = lambda X, u, v: X * (1 + .10 * np.cos(6 * u) * np.sin(5 * math.pi * v))[..., None]
    net(p, ball((0, 1.60, -.05), .25, None, puff), "white", ((16, 9), (8, 5), (6, 4)), lambda P, u, v, q: lerp(.72, 1.04, step(1.40, 1.76, P[..., 1])) * (1 + .16 * np.cos(6 * u) * np.sin(5 * math.pi * v))); p.meta = dict(edge=-38); p.save()


def capback():
    """The cap worn the other way round: the opening with its strap in front, the peak behind."""
    p = Part("hat:capback"); f = Lathe(dome(.62, 1.45, 1.04, .78, [(1.03, .50), (.98, .48), (.92, .51)]), T=4); net(p, f, "hat", ((30, 9), (16, 6), (10, 4)), grad(.5, 1.25, .84, 1.06)); seams(p, f, .5, (0, 60, 120, 180, 240, 300), 30)
    net(p, peak(.60, .62, .14, back=1, T=3), "hat", ((14, 7), (8, 5), (5, 4)), lambda P, u, v, q: np.where(v < .5, .84, .55)); net(p, ball((0, 1.475, -.05), (.075, .04, .075)), "hat", ((8, 4), (6, 3), None), lambda *a: .92)
    v0 = f.v(.62); arch = [(-.27, -.07), (-.25, .06), (-.15, .17), (0, .205), (.15, .17), (.25, .06), (.27, -.07)]; mark(p, f, 0, v0, arch, "hair", .50, .012, (NEAR, MID))
    e = [(x / .97, v0 - y * (f.v(.62) - f.v(.82)) / .20) for x, y in arch]; strip(p, f, e, .024, "hat", .66, .018, n=12); strip(p, f, [(-.34, f.v(.55)), (0, f.v(.55)), (.34, f.v(.55))], .038, "hat", .70, .022, (NEAR, MID), 8); p.meta = dict(edge=-48); p.save()


def beret():
    """A soft wide disc that falls to one side, a narrow band, a little stem."""
    def fall(P, u, v, r): k = step(.60, .92, P[..., 1]); x = P[..., 0]; return np.stack([x + .17 * k, P[..., 1] - .13 * k * x + .02 * k * np.cos(3 * u + 1), P[..., 2] - .11 * k], -1)
    p = Part("hat:beret"); f = Lathe([(0, 1.37), (.45, 1.37), (.86, 1.27), (1.17, 1.06), (1.25, .86), (1.14, .68), (1.0, .60)], T=2, warp=fall); net(p, f, "hat", ((32, 10), (16, 6), (11, 5)), lambda P, u, v, q: lerp(.72, 1.05, step(.62, 1.15, P[..., 1])) * (1 - .07 * np.cos(u * 5 + 1) * step(.3, .8, v)))
    net(p, Lathe([(.97, .74), (1.03, .72), (1.05, .60), (1.03, .50), (.95, .51)], T=2), "hat", ((26, 4), (14, 3), None), lambda *a: .62); cord(p, [(.15, 1.34, -.13), (.16, 1.44, -.14), (.21, 1.52, -.14)], [.042, .036, .028], "hat", ((5, 4), (4, 3), None), tone=.85); p.meta = dict(edge=-50); p.save()


def bucket():
    """A bucket hat: a flat crown, a brim that slopes down with rows of stitches."""
    p = Part("hat:bucket"); f = Lathe([(0, 1.335), (.48, 1.33), (.72, 1.30), (.80, 1.24), (.92, .96), (1.0, .66)], T=3); net(p, f, "hat", ((26, 7), (14, 5), (9, 4)), grad(.7, 1.25, .82, 1.05)); round_(p, f, f.v(1.19), .012, "hat", .70, .008, n=24)
    for d in (0, 180): strip(p, f, [(math.radians(d), f.v(.72)), (math.radians(d), f.v(.95)), (math.radians(d), f.v(1.18))], .011, "hat", .72, .008, n=5)
    b = Lathe([(.97, .75), (1.0, .72), (1.16, .575), (1.32, .43), (1.335, .395), (1.30, .37), (1.13, .50), (.96, .60)], T=3); net(p, b, "hat", ((30, 8), (16, 6), (11, 5)), lambda P, u, v, q: np.where(v > .56, .58, lerp(.90, 1.12, step(.10, .45, v))))
    for v in (.22, .32, .42): round_(p, b, v, .010, "hat", .78, .008, n=30)
    p.meta = dict(edge=-56); p.save()


def pinched(dent, slope, pinch, w=.20, y0=.95, y1=1.40):
    """The crown of a felt hat: a crease from front to back, lower and narrower in front."""
    def f(P, u, v, r):
        x, y, z = P[..., 0], P[..., 1], P[..., 2]; k = step(y0, y1, y); c = np.exp(-(x / w) ** 2) * k; return np.stack([x * (1 - pinch * k * step(-.1, .75, z)), y - dent * c - slope * k * step(-.4, .9, z), z], -1)
    return f


def felt(p, prof, warp, size=((30, 11), (16, 7), (10, 5)), T=2, w=.20):
    f = Lathe(prof, T=T, warp=warp); net(p, f, "hat", size, lambda P, u, v, q: lerp(.80, 1.06, step(.7, 1.3, P[..., 1])) * (1 - .34 * np.exp(-(P[..., 0] / (w * .8)) ** 2) * step(1.15, 1.32, P[..., 1])) * (1 - .22 * np.exp(-((np.abs(P[..., 0]) - .50) / .13) ** 2 - ((P[..., 1] - 1.14) / .16) ** 2) * (P[..., 2] > .2))); return f


def ribbon(p, y0, y1, r=1.03, T=2, slot="acc", tone=1.0, size=((26, 4), (14, 3), (9, 2)), warp=None): g = Lathe([(r - .06, y1 + .02), (r - .025, y1), (r, y0 + .04), (r - .02, y0 - .02)], T=T, warp=warp); net(p, g, slot, size, lambda P, u, v, q: tone * lerp(.82, 1.02, step(y0, y1, P[..., 1]))); return g


def fedora():
    """A felt hat with a crease, a ribbon and a brim that is turned down a little in front."""
    p = Part("hat:fedora"); felt(p, [(0, 1.43), (.30, 1.455), (.62, 1.42), (.80, 1.27), (.91, 1.0), (1.0, .60)], pinched(.13, .10, .14)); ribbon(p, .63, .84, size=((30, 4), (16, 3), (10, 2)))
    def bend(P, u, v, r): s = np.clip((r - 1) / .38, 0, 1.1); return np.stack([P[..., 0], P[..., 1] + .07 * s * np.sin(u) ** 2 - .05 * s * np.clip(np.cos(u), 0, 1), P[..., 2] * (1 + .07 * s)], -1)
    b = Lathe([(.96, .635), (1.15, .60), (1.38, .59), (1.42, .57), (1.39, .545), (1.15, .555), (.94, .575)], T=2, warp=bend); net(p, b, "hat", ((32, 7), (18, 5), (12, 4)), lambda P, u, v, q: np.where(v > .53, .60, lerp(.86, 1.10, step(.05, .4, v)))); round_(p, b, .43, .012, "hat", .72, .010, n=30); p.meta = dict(edge=-56); p.save()


def flatcap():
    """A flat cap: eight soft panels, a button, a short peak that the cloth almost covers."""
    def fwd(P, u, v, r): k = step(.62, 1.1, P[..., 1]); z = P[..., 2]; return np.stack([P[..., 0], P[..., 1] - .13 * k * step(.0, 1.2, z) + .02 * k * np.cos(u * 8), z + .15 * step(.45, 1.1, z) * step(.5, .8, P[..., 1])], -1)
    p = Part("hat:flatcap"); f = Lathe([(0, 1.21), (.45, 1.205), (.95, 1.09), (1.21, .88), (1.22, .70), (1.07, .55), (.96, .54)], T=3, warp=fwd); net(p, f, "hat", ((32, 9), (16, 6), (11, 5)), lambda P, u, v, q: lerp(.76, 1.06, step(.6, 1.08, P[..., 1]))); seams(p, f, .62, (0, 45, 90, 135, 180, 225, 270, 315), 0, .66)
    net(p, peak(.53, .36, .17, T=3), "hat", ((14, 7), (8, 5), (5, 4)), lambda P, u, v, q: np.where(v < .5, .62, .45)); net(p, ball(f(0, .0) + A(0, .015, 0), (.07, .04, .07)), "hat", ((8, 4), None, None), lambda *a: .70); g = np.random.default_rng(3)
    for i in range(22): mark(p, f, g.uniform(0, TAU), g.uniform(.28, .74), diamond(.055, .013), "hat", 1.22 if i % 2 else .70, .008)
    p.meta = dict(edge=-52); p.save()


def cowboy():
    """A cowboy hat: high crown with a crease, the brim turned up at both sides, a star on the ribbon."""
    p = Part("hat:cowboy"); high = lambda u: .17 * np.sin(u) ** 2; felt(p, [(0, 1.66), (.28, 1.705), (.60, 1.69), (.78, 1.55), (.91, 1.12), (1.0, .60)], pinched(.17, .13, .12, .20, 1.08, 1.60)); g = ribbon(p, .65, .86, size=((30, 4), (16, 3), (10, 2)), warp=lambda P, u, v, r: P * np.stack([1 - .06 * np.sin(u) ** 2, 1 + 0 * r, 1 + 0 * r], -1) + np.stack([0 * r, 1.9 * high(u), 0 * r], -1))
    def curl(P, u, v, r): s = np.clip((r - 1) / .74, 0, 1.1); a = np.abs(np.sin(u)); return np.stack([P[..., 0] * (1 - .11 * s * a ** 2), P[..., 1] + high(u) + .30 * s ** 2.4 * a ** 2.4 + .07 * s ** 2 * np.cos(u) ** 4 - .05 * s * np.cos(u) ** 2, P[..., 2] * (1 - .06 * s)], -1)
    b = Lathe([(.96, .635), (1.25, .575), (1.55, .555), (1.74, .55), (1.785, .53), (1.75, .50), (1.5, .505), (1.2, .53), (.94, .575)], T=2, warp=curl); net(p, b, "hat", ((40, 9), (22, 6), (15, 5)), lambda P, u, v, q: np.where(v > .53, .66, lerp(.84, 1.08, step(.05, .45, v)))); mark(p, g, 0, .5, star(.115), "gold", 1.05, .02, (NEAR, MID)); p.meta = dict(edge=-56); p.save()


def captain():
    """A peaked cap: a wide crown that rises in front, a dark band with a gold cord, a badge."""
    def rise(P, u, v, r): k = step(.88, 1.35, P[..., 1]); z = P[..., 2]; return np.stack([P[..., 0], P[..., 1] + .10 * k * z, z * (1 - .09 * k * (z > 0))], -1)
    p = Part("hat:captain"); f = Lathe([(0, 1.55), (.55, 1.54), (1.05, 1.47), (1.36, 1.36), (1.40, 1.27), (1.22, 1.08), (1.0, .88)], T=3, warp=rise); net(p, f, "hat", ((32, 9), (18, 6), (12, 5)), grad(.9, 1.4, .74, 1.05)); round_(p, f, f.v(1.33), .014, "hat", .72, .008, n=30)
    b = Lathe([(.97, .93), (1.04, .92), (1.06, .74), (1.06, .60), (1.02, .54), (.94, .56)], T=3); net(p, b, "hat", ((28, 5), (16, 3), (10, 3)), lambda *a: .46); strip(p, b, [(-1.45, b.v(.66)), (0, b.v(.66)), (1.45, b.v(.66))], .030, "gold", 1.0, .016, (NEAR, MID), 16)
    net(p, peak(.60, .46, .27), "navy", ((14, 7), (8, 5), (5, 4)), lambda P, u, v, q: np.where(v < .5, .62, .42)); v = vy(f, 0, 1.17); mark(p, f, 0, v, oval(.185, .185, 16), "gold", .98, .014, (NEAR, MID)); mark(p, f, 0, v, oval(.135, .135, 14), "navy", .60, .024, (NEAR, MID)); mark(p, f, 0, v, star(.105), "gold", 1.15, .034); p.meta = dict(edge=-52); p.save()


def along(f, x, y0=.68):
    """The line over a hat from front to back at the same distance x from its middle."""
    v = np.linspace(f.v(y0), .012, 60); r = np.interp(v, f.t, f.L[:, 0]) * f.a; k = r > abs(x) + 1e-3; v, r = v[k], r[k]; u = np.arcsin(np.clip(x / r, -1, 1)); i = np.linspace(0, len(v) - 1, 9).astype(int); return [(u[j], v[j]) for j in i] + [(math.pi - u[j] if x >= 0 else -math.pi - u[j], v[j]) for j in i[::-1]]


def hardhat():
    """A builder's helmet: smooth, three ribs from front to back, a short peak, a rim."""
    p = Part("hat:hardhat"); f = Lathe(dome(.60, 1.47, 1.065, .82, [(1.04, .55)]), T=3); net(p, f, "hat", ((30, 9), (16, 6), (10, 4)), grad(.6, 1.3, .72, .93))
    for x in (-.42, .42):
        L = along(f, x); strip(p, f, L, .045, "hat", 1.22, .022, n=22); strip(p, f, [(u + math.copysign(.075, x) * (1 if i < 9 else -1), v) for i, (u, v) in enumerate(L)][:9], .012, "hat", .72, .010, n=10)
    for d in (0, math.pi): strip(p, f, [(d, f.v(.68)), (d, f.v(1.1)), (d, .012)], .062, "hat", 1.22, .024, (NEAR, MID), 9); strip(p, f, [(d + .085, f.v(.68)), (d + .10, f.v(1.0)), (d + .16, f.v(1.28))], .012, "hat", .66, .010, n=6)
    net(p, Lathe([(1.03, .67), (1.10, .655), (1.12, .57), (1.09, .50), (.96, .52)], T=3), "hat", ((28, 5), (16, 3), (10, 3)), lambda *a: .84); net(p, peak(.575, .38, .17, r=1.05), "hat", ((14, 7), (8, 5), (5, 4)), lambda P, u, v, q: np.where(v < .5, 1.05, .66)); u, v = seen(f, -.60, 1.16); mark(p, f, u, v, oval(.15, .065, 12, 38), "white", 1.0, .014); p.meta = dict(edge=-52); p.save()


def straps(p, pts, rad, slot, size, off, tone=1.0, flat=.6): K = Clay(); K.add(skull(off)); cord(p, K.pull(A(*pts), 0, 25), rad, slot, size, flat, tone)


def helmet():
    """A bicycle helmet: openings for the wind, a light rim, a strap in front of the ears and under the chin."""
    p = Part("hat:helmet"); f = Lathe(dome(.58, 1.47, 1.09, .84, [(1.06, .54)]), T=3); net(p, f, "hat", ((30, 9), (16, 6), (10, 4)), grad(.6, 1.3, .84, 1.06)); net(p, Lathe([(1.05, .70), (1.12, .685), (1.145, .58), (1.11, .50), (.96, .52)], T=3), "white", ((28, 5), (16, 3), (10, 3)), lambda *a: .94)
    for d, y, a, b, t in [(0, 1.0, .072, .20, 0), *[(s * q, w, a, b, s * t) for s in (1, -1) for q, w, a, b, t in ((21, .99, .068, .19, -8), (41, .95, .06, .17, -16), (68, .90, .15, .062, -6), (96, .96, .16, .066, 0), (124, .90, .15, .062, 8), (82, 1.17, .13, .05, 0), (112, 1.17, .13, .05, 6), (152, .96, .06, .17, 10))], (180, 1.0, .068, .19, 0)]: mark(p, f, math.radians(d), f.v(y), oval(a, b, 9, t), "dark", 1.0, .010, (NEAR, MID) if abs(d) in (0, 41, 96, 180) else (NEAR,))
    half = [(.90, .50, .22), (.99, .0, .16), (.86, -.50, .22), (.52, -.90, .34)]; straps(p, [*[(-x, y, z) for x, y, z in half], (0, -1.16, .42), *half[::-1]], .036, "dark", ((5, 24), (4, 12), None), .055)
    for s in (1, -1): straps(p, [(s * .93, .48, -.42), (s * 1.0, .0, -.16), (s * .86, -.50, .20)], .032, "dark", ((5, 9), None, None), .055)
    p.meta = dict(edge=-52); p.save()


def toque():
    """A chef's hat: a high crown with pleats that opens like a cloud above."""
    def pleat(P, u, v, r): k = step(.98, 1.25, P[..., 1]); q = 1 + .040 * k * np.cos(14 * u) * step(0, .25, r); return np.stack([P[..., 0] * q, P[..., 1] + .05 * step(1.6, 2.0, P[..., 1]) * np.cos(7 * u) * step(.3, .9, r), P[..., 2] * q], -1)
    p = Part("hat:toque"); f = Lathe([(0, 2.21), (.55, 2.20), (1.02, 2.08), (1.20, 1.82), (1.08, 1.52), (.97, 1.20), (.95, .96)], T=2, warp=pleat); net(p, f, "hat", ((42, 9), (14, 6), (10, 5)), lambda P, u, v, q: lerp(.86, 1.03, step(1.0, 1.7, P[..., 1])) * (1 - (.36 * step(.2, -1, np.cos(14 * u)) * step(2.1, 1.7, P[..., 1]) if q == NEAR else .06)))
    net(p, Lathe([(.94, 1.11), (1.0, 1.10), (1.04, .84), (1.05, .60), (1.01, .53), (.93, .56)], T=2), "hat", ((28, 5), (16, 3), (10, 3)), grad(.5, .7, .88, 1.03)); p.meta = dict(edge=-52); p.save()


def wound(p, prof, w, rise, low, size, T=3, amp=.032, y0=.45):
    """Wound cloth: soft rolls of the height w. rise(u): how much higher they lie in this direction; low: whether the lower edge rises too. The rows of the net follow the rolls; between them lies a painted line."""
    top = prof[0][1]; roll = lambda y: np.sqrt(np.abs(np.sin(math.pi * (y - y0) / w)) + .01)
    def warp(P, u, v, r): y = P[..., 1]; k = 1 + amp * (roll(y) - .75) * step(.1, .5, r); return np.stack([P[..., 0] * k, y + rise(u) * lerp(low, 1, step(y0, y0 + .22, y)) * step(top - .05, top - .45, y), P[..., 2] * k], -1)
    f = Lathe(prof, T=T, warp=warp); net(p, f, "hat", size, lambda P, u, v, q: lerp(.82, 1.05, step(.5, 1.2, P[..., 1])) * (lerp(.72, 1.05, roll(np.interp(v, f.t, f.L[:, 1]))) if q == NEAR else .94), at=[f.v(y0 + k * w / 2) for k in range(1, int((top - .12 - y0) / w * 2) + 1)])
    for k in range(1, int((top - .12 - y0) / w) + 1): round_(p, f, f.v(y0 + k * w), .019, "hat", .60, .010, (NEAR, MID) if k == 2 else (NEAR,), 28)
    return f


def headwrap():
    """A wound cloth with slanting folds and thin coloured lines, tied above the forehead."""
    p = Part("hat:headwrap"); w = .27; f = wound(p, [(0, 1.62), (.35, 1.61), (.76, 1.50), (1.06, 1.24), (1.13, .94), (1.10, .68), (1.03, .47), (.95, .56)], w, lambda u: .19 * np.sin(u - .3), 0, ((30, 7), (18, 7), (11, 5)))
    for k, a, b in ((.5, -1.3, .2), (1.5, -1.0, .6), (2.5, -1.2, .3), (.5, 1.0, 2.6), (1.5, 1.3, 3.0), (2.5, 1.1, 2.7), (1.5, 3.5, 4.8), (.5, 3.2, 4.4), (2.5, 3.4, 4.6)): strip(p, f, [(a, f.v(.45 + k * w)), ((a + b) / 2, f.v(.45 + k * w)), (b, f.v(.45 + k * w))], .022, "acc", 1.0, .010, (NEAR, MID) if a < 1 and k > 1 else (NEAR,), n=8, wide_at=(.3, 1, 1, .3))
    c = f(.13, vy(f, .13, 1.40)); c = c + A(0, .02, -.02)
    for s in (-1, 1): e = ball(c + A(s * .27, .13, -.03), (.29, .20, .12), rot(0, s * 14, s * 30), lambda X, u, v, s=s: np.stack([X[..., 0], X[..., 1] * lerp(.55, 1.15, step(-1, .4, s * X[..., 0])), X[..., 2]], -1)); net(p, e, "hat", ((10, 7), (7, 4), (5, 3)), lambda P, u, v, q, s=s: (.84 if s > 0 else 1.02) * lerp(.72, 1, step(.10, .26, np.abs(P[..., 0] - c[0])))); cord(p, [c + A(s * .12, .10, .10), c + A(s * .27, .19, .13), c + A(s * .41, .27, .10)], .020, "acc", ((4, 5), None, None))
    net(p, ball(c + A(0, .02, .05), (.13, .14, .12)), "hat", ((9, 5), (6, 3), None), lambda *a: .82); p.meta = dict(edge=-46); p.save()


def turban():
    """A wound cloth: the folds rise from both sides to the middle of the forehead."""
    p = Part("hat:turban"); f = wound(p, [(0, 1.58), (.38, 1.555), (.82, 1.40), (1.11, 1.11), (1.175, .82), (1.13, .60), (1.04, .42), (.94, .44)], .205, lambda u: .19 * np.clip(np.cos(u), 0, 1) ** 2.5 - .05 * np.clip(-np.cos(u), 0, 1), .85, ((32, 7), (18, 7), (11, 5)), y0=.42)
    mark(p, f, 0, vy(f, 0, .93), [(0, -.19), (.09, -.08), (.13, .04), (.09, .17), (0, .21), (-.09, .17), (-.13, .04), (-.09, -.08)], "hat", 1.14, .032, (NEAR, MID)); p.meta = dict(edge=-46); p.save()


def browned(p, was):
    """What was added since then becomes brown: there is no brown slot, so gold and red points take turns and the thin lines mix them."""
    g, d = SLOTS.index("gold"), SLOTS.index("red")
    for q in (NEAR, MID, FAR):
        for e in p.lv[q][was[q]:]: k = np.arange(len(e["P"])) % 2; e["S"] = np.where(k == 0, g, d); e["A"] = np.where(k == 0, .66, .56)


def kufi():
    """A round cap with a flat top and a woven row of diamonds."""
    p = Part("hat:kufi"); f = Lathe([(0, 1.285), (.55, 1.275), (.85, 1.225), (.94, 1.08), (.99, .80), (1.035, .56), (1.02, .49), (.94, .51)], T=3); net(p, f, "hat", ((28, 9), (16, 6), (10, 4)), grad(.5, 1.1, .88, 1.03)); round_(p, f, f.v(1.14), .013, "hat", .78, .008, n=26)
    was = {q: len(p.lv[q]) for q in (NEAR, MID, FAR)}
    for y in (.93, .65): round_(p, f, f.v(y), .015, "gold", .64, .010, n=28)
    for i in range(14): mark(p, f, TAU * i / 14, f.v(.79), diamond(.082, .082), "gold", .64, .010, (NEAR, MID))
    browned(p, was)
    for i in range(14): u = TAU * i / 14; mark(p, f, u, f.v(.79), diamond(.034, .034), "hat", 1.0, .018)
    p.meta = dict(edge=-50); p.save()


def kerchief():
    """A cloth with dots, tied behind: a knot and two ends."""
    p = Part("hat:kerchief"); f = Lathe([(0, 1.245), (.42, 1.22), (.80, 1.11), (1.0, .90), (1.045, .64), (1.04, .49), (.95, .48)], T=4); net(p, f, "hat", ((28, 9), (16, 6), (10, 4)), grad(.5, 1.1, .82, 1.05))
    for y, n, o in ((.62, 17, 0), (.79, 16, .5), (.95, 14, 0), (1.09, 9, .5)):
        for i in range(n): mark(p, f, TAU * (i + o) / n, f.v(y), oval(.042, .042, 6), "white", 1.0, .010)
    round_(p, f, f.v(.52), .012, "white", .98, .010, n=28); k = f(math.pi, f.v(.56)); net(p, ball(k + A(0, 0, -.03), (.11, .095, .085)), "hat", ((9, 5), (6, 3), None), lambda *a: .78)
    for s, l, d in ((-1, .23, 24), (1, .27, -12)): net(p, ball(k + A(s * .10 - .02, -.24, -.07), (.12, l, .035), rot(10, 0, s * 20), lambda X, u, v: np.stack([X[..., 0] * lerp(1.25, .35, step(-.9, 1, X[..., 1])), X[..., 1], X[..., 2]], -1)), "hat", ((8, 6), (5, 4), None), lambda P, u, v, q, s=s: .84 if s < 0 else 1.0)
    p.meta = dict(edge=-46); p.save()


def party():
    """A paper cone with stripes and a pompon, held by a thin rubber band. The hair stays as it is."""
    p = Part("hat:party"); lean = lambda P, u, v, r: P + np.stack([.08 + .06 * (P[..., 1] - 1.0), 0 * r, 0 * r], -1); f = Lathe([(.015, 2.14), (.03, 2.11), (.50, 1.02), (.485, .985), (.42, 1.01)], a=1, b=1, z0=.06, T=-9, warp=lean); net(p, f, "hat", ((20, 6), (12, 4), (8, 3)), grad(1.0, 1.6, .88, 1.05))
    for y in (1.13, 1.37, 1.61, 1.84): strip(p, f, [(u, f.v(y + .10 * math.sin(u) * (2.18 - y))) for u in np.linspace(0, TAU, 13)], .042, "gold", 1.10, .008, (NEAR, MID), 20)
    for i in range(10): mark(p, f, TAU * i * .382, f.v(1.25 + .24 * (i % 3)), oval(.03, .03, 6), "white", 1.0, .010)
    puff = lambda X, u, v: X * (1 + .08 * np.cos(4 * u) * np.sin(4 * math.pi * v))[..., None]; net(p, ball(f(0, 0) + A(0, .03, 0), .135, None, puff), "gold", ((10, 6), (7, 4), (5, 3)), lambda P, u, v, q: lerp(.82, 1.12, step(2.02, 2.22, P[..., 1])))
    half = [(.43, .99, .20), (.80, .66, .42), (.93, .10, .36), (.84, -.45, .36), (.50, -.90, .40)]; straps(p, [*[(-x + (.16 if i == 0 else 0), y, z) for i, (x, y, z) in enumerate(half)], (0, -1.15, .44), *half[::-1]], .018, "white", ((4, 28), None, None), .075); p.meta = dict(edge=-200, stand=1); p.save()


def wizard():
    """A pointed hat whose tip bends over, a wide brim, a dark ribbon with a buckle, stars and a moon."""
    p = Part("hat:wizard"); T = 3; d, e = A(.88, 0, -.47), A(.47, 0, .88); C = curve([(s, y, 0) for s, y in ((.86, 2.33), (.76, 2.44), (.52, 2.44), (.27, 2.22), (.05, 1.80), (-.03, 1.22), (0, .60))], 300); D = np.gradient(C, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True); t = np.linspace(0, 1, 300); R = np.interp(t, np.linspace(0, 1, 7), (.012, .085, .17, .28, .42, .67, 1.0))
    def cone(u, v):
        i = lambda x: np.interp(v, t, x); s, y, a, b, r = i(C[:, 0]), i(C[:, 1]), i(D[:, 0]), i(D[:, 1]), i(R); r = r * (1 + .025 * np.sin(v * 34) * step(.2, .4, v) * step(.95, .7, v)); q = u - math.atan2(d[0], d[2]); n = np.stack([-b * d[0], a, -b * d[2]], -1); return tilt(np.stack([s * d[0], y, s * d[2] - .03], -1) + (r * np.cos(q))[..., None] * n * A(.97, 1, 1) + (r * np.sin(q))[..., None] * e * A(.97, 1, 1) * -1, T)
    f = Fn(cone); net(p, f, "hat", ((26, 14), (14, 8), (9, 7)), lambda P, u, v, q: lerp(.82, 1.06, step(.7, 1.6, P[..., 1])) * (1 - .10 * (.5 + .5 * np.sin(v * 34 + 1.6)) * step(.2, .4, v)))
    wave = lambda P, u, v, r: np.stack([P[..., 0], P[..., 1] + .06 * np.clip(r - 1, 0, 1) * np.cos(2 * u + 1) + .04 * np.clip(r - 1, 0, 1) * np.sin(3 * u), P[..., 2]], -1)
    b = Lathe([(.96, .645), (1.2, .605), (1.60, .56), (1.645, .54), (1.615, .515), (1.2, .555), (.93, .58)], T=T, warp=wave); net(p, b, "hat", ((36, 7), (20, 5), (13, 4)), lambda P, u, v, q: np.where(v > .53, .58, lerp(.84, 1.06, step(.05, .45, v)))); g = ribbon(p, .64, .85, 1.03, T, "hat", .50)
    mark(p, g, 0, .5, [(-.135, -.105), (-.135, .105), (.135, .105), (.135, -.105)], "gold", 1.0, .014, (NEAR, MID)); mark(p, g, 0, .5, [(-.08, -.055), (-.08, .055), (.08, .055), (.08, -.055)], "hat", .50, .024, (NEAR, MID))
    for x, y, r in ((-.42, 1.14, .125), (.30, 1.34, .095), (-.08, 1.62, .075), (.56, 1.0, .075), (.02, .98, .065)): u, v = seen(f, x, y); mark(p, f, u, v, star(r), "gold", 1.05, .012)
    for deg, y, r in ((95, 1.25, .11), (150, 1.05, .09), (190, 1.45, .10), (235, 1.10, .11), (275, 1.40, .08)): u = math.radians(deg); mark(p, f, u, vy(f, u, y), star(r), "gold", 1.05, .012)
    u, v = seen(f, .10, 1.92); mark(p, f, u, v, oval(.09, .09, 12), "gold", 1.05, .010); u, v = seen(f, .143, 1.945); mark(p, f, u, v, oval(.078, .078, 12), "hat", 1.0, .020); p.meta = dict(edge=-56); p.save()


def hood():
    """A soft hood: open in front from above the forehead to the throat, two cords."""
    p = Part("hat:hood"); S = skull(.24); C = Clay(); C.add(Prim(lambda x, y, z: smax(S(x, y, z), -.95 - y, .2), (-1.4, -1.2, -1.5), (1.4, 1.45, 1.3))); C.add(ell((0, .15, -.62), (1.02, 1.05, .84)), .2); C.add(ell((0, -.80, -.45), (.98, .72, .74)), .2); C.add(ell((0, -1.35, -.14), (.96, .50, .80)), .2); C.add(ell((0, -1.62, -.20), (1.10, .34, .86)), .16)
    Yh, Zh = A(-1.62, -1.50, -1.40, -1.28, -1.12, -.85, -.4, .1, .45, .68, .80, .92, 1.4), A(1.6, 1.4, .72, .42, .24, .10, .02, .12, .44, .74, .92, 1.3, 1.6); cut = Prim(lambda x, y, z: np.interp(y, Yh, Zh) - z, (-1.6, -1.5, 0), (1.6, 1.4, 1.6))
    throat = ell((0, -1.06, .42), (.60, .46, .82)); v = Vox((-1.5, -2.15, -1.7), (1.5, 1.6, 1.3), .036).clay(C); v.cut(cut, .06); v.cut(throat, .06); v.cut(Prim(lambda x, y, z: smax(y + 1.60, z + .25, .1), (-1.5, -2.2, -1.7), (1.5, -1.5, -.2)), .10); I_ = skull(.09)
    half = [(.38, .77), (.76, .56), (1.04, .18), (1.10, -.30), (.98, -.78), (.66, -1.14), (.26, -1.40)]; q = lambda s: [A(s * x, y, float(np.interp(y, Yh, Zh)) - .02) for x, y in half]; ring = [A(0, .82, .98), *q(1), A(0, -1.47, .80), *q(-1)[::-1], A(0, .82, .98)];
    v.add(tube(curve([w * A(1.05, 1, 1) - A(0, 0, .10) for w in ring], 40), .12), .08); v.smooth(2)  # the hem is one piece with the cloth
    p.form(v, "hat", (820, 330, 130), relax=2, dirt=.45, tone=lambda P: lerp(.82, 1.05, step(-1.6, .9, P[:, 1])) * lerp(.42, 1, np.maximum(step(.0, .10, I_(*P.T)), step(.0, .15, np.interp(P[:, 1], Yh, Zh) - .12 - P[:, 2]))))
    cord(p, ring, .085, "hat", ((5, 26), (4, 14), (3, 9)), tone=.88)
    for s in (-1, 1): cord(p, [(s * .15, -1.44, .78), (s * .20, -1.68, .84), (s * .17, -1.95, .80)], .026, "white", ((5, 7), (4, 4), None)); net(p, ball((s * .17, -1.97, .80), (.04, .055, .04)), "white", ((6, 4), None, None), lambda *a: .9)
    p.meta = dict(edge=300, ears=1); p.save()


if __name__ == "__main__":
    t = __import__("time").time()
    for a in sys.argv[sys.argv.index("--") + 1:]:
        try: globals()[a](); print(a, round(__import__("time").time() - t), "s")
        except Exception: print("FAILED", a); __import__("traceback").print_exc()
