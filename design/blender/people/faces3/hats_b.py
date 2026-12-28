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
        n, m = s; V = np.array(sorted(set(steps(f, m, rng)) | set(at or []))) if q == NEAR and at else steps(f, m, rng); u = np.linspace(f.u[0], f.u[1], n + 1); U, W_ = np.meshgrid(u, V, indexing="ij"); P = f(U, W_); N = normals(f, U, W_); m = len(V)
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
    c, r = A(*c), A(*r) * np.ones(3)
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
    u, v = seen(f, 0, .97); mark(p, f, u, v, oval(.145, .145, 16), "white", .98, .012, (NEAR, MID)); mark(p, f, u, v, star(.10), "hat", 1.0, .020); p.meta = dict(edge=-52); p.save()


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
    face = Shape2(both([(0, .60), (.36, .52), (.76, .26), (.885, -.14), (.83, -.52), (.62, -.86), (.30, -1.06), (0, -1.125)])); deep_ = skull(-.16)
    hole = Prim(lambda x, y, z: smax(smax(np.broadcast_to(face(x, y), np.broadcast_shapes(np.shape(x), np.shape(y), np.shape(z))), -deep_(x, y, z), .02), .05 - z, .03), (-1, -1.2, 0), (1, .7, 1.4))
    v = Vox((-1.45, -2.25, -1.55), (1.45, 1.4, 1.2), .036).clay(C); v.cut(hole, .035); v.smooth(1)
    p.form(v, "hat", (1350, 480, 170), relax=2, dirt=.55, tone=lambda P: lerp(.80, 1.05, step(-1.9, .9, P[:, 1])), keep=lambda P: np.exp(-(face(P[:, 0], P[:, 1]) / .07) ** 2) * (P[:, 2] > 0) * .5)
    E = [(x * 1.05, y) for x, y in both([(0, .60), (.36, .52), (.76, .26), (.885, -.14), (.83, -.52), (.62, -.86), (.30, -1.06), (0, -1.125)])]; q = C.on(np.array([x for x, _ in E]), np.array([y for _, y in E]), -.034); cord(p, [*q, q[0]], .056, "hat", ((5, 34), (3, 18), None), tone=.62)  # the under-scarf: a darker rim
    line = lambda L: C.on(np.array([a for a, _ in L], float), np.array([b for _, b in L], float)); p.ribbons(C, [line([(.10, 1.16), (-.42, 1.0), (-.84, .52), (-.98, -.1)]), line([(.22, 1.14), (.66, .92), (.94, .42)]), line([(-.80, -.62), (-.60, -1.04), (-.1, -1.26), (.44, -1.18), (.76, -.90)])], .022, "hat", off=.010, seg=9, tone=.84, wide_at=(.1, 1, .9, .1)); p.meta = dict(edge=300, ears=1); p.save()


if __name__ == "__main__":
    t = __import__("time").time()
    for a in sys.argv[sys.argv.index("--") + 1:]: globals()[a](); print(a, round(__import__("time").time() - t), "s")
