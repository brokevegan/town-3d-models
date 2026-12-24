# Town people: clothes, layers, shoes and bags. HOW TO ADD A GARMENT
#   1. @part("top:shirt") names it "<slot of the look>:<id>"; ids come from js/cast2/parts.js.
#   2. fn(B, q) returns (mesh, options). B = the body (base.py), q = level: 0 player, 1 near, 2 middle, 3 far.
#   3. body.cage(B, …) wraps rings round the body: torso heights, distances along the arm, heights down the leg. `off` is
#      how far the cloth stands off, drape how much it bridges hollows. Heights and arm distances are PATTERN heights (core.py, table at up/dn): the
#      same number is the same place on every body; up(y) gives the real height. Collars: B.neck(t, h, off). Landmarks: core.J, SH, CHIN; never point numbers.
#   4. .subdiv() makes it round, .hem() gives the edges thickness, B.lift() keeps it off the skin, details come last.
#   5. options: uv=cloth_uv, sheet="torso" (folds), meta=dict(hide=[skin zones it covers completely], mats={slot: [surface, roughness]}).
# Goals per part: level 0 about 2500 triangles (shoes 1500), 1: 900, 2: 300, 3: 80.
from core import *
from body import cage, cloth_uv, leg_w, F, SKIN
from sdf import *
PARTS = {}
def part(*names):
    def deco(fn):
        for n in names: PARTS[n] = (lambda B, q, n=n: fn(B, q, n.split(":")[1])) if len(names) > 1 else fn; OWNER[n] = fn.__module__
        return fn
    return deco
def sheets(torso, sleeve): return lambda a: sleeve if a[2][:3] == "arm" else torso if a[2] in ("torso", "") else None
def on_front(B, m, y, x=0.0, off=0.0):
    """A point on the front of a garment m at height y, x to the side, and its outward direction."""
    t = m.bvh(); h = t.ray_cast(Vector((x, y, 2)), Vector((0, 0, -1))); return (np.array(h[0]) + np.array(h[1]) * off, np.array(h[1])) if h[0] is not None else (V3(x, y, .3), V3(0, 0, 1))
def wt(B, P): return [B.weights(p, SKIN) for p in P]
def button(m, p, n, r=.020, w=None, slot="button", reg="torso", k_=8):
    """A small round button with a rim, lying on the cloth."""
    x = unit(np.cross(V3(0, 1, 0), n)); y = np.cross(n, x); R = [m.ring([p + (x * math.cos(a) + y * math.sin(a)) * k * r + n * h for a in [pi2 * i / k_ for i in range(k_)]], w) for k, h in ((1, 0), (1, .008), (.72, .010), (.6, .006))]
    for a, b in zip(R, R[1:]): m.bridge(a, b, slot=slot, reg=reg)
    m.cap(R[-1], slot=slot, reg=reg)
pi2 = 2 * math.pi
def ribbon(m, P, N, w, slot, reg="torso", h=.010, tone=1.0, ws=None):
    """A flat strip along points P lying on a surface with normals N: plackets, straps, belts, seams."""
    n = len(P); T = [unit(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]) for i in range(n)]; R = []
    for i in range(n): s = unit(np.cross(T[i], N[i])); W_ = ws[i] if ws else None; R.append(m.ring([P[i] - s * w / 2, P[i] - s * w / 2 + N[i] * h, P[i] + s * w / 2 + N[i] * h, P[i] + s * w / 2], W_))
    for a, b in zip(R, R[1:]): m.bridge(a, b, closed=False, slot=slot, reg=reg, tone=tone)
    return m

