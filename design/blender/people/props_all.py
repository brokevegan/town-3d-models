# Town people: the things they hold and carry (tools, letters, baskets, crates, plates, cakes …).
# HOW IT WORKS
#   Every thing is modelled standing upright in centimetres: y up, +z away from the person, x = the person's left. `@thing(id, hold)` on a
#   function of the level of detail q (1 near, 2 middle, 3 far) that returns a Kit. hold = one of HOLDS below: how the arms carry it.
#   HOLDS are little arm poses (clips "hold_…", built from this file: `props_all.py poses`); from them the script works out where the thing sits
#   in the hand, so that shaft, handle or plate really lies in the fingers. The app gets meta["grip"] = bone, at, turn (thing -> hand bone),
#   pose, arms, and for the clips: hand / hand2 = where the right / left hand holds it (in the thing's own body units), up = keep upright.
#   meta["cols"] = colour of each slot (figure.js: propMesh has to use them), meta["mats"] = its surface.
#   Containers and contents are separate functions: basket(), crate(), sack(), plate(), cake() … + dome() / rows() of any content.
#   Whatever cannot be seen from outside is cut away by itself, so contents may simply be piled up.
# RUN (online):  any.py --online design/blender/people/build.py props_all            all things -> out/people-props_all.bin
#                any.py --online design/blender/people/props_all.py poses            the arm poses -> out/people-clips_props.bin
#                any.py --online design/blender/people/props_all.py look id id …     pictures of things -> out/props-look.jpg   (l=2 level, cols=6)
#                any.py --online design/blender/people/props_all.py worn id id …     in the hands of five people -> out/props-worn.jpg
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from props import *
import rig
from rig import tau, sin, cos, pi
CM = 1 / 29; AD, PN = ARM_DIR, -unit(V3(1, 1, 0))      # left hand at rest: towards the fingertips, out of the palm
LIMIT = {1: 1500, 2: 300, 3: 130}

# ---------- colours: name -> (colour, surface, roughness, metal) ----------
PAL = {k: (v + ("plain", .55, 0)[len(v) - 1:]) for k, v in {
    "wicker": ("#C4934E", "straw", .80), "wicker2": ("#A3743A", "plain", .75), "reed": ("#D8B06A", "plain", .7), "wood": ("#B98550", "wood", .62), "wood2": ("#D6AE78", "wood", .66), "wood3": ("#7D5433", "wood", .6), "end": ("#E2C290", "plain", .8), "bark": ("#6B4C34", "suede", .95),
    "kraft": ("#C49A66", "plain", .88), "kraft2": ("#A67E4E", "plain", .9), "card": ("#C89B66", "plain", .9), "tape": ("#E3C998", "plain", .35), "paper": ("#FBF6EA", "plain", .85), "paper2": ("#EADFC8", "plain", .9), "ink": ("#3A4766", "plain", .8), "linen": ("#F1E9D8", "canvas", .9), "jute": ("#D0B384", "canvas", .95), "string": ("#D9BE8C", "plain", .9),
    "steel": ("#B4BCC6", "plain", .32, 1), "iron": ("#5B626C", "plain", .5, 1), "zinc": ("#A9B4BC", "plain", .42, 1), "brass": ("#D9A441", "plain", .28, 1), "chrome": ("#DADFE6", "plain", .12, 1),
    "red": ("#CF3B34", "plain", .42), "blue": ("#3567B8", "plain", .42), "green": ("#3E8E52", "plain", .45), "yellow": ("#F2BE33", "plain", .45), "white": ("#FAF7F0", "plain", .5), "black": ("#2B2A30", "plain", .5), "rubber": ("#3A3A40", "plain", .85), "leather": ("#8E5630", "leather", .5), "leather2": ("#5F3A24", "leather", .55),
    "china": ("#F8F6EF", "plain", .16), "china2": ("#3F6CB0", "plain", .18), "glass": ("#D8ECF0", "plain", .05), "clay": ("#B9603C", "plain", .6), "mint": ("#8CC9B0", "plain", .4),
    "crust": ("#C5843C", "suede", .75), "crust2": ("#E2B06A", "suede", .8), "crust3": ("#8B5228", "suede", .7), "crumb": ("#F4E2BA", "suede", .9), "flour": ("#F7F0E0", "suede", .95), "bretz": ("#96501F", "plain", .32),
    "tomato": ("#D93A26", "plain", .26), "leaf": ("#4F8F3C", "plain", .6), "leaf2": ("#86B94E", "plain", .6), "leaf3": ("#2F6A35", "plain", .6), "carrot": ("#EE7B22", "plain", .5), "potato": ("#A97A40", "suede", .85),
    "apple": ("#C9302B", "plain", .22), "apple2": ("#E3B23A", "plain", .25), "plum": ("#5B3476", "plain", .42), "cherry": ("#A3182C", "plain", .12), "berry": ("#3C4C92", "plain", .5), "berry2": ("#5566A8", "plain", .55), "berry3": ("#232B55", "plain", .6), "straw1": ("#DB2B37", "plain", .28), "seed": ("#F3D98C", "plain", .6), "corn": ("#F6C935", "plain", .38), "husk": ("#A3C35E", "plain", .65), "salad": ("#B4DA70", "plain", .5), "cabbage": ("#C3DDA0", "plain", .5), "cabbage2": ("#8DBB74", "plain", .55), "pumpkin": ("#E67A20", "plain", .4), "pumpkin2": ("#C95F15", "plain", .5), "cap": ("#8C5530", "plain", .5), "gill": ("#E9D7B2", "plain", .8), "egg": ("#E3B78E", "plain", .5), "egg2": ("#F6ECDD", "plain", .5), "wheat": ("#E2B450", "plain", .75), "wheat2": ("#C8923A", "plain", .8), "oat": ("#E9D9A6", "plain", .8), "petal": ("#F5B921", "plain", .55), "petal2": ("#E28F16", "plain", .55), "hay": ("#DCC27A", "plain", .9), "wool": ("#FBF5E8", "fleece", .97),
    "icing": ("#FFFBF2", "plain", .45), "sponge": ("#EBC67E", "suede", .9), "choc": ("#5A3220", "plain", .4), "sponge2": ("#7A4528", "suede", .9), "sponge3": ("#C07A3A", "suede", .9), "cream": ("#FFF6E2", "plain", .4), "cheese": ("#F6DC92", "plain", .5), "baked": ("#D9963F", "suede", .65), "baked2": ("#B9712B", "suede", .65), "jam": ("#A81E30", "plain", .12), "pink": ("#F29BB0", "plain", .4), "vanilla": ("#FBE7A8", "plain", .4), "applef": ("#F3DE98", "plain", .4), "crumbO": ("#EFB05A", "suede", .9), "rye": ("#6E4326", "suede", .85), "ryecrumb": ("#A87B4E", "suede", .9), "seedG": ("#7E9A4C", "plain", .6), "seedB": ("#4A4148", "plain", .6), "napkin": ("#D9534A", "cotton", .85), "napkin2": ("#FBF5EA", "cotton", .85),
    "soupR": ("#D8432A", "plain", .2), "soupO": ("#EF9028", "plain", .22), "soupV": ("#E3A83C", "plain", .18), "soupM": ("#CBAE86", "plain", .25), "gravy": ("#6B3A1E", "plain", .15), "juiceA": ("#E2A335", "plain", .1), "juiceS": ("#F2D272", "plain", .1), "lemonade": ("#F5E67E", "plain", .1), "shake": ("#F4A6BC", "plain", .25), "icecoffee": ("#A8744A", "plain", .15), "cocoa": ("#7B4A2D", "plain", .3), "water": ("#A9D8EE", "plain", .06), "lemon": ("#F8DA45", "plain", .4), "lime": ("#A8CF5A", "plain", .4), "cucumber": ("#D3E7A6", "plain", .45), "redcab": ("#8E4A8A", "plain", .5), "patty": ("#7A5230", "suede", .85), "cheddar": ("#F4B63C", "plain", .4), "cheese2": ("#F3CF62", "plain", .45), "olive": ("#5B6632", "plain", .3), "feta": ("#FFFDF6", "plain", .7),
    "coffee": ("#3B2115", "plain", .12), "crema": ("#B97F48", "plain", .4), "milk": ("#FDFAF2", "plain", .3), "skin": ("#E0A888", "plain", .55),
}.items()}
POOL = {"sole": "#EFE8DA", "metal": "#C9CDD6", "white": "#FBF8F1", "dark": "#3A3340", "leather": "#8C5A34", "wood": "#B9854F", "red": "#C93A3A", "green": "#3B8F55", "blue": "#2F6BD0", "steel": "#AEB6C2", "straw": "#DDBB66", "glass": "#DDEBF2", "cream": "#F6EBD2", "gold": "#E8B437", "black": "#26232B", "apron": "#FAF6EC", "yellow": "#F2C230", "button": "#EFE9DC"}
rgb = lambda h: V3(*(int(h[i:i + 2], 16) for i in (1, 3, 5)))
def rot(x=0, y=0, z=0): return rig.ry(math.radians(y)) @ rig.rx(math.radians(x)) @ rig.rz(math.radians(z))
def dirs(d, up=V3(0, 1, 0)):
    """A turn that brings +y to direction d."""
    y = unit(np.array(d, float)); x = np.cross(y, up); x = unit(x) if np.linalg.norm(x) > 1e-3 else V3(1, 0, 0); return np.column_stack([x, y, np.cross(x, y)])

