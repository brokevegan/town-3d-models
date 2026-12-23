# Town people, part 1: a small modelling kit for scripts (runs inside Blender's Python: numpy + mathutils).
# Units: "body units": the chin of a grown-up is 5.2 above the ground. Heads are described 1.0 high and shown at 0.867,
# so a grown-up is 7 heads tall (6.07 body units) and a child about 5. App frame: x = the figure's left, y up, z forward.
# A Mesh keeps, per vertex, its position and bone weights; per face, a colour slot, a tone and a region name.
import math, json, struct, os, zlib
import numpy as np
try:
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
except ImportError: Vector = BVHTree = None  # plain Python: fine for everything except contact shadows and fit checks

BONES = ["root", "hips", "spine", "chest", "neck", "head", "tail"]
for s in "LR": BONES += ["clav" + s, "arm" + s, "fore" + s, "hand" + s, "thumb" + s, "indx" + s, "indt" + s, "fing" + s, "tip" + s]
for s in "LR": BONES += ["leg" + s, "shin" + s, "foot" + s, "toe" + s]
BI = {b: i for i, b in enumerate(BONES)}
NB = len(BONES)
PARENT = {"root": None, "hips": "root", "spine": "hips", "chest": "spine", "neck": "chest", "head": "neck", "tail": "head"}
for s in "LR":
    PARENT.update({"clav" + s: "chest", "arm" + s: "clav" + s, "fore" + s: "arm" + s, "hand" + s: "fore" + s, "thumb" + s: "hand" + s, "indx" + s: "hand" + s, "indt" + s: "indx" + s, "fing" + s: "hand" + s, "tip" + s: "fing" + s,
                   "leg" + s: "hips", "shin" + s: "leg" + s, "foot" + s: "shin" + s, "toe" + s: "foot" + s})
V3 = lambda *a: np.array(a, dtype=float)
unit = lambda v: v / (np.linalg.norm(v) or 1.0)
ARM_DIR = unit(V3(1, -1, 0))
CHIN = 5.2                             # height of the chin of a grown-up; the head is described from there (chin 0, crown 1)
# The skeleton at rest (measured on the average grown-up of mh.py): arms straight at 45 degrees, legs upright. Clips depend only on this.
J = {"root": V3(0, 0, 0), "hips": V3(0, 3.379, -.037), "spine": V3(0, 3.837, -.115), "chest": V3(0, 4.073, -.110), "neck": V3(0, 5.110, -.063), "head": V3(0, 5.440, .040), "tail": V3(0, 5.70, -.24)}
SH = V3(.598, 4.806, -.011)
UPPER, FORE = .868, .862
for s, k in (("L", 1), ("R", -1)):
    m = V3(k, 1, 1); w = SH + ARM_DIR * (UPPER + FORE)
    J.update({"clav" + s: V3(.082, 4.881, -.003) * m, "arm" + s: SH * m, "fore" + s: (SH + ARM_DIR * UPPER) * m, "hand" + s: w * m, "thumb" + s: V3(1.907, 3.482, .076) * m, "indx" + s: V3(2.070, 3.313, .082) * m, "indt" + s: V3(2.109, 3.230, .074) * m,
              "fing" + s: V3(2.079, 3.326, -.011) * m, "tip" + s: V3(2.123, 3.214, -.025) * m, "leg" + s: V3(.361, 3.350, -.065) * m, "shin" + s: V3(.361, 1.847, -.009) * m, "foot" + s: V3(.361, .246, -.005) * m, "toe" + s: V3(.403, .050, .410) * m})
