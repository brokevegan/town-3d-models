# All shoes (ids: PARTS2.shoes in js/cast2/parts.js).
#   python design/blender/any.py --online design/blender/people/build.py clothes_shoes
#   python design/blender/any.py --online design/blender/people/headgear_all.py look NAME shoes:boots,shoes:heels near=feet who=woman,man turn=40,90,200 (pictures without the app)
# How a shoe is made here (class Shoe, always the left one; .both() makes the pair):
#   th  direction round the sole: 0 heel, pi/2 outer side, pi toe.   v  0 edge of the sole … 1 throat (the line round the ankle) … 2 top of the shaft
#   s.P(th, v), s.on(th, v) -> point, normal: everything that lies on the shoe (laces, straps, seams, studs) is placed with these two.
#   s.shell(rows)  the upper;  s.plate(rings) the sole;  s.heel(…) a heel block;  s.band(…) a strap;  bare(…) the piece of foot an open shoe shows
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from clothes import *
from headgear_all import slim, count, BUDGET, leaf
from math import pi
TAU = 2 * pi
TOE = {"round": [(0, 0), (.015, .052), (.05, .092), (.13, .122), (.28, .120), (.44, .128), (.60, .156), (.73, .164), (.84, .150), (.92, .117), (.975, .064), (1, 0)],
       "almond": [(0, 0), (.015, .050), (.05, .087), (.13, .114), (.28, .108), (.44, .116), (.60, .146), (.73, .152), (.84, .132), (.92, .098), (.975, .052), (1, 0)],
       "slim": [(0, 0), (.015, .044), (.05, .073), (.13, .092), (.28, .080), (.44, .094), (.60, .134), (.73, .142), (.84, .120), (.92, .083), (.975, .042), (1, 0)],
       "foot": [(0, 0), (.015, .050), (.05, .086), (.13, .112), (.28, .106), (.44, .120), (.60, .160), (.73, .170), (.84, .160), (.92, .130), (.975, .074), (1, 0)]}
