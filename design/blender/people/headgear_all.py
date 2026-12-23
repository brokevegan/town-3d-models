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
def press_map(B, inner, line, below=.022, grow=.30, gap=.010, nt=32, np_=20, most=2.3):
    """How far from the middle of the skull hair may reach (figure.js `press`): inside the hat up to its cloth, at the rim close to
    the skin, and under the rim it comes out thin and opens gently, so no hard ring of hair stands under the hat."""
    tr = inner.bvh(); R = np.zeros((np_, nt))
    for i in range(nt):
        a = TAU * i / nt; edge_ = B.ph_of(a, line(a))
        for j in range(np_):
            ph = most * j / (np_ - 1); d = V3(math.sin(ph) * math.sin(a), math.cos(ph), math.sin(ph) * math.cos(a)); h = tr.ray_cast(Vector(B.SC + d * .15), Vector(d)); skin = B.radius(a, ph); out = skin + below + grow * max(0, ph - edge_)
            R[j, i] = min(h[3] + .15 - gap, out if ph > edge_ else 9) if h[0] is not None else out if ph > edge_ - .1 else 9
    return dict(t=nt, p=np_, max=most, r=[round(float(x), 3) for x in R.ravel()])
def hat(*names):
    def deco(fn):
        for n in names:
            def go(B, q, n=n):
                m, o = fn(B, min(q, 1), n); o = dict(o); inner, line, meta, soft = o.pop("inner"), o.pop("line"), dict(o.pop("meta", {})), o.pop("press", {}); b = BUDGET["hat"][q]
                if q < 2 and count(m) > b: print(f"  hat:{n} level {q}: {count(m)} triangles, budget {b}")
                if q: m = slim(m, b)
                return m, dict(uv=o.pop("uv", hat_uv2(B)), noao=q > 1, meta=dict(limit=press_map(B, inner, line, **soft), **meta), **o)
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
rim_off = lambda front=.013, side=.030: (lambda t: lerp(front, side, smooth(.45, 1.0, abs(tw(t)))))

# ---------- knitted ----------
@hat("beanie", "bobble")
def knitted(B, q, id):
    """A ribbed hat with a turned-up cuff that covers the tops of the ears; the bobble hat has a zigzag band and a pompom."""
    ln = edge(.705, .560, .37); n = [36, 22][q]; T = round_(n); ear = lambda t: gauss(abs(tw(t)) - 1.62, .42); ro = rim_off(.012, .026); bob = id == "bobble"; high = .185
    slack = lambda t, s: lerp(.066 if bob else .056, ro(t) + .008, smooth(.60, 1.0, s)) + .012 * ear(t) * smooth(.7, 1, s) + (.040 if bob else .070) * gauss(s - .34, .27) * (.55 - .45 * math.cos(t)) + (.010 * math.sin(t * 5 + 1.0) + .006 * math.sin(t * 9)) * gauss(s - .42, .22) - .016 * gauss(s, .12)
    m = Mesh(); cloth(m, B, T, ln, slack, [.12, .26, .42, .58, .72, .86, 1.0] if not q else [.2, .45, .72, 1.0]); inner = m.copy()
    prof = [(.30, .004), (0, .000), (-.016, .010), (-.010, .028), (.06, .038), (.45, .043), (.88, .040), (1.0, .030), (.98, .012)] if not q else [(.2, .002), (-.012, .008), (.05, .038), (.95, .038), (.98, .012)]
    R = [m.ring([B.on_head(t, ln(t) + high * k, ro(t) + .016 * ear(t) + d + .004 * math.sin(3 * t + 1) * (k > .3)) for t in T], "head") for k, d in prof]
    for a, b in zip(R, R[1:]): m.bridge(a, b, slot="hat", reg="cuff", tone=.97)
    if bob:
        z = [m.ring([B.at_ph(t, B.ph_of(t, ln(t)) * (s + (.020 if i % 2 else -.020)), slack(t, s) + .006) for i, t in enumerate(T)], "head") for s in (.55, .62)]; m.bridge(z[1], z[0], slot="cream", reg="", tone=1.0)
        c = B.at_ph(pi, .10, .150); r = np.random.default_rng(3); k, l = [(14, 8), (8, 5)][q]; g = Mesh(); ball(c, .118, k, l, m=g, w="head", slot="cream", reg="flat"); g.v = [c + (p - c) * (1 + .16 * (r.random() - .5)) for p in g.v]; m.add(g)
        if not q:      # single tufts break the outline
            for i in range(26): d = unit(r.normal(size=3)); s = unit(np.cross(d, r.normal(size=3))); u = np.cross(d, s); g = m.ring([c + d * .100 + (s * math.cos(a) + u * math.sin(a)) * .026 for a in (0, 2.1, 4.2)], "head"); x = m.vert(c + d * (.132 + .016 * r.random()), "head"); [m.face((g[j], g[(j + 1) % 3], x), slot="cream", reg="flat") for j in range(3)]
    return m, dict(inner=inner, line=ln, meta=dict(mats={"hat": ["rib", .94], "cream": ["fleece" if bob else "rib", .95]}))