# Clothes, folds and skin zones are cut on "pattern" heights, which mean the same place on every body:
#   ankle .27, knee 1.64, crotch 2.84, waistband 3.46, waist 3.62, chest 4.30, armhole 4.30-4.72, foot of the neck 4.85, under the chin 5.20
# and on distances along the arm: elbow 1.10, wrist 2.02. up/dn turn a pattern height into the body's and back, ua/da the same along the arm.
_PAT = np.array([(-1, -1), (0, 0), (0.27, 0.250), (1.64, 1.848), (2.84, 2.965), (3.1, 3.215), (3.46, 3.705), (3.62, 3.922), (4.08, 4.249), (4.3, 4.484), (4.72, 4.906), (4.85, 4.997), (4.92, 5.042), (5.02, 5.096), (5.2, 5.200), (7, 7)]); _PAR = np.array([(-1, -1), (0, 0), (1.10, UPPER), (2.02, UPPER + FORE), (3, UPPER + FORE + .98)])
up = lambda y: float(np.interp(y, _PAT[:, 0], _PAT[:, 1])); dn = lambda y: float(np.interp(y, _PAT[:, 1], _PAT[:, 0])); ua = lambda d: float(np.interp(d, _PAR[:, 0], _PAR[:, 1])); da = lambda d: float(np.interp(d, _PAR[:, 1], _PAR[:, 0]))
# The foot: the line through the middle of the sole (x per z) and its half width, for shoes.
FOOT = np.array([(-.21, .365, .060), (-.12, .381, .085), (-.04, .390, .107), (.04, .396, .118), (.20, .414, .136), (.36, .408, .160), (.52, .410, .152), (.60, .393, .121), (.69, .356, .055)]); foot_x = lambda z: np.interp(z, FOOT[:, 0], FOOT[:, 1])

def smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))) if a != b else float(x >= a)
    return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t
def gauss(x, s): return math.exp(-(x / s) ** 2)

def table(rows):
    """Smooth interpolation (monotone cubic) through rows (t, a, b, c …) sorted by t."""
    R = np.array(sorted(rows), dtype=float); T, Y = R[:, 0], R[:, 1:]
    h = np.diff(T)[:, None]; d = np.diff(Y, axis=0) / h
    m = np.zeros_like(Y); m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(T) - 1):
        a, b = d[i - 1], d[i]; ok = a * b > 0
        m[i] = np.where(ok, 2 * a * b / np.where(ok, a + b, 1), 0)
    def f(t):
        t = min(max(t, T[0]), T[-1]); i = int(min(max(np.searchsorted(T, t) - 1, 0), len(T) - 2))
        H = T[i + 1] - T[i]; s = (t - T[i]) / H; s2, s3 = s * s, s * s * s
        return (2 * s3 - 3 * s2 + 1) * Y[i] + (s3 - 2 * s2 + s) * H * m[i] + (-2 * s3 + 3 * s2) * Y[i + 1] + (s3 - s2) * H * m[i + 1]
    return f

def W(**k):
    a = np.zeros(NB)
    for b, v in k.items(): a[BI[b]] = v
    return a
def wmix(a, b, t): return a * (1 - t) + b * t

