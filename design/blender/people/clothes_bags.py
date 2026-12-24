# All bags (ids: PARTS2.bag in js/cast2/parts.js).
#   python design/blender/any.py --online design/blender/people/build.py clothes_bags
#   python design/blender/any.py --online design/blender/people/headgear_all.py look NAME bag:backpack,bag:tote near=torso who=woman,man turn=30,150,-90 pose=idle@0
# How a bag is made here:
#   pillow(…)   a soft or stiff case (rounded square section, full or flat), standing upright round its middle, turned by a frame (x, y, z axes)
#   loop(…)     a strap pulled tight round the trunk in any plane (belts, shoulder straps): a convex line `off` outside the skin, thick towards the body,
#               so that it lies on a shirt as well as on a jacket without a gap
#   Held        bags in the hand: modelled hanging from the fist of the left hand and turned so that they hang upright in the clip "idle"
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from clothes import *
from body import torso_w
from headgear_all import slim, count, BUDGET, leaf, orient, over, clear, FAR
from math import pi
TAU = 2 * pi
OFF = .098      # outside of straps and belts: over a jacket; their inner side reaches down to a shirt
BAGS = {}
def bag(*names):
    """fn(B, q, id) -> (mesh, meta) for q 0 and 1; the levels 2 and 3 are the same shape with fewer triangles."""
    def deco(fn):
        for n in names:
            def go(B, q, n=n):
                FAR[0] = max(0, q - 1); m, meta = fn(B, min(q, 1), n); FAR[0] = 0; b = BUDGET["bag"][q]
                if q < 2 and count(m) > b: print(f"  bag:{n} level {q}: {count(m)} triangles, budget {b}")
                m = orient(m)
                if q: m = orient(slim(m, b))
                if n in ("backpack", "shoulder", "postbag", "beltbag", "toolbelt"): m = over(B, q, m, ((.056, .054, .058, .044) if n[-4:] == "belt" or n[:4] == "belt" else (.044, .054, .056, .044))[q], least=.055 if not q else .03 if q < 2 else -1.0)      # measured with: headgear_all.py tops (hoodie and knitwear are thicker than the shirt)
                return m, dict(uv=lambda p, a, c: (p[0] * .8 + p[2] * .8, p[1]), noao=q > 1, meta=meta)
            PARTS["bag:" + n] = go; OWNER["bag:" + n] = fn.__module__; BAGS[n] = go
        return fn
    return deco
def sgn(x, p): return math.copysign(abs(x) ** p, x)
class Case:
    """A bag body: point(a, v) with a round it (0 = its left side, pi/2 = front) and v from -1 (bottom) to 1 (top)."""
    def __init__(s, c, size, axes=None, square=4.0, ends=5.0, full=.12, taper=0.0, sag=0.0, round_top=0.0):
        s.c, s.h, s.p, s.e, s.full, s.tp, s.sag, s.rt = np.array(c, float), [x / 2 for x in size], square, ends, full, taper, sag, round_top; s.x, s.y, s.z = axes or (V3(1, 0, 0), V3(0, 1, 0), V3(0, 0, 1))
    def local(s, a, v):
        hx, hy, hz = s.h; w = max(0, 1 - abs(v) ** s.e) ** (1 / s.e); x = sgn(math.cos(a), 2 / s.p); z = sgn(math.sin(a), 2 / s.p); k = 1 + s.full * (1 - v * v) - s.full * .5; ww = 1 - s.tp * (v + 1) / 2; lx = hx * x * w * ww * (1 + s.full * .25 * (1 - v * v)); lz = hz * z * w * k * (1 + s.full * (1 - x * x) * .8) * (1 - s.sag * v)
        return lx, hy * v - s.rt * smooth(.2, 1, v) * (lx / hx) ** 2 * hy, lz
    def P(s, a, v): x, y, z = s.local(a, v); return s.c + s.x * x + s.y * y + s.z * z
    def on(s, a, v, h=0.0):
        p = s.P(a, v); t1, t2 = s.P(a + .03, v) - s.P(a - .03, v), s.P(a, min(.995, v + .03)) - s.P(a, max(-.995, v - .03)); n = np.cross(t2, t1); n = unit(n) if np.linalg.norm(n) > 1e-9 else s.y; n = n if np.dot(n, p - s.c) > 0 else -n; return p + n * h, n
    def front(s, x, y, h=0.0, side=1):
        """Point on the front (side 1) or the back (-1) at x, y in units of the half sizes."""
        lo, hi = 0.0, pi
        for _ in range(24): m = (lo + hi) / 2; lo, hi = (m, hi) if s.local(m, y)[0] / s.h[0] > x else (lo, m)
        p, n = s.on(side * (lo + hi) / 2, y, 0); return p + n * h, n
    def mesh(s, m, n, rows, w, slot="bag", tone=1.0, reg="torso", slots=None, a0=None):
        A = a0 or [TAU * (i + .5) / n for i in range(n)]; n = len(A); R = [m.ring([s.P(a, v) for a in A], w) for v in rows]
        for k, (a, b) in enumerate(zip(R, R[1:])):
            for i in range(n):
                j = (i + 1) % n; mid = A[i] + ((A[j] - A[i]) % TAU) / 2; sl = slots(mid, (rows[k] + rows[k + 1]) / 2) if slots else (slot, tone); m.face((a[i], a[j], b[j], b[i])[::-1], slot=sl[0], tone=sl[1], reg=reg)
        m.face(R[0], slot=slot, tone=tone * .8, reg=reg); m.face(R[-1][::-1], slot=slot, tone=tone, reg=reg); return R
def path_on(case, pts, n, h=0.0, side=1):
    """A line on the front of a case through points (x, y)."""
    L = spline([V3(a, b, 0) for a, b in pts], n); X = [case.front(p[0], p[1], h, side) for p in L]; return [p for p, _ in X], [k for _, k in X]