# ---------- caps with a peak ----------
def seams(k, n, t0=0.0, w=.016):
    """Directions of k seams (each a narrow column) with n columns of cloth between them."""
    return sorted(tw(t0 + TAU * (i + x) / k) for i in range(k) for x in [-w * k / TAU, w * k / TAU] + [(j + 1) / (n + 1) for j in range(n)])
def visor(m, S, t1, long, wide, drop, bend, nu, nv, slot="hat", under=None, thick=.016, back=False, lift=0.0, stitch=None):
    """A peak: from the seat line between -t1 and t1 outwards; long, wide: how far it reaches, drop: how much it falls, bend: how much it is rolled round the face."""
    k = -1 if back else 1; t0 = pi if back else 0; c = S.on(t0); n = 2 * nu + 1; U = np.linspace(-1, 1, n)
    def P(u, v, h): f = u * pi / 2 * .97; a = S.at(t0 + k * u * t1, 1, lift, -.006); o = c + S.X * wide * math.sin(f) * (1 - .10 * math.cos(f) ** 2) + S.F * k * (long - (long + abs(np.dot(a - c, S.F)) * .55) * (1 - math.cos(f) ** .62)) + S.U * (lift - drop - bend * math.sin(f) ** 2); p = a + (o - a) * v; return p + S.U * (h + .020 * math.sin(v * pi) * math.cos(f))
    V = np.linspace(0, 1, nv + 1); top = [m.ring([P(u, v, 0) for u in U], "head") for v in V]; e = m.ring([P(u, 1.012, -thick * .5) for u in U], "head"); bot = [m.ring([P(u, v, -thick) for u in U], "head") for v in V[::-1][: nv + 1 if nv > 1 else 2]]
    for i, (a, b) in enumerate(zip(top, top[1:])): m.bridge(b, a, closed=False, slot=slot, reg="flat", tone=(stitch or {}).get(i, 1.0))
    m.bridge(e, top[-1], closed=False, slot=slot, reg="flat", tone=.9); m.bridge(bot[0], e, closed=False, slot=under or slot, reg="flat", tone=.85)
    for a, b in zip(bot, bot[1:]): m.bridge(b, a, closed=False, slot=under or slot, reg="flat", tone=.8)
def star(m, c, n, up_, r, slot, k=5, inner=.45, h=.010, turn_=0.0):
    """A small raised star (k points) or sun lying on a surface."""
    x = unit(np.cross(up_, n)); y = np.cross(n, x); q = m.ring([c + (x * math.sin(a) + y * math.cos(a)) * r * (1 if i % 2 == 0 else inner) for i, a in enumerate(turn_ + pi * i / k for i in range(2 * k))], "head"); v = m.vert(c + n * h, "head"); [m.face((q[i], q[(i + 1) % (2 * k)], v), slot=slot, reg="flat") for i in range(2 * k)]
def disc(m, c, n, up_, r, slot, k=10, h=.006, reg="flat"):
    """A small round badge with an edge."""
    x = unit(np.cross(up_, n)); y = np.cross(n, x); R = [m.ring([c + (x * math.sin(a) + y * math.cos(a)) * r * s + n * z for a in round_(k)], "head") for s, z in ((1, 0), (.96, h))]; m.bridge(R[1], R[0], slot=slot, reg=reg); m.cap(R[1], slot=slot, reg=reg)