class Kit(Mesh):
    """A mesh with a colour name per face and, for woven or grained surfaces, cloth coordinates per corner. Built in centimetres."""
    def __init__(s, q=1): super().__init__(); s.u, s.q, s.hand, s.hand2 = [], q, None, None
    def n(s, a, b=None, c=None): return a if s.q < 2 else (b if b is not None else max(3, a // 2)) if s.q == 2 else (c if c is not None else b if b is not None else max(3, a // 3))
    def face(s, idx, slot="wood", tone=1.0, reg=""):
        k = len(s.f); super().face(idx, slot, tone, ""); s.u += [None] * (len(s.f) - k)
    def put(s, o, at=(0, 0, 0), R=None, k=1.0):
        """Adds another Kit, turned by R, k times as big (a number or three), moved to `at`."""
        n = len(s.v); R = np.eye(3) if R is None else R; at = np.array(at, float); s.v += [R @ (p * k) + at for p in o.v]; s.w += list(o.w); s.f += [tuple(i + n for i in f) for f in o.f]; s.a += list(o.a); s.u += list(o.u) if hasattr(o, "u") else [None] * len(o.f); return s
    def tint(s, fn):
        """fn(face centre, colour, tone) -> (colour, tone)"""
        s.a = [(*fn(np.mean([s.v[i] for i in f], axis=0), a[0], a[1]), "") for f, a in zip(s.f, s.a)]; return s
    def tex(s, mode="box", g=1, k=1.0, shift=None, only=None):
        """Cloth coordinates (body units): "box" from the nearest side, "cyl" wound round axis g; the grain runs along axis g."""
        if s.q > 1: return s
        sh = shift if shift is not None else (.37 * (len(s.f) % 7), .23 * (len(s.f) % 5)); a, b = [i for i in range(3) if i != g]
        for j, f in enumerate(s.f):
            if s.u[j] is not None or (only and s.a[j][0] not in only): continue
            P = np.array([s.v[i] for i in f]) * CM * k
            if mode == "cyl":
                R = max(np.hypot(P[:, a], P[:, b]).mean(), 1e-4); t0 = math.atan2(P[:, b].mean(), P[:, a].mean()); t = np.array([math.atan2(p[b], p[a]) for p in P]); t = t0 + (t - t0 + pi) % tau - pi; s.u[j] = [(float(x) * R + sh[0], float(p[g]) + sh[1]) for x, p in zip(t, P)]
            else:
                N = np.abs(np.cross(P[1] - P[0], P[2] - P[0])) if len(P) == 3 else np.abs(np.cross(P[2] - P[0], P[3] - P[1])); x = int(np.argmax(N)); vv = g if x != g else a; uu = [i for i in range(3) if i not in (x, vv)][0]; s.u[j] = [(float(p[uu]) + sh[0], float(p[vv]) + sh[1]) for p in P]
        return s
    # ---- forms
    def grid(s, fn, nu, nv, slot="wood", tone=1.0, wrap=False, poles=(False, False)):
        """A surface fn(u, v) with u, v = 0..1. wrap: u runs round. poles: v = 0 / v = 1 is a single point. slot, tone: values or functions of (u, v)."""
        rows = []
        for j in range(nv + 1):
            v = j / nv
            if (j == 0 and poles[0]) or (j == nv and poles[1]): rows.append([s.vert(fn(0, v), "root")] * (nu + (not wrap))); continue
            rows.append([s.vert(fn(i / nu, v), "root") for i in range(nu + (not wrap))])
        for j in range(nv):
            for i in range(nu):
                k = (i + 1) % nu if wrap else i + 1; c = ((i + .5) / nu, (j + .5) / nv); s.face((rows[j][i], rows[j][k], rows[j + 1][k], rows[j + 1][i]), slot(*c) if callable(slot) else slot, tone(*c) if callable(tone) else tone)
        return rows
    def surf(s, *a, **kw): s.grid(*a, **kw); return s
    def lathe(s, prof, seg=16, slot="wood", tone=1.0, sq=(1, 1), wob=None, at=(0, 0, 0), arc=None):
        """prof: (radius, height[, colour[, tone]]) from bottom to top; the colour belongs to the stretch that ends there. wob(angle, r, y) -> factor for r. arc: only from..to degrees."""
        a0, a1 = (math.radians(arc[0]), math.radians(arc[1])) if arc else (0, tau); m = seg + 1 if arc else seg; rows, sl, tn = [], slot, tone; at = np.array(at, float); st = []
        for p in prof:
            sl = p[2] if len(p) > 2 and p[2] else sl; tn = p[3] if len(p) > 3 else tone; st.append((sl, tn))
            if p[0] < 1e-6: rows.append([s.vert(at + V3(0, p[1], 0), "root")] * m); continue
            rows.append([s.vert(at + V3(math.cos(a) * p[0] * sq[0] * (w := wob(a, p[0], p[1]) if wob else 1), p[1], math.sin(a) * p[0] * sq[1] * w), "root") for a in [a0 + (a1 - a0) * i / seg for i in range(m)]])
        for j in range(len(rows) - 1):
            for i in range(seg): k = (i + 1) % m; s.face((rows[j][i], rows[j + 1][i], rows[j + 1][k], rows[j][k]), *st[j + 1])
        return s
    def rod(s, P, r, seg=6, slot="wood", tone=1.0, n=None, flat=1.0, up=V3(0, 1, 0), caps=(True, True), twist=0, rnd=0):
        """A rod along points P. r: number, or function of 0..1. n: that many points on a smooth curve. twist: turns of an angular section (rope). rnd: rounded ends, that many extra rings."""
        P = [np.array(p, float) for p in P]; P = spline(P, n) if n else P; m = len(P); fr = frames(P, up); rings = []; L = np.concatenate([[0], np.cumsum([np.linalg.norm(P[i + 1] - P[i]) for i in range(m - 1)])]); L /= max(L[-1], 1e-9)
        def sect(c, f, rr, t): _, sx, uy = f; return [s.vert(c + sx * rr * math.cos(a) + uy * rr * flat * math.sin(a), "root") for a in [tau * (j / seg + twist * t) for j in range(seg)]]
        R = [r(t) if callable(r) else r for t in L]
        if rnd and caps[0]: rings += [sect(P[0] - fr[0][0] * R[0] * math.cos(b), fr[0], R[0] * math.sin(b), 0) for b in [pi / 2 * (i + .55) / (rnd + .55) for i in range(rnd)]]
        for i, p in enumerate(P): rings.append(sect(p, fr[i], R[i], L[i]))
        if rnd and caps[1]: rings += [sect(P[-1] + fr[-1][0] * R[-1] * math.sin(b), fr[-1], R[-1] * math.cos(b), 1) for b in [pi / 2 * (i + 1) / (rnd + .55) for i in range(rnd)]]
        for a, b in zip(rings, rings[1:]):
            for i in range(seg): s.face((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]), slot, tone)
        for k, on in ((0, caps[0]), (-1, caps[1])):
            if on: s.face(rings[k] if k else rings[k][::-1], slot, tone)
        return s
    def rope(s, P, r, slot="wicker2", tone=1.0, n=20):
        """Twisted cane or cord: an angular rod that turns a little with every step."""
        n = s.n(n, max(4, n // 3), max(3, n // 5)); return s.rod(P, r, s.n(4, 3, 3), slot, tone, n=n, twist=(n - 1) * .095 if s.q == 1 else 0, caps=(False, False))
    def ball(s, r, seg=8, rows=5, slot="red", tone=1.0, at=(0, 0, 0), wob=None, R=None):
        """r: number or three radii; wob(direction) -> factor."""
        r = V3(*((r, r, r) if not isinstance(r, tuple) else r)); R = np.eye(3) if R is None else R; at = np.array(at, float)
        def fn(u, v): d = V3(math.sin(pi * v) * math.cos(tau * u), -math.cos(pi * v), math.sin(pi * v) * math.sin(tau * u)); return at + R @ (d * r * (wob(d) if wob else 1))
        s.grid(fn, seg, rows, slot, tone, wrap=True, poles=(True, True)); return s
    def slab(s, c, size, slot="wood", r=.4, tone=1.0, seg=1, R=None, at=None):
        """A board or box with softened edges: centre, size (x, y, z)."""
        m = box((0, 0, 0), size, r if s.q < 3 else 0, seg=seg); R = np.eye(3) if R is None else R; n = len(s.v); s.v += [R @ p + np.array(c, float) for p in m.v]; s.w += [W(root=1)] * len(m.v)
        for f in m.f: s.face(tuple(i + n for i in f), slot, tone)
        return s
    def plank(s, c, size, axis=0, slot="wood2", r=.35, tone=1.0, R=None):
        """A board whose long edges are softened, running along axis."""
        if s.q > 1: return s.slab(c, size, slot, 0, tone, R=R)
        a, b = [i for i in range(3) if i != axis]; R = np.eye(3) if R is None else R; h = np.array(size) / 2; r = min(r, h[a] * .8, h[b] * .8); O = [(h[a], h[b] - r), (h[a] - r, h[b]), (r - h[a], h[b]), (-h[a], h[b] - r), (-h[a], r - h[b]), (r - h[a], -h[b]), (h[a] - r, -h[b]), (h[a], r - h[b])]; L = []
        for e in (-1, 1):
            Q = []
            for x, y in O: p = V3(0, 0, 0); p[axis] = e * h[axis]; p[a] = x; p[b] = y; Q.append(s.vert(np.array(c, float) + R @ p, "root"))
            L.append(Q)
        s.bridge(L[0], L[1], slot=slot, tone=tone); s.face(L[0][::-1], slot, tone * .95); s.face(L[1], slot, tone * .95); return s
    def shape(s, pts, h, slot="red", tone=1.0, side=None, at=(0, 0, 0), R=None, bev=0.0):
        """A flat shape from outline points (x, z), h high, optional bevel."""
        R = np.eye(3) if R is None else R; at = np.array(at, float); c = np.mean(np.array(pts), axis=0); V = lambda y, k: [s.vert(at + R @ V3(c[0] + (x - c[0]) * k, y, c[1] + (z - c[1]) * k), "root") for x, z in pts]; rr = [V(0, 1), V(h - bev, 1)] + ([V(h, 1 - bev / max(np.ptp(np.array(pts)[:, 0]), 1e-6) * 2)] if bev else []); n = len(pts)
        for a, b in zip(rr, rr[1:]):
            for i in range(n): s.face((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]), side or slot, tone)
        for ring, y in ((rr[-1], h), (rr[0], 0)): m = s.vert(at + R @ V3(c[0], y, c[1]), "root"); [s.face((ring[i], ring[(i + 1) % n], m), slot, tone) for i in range(n)]
        return s
    def leaf(s, P, w, slot="leaf", tone=1.0, n=4, fold=.25, up=V3(0, 1, 0), tip=0.0):
        """A leaf along points P, w wide, folded along its middle. tip: how wide it still is at the end (0..1)."""
        P = spline(P, n + 1); fr = frames(P, up); L = []
        for i, p in enumerate(P):
            t = i / n; b = w / 2 * max(tip * t, (math.sin(pi * min(1, .08 + t * .92)) ** .75) * (1 - .25 * t)) if 0 < i < n or tip else w / 2 * (.18 if i == 0 else 0); _, sx, uy = fr[i]; L.append([s.vert(p + sx * b * e + uy * abs(e) * b * fold, "root") for e in (-1, 0, 1)] if b > 1e-6 else [s.vert(p, "root")] * 3)
        for a, b in zip(L, L[1:]):
            for k in (0, 1): s.face((a[k], a[k + 1], b[k + 1], b[k]), slot, tone)
        return s
    def line(s, P, w, slot="ink", tone=1.0, up=V3(0, 0, 1), n=None):
        """A painted line: a flat strip along P that faces `up`."""
        P = [np.array(p, float) for p in P]; P = spline(P, n) if n else P; L = []
        for i, p in enumerate(P): t = unit(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); x = unit(np.cross(up, t)) * w / 2; L.append((s.vert(p - x, "root"), s.vert(p + x, "root")))
        for a, b in zip(L, L[1:]): s.face((a[0], a[1], b[1], b[0]), slot, tone)
        return s

def dome(n, R, y, h, seed=1, jit=.12, r0=.55):
    """n places on a heap: from the middle outwards, highest in the middle. -> [(x, y, z), random numbers]"""
    r = random.Random(seed); out = []
    for i in range(n): rho = R * math.sqrt((i + (r0 if n > 1 else 0)) / n); a = i * 2.39996 + seed; out.append((V3(rho * cos(a) * (1 + r.uniform(-jit, jit)), y + h * (1 - (rho / R) ** 2) + r.uniform(-jit, jit) * h * .4, rho * sin(a) * (1 + r.uniform(-jit, jit))), r))
    return out
def noise(seed, amp=.06, k=1.0):
    """A soft unevenness for ball(): direction -> factor."""
    r = random.Random(seed); T = [(V3(r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)) * 1.6 * k, r.uniform(0, tau)) for _ in range(4)]; return lambda d: 1 + amp * sum(sin(float(np.dot(d, a)) + b) for a, b in T) / 2
def many(k, fn, spots, tilt=25, grow=(.92, 1.1), sink=0.0):
    """Puts fn(q, number) on every place, turned at random."""
    for i, (p, r) in enumerate(spots): k.put(fn(k.q, i), p - V3(0, sink, 0), rot(r.uniform(-tilt, tilt), r.uniform(0, 360), r.uniform(-tilt, tilt)), r.uniform(*grow))
    return k
arch = lambda w, h, y=0, n=9, axis=2, e=1.0: [(V3(0, y + h * sin(pi * i / (n - 1)) ** e, -w * cos(pi * i / (n - 1))) if axis == 2 else V3(-w * cos(pi * i / (n - 1)), y + h * sin(pi * i / (n - 1)) ** e, 0)) for i in range(n)]
circle = lambda r, y=0, n=16, sq=(1, 1): [V3(r * sq[0] * cos(tau * i / n), y, r * sq[1] * sin(tau * i / n)) for i in range(n + 1)]

# ---------- how things are held ----------
def hand(f, th): f = unit(V3(*f)); th = unit(V3(*th) - f * np.dot(V3(*th), f)); return dict(fing=f, back=np.cross(th, f))      # f: from the wrist to the knuckles, th: out of the fist at the thumb
GRIP = { # how the fingers close: (fingers, tips, thumb), index finger, where the held thing lies in the hand (along the fingers, to the thumb, out of the palm)
    "fist": ((.42, .85, .8), (.25, .95), (.31, 0, .120)), "neck": ((.2, .6, 1.2), (.2, .6), (.30, 0, .165)), "glass": ((.2, .4, 1.7), (.2, .4), (.28, 0, .235)), "flat": ((-.15, -.08, -1.6), (-.12, -.06), (.30, 0, .09)), "sheet": ((.10, .30, .9), (.08, .34), (.42, .03, .125)), "pen": ((.7, .6, .5), (.45, .75), (.36, .10, .13))}
def reach(off, f, th, grip, pole=(.30, -.8, -.7), clav=(0, 0)): g = GRIP[grip]; return dict(at=SH + V3(*off), pole=pole, clav=clav, curl=g[0], index=g[1], **hand(f, th))
def loose(t, k=1): at, pole = rig.fk_arm(.02 * k, .15, .34, .32); return dict(at=at, pole=pole, wrist=(.10, 0, 0), curl=(.34, .40, .25))
SHAFT = unit(V3(-.10, .74, -.66)); s_ = lambda t, a=.012, ph=0.0: a * sin(tau * (t + ph))
def _over(t): # a long shaft over the shoulder: the hand in front, thumb along the shaft
    return reach((.03, -.46 + s_(t), .56), np.cross((1, 0, .12), SHAFT), SHAFT, "fist", (.5, -1, -.2))
_side = lambda t: reach((.60 + s_(t), -1.60, .10 + s_(t, .02, .2)), (.10, -1, .04), (0, .04, 1), "fist", (.3, 0, -1)); _front = lambda t: reach((-.25, -.90 + s_(t), .80), (-.10, .02, 1), (1, 0, .1), "flat", (.45, -.7, -.7)); _near = lambda t: reach((-.36, -.90 + s_(t), .74), (-.10, .02, 1), (1, .25, .1), "flat", (.45, -.7, -.7)); _one = lambda t: reach((-.06, -.74 + s_(t), .84), (-.30, .10, 1), (0, 1, 0), "fist")
HOLDS = { # name -> arms, pose of (right, left) arm for a moment t (both written for the left side, the right one is mirrored), the grip, how the thing is turned
    "side": ("R", lambda t: (_side(t), None), "fist", None),
    "front": ("LR", lambda t: (_front(t), _front(t)), "flat", None),
    "one": ("R", lambda t: (_one(t), None), "fist", None),
    "glass": ("R", lambda t: (reach((-.06, -.80 + s_(t), .80), (-.35, .05, 1), (0, 1, 0), "glass"), None), "glass", None),
    "narrow": ("LR", lambda t: (_near(t), _near(t)), "flat", None),
    "neck": ("R", lambda t: (reach((-.06, -.80 + s_(t), .80), (-.35, .05, 1), (0, 1, 0), "neck"), None), "neck", None),
    "flat": ("R", lambda t: (reach((.0, -.84 + s_(t), .64), (-.22, .02, 1), (1, 0, .2), "flat", (.45, -.8, -.6)), None), "flat", None),
    "sheet": ("R", lambda t: (reach((-.20, -.66 + s_(t), .72), (-.42, .62, .62), (.75, .55, .1), "sheet"), None), "sheet", "palm"),
    "shoulder": ("R", lambda t: (_over(t), None), "fist", "thumb"),
    "high": ("R", lambda t: (reach((-.10, -.52 + s_(t), .62), (-.40, .25, 1), (0, 1, 0), "fist"), None), "fist", None),
}
def pose(name, t=0.0, base=None):
    r, l = HOLDS[name][1](t); z = (0, 0, 0); return dict(base or dict(footL=dict(at=z), footR=dict(at=z)), armR=r or loose(t), armL=l or loose(t))
def seat(name, k, turn=None, side=None):
    """meta["grip"]: where a thing sits on the hand bone, so that its point k.hand lies in the grip."""
    arms, _, g, T = HOLDS[name]; two = isinstance(g, str); T = turn if turn is not None else T if T is not None else np.eye(3); L, hp, _ = rig.solve(pose(name)); G, _ = rig.fk(L, hp); s = side or ("R" if "R" in arms else "L"); g = g if two else g[s]; mx = V3(-1, 1, 1) if s == "R" else V3(1, 1, 1); x, y, z = GRIP[g][2]; c = (AD * x + V3(0, 0, y) + PN * z) * mx; r4 = lambda a: [round(float(v), 4) for v in a]
    if isinstance(T, str): # "thumb": +y runs out of the fist at the thumb, +z towards the fingers; "palm": the thing lies flat in the hand, its -z side faces the palm's way (to the person)
        H = G["hand" + s]; th, fi, out = H @ V3(0, 0, 1), H @ (AD * mx), H @ (PN * mx); yy, zz = (th, fi) if T == "thumb" else (unit(V3(0, 1, 0) + out * -out[1]), -out); T = np.column_stack([np.cross(yy, zz), yy, zz])
    R = G["hand" + s].T @ T; h = np.array(k.hand, float) * CM; m = dict(bone="hand" + s, at=r4(c - R @ h), turn=r4(rig.quat(R)), pose="hold_" + name, arms=arms, hand=r4(h))
    if k.hand2 is not None: m["hand2"] = r4(np.array(k.hand2) * CM)
    if arms == "LR" and two and k.hand2 is not None: m["palm"] = r4(c); m["palm2"] = r4(c * V3(-1, 1, 1))      # it lies on both palms: the app puts it in the middle between them
    return m

# ---------- from a Kit to what the app loads ----------
def turned_out(k):
    """Every closed piece faces outward (cloth coordinates go along)."""
    old = [tuple(f) for f in k.f]; Mesh.orient(k); k.u = [u if u is None or f == g else u[::-1] for f, g, u in zip(old, k.f, k.u)]; return k
def seen(k):
    """Drops every face that nobody can see from outside: from a few places on it, all directions are blocked."""
    t = k.bvh(); V = np.array(k.v); R = 3 * max(np.ptp(V, axis=0)); D = [V3(math.cos(i * 2.399963) * math.sqrt(1 - z * z), z, math.sin(i * 2.399963) * math.sqrt(1 - z * z)) for i in range(72) for z in [1 - 2 * (i + .5) / 72]]; keep = []
    for j, f in enumerate(k.f):
        P = V[list(f)]; c = P.mean(axis=0); n = np.cross(P[1] - P[0], P[2] - P[0]) if len(P) == 3 else np.cross(P[2] - P[0], P[3] - P[1]); l = np.linalg.norm(n)
        if l < 1e-9: continue
        n /= l; ok = False
        for p in [c] + [c + (q - c) * .8 for q in P]:
            for sg in (1, -1):
                o = Vector(p + n * sg * .03)
                if any(t.ray_cast(o, Vector(d), R)[0] is None for d in D if np.dot(d, n) * sg > .08): ok = True; break
            if ok: break
        if ok: keep.append(j)
    k.f, k.a, k.u = [k.f[j] for j in keep], [k.a[j] for j in keep], [k.u[j] for j in keep]; return k
def tidy(k):
    used = sorted({i for f in k.f for i in f}); at = {j: i for i, j in enumerate(used)}; k.v = [k.v[i] for i in used]; k.w = [W(root=1)] * len(used); k.f = [tuple(at[i] for i in f) for f in k.f]; return k
def cut(k):
    """Quads to triangles over the shorter diagonal."""
    F, A, U = [], [], []
    for f, a, u in zip(k.f, k.a, k.u):
        if len(f) == 4: p = [k.v[i] for i in f]; w = [(0, 1, 2), (0, 2, 3)] if np.linalg.norm(p[0] - p[2]) <= np.linalg.norm(p[1] - p[3]) + 1e-6 else [(0, 1, 3), (1, 2, 3)]
        else: w = [(0, i, i + 1) for i in range(1, len(f) - 1)]
        for t in w: F.append(tuple(f[i] for i in t)); A.append(a); U.append([u[i] for i in t] if u else None)
    k.f, k.a, k.u = F, A, U; return k
def edges(k, deg=50):
    """Points on sharp edges are doubled, so that flat sides stay flat and round ones round."""
    V = np.array(k.v); F = np.array(k.f); N = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); lim = math.cos(math.radians(deg)); at = {}
    for j, f in enumerate(k.f):
        for i in f: at.setdefault(i, []).append(j)
    f2 = [list(f) for f in k.f]
    for v, fs in at.items():
        if len(fs) < 2: continue
        par = {j: j for j in fs}
        def find(j):
            while par[j] != j: j = par[j]
            return j
        for x in range(len(fs)):
            for y in range(x):
                a, b = fs[x], fs[y]
                if len(set(k.f[a]) & set(k.f[b])) > 1 and N[a] @ N[b] > lim: par[find(a)] = find(b)
        for g in sorted({find(j) for j in fs})[1:]:
            i = len(k.v); k.v.append(k.v[v].copy()); k.w.append(k.w[v])
            for j in fs:
                if find(j) == g: f2[j][f2[j].index(v)] = i
    k.f = [tuple(f) for f in f2]; return k