class Mesh:
    def __init__(s): s.v, s.w, s.f, s.a, s.sharp = [], [], [], [], set()
    def vert(s, p, w=None):
        s.v.append(np.array(p, dtype=float)); s.w.append(w if isinstance(w, np.ndarray) else W(**{w: 1}) if isinstance(w, str) else np.zeros(NB)); return len(s.v) - 1
    def face(s, idx, slot="skin", tone=1.0, reg=""):
        idx = [i for k, i in enumerate(idx) if i != idx[k - 1]]
        if len(idx) >= 3: s.f.append(tuple(idx)); s.a.append((slot, tone, reg))
    def ring(s, pts, w): return [s.vert(p, w[i] if isinstance(w, list) else w) for i, p in enumerate(pts)]
    def bridge(s, a, b, closed=True, **k):
        n = len(a)
        for i in range(n if closed else n - 1):
            j = (i + 1) % n; s.face((a[i], a[j], b[j], b[i]), **k)
    def cap(s, r, lift=0.0, **k):
        c = np.mean([s.v[i] for i in r], axis=0); q = [s.v[i] for i in r]
        nrm = unit(sum((np.cross(q[i] - c, q[(i + 1) % len(q)] - c) for i in range(len(q))), V3(0, 0, 0)))
        cv = s.vert(c + nrm * lift, np.mean([s.w[i] for i in r], axis=0))
        for i in range(len(r)): s.face((r[i], r[(i + 1) % len(r)], cv), **k)
        return cv
    def crease(s, ring, closed=True):
        for i in range(len(ring) if closed else len(ring) - 1): s.sharp.add(frozenset((ring[i], ring[(i + 1) % len(ring)])))
    def add(s, o):
        n = len(s.v); s.v += [p.copy() for p in o.v]; s.w += [w.copy() for w in o.w]
        s.f += [tuple(i + n for i in f) for f in o.f]; s.a += list(o.a); s.sharp |= {frozenset(i + n for i in e) for e in o.sharp}; return s
    def copy(s): return Mesh().add(s)
    def mirror(s):
        o = s.copy(); perm = [BI[b[:-1] + {"L": "R", "R": "L"}[b[-1]]] if b[-1] in "LR" and b[:-1] else i for i, b in enumerate(BONES)]
        o.v = [p * V3(-1, 1, 1) for p in o.v]; o.w = [w[perm] for w in o.w]; o.f = [tuple(reversed(f)) for f in o.f]; return o
    def both(s): return s.copy().add(s.mirror())
    def map(s, fn): s.v = [np.array(fn(p), dtype=float) for p in s.v]; return s
    def paint(s, fn):
        """fn(face centre, attr) -> attr"""
        s.a = [fn(np.mean([s.v[i] for i in f], axis=0), a) for f, a in zip(s.f, s.a)]; return s
    def bone(s, b):
        w = W(**{b: 1}); s.w = [w.copy() for _ in s.v]; return s
    def weigh(s, fn): s.w = [fn(p) for p in s.v]; return s
    def orient(s):
        """Every connected piece faces outward."""
        parent = list(range(len(s.v)))
        def find(i):
            while parent[i] != i: parent[i] = parent[parent[i]]; i = parent[i]
            return i
        for f in s.f:
            for i in f[1:]: parent[find(f[0])] = find(i)
        groups = {}
        for k, f in enumerate(s.f): groups.setdefault(find(f[0]), []).append(k)
        for ks in groups.values():
            c = np.mean([s.v[i] for k in ks for i in s.f[k]], axis=0); vol = 0
            for k in ks:
                p = [s.v[i] - c for i in s.f[k]]
                for i in range(1, len(p) - 1): vol += np.dot(p[0], np.cross(p[i], p[i + 1]))
            if vol < 0:
                for k in ks: s.f[k] = tuple(reversed(s.f[k]))
        return s
    def subdiv(s, n=1):
        """Catmull-Clark; open edges and creased edges stay sharp curves."""
        m = s
        for _ in range(n): m = m._cc()
        return m
    def _cc(s):
        X = np.hstack([np.array(s.v), np.array(s.w)]); n = len(X)
        fp = np.array([X[list(f)].mean(axis=0) for f in s.f]); E = {}
        for k, f in enumerate(s.f):
            for i in range(len(f)): E.setdefault(frozenset((f[i], f[(i + 1) % len(f)])), []).append(k)
        eid, ep, hard, vE, vH = {}, [], [], [[] for _ in range(n)], [[] for _ in range(n)]
        for e, fs in E.items():
            a, b = tuple(e); mid = (X[a] + X[b]) / 2; h = len(fs) != 2 or e in s.sharp
            eid[e] = len(ep); ep.append(mid if h else (X[a] + X[b] + fp[fs[0]] + fp[fs[1]]) / 4); hard.append(h)
            for v, o in ((a, b), (b, a)): vE[v].append(mid); (vH[v].append(o) if h else None)
        vF = [[] for _ in range(n)]
        for k, f in enumerate(s.f):
            for i in f: vF[i].append(k)
        nv = X.copy()
        for i in range(n):
            if not vF[i]: continue
            if len(vH[i]) == 2: nv[i] = X[i] * 0.75 + (X[vH[i][0]] + X[vH[i][1]]) * 0.125
            elif len(vH[i]) > 2: pass
            else:
                k = len(vF[i]); Q = fp[vF[i]].mean(axis=0); R = np.mean(vE[i], axis=0); nv[i] = (Q + 2 * R + (k - 3) * X[i]) / k
        o = Mesh(); allx = np.vstack([nv, np.array(ep), fp]); o.v = [r[:3].copy() for r in allx]; o.w = [np.maximum(r[3:], 0) for r in allx]
        ne = len(ep)
        for k, f in enumerate(s.f):
            for i in range(len(f)):
                a, b, c = f[i - 1], f[i], f[(i + 1) % len(f)]
                o.f.append((b, n + eid[frozenset((b, c))], n + ne + k, n + eid[frozenset((a, b))])); o.a.append(s.a[k])
        for e in s.sharp:
            if e in eid:
                a, b = tuple(e); m = n + eid[e]; o.sharp |= {frozenset((a, m)), frozenset((m, b))}
        return o
    def normals(s):
        N = np.zeros((len(s.v), 3))
        for f in s.f:
            p = [s.v[i] for i in f]
            for i in range(len(f)):
                a, b = p[i - 1] - p[i], p[(i + 1) % len(f)] - p[i]; c = np.cross(b, a); l = np.linalg.norm(c)
                if l > 1e-12: N[f[i]] += c / l * math.atan2(l, float(np.dot(a, b)))
        l = np.linalg.norm(N, axis=1); l[l < 1e-9] = 1; return N / l[:, None]
    def tris(s):
        t = []
        for f, a in zip(s.f, s.a):
            if len(f) == 3: t.append((f, a))
            elif len(f) == 4:
                p = [s.v[i] for i in f]
                if np.linalg.norm(p[0] - p[2]) <= np.linalg.norm(p[1] - p[3]) + 1e-6: t += [((f[0], f[1], f[2]), a), ((f[0], f[2], f[3]), a)]
                else: t += [((f[0], f[1], f[3]), a), ((f[1], f[2], f[3]), a)]
            else: t += [((f[0], f[i], f[i + 1]), a) for i in range(1, len(f) - 1)]
        return t
    def hem(s, thick=.018, depth=.05, keep=None):
        """Gives cloth a visible edge: every open border is folded inwards (thick = how far in, depth = how far back up inside).
        keep(point) -> True leaves that border open and thin (for borders hidden under something else)."""
        s.orient(); cnt = {}
        for k, f in enumerate(s.f):
            for i in range(len(f)): cnt.setdefault(frozenset((f[i], f[(i + 1) % len(f)])), []).append((k, f[i], f[(i + 1) % len(f)]))
        nxt, own = {}, {}
        for e, u in cnt.items():
            if len(u) == 1 and not (keep and keep(s.v[u[0][1]]) and keep(s.v[u[0][2]])): k, a, b = u[0]; nxt.setdefault(a, b); own[(a, b)] = k
        if not nxt: return s
        N = s.normals(); inn = {i: [] for e in own for i in e}
        for (a, b), k in own.items(): # which way is "back into the cloth"
            c = np.mean([s.v[i] for i in s.f[k]], axis=0); m = (s.v[a] + s.v[b]) / 2; e = unit(s.v[b] - s.v[a]); d = c - m; d = unit(d - e * np.dot(d, e)); inn[a].append(d); inn[b].append(d)
        r1 = {i: s.vert(s.v[i] - N[i] * thick, s.w[i]) for i in inn}; r2 = {i: s.vert(s.v[i] - N[i] * thick * 1.05 + unit(sum(inn[i])) * depth, s.w[i]) for i in inn}
        for (a, b), k in own.items(): sl, tn, rg = s.a[k]; s.face((b, a, r1[a], r1[b]), sl, tn, rg); s.face((r1[b], r1[a], r2[a], r2[b]), sl, tn * .55, rg)
        return s
    def relax(s, n=1, k=.5, only=None):
        """Smooths places: every point moves towards the middle of its neighbours."""
        nb = [set() for _ in s.v]
        for f in s.f:
            for i in range(len(f)): nb[f[i]].add(f[i - 1]); nb[f[i - 1]].add(f[i])
        for _ in range(n): X = np.array(s.v); s.v = [p if not nb[i] or (only and not only(p)) else lerp(p, X[list(nb[i])].mean(axis=0), k) for i, p in enumerate(s.v)]
        return s
    def even_weights(s, n=2):
        """Smooths bone weights over the mesh, for cloth that hangs free between two limbs."""
        nb = [set() for _ in s.v]
        for f in s.f:
            for i in range(len(f)): nb[f[i]].add(f[i - 1]); nb[f[i - 1]].add(f[i])
        for _ in range(n): X = np.array(s.w); s.w = [(w + X[list(nb[i])].sum(axis=0)) / (1 + len(nb[i])) for i, w in enumerate(s.w)]
        return s
    def bvh(s): return BVHTree.FromPolygons([Vector(p) for p in s.v], [list(f) for f, _ in s.tris()])