def on_mesh(m, a, b):
    """Where the line from a to b meets the mesh, and the direction that faces a."""
    h = m.bvh().ray_cast(Vector(a), Vector(unit(b - a))); n = np.array(h[1]); return np.array(h[0]), n if np.dot(n, a - b) > 0 else -n
@hat("cap", "capback")
def cap_(B, q, id):
    """A six-panel cotton cap with felled seams, a button, eyelets, a sweatband and a stitched, rolled peak. Backwards: with the gap and its strap on the forehead."""
    bk = id == "capback"; ln = edge(.735, .625, .47) if not bk else edge(.700, .630, .50); ro = rim_off(.013, .026); T = seams(6, [4, 2][q], 0) if not q else round_(20); f = (lambda t: tw(t + pi)) if bk else tw; m = Mesh()
    off = lambda t, s: lerp(.052, ro(t), smooth(.72, 1.0, s)) + .036 * gauss(f(t), .95) * gauss(s - .60, .28) + .010 * gauss(s - .5, .3) - .010 * gauss(s, .16)
    line_ = lambda t, s: .80 if not q and min(abs(tw(t - TAU * i / 6)) for i in range(6)) < .012 else .84 if s > .965 else 1.0
    hole = (lambda t, s: abs(tw(t)) < .50 and .66 + .22 * (tw(t) / .5) ** 2 < s < .925) if bk else None
    cloth(m, B, T, ln, off, [.10, .28, .46, .62, .76, .88, .95, 1.0] if not q else [.2, .45, .7, .92, 1.0], tone=line_, skip=hole); inner = Mesh(); cloth(inner, B, round_(24), ln, lambda t, s: off(t, s) - .004, [.2, .45, .7, .9, 1.0])
    g = [m.ring([B.on_head(t, ln(t) + y, ro(t) + d) for t in T], "head") for y, d in ((0, 0), (-.004, -.006), (.05, -.008))]; [m.bridge(a, b, slot="hat", reg="cuff", tone=.7) for a, b in zip(g, g[1:])]      # sweatband
    b0 = B.at_ph(0, .001, off(0, 0)); ball(b0 + V3(0, .004, 0), (.024, .013, .024), [10, 6][q], [5, 4][q], m=m, w="head", slot="hat", reg="flat")
    S = Seat(B, ln, ro); visor(m, S, 1.04, .285, .300, .050, .062, [6, 4][q], [4, 1][q], back=bk, stitch={1: .93, 3: .93})
    if not q:
        for i in range(6):
            t = tw(TAU * (i + .5) / 6); p, n = B.at_ph(t, B.ph_of(t, ln(t)) * .52, off(t, .52)), None; n = unit(p - B.SC); disc(m, p - n * .003, n, V3(0, 1, 0), .014, "hat", 6, .006); disc(m, p + n * .0035, n, V3(0, 1, 0), .007, "dark", 5, .001)
        if not bk: p, n = on_mesh(m, V3(0, 5.915, 1.2), V3(0, 5.90, 0)); disc(m, p, n, V3(0, 1, 0), .058, "cream", 16, .008); star(m, p + n * .008, n, V3(0, 1, 0), .046, "gold", 8, .55, .012)      # a little embroidered sun
    if bk:      # the strap with its slider
        P = [B.on_head(t, ln(t) + .022, ro(t) + .008) for t in np.linspace(-.56, .56, [10, 5][q])]; N = [unit((p - B.SC) * V3(1, 0, 1)) for p in P]; R = [m.ring([p - V3(0, .017, 0), p - V3(0, .017, 0) + n * .008, p + V3(0, .017, 0) + n * .008, p + V3(0, .017, 0)], "head") for p, n in zip(P, N)]; [m.bridge(a, b, slot="hat", reg="cuff", tone=.9) for a, b in zip(R, R[1:])]
        if not q: box(P[6] + N[6] * .010, (.030, .046, .012), .004, m=m, w="head", slot="metal", reg="flat", seg=1)
    return m, dict(inner=inner, line=ln, meta=dict(mats={"hat": ["twill", .88], "cream": ["cotton", .9]}))

