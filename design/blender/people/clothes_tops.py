# Town people: all tops, from the T-shirt to the dress. One kit, 26 cuts.
#   shell    the cloth itself (cage round the body), with its own width, length and sleeves
#   cut      slices the cloth along a curve g(point) = 0: necklines, armholes, open fronts, slits, seams
#   rims     the open edges after that (neck, hem, sleeve ends) as rings of points
#   tail     goes on from an edge: ribbed hems, cuffs, turn-ups, flounces;  bind: a binding along a cut edge
#   neckring, collar, flat   collars;  placket, pocket, stud, frill, skirt   the rest;  bare   skin inside a low neckline
# Regions: "under" = what a jacket may hide (hood, big collars, pouch pocket); "skirt" takes the skirt's folds.
# Pictures without the app:  any.py --online design/blender/people/clothes_tops.py NAME top:tee,top:hoodie who=woman,man turn=20,180 pose=idle@0 q=0 near=torso
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from clothes import *
from sdf import reduce as fewer
pi = math.pi; TAU = 2 * pi; UPV = V3(1, 1, 0) / math.sqrt(2); FAR = (0, 0, .028, .034)      # large triangles cut corners: the far levels stand off a little more
def tb(rows): f = table(rows); return lambda x: float(f(x)[0])
def wrap_(a): return (a + pi) % TAU - pi
def arm_at(p):
    """(distance along the arm, angle round it: 0 outside, pi/2 front; how far from its middle)"""
    r = V3(abs(p[0]), p[1], p[2]) - SH; t = float(np.dot(r, ARM_DIR)); a, b = float(np.dot(r, UPV)), r[2]; return da(t), math.atan2(b, a), math.hypot(a, b)

# ---------- the cloth ----------
ROW = ([3.13, 3.28, 3.45, 3.64, 3.86, 4.08, 4.30, 4.52, 4.72], [3.22, 3.48, 3.80, 4.07, 4.30, 4.52, 4.72], [3.40, 3.86, 4.30, 4.52, 4.72], [3.62, 4.30, 4.52, 4.72])
ARM = ([.05, .19, .40, .64, .86, 1.03, 1.17, 1.38, 1.62, 1.80], [.05, .34, .70, 1.04, 1.30, 1.64], [.05, .56, 1.08], [.05, 1.0])
NECK_ = ([4.85, (-.03, .024), (.02, .020)], [4.85, (-.03, .024), (.02, .020)], [(-.02, .030)], [(-.01, .030)])
TUCK = ([(3.340, .002), (3.470, .010), (3.436, .040), (3.474, .066), (3.560, .070)], [(3.38, .004), (3.437, .046), (3.52, .070)], [(3.38, .016), (3.46, .062)], [(3.42, .050)])
def shell(B, q, hem=3.0, sl=1.93, body=((3.0, .080), (3.45, .056), (3.72, .056), (4.5, .022)), sleeve=((0, .012), (1.1, .034), (1.93, .028)), drape=.5, tuck=False, slot="top", arm_slot=None, soft=4, least=(.018, .024, .044, .054)):
    """body: how far the cloth stands off by pattern height; sleeve: the same along the arm; sl: where the sleeve ends (0 = no arms); tuck: worn inside the trousers and falling over the waistband."""
    x = FAR[q]; o, ao = tb(body), tb(sleeve); low = dict(TUCK[q]) if tuck else {hem: o(hem) + x}; top_ = [y for y in ROW[q] if y > (3.60 if tuck else hem + .07)]; T = list(low) + top_
    A = None if not sl else [d for d in ARM[q] if d < sl - (.10 if q == 0 else .16)] + [sl]
    m = cage(B, torso=T, neck=NECK_[q], arms=A, off=lambda y: low[y] if y in low else o(y) + x, aoff=lambda d: ao(d) + x * .55, neckoff=lambda y: .024, slot=slot, drape=drape, arm_slot=arm_slot)
    if q == 0: m = m.subdiv(); m.even_weights(1)
    if q < 2: m.relax(soft if q == 0 else 1, .5, lambda p: abs(p[0]) < .95 and 4.15 < dn(p[1]) < ((5.1 if q == 0 else 4.8) if abs(p[0]) > .10 else 4.7))
    m.orient(); keep = up(3.50) if tuck else -9; B.lift(m, least[q], only=lambda p: p[1] > keep); return m
def armpoints(m): return sorted({i for f, a in zip(m.f, m.a) if a[2][:3] == "arm" for i in f})
def crumple(m, places, seed=0.0):
    """Cross folds of a sleeve in the shape itself: places = [(where along the arm, how far, how high, folds per unit)]; strongest inside the elbow."""
    N = m.normals()
    for i in armpoints(m):
        p = m.v[i]; d, a, r = arm_at(p); s = 0 if p[0] > 0 else 1.7
        if d > .14: m.v[i] = p + N[i] * sum(k * gauss(d - c, w) * math.sin(TAU * f * d + 1.4 * math.sin(a + seed + s) + seed * 2.1 + s) * (.62 + .38 * math.cos(a - 1.9)) for c, w, k, f in places)
    return m
def wave(m, hem, amp, k=5, ph=.4, top=3.7):
    """The lower edge of loose cloth is never a clean ellipse."""
    arms = set(armpoints(m))
    for i, p in enumerate(m.v):
        s = smooth(top, hem, dn(p[1])) if i not in arms else 0
        if s > 0: a = math.atan2(p[2], p[0]); m.v[i] = p + V3(math.cos(a), 0, math.sin(a)) * amp * s * (math.sin(k * a + ph) + .5 * math.sin((k + 3) * a + 2.1 * ph))
    return m
def droop(m, hem, fn):
    """Curved hems: the lowest cloth moves down by fn(direction: 0 front, pi/2 its left, pi back)."""
    arms = set(armpoints(m))
    for i, p in enumerate(m.v):
        s = smooth(hem + .34, hem, dn(p[1])) if i not in arms else 0
        if s > 0: m.v[i] = p - V3(0, fn(abs(math.atan2(p[0], p[2]))) * s, 0)
    return m