def finish(k, q):
    tidy(k); turned_out(k); cut(k); k.raw = len(k.f); seen(k); tidy(k); n = len(k.f)
    if q > 1:
        k.u = [None] * len(k.f)
        if n > LIMIT[q]: m = reduce(k, LIMIT[q] - 4); k.v, k.w, k.f, k.a, k.u = list(m.v), list(m.w), list(m.f), list(m.a), [None] * len(m.f); tidy(k)
    return edges(cut(k), 50 if q == 1 else 62)
def paint(k, q):
    """Gives every colour a slot whose usual colour comes close (then the thing looks right even without meta cols)."""
    names = {}
    for f, a in zip(k.f, k.a): names[a[0]] = names.get(a[0], 0) + 1
    free, to = dict(POOL), {}
    for n in sorted(names, key=lambda n: -names[n]): s = min(free, key=lambda s: np.linalg.norm(rgb(POOL[s]) - rgb(PAL[n][0]))); to[n] = s; del free[s]
    k.a = [(to[a[0]], a[1], "") for a in k.a]; return dict(cols={to[n]: PAL[n][0] for n in names}, mats={to[n]: [PAL[n][1] if q == 1 else "plain", PAL[n][2], PAL[n][3]] for n in names})

THINGS = {}
def thing(id, hold, turn=None, up=0, other=None, side=None, **kw):
    """Registers prop:<id>. up: 1 = always upright, however the arm moves; other: a second thing for the other hand."""
    def deco(fn): THINGS[id] = (lambda q: fn(q, **kw), hold, turn, up, other, side); OWNER["prop:" + id] = "props_all"; PARTS["prop:" + id] = lambda B, q: part_of(B, id, q); return fn
    return deco
def make(id, q): return finish(THINGS[id][0](q), q)
def part_of(B, id, q):
    if q == 0: return None      # the app shows level 1 in the hand of the player too
    fn, hold, turn, up, other, side = THINGS[id]; k = make(id, q); g = seat(hold, k, turn, side); meta = paint(k, q); g.update({"up": up} if up else {}, **({"with": other} if other else {})); V = np.array(k.v) * CM; k.v = list(V); B.bind = lambda P: (np.zeros((len(P), 4), int), np.tile([255, 0, 0, 0], (len(P), 1)))      # (nothing moves it but the hand)
    meta["grip"] = g; meta["box"] = [round(float(x), 3) for x in (*V.min(axis=0), *V.max(axis=0))]
    if len(k.f) > LIMIT[q]: print("   TOO MANY triangles:", id, q, len(k.f), flush=True)
    k.v = [np.round(p * 32767 / 56) * 56 / 32767 for p in k.v]; N = np.round(np.array(k.normals()) * 127 / 5) * 5 / 127      # coarser numbers (0.05 cm) pack much smaller
    return k, dict(corner=[[(round(x * 250) / 250, round(y * 250) / 250) for x, y in u] if u else [(0, 0)] * 3 for u in k.u], asis=True, aodist=.38, meta=meta, normals=N)

# ========================= CONTAINERS =========================
def basket(k, r=13, h=12, high=20, liner=None):
    """A round wicker basket: staves, a plaited rim, a handle of twisted cane with a bound grip. Contents lie at about y = h - 1."""
    seg = k.n(24, 9, 7); wave = lambda a, rr, y: 1 + (.016 * math.cos(a * seg / 2) if k.q == 1 else 0)
    k.lathe([(r * .62, 0), (r * .70, .6), (r * .86, h * .45), (r * .97, h * .92), (r, h)] if k.q == 1 else [(r * .62, 0), (r * .85, h * .45), (r, h)], seg, "wicker", wob=wave); k.lathe([(r * .94, h), (r * .82, h * .5), (r * .6, 1.2), (0, 1.0)] if k.q == 1 else [(r * .94, h), (0, h * .35)], seg, "wicker", .72); k.tex("cyl", 1)
    k.rope(circle(r * .985, h + .2, 32), 1.25, "wicker2", n=33); P = arch(r * .95, high, h - 1.5, 11, e=.8); k.rope(P, .75, "wicker2", n=19)
    top = [p for p in spline(P, 33)][12:21]; k.rod(top, 1.25, k.n(7, 4, 3), "reed", n=k.n(5, 3, 2), flat=.9); k.hand = top[4]; return k
def tomato(q, s=1.0, seed=1):
    k = Kit(q); r = 3.7 * s; f = noise(seed, .05); ribs = lambda d: f(d) * (1 + .05 * math.cos(5 * math.atan2(d[2], d[0])) * max(0, d[1])) * (1 - .16 * max(0, d[1]) ** 8)
    k.ball((r, r * .84, r), k.n(9, 6, 5), k.n(5, 4, 3), "tomato", wob=ribs)
    if q == 1:
        for i in range(5): a = tau * i / 5 + seed; d = V3(cos(a), 0, sin(a)); k.leaf([V3(0, r * .74, 0), d * r * .42 + V3(0, r * .84, 0), d * r * .85 + V3(0, r * .62, 0)], 1.5 * s, "leaf", n=2, fold=.5)
        k.rod([(0, r * .7, 0), (.3, r * 1.02, .1), (.7, r * 1.18, .1)], .3, 4, "leaf3", caps=(False, True))
    elif q == 2: k.rod([(0, r * .7, 0), (.3, r * 1.1, .1)], .6, 3, "leaf")
    return k

# ========================= TOOLS =========================
def shaft(k, L, r=1.45, slot="wood2", butt="red"):
    """An ash handle: a little belly where the hands work, a rounded, dipped end."""
    k.rod([(0, y, 0) for y in (7, 14, 38, 80, L)] if k.q < 3 else [(0, 7, 0), (0, L, 0)], lambda t: r * (1 + .10 * math.exp(-((t - .28) / .2) ** 2) - .12 * t), k.n(8, 5, 3), slot, caps=(False, False)).tex("cyl", 1); k.rod([(0, 1, 0), (0, 7, 0)], r * 1.09, k.n(8, 5, 3), butt, rnd=k.n(2, 0, 0), caps=(True, False)); return k
@thing("hoe", "shoulder")
def hoe(q):
    k = shaft(Kit(q), 132); k.rod([(0, 122, 0), (0, 131, 0), (0, 137, 0)], lambda t: 2.0 - .5 * t, k.n(8, 5, 3), "iron", caps=(True, True)); k.rod([(0, 135, 0), (0, 142, -1), (0, 145, -5), (0, 143, -9)], lambda t: 1.1, k.n(6, 4, 3), "iron", n=k.n(7, 3, 2))
    def blade(back): return lambda u, v: V3((u - .5) * lerp(9, 17, v ** .7), 145 - v * 17 - 1.2 * (2 * u - 1) ** 2, -9 - 3.0 * sin(v * 1.4) + (.45 if back else 0) * (1 - .8 * v) + .8 * (2 * u - 1) ** 2)
    nu, nv = k.n(6, 2, 2), k.n(5, 2, 1); sl = lambda u, v: "steel" if v > .72 else "iron"; a = k.grid(blade(0), nu, nv, sl); b = k.grid(blade(1), nu, nv, sl)
    for r0, r1 in ([(a[0], b[0]), (a[-1], b[-1])] + [([r[i] for r in a], [r[i] for r in b]) for i in (0, -1)]): [k.face((r0[i], r0[i + 1], r1[i + 1], r1[i]), "iron") for i in range(len(r0) - 1)]
    k.hand, k.hand2 = V3(0, 36, 0), V3(0, 88, 0); return k

# ========================= PAPER =========================
@thing("brief", "sheet")
def brief(q):
    k = Kit(q); w, h = 25, 17; puff = lambda x, y: .5 * (1 - (2 * x / w) ** 4) * (1 - (2 * y / h) ** 4)
    for s in (1, -1): k.grid(lambda u, v: V3((u - .5) * w, (v - .5) * h, s * (.12 + puff((u - .5) * w, (v - .5) * h))), k.n(8, 2, 1), k.n(6, 2, 1), "paper")
    # the side with the address (towards the person): stamp, postmark, lines of writing
    if q < 3: k.slab((-8.9, 4.7, -.62), (4.2, 5.2, .14), "white", 0); k.slab((-8.9, 4.7, -.68), (3.3, 4.3, .16), "blue", 0)
    if q == 1:
        k.put(Kit(q).lathe([(1.0, 0), (1.0, .06), (0, .06)], 8, "yellow"), (-8.9, 5.0, -.76), rot(-90), 1.2)
        for j in range(3): k.line([(-3.4 + .45 * x, 6.0 - j * 1.4 + .4 * sin(x * 1.5), -.72) for x in range(-6, 9)], .28, "ink", up=V3(0, 0, -1))
        for j, l in enumerate((9.5, 8, 6)): k.line([(8 - l * i / 12 , -.6 - j * 2.2 + .30 * sin(i * 2.3 + j), -.72) for i in range(13)], .42, "ink", up=V3(0, 0, -1))
    elif q == 2: [k.slab((3 - j, -.6 - j * 2.4, -.62), (8 - j, .7, .1), "ink", 0) for j in range(2)]
    # the back: the pointed flap and a red seal
    def flap(u, v, d=0.0): x, y = (u - .5) * (w - .5) * (1 - v ** 1.15), h / 2 - (h / 2 + 2.2) * v; return V3(x, y, .12 + puff(x, y) + .10 + .22 * v - d)
    k.grid(flap, k.n(8, 2, 1), k.n(6, 2, 1), "paper", .97 if q == 1 else .9, poles=(False, True))
    if q == 1: [k.grid(lambda u, v: flap(e, u, d=v * .3) , 6, 1, "paper2", .75) for e in (0, 1)]
    k.put(Kit(q).lathe([(1.9, 0), (2.0, .3), (1.5, .55), (1.3, .42), (0, .40)] if q == 1 else [(1.9, 0), (1.6, .5), (0, .5)], k.n(14, 6, 4), "red", wob=lambda a, r, y: 1 + .05 * sin(a * 3) + .04 * sin(a * 5 + 1)), (0, -1.8, .92), rot(90), 1.1)
    k.hand = V3(-7.5, -6.6, 0); return k

# ========================= CROPS =========================
@thing("tomate", "side", up=1)
def tomate(q):
    k = basket(Kit(q), 13.5, 12.5, 21)
    for i, (p, r) in enumerate(dome(k.n(7, 7, 5), 8.3, 11.0, 5.4, 3)): k.put(tomato(q, r.uniform(1.0, 1.18), i), p, rot(r.uniform(-28, 28), r.uniform(0, 360), r.uniform(-28, 28)))
    return k
def crate(k, w=38, d=27, h=16):
    """A crate of slats with corner posts. Contents lie at about y = h - 2."""
    n = 3 if k.q < 3 else 1; t = h / n
    for j in range(n):
        y, sh = t * (j + .5), t * (.80 if n > 1 else 1)
        for s in (-1, 1): k.plank((0, y, s * d / 2), (w, sh, 1.1), 0, "wood2", tone=1 - .06 * ((j + s) % 2)); k.plank((s * (w / 2 - .4), y, 0), (1.0, sh, d - 1), 2, "wood2", tone=.96 - .06 * (j % 2))
    k.slab((0, 1.0, 0), (w - 1, 1.2, d - 1), "wood", 0, .7)
    if k.q < 3: [k.slab((sx * (w / 2 - 1.7), h / 2 + .4, sz * (d / 2 - 1.5)), (2.2, h - .3, 2.0), "wood", 0) for sx in (-1, 1) for sz in (-1, 1)]
    k.tex("box", 1, only=("wood",)); k.tex("box", 0, only=("wood2",)); k.hand, k.hand2 = V3(-10.4, 0, -6.5), V3(10.4, 0, -6.5); return k
def chip(k, r=12, h=9, high=19):
    """A chip basket for berries: thin strips of wood, two bands, a flat handle."""
    n = k.n(20, 8, 6); sq = lambda a, rr, y: (abs(cos(a)) ** 5 + abs(sin(a)) ** 5) ** -.2; o = (1.0, 1.22)
    k.lathe([(r * .82, 0), (r * .88, h * .28, "wood2"), (r * .92, h * .30, "red"), (r * .96, h * .48, "red"), (r * .95, h * .5, "wood2"), (r, h, "wood2"), (r * 1.03, h, "wood"), (r * 1.03, h + 1.2, "wood"), (r * .95, h + 1.2, "wood"), (r * .93, h * .55, "wood2", .75), (0, h * .4, "wood2", .6)] if k.q == 1 else [(r * .82, 0), (r * .94, h * .3, "wood2"), (r * .97, h * .5, "red"), (r, h + 1, "wood2"), (0, h * .4, "wood2", .6)], n, "wood2", sq=o, wob=sq).tex("cyl", 1)
    P = arch(r * 1.2, high, h - 4, 9, e=.65); k.rod(P, 1.5, k.n(4, 4, 3), "wood", n=k.n(13, 6, 4), flat=.22, up=V3(1, 0, 0), caps=(False, False)); k.hand = spline(P, 9)[4]; return k
def pail(k, r=11, h=17, col="white", rim="blue", grip="wood2", high=17):
    """A bucket with a wire handle. Contents at about y = h - 1.5."""
    n = k.n(18, 8, 6)
    k.lathe([(0, .5, rim), (r * .74, .5, rim), (r * .76, 0, rim), (r * .79, 1.0, rim), (r * .98, h * .92, col), (r, h * .95, rim), (r * 1.05, h, rim), (r * .99, h, rim), (r * .93, h * .8, col, .85), (0, h * .7, col, .6)] if k.q == 1 else [(r * .76, 0, rim), (r * .98, h * .9, col), (r * 1.03, h, rim), (r * .9, h * .8, col, .85), (0, h * .7, col, .6)], n, col)
    if k.q == 1: [k.put(Kit(k.q).lathe([(1.5, 0), (1.3, .6), (0, .7)], 7, "steel"), (0, h * .86, s * r * .97), rot(s * 90)) for s in (-1, 1)]
    P = arch(r * 1.02, high, h * .86, 11, e=.8); k.rod(P, .32, k.n(4, 3, 3), "steel", n=k.n(15, 6, 5), caps=(False, False)); top = spline(P, 33)[12:21]; k.rod(top, lambda t: 1.0 + .35 * sin(pi * t), k.n(7, 4, 3), grip, n=k.n(5, 2, 2)); k.hand = top[4]; return k
def sack(k, r=13, h=22, col="jute", roll=True):
    """A small open sack with a rolled-down edge. Contents at about y = h - 2."""
    n = k.n(20, 8, 6); f = noise(5, .05, 1.4); wob = lambda a, rr, y: f(V3(cos(a), y / 14, sin(a))) * (1 + (.03 * cos(a * 7 + y * .3) if k.q == 1 else 0)); o = (1.12, .92)
    k.lathe([(r * .72, 0), (r * .93, 1.6), (r * 1.04, h * .35), (r * .97, h * .72), (r * .9, h * .86), (r * 1.0, h * .84), (r * 1.06, h * .92), (r * 1.0, h), (r * .88, h * .98), (r * .82, h * .8, col, .7), (0, h * .7, col, .6)] if k.q == 1 else [(r * .75, 0), (r * 1.04, h * .35), (r * .92, h * .82), (r * 1.05, h * .92), (r * .9, h), (0, h * .7, col, .6)], n, col, sq=o, wob=wob).tex("cyl", 1); k.hand, k.hand2 = V3(-7.2, 0, -3), V3(7.2, 0, -3); return k

def apple(q, i=0, r=4.3):
    k = Kit(q); k.ball((r, r * .92, r), k.n(9, 6, 5), k.n(6, 4, 3), "apple", wob=lambda d: 1 - .20 * max(0, d[1]) ** 10 - .10 * max(0, -d[1]) ** 2); g = V3(cos(i * 2.1), .35, sin(i * 2.1))
    if q < 3: k.tint(lambda c, s, t: ("apple2" if np.dot(unit(c), g) > .62 else s, t))
    if q < 3: k.rod([(0, r * .66, 0), (.1, r * .95, .1), (.6, r * 1.2, .2)], .28 if q == 1 else .5, k.n(4, 3), "bark", caps=(False, True))
    if q == 1 and i % 2 == 0: k.leaf([(0, r * .8, 0), (1.6, r * 1.15, .6), (3.6, r * 1.1, 1.4)], 2.0, "leaf", n=3)
    return k
