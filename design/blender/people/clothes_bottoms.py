# Town people: trousers and skirts (ids: PARTS2.bottom in js/cast2/parts.js; the jeans are the example in clothes.py).
#   python design/blender/any.py --online design/blender/people/build.py clothes_bottoms                      builds all
#   python design/blender/any.py --online design/blender/people/clothes_bottoms.py look NAME skirt,cargo who=woman,child turn=30,180 pose=idle,walk@.1 near=legs q=0
#   python design/blender/any.py --online design/blender/people/clothes_bottoms.py check all                  does skin or shirt come through in walk, run and sit?
# covers: regions of the SHOES that a bottom takes out of the picture. "leg": all of a shaft or sock above .46 (every long trouser leg); "under": the bare calf that boots and wellies bring with them at levels 2 and 3 (also the leggings).
# How they are cut (all heights are pattern heights):
#   legs(…)   trousers: rings round the trunk that part into two legs. `prof` is the cut of a leg: rows (height, half width, half depth, shift outwards,
#             shift forwards, share), share 0 = follows the leg, 1 = falls free as a tube of that size. `rows` are the rings: (height, push outwards, tilt, direction
#             of the tilt), so folds at knee and shoe are part of the shape.
#   skirt(…)  a cone that falls from the widest place of hips and seat; `folds` are its columns, so every fold has its own rows of points.
#             Its points follow the legs completely below the hips (left half the left leg, soft in the middle): no leg can come through, and the hem swings with every step.
#   bib(…)    upper part of dungarees and pinafore. It is laid over all tops of clothes_tops.py at once (real_tops, over), below the layer of the jackets: change a top there and build this file again.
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

def tucked(m, B, q, lo=2.80, gap=(.030, .036, .036, .040), slope=.6, thin=None):
    """Trousers and skirts stay under the hem of the tops: from the middle outwards they end before the example shirt begins, and at the height of the hem they move with the same bones as the shirt, so no thigh pushes through it.
    thin: the gap for pockets and seams, so they are not pressed into the cloth they lie on. slope < .6 (skirts): below the hem the cloth opens evenly, and it does not follow the dent of the seat."""
    U, (S, t) = body_of(B), shirt_of(B, q); T = [f for f, _ in S.tris()]; g_ = gap[q] if isinstance(gap, tuple) else gap
    def hit(o, a): return t.ray_cast(Vector(o), Vector((math.cos(a), 0, math.sin(a))), 1.2)
    E = {}; on_top = {i for f, a in zip(m.f, m.a) if len(a) > 3 for i in f} if thin is not None else ()
    def even(y):      # the shirt without its folds and without the dent of the seat
        y = round(y, 2)
        if y not in E:
            r = np.array([hit(U.MID(y), TAU * i / 36)[3] or .5 for i in range(36)])
            for e in (2, 4): x, z = np.roll(r, e), np.roll(r, -e); r = np.maximum(r, 2 * x * z * math.cos(e * TAU / 36) / (x + z))
            E[y] = wave(r, 5)
        return E[y]
    for i, p in enumerate(m.v):
        y = dn(p[1])
        if y < min(lo, 2.78) or y > 3.12: continue      # higher up a top that hangs over it hides the cloth
        o = U.MID(max(y, 3.04)); d = (p - o) * V3(1, 0, 1); r = np.linalg.norm(d); d = d / r; a = math.atan2(d[2], d[0]); h = hit(o, a)
        if h[0] is None: continue
        gap = thin if i in on_top else g_ * lerp(1, .55 if slope > .55 else .80, smooth(.3, .9, math.sin(a))); k = h[3] - gap + max(0, 2.97 - y) * slope      # in front the tops lie close to the thighs
        if slope < .6 and q < 2: k = min(even(max(y, 3.04))(a) - gap + max(0, 2.99 - y) * slope, h[3] - gap * .5 + max(0, 2.99 - y))
        if y >= lo and r > k: m.v[i] = p - d * (r - k)
        f = T[h[2]]; w = np.array([1 / (np.linalg.norm(S.v[v] - np.array(h[0])) + 1e-3) for v in f]); t_ = tops_w(B, q, p); m.w[i] = wmix(m.w[i], sum(S.w[v] * x for v, x in zip(f, w / w.sum())) if t_ is None else t_, smooth(2.78, 2.93, y))
    return m
def tops_w(B, q, p):
    """How the real tops move at this place (None if clothes_tops.py cannot be used)."""
    real_tops(B, q); V, Wt = _TOPS[("moves", id(B), q)]
    if not len(V): return None
    d = np.linalg.norm((V - p) * V3(1, 1.6, 1), axis=1); k = np.argsort(d)[:10]; x = 1 / (d[k] + .02); return (Wt[k] * x[:, None]).sum(axis=0) / x.sum()

def soften(m, lo=2.50, hi=3.33, n=3):
    """Rounds the outline between waistband and thigh: no corner at a ring, no step where the legs begin. Back and forth, so nothing shrinks."""
    nb = [set() for _ in m.v]; Y = [dn(p[1]) for p in m.v]
    for f in m.f:
        for i in range(len(f)): nb[f[i]].add(f[i - 1]); nb[f[i - 1]].add(f[i])
    w = [smooth(lo, lo + .14, y) * smooth(hi, hi - .05, y) * (smooth(.05, .16, abs(p[0])) if y < 2.98 else 1) for p, y in zip(m.v, Y)]
    for _ in range(n):
        for k in (.55, -.50): X = np.array(m.v); m.v = [p if w[i] < .01 or not nb[i] else p + (X[list(nb[i])].mean(axis=0) - p) * V3(1, 0, 1) * k * w[i] for i, p in enumerate(m.v)]
    return m
def fluent(m, lo=2.2, hi=3.31, n=2):
    """The same for a skirt, along its columns only, so that the folds stay."""
    R = m.trunk
    for _ in range(n):
        for k in (.55, -.50):
            X = np.array(m.v)
            for a, b, c in zip(R, R[1:], R[2:]):
                for i, j, l in zip(a, b, c):
                    y = dn(X[j][1])
                    if lo < y < hi: t = (X[j][1] - X[i][1]) / max(X[l][1] - X[i][1], 1e-6); m.v[j] = X[j] + (lerp(X[i], X[l], t) - X[j]) * V3(1, 0, 1) * k
    return m
def over_shirt(m, B, q): B.lift(m, (.018, .036, .036, .040)[q], only=lambda p: 3.03 < dn(p[1]) < 3.45); return m      # a shirt that is tucked in lies on the skin down to 3.08
def calf_free(m, B, q):
    """Where the lower leg stays visible under the hem, the skin is there: at the far levels with their few corners the cloth stands off more, so no calf comes through."""
    B.lift(m, (.024, .036, .050, .088)[q], only=lambda p: dn(p[1]) < (1.62 if q else 1.3) and (q or p[2] < .02)); q == 1 and B.lift(m, .060, only=lambda p: dn(p[1]) < 1.02)      # the tendon above the heel lies between two rows of points
def hem_room(m, B, q, y1=.62): B.lift(m, (.024, .036, .050, .070)[q], only=lambda p: dn(p[1]) < y1); return m      # the hem stands off a little, so that the ankle of a shoe goes into it
def clear(m, B, margin=.012, lo=.62, hi=1.62, P=None):
    """The faces, not only the corners, stay outside the calf: from the middle of the leg through every point of the skin (or of P)."""
    U = body_of(B); P = P if P is not None else [B.V[i] for i in sorted({i for f, r in zip(B.F, B.reg) if r[:3] == "leg" for i in f}) if lo < dn(B.V[i][1]) < hi]
    for _ in range(6):
        T = [f for f, _ in m.tris()]; t = m.bvh(); push, most = {}, 0
        for p in P:
            o = U.axis(dn(p[1])) * V3(1 if p[0] > 0 else -1, 1, 1); d = (p - o) * V3(1, 0, 1); L = np.linalg.norm(d)
            if L < .02: continue
            h = t.ray_cast(Vector(o), Vector(d / L), .7)
            if h[0] is None or h[3] > L + margin: continue
            f = T[h[2]]; c = np.linalg.lstsq(np.vstack([np.column_stack([m.v[i] for i in f]), np.ones(3)]), np.r_[np.array(h[0]), 1], rcond=None)[0]; c = np.clip(c, 0, 1); need = L + margin - h[3]; k = need / max((c ** 2).sum(), .3); most = max(most, need)
            for i, x in zip(f, c):
                if x * k > push.get(i, (0,))[0]: push[i] = (min(x * k, need * 1.3), d / L)
        for i, (x, d) in push.items(): m.v[i] = m.v[i] + d * x
        if most < .002: break
    return m
def shin(m, B, q, top):
    """The bare leg between a hem above the ankle and the shoe belongs to the trousers (top: height inside the hem). The skin of the body has triangles there that reach from the ankle up to the knee: from afar they came
    through the cloth, and near by the app left them out as soon as a sock or a shaft was next to them, so that the shoe stood by itself. A little thinner than the leg, so socks, shafts and the bare feet of open shoes lie on it."""
    n = (16, 8, 6, 5)[q]; Y = [y for y in ((.25, .33, .42, .52, .64, .76), (.25, .46), (.25, .46), (.25,))[q] if y < top - .07] + [top]; L, R = [], []; w_ = lambda p: B.weights(p, ("legL", "footL"))
    for y in Y:
        P = [V3(p[0], p[1], min(p[2], lerp(.09, .17, smooth(.19, .29, y)))) if y < .30 else p for p in B.leg(y, -(.005, .005, .010, .016)[q] - (.012, .016, .020, .016)[q] * (y == top), n)]; w = [w_(p) for p in P]; L.append(m.ring(P, w)); R.append(m.ring([p * V3(-1, 1, 1) for p in P], [swap(x) for x in w]))
    k0 = len(m.f)
    for a, b in zip(L, L[1:]): m.bridge(b, a, slot="skin", reg="legL")
    for a, b in zip(R, R[1:]): m.bridge(a, b, slot="skin", reg="legR")
    flat(m, k0)
def plug(m, on, q, y=.53):
    """Wide legs: somebody who runs is seen from behind and below. A dark piece of cloth closes the leg from the inside, just above the shoe."""
    n = (14, 10, 6, 5)[q]; k0 = len(m.f)
    for sg in (1, -1):
        r = []
        for i in range(n):      # from the inside: from outside the other leg would be in the way
            c = m.U.axis(y) * V3(sg, 1, 1); d = V3(sg * math.cos(TAU * i / n), 0, math.sin(TAU * i / n)); h = on.t.ray_cast(Vector(c), Vector(d), .8)
            if h[0] is None: continue
            f = on.T[h[2]]; k = np.array([1 / (np.linalg.norm(on.V[j] - np.array(h[0])) + 1e-3) for j in f]); k /= k.sum(); r.append(m.vert(c + d * (h[3] - .014), sum(on.W[j] * x for j, x in zip(f, k))))
        for i in range(1, len(r) - 1): facing(m, (r[0], r[i], r[i + 1]), V3(0, -1, 0), slot="bottom", tone=.38, reg=LEG_(sg))
    flat(m, k0)
BELOW = lambda p: dn(p[1]) < 2.78      # above this the skin is hidden: there the hem of the top decides, not the distance from the body
# ---------- trousers ----------
TRUNK = [(2.92, 2.995, 3.07, 3.15, 3.23, 3.30), (2.92, 3.07, 3.17, 3.28), (2.92, 3.07, 3.25), (2.92, 3.07)]      # rings between crotch and waistband
SEG = [(24, 3), (16, 1), (12, 1), (8, 1)]      # columns round the trunk, points between front and back under the crotch
LEGA = {16: [TAU * i / 16 for i in range(16)], 10: [rad(d) for d in (0, 45, 90, 130, 158, 180, 202, 230, 270, 315)], 8: [TAU * i / 8 for i in range(8)], 6: [TAU * i / 6 for i in range(6)]}
WAIST = 3.07      # above this a top that covers "waist" hides trousers and skirts (tops reach down to 3.00)
BAND = ((3.365, 0), (3.375, .010), (3.470, -.018))      # a shirt that is tucked in hangs over the band from 3.436 upwards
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
def with_calf(m, y0, y1, k):
    for i, p in enumerate(m.v):
        y = dn(p[1]); t = k * smooth(y0, y1, y) * smooth(.02, -.16, p[2])
        if t > 0: m.w[i] = wmix(m.w[i], W(shinL=1) if p[0] > 0 else W(shinR=1), t)
def on_shoe(m, high=.100, low=.012, y0=.26, y1=.62, z=(-.06, .20)):
    """The hem lies on the shoe: higher in front, lower at the heel."""
    return m.map(lambda p: p + V3(0, high * smooth(*z, p[2]) * smooth(y1, y0, p[1]), low * smooth(.6, .3, p[1])) if p[1] < y1 else p)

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
def flat(m, k0):
    """Pockets, flaps, seams and loops do not take the folds of the cloth below them (finish: no fold picture)."""
    for i in range(k0, len(m.f)): m.a[i] = (*m.a[i][:3], "flat")
def lay(m): m.__dict__.setdefault("laid", []).append(len(m.f) - 1)
def settle(m, on, least=.0045):
    """Pockets and seams are flat pieces on curved cloth: lifts them until the cloth nowhere shows through."""
    for _ in range(5):
        up_ = {}
        for k in getattr(m, "laid", ()):
            f = m.f[k]; P = [m.v[i] for i in f]; S = [(np.mean(P, axis=0), f)] + [((P[i] + P[i - 1]) / 2, (f[i], f[i - 1])) for i in range(len(f))]
            for p, ids in S:
                h = on.t.find_nearest(Vector(p)); n = np.array(h[1]); d = float((p - np.array(h[0])) @ n)
                if abs(d) < .12 and d < least:
                    for i in ids:
                        if i not in up_ or up_[i][0] < least - d: up_[i] = (least - d, n)
        for i, (d, n) in up_.items(): m.v[i] = m.v[i] + n * d * 1.05
        if not up_: break