# ---------- slicing ----------
def cut(m, g, other=None, snap=.36):
    """Slices the cloth so that edges lie exactly on g(point) = 0. Where g > 0 it is cut away, or kept with the attribute other(attr). Points near the line are moved onto it, so there are no slivers."""
    G = [float(g(p)) for p in m.v]; E = {(min(a, b), max(a, b)) for f in m.f for a, b in zip(f, f[1:] + f[:1])}
    def root(a, b):
        pa, pb, lo, hi, s = m.v[a], m.v[b], 0.0, 1.0, G[a] > 0
        for _ in range(14):
            t = (lo + hi) / 2
            if (g(lerp(pa, pb, t)) > 0) == s: lo = t
            else: hi = t
        return (lo + hi) / 2
    C = []
    for a, b in E:
        if G[a] * G[b] < 0: t = root(a, b); C.append((min(t, 1 - t), a if t < .5 else b, a, b, t))
    for k, v, a, b, t in sorted(C):
        if k < snap and G[a] and G[b]: p, w = lerp(m.v[a], m.v[b], t), lerp(m.w[a], m.w[b], t); m.v[v], m.w[v], G[v] = p, w, 0.0
    new, F_, A_ = {}, [], []
    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in new: t = root(*k); new[k] = m.vert(lerp(m.v[k[0]], m.v[k[1]], t), lerp(m.w[k[0]], m.w[k[1]], t))
        return new[k]
    for f, a in zip(m.f, m.a):
        s = [G[i] for i in f]
        if max(s) <= 0 and min(s) == 0 and max(s) == 0 and not any(s): s = [g(np.mean([m.v[i] for i in f], axis=0))] * len(f)
        if max(s) <= 0: F_.append(f); A_.append(a); continue
        if min(s) >= 0: (F_.append(f), A_.append(other(a))) if other else None; continue
        P, Q = [], []
        for i in range(len(f)):
            u, v = f[i], f[(i + 1) % len(f)]
            if s[i] <= 0: P.append(u)
            if s[i] >= 0: Q.append(u)
            if s[i] * s[(i + 1) % len(f)] < 0: c = mid(u, v); P.append(c); Q.append(c)
        if len(P) > 2: F_.append(tuple(P)); A_.append(a)
        if len(Q) > 2 and other: F_.append(tuple(Q)); A_.append(other(a))
    m.f, m.a = F_, A_; return m
def rims(m):
    """The open edges, each as a closed ring of point numbers: dict(neck, hem, L, R, armL, armR …) by where they lie."""
    m.orient(); D = {(a, b) for f in m.f for a, b in zip(f, f[1:] + f[:1])}; nxt = {}
    for a, b in D:
        if (b, a) not in D: nxt.setdefault(a, []).append(b)
    out, L = {}, []
    while nxt:
        a = next(iter(nxt)); r = [a]
        while True:
            c = nxt.get(r[-1])
            if not c: break
            b = c.pop()
            if not c: del nxt[r[-1]]
            if b == a: break
            r.append(b)
        if len(r) > 3: L.append(r)
    for r in L:
        c = np.mean([m.v[i] for i in r], axis=0); k = "L" if c[0] > .32 else "R" if c[0] < -.32 else "neck" if dn(c[1]) > 4.2 else "hem"
        if k not in out or len(r) > len(out[k]): out[k] = r
    return out
def even(P, n, closed=True, at=None):
    """n points evenly along a ring (or line) of points; at: the point the ring starts from (the tip of a V)."""
    P = [np.array(p, float) for p in P]
    if closed: k = int(np.argmin([np.linalg.norm(p - at) for p in P])) if at is not None else 0; P = P[k:] + P[:k] + [P[k]]
    L = np.r_[0, np.cumsum([np.linalg.norm(b - a) for a, b in zip(P, P[1:])])]; T = [L[-1] * i / (n if closed else n - 1) for i in range(n)]; X = np.array(P); return [np.array([np.interp(t, L, X[:, c]) for c in range(3)]) for t in T]
def soften(P, k=2, closed=True, fix=()):
    for _ in range(k): n = len(P); P = [p if i in fix or (not closed and i in (0, n - 1)) else (P[i - 1] + 2 * p + P[(i + 1) % n]) / 4 for i, p in enumerate(P)]
    return P
def clear(B, P, least, regs=SKIN):
    out = []
    for p in P: s, n, d, _ = B.near(p, regs); out.append(s + n * least if d < least else p)
    return out

# ---------- edges ----------
def tail(m, B, ring, rows, n=None, slot="top", rib=0.0, tone=1.0, reg=None, least=.012, shape=None, tones=None):
    """Goes on from an open edge with rings of its own: rows = [(how far on: along the arm or down, how far out)]. rib: ribs of that height."""
    P = [m.v[i] for i in ring]; c = np.mean(P, axis=0); sd = "L" if c[0] > .32 else "R" if c[0] < -.32 else ""; ax = unit(ARM_DIR * V3(1 if sd == "L" else -1, 1, 1)) if sd else V3(0, -1, 0); n = n or len(P); regs = ("arm" + sd, "hand" + sd) if sd else SKIN; reg = reg or ("arm" + sd if sd else "torso")
    if n != len(P): P = even(P, n)
    c = np.mean(P, axis=0); O = [unit(p - c - ax * np.dot(p - c, ax)) for p in P]; R = []
    for j, (al, out) in enumerate(rows):
        Q = [p + ax * al + o * (out + (rib * (1 if i % 2 else -1) if 0 < j < len(rows) - 1 else 0) + (shape(i / n, j) if shape else 0)) for i, (p, o) in enumerate(zip(P, O))]; Q = clear(B, Q, least, regs); R.append(m.ring(Q, [B.weights(p, regs) for p in Q]))
    for j, (a, b) in enumerate(zip(R, R[1:])): m.bridge(a, b, slot=slot, reg=reg, tone=tones[j] if tones else tone)
    return R
def bind(m, B, P, rows, slot="top", reg="torso", closed=True, tone=1.0, into=None, least=.010, ws=None):
    """A binding along the edge P: rows = [(how far beyond the edge, how high above it)]."""
    n = len(P); N = [B.near(p, SKIN)[1] for p in P]; N = [unit(N[i - 1] * (closed or i > 0) + 2 * N[i] + N[(i + 1) % n] * (closed or i < n - 1)) for i in range(n)]; T = [unit(P[(i + 1) % n if closed else min(i + 1, n - 1)] - P[i - 1 if closed else max(i - 1, 0)]) for i in range(n)]
    D = [unit(np.cross(N[i], T[i])) for i in range(n)]; c = np.mean(P, axis=0) if into is None else np.array(into, float); D = [-d for d in D] if sum(np.dot(d, c - p) for d, p in zip(D, P)) < 0 else D; R = []
    for d, h in rows: Q = clear(B, [p + e * d + k * h for p, e, k in zip(P, D, N)], least); R.append(m.ring(Q, wt(B, Q)))
    for a, b in zip(R, R[1:]): m.bridge(a, b, closed=closed, slot=slot, reg=reg, tone=tone)
    return R
