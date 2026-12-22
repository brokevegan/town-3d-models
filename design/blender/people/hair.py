# Town people: hair. HOW TO ADD A HAIRSTYLE
#   Hair is made of cards: narrow, slightly arched strips that carry painted strands (sheets.py STRIPS) and lie over each
#   other in layers, on top of a thin opaque under-layer that hides the scalp.
#   1. @style("shoulder") names it (ids: PARTS2.style in js/cast2/parts.js).  fn(H, q) gets a Hair kit H and the level q.
#   2. H.under(line)            the under-layer down to the hairline (hairline() gives a normal one)
#   3. H.comb(root, way, …)     grows one card: it starts on the scalp at root = (t, y), sets off in direction `way`, falls with
#                               `heavy`, keeps `lift` off the skin, neck and shoulders, and stops at height `end` or length `long`
#   4. Work from the lowest layer (nape) up to the top layer (parting); darker tone below, lighter on top.
#   Levels 2 and 3 are made by themselves (one soft shape round all cards). Cards that a hat must remove (buns, tails on
#   top of the head) get reg="updo"; everything else is pressed flat under a hat by the app.
# Goals: level 0 up to 5000 triangles, 1 up to 1500, 2 about 350, 3 about 90.
from core import *
import sheets, sdf
STYLES = {}; pi = math.pi
def style(*names):
    def deco(fn):
        for n in names: STYLES[n] = fn
        return fn
    return deco
def wrap(t): return (t + pi) % (2 * pi) - pi
def hairline(front=.80, temple=.70, burn=.44, ear=.56, back=.10):
    """Height of the edge of the hair, all the way round (chin 0, crown 1)."""
    f = table([(0, front), (.45, front - .005), (.80, temple), (1.10, lerp(temple, burn, .5)), (1.32, burn), (1.50, burn + .02), (1.72, ear), (2.0, ear - .14), (2.35, back + .10), (2.8, back + .01), (pi, back)]); return lambda t: float(f(abs(wrap(t)))[0])