# ---------- lofts ----------
def frames(P, up=V3(0, 1, 0)):
    """Parallel transport along points P: a list of (tangent, side, up) that never flips."""
    P = [np.array(p, dtype=float) for p in P]; T = [unit(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]) for i in range(len(P))]
    u = up - T[0] * np.dot(up, T[0])
    if np.linalg.norm(u) < 1e-3: u = V3(0, 0, 1) - T[0] * T[0][2]
    u = unit(u); out = []
    for i, t in enumerate(T):
        if i:
            ax = np.cross(T[i - 1], t); l = np.linalg.norm(ax)
            if l > 1e-9: q = ax / l; a = math.atan2(l, float(np.dot(T[i - 1], t))); u = u * math.cos(a) + np.cross(q, u) * math.sin(a) + q * np.dot(q, u) * (1 - math.cos(a))
            u = unit(u - t * np.dot(u, t))
        out.append((t, unit(np.cross(t, u)), u))
    return out
def spline(P, n):
    """n points evenly spaced along a smooth curve through P."""
    P = [np.array(p, dtype=float) for p in P]
    if len(P) == 2: return [lerp(P[0], P[1], i / (n - 1)) for i in range(n)]
    Q = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; pts = []
    for i in range(1, len(Q) - 2):
        for k in range(12):
            t = k / 12; a, b, c, d = Q[i - 1:i + 3]
            pts.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    pts.append(P[-1]); L = np.concatenate([[0], np.cumsum([np.linalg.norm(pts[i + 1] - pts[i]) for i in range(len(pts) - 1)])])
    return [np.array([np.interp(L[-1] * i / (n - 1), L, [p[k] for p in pts]) for k in range(3)]) for i in range(n)]