def frill(m, B, P, wide, waves, high=.020, slot="top", reg="torso", closed=True, into=None, up_=.016, away=False, q=0):
    """A gathered strip along P: flat where it is sewn on, waves at its free edge."""
    n = len(P); N = [B.near(p, SKIN)[1] for p in P]; T = [unit(P[(i + 1) % n if closed else min(i + 1, n - 1)] - P[i - 1 if closed else max(i - 1, 0)]) for i in range(n)]; D = [unit(np.cross(N[i], T[i])) for i in range(n)]; c = np.mean(P, axis=0) if into is None else np.array(into, float)
    if (sum(np.dot(d, c - p) for d, p in zip(D, P)) < 0) != away: D = [-d for d in D]
    R = []; w = F(wide)
    for k, (d, h, v) in enumerate(((-.10, .3, 0), (.10, 1.0, .25), (.55, 1.25, .75), (1.0, 1.0, 1.25))):
        Q = [p + D[i] * w(i / n) * d + N[i] * (up_ * h + high * v * math.sin(TAU * waves * i / n)) + T[i] * high * .5 * v * math.cos(TAU * waves * i / n) for i, p in enumerate(P)]; Q = clear(B, Q, .012); R.append(m.ring(Q, wt(B, Q)))
    for k, (a, b) in enumerate(zip(R, R[1:])): m.bridge(a, b, closed=closed, slot=slot, reg=reg, tone=(.80, .94, 1.04)[k])
    return R

# ---------- collars ----------
def neckring(m, B, rows, n, slot="top", rib=0.0, reg="collar", gap=0, tone=1.0, back=0.0, tones=None):
    """A collar round the neck, closed or (gap) open in front: rows = [(height over the foot of the neck, distance from the skin)], numbers or functions of the angle from the front."""
    A = [TAU * i / n for i in range(n)] if not gap else [lerp(gap, TAU - gap, i / n) for i in range(n + 1)]; fr = lambda a: min(a, TAU - a); R = []
    for j, (h, o) in enumerate(rows): h, o = F(h), F(o); P = [B.neck(a, h(fr(a)) + back * smooth(1.2, 2.6, fr(a)), o(fr(a)) + (rib * (1 if i % 2 else -1) if 0 < j < len(rows) - 1 else 0)) for i, a in enumerate(A)]; R.append(m.ring(P, wt(B, P)))
    for j, (a, b) in enumerate(zip(R, R[1:])): m.bridge(a, b, closed=not gap, slot=slot, reg=reg, tone=tones[j] if tones else tone)
    return R
CREW = [(-.052, .022), (-.044, .036), (.012, .036), (.030, .024), (.022, .008)]
def crew(m, B, q, rows=CREW, slot="top", rib=.0030, n=36, tone=.98):
    if q == 0: neckring(m, B, rows, n, slot, rib, tone=tone)
    if q == 1: neckring(m, B, [rows[0], rows[2], rows[-1]], 16, slot, tone=tone)
def collar(m, B, q, gap=.09, stand=.118, fall=.114, tip=.125, at=.30, wide=.26, flare=.012, slot="top", spread=.0, n=None):
    """A shirt collar: a stand round the neck and two leaves folded over it. tip: how long the points are; at, wide: where and how broad; spread: how far the leaves lean outwards."""
    n = n or (24 if q == 0 else 12); fr = lambda a: min(a, TAU - a); A = [lerp(gap, TAU - gap, i / n) for i in range(n + 1)]; s_ = 1 if q == 0 else .3; pt = lambda a: tip * gauss(fr(a) - at, wide); side = lambda a: gauss(fr(a) - 1.55, .55); R = []
    rows = [(-.015, .026, 0), (.05, .024, 0), (stand, .030, 0), (stand + .012, .042, 0), (stand - .002, .053, 0), (stand - .52 * fall, .062, .35), (stand - fall, .066, 1), (stand - fall + .006, .050, 1)] if q == 0 else [(-.015, .026, 0), (stand + .010, .034, 0), (stand - .002, .053, 0), (stand - fall, .066, 1)]
    for h, o, k in rows: P = [B.neck(a, h * (1 - .25 * smooth(.9, 0, fr(a))) - pt(a) * k + .034 * side(a) * k * s_, o + flare * k + spread * k * gauss(fr(a) - at, .5) - .020 * side(a) * (k > 0) * s_) for a in A]; R.append(m.ring(P, wt(B, P)))
    for a, b in zip(R, R[1:]): m.bridge(a, b, closed=False, slot=slot, reg="collar")
    return R
def far_collar(m, B, q, rows, slot="top", n=(10, 6), dip=.0):
    """From afar: a collar in one piece."""
    k = n[q - 2]; R = []; fr = lambda a: min(a, TAU - a)
    for h, o in rows: P = [B.neck(a, h - dip * gauss(fr(a), .4), o) for a in (TAU * i / k for i in range(k))]; R.append(m.ring(P, wt(B, P)))
    for a, b in zip(R, R[1:]): m.bridge(a, b, slot=slot, reg="collar")
_WALK = {}
def down(B, t, s, off):
    """A point on the skin s away from the foot of the neck in direction t, walking down over chest, shoulder or back."""
    k = round(wrap_(t), 4)
    if k not in _WALK: P = [B.neck(t, .03 - .01 * i, 0) for i in range(44)]; L = np.cumsum([0] + [min(.06, np.linalg.norm(b - a)) for a, b in zip(P[3:], P[4:])]); _WALK[k] = (L, np.array(P[3:]))
    L, X = _WALK[k]; p = np.array([np.interp(s, L, X[:, c]) for c in range(3)]) if s >= 0 else B.neck(t, -s, 0); return p + B.near(p, SKIN)[1] * off

# ---------- details ----------
def stud(m, p, n, r=.022, w=None, slot="button", reg="torso", k=6):
    """A small button: a flat dome."""
    x = unit(np.cross(V3(0, 1, .01), n)); y = np.cross(n, x); R = [m.ring([p + (x * math.cos(a) + y * math.sin(a)) * c * r + n * h for a in [TAU * i / k for i in range(k)]], w) for c, h in ((1, -.002), (1, .009), (.70, .014))]
    for a, b in zip(R, R[1:]): m.bridge(a, b, slot=slot, reg=reg)
    m.face(R[-1], slot=slot, reg=reg, tone=.94)
