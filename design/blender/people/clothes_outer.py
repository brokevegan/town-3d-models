# Jackets, coats, vests, aprons (ids: PARTS2.jacket in js/cast2/parts.js) and what is worn round the neck (PARTS2.neck).
#   python design/blender/any.py --online design/blender/people/build.py clothes_outer
#   python design/blender/any.py --online design/blender/people/clothes_outer.py look NAME jacket:coat,neck:scarf near=body|torso|legs who=woman,man turn=30,150 pose=idle@0
#   python design/blender/any.py --online design/blender/people/clothes_outer.py check jacket: neck:        (triangles, what comes through a jacket)
# How a jacket is made here:
#   Shell      the cloth round trunk and arms: rows from the hem to the neck, each with its own distance from the body; `front` says where the two front
#              edges run (0 = closed); below the hips the cloth hangs from the hip line (flare, waves) and follows the legs like a skirt.
#              Every point knows its row, so edges, bands, lapels and collars are sewn exactly to the cloth.
#   details    are laid on the finished cloth with s.on(t, y): lapel, collar, stand, band, patch (pockets), stud (buttons), belt
# t = direction round the body (0 ahead, + = the figure's left), y = pattern height (core.py).
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from clothes import *
from body import torso_w, leg_w
pi, TAU = math.pi, 2 * math.pi
BUDGET = {"jacket": (3600, 1000, 360, 200), "neck": (600, 250, 80, 0)}
HIP = 3.10                                     # below this height coats hang freely
MORE = (0, 0, .030, .036)                      # large triangles cut corners: from afar everything lies further out
LEAST = (.044, .048, .080, .092)               # nothing of a jacket comes closer to the skin than this (a shirt keeps .018, .024, .046, .058)
SIDE = lambda t: abs((t + pi) % TAU - pi)
count = lambda m: sum(len(f) - 2 for f in m.f)
def wrap(t): return (t + pi) % TAU - pi
def skirt_w(p):
    """Cloth that hangs over both legs: each side goes with its leg, the middle with both."""
    y = dn(p[1]); k = smooth(3.30, 2.55, y) * .93; s = smooth(-.24, .24, p[0]); w = W(hips=1 - k)
    for b, v in (("L", s), ("R", 1 - s)): w = w + wmix(W(**{"leg" + b: 1}), W(**{"shin" + b: 1}), .9 * smooth(1.90, 1.38, y)) * v * k
    return w
def coat_w(B):
    def f(p):
        y = dn(p[1]); a = B.weights(p, SKIN) if y > 2.95 else None; b = skirt_w(p) if y < 3.25 else None; return a if b is None else b if a is None else wmix(b, a, smooth(2.95, 3.25, y))
    return f