def tube(P, r, seg=8, flat=1.0, up=V3(0, 1, 0), caps=(True, True), w=None, m=None, pw=1.0, **k):
    """A tube along points P; r: a number, or a function of 0..1; flat: height / width of its section."""
    m = m or Mesh(); fr = frames(P, up); rings = []; n = len(P)
    for i, p in enumerate(P):
        t = i / (n - 1); R = r(t) if callable(r) else r; a, b = R if isinstance(R, tuple) else (R, R * flat); _, sx, uy = fr[i]
        pts = []
        for j in range(seg):
            q = 2 * math.pi * j / seg; c, s = math.cos(q), math.sin(q)
            pts.append(p + sx * a * math.copysign(abs(c) ** pw, c) + uy * b * math.copysign(abs(s) ** pw, s))
        rings.append(m.ring(pts, w(p) if callable(w) else w))
    for a, b in zip(rings, rings[1:]): m.bridge(a, b, **k)
    if caps[0]: m.cap(rings[0], **k)
    if caps[1]: m.cap(rings[-1], **k)
    return m
def loft(sections, w=None, m=None, caps=(True, True), **k):
    """sections: lists of points (all the same length)."""
    m = m or Mesh(); rings = [m.ring(s, w) for s in sections]
    for a, b in zip(rings, rings[1:]): m.bridge(a, b, **k)
    if caps[0]: m.cap(rings[0], **k)
    if caps[1]: m.cap(rings[-1], **k)
    return m