def hits(tree, P, z=1, off=.0):
    """Points (x, y) of a drawing laid on the front (z = 1) or the back (-1) of the cloth. -> places, normals"""
    A, N = [], []
    for x, y in P:
        h = tree.ray_cast(Vector((x, y, 2.0 * z)), Vector((0, 0, -z)))
        if h[0] is None: h = tree.find_nearest(Vector((x, y, .3 * z)))
        n = np.array(h[1]); n = -n if n[2] * z < 0 else n; A.append(np.array(h[0]) + n * off); N.append(n)
    return A, N
def strip(m, B, tree, P, w, z=1, h=.010, slot="top", reg="torso", tone=1.0, off=.002, n=None):
    """A flat strip on the cloth along a drawn line."""
    if n: P = [(p[0], p[1]) for p in even([V3(x, y, 0) for x, y in P], n, closed=False)]
    A, N = hits(tree, P, z, off); return ribbon(m, A, N, w, slot, reg, h, tone, wt(B, A))
def patch(m, B, tree, corners, nx=4, ny=3, z=1, off=.015, slot="top", reg="torso", tone=1.02, puff=.0, lip=.0):
    """A pocket or panel sewn on: corners (x, y) = bottom left, bottom right, top right, top left; its edge goes down to the cloth. puff: stands off in the middle."""
    a, b, c, d = [np.array(p, float) for p in corners]; G = []
    for j in range(ny + 1): v = j / ny; A, N = hits(tree, [tuple(lerp(lerp(a, b, i / nx), lerp(d, c, i / nx), v)) for i in range(nx + 1)], z); G.append([p + n * (off + puff * math.sin(pi * i / nx) * math.sin(pi * min(1, .25 + v * .75)) + (lip if j == ny else 0)) for i, (p, n) in enumerate(zip(A, N))])
    edge = lambda P: m.ring(P, wt(B, P)); R = [edge(r) for r in G]
    for x, y in zip(R, R[1:]): m.bridge(x, y, closed=False, slot=slot, reg=reg, tone=tone)
    rim = [G[0][i] for i in range(nx + 1)] + [G[j][nx] for j in range(1, ny + 1)] + [G[ny][i] for i in range(nx - 1, -1, -1)] + [G[j][0] for j in range(ny - 1, 0, -1)]; ids = [R[0][i] for i in range(nx + 1)] + [R[j][nx] for j in range(1, ny + 1)] + [R[ny][i] for i in range(nx - 1, -1, -1)] + [R[j][0] for j in range(ny - 1, 0, -1)]
    A, N = hits(tree, [(p[0], p[1]) for p in rim], z, -.002); low = edge(A); m.bridge(ids, low, slot=slot, reg=reg, tone=.93); return G
def placket(m, B, q, y1, y0, w=.085, buttons=7, x=0.0, slot="top", bslot="button", tone=1.03, r=.022, first=.06):
    """The strip with the buttons down the front, from height y1 to y0 (real heights)."""
    t = m.bvh(); n = 13 if q == 0 else 6; A, N = hits(t, [(x, y) for y in np.linspace(y1, y0, n)], 1, .002 if q == 0 else .010); ribbon(m, A, N, w, slot, "torso", .009, tone, wt(B, A))
    if q == 0 and buttons:
        t = m.bvh()
        for y in np.linspace(y1 - first, y0 + .10, buttons): (p,), (n_,) = hits(t, [(x, y)]); stud(m, p, n_, r, B.weights(p, SKIN), bslot)
def bare(m, B, q, g, margin=.25, zones=("chest",), most=(170, 70, 26, 14)):
    """Skin inside a low neckline or a wide armhole: the app has no skin for the chest, so the garment brings the piece it shows. g: the function of the cut."""
    f = [B.F[i] for i, z in enumerate(B.zone) if z in zones and max(g(B.V[j]) for j in B.F[i]) > -margin]
    if not f: return m
    if not hasattr(B, "_nn"): B._nn = np.array(B.as_mesh().orient().normals())
    u = sorted({i for t in f for i in t}); at = {j: i for i, j in enumerate(u)}; s = Mesh(); s.v = [B.V[i].copy() for i in u]; s.w = [B.W[i].copy() for i in u]; s.f = [tuple(at[i] for i in t) for t in f]; s.a = [("skin", 1.0, "torso")] * len(f)
    if sum(len(t) - 2 for t in f) > most[q]: s = fewer(s, most[q])
    X = B.V[u]; NN = B._nn[u]; NN = NN * np.sign((NN * (X - X.mean(axis=0) * V3(0, 1, 0) - V3(0, 0, 0))).sum() or 1); o = len(m.v); m.nn = getattr(m, "nn", {})
    for i, p in enumerate(s.v): n = NN[int(np.argmin(np.linalg.norm(X - p, axis=1)))]; s.v[i] = p - n * (.005 + (0, .030, .040, .040)[q] * smooth(4.40, 4.52, p[1])); m.nn[o + i] = n
    m.add(s); return m
def done(m, hide, covers=("waist",), mats=None, sheet=("torso", "sleeve"), **meta):
    """The finished garment with what the app has to know about it."""
    m.orient(); o = dict(uv=cloth_uv, sheet=lambda a: sheet[1] if a[2][:3] == "arm" else "skirt" if a[2] == "skirt" else None if a[0] == "skin" or a[2] not in ("torso", "under") else sheet[0], meta=dict(hide=list(hide), **({"covers": list(covers)} if covers else {}), **({"mats": mats} if mats else {}), **meta))
    if getattr(m, "nn", None): N = m.normals(); [N.__setitem__(i, n) for i, n in m.nn.items()]; o["normals"] = N
    return m, o
TRUNK = ("chest", "belly", "hips"); LONG = ("uparmA", "uparmB", "forearmA")

# ---------- skirts ----------
def girth(B, y, a, drape=1.0):
    """How far the cloth lies from the middle at height y in direction a (0 = its left, pi/2 = front)."""
    k = ("g", round(y, 3), drape)
    if k not in B._h: P = B.hang(y, 0, drape, 36); o = V3(0, up(y), lerp(.03, -.05, smooth(4.6, 4.9, y))); B._h[k] = np.array([np.linalg.norm(p - o) for p in P])
    r = B._h[k]; x = (a / TAU * 36) % 36; i = int(x); return float(lerp(r[i % 36], r[(i + 1) % 36], x - i))
def skirt_w(B, p):
    y = dn(p[1]); k = .97 * smooth(3.42, 2.60, y); s = smooth(-.24, .24, p[0]); w = W(hips=1 - k, legL=k * s, legR=k * (1 - s)); return w if y < 3.36 else wmix(w, B.weights(p, SKIN), smooth(3.36, 3.60, y))