class Shell:
    """rows: [(pattern height, distance or fn(t))] from the hem up; the heights 4.30, 4.52, 4.72 (the armhole) must be among them.
    neck: [(height over the foot of the neck, distance or fn(t))]. front(y): how far the front edges stand from the middle (0 = closed, a pair = left and right); neck rows ask for y 4.85 and more.
    arms: [(distance along the arm, distance off it or fn(angle))], None = no sleeves. flare(t): how much wider the skirt gets per unit below the hips; wave: (how deep, how many) folds at the hem.
    hole(k, s): for vests, moves the points of the armhole. disp(t, y) / adisp(d, a): relief added to the finished cloth."""
    def __init__(s, B, q, rows, front, neck, arms=None, drape=.85, flare=None, wave=None, disp=None, adisp=None, relax=4, least=None, shoulder=None, slot="jacket", hole=None, more=True, hold=None):
        s.B, s.q, s.drape, s.flare, s.wave, s._r = B, q, drape, flare, wave, {}; add = MORE[q] if more else 0; F_ = lambda v: v if callable(v) else (lambda t: v); m = Mesh()
        TL = [90, 60, None, "L", "R", None, -60, -90, -120, -150, 180, 150, 120] if q < 2 else [90, 45, "L", "R", -45, -90, -135, 180, 135]; n = len(TL); iL = TL.index("L"); iR = iL + 1; i0, i1 = 0, TL.index(-90); R, Y = [], []
        for k, (y, off) in enumerate(list(rows) + [(("n", h), o) for h, o in neck]):
            nk = isinstance(y, tuple); yy = 4.85 + max(0, y[1]) if nk else y; off = F_(off); P = (lambda t: B.neck(t, y[1], off(t) + add)) if nk else (lambda t: s.at(t, y, off(t) + add)); g = front(yy) if front else 0; g = g if isinstance(g, tuple) else (g, -g)
            def edge(x):
                t = 0
                for _ in range(14): p = P(t); r = math.hypot(p[0], p[2] - P(pi / 2)[2]); t = math.asin(max(-.96, min(.96, x / r)))
                return t
            tg = lambda *a: np.concatenate([[yy + 1], a, np.zeros(NB - 1 - len(a))]); eL, eR = (edge(g[0]), edge(g[1])) if g != (0, 0) and g != (0, -0.0) else (0, 0); row = [None] * n; hem_, nk_ = float(k == 0), float(nk and y == ("n", neck[-1][0]))
            for i, a in enumerate(TL):
                if a == "R" and eL == eR: row[i] = row[iL]; continue
                t = eL if a == "L" else eR if a == "R" else (math.radians(60) + eL) / 2 if a is None and i < 5 else (math.radians(-60) + eR) / 2 if a is None else math.radians(a)
                row[i] = m.vert(P(t), tg(float(a == "L" and eL != eR), float(a == "R" and eL != eR), hem_, nk_, 0, 0, float(eL == eR and a == "L")))
            R.append(row); Y.append(yy if not nk else 9)
        hk = [k for k in range(len(Y) - 1) if Y[k] >= 4.29 and Y[k + 1] <= 4.73]
        for k in range(len(R) - 1):
            for i in range(n):
                if i == iL or (k in hk and i in (n - 1, 0, i1 - 1, i1)): continue
                j = (i + 1) % n; m.face((R[k][i], R[k][j], R[k + 1][j], R[k + 1][i]), slot=slot, reg="skirt" if (Y[k] + Y[k + 1]) / 2 < HIP - .02 else "torso")
        lo, mi, hi = R[hk[0]], R[hk[0] + 1], R[hk[1] + 1]; L_ = [hi[0], hi[1], mi[1], lo[1], lo[0], lo[-1], mi[-1], hi[-1]]; a, b, c = i1, i1 - 1, i1 + 1; R_ = [hi[a], hi[b], mi[b], lo[b], lo[a], lo[c], mi[c], hi[c]]
        if shoulder: # vests: where the armhole runs. shoulder(k) -> (along the shoulder outwards, up) for its eight points: top, top front, front, low front, bottom, low back, back, top back
            for sg, loop in ((1, L_), (-1, R_)):
                for k_, i in enumerate(loop): dx, dy, dz = shoulder(k_); p = m.v[i] + V3(sg * dx, dy, dz); a_, nn, d, _ = B.near(p, ("torso", "neck", "clavL", "clavR")); m.v[i] = a_ + nn * max(d, .06 + add)
        s.hole = {"L": L_, "R": R_}
        if arms:
            for sd, prev in (("L", L_), ("R", R_)):
                mm = V3(1 if sd == "L" else -1, 1, 1)
                for k, (d, o) in enumerate(arms): P = B.arm(d, 0); O = SH + ARM_DIR * ua(d); r = m.ring([(p + unit(p - O) * (F_(o)(pi / 4 * i) + add * .6)) * mm for i, p in enumerate(P)], np.concatenate([[d + 1, 0, 0, 0, 0, 1, float(k == len(arms) - 1)], np.zeros(NB - 7)])); m.bridge(*((r, prev) if sd == "L" else (prev, r)), slot=slot, reg="arm" + sd if k else "torso"); prev = r
        if q == 0: m = m.subdiv()
        T = np.array(m.w); s.m = m
        if q < 2 and relax: m.relax(relax if q == 0 else 1, .5, lambda p: abs(p[0]) < .95 and 4.12 < dn(p[1]) < ((5.1 if q == 0 else 4.8) if abs(p[0]) > .10 else 4.7))
        s.y, s.L, s.R, s.hemv, s.nk, s.arm, s.cuff, s.mid = T[:, 0] - 1, T[:, 1] > .7, T[:, 2] > .7, T[:, 3] > .7, T[:, 4] > .7, T[:, 5] > .5, T[:, 6] > .7, T[:, 7] > .9
        if disp or adisp:
            N = m.normals() if len(m.f) else []; m.orient(); N = m.normals()
            for i, p in enumerate(m.v):
                if s.arm[i]:
                    if adisp: x = p * V3(1 if p[0] > 0 else -1, 1, 1) - SH; m.v[i] = p + N[i] * adisp(s.y[i], math.atan2(x[2], np.dot(x, V3(1, 1, 0) / math.sqrt(2))))
                elif disp: m.v[i] = p + N[i] * disp(math.atan2(p[0], p[2] + .02), s.y[i])
        B.lift(m, (least or LEAST)[q], only=lambda p: dn(p[1]) > 2.5); s.w = coat_w(B); m.weigh(s.w); s.weights_even(); m.orient(); s.tree(); s.n0 = len(m.v)
    def weights_even(s): s.m.even_weights(1) if s.q == 0 else None
    # ---- sections
    def radii(s, y):
        if y not in s._r:
            B = s.B; b = max(y, HIP); P = B.hang(b, 0, 1.0 if y < HIP + .15 else s.drape, 36); z = lerp(.03, -.05, smooth(4.6, 4.9, b)); o = V3(0, up(b), z); R = np.array([np.linalg.norm(p - o) for p in P])
            if b < 4.25: R = (np.roll(R, 1) + 2 * R + np.roll(R, -1)) / 4; R = (np.roll(R, 1) + 2 * R + np.roll(R, -1)) / 4
            s._r[y] = (z, R)
        return s._r[y]
    def at(s, t, y, off=0.0):
        z, R = s.radii(y); a = ((pi / 2 - t) / TAU * 36) % 36; i = int(a); r = lerp(R[i % 36], R[(i + 1) % 36], a - i); u = max(0, up(HIP) - up(y))
        if u: r += (s.flare(t) if s.flare else .04) * u + (s.wave[0] * min(1, u / 1.2) * math.cos(s.wave[1] * t + (s.wave[2] if len(s.wave) > 2 else 0)) if s.wave else 0)
        return V3(math.sin(t) * (r + off), up(y), z + math.cos(t) * (r + off))
    # ---- places on the finished cloth
    def tree(s): s.t = s.m.bvh(); s.tr = [f for f, _ in s.m.tris()]; s.N = s.m.normals(); s.X = np.array(s.m.v)
    def _n(s, h):
        f = list(s.tr[h[2]]); p = np.array(h[0]); w = 1 / (np.linalg.norm(s.X[f] - p, axis=1) + 1e-4); return unit((s.N[f] * w[:, None]).sum(axis=0))
    def on(s, t, y, h=0.0):
        """The cloth at direction t and pattern height y, h above it. -> point, normal"""
        o = V3(0, up(y), .0); d = V3(math.sin(t), 0, math.cos(t)); x = s.t.ray_cast(Vector(o), Vector(d), 1.6)
        if x[0] is None: x = s.t.find_nearest(Vector(s.at(t, y, .07)))
        n = s._n(x); return np.array(x[0]) + n * h, n
    def on_x(s, x, y, h=0.0):
        """The cloth in front at x to the side, real height y."""
        k = s.t.ray_cast(Vector((x, y, 2)), Vector((0, 0, -1)), 2.2); k = k if k[0] is not None else s.t.find_nearest(Vector((x, y, .35))); n = s._n(k); n = n if n[2] > -.2 else V3(0, 0, 1); return np.array(k[0]) + n * h, n
    def rest(s, p, gap):
        """p, but at least gap above the cloth."""
        k = s.t.find_nearest(Vector(p)); a = np.array(k[0]); n = s._n(k); d = np.dot(p - a, n); return p if d > gap and np.linalg.norm(p - a) > gap else a + n * gap
    def chain(s, which, y0=-9, y1=99):
        """Points of a border from below to above: L / R = front edges."""
        k = [i for i in range(s.n0) if (s.L if which == "L" else s.R)[i] and y0 <= s.y[i] <= y1]; k.sort(key=lambda i: s.X[i][1]); return [s.X[i] for i in k], [s.N[i] for i in k], [s.y[i] for i in k]
    def ws(s, P): return [s.w(p) for p in P]
    def grid(s, G, slot="jacket", tone=1.0, reg="torso", w=None, tones=None, closed=False):
        R = [s.m.ring(r, w(r) if w else s.ws(r)) for r in G]
        for k, (a, b) in enumerate(zip(R, R[1:])): s.m.bridge(a, b, closed=closed, slot=slot[k] if isinstance(slot, list) else slot, reg=reg, tone=tones[k] if tones else tone)
        return R
    # ---- pieces
    def strip(s, P, N, w, h=.010, slot="jacket", tone=1.0, reg="torso", closed=False, soft=False, shift=0.0, wts=None):
        """A band along P (on the cloth, normals N): flat with edges, or soft (rounded). shift: moves it to its own side by a share of its width."""
        n = len(P); G = []
        for i in range(n):
            a, b = (P[(i - 1) % n], P[(i + 1) % n]) if closed else (P[max(i - 1, 0)], P[min(i + 1, n - 1)]); x = unit(np.cross(unit(b - a), N[i])); w_ = w(i / (n - 1)) if callable(w) else w; c = P[i] + x * shift * w_; G.append([c + x * u * w_ / 2 + N[i] * h * v for u, v in (((-1, -.3), (-.86, .8), (0, 1.1), (.86, .8), (1, -.3)) if soft else ((-1, -.3), (-.94, 1), (.94, 1), (1, -.3)))])
        if closed: G.append(G[0])
        s.grid(G, slot, tone, reg, wts); return G
    def stud(s, p, n, r=.024, slot="button", h=.014, k=7, w=None):
        x = unit(np.cross(V3(0, 1, 0), n)); y = np.cross(n, x); w = w if w is not None else s.w(p); R = [s.m.ring([p + (x * math.cos(a) + y * math.sin(a)) * q * r + n * v for a in [TAU * i / k for i in range(k)]], w) for q, v in (((1, -.004), (1, h * .7), (.62, h)) if s.q == 0 else ((1, 0), (.8, h)))]
        for a, b in zip(R, R[1:]): s.m.bridge(a, b, slot=slot, reg="torso")
        s.m.face(s.m.ring([s.m.v[i] for i in R[-1]], w), slot=slot, reg="torso", tone=.94)
    def patch(s, t, y, wd, hg, slot="jacket", tone=1.03, h=.014, n=(4, 3), shape=None, h2=None, reg="torso"):
        """A piece sewn on: pocket, flap, label. Its middle at (t, y), wd wide, hg high (real units). shape(a, b) -> (a, b): outline, a and b from -1 to 1; h2(a, b): how far it stands off."""
        r0 = math.hypot(*(s.on(t, y)[0][[0, 2]])); Y = up(y); G = []; A = lambda k, m: [-1] + [lerp(-.93, .93, i / k) for i in range(k + 1)] + [1]
        for j, b in enumerate(A(n[1], 0)):
            row = []
            for i, a in enumerate(A(n[0], 0)):
                a_, b_ = shape(a, b) if shape else (a, b); p, nn = s.on(t + a_ * wd / 2 / r0, dn(Y + b_ * hg / 2)); rim = i in (0, n[0] + 2) or j in (0, n[1] + 2); row.append(p + nn * (-.004 if rim else (h2(a, b) if h2 else h)))
            G.append(row)
        s.grid(G, slot, tone, reg); return G
    def lapel(s, side, y0, y1, tip, bulge=.03, n=8, gap=.014, roll=.030, slot="jacket", tone=1.02, u=(0, .10, .34, .68, 1)):
        """The front edge folded over from height y0 up to y1 (the gorge). tip: (x, real height) of its point."""
        P, N, _ = s.chain(side, y0, y1); sg = 1 if side == "L" else -1; k = [round(i * (len(P) - 1) / (n - 1)) for i in range(n)] if len(P) > n else range(len(P)); P = [P[i] for i in k]; N = [N[i] for i in k]; a = V3(sg * tip[0], tip[1], 0); G = []; m_ = len(P) - 1
        for i, (p, nn) in enumerate(zip(P, N)):
            v = i / m_; o = lerp(P[0], a, v ** .92) + V3(sg, .15, 0) * bulge * math.sin(pi * min(1, v * 1.04)) ** .8; G.append([p + nn * .004 if c == 0 else (lambda x, y, h: s.on_x(x, y, h)[0])(lerp(p[0], o[0], c), lerp(p[1], o[1], c), gap + roll * math.sin(pi * min(1, c * 1.25)) ** .8 * (.35 + .65 * v) * (c < .8)) for c in u] + [s.on_x(o[0], o[1], .001)[0]])
        s.grid([list(r) for r in zip(*G)], slot, tone); return P[-1], G[-1]
    def collar(s, te, stand=(-.02, .10), off=(.080, .066), wide=(.17, .20), n=20, gap=.016, slot="jacket", tone=1.02, tipdir=(1, -.10, 0), front=1.0, thick=.018):
        """A collar folded over: from the direction te at one side round the back to the other. wide: how far it falls at the back and at its tips."""
        A = [lerp(te, TAU - te, i / n) for i in range(n + 1)]; G = []
        for t in A:
            f = min(t, TAU - t); sg = 1 if t < pi else -1; k = smooth(1.75, te, f); hh = stand[1] * lerp(1, front, k); a = s.B.neck(t, stand[0], off[0] + MORE[s.q]); b = s.B.neck(t, hh - .012, off[1] + MORE[s.q]); c = s.B.neck(t, hh, off[1] + thick * .6 + MORE[s.q]); c2 = s.B.neck(t, hh - .012, off[1] + thick * 1.3 + MORE[s.q])
            d = unit(lerp(V3(math.sin(t), -.35, math.cos(t)), V3(sg * tipdir[0], tipdir[1], tipdir[2]), k)); o = s.rest(c2 + d * lerp(wide[0], wide[1], k), gap); mid = s.rest((c2 + o) / 2 + V3(0, .012, 0), gap + .010); G.append([a, b, c, c2, mid, o, s.rest(o, .001) if s.q < 2 else o - V3(0, .012, 0)])
        s.grid([list(r) for r in zip(*G)], slot, tone, w=lambda r: [neck_w(s.B, p) for p in r]); return G
    def stand(s, te, rows, n=20, slot="jacket", tone=1.0, front=.8, tones=None):
        """A collar that stands up: rows of (height over the foot of the neck, distance, slot). front: how high it still is in front."""
        A = [lerp(te, TAU - te, i / n) for i in range(n + 1)]; G = [[s.B.neck(t, h * lerp(1, front, smooth(1.6, .2, min(t, TAU - t))) if h > 0 else h, o + MORE[s.q]) for t in A] for h, o, *_ in rows]; s.grid(G, [r[2] if len(r) > 2 else slot for r in rows[1:]], tone, tones=tones, w=lambda r: [neck_w(s.B, p) for p in r]); return G
