# Sculpting kit. Everything is a distance field ("clay") that is added, cut and smoothed, then turned into a mesh.
# Measures: x = right in the picture, y = up, z = towards the viewer. Head: middle 0, crown about 1.1, chin about -1.1 (the drawn cast's units / 100).
import bpy, math
import numpy as np
import openvdb
F = np.float32
A = lambda *v: np.array(v, float)


def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def smax(a, b, k): return -smin(-a, -b, k)
def step(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t


def rot(ax=0, ay=0, az=0):
    """Turn in degrees: about x (nod), y (shake), z (tilt)."""
    ax, ay, az = (math.radians(v) for v in (ax, ay, az)); c, s = math.cos, math.sin
    X = np.array([[1, 0, 0], [0, c(ax), -s(ax)], [0, s(ax), c(ax)]]); Y = np.array([[c(ay), 0, s(ay)], [0, 1, 0], [-s(ay), 0, c(ay)]]); Z = np.array([[c(az), -s(az), 0], [s(az), c(az), 0], [0, 0, 1]])
    return Z @ Y @ X


class Prim:
    """One lump of clay: f(x, y, z) -> distance, and the box that holds it."""
    def __init__(s, f, lo, hi): s.f, s.lo, s.hi = f, np.array(lo, float), np.array(hi, float)
    def __call__(s, x, y, z): return s.f(x, y, z)


def ell(c, r, R=None):
    c = np.array(c, float); r = np.array(r, float); m = float(r.min())
    def f(x, y, z):
        p = (x - c[0], y - c[1], z - c[2])
        if R is not None: p = tuple(R[0, i] * p[0] + R[1, i] * p[1] + R[2, i] * p[2] for i in range(3))
        a = (p[0] / r[0]) ** 2 + (p[1] / r[1]) ** 2 + (p[2] / r[2]) ** 2; b = (p[0] / r[0] ** 2) ** 2 + (p[1] / r[1] ** 2) ** 2 + (p[2] / r[2] ** 2) ** 2
        k0 = np.sqrt(a); return np.where(k0 < .02, -m, k0 * (k0 - 1) / np.sqrt(np.maximum(b, 1e-9)))
    e = r if R is None else np.sqrt(((R * r) ** 2).sum(axis=1)); return Prim(f, c - e, c + e)


def box(c, r, rnd=.02, R=None):
    c = np.array(c, float); r = np.array(r, float) - rnd
    def f(x, y, z):
        p = (x - c[0], y - c[1], z - c[2])
        if R is not None: p = tuple(R[0, i] * p[0] + R[1, i] * p[1] + R[2, i] * p[2] for i in range(3))
        q = [np.abs(p[i]) - r[i] for i in range(3)]; return np.sqrt(sum(np.maximum(v, 0) ** 2 for v in q)) + np.minimum(np.maximum(q[0], np.maximum(q[1], q[2])), 0) - rnd
    e = np.full(3, np.linalg.norm(r) + rnd); return Prim(f, c - e, c + e)


def curve(pts, n=16):
    """A smooth line through the points."""
    P = np.array(pts, float)
    if len(P) == 2: return P[0] + (P[1] - P[0]) * np.linspace(0, 1, n)[:, None]
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for t in np.linspace(0, len(P) - 1, n):
        i = min(int(t), len(P) - 2); u = t - i; a, b, c, d = Q[i:i + 4]
        out.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(out)


def tube(pts, rad, flat=1.0, nrm=None, power=2.0):
    """A bent, tapering form. flat < 1: thinner in the direction nrm (one vector, or one for each point). power > 2: squarer cross-section."""
    P = np.array(pts, float); n = len(P); r = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(rad)), rad) if np.ndim(rad) else np.full(n, float(rad))
    N = None if nrm is None else np.broadcast_to(np.array(nrm, float), (n, 3))
    def f(x, y, z):
        d = None
        for i in range(n - 1):
            a, v = P[i], P[i + 1] - P[i]; l2 = float(v @ v) + 1e-12; w = (x - a[0], y - a[1], z - a[2]); t = np.clip((w[0] * v[0] + w[1] * v[1] + w[2] * v[2]) / l2, 0, 1)
            q = [w[j] - t * v[j] for j in range(3)]; R = r[i] + (r[i + 1] - r[i]) * t
            if N is None or flat == 1: e = np.sqrt(q[0] ** 2 + q[1] ** 2 + q[2] ** 2) - R
            else:
                m = N[i] - v * (N[i] @ v) / l2; m = m / (np.linalg.norm(m) + 1e-9); h = q[0] * m[0] + q[1] * m[1] + q[2] * m[2]; s2 = q[0] ** 2 + q[1] ** 2 + q[2] ** 2 - h * h; s2 = np.maximum(s2, 0)
                if power == 2: k = np.sqrt(s2 + (h / flat) ** 2)
                else: k = (np.sqrt(s2) ** power + np.abs(h / flat) ** power) ** (1 / power)
                g = np.sqrt(s2 + (h / flat ** 2) ** 2) / np.maximum(np.sqrt(s2 + (h / flat) ** 2), 1e-6); e = (k - R) / np.maximum(g, 1)
            d = e if d is None else np.minimum(d, e)
        return d
    m = r.max(); return Prim(f, P.min(axis=0) - m, P.max(axis=0) + m)