def skirt(m, B, q, rows, n, folds=7, deep=.05, slot="top", ph=.3, lining=True, hem=.016, sway=.35):
    """A skirt that hangs from the waist: rows = [(pattern height, distance from the body, flare to the side, flare to front and back)] from above to below."""
    R, big = [], None; A = [TAU * i / n for i in range(n)]; y1, y0 = rows[0][0], rows[-1][0]
    for y, o, fx, fz in rows:
        r = [girth(B, y, a) for a in A]; big = r if big is None else [max(b * .995, c) for b, c in zip(big, r)]; k = (y1 - y) / (y1 - y0); P = []
        for a, b in zip(A, big): w = math.sin(folds * a + ph + sway * math.sin(2 * a)) * .72 + math.sin((folds + 2) * a + 1.3 * ph) * .28; e = b + o + FAR[q] * (1 - .5 * k) + deep * k * w; P.append(V3(math.cos(a) * (e + fx), up(y), .03 + math.sin(a) * (e + fz)))
        R.append(m.ring(P, [skirt_w(B, p) for p in P]))
    for a, b in zip(R, R[1:]): m.bridge(b, a, slot=slot, reg="skirt")
    if q < 2: L = [m.v[i] for i in R[-1]]; c = np.mean(L, axis=0); I = [p - unit((p - c) * V3(1, 0, 1)) * hem for p in L]; J_ = [p - unit((p - c) * V3(1, 0, 1)) * hem * 1.2 + V3(0, .09, 0) for p in L]; I, J_ = m.ring(I, [m.w[i].copy() for i in R[-1]]), m.ring(J_, [m.w[i].copy() for i in R[-1]]); m.bridge(R[-1], I, slot=slot, reg="skirt"); m.bridge(I, J_, slot=slot, reg="skirt", tone=.5)
    if q < 2 and lining:      # closes the view up into the skirt
        k = 10; y = 2.40; P = [V3(math.cos(a) * (girth(B, y, a) + .030), up(y), .03 + math.sin(a) * (girth(B, y, a) + .030)) for a in (TAU * i / k for i in range(k))]; r = m.ring(P, [skirt_w(B, p) for p in P]); m.face(tuple(r), slot=slot, reg="under_", tone=.32)
    return R

# ====================================================================== the garments ======================================================================
def outside(tree, P, least):
    """Points moved out of the cloth they lie on: at least `least` above it."""
    o = []
    for p in P: h = tree.find_nearest(Vector(p)); s, n = np.array(h[0]), np.array(h[1]); o.append(s + n * least if np.dot(p - s, n) < least else p)
    return o
#        way out and up from the foot of the neck, row by row from the inside over the roll to the lower edge: in front, beside, behind
HOOD = (((.004, -.085), (.012, -.030), (.034, -.012), (.066, -.022), (.084, -.062), (.080, -.108), (.062, -.140), (.044, -.156), (.030, -.160)),
        ((.004, -.010), (.014, .066), (.042, .108), (.092, .110), (.138, .070), (.158, .010), (.154, -.040), (.138, -.070), (.118, -.080)),
        ((.006, -.010), (.020, .085), (.056, .142), (.118, .146), (.196, .084), (.258, -.050), (.272, -.190), (.236, -.320), (.160, -.395)))
def hood(m, B, q, n):
    """A hood that lies on the back: a thick roll round the neck, crossing in front, that falls into a soft pouch behind."""
    tr = m.bvh(); rows = range(9) if q == 0 else (0, 2, 4, 6, 8) if q == 1 else (1, 3, 5, 8); R = []
    for j in rows:
        P = []
        for i in range(n): a = TAU * i / n; t = abs(wrap_(a)); f, k = 1 - smooth(.10, 1.05, t), smooth(1.45, 2.75, t); r, h = [HOOD[0][j][c] * f + HOOD[2][j][c] * k + HOOD[1][j][c] * (1 - f - k) for c in (0, 1)]; P.append(B.neck(a, 0, 0) + V3(math.sin(a) * r, h, math.cos(a) * r))
        P = outside(tr, P, .010 + .016 * min(j, 8 - j) / 2) if j > 2 else P; R.append(m.ring(P, wt(B, P)))
    for j, (a, b) in enumerate(zip(R, R[1:])): m.bridge(a, b, slot="top", reg="under", tone=(.55, .80, 1, 1, 1, 1, 1, .92)[j] if q == 0 else 1)
@part("top:hoodie")
def hoodie(B, q):
    """A thick hooded sweatshirt: dropped wide sleeves, ribbed cuffs and hem that gather the cloth, a hood lying on the back, a pouch pocket and two cords."""
    m = shell(B, q, hem=3.10, sl=1.80, body=((3.10, .060), (3.24, .092), (3.45, .086), (3.72, .076), (4.1, .058), (4.5, .038)), sleeve=((0, .022), (.40, .046), (1.1, .056), (1.62, .062), (1.80, .040)), drape=.8, soft=5)
    if q == 0: crumple(m, [(1.10, .22, .020, 5.2), (1.66, .14, .016, 7.5)], .6); wave(m, 3.2, .008, 4)
    E = rims(m)
    if q < 3: tail(m, B, E["hem"], [(-.05, -.006), (-.03, .012), (.115, .000), (.125, -.022), (.05, -.030)] if q < 2 else [(-.02, .006), (.12, .0)], n=(36, 14, 10)[q], rib=.0035 * (q == 0), tone=.95, least=.04)
    for s in "LR":
        if q < 3: tail(m, B, E[s], [(-.03, .000), (-.015, .010), (.125, -.010), (.135, -.022), (.06, -.028)] if q < 2 else [(-.02, .004), (.13, -.006)], n=(20, 8, 6)[q], rib=.003 * (q == 0), tone=.95, least=.016)
    if q < 3: hood(m, B, q, (28, 14, 9)[q])
    if q < 2:
        t = m.bvh(); patch(m, B, t, [(-.34, up(3.17)), (.34, up(3.17)), (.20, up(3.62)), (-.20, up(3.62))], 6 if q == 0 else 3, 4 if q == 0 else 2, off=.012, puff=.022, reg="under", tone=1.0)
        if q == 0:
            for s in (1, -1): strip(m, B, m.bvh(), [(s * .335, up(3.24)), (s * .205, up(3.60))], .020, h=.008, reg="under", tone=.62, n=4)
            for s in (1, -1): A, N = hits(m.bvh(), [(s * lerp(.075, .10, i / 5), lerp(up(4.62), up(4.16) - .03 * s, i / 5)) for i in range(6)], 1, .014); tube(A, .011, 5, m=m, slot="white", reg="under", w=lambda p: B.weights(p, SKIN))
    return done(m, TRUNK + LONG, mats={"top": ["fleece", .94]}, sheet=("jacket", "jsleeve"))