@part("top:shirt")
def shirt(B, q):
    """Example garment: a button-up shirt with collar, placket, cuffs, a pocket and a curved hem."""
    T = [3.00, 3.11, 3.25, 3.42, 3.62, 3.85, 4.08, 4.30, 4.52, 4.72] if q < 2 else [3.02, 3.32, 3.68, 4.08, 4.30, 4.52, 4.72] if q < 3 else [3.03, 3.62, 4.30, 4.52, 4.72]
    A = [.05, .20, .42, .66, .86, 1.02, 1.12, 1.24, 1.44, 1.66, 1.84, 1.93] if q < 2 else [.05, .5, 1.02, 1.3, 1.9] if q < 3 else [.05, 1.0, 1.9]
    m = cage(B, torso=T, neck=[4.85, (-.03, .024), (.02, .020)] if q < 3 else [(-.01, .03)], arms=A, off=lambda y: (.030 if q > 1 else 0) + (lerp(.080, .056, smooth(3.00, 3.45, y)) if y < 3.7 else lerp(.056, .022, smooth(3.7, 4.5, y))), aoff=lambda d: (.016 if q > 1 else 0) + (lerp(.012, .034, smooth(.2, 1.1, d)) if d < 1.86 else .028), neckoff=lambda y: .024, slot="top", drape=.5)
    m.map(lambda p: V3(p[0], p[1] - .055 * smooth(.42, .05, abs(p[0])) * smooth(3.18, 3.00, dn(p[1])), p[2]) if dn(p[1]) < 3.18 and abs(p[0]) < .8 else p)     # the hem hangs lower in front and behind
    if q == 0: m = m.subdiv(); m.even_weights(1)
    if q < 2: m.relax(4 if q == 0 else 1, .5, lambda p: abs(p[0]) < .95 and 4.15 < dn(p[1]) < ((5.1 if q == 0 else 4.8) if abs(p[0]) > .10 else 4.7))      # no pinch where the neck, the shoulder and the armpit meet
    B.lift(m, (.018, .024, .046, .058)[q])
    if q < 2: m.hem(.016, .06, keep=lambda p: dn(p[1]) > 4.8)
    opt = dict(uv=cloth_uv, sheet=sheets("torso", "sleeve"), meta=dict(hide=["chest", "belly", "hips", "uparmA", "uparmB", "forearmA"] + ["collar"] * (q < 2), covers=["waist"]))
    if q > 1:      # from afar: a closed collar in one piece
        k = 10 if q == 2 else 6; R = []
        for h, off in ((.0, .020), (.105, .034), (.112, .062), (-.01, .108)): P = [B.neck(a, h - (.10 * gauss(min(a, pi2 - a), .35) + .055 * smooth(.5, 1.2, min(a, pi2 - a))) * (off > .06), off) for a in (pi2 * i / k for i in range(k))]; R.append(m.ring(P, wt(B, P)))
        for a, b in zip(R[1:] if q == 3 else R, R[2:] if q == 3 else R[1:]): m.bridge(a, b, slot="top", reg="collar")
        return m, opt
    # collar: a stand round the neck and two leaves folded over it
    n = 24 if q == 0 else 12; rows = []; A_ = [lerp(.09, pi2 - .09, i / n) for i in range(n + 1)]; fr = lambda a: min(a, pi2 - a); tip = lambda a: .125 * gauss(fr(a) - .30, .26)
    for h, off, k in ((-.015, .026, 0), (.05, .024, 0), (.118, .030, 0), (.130, .042, 0), (.116, .053, 0), (.066, .062, .35), (.004, .066, 1)): side = lambda a: gauss(fr(a) - 1.55, .55) * smooth(.05, .07, off); P = [B.neck(a, h * (1 - .25 * smooth(.9, 0, fr(a))) - tip(a) * k + .034 * side(a) * k * (1 if q == 0 else .3), off + .012 * k - .020 * side(a) * (1 if q == 0 else .3)) for a in A_]; rows.append(m.ring(P, wt(B, P)))
    for a, b in zip(rows, rows[1:]): m.bridge(a, b, closed=False, slot="top", reg="collar")
    # placket with buttons, pocket, cuffs' edge
    ys = np.linspace(B.neck(0, .0)[1], up(3.03) - .040, 14 if q == 0 else 9); P, N = zip(*[on_front(B, m, y, 0, .002 if q == 0 else .010) for y in ys]); ribbon(m, list(P), list(N), .085, "top", h=.009, ws=wt(B, P), tone=1.03)
    if q == 0:
        for y in np.linspace(4.88, 3.24, 7): p, nn = on_front(B, m, y, 0, 0); button(m, p, nn, w=wt(B, [p])[0])
        g = [[on_front(B, m, lerp(4.36, 4.07, j / 3) - (.03 if j == 3 and i == 2 else 0), lerp(.135, .345, i / 4), .008) for i in range(5)] for j in range(4)]; R = [m.ring([p for p, _ in r], wt(B, [p for p, _ in r])) for r in g]
        for a, b in zip(R, R[1:]): m.bridge(a, b, closed=False, slot="top", reg="torso", tone=1.02)
    return m, opt

