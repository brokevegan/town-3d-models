# Town people: small things: in the hair (hairAcc), at the ear (earrings), round the neck (necklace).
#   python design/blender/any.py --online design/blender/people/build.py headgear_small
#   python design/blender/any.py --online design/blender/people/hair_coils.py look NAME style:shoulder+hairAcc:bow,style:side+earrings:hoop who=woman turn=30
# Colours, as in the drawn cast: hairAcc takes `acc`; earrings and necklaces `metal`, their stone, tassel or velvet `acc`; pencil, hearing aid and earbud
# have their own. Places come from the body only: ear(B) finds the lobe, on_head and neck the rest.
# Things in the hair lie OFF above the skin, the height of the usual hair volume. For big hair the app has to lift them: see meta["on_hair"].
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from headgear import *
from sdf import *
TAU = 2 * pi; OFF = .052
Y = V3(0, 1, 0)
# ---------- small tools ----------
def frame_at(B, p, up=Y):
    """Local axes at a place on the head: right (seen from outside), up, outwards."""
    n = unit(p - (B.SC + V3(0, .02, 0))); x = unit(np.cross(up, n)); return x, unit(np.cross(n, x)), n
def put(m, c, ax, w="head"):
    """Turns a mesh made at the origin (x right, y up, z towards you) to a place."""
    x, y, z = ax; return m.map(lambda p: c + x * p[0] + y * p[1] + z * p[2])