def cord(m, P, r, w, slot="dark", seg=4, tone=1.0, caps=True): tube(P, r, seg, m=m, w=w, slot=slot, reg="torso", tone=tone, caps=(caps, caps))
def clasp(m, p, n, up_, size, w, slot="gold", h=.014):
    """A small plate, a rounded square."""
    y = unit(up_ - n * np.dot(up_, n)); x = np.cross(y, n); q = lambda k, z: m.ring([p + x * size[0] / 2 * sgn(math.cos(a), .5) * k + y * size[1] / 2 * sgn(math.sin(a), .5) * k + n * z for a in [TAU * (i + .5) / 8 for i in range(8)]], w); a, b, c = q(1, -.004), q(1, h * .7), q(.84, h); m.bridge(a, b, slot=slot, reg="torso"); m.bridge(b, c, slot=slot, reg="torso"); m.face(m.ring([m.v[i] for i in c], w), slot=slot, reg="torso")
def frame_buckle(m, p, n, along, w_, w, slot="metal", r=.0095):
    x = unit(along - n * np.dot(along, n)); y = np.cross(n, x); tube([p + (x * a * .8 + y * b) * w_ * .62 + n * .012 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))], r, 4, m=m, slot=slot, reg="torso", caps=(False, False), up=n, w=w); tube([p - x * w_ * .5 + n * .016, p + x * w_ * .5 + n * .020], r * .7, 4, m=m, slot=slot, reg="torso", up=n, w=w)