@part("bottom:jeans")
def jeans(B, q):
    """Straight jeans with a waistband, back pockets and turned hems."""
    T = [2.90, 3.04, 3.20, 3.36, 3.46] if q < 3 else [2.90, 3.14, 3.42]; L = [2.66, 2.36, 2.06, 1.84, 1.66, 1.46, 1.16, .84, .54, .36, .26] if q < 2 else [2.5, 1.95, 1.66, 1.2, .3] if q < 3 else [1.66, .3]
    m = cage(B, torso=T, legs=L, off=lambda y: .024, loff=lambda y: lerp(.030, .098, smooth(1.9, .4, y)), slot="bottom", drape=0, crotch=2.84)
    if q == 3: weld = {m.rings[-1][10]: m.rings[-1][11], m.rings[-1][8]: m.rings[-1][7]}; m.f = [tuple(dict.fromkeys(weld.get(i, i) for i in f)) for f in m.f]      # two corners fewer behind, at the top of the band
    if q == 0: m = m.subdiv(); m.even_weights(1)
    m.map(lambda p: p + V3(0, .100 * smooth(-.06, .20, p[2]) * smooth(.62, .26, p[1]), .012 * smooth(.6, .3, p[1])))      # the hem lies on the shoe: higher in front, lower at the heel
    B.lift(m, .012 if q < 2 else .022); m.paint(lambda c, a: (a[0], 1.05 if dn(c[1]) > 3.395 else a[1], "waist" if dn(c[1]) > 3.15 and a[2] == "torso" else a[2]))
    if q < 2: m.hem(.016, .05)
    if q == 0:
        for s in (1, -1):
            for x0 in (.10,):
                t = m.bvh(); G = []
                for j in range(4): G.append([(lambda h: (np.array(h[0]) + np.array(h[1]) * .009, wt(B, [h[0]])[0]))(t.ray_cast(Vector((s * lerp(x0, .36, i / 3), lerp(3.24, 2.95, j / 3) - (.03 if j == 3 and i in (1, 2) else 0), -2)), Vector((0, 0, 1)))) for i in range(4)])
                R = [m.ring([p for p, _ in r], [w for _, w in r]) for r in G]
                for a, b in zip(R, R[1:]): m.bridge(a, b, closed=False, slot="bottom", reg="waist", tone=1.05)
    if q < 2: p, n = on_front(B, m, up(3.42), 0, 0); button(m, p, n, .026, wt(B, [p])[0], "gold", "waist", 6)
    return m, dict(uv=cloth_uv, sheet="jeans", meta=dict(hide=["hips", "thighA", "thighB", "shinA", "shinB"], covers=["leg", "under"], mats={"bottom": ["denim", .88]}))