@thing("apfel", "side", up=1)
def apfel(q): k = Kit(q); return many(basket(k, 13.5, 12, 21), apple, dome(k.n(8, 7, 5), 8.4, 10.5, 5.2, 5))
def plum(q, i=0): k = Kit(q); k.ball((2.7, 3.4, 2.7), k.n(8, 5, 4), k.n(5, 3, 3), "plum", tone=1 + .12 * (i % 3 - 1), wob=lambda d: 1 - .07 * math.exp(-(math.atan2(d[2], d[0]) / .35) ** 2)); return k.rod([(0, 3.1, 0), (.3, 4.4, .2)], .22, 3, "leaf3", caps=(False, False)) if q == 1 else k
def small_leaf(k, p, a, l=6, w=3.2, slot="leaf", lift=1.5): d = V3(cos(a), 0, sin(a)); p = np.array(p, float); return k.leaf([p, p + d * l * .5 + V3(0, lift, 0), p + d * l + V3(0, lift * .3, 0)], w, slot, n=k.n(3, 1, 1))
@thing("pflaume", "side", up=1)
def pflaume(q):
    k = many(chip(Kit(q)), plum, dome(6 + 8 * (q < 3), 10, 8.2, 4.2, 2), 60)
    for j in range(k.n(4, 3, 2)): small_leaf(k, V3(6 * cos(j * 1.7 + .4), 11.5, 7 * sin(j * 1.7 + .4)), j * 1.7 + .4, 7, 3.4)
    return k
def cherries(q, i=0):
    k = Kit(q); top = V3(.4, 5.6, .2)
    for s in (-1, 1): k.ball(1.95, k.n(7, 5, 4), k.n(4, 3, 3), "cherry", at=(s * 1.7, 0, s * .5), wob=lambda d: 1 - .14 * max(0, d[1]) ** 8); q == 1 and k.rod([(s * 1.7, 1.4, s * .5), (s * 1.4, 3.6, s * .4), top], .16, 3, "leaf2", caps=(False, False))
    if q < 3 and i % 3 == 0: k.leaf([top, top + V3(1.5, .9, .8), top + V3(4.4, .2, 1.6)], 2.6, "leaf", n=k.n(3, 1))
    return k
@thing("kirsche", "side", up=1)
def kirsche(q): k = chip(Kit(q)); return many(k, cherries, dome(k.n(10, 8, 5), 9.0, 9.4, 3.6, 4), 28, (1.05, 1.2))
def potato(q, i=0): k = Kit(q); return k.ball((5.0, 3.4, 3.7), k.n(9, 6, 4), k.n(5, 4, 3), "potato", tone=1 - .08 * (i % 3), wob=noise(i + 3, .13)).tex("box")
@thing("kartoffel", "narrow", up=1)
def kartoffel(q): k = sack(Kit(q)); return many(k, potato, dome(k.n(10, 7, 5), 9.4, 19.5, 4.4, 7), 30)
def carrot(q, i=0, l=14):
    k = Kit(q); r = 2.2; k.lathe([(0, -l), (.5, -l * .92), (1.15, -l * .62), (1.55, -l * .4), (2.0, -l * .12), (1.9, -.4), (.9, 0), (0, -.2)] if q == 1 else [(0, -l), (1.4, -l * .5), (2.1, -l * .08), (0, 0)], k.n(8, 5, 4), "carrot", wob=lambda a, rr, y: 1 + .05 * sin(y * 2.3 + a))
    for j in range(k.n(4, 3, 2)): a = j * 2.4 + i; d = V3(cos(a), 0, sin(a)); k.leaf([(0, -.3, 0), d * 1.6 + V3(0, 4.5, 0), d * 4.6 + V3(0, 8.5 - j * .5, 0)], 2.7, "leaf" if j % 2 else "leaf2", n=k.n(3, 2, 1), fold=.35)
    return k
@thing("karotte", "side", up=1)
def karotte(q):
    k = basket(Kit(q), 13.5, 12, 23)
    for j in range(k.n(6, 6, 4)): side = 1 if j % 2 else -1; x = -7.5 + 15 * j / k.n(5, 5, 3); k.put(carrot(q, j), (x * .85, 14.6 + 2.0 * (1 - (x / 9) ** 2) + .8 * side, side * 4.6), rot(side * (72 + 4 * (j % 3)), 7 * (j % 3 - 1), 0))      # tips and greens in turn
    return k
def lettuce(q, i=0, r=8.4):
    k = Kit(q)
    for n, el, l, sl, tn in ((k.n(6, 5, 4), 30, .95, "leaf2", .95), (k.n(5, 4, 3), 48, .84, "salad", 1.0), (k.n(4, 0, 0), 66, .62, "salad", 1.12)):
        for j in range(n):
            a = tau * (j + el * .013) / n + i; e = math.radians(el); d = V3(cos(a), 0, sin(a)); s = V3(-sin(a), 0, cos(a)); up = V3(0, 1, 0)
            def P(u, v): b = e + (1 - v) * .5 - .75 * max(0, v - .62); x = (u - .5) * r * 1.35 * l * sin(pi * min(1, .20 + v * .62)); return d * (v * r * l * cos(e * .8)) + up * (r * l * sin(b) * v + 1.1 * (2 * u - 1) ** 2 * (1.6 if v < .9 else 1)) + s * x + (d + up) * (.45 * sin(u * 14 + v * 5 + j) * v * v if q == 1 else 0)
            k.grid(P, k.n(4, 2, 1), k.n(3, 2, 1), sl, tn)
    if q > 1: k.ball((r * .5, r * .62, r * .5), 5, 3, "salad", 1.1, at=(0, r * .35, 0))
    return k
@thing("salat", "front", up=1)
def salat(q):
    k = crate(Kit(q), 37, 26, 15)
    for i, (x, z) in enumerate(((-9.4, -2.4), (9.2, -3.2), (.6, 3.6))): k.put(lettuce(q, i), (x, 11.6, z), rot(6 * (i - 1), i * 40, 5 * (1 - i)))
    return k
def cabbage(q, i=0, r=8.2):
    k = Kit(q); k.ball((r, r * .92, r), k.n(10, 6, 5), k.n(6, 4, 3), "cabbage", wob=noise(i, .03))
    for j in range(k.n(5, 3, 0)):
        a = tau * j / k.n(5, 3) + i; o = r * 1.045
        def P(u, v): x = (u - .5) * 1.75 * (.45 + .65 * sin(pi * min(1, .15 + v * .8))); y = -1.25 + v * 1.75; fl = 1 + .16 * max(0, v - .72) * 4 * .5 + .05 * abs(2 * u - 1) ** 3 + (.025 * sin(u * 17 + j) * v if q == 1 else 0); return V3(cos(a + x) * cos(y), sin(y) * .94, sin(a + x) * cos(y)) * o * fl
        k.grid(P, k.n(4, 2), k.n(4, 2), "cabbage2", lambda u, v: 1.18 if abs(u - .5) < .01 else 1.0)
        if q == 1: k.line([P(.5, .06 + .2 * n) * 1.012 for n in range(5)], .5, "cabbage", 1.1, up=V3(cos(a), 0, sin(a)))
    return k
@thing("kohl", "front", up=1)
def kohl(q):
    k = crate(Kit(q), 37, 26, 14)
    for i, (x, z) in enumerate(((-9.4, -1.5), (9.2, -3.0), (.6, 4.6))): k.put(cabbage(q, i), (x, 13.0, z), rot(10 - 12 * i, i * 50, 8 * (1 - i)), .94)
    return k
def corncob(q, i=0, l=17, husk=True, slot="corn"):
    k = Kit(q); nu, nv = k.n(9, 6, 4), k.n(8, 4, 3)
    k.grid(lambda u, v: V3(cos(tau * u) * (r := 2.35 * min(1, .55 + v * 2.2) * (1 - .62 * max(0, v - .55) ** 1.5 * 2) * (1 + (.055 if (round(u * nu) + round(v * nv)) % 2 else -.055 if q == 1 else 0))), v * l, sin(tau * u) * r), nu, nv, slot, lambda u, v: 1.06 if int(u * nu + v * nv) % 2 else .94, wrap=True, poles=(False, True))
    if husk:
        for j in range(k.n(4, 3, 2)): a = tau * j / k.n(4, 3, 2) + i; d = V3(cos(a), 0, sin(a)); k.leaf([d * .8 + V3(0, -2.2, 0), d * 3.0 + V3(0, 3.5, 0), d * 3.5 + V3(0, 8, 0), d * (6 + j % 2) + V3(0, 11.5, 0)], 4.4, "husk" if j % 2 else "leaf2", n=k.n(4, 2, 1), fold=-.3)
        k.rod([(0, -4.5, 0), (0, 0, 0)], 1.0, k.n(5, 3, 3), "husk", caps=(True, False))
    return k
@thing("mais", "front", up=1)
def mais(q):
    k = crate(Kit(q), 37, 26, 13)
    for i in range(k.n(5, 5, 4)): x = -13.0 + 26 * i / k.n(4, 4, 3); k.put(corncob(q, i), (x, 12.6 + (i % 2) * 1.8, -8.0 if i % 2 else 8.0), rot(82 if i % 2 else -82, 6 * (i % 3 - 1), 0), 1.06)
    return k
def pumpkin(q, r=15, seed=0, stem=True):
    k = Kit(q); ribs = 9 if q < 3 else 7; nu = ribs * 3 if q == 1 else ribs if q == 3 else 14; f = noise(seed, .025)
    k.grid(lambda u, v: (d := V3(sin(pi * v) * cos(tau * u), -cos(pi * v), sin(pi * v) * sin(tau * u))) * V3(r, r * .78, r) * f(d) * (1 - (.15 * abs(cos(ribs * pi * u)) ** 6 * sin(pi * v) if q == 1 else 0)) * (1 - .30 * abs(d[1]) ** 9), nu, k.n(9, 5, 4), "pumpkin", lambda u, v: .86 if q == 1 and int(u * nu) % 3 != 1 and False else 1.0, wrap=True, poles=(True, True)); k.v = [p + V3(0, r * .74, 0) for p in k.v]
    if stem:
        y = r * 1.36; k.rod([(0, y - 2.6, 0), (.2, y + .4, .2), (1.4, y + 2.8, .4), (3.4, y + 4.0, .6)], lambda t: r * (.16 - .09 * t ** .6), k.n(5, 4, 3), "husk", .8, n=k.n(6, 3, 2), twist=.4)
        if q < 3: small_leaf(k, (0, y - .6, 0), 2.3, r * .85, r * .62, "leaf", r * .16); small_leaf(k, (0, y - .8, 0), 4.4, r * .6, r * .45, "leaf2", r * .12)
        if q == 1: k.rod([V3(1.5 + 5 * t + cos(t * 14) * 1.2, y - 1.2 - 3.5 * t * t + sin(t * 14) * 1.2, -2 - 4 * t) for t in [x / 14 for x in range(15)]], .22, 3, "leaf", caps=(False, False))
    return k
@thing("kuerbis", "narrow", up=1)
def kuerbis(q): k = pumpkin(q); k.hand, k.hand2 = V3(-7.2, 1.6, -3), V3(7.2, 1.6, -3); return k
def mushroom(q, i=0):
    k = Kit(q); n = k.n(8, 6, 4); s = 1 - .22 * (i % 3 == 1)
    k.lathe([(1.0, -4.2, "gill"), (1.7, -3.0, "gill"), (1.25, -.6, "gill"), (1.2, .2, "gill"), (3.5, -.3, "gill", .85), (3.9, .5, "cap"), (3.3, 2.1, "cap"), (1.7, 3.1, "cap", 1.08), (0, 3.4, "cap", 1.12)] if q == 1 else [(1.5, -3.5, "gill"), (1.2, 0, "gill"), (3.8, 0, "gill"), (3.2, 2.1, "cap"), (0, 3.4, "cap")] if q == 2 else [(1.5, -3, "gill"), (3.8, 0, "cap"), (0, 3.2, "cap")], n, "gill"); k.v = [p * s for p in k.v]; return k
@thing("pilz", "side", up=1)
def pilz(q):
    k = basket(Kit(q), 13, 10.5, 22); k = many(k, mushroom, dome(k.n(7, 7, 5), 8.6, 11.2, 4.2, 6), 42, (1.08, 1.25))
    for j in range(k.n(4, 2, 0)): small_leaf(k, V3(9.5 * cos(j * 1.6), 10.8, 9.5 * sin(j * 1.6)), j * 1.6, 7.5, 3.0, "leaf3" if j % 2 else "leaf", 1.6)
    return k
def berry(q, i=0):
    k = Kit(q); k.ball(1.5, k.n(6, 4, 4), k.n(4, 3, 2), "berry2" if i % 4 == 1 else "berry", wob=lambda d: 1 - .22 * max(0, d[1]) ** 10)
    if q == 1 and i % 2 == 0: k.lathe([(.62, 1.26), (0, 1.22)], 5, "berry3")
    return k
@thing("beere", "side", up=1)
def beere(q):
    k = pail(Kit(q), 10, 14, high=17); k.lathe([(8.9, 11.0), (6, 13.2), (0, 14.2)], k.n(10, 7, 5), "berry3")
    k = many(k, berry, dome(k.n(24, 12, 7), 8.0, 12.2, 2.6, 3, .06), 40)
    for j in range(3): small_leaf(k, V3(4.5 * cos(j * 2.2 + 1), 14.2, 4.5 * sin(j * 2.2 + 1)), j * 2.2 + 1, 6, 3, "leaf" if j else "leaf2")
    return k
def strawberry(q, i=0, r=2.7):
    k = Kit(q); k.grid(lambda u, v: V3(cos(tau * u) * (w := r * (sin(pi * min(1, v * .93)) ** .7 * (.42 + .62 * v) if v > 0 else 0)), r * 1.25 * (2 * v - 1), sin(tau * u) * w), k.n(7, 5, 4), k.n(5, 3, 3), "straw1", wrap=True, poles=(True, True))
    if q == 1:
        for j in range(5): v = .34 + .15 * (j % 3); a = j * 2.4; w = r * (sin(pi * v * .93) ** .7 * (.42 + .62 * v)) * 1.03; d = V3(cos(a), 0, sin(a)); c = d * w + V3(0, r * 1.25 * (2 * v - 1), 0); s = V3(-d[2], 0, d[0]) * .16; i_ = [k.vert(c + x, "root") for x in (V3(0, .34, 0), s, V3(0, -.3, 0), -s)]; k.face(i_, "seed")
    for j in range(k.n(5, 3, 0)): a = tau * j / k.n(5, 3) + .3; d = V3(cos(a), 0, sin(a)); k.leaf([(0, r * 1.12, 0), d * r * .7 + V3(0, r * 1.36, 0), d * r * 1.15 + V3(0, r * .95, 0)], r * .62, "leaf", n=k.n(2, 1), fold=.4)
    return k
@thing("erdbeere", "side", up=1)
def erdbeere(q): k = chip(Kit(q)); return many(k, strawberry, dome(k.n(12, 9, 6), 9.6, 8.8, 3.8, 8), 70, (1.1, 1.3))
def egg(q, i=0): k = Kit(q); return k.ball((2.45, 3.2, 2.45), k.n(8, 5, 4), k.n(6, 4, 3), "egg2" if i % 3 == 2 else "egg", wob=lambda d: 1 - .07 * d[1])
def straw_nest(k, r, y, n=26, seed=1, slot="hay"):
    """Loose straw: thin blades lying round the rim and sticking out."""
    R = random.Random(seed); k.lathe([(r * 1.0, y - .8), (r * .8, y + .8), (r * .35, y - .4), (0, y - .7)], k.n(12, 7, 5), slot, wob=lambda a, rr, yy: 1 + .10 * sin(a * 5 + rr))
    if k.q < 3:
        for i in range(k.n(n, 7)): a = R.uniform(0, tau); b = a + R.uniform(1.0, 2.0) * R.choice((-1, 1)); r0, r1 = r * R.uniform(.75, .95), r * R.uniform(.9, 1.22); k.line([(r0 * cos(a), y + R.uniform(.3, 1.4), r0 * sin(a)), (r * .9 * cos((a + b) / 2), y + R.uniform(1.0, 2.4), r * .9 * sin((a + b) / 2)), (r1 * cos(b), y + R.uniform(-.5, 1.4), r1 * sin(b))], .42 if k.q == 1 else .9, slot, R.uniform(.85, 1.15), up=V3(0, 1, 0))
    return k