def turnup(m, B, q, ring, wide=.13, thick=.030):
    """A sleeve rolled up twice: a thick soft band with a second fold in it."""
    rows = [(-wide, .000), (-wide + .004, thick * .85), (-wide * .62, thick * 1.15), (-wide * .52, thick * .80), (-wide * .42, thick * 1.10), (.004, thick * 1.05), (.022, thick * .45), (.004, -.014), (-.06, -.018)]
    return tail(m, B, ring, rows if q == 0 else [rows[0], rows[2], rows[5], rows[7]] if q == 1 else [rows[0], rows[2], rows[5]], n=(16, 8, 6)[min(q, 2)], tones=[.80, 1.03, .92, .86, 1.03, 1, .8, .45] if q == 0 else [.9, 1.03, .6][: 3 if q == 1 else 2])
def tails(front=.075, back=.115): return lambda a: front * gauss(a, .75) + back * gauss(pi - a, .85)
@part("top:shirt_rolled")
def shirt_rolled(B, q):
    """A casual shirt worn outside the trousers: sleeves rolled up over the elbow, collar open at the top button, a pocket, a hem with shirt tails."""
    m = shell(B, q, hem=3.06, sl=1.12, body=((3.06, .086), (3.45, .070), (3.75, .062), (4.1, .044), (4.5, .024)), sleeve=((0, .014), (.5, .040), (1.12, .052)), drape=.7); droop(m, 3.06, tails())
    v = vee(B, .125, .20, .0, 1.0); cut(m, v) if q < 2 else None
    if q == 0: crumple(m, [(.80, .22, .016, 5.5)], .2); wave(m, 3.0, .010, 5)
    E = rims(m); m.hem(.016, .06, keep=lambda p: dn(p[1]) > 4.4 or abs(p[0]) > .75) if q < 2 else None
    for s in "LR": turnup(m, B, q, E[s])
    if q > 1: far_collar(m, B, q, [(.0, .020), (.105, .034), (.112, .062), (-.02, .104)], dip=.10); return done(m, TRUNK + ("uparmA", "uparmB"))
    collar(m, B, q, gap=.20, stand=.105, tip=.150, at=.42, wide=.24, spread=.016); y0 = min(m.v[i][1] for i in E["hem"] if abs(m.v[i][0]) < .2 and m.v[i][2] > 0); placket(m, B, q, B.neck(0, 0)[1] - .17, y0 + .01, buttons=6)
    if q == 0: t = m.bvh(); patch(m, B, t, [(.150, up(4.08)), (.350, up(4.08)), (.350, up(4.36)), (.150, up(4.36))], 4, 3, off=.010); strip(m, B, m.bvh(), [(.145, up(4.345)), (.355, up(4.345))], .028, off=.010, h=.006, tone=.94, n=5); yoke(m, B)
    return done(m, TRUNK + ("uparmA", "uparmB"))
def yoke(m, B, y=4.53, wide=.40, drop=.02):
    """The seam across the shoulder blades."""
    strip(m, B, m.bvh(), [(lerp(-wide, wide, i / 10), up(y) - drop * math.cos(pi * (i / 10 - .5))) for i in range(11)], .022, -1, h=.007, tone=.90)

# necklines: functions that are positive where cloth is cut away
def dip(B, wide, front, back, pw=2.2):
    """A round neckline: half width at the shoulder, depth in front and at the back below the foot of the neck."""
    yc = B.neck(pi / 2, 0)[1] + .05; f0, b0 = B.neck(0, 0)[1], B.neck(pi, 0)[1]
    def g(p): b = lerp(yc - b0 + back, yc - f0 + front, smooth(-.12, .10, p[2])); return 1 - (abs(p[0]) / wide) ** pw - (max(0, yc - p[1]) / b) ** pw
    return g
def vee(B, wide, front, back=.02, bend=.85, x0=0.0):
    """A V: half width at the shoulder, depth of its tip; bend < 1 makes its sides a little hollow. x0: where the tip lies."""
    r = dip(B, wide, .02, back); yc = B.neck(pi / 2, 0)[1] + .05; y0 = B.neck(0, 0)[1] - front
    def g(p): k = (p[1] - y0) / (yc - y0); c = x0 * (1 - smooth(0, 1, k)); v = max(k, 0) ** bend - abs(p[0] - c) / wide + min(k, 0) * 3; return lerp(r(p), v, smooth(-.06, .08, p[2]))
    return g

@part("top:dress")
def dress(B, q):
    """A summery day dress: fitted bodice with short sleeves and a round neckline, a belt, a skirt that swings down to the knee."""
    m = shell(B, q, hem=3.46, sl=.72, body=((3.46, .030), (3.62, .026), (3.9, .032), (4.5, .022)), sleeve=((0, .014), (.45, .034), (.72, .046)), drape=.35); g = dip(B, .27, .20, .055)
    if q < 3: cut(m, g)
    E = rims(m); P = even([m.v[i] for i in E["neck"]], (34, 16, 12, 8)[q], at=V3(0, 4.8, .3)); m.hem(.014, .05, keep=lambda p: dn(p[1]) > 4.4 or dn(p[1]) < 3.6 and abs(p[0]) < .6) if q < 2 else None
    if q < 2: bind(m, B, soften(P, 2), [(-.030, .001), (-.026, .012), (.004, .014), (.012, .004), (.004, -.012)] if q == 0 else [(-.030, .002), (.004, .014), (.008, -.010)], tone=1.04)
    skirt(m, B, q, [(3.50, .034, 0, 0), (3.34, .046, .0, .0), (3.12, .046, .000, .012), (2.84, .044, .004, .045), (2.52, .046, .028, .085), (2.16, .056, .080, .120), (1.78, .060, .125, .150)] if q < 2 else [(3.50, .034, 0, 0), (2.95, .054, .02, .03), (1.78, .060, .115, .145)], (32, 16, 12, 8)[q], folds=(7, 5, 4, 3)[q], deep=(.050, .045, .040, .03)[q])
    bare(m, B, q, g) if q < 2 else None; n = (30, 16, 12, 8)[q]; A = [TAU * i / n for i in range(n)]; belt = lambda y, o: (lambda Q: m.ring(Q, wt(B, Q)))([V3(math.cos(a) * (girth(B, y, a) + o + FAR[q]), up(y), .03 + math.sin(a) * (girth(B, y, a) + o + FAR[q])) for a in A]); R = [belt(y, o) for y, o in ([(3.455, .036), (3.458, .060), (3.545, .056), (3.548, .032)] if q < 2 else [(3.45, .052), (3.55, .048)])]
    for a, b in zip(R, R[1:]): m.bridge(a, b, slot="acc", reg="torso")
    if q == 0: (p,), (nn,) = hits(m.bvh(), [(0, up(3.50))]); w = B.weights(p, SKIN); x, y = V3(1, 0, 0), V3(0, 1, 0); L = [p + nn * .012 + x * .062 * math.cos(a) + y * .050 * math.sin(a) for a in [TAU * i / 10 for i in range(11)]]; tube(L, .0085, 5, m=m, slot="metal", reg="torso", w=w, caps=(False, False))
    return done(m, TRUNK + ("uparmA", "thighA"), covers=(), mats={"acc": ["leather", .55]})