# ---------- felt hats: a crown with creases, a ribbon, a brim ----------
def brimmed(m, S, T, wide, high, thick, slot="hat", rows=(0, .3, .65, 1), under=.8, reg="brim", edge_slot=None, keep=lambda x: 1 - .6 * x):
    """A brim: wide(t) outwards, high(t, x) over the seat line at x = 0 … 1 of its width."""
    up_ = [lambda t, x=x: (1, high(t, x), wide(t) * x, keep(x)) for x in rows]; dn_ = [lambda t, x=x: (1, high(t, x) - thick, wide(t) * x, keep(x)) for x in rows[::-1]]; e = lambda t: (1, high(t, 1) - thick / 2, wide(t) + thick * .5, keep(1)); k = len(rows)
    return turn(m, S, T, up_ + [e] + dn_, slot=[slot] * (k - 1) + [edge_slot or slot] * 2 + [slot] * (k - 1), reg=reg, tone=[1.0] * (k - 1) + [.92, .85] + [under] * (k - 1))
def ribbon_round(m, S, T, h0, h1, r0, r1, d=.007, slot="hat2", tone=1.0):
    """A band round the foot of a crown."""
    return turn(m, S, T, [(r0, h0, d - .012), (r0, h0, d), (r1, h1, d), (r1, h1, d - .012)], slot=slot, reg="cuff", tone=tone)
@hat("fedora")
def felt(B, q, id):
    """A felt hat: crown with a crease from front to back and two dents at the front, ribbon with a flat bow, brim turned up at the back and down in front."""
    ln = edge(.720, .632, .53); ro = rim_off(.014, .026); S = Seat(B, ln, ro); n = [36, 24][q]; T = round_(n); m = Mesh(); H = .375
    dent = lambda t, h: -.150 * gauss(abs(tw(t)) - .62, .26) * smooth(.12, .30, h) * smooth(.44, .30, h)
    side = lambda r, h, k=0: (lambda t: (r + dent(t, h), h * (1 + .07 * math.cos(t)) - .055 * k * gauss(math.sin(t) * r, .20) * (.62 + .38 * math.cos(t)), 0, 1 - smooth(0, .3, h)))
    prof = [side(1, 0), side(1.0, .06), side(.995, .12), side(.975, .20), side(.935, .27), side(.88, .325), side(.80, .362, .6), side(.66, .378, 1.15), side(.40, .375, 1.7), side(.16, .368, 1.9)] if not q else [side(1, 0), side(.995, .12), side(.94, .26), side(.82, .355, .6), side(.45, .375, 1.6)]
    k = len(prof) - 1; G = turn(m, S, T, prof, reg=["side"] * (5 if not q else 2) + ["top"] * (k - (5 if not q else 2)), close=(.262,)); B.lift(m, .030, ("head",)); inner = m.copy()
    turn(m, S, T, [(1, 0, 0), (1, -.004, -.007), (1, .06, -.010)], slot="dark", reg="cuff", tone=.8)
    ribbon_round(m, S, T, .004, .098, 1.0, .997)
    brimmed(m, S, T, lambda t: .185 + .012 * math.cos(2 * t), lambda t, x: x ** 1.4 * (.030 + .040 * abs(math.sin(t)) ** 2 - .085 * gauss(tw(t), .95) + .050 * gauss(tw(t - pi), .9)), .011, rows=(0, .35, .7, 1) if not q else (0, .5, 1), edge_slot="hat2")
    c = S.at(1.50, 1, .050, .012); nn = unit(c - S.o - S.U * np.dot(c - S.o, S.U)); x = np.cross(S.U, nn)      # the flat bow on the left side
    for a, b, w in ((-.055, .075, .036),) + (((-.012, .016, .046),) if not q else ()):
        P = [c + x * lerp(a, b, i / 3) - nn * .010 * (lerp(a, b, i / 3) / .07) ** 2 + nn * (.004 if w > .04 else 0) for i in range(4)]; R = [m.ring([p - S.U * w * (1 + .25 * abs(i - 1.5) * (w < .04)), p - S.U * w * .95 + nn * .010, p + S.U * w * .95 + nn * .010, p + S.U * w * (1 + .25 * abs(i - 1.5) * (w < .04))], "head") for i, p in enumerate(P)]; [m.bridge(u, v, slot="hat2", reg="cuff", tone=1.06) for u, v in zip(R, R[1:])]; m.cap(R[0], slot="hat2", reg="cuff"); m.cap(R[-1], slot="hat2", reg="cuff")
    return m, dict(inner=inner, line=ln, meta=dict(mats={"hat": ["suede", .94], "hat2": ["twill", .62], "dark": ["leather", .6]}))

