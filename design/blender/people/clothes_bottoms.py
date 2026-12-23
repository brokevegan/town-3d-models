# Town people: trousers and skirts (ids: PARTS2.bottom in js/cast2/parts.js; the jeans are the example in clothes.py).
#   python design/blender/any.py --online design/blender/people/build.py clothes_bottoms                      builds all
#   python design/blender/any.py --online design/blender/people/clothes_bottoms.py look NAME skirt,cargo who=woman,child turn=30,180 pose=idle,walk@.1 near=legs q=0
#   python design/blender/any.py --online design/blender/people/clothes_bottoms.py check all                  does skin or shirt come through in walk, run and sit?
# How they are cut (all heights are pattern heights):
#   legs(…)   trousers: rings round the trunk that part into two legs. `prof` is the cut of a leg: rows (height, half width, half depth, shift outwards,
#             shift forwards, share), share 0 = follows the leg, 1 = falls free as a tube of that size. `rows` are the rings: (height, push outwards, tilt, direction
#             of the tilt), so folds at knee and shoe are part of the shape.
#   skirt(…)  a cone that falls from the widest place of hips and seat; `folds` are its columns, so every fold has its own rows of points.
#             Its points follow the legs completely below the hips (left half the left leg, soft in the middle): no leg can come through, and the hem swings with every step.
#   bib(…)    upper part of dungarees and pinafore. It is laid over the real example shirt with a gap, below the layer of the jackets.
#   On(m)     finds places on the finished cloth for pockets, flaps, patches, seams, buttons; they take the bone weights of the cloth below them.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from clothes import *
pi, TAU = math.pi, 2 * math.pi
ALL_LEG = ["hips", "thighA", "thighB", "shinA", "shinB"]
count = lambda m: sum(len(f) - 2 for f in m.f)
rad = math.radians

# ---------- the body as cloth feels it ----------
def wave(V, k):
    """A smooth closed curve through equally spaced values, without details finer than k waves round the body."""
    a = np.fft.rfft(np.asarray(V, float)) / len(V); a = a[:k + 1]; j = np.arange(len(a)); f = np.where(j == 0, 1, 2); return lambda t: float((f * (a.real * np.cos(j * t) - a.imag * np.sin(j * t))).sum())
class Under:
    """Smooth sections of the body, each measured once. a: direction, 0 = outside of the left leg (the figure's left), pi/2 = front."""
    def __init__(s, B): s.B, s.c = B, {}
    def keep(s, key, fn):
        if key not in s.c: s.c[key] = fn()
        return s.c[key]
    def axis(s, y):
        y = up(y); a, b, c = J["legL"], J["shinL"], J["footL"]; o = lerp(b, a, (y - b[1]) / (a[1] - b[1])) if y > b[1] else lerp(c, b, (y - c[1]) / (b[1] - c[1])); return V3(a[0], y, o[2])
    def _leg(s, i): return s.keep(("leg", i), lambda: wave([s.B._out(s.axis(i * .05), V3(math.cos(t), 0, math.sin(t)), ("legL", "footL", "torso"), .42, .2) for t in [TAU * k / 24 for k in range(24)]], 3))
    def leg(s, y, a): k = max(.34, min(2.74, y)) / .05; i = int(k); return lerp(s._leg(i)(a), s._leg(i + 1)(a), k - i)
    MID = lambda s, y: V3(0, up(y), lerp(.03, -.05, smooth(4.6, 4.9, y)))
    def trunk(s, y, a, drape=0.0):
        """Distance of the cloth-covered trunk from its middle; drape 1 = pulled straight from bulge to bulge."""
        y = round(y, 2)
        def go(): r = np.array([np.linalg.norm(p - s.MID(y)) for p in s.B.hang(y, 0, drape, 36)]); R_ = [np.roll(r, k) for k in range(-3, 4)]; return wave(np.maximum(r, np.minimum(np.max(R_[:4], axis=0), np.max(R_[3:], axis=0)) - .026), 9)      # no dent where the two halves of the body meet
        return s.keep(("trunk", y, drape), go)(a)
    def _hull(s, y):
        def go():
            P = np.array([(p - s.MID(y))[[0, 2]] for p in s.B.ring(y, 0, 48)]); A = np.arange(48) * TAU / 48; D = np.column_stack([np.cos(A), np.sin(A)]); h = (P @ D.T).max(axis=0); return np.array([min(h[k] / math.cos(A[k] - t) for k in range(48) if math.cos(A[k] - t) > .2) for t in A])
        return s.keep(("hull", y), go)
    def fall(s, y, a):
        """Like trunk, but cloth that falls free from the widest place above it (both legs together)."""
        def go():
            F, r = {}, None
            for i in range(35, 2, -1): h = s._hull(round(i * .1, 1)); r = h if r is None else np.maximum(h, r - (.004 if i > 28 else 0)); F[i] = wave(r, 6)
            return F
        F = s.keep("fall", go); k = max(.3, min(3.49, y)) * 10; i = int(k); return lerp(F[max(3, i)](a), F[min(35, i + 1)](a), k - i)
    def w_leg(s, y, a): o = s.axis(max(.30, min(2.8, y))); v = V3(math.cos(a), 0, math.sin(a)); return s.B.weights(o + v * s.leg(y, a), ("torso", "legL", "footL"))
_U = {}
def body_of(B):
    if id(B) not in _U: _U.clear(); _U[id(B)] = Under(B)
    return _U[id(B)]
import clothes
SHIRT = clothes.shirt      # the example shirt, also when clothes_tops.py brings its own
_SH = {}
def shirt_of(B, q):
    """The example shirt of the same level (without its collar): what dungarees and pinafore lie on."""
    if (id(B), q) not in _SH: m = SHIRT(B, q)[0]; k = [i for i, a in enumerate(m.a) if a[2] != "collar"]; m.f, m.a = [m.f[i] for i in k], [m.a[i] for i in k]; _SH[(id(B), q)] = (m, m.bvh())
    return _SH[(id(B), q)]
def swap(w): perm = [BI[b[:-1] + {"L": "R", "R": "L"}[b[-1]]] if b[-1] in "LR" and b[:-1] else i for i, b in enumerate(BONES)]; return w[perm]

def tucked(m, B, q, lo=2.88, gap=.014):
    """Trousers and skirts stay under the hem of the tops: from the middle outwards they end before the example shirt begins."""
    U, t = body_of(B), shirt_of(B, q)[1]
    for i, p in enumerate(m.v):
        y = dn(p[1])
        if y < lo or y > 3.6: continue
        o = U.MID(max(y, 3.04)); d = (p - o) * V3(1, 0, 1); r = np.linalg.norm(d); d = d / r; h = t.ray_cast(Vector(o), Vector(d), 1.2)
        if h[0] is not None: k = h[3] - gap + max(0, 2.96 - y) * .55; m.v[i] = p - d * (r - k) if r > k else p
    return m