# ====================================================================== pictures ======================================================================
WHO = {"woman": dict(fem=1), "man": dict(masc=1), "child": dict(kid=1, masc=.1), "girl": dict(kid=1, fem=.25), "heavy": dict(masc=1, heavy=.9), "old": dict(fem=1, elder=1), "slim": dict(fem=1, slim=.8), "bigwoman": dict(fem=1, heavy=.8)}
SKINS = {"woman": ("#E9B48C", "#5A3520", "shoulder"), "man": ("#7A4A30", "#1C1412", "side"), "child": ("#F0C4A0", "#C08A48", "side"), "girl": ("#C98A62", "#3A1E16", "side"), "heavy": ("#E6B090", "#8A8078", "side"), "old": ("#EFCDB2", "#D8D4CC", "shoulder"), "slim": ("#C98A62", "#3A1E16", "side"), "bigwoman": ("#8A5A3C", "#1C1412", "side")}
TINT = ["#6C5CD0", "#1F9C8C", "#E06A34", "#D2477C", "#4F7FC0", "#C8A23A", "#5C8F4A", "#B2483E", "#8A6FC4", "#E8E2D4"]
def look(B, name, ids, opt):
    """A sheet: one row per garment (its id under it), one column per person, direction and pose. Bright green = a place without skin in the app (must never show)."""
    import bpy, importlib, hair, rig, clips; from mathutils import Matrix
    lin = lambda h: np.array([(lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)]); hx = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); to = lambda c: "#" + "".join(f"{int(round(max(0, min(1, x)) * 255)):02x}" for x in c); lum = lambda h: float(np.dot(hx(h), (.3, .59, .11)))
    q, made = int(opt.get("q", 0)), {}
    def get(n, lv=q):
        if (n, lv) not in made: made[(n, lv)] = {**hair.PARTS, **PARTS}[n](B, lv)
        return made[(n, lv)]
    near = opt.get("near", "torso"); W_, H_, cy, hh = {"torso": (300, 380, .70, .62), "body": (230, 520, .53, 1.14), "neck": (380, 330, .87, .30), "dress": (300, 480, .58, .92)}[near]; k = float(opt.get("size", 1)); W_, H_ = int(W_ * k), int(H_ * k); who = opt.get("who", "woman,man").split(","); turns = [float(x) for x in opt.get("turn", "25,180").split(",")]; poses = opt.get("pose", "idle@0.1").split(","); hh *= float(opt.get("zoom", 1)); cy += float(opt.get("lift", 0))
    sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; sc.render.engine = "CYCLES"; sc.cycles.samples = int(opt.get("spp", 10)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 2; sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y = W_, H_; wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes["Background"].inputs[0].default_value = (*lin("#b4c4d2"), 1); wd.node_tree.nodes["Background"].inputs[1].default_value = .8
    sun = bpy.data.lights.new("s", "SUN"); sun.energy = 2.8; sun.angle = .06; sun.color = (1, .94, .86); so = bpy.data.objects.new("s", sun); bpy.context.collection.objects.link(so); cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; co = bpy.data.objects.new("c", cam); bpy.context.collection.objects.link(co); sc.camera = co; mats = {}
    def mat(ro, me):
        if (ro, me) not in mats: mt = bpy.data.materials.new("m"); mt.use_nodes = True; nt = mt.node_tree; bs = nt.nodes["Principled BSDF"]; at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "col"; nt.links.new(at.outputs[0], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = ro; bs.inputs["Metallic"].default_value = me; mats[(ro, me)] = mt
        return mats[(ro, me)]
    def draw(P, m, cols, sf):
        me = bpy.data.meshes.new("p"); me.from_pydata([(p[0], -p[2], p[1]) for p in P], [], [list(f) for f in m.f]); ca = me.color_attributes.new("col", "FLOAT_COLOR", "CORNER"); buf = np.ones((len(me.loops), 4), "f4"); keys, li = {}, 0
        for i, (f, a) in enumerate(zip(m.f, m.a)):
            buf[li:li + len(f), :3] = lin(cols.get(a[0], "#ff00ff")) * a[1]; li += len(f); s = sf.get(a[0]) or SLOT[a[0]]; kk = (round(s[1], 2), s[2] if len(s) > 2 else SLOT[a[0]][2] if a[0] not in sf else 0)
            if kk not in keys: keys[kk] = len(me.materials); me.materials.append(mat(*kk))
            me.polygons[i].material_index = keys[kk]
        ca.data.foreach_set("color", buf.ravel()); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); ob = bpy.data.objects.new("p", me); bpy.context.collection.objects.link(ob); return ob
    def goals(spec):
        n, t = (spec.split("@") + ["0"])[:2]
        if n in clips.CLIPS: return clips.CLIPS[n]["fn"](float(t))
        if n == "sit": return dict(hips=(0, -1.42, -.30), footL=dict(at=(.02, 0, 1.12), yaw=.08, pole=(.05, 1, .6)), footR=dict(at=(.02, 0, 1.12), yaw=.08, pole=(.05, 1, .6)), armL=clips.hang(.45, .14, .85), armR=clips.hang(.45, .14, .85))
        return dict(clips.CLIPS["idle"]["fn"](0), armL=clips.hang(1.5, .5, .4), armR=clips.hang(.1, .1, 1.5))      # reach: one arm up, one bent
    def posed(P, Wt, mix, spec):
        L, hp, e = rig.solve(goals(spec)); JJ = B.joints(mix); G, X = {"root": np.eye(3)}, {"root": V3(0, 0, 0)}
        for b in BONES[1:]: p = PARENT[b]; X[b] = X[p] + G[p] @ (JJ[b] - JJ[p]) + (hp if b == "hips" else 0); G[b] = G[p] @ L.get(b, np.eye(3))
        P, Wt = np.asarray(P), np.asarray(Wt); out = np.zeros_like(P); [np.add(out, Wt[:, i:i + 1] * ((P - JJ[b]) @ G[b].T + X[b]), out=out) for i, b in enumerate(BONES)]; return out
    sheet = np.ones((H_ * len(ids), W_ * len(who) * len(turns) * len(poses), 4), "f4"); tmp = os.path.join(OUT, "_t.png"); os.makedirs(OUT, exist_ok=True); extra = [x for x in opt.get("with", "bottom:jeans").split("+") if x]
    for ri, n in enumerate(ids):
        ci = 0; tint = TINT[(ri + int(opt.get("tint", 0))) % len(TINT)] if "top" not in opt else "#" + opt["top"]; ps = [n] + [x for x in extra if not (x.startswith("bottom") and n in ("top:dress", "top:sundress"))]; hide = set(); [hide.update(get(x)[1].get("meta", {}).get("hide", ())) for x in ps]
        for w in who:
            skin, hc, sty = SKINS[w]; mix = WHO[w]; cols = dict(skin=skin, hair=hc, top=tint, top2=to(hx(tint) * .82) if lum(tint) > .72 else to(hx(tint) * .72 + .28), bottom="#46597A", bottom2="#36455F", button="#B9B2A4" if lum(tint) > .85 else "#EFE9DC", white="#FBF8F1", acc="#F2B33D", metal="#C9CDD6", gold="#E8B437", dark="#3A3340", black="#26232B", eye="#F4F0EA", cream="#F6EBD2", shoes="#F1EDE4", shoes2="#D8D2C6", sole="#EFE8DA", leather="#8C5A34", neck="#D94848", jacket="#4A5A48", jacket2="#6A7A68")
            b = B.as_mesh([z for z in ZONES if z not in hide]); zn = [z for z in B.zone if z not in hide]; cols["lash"] = "#19E04A"
            b.a = [("lash", 1, "") if z in ("chest", "belly", "hips") else ("bottom", 1, "") if z[:5] in ("thigh", "shinA") and not n.endswith("dress") else ("eye" if B.slot[f[0]] == "eye" else "skin", 1.0, "") for f, z in zip(b.f, zn)]
            for spec in poses:
                V_ = lambda P, Wt: posed(B.shaped(P, Wt, mix), Wt, mix, spec); obs = [draw(V_(b.v, b.w), b, cols, {})]
                for x in ps + (["style:" + sty] if opt.get("hair", "1") == "1" else []): m, kw = get(x, 2 if x.startswith("style") else q); m = m.copy(); keep = [i for i, t in enumerate(m.a) if not (x.startswith("bottom") and t[2] in get(n)[1]["meta"].get("covers", ()))]; m.f = [m.f[i] for i in keep]; m.a = [m.a[i] for i in keep]; obs.append(draw(V_(m.v, m.w), m, cols, kw.get("meta", {}).get("mats", {})))
                hd = V_(np.array([B.SC]), [W(head=1)])[0]; tall = hd[1] if spec.split("@")[0] != "sit" else hd[1] + 1.2; tgt = V3(hd[0] * .6, hd[1] - tall * (1 - cy), 0)
                for tr in turns:
                    r, el = math.radians(tr), math.radians(float(opt.get("up", 5))); d = V3(math.sin(r) * math.cos(el), math.sin(el), math.cos(r) * math.cos(el)); e = tgt + d * 14; x = unit(np.cross(V3(0, 1, 0), d)); y = np.cross(d, x); Bx = lambda v: (v[0], -v[2], v[1]); M = Matrix([[Bx(x)[i], Bx(y)[i], Bx(d)[i], Bx(e)[i]] for i in range(3)] + [[0, 0, 0, 1]]); co.matrix_world = M; h_ = tall * hh; cam.ortho_scale = h_ * max(1, W_ / H_); cu = bpy.data.curves.new("t", "FONT"); cu.body = n.split(":")[1] + (f"  {w}" if ci == 0 or len(who) > 1 else ""); cu.size = h_ * .045; tx = bpy.data.objects.new("t", cu); bpy.context.collection.objects.link(tx); tx.matrix_world = M @ Matrix.Translation((-h_ * W_ / H_ * .47, -h_ * .485, -2)); cu.materials.append(mat(1.0, 0)); so.rotation_euler = (math.radians(50), 0, math.radians(38) + r)
                    sc.render.filepath = tmp; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(tmp); a = np.empty(W_ * H_ * 4, "f4"); im.pixels.foreach_get(a); bpy.data.images.remove(im); y0 = H_ * (len(ids) - 1 - ri); a = a.reshape(H_, W_, 4); a[:, 0] = a[0] = 1; sheet[y0:y0 + H_, ci * W_:(ci + 1) * W_] = a; ci += 1; bpy.data.objects.remove(tx); bpy.data.curves.remove(cu)
                for o in obs: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        print(n, "triangles", sum(len(f) - 2 for f in get(n)[0].f), flush=True)
    os.remove(tmp); sheet[..., 3] = 1; im = bpy.data.images.new("o", sheet.shape[1], sheet.shape[0]); im.pixels.foreach_set(sheet.ravel()); im.filepath_raw = os.path.join(OUT, f"tops-{name}.jpg"); im.file_format = "JPEG"; im.save(filepath=os.path.join(OUT, f"tops-{name}.jpg"), quality=88); print("picture", sheet.shape)
if __name__ == "__main__":
    import base, time; import clothes_tops as me
    a = sys.argv[sys.argv.index("--") + 1:]; t0 = time.time(); B_ = base.load(); opt = dict(x.split("=", 1) for x in a[1:] if "=" in x); want = [x if ":" in x else "top:" + x for x in a[1].split(",")] if a[1] != "all" else [n for n in PARTS if OWNER.get(n) == "clothes_tops"]
    if opt.get("count"): [print(n, " / ".join(str(sum(len(f) - 2 for f in PARTS[n](B_, q)[0].f)) for q in range(4)), flush=True) for n in want]
    else: me.look(B_, a[0], want, opt)
    print("time", round(time.time() - t0, 1))