@thing("ei", "side", up=1)
def ei(q): k = basket(Kit(q), 13, 10, 22); straw_nest(k, 11, 9.6); return many(k, egg, dome(k.n(8, 7, 5), 7.2, 10.8, 2.8, 2), 55, (1.0, 1.12))
def ear(q, i=0, l=11, slot="wheat"):
    """An ear of wheat along +y: grains in a zigzag, with awns."""
    k = Kit(q)
    if q == 1:
        for j in range(5):
            for s in (-1, 1): y = l * (j + (.25 if s > 0 else 0)) / 6; a = V3(s * .95, 0, .25 * s); k.leaf([V3(0, y, 0), a * (1.15 - .10 * j) + V3(0, y + 1.5, 0), a * .75 + V3(0, y + 3.5, 0)], 1.5, slot, 1 - .06 * (j % 2), n=2, fold=-.8, up=V3(0, 0, 1)); j > 1 and k.line([a * .75 + V3(0, y + 3.3, 0), a * 1.9 + V3(0, y + 8.0, 0)], .16, slot, up=V3(0, 0, 1))
        k.leaf([V3(0, l * .82, 0), V3(0, l * .98, .1), V3(0, l * 1.18, 0)], 1.3, slot, n=2, fold=-.8, up=V3(0, 0, 1))
    else: k.leaf([(0, 0, 0), (0, l * .5, 0), (0, l * 1.15, 0)], 3.2, slot, n=2, fold=.4, up=V3(0, 0, 1)); q == 2 and k.leaf([(0, 0, 0), (0, l * .5, 0), (0, l * 1.15, 0)], 3.0, slot, .9, n=2, fold=.2, up=V3(1, 0, 0))
    return k
def panicle(q, i=0, l=12, slot="oat"):
    """Oats: thin side stalks with hanging grains."""
    k = Kit(q); R = random.Random(i)
    if q > 1: return k.leaf([(0, 0, 0), (0, l * .5, 0), (1.0, l * 1.1, 0)], 5.2, slot, n=2, fold=.5, up=V3(0, 0, 1))
    k.rod([(0, 0, 0), (0, l * .6, 0), (.5, l * 1.05, 0)], .14, 3, slot, caps=(False, False))
    for j in range(8): a = j * 2.4 + i; y = l * (.10 + .11 * j); d = V3(cos(a), 0, sin(a)); e = d * (3.0 - .22 * j) + V3(0, y + 1.5, 0); k.line([V3(0, y, 0), d * 1.6 + V3(0, y + 1.9, 0), e], .14, slot, up=d); k.leaf([e, e + V3(0, -1.5, 0) + d * .3, e + V3(0, -3.3, 0)], 1.25, slot, 1 + .1 * (j % 2), n=2, fold=-.7, up=d)
    return k
def sheaf(q, top, n, slot, band, seed=1, spread=6.0, lean=.30):
    """A bundle of stalks tied in the middle, ears at the top; held at the tie."""
    k = Kit(q); R = random.Random(seed); m = k.n(n, 6, 5)
    k.lathe([(5.2, -16), (3.0, -5), (2.1, 0), (3.1, 7), (5.0, 19), (0, 20)] if q == 1 else [(5, -15), (2.2, 0), (5, 19), (0, 19)], k.n(11, 6, 4), slot + "2" if slot + "2" in PAL else "hay", wob=lambda a, r, y: 1 + (.10 * math.cos(a * 5.5) if q == 1 else 0))
    for i in range(m):
        rho = math.sqrt((i + .5) / m); a = i * 2.39996; d = V3(cos(a), 0, sin(a)); o = d * rho; p1 = o * spread + V3(0, 18 + 4.0 * (1 - rho), 0); lean_ = o * lean * 1.5; tip = p1 + lean_ * 7 + V3(0, 1.5, 0); R_ = dirs(unit(V3(0, 1, 0) + lean_)) @ rot(0, R.uniform(0, 360)); k.put(top(q, i), tip, R_, R.uniform(.95, 1.12)); q == 1 and k.rod([o * 4.4 + V3(0, 12, 0), tip + V3(0, .5, 0)], .28, 3, slot, caps=(False, False))
    if q == 1:
        for i in range(7): a = tau * i / 7; d = V3(cos(a), 0, sin(a)); k.rod([d * 4.4 + V3(0, -13, 0), d * (6 + R.uniform(-1, 1)) + V3(0, -20 - R.uniform(0, 2), 0)], .42, 3, slot)
    k.rod(circle(2.55, 0, 12), .85, k.n(5, 3, 3), band, n=k.n(11, 6, 5), flat=1.5, caps=(False, False))
    if q == 1: [k.leaf([V3(0, 0, 2.6), V3(s * 2.6, 1.6, 3.9), V3(s * 4.2, -.4, 3.9), V3(s * 1.0, -.2, 3.2)], 1.3, band, n=4, fold=.1, up=V3(0, 0, 1), tip=.6) for s in (-1, 1)]; [k.leaf([V3(0, 0, 2.8), V3(s * 1.4, -3, 3.8), V3(s * 2.4, -7.5, 4.0)], 1.3, band, n=3, fold=.1, up=V3(0, 0, 1), tip=.8) for s in (-1, 1)]
    k.hand = V3(0, -3.6, 0); return k
@thing("weizen", "neck")
def weizen(q): return sheaf(q, ear, 10, "wheat", "red")
@thing("hafer", "neck")
def hafer(q): return sheaf(q, panicle, 9, "oat", "blue", 2, 6.5, .42)
def sunflower(q, i=0, r=8.0):
    """The head faces +y."""
    k = Kit(q); n = k.n(12, 9, 7); k.lathe([(3.2, -.6, "leaf"), (3.6, .1, "leaf3"), (3.5, .7, "bark"), (2.4, 1.25, "bark", .85), (1.2, 1.0, "bark", .62), (0, .9, "bark", .55)] if q == 1 else [(3.4, 0, "leaf3"), (3.4, .7, "bark"), (0, 1.2, "bark")], k.n(12, 7, 5), "leaf")
    for ring in range(k.n(2, 1, 1)):
        for j in range(n): a = tau * (j + .5 * ring) / n; d = V3(cos(a), 0, sin(a)); l = r * (1 - .10 * ring) * (1 + .06 * sin(j * 2.7)); k.leaf([d * 2.8 + V3(0, .3 + .3 * ring, 0), d * l * .72 + V3(0, 1.0 + .7 * ring, 0), d * l + V3(0, .1 + 1.1 * ring, 0)], r * k.n(.36, .55, .7), "petal2" if ring == 0 and q == 1 else "petal", n=k.n(3, 1, 1), fold=.18)
    return k
@thing("sonnenblume", "one")
def sonnenblume(q):
    k = Kit(q); H = [((-6.5, 27, 4.5), (-.35, .55, .85)), ((6.0, 31, 1.0), (.42, .62, .72)), ((.5, 21, 8.5), (.02, .35, 1.0))]
    for i, (p, d) in enumerate(H): d = unit(V3(*d)); p = V3(*p); k.put(sunflower(q, i), p, dirs(d) @ rot(0, i * 31), 1.12); k.rod([V3((i - 1) * .9, -20, .4 * i), V3((i - 1) * .45, 0, .3 * i), p * V3(.4, .55, .4), p - d * .5], .62, k.n(5, 3, 3), "leaf", n=k.n(6, 3, 3), caps=(True, False))
    for j, (y, a, l) in enumerate(((9, 2.6, 11), (12, .4, 12), (6, -1.4, 10))[:k.n(3, 2, 1)]): small_leaf(k, (0, y, 0), a, l, 7.5, "leaf" if j else "leaf3", 2.5)
    k.rod([(0, -3.6, 0), (0, 3.6, 0)], 1.75, k.n(8, 5, 4), "linen", caps=(True, True)); k.hand = V3(0, 0, 0); return k

# ========================= ON THE TABLE: plates, boards, bowls, glasses =========================
def rrect(w, d, r, m=4):
    """Outline of a board with round corners, (x, z)."""
    return [(sx * (w / 2 - r) + r * cos(a + j * pi / 2 / m), sz * (d / 2 - r) + r * sin(a + j * pi / 2 / m)) for sx, sz, a in ((1, 1, 0), (-1, 1, pi / 2), (-1, -1, pi), (1, -1, 3 * pi / 2)) for j in range(m + 1)]
def patch(k, pts, slot, tone=1.0, at=(0, 0, 0), R=None):
    """A flat piece of colour from outline points (x, y), facing +z before the turn (no dents in the outline)."""
    R = np.eye(3) if R is None else R; at = np.array(at, float); k.face([k.vert(at + R @ V3(x, y, 0), "root") for x, y in pts], slot, tone); return k
disc = lambda r, n, a0=0.0, sq=1.0: [(r * cos(tau * i / n + a0), r * sq * sin(tau * i / n + a0)) for i in range(n)]
def plate(k, r=13, slot="china", band="china2", n=20):
    """Food stands at y = 1."""
    n = k.n(n, 9, 7); k.lathe([(r * .55, 0), (r * .66, .5), (r, 1.9), (r * .995, 2.25), (r * .90, 1.9, band), (r * .66, 1.05, slot), (0, .95)] if k.q == 1 else [(r * .55, 0), (r, 2.1), (r * .66, 1.0), (0, .95)], n, slot); k.hand = V3(0, 0, -1.5); return k
def bowl(k, r=8.5, h=7, slot="china", band="china2", fill="soupV", n=18, lev=.76):
    """Contents lie at y = h * lev."""
    n = k.n(n, 9, 7); k.lathe([(0, 0), (r * .46, 0), (r * .48, .7), (r * .80, h * .42), (r * .97, h * .86), (r, h, band), (r * .94, h, band), (r * .88, h * lev, slot), (0, h * lev, fill)] if k.q == 1 else [(r * .46, 0), (r * .80, h * .42), (r, h, slot), (r * .9, h * lev, slot), (0, h * lev, fill)], n, slot); k.hand = V3(0, 0, 0); return k
def board(k, w=32, d=19, slot="wood", handle=False):
    """Things stand at y = 1.7."""
    k.shape(rrect(w, d, 3.2, k.n(4, 2, 1)), 1.7, slot, bev=.35 if k.q == 1 else 0)
    if handle: k.shape(rrect(9, 6, 2.6, k.n(3, 1, 1)), 1.6, slot, at=(w / 2 + 3.6, 0, 0))
    k.tex("box", 0, only=(slot,)); k.hand, k.hand2 = V3(-10.4, 0, -5), V3(10.4, 0, -5); return k
def lie(d, y=0.0): return rot(-90, math.degrees(math.atan2(d[0], d[2])) if not isinstance(d, (int, float)) else d)      # turns a flat piece so that it lies with its face up

# ========================= BAKERY =========================
def loaf(q, l=26, w=12, h=9.5, slot="crust", under="crust2", seed=1, amp=.03, slashes=3, cut_="crumb", nu=14, nv=8):
    """A loaf along x with slashes over its back; it lies on y = 0."""
    k = Kit(q); f = noise(seed, amp)
    def P(u, v, g=1.0): a = -pi / 2 + tau * u; b = pi * v; e = sin(b) ** .62; d = V3(-cos(b), sin(a) * e, cos(a) * e); y = d[1] * (h * .56 if d[1] > 0 else h * .38); return V3(d[0] * l / 2, y * g + h * .38, d[2] * w / 2 * (1 - .06 * d[1]) * (g if d[1] > .2 else 1)) * V3(f(d), 1, f(d))
    k.grid(P, k.n(nu, 8, 6), k.n(nv, 5, 4), lambda u, v: under if abs(u - .5) > .33 else slot, wrap=True, poles=(True, True))
    if q < 3:
        for i in range(slashes): c = (i + 1) / (slashes + 1); k.leaf([P(.5 + .115 * (1 - 2 * t), c + .055 * (2 * t - 1), 1.02) for t in [x / 6 for x in range(7)]], l * .095, cut_, 1.0, n=k.n(5, 2), fold=.10)
    return k.tex("box", 0)
def slice_(q, w=11, h=9, t=1.5, crust="crust", crumb="crumb"):
    """A slice of bread standing on its edge, faces towards +-z."""
    k = Kit(q); n = k.n(10, 6, 5); O = [(-w * .40, 0), (w * .40, 0)] + [(w / 2 * cos(a) * (1.02 if 0 < i < n else .96), h * .36 + h * .64 * sin(a) ** .75) for i, a in enumerate([pi * j / n for j in range(n + 1)])]; k.shape([(x, -y) for x, y in O], t, crumb, side=crust, R=rot(90)); k.v = [p + V3(0, 0, -t / 2) for p in k.v]; return k
def bag(k, w=17, d=12, h=23, slot="kraft", seed=2):
    """A paper bag, open at the top, a little crumpled. Contents stick out at about y = h."""
    f = noise(seed, .03, 1.6); n = k.n(20, 8, 6); sq = lambda a, r, y: (abs(cos(a)) ** 7 + abs(sin(a)) ** 7) ** (-1 / 7) * f(V3(cos(a) * 1.4, y / 9, sin(a) * 1.4)); z = lambda a, r, y: sq(a, r, y); o = (1, d / w); r = w / 2
    k.lathe([(0, 0), (r, 0), (r * 1.02, h * .3), (r * .97, h * .55), (r * 1.03, h * .8), (r * 1.06, h), (r * 1.0, h), (r * .95, h * .75, "kraft2"), (0, h * .7, "kraft2")] if k.q == 1 else [(r, 0), (r * 1.0, h * .5), (r * 1.05, h), (0, h * .8, "kraft2")], n, slot, sq=o, wob=z)
    if k.q == 1: # the edge is cut in little teeth
        top = max(p[1] for p in k.v); i_ = [i for i, p in enumerate(k.v) if p[1] > top - 1e-6]; [k.v.__setitem__(i, k.v[i] + V3(0, .7 * (-1) ** (j % n), 0)) for j, i in enumerate(i_)]
    k.hand, k.hand2 = V3(-7.2, 0, -2), V3(7.2, 0, -2); return k
@thing("brot", "narrow", up=1)
def brot(q): k = bag(Kit(q)); k.put(loaf(q, 27, 12.5, 11, "crust", "crust2", 4, .03, 3), (-1, 13, -4.2), rot(0, 0, 76)); return k.put(Kit(q).leaf([(0, 0, 0), (0, 4, 0), (0, 8, 0)], 4.6, "wheat", n=k.n(4, 1, 1), up=V3(0, 0, 1), fold=0), (0, 6.5, 6.6)) if q < 3 else k
def roll(q, i=0): k = loaf(q, 10.5, 7.6, 7.2, "crust2" if i % 3 == 1 else "baked", "crust2", i, .03, 0, nu=9, nv=5); return k.leaf([(-3.8, 6.55, 0), (-1.8, 6.95, .2), (1.8, 6.95, -.2), (3.8, 6.55, 0)], 2.1, "crumb", n=k.n(4, 2, 1), fold=.05) if q < 3 else k
def napkin_basket(k, r=13, h=6.5):
    """A low bread basket with a checked cloth hanging over its rim. Contents lie at about y = h."""
    basket(k, r, h, 1); n = len(k.f); k.f, k.a, k.u = [[x[j] for j in range(n) if k.v[k.f[j][0]][1] <= h + 1.7] for x in (k.f, k.a, k.u)]      # (no handle)
    m = k.n(20, 12, 8); c = lambda u, v: "napkin" if (int(u * m) + int(v * k.n(5, 2, 2))) % 2 else "napkin2"
    k.surf(lambda u, v: V3(cos(tau * u) * (R := r * (.55 + .56 * v + (.16 * max(0, v - .7) * abs(cos(tau * u * 2)) ** 3 * 4))), h * .5 + (h * .68) * sin(min(1, v / .72) * pi / 2) - max(0, v - .72) * (9 + 11 * abs(cos(tau * u * 2)) ** 4) + (.5 * sin(tau * u * 7) * v if q_(k) else 0), sin(tau * u) * R), m, k.n(5, 2, 2), c, wrap=True).tex("cyl", 1); k.lathe([(r * .7, h * .62), (0, h * .55)], k.n(10, 6, 5), "napkin2"); k.hand, k.hand2 = V3(-7.2, 0, -2), V3(7.2, 0, -2); return k