def ball(c, r, seg=10, rows=6, w=None, m=None, **k):
    """An ellipsoid, r = number or (x, y, z)."""
    r = (r, r, r) if not isinstance(r, tuple) else r; m = m or Mesh(); rings = []
    top, bot = m.vert(V3(*c) + V3(0, r[1], 0), w), m.vert(V3(*c) - V3(0, r[1], 0), w)
    for i in range(1, rows):
        a = math.pi * i / rows; rings.append(m.ring([V3(c[0] + math.sin(a) * math.cos(q) * r[0], c[1] + math.cos(a) * r[1], c[2] + math.sin(a) * math.sin(q) * r[2]) for q in [2 * math.pi * j / seg for j in range(seg)]], w))
    for a, b in zip(rings, rings[1:]): m.bridge(a, b, **k)
    for j in range(seg): m.face((rings[0][(j + 1) % seg], rings[0][j], top), **k); m.face((rings[-1][j], rings[-1][(j + 1) % seg], bot), **k)
    return m
def box(c, s, r=0.0, w=None, m=None, seg=2, **k):
    """A box with rounded upright edges and a small bevel; c = centre."""
    m = m or Mesh(); hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2; r = min(r, hx * 0.98, hz * 0.98); b = min(r * 0.7, hy * 0.9)
    def sect(y, g):
        pts = []
        for (sx, sz, a0) in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
            for i in range(seg + 1 if r else 1):
                a = math.radians(a0 + (90 * i / seg if r else 45)); pts.append(V3(c[0] + sx * (hx - r) + math.cos(a) * r * (1 if r else 0) - sx * g, c[1] + y, c[2] + sz * (hz - r) + math.sin(a) * r * (1 if r else 0) - sz * g))
        return pts
    S = [sect(-hy, b), sect(-hy + b, 0), sect(hy - b, 0), sect(hy, b)] if b > 0 else [sect(-hy, 0), sect(hy, 0)]
    if b <= 0: # hard edges: separate faces
        for i in range(4):
            j = (i + 1) % 4; q = m.ring([S[0][i], S[0][j], S[1][j], S[1][i]], w); m.face(q, **k)
        m.face(list(reversed(m.ring(S[0], w))), **k); m.face(m.ring(S[1], w), **k); return m
    return loft(S, w=w, m=m, **k)

# ---------- what surfaces are made of ----------
# Every face has a slot. The slot decides which colour of the look the face takes (figure.js: COLOURS), which close-up
# surface it has (MICRO, a tiling weave or grain), how rough and how metallic it is. A part can choose another surface
# for a slot: meta["mats"] = {"jacket": ["leather", .45]}.
MICRO = ["plain", "skin", "cotton", "denim", "twill", "knit", "rib", "wool", "leather", "suede", "canvas", "straw", "quilt", "wood", "fleece", "corduroy"]
MICRO_SIZE = [1, .30, .62, .72, .24, .34, .30, .80, .62, .40, .60, .42, .75, 1.2, .80, .62]   # how much cloth one tile covers, in body units
SLOT = { # name: (surface, roughness, metal)
    "skin": ("skin", .50, 0), "hair": ("plain", .50, 0), "top": ("cotton", .88, 0), "top2": ("cotton", .88, 0), "bottom": ("twill", .86, 0), "bottom2": ("twill", .86, 0), "jacket": ("twill", .82, 0), "jacket2": ("twill", .82, 0), "shoes": ("leather", .46, 0), "shoes2": ("leather", .55, 0),
    "sole": ("plain", .80, 0), "hat": ("wool", .90, 0), "hat2": ("wool", .90, 0), "acc": ("cotton", .70, 0), "metal": ("plain", .30, 1), "frame": ("plain", .28, 0), "glass": ("plain", .06, 0), "white": ("cotton", .84, 0), "dark": ("plain", .60, 0), "leather": ("leather", .50, 0), "wood": ("wood", .62, 0),
    "bag": ("canvas", .80, 0), "bag2": ("leather", .52, 0), "neck": ("knit", .90, 0), "apron": ("canvas", .86, 0), "straw": ("straw", .82, 0), "steel": ("plain", .34, 1), "gold": ("plain", .26, 1), "button": ("plain", .35, 0), "red": ("plain", .5, 0), "green": ("plain", .6, 0), "blue": ("plain", .5, 0), "yellow": ("plain", .5, 0),
    "cream": ("cotton", .84, 0), "black": ("plain", .45, 0), "lash": ("plain", .7, 0), "maw": ("plain", .5, 0), "eye": ("plain", .08, 0), "teeth": ("plain", .25, 0)}