# ---------- trousers ----------
SEG = [(24, 3), (16, 1), (12, 1), (8, 1)]      # columns round the trunk, points between front and back under the crotch
LEGA = {16: [TAU * i / 16 for i in range(16)], 10: [rad(d) for d in (0, 45, 90, 130, 158, 180, 202, 230, 270, 315)], 8: [TAU * i / 8 for i in range(8)], 6: [TAU * i / 6 for i in range(6)]}
WAIST = 3.07      # above this a top that covers "waist" hides trousers and skirts (tops reach down to 3.00)
BAND = ((3.375, 0), (3.385, .010), (3.46, .010))
def legs(B, q, prof, rows, trunk=(2.92, 3.07, 3.22), band=BAND, off=.026, ease=.030, drape=.30, crotch=2.82, slot="bottom", flute=None, side=None, free=0.0, wide=None, upper=None, topA=None, w_soft=1):
    """-> mesh with .legs = rings of the left and the right leg (from above to below), .trunk = rings of the trunk from below."""
    U = body_of(B); m = Mesh(); N, MID = SEG[q]; n = N // 2 + 1 + MID; A = LEGA[n]; off, ease = F(off), F(ease); prof = table(prof); up_ = [(y, 0) for y in trunk] + list(band); R = []
    ta = lambda i, v=0: TAU * i / N if topA is None else topA(TAU * i / N, v)
    def tw(p, y): return B.weights(p, ("torso", "legL", "legR"))
    for y, o in up_:
        P = []
        for i in range(N): a = ta(i); r = wide(y, a) if wide else U.trunk(y, a, drape) + off(y) + o; P.append(U.MID(y) + V3(math.cos(a), 0, math.sin(a)) * r)
        R.append(m.ring(P, [tw(p, y) for p in P]))
    if upper: R += upper(m, N)
    for lo, hi, y in zip(R, R[1:], [y for y, _ in up_] + [9] * 40): m.bridge(hi, lo, slot=slot, reg="waist" if y > WAIST - .001 and not upper else "")
    f, b = m.v[R[0][N // 4]], m.v[R[0][3 * N // 4]]; C = V3(0, up(crotch), (f[2] + b[2]) / 2); cw = W(hips=.6, legL=.2, legR=.2)
    mid = [m.vert(C, cw)] if MID == 1 else [m.vert(V3(0, lerp(C[1], f[1], .30), lerp(C[2], f[2], .66)), cw), m.vert(C, cw), m.vert(V3(0, lerp(C[1], b[1], .30), lerp(C[2], b[2], .66)), cw)]
    L = R[0]; first = {1: L[:N // 4 + 1] + mid + L[3 * N // 4:], -1: [L[(N // 2 - i) % N] for i in range(N // 4 + 1)] + mid + [L[(3 * N // 4 - i) % N] for i in range(N // 4)]}; m.legs = {}
    for sg in (1, -1):
        prev = first[sg]; m.legs[sg] = [prev]
        for k, row in enumerate(rows):
            y0, out, tilt, a0 = (tuple(row) + (0, 0, 0))[:4]; P, Ws = [], []
            if side and sg < 0: y0, out, tilt, a0 = side(k, y0, out, tilt, a0)
            for i, a in enumerate(A):
                y = y0 + tilt * math.cos(a - a0); hw, hd, dx, dz, k_ = prof(y); o = U.axis(y); v = V3(math.cos(a), 0, math.sin(a)); p = lerp(o + v * (U.leg(y, a) + ease(y)), o + V3(dx + hw * v[0], 0, dz + hd * v[2]), k_)
                p = p + v * (out + (flute(a, y, sg) if flute else 0)); p[0] = max(.016, p[0]); P.append(p * V3(sg, 1, 1)); w = U.w_leg(y, a); w = wmix(w, leg_w(y), free * smooth(2.4, 1.9, y)) if free else w; Ws.append(w if sg > 0 else swap(w))
            r = m.ring(P, Ws); m.bridge(*((prev, r) if sg > 0 else (r, prev)), slot=slot, reg="leg" + "LR"[sg < 0]); prev = r; m.legs[sg].append(r)
    m.trunk = R; m.U = U
    if q == 0 and w_soft: m.even_weights(w_soft)
    return m
def on_shoe(m, high=.100, low=.012, y0=.26, y1=.62):
    """The hem lies on the shoe: higher in front, lower at the heel."""
    return m.map(lambda p: p + V3(0, high * smooth(-.06, .20, p[2]) * smooth(y1, y0, p[1]), low * smooth(.6, .3, p[1])) if p[1] < y1 else p)

# ---------- things on the cloth ----------
class On:
    """Places on the finished cloth: .leg(side, y, a) and .trunk(y, a) -> (point, normal, weights)."""
    def __init__(s, m, U): s.U, s.T, s.V, s.W, s.N = U, [f for f, _ in m.tris()], [p.copy() for p in m.v], [w.copy() for w in m.w], m.normals(); s.t = BVHTree.FromPolygons([Vector(p) for p in s.V], [list(f) for f in s.T])
    def ray(s, o, d, most=1.6):
        d = unit(d); h = s.t.ray_cast(Vector(o + d * most), Vector(-d), most); h = h if h[0] is not None else s.t.find_nearest(Vector(o + d * .4)); p = np.array(h[0]); f = s.T[h[2]]; k = np.array([1 / (np.linalg.norm(s.V[i] - p) + 1e-3) ** 1.5 for i in f]); k /= k.sum(); n = unit(sum(s.N[i] * x for i, x in zip(f, k))); n = n if n @ d > 0 else -n; return p, n, sum(s.W[i] * x for i, x in zip(f, k))
    def leg(s, sg, y, a): return s.ray(s.U.axis(y) * V3(sg, 1, 1), V3(sg * math.cos(a), 0, math.sin(a)))
    def trunk(s, y, a): return s.ray(s.U.MID(y), V3(math.cos(a), 0, math.sin(a)))
def facing(m, ids, n, **k):
    """A face that looks along n."""
    p = [m.v[i] for i in ids]; c = sum((np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1)), V3(0, 0, 0)); m.face(ids if c @ n >= 0 else ids[::-1], **k)
def patch(m, G, h=.016, slot="bottom", tone=1.0, reg="", rim=True, open_=()):
    """A piece of cloth lying on the garment: pocket, flap, knee patch. G: rows of places (On); h: how thick, a number or a function (row, column) of 0..1; its sides go down to the cloth."""
    J_, I = len(G), len(G[0]); hh = h if callable(h) else (lambda v, u: h); T = [[m.vert(p + n * hh(j / (J_ - 1), i / (I - 1)), w) for i, (p, n, w) in enumerate(r)] for j, r in enumerate(G)]
    for j in range(J_ - 1):
        for i in range(I - 1): facing(m, (T[j][i], T[j][i + 1], T[j + 1][i + 1], T[j + 1][i]), G[j][i][1], slot=slot, tone=tone, reg=reg)
    if rim:
        E = [(0, i) for i in range(I)] + [(j, I - 1) for j in range(1, J_)] + [(J_ - 1, i) for i in range(I - 2, -1, -1)] + [(j, 0) for j in range(J_ - 2, 0, -1)]; c = np.mean([G[j][i][0] for j, i in E], axis=0); lo = [m.vert(G[j][i][0] - G[j][i][1] * .005, G[j][i][2]) for j, i in E]
        for x in range(len(E)): y = (x + 1) % len(E); a, b = E[x], E[y]; facing(m, (T[a[0]][a[1]], T[b[0]][b[1]], lo[y], lo[x]), (G[a[0]][a[1]][0] + G[b[0]][b[1]][0]) / 2 - c, slot=slot, tone=tone * .90, reg=reg)
    return T
def grid(fn, us, vs): return [[fn(u, v) for u in us] for v in vs]
def strip(m, L, w, slot="bottom", tone=1.0, reg="", h=.004):
    """A flat, narrow seam or stripe along places L."""
    P = [p for p, _, _ in L]; n = len(P); R = []
    for i, (p, nn, wt_) in enumerate(L): s = unit(np.cross(unit(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]), nn)); R.append(m.ring([p - s * w / 2 + nn * h, p + s * w / 2 + nn * h], wt_))
    for i, (a, b) in enumerate(zip(R, R[1:])): facing(m, (a[0], a[1], b[1], b[0]), L[i][1], slot=slot, tone=tone, reg=reg)
def split_waist(m, k0=0):
    """Whatever was laid on the cloth above the cut goes with the waist."""
    for i in range(k0, len(m.f)):
        if m.a[i][2] == "" and dn(np.mean([m.v[j][1] for j in m.f[i]])) > WAIST: m.a[i] = (m.a[i][0], m.a[i][1], "waist")
def loops(m, on, A, y0=3.355, y1=3.475, w=.040, h=.016, slot="bottom"):
    """Belt loops on the waistband."""
    for a in A:
        p, n, wt_ = on.trunk(y0, a); q, n2, w2 = on.trunk(y1 - .02, a); ribbon(m, [p, lerp(p, q, .5) + n * .006, q + V3(0, .012, 0)], [n, n, n2], w, slot, reg="waist", h=h, ws=[wt_, wt_, w2])

# ---------- skirts ----------
def folds_even(n, q, pt=.30):
    """Columns of n equal, soft folds: (direction, wave -1 … 1)."""
    d = TAU / n; C = []
    for i in range(n): C += [(i * d - pt * d, .72), (i * d, 1), (i * d + pt * d, .72), (i * d + d / 2, -1)] if q == 0 else [(i * d, 1), (i * d + d / 2, -1)]
    return C
def folds_free(n, q, seed=4, spread=.32):
    """The same with folds of different width and depth, as soft cloth falls."""
    r = np.random.default_rng(seed); w = 1 + r.uniform(-spread, spread, n); w = w / w.sum() * TAU; at = np.cumsum(w) - w / 2 + pi / 2 - w[0] / 2; h = r.uniform(.62, 1.0, n); lo = r.uniform(-1, -.55, n); C = []
    for i in range(n): C += [(at[i] - .27 * w[i], .66 * h[i]), (at[i], h[i]), (at[i] + .25 * w[i], .70 * h[i]), (at[i] + w[i] / 2, lo[i])] if q == 0 else [(at[i], h[i]), (at[i] + w[i] / 2, lo[i])]
    return C
def follow(U, X=.42, knee=None, hip=(3.02, 2.56)):
    """Bone weights of a skirt: the hips above, the legs below; X = how far from the middle a point follows its own leg completely. knee: (from, to, share): the hem goes over to the shins, so it falls over the knees of a person who sits."""
    def w(p, y):
        k = .5 + .5 * math.copysign(smooth(0, X, abs(p[0])), p[0]); s = smooth(knee[0], knee[1], y) * knee[2] if knee else 0; low = W(legL=k * (1 - s), shinL=k * s, legR=(1 - k) * (1 - s), shinR=(1 - k) * s); t = smooth(hip[0], hip[1], y); return low if t >= 1 else wmix(U.B.weights(p, ("torso", "legL", "legR")), low, t)
    return w
def skirt(B, q, ys, cols, flare, amp, w, off=.030, zone=lambda y: "waist" if y > WAIST - .001 else "", power=1.0, start=2.90, slot="bottom", hem=None, tone=lambda y, c: 1.0):
    """ys: heights of the rings from above to below; flare: how far the hem stands out (sideways, front and back); amp: depth of the folds at the hem."""
    U = body_of(B); m = Mesh(); off = F(off); y1 = ys[-1]; R = []; hem = hem or (lambda a: 0)
    for y in ys:
        t = max(0, (start - y) / (start - y1)); P = []; tp = t ** power
        for a, c in cols: yy = y + hem(a) * t ** 3; r = U.fall(yy, a) + off(yy) + tp * (flare[0] * math.cos(a) ** 2 + flare[1] * math.sin(a) ** 2) + amp * smooth(0, 1, t * 1.05) ** .8 * c; P.append(U.MID(3) * V3(1, 0, 1) + V3(r * math.cos(a), up(yy), r * math.sin(a)))
        R.append(m.ring(P, [w(p, dn(p[1])) for p in P]))
    for k, (a, b) in enumerate(zip(R, R[1:])):
        for i in range(len(a)): j = (i + 1) % len(a); m.face((a[i], a[j], b[j], b[i]), slot=slot, tone=tone((ys[k] + ys[k + 1]) / 2, (cols[i][1] + cols[j][1]) / 2), reg=zone((ys[k] + ys[k + 1]) / 2))
    m.U = U; m.trunk = R[::-1]; return m
def lining(m, B, q, to=2.20, slot="bottom2"):
    """Short dark shorts below a skirt: nobody sees a gap when a person sits, climbs or jumps."""
    if q > 1: return
    x = legs(B, 2 + q, [(3, .3, .3, 0, 0, 0), (1, .3, .3, 0, 0, 0)], [(2.56,), (to,)] if q == 0 else [(to,)], trunk=(2.92, 3.07), band=(), off=.014, ease=.014, crotch=2.84, slot=slot); x.paint(lambda c, a: (a[0], .45, a[2] or "")); m.add(x)
def ring_at(B, U, y, N, off, drape, extra=0): return [U.MID(y) + V3(math.cos(a), 0, math.sin(a)) * (U.trunk(y, a, drape) + off + extra) for a in [TAU * i / N for i in range(N)]]
def waistband(m, B, U, N, off, drape=.4, ys=(3.36, 3.37, 3.47, 3.475), out=(.006, .016, .016, .004), slot="bottom", tone=1.04, reg="waist"):
    R = []
    for y, o in zip(ys, out): P = ring_at(B, U, y, N, off, drape, o); R.append(m.ring(P, [B.weights(p, SKIN) for p in P]))
    for a, b in zip(R[1:], R): m.bridge(a, b, slot=slot, tone=tone, reg=reg)
    return R

# ---------- the upper part of dungarees and pinafore ----------
GAP = (.024, .028, .044, .050)      # straps above the shoulder of the shirt
OVER = table([(2.90, .100), (3.0, .104), (3.45, .088), (3.75, .080), (4.1, .062), (4.5, .044)])
def over(B, q):
    """Smooth surface that lies over the usual tops: over(y, a) = distance from the middle (as in Under.trunk). The straps use it as well."""
    U = body_of(B)
    def go():
        t = shirt_of(B, q)[1]; Y = np.arange(2.80, 4.86, .07); A = np.arange(48) * TAU / 48; R = np.zeros((len(Y), 48))
        for j, y in enumerate(Y):
            for i, a in enumerate(A): d = V3(math.cos(a), 0, math.sin(a)); h = t.ray_cast(Vector(U.MID(y)), Vector(d), 1.1); R[j, i] = max(U.trunk(y, a, .9) + float(OVER(y)[0]), (h[3] + .022) if h[0] is not None else 0)
        S = R.copy(); mean = lambda S: (S + np.roll(S, 1, 1) + np.roll(S, -1, 1) + np.vstack([S[:1], S[:-1]]) + np.vstack([S[1:], S[-1:]])) / 5
        for _ in range(7): S = np.maximum(mean(S), R - .004)
        for _ in range(2): S = mean(S)
        return Y, S + (0, .004, .022, .03)[q]
    Y, S = U.keep(("over", q), go)
    def f(y, a): v = max(0, min(len(Y) - 1.001, (y - Y[0]) / .07)); j = int(v); u = (a % TAU) / TAU * 48; i = int(u) % 48; k = u - int(u); r = lambda j: S[j, i] * (1 - k) + S[j, (i + 1) % 48] * k; return lerp(r(j), r(j + 1), v - j)
    return f
def bib(B, q, edge, y0, spread, rows):
    """-> upper(m, N): rings from height y0 up to the cut edge. edge(d): height of the upper edge, d = angle from the front middle (0) to the middle of the back (pi);
    spread(d, v): where a column that starts at angle d stands at v (0 below ... 1 at the edge)."""
    U, O = body_of(B), over(B, q)
    def up_(m, N):
        R = []
        for v in rows:
            P = []
            for i in range(N): t = TAU * i / N - pi / 2; t = (t + pi) % TAU - pi; sg = 1 if t >= 0 else -1; d = spread(abs(t), v); y = lerp(y0, edge(d), v); a = pi / 2 + sg * d; P.append(U.MID(y) + V3(math.cos(a), 0, math.sin(a)) * O(y, a))
            R.append(m.ring(P, [B.weights(p, SKIN) for p in P]))
        return R
    return up_
def behind(m, B, d=.62, y1=4.72):
    """Bib and straps at the sides and at the back get the region "arm": every jacket with sleeves hides it, so they need no room below it. In an open jacket the front stays."""
    for i, (f, a) in enumerate(zip(m.f, m.a)):
        c = np.mean([m.v[j] for j in f], axis=0)
        if dn(c[1]) > 3.15 and a[2] == "" and (abs(math.atan2(c[0], c[2] + .03)) > d or dn(c[1]) > y1): m.a[i] = (a[0], a[1], "armL")
def plain_uv(p, a, c): return cloth_uv(p, (a[0], a[1], "") if a[2][:3] == "arm" else a, c)
def straps(m, B, q, front, back, w=.115, x=.315, slot="bottom", h=None, tone=1.0, cross=True, n=None):
    """Two straps from the bib over the shoulders to the back; front and back: (angle from the middle, height) of their ends."""
    U = body_of(B); O = over(B, q); t = shirt_of(B, q)[1]; h = h or (.018, .018, .02, .02)[q]; n = n or [15, 9, 6, 4][q]; g = GAP[q]; C = V3(0, up(4.20), -.03); ends = []
    def on(xx, yy, zz, s): d = V3(0, math.sin(s), math.cos(s)); o = V3(xx, yy, zz); r = t.ray_cast(Vector(o + d * 1.4), Vector(-d), 1.4); return (np.array(r[0]), np.array(r[1]) if np.array(r[1]) @ d > 0 else -np.array(r[1])) if r[0] is not None else (o + d * .35, d)
    for sg in (1, -1):
        a = pi / 2 - sg * front[0]; ra = O(front[1], a); xf = math.cos(a) * ra; xb = (-sg if cross else sg) * math.sin(back[0]) * O(back[1], -pi / 2); P, Ns = [], []
        for i in range(n):
            u = i / (n - 1); s = lerp(0, pi, u); yy = lerp(up(front[1]), up(back[1]), smooth(.5, 1, u)) if u > .5 else lerp(up(front[1]), C[1], smooth(.02, .30, u)); xx = lerp(xf, sg * x, smooth(0, .42, u)) if u < .5 else lerp(sg * x, xb, smooth(.52, 1.0, u)); p, nn = on(xx, yy, C[2], s); P.append(p); Ns.append(nn)
        for _ in range(3): Ns = [unit(Ns[max(i - 1, 0)] + 2 * Ns[i] + Ns[min(i + 1, n - 1)]) for i in range(n)]; P = [P[i] if i in (0, n - 1) else P[i] * .5 + (P[i - 1] + P[i + 1]) * .25 for i in range(n)]
        lift = [g + (.012 if sg > 0 and cross and u > .72 else 0) + (.010 if q < 2 else .02) * math.sin(pi * u) for u in np.linspace(0, 1, n)]; Q = [p + nn * l for p, nn, l in zip(P, Ns, lift)]
        for i, p in enumerate(Q): y = dn(p[1]); c = U.MID(y); a = math.atan2(p[2] - c[2], p[0]); r = math.hypot(p[2] - c[2], p[0]); k = smooth(4.62, 4.40, y); Q[i] = p + V3(math.cos(a), 0, math.sin(a)) * k * max(0, O(y, a) + (.004 if i / (n - 1) < .5 else .008) - r)
        k0 = len(m.f); ribbon(m, Q, Ns, w, slot, reg="", h=h, tone=tone, ws=[B.weights(p, SKIN) for p in Q])
        for f in range(k0, len(m.f)):      # outwards
            i = min(n - 1, (f - k0) // 3); p = [m.v[j] for j in m.f[f]]; c = np.cross(p[1] - p[0], p[2] - p[0]); mid = np.mean(p, axis=0) - (Q[i] + Q[min(i + 1, n - 1)]) / 2
            if c @ (mid + Ns[i] * 1e-4) < 0: m.f[f] = tuple(reversed(m.f[f]))
        ends.append(((Q[0], Ns[0]), (Q[-1], Ns[-1]), unit(Q[1] - Q[0]), unit(Q[-2] - Q[-1])))
    return ends
def buckle(m, B, p, n, t, w=.115, slot="gold"):
    """A sliding metal loop and the round button that holds it: at the lower end of a strap (t = up along the strap)."""
    s = unit(np.cross(t, n)); wt_ = B.weights(p, SKIN); L = [p + s * a * w * .60 + t * b * .10 + n * .024 for a, b in ((-.42, -.95), (-1, -.05), (-1, .75), (1, .75), (1, -.05), (.42, -.95), (-.42, -.95))]; tube(L, .0095, 3, m=m, slot=slot, reg="", w=wt_, caps=(False, False)); button(m, p - t * .085 + n * .008, n, .030, wt_, slot, "")

# ---------- the parts ----------
def finish(m, B, q, sheet="trousers", hide=ALL_LEG, mats=None, uv=cloth_uv, covers=None):
    meta = dict(hide=list(hide), mats=mats or {}); (meta.update(covers=covers) if covers else None); return m, dict(uv=uv, sheet=sheet, meta=meta, asis=True)

@part("bottom:trousers")
def trousers(B, q):
    """Smart trousers: pleats at the waist, pressed creases front and back, slanted pockets, welt pockets, a straight leg that breaks softly on the shoe."""
    prof = [(2.9, .30, .30, 0, 0, 0), (2.6, .290, .300, .0, .0, .25), (2.2, .250, .275, 0, .0, .7), (1.64, .215, .245, 0, .0, .9), (1.0, .200, .235, 0, -.02, 1), (.5, .188, .225, 0, -.02, 1), (.2, .184, .222, 0, -.01, 1)]
    rows = [[(2.70,), (2.46,), (2.20,), (1.96, .002, .02, 1.6), (1.78, -.004, .05, 1.6), (1.62, .008, .05, 1.6), (1.46, -.002, .03, 1.6), (1.16,), (.86, .002), (.70, .010, .03, 1.2), (.60, -.008, .045, 1.2), (.48, .012, .05, 1.4), (.36, -.002, .02, 1.4), (.24,)],
            [(2.62,), (2.2,), (1.84,), (1.62, .006), (1.42,), (.92,), (.62, .010), (.42, -.002), (.24,)], [(2.5,), (1.95,), (1.62,), (1.1,), (.25,)], [(1.66,), (.25,)]][q]
    cr = lambda a, y, sg: (.032 if q == 0 else .022) * (gauss((a - pi / 2 + pi) % TAU - pi, .12) + gauss((a + pi / 2 + pi) % TAU - pi, .12)) * smooth(2.8, 2.4, y) if q < 3 else 0
    m = legs(B, q, prof, rows, trunk=[(2.92, 3.07, 3.22), (2.92, 3.07, 3.25), (2.92, 3.07), (2.92, 3.07)][q], band=BAND if q == 0 else ((3.38, .004), (3.46, .008)) if q == 1 else ((3.44, 0),), flute=cr, ease=lambda y: lerp(.030, .05, smooth(2.6, 2.0, y)), drape=.35)
    on_shoe(m); tucked(m, B, q); B.lift(m, .012 if q < 2 else .022)
    if q < 2: m.hem(.016, .05, keep=lambda p: p[1] > 3)
    if q < 2:
        on = On(m, m.U)
        if q == 0:
            for sg in (1, -1):
                strip(m, [on.trunk(y, pi / 2 - sg * a) for y, a in ((3.36, .80), (3.20, 1.02), (3.06, 1.16))], .030, tone=1.10, h=.007)      # slanted front pockets
                patch(m, grid(lambda u, y: on.trunk(y, -pi / 2 + sg * u), np.linspace(.24, .72, 4), (3.215, 3.165)), .009, tone=1.08, reg="waist")      # welt pockets behind
                strip(m, [on.trunk(y, pi / 2 + sg * a) for y, a in ((3.375, .34), (3.2, .37), (3.02, .41))], .022, tone=.80, h=.004)      # pleat
                strip(m, [on.leg(sg, r[0], .0) for r in rows[:-3]], .012, tone=.80, reg="leg" + "LR"[sg < 0], h=.003)      # side seam
            loops(m, on, [rad(d) for d in (55, 125, 180, 235, 305, 0)]); p, n, w = on.trunk(3.42, pi / 2); button(m, p, n, .022, w, "button", "waist"); split_waist(m)
    return finish(m, B, q, "trousers", mats={"bottom": ["wool", .84]})

@part("bottom:skirt")
def a_skirt(B, q):
    """A swinging knee-length skirt with a waistband: soft folds of different width that open towards the hem."""
    C = folds_free(11, q) if q < 3 else [(TAU * i / 10, 0) for i in range(10)]; ys = [[3.37, 3.22, 3.07, 2.92, 2.74, 2.50, 2.24, 2.00, 1.80], [3.42, 3.07, 2.90, 2.5, 2.12, 1.80], [3.40, 3.07, 2.5, 1.80], [3.3, 3.07, 1.80]][q]
    U = body_of(B); m = skirt(B, q, ys, C, (.26, .30), .055 if q < 2 else .045, follow(U, .56, (2.40, 1.80, .34)), off=lambda y: lerp(.050, .026, smooth(2.9, 3.3, y)) + (.012 if q > 1 else 0), hem=lambda a: .02 * math.cos(2 * a)); tucked(m, B, q); B.lift(m, .012 if q < 2 else .024)
    if q < 2: m.hem(.018, .06, keep=lambda p: p[1] > 3)
    if q < 2: waistband(m, B, U, 24 if q == 0 else 14, .024)
    if q == 0: on = On(m, U); p, n, w = on.trunk(3.42, 0); button(m, p, n, .024, w, "button", "waist")
    lining(m, B, q)
    return finish(m, B, q, "skirt", hide=["hips", "thighA"], mats={"bottom": ["cotton", .86]})

@part("bottom:overalls")
def overalls(B, q):
    """Dungarees over the shirt: a wide leg with turned-up hems, a bib with a pocket, crossed straps with metal buckles, buttons at the side."""
    prof = [(2.9, .355, .50, .0, .02, 1), (2.6, .335, .450, .0, .02, 1), (2.2, .300, .370, .005, .01, 1), (1.64, .268, .300, .0, .01, 1), (1.0, .242, .270, 0, -.015, 1), (.5, .225, .250, 0, -.01, 1), (.2, .220, .245, 0, -.01, 1)]
    rows = [[(2.66,), (2.36, .004), (2.06,), (1.86, .012, .05, 1.6), (1.70, -.006, .06, 1.6), (1.54, .014, .05, 1.6), (1.36, -.002, .02), (1.02,), (.78, .010, .03, 1.2), (.64, -.008, .04, 1.2), (.53, .012, .03, 1.4), (.475, .000), (.470, .022), (.31, .026)],
            [(2.62,), (2.2,), (1.84, .006), (1.60, -.002), (1.38,), (.80, .006), (.475, 0), (.47, .022), (.31, .026)], [(2.5,), (1.95,), (1.62,), (1.0,), (.30, .02)], [(1.66,), (.30, .02)]][q]
    edge = table([(0, 4.27), (.45, 4.275), (.72, 4.24), (.92, 4.00), (1.20, 3.68), (1.55, 3.52), (1.90, 3.60), (2.25, 3.86), (2.55, 4.02), (3.1416, 4.06)]); spread = lambda d, v: lerp(d, (d * .72 / .785 if d < .785 else .72 + (d - .785) * (pi - .72) / (pi - .785)), v)
    ov = bib(B, q, lambda d: float(edge(d)[0]), 3.15, spread, [[.14, .30, .48, .66, .84, 1.0], [.25, .5, .75, 1.0], [.45, 1.0], [.5, 1.0]][q])
    m = legs(B, q, prof, rows, trunk=[(2.86, 3.00, 3.15), (2.86, 3.03, 3.15), (2.86, 3.12), (2.86, 3.1)][q], band=(), wide=over(B, q), off=lambda y: 0, ease=lambda y: lerp(.052, .04, smooth(2.6, 2.0, y)), drape=.5, crotch=2.76, upper=ov)
    on_shoe(m, .085, y0=.32, y1=.80); B.lift(m, .012 if q < 2 else .022)
    m.paint(lambda c, a: (a[0], 1.20, a[2]) if c[1] < .50 and a[2][:3] == "leg" and q < 2 else a)
    if q < 2: m.hem(.018, .05)
    on = On(m, m.U); top = lambda d: float(edge(d)[0]); E = straps(m, B, q, (.60, 4.22), (.20, 4.02), w=.120)
    if q < 2:
        for (p, n), _, t, _ in E: buckle(m, B, p, n, t) if q == 0 else button(m, p + n * .02, n, .045, B.weights(p, SKIN), "gold", "")
        patch(m, grid(lambda u, y: on.trunk(y - (.035 * (1 - abs(u) / .42) if y < 3.8 else 0), pi / 2 + u), np.linspace(-.42, .42, 5 if q == 0 else 3), (4.12, 3.95, 3.74) if q == 0 else (4.12, 3.72)), .012, tone=1.06)      # pocket on the bib
        for sg in (1, -1):
            patch(m, grid(lambda u, y: on.trunk(y - (.045 if y < 2.95 and .3 < u < .75 else 0), -pi / 2 + sg * u), np.linspace(.24, .80, 4 if q == 0 else 3), (3.22, 3.05, 2.90) if q == 0 else (3.22, 2.88)), .012, tone=1.06)      # pockets on the seat
            if q == 0:
                patch(m, grid(lambda u, y: on.trunk(y + .10 * u, pi / 2 - sg * lerp(.62, 1.12, u)), (0, .5, 1), (3.10, 3.05)), .009, tone=1.10)      # edge of the front pocket
                strip(m, [on.leg(sg, r[0], .0) for r in rows[:-4]], .034, tone=1.09, reg="leg" + "LR"[sg < 0], h=.006)
                for y in (3.30, 3.42): p, n, w = on.trunk(y, pi / 2 - sg * 1.42); button(m, p, n, .026, w, "gold", "")
    behind(m, B); return finish(m, B, q, "jeans", mats={"bottom": ["denim", .88]}, uv=plain_uv)

# ---------- looking and checking (not part of the app) ----------
WHO = {"woman": (dict(fem=1), "#E9B48C", "heart"), "man": (dict(masc=1), "#7A4A30", "square"), "child": (dict(kid=1, masc=.1), "#F0C4A0", "round"), "heavy": (dict(masc=1, heavy=1), "#E6B090", "jowl"), "old": (dict(fem=1, elder=1, heavy=.3), "#EFCDB2", "soft"), "slim": (dict(fem=1, slim=.8), "#C98A62", "diamond"), "big": (dict(fem=1, heavy=1), "#C98A62", "round")}
COLS = dict(jeans="#3F5F8F", trousers="#4A4458", chinos="#B89468", shorts="#5D7A4A", cargo="#6B6A4A", leggings="#34343E", joggers="#7E8CA0", wide="#2F5D62", skirt="#E0457F", longskirt="#5B3A52", pleated="#34406B", culottes="#A8703C", overalls="#4A6FA5", pinafore="#B4472A")
PAL = dict(sole="#EFE8DA", metal="#C9CDD6", white="#FBF8F1", dark="#3A3340", leather="#8C5A34", steel="#AEB6C2", gold="#E8B437", black="#26232B", button="#EFE9DC", top="#E8E2D4", top2="#C9C2B0", hair="#5A3520", shoes="#F1EDE4", shoes2="#D9D3C6", eye="#F4F0EA")
def moment(spec):
    """walk@.25, run@.5, sit, idle -> pose. Run and sit are stand-ins until the clips of these names exist."""
    import rig, clips
    try: import clips_moves
    except Exception: pass
    n, t = (spec.split("@") + ["0"])[:2]; t = float(t); h = clips.hang
    if n in clips.CLIPS: g = clips.CLIPS[n]["fn"](t)
    elif n == "run": g = clips.gait(t, 8.4, .70, stance=.36, lift=.66, y=-.20, bob=.07, ahead=.40, lean=.16, sw=.8, flex=(1.35, .25), strike=-.10, push=.9)
    else: g = dict(hips=(0, -1.20, 0), hipsR=(-.05, 0, 0), spine=(.06, 0, 0), chest=(.04, 0, 0), neck=(0, 0, 0), head=(0, 0, 0), armL=h(.55, .16, 1.0, .1), armR=h(.55, .16, 1.0, .1), footL=dict(at=(.06, 0, 1.38), yaw=.10), footR=dict(at=(.02, 0, 1.30), yaw=.14))
    return rig.solve(g)
def posed(B, P, Wt, mix, spec, face=None):
    P = B.shaped(P, Wt, mix, face); Wt = np.asarray(Wt)
    if not spec: return P
    L, hp, _ = moment(spec); JJ = B.joints(mix); leg = (JJ["legL"][1] - JJ["footL"][1]) / (J["legL"][1] - J["footL"][1]); G, X = {"root": np.eye(3)}, {"root": V3(0, 0, 0)}
    for b in BONES[1:]: p = PARENT[b]; X[b] = X[p] + G[p] @ (JJ[b] - JJ[p]) + (hp * leg if b == "hips" else 0); G[b] = G[p] @ L.get(b, np.eye(3))
    out = np.zeros_like(P); [np.add(out, Wt[:, i:i + 1] * ((P - JJ[b]) @ G[b].T + X[b]), out=out) for i, b in enumerate(BONES)]; return out
def full(n): return n if ":" in n else "bottom:" + n
def look(B, name, want, opt):
    """A sheet of pictures like in the app (with the folds of sheets.py): one row per part; people, directions and poses side by side."""
    import bpy, sheets; from mathutils import Matrix
    near = opt.get("near", "legs"); W_, H_ = {"legs": (300, 440), "body": (260, 560), "hips": (380, 380), "torso": (380, 460)}[near]; k_ = float(opt.get("size", 1)); W_, H_ = int(W_ * k_), int(H_ * k_); who = opt.get("who", "woman").split(","); turns = [float(x) for x in opt.get("turn", "30").split(",")]; poses = opt.get("pose", "idle").split(","); qs = [int(x) for x in opt.get("q", "0").split(",")]; extra = [x for x in opt.get("with", "top:shirt+shoes:sneakers").split("+") if x and x != "none"]
    lin = lambda h: np.array([(lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)]); made = {}
    try: import clothes_shoes
    except Exception as e: print("shoes:", e)
    def get(n, q):
        if (n, q) not in made: made[(n, q)] = PARTS[n](B, q)
        return made[(n, q)]
    sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; sc.render.engine = "CYCLES"; sc.cycles.samples = int(opt.get("spp", 14)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y = W_, H_; wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes["Background"].inputs[0].default_value = (*lin("#a9bccb"), 1); wd.node_tree.nodes["Background"].inputs[1].default_value = .75
    sun = bpy.data.lights.new("s", "SUN"); sun.energy = 3.0; sun.angle = .08; sun.color = (1, .94, .86); so = bpy.data.objects.new("s", sun); so.rotation_euler = (rad(48), 0, rad(40)); bpy.context.collection.objects.link(so); cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); bpy.context.collection.objects.link(co); sc.camera = co; mats, FO = {}, {}
    if opt.get("folds", "1") == "1":      # the same slopes as in the app, as normal pictures
        for nm, c in zip(SHEETS, sheets.folds()):
            c.h = sheets.blur(c.h, 1.6, False); nx, ny = sheets.slopes(c.h, c.n / (c.box[1] - c.box[0]), False)[0] * 1.2, sheets.slopes(c.h, c.n / (c.box[3] - c.box[2]), False)[1] * 1.2; nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, .05, 1)); px = np.ones((c.n, c.n, 4), "f4"); px[..., 0], px[..., 1], px[..., 2] = (nx * .5 + .5)[::-1], (ny * .5 + .5)[::-1], (nz * .5 + .5)[::-1]; im = bpy.data.images.new(nm, c.n, c.n, float_buffer=True); im.colorspace_settings.name = "Non-Color"; im.pixels.foreach_set(px.ravel()); im.pack(); FO[nm] = im
    def mat(ro, me, sheet):
        k = (round(ro, 2), round(me, 2), sheet)
        if k not in mats:
            mt = bpy.data.materials.new(str(k)); mt.use_nodes = True; nt = mt.node_tree; bs = nt.nodes["Principled BSDF"]; at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "col"; nt.links.new(at.outputs[0], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = ro; bs.inputs["Metallic"].default_value = me; mats[k] = mt
            if sheet in FO: ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = FO[sheet]; nm = nt.nodes.new("ShaderNodeNormalMap"); nm.uv_map = "UV"; nt.links.new(ti.outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], bs.inputs["Normal"])
        return mats[k]
    def draw(P, m, cols, sf, uv=None, sheet=None):
        me = bpy.data.meshes.new("p"); me.from_pydata([(p[0], -p[2], p[1]) for p in P], [], [list(f) for f in m.f]); ca = me.color_attributes.new("col", "FLOAT_COLOR", "CORNER"); buf = np.ones((len(me.loops), 4), "f4"); uvs = np.zeros((len(me.loops), 2), "f4"); keys, li = {}, 0
        for i, (f, a) in enumerate(zip(m.f, m.a)):
            sh = sheet(a) if callable(sheet) else sheet; buf[li:li + len(f), :3] = lin(cols.get(a[0], "#ff00ff")) * a[1]
            if sh and uv: fc = np.mean([m.v[j] for j in f], axis=0); b = SHEET_BOX[sh]; uvs[li:li + len(f)] = [((u - b[0]) / (b[1] - b[0]), (v - b[2]) / (b[3] - b[2])) for u, v in (uv(m.v[j], a, fc) for j in f)]
            li += len(f); s = sf.get(a[0]) or SLOT[a[0]]; k = (s[1], s[2] if len(s) > 2 else 0, sh if uv else None)
            if k not in keys: keys[k] = len(me.materials); me.materials.append(mat(*k))
            me.polygons[i].material_index = keys[k]
        ca.data.foreach_set("color", buf.ravel()); ul = me.uv_layers.new(name="UV"); ul.data.foreach_set("uv", uvs.ravel()); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); ob = bpy.data.objects.new("p", me); bpy.context.collection.objects.link(ob); return ob
    rows = [(full(w), q) for w in want for q in qs]; sheet_ = np.ones((H_ * len(rows), W_ * len(who) * len(turns) * len(poses), 4), "f4"); tmp = os.path.join(OUT, "_b.png"); os.makedirs(OUT, exist_ok=True)
    for ri, (n0, q) in enumerate(rows):
        ci = 0; print(n0, q, count(get(n0, q)[0]), flush=True)
        for w in who:
            mix, skin, face = WHO[w]; hide = set(); ps = [n0] + extra; cover = {}
            for n in ps: mt = get(n, q)[1].get("meta", {}); hide |= set(mt.get("hide", ())); cover[n.split(":")[0]] = mt.get("covers") or []
            SUIT = ("collar", "chest", "belly", "hips", "uparmA", "uparmB", "forearmA", "thighA")
            for spec in poses:
                obs = []; b = B.as_mesh([z for z in ZONES if z not in hide]); zn = [z for z in B.zone if z not in hide]; cols = {**PAL, "skin": skin, "bottom": COLS.get(n0.split(":")[1], "#46597A")}; cols["bottom2"] = "#" + "".join(f"{int(int(cols['bottom'][i:i + 2], 16) * .78):02x}" for i in (1, 3, 5)); cols["top"] = opt.get("top", "#E8E2D4")
                b.a = [("bottom" if z in ("hips", "thighA") else "top", 1, r[2]) if z in SUIT else ("black" if B.slot[f[0]] == "eye" else "skin", 1.0, r[2]) for f, z, r in zip(b.f, zn, b.a)]; obs.append(draw(posed(B, b.v, b.w, mix, spec, face), b, cols, {}))
                for n in ps:
                    m, kw = get(n, q); skip = set(cover.get("top", []) if n[:6] == "bottom" else cover.get("bottom", []) if n[:5] == "shoes" else []); fs = [i for i, a in enumerate(m.a) if a[2] not in skip and not (a[2][:3] == "leg" and "leg" in skip)]; mm = Mesh(); mm.v, mm.w, mm.f, mm.a = m.v, m.w, [m.f[i] for i in fs], [m.a[i] for i in fs]; obs.append(draw(posed(B, m.v, m.w, mix, spec, face), mm, cols, kw.get("meta", {}).get("mats", {}), kw.get("uv"), kw.get("sheet")))
                hd = posed(B, [B.SC], [W(head=1)], mix, spec)[0]; hp = posed(B, [J["hips"]], [W(hips=1)], mix, spec)[0]; tgt, dist, wide = {"legs": (V3(0, hp[1] * .58, hp[2] * .5), 12.0, max(2.4, hp[1] * 1.25)), "body": (V3(0, hd[1] * .52, 0), 16.0, hd[1] * 1.16), "torso": (V3(0, hd[1] * .68, 0), 10.0, 3.3), "hips": (V3(0, hp[1], 0), 9.0, 1.9)}[near]; wide *= float(opt.get("zoom", 1)); cam.angle = 2 * math.atan(max(1, W_ / H_) * wide / 2 / dist)
                for tr in turns:
                    r, el = rad(tr), rad(float(opt.get("up", 7))); d = V3(math.sin(r) * math.cos(el), math.sin(el), math.cos(r) * math.cos(el)); e = tgt + d * dist; x = unit(np.cross(V3(0, 1, 0), d)); y = np.cross(d, x); Bx = lambda v: (v[0], -v[2], v[1]); co.matrix_world = Matrix([[Bx(x)[i], Bx(y)[i], Bx(d)[i], Bx(e)[i]] for i in range(3)] + [[0, 0, 0, 1]]); so.rotation_euler = (rad(50), 0, rad(38) + r)
                    sc.render.filepath = tmp; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(tmp); a = np.empty(W_ * H_ * 4, "f4"); im.pixels.foreach_get(a); bpy.data.images.remove(im); y0 = H_ * (len(rows) - 1 - ri); a = a.reshape(H_, W_, 4); a[:, 0] = a[0] = 1; sheet_[y0:y0 + H_, ci * W_:(ci + 1) * W_] = a; ci += 1
                for o in obs: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    os.remove(tmp); sheet_[..., 3] = 1; im = bpy.data.images.new("o", sheet_.shape[1], sheet_.shape[0]); im.pixels.foreach_set(sheet_.ravel()); im.file_format = "JPEG"; im.filepath_raw = os.path.join(OUT, f"view-bo-{name}.jpg"); im.save(quality=92) if bpy.app.version >= (4, 0, 0) else im.save(); print("picture view-bo-" + name, sheet_.shape)
