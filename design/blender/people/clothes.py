# Town people: clothes, layers, shoes and bags. HOW TO ADD A GARMENT
#   1. @part("top:shirt") names it "<slot of the look>:<id>"; ids come from js/cast2/parts.js.
#   2. fn(B, q) returns (mesh, options). B = the body (base.py), q = level: 0 player, 1 near, 2 middle, 3 far.
#   3. body.cage(B, …) wraps rings round the body: torso heights, distances along the arm, heights down the leg. `off` is
#      how far the cloth stands off, drape how much it bridges hollows. Landmarks: core.J (joints), SH, CHIN; never point numbers.
#   4. .subdiv() makes it round, .hem() gives the edges thickness, B.lift() keeps it off the skin, details come last.
#   5. options: uv=cloth_uv, sheet="torso" (folds), meta=dict(hide=[skin zones it covers completely], mats={slot: [surface, roughness]}).
# Goals per part: level 0 about 2500 triangles (shoes 1500), 1: 900, 2: 300, 3: 80.
from core import *
from body import cage, cloth_uv, shoe, leg_w, arm_w, torso_w, F
from sdf import *
PARTS = {}
def part(*names):
    def deco(fn):
        for n in names: PARTS[n] = (lambda B, q, n=n: fn(B, q, n.split(":")[1])) if len(names) > 1 else fn
        return fn
    return deco
def sheets(torso, sleeve): return lambda a: sleeve if a[2][:3] == "arm" else torso if a[2] in ("torso", "") else None
def on_front(B, m, y, x=0.0, off=0.0):
    """A point on the front of a garment m at height y, x to the side, and its outward direction."""
    t = m.bvh(); h = t.ray_cast(Vector((x, y, 2)), Vector((0, 0, -1))); return (np.array(h[0]) + np.array(h[1]) * off, np.array(h[1])) if h[0] is not None else (V3(x, y, .3), V3(0, 0, 1))
def button(m, p, n, r=.020, w=None, slot="button", reg="torso"):
    """A small round button with a rim, lying on the cloth."""
    x = unit(np.cross(V3(0, 1, 0), n)); y = np.cross(n, x); R = [m.ring([p + (x * math.cos(a) + y * math.sin(a)) * k * r + n * h for a in [pi2 * i / 8 for i in range(8)]], w) for k, h in ((1, 0), (1, .008), (.72, .010), (.6, .006))]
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
    T = [2.86, 2.98, 3.18, 3.40, 3.62, 3.84, 4.08, 4.30, 4.52, 4.72] if q < 2 else [2.90, 3.30, 3.70, 4.08, 4.30, 4.52, 4.72] if q < 3 else [2.92, 3.62, 4.30, 4.52, 4.72]
    A = [.05, .20, .42, .66, .86, 1.02, 1.12, 1.24, 1.44, 1.66, 1.84, 1.93] if q < 2 else [.05, .5, 1.02, 1.3, 1.9] if q < 3 else [.05, 1.0, 1.9]
    m = cage(B, torso=T, neck=[4.84, 4.92] if q < 3 else [4.88], arms=A, off=lambda y: .055 if y < 3.7 else lerp(.055, .034, smooth(3.7, 4.6, y)), aoff=lambda d: .046 if d < 1.86 else .030, neckoff=lambda y: .024, slot="top", drape=.8)
    m.map(lambda p: V3(p[0], p[1] - .13 * smooth(.25, 0, abs(p[0])) * smooth(3.0, 2.86, p[1]), p[2]) if p[1] < 3.0 and abs(p[0]) < 1 else p)     # the hem hangs lower in front and behind
    cuff = lambda p: np.dot(V3(abs(p[0]), p[1], p[2]) - SH, ARM_DIR) > 1.78 and abs(p[0]) > 1
    if q == 0: m = m.subdiv(); m.even_weights(1)
    B.lift(m, .016 if q < 2 else .024); m.paint(lambda c, a: (a[0], .94 if cuff(c) and False else a[1], a[2]))
    if q < 2: m.hem(.016, .06, keep=lambda p: p[1] > 4.8)
    opt = dict(uv=cloth_uv, sheet=sheets("torso", "sleeve"), meta=dict(hide=["chest", "belly", "hips", "uparmA", "uparmB", "forearmA", "collar"], covers=["waist"]))
    if q > 1: return m, opt
    # collar: a stand round the neck and two leaves folded over it
    n = 20 if q == 0 else 12; rows = []; c0 = V3(0, 0, -.095)
    def at(a, y, off): p = B._out(V3(0, y, -.10), V3(math.sin(a), 0, math.cos(a)), ("neck", "torso", "head"), .5, .19); return V3(math.sin(a) * (p + off), y, -.10 + math.cos(a) * (p + off))
    A_ = [lerp(.10, pi2 - .10, i / n) for i in range(n + 1)]; dip = lambda a: .075 * smooth(1.5, 0, min(a, pi2 - a)); tip = lambda a: .115 * gauss(min(a, pi2 - a) - .22, .22)
    for y, off, k in ((4.86, .030, 0), (4.93, .026, 0), (5.02, .028, 0), (5.035, .040, .0), (5.015, .054, 0), (4.95, .066, .45), (4.885, .078, 1)): rows.append(m.ring([at(a, y - dip(a) * (1 - .3 * (y > 5)) - tip(a) * k, off + .010 * k) for a in A_], [torso_w(y) for _ in A_]))
    for a, b in zip(rows, rows[1:]): m.bridge(a, b, closed=False, slot="top", reg="collar")
    # placket with buttons, pocket, cuffs' edge
    ys = np.linspace(4.74, 2.88, 13 if q == 0 else 7); P, N = zip(*[on_front(B, m, y, 0, .002) for y in ys]); ribbon(m, list(P), list(N), .085, "top", h=.009, ws=[torso_w(p[1], .001) for p in P], tone=1.03)
    if q == 0:
        for y in (4.70, 4.42, 4.14, 3.86, 3.58, 3.30, 3.04): p, nn = on_front(B, m, y, 0, 0); button(m, p, nn, w=torso_w(y))
        g = [[on_front(B, m, lerp(4.36, 4.10, j / 3) - (.03 if j == 3 and i == 2 else 0), lerp(.14, .36, i / 4), .008) for i in range(5)] for j in range(4)]; R = [m.ring([p for p, _ in r], [torso_w(p[1], p[0]) for p, _ in r]) for r in g]
        for a, b in zip(R, R[1:]): m.bridge(a, b, closed=False, slot="top", reg="torso", tone=1.02)
    return m, opt

