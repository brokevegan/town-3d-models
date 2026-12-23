# Town people: hats, glasses, earrings, things in the hair, beards. HOW TO ADD ONE
#   1. @part("hat:beanie"): ids from js/cast2/parts.js. fn(B, q) -> (mesh, options), like clothes.py.
#   2. Never type positions on the face: use landmarks  B.mark["eyeL" | "bridge" | "earL" | "chin" | "crown"]  and the head map
#      B.on_head(t, y, d)  (t = angle round the head, 0 ahead; y = 0 chin … 1 crown; d = distance off the skin).
#   3. Hats sit HAT = .055 off the skin (room for the pressed hair) and end with   meta=dict(limit=limit_of(B, mesh))  : the app then
#      presses every hairstyle into the hat's inside, so nothing can poke through. Buns and tails on top are left out ("updo").
#   4. Glasses: meta=dict(nose=1): the front moves with the nose somebody has, the temples stay at the ears.
#   5. Everything follows face shape, age and build by itself. Check with fit.py; it must report no failure.
from core import *
from sdf import *
PARTS = {}; HAT = .055; pi = math.pi
def part(*names):
    def deco(fn):
        for n in names: PARTS[n] = (lambda B, q, n=n: fn(B, q, n.split(":")[1])) if len(names) > 1 else fn; OWNER[n] = fn.__module__
        return fn
    return deco
def edge(front, side, back):
    """Height of a hat's rim round the head."""
    f = table([(0, front), (.5, lerp(front, side, .22)), (1.1, lerp(front, side, .8)), (1.55, side), (2.2, lerp(side, back, .7)), (pi, back)]); return lambda t: float(f(abs((t + pi) % (2 * pi) - pi))[0])
def dome(B, line, off, n=32, rows=9, slot="hat", m=None, tone=1.0, start=0.0, reg="hat"):
    """Cloth over the head from the crown down to line(t); off(t, s): how far off the skin (s = 0 crown … 1 rim). -> mesh, rings"""
    m = m or Mesh(); G = []; T = [2 * pi * i / n for i in range(n)]; off = off if callable(off) else (lambda t, s, k=off: k)
    for k in range(1, rows + 1): s = lerp(start, 1, k / rows); G.append(m.ring([B.at_ph(t, B.ph_of(t, line(t)) * s, off(t, s)) for t in T], "head"))
    for a, b in zip(G, G[1:]): m.bridge(b, a, slot=slot, reg=reg, tone=tone)
    if start == 0: c = m.vert(B.SC + V3(0, B.radius(0, 0) + off(0, 0), 0), "head"); [m.face((G[0][i], G[0][(i + 1) % n], c), slot=slot, reg=reg, tone=tone) for i in range(n)]
    return m, G
def limit_of(B, m, nt=24, np_=12, most=2.3, gap=.012):
    """How far from the middle of the skull hair may reach inside this hat, by direction; below the rim it opens gently."""
    t = m.bvh(); R = []
    for j in range(np_):
        ph = most * j / (np_ - 1)
        for i in range(nt): a = 2 * pi * i / nt; d = V3(math.sin(ph) * math.sin(a), math.cos(ph), math.sin(ph) * math.cos(a)); h = t.ray_cast(Vector(B.SC + d * .15), Vector(d)); R.append(h[3] + .15 - gap if h[0] is not None else None)
    for i in range(nt):
        for j in range(1, np_):
            if R[j * nt + i] is None: a = 2 * pi * i / nt; ph = most * j / (np_ - 1); R[j * nt + i] = max(R[(j - 1) * nt + i] or 9, B.radius(a, ph) + .02) + .075
    return dict(t=nt, p=np_, max=most, r=[round(float(x or 9), 3) for x in R])
def hat_uv(B): return lambda p, a, c: (lambda t, f: ((t + round((f - t) / (2 * pi)) * 2 * pi) * .33, p[1]))(math.atan2(p[0] - B.SC[0], p[2] - B.SC[2]), math.atan2(c[0] - B.SC[0], c[2] - B.SC[2]))