def check(B, want, opt):
    """Counts points that come through: skin that should stay inside the bottom, and the shirt through dungarees and pinafore. Points beside a hem do not count."""
    who = opt.get("who", "woman,man,child,heavy,old,big").split(","); poses = opt.get("pose", ",".join(["idle", "sit"] + [f"walk@{i / 10}" for i in range(0, 10, 1)] + [f"run@{i / 10}" for i in range(0, 10, 1)])).split(","); qs = [int(x) for x in opt.get("q", "0").split(",")]
    for n in want:
        for q in qs:
            m, kw = PARTS[full(n)](B, q); hide = kw["meta"]["hide"]; sk = B.as_mesh([z for z in ZONES if z not in hide and z[:5] in ("thigh", "shinA", "shinB")]); use = sorted({i for f in sk.f for i in f}); P0, W0 = B.V[use], B.W[use]; sets = [("skin", P0, W0)]
            if "overalls" in n or "pinafore" in n: s = shirt_of(B, q)[0]; ok = [i for i, p in enumerate(s.v) if 3.02 < dn(p[1])]; sets.append(("shirt", np.array(s.v)[ok], np.array(s.w)[ok]))
            else: s = shirt_of(B, q)[0]; ok = [i for i, p in enumerate(s.v) if dn(p[1]) < 3.14]; sets.append(("top", np.array(s.v)[ok], np.array(s.w)[ok]))
            cnt = {}
            for f in m.f:
                for i in range(len(f)): e = frozenset((f[i], f[i - 1])); cnt[e] = cnt.get(e, 0) + 1
            tri = [f for f, _ in m.tris()]; F0 = [list(f) for f in tri]; edge_ = np.array([m.v[i] for i in {i for e, c in cnt.items() if c == 1 for i in e}]); hem = {i for i, p in enumerate(m.v) if np.linalg.norm(edge_ - p, axis=1).min() < .10}; near = [any(i in hem for i in f) for f in tri]; t0 = BVHTree.FromPolygons([Vector(p) for p in m.v], F0); res = {}
            for nm, P, Wt in sets:
                if not len(P): continue
                inside = []
                for i, p in enumerate(P): h = t0.find_nearest(Vector(p)); d = (p - np.array(h[0])) @ np.array(h[1]); inside.append((d < 0 and h[3] < .6 and not near[h[2]]) if nm != "top" else h[3] < .15)
                P, Wt = P[inside], Wt[inside]; res[nm] = (len(P), {})
                for w in who:
                    mix = WHO[w][0]
                    for spec in poses:
                        V = posed(B, m.v, m.w, mix, spec); t = BVHTree.FromPolygons([Vector(p) for p in V], F0); bad, deep, at = 0, 0, None
                        for p in posed(B, P, Wt, mix, spec):
                            h = t.find_nearest(Vector(p)); d = (p - np.array(h[0])) @ np.array(h[1]) * (-1 if nm == "top" else 1)
                            if d > .004 and not near[h[2]] and h[3] < .5: bad += 1; (deep, at) = (d, p) if d > deep else (deep, at)
                        if bad: res[nm][1][w + " " + spec] = (bad, round(float(deep), 3), [round(float(x), 2) for x in at])
            for nm, (k, r) in res.items(): worst = sorted(r.items(), key=lambda x: -x[1][1])[:6]; print(f"{full(n)} level {q}: {count(m)} triangles; {nm}: {k} points inside, {len(r)} of {len(who) * len(poses)} moments with faults", worst, flush=True)