q_ = lambda k: k.q == 1
@thing("broetchen", "narrow", up=1)
def broetchen(q): k = napkin_basket(Kit(q)); return many(k, roll, dome(k.n(7, 6, 5), 8.2, 6.2, 4.6, 2, .06), 14, (.98, 1.1))
def pretzel(q, i=0, k_=1.0, salt=True):
    """Upright, 16 cm wide, its belly at the bottom; it stands at y = 0."""
    k = Kit(q); P = [(3.6, -4.0, 1.1), (2.0, -2.3, 1.2), (.5, -.5, .8), (-.6, 1.1, -.3), (-3.4, 3.7, 0), (-6.6, 2.6, 0), (-7.3, -1.2, 0), (-4.4, -4.9, 0), (0, -6.0, 0), (4.4, -4.9, 0), (7.3, -1.2, 0), (6.6, 2.6, 0), (3.4, 3.7, 0), (.6, 1.1, .3), (-.5, -.5, -.8 + .2), (-2.0, -2.3, 1.0), (-3.6, -4.0, 1.1)]
    k.rod(P, lambda t: .72 + .92 * sin(pi * t) ** 2.4, k.n(6, 4, 3), "bretz", n=k.n(27, 15, 11)); q < 3 and k.leaf([(-3.4, -5.6, 1.75), (0, -6.4, 2.0), (3.4, -5.6, 1.75)], 1.5, "crumb", n=k.n(4, 2), fold=0, up=V3(0, 0, 1))
    if q == 1 and salt: R = random.Random(i); C = spline([V3(*p) for p in P], 60); [k.ball(.30, 4, 2, "icing", at=C[j] + V3(R.uniform(-.4, .4), R.uniform(-.3, .3), .75 + .92 * sin(pi * j / 59) ** 2.4)) for j in range(9 + i % 2, 52, 5)]
    k.v = [p + V3(0, 7.6, 0) for p in k.v]; return k
@thing("brezel", "narrow", up=1)
def brezel(q):
    k = napkin_basket(Kit(q), 12.5, 6)
    for i, (x, z, a, b, c) in enumerate(((-2.6, 4.4, -16, 4, 6), (3.4, -.2, -10, -10, -9), (-3.2, -4.6, -6, 10, 7))[:3 if q < 3 else 2]): k.put(pretzel(q, i), (x, 4.2, z), rot(a, b, c), 1.1)
    return k
@thing("hefezopf", "front", up=1)
def hefezopf(q):
    k = board(Kit(q), 36, 17); m = k.n(19, 11, 8)
    for s_n in range(3): k.rod([(lambda t, w: V3(-15.5 + 31 * t, 4.6 + 1.9 * w * cos(2 * (tau * 2.6 * t + s_n * tau / 3) * 1.0 + 1), 4.3 * w * sin(tau * 2.6 * t + s_n * tau / 3)))(t, .25 + .75 * sin(pi * min(1, max(0, t * .94 + .03))) ** .6) for t in [x / 24 for x in range(25)]], lambda t: 1.0 + 2.1 * sin(pi * t) ** .6, k.n(7, 5, 4), "baked", n=m, tone=1 - .05 * s_n)
    if q == 1: R = random.Random(2); [k.ball(.42, 4, 2, "icing", at=(R.uniform(-12, 12), 9.1 - abs(z) * .32, z)) for z in [R.uniform(-3.2, 3.2) for _ in range(14)]]
    return k
def cut_loaf(q, crust, crumb, seeds=None, h=10, w=13, l=21, seed=3, slashes=2, amp=.03, sl="crumb"):
    """A loaf on a board, its end cut off, slices in front of it."""
    k = board(Kit(q), 35, 19, handle=False); b = loaf(q, l * 1.25, w, h, crust, crust, seed, amp, slashes, sl); x0 = l * .33; b.v = [V3(min(p[0], x0), p[1], p[2]) for p in b.v]; k.put(b, (-4.4, 1.7, -1.2))
    c = slice_(q, w * .96, h * .93, 1.4, crust, crumb); k.put(c, (-4.4 + x0 + .3, 1.6, -1.2), rot(0, 90)); k.put(slice_(q, w * .9, h * .86, 1.4, crust, crumb), (9.6, 1.9, .4), rot(-62, 96)); q < 3 and k.put(slice_(q, w * .88, h * .84, 1.4, crust, crumb), (13.0, 2.0, -.2), rot(-72, 84))
    if seeds and q == 1:
        R = random.Random(seed); T = b.bvh()
        for i in range(30): x, z = R.uniform(-l * .5, x0 - 1.5), R.uniform(-w * .40, w * .40); hit = T.ray_cast(Vector((x, 40, z)), Vector((0, -1, 0))); hit[0] is not None and k.leaf([V3(-.62, 0, 0), V3(0, .22, 0), V3(.62, 0, 0)], .62, seeds[i % len(seeds)], n=2, fold=-.5) and [k.v.__setitem__(j, V3(-4.4, 1.7, -1.2) + np.array(hit[0]) + V3(0, .12, 0) + dirs(np.array(hit[1]) + V3(1e-4, 0, 0)) @ rot(0, i * 67) @ k.v[j]) for j in range(len(k.v) - 5, len(k.v))]
    return k
@thing("kuerbisbrot", "front", up=1)
def kuerbisbrot(q): return cut_loaf(q, "sponge3", "crumbO", ("seedG",), 11, 14.5, 20, 3, 0)
@thing("sonnenblumenbrot", "front", up=1)
def sonnenblumenbrot(q): return cut_loaf(q, "crust3", "ryecrumb", ("seed", "seedB"), 10, 12.5, 22, 5, 0)
def tin_loaf(q, crust, crumb, top, n=3, l=17):
    """A loaf from a tin: straight sides, a round back, slices leaning in front of it."""
    k = board(Kit(q), 35, 19); w, h = 10.5, 8.6
    def O(u, g=1.0): a = u * 4; x = (-w / 2, w / 2 * (2 * (a - 1) - 1) if 1 < a < 3 else 0, w / 2)[0 if a <= 1 else 1 if a < 3 else 2]; y = h * .78 * (a if a <= 1 else 1 if a < 3 else 4 - a) + (h * .25 * sin(pi * (a - 1) / 2) ** .7 if 1 < a < 3 else 0); return V3(0, y * g, x * (1 + .06 * min(1, y / h)))
    k.surf(lambda u, v: O(u) + V3(-15 + l * v, 1.7, -.8), k.n(12, 6, 5), k.n(3, 1, 1), lambda u, v: top if .25 < u < .75 else crust).tex("box", 0); N = k.n(12, 6, 5)
    def piece(t): c = Kit(q); pts = [O(i / N) for i in range(N + 1)]; c.shape([(p[2], -p[1]) for p in pts], t, crumb, side=crust, R=rot(90)); return c
    k.put(piece(.3), (-15 + l, 1.7, -.8), rot(0, 90)); k.put(piece(.3), (-15 - .3, 1.7, -.8), rot(0, 90))
    for i in range(k.n(n, 2, 1)): k.put(piece(1.5), (5.6 + i * 3.5, 1.75 + .1 * i, -.8 + .5 * i), rot(0, 90 + 5 * i) @ rot(38 + 15 * i))
    return k
@thing("maisbrot", "front", up=1)
def maisbrot(q):
    k = tin_loaf(q, "cheddar", "vanilla", "baked"); R = random.Random(1)
    if q == 1: [k.ball(.55, 5, 3, "corn", at=(R.uniform(-14, 1), 10.2 - abs(z) * .30, -.8 + z)) for z in [R.uniform(-3, 3) for _ in range(9)]]
    return k
@thing("vollkornbrot", "front", up=1)
def vollkornbrot(q):
    k = tin_loaf(q, "rye", "ryecrumb", "crust3", l=16); R = random.Random(4)
    if q < 3: [k.leaf([V3(x - .7, 10.5 - abs(z) * .30, z - .8), V3(x, 10.75 - abs(z) * .30, z - .8), V3(x + .7, 10.5 - abs(z) * .30, z - .8)], .9, "oat", n=2, fold=-.2) for x, z in [(R.uniform(-14, 0), R.uniform(-3.6, 3.6)) for _ in range(k.n(26, 6))]]
    return k
@thing("holzofenbrot", "front", up=1)
def holzofenbrot(q):
    k = board(Kit(q), 33, 24); k.shape([(12.5 * cos(tau * i / 12), 10.2 * sin(tau * i / 12)) for i in range(12)], .1, "wood", at=(0, 1.65, 0)); f = noise(6, .03); r = 11.8; H = 10.5
    top = lambda x, z, g=1.0: V3(x, 1.7 + H * .30 + H * .72 * math.sqrt(max(0, 1 - (x * x + z * z) / (r * r * 1.0))) ** .9 * g, z)
    k.surf(lambda u, v: (d := V3(sin(pi * v) * cos(tau * u), -cos(pi * v), sin(pi * v) * sin(tau * u))) * V3(r, H * .72 if d[1] > 0 else H * .30, r) * (f(d) if d[1] < .8 else 1) + V3(0, 1.7 + H * .30, 0), k.n(18, 9, 7), k.n(9, 5, 4), lambda u, v: "crust3" if v > .32 else "rye", wrap=True, poles=(True, True)).tex("box", 0)
    if q < 3: # a cross cut into the crust, dusted with flour, and the rings of the proving basket
        for a in (0, 90): c, s_n = cos(math.radians(a + 20)), sin(math.radians(a + 20)); k.leaf([top(c * t, s_n * t, 1.02) + V3(0, .25, 0) for t in [-8.6 + 17.2 * x / 8 for x in range(9)]], 2.0, "crumb", n=k.n(8, 4), fold=0)
        for rr in (8.2, 10.2)[:k.n(2, 1)]: [k.line([top(rr * cos(a), rr * sin(a), 1.015) + V3(0, .18, 0) for a in [b + .36 + 1.0 * x / 4 for x in range(5)]], .75, "flour", up=V3(0, 1, 0)) for b in [math.radians(20) + pi / 2 * j for j in range(4)]]
    return k
def cookie(q, i=0):
    k = Kit(q); R = random.Random(i); k.lathe([(3.5, 0), (3.9, .5), (3.2, 1.15), (0, 1.35)] if q < 3 else [(3.8, .2), (0, 1.3)], k.n(9, 6, 5), "baked", tone=1 - .07 * (i % 3), wob=lambda a, r, y: 1 + .05 * sin(a * 3 + i) + .03 * sin(a * 7))
    if q == 1: [k.leaf([V3(x - .6, 1.32, z), V3(x, 1.55, z), V3(x + .6, 1.32, z)], .8, "oat" if j % 3 else "choc", n=2, fold=-.2) for j, (x, z) in enumerate([(2.4 * R.random() ** .5 * cos(a), 2.4 * R.random() ** .5 * sin(a)) for a in [j * 1.3 for j in range(5)]])]
    return k
@thing("haferkekse", "flat", up=1)
def haferkekse(q):
    k = plate(Kit(q), 13, "china", "mint")
    for i, (x, y, z, a) in enumerate([(5.8 * cos(j * tau / 6), 1.5, 5.8 * sin(j * tau / 6), 14) for j in range(6)] + [(4.2 * cos(j * tau / 4 + .5), 3.1, 4.2 * sin(j * tau / 4 + .5), 10) for j in range(4)] + [(-.6, 5.4, .3, 24)]): q > 2 and i % 2 or k.put(cookie(q, i), (x, y, z), rot(a * sin(i * 2.0), i * 50, a * cos(i * 2.0)), 1.05)
    return k
@thing("fladenbrot", "front", up=1)
def fladenbrot(q):
    k = board(Kit(q), 32, 25, "wood2"); f = noise(3, .03); r = 12.2; m = k.n(20, 10, 7); hgt = lambda x, z: 4.1 + (.50 * (abs(sin(x * 1.05 + .5)) + abs(sin(z * 1.05))) if q == 1 else 0) - 1.7 * min(1, (x * x + z * z) / r ** 2) ** 4
    k.surf(lambda u, v: (lambda R: V3(cos(tau * u) * R, (1.7 if v < .01 else 2.7 if v < .2 else hgt(cos(tau * u) * R, sin(tau * u) * R)), sin(tau * u) * R))((r * .95 if v < .01 else r if v < .2 else r * .93 * (1 - v) / .8 if q < 2 else r * (1 - v)) * f(V3(cos(tau * u), 0, sin(tau * u)))), m, k.n(6, 3, 3), lambda u, v: "crust2" if v < .3 else "baked", lambda u, v: 1 + .08 * ((int(u * m) + int(v * 6)) % 2), wrap=True, poles=(False, True)).tex("box", 0)
    if q == 1: R = random.Random(5); [k.leaf([V3(x - .45, hgt(x, z) + .12, z), V3(x, hgt(x, z) + .3, z), V3(x + .45, hgt(x, z) + .12, z)], .55, "seedB" if i % 3 == 0 else "seed", n=1, tip=.8, fold=0) for i, (x, z) in enumerate([(10 * R.random() ** .5 * cos(a), 10 * R.random() ** .5 * sin(a)) for a in [j * 2.4 for j in range(44)]])]
    return k

# ---- cakes: a plate, layers, one piece already gone so that the inside shows
def cake(k, layers, side, top, r=12.5, h=7.5, gap=(48, 104), rim=None, pl=("china", "china2"), y0=1.0):
    """layers: [(colour, share of the height)] from the bottom; -> height of the top"""
    plate(k, r + 3.6, *pl); k.hand, k.hand2 = V3(-10.4, 0, -4), V3(10.4, 0, -4); n = k.n(22, 10, 8); g0, g1 = gap; prof = [(r * .98, y0), (r, y0 + h * .5), (r, y0 + h * .92), (r * .96, y0 + h, rim or side), (0, y0 + h, top)] if k.q == 1 else [(r, y0), (r, y0 + h), (0, y0 + h, top)]
    k.lathe(prof, n, side, arc=(g1, g0 + 360)); T = sum(t for _, t in layers)
    for a in gap:
        c, s_n, y = cos(math.radians(a)), sin(math.radians(a)), y0
        for slot, t in layers: y1 = y + h * t / T; k.face([k.vert(V3(c * x, yy, s_n * x), "root") for x, yy in ((0, y), (r * .985, y), (r * .985, y1), (0, y1))], slot); y = y1
    return y0 + h
def ring(n, r, gap=(48, 104), full=False):
    """n places round a cake, leaving out the gap -> [(x, z, angle)]"""
    g0, g1 = (0, 0) if full else gap; return [(r * cos(a), r * sin(a), a) for a in [math.radians(g1 + (360 - g1 + g0) * (i + .5) / n) for i in range(n)]]