class Clay:
    """A sum of lumps that can be asked for its distance anywhere."""
    def __init__(s): s.p = []
    def add(s, q, k=.1): s.p.append((q, k, 0)); return s
    def cut(s, q, k=.03): s.p.append((q, k, 1)); return s
    def __call__(s, x, y, z):
        d = None
        for q, k, m in s.p: e = q(x, y, z); d = e if d is None else smax(d, -e, k) if m else smin(d, e, k)
        return d
    def front(s, x, y, z0=1.8):
        """How far forward the surface lies at (x, y)."""
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); z = np.full(x.shape, float(z0))
        for _ in range(90): z = z - np.clip(s(x, y, z), -.2, .2) * .8
        return z
    def on(s, x, y, off=0.0):
        """Points on the front of the surface."""
        z = s.front(x, y); p = np.stack([np.broadcast_to(x, z.shape), np.broadcast_to(y, z.shape), z], -1).astype(float); return p + s.normal(p) * off if off else p
    def normal(s, p, e=.01):
        p = np.asarray(p, float); g = np.stack([s(*np.moveaxis(p + d, -1, 0)) - s(*np.moveaxis(p - d, -1, 0)) for d in np.eye(3) * e], -1); return g / (np.linalg.norm(g, axis=-1, keepdims=True) + 1e-9)
    def pull(s, p, off=0.0, n=12):
        """Moves points onto the surface (+ off outside it)."""
        p = np.array(p, float)
        for _ in range(n): p = p - s.normal(p) * np.clip(s(*np.moveaxis(p, -1, 0)) - off, -.3, .3)[..., None]
        return p


