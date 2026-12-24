# All hats and glasses (ids: PARTS2.hat and PARTS2.glasses in js/cast2/parts.js). Made with the kit in headgear.py.
#   python design/blender/any.py --online design/blender/people/build.py headgear_all
#   python design/blender/any.py --online design/blender/people/headgear_all.py look NAME hat:cap,hat:beret who=woman,man turn=0,90 near=head
#       quick pictures without the app: out/view-NAME.png, one row per part (also for shoes: near=feet, and bags: near=body)
# How a hat is made here:
#   Seat(B, line, off)   where it sits: line = height round the head (edge()), off = distance off the skin; seat.at(t, r, h, d) are the hat's
#                        own coordinates: direction t, r = 1 on the seat line, h over it, d outwards. Crowns and brims are rings in them.
#   cloth(...)           cloth that follows the skull instead (caps, wraps, hoods)
#   @hat("cap")          fn(B, q, id) -> mesh, dict(inner= the mesh hair must stay inside, line= the seat line, meta=, uv=).
#                        fn is called with q 0 and 1 only; 2 and 3 are the same shape with fewer triangles.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from headgear import *
TAU = 2 * pi
BUDGET = {"hat": (1200, 550, 180, 90), "glasses": (1200, 400, 180, 140), "shoes": (3000, 840, 260, 170), "bag": (2000, 700, 260, 120)}
tw = lambda t: (t + pi) % TAU - pi
count = lambda m: sum(len(f) - 2 for f in m.f)
def edge(front, side, back):
    """Seat line of a hat: like the kit's edge(), but one even curve without a corner at the back of the head."""
    a, b, c = ((front + back) / 2 + side) / 2, (front - back) / 2, ((front + back) / 2 - side) / 2; return lambda t: a + b * math.cos(t) + c * math.cos(2 * t)
def weld(m, e=4):
    """Joins points at the same place (hard edges are made of double points), so that fewer triangles leave no gaps."""
    o = Mesh(); at, new = {}, []
    for p, w in zip(m.v, m.w):
        k = tuple(np.round(p, e))
        if k not in at: at[k] = o.vert(p, w)
        new.append(at[k])
    for f, a in zip(m.f, m.a):
        g = [new[i] for i in f]; g = [i for k, i in enumerate(g) if i != g[k - 1]]
        if len(set(g)) >= 3: o.f.append(tuple(g)); o.a.append(a)
    return o
def slim(m, n):
    """The same shape with at most n triangles."""
    m = weld(m); k = n
    while count(m) > n: r = reduce(m, k); k *= .93; m = r if count(r) <= n else m
    return m
def votes(m, faces, t):
    """Area of the faces that look outwards and inwards: behind a face there is soon more of the part (its other side, what it lies on), in front there is air."""
    good = bad = 0
    for f in faces:
        P = [m.v[i] for i in f]; n = sum((np.cross(P[i] - P[0], P[i + 1] - P[0]) for i in range(1, len(P) - 1)), V3(0, 0, 0)); a = np.linalg.norm(n)
        if a < 1e-9: continue
        n = n / a; c = np.mean(P, axis=0); d = [(lambda h: h[3] if h[0] is not None else 9)(t.ray_cast(Vector(c + n * k * .0008), Vector(n * k), .6)) for k in (1, -1)]
        if d[1] < d[0]: good += a
        elif d[0] < d[1]: bad += a
    return good, bad
def pieces(m):
    up_ = list(range(len(m.v)))
    def root(i):
        while up_[i] != i: up_[i] = up_[up_[i]]; i = up_[i]
        return i
    for f in m.f:
        for i in f[1:]: up_[root(i)] = root(f[0])
    out = {}
    for k, f in enumerate(m.f): out.setdefault(root(f[0]), []).append(k)
    return list(out.values())
def orient(m):
    """Turns every piece whose faces look inwards (light and the baked shadows need the right side)."""
    t = m.bvh()
    for F in pieces(m):
        g, b = votes(m, [m.f[k] for k in F], t)
        if b > g * 1.15:
            for k in F: m.f[k] = tuple(m.f[k][::-1])
    return m
def press_map(B, inner, line, below=.016, grow=.28, gap=.010, nt=32, np_=24, most=2.3, flat=.13, cap=.050, final=None, far=0):
    """How far from the middle of the skull hair may reach (figure.js `press`): inside the hat up to its cloth, at the rim close to
    the skin, and under the rim it comes out thin (for `flat` radians) and opens gently, so no hard ring of hair stands under the hat.
    cap: hair under a hat is never thicker than this. final: the finished mesh of this level (few triangles cut corners: the hair stays under them too)."""
    tf = final.bvh() if final else None; w = [(0, 0)] + ([(x, y) for x in (-.09, .09) for y in (-.05, .05)] if far else [])
    def roof(a, ph):
        H = [tf.ray_cast(Vector(B.SC + e * .15), Vector(e)) for e in (V3(math.sin(p) * math.sin(b), math.cos(p), math.sin(p) * math.cos(b)) for b, p in ((a + x, abs(ph + y)) for x, y in w))]; return min([h[3] + .15 for h in H if h[0] is not None] or [9])
    tr = inner.bvh(); et = B.tree(("ear",))[0]; R = np.zeros((np_, nt)); SK = np.zeros((np_, nt))
    for i in range(nt):
        a = TAU * i / nt; edge_ = B.ph_of(a, line(a)); low = below(a) if callable(below) else below      # below may differ round the head (flat at the temples)
        for j in range(np_):
            ph = most * j / (np_ - 1); d = V3(math.sin(ph) * math.sin(a), math.cos(ph), math.sin(ph) * math.cos(a)); h = tr.ray_cast(Vector(B.SC + d * .15), Vector(d)); skin = SK[j, i] = B.radius(a, ph)
            if ph > edge_ - .04:
                e = et.ray_cast(Vector(B.SC + d * 1.2), Vector(-d), 1.2); out = max(skin + low, 1.2 - e[3] + .008 if e[0] is not None else 0) + grow * max(0, ph - edge_ - flat); R[j, i] = out
            else: out = skin + min(cap, low + .20 * max(0, edge_ - ph - .06)) if cap < 1 else 9; R[j, i] = min(out, h[3] + .15 - gap) if h[0] is not None else out
            if tf and ph <= edge_ - .04: R[j, i] = min(R[j, i], max(skin + .007, roof(a, ph) - (.014 if far else .010)))
    if tf:      # figure.js goes in straight lines from one place of this table to the next: there the hair has to stay inside too (just above the rim, over the ears and in the crease of a crown it came through)
        K = [(i, j, u, v, roof(TAU * (i + u) / nt, most * (j + v) / (np_ - 1))) for i in range(nt) for j in range(np_ - 1) for u, v in ((0, .3), (0, .6), (0, .85), (.5, 0), (.5, .4), (.5, .75))]
        for _ in range(4):
            for i, j, u, v, h in K:
                if h > 2: continue
                c = [(j, i, (1 - u) * (1 - v)), (j, (i + 1) % nt, u * (1 - v)), (j + 1, i, (1 - u) * v), (j + 1, (i + 1) % nt, u * v)]; x = sum(R[a, b] * w for a, b, w in c) - (h - .009)
                if x > 0:
                    for a, b, w in c: R[a, b] = min(R[a, b], max(SK[a, b] + .005, R[a, b] - x * w / sum(z * z for *_, z in c)))
    return dict(t=nt, p=np_, max=most, r=[round(float(x), 3) for x in R.ravel()])
FAR = [False]      # True while a part is made for the levels 2 and 3: small things are left out, ribbons lie further out
def hat(*names):
    def deco(fn):
        for n in names:
            def go(B, q, n=n):
                _BODY[0] = B; FAR[0] = max(0, q - 1); m, o = fn(B, min(q, 1), n); FAR[0] = 0; o = dict(o); inner, line, meta, soft = o.pop("inner"), o.pop("line"), dict(o.pop("meta", {})), o.pop("press", {}); SEATS["hat:" + n] = line; b = BUDGET["hat"][q]
                if q < 2 and count(m) > b: print(f"  hat:{n} level {q}: {count(m)} triangles, budget {b}")
                m = orient(m)
                far = o.pop("far", ())      # small things that are left out from afar
                if q > 1 and far: k = [i for i, a in enumerate(m.a) if a[0] not in far]; m.f, m.a = [m.f[i] for i in k], [m.a[i] for i in k]
                ref = m
                if q: m = orient(slim(m, b))
                if q > 1 and "lift" in o: m = above(B, q, over(B, q, cover(B, lift_off(B, m, o["lift"]), ref, head_points(B), .008), .020), .014)
                elif q > 1: m = lift_off(B, m, .028, it=8, only=lambda p: (lambda d, a: math.acos(max(-1, min(1, d[1] / np.linalg.norm(d)))) < B.ph_of(a, line(a)) - .02)(p - B.SC, math.atan2(p[0] - B.SC[0], p[2] - B.SC[2])))
                if q and "lift" not in o: m = cover(B, m, ref, head_points(B), .006)
                o.pop("lift", 0)
                return m, dict(uv=o.pop("uv", hat_uv2(B)), noao=q > 1, meta=dict(limit=press_map(B, inner, line, final=m, far=q > 1, **soft), **meta), **o)
            PARTS["hat:" + n] = go; OWNER["hat:" + n] = fn.__module__
        return fn
    return deco
def hat_uv2(B, k=.33):
    """Cloth coordinates: round the head and down from the crown; regions "top" and "flat" are laid out flat, "brim" runs in circles."""
    un = lambda a, b: a + round((b - a) / TAU) * TAU
    def f(p, a, c):
        r = a[2]
        if r in ("top", "flat"): return (p[0], p[2])
        q, s = p - B.SC, c - B.SC; t = un(math.atan2(q[0], q[2]), math.atan2(s[0], s[2]))
        if r == "brim": return (t * .5, math.hypot(q[0], q[2]))
        return (t * k, math.atan2(math.hypot(q[0], q[2]), q[1]) * .40)
    return f
_SKIN = []
def skin_points(B, F, ok, way):
    """Corners and middles of the faces F of the skin as ([corners], shares, direction outwards). ok(p), way(p): functions of the place on the plain body."""
    L = [([i], np.ones(1)) for i in sorted({i for f in F for i in f})] + [(list(f), np.full(len(f), 1 / len(f))) for f in F]; P = [(B.V[f] * w[:, None]).sum(axis=0) for f, w in L]
    return [(f, w, way(p)) for (f, w), p in zip(L, P) if ok(p)]
def cover(B, m, ref, L, gap, it=6, high=.10, deep=.07, who=(0, 1, 2, 5), into=-.003):
    """The other way round from lift_off: every point of the skin that the full shape `ref` covers must be covered by the reduced shape m as well, on every kind of body. L: from skin_points. into: a place also counts as covered if the full shape itself lies up to this far under the skin."""
    if not _SKIN: _SKIN.extend(B.shaped(B.V, B.W, mix, "oval") for mix in BODIES)
    t = ref.bvh(); K = [x for x in L if t.ray_cast(Vector((B.V[x[0]] * x[1][:, None]).sum(axis=0) - x[2] * into), Vector(x[2]), high + into)[0] is not None]
    if not K: return m
    PS = [[((_SKIN[b][f] * w[:, None]).sum(axis=0), d) for f, w, d in K] for b in who]
    for _ in range(it):
        TR = [f for f, _ in m.tris()]; D = {}
        for b, PP in zip(who, PS):
            c = Mesh(); c.v = list(B.shaped(np.array(m.v), np.array(m.w), BODIES[b], "oval")); c.w, c.f, c.a = m.w, m.f, m.a; t = c.bvh()
            for p, d in PP:
                if t.ray_cast(Vector(p + d * gap), Vector(d), high)[0] is not None: continue
                h = t.ray_cast(Vector(p + d * gap), Vector(-d), gap + deep)
                if h[0] is None: continue
                for i in TR[h[2]]:
                    if h[3] + .001 > np.linalg.norm(D.get(i, V3(0, 0, 0))): D[i] = d * (h[3] + .001)
        if not D: break
        for i, v in D.items(): m.v[i] = m.v[i] + v
    return m
_HEAD = []
def head_points(B):
    if not _HEAD: _HEAD.extend(skin_points(B, [f for f, r in zip(B.F, B.reg) if r == "head"], lambda p: p[1] > CHIN + .02, lambda p: unit(p - B.SC)))
    return _HEAD
class Seat:
    def __init__(s, B, line, off):
        s.B, s.line, s.off, s._c = B, line, off if callable(off) else (lambda t: off), {}; a, b = s.on(0), s.on(pi); s.o = (a + b) / 2; s.F = unit(a - b); s.X = V3(1, 0, 0); s.U = np.cross(s.F, s.X)
    def on(s, t):
        k = round(tw(t), 4)
        if k not in s._c: s._c[k] = s.B.on_head(t, s.line(t), s.off(t))
        return s._c[k]
    def at(s, t, r=1.0, h=0.0, d=0.0, keep=1.0):
        c = s.on(t) - s.o; k = float(np.dot(c, s.U)); f = c - s.U * k; return s.o + f * r + unit(f) * d + s.U * (h + k * keep)
def turn(m, S, T, prof, slot="hat", reg="", tone=1.0, close=None, w="head"):
    """Rings round a seat. prof: rows of (r, h, d) or functions of t giving them; the same row twice makes a crisp edge."""
    G = []; rows = [(p if callable(p) else (lambda t, p=p: p)) for p in prof]
    for p in rows: G.append(m.ring([S.at(t, *p(t)) for t in T], w))
    for k, (a, b) in enumerate(zip(G, G[1:])):
        if prof[k] is not prof[k + 1]: pick = lambda x: x[k] if isinstance(x, (list, tuple)) else x; m.bridge(a, b, slot=pick(slot), reg=pick(reg), tone=pick(tone))
    if close is not None: c = m.vert(S.at(0, 0, *close) if isinstance(close, tuple) else close, w); g = G[-1]; [m.face((g[i], g[(i + 1) % len(g)], c), slot=slot if isinstance(slot, str) else slot[-1], reg=reg if isinstance(reg, str) else reg[-1], tone=tone if isinstance(tone, (int, float)) else tone[-1]) for i in range(len(g))]
    return G
def cloth(m, B, T, line, off, rows, slot="hat", reg="", tone=1.0, w="head", skip=None):
    """Cloth that follows the skull from the crown to `line`; off(t, s): distance off the skin, s = 0 crown … 1 line. rows: values of s. slot, tone: values or functions (t, s)."""
    G = []; fn = lambda x: x if callable(x) else (lambda t, s, x=x: x); off, slot, tone = fn(off), fn(slot), fn(tone); P = [B.ph_of(t, line(t)) for t in T]
    for s in rows: G.append(m.ring([B.at_ph(t, ph * s, off(t, s)) for t, ph in zip(T, P)], w))
    n = len(T); mid = lambda i: T[i] + tw(T[(i + 1) % n] - T[i]) / 2
    for a, b, s0, s1 in zip(G, G[1:], rows, rows[1:]):
        for i in range(n):
            j = (i + 1) % n
            if not (skip and skip(mid(i), (s0 + s1) / 2)): m.face((b[i], b[j], a[j], a[i]), slot=slot(mid(i), (s0 + s1) / 2), reg=reg, tone=tone(mid(i), (s0 + s1) / 2))
    if rows[0] < .4: c = m.vert(B.at_ph(0, .001, off(0, 0)), w); [m.face((G[0][i], G[0][(i + 1) % n], c), slot=slot(mid(i), 0), reg=reg, tone=tone(mid(i), 0)) for i in range(n)]
    return G
round_ = lambda n, t0=0.0: [t0 + TAU * i / n for i in range(n)]
rim_off = lambda front=.013, side=.034: (lambda t: lerp(front, side, smooth(.45, 1.0, abs(tw(t)))))
def star(m, c, n, up_, r, slot, k=5, inner=.45, h=.010, turn_=0.0):
    """A small raised star (k points) or sun lying on a surface."""
    x = unit(np.cross(up_, n)); y = np.cross(n, x); q = m.ring([c + (x * math.sin(a) + y * math.cos(a)) * r * (1 if i % 2 == 0 else inner) for i, a in enumerate(turn_ + pi * i / k for i in range(2 * k))], "head"); v = m.vert(c + n * h, "head"); [m.face((q[i], q[(i + 1) % (2 * k)], v), slot=slot, reg="flat") for i in range(2 * k)]
def disc(m, c, n, up_, r, slot, k=10, h=.006, reg="flat"):
    """A small round badge; h 0: only a flat spot."""
    x = unit(np.cross(up_, n)); y = np.cross(n, x); ring_ = lambda s, z: m.ring([c + (x * math.sin(a) + y * math.cos(a)) * r * s + n * z for a in round_(k)], "head"); t = ring_(.96, h)
    if h > .002: m.bridge(t, ring_(1, 0), slot=slot, reg=reg)
    m.face(t, slot=slot, reg=reg)
def on_mesh(m, a, b):
    """Where the line from a to b meets the mesh, and the direction that faces a."""
    h = m.bvh().ray_cast(Vector(a), Vector(unit(b - a))); n = np.array(h[1]); return np.array(h[0]), n if np.dot(n, a - b) > 0 else -n
def outward(B, p): return unit(p - B.SC)
def leaf(m, P, wide, thick, seg=6, slot="hat", up=V3(0, 0, 1), tone=1.0, reg="cuff", w="head"):
    """A soft, flat piece of cloth along points P (tails, bow loops, knots). wide, thick: functions of 0..1."""
    return tube(P, lambda t: (wide(t), thick(t)), seg, m=m, w=w, slot=slot, reg=reg, up=up, tone=tone)
def swag(m, B, T, y, off, w, thick, slot="hat", reg="", tone=1.0, seg=4, closed=True):
    """One wound layer of cloth: a rounded band round the head. y, off, w (its height), thick: numbers or functions of the direction."""
    fn = lambda x: x if callable(x) else (lambda t, x=x: x); y, off, w, thick = fn(y), fn(off), fn(w), fn(thick); S_ = {4: ((-.5, -.10), (-.42, .72), (.05, 1.0), (.42, .55), (.5, -.25)), 3: ((-.5, -.1), (-.3, .95), (.3, .8), (.5, -.25)), 2: ((-.5, 0), (0, 1), (.5, -.2))}[seg]
    R = [m.ring([B.on_head(t, min(.985, y(t) + w(t) * a), off(t) + thick(t) * b) for t in T], "head") for a, b in S_]
    for i, (a, b) in enumerate(zip(R, R[1:])): m.bridge(a, b, closed=closed, slot=slot, reg=reg, tone=tone * (.82 if i == 0 or i == len(R) - 2 else 1.0))

