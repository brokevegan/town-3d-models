# All shoes (ids: PARTS2.shoes in js/cast2/parts.js).
#   python design/blender/any.py --online design/blender/people/build.py clothes_shoes
#   python design/blender/any.py --online design/blender/people/headgear_all.py look NAME shoes:boots,shoes:heels near=feet who=woman,man turn=40,90,200 (pictures without the app)
# How a shoe is made here (class Shoe, always the left one; .both() makes the pair):
#   th  direction round the sole: 0 heel, pi/2 outer side, pi toe.   v  0 edge of the sole … 1 throat (the line round the ankle) … 2 top of the shaft
#   s.P(th, v), s.on(th, v) -> point, normal: everything that lies on the shoe (laces, straps, seams, studs) is placed with these two.
#   s.boxy  height of the toe box, s.full .30 … .46  how far the instep stays high towards the toe (a boot is full, a court shoe flat)
#   s.shell(rows)  the upper;  s.plate(rings) the sole;  s.heel(…) a heel block;  s.band(…) a strap;  bare(…) the piece of foot an open shoe shows
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from clothes import *
from headgear_all import slim, count, BUDGET, leaf, orient, FAR, cover, skin_points
import clothes_bottoms      # the real trousers: shafts are made to fit under them (trouser_legs)
from math import pi
TAU = 2 * pi
TOE = {"round": [(0, 0), (.015, .052), (.05, .092), (.13, .122), (.28, .120), (.44, .130), (.60, .160), (.73, .170), (.84, .159), (.92, .132), (.96, .098), (.985, .059), (.996, .029), (1, 0)],
       "almond": [(0, 0), (.015, .050), (.05, .087), (.13, .114), (.28, .108), (.44, .116), (.60, .147), (.73, .154), (.84, .138), (.92, .110), (.965, .077), (.99, .040), (1, 0)],
       "slim": [(0, 0), (.015, .044), (.05, .073), (.13, .092), (.28, .080), (.44, .094), (.60, .134), (.73, .142), (.84, .124), (.92, .092), (.965, .062), (.99, .031), (1, 0)],
       "foot": [(0, 0), (.015, .050), (.05, .086), (.13, .112), (.28, .106), (.44, .120), (.60, .160), (.73, .170), (.84, .160), (.92, .130), (.975, .074), (1, 0)]}