TRUNK = ("torso", "neck", "legL", "legR", "clavL", "clavR")
def loop(B, c, u, off, n, regs=("torso", "neck", "legL", "legR"), v=V3(0, 0, 1), reach=2.2, hull=True):
    """A tight strap round the trunk in the plane through c spanned by u and v. -> n points, outward normals (direction u first, then v)."""
    t = B.tree(regs)[0]; Q = []; v = unit(v - u * np.dot(u, v))
    for i in range(72):
        a = TAU * i / 72; d = u * math.cos(a) + v * math.sin(a); x = t.ray_cast(Vector(c + d * reach), Vector(-d), reach); Q.append((reach - x[3] if x[0] is not None else .15) + off)
    X = np.array([[r * math.cos(TAU * i / 72), r * math.sin(TAU * i / 72)] for i, r in enumerate(Q)])
    if hull:
        H = []; o = sorted(map(tuple, X)); cr = lambda o_, a, b: (a[0] - o_[0]) * (b[1] - o_[1]) - (a[1] - o_[1]) * (b[0] - o_[0])
        for seq in (o, o[::-1]):
            h = []
            for p in seq:
                while len(h) > 1 and cr(h[-2], h[-1], p) <= 0: h.pop()
                h.append(p)
            H += h[:-1]
        X = np.array(H)
    C = np.vstack([X, X[:1]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; i0 = int(np.argmax(X[:, 0])); s0 = L[i0]; S = [(s0 + L[-1] * k / n) % L[-1] for k in range(n)]; Y = np.array([[np.interp(x, L, C[:, 0]), np.interp(x, L, C[:, 1])] for x in S]); Y = (np.roll(Y, 1, 0) + 2 * Y + np.roll(Y, -1, 0)) / 4; T = np.roll(Y, -1, 0) - np.roll(Y, 1, 0); N = np.column_stack([T[:, 1], -T[:, 0]]); N /= np.linalg.norm(N, axis=1)[:, None]
    return [c + u * a + v * b for a, b in Y], [u * a + v * b for a, b in N]
def strap(m, P, N, w, thick, slot, wts, closed=False, tone=1.0, edge=.010, all_=False):
    """A strap: outside along P, `thick` towards the body, soft edges. From afar a flat band."""
    n = len(P); R = []; flat = FAR[0] and thick > .03
    for i in range(n):
        t = unit((P[(i + 1) % n] - P[i - 1]) if closed else (P[min(i + 1, n - 1)] - P[max(i - 1, 0)])); s_ = unit(np.cross(t, N[i])); a = w(i / (n - 1)) if callable(w) else w; q = [P[i] - s_ * a / 2 - N[i] * thick, P[i] - s_ * a / 2 - N[i] * edge, P[i] - s_ * (a / 2 - edge), P[i] + s_ * (a / 2 - edge), P[i] + s_ * a / 2 - N[i] * edge, P[i] + s_ * a / 2 - N[i] * thick]; q = [P[i] - s_ * a / 2 - N[i] * .034, P[i], P[i] + s_ * a / 2 - N[i] * .034] if flat else q; R.append(m.ring(q, [wts(x) for x in q] if callable(wts) else wts))
    for i in range(n if closed else n - 1): m.bridge(R[i], R[(i + 1) % n], closed=all_ and not flat, slot=slot, reg="torso", tone=tone)
    return R
tw_ = lambda p: torso_w(p[1], p[0])
def back_z(B, x, y, side=-1):
    h = B.tree(("torso", "neck"))[0].ray_cast(Vector((x, y, 3 * side)), Vector((0, 0, -side))); return float(h[0][2]) if h[0] is not None else .3 * side

# ---------- on the back ----------
@bag("backpack")
def backpack(B, q, id):
    """A day pack: round-topped main bag with a zip over it, front pocket, two side pockets, padded straps, loop."""
    m = Mesh(); y0, y1 = up(3.42), up(4.86); hy = (y1 - y0) / 2; za, zb = back_z(B, .0, lerp(y0, y1, .25)) - .085, back_z(B, .0, lerp(y0, y1, .80)) - .085; Y = unit(V3(0, (y1 - y0) * .55, zb - za)); Z = np.cross(V3(1, 0, 0), Y); Z = Z if Z[2] < 0 else -Z; X = np.cross(Y, Z); w = wmix(W(chest=1), W(spine=1), .30); dz = .36
    mid = V3(0, (y0 + y1) / 2, (za + zb) / 2) + Z * dz / 2; c = Case(mid, (.86, 2 * hy, dz), (X, Y, Z), 3.6, 3.4, .16, taper=.14, sag=.10, round_top=.16); n = [20, 14][q]; c.mesh(m, n, [-.985, -.93, -.78, -.5, -.15, .2, .52, .78, .93, .985] if not q else [-.97, -.75, 0, .6, .88, .98], w, slots=lambda a, v: ("bag2", 1.0) if v < -.76 else ("bag", 1.0))
    pk = Case(mid - Y * hy * .36 + Z * (dz * .5 + .035), (.66, hy * .98, .20), (X, Y, Z), 3.6, 3.4, .16, round_top=.10); pk.mesh(m, [16, 10][q], [-.97, -.86, -.4, .3, .82, .98] if not q else [-.96, -.6, .5, .96], w, slots=lambda a, v: ("bag", .97))
    for s in (1, -1): sp = Case(mid - Y * hy * .52 + X * s * .425 + Z * .01, (.15, hy * .74, .25), (X, Y, Z), 3.0, 4.0, .12); sp.mesh(m, [12, 8][q], [-.95, -.6, .2, .92, .99] if not q else [-.95, .3, .98], w, slots=lambda a, v: ("bag2", 1.05) if v > .90 and not q else ("bag2", 1.0))
    # straps: from the top of the pack over the shoulder, down the chest, under the arm and back to the bottom
    for s in (1, -1):
        L = [V3(.20, up(4.72), back_z(B, .20, up(4.72)) - .05), V3(.27, up(4.88), -.20), V3(.315, up(4.93), .0), V3(.35, up(4.70), .26), V3(.40, up(4.38), .32), V3(.46, up(4.08), .28), V3(.56, up(3.86), .08), V3(.50, up(3.66), -.14), V3(.36, up(3.52), -.30)]; P = []; N = []
        for p in spline(L, [18, 11][q]): a, nn, *_ = B.near(p, ("torso", "neck")); P.append(a + nn * OFF); N.append(nn)
        for _ in range(3): P = [P[0]] + [(P[i - 1] + 2 * P[i] + P[i + 1]) / 4 for i in range(1, len(P) - 1)] + [P[-1]]; N = [N[0]] + [unit(N[i - 1] + 2 * N[i] + N[i + 1]) for i in range(1, len(N) - 1)] + [N[-1]]
        M_ = V3(s, 1, 1); wd = lambda t: lerp(.155, .062, smooth(.52, .66, t)); P, N = [p * M_ for p in P], [k * M_ for k in N]; strap(m, P, N, wd, .062, "bag2", tw_, tone=1.0)
        if not q:
            i = 11; frame_buckle(m, P[i], N[i], P[i + 1] - P[i], .080, tw_(P[i]), "black"); strap(m, [p + k * .006 for p, k in zip(P[2:11], N[2:11])], N[2:11], .080, .010, "bag", tw_, tone=.92, edge=.003)
            X_ = P[11]; d = V3(0, -1, 0); cord(m, [X_ + N[11] * .01, X_ + d * .10 + N[11] * .015, X_ + d * .20 + N[11] * .012], .010, tw_(X_), "bag2")
    if not q:
        Pz, Nz = path_on(c, [(-.90, -.05), (-.90, .45), (-.70, .82), (0, .93), (.70, .82), (.90, .45), (.90, -.05)], 17, .003); cord(m, Pz, .011, w, "dark"); Pz, _ = path_on(pk, [(-.97, .60), (-.60, .66), (0, .68), (.60, .66), (.97, .60)], 13, .003); cord(m, Pz, .010, w, "dark"); p, k = pk.front(.62, .655, .008); tube([p, p - Y * .07 + k * .012], .010, 4, m=m, slot="metal", reg="torso", w=w)
        p, k = pk.front(-.46, -.34, 0); clasp(m, p, k, Y, (.17, .12), w, "leather", .010); p2 = [c.P(pi / 2 + pi, .90), c.P(pi / 2 + pi, .985) + Y * .10, c.P(pi / 2 + pi, .985) + Y * .115 + Z * .07, c.c + Y * hy * .97 + Z * .06]; tube([mid + Y * hy * .93 - Z * .10 + X * -.09, mid + Y * (hy + .09) - Z * .10 + X * -.06, mid + Y * (hy + .09) - Z * .10 + X * .06, mid + Y * hy * .93 - Z * .10 + X * .09], (.020, .011), 6, m=m, slot="bag2", reg="torso", w=w)
        Ps, Ns = path_on(c, [(x, .36) for x in (-.66, -.33, 0, .33, .66)], 5, .012); strap(m, Ps, Ns, .058, .014, "bag2", w, edge=.004)
        for i in (0, 1, 2, 3, 4): strap(m, [Ps[i] + Y * .036 - Ns[i] * .008, Ps[i] + Y * .030 + Ns[i] * .008, Ps[i] - Y * .030 + Ns[i] * .008, Ps[i] - Y * .036 - Ns[i] * .008], [Ns[i]] * 4, .022, .006, "bag", w, edge=.002)
    return m, dict(mats={"bag": ["canvas", .80], "bag2": ["canvas", .86], "dark": ["plain", .7], "black": ["plain", .45]})

# ---------- across the body ----------
@bag("shoulder", "postbag")
def across(B, q, id):
    """A bag at the right hip on a strap over the left shoulder: small in leather with a clasp, or the big bag of the post with an envelope on its flap and letters in it."""
    post = id == "postbag"; m = Mesh(); a = V3(.330, up(4.86), 0); b = V3(-.62, up(3.42), 0); u = unit(b - a); c0 = (a + b) / 2 + V3(0, 0, -.03); P, N = loop(B, c0, u, OFF - .010, [40, 22][q], regs=("torso", "neck")); slot = "bag2"
    tilt = .42 if post else .36; out = V3(-math.cos(tilt), 0, -math.sin(tilt)); fwd = V3(-math.sin(tilt), 0, math.cos(tilt)); size = (.86, .58, .25) if post else (.62, .44, .19); yb = up(3.40) - size[1] / 2 - (.10 if post else .12); t = B.tree(("torso", "legR"))[0]; best = 0
    for y in (yb - .2, yb, yb + .2):
        o = V3(0, y, -.06); x = t.ray_cast(Vector(o + out * 2), Vector(-out)); best = max(best, 2 - x[3] if x[0] is not None else 0)
    cc = V3(0, yb, -.06) + out * (best + .075 + size[2] / 2); w = wmix(W(hips=1), W(legR=1), .12); ax = (fwd, V3(0, 1, 0), out); c = Case(cc, size, ax, 4.6 if not post else 5, 4.5, .14, sag=.18, taper=.04); c.mesh(m, [20, 12][q], [-.985, -.9, -.6, 0, .6, .92, .985] if not q else [-.97, -.6, .6, .97], w, slots=lambda t_, v: ("bag2", 1.0) if abs(math.cos(t_)) > .86 else ("bag", 1.0))
    # flap: over the top and down the front
    fl = .12 if post else -.02; ks = [8, 4][q]; nx = [9, 5][q]; G = []
    for j in range(ks + 1):
        k = j / ks; row = []
        for i in range(nx):
            x = lerp(-1.0, 1.0, i / (nx - 1)); drop = .16 * abs(x) ** 3
            if k < .34: z = lerp(-.80, .95, k / .34); y = .985 + .07 * math.sin(pi * min(1, k / .34)) - .12 * abs(x) ** 4; p = c.c + ax[0] * x * size[0] / 2 * lerp(.86, .92, k / .34) + ax[1] * size[1] / 2 * y + ax[2] * z * size[2] / 2
            else: y = lerp(.94, fl + drop, (k - .34) / .66); p, _ = c.front(x * .96, y, .018); p = p + ax[0] * x * .006
            row.append(p)
        G.append(m.ring(row, w))
    for g, h in zip(G, G[1:]): m.bridge(h, g, closed=False, slot="bag", reg="torso", tone=1.06)
    e = [m.v[i] for i in ([g[0] for g in G[:-1]] + G[-1] + [g[-1] for g in G[:-1]][::-1])]; cord(m, [p + ax[2] * -.004 for p in e], .010, w, "bag2", 4 if not q else 3)
    # strap: the loop, opened where the bag hangs
    tb = [c.P(0, .93), c.P(pi, .93)]; i0 = 0; n = len(P); k = [4, 2][q]; S_ = [P[i % n] for i in range(k, n - k + 1)]; Sn = [N[i % n] for i in range(k, n - k + 1)]
    f, g = (tb[0], tb[1]) if np.linalg.norm(S_[0] - tb[0]) < np.linalg.norm(S_[0] - tb[1]) else (tb[1], tb[0]); f1, g1 = f + V3(0, .05, 0), g + V3(0, .05, 0); o2 = unit(out + V3(0, .25, 0)); Sn = [o2, o2, unit(Sn[0] + 2 * o2), unit(Sn[0] + o2)] + Sn[1:-1] + [unit(Sn[-1] + o2), unit(Sn[-1] + 2 * o2), o2, o2]; S_ = [f - V3(0, .05, 0)] + clear(B, q, [f1, (f1 + S_[0]) / 2] + S_ + [(g1 + S_[-1]) / 2, g1], .046) + [g - V3(0, .05, 0)]
    for _ in range([10, 4][q]):      # it leaves the hip in a soft bow, without a kink above the bag
        S_ = S_[:2] + [(S_[i - 1] + 2 * S_[i] + S_[i + 1]) / 4 for i in range(2, len(S_) - 2)] + S_[-2:]; Sn = Sn[:2] + [unit(Sn[i - 1] + 2 * Sn[i] + Sn[i + 1]) for i in range(2, len(Sn) - 2)] + Sn[-2:]
    S_ = S_[:1] + clear(B, q, S_[1:-1], .046) + S_[-1:]; wS = lambda p: wmix(torso_w(p[1], p[0]), w, smooth(up(3.62), up(3.36), p[1]) * smooth(.1, -.3, p[0])); strap(m, S_, Sn, .105 if post else .080, .050, "bag2", wS, edge=.008, all_=True)
    if not q:
        j = len(S_) // 2 + 7; frame_buckle(m, S_[j], Sn[j], S_[j + 1] - S_[j], .095 if post else .074, tw_(S_[j]))
        for p in tb: clasp(m, p + V3(0, -.03, 0) + unit((p - c.c) * V3(1, 0, 1)) * .008, unit((p - c.c) * V3(1, 0, 1)), V3(0, 1, 0), (.07, .09), w, "metal", .012)
        if post:
            p, nn = c.front(0, .50, .022); y = unit(V3(0, 1, 0) - nn * nn[1]); x = np.cross(y, nn); pl = lambda s_, z: m.ring([p + x * a_ * .150 * s_ + y * b_ * .096 * s_ + nn * z for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))], w); r0, r1 = pl(1, -.02), pl(1, .010); m.bridge(r0, r1, slot="white", reg="torso", tone=.85); m.face(m.ring([m.v[i] for i in r1], w), slot="white", reg="torso")
            tube([p + x * -.142 + y * .088 + nn * .012, p + y * -.012 + nn * .013, p + x * .142 + y * .088 + nn * .012], .007, 4, m=m, slot="bag2", reg="torso", w=w, tone=.7)
            for dx, dy, wd, sl, rot in ((-.17, .10, .22, "white", .10), (.05, .13, .24, "cream", -.07), (.20, .08, .20, "white", .05)): b_ = V3(0, 1, 0) * math.cos(rot) + ax[0] * math.sin(rot); a_ = np.cross(b_, out); q_ = c.c + ax[1] * size[1] / 2 + ax[0] * dx - out * (.05 + .02 * dx); f = [m.ring([q_ + a_ * wd / 2 * i_ + b_ * h_ + out * z for i_, h_ in ((-1, -.05), (1, -.05), (1, dy), (-1, dy))], w) for z in (.006, -.006)]; m.face(f[0], slot=sl, reg="torso"); m.face(f[1][::-1], slot=sl, reg="torso", tone=.9); m.bridge(f[1], f[0], slot=sl, reg="torso", tone=.85)
        else: p, nn = c.front(0, .06, .020); clasp(m, p, nn, V3(0, 1, 0), (.085, .115), w, "gold", .018); Ps, Ns = path_on(c, [(-.86, .80), (-.80, .25), (-.45, .06), (0, .04), (.45, .06), (.80, .25), (.86, .80)], 15, .026); cord(m, Ps, .0045, w, "bag2", 3, .8)
    return m, dict(mats={"bag": ["canvas", .78] if post else ["leather", .50], "bag2": ["leather", .55]})