def measure(B):
    U = body_of(B); f = lambda x: round(float(x), 3)
    for y in (2.7, 2.4, 2.0, 1.8, 1.64, 1.4, 1.1, .8, .5, .35): print("leg", y, "real", f(up(y)), "axis z", f(U.axis(y)[2]), "out/front/in/back", [f(U.leg(y, a)) for a in (0, pi / 2, pi, 3 * pi / 2)])
    for y in (3.46, 3.3, 3.15, 3.0, 2.9): print("trunk", y, "real", f(up(y)), [f(U.trunk(y, a)) for a in (0, pi / 4, pi / 2, -pi / 4, -pi / 2)], "hull", [f(U.fall(y, a)) for a in (0, pi / 2, -pi / 2)])
    for y in (2.6, 2.2, 1.8, 1.4, 1.0, .6): print("fall", y, [f(U.fall(y, a)) for a in (0, pi / 4, pi / 2, -pi / 4, -pi / 2)])
    m, t = shirt_of(B, 0); P = np.array(m.v); print("shirt hem", f(dn(P[:, 1].min())), "x at the hem", f(np.abs(P[P[:, 1] < up(3.02)][:, 0]).max()), "neck", [f(x) for x in B.neck(pi / 2, 0, 0)])
if __name__ == "__main__":
    import base, time, clothes_bottoms as me
    a = sys.argv[sys.argv.index("--") + 1:]; t0 = time.time(); B = base.load(); opt = dict(x.split("=", 1) for x in a[1:] if "=" in x); rest = [x for x in a[1:] if "=" not in x]; mine_ = [k.split(":")[1] for k in PARTS if OWNER.get(k) == "clothes_bottoms"]; names = lambda s: mine_ if s == "all" else s.split(",")
    print("body", round(time.time() - t0, 1), flush=True)
    if a[0] == "look": me.look(B, rest[0], names(rest[1]), opt)
    if a[0] == "check": me.check(B, names(rest[0]), opt)
    if a[0] == "measure": me.measure(B)
    print("time", round(time.time() - t0, 1))