def shaft_w(p): return foot_w(p) if p[1] < .28 else wmix(foot_w(p), leg_w(p[1]), smooth(.28, .62, p[1]))
class Shoe:
    def __init__(s, B, q, shape="round", z=(-.285, .650), wide=1.0, heel=0.0, toe=.030, base=.085, n=None):
        s.B, s.q, s.t, s.z0, s.z1, s.k, s.h, s.toe, s.y0, s.m = B, q, table(TOE[shape]), z[0], z[1], wide, heel, toe, base, Mesh(); s.n = [12, 10][FAR[0] - 1] if FAR[0] else n or [28, 16][q]; s.x = Mesh(); s.T = [TAU * i / s.n + .26 * math.sin(TAU * i / s.n) for i in range(s.n)] if FAR[0] else s.spread(s.n); s.caps = []; s.ix = {t: i for i, t in enumerate(s.T)}; s.top = s.shaft = None; s.boxy, s.full, s.wr, s.even = .10, .30, None, False; s._l = {}
    def spread(s, n):
        """n (even) directions round the sole, close together where its outline bends (toe, heel), further apart along the straight sides."""
        t = np.linspace(0, pi, 361); P = np.array([s.raw(a)[1:] for a in t]); d = np.diff(P, axis=0); l = np.linalg.norm(d, axis=1); g = np.unwrap(np.arctan2(d[:, 1], d[:, 0])); c = np.concatenate([[0], np.cumsum(.34 * l / l.sum() + .66 * np.abs(np.diff(g, prepend=g[0])) / np.abs(np.diff(g)).sum())]); h = [float(np.interp(c[-1] * i / (n // 2), c, t)) for i in range(n // 2 + 1)]
        return h + [TAU - a for a in h[-2:0:-1]]
    def cap(s, c, v0, a1, lo=0.0, hold=False):
        """A toe cap (c = pi) or a heel patch (c = 0) with a round edge: the row v0 of the shell comes down to `lo` in an arc that ends a1 to both sides. -> is a face (th, v) inside it?"""
        a1 = min((near_(t, c) for t in s.T), key=lambda a: abs(a - a1)) if not FAR[0] else a1; s.caps.append((c, v0, a1, lo, hold)); return lambda t, v: near_(t, c) < a1 and v < v0
    def arc(s, k, a): c, v0, a1, lo, hold = s.caps[k]; return lo + .010 + (v0 - lo - .010) * math.sqrt(max(0, 1 - (a / a1) ** 2)) if a < a1 else lo + .010 + (0 if hold else (v0 - lo - .010) * smooth(a1, a1 + .7, a))
    def warp(s, t, v):
        for k, (c, v0, a1, lo, hold) in enumerate(s.caps):
            if lo < v < 1: e = s.arc(k, near_(t, c)); v = lerp(lo, e, (v - lo) / (v0 - lo)) if v <= v0 else lerp(e, 1, (v - v0) / (1 - v0))
        return v
    def lift(s, z): return s.h * smooth(.30, -.14, z) + s.toe * smooth(.20, .76, z)
    def at(s, x, y, z): return shoe_at(x, y + s.lift(z), z)
    def raw(s, th):
        c = math.cos(th); u = .5 - .5 * c; u = min(1, max(0, lerp(u, smooth(0, 1, u), -.25))); return u, (1 if math.sin(th) >= 0 else -1) * s.k * float(s.t(u)[0]), lerp(s.z0, s.z1, u)
    def edge(s, th, out=0.0):
        """Edge of the sole in direction th, `out` further out: (u, x, z)."""
        u, x, z = s.raw(th)
        if out: a, b = s.raw(th - .07), s.raw(th + .07); t = np.array([b[1] - a[1], b[2] - a[2]]); t /= np.linalg.norm(t); x, z = x + t[1] * out, z - t[0] * out
        return u, x, z
    def foot(s, th, v):
        u, x, z = s.edge(th, -.010); tx, ty, tz = s.top(u); sg = 1 if math.sin(th) >= 0 else -1; b, t = V3(x, s.y0, z), V3(sg * tx, ty, tz); w = smooth(.62, 1, u); dy = ty - s.y0; o = V3(x, 0, 0) / max(abs(x), 1e-6) * smooth(0, .05, abs(x))
        c1 = b + o * .012 + V3(0, max(lerp(.36 * dy, s.boxy, w), .012), -.006 * (u < .05)); c2 = t + (b - t) * V3(.30, 0, lerp(.30, s.full, w)) + o * .010 - V3(0, .32 * dy * (1 - w) + (.055 * w if s.shaft else 0), 0); k = 1 - v; return s.at(*(k ** 3 * b + 3 * k * k * v * c1 + 3 * k * v * v * c2 + v ** 3 * t))
    def leg(s, k, th):
        """Point of shaft ring k."""
        if s.even: e = math.floor(th / TAU); th = lerp(th, e * TAU + float(np.interp(th - e * TAU, s.T + [TAU], np.linspace(0, TAU, s.n + 1))), [.35, .8, 1][min(k, 2)])      # (the sole needs its points at toe and heel, a round shaft all round)
        if k not in s._l: y, off = s.shaft[k]; s._l[k] = np.array(s.B.leg(y, off, 32))
        L = s._l[k]; a = (th / TAU - .25) % 1 * 32; i = int(a) % 32; return lerp(L[i], L[(i + 1) % 32], a - int(a))
    def P(s, th, v):
        if v <= 1 or not s.shaft: p = s.foot(th, min(v, 1))
        else:
            n = len(s.shaft); x = min(v - 1, 1) * n; i = min(int(x), n - 1); f = x - i; g = lambda k: s.foot(th, 1 + k * .25) if k <= 0 else s.leg(min(k, n) - 1, th); a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); p = .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)
        if s.wr: r = s.wr(th, v); p = p + (unit((p - s.mid(p)) * V3(1, .3, 1)) * r if r else 0)
        return p
    def mid(s, p): return s.at(0, .10, max(-.15, min(.45, p[2]))) if p[1] < .34 else V3(J["footL"][0], p[1], J["footL"][2])
    def on(s, th, v, h=0.0):
        """-> (point h above the leather, outward normal)"""
        p = s.P(th, v); a, b = s.P(th + .05, v) - s.P(th - .05, v), s.P(th, min(2, v + .03)) - s.P(th, v - .03); n = np.cross(a, b); n = n / (np.linalg.norm(n) + 1e-9); n = n if np.dot(n, p - s.mid(p)) > 0 else -n; return p + n * h, n
    def lr(s, v):
        """Region of a face at v: chinos and joggers (hems at .36 … .41) take "legL" out of the picture, so it begins above them, at the first ring of the shaft (.46)."""
        return "legL" if s.shaft and v > 1.003 + 1 / len(s.shaft) else "shoe"
    def shell(s, rows, slot="shoes", tone=1.0, skip=None, reg=None, T=None):
        """The upper: rings at the heights `rows` (the same value twice: a crisp edge). slot, tone, skip: functions (th, v)."""
        T = T or s.T; closed = T is s.T; R = [s.m.ring([s.P(t, s.warp(t, v)) for t in T], None) for v in rows]; f = lambda x: x if callable(x) else (lambda a, b: x); slot, tone = f(slot), f(tone); n = len(T)
        for k, (a, b) in enumerate(zip(R, R[1:])):
            if rows[k] == rows[k + 1]: continue
            for i in range(n if closed else n - 1):
                j = (i + 1) % n; t = T[i] + ((T[j] - T[i]) % TAU) / 2; v = (rows[k] + rows[k + 1]) / 2
                if not (skip and skip(t, v)): s.m.face((a[i], a[j], b[j], b[i]), slot=slot(t, v), tone=tone(t, v), reg=reg(v) if reg else "shoe")
        return R
    def rim(s, ring_, lip=.014, deep=.07, slot="shoes", inside="shoes", up_=.006, reg="shoe", dark=.42):
        """Turns the top edge inwards, so that the material has a thickness, and closes the view into the shoe."""
        P = [s.m.v[i] for i in ring_]; c = np.mean(P, axis=0); d = [unit((c - p) * V3(1, 0, 1)) for p in P]; m = s.m
        if FAR[0]: b = m.ring([p + x * lip * 1.5 - V3(0, .012, 0) for p, x in zip(P, d)], None); m.bridge(ring_, b, slot=slot, reg=reg, tone=.6); return
        if reg == "legL": ring_ = m.ring(P, None)      # points of its own: the outer side then ends with level normals. (Tilted up, figure.js would take the skin just above the shaft for skin that comes through it, and dent it)
        a = m.ring([p + V3(0, up_, 0) + x * lip * .4 for p, x in zip(P, d)], None); b = m.ring([p + x * lip for p, x in zip(P, d)], None); e = m.ring([p + x * lip * (1.15 if not s.q else 1.8) - V3(0, deep if not s.q else min(deep, .04), 0) for p, x in zip(P, d)], None)
        m.bridge(ring_, a, slot=slot, reg=reg); m.bridge(a, b, slot=slot, reg=reg, tone=.92); m.bridge(b, e, slot=inside, reg=reg, tone=dark)
    def plate(s, rings, slot="sole", tone=1.0, shape=None, cap=.7, top=None):
        """The sole: rings (height, how far out[, slot, tone]) from below to above. shape(th, k): extra offset (tread). top: slot of a closed upper side."""
        if FAR[0] and not callable(rings[0][0]): a, r = rings[1], rings[2:]; rings = [(0, *a[1:])] + ([a] if len(a) > 2 else []) + (r[1:] if r[0][:2] == a[:2] else r)      # from afar without the bevel below
        R = [s.m.ring([s.at(x, r[0] if not callable(r[0]) else r[0](z), z) for th in s.T for u, x, z in [s.edge(th, r[1] + (shape(th, k) if shape else 0))]], None) for k, r in enumerate(rings)]
        if cap:      # strips from side to side: they follow the raised heel and toe ; points of their own, so that the light on the sole is even
            r = s.m.ring([s.m.v[i] for i in R[0]], None); n = len(r)
            for i in range(n // 2): f = list(dict.fromkeys((r[i], r[i + 1], r[(n - i - 1) % n], r[(n - i) % n]))); s.m.face(f, slot=rings[0][2] if len(rings[0]) > 2 else slot, reg="shoe", tone=cap) if len(f) > 2 else None
        for k, (a, b) in enumerate(zip(R, R[1:])):
            if rings[k][:2] != rings[k + 1][:2]: r = rings[k + 1]; s.m.bridge(a, b, slot=r[2] if len(r) > 2 else slot, reg="shoe", tone=r[3] if len(r) > 3 else tone)
        if top: s.m.cap(R[-1], slot=top, reg="shoe")
    def heel(s, zf, taper=.90, mid=None, slot="sole", back=0.0, tip=True):
        """A heel block under the back of the sole up to z = zf."""
        a, b = 0.0, pi
        for _ in range(20): c = (a + b) / 2; a, b = (c, b) if s.raw(c)[2] < zf else (a, c)
        k = [9, 5][s.q]; E = [s.edge(t, -.003)[1:] for t in np.linspace(-a, a, k)]; zc = (s.z0 + zf) / 2 + back; rows = [(.002, taper - .03), (.010, taper), (.010, taper)] + ([(None if x[0] is None else x[0], x[1]) for x in mid] if mid else []) + [(1.0, 1.0)]
        def ring_(y, f): return [shoe_at(x * f, y if y < 1 else s.lift(z) + .008, lerp(zc, z, f)) for x, z in E]
        R = [ring_(y, f) for y, f in rows]; m = s.m; A = [m.ring(r, None) for r in R]; F_ = [m.ring([r[-1], r[0]], None) for r in R]; m.face(m.ring(R[0], None)[::-1], slot="dark" if tip else slot, reg="shoe", tone=.8)
        for i in range(len(rows) - 1):
            if rows[i] != rows[i + 1]: t = .75 if i == 0 else 1.0; m.bridge(A[i], A[i + 1], closed=False, slot=slot, reg="shoe", tone=t); m.bridge(F_[i], F_[i + 1], closed=False, slot=slot, reg="shoe", tone=.8 * t)
    def band(s, path, w, slot, k=None, h=.009, tone=1.0, lift=.001, closed=False):
        """A strap along path = [(th, v), …] lying on the shoe."""
        P, N = zip(*[s.on(t, v, lift) for t, v in path]); P, N = list(P), list(N)
        if closed: P.append(P[0]); N.append(N[0])
        ribbon(s.m, P, N, w, slot, reg=s.lr(max(v for _, v in path)), h=h, tone=tone); return P, N
    def seam(s, path, r=.0045, slot="shoes", tone=.82, h=.001, seg=3, k=13): 
        path = [tuple(p[:2]) for p in spline([V3(a, b, 0) for a, b in path], k)]; P = [s.on(t, v, h)[0] for t, v in path]; g = [s.lr((a[1] + b[1]) / 2) for a, b in zip(path, path[1:])]; i = 0
        while i < len(g):
            j = i
            while j < len(g) and g[j] == g[i]: j += 1
            tube(P[i:j + 1], r, seg, m=s.m, slot=slot, reg=g[i], tone=tone, caps=(False, False)); i = j
    def buckle(s, p, n, along, w, slot="metal", reg="shoe"):
        """A small frame with a pin, lying on a strap; along: direction of the strap."""
        x = unit(along - n * np.dot(along, n)); y = np.cross(n, x); q4 = [p + (x * a * .75 + y * b) * w * .62 + n * .013 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]; tube(q4, .0055, 4, m=s.m, slot=slot, reg=reg, caps=(False, False), up=n); tube([p - x * w * .46 + n * .014, p + x * w * .5 + n * .016], .004, 4, m=s.m, slot=slot, reg=reg, up=n)
    def laces(s, V, a=.30, slot="white", eyes="metal", bow=True, r=(.0110, .0052)):
        """Crossed laces over the tongue between the eyelet rows th = pi ± a at the heights V, with a bow at the top."""
        m = s.m; A = lambda v: a(v) if callable(a) else a; E = {sg: [s.on(pi + sg * A(v), v, .006) for v in V] for sg in (1, -1)}
        for k in range(len(V) - 1):
            for sg in (1, -1): p, q_ = E[sg][k][0], E[-sg][k + 1][0]; c = s.on(pi, (V[k] + V[k + 1]) / 2, .0085 + .003 * sg)[0]; tube([p, c, q_], r, 4, m=m, slot=slot, reg=s.lr((V[k] + V[k + 1]) / 2), caps=(False, False))
        if s.q: return
        for sg in (1, -1):
            for p, n in E[sg]: x = unit(np.cross(V3(0, 1, .2), n)); y = np.cross(n, x); m.face(m.ring([p - n * .003 + (x * math.cos(t) + y * math.sin(t)) * .015 for t in [TAU * i / 6 for i in range(6)]], None), slot=eyes, reg=s.lr(V[[e[0] is p for e in E[sg]].index(True)]))
        if bow:
            k, n = s.on(pi, V[-1] - .01, .024); x = V3(1, 0, 0); u = unit(np.cross(n, x)); u = u if u[1] > 0 else -u; ball(k, (.017, .013, .014), 6, 4, m=m, slot=slot, reg=s.lr(V[-1]))
            for sg in (1, -1): tube([k + x * sg * a_ + u * b_ + n * c_ for a_, b_, c_ in ((0, 0, 0), (.040, .020, .012), (.084, .004, .012), (.086, -.026, .014), (.046, -.014, .012), (.004, 0, .004))], r, 4, m=m, slot=slot, reg=s.lr(V[-1]), caps=(False, False)); tube([k + x * sg * a_ + u * b_ + n * c_ for a_, b_, c_ in ((0, 0, 0), (.022, -.035, .014), (.050, -.088, .018))], (r[0] * .8, r[1]), 4, m=m, slot=slot, reg=s.lr(V[-1]))
    def sock(s, y1=.50, slot="white", ys=(.31, .40), tone=1.0):
        """The end of a sock between the shoe and the leg (hidden by long trousers)."""
        if s.q:      # a few clean rings that are kept out of the reduction, or the hem would be torn
            if FAR[0] > 1 and y1 > .6: return
            n = [12, 8, 6][FAR[0]]; o = (.011 if FAR[0] else .045) + .17 * (1 - math.cos(pi / n)); low = lambda p, y: V3(p[0], p[1], min(p[2], lerp(.09, .17, smooth(.19, .29, y)))) if y < .30 else p
            R = [s.x.ring([low(p, y) for p in s.B.leg(y, o + d, n)], None) for y, d in ([(.25, 0), (.36, 0)] if ys[0] < .30 else [(s.shaft[-1][0] - .008, -.024)]) + ([(y1 - .012, .004), (y1 + .002, -.006)] if not FAR[0] else [(y1, .004)])]; [s.x.bridge(b, a, slot=slot, reg="legL", tone=tone) for a, b in zip(R, R[1:])]; return
        n = 17; R = [s.x.ring([V3(p[0], p[1], min(p[2], lerp(.09, .17, smooth(.19, .29, y)))) if y < .30 else p for p in s.B.leg(y, o, n)], None) for y, o in [(y, .034 if not s.shaft else .022 if y < s.shaft[-1][0] else .034) for y in ys] + [(y1 - .035, .042), (y1 - .030, .050), (y1, .051), (y1, .051), (y1 + .004, .014)]]
        for k, (a, b) in enumerate(zip(R, R[1:])): k == len(R) - 3 or s.x.bridge(b, a, slot=slot, reg="legL", tone=tone)
    def lining(s, T, vs, d, slot, tone=.8):
        """The inside of an open upper."""
        R = [s.m.ring([(lambda p, n: p - n * d)(*s.on(t, v)) for t in T], None) for v in vs]; [s.m.bridge(a, b, closed=False, slot=slot, reg="shoe", tone=tone) for a, b in zip(R, R[1:])]
    def done(s, skin=None):
        q = s.q; s.m.x = s.x; [m.weigh(lambda p: shaft_w(p) if p[1] < .27 else wmix(shaft_w(p), s.B.weights(p, ("legL", "footL")), smooth(.27, .37, p[1]))) for m in (s.m, s.x) if m.v]      # shaft and sock move exactly as the leg inside them, on every body and in every pose
        if skin: s.m.add(skin)
        return s.m
    def tuck(s, foot_, up_, gap=.012):
        """Bare skin that would come through the upper goes back inside it, its neighbours follow a little so that the skin stays smooth. up_(z): height of the footbed."""
        t = s.m.bvh(); near = [set() for _ in foot_.v]; [near[f[i]].update((f[i - 1], f[(i + 1) % len(f)])) for f in foot_.f for i in range(len(f))]; D, A = np.zeros(len(foot_.v)), []
        for i, p in enumerate(foot_.v):
            c = shoe_at(0, .055 + up_(p[2]), max(s.z0 + .06, min(s.z1 - .08, p[2]))); d = p - c; l = np.linalg.norm(d); A.append(d / l); x = t.ray_cast(Vector(c), Vector(d / l), l + gap)
            if x[0] is not None and p[1] < .40: D[i] = l - max(.01, x[3] - gap)
        E = np.array([d if p[1] > up_(p[2]) + .04 else 0 for d, p in zip(D, foot_.v)]); top = np.array([.040 * smooth(.35, .22, p[1]) for p in foot_.v])
        for _ in range(4): E = np.array([max(E[i], min(top[i], .85 * np.mean([E[j] for j in near[i]]))) if near[i] else E[i] for i in range(len(E))])
        for i, d in enumerate(np.maximum(D, E)): foot_.v[i] = foot_.v[i] - A[i] * d
        return foot_
def bare(B, up_, narrow=1.0, n=(420, 150), q=0, keep=None, ankle=.44):
    """The piece of the left foot that an open shoe shows: standing up_(z) higher, the ankle stays where it is. It reaches a little under the skin of the leg, so no gap can open."""
    m = Mesh(); at = {}; Z = .363
    for f, z in zip(B.F, B.zone):
        c = np.mean([B.V[i] for i in f], axis=0)
        if c[0] < 0 or not (z == "foot" or z == "shinB" and c[1] < ankle) or (keep and not keep(c)): continue
        g = []
        for i in f:
            if i not in at: p = B.V[i]; k = lerp(narrow, 1, smooth(.10, .34, p[1])); x = foot_x(p[2]); r, nn, *_ = B.near(p, ("footL", "legL", "toeL")); at[i] = m.vert(V3(x + (p[0] - x) * k, p[1] + up_(p[2]) * max(0, 1 - max(0, p[1]) / Z), p[2]) - nn * .003 * smooth(.33, .40, p[1]), B.W[i])
            g.append(at[i])
        m.face(g, slot="skin", reg="shoe")
    return slim(m, n[q]) if count(m) > n[q] else m
_LEGS = {}
def cloth(m): k = [i for i, a in enumerate(m.a) if a[0] != "skin"]; m.f, m.a = [m.f[i] for i in k], [m.a[i] for i in k]; return m      # (chinos, joggers and leggings bring the bare leg below their hem)
LOOSE = lambda y: smooth(.50, .64, y)      # all long trousers take what stands above .46 out of the picture (covers "leg"), so only the part near the hem has to fit under them; higher up a shaft stands off the leg as it was drawn
def trouser_legs(B, q):
    """The narrowest long trousers as they are worn in the app: what fits under these fits under all of them."""
    if q not in _LEGS: _LEGS[q] = [cloth(PARTS[n](B, q)[0]).bvh() for n in ("bottom:jeans", "bottom:trousers") + (("bottom:cargo",) if q > 1 else ())]
    return _LEGS[q]
def narrow_hems(B, q):
    """Chinos and joggers of the levels 1 to 3: they take the upper shaft out of the picture themselves, but the ankle of the shoe has to go into their hem."""
    if (q, "cuff") not in _LEGS: _LEGS[q, "cuff"] = [cloth(PARTS[n](B, q)[0]).bvh() for n in ("bottom:chinos", "bottom:joggers")]
    return _LEGS[q, "cuff"]
def leggings_at(B):
    if "leggings" not in _LEGS: _LEGS["leggings"] = cloth(PARTS["bottom:leggings"](B, 0)[0]).bvh()
    return _LEGS["leggings"]
def under(B, q, m, gap=None, free=False, least=.006, ease=0.0):
    """Boots and socks fit under long trousers: where the outermost layer (band, strap, laces) stands off the leg further than the cloth of the
    slim jeans or the smart trousers of the same level, all layers move in together, so that they never cross each other. m: the left shoe.
    All long trousers take the region "leg" (what stands above .46) out of the picture, so shaft and upper laces are free from there on: LOOSE.
    Levels 0 and 1: the layers spread evenly between `least` and the room there is (smart trousers leave only .016 on the outer side of the calf).
    (Level 1: the smart trousers even cut into the calf there. The shaft stays outside the leg all the same: with a skirt or shorts the calf tore it open.)
    free: the shoe hides the skin of the lower shin (zone "shinB"), so its shaft may go in as far as it has to (only from very far: the edge of that zone is ragged)."""
    gap = [.004, .006, .008, .014][q] if gap is None else gap; tr, sk = trouser_legs(B, q), B.tree(("legL", "footL"))[0]; Y = np.linspace(.28, 1.5, 14); C = np.array([np.mean(np.array(B.leg(y, 0, 16)), axis=0) for y in Y]); K = []
    for i, p in enumerate(m.v):
        if not .23 < p[1] < 1.5: continue
        c = V3(np.interp(p[1], Y, C[:, 0]), p[1], np.interp(p[1], Y, C[:, 2])); d = p - c; l = np.linalg.norm(d)
        if l < .02: continue
        d = d / l; h = min((x[3] for x in (t.ray_cast(Vector(c), Vector(d), .60) for t in tr + (narrow_hems(B, q) if q and .26 < p[1] < .52 else [])) if x[0] is not None), default=None); k = sk.ray_cast(Vector(c + d), Vector(-d), 1.0)
        if h is not None and k[0] is not None: K.append((i, d, l - 1 + k[3], h - gap - (.012 * smooth(.55, .80, p[1]) if q == 1 else .007 * smooth(.85, 1.05, p[1])) - 1 + k[3], math.atan2(d[0], d[2]) / TAU % 1 * 16, (p[1] - .23) / .06))
    G = np.zeros((23, 16)); tall = max(p[1] for p in m.v) > HIGH; wide, more = {}, {}
    if tall and q == 0:      # how far the leggings stand off: the shaft has to go over them
        lg = leggings_at(B); mid_ = float(np.median([k[2] for k in K if .6 < m.v[k[0]][1] < .95])) - .002      # (mid_: where the leather itself is)
        W_ = np.full((23, 16), -1.0); at_ = {}
        for i, d, o, room, a, y in K:
            p = m.v[i]; c = V3(np.interp(p[1], Y, C[:, 0]), p[1], np.interp(p[1], Y, C[:, 2])); h = lg.ray_cast(Vector(c + d), Vector(-d), 1.0); at_[i] = (int(y), int(a), y - int(y), a - int(a))
            if h[0] is not None and (w := o + float(np.dot(c + d - p, d)) - h[3]) < .06:
                for y_ in (int(y), int(y) + 1):
                    for a_ in (int(a), int(a) + 1): W_[y_, a_ % 16] = max(W_[y_, a_ % 16], w)
        for _ in range(3): W_ = np.max([np.roll(W_, r, 1) for r in (-1, 0, 1)], axis=0) if _ == 0 else np.where(W_ < 0, np.max([np.roll(W_, 1, 1), np.roll(W_, -1, 1), np.vstack([W_[1:], W_[-1:]]), np.vstack([W_[:1], W_[:-1]])], axis=0), W_)      # (the widest place nearby: the straight pieces between two points of the shaft have to clear it as well)
        W_ = np.where(W_ < 0, .016, W_)
        # the shaft is rounder than the calf: where the leather comes nearer to the skin than usual, all layers count as that much further out
        no = {i for f, a in zip(m.f, m.a) if a[1] in (.92, .42) or a[0] not in ("shoes", "shoes2") for i in f}; L_ = np.full((23, 16), 9.0)
        for i, d, o, *_ in K:
            if i in no: continue
            j, k, u, v = at_[i]
            for y_ in (j, j + 1):
                for a_ in (k, k + 1): L_[y_, a_ % 16] = min(L_[y_, a_ % 16], o)
        deep = {i for f, a in zip(m.f, m.a) if a[1] == .42 for i in f} - {i for f, a in zip(m.f, m.a) if a[1] != .42 for i in f}      # the lower edge of the lining
        L_ = np.clip(mid_ + .002 - np.where(L_ > 1, mid_ + .002, L_), 0, .05)
        for i, (j, k, u, v) in at_.items(): wide[i], more[i] = (lerp(lerp(M[j, k % 16], M[j, (k + 1) % 16], v), lerp(M[j + 1, k % 16], M[j + 1, (k + 1) % 16], v), u) for M in (W_, L_))
    for i, d, o, room, a, y in K:
        for y_ in (int(y), int(y) + 1):
            for a_ in (int(a), int(a) + 1): G[y_, a_ % 16] = max(G[y_, a_ % 16], o)
    G = np.max([np.roll(G, r, 1) for r in (-1, 0, 1)], axis=0); G = np.max([G, np.vstack([G[1:], G[-1:]]), np.vstack([G[:1], G[:-1]])], axis=0)
    for _ in range(2): G = .5 * G + .25 * np.roll(G, 1, 1) + .25 * np.roll(G, -1, 1); G = .5 * G + .25 * np.vstack([G[1:], G[-1:]]) + .25 * np.vstack([G[:1], G[:-1]])
    low = {i for f, a in zip(m.f, m.a) if a[1] < .5 for i in f} - {i for f, a in zip(m.f, m.a) if a[1] >= .5 for i in f} if q == 1 else ()      # the lower edge of the lining
    for i, d, o, room, a, y in K:
        j, k = int(y), int(a); u, v = y - j, a - k; top = max(o, lerp(lerp(G[j, k % 16], G[j, (k + 1) % 16], v), lerp(G[j + 1, k % 16], G[j + 1, (k + 1) % 16], v), u)); x = o
        if tall and q == 0:      # over leggings, whose cloth is wider here than that of the smart trousers; the layers keep enough distance not to come through each other. (At the top all round, also where there is room, or the rim gets a step)
            x = float(np.interp(o + more[i], [-.014, .024, mid_, max(top + more[i], mid_ + .014)], [-.014, .000, max(.016, wide[i] + .004) + ease, max(min(room, top), .024, wide[i] + .011) + ease])); x = min(x, -.004) if i in deep else x
            x = lerp(o, x, max(smooth(-.014, 0, top - room), smooth(.70, .95, m.v[i][1])))
        elif top > room:      # every layer moves in by the same share, so they keep their order and their distances; the innermost stays just over the skin
            r = room - (.035 if q > 2 else .010) if free else max(room, .008)      # (trousers from very far have few corners and do not follow the calf)
            x = o - top + r if free else o * r / top if room > .03 else lerp(min(o, .004), r, min(1, max(0, (o / top - .60) / .40)))
            if not free: x = min(o, max(min(o, .004), x))
            if not free and q < 2: lo, r = (least, max(room, .013)) if q == 0 else (.004, max(room, .018)); x = o if o <= lo else lo + (o - lo) * (r - lo) / max(top - lo, 1e-6)
        x = lerp(x, o, LOOSE(m.v[i][1])); x = min(x, -.006) if i in low else x
        p = m.v[i]; f = smooth(-.3, .5, d[2]); m.v[i] = p + d * (x - o) * lerp(smooth(.23, .31, p[1]), smooth(.36, .47, p[1]), f)
    return m
def calf(B, q, m):
    """From afar the long triangles of the body's own shin would hang down outside of the shaft of a tall shoe. It is left out then, and this one takes its place: out of the shaft, up to the hem of shorts.
    Region "under": all long trousers and the leggings take it out of the picture (covers)."""
    n = 5 if q > 2 else 6; t = m.bvh(); rim_ = max(p[1] for p in m.v); x = Mesh(); R = []
    for k, (y, out) in enumerate(((rim_ - .06, .012), *(((1.50, .012),) if q == 2 else ()), (2.17, -.004))):      # up to the hem of shorts: the thigh of the body ends in points at the knee
        y_ = y
        for _ in range(4): y_ += y - B.leg(y_, 0, n)[0][1]      # (leg() counts the height a little differently)
        P = B.leg(y_, 0, n); c = np.mean(np.array(P), axis=0); r = []
        for p in P:
            d = unit((p - c) * V3(1, 0, 1)); s = np.linalg.norm((p - c) * V3(1, 0, 1)) + out
            if not k: z = t.ray_cast(Vector(V3(c[0], p[1], c[2])), Vector(d), .60); s = min(s, z[3] - .012) if z[0] is not None else s
            r.append(V3(c[0], p[1], c[2]) + d * max(.02, s))
        R.append(x.ring(r, None))
    for a, b in zip(R, R[1:]): x.bridge(b, a, slot="skin", reg="under")
    x.weigh(lambda p: B.weights(p, ("legL", "footL"))); return orient(x)
def over_leggings(B, q, m):
    """From afar shaft and leggings have so few corners that one comes through the other: the shaft goes outwards wherever the cloth would show."""
    g = cloth(PARTS["bottom:leggings"](B, q)[0]); rim_ = max(p[1] for p in m.v); n = 6; P = []
    for f, _ in g.tris():
        a, b, c = (np.array(g.v[i]) for i in f)
        if min(a[0], b[0], c[0]) > 0 and min(a[1], b[1], c[1]) < rim_: P += [p for i in range(n + 1) for j in range(n + 1 - i) for p in [(a * i + b * j + c * (n - i - j)) / n] if .50 < p[1] < rim_ - .004]
    return clothes_bottoms.clear(m, B, .012, P=P)
def belt(m, y, snap=False):
    """One more ring of points round the shaft at the height y, on the faces as they are: with few triangles a tall shaft has none between ankle and rim,
    does not follow the calf, and the app (it looks at points only) does not notice that it stands under a trouser leg.
    snap: points close to the ring move onto it, so that every face there is cut (a face left whole beside a cut one opens a slit as soon as the points move)."""
    new, F, A = {}, [], []
    if snap:
        for i in {i for f, a in zip(m.f, m.a) if a[0] != "skin" for i in f}:
            if abs(m.v[i][1] - y) < .03: m.v[i] = V3(m.v[i][0], y, m.v[i][2])
    e = 1e-6 if snap else .03
    def at(a, b):
        if snap and min(abs(m.v[a][1] - y), abs(m.v[b][1] - y)) < 1e-6: return a if abs(m.v[a][1] - y) < 1e-6 else b
        k = (min(a, b), max(a, b))
        if k not in new: t = (y - m.v[k[0]][1]) / (m.v[k[1]][1] - m.v[k[0]][1]); new[k] = m.vert(lerp(m.v[k[0]], m.v[k[1]], t), lerp(m.w[k[0]], m.w[k[1]], t))
        return new[k]
    for f, a in zip(m.f, m.a):
        s = [m.v[i][1] - y for i in f]
        if a[0] == "skin" or min(s) > -e or max(s) < e: F.append(f); A.append(a); continue
        hi, lo = [], []
        for k, i in enumerate(f):
            j = f[(k + 1) % len(f)]; (hi if s[k] > 0 else lo).append(i)
            if (s[k] > 0) != (s[(k + 1) % len(f)] > 0): c = at(i, j); hi.append(c); lo.append(c)
        for g in (list(dict.fromkeys(hi)), list(dict.fromkeys(lo))):
            if len(g) == 4 and np.linalg.norm(m.v[g[0]] - m.v[g[2]]) > np.linalg.norm(m.v[g[1]] - m.v[g[3]]): g = g[1:] + g[:1]
            for k in range(1, len(g) - 1): F.append((g[0], g[k], g[k + 1])); A.append(a)
    m.f, m.a = F, A; return m
HIGH = .95      # shoes that reach further up than this: boots, wellies
def poke(B, q, m):
    """How far a shoe comes through slim jeans or smart trousers of the same level (above the hem): (points, worst)."""
    tr = trouser_legs(B, q); n, x = 0, 0
    for p in m.v:
        if p[0] < 0 or not .50 < p[1] < 1.5: continue
        c = np.mean(np.array(B.leg(p[1], 0, 16)), axis=0); d = V3(p[0] - c[0], 0, p[2] - c[2]); l = np.linalg.norm(d)
        if l < .02: continue
        h = min((y[3] for y in (t.ray_cast(Vector(V3(c[0], p[1], c[2])), Vector(d / l), .60) for t in tr) if y[0] is not None), default=None)
        if h is not None and l > h: n += 1; x = max(x, l - h)
    return n, round(x, 3)
def seen(m):
    """Without the faces that nobody can see from outside (skin and lining deep in the shoe): with few triangles they would come through the leather."""
    t = m.bvh(); D = [Vector((math.sin(p) * math.cos(a), math.cos(p), math.sin(p) * math.sin(a))) for p, n in ((.25, 4), (.7, 8), (1.15, 12), (1.6, 12), (2.2, 8), (2.9, 4)) for a in [TAU * (i + .5 * (n > 8)) / n for i in range(n)]]; keep = []
    for k, f in enumerate(m.f):
        P = [m.v[i] for i in f]; c = np.mean(P, axis=0)
        if any(t.ray_cast(Vector(p) + d * .0015, d, 2.0)[0] is None for p in [c] + [c + (x - c) * .85 for x in P] for d in D): keep.append(k)
    m.f, m.a = [m.f[k] for k in keep], [m.a[k] for k in keep]; return m
_LEG = []
def leg_points(B):
    """The skin of the left leg above the foot, with the way straight outwards."""
    if not _LEG:
        Y = np.linspace(.28, 1.6, 15); C = np.array([np.mean(np.array(B.leg(y, 0, 16)), axis=0) for y in Y])
        _LEG.extend(skin_points(B, [f for f, r in zip(B.F, B.reg) if r in ("legL", "footL")], lambda p: .32 < p[1] < 1.55, lambda p: unit(V3(p[0] - np.interp(p[1], Y, C[:, 0]), 0, p[2] - np.interp(p[1], Y, C[:, 2])))))
    return _LEG
SHOES = {}
def shoe(*names):
    """fn(B, q, id) -> (left shoe, meta) for q 0 and 1; the levels 2 and 3 are the same shape with fewer triangles."""
    def deco(fn):
        for n in names:
            def go(B, q, n=n):
                FAR[0] = max(0, q - 1); m, meta = fn(B, min(q, 1), n); FAR[0] = 0; x = orient(m.x) if m.x.v else Mesh(); free = "shinB" in meta.get("hide", ()); b = BUDGET["shoes"][q] // 2 - count(x) - (24 if q == 2 else 10) * free
                if q < 2 and count(m) > b: print(f"  shoes:{n} level {q}: {2 * count(m)} triangles, budget {2 * b}")
                m = orient(m); ref = m.copy().add(x)
                if q > 1:      # from afar the skin stays well inside the shoe
                    leather = {i for f, a in zip(m.f, m.a) if a[0] != "skin" for i in f}; N = m.normals() if hasattr(m, "normals") else None
                    if N is not None: m.v = [p if i in leather else p - N[i] * .010 * smooth(.42, .30, p[1]) for i, p in enumerate(m.v)]
                if q:
                    full, tall, n_, shaft, hem = m, q == 1 and max(p[1] for p in m.v) > HIGH, b, q == 1 and any(a[2] == "legL" for a in m.a) or q == 2 and x.v or q == 3 and (n in ("hiking", "hightops") or free), .46 if q == 1 else .405      # shaft: these get a ring of points at the hem (the others do without, they need their few triangles for sole and heel)
                    while True:      # (the ring costs some triangles, the rest makes room for it)
                        m = orient(slim(seen(full), n_))
                        if tall: belt(m, .72)
                        if shaft: belt(m, hem, True)
                        if count(m) <= b: break
                        n_ -= count(m) - b
                if q and shaft:      # (long trousers leave the region "leg" out: what stands above their hem belongs to it, also on the long faces of this level)
                    m.a = [(a[0], a[1], "legL", *a[3:]) if a[2] == "shoe" and a[0] != "skin" and np.mean([m.v[i][1] for i in f]) > hem else a for f, a in zip(m.f, m.a)]
                if q > 1:
                    m.add(x)
                    for i in {i for f, a in zip(m.f, m.a) if a[0] == "skin" for i in f}:      # the foot reaches well up into the skin of the leg
                        if m.v[i][1] > .37: m.v[i] = m.v[i] + V3(0, .06, 0)
                ease = meta.pop("ease", 0.0)
                if q > 1 and not free:      # (nearer than that figure.js itself puts the skin under the shoes)
                    k = [i for i, a in enumerate(ref.a) if a[0] != "skin"]; ref.f, ref.a = [ref.f[i] for i in k], [ref.a[i] for i in k]; cover(B, m, ref, leg_points(B), [0, .005, .006, .012][q], into=.035) if k else None
                under(B, q, m, free=free, ease=ease); q > 1 and free and over_leggings(B, q, m)
                if q < 2: m.add(x)      # the sock keeps its distance from the leg: pressed in like the shaft, the calf came through it
                if (q == 1 or q == 2 and not free) and max(p[1] for p in m.v) > .5: k = [i for i, a in enumerate(ref.a) if a[0] != "skin" and a[1] > .5]; ref.f, ref.a = [ref.f[i] for i in k], [ref.a[i] for i in k]; cover(B, m, ref, leg_points(B), [0, .004, .005][q])
                if free: m.add(calf(B, q, m))
                return m.both(), dict(uv=lambda p, a, fc: (p[2] + .3 * p[0], p[1]), noao=q > 1, meta={"hide": ["foot"], **meta})
            PARTS["shoes:" + n] = go; OWNER["shoes:" + n] = fn.__module__; SHOES[n] = go
        return fn
    return deco
def top_(*rows): t = table(rows); return lambda u: tuple(t(u))
THROAT = top_((0, 0, .272, -.194), (.05, .047, .275, -.183), (.13, .087, .286, -.146), (.28, .118, .302, -.075), (.45, .114, .310, .025), (.62, .090, .330, .115), (.80, .054, .345, .182), (1, 0, .350, .208))
LOW = top_((0, 0, .305, -.194), (.05, .046, .300, -.183), (.13, .086, .286, -.150), (.28, .114, .246, -.072), (.45, .112, .250, .030), (.62, .088, .288, .112), (.80, .052, .328, .166), (1, 0, .340, .186))
near_ = lambda a, b: abs((a - b + pi) % TAU - pi)
crease = lambda k=.007: (lambda t, v: k * gauss(v - 1.02, .10) * smooth(1.2, .4, near_(t, pi)) - k * .9 * gauss(v - .84, .07) * smooth(1.1, .3, near_(t, pi)) + k * .6 * gauss(v - 1.22, .09) * smooth(1.3, .5, near_(t, pi)))
RUBBER = [(.000, -.020), (.012, .001), (.012, .001), (.052, .006), (.052, .006), (.057, .000), (.062, .006), (.062, .006), (.094, .003), (.094, .003), (.098, -.013)]
WELT = [(.000, -.016), (.006, -.004), (.006, -.004), (.022, .002), (.022, .002), (.031, .003), (.036, -.003, "sole", .9), (.038, -.014)]
ROWS = [0, .10, .24, .40, .56, .70, .84, .92, 1.0]

# ---------- with laces ----------
@shoe("sneakers")
def sneakers(B, q, id):
    """A low trainer: flat-sided rubber sole with a groove, toe cap, heel counter, padded collar, tongue, laces, a sock."""
    s = Shoe(B, q, "round", (-.250, .660), 1.0, base=.090, toe=.028, n=[22, 16][q]); s.boxy, s.full = .138, .40; s.top = LOW; tip, back = s.cap(pi, .30, 1.0), s.cap(0, .72, .95); s.plate(RUBBER if not q else [(0, -.014), (.012, .004), (.012, .004), (.094, .004), (.098, -.012)])
    sl = lambda t, v: "shoes2" if tip(t, v) or back(t, v) or near_(t, pi) < .47 and v > .40 and (v < .52 or near_(t, pi) > .23) else "shoes"; rows = [0, .10, .20, .30, .30, .40, .52, .62, .72, .72, .86, 1.0] if not q else [0, .30, .52, .72, 1.0]
    R = s.shell(rows, slot=sl, tone=lambda t, v: .90 if near_(t, pi) < .23 and v > .52 else 1.0); s.rim(R[-1], lip=.020, deep=.06, up_=.010, dark=.55); s.sock(.53, ys=(.20, .28, .35, .42))
    if not q:
        s.laces([.52, .59, .665, .74], .32); P = [s.on(pi, .96, .008)[0], s.on(pi, 1.0, .010)[0] + V3(0, .026, -.014), s.on(pi, 1.0, .010)[0] + V3(0, .052, -.026), s.on(pi, 1.0, .004)[0] + V3(0, .056, -.040), s.on(pi, 1.0, -.004)[0] + V3(0, .02, -.022)]; ribbon(s.m, P, [V3(0, .3, 1), V3(0, .2, 1), V3(0, .4, 1), V3(0, 1, -.4), V3(0, 0, -1)], .098, "shoes", reg="shoe", h=.006, tone=.95)
        for c in (pi / 2, -pi / 2): s.seam([(c - .55, .06), (c - .30, .44), (c + .05, .62), (c + .35, .92)] if c > 0 else [(c + .55, .06), (c + .30, .44), (c - .05, .62), (c - .35, .92)], .0045, "shoes2", 1.0, k=9)
    return s.done(), dict(mats={"shoes": ["canvas", .82], "shoes2": ["suede", .85], "sole": ["plain", .72], "white": ["knit", .9]})
@shoe("hightops")
def hightops(B, q, id):
    """A canvas ankle shoe: flat rubber sole with a stripe, rubber toe cap, six rows of laces, a strip up the heel."""
    s = Shoe(B, q, "round", (-.246, .655), 1.0, base=.092, toe=.026, n=[22, 16][q]); s.boxy, s.full = .128, .38; s.top = THROAT; s.shaft = [(.46, .043), (.54, .044), (.62, .050)]; s.wr = crease(.006); tip = s.cap(pi, .34, 1.10)
    s.plate([(0, -.018), (.010, .002), (.010, .002), (.060, .005), (.060, .005), (.076, .005, "shoes", 1.0), (.076, .005), (.098, .004), (.098, .004), (.102, -.012)] if not q else [(0, -.014), (.012, .004), (.012, .004), (.098, .004), (.102, -.012)])
    sl = lambda t, v: "white" if tip(t, v) else "shoes2" if near_(t, pi) < .23 and v > .56 or near_(t, 0) < .23 else "shoes"; rows = [0, .11, .22, .34, .34, .45, .56, .72, .86, 1.0, 1 + 1 / 3, 1.62, 1.90, 1.90, 2.0] if not q else [0, .34, .58, .8, 1.0, 1 + 1 / 3, 2.0]
    R = s.shell(rows, slot=sl, tone=lambda t, v: .86 if v > 1.90 else .92 if near_(t, pi) < .23 and v > .56 else 1.0, reg=s.lr); s.rim(R[-1], reg="legL", deep=.030, lip=.012); s.sock(.75, ys=(.58, .66))
    if not q:
        s.laces([.53, .66, .82, 1.24, 1.74], .32); s.seam([(pi + a, s.arc(0, abs(a))) for a in np.linspace(-1, 1, 11) * s.caps[0][2]], .006, "white", .93, k=13)
    return s.done(), dict(mats={"shoes": ["canvas", .9], "shoes2": ["canvas", .9], "white": ["plain", .6], "sole": ["plain", .7]})
@shoe("hiking")
def hiking(B, q, id):
    """A sturdy walking boot: deep tread, rubber rand, suede, padded collar, hooks for the red laces, a woollen sock."""
    s = Shoe(B, q, "round", (-.258, .670), 1.05, heel=.022, base=.104, toe=.034, n=[24, 16][q]); s.boxy, s.full = .158, .44; s.top = THROAT; s.shaft = [(.46, .043), (.53, .048), (.60, .058)] if q == 0 else [(.50, .046), (.55, .050), (.60, .058)]; s.wr = crease(.007); tip, back = s.cap(pi, .24, 1.05, .13, True), s.cap(0, .80, .95, .13)
    s.plate([(0, -.016, "dark"), (.004, -.006, "dark"), (.004, -.006, "dark"), (.048, .006, "dark"), (.048, .006, "dark"), (.054, .009, "sole"), (.054, .009, "sole"), (.088, .007, "sole"), (.088, .007, "sole"), (.108, .001, "dark"), (.112, -.012, "dark")] if not q else [(0, -.012, "dark"), (.05, .010, "dark"), (.05, .010, "dark"), (.088, .010, "sole"), (.112, -.012, "dark")] if not FAR[0] else [(0, -.012, "dark"), (.112, .008, "dark"), (.114, -.012, "dark")])
    sl = lambda t, v: "dark" if v < .13 or tip(t, v) or q and v < .24 else "shoes2" if near_(t, pi) < .23 and v > .56 or v > [1.60, 1.34][q] or back(t, v) else "shoes"; rows = [0, .13, .13, .24, .24, .40, .56, .80, .80, 1.0, 1 + 1 / 3, 1.60, 1.60, 1.80, 2.0] if not q else [0, .24, .56, .8, 1.0, 1 + 1 / 3, 2.0]
    R = s.shell(rows, slot=sl, tone=lambda t, v: .80 if near_(t, pi) < .23 and v > .56 else 1.0, reg=s.lr); s.rim(R[-1], lip=.026, up_=.014, slot="shoes2", inside="shoes2", reg="legL"); s.sock(.74, "cream", ys=(.58, .66), tone=.86)
    if not q:
        s.laces([.54, .67, .82, 1.16, 1.52], .33, slot="red", r=(.0100, .0062)); 
        for sg in (1, -1):
            for v in (1.16, 1.52): p, n = s.on(pi + sg * .33, v, .004); ball(p + n * .009, (.014, .014, .014), 4, 3, m=s.m, slot="metal", reg="legL")
    return s.done(), dict(mats={"shoes": ["suede", .92], "shoes2": ["leather", .6], "dark": ["plain", .75], "cream": ["knit", .95], "red": ["twill", .8]})

# ---------- boots ----------
@shoe("ankleboots")
def ankleboots(B, q, id):
    """A slim leather ankle boot with elastic at the sides, a pull tab and a stacked heel."""
    s = Shoe(B, q, "almond", (-.246, .660), 1.06, heel=.058, base=.036); s.boxy, s.full = .122, .38; s.top = THROAT; s.shaft = [(.46, .032), (.56, .034), (.66, .038)]; s.wr = crease()
    s.plate(WELT if not q else [(0, -.012), (.006, .001), (.006, .001), (.030, .003), (.036, -.013)]); s.heel(-.030, .92)
    gus = lambda t, v: min(near_(t, pi / 2 + .22), near_(t, -pi / 2 - .22)) < .36 and v > .40; rows = [0, .10, .24, .40, .55, .70, .84, .92, 1.0, 1.16, 1 + 1 / 3, 1.64, 1.86, 1.86, 2.0] if not q else [0, .25, .5, .70, 1.0, 1 + 1 / 3, 1.7, 2.0]
    R = s.shell(rows, slot=lambda t, v: "dark" if gus(t, v) and v < 1.86 else "shoes", tone=lambda t, v: 1.0 if v < 1.86 else .93, reg=s.lr); s.rim(R[-1], reg="legL")
    if not q:
        for c in (pi / 2 + .22, -pi / 2 - .22): s.seam([(c - .40, 1.86), (c - .40, 1.3), (c - .39, .80), (c - .30, .46), (c, .365), (c + .30, .46), (c + .39, .80), (c + .40, 1.3), (c + .40, 1.86)], .0075, tone=1.05, k=15)
        s.seam([(0, .06), (0, .5), (0, 1.0), (0, 1.5)], .0045, tone=.85, k=9); p, n = s.on(0, 1.62, .002); L = [p + n * a + V3(0, b, 0) for a, b in ((0, 0), (.010, .06), (.016, .13), (.004, .155), (-.012, .13), (-.014, .06))]; ribbon(s.m, L, [unit(V3(0, .1, -1))] * 2 + [unit(V3(0, .5, -1)), V3(0, 1, 0), V3(0, .2, 1), V3(0, 0, 1)], .046, "dark", reg="legL", h=.005)
    return s.done(), dict(mats={"shoes": ["leather", .42], "dark": ["rib", .92], "sole": ["wood", .7]})
@shoe("boots")
def boots(B, q, id):
    """A leather boot up to the calf: welted sole, heel, strap with a buckle round the ankle, soft folds, loops to pull it on."""
    s = Shoe(B, q, "round", (-.250, .658), 1.0, heel=.058, base=.050, n=[24, 16][q]); s.boxy, s.full = .160, .44; s.top = THROAT; s.shaft = [(.46, .040), (.60, .044), (.80, .047), (1.07, .046)]; s.even = q == 0; w0 = crease(.010); s.wr = (lambda t, v: w0(t, v) + .007 * math.sin(9 * v + 1.5 * math.cos(t)) * smooth(1.1, 1.3, v) * smooth(1.8, 1.5, v)) if q == 0 else crease(.008)      # (the folds only near: with few points they come through slim trousers)
    tip = s.cap(pi, .38 if not q else .28, 1.20)
    s.plate([(0, -.012), (.004, .002), (.004, .002), (.030, .006), (.030, .006), (.034, .010, "shoes2"), (.046, .010, "shoes2"), (.053, .003, "sole", .9), (.056, -.012)] if not q else [(0, -.010), (.006, .004), (.006, .004), (.048, .009), (.056, -.012)]); s.heel(-.030, .95)
    rows = [0, .10, .24, .38, .38, .52, .68, .84, 1.0, 1.12, 1.25, 1.50, 1.72, 1.90, 1.90, 2.0] if not q else [0, .28, .55, .8, 1.0, 1.25, 1.65, 2.0]; R = s.shell(rows, slot=lambda t, v: "shoes2" if v > 1.90 else "shoes", tone=lambda t, v: .90 if tip(t, v) else 1.0, reg=s.lr); s.rim(R[-1], reg="legL")
    at_ = lambda t: (t, .005 + .735 * math.sin((t - pi / 2 + .10) / (pi + .20) * pi) ** .85); s.band([at_(t) for t in np.linspace(pi / 2 - .06, 3 * pi / 2 + .06, [17, 8][q])], .086, "shoes2", h=[.008, .012][q], lift=[.003, .010][q]) if not FAR[0] else None      # a strap over the instep from sole to sole, seen under trousers too
    if not q:
        s.seam([(pi + a, s.arc(0, abs(a))) for a in np.linspace(-1, 1, 11) * s.caps[0][2]], .005, tone=.78)
        p, n = s.on(*at_(pi / 2 + .50), .011); s.buckle(p, n, s.on(*at_(pi / 2 + .75))[0] - p, .100)
        for c in (pi / 2, -pi / 2): s.seam([(c, 1.24), (c, 1.5), (c, 1.9)], .0045, tone=.82, k=9); p, n = s.on(c, 1.80, .007); L = [p + n * a + V3(0, b, 0) for a, b in ((0, 0), (.010, .06), (.012, .115), (-.004, .130), (-.020, .10), (-.020, .04))]; o = V3(n[0], 0, n[2]); ribbon(s.m, L, [o, o, unit(o + V3(0, .6, 0)), V3(0, 1, 0), -o, -o], .050, "shoes2", reg="legL", h=.005)
    return s.done(), dict(ease=.002, hide=["foot", "shinA", "shinB"] if FAR[0] else ["foot"], mats={"shoes": ["leather", .50], "shoes2": ["leather", .45], "sole": ["wood", .7]})
@shoe("wellies")
def wellies(B, q, id):
    """Rubber boots: one smooth piece with a rib round the toe, a treaded sole, a strengthened heel and toe, and a band at the top."""
    s = Shoe(B, q, "round", (-.262, .676), 1.07, heel=.020, base=.072, toe=.036); s.boxy, s.full = .176, .46; s.top = top_((0, 0, .272, -.200), (.05, .051, .276, -.189), (.13, .094, .290, -.152), (.28, .130, .312, -.075), (.45, .128, .322, .035), (.62, .102, .345, .135), (.80, .060, .362, .205), (1, 0, .368, .232)); s.shaft = [(.46, .050), (.66, .054), (.88, .052), (1.07, .048)] if q == 0 else [(.46, .040), (.60, .044), (.80, .047), (1.07, .046)]; s.even = q == 0; s.wr = crease(.008); back = s.cap(0, .84, .85, .12)
    s.plate([(0, -.014), (.004, .000), (.004, .000), (.040, .007), (.040, .007), (.046, .012), (.073, .012), (.073, .012), (.083, .001, "sole", 1.1), (.086, -.012)] if not q else [(0, -.010), (.006, .004), (.006, .004), (.074, .012), (.086, -.012)])
    rows = [0, .12, .12, .25, .40, .56, .70, .84, 1.0, 1.12, 1.25, 1.50, 1.74, 1.91, 1.91, 2.0] if not q else [0, .12, .36, .66, 1.0, 1.25, 1.65, 2.0]; R = s.shell(rows, slot=lambda t, v: "shoes2" if v > 1.91 or v < .12 or back(t, v) and not q else "shoes", reg=s.lr); s.rim(R[-1], slot="shoes2", reg="legL")
    if not q:
        s.seam([(pi - 1.42, .05), (pi - 1.18, .22), (pi - .66, .37), (pi, .41), (pi + .66, .37), (pi + 1.18, .22), (pi + 1.42, .05)], .0085, tone=1.10, seg=4, h=-.002, k=17)
    return s.done(), dict(ease=.001, hide=["foot", "shinA", "shinB"] if FAR[0] else ["foot"], mats={"shoes": ["plain", .22], "shoes2": ["plain", .26], "sole": ["plain", .7]})

# ---------- low and open shoes: the foot shows ----------
def bow(s, th, v, big, q, slot="shoes2"):
    p, n = s.on(th, v, .010); x = V3(1, 0, 0); u = np.cross(n, x); u = u if u[1] > 0 else -u; ball(p, (.013 * big, .013 * big, .011 * big), 6, 4, m=s.m, slot=slot, reg="shoe")
    for sg in (1, -1): leaf(s.m, [p + (x * sg * a + u * b) * big + n * c * big for a, b, c in ((0, 0, 0), (.022, .008, .008), (.048, .014, .012), (.068, .010, .008))], lambda t: .007 + .018 * big * smooth(0, .75, t), lambda t: .006 + .004 * math.sin(pi * t), [6, 4][q], slot=slot, up=n, reg="shoe", w=None)
@shoe("loafers")
def loafers(B, q, id):
    """A leather slip-on: raised seam round the apron, a strap with a slit, low heel."""
    s = Shoe(B, q, "almond", (-.232, .668), 1.06, heel=.034, base=.036); s.boxy, s.full = .112, .36; s.top = top_((0, 0, .226, -.194), (.05, .045, .222, -.184), (.13, .080, .204, -.150), (.28, .106, .170, -.050), (.45, .110, .155, .085), (.62, .098, .172, .185), (.78, .070, .208, .232), (.90, .038, .236, .250), (1, 0, .243, .255))
    s.plate(WELT if not q else [(0, -.012), (.006, .001), (.006, .001), (.030, .003), (.036, -.013)]); s.heel(-.02, .94); rows = [0, .10, .24, .38, .52, .66, .78, .90, 1.0] if not q else [0, .28, .58, 1.0]; ap = lambda t, v: near_(t, pi) < 1.0 and v > .50
    R = s.shell(rows, tone=lambda t, v: 1.08 if ap(t, v) else 1.0); s.rim(R[-1], lip=.010, deep=.05, inside="leather", dark=.8)
    if not q:
        s.seam([(pi - 1.28, .98), (pi - 1.12, .72), (pi - .80, .54), (pi - .40, .47), (pi, .45), (pi + .40, .47), (pi + .80, .54), (pi + 1.12, .72), (pi + 1.28, .98)], .0085, tone=.92, h=.002, seg=4, k=19); s.band([(pi + a, .84 - .12 * (abs(a) / 1.15) ** 2) for a in np.linspace(-1.15, 1.15, 11)], .074, "shoes", h=.010, lift=.004, tone=.94); p, n = s.on(pi, .84, .0155); x, y = V3(1, 0, 0), unit(np.cross(n, V3(1, 0, 0))); s.m.face(s.m.ring([p + x * a + y * b for a, b in ((-.034, 0), (-.012, -.010), (.012, -.010), (.034, 0), (.012, .008), (-.012, .008))], None), slot="dark", reg="shoe", tone=.6)
    f_ = lambda z: s.lift(z) * .8 + .012
    return s.done(s.tuck(bare(B, f_, .90, (300, 100), q, keep=lambda c: c[1] > .09 and c[2] < .34), f_)), dict(mats={"shoes": ["leather", .36], "leather": ["leather", .7], "sole": ["wood", .7]})
@shoe("flats")
def flats(B, q, id):
    """A ballerina: thin sole, low cut with a bound edge and a small bow."""
    s = Shoe(B, q, "round", (-.222, .682), .98, heel=.014, base=.020, toe=.018); s.boxy = .088; s.top = top_((0, 0, .186, -.188), (.05, .043, .180, -.179), (.13, .078, .158, -.146), (.28, .100, .122, -.050), (.45, .112, .098, .105), (.62, .124, .104, .270), (.76, .108, .124, .375), (.88, .066, .146, .428), (1, 0, .154, .444))
    s.plate([(0, -.014), (.004, -.005), (.004, -.005), (.018, -.002), (.021, -.012)] if not q else [(0, -.012), (.018, -.002), (.021, -.012)]); s.heel(-.05, .95) if not q else None; rows = [0, .14, .32, .52, .72, .88, 1.0] if not q else [0, .35, .7, 1.0]
    R = s.shell(rows); s.rim(R[-1], lip=.006, deep=.04, inside="cream", dark=.8); FAR[0] or tube([s.on(t, 1.0, .000)[0] for t in s.T[::1]] + [s.on(0, 1.0)[0]], .0065, [4, 3][q], m=s.m, slot="shoes2", reg="shoe", caps=(False, False))
    if not q: bow(s, pi, .97, .85, q)
    f_ = lambda z: s.lift(z) + .012
    return s.done(s.tuck(bare(B, f_, .86, (390, 160), q, keep=lambda c: c[1] > .05 and c[2] < .50), f_)), dict(mats={"shoes": ["suede", .85], "shoes2": ["twill", .6], "cream": ["leather", .7]})
@shoe("heels")
def heels(B, q, id):
    """A court shoe: slender toe, high waist, a curved heel."""
    s = Shoe(B, q, "slim", (-.206, .700), 1.0, heel=.168, base=.022, toe=.016); s.boxy = .078; s.top = top_((0, 0, .180, -.186), (.05, .037, .174, -.177), (.13, .070, .152, -.142), (.28, .088, .112, -.040), (.45, .100, .090, .110), (.62, .112, .100, .285), (.76, .094, .118, .390), (.88, .056, .136, .440), (1, 0, .142, .456))
    s.plate([(0, -.014), (.004, -.006), (.004, -.006), (.018, -.002), (.022, -.010)] if not q else [(0, -.012), (.018, -.002), (.022, -.010)]); s.heel(-.055, .40, mid=[(.045, .40), (.080, .45), (.108, .55), (.132, .70), (.152, .87)] if not q else [(.055, .42), (.105, .60)], slot="shoes", back=-.012); rows = [0, .14, .32, .52, .72, .88, 1.0] if not q else [0, .35, .7, 1.0]
    R = s.shell(rows); s.rim(R[-1], lip=.005, deep=.022, inside="cream", dark=.8)
    f_ = lambda z: s.lift(z) + .014
    return s.done(s.tuck(bare(B, f_, .72, (460, 160), q, keep=lambda c: c[1] > .05 and c[2] < .50), f_)), dict(mats={"shoes": ["leather", .28], "cream": ["leather", .7]})
def strap(s, foot_, z0, z1, w, slot, n=11, y=.045, gap=.012, h=.011):
    """A strap over the bare foot from the outer edge (z0) to the inner edge (z1) of the footbed, lying flat on the skin. -> points, normals"""
    tr = foot_.bvh(); P, N = [], []
    for i in range(n):
        k = i / (n - 1); a = lerp(0, pi, k); d = V3(math.cos(a), math.sin(a), 0); X = []
        for dz in (-.3, 0, .3):
            z = lerp(z0, z1, k) + dz * w; c = shoe_at(0, y + s.lift(z), z); x = tr.ray_cast(Vector(c + d * .5), Vector(-d)); u = (z - s.z0) / (s.z1 - s.z0); e = float(s.t(u)[0]) * s.k - .012; rr = .5 - x[3] if x[0] is not None else 0; X.append(c + d * max(rr + gap, e * abs(d[0]) ** 5))
        o = unit(X[2] - X[0]); nn = d - o * np.dot(d, o); P.append(X[1]); N.append(unit(nn))
    for _ in range(2): P = [P[0]] + [(P[i - 1] + 2 * P[i] + P[i + 1]) / 4 + N[i] * .006 for i in range(1, n - 1)] + [P[-1]]; N = [N[0]] + [unit(N[i - 1] + 2 * N[i] + N[i + 1]) for i in range(1, n - 1)] + [N[-1]]
    ribbon(s.m, P, N, w, slot, reg="shoe", h=h); return P, N
@shoe("sandals")
def sandals(B, q, id):
    """A sandal: shaped footbed on a flat sole, two straps with buckles over the foot, one round the ankle."""
    s = Shoe(B, q, "foot", (-.222, .694), 1.02, heel=.022, base=.05, toe=.014); s.plate([(0, -.012), (.006, -.002), (.006, -.002), (.032, .002), (.032, .002), (.036, .000, "leather", .82), (.058, .002, "leather", .9), (.060, -.010, "leather")] if not q else [(0, -.010), (.030, .002), (.030, .002), (.058, .002, "leather", .9), (.060, -.010, "leather")], top="leather")
    F_ = bare(B, lambda z: s.lift(z) + .058, .94, (640, 200), q, ankle=.62); n = [13, 7][q]; A = strap(s, F_, .395, .430, .088, "shoes", n); C = strap(s, F_, .185, .225, .070, "shoes", n); L = B.leg(.385, .006, [20, 10][q]); P = [(lambda a, n_, d, f: a + n_ * .008)(*B.near(p + V3(0, .030 * smooth(0, -.16, p[2] - .02), 0), ("legL", "footL"))) for p in L]; c = np.mean(P, axis=0); N = [unit((p - c) * V3(1, 0, 1)) for p in P]; ribbon(s.m, P + [P[0]], N + [N[0]], .052, "shoes", reg="legL", h=.010)
    i = min(range(len(P)), key=lambda i: P[i][2]); tr = F_.bvh(); H = [s.at(0, .055, s.z0 + .034)]
    for y in (.13, .21, .29): x = tr.ray_cast(Vector((foot_x(-.18), y, -.6)), Vector((0, 0, 1))); H.append(V3(foot_x(-.18), y, (x[0][2] if x[0] is not None else -.18) - .006))
    H.append(P[i] - N[i] * .002); k = [8, 5][q]; ribbon(s.m, spline(H, k), [V3(0, 0, -1)] * k, .062, "shoes", reg="shoe", h=.010)
    if not q:
        for X in (A, C): p, nn = X[0][2], X[1][2]; s.buckle(p + nn * .008, nn, X[0][3] - p, .050)
        p, nn = P[1], N[1]; s.buckle(p + nn * .008, nn, P[2] - p, .042)
    return s.done(F_), dict(mats={"shoes": ["leather", .55], "leather": ["suede", .9], "sole": ["plain", .75]})
def mule(s, uc, rows, slot="shoes", q=0, trim=None, tone=1.0):
    """The front part of a shoe without a heel: from the side at uc over the toe to the other side."""
    a = math.acos(1 - 2 * uc); n = [21, 13][q]; T = list(np.linspace(a, TAU - a, n)); s.shell(rows, slot=slot, T=T, tone=tone)
    if FAR[0]: return T
    s.lining(T, [1.0, .75, .45], .016, trim[1] if trim else slot, .72); P = [s.on(t, 1.0, -.006)[0] for t in T]; tube(P, trim[0] if trim else .009, [7, 4][q], m=s.m, slot=trim[1] if trim else "shoes2", reg="shoe"); return T
@shoe("clogs")
def clogs(B, q, id):
    """A clog: one-piece wooden sole with a heel, leather nailed to it, open behind."""
    s = Shoe(B, q, "round", (-.236, .682), 1.03, heel=.070, base=.092, toe=.036); s.boxy = .112; g = lambda e: (lambda z: e - s.h * smooth(.30, -.14, z) + .062 * gauss(z - .085, .085)); s.top = top_((0, .10, .10, -.1), (.30, .118, .092, .030), (.38, .124, .120, .085), (.48, .122, .200, .130), (.60, .104, .285, .160), (.76, .068, .345, .178), (.90, .032, .362, .184), (1, 0, .366, .185))
    s.plate([(g(0), -.020, "wood"), (g(.010), -.008, "wood"), (g(.010), -.008, "wood"), (.070, .004, "wood"), (.088, .003, "wood"), (.094, -.004, "wood", 1.05)] if not q else [(g(0), -.014, "wood"), (.088, .003, "wood"), (.094, -.004, "wood")], top="wood"); rows = [0, .08, .20, .36, .52, .68, .84, 1.0] if not q else [0, .25, .55, 1.0]; s.y0 = .084; T = mule(s, .30, rows, q=q)
    s.band([(t, .045) for t in np.linspace(T[0], T[-1], [19, 9][q])], .024, "shoes2", h=.007)
    if not q:
        for t in np.linspace(T[0] + .06, T[-1] - .06, 13): p, n = s.on(t, .050, .008); ball(p, (.0090, .0090, .0090), 4, 3, m=s.m, slot="gold", reg="shoe")
    f_ = lambda z: s.lift(z) + .092
    return s.done(s.tuck(bare(B, f_, .88, (195, 100), q, keep=lambda c: c[2] < .30), f_)), dict(mats={"shoes": ["leather", .5], "shoes2": ["leather", .55], "wood": ["wood", .7], "gold": ["plain", .3, .8]})
@shoe("slippers")
def slippers(B, q, id):
    """A house shoe of felt with a fleecy edge and a soft footbed, open behind."""
    s = Shoe(B, q, "round", (-.232, .682), 1.05, base=.050, toe=.022); s.boxy = .118; s.top = top_((0, .10, .06, -.1), (.30, .122, .052, .020), (.38, .128, .085, .075), (.48, .126, .165, .115), (.60, .110, .255, .145), (.76, .074, .325, .166), (.90, .036, .348, .174), (1, 0, .352, .176))
    s.plate([(0, -.016), (.008, .000), (.008, .000), (.026, .002), (.026, .002), (.030, .006, "shoes"), (.046, .008, "shoes"), (.056, -.004, "cream"), (.056, -.022, "cream")] if not q else [(0, -.012), (.026, .002), (.026, .002), (.046, .008, "shoes"), (.056, -.010, "cream")], top="cream"); rows = [0, .08, .20, .36, .52, .68, .84, 1.0] if not q else [0, .25, .55, 1.0]; mule(s, .30, rows, q=q, trim=((lambda t: .015 + .010 * math.sin(pi * t)), "cream"))
    if not q: s.seam([(pi - .85, .10), (pi - .62, .46), (pi, .60), (pi + .62, .46), (pi + .85, .10)], .005, "shoes2", 1.0)
    f_ = lambda z: s.lift(z) + .050
    return s.done(s.tuck(bare(B, f_, .88, (340, 110), q, keep=lambda c: c[2] < .30), f_)), dict(mats={"shoes": ["wool", .95], "shoes2": ["wool", .95], "cream": ["fleece", .97], "sole": ["plain", .8]})
def cuffs(B, ids, levels=(0, 1, 2, 3), Y=(.24, .30, .36, .45, .60, .80, 1.0, 1.15)):
    """How wide trousers are round the left leg (from the middle of the leg): front, outer side, back, inner side at real heights. For boots that are worn over them."""
    for id in ids:
        for q in levels:
            m = PARTS[id](B, q)[0]; t = m.bvh(); row = []
            for y in Y:
                c = np.mean(np.array(B.leg(max(y, .28), 0, 16)), axis=0); c = V3(c[0], y, c[2]); R = []
                for a in (0, .5, 1, 1.5): d = V3(math.sin(a * pi), 0, math.cos(a * pi)); h = t.ray_cast(Vector(c + d * .8), Vector(-d), .8); R.append(.8 - h[3] if h[0] is not None else 0)
                row.append(f"{y:.2f}: " + " ".join(f"{r:.3f}" for r in R))
            print(f"{id:16s} L{q} lowest {min(p[1] for p in m.v):.2f} | " + " | ".join(row), flush=True)
if __name__ == "__main__":
    import base, importlib; a = sys.argv[sys.argv.index("--") + 1:]
    if a[:1] == ["cuffs"]: importlib.import_module("clothes_bottoms"); cuffs(base.load(), [n for n in PARTS if n.startswith("bottom:")] if len(a) < 2 else a[1].split(","))
    else: print("use headgear_all.py look")