SLOTS = list(SLOT); SI = {s: i for i, s in enumerate(SLOTS)}
# Fold sheets: baked normal + shadow pictures of creased cloth (sheets.py). Each covers a stretch of cloth coordinates.
SHEETS = ["torso", "sleeve", "trousers", "jeans", "jacket", "jsleeve", "skirt", "knit"]
SHEET_BOX = { # u from, u to, v from, v to, in body units (cloth_uv: u round the body, v along it)
    "torso": (-1.42, 1.42, 2.70, 5.00), "sleeve": (-.48, .48, 2.40, 4.80), "trousers": (-.72, .72, .20, 3.70), "jeans": (-.72, .72, .20, 3.70), "jacket": (-1.42, 1.42, 2.40, 5.00), "jsleeve": (-.48, .48, 2.40, 4.80), "skirt": (-1.42, 1.42, .60, 3.70), "knit": (-1.42, 1.42, 2.70, 5.00)}
# Skin that clothes hide: the body is cut into zones, a part lists the zones it covers completely (meta["hide"]).
ZONES = ["head", "neck", "collar", "chest", "belly", "hips", "uparmA", "uparmB", "forearmA", "forearmB", "hand", "thighA", "thighB", "shinA", "shinB", "foot"]

# ---------- contact shadows ----------
_rays = [V3(math.cos(i * 2.399963) * math.sqrt(1 - ((i + .5) / 24) ** 2), math.sin(i * 2.399963) * math.sqrt(1 - ((i + .5) / 24) ** 2), (i + .5) / 24) for i in range(24)]
def bake_ao(m, N, extra=(), dist=0.7, strength=0.75):
    """Shadow where surfaces come close to each other, per vertex (1 = open)."""
    if BVHTree is None: return np.ones(len(m.v))
    trees = [m.bvh()] + list(extra); out = np.ones(len(m.v))
    for i, p in enumerate(m.v):
        n = N[i]; t = unit(np.cross(n, V3(0, 1, 0) if abs(n[1]) < 0.9 else V3(1, 0, 0))); b = np.cross(n, t); occ = tot = 0.0; o = Vector(p + n * 0.014)
        for r in _rays:
            d = Vector(t * r[0] + b * r[1] + n * r[2]); tot += r[2]; best = None
            for tr in trees:
                h = tr.ray_cast(o, d, dist)
                if h[0] is not None: best = min(best, h[3]) if best is not None else h[3]
            if best is not None: occ += r[2] * (1 - best / dist)
        out[i] = 1 - strength * occ / tot
    return out

# ---------- the files the app loads ----------
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out"); OWNER = {}      # part name -> file that makes it (hair, hair_long …)
def save(name, head, buf):
    """ "BPPL", the header's length, a JSON header, the numbers; everything squeezed with deflate."""
    h = json.dumps(head, separators=(",", ":")).encode(); h += b" " * (-(len(h) + 8) % 4); os.makedirs(OUT, exist_ok=True); z = zlib.compress(b"BPPL" + struct.pack("<I", len(h)) + h + bytes(buf), 9)
    with open(os.path.join(OUT, name), "wb") as f: f.write(z)
    return len(z)