# ---------- round the waist ----------
def belt(m, B, q, y, w, slot, thick=.060):
    P, N = loop(B, V3(0, up(y), -.02), V3(1, 0, 0), OFF + .006, [36, 20][q]); R = strap(m, P, N, w, thick, slot, tw_, closed=True, edge=.008); return P, N
def at_belt(P, N, a):
    """Point and normal of a belt in direction a (0 ahead, + = the figure's left)."""
    i = max(range(len(P)), key=lambda i: math.cos(math.atan2(P[i][0], P[i][2]) - a)); return P[i], N[i], P[(i + 1) % len(P)] - P[i - 1]
@bag("beltbag")
def beltbag(B, q, id):
    """A belt with a soft bag in front: zip, second pocket, plastic buckle at the back."""
    m = Mesh(); P, N = belt(m, B, q, 3.44, .085, "bag2"); p, n, t = at_belt(P, N, -.10); t = unit(t) * (1 if t[0] > 0 else -1); w = tw_(V3(0, p[1], p[2])); Y = V3(0, 1, 0); cc = p + n * .075 - Y * .060; c = Case(cc, (.62, .33, .21), (t, Y, n), 3.4, 3.2, .20, taper=-.06, round_top=.05); c.mesh(m, [20, 12][q], [-.98, -.88, -.6, -.1, .4, .76, .93, .985] if not q else [-.96, -.6, .4, .96], w)
    pk = Case(cc - Y * .040 + n * .085, (.46, .20, .095), (t, Y, n), 3.4, 3.2, .20, round_top=.05); pk.mesh(m, [16, 10][q], [-.97, -.8, 0, .75, .97] if not q else [-.95, 0, .95], w, slots=lambda a, v: ("bag", .96))
    if not q:
        L, _ = path_on(c, [(-.92, .30), (-.60, .60), (0, .68), (.60, .60), (.92, .30)], 15, .002); cord(m, L, .012, w, "dark"); L, _ = path_on(pk, [(-.80, .50), (0, .66), (.80, .50)], 9, .002); cord(m, L, .009, w, "dark")
        for a, y, k in ((.86, .36, c), (-.72, .53, pk)): p1, n1 = k.front(a, y, .010); tube([p1, p1 - Y * .055 + n1 * .014], .010, 4, m=m, slot="gold", reg="torso", w=w)
        for s in (1, -1): a = c.P(0 if s > 0 else pi, .1); tube([a + n * -.02, a + t * s * .085 - n * .075 + Y * .03], (.050, .014), 6, m=m, slot="bag2", reg="torso", w=w, up=V3(0, 0, 1))
        p2, n2, t2 = at_belt(P, N, pi); clasp(m, p2, n2, Y, (.15, .105), tw_(p2), "black", .024)
    return m, dict(mats={"bag": ["canvas", .74], "bag2": ["canvas", .8], "black": ["plain", .45], "dark": ["plain", .7]})