# Shoes are lofted: columns stand on the edge of the sole and rise to the edge of the opening, so every border is a clean line.
#   last(z)        half width of the sole along the foot (z .-.33 heel … .645 toe; shoe coordinates: x from the middle line of the foot)
#   sole(m, …)     a flat-sided sole;  upper(m, top, …)  the shoe itself, top(u) = opening (x, y, z) for u 0 heel … 1 front;  laces, tongue
_LAST = table([(0, 0), (.015, .052), (.05, .092), (.13, .124), (.28, .124), (.44, .130), (.60, .156), (.73, .164), (.84, .150), (.92, .117), (.975, .064), (1, 0)]); Z0, Z1 = -.325, .640
def last(u): return float(_LAST(u)[0])
def shoe_at(x, y, z): return V3(foot_x(z) + x - .022 * smooth(.34, .64, z), y, z)      # the tip leans to the big toe
def foot_w(p): return wmix(W(footL=1), W(toeL=1), smooth(.30, .50, p[2]))
def shoe_w(p): return foot_w(p) if p[1] < .30 else wmix(foot_w(p), leg_w(p[1]), .5 * smooth(.30, .5, p[1]))
def outline(n, out=0.0):
    """n columns round the sole, starting at the heel, over the outer side to the toe and back: (u, x, z)."""
    L = []
    for i in range(n):
        th = 2 * math.pi * i / n; u = .5 - .5 * math.cos(th); sg = 1 if th < math.pi else -1; u = lerp(u, smooth(0, 1, u), -.25); u = min(1, max(0, u)); x, z = sg * last(u), lerp(Z0, Z1, u); L.append([u, x, z])
    X = np.array([[x, z] for _, x, z in L]); T = np.roll(X, -1, 0) - np.roll(X, 1, 0); N = np.column_stack([T[:, 1], -T[:, 0]]); N /= np.linalg.norm(N, axis=1)[:, None]; N = N if (N[:, 0] * X[:, 0]).sum() > 0 else -N; return [(u, x + a * out, z + b * out) for (u, x, z), (a, b) in zip(L, N)]
def spring(z): return .034 * smooth(.42, .72, z)      # the toe points up a little
def sole(m, n, rings, slot="sole"):
    """rings: (height, how far out) from below to above; a pair at the same place makes a crisp edge."""
    R = [m.ring([shoe_at(x, y + spring(z), z) for u, x, z in outline(n, o)], None) for y, o in rings]; m.cap(R[0], slot=slot, reg="shoe", tone=.7)
    for i, (a, b) in enumerate(zip(R, R[1:])):
        if rings[i] != rings[i + 1]: m.bridge(a, b, slot=slot, reg="shoe", tone=.62 if rings[i][1] > rings[i + 1][1] + .003 and rings[i + 1][0] > .02 and i < len(rings) - 3 else 1.0)
def upper(m, n, rows, top, y0=.085, puff=1.0, inset=.010, slots=None, lip=.014):
    """top(u) -> (half width, height, z) of the opening. slots(u, s) -> slot of a face (s 0 sole … 1 opening)."""
    O = outline(n, -inset); C = []
    for u, x, z in O:
        sg = 1 if x >= 0 else -1; b = V3(x, y0 + spring(z), z); tx, ty, tz = top(u); t = V3(sg * tx, ty, tz); c = V3(b[0] * 1.03, b[1] + .80 * (t[1] - b[1]) * puff + .012, lerp(b[2], t[2], .10)); C.append((u, b, c, t))
    R = []
    for s in rows: R.append(m.ring([shoe_at(*((1 - s) ** 2 * b + 2 * s * (1 - s) * c + s * s * t)) for u, b, c, t in C], None))
    for k, (a, b) in enumerate(zip(R, R[1:])):
        for i in range(n): j = (i + 1) % n; u = (C[i][0] + C[j][0]) / 2; m.face((a[i], a[j], b[j], b[i]), slot=slots(u, (rows[k] + rows[k + 1]) / 2) if slots else "shoes", reg="shoe")
    mid = np.mean([t for _, _, _, t in C], axis=0); inn = lambda d, dy: m.ring([shoe_at(*(t + unit((mid - t) * V3(1, 0, 1)) * d + V3(0, dy, 0))) for _, _, _, t in C], None); e = inn(lip, .006); f = inn(lip * 1.1, -.07); m.bridge(R[-1], e, slot="shoes", reg="shoe"); m.bridge(e, f, slot="shoes", reg="shoe", tone=.4); return C