def shaft_w(p): return foot_w(p) if p[1] < .28 else wmix(foot_w(p), leg_w(p[1]), smooth(.28, .62, p[1]))
class Shoe:
    def __init__(s, B, q, shape="round", z=(-.285, .650), wide=1.0, heel=0.0, toe=.030, base=.085, n=None):
        s.B, s.q, s.t, s.z0, s.z1, s.k, s.h, s.toe, s.y0, s.m = B, q, table(TOE[shape]), z[0], z[1], wide, heel, toe, base, Mesh(); s.n = n or [28, 16][q]; s.T = [TAU * i / s.n for i in range(s.n)]; s.top = s.shaft = None; s.boxy, s.wr = .10, None; s._l = {}
    def lift(s, z): return s.h * smooth(.30, -.14, z) + s.toe * smooth(.42, .72, z)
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
        c1 = b + o * .012 + V3(0, max(lerp(.36 * dy, s.boxy, w), .012), -.006 * (u < .05)); c2 = t + (b - t) * V3(.30, 0, .30) + o * .010 - V3(0, .32 * dy * (1 - w) + (.055 * w if s.shaft else 0), 0); k = 1 - v; return s.at(*(k ** 3 * b + 3 * k * k * v * c1 + 3 * k * v * v * c2 + v ** 3 * t))
    def leg(s, k, th):
        """Point of shaft ring k."""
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
    def shell(s, rows, slot="shoes", tone=1.0, skip=None, reg=None, T=None):
        """The upper: rings at the heights `rows` (the same value twice: a crisp edge). slot, tone, skip: functions (th, v)."""
        T = T or s.T; closed = T is s.T; R = [s.m.ring([s.P(t, v) for t in T], None) for v in rows]; f = lambda x: x if callable(x) else (lambda a, b: x); slot, tone = f(slot), f(tone); n = len(T)
        for k, (a, b) in enumerate(zip(R, R[1:])):
            if rows[k] == rows[k + 1]: continue
            for i in range(n if closed else n - 1):
                j = (i + 1) % n; t = T[i] + ((T[j] - T[i]) % TAU) / 2; v = (rows[k] + rows[k + 1]) / 2
                if not (skip and skip(t, v)): s.m.face((a[i], a[j], b[j], b[i]), slot=slot(t, v), tone=tone(t, v), reg=reg(v) if reg else "shoe")
        return R
    def rim(s, ring_, lip=.014, deep=.07, slot="shoes", inside="shoes", up_=.006, reg="shoe", dark=.42):
        """Turns the top edge inwards, so that the material has a thickness, and closes the view into the shoe."""
        P = [s.m.v[i] for i in ring_]; c = np.mean(P, axis=0); d = [unit((c - p) * V3(1, 0, 1)) for p in P]; m = s.m; a = m.ring([p + V3(0, up_, 0) + x * lip * .4 for p, x in zip(P, d)], None); b = m.ring([p + x * lip for p, x in zip(P, d)], None); e = m.ring([p + x * lip * 1.15 - V3(0, deep, 0) for p, x in zip(P, d)], None)
        m.bridge(ring_, a, slot=slot, reg=reg); m.bridge(a, b, slot=slot, reg=reg, tone=.92); m.bridge(b, e, slot=inside, reg=reg, tone=dark)
    def plate(s, rings, slot="sole", tone=1.0, shape=None, cap=.7, top=None):
        """The sole: rings (height, how far out[, slot, tone]) from below to above. shape(th, k): extra offset (tread). top: slot of a closed upper side."""
        R = [s.m.ring([s.at(x, r[0] if not callable(r[0]) else r[0](z), z) for th in s.T for u, x, z in [s.edge(th, r[1] + (shape(th, k) if shape else 0))]], None) for k, r in enumerate(rings)]
        if cap: s.m.cap(R[0], slot=rings[0][2] if len(rings[0]) > 2 else slot, reg="shoe", tone=cap)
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
        ribbon(s.m, P, N, w, slot, reg="shoe", h=h, tone=tone); return P, N
    def seam(s, path, r=.0045, slot="shoes", tone=.82, h=.001, seg=3): tube([s.on(t, v, h)[0] for t, v in path], r, seg, m=s.m, slot=slot, reg="shoe", tone=tone, caps=(False, False))
    def buckle(s, p, n, along, w, slot="metal"):
        """A small frame with a pin, lying on a strap; along: direction of the strap."""
        x = unit(along - n * np.dot(along, n)); y = np.cross(n, x); q4 = [p + (x * a * .75 + y * b) * w * .62 + n * .013 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]; tube(q4, .0055, 4, m=s.m, slot=slot, reg="shoe", caps=(False, False), up=n); tube([p - x * w * .46 + n * .014, p + x * w * .5 + n * .016], .004, 4, m=s.m, slot=slot, reg="shoe", up=n)
    def laces(s, V, a=.30, slot="white", eyes="metal", bow=True, r=(.0110, .0052)):
        """Crossed laces over the tongue between the eyelet rows th = pi ± a at the heights V, with a bow at the top."""
        m = s.m; A = lambda v: a(v) if callable(a) else a; E = {sg: [s.on(pi + sg * A(v), v, .006) for v in V] for sg in (1, -1)}
        for k in range(len(V) - 1):
            for sg in (1, -1): p, q_ = E[sg][k][0], E[-sg][k + 1][0]; c = s.on(pi, (V[k] + V[k + 1]) / 2, .016 + .004 * sg)[0]; tube(spline([p, c, q_], 5 if s.q == 0 else 3), r, 4 if s.q == 0 else 3, m=m, slot=slot, reg="shoe", caps=(False, False))
        if s.q: return
        for sg in (1, -1):
            for p, n in E[sg]: x = unit(np.cross(V3(0, 1, .2), n)); y = np.cross(n, x); m.face(m.ring([p - n * .003 + (x * math.cos(t) + y * math.sin(t)) * .015 for t in [TAU * i / 6 for i in range(6)]], None), slot=eyes, reg="shoe")
        if bow:
            k, n = s.on(pi, V[-1] - .01, .024); x = V3(1, 0, 0); u = unit(np.cross(n, x)); u = u if u[1] > 0 else -u; ball(k, (.017, .013, .014), 6, 4, m=m, slot=slot, reg="shoe")
            for sg in (1, -1): tube([k + x * sg * a_ + u * b_ + n * c_ for a_, b_, c_ in ((0, 0, 0), (.040, .020, .012), (.084, .004, .012), (.086, -.026, .014), (.046, -.014, .012), (.004, 0, .004))], r, 4, m=m, slot=slot, reg="shoe", caps=(False, False)); tube([k + x * sg * a_ + u * b_ + n * c_ for a_, b_, c_ in ((0, 0, 0), (.022, -.035, .014), (.050, -.088, .018))], (r[0] * .8, r[1]), 4, m=m, slot=slot, reg="shoe")
    def done(s, meta=None, skin=None):
        q = s.q; s.m.weigh(shaft_w)
        if skin: s.m.add(skin)
        return s.m
def bare(B, up_, narrow=1.0, n=(420, 150), q=0, keep=None, ankle=.44):
    """The piece of the left foot that an open shoe shows: standing up_(z) higher, the ankle stays where it is. It reaches a little under the skin of the leg, so no gap can open."""
    m = Mesh(); at = {}; Z = .363
    for f, z in zip(B.F, B.zone):
        c = np.mean([B.V[i] for i in f], axis=0)
        if c[0] < 0 or not (z == "foot" or z == "shinB" and c[1] < ankle) or (keep and not keep(c)): continue
        g = []
        for i in f:
            if i not in at: p = B.V[i]; k = lerp(narrow, 1, smooth(.10, .34, p[1])); x = foot_x(p[2]); r, nn, *_ = B.near(p, ("footL", "legL", "toeL")); at[i] = m.vert(V3(x + (p[0] - x) * k, p[1] + up_(p[2]) * max(0, 1 - max(0, p[1]) / Z), p[2]) - nn * .004 * smooth(.30, .37, p[1]), B.W[i])
            g.append(at[i])
        m.face(g, slot="skin", reg="shoe")
    return slim(m, n[q]) if count(m) > n[q] else m