# ---------- glasses ----------
def sel(A, Bv, p, cut=0.0, sweep=0.0, drop=0.0):
    """A lens outline (superellipse A x Bv, p = how square): cut: the lower corner beside the nose is cut away, sweep: the outer upper corner rises, drop: the lower half leans outwards."""
    def f(a): c, s = math.cos(a), math.sin(a); x = A * math.copysign(abs(c) ** (2 / p), c); y = Bv * math.copysign(abs(s) ** (2 / p), s); return x + cut * smooth(.1, -1, y / Bv) * smooth(.2, -1, x / A) + drop * smooth(.3, -1, y / Bv), y + sweep * smooth(-.2, 1, x / A) ** 1.6 * smooth(-1, .3, y / Bv)
    return f
def frame_(m, P, sec, slot="frame", N=None):
    """A closed frame along points P. sec(i) -> (inwards, outwards, half depth); wire when it is a number."""
    n = len(P); c = np.mean(P, axis=0); R = []
    for i in range(n):
        t = unit(P[(i + 1) % n] - P[i - 1]); o = P[i] - c; o = unit(o - t * np.dot(o, t)); b = np.cross(t, o); b = b if b[2] > 0 else -b; s = sec(i)
        L = [(math.cos(a) * s, math.sin(a) * s) for a in round_(5)] if not isinstance(s, tuple) else [(s[1] * .62, s[2]), (-s[0] * .62, s[2]), (-s[0], 0), (-s[0] * .62, -s[2]), (s[1] * .62, -s[2]), (s[1], 0)]
        R.append(m.ring([P[i] + o * x + b * y for x, y in L], "head"))
    for i in range(n): m.bridge(R[i], R[(i + 1) % n], slot=slot, reg="glasses")