def neck_w(B, p): return wmix(B.weights(p, ("torso", "neck")), W(chest=.8, neck=.2), .75 * smooth(4.86, 5.02, p[1]))
def ys(*a): return list(a)

# ---------- jackets ----------
def jsheet(top="jacket", arm="jsleeve", skirt="skirt"): return lambda a: arm if a[2][:3] == "arm" else skirt if a[2] == "skirt" else top if a[2] == "torso" else None
COVER = dict(hide=["chest", "belly", "hips", "uparmA", "uparmB", "forearmA"], covers=["waist", "arm"])
def opts(sheet=None, mats=None, **k): return dict(uv=cloth_uv, sheet=sheet, meta={**COVER, **k, **({"mats": mats} if mats else {})})
def bend(*pts):
    """Straight pieces with soft corners: (height, value) from below to above."""
    f = table(pts); return lambda y: float(f(y)[0])

@part("jacket:coat")
def coat(B, q):
    """A wool coat to above the knee: broad lapels, wide skirt with folds, flap pockets, two rows of nothing but three big buttons, half belt at the back, turned cuffs."""
    dist = bend((1.7, .115), (3.10, .112), (3.62, .082), (4.08, .070), (4.52, .062), (4.72, .060)); fr = bend((1.70, .20), (2.8, .085), (3.45, .045), (3.75, .055), (4.30, .125), (4.72, .175), (4.90, .20))
    Y = [1.78, 2.05, 2.40, 2.75, 3.08, 3.36, 3.62, 3.86, 4.08, 4.30, 4.52, 4.72] if q == 0 else [1.78, 2.40, 3.08, 3.62, 4.00, 4.30, 4.52, 4.72] if q == 1 else [1.78, 2.6, 3.5, 4.30, 4.52, 4.72] if q == 2 else [1.78, 3.4, 4.30, 4.52, 4.72]
    A = [(.05, .058), (.12, .050), (.45, .046), (.80, .052), (1.02, .056), (1.18, .052), (1.45, .056), (1.68, .060), (1.69, .084), (1.94, .090)] if q == 0 else [(.05, .058), (.5, .048), (1.04, .056), (1.62, .058), (1.66, .086), (1.94, .088)] if q == 1 else [(.05, .054), (1.04, .056), (1.94, .080)]
    s = Shell(B, q, [(y, (lambda t, y=y: dist(y) + .030 * smooth(1.9, 2.8, SIDE(t)) * smooth(3.9, 3.0, y))) for y in Y], fr, [(-.03, .080), (.012, .070)], A, flare=lambda t: .13 + .06 * math.cos(2 * t), wave=(.030, 6, .5))
    m = s.m
    if q < 2: m.hem(.020, .07, keep=lambda p: dn(p[1]) > 4.80)
    tip = (.445, up(4.53))
    for sd in "LR": s.lapel(sd, 3.62, 4.86, tip, bulge=.05, n=(9, 5, 3, 2)[q], u=(0, .10, .34, .68, 1) if q == 0 else (0, .3, 1))
    s.collar(.86, (-.02, .125), (.082, .068), (.17, .165), n=(22, 12, 8, 6)[q], tipdir=(1, -.02, .0))
    if q < 2:
        for sg in (1, -1):
            s.patch(sg * .80, 3.18, .34, .13, tone=1.05, h=.022, n=((4, 2), (2, 1))[q], shape=lambda a, b, sg=sg: (a, b + .10 * a * sg))
        for y in (3.60, 3.32, 3.04)[:3 if q == 0 else 0]: P, N, _ = s.chain("L", y - .2, y + .2); i = int(np.argmin([abs(dn(p[1]) - y) for p in P])); t = math.atan2(P[i][0], P[i][2]); p, n = s.on(t + .16, y, .002); s.stud(p, n, .034, "jacket2", .016, 8)
        P, N = zip(*[s.on(pi + x, 3.60, .004) for x in np.linspace(-.62, .62, 7 if q == 0 else 4)]); s.strip(list(P), list(N), .13, .016, tone=1.05)
        if q == 0:
            for x in (-.5, .5): p, n = s.on(pi + x, 3.60, .018); s.stud(p, n, .030, "jacket2", .014, 8)
            P, N = zip(*[s.on(pi, y, .002) for y in np.linspace(3.2, 1.80, 8)]); s.strip(list(P), list(N), .020, .010, tone=.72)
    return m, opts(jsheet(), {"jacket": ["wool", .92], "jacket2": ["plain", .45]})