def above(m, U, on):
    """Cloth and pockets as they are now: for flaps that lie on a pocket. After laying them: done(old)."""
    settle(m, on); old = list(getattr(m, "laid", [])); m.laid = []; return On(m, U), old
def done(m, on2, old): settle(m, on2); m.laid = old
def patch(m, G, h=.016, slot="bottom", tone=1.0, reg="", rim=True, open_=()):
    """A piece of cloth lying on the garment: pocket, flap, knee patch. G: rows of places (On); h: how thick, a number or a function (row, column) of 0..1; its sides go down to the cloth."""
    k0 = len(m.f); J_, I = len(G), len(G[0]); hh = h if callable(h) else (lambda v, u: h); T = [[m.vert(p + n * hh(j / (J_ - 1), i / (I - 1)), w) for i, (p, n, w) in enumerate(r)] for j, r in enumerate(G)]
    for j in range(J_ - 1):
        for i in range(I - 1): facing(m, (T[j][i], T[j][i + 1], T[j + 1][i + 1], T[j + 1][i]), G[j][i][1], slot=slot, tone=tone, reg=reg); lay(m)
    if rim:
        E = [(0, i) for i in range(I)] + [(j, I - 1) for j in range(1, J_)] + [(J_ - 1, i) for i in range(I - 2, -1, -1)] + [(j, 0) for j in range(J_ - 2, 0, -1)]; c = np.mean([G[j][i][0] for j, i in E], axis=0); lo = [m.vert(G[j][i][0] - G[j][i][1] * .005, G[j][i][2]) for j, i in E]
        for x in range(len(E)): y = (x + 1) % len(E); a, b = E[x], E[y]; facing(m, (T[a[0]][a[1]], T[b[0]][b[1]], lo[y], lo[x]), (G[a[0]][a[1]][0] + G[b[0]][b[1]][0]) / 2 - c, slot=slot, tone=tone * .90, reg=reg)
    flat(m, k0); return T
def stud(m, p, n, r=.024, w=None, slot="gold", reg="", k=8, h=.012):
    """A small domed button: a third of the triangles of button()."""
    x = unit(np.cross(V3(0, 1, 0), n)); y = np.cross(n, x); R = m.ring([p + (x * math.cos(a) + y * math.sin(a)) * r for a in [TAU * i / k for i in range(k)]], w); T = m.ring([p + (x * math.cos(a) + y * math.sin(a)) * r * .80 + n * h for a in [TAU * i / k for i in range(k)]], w); c = m.vert(p + n * h * 1.1, w)
    for i in range(k): j = (i + 1) % k; facing(m, (R[i], R[j], T[j], T[i]), (m.v[R[i]] + m.v[R[j]]) / 2 - p + n * .001, slot=slot, reg=reg); facing(m, (T[i], T[j], c), n, slot=slot, reg=reg)
def grid(fn, us, vs): return [[fn(u, v) for u in us] for v in vs]
def strip(m, L, w, slot="bottom", tone=1.0, reg="", h=.004):
    """A flat, narrow seam or stripe along places L."""
    P = [p for p, _, _ in L]; n = len(P); R = []; k0 = len(m.f)
    for i, (p, nn, wt_) in enumerate(L): s = unit(np.cross(unit(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]), nn)); R.append(m.ring([p - s * w / 2 + nn * h, p + s * w / 2 + nn * h], wt_))
    for i, (a, b) in enumerate(zip(R, R[1:])): facing(m, (a[0], a[1], b[1], b[0]), L[i][1], slot=slot, tone=tone, reg=reg); lay(m)
    flat(m, k0)
def split_waist(m, k0=0):
    """Whatever was laid on the cloth above the cut goes with the waist."""
    for i in range(k0, len(m.f)):
        if m.a[i][2] == "" and dn(np.mean([m.v[j][1] for j in m.f[i]])) > WAIST: m.a[i] = (*m.a[i][:2], "waist", *m.a[i][3:])
C15 = lambda *k: [rad(15 * i) for i in k]      # directions of the columns of the trunk (level 0)
def seat_pockets(m, on, q, us, vs, h=.011, tone=1.05, tip=.03, flap=None):
    """Two patch pockets behind, with a small point below; flap = height of a flap on top."""
    n = len(us)
    for sg in (1, -1):
        cut_ = lambda u, y: y - (tip * (1 - abs(2 * (u - us[0]) / (us[-1] - us[0]) - 1)) if y == vs[-1] else 0)
        patch(m, grid(lambda u, y: on.trunk(cut_(u, y), -pi / 2 + sg * u), us, vs), h, tone=tone)
    if not flap and q: return
    o2, old = above(m, m.U, on)
    for sg in (1, -1):
        if flap: patch(m, grid(lambda u, y: o2.trunk(y - (.02 if y < vs[0] and u == us[1] else 0), -pi / 2 + sg * u), (us[0] - .035, us[1], us[-1] + .035), (vs[0] + .03, vs[0] - flap)), lambda v, u: h * lerp(.9, 1.7, v), tone=tone * 1.05)
        else: strip(m, [o2.trunk(vs[0] - .045, -pi / 2 + sg * u) for u in us], .012, tone=tone * .78, h=.0045)
    done(m, o2, old)
def loops(m, on, A, y0=3.350, y1=3.462, w=.040, h=.016, slot="bottom"):
    """Belt loops on the waistband: upright, although the waist gets narrower above."""
    for a in A:
        p, n, _ = on.trunk(y0, a); d = unit(n * V3(1, 0, 1)); L = []
        for y, k in ((y0, 0), (y0 + .014, h), (y1 - .012, h), (y1, 0)): c, nn, wt_ = on.ray(V3(p[0], up(y), p[2]) - d * .30, d); L.append((c + d * k, d, wt_))
        strip(m, L, w, slot, 1.10, "waist", 0)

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
REACH = 1.0      # only for tries: check … reach=.3,.6
def follow(U, X=.42, knee=None, hip=(2.92, 2.40), swing=None, droop=.08):
    """Bone weights of a skirt: the hips above, the legs below; X = how far from the middle a point follows its own leg completely (more than .16: in the clip run a thigh comes through). knee: (from, to, share): the hem goes over to the shins, so it falls over the knees of a person who sits. swing: share of the own shin at the back of the hem; the rest comes from the other one, so the hem does not follow one heel like a flag (only where the leg below is hidden). droop: share of the hips at the sides of the hem: seated, the sides hang down beside the thighs."""
    X = X * REACH
    def w(p, y):
        k = .5 + .5 * math.copysign(smooth(0, X, abs(p[0])), p[0]); s = smooth(knee[0], knee[1], y) * (knee[2] + (0 if knee[2] == 1 else .16 * smooth(-.1, .3, p[2]))) if knee else 0; k2 = .5 + (k - .5) * lerp(swing, 1, smooth(-.22, .04, p[2])) if swing else k; low = W(legL=k * (1 - s), shinL=k2 * s, legR=(1 - k) * (1 - s), shinR=(1 - k2) * s); t = smooth(hip[0], hip[1], y); low = wmix(low, W(hips=1), droop * smooth(.52, .80, abs(p[0])) * smooth(2.5, 2.0, y)); return low if t >= 1 else wmix(U.B.weights(p, ("torso", "legL", "legR")), low, t)
    return w
def apart(C, d=.075):
    """Moves the columns of a skirt away from the middle in front and behind: a column that hangs between both legs would let the thigh out in a run."""
    A = [a for a, _ in C]; off = lambda a, m: (a - m + pi) % TAU - pi
    for m in (pi / 2, -pi / 2):
        for sg in (1, -1):
            last = d - .06
            for i in sorted((i for i, a in enumerate(A) if off(a, m) * sg >= (0 if sg > 0 else 1e-9)), key=lambda i: off(A[i], m) * sg)[:4]: o = max(off(A[i], m) * sg, last + .06); last = o; A[i] = m + sg * o
    return [(a, c) for a, (_, c) in zip(A, C)]
def skirt(B, q, ys, cols, flare, amp, w, off=.030, zone=lambda y: "waist" if y > WAIST - .001 else "", power=1.0, start=2.90, base=None, slot="bottom", hem=None, tone=lambda y, c: 1.0, mid=(.080, .085, .034, .034), band=None, bslot=None, btone=1.05):
    """mid: extra room in the middle in front and behind. ys: heights of the rings from above to below; flare: how far the hem stands out (sideways, front and back); amp: depth of the folds at the hem."""
    U = body_of(B); m = Mesh(); off = F(off); y1 = ys[-1]; R = []; hem = hem or (lambda a: 0); band = [((3.470, -.022), (3.405, .010), (3.340, .015), (3.334, 0)), ((3.460, -.006), (3.340, .020), (3.330, 0)), ((3.470, 0),), ((3.470, 0),)][q] if band is None else band; out = [o for _, o in band] + [0] * len(ys); ys = [y for y, _ in band] + list(ys); nb = len(band) - 1
    for y, o_ in zip(ys, out):
        t = max(0, (start - y) / (start - y1)); P = []; tp = t ** power
        for a, c in cols: yy = y + hem(a) * t ** 3; r = (base(yy, a) if base else U.fall(yy, a) + off(yy)) + tp * (flare[0] * math.cos(a) ** 2 + flare[1] * math.sin(a) ** 2) + amp * smooth(0, 1, t * 1.05) ** .8 * c + mid[q] * smooth(2.85, 2.55, y) * smooth(.62, .30, min(abs((a - pi / 2 + pi) % TAU - pi), abs((a + pi / 2 + pi) % TAU - pi))); P.append(U.MID(3) * V3(1, 0, 1) + V3(r * math.cos(a), up(yy), r * math.sin(a)))
        if o_: P = [p + unit((p - U.MID(y)) * V3(1, 0, 1)) * o_ for p in P]
        R.append(m.ring(P, [w(p, dn(p[1])) for p in P]))
    for k, (a, b) in enumerate(zip(R, R[1:])):
        for i in range(len(a)): j = (i + 1) % len(a); m.face((a[i], a[j], b[j], b[i]), slot=(bslot or slot) if k < nb and q < 2 else slot, tone=btone if k < nb and q < 2 else tone((ys[k] + ys[k + 1]) / 2, (cols[i][1] + cols[j][1]) / 2), reg=zone((ys[k] + ys[k + 1]) / 2))
    m.U = U; m.trunk = R[::-1]; m.ys = ys; m.nb = nb; return m
def hipline(U, off): return lambda y, a: lerp(U.fall(y, a) + off(y), U.trunk(min(y, 3.45), a, .6) + .014, smooth(2.95, 3.2, y))      # a skirt lies on the hips and falls free below them
THIGH = lambda p: dn(p[1]) < 2.40
def lining(m, B, q, w, to=2.20, slot="bottom"):
    """Short dark shorts below a skirt: nobody sees a gap when a person sits, climbs or jumps. They move with w, the weights of the skirt."""
    if q > 1: return
    x = legs(B, 2 + q, [(3, .3, .3, 0, 0, 0), (1, .3, .3, 0, 0, 0)], [(2.56,), (to,)] if q == 0 else [(to,)], trunk=(2.84,), band=(), off=-.15, ease=lambda y: lerp(.020, -.080, smooth(2.24, 2.50, y)), crotch=2.74, slot=slot); x.map(lambda p: V3(math.copysign(max(.012, abs(p[0]) - .030 * smooth(.36, .20, abs(p[0]))), p[0]), p[1], p[2] - .075 * smooth(.02, .16, p[2]))); x.paint(lambda c, a: (a[0], .70, a[2] or "")); x.w = [wmix(o, w(p, dn(p[1])), smooth(2.34, 2.56, dn(p[1]))) for p, o in zip(x.v, x.w)]; m.add(x)