def glasses(id, shape, sec, at=(.134, -.010), arm=(.0055, .012), tip=(.0065, .012), bridge="bar", pads=True, lens=None, mats=None, slots=("frame", "frame"), n=(24, 14, 8, 6)):
    """sec: (inwards, outwards, half depth) or a number (wire) or a function of the angle. arm, tip: half thickness and half height of the temples."""
    def go(B, q):
        m = Mesh(); k = n[q]; e, br, ear = B.mark["eyeL"], B.mark["bridge"], B.mark["earL"]; z0 = br[2] + .021; cx, cy = at[0], e[1] + at[1]; zz = lambda x: z0 - .32 * x * x; A = [TAU * (i + .5) / k for i in range(k)]; sc = sec if callable(sec) else (lambda a: sec); thin = lambda s: s if not isinstance(s, tuple) else tuple(s)
        L = [(lambda x, y: V3(cx + x, cy + y, zz(cx + x)))(*shape(a)) for a in A]; f1, f2 = slots
        if q < 2: frame_(m, L, lambda i: thin(sc(A[i])), f1)
        else:      # from afar a flat band
            s = [sc(a) for a in A]; s = [(x, x, x) if not isinstance(x, tuple) else x for x in s]; c = np.mean(L, axis=0); o = [unit(p - c) for p in L]; R = [m.ring([p + u * (w[1] + .004) for p, u, w in zip(L, o, s)], "head"), m.ring([p + V3(0, 0, .010) for p in L], "head"), m.ring([p - u * (w[0] + .004) for p, u, w in zip(L, o, s)], "head")]; [m.bridge(a, b, slot=f1, reg="glasses") for a, b in zip(R[:1] + R[2:] if q == 3 else R, (R[2:] if q == 3 else R[1:]))]
        if lens:
            c = m.vert(np.mean(L, axis=0) + V3(0, 0, .010), "head"); r = m.ring(L, "head"); [m.face((r[i], r[(i + 1) % k], c), slot=lens, reg="glass") for i in range(k)]
        s0 = sc(.35); w0 = s0[1] if isinstance(s0, tuple) else s0; out = max(L, key=lambda p: p[0] + .55 * p[1]); hx = max(ear[0] + .008, out[0] + w0 + .010); hinge = V3(hx, out[1] + .004, zz(hx) - .014)
        over = V3(ear[0] + .010, ear[1] + .014, ear[2] + .010); path = [hinge, lerp(hinge, over, .5) + V3(.006, .004, 0), over, over + V3(-.008, -.022, -.066), over + V3(-.022, -.092, -.106)]; P = spline(path, [11, 7, 4, 3][q])
        P = [p if p[2] > over[2] + .02 else (lambda a, b, d, f: a + b * max(d, arm[0] + .004))(*B.near(p, ("head",))) for p in P]; tube(P, lambda t: tuple(lerp(np.array(arm), np.array(tip), smooth(.62, .74, t))), [6, 4, 3, 3][q], m=m, w="head", slot=f2, reg="glasses", up=V3(0, 1, 0))
        E = spline([out + V3(-.004, 0, .002), lerp(out, hinge, .55) + V3(.006, .002, .004), hinge + V3(0, 0, .004), hinge + V3(0, 0, -.012)], 4 if q < 2 else 2); d0 = s0[2] if isinstance(s0, tuple) else s0; tube(E, lambda t: (lerp(d0, arm[0], t) * 1.05, lerp(max(arm[1], w0 * .9), arm[1], t) * 1.05), [6, 4, 3, 3][q], m=m, w="head", slot=f1, reg="glasses", up=V3(0, 1, 0))
        m = m.both(); inn = min(L, key=lambda p: p[0] + abs(p[1] - cy - (.022 if bridge != "low" else .004)) * .6); y1 = max(inn[1] + .006, br[1] + .002); sm_ = [6, 4, 3, 3][q]
        Bk = spline([inn + V3(.004, 0, 0), V3(inn[0] * .45, y1 + .006, z0 + .003), V3(0, y1 + .009, z0 + .005), V3(-inn[0] * .45, y1 + .006, z0 + .003), inn * V3(-1, 1, 1) - V3(.004, 0, 0)], [9, 5, 3, 3][q]); th = sc(pi); r_ = (th[2] * .95, max(th[0], .008)) if isinstance(th, tuple) else (th, th); tube(Bk, lambda t: r_, sm_, m=m, w="head", slot=f1, reg="glasses", up=V3(0, 1, 0))
        if bridge == "double": top = min(L, key=lambda p: abs(p[0] - .068) - 3 * (p[1] - cy)); tube(spline([top, V3(0, top[1] + .008, z0 + .004), top * V3(-1, 1, 1)], [7, 5, 3, 3][q]), lambda t: r_, sm_, m=m, w="head", slot=f1, reg="glasses", up=V3(0, 1, 0))
        if q == 0:
            for s in (1, -1):
                if pads: p = V3(s * (inn[0] - .004), inn[1] - .034, z0 - .026); ball(p, (.007, .017, .011), 7, 4, w="head", m=m, slot="glass", reg="glasses"); tube([p + V3(s * .004, .004, .008), inn * V3(s, 1, 1) + V3(s * .004, -.012, 0)], .003, 4, m=m, w="head", slot="metal", reg="glasses")
                h = hinge * V3(s, 1, 1); box(h + V3(-s * .004, 0, -.012), (.010, arm[1] * 1.5, .014), 0, m=m, w="head", slot="metal", reg="glasses")
        return m, dict(noao=True, asis=False, uv=lambda p, a, c: (p[0], p[1]), meta=dict(nose=1, **({"mats": mats} if mats else {})))
    PARTS["glasses:" + id] = go; OWNER["glasses:" + id] = __name__
METAL = {"frame": ["plain", .30, .75]}
glasses("round", sel(.098, .096, 2), .0072, mats=METAL, arm=(.0045, .0065), tip=(.0065, .010))
glasses("square", sel(.106, .080, 3.9, cut=.030, sweep=.006), lambda a: (.011, lerp(.011, .021, smooth(-.4, .8, math.sin(a))), .012), pads=False, arm=(.0070, .0165), tip=(.0070, .0125))