@part("jacket:puffer")
def puffer(B, q):
    """A down jacket: thick rolls of quilting round body and sleeves, a high soft collar, a zip."""
    SE = [3.02, 3.23, 3.44, 3.65, 3.86, 4.08, 4.30, 4.52, 4.72]; S_ = lambda y: min(abs(y - e) for e in SE); base = bend((3.0, .098), (3.6, .088), (4.1, .072), (4.72, .062))
    Y = sorted(SE + [(a + b) / 2 for a, b in zip(SE[:6], SE[1:7])]) if q < 2 else [3.02, 3.44, 3.86, 4.30, 4.52, 4.72] if q == 2 else [3.02, 3.7, 4.30, 4.52, 4.72]; AE = [.12, .42, .72, 1.02, 1.32, 1.62, 1.90]
    roll = lambda x, half: max(0, 1 - (x / half - 1) ** 2) if x < half else 1
    A = [(.05, .060)] + [(d, .058) for d in sorted(AE + [(a + b) / 2 for a, b in zip(AE, AE[1:])])] + [(1.96, .040)] if q == 0 else [(.05, .068), (.27, .085), (.42, .05), (.72, .05), (.87, .088), (1.02, .05), (1.32, .05), (1.62, .05), (1.78, .084), (1.94, .05)] if q == 1 else [(.05, .075), (1.02, .080), (1.92, .070)]
    s = Shell(B, q, [(y, base(y) + (.02 if q > 1 else 0)) for y in Y], bend((3.0, .075), (4.1, .06), (4.5, .085), (4.9, .12)), [(-.03, .078), (.012, .070)], A, drape=1.0, relax=2,
              disp=(lambda t, y: .046 * roll(S_(y), .10) * (1 - .35 * smooth(4.2, 4.6, y)) * smooth(.05, .22, abs(t)) - .004 + .007 * math.sin(9 * t + 5 * y) * roll(S_(y), .1)) if q < 2 else None, adisp=(lambda d, a: .040 * roll(min(abs(d - e) for e in AE), .13) * (d < 1.9) + .006 * math.sin(3 * a + 7 * d) * (d < 1.9)) if q == 0 else None)
    m = s.m
    if q < 2: m.hem(.030, .06, keep=lambda p: dn(p[1]) > 4.80)
    R = [(-.03, .082), (.02, .098), (.075, .108), (.10, .086), (.15, .100), (.195, .092), (.205, .070), (.185, .052), (.08, .052)] if q == 0 else [(-.03, .082), (.05, .108), (.15, .100), (.20, .080), (.15, .052)] if q == 1 else [(-.03, .070), (.10, .095), (.17, .070)]
    s.stand(.42, R, (22, 12, 8, 6)[q], front=.82)
    if q < 2:
        for sd in "LR": P, N, _ = s.chain(sd, 0, 5); k = range(0, len(P), 1 if q else 2); s.strip([P[i] for i in k], [N[i] for i in k], .034, .012, "metal", tone=.9)
        if q == 0:
            for sg in (1, -1): s.patch(sg * .88, 3.34, .035, .26, "jacket2", h=.016, n=(1, 4), shape=lambda a, b, sg=sg: (a + 1.6 * b * sg, b))
    return m, opts(None, {"jacket": ["twill", .52], "jacket2": ["twill", .6]})