@bag("toolbelt")
def toolbelt(B, q, id):
    """A wide leather belt with a brass buckle, two open pouches, a hammer in its loop, screwdriver, pliers and pencil."""
    m = Mesh(); P, N = belt(m, B, q, 3.42, .125, "bag"); Y = V3(0, 1, 0); p, n, t = at_belt(P, N, 0); frame_buckle(m, p, n, t, .150, tw_(p), "gold", .013)
    for a, size, big in ((.86, (.34, .40, .17), 0), (-.90, (.44, .46, .19), 1)):
        p, n, t = at_belt(P, N, a); n = unit(n * V3(1, 0, 1)); t = unit(np.cross(Y, n)); w = wmix(W(hips=1), W(**{"legL" if a > 0 else "legR": 1}), .18); cc = p + n * (size[2] / 2 + .005) - Y * (size[1] / 2 - .03); c = Case(cc, size, (t, Y, n), 3.6, 5.0, .16, taper=-.05); k = [16, 10][q]; rows = [-.985, -.9, -.6, 0, .6, .90] if not q else [-.96, -.5, .4, .90]; A = [TAU * (i + .5) / k for i in range(k)]; R = [m.ring([c.P(x, v) for x in A], w) for v in rows]
        for g, h in zip(R, R[1:]): m.bridge(h, g, slot="bag", reg="torso")
        m.face(R[0], slot="bag", tone=.8, reg="torso"); inn = m.ring([c.c + (m.v[i] - c.c) * V3(.90, 1, .90) for i in R[-1]], w); low = m.ring([c.c + (m.v[i] - c.c) * V3(.86, .35, .86) for i in R[-1]], w); m.bridge(inn, R[-1], slot="bag2", reg="torso"); m.bridge(low, inn, slot="bag2", tone=.6, reg="torso"); m.face(low[::-1], slot="bag2", tone=.45, reg="torso")
        if not q:
            f = Case(cc - Y * size[1] * .16 + n * size[2] * .46, (size[0] * .74, size[1] * .56, .085), (t, Y, n), 3.6, 5, .14); f.mesh(m, 12, [-.97, -.8, .1, .95], w, slots=lambda a_, v: ("bag", .92))
            for x in (-.80, .80): pp, nn = f.front(x, .72, .004); ball(pp, (.014,) * 3, 5, 3, m=m, slot="gold", reg="torso", w=w)
        top = cc + Y * size[1] * .45; H = lambda x, z, y0, y1, r, sl, seg=6, tn=1.0: tube([top + t * x + n * z + Y * y0, top + t * x * 1.12 + n * z + Y * y1], r, [seg, 4][q], m=m, slot=sl, reg="torso", w=w, tone=tn)
        if big: H(-.10, .0, -.16, .10, .022, "metal", 6); H(-.10, .0, .10, .27, lambda x: .036 - .010 * abs(x - .5), "yellow", 7); H(.08, .02, -.16, .20, .013, "red", 6); H(.12, -.02, -.16, .16, .016, "wood", 6)
        else: H(.02, .0, -.16, .15, .024, "blue", 6); H(-.07, .01, -.16, .17, .022, "blue", 6)
    # the hammer hangs behind on the right
    p, n, t = at_belt(P, N, -2.05); n = unit(n * V3(1, 0, 1)); t = unit(np.cross(Y, n)); w = wmix(W(hips=1), W(legR=1), .18); o = p + n * .058; tube([o + Y * .10, o - Y * .20 + n * .014, o - Y * .46 + n * .062], lambda k: (.026 + .006 * k, .020 + .004 * k), [8, 5][q], m=m, slot="wood", reg="torso", w=w); tube([o + Y * .115 - t * .085, o + Y * .115 + t * .02], .040, [8, 5][q], m=m, slot="steel", reg="torso", w=w)
    tube([o + Y * .115 + t * .02, o + Y * .12 + t * .08, o + Y * .085 + t * .15], lambda k: (.034 - .022 * k, .030), [6, 4][q], m=m, slot="steel", reg="torso", w=w); strap(m, [o + t * .055 - n * .05 - Y * .03, o + t * .050 + n * .010 - Y * .03, o + n * .034 - Y * .03, o - t * .050 + n * .010 - Y * .03, o - t * .055 - n * .05 - Y * .03], [t, unit(t + n), n, unit(n - t), -t], .060, .010, "bag2", w, edge=.003)
    return m, dict(mats={"bag": ["leather", .55], "bag2": ["leather", .6], "yellow": ["plain", .4], "red": ["plain", .4]})