@part("shoes:sneakers")
def sneakers(B, q):
    """Example shoe: a low lace-up trainer with a flat-sided rubber sole, a toe cap, a heel tab, a padded edge, a tongue and laces."""
    m = Mesh(); n = [28, 20, 12, 8][q]; tp = table([(0, 0, .425, -.262), (.03, .050, .420, -.250), (.10, .098, .385, -.185), (.22, .112, .345, -.085), (.34, .098, .350, .010), (.44, .074, .352, .070), (.56, .062, .318, .145), (.70, .055, .275, .225), (.84, .038, .248, .278), (1, 0, .240, .292)]); top = lambda u: tuple(tp(u))
    sole(m, n, [(.004, -.022), (.014, .004), (.014, .004), (.044, .008), (.044, .008), (.049, .002), (.054, .008), (.054, .008), (.094, .002), (.094, .002), (.098, -.012)] if q == 0 else [(.004, -.018), (.014, .004), (.014, .004), (.094, .004), (.094, .004), (.098, -.012)] if q == 1 else [(.004, 0), (.094, 0)])
    slots = lambda u, s: "shoes2" if (u > .86 and s < .50) or (u < .07 and s > .40) or (.36 < u < .90 and s > .80) else "shoes"
    C = upper(m, n, [0, .10, .24, .42, .60, .80, .80, .93, 1] if q == 0 else [0, .22, .50, .80, 1] if q == 1 else [0, .45, 1], top, slots=slots if q < 2 else None)
    if q < 2:      # tongue
        P = spline([(0, .215, .300), (0, .262, .235), (0, .318, .130), (0, .372, .045), (0, .445, -.010)], 6 if q == 0 else 4); w = lambda t: lerp(.050, .064, t); xs = (-1, -.55, 0, .55, 1); fw = lambda x: -.022 * x * x; back = V3(0, -.006, -.016)
        A = [m.ring([shoe_at(*(p + V3(x * w(i / (len(P) - 1)), fw(x), 0))) for x in xs], None) for i, p in enumerate(P)]; A.append(m.ring([shoe_at(*(P[-1] + back + V3(x * w(1) * .96, fw(x), 0))) for x in xs], None)); A.append(m.ring([shoe_at(*(P[-3] + back * 1.4 + V3(x * w(1) * .9, fw(x), 0))) for x in xs], None))
        for a, b in zip(A, A[1:]): m.bridge(a, b, closed=False, slot="shoes", reg="shoe")
    if q == 0:      # laces: crossed, with a bow
        E = [(lambda t: V3(t[0] + .012, t[1] + .010, t[2]))(top(u)) for u in (.76, .67, .58, .49, .42)]; r = (.0115, .0055)
        for i in range(4):
            for sg in (1, -1): a, b = E[i] * V3(sg, 1, 1), E[i + 1] * V3(-sg, 1, 1); c = (a + b) / 2 + V3(0, .020 + .004 * sg, .012); tube([shoe_at(*p) for p in spline([a, c, b], 5)], r, 4, m=m, slot="white", reg="shoe", caps=(False, False))
        k = (E[4] * V3(0, 1, 1)) + V3(0, .026, .020); ball(shoe_at(*k), (.017, .013, .014), 6, 4, m=m, slot="white", reg="shoe")
        for sg in (1, -1): tube([shoe_at(*(k + V3(sg * x, y, z))) for x, y, z in ((0, 0, 0), (.040, .022, .030), (.082, .004, .052), (.084, -.024, .056), (.046, -.012, .040), (.004, 0, .006))], r, 4, m=m, slot="white", reg="shoe", caps=(False, False)); tube([shoe_at(*(k + V3(sg * x, y, z))) for x, y, z in ((0, 0, 0), (.022, -.012, .050), (.052, -.044, .098))], (.009, .005), 4, m=m, slot="white", reg="shoe")
    m.weigh(shoe_w); return m.both(), dict(uv=lambda p, a, fc: (p[2] + .3 * p[0], p[1]), meta=dict(hide=["foot"]))