# ---------- pictures without the app ----------
WHO = {"woman": dict(fem=1), "man": dict(masc=1), "child": dict(kid=1, masc=.1), "heavy": dict(masc=1, heavy=.9), "old": dict(fem=1, elder=1), "slim": dict(fem=1, slim=.8), "mean": {}}
LOOKS = {"woman": ("#E9B48C", "#5A3520", "shoulder", "heart"), "man": ("#7A4A30", "#1C1412", "side", "square"), "child": ("#F0C4A0", "#C08A48", "side", "round"), "heavy": ("#E6B090", "#8A8078", "side", "jowl"), "old": ("#EFCDB2", "#D8D4CC", "shoulder", "soft"), "slim": ("#C98A62", "#3A1E16", "shoulder", "diamond"), "mean": ("#E2B68E", "#15110F", "side", "oval")}
PAL = dict(sole="#EFE8DA", metal="#C9CDD6", white="#FBF8F1", dark="#3A3340", leather="#8C5A34", wood="#B9854F", red="#C93A3A", green="#3B8F55", blue="#2F6BD0", steel="#AEB6C2", straw="#DDBB66", glass="#DDEBF2", cream="#F6EBD2", gold="#E8B437", black="#26232B", apron="#FAF6EC", yellow="#F2C230", button="#EFE9DC", top="#5E7F8E", top2="#86A0AC", bottom="#46597A", bottom2="#36455F", jacket="#4A5A48", jacket2="#6A7A68", teeth="#F4EEE2", eye="#F4F0EA", lash="#241814", maw="#702828", acc="#F2B33D", frame="#3A2A5A", neck="#D94848")
OWN = {"beanie": "#3BA55D", "bobble": "#D94848", "cap": "#2F7BEA", "capback": "#D94848", "beret": "#B23A48", "bucket": "#8FA35A", "sunhat": "#E8C770", "fedora": "#5C4A3A", "flatcap": "#7A6A58", "cowboy": "#A8703C", "postcap": "#F2B62E", "captain": "#27407A", "hardhat": "#F2B33D", "helmet": "#2FB5A0", "toque": "#FFFFFF", "baker": "#F7F7F2", "headwrap": "#E59A0C", "hijab": "#2E9BB8", "turban": "#34406B", "kufi": "#F0EBDD", "kerchief": "#D94848", "hood": "#6C4CF5", "party": "#E0457F", "wizard": "#4E32C9",
    "sneakers": "#F4F1EA", "hightops": "#D94848", "boots": "#6B4A2E", "ankleboots": "#3A2A22", "wellies": "#3BA55D", "hiking": "#8C5A34", "loafers": "#5A3A22", "flats": "#B23A48", "heels": "#5B3A52", "sandals": "#A8703C", "clogs": "#F7F7F2", "slippers": "#8E5BD0",
    "backpack": "#F0642E", "shoulder": "#A8703C", "tote": "#F0EBDD", "postbag": "#F2B62E", "handbag": "#B23A48", "briefcase": "#5A3A22", "basket": "#C99A5A", "toolbelt": "#8C5A34", "beltbag": "#6C4CF5", "aviator": "#C9A24A", "sun": "#2A2A30"}