# ---------- in the hand ----------
class Held:
    """Frame for a bag in the left hand: 0 = middle of the closed fingers, x outwards from the leg, y up, z ahead, upright in the clip `idle`.
    Levels 2 and 3 are fixed to the hand. At levels 0 and 1 figure.js hangs the bag up by itself: it takes the line from the highest eighth of the points to the lowest eighth, measured
    along (1, -1, 0) in the pose the people are built in, for the plumb line, and turns that upright the shortest way. So there the bag is built with its up along (-1, 1, 0) and turned
    round that line until it looks ahead in `idle`, and put() moves its points sideways, the lower the more, until those two eighths lie exactly above each other."""
    GRIP = (.300, 0, .085)      # along the fingers, to the thumb, out of the palm
    def __init__(s, lean=.05):
        import rig, clips; L, hp, _ = rig.solve(clips.CLIPS["idle"]["fn"](0.0)); G, X = rig.fk(L, hp); R = G["handL"]; a = lean; T = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); s.R = R.T @ (T if FAR[0] else s.plumb(R).T); s.o = J["handL"] + ARM_DIR * s.GRIP[0] - unit(V3(1, 1, 0)) * s.GRIP[2]
    def plumb(s, R):
        """The shortest turn that takes the up of the bag, as the hand holds it, to the real up."""
        v = R @ unit(V3(-1, 1, 0)); a = np.cross(v, V3(0, 1, 0)); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + K + K @ K / (1 + v[1])
    def put(s, m):
        if not FAR[0]:
            for _ in range(3): P = np.array(m.v); i = np.argsort(-P[:, 1]); n = len(i) // 8; a, b = P[i[:n]].mean(axis=0), P[i[-n:]].mean(axis=0); d = (a - b) / (a[1] - b[1]); m.v = [p - V3(d[0], 0, d[2]) * p[1] for p in P]
        m.v = [s.o + s.R @ p for p in m.v]; m.w = [W(handL=1)] * len(m.v); return m
def handle(m, z, y, top, r, slot, q, x=0.0, flat=1.0, w=1.0, n=(13, 7), out=.045):
    """A handle from (z, y) over the fist (height `top`) to (-z, y); behind the fist it bends round the hip by `out`."""
    P = spline([V3(x, y, z), V3(x, lerp(y, top, .55), z * .86), V3(x, top - .012, z * .34 * w), V3(x, top, 0), V3(x + out * .4, top - .012, -z * .34 * w), V3(x + out, lerp(y, top, .55), -z * .86), V3(x + out * .2, y, -z)], n[q]); tube(P, r if isinstance(r, tuple) else (r, r * flat), [6, 4][q], m=m, slot=slot, reg="torso", up=V3(1, 0, 0)); return P
