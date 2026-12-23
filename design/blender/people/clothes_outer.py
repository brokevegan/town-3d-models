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
CUT = 2.80                                     # below this height they take the fold picture of a skirt: the picture for jackets has no folds here any more, that of the skirt starts without any (see cuv)
MORE = (0, .012, .030, .036)                      # large triangles cut corners: from afar everything lies further out
LEAST = (.044, .054, .080, .092)               # nothing of a jacket comes closer to the skin than this (a shirt keeps .018, .024, .046, .058)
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
        y = dn(p[1]); a = B.weights(p, SKIN) if y > 2.2 else None; b = skirt_w(p) if y < 3.25 else None; return a if b is None else b if a is None else wmix(b, a, max(smooth(2.95, 3.25, y), .9 * smooth(.26, .46, abs(p[0])) * smooth(2.2, 2.6, y)))       # at the side of the hips the cloth goes with the leg, or the thigh comes through when somebody sits down
    return f

FLOOR = table([(2.95, .098), (3.40, .096), (3.62, .092), (3.76, .082), (4.10, .060), (4.40, .050), (5.0, .044)])      # a tucked shirt falls over the waistband: a jacket has to clear it
BACK = table([(2.8, .124), (3.1, .110), (3.3, .106), (3.55, .122), (3.75, .108), (4.1, .090), (4.4, .076), (4.65, .070), (4.8, .050)])         # room for a hoodie or a thick sweater under the jacket (`dist` measures it)
FRONT = table([(2.8, .120), (3.1, .106), (3.3, .100), (3.55, .100), (3.75, .086), (3.95, .078), (4.2, .080), (4.45, .078), (4.65, .064), (4.8, .050)])
def along(p): return da(float(np.dot(V3(abs(p[0]), p[1], p[2]) - SH, ARM_DIR)))
def on_arm(p): return abs(p[0]) > SH[0] and along(p) > .16
class Shell:
    """rows: [(pattern height, distance or fn(t))] from the hem up; the heights 4.30, 4.52, 4.72 (the armhole) must be among them.
    neck: [(height over the foot of the neck, distance or fn(t))]. front(y): how far the front edges stand from the middle (0 = closed, a pair = left and right); neck rows ask for y 4.85 and more.
    arms: [(distance along the arm, distance off it or fn(angle))], None = no sleeves. flare(t): how much wider the skirt gets per unit below the hips; wave: (how deep, how many) folds at the hem.
    shoulder(k): for vests, moves the eight points of the armhole. disp(t, y) / adisp(d, a): relief added to the finished cloth. shape(p, t, y): last change of the outline (points, cutaways).
    With rows None nothing is built yet: aprons make their own cloth with sew() and finish with done()."""
    def __init__(s, B, q, rows=None, front=None, neck=(), arms=None, drape=.85, flare=None, wave=None, disp=None, adisp=None, relax=4, least=None, shoulder=None, slot="jacket", shape=None, fold=1.0, room=0.0, cut=CUT, over_tips=True):
        s.over_tips = over_tips; s.cut = cut if q < 3 else HIP; s.vest = bool(shoulder); s.room = room; s.B, s.q, s.drape, s.flare, s.wave, s._r, s.least = B, q, drape, flare, wave, {}, least; add = MORE[q]; F_ = lambda v: v if callable(v) else (lambda t: v); m = s.m = Mesh()
        if rows is None: return
        if q == 3: neck = neck[-1:]
        TL = [90, 60, None, "L", "R", None, -60, -90, -120, -150, 180, 150, 120] if q < 2 else [90, 45, "L", "R", -45, -90, -135, 180, 135]; n = len(TL); iL = TL.index("L"); iR = iL + 1; i1 = TL.index(-90); R, Y = [], []
        for k, (y, off) in enumerate(list(rows) + [(("n", h), o) for h, o in neck]):
            nk = isinstance(y, tuple); yy = 4.85 + max(0, y[1]) if nk else y; off = F_(off); P = (lambda t: B.neck(t, y[1], off(t) + add + .034 * (q > 1))) if nk else (lambda t: s.at(t, y, max(off(t), float(FLOOR(y)[0])) + add + .018 * (q > 1 and y > 4.6))); g = front(yy) if front else 0; g = g if isinstance(g, tuple) else (g, -g); shut = abs(g[0] - g[1]) < .004
            def edge(x):
                t = 0
                for _ in range(14): p = P(t); r = math.hypot(p[0], p[2] - P(pi / 2)[2]); t = math.asin(max(-.96, min(.96, x / r)))
                return t
            tg = lambda *a: np.concatenate([[yy + 1], a, np.zeros(NB - 1 - len(a))]); eL, eR = edge(g[0]), edge(g[1]); row = [None] * n; hem_, nk_ = float(k == 0), float(nk and y == ("n", neck[-1][0]))
            for i, a in enumerate(TL):
                if a == "R" and shut: row[i] = row[iL]; continue
                t = eL if a == "L" else eR if a == "R" else (math.radians(60) + eL) / 2 if a is None and i < 5 else (math.radians(-60) + eR) / 2 if a is None else math.radians(a); row[i] = m.vert(P(t), tg(float(a == "L"), float(a == "R" or a == "L" and shut), hem_, nk_))
            R.append(row); Y.append(yy if not nk else 9)
        hk = [k for k in range(len(Y) - 1) if Y[k] >= 4.29 and Y[k + 1] <= 4.73]
        for k in range(len(R) - 1):
            for i in range(n):
                if i == iL or (k in hk and i in (n - 1, 0, i1 - 1, i1)): continue
                j = (i + 1) % n; m.face((R[k][i], R[k][j], R[k + 1][j], R[k + 1][i]), slot=slot, reg="skirt" if (Y[k] + Y[k + 1]) / 2 < s.cut else "torso")
        lo, mi, hi = R[hk[0]], R[hk[0] + 1], R[hk[1] + 1]; L_ = [hi[0], hi[1], mi[1], lo[1], lo[0], lo[-1], mi[-1], hi[-1]]; a, b, c = i1, i1 - 1, i1 + 1; R_ = [hi[a], hi[b], mi[b], lo[b], lo[a], lo[c], mi[c], hi[c]]
        if shoulder: # vests: where the armhole runs. shoulder(k) -> (outwards, up, forwards) for its eight points: top, top front, front, low front, bottom, low back, back, top back
            for sg, loop in ((1, L_), (-1, R_)):
                if q > 1: # few points: the hole must not get square corners below
                    for k_ in (3, 5): m.v[loop[k_]] = lerp(m.v[loop[k_]], m.v[loop[4]], .45) + V3(0, .08, 0)
                for k_, i in enumerate(loop): dx, dy, dz = shoulder(k_); dx = min(dx - .055, -.205) if q and k_ in (0, 1, 7) else dx; p = m.v[i] + V3(sg * dx, dy, dz); a_, nn, d, _ = B.near(p, ("torso", "neck", "armL", "armR")); m.v[i] = a_ + nn * (max(d, .055) if q == 0 else (.070, .096, .106)[q - 1])
        if arms:
            for sd, prev in (("L", L_), ("R", R_)):
                mm = V3(1 if sd == "L" else -1, 1, 1)
                for k, (d, o) in enumerate(arms): P = B.arm(d, 0); O = SH + ARM_DIR * ua(d); r = m.ring([(p + unit(p - O) * (F_(o)(pi / 4 * i) + add * .6)) * mm for i, p in enumerate(P)], np.concatenate([[d + 1, 0, 0, 0, 0, 1], np.zeros(NB - 6)])); m.bridge(*((r, prev) if sd == "L" else (prev, r)), slot=slot, reg="arm" + sd if k else "torso"); prev = r
        if q == 0: m = m.subdiv()
        s.m = m; T = np.array(m.w)
        if q < 2 and relax: m.relax(relax if q == 0 else 1, .5, lambda p: abs(p[0]) < .95 and 4.12 < dn(p[1]) < ((5.1 if q == 0 else 4.8) if abs(p[0]) > .10 else 4.7));
        if q > 1: m.relax(1, .45, lambda p: abs(p[0]) > .40 and dn(p[1]) > 4.55)
        s.y0 = T[:, 0] - 1; s.y, s.L, s.R, s.hemv, s.nk, s.arm = T[:, 0] - 1, T[:, 1] > .7, T[:, 2] > .7, T[:, 3] > .7, T[:, 4] > .7, T[:, 5] > .5
        for i in np.nonzero(s.arm)[0]: s.y[i] = along(m.v[i])
        for i in np.nonzero((T[:, 5] > 1e-6) & ~s.arm)[0]: s.y[i] = dn(m.v[i][1])      # between trunk and sleeve: the height, not a mean of height and distance along the arm
        if adisp is None and arms and q == 0: adisp = lambda d, a: (.013 * gauss(d - 1.12, .24) * math.sin(TAU * 2.7 * d + 1.4 * math.sin(a)) + .009 * gauss(d - 1.72, .20) * math.sin(TAU * 3.1 * d + 1.2 * math.sin(a + 1))) * (.6 + .4 * math.cos(a - 1.5)) * (d < 1.86) * fold
        if disp or adisp or shape:
            m.orient(); N = m.normals()
            for i, p in enumerate(m.v):
                if s.arm[i]:
                    if adisp: x = p * V3(1 if p[0] > 0 else -1, 1, 1) - SH; m.v[i] = p + N[i] * adisp(s.y[i], math.atan2(x[2], np.dot(x, V3(1, 1, 0) / math.sqrt(2))))
                else:
                    t = math.atan2(p[0], p[2] + .02)
                    if disp: p = p + N[i] * disp(t, s.y[i])
                    m.v[i] = np.array(shape(p, t, s.y[i])) if shape else p
        s.late = None if shoulder else front; s.done(); (s.behind(s.late) if q > 1 else None)      # level 1: after the hem
    def done(s):
        """After the cloth is made: off the skin, weights, and the tree that details are laid on."""
        L_ = (s.least or LEAST)[s.q] if not (s.vest and s.q > 1) else (.096, .106)[s.q - 2]; s.B.lift(s.m, L_, only=lambda p: dn(p[1]) > 2.5 and not on_arm(p)); s.B.lift(s.m, min(L_, .032 + MORE[s.q]), only=on_arm); [s.B.lift(s.m, k + MORE[s.q] * .9, ("torso",) if a < 4 else None, only=lambda p: a < dn(p[1]) <= b and not on_arm(p)) for a, b, k in ((3.05, 3.68, .082), (3.68, 3.85, .068), (3.85, 4.10, .054), (4.60, 9, .057))[:4 if s.q < 2 else 3]]; (s.B.lift(s.m, .064, only=lambda p: abs(p[0]) > (.42 if dn(p[1]) < 4.42 else .34) and 4.10 < dn(p[1]) < 4.66) if s.q < 2 else None); (s.B.lift(s.m, .070, only=lambda p: p[2] < 0 and abs(p[0]) < .52 and 4.25 < dn(p[1]) < 4.78) if s.q == 0 else s.B.lift(s.m, .096, only=lambda p: p[2] > 0 and .34 < abs(p[0]) < .64 and 4.12 < dn(p[1]) < 4.62 and not s.vest) if s.q == 1 else None); (s.B.lift(s.m, .116, only=lambda p: p[2] < 0 and 2.6 < dn(p[1]) < 3.56) if s.q == 1 else None); (s.B.lift(s.m, .150, only=lambda p: p[2] < -.05 and 2.2 < dn(p[1]) < 3.2) if s.q == 1 and not s.vest else None); (s.B.lift(s.m, .074, only=lambda p: abs(p[0]) > .42 and dn(p[1]) > 4.2 and along(p) < .55) if s.q == 1 and not s.vest else None); s.roomy(); s.clear(); s.settle(); s.pit(); s.tips(); s.w = coat_w(s.B); s.m.weigh(s.w); (s.m.even_weights(1) if s.q == 0 else None); s.m.orient(); s.t = s.m.bvh(); s.tr = [f for f, _ in s.m.tris()]; s.N = s.m.normals(); s.X = np.array(s.m.v); s.n0 = len(s.m.v); s.edges = s.m.f[:]
    def paint(s, fn):
        """fn(arm?, t or angle, pattern height or distance along the arm) -> slot, (slot, tone) or None. Before hem()."""
        for k, f in enumerate(s.m.f):
            if max(f) >= len(s.y) or s.m.a[k][0] == "top": continue
            c = np.mean([s.m.v[i] for i in f], axis=0); ar = s.m.a[k][2][:3] == "arm"; v = along(c) if ar else float(np.mean([s.y[i] for i in f if not s.arm[i]] or [4.5])); r = fn(ar, math.atan2(c[0], c[2] + .02), v)
            if r: r = r if isinstance(r, tuple) else (r, 1.0); s.m.a[k] = (r[0], r[1], s.m.a[k][2])
    def clear(s):
        """Large triangles cut corners: also the middles of faces and edges have to stay off the skin."""
        m = s.m; gap = (lambda y: max(float(FLOOR(y)[0]) - .022, .052 * (y > 4.1))) if s.q < 2 else (lambda y: .055 + .020 * smooth(3.7, 3.4, y) + .025 * s.vest)
        for _ in range(3 if s.q else 0):
            up_ = {}
            for f, a in zip(m.f, m.a):
                if a[2][:3] == "arm" or a[0] == "top" or dn(min(m.v[i][1] for i in f)) < 2.6: continue
                n = len(f)
                for K in [f] + [(f[i], f[(i + 1) % n]) for i in range(n)] + ([(f[0], f[2]), (f[1], f[3])] if n == 4 else []):
                    p = np.mean([m.v[i] for i in K], axis=0); q, nn, d, _ = s.B.near(p); e = gap(dn(p[1])) + .040 * (s.vest and s.q > 1 and abs(p[0]) > .26 and dn(p[1]) < 4.4) - d
                    if e > .002:
                        for i in K: up_[i] = max(up_.get(i, (0,))[0], e), nn
            for i, (e, nn) in up_.items(): m.v[i] = m.v[i] + nn * min(e, .05)
            if not up_: break
    def roomy(s):
        """Behind and in front (not under the arms) the cloth keeps the distance a thick top needs."""
        for i, p in enumerate(s.m.v):
            y = dn(p[1])
            if 2.8 < y < 4.8 and not on_arm(p):
                a, n, d, _ = s.B.near(p); b, f = (smooth(.04, -.16, p[2]) if y < 4.0 else smooth(-.10, -.24, p[2])), smooth(.10, .24, p[2]); b *= 1 - f; g = b * float(BACK(y)[0]) + f * float(FRONT(y)[0]) + (s.room + (0, .020 + .016 * smooth(3.5, 3.2, y), .026, .030)[s.q]) * (b + f)
                if d < g: s.m.v[i] = a + n * g
    def pit(s):
        """Levels 0, 1: in front of the armpit two layers bridge the same crease; the jacket has to lie in front there. Levels 2, 3: a shirt bulges beside the chest, a vest goes round it."""
        for i, p in enumerate(s.m.v):
            y, x = dn(p[1]), abs(p[0])
            if s.q == 0 and not s.vest and p[2] > 0: p = s.m.v[i] = p + V3(0, 0, .042 * gauss(x - .47, .14) * gauss(y - 4.46, .17))
            if s.q < 2 and p[2] > 0: p = s.m.v[i] = p + V3(0, 0, (.026 if s.vest else .010) * gauss(x - .32, .12) * gauss(y - 4.42, .15))
            if s.q == 1 and not s.vest and p[2] > 0: s.m.v[i] = p + V3(0, 0, .055 * gauss(x - .56, .17) * gauss(y - 4.36, .19))
            if s.q > 1 and s.vest and p[2] > 0: p = s.m.v[i] = p + V3(0, 0, (.034, .070)[s.q - 2] * gauss(x - .34, .20) * gauss(y - 4.42, .24))
            if s.q > 1 and s.vest and x > .30 and 3.4 < y < 4.42: a, n, d, _ = s.B.near(p); s.m.v[i] = a + n * max(d, .128 if p[2] > -.1 else .108)
    def tips(s):
        """Levels 0, 1: a jacket (over_tips) lies over the points of a shirt collar; and every jacket over the shoulder seam and the armpit of a shirt."""
        if s.q > 1: return
        nk = getattr(s, "nk", None)
        for i, p in enumerate(s.m.v):
            y, x, z = dn(p[1]), abs(p[0]), p[2]; edge = nk is not None and i < len(nk) and nk[i]      # the inner edge of the neck stays near the collar
            need = (.080 if edge else .104) * smooth(4.50, 4.64, y) * smooth(.42, .31, x) * smooth(.0, .06, z) if getattr(s, "over_tips", False) else 0
            if not s.vest and not edge: need = max(need, .076 * smooth(4.50, 4.60, y) * smooth(4.95, 4.86, y) * smooth(.24, .34, x) * (x < .74), .080 * gauss(x - .57, .10) * gauss(y - 4.38, .12) * (z < -.04))
            if need > .03:
                a, n, d, _ = s.B.near(p)
                if d < need: s.m.v[i] = a + n * need
    def settle(s):
        """Vests, most of all from further away: without the soft corners of level 0 the ends of the shoulders would stand off like little wings."""
        if getattr(s, "vest", False):
            for i, p in enumerate(s.m.v):
                if dn(p[1]) > 4.35: a, n, d, _ = s.B.near(p); s.m.v[i] = a + n * min(d, (.060, .078, .092, .104)[s.q])
    def seams(s, Ys, Ds=(), tol=.045):
        """Quilting: the cloth is cut along the rows at these heights (and distances along the arm), so that the light breaks at the seam. The very last step."""
        m = s.m; at = {}; twin = {}
        for i, y in enumerate(s.y0):
            if any(abs(y - e) < tol for e in (Ds if s.arm[i] else Ys)): at[i] = along(m.v[i]) if s.arm[i] else m.v[i][1]
        for k, f in enumerate(m.f):
            if not any(i in at for i in f): continue
            c = np.mean([m.v[i] for i in f], axis=0); g = []
            for i in f:
                if i in at and (along(c) if s.arm[i] else c[1]) > at[i]:
                    if i not in twin: twin[i] = m.vert(m.v[i], m.w[i])
                    i = twin[i]
                g.append(i)
            m.f[k] = tuple(g)
    def bind(s, slot, tone=1.0, y0=-9, holes=True, front=True):
        """Edges of a vest bound in another colour: the row of cloth next to the armholes and next to the open front and the neck. Before hem()."""
        c = {}
        for f in s.m.f:
            for i in range(len(f)): k = frozenset((f[i], f[(i + 1) % len(f)])); c[k] = c.get(k, 0) + 1
        E = set()
        for a, b in [tuple(k) for k, n in c.items() if n == 1]:
            if max(a, b) < len(s.y) and min(s.y[a], s.y[b]) > y0 and (front if (s.L[a] and s.L[b]) or (s.R[a] and s.R[b]) or (s.nk[a] and s.nk[b]) else holes and not s.hemv[a]): E |= {a, b}
        for k, f in enumerate(s.m.f):
            if E & set(f): s.m.a[k] = (slot, tone, s.m.a[k][2])
    def behind(s, front, y0=3.0):
        """Levels 1 to 3 have large triangles: the top under a jacket with sleeves is left out (covers "torso"), so nothing of it can come through; this is the piece of it that is seen in the opening, in the colour of the top."""
        if s.q < 1 or not front: return
        seg, R, open_ = [], [], False
        for y in (y0, 3.5, 3.9, 4.3, 4.62, 4.85) if s.q == 1 else (y0, 3.6, 4.3, 4.72, 4.85)[:: 1 if s.q == 2 else 2]:
            g = front(y); g = g if isinstance(g, tuple) else (g, -g); shut = abs(g[0] - g[1]) < .012; a, b = (.03, -.03) if shut else (g[0] + .11, g[1] - .11)
            T = (a, lerp(a, b, .34), lerp(a, b, .66), b) if s.q == 1 else (a, (a + b) / 2, b); o = float(FLOOR(y)[0]) - (.045 if shut else .012)
            r = [s.at(math.asin(max(-.9, min(.9, x / .45))), y, o) if y < 4.8 else s.B.neck(math.asin(max(-.9, min(.9, x / .30))), .03, .034) for x in T]
            if shut and open_: seg.append((R + [r], "bottom")); R = []       # it closes above: a front cut away at the hem shows the trousers
            R = [r] if shut else R + [r]; open_ = not shut
        if open_: seg.append((R, "top"))
        for R, sl in seg: (s.grid(R, sl) if len(R) > 1 else None)
    def band(s, front):
        """Level 0: a jacket hides the trousers above the hip (covers "waist"). Under an open one with a shirt worn inside the trousers their upper edge would be missing: the piece of it that is seen in the opening."""
        R = []
        for y, o in ((3.02, .044), (3.22, .038), (3.44, .026)):
            g = front(y); g = g if isinstance(g, tuple) else (g, -g)
            if abs(g[0] - g[1]) < .012: break
            a, b = g[0] + .10, g[1] - .10; R.append([s.at(math.asin(max(-.9, min(.9, x / .45))), y, o) for x in (a, (a + b) / 2, b)])
        if len(R) > 1: s.grid(R, "bottom")
    def hem(s, thick=.018, depth=.06, collar=True): (s.m.hem(thick, depth, keep=(lambda p: dn(p[1]) > 4.80) if collar else None) if s.q < 2 else None); ((s.behind if s.q else s.band)(s.late) if s.q < 2 and getattr(s, "late", None) else None)
    # ---- sections
    def radii(s, y):
        if y not in s._r:
            B = s.B; b = max(y, HIP); P = B.hang(b, 0, 1.0 if y < HIP + .15 else s.drape, 36); z = lerp(.03, -.05, smooth(4.6, 4.9, b)); o = V3(0, up(b), z); R = np.array([np.linalg.norm(p - o) for p in P])
            for _ in range(2 if b < 4.25 else 0): R = (np.roll(R, 1) + 2 * R + np.roll(R, -1)) / 4
            s._r[y] = (z, R)
        return s._r[y]
    def at(s, t, y, off=0.0):
        z, R = s.radii(y); a = ((pi / 2 - t) / TAU * 36) % 36; i = int(a); r = lerp(R[i % 36], R[(i + 1) % 36], a - i); u = max(0, up(HIP) - up(y))
        if u: r += (s.flare(t) if s.flare else .04) * u + (s.wave[0] * min(1, u / 1.0) * math.cos(s.wave[1] * t + (s.wave[2] if len(s.wave) > 2 else 0)) if s.wave else 0)
        return V3(math.sin(t) * (r + off), up(y), z + math.cos(t) * (r + off))
    # ---- places on the finished cloth
    def _n(s, h):
        f = list(s.tr[h[2]]); p = np.array(h[0]); w = 1 / (np.linalg.norm(s.X[f] - p, axis=1) + 1e-4); return unit((s.N[f] * w[:, None]).sum(axis=0))
    def on(s, t, y, h=0.0):
        """The cloth at direction t and pattern height y, h above it. -> point, normal"""
        o = V3(0, up(y), .0); d = V3(math.sin(t), 0, math.cos(t)); x = s.t.ray_cast(Vector(o), Vector(d), 1.6)
        if x[0] is None: x = s.t.find_nearest(Vector(s.at(t, y, .07)))
        n = s._n(x); return np.array(x[0]) + n * h, n
    def on_x(s, x, y, h=0.0, z=1):
        """The cloth in front (z = -1: behind) at x to the side, real height y."""
        k = s.t.ray_cast(Vector((x, y, 2 * z)), Vector((0, 0, -z)), 2.2); k = k if k[0] is not None else s.t.find_nearest(Vector((x, y, .35 * z))); n = s._n(k); n = n if n[2] * z > -.2 else V3(0, 0, z); return np.array(k[0]) + n * h, n
    def near(s, p): k = s.t.find_nearest(Vector(p)); return np.array(k[0]), s._n(k)
    def rest(s, p, gap):
        """p, but at least gap above the cloth."""
        a, n = s.near(p); d = np.dot(p - a, n); return p if d > gap and np.linalg.norm(p - a) > gap else a + n * gap
    def chain(s, which, y0=-9, y1=99):
        """Points of a front edge from below to above (where the front is closed: the middle line)."""
        k = [i for i in range(s.n0) if (s.L if which == "L" else s.R)[i] and y0 <= s.y[i] <= y1]; k.sort(key=lambda i: s.X[i][1]); return [s.X[i] for i in k], [s.N[i] for i in k], [s.y[i] for i in k]
    def rim(s, y0=-9, every=1):
        """The whole edge of an open front: up at the left, round the neck, down at the right."""
        L, R = s.chain("L", y0), s.chain("R", y0); k = [i for i in range(s.n0) if s.nk[i] and not s.L[i] and not s.R[i]]; k.sort(key=lambda i: math.atan2(s.X[i][0], s.X[i][2] + .04) % TAU); P = L[0] + [s.X[i] for i in k] + R[0][::-1]; N = L[1] + [s.N[i] for i in k] + R[1][::-1]; I = sorted(set(range(0, len(P), every)) | {len(P) - 1}); return [P[i] for i in I], [N[i] for i in I]
    def ws(s, P): return [s.w(p) for p in P]
    def grid(s, G, slot="jacket", tone=1.0, reg="torso", w=None, tones=None, closed=False):
        R = [s.m.ring(r, w(r) if w else s.ws(r)) for r in G]
        for k, (a, b) in enumerate(zip(R, R[1:])): s.m.bridge(a, b, closed=closed, slot=slot[k] if isinstance(slot, list) else slot, reg=reg, tone=tones[k] if tones else tone)
        return R
    # ---- pieces
    FLAT, SOFT, THIN, ROLL = ((-1, -.3), (-.94, 1), (.94, 1), (1, -.3)), ((-1, -.3), (-.80, .85), (0, 1.1), (.80, .85), (1, -.3)), ((-1, 0), (0, 1), (1, 0)), ((-1, 0), (-.90, .75), (-.55, 1), (.10, .75), (.96, .45), (1, 0))
    def strip(s, P, N, w, h=.010, slot="jacket", tone=1.0, reg="torso", closed=False, sec=FLAT, shift=0.0, wts=None, lay=False, soft=0):
        """A band along P (on the cloth, normals N). sec: its section. shift: moves it to its own side by a share of its width. lay: every point follows the cloth (wide bands). soft: rounds the corners of its outer edge."""
        n = len(P); G = []; X_ = [unit(np.cross(unit((P[(i + 1) % n] if closed or i < n - 1 else P[i]) - (P[i - 1] if closed or i else P[i])), N[i])) for i in range(n)]
        for _ in range(soft): X_ = [X_[0]] + [unit(X_[i - 1] + X_[i] + X_[i + 1]) for i in range(1, n - 1)] + [X_[-1]]
        if s.q > 1: sec = ((-1, .7), (0, 1), (1, .7)); h = max(.026, h if not callable(h) else h(.5))
        for i in range(n):
            x = X_[i]; w_ = w(i / (n - 1)) if callable(w) else w; h_ = h(i / (n - 1)) if callable(h) else h; c = P[i] + x * shift * w_; row = []
            for u, v in sec:
                p, nn = c + x * u * w_ / 2, N[i]
                if lay: a_, m_ = s.near(p); d = np.linalg.norm(p - a_); p, nn = (a_ if d < .06 else lerp(p, a_, .75) if d < .18 and soft else p), unit(m_ + nn)
                row.append(p + nn * h_ * v)
            G.append(row)
        s.over(G, [v > .1 for _, v in sec], N, .35 * min(.02, h if not callable(h) else h(.5)), closed)
        if closed: G.append(G[0])
        s.grid(G, slot, tone, reg, wts); return G
    def over(s, G, free, N, gap, closed=False):
        """Between two sections a band is straight and the cloth is not: lifts the upper points until the cloth stays below everywhere."""
        n = len(G)
        if getattr(s, "t", None) is None: return
        for _ in range(2):
            up_ = np.zeros((n, len(free)))
            for i in range(n if closed else n - 1):
                a, b = G[i], G[(i + 1) % n]
                for j in [j for j in range(len(free)) if free[j]]:
                    k = min(j + 1, len(free) - 1); k = k if free[k] else j
                    for u, v in ((.33, 0), (.67, 0), (.5, .5), (0, .5)) if k != j else ((.33, 0), (.67, 0)):
                        p = lerp(lerp(a[j], b[j], u), lerp(a[k], b[k], u), v); c, m_ = s.near(p); e = p - c; h = np.dot(e, m_)
                        if np.linalg.norm(e) < .10 and h < gap:
                            for I, J_ in ((i, j), ((i + 1) % n, j), (i, k), ((i + 1) % n, k)): up_[I, J_] = max(up_[I, J_], min(.05, gap - h))
            if not up_.any(): return
            for i in range(n):
                for j in range(len(free)):
                    if up_[i, j]: G[i][j] = G[i][j] + N[i] * up_[i, j]
    def belt(s, y, w, h=.016, slot="jacket", tone=1.0, n=28, t0=None, t1=None, sec=FLAT, wts=None):
        """A band round the body at height y (number or fn(t)); from t0 to t1 if it is open."""
        y_ = y if callable(y) else (lambda t: y); T = [TAU * i / n for i in range(n)] if t0 is None else list(np.linspace(t0, t1, n)); P, N = zip(*[s.on(t, y_(t)) for t in T]); return s.strip(list(P), list(N), w, h, slot, tone, closed=t0 is None, sec=sec, wts=wts)
    def line(s, pts, w=.018, h=.006, slot="jacket", tone=.72, n=8, sec=THIN):
        """A seam or a row of stitches through places (t, pattern height)."""
        P, N = zip(*[s.on(p[0], p[1]) for p in spline([V3(a, b, 0) for a, b in pts], n)]); return s.strip(list(P), list(N), w, h, slot, tone, sec=sec)
    def stud(s, p, n, r=.024, slot="button", h=.014, k=7, w=None):
        x = unit(np.cross(V3(0, 1, 0), n)); y = np.cross(n, x); w = w if w is not None else s.w(p); R = [s.m.ring([p + (x * math.cos(a) + y * math.sin(a)) * q * r + n * v for a in [TAU * i / k for i in range(k)]], w) for q, v in (((1, -.004), (1, h * .7), (.62, h)) if s.q == 0 else ((1, 0), (.8, h)))]
        for a, b in zip(R, R[1:]): s.m.bridge(a, b, slot=slot, reg="torso")
        s.m.face(s.m.ring([s.m.v[i] for i in R[-1]], w), slot=slot, reg="torso", tone=.94)
    def patch(s, t, y, wd, hg, slot="jacket", tone=1.03, h=.014, n=(4, 3), shape=None, h2=None, reg="torso", at=None):
        """A piece sewn on: pocket, flap, label. Its middle at (t, y), wd wide, hg high (real units). shape(a, b) -> (a, b): outline, a and b from -1 to 1; h2(a, b): how far it stands off. at(a, b) -> (point, normal): another surface."""
        r0 = 0 if at else math.hypot(*(s.on(t, y)[0][[0, 2]])); Y = up(y); G = []; A = lambda k: [-1] + [lerp(-.93, .93, i / k) for i in range(k + 1)] + [1]
        for j, b in enumerate(A(n[1])):
            row = []
            for i, a in enumerate(A(n[0])): a_, b_ = shape(a, b) if shape else (a, b); p, nn = at(a_, b_) if at else s.on(t + a_ * wd / 2 / r0, dn(Y + b_ * hg / 2)); rim = i in (0, n[0] + 2) or j in (0, n[1] + 2); row.append(p + nn * (-.004 if rim else (h2(a, b) if h2 else h)))
            G.append(row)
        if not at: s.over(G, [0 < i < n[0] + 2 for i in range(n[0] + 3)], [s.near(r[len(r) // 2])[1] if 0 < j < len(G) - 1 else V3(0, 0, 0) for j, r in enumerate(G)], .5 * h)
        s.grid(G, slot, tone, reg); return G
    def lapel(s, side, y0, y1, tip, bulge=.03, n=8, gap=.014, roll=.030, slot="jacket", tone=1.02, u=(0, .10, .34, .68, 1)):
        """The front edge folded over from height y0 up to y1 (the gorge). tip: (x, real height) of its point."""
        P, N, _ = s.chain(side, y0, y1); sg = 1 if side == "L" else -1; k = [round(i * (len(P) - 1) / (n - 1)) for i in range(n)] if len(P) > n else range(len(P)); P = [P[i] for i in k]; N = [N[i] for i in k]; a = V3(sg * tip[0], tip[1], 0); G = []; m_ = len(P) - 1
        for i, (p, nn) in enumerate(zip(P, N)):
            v = i / m_; o = lerp(P[0], a, v ** .92) + V3(sg, .15, 0) * bulge * math.sin(pi * min(1, v * 1.04)) ** .8; G.append([p + nn * .004 if c == 0 else (lambda x, y, h: s.on_x(x, y, h)[0])(lerp(p[0], o[0], c), lerp(p[1], o[1], c), gap + roll * math.sin(pi * min(1, c * 1.25)) ** .8 * (.35 + .65 * v) * (c < .8)) for c in u] + [s.on_x(o[0], o[1], .001)[0]])
        s.grid([list(r) for r in zip(*G)], slot, tone); return P[-1], G[-1]
    def collar(s, te, stand=(-.02, .10), off=(.080, .066), wide=(.17, .20), n=20, gap=.016, slot="jacket", tone=1.02, tipdir=(1, -.10, 0), front=1.0, thick=.018, fall=1.0, tipdrop=1.75):
        """A collar folded over: from the direction te at one side round the back to the other. wide: how far it falls at the back and at its tips."""
        A = [lerp(te, TAU - te, i / n) for i in range(n + 1)]; G = []; M_ = MORE[s.q] + .034 * (s.q > 1)
        for t in A:
            f = min(t, TAU - t); sg = 1 if t < pi else -1; k = smooth(tipdrop, te, f); lie = lambda p, h: (lambda a, n: a + n * h if np.linalg.norm(p - a) < .15 else p)(*s.near(p)); hh = stand[1] * lerp(1, front, k); a = s.B.neck(t, stand[0], off[0] + M_); b = s.B.neck(t, hh - .012, off[1] + M_); c = s.B.neck(t, hh, off[1] + thick * .6 + M_); c2 = s.B.neck(t, hh - .014, off[1] + thick * 1.4 + M_)
            d = unit(lerp(V3(math.sin(t) * .5, -fall, math.cos(t) * .5), V3(sg * tipdir[0], tipdir[1], tipdir[2]), k)); o = lie(s.rest(c2 + d * lerp(wide[0], wide[1], k), gap), gap); mid = s.rest((c2 + o) / 2 + V3(math.sin(t) * .018, .004, math.cos(t) * .018), gap + .008); G.append([a, b, c, c2, mid, o, s.rest(o, .001) if s.q < 2 else o - V3(0, .012, 0)] if s.q < 2 else [b, c, o])
        s.grid([list(r) for r in zip(*G)], slot, tone, w=s.nws); return G
    def stand(s, te, rows, n=20, slot="jacket", tone=1.0, front=.8, tones=None):
        """A collar that stands up: rows of (height over the foot of the neck, distance, slot). front: how high it still is in front."""
        A = [lerp(te, TAU - te, i / n) for i in range(n + 1)]; G = [[s.B.neck(t, h * lerp(1, front, smooth(1.6, .2, min(t, TAU - t))) if h > 0 else h, (o(t) if callable(o) else o) + MORE[s.q] + .034 * (s.q > 1)) for t in A] for h, o, *_ in rows]; s.grid(G, [r[2] if len(r) > 2 else slot for r in rows[1:]], tone, tones=tones, w=s.nws); return G
    def nws(s, P): return [neck_w(s.B, p) for p in P]
    def cloth3(s, P, side, w, th=.012, slot="jacket", tone=1.0, wts=None):
        """A free ribbon with two faces along P; side: the direction of its width (vector or list)."""
        n = len(P); G = []
        for i in range(n): d = unit(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]); x = np.array(side[i] if isinstance(side, list) else side, float); x = unit(x - d * np.dot(x, d)); f = np.cross(x, d); w_ = w(i / (n - 1)) if callable(w) else w; G.append([P[i] - x * w_ / 2, P[i] + f * th / 2, P[i] + x * w_ / 2, P[i] - f * th / 2])
        R = s.grid(G, slot, tone, closed=True, w=wts); s.m.face(R[0], slot=slot, tone=tone, reg="torso"); s.m.face(R[-1], slot=slot, tone=tone, reg="torso"); return G
    def bow(s, p, n, size=.16, ends=(.45, .38), w=.075, slot="jacket", tone=1.0, loops=True, spread=.10, lay=None):
        """A tied bow (or only a knot with two ends) at p, n = outwards."""
        x = unit(np.cross(V3(0, 1, 0), n)); y = np.cross(n, x); W0 = s.w(p); one = lambda P: [W0] * len(P); k = [7, 5, 3][min(s.q, 2)]
        for sg in (1, -1):
            if loops: L = [p + n * .02, p + x * sg * size * .55 + y * size * .32 + n * .055, p + x * sg * size * 1.05 + y * size * .10 + n * .045, p + x * sg * size * .75 - y * size * .22 + n * .030, p + n * .024]; s.cloth3(spline(L, k), [y * .9 + n * .35] * k, lambda t: w * (.62 + .5 * math.sin(pi * t)), .014, slot, tone, one)
            e = ends[0 if sg > 0 else 1]; P = [p + n * .022 - y * .01]
            for i in range(1, k): v = i / (k - 1); a = p + x * sg * (spread * v + .02) - V3(0, 1, 0) * e * v; P.append(lay(a) if lay else s.rest(a, .020) + n * .004 * sg)
            if e: s.cloth3(P, x, lambda t: w * (.70 + .35 * t), .012, slot, tone * .97)
        ball(p + n * .026, (w * .55, w * .60, .030), [8, 6, 5][min(s.q, 2)], [5, 4, 3][min(s.q, 2)], w=W0, m=s.m, slot=slot, reg="torso", tone=tone * .94)
    def free_bow(s, p, n, size, ends, w, off):
        """A bow where nothing of the garment lies behind it: its ends keep off the body."""
        def lay(a): q, m_, d, _ = s.B.near(a, ("torso", "legL", "legR")); return a if d > off else q + m_ * off
        s.bow(p, n, size, ends, w, "jacket", 1.06, lay=lay)
def neck_w(B, p): return wmix(B.weights(p, ("torso", "neck")), W(chest=.8, neck=.2), .75 * smooth(4.86, 5.02, p[1]))

# ---------- jackets ----------
def cuv(turn=True, flip=False, start=CUT):
    """Cloth coordinates for the fold pictures. turn: half a turn round the body, so that the quiet front of the picture lies on the back, where the player looks, and its busy edge under the front opening
    (the armpits change sides); flip: mirrored, so that not every jacket has the same folds. start: the height at which the falling folds of the skirt picture begin."""
    H = pi * .45
    def f(p, a, fc):
        u, v = cloth_uv(p, a, fc)
        if a[2][:3] == "arm": return (-u if flip else u, v)
        if turn: u += -H if fc[0] > 0 else H
        return (-u if flip else u, v + 3.35 - start if a[2] == "skirt" else v)
    return f
def jsheet(top="jacket", arm="jsleeve", skirt="skirt"): return lambda a: arm if a[2][:3] == "arm" else skirt if a[2] == "skirt" else top if a[2] == "torso" else None
COVER = dict(hide=["chest", "belly", "hips", "uparmA", "uparmB", "forearmA"], covers=["waist", "arm", "under"])
VEST = dict(hide=["chest", "belly", "hips"], covers=["waist", "under"])

def opts(sheet=None, mats=None, cover=COVER, q=0, uv=None, **k):
    if q > 0 and cover is COVER: cover = {**cover, "covers": cover["covers"] + ["torso"]}
    return dict(uv=uv or cuv(), sheet=(lambda a: None if a[2] == "skirt" else sheet(a) if callable(sheet) else sheet) if q == 3 else sheet, meta={**cover, **k, **({"mats": mats} if mats else {})})
def bend(*pts):
    """Straight pieces with soft corners: (height, value) from below to above."""
    f = table(pts); return lambda y: float(f(y)[0])
def fill(K, step, real):
    K = sorted(set(K)); out = [K[0]]
    for a, b in zip(K, K[1:]): n = max(1, math.ceil((real(b) - real(a)) / step - .30)); out += [a + (b - a) * i / n for i in range(1, n + 1)]
    return out
def RY(q, hem, keep=(), far=(), far3=()):
    """Heights of the rows of a trunk: the hem, the armhole, what a cut needs (keep; from afar only `far`), and evenly filled in between."""
    K = {hem, 4.30, *(keep if q < 2 else far if q == 2 else far3), *((CUT,) if q < 3 and hem < CUT - .3 else ())}; g = (.33, .54, .95, 1.6)[q]; c = min([k for k in K if k >= HIP]); a = fill([k for k in K if k < c] + [c], g * 1.45, up)[:-1] + fill([k for k in K if k >= c], g, up); return a + [4.52, 4.72]
def rows_(q, hem, off, keep=(), far=(), far3=()): return [(y, off(y) if not hasattr(off, "both") else (lambda t, y=y: off.both(t, y))) for y in RY(q, hem, keep, far, far3)]
class both:
    """A distance that depends on direction and height."""
    def __init__(s, fn): s.both = fn
def arms_(q, off, end=1.95, keep=(), far=()):
    """Rows of a sleeve: closer together at the elbow."""
    K = {.05, end, *((.30,) if q == 1 else ()), *(keep if q < 2 else far if q == 2 else ())}; a = fill(K | ({.96, 1.20} if q == 0 else {1.05}), (.34, .62, 1.2, 1.2)[q], lambda d: d); return [(d, off(d)) for d in a]
n4 = lambda q, *a: a[min(q, len(a) - 1)]
def buttons(s, Y, dx=.0, r=.026, slot="button", h=.015, side="L", k=7):
    """Buttons at pattern heights Y: dx beside the front edge (0: on the middle line)."""
    P, _, V = s.chain(side)
    for y in Y: i = int(np.argmin([abs(v - y) for v in V])); a = P[i]; t = math.atan2(a[0], a[2]) if dx else 0; p, n = s.on(t + (dx if side == "L" else -dx) / max(.2, math.hypot(a[0], a[2])), y, .002 if dx else .010); s.stud(p, n, r, slot, h, k)
def zip_(s, y0, y1, slot="metal", w=.030, both_=True, sec=Shell.FLAT):
    for sd in ("LR" if both_ else "L"): P, N, _ = s.chain(sd, y0, y1); (s.strip(P, N, w, .014, slot, .9, shift=-.38 if sd == "L" else .38, sec=sec) if len(P) > 1 else None)
def bk(a, b): return lambda t: lerp(a, b, smooth(.9, 1.9, SIDE(t)))      # a in front, b behind
flap = lambda drop=.25: (lambda a, b: (a, b - drop * (1 - abs(a)) * (b < 0)))           # a flap with a point in the middle
soft = lambda a, b: (a * (1 - .10 * (b < -.9)), b * (1 - .06 * (abs(a) > .9)))          # rounded lower corners

@part("jacket:cardigan")
def cardigan(B, q):
    """A soft buttoned cardigan: deep V, knitted band all round the opening, ribbed hem and cuffs that gather the wool, two sagging pockets."""
    d = bend((2.80, .092), (2.95, .094), (2.985, .124), (3.30, .116), (3.62, .094), (4.08, .074), (4.52, .062), (4.72, .057)); a = bend((.05, .040), (.5, .038), (1.1, .058), (1.60, .092), (1.72, .094), (1.755, .044), (1.96, .040))
    s = Shell(B, q, rows_(q, 2.80, d, (2.95, 2.985), (2.95,)), bend((2.80, .085), (3.1, .045), (3.75, .042), (4.0, .06), (4.72, .165), (4.95, .175)), [(-.045, .074), (-.012, .052)], arms_(q, a, keep=(1.60, 1.72, 1.755), far=(1.70,)), over_tips=False)
    s.paint(lambda ar, t, y: ("jacket2", 1.0) if (y > 1.75 if ar else y < 2.96) else None); s.hem(.018, .05, collar=False)
    if q < 3: P, N = s.rim(every=n4(q, 1, 1)); s.strip(P, N, n4(q, .118, .118, .13), .018, "jacket2", sec=s.SOFT if q == 0 else s.FLAT, shift=.42, lay=q == 0)
    if q < 2:
        buttons(s, (3.88, 3.60, 3.32, 3.05)[::1 if q == 0 else 2], .055, .030, "button", .030)
        for g in (1, -1): s.patch(g * .72, 3.20, .32, .30, h=.020, n=n4(q, (4, 3), (2, 1)), shape=soft, h2=lambda a, b: .016 + .018 * (1 - a * a) * (b > -.2)); s.line([(g * (.72 + x), 3.325) for x in (-.27, 0, .27)], .045, .036, "jacket2", 1.0, n4(q, 5, 2), sec=s.FLAT)
    return s.m, opts(q=q, sheet=jsheet("knit", skirt="knit"), mats={"jacket": ["knit", .95], "jacket2": ["rib", .95]})

@part("jacket:longcardigan")
def longcardigan(B, q):
    """A long open cardigan that falls to the knee: broad shawl band, corners hanging lower in front, big patch pockets, wide sleeves with turned cuffs."""
    d = bend((1.8, .075), (3.10, .100), (3.62, .098), (4.08, .078), (4.52, .062), (4.72, .057)); a = bend((.05, .042), (.6, .046), (1.1, .070), (1.55, .104), (1.60, .106), (1.62, .128), (1.86, .140))
    s = Shell(B, q, rows_(q, 1.92, d, (3.08,), (3.08,)), bend((1.8, .21), (3.1, .19), (4.0, .17), (4.72, .175), (4.95, .175)), [(-.03, .084), (.045, .070)], arms_(q, a, 1.86, keep=(1.60, 1.63), far=(1.55,)), drape=1.0, flare=lambda t: .035, wave=(.045, 7, .4), shape=lambda p, t, y: p - V3(0, .30 * smooth(.95, .35, abs(t)) * smooth(3.2, 1.92, y), 0), over_tips=False)
    s.paint(lambda ar, t, y: ("jacket", 1.06) if (y > 1.61 if ar else y < 2.05) else None); s.hem(.020, .05, collar=False)
    P, N = s.rim(every=n4(q, 1, 1, 2)); w = lambda v: .17 + .12 * smooth(.16, .34, v) * smooth(.84, .66, v); s.strip(P, N, w, .030, "jacket", 1.08, sec=s.ROLL if q == 0 else s.FLAT, shift=.42, lay=q < 2, soft=(4, 2, 1, 1)[q])
    if q < 2: # the band at the hem, and a low belt of the same wool that gathers the back
        s.belt(3.42, .13, n4(q, .026, .046), tone=1.06, n=n4(q, 9, 5), t0=pi - .80, t1=pi + .80, sec=s.SOFT if q == 0 else s.FLAT); [s.stud(*s.on(pi + g * .72, 3.42, .024), .034, "jacket2", .014, n4(q, 8, 6)) for g in (1, -1)]
        for g in (1, -1): s.patch(g * .78, 2.72, .36, .40, h=.018, n=n4(q, (4, 3), (2, 1)), shape=soft, h2=lambda a, b: .014 + .022 * (1 - a * a) * (b > .1), tone=1.0); s.line([(g * (.78 + x), 2.885) for x in (-.27, 0, .27)], .060, .040, "jacket", 1.10, n4(q, 5, 2), sec=s.FLAT)
    return s.m, opts(q=q, uv=cuv(flip=True), sheet=jsheet("knit"), mats={"jacket": ["knit", .95]})

@part("jacket:blazer")
def blazer(B, q):
    """A fitted blazer: firm shoulders, notched lapels, one button, fronts cut away round below it, flap pockets, vent."""
    d = bend((2.68, .112), (3.10, .110), (3.40, .094), (3.62, .080), (4.08, .068), (4.52, .062), (4.72, .062)); a = bend((.05, .060), (.13, .044), (.6, .036), (1.1, .042), (1.6, .040), (1.96, .044))
    s = Shell(B, q, rows_(q, 2.68, d, (3.44, 3.62), (3.50,)), lambda y: .0 if 3.42 < y < 3.64 else bend((2.6, .23), (2.85, .105), (3.1, .045), (3.42, .015))(y) if y < 3.5 else bend((3.62, .01), (4.30, .125), (4.72, .175), (4.95, .19))(y), [(-.03, .080), (.012, .068)], arms_(q, a, 1.95, keep=(.13,)), drape=.55, shape=lambda p, t, y: p + V3(0, .10 * smooth(.42, .12, abs(t)) * smooth(2.95, 2.68, y), 0))
    s.hem(.018, .06); tip = (.415, up(4.42))
    for sd in "LR": s.lapel(sd, 3.63, 4.86, tip, bulge=.045, n=(9, 5, 3, 2)[q], u=(0, .10, .34, .68, 1) if q == 0 else (0, .3, 1))
    s.collar(.86, (-.02, .115), (.082, .066), (.135, .150), n=(22, 12, 8, 6)[q], tipdir=(1, .12, 0))
    if q < 2:
        buttons(s, (3.53,), .0, .032, "jacket2", .022, k=8)
        for g in (1, -1): s.patch(g * .74, 3.16, .32, .105, tone=1.05, h=.020, n=n4(q, (4, 2), (2, 1)), shape=lambda a, b, g=g: (a, b + .16 * a * g))
        s.patch(.46, 4.16, .19, .045, tone=1.06, h=.014, n=(2, 1), shape=lambda a, b: (a, b + .5 * a))
    if q == 0:
        s.line([(pi, 3.30), (pi, 3.0), (pi, 2.70)], .022, .012, tone=.62, n=6)
        for g in (1, -1): s.line([(g * 2.15, 4.24), (g * 2.35, 3.8), (g * 2.30, 3.3), (g * 2.36, 2.72)], .016, .008, tone=.86, n=13)
    return s.m, opts(q=q, uv=cuv(flip=True), sheet=jsheet(skirt="jacket"), mats={"jacket": ["wool", .86], "jacket2": ["plain", .40]})

@part("jacket:denim")
def denim(B, q):
    """A short square denim jacket: pointed collar, yoke seam, two chest pockets with pointed flaps, V seams, waistband and cuffs with metal studs."""
    d = bend((2.96, .100), (3.12, .106), (3.14, .138), (3.45, .126), (3.72, .102), (4.08, .082), (4.52, .066), (4.72, .062)); a = bend((.05, .054), (.13, .046), (.6, .046), (1.1, .064), (1.66, .080), (1.735, .082), (1.75, .056), (1.94, .062))
    s = Shell(B, q, rows_(q, 2.96, d, (3.12, 3.14), ()), bend((2.96, .085), (3.6, .075), (4.3, .105), (4.72, .150), (4.95, .17)), [(-.03, .080), (.012, .068)], arms_(q, a, 1.94, keep=(.13, 1.66, 1.735, 1.752), far=(1.7,)), drape=.95)
    s.paint(lambda ar, t, y: ("jacket", 1.10) if (y > 1.75 if ar else y < 3.13) else ("jacket", 1.05) if not ar and y > 4.31 else None); s.hem(.020, .06)
    s.collar(.70, (-.02, .105), (.082, .068), (.150, .205), n=(16, 12, 8, 6)[q], tipdir=(1, -.52, .10), tone=1.06)
    if q < 2:
        for sd in "LR": P, N, _ = s.chain(sd, 2.9, 4.86); s.strip(P[::n4(q, 2, 1)], N[::n4(q, 2, 1)], .085, .012, tone=1.10, shift=.45 if sd == "L" else -.45)
        buttons(s, (4.36, 3.94, 3.50, 3.05) if q == 0 else (3.9,), .045, .022, "metal", .028)
        for g in (1, -1):
            s.patch(g * .60, 4.00, .25, .24, h=.012, n=n4(q, (3, 2), (1, 1)), shape=lambda a, b: (a * (1 - .16 * (b < -.5)), b - .22 * (1 - abs(a)) * (b < -.9))); s.patch(g * .60, 4.155, .275, .105, tone=1.10, h=.024, n=n4(q, (4, 1), (2, 1)), shape=lambda a, b: (a, b - .55 * (1 - abs(a)) * (b < 0)))
    if q == 0:
        for g in (1, -1):
            p, n = s.on(g * .60, 4.11, .022); s.stud(p, n, .018, "metal", .010, 6)
            for x in (.46, .74): s.line([(g * x, 3.87), (g * lerp(x, .60, .55), 3.18)], .016, .008, "jacket2", .94, 5)
            s.line([(g * t, 4.27) for t in (.34, .60, 1.0, 1.25)], .016, .008, "jacket2", .94, 7); s.line([(g * 2.30, 4.26), (g * 2.52, 3.72), (g * 2.66, 3.18)], .016, .011, "jacket2", .94, 7)
        s.line([(pi + t, 4.40 - .10 * (1 - abs(t) / 1.15)) for t in (-1.15, -.6, 0, .6, 1.15)], .016, .011, "jacket2", .94, 9); s.belt(3.15, .016, .011, "jacket2", .94, 11, t0=1.7, t1=TAU - 1.7, sec=s.THIN)
    return s.m, opts(q=q, sheet=jsheet("torso"), mats={"jacket": ["twill", .90], "jacket2": ["plain", .7]})

@part("jacket:leather")
def leather(B, q):
    """A short leather jacket: the zip runs slanting, wide pointed lapels, slanting zip pockets, belt with a buckle at the hem, zips at the wrists."""
    d = bend((2.95, .100), (3.12, .098), (3.45, .088), (3.72, .082), (4.08, .072), (4.52, .062), (4.72, .062)); a = bend((.05, .060), (.13, .044), (.6, .036), (1.1, .046), (1.6, .042), (1.95, .046)); m_ = bend((2.95, -.02), (3.5, .05), (4.1, .14), (4.72, .10), (4.95, 0)); g_ = bend((2.95, .070), (3.6, .055), (4.1, .070), (4.72, .16), (4.95, .19))
    s = Shell(B, q, rows_(q, 2.95, d, (3.10,), ()), lambda y: (m_(y) + g_(y), m_(y) - g_(y)), [(-.03, .080), (.012, .068)], arms_(q, a, 1.95, keep=(.13,)), drape=.7)
    s.hem(.022, .06)
    for sd, w_ in (("L", (.455, up(4.44))), ("R", (.44, up(4.50)))): s.lapel(sd, 3.86, 4.86, w_, bulge=.02, n=(8, 5, 3, 2)[q], u=(0, .10, .34, .68, 1) if q == 0 else (0, .3, 1), roll=.036, tone=1.06)
    s.collar(.84, (-.02, .115), (.082, .066), (.140, .175), n=(22, 12, 8, 6)[q], tipdir=(1, .02, 0), tone=1.05)
    if q < 2:
        zip_(s, 2.9, 3.90)
        for g in (1, -1): s.line([(g * .66, 3.56), (g * .80, 3.44), (g * .96, 3.30)], .046, .012, "jacket", .8, n4(q, 5, 3), sec=s.FLAT); s.line([(g * .67, 3.555), (g * .80, 3.44), (g * .95, 3.305)], .018, .018, "metal", 1.0, n4(q, 5, 2))
        s.belt(3.04, .115, .022, tone=.86, n=n4(q, 22, 12), t0=.30, t1=TAU - .42)
    if q == 0:
        p, n = s.on(.34, 3.04, .030); x = unit(np.cross(V3(0, 1, 0), n)); y = np.cross(n, x); tube([p + (x * a_ + y * b_) * .072 for a_, b_ in ((-.7, -1), (.7, -1), (.7, 1), (-.7, 1), (-.7, -1))], .011, 4, m=s.m, slot="metal", reg="torso", caps=(False, False), up=n, w=s.w(p))
        for g in (1, -1): s.line([(g * t, 4.30 - .05 * math.sin(t)) for t in (.62, .95, 1.22)], .016, .007, tone=.74, n=5); s.line([(pi + g * t, 4.42) for t in (0, .5, 1.05)], .022, .012, tone=.84, n=8)
        for g in (1, -1): # zips at the wrists, on the outside of the arm
            P, N = [], []
            for d_ in (1.62, 1.72, 1.82, 1.92): p, n = B.arm(d_, a(d_) + .004)[1], unit(V3(.6, .6, .55)); P.append(p * V3(g, 1, 1)); N.append(n * V3(g, 1, 1))
            s.strip(P, N, .026, .012, "metal", .95, reg="torso")
    return s.m, opts(q=q, uv=cuv(flip=True), sheet=jsheet("torso"), mats={"jacket": ["leather", .40]})

@part("jacket:bomber")
def bomber(B, q):
    """A short bomber jacket, full above its ribbed hem and cuffs, raglan seams, ribbed collar, closed zip, a pocket on the sleeve."""
    d = bend((2.94, .090), (3.10, .092), (3.14, .172), (3.36, .178), (3.72, .132), (4.08, .094), (4.52, .070), (4.72, .062)); a = bend((.05, .046), (.5, .056), (1.1, .084), (1.50, .112), (1.70, .110), (1.765, .044), (1.96, .042))
    s = Shell(B, q, rows_(q, 2.94, d, (3.10, 3.15, 3.40), (3.10, 3.28, 4.14)), lambda y: 0 if y < 4.20 else bend((4.20, .008), (4.72, .085), (4.95, .10))(y), [(-.03, .078), (.012, .066)], arms_(q, a, keep=(1.50, 1.70, 1.765), far=(1.55,)), drape=1.0, disp=(lambda t, y: .010 * math.sin(11 * t) * smooth(3.17, 3.24, y) * smooth(3.55, 3.30, y)) if q == 0 else None, adisp=(lambda e, a_: .008 * math.sin(4 * a_ + 1) * smooth(1.5, 1.68, e) * (e < 1.74)) if q == 0 else None)
    s.paint(lambda ar, t, y: ("jacket2", 1.0) if (y > 1.75 if ar else y < 3.12) else None); s.hem(.020, .05)
    s.stand(.36, [(-.03, bk(.100, .108), "jacket2"), (.05, bk(.106, .122), "jacket2"), (.130, bk(.100, .114), "jacket2"), (.148, bk(.088, .100), "jacket2"), (.130, bk(.074, .084), "jacket2"), (.03, .070, "jacket2")] if q == 0 else [(-.03, bk(.082, .110), "jacket2"), (.14, bk(.098, .112), "jacket2"), (.12, .072, "jacket2")], (20, 11, 8, 6)[q], front=.85)
    if q < 2:
        P, N = zip(*[s.on(0, y) for y in np.linspace(2.97, 4.20, n4(q, 9, 4))]); s.strip(list(P), list(N), .085, .010, tone=.92); s.strip(list(P), list(N), .026, .018, "metal"); zip_(s, 4.24, 4.95, w=.026)
        for g in (1, -1): s.line([(g * .60, 3.52), (g * .74, 3.40), (g * .86, 3.27)], .055, .016, tone=.82, n=n4(q, 4, 2), sec=s.FLAT)
    if q == 0:
        for g in (1, -1): s.line([(g * .46, 4.76), (g * .78, 4.58), (g * 1.04, 4.38), (g * 1.16, 4.22)], .016, .011, tone=.80, n=8); s.line([(pi - g * .42, 4.76), (pi - g * .74, 4.58), (pi - g * 1.02, 4.38), (pi - g * 1.18, 4.20)], .018, .015, tone=.80, n=9)
        at = lambda a_, b_: (lambda P, k: (P, unit(P - (SH + ARM_DIR * np.dot(P - SH, ARM_DIR)))))(lerp(B.arm(.62 - b_ * .13, .070)[0], B.arm(.62 - b_ * .13, .070)[1], .55 + a_ * .50), 0); s.patch(0, 4, 1, 1, h=.014, n=(3, 3), at=at, tone=1.05); P, N = zip(*[at(x, .30) for x in (-.8, 0, .8)]); s.strip([p + n * .012 for p, n in zip(P, N)], list(N), .022, .010, "metal")
    return s.m, opts(q=q, sheet=jsheet(), mats={"jacket": ["plain", .60], "jacket2": ["rib", .92]})

def quilt(B, q, hem, n, front, neck, arms, base, deep, yoke=.7, **k):
    """Rolls of down: n rolls between hem and armhole (equal in real height), two above. -> Shell, seams. Afterwards s.seams(seams) makes the stitching sharp."""
    n = min(n, 3) if q > 1 else n; SE = [dn(y) for y in np.linspace(up(hem), up(4.30), n + 1)] + [4.52, 4.72]; mid = [dn((up(a) + up(b)) / 2) for a, b in zip(SE[:n], SE[1:n + 1])]
    def relief(t, y): Y = up(y); i = min(range(len(SE)), key=lambda j: abs(up(SE[j]) - Y)); e = abs(Y - up(SE[i])); h = .5 * ((up(SE[1]) - up(SE[0])) if y < 4.30 else .21); x = min(1, e / h); r = int(np.searchsorted([up(v) for v in SE], Y)); return deep * (1 - (1 - x) ** 2.5) * (1 if y < 4.31 else yoke * smooth(4.88, 4.72, y)) * (1 + .14 * math.sin(5 * t + 2.3 * r) + .10 * math.sin(11 * t - 1.7 * r)) * (1 - .30 * gauss(t, .50) - .25 * gauss(SIDE(t) - 2.62, .34))      # flatter where the ends of a scarf hang
    room = lambda t, y: lerp(max(.086, float(FRONT(y)[0]) + .004), float(BACK(y)[0]) + .004, smooth(1.35, 2.0, SIDE(t)))      # the seams keep the distance that a thick top needs, or the rolls behind would be pressed flat
    base_ = base; b2 = lambda t, y: max(base_(y), room(t, y)) - .020 * gauss(t, .50) * smooth(3.8, 4.1, y) * bool(arms)      # flatter in front of the chest: a scarf hangs there
    return Shell(B, q, [(y, (lambda t, y=y: b2(t, y) + (deep * .5 if q > 2 else 0))) for y in (sorted(set(SE + mid)) if q < 3 else [SE[0], 3.6, 4.30, 4.52, 4.72])], front, neck, arms, drape=1.0, relax=2, disp=relief if q < 3 else None, **k), SE

@part("jacket:puffer")
def puffer(B, q):
    """A down jacket: thick rolls of quilting round body and sleeves, a high soft collar, an open zip, slanting pockets."""
    AE = [.10, .56, 1.01, 1.46, 1.90]; base = bend((2.85, .104), (3.6, .090), (4.1, .074), (4.72, .062)); x_ = lambda d: min(1, min(abs(d - e) for e in AE) / .225)
    A = [(.05, .056)] + [(d, .052) for d in sorted(AE + [(a + b) / 2 for a, b in zip(AE, AE[1:])])] + [(1.96, .040)][:q == 0 or 0] if q < 2 else [(.05, .070), (.65, .088), (1.21, .058), (1.40, .086), (1.94, .060)] if q == 2 else [(.05, .075), (1.1, .080), (1.92, .066)]
    s, SE = quilt(B, q, 2.86, 5, bend((2.86, .080), (4.1, .060), (4.5, .085), (4.95, .12)), [(-.03, .078), (.012, .070)], A, base, .072, adisp=(lambda d, a: .058 * (1 - (1 - x_(d)) ** 2.5) * (d < 1.92) * (1 + .14 * math.sin(3 * a + 5 * d))) if q < 2 else None)
    s.hem(.030, .05); R = [(-.03, bk(.100, .110)), (.03, bk(.110, .124)), (.095, bk(.114, .120)), (.115, .100), (.165, .112), (.215, .098), (.215, .076), (.06, .066)] if q == 0 else [(-.03, bk(.090, .110)), (.06, bk(.108, .124)), (.19, .088)] if q == 1 else [(-.03, .072), (.10, .098), (.18, .068)]
    s.stand(.42, R, (13, 7, 8, 5)[q], front=.84)
    if q < 2: zip_(s, 0, 5, w=.032, sec=s.THIN if q == 0 else ((-1, .4), (1, .9)))
    if q == 0:
        for g in (1, -1): s.line([(g * .74, 3.52), (g * .84, 3.36), (g * .94, 3.20)], .036, .016, "jacket2", 1.0, 3, sec=s.FLAT)
    if q < 3: s.seams(SE[1:-1], AE if q < 2 else ())
    return s.m, opts(q=q, sheet=None, mats={"jacket": ["plain", .46], "jacket2": ["plain", .55]})

@part("jacket:raincoat")
def raincoat(B, q):
    """A shiny raincoat, wide towards the hem, hood lying on the back, closed flap with press studs, big flap pockets, tabs at the cuffs."""
    d = bend((2.0, .115), (3.10, .115), (3.62, .100), (4.08, .082), (4.52, .072), (4.72, .080)); a = bend((.05, .046), (.6, .050), (1.1, .070), (1.7, .080), (1.95, .086))
    s = Shell(B, q, rows_(q, 2.10, d, (), (3.1,)), None, [(-.03, .098), (.03, .092)], arms_(q, a), drape=1.0, flare=lambda t: .15 - .06 * math.cos(t) + .02 * math.cos(2 * t), wave=(.046, 6, .9))
    s.hem(.020, .06)
    # the hood: a pouch that hangs from the neckline, deep behind, running out into two flaps at the throat
    n = (22, 12, 8, 6)[q]; te = .13; A = [lerp(te, TAU - te, i / n) for i in range(n + 1)]; G = []
    for t in A:
        f = min(t, TAU - t); k = smooth(.5, 2.7, f); u = V3(math.sin(t), 0, math.cos(t)); e = MORE[q]; p0, p1, p2 = B.neck(t, -.02, .094 + e), B.neck(t, lerp(.070, .150, k), .092 + e), B.neck(t, lerp(.080, .165, k), .122 + e); o = p2 + u * lerp(.050, .150, k) + V3(0, -lerp(.10, .13, k), 0); lo = p2 + u * lerp(.050, .125, k) + V3(0, -lerp(.18, .47, k ** 1.4), 0); o, lo = s.rest(o, .035 + .05 * k), s.rest(lo, .030 + .035 * k); G.append([p0, p1, p2, (p2 + o) / 2 + V3(0, .022, 0) + u * .012, o, (o + lo) / 2 + (u + V3(0, .2, 0)) * .030 * k, lo, s.rest(lo - V3(0, .02, 0) - u * .02, .002)] if q < 2 else [p1, p2, o, lo])
    s.grid([list(r) for r in zip(*G)], "jacket", 1.03, w=s.nws)
    if q == 0: P = [(g[3] + g[2]) / 2 + V3(0, .012, 0) for g in G]; s.strip(P, [V3(0, 1, 0)] * len(P), .020, .008, "jacket2", 1.0, wts=s.nws)
    if q < 2:
        P, N = zip(*[s.on(.05, y) for y in np.linspace(2.13, 4.60, n4(q, 14, 6))]); s.strip(list(P), list(N), .135, .014, tone=1.05)
        for y in (4.48, 4.12, 3.76, 3.40, 3.04) if q == 0 else (4.4, 3.8, 3.2): p, nn = s.on(.05, y, .014); s.stud(p, nn, .026, "jacket2", .012, 7)
        for g in (1, -1): s.patch(g * .76, 2.92, .40, .17, tone=1.05, h=.026, n=n4(q, (4, 2), (2, 1)), shape=soft)
    if q < 2: s.line([(pi + g, 4.34 - .10 * math.cos(g * 1.3)) for g in (-1.15, -.6, 0, .6, 1.15)], .10, .013, tone=.95, n=n4(q, 15, 8), sec=s.FLAT)
    if q == 0:
        for g in (1, -1): p, nn = s.on(g * .76, 2.865, .026); s.stud(p, nn, .022, "jacket2", .010, 6)
        for g in (1, -1): # tabs at the cuffs
            P = [b * V3(g, 1, 1) for b in B.arm(1.80, a(1.80) + .006)[:4]]; N = [unit(p - (SH + ARM_DIR * ua(1.80)) * V3(g, 1, 1)) for p in P]; s.strip(P, N, .070, .014, tone=.94)
    return s.m, opts(q=q, sheet=jsheet(), mats={"jacket": ["plain", .30], "jacket2": ["plain", .45]})

@part("jacket:coat")
def coat(B, q):
    """A wool coat to the knee: broad lapels, skirt with real folds, flap pockets, big buttons, half belt over a deep pleat at the back, turned cuffs."""
    d = bend((1.6, .115), (3.10, .114), (3.40, .100), (3.62, .086), (4.08, .074), (4.52, .066), (4.72, .066)); a = bend((.05, .062), (.13, .048), (.6, .042), (1.1, .054), (1.60, .060), (1.625, .090), (1.92, .098)); fr = bend((1.6, .20), (2.8, .080), (3.45, .040), (3.75, .055), (4.30, .125), (4.72, .175), (4.95, .20))
    s = Shell(B, q, rows_(q, 1.70, both(lambda t, y: d(y) + .030 * smooth(1.9, 2.8, SIDE(t)) * smooth(3.7, 3.0, y)), (3.42, 3.62), (3.45,)), fr, [(-.03, .082), (.012, .070)], arms_(q, a, 1.92, keep=(.13, 1.60, 1.632), far=(1.6,)), drape=.75, flare=lambda t: .15 - .05 * math.cos(t) + .03 * math.cos(2 * t), wave=(.052, 6, .5))
    s.paint(lambda ar, t, y: ("jacket", 1.05) if ar and y > 1.62 else None); s.hem(.024, .07)
    for sd in "LR"[:2 * (q < 3)]: s.lapel(sd, 3.66, 4.86, (.47, up(4.40)), bulge=.05, n=(9, 5, 3, 2)[q], u=(0, .10, .34, .68, 1) if q == 0 else (0, .3, 1), roll=.036)
    s.collar(.86, (-.02, .130), (.084, .070), (.185, .190), n=(22, 12, 8, 6)[q], tipdir=(1, .02, 0), thick=.022)
    if q < 2:
        buttons(s, (3.58, 3.26, 2.94) if q == 0 else (3.5, 3.0), .10, .040, "jacket2", .018, k=8)
        for g in (1, -1): s.patch(g * .80, 3.12, .36, .14, tone=1.05, h=.024, n=n4(q, (4, 2), (2, 1)), shape=lambda a_, b, g=g: (a_, b + .14 * a_ * g))
        s.belt(3.56, .135, .020, tone=1.05, n=n4(q, 8, 4), t0=pi - .66, t1=pi + .66)
    if q == 0:
        for x in (-.52, .52): p, n = s.on(pi + x, 3.56, .022); s.stud(p, n, .032, "jacket2", .014, 8)
        s.line([(pi, 3.46), (pi, 2.6), (pi, 1.76)], .026, .012, tone=.62, n=9)
    return s.m, opts(q=q, uv=cuv(flip=True), sheet=jsheet(), mats={"jacket": ["wool", .92], "jacket2": ["plain", .42]})

def armhole(x, up_=0.0, front=.0, low=0.0):
    """The opening of a vest: x = how far in (-) or out (+) the shoulder ends, front: how far front and back edges go in, low: how much deeper under the arm."""
    return lambda k: ((x, up_, 0), (x - front * .3, up_, 0), (-front, 0, 0), (-front * .7, -low * .5, 0), (0.03, -low, 0), (-front * .7, -low * .5, 0), (-front, 0, 0), (x - front * .3, up_, 0))[k]

@part("jacket:waistcoat")
def waistcoat(B, q):
    """A suit waistcoat: deep V, five buttons, two points in front, four small pockets, smooth back with a strap and buckle."""
    d = bend((3.0, .108), (3.30, .098), (3.62, .092), (4.08, .066), (4.52, .054), (4.72, .052))
    s = Shell(B, q, rows_(q, 3.0, d, (), (3.50, 3.90)), lambda y: 0 if y < 4.02 else bend((4.02, .006), (4.30, .090), (4.72, .19), (4.95, .21))(y), [(-.055, .066), (-.035, .050)], None, drape=.6, shoulder=armhole(-.125, .0, .06, .03), shape=lambda p, t, y: p - V3(0, (.20 * gauss(abs(t) - .22, .20) - .05 * gauss(abs(t), .09)) * smooth(3.36, 3.0, y), 0), least=(.036, .042, .072, .086), room=-.004, over_tips=False)
    s.paint(lambda ar, t, y: ("jacket2", 1.0) if abs(t) > 1.515 or (y > 4.7 and abs(t) > 1.35) else None); s.hem(.016, .05, collar=False)
    if q < 2:
        s.line([(.03, y) for y in (4.0, 3.6, 3.14)], .020, .008, tone=.70, n=n4(q, 8, 3)); buttons(s, (3.94, 3.76, 3.58, 3.40, 3.22) if q == 0 else (3.85, 3.5, 3.2), .0, .024, "jacket2", .012)
        for g in (1, -1): s.patch(g * .62, 3.36, .24, .052, tone=1.08, h=.012, n=n4(q, (3, 1), (1, 1)), shape=lambda a, b, g=g: (a, b + .8 * a * g))
        if q == 0:
            for g in (1, -1): s.patch(g * .58, 3.98, .18, .045, tone=1.08, h=.012, n=(2, 1), shape=lambda a, b, g=g: (a, b + .8 * a * g))
        P, N = s.rim(3.95, n4(q, 1, 1)); s.strip(P, N, .034, .010, tone=1.08, shift=.45)
    if q == 0:
        s.belt(3.50, .075, .012, "jacket2", 1.10, 12, t0=1.75, t1=TAU - 1.75); p, n = s.on(pi - .1, 3.50, .016); s.patch(0, 0, 0, 0, "metal", h=.010, n=(1, 1), at=lambda a, b: (p + V3(a * .045, b * .055, 0), n))
    return s.m, opts(q=q, sheet=jsheet(skirt="jacket"), mats={"jacket": ["wool", .85], "jacket2": ["plain", .42]}, cover=VEST)

@part("jacket:puffervest")
def puffervest(B, q):
    """A padded gilet: four fat rolls, a smooth yoke in the second colour, a low collar, bound armholes, half open zip."""
    s, SE = quilt(B, q, 2.94, 4, lambda y: 0 if y < 3.9 else bend((3.9, .008), (4.72, .10), (4.95, .12))(y), [(-.03, .080), (.012, .070)], None, bend((2.9, .100), (3.6, .086), (4.1, .076), (4.72, .066)), .074, yoke=0, shoulder=armhole(-.125, -.02, .03, .05))
    s.paint(lambda ar, t, y: ("jacket2", 1.0) if y > 4.31 else None); s.hem(.034, .05); s.stand(.40, [(-.03, bk(.100, .108), "jacket2"), (.04, bk(.112, .128), "jacket2"), (.11, bk(.106, .122), "jacket2"), (.145, bk(.084, .098), "jacket2"), (.135, bk(.056, .070), "jacket2"), (.02, .056, "jacket2")] if q == 0 else [(-.03, bk(.082, .108), "jacket2"), (.08, bk(.108, .126), "jacket2"), (.14, .062, "jacket2")], (20, 11, 8, 6)[q], front=.85)
    if q < 2:
        P, N = zip(*[s.on(0, y) for y in np.linspace(3.0, 3.9, n4(q, 11, 5))]); s.strip(list(P), list(N), .050, .014, "metal"); zip_(s, 3.94, 4.95, w=.030); s.belt(4.32, .030, .012, "jacket", .85, n4(q, 9, 4), t0=.22, t1=1.05); s.belt(4.32, .030, .012, "jacket", .85, n4(q, 9, 4), t0=TAU - 1.05, t1=TAU - .22)
        s.patch(.55, 4.10, .20, .05, "jacket2", h=.030, n=(2, 1))
    if q < 3: s.seams(SE[1:5 if q < 2 else 4])
    return s.m, opts(q=q, sheet=None, mats={"jacket": ["plain", .48], "jacket2": ["suede", .85]}, cover=VEST)

@part("jacket:fleece")
def fleece(B, q):
    """A thick fluffy fleece: round and bulky, high collar turned out at the zip, smooth chest pocket and bindings in the second colour."""
    d = bend((2.90, .100), (2.98, .118), (3.30, .132), (3.62, .112), (4.08, .092), (4.52, .076), (4.72, .070)); a = bend((.05, .054), (.6, .064), (1.1, .080), (1.6, .088), (1.84, .080), (1.92, .056)); lump = lambda x, y, z: .5 * math.sin(17 * x + 5 * y) * math.sin(15 * y + 3 * x) + .5 * math.sin(23 * y - 11 * x + z)
    s = Shell(B, q, rows_(q, 2.90, d, (2.98,), (3.98,)), lambda y: 0 if y < 4.00 else bend((4.00, .008), (4.72, .10), (4.95, .13))(y), [(-.03, .086), (.012, .076)], arms_(q, a, 1.92, keep=(1.84,), far=(1.7,)), drape=1.0, disp=(lambda t, y: .016 * lump(t, y * 1.2, 0) * smooth(2.95, 3.05, y)) if q == 0 else None, adisp=(lambda e, b: .013 * lump(b * .4, e * 1.4, 1) * (e < 1.8)) if q == 0 else None)
    s.paint(lambda ar, t, y: ("jacket2", 1.0) if (y > 1.84 if ar else y < 2.98) else None); s.hem(.026, .05)
    s.stand(.40, [(-.03, bk(.103, .112)), (.04, bk(.114, .130)), (.13, bk(.122, .128)), (.20, .116), (.225, .094), (.205, .074), (.04, .068)] if q == 0 else [(-.03, bk(.088, .112)), (.08, bk(.114, .130)), (.21, .100), (.20, .060)] if q == 1 else [(-.03, .078), (.12, .106), (.20, .070)], (20, 11, 8, 6)[q], front=.86)
    if q < 2:
        P, N = zip(*[s.on(0, y) for y in np.linspace(2.92, 4.00, n4(q, 9, 4))]); s.strip(list(P), list(N), .062, .012, "jacket2"); s.strip(list(P), list(N), .022, .020, "metal"); zip_(s, 4.04, 4.95, "jacket2", .050)
        s.patch(.58, 4.02, .27, .25, "jacket2", h=.018, n=n4(q, (3, 3), (2, 1)), shape=soft); s.belt(4.30, .024, .012, "jacket2", 1.0, n4(q, 14, 7), t0=pi - 1.15, t1=pi + 1.15)
    if q == 0: s.line([(.42, 4.105), (.58, 4.105), (.74, 4.105)], .016, .026, "metal", 1.0, 3)
    return s.m, opts(q=q, uv=cuv(flip=True), sheet=jsheet("knit", None), mats={"jacket": ["fleece", .97], "jacket2": ["twill", .7]})

@part("jacket:uniform")
def uniform(B, q):
    """A neat uniform jacket of nobody in particular: closed front with gold buttons, belt with a buckle, skirt standing out below it, shoulder straps, four pockets."""
    d = bend((2.50, .150), (3.10, .135), (3.40, .106), (3.60, .078), (3.80, .078), (4.08, .076), (4.52, .066), (4.72, .068)); a = bend((.05, .066), (.13, .046), (.6, .038), (1.1, .044), (1.66, .050), (1.95, .058))
    s = Shell(B, q, rows_(q, 2.52, d, (3.52, 3.60, 3.68), (3.55,), (3.52, 3.70)), lambda y: 0 if y < 4.40 else bend((4.40, .008), (4.72, .10), (4.95, .125))(y), [(-.03, .080), (.012, .068)], arms_(q, a, 1.95, keep=(.13,)), drape=.6, flare=lambda t: .14 - .05 * math.cos(t), wave=(.020, 6, .5)); (s.paint(lambda ar, t, y: ("dark", 1.0) if not ar and 3.46 < y < 3.76 else None) if q == 3 else None); s.hem(.020, .06)
    for sd in "LR"[:2 * (q < 3)]: s.lapel(sd, 4.44, 4.88, (.335, up(4.56)), bulge=.02, n=(5, 4, 2, 2)[q], u=(0, .15, .5, 1) if q == 0 else (0, .4, 1), roll=.022)
    s.collar(.66, (-.02, .120), (.090, .078), (.130, .150), n=(20, 8, 8, 5)[q], tipdir=(1, -.18, .1))
    if q < 3: s.belt(3.60, n4(q, .105, .105, .12), n4(q, .032, .030, .030), "dark", 1.0, (26, 10, 8, 6)[q])

    if q < 3:
        P, N = zip(*[s.on(.045, y) for y in np.linspace(2.56, 4.40, n4(q, 12, 4, 3))]); s.strip(list(P), list(N), .020, .008, tone=.72) if q < 2 else None
        for y in (4.30, 4.02, 3.76, 3.36) if q == 0 else (4.3, 3.95, 3.36) if q == 1 else (): p, n = s.on(0, y, .006); s.stud(p, n, .030, "gold", .018, 8 if q == 0 else 6)
    if q < 2:
        p, n = s.on(0, 3.60, .034); s.patch(0, 0, 0, 0, "gold", h=.014, n=(1, 1), at=lambda a_, b: (p + V3(a_ * .075, b * .062, 0), n))
        for g in (1, -1):
            s.patch(g * .60, 4.02, .23, .22, h=.016, n=n4(q, (3, 2), (1, 1)), shape=soft); s.patch(g * .60, 4.155, .255, .085, tone=1.08, h=.026, n=n4(q, (4, 1), (2, 1)), shape=flap(.5)); s.patch(g * .74, 3.16, .33, .11, tone=1.08, h=.024, n=n4(q, (4, 1), (2, 1)), shape=flap(.4))
            a0, a1 = s.near(B.neck(g * 1.45, -.02, .15))[0], s.near(V3(g * (SH[0] - .02), SH[1] + .06, SH[2]))[0]; P, Ne = zip(*[s.near(lerp(a0, a1, i / 4) + V3(0, .04, 0)) for i in range(0, 5, n4(q, 1, 2))]); P = list(P); s.strip(P, list(Ne), .105, .020, tone=1.10)
            if q == 0:
                pp, nn = s.on(g * .60, 4.125, .026); s.stud(pp, nn, .016, "gold", .010, 6); s.stud(P[0] + V3(g * .035, .018, 0), V3(0, 1, 0), .018, "gold", .010, 6)
                for e in (1.70, 1.76): L = [b * V3(g, 1, 1) for b in B.arm(e, a(e) + .003)]; s.strip(L, [unit(b - (SH + ARM_DIR * ua(e)) * V3(g, 1, 1)) for b in L], .022, .006, "jacket2", 1.0, closed=True, sec=s.THIN)
    return s.m, opts(q=q, sheet=jsheet(skirt="jacket"), mats={"jacket": ["twill", .80], "dark": ["leather", .45]})

@part("jacket:labcoat")
def labcoat(B, q):
    """A white coat: straight and thin, narrow lapels, breast pocket with a pen, two large pockets, back belt and vent, sleeves a little too wide."""
    d = bend((1.7, .110), (3.10, .112), (3.62, .102), (4.08, .078), (4.52, .062), (4.72, .057)); a = bend((.05, .044), (.6, .044), (1.1, .064), (1.6, .072), (1.95, .082))
    s = Shell(B, q, rows_(q, 1.84, d, (), (3.1,)), bend((1.7, .17), (2.4, .10), (3.1, .055), (3.7, .055), (4.30, .10), (4.72, .16), (4.95, .185)), [(-.03, .080), (.012, .068)], arms_(q, a), drape=1.0, flare=lambda t: .055, wave=(.030, 5, 1.3)); s.hem(.014, .05)
    for sd in "LR": s.lapel(sd, 3.95, 4.86, (.365, up(4.50)), bulge=.015, n=(7, 4, 3, 2)[q], u=(0, .12, .4, 1) if q == 0 else (0, .3, 1), roll=.020, gap=.010)
    s.collar(.84, (-.02, .110), (.082, .066), (.125, .130), n=(20, 11, 8, 6)[q], tipdir=(1, .10, 0), thick=.012)
    if q < 2:
        for sd in "LR": P, N, _ = s.chain(sd, 1.80, 3.95); s.strip(P[::n4(q, 2, 1)], N[::n4(q, 2, 1)], .080, .012, tone=.98, shift=.45 if sd == "L" else -.45)
        buttons(s, (3.84, 3.46, 3.08, 2.70) if q == 0 else (3.8, 3.2), .045, .026, "white", .020)
        for g in (1, -1): s.patch(g * .76, 2.86, .36, .38, h=.014, n=n4(q, (4, 3), (2, 1)), tone=.97, h2=lambda a_, b: .010 + .024 * (1 - a_ * a_) * (b > .3), shape=soft)
        s.patch(.52, 4.04, .20, .20, h=.012, n=n4(q, (3, 2), (1, 1)), tone=.97, shape=soft); s.belt(3.52, .10, .014, tone=.97, n=n4(q, 9, 4), t0=pi - .75, t1=pi + .75)
    if q == 0:
        p, n = s.on(.46, 4.13, .020); tube([p - V3(0, .06, 0), p + V3(.004, .045, .004)], .011, 5, m=s.m, slot="blue", reg="torso", w=s.w(p))
        for x in (-.62, .62): p, n = s.on(pi + x, 3.52, .016); s.stud(p, n, .022, "white", .012, 7)
        s.line([(pi, 3.0), (pi, 2.4), (pi, 1.88)], .020, .010, tone=.70, n=7)
    return s.m, opts(q=q, sheet=jsheet("torso"), mats={"jacket": ["cotton", .84]})

@part("jacket:smock")
def smock(B, q):
    """A painter's smock: gathered below a round yoke, big round collar, puffed sleeves in a tight band, patch pockets, splashes of paint."""
    d = bend((2.2, .130), (3.10, .140), (3.62, .138), (4.08, .108), (4.40, .076), (4.52, .066), (4.72, .057)); a = bend((.05, .056), (.35, .072), (.8, .076), (1.1, .096), (1.40, .122), (1.60, .098), (1.655, .044), (1.80, .042))
    s = Shell(B, q, rows_(q, 2.28, d, (), (3.1,)), None, [(-.03, .070), (.010, .052)], arms_(q, a, 1.80, keep=(1.40, 1.60, 1.655), far=(1.45,)), drape=1.0, flare=lambda t: .12 - .03 * math.cos(t), wave=(.055, 8, .2), cut=4.33, disp=(lambda t, y: .014 * math.cos(24 * t) * smooth(4.45, 4.25, y) * smooth(3.5, 4.1, y)) if q == 0 else None, adisp=(lambda e, b: .012 * math.cos(6 * b) * smooth(1.40, 1.60, e) * (e < 1.65)) if q == 0 else None)
    s.paint(lambda ar, t, y: ("jacket", 1.06) if ar and y > 1.65 else None); s.hem(.016, .05)
    n = (24, 14, 8, 6)[q]; W_ = lambda f: .235 + .03 * math.cos(2 * f); G = []      # a flat round collar in two halves
    for t in [lerp(.05, TAU - .05, i / n) for i in range(n + 1)]:
        f = min(t, TAU - t); u = V3(math.sin(t), 0, math.cos(t)); a0, b0 = B.neck(t, -.01, .058 + MORE[q]), B.neck(t, .035, .062 + MORE[q]); w_ = W_(f) * smooth(-.02, .30, f) ** .5; o = s.rest(b0 + u * w_ * .8 - V3(0, w_ * .55, 0), .016); G.append([a0, b0, s.rest((b0 + o) / 2 + V3(0, .02, 0), .024), o, s.rest(o, .001)] if q < 2 else [a0, b0, o])
    s.grid([list(r) for r in zip(*G)], "jacket", 1.08, w=s.nws)
    if q < 2:
        Y_ = sorted((math.atan2(s.m.v[i][0], s.m.v[i][2] + .02), dn(s.m.v[i][1])) for i in range(len(s.y0)) if abs(s.y0[i] - 4.30) < .055 and not s.arm[i] and abs(s.m.v[i][0]) < .40); yk = lambda t: float(np.interp(wrap(t), [a_ for a_, _ in Y_], [b_ for _, b_ in Y_], period=TAU))
        s.belt(yk, .034, .014, tone=.88, n=n4(q, 14, 7), t0=pi - 1.22, t1=pi + 1.22); s.belt(yk, .034, .014, tone=.88, n=n4(q, 11, 5), t0=-1.12, t1=1.12)
        for g in (1, -1): s.patch(g * .72, 2.86, .38, .36, h=.018, n=n4(q, (4, 3), (2, 1)), shape=soft, h2=lambda a_, b: .014 + .024 * (1 - a_ * a_) * (b > .3), tone=1.03)
    if q < 3:
        for t, y, r, c, sd in ((.30, 3.62, .070, "red", 1), (-.42, 3.95, .052, "blue", 2), (.10, 3.20, .046, "yellow", 3), (.86, 2.90, .050, "yellow", 4), (-.62, 2.80, .062, "red", 5), (-.22, 2.62, .045, "green", 6), (.50, 4.10, .034, "green", 7), (-.10, 3.70, .028, "yellow", 8))[:n4(q, 8, 5, 3)]:
            k = n4(q, 13, 7, 5); r *= n4(q, 1.05, 1.1, 1.4); h_ = n4(q, .017, .024, .034); lay = lambda x, z, h: s.on(t + x / .55, dn(up(y) + z), h)[0]; rad = lambda a: r * (1 + .17 * math.sin(2 * a + sd) + .12 * math.sin(5 * a + 2.1 * sd)); I = s.m.ring([lay(math.cos(a) * rad(a), math.sin(a) * rad(a), h_) for a in [TAU * i / k for i in range(k)]], s.w(lay(0, 0, 0))); c0 = s.m.vert(lay(0, 0, h_ + .010), s.m.w[I[0]]); [s.m.face((I[i], I[(i + 1) % k], c0), slot=c, reg="torso") for i in range(k)]
    return s.m, opts(q=q, uv=cuv(turn=False, start=4.26), sheet=jsheet(), mats={"jacket": ["canvas", .88], "red": ["plain", .42], "blue": ["plain", .42], "yellow": ["plain", .42], "green": ["plain", .42]})

@part("jacket:hivis")
def hivis(B, q):
    """A safety vest: a light square shell that stands out over the shoulders, V neck, zip, broad reflecting bands round the body and over the shoulders, dark binding."""
    d = bend((2.80, .126), (3.10, .126), (3.62, .118), (4.08, .092), (4.52, .072), (4.72, .066))
    s = Shell(B, q, rows_(q, 2.84, d, (3.14, 3.27, 3.60, 3.73), (3.14, 3.27, 3.60, 3.73, 4.0), (3.58, 3.76)), lambda y: 0 if y < 4.24 else bend((4.24, .008), (4.72, .14), (4.95, .17))(y), [(-.05, .078), (-.03, .062)], None, drape=1.0, shoulder=armhole(-.055, -.02, .0, .15), room=.026); s.paint(lambda ar, t, y: ("steel", 1.0) if 3.14 < y < 3.27 and q < 3 or 3.58 < y < 3.76 else None); s.hem(.010, .04, collar=False)
    if q < 2: P, N = zip(*[s.on(0, y) for y in np.linspace(2.88, 4.24, n4(q, 9, 4))]); s.strip(list(P), list(N), .034, .014, "dark")

    for g in (1, -1): # over the shoulders, from the upper band in front to the upper band behind
        L = [V3(g * .30, up(y), .6) for y in np.linspace(3.72, 4.66, n4(q, 7, 4, 2))] + [V3(g * .34, up(4.86), .10), V3(g * .35, up(4.94), -.08), V3(g * .33, up(4.82), -.28)][:n4(q, 3, 3, 1, 1)]  + [V3(g * .30, up(y), -.7) for y in np.linspace(4.55, 3.72, n4(q, 6, 4, 2))]; P, N = [], []
        for p in L: a, nn = s.on_x(p[0], p[1], 0, 1 if p[2] > 0 else -1) if abs(p[2]) > .5 else s.near(p + V3(0, .1, 0)); P.append(a); N.append(nn)
        if q < 2: s.strip(P, N, .115, n4(q, .034, .040), "steel", 1.0)
    return s.m, opts(q=q, uv=cuv(flip=True), sheet=jsheet("torso", skirt="torso"), mats={"jacket": ["twill", .60], "jacket2": ["twill", .7], "steel": ["plain", .38, .45]}, cover=VEST)

@part("jacket:robe")
def robe(B, q):
    """A thick dressing gown to the calf: broad shawl collar, wide sleeves with turned cuffs and pocket edges in the second colour, a tied belt."""
    d = bend((1.0, .125), (3.10, .130), (3.40, .125), (3.58, .092), (3.66, .092), (3.85, .108), (4.08, .096), (4.52, .076), (4.72, .066)); a = bend((.05, .050), (.6, .068), (1.1, .098), (1.54, .118), (1.565, .146), (1.84, .156))
    s = Shell(B, q, rows_(q, 1.08, d, (3.42, 3.62), (3.62,)), lambda y: bend((1.0, .10), (2.2, .03), (2.7, .006))(y) if y < 2.7 else 0 if y < 3.68 else bend((3.68, .008), (4.30, .12), (4.72, .18), (4.95, .19))(y), [(-.03, .088), (.055, .078)], arms_(q, a, 1.84, keep=(1.54, 1.575), far=(1.5,)), drape=1.0, flare=lambda t: .085, wave=(.050, 6, 1.0), over_tips=False)
    s.paint(lambda ar, t, y: ("jacket2", 1.0) if ar and y > 1.565 else None); s.hem(.028, .05, collar=False)
    P, N = s.rim(3.62, n4(q, 1, 1, 2)); w = lambda v: .085 + .21 * math.sin(pi * v) ** .55 - .05 * gauss(v - .5, .10); s.strip(P, N, w, .040, "jacket2", sec=s.ROLL if q == 0 else s.FLAT, shift=.44, lay=q < 2, soft=(4, 2, 1, 1)[q])
    if q == 0: s.line([(.02, y) for y in (3.50, 3.1, 2.7)], .026, .012, tone=.74, n=n4(q, 4, 3))
    if q == 3: return s.m, opts(q=q, uv=cuv(flip=True), sheet=jsheet("knit"), mats={"jacket": ["fleece", .96], "jacket2": ["fleece", .96]})
    s.belt(3.60, n4(q, .125, .125, .15), .026, "jacket2", .96, (16, 10, 7, 6)[q], sec=s.SOFT if q == 0 else s.FLAT); p, n = s.on(.10, 3.60, .020)
    if q < 3: s.bow(p, n, .15, (.62, .54), .095, "jacket2", 1.0, loops=False)
    if q < 2:
        for g in (1, -1): s.patch(g * .74, 2.86, .36, .34, h=.024, n=n4(q, (3, 2), (2, 1)), shape=soft); s.line([(g * (.74 + x), 3.00) for x in (-.27, 0, .27)], .075, .042, "jacket2", 1.0, n4(q, 4, 2), sec=s.FLAT)
    return s.m, opts(q=q, uv=cuv(flip=True), sheet=jsheet("knit"), mats={"jacket": ["fleece", .96], "jacket2": ["fleece", .96]})

def bibcloth(s, Y, half, off, cols, cut=CUT):
    """An apron: cloth from the hem up, half(y) = how far it reaches round the body to each side (radians)."""
    m = s.m; R = []
    for y in Y: R.append([m.vert(s.at(half(y) * u, y, off(y, u) + MORE[s.q] + .02 * (s.q > 1))) for u in np.linspace(-1, 1, cols)])
    for k, (a, b) in enumerate(zip(R, R[1:])): m.bridge(a, b, closed=False, slot="jacket", reg="skirt" if (Y[k] + Y[k + 1]) / 2 < cut else "torso")
    if s.q == 0: s.m = m = m.subdiv()
    s.done(); return R
def edge_line(s, fn, Y): P, N = zip(*[s.on(fn(y), y) for y in Y]); return list(P), list(N)

@part("jacket:apron")
def apron(B, q):
    """A bib apron to the knee: strap round the neck, ties with a bow at the back, a wide pocket in front, turned edge."""
    s = Shell(B, q, None, drape=1.0, flare=lambda t: .06, wave=(.040, 7, .3)); half = bend((1.7, 1.36), (3.1, 1.46), (3.62, 1.40), (3.95, .88), (4.38, .62)); off = lambda y, u: bend((1.7, .100), (3.1, .104), (3.62, .088), (4.10, .076), (4.42, .072))(y)
    bibcloth(s, RY(q, 1.76, (3.62, 3.95), (3.62,))[:-2] + [4.38], half, off, (11, 9, 6, 5)[q]); s.hem(.014, .05, collar=False)
    if q < 2: P, N = zip(*[s.on(.60 * u, 4.335) for u in np.linspace(-1, 1, n4(q, 7, 4))]); s.strip(list(P)[::-1], list(N), .085, .010, tone=1.08)
    # strap round the neck and ties to the back
    c = [s.on(g * .56, 4.35, .004)[0] for g in (1, -1)]; k = (7, 4, 3, 2)[q]; e = MORE[q]
    if q < 3: L = [c[0], s.B.neck(.95, -.03, .110 + e), s.B.neck(1.6, .035, .085 + e), s.B.neck(2.4, .03, .080 + e), s.B.neck(pi, .03, .080 + e)]; L += [p * V3(-1, 1, 1) for p in L[-2::-1]]; P = spline(L, 2 * k + 5); N = [unit(V3(p[0], .35 + .9 * (abs(p[0]) > .16) * (p[1] > up(4.72)), p[2] + .02)) for p in P]; s.strip(P, N, .062, .012, tone=1.05, wts=s.nws)
    BZ = Shell(B, q, None, drape=.9); T = np.linspace(1.38, TAU - 1.38, (16, 9, 7, 5)[q]); P = [BZ.at(t, 3.62, .088 + e) for t in T]; s.strip(P, [unit(V3(math.sin(t), 0, math.cos(t))) for t in T], .062, .012, tone=1.05)
    if q < 3: s.free_bow(BZ.at(pi, 3.62, .092 + e), V3(0, 0, -1), .17, (.62, .54), .066, .080 + e)
    if q < 2: s.patch(0, 3.16, .62, .30, h=.016, n=n4(q, (6, 3), (3, 1)), tone=1.04, h2=lambda a, b: .012 + .020 * (1 - a * a) * (b > .3), shape=soft); (s.line([(0, 3.27), (0, 3.04)], .016, .036, tone=.78, n=4) if q == 0 else None)
    return s.m, opts(q=q, uv=cuv(turn=False, start=2.62), sheet=jsheet(), mats={"jacket": ["canvas", .88]}, cover=dict(hide=[], covers=[]))

@part("jacket:halfapron")
def halfapron(B, q):
    """A waiter's long apron: from the waist almost round the legs, folded waistband, slit at one side, pocket for the pad and pen, bow at the back."""
    s = Shell(B, q, None, drape=1.0, flare=lambda t: .045, wave=(.030, 6, .8)); off = lambda y, u: bend((1.5, .100), (3.1, .106), (3.62, .092), (3.70, .092))(y)
    bibcloth(s, {0: [1.62, 1.9, 2.2, 2.5, 2.8, 3.1, 3.36, 3.60, 3.68], 1: [1.62, 2.2, 2.8, 3.3, 3.68], 2: [1.62, 2.7, 3.68], 3: [1.62, 2.7, 3.68]}[q], lambda y: 2.42, off, (17, 13, 9, 7)[q]); s.hem(.014, .05, collar=False)
    P, N = zip(*[s.on(t, 3.60) for t in np.linspace(-2.40, 2.40, (18, 9, 7, 5)[q])]); s.strip(list(P), list(N), .165, .014, tone=1.14)
    BZ = Shell(B, q, None, drape=.9); T = np.linspace(2.36, TAU - 2.36, (7, 5, 3, 3)[q]); e = MORE[q]; s.strip([BZ.at(t, 3.62, .092 + e) for t in T], [unit(V3(math.sin(t), 0, math.cos(t))) for t in T], .066, .012, tone=1.05)
    if q < 3: s.free_bow(BZ.at(pi, 3.62, .096 + e), V3(0, 0, -1), .16, (.70, .62), .066, .085 + e)
    if q < 2: s.patch(-.52, 3.12, .30, .30, h=.018, n=n4(q, (4, 2), (2, 1)), tone=1.10, shape=soft); s.line([(.86, 2.9), (.88, 2.2), (.90, 1.66)], .022, .012, tone=.60, n=n4(q, 7, 3))
    if q == 0: p, n = s.on(-.60, 3.245, .022); s.patch(0, 0, 0, 0, "white", h=.012, n=(1, 1), at=lambda a, b: (p + V3(a * .055, b * .075, 0), n)); p, n = s.on(-.42, 3.245, .024); tube([p - V3(0, .06, 0), p + V3(.006, .060, .004)], .011, 5, m=s.m, slot="gold", reg="torso", w=s.w(p))
    return s.m, opts(q=q, uv=cuv(turn=False, flip=True), sheet=jsheet("jacket"), mats={"jacket": ["canvas", .84]}, cover=dict(hide=[], covers=[]))

# ---------- round the neck ----------
# What hangs over jackets as well lies OVER off the body in front; what belongs under a jacket (tie, bow tie) lies just on a shirt.
OVER = .092
NW = lambda p: W(chest=.72, neck=.28)
def cloth_t(p, a, c): return (math.atan2(p[0], p[2] + .01) * .25, p[1])
def nopts(mats=None, sheet=None, uv=None, **k): return dict(uv=uv or cloth_t, sheet=sheet, meta={**k, **({"mats": mats} if mats else {})})
def key3(p): return tuple(np.round(p, 5))
class Neck(Shell):
    """Tools for things round the neck: a Shell without a shell, whose points take their weights from the trunk."""
    def __init__(s, B, q): Shell.__init__(s, B, q); s.w = lambda p: wmix(B.weights(p, ("torso", "neck")), NW(p), smooth(4.80, 5.0, p[1]))
    def front(s, x, y, off, z=1):
        """A point off outside the trunk at x to the side, real height y; cloth falls straight from what stands out above it. z = -1: behind."""
        t = s.B.tree(("torso", "neck"))[0]; v = [float(h[0][2]) * z for h in (t.ray_cast(Vector((x, yy, 2 * z)), Vector((0, 0, -z)), 3) for yy in (y, y + .12, y + .28)) if h[0] is not None]; return V3(x, y, z * ((max(v) if v else 0) + off + MORE[s.q]))
    def hang(s, x0, x1, y0, y1, off, k, z=1, wide=.2, thick=.03, slot="neck", tone=1.0, tones=None, m_=4, bulge=0.0, tip=0.0, start=None):
        """A flat end of cloth hanging from (x0, y0) to (x1, y1) (pattern heights) in front of or behind the trunk; tip: pointed by so much."""
        P = [start] if start is not None else []; P += [s.front(lerp(x0, x1, i / (k - 1)), lerp(up(y0), up(y1), i / (k - 1)), off + bulge * math.sin(pi * i / (k - 1)), z) for i in range(k)]; n = len(P); G = []
        for i, p in enumerate(P):
            d = unit(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]); f = unit(V3(p[0] * .8, 0, .6 * z)); x = unit(np.cross(d, f)); f = np.cross(x, d); w_ = wide(i / (n - 1)) if callable(wide) else wide; U = [lerp(-1, 1, j / m_) for j in range(m_ + 1)]; G.append([p + x * w_ / 2 * u + f * thick * (.72 + .28 * math.cos(pi * u / 2)) + (d * tip * (1 - abs(u)) if i == n - 1 else 0) for u in U] + [p + x * w_ / 2 * .98 * u for u in (1, -1)])
        s.grid(G, slot, tone, closed=True, tones=tones); s.m.face(s.m.ring(G[-1], s.ws(G[-1])), slot=slot, reg="torso", tone=tone); return G, P
    def fringe(s, G, n, long=.085, slot="neck", tone=.90, m_=4):
        a, b = G[-1][0], G[-1][m_]
        for j in range(n): p = lerp(a, b, (j + .5) / n); d = V3(.014 * math.sin(j * 2.1), -long * (1 + .12 * math.sin(j * 5)), 0); x = (b - a) / n * .36; f = s.w(p); s.m.face(s.m.ring([p - x, p + x, p + d + x * .5, p + d - x * .5], f), slot=slot, reg="torso", tone=tone)
    def wound(s, n, ks, r=(.070, .098), out=.115, h=.055, dip=.075, folds=1.0, slot="neck", tones=None, a=(-1.25, 2.25), turn_=2, groove=0.0):
        """Cloth wound round the neck: a thick folded ring, lower in front."""
        G = []; e = MORE[s.q]
        for j in range(ks + 1):
            th = lerp(a[0], a[1], j / ks); row = []
            for i in range(n):
                t = TAU * i / n; f = SIDE(t); c = s.B.neck(t, h - dip * math.exp(-(f / .8) ** 2) + .02 * math.cos(t - .9), out + .035 * math.exp(-(f / 1.0) ** 2) + e); d = V3(math.sin(t), 0, math.cos(t)); k = 1 + folds * (.13 * math.sin(th * 5.2 + turn_ * t + .6) + .07 * math.sin(th * 8 - 3 * t)) * (s.q < 2) - groove * math.exp(-((th - .55 - .45 * math.sin(t + .4)) / .42) ** 2) * (s.q < 2); row.append(c + d * math.cos(th) * r[0] * k + V3(0, 1, 0) * math.sin(th) * r[1] * k)
            G.append(row)
        s.grid(G, slot, closed=True, tones=tones, reg="ring", w=lambda r_: [NW(p) for p in r_]); s.at_ = {**getattr(s, "at_", {}), **{key3(p): lerp(a[0], a[1], j / ks) for j, r_ in enumerate(G) for p in r_}}; return G
    def folds(s, across=.13, along=.30):
        """Cloth coordinates for the fold picture of a skirt: along what is wound, down what hangs. The join of the ring lies in front, under the ends."""
        def f(p, a, fc):
            if a[2] != "ring": return (p[0] + .3, p[1] - 1.55)
            b = lambda q: wrap(math.atan2(q[0], q[2] + .01) - pi); c = b(fc); t = c + wrap(b(p) - c); return (s.at_.get(key3(p), 0) * across + .2, 2.0 + t * along)
        return f
    def loop3(s, pts, r, seg, slot="neck", tone=1.0, n=20, w=None, flat=1.0, caps=False):
        P = spline(pts, n); tube(P, r, seg, m=s.m, w=w or s.w, slot=slot, reg="torso", tone=tone, flat=flat, caps=(caps, caps)); return P

@part("neck:scarf")
def scarf(B, q):
    """A soft scarf wound once round the neck, its two short ends in front, with fringes."""
    if q == 3: return None
    s = Neck(B, q); s.wound(*[(24, 8), (13, 5), (7, 3)][q], out=.108, h=.036, groove=.22)
    for g, x0, x1, y1 in ((1, .09, .16, 4.02), (-1, .01, -.13, 3.84)): G, _ = s.hang(x0, x1, 4.80, y1, OVER + (.034 if g > 0 else .014), (5, 3, 3)[q], bulge=(0, 0, .035)[q], wide=lambda t: lerp(.15, .215, smooth(0, .6, t)), thick=.034, m_=(4, 2, 1)[q]); s.fringe(G, 6, m_=4) if q == 0 else None
    return s.m, nopts({"neck": ["wool", .95]}, sheet="skirt", uv=s.folds())

@part("neck:knitscarf")
def knitscarf(B, q):
    """A very long thick knitted scarf with broad stripes: one end hangs in front to the hip, the other is thrown over the shoulder and hangs down the back."""
    if q == 3: return None
    s = Neck(B, q); s.wound(*[(20, 7), (11, 4), (7, 2)][q], r=(.092, .118), out=.120, h=.040, folds=.9, groove=.24)
    st = lambda k: [1.12 if (i // max(1, k // 6)) % 2 else .74 for i in range(k)]; k = (10, 6, 4)[q]; G, _ = s.hang(-.09, -.15, 4.80, 3.14, OVER + .040, k, bulge=(0, 0, .035)[q], wide=lambda t: lerp(.20, .27, smooth(0, .4, t)), thick=.046, tones=st(k), m_=(4, 2, 1)[q]); s.fringe(G, 5, .10) if q == 0 else None
    G, _ = s.hang(.17, .22, 4.62, 3.50, OVER + .036, (8, 5, 3)[q], z=-1, start=B.neck(2.55, .10, .125 + MORE[q]), wide=lambda t: lerp(.20, .27, smooth(0, .4, t)), thick=.046, tones=st((8, 5, 3)[q] + 0), m_=(4, 2, 1)[q]); s.fringe(G, 5, .10) if q == 0 else None
    return s.m, nopts({"neck": ["knit", .95]}, sheet=lambda a: "skirt" if a[2] == "ring" else None, uv=s.folds(.15))

@part("neck:neckerchief")
def neckerchief(B, q):
    """A cotton square folded to a triangle: rolled edge round the neck, point down the back, knot with two tips in front."""
    if q == 3: return None
    s = Neck(B, q); s.wound(*[(20, 6), (11, 4), (7, 2)][q], r=(.036, .048), out=.080, h=.028, dip=.045, folds=.9, turn_=3)
    n, r = (12, 5) if q == 0 else (6, 3) if q == 1 else (4, 2); te = 1.85; G = []; low = s.front(0, up(4.34), OVER + .022, -1); T = [lerp(te, TAU - te, i / n) for i in range(n + 1)]
    for j in range(r + 1):
        v = j / r; row = []
        for t in T: a = B.neck(t, .012, .090 + MORE[q]); u = (t - pi) / (pi - te); p = lerp(a, low - V3(u * .040, -.045 * abs(u), 0), v); x = p[0] * (1 + .10 * math.sin(pi * v)); b, nn, d, _ = B.near(V3(x, p[1], p[2]), ("torso", "neck")); e = lerp(.118, OVER + .026, min(1, v * 1.5)) + .022 * gauss(v - .28, .2) + MORE[q] + .010 * math.sin(u * 7) * v * (1 - v) * 4; row.append(V3(x, p[1], p[2]) if d > e else b + nn * e)
        if j: row = [V3(p[0], min(p[1], o[1] - .03), p[2]) for p, o in zip(row, G[-1])]      # on the shoulders the cloth must not fold back up
        if q == 2 and 0 < j: zc = row[n // 2][2]; row = [V3(p[0], p[1], min(p[2], zc + .03)) for p in row]      # few faces: the outer ones must not fold in
        G.append(row)
    s.grid(G, "neck")
    p = B.neck(0, -.035, .125 + MORE[q]); s.t = None
    for g, l in ((1, .22), (-1, .19)): P = [p + V3(0, 0, .01), p + V3(g * .055, -l * .45, .028), p + V3(g * .105, -l, .030)]; P = spline(P, (4, 3, 2)[q]); s.cloth3(P, V3(1, .35 * g, 0), lambda t: .060 + .055 * math.sin(pi * min(1, t * 1.25)) - .10 * max(0, t - .75), .020, "neck", 1.03, s.nws)
    if q < 2: ball(p + V3(0, 0, .018), (.050, .046, .036), (8, 6, 5)[q], (5, 4, 3)[q], w=NW(p), m=s.m, slot="neck", reg="torso", tone=.95)
    return s.m, nopts({"neck": ["cotton", .85]}, sheet=lambda a: "skirt" if a[2] == "ring" else None, uv=s.folds(.20))

@part("neck:bowtie")
def bowtie(B, q):
    """A bow tie: two full wings with a crease, a knot and a band under the collar."""
    if q == 3: return None
    s = Neck(B, q); c = B.neck(0, .000, .094 + MORE[q] * .6); f = W(chest=.8, neck=.2); k = (6, 4, 2)[q]; seg = (8, 6, 4)[q]
    for g in (1, -1):
        R = []
        for i in range(k + 1):
            v = i / k; x = lerp(.012, .205, v); hh = .024 + .072 * smooth(0, .75, v) - .006 * smooth(.8, 1, v); th = .018 + .023 * math.sin(pi * min(1, v * 1.05)) ** .7; row = []
            for j in range(seg): a = TAU * (j + .5) / seg; cr = 1 - .42 * math.exp(-(math.sin(a) / .35) ** 2) * (math.cos(a) > 0) * (1 - v * .8); row.append(c + V3(g * x, hh * math.sin(a) * (1 + .06 * v * math.sin(a)), th * math.cos(a) * cr - .10 * x * x * 6))
            R.append(row)
        s.grid(R, "neck", closed=True, w=lambda r: [f] * len(r)); s.m.face(s.m.ring(R[-1], f), slot="neck", reg="torso", tone=.85)
    ball(c + V3(0, 0, .010), (.030, .036, .030), (8, 6, 4)[q], (5, 4, 3)[q], w=f, m=s.m, slot="neck", reg="torso", tone=.93)
    if q < 2: G = [[B.neck(t, h, .040) for t in np.linspace(.12, TAU - .12, (16, 9)[q])] for h in (.022, .066)]; s.grid(G, "neck", .9, w=lambda r: [f] * len(r))
    return s.m, nopts({"neck": ["plain", .45]}, uv=lambda p, a, c_: (p[0], p[1]))

@part("neck:tie")
def tie(B, q):
    """A tie: knot between the collar points, blade getting wider and ending in a point at the belt."""
    if q == 3: return None
    s = Neck(B, q); k = (9, 5, 3)[q]; off = lambda v: .074 + .016 * smooth(.2, .7, v); y0, y1 = B.neck(0, -.055)[1], up(3.62); P = [s.front(0, lerp(y0, y1, i / (k - 1)), off(i / (k - 1)) + (.012 if q == 2 else 0)) for i in range(k)]; w_ = lambda v: lerp(.085, .195, v ** .8); G = []; f = lambda r: s.ws(r)
    for i, p in enumerate(P): v = i / (k - 1); a = w_(v) / 2; G.append([p + V3(-a, 0, 0), p + V3(-a * .92, 0, .016), p + V3(0, 0, .022), p + V3(a * .92, 0, .016), p + V3(a, 0, 0)])
    e = P[-1] + V3(0, -.105, .010); G.append([e + V3(x, 0, z) for x, z in ((-.006, 0), (-.005, .008), (0, .012), (.005, .008), (.006, 0))]); s.grid(G, "neck", w=f)
    c = B.neck(0, -.015, .060 + MORE[q] * .8); R = [[c + V3(x * a, y, z * b) for x, z in ((-1, 0), (-.72, .8), (0, 1), (.72, .8), (1, 0))] for a, b, y in ((.060, .036, .054), (.064, .046, .030), (.043, .040, -.048), (.036, .024, -.056))]; s.grid(R if q == 0 else R[1:3], "neck", .92, w=f)
    if q < 2: G = [[B.neck(t, h, .040) for t in np.linspace(.15, TAU - .15, (16, 9)[q])] for h in (.022, .062)]; s.grid(G, "neck", .9, w=lambda r: [NW(0)] * len(r))
    return s.m, nopts({"neck": ["twill", .55]}, uv=lambda p, a, c_: (p[0] + p[1] * .5, p[1]))

def necklace_path(s, y, side=.20, off=OVER, top=.030, t0=1.35, away=.105):
    """A cord from the nape over the shoulders to a point in front at pattern height y: (half of it, from behind to the front)."""
    e = MORE[s.q] + .034 * (s.q == 2); off += .026 * (s.q == 2); N_ = s.B.neck; return [N_(pi, top, away - .010 + e), N_(2.35, top, away + e), N_(t0, top - .035, away + .010 + e), s.front(side + .035, up(4.70), off - .012), s.front(side * .82, up(4.45), off), s.front(side * .45, lerp(up(4.45), up(y), .52), off), s.front(.012, up(y), off)]

@part("neck:lanyard")
def lanyard(B, q):
    """A name badge on a broad ribbon: ribbon from the nape to the chest, metal clip, card with a head and two lines of writing."""
    if q == 3: return None
    s = Neck(B, q); H_ = necklace_path(s, 4.02, .17); n = (14, 7, 5)[q]
    for g in (1, -1): P = [p * V3(g, 1, 1) for p in spline(H_, n)]; N = [unit(V3(p[0], .25 if p[1] > up(4.72) else 0, p[2] + .05)) for p in P]; s.strip(P, N, .044 if q < 2 else .055, .008, "neck", wts=s.ws)
    c = s.front(0, up(3.80), OVER + .004); f = s.w(c); at = lambda x, y, z: lambda a, b: (c + V3(x[0] + a * x[1], y[0] + b * y[1], z), V3(0, 0, 1)); card = lambda x, y, z, slot, tone=1.0, h=.010, n_=(1, 1): s.patch(0, 0, 0, 0, slot, tone, h, n_, at=at(x, y, z))
    s.w = lambda p: f; card((0, .125), (0, .165), 0, "white", 1.0, .014); card((0, .125), (.118, .047), .0145 if q < 2 else .02, "neck", 1.0, .003)
    if q < 2: card((0, .022), (.188, .034), .004, "metal", 1.0, .016); card((-.055, .036), (.015, .040), .0145, "dark", 1.2, .002)
    if q == 0: card((.045, .042), (.028, .009), .0145, "dark", 1.2, .002); card((.045, .042), (-.004, .009), .0145, "dark", 1.2, .002); card((0, .085), (-.095, .012), .0145, "dark", 1.0, .002)
    return s.m, nopts({"neck": ["twill", .7], "white": ["plain", .35]})

@part("neck:whistle")
def whistle(B, q):
    """A referee's whistle on a red cord."""
    if q == 3: return None
    s = Neck(B, q); H_ = necklace_path(s, 4.10, .15); n = (13, 7, 4)[q]
    for g in (1, -1): s.loop3([p * V3(g, 1, 1) for p in H_], (.011, .011, .016)[q], (4, 3, 3)[q], "red", n=n)
    c = s.front(0, up(4.10), OVER + .010) - V3(0, .030, 0); f = s.w(c); k = (12, 8, 6)[q]
    ring_ = lambda r, z: [c + V3(-.018 + math.cos(a) * r, -.030 + math.sin(a) * r, z) for a in [TAU * i / k for i in range(k)]]; G = [ring_(.040, .034), ring_(.052, .026), ring_(.052, -.026), ring_(.040, -.034)] if q < 2 else [ring_(.056, .03), ring_(.056, -.03)]; one = lambda r: [f] * len(r); s.grid(G, "neck", closed=True, w=one); s.m.face(s.m.ring(G[0], f), slot="neck", reg="torso"); s.m.face(s.m.ring(G[-1], f), slot="neck", reg="torso")
    G = [[c + V3(x, y0 + y * h, z * .024) for y, z in ((1, 1), (1, -1), (-1, -1), (-1, 1))] for x, y0, h in ((-.018, .002, .020), (.050, .004, .018), (.108, .006, .012))]; s.grid(G, "neck", closed=True, w=one); s.m.face(s.m.ring(G[-1], f), slot="neck", reg="torso", tone=.6)
    if q == 0: s.m.face(s.m.ring([c + V3(x, .0235, z) for x, z in ((.004, .018), (.030, .018), (.030, -.018), (.004, -.018))], f), slot="dark", reg="torso")
    return s.m, nopts({"neck": ["plain", .28, .9], "red": ["twill", .7]})

@part("neck:stethoscope")
def stethoscope(B, q):
    """A stethoscope laid round the neck: on one side the two metal ear pieces, on the other the tube with the chest piece."""
    if q == 3: return None
    s = Neck(B, q); e = MORE[q]; N_ = B.neck; r = (.017, .018, .022)[q]; g4 = (6, 4, 3)[q]; back = [N_(pi, .035, .112 + e), N_(2.4, .030, .118 + e), N_(1.45, -.005, .128 + e)]; F = s.front
    R_ = back + [F(.235, up(4.66), OVER), F(.215, up(4.30), OVER + .010), F(.190, up(3.98), OVER + .006), F(.225, up(3.78), OVER)]; P = s.loop3(R_, r, g4, "neck", n=(15, 8, 5)[q])
    c = P[-1] + V3(0, -.045, .012); f = s.w(c); k = (10, 7, 5)[q]; cy = lambda rr, z: [c + V3(math.cos(a) * rr, math.sin(a) * rr, z) for a in [TAU * i / k for i in range(k)]]; one = lambda x: [f] * len(x); G = [cy(.062, -.016), cy(.066, .006), cy(.052, .016), cy(.030, .018), cy(.026, .034)] if q == 0 else [cy(.066, -.012), cy(.056, .018)]; s.grid(G, "steel", closed=True, w=one); s.m.face(s.m.ring(G[-1], f), slot="steel", reg="torso")
    M_ = [p * V3(-1, 1, 1) for p in back] + [F(-.240, up(4.66), OVER), F(-.225, up(4.38), OVER + .010), F(-.200, up(4.22), OVER + .010)]; P = s.loop3(M_, r, g4, "neck", n=(12, 7, 5)[q])
    if q < 2:
        a = P[-1]
        for x in (.048, -.052): L = [a, a + V3(x, -.10, .012), a + V3(x * 1.1, -.24, .008), a + V3(x * .45, -.335, .020)]; s.loop3(L, .010, (5, 3)[q], "steel", n=(7, 4)[q]); ball(L[-1] + V3(0, -.008, 0), (.018, .022, .018), (6, 5)[q], (4, 3)[q], w=s.w(L[-1]), m=s.m, slot="neck", reg="torso")
    return s.m, nopts({"neck": ["plain", .42], "steel": ["plain", .30, .9]})

@part("neck:headphones_neck")
def headphones(B, q):
    """Big headphones hanging round the neck: padded band behind, two thick ear cups on the collar bones."""
    if q == 3: return None
    s = Neck(B, q); e = MORE[q]; te = .92; T = [lerp(te, TAU - te, i / (14, 9, 4)[q]) for i in range((14, 9, 4)[q] + 1)]; f = lambda r: [NW(p) for p in r]; G = []
    for t in T: F = min(t, TAU - t); h = .070 + .035 * smooth(1.0, 2.6, F); u = V3(math.sin(t), 0, math.cos(t)); p = B.neck(t, h, .098 + .012 * smooth(1.4, 2.8, F) + e); w_ = lerp(.028, .046, smooth(1.0, 2.2, F)); G.append([p - V3(0, w_, 0), p + u * .020 - V3(0, w_ * .7, 0), p + u * .020 + V3(0, w_ * .7, 0), p + V3(0, w_, 0), p - u * .022 + V3(0, w_ * .6, 0), p - u * .022 - V3(0, w_ * .6, 0)])
    s.grid(G, ["neck"] * 99, closed=True, w=f)
    for g in (1, -1):
        c = B.neck(g * .80, .010, .150 + e); n_ = unit(V3(g * .52, .30, .80)); x = unit(np.cross(V3(0, 1, 0), n_)); y = np.cross(n_, x); k = (14, 9, 5)[q]; cy = lambda a_, b_, z: [c + x * math.cos(a) * a_ + y * math.sin(a) * b_ + n_ * z for a in [TAU * i / k for i in range(k)]]
        R = [(cy(.074, .092, -.046), "acc"), (cy(.096, .114, -.034), "acc"), (cy(.096, .114, -.010), "acc"), (cy(.088, .106, -.004), "neck"), (cy(.098, .116, .006), "neck"), (cy(.092, .110, .034), "neck"), (cy(.060, .076, .046), "neck")] if q == 0 else [(cy(.090, .108, -.040), "acc"), (cy(.094, .112, -.004), "acc"), (cy(.096, .114, .010), "neck"), (cy(.070, .086, .044), "neck")] if q == 1 else [(cy(.094, .112, -.03), "neck"), (cy(.080, .098, .040), "neck")]
        s.grid([r for r, _ in R], [sl for _, sl in R[1:]], closed=True, w=f); s.m.face(s.m.ring(R[0][0], f(R[0][0])), slot="acc", reg="torso", tone=.6); s.m.face(s.m.ring(R[-1][0], f(R[-1][0])), slot="neck", reg="torso", tone=1.12)
        if q == 0: a = B.neck(g * .98, .05, .100 + e); s.loop3([a, c + y * .118 + n_ * .012], .014, 5, "steel", n=3, w=lambda p: NW(p))
    return s.m, nopts({"neck": ["plain", .38], "acc": ["leather", .55], "steel": ["plain", .3, .9]})

@part("neck:shawl")
def shawl(B, q):
    """A large shawl round the shoulders: point down the back, ends laid over each other in front and held by a brooch, fringes all round."""
    if q == 3: return None
    s = Neck(B, q); n, r = [(24, 8), (18, 5), (12, 3)][q]; REG = ("torso", "neck", "armL", "armR"); G = []; e = .131 + MORE[q] + .018 * (q == 2); A_ = B.arm(.60, e)
    def over_arm(t): c = math.cos(t) / .5; f = max(-1.2, min(1.2, c)) * 48 / 45 % 8; i = int(f); return lerp(A_[i % 8], A_[(i + 1) % 8], f - i) * V3(1 if math.sin(t) > 0 else -1, 1, 1)
    for j in range(r + 1):
        v = j / r; v += .055 * math.sin(TAU * v) * (q == 0); row = []
        for i in range(n):
            t = TAU * i / n; f = SIDE(t); a = B.neck(t, .055 - .16 * gauss(f, .55), .112 + .036 * gauss(f, .7) + MORE[q]); wx = abs(math.sin(t)); yl = lerp(up(3.98), up(3.46), smooth(2.0, pi, f)); R_ = V3(.80, 0, .46 if math.cos(t) > 0 else .44); o = lerp(V3(math.sin(t) * R_[0], yl, max(-1, min(1, 1.42 * math.cos(t))) * R_[2] - .03), over_arm(t), smooth(.52, .99, wx)) + V3(0, .26 * gauss(wx - .80, .115), 0); p = V3(lerp(a[0], o[0], v ** .75), lerp(a[1], o[1], v ** 1.25), lerp(a[2], o[2], v ** .8)); b, nn, d, _ = B.near(p, REG); g_ = e + .016 * math.sin(9 * t + 3 * v) * v * (q < 2); p = p if d > g_ and d < .30 else b + nn * g_ if d <= g_ else b + unit(p - b) * .24; row.append(p)
        G.append(row)
    sm = Mesh(); R = [sm.ring(r_, None) for r_ in G]; [sm.bridge(a, b, slot="neck", reg="torso") for a, b in zip(R, R[1:])]; sm.relax((5, 3, 3)[q], .5, (lambda H: lambda p: key3(p) not in H and p[1] < up(4.80))({key3(sm.v[i]) for i in R[-1]} if q < 2 else set())); B.lift(sm, e - .02, REG); (sm.relax(5, .5, (lambda H: lambda p: key3(p) not in H and p[1] < up(4.76) and abs(p[0]) > .36)({key3(sm.v[i]) for i in R[-1]})), B.lift(sm, e - (.036, .016, 0)[q], REG)) if q < 2 else None
    for i, p in enumerate(sm.v): sm.v[i] = p + V3(0, 0, (.080, .124, .074)[q] * gauss(abs(p[0]) - (.36, .44, .38)[q], (.24, .27, .24)[q]) * gauss(dn(p[1]) - (4.38, 4.30, 4.36)[q], (.26, .30, .27)[q]) * (p[2] > 0) + (.056, .076, .05)[q] * gauss(abs(p[0]) - .28, .17) * gauss(dn(p[1]) - 4.10, .15) * (p[2] > 0) - .058 * gauss(p[0], .42) * max(gauss(dn(p[1]) - 4.12, .34), 1.75 * gauss(dn(p[1]) - 4.46, .16)) * (p[2] < 0) + .080 * (q == 1) * gauss(abs(p[0]) - .34, .20) * gauss(dn(p[1]) - 4.18, .18) * (p[2] > 0) + (.060, .05, 0)[q] * gauss(abs(p[0]) - .45, .18) * gauss(dn(p[1]) - 4.60, .18) * (p[2] > 0))
    for i, p in enumerate(sm.v): # an arm that swings forward or back pushes the jacket's shoulder out
        f = (.078, .066, .02)[q] * max(gauss(abs(p[0]) - .52, .15) * gauss(dn(p[1]) - 4.66, .15) * (p[2] > 0), .9 * gauss(abs(p[0]) - .62, .16) * max(gauss(dn(p[1]) - 4.34, .15), (q == 1) * gauss(dn(p[1]) - 4.54, .17)) * (p[2] < 0))
        if f > .004: sm.v[i] = p + unit(V3(math.copysign(.45, p[0]), .35, 1 if p[2] > 0 else -1)) * f      # not along the nearest normal: between arm and body that one points into the arm
    for _ in range(4 if q else 3): # large triangles: their middles have to clear the shoulders too
        for f in sm.f:
            for K in [f] + [(f[i], f[(i + 1) % len(f)]) for i in range(len(f))] + ([(f[0], f[2]), (f[1], f[3])] if len(f) == 4 else []):
                c = np.mean([sm.v[i] for i in K], axis=0); _, nn, d, _ = B.near(c, REG)
                if d < e - (.035, .006, .035)[q]:
                    for i in K: sm.v[i] = sm.v[i] + nn * min(.03, e - (.035, .006, .035)[q] - d)
    G = [[sm.v[i] for i in r_] for r_ in R]; w_ = lambda p: wmix(wmix(B.weights(p, ("torso", "neck")), B.weights(p, REG), max(smooth(.62, .90, abs(p[0]) / math.hypot(p[0], p[2] + .03)), smooth(4.24, 4.46, dn(p[1])))), NW(p), smooth(4.75, 4.98, p[1])); s.grid(G, "neck", closed=True, w=lambda r_: [w_(p) for p in r_])
    if q == 0:
        L = G[-1]
        for i in range(n):
            a, b = L[i], L[(i + 1) % n]
            if .55 < abs(math.sin(TAU * (i + .5) / n)) < .95: continue      # beside the arms the edge lies behind them: loose strands would show there
            for k in (.17, .5, .83): p = lerp(a, b, k); x = (b - a) * .13; o = unit(V3(p[0], 0, p[2])) * .014; f = w_(p); s.m.face(s.m.ring([p - x, p + x, p + x * .3 * math.sin(9 * i + 20 * k) + o - V3(0, .125 + .02 * math.sin(5 * i + 9 * k), 0)], f), slot="neck", reg="torso", tone=.90)
    if q < 2: # the upper end lies across, the brooch holds it
        m = s.m; m.orient(); s.t = m.bvh(); s.tr = [f for f, _ in m.tris()]; s.N = m.normals(); s.X = np.array(m.v)
        a = B.neck(.75, -.02, .150 + MORE[q]); c = s.front(-.02, up(4.62), OVER); d = s.front(-.34, up(4.16), OVER)
        P, N = zip(*[s.near(p) for p in spline([a, c, d], (8, 4)[q])]); s.strip(list(P), list(N), lambda t: .13 + .12 * t, .030, "neck", 1.06, sec=s.SOFT, wts=lambda r: [w_(p) for p in r], lay=True); p, n_ = s.near(c); s.stud(p + n_ * .030, n_, .050, "metal", .026, (9, 6)[q], s.w(p))
    at = {key3(p): j / r for j, r_ in enumerate(G) for p in r_}
    def fan(p, a, fc): c = math.atan2(fc[0], fc[2] + .03); t = c + wrap(math.atan2(p[0], p[2] + .03) - c); return (t * .45, 3.20 - 1.15 * at.get(key3(p), 1.0))      # folds spread from the neck to the edge
    return s.m, nopts({"neck": ["wool", .92]}, sheet="skirt", uv=fan)

@part("neck:tape")
def tape(B, q):
    """A tailor's measuring tape round the neck, both ends hanging down in front, marks every few centimetres, metal tips."""
    if q == 3: return None
    s = Neck(B, q); e = MORE[q]; N_ = B.neck; F = s.front; w_ = (.070, .070, .085)[q]
    for g, y1, n in ((1, 3.40, (15, 8, 5)[q]), (-1, 3.74, (13, 7, 4)[q])):
        H_ = [N_(pi, .035, .098 + e), N_(2.4, .032, .108 + e), N_(1.45, -.010, .122 + e), F(.245, up(4.66), OVER), F(.235, up(4.30), OVER + .004), F(.215, up((4.30 + y1) / 2), OVER), F(.225, up(y1), OVER)]; P = [p * V3(g, 1, 1) for p in spline(H_, n)]; N = [unit(V3(p[0] * .7, .9 if up(4.60) < p[1] else 0, p[2] + .10 if p[1] < up(4.70) else p[2] * .6)) for p in P]; s.strip(P, N, w_, .008, "neck", wts=s.ws)
        a, b = P[-1], P[-1] + V3(0, -.045, .004); s.strip([a, b], [N[-1]] * 2, w_ * 1.02, .014, "metal", wts=s.ws)
        if q == 0:
            D = spline(P, 23)[8:22]
            for i, p in enumerate(D): i_ = min(range(len(P)), key=lambda j: np.linalg.norm(P[j] - p)); nn = N[i_]; x = unit(np.cross(V3(0, 1, 0), nn)); l = w_ * (.80 if i % 4 == 0 else .42); c = p + nn * .0125 + x * (w_ * .46 - l / 2) * g; f = s.w(p); s.m.face(s.m.ring([c + x * l / 2 + V3(0, .005, 0), c - x * l / 2 + V3(0, .005, 0), c - x * l / 2 - V3(0, .005, 0), c + x * l / 2 - V3(0, .005, 0)], f), slot="dark", reg="torso")
    return s.m, nopts({"neck": ["plain", .55]})

# ---------- tools: pictures and checks ----------
WHO = {"child": dict(kid=1, fem=.25), "woman": dict(fem=1), "heavy": dict(masc=1, heavy=.9), "man": dict(masc=1), "old": dict(fem=1, elder=1), "oldman": dict(masc=1, elder=1), "slim": dict(masc=1, slim=.8), "mean": {}, "teen": dict(kid=.42, fem=.68)}
FACE = {"child": ("#F0C4A0", "#C08A48", "side", "round"), "woman": ("#E9B48C", "#5A3520", "shoulder", "heart"), "heavy": ("#E6B090", "#8A8078", "side", "jowl"), "man": ("#7A4A30", "#1C1412", "side", "square"), "old": ("#EFCDB2", "#D8D4CC", "shoulder", "soft"), "oldman": ("#E9BE9C", "#C9C4BC", "side", "soft"), "slim": ("#E2B68E", "#15110F", "side", "oval"), "mean": ("#E2B68E", "#15110F", "side", "oval"), "teen": ("#C98A62", "#3A1E16", "shoulder", "round")}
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
    if n not in clips.CLIPS or n == "seat":      # the clips of the other files, only for these pictures (seat = the finished clip `sit`)
        for m in ("clips_moves", "clips_work"):
            try: __import__(m)
            except Exception as e: print("clips not loaded:", m, repr(e)[:200])
    return rig.solve(clips.CLIPS["sit" if n == "seat" else n]["fn"](float(t)))
def posed(B, P, Wt, mix, spec, face=None):
    P = B.shaped(P, Wt, mix, face); Wt = np.asarray(Wt); L, hp, e = clip_pose(spec); JJ = B.joints(mix); G, X = {"root": np.eye(3)}, {"root": V3(0, 0, 0)}
    for b in BONES[1:]: p = PARENT[b]; X[b] = X[p] + G[p] @ (JJ[b] - JJ[p]) + (hp if b == "hips" else 0); G[b] = G[p] @ L.get(b, np.eye(3))
    out = np.zeros_like(P); [np.add(out, Wt[:, i:i + 1] * ((P - JJ[b]) @ G[b].T + X[b]), out=out) for i, b in enumerate(BONES)]; return out
def slim(m, q=0):
    """figure.js draws what lies under a jacket a little nearer to the body (`under`)."""
    m.orient(); return np.array(m.v) - m.normals() * (np.array([1, 0, 1]) * (.028 if q < 2 else .055)) if m.f else np.array(m.v)
def without(m, skip):
    """The mesh without the groups that a layer over it hides (as figure.js does it)."""
    o = Mesh(); keep = [i for i, a in enumerate(m.a) if not any((a[2][:3] == "arm" if k == "arm" else a[2] == k) for k in skip)]; o.v, o.w = m.v, m.w; o.f = [m.f[i] for i in keep]; o.a = [m.a[i] for i in keep]; return o
def pictures_():
    """The weave tiles and the fold sheets of sheets.py as pictures for the preview: slope across, slope up, shade."""
    import bpy, sheets as S_; out = {"micro": {}, "fold": {}}
    def img(name, nx, ny, sh): n = nx.shape[0]; im = bpy.data.images.new(name, n, n, float_buffer=True); im.colorspace_settings.name = "Non-Color"; px = np.ones((n, n, 4), "f4"); px[..., 0], px[..., 1], px[..., 2] = nx[::-1] * .5 + .5, ny[::-1] * .5 + .5, sh[::-1]; im.pixels.foreach_set(px.ravel()); im.update(); return im
    for k, (h, sh, a) in zip(MICRO, S_.micro()):
        T = (*S_.slopes(h - h.mean(), 2.6 * a), np.clip(sh * np.ones_like(h), 0, 1.25) / 1.25)
        if k in S_.PHOTO:
            try: T = S_.photo(*S_.PHOTO[k])
            except Exception as e: print("no photo", k, repr(e)[:120])
        out["micro"][k] = img("m" + k, *T)
    for k, c in zip(SHEETS, S_.folds()): c.h = S_.blur(c.h, 1.6, False); nx, ny = S_.slopes(c.h, c.n / (c.box[1] - c.box[0]), False)[0], S_.slopes(c.h, c.n / (c.box[3] - c.box[2]), False)[1]; px = c.n / (c.box[1] - c.box[0]); low = S_.blur(c.h, .10 * px, False); out["fold"][k] = img("f" + k, nx, ny, np.clip(1 + (c.h - low) * 9, .55, 1.12) / 1.25)
    return out
def look(B, name, want, opt):
    """A sheet: one row per part (a+b = worn together), one column per person, moment and direction."""
    import bpy; from mathutils import Matrix
    ALL = family(); made = {}; q = int(opt.get("q", 0)); foot = lambda c: B.neck(math.atan2(c[0], c[2] + .01), -.045)[1]; B.zone = [("neck" if c[1] > foot(c) else "collar") if z in ("neck", "collar") and abs(c[0]) < .5 else z for z, c in zip(B.zone, B.C)] # as build.py cuts the neck
    lin = lambda h: np.array([(lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)]); hx = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); to = lambda c: "#" + "".join(f"{int(round(max(0, min(1, x)) * 255)):02x}" for x in c); lum = lambda c: float(np.dot(c, (.3, .59, .11)))
    def part_(n, q=q):
        if (n, q) not in made: made[(n, q)] = ALL[n](B, q)
        return made[(n, q)]
    near = opt.get("near", "body"); W_, H_ = {"body": (260, 580), "torso": (440, 520), "legs": (360, 560), "bust": (520, 460)}[near]; k_ = float(opt.get("px", 1)); W_, H_ = int(W_ * k_), int(H_ * k_); who = opt.get("who", "woman,man").split(","); turns = [float(x) for x in opt.get("turn", "30").split(",")]; rows = [w.split("+") for w in want]; extra = [x for x in opt.get("with", "top:shirt+bottom:jeans+shoes:sneakers").split("+") if x]; poses = opt.get("pose", "idle").split(","); views = [tuple(v.split("/")) for v in opt["views"].split(",")] if "views" in opt else [(w, t, p) for w in who for p in poses for t in turns]; group = []      # views=woman/25/idle@0,heavy/180/sit
    for w, t, p in views: (group[-1][2].append(float(t)) if group and group[-1][:2] == [w, p] else group.append([w, p, [float(t)]]))
    sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; sc.render.engine = "CYCLES"; sc.cycles.samples = int(opt.get("spp", 12)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y = W_, H_; wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes["Background"].inputs[0].default_value = (*lin("#a9bccb"), 1); wd.node_tree.nodes["Background"].inputs[1].default_value = .75
    sun = bpy.data.lights.new("s", "SUN"); sun.energy = 3.0; sun.angle = .08; sun.color = (1, .94, .86); so = bpy.data.objects.new("s", sun); bpy.context.collection.objects.link(so); cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); bpy.context.collection.objects.link(co); sc.camera = co; mats = {}; PIC = pictures_() if opt.get("app", "1") == "1" else None
    def mat(ro, me, mic="plain", fold=None):
        """The surface as figure.js draws it: weave and folds bend the light and darken their hollows."""
        k = (round(ro, 2), round(me, 2), mic, fold)
        if k in mats: return mats[k]
        mt = bpy.data.materials.new(str(k)); mt.use_nodes = True; nt = mt.node_tree; bs = nt.nodes["Principled BSDF"]; at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "col"; bs.inputs["Roughness"].default_value = ro; bs.inputs["Metallic"].default_value = me; mats[k] = mt; col = at.outputs[0]
        if PIC:
            N_ = nt.nodes.new; ln = nt.links.new; uv = N_("ShaderNodeUVMap").outputs[0]; slope = None
            def mth(op, a, b=None):
                n = N_("ShaderNodeVectorMath"); n.operation = op
                for i, v in enumerate((a, b)):
                    if v is None: continue
                    if isinstance(v, tuple): n.inputs[i].default_value = v
                    else: ln(v, n.inputs[i])
                return n.outputs["Value"] if op == "DOT_PRODUCT" else n.outputs[0]
            for im, off, size, amp, dark in ((PIC["micro"].get(mic), (0, 0, 0), (MICRO_SIZE[MICRO.index(mic)],) * 2, 2.0, .85), (PIC["fold"].get(fold), (SHEET_BOX[fold][0], SHEET_BOX[fold][2], 0) if fold else 0, (SHEET_BOX[fold][1] - SHEET_BOX[fold][0], SHEET_BOX[fold][3] - SHEET_BOX[fold][2]) if fold else 0, 2.4, .75)):
                if im is None: continue
                t = N_("ShaderNodeTexImage"); t.image = im; ln(mth("DIVIDE", mth("SUBTRACT", uv, off), (*size, 1.0)), t.inputs[0]); sl = mth("MULTIPLY", mth("SUBTRACT", t.outputs[0], (.5, .5, 0)), (amp, amp, 0)); slope = sl if slope is None else mth("ADD", slope, sl)
                sp = N_("ShaderNodeSeparateColor"); ln(t.outputs[0], sp.inputs[0]); mm = N_("ShaderNodeMath"); mm.operation = "MULTIPLY_ADD"; ln(sp.outputs[2], mm.inputs[0]); mm.inputs[1].default_value = 1.25 * dark; mm.inputs[2].default_value = 1 - dark; col = mth("MULTIPLY", col, mm.outputs[0])
            if slope is not None:
                d2 = mth("DOT_PRODUCT", slope, slope); a = N_("ShaderNodeMath"); a.operation = "MINIMUM"; ln(d2, a.inputs[0]); a.inputs[1].default_value = .95; b = N_("ShaderNodeMath"); b.operation = "SUBTRACT"; b.inputs[0].default_value = 1; ln(a.outputs[0], b.inputs[1]); c = N_("ShaderNodeMath"); c.operation = "SQRT"; ln(b.outputs[0], c.inputs[0]); cb = N_("ShaderNodeCombineXYZ"); ln(c.outputs[0], cb.inputs[2]); full = mth("ADD", mth("MULTIPLY", mth("ADD", slope, cb.outputs[0]), (.5, .5, .5)), (.5, .5, .5)); nm = N_("ShaderNodeNormalMap"); ln(full, nm.inputs["Color"]); ln(nm.outputs[0], bs.inputs["Normal"])
        nt.links.new(col, bs.inputs["Base Color"]); return mt
    def draw(P, m, cols, sf, kw=None):
        me = bpy.data.meshes.new("p"); me.from_pydata([(p[0], -p[2], p[1]) for p in P], [], [list(f) for f in m.f]); ca = me.color_attributes.new("col", "FLOAT_COLOR", "CORNER"); buf = np.ones((len(me.loops), 4), "f4"); keys, li = {}, 0; uvf, sh_ = (kw or {}).get("uv"), (kw or {}).get("sheet"); uvl = me.uv_layers.new(name="u") if uvf and PIC else None; ub = np.zeros((len(me.loops), 2), "f4")
        for i, (f, a) in enumerate(zip(m.f, m.a)):
            if uvl: fc = np.mean([m.v[j] for j in f], axis=0); ub[li:li + len(f)] = [uvf(m.v[j], a, fc) for j in f]
            buf[li:li + len(f), :3] = lin(cols.get(a[0], "#ff00ff")) * a[1]; li += len(f); z = sf.get(a[0]) or SLOT[a[0]]; k = (z[1], z[2] if len(z) > 2 else SLOT[a[0]][2] if a[0] not in sf else 0, *((z[0], sh_(a) if callable(sh_) else sh_) if uvl else ()))
            if k not in keys: keys[k] = len(me.materials); me.materials.append(mat(*k))
            me.polygons[i].material_index = keys[k]
        ca.data.foreach_set("color", buf.ravel()); (uvl.data.foreach_set("uv", ub.ravel()) if uvl else None); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); ob = bpy.data.objects.new("p", me); bpy.context.collection.objects.link(ob); return ob
    sheet = np.ones((H_ * len(rows), W_ * len(views), 4), "f4"); tmp = os.path.join(OUT, "_v.png"); os.makedirs(OUT, exist_ok=True); order = {"bottom": ("top", "jacket"), "top": ("jacket",)}
    for ri, row in enumerate(rows):
        ci = 0
        for w, spec, turns in group:
            skin, hc, style_, face = FACE[w]; mix = WHO[w]; have = {n.split(":")[0] for n in row}; ps = row + [x for x in extra if x.split(":")[0] not in have]; hide, noears, cov = set(), False, {}
            for n in ps: mt = part_(n)[1].get("meta", {}); hide |= set(mt.get("hide", ())); noears |= bool(mt.get("noears")); cov[n.split(":")[0]] = mt.get("covers", ())
            for spec in (spec,):
                obs = []; b = B.as_mesh([z for z in ZONES if z not in hide]); SUIT = ("collar", "chest", "belly", "hips", "uparmA", "uparmB", "thighA", "thighB"); zn = [z for z in B.zone if z not in hide]; rg = [r for r, z in zip(B.reg, B.zone) if z not in hide]; cols = {**PAL, "skin": skin, "hair": hc}
                b.a = [("bottom" if z[:5] == "thigh" or z == "hips" else "top", 1, r) if z in SUIT else ("eye" if B.slot[f[0]] == "eye" and np.linalg.norm(np.array(B.V[list(f)].mean(axis=0))[:2] - (math.copysign(.126, B.V[f[0]][0]), 5.59)) > .030 else "black" if B.slot[f[0]] == "eye" else "skin", 1.0, r) for f, z, r in zip(b.f, zn, rg)]; b.f, b.a = zip(*[(f, a) for f, a in zip(b.f, b.a) if a[2] != "ear" or B.near(B.V[list(f)].mean(axis=0), ("head",))[2] > .006])
                obs.append(draw(posed(B, b.v, b.w, mix, spec, face), b, cols, {}))
                for n in ps + (["style:" + style_] if near != "legs" else []):
                    sty = n[:6] == "style:"; m, kw = part_(n, 2 if sty else q) or (Mesh(), {}); sl, id = n.split(":"); own = OWN.get(id, "#8A6A5A"); c2 = dict(cols); m = without(m, {k for o in order.get(sl, ()) for k in cov.get(o, ())}); o = hx(own); two = to(o * .78 if lum(o) > .6 else o + (1 - o) * .22)
                    if sl in ("jacket", "neck"): c2[sl] = own; c2[sl + "2"] = two
                    if sl == "neck": c2["neck"] = own
                    if len(m.f): obs.append(draw(posed(B, slim(m, q) if sl == "top" and "jacket" in cov else np.array(m.v), m.w, mix, spec, face), m, c2, kw.get("meta", {}).get("mats", {}), kw))
                hd = posed(B, np.array([B.SC]), [W(head=1)], mix, spec)[0]; tgt, dist, wide = {"legs": (V3(0, 1.45, 0), 10.0, 3.4), "body": (V3(hd[0] * .5, hd[1] * .52, hd[2] * .5), 16.0, hd[1] * 1.16), "torso": (V3(hd[0], hd[1] * .72, hd[2] * .7), 10.0, 2.9), "bust": (hd - V3(0, .62, 0), 8.0, 2.0)}[near]; wide *= float(opt.get("zoom", 1)); cam.angle = 2 * math.atan(max(1, W_ / H_) * wide / 2 / dist)
                for tr in turns:
                    r, el = math.radians(tr), math.radians(float(opt.get("up", 6))); d = V3(math.sin(r) * math.cos(el), math.sin(el), math.cos(r) * math.cos(el)); e = tgt + d * dist; x = unit(np.cross(V3(0, 1, 0), d)); y = np.cross(d, x); Bx = lambda v: (v[0], -v[2], v[1]); co.matrix_world = Matrix([[Bx(x)[i], Bx(y)[i], Bx(d)[i], Bx(e)[i]] for i in range(3)] + [[0, 0, 0, 1]]); so.rotation_euler = (math.radians(50), 0, math.radians(38) + r)
                    sc.render.filepath = tmp; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(tmp); a = np.empty(W_ * H_ * 4, "f4"); im.pixels.foreach_get(a); bpy.data.images.remove(im); y0 = H_ * (len(rows) - 1 - ri); a = a.reshape(H_, W_, 4); a[:, 0] = a[0] = 1; sheet[y0:y0 + H_, ci * W_:(ci + 1) * W_] = a; ci += 1
                for o in obs: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        print("+".join(row), " ".join(f"{count((part_(n) or (Mesh(),))[0])}" for n in row), flush=True)
    os.remove(tmp); sheet[..., 3] = 1; im = bpy.data.images.new("o", sheet.shape[1], sheet.shape[0]); im.pixels.foreach_set(sheet.ravel()); im.filepath_raw = os.path.join(OUT, f"view-{name}.png"); im.file_format = "PNG"; im.save(); print("picture view-" + name, sheet.shape)
def poke(B, over, under, skip, mix, spec, top=4.74):
    """How far points of the layer below stand outside the layer over them: the upper layer lies under them (towards the body) and nowhere above them."""
    u = without(under, skip); (u.orient() if u.f else None); used = sorted({i for f in u.f for i in f})
    if not used: return []
    P = (slim(u) if any(a[0] == "top" for a in u.a) else np.array(u.v))[used]; Uw = np.array(u.w)[used]; Q = posed(B, P, Uw, mix, spec); N = posed(B, P + .02 * np.array([B.near(p)[1] for p in P]), Uw, mix, spec) - Q; N /= np.linalg.norm(N, axis=1)[:, None]; o = without(over, ()); o.v = list(posed(B, np.array(over.v), over.w, mix, spec)); t = o.bvh(); out = []
    for p0, p, n in zip(P, Q, N):
        if dn(p0[1]) > (top if abs(p0[0]) < .36 else 5.2): continue
        h = t.ray_cast(Vector(p - n * .002), Vector(-n), .075)
        if h[0] is None or t.ray_cast(Vector(p + n * .001), Vector(n), .30)[0] is not None: continue
        if h[3] > .003: out.append((h[3], p0))
    return out
def check(B, want, opt):
    """Triangles against the budget; for jackets: what comes through them from tops and trousers, for four people and four moments."""
    ALL = family(); un = [n for n in opt.get("under", "top:shirt,bottom:jeans").split(",") if n in ALL]
    for id in [n for n in PARTS if OWNER.get(n) in ("clothes_outer", "__main__") and any(n.startswith(w) for w in want)]:
        T_, bad = [], []
        for q in range(4):
            try: r = PARTS[id](B, q)
            except Exception as e: import traceback; bad.append(f"L{q} FAILED " + " | ".join(traceback.format_exc().strip().split("\n")[-5:])[:700]); T_.append(0); continue
            if not r: T_.append(0); continue
            m, kw = r; T_.append(count(m))
            if id[:7] == "jacket:" and q < 3 and opt.get("poke", "1") == "1":
                for n in un:
                    x = ALL[n](B, q); w = []; sk = set(kw["meta"].get("covers", ())) | {"arm"}
                    for who in ("woman", "heavy", "child"):
                        for spec in opt.get("poses", "idle,walk@0.1,walk@0.35,sit").split(","): z = poke(B, m, x[0], sk, WHO[who], spec, float(opt.get("top", 4.74))); w += [(max(z, key=lambda k: k[0]), len(z), who, spec)] if z else []
                    if w: (d, p), k, who, spec = max(w, key=lambda k: k[0][0]); bad.append(f"L{q} {n}: {d:.3f} at {p[0]:.2f},{dn(p[1]):.2f},{p[2]:.2f} ({k} points, {who} {spec}; {len(w)} of 12)")
        b = BUDGET[id.split(":")[0]]; print(id, "/".join(map(str, T_)), "OVER" if any(x > y for x, y in zip(T_, b)) else "", *bad, sep="\n      " if bad else "  ", flush=True)
def dist(B, want, opt):
    """How far the cloth lies off the skin, by height and side (front | side | back): the outermost tenth of a top or a pair of trousers, the innermost tenth of a jacket."""
    ALL = family(); H = [2.9, 3.1, 3.3, 3.5, 3.7, 3.9, 4.1, 4.3, 4.5, 4.7]; print("heights", *H[:-1])
    for id in want:
        for q in [int(x) for x in opt.get("q", "0").split(",")]:
            r = ALL[id](B, q)
            if not r: continue
            m, jk = r[0], id[:7] == "jacket:"; m.orient(); b = {}; N = m.normals()
            for i in sorted({i for f, a in zip(m.f, m.a) if a[2][:3] != "arm" for i in f}):
                p = m.v[i]; y = dn(p[1]); k = next((k for k in range(len(H) - 1) if H[k] <= y < H[k + 1]), None); s_, n, d, _ = B.near(p)
                if k is None or on_arm(p) or np.dot(N[i], n) < .3: continue
                b.setdefault((k, 0 if p[2] > .16 else 2 if p[2] < -.22 else 1), []).append(d)
            f = lambda k, z: (lambda v: f"{sorted(v)[int(len(v) * (.08 if jk else .92))]:.3f}"[1:] if v else "  - ")(b.get((k, z))); print(f"{id:22} L{q}", *("  " + z + " " + " ".join(f(k, i) for k in range(len(H) - 1)) for i, z in enumerate(("front", "side", "back"))), flush=True)
def collars(B, want, opt):
    """How far things stand off the neck, by height over its foot: the outermost point behind | at the side | in front (a collar over another one has to clear it)."""
    ALL = family(); H = [-.12, -.08, -.04, 0, .04, .08, .12, .16, .20, .24]; print("heights", *H[:-1])
    for id in [n for n in ALL if any(n.startswith(w) for w in want)]:
        for q in [int(x) for x in opt.get("q", "0").split(",")]:
            r = ALL[id](B, q)
            if not r: continue
            b = {}
            for p in r[0].v:
                if p[1] < up(4.60): continue
                t = math.atan2(p[0], p[2] + .01); f = B.neck(t, 0, 0); h = p[1] - f[1]; k = next((k for k in range(len(H) - 1) if H[k] <= h < H[k + 1]), None)
                if k is None: continue
                c = B.neck(t, h, 0); d = math.hypot(p[0], p[2] + .01) - math.hypot(c[0], c[2] + .01); z = 0 if SIDE(t) > 2.3 else 1 if SIDE(t) > 1.1 else 2; b[(k, z)] = max(b.get((k, z), -9), d)
            print(f"{id:20} L{q}", *("  " + z + " " + " ".join(f"{b[(k, i)]:.3f}"[1:] if (k, i) in b else " -- " for k in range(len(H) - 1)) for i, z in enumerate(("back", "side", "front"))), flush=True)
if __name__ == "__main__":
    import base, time
    a = sys.argv[sys.argv.index("--") + 1:]; t0 = time.time(); B = base.load(); opt = dict(x.split("=", 1) for x in a[1:] if "=" in x); rest = [x for x in a[1:] if "=" not in x]
    if a[0] == "look": look(B, rest[0], rest[1].split(","), opt)
    if a[0] == "dist": dist(B, rest, opt)
    if a[0] == "collars": collars(B, rest or ["top:"], opt)
    if a[0] == "check": check(B, rest or ["jacket:", "neck:"], opt)
    print("time", round(time.time() - t0, 1))