def ring_at(B, U, y, N, off, drape, extra=0): return [U.MID(y) + V3(math.cos(a), 0, math.sin(a)) * (U.trunk(y, a, drape) + off + extra) for a in [TAU * i / N for i in range(N)]]
# ---------- the upper part of dungarees and pinafore ----------
GAP = (.036, .040, .042, .050)      # straps above the shoulder of the shirt
OVER = table([(2.80, .050), (2.90, .086), (3.0, .098), (3.45, .090), (3.75, .086), (4.1, .068), (4.5, .048)])
FRONT = table([(3.0, 0), (3.2, .022), (3.6, .024), (3.8, .016), (4.2, .010), (4.5, 0)])      # more room in front: pouch pockets, buttons, cables
BIB_TOPS = "tee longsleeve henley scoop boat raglan jersey polo turtle sweater cable hoodie shirt shirt_rolled blouse ruffle peter".split(); _TOPS = {}      # not mandarin: its long hem (2.80) follows the right leg even in the middle of the front, so it comes out from under every bib
def real_tops(B, q):
    """Search trees of all tops that are worn below a bib, from clothes_tops.py (without arms and collars). A private copy of that file is loaded, so its parts are not entered twice. [] if it cannot be used: then the example shirt and OVER have to do."""
    if (id(B), q) in _TOPS: return _TOPS[(id(B), q)]
    if "file" not in _TOPS:
        import importlib.util; keep = clothes.PARTS, clothes.OWNER; clothes.PARTS, clothes.OWNER = {}, {}; _TOPS["file"] = {}
        try: sp = importlib.util.spec_from_file_location("tops_under_bibs", os.path.join(HERE, "clothes_tops.py")); M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M); _TOPS["file"] = dict(clothes.PARTS)
        except Exception as e: print("bibs: clothes_tops.py cannot be used:", repr(e)[:120], flush=True)
        finally: clothes.PARTS, clothes.OWNER = keep
    T, K, Z, Y_ = [], [], [], []
    for n in BIB_TOPS:
        fn = _TOPS["file"].get("top:" + n)
        if not fn: continue
        try: m = fn(B, q)[0]; F = [f for f, a in zip(m.f, m.a) if a[2] != "collar" and not sleeve(m, f)]; k = [i for i, a in enumerate(m.a) if a[2][:3] != "arm" and a[2] != "collar"]; m.f, m.a = [m.f[i] for i in k], [m.a[i] for i in k]; T.append(m.bvh()); K.append(outer_points(m, F)); Y_.append((np.array(m.v, float), np.array(m.w, float), [list(f) for f in F])); V_ = [i for i in {i for f in m.f for i in f} if 2.6 < dn(m.v[i][1]) < 3.6]; Z.append(([m.v[i] for i in V_], [m.w[i] for i in V_]))
        except Exception as e: print("bibs: top", n, "left out:", repr(e)[:120], flush=True)
    _TOPS[("moves", id(B), q)] = (np.array([v for z in Z for v in z[0]]), np.array([w for z in Z for w in z[1]])); _TOPS[(id(B), q)] = T; _TOPS[("points", id(B), q)] = np.vstack([k[0] for k in K]) if K else np.zeros((0, 3)); _TOPS[("cloth", id(B), q)] = Y_; _TOPS[("bones", id(B), q)] = np.vstack([k[1] for k in K]) if K else np.zeros((0, len(BONES))); return T
ARMS_ = [i for i, b in enumerate(BONES) if b[:3] == "arm" or b[:4] == "fore" or b[:4] == "hand"]
def sleeve(m, f): return float(np.mean([m.w[i][ARMS_].sum() for i in f])) > .5      # by the bones, not by the name of the region: the cloth beside the bust is called "arm" as well
def outer_points(m, F):
    """Corners, middles of edges and faces of a top between hem and armhole, and their bone weights."""
    P, w_ = [], []
    for f in F:
        for L, src in ((P, m.v), (w_, m.w)): q = [np.asarray(src[i], float) for i in f]; L += q + [(q[i] + q[i - 1]) / 2 for i in range(len(q))] + [np.mean(q, axis=0)]
    if not P: return np.zeros((0, 3)), np.zeros((0, len(BONES)))
    P, k = np.unique(np.round(np.array(P), 4), axis=0, return_index=True); y = np.array([dn(v) for v in P[:, 1]]); ok = (y > 2.60) & (y < 4.25); return P[ok], np.array(w_)[k][ok]
def enclose(m, B, q, margin=(.018, .018, .024, .018)):
    """Bib and hips are pushed out exactly where one of the real tops would come through, corners, edges and faces of them, and nowhere else. (Room for all everywhere made hips like a pear.)"""
    real_tops(B, q); U = body_of(B); P = _TOPS[("points", id(B), q)]; nb = [set() for _ in m.v]; axis = lambda y: V3(0, y, U.MID(dn(y))[2])
    for f in m.f:
        for i in range(len(f)): nb[f[i]].add(f[i - 1]); nb[f[i - 1]].add(f[i])
    for round_ in range(9):
        T = [f for f, _ in m.tris()]; t = BVHTree.FromPolygons([Vector(p) for p in m.v], [list(f) for f in T]); push, most = {}, 0
        for p in P:
            o = axis(p[1]); d = p - o; L = float(np.linalg.norm(d)); d = d / max(L, 1e-6); h = t.ray_cast(Vector(p + d * .40), Vector(-d), .62)      # from outside, but not as far as the other side of the bib
            if h[0] is None: continue
            need = margin[q] * (lerp(.35, 1, smooth(2.98, 3.12, dn(p[1]))) + .8 * smooth(3.14, 3.36, dn(p[1]))) - .40 + h[3]      # close at the hem: there the hem of a cardigan has to go over it
            if not 0 < need < .25: continue
            f = T[h[2]]; c = np.linalg.lstsq(np.vstack([np.column_stack([m.v[i] for i in f]), np.ones(3)]), np.r_[np.array(h[0]), 1], rcond=None)[0]; c = np.clip(c, 0, 1); k = need / max((c ** 2).sum(), .3); most = max(most, need)
            for i, x in zip(f, c): push[i] = max(push.get(i, 0), min(x * k, need * 1.3))
        for i, x in push.items(): p = m.v[i]; m.v[i] = p + unit((p - axis(p[1])) * V3(1, 0, 1)) * x
        if round_ < 6:      # what was pushed takes its neighbours along a little, so there is no dent beside it
            X = np.array(m.v); rad_ = np.array([np.linalg.norm((p - axis(p[1]))[[0, 2]]) for p in X])
            for i in range(len(X)):
                y = dn(X[i][1])
                if 2.70 < y < 3.9 and nb[i]: g = rad_[list(nb[i])].mean() - rad_[i] - .010; m.v[i] = X[i] + (unit((X[i] - axis(X[i][1])) * V3(1, 0, 1)) * g * .35 if 0 < g < .1 else 0)
        if most < .0015: break
    return m
SHAPES_ = [dict(fem=1, elder=1, heavy=.3), dict(fem=1, heavy=1), dict(masc=1, heavy=1), dict(masc=1), dict(fem=1), dict(kid=1, masc=.1)]
def room(m, B, q, margin=(.014, .024, .024, .020)):
    """The same on real people: a body shape moves the bib and the top below it not quite alike (on an old woman the hoodie came through the corner of the bib), so there is room for each of them."""
    P, Wp = _TOPS[("points", id(B), q)], _TOPS[("bones", id(B), q)]
    if not len(P): return m
    U = body_of(B); T = [f for f, _ in m.tris()]; axis = lambda p: V3(0, p[1], U.MID(dn(p[1]))[2]); D = np.array([unit((p - axis(p)) * V3(1, 0, 1)) for p in P]); lim = np.array([margin[q] * lerp(.35, 1, smooth(2.98, 3.14, dn(p[1]))) for p in P])
    for mix in SHAPES_:
        Q = B.shaped(P, Wp, mix); near = range(len(P))
        for round_ in range(4):
            t = BVHTree.FromPolygons([Vector(p) for p in B.shaped(np.array(m.v), np.array(m.w), mix)], [list(f) for f in T]); V = B.shaped(np.array(m.v), np.array(m.w), mix); push, most, nx = {}, 0, []
            for j in near:
                h = t.ray_cast(Vector(Q[j] + D[j] * .40), Vector(-D[j]), .60)
                if h[0] is None: continue
                need = lim[j] - .40 + h[3]
                if need > -.03: nx.append(j)
                if not 0 < need < .16: continue
                f = T[h[2]]; c = np.linalg.lstsq(np.vstack([np.column_stack([V[i] for i in f]), np.ones(3)]), np.r_[np.array(h[0]), 1], rcond=None)[0]; c = np.clip(c, 0, 1); k = need / max((c ** 2).sum(), .3); most = max(most, need)
                for i, x in zip(f, c): push[i] = max(push.get(i, 0), min(x * k, need * 1.3))
            for i, x in push.items(): m.v[i] = m.v[i] + unit((m.v[i] - axis(m.v[i])) * V3(1, 0, 1)) * x
            near = nx
            if most < .002: break
        # and the other way round: no corner and no edge of the bib may lie below a top (rays through the points of a top pass beside the free edge of the bib)
        X = [BVHTree.FromPolygons([Vector(p) for p in B.shaped(v, w, mix)], f) for v, w, f in _TOPS[("cloth", id(B), q)]]; E = [(i, i) for i in sorted({i for f in T for i in f}) if dn(m.v[i][1]) > 2.95] + sorted({(min(a, b), max(a, b)) for f in T for a, b in zip(f, f[1:] + f[:1]) if min(dn(m.v[a][1]), dn(m.v[b][1])) > 2.95})
        for round_ in range(4):
            mv = np.array(m.v); V = B.shaped(mv, np.array(m.w), mix); push, most = {}, 0
            for a, b in E:
                p, o = (V[a] + V[b]) / 2, (mv[a] + mv[b]) / 2; d = unit((o - axis(o)) * V3(1, 0, 1)); L = margin[q] * lerp(.35, 1, smooth(2.98, 3.14, dn(o[1]))); need = max((L + .30 - h[3] for h in (t.ray_cast(Vector(p + d * .30), Vector(-d), .30 + L) for t in X) if h[0] is not None), default=0)
                if 0 < need < .16: push[a] = max(push.get(a, 0), need); push[b] = max(push.get(b, 0), need); most = max(most, need)
            for i, x in push.items(): m.v[i] = m.v[i] + unit((m.v[i] - axis(m.v[i])) * V3(1, 0, 1)) * x
            if most < .002: break
    return m
def along(m, B, q, lo=2.45, hi=2.76, top=3.5):
    """Hips and lower bib take the bone weights of the tops below them (they reach down to 2.93), so a leg that steps forward does not push cloth of the top out."""
    for i, p in enumerate(m.v):
        y = dn(p[1])
        if lo < y < top: w = tops_w(B, q, p); m.w[i] = m.w[i] if w is None else wmix(m.w[i], w, smooth(lo, hi, y) * smooth(top, top - .2, y))
    return m
def over(B, q):
    """Smooth surface that lies over the usual tops: over(y, a) = distance from the middle (as in Under.trunk). The straps use it as well."""
    U = body_of(B)
    def go():
        t = shirt_of(B, q)[1]; TT = real_tops(B, q); Y = np.arange(2.80, 4.86, .07); A = np.arange(48) * TAU / 48; R = np.zeros((len(Y), 48))
        for j, y in enumerate(Y):
            for i, a in enumerate(A): d = V3(math.cos(a), 0, math.sin(a)); h = t.ray_cast(Vector(U.MID(y)), Vector(d), 1.1); R[j, i] = max(U.trunk(y, a, .9) + float(OVER(y)[0]) + float(FRONT(y)[0]) * smooth(.95, .55, abs((a - pi / 2 + pi) % TAU - pi)) + .016 * smooth(3.4, 3.7, y) * smooth(4.5, 4.2, y) * smooth(.75, .40, abs((a + pi / 2 + pi) % TAU - pi)), (h[3] + .018) if h[0] is not None else 0)
        R0 = R.copy()
        if TT:      # the outermost point of all tops in every direction, looked for from outside
            for j, y in enumerate(Y):
                if y > 4.34: continue
                for i, a in enumerate(A):
                    d = V3(math.cos(a), 0, math.sin(a)); r0 = U.trunk(y, a, .9); o = U.MID(y) + d * (r0 + .24); H = [h[3] for h in (x.ray_cast(Vector(o), Vector(-d), .24) for x in TT) if h[0] is not None]; r = r0 + .24 - min(H) + lerp(.020, .036, smooth(2.90, 3.05, y)) * lerp(1, .6, smooth(3.5, 3.9, y)) if H else 0      # room, because top and bib move a little differently with pose and figure
                    R[j, i] = max(r0 + float(OVER(y)[0]) + .016 * smooth(3.4, 3.7, y) * smooth(.75, .40, abs((a + pi / 2 + pi) % TAU - pi)), r, R[j, i] * smooth(4.20, 4.34, y))
        mean = lambda S: (S + np.roll(S, 1, 1) + np.roll(S, -1, 1) + np.vstack([S[:1], S[:-1]]) + np.vstack([S[1:], S[-1:]])) / 5
        def soft(R):
            S = R.copy()
            for _ in range(7): S = np.maximum(mean(S), R - .004)
            return np.maximum(mean(mean(S)), R - .008)
        S = soft(R)
        if q == 0: k = np.array([smooth(2.96, 3.08, y) for y in Y])[:, None]; S = soft(R0) * (1 - k) + S * k      # the lowest part goes under the hems of the jackets, so it stays close
        return Y, S
    Y, S = U.keep(("over", q), go)
    def f(y, a): v = max(0, min(len(Y) - 1.001, (y - Y[0]) / .07)); j = int(v); u = (a % TAU) / TAU * 48; i = int(u) % 48; k = u - int(u); r = lambda j: S[j, i] * (1 - k) + S[j, (i + 1) % 48] * k; return lerp(r(j), r(j + 1), v - j)
    return f
def bib(B, q, edge, y0, spread, rows, cols=None):
    """-> upper(m, N): rings from height y0 up to the cut edge. edge(d): height of the upper edge, d = angle from the front middle (0) to the middle of the back (pi);
    spread(d, v): where a column that starts at angle d stands at v (0 below ... 1 at the edge)."""
    U, O = body_of(B), over(B, q)
    def up_(m, N):
        R = []
        for v in rows:
            P = []
            for t in cols or [TAU * i / N for i in range(N)]: t = t - pi / 2; t = (t + pi) % TAU - pi; sg = 1 if t >= 0 else -1; d = spread(abs(t), v); y = lerp(y0, edge(d), v); a = pi / 2 + sg * d; P.append(U.MID(y) + V3(math.cos(a), 0, math.sin(a)) * O(y, a))
            R.append(m.ring(P, [B.weights(p, SKIN) for p in P]))
        return R
    return up_
def under_jackets(m, y0=2.99):
    """Bib and straps get the region "arm": every jacket with sleeves lists it and so hides them. They have to leave room for hoods, pouch pockets and cables below them, so there is none for a jacket above."""
    for i, (f, a) in enumerate(zip(m.f, m.a)):
        if a[2] == "" and dn(np.mean([m.v[j][1] for j in f])) > y0: m.a[i] = (*a[:2], "armL", *a[3:])
