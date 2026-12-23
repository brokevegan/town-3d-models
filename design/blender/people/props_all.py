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
    "kraft": ("#C49A66", "plain", .88), "kraft2": ("#A67E4E", "plain", .9), "card": ("#C89B66", "plain", .9), "tape": ("#E3C998", "plain", .35), "paper": ("#FBF6EA", "plain", .85), "paper2": ("#EADFC8", "plain", .9), "ink": ("#3A4766", "plain", .8), "linen": ("#F1E9D8", "canvas", .9), "jute": ("#BE9A62", "canvas", .95), "string": ("#D9BE8C", "plain", .9),
    "steel": ("#B4BCC6", "plain", .32, 1), "iron": ("#5B626C", "plain", .5, 1), "zinc": ("#A9B4BC", "plain", .42, 1), "brass": ("#D9A441", "plain", .28, 1), "chrome": ("#DADFE6", "plain", .12, 1),
    "red": ("#CF3B34", "plain", .42), "blue": ("#3567B8", "plain", .42), "green": ("#3E8E52", "plain", .45), "yellow": ("#F2BE33", "plain", .45), "white": ("#FAF7F0", "plain", .5), "black": ("#2B2A30", "plain", .5), "rubber": ("#3A3A40", "plain", .85), "leather": ("#8E5630", "leather", .5), "leather2": ("#5F3A24", "leather", .55),
    "china": ("#F8F6EF", "plain", .16), "china2": ("#3F6CB0", "plain", .18), "glass": ("#D8ECF0", "plain", .05), "clay": ("#B9603C", "plain", .6), "mint": ("#8CC9B0", "plain", .4),
    "crust": ("#C5843C", "suede", .75), "crust2": ("#E2B06A", "suede", .8), "crust3": ("#8B5228", "suede", .7), "crumb": ("#F4E2BA", "suede", .9), "flour": ("#F7F0E0", "suede", .95), "bretz": ("#96501F", "plain", .32),
    "tomato": ("#D93A26", "plain", .26), "leaf": ("#4F8F3C", "plain", .6), "leaf2": ("#86B94E", "plain", .6), "leaf3": ("#2F6A35", "plain", .6), "carrot": ("#EE7B22", "plain", .5), "potato": ("#C9A063", "suede", .85),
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
    def rope(s, P, r, slot="wicker2", tone=1.0, n=20, turns=6): return s.rod(P, r, s.n(4, 3, 3), slot, tone, n=s.n(n, max(4, n // 3), max(3, n // 5)), twist=turns if s.q == 1 else 0, caps=(False, False))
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
arch = lambda w, h, y=0, n=9, axis=2, e=1.0: [(V3(0, y + h * sin(pi * i / (n - 1)) ** e, -w * cos(pi * i / (n - 1))) if axis == 2 else V3(-w * cos(pi * i / (n - 1)), y + h * sin(pi * i / (n - 1)) ** e, 0)) for i in range(n)]
circle = lambda r, y=0, n=16, sq=(1, 1): [V3(r * sq[0] * cos(tau * i / n), y, r * sq[1] * sin(tau * i / n)) for i in range(n + 1)]