# ---------- knitted ----------
def pompom(m, c, r, q, slot="cream", seed=3):
    """A ball of wool: tufts all over, without single spikes."""
    k, l = (6, 4) if FAR[0] else [(14, 9), (8, 6)][q]; g = Mesh(); ball(c, r, k, l, m=g, w="head", slot=slot, reg="flat"); z = np.random.default_rng(seed); g.v = [c + (p - c) * (1 + (.075 if (i + (i - 2) // k) % 2 else -.055) * (1 - .4 * q) + .10 * (z.random() - .5)) for i, p in enumerate(g.v)]; m.add(g)
@hat("beanie", "bobble")
def knitted(B, q, id):
    """A ribbed hat with a turned-up cuff that covers the tops of the ears; the bobble hat has a zigzag band and a pompom."""
    ln = edge(.705, .565, .42); n = 12 if FAR[0] else [32, 22][q]; T = round_(n); ear = lambda t: gauss(abs(tw(t)) - 1.62, .42); ro = rim_off(.012, .028); bob = id == "bobble"; high = .165; bk = lambda t: .5 - .5 * math.cos(t)
    slack = lambda t, s: lerp(.150 if bob else .160, ro(t) + .006, smooth(.02, .82, s)) + .012 * ear(t) * smooth(.7, 1, s) + (.014 + .016 * bk(t)) * gauss(s - .60, .17) + (.006 if bob else .030) * bk(t) * gauss(s - .28, .24) + (.009 * math.sin(t * 5 + 1.0) + .006 * math.sin(t * 9)) * gauss(s - .52, .20)
    m = Mesh(); cloth(m, B, T, ln, slack, [.10, .22, .34, .46, .57, .68, .80, 1.0] if not q else [.16, .36, .56, .76, 1.0] if not FAR[0] else [.24, .50, .64, .90], slot=lambda t, s: "cream" if bob and FAR[0] and .5 < s < .64 else "hat"); inner = m.copy()
    prof = [(.25, .002), (-.004, .000), (-.018, .012), (.05, .026), (.50, .032), (.90, .028), (.98, .006)] if not q else [(.2, .002), (-.014, .006), (.08, .030), (.92, .032), (.98, .008)] if not FAR[0] else [(-.014, .004), (.12, .042), (1.0, .020)]
    R = [m.ring([B.on_head(t, ln(t) + high * k, ro(t) + .016 * ear(t) + d + .004 * math.sin(3 * t + 1) * (k > .3)) for t in T], "head") for k, d in prof]
    for a, b in zip(R, R[1:]): m.bridge(a, b, slot="hat", reg="cuff", tone=.97)
    if bob and FAR[0]: pompom(m, B.at_ph(pi, .06, .245), .150, q)
    elif bob:
        z = [m.ring([B.at_ph(t, B.ph_of(t, ln(t)) * (s + (.020 if i % 2 else -.020)), slack(t, s) + .0110) for i, t in enumerate(T)], "head") for s in (.55, .615)]; m.bridge(z[1], z[0], slot="cream", reg="", tone=1.0); pompom(m, B.at_ph(pi, .06, .245), .142, q)
    return m, dict(inner=inner, line=ln, meta=dict(mats={"hat": ["rib", .94], "cream": ["fleece" if bob else "rib", .95]}))

# ---------- caps with a peak ----------
def seams(k, n, t0=0.0, w=.016):
    """Directions of k seams (each a narrow column) with n columns of cloth between them."""
    return sorted(tw(t0 + TAU * (i + x) / k) for i in range(k) for x in [-w * k / TAU, w * k / TAU] + [(j + 1) / (n + 1) for j in range(n)])
def visor(m, S, t1, long, wide, drop, bend, nu, nv, slot="hat", under=None, thick=.014, back=False, lift=.010, stitch=None):
    """A peak: from the seat line between -t1 and t1 outwards; long, wide: how far it reaches, drop: how much it falls, bend: how much it is rolled round the face."""
    k = -1 if back else 1; t0 = pi if back else 0; c = S.on(t0); n = 2 * nu + 1; U = np.linspace(-1, 1, n)
    def P(u, v, h):
        f = u * pi / 2 * .97; a = S.at(t0 + k * u * t1, 1, lift, -.004); o = c + S.X * wide * math.sin(f) * (1 - .10 * math.cos(f) ** 2) + S.F * k * (long - (long + abs(np.dot(a - c, S.F)) * .55) * (1 - math.cos(f) ** .62)) + S.U * (lift - (drop + bend * math.sin(f) ** 2) * (1 - abs(u) ** 5))
        p = a + (o - a) * v; return p + S.U * (h + .016 * math.sin(v * pi) * math.cos(f) + (.012 * (1 - v) if h < 0 else 0))
    V = np.linspace(0, 1, nv + 1); top = [m.ring([P(u, v, 0) for u in U], "head") for v in V]; e = m.ring([P(u, 1.012, -thick * .5) for u in U], "head"); bot = [m.ring([P(u, v, -thick) for u in U], "head") for v in ((1, .5, 0) if nv > 1 else (1, 0))]
    for i, (a, b) in enumerate(zip(top, top[1:])): m.bridge(b, a, closed=False, slot=slot, reg="flat", tone=(stitch or {}).get(i, 1.0))
    m.bridge(e, top[-1], closed=False, slot=slot, reg="flat", tone=.9); m.bridge(bot[0], e, closed=False, slot=under or slot, reg="flat", tone=.85)
    for a, b in zip(bot, bot[1:]): m.bridge(b, a, closed=False, slot=under or slot, reg="flat", tone=.8)
def sweatband(m, B, T, ln, ro, slot="hat", tone=.65, deep=.05):
    a, b = (m.ring([B.on_head(t, ln(t) + y, ro(t) + d) for t in T], "head") for y, d in ((.002, -.005), (deep, -.013))); m.bridge(a, b, slot=slot, reg="cuff", tone=tone)
@hat("cap", "capback")
def cap_(B, q, id):
    """A six-panel cotton cap with felled seams, a button, eyelets, a sweatband and a stitched, rolled peak. Backwards: with the gap and its strap on the forehead."""
    bk = id == "capback"; ln = edge(.735, .612, .46) if not bk else edge(.700, .618, .49); ro = rim_off(.013, .036); T = seams(6, 4, 0) if not q else round_(20); f = (lambda t: tw(t + pi)) if bk else tw; m = Mesh(); gap_ = TAU / 10
    off = lambda t, s: lerp(.052, ro(t), smooth(.72, 1.0, s)) + .036 * gauss(f(t), .95) * gauss(s - .60, .28) + .010 * gauss(s - .5, .3) - .010 * gauss(s, .16)
    line_ = lambda t, s: .80 if not q and min(abs(tw(t - TAU * i / 6)) for i in range(6)) < .012 else .84 if s > .965 else 1.0
    arch = (lambda t: min(1, (.64 + .24 * min(1, abs(tw(t)) / gap_) ** 2.2) / .88)) if bk else (lambda t: 1.0); hole = (lambda t, s: abs(tw(t)) < gap_ - .02 and s > .74) if bk else None; rw = [.10, .28, .46, .62, .76, .88, .955, 1.0] if not q else [.2, .45, .7, .88, 1.0]; ia = rw.index(.88); rows = [(lambda t, s=s: s * arch(t)) if i <= ia else s for i, s in enumerate(rw)]
    G = []; P0 = {t: B.ph_of(t, ln(t)) for t in T}; sv = lambda r, t: r(t) if callable(r) else r
    for r in rows: G.append(m.ring([B.at_ph(t, P0[t] * sv(r, t), off(t, sv(r, t))) for t in T], "head"))
    n = len(T); mid = lambda i: T[i] + tw(T[(i + 1) % n] - T[i]) / 2
    for k, (a, b) in enumerate(zip(G, G[1:])):
        for i in range(n):
            if not (bk and k == ia and abs(tw(mid(i))) < gap_ - .02): m.face((b[i], b[(i + 1) % n], a[(i + 1) % n], a[i]), slot="hat", tone=line_(mid(i), (rw[k] + rw[k + 1]) / 2))
    c = m.vert(B.at_ph(0, .001, off(0, 0)), "head"); [m.face((G[0][i], G[0][(i + 1) % n], c), slot="hat", tone=line_(mid(i), 0)) for i in range(n)]
    inner = Mesh(); cloth(inner, B, round_(24), ln, lambda t, s: off(t, s) - .004, [.2, .45, .7, .9, 1.0]); sweatband(m, B, T if q else round_(20), ln, ro); ball(B.at_ph(0, .001, off(0, 0)) + V3(0, .004, 0), (.024, .013, .024), [8, 6][q], 4, m=m, w="head", slot="hat", reg="flat")
    S = Seat(B, ln, ro); visor(m, S, 1.04, .245, .292, .070, .060, [6, 4][q], [3, 1][q], back=bk, stitch={1: .93})
    if not q:
        for i in range(6): t = tw(TAU * (i + .5) / 6); p = B.at_ph(t, B.ph_of(t, ln(t)) * .52, off(t, .52)); disc(m, p + outward(B, p) * .0008, outward(B, p), V3(0, 1, 0), .010, "hat", 6, 0); m.a[-1] = ("hat", .45, "flat")      # eyelets in the colour of the cloth
        if not bk: p, nn = on_mesh(m, V3(0, 5.915, 1.2), V3(0, 5.90, 0)); disc(m, p, nn, V3(0, 1, 0), .056, "cream", 14, .007); star(m, p + nn * .007, nn, V3(0, 1, 0), .044, "gold", 8, .55, .012)      # a little embroidered sun
    if bk:      # the strap with its slider
        k = [9, 5][q]; P = [B.on_head(t, ln(t) + .030, ro(t) + .006) for t in np.linspace(-gap_ - .04, gap_ + .04, k)]; N = [unit((p - B.SC) * V3(1, .3, 1)) for p in P]; R = [m.ring([p - V3(0, .024, 0), p - V3(0, .024, 0) + n * .007, p + V3(0, .024, 0) + n * .007, p + V3(0, .024, 0)], "head") for p, n in zip(P, N)]; [m.bridge(a, b, slot="hat", reg="cuff", tone=.88) for a, b in zip(R, R[1:])]
        if not q: box(P[6] + N[6] * .008, (.030, .058, .012), .004, m=m, w="head", slot="metal", reg="flat", seg=1)
    return m, dict(inner=inner, line=ln, meta=dict(mats={"hat": ["twill", .88], "cream": ["cotton", .9]}))
@hat("flatcap")
def flatcap(B, q, id):
    """A soft wool cap of eight panels that falls forward over a short stiff peak."""
    ln = edge(.735, .625, .47); ro = rim_off(.013, .034); T = seams(8, 2, pi / 8) if not q else round_(20); m = Mesh(); fr = lambda t: gauss(tw(t), .95); bk = lambda t: gauss(tw(t - pi), 1.0)
    off = lambda t, s: lerp(.046, .072, smooth(.1, .6, s)) * (1 - smooth(.90, 1, s)) + ro(t) * smooth(.90, 1, s) + .062 * fr(t) * gauss(s - .86, .22) * (1 - .6 * smooth(.94, 1, s)) + .020 * bk(t) * gauss(s - .6, .25) + .006 * math.sin(4 * t + 2) * gauss(s - .7, .25)
    cloth(m, B, T, ln, off, [.10, .30, .48, .64, .78, .90, .96, 1.0] if not q else [.2, .48, .75, .93, 1.0], tone=lambda t, s: .82 if not q and min(abs(tw(t - TAU * (i + .5) / 8)) for i in range(8)) < .012 else .85 if s > .97 else 1.0); inner = m.copy(); sweatband(m, B, T if q else round_(20), ln, ro)
    ball(B.at_ph(0, .001, off(0, 0)) + V3(0, .004, 0), (.026, .014, .026), [8, 6][q], 4, m=m, w="head", slot="hat", reg="flat"); visor(m, Seat(B, ln, ro), .98, .185, .270, .060, .052, [6, 4][q], [2, 1][q], thick=.016)
    return m, dict(inner=inner, line=ln, meta=dict(mats={"hat": ["wool", .95]}))
@hat("postcap", "captain")
def peaked(B, q, id):
    """A peaked cap: upright band, a crown that spreads out over it and stands high in front, piping, a cord between two buttons, a polished peak."""
    post = id == "postcap"; ln = edge(.735, .630, .53); ro = rim_off(.013, .034); S = Seat(B, ln, ro); T = round_([12, 8][FAR[0] - 1] if FAR[0] else [32, 20][q]); m = Mesh(); fr = lambda t: .5 + .5 * math.cos(t); k = 0 if post else 1
    top = lambda t: .205 + (.075 + .045 * k) * fr(t) ** 1.5; R1 = lambda t: 1.17 + .05 * fr(t) + .02 * k
    prof = [(1.0, .0, .004), (1.0, .088, .008), (1.0, .096, .002), lambda t: (lerp(1, R1(t), .55), lerp(.096, top(t), .45)), lambda t: (R1(t), top(t) - .014), lambda t: (R1(t) + .012, top(t)), lambda t: (R1(t) - .03, top(t) + .010), lambda t: (.72, .06 + .84 * top(t) + .07), (.34, .352)]
    turn(m, S, T, prof if not q else [prof[i] for i in (0, 1, 3, 5, 7)], slot=(["dark"] * 2 + ["hat"] * 2 + ["hat2" if post else "gold"] + ["hat"] * 4) if not q else ["dark", "hat", "hat", "hat"], reg=["cuff"] * 2 + ["side"] * 2 + ["top"] * 5 if not q else ["cuff", "side", "side", "top"], tone=1.0, close=(.360,)); B.lift(m, .026, ("head",)); inner = m.copy(); FAR[0] or sweatband(m, B, round_(20), ln, ro, "dark")
    visor(m, S, 1.02, .175, .285, .105, .070, [6, 4][q], [2, 1][q], slot="black", thick=.012)
    ends = [-1.0, 1.0]; C = [S.at(t, 1.0, .020, .014 + .004 * math.cos(t)) for t in np.linspace(*ends, [13, 7][q])]; FAR[0] > 1 or tube(C, .0085, [5, 3][q], flat=1.2, m=m, w="head", slot="gold" if not post else "black", reg="flat")
    for t in () if FAR[0] else ends: p = S.at(t, 1.0, .020, .012); disc(m, p, outward(B, p) * V3(1, 0, 1) / np.linalg.norm(outward(B, p) * V3(1, 0, 1)), V3(0, 1, 0), .019, "gold", [10, 6][q], .012)
    a = np.array(S.o + S.U * (.155 if not post else .15) + S.F * 1.2); p, nn = on_mesh(m, a, a - S.F); nn = unit(nn + S.F)
    if post:      # an envelope
        x, y = V3(1, 0, 0), unit(np.cross(nn, V3(1, 0, 0))); w_, h_ = .062, .040; q4 = lambda z, s=1.0: m.ring([p + x * w_ * a_ * s + y * h_ * b_ * s + nn * z for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "head"); r0, r1 = q4(-.01), q4(.012); m.bridge(r1, r0, slot="white", reg="flat", tone=.8); f = m.ring([m.v[i] for i in r1], "head"); m.face(f, slot="white", reg="flat")
        if not q: z = .0145; fl = m.ring([p - x * w_ * .97 + y * h_ * .97 + nn * z, p + x * w_ * .97 + y * h_ * .97 + nn * z, p - y * h_ * .10 + nn * (z + .004)], "head"); m.face(fl, slot="white", reg="flat", tone=.86); disc(m, p - y * h_ * .02 + nn * (z + .003), nn, V3(0, 1, 0), .013, "red", 8, .003)
    else: disc(m, p - nn * .004, nn, V3(0, 1, 0), .050, "gold", [14, 8][q], .012); (star(m, p + nn * .008, nn, V3(0, 1, 0), .040, "white", 6, .5, .010) if not q else None)
    return m, dict(inner=inner, line=ln, meta=dict(mats={"hat": ["twill", .86], "dark": ["twill", .8], "black": ["plain", .16]}))

# ---------- felt, straw and cotton hats: a crown, a ribbon, a brim ----------
def brimmed(m, S, T, wide, high, thick, slot="hat", rows=(0, .5, 1), under=.8, reg="brim", edge_slot=None, keep=lambda x: 1 - .6 * x, tone=None, curved=False):
    """A brim: wide(t) outwards, high(t, x) over the seat line at x = 0 … 1 of its width."""
    up_ = [lambda t, x=x: (1, high(t, x) + .014 * (x == 0), wide(t) * x, keep(x)) for x in rows]; lo = rows[::-1] if curved else (1, 0) if len(rows) < 3 else (1, .5, 0); dn_ = [lambda t, x=x: (1, high(t, x) - thick, wide(t) * x, keep(x)) for x in lo]; e = lambda t: (1, high(t, 1) - thick / 2, wide(t) + thick * .5, keep(1)); k = len(rows) - 1
    return turn(m, S, T, up_ + [e] + dn_, slot=[slot] * k + [edge_slot or slot] * 2 + [slot] * (len(lo) - 1), reg=reg, tone=(tone or [1.0] * k) + [.92, .85] + [under] * (len(lo) - 1))
def on_crown(S, tr, t, h, d=0.0):
    """Point on the outside of a crown (tr = its .bvh()) in direction t, h over the seat line, and its outward direction."""
    best = None
    for e in (1e-3, 4e-3, -3e-3):
        kp = 1 - smooth(0, .3, h); o, c = S.at(t + e, 2.6, h, 0, kp), S.at(t + e, 0, h, 0, kp); n = unit(o - c); x = tr.ray_cast(Vector(o), Vector(-n))
        if x[0] is not None and np.dot(np.array(x[0]) - c, n) > 0 and (best is None or np.dot(np.array(x[0]) - c, n) > np.dot(best[0] - c, n)): best = (np.array(x[0]), n)
    p, n = best or (S.at(t, 1, h), unit(S.on(t) - S.o)); return p + n * d, n
def ribbon_round(m, S, T, on, h0, h1, d=.009, slot="hat2", tone=1.0):
    """A band round the foot of a crown: it lies on the crown `on` itself, so that nothing shows through."""
    tr = on.bvh(); d = d + .013 * bool(FAR[0]); R = [[on_crown(S, tr, t, h, d)[0] for t in T] for h in (h0, h1)]; a, b, c = m.ring(R[0], "head"), m.ring(R[1], "head"), m.ring([p + unit(S.o - p) * .016 + S.U * .002 for p in R[1]], "head"); m.bridge(a, b, slot=slot, reg="cuff", tone=tone); m.bridge(b, c, slot=slot, reg="cuff", tone=tone * .8)
def bow_flat(m, S, t, h, q, on, w=.036, slot="hat2", big=1.0):
    """The flat bow of a hat ribbon."""
    c, nn = on_crown(S, on.bvh(), t, h, .011 + .014 * bool(FAR[0])); x = np.cross(S.U, nn)
    w *= big
    for a, b, w_ in ((-.055 * big, .075 * big, w),) + (((-.012 * big, .016 * big, w * 1.25),) if not q else ()):
        thin = w_ == w; P = [c + x * lerp(a, b, i / 3) - nn * .010 * (lerp(a, b, i / 3) / .07) ** 2 + nn * (0 if thin else .004) for i in range(4)]; k = lambda i: 1 + .25 * abs(i - 1.5) * thin; R = [m.ring([p - S.U * w_ * k(i), p - S.U * w_ * .95 * k(i) + nn * .010, p + S.U * w_ * .95 * k(i) + nn * .010, p + S.U * w_ * k(i)], "head") for i, p in enumerate(P)]; [m.bridge(u, v, closed=False, slot=slot, reg="cuff", tone=1.06) for u, v in zip(R, R[1:])]; m.face(R[0], slot=slot, reg="cuff"); m.face(R[-1], slot=slot, reg="cuff")
def crown(m, S, T, prof, flat_from, close, B, least=.030):
    """The body of a hat: side below row flat_from, laid out flat above it; nowhere closer than `least` to the skull."""
    k = len(prof) - 1; turn(m, S, T, prof, reg=["side"] * flat_from + ["top"] * (k - flat_from), close=(close,)); B.lift(m, least, ("head",)); return m.copy()
def far_rim(m, S, T, wide, high, keep=lambda x: 1 - .6 * x, mid=True, g=1.0):
    """A brim of few triangles: above and below one or two strips that meet at the edge."""
    b = lambda x, h: (lambda t: (g, high(t, x) + h, wide(t) * x, keep(x))); X = [.5] if mid and FAR[0] == 1 else []; k = 1 + len(X)
    turn(m, S, T, [b(0, .012)] + [b(x, 0) for x in X] + [b(1, 0)] + [b(x, -.014) for x in X] + [b(0, -.012)], slot="hat", reg="brim", tone=[1.0] * k + [.8] * k)
def far_hat(B, S, prof, close, wide, high, band="hat", keep=lambda x: 1 - .6 * x, mid=True, n=(10, 8), least=.030):
    """A hat with a brim from afar: so few and so even rings that nothing has to be reduced; the ribbon is the lowest strip of the crown itself. prof: the rows for level 2 and level 3. -> mesh, crown"""
    N = n[FAR[0] - 1]; T = round_(N); m = Mesh(); g = 1 + .6 * (1 / math.cos(pi / N) - 1); rows = [(lambda t, p=p: (p(t)[0] * g, *p(t)[1:])) for p in prof[FAR[0] - 1]]; k = len(rows) - 1
    turn(m, S, T, rows, slot=[band] + ["hat"] * (k - 1), reg=["cuff" if band != "hat" else "side"] + ["side"] * (k - 2) + ["top"], close=(close,)); B.lift(m, least, ("head",)); inner = m.copy(); far_rim(m, S, T, wide, high, keep, mid, g); return m, inner
@hat("fedora")
def felt(B, q, id):
    """A felt hat: crown with a crease from front to back and two dents at the front, ribbon with a flat bow, brim turned up at the back and down in front."""
    ln = edge(.718, .642, .575); ro = rim_off(.014, .034); S = Seat(B, ln, ro); T = round_([30, 20][q]); m = Mesh()
    dent = lambda t, h: -.150 * gauss(abs(tw(t)) - .62, .26) * smooth(.12, .30, h) * smooth(.44, .30, h)
    side = lambda r, h, k=0: (lambda t: (r + dent(t, h), h * (1 + .07 * math.cos(t)) - .055 * k * gauss(math.sin(t) * r, .20) * (.62 + .38 * math.cos(t)), 0, 1 - smooth(0, .3, h)))
    prof = [side(1, 0), side(.997, .12), side(.975, .20), side(.935, .27), side(.88, .325), side(.80, .362, .6), side(.64, .378, 1.2), side(.34, .373, 1.75)] if not q else [side(1, 0), side(.995, .12), side(.94, .26), side(.82, .355, .6), side(.45, .375, 1.6)]
    wide, high = lambda t: .185 + .012 * math.cos(2 * t), lambda t, x: x ** 1.4 * (.030 + .040 * abs(math.sin(t)) ** 2 - .085 * gauss(tw(t), .95) + .050 * gauss(tw(t - pi), .9)); look_ = dict(line=ln, press=dict(cap=.012), meta=dict(mats={"hat": ["suede", .94], "hat2": ["twill", .62], "dark": ["leather", .6]}))
    if FAR[0]: m, inner = far_hat(B, S, ([side(1, 0), side(1, .100), side(.94, .26), side(.80, .358, .6), side(.42, .372, 1.6)], [side(1, 0), side(1, .100), side(.92, .28), side(.55, .372, 1.0)]), .275, wide, high, "hat2"); return m, dict(inner=inner, **look_)
    inner = crown(m, S, T, prof, 4 if not q else 2, .262, B); turn(m, S, T[::2] if q else T, [(1, 0, 0), (1, .06, -.010)], slot="dark", reg="cuff", tone=.8); ribbon_round(m, S, T, inner, .008, .098)
    brimmed(m, S, T, wide, high, .011, rows=(0, .5, 1) if not q else (0, 1), edge_slot="hat2"); bow_flat(m, S, 1.50, .050, q, inner)
    return m, dict(inner=inner, **look_)
@hat("cowboy")
def cowboy(B, q, id):
    """A western hat: tall crown with a crease on top and a long dent on each side, brim rolled up at the sides, leather band with a buckle."""
    ln = edge(.722, .642, .575); ro = rim_off(.014, .034); S = Seat(B, ln, ro); T = round_([30, 20][q]); m = Mesh()
    dent = lambda t, h: -.150 * gauss(abs(tw(t)) - 1.02, .42) * smooth(.16, .34, h) * smooth(.52, .36, h)
    side = lambda r, h, k=0: (lambda t: (r + dent(t, h), h * (1 + .10 * math.cos(t) + .04 * math.cos(2 * t)) - .066 * k * gauss(math.sin(t) * r, .22), 0, 1 - smooth(0, .3, h)))
    prof = [side(1, 0), side(.99, .12), side(.965, .21), side(.925, .30), side(.875, .375), side(.79, .425, .5), side(.62, .445, 1.1), side(.34, .440, 1.5)] if not q else [side(1, 0), side(.99, .12), side(.94, .27), side(.83, .405, .45), side(.45, .44, 1.4)]
    wide, high = lambda t: .285 + .03 * math.cos(t) ** 2, lambda t, x: .200 * x ** 2.0 * abs(math.sin(t)) ** 2.4 - x * (.055 * gauss(tw(t), .75) - .075 * gauss(tw(t - pi), .8)); look_ = dict(line=ln, press=dict(cap=.012), meta=dict(mats={"hat": ["suede", .92], "dark": ["leather", .6]}))
    if FAR[0]: m, inner = far_hat(B, S, ([side(1, 0), side(1, .080), side(.94, .27), side(.83, .405, .45), side(.42, .44, 1.4)], [side(1, 0), side(1, .080), side(.92, .30), side(.62, .435, .9)]), .375, wide, high, "leather"); return m, dict(inner=inner, **look_)
    inner = crown(m, S, T, prof, 4 if not q else 2, .375, B); ribbon_round(m, S, T, inner, .008, .078, slot="leather"); turn(m, S, T[::2] if q else T, [(1, 0, 0), (1, .06, -.010)], slot="dark", reg="cuff", tone=.8)
    brimmed(m, S, T, wide, high, .013, rows=(0, .33, .68, 1) if not q else (0, .5, 1), edge_slot="hat2", curved=True)
    c, nn = on_crown(S, inner.bvh(), .85, .044, .010); x = np.cross(S.U, nn)
    if not q: tube([c + (x * a + S.U * b) * .034 + nn * .004 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))], .0055, 4, m=m, w="head", slot="metal", reg="flat", caps=(False, False), up=nn); tube([c + x * -.030 + nn * .005, c + x * .036 + nn * .008], .004, 4, m=m, w="head", slot="metal", reg="flat", up=nn)
    return m, dict(inner=inner, **look_)
@hat("sunhat")
def sunhat(B, q, id):
    """A plaited straw hat with a round crown and a wide, gently waved brim, a ribbon with a bow whose ends hang over the brim at the back."""
    ln = edge(.725, .642, .565); ro = rim_off(.014, .036); S = Seat(B, ln, ro); T = round_([32, 20][q]); m = Mesh(); side = lambda r, h: (lambda t: (r, h, 0, 1 - smooth(0, .3, h)))
    prof = [side(1, 0), side(1.0, .12), side(.985, .22), side(.93, .295), side(.80, .345), side(.55, .378), side(.26, .392)] if not q else [side(1, 0), side(.99, .17), side(.86, .325), side(.45, .385)]
    wave = lambda t, x: -.075 * x ** 1.3 + x ** 2 * (.030 * math.sin(2 * t + .6) + .016 * math.sin(5 * t)) + .085 * x * gauss(tw(t - pi), .9)
    if FAR[0]:
        m, inner = far_hat(B, S, ([side(1, 0), side(1, .084), side(.93, .28), side(.72, .362), side(.35, .39)], [side(1, 0), side(1, .084), side(.90, .30), side(.50, .388)]), .398, lambda t: .37 + .02 * math.cos(t), wave, "leather", keep=lambda x: 1 - .8 * x)
        for a in (-.34, .29) if FAR[0] == 1 else (): m.face(m.ring([S.at(pi + a * k + e, 1, h, d, 1 - .4 * k) for k, e, h, d in ((.2, -.06, .060, .036), (.2, .06, .060, .036), (1, .06, wave(pi + a, .75) + .030, .30), (1, -.06, wave(pi + a, .75) + .030, .30))], "head"), slot="leather", reg="cuff")
        return m, dict(inner=inner, line=ln, meta=dict(mats={"hat": ["straw", .84], "leather": ["cotton", .7]}))
    inner = crown(m, S, T, prof, 3 if not q else 2, .396, B); brimmed(m, S, T, lambda t: .37 + .02 * math.cos(t), wave, .010, rows=(0, .33, .66, 1) if not q else (0, .5, 1), keep=lambda x: 1 - .8 * x)
    ribbon_round(m, S, T, inner, .008, .082, slot="leather")
    for a, h1, w_ in ((-.34, -.02, .046), (.29, -.045, .046)): P = [S.at(pi + a * k, 1, lerp(.046, .006, smooth(0, .3, k)) + (wave(pi + a * k, .85 * k ** 1.2) + .014) * smooth(.15, .4, k), .016 + .30 * k ** 1.2, 1 - .4 * k) for k in np.linspace(0, 1, [6, 4][q])]; leaf(m, P, lambda t, w_=w_: w_ * (.55 + .45 * smooth(0, .5, t)), lambda t: .004, 4, slot="leather", up=S.U)
    bow_flat(m, S, pi, .046, q, inner, slot="leather", big=1.45)
    return m, dict(inner=inner, line=ln, meta=dict(mats={"hat": ["straw", .84], "leather": ["cotton", .7]}))
@hat("bucket")
def bucket(B, q, id):
    """A cotton hat with a sewn-in lid, eyelets at the sides and a sloping brim stitched in rows."""
    ln = edge(.708, .628, .550); ro = rim_off(.013, .034); S = Seat(B, ln, ro); T = round_([32, 20][q]); m = Mesh(); wr = lambda t, h: .010 * math.sin(3 * t + 9 * h) * smooth(0, .15, h) * smooth(.36, .2, h); side = lambda r, h, d=0: (lambda t: (r + wr(t, h), h, d, 1 - smooth(0, .3, h)))
    prof = [side(1.0, 0), side(.995, .10), side(.965, .20), side(.925, .298), side(.925, .306, .006), side(.90, .318, .004), side(.60, .350), side(.28, .364)] if not q else [side(1, 0), side(.97, .17), side(.915, .310), side(.5, .355)]
    if FAR[0]: m, inner = far_hat(B, S, ([side(1, 0), side(.985, .12), side(.94, .27), side(.90, .318), side(.50, .352)], [side(1, 0), side(.95, .20), side(.89, .318)]), .362, lambda t: .165, lambda t, x: -.100 * x + .012 * x * math.sin(3 * t + 1), keep=lambda x: 1 - .3 * x, mid=False, n=(12, 9), least=.028); return m, dict(inner=inner, line=ln, press=dict(gap=.018, cap=.040), meta=dict(mats={"hat": ["twill", .9]}))
    k = len(prof) - 1; turn(m, S, T, prof, reg=["side"] * (4 if not q else 2) + ["top"] * 5, tone=[1, 1, 1, .8, .9] + [1] * 5 if not q else 1.0, close=(.368,)); B.lift(m, .028, ("head",)); inner = m.copy(); sweatband(m, B, round_(20), ln, ro)
    brimmed(m, S, T, lambda t: .165, lambda t, x: -.100 * x + .012 * x * math.sin(3 * t + 1), .012, rows=(0, .28, .52, .76, 1) if not q else (0, 1), keep=lambda x: 1 - .3 * x, tone=[1, .93, 1, .93] if not q else None)
    if not q:
        for t in (1.35, 1.75, -1.35, -1.75): p, nn = on_mesh(inner, S.at(t, 2.2, .115), S.at(t, 0, .115)); disc(m, p + nn * .001, nn, V3(0, 1, 0), .017, "metal", 8, .004); disc(m, p + nn * .006, nn, V3(0, 1, 0), .009, "dark", 6, 0)
    return m, dict(inner=inner, line=ln, press=dict(gap=.018, cap=.040), meta=dict(mats={"hat": ["twill", .9]}))
@hat("beret")
def beret(B, q, id):
    """A felted wool beret: narrow band, soft wide disc that lies on the skull and falls to one side, a little stalk."""
    ln = edge(.742, .640, .50); ro = rim_off(.013, .034); S = Seat(B, ln, ro); T = round_([34, 20][q]); m = Mesh(); a0 = -1.75; low = lambda t: .5 + .5 * math.cos(t - a0); fold = lambda t: math.sin(9 * t + 1) * .5 + math.sin(14 * t) * .5
    row = lambda r, h, f=0, k=1.0: (lambda t: (1 + (r - 1) * (1 + .62 * k * (low(t) - .42)) * (1 - .50 * gauss(tw(t), .9)) + .016 * f * fold(t), h - .105 * k * low(t) * smooth(.8, 1.25, r) + .02 * k * (1 - low(t)), 0, 1 - .6 * smooth(0, .2, h)))
    prof = [(1, 0, 0), (1, .030, .004), row(1.05, .044, 1, .4), row(1.24, .078, 1), row(1.34, .130, .5), row(1.27, .190), row(1.02, .265, 0, .7), row(.62, .335, 0, .3), row(.26, .372, 0, 0)] if not q else [(1, 0, 0), (1, .030, .004), row(1.26, .085, .8), row(1.29, .180), row(.85, .30, 0, .5), row(.4, .365, 0, 0)]
    turn(m, S, T, prof, reg=["cuff"] + ["top"] * 9, tone=[.8] + [1] * 9, close=(.374,)); B.lift(m, .024, ("head",)); inner = m.copy(); sweatband(m, B, round_(20), ln, ro, "dark"); c = S.at(0, 0, .37); c = c if B.where(c)[2] > .02 else c + S.U * .03; tube([c, c + S.U * .030 + S.X * .004, c + S.U * .052 + S.X * .012], lambda t: .010 - .003 * t, [6, 4][q], m=m, w="head", slot="hat", reg="flat")
    return m, dict(inner=inner, line=ln, meta=dict(mats={"hat": ["wool", .95]}))
@hat("kufi")
def kufi(B, q, id):
    """A round brimless cap, straight sides and a flat lid, quilted, with two embroidered rows."""
    ln = edge(.762, .672, .57); ro = rim_off(.014, .030); S = Seat(B, ln, ro); T = round_([32, 20][q]); m = Mesh(); z = lambda h, s, r=1.0: (lambda t: (r, h + (.020 if round(t / TAU * len(T)) % 2 else -.020) * s, .002))
    prof = [(1, 0, 0), (1, .030, .002), z(.075, 1), z(.105, 1), (1, .150, .003), z(.175, .35), z(.192, .35), (.985, .250, .003), (.955, .286), (.90, .302), (.55, .335), (.25, .345)] if not q else [(1, 0, 0), z(.075, 1), z(.105, 1), (.985, .25), (.93, .298), (.5, .338)]
    turn(m, S, T, prof, slot=["hat", "hat", "gold", "hat", "hat", "gold"] + ["hat"] * 6 if not q else ["hat", "gold"] + ["hat"] * 5, reg=["side"] * 8 + ["top"] * 5 if not q else ["side"] * 4 + ["top"] * 3, tone=[.86] + [1] * 7 + [.9] + [1] * 3 if not q else 1.0, close=(.348,)); B.lift(m, .022, ("head",)); inner = m.copy(); sweatband(m, B, round_(20), ln, ro)
    return m, dict(inner=inner, line=ln, press=dict(cap=.012), meta=dict(mats={"hat": ["canvas", .9], "gold": ["twill", .55, .15]}))

# ---------- kitchen ----------
@hat("toque", "baker")
def kitchen(B, q, id):
    """A cook's hat: starched band, tall pleated top that sinks to one side; the baker's cap is the low one."""
    tall = id == "toque"; ln = edge(.735, .625, .53); ro = rim_off(.013, .034); S = Seat(B, ln, ro); n = [39, 27][q]; T = round_(n); m = Mesh(); pl = lambda t: -1.0 if round(t / TAU * n) % 3 == 0 else .4
    def row(r, h, p=0.0, lean=0.0, k=0.0): return lambda t: (r + p * pl(t) + k * (.6 * math.sin(3 * t + .8) + .4 * math.sin(5 * t)), h * (1 + k * math.sin(2 * t + 2.2)) - lean * (.5 + .5 * math.cos(t - 2.3)) + (.110 * smooth(.20, .62, h) * (.5 - .5 * math.cos(t)) if tall else 0), 0, 1 - smooth(0, .25, h))
    if tall: prof = [(1, 0, .002), (1.012, .165, .010), (1.012, .172, .002), row(1.03, .192, .030), row(1.20, .262, .048, 0, .02), row(1.345, .365, .050, .01, .05), row(1.385, .470, .046, .02, .06), row(1.30, .575, .040, .03, .055), row(1.06, .660, .030, .04, .04), row(.68, .712, .018, .04, .02), row(.30, .728, .006, .03)] if not q else [(1, 0, .002), (1.012, .165, .010), (1.012, .172, .002), row(1.22, .270, .045, 0, .03), row(1.39, .455, .045, .02, .06), row(1.24, .615, .036, .04, .05), row(.66, .716, .018, .04, .02)]
    else: prof = [(1, 0, .002), (1.006, .088, .008), (1.006, .094, .0), row(1.04, .108, .026), row(1.17, .160, .042), row(1.21, .215, .036), row(1.10, .268, .028), row(.76, .318, .018), row(.34, .350, .006)] if not q else [(1, 0, .002), (1.006, .088, .008), (1.006, .094, .0), row(1.17, .160, .040), row(1.20, .225, .036), row(.98, .295, .026), row(.42, .345, .008)]
    turn(m, S, T, prof, reg=["cuff"] * 2 + ["side"] * (5 if tall else 3) + ["top"] * 6 if not q else ["cuff"] * 2 + ["side"] * (3 if tall else 2) + ["top"] * 4, tone=[1, .7, .86] + [1] * 9 if not q else [1, .72] + [1] * 6, close=(.722 if tall else .356,)); B.lift(m, .026, ("head",)); inner = m.copy()
    if not FAR[0]:      # the pleats lie over each other: one side of each is in shade
        for i, f in enumerate(m.f):
            c = np.mean([m.v[j] for j in f], axis=0) - S.o; u = (math.atan2(np.dot(c, S.X), np.dot(c, S.F)) / TAU * n) % 3; h = float(np.dot(c, S.U))
            if m.a[i][2] in ("side", "top") and h > (.19 if tall else .10): m.a[i] = (m.a[i][0], m.a[i][1] * (.86 if u > 2 else .95 if u < 1 else 1.0), m.a[i][2])
    sweatband(m, B, round_(20), ln, ro)
    return m, dict(inner=inner, line=ln, press=dict(cap=.030, gap=.014), meta=dict(mats={"hat": ["cotton", .86]}))

# ---------- helmets ----------
@hat("hardhat")
def hardhat(B, q, id):
    """A builder's helmet: smooth shell with raised ribs and a rain gutter, short peak, headband with a wheel at the back."""
    ln = edge(.775, .668, .57); so = lambda t, s: lerp(.122, .060, smooth(.02, .96, s)); T = round_([30, 20][q]); m = Mesh(); off = lambda t, s: so(t, s) + .016 * gauss(s - .62, .22)
    cloth(m, B, T, ln, off, [.12, .26, .40, .53, .65, .77, .88, 1.0] if not q else [.22, .45, .72, 1.0]); inner = m.copy(); S = Seat(B, ln, lambda t: so(t, 1)); lip = lambda t: .034 + .110 * smooth(1.05, .15, abs(tw(t))); dr = lambda t: -.006 - .034 * smooth(1.0, .1, abs(tw(t)))
    turn(m, S, T, [(1, 0, 0), lambda t: (1, dr(t) * .4, lip(t) * .5), lambda t: (1, dr(t), lip(t)), lambda t: (1, dr(t) - .010, lip(t) - .002), lambda t: (1, dr(t) * .4 - .012, lip(t) * .4), (1, -.004, -.012)] if not q else [(1, 0, 0), lambda t: (1, dr(t), lip(t)), lambda t: (1, dr(t) - .010, lip(t) - .002), (1, -.004, -.012)], reg="flat", tone=[1, 1, .9, .8, .75] if not q else [1, .9, .78])
    def rib(x0, w, h, n, e, sec):      # a raised rib from front to back, x0 beside the middle; it ends at e of the way down
        def on(x, b): v = V3(x, math.sin(b) * .5, math.cos(b) * .5); v = v / np.linalg.norm(v); t, ph = math.atan2(v[0], v[2]), math.acos(max(-1, min(1, v[1]))); return t, ph, ph / B.ph_of(t, ln(t))
        A = [b for b in np.linspace(.02, pi - .02, 160) if on(x0, b)[2] < e]; R = []
        for k in np.linspace(0, 1, n):
            r = []
            for u, z in sec: t, ph, f = on(x0 + u * w, lerp(A[0], A[-1], k)); r.append(B.at_ph(t, ph, off(t, f) + lerp(-.006 if not q else -.030, h * (1 + .5 * q), min(1, 7 * k, 7 * (1 - k)) * z)))
            R.append(m.ring(r, "head"))
        for a, b in zip(R, R[1:]): m.bridge(a, b, closed=False, slot="hat", reg="flat")
    wide = ((-1, 0), (-.72, 1), (.72, 1), (1, 0)) if not q else ((-1, 0), (-.6, 1), (.6, 1), (1, 0)); slim_ = ((-1, 0), (-.5, 1), (.5, 1), (1, 0)) if not q else ((-1, 0), (0, 1), (1, 0)); rib(0, .088, .026, [13, 9][q], .90, wide)
    for x0 in (.200, -.200) if not FAR[0] else (): rib(x0, .034, .018, [9, 7][q], .84, slim_)
    hb = edge(.735, .628, .50); R = [m.ring([B.on_head(t, hb(t) + y, d) for t in round_(20)], "head") for y, d in ((.055, .036), (0, .038), (-.004, .028), (.03, .012))]; [m.bridge(a, b, slot="dark", reg="cuff") for a, b in zip(R, R[1:] if not q else R[1:2])]
    if not q: p = B.on_head(pi, hb(pi) + .020, .040); disc(m, p, unit((p - B.SC) * V3(1, 0, 1)), V3(0, 1, 0), .036, "dark", 10, .022)
    return m, dict(inner=inner, line=ln, meta=dict(mats={"hat": ["plain", .30], "dark": ["plain", .55]}))
@hat("helmet")
def helmet(B, q, id):
    """A bicycle helmet: ribs that run from front to back, deep openings between them, a coloured edge, straps that join under the ear and a buckle beside the chin."""
    ln = edge(.770, .668, .57); m = Mesh(); F_, U_, X_ = V3(0, 0, 1), V3(0, 1, 0), V3(1, 0, 0); d_ = lambda al, be: F_ * math.cos(be) + (U_ * math.cos(al) + X_ * math.sin(al)) * math.sin(be)
    def where(al, be): v = d_(al, be); return math.atan2(v[0], v[2]), math.acos(max(-1, min(1, v[1])))
    def high(al, be): t, ph = where(al, be); return (B.SC[1] + math.cos(ph) * B.radius(t, ph) - CHIN) / .81 - ln(t)
    def end(al, front):
        a, b = (.02, pi / 2) if front else (pi - .02, pi / 2)
        for _ in range(18): c = (a + b) / 2; a, b = (c, b) if high(al, c) < 0 else (a, c)
        return b
    am = 0.0
    for a in np.arange(.3, 1.57, .01): am = a if high(a, pi / 2) > .012 else am
    nr = [5, 3][q]; edges = []; K = 2 * nr + 1      # nr openings, nr + 1 ribs
    for i in range(K + 1): edges.append(lerp(-am, am, (i + (.18 if i % 2 else -.18) * (0 < i < K)) / K))
    nb = [11, 6][q]; col = lambda al: [(lambda u: lerp(end(al, True), end(al, False), u))(j / nb) for j in range(nb + 1)]; tail = lambda be: .030 * smooth(2.0, 2.7, be)
    def pt(al, be, d): t, ph = where(al, be); return B.at_ph(t, ph, d + tail(be) * (1 if d > .03 else 0))
    C = [col(al) for al in edges]; rib_ = lambda al, be, j: .074 + .010 * math.cos(al) - .034 * (1 - math.sin(pi * j / nb) ** .5); out = [m.ring([pt(al, be, rib_(al, be, j)) for j, be in enumerate(c)], "head") for al, c in zip(edges, C)]
    for i in range(K):
        a, b = out[i], out[i + 1]
        if i % 2 == 0: 
            mid = m.ring([pt((edges[i] + edges[i + 1]) / 2, (C[i][j] + C[i + 1][j]) / 2, rib_(edges[i], C[i][j], j) + .008) for j in range(nb + 1)], "head"); m.bridge(a, mid, closed=False, slot="hat", reg="flat"); m.bridge(mid, b, closed=False, slot="hat", reg="flat"); continue
        al = lambda k: lerp(edges[i], edges[i + 1], k); vent = [1 if 1 <= j <= nb - 2 and (q or j not in (nb // 2,)) else 0 for j in range(nb)]
        for j in range(nb):
            if not vent[j]: m.face((a[j], a[j + 1], b[j + 1], b[j]), slot="hat", reg="flat"); continue
            q4 = m.ring([m.v[a[j]], m.v[a[j + 1]], m.v[b[j + 1]], m.v[b[j]]], "head"); g = m.ring([pt(al(.12), C[i][j], .030), pt(al(.12), C[i][j + 1], .030), pt(al(.88), C[i + 1][j + 1], .030), pt(al(.88), C[i + 1][j], .030)], "head"); m.face(g, slot="dark", reg="flat", tone=.6)
            for x, y in ((0, 1), (2, 3)) + (((3, 0),) if not vent[j - 1] else ()) + (((1, 2),) if not vent[j + 1] else ()): m.face((q4[x], q4[y], g[y], g[x]), slot="hat", reg="flat", tone=.62)
    loop = [out[i][0] for i in range(K + 1)] + out[K][1:] + [out[i][nb] for i in range(K - 1, -1, -1)] + out[0][1:nb][::-1]; P = [m.v[i] for i in loop]; inn = m.ring([(lambda t, ph, d: B.at_ph(t, ph + .02, .012))(*B.where(p)) for p in P], "head"); e2 = m.ring([(lambda t, ph, d: B.at_ph(t, ph + .045, max(.02, d * .55)))(*B.where(p)) for p in P], "head"); r2 = m.ring(P, "head"); m.bridge(r2, e2, slot="hat2", reg="flat"); m.bridge(e2, inn, slot="dark", reg="flat", tone=.7)
    inner = Mesh(); cloth(inner, B, round_(24), ln, lambda t, s: .034, [.2, .45, .7, .9, 1.0])
    hug = lambda p, d=.008: (lambda a, b, dd, f: a + b * d)(*B.near(p, ("head", "neck")))
    for s in (1, -1):      # two straps on each side meet under the ear; one runs on under the chin
        M_ = V3(s, 1, 1); J_ = V3(.232, 5.30, .115); A = [B.on_head(.92, ln(.92) + .02, .016), B.on_head(1.02, .42, .012), J_], [B.on_head(2.25, ln(2.25) + .02, .016), B.on_head(2.12, .36, .010), B.on_head(1.75, .16, .014), J_]
        for path in A: P = [hug(p * M_) for p in spline(path, [9, 5][q])]; N = [unit(B.near(p, ("head", "neck"))[1]) for p in P]; strip(m, P, N, .024, "dark", .005)
        P = [hug(p * M_) for p in spline([J_, V3(.17, 5.205, .20), V3(.09, 5.150, .262), V3(0, 5.130, .275)], [8, 5][q])]; N = [unit(B.near(p, ("head", "neck"))[1]) for p in P]; strip(m, P, N, .024, "dark", .005)
        if not q: p = hug(J_ * M_, .010); n_ = B.near(p, ("head", "neck"))[1]; disc(m, p, n_, V3(0, 1, 0), .022, "dark", 8, .008)
        if not q and s > 0: p = hug(V3(.145, 5.185, .222), .012); n_ = B.near(p, ("head", "neck"))[1]; x = unit(np.cross(V3(0, 1, 0), n_)); y = np.cross(n_, x); r = [m.ring([p + x * a * .030 + y * b * .020 + n_ * h for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "head") for h in (-.004, .010)]; m.bridge(r[1], r[0], slot="black", reg="flat"); m.face(r[1], slot="black", reg="flat")
    return m, dict(inner=inner, line=ln, press=dict(below=lambda a: .005 + .011 * smooth(.12, .30, abs(abs((a + pi) % TAU - pi) - .94))), meta=dict(mats={"hat": ["plain", .32], "dark": ["plain", .8]}))
def strip(m, P, N, w, slot, h=.006, tone=1.0, wts="head", reg="cuff"):
    """A flat band lying on a surface with normals N."""
    n = len(P); R = []
    for i in range(n): t = unit(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]); s = unit(np.cross(t, N[i])); R.append(m.ring([P[i] - s * w / 2 - N[i] * h, P[i] - s * w / 2 + N[i] * h, P[i] + s * w / 2 + N[i] * h, P[i] + s * w / 2 - N[i] * h], wts if isinstance(wts, str) else wts[i]))
    for a, b in zip(R, R[1:]): m.bridge(a, b, closed=False, slot=slot, reg=reg, tone=tone)

# ---------- wound and tied cloth ----------
def knot(m, c, r, q, slot="hat", up=V3(0, 1, 0), tone=.95):
    """A tied knot: a lumpy ball with a fold across it."""
    g = Mesh(); ball(c, r, [9, 6][q], [6, 4][q], m=g, w="head", slot=slot, reg="cuff", tone=tone); g.v = [c + (p - c) * (1 + .10 * math.sin(7 * (p - c)[0] / r[0] + 4 * (p - c)[1] / r[1])) for p in g.v]; m.add(g)
def loop(m, c, d, l, w, q, slot="hat", front=V3(0, 0, 1), bend=.030, tone=1.0):
    """One loop of a bow in flat, soft cloth: narrow at the knot, wide beyond the middle, a blunt point at the end, a crease along it."""
    d = unit(d); sd = unit(np.cross(d, front)); f = np.cross(sd, d); K = [8, 5][q]; sec = ((-1, 0), (-.58, 1), (0, .22), (.58, 1), (1, 0), (.5, -.8), (-.5, -.8)) if not q else ((-1, 0), (-.5, .9), (.5, .9), (1, 0), (0, -.8)); R = []
    for k in np.linspace(0, 1, K): W_ = w * max(.20 * (1 - k), math.sin(pi * .955 * k ** 1.2) ** .85); h = .008 + .032 * math.sin(pi * min(1, .06 + .92 * k)) ** .8; p = c + d * l * k + f * bend * math.sin(pi * k); R.append(m.ring([p + sd * W_ * a + f * h * b for a, b in sec], "head"))
    for a, b in zip(R, R[1:]): m.bridge(a, b, slot=slot, reg="cuff", tone=tone)
    m.cap(R[-1], slot=slot, reg="cuff", tone=tone)
@hat("kerchief")
def kerchief(B, q, id):
    """A square of cotton tied at the back: lies close, folds run to the knot, two ends and the corner hang down; printed with dots."""
    ln = edge(.742, .628, .36); ro = lambda t: lerp(.012, .024, smooth(.4, 1.0, abs(tw(t)))); T = round_([34, 20][q]); m = Mesh(); fold = lambda t, s: .010 * math.sin(7 * abs(tw(t)) + 10 * s) * smooth(.9, 2.2, abs(tw(t))) * smooth(.35, .8, s)
    off = lambda t, s: lerp(.034, ro(t), smooth(.75, 1, s)) + fold(t, s) + .008 * gauss(s - .97, .05); cloth(m, B, T, ln, off, [.12, .28, .45, .62, .78, .91, .97, 1.0] if not q else [.2, .45, .72, .92, 1.0], tone=lambda t, s: .92 if s > .97 else 1.0); inner = m.copy(); sweatband(m, B, T if q else round_(20), ln, ro, tone=.7, deep=.03)
    c = B.on_head(pi, .375, .050); knot(m, c, (.045, .036, .032), q)
    for s, a, l in ((1, .85, .24), (-1, .55, .28)): d = V3(s * math.sin(a), -math.cos(a), -.22); P = spline([c + V3(s * .02, 0, 0), c + d * .10 + V3(0, .018, -.030), c + d * .20 + V3(0, .0, -.026), c + d * l], [6, 4][q]); leaf(m, P, lambda t: .018 + .044 * smooth(0, .75, t) * (1 - .5 * smooth(.85, 1, t)), lambda t: .008 - .003 * t, [6, 4][q], up=V3(0, 0, -1))
    if not q:
        r = np.random.default_rng(5); pts = []
        for i in range(400):
            t, s = r.uniform(-pi, pi), math.sqrt(r.uniform(.01, .84)); p = B.at_ph(t, B.ph_of(t, ln(t)) * s, off(t, s))
            if all(np.linalg.norm(p - o) > .125 for o in pts): pts.append(p)
        for p in pts[:34]: a, nn = on_mesh(inner, p + outward(B, p) * .3, p - outward(B, p) * .1); disc(m, a + nn * .0025, nn, V3(0, 1, .01), .018, "cream", 7, 0)
    return m, dict(inner=inner, line=ln, press=dict(gap=.016), meta=dict(mats={"hat": ["cotton", .86], "cream": ["cotton", .86]}))
@hat("headwrap")
def headwrap(B, q, id):
    """A long cloth wound round the head from the nape to the forehead, knotted in front with two loops standing up."""
    ln = edge(.752, .600, .40); T = round_(13 if FAR[0] else [30, 21][q]); m = Mesh(); k = 3; ab = lambda t: abs(tw(t)); inner = Mesh(); cloth(inner, B, round_(24), ln, lambda t, s: .036, [.2, .5, .8, 1.0]); cloth(m, B, T, lambda t: lerp(.86, .66, smooth(0, pi, ab(t))) - .05 * q, (lambda t, s: .064 + .008 * math.sin(4 * t + 6 * s)) if not q else (lambda t, s: .072 - (0 if FAR[0] else .030 * smooth(.8, 1, s))), [.35, .75, 1.0] if not q else [.36, .72, 1.0])
    f = lambda a, b, c: (lambda t: table([(0, a), (1.5, b), (pi, c)])(ab(t))[0])
    for i, (y, o, w, th, tl) in enumerate(((f(.885, .825, .70), .050, .15, .030, .02), (f(.835, .735, .59), .040, .17, .034, -.03), (f(.805, .665, .48), .028, .15, .034, .015)) if not FAR[0] else ((f(.81, .69, .52), .040, .19, .062, .0),)): swag(m, B, T, lambda t, y=y, tl=tl: y(t) + tl * math.sin(t), lambda t, o=o: o * lerp(.55, 1, smooth(.2, .9, ab(t))) + .003 * math.sin(6 * t), w, th, seg=k + 1 if not q else 2)
    c = B.on_head(0, .885, .092); knot(m, c, (.054, .052, .046), q)
    for s, a, l in ((1, .70, .33), (-1, .93, .31)): loop(m, c + V3(s * .018, .012, -.012), V3(s * math.sin(a), math.cos(a), .04), l, .104, q)
    return m, dict(inner=inner, line=ln, meta=dict(mats={"hat": ["cotton", .84]}))
@hat("turban")
def turban(B, q, id):
    """A turban: layer over layer wound alternately to the left and to the right, so that they cross in a neat V over the forehead; it covers the ears' upper half."""
    ln = edge(.722, .560, .40); T = round_([26, 18][q]); m = Mesh(); ab = lambda t: abs(tw(t)); inner = Mesh(); cloth(inner, B, round_(24), ln, lambda t, s: .040, [.2, .5, .8, 1.0]); cloth(m, B, T, lambda t: lerp(.90, .80, smooth(0, pi, ab(t))), lambda t, s: .205 - .075 * s ** 2 + .008 * math.sin(3 * t + 8 * s), [.36, .70, 1.0] if not q else [.38, 1.0]); f = lambda a, b, c: (lambda t: table([(0, a), (1.5, b), (pi, c)])(ab(t))[0])
    L = [(f(.930, .900, .82), .108, .15, .050, 1), (f(.900, .840, .74), .100, .15, .054, -1), (f(.868, .775, .66), .086, .15, .056, 1), (f(.835, .710, .58), .066, .15, .056, -1), (f(.800, .645, .49), .040, .16, .056, 1)] if not q else [(f(.91, .86, .76), .10, .20, .054, 1), (f(.86, .75, .62), .076, .20, .056, -1), (f(.805, .655, .50), .040, .18, .056, 1)]
    for y, o, w, th, sg in L: swag(m, B, T, lambda t, y=y, sg=sg: y(t) + sg * .105 * math.sin(t) * gauss(ab(t), .85), lambda t, o=o, sg=sg: o + .020 * sg * math.sin(t) * gauss(ab(t), .7) + .016 * gauss(ab(t) - 1.6, .5) * (o < .05), w, th, seg=4 if not q else 2)
    return m, dict(inner=inner, line=ln, meta=dict(noears=1, mats={"hat": ["cotton", .84]}))

class Drape:
    """Cloth that falls from the head over the neck and lies on the shoulders (hijab, hood). Columns stand round the head; in front they leave
    the face free: an oval from the height `top` to `low`, `te` wide to each side."""
    AX, back = -.01, 4.86      # back: the hem does not hang lower than this behind the shoulders
    def __init__(s, B, te, top, low, mid=.36, n=(5, 11)):
        a, b = n; s.B, s.te, s.top, s.low, s.mid = B, te, top, low, mid; f = [te * math.sin(pi / 2 * i / a) for i in range(a + 1)]; r = [lerp(te, pi, (i + 1) / b) for i in range(b)]; s.T = f + r + [TAU - x for x in r[:-1][::-1]] + [TAU - x for x in f[1:][::-1]]
    def oval(s, t): return math.sqrt(max(0, 1 - (abs(tw(t)) / s.te) ** 2))
    def y0(s, t): return s.mid + (s.top - s.mid) * s.oval(t) ** .85
    def y1(s, t): return s.mid + (s.low - s.mid) * s.oval(t)
    def free(s, t): return abs(tw(t)) < s.te - .01
    def ground(s, t, r):
        """Height of the shoulders and the chest below the point r away from the neck's middle line."""
        x, z = math.sin(t) * r, s.AX + math.cos(t) * r; h = s.B.tree(("torso", "neck", "armL", "armR"))[0].ray_cast(Vector((x, 5.12, z)), Vector((0, -1, 0))); return h[0][1] if h[0] is not None else 4.6
    def clear(s, t, q, off):
        """A point of the falling cloth, moved off the skin: round jaw and neck straight outwards, on the shoulders along the skin."""
        lo = lerp(.020, off * .8, smooth(5.15, 4.95, q[1]))
        if q[1] > 5.04:
            d = V3(math.sin(t), 0, math.cos(t)); o = V3(0, q[1], s.AX); h = s.B.tree(("head", "neck", "torso"))[0].ray_cast(Vector(o + d * 1.1), Vector(-d), 1.1); r = math.hypot(q[0], q[2] - s.AX); m = 1.1 - h[3] + lo if h[0] is not None else 0; return o + d * max(r, min(m, r + .16))
        a, n_, d, _ = s.B.near(q, ("neck", "torso", "head", "armL", "armR")); return q if d > lo else a + n_ * lo
    def even(s, R, off):
        """A row of the cloth clear of the skin, stretched evenly over what lifts it (ear, jaw, collar bone)."""
        n = len(R); Q = [s.clear(t, q, off) for t, q in zip(s.T, R)]; r = np.array([math.hypot(q[0], q[2] - s.AX) for q in Q]); r0 = r.copy()
        for _ in range(6): r = np.maximum(r, .25 * np.roll(r, 1) + .5 * r + .25 * np.roll(r, -1))
        return [V3(q[0] * k, q[1], s.AX + (q[2] - s.AX) * k) for q, k in zip(Q, r / np.maximum(r0, 1e-6))]
    def wt(s, p):
        """Head, neck, chest from above to below; what reaches over the shoulders moves as the skin there does: they sink when the arms hang down, and the hem would stand off like wings."""
        a = smooth(.02, -.30, p[1] - CHIN); w = wmix(W(head=1), wmix(W(neck=1), W(chest=1), smooth(.35, 1, a)), a); k = smooth(.27, .46, abs(p[0])) * smooth(5.14, 4.90, p[1]); return wmix(w, s.B.weights(p, ("torso", "armL", "armR")), k) if k > 0 else w
    def blend(s, m, L, it=6):
        """Weights that change gently from row to row and from column to column: a child has other shoulders than a grown-up, and a hard change would tear the cloth into spikes there."""
        G = [[np.array(m.w[i]) for i in r] for r in L]; n = len(s.T)
        for _ in range(it): G = [G[0]] + [[.40 * G[k][i] + .15 * (G[k][i - 1] + G[k][(i + 1) % n] + G[k - 1][i] + G[min(k + 1, len(G) - 1)][i]) for i in range(n)] for k in range(1, len(G))]
        for r, R in zip(L[1:], G[1:]):
            for i, w in zip(r, R): m.w[i] = w
    def upper(s, m, off, rows, slot="hat", reg="", tone=1.0):
        E = [s.B.ph_of(t, s.y0(t)) for t in s.T]      # near the crown the rows are circles, further down they follow the edge round the face
        return [m.ring([s.B.at_ph(t, k * lerp(min(1.0, 1.7 * e), e, k), off(t, k)) for t, e in zip(s.T, E)], "head") for k in rows]
    def soften(s, m, up_, L, it=4, away=.16):
        """Behind the face the cloth runs from the head to the neck without a crease."""
        G = [list(x) for x in up_[-3:]] + [list(x) for x in L[1:]]; n = len(s.T)
        for _ in range(it):
            N = {}
            for k in range(1, len(G) - 1):
                for i in range(n):
                    if abs(tw(s.T[i])) > s.te + away: v = m.v; N[G[k][i]] = .5 * v[G[k][i]] + .125 * (v[G[k][i - 1]] + v[G[k][(i + 1) % n]] + v[G[k - 1][i]] + v[G[k + 1][i]])
            for i, p in N.items(): m.v[i] = p
    def hem(s, side, front, back, off):
        """Where the cloth ends: over the shoulders `side` away from the neck, in front and behind lying on chest and back at the heights front(t) and back(t). -> (distance, height) per column"""
        E = []
        for t in s.T:
            a = abs(tw(t)); w = smooth(1.30, .70, a) if a < 1.4 else smooth(1.62, 2.35, a); y = front(t) if a < 1.4 else back(t); d = V3(math.sin(t), 0, math.cos(t)); h = s.B.tree(("torso", "neck", "armL", "armR"))[0].ray_cast(Vector(V3(0, y, s.AX) + d * 1.3), Vector(-d), 1.3)
            r = (1.3 - h[3] if h[0] is not None else side) + off; E.append((lerp(side, r, w), lerp(s.ground(t, side) + off, y, w)))
        return E
    def pleat(s, m, L, f):
        """Folds that stand outwards from the cloth, so that the skin below stays covered: f(t, k) = how far, k = 0 at the head … 1 at the hem."""
        for k, r in enumerate(L):
            for t, i in zip(s.T, r):
                x = f(t, k / (len(L) - 1))
                if k and x: n = s.B.near(m.v[i], ("neck", "torso", "head", "armL", "armR"))[1] if m.v[i][1] < 5.0 else V3(math.sin(t), 0, math.cos(t)); m.v[i] = m.v[i] + n * x
    def calm(s, m, it=24, k=.45, kid=1.6, low=4.6, high=5.95):
        """A child's neck is short: there the rows of the cloth came so close together that they folded over each other in points. All places between head and
        shoulders move until every one lies among its neighbours on a child as it did on the plain body; the plain body gives way a little."""
        nb = [set() for _ in m.v]; e = {}
        for f in m.f:
            for i in range(len(f)): a, b = f[i - 1], f[i]; nb[a].add(b); nb[b].add(a); e[frozenset((a, b))] = e.get(frozenset((a, b)), 0) + 1
        edge_ = {i for x, n in e.items() if n == 1 for i in x}; I = [i for i, p in enumerate(m.v) if nb[i] and i not in edge_ and low < p[1] < high]; N_ = [list(nb[i]) for i in I]; W_ = np.array(m.w); X = np.array(m.v)
        lap = lambda V: np.array([V[n].mean(axis=0) - V[i] for i, n in zip(I, N_)])
        L0 = lap(X)
        for _ in range(it): X[I] += k * ((lap(X) - L0) + kid * (lap(s.B.shaped(X, W_, dict(kid=1, masc=.1), "oval")) - .85 * L0)) / (1 + kid)
        m.v = list(X)
    def fall(s, start, end, off, rows, fold, bulge=.35, E=None, full=0.0):
        """Rows of points from `start` (a list, one per column) down to the shoulders: end(t) = how far out it ends (or E from hem()), off = how far over the skin, full: how much further from the neck the cloth falls at the sides and behind."""
        out = []; given = E; E = list(E or [])
        for t in () if given else s.T: r = end(t); E.append((r, max(s.ground(t, r) + off, s.back - .04 * smooth(.6, 1, -math.cos(t))) if math.cos(t) < .2 else s.ground(t, r) + off))
        for _ in range(4): E = [((E[i - 1][0] + 2 * E[i][0] + E[(i + 1) % len(E)][0]) / 4, max(E[i][1], (E[i - 1][1] + 2 * E[i][1] + E[(i + 1) % len(E)][1]) / 4)) for i in range(len(E))]
        for k in rows:
            R = []
            for t, p, (r1, y1) in zip(s.T, start, E):
                r0 = math.hypot(p[0], p[2] - s.AX); c = (max(r0, r1 * .55) + .02 + full * smooth(1.15, 1.9, abs(tw(t))), lerp(y1, p[1], bulge)); r = (1 - k) ** 2 * r0 + 2 * k * (1 - k) * c[0] + k * k * r1; y = (1 - k) ** 2 * p[1] + 2 * k * (1 - k) * c[1] + k * k * y1; r += fold(t, k); q = V3(math.sin(t) * r, y, s.AX + math.cos(t) * r)
                R.append(q)
            out.append(s.even(R, off))
        G = [list(start)] + out; n = len(s.T)
        for _ in range(3):
            H = [list(x) for x in G]
            for k in range(1, len(G) - 1):
                for i in range(n):
                    if k == 1 and s.free(s.T[i]): continue
                    H[k][i] = .5 * G[k][i] + .15 * (G[k][i - 1] + G[k][(i + 1) % n]) + .10 * (G[k - 1][i] + G[k + 1][i])
            G = H
        return [s.even(R, off) for R in G[1:]]
    def build(s, m, G, slot="hat", reg="", tone=1.0):
        n = len(s.T)
        for k, (a, b) in enumerate(zip(G, G[1:])):
            for i in range(n):
                j = (i + 1) % n; f = m.face((b[i], b[j], a[j], a[i]), slot=slot, reg=reg(k, s.T[i] + tw(s.T[j] - s.T[i]) / 2) if callable(reg) else reg, tone=tone(k) if callable(tone) else tone)
    def edge_loop(s, up_, lo): n = len(s.T); f = [i for i in range(n) if s.free(s.T[i])]; k = len(f) // 2; r = f[k:] and [i for i in range(n) if tw(s.T[i]) <= s.te + .001 and s.T[i] < pi]; l = [i for i in range(n) if s.T[i] > pi and tw(s.T[i]) >= -s.te - .001]; return [up_[i] for i in r] + [lo[i] for i in r[:-1][::-1]] + [lo[i] for i in l[1:][::-1]] + [up_[i] for i in l]
@hat("hijab")
def hijab(B, q, id):
    """A long scarf: smooth over the head, close round the face, drawn under the chin and thrown over the shoulder in soft folds."""
    D = Drape(B, 1.02, .748, -.035, .36, n=(4, 12) if not q else (4, 9)); m = Mesh(); ab = lambda t: abs(tw(t)); nape = lambda t, k: .085 * smooth(1.5, 2.8, ab(t)) * smooth(.62, 1.0, k)
    off = lambda t, k: lerp(.046, lerp(.012, .024, smooth(.3, 1.0, ab(t))), smooth(.55, 1, k)) + nape(t, k) + .012 * gauss(k - .86, .10) * smooth(1.2, .6, ab(t))
    up_ = D.upper(m, off, [.12, .26, .40, .54, .68, .84, 1.0] if not q else [.21, .45, .71, 1.0]); c = m.vert(B.at_ph(0, .001, off(0, 0)), "head"); n = len(D.T); [m.face((up_[0][i], up_[0][(i + 1) % n], c), slot="hat") for i in range(n)]; D.build(m, up_)
    st = [B.on_head(t, D.y1(t), .014) if D.free(t) else m.v[up_[-1][i]] for i, t in enumerate(D.T)]
    E = D.hem(.50, lambda t: 4.70 - .10 * gauss(tw(t) - .30, .45), lambda t: 4.60, .042); lo = D.fall(st, None, .042, [.13, .27, .42, .57, .72, .87, 1.0] if not q else [.24, .48, .74, 1.0], lambda t, k: .020 * math.sin(pi * k), .42, E, full=.075); L = [[up_[-1][i] if not D.free(t) else m.vert(st[i], "head") for i, t in enumerate(D.T)]] + [m.ring(r, [D.wt(p) for p in r]) for r in lo]; D.blend(m, L); D.build(m, L, reg=lambda k, t: "under" if k >= [4, 2][q] and ab(t) > 1.05 else ""); D.soften(m, up_, L, it=4)
    # behind: soft folds that run from the nape down to the hem; in front: the cloth lies in bows from one shoulder to the other
    D.pleat(m, L, lambda t, k: smooth(1.15, 1.75, ab(t)) * smooth(.0, .38, k) * .070 * (.5 + .5 * math.sin(7 * t + .9 + .8 * math.sin(3 * t))) ** 1.4 + smooth(1.25, .75, ab(t)) * (.040 * (.5 + .5 * math.sin(13.5 * k - 1.1 * math.cos(1.5 * tw(t)) + .3 * tw(t))) ** 1.5 * smooth(.05, .25, k) * smooth(1.0, .80, k)))
    D.calm(m); lift_off(B, m, .011); lift_off(B, m, [.022, .030][q], only=lambda p: p[1] < CHIN - .05 or p[1] < 5.7 and p[2] < .1)
    over(B, q, m, [.018, .024][q]); above(B, q, m, [.012, .016][q]); D.calm(m, 10); hem = m.ring([m.v[i] - V3(0, .034, 0) - B.near(m.v[i], ("neck", "torso", "armL", "armR"))[1] * .050 for i in L[-1]], [m.w[i] for i in L[-1]]); D.build(m, [L[-1], hem], tone=.75, reg=lambda k, t: "under" if ab(t) > 1.05 else "")
    ed = D.edge_loop(up_[-1], L[0]); P = [m.v[i] for i in ed]; k = len(P); r0, r1, r2 = (m.ring([(lambda a, n_, d, f: a + n_ * h + (p - B.SC) * V3(1, 1, 0) * g)(*B.near(p, ("head", "neck"))) for p in P], [m.w[i] for i in ed]) for h, g in ((.016, .026), (.016, -.010), (.002, .0)))
    [m.bridge(a, b, slot="hat", reg="cuff", tone=x) for a, b, x in ((r0, r1, 1.0), (r1, r2, .8))]
    # the end thrown from the right cheek under the chin to the left shoulder
    P = [(-1.24, .24, .004), (-1.02, .08, .032), (-.76, -.04, .048), (-.40, -.12, .058), (.10, -.21, .064), (.50, -.26, .066), (.85, -.28, .052), (1.15, -.27, .030), (1.4, -.26, .018)]; pts = []
    for t, y, d in P: h = D.B.tree(("neck", "torso", "head", "armL", "armR"))[0].ray_cast(Vector((math.sin(t) * 1.2, CHIN + y, D.AX + math.cos(t) * 1.2)), Vector((-math.sin(t), 0, -math.cos(t)))); r = 1.2 - h[3] if h[0] is not None else .42; pts.append(V3(math.sin(t) * (min(r, .46) + d), CHIN + y + (.03 if r > .46 else 0), D.AX + math.cos(t) * (min(r, .46) + d)))
    pts = spline(pts, [12, 7][q]); N = [unit((p - V3(0, p[1] - .1, D.AX)) * V3(1, 1, 1)) for p in pts]; w_ = lambda k: .016 + .144 * math.sin(pi * min(1, .03 + .97 * k)) ** .8; R = []
    for i, p in enumerate(pts): k = i / (len(pts) - 1); t = unit(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]); s = unit(np.cross(t, N[i])); w = w_(k); prof = ((-.5, -.014), (-.40, .018), (-.12, .010), (.10, .026), (.34, .012), (.5, -.014)) if not q else ((-.5, -.012), (-.2, .018), (.25, .018), (.5, -.014)); R.append(m.ring([p + s * w * a + N[i] * b * min(1, .25 + 4 * k) for a, b in prof], D.wt(p)))
    for a, b in zip(R, R[1:]): m.bridge(a, b, closed=False, slot="hat", reg="cuff")
    lift_off(B, m, .036, only=lambda p: 5.0 < p[1] < 5.36 and -.45 < p[0] < .10 and p[2] > .04)      # a round jaw reaches lower than the plain one
    return m, dict(lift=.010, inner=m.copy(), line=lambda t: -.1, meta=dict(noears=1, mats={"hat": ["cotton", .82]}))
@hat("hood")
def hood(B, q, id):
    """The hood of a jumper, worn up: wide and soft, a turned hem round the face with two cords, it comes together under the chin and lies round the neck."""
    D = Drape(B, 1.06, .835, -.10, .34, n=(5, 9) if not q else (4, 7)); m = Mesh(); ab = lambda t: abs(tw(t)); seam = lambda t, k: .007 * (min(ab(t), pi - ab(t)) < .01) * smooth(1.0, .85, k) * (not q)
    off = lambda t, k: .090 + .022 * gauss(k, .30) + .020 * gauss(k - 1, .25) * smooth(1.2, .2, ab(t)) + .080 * smooth(1.6, pi, ab(t)) * gauss(k - .47, .27) + .040 * smooth(1.3, 2.4, ab(t)) * smooth(.55, 1, k) - seam(t, k)
    up_ = D.upper(m, off, [.13, .27, .41, .55, .70, .85, 1.0] if not q else [.19, .39, .60, .80, 1.0]); c = m.vert(B.at_ph(0, .001, off(0, 0)), "head"); n = len(D.T); [m.face((up_[0][i], up_[0][(i + 1) % n], c), slot="hat") for i in range(n)]; D.build(m, up_)
    st = [B.on_head(t, D.y1(t), lerp(.030, .092, 1 - D.oval(t))) if D.free(t) else m.v[up_[-1][i]] for i, t in enumerate(D.T)]
    E = D.hem(.47, lambda t: 4.84, lambda t: 4.74, .060); lo = D.fall(st, None, .060, [.18, .36, .54, .72, .88, 1.0] if not q else [.3, .62, 1.0], lambda t, k: .040 * math.sin(pi * k), .40, E, full=.03); L = [[up_[-1][i] if not D.free(t) else m.vert(st[i], "head") for i, t in enumerate(D.T)]] + [m.ring(r, [D.wt(p) for p in r]) for r in lo]; D.blend(m, L); D.build(m, L, reg=lambda k, t: "under" if k >= [4, 2][q] and ab(t) > 1.05 else ""); D.soften(m, up_, L, it=6)
    # where the hood meets the neck the thick cloth lies in soft rolls
    D.pleat(m, L, lambda t, k: .040 * (.5 + .5 * math.sin(12.5 * k + .9 * math.sin(2 * t + .6) - 1.4)) ** 1.5 * smooth(.08, .30, k) * smooth(1.02, .82, k) * smooth(.5, 1.5, ab(t)))
    D.calm(m); lift_off(B, m, .070, only=lambda p: p[1] > 5.55); lift_off(B, m, [.026, .036][q], only=lambda p: p[1] < 5.75 and (p[2] < .1 or p[1] < 5.05))
    over(B, q, m, [.024, .030][q]); above(B, q, m, [.016, .020][q]); D.calm(m, 10); hem = m.ring([m.v[i] - V3(0, .030, 0) - B.near(m.v[i], ("neck", "torso", "armL", "armR"))[1] * lerp(.030, .056, smooth(.7, 1.3, ab(t))) for i, t in zip(L[-1], D.T)], [m.w[i] for i in L[-1]]); D.build(m, [L[-1], hem], tone=.7, reg=lambda k, t: "under" if ab(t) > 1.05 else ""); inner = m.copy()
    ed = D.edge_loop(up_[-1], L[0]); P = [m.v[i] for i in ed]; Wt = [m.w[i] for i in ed]; k = len(P); mid = np.mean(P, axis=0); R = []; tr_ = inner.bvh(); thin = [lerp(.45, 1, smooth(CHIN + .05, CHIN + .42, p[1])) for p in P]      # the roll round the face is thick above and runs out towards the chin
    for h, g in ((-.012, .066), (.016, .056), (.024, .024), (.018, -.006), (-.006, -.012), (-.022, .020)) if not q else ((-.006, .056), (.020, .036), (.004, -.010), (-.020, .02)):
        r = []
        for i, p in enumerate(P): t = unit(P[(i + 1) % k] - P[i - 1]); n_ = unit(p - B.SC); o = unit(np.cross(t, n_)); o = o if np.dot(o, p - mid) > 0 else -o; f_ = thin[i]; p2 = p + n_ * h * f_ + o * g * f_; a_, b_, d_, _ = near_mesh(tr_, p2, B.SC); r.append(a_ + b_ * (h * f_ if h > 0 else -.010) if g > .03 else p2)
        R.append(m.ring(r, Wt))
    for i, (a, b) in enumerate(zip(R, R[1:])): m.bridge(a, b, slot="hat", reg="cuff", tone=[.85, 1, 1, .9, .7][i])
    for s in (1, -1):      # the cords
        i = min(range(k), key=lambda i: abs(P[i][0] - s * .10) + 9 * (P[i][1] > 5.3)); a = P[i] + V3(0, -.03, .045); Q = [a]
        for y in (.10, .22, .34 + .03 * s): z = on_mesh_z(m, a[0] + s * .02, a[1] - y); Q.append(V3(a[0] + s * .02, a[1] - y, max(z + .012 + .016 * smooth(.05, .30, y), .1)))
        P_ = spline(Q, [7, 4][q]); tube(P_, .0095, [5, 3][q], m=m, w=lambda p: D.wt(p), slot="white", reg="flat"); d = unit(P_[-1] - P_[-2]); tube([P_[-1], P_[-1] + d * .045], .013, [6, 3][q], m=m, w=lambda p: D.wt(p), slot="metal", reg="flat")
    return m, dict(lift=.030, far=("white", "metal"), inner=inner, line=lambda t: -.1, press=dict(most=2.9, np_=26, cap=.052), meta=dict(noears=1, mats={"hat": ["fleece", .92]}))
def near_mesh(t, p, c):
    """Nearest point of a mesh, the normal there away from c, distance."""
    a, n, i, d = t.find_nearest(Vector(p)); a, n = np.array(a), np.array(n); return a, (n if np.dot(n, a - c) > 0 else -n), d, i
def on_mesh_z(m, x, y):
    h = m.bvh().ray_cast(Vector((x, y, 2)), Vector((0, 0, -1))); return h[0][2] if h[0] is not None else (lambda g: g[0][2] if g[0] is not None else .3)(_BODY[0].tree(("torso", "neck"))[0].ray_cast(Vector((x, y, 2)), Vector((0, 0, -1)))) + .07
_BODY = [None]

# ---------- parties and magic ----------
@hat("party")
def party(B, q, id):
    """A paper cone with a twisted stripe and a tuft, set a little askew, on a rubber band under the chin."""
    n = [24, 12][q]; m = Mesh(); ax = unit(V3(.16, 1, .10)); c0 = B.on_head(0, .985, -.004) * V3(0, 1, 0) + V3(.022, 0, .055); x = unit(np.cross(V3(0, 0, 1), ax)) * -1; x = unit(np.cross(ax, V3(0, 0, 1))); z = np.cross(x, ax); R = []; rows = [0, .2, .4, .6, .8, .97] if not q else [0, .5, .97]
    for s in rows: R.append(m.ring([c0 + ax * .52 * s + (x * math.sin(t + s * 2.2) + z * math.cos(t + s * 2.2)) * (.216 * (1 - s) + .004) - V3(0, 1, 0) * .030 * (1 - s) * math.cos(t) ** 2 * 0 for t in round_(n)], "head"))
    for k, (a, b) in enumerate(zip(R, R[1:])):
        for i in range(n): m.face((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]), slot="hat" if (i // max(1, n // 6)) % 2 else "gold", reg="side")
    r = m.ring([c0 - ax * .012 + (x * math.sin(t) + z * math.cos(t)) * .222 for t in round_(n)], "head"); m.bridge(r, R[0], slot="cream", reg="cuff"); inner = m.copy(); pompom(m, c0 + ax * .538, .062, q, "gold", 4)
    if not q:
        for i in range(7): a = TAU * i / 7; d = unit(ax * .8 + x * math.sin(a) + z * math.cos(a)); p = c0 + ax * .538; s = unit(np.cross(d, ax)) * .012; f = m.ring([p + d * .03 - s, p + d * .03 + s, p + d * .135 + s * .4 - ax * .012, p + d * .135 - s * .4 - ax * .012], "head"); m.face(f, slot="gold" if i % 2 else "hat", reg="flat")
    hug = lambda p, d=.007: (lambda a, b, dd, f: a + b * d)(*B.near(p, ("head", "neck")))
    for s in (1, -1): P = [hug(p) for p in spline([B.on_head(s * 1.30, .93, .02), B.on_head(s * 1.10, .72, .01), B.on_head(s * 1.02, .45, .01), B.on_head(s * .98, .20, .01), V3(s * .14, 5.185, .225), V3(0, 5.132, .270)], [15, 8][q])]; tube(P, .0042, 3, m=m, w="head", slot="white", reg="flat", caps=(False, False))
    return m, dict(inner=inner, line=lambda t: .90, press=dict(below=.048, cap=.052, grow=1.3, flat=.03), meta=dict(mats={"hat": ["plain", .42], "gold": ["plain", .38, .35]}))
@hat("wizard")
def wizard(B, q, id):
    """A tall pointed hat that has seen better days: the tip sags and curls, folds where it bends, a wide waved brim, a band with a buckle, scattered stars."""
    ln = edge(.722, .640, .565); ro = rim_off(.014, .036); S = Seat(B, ln, ro); T = round_([26, 18][q]); m = Mesh(); C = [(0, 0, 0, 1), (0, 0, .11, 1.0), (0, -.005, .24, .915), (0, -.012, .37, .765), (.004, -.022, .50, .615), (.012, -.040, .63, .475), (.028, -.075, .75, .345), (.055, -.140, .845, .235), (.090, -.225, .885, .150), (.115, -.305, .855, .075), (.120, -.345, .805, .018)]
    if q: C = [C[i] for i in (0, 1, 3, 5, 7, 8, 10)]
    if FAR[0]: N = [10, 7][FAR[0] - 1]; T = round_(N); g = 1 + .6 * (1 / math.cos(pi / N) - 1); C = [(0, 0, 0, g), (0, 0, .088, g), (0, -.012, .37, .765 * g)] + ([(.012, -.040, .63, .475), (.055, -.140, .845, .235)] if FAR[0] == 1 else [(.040, -.100, .79, .320)]) + [(.120, -.345, .805, .018)]
    ce = [S.o + S.X * a + S.F * b + S.U * h for a, b, h, r in C]; G = []; F0 = S.F
    for k, (a, b, h, r) in enumerate(C):
        tg = unit(ce[min(k + 1, len(ce) - 1)] - ce[max(k - 1, 0)]) if k > 1 else S.U; X_ = unit(S.X - tg * np.dot(S.X, tg)); F_ = np.cross(X_, tg); F_ = F_ if np.dot(F_, F0) > 0 else -F_; F0 = F_; R = []
        for t in T: f = S.on(t) - S.o; u = float(np.dot(f, S.U)); f = f - S.U * u; w = 1 + .055 * math.sin(3 * t + 11 * h) * smooth(.2, .45, h) + .05 * math.sin(30 * h + 1.5 * math.cos(t)) * smooth(.4, .6, h); R.append(ce[k] + (X_ * np.dot(f, S.X) + F_ * np.dot(f, S.F) * lerp(1, .84, smooth(.1, .6, h))) * r * w + S.U * u * (1 - smooth(0, .3, h)))
        G.append(m.ring(R, "head"))
    for k, (a, b) in enumerate(zip(G, G[1:])): far_band = FAR[0] and k == 0; m.bridge(a, b, slot="gold" if far_band else "hat", reg="cuff" if far_band else "side")
    m.cap(G[-1], slot="hat", reg="side"); B.lift(m, .030, ("head",)); inner = m.copy(); FAR[0] or sweatband(m, B, round_(20), ln, ro, "dark")
    FAR[0] or ribbon_round(m, S, T, inner, .008, .088, slot="gold"); wave = lambda t, x: -.045 * x + .070 * x * gauss(tw(t - pi), .9) + x ** 1.8 * (.045 * math.sin(2 * t + 2.0) + .026 * math.sin(3 * t + .5)); far_rim(m, S, T, lambda t: .36 + .02 * math.sin(3 * t), wave, lambda x: 1 - .8 * x, False, g) if FAR[0] else brimmed(m, S, T, lambda t: .36 + .02 * math.sin(3 * t), wave, .013, rows=(0, .33, .67, 1) if not q else (0, .5, 1), keep=lambda x: 1 - .8 * x)
    c, nn = on_crown(S, inner.bvh(), 0, .046, .010); x = S.X
    if not q: tube([c + (x * a * .050 + S.U * b * .045) + nn * .005 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))], .0075, 4, m=m, w="head", slot="metal", reg="flat", caps=(False, False), up=nn)
    sp = [(.45, .19, .036), (-.62, .26, .030), (.10, .40, .034), (-1.7, .21, .036), (1.65, .30, .034), (2.6, .22, .036), (-2.5, .36, .030), (-.75, .52, .024)]
    for i in (0, 1, 5, 6) if FAR[0] == 1 else (): t, h, r = sp[i]; p, k = on_mesh(inner, S.at(t, 3, h), S.o + S.U * h); a = unit(np.cross(S.U, k)); b = np.cross(k, a); m.face(m.ring([p + k * .012 + a * x_ * r + b * y_ * r for x_, y_ in ((1, 0), (0, 1.2), (-1, 0), (0, -1.2))], "head"), slot="gold", reg="flat")      # from afar a star is a spot
    for t, h, r in () if FAR[0] else sp[:8 if not q else 4]: o = S.at(t, 3, h); p, k = on_mesh(inner, o, S.o + S.U * h); star(m, p + k * .001, k, V3(0, 1, 0), r, "gold", 5, .45, .008, .2 * t)
    return m, dict(inner=inner, line=ln, meta=dict(mats={"hat": ["suede", .92], "gold": ["twill", .5, .2], "dark": ["leather", .6]}))

# ---------- glasses ----------
def sel(A, Bv, p, cut=0.0, sweep=0.0, drop=0.0, flick=0.0):
    """A lens outline (superellipse A x Bv, p = how square): cut: the lower corner beside the nose is cut away, sweep: the outer upper corner rises, drop: the lower half leans outwards, flick: the outer upper corner is drawn out to a point."""
    def f(a): c, s = math.cos(a), math.sin(a); x = A * math.copysign(abs(c) ** (2 / p), c); y = Bv * math.copysign(abs(s) ** (2 / p), s); return x + cut * smooth(.1, -1, y / Bv) * smooth(.2, -1, x / A) + drop * smooth(.3, -1, y / Bv) + flick * gauss(a - .62, .30), y + sweep * smooth(-.2, 1, x / A) ** 1.6 * smooth(-1, .3, y / Bv) + .7 * flick * gauss(a - .62, .30)
    return f
def frame_(m, P, sec, slot="frame", thin=False):
    """A closed frame along points P. sec(i) -> (inwards, outwards, half depth); wire when it is a number."""
    n = len(P); c = np.mean(P, axis=0); R = []
    for i in range(n):
        t = unit(P[(i + 1) % n] - P[i - 1]); o = P[i] - c; o = unit(o - t * np.dot(o, t)); b = np.cross(t, o); b = b if b[2] > 0 else -b; s = sec(i)
        L = [(math.cos(a) * s, math.sin(a) * s) for a in round_(5)] if not isinstance(s, tuple) else [(s[1] * .62, s[2]), (-s[0] * .62, s[2]), (-s[0], 0), (-s[0] * .62, -s[2]), (s[1] * .62, -s[2]), (s[1], 0)]
        if thin: L = [(math.cos(a) * s, math.sin(a) * s) for a in round_(3)] if not isinstance(s, tuple) else [(s[1] * .85, s[2] * .9), (-s[0] * .85, s[2] * .9), (-s[0] * .85, -s[2] * .9), (s[1] * .85, -s[2] * .9)]
        R.append(m.ring([P[i] + o * x + b * y for x, y in L], "head"))
    for i in range(n): m.bridge(R[i], R[(i + 1) % n], slot=slot, reg="glasses")
def glasses(id, shape, sec, at=(.134, -.010), arm=(.0055, .012), tip=(.0065, .012), bridge="bar", pads=True, lens=None, mats=None, rim_slot="frame", n=(24, 13, 8, 6), low=0.0):
    """sec: (inwards, outwards, half depth) or a number (wire) or a function of the angle. arm, tip: half thickness and half height of the temples. low: reading glasses that sit further down and out on the nose."""
    def go(B, q):
        m = Mesh(); k = n[q]; e, br, ear = B.mark["eyeL"], B.mark["bridge"], B.mark["earL"]; z0 = br[2] + .021 + low; cx, cy = at[0], e[1] + at[1]; zz = lambda x: z0 - .32 * x * x; A = [TAU * (i + .5) / k for i in range(k)]; sc = sec if callable(sec) else (lambda a: sec); f1 = "frame"
        L = [(lambda x, y: V3(cx + x, cy + y, zz(cx + x)))(*shape(a)) for a in A]
        if q < 2: frame_(m, L, lambda i: sc(A[i]), rim_slot, q == 1)
        else:      # from afar a flat band
            s = [sc(a) for a in A]; s = [(x, x, x) if not isinstance(x, tuple) else x for x in s]; c = np.mean(L, axis=0); o = [unit(p - c) for p in L]; g = .005 if q == 2 else .007; R = [m.ring([p + u * (w[1] + g) for p, u, w in zip(L, o, s)], "head"), m.ring([p + V3(0, 0, .010) for p in L], "head"), m.ring([p - u * (w[0] + g) for p, u, w in zip(L, o, s)], "head")]; R = R[::2] if q == 3 else R; [m.bridge(a, b, slot=rim_slot, reg="glasses") for a, b in zip(R, R[1:])]
        if lens: c = m.vert(np.mean(L, axis=0) + V3(0, 0, .010), "head"); r = m.ring(L, "head"); [m.face((r[i], r[(i + 1) % k], c), slot=lens, reg="glass") for i in range(k)]
        s0 = sc(.6); w0 = s0[1] if isinstance(s0, tuple) else s0; out = max(L, key=lambda p: p[0] + .75 * p[1]); hx = max(ear[0] + .010, out[0] + w0 + .010); hinge = V3(hx, out[1] + .002, zz(hx) - .016)
        over = V3(ear[0] + .012, ear[1] - .020, ear[2] + .010); path = [hinge, lerp(hinge, over, .5) + V3(.005, .003, 0), over, over + V3(-.008, -.022, -.066), over + V3(-.022, -.092, -.106)]; P = spline(path, [11, 6, 4, 3][q])
        P = [p if p[2] > over[2] + .02 else (lambda a, b, d, f: a + b * max(d, arm[0] + .004))(*B.near(p, ("head",))) for p in P]; tube(P, lambda t: tuple(lerp(np.array(arm), np.array(tip), smooth(.62, .74, t)) + (.002 if q > 1 else 0)), [6, 4, 3, 3][q], m=m, w="head", slot=f1, reg="glasses", up=V3(0, 1, 0))
        E = spline([out + V3(-.004, 0, .002), lerp(out, hinge, .55) + V3(.006, .001, .004), hinge + V3(0, 0, .004), hinge + V3(0, 0, -.012)], [4, 3, 2, 2][q]); d0 = s0[2] if isinstance(s0, tuple) else max(s0, .005); tube(E, lambda t: (lerp(d0, arm[0], t) * 1.05, lerp(max(arm[1], w0 * .9), arm[1], t) * 1.05), [6, 4, 3, 3][q], m=m, w="head", slot=f1, reg="glasses", up=V3(0, 1, 0))
        m = m.both(); inn = min(L, key=lambda p: p[0] + abs(p[1] - cy - (.022 if not low else .010)) * .6); y1 = max(inn[1] + .006, br[1] + .002) if not low else inn[1] + .004; sm_ = [6, 4, 3, 3][q]
        Bk = spline([inn + V3(.004, 0, 0), V3(inn[0] * .45, y1 + .006, z0 + .003), V3(0, y1 + .009, z0 + .005), V3(-inn[0] * .45, y1 + .006, z0 + .003), inn * V3(-1, 1, 1) - V3(.004, 0, 0)], [9, 5, 3, 3][q]); th = sc(pi); r_ = (th[2] * .95, max(th[0], .008)) if isinstance(th, tuple) else (max(th, .005),) * 2; tube(Bk, lambda t: r_, sm_, m=m, w="head", slot=f1, reg="glasses", up=V3(0, 1, 0))
        if bridge == "double" and q < 2: top = min(L, key=lambda p: abs(p[0] - .070) - 3 * (p[1] - cy)); tube(spline([top, V3(0, top[1] + .006, z0 + .004), top * V3(-1, 1, 1)], [7, 5, 3, 3][q]), lambda t: r_, sm_, m=m, w="head", slot=f1, reg="glasses", up=V3(0, 1, 0))
        if q == 0:
            for s in (1, -1):
                if pads: p = V3(s * (inn[0] - .004), inn[1] - .034, z0 - .026); ball(p, (.006, .014, .009), 6, 4, w="head", m=m, slot="skin", reg="glasses", tone=.90); tube([p + V3(s * .004, .004, .008), inn * V3(s, 1, 1) + V3(s * .004, -.012, 0)], .003, 4, m=m, w="head", slot="metal", reg="glasses")
                h = hinge * V3(s, 1, 1); box(h + V3(-s * .004, 0, -.012), (.010, arm[1] * 1.5, .014), 0, m=m, w="head", slot="metal", reg="glasses")
        return m, dict(noao=True, uv=lambda p, a, c: (p[0], p[1]), meta=dict(nose=1, **({"mats": mats} if mats else {})))
    def fits(B, q):
        m, o = go(B, q); m = orient(m); b = BUDGET["glasses"][q]
        if count(m) > b: print(f"  glasses:{id} level {q}: {count(m)} triangles, budget {b}")
        return m, o
    PARTS["glasses:" + id] = fits; OWNER["glasses:" + id] = __name__
METAL = {"frame": ["plain", .30, .75]}
top_heavy = lambda inn, lo, hi, d: (lambda a: (inn, lerp(lo, hi, smooth(-.4, .8, math.sin(a))), d))
def half_moon(a): c, s = math.cos(a), math.sin(a); return .096 * math.copysign(abs(c) ** .85, c), .018 * abs(s) ** .6 if s > 0 else -.066 * abs(s) ** .92
def pilot(a): c, s = math.cos(a), math.sin(a); p = 2 / (3.0 if s > 0 else 2.1); x = .110 * math.copysign(abs(c) ** p, c); y = (.068 if s > 0 else .094) * math.copysign(abs(s) ** p, s); return x + (.030 * smooth(-.2, -1, s) if c < 0 else .004 * smooth(0, -1, s)), y + (.010 * smooth(0, 1, c) if s > 0 else 0)
glasses("round", sel(.098, .096, 2), .0072, mats=METAL, arm=(.0045, .0065), tip=(.0065, .010))
glasses("rect", sel(.100, .058, 4.2, cut=.018), (.008, .010, .010), pads=False, arm=(.0060, .0115), tip=(.0065, .011))
glasses("cat", sel(.102, .064, 2.4, cut=.018, sweep=.040, flick=.026), top_heavy(.009, .008, .020, .011), pads=False, arm=(.0065, .0120), tip=(.0065, .011))
glasses("half", half_moon, .0062, at=(.118, -.052), mats=METAL, arm=(.0045, .0065), tip=(.0065, .010), low=.012)
glasses("oval", sel(.098, .066, 2.15), .0062, mats=METAL, arm=(.0045, .0065), tip=(.0065, .010))
glasses("big", sel(.116, .099, 2.9, cut=.022), (.008, .011, .010), at=(.138, -.013), pads=False, arm=(.0060, .0110), tip=(.0065, .011))
glasses("square", sel(.104, .072, 3.9, cut=.030, sweep=.006), top_heavy(.011, .011, .021, .012), pads=False, arm=(.0070, .0165), tip=(.0070, .0125))
glasses("rimless", sel(.100, .062, 3.0, cut=.012), .0034, rim_slot="glass", mats={"frame": ["plain", .28, .8], "glass": ["plain", .05]}, arm=(.0040, .0055), tip=(.0060, .0095))
glasses("sun", sel(.110, .078, 3.1, cut=.022, sweep=.012), top_heavy(.010, .012, .019, .012), pads=False, lens="black", n=(24, 12, 8, 6), mats={"black": ["plain", .06]}, arm=(.0070, .0160), tip=(.0070, .0125))
glasses("aviator", pilot, .0060, at=(.136, -.004), bridge="double", lens="dark", n=(22, 12, 7, 6), mats={"frame": ["plain", .24, .9], "dark": ["plain", .06]}, arm=(.0045, .0065), tip=(.0065, .010))

# ---------- pictures without the app ----------
WHO = {"woman": dict(fem=1), "man": dict(masc=1), "child": dict(kid=1, masc=.1), "heavy": dict(masc=1, heavy=.9), "old": dict(fem=1, elder=1), "slim": dict(fem=1, slim=.8), "mean": {}}
LOOKS = {"woman": ("#E9B48C", "#5A3520", "shoulder", "heart"), "man": ("#7A4A30", "#1C1412", "side", "square"), "child": ("#F0C4A0", "#C08A48", "side", "round"), "heavy": ("#E6B090", "#8A8078", "side", "jowl"), "old": ("#EFCDB2", "#D8D4CC", "shoulder", "soft"), "slim": ("#C98A62", "#3A1E16", "shoulder", "diamond"), "mean": ("#E2B68E", "#15110F", "side", "oval")}
PAL = dict(sole="#EFE8DA", metal="#C9CDD6", white="#FBF8F1", dark="#3A3340", leather="#8C5A34", wood="#B9854F", red="#C93A3A", green="#3B8F55", blue="#2F6BD0", steel="#AEB6C2", straw="#DDBB66", glass="#DDEBF2", cream="#F6EBD2", gold="#E8B437", black="#26232B", apron="#FAF6EC", yellow="#F2C230", button="#EFE9DC", top="#5E7F8E", top2="#86A0AC", bottom="#46597A", bottom2="#36455F", jacket="#4A5A48", jacket2="#6A7A68", teeth="#F4EEE2", eye="#F4F0EA", lash="#241814", maw="#702828", acc="#F2B33D", frame="#3A2A5A", neck="#D94848")
OWN = {"beanie": "#3BA55D", "bobble": "#D94848", "cap": "#2F7BEA", "capback": "#D94848", "beret": "#B23A48", "bucket": "#8FA35A", "sunhat": "#E8C770", "fedora": "#5C4A3A", "flatcap": "#7A6A58", "cowboy": "#A8703C", "postcap": "#F2B62E", "captain": "#27407A", "hardhat": "#F2B33D", "helmet": "#2FB5A0", "toque": "#FFFFFF", "baker": "#F7F7F2", "headwrap": "#E59A0C", "hijab": "#2E9BB8", "turban": "#34406B", "kufi": "#F0EBDD", "kerchief": "#D94848", "hood": "#6C4CF5", "party": "#E0457F", "wizard": "#4E32C9",
    "sneakers": "#F4F1EA", "hightops": "#D94848", "boots": "#6B4A2E", "ankleboots": "#3A2A22", "wellies": "#3BA55D", "hiking": "#8C5A34", "loafers": "#5A3A22", "flats": "#B23A48", "heels": "#5B3A52", "sandals": "#A8703C", "clogs": "#F7F7F2", "slippers": "#8E5BD0",
    "backpack": "#F0642E", "shoulder": "#A8703C", "tote": "#F0EBDD", "postbag": "#F2B62E", "handbag": "#B23A48", "briefcase": "#5A3A22", "basket": "#C99A5A", "toolbelt": "#8C5A34", "beltbag": "#6C4CF5", "aviator": "#C9A24A", "sun": "#2A2A30"}
def lift_off(B, m, gap, it=6, only=None):
    """Cloth with few triangles cuts corners: every face whose corners, edges or middle come closer to the skin than `gap` is moved out: on the head away from its middle, on the neck straight outwards, on the shoulders upwards."""
    def need(p):
        q = p - B.SC; l = np.linalg.norm(q)
        if p[1] > CHIN + .10 or p[1] > CHIN - .04 and q[2] < -.05:
            return q / l, B.radius(math.atan2(q[0], q[2]), math.acos(max(-1, min(1, q[1] / l)))) + gap - l
        if p[1] > 5.04:
            d = unit(V3(p[0], 0, p[2] + .01)); h = B.tree(("head", "neck", "torso"))[0].ray_cast(Vector(V3(0, p[1], -.01) + d * 1.1), Vector(-d), 1.1); return d, (1.1 - h[3] + gap - math.hypot(p[0], p[2] + .01)) if h[0] is not None else -1
        a, n, d, _ = B.near(p, ("neck", "torso", "armL", "armR")); return n, gap - d
    for _ in range(it):
        D = {}
        for f in m.f:
            P = [m.v[i] for i in f]; c = np.mean(P, axis=0)
            for p in [c, *P, *[(P[i - 1] + P[i]) / 2 for i in range(len(P))]]:
                if only and not only(p): continue
                n, x = need(p)
                if x > .001:
                    for i in f:
                        if x > np.linalg.norm(D.get(i, V3(0, 0, 0))): D[i] = n * min(x, .04)
        if not D: break
        for i, v in D.items(): m.v[i] = m.v[i] + v
    return m
_TOP = {}
def trunk(m):
    """A top without its sleeves; the sleeve cloth beside the armhole stays, because straps run over it."""
    k = [i for i, a in enumerate(m.a) if a[2][:3] != "arm" or max(abs(m.v[j][0]) for j in m.f[i]) < SH[0] + .10]; m.f, m.a = [m.f[i] for i in k], [m.a[i] for i in k]; return m
def over(B, q, m, gap, least=-1.0, top=5.02, it=8):
    """What lies on a top (straps, belts, the hem of a scarf) stays outside the shirt of the same level: from afar a shirt has few corners and is wider.
    least: only faces whose corners all stand off the skin that far (the inner side of a strap may stay under the cloth)."""
    if q not in _TOP:
        import clothes; _TOP[q] = trunk(clothes.shirt(B, q)[0]).bvh()
    t = _TOP[q]
    def need(p):
        if not 2.9 < p[1] < top: return None
        a, n, d, _ = B.near(p, ("torso", "neck"))
        if not least < d < .28: return None
        h = t.ray_cast(Vector(a + n * .30), Vector(-n), .33); return (n, .30 - h[3] + gap - d) if h[0] is not None else None
    for _ in range(it):
        D, K = {}, [need(p) for p in m.v]
        for f in m.f:
            if least > 0 and any(K[i] is None for i in f): continue
            P = [m.v[i] for i in f]
            for x in [need(np.mean(P, axis=0))] + [K[i] for i in f] + [need((P[i - 1] + P[i]) / 2) for i in range(len(P))]:
                if x and x[1] > .001:
                    for i in f:
                        if x[1] > np.linalg.norm(D.get(i, V3(0, 0, 0))): D[i] = x[0] * min(x[1], .04)
        if not D: break
        for i, v in D.items(): m.v[i] = m.v[i] + v
    return m
_FULL = {}
def worn(B, q, names):
    """The tops as the app has them (clothes_tops.py); without that file the example shirt."""
    import clothes; R = []
    try:
        import clothes_tops
        if any(":" in n for n in names): import clothes_outer
    except Exception as e: print("  clothes_tops.py cannot be used:", repr(e)[:120])
    for n in names:
        try: R.append((n, clothes.PARTS[n if ":" in n else "top:" + n](B, q)[0]))
        except Exception as e: print("  " + n, "cannot be used:", repr(e)[:120])
    return R or [("shirt", clothes.shirt(B, q)[0])]
BODIES = [{}, dict(fem=1), dict(masc=1, heavy=.9), dict(fem=1, elder=1), dict(masc=1), dict(kid=1, masc=.1)]
def above(B, q, m, gap, low=4.35, it=7, most=.080):
    """The back and the shoulders of a scarf stay outside shirt, jumper and blouse, sleeves and all, on every kind of body (a shirt and a scarf hang on different bones and
    move a little against each other when the body changes): where a point of the cloth below comes through, the face over it is lifted off the skin."""
    if q not in _FULL:
        _FULL[q] = [[] for _ in BODIES]
        for _, S in worn(B, q, ("shirt", "sweater", "cable", "blouse", "jacket:coat", "jacket:blazer", "jacket:denim") if q < 2 else ("shirt", "sweater")):
            X = {}      # points of the cloth as (corners of the face, their shares), so that they can be followed on every body
            for f, at in zip(S.f, S.a):
                c = np.mean([S.v[i] for i in f], axis=0)
                if at[2] == "under" or not (low < c[1] < 5.02 and c[2] < .10): continue
                X[tuple(sorted(f))] = (f, np.full(len(f), 1 / len(f)))
                for a in f: X[(a,)] = ([a], np.ones(1))
                if q: X.update({(min(a, b), max(a, b)): ([a, b], np.full(2, .5)) for a, b in zip(f, f[1:] + f[:1])})
            P0 = np.array(S.v); N = [B.near((P0[list(f)] * w[:, None]).sum(axis=0), ("torso", "neck", "armL", "armR"))[1] for f, w in X.values()]
            for k, mix in enumerate(BODIES): V = B.shaped(P0, S.w, mix, "oval"); _FULL[q][k] += [((V[list(f)] * w[:, None]).sum(axis=0), n) for (f, w), n in zip(X.values(), N)]
    M = np.zeros((len(m.v), 3)); P0 = np.array(m.v)
    for _ in range(it):
        D = {}
        for mix, L in zip(BODIES, _FULL[q]):
            c = Mesh(); c.v = list(B.shaped(P0 + M, m.w, mix, "oval")); c.w, c.f, c.a = m.w, m.f, m.a; t = c.bvh(); TR = [f for f, _ in c.tris()]
            for p, n in L:      # the nearest place of the scarf, measured straight away from the scarf; beside its hem nothing is moved
                h = t.find_nearest(Vector(p), .09)
                if h[0] is None: continue
                a, d = np.array(h[0]), np.array(h[1]); d = d if np.dot(d, n) >= 0 else -d; k = float(np.dot(a - p, d)); g = gap + .015 * smooth(.28, .42, abs(p[0]))      # more room on the shoulders: they rise when the arms swing
                if k >= g or abs(k) < .75 * h[3] and h[3] > .004: continue
                x = min(g - k, .04)
                for i in TR[h[2]]:
                    if x > np.linalg.norm(D.get(i, V3(0, 0, 0))): D[i] = d * x
        if not D: break
        for i, v in D.items(): M[i] += v; M[i] *= min(1, most / max(1e-9, np.linalg.norm(M[i])))
    m.v = [p for p in P0 + M]; return m
def clear(B, q, P, gap, it=6):
    """The middle line of a strap led round the shirt: every point and every half way stays `gap` outside it."""
    if q not in _TOP: over(B, q, Mesh(), 0)
    t = _TOP[q]; P = [np.array(p) for p in P]
    def need(p):
        a, n, d, _ = B.near(p, ("torso", "neck")); h = t.ray_cast(Vector(a + n * .30), Vector(-n), .33) if -.05 < d < .28 else (None,); return n * max(0, .30 - h[3] + gap - d) if h[0] is not None else V3(0, 0, 0)
    for _ in range(it):
        A = [need(p) for p in P]; M = [need((a + b) / 2) for a, b in zip(P, P[1:])]
        for i in range(1, len(P) - 1): P[i] = P[i] + max((A[i], M[i - 1], M[i]), key=np.linalg.norm)
    return P
def seat(B):
    """fit.py measures the lowest points of a hat, which are the brim or the hem of a scarf. Here: the gap where the hat sits (its seat line) on every head."""
    import fit
    for n in sorted(SEATS):
        e = fit.lv(fit.H_[n]); P0 = e["P"]; pts = [B.on_head(TAU * k / 12, SEATS[n](TAU * k / 12), .012) for k in range(12)]; near = np.array([np.argsort(np.linalg.norm(P0 - p, axis=1))[:3] for p in pts]); G = []
        for who, mix in fit.AGES.items():
            for face in fit.head.FACE_SHAPES: sk = fit.tree(fit.face_pts(mix, face, [("ears:flat", 1)]), fit.tri_h + fit.tri_ear); d = fit.sd(sk, fit.shift(e, mix, face)[near.ravel()]).reshape(12, 3).min(axis=1); G.append((float(np.median(d)), float(d.max()), f"{who}, {face}"))
        a, b = max(G), max(G, key=lambda g: g[1]); print(f"seat {n:14s} worst median gap {a[0]:.3f} ({a[2]})   worst single place {b[1]:.3f} ({b[2]})   heads over .115: {sum(g[0] > .115 for g in G)} of {len(G)}", flush=True)
def holes(B, want, qs=(0, 1), over_=("shirt", "tee", "sweater", "cable", "blouse", "turtle", "chef", "dress")):
    """Where the shirt is seen in front of a scarf or a hood that should lie over it: rays from behind and from the sides, on every kind of body. One line per spot."""
    made = {}
    for n in want:
        for q, top, S in [(q, t, S) for q in qs for t, S in worn(B, q, over_)]:
            H = made[(n, q)] if (n, q) in made else made.setdefault((n, q), PARTS[n](B, q)[0]); tot = 0; keep = [i for i, a in enumerate(S.a) if a[2] != "under"]; S.f, S.a = [S.f[i] for i in keep], [S.a[i] for i in keep]
            for k, mix in enumerate(BODIES):
                A, C = Mesh(), Mesh(); A.v, A.w, A.f, A.a = list(B.shaped(np.array(H.v), H.w, mix, "oval")), H.w, H.f, H.a; C.v, C.w, C.f, C.a = list(B.shaped(np.array(S.v), S.w, mix, "oval")), S.w, S.f, S.a; a, c = A.bvh(), C.bvh(); TC, TA = [f for f, _ in C.tris()], [f for f, _ in A.tris()]; spots = []
                for az in (0, 100, 150, 180, 210, 260):
                    r = math.radians(az); d = V3(math.sin(r) * .985, .17, math.cos(r) * .985); x = unit(np.cross(V3(0, 1, 0), d)); y = np.cross(d, x)
                    for i in range(-50, 51):
                        for j in range(-45, 25):
                            o = V3(0, 4.92, 0) + x * i * .012 + y * j * .012 + d * 2; h, g = a.ray_cast(Vector(o), Vector(-d)), c.ray_cast(Vector(o), Vector(-d))
                            if h[0] is None or g[0] is None or not .0005 < h[3] - g[3] < .10 or np.dot(np.array(h[1]), d) < .1: continue
                            p = np.array(g[0]); e = h[3] - g[3]; t = next((t for t in spots if np.linalg.norm(t[0] - p) < .06), None)
                            if t: t[1] += 1; t[2] = max(t[2], e)
                            else: spots.append([p, 1, e, tuple(np.round(np.array(g[1]), 2)), tuple(np.round(np.array(h[1]), 2)), az, tuple(np.round(np.mean([H.v[z] for z in TA[h[2]]], axis=0), 2)), h[2]])
                tot += sum(t[1] for t in spots)
                for t in sorted(spots, key=lambda t: -t[1])[:3]:
                    if t[1] > 3: print(f"holes {n} level {q} over {top} body {k}: {t[1]:4d} rays, {t[2]:.3f} deep, at {np.round(t[0], 2)}, seen from {t[5]}, shirt faces {t[3]}, scarf {t[4]} at {t[6]}", flush=True)
            print(f"holes {n} level {q} over {top}: {tot} rays of {6 * 6 * 101 * 70}", flush=True)
def through(B, want):
    """Where hair comes through a hat (fit.py says only how much): the worst head of every pair, its worst points by angle round the head and from the crown, in degrees."""
    import fit
    for n in [w for w in want if w.startswith("hat:")]:
        for s in [w for w in want if w.startswith("style:")]:
            best = (0,)
            for who, mix in fit.AGES.items():
                c = fit.warp(mix)(B.SC[None])[0]
                for face in fit.head.FACE_SHAPES:
                    h = fit.lv(fit.H_[n]); M = fit.shell(fit.tree(fit.shift(h, mix, face), h["I"]), c); e = fit.lv(fit.H_[s]); keep = np.zeros(e["n"], bool); keep[e["I"][~e["updo"]].ravel()] = True
                    P = fit.shift(e, mix, face, fit.press(e["P"], h.get("limit")))[keep]; o = fit.over(M, P, c); sh = float((o > .010).mean())
                    if sh > best[0]: best = (sh, who, face, o, P, c, int(keep.sum()))
            if best[0] == 0: print("through", n, s, "nothing"); continue
            sh, who, face, o, P, c, k = best; t, ph, _ = fit.polar(P, c); i = np.argsort(-o)[:14]; print("through", n, s, f"{sh:.3f} of {k} points, {who}, {face}:", " ".join(f"{o[j]:.3f}@{int(round(((t[j] + .5) % 1 - .5) * 360))}/{int(math.degrees(ph[j]))}" for j in i), flush=True)
SEATS = {}
def check(B, want):
    """Numbers of parts: triangles of the four levels against the budget; pieces whose faces look inwards (their normals would be lit wrongly); creases."""
    import importlib; [importlib.import_module(f[:-3]) for f in sorted(os.listdir(HERE)) if f.endswith(".py") and f.startswith("clothes_")]; import clothes; ALL = {**clothes.PARTS, **PARTS}
    for id in [n for n in ALL if any(n.startswith(w) for w in want)]:
        T_, bad = [], []
        for q in range(4):
            m, kw = ALL[id](B, q); T_.append(count(m)); t = m.bvh()
            if id[:6] == "shoes:": import clothes_shoes; x = clothes_shoes.poke(B, q, m); bad += [f"L{q}: {x[0]} points {x[1]} through the jeans"] if x[0] else []
            for F in pieces(m):
                g, b = votes(m, [m.f[k] for k in F], t)
                if b > g * .55 and len(F) > 3: bad.append(f"L{q}:{m.a[F[0]][0]} {len(F)}f {b / max(g + b, 1e-9):.2f} at " + ",".join(f"{x:.2f}" for x in np.mean([m.v[i] for k in F for i in m.f[k]], axis=0)))
        b = BUDGET[id.split(":")[0]]; print(id, "/".join(map(str, T_)), "OVER" if any(x > y for x, y in zip(T_, b)) else "", *[x for x in bad if "jeans" in x], *[x for x in bad if "jeans" not in x][:6], sep="  ", flush=True)
def tops(B, want, levels, kinds=("top", "jacket"), y1=4.70, out=0.0):
    """How the straps and belts lie on every top and jacket: share of the outer faces that is under the cloth, how deep, how far they stand off it (below the hood, y1). out: as if the app moved every point of the bag outwards along its normal."""
    import importlib, traceback, clothes
    for f in sorted(os.listdir(HERE)):
        if f.endswith(".py") and f.startswith("clothes_"):
            try: importlib.import_module(f[:-3])
            except Exception as e: print("cannot load", f, repr(e)[:120])
    ALL = {**clothes.PARTS, **PARTS}; gs = [n for n in ALL if n.split(":")[0] in kinds and n != "jacket:halfapron"]
    for q in levels:
        S = {}
        for w in want:
            m = ALL[w](B, q)[0]; L = []; m.v = [p + n * out for p, n in zip(m.v, m.normals())] if out else m.v
            for k, f in enumerate(m.f):
                c = np.mean([m.v[i] for i in f], axis=0)
                if not up(3.1) < c[1] < up(y1): continue
                a, n, d, _ = B.near(c, ("torso", "neck")); fn = np.cross(m.v[f[1]] - m.v[f[0]], m.v[f[2]] - m.v[f[0]]); ar = np.linalg.norm(fn)
                if ar > 1e-9 and np.dot(fn / ar, n) > .6 and .03 < d < .20: L.append((a, n, d, ar))
            S[w] = L
        for g in gs:
            try: m = ALL[g](B, q)[0]
            except Exception as e: print("cannot make", g, repr(e)[:120]); continue
            t = trunk(m).bvh(); row = []
            for w, L in S.items():
                D = []
                for a, n, d, ar in L:
                    h = t.ray_cast(Vector(a + n * .40), Vector(-n), .42)
                    if h[0] is not None: D.append((.40 - h[3] - d, ar))
                if not D: row.append(f"{w[4:]} -"); continue
                x = np.array(D); under = x[:, 0] > 0; row.append(f"{w[4:]} {100 * x[under, 1].sum() / x[:, 1].sum():.0f}% {max(0, np.percentile(x[:, 0], 95)):.3f} off {max(0, -np.median(x[:, 0])):.3f}")
            print(f"L{q} {g:20s}", " | ".join(row), flush=True)
def tucked(B, m, d):
    """What figure.js would add to the points of a hijab or a hood worn with a jacket: from the shoulders down it goes inside the collar."""
    return np.array([-B.near(p, ("neck", "torso", "armL", "armR"))[1] * d * smooth(5.16, 5.02, p[1]) if p[1] < 5.16 else V3(0, 0, 0) for p in m.v])
def look(B, name, want, opt):
    """A sheet of pictures: one row per part, one column per person and direction. Hair is drawn as one closed shape, pressed into the hat as the app does it.
    out=.05: bags as if the app moved them outwards over a jacket. tuck=.08: hijab and hood as if the app put them inside the collar of a jacket."""
    import bpy, importlib, colorsys; from mathutils import Matrix
    for f in sorted(os.listdir(HERE)):
        if f.endswith(".py") and f[:-3].split("_")[0] in ("clothes", "hair") + (("clips",) if "pose" in opt else ()): importlib.import_module(f[:-3])
    import hair, clothes; ALL = {**hair.PARTS, **clothes.PARTS, **PARTS}; made = {}; q = int(opt.get("q", 0)); lin = lambda h: np.array([(lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)]); lum = lambda c: float(np.dot(c, (.3, .59, .11))); hx = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); to = lambda c: "#" + "".join(f"{int(round(max(0, min(1, x)) * 255)):02x}" for x in c)
    def part_(n, q=q):
        if (n, q) not in made: made[(n, q)] = ALL[n](B, q)
        return made[(n, q)]
    near = opt.get("near", "head"); W_, H_ = {"head": (330, 360), "face": (420, 340), "feet": (420, 330), "body": (250, 560), "torso": (380, 460), "legs": (330, 520)}[near]; px = float(opt.get("px", 1)); W_, H_ = int(W_ * px), int(H_ * px); turns = [float(x) for x in opt.get("turn", "30").split(",")]; who = [(lambda n, _, t: (n, [float(x) for x in t.split("/")] if t else turns))(*w.partition("@")) for w in opt.get("who", "woman,man").split(",")]; rows = [w.split("+") for w in want]; extra = [x for x in opt.get("with", "").split("+") if x]; st = opt.get("hair", ""); up_deg = float(opt.get("up", 6)); poses = opt.get("pose", "").split(",")
    sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; sc.render.engine = "CYCLES"; sc.cycles.samples = int(opt.get("spp", 12)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y = W_, H_; wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes["Background"].inputs[0].default_value = (*lin("#a9bccb"), 1); wd.node_tree.nodes["Background"].inputs[1].default_value = .75
    sun = bpy.data.lights.new("s", "SUN"); sun.energy = 3.0; sun.angle = .08; sun.color = (1, .94, .86); so = bpy.data.objects.new("s", sun); so.rotation_euler = (math.radians(48), 0, math.radians(40)); bpy.context.collection.objects.link(so); cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); bpy.context.collection.objects.link(co); sc.camera = co; mats = {}
    def mat(ro, me):
        k = (round(ro, 2), round(me, 2))
        if k not in mats: mt = bpy.data.materials.new(str(k)); mt.use_nodes = True; nt = mt.node_tree; bs = nt.nodes["Principled BSDF"]; at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "col"; nt.links.new(at.outputs[0], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = ro; bs.inputs["Metallic"].default_value = me; mats[k] = mt
        return mats[k]
    def draw(P, m, cols, sf, normals=None):
        me = bpy.data.meshes.new("p"); me.from_pydata([(p[0], -p[2], p[1]) for p in P], [], [list(f) for f in m.f]); ca = me.color_attributes.new("col", "FLOAT_COLOR", "CORNER"); buf = np.ones((len(me.loops), 4), "f4"); keys, li = {}, 0
        for i, (f, a) in enumerate(zip(m.f, m.a)):
            c = lin(cols.get(a[0], "#ff00ff")) * a[1]; buf[li:li + len(f), :3] = c; li += len(f); s = sf.get(a[0]) or SLOT[a[0]]; k = (s[1], s[2] if len(s) > 2 else SLOT[a[0]][2] if a[0] not in sf else 0)
            if k not in keys: keys[k] = len(me.materials); me.materials.append(mat(*k))
            me.polygons[i].material_index = keys[k]
        ca.data.foreach_set("color", buf.ravel()); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); ob = bpy.data.objects.new("p", me); bpy.context.collection.objects.link(ob); return ob
    def pressed(P, L):
        d = P - B.SC; R = np.maximum(np.linalg.norm(d, axis=1), 1e-6); ph = np.arccos(np.clip(d[:, 1] / R, -1, 1)); a = (np.arctan2(d[:, 0], d[:, 2]) / TAU % 1) * L["t"]; b = np.clip(ph / L["max"] * (L["p"] - 1), 0, L["p"] - 1.001); i, j = np.floor(a).astype(int) % L["t"], np.floor(b).astype(int); u, v = a - np.floor(a), b - j; k = (i + 1) % L["t"]; r = np.array(L["r"]).reshape(L["p"], L["t"]); mm = (r[j, i] * (1 - u) + r[j, k] * u) * (1 - v) + (r[j + 1, i] * (1 - u) + r[j + 1, k] * u) * v; return B.SC + d * np.where((R > mm) & (ph <= L["max"]), (mm - .012 * (1 - mm / R)) / R, 1)[:, None]
    def posed(P, Wt, mix, spec):
        import rig, clips; n, t = (spec.split("@") + ["0"])[:2]; L, hp, e = rig.solve(clips.CLIPS[n]["fn"](float(t))); JJ = B.joints(mix); G, X = {"root": np.eye(3)}, {"root": V3(0, 0, 0)}
        for b in BONES[1:]: p = PARENT[b]; X[b] = X[p] + G[p] @ (JJ[b] - JJ[p]) + (hp if b == "hips" else 0); G[b] = G[p] @ L.get(b, np.eye(3))
        out = np.zeros_like(P); [np.add(out, Wt[:, i:i + 1] * ((P - JJ[b]) @ G[b].T + X[b]), out=out) for i, b in enumerate(BONES)]; return out
    sheet = np.ones((H_ * len(rows), W_ * sum(len(t) for _, t in who) * len(poses), 4), "f4"); tmp = os.path.join(OUT, "_v.png"); os.makedirs(OUT, exist_ok=True)
    for ri, row in enumerate(rows):
        ci = 0
        for w, turns in who:
            skin, hc, style_, face = LOOKS[w]; mix = WHO[w]; style_ = st or style_; ps = row + extra; hide, noears = set(), False
            for n in ps: mt = part_(n)[1].get("meta", {}); hide |= set(mt.get("hide", ())); noears |= bool(mt.get("noears"))
            for spec in poses:
                obs = []; b = B.as_mesh([z for z in ZONES if z not in hide]); SUIT = ("collar", "chest", "belly", "hips", "uparmA", "uparmB", "forearmA", "thighA", "thighB"); zn = [z for z in B.zone if z not in hide]; rg = [r for r, z in zip(B.reg, B.zone) if z not in hide]; cols = {**PAL, "skin": skin, "hair": hc}
                b.a = [("bottom" if z[:5] in ("thigh", "shinA") or z == "hips" else "top", 1, r) if z in SUIT else ("eye" if B.slot[f[0]] == "eye" and np.linalg.norm(np.array(B.V[list(f)].mean(axis=0))[:2] - (math.copysign(.126, B.V[f[0]][0]), 5.59)) > .030 else "black" if B.slot[f[0]] == "eye" else "skin", 1.0, r) for f, z, r in zip(b.f, zn, rg)]
                b.f, b.a = zip(*[(f, a) for f, a in zip(b.f, b.a) if a[2] != "ear" or (not noears and B.near(B.V[list(f)].mean(axis=0), ("head",))[2] > .006)])
                V_ = lambda P, Wt: (lambda X: posed(X, np.asarray(Wt), mix, spec) if spec else X)(B.shaped(P, Wt, mix, face)); obs.append(draw(V_(b.v, b.w), b, cols, {})); lim = next((part_(n)[1]["meta"].get("limit") for n in ps if n.startswith("hat:")), None)
                for n in ps + (["style:" + style_] if near in ("head", "face", "body", "torso") and style_ != "none" and not any(n in ("hat:hijab", "hat:turban") for n in ps) else []):
                    sty = n.startswith("style:"); m, kw = part_(n, 2 if sty else q); own = OWN.get(n.split(":")[1], "#8A6A5A"); c2 = dict(cols); s = n.split(":")[0]; key = {"hat": "hat", "glasses": "frame", "shoes": "shoes", "bag": "bag"}.get(s)
                    if key: c2[key] = own if n != "glasses:round" else cols["frame"]; o = hx(own); c2[key + "2"] = to(o * (.78 if key != "bag" else .75)) if lum(o) > .6 or key == "bag" else to(o + (1 - o) * (.3 if key == "hat" else .18))
                    if key == "shoes": c2["sole"] = "#4A3428" if n.split(":")[1] in ("loafers", "ankleboots", "boots", "heels") else to(hx(own) * .6) if n.split(":")[1] in ("wellies", "flats", "slippers") else cols["sole"]
                    if key == "frame" and own == "#8A6A5A": c2["frame"] = cols["frame"]
                    P = np.array(m.v) + (m.normals() * float(opt["out"]) if s == "bag" and "out" in opt else tucked(B, m, float(opt["tuck"])) if n in ("hat:hijab", "hat:hood") and "tuck" in opt else 0); P = pressed(P, lim) if sty and lim else P; f = [i for i, a in enumerate(m.a) if not (sty and lim and a[2] == "updo") and not ("tuck" in opt and a[2] == "under" and s == "hat") and not (s == "shoes" and a[2][:3] == "leg" and any("leg" in part_(o)[1].get("meta", {}).get("covers", ()) for o in ps if o[:6] == "bottom"))]; mm = Mesh(); mm.f = [m.f[i] for i in f]; mm.a = [m.a[i] for i in f]; obs.append(draw(V_(P, m.w), mm, c2, kw.get("meta", {}).get("mats", {})))
                hd = V_(np.array([B.SC]), [W(head=1)])[0]; tgt, dist, wide = {"head": (hd + V3(0, .03 + float(opt.get("lift", 0)), .02), 6.0, 1.62), "face": (hd + V3(0, -.05, .1), 5.0, .95), "feet": (V3(0, .36, .16), 6.0, 1.45), "legs": (V3(0, 1.0, .0), 9.0, 2.6), "body": (V3(0, hd[1] * .52, 0), 16.0, hd[1] * 1.16), "torso": (V3(0, hd[1] * .68, 0), 10.0, 3.3)}[near]; wide *= float(opt.get("zoom", 1)); cam.angle = 2 * math.atan(max(1, W_ / H_) * wide / 2 / dist)
                for tr in turns:
                    r, el = math.radians(tr), math.radians(up_deg); d = V3(math.sin(r) * math.cos(el), math.sin(el), math.cos(r) * math.cos(el)); e = tgt + d * dist; x = unit(np.cross(V3(0, 1, 0), d)); y = np.cross(d, x); Bx = lambda v: (v[0], -v[2], v[1]); co.matrix_world = Matrix([[Bx(x)[i], Bx(y)[i], Bx(d)[i], Bx(e)[i]] for i in range(3)] + [[0, 0, 0, 1]]); so.rotation_euler = (math.radians(50), 0, math.radians(38) + (r if opt.get("sun") == "cam" else 0))
                    sc.render.filepath = tmp; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(tmp); a = np.empty(W_ * H_ * 4, "f4"); im.pixels.foreach_get(a); bpy.data.images.remove(im); y0 = H_ * (len(rows) - 1 - ri); a = a.reshape(H_, W_, 4); a[:, 0] = a[0] = 1; sheet[y0:y0 + H_, ci * W_:(ci + 1) * W_] = a; ci += 1
                for o in obs: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        print("+".join(row), " ".join(f"{count(part_(n)[0])}" for n in row), flush=True)
    os.remove(tmp); sheet[..., 3] = 1; im = bpy.data.images.new("o", sheet.shape[1], sheet.shape[0]); im.pixels.foreach_set(sheet.ravel()); im.filepath_raw = os.path.join(OUT, f"view-{name}.png"); im.file_format = "PNG"; im.save(); print("picture view-" + name, sheet.shape)
if __name__ == "__main__":
    import base, time
    a = sys.argv[sys.argv.index("--") + 1:]; t0 = time.time(); B = base.load(); opt = dict(x.split("=", 1) for x in a[1:] if "=" in x); rest = [x for x in a[1:] if "=" not in x]
    if a[0] == "look":      # several sheets in one job: look NAME parts options then NAME parts options …
        for g in " ".join(a[1:]).split(" then "): g = g.split(); look(B, *(lambda r: (r[0], r[1].split(",")))([x for x in g if "=" not in x]), dict(x.split("=", 1) for x in g if "=" in x))
    if a[0] == "seat": import headgear_all as me; [me.PARTS[n](B, 1) for n in me.PARTS if n.startswith("hat:")]; me.seat(B)
    if a[0] == "holes": holes(B, rest[0].split(","), [int(x) for x in rest[1].split(",")] if len(rest) > 1 else (0, 1))
    if a[0] == "through": through(B, rest)
    if a[0] == "check": check(B, rest[0].split(","))
    if a[0] == "tops": tops(B, rest[0].split(","), [int(x) for x in rest[1].split(",")], *[r.split(",") for r in rest[2:]], out=float(opt.get("out", 0)))
    print("time", round(time.time() - t0, 1))