AX = (V3(0, 0, -1), V3(0, 1, 0), V3(1, 0, 0))      # a case with its front turned outwards
@bag("tote")
def tote(B, q, id):
    """A cloth bag: two long handles, a turned hem, soft folds, a heart printed on it."""
    m = Mesh(); H = Held(.10); c = Case((.02, -.98, 0), (.80, .92, .16), AX, 3.0, 9.0, .30, taper=-.04, sag=.45); n = [24, 12][q]; A = [TAU * (i + .5) / n for i in range(n)]; fold = lambda a, v: .014 * math.sin(5 * a + 2 * v) * (1 - .4 * v); rows = [-.985, -.94, -.7, -.3, .1, .5, .80, .80, .96] if not q else [-.97, -.6, .2, .96]; R = []
    for k, v in enumerate(rows): R.append(m.ring([(lambda p, nn: p + nn * (fold(a, v) + (.006 if k > 6 else 0)))(*c.on(a, v)) for a in A], None))
    for k, (a, b) in enumerate(zip(R, R[1:])):
        if rows[k] != rows[k + 1]: m.bridge(b, a, slot="bag", reg="torso", tone=1.0 if k < 6 else .94)
    m.face(R[0], slot="bag", tone=.8, reg="torso"); inn = m.ring([c.c + (m.v[i] - c.c) * V3(.82, 1, .985) for i in R[-1]], None); low = m.ring([c.c + (m.v[i] - c.c) * V3(.70, .2, .95) for i in R[-1]], None); m.bridge(inn, R[-1], slot="bag", reg="torso", tone=.95); m.bridge(low, inn, slot="bag2", tone=.75, reg="torso"); m.face(low[::-1], slot="bag2", tone=.5, reg="torso")
    for x in (.075, -.060):
        handle(m, .20, -.62, .010, (.026, .008), "bag", q, x=x * .55 + .01, w=.8)
        if not q:
            for z in (.20, -.20): p = V3(x * 1.12 + .02 + (.018 if x > 0 else -.018), -.66, z); o = V3(1 if x > 0 else -1, 0, 0); strap(m, [p + V3(0, .10, 0) - o * .01, p, p - V3(0, .10, 0) + o * .004], [o] * 3, .060, .014, "bag", None, edge=.003, tone=.96)
    if not q:      # heart
        L = []
        for i in range(16): a = TAU * i / 16; hx, hy = 16 * math.sin(a) ** 3, 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a); L.append(c.front(hx / 16 * .30, -.12 + hy / 16 * .26, .018)[0] + V3(fold(pi / 2, 0) * .5, 0, 0))
        k = m.vert(np.mean(L, axis=0) + V3(.004, 0, 0)); r = m.ring(L, None); [m.face((r[(i + 1) % 16], r[i], k), slot="acc", reg="torso") for i in range(16)]
    return H.put(m), dict(mats={"bag": ["canvas", .92], "bag2": ["canvas", .92], "acc": ["cotton", .85]})
@bag("handbag")
def handbag(B, q, id):
    """A small leather bag: rounded flap with a round clasp, stitched edge, stiff handle on rings, feet."""
    m = Mesh(); H = Held(.10); c = Case((.03, -.62, 0), (.64, .50, .24), AX, 3.2, 3.6, .16, taper=.16, sag=.28); c.mesh(m, [22, 12][q], [-.985, -.92, -.72, -.35, .1, .5, .8, .94, .985] if not q else [-.97, -.7, 0, .7, .97], None); ks, nx = [9, 4][q], [11, 5][q]; G = []
    for j in range(ks + 1):
        k = j / ks; row = []
        for i in range(nx):
            x = lerp(-1, 1, i / (nx - 1)); low = lerp(-.10, .62, abs(x) ** 2.4); y = lerp(1, low, smooth(.0, 1, (k - .28) / .72)) if k > .28 else 1.0
            if k <= .28: p = c.c + V3(lerp(-.055, .055, k / .28), .25 + .012 * math.sin(pi * k / .28) - .03 * abs(x) ** 4, x * -.225)
            else: p, _ = c.front(x * .94, min(.965, y), .016)
            row.append(p)
        G.append(m.ring(row, None))
    for a, b in zip(G, G[1:]): m.bridge(b, a, closed=False, slot="bag", reg="torso", tone=1.05)
    cord(m, [m.v[g[0]] for g in G[2 if not q else 1:-1]] + [m.v[i] for i in G[-1]] + [m.v[g[-1]] for g in G[2 if not q else 1:-1]][::-1], .009, None, "bag2", 4 if not q else 3); p, nn = c.front(0, -.04, .020); clasp(m, p, nn, V3(0, 1, 0), (.090, .090), None, "gold", .022); handle(m, .175, -.36, .004, (.022, .020), "bag2", q)
    if not q:
        for z in (.175, -.175): tube([V3(.0, -.355, z) + V3(0, .034 * math.cos(a), .034 * math.sin(a)) for a in [TAU * i / 8 for i in range(9)]], .008, 4, m=m, slot="gold", reg="torso", caps=(False, False), up=V3(1, 0, 0)); clasp(m, V3(.085, -.42, z), unit(V3(1, .25, 0)), V3(0, 1, 0), (.050, .075), None, "bag2", .010)
        for z in (.2, -.2):
            for x in (.07, -.05): ball((x + .02, -.872, z), (.018, .014, .018), 6, 3, m=m, slot="gold", reg="torso")
    return H.put(m), dict(mats={"bag": ["leather", .38], "bag2": ["leather", .42]})