class Vox:
    """The grid in which clay becomes a mesh."""
    def __init__(s, lo, hi, h, locks=False):
        s.lo = np.array(lo, float); s.h = h; n = np.ceil((np.array(hi, float) - s.lo) / h).astype(int) + 1; s.n = n
        s.ax = [(s.lo[i] + h * np.arange(n[i])).astype(F) for i in range(3)]; s.d = np.full(n, 9, F); s.locks = locks; s.count = 0
        if locks: s.d1 = np.full(n, 9, F); s.d2 = np.full(n, 9, F); s.id = np.zeros(n, F)
    def _sl(s, q, m):
        a = np.clip(np.floor((q.lo - m - s.lo) / s.h).astype(int), 0, s.n); b = np.clip(np.ceil((q.hi + m - s.lo) / s.h).astype(int) + 1, 0, s.n)
        return tuple(slice(i, j) for i, j in zip(a, b))
    def at(s, q, m):
        sl = s._sl(q, m)
        if any(v.stop <= v.start for v in sl): return sl, None
        return sl, q(s.ax[0][sl[0]][:, None, None], s.ax[1][sl[1]][None, :, None], s.ax[2][sl[2]][None, None, :]).astype(F)
    def add(s, q, k=.05, tone=None):
        sl, e = s.at(q, k + 3 * s.h)
        if e is None: return s
        s.d[sl] = smin(s.d[sl], e, k)
        if s.locks:
            s.count += 1; c = s.count if tone is None else tone; a, b = s.d1[sl], s.d2[sl]; w = e < a; s.d2[sl] = np.where(w, a, np.minimum(b, e)); s.d1[sl] = np.where(w, e, a); s.id[sl] = np.where(w, c, s.id[sl])
        return s
    def cut(s, q, k=.03):
        sl, e = s.at(q, k + 3 * s.h)
        if e is not None: s.d[sl] = smax(s.d[sl], -e, k)
        return s
    def clay(s, c):
        for q, k, m in c.p:       # each lump only where it can matter
            sl, e = s.at(q, k + .16)
            if e is not None: s.d[sl] = smax(s.d[sl], -e, k) if m else smin(s.d[sl], e, k)
        return s
    def field(s, f): return f(s.ax[0][:, None, None], s.ax[1][None, :, None], s.ax[2][None, None, :])
    def smooth(s, n=1):
        for _ in range(n):
            for a in range(3): d = s.d; t = d.copy(); m = [slice(None)] * 3; l, r = m.copy(), m.copy(); m[a] = slice(1, -1); l[a] = slice(0, -2); r[a] = slice(2, None); t[tuple(m)] = d[tuple(m)] * .5 + (d[tuple(l)] + d[tuple(r)]) * .25; s.d = t
        return s
    def sample(s, arr, P):
        q = (np.asarray(P) - s.lo) / s.h; i = np.clip(np.floor(q).astype(int), 0, s.n - 2); f = np.clip(q - i, 0, 1); out = 0
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1): out = out + arr[i[:, 0] + a, i[:, 1] + b, i[:, 2] + c] * np.abs(1 - a - f[:, 0]) * np.abs(1 - b - f[:, 1]) * np.abs(1 - c - f[:, 2])
        return out
    def nearest(s, arr, P): i = np.clip(np.round((np.asarray(P) - s.lo) / s.h).astype(int), 0, s.n - 1); return arr[i[:, 0], i[:, 1], i[:, 2]]
    def mesh(s):
        b = 4 * s.h; g = openvdb.FloatGrid(b); g.copyFromArray(np.clip(s.d, -b, b)); p, t, q = g.convertToPolygons(0.0, 0.0); return Mesh(p * s.h + s.lo, q, t, s)