# ---------- round the neck ----------
NW = lambda p: W(chest=.72, neck=.28)
def nopts(mats=None, sheet=None, uv=None, **k): return dict(uv=uv or (lambda p, a, c: (math.atan2(p[0], p[2] + .01) * .25, p[1])), sheet=sheet, meta={**k, **({"mats": mats} if mats else {})})
def sheet_(m, G, w, slot="neck", tone=1.0, reg="torso", tones=None, closed=False):
    R = [m.ring(r, [w(p) for p in r]) for r in G]
    for k, (a, b) in enumerate(zip(R, R[1:])): m.bridge(a, b, closed=closed, slot=slot, reg=reg, tone=tones[k] if tones else tone)
    return R
def front_z(B, x, y, off):
    """A point in front of the chest, off outside whatever the skin does (cloth falls from the chest)."""
    z = max(float(h[0][2]) if (h := B.tree(("torso", "neck"))[0].ray_cast(Vector((x, yy, 2)), Vector((0, 0, -1))))[0] is not None else -1 for yy in (y, y + .12, y + .28)); return V3(x, y, z + off)
def tail(m, B, P, wide, thick, w, slot="neck", tones=None, tone=1.0, wave=0.0, k=3):
    """A flat end of cloth hanging along P (points of its middle line), lying in front of the body."""
    n = len(P); G = []
    for i, p in enumerate(P):
        d = unit(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]); f = unit(V3(p[0] * .9, 0, .55)); x = unit(np.cross(d, f)); f = np.cross(x, d); wd = wide(i / (n - 1)) if callable(wide) else wide; G.append([p + x * wd / 2 * u + f * (thick * h + wave * math.sin(u * 4 + i)) for u, h in [(lerp(-1, 1, j / k), .75 + .25 * math.cos(pi * (j / k - .5))) for j in range(k + 1)]] + [p + x * wd / 2 * .98 - f * thick * .1, p - x * wd / 2 * .98 - f * thick * .1])
    R = sheet_(m, G, w, slot, tone, tones=tones, closed=True); m.face(R[-1], slot=slot, reg="torso", tone=tone); return G