def look(B, name, want, opt):
    """A sheet of pictures: one row per part, one column per person and direction. Hair is drawn as one closed shape, pressed into the hat as the app does it."""
    import bpy, importlib, colorsys; from mathutils import Matrix
    for f in sorted(os.listdir(HERE)):
        if f.endswith(".py") and f[:-3].split("_")[0] in ("clothes", "hair") : importlib.import_module(f[:-3])
    import hair, clothes; ALL = {**hair.PARTS, **clothes.PARTS, **PARTS}; made = {}; q = int(opt.get("q", 0)); lin = lambda h: np.array([(lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)]); lum = lambda c: float(np.dot(c, (.3, .59, .11))); hx = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); to = lambda c: "#" + "".join(f"{int(round(max(0, min(1, x)) * 255)):02x}" for x in c)
    def part_(n, q=q):
        if (n, q) not in made: made[(n, q)] = ALL[n](B, q)
        return made[(n, q)]
    near = opt.get("near", "head"); W_, H_ = {"head": (330, 360), "face": (420, 340), "feet": (420, 330), "body": (250, 560), "torso": (380, 460), "legs": (330, 520)}[near]; who = opt.get("who", "woman,man").split(","); turns = [float(x) for x in opt.get("turn", "30").split(",")]; rows = [w.split("+") for w in want]; extra = [x for x in opt.get("with", "").split("+") if x]; st = opt.get("hair", ""); up_deg = float(opt.get("up", 6)); poses = opt.get("pose", "").split(",")
    sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; sc.render.engine = "CYCLES"; sc.cycles.samples = int(opt.get("spp", 20)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y = W_, H_; wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes["Background"].inputs[0].default_value = (*lin("#a9bccb"), 1); wd.node_tree.nodes["Background"].inputs[1].default_value = .75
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
    sheet = np.ones((H_ * len(rows), W_ * len(who) * len(turns) * len(poses), 4), "f4"); tmp = os.path.join(OUT, "_v.png"); os.makedirs(OUT, exist_ok=True)
    for ri, row in enumerate(rows):
        ci = 0
        for w in who:
            skin, hc, style_, face = LOOKS[w]; mix = WHO[w]; style_ = st or style_; ps = row + extra; hide, noears = set(), False
            for n in ps: mt = part_(n)[1].get("meta", {}); hide |= set(mt.get("hide", ())); noears |= bool(mt.get("noears"))
            for spec in poses:
                obs = []; b = B.as_mesh([z for z in ZONES if z not in hide]); SUIT = ("collar", "chest", "belly", "hips", "uparmA", "uparmB", "forearmA", "thighA", "thighB"); zn = [z for z in B.zone if z not in hide]; rg = [r for r, z in zip(B.reg, B.zone) if z not in hide]; cols = {**PAL, "skin": skin, "hair": hc}
                b.a = [("bottom" if z[:5] in ("thigh", "shinA") or z == "hips" else "top", 1, r) if z in SUIT else ("eye" if B.slot[f[0]] == "eye" and np.linalg.norm(np.array(B.V[list(f)].mean(axis=0))[:2] - (math.copysign(.126, B.V[f[0]][0]), 5.59)) > .030 else "black" if B.slot[f[0]] == "eye" else "skin", 1.0, r) for f, z, r in zip(b.f, zn, rg)]
                if noears: b.f, b.a = zip(*[(f, a) for f, a in zip(b.f, b.a) if a[2] != "ear"])
                V_ = lambda P, Wt: (lambda X: posed(X, np.asarray(Wt), mix, spec) if spec else X)(B.shaped(P, Wt, mix, face)); obs.append(draw(V_(b.v, b.w), b, cols, {})); lim = next((part_(n)[1]["meta"].get("limit") for n in ps if n.startswith("hat:")), None)
                for n in ps + (["style:" + style_] if near in ("head", "face", "body", "torso") and style_ != "none" and not any(n in ("hat:hijab", "hat:turban") for n in ps) else []):
                    sty = n.startswith("style:"); m, kw = part_(n, 2 if sty else q); own = OWN.get(n.split(":")[1], "#8A6A5A"); c2 = dict(cols); s = n.split(":")[0]; key = {"hat": "hat", "glasses": "frame", "shoes": "shoes", "bag": "bag"}.get(s)
                    if key: c2[key] = own if n != "glasses:round" else cols["frame"]; o = hx(own); c2[key + "2"] = to(o * (.78 if key != "bag" else .75)) if lum(o) > .6 or key == "bag" else to(o + (1 - o) * (.3 if key == "hat" else .18))
                    if key == "shoes": c2["sole"] = "#4A3428" if n.split(":")[1] in ("loafers", "ankleboots", "boots", "heels") else to(hx(own) * .6) if n.split(":")[1] in ("wellies", "flats", "slippers") else cols["sole"]
                    if key == "frame" and own == "#8A6A5A": c2["frame"] = cols["frame"]
                    P = np.array(m.v); P = pressed(P, lim) if sty and lim else P; f = [i for i, a in enumerate(m.a) if not (sty and lim and a[2] == "updo")]; mm = Mesh(); mm.f = [m.f[i] for i in f]; mm.a = [m.a[i] for i in f]; obs.append(draw(V_(P, m.w), mm, c2, kw.get("meta", {}).get("mats", {})))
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
    if a[0] == "look": look(B, rest[0], rest[1].split(","), opt)
    print("time", round(time.time() - t0, 1))