class Hair:
    def __init__(s, B, q, seed=1): s.B, s.q, s.m, s.uv, s.N, s.r, s.pts = B, q, Mesh(), [], [], np.random.default_rng(seed), []
    def _strip(s, kind): k = [n for n in sheets.STRIPS if n.rstrip("0123456789") == kind]; return sheets.STRIPS[k[int(s.r.integers(len(k)))]]
    def under(s, line, lift=.014, kind="straight", tone=.62):
        """The opaque under-layer. Its edge ends in painted tips."""
        n, rows = [(44, 7), (28, 5), (20, 4), (10, 3)][s.q]; B = s.B; G = []; T = [2 * pi * i / n for i in range(n)]; u0, u1 = sheets.STRIPS[kind + "0"]; a, b = lerp(u0, u1, .28), lerp(u0, u1, .72)
        for k in range(rows + 1): G.append([s._v(B.at_ph(t, max(.03, B.ph_of(t, line(t)) * (k / rows) ** .85), lift if k < rows else .004), B, t) for t in T])
        for k in range(rows):
            for i in range(n): j = (i + 1) % n; u = (a, b) if i % 2 else (b, a); v = lambda q: .06 + .5 * q / rows if q < rows else (.97 if abs(wrap(T[i])) > .9 else .62); s.m.face((G[k][i], G[k][j], G[k + 1][j], G[k + 1][i]), slot="hair", tone=tone * (.8 if k == rows - 1 else 1), reg="under"); s.uv.append([(u[0], v(k)), (u[1], v(k)), (u[1], v(k + 1)), (u[0], v(k + 1))])
    def _v(s, p, B, t=None, n=None): s.N.append(unit(p - B.SC) if n is None else n); return s.m.vert(p, "head")
    def path(s, root, way, long=9, end=-9, lift=(.02, .05), heavy=2.0, wild=.0, step=.07, press=("head", "neck", "torso"), free=1.12, close=.22):
        """Grows one strand. root: (t, y) on the scalp or a point; way: direction it sets off in; heavy: how fast it falls;
        close: how strongly it is drawn back to head and neck; free: the face stays clear up to this angle from the front (0 = fringe allowed)."""
        B = s.B; p = B.on_head(*root, .004) if len(root) == 2 else np.array(root, float); d = unit(np.array(way, float)); P = [p]; L = 0
        while L < long and p[1] > end and len(P) < 60:
            f = min(1, L / .35); d = unit(d + V3(0, -1, 0) * heavy * step * (1.2 + L) + s.r.normal(0, 1, 3) * wild * step); q = p + d * step; c, n, h, _ = B.near(q, press); w = lerp(lift[0], lift[1], f)
            q = c + n * w if h < w else q + (c - q) * min(1, (h - w) / max(h, 1e-6)) * close * f
            if free:
                t, _, _ = B.where(q); lim = free * smooth(.80, .60, (q[1] - CHIN) / .867) * (1 if q[1] > CHIN - .1 else smooth(CHIN - .5, CHIN - .1, q[1]) * .5 + .5)
                if abs(t) < lim: r_ = math.hypot(q[0], q[2] - B.SC[2]); a = math.copysign(lim, t if abs(t) > .02 else d[0]); q = V3(math.sin(a) * r_, q[1], B.SC[2] + math.cos(a) * r_)
            d = unit(q - p); p = q; L += step; P.append(p)
        return P
    def card(s, P, width, kind="straight", tone=1.0, reg="", bone=None, tip=1.0, face=None):
        """Lays a card along points P. width: a number or a function of 0 root … 1 tip. face: direction its flat side looks (default: away from the head)."""
        n = max(3, [min(len(P), 9), 5, 4, 3][s.q]); Q = spline(P, n); B = s.B; s.pts += Q; w = F(width); a, b = s._strip(kind); fr = []; side0 = None
        for i, p in enumerate(Q):
            t = unit(Q[min(i + 1, n - 1)] - Q[max(i - 1, 0)]); c = B.SC + V3(0, min(0, p[1] - B.SC[1] + .25), 0); o = unit(p - c) if face is None else np.array(face, float); sd = np.cross(t, o); sd = unit(sd) if np.linalg.norm(sd) > .05 else side0; sd = -sd if side0 is not None and np.dot(sd, side0) < 0 else sd; side0 = sd; fr.append((unit(np.cross(sd, t)) if np.dot(np.cross(sd, t), o) > 0 else -unit(np.cross(sd, t)), sd))
        cols = [(-1, 0), (0, 1), (1, 0)] if s.q == 0 else [(-1, 0), (1, 0)]; R = []
        for i, p in enumerate(Q): k = i / (n - 1); h = w(k); o, sd = fr[i]; R.append([s._v(p + sd * h * x / 2 + o * h * .16 * c, B, n=unit(o * 1.0 + sd * x * .55)) for x, c in cols]); [s.m.w.__setitem__(j, bone(p) if callable(bone) else W(**{bone: 1})) for j in R[-1] if bone]
        for i in range(n - 1):
            for j in range(len(cols) - 1): f = lambda jj: lerp(a, b, jj / (len(cols) - 1)); g = lambda ii: ii / (n - 1) * tip; s.m.face((R[i][j], R[i][j + 1], R[i + 1][j + 1], R[i + 1][j]), slot="hair", tone=tone * lerp(.74, 1.0, smooth(0, .35, (i + .5) / n)), reg=reg); s.uv.append([(f(j), g(i)), (f(j + 1), g(i)), (f(j + 1), g(i + 1)), (f(j), g(i + 1))])
    def comb(s, root, way, width=.13, kind="straight", tone=1.0, reg="", bone=None, tip=1.0, **k): s.card(s.path(root, way, **k), width, kind, tone, reg, bone, tip)
    def done(s):
        if s.q < 2: return s.m, dict(corner=s.uv, normals=s.N, asis=True, noao=True, meta=dict(card=1))
        # further away: one soft shape round everything
        from mathutils.kdtree import KDTree
        P = [p for a in (s.pts[i:i + 2] for i in range(len(s.pts) - 1)) for p in a] + [p for p in s.m.v[::2]]; X = np.array(P); lo, hi = X.min(axis=0) - .12, X.max(axis=0) + .12; f = lambda q: sdf.smin(np.sqrt(((q[:, None, :] - X[None, ::max(1, len(X) // 260), :]) ** 2).sum(axis=2)).min(axis=1) - .075, sdf.ell(q, s.B.SC + V3(0, .02, -.02), (.29, .33, .36)), .06)
        g = lambda q: np.concatenate([f(q[i:i + 20000]) for i in range(0, len(q), 20000)]); m = sdf.organic(g, lo, hi, .055 if s.q == 2 else .07, [0, 0, 420, 110][s.q], slot="hair"); m.bone("head"); keep = [i for i, t in enumerate(m.f) if s._seen(np.mean([m.v[j] for j in t], axis=0))]; m.f = [m.f[i] for i in keep]; m.a = [m.a[i] for i in keep]; m.map(lambda p: s._clear(p)); u0, u1 = sheets.STRIPS["straight0"]
        uv = []
        for t in m.f: a = [math.atan2(m.v[i][0], m.v[i][2] + .04) for i in t]; a = [x + round((a[0] - x) / (2 * pi)) * 2 * pi for x in a]; uv.append([(lerp(u0, u1, .28 + .44 * abs((x * 3) % 2 - 1)), min(.55, max(.05, (CHIN + 1 - m.v[i][1]) * .3))) for x, i in zip(a, t)])
        return m, dict(corner=uv, asis=False, noao=True, meta=dict(card=1))
    def _clear(s, p): q, n, d, _ = s.B.near(p, ("head", "neck", "torso")); return q + n * .02 if d < .02 else p
    def _seen(s, p): # the face stays free
        t, ph, d = s.B.where(p); return d > .045 or not (abs(t) < 1.15 and p[1] < CHIN + .80 * .867 and p[1] > CHIN - .1)
def F(v): return v if callable(v) else (lambda t: v)

@style("shoulder")
def shoulder(H, q):
    """Example hairstyle: a side parting, combed to both sides, ending on the shoulders."""
    B, r = H.B, H.r; H.under(hairline()); n = [1.0, .45, .5, .4][q]; px = .16; E = CHIN - .42; wd = lambda k: (lambda t: k * (1 if q == 0 else 1.5) * lerp(.85, 1, smooth(0, .3, t)) * lerp(1, .6, smooth(.75, 1, t)))
    for y, m, lift, tn in ((.20, 15, .020, .62), (.38, 17, .028, .70), (.54, 19, .036, .78)): # layers from the nape up, only behind the ears' line
        for i in range(int(m * n)): t = pi + lerp(-1.62, 1.62, (i + r.uniform(.2, .8)) / int(m * n)); y_ = max(y, hairline()(t) + .02); H.comb((t, y_ + r.uniform(-.02, .02)), (math.sin(t) * .3, -1, math.cos(t) * .3), wd(.150), tone=tn, end=E + r.uniform(-.05, .08), lift=(lift, lift + .02), heavy=2.5)
    m = int(17 * n); part = lambda k: (px * lerp(1, .3, k), lerp(.12, 1.0, k)) # the parting runs from the forehead to the crown
    for layer, lift, tn, dy in ((0, .034, .86, 0), (1, .048, .96, .5), (2, .060, 1.04, .25)):
        for sd in (1, -1):
            for i in range(m):
                k = (i + dy + r.uniform(-.15, .15)) / m; a = lerp(-.02, 2.6, k); z = lerp(.30, -.33, min(k * 1.25, 1)); x = px * lerp(1, .15, min(1, k * 1.2)); o = V3(x + sd * .008, 0, z) + V3(0, 9, 0); h = B.tree(("head",))[0].ray_cast(Vector(o), Vector((0, -1, 0))); p = np.array(h[0]) if h[0] is not None else B.on_head(pi, .9, .004)
                back = lerp(.10 if sd > 0 else -.05, -1.6, smooth(0, .9, k)); H.comb(p, (sd * 1.0, .12, back), wd(.155), tone=tn * r.uniform(.94, 1.05), end=E + r.uniform(-.07, .06) + (.10 if k < .2 else 0), lift=(lift * .55, lift + .012 * layer), heavy=1.9 if sd < 0 else 2.2, wild=.25)
    if q == 0:
        for i in range(16): t = r.uniform(-2.9, 2.9); H.comb((t, max(hairline()(t) + .04, .62)), (math.sin(t), .1, math.cos(t)), .10, "wisp", 1.1, end=E + r.uniform(-.1, .2), lift=(.07, .095), heavy=2.0, wild=.8)

@style("side")
def side(H, q):
    """A short cut with a parting: the top combed over in overlapping rows, sides and back short and close."""
    B, r = H.B, H.r; ln = hairline(burn=.46, back=.13); H.under(ln, tone=.72); n = [1.0, .5, .5, .4][q]; k_ = 1 if q == 0 else 1.45
    for y, m in ((.16, 13), (.24, 16), (.33, 18), (.42, 22), (.51, 26), (.60, 28), (.69, 26)): # short layers round the back and sides
        for i in range(int(m * n)):
            t = pi + lerp(-1.95, 1.95, (i + r.uniform(.2, .8)) / int(m * n))
            if y + .03 < ln(t) or (abs(wrap(t)) < 1.55 and y < .5): continue
            H.comb((t, y + .07 + r.uniform(-.02, .02)), (math.sin(t) * .15, -1, math.cos(t) * .15 - .25 * (abs(wrap(t)) < 2)), .135 * k_, "short", lerp(.74, .95, y / .7), long=r.uniform(.17, .24), lift=(.008, lerp(.016, .035, y)), heavy=.5, wild=.4)
    px = .17
    for row in range(int([11, 7, 6, 4][q])): # the top, from the crown forwards, each row over the one behind it
        z = lerp(-.36, .315, row / ([11, 7, 6, 4][q] - 1)); vol = lerp(.045, .115, smooth(-.2, .30, z))
        for i in range(int(8 * n) + 1):
            x = px + .012 - (i / (int(8 * n) + 1)) * .36; h = B.tree(("head",))[0].ray_cast(Vector((x, 9, z + r.uniform(-.02, .02))), Vector((0, -1, 0)))
            if h[0] is None: continue
            front = smooth(.05, .30, z); H.comb(np.array(h[0]), (-1, .75 * front + .25, .45 * front - .35 * (1 - front)), .150 * k_, "short", r.uniform(.94, 1.08), long=r.uniform(.34, .46), lift=(.02, vol), heavy=1.3, wild=.35)
        h = B.tree(("head",))[0].ray_cast(Vector((px + .015, 9, z)), Vector((0, -1, 0)))
        if h[0] is not None:
            for i in range(2): H.comb(np.array(h[0]), (1, .1, -.25), .14 * k_, "short", .95, long=r.uniform(.26, .34), lift=(.012, .034), heavy=2.0, wild=.3)

PARTS = {"style:" + n: (lambda B, q, fn=fn: (lambda H: (fn(H, q), H.done())[1])(Hair(B, q))) for n, fn in STYLES.items()}