def trunk_uv(p, a, c):
    """Trousers: round the trunk the picture is laid so that the folds fanning out from the crotch lie in front and the seat is calm; above the waist it stops (it would begin again with the folds at the ankle)."""
    if a[2][:3] == "leg": return cloth_uv(p, a, c)
    an = lambda q: math.atan2(q[0], q[2] + 1e-9); x, y = an(p), an(c); return ((x + round((y - x) / TAU) * TAU) * .30 - .37, min(dn(p[1]), 3.55))
def plain_uv(p, a, c): return cloth_uv(p, (a[0], a[1], "") if a[2][:3] == "arm" else a, c)
def whole_uv(p, a, c): return cloth_uv(p, (a[0], a[1], ""), c)      # wide legs take their folds like a skirt, so nothing breaks off at the crotch
def straps(m, B, q, front, back, w=.115, x=.315, slot="bottom", h=None, tone=1.0, cross=True, n=None):
    """Two straps from the bib over the shoulders to the back; front and back: (angle from the middle, height) of their ends."""
    U = body_of(B); O = over(B, q); t = shirt_of(B, q)[1]; h = h or (.018, .018, .02, .02)[q]; n = n or [14, 7, 6, 6][q]; g = GAP[q]; C = V3(0, up(4.20), -.03); ends = []
    def on(xx, yy, zz, s): d = V3(0, math.sin(s), math.cos(s)); o = V3(xx, yy, zz); r = t.ray_cast(Vector(o + d * 1.4), Vector(-d), 1.4); return (np.array(r[0]), np.array(r[1]) if np.array(r[1]) @ d > 0 else -np.array(r[1])) if r[0] is not None else (o + d * .35, d)
    for sg in (1, -1):
        a = pi / 2 - sg * front[0]; ra = O(front[1], a); xf = math.cos(a) * ra; xb = (-sg if cross else sg) * math.sin(back[0]) * O(back[1], -pi / 2); P, Ns = [], []
        for i in range(n):
            u = i / (n - 1); s = lerp(0, pi, u); yy = lerp(up(front[1]), up(back[1]), smooth(.5, 1, u)) if u > .5 else lerp(up(front[1]), C[1], smooth(.02, .30, u)); xx = lerp(xf, sg * x, smooth(0, .42, u)) if u < .5 else lerp(sg * x, xb, smooth(.52, 1.0, u)); p, nn = on(xx, yy, C[2], s); P.append(p); Ns.append(nn)
        for _ in range(3): Ns = [unit(Ns[max(i - 1, 0)] + 2 * Ns[i] + Ns[min(i + 1, n - 1)]) for i in range(n)]; P = [P[i] if i in (0, n - 1) else P[i] * .5 + (P[i - 1] + P[i + 1]) * .25 for i in range(n)]
        lift = [g + (.012 if sg > 0 and cross and u > .72 else 0) + (.010 if q < 2 else .02) * math.sin(pi * u) for u in np.linspace(0, 1, n)]; Q = [p + nn * l for p, nn, l in zip(P, Ns, lift)]
        for k_ in range(7):      # over the shoulder: also the middle between two points stays outside; smoothed in between, so there is no peak
            if k_ in (2, 4): Q = [p if i in (0, n - 1) or dn(p[1]) < 4.30 else p * .5 + (Q[i - 1] + Q[i + 1]) * .25 for i, p in enumerate(Q)]
            for i in range(2 * n - 1):
                a_, b_ = i // 2, (i + 1) // 2; p = (Q[a_] + Q[b_]) / 2
                if dn(p[1]) < 4.30: continue
                o = V3(p[0], C[1], C[2]); d = unit(p - o); r = max((h[3] for h in (t_.ray_cast(Vector(o + V3(e, 0, 0)), Vector(d), 1.4) for t_ in ([t] + (real_tops(B, q) if q > 1 else [])) for e in (-w * .45, 0, w * .45)) if h[0] is not None), default=0); short = r + g * (.75 if q < 2 else .9) - np.linalg.norm(p - o)
                if short > 0: k2 = .55 if a_ != b_ else 1; Q[a_] = Q[a_] + d * short * k2; Q[b_] = Q[b_] + d * short * k2 * (a_ != b_)
        for i, p in enumerate(Q): y = dn(p[1]); c = U.MID(y); a = math.atan2(p[2] - c[2], p[0]); r = math.hypot(p[2] - c[2], p[0]); k = smooth(4.62, 4.40, y); Q[i] = p + V3(math.cos(a), 0, math.sin(a)) * k * max(0, O(y, a) + (.004 if i / (n - 1) < .5 else .008) - r)
        if q > 1: strip(m, [(p, nn, B.weights(p, SKIN)) for p, nn in zip(Q, Ns)], w * 1.1, slot, tone, h=.006); ends.append(((Q[0], Ns[0]), (Q[-1], Ns[-1]), unit(Q[1] - Q[0]), unit(Q[-2] - Q[-1]))); continue
        k0 = len(m.f); ribbon(m, Q, Ns, w, slot, reg="", h=h, tone=tone, ws=[B.weights(p, SKIN) for p in Q])
        for f in range(k0, len(m.f)):      # outwards
            i = min(n - 1, (f - k0) // 3); p = [m.v[j] for j in m.f[f]]; c = np.cross(p[1] - p[0], p[2] - p[0]); mid = np.mean(p, axis=0) - (Q[i] + Q[min(i + 1, n - 1)]) / 2
            if c @ (mid + Ns[i] * 1e-4) < 0: m.f[f] = tuple(reversed(m.f[f]))
        ends.append(((Q[0], Ns[0]), (Q[-1], Ns[-1]), unit(Q[1] - Q[0]), unit(Q[-2] - Q[-1])))
    return ends
def buckle(m, B, p, n, t, w=.115, slot="gold"):
    """A sliding metal loop and the round button that holds it: at the lower end of a strap (t = up along the strap)."""
    s = unit(np.cross(t, n)); wt_ = B.weights(p, SKIN); L = [p + s * a * w * .60 + t * b * .10 + n * .024 for a, b in ((-.42, -.95), (-1, -.05), (-1, .75), (1, .75), (1, -.05), (.42, -.95), (-.42, -.95))]; tube(L, .0095, 3, m=m, slot=slot, reg="", w=wt_, caps=(False, False)); stud(m, p - t * .085 + n * .008, n, .032, wt_, slot, "")

# ---------- the parts ----------
def heel_free(m, B):
    """Furthest level: a leg has only four corners there, so the hem behind stands off from the heel of the shoe."""
    U = body_of(B)
    for i, p in enumerate(m.v):
        y = dn(p[1]); c = U.axis(max(y, .3))[2]
        if y < .75: m.v[i] = p + V3(0, 0, -.075 * smooth(c + .05, c - .12, p[2])) + V3(math.copysign(.02, p[0]), 0, 0) * smooth(c + .05, c - .12, p[2])
def finish(m, B, q, sheet="trousers", hide=ALL_LEG, mats=None, uv=trunk_uv, covers=None, on=None, bare=None, inner=False):
    if on: settle(m, on)
    if q == 3 and "shinA" in hide and hasattr(m, "legs"): heel_free(m, B)
    if getattr(m, "under", 0) and q < 2: tucked(m, B, q, gap=(.020, .026, .03, .03), thin=.002)      # pockets and seams stay under the hem, too
    if getattr(m, "under", 0): over_shirt(m, B, q)
    if inner: plug(m, on or On(m, m.U), q)
    if bare: shin(m, B, q, bare)
    N = np.array(m.normals()); N = np.round(N * 28) / 28; m.v = [np.round(p * 32767 / 56) * 56 / 32767 for p in m.v]; m.w = [plain(w) for w in m.w]      # steps of half a millimetre, 2 % and 2 degrees
    meta = dict(hide=list(hide), mats=mats or {}); (meta.update(covers=covers) if covers else None); return m, dict(uv=lambda p, a, c: tuple(round(float(x) * 200) / 200 for x in uv(p, a, c)), sheet=lambda a: None if len(a) > 3 else sheet, normals=N, meta=meta, asis=True)
def plain(w):
    """Weights in steps of 1/51, at most four, adding up to 1."""
    o = np.argsort(-w)[:4]; k = w[o] / max(w[o].sum(), 1e-9) * 51; f = np.floor(k); r = int(round(51 - f.sum())); f[np.argsort(-(k - f))[:r]] += 1; out = np.zeros_like(w); out[o] = f / 51; return out

LEG_ = lambda sg: "leg" + "LR"[sg < 0]
def leg_place(m, c): c = np.abs(c) * V3(1, 1, 0) + V3(0, 0, c[2]); y = dn(c[1]); o = m.U.axis(max(.3, min(2.8, y))); return y, math.atan2(c[2] - o[2], c[0] - o[0])      # (height, direction) of a point of either leg
def seam(m, on, rows, w=.014, tone=.82, h=.006, a=0.0, slot="bottom", ends=(0, None), top=(3.34, 3.22, 3.07, 2.94, 2.82)):
    """The outer seam of both legs, from the waistband down over the rings of the leg."""
    for sg in (1, -1):
        k0 = len(m.f); strip(m, [on.ray(V3(sg * .15, up(y), lerp(m.U.axis(2.7)[2], 0, smooth(2.7, 3.35, y))), V3(sg, 0, 0)) for y in top] + [on.leg(sg, r[0], a) for r in rows[ends[0]:ends[1]]], w, slot, tone, LEG_(sg), h)
        for i in range(k0, len(m.f)): y = dn(np.mean([m.v[v][1] for v in m.f[i]])); m.a[i] = (*m.a[i][:2], "waist" if y > WAIST else LEG_(sg), *m.a[i][3:])
def front_pockets(m, on, L, w=.028, tone=1.10, h=.008):
    """Slanted pockets in front. L: (height, angle from the front middle)."""
    for sg in (1, -1): strip(m, [on.trunk(y, pi / 2 - sg * a) for y, a in L], w, tone=tone, h=h)
def fly(m, on, y0=3.36, y1=2.98, a=.07):
    strip(m, [on.trunk(y, pi / 2 - (a if y > y1 + .06 else 0)) for y in np.linspace(y0, y1, 4)], .012, tone=.80, h=.004)
def waist_button(m, on, a=pi / 2, r=.024, slot="button", y=3.408): p, n, w = on.trunk(y, a); stud(m, p, n, r, w, slot, "waist")

@part("bottom:trousers")
def trousers(B, q):
    """Smart trousers: pressed creases front and back, slanted pockets, welt pockets behind, a straight leg that breaks softly on the shoe."""
    prof = [(2.9, .30, .30, 0, 0, 0), (2.6, .290, .300, .0, .0, .25), (2.2, .250, .275, 0, .0, .7), (1.64, .215, .245, 0, .0, .9), (1.0, .200, .235, 0, -.02, 1), (.5, .188, .225, 0, -.02, 1), (.2, .184, .222, 0, -.01, 1)]
    rows = [[(2.70,), (2.46,), (2.20,), (1.96, .002, .02, 1.6), (1.78, -.004, .05, 1.6), (1.62, .008, .05, 1.6), (1.46, -.002, .03, 1.6), (1.16,), (.86, .002), (.70, .010, .03, 1.2), (.60, -.008, .045, 1.2), (.48, .012, .05, 1.4), (.36, -.002, .02, 1.4), (.24,)],
            [(2.62,), (2.2,), (1.84,), (1.62, .006), (1.42,), (.92,), (.62, .010), (.42, -.002), (.24,)], [(2.5,), (1.95,), (1.62,), (1.1,), (.25,)], [(1.66,), (.25,)]][q]
    cr = lambda a, y, sg: (.034 if q == 0 else .022) * (gauss((a - pi / 2 + pi) % TAU - pi, .12) + gauss((a + pi / 2 + pi) % TAU - pi, .12)) * smooth(2.8, 2.4, y) if q < 3 else 0
    m = legs(B, q, prof, rows, trunk=TRUNK[q], band=BAND if q == 0 else ((3.37, .004), (3.470, -.012)) if q == 1 else ((3.44, 0),), flute=cr, ease=lambda y: lerp(.030, .05, smooth(2.6, 2.0, y)), drape=.35)
    on_shoe(m); tucked(m, B, q); soften(m); B.lift(m, .012 if q < 2 else .022, only=BELOW); on = None
    if q in (1, 2): clear(m, B, .016)
    if q < 2: m.hem(.016, .05, keep=lambda p: p[1] > 3); on = On(m, m.U)
    if q == 0:
        front_pockets(m, on, ((3.36, .785), (3.22, .92), (3.07, 1.05), (2.96, 1.12))); fly(m, on); seam(m, on, rows, ends=(0, -3))
        for sg in (1, -1): patch(m, grid(lambda u, y: on.trunk(y, -pi / 2 + sg * u), C15(1, 2, 3), (3.22, 3.165)), .010, tone=1.10)      # welt pockets behind
        loops(m, on, [rad(d) for d in (55, 125, 180, 235, 305, 0)]); waist_button(m, on, r=.022); split_waist(m)
    m.under = 1; return finish(m, B, q, "trousers", mats={"bottom": ["wool", .84]}, covers=["leg", "under"], on=on)

@part("bottom:chinos")
def chinos(B, q):
    """Chinos: a slim, tapered leg that ends above the ankle with a narrow turn-up, slash pockets, a buttoned pocket behind. They cover shafts and socks."""
    prof = [(2.9, .30, .31, 0, 0, 0), (2.6, .275, .292, 0, 0, .35), (2.2, .240, .264, 0, 0, .7), (1.64, .208, .238, 0, -.005, .9), (1.2, .200, .245, 0, -.035, .9), (.9, .186, .232, 0, -.040, 1), (.6, .168, .202, 0, -.026, 1), (.3, .152, .180, 0, -.005, 1)]
    rows = [[(2.68,), (2.42, .003), (2.16,), (1.94, .006, .04, 1.5), (1.78, -.006, .05, 1.5), (1.64, .010, .05, 1.5), (1.50, -.004, .04, 1.5), (1.30, .004), (1.0,), (.76, .004, .02, 4.4), (.62, -.004, .02, 4.4), (.515, .000), (.510, .015), (.405, .018)],
            [(2.40,), (1.86, .006), (1.64, -.002), (1.45, .004), (.95,), (.515, 0), (.51, .015), (.405, .018)], [(2.5,), (1.95,), (1.62,), (1.05,), (.40, .012)], [(1.62,), (.40, .012)]][q]
    m = legs(B, q, prof, rows, trunk=TRUNK[q], band=BAND if q == 0 else ((3.37, .004), (3.470, -.012)) if q == 1 else ((3.44, 0),), ease=lambda y: lerp(.026, .040, smooth(2.6, 2.0, y)), drape=.30)
    tucked(m, B, q); soften(m); B.lift(m, .012 if q < 2 else .022, only=BELOW); hem_room(m, B, q); on = None; m.paint(lambda c, a: (a[0], 1.12, a[2]) if dn(c[1]) < .512 and a[2][:3] == "leg" and q < 2 else a)
    if q < 2: m.hem(.016, .05, keep=lambda p: p[1] > 3); on = On(m, m.U)
    if q == 0:
        front_pockets(m, on, ((3.36, .92), (3.22, 1.12), (3.07, 1.30)), .022, .80, .005); front_pockets(m, on, ((3.36, .86), (3.22, 1.06), (3.07, 1.24)), .040, 1.06); fly(m, on); seam(m, on, rows, .012, .84, ends=(0, -3))
        for sg in (1, -1): patch(m, grid(lambda u, y: on.trunk(y, -pi / 2 + sg * u), C15(1, 2, 3), (3.22, 3.17)), .009, tone=.90); p, n, w = on.trunk(3.146, -pi / 2 + sg * C15(2)[0]); stud(m, p, n, .015, w, "bottom", "", 6, .008)
        loops(m, on, [rad(d) for d in (60, 120, 200, 270, 340)], w=.034); waist_button(m, on, r=.022); split_waist(m)
    m.under = 1; return finish(m, B, q, "trousers", mats={"bottom": ["twill", .84]}, covers=["leg", "under"], on=on, bare=(.52, .52, .50, .50)[q])

@part("bottom:shorts")
def shorts(B, q):
    """Wide summer shorts to just above the knee with a broad turn-up, belt loops and patch pockets behind."""
    prof = [(2.9, .32, .34, 0, 0, 0), (2.6, .320, .345, .005, .005, .7), (2.3, .318, .345, .012, .01, 1), (1.9, .322, .350, .018, .015, 1)]
    rows = [[(2.70,), (2.54, .004), (2.38, -.002), (2.24, .004), (2.125, .000), (2.12, .016), (1.96, .018)], [(2.6,), (2.35,), (2.125,), (2.12, .016), (1.96, .018)], [(2.50,), (2.24,), (1.96, .012)], [(2.52,), (2.24,), (1.96, .012)]][q]
    fl = lambda a, y, sg: .015 * smooth(2.75, 2.1, y) * (math.cos(4 * a + .3) + .4 * math.sin(a * 2 + sg)) if q == 0 else 0
    m = legs(B, q, prof, rows, trunk=TRUNK[q], band=BAND if q == 0 else ((3.37, .004), (3.470, -.012)) if q == 1 else ((3.44, 0),), ease=.045, drape=.35, flute=fl)
    tucked(m, B, q); soften(m); B.lift(m, (.014, .038, .056, .080)[q], only=BELOW); q > 1 and clear(m, B, .030, 1.98, 2.95); on = None; m.paint(lambda c, a: (a[0], 1.10, a[2]) if dn(c[1]) < 2.122 and a[2][:3] == "leg" and q < 2 else a)
    if q < 2: m.hem(.020, .07, keep=lambda p: p[1] > 3.2); on = On(m, m.U)
    if q == 0:
        front_pockets(m, on, ((3.30, .785), (3.18, .95), (3.07, 1.16), (3.02, 1.40)), .026, .82, .005); fly(m, on); seam(m, on, rows, .014, .84, ends=(0, -2)); loops(m, on, [rad(d) for d in (55, 125, 180, 235, 305, 0)]); waist_button(m, on)
    if q < 2: seat_pockets(m, on, q, C15(1, 2, 3) if q == 0 else (.26, .80), (3.18, 3.07, 2.92) if q == 0 else (3.20, 2.92), tip=.0); split_waist(m)
    m.under = 1; return finish(m, B, q, "trousers", hide=["hips", "thighA"], mats={"bottom": ["cotton", .86]}, on=on)

@part("bottom:cargo")
def cargo(B, q):
    """Work trousers: a roomy canvas leg, big bellows pockets with flaps on the thighs, reinforced knees, the hem gathered by a strap."""
    prof = [(2.9, .32, .33, 0, 0, 0), (2.6, .322, .340, .005, 0, .6), (2.2, .302, .328, .005, 0, .95), (1.64, .276, .305, .005, .005, 1), (1.0, .262, .296, 0, -.015, 1), (.62, .246, .282, 0, -.015, 1), (.42, .214, .250, 0, -.005, 1), (.2, .184, .226, 0, .0, 1)]
    rows = [[(2.68,), (2.42, .004), (2.16,), (1.96, .012, .05, 1.6), (1.80, -.008, .06, 1.6), (1.62, .010, .06, 1.6), (1.44, -.006, .04, 1.6), (1.20, .008), (.94, -.004, .03, 1.2), (.74, .014, .05, 1.2), (.58, -.006, .05, 1.2), (.47, .020, .04, 1.3), (.385, -.012), (.375, .004), (.29, .004)],
            [(2.6,), (2.2,), (1.88, .010), (1.60, -.002), (1.05, .004), (.60, .012), (.385, -.012), (.29, .002)], [(2.5,), (1.95,), (1.6,), (.9,), (.30,)], [(1.66,), (.30,)]][q]
    m = legs(B, q, prof, rows, trunk=TRUNK[q], band=BAND if q == 0 else ((3.37, .004), (3.470, -.012)) if q == 1 else ((3.44, 0),), ease=.05, drape=.40, free=.4)
    on_shoe(m, .080, y0=.30, y1=.56); tucked(m, B, q); soften(m); B.lift(m, .012 if q < 2 else .022, only=BELOW); on = None; knee = lambda c: q < 2 and 1.42 < leg_place(m, c)[0] < 2.17 and abs(leg_place(m, c)[1] - pi / 2) < (.80 if q == 0 else .95); m.paint(lambda c, a: ("bottom2" if a[2][:3] == "leg" and (c[1] < .40 and q < 2 or knee(c)) else a[0], a[1], a[2]))
    if q < 2: m.hem(.016, .05, keep=lambda p: p[1] > 3); on = On(m, m.U)
    if q < 2:
        for sg in (1, -1):
            U_ = (-.40, 0, .40) if q == 0 else (-.40, .40); bag = lambda v, u: .030 + .022 * math.sin(pi * min(1, v + .15)) if q == 0 else .034
            patch(m, grid(lambda u, y: on.leg(sg, y, u + .10), U_, (2.42, 2.24, 2.06) if q == 0 else (2.42, 2.06)), bag, tone=1.05, reg=LEG_(sg)); patch(m, grid(lambda u, y: on.leg(sg, y, u * 1.12 + .10), U_, (2.50, 2.35)), .056 if q == 0 else .052, tone=1.14, reg=LEG_(sg))      # pocket and flap
            if q == 0:
                for u in (-.24, .24): p, n, w = on.leg(sg, 2.385, u + .10); stud(m, p + n * .056, n, .022, w, "metal", LEG_(sg), 6)
        if q == 0:
            for sg in (1, -1): strip(m, [on.leg(sg, 2.10, pi / 2 + u) for u in np.linspace(-.79, .79, 5)], .022, "bottom", .86, LEG_(sg), .006)
            front_pockets(m, on, ((3.34, .70), (3.20, .80), (3.07, 1.02), (3.02, 1.32)), .030, 1.10); fly(m, on); loops(m, on, [rad(d) for d in (55, 125, 180, 235, 305, 0)], w=.05); waist_button(m, on, slot="metal")
        if q == 0: seat_pockets(m, on, q, C15(1, 2, 3), (3.24, 3.15, 3.05, 2.93), tip=0, flap=.070); split_waist(m)
    m.under = 1; return finish(m, B, q, "trousers", mats={"bottom": ["canvas", .9], "bottom2": ["canvas", .9]}, covers=["leg", "under"], on=on)

@part("bottom:leggings")
def leggings(B, q):
    """Leggings to below the calf: second skin with a high soft waistband, a panel in the second colour down the side and a band at the hem."""
    prof = [(2.9, .3, .3, 0, 0, 0), (.2, .1, .1, 0, 0, 0)]
    rows = [[(2.66,), (2.40,), (2.12,), (1.94,), (1.80, .004, .02, 4.7), (1.70, -.001, .03, 4.7), (1.60, .004, .02, 4.7), (1.42,), (1.22,), (1.02,), (.86,), (.745, .001), (.74, .006), (.66, .006)], [(2.55,), (2.15,), (1.80,), (1.58,), (1.20,), (.96,), (.66,)], [(2.4,), (1.7,), (1.12,), (.66,)], [(1.62,), (.66,)]][q]
    m = legs(B, q, prof, rows, trunk=TRUNK[q], band=((3.300, .000), (3.306, .007), (3.50, .007), (3.54, .002)) if q == 0 else ((3.30, .0), (3.52, .006)) if q == 1 else ((3.46, 0),), off=.014 if q < 2 else .024, ease=.012 if q < 2 else .024, drape=.12, w_soft=0)
    tucked(m, B, q); soften(m); B.lift(m, (.014, .016, .022, .024)[q], only=BELOW)      # (no skin below them but the calf they bring themselves: shin)
    if q < 2: m.paint(lambda c, a: ("bottom2", a[1], a[2]) if a[2][:3] == "leg" and (abs(leg_place(m, c)[1]) < .40 or leg_place(m, c)[0] < .742) else a)
    if q < 2: m.hem(.008, .04, keep=lambda p: p[1] > 3)
    m.under = 1; return finish(m, B, q, None, mats={"bottom": ["plain", .62], "bottom2": ["plain", .55]}, covers=["under"], bare=(.80, .80, .78, .78)[q])

@part("bottom:joggers")
def joggers(B, q):
    """Sweatpants: soft and baggy, gathered at the waist and by a ribbed cuff, a white stripe down the side, a drawstring."""
    prof = [(2.9, .32, .34, 0, 0, 0), (2.6, .318, .345, 0, .0, .6), (2.2, .298, .330, .0, 0, .95), (1.64, .258, .290, 0, .005, 1), (1.0, .236, .278, 0, -.025, 1), (.66, .216, .252, 0, -.01, 1), (.54, .190, .222, 0, -.008, 1), (.50, .170, .202, 0, -.010, 1), (.3, .164, .196, 0, -.008, 1)]      # (the cuff goes over the ankle of high shoes)
    rows = [[(2.68,), (2.42, .004), (2.16,), (1.94, .012, .05, 1.6), (1.78, -.006, .06, 1.6), (1.62, .012, .06, 1.6), (1.44, -.004, .04, 1.6), (1.18, .006, .02, 1.2), (.94, -.004, .03, 1.2), (.76, .010, .03, 1.2), (.63, .006), (.545, .0), (.50, .000), (.36, .004)],
            [(2.40,), (1.86, .010), (1.60, -.002), (.98, .004), (.64, .008), (.50, 0), (.36, .002)], [(2.5,), (1.95,), (1.6,), (.76,), (.38, .01)], [(1.62,), (.38, .03)]][q]
    ga = lambda a, y, sg: (.012 * math.cos(8 * a) * gauss(y - .60, .10) if q == 0 else 0)
    m = legs(B, q, prof, rows, trunk=TRUNK[q], band=((3.350, .006), (3.365, -.004), (3.470, -.024)) if q == 0 else ((3.36, .004), (3.440, 0)) if q == 1 else ((3.44, 0),), off=lambda y: lerp(.034, .030, smooth(3.0, 3.4, y)), ease=.05, drape=.5, free=.4, flute=ga)
    tucked(m, B, q); soften(m); B.lift(m, .012 if q < 2 else .022, only=BELOW); hem_room(m, B, q); on = None; m.paint(lambda c, a: (a[0], .88, a[2]) if q < 2 and (dn(c[1]) < .52 or dn(c[1]) > 3.36) else a)
    if q < 2: m.hem(.014, .05, keep=lambda p: p[1] > 3); on = On(m, m.U); seam(m, on, rows, .050 if q == 0 else .06, 1.0, .006, slot="white", ends=(0, -2))
    if q == 0:
        front_pockets(m, on, ((3.30, .95), (3.18, 1.06), (3.07, 1.18), (2.97, 1.30)), .020, .80, .005)
        for sg in (1, -1): L = [on.trunk(y, pi / 2 - sg * a) for y, a in ((3.40, .06), (3.34, .11), (3.24, .13), (3.12, .10))]; tube([p + n * .012 for p, n, _ in L], .009, 4, m=m, slot="white", reg="waist", w=L[0][2])
        split_waist(m)
    m.under = 1; return finish(m, B, q, "trousers", mats={"bottom": ["fleece", .94], "white": ["cotton", .8]}, covers=["leg", "under"], on=on, bare=(.50, .50, .50, .50)[q])

@part("bottom:wide")
def wide_trousers(B, q):
    """Wide, flowing trousers to the floor: a flat front with one deep pleat on each side, cloth that falls straight from the hip in soft folds."""
    prof = [(2.9, .33, .38, 0, 0, .3), (2.6, .328, .375, .006, 0, .8), (2.2, .328, .372, .014, .005, 1), (1.64, .334, .374, .026, .005, 1), (1.0, .346, .386, .040, .005, 1), (.5, .358, .400, .052, .015, 1), (.05, .366, .410, .060, .025, 1)]
    rows = [[(2.68,), (2.42,), (2.12,), (1.84,), (1.62, .004), (1.40,), (1.10,), (.80,), (.52,), (.28,), (.09,)], [(2.6,), (2.15,), (1.64,), (1.15,), (.6,), (.09,)], [(2.5,), (1.64,), (.9,), (.10,)], [(1.64,), (.10,)]][q]
    amp = [.040, .028, 0, 0][q]; fl = lambda a, y, sg: amp * smooth(2.7, 1.0, y) * (math.cos(4 * a + .25 * sg) * (1 + .35 * math.cos(a * 2 + 1.1 * sg)) + .25 * math.cos(8 * a)) + (.022 * gauss((a - pi / 2 + pi) % TAU - pi, .14) * smooth(3.0, 2.7, y) if q == 0 else 0)
    m = legs(B, q, prof, rows, trunk=TRUNK[q], band=((3.32, 0), (3.33, .010), (3.470, -.018)) if q == 0 else ((3.34, .004), (3.470, -.012)) if q == 1 else ((3.44, 0),), ease=.05, drape=.45, free=.85, flute=fl)
    on_shoe(m, .150, .0, y0=.10, y1=.70, z=(-.22, .44)); tucked(m, B, q); soften(m); B.lift(m, .012 if q < 2 else .022, only=BELOW); on = None
    if q < 2: m.hem(.016, .05, keep=lambda p: p[1] > 3); on = On(m, m.U)
    if q == 0:
        for sg in (1, -1): strip(m, [on.trunk(y, pi / 2 - sg * C15(2)[0]) for y in (3.325, 3.22, 3.07, 2.94)], .020, tone=.78, h=.005)
        front_pockets(m, on, ((3.30, 1.10), (3.18, 1.20), (3.07, 1.31), (2.94, 1.42)), .018, .80, .005); waist_button(m, on, pi / 2 - .1); waist_button(m, on, pi / 2 + .1); split_waist(m)
    m.under = 1; return finish(m, B, q, "skirt", mats={"bottom": ["cotton", .82]}, uv=whole_uv, covers=["leg", "under"], on=on, inner=True)

@part("bottom:culottes")
def culottes(B, q):
    """Culottes: trousers as wide as a skirt that end at the calf, a box pleat in the middle of each leg, a tied belt."""
    prof = [(2.9, .345, .42, 0, 0, .4), (2.6, .350, .425, .006, 0, .9), (2.2, .362, .432, .020, .005, 1), (1.64, .386, .450, .046, .008, 1), (.9, .412, .474, .072, .01, 1)]
    rows = [[(2.68,), (2.44,), (2.18,), (1.92,), (1.66,), (1.40,), (1.16,), (.95,)], [(2.6,), (2.2,), (1.75,), (1.35,), (.95,)], [(2.5,), (1.7,), (.95,)], [(1.6,), (.95,)]][q]
    amp = [.030, .024, 0, 0][q]; fl = lambda a, y, sg: amp * smooth(2.75, 1.1, y) * (math.cos(4 * a + pi) * (.8 + .4 * math.cos(a + .8 * sg)) + .3 * math.cos(2 * a))
    m = legs(B, q, prof, rows, trunk=TRUNK[q], band=((3.32, 0), (3.33, .011), (3.470, -.018)) if q == 0 else ((3.34, .004), (3.470, -.012)) if q == 1 else ((3.44, 0),), ease=.05, drape=.5, free=.85, flute=fl)
    tucked(m, B, q); soften(m); B.lift(m, .012 if q < 2 else .022, only=BELOW); on = None
    if q < 2: m.hem(.016, .06, keep=lambda p: p[1] > 3); on = On(m, m.U)
    if q == 0:
        for sg in (1, -1):
            for u in (-.05, .05): strip(m, [on.trunk(y, pi / 2 - sg * (C15(3)[0] + u)) for y in (3.325, 3.22, 3.07, 2.94)], .012, tone=.78, h=.005)
        p, n, w = on.trunk(3.40, pi / 2 - .30); s_ = unit(V3(n[2], 0, -n[0])); u_ = V3(0, 1, 0)      # the bow of the belt
        for k in (1, -1): tube([p + n * .02, p + n * .05 + s_ * k * .10 + u_ * .035, p + n * .04 + s_ * k * .155, p + n * .035 + s_ * k * .10 - u_ * .030, p + n * .025], (.008, .022), 4, up=n, m=m, slot="bottom", reg="waist", w=w); L = [on.trunk(y, pi / 2 - .30 - k * a) for y, a in ((3.38, .02), (3.26, .06), (3.14, .09), (3.02, .10))]; ribbon(m, [a_ + b_ * .014 for a_, b_, _ in L], [b_ for _, b_, _ in L], .040, "bottom", reg="", h=.007, ws=[c_ for _, _, c_ in L], tone=1.05)
        split_waist(m)
    with_calf(m, 2.10, 1.62, .55); m.under = 1; return finish(m, B, q, "skirt", hide=["hips", "thighA", "thighB"], mats={"bottom": ["cotton", .84]}, uv=whole_uv, on=on)

@part("bottom:skirt")
def a_skirt(B, q):
    """A swinging knee-length skirt with a waistband: soft folds of different width that open towards the hem."""
    C = apart(folds_free(11, q)) if q < 3 else [(TAU * i / 10, 0) for i in range(10)]; ys = [[3.22, 3.07, 2.92, 2.74, 2.50, 2.24, 2.00, 1.80], [3.20, 3.07, 2.90, 2.5, 2.12, 1.80], [3.07, 2.5, 1.80], [3.07, 1.80]][q]
    U = body_of(B); w_ = follow(U, .032, (2.40, 1.80, .45)); m = skirt(B, q, ys, C, (.29, .07), .078 if q < 2 else .045, w=w_, base=hipline(U, lambda y: lerp(.050, .012, smooth(2.9, 3.3, y)) + (.012 if q > 1 else 0)), hem=lambda a: .02 * math.cos(2 * a), power=.85, mid=(.030, .050, .034, .034)); tucked(m, B, q, gap=(.040, .046, .044, .044), lo=2.30, slope=.5); fluent(m); B.lift(m, .014 if q < 2 else .024, only=THIGH); over_shirt(m, B, q)
    if q < 2: m.hem(.018, .06, keep=lambda p: p[1] > 3)
    if q == 0: waist_button(m, On(m, U), 0)
    lining(m, B, q, w_); return finish(m, B, q, "skirt", uv=cloth_uv, hide=["hips", "thighA"], mats={"bottom": ["cotton", .86]})

@part("bottom:longskirt")
def longskirt(B, q):
    """A long, full skirt to the ankle: gathered at the waist, many soft folds, a deep border in the second colour."""
    C = apart(folds_free(13, q, 9, .26)) if q < 2 else folds_free(9, 2, 9) if q == 2 else [(TAU * i / 10, 0) for i in range(10)]
    ys = [[3.22, 3.07, 2.92, 2.70, 2.40, 2.06, 1.72, 1.40, 1.08, .765, .76, .40], [3.20, 3.07, 2.90, 2.4, 1.9, 1.4, .76, .40], [3.07, 2.3, 1.4, .40], [3.07, 1.6, .40]][q]
    U = body_of(B); m = skirt(B, q, ys, C, (.32, .22), .080 if q < 2 else .05, band=((3.460, -.006), (3.335, .016)) if q == 1 else None, w=follow(U, .06, (2.30, 1.10, 1.0), swing=.45), base=hipline(U, lambda y: lerp(.050, .012, smooth(2.9, 3.3, y)) + (.010 if y < .762 else 0) + (.012 if q > 1 else 0)), power=.8, hem=lambda a: .02 * math.cos(2 * a)); tucked(m, B, q, gap=(.040, .046, .044, .044), lo=2.30, slope=.5); fluent(m); B.lift(m, .014 if q < 2 else .024, only=THIGH); over_shirt(m, B, q)
    m.paint(lambda c, a: ("bottom2", a[1], a[2]) if dn(c[1]) < .77 and q < 3 else a)
    if q < 2: m.hem(.018, .06, keep=lambda p: p[1] > 3)
    return finish(m, B, q, "skirt", uv=cloth_uv, hide=["hips", "thighA", "thighB", "shinA"], mats={"bottom": ["cotton", .88], "bottom2": ["cotton", .88]})

@part("bottom:pleated")
def pleated(B, q):
    """A pleated skirt: pressed knife pleats, stitched down flat over the hips and open below, a belt with a buckle at the side."""
    n = [22, 15, 14, 10][q]; d = TAU / n; C = [x for i in range(n) for x in ((i * d, 1), (i * d + d * .90, -1))] if q < 2 else [((i + n / 4 + .5) * d, 0) for i in range(n)]
    if q == 1: C = apart(C)
    ys = [[3.22, 3.07, 2.92, 2.72, 2.48, 2.20, 1.94], [3.20, 3.07, 2.90, 2.5, 1.94], [3.07, 2.6, 1.94], [3.07, 1.94]][q]
    U = body_of(B); w_ = follow(U, .032, (2.40, 1.90, .40)); m = skirt(B, q, ys, C, (.20, .06), .0, w_, base=hipline(U, lambda y: lerp(.050, .012, smooth(2.9, 3.3, y)) + (.012 if q > 1 else 0)), mid=(.050, .060, .034, .034), bslot="bottom2", btone=1.0); tucked(m, B, q, gap=(.040, .046, .044, .044), lo=2.30, slope=.5); fluent(m); cen = U.MID(3)
    if q < 2:
        for k, R in enumerate(m.trunk[::-1]):
            g = lerp(.008, .040, smooth(3.0, 2.1, m.ys[k])) * (k > m.nb)
            for i, v in enumerate(R): x = m.v[v] - cen; x[1] = 0; m.v[v] = m.v[v] + unit(x) * g * C[i][1]
    B.lift(m, .010 if q < 2 else .024, only=THIGH); over_shirt(m, B, q); N = len(C); cut_ = [(k * N + i) for k in range(m.nb + 1, len(m.ys) - 1) for i in range(1, N, 2)] if q < 2 else []; m.a = [(a[0], a[1] * (.72 if i % N % 2 else 1.06), a[2]) if q > 1 else a for i, a in enumerate(m.a)]
    if q < 2: m.hem(.012, .05, keep=lambda p: p[1] > 3)
    twin = {}      # pressed edges: the back of a pleat has its own points, so the light breaks at the edge
    for f in cut_:
        t = list(m.f[f])
        for j in (1, 2): t[j] = twin.setdefault(t[j], None) or twin.__setitem__(t[j], m.vert(m.v[t[j]].copy(), m.w[t[j]].copy())) or twin[t[j]]
        m.f[f] = tuple(t); a = m.a[f]; m.a[f] = (a[0], a[1] * .74, a[2])
    if q == 0:
        on = On(m, U)
        for y in (3.362, 3.416): L = [on.trunk(y, a) for a in (pi / 2 - .95, pi / 2 - .80)]; strip(m, L, .012, "metal", 1.0, "waist", .010)
        for a in (.95, .80): L = [on.trunk(y, pi / 2 - a) for y in (3.356, 3.422)]; strip(m, L, .012, "metal", 1.0, "waist", .010)
    lining(m, B, q, w_); return finish(m, B, q, None, hide=["hips", "thighA"], mats={"bottom": ["wool", .86], "bottom2": ["leather", .6]})

@part("bottom:overalls")
def overalls(B, q):
    """Dungarees over the shirt: a wide leg with turned-up hems, a bib with a pocket, crossed straps with metal buckles, buttons at the side."""
    prof = [(2.9, .348, .50, .012, .045, 1), (2.6, .344, .425, .016, .022, 1), (2.2, .330, .372, .016, .008, 1), (1.64, .312, .338, .012, .01, 1), (1.0, .298, .318, .010, -.005, 1), (.5, .288, .304, .008, -.005, 1), (.2, .284, .300, .008, 0, 1)]
    if q: prof = [(2.9, .376, .50, .056, .045, 1), (2.6, .376, .452, .054, .030, 1), (2.2, .362, .405, .046, .016, 1), (1.64, .338, .356, .032, .012, 1), (1.0, .314, .330, .020, -.002, 1), (.5, .298, .310, .012, -.005, 1), (.2, .292, .304, .010, 0, 1)]
    rows = [[(2.48,), (2.26, .004), (2.04,), (1.86, .012, .05, 1.6), (1.70, -.006, .06, 1.6), (1.54, .014, .05, 1.6), (1.36, -.002, .02), (1.02,), (.74, .010, .03, 1.2), (.60, -.006, .04, 1.2), (.475, .000), (.470, .022), (.31, .026)],
            [(2.42,), (2.12,), (1.84, .006), (1.58,), (1.0,), (.475, .010), (.31, .026)], [(2.40,), (2.05,), (1.62,), (.9,), (.30, .02)], [(1.95,), (.30, .02)]][q]
    edge = table([(0, 4.27), (.45, 4.275), (.72, 4.24), (.92, 4.00), (1.20, 3.68), (1.55, 3.52), (1.90, 3.60), (2.25, 3.88), (2.55, 4.05), (3.1416, 4.07)]); spread = lambda d, v: lerp(d, (d * .72 / .785 if d < .785 else .72 + (d - .785) * (pi - .72) / (pi - .785)), v)
    ov = bib(B, q, lambda d: float(edge(d)[0]), 3.15, spread, [[.14, .30, .48, .66, .84, 1.0], [.33, .66, 1.0], [.45, 1.0], [1.0]][q])
    m = legs(B, q, prof, rows, trunk=[(2.78, 2.96, 3.15), (2.76, 2.96, 3.15), (2.76, 3.02), (2.76, 3.06)][q], band=(), wide=over(B, q), off=lambda y: 0, ease=lambda y: lerp(.052, .04, smooth(2.6, 2.0, y)), drape=.5, crotch=(2.56, 2.52, 2.52, 2.52)[q], upper=ov); enclose(m, B, q); soften(m, 2.05, 3.25, 2); enclose(m, B, q); along(m, B, q); room(m, B, q)
    on_shoe(m, .085, y0=.32, y1=.80); B.lift(m, .012 if q < 2 else .022); on = None
    m.paint(lambda c, a: (a[0], 1.20, a[2]) if c[1] < .50 and a[2][:3] == "leg" and q < 2 else a)
    if q == 0: m.hem(.018, .05)
    if q < 2: on = On(m, m.U)
    E = straps(m, B, q, (.60, 4.22), (.42, 4.03), w=.120)
    if q < 2:
        for (p, n), _, t, _ in E: buckle(m, B, p, n, t) if q == 0 else stud(m, p + n * .02, n, .045, B.weights(p, SKIN), "gold", "", 6)
        patch(m, grid(lambda u, y: on.trunk(y - (.035 * (1 - abs(u) / .42) if y < 3.8 else 0), pi / 2 + u), np.linspace(-.42, .42, 5 if q == 0 else 3), (4.10, 3.93, 3.74) if q == 0 else (4.10, 3.72)), .012 if q == 0 else .026, tone=1.06)      # pocket on the bib
        if q == 0:
            seat_pockets(m, on, q, C15(1, 2, 3), (3.20, 3.10, 3.00, 2.88))
            front_pockets(m, on, ((3.40, .66), (3.26, .72), (3.14, .88), (3.07, 1.10), (3.05, 1.34)), .030, 1.12, .009); seam(m, on, rows, .034, 1.09, .006, ends=(0, -4)); strip(m, [on.trunk(y, pi / 2) for y in (3.36, 3.2, 3.05, 2.92)], .016, tone=.82, h=.005); strip(m, [on.trunk(3.42, pi / 2 + a) for a in np.linspace(0, TAU, 25)], .050, tone=1.10, h=.014)
            for sg in (1, -1):
                for y in (3.30, 3.42): p, n, w = on.trunk(y, pi / 2 - sg * 1.42); stud(m, p, n, .028, w, "gold", "")
    under_jackets(m); return finish(m, B, q, "jeans", mats={"bottom": ["denim", .88]}, covers=["leg", "under"], on=on, inner=True)

@part("bottom:pinafore")
def pinafore(B, q):
    """A corduroy pinafore dress over the top: a rounded bib, broad straps with big buttons, a seam at the waist and a skirt that swings out from there."""
    C = apart(folds_free(11, q, 6, .22)) if q < 2 else [(TAU * (i + .5) / 12, 0) for i in range(12)] if q == 2 else [(TAU * (i + .5) / 8, 0) for i in range(8)]; U, O = body_of(B), over(B, q); Y0 = 3.44
    ys = [[Y0, 3.25, 3.05, 2.85, 2.60, 2.34, 2.08, 1.86], [Y0, 3.10, 2.80, 2.3, 1.86], [Y0, 3.12, 2.84, 1.86], [Y0, 3.10, 2.80, 1.86]][q]
    w_ = follow(U, .032, (2.40, 1.86, .45), (2.96, 2.50)); m = skirt(B, q, ys, C, (.25, .07), .068 if q < 2 else 0, w=w_, base=lambda y, a: max(O(max(y, 2.90), a) + (0, .004, .004, .004)[q] * smooth(3.42, 3.2, y), U.fall(min(y, 3.4), a) + lerp(.03, .055, smooth(2.6, 2.2, y))) if y < 3.4 else O(y, a), zone=lambda y: "", start=3.10, mid=(.045, .060, .034, .034), band=())
    edge = table([(0, 4.20), (.35, 4.21), (.58, 4.17), (.78, 4.03), (1.02, 3.78), (1.30, 3.60), (1.6, 3.56), (1.90, 3.64), (2.25, 3.94), (2.55, 4.16), (3.1416, 4.18)]); spread = lambda d, v: lerp(d, (d * .60 / .785 if d < .785 else .60 + (d - .785) * (pi - .60) / (pi - .785)), v)
    R = [m.trunk[-1]] + bib(B, q, lambda d: float(edge(d)[0]), Y0, spread, [[.10, .30, .54, .77, 1.0], [.12, .56, 1.0], [.5, 1.0], [1.0]][q], [a for a, _ in C])(m, len(C))
    for a, b in zip(R, R[1:]): m.bridge(b, a, slot="bottom")
    enclose(m, B, q); along(m, B, q); room(m, B, q)
    B.lift(m, .018 if q < 2 else .026); on = None
    if q < 2:      # the waistband between two seams: a bright band, and the skirt is gathered below it
        nr = m.normals()
        for i in R[0]: m.v[i] = m.v[i] - nr[i] * .010
        for i in R[1]: m.v[i] = m.v[i] + nr[i] * .006
        band_ = {f for f in range(len(m.f)) if sum(i in set(R[0]) for i in m.f[f]) == 2 and sum(i in set(R[1]) for i in m.f[f]) == 2}; m.a = [(a[0], 1.16, *a[2:]) if i in band_ else a for i, a in enumerate(m.a)]
    if q < 2: m.hem(.018, .06, keep=lambda p: q == 1 and p[1] > 3); on = On(m, U)
    E = straps(m, B, q, (.44, 4.15), (.40, 4.13), w=.150, x=.300, cross=False)
    if q < 2:
        for (p, n), _, t, _ in E: button(m, p + n * .014 + t * .02, n, .050, B.weights(p, SKIN), "button", "") if q == 0 else stud(m, p + n * .018 + t * .02, n, .050, B.weights(p, SKIN), "button", "", 6)
        for sg in (1, -1): patch(m, grid(lambda u, y: on.trunk(y - (.05 if y < 2.9 and u == .72 else 0), pi / 2 - sg * u), (.46, .72, .98), (3.10, 2.98, 2.80)) if q == 0 else grid(lambda u, y: on.trunk(y, pi / 2 - sg * u), (.46, .98), (3.10, 2.80)), .014 if q == 0 else .034, tone=1.07)
    lining(m, B, q, w_); under_jackets(m); return finish(m, B, q, "skirt", hide=["hips", "thighA"], mats={"bottom": ["corduroy", .92]}, uv=plain_uv, on=on)

# ---------- looking and checking (not part of the app) ----------
WHO = {"woman": (dict(fem=1), "#E9B48C", "heart"), "man": (dict(masc=1), "#7A4A30", "square"), "child": (dict(kid=1, masc=.1), "#F0C4A0", "round"), "heavy": (dict(masc=1, heavy=1), "#E6B090", "jowl"), "old": (dict(fem=1, elder=1, heavy=.3), "#EFCDB2", "soft"), "slim": (dict(fem=1, slim=.8), "#C98A62", "diamond"), "big": (dict(fem=1, heavy=1), "#C98A62", "round")}
COLS = dict(jeans="#3F5F8F", trousers="#4A4458", chinos="#B89468", shorts="#5D7A4A", cargo="#6B6A4A", leggings="#34343E", joggers="#7E8CA0", wide="#2F5D62", skirt="#E0457F", longskirt="#5B3A52", pleated="#34406B", culottes="#A8703C", overalls="#4A6FA5", pinafore="#B4472A")
PAL = dict(jacket="#A9552F", jacket2="#7C3D22", acc="#E8B437", sole="#EFE8DA", metal="#C9CDD6", white="#FBF8F1", dark="#3A3340", leather="#8C5A34", steel="#AEB6C2", gold="#E8B437", black="#26232B", button="#EFE9DC", top="#E8E2D4", top2="#C9C2B0", hair="#5A3520", shoes="#F1EDE4", shoes2="#D9D3C6", eye="#F4F0EA")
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
    """A sheet of pictures like in the app (with the folds of sheets.py): one row per part (skirt, or with other clothes: overalls+top:hoodie+jacket:cardigan); people, directions and poses side by side."""
    import bpy, sheets; from mathutils import Matrix
    near = opt.get("near", "legs"); W_, H_ = {"legs": (300, 440), "body": (260, 560), "hips": (380, 380), "torso": (380, 460)}[near]; k_ = float(opt.get("size", 1)); W_, H_ = int(W_ * k_), int(H_ * k_); who = opt.get("who", "woman").split(","); turns = [float(x) for x in opt.get("turn", "30").split(",")]; poses = opt.get("pose", "idle").split(","); qs = [int(x) for x in opt.get("q", "0").split(",")]; extra = [x for x in opt.get("with", "top:shirt+shoes:sneakers").split("+") if x and x != "none"]
    lin = lambda h: np.array([(lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)]); made = {}
    for x in ("clothes_shoes", "clothes_tops", "clothes_outer"):      # whatever the others have finished
        try: __import__(x)
        except Exception as e: print(x, e)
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
    rows = [(w, q) for w in want for q in qs]; sheet_ = np.ones((H_ * len(rows), W_ * len(who) * len(turns) * len(poses), 4), "f4"); tmp = os.path.join(OUT, "_b.png"); os.makedirs(OUT, exist_ok=True)
    for ri, (n0, q) in enumerate(rows):
        own = n0.split("+")[1:]; n0 = full(n0.split("+")[0]); extra_ = own + [x for x in extra if x.split(":")[0] not in [o.split(":")[0] for o in own]]; ci = 0; print(n0, *own, q, count(get(n0, q)[0]), flush=True)
        for w in who:
            mix, skin, face = WHO[w]; hide = set(); ps = [n0] + extra_; cover = {}
            for n in ps: mt = get(n, q)[1].get("meta", {}); hide |= set(mt.get("hide", ())); cover[n.split(":")[0]] = mt.get("covers") or []
            SUIT = ("collar", "chest", "belly", "hips", "uparmA", "uparmB", "forearmA", "thighA")
            for spec in poses:
                obs = []; b = B.as_mesh([z for z in ZONES if z not in hide]); zn = [z for z in B.zone if z not in hide]; cols = {**PAL, "skin": skin, "bottom": COLS.get(n0.split(":")[1], "#46597A")}; cols["bottom2"] = "#" + "".join(f"{int(int(cols['bottom'][i:i + 2], 16) * .78):02x}" for i in (1, 3, 5)); cols["top"] = opt.get("top", "#E8E2D4")
                b.a = [("bottom" if z in ("hips", "thighA") else "top", 1, r[2]) if z in SUIT else ("black" if B.slot[f[0]] == "eye" else "skin", 1.0, r[2]) for f, z, r in zip(b.f, zn, b.a)]; obs.append(draw(posed(B, b.v, b.w, mix, spec, face), b, cols, {}))
                for n in ps:
                    m, kw = get(n, q); skip = set(cover.get("top", []) + cover.get("jacket", []) if n[:6] == "bottom" else cover.get("jacket", []) if n[:4] == "top:" else cover.get("bottom", []) if n[:5] == "shoes" else []); fs = [i for i, a in enumerate(m.a) if a[2] not in skip and not (a[2][:3] in ("leg", "arm") and a[2][:3] in skip)]; mm = Mesh(); mm.v, mm.w, mm.f, mm.a = m.v, m.w, [m.f[i] for i in fs], [m.a[i] for i in fs]; obs.append(draw(posed(B, m.v, m.w, mix, spec, face), mm, cols, kw.get("meta", {}).get("mats", {}), kw.get("uv"), kw.get("sheet")))
                hd = posed(B, [B.SC], [W(head=1)], mix, spec)[0]; hp = posed(B, [J["hips"]], [W(hips=1)], mix, spec)[0]; tgt, dist, wide = {"legs": (V3(0, hp[1] * .58, hp[2] * .5), 12.0, max(2.4, hp[1] * 1.25)), "body": (V3(0, hd[1] * .52, 0), 16.0, hd[1] * 1.16), "torso": (V3(0, hd[1] * .68, 0), 10.0, 3.3), "hips": (V3(0, hp[1], 0), 9.0, 1.9)}[near]; wide *= float(opt.get("zoom", 1)); cam.angle = 2 * math.atan(max(1, W_ / H_) * wide / 2 / dist)
                for tr in turns:
                    r, el = rad(tr), rad(float(opt.get("up", 7))); d = V3(math.sin(r) * math.cos(el), math.sin(el), math.cos(r) * math.cos(el)); e = tgt + d * dist; x = unit(np.cross(V3(0, 1, 0), d)); y = np.cross(d, x); Bx = lambda v: (v[0], -v[2], v[1]); co.matrix_world = Matrix([[Bx(x)[i], Bx(y)[i], Bx(d)[i], Bx(e)[i]] for i in range(3)] + [[0, 0, 0, 1]]); so.rotation_euler = (rad(50), 0, rad(38) + r)
                    sc.render.filepath = tmp; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(tmp); a = np.empty(W_ * H_ * 4, "f4"); im.pixels.foreach_get(a); bpy.data.images.remove(im); y0 = H_ * (len(rows) - 1 - ri); a = a.reshape(H_, W_, 4); a[:, 0] = a[0] = 1; sheet_[y0:y0 + H_, ci * W_:(ci + 1) * W_] = a; ci += 1
                for o in obs: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    os.remove(tmp); sheet_[..., 3] = 1; im = bpy.data.images.new("o", sheet_.shape[1], sheet_.shape[0]); im.pixels.foreach_set(sheet_.ravel()); im.file_format = "JPEG"; im.filepath_raw = os.path.join(OUT, f"view-bo-{name}.jpg"); im.save(quality=92) if bpy.app.version >= (4, 0, 0) else im.save(); print("picture view-bo-" + name, sheet_.shape)
def check(B, want, opt):
    """Counts points that come through: skin that should stay inside the bottom; tops through dungarees and pinafore; bottoms through the hem of the shirt.
    A ray from the middle of the leg (or of the trunk) to the point must not cross the cloth."""
    if "," in opt.get("reach", ""):
        for x in opt["reach"].split(","): print("reach", x); check(B, want, {**opt, "reach": x})
        return
    globals()["REACH"] = float(opt.get("reach", 1))
    who = opt.get("who", "woman,man,child,heavy,old,big").split(","); poses = opt.get("pose", ",".join(["idle", "sit"] + [f"{n}@{i / 10}" for n in ("walk", "run", "jog") for i in range(10)])).split(","); qs = [int(x) for x in opt.get("q", "0").split(",")]; U = body_of(B)
    for n in want:
        for q in qs:
            m, kw = PARTS[full(n)](B, q); hide = kw["meta"]["hide"]; T = [f for f, _ in m.tris()]; bibs = "overalls" in n or "pinafore" in n
            sk = B.as_mesh([z for z in ZONES if z not in hide and z[:5] in ("thigh", "shinA", "shinB")]); use = sorted({i for f in sk.f for i in f}); P0, W0 = [B.V[i] for i in use], [B.W[i] for i in use]; S0 = shirt_of(B, q)[0]; body_ = [(f, a) for f, a in zip(S0.f, S0.a) if a[2][:3] != "arm"]; no_arm = {i for f, _ in body_ for i in f}
            if bibs: ok = [i for i, p in enumerate(S0.v) if 3.0 < dn(p[1]) < 4.5 and i in no_arm]
            cov = [f for f, a in m.tris() if a[2] != "waist"]; sets = [("skin", P0, W0, [U.axis(max(.35, min(2.7, dn(p[1])))) * V3(1 if p[0] > 0 else -1, 0, 1) + V3(0, p[1], 0) for p in P0], T)] + ([("shirt", [S0.v[i] for i in ok], [S0.w[i] for i in ok], [V3(0, S0.v[i][1], .03) for i in ok], T)] if bibs else [])
            if not bibs: used = sorted({i for f in cov for i in f if dn(m.v[i][1]) > 2.99}); sets.append(("bottom through the shirt", [m.v[i] for i in used], [m.w[i] for i in used], [V3(0, m.v[i][1], .03) for i in used], None))
            for nm, P, Wt, C, F_ in sets:
                if not P: continue
                M = S0 if F_ is None else m; Ft = [list(t_) for f, _ in body_ for t_ in ([f] if len(f) == 3 else [(f[0], f[1], f[2]), (f[0], f[2], f[3])])] if F_ is None else [list(f) for f in F_]; res = {}; base_ = None
                def through(mix, spec):
                    V = posed(B, M.v, M.w, mix, spec); t = BVHTree.FromPolygons([Vector(p) for p in V], Ft); Q, c = posed(B, P, Wt, mix, spec), posed(B, C, Wt, mix, spec); out = {}
                    for i, (p, o) in enumerate(zip(Q, c)):
                        L = float(np.linalg.norm(p - o))
                        if L < .02: continue
                        h = t.ray_cast(Vector(o), Vector((p - o) / L), L - .003)
                        if h[0] is not None: out[i] = (L - h[3], p)
                    return out
                first = through({}, "")      # points outside the cloth from the start (below a hem) do not count
                for w in who:
                    for spec in poses:
                        r = {i: x for i, x in through(WHO[w][0], spec).items() if i not in first or nm[:6] == "bottom"}
                        if r: k = max(r, key=lambda i: r[i][0]); res[w + " " + spec] = (len(r), round(r[k][0], 3), [round(float(x), 2) for x in P[k]])
                worst = sorted(res.items(), key=lambda x: -x[1][1])[:5]; print(f"{full(n)} level {q}: {count(m)} triangles; {nm}: {len(P)} points ({len(first)} outside from the start), {len(res)} of {len(who) * len(poses)} moments with faults", worst, flush=True)
def gaps(B, want, q=0):
    """How far a bottom lies inside (+) or outside (-) the example shirt, by height and direction, for the plain body, a woman, and standing."""
    for n in want:
        m, kw = PARTS[full(n)](B, q); s = shirt_of(B, q)[0]
        for mix, spec in (({}, ""), (dict(fem=1), ""), (dict(fem=1), "idle"), (dict(masc=1), "idle"), (dict(fem=1), "walk@.1")):
            V, S = posed(B, m.v, m.w, mix, spec), posed(B, s.v, s.w, mix, spec); a, b = [BVHTree.FromPolygons([Vector(p) for p in X], [list(f) for f, _ in M.tris()]) for X, M in ((V, m), (S, s))]; hp = V3(0, 0, .03); print(full(n), mix, spec)
            for y in (3.07, 3.0, 2.95, 2.9, 2.8):
                r = []
                for k in range(12): d = V3(math.cos(TAU * k / 12), 0, math.sin(TAU * k / 12)); o = V3(0, up(y) + (posed(B, [J["hips"]], [W(hips=1)], mix, spec)[0][1] - J["hips"][1]), posed(B, [J["hips"]], [W(hips=1)], mix, spec)[0][2]); h, g = a.ray_cast(Vector(o + d * 1.5), Vector(-d), 1.5), b.ray_cast(Vector(o + d * 1.5), Vector(-d), 1.5); r.append(f"{h[3] - g[3]:+.3f}" if h[0] is not None and g[0] is not None else "  -   ")
                print("  ", y, *r, flush=True)
def profile(B, want, opt):
    """Outlines by height: how far cloth stands from the middle to the left (0), in front (90), slanting behind (-45) and behind (-90); with the body and the example shirt for comparison."""
    qs = [int(x) for x in opt.get("q", "0").split(",")]; U = body_of(B); Y = [3.46, 3.40, 3.34, 3.28, 3.22, 3.15, 3.07, 3.00, 2.92, 2.85, 2.78, 2.70, 2.60, 2.50, 2.35, 2.2, 2.0, 1.8]; D = [float(x) for x in opt.get("dir", "0,90,-45,-90").split(",")]
    for w in opt.get("who", "plain").split(","):
        mix = {} if w == "plain" else WHO[w][0]
        def line(nm, V, F_):
            t = BVHTree.FromPolygons([Vector(p) for p in V], [list(f) for f in F_])
            for a in D:
                d = V3(math.cos(rad(a)), 0, math.sin(rad(a))); r = []
                for y in Y: o = U.MID(3) * V3(0, 0, 1) + V3(0, up(y), 0) + (V3(.36, 0, 0) if abs(d[0]) < .1 else 0); h = t.ray_cast(Vector(o + d * 1.5), Vector(-d), 1.5); r.append(f"{1.5 - h[3]:.3f}" if h[0] is not None else "  -  ")
                print(f"{w} {nm:22} {a:4.0f} ", *r, flush=True)
        print(" " * 26, *[f"{y:.2f} " for y in Y]); line("body", B.shaped(B.V, B.W, mix), [f for f in B.F]); q0 = qs[0]; sh = shirt_of(B, q0)[0]; line("shirt", B.shaped(sh.v, sh.w, mix), [f for f, _ in sh.tris()])
        for n in want:
            for q in qs: m, _ = PARTS[full(n)](B, q); line(full(n) + f" {q}", B.shaped(m.v, m.w, mix), [f for f, a in m.tris() if a[2][:3] != "arm" or "over" not in n])
def hems(B, opt):
    """How far every top that is worn below a bib stands from the middle, by level, height and direction."""
    U = body_of(B)
    for q in [int(x) for x in opt.get("q", "0,1,2,3").split(",")]:
        real_tops(B, q); TT = _TOPS[(id(B), q)]
        print(q, "lowest", *[f"{n}:{dn(min(v[1] for v in _TOPS['file']['top:' + n](B, q)[0].v)):.2f}" for n in BIB_TOPS], flush=True)
        for y in (2.98, 3.03, 3.10, 3.25, 3.45, 3.70) if opt.get("all") else ():
            for a in (0, 45, 90, -45, -90):
                d = V3(math.cos(rad(a)), 0, math.sin(rad(a))); o = U.MID(y) + d * 1.2; r = []
                for t in TT: h = t.ray_cast(Vector(o), Vector(-d), 1.2); r.append(1.2 - h[3] if h[0] is not None else 0)
                print(q, y, f"{a:4d} body {U.trunk(y, a * math.pi / 180, .9):.3f} |", *[f"{x:.3f}" if x else "  -  " for x in r], flush=True)
def under(B, want, opt):
    """Do the real tops come through a bib? Every corner of every top is looked at from outside, in every pose."""
    who = opt.get("who", "woman,heavy,child").split(","); poses = opt.get("pose", "idle,walk@.1,walk@.35,walk@.6,run@.1,run@.5,sit").split(",")
    for n in want:
        for q in [int(x) for x in opt.get("q", "0,1").split(",")]:
            m, _ = PARTS[full(n)](B, q); F_ = [list(f) for f, _ in m.tris()]; real_tops(B, q); X = {t: _TOPS["file"]["top:" + t](B, q)[0] for t in (opt["tops"].split(",") if "tops" in opt else BIB_TOPS)}; bad = {}; MV = np.array(m.v)
            for w in who:
                for spec in poses:
                    V = posed(B, m.v, m.w, WHO[w][0], spec); t = BVHTree.FromPolygons([Vector(p) for p in V], F_)
                    for tn, x in X.items():
                        ids = sorted({i for f, a in zip(x.f, x.a) if a[2] != "collar" and not sleeve(x, f) for i in f if dn(x.v[i][1]) < 4.7}); P, Wt = [x.v[i] for i in ids], [x.w[i] for i in ids]; Q, C = posed(B, P, Wt, WHO[w][0], spec), posed(B, [V3(p[0] * .4, p[1], .03) for p in P], Wt, WHO[w][0], spec)
                        for p, wt_, a, c in zip(P, Wt, Q, C):
                            L = np.linalg.norm(a - c); d = (a - c) / max(L, 1e-6); h = t.ray_cast(Vector(c), Vector(d), L)
                            if h[0] is not None and L - h[3] > bad.get((tn, spec.split("@")[0]), (0,))[0]: k = int(np.argmin(np.linalg.norm(MV - p, axis=1))); say = lambda ww: " ".join(f"{BONES[b]}{ww[b]:.2f}" for b in np.argsort(-ww)[:4] if ww[b] > .02); bad[(tn, spec.split("@")[0])] = (round(float(L - h[3]), 3), w + " " + spec, [round(float(z), 2) for z in (p[0], dn(p[1]), p[2])], say(wt_), "bottom:", [round(float(z), 2) for z in (MV[k][0], dn(MV[k][1]), MV[k][2])], say(m.w[k]))
            print(n, q, *[f"\n   {a[0]} {a[1]} {b}" for a, b in sorted(bad.items(), key=lambda z: -z[1][0]) if b[0] > .004][:int(opt.get("most", 14))], flush=True)
def jackets(B, opt):
    """Lowest points and radii of the jackets that hide a bib (those that cover "arm")."""
    import clothes_outer; U = body_of(B)
    for q in [int(x) for x in opt.get("q", "0,1").split(",")]:
        for n in sorted(k for k in PARTS if k[:7] == "jacket:"):
            m, kw = PARTS[n](B, q); cv = kw.get("meta", {}).get("covers") or []
            if "arm" not in cv and "armL" not in cv: continue
            k = [i for i, a in enumerate(m.a) if a[2][:3] != "arm"]; F_ = [list(m.f[i]) for i in k]; V = [m.v[i] for i in {i for f in F_ for i in f}]; t = BVHTree.FromPolygons([Vector(p) for p in m.v], F_); low = lambda a: min((dn(p[1]) for p in V if abs((math.atan2(p[2], p[0]) - rad(a) + pi) % TAU - pi) < .30), default=9); rr = []
            for y in (2.90, 2.96, 3.02):
                for a in (0, 90, -90): d = V3(math.cos(rad(a)), 0, math.sin(rad(a))); h = t.ray_cast(Vector(U.MID(y)), Vector(d), 1.5); rr.append(f"{h[3]:.3f}" if h[0] is not None else "  -  ")
            print(q, f"{n:20}", "lowest side/front/back", *[f"{low(a):.2f}" for a in (0, 70, -90)], "| radius at 2.90 2.96 3.02 (side front back)", *rr, flush=True)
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
    if a[0] == "gaps": me.gaps(B, names(rest[0]))
    if a[0] == "measure": me.measure(B)
    if a[0] == "hems": me.hems(B, opt)
    if a[0] == "jackets": me.jackets(B, opt)
    if a[0] == "under": me.under(B, names(rest[0]), opt)
    if a[0] == "profile": me.profile(B, names(rest[0]), opt)
    print("time", round(time.time() - t0, 1))