SHOES = {}
def shoe(*names):
    """fn(B, q, id) -> (left shoe, meta) for q 0 and 1; the levels 2 and 3 are the same shape with fewer triangles."""
    def deco(fn):
        for n in names:
            def go(B, q, n=n):
                m, meta = fn(B, min(q, 1), n); b = BUDGET["shoes"][q] // 2
                if q < 2 and count(m) > b: print(f"  shoes:{n} level {q}: {2 * count(m)} triangles, budget {2 * b}")
                if q: m = slim(m, b)
                return m.both(), dict(uv=lambda p, a, fc: (p[2] + .3 * p[0], p[1]), noao=q > 1, meta={"hide": ["foot"], **meta})
            PARTS["shoes:" + n] = go; OWNER["shoes:" + n] = fn.__module__; SHOES[n] = go
        return fn
    return deco
def top_(*rows): t = table(rows); return lambda u: tuple(t(u))
THROAT = top_((0, 0, .300, -.268), (.05, .052, .300, -.255), (.13, .094, .300, -.205), (.28, .118, .302, -.090), (.45, .112, .310, .020), (.62, .088, .330, .115), (.80, .052, .345, .182), (1, 0, .350, .208))
near_ = lambda a, b: abs((a - b + pi) % TAU - pi)
leg_reg = lambda v: "legL" if v > 1.12 else "shoe"

# ---------- high shoes ----------
@shoe("ankleboots")
def ankleboots(B, q, id):
    """A slim leather ankle boot with elastic at the sides, a pull tab and a stacked heel."""
    s = Shoe(B, q, "almond", (-.268, .662), 1.03, heel=.060, base=.036); s.boxy = .088; s.top = THROAT; s.shaft = [(.44, .034), (.55, .034), (.66, .038)]; s.wr = lambda t, v: .007 * gauss(v - 1.02, .10) * smooth(1.2, .4, near_(t, pi)) - .006 * gauss(v - .84, .07) * smooth(1.1, .3, near_(t, pi))
    s.plate([(.000, -.014), (.005, -.002), (.005, -.002), (.020, .008), (.020, .008), (.030, .009), (.036, .002, "sole", .9), (.038, -.012)] if not q else [(0, -.010), (.006, .006), (.006, .006), (.030, .008), (.036, -.012)]); s.heel(-.045, .90)
    gus = lambda t, v: min(near_(t, pi / 2 + .12), near_(t, -pi / 2 - .12)) < .34 and v > .70; rows = [0, .10, .24, .40, .56, .70, .84, .92, 1.0, 1.18, 1.40, 1.64, 1.86, 1.86, 2.0] if not q else [0, .25, .5, .70, 1.0, 1.4, 1.7, 2.0]
    R = s.shell(rows, slot=lambda t, v: "dark" if gus(t, v) and v < 1.86 else "shoes", tone=lambda t, v: 1.0 if v < 1.86 else .93, reg=leg_reg); s.rim(R[-1], reg="legL")
    if not q:
        for c in (pi / 2 + .12, -pi / 2 - .12): s.seam([(c - .36, 1.86), (c - .36, 1.3), (c - .35, .92), (c - .22, .70), (c, .66), (c + .22, .70), (c + .35, .92), (c + .36, 1.3), (c + .36, 1.86)], .0050, tone=.9)
        s.seam([(pi - 1.02, .10), (pi - .95, .34), (pi - .60, .52), (pi, .56), (pi + .60, .52), (pi + .95, .34), (pi + 1.02, .10)], .0040, tone=.80); s.seam([(0, .06), (0, .5), (0, 1.0), (0, 1.5)], .0045, tone=.85)
        p, n = s.on(0, 1.70, .004); L = [p + n * a + V3(0, b, 0) for a, b in ((0, 0), (.014, .05), (.020, .10), (.004, .125), (-.012, .09), (-.012, .03))]; ribbon(s.m, L, [unit(V3(0, .1, -1))] * 2 + [unit(V3(0, .5, -1)), V3(0, 1, 0), V3(0, .2, 1), V3(0, 0, 1)], .046, "dark", reg="legL", h=.005)
    return s.done(), dict(mats={"shoes": ["leather", .42], "dark": ["rib", .92], "sole": ["wood", .7]})
if __name__ == "__main__": print("use headgear_all.py look")