@part("neck:scarf")
def scarf(B, q):
    """A soft scarf wound once round the neck, its two short ends in front, with fringes."""
    if q == 3: return None
    m = Mesh(); n, ks = [(26, 9), (14, 6), (9, 4)][q]; add = MORE[q]; G = []
    for j in range(ks + 1):
        v = j / ks; row = []
        for i in range(n):
            t = TAU * i / n; f = SIDE(t); th = lerp(-1.25, 2.25, v); c = B.neck(t, .055 - .075 * math.exp(-(f / .8) ** 2) + .02 * math.cos(t - .9), .115 + .035 * math.exp(-(f / 1.0) ** 2) + add); d = V3(math.sin(t), 0, math.cos(t)); r = 1 + (.13 * math.sin(th * 5.2 + 2 * t + .6) + .07 * math.sin(th * 8 - 3 * t)) * (q < 2); row.append(c + d * math.cos(th) * .070 * r + V3(0, 1, 0) * math.sin(th) * .098 * r)
        G.append(row)
    sheet_(m, G, NW, closed=True)
    # the ends come out from under the winding
    for sg, x0, x1, y1, tw in ((1, .10, .16, 4.02, .0), (-1, .02, -.12, 3.86, .3)):
        k = [6, 4, 3][q]; P = [front_z(B, lerp(x0, x1, i / (k - 1)), lerp(up(4.80), up(y1), i / (k - 1)), .115 + add + (.020 if sg > 0 else 0)) for i in range(k)]; w_ = lambda t: lerp(.15, .215, smooth(0, .6, t)); G = tail(m, B, P, w_, .034, lambda p: B.weights(p, ("torso", "neck")), k=3 if q < 2 else 1, wave=.006)
        if q == 0: # fringes
            a, b = G[-1][0], G[-1][3]
            for j in range(7): u = j / 6; p = lerp(a, b, u); d = V3(.012 * math.sin(j * 2.1), -.085, .006); x = (b - a) / 6 * .32; w0 = B.weights(p, ("torso", "neck")); m.face(m.ring([p - x, p + x, p + d + x * .4, p + d - x * .4], w0), slot="neck", reg="torso", tone=.92)
    return m, nopts({"neck": ["wool", .95]})

# ---------- tools: pictures and checks ----------
WHO = {"child": dict(kid=1, fem=.25), "woman": dict(fem=1), "heavy": dict(masc=1, heavy=.9), "man": dict(masc=1), "old": dict(fem=1, elder=1), "mean": {}, "teen": dict(kid=.42, fem=.68)}
FACE = {"child": ("#F0C4A0", "#C08A48", "side", "round"), "woman": ("#E9B48C", "#5A3520", "shoulder", "heart"), "heavy": ("#E6B090", "#8A8078", "side", "jowl"), "man": ("#7A4A30", "#1C1412", "side", "square"), "old": ("#EFCDB2", "#D8D4CC", "shoulder", "soft"), "mean": ("#E2B68E", "#15110F", "side", "oval"), "teen": ("#C98A62", "#3A1E16", "shoulder", "round")}
PAL = dict(sole="#EFE8DA", metal="#C9CDD6", white="#FBF8F1", dark="#3A3340", leather="#8C5A34", wood="#B9854F", red="#C93A3A", green="#3B8F55", blue="#2F6BD0", steel="#AEB6C2", straw="#DDBB66", glass="#DDEBF2", cream="#F6EBD2", gold="#E8B437", black="#26232B", apron="#FAF6EC", yellow="#F2C230", button="#EFE9DC", top="#F0EBE0", bottom="#46597A", bottom2="#36455F", shoes="#6A4A34", shoes2="#8a6a54", teeth="#F4EEE2", eye="#F4F0EA", lash="#241814", maw="#702828", acc="#F2B33D")
OWN = dict(cardigan="#E59A0C", longcardigan="#8E5BD0", blazer="#34406B", denim="#5B84B5", leather="#3A2E2E", bomber="#5D7A4A", puffer="#F0642E", raincoat="#F2C230", coat="#A8703C", waistcoat="#4A4458", puffervest="#2F5D62", fleece="#0FA08F", uniform="#27407A", apron="#3BA55D", halfapron="#2A2A30", labcoat="#FAFAF7", smock="#C9D6E8", hivis="#E8E23A", robe="#9B6BD0", scarf="#D94848", knitscarf="#E59A0C", neckerchief="#E0457F", bowtie="#D94848", tie="#34406B", lanyard="#2F7BEA", stethoscope="#4A4458", headphones_neck="#4A4458", shawl="#8E5BD0", whistle="#C9CDD6", tape="#F2D24B")
def family():
    import importlib, hair, clothes
    for f in sorted(os.listdir(HERE)):
        if f.endswith(".py") and f.split("_")[0] == "clothes" and f not in ("clothes_outer.py", "clothes_shoes.py", "clothes_bags.py"):
            try: importlib.import_module(f[:-3])
            except Exception as e: print("not readable now:", f, e)
    return {**hair.PARTS, **clothes.PARTS, **PARTS}
def clip_pose(spec):
    """clip@moment; `sit` is made here until the clip exists."""
    import rig, clips; n, t = (spec.split("@") + ["0"])[:2]
    if n == "sit": fl, fr = dict(at=(.02, 0, .62), yaw=.12), dict(at=(.02, 0, .62), yaw=.12); return rig.solve(dict(hips=(0, -1.42, -.72), spine=(.05, 0, 0), chest=(.02, 0, 0), armL=clips.hang(.42, .10, .85), armR=clips.hang(.42, .10, .85), footL=fl, footR=fr))
    if n == "reach": return rig.solve({**clips.CLIPS["idle"]["fn"](0), "armL": clips.hang(1.5, .12, .3), "armR": clips.hang(.9, .5, .5)})
    return rig.solve(clips.CLIPS[n]["fn"](float(t)))