@part("hat:beanie")
def beanie(B, q):
    """Example of a hat: knitted, with a turned-up cuff and a little slack at the back of the crown."""
    ln = edge(.70, .56, .40); n, r = [(40, 9), (24, 6), (14, 4), (8, 3)][q]; slack = lambda t, s: HAT + .070 * gauss(s - .35, .34) * (.55 + .45 * -math.cos(t)) + .010 * math.sin(t * 5 + 1) * gauss(s - .45, .25)
    m, G = dome(B, ln, slack, n, r); inner = m.copy(); up = lambda t: ln(t) + .135
    T = [2 * pi * i / n for i in range(n)]; S_ = [(0, .058), (-.012, .070), (.0, .090), (.5, .098), (.93, .094), (1.0, .080), (.98, .064)] if q < 2 else [(0, .06), (.1, .092), (1, .085), (.98, .064)]
    R = [m.ring([B.on_head(t, lerp(ln(t), up(t), k), d) for t in T], "head") for k, d in S_]
    for a, b in zip(R, R[1:]): m.bridge(a, b, slot="hat", reg="hat", tone=.97)
    return m, dict(uv=hat_uv(B), noao=q > 1, meta=dict(limit=limit_of(B, inner), mats={"hat": ["rib", .92]}))

def rim(P, r, m, slot="frame", seg=6):
    """A closed wire along points P."""
    n = len(P); c = np.mean(P, axis=0); R = []
    for i in range(n): t = unit(P[(i + 1) % n] - P[i - 1]); o = unit(P[i] - c - t * np.dot(P[i] - c, t)); b = np.cross(t, o); R.append(m.ring([P[i] + (o * math.cos(a) + b * math.sin(a)) * r for a in [2 * pi * k / seg for k in range(seg)]], "head"))
    for i in range(n): m.bridge(R[i], R[(i + 1) % n], slot=slot, reg="glasses")
def spectacles(B, q, shape, wire=.0085, lens=None):
    """Glasses from the shape of one lens (function of an angle -> x, y in body units, x away from the nose). lens: the slot of tinted lenses; clear ones are not drawn."""
    m = Mesh(); seg = [6, 4, 3, 3][q]; n = [26, 14, 8, 6][q]; e, br, ear = B.mark["eyeL"], B.mark["bridge"], B.mark["earL"]; z0 = br[2] + .019; cx, cy = e[0], e[1] - .012; bow = lambda x: -.30 * x * x  # the front follows the curve of the face
    L = [(lambda x, y: V3(cx + x, cy + y, z0 + bow(cx + x)))(*shape(2 * pi * i / n)) for i in range(n)]; rim(L, wire, m, seg=seg)
    if lens: c = m.vert(np.mean(L, axis=0) + V3(0, 0, .008), "head"); r = m.ring(L, "head"); [m.face((r[i], r[(i + 1) % n], c), slot=lens, reg="glass") for i in range(n)]
    out = max(L, key=lambda p: p[0] - .8 * abs(p[1] - cy - .058)); hinge = V3(out[0] + .010, out[1] + .012, out[2] - .010); side = V3(max(ear[0] + .010, hinge[0]), ear[1], ear[2]); P = spline([out, hinge, lerp(hinge, side, .5) + V3(.012, .006, 0), side, side + V3(-.012, -.070, -.085)], [12, 7, 4, 3][q]); P = [p if p[2] > z0 - .05 else (lambda q_, n_, d, f: q_ + n_ * max(d, wire + .003))(*B.near(p, ("head",))) for p in P]; tube(P, lambda t: (wire * .75, wire * 1.25), seg, m=m, w="head", slot="frame", reg="glasses", up=V3(0, 1, 0))
    m = m.both(); inn = min(L, key=lambda p: p[0] + abs(p[1] - cy - .02) * .5); B0 = spline([inn, V3(0, inn[1] + .012, z0 + .004), inn * V3(-1, 1, 1)], [9, 5, 3, 3][q]); tube(B0, wire * .95, seg, m=m, w="head", slot="frame", reg="glasses", up=V3(0, 0, 1))
    if q == 0: # pads that rest on the sides of the nose
        for s in (1, -1): p = V3(s * (inn[0] - .010), inn[1] - .030, z0 - .020); ball(p, (.008, .018, .012), 8, 5, w="head", m=m, slot="glass", reg="glasses"); tube([p + V3(0, 0, .008), inn * V3(s, 1, 1) + V3(0, -.012, 0)], .003, 4, m=m, w="head", slot="metal", reg="glasses")
    return m, dict(noao=True, asis=False, meta=dict(nose=1))
@part("glasses:round")
def round_glasses(B, q): return spectacles(B, q, lambda a: (math.cos(a) * .096, math.sin(a) * .092))