@bag("briefcase")
def briefcase(B, q, id):
    """A leather case: gusset, wide flap with two straps and locks, stiff handle on a plate."""
    m = Mesh(); H = Held(.09); c = Case((.03, -.47, 0), (1.00, .68, .22), AX, 7.0, 9.0, .06, sag=.10); c.mesh(m, [20, 12][q], [-.985, -.93, -.5, 0, .5, .93, .985] if not q else [-.97, 0, .97], None, slots=lambda a, v: ("bag2", .95) if abs(math.cos(a)) > .92 else ("bag", 1.0)); ks, nx = [8, 4][q], [9, 5][q]; G = []
    for j in range(ks + 1):
        k = j / ks; row = []
        for i in range(nx):
            x = lerp(-1, 1, i / (nx - 1)); low = -.12 + .12 * abs(x) ** 5
            if k <= .30: p = c.c + V3(lerp(-.112, .112, k / .30), .342 + .010 * math.sin(pi * k / .30) - .02 * abs(x) ** 6, x * -.480)
            else: p, _ = c.front(x * .975, lerp(.95, low, (k - .30) / .70), .015); p = p - V3(0, 0, x * .008)
            row.append(p)
        G.append(m.ring(row, None))
    for a, b in zip(G, G[1:]): m.bridge(b, a, closed=False, slot="bag", reg="torso", tone=1.06)
    cord(m, [m.v[g[0]] for g in G[:-1]] + [m.v[i] for i in G[-1]] + [m.v[g[-1]] for g in G[:-1]][::-1], .008, None, "bag2", 4 if not q else 3); handle(m, .150, -.13, .004, (.026, .022), "bag2", q, w=1.35)
    if not q:
        for z in (.150, -.150): clasp(m, V3(.03, -.118, z), V3(0, 1, 0), V3(0, 0, 1), (.070, .060), None, "metal", .014)
    for x in (.52, -.52):
        L, Nn = path_on(c, [(x, .92), (x, .4), (x, -.05), (x, -.38)], [6, 3][q], .026); strap(m, L, Nn, .070, .014, "bag2", None, edge=.004); p, nn = c.front(x, -.16, .030); clasp(m, p, nn, V3(0, 1, 0), (.095, .090), None, "gold", .016)
    return H.put(m), dict(mats={"bag": ["leather", .42], "bag2": ["leather", .48]})
@bag("basket")
def basket(B, q, id):
    """A shopping basket of willow with an arched handle, woven rows, a braided rim, apples, bread and greens."""
    m = Mesh(); H = Held(.19); cy, hh = -.98, .46; n = [28, 14][q]; A = [TAU * i / n for i in range(n)]; shape = lambda k: (lerp(.165, .235, k ** .8), lerp(.29, .395, k ** .8)); cx = .08
    def ring_(k, d=0.0, wv=0.0): a, b = shape(k); return [V3(cx + (a + d + wv * (1 if i % 2 else -1)) * math.cos(t), cy + hh * k, (b + d + wv * (1 if i % 2 else -1)) * math.sin(t)) for i, t in enumerate(A)]
    rows = [(0, 0, 0)] + [(k / 9, .010 * (1 if k % 2 else -.2), .010 * (1 if k % 2 else -1)) for k in range(1, 9)] + [(1, 0, 0)] if not q else [(0, 0, 0), (.5, .008, 0), (1, 0, 0)]; R = [m.ring(ring_(*r), None) for r in rows]; m.face(R[0], slot="bag", tone=.7, reg="torso")
    for i, (a, b) in enumerate(zip(R, R[1:])): m.bridge(b, a, slot="bag", reg="torso", tone=1.0 if i % 2 else .88)
    rim_ = ring_(1.0, .006); N_ = n * (2 if not q else 1); a, b = shape(1.0); L = [V3(cx + (a + .010 + .010 * math.cos(9 * t)) * math.cos(t), cy + hh + .012 * math.sin(9 * t), (b + .010 + .010 * math.cos(9 * t)) * math.sin(t)) for t in [TAU * i / N_ for i in range(N_ + 1)]]; tube(L, .026, [5, 4][q], m=m, slot="bag2", reg="torso", caps=(False, False), up=V3(0, 1, 0)); fl = m.ring(ring_(.70, -.02), None); m.face(fl[::-1], slot="dark", reg="torso", tone=.8)
    P = spline([V3(cx, cy + hh * .55, .375), V3(cx, cy + hh + .10, .392), V3(cx * .8, cy + hh + .34, .290), V3(cx * .3, -.035, .115), V3(0, .004, 0), V3(cx * .3 + .035, -.035, -.115), V3(cx * .8 + .045, cy + hh + .34, -.290), V3(cx, cy + hh + .10, -.392), V3(cx, cy + hh * .55, -.375)], [21, 9][q]); tube(P, lambda t: (.027, .020 + .002 * math.sin(60 * t)), [6, 4][q], m=m, slot="bag2", reg="torso", up=V3(1, 0, 0))
    y = cy + hh
    for x, h, z, r, sl in ((.10, .02, .17, .088, "red"), (.00, .03, .02, .085, "red"), (.17, .025, .02, .082, "yellow")): ball((cx - .06 + x, y + h, z), (r, r * .92, r), [10, 6][q], [6, 4][q], m=m, slot=sl, reg="torso")
    tube(spline([V3(cx - .05, y - .08, -.10), V3(cx - .02, y + .10, -.17), V3(cx + .02, y + .27, -.24)], [5, 3][q]), lambda t: (.058 - .018 * t * t, .052 - .016 * t * t), [8, 5][q], m=m, slot="wood", reg="torso", tone=1.15)
    if not q:
        for i in range(6): a = -.6 + .28 * i; leaf(m, spline([V3(cx + .10, y - .03, -.10), V3(cx + .12 + .05 * math.sin(a), y + .10, -.12 + .07 * math.cos(3 * a)), V3(cx + .15 + .12 * math.sin(a), y + .17 + .03 * math.cos(5 * a), -.11 + .12 * math.cos(2.3 * a))], 4), lambda t: .012 + .040 * math.sin(pi * min(1, .15 + .8 * t)), lambda t: .008, 4, slot="green", reg="torso", w=None, up=V3(0, 0, 1))
        for x, h, z in ((.04, .115, .17), (-.06, .118, .02)): tube([V3(cx + x, y + h - .02, z), V3(cx + x + .012, y + h + .035, z + .006)], .006, 4, m=m, slot="wood", reg="torso", tone=.6)
    return H.put(m), dict(mats={"bag": ["straw", .84], "bag2": ["straw", .78], "red": ["plain", .3], "yellow": ["plain", .35], "wood": ["suede", .8], "green": ["plain", .6]})
if __name__ == "__main__": print("use headgear_all.py look")