def posed(B, P, Wt, mix, spec, face=None):
    P = B.shaped(P, Wt, mix, face); Wt = np.asarray(Wt); L, hp, e = clip_pose(spec); JJ = B.joints(mix); G, X = {"root": np.eye(3)}, {"root": V3(0, 0, 0)}
    for b in BONES[1:]: p = PARENT[b]; X[b] = X[p] + G[p] @ (JJ[b] - JJ[p]) + (hp if b == "hips" else 0); G[b] = G[p] @ L.get(b, np.eye(3))
    out = np.zeros_like(P); [np.add(out, Wt[:, i:i + 1] * ((P - JJ[b]) @ G[b].T + X[b]), out=out) for i, b in enumerate(BONES)]; return out
def without(m, skip):
    """The mesh without the groups that a layer over it hides (as figure.js does it)."""
    o = Mesh(); keep = [i for i, a in enumerate(m.a) if not any((a[2][:3] == "arm" if k == "arm" else a[2] == k) for k in skip)]; o.v, o.w = m.v, m.w; o.f = [m.f[i] for i in keep]; o.a = [m.a[i] for i in keep]; return o
def look(B, name, want, opt):
    """A sheet: one row per part (a+b = worn together), one column per person, moment and direction."""
    import bpy; from mathutils import Matrix
    ALL = family(); made = {}; q = int(opt.get("q", 0)); lin = lambda h: np.array([(lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)]); hx = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); to = lambda c: "#" + "".join(f"{int(round(max(0, min(1, x)) * 255)):02x}" for x in c); lum = lambda c: float(np.dot(c, (.3, .59, .11)))
    def part_(n, q=q):
        if (n, q) not in made: made[(n, q)] = ALL[n](B, q)
        return made[(n, q)]
    near = opt.get("near", "body"); W_, H_ = {"body": (260, 580), "torso": (440, 520), "legs": (360, 560), "bust": (520, 460)}[near]; k_ = float(opt.get("px", 1)); W_, H_ = int(W_ * k_), int(H_ * k_); who = opt.get("who", "woman,man").split(","); turns = [float(x) for x in opt.get("turn", "30").split(",")]; rows = [w.split("+") for w in want]; extra = [x for x in opt.get("with", "top:shirt+bottom:jeans").split("+") if x]; poses = opt.get("pose", "idle").split(",")
    sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; sc.render.engine = "CYCLES"; sc.cycles.samples = int(opt.get("spp", 12)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y = W_, H_; wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes["Background"].inputs[0].default_value = (*lin("#a9bccb"), 1); wd.node_tree.nodes["Background"].inputs[1].default_value = .75
    sun = bpy.data.lights.new("s", "SUN"); sun.energy = 3.0; sun.angle = .08; sun.color = (1, .94, .86); so = bpy.data.objects.new("s", sun); bpy.context.collection.objects.link(so); cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); bpy.context.collection.objects.link(co); sc.camera = co; mats = {}
    def mat(ro, me):
        k = (round(ro, 2), round(me, 2))
        if k not in mats: mt = bpy.data.materials.new(str(k)); mt.use_nodes = True; nt = mt.node_tree; bs = nt.nodes["Principled BSDF"]; at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "col"; nt.links.new(at.outputs[0], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = ro; bs.inputs["Metallic"].default_value = me; mats[k] = mt
        return mats[k]
    def draw(P, m, cols, sf):
        me = bpy.data.meshes.new("p"); me.from_pydata([(p[0], -p[2], p[1]) for p in P], [], [list(f) for f in m.f]); ca = me.color_attributes.new("col", "FLOAT_COLOR", "CORNER"); buf = np.ones((len(me.loops), 4), "f4"); keys, li = {}, 0
        for i, (f, a) in enumerate(zip(m.f, m.a)):
            buf[li:li + len(f), :3] = lin(cols.get(a[0], "#ff00ff")) * a[1]; li += len(f); z = sf.get(a[0]) or SLOT[a[0]]; k = (z[1], z[2] if len(z) > 2 else SLOT[a[0]][2] if a[0] not in sf else 0)
            if k not in keys: keys[k] = len(me.materials); me.materials.append(mat(*k))
            me.polygons[i].material_index = keys[k]
        ca.data.foreach_set("color", buf.ravel()); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); ob = bpy.data.objects.new("p", me); bpy.context.collection.objects.link(ob); return ob
    sheet = np.ones((H_ * len(rows), W_ * len(who) * len(turns) * len(poses), 4), "f4"); tmp = os.path.join(OUT, "_v.png"); os.makedirs(OUT, exist_ok=True); order = {"bottom": ("top", "jacket"), "top": ("jacket",)}
    for ri, row in enumerate(rows):
        ci = 0
        for w in who:
            skin, hc, style_, face = FACE[w]; mix = WHO[w]; have = {n.split(":")[0] for n in row}; ps = row + [x for x in extra if x.split(":")[0] not in have]; hide, noears, cov = set(), False, {}
            for n in ps: mt = part_(n)[1].get("meta", {}); hide |= set(mt.get("hide", ())); noears |= bool(mt.get("noears")); cov[n.split(":")[0]] = mt.get("covers", ())
            for spec in poses:
                obs = []; b = B.as_mesh([z for z in ZONES if z not in hide]); SUIT = ("collar", "chest", "belly", "hips", "uparmA", "uparmB", "thighA", "thighB"); zn = [z for z in B.zone if z not in hide]; rg = [r for r, z in zip(B.reg, B.zone) if z not in hide]; cols = {**PAL, "skin": skin, "hair": hc}
                b.a = [("bottom" if z[:5] == "thigh" or z == "hips" else "top", 1, r) if z in SUIT else ("eye" if B.slot[f[0]] == "eye" and np.linalg.norm(np.array(B.V[list(f)].mean(axis=0))[:2] - (math.copysign(.126, B.V[f[0]][0]), 5.59)) > .030 else "black" if B.slot[f[0]] == "eye" else "skin", 1.0, r) for f, z, r in zip(b.f, zn, rg)]; b.f, b.a = zip(*[(f, a) for f, a in zip(b.f, b.a) if a[2] != "ear" or B.near(B.V[list(f)].mean(axis=0), ("head",))[2] > .006])
                obs.append(draw(posed(B, b.v, b.w, mix, spec, face), b, cols, {}))
                for n in ps + (["style:" + style_] if near != "legs" else []):
                    sty = n[:6] == "style:"; m, kw = part_(n, 2 if sty else q) or (Mesh(), {}); sl, id = n.split(":"); own = OWN.get(id, "#8A6A5A"); c2 = dict(cols); m = without(m, {k for o in order.get(sl, ()) for k in cov.get(o, ())}); o = hx(own); two = to(o * .78 if lum(o) > .6 else o + (1 - o) * .22)
                    if sl in ("jacket", "neck"): c2[sl] = own; c2[sl + "2"] = two
                    if sl == "neck": c2["neck"] = own
                    if len(m.f): obs.append(draw(posed(B, np.array(m.v), m.w, mix, spec, face), m, c2, kw.get("meta", {}).get("mats", {})))
                hd = posed(B, np.array([B.SC]), [W(head=1)], mix, spec)[0]; tgt, dist, wide = {"legs": (V3(0, 1.45, 0), 10.0, 3.4), "body": (V3(hd[0] * .5, hd[1] * .52, hd[2] * .5), 16.0, hd[1] * 1.16), "torso": (V3(hd[0], hd[1] * .72, hd[2] * .7), 10.0, 2.9), "bust": (hd - V3(0, .62, 0), 8.0, 2.0)}[near]; wide *= float(opt.get("zoom", 1)); cam.angle = 2 * math.atan(max(1, W_ / H_) * wide / 2 / dist)
                for tr in turns:
                    r, el = math.radians(tr), math.radians(float(opt.get("up", 6))); d = V3(math.sin(r) * math.cos(el), math.sin(el), math.cos(r) * math.cos(el)); e = tgt + d * dist; x = unit(np.cross(V3(0, 1, 0), d)); y = np.cross(d, x); Bx = lambda v: (v[0], -v[2], v[1]); co.matrix_world = Matrix([[Bx(x)[i], Bx(y)[i], Bx(d)[i], Bx(e)[i]] for i in range(3)] + [[0, 0, 0, 1]]); so.rotation_euler = (math.radians(50), 0, math.radians(38) + r)
                    sc.render.filepath = tmp; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(tmp); a = np.empty(W_ * H_ * 4, "f4"); im.pixels.foreach_get(a); bpy.data.images.remove(im); y0 = H_ * (len(rows) - 1 - ri); a = a.reshape(H_, W_, 4); a[:, 0] = a[0] = 1; sheet[y0:y0 + H_, ci * W_:(ci + 1) * W_] = a; ci += 1
                for o in obs: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        print("+".join(row), " ".join(f"{count((part_(n) or (Mesh(),))[0])}" for n in row), flush=True)
    os.remove(tmp); sheet[..., 3] = 1; im = bpy.data.images.new("o", sheet.shape[1], sheet.shape[0]); im.pixels.foreach_set(sheet.ravel()); im.filepath_raw = os.path.join(OUT, f"view-{name}.png"); im.file_format = "PNG"; im.save(); print("picture view-" + name, sheet.shape)