def rosette(q, slot="cream", s_=1.0): return Kit(q).lathe([(1.7 * s_, 0), (1.45 * s_, .9 * s_), (.7 * s_, 1.6 * s_), (0, 2.2 * s_)] if q == 1 else [(1.7 * s_, 0), (0, 2 * s_)], 6 if q == 1 else 4, slot, wob=lambda a, r, y: 1 + .14 * cos(a * 6 + y * 3))
def half_berry(q, r=2.1): k = Kit(q); k.grid(lambda u, v: V3(cos(tau * u) * (w := r * cos(pi / 2 * v) ** .6 * (1 - .12 * v)), r * 1.5 * v, sin(tau * u) * w), k.n(6, 5, 4), k.n(3, 1, 1), "straw1", lambda u, v: 1.05 - .1 * v, wrap=True, poles=(False, True)); return k
@thing("karottenkuchen", "front", up=1)
def karottenkuchen(q):
    k = Kit(q); y = cake(k, [("sponge3", 3), ("icing", .8), ("sponge3", 3), ("icing", 1)], "icing", "icing", pl=("china", "leaf2")); R = random.Random(3)
    for x, z, a in ring(k.n(10, 6, 4), 8.6): c = Kit(q).lathe([(0, 4.6), (.9, 1.2), (1.0, .2), (0, 0)], k.n(6, 4, 3), "carrot"); q < 3 and [c.leaf([(0, .1, 0), (b * .7, -1.2, .3), (b * 1.5, -2.3, .2)], 1.0, "leaf", n=k.n(2, 1), up=V3(0, 0, 1)) for b in (-1, 0, 1)[:k.n(3, 1)]]; k.put(c, (x, y + .7, z), dirs((-cos(a), 0, -sin(a))), 1.12)
    if q == 1: [k.leaf([V3(12.5 * cos(a), h - .4, 12.5 * sin(a)), V3(12.8 * cos(a), h, 12.8 * sin(a)), V3(12.5 * cos(a), h + .5, 12.5 * sin(a))], .9, "baked2" if i % 2 else "sponge", n=2, up=V3(cos(a), 0, sin(a))) for i, (a, h) in enumerate([(math.radians(R.uniform(108, 404)), R.uniform(1.6, 3.8)) for _ in range(34)])]
    return k
@thing("erdbeerkuchen", "front", up=1)
def erdbeerkuchen(q):
    k = Kit(q); y = cake(k, [("sponge", 3), ("cream", 1.6), ("sponge", 1.6), ("jam", .5)], "sponge", "jam", h=5.6, rim="cream", pl=("china", "pink"))
    for n, r in ((k.n(13, 8, 5), 10.4), (k.n(8, 4, 3), 6.4), (k.n(4, 0, 0), 2.6)): [k.put(half_berry(q), (x, y - .1, z), rot(8 * sin(a * 3), i * 50, 0), 1.18 if r > 9 else 1.26) for i, (x, z, a) in enumerate(ring(n, r))]
    if q == 1: [k.put(rosette(1, s_=.6), (x, y - .1, z), rot(0, i * 30)) for i, (x, z, a) in enumerate(ring(12, 12.0))]
    return k
@thing("kaesekuchen", "front", up=1)
def kaesekuchen(q):
    k = Kit(q); y = cake(k, [("baked2", 1), ("cheese", 6)], "baked", "vanilla", h=7, rim="baked2", pl=("china", "lemon"))
    if q < 3: # the top: browned in the middle, a few cracks
        n = k.n(20, 9); f = noise(4, .10); k.lathe([(9.8, y + .04), (0, y + .30)], n, "cheddar", arc=(104, 408), wob=lambda a, r, yy: f(V3(cos(a), 0, sin(a)))); k.lathe([(7.0, y + .16), (0, y + .5)], n, "baked", arc=(104, 408), wob=lambda a, r, yy: f(V3(cos(a) * 1.3, 1, sin(a))))
    if q == 1: [k.put(half_berry(1, 1.5), (x, y, z), rot(0, i * 40)) for i, (x, z, a) in enumerate(ring(3, 2.6))]; [k.leaf([(x, y + .3, z), (x + 1.6, y + 1.5, z + .4), (x + 3.2, y + 1.1, z + .2)], 1.8, "leaf2", n=3) for x, z in ((-.5, -1), (-2, 1))]
    return k