class Mesh:
    def __init__(s, P, Q, T=None, vox=None):
        s.P = np.asarray(P, float); s.Q = np.asarray(Q, int).reshape(-1, 4); s.T = np.asarray(T if T is not None else [], int).reshape(-1, 3); s.vox = vox; s.C = None
        a, b, c, d = (s.P[s.Q[:, i]] for i in range(4)) if len(s.Q) else (np.zeros((1, 3)),) * 4; v = (np.cross(b - a, c - a) * a).sum() + (np.cross(c - a, d - a) * a).sum()
        if len(s.T): a, b, c = (s.P[s.T[:, i]] for i in range(3)); v += (np.cross(b - a, c - a) * a).sum()
        if v < 0 and vox is not None: s.Q = s.Q[:, ::-1]; s.T = s.T[:, ::-1]
    @property
    def N(s):
        n = np.zeros_like(s.P)
        for f in (s.Q, s.T):
            if not len(f): continue
            p = s.P[f]; m = np.cross(p[:, 2] - p[:, 0], p[:, -1] - p[:, 1]) if f.shape[1] == 4 else np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
            for i in range(f.shape[1]):
                for a in range(3): n[:, a] += np.bincount(f[:, i], m[:, a], len(n))
        return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
    def tone(s, c):
        """Colour of every point: one colour, or an array."""
        s.C = np.broadcast_to(np.asarray(c, float), (len(s.P), 3)).copy(); return s
    def mix(s, c, w): w = np.clip(np.asarray(w, float), 0, 1)[:, None]; s.C = s.C * (1 - w) + np.asarray(c, float) * w; return s
    def relax(s, n=1, k=.5):
        e = np.vstack([s.Q[:, [0, 1]], s.Q[:, [1, 2]], s.Q[:, [2, 3]], s.Q[:, [3, 0]]] + ([s.T[:, [0, 1]], s.T[:, [1, 2]], s.T[:, [2, 0]]] if len(s.T) else [])); e = np.vstack([e, e[:, ::-1]]); m = np.bincount(e[:, 0], minlength=len(s.P)).clip(1)
        for _ in range(n): s.P = s.P + (np.stack([np.bincount(e[:, 0], s.P[e[:, 1], a], len(s.P)) for a in range(3)], 1) / m[:, None] - s.P) * k
        return s
    def spread(s, v, n=4):
        e = np.vstack([s.Q[:, [0, 1]], s.Q[:, [1, 2]], s.Q[:, [2, 3]], s.Q[:, [3, 0]]]); e = np.vstack([e, e[:, ::-1]]); m = np.bincount(e[:, 0], minlength=len(s.P)).clip(1)
        for _ in range(n): v = v * .5 + .5 * np.bincount(e[:, 0], v[e[:, 1]], len(s.P)) / m
        return v
    def crease(s, n=2):
        """> 0 in hollows, < 0 on edges (about -1 .. 1)."""
        e = np.vstack([s.Q[:, [0, 1]], s.Q[:, [1, 2]], s.Q[:, [2, 3]], s.Q[:, [3, 0]]]); e = np.vstack([e, e[:, ::-1]]); m = np.bincount(e[:, 0], minlength=len(s.P)).clip(1)
        a = np.stack([np.bincount(e[:, 0], s.P[e[:, 1], k], len(s.P)) for k in range(3)], 1) / m[:, None] - s.P; return s.spread((a * s.N).sum(1) / s.vox.h * 6, n)
    def carve(s, seeds, amount=1.0, stretch=None, turns=40, nw=.22):
        """Flat facets, as cut with a knife: the surface is divided into patches (one for each seed), every patch gets one direction, and the points move until the patches are flat. Edges stay closed and crisp."""
        from mathutils.kdtree import KDTree
        N = s.N; m = np.ones(3) if stretch is None else np.asarray(stretch, float); S = np.asarray(seeds, float); S = np.hstack([S[:, :3] * m, S[:, 3:] * nw]); s.facet = np.zeros(len(s.P), int)
        if len(S) < 3: return s
        for a in range(0, len(s.P), 20000): Q = np.hstack([s.P[a:a + 20000] * m, N[a:a + 20000] * nw]); s.facet[a:a + 20000] = ((Q ** 2).sum(1)[:, None] + (S ** 2).sum(1)[None] - 2 * Q @ S.T).argmin(1)
        F_ = [f for f in (s.Q, s.T) if len(f)]; am = np.full(len(s.P), float(amount)) if np.ndim(amount) == 0 else np.asarray(amount); T = []
        cn = np.stack([np.bincount(s.facet, N[:, a], len(S)) for a in range(3)], 1); cn /= np.linalg.norm(cn, axis=1, keepdims=True) + 1e-9
        for f in F_: p = s.P[f]; n0 = np.cross(p[:, 2] - p[:, 0], p[:, -1] - p[:, 1]) if f.shape[1] == 4 else np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); n0 /= np.linalg.norm(n0, axis=1, keepdims=True) + 1e-12; g = np.median(s.facet[f], axis=1).astype(int); g = np.where((s.facet[f] == g[:, None]).any(1), g, s.facet[f[:, 0]]); w = am[f].mean(1)[:, None]; n1 = n0 * (1 - w) + cn[g] * w; T.append(n1 / (np.linalg.norm(n1, axis=1, keepdims=True) + 1e-12))
        val = sum(np.bincount(f.ravel(), minlength=len(s.P)) for f in F_).clip(1); move = np.clip(am * 3, 0, 1)
        for _ in range(turns):
            D = np.zeros_like(s.P)
            for f, n in zip(F_, T):
                c = s.P[f].mean(1)
                for k in range(f.shape[1]):
                    q = ((c - s.P[f[:, k]]) * n).sum(1)
                    for a in range(3): D[:, a] += np.bincount(f[:, k], q * n[:, a], len(s.P))
            s.P = s.P + D / val[:, None] * move[:, None]
        return s.relax(1, .25)
    def seeds(s, gap, seed=1, where=None, m=None):
        """Points spread evenly over the surface."""
        r = np.random.default_rng(seed); j = r.permutation(len(s.P))[:5000]; P = np.hstack([s.P[j], s.N[j]])
        if where is not None: P = P[where(P)]
        m = np.ones(3) if m is None else np.asarray(m, float); Q = (P[:, :3] + P[:, 3:] * .10) * m; keep = np.ones(len(P), bool); out = []
        for i in range(len(P)):
            if keep[i]: out.append(i); keep &= ((Q - Q[i]) ** 2).sum(1) > gap * gap
        return P[out]