def poke(B, over, under, skip, mix, spec, top=4.74):
    """How far points of the layer below stand outside the layer over them (only where that one covers them)."""
    u = without(under, skip); used = sorted({i for f in u.f for i in f}); P = np.array(u.v)[used]; Q = posed(B, P, np.array(u.w)[used], mix, spec); o = without(over, ()); o.v = list(posed(B, np.array(over.v), over.w, mix, spec)); o.orient(); t = o.bvh(); out = []
    for p0, p in zip(P, Q):
        if dn(p0[1]) > top: continue
        h = t.find_nearest(Vector(p), .16)
        if h[0] is None: continue
        v = p - np.array(h[0]); d = float(np.dot(v, np.array(h[1])))
        if d > .003 and d > .8 * np.linalg.norm(v): out.append((d, p0))
    return out
def check(B, want, opt):
    """Triangles against the budget; for jackets: what comes through them from tops and trousers, for four people and four moments."""
    ALL = family(); un = [n for n in opt.get("under", "top:shirt,bottom:jeans").split(",") if n in ALL]
    for id in [n for n in PARTS if OWNER.get(n) in ("clothes_outer", "__main__") and any(n.startswith(w) for w in want)]:
        T_, bad = [], []
        for q in range(4):
            r = PARTS[id](B, q)
            if not r: T_.append(0); continue
            m, kw = r; T_.append(count(m))
            if id[:7] == "jacket:" and q < 3 and opt.get("poke", "1") == "1":
                for n in un:
                    x = ALL[n](B, q); w = []
                    for who in ("woman", "heavy", "child"):
                        for spec in ("idle", "walk@0.1", "walk@0.35", "sit"): z = poke(B, m, x[0], kw["meta"].get("covers", ()), WHO[who], spec); w += [(max(z, key=lambda k: k[0]), len(z), who, spec)] if z else []
                    if w: (d, p), k, who, spec = max(w, key=lambda k: k[0][0]); bad.append(f"L{q} {n}: {d:.3f} at {p[0]:.2f},{dn(p[1]):.2f},{p[2]:.2f} ({k} points, {who} {spec}; {len(w)} of 12)")
        b = BUDGET[id.split(":")[0]]; print(id, "/".join(map(str, T_)), "OVER" if any(x > y for x, y in zip(T_, b)) else "", *bad, sep="\n      " if bad else "  ", flush=True)
if __name__ == "__main__":
    import base, time
    a = sys.argv[sys.argv.index("--") + 1:]; t0 = time.time(); B = base.load(); opt = dict(x.split("=", 1) for x in a[1:] if "=" in x); rest = [x for x in a[1:] if "=" not in x]
    if a[0] == "look": look(B, rest[0], rest[1].split(","), opt)
    if a[0] == "check": check(B, rest or ["jacket:", "neck:"], opt)
    print("time", round(time.time() - t0, 1))