@thing("apfelkuchen", "front", up=1)
def apfelkuchen(q):
    k = Kit(q); y = cake(k, [("baked", 1), ("applef", 4), ("baked", .7)], "baked", "applef", h=5.4, pl=("china", "red")); hid = lambda x, z: math.hypot(x, z) < .4 or 46 < math.degrees(math.atan2(z, x)) < 106
    for a in (30, 120): # the lattice
        for j in range(k.n(5, 4, 3)):
            o = -8.8 + 17.6 * j / k.n(4, 3, 2); L = math.sqrt(max(1, 11.4 ** 2 - o * o)); m = k.n(12, 6, 4); P = [rot(0, a) @ V3(-L + 2 * L * i / m, y + .25 + (.22 if (i + j + a // 30) % 2 else 0), o) for i in range(m + 1)]; run = []
            for p in P + [None]:
                if p is not None and not hid(p[0], p[2]): run.append(p); continue
                if len(run) > 1: k.rod(run, 1.0, k.n(4, 3, 3), "baked", 1.05, flat=.55, caps=(False, False))
                run = []
    k.rod([V3(11.9 * cos(a), y + .15, 11.9 * sin(a)) for a in [math.radians(104 + 304 * i / k.n(26, 11, 8)) for i in range(k.n(27, 12, 9))]], lambda t: 1.15 + (.18 * (round(t * 26) % 2) if q == 1 else 0), k.n(5, 3, 3), "baked2"); return k
@thing("beerenkuchen", "front", up=1)
def beerenkuchen(q):
    k = Kit(q); y = cake(k, [("baked", 1.2), ("cream", 2), ("redcab", 2)], "baked", "jam", h=5.2, pl=("china", "berry2")); k.lathe([(12.6, 1), (13.2, y + .8), (12.4, y + 1.1), (11.6, y)], k.n(24, 10, 8), "baked", arc=(104, 408), wob=lambda a, r, yy: 1 + .02 * cos(a * 16))
    R = random.Random(2); i = 0
    for n, r in ((k.n(17, 9, 6), 10.0), (k.n(11, 5, 4), 6.6), (k.n(6, 3, 0), 3.4)):
        for x, z, a in ring(n, r): i += 1; k.ball(1.65 if i % 3 else 1.9, k.n(6, 4, 4), k.n(3, 2, 2), ("berry", "cherry", "berry3", "straw1", "berry2")[i * 7 % 5], at=(x, y + .8 + R.uniform(-.2, .4), z))
    if q < 3: [small_leaf(k, (x, y + 1.6, z), a, 4.5, 2.4, "leaf2") for x, z, a in ((1.0, -1.5, 5.2), (-1.5, .5, 2.6), (0, -8, 4))[:k.n(3, 1)]]
    return k
@thing("kirschtorte", "front", up=1)
def kirschtorte(q):
    k = Kit(q); y = cake(k, [("sponge2", 2), ("cream", 1.2), ("jam", .8), ("sponge2", 2), ("cream", 1.4), ("sponge2", 1.6), ("cream", .6)], "icing", "icing", h=9); R = random.Random(7)
    for i, (x, z, a) in enumerate(ring(k.n(9, 6, 4), 9.8)): k.put(rosette(q, s_=1.12), (x, y - .1, z), rot(0, i * 25)); k.ball(1.35, k.n(6, 4, 4), k.n(4, 3, 2), "cherry", at=(x, y + 2.5, z))
    if q < 3: # chocolate shavings
        for i in range(k.n(40, 10)):
            a = math.radians(R.uniform(108, 404)); side = i % 2; p = V3(12.55 * cos(a), R.uniform(1.5, 5.0), 12.55 * sin(a)) if side else V3(5.6 * R.random() ** .5 * cos(a), y + .25 + .5 * R.random(), 5.6 * R.random() ** .5 * sin(a)); d = V3(-sin(a) * .5, R.uniform(-1, 1), cos(a) * .5) if side else V3(cos(i * 2.0), .15, sin(i * 2.0)); k.line([p - d * 1.0, p + (V3(cos(a), 0, sin(a)) if side else V3(0, 1, 0)) * .35, p + d * 1.0], 1.0, "choc", R.uniform(.85, 1.15), up=V3(cos(a), 0, sin(a)) if side else V3(0, 1, 0))
    return k
@thing("eistorte", "front", up=1)
def eistorte(q):
    k = Kit(q); y = cake(k, [("choc", .7), ("pink", 2.2), ("vanilla", 2.2), ("mint", 2.2), ("icing", .5)], "vanilla", "icing", h=9, pl=("china", "pink")); y0 = 1.0
    r = 12.56; k.lathe([(r, y0), (r, y0 + .8, "choc"), (r, y0 + 3.4, "pink"), (r, y0 + 6.0, "vanilla"), (r, y0 + 8.4, "mint")], k.n(22, 10, 8), "choc", arc=(104, 408)); k.f, k.a, k.u = [[x[j] for j in range(len(k.f)) if not (k.a[j][0] == "vanilla" and all(abs(math.hypot(k.v[i][0], k.v[i][2]) - 12.5) < .02 or abs(math.hypot(k.v[i][0], k.v[i][2]) - 12.25) < .02 for i in k.f[j]))] for x in (k.f, k.a, k.u)]
    n = k.n(26, 11, 8); k.lathe([(12.75, y - 1.7), (12.9, y - .6), (12.3, y + .35), (0, y + .35)] if q < 3 else [(12.8, y - 1.2), (12.4, y + .3), (0, y + .3)], n, "choc", arc=(104, 408)); q == 1 and [k.v.__setitem__(i, p - V3(0, 1.5 * max(0, sin(math.atan2(p[2], p[0]) * 7)) ** 2, 0)) for i, p in enumerate(k.v) if abs(p[1] - (y - 1.7)) < 1e-6 and math.hypot(p[0], p[2]) > 12.7]
    for i, (x, z, a) in enumerate(ring(k.n(8, 5, 4), 8.8)): k.put(rosette(q, ("pink", "icing")[i % 2], 1.25), (x, y + .2, z)); q == 1 and i % 2 == 0 and k.rod([(x, y + 1.2, z), (x * 1.12, y + 6.6, z * 1.12)], .55, 5, "baked")
    q < 3 and k.ball(2.6, k.n(8, 5), k.n(5, 3), "shake", at=(0, y + 1.8, 0)); return k
@thing("kuchen", "front", up=1)
def kuchen(q):
    k = plate(Kit(q), 15.5, "china", "china2"); k.hand, k.hand2 = V3(-10.4, 0, -4), V3(10.4, 0, -4); r, h, m = 12.2, 11, k.n(30, 11, 8); O = [(1.0, 0), (1.03, .22), (.97, .52), (.80, .84), (.58, 1.0), (.40, .90), (.27, .55), (.24, 0)] if q == 1 else [(1.0, 0), (1.0, .4), (.6, 1.0), (.3, .7), (.24, 0)]; wob = lambda a, rr, y: 1 + (.05 * cos(a * 10 + y * .16) * min(1, rr / r * 1.6) if q == 1 else 0)
    k.lathe([(r * a, 1 + h * b, "icing" if b > .8 else "baked") for a, b in O], m, "baked", arc=(104, 408), wob=wob).tex("cyl", 1, only=("baked",))
    for a in (48, 104): c, s_n = cos(math.radians(a)), sin(math.radians(a)); k.face([k.vert(V3(c * x * r * .99, 1 + h * y * .985, s_n * x * r * .99), "root") for x, y in O], "sponge")
    if q == 1: [k.leaf([V3(p[0] * r * cos(a), 1 + h * p[1], p[0] * r * sin(a)) * V3(1.015, 1.01, 1.015) for p in ((.70, .94), (.88, .74), (.98, .50))], 2.0, "icing", n=3, up=V3(cos(a), .6, sin(a)), fold=.1) for a in [math.radians(118 + 28 * i) for i in range(11)]]
    return k
@thing("pflaumenkuchen", "front", up=1)
def pflaumenkuchen(q):
    k = Kit(q); w, d = 33, 22; k.shape(rrect(w, d, 1.6, k.n(2, 1, 1)), 1.2, "steel"); k.slab((0, 1.6, 0), (w + 1.2, .7, d + 1.2), "steel", 0); k.slab((0, 2.5, 0), (w - 1.0, 2.6, d - 1.0), "baked", .5); k.tex("box", 0, only=("baked",)); nx, nz = k.n(7, 6, 5), k.n(4, 3, 3); R = random.Random(2)
    for i in range(nx):
        for j in range(nz):
            x, z = -w / 2 + .6 + (w - 1.2) * (i + .5) / nx, -d / 2 + .6 + (d - 1.2) * (j + .5) / nz; h = Kit(q); h.grid(lambda u, v: V3((v - .5) * 5.4, 1.35 * sin(pi * u) * sin(pi * min(1, .12 + v * .8)) - .1, (u - .5) * 4.0 * sin(pi * min(1, .14 + v * .76)) ** .8), k.n(4, 2, 2), k.n(3, 2, 2), lambda u, v: "jam" if .2 < u < .8 else "plum"); k.put(h, (x, 3.75, z), rot(16, 90 + R.uniform(-8, 8)), 1.0 if q < 3 else 1.1)
    if q == 1: [k.ball(R.uniform(.35, .7), 4, 2, "sponge" if i % 3 else "icing", at=(R.uniform(-15, 15), 4.3, R.uniform(-9.6, 9.6))) for i in range(34)]
    k.hand, k.hand2 = V3(-10.4, 0, -5), V3(10.4, 0, -5); return k
@thing("apfelstrudel", "front", up=1)
def apfelstrudel(q):
    k = Kit(q); k.shape(rrect(37, 17, 7.5, k.n(4, 2, 1)), 1.0, "china", bev=.2 if q == 1 else 0); k.shape(rrect(35.4, 15.4, 6.8, k.n(4, 2, 1)), .15, "china2", at=(0, .98, 0)); k.shape(rrect(34, 14, 6.2, k.n(4, 2, 1)), .15, "china", at=(0, 1.08, 0)); n, m = k.n(12, 7, 5), k.n(9, 4, 2); f = noise(2, .03)
    S = lambda u, v, g=1.0: (lambda a: V3(-14.5 + 21 * v, 1.2 + max(0, 3.4 + (3.5 + (.35 * sin(v * 26 + a * 1.2) if q == 1 else 0)) * g * sin(a) * (1 if sin(a) > 0 else .97)), (5.7 * g) * cos(a) * f(V3(v * 3, sin(a), cos(a)))))(tau * u)
    k.surf(lambda u, v: S(u, v), n, m, lambda u, v: "icing" if .10 < u < .40 and q < 3 else "baked", wrap=True).tex("cyl", 0, only=("baked",))
    def end(x, turn, t): # a cut end: pastry outside, apple and raisins inside
        c = Kit(q); O = [(5.7 * cos(tau * i / n), 3.4 + 3.45 * sin(tau * i / n)) for i in range(n)]; c.shape([(a, -b) for a, b in O], t, "applef", side="baked", R=rot(90)); q == 1 and [patch(c, disc(1.0 if i % 3 else .8, 5, i), "baked2" if i % 3 == 0 else "vanilla", at=(3.4 * cos(i * 2.4) * (i / 8) ** .5, 3.4 + 2.1 * sin(i * 2.4) * (i / 8) ** .5, t + .06)) for i in range(1, 9)]; k.put(c, x, turn)
    end((6.5 - .1, 1.2, 0), rot(0, 90), .15); end((-14.6, 1.2, 0), rot(0, 90), .1); end((8.6, 1.6, .4), rot(0, 84) @ rot(-40), 2.2); q < 3 and end((12.2, 1.7, .2), rot(0, 97) @ rot(-58), 2.2); k.hand, k.hand2 = V3(-10.4, 0, -4), V3(10.4, 0, -4); return k

# ========================= CUPS AND PLATES =========================
def cup(q, what="coffee", foam=None, body="china", band="china2", r=4.1, h=6.2, saucer=True):
    k = Kit(q); y0 = 1.0 if saucer else 0; n = k.n(11, 7, 5); bow = lambda t: r * (.56 + .44 * math.sin(min(1, t * 1.05) * pi / 2) ** .8)
    k.lathe([(0, y0), (r * .55, y0), (r * .55, y0 + .5), (bow(.45), y0 + h * .4), (r * .985, y0 + h * .80), (r * 1.02, y0 + h, band), (r * .93, y0 + h, body), (r * .90, y0 + h * .82, body), (0, y0 + h * .82, foam or what)] if q == 1 else [(r * .5, y0), (r * .9, y0 + h * .45), (r, y0 + h, body), (r * .9, y0 + h * .85), (0, y0 + h * .85, foam or what)], n, body)
    if q < 3: k.rod([(r * .93, y0 + h * .80, 0), (r * 1.5, y0 + h * .82, 0), (r * 1.62, y0 + h * .50, 0), (r * .98, y0 + h * .28, 0)], .48, k.n(5, 3), body, n=k.n(7, 4), flat=1.5, caps=(False, False))
    if saucer: k.lathe([(r * .9, 0), (r * 1.85, 1.3), (r * 1.86, 1.6), (r * 1.65, 1.45, band), (r * .9, .85, body), (0, .85)] if q == 1 else [(r * .9, 0), (r * 1.88, 1.5), (0, .9)], n + (2 if q == 1 else 0), body)
    return k
@thing("tray", "front", up=1)
def tray(q):
    k = Kit(q); n = k.n(28, 10, 8); sq = lambda a, r, y: (abs(cos(a)) ** 4 + abs(sin(a)) ** 4) ** -.25; oval = (1.0, .68)
    k.lathe([(0, 0), (19.5, 0), (20.6, .8), (21.8, 3.2), (21.2, 3.5), (20.0, 1.4), (19.2, 1.0), (0, 1.0)] if q == 1 else [(0, 0), (19.5, 0), (21.8, 3.4), (19.5, .9), (0, .9)], n, "wood", sq=oval, wob=sq).tex("box", 0)
    for s in (-1, 1): k.rod([(s * 21.0, 2.8, -4.5), (s * 22.6, 5.4, -3.6), (s * 23.2, 6.0, 0), (s * 22.6, 5.4, 3.6), (s * 21.0, 2.8, 4.5)], .62, k.n(6, 3, 3), "brass", n=k.n(9, 4, 3), caps=(False, False))
    for x, z, a, w in ((-10.5, 4.5, 40, "coffee"), (10.5, 3.6, 150, "coffee"), (.3, -5.2, 250, "coffee")): k.put(cup(q, w, "crema" if x > 1 else None), (x, 1.0, z), rot(0, a), .86)
    k.hand, k.hand2 = V3(-10.5, 0, -8), V3(10.5, 0, -8); return k

# ========================= POSES, PICTURES, CHECKS =========================
def _render(k, path, centre, width, size, spp=28, up=14, labels=()):
    """A picture of a Kit in body units (front view, a little from above) with Blender's own renderer on the processor."""
    import bpy
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    me = bpy.data.meshes.new("m"); me.from_pydata([(p[0], -p[2], p[1]) for p in k.v], [], [list(f) for f in k.f]); ob = bpy.data.objects.new("m", me); bpy.context.collection.objects.link(ob); mats = {}; lin = lambda c: (c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)
    ids = []
    for a in k.a:
        q = (a[0], round(a[1], 1))
        if q not in mats:
            c = PAL.get(a[0]) or (a[0] if a[0][0] == "#" else "#9AA6B2", "plain", .8, 0); mt = bpy.data.materials.new(str(q)); mt.use_nodes = True; b = mt.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*[lin(int(c[0][j:j + 2], 16) / 255) * min(1.2, .45 + .55 * q[1]) for j in (1, 3, 5)], 1); b.inputs["Roughness"].default_value = max(.12, c[2]); b.inputs["Metallic"].default_value = c[3] * .8; me.materials.append(mt); mats[q] = len(me.materials) - 1
        ids.append(mats[q])
    me.polygons.foreach_set("material_index", ids); me.polygons.foreach_set("use_smooth", [True] * len(ids))
    for text, x, y, z, h in labels: cu = bpy.data.curves.new("t", "FONT"); cu.body = text; cu.size = h; cu.align_x = "CENTER"; o = bpy.data.objects.new("t", cu); o.location = (x, -z, y); o.rotation_euler = (math.pi / 2 - math.radians(up), 0, 0); mt = bpy.data.materials.new("t"); mt.use_nodes = True; mt.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.01, .015, .03, 1); cu.materials.append(mt); bpy.context.collection.objects.link(o)
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = spp; sc.cycles.max_bounces = 3; sc.cycles.use_denoising = False; sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y = size; sc.render.resolution_percentage = 100
    w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.66, .74, .84, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .72; sc.world = w
    L = bpy.data.lights.new("s", "SUN"); L.energy = 2.7; L.angle = .05; lo = bpy.data.objects.new("s", L); lo.rotation_euler = (math.radians(46), 0, math.radians(35)); bpy.context.collection.objects.link(lo)
    cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.ortho_scale = width; co = bpy.data.objects.new("c", cam); bpy.context.collection.objects.link(co); sc.camera = co; e = math.radians(up); co.location = (centre[0], -centre[2] - 30 * math.cos(e), centre[1] + 30 * math.sin(e)); co.rotation_euler = (math.pi / 2 - e, 0, 0)
    sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 88; sc.render.filepath = path; bpy.ops.render.render(write_still=True); print("picture", os.path.relpath(path), flush=True)
def _args(a): opt = dict(x.split("=", 1) for x in a if "=" in x); ids = [x for x in a if "=" not in x] or list(THINGS); return opt, [i for x in ids for i in ([x] if x in THINGS else [t for t in THINGS if THINGS[t][1] == x])]
def look(a):
    """Things on a sheet, each filling its field, turned a little; the number under each = triangles."""
    opt, ids = _args(a); q, cols, per, px = int(opt.get("l", 1)), int(opt.get("cols", 6)), int(opt.get("per", 36)), int(opt.get("px", 250)); turn = float(opt.get("turn", 28)); up = float(opt.get("up", 22)); ce, se = math.cos(math.radians(up)), math.sin(math.radians(up)); jobs = []
    for id in ids:
        try: k = make(id, q)
        except Exception as e: import traceback; print("FAILED", id, repr(e), traceback.format_exc().splitlines()[-4:], flush=True); continue
        V = np.array(k.v); print(id, "triangles", len(k.f), "" if len(k.f) <= LIMIT[q] else "TOO MANY", "uncut", k.raw, "points", len(k.v), "colours", len({a[0] for a in k.a}), "size cm", np.round(np.ptp(V, axis=0), 1), flush=True); jobs.append((id, k))
        if np.ptp(V[:, 1]) > 80 and q == 1: h = Kit(); h.put(k); top = V[:, 1].max() - 34; keep = [j for j, f in enumerate(h.f) if np.mean([h.v[i][1] for i in f]) > top - 12]; h.f, h.a, h.u = [h.f[j] for j in keep], [h.a[j] for j in keep], [h.u[j] for j in keep]; h.v = [p if p[1] > top else V3(p[0], top, p[2]) for p in h.v]; jobs.append((id + " (end)", tidy(h)))
    for s in range(0, len(jobs), per):
        part, out, lab = jobs[s:s + per], Kit(), []; rows = -(-len(part) // cols)
        for i, (id, k) in enumerate(part):
            V = np.array(k.v); lo, hi = V.min(axis=0), V.max(axis=0); c = (lo + hi) / 2; hold = THINGS[id.split()[0]][1]; R = rot(0, turn if hold != "sheet" else 180 + turn * .6 if opt.get("back") else turn * .6); z = 1.62 / max(np.ptp(V[:, 1]) * ce + se * np.hypot(*np.ptp(V[:, [0, 2]], axis=0)), .93 * np.hypot(np.ptp(V[:, 0]), .6 * np.ptp(V[:, 2])), 1e-3); at = V3(i % cols * 2, -(i // cols) * 2.05 / ce, 0); o = Kit(); o.put(k, -c); out.put(o, at, R, z); lab.append((f"{id}  {len(k.f)}", at[0], at[1] - 1.02 / ce, 0, .15))
        _render(out, os.path.join(OUT, opt.get("out", "props-look") + (f"-{s // per + 1}" if len(jobs) > per else "") + ".jpg"), ((cols - 1), -(rows - 1) * 1.025 / ce - .06, 0), 2 * max(cols, rows * 1.03), (cols * px, round(rows * px * 1.03)), up=up, labels=lab)

WHO = {"kid": dict(kid=1, fem=.25), "woman": dict(fem=1), "heavy": dict(masc=1, heavy=.95), "man": dict(masc=1), "old": dict(fem=1, elder=1, heavy=.3)}; DRESS = {"kid": ("#E0A93A", "#3F5F8F"), "woman": ("#E8E2D4", "#46597A"), "heavy": ("#8A3A32", "#3F5F8F"), "man": ("#4E6E8E", "#39424F"), "old": ("#7A5A86", "#4A4A55")}
class People:
    """Dressed people in any shape and moment, exactly as the app moves them, to try things on."""
    def __init__(s):
        import base, clothes, clips
        s.B = B = base.load(); s.clips = clips.CLIPS; hide = set(); G = []
        for n in ("top:shirt", "bottom:jeans", "shoes:sneakers"): m, kw = clothes.PARTS[n](B, 1); hide |= set(kw["meta"].get("hide", ())); G.append((n, m))
        b = B.as_mesh([z for z in ZONES if z not in hide]); s.body = Mesh(); s.body.v, s.body.w, s.body.f, s.body.a = list(b.v), list(b.w), list(b.f), [("skin", 1, "")] * len(b.f); s.zone = [B.zone[i] for i, z in enumerate(B.zone) if z not in hide]
        for n, m in G: s.zone += [n] * len(m.f); s.body.add(m)
        s.first = {}
    def moment(s, who, clip="idle", t=0.0, hold=None):
        mix = WHO[who]; B = s.B
        if who not in s.first: s.first[who] = (B.shaped(s.body.v, s.body.w, mix), B.joints(mix))
        P, J2 = s.first[who]; L, hp, _ = rig.solve(s.clips[clip]["fn"](t)); leg = (J2["legL"][1] - J2["footL"][1]) / (J["legL"][1] - J["footL"][1])
        if hold: H, _, _ = rig.solve(pose(hold, t)); arms = HOLDS[hold][0]; L.update({b: R for b, R in H.items() if b[-1] in arms and b[:-1] in ("clav", "arm", "fore", "hand", "thumb", "indx", "indt", "fing", "tip")})
        e = mix.get("elder", 0)
        if e:
            for b, x in (("spine", .10), ("chest", .12), ("neck", -.06), ("head", -.12)): L[b] = L[b] @ rig.rx(x * e)
        G, X = {"root": np.eye(3)}, {"root": V3(0, 0, 0)}
        for b in BONES[1:]: p = PARENT[b]; X[b] = X[p] + G[p] @ (J2[b] - J2[p]) + (hp * leg if b == "hips" else 0); G[b] = G[p] @ L.get(b, np.eye(3))
        W_ = np.array(s.body.w); out = np.zeros_like(P)
        for i, b in enumerate(BONES): out += W_[:, i:i + 1] * ((P - J2[b]) @ G[b].T + X[b])
        return out, G, X
    def held(s, id, k, G, X, level=True):
        """The Kit's points (cm) in the hand. level: what the app does with up / hand2 (figure.js, see the report)."""
        g = seat(THINGS[id][1], k, THINGS[id][2], THINGS[id][5]); return place(np.array(k.v) * CM, g, G, X, THINGS[id][3] if level else 0)
def unquat(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def place(V, g, G, X, up=0):
    R = G[g["bone"]] @ unquat(g["turn"]); o = X[g["bone"]] + G[g["bone"]] @ np.array(g["at"]); h = np.array(g["hand"]); p = o + R @ h
    if up: y = R[:, 1]; ax = np.cross(y, (0, 1, 0)); l = np.linalg.norm(ax); R = (rig.axis(ax, math.atan2(l, y[1]) * up) if l > 1e-6 else np.eye(3)) @ R
    if "palm" in g: h2 = np.array(g["hand2"]); a, b = X["handR"] + G["handR"] @ np.array(g["palm"]), X["handL"] + G["handL"] @ np.array(g["palm2"]); p = (a + b) / 2; h = (h + h2) / 2
    return p + (V - h) @ R.T
def worn(a):
    """Every thing in the hands of five people, from the front and from behind."""
    opt, ids = _args(a); Q = People(); clip, t = opt.get("clip", "idle"), float(opt.get("t", 0)); out, lab = Kit(), []; views = [float(x) for x in opt.get("turn", "-35,150").split(",")]; who = opt.get("who", "kid,woman,heavy,man,old").split(","); x = 0; n = len(who) * len(views)
    for r, id in enumerate(ids):
        k = make(id, int(opt.get("l", 1)))
        for c, w in enumerate(who):
            P, G, X = Q.moment(w, clip, t, THINGS[id][1]); H = Q.held(id, k, G, X)
            for d, v in enumerate(views):
                R = rot(0, v); at = V3((c * len(views) + d) * 2.9, -r * 7.1, 0); b = Kit(); b.v = [p for p in P]; b.w = [W(root=1)] * len(P); b.f = list(Q.body.f); b.u = [None] * len(b.f); b.a = [("#E0A888" if z not in ("top:shirt", "bottom:jeans", "shoes:sneakers") else DRESS[w][0] if z == "top:shirt" else DRESS[w][1] if z == "bottom:jeans" else "#8A6A50", 1, "") for z in Q.zone]; out.put(b, at, R); h = Kit(); h.v = list(H); h.w = list(k.w); h.f, h.a, h.u = list(k.f), list(k.a), list(k.u); out.put(h, at, R)
        lab.append((id, -1.0, -r * 7.1 + 6.2, 0, .34))
    _render(out, os.path.join(OUT, opt.get("out", "props-worn") + ".jpg"), ((n - 1) * 1.45, 3.05 - (len(ids) - 1) * 3.55, 0), max(n * 2.9, len(ids) * 7.1), (n * 150, len(ids) * round(150 * 7.1 / 2.9)), up=6, labels=lab, spp=20)
def check(a):
    """Goes through things x people x moments of idle and walk: how deep is a thing in the body (hands and lower arms left out), does it touch the ground?"""
    opt, ids = _args(a); Q = People(); tr = {}; bad = 0; F = [tuple(f) for f, z in zip(Q.body.f, Q.zone) if z not in ("hand", "forearmB", "forearmA")]; sleeve = {i for f, z in zip(Q.body.f, Q.zone) if z == "top:shirt" for i in f}; W_ = np.array(Q.body.w); fore = W_[:, [BI[b + s] for b in ("fore", "hand") for s in "LR"]].sum(axis=1) > .5; F = [f for f in F if not all(fore[i] for i in f)]; moments = [("idle", .1), ("idle", .6)] + [("walk", x / 6) for x in range(6)]
    for id in ids:
        k = make(id, 2); deep = {w: (0, "") for w in WHO}; low = (9, ""); h = THINGS[id][1]
        for w in WHO:
            for c, t in moments:
                key = (w, c, t, h)
                if key not in tr: P, G, X = Q.moment(w, c, t, h); tr[key] = (BVHTree.FromPolygons([Vector(p) for p in P], F), G, X)
                T, G, X = tr[key]; H = Q.held(id, k, G, X); low = min(low, (float(H[:, 1].min()), f"{w} {c} {t:.2f}"))
                for p in H:
                    if any(T.ray_cast(Vector(p), Vector(v), 1.6)[0] is None for v in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1))): continue
                    d = T.find_nearest(Vector(p), 2)[3]
                    if d > deep[w][0]: deep[w] = (d, f"{c} {t:.2f} y {p[1]:.1f} x {p[0]:.1f} z {p[2]:.1f}")
        flag = max(d for d, _ in deep.values()) > .03 or low[0] < .05; bad += flag; print(("FAULT " if flag else "ok    ") + f"{id:16s} " + ", ".join(f"{w} {d:.2f} ({x})" for w, (d, x) in deep.items() if d > .02) + f"  lowest {low[0]:.2f} ({low[1]})", flush=True)
    print("faults:", bad, "of", len(ids))
def poses(a):
    """The clips "hold_…" of HOLDS, written with the lead's own build script."""
    import types, clips
    M = types.ModuleType("clips_props"); M.CLIPS = {"hold_" + n: dict(fn=(lambda t, n=n: pose(n, t)), dur=2.0, loop=True, fps=6, meta=dict(hold=1)) for n in HOLDS}; OWNER.update({"clip:" + n: "clips_props" for n in M.CLIPS}); sys.modules["clips_props"] = M; sys.argv = [sys.argv[0], "--", "clips_props"]; import build
if __name__ == "__main__":
    import props_all; a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    for x in a[0].split("+"): getattr(props_all, {"look": "look", "worn": "worn", "poses": "poses", "check": "check"}[x])(a[1:])