class Pack:
    """Collects the parts of one module. Level 0 (player, close) goes to people-<module>-hi.bin, levels 1 near, 2 middle and
    3 far to people-<module>.bin. A missing level falls back to the next one down, then up."""
    def __init__(s, module, base=None): s.module, s.base, s.parts, s.buf, s.extra = module, base, ({}, {}), (bytearray(), bytearray()), {}
    def put(s, arr, hi=0):
        b = s.buf[hi]
        while len(b) % 4: b.append(0)
        o = len(b); b += np.ascontiguousarray(arr).tobytes(); return o
    def part(s, name, m, q=1, uv=None, sheet=None, ao=(), aodist=.7, meta=None, noao=False, normals=None, corner=None, zone=None, exact=None, asis=False):
        """name: "<slot of the look>:<id>", such as "top:shirt". m: a Mesh. q: level of detail.
        uv(point, attr, face centre) -> cloth coordinates. sheet: a fold sheet's name, or a function attr -> name or None.
        corner: ready-made (u, v) per face corner, in the order of m.f. normals: ready-made normals. zone: per face, a name from ZONES.
        meta: hide=[zones], mats={slot: [surface, roughness]}, and anything figure.js should know about the part."""
        if not asis: m.orient()
        N = m.normals() if normals is None else np.asarray(normals); A = np.ones(len(m.v)) if noao or q == 3 else bake_ao(m, N, ao, dist=aodist); hi = int(q == 0); put = lambda a: s.put(a, hi)
        rank = lambda r: 1 if r[:3] == "arm" else 2 if r[:3] == "leg" else 3 if r == "under" else 4 if r == "updo" else 5 if r == "waist" else 0; tri = []
        for k, (f, a) in enumerate(zip(m.f, m.a)):
            z = ZONES.index(zone[k]) if zone else rank(a[2])
            if corner is None:
                h = Mesh(); h.v, h.f, h.a = m.v, [f], [a]; tri += [(t, a, (None,) * 3, z) for t, _ in h.tris()]
            else: c = corner[k]; tri += [((f[0], f[i], f[i + 1]), a, (c[0], c[i], c[i + 1]), z) for i in range(1, len(f) - 1)]
        tri.sort(key=lambda t: t[3]); key, src, U, S, T, L, idx, cnt = {}, [], [], [], [], [], [], {}
        for f, a, cs, z in tri:
            z = ZONES[z] if zone else ("body", "arm", "leg", "under", "updo", "waist")[z]; cnt[z] = cnt.get(z, 0) + 1; fc = (m.v[f[0]] + m.v[f[1]] + m.v[f[2]]) / 3; sh = sheet(a) if callable(sheet) else sheet; la = SHEETS.index(sh) + 1 if sh else 0
            for i, c in zip(f, cs):
                u = c if c is not None else uv(m.v[i], a, fc) if uv else (0, 0); k = (i, a[0], round(a[1], 2), round(float(u[0]), 3), round(float(u[1]), 3), la)
                if k not in key: key[k] = len(src); src.append(i); U.append(u); S.append(SI[a[0]]); T.append(A[i] * a[1]); L.append(la)
                idx.append(key[k])
        n = len(src); P = np.array(m.v)[src]; q16 = np.round(P / 7.0 * 32767).astype("<i2"); n8 = np.round(N[src] * 127).astype("i1")
        d = {"n": n, "t": len(idx) // 3, "p": put(q16), "nrm": put(n8), "c": put(np.stack([np.array(S, "u1"), np.clip(np.round(np.array(T) / 1.25 * 255), 0, 255).astype("u1"), np.array(L, "u1")], axis=1)), "i": put(np.array(idx, "<u2")), "seg": cnt}
        if uv or corner is not None: d["uv"] = put(np.clip(np.round(np.array(U, float) * 4000), -32768, 32767).astype("<i2"))
        WW = np.array(m.w)[src]; top = {int(np.argmax(w)) for w in WW} if (WW.max(axis=1) > .999).all() else set()
        if len(top) == 1: d["b"] = top.pop()
        else: o4 = np.argsort(-WW, axis=1)[:, :4]; w4 = np.take_along_axis(WW, o4, axis=1); w4 = w4 / np.maximum(w4.sum(axis=1, keepdims=True), 1e-9); w8 = np.round(w4 * 255).astype(int); w8[:, 0] += 255 - w8.sum(axis=1); d["wi"] = put(np.where(w8 > 0, o4, 0).astype("u1")); d["ww"] = put(w8.astype("u1"))
        if s.base is not None: ci, cw = s.base.bind(P); d["ci"] = put(ci.astype("<u2")); d["cw"] = put(cw.astype("u1")) # how body and face shapes move it
        d.update(meta or {}); s.parts[hi].setdefault(name, {})[q] = d; return d
    def write(s): return [save(f"people-{s.module}{'-hi' if h else ''}.bin", {"module": s.module, **(s.extra if not h else {}), "parts": s.parts[h]}, s.buf[h]) if s.parts[h] or not h else 0 for h in (0, 1)]