@part("bottom:jeans")
def jeans(B, q):
    """Straight jeans with a waistband, back pockets and turned hems."""
    T = [2.90, 3.04, 3.20, 3.36, 3.46] if q < 3 else [2.90, 3.40]; L = [2.66, 2.36, 2.06, 1.84, 1.66, 1.46, 1.16, .84, .54, .34, .24] if q < 2 else [2.5, 1.95, 1.66, 1.2, .3] if q < 3 else [1.66, .3]
    m = cage(B, torso=T, legs=L, off=lambda y: .024, loff=lambda y: lerp(.030, .075, smooth(1.9, .5, y)), slot="bottom", drape=0, crotch=2.84)
    if q == 0: m = m.subdiv(); m.even_weights(1)
    B.lift(m, .012 if q < 2 else .022); m.paint(lambda c, a: (a[0], 1.05 if c[1] > 3.395 else a[1], "waist" if c[1] > 3.10 and a[2] == "torso" else a[2]))
    if q < 2: m.hem(.016, .05)
    if q == 0:
        for s in (1, -1):
            for x0 in (.10,):
                t = m.bvh(); G = []
                for j in range(4): G.append([(lambda h: (np.array(h[0]) + np.array(h[1]) * .009, torso_w(h[0][1], h[0][0])))(t.ray_cast(Vector((s * lerp(x0, .34, i / 3), lerp(3.24, 2.98, j / 3) - (.03 if j == 3 and i in (1, 2) else 0), -2)), Vector((0, 0, 1)))) for i in range(4)])
                R = [m.ring([p for p, _ in r], [w for _, w in r]) for r in G]
                for a, b in zip(R, R[1:]): m.bridge(a, b, closed=False, slot="bottom", reg="waist", tone=1.05)
    if q < 2: p, n = on_front(B, m, 3.42, 0, 0); button(m, p, n, .026, torso_w(3.42), "gold", "waist")
    return m, dict(uv=cloth_uv, sheet="jeans", meta=dict(hide=["hips", "thighA", "thighB", "shinA", "shinB"], mats={"bottom": ["denim", .88]}))

@part("shoes:sneakers")
def sneakers(B, q):
    """Example of sculpted (organic) parts: the upper and the sole are two soft bodies that sit in each other, so their border is a clean line."""
    from body import foot_w, FX
    at = lambda p: np.column_stack([np.abs(p[:, 0]) + .055 * sm(.05, .6, p[:, 2]) - FX, p[:, 1], p[:, 2]])
    def upper(p):
        P = at(p); u = cap(P, (0, .20, -.115), (0, .150, .34), .142, .122, flat=((1, 0, 0), .90)); u = smin(u, ell(P, (.004, .130, .43), (.140, .100, .205)), .07); u = smin(u, cap(P, (0, .24, -.085), (0, .47, -.055), .122, .124), .09); u = smax(u, P[:, 1] - .44 - .16 * np.clip(-P[:, 2] - .02, -.1, .16), .02)
        u = smax(u, -cap(P, (0, .42, -.055), (0, .60, -.050), .098, .110), .012); u = smin(u, ell(P, (0, .385, .035), (.070, .110, .045)), .02)           # opening and tongue
        if q < 2:
            for z, y in ((.075, .372), (.135, .338), (.195, .308), (.255, .280)): u = smin(u, cap(P, (-.058, y - .022, z), (.058, y - .022, z), .015), .006)
        return smax(u, .06 - P[:, 1], .01)
    def sole(p):
        P = at(p); s = bar(P, (.002, .056, .165), (.158, .056, .480), .045); s = smax(s, ell(P, (.002, .056, .160), (.172, .6, .500)), .03); s = smax(s, -ell(P, (-.17, .0, .10), (.05, .3, .16)), .05); return smax(s, .004 + .035 * sm(.42, .70, p[:, 2]) - P[:, 1], .01)
    n = [900, 420, 150, 44][q]; h = .015 if q < 2 else .024; lace = lambda c: .04 < c[2] < .29 and c[1] > .26 and abs(abs(c[0]) + .055 * smooth(.05, .6, c[2]) - FX) < .064
    m = organic(upper, (.04, .03, -.32), (.46, .60, .72), h, n, slot="shoes", reg="shoe"); m.paint(lambda c, a: ("shoes2" if lace(c) and q == 0 else "shoes", 1.0, "shoe")); m.add(organic(sole, (.02, -.02, -.36), (.46, .14, .74), h, n // 3, slot="sole", reg="shoe"))
    m.weigh(lambda p: foot_w(p) if p[1] < .30 else wmix(foot_w(p), leg_w(p[1]), .5 * smooth(.30, .5, p[1]))); return m.both(), dict(uv=lambda p, a, fc: (p[2] + .3 * p[0], p[1]), meta=dict(hide=["foot"]))