def lathe(prof, seg, slot, m=None, w="head", tone=1.0, at=None, ax=None):
    """Turned shape round z from (radius, height) pairs; radius 0 closes it."""
    o = Mesh(); R = []
    for r, z in prof: R.append([o.vert(V3(0, 0, z), w)] if r < 1e-6 else o.ring([V3(math.cos(TAU * i / seg) * r, math.sin(TAU * i / seg) * r, z) for i in range(seg)], w))
    for a, b in zip(R, R[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            if len(a) == 1: o.face((a[0], b[j], b[i]), slot, tone)
            elif len(b) == 1: o.face((a[i], a[j], b[0]), slot, tone)
            else: o.face((a[i], a[j], b[j], b[i]), slot, tone)
    if at is not None: put(o, at, ax)
    return (m or Mesh()).add(o)
def ring_(P, r, seg, slot, m, w="head", up=None, tone=1.0):
    """A closed wire along points P; r: thickness, a number or f(0…1)."""
    n = len(P); c = np.mean(P, axis=0); R = []; r = r if callable(r) else (lambda x, k=r: k)
    for i in range(n): t = unit(P[(i + 1) % n] - P[i - 1]); o = unit(P[i] - c - t * np.dot(P[i] - c, t)); b = np.cross(t, o); k = r(i / n); R.append(m.ring([P[i] + (o * math.cos(a) + b * math.sin(a)) * k for a in [TAU * j / seg for j in range(seg)]], w(P[i]) if callable(w) else w))
    for i in range(n): m.bridge(R[i], R[(i + 1) % n], slot=slot, tone=tone)
    return m
def slab(S, th, slot, m, w="head", tone=1.0, dome=0.0, back=True):
    """A flat shape with thickness from its outline S (points in the plane z = 0, counter-clockwise): front raised by `dome`, bevelled edge."""
    c = np.mean(S, axis=0); f = m.ring([c + (p - c) * .90 + V3(0, 0, th) for p in S], w); e = m.ring([p + V3(0, 0, th * .55) for p in S], w); b = m.ring([p * 1.0 for p in S], w); m.bridge(b, e, slot=slot, tone=tone); m.bridge(e, f, slot=slot, tone=tone); k = m.vert(c + V3(0, 0, th + dome), w)
    for i in range(len(S)): m.face((f[i], f[(i + 1) % len(S)], k), slot, tone)
    if back: k = m.vert(c, w); [m.face((b[(i + 1) % len(S)], b[i], k), slot, tone * .8) for i in range(len(S))]
    return m
def petal(L, W_, cup, m, slot, base, ax, tilt=.35, q=0, tone=1.0, w="head", tip=.0):
    """One petal or leaf from `base` along ax[0]: hollow along the middle, curved outwards."""
    x, y, z = ax; rows = ((0, .20), (.35, .85), (.70, 1.0), (1, .30 if not tip else 0)) if q == 0 else ((0, .3), (.6, 1.0), (1, 0)); R = []
    for k, wd in rows: c = base + x * L * k * math.cos(tilt) + z * L * (math.sin(tilt) * k + cup * k * k); R.append([m.vert(c - y * W_ * wd / 2 + z * cup * W_ * .6 * wd, w), m.vert(c - z * cup * W_ * .10, w), m.vert(c + y * W_ * wd / 2 + z * cup * W_ * .6 * wd, w)] if wd > 0 else [m.vert(c, w)] * 3)
    for i, (a, b) in enumerate(zip(R, R[1:])): m.face((a[0], a[1], b[1], b[0]), slot, tone * lerp(.80, 1.0, i / 2)); m.face((a[1], a[2], b[2], b[1]), slot, tone * lerp(.80, 1.0, i / 2))
def leaf(L, W_, m, base, ax, q, tone=1.0, slot="green", w="head", tilt=.10):
    """A pointed leaf, folded along the middle."""
    x, y, z = ax; p = lambda a, b, h: m.vert(base + x * L * a + y * W_ * b + z * L * h, w); o, l, r, t = p(0, 0, 0), p(.42, .5, tilt + .07), p(.42, -.5, tilt + .07), p(1, 0, tilt)
    if q < 2: k = p(.45, 0, tilt - .02); m.face((o, k, l), slot, tone); m.face((k, t, l), slot, tone); m.face((o, r, k), slot, tone * .86); m.face((r, t, k), slot, tone * .86)
    else: m.face((o, r, t, l), slot, tone)
def blossom(m, c, ax, r, slot, q, n=5, turn=0.0, eye="yellow", layers=1, w="head"):
    """Round petals, hollow in the middle, one a little over the next. q 0: 8 triangles a petal, 1: 4, 2: 2, 3: 1."""
    x, y, z = ax; h = pi / n
    for l in range(layers):
        for i in range(n):
            a = turn + TAU * (i + .5 * l) / n; R_ = r * (1, .64, .36)[l]; up_ = .06 * (i % 2) + .16 * l; tone = (1.0, .92, 1.08)[(i + l) % 3] if n % 2 else (1.0, .90)[i % 2]
            def at(k, b, d): g = a + b * h; return m.vert(c + (x * math.cos(g) + y * math.sin(g)) * R_ * k + z * R_ * (d + up_), w)
            cup = .10 + .16 * l
            if q == 0: k = at(.56, 0, .05); E = [at(.10, 0, 0), at(.50, -.92, .10 + cup), at(.84, -.88, .12 + cup), at(1.0, -.42, .13 + cup), at(.96, 0, .08 + cup), at(1.0, .42, .13 + cup), at(.84, .88, .12 + cup), at(.50, .92, .10 + cup)]; [m.face((k, E[j], E[(j + 1) % 8]), slot, tone * (.84 if j in (0, 7) else 1)) for j in range(8)]
            elif q == 1: k = at(.12, 0, 0); E = [at(.62, -.95, .10 + cup), at(.98, -.48, .13 + cup), at(.95, 0, .06 + cup), at(.98, .48, .13 + cup), at(.62, .95, .10 + cup)]; [m.face((k, E[j], E[j + 1]), slot, tone) for j in range(4)]
            elif q == 2: m.face((at(.08, 0, 0), at(.88, -.75, .15), at(1.0, 0, .15), at(.88, .75, .15)), slot, tone)
            else: m.face((at(0, 0, 0), at(.95, -1, .1), at(.95, 1, .1)), slot, tone)
    if q < 2: lathe([(r * .27, r * .10), (r * .24, r * .24), (0, r * .32)] if q == 0 else [(r * .28, r * .12), (0, r * .32)], (8, 5)[q], eye, m, at=c, ax=ax, w=w)
def ear(B):
    """The left ear as it stands off the head: lobe (its surface, where an earring goes in), out (which way it looks), low, top, rim (outer edge), hole."""
    if "earfit" not in B._h:
        ids = {i for f, r in zip(B.F, B.reg) if r == "ear" for i in f}; P = np.array([B.V[i] for i in ids if B.V[i][0] > 0]); P = P[[B.near(p, ("head",))[2] > .010 for p in P]]; y0, y1 = P[:, 1].min(), P[:, 1].max(); low = P[P[:, 1] < y0 + .035]; T = B.tree(("ear",))[0]
        def hit(y, z): h = T.ray_cast(Vector((1.2, y, z)), Vector((-1, 0, 0)), 1.2); return (np.array(h[0]), np.array(h[1]) * (1 if h[1][0] > 0 else -1)) if h[0] is not None else (None, None)
        z = low[:, 2].mean(); s, n = None, None
        for dy, dz in ((.026, 0), (.032, 0), (.026, .01), (.026, -.01), (.04, 0), (.05, 0)):
            s, n = hit(y0 + dy, z + dz)
            if s is not None: break
        if s is None: s, n = low[np.argmax(low[:, 0])], V3(1, 0, 0)
        E_ = P[[B.near(p, ("head",))[2] > .045 for p in P]]; E_ = E_ if len(E_) > 6 else P; c = P.mean(axis=0); h, hn = hit(lerp(y0, y1, .44), lerp(P[:, 2].min(), P[:, 2].max(), .66)); top = P[np.argmax(P[:, 1])]; B._h["earfit"] = dict(P=P, lobe=s, out=unit(n * V3(1, .3, 1)), low=low[np.argmin(low[:, 1])], top=top, free=E_, back=E_[:, 2].min(), front=P[:, 2].max(), y0=y0, y1=y1, c=c, hole=h if h is not None else c, hit=hit)
    return B._h["earfit"]
def rigid(B, m, C, r=9.0):
    """Every point nearer than r to one of the places C hangs on the skin as that place does: a ring, a bead or a blossom keeps its shape on every head and body."""
    if not hasattr(B, "_tie"):
        B._tie = {}; old = B.bind; B.bind = lambda P: old(np.array([B._tie.get(p.tobytes(), p) for p in np.asarray(P, float)]))
    C = np.round(np.array(C, float), 4)
    for p in m.v:
        d = np.linalg.norm(C - p, axis=1); i = int(np.argmin(d))
        if d[i] < r: B._tie[np.asarray(p, float).tobytes()] = C[i]
    return m
class Dark:
    """Baked shade by a formula: f(point) 0 light ... 1 dark."""
    def __init__(s, f, dist): s.f, s.d, s.k, s.v = f, dist, None, 0
    def ray_cast(s, o, d, dist):
        if s.k != tuple(o): s.k = tuple(o); s.v = float(s.f(np.array(o)))
        return (o, d, 0, dist * (1 - s.v)) if s.v > .01 else (None,) * 4
both = lambda p: [np.array(p, float), np.array(p, float) * V3(-1, 1, 1)]
def small(B, m, **k): return m, dict(uv=hat_uv(B), noao=k.pop("noao", True), meta=k)

# ---------- at the ear ----------
EAR = {}
def ear_part(*ids):
    def deco(fn):
        for id in ids: part("earrings:" + id)(lambda B, q, id=id, fn=fn: fn(B, q, id)); OWNER["earrings:" + id] = "headgear_small"
        return fn
    return deco
def hanging_axes(turn): return V3(math.cos(turn), 0, -math.sin(turn)), Y, V3(math.sin(turn), 0, math.cos(turn))
@ear_part("stud", "pearl", "hoop", "drop", "tri", "star", "tassel")
def jewels(B, q, id):
    E = ear(B); p, n = E["lobe"], E["out"]; m = Mesh(); ax = frame_at(B, p); ax = (unit(np.cross(Y, n)), unit(np.cross(n, unit(np.cross(Y, n)))), n); seg = (10, 7, 5, 4)[q]; meta = {}
    look_ = hanging_axes(1.05)      # hanging things turn a little to the front, so that one sees them from ahead and from the side
    hook = lambda: lathe([(.012, -.004), (.013, .006), (0, .012)] if q < 2 else [(.013, 0), (0, .012)], max(4, seg - 3), "metal", m, at=p, ax=ax)
    if id == "stud":
        lathe([(.021, -.004), (.023, .004), (.019, .011), (.012, .010), (.011, .017), (0, .021)] if q == 0 else [(.022, -.003), (.022, .006), (0, .019)] if q == 1 else [(.024, 0), (0, .018)], seg, "metal", m, at=p, ax=ax)
    if id == "pearl":
        r = .027; lathe([(.010, -.004), (r * .7, r * .30), (r, r), (r * .7, r * 1.7), (0, r * 2)] if q else [(.010, -.004)] + [(r * math.sin(a), r - r * math.cos(a)) for a in (.7, 1.2, 1.75, 2.3, 2.8)] + [(0, 2 * r)], (12, 8, 5, 4)[q], "metal", m, at=p + V3(0, -.006, 0), ax=ax); meta = dict(mats={"metal": ["plain", .20, 0]})
    if id == "hoop":
        R = .064; c = p + n * .016 + V3(0, -R + .006, 0); x, y, z = hanging_axes(1.12); k = (22, 12, 8, 6)[q]; ring_([c + (x * math.sin(a) * .92 + y * math.cos(a)) * R for a in [TAU * i / k for i in range(k)]], (lambda t: lerp(.0050, .0088, .5 - .5 * math.cos(TAU * t))) if q < 2 else .009, (6, 4, 3, 3)[q], "metal", m)
    if id == "drop":
        hook(); c = p + n * .010 + V3(0, -.014, 0); prof = [(0, .0), (.007, -.012), (.013, -.030), (.022, -.052), (.026, -.070), (.021, -.086), (.010, -.095), (0, -.097)]; prof = prof if q == 0 else [prof[i] for i in (0, 2, 4, 6, 7)] if q == 1 else [prof[i] for i in (0, 4, 7)]; s_ = lathe([(r, -z) for r, z in prof], (10, 6, 4, 4)[q], "acc", at=c, ax=(look_[0], look_[2], -Y)); m.add(s_)
        if q < 2: ring_([c + V3(0, -.002, 0) + (look_[0] * math.cos(a) + Y * math.sin(a)) * .008 for a in [TAU * i / 7 for i in range(7)]], .003, 4 if q == 0 else 3, "metal", m); lathe([(.0085, 0), (.0145, .016), (.0125, .017)], (10, 6)[q], "metal", m, at=c + V3(0, -.012, 0), ax=(look_[0], look_[2], -Y))
        meta = dict(mats={"acc": ["plain", .10, 0]})
    if id == "tri":
        hook(); c = p + n * .010 + V3(0, -.012, 0); T = [V3(0, 0, 0), V3(-.040, -.076, 0), V3(.040, -.076, 0)]; S = [q_ for a, b in zip(T, T[1:] + T[:1]) for q_ in ((lerp(a, b, .10), lerp(a, b, .90)) if q < 2 else (a,))]; o = slab(S, .010, "acc", Mesh()); put(o, c - look_[2] * .005, look_); m.add(o)
        if q < 2: M_ = [c + look_[0] * s_[0] + Y * s_[1] for s_ in S]; ring_(M_, .0062, 4 if q == 0 else 3, "metal", m)
    if id == "star":
        c = p + n * .006 + V3(0, -.022, 0); k = 5; S = [V3(math.sin(TAU * i / (2 * k)), math.cos(TAU * i / (2 * k)), 0) * (.046 if i % 2 == 0 else .021) for i in range(2 * k)][::-1]; o = Mesh(); a = o.ring(S, "head"); f = o.vert(V3(0, 0, .016), "head"); g = o.vert(V3(0, 0, -.008), "head"); [(o.face((a[i], a[(i + 1) % len(a)], f), "metal", 1 - .16 * (i % 2)), q < 3 and o.face((a[(i + 1) % len(a)], a[i], g), "metal", .8)) for i in range(len(a))]; e = unit(n * V3(1, 0, 1)); put(o, c, (unit(np.cross(Y, e)), Y, e)); m.add(flat_faces(o) if q < 2 else o)
    if id == "tassel":
        hook(); c = p + n * .010 + V3(0, -.012, 0); lathe([(0, -.004), (.013, 0), (.017, .015), (.012, .022), (.016, .028), (.014, .034)] if q < 2 else [(0, 0), (.016, .010), (.014, .030)], (9, 6, 4, 4)[q], "metal", m, at=c, ax=(look_[0], look_[2], -Y)); k = (14, 10, 6, 4)[q]; R = []
        for y, r in (((.030, .012), (.052, .021), (.150, .033)) if q < 2 else ((.028, .014), (.150, .032))): R.append(m.ring([c + V3(0, -y - (.016 if i % 2 and y > .14 else 0), 0) + (look_[0] * math.cos(TAU * i / k) + look_[2] * math.sin(TAU * i / k)) * r * (1.10 if i % 2 else .84) for i in range(k)], "head"))
        for a, b in zip(R, R[1:]): [m.face((b[i], b[(i + 1) % k], a[(i + 1) % k], a[i]), "acc", 1.10 if i % 2 else .74) for i in range(k)]      # threads: light and dark by turns
        m.cap(R[-1], lift=-.03, slot="acc", tone=.5); meta = dict(mats={"acc": ["corduroy", .70, 0]})
    return small(B, rigid(B, m.both(), both(p)), **meta)
def flat_faces(m):
    """Every face gets its own corners: sharp facets."""
    o = Mesh(); [o.face([o.vert(m.v[i], m.w[i]) for i in f], *a) for f, a in zip(m.f, m.a)]; return o
@ear_part("cuff")
def cuff(B, q, id):
    """Two slim rings round the outer edge of the ear, and a small ball at the lobe."""
    E = ear(B); P = E["free"]; m = Mesh(); y = lerp(E["y0"], E["y1"], .62); near = P[np.abs(P[:, 1] - y) < .035]; e = near[np.argmax(near[:, 0] - near[:, 2] * .45)]; o = unit(e - np.array(E["c"]) * V3(1, 0, 1) - V3(0, e[1], 0)); k = (9, 6, 4, 3)[q]; R = []
    s_ = np.cross(Y, o); c = e - o * .010
    for h in ((-.017, .015) if q < 2 else (0,)): tube([c + (o * math.cos(a) + s_ * math.sin(a)) * .026 + V3(0, h, 0) for a in np.linspace(-2.2, 2.2, (11, 7, 4, 4)[q])], (.0085, .0085) if q < 2 else (.012, .020), (6, 4, 3, 3)[q], m=m, w="head", slot="metal")
    lathe([(.015, -.004), (.016, .006), (0, .016)], (8, 6, 4, 4)[q], "metal", m, at=E["lobe"], ax=(unit(np.cross(Y, E["out"])), unit(np.cross(E["out"], unit(np.cross(Y, E["out"])))), E["out"])); return small(B, rigid(B, m.both(), both(E["lobe"]) + both(c)))
@ear_part("pencil")
def pencil(B, q, id):
    """A yellow pencil behind the (figure's) right ear: six edges, sharpened, with a rubber."""
    E = ear(B); m = Mesh(); r = .017; t = E["top"]; a = np.array([lerp(t[0], B.on_head(1.45, .60, 0)[0], .5) + .012, t[1] - .012, t[2]]); d = unit(V3(-.10, .16, 1)); s = lambda z: a + d * z
    def out(p): q_, n, k, _ = B.near(p, ("head", "ear")); return p + n * max(0, r + OFF + .004 - k)
    P0, P1 = out(s(-.24)), out(s(.30)); d = unit(P1 - P0); f = lambda k: lerp(P0, P1, k); seg = 6 if q < 2 else 4; u = unit(np.cross(d, Y)); v = np.cross(u, d)
    ring = lambda k, rr: m.ring([f(k) + (u * math.cos(TAU * i / seg) + v * math.sin(TAU * i / seg)) * rr for i in range(seg)], "head")
    S = [(-.10, .013, "red"), (-.08, r * .95, "red"), (0, r * .95, "steel"), (.0, r * 1.06, "steel"), (.07, r * 1.06, "yellow"), (.07, r, "yellow"), (.86, r, "cream"), (.965, .006, "dark"), (1.0, .0015, "")] if q < 2 else [(-.08, r, "red"), (.03, r, "yellow"), (.86, r, "cream"), (1.0, .003, "")]; R = [ring(k, rr) for k, rr, _ in S]
    for i in range(len(S) - 1): m.bridge(R[i], R[i + 1], slot=S[i][2])
    m.cap(R[0], slot="red"); m.cap(R[-1], slot="dark"); m = flat_faces(m) if q == 0 else m; return small(B, m.mirror(), mats={"yellow": ["plain", .35, 0], "cream": ["wood", .7, 0]})
@ear_part("aid")
def aid(B, q, id):
    """A hearing aid: the small case behind the ear, a clear tube over its top and the mould in the ear."""
    E = ear(B); m = Mesh(); P = E["P"]; zb, y0, y1 = E["back"], E["y0"], E["y1"]
    def behind(y, dz, dx=0.0): sk = B.near(V3(E["c"][0], y, zb), ("head",)); return V3(sk[0][0] + .030 + dx, y, zb + dz)
    t = E["top"]; L = [behind(lerp(y0, y1, .30), .022), behind(lerp(y0, y1, .54), .008), behind(lerp(y0, y1, .82), .020), V3(t[0] - .012, t[1] + .010, t[2] - .035), V3(t[0] - .004, t[1] + .014, t[2] + .012)]
    n, seg = ((11, 8), (7, 6), (4, 4), (3, 3))[q]; tube(spline(L, n), lambda x: (lerp(.024, .011, smooth(.30, .95, x)) * lerp(.7, 1, smooth(0, .15, x)), lerp(.026, .012, smooth(.30, .95, x)) * lerp(.7, 1, smooth(0, .15, x))), seg, m=m, w="head", slot="steel", up=V3(1, 0, 0))
    h = E["hole"]
    if q < 2: f_ = V3(t[0] + .012, lerp(t[1], h[1], .45), lerp(h[2], E["front"], .62)); tube(spline([L[-1], V3(t[0] + .010, t[1] - .006, lerp(t[2], E["front"], .50)), f_, h + V3(.014, .004, 0)], (12, 7)[q]), .0055, (6, 4)[q], m=m, w="head", slot="glass", up=V3(1, 0, 0)); ball(h + V3(.004, 0, 0), (.020, .026, .022), (9, 6)[q], (6, 4)[q], w="head", m=m, slot="cream"); ball(L[1] + V3(.020, .01, -.010), .006, 6, 4, w="head", m=m, slot="green")
    return small(B, m.mirror(), mats={"steel": ["plain", .34, 0], "glass": ["plain", .15, 0], "cream": ["plain", .4, 0]})
@ear_part("bud")
def bud(B, q, id):
    """A wireless earbud: round head in the ear, short stem downwards."""
    E = ear(B); h = E["hole"]; m = Mesh(); c = h + V3(.018, .004, .002); ball(c, (.026, .030, .028), (12, 8, 5, 4)[q], (8, 5, 3, 3)[q], w="head", m=m, slot="white"); tube(spline([c + V3(.006, .006, .010), c + V3(.012, -.030, .014), c + V3(.008, -.085, .016)], (7, 4, 2, 2)[q]), lambda x: lerp(.017, .012, x), (9, 6, 4, 3)[q], m=m, w="head", slot="white", up=V3(0, 0, 1))
    if q < 2: ball(c + V3(.008, -.088, .016), (.0115, .006, .0115), 8, 4, w="head", m=m, slot="steel"); ball(c + V3(.024, .004, .004), (.003, .010, .006), 6, 4, w="head", m=m, slot="dark")
    return small(B, m.both(), mats={"white": ["plain", .18, 0]})

# ---------- in the hair ----------
def acc(*ids):
    def deco(fn):
        for id in ids: part("hairAcc:" + id)(lambda B, q, id=id, fn=fn: fn(B, q, id)); OWNER["hairAcc:" + id] = "headgear_small"
        return fn
    return deco
def worn(B, m, at=None, **k):
    """at: the place (direction round the head, height) at which it sits: the app lifts it onto thicker hair there."""
    if at: k["on_hair"] = [round(x, 3) for x in at] + [OFF]
    return m, dict(uv=hat_uv(B), noao=False, aodist=.10, meta=k)
@acc("bow")
def bow(B, q, id):
    """A satin bow with two full loops, a knot and two ends."""
    t, y = -.80, .88; c = B.on_head(t, y, OFF + .012); x, v, n = frame_at(B, c); a = -.30; ax = (x * math.cos(a) + v * math.sin(a), v * math.cos(a) - x * math.sin(a), n); m = Mesh(); seg = (14, 8, 6, 4)[q]; T_ = [0, .12, .34, .62, .84, 1] if q == 0 else [0, .30, .75, 1] if q == 1 else [0, .7, 1]
    for s in (1, -1):
        R = []
        for k in T_:
            hh = float(np.interp(k, (0, .12, .34, .62, .84, 1), (.022, .034, .076, .100, .098, .074))); th = float(np.interp(k, (0, .12, .34, .62, .84, 1), (.020, .026, .050, .062, .046, .014))); cx = s * (.012 + .205 * k); lift = .022 + .030 * math.sin(pi * k * .7); ring = []
            for i in range(seg): g = TAU * i / seg; pl = 1 + (.16 * math.cos(g * 5 + 1) * (1 - k) if q == 0 else 0); bend = .030 * k * math.sin(g) ** 2; ring.append(V3(cx - s * bend * .6, math.sin(g) * hh * pl + .022 * k, lift + math.cos(g) * th * pl))
            R.append(m.ring(ring, "head"))
        for i, (p, r) in enumerate(zip(R, R[1:])): m.bridge(p, r, slot="acc", tone=(.78, .92, 1, 1.04, 1)[i] if q == 0 else 1)
        m.cap(R[-1], lift=-.02 if q == 0 else 0, slot="acc", tone=.62)
        if q < 3:      # the ends hang down on the hair
            k = (5, 3, 2)[q]; F_ = []
            for i in range(k): u = i / (k - 1); w_ = lerp(.022, .046, u); cc = V3(s * lerp(.008, .105, u), lerp(-.01, -.165, u), .012 + .012 * math.sin(u * 7 + s)); F_.append([cc + V3(-w_, -.012 * s, 0), cc + V3(0, .020 * u, .012), cc + V3(w_, .012 * s, 0)])
            F_ = [m.ring(p, "head") for p in F_]; [m.bridge(a_, b_, closed=False, slot="acc", tone=.90) for a_, b_ in zip(F_, F_[1:])]
    ball((0, .004, .034), (.030, .040, .034), (10, 7, 5, 4)[q], (6, 4, 3, 3)[q], w="head", m=m, slot="acc", tone=1.02); put(m, c, ax)
    for i, p in enumerate(m.v):      # nothing dips under the hair
        t1, ph, d = B.where(p)
        if d < OFF - .006: m.v[i] = p + unit(p - B.SC) * (OFF - .006 - d)
    return worn(B, rigid(B, m, [c]), (t, y), mats={"acc": ["plain", .38, 0]})
@acc("clips")
def clips(B, q, id):
    """Two snap clips above the temple: a drop-shaped plate with a dark slot and a tongue in it."""
    m = Mesh(); c0 = B.on_head(-.80, .82, OFF); x, v, n = frame_at(B, c0); a = .95; e, f = x * math.cos(a) + v * math.sin(a), v * math.cos(a) - x * math.sin(a); L, k = .118, (18, 10, 6, 4)[q]
    for off, tn in ((.060, 1.0), (-.060, .94)):
        def on(u, w_, h): t1, ph, d = B.where(c0 + e * u + f * (w_ + off)); return B.at_ph(t1, ph, OFF + .016 + h + .010 * (1 - (u / L) ** 2))
        S = lambda g, k_: (math.cos(g) * (L - .040 * (1 - k_)), math.sin(g) * (lerp(.047, .024, (math.cos(g) + 1) / 2) - .016 * (1 - k_) * 1.1)); G = [TAU * i / k for i in range(k)]; R = [m.ring([on(*S(g, k_), h) for g in G], "head") for k_, h in (((1, -.016), (1, .004), (.62, .015), (.12, .013), (0, .004)) if q == 0 else ((1, -.014), (.75, .014), (.05, .010)) if q == 1 else ((1, .008),))]
        for i, (a_, b_) in enumerate(zip(R, R[1:])): m.bridge(a_, b_, slot="acc", tone=tn * (.86, 1, 1.06, .8)[i])
        m.cap(R[-1], slot="acc" if q > 1 else "black", tone=tn)
        if q < 2: tube([on(u, 0, .010 + .010 * math.sin(pi * (u + L) / (2 * L))) for u in np.linspace(-L * .80, L * .70, (6, 3)[q])], lambda u: (lerp(.015, .009, u), .007), (6, 4)[q], m=m, w="head", slot="acc", tone=tn * 1.08, up=n)
    return worn(B, rigid(B, m, [c0]), (-.80, .82), mats={"acc": ["plain", .30, 0]})
@acc("flower")
def flower(B, q, id):
    """One large blossom over the temple, with two leaves."""
    t, y = -1.00, .73; c = B.on_head(t, y, OFF + .020); ax = frame_at(B, c); m = Mesh(); x, v, n = ax
    for a, l in ((-.45, .165), (-1.65, .150), (2.6, .140))[:3 if q < 2 else 1]: u = x * math.cos(a) + v * math.sin(a); leaf(l, .085, m, c + u * .050 - n * .012, (u, np.cross(n, u), n), q, tone=1.0 if a > -1 else .9)
    blossom(m, c + n * .004, ax, .118, "acc", q, 5, .30, layers=(3, 2, 1, 1)[q]); return worn(B, rigid(B, m, [c]), (t, y), mats={"acc": ["suede", .75, 0], "green": ["leather", .6, 0]})
CROWN_LINE = lambda t: lerp(.80, .60, .5 - .5 * math.cos(t))
@acc("flowercrown")
def flowercrown(B, q, id):
    """A full wreath: a twig, leaves above and below it, large and small blossoms in three colours."""
    m = Mesh(); k = (24, 16, 10, 7)[q]; at = lambda t, h=0.0, d=0.0: B.on_head(t, CROWN_LINE(t) + h, OFF + d); ring_([at(TAU * i / k, .006 * math.sin(i * 2.1), .010) for i in range(k)], .015, (4, 3, 3, 3)[q], "wood", m, tone=.85); n = (13, 13, 10, 7)[q]; C = []
    for i in range(n):
        t = TAU * (i + .5) / n - pi; c = at(t, .016 if i % 2 else -.010, .026 if i % 2 else .034); C.append(c); ax = frame_at(B, c); tn = TAU / n * .5
        if q < 3:
            for s_ in ((1, -1) if q < 2 else (1,)): b = at(t + tn, 0, .020); C.append(b); bx = frame_at(B, b); u = unit(bx[1] * s_ + bx[0] * (.45 if i % 2 else -.45)); leaf(.098, .056, m, b - u * .010, (u, np.cross(bx[2], u), bx[2]), q, tone=.90 + .16 * ((i + s_) % 3) / 2)
        blossom(m, c, ax, .088 if i % 2 == 0 else .068, ("acc", "white", "red")[i % 3], q, 5, i * .7, eye="yellow" if i % 3 else "leather")
    return worn(B, rigid(B, m, C, .13), None, mats={"acc": ["suede", .75, 0], "white": ["suede", .75, 0], "red": ["suede", .75, 0], "green": ["leather", .6, 0]})
def over_top(B, a, tilt, off): d = unit(V3(math.sin(a), math.cos(a), tilt)); t, ph = math.atan2(d[0], d[2]), math.acos(d[1]); return B.at_ph(t, ph, off)
def hoop_band(B, q, m, end, tilt, off, wide, thick, slot, n=(25, 15, 10, 7), tone=1.0, seg=(8, 5, 4, 3)):
    """A band over the head from ear to ear: end = how far down (angle), wide / thick = f(0 at the middle … 1 at the ends)."""
    n, seg = n[q], seg[q]; R = []
    for i in range(n):
        a = lerp(-end, end, i / (n - 1)); k = abs(a) / end; p = over_top(B, a, tilt, off(k)); p1, p0 = over_top(B, a + .02, tilt, off(k)), over_top(B, a - .02, tilt, off(k)); tg = unit(p1 - p0); o = unit(p - B.SC); o = unit(o - tg * np.dot(o, tg)); s = np.cross(tg, o); R.append(m.ring([p + s * math.cos(g) * wide(k) + o * math.sin(g) * thick(k) for g in [TAU * j / seg for j in range(seg)]], "head"))
    for a, b in zip(R, R[1:]): m.bridge(a, b, slot=slot, tone=tone)
    m.cap(R[0], slot=slot); m.cap(R[-1], slot=slot); return R
@acc("headband")
def headband(B, q, id):
    """A padded hairband that ends behind the ears."""
    m = Mesh(); hoop_band(B, q, m, 1.86, .10, lambda k: lerp(OFF + .034, .016, smooth(.28, 1, k)), lambda k: lerp(.058, .020, smooth(.40, 1, k)), lambda k: lerp(.040, .012, smooth(.50, 1, k)), "acc"); return worn(B, m, (0, .98), mats={"acc": ["suede", .62, 0]})
@acc("sweatband")
def sweatband(B, q, id):
    """A terry band round forehead and back of the head."""
    m = Mesh(); n = (40, 24, 16, 10)[q]; line = lambda t: lerp(.735, .50, .5 - .5 * math.cos(t)); H_ = .125; P = [(0, .006), (.0, .044), (.16, .066), (.5, .072), (.84, .074), (1.02, .058), (1.0, .010)] if q == 0 else [(0, .010), (.10, .064), (.90, .074), (1, .012)] if q == 1 else [(0, .020), (.5, .080), (1, .030)]; R = [m.ring([B.on_head(t, line(t) + H_ * k, d) for t in [TAU * i / n for i in range(n)]], "head") for k, d in P]
    for i, (a, b) in enumerate(zip(R, R[1:])): m.bridge(a, b, slot="acc", tone=.88 if q == 0 and i in (2, 3) else 1)
    return worn(B, m, None, mats={"acc": ["fleece", .95, 0]})
def cup_axes(B):
    E = ear(B); c = np.array([0, lerp(E["y0"], E["y1"], .52), lerp(E["back"], E["front"], .52)]); s = B.near(V3(.9, c[1], c[2]), ("head",)); n = unit(s[1] * V3(1, 0, .45) + V3(0, .04, 0)); x = unit(np.cross(Y, n)); return s[0], (x, np.cross(n, x), n)
@acc("headphones")
def headphones(B, q, id):
    """Headphones: padded band, sliding steel arms, soft cushions, shells with a ring in the second tone."""
    m = Mesh(); c, ax = cup_axes(B); seg = (16, 11, 6, 4)[q]; hoop_band(B, q, m, 1.20, .04, lambda k: OFF + lerp(.034, .026, k), lambda k: lerp(.048, .030, k), lambda k: lerp(.028, .014, k), "acc", n=(19, 12, 8, 6), seg=(7, 5, 3, 3)); h = Mesh(); egg = lambda o: o.map(lambda p: V3(p[0] * .92, p[1] * 1.10, p[2]))
    if q < 2: h.add(egg(lathe([(.085, .012), (.135, .006), (.158, .022), (.160, .046), (.140, .062), (.10, .060)] if q == 0 else [(.09, .012), (.155, .014), (.158, .055), (.10, .062)], seg, "dark"))); h.add(egg(lathe([(.146, .056), (.152, .070), (.146, .096), (.112, .114), (.106, .108), (0, .114)] if q == 0 else [(.146, .056), (.148, .092), (.108, .112), (0, .112)], seg, "acc"))); h.add(egg(lathe([(.106, .109), (.100, .118), (.092, .112)], seg, "steel"))) if q == 0 else 0
    else: h.add(egg(lathe([(.13, .006), (.158, .05), (.11, .112), (0, .114)], seg, "acc")))
    put(h, c, ax); m.add(h.both()); a, b = over_top(B, 1.18, .04, OFF + .026), c + ax[1] * .15 + ax[2] * .072
    if q < 3: k = Mesh(); tube(spline([over_top(B, 1.03, .04, OFF + .042), a + ax[2] * .008, b, c + ax[1] * .05 + ax[2] * .100], (7, 5, 3)[q]), (.016, .007), (6, 4, 3)[q], m=k, w="head", slot="steel", up=V3(1, 0, 0)); m.add(k.both())
    return worn(B, rigid(B, m, both(c + ax[2] * .06), .185), None, noears=1, mats={"acc": ["plain", .38, 0], "dark": ["leather", .7, 0], "steel": ["plain", .3, 1]})
@acc("earmuffs")
def earmuffs(B, q, id):
    """Two pads of thick wool on a thin band: a full round body with soft swellings, darker between them."""
    m = Mesh(); c, ax = cup_axes(B); hoop_band(B, q, m, 1.44, .04, lambda k: OFF + lerp(.026, .014, k), lambda k: .028, lambda k: .014, "acc", tone=.62, n=(21, 13, 9, 7), seg=(6, 4, 3, 3)); h = Mesh(); seg, rows = ((22, 11), (13, 7), (8, 4), (6, 3))[q]; A = V3(.158, .166, .096); R = []; M_ = 34; D = [V3(math.sqrt(1 - z * z) * math.cos(i * 2.399963), math.sqrt(1 - z * z) * math.sin(i * 2.399963), z) for i, z in [(i, 1 - (2 * i + 1) / M_) for i in range(M_)]]
    def puff(d): e = sorted(math.acos(max(-1, min(1, float(d @ x)))) for x in D)[:2]; return min(1, (e[1] - e[0]) * 3.2) ** .6 if q < 2 else .6      # 0 in the furrows, 1 on a swelling
    for j in range(1, rows):
        a = pi * j / rows; R.append(h.ring([d * A * (.93 + .12 * puff(d)) + V3(0, 0, .066) for d in [V3(math.sin(a) * math.cos(TAU * (i + .5 * (j % 2)) / seg), math.sin(a) * math.sin(TAU * (i + .5 * (j % 2)) / seg), -math.cos(a)) for i in range(seg)]], "head"))
    for a, b in zip(R, R[1:]): h.bridge(a, b, slot="acc", tone=1.06)
    def shade(p): v = p * V3(1 if p[0] > 0 else -1, 1, 1) - (c + ax[2] * .066); d = V3(v @ ax[0], v @ ax[1], v @ ax[2]) / A; return .42 * (1 - puff(unit(d))) if np.linalg.norm(d) < 1.35 else 0
    h.cap(R[0], slot="acc", tone=1.06); h.cap(R[-1], lift=.010, slot="acc", tone=1.06); put(h, c, ax); m.add(h.both()); o, kw = worn(B, rigid(B, m, both(c + ax[2] * .06), .19), None, noears=1, mats={"acc": ["fleece", .98, 0]}); return o, dict(kw, ao=[Dark(shade, .10)])
@acc("shades_up")
def shades_up(B, q, id):
    """Sunglasses pushed up into the hair."""
    m = Mesh(); n = (18, 12, 7, 4)[q]; ph0 = .74
    def at(x, y, d): t = x / .40; ph = ph0 - y * 2.25; k = math.sin(ph0) / math.sin(max(.2, ph)); return B.at_ph(t * .95 * lerp(1, k, .5), ph, OFF + .046 + d)
    L = [at(.155 + math.cos(a) * .122, math.copysign(abs(math.sin(a)) ** .85, math.sin(a)) * (.082 if math.sin(a) > 0 else .104) - .010 * math.cos(a), .030) for a in [TAU * i / n for i in range(n)]]; o = Mesh()
    ring_(L, .0150, (6, 4, 3, 3)[q], "acc", o); c = o.vert(np.mean(L, axis=0) + unit(np.mean(L, axis=0) - B.SC) * .014, "head"); r = o.ring(L, "head"); [o.face((r[i], r[(i + 1) % n], c), slot="black") for i in range(n)]
    e = B.mark["earL"]; a0, a1 = at(.272, .030, .030), at(.300, .010, .020); d0, d1 = unit(a1 - B.SC), unit(V3(e[0], e[1] + .05, e[2] - .02) - B.SC); w_ = math.acos(float(d0 @ d1)); A_ = [a0, a1]
    for k in (.33, .66, 1): d = (d0 * math.sin((1 - k) * w_) + d1 * math.sin(k * w_)) / math.sin(w_); t1, ph = math.atan2(d[0], d[2]), math.acos(d[1]); A_.append(B.SC + d * (B.radius(t1, ph) + lerp(OFF + .052, .030, k ** 2)))      # straight from the glass to the ear, over the hair
    tube(spline(A_, (9, 6, 4, 2)[q]), (.010, .024), (6, 4, 3, 3)[q], caps=(q < 3, q < 3), m=o, w="head", slot="acc", up=V3(1, 0, 0)); m.add(o.both()); tube([at(-.040, .030, .030), at(0, .038, .036), at(.040, .030, .030)][::1 if q < 3 else 2], .0110, (6, 4, 3, 3)[q], m=m, w="head", slot="acc", up=V3(0, 0, 1))
    return worn(B, m, (0, .93), mats={"acc": ["plain", .28, 0], "black": ["plain", .06, 0]})

# ---------- round the neck ----------
def neckline(B, drop, n, off=.060, neck_off=.014, h=.030, soft=2.1):
    """A chain as it hangs: close to the neck behind, over the collar bones, lowest in front: n points all the way round, evenly spaced. soft: how round it hangs in front (1 = pointed, 2 = a bow). drop: how far below the foot of the neck."""
    k = 60; P = []; f = B.neck(0, 0, 0); T = B.tree(("torso", "neck"))[0]
    for i in range(k):
        t = TAU * i / k; a = abs((t + pi) % TAU - pi); s = smooth(1.75, .0, a); hh = lerp(h, -drop, smooth(2.0, 0.0, a) ** 1.35)
        if a > 1.35: p = B.neck(t, lerp(h, hh, 1), neck_off + .012 * smooth(2.4, 1.4, a)); P.append(p); continue
        y = f[1] + hh; x = math.sin(t) * lerp(.24, .05 + .19 * smooth(0, 1.1, a), smooth(1.35, .6, a)) ; g = T.ray_cast(Vector((x, y, 2)), Vector((0, 0, -1)), 3); p = np.array(g[0]) if g[0] is not None else B.neck(t, hh, 0); nn = np.array(g[1]) if g[1] is not None else V3(0, 0, 1); P.append(p + unit(nn * V3(1, .3, 1)) * lerp(neck_off + .012, off, smooth(1.35, .75, a)))
    P = np.array(P); A = np.array([abs((TAU * i / k + pi) % TAU - pi) for i in range(k)]); e = P[int(np.argmin(np.abs(A - 1.2)))]
    for i in np.nonzero(A < 1.2)[0]:      # in front it hangs in a bow over the chest
        a = (TAU * i / k + pi) % TAU - pi; x = abs(e[0]) * math.sin(a / 1.2 * pi / 2); y = lerp(P[0, 1], e[1], abs(math.sin(a / 1.2 * pi / 2)) ** soft); g = T.ray_cast(Vector((x, y, 2)), Vector((0, 0, -1)), 3)
        if g[0] is not None: P[i] = np.array(g[0]) + unit(np.array(g[1]) * V3(1, .3, 1)) * lerp(neck_off + .012, off, smooth(1.35, .75, A[i]))
    for _ in range(3): P = (np.roll(P, 1, 0) + 2 * P + np.roll(P, -1, 0)) / 4
    Q = np.vstack([P, P[:1]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; g = np.linspace(0, L[-1], n, endpoint=False); return [np.array([np.interp(x, L, Q[:, c]) for c in range(3)]) for x in g], L[-1]
def lace(*ids):
    def deco(fn):
        for id in ids: part("necklace:" + id)(lambda B, q, id=id, fn=fn: fn(B, q, id)); OWNER["necklace:" + id] = "headgear_small"
        return fn
    return deco
def on_body(B, m): return m.weigh(lambda p: B.weights(p, ("neck", "torso")))
def links(B, q, m, drop, soft, slot="metal"):
    if q < 2:      # a turned cord of metal: three edges wind round it, so that it glitters in short pieces
        k = (84, 48)[q]; P, L = neckline(B, drop, k, off=(.064, .072)[q], soft=soft); R = []; r = (.0135, .0165)[q]; w_ = TAU / 3 * round(k * (.42, .34)[q])
        for i, p in enumerate(P):
            d = unit(P[(i + 1) % k] - P[i - 1]); o = unit(p - V3(0, p[1], -.06)); s_ = unit(np.cross(d, o)); o = np.cross(s_, d); g = w_ * i / k; R.append(m.ring([p + (s_ * math.cos(g + a) + o * math.sin(g + a)) * r for a in (0, TAU / 3, TAU * 2 / 3)], "chest"))
        for i in range(k - 1): [m.face((R[i][j], R[i][(j + 1) % 3], R[i + 1][(j + 1) % 3], R[i + 1][j]), slot, (1.12, .70, .92)[j]) for j in range(3)]
        t = round(k * (.42, .34)[q]) % 3; [m.face((R[-1][j], R[-1][(j + 1) % 3], R[0][(j + 1 + t) % 3], R[0][(j + t) % 3]), slot, (1.12, .70, .92)[j]) for j in range(3)]
    else: P, L = neckline(B, drop, (0, 0, 16, 10)[q], off=.076, soft=soft); ring_(P, .015, 3, slot, m, "chest")
    return P
@lace("chain", "pendant", "locket")
def chain(B, q, id):
    m = Mesh(); drop = .30 if id == "chain" else .27; P = links(B, q, m, drop, 2.1 if id == "chain" else 1.4); low = min(P, key=lambda p: p[1]); n = unit(V3(0, .15, 1)); ax = (V3(1, 0, 0), np.cross(n, V3(1, 0, 0)), n); c = low + V3(0, -.012, (.016, .030, .034, .034)[q]); meta = {}
    if id == "pendant":
        s = [(.0, .012), (.026, -.030), (.030, -.056), (.018, -.082), (0, -.090), (-.018, -.082), (-.030, -.056), (-.026, -.030)][::-1]; S = [V3(x, y, 0) for x, y in (s if q < 2 else s[::2])]; o = Mesh(); a = o.ring([p * V3(.86, 1, 1) + V3(0, 0, .010) for p in S], "chest"); k = o.vert(V3(0, -.050, .026), "chest"); [o.face((a[i], a[(i + 1) % len(a)], k), "acc", 1 - .14 * (i % 2)) for i in range(len(a))]; o = flat_faces(o)
        if q < 3: ring_([p + V3(0, 0, .008) for p in S], .0068, (5, 4, 3)[q], "metal", o, "chest"); o.cap(o.ring([p + V3(0, 0, .002) for p in S][::-1], "chest"), slot="metal")
        put(o.map(lambda p: p * 1.25), c, ax); m.add(rigid(B, o, [c])); meta = dict(mats={"acc": ["plain", .08, 0]})
    if id == "locket":
        k = (18, 12, 8, 6)[q]; S = [V3(.0032 * 16 * math.sin(a) ** 3, .0034 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) - .050, 0) for a in [TAU * i / k for i in range(k)]][::-1]; o = Mesh(); slab(S, .015, "metal", o, "chest", dome=.010)
        if q == 0: ring_([V3(0, -.050, 0) + (p - V3(0, -.050, 0)) * .70 + V3(0, 0, .0215) for p in S], .0032, 4, "metal", o, "chest", tone=.75); ball((0, .004, .008), (.008, .010, .006), 6, 4, w="chest", m=o, slot="metal")
        put(o, c, ax); m.add(rigid(B, o, [c]))
    return small(B, on_body(B, m), **meta)
@lace("pearls", "beads")
def strung(B, q, id):
    """A string of pearls or wooden beads, largest in front, small at the nape where the collar lies."""
    big = id == "beads"; r0 = .043 if big else .030; m = Mesh(); drop = .27 if big else .13; D, L = neckline(B, drop, 240, off=.050 + r0 * .7, neck_off=.010 + r0 * .30, h=.045 if not big else .03); f = (1.0, 1.18, 1.7, 0)[q]; mats = {"metal": ["plain", .20, 0], "acc": ["wood", .45, 0], "cream": ["wood", .5, 0], "wood": ["wood", .45, 0]}
    if q == 3: ring_(D[::20], r0 * .9, 3, "metal" if not big else "acc", m, "chest"); return small(B, on_body(B, m), mats=mats)
    size = lambda s_: r0 * f * lerp(1, .68, smooth(.22, .70, s_ / (L / 2))); S = [0.0]
    while S[-1] + size(S[-1]) * 2 < L / 2 - .3 * size(L / 2): S.append(S[-1] + (size(S[-1]) + size(S[-1] + size(S[-1]) * 2)) * .97)
    S = np.array(S) * (L / 2) / (S[-1] + (size(L / 2) if len(S) % 2 else 0)); PR = ([(0, -.97), (.76, -.64), (1, 0), (.76, .64), (0, .97)], [(0, -.97), (.90, -.46), (.90, .46), (0, .97)], [(0, -1), (.95, 0), (0, 1)]); P = [np.array(p) for p in D]; C = []
    for i, s_ in [(i, s_) for i, s_ in enumerate(S)] + [(-i, L - s_) for i, s_ in enumerate(S) if i and L - s_ > s_ + .5 * size(s_)]:
        j = int(round(s_ / L * 240)) % 240; p, r = P[j], size(min(s_, L - s_)); d = unit(P[(j + 3) % 240] - P[j - 3]); u = unit(np.cross(d, V3(0, .2, 1))); C.append(p); back = min(s_, L - s_) > L * .27; lathe([(a * r, b * r) for a, b in PR[min(2, q + back)]], (6, 5, 4)[q], ("acc", "wood", "cream")[i % 3] if big else "metal", m, "chest", at=p, ax=(u, np.cross(d, u), d))
    m = on_body(B, m); C_ = np.array(C); T = [B.weights(p, ("neck", "torso")) for p in C]; m.w = [T[int(np.argmin(((C_ - p) ** 2).sum(axis=1)))] for p in m.v]; return small(B, rigid(B, m, C), mats=mats)
@lace("choker")
def choker(B, q, id):
    """A velvet band close round the neck with a small round charm."""
    m = Mesh(); n = (32, 18, 12, 8)[q]; T_ = [TAU * i / n for i in range(n)]; h = lambda t: lerp(.095, .110, .5 - .5 * math.cos(t)); R = [m.ring([B.neck(t, h(t) + y, d) for t in T_], "neck") for y, d in (((-.026, .004), (-.026, .014), (0, .017), (.026, .014), (.026, .004)) if q < 2 else ((-.028, .014), (.028, .016)))]; [m.bridge(a, b, slot="acc") for a, b in zip(R, R[1:])]; m = on_body(B, m)
    if q < 3: p = B.neck(0, h(0) - .030, .020); o = Mesh(); lathe([(0, -.004), (.020, -.002), (.022, .004), (.014, .008), (0, .010)] if q < 2 else [(.022, 0), (0, .008)], (10, 7, 5)[q], "metal", o, "chest", at=p + V3(0, -.020, .004), ax=(V3(1, 0, 0), Y, V3(0, 0, 1))); q < 2 and ring_([p + V3(math.cos(a) * .008, .004 + math.sin(a) * .008, .003) for a in [TAU * i / 6 for i in range(6)]], .0028, 3, "metal", o, "chest"); m.add(rigid(B, on_body(B, o), [p]))
    return small(B, m, mats={"acc": ["suede", .85, 0]})
