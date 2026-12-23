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
    "steel": ("#CBD2DA", "plain", .30, .45), "iron": ("#59616D", "plain", .46, .30), "zinc": ("#B7C1C9", "plain", .40, .40), "brass": ("#DDAA48", "plain", .28, .75), "chrome": ("#DADFE6", "plain", .12, 1),
    "red": ("#CF3B34", "plain", .42), "blue": ("#3567B8", "plain", .42), "green": ("#3E8E52", "plain", .45), "yellow": ("#F2BE33", "plain", .45), "white": ("#FAF7F0", "plain", .5), "black": ("#2B2A30", "plain", .5), "rubber": ("#3A3A40", "plain", .85), "leather": ("#8E5630", "leather", .5), "leather2": ("#5F3A24", "leather", .55),
    "china": ("#F8F6EF", "plain", .16), "china2": ("#3F6CB0", "plain", .18), "glass": ("#D8ECF0", "plain", .05), "clay": ("#B9603C", "plain", .6), "mint": ("#8CC9B0", "plain", .4),
    "crust": ("#C5843C", "suede", .75), "crust2": ("#E2B06A", "suede", .8), "crust3": ("#8B5228", "suede", .7), "crumb": ("#F4E2BA", "suede", .9), "flour": ("#F7F0E0", "suede", .95), "bretz": ("#96501F", "plain", .32),
    "tomato": ("#D93A26", "plain", .26), "leaf": ("#4F8F3C", "plain", .6), "leaf2": ("#86B94E", "plain", .6), "leaf3": ("#2F6A35", "plain", .6), "carrot": ("#EE7B22", "plain", .5), "potato": ("#A97A40", "suede", .85),
    "apple": ("#C9302B", "plain", .22), "apple2": ("#E3B23A", "plain", .25), "plum": ("#5B3476", "plain", .42), "cherry": ("#A3182C", "plain", .12), "berry": ("#3C4C92", "plain", .5), "berry2": ("#5566A8", "plain", .55), "berry3": ("#232B55", "plain", .6), "straw1": ("#DB2B37", "plain", .28), "seed": ("#F3D98C", "plain", .6), "corn": ("#F6C935", "plain", .38), "husk": ("#A3C35E", "plain", .65), "salad": ("#B4DA70", "plain", .5), "cabbage": ("#C3DDA0", "plain", .5), "cabbage2": ("#8DBB74", "plain", .55), "pumpkin": ("#E67A20", "plain", .4), "pumpkin2": ("#C95F15", "plain", .5), "cap": ("#8C5530", "plain", .5), "gill": ("#E9D7B2", "plain", .8), "egg": ("#E3B78E", "plain", .5), "egg2": ("#F6ECDD", "plain", .5), "wheat": ("#E2B450", "plain", .75), "wheat2": ("#C8923A", "plain", .8), "oat": ("#E9D9A6", "plain", .8), "petal": ("#F5B921", "plain", .55), "petal2": ("#E28F16", "plain", .55), "hay": ("#DCC27A", "plain", .9), "wool": ("#FBF5E8", "fleece", .97),
    "icing": ("#FFFBF2", "plain", .45), "sponge": ("#EBC67E", "suede", .9), "choc": ("#5A3220", "plain", .4), "sponge2": ("#7A4528", "suede", .9), "sponge3": ("#C07A3A", "suede", .9), "cream": ("#FFF6E2", "plain", .4), "cheese": ("#F6DC92", "plain", .5), "baked": ("#D9963F", "suede", .65), "baked2": ("#B9712B", "suede", .65), "jam": ("#A81E30", "plain", .12), "pink": ("#F29BB0", "plain", .4), "vanilla": ("#FBE7A8", "plain", .4), "applef": ("#F3DE98", "plain", .4), "crumbO": ("#EFB05A", "suede", .9), "rye": ("#6E4326", "suede", .85), "ryecrumb": ("#A87B4E", "suede", .9), "seedG": ("#7E9A4C", "plain", .6), "seedB": ("#4A4148", "plain", .6), "napkin": ("#D9534A", "cotton", .85), "napkin2": ("#FBF5EA", "cotton", .85),
    "soupR": ("#D8432A", "plain", .2), "soupO": ("#EF9028", "plain", .22), "soupV": ("#E3A83C", "plain", .18), "soupM": ("#CBAE86", "plain", .25), "gravy": ("#6B3A1E", "plain", .15), "juiceA": ("#E2A335", "plain", .1), "juiceS": ("#F2D272", "plain", .1), "lemonade": ("#F5E67E", "plain", .1), "shake": ("#F4A6BC", "plain", .25), "icecoffee": ("#A8744A", "plain", .15), "cocoa": ("#7B4A2D", "plain", .3), "water": ("#A9D8EE", "plain", .06), "lemon": ("#F8DA45", "plain", .4), "lime": ("#A8CF5A", "plain", .4), "cucumber": ("#D3E7A6", "plain", .45), "redcab": ("#8E4A8A", "plain", .5), "patty": ("#7A5230", "suede", .85), "cheddar": ("#F4B63C", "plain", .4), "cheese2": ("#F3CF62", "plain", .45), "olive": ("#5B6632", "plain", .3), "feta": ("#FFFDF6", "plain", .7),
    "sausage": ("#C2703F", "plain", .4), "schnitzel": ("#D08A35", "suede", .7), "yolk": ("#F6B62E", "plain", .35), "radish": ("#D64566", "plain", .35), "pea": ("#7DB54A", "plain", .45), "honey": ("#D98A1E", "plain", .12), "card2": ("#B9B2A6", "plain", .95), "log": ("#8A6242", "suede", .95), "wrap": ("#F0E3C6", "plain", .9),
    "canvasB": ("#5E86B4", "canvas", .85), "skyc": ("#A8D6F0", "plain", .6), "hill": ("#7DB866", "plain", .7), "hill2": ("#4F9455", "plain", .7), "gold": ("#E0AE45", "plain", .35, .6), "canR": ("#2F8F6B", "plain", .38), "cork": ("#C99B68", "suede", .9), "paint": ("#3E7FCF", "plain", .15), "dough": ("#F3E2BC", "plain", .7), "tan": ("#B5713A", "leather", .5), "brownG": ("#8A4A1C", "plain", .1), "lampS": ("#FFE9B0", "canvas", .8), "clayB": ("#2F62A8", "plain", .15), "screen": ("#22304A", "plain", .1),
    "glaze": ("#C97B2C", "plain", .34), "meat": ("#A96A42", "suede", .8), "rollc": ("#DFA24F", "suede", .6), "eggY": ("#FBD54B", "plain", .42), "eggY2": ("#FFEA94", "plain", .45), "leafc": ("#B2C97F", "plain", .38), "leafc2": ("#DCE6B4", "plain", .42), "leafc3": ("#B99A4E", "plain", .4), "flake": ("#EBD7A4", "plain", .85), "flake2": ("#D9BC7C", "plain", .85),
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
        R = np.eye(3) if R is None else R; at = np.array(at, float); c = np.mean(np.array(pts), axis=0); V = lambda y, k: [s.vert(at + R @ V3(c[0] + (x - c[0]) * k, y, c[1] + (z - c[1]) * k), "root") for x, z in pts]; rr = [V(0, 1), V(h - bev, 1)] + ([V(h, 1 - bev / max(np.ptp(np.array(pts)[:, 0]), 1e-6) * 2)] if bev else []); n = len(pts); wide = bev and np.ptp(np.array(pts)[:, 0]) > 20; rr += [V(h, .95)] if wide else []      # (a wide board gets a second ring, so that its top is shaded flat)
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
def sprinkle(k, n, area, seed, slots, size=.6, kind="leaf", tone=(.9, 1.1), under=()):
    """Seeds, sugar, herbs: n small bits dropped from above onto whatever stands there. area: (x from, to), (z from, to). kind: leaf, bit, cube, chive."""
    R = random.Random(seed); T = k.bvh(); K = Kit(k.q)
    for i in range(n):
        x, z = R.uniform(*area[0]), R.uniform(*area[1]); p, nn, _, _ = T.ray_cast(Vector((x, 60, z)), Vector((0, -1, 0)))
        if p is None: continue
        nn = np.array(nn); nn = nn if nn[1] > 0 else -nn
        if nn[1] < .25: continue
        b = Kit(k.q); sl, tn = slots[i % len(slots)], R.uniform(*tone)
        if kind == "leaf": b.leaf([V3(-size, .06, 0), V3(0, .30 * size + .06, 0), V3(size, .06, 0)], size, sl, tn, n=2, fold=-.4)
        elif kind == "bit": b.ball(size, 4, 2, sl, tn)
        elif kind == "cube": b.slab((0, size * .4, 0), (size * 1.6, size * 1.2, size * 1.3), sl, 0, tn)
        else: b.line([V3(-size, .14, 0), V3(0, .24, .2 * size), V3(size, .14, 0)], .34, sl, tn, up=V3(0, 1, 0))
        K.put(b, np.array(p), dirs(nn + V3(1e-4, 0, 0)) @ rot(0, R.uniform(0, 360)))
    return k.put(K)
arch = lambda w, h, y=0, n=9, axis=2, e=1.0: [(V3(0, y + h * sin(pi * i / (n - 1)) ** e, -w * cos(pi * i / (n - 1))) if axis == 2 else V3(-w * cos(pi * i / (n - 1)), y + h * sin(pi * i / (n - 1)) ** e, 0)) for i in range(n)]
circle = lambda r, y=0, n=16, sq=(1, 1): [V3(r * sq[0] * cos(tau * i / n), y, r * sq[1] * sin(tau * i / n)) for i in range(n + 1)]

# ---------- how things are held ----------
def hand(f, th): f = unit(V3(*f)); th = unit(V3(*th) - f * np.dot(V3(*th), f)); return dict(fing=f, back=np.cross(th, f))      # f: from the wrist to the knuckles, th: out of the fist at the thumb
GRIP = { # how the fingers close: (fingers, tips, thumb), index finger, where the held thing lies in the hand (along the fingers, to the thumb, out of the palm)
    "fist": ((.42, .85, .8), (.25, .95), (.31, 0, .120)), "neck": ((.2, .6, 1.2), (.2, .6), (.30, 0, .165)), "glass": ((.2, .4, 1.7), (.2, .4), (.28, 0, .235)), "flat": ((-.15, -.08, -.7), (-.12, -.06), (.30, 0, .145)), "sheet": ((.10, .30, .9), (.08, .34), (.42, .03, .125)), "pen": ((.7, .6, .5), (.45, .75), (.36, .10, .13))}
def reach(off, f, th, grip, pole=(.30, -.8, -.7), clav=(0, 0)): g = GRIP[grip]; return dict(at=SH + V3(*off), pole=pole, clav=clav, curl=g[0], index=g[1], **hand(f, th))
def loose(t, k=1): at, pole = rig.fk_arm(.02 * k, .15, .34, .32); return dict(at=at, pole=pole, wrist=(.10, 0, 0), curl=(.34, .40, .25))
SHAFT = unit(V3(.05, .74, -.66)); s_ = lambda t, a=.012, ph=0.0: a * sin(tau * (t + ph))
def _over(t): # a long shaft over the shoulder: the hand in front, thumb along the shaft
    return reach((.03, -.46 + s_(t), .56), np.cross((1, 0, .12), SHAFT), SHAFT, "fist", (.5, -1, -.2))
_side = lambda t: reach((.74 + s_(t), -1.54, .10 + s_(t, .02, .2)), (.10, -1, .04), (0, .04, 1), "fist", (.3, 0, -1)); _front = lambda t: reach((-.25, -.90 + s_(t), .80), (-.10, .02, 1), (1, 0, .1), "flat", (.45, -.7, -.7)); _near = lambda t: reach((-.36, -1.00 + s_(t), .72), (-.10, .02, 1), (1, .25, .1), "flat", (.45, -.7, -.7)); _one = lambda t: reach((.32, -.72 + s_(t), .70), (.04, .10, 1), (0, 1, 0), "fist")
# (what one hand carries is held beside the body, not in front of it: the player sees people from behind most of the time)
HOLDS = { # name -> arms, pose of (right, left) arm for a moment t (both written for the left side, the right one is mirrored), the grip, how the thing is turned
    "side": ("R", lambda t: (_side(t), None), "fist", None),
    "front": ("LR", lambda t: (_front(t), _front(t)), "flat", None),
    "one": ("R", lambda t: (_one(t), None), "fist", None),
    "glass": ("R", lambda t: (reach((.38, -.80 + s_(t), .66), (.10, .05, 1), (0, 1, 0), "glass"), None), "glass", None),
    "narrow": ("LR", lambda t: (_near(t), _near(t)), "flat", None),
    "neck": ("R", lambda t: (reach((.36, -.90 + s_(t), .70), (.05, .05, 1), (0, 1, 0), "neck"), None), "neck", None),
    "flat": ("R", lambda t: (reach((.36, -.82 + s_(t), .52), (.20, .02, 1), (1, 0, -.2), "flat", (.45, -.8, -.6)), None), "flat", None),
    "sheet": ("R", lambda t: (reach((.14, -.62 + s_(t), .72), (-.22, .66, .62), (.80, .45, .1), "sheet"), None), "sheet", "palm"),
    "shoulder": ("R", lambda t: (_over(t), None), "fist", "thumb"),
    "paint": ("LR", lambda t: (reach((.26, -.56 + s_(t, .03), .76), (-.02, .10, 1), (0, 1, 0), "fist"), _side(t)), {"R": "fist", "L": "fist"}, None),      # brush in the right hand, bucket in the left
    "stir": ("LR", lambda t: (reach((-.36 + s_(t, .03), -.44, .86 + s_(t, .03, .25)), (-.55, -.10, .85), (0, 1, 0), "fist", (.7, -.5, -.6)), reach((-.24, -1.16, .80), (-.70, .02, .72), (.72, 0, .70), "flat", (.6, -.7, -.5))), {"R": "fist", "L": "flat"}, None),
    "note": ("LR", lambda t: (reach((-.34 + s_(t, .025), -.70 + s_(t, .01, .3), .86), (-.55, -.35, .75), (.35, .75, .55), "pen", (.7, -.6, -.4)), reach((-.12, -.92, .74), (-.55, .10, .82), (.80, .25, .50), "flat", (.6, -.7, -.5))), {"R": "pen", "L": "flat"}, None),
    "write": ("R", lambda t: (HOLDS["note"][1](t)[0], None), "pen", None),      # the pencil alone
    "umbrella": ("R", lambda t: (reach((.24, -.68 + s_(t), .50), (-.12, .10, 1), (0, 1, 0), "fist"), None), "fist", None),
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
    k.hand = V3(0, 0, 0) if k.hand is None else k.hand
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
    k.rope(circle(r * .985, h + .2, 32), 1.25, "wicker2", n=29); P = arch(r * .95, high, h - 1.5, 11, e=.8); k.rope(P, .75, "wicker2", n=17)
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
def hoe(q): # a draw hoe: the blade stands across the end of the handle, on a swan neck
    k = shaft(Kit(q), 132); k.rod([(0, 122, 0), (0, 131, 0), (0, 136, 0)], lambda t: 2.1 - .8 * t, k.n(9, 5, 3), "iron", caps=(True, True)); k.rod([(0, 134, 0), (0, 141, -.4), (0, 145.8, -4.0), (0, 146.2, -9.0), (0, 144.6, -14.0)], lambda t: 1.3 - .35 * t, k.n(7, 4, 3), "iron", n=k.n(11, 4, 3), caps=(False, True))
    blade = lambda d: (lambda u, v: V3((2 * u - 1) * (9.6 - 3.2 * (1 - v) ** 2 - 1.3 * (v < .01)), 145.4 - 8.0 * v - 2.0 * v * v - d * (1 - .7 * v) + .9 * (2 * u - 1) ** 2 * (1 - .4 * v), -8.0 - 16.0 * v - d * .4))
    nu, nv = k.n(6, 2, 2), k.n(5, 2, 1); sl = lambda u, v: "steel" if v > .78 else "iron"; a = k.grid(blade(0), nu, nv, sl); b = k.grid(blade(.6), nu, nv, sl)
    for r0, r1 in ([(a[0], b[0]), (a[-1], b[-1])] + [([r[i] for r in a], [r[i] for r in b]) for i in (0, -1)]): [k.face((r0[i], r0[i + 1], r1[i + 1], r1[i]), "steel" if r0 is a[-1] else "iron") for i in range(len(r0) - 1)]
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
    if q < 3: [k.line([flap(e, v) + V3(0, 0, .12) for v in (0, .2, .4, .6, .8, .97)[::k.n(1, 2)]], k.n(.42, .8), "paper2", .70) for e in (0, 1)]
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
    """A small open sack, gathered in folds, two woven stripes, its edge rolled down. Contents at about y = h - 2."""
    n = k.n(24, 9, 6); f = noise(5, .045, 1.4); fold = lambda a, y: (.030 * cos(a * 9 + 1.3 * sin(y * .22)) + .022 * cos(a * 5 + 2)) * min(1, y / 7) if k.q == 1 else 0; wob = lambda a, rr, y: f(V3(cos(a), y / 14, sin(a))) * (1 + fold(a, y) * (1 if y < h * .8 else .45)); o = (1.12, .92)
    k.lathe([(r * .74, 0), (r * .95, 1.4), (r * 1.06, h * .20), (r * 1.08, h * .30), (r * 1.075, h * .36, "canvasB"), (r * 1.06, h * .42, col), (r * 1.05, h * .47, "canvasB"), (r * .97, h * .66, col), (r * .90, h * .79), (r * 1.05, h * .79), (r * 1.12, h * .87), (r * 1.07, h * .96), (r * .95, h * .99), (r * .86, h * .84, col, .7), (0, h * .7, col, .6)] if k.q == 1 else [(r * .78, 0), (r * 1.07, h * .28), (r * 1.06, h * .42, "canvasB"), (r * .93, h * .79, col), (r * 1.10, h * .87), (r * .95, h * .99), (0, h * .7, col, .6)], n, col, sq=o, wob=wob).tex("cyl", 1); k.hand, k.hand2 = V3(-7.2, 0, -3), V3(7.2, 0, -3); return k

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
def carrot(q, i=0, l=14, tops=4):
    k = Kit(q); r = 2.2; k.lathe([(0, -l), (.5, -l * .92), (1.15, -l * .62), (1.55, -l * .4), (2.0, -l * .12), (1.9, -.4), (.9, 0), (0, -.2)] if q == 1 else [(0, -l), (1.4, -l * .5), (2.1, -l * .08), (0, 0)], k.n(7, 5, 4), "carrot", wob=lambda a, rr, y: 1 + .05 * sin(y * 2.3 + a))
    for j in range(k.n(tops, 3, 2)): a = j * 2.4 + i; d = V3(cos(a), 0, sin(a)); k.leaf([(0, -.3, 0), d * 1.6 + V3(0, 4.5, 0), d * 4.6 + V3(0, 8.5 - j * .5, 0)], 2.7, "leaf" if j % 2 else "leaf2", n=k.n(3, 2, 1), fold=.35)
    return k
@thing("karotte", "side", up=1)
def karotte(q): # carrots lying across the basket, greens to the outside, tips to the person
    k = basket(Kit(q), 13, 12, 23); A = [(-6.6, 14.4, 5.4, 6), (-2.3, 15.0, 6.0, 2), (2.2, 14.8, 5.2, -3), (6.6, 14.3, 5.8, -7)]; B = [(-4.4, 18.0, 5.0, 4), (0, 18.7, 5.6, -2), (4.5, 18.0, 4.8, -5)]
    for j, (z, y, x, a) in enumerate((A + B) if q < 3 else A[::2] + B[::2]): k.put(carrot(q, j, 18.5, 4 if j < 4 else 3), (-x - 1.1, y, z), rot(0, a, 86 - 5 * (j % 3)), 1.03)
    return k
def lettuce(q, i=0, r=8.4, lay=3):
    k = Kit(q)
    for n, el, l, sl, tn in ((k.n(5, 4, 4), 32, .98, "leaf2", .95), (k.n(4, 3, 3), 50, .86, "salad", 1.0), (k.n(2, 0, 0), 68, .64, "salad", 1.12))[:lay]:
        for j in range(n):
            a = tau * (j + el * .013) / n + i; e = math.radians(el); d = V3(cos(a), 0, sin(a)); s = V3(-sin(a), 0, cos(a)); up = V3(0, 1, 0)
            def P(u, v): b = e + (1 - v) * .5 - .75 * max(0, v - .62); x = (u - .5) * r * 1.35 * l * sin(pi * min(1, .20 + v * .62)); return d * (v * r * l * cos(e * .8)) + up * (r * l * sin(b) * v + 1.1 * (2 * u - 1) ** 2 * (1.6 if v < .9 else 1)) + s * x + (d + up) * (.45 * sin(u * 14 + v * 5 + j) * v * v if q == 1 else 0)
            k.grid(P, k.n(4, 2, 1), k.n(3, 2, 1), sl, tn)
    if q > 1: k.ball((r * .5, r * .62, r * .5), 5, 3, "salad", 1.1, at=(0, r * .35, 0))
    return k
@thing("salat", "front", up=1)
def salat(q):
    k = crate(Kit(q), 37, 26, 15)
    for i, (x, z) in enumerate(((-9.6, -4.6), (3.0, -5.6), (-3.0, 4.6), (10.2, 3.4))): k.put(lettuce(q, i), (x, 12.0, z), rot(5 * (i - 1.5), i * 40, 0), .98)
    return k
def cabbage(q, i=0, r=8.2):
    k = Kit(q); k.ball((r, r * .92, r), k.n(10, 6, 5), k.n(6, 4, 3), "cabbage", wob=noise(i, .03))
    for j in range(k.n(5, 3, 0)):
        a = tau * j / k.n(5, 3) + i; o = r * 1.045
        def P(u, v): x = (u - .5) * 1.75 * (.45 + .65 * sin(pi * min(1, .15 + v * .8))); y = -1.25 + v * 1.75; fl = 1 + .16 * max(0, v - .72) * 4 * .5 + .05 * abs(2 * u - 1) ** 3 + (.025 * sin(u * 17 + j) * v if q == 1 else 0); return V3(cos(a + x) * cos(y), sin(y) * .94, sin(a + x) * cos(y)) * o * fl
        k.grid(P, k.n(4, 2), k.n(4, 2), "cabbage2", lambda u, v: 1.18 if abs(u - .5) < .01 else 1.0)
        if q == 1: k.line([P(.5, .42 + .13 * n) * 1.012 for n in range(5)], .5, "cabbage", 1.1, up=V3(cos(a), 0, sin(a)))
    return k
@thing("kohl", "front", up=1)
def kohl(q):
    k = crate(Kit(q), 37, 26, 14)
    for i, (x, z) in enumerate(((-9.4, -1.5), (9.2, -3.0), (.6, 4.6))): k.put(cabbage(q, i), (x, 13.0, z), rot(10 - 12 * i, i * 50, 8 * (1 - i)), .94)
    return k
def corncob(q, i=0, l=17, husk=True, slot="corn", fine=False):
    k = Kit(q); nu, nv = (12, 13) if q == 1 and fine else (k.n(9, 6, 4), k.n(8, 4, 3)); b = .055 if q == 1 else 0
    k.grid(lambda u, v: V3(cos(tau * u) * (r := 2.35 * min(1, .55 + v * 2.2) * (1 - .62 * max(0, v - .55) ** 1.5 * 2) * (1 + (b if (round(u * nu) + round(v * nv)) % 2 else -b))), v * l, sin(tau * u) * r), nu, nv, slot, lambda u, v: 1.06 if (int(u * nu) + int(v * nv)) % 2 else .94, wrap=True, poles=(False, True))
    if husk:
        m = k.n(4, 3, 2) if husk is True else husk
        for j in range(m): a = tau * j / m + i; d = V3(cos(a), 0, sin(a)); k.leaf([d * .8 + V3(0, -2.2, 0), d * 3.0 + V3(0, 3.5, 0), d * 3.5 + V3(0, 8, 0), d * (6 + j % 2) + V3(0, 11.5, 0)], 4.4, "husk" if j % 2 else "leaf2", n=k.n(4, 2, 1), fold=-.3)
        k.rod([(0, -4.5, 0), (0, 0, 0)], 1.0, k.n(5, 3, 3), "husk", caps=(True, False))
    return k
@thing("mais", "front", up=1)
def mais(q):
    k = crate(Kit(q), 37, 26, 13)
    for i in range(k.n(5, 5, 4)): x = -13.0 + 26 * i / k.n(4, 4, 3); k.put(corncob(q, i), (x, 12.6 + (i % 2) * 1.8, -8.0 if i % 2 else 8.0), rot(82 if i % 2 else -82, 6 * (i % 3 - 1), 0), 1.06)
    return k
def pumpkin(q, r=15, seed=0, stem=True):
    k = Kit(q); ribs = 9 if q < 2 else 7; nu = ribs * (4 if r > 10 else 3) if q == 1 else ribs if q == 3 else ribs * 3; f = noise(seed, .025)
    k.grid(lambda u, v: (d := V3(sin(pi * v) * cos(tau * u), -cos(pi * v), sin(pi * v) * sin(tau * u))) * V3(r, r * .78, r) * f(d) * (1 - ({1: .15, 2: .16}.get(q, 0) * abs(cos(ribs * pi * u)) ** 6 * sin(pi * v))) * (1 - .30 * abs(d[1]) ** 9), nu, k.n(12 if r > 10 else 9, 5, 4), "pumpkin", wrap=True, poles=(True, True)); k.v = [p + V3(0, r * .74, 0) for p in k.v]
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
    k = basket(Kit(q), 13, 10.5, 22); 
    for i, (p, r) in enumerate(dome(k.n(7, 7, 5), 8.4, 11.6, 4.4, 6)): k.put(mushroom(q, i), p, rot(0, 57 * i) @ rot((18, 112, 30, 96, 12, 120, 70)[i]), r.uniform(1.12, 1.32))
    for j in range(k.n(4, 2, 0)): small_leaf(k, V3(9.5 * cos(j * 1.6), 10.8, 9.5 * sin(j * 1.6)), j * 1.6, 7.5, 3.0, "leaf3" if j % 2 else "leaf", 1.6)
    return k
def berry(q, i=0):
    k = Kit(q); k.ball(1.5, k.n(8, 5, 4), k.n(5, 3, 2), "berry2" if i % 4 == 1 else "berry", wob=lambda d: 1 - .16 * max(0, d[1]) ** 10)
    if q == 1 and i % 3 != 1: k.lathe([(.66, 1.27), (.40, 1.12), (0, 1.12)], 5, "berry3")
    return k
@thing("beere", "side", up=1)
def beere(q):
    k = pail(Kit(q), 10, 14, high=17); k.lathe([(8.9, 11.0), (6, 13.0), (0, 14.0)], k.n(10, 7, 5), "berry3")
    k = many(k, berry, dome(k.n(17, 12, 7), 7.9, 12.3, 2.9, 3, .06), 40, (1.22, 1.38) if q == 1 else (1.1, 1.3))
    for j in range(3): small_leaf(k, V3(4.5 * cos(j * 2.2 + 1), 14.4, 4.5 * sin(j * 2.2 + 1)), j * 2.2 + 1, 6, 3, "leaf" if j else "leaf2")
    return k
def strawberry(q, i=0, r=2.7):
    k = Kit(q); k.grid(lambda u, v: V3(cos(tau * u) * (w := r * (sin(pi * min(1, v * .93)) ** .7 * (.42 + .62 * v) if v > 0 else 0)), r * 1.25 * (2 * v - 1), sin(tau * u) * w), k.n(7, 5, 4), k.n(5, 3, 3), "straw1", wrap=True, poles=(True, True))
    if q == 1:
        for j in range(5): v = .34 + .15 * (j % 3); a = j * 2.4; w = r * (sin(pi * v * .93) ** .7 * (.42 + .62 * v)) * 1.03; d = V3(cos(a), 0, sin(a)); c = d * w + V3(0, r * 1.25 * (2 * v - 1), 0); s = V3(-d[2], 0, d[0]) * .16; i_ = [k.vert(c + x, "root") for x in (V3(0, .34, 0), s, V3(0, -.3, 0), -s)]; k.face(i_, "seed")
    for j in range(k.n(5, 3, 0)): a = tau * j / k.n(5, 3) + .3; d = V3(cos(a), 0, sin(a)); k.leaf([(0, r * 1.12, 0), d * r * .7 + V3(0, r * 1.36, 0), d * r * 1.15 + V3(0, r * .95, 0)], r * .62, "leaf", n=k.n(2, 1), fold=.4)
    return k
@thing("erdbeere", "side", up=1)
def erdbeere(q): k = chip(Kit(q)); return many(k, strawberry, dome(k.n(10, 9, 6), 9.4, 9.2, 4.2, 8), 62, (1.32, 1.5) if q == 1 else (1.1, 1.3))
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
    k.lathe([(5.2, -16), (3.0, -5), (2.1, 0), (2.9, 6), (3.7, 11.5), (0, 13)] if q == 1 else [(5, -15), (2.2, 0), (3.9, 12), (0, 13)], k.n(11, 6, 4), slot + "2" if slot + "2" in PAL else "hay", wob=lambda a, r, y: 1 + (.10 * math.cos(a * 5.5) if q == 1 else 0)); k.a = [(a[0], a[1] * (1.10, .84, .98, .90)[(j % k.n(11, 6, 4)) % 4], "") for j, a in enumerate(k.a)]
    for i in range(m):
        rho = math.sqrt((i + .5) / m); a = i * 2.39996; d = V3(cos(a), 0, sin(a)); o = d * rho; p1 = o * spread + V3(0, 18 + 4.0 * (1 - rho), 0); lean_ = o * lean * 1.5; tip = p1 + lean_ * 7 + V3(0, 1.5, 0); R_ = dirs(unit(V3(0, 1, 0) + lean_)) @ rot(0, R.uniform(0, 360)); k.put(top(q, i), tip, R_, R.uniform(.95, 1.12)); k.rod([o * 3.4 + V3(0, 10, 0), tip + V3(0, .5, 0)], .36 if q == 1 else .55, 3, slot, caps=(False, False))
    if q == 1:
        for i in range(14): a = i * 2.39996 + .9; o = V3(cos(a), 0, sin(a)) * math.sqrt((i + .8) / 14.5); k.rod([o * 3.5 + V3(0, 10, 0), o * (6.6 + R.uniform(-.8, .8)) + V3(0, 20.5 + R.uniform(-2.5, 2), 0)], .40, 3, slot if i % 3 else (slot + '2' if slot + '2' in PAL else 'hay'), caps=(False, False))
        for i in range(7): a = tau * i / 7; d = V3(cos(a), 0, sin(a)); k.rod([d * 4.4 + V3(0, -13, 0), d * (6 + R.uniform(-1, 1)) + V3(0, -20 - R.uniform(0, 2), 0)], .42, 3, slot)
    k.rod(circle(2.55, 0, 12), .85, k.n(5, 3, 3), band, n=k.n(11, 6, 5), flat=1.5, caps=(False, False))
    if q == 1: [k.leaf([V3(0, 0, 2.6), V3(s * 2.6, 1.6, 3.9), V3(s * 4.2, -.4, 3.9), V3(s * 1.0, -.2, 3.2)], 1.3, band, n=4, fold=.1, up=V3(0, 0, 1), tip=.6) for s in (-1, 1)]; [k.leaf([V3(0, 0, 2.8), V3(s * 1.4, -3, 3.8), V3(s * 2.4, -7.5, 4.0)], 1.3, band, n=3, fold=.1, up=V3(0, 0, 1), tip=.8) for s in (-1, 1)]
    k.hand = V3(0, 4.6, 0); return k
@thing("weizen", "neck")
def weizen(q): return sheaf(q, ear, 10, "wheat", "red")
@thing("hafer", "neck")
def hafer(q): return sheaf(q, panicle, 9, "oat", "blue", 2, 6.5, .42)
def sunflower(q, i=0, r=8.0):
    """The head faces +y."""
    k = Kit(q); k.lathe([(3.2, -.6, "leaf"), (3.6, .1, "leaf3"), (3.5, .7, "bark"), (2.4, 1.25, "bark", .85), (1.2, 1.0, "bark", .62), (0, .9, "bark", .55)] if q == 1 else [(3.4, 0, "leaf3"), (3.4, .8, "bark"), (0, 1.3, "bark")], k.n(12, 7, 5), "leaf")
    if q > 1: m = k.n(0, 18, 12); return k.lathe([(3.0, .45, "petal"), (r * .98, 1.0, "petal")], m, "petal", wob=lambda a, rr, y: 1 - .26 * (round(a / tau * m) % 2) * (rr > 4))
    for ring in range(2):
        for j in range(12): a = tau * (j + .5 * ring) / 12; d = V3(cos(a), 0, sin(a)); l = r * (1 - .10 * ring) * (1 + .06 * sin(j * 2.7)); k.leaf([d * 2.8 + V3(0, .3 + .3 * ring, 0), d * l * .72 + V3(0, 1.0 + .7 * ring, 0), d * l + V3(0, .1 + 1.1 * ring, 0)], r * .36, "petal2" if ring == 0 else "petal", n=3, fold=.18)
    return k
@thing("sonnenblume", "neck")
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
def plate(k, r=13, slot="china", band="china2", n=30):
    """Food stands at y = 1."""
    n = k.n(n, 9, 7); k.lathe([(r * .55, 0), (r * .66, .5), (r, 1.9), (r * .995, 2.25), (r * .90, 1.9, band), (r * .66, 1.05, slot), (0, .95)] if k.q == 1 else [(r * .55, 0), (r, 2.1), (r * .66, 1.0), (0, .95)], n, slot); k.hand = V3(-3, 0, -1.5); return k
def bowl(k, r=8.5, h=7, slot="china", band="china2", fill="soupV", n=28, lev=.76):
    """Contents lie at y = h * lev."""
    n = k.n(n, 9, 7); k.lathe([(0, 0), (r * .46, 0), (r * .48, .7), (r * .80, h * .42), (r * .97, h * .86), (r, h, band), (r * .94, h, band), (r * .88, h * lev, slot), (0, h * lev, fill)] if k.q == 1 else [(r * .46, 0), (r * .80, h * .42), (r, h, slot), (r * .9, h * lev, slot), (0, h * lev, fill)], n, slot); k.hand = V3(0, 0, 0); return k
def board(k, w=32, d=19, slot="wood", handle=False):
    """Things stand at y = 1.7."""
    k.shape(rrect(w, d, 3.2, k.n(4, 2, 1)), 1.7, slot, bev=.35 if k.q == 1 else 0)
    if handle: k.shape(rrect(9, 6, 2.6, k.n(3, 1, 1)), 1.6, slot, at=(w / 2 + 3.6, 0, 0))
    k.tex("box", 0, only=(slot,)); k.hand, k.hand2 = V3(-10.4, 0, 4.5 - d / 2), V3(10.4, 0, 4.5 - d / 2); return k
def lie(d, y=0.0): return rot(-90, math.degrees(math.atan2(d[0], d[2])) if not isinstance(d, (int, float)) else d)      # turns a flat piece so that it lies with its face up
def ear_sign(k, at, h, R=None, slot="wheat", n=4, z=0.0):
    """A painted ear of corn, flat, h high from its foot at `at`: stalk, grains in pairs, one at the tip. Faces +z before the turn."""
    o = Kit(k.q); n = k.n(n, 3, 2); g = lambda x, y, a, s_: patch(o, [(x + s_ * (p * cos(a) - r * sin(a)), y + s_ * (p * sin(a) + r * cos(a))) for p, r in ((0, 0), (.24, .30), (.20, .72), (0, 1.0), (-.20, .72), (-.24, .30))], slot, 1.0 if x <= 0 else .93)
    o.line([(0, 0, 0), (0, h * .86, 0)], h * .05, slot, .9)
    for j in range(n): y = h * (.34 + .44 * j / n); [g(sg * h * .035, y, -sg * .62, h * .25) for sg in (-1, 1)]
    g(0, h * .76, 0, h * .25); return k.put(o, at, R)
def cloth(k, R, h, s_, y0, over=1.9, drop=.92, n=13):
    """A square checked cloth (half its side: s_) in a basket: it dips to y0 in the middle, lies over the rim (at radius R, height h) and hangs down outside in folds."""
    m = k.n(n, 8, 5)
    def P(u, v):
        x, z = (2 * u - 1) * s_, (2 * v - 1) * s_; d = math.hypot(x, z); a = math.atan2(z, x); e = max(0, d - R); rr = min(d, R) + min(e, over) + .10 * max(0, e - over) + (.5 * sin(a * 11) * min(1, max(0, e - .8) / 3) if q_(k) else 0)
        return V3(rr * cos(a), y0 + (h - y0) * min(1, d / R) ** 4 - .1 * min(e, over) - drop * max(0, e - over), rr * sin(a))
    k.grid(P, m, m, lambda u, v: "napkin" if (int(u * m) + int(v * m)) % 2 else "napkin2"); return k
def bread(q, O, t, crust, crumb, rim=.87):
    """A slice from its outline O (x, y), standing in the x-y plane, t thick: crust round the edge."""
    k = Kit(q); c = np.mean(np.array(O), axis=0); n = len(O); L = lambda z, g: [k.vert(V3(c[0] + (x - c[0]) * g, c[1] + (y - c[1]) * g, z), "root") for x, y in O]; A = [L(-t / 2, rim), L(-t / 2, 1), L(t / 2, 1), L(t / 2, rim)] if q < 3 else [L(-t / 2, 1), L(t / 2, 1)]
    for a, b in zip(A, A[1:]): [k.face((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]), crust) for i in range(n)]
    k.face(A[0][::-1], crumb); k.face(A[-1], crumb); return k

# ========================= BAKERY =========================
def loaf(q, l=26, w=12, h=9.5, slot="crust", under="crust2", seed=1, amp=.03, slashes=3, cut_="crumb", nu=14, nv=8):
    """A loaf along x with slashes over its back; it lies on y = 0."""
    k = Kit(q); f = noise(seed, amp) if amp else (lambda d: 1)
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
def brot(q): # a big loaf and a long white one looking out of a paper bag
    k = bag(Kit(q), 19, 12.5, 18.5); R = np.column_stack([V3(0, 1, 0), V3(0, 0, 1), V3(1, 0, 0)]); k.put(loaf(q, 33, 12.4, 11.0, "crust", "crust2", 4, .025, 4, nu=16, nv=10), (-2.0, 15.6, -4.4), rot(5, 0, 5) @ R); k.put(loaf(q, 36, 5.8, 5.4, "rollc", "crust2", 6, .02, 6, nu=9, nv=9), (6.4, 16.0, -2.4), rot(3, 0, -9) @ R)
    if q < 3: k.put(Kit(q).lathe([(4.1, 0), (4.1, .12), (0, .12)], k.n(16, 9), "wrap"), (0, 8.4, 6.25), rot(90)); [ear_sign(k, (x, 5.2, 6.48 + .03 * i), 6.6, rot(0, 0, a), "wheat2", 4) for i, (x, a) in enumerate(((-.3, 20), (.3, -20), (0, 0))[:k.n(3, 1)])]
    return k
def roll(q, i=0):
    """A bread roll, split along its back: the crust gapes and shows the crumb."""
    k = Kit(q); f = noise(i, .035); U = (0, .11, .22, .33, .42, .462, .5, .538, .58, .67, .78, .89) if q == 1 else (0, .14, .28, .44, .56, .72, .86) if q == 2 else (0, .2, .4, .6, .8); n = len(U); nv = k.n(7, 4, 3)
    def P(u, v):
        t = U[round(u * n) % n]; a = -pi / 2 + tau * t; b = pi * v; e = sin(b) ** .72; d = V3(-cos(b), sin(a) * e, cos(a) * e); p = d * V3(5.8, 4.1 if d[1] > 0 else 2.5, 4.4) * f(d) + V3(0, 2.5, 0); g = max(0, sin(pi * (v - .08) / .84)) if q == 1 and .08 < v < .92 else 0
        return p + V3(0, (-.95 if t == .5 else .28 if t in (.462, .538) else 0) * g, 0)
    gap = (5, 6) if q == 1 else (3,) if q == 2 else (); k.grid(P, n, nv, lambda u, v: "crumb" if int(u * n) in gap and .12 < v < .88 else ("crust2" if abs(u - .5) > .36 else "rollc" if i % 3 != 1 else "baked"), lambda u, v: 1.04 if int(u * n) in gap else 1, wrap=True, poles=(True, True)); return k.tex("box", 0)
def napkin_basket(k, r=13, h=6.5, nc=13):
    """A low bread basket with a checked cloth hanging over its rim. Contents lie at about y = h."""
    basket(k, r, h, 1); n = len(k.f); k.f, k.a, k.u = [[x[j] for j in range(n) if k.v[k.f[j][0]][1] <= h + 1.7 and k.a[j][1] != .72] for x in (k.f, k.a, k.u)]      # (no handle)
    cloth(k, r - 1.9, h + 2.4, r + 2.6, h * .62, 3.2, n=nc); k.hand, k.hand2 = V3(-7.2, 0, -7), V3(7.2, 0, -7); return k
q_ = lambda k: k.q == 1
@thing("broetchen", "narrow", up=1)
def broetchen(q): k = napkin_basket(Kit(q)); return many(k, roll, dome(k.n(7, 6, 5), 8.2, 6.2, 4.6, 2, .06), 14, (.98, 1.1))
def pretzel(q, i=0, k_=1.0, salt=True):
    """Upright, 16 cm wide, its belly at the bottom; it stands at y = 0."""
    k = Kit(q); P = [(3.6, -4.0, 1.1), (2.0, -2.3, 1.2), (.5, -.5, .8), (-.6, 1.1, -.3), (-3.4, 3.7, 0), (-6.6, 2.6, 0), (-7.3, -1.2, 0), (-4.4, -4.9, 0), (0, -6.0, 0), (4.4, -4.9, 0), (7.3, -1.2, 0), (6.6, 2.6, 0), (3.4, 3.7, 0), (.6, 1.1, .3), (-.5, -.5, -.8 + .2), (-2.0, -2.3, 1.0), (-3.6, -4.0, 1.1)]
    k.rod(P, lambda t: .72 + .92 * sin(pi * t) ** 2.4, k.n(5, 4, 3), "bretz", n=k.n(21, 15, 11)); q < 3 and k.leaf([(-3.4, -5.6, 1.75), (0, -6.4, 2.0), (3.4, -5.6, 1.75)], 1.5, "crumb", n=k.n(4, 2), fold=0, up=V3(0, 0, 1))
    if q == 1 and salt: R = random.Random(i); C = spline([V3(*p) for p in P], 60); [k.ball(.34, 3, 2, "icing", at=C[j] + V3(R.uniform(-.4, .4), R.uniform(-.3, .3), .75 + .92 * sin(pi * j / 59) ** 2.4)) for j in range(10 + i % 2, 52, 8)]
    k.v = [p + V3(0, 7.6, 0) for p in k.v]; return k
@thing("brezel", "narrow", up=1)
def brezel(q):
    k = napkin_basket(Kit(q), 12.5, 6, 11)
    for i, (x, z, a, b, c) in enumerate(((-2.6, 4.4, -16, 4, 6), (3.4, -.2, -10, -10, -9), (-3.2, -4.6, -6, 10, 7))[:3 if q < 3 else 2]): k.put(pretzel(q, i), (x, 4.2, z), rot(a, b, c), 1.1)
    return k
@thing("hefezopf", "front", up=1)
def hefezopf(q): # a real plait of three strands, shiny, pearl sugar on top
    k = board(Kit(q), 36, 17); m = k.n(25, 15, 10); w = lambda t: .50 + .50 * sin(pi * min(1, max(0, t))) ** .6
    for s_ in range(3):
        a = lambda t: tau * (1.75 * t + s_ / 3); k.rod([V3(-16.4 + 32.8 * t, 1.7 + 2.9 * w(t) + 1.25 * w(t) * sin(2 * a(t) + .3), 3.9 * w(t) * sin(a(t)) * min(1, 6 * t, 6 * (1 - t))) for t in [i / (m - 1) for i in range(m)]], lambda t: 2.75 * w(t) * (1 if .02 < t < .98 else .72), k.n(8, 5, 4), "glaze", 1.0 + .06 * (s_ - 1), flat=.92)
    return sprinkle(k, k.n(34, 0, 0), ((-14, 14), (-5, 5)), 2, ("icing",), .42, "bit")
def cut_bread(q, l, w, h, crust, crumb, under, seed=1, amp=.03, v1=.64):
    """A round-backed loaf along x whose end is cut off at +x -> the Kit, the outline of the cut for `bread`, where the cut is."""
    k = Kit(q); f = noise(seed, amp); nu, nv = k.n(17, 9, 7), k.n(8, 4, 2)
    def P(u, v): a = -pi / 2 + tau * u; b = pi * v * v1; e = sin(b) ** .55; d = V3(-cos(b), sin(a) * e, cos(a) * e); return V3(d[0] * l / 2, d[1] * (h * .60 if d[1] > 0 else h * .36) + h * .36, d[2] * w / 2 * (1 - .08 * d[1])) * V3(1, 1, f(d))
    k.grid(P, nu, nv, lambda u, v: under if abs(u - .5) > .34 else crust, wrap=True, poles=(True, False)); O = [(-P(i / nu, 1)[2], P(i / nu, 1)[1]) for i in range(nu)]; x0 = P(0, 1)[0]; k.tex("box", 0); k.put(bread(q, O, .2, crust, crumb), (x0, 0, 0), rot(0, 90)); return k, O, x0
def leaning(k, O, crust, crumb, t=1.5, places=((6.4, -1.0, 60, -24), (11.4, 2.0, 46, -42))):
    """Slices that lean back on the loaf, so that their faces show: (x, z, turn, lean)."""
    for x, z, a, b in places: k.put(bread(k.q, [(x_ * .97, y * .97) for x_, y in O], t, crust, crumb), (x, 1.8, z), rot(0, a) @ rot(b))
    return k
def cut_loaf(q, crust, crumb, seeds=None, h=10.5, w=13.5, l=26, seed=3, under=None, area=((-15, 1), (-8.6, 2)), ns=36):
    """A loaf on a board, cut open, two slices leaning on it. In front of it there is room (z 3 to 10) for what is baked into it."""
    k = board(Kit(q), 36, 23); b, O, x0 = cut_bread(q, l, w, h, crust, crumb, under or crust, seed); k.put(b, (-3.0, 1.7, -3.2)); seeds and sprinkle(k, k.n(ns, 9, 0), area, seed, seeds, k.n(.66, 1.0)); return leaning(k, O, crust, crumb)
beside = lambda q: min(3, q + 1)      # small things beside the main one are built one level simpler
@thing("kuerbisbrot", "front", up=1)
def kuerbisbrot(q): k = cut_loaf(q, "sponge3", "crumbO", ("seedG", "leaf"), 11.5, 14.5, 26, 3, "crust"); return k.put(pumpkin(beside(q), 4.0, 2), (-9.6, 1.7, 6.6), rot(0, 30))
@thing("sonnenblumenbrot", "front", up=1)
def sonnenblumenbrot(q): k = cut_loaf(q, "crust3", "ryecrumb", ("seed", "seedB", "seed"), 10.5, 13.5, 26, 5, "rye", ns=44); return k.put(sunflower(q, 1, 5.0), (-8.6, 2.6, 6.2), dirs((.10, .86, .50)), 1.0)
def tin_loaf(q, crust, crumb, top, l=18):
    """A loaf from a tin: straight sides, a round back; two slices lean on it. Room in front as in cut_loaf."""
    k = board(Kit(q), 36, 23); w, h = 11, 9.4; N = k.n(14, 7, 6)
    def O(u): a = u * 4; x = (-w / 2, w / 2 * (a - 2), w / 2)[0 if a <= 1 else 1 if a < 3 else 2]; y = h * .74 * (a if a <= 1 else 1 if a < 3 else 4 - a) + (h * .30 * sin(pi * (a - 1) / 2) ** .6 if 1 < a < 3 else 0); return (x * (1 + .10 * min(1, y / h)), y)
    P = [O(i / N) for i in range(N + 1)]; k.surf(lambda u, v: V3(-15.4 + l * v, 1.7 + O(u)[1] * (1 - .05 * (abs(2 * v - 1) ** 6)), -3.2 + O(u)[0]), N, k.n(4, 2, 1), lambda u, v: top if .22 < u < .78 else crust).tex("box", 0)
    for x in (-15.4, -15.4 + l): k.put(bread(q, [(-a, b) for a, b in P], .2, crust, crumb if x > 0 else crust), (x, 1.7, -3.2), rot(0, 90))
    return leaning(k, [(-a, b) for a, b in P], crust, crumb, 1.5, ((6.2, -1.0, 60, -24), (11.2, 1.9, 46, -42)))
@thing("maisbrot", "front", up=1)
def maisbrot(q): k = tin_loaf(q, "cheddar", "vanilla", "baked"); sprinkle(k, k.n(16, 0, 0), ((-14, 1), (-7.5, 1)), 1, ("corn",), .55, "bit"); return k.put(corncob(q, 1, 13, 2, fine=True), (-14.0, 4.2, 6.6), rot(0, 6, -90), .92)
@thing("vollkornbrot", "front", up=1)
def vollkornbrot(q):
    k = tin_loaf(q, "rye", "ryecrumb", "crust3"); sprinkle(k, k.n(36, 9, 0), ((-14, 1.6), (-8, 1.6)), 4, ("oat",), k.n(.75, 1.1))
    for i, (z, a) in enumerate(((5.6, 4), (8.0, -5))[:k.n(2, 2, 1)]): k.put(ear(q, i, 8.5), (-7.6, 2.7, z), rot(0, a, -90)); k.rod([(-16.0, 2.5, z + (1.4 if i else -.8)), (-7.2, 2.7, z)], .32, 3, "wheat")
    return k
@thing("holzofenbrot", "front", up=1)
def holzofenbrot(q):
    k = board(Kit(q), 33, 24); k.shape([(12.5 * cos(tau * i / 12), 10.2 * sin(tau * i / 12)) for i in range(12)], .1, "wood", at=(0, 1.65, 0)); f = noise(6, .03); r = 11.8; H = 10.5
    top = lambda x, z, g=1.0: V3(x, 1.7 + H * .30 + H * .72 * math.sqrt(max(0, 1 - (x * x + z * z) / (r * r * 1.0))) * g, z)
    k.surf(lambda u, v: (d := V3(sin(pi * v) * cos(tau * u), -cos(pi * v), sin(pi * v) * sin(tau * u))) * V3(r, H * .72 if d[1] > 0 else H * .30, r) * (f(d) if d[1] < .2 else 1) + V3(0, 1.7 + H * .30, 0), k.n(18, 9, 7), k.n(9, 5, 4), lambda u, v: "crust3" if v > .32 else "rye", wrap=True, poles=(True, True)).tex("box", 0)
    if q < 3: # a cross cut into the crust, dusted with flour, and the rings of the proving basket
        for a in (0, 90): c, s_n = cos(math.radians(a + 20)), sin(math.radians(a + 20)); k.leaf([top(c * t, s_n * t, 1.02) + V3(0, .25, 0) for t in [-8.6 + 17.2 * x / 8 for x in range(9)]], 2.0, "crumb", n=k.n(8, 4), fold=0)
        for rr in (8.2, 10.2)[:k.n(2, 1)]: [k.line([top(rr * cos(a), rr * sin(a), 1.015) + V3(0, .18, 0) for a in [b + .36 + 1.0 * x / 4 for x in range(5)]], .75, "flour", up=V3(0, 1, 0)) for b in [math.radians(20) + pi / 2 * j for j in range(4)]]
    return k
def cookie(q, i=0):
    k = Kit(q); R = random.Random(i); k.lathe([(3.3, 0), (3.85, .35), (3.7, .95), (2.6, 1.35), (0, 1.45)] if q == 1 else [(3.5, 0), (3.8, .6), (0, 1.3)] if q == 2 else [(3.8, .2), (0, 1.3)], k.n(13, 7, 5), "baked", tone=1 - .07 * (i % 3), wob=lambda a, r, y: 1 + .05 * sin(a * 3 + i) + .03 * sin(a * 7))
    if q == 1: [k.leaf([V3(x - .7, 1.38, z), V3(x, 1.62, z), V3(x + .7, 1.38, z)], .95, "oat" if j % 3 else "choc", n=2, fold=-.2) for j, (x, z) in enumerate([(2.5 * R.random() ** .5 * cos(a), 2.5 * R.random() ** .5 * sin(a)) for a in [j * 1.05 for j in range(5)]])]
    return k
@thing("haferkekse", "flat", up=1)
def haferkekse(q):
    k = plate(Kit(q), 13, "china", "mint")
    for i, (x, y, z, a) in enumerate([(5.8 * cos(j * tau / 6), 1.5, 5.8 * sin(j * tau / 6), 14) for j in range(6)] + [(4.2 * cos(j * tau / 4 + .5), 3.1, 4.2 * sin(j * tau / 4 + .5), 10) for j in range(4)] + [(-.6, 5.4, .3, 24)]): q > 2 and i % 2 or k.put(cookie(q, i), (x, y, z), rot(a * sin(i * 2.0), i * 50, a * cos(i * 2.0)), 1.05)
    return k
@thing("fladenbrot", "front", up=1)
def fladenbrot(q): # flatbread: the baker's fingers have pressed a pattern of little cushions into it
    k = board(Kit(q), 33, 24, "wood2"); f = noise(3, .02); m = k.n(16, 8, 5)
    def P(u, v):
        a, b = 2 * u - 1, 2 * v - 1; x, z = a * math.sqrt(1 - b * b / 2), b * math.sqrt(1 - a * a / 2); d = min(1, math.hypot(x, z)); i, j = round(u * m), round(v * m); c = (cos(pi * i / 2) * cos(pi * j / 2) + sin(pi * i / 2) * sin(pi * j / 2)) if q == 1 else 0; g = f(V3(x, 0, z))
        return V3(x * 14.2 * g, 1.75 + 2.5 * (1 - d ** 8) + .55 * c * (1 - d ** 3) + .5 * d ** 3 * (1 - d ** 12), z * 11.0 * g)
    def sl(u, v): a, b = 2 * u - 1, 2 * v - 1; d = math.hypot(a * math.sqrt(1 - b * b / 2), b * math.sqrt(1 - a * a / 2)); return "crust2" if d > .90 else "rollc" if (int(u * m) // 2 + int(v * m) // 2) % 2 or q > 1 else "baked"
    k.grid(P, m, m, sl); k.tex("box", 0); return sprinkle(k, k.n(56, 10, 0), ((-11, 11), (-8.5, 8.5)), 5, ("seed", "seedB", "seed"), k.n(.5, .9))

# ---- cakes: a plate, layers, one piece already gone so that the inside shows
def cake(k, layers, side, top, r=12.5, h=7.5, gap=(48, 104), rim=None, pl=("china", "china2"), y0=1.0):
    """layers: [(colour, share of the height)] from the bottom; -> height of the top"""
    plate(k, r + 3.6, *pl); k.hand, k.hand2 = V3(-10.4, 0, -4), V3(10.4, 0, -4); n = k.n(30, 10, 8); g0, g1 = gap; prof = [(r * .98, y0), (r, y0 + h * .5), (r, y0 + h * .92), (r * .96, y0 + h, rim or side), (0, y0 + h, top)] if k.q == 1 else [(r, y0), (r, y0 + h), (0, y0 + h, top)]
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
    if q == 1: [k.put(rosette(1, s_=.6), (x, y - .1, z), rot(0, i * 30)) for i, (x, z, a) in enumerate(ring(9, 12.0))]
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
    for n, r in ((k.n(13, 9, 6), 9.9), (k.n(8, 5, 4), 6.0), (k.n(3, 3, 0), 2.4)):
        for x, z, a in ring(n, r): i += 1; k.ball(1.95 if i % 3 else 2.25, k.n(7, 4, 4), k.n(4, 2, 2), ("berry", "cherry", "berry3", "straw1", "berry2")[i * 7 % 5], at=(x, y + .8 + R.uniform(-.2, .4), z))
    if q < 3: [small_leaf(k, (x, y + 1.6, z), a, 4.5, 2.4, "leaf2") for x, z, a in ((1.0, -1.5, 5.2), (-1.5, .5, 2.6), (0, -8, 4))[:k.n(3, 1)]]
    return k
@thing("kirschtorte", "front", up=1)
def kirschtorte(q):
    k = Kit(q); y = cake(k, [("sponge2", 2), ("cream", 1.2), ("jam", .8), ("sponge2", 2), ("cream", 1.4), ("sponge2", 1.6), ("cream", .6)], "icing", "icing", h=9); R = random.Random(7)
    for i, (x, z, a) in enumerate(ring(k.n(9, 6, 4), 9.8)): k.put(rosette(q, s_=1.12), (x, y - .1, z), rot(0, i * 25)); k.ball(1.35, k.n(6, 4, 4), k.n(4, 3, 2), "cherry", at=(x, y + 2.5, z))
    if q < 3: # chocolate shavings
        for i in range(k.n(60, 12)):
            a = math.radians(R.uniform(108, 404)); side = i % 3; p = V3(12.55 * cos(a), R.uniform(1.5, 5.0), 12.55 * sin(a)) if side else V3(5.6 * R.random() ** .5 * cos(a), y + .25 + .5 * R.random(), 5.6 * R.random() ** .5 * sin(a)); d = V3(-sin(a) * .5, R.uniform(-1, 1), cos(a) * .5) if side else V3(cos(i * 2.0), .15, sin(i * 2.0)); k.line([p - d * 1.0, p + (V3(cos(a), 0, sin(a)) if side else V3(0, 1, 0)) * .35, p + d * 1.0], 1.0, "choc", R.uniform(.85, 1.15), up=V3(cos(a), 0, sin(a)) if side else V3(0, 1, 0))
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
    k.surf(lambda u, v: S(u, v), n, m, "baked", wrap=True).tex("cyl", 0, only=("baked",))
    if q < 3: [k.leaf([S(u, (i + .5) / k.n(9, 5) + .05 * sin(i * 2.3) - .06 * (u - .25), 1.03) for u in (.10, .17, .25, .33, .40)], 3.6 if q == 1 else 5, "icing", n=k.n(5, 2), up=V3(0, 1, 0), fold=-.12) for i in range(k.n(9, 5))]
    def end(x, turn, t): # a cut end: pastry outside, apple and raisins inside
        c = Kit(q); O = [(5.7 * cos(tau * i / n), 3.4 + 3.45 * sin(tau * i / n)) for i in range(n)]; c.shape([(a, -b) for a, b in O], t, "applef", side="baked", R=rot(90)); q == 1 and [patch(c, disc(1.0 if i % 3 else .8, 5, i), "baked2" if i % 3 == 0 else "vanilla", at=(3.4 * cos(i * 2.4) * (i / 8) ** .5, 3.4 + 2.1 * sin(i * 2.4) * (i / 8) ** .5, t + .06)) for i in range(1, 9)]; k.put(c, x, turn)
    end((6.5 - .1, 1.2, 0), rot(0, 90), .15); end((-14.6, 1.2, 0), rot(0, 90), .1); end((8.6, 1.6, .4), rot(0, 84) @ rot(-40), 2.2); q < 3 and end((12.2, 1.7, .2), rot(0, 97) @ rot(-58), 2.2); k.hand, k.hand2 = V3(-10.4, 0, -4), V3(10.4, 0, -4); return k

# ========================= DRINKS =========================
def cup(q, what="coffee", foam=None, body="china", band="china2", r=4.1, h=6.2, saucer=True, n=18):
    """Cup (and saucer); the drink stands at y = h * .82 + 1."""
    k = Kit(q); y0 = 1.0 if saucer else 0; n = k.n(n, 7, 5); bow = lambda t: r * (.56 + .44 * math.sin(min(1, t * 1.05) * pi / 2) ** .8)
    k.lathe([(0, y0), (r * .55, y0), (r * .55, y0 + .5), (bow(.45), y0 + h * .4), (r * .985, y0 + h * .80), (r * 1.02, y0 + h, band), (r * .93, y0 + h, body), (r * .90, y0 + h * .82, body), (0, y0 + h * .82, foam or what)] if q == 1 else [(r * .5, y0), (r * .9, y0 + h * .45), (r, y0 + h, body), (r * .9, y0 + h * .85), (0, y0 + h * .85, foam or what)], n, body)
    if q < 3: k.rod([(r * .93, y0 + h * .80, 0), (r * 1.5, y0 + h * .82, 0), (r * 1.62, y0 + h * .50, 0), (r * .98, y0 + h * .28, 0)], .48, k.n(6, 3), body, n=k.n(8, 4), flat=1.5, caps=(False, False))
    if saucer: k.lathe([(r * .9, 0), (r * 1.85, 1.3), (r * 1.86, 1.6), (r * 1.65, 1.45, band), (r * .9, .85, body), (0, .85)] if q == 1 else [(r * .9, 0), (r * 1.88, 1.5), (0, .9)], n + (3 if q == 1 else 0), body)
    k.hand = V3(-2, 0, 0); return k
def spoon_(k, p, d, l=9, slot="steel"):
    """A small spoon: its bowl at p, the handle going off in direction d."""
    p, d = V3(*p), unit(V3(*d)); k.leaf([p - d * 2.2, p - V3(0, .25, 0), p + d * 1.6], 2.5, slot, n=k.n(4, 2, 1), fold=.35); return k.rod([p + d * 1.2, p + d * (l * .5) + V3(0, .4, 0), p + d * l], .34, k.n(4, 3, 3), slot, n=k.n(5, 3, 2), flat=.6)
@thing("kaffee", "flat", up=1)
def kaffee(q):
    k = Kit(q); k.put(cup(q, "coffee", None, "china", "red", 4.4, 6.6, n=16), k=1.16); q < 3 and spoon_(k, (-3.4, 2.0, 5.6), (1, .10, .15), 8.5)
    if q < 3: k.lathe([(4.3, 7.50), (3.0, 7.56)], k.n(14, 6), "crema"); k.put(loaf(q, 4.6, 2.2, 1.6, "baked", "baked", 2, 0, 0, nu=6, nv=4), (5.6, 1.95, 3.9), rot(0, 60))
    k.hand = V3(-2.4, 0, 0); return k
def heart(k, at, s_=1.0, slot="crema", R=None): return patch(k, [(x * s_, y * s_) for x, y in ((0, -2.2), (1.9, -.2), (2.1, 1.0), (1.2, 1.7), (0, .95), (-1.2, 1.7), (-2.1, 1.0), (-1.9, -.2))], slot, at=at, R=rot(-90) if R is None else R)
@thing("milchkaffee", "flat", up=1)
def milchkaffee(q):
    k = Kit(q); k.put(cup(q, "crema", "milk", "yellow", "white", 5.6, 7.4, n=18)); k.lathe([(5.0, 7.15), (4.2, 7.3), (4.1, 7.32, "crema")], k.n(16, 8, 6), "crema"); q < 3 and heart(k, (0, 7.42, 0), 1.35, "crema"); q < 3 and spoon_(k, (-4.6, 2.2, 7.2), (1, .10, .15), 9.5); k.hand = V3(-2.4, 0, 0); return k
@thing("kakao", "flat", up=1)
def kakao(q):
    k = Kit(q); k.put(cup(q, "cocoa", None, "red", "white", 4.8, 8.6, n=16))
    for i, (x, z) in enumerate(((1.9, 0), (-1.0, 1.7), (-1.0, -1.7))): k.put(rosette(q, "cream", 1.0), (x, 7.8, z))
    k.put(rosette(q, "cream", 1.25), (0, 9.0, 0)); sprinkle(k, k.n(16, 5, 0), ((-2.6, 2.6), (-2.6, 2.6)), 3, ("cocoa",), .5)
    if q < 3: k.put(cookie(q, 1), (-6.4, 2.1, 3.0), rot(8), .72)
    k.hand = V3(-2.4, 0, 0); return k
@thing("tee", "flat", up=1)
def tee(q):
    k = Kit(q); k.put(cup(q, "juiceA", None, "mint", "white", 5.0, 6.6, n=18)); n = k.n(10, 6, 5)
    k.put(Kit(q).lathe([(1.9, 0, "lemon"), (1.9, .35, "lemon"), (1.5, .38, "vanilla"), (0, .38, "lemon")], n), (1.0, 6.45, 1.2)); q < 3 and spoon_(k, (4.2, 2.1, 6.6), (-1, .10, .1), 9)
    if q < 3: k.rod([(-3.4, 6.6, 2.4), (-4.3, 7.8, 2.9), (-4.6, 6.2, 3.4), (-4.7, 4.6, 3.7)], .14 if q == 1 else .3, 3, "string", caps=(False, False)); k.slab((-4.85, 3.4, 3.9), (.35, 2.5, 2.1), "white", 0, R=rot(0, 40)); k.leaf([(-5.15, 2.6, 4.1), (-5.2, 3.4, 4.15), (-5.15, 4.2, 4.1)], 1.2, "leaf", n=2, up=V3(-1, 0, .8), fold=0)
    k.hand = V3(-2.4, 0, 0); return k
def straw(k, P, r=.42, slots=("red", "white")):
    m = k.n(9, 3, 2); o = Kit(k.q).rod(P, r, k.n(5, 3, 3), slots[0], n=m); s_ = k.n(5, 3, 3); o.a = [(slots[(j // s_) % len(slots)] if j < s_ * (m - 1) else slots[0], 1, "") for j in range(len(o.f))]; return k.put(o)
def glass(k, liquid, r=4.05, h=15, lev=.89, n=22, low=.78, foam=None):
    """A drinking glass; the drink stands at y = h * lev."""
    n = k.n(n, 8, 6); bend = lambda t: r * (low + (1 - low) * t); k.lathe([(0, 0), (r * low * .96, 0, "glass"), (bend(.02), .5, "glass"), (bend(.09), h * .09, "glass"), (bend(.5), h * .5, liquid), (bend(lev), h * lev, liquid), (r, h, "glass"), (r * .92, h, "glass", 1.05), (bend(lev) * .93, h * lev, "glass", .95), (0, h * lev, foam or liquid, 1.06)] if k.q == 1 else [(r * low, 0, "glass"), (bend(.09), h * .09, "glass"), (bend(lev), h * lev, liquid), (r, h, "glass"), (r * .93, h * lev, "glass"), (0, h * lev, foam or liquid)], n, liquid); k.hand = V3(0, h * .33, 0); return k
def round_slice(q, r, rind, flesh, pith="white", seg=8): # a slice of fruit on the rim of a glass
    k = Kit(q); n = k.n(seg * 2 - 2, 7, 5); k.lathe([(0, -.25, flesh), (r * .82, -.25, flesh), (r, -.2, rind), (r, .2, rind), (r * .82, .25, pith), (0, .28, flesh)] if q == 1 else [(0, -.25, flesh), (r, 0, rind), (0, .25, flesh)], n); q == 1 and pith and [k.line([V3(.4 * cos(a), .33, .4 * sin(a)), V3(r * .8 * cos(a), .33, r * .8 * sin(a))], .22, pith, up=V3(0, 1, 0)) for a in [tau * i / 6 for i in range(6)]]; return k
def ice(k, y, r, n=3, seed=1): R = random.Random(seed); [k.slab((r * cos(i * tau / n + seed), y, r * sin(i * tau / n + seed)), (2.2, 2.2, 2.2), "icing" if i % 2 else "glass", 0, R=rot(R.uniform(-30, 30), R.uniform(0, 90), 20)) for i in range(n)]; return k
UPRIGHT = rot(90)
@thing("karottensaft", "glass", up=1)
def karottensaft(q): k = glass(Kit(q), "carrot"); k.put(carrot(q, 1, 15), (1.6, 18.6, .3), rot(4, 0, -12), .86); return straw(k, [(-1.2, 9, 1), (-2.6, 18, 1.6), (-3.0, 21, 1.8), (-5.4, 22.4, 2.0)], slots=("white", "green"))
@thing("tomatensaft", "glass", up=1)
def tomatensaft(q):
    k = glass(Kit(q), "tomato"); k.rod([(1.0, 8, -.6), (1.6, 16, -.8), (2.2, 21.5, -1.0)], lambda t: 1.15 - .35 * t, k.n(6, 4, 3), "husk", n=k.n(4, 3, 2)); [k.leaf([(2.1, 21, -1.0), (2.1 + 1.6 * cos(a), 23.2, -1.0 + 1.6 * sin(a)), (2.1 + 3.6 * cos(a), 24.0, -1.0 + 3.6 * sin(a))], 2.6, "leaf2" if i % 2 else "leaf", n=k.n(3, 1, 1)) for i, a in enumerate((0, 1.6, 3.1, 4.6)[:k.n(4, 3, 2)])]
    k.put(round_slice(q, 2.9, "red", "tomato", "straw1"), (-3.2, 15.4, 1.6), rot(0, 28) @ UPRIGHT); return k
@thing("apfelsaft", "glass", up=1)
def apfelsaft(q): k = glass(Kit(q), "juiceA"); k.put(round_slice(q, 3.1, "apple", "applef", None), (-3.0, 15.8, 1.5), rot(0, 28) @ UPRIGHT); q == 1 and [k.leaf([(-3.0 + s_ * .1, 15.8, 1.9), (-3.0 + s_ * .5, 16.3, 1.95), (-3.0 + s_ * .3, 16.9, 1.95)], .7, "seedB", n=2, up=V3(.4, 0, 1)) for s_ in (-1, 1)]; return straw(k, [(1.2, 9, 0), (2.4, 18, -.6), (2.8, 21.5, -.8)], slots=("red", "white"))
@thing("apfelschorle", "glass", up=1)
def apfelschorle(q):
    k = glass(Kit(q), "juiceS", foam="vanilla"); ice(k, 13.4, 1.7, k.n(3, 2, 1)); k.put(round_slice(q, 3.0, "lime", "applef", None), (3.0, 15.8, 1.5), rot(0, -28) @ UPRIGHT)
    if q == 1: R = random.Random(3); [k.ball(.26, 4, 2, "icing", at=(3.72 * (.80 + .2 * y / 15) * cos(a), y, 3.72 * (.80 + .2 * y / 15) * sin(a))) for a, y in [(R.uniform(0, tau), R.uniform(3, 12)) for _ in range(20)]]
    return straw(k, [(-1.2, 9, 0), (-2.4, 18, -.6), (-2.8, 21.5, -.8)], slots=("green", "white"))
@thing("limonade", "glass", up=1)
def limonade(q):
    k = glass(Kit(q), "lemonade"); ice(k, 13.6, 1.6, k.n(3, 2, 1), 2); k.put(round_slice(q, 3.3, "lemon", "lemonade"), (-3.0, 15.8, 1.6), rot(0, 28) @ UPRIGHT)
    [small_leaf(k, (1.2, 14.6, .4), a, 3.4, 2.2, "leaf2" if i else "leaf", 2.2) for i, a in enumerate((.3, 1.8, 3.6)[:k.n(3, 2, 1)])]; return straw(k, [(1.0, 9, -1), (2.2, 18, -1.8), (2.5, 21, -2.0), (4.8, 22.6, -2.4)], slots=("blue", "white"))
def tall(k, lower, upper, r=4.0, h=17, n=16): # a tall glass with a foot, two colours of drink
    n = k.n(n, 8, 6); k.lathe([(0, 0), (r * .92, 0, "glass"), (r * .92, .6, "glass"), (r * .42, 1.4, "glass"), (r * .62, 3.0, "glass"), (r * .80, h * .45, lower), (r * .97, h * .86, upper), (r * 1.04, h, "glass"), (r * .96, h, "glass"), (r * .9, h * .88, upper), (0, h * .88, upper)] if k.q == 1 else [(r * .92, 0, "glass"), (r * .42, 1.4, "glass"), (r * .80, h * .45, lower), (r, h, upper), (0, h * .92, upper)], n, "glass"); k.hand = V3(0, h * .40, 0); return k
@thing("milchshake", "glass", up=1)
def milchshake(q):
    k = tall(Kit(q), "straw1", "shake"); [k.put(rosette(q, "cream", 1.2), (1.9 * cos(a), 15.2, 1.9 * sin(a))) for a in (0, 2.1, 4.2)]; k.put(rosette(q, "cream", 1.4), (0, 16.8, 0)); k.ball(1.25, k.n(7, 5, 4), k.n(4, 3, 2), "cherry", at=(0, 19.8, 0)); q == 1 and k.rod([(0, 20.8, 0), (.3, 22.4, .1), (1.2, 23.4, .2)], .16, 3, "leaf3"); sprinkle(k, k.n(12, 0, 0), ((-2.6, 2.6), (-2.6, 2.6)), 2, ("straw1", "lemon", "mint"), .42); return straw(k, [(-1.6, 10, -.6), (-3.0, 21, -1.4), (-3.4, 24.5, -1.6)], .5, ("shake", "white"))
def scoop(q, slot, r=3.1, seed=1): k = Kit(q); f = noise(seed, .035); k.ball(r, k.n(9, 6, 5), k.n(6, 4, 3), slot, wob=f); return k.lathe([(r * 1.1, -.5), (r * 1.02, .1), (r * .8, .3)], k.n(9, 5), slot, wob=lambda a, rr, y: 1 + .06 * sin(a * 5 + seed)) if q < 3 else k
def wafer(k, at, R, l=9): return k.put(Kit(k.q).rod([(0, 0, 0), (0, l, 0)], .75, k.n(7, 4, 3), "baked"), at, R)
@thing("eiskaffee", "glass", up=1)
def eiskaffee(q): k = tall(Kit(q), "coffee", "icecoffee"); k.put(scoop(q, "vanilla", 3.0), (-.6, 16.4, .8)); k.put(rosette(q, "cream", 1.5), (1.6, 16.0, -1.2)); k.put(rosette(q, "cream", 1.2), (1.4, 18.2, -1.0)); sprinkle(k, k.n(14, 4, 0), ((-3, 3), (-3, 3)), 2, ("choc",), .55); wafer(k, (1.8, 14, 1.4), rot(12, 0, -14), 11); return straw(k, [(-1.6, 10, -1.2), (-3.0, 21, -2.2), (-3.4, 24.5, -2.4)], .5, ("blue", "white"))
def sundae(k, low, high, r=5.6, h=15): # an ice cream glass on a stem; ice stands at y = h
    n = k.n(22, 8, 6); k.lathe([(0, 0), (4.0, 0, "glass"), (3.9, .5, "glass"), (1.1, 1.1, "glass"), (.95, h * .32, "glass"), (r * .46, h * .42, "glass"), (r * .80, h * .66, low), (r * .96, h * .9, high), (r * 1.05, h, "glass"), (r * .97, h, "glass"), (r * .9, h * .93, high), (0, h * .96, high)] if k.q == 1 else [(4.0, 0, "glass"), (1.0, 1.0, "glass"), (.9, h * .32, "glass"), (r * .80, h * .66, low), (r * 1.03, h, high), (0, h * .96, high)], n, "glass"); k.hand = V3(0, h * .20, 0); return k
@thing("eisbecher", "one", up=1)
def eisbecher(q):
    k = sundae(Kit(q), "vanilla", "choc"); [k.put(scoop(q, c, 3.0, i), (2.5 * cos(a), 15.4, 2.5 * sin(a))) for i, (c, a) in enumerate((("choc", .5), ("vanilla", 2.6), ("pink", 4.7)))]; k.put(rosette(q, "cream", 1.4), (0, 17.8, 0)); k.ball(1.1, k.n(7, 5, 4), k.n(4, 3, 2), "cherry", at=(0, 21.0, 0)); wafer(k, (-2.6, 15, -2.6), rot(-14, 0, 14), 9)
    if q < 3: patch(k, [(-3.0, 0), (0, -5.5), (3.0, 0), (2.2, 1.0), (0, 1.5), (-2.2, 1.0)], "baked", at=(3.6, 21.6, -2.4), R=rot(-10, 20, -16))      # a wafer fan
    return sprinkle(k, k.n(14, 0, 0), ((-3.5, 3.5), (-3.5, 3.5)), 4, ("mint", "lemon", "straw1"), .42)
@thing("erdbeerbecher", "one", up=1)
def erdbeerbecher(q):
    k = sundae(Kit(q), "jam", "cream"); k.put(scoop(q, "vanilla", 3.0, 1), (-1.9, 15.2, -1.4)); k.put(scoop(q, "pink", 3.0, 2), (1.9, 15.2, -1.0)); k.put(rosette(q, "cream", 1.6), (0, 17.4, -.6)); [k.put(half_berry(q, 1.75), (4.0 * cos(a), 14.8, 4.0 * sin(a)), rot(14 * sin(a), 0, -14 * cos(a))) for a in (.5, 1.25, 2.0, 2.75)[:k.n(4, 3, 2)]]; k.put(strawberry(q, 1, 2.0), (0, 21.6, -.6), rot(10, 0, 14)); wafer(k, (-2.8, 15, -2.4), rot(-14, 0, 14), 9); return k
def noodles(k, at, n, r, slots, seed=1, w=.42): # ice or egg noodles: short bent strings on a heap
    R = random.Random(seed); T = k.bvh(); K = Kit(k.q)
    for i in range(n):
        a = i * 2.39996 + R.uniform(-.3, .3); c = r * math.sqrt((i + .4) / n); x, z = at[0] + c * cos(a), at[2] + c * sin(a); b = R.uniform(0, tau); L = R.uniform(1.5, 2.6); P = []
        for t in (-1, -.35, .35, 1):
            px, pz = x + L * t * cos(b) + .8 * sin(t * 3 + i) * sin(b), z + L * t * sin(b) - .8 * sin(t * 3 + i) * cos(b); e = min(1, (r + .4) / max(1e-6, math.hypot(px - at[0], pz - at[2]))); px, pz = at[0] + (px - at[0]) * e, at[2] + (pz - at[2]) * e; h = T.ray_cast(Vector((px, 60, pz)), Vector((0, -1, 0)))[0]; P.append(V3(px, (h[1] if h is not None else at[1]) + .28 + (.35 if abs(t) < .5 else 0), pz))
        if k.q > 1: K.rod(P, w, 3, slots[i % len(slots)], 1 + .06 * (i % 3 - 1), n=k.n(5, 3, 2)); continue
        P = spline([p + V3(0, .12, 0) for p in P], 5); L = []      # near: a little roof along the string (its underside lies on the heap)
        for j, p in enumerate(P): t = unit(P[min(j + 1, 4)] - P[max(j - 1, 0)]); s_ = unit(np.cross(V3(0, 1, 0), t)) * w * (1.0 if 0 < j < 4 else .7); L.append([K.vert(x, "root") for x in (p - s_ - V3(0, .45, 0), p - s_ * .55 + V3(0, w * .55, 0), p + s_ * .55 + V3(0, w * .55, 0), p + s_ - V3(0, .45, 0))])
        for a, b in zip(L, L[1:]): [K.face((a[c], a[c + 1], b[c + 1], b[c]), slots[i % len(slots)], 1 + .06 * (i % 3 - 1)) for c in range(3)]
    return k.put(K)
@thing("spaghettieis", "flat", up=1)
def spaghettieis(q):
    k = Kit(q); r, h = 8.0, 8; n = k.n(24, 9, 7); k.lathe([(4.2, 0), (4.2, .6), (1.5, 1.4), (1.7, 2.6), (r * .72, h * .55), (r * .98, h * .92), (r, h), (r * .92, h * .96), (0, h * .7)] if q == 1 else [(4.2, 0), (1.5, 1.4), (r * .72, h * .55), (r, h), (0, h * .7)], n, "glass"); k.hand = V3(0, 0, 0); k.lathe([(6.6, 7.0), (5.6, 9.4), (3.4, 11.2), (0, 12.0)], k.n(14, 8, 6), "vanilla"); noodles(k, (0, 8, 0), k.n(46, 10, 3), 6.4, ("vanilla", "cream", "cheese2", "vanilla"))
    f = noise(3, .10, 1.6); k.lathe([(4.6, 10.7), (4.1, 11.6), (2.4, 12.6), (0, 13.0)] if q < 3 else [(4.4, 10.9), (0, 13)], k.n(14, 7, 5), "straw1", wob=lambda a, rr, y: 1 + .16 * sin(a * 5) + .06 * sin(a * 3)); return sprinkle(k, k.n(22, 7, 0), ((-3.2, 3.2), (-3.2, 3.2)), 4, ("icing",), .55)
@thing("erdbeereis", "one", up=1)
def erdbeereis(q):
    k = Kit(q); n = k.n(12, 7, 5); L = 14.5; k.lathe([(.25, 0), (3.3, L), (3.5, L + .3), (3.5, L + 1.3), (0, L + 1.0)] if q == 1 else [(.2, 0), (3.4, L + 1), (0, L + 1)], n, "baked")
    if q == 1: [k.line([V3((.32 + 3.02 * t) * 1.03 * cos(a0 + d * 2.4 * t), .3 + (L - .4) * t, (.32 + 3.02 * t) * 1.03 * sin(a0 + d * 2.4 * t)) for t in (.05, .3, .55, .8, 1)], .34, "baked2", up=V3(cos(a0 + d * 1.4), 0, sin(a0 + d * 1.4))) for d in (-1, 1) for a0 in [tau * i / 5 for i in range(5)]]
    k.put(scoop(q, "pink", 3.7, 1), (0, L + 3.4, 0)); k.put(scoop(q, "shake", 3.3, 5), (.2, L + 8.4, .1)); k.put(strawberry(q, 1, 1.7), (.4, L + 12.6, .2), rot(8, 0, 12)); sprinkle(k, k.n(16, 0, 0), ((-3.2, 3.2), (-3.2, 3.2)), 6, ("straw1", "jam"), .45); k.hand = V3(0, 6.0, 0); return k
def bottle(k, r, h, body, neck=.38, cap="blue", shoulder=.62, n=20, fill=None):
    n = k.n(n, 8, 6); fill = fill or body; k.lathe([(0, 0), (r * .92, 0, body), (r, .8, body), (r, h * .30, body), (r, h * shoulder, fill), (r * .86, h * (shoulder + .10), fill), (r * neck * 1.05, h * (shoulder + .22), body), (r * neck, h * .93, body), (r * neck * 1.16, h * .93, cap), (r * neck * 1.16, h, cap), (0, h, cap)] if k.q == 1 else [(r, 0, body), (r, h * shoulder, fill), (r * neck, h * (shoulder + .2), body), (r * neck, h * .93, body), (r * neck * 1.1, h, cap), (0, h, cap)], n, body); k.hand = V3(0, h * .34, 0); return k
def label(k, r, y0, y1, slot, a=(20, 160), tone=1.0): return k.lathe([(r * 1.02, y0), (r * 1.02, y1)], k.n(8, 4, 3), slot, tone, arc=a)
@thing("milch", "glass", up=1)
def milch(q):
    k = bottle(Kit(q), 4.3, 24, "milk", .50, "blue"); y0, y1 = 9.6, 14.2; label(k, 4.3, y0, y1, "blue", (15, 165)); q < 3 and label(k, 4.36, y0 + .8, y1 - .8, "white", (20, 160))
    if q == 1: k.lathe([(2.2, 20.4), (2.25, 22.2)], 16, "glass"); [patch(k, [(x * s_, y * s_ * .8) for x, y in disc(1.0, 7, i, 1.0)], "black", at=(4.46 * cos(a), y, 4.46 * sin(a)), R=rot(0, 90 - math.degrees(a))) for i, (a, y, s_) in enumerate(((1.0, 12.2, 1.0), (1.55, 11.4, .75), (2.05, 12.5, .95), (2.4, 11.2, .6)))]
    return k
@thing("wasser", "glass", up=1)
def wasser(q):
    k = bottle(Kit(q), 4.1, 26, "water", .42, "blue"); label(k, 4.1, 8.6, 14.6, "white", (0, 180)); q < 3 and [k.leaf([V3(4.32 * cos(a), 11.4 + d, 4.32 * sin(a)) for a, d in ((pi / 2 + .62, dy - .4), (pi / 2 + .3, dy + .4), (pi / 2, dy - .3), (pi / 2 - .3, dy + .4), (pi / 2 - .62, dy - .4))], .8, "blue", n=k.n(6, 3), up=V3(0, 0, 1), fold=0, tip=.5) for dy in (-1.2, .3, 1.8)[:k.n(3, 2)]]
    if q == 1: R = random.Random(1); [k.ball(.34, 4, 2, "icing", at=(4.05 * cos(a), y, 4.05 * sin(a))) for a, y in [(R.uniform(0, tau), R.uniform(2, 8)) for _ in range(14)]]
    return k
@thing("sonnenblumenoel", "glass", up=1)
def sonnenblumenoel(q): k = bottle(Kit(q), 4.0, 27, "honey", .36, "green"); label(k, 4.0, 5.6, 14.6, "cream", (0, 180)); return k.put(sunflower(q, 1), (0, 10.2, 3.9), rot(90), (.52, .22, .52))
@thing("sahne", "flat", up=1)
def sahne(q):
    k = bowl(Kit(q), 8.0, 7.5, "blue", "white", "cream", n=20); f = noise(2, .05); k.lathe([(7.0, 5.7), (6.2, 8.2), (4.4, 9.4), (4.0, 10.2), (2.4, 11.4), (1.8, 12.6), (0, 14.2)] if q == 1 else [(7, 5.7), (4.4, 9.6), (0, 14)], k.n(16, 8, 6), "cream", wob=lambda a, r, y: 1 + .07 * sin(a * 4 + y * 1.5) * min(1, r / 3))
    if q < 3: [k.rod([rot(28, 0, -38) @ rot(0, 60 * i) @ V3(2.3 * sin(pi * t) ** .8 * (1 if t < 1 else 1), 10 - 9.0 * sin(pi * t / 2 * 1.0), 0) + V3(3.8, 9.0, 1.2) for t in [x / 6 for x in range(7)]], .16 if q == 1 else .3, 3, "steel", caps=(False, False)) for i in range(k.n(6, 3))]; d = rot(28, 0, -38) @ V3(0, 1, 0); b = V3(3.8, 9.0, 1.2); k.rod([b + d * 9.6, b + d * 18.5], .75, k.n(6, 4), "wood2")
    return k

# ========================= MEALS =========================
def coin(q, r, t, slot, side=None, n=9, wob=None): return Kit(q).lathe([(r * .98, 0), (r, t * .6, side or slot), (r * .95, t, side or slot), (0, t, slot)] if q == 1 else [(r, 0), (r, t, side or slot), (0, t, slot)], Kit(q).n(n, 6, 4), slot, wob=wob)
def heap(k, fn, n, R, y, h, seed, tilt=22, size=(.92, 1.1)): return many(k, fn, dome(n, R, y, h, seed), tilt, size)
CHIVE = ("leaf", "leaf2", "leaf")
@thing("bratkartoffeln", "flat", up=1)
def bratkartoffeln(q):
    k = plate(Kit(q), 13.5, "china", "green"); f = lambda q, i: coin(q, 2.7, .9, ("cheddar", "baked", "cheese2")[i % 3], "baked2", 9, lambda a, r, y: 1 + .06 * sin(a * 2 + i)); heap(k, f, k.n(19, 10, 6), 7.4, 1.3, 4.2, 3, 32); sprinkle(k, k.n(16, 5, 0), ((-7, 7), (-7, 7)), 2, ("jam", "sausage"), .55, "cube"); return sprinkle(k, k.n(24, 5, 0), ((-7, 7), (-7, 7)), 9, CHIVE, .7, "chive")
@thing("kartoffelsalat", "flat", up=1)
def kartoffelsalat(q):
    k = bowl(Kit(q), 9.5, 8, "blue", "white", "cheese"); f = lambda q, i: coin(q, 2.5, .8, "cheese" if i % 4 else "white", "cheese2" if i % 4 else "radish", 9); heap(k, f, k.n(17, 9, 5), 6.9, 6.2, 3.6, 5, 28); sprinkle(k, k.n(8, 3, 0), ((-6, 6), (-6, 6)), 4, ("cucumber",), .8, "cube"); return sprinkle(k, k.n(26, 5, 0), ((-7, 7), (-7, 7)), 8, CHIVE, .7, "chive")
def soup(q, fill, body="china", band="china2", r=9.2, h=7.6): k = bowl(Kit(q), r, h, body, band, fill, n=20, lev=.80); q < 3 and spoon_(k, (3.4, h * .80 + .2, -1.5), (1, .62, -.45), 13); return k
def blob(k, y, r, slot, lobes=3, seed=0, h=.12): n = k.n(14, 7, 5); return k.lathe([(r, y + h * .3), (r * .8, y + h), (0, y + h * 1.3)], n, slot, wob=lambda a, rr, yy: 1 + .22 * sin(a * lobes + seed) + .08 * sin(a * (lobes + 2)))
@thing("gemuesesuppe", "flat", up=1)
def gemuesesuppe(q):
    k = soup(q, "soupV", "china", "leaf"); y = 6.15; R = random.Random(5)
    for i in range(k.n(8, 5, 4)): a = i * 2.4; r = 6.2 * math.sqrt((i + .6) / 9); k.put(coin(q, 1.55, .8, "carrot", "pumpkin2", 8), (r * cos(a), y - .1, r * sin(a)), rot(R.uniform(-14, 14), 0, R.uniform(-14, 14)))
    if q < 3: [k.ball(.85, 5, 3, "pea", at=(p[0], y + .25, p[1])) for p in [(6.0 * R.random() ** .5 * cos(a), 6.0 * R.random() ** .5 * sin(a)) for a in [j * 1.9 for j in range(k.n(9, 4))]]]; [k.slab((5.0 * cos(a), y + .4, 5.0 * sin(a)), (1.7, 1.5, 1.6), "cheese", 0, R=rot(12, a * 60, 9)) for a in (.4, 1.9, 3.4, 5.1)[:k.n(4, 2)]]; [small_leaf(k, (3.4 * cos(a), y + .3, 3.4 * sin(a)), a + 1, 3.0, 1.8, "leaf", .5) for a in (1.0, 3.0, 5.4)[:k.n(3, 1)]]
    return k
@thing("pilzsuppe", "flat", up=1)
def pilzsuppe(q):
    k = soup(q, "soupM", "clay", "cream"); y = 6.15; blob(k, y, 3.0, "cream", 3)
    for i, (x, z, a) in enumerate(((-3.8, 2.6, 20), (3.4, 3.8, -30), (-1.2, -4.8, 160), (-5.0, -2.2, 70), (.8, .6, 5))[:k.n(5, 3, 2)]): # slices of mushroom
        o = Kit(q); patch(o, [(-1.9, .2), (-.6, .1), (-.55, -1.7), (.55, -1.7), (.6, .1), (1.9, .2), (1.6, 1.3), (.7, 2.0), (-.7, 2.0), (-1.6, 1.3)], "gill", at=(0, .40, 0), R=rot(-90)); q == 1 and o.line([(-1.95, .44, -.2), (-1.6, .5, -1.35), (-.7, .54, -2.1), (.7, .54, -2.1), (1.6, .5, -1.35), (1.95, .44, -.2)], .5, "cap", up=V3(0, 1, 0)); k.put(o, (x, y, z), rot(4, a, -4), 1.15)
    return sprinkle(k, k.n(16, 4, 0), ((-6, 6), (-6, 6)), 2, CHIVE, .6)
@thing("tomatensuppe", "flat", up=1)
def tomatensuppe(q):
    k = soup(q, "soupR", "china", "red"); y = 6.2; q < 3 and k.line([V3((.6 + 3.9 * t) * cos(t * 11), y, (.6 + 3.9 * t) * sin(t * 11)) for t in [x / k.n(20, 8) for x in range(k.n(21, 9))]], .75, "cream", up=V3(0, 1, 0)); [small_leaf(k, (.3 * i, y + .2, .2), a, 3.6, 2.6, ("leaf", "leaf2", "leaf")[i], 1.3) for i, a in enumerate((.4, 2.4, 4.5))]; q == 1 and [k.slab((5.2 * cos(a), y + .4, 5.2 * sin(a)), (1.7, 1.4, 1.6), "crust2", .25, R=rot(10, a * 50, 8)) for a in (1.2, 1.9, 2.7, 5.4)]; return k
@thing("kuerbissuppe", "flat", up=1)
def kuerbissuppe(q):
    k = soup(q, "soupO", "leaf3", "cream"); y = 6.2; blob(k, y, 2.7, "cream", 3, 1, .3); sprinkle(k, k.n(22, 7, 0), ((-4.6, 4.6), (-4.6, 4.6)), 3, ("seedG", "leaf3"), .85); return k
@thing("suppe", "narrow", up=1)
def suppe(q): # a tureen, its lid leaning on it, a ladle in it
    k = Kit(q); o = (1.18, 1); n = k.n(22, 10, 7); r = 10.5; k.lathe([(0, 0), (5.6, 0), (5.4, 1.4), (r * .80, 4.2), (r * .98, 8.0), (r, 10.4), (r * 1.06, 11.2, "china2"), (r * .97, 11.4, "china2"), (r * .90, 9.2, "china"), (0, 9.2, "soupV")] if q == 1 else [(5.6, 0), (r * .80, 4.2), (r, 11, "china"), (r * .9, 9.2), (0, 9.2, "soupV")], n, "china", sq=o)
    for s_ in (-1, 1): k.rod([(s_ * 11.4, 9.4, -2.4), (s_ * 14.0, 9.8, -1.6), (s_ * 14.4, 9.8, 1.6), (s_ * 11.4, 9.4, 2.4)], .8, k.n(6, 4, 3), "china2", n=k.n(7, 4, 3))
    if q == 1: k.lathe([(r * .995, 5.8), (r * 1.012, 7.0)], n, "china2", sq=o)
    y = 9.3; [k.put(coin(q, 1.7, .8, "carrot", "pumpkin2", 8), (6.0 * cos(a), y, 6.0 * sin(a)), rot(9, 0, 8)) for a in (.5, 1.7, 2.6, 3.6, 5.2)[:k.n(5, 4, 3)]]; q < 3 and [small_leaf(k, (3.0 * cos(a), y + .2, 3.0 * sin(a)), a, 3.6, 2.2, "leaf", .5) for a in (1, 2.8, 4.9)]; q == 1 and [k.ball(.8, 5, 3, "pea", at=(8 * cos(a), y + .2, 6.8 * sin(a))) for a in (1.1, 2.1, 3.1, 4.4, .1)]
    k.rod([(3.0, 9.6, -1.5), (4.8, 13.0, -3.0), (9.6, 20.0, -5.4), (10.4, 21.4, -5.6), (11.8, 21.0, -5.8)], .5, k.n(5, 3, 3), "steel", n=k.n(8, 4, 3), flat=.7); q < 3 and k.lathe([(0, 8.9), (2.2, 9.6), (2.7, 10.6), (2.4, 10.6), (0, 9.8, "soupV")], k.n(10, 6), "steel", at=(2.2, 0, -.8)); k.hand, k.hand2 = V3(-7.2, .9, -2), V3(7.2, .9, -2); return k
@thing("grillmais", "flat", up=1)
def grillmais(q):
    k = plate(Kit(q), 13.5, "china", "yellow")
    for i, z in enumerate((-3.0, 3.0)): c = corncob(q, i, 16.5, False, lambda u, v: "baked2" if int(v * 13 + .1) in (2, 3, 8, 9) and (int(u * 12) * 5 + int(v * 13)) % 3 else "corn", True); [c.rod([(0, y, 0), (0, y + d * 4.2, 0)], .5, k.n(5, 3, 3), "wood2") for y, d in ((.5, -1), (16.0, 1))]; k.put(c, (8.4, 3.6, z), rot(0, -7 + 14 * i) @ rot(0, 0, 90), 1.05)
    k.slab((.5, 6.3, -2.4), (2.6, 1.3, 2.2), "cheese", 0, R=rot(-8, 20)); return sprinkle(k, k.n(22, 6, 0), ((-8, 8), (-5, 5)), 4, CHIVE, .65)
def cabbage_roll(q, i=0, l=12.0, cut=False):
    """Cabbage leaves wound round minced meat, along x. cut: the end at +x is cut off and shows the filling."""
    k = Kit(q); f = noise(i + 3, .04); nu, nv = k.n(13, 7, 5), k.n(7, 4, 3); top = .70 if cut else 1.0
    def P(u, v): t = v * top; a = math.radians(35) + tau * u; e = sin(pi * min(1, max(0, t))) ** .42; r = 3.0 * e * (1 + .17 * u) * f(V3(cos(a), t * 3, sin(a))) * (1 + (.03 * cos(t * 38) if q == 1 else 0) * u); return V3(-l / 2 * cos(pi * t) * (1 if t < .5 else .98), r * cos(a) * .98, r * sin(a) * 1.02)
    k.grid(P, nu, nv, "leafc", lambda u, v: 1.02 if int(v * nv) % 2 else .98); k.grid(lambda u, v: lerp(P(0, v), P(1, v), u), 1, nv, "leafc2")
    if q == 1: [k.line([P(u0 + du * j / 4, .5 * top + s_ * .30 * j / 4) * 1.025 for j in range(5)], .30, "leafc2", up=P(u0, .5) * V3(0, 1, 1)) for u0, du in ((.86, -.10), (.62, -.12)) for s_ in (-1, 1)]
    if q == 1: k.grid(lambda s_, t: P(.90 + (2 * s_ - 1) * (.075 + .03 * sin(t * 11 + i)) * sin(pi * t) ** .5, .22 + (.52 if cut else .40) * t) * V3(1, 1.03, 1.03), 4, 5, "gravy")
    if cut: O = [(-P(j / nu, 1)[2], P(j / nu, 1)[1]) for j in range(nu)]; k.put(bread(q, O, .15, "leafc2", "meat", .80), (P(0, 1)[0], 0, 0), rot(0, 90)); k.cutline = O
    return k
@thing("kohlroulade", "flat", up=1)
def kohlroulade(q): # two rolls in gravy, one of them cut open, potatoes
    k = plate(Kit(q), 13.5, "china", "china2"); k.lathe([(9.4, 1.15), (8.8, 1.45), (0, 1.5)], k.n(20, 8, 6), "gravy", wob=lambda a, r, y: 1 + .07 * sin(a * 3) + .05 * sin(a * 5 + 1)); a = cabbage_roll(q, 0, 13); b = cabbage_roll(q, 1, 13, True)
    for x in k.n((-2.6, 2.6), (0,), ()): a.rod([V3(x + .3 * sin(b_), 3.42 * cos(b_), 3.42 * sin(b_)) for b_ in [tau * j / k.n(9, 6) for j in range(k.n(10, 7))]], .24, 3, "string", caps=(False, False))
    k.put(a, (-.6, 4.2, -4.0), rot(0, -20)); k.put(b, (-1.8, 4.1, 3.0), rot(0, -28)); q < 3 and k.put(bread(q, b.cutline, 1.5, "leafc", "meat", .80), (6.4, 3.0, 5.4), rot(0, 62) @ rot(-52))
    [k.ball((2.3, 1.8, 1.9), k.n(9, 5, 4), k.n(6, 3, 3), "eggY2", at=p) for p in ((8.6, 2.9, -1.4), (7.4, 2.9, -5.6), (9.6, 2.7, 2.0))[:k.n(3, 3, 2)]]; return sprinkle(k, k.n(16, 5, 0), ((-8, 10), (-7, 7)), 5, CHIVE, .6)
def fritter(q, i=0, r=5.4):
    k = Kit(q); wob = lambda a, rr, y: 1 + .06 * sin(a * 3 + i) + (.05 * sin(a * 9 + i * 2) if q == 1 else 0); k.lathe([(r * .93, 0), (r, .6), (r * .9, 1.15, "baked2"), (r * .62, 1.35, "baked"), (0, 1.25, "baked")] if q == 1 else [(r, 0), (r * .95, 1.2, "baked2"), (0, 1.3, "baked")], k.n(18, 8, 6), "baked2", wob=wob); q == 1 and [k.line([V3(c * cos(a) - .9 * cos(b), 1.42, c * sin(a) - .9 * sin(b)), V3(c * cos(a), 1.6, c * sin(a)), V3(c * cos(a) + .9 * cos(b), 1.42, c * sin(a) + .9 * sin(b))], .42, "cheddar" if j % 2 else "baked2", up=V3(0, 1, 0)) for j, (a, b, c) in enumerate([(j * 2.4, j * 1.7 + i, r * .8 * math.sqrt((j + .5) / 12)) for j in range(12)])]; return k
@thing("kartoffelpuffer", "flat", up=1)
def kartoffelpuffer(q):
    k = plate(Kit(q), 13.5, "china", "blue"); [k.put(fritter(q, i), (x, y, z), rot(a, i * 70, b)) for i, (x, y, z, a, b) in enumerate(((-4.6, 1.2, 2.6, 0, 0), (-3.4, 2.4, -3.0, 4, -6), (-3.8, 3.6, .4, -5, -8)))]; k.put(bowl(Kit(q), 4.6, 3.8, "china", "blue", "applef", n=12), (6.0, 1.2, 1.0)); k.lathe([(3.7, 4.0), (2.4, 4.9), (0, 5.4)], k.n(10, 6, 4), "applef", at=(6.0, 0, 1.0)); q < 3 and small_leaf(k, (6.0, 5.3, 1.0), 2.4, 2.8, 1.8, "leaf2", .7); return k
def pan(k, r=9.5, h=4.6, slot="iron", fill="cheese2"): # a small serving pan with two ears
    n = k.n(26, 9, 7); k.lathe([(0, 0), (r * .82, 0), (r * .97, h * .8), (r, h), (r * .94, h), (r * .88, h * .7), (0, h * .7, fill)] if k.q == 1 else [(r * .82, 0), (r, h), (r * .92, h * .75), (0, h * .75, fill)], n, slot); [k.rod([(s_ * r * .92, h * .8, -2.4), (s_ * (r + 2.6), h * .95, -1.6), (s_ * (r + 2.6), h * .95, 1.6), (s_ * r * .92, h * .8, 2.4)], .55, k.n(5, 3, 3), slot, n=k.n(7, 4, 3)) for s_ in (-1, 1)]; k.hand = V3(0, 0, 0); return k
@thing("kaesespaetzle", "flat", up=1)
def kaesespaetzle(q):
    k = pan(Kit(q)); k.lathe([(8.2, 3.6), (6.6, 5.4), (3.4, 6.8), (0, 7.2)], k.n(14, 8, 6), "cheddar", .93); noodles(k, (0, 4, 0), k.n(37, 11, 3), 7.8, ("cheese2", "vanilla", "cheddar", "cheese2", "eggY2"), 3, .52)
    if q < 3: R = random.Random(4); [k.rod([V3(x + 1.4 * cos(b) , 7.4 + .3 * sin(b * 2 + i), z + 1.2 * sin(b)) for b in [tau * j / 6 for j in range(k.n(6, 5))]], .30, 3, "baked2") for i, (x, z) in enumerate(((0, 0), (1.8, 1.0), (-1.4, 1.5), (.4, -1.7), (-2.0, -.6))[:k.n(5, 3)])]
    return sprinkle(k, k.n(22, 5, 0), ((-6, 6), (-6, 6)), 7, CHIVE, .65, "chive")
@thing("kuerbisauflauf", "front", up=1)
def kuerbisauflauf(q): # a gratin: pumpkin slices like roof tiles under browned cheese
    k = Kit(q); n = k.n(28, 12, 8); sq = lambda a, r, y: (abs(cos(a)) ** 6 + abs(sin(a)) ** 6) ** (-1 / 6); o = (1.45, 1); r = 10.4; k.lathe([(0, 0), (r * .88, 0), (r * .92, .8), (r * .98, 5.6), (r * 1.03, 6.4, "cream"), (r * .96, 6.6, "cream"), (r * .92, 5.4, "blue")] if q == 1 else [(r * .9, 0), (r * 1.02, 6.4), (r * .92, 5.6, "cream")], n, "blue", sq=o, wob=sq); [k.rod([(s_ * 14.8, 5.6, -4), (s_ * 17.8, 5.9, -3), (s_ * 17.8, 5.9, 3), (s_ * 14.8, 5.6, 4)], .8, k.n(5, 3, 3), "blue", n=k.n(7, 4, 3)) for s_ in (-1, 1)]
    f = noise(5, .5, 2.2); nx, nz = k.n(10, 5, 3), k.n(7, 3, 2); k.grid(lambda u, v: V3((2 * u - 1) * 14.0 * (1 - .10 * abs(2 * v - 1) ** 6), 4.9 + (1.4 * (1 - (2 * u - 1) ** 6) * (1 - (2 * v - 1) ** 6)) + (1.1 * (f(V3(3 * u, 0, 2 * v)) - 1) if 0 < u < 1 and 0 < v < 1 else 0), (2 * v - 1) * 9.7 * (1 - .10 * abs(2 * u - 1) ** 6)), nx, nz, lambda u, v: "cheddar" if f(V3(9 * u, 1, 7 * v)) < 1.12 else "baked")
    R = random.Random(4); m, t = k.n(3, 2, 2), k.n(6, 5, 3)
    for j in range(m):
        for i in range(t):
            x, z = -10.6 + 21.6 * i / (t - 1), (j - (m - 1) / 2) * k.n(5.9, 8.4); a = R.uniform(-9, 9); s_ = Kit(q); O = disc(k.n(3.5, 4.4, 5), k.n(9, 6, 5)); V = [[s_.vert(V3(px * g, y, pz * g), "root") for px, pz in O] for g, y in ((1, 0), (.97, .85))]
            for p0, p1 in zip(V, V[1:]): [s_.face((p0[c], p0[(c + 1) % len(O)], p1[(c + 1) % len(O)], p1[c]), "pumpkin2") for c in range(len(O))]
            s_.face(V[-1], "pumpkin", 1.0 + .05 * (i % 2)); k.put(s_, (x, 6.6 - .5 * abs(2 * i / (t - 1) - 1), z), rot(0, a) @ rot(R.uniform(-4, 4), 0, 24))
    for i, (x, z) in enumerate([(-9, 2.6), (-3.4, -3.0), (3.0, 3.0), (8.6, -2.4), (-12, -4), (.2, -6.6), (9.4, 5.6), (-6.5, 6.6)][:k.n(8, 3, 0)]): w = noise(i + 2, .20, 1.2); k.ball((2.6, .62, 2.0), k.n(9, 6), k.n(4, 3), ("cheese2", "cheddar", "baked")[i % 3], at=(x, 7.65, z), wob=w)
    sprinkle(k, k.n(22, 6, 0), ((-12, 12), (-8, 8)), 4, ("leaf", "seedG", "leaf2"), .7); k.hand, k.hand2 = V3(-10.4, 0, -4), V3(10.4, 0, -4); return k
def tray_(k, slot="wood", n=22):
    """An oval tray with brass handles; things stand on it at y = 1."""
    n = k.n(n, 10, 8); sq = lambda a, r, y: (abs(cos(a)) ** 4 + abs(sin(a)) ** 4) ** -.25; k.lathe([(0, 0), (19.5, 0), (20.6, .8), (21.8, 3.2), (21.2, 3.5), (20.0, 1.4), (19.2, 1.0), (0, 1.0)] if k.q == 1 else [(0, 0), (19.5, 0), (21.8, 3.4), (19.5, .9), (0, .9)], n, slot, sq=(1.0, .68), wob=sq).tex("box", 0, only=(slot,))
    for s_ in (-1, 1): k.rod([(s_ * 21.0, 2.8, -4.5), (s_ * 22.6, 5.4, -3.6), (s_ * 23.2, 6.0, 0), (s_ * 22.6, 5.4, 3.6), (s_ * 21.0, 2.8, 4.5)], .62, k.n(6, 3, 3), "brass", n=k.n(8, 4, 3), caps=(False, False))
    k.hand, k.hand2 = V3(-10.5, 0, -8), V3(10.5, 0, -8); return k
@thing("tray", "front", up=1)
def tray(q):
    k = tray_(Kit(q), n=24)
    for x, z, a, f in ((-10.5, 4.5, 40, None), (10.5, 3.6, 150, "crema"), (.3, -5.2, 250, None)): k.put(cup(q, "coffee", f, n=11), (x, 1.0, z), rot(0, a), .86)
    return k
def schnitzel(q, r=5.0): k = Kit(q); f = noise(5, .10, 1.2); k.ball((r * 1.25, 1.0, r * .85), k.n(12, 7, 5), k.n(4, 3, 3), "schnitzel", wob=f); return k
@thing("tagesmenue", "front", up=1)
def tagesmenue(q):
    k = tray_(Kit(q), "wood3"); p = plate(Kit(q), 9.6, "china", "china2", 14); p.put(schnitzel(q, 4.2), (-1.8, 2.1, 1.0), rot(4, 20, -6)); p.put(round_slice(q, 1.7, "lemon", "lemonade"), (-1.6, 3.3, 1.4), rot(8, 0, 6)); [p.ball((1.6, 1.3, 1.4), k.n(7, 5, 4), k.n(4, 3, 2), "cheese2", at=(4.6 * cos(a), 2.0, 4.6 * sin(a))) for a in (-.1, .75, -.9)]; q < 3 and [p.ball(.75, 5, 3, "pea", at=(-2.6 + 1.3 * (i % 5) - .4 * (i // 5), 1.7 + .5 * (i > 4), -3.9 + 1.0 * (i // 5))) for i in range(k.n(9, 4))]; k.put(p, (-6.6, 1.0, 1.6)); b = bowl(Kit(q), 5.2, 4.6, "china", "china2", "soupR", n=12); q < 3 and [small_leaf(b, (0, 3.7, 0), a, 2.0, 1.4, "leaf2", .4) for a in (.5, 3.4)]; k.put(b, (9.0, 1.0, 4.2)); k.put(glass(Kit(q), "juiceA", 2.7, 8.6, n=10), (9.4, 1.0, -6.4)); q < 3 and [k.rod([(2.6 + i * .001, 1.6, -6.5 + i * 1.5), (2.6, 1.7, 2.0 + i * 1.5)], .32, k.n(4, 3), "steel", flat=.5) for i in (0,)]; return k
def croissant(q):
    k = Kit(q); m = k.n(19, 8, 5); P = [(5.6 * cos(a), .0, 4.8 * sin(a) - 1.6) for a in [math.radians(-14 + 208 * i / 12) for i in range(13)]]; k.rod(P, lambda t: (.55 + 2.0 * sin(pi * t) ** .8) * (1 + (.12 * (-1) ** round(t * (m - 1)) if q == 1 else 0)), k.n(7, 5, 4), "baked", n=m, flat=.85); q == 1 and k.__setattr__("a", [("crust" if (j // 7) % 2 else "baked", t, r) for j, (sl, t, r) in enumerate(k.a)]); return k
@thing("fruehstueck", "front", up=1)
def fruehstueck(q):
    k = tray_(Kit(q), "wood2"); p = plate(Kit(q), 8.4, "china", "yellow", 14); p.put(croissant(q), (0, 2.6, .6), rot(0, 14)); k.put(p, (-8.4, 1.0, 2.6)); k.put(cup(q, "coffee", None, "china", "yellow", n=10), (8.6, 1.0, 5.4), rot(0, -30), .88)
    e = Kit(q).lathe([(2.0, 0), (1.9, .4), (.7, 1.0), (.8, 1.8), (2.1, 3.2), (2.2, 4.2), (0, 3.6)] if q == 1 else [(2, 0), (.7, 1), (2.2, 4.2)], k.n(10, 6, 4), "blue"); e.ball((2.1, 2.7, 2.1), k.n(9, 5, 4), k.n(5, 4, 3), "egg", at=(0, 5.2, 0)); k.put(e, (3.2, 1.0, -4.8)); j = Kit(q).lathe([(0, 0), (2.4, 0), (2.5, 3.6), (2.0, 4.2)], k.n(10, 6, 5), "jam"); m = k.n(12, 7, 5); j.lathe([(3.3, 3.9, "napkin2"), (2.2, 4.4, "napkin"), (2.1, 5.2, "napkin"), (0, 5.4, "napkin")], m, "napkin", wob=lambda a, r, y: 1 + (.08 * cos(a * 6) if r > 3 else 0)); k.put(j, (11.4, 1.0, -4.8)); return k
def wedge(q, layers, side, top, r=10, h=5.4, ang=42):
    """A piece of cake, its point at the origin, its back towards +z."""
    k = Kit(q); m = k.n(4, 2, 1); A = [math.radians(90 - ang / 2 + ang * i / m) for i in range(m + 1)]; O = [(0, 0)] + [(r * cos(a), r * sin(a)) for a in A]; T = sum(t for _, t in layers); y = 0
    for sl, t in layers:
        y1 = y + h * t / T
        for i in range(len(O)): a, b = O[i], O[(i + 1) % len(O)]; k.face([k.vert(V3(p[0], yy, p[1]), "root") for p, yy in ((a, y), (b, y), (b, y1), (a, y1))], side if 0 < i < len(O) - 1 else sl)
        y = y1
    k.face([k.vert(V3(x, h, z), "root") for x, z in O], top); return k
@thing("kuchenteller", "flat", up=1)
def kuchenteller(q):
    k = plate(Kit(q), 13.5, "china", "pink"); W3 = [([("sponge2", 2), ("cream", 1), ("sponge2", 2), ("cream", 1)], "icing", "icing"), ([("sponge", 2), ("cream", 1), ("sponge", 1.5), ("jam", .6)], "sponge", "jam"), ([("baked2", .8), ("cheese", 4.6)], "baked", "vanilla")]
    for i, (l, sd, tp) in enumerate(W3):
        a = 15 + i * 120; o = wedge(q, l, sd, tp, 9.0, (6.4, 4.8, 5.2)[i], 50)
        if i == 0: o.put(rosette(q, "cream", 1.0), (0, 6.3, 6.4)); o.ball(1.15, k.n(7, 4, 4), k.n(4, 3, 2), "cherry", at=(0, 8.9, 6.4))
        elif i == 1: [o.put(half_berry(q, 1.7), (x, 4.7, z)) for x, z in ((-2.0, 6.6), (2.0, 6.6), (0, 3.6))]
        else: q < 3 and [o.ball(1.0, k.n(6, 4), k.n(4, 3), "berry", at=(x, 5.9, z)) for x, z in ((-.9, 6), (1.0, 6.2), (0, 7.4))]; q < 3 and small_leaf(o, (0, 5.6, 5.2), 4.4, 3, 1.9, "leaf2", .8)
        c = V3(sin(math.radians(a)), 0, cos(math.radians(a))); k.put(o, c * 1.6 + V3(0, 1.0, 0), rot(0, a))
    return k
def egg_half(q): return Kit(q).lathe([(1.6, 0, "egg2"), (2.3, 1.1, "egg2"), (1.25, 1.2, "feta"), (1.15, 1.32, "yolk"), (0, 1.6, "yolk")] if q == 1 else [(2, 0), (2.3, 1.1, "egg2"), (1.2, 1.2, "feta"), (0, 1.6, "yolk")], Kit(q).n(11, 6, 4), "egg2", sq=(1.25, 1))
def greens(k, n, r, y, seed=1, slots=("salad", "leaf2", "leaf"), size=6.0):
    """Salad leaves lying in a circle, wavy at the edge."""
    for i in range(n):
        a = tau * i / n + seed; d, s_ = V3(cos(a), 0, sin(a)), V3(-sin(a), 0, cos(a)); w = size * .95
        k.grid(lambda u, v: d * (r * .15 + size * 1.25 * v) + V3(0, y + 1.7 * sin(pi * min(1, v * .85)) + (.5 * sin(u * 13 + i) * v if q_(k) else 0) + .8 * (2 * u - 1) ** 2 * v, 0) + s_ * (u - .5) * w * sin(pi * min(1, .16 + v * .68)), k.n(4, 2, 1), k.n(3, 2, 1), slots[i % len(slots)], 1 + .06 * (i % 3 - 1))
    return k
@thing("salatteller", "flat", up=1)
def salatteller(q):
    k = plate(Kit(q), 13.8, "china", "leaf2"); greens(k, k.n(8, 6, 5), 2, 1.5, 1, size=7.4); greens(k, k.n(5, 3, 0), 1, 2.8, .4, ("salad", "leaf2"), 5.4)
    [k.put(egg_half(q), (5.4 * cos(a), 3.8, 5.4 * sin(a)), rot(12 * sin(a), 40 + i * 70, -12 * cos(a)), 1.12) for i, a in enumerate((1.1, 3.4, 5.2))]; [k.put(Kit(q).ball((1.9, 1.8, 1.9), k.n(8, 5, 4), k.n(5, 3, 3), "tomato"), (4.8 * cos(a), 4.2, 4.8 * sin(a))) for a in (0, 2.2, 4.3)]; q < 3 and [k.put(coin(q, 2.0, .5, "cucumber", "leaf", 9), (2.4 * cos(a), 5.0, 2.4 * sin(a)), rot(16 * sin(a * 2), 0, 14 * cos(a))) for a in (.7, 2.7, 4.8)[:k.n(3, 2)]]; return k
@thing("ruehrei", "flat", up=1)
def ruehrei(q): # soft folds of scrambled egg, chives, toast, tomato
    k = plate(Kit(q), 13.5, "china", "yellow"); f = noise(4, .5, 1.5); g = noise(9, .5, 2.6)
    def P(u, v): a = tau * u; r = (1 - v); e = 1 + .13 * sin(a * 3 + 1) + .07 * sin(a * 5) + (.05 * sin(a * 9) if q == 1 else 0); x, z = 7.4 * r * e * cos(a), 6.4 * r * e * sin(a); s_ = abs(f(V3(x / 4, 0, z / 4)) - 1) * 2.6 + abs(g(V3(x / 4, 1, z / 4)) - 1) * 1.6; return V3(x, .1 + 3.6 * (1 - r * r) ** .55 * (.62 + .55 * min(1.1, s_)), z)
    s_ = Kit(q); s_.grid(P, k.n(24, 10, 7), k.n(7, 3, 2), lambda u, v: "eggY2" if f(P(u, v) / 3.4) > 1.03 else "eggY", lambda u, v: .97 + .06 * g(P(u, v) / 3), wrap=True, poles=(False, True))
    for i, (x, y, z, a) in enumerate(((-3.0, 2.9, 1.4, 20), (.9, 3.4, .4, 100), (3.4, 2.4, 2.4, 160), (-.8, 2.7, 3.6, 60), (.2, 3.0, -2.8, 200), (-4.4, 1.9, -1.8, 300), (4.2, 2.0, -1.2, 250))[:k.n(7, 3, 0)]): # folded curds
        s_.grid(lambda u, v: V3((2 * v - 1) * 2.3, 1.05 * sin(pi * u) ** .7 * (1 - .5 * (2 * v - 1) ** 4) + .35 * sin(v * 9 + i), (2.4 * u - 1.2 + .5 * sin(v * 5 + i)) * (1 - .45 * (2 * v - 1) ** 2)) @ rot(0, a).T + V3(x, y, z), k.n(5, 3), k.n(6, 3), "eggY2" if i % 2 else "eggY", lambda u, v: 1.03 if .3 < u < .7 else .97)
    k.put(s_, (-2.0, 1.2, 1.4)); sprinkle(k, k.n(26, 6, 0), ((-7.5, 4), (-4, 7)), 5, CHIVE, .65, "chive")
    for i, a in enumerate((-48, -20)): k.put(slice_(q, 8.4, 8.0, 1.3, "crust", "crumb"), (4.6 + i * 2.0, 2.0 + .7 * i, -5.6 + 2.6 * i), rot(0, a) @ rot(-66))
    k.put(Kit(q).ball(1.9, k.n(9, 5, 4), k.n(6, 3, 3), "tomato"), (7.9, 2.7, 4.4)); k.put(Kit(q).ball(1.8, k.n(9, 5, 4), k.n(6, 3, 3), "tomato"), (5.0, 2.7, 7.6)); return k
@thing("pfannkuchen", "flat", up=1)
def pfannkuchen(q):
    k = plate(Kit(q), 13.5, "china", "red"); y = 1.1
    for i in range(k.n(5, 4, 3)): h = 1.25 * k.n(5, 5, 5) / k.n(5, 4, 3); k.lathe([(8.0, y), (8.5, y + h * .4), (8.2, y + h * .85, "vanilla"), (7.2, y + h, "baked")] + ([(0, y + h, "baked")] if i == k.n(5, 4, 3) - 1 else []), k.n(18, 9, 7), "crust2", at=(.35 * cos(i * 2.2), 0, .35 * sin(i * 2.2)), wob=lambda a, r, yy: 1 + .015 * sin(a * 3 + i)); y += h
    k.lathe([(8.5, y - 2.8), (8.7, y - 1.2), (7.9, y + .15), (5.0, y + .25), (0, y + .28)] if q < 3 else [(6, y + .1), (0, y + .25)], k.n(20, 9, 6), "honey", wob=lambda a, r, yy: (1 if yy > y else 1) * (.80 + .20 * max(0, sin(a * 3 + 1)) ** .5 if yy > y - .5 else (.86 + .14 * (max(0, sin(a * 3 + 1)) > .5)))); k.slab((-.4, y + .9, .3), (3.0, 1.5, 2.8), "cheese", 0, R=rot(0, 25)); R = random.Random(2)
    for i in range(k.n(7, 4, 0)): a = i * 2.4; r = 5.2 * math.sqrt((i + 1.4) / 8); k.ball(1.05, k.n(6, 4), k.n(4, 3), "berry" if i % 2 else "straw1", at=(r * cos(a), y + 1.1, r * sin(a)))
    q < 3 and small_leaf(k, (1.4, y + 1.2, -1.4), 5.2, 3.2, 2, "leaf2", .8); return k
@thing("waffel", "flat", up=1)
def waffel(q): # five hearts in a ring, raised ribs, cream and cherries
    k = plate(Kit(q), 13.5, "china", "red"); H = [(.35, .3), (2.5, 3.2), (4.35, 6.0), (4.9, 8.2), (4.3, 10.0), (2.9, 10.9), (1.3, 10.6), (0, 9.2)]; H = H + [(-x, z) for x, z in H[-2::-1]]
    for i in range(5):
        o = Kit(q); o.shape(H if q == 1 else [H[j] for j in (0, 2, 4, 7, 10, 12)], 1.1, "baked2", side="baked", bev=0)
        if q == 1: o.rod([V3(x * .93, 1.15, z * .97 + .1) for x, z in H + H[:1]], .62, 4, "baked", up=V3(0, 1, 0), caps=(False, False))
        inside = lambda z: max(.6, 4.3 * min(1, z / 6.2) ** .9 if z < 7 else 4.3 * math.sqrt(max(.03, 1 - ((z - 7) / 4.2) ** 2)))
        if q < 3: [o.rod([V3(*a), V3(*b)], k.n(.42, .55), 3, "baked", 1.03, up=V3(0, 1, 0), caps=(False, False)) for a, b in ([((-inside(z), 1.2, z), (inside(z), 1.2, z)) for z in k.n((2.6, 4.5, 6.4, 8.3), (4.0, 6.6))] + [((x, 1.2, 1.0 + abs(x) * 1.4), (x, 1.2, 10.0 - (.0 if x else 1.0) - .12 * abs(x))) for x in k.n((-2.3, 0, 2.3), (0,))])]
        k.put(o, (0, 1.35 + .2 * sin(i * 2.5), 0), rot(3, 72 * i, 0), 1.03)
    k.put(rosette(q, "cream", 1.7), (0, 2.6, 0)); [k.ball(1.2, k.n(8, 4, 4), k.n(5, 3, 2), "cherry", at=(2.5 * cos(a), 3.6, 2.5 * sin(a))) for a in (.5, 2.6, 4.7)]; return sprinkle(k, k.n(36, 0, 0), ((-9.5, 9.5), (-9.5, 9.5)), 4, ("icing",), .42)
def bun(k, y, r=6.4, seeds=True):
    k.lathe([(r * .96, y), (r * 1.02, y + 1.0), (r * .95, y + 2.6), (r * .72, y + 4.2), (r * .38, y + 5.1), (0, y + 5.35)] if q_(k) else [(r, y), (r * .95, y + 2.6), (0, y + 5.3)], k.n(16, 8, 6), "baked", wob=lambda a, rr, yy: 1); return sprinkle(k, k.n(24, 5, 0), ((-r * .8, r * .8), (-r * .8, r * .8)), 3, ("seed",), .42) if seeds else k
@thing("gemueseburger", "flat", up=1)
def gemueseburger(q):
    k = plate(Kit(q), 11, "wood2", "wood", 16); r = 6.4; k.lathe([(r * .9, 1.0), (r * .99, 1.6), (r * .97, 2.8), (0, 2.8, "crumb")], k.n(16, 8, 6), "baked"); n = k.n(22, 9, 7); k.lathe([(r * .8, 2.8), (r * 1.18, 3.1), (r * .9, 3.6)], n, "leaf2", wob=lambda a, rr, y: 1 + (.07 * sin(a * 9) if q == 1 else 0)); k.lathe([(r * .95, 3.3), (r * 1.04, 4.1), (r * .95, 5.0), (0, 5.0)], k.n(14, 8, 6), "patty", wob=lambda a, rr, y: 1 + .03 * sin(a * 5)); s_ = r * 1.02
    k.grid(lambda u, v: V3((2 * u - 1) * s_, 5.25 - 2.0 * max(0, abs(2 * u - 1) + abs(2 * v - 1) - 1.25) ** 1.3 * 1.4, (2 * v - 1) * s_), k.n(6, 2, 2), k.n(6, 2, 2), "cheddar"); q < 3 and [k.put(coin(q, 3.1, .7, "tomato", "red", 10), (2.7 * cos(a), 5.3, 2.7 * sin(a)), rot(3 * sin(a), 0, -3 * cos(a))) for a in (.6, 2.7, 4.8)]; o = bun(Kit(q), 0, r); k.put(o, (0, 5.9, 0), rot(3, 0, -3)); q < 3 and [patch(k, [(x, y) for x, y in ((-.35, 0), (.35, 0), (.25, 0))], "wood", at=(0, 0, 0))] and None; q == 1 and k.rod([(0, 10, 0), (0, 15.5, 0)], .22, 4, "wood2"); q < 3 and k.ball(.8, 5, 3, "olive", at=(0, 13.6, 0)); return k
@thing("salatbroetchen", "flat", up=1)
def salatbroetchen(q):
    k = plate(Kit(q), 11.5, "china", "leaf2", 16); b = loaf(q, 19, 8.4, 9, "baked", "crust2", 3, .02, 0, nu=12, nv=7); T = Kit(q); T.put(b); T.v = [V3(p[0], max(p[1], 3.2), p[2]) for p in T.v]; b.v = [V3(p[0], min(p[1], 2.6), p[2]) for p in b.v]; b.tint(lambda c, a, t: ("crumb", 1) if c[1] > 2.59 else (a, t)); T.tint(lambda c, a, t: ("crumb", 1) if c[1] < 3.21 else (a, t)); o = Kit(q); o.put(b)
    o.grid(lambda u, v: V3((2 * u - 1) * 8.6, 3.0 + (.55 * sin(u * 40) * abs(2 * v - 1) if q == 1 else 0), (2 * v - 1) * (5.0 + (.5 * sin(u * 29 + v * 3) if q == 1 else 0)) * (1 - .4 * abs(2 * u - 1) ** 4)), k.n(14, 5, 3), 2, "leaf2"); [o.put(coin(q, 2.5, .7, ("tomato", "feta")[i % 2], ("red", "egg2")[i % 2], 10), (-6.2 + 4.1 * i, 3.4, 2.5), rot(10, 0, 0)) for i in range(4)]; q < 3 and [o.put(coin(q, 1.1, .2, "yolk", None, 7), (-2.1 + 8.2 * i, 4.15, 2.6), rot(10)) for i in range(2)]; [o.put(coin(q, 2.4, .6, "cucumber", "leaf", 10), (-4.2 + 4.1 * i, 3.5, -2.3), rot(-10, 0, 0)) for i in range(3)]; o.put(T, (0, 1.3, -1.2), rot(-13)); sl = [V3(x, 9.05 - .012 * x * x, z) for x, z in ((-5, -2.0), (-1.7, -1.6), (1.7, -1.4), (5, -1.1))]; k.put(o, (0, 1.0, 0), rot(0, 16)); return sprinkle(k, k.n(22, 0, 0), ((-7, 7), (-3.4, 1)), 3, ("seed", "seedB"), .42)
@thing("krautsalat", "flat", up=1)
def krautsalat(q): k = bowl(Kit(q), 9.2, 7.4, "clay", "cream", "cabbage"); k.lathe([(8.0, 5.6), (6.0, 7.8), (3.0, 9.2), (0, 9.6)], k.n(14, 8, 6), "cabbage2", .92); noodles(k, (0, 6, 0), k.n(43, 13, 4), 7.6, ("cabbage", "redcab", "salad", "cabbage", "leafc2", "carrot"), 2, .44); return sprinkle(k, k.n(12, 3, 0), ((-5, 5), (-5, 5)), 4, CHIVE, .7)
@thing("muesli", "flat", up=1)
def muesli(q):
    k = soup(q, "milk", "berry2", "white", 9.0, 7.6); y = 6.1; R = random.Random(3); K = Kit(q)
    for i in range(k.n(28, 12, 5)): a = i * 2.4; r = 6.8 * math.sqrt((i + .5) / 28) if q == 1 else 6.4 * math.sqrt((i + .5) / k.n(34, 12, 5)); K.put(coin(q, k.n(1.05, 1.6, 2.2), .35, ("oat", "wheat", "oat", "baked")[i % 4], None, 6), (r * cos(a), y + R.uniform(0, .5), r * sin(a)), rot(R.uniform(-26, 26), 0, R.uniform(-26, 26)))
    k.put(K); [k.put(half_berry(q, 1.6), (4.0 * cos(a), y + .4, 4.0 * sin(a)), rot(20 * sin(a), 0, -20 * cos(a))) for a in (.9, 2.3, 3.8)]; [k.ball(1.0, k.n(6, 4, 4), k.n(4, 3, 2), "berry", at=(r * cos(a), y + .8, r * sin(a))) for a, r in ((0, 1.2), (1.7, 1.6), (3.0, 5.6), (4.7, 3.4), (5.4, 5.0), (1.6, 6.0))[:k.n(6, 4, 2)]]; q < 3 and small_leaf(k, (0, y + .9, .4), 2.2, 3, 2, "leaf2", 1); return k

# ========================= GOODS =========================
def pack(k, slot="wrap", stripe="blue", w=15.5, d=10, h=23):
    """A paper sack of flour: soft edges, a broad stripe, the top folded over and closed."""
    f = noise(3, .022, 1.5); n = k.n(20, 8, 6); r = w / 2; sq = lambda a, rr, y: (abs(cos(a)) ** 6 + abs(sin(a)) ** 6) ** (-1 / 6) * f(V3(cos(a) * 1.4, y / 8, sin(a) * 1.4)); o = (1, d / w)
    k.lathe([(0, 0), (r * .94, 0), (r, 1.0), (r * 1.02, h * .22), (r * 1.02, h * .24, stripe), (r * 1.0, h * .34, stripe), (r * 1.0, h * .36, slot), (r * .99, h * .7, slot), (r * .97, h * .82, slot)] if k.q == 1 else [(r * .98, 0), (r * 1.02, h * .23), (r, h * .35, stripe), (r * .97, h * .82, slot)], n, slot, sq=o, wob=sq)
    m = k.n(6, 3, 2); k.grid(lambda u, v: V3((2 * u - 1) * r * (.99 + .03 * v), h * (.80 + .16 * v), d / 2 * (1 - v) * .98 * (1 - .0 * u)), m, k.n(3, 1, 1), slot, .97); k.grid(lambda u, v: V3((2 * u - 1) * r * (.99 + .03 * v), h * (.80 + .16 * v), -d / 2 * (1 - v) * .98), m, k.n(3, 1, 1), slot); [k.face([k.vert(V3(s_ * r * a, h * b, c), "root") for a, b, c in ((.98, .80, d / 2 * .95), (1.02, .96, 0), (.98, .80, -d / 2 * .95))], slot, .92) for s_ in (-1, 1)]
    k.slab((0, h * .97, .5), (w * 1.03, 2.4, 1.5), slot, .4, 1.03, R=rot(14)); q_(k) and k.slab((0, h * .965, 1.4), (4.6, 1.3, .25), stripe, 0, R=rot(14)); k.hand, k.hand2 = V3(-7.2, 0, -2), V3(7.2, 0, -2); return k
def emblem(k, y, z, r=4.4, slot="white", ring_="blue"): return k.put(Kit(k.q).lathe([(r * 1.14, 0, ring_), (r * 1.14, .18, ring_), (r, .24, ring_), (r * .99, .24, slot), (0, .24, slot)] if k.q == 1 else [(r * 1.1, 0), (r * 1.1, .2, ring_), (r * .95, .3, slot), (0, .3, slot)], k.n(16, 8, 6), slot), (0, y, z), rot(90))
@thing("mehl", "narrow", up=1)
def mehl(q): k = pack(Kit(q), "wrap", "blue"); emblem(k, 13.8, 5.0); return ear_sign(k, (0, 10.0, 5.32), 7.8, None, "wheat", 5)
@thing("vollkornmehl", "narrow", up=1)
def vollkornmehl(q): k = pack(Kit(q), "kraft", "crust3"); emblem(k, 13.8, 5.0, 4.4, "wrap", "crust3"); [ear_sign(k, (x, 10.2, 5.30 + .04 * i), 7.2, rot(0, 0, a), "crust3", 5) for i, (x, a) in enumerate(((-.4, 24), (.4, -24), (0, 0))[k.n(0, 2, 2):])]; return k
@thing("maismehl", "narrow", up=1)
def maismehl(q): k = pack(Kit(q), "wrap", "yellow"); emblem(k, 13.8, 5.0, 4.6, "white", "yellow"); return k.put(corncob(q if q > 1 else 2, 1, 14), (1.1, 11.4, 5.5), rot(0, 0, 20), (.40, .40, .26))
@thing("haferflocken", "narrow", up=1)
def haferflocken(q): # a jar full of oat flakes, a wooden lid, a label
    k = Kit(q); n = k.n(24, 10, 7); r = 8.0; R = random.Random(3)
    k.lathe([(0, 0), (r * .92, 0, "glass"), (r, .9, "glass"), (r, 2.0, "glass"), (r, 15.6, "flake"), (r * .985, 16.6, "glass"), (r * .80, 18.0, "glass"), (r * .80, 18.6, "glass"), (r * .88, 18.6, "wood"), (r * .88, 21.2, "wood"), (r * .82, 21.8, "wood"), (0, 21.8, "wood")] if q == 1 else [(r, 0, "glass"), (r, 2.0, "glass"), (r, 15.6, "flake"), (r * .84, 18.4, "glass"), (r * .86, 21.6, "wood"), (0, 21.8, "wood")], n); k.tex("cyl", 1, only=("wood",))
    for i in range(k.n(80, 14, 0)): # flakes against the glass
        a, y = R.uniform(0, tau), R.uniform(2.9, 14.8)
        if .75 < a < 2.4 and 3.6 < y < 14.2: continue      # (the label is there)
        d = V3(cos(a), 0, sin(a)); s_ = V3(-d[2], 0, d[0]); b = R.uniform(0, pi); u = s_ * cos(b) + V3(0, 1, 0) * sin(b); v = np.cross(d, u); c = d * (r + .06) + V3(0, y, 0); k.face([k.vert(c + u * p * k.n(.80, 1.5) + v * w * k.n(.80, 1.5), "root") for p, w in ((1, 0), (.1, .62), (-1, .1), (-.1, -.62))], ("flake2", "wrap", "oat")[i % 3])
    label(k, 7.95, 4.4, 13.4, "mint", (50, 130)); q < 3 and label(k, 8.0, 5.0, 12.8, "white", (54, 126)); [ear_sign(k, (x, 5.6, 8.28 + .03 * i), 6.4, rot(0, 0, a), "wheat2", 4) for i, (x, a) in enumerate(((-.3, 22), (.3, -22), (0, 0))[k.n(0, 2, 2):])]
    k.hand, k.hand2 = V3(-6.6, 0, -2), V3(6.6, 0, -2); return k
def cheese_wheel(q, r=9.5, h=6.4, rind="honey", body="cheese2", gap=(30, 96)):
    k = Kit(q); n = k.n(20, 9, 7); k.lathe([(r * .95, 0), (r, h * .2), (r, h * .8), (r * .95, h), (0, h)] if q == 1 else [(r, 0), (r, h), (0, h)], n, rind, arc=(gap[1], gap[0] + 360)); R = random.Random(3)
    for a in gap:
        c, s_ = cos(math.radians(a)), sin(math.radians(a)); k.face([k.vert(V3(c * x, y, s_ * x), "root") for x, y in ((0, 0), (r * .95, 0), (r, h * .2), (r, h * .8), (r * .95, h), (0, h))], body); sg = 1 if a == gap[0] else -1; nrm = V3(-s_, 0, c) * sg
        if q < 3: [patch(k, disc(rr, 7, x), "baked", .9, at=V3(c * x, y, s_ * x) + nrm * .06, R=np.column_stack([V3(c, 0, s_), V3(0, 1, 0), np.cross(V3(c, 0, s_), V3(0, 1, 0))])) for x, y, rr in ((2.6, 4.2, .8), (5.4, 2.2, 1.0), (7.4, 4.4, .65), (3.6, 1.4, .5))[:k.n(4, 2)]]
    return k
@thing("kaese", "front", up=1)
def kaese(q):
    k = board(Kit(q), 34, 20, "wood3"); k.put(cheese_wheel(q), (-4.6, 1.7, -.4)); w = Kit(q); A = [math.radians(a) for a in (62, 78, 94, 112)]; r, h = 9.5, 6.4; O = [(0, 0)] + [(r * cos(a), r * sin(a)) for a in A]; w.shape(O, h, "cheese2"); w.tint(lambda c, a, t: ("honey" if math.hypot(c[0], c[2]) > r * .955 else a, t)); q < 3 and [patch(w, disc(rr, 7, x), "baked", .9, at=V3(cos(A[0]) * x + .06, y, sin(A[0]) * x), R=np.column_stack([V3(-cos(A[0]), 0, -sin(A[0])), V3(0, 1, 0), V3(sin(A[0]), 0, -cos(A[0]))])) for x, y, rr in ((3.0, 2.2, .7), (5.6, 4.2, 1.0), (7.6, 2.0, .6))[:k.n(3, 2)]]; k.put(w, (9.6, 1.7, -4.4), rot(0, 8)); [k.ball(1.25, k.n(7, 4, 4), k.n(5, 3, 2), "redcab", at=(14.6 - 1.4 * (i % 2), 2.8 + (1.6 if i > 3 else 0), 5.0 - 1.7 * (i % 4))) for i in range(k.n(6, 4, 2))]; return k
@thing("schafskaese", "flat", up=1)
def schafskaese(q):
    k = plate(Kit(q), 13, "wood", "wood3", 18); r = 6.6; n = k.n(24, 9, 7); k.lathe([(r * .95, 1.2), (r, 1.8), (r * .99, 6.2), (r * .92, 7.0), (0, 7.0)], n, "feta", at=(-2.6, 0, -1.4), wob=lambda a, rr, y: 1 + (.018 * cos(a * 12) if q == 1 and rr > 5 else 0)); q == 1 and [k.line([V3(-2.6 + r * 1.012 * cos(b), y, -1.4 + r * 1.012 * sin(b)) for b in [tau * j / 24 for j in range(25)]], .28, "cream", .9, up=V3(0, 0, 1)) for y in ()]; R = random.Random(2)
    for i, (x, y, z) in enumerate(((5.2, 2.3, 3.8), (2.4, 2.3, 7.0), (7.2, 2.3, .6), (4.8, 4.5, 4.6))[:k.n(4, 3, 2)]): k.slab((x, y, z), (2.5, 2.3, 2.5), "feta", .25, R=rot(0, 30 * i + 12))
    [k.ball((1.25, 1.0, 1.0), k.n(7, 4, 4), k.n(5, 3, 2), "olive", at=(x, 2.0, z)) for x, z in ((-1.6, 7.0), (-4.2, 6.6), (8.0, -2.6), (-6.6, 5.0))[:k.n(4, 3, 2)]]; q < 3 and k.rod([(-6.4, 7.3, -4), (-3, 7.5, -1.6), (1, 7.3, 1)], .22, 3, "leaf3"); [k.leaf([V3(-6 + 1.2 * i, 7.35, -3.7 + .85 * i), V3(-6 + 1.2 * i + s_ * .8, 7.9, -3.7 + .85 * i - s_ * 1.0), V3(-6 + 1.2 * i + s_ * 1.4, 7.7, -3.7 + .85 * i - s_ * 1.9)], .7, "leaf", n=k.n(2, 1, 1)) for i in range(k.n(6, 3, 0)) for s_ in (-1, 1)]; return k
@thing("eierkarton", "narrow", up=1)
def eierkarton(q):
    k = Kit(q); w, d = 30, 13; n = 5; k.slab((0, .5, 0), (w - 2, 1.0, d - 2), "card2", 0, .85)
    for i in range(n):
        for j in (-1, 1): x, z = -w / 2 + w * (i + .5) / n, j * d / 4; q < 3 and k.lathe([(1.9, 0), (3.0, 4.0)], k.n(8, 4), "card2", .93 + .05 * ((i + j) % 2), at=(x, 0, z), wob=lambda a, r, y: 1); k.ball((2.45, 3.3, 2.45), k.n(8, 5, 4), k.n(6, 4, 3), "egg2" if (i * 2 + j) % 5 == 0 else "egg", at=(x, 4.9, z), wob=lambda dd: 1 - .07 * dd[1])
    [k.slab((0, 3.9, z), (w + .8, .9, t), "card2", 0) for z, t in ((-d / 2, 1.2), (d / 2, 1.2))]; [k.slab((x, 3.9, 0), (1.2, .9, d), "card2", 0) for x in (-w / 2, w / 2)]; L = Kit(q) # the open lid
    L.slab((0, 6.0, -.4), (w + .8, 11.4, .7), "card2", 0, 1.03); L.slab((0, 11.8, 1.4), (w + .8, .7, 3.6), "card2", 0); [L.slab((s_ * (w / 2 + .1), 6.4, 1.4), (.7, 11, 3.6), "card2", 0, .95) for s_ in (-1, 1)]; k.put(L, (0, 4.2, -d / 2 - .4), rot(-20)); q < 3 and [k.put(Kit(q).ball((2.0, 2.6, .5), k.n(9, 6), 4, "white"), (0, 11.2, -d / 2 - 3.6), rot(-20))]; k.hand, k.hand2 = V3(-7.2, 0, -1), V3(7.2, 0, -1); return k
@thing("wolle", "side", up=1)
def wolle(q): # a basket of raw wool: a cloud of small curls
    k = basket(Kit(q), 13, 11, 23); f = lambda q, i: Kit(q).ball((3.5, 3.1, 3.4), k.n(8, 6, 5), k.n(5, 3, 3), "wool", 1 + .035 * (i % 3 - 1), wob=noise(i, .07, 1.0)); heap(k, f, k.n(23, 9, 6), 11.2, 11.4, 5.4, 4, 60); [k.put(f(q, i), (12.4 * cos(a), 11.4, 12.4 * sin(a)), None, .8) for i, a in enumerate((.9, 2.3, 4.4))] if q == 1 else 0; return k.tex("box", 1, only=("wool",))
def yarn(q, slot, seed=1, r=4.6):
    """A ball of yarn: wound strands lie in bundles round it."""
    k = Kit(q); k.ball(r * .96, k.n(8, 5, 5), k.n(6, 4, 3), slot, .88); R = random.Random(seed)
    for i in range(k.n(5, 3, 0)):
        T = dirs((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))); n = k.n(12, 7)
        k.surf(lambda u, v: T @ V3(math.sqrt(r * r - ((v - .5) * 2.0) ** 2) * 1.03 * cos(tau * u), (v - .5) * 2.0, math.sqrt(r * r - ((v - .5) * 2.0) ** 2) * 1.03 * sin(tau * u)), n, 1, slot, 1.06 if i % 2 else .96, wrap=True)
    return k
@thing("garn", "side", up=1)
def garn(q):
    k = basket(Kit(q), 13, 10, 23); [k.put(yarn(q, c, i), p) for i, (c, p) in enumerate((("napkin", (-4.4, 12.2, 3.6)), ("blue", (4.8, 12.0, 3.0)), ("yellow", (.4, 12.4, -5.4)), ("mint", (-.2, 16.4, .4))))]
    for a in (-14, 20): d = rot(-24, 0, a) @ V3(0, 1, 0); b = V3(0, 14, -1) ; k.rod([b, b + d * 15], .30, k.n(5, 3, 3), "wood2"); q < 3 and k.ball(.85, k.n(6, 4), 3, "wood", at=b + d * 15)
    return k
def log(q, l=33, r=3.4, seed=0, split=True, rings=5):
    """A split log along x: bark on the round side, year rings on the ends."""
    k = Kit(q); f = noise(seed, .05); O = [(r * cos(a), r * sin(a)) for a in [math.radians(x) for x in ((-35, 0, 40, 80, 120, 150) if q == 1 else (-35, 40, 100, 150))]] + ([(-.1 * r, -.55 * r)] if split else [(r * cos(a), r * sin(a)) for a in [math.radians(x) for x in (190, 230, 280)]]); c = (0, .15 * r)
    rows = [[k.vert(V3(x, (p[1] - c[1]) * g * (1 + .05 * sin(j * 5 + x + seed)) + c[1], p[0] * g), "root") for j, p in enumerate(O)] for x, g in ((-l / 2, 1), (0, 1.03), (l / 2, .98))][::1 if q == 1 else 2]; n = len(O); ns = n - (1 if split else 0)
    for a, b in zip(rows, rows[1:]): [k.face((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]), "log" if i < ns - 1 or not split else "wood2", 1 + (.10 if i % 2 else -.08)) for i in range(n)]
    for row, x in ((rows[0], -l / 2), (rows[-1], l / 2)):
        if q > 1: k.face(row, "end"); continue
        h = (.15 * r, 0) if split else (0, 0); P = lambda g: [k.vert(V3(x + (.02 if x > 0 else -.02), h[0] + (k.v[i][1] - h[0]) * g, k.v[i][2] * g), "root") for i in row]; Z = [P(g) for g in (.86, .60, .50, .26, .18)[:rings]]
        for a, b, sl in zip([row] + Z, Z, ("log", "end", "wood", "end", "wood")): [k.face((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]), sl, 1.0) for i in range(n)]
        k.face(Z[-1], "end")
    return k
@thing("holz", "front", up=1)
def holz(q):
    k = Kit(q); [k.put(log(q, 34 - 2 * (i % 3), 3.9, i), (1.4 * (i % 3 - 1), y, z), rot(0, 4 * (i % 3 - 1), 0) @ rot(a)) for i, (y, z, a) in enumerate(((3.0, -5.6, 180), (3.0, 1.4, 175), (3.0, 8.0, 190), (8.2, -2.2, 20), (8.4, 4.6, -30), (13.2, 1.0, 5))[:k.n(6, 6, 6)])]; k.tex("box", 0); sprinkle(k, k.n(6, 0, 0), ((-13, 13), (-3, 5)), 3, ("leaf2",), .9); k.hand, k.hand2 = V3(-10.4, 0, -4), V3(10.4, 0, -4); return k
@thing("brennholz", "side", up=1)
def brennholz(q): # a bundle tied with rope, carried by a loop
    k = Kit(q); r = 2.9; S = [(0, 0)] + [(5.2 * cos(a), 5.2 * sin(a)) for a in [tau * i / 6 + .2 for i in range(6)]]; [k.put(log(q, 33 - (i % 3) * 1.5, r, i, i % 2 == 0, 3), ((i % 3 - 1) * .8, 8 + y, z), rot(i * 50 % 90 - 30)) for i, (y, z) in enumerate(S)]; k.tex("box", 0)
    for x in (-8, 8): k.rod([(x + .4 * sin(a * 3), 8 + 8.25 * sin(a) * (1 - .05 * cos(a * 6)), 8.25 * cos(a) * (1 - .05 * cos(a * 6))) for a in [tau * i / 14 for i in range(15)]], .55, k.n(5, 3, 3), "string", n=k.n(15, 8, 6), caps=(False, False))
    P = [(-8, 16.4, 0), (-6, 21, 0), (-2.4, 25.4, 0), (2.4, 25.4, 0), (6, 21, 0), (8, 16.4, 0)]; k.rod(P, .62, k.n(5, 3, 3), "string", n=k.n(13, 6, 4)); k.rod([(-3.6, 25.0, 0), (0, 25.9, 0), (3.6, 25.0, 0)], 1.1, k.n(7, 4, 3), "leather", n=k.n(5, 3, 2)); k.hand = V3(0, 25.8, 0); k.v = [rot(0, 90) @ p for p in k.v]; k.hand = rot(0, 90) @ k.hand; return k
@thing("vogelhaus", "narrow", up=1)
def vogelhaus(q):
    k = Kit(q); w, d, h = 14, 12, 13; k.slab((0, .8, 1.0), (20, 1.6, 18), "wood", .3 if q == 1 else 0); [k.slab((s_ * (w / 2 - .5), 1.6 + h / 2, 0), (1.2, h, d), "wood2", 0) for s_ in (-1, 1)]; G = [(-w / 2, 1.6), (w / 2, 1.6), (w / 2, 1.6 + h), (0, 1.6 + h + 7), (-w / 2, 1.6 + h)]
    for z, a in ((d / 2, 0), (-d / 2, 180)): patch(k, [(x if a == 0 else -x, y) for x, y in G], "wood2", at=(0, 0, z), R=rot(0, 0)) if a == 0 else patch(k, [(x, y) for x, y in G][::-1], "wood2", at=(0, 0, z))
    k.put(Kit(q).lathe([(3.4, 0), (3.4, .5), (2.7, .5), (2.7, .12, "black"), (0, .12, "black")] if q == 1 else [(3.0, .1, "black"), (0, .12, "black")], k.n(14, 8, 6), "wood"), (0, 11.8, d / 2), rot(90)); k.rod([(0, 6.4, d / 2 - .2), (0, 6.4, d / 2 + 4.6)], .55, k.n(6, 4, 3), "wood"); ang = math.atan2(7, w / 2)
    for s_ in (-1, 1): # the roof: rows of shingles
        L = math.hypot(7, w / 2) + 3.6; m = k.n(4, 1, 1)
        for j in range(m): t = L * (j + .5) / m; c = V3(s_ * (t * cos(ang)), 1.6 + h + 7.7 - t * sin(ang) + .10 * (j if q == 1 else 0), .6); k.slab(c, (L / m + .7, .8, 17), "napkin", 0, 1.03 - .06 * (j % 2), R=rot(0, 0, -s_ * (math.degrees(ang) - (3 if q == 1 else 0))))
    k.rod([(0, 1.6 + h + 8.0, -8.2), (0, 1.6 + h + 8.0, 9.4)], .8, k.n(6, 4, 3), "wood3"); q < 3 and [k.rod([(0, 23.0, .6), (0, 25.0, .6)], .3, 3, "steel")]; q < 3 and [heart(k, (0, 17.4, d / 2 + .08), .62, "napkin", rot(0))]; k.tex("box", 1); k.hand, k.hand2 = V3(-7.2, 0, -3), V3(7.2, 0, -3); return k

# ========================= TOOLS, continued =========================
@thing("basket", "side", up=1)
def mixed(q): # the harvest of the day
    k = basket(Kit(q), 13.5, 12, 23); k.put(lettuce(q, 1, 7.6, 2), (-5.0, 11.4, -4.0), rot(-10, 0, 12), .92); [k.put(tomato(q, 1.18, i), p, rot(12, i * 50, -8)) for i, p in enumerate(((4.4, 13.0, 5.4), (-2.8, 13.4, 6.4))[:k.n(2, 2, 2)])]
    k.put(corncob(q, 1, 15, 2), (7.4, 9.5, -1.0), rot(-18, 0, -16)); [k.put(carrot(q, i, 11, 3), (x, 16.4, z), rot(a, 0, b)) for i, (x, z, a, b) in enumerate(((.4, -5.4, -26, -4), (3.6, -7.0, -32, -18))[:k.n(2, 2, 1)])]; return k
@thing("wateringcan", "side", up=1)
def wateringcan(q):
    k = Kit(q); n = k.n(20, 9, 7); r, h = 8.8, 17; k.lathe([(0, 0), (r, 0), (r * 1.03, .8), (r * .99, 1.4), (r * .97, h * .5), (r * 1.0, h * .52), (r * 1.0, h * .56), (r * .96, h * .58), (r * .92, h - .8), (r * .97, h), (r * .90, h), (r * .84, h - 2), (0, h - 3.2, "water")] if q == 1 else [(r, 0), (r * .93, h), (r * .86, h - 2), (0, h - 3, "water")], n, "canR")
    k.rod([(0, 4.4, 7.4), (0, 7.4, 12.5), (0, 13.6, 18.5), (0, 19.6, 23.5)], lambda t: 1.9 - .85 * t, k.n(8, 5, 4), "canR", n=k.n(7, 4, 3)); d = unit(V3(0, 6.0, 5.0)); k.put(Kit(q).lathe([(1.2, 0), (3.1, 2.6), (3.2, 3.1), (2.7, 3.35), (0, 3.6)] if q == 1 else [(1.2, 0), (3.2, 2.8), (0, 3.5)], k.n(12, 6, 5), "brass"), (0, 19.0, 23.0), dirs(d)); q == 1 and [k.put(Kit(q).lathe([(.30, .02), (0, .04)], 4, "ink"), V3(0, 19.0, 23.0) + dirs(d) @ V3(1.7 * cos(a), 3.5, 1.7 * sin(a)), dirs(d)) for a in [tau * i / 6 for i in range(6)]]
    q < 3 and k.rod([(0, 13.0, 8.0), (0, 13.6, 13), (0, 14.2, 18.0)], .4, 4 if q == 1 else 3, "brass"); k.rod([(0, h - 1.2, 8.0), (0, h + 7.0, 6.4), (0, h + 10.4, 0), (0, h + 7.0, -7.0), (0, h - 1.2, -9.0), (0, 6, -11.2), (0, 4.0, -8.2)], .85, k.n(7, 4, 3), "canR", n=k.n(17, 8, 6)); k.rod([(0, h + 9.9, 3.2), (0, h + 10.45, 0), (0, h + 9.9, -3.2)], 1.15, k.n(8, 4, 3), "wood2", n=k.n(5, 2, 2)); k.hand = V3(0, h + 10.3, 0); return k
@thing("rake", "shoulder")
def rake(q):
    k = shaft(Kit(q), 134, butt="green"); k.rod([(0, 124, 0), (0, 133, 0), (0, 138, 0)], lambda t: 2.0 - .6 * t, k.n(8, 5, 3), "iron"); w = 19; k.rod([(-w, 142.5, .4), (-w * .5, 143.2, 0), (w * .5, 143.2, 0), (w, 142.5, .4)], 1.0, k.n(6, 4, 3), "iron", n=k.n(7, 3, 2)); [k.rod([(0, 135, 0), (s_ * 4.6, 137.0, .3), (s_ * 8.6, 142.6, .1)], .55, k.n(5, 3, 3), "iron", n=k.n(6, 3, 2)) for s_ in (-1, 1)]
    m = k.n(11, 8, 6)
    for i in range(m): x = -w + 1.2 + (2 * w - 2.4) * i / (m - 1); k.rod([(x, 143, 0), (x, 142.4, -4.0), (x, 140.0, -7.8)] if q == 1 else [(x, 143, 0), (x, 140.0, -7.8)], (lambda t: .62 - .46 * t) if q == 1 else .7, k.n(4, 3, 3), "steel" if q == 1 else "iron", caps=(False, True))
    k.hand, k.hand2 = V3(0, 36, 0), V3(0, 88, 0); return k
@thing("broom", "shoulder")
def broom(q):
    k = shaft(Kit(q), 126, slot="wood2", butt="blue"); k.rod([(0, 122, 0), (0, 129, 0)], 2.0, k.n(9, 5, 3), "wood3"); k.plank((0, 130.4, 0), (31, 3.6, 5.6), 0, "wood3", r=1.1); R = random.Random(2); nu, nv = k.n(44, 7, 4), k.n(4, 1, 1); J = [R.uniform(-.5, 1.2) for _ in range(nu + 1)]; Z = [(.42 if i % 2 else -.30) + R.uniform(-.12, .12) for i in range(nu + 1)]
    def P(u, v, s_, j=1): i = round(u * nu); x = 2 * u - 1; return V3(x * (14.6 + 3.4 * v ** 1.4), 131.6 + v * 14.6 + (J[i] * j if v > .99 and q == 1 else 0) - 1.6 * abs(x) ** 4 * v, s_ * (2.3 + 1.7 * sin(v * 2.0) * (1 - .25 * x ** 4) + (Z[i] * (.4 + .6 * v) if q == 1 else 0)))
    for s_ in (-1, 1): k.grid(lambda u, v: P(u, v, s_), nu, nv, "hay", lambda u, v: (1.0 + .06 * sin(int(u * nu) * 1.7)) * (.93 if v < .25 else 1.0) if q == 1 else 1 + (.07 if int(u * nu) % 2 else -.05))      # bristles: two folded coats with an uneven edge
    k.grid(lambda u, v: lerp(P(u, 1, -1, 0), P(u, 1, 1, 0), v) - V3(0, .6, 0), nu, 1, "hay", .80); [k.grid(lambda u, v: lerp(P(e, v, -1), P(e, v, 1), u), 1, nv, "hay", .95) for e in (0, 1)]
    k.hand, k.hand2 = V3(0, 36, 0), V3(0, 88, 0); return k
@thing("hammer", "one", turn="thumb")
def hammer(q):
    k = Kit(q); k.rod([(0, .5, 0), (0, 5, 0), (0, 10, 0), (0, 18, 0), (0, 31, 0)], (lambda t: 1.35 + .22 * cos(t * 9.0) * (1 - t)) if q == 1 else 1.4, k.n(8, 5, 4), "wood2", flat=1.25, rnd=k.n(1, 0, 0)); k.tex("cyl", 1); k.rod([(0, 1.0, 0), (0, 13.0, 0)], 1.62, k.n(8, 5, 4), "red", flat=1.2, n=k.n(3, 2, 2)); H = 29.6
    k.slab((0, H, 0), (3.4, 3.7, 4.2), "iron", .5); k.put(Kit(q).lathe([(1.5, 0), (1.25, 1.6), (1.85, 2.6), (1.95, 4.4), (1.6, 4.9, "steel"), (0, 4.9, "steel")] if q == 1 else [(1.4, 0), (1.9, 4.8), (0, 4.8, "steel")], k.n(12, 6, 5), "iron"), (0, H, 1.8), rot(90))
    for s_ in (-1, 1): k.leaf([(s_ * .8, H + .4, -1.8), (s_ * .95, H + .6, -4.4), (s_ * 1.1, H - .6, -7.0), (s_ * 1.3, H - 2.6, -8.8)], 2.3, "iron", n=k.n(5, 2, 2), fold=.35, tip=.55); q == 1 and k.leaf([(s_ * .8, H - 1.0, -1.8), (s_ * .95, H - .4, -4.4), (s_ * 1.1, H - 1.2, -7.0), (s_ * 1.3, H - 2.7, -8.8)], 2.3, "steel", n=5, fold=-.35, tip=.55)
    k.hand, k.hand2 = V3(0, 7.5, 0), V3(0, 14, 0); return k
@thing("saw", "side", turn="thumb")
def saw(q): # a hand saw: a closed handle sawn from a board, two horns, brass screws, a tapering blade
    k = Kit(q); A = [(-2.2, 0), (-2.1, 2.8), (-3.0, 5.0), (-2.2, 6.9), (1.4, 6.7), (5.4, 7.1), (8.6, 5.8), (8.9, 2.4), (7.7, -1.4), (7.2, -4.8), (4.2, -6.2), (.8, -6.3), (-2.9, -6.8), (-2.4, -3.2)]; B = [(.2, 0), (.2, 2.0), (.4, 3.3), (1.0, 4.2), (2.0, 4.5), (3.4, 4.3), (4.3, 3.4), (4.5, 1.6), (4.3, -.6), (4.0, -2.4), (3.2, -3.7), (2.0, -4.1), (.8, -3.8), (.3, -2.2)]
    if q > 1: A, B = [A[i] for i in (0, 3, 6, 8, 9, 12)], [B[i] for i in (0, 3, 6, 8, 10, 12)]
    Q = [(0, .42), (.28, 1.15), (.72, 1.15), (1, .42), (1, -.42), (.72, -1.15), (.28, -1.15), (0, -.42)] if q == 1 else [(0, 1), (1, 1), (1, -1), (0, -1)]; n = len(A); L = [[k.vert(V3(x, lerp(b[1], a[1], f), lerp(b[0], a[0], f)), "root") for f, x in Q] for a, b in zip(A, B)]
    for i in range(n): [k.face((L[i][j], L[(i + 1) % n][j], L[(i + 1) % n][(j + 1) % len(Q)], L[i][(j + 1) % len(Q)]), "wood", 1.05 if Q[j][0] == .28 or Q[j][0] == .72 else .95) for j in range(len(Q))]
    k.tex("box", 1); m = k.n(22, 7, 3); z0, z1 = 6.2, 49.0; Y = lambda t: (6.0 - 3.4 * t, -4.6 + 1.7 * t); row = [[], [], []]
    for i in range(m + 1): t = i / m; a, b = Y(t); [row[j].append(k.vert(V3(0, y, lerp(z0, z1, t) - (1.6 * t if j == 0 else 0)), "root")) for j, y in enumerate((a, lerp(a, b, .86), b - (1.05 if i % 2 and q < 3 else 0)))]
    for i in range(m): [k.face((row[j][i], row[j][i + 1], row[j + 1][i + 1], row[j + 1][i]), "steel", 1.0 if j == 0 else 1.12) for j in (0, 1)]
    q < 3 and [k.put(Kit(q).lathe([(.85, 0), (.55, .32), (0, .38)], k.n(9, 5), "brass"), (s_ * 1.12, y, z), rot(0, 0, -90 * s_)) for s_ in (-1, 1) for y, z in ((3.6, 6.5), (-.6, 6.1))]; k.hand = V3(0, 0, -1.0); return k
def pencil_(q, L=17.5, r=.62, slot="yellow"):
    """A pencil, its point at y = 0."""
    k = Kit(q); k.rod([(0, 3.0, 0), (0, L - 2.6, 0)], r, k.n(6, 5, 4), slot, caps=(False, False)); k.rod([(0, .9, 0), (0, 3.0, 0)], lambda t: lerp(.22, r, t), k.n(6, 5, 4), "end", caps=(False, False)); k.rod([(0, 0, 0), (0, .9, 0)], lambda t: lerp(.04, .22, t), k.n(6, 4, 3), "black", caps=(False, False)); k.rod([(0, L - 2.6, 0), (0, L - 1.3, 0)], r * 1.06, k.n(6, 5, 4), "steel", caps=(False, False)); return k.rod([(0, L - 1.3, 0), (0, L, 0)], r * .96, k.n(6, 5, 4), "pink", caps=(False, True))
@thing("pencil", "write", turn=rot(-30, 0, -24), side="R")
def pencil(q): k = pencil_(q); k.v = [p * 1.12 for p in k.v]; k.hand = V3(0, 6.4, 0); return k
def brush_(q, paint_="paint"):
    k = Kit(q); k.rod([(0, .4, 0), (0, 3, 0), (0, 8, 0), (0, 13, 0), (0, 16.5, 0)] if q == 1 else [(0, .4, 0), (0, 8, 0), (0, 16.5, 0)], lambda t: 1.0 + .45 * sin(pi * min(1, t * 1.05)) + .55 * max(0, t - .7), k.n(8, 5, 4), "red", flat=.8, rnd=k.n(1, 0, 0)); k.slab((0, 18.4, 0), (7.0, 4.2, 2.6), "steel", .5); nu = k.n(9, 4, 2); R = random.Random(1); J = [R.uniform(-.5, .5) for _ in range(nu + 1)]
    for s_ in (-1, 1): k.grid(lambda u, v: V3((2 * u - 1) * (3.3 + .3 * v), 20.4 + v * 7.0 + (J[round(u * nu)] if v > .9 else 0), s_ * (1.25 - .95 * v ** 2)), nu, k.n(4, 2, 2), lambda u, v: paint_ if v > .45 else "hay", lambda u, v: 1.05 if int(u * nu) % 2 else .95)
    [k.grid(lambda u, v: V3(s_ * (3.3 + .3 * v), 20.4 + v * 7.0 + J[0 if s_ < 0 else -1] * (v > .9), (2 * u - 1) * (1.25 - .95 * v ** 2)), 1, k.n(4, 2, 2), lambda u, v: paint_ if v > .45 else "hay") for s_ in (-1, 1)]; k.hand = V3(0, 7.5, 0); return k
@thing("brush", "paint", turn=rot(34, -6, 0), other="paintbucket_l")
def brush(q): return brush_(q)
@thing("paintbucket", "side", up=1)
@thing("paintbucket_l", "paint", up=1, side="L")
def paintbucket(q):
    k = pail(Kit(q), 9.6, 17, "steel", "zinc", "wood2", 16); k.lathe([(9.2, 14.8), (0, 14.9)], k.n(18, 8, 6), "paint"); label(k, 8.9, 4.0, 11.6, "white", (30, 150)); f = noise(3, .05); q < 3 and k.put(Kit(q).lathe([(2.9, 0), (2.7, .3), (0, .35)], k.n(12, 7), "paint", wob=lambda a, r, y: 1 + .12 * sin(a * 3)), (0, 8.2, 8.95), rot(86))
    for a, l in ((.55, 6.5), (1.0, 3.2), (2.5, 4.6), (4.4, 5.4))[:k.n(4, 3, 2)]: k.leaf([V3((9.95 - .13 * y) * cos(a), 17.2 - y, (9.95 - .13 * y) * sin(a)) for y in (-.1, l * .35, l * .7, l)], 2.0, "paint", n=k.n(5, 2, 1), up=V3(cos(a), 0, sin(a)), fold=-.12, tip=.7)
    return k
@thing("feedbucket", "side", up=1)
def feedbucket(q):
    k = pail(Kit(q), 11.2, 17, "zinc", "steel", "red", 18); k.lathe([(9.9, 14.2), (6.5, 16.8), (0, 18.6)], k.n(16, 8, 6), "wheat2"); sprinkle(k, k.n(70, 18, 4), ((-9, 9), (-9, 9)), 3, ("corn", "wheat", "corn", "oat", "cheddar"), k.n(.85, 1.2, 1.8), "leaf"); s_ = Kit(q); s_.grid(lambda u, v: V3((3.4 - .6 * (v < .01)) * cos(pi * u) * -1, 3.0 * sin(pi * u) * -1 + 1.4, 10 * v), k.n(7, 4, 3), k.n(2, 1, 1), "steel"); s_.rod([(0, .4, 0), (0, 1.2, -4), (0, 1.0, -9)], .75, k.n(6, 4, 3), "wood", n=k.n(4, 2, 2)); k.put(s_, (-1.6, 21.6, -2.4), rot(58, 28)); return k
@thing("rollingpin", "one", turn="thumb")
def rollingpin(q):
    k = Kit(q); r = 3.3; k.lathe([(0, 0), (1.1, 0, "wood"), (1.55, .9, "wood"), (1.5, 4, "wood"), (1.05, 7.4, "wood"), (1.05, 8.2, "wood"), (r * .86, 8.2, "wood2"), (r, 9.0, "wood2"), (r, 31.0, "wood2"), (r * .86, 31.8, "wood2"), (1.05, 31.8, "wood2"), (1.05, 32.6, "wood"), (1.5, 36, "wood"), (1.55, 39.1, "wood"), (1.1, 40, "wood"), (0, 40, "wood")] if q == 1 else [(0, 0), (1.5, .4, "wood"), (1.2, 8.2, "wood"), (r, 8.4, "wood2"), (r, 31.6, "wood2"), (1.2, 31.8, "wood2"), (1.5, 39.6, "wood"), (0, 40, "wood")], k.n(14, 7, 5), "wood").tex("cyl", 1); k.hand, k.hand2 = V3(0, 4.4, 0), V3(0, 35.6, 0); return k
def mixing_bowl(q):
    k = bowl(Kit(q), 11.5, 10.5, "clay", "cream", "dough", 20, .74); f = noise(4, .06); k.lathe([(10.0, 7.7), (7.2, 9.6), (3.6, 10.4), (0, 10.9)], k.n(16, 8, 6), "dough", wob=lambda a, r, y: 1 + .05 * sin(a * 4 + y)); q == 1 and k.lathe([(11.35, 8.0), (11.5, 8.9)], 20, "cream"); return sprinkle(k, k.n(10, 0, 0), ((-6, 6), (-6, 6)), 2, ("flour",), .7)
@thing("spoon", "stir", turn=rot(-6, 0, -7), other="bowl_l")
def spoon(q):
    k = Kit(q); k.rod([(0, 5.6, 0), (0, 14, 0), (0, 33, 0)], lambda t: .85 + .20 * t, k.n(7, 5, 3), "wood2", rnd=k.n(1, 0, 0)); B = lambda sg: (lambda u, v: V3((2 * u - 1) * 2.9 * sin(pi * min(1, .10 + v * .84)) ** .7, 7.4 * v - .6, sg * (.95 if sg > 0 else .10) * (1 - (2 * u - 1) ** 2) - .35 * (1 - (2 * u - 1) ** 2) * (sg < 0) + (.4 if sg < 0 else 0) * 0))
    k.grid(B(1), k.n(6, 4, 2), k.n(6, 3, 2), "wood2"); k.grid(B(-1), k.n(6, 4, 2), k.n(6, 3, 2), "wood2", .92); k.tex("box", 1); k.hand, k.hand2 = V3(0, 11, 0), V3(0, 21, 0); return k
@thing("bowl", "narrow", up=1)
def bowl_(q): k = mixing_bowl(q); k.hand, k.hand2 = V3(-6.0, 0, -2), V3(6.0, 0, -2); return k
@thing("bowl_l", "stir", up=1, side="L")
def bowl_l(q): k = mixing_bowl(q); k.v = [p * .86 for p in k.v]; k.hand = V3(0, 0, 0); return k
@thing("fishingrod", "shoulder")
def fishingrod(q):
    k = Kit(q); k.rod([(0, 0, 0), (0, 22, 0)], 1.35, k.n(8, 5, 4), "cork", rnd=k.n(1, 0, 0)); k.rod([(0, 22, 0), (0, 26, 0)], 1.15, k.n(8, 5, 4), "black"); k.rod([(0, 26, 0), (0, 60, 0), (0, 110, 0), (0, 165, 0)], lambda t: .85 - .62 * t, k.n(6, 4, 3), "blue", caps=(False, True)); k.slab((0, 25, 2.0), (1.2, 4.6, 2.6), "black", 0); k.put(Kit(q).lathe([(0, -1.9), (2.9, -1.9), (3.0, -1.3), (2.0, -1.2), (2.0, 1.2, "white"), (3.0, 1.3, "steel"), (2.9, 1.9, "steel"), (0, 1.9, "steel")] if q == 1 else [(2.8, -1.8), (2.8, 1.8), (0, 1.8)], k.n(14, 7, 5), "steel"), (0, 25, 5.4), rot(0, 0, 90)); q < 3 and [k.rod([(2.0, 25, 5.4), (3.0, 25, 5.4), (3.0, 28.4, 5.4)], .3, 3, "steel"), k.ball(.8, 5, 3, "black", at=(3.4, 28.6, 5.4))]
    Y = (44, 74, 104, 134, 163); q == 1 and [k.rod([V3(0, y, 1.6) + V3(.8 * cos(a), .3 * sin(a), .8 * sin(a)) for a in [tau * i / 6 for i in range(7)]], .13, 3, "steel", caps=(False, False)) for y in Y]; k.line([(0, 27, 4.4), (0, 44, 1.7), (0, 104, 1.6), (0, 163, 1.6)], .16 if q == 1 else .3, "white", up=V3(1, 0, 0)); q == 1 and k.line([(0, 27, 4.4), (0, 44, 1.7), (0, 104, 1.6), (0, 163, 1.6)], .16, "white", up=V3(0, 0, 1))
    k.line([(0, 164, 1.6), (0, 140, -5.5), (0, 118, -7.2)], .16 if q == 1 else .3, "white", up=V3(1, 0, 0), n=k.n(6, 3, 2)); k.put(Kit(q).lathe([(0, -4.4), (.3, -4.2, "white"), (.35, -2, "white"), (1.7, -.4, "white"), (1.9, .4, "red"), (1.3, 1.8, "red"), (.3, 2.4, "red"), (.25, 5.0, "red"), (0, 5.1, "red")] if q == 1 else [(0, -4), (1.8, 0, "white"), (0, 4, "red")], k.n(9, 6, 4), "white"), (0, 113, -7.2)); k.hand, k.hand2 = V3(0, 13, 0), V3(0, 34, 0); return k
@thing("umbrella", "umbrella", turn=rot(-8, 0, -5))
def umbrella(q):
    k = Kit(q); k.rod([(0, 3.4, 3.2), (0, .8, 2.6), (0, .2, .6), (0, 1.6, -.0), (0, 5, 0), (0, 14, 0)], 1.25, k.n(8, 5, 4), "wood", n=k.n(12, 6, 5)); k.rod([(0, 14, 0), (0, 102, 0)], .55, k.n(6, 4, 3), "steel"); k.rod([(0, 101.6, 0), (0, 107, 0)], lambda t: .7 - .4 * t, k.n(5, 4, 3), "wood"); S = 8; m = k.n(2, 1, 1); nu, nv, R_ = S * m, k.n(5, 3, 2), 50
    def P(u, v, d=0): a = tau * u; e = abs(((u * S) % 1) - .5) * 2; sag = 1 - .055 * (1 - e ** 2) * v if m > 1 else 1; b = v * 1.18; return V3(cos(a) * R_ * sin(b) / sin(1.18) * sag, 102 - (R_ * .52) * (1 - cos(b)) / (1 - cos(1.18)) * 1.0 - d + .8 * (1 - e ** 2) * v ** 3 * (m > 1), sin(a) * R_ * sin(b) / sin(1.18) * sag)
    k.grid(lambda u, v: P(u, v), nu, nv, lambda u, v: "napkin" if int(u * S) % 2 else "napkin2", wrap=True, poles=(True, False)); q == 1 and [k.line([P(i / S, v, .5) for v in (.04, .4, .7, 1)], .5, "steel", up=V3(-sin(tau * i / S), 0, cos(tau * i / S))) for i in range(S)]; q < 3 and [k.rod([P(i / S, 1), P(i / S, 1.05)], .45, 3, "steel") for i in range(S)]; q < 3 and [k.line([V3(0, 76, 0), P(i / S, .5, .6)], .45, "steel", up=V3(-sin(tau * i / S), 0, cos(tau * i / S))) for i in range(S)]; k.hand = V3(0, 9.5, 0); return k

# ========================= PAPER, continued =========================
BACK = rot(0, 180)
def card(k, w, h, slot="paper", t=.35, curl=0.0, nu=6, tone=1.0):
    """A sheet or card in the x-y plane, a little bent (flat at the last level, where one face has to do)."""
    curl = 0 if k.q == 3 else curl
    f = lambda sg: (lambda u, v: V3((u - .5) * w, (v - .5) * h, sg * t / 2 + curl * (2 * u - 1) ** 2)); [k.grid(f(sg), k.n(nu, 2, 1), k.n(2, 1, 1), slot, tone) for sg in (1, -1)]; n = k.n(nu, 2, 1)
    if t > .3: [k.grid(lambda u, v: V3((u - .5) * w, y * h / 2, (v - .5) * t + curl * (2 * u - 1) ** 2), n, 1, slot, .9) for y in (-1, 1)]; [k.grid(lambda u, v: V3(x * w / 2, (u - .5) * h, (v - .5) * t + curl), 1, 1, slot, .9) for x in (-1, 1)]
    return k
def writing(k, w, y0, rows, step, z, R, slot="ink", seed=1, x0=None, lw=.42, amp=.26):
    """Lines of handwriting on the side that R turns to the front."""
    r = random.Random(seed)
    for j in range(rows): L = w * (r.uniform(.80, 1.0) if j < rows - 1 else .55); m = k.n(11, 3, 1); k.line([R @ V3((x0 if x0 is not None else -w / 2) + L * i / m, y0 - j * step + (amp * sin(i * 2.2 + j) if q_(k) else 0), z) for i in range(m + 1)], lw if k.q == 1 else lw * 1.6, slot, up=R @ V3(0, 0, 1))
    return k
def scene(k, w, h, z, R, at=(0, 0, 0)):
    """A little landscape: sky, sun, hills, a house, a tree."""
    def pc(pts, slot, d=0.0): patch(k, pts, slot, at=np.array(at) + R @ V3(0, 0, z + d), R=R)
    hill = lambda c, r, y, hh, m=7: [(max(-w / 2, min(w / 2, c + r * cos(a))), -h / 2 + y + hh * sin(a)) for a in [pi * i / m for i in range(m + 1)]] + [(max(-w / 2, c - r), -h / 2), (min(w / 2, c + r), -h / 2)]
    pc([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], "skyc"); pc([(w * .24 + h * .11 * x, h * .25 + h * .11 * y) for x, y in disc(1, k.n(10, 7, 5))], "yellow", .04); pc(hill(w * .22, w * .42, h * .06, h * .40), "hill", .05); pc(hill(-w * .24, w * .52, 0, h * .34), "hill2", .09)
    if k.q < 3: x, y, a = -w * .20, -h * .16, h * .15; pc([(x - a, y - a), (x + a, y - a), (x + a, y + a * .5), (x - a, y + a * .5)], "icing", .13); pc([(x - a * 1.3, y + a * .5), (x + a * 1.3, y + a * .5), (x, y + a * 1.7)], "red", .16); x = w * .20; pc([(x - a * .16, y - a * .9), (x + a * .16, y - a * .9), (x + a * .16, y + a * .4), (x - a * .16, y + a * .4)], "log", .13); pc([(x + a * .85 * c, y + a * 1.0 + a * .95 * s_) for c, s_ in disc(1, k.n(8, 6))], "leaf", .16)
    return k
@thing("letter", "sheet")
def letter(q): # the opened letter in front of its envelope
    k = Kit(q); f = lambda sg: (lambda u, v: V3((u - .5) * 20, (v - .5) * 27 + 2.5, sg * .10 + 1.1 * abs(((v * 3) % 1) - .5) - .5 + .5 * (2 * u - 1) ** 2)); [k.grid(f(sg), k.n(4, 2, 1), k.n(6, 3, 1), "paper") for sg in (1, -1)]
    for R, z in ((BACK, .85), (rot(0), .85)): writing(k, 15, 8.0, k.n(8, 5, 3), 2.1, z, R, seed=3); q < 3 and writing(k, 7, 12.2, 1, 2, z, R, seed=1); q < 3 and heart(k, R @ V3(5.4, -10.2, z), .8, "red", R)
    e = Kit(q); card(e, 24, 15.5, "napkin2", .5, 0, 2); e.tint(lambda c, a, t: ("skyc", t)); patch(e, [(-12, 7.7), (0, -.6), (12, 7.7)], "skyc", .90, at=(0, 0, .32)); q < 3 and patch(e, [(-11.4, 7.7), (0, .2), (11.4, 7.7)], "skyc", 1.06, at=(0, 0, .40)); k.put(e, (2.4, -5.0, 1.75), rot(0, 0, -7)); k.hand = V3(-6.6, -9.5, 0); return k
@thing("zettel", "sheet")
def zettel(q):
    k = Kit(q); n = k.n(12, 4, 2); w, h = 15, 20; tear = lambda u: .55 * ((round(u * n) % 2) * 2 - 1) if q == 1 else 0
    for sg in (1, -1): k.grid(lambda u, v: V3((u - .5) * w, (v - .5) * h + (tear(u) if v > .99 else 0), sg * .08 + 1.6 * max(0, .30 - v) ** 1.5 * 6 * (.4 + u)), n, k.n(5, 2, 1), "petal" if False else "lemon", .98 if sg > 0 else 1.0)
    for R in (BACK, rot(0)):
        for j in range(k.n(4, 3, 2)):
            y = 6.4 - j * (3.6 if q == 1 else 4.6); writing(k, 7.6, y, 1, 1, .32, R, seed=j + 2, x0=-2.4)
            if q < 3: sq = V3(-4.8, y, .30); k.line([R @ (sq + V3(a, b, 0)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))], .34, "ink", up=R @ V3(0, 0, 1)) if q == 1 else patch(k, [(-1, -1), (1, -1), (1, 1), (-1, 1)], "ink", at=R @ sq, R=R); q == 1 and j < 2 and k.line([R @ (sq + V3(a, b, .06)) for a, b in ((-.8, .2), (-.1, -.7), (1.5, 1.6))], .55, "red", up=R @ V3(0, 0, 1))
    k.hand = V3(-5.0, -7.0, 0); return k
@thing("noten", "sheet")
def noten(q):
    k = card(Kit(q), 21, 28, "paper", .4, .8, 4)
    for R in (BACK, rot(0)):
        zz = lambda x: .24 + .8 * (x / 10.5) ** 2 * (1 if R[2, 2] > 0 else -1); q < 3 and writing(k, 9, 11.6, 1, 1, .55, R, "ink", x0=-4.5, lw=.7)
        for j in range(k.n(4, 3, 2)):
            y = 7.6 - j * (5.6 if q == 1 else 7.6)
            if q == 3: k.line([R @ V3(-8.8, y, .6), R @ V3(8.8, y, .6)], 2.0, "ink", up=R @ V3(0, 0, 1)); continue
            for l in range(k.n(5, 3)): k.line([R @ V3(x, y + (l - k.n(2, 1)) * k.n(.72, 1.4), zz(x) + .05) for x in ((-9.2, -4.6, 0, 4.6, 9.2) if q == 1 else (-9, 0, 9))], .17 if q == 1 else .45, "ink", up=R @ V3(0, 0, 1))
            for i in range(k.n(5, 3)): x = -5.0 + i * k.n(3.0, 5); d = (0, .8, 1.5, .4, -.5)[(i + j) % 5]; o = R @ V3(x, y + d, zz(x) + .12); patch(k, disc(.78, k.n(6, 4), .3, .75), "black", at=o, R=R); k.line([o + R @ V3(.68, 0, 0), o + R @ V3(.68, 3.0, 0)], .24 if q == 1 else .5, "black", up=R @ V3(0, 0, 1)); q == 1 and i % 2 == 0 and k.line([o + R @ V3(.68, 2.9, 0), o + R @ V3(1.7, 1.8, 0)], .5, "black", up=R @ V3(0, 0, 1))
            q == 1 and k.line([R @ V3(-8.0 + a, y + b, zz(-8) + .1) for a, b in ((0, -2.4), (.5, -2.0), (.1, 0), (.3, 2.4), (.9, 2.0), (-.8, -.2), (0, -1.3), (.9, -.6), (.2, .2))], .34, "black", up=R @ V3(0, 0, 1), n=12)
    k.hand = V3(-7.0, -10.5, 0); return k
@thing("schild", "sheet")
def schild(q): # a name badge on a ribbon
    k = Kit(q); w, h = 16, 10.6; k.put(Kit(q).shape(rrect(w, h, 1.4, k.n(3, 1, 1)), .6, "white", bev=0), (0, 0, -.3), rot(90))
    for R in (BACK, rot(0)):
        patch(k, [(-w / 2 + .5, 1.6), (w / 2 - .5, 1.6), (w / 2 - .5, h / 2 - .5), (-w / 2 + .5, h / 2 - .5)], "blue", at=R @ V3(0, 0, .34), R=R); q < 3 and writing(k, 6.4, 3.2, 1, 1, .42, R, "white", 2, -5.4, .6); c = R @ V3(-4.6, -1.9, .36); q < 3 and [patch(k, [(x, y + .6) for x, y in disc(1.15, k.n(8, 5))], "sponge3", at=c, R=R), patch(k, [(-1.9, -2.2), (1.9, -2.2), (1.5, -.9), (.7, -.4), (-.7, -.4), (-1.5, -.9)], "red", at=c, R=R)]; writing(k, 8.0, -.7, k.n(2, 2, 1), 2.4, .38, R, "ink", 5, -1.6, .75, .4)
    k.slab((0, h / 2 + .6, 0), (3.0, 1.4, .8), "steel", .2 if q == 1 else 0); P = [(-.2, 5.8, 0), (1.6, 8.6, -.5), (6.0, 8.4, -1.2), (9.0, 3.4, -1.2), (9.7, -4.6, -.9), (8.8, -11.0, -.5), (9.4, -14.6, -.3), (11.6, -16.0, -.2), (13.8, -14.4, 0), (14.0, -10.6, -.2), (12.9, -4.0, -.4), (11.7, 3.4, -.9), (8.0, 10.0, -1.0), (2.4, 10.6, -.6), (.2, 5.8, .1)]; k.line([V3(*p) for p in P], k.n(1.3, 1.5), "red", up=V3(0, 0, 1), n=k.n(30, 13, 8)); k.hand = V3(-5.4, -3.2, 0); return k
@thing("ticket", "sheet")
def ticket(q):
    k = Kit(q); w, h = 20, 9.4; m = k.n(4, 2, 1); e = [(w / 2 - (.55 if i % 2 and q < 3 else 0), -h / 2 + h * i / (2 * m)) for i in range(2 * m + 1)]; O = e + [(-x, y) for x, y in e[::-1]]; [k.grid(lambda u, v: V3(*[(lerp(-1, 1, u) * e[round(v * 2 * m)][0]), e[round(v * 2 * m)][1], sg * .14]), 1, 2 * m, "lemon") for sg in (1, -1)]
    for R in (BACK, rot(0)):
        at = lambda x, y, z=.2: R @ V3(x, y, z); patch(k, [(-w / 2 + .7, 2.2), (w / 2 - .7, 2.2), (w / 2 - .7, h / 2 - .3), (-w / 2 + .7, h / 2 - .3)], "red", at=at(0, 0), R=R); q < 3 and [patch(k, [(-.12, -.45), (.12, -.45), (.12, .45), (-.12, .45)], "ink", at=at(4.4, 1.6 - 1.5 * i, .22), R=R) for i in range(k.n(4, 2))]
        # a little train: body, windows, wheels
        x, y = -3.4, -1.1; patch(k, [(-4.6, -1.5), (3.6, -1.5), (4.6, -.6), (3.4, 1.7), (-4.6, 1.7)], "blue", at=at(x, y, .22), R=R); q < 3 and [patch(k, [(-.65, -.5), (.65, -.5), (.65, .5), (-.65, .5)], "white", at=at(x - 3.2 + i * 1.9, y + .65, .28), R=R) for i in range(k.n(4, 2))]; q < 3 and [patch(k, disc(.62, k.n(7, 5)), "ink", at=at(x + dx, y - 1.7, .28), R=R) for dx in (-2.8, 2.2)]; writing(k, 3.4, .8, k.n(3, 2, 1), 1.6, .24, R, "ink", 3, 5.4, .5, .1); q < 3 and writing(k, 9, 3.3, 1, 1, .26, R, "white", 3, -8.2, .6, .1)
    k.hand = V3(-7.6, -2.6, 0); return k
@thing("foto", "sheet")
def foto(q): # an instant picture: people in the sun
    k = Kit(q); w, h = 15.5, 18; card(k, w, h, "white", .4, .3, 2)
    for R in (BACK, rot(0)):
        a, b = 12.6, 12.0; o = V3(0, 1.8, 0); scene(k, a, b, .42, R, o)
        if q < 3: # two friends
            for x, hr, sh in ((-1.7, "coffee", "yellow"), (2.0, "sponge2", "red")): p = lambda dx, dy, z: o + R @ V3(x + dx, dy, z); patch(k, [(-2.0, -2.0), (2.0, -2.0), (1.7, 0), (.8, .7), (-.8, .7), (-1.7, 0)], sh, at=p(0, -4.0, .62), R=R); patch(k, disc(1.75, k.n(8, 6)), hr, at=p(0, -1.4, .66), R=R); patch(k, [(c, s_ - .35) for c, s_ in disc(1.35, k.n(8, 6))], "egg", at=p(0, -1.6, .70), R=R)
    k.hand = V3(-5.6, -6.4, 0); return k
@thing("postkarte", "sheet")
def postkarte(q):
    k = card(Kit(q), 22, 15, "white", .4, .3, 2); scene(k, 20.6, 13.6, .5, rot(0)); R = BACK; k.line([R @ V3(.6, 5.8, .5), R @ V3(.6, -5.8, .5)], .3, "ink", up=R @ V3(0, 0, 1)); writing(k, 8.6, 4.6, k.n(5, 3, 2), 2.0, .5, R, "ink", 2, -9.4); writing(k, 7.0, -.6, k.n(3, 2, 1), 2.0, .5, R, "ink", 4, 2.6)
    if q < 3: patch(k, [(-1.9, -2.2), (1.9, -2.2), (1.9, 2.2), (-1.9, 2.2)], "red", at=R @ V3(7.6, 4.0, .5), R=R); heart(k, R @ V3(7.6, 4.2, .56), .75, "white", R)
    k.hand = V3(-7.6, -5.2, 0); return k
@thing("phone", "sheet")
@thing("handy", "sheet")
def phone(q):
    k = Kit(q); w, h = 9.6, 19.6; k.put(Kit(q).shape(rrect(w, h, 1.7, k.n(4, 2, 1)), 1.1, "black", bev=.25 if q == 1 else 0), (0, 0, -.55), rot(90)); k.put(Kit(q).shape(rrect(w - .5, h - .5, 1.5, k.n(4, 2, 1)), .12, "mint"), (0, 0, .5), rot(90)); R = BACK; patch(k, [(x, z) for x, z in rrect(w - .9, h - .9, 1.2, k.n(3, 1, 1))], "screen", at=(0, 0, -.62), R=R)
    if q < 3: # icons, camera
        [patch(k, [(x, z) for x, z in (rrect(2, 2, .55, 2) if q == 1 else rrect(2, 2, .4, 1)[::2])], ("green", "yellow", "red", "blue", "pink", "icing", "mint", "petal2", "cabbage", "skyc", "plum", "lemon")[i], at=R @ V3(-2.7 + 2.7 * (i % 3), 4.4 - 2.8 * (i // 3), .68), R=R) for i in range(k.n(12, 6))]; patch(k, [(-1.6, -.5), (1.6, -.5), (1.6, .5), (-1.6, .5)], "white", at=R @ V3(0, 7.2, .68), R=R)
        k.put(Kit(q).shape(rrect(3.6, 3.8, .9, k.n(2, 1)), .25, "screen"), (-2.2, 6.9, .6), rot(90)); [k.put(Kit(q).lathe([(.75, 0), (.7, .25), (.45, .28, "black"), (0, .28, "black")], k.n(10, 5), "steel"), (-2.2, 6.9 + d, .82), rot(90)) for d in (-.95, .95)]
    k.hand = V3(-2.4, -5.6, 0); return k
def bound(k, w, h, t, slot, back=None):
    """A closed book standing upright, its spine on the left seen from outside (+z)."""
    k.slab((0, 0, t / 2 - .3), (w, h, .6), slot, .2 if q_(k) else 0); k.slab((0, 0, -t / 2 + .3), (w, h, .6), slot, .2 if q_(k) else 0); k.grid(lambda u, v: V3(-w / 2 - .9 * sin(pi * u) + .2, (v - .5) * h, (u - .5) * t), k.n(5, 2, 1), 1, slot, .92); k.slab((.2, 0, 0), (w - 1.0, h - 1.2, t - 1.0), "paper2", 0); return k
@thing("buch", "sheet")
def buch(q):
    k = bound(Kit(q), 17, 23, 3.6, "green"); q < 3 and [k.line([V3(x, y, 1.86) for x, y in ((-6.4, -9.8), (6.8, -9.8), (6.8, 9.8), (-6.4, 9.8), (-6.4, -9.8))], .45, "gold")]; q < 3 and [patch(k, [(x * 3.2 + .2, y * 3.2 + 1.0) for x, y in ((0, 1.25), (.32, .42), (1.2, .4), (.5, -.12), (.76, -1.0), (0, -.48), (-.76, -1.0), (-.5, -.12), (-1.2, .4), (-.32, .42))[::1]], "gold", at=(0, 0, 1.90)) if False else [patch(k, [(0, 0), (1.6 * cos(a - .5), 1.6 * sin(a - .5)), (4.2 * cos(a), 4.2 * sin(a)), (1.6 * cos(a + .5), 1.6 * sin(a + .5))], "gold", at=(.2, 1.4, 1.9)) for a in [pi / 2 + tau * i / 5 for i in range(5)]]]; q < 3 and writing(k, 8, -6.0, 1, 1, 1.9, rot(0), "gold", 2, -3.8, .8, .1); k.line([(4.6, 11.0, 0), (4.8, 12.2, .8), (4.9, 9.0, 2.0), (5.1, 5.0, 2.05)], 1.1, "red", up=V3(0, 0, 1), n=k.n(6, 3, 2)); q < 3 and [k.slab((-8.6, y, 0), (1.0, .8, 3.0), "gold", 0) for y in (-7, 7)]; k.hand = V3(-4.6, -7.6, 1.2); return k
@thing("book", "narrow")
def book(q): # open, on both hands, tilted towards the reader
    k = Kit(q); w, d = 15, 21; T = rot(-34)
    for s_ in (-1, 1):
        pg = lambda u, v, g=0.0: V3(s_ * (.1 + (w - .6) * u), 1.0 + 1.7 * sin(pi * min(1, u * 1.25 + .06)) ** .8 * (1 - .55 * u) + g, (v - .5) * (d - 1.0)); k.slab((s_ * w / 2, .3, 0), (w, .6, d), "napkin", 0); k.grid(lambda u, v: pg(u, v), k.n(8, 3, 2), 1, "paper", lambda u, v: .94 + .06 * u); [k.grid(lambda u, v: V3(*(pg(u, e) * V3(1, v, 1) + V3(0, .6 * (1 - v), 0))), k.n(8, 3, 2), 1, "paper2", .92) for e in (0, 1)]; k.grid(lambda u, v: V3(*(pg(1, u) * V3(1, v, 1) + V3(0, .6 * (1 - v), 0))), 1, 1, "paper2", .92)
        for j in range(k.n(8, 5, 3)):
            if s_ > 0 and j < k.n(4, 2, 1): continue
            z = .5 - (j + 1.0) / k.n(9, 6, 4); L = .86 if j % 4 != 3 else .55; U = (.10, .3, .5, .7, L) if q == 1 else (.12, .45, .84); U = U if s_ > 0 else tuple(U); k.line([pg(u, .5 + z, .07) for u in U], .42 if q == 1 else .9, "ink", up=V3(0, 1, 0))
        if s_ > 0 and q < 3: P = lambda x, z: pg(x, z, .08); k.face([k.vert(P(u, v), "root") for u, v in ((.14, .60), (.5, .60), (.84, .60), (.84, .93), (.5, .93), (.14, .93))], "skyc"); k.face([k.vert(P(u, v) + V3(0, .05, 0), "root") for u, v in ((.14, .60), (.5, .60), (.84, .60), (.84, .68), (.6, .76), (.4, .68), (.14, .74))], "hill"); k.face([k.vert(P(.68 + .06 * c, .85 + .045 * s2) + V3(0, .06, 0), "root") for c, s2 in disc(1, 8)], "yellow")
    k.line([(0, 2.2, d / 2), (.3, 1.2, d / 2 + .8), (.6, -2.6, d / 2 + 1.0)], 1.1, "gold", up=V3(0, 0, 1)); k.v = [T @ p for p in k.v]; k.hand, k.hand2 = T @ V3(-7.2, -.2, -3), T @ V3(7.2, -.2, -3); return k
@thing("notebook", "note", turn=rot(-30, 20, 0), side="L", other="pencil")
def notebook(q): # lies on the left hand, spiral at the top, the page upwards
    k = Kit(q); w, d = 14.5, 20; k.slab((0, .2, 0), (w, .4, d), "blue", 0); k.slab((0, .75, -.1), (w - .5, .7, d - .7), "paper", 0); q < 3 and [k.line([V3(x, 1.16, 6.4 - j * 1.9) for x in (-5.8, 5.8)], .16 if q == 1 else .35, "skyc", up=V3(0, 1, 0)) for j in range(k.n(8, 4))]
    for j in range(k.n(3, 2, 1)): k.line([V3(-5.6 + 10.4 * (1 if j < 2 else .45) * i / 10, 1.2, 6.8 - j * 1.9 + .3 * sin(i * 2.2 + j)) for i in range(0, 11, k.n(1, 5, 10))], .36 if q == 1 else .8, "ink", up=V3(0, 1, 0))
    if q < 3: [k.rod([(x + .3 * t, .55 + 1.0 * sin(a), d / 2 - .3 + 1.0 * cos(a)) for t, a in [(i / 5, tau * i / 5) for i in range(6)]], .16 if q == 1 else .3, 3, "steel", caps=(False, False)) for x in [-6 + 12 * i / k.n(8, 4) for i in range(k.n(9, 5))]]
    k.hand = V3(0, 0, -1); return k

# ========================= THINGS OF THE QUESTS =========================
def box_(k, w, h, d, slot): k.slab((0, h / 2, 0), (w, h, d), slot, .35 if q_(k) else 0); return k
@thing("paket", "front", up=1)
def paket(q): # a cardboard box with tape and a label
    k = Kit(q); w, h, d = 33, 21, 25; box_(k, w, h, d, "card"); e = .06; k.slab((0, h + .02, 0), (w + .1, .2, 4.4), "tape", 0); [k.slab((s_ * (w / 2 + .02), h - 3, 0), (.2, 6, 4.4), "tape", 0) for s_ in (-1, 1)]; q == 1 and [k.line([V3(-w / 2, h + .06, z), V3(w / 2, h + .06, z)], .25, "kraft2", .8, up=V3(0, 1, 0)) for z in (-2.35, 2.35)]
    for R, z in ((rot(0), d / 2 + e), (BACK, d / 2 + e)): patch(k, [(-5, -3.6), (5, -3.6), (5, 3.6), (-5, 3.6)], "white", at=V3(0, 12.4, 0) + R @ V3(-7.6, 0, z), R=R); q < 3 and [k.line([V3(0, 12.4 + 2.0 - j * 1.6, 0) + R @ V3(x, 0, z + .06) for x in (-11.4, -11.4 + l)], .5, "ink", up=R @ V3(0, 0, 1)) for j, l in enumerate((6, 7.4, 4.6))]; [[patch(k, [(-1.7, 1.2), (1.7, 1.2), (0, 3.6)][::1], "ink", at=V3(0, 13.4, 0) + R @ V3(x, 0, z), R=R), patch(k, [(-.6, -2.4), (.6, -2.4), (.6, 1.25), (-.6, 1.25)], "ink", at=V3(0, 13.4, 0) + R @ V3(x, 0, z), R=R)] for x in (7.0, 12.0)]
    k.hand, k.hand2 = V3(-10.4, 0, -6), V3(10.4, 0, -6); return k
@thing("parcel", "narrow", up=1)
def parcel(q): # brown paper, string and a bow
    k = Kit(q); w, h, d = 27, 15, 19; box_(k, w, h, d, "kraft"); e = .3
    for s_ in (-1, 1): # the folded ends: a flap from below over the one from above
        R = rot(0, 90 * s_); o = V3(s_ * (w / 2 + .05), 0, 0); P = [(-d / 2 + .3, .3), (-d * .17, h * .56), (d * .17, h * .56), (d / 2 - .3, .3)]; q < 3 and patch(k, P[::-1], "kraft", 1.07, at=o, R=R); q == 1 and [k.line([o + R @ V3(x, y, .05) for x, y in L], .22, "kraft2", up=R @ V3(0, 0, 1)) for L in (P, [(-d / 2 + .3, h - .3), (-d * .17, h * .56)], [(d / 2 - .3, h - .3), (d * .17, h * .56)])]
    k.rod([(w / 2 + e, h + e, 0), (-w / 2 - e, h + e, 0), (-w / 2 - e, -e * .5, 0), (w / 2 + e, -e * .5, 0), (w / 2 + e, h + e, 0)], .38, k.n(5, 3, 3), "napkin", caps=(False, False)); k.rod([(2, h + e, d / 2 + e), (2, h + e, -d / 2 - e), (2, -e * .5, -d / 2 - e), (2, -e * .5, d / 2 + e), (2, h + e, d / 2 + e)], .38, k.n(5, 3, 3), "napkin", caps=(False, False))
    for s_ in (-1, 1): k.rod([(2, h + .7, 0), (2 + s_ * 3.4, h + 2.6, 1.0), (2 + s_ * 5.2, h + 1.2, 1.6), (2 + s_ * 3.0, h + .6, .8), (2, h + .7, 0)], .36, k.n(4, 3, 3), "napkin", n=k.n(9, 5, 4)); k.rod([(2, h + .7, 0), (2 + s_ * 1.6, h + .9, 2.4), (2 + s_ * 3.6, h + .5, 5.0)], .36, k.n(4, 3, 3), "napkin", n=k.n(4, 2, 2))
    k.ball(.75, k.n(6, 4, 4), k.n(4, 3, 2), "napkin", at=(2, h + .9, 0)); t = Kit(q); patch(t, [(-3.4, -2.2), (3.4, -2.2), (4.6, 0), (3.4, 2.2), (-3.4, 2.2)], "white"); q < 3 and writing(t, 5, .7, 2, 1.6, .06, rot(0), "ink", 2, -2.8, .4, .12); k.put(t, (-6.4, h + .12, 3.6), rot(0, 20) @ rot(-90)); s2 = Kit(q); patch(s2, [(-1.8, -2.1), (1.8, -2.1), (1.8, 2.1), (-1.8, 2.1)], "blue"); q < 3 and heart(s2, (0, .2, .05), .6, "white", rot(0)); k.put(s2, (9.6, h + .1, -5.4), rot(-90)); k.hand, k.hand2 = V3(-7.2, 0, -3), V3(7.2, 0, -3); return k
@thing("vase", "narrow", up=1)
def vase(q):
    k = Kit(q); n = k.n(22, 10, 7); P = [(0, 0), (4.4, 0), (4.6, .8), (4.0, 1.8), (6.4, 6.0), (8.0, 11.0), (8.1, 13.4), (7.6, 15.8), (6.0, 18.6), (3.9, 21.4), (3.4, 23.6), (4.2, 26.0), (4.9, 27.0), (4.4, 27.2), (3.2, 24.6), (0, 23.0)]; C = [None, None, None, None, None, "clayB", "white", "clayB", None, None, "white", "clayB", None, None, None, None]
    k.lathe([(r, y, c or "clayB") for (r, y), c in zip(P, C)] if q == 1 else [(4.4, 0), (4.0, 1.8), (8.0, 11.0), (8.0, 13.6, "white"), (7.4, 15.8, "clayB"), (3.6, 22.6), (4.9, 27), (0, 24)], n, "clayB")
    if q == 1: [k.leaf([V3(8.22 * cos(a + d), 12.2 + e, 8.22 * sin(a + d)) for d, e in ((-.13, 0), (0, 0), (.13, 0))], 1.7, "clayB", n=2, up=V3(cos(a), 0, sin(a)), fold=0) for a in [tau * i / 11 for i in range(11)]]
    for s_ in (-1, 1): k.rod([(s_ * 3.6, 23.6, 0), (s_ * 7.4, 23.4, 0), (s_ * 8.6, 19.6, 0), (s_ * 6.8, 16.6, 0)], .72, k.n(6, 4, 3), "clayB", n=k.n(9, 5, 4))
    k.hand, k.hand2 = V3(-6.0, 0, -1), V3(6.0, 0, -1); return k
@thing("lampe", "narrow", up=1)
def lampe(q):
    k = Kit(q); n = k.n(22, 10, 7); k.lathe([(0, 0), (6.8, 0), (7.0, .8), (6.0, 1.7), (2.2, 2.6), (1.5, 4.0), (3.0, 7.0), (3.4, 9.4), (2.4, 12.4), (1.0, 14.4), (.9, 17.0, "brass"), (0, 17, "brass")] if q == 1 else [(6.9, 0), (6, 1.7), (1.8, 3.6), (3.3, 9), (.9, 15), (0, 15)], k.n(16, 8, 6), "mint"); k.rod([(0, 16, 0), (0, 31, 0)], .5, k.n(6, 4, 3), "brass"); q < 3 and k.ball((2.2, 2.8, 2.2), k.n(8, 5), k.n(5, 3), "vanilla", at=(0, 20.0, 0)); k.lathe([(11.0, 15.4, "red"), (11.0, 16.6, "red"), (6.4, 30.4, "lampS"), (6.2, 31.4, "red"), (6.0, 31.4, "red"), (10.7, 15.6, "lampS", .92)] if q == 1 else [(11.0, 15.4), (6.3, 31.2, "lampS"), (0, 30.8, "lampS")], n, "lampS", wob=(lambda a, r, y: 1 + .012 * cos(a * n / 2)) if q == 1 else None); k.ball(.9, k.n(7, 4, 4), k.n(4, 3, 2), "brass", at=(0, 32.0, 0)); q < 3 and [k.rod([(4.2, 21, 2.0), (4.4, 13.4, 2.4)], .12 if q == 1 else .25, 3, "brass"), k.ball(.55, 5, 3, "brass", at=(4.4, 13.0, 2.4))]; q < 3 and k.rod([(0, .8, -6.6), (3.6, .4, -8.6), (8.6, -2.0, -7.0), (10.0, -7.0, -5.0), (9.6, -11, -4.4)], .3, 3, "black", n=k.n(10, 5)); q == 1 and k.slab((9.6, -11.8, -4.4), (1.6, 2.4, 1.2), "black", .2); k.hand, k.hand2 = V3(-6.0, 0, -1), V3(6.0, 0, -1); return k
@thing("bild", "narrow", up=1)
def bild(q): # a framed landscape, the picture looking forwards; the frame is one moulding, mitred at the corners
    k = Kit(q); w, h = 34, 26; c = h / 2; F = [(3.4, .2, "wood3"), (3.2, .9, "gold"), (2.5, 1.0, "gold"), (2.3, .7, "wood3"), (1.9, .8, "wood3"), (1.3, 2.0, "gold"), (.5, 1.8, "gold"), (0, .9, "gold"), (0, -1.0, "gold")] if q == 1 else [(3.4, .2, "gold"), (2.2, .9, "wood3"), (.9, 1.9, "gold"), (0, -1.0, "gold")]
    L = [[k.vert(V3(sx * (w / 2 - d), c + sy * (h / 2 - d), z), "root") for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for d, z, _ in F]
    for a, b, (_, _, sl) in zip(L, L[1:], F[1:]): [k.face((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]), sl, 1.0 + .06 * (i == 2) - .05 * (i == 0)) for i in range(4)]
    scene(k, w - 6.4, h - 6.4, .25, rot(0), (0, c, 0)); k.grid(lambda u, v: V3((u - .5) * w, v * h, -1.0), 1, 1, "kraft"); q < 3 and k.line([V3(-10, h - 5, -1.1), V3(0, h - 2.6, -1.4), V3(10, h - 5, -1.1)], .35, "string", up=V3(0, 0, -1)); k.hand, k.hand2 = V3(-7.2, 0, .3), V3(7.2, 0, .3); return k
@thing("tasche", "side", up=1)
def tasche(q): # a leather handbag, long side forwards
    k = Kit(q); w, h, d = 29, 20, 10; n = k.n(18, 8, 6); sq = lambda a, r, y: (abs(cos(a)) ** 5 + abs(sin(a)) ** 5) ** -.2; k.lathe([(0, 0), (w * .47, 0), (w * .5, 1.2), (w * .49, h * .5), (w * .44, h * .88), (w * .41, h), (0, h * .98)] if q == 1 else [(w * .48, 0), (w * .49, h * .5), (w * .42, h), (0, h)], n, "tan", sq=(1, d / w), wob=sq)
    k.grid(lambda u, v: V3((2 * u - 1) * w * (.405 + .035 * min(1, v * 1.5)) * (1 if v < .7 else 1 - .28 * ((v - .7) / .3) ** 2), h + .35 - (h * .60) * max(0, v - .28) / .72 - .0, lerp(-3.8, 5.35, min(1, v / .28)) + .55 * max(0, v - .28) * 1.2 + .15), k.n(10, 4, 2), k.n(8, 4, 3), "leather2" if False else "tan", .88); q < 3 and k.slab((0, 8.8, 6.3), (3.4, 4.2, .9), "gold", .25); q == 1 and k.slab((0, 8.8, 6.75), (1.4, 1.6, .4), "tan", .1, .8); q == 1 and k.line([V3((2 * u - 1) * w * .435 * (1 if v < .7 else 1 - .28 * ((v - .7) / .3) ** 2) * .95, h + .5 - (h * .60) * max(0, v - .28) / .72 * .95, 5.35 + .55 * max(0, v - .28) * 1.2 + .32) for u, v in ((0, .36), (0, .55), (0, .75), (.04, .95), (.25, .985), (.5, .985), (.75, .985), (.96, .95), (1, .75), (1, .55), (1, .36))], .28, "string", up=V3(0, 0, 1))
    for z in (-2.2, 2.2): k.rod([(-7.6, h - .6, z * 1.2), (-7.2, h + 5.0, z), (-4.6, h + 11.0, z * .5), (0, h + 13.2, z * .3), (4.6, h + 11.0, z * .5), (7.2, h + 5.0, z), (7.6, h - .6, z * 1.2)], .72, k.n(6, 4, 3), "leather2", n=k.n(15, 7, 5)); q < 3 and [k.put(Kit(q).lathe([(1.3, -.3), (1.3, .3), (0, .4)], k.n(9, 5), "gold"), (x, h + .4, z * 1.25), rot(0, 0, 0)) for x in (-7.6, 7.6)]
    T = rot(0, 90); k.v = [T @ p for p in k.v]; k.tex("box", 1); k.hand = V3(0, h + 13.2, 0); return k
@thing("hut", "narrow", up=1)
def hut(q): # a straw hat with a ribbon and flowers
    k = Kit(q); n = k.n(28, 11, 8); br = lambda a, r, y: 1 + (.035 * sin(a * 2 + .6) if r > 10 else 0); k.lathe([(9.6, 3.2), (13.4, 2.6), (17.6, 1.2), (18.2, 1.6), (13.6, 3.3), (9.8, 4.0), (9.4, 5.0, "red"), (9.2, 7.6, "red"), (8.9, 9.8, "wicker"), (7.6, 12.2, "wicker"), (4.6, 13.4, "wicker"), (0, 13.6, "wicker")] if q == 1 else [(9.6, 3), (18, 1.3), (9.8, 4.0), (9.2, 7.6, "red"), (8.0, 12, "wicker"), (0, 13.6, "wicker")], n, "wicker", wob=br, sq=(1, 1.08)); k.tex("cyl", 1, only=("wicker",)); q == 1 and [k.__setattr__("v", [p + V3(0, 1.1 * sin(2 * math.atan2(p[2], p[0]) + 1) * max(0, (math.hypot(p[0], p[2]) - 11) / 7), 0) for p in k.v])]
    for i, (a, c) in enumerate(((1.15, "icing"), (1.62, "petal"), (2.05, "icing"))[:k.n(3, 2, 1)]): o = Kit(q); m = k.n(6, 5, 4); [o.leaf([(0, .1, 0), (1.3 * cos(b), .5, 1.3 * sin(b)), (2.5 * cos(b), .2, 2.5 * sin(b))], 1.7, c, n=k.n(3, 1, 1)) for b in [tau * j / m for j in range(m)]]; o.ball(.75, k.n(6, 4, 4), k.n(3, 2, 2), "corn" if c == "icing" else "bark", at=(0, .5, 0)); k.put(o, (9.9 * cos(a), 6.2, 10.6 * sin(a)), dirs((cos(a), .25, sin(a))))
    q < 3 and [k.leaf([V3(9.8 * cos(a), 5.8, 10.6 * sin(a)), V3(10.6 * cos(a + d), 5.4, 11.4 * sin(a + d)), V3(10.4 * cos(a + 2 * d), 4.8, 11.2 * sin(a + 2 * d))], 1.8, "leaf", n=k.n(3, 1), up=V3(cos(a), 0, sin(a))) for a, d in ((1.0, -.16), (2.2, .16))]; k.hand, k.hand2 = V3(-7.2, 2.6, -11), V3(7.2, 2.6, -11); return k
@thing("klingel", "flat", up=1)
def klingel(q): # a bicycle bell
    k = Kit(q); n = k.n(22, 10, 7); k.lathe([(2.0, 0, "black"), (2.2, 1.6, "black"), (5.6, 2.4, "steel"), (5.9, 2.8, "steel"), (5.7, 3.2, "chrome"), (6.6, 3.2, "chrome"), (6.7, 3.8, "chrome"), (6.2, 6.0, "chrome"), (4.6, 7.9, "chrome"), (2.2, 8.9, "chrome"), (0, 9.1, "chrome")] if q == 1 else [(2, 0, "black"), (5.8, 2.6, "steel"), (6.6, 3.4, "chrome"), (4.8, 7.8, "chrome"), (0, 9.1, "chrome")], n, "chrome"); k.put(Kit(q).lathe([(1.1, 0), (1.0, .7), (0, .9)], k.n(9, 5, 4), "brass"), (0, 8.9, 0)); k.rod([(4.6, 2.6, 2.6), (6.6, 2.4, 4.6), (8.6, 2.6, 5.6)], .55, k.n(5, 3, 3), "steel", n=k.n(4, 2, 2), flat=.6); k.ball((1.4, .8, 1.1), k.n(8, 5, 4), k.n(4, 3, 2), "red", at=(9.0, 2.8, 5.8)); k.rod([V3(0, 0 + 2.6 * sin(a) - 1.6 + 0, 2.6 * cos(a)) for a in [pi * (.12 + .76 * i / 6) + pi for i in range(7)]], .75, k.n(5, 3, 3), "black", flat=2.0, up=V3(0, 1, 0)) if False else None; q < 3 and k.slab((0, .3, 0), (5.4, 1.0, 3.0), "black", .3); return k
@thing("medizin", "flat", up=1)
def medizin(q):
    k = plate(Kit(q), 11, "china", "mint", 18); k.put(bottle(Kit(q), 3.5, 14.5, "brownG", .52, "white", .60, 14), (-3.4, 1.0, -.6)); label(o := Kit(q), 3.5, 3.0, 8.2, "white", (0, 180)); k.put(o, (-3.4, 1.0, -.6)); cross = lambda k_, at, R, s_: [patch(k_, [(-a * s_, -b * s_), (a * s_, -b * s_), (a * s_, b * s_), (-a * s_, b * s_)], "green", at=np.array(at) + R @ V3(0, 0, .02 * j), R=R) for j, (a, b) in enumerate(((.5, 1.5), (1.5, .5)))]; cross(k, (-3.4, 6.6, 3.05), rot(0), 1.2); b = Kit(q); b.slab((0, 3.4, 0), (7.6, 6.8, 3.6), "white", 0); b.slab((0, 1.1, 0), (7.7, 1.2, 3.7), "mint", 0); [cross(b, R @ V3(0, 4.3, 1.86), R, 1.25) for R in (rot(0), BACK)[:k.n(2, 2, 1)]]; k.put(b, (4.4, 1.0, -1.0), rot(0, -16)); q < 3 and [k.ball((1.3, .65, .65), k.n(8, 5), k.n(4, 3), "red", at=(x, 1.7, z)) for x, z in ((-.4, 5.4), (2.6, 6.2))]; q == 1 and [k.ball((.68, .67, .67), 8, 4, "white", at=(x - .7, 1.7, z)) for x, z in ((-.4, 5.4), (2.6, 6.2))]; return k
@thing("breadbag", "side", up=1)
def breadbag(q): # a cloth bag with bread in it
    k = Kit(q); w, h, d = 25, 24, 10; n = k.n(20, 9, 7); f = noise(5, .035, 1.5); sq = lambda a, r, y: (abs(cos(a)) ** 4 + abs(sin(a)) ** 4) ** -.25 * f(V3(cos(a) * 1.3, y / 9, sin(a) * 1.3)); r = w / 2; k.lathe([(0, 0), (r * .84, 0), (r * .98, 2.0), (r, h * .3), (r * 1.0, h * .32, "canvasB"), (r * .99, h * .42, "canvasB"), (r * .99, h * .44, "linen"), (r * .97, h * .48, "linen"), (r * .97, h * .54, "canvasB"), (r * .97, h * .56, "linen"), (r * 1.0, h * .9, "linen"), (r * 1.02, h, "linen"), (r * .95, h, "linen"), (r * .9, h * .8, "linen", .8), (0, h * .75, "linen", .6)] if q == 1 else [(r * .9, 0), (r, h * .32), (r, h * .5, "canvasB"), (r, h, "linen"), (r * .9, h * .85, "linen", .8), (0, h * .8, "linen", .6)], n, "linen", sq=(1, d / w), wob=sq); k.tex("cyl", 1)
    for z in (-3.6, 3.6): k.rod([(-6.4, h * .92, z * 1.32), (-6.0, h + 6, z), (-3.4, h + 12.4, z * .35), (0, h + 14.2, z * .16), (3.4, h + 12.4, z * .35), (6.0, h + 6, z), (6.4, h * .92, z * 1.32)], 1.05, k.n(5, 3, 3), "canvasB", n=k.n(13, 7, 5), flat=.45, up=V3(0, 0, 1))
    k.put(loaf(q, 40, 6.4, 6.4, "crust", "crust2", 2, .02, 6, nu=9, nv=9), (10.8, h - 2.0, -1.2), rot(0, 0, 70)); k.put(loaf(q, 36, 6.0, 6.0, "baked", "crust2", 6, .02, 5, nu=9, nv=8), (-5.0, h - 2.6, 1.0), rot(0, 0, 106)); T = rot(0, 90); k.v = [T @ p for p in k.v]; k.hand = V3(0, h + 14.2, 0); return k
@thing("picknickkorb", "side", up=1)
def picknickkorb(q): # a lidded basket, long side forwards, cloth and a bottle looking out
    k = Kit(q); w, h, d = 32, 16, 19; n = k.n(24, 10, 7); sq = lambda a, r, y: (abs(cos(a)) ** 6 + abs(sin(a)) ** 6) ** (-1 / 6); r = w / 2; o = (1, d / w); k.lathe([(0, 0), (r * .90, 0), (r * .93, .8), (r * .98, h * .92), (r, h)] if q == 1 else [(r * .91, 0), (r, h)], n, "wicker", sq=o, wob=sq).tex("cyl", 1); k.rod([V3(r * .99 * cos(a) * sq(a, 1, 0), h + .1, r * .99 * o[1] * sin(a) * sq(a, 1, 0)) for a in [tau * i / 24 for i in range(25)]] if q == 1 else [V3(r * .99 * cos(a) * sq(a, 1, 0), h, r * .99 * o[1] * sin(a) * sq(a, 1, 0)) for a in [tau * i / 8 for i in range(9)]], .95, 4 if q == 1 else 3, "wicker2", caps=(False, False))
    m = k.n(12, 6, 3); k.grid(lambda u, v: V3((u - .5) * 23, h + .9 + 1.5 * (1 - abs(2 * v - 1)) + (.4 * sin(u * 21) if q == 1 else 0) - (7.6 * max(0, abs(2 * v - 1) - .52) * (1 + .5 * abs(2 * u - 1))) * 1.5, (2 * v - 1) * (d / 2 + 1.8)), m, k.n(8, 4, 4), lambda u, v: "napkin" if (int(u * m) + int(v * k.n(8, 4, 4))) % 2 else "napkin2").__class__
    for s_ in (-1, 1): L = Kit(q); L.grid(lambda u, v: V3(s_ * (1.2 + 14.8 * u), .5 + .8 * sin(pi * u), (v - .5) * (d + 1.6)), k.n(4, 2, 1), 1, "wicker"); L.grid(lambda u, v: V3(s_ * (1.2 + 14.8 * u), -.4, (v - .5) * (d + 1.6)), 1, 1, "wicker", .8); L.tex("box", 0); L.rod([(s_ * 1.2, .2, -d / 2 - .8), (s_ * 16, .2, -d / 2 - .8), (s_ * 16, .2, d / 2 + .8), (s_ * 1.2, .2, d / 2 + .8)], .7, k.n(4, 3, 3), "wicker2"); k.put(L, (0, h + 1.4, 0), rot(0, 0, s_ * (20 if s_ > 0 else 5)))
    k.put(bottle(Kit(q), 3.0, 22, "redcab", .40, "gold", n=12), (4.6, 5.5, -1.2), rot(6, 0, -30)); k.put(loaf(q, 20, 5.6, 5.6, "crust", "crust2", 2, .02, 3, nu=8, nv=6), (11, h + 1.0, 4.2), rot(0, 14, 26)); P = [(0, h - 2 + 19.0 * sin(a) ** .85, -10.2 * cos(a)) for a in [pi * i / 14 for i in range(15)]]; k.rope(P, .85, "wicker2", n=19); top = spline(P, 33)[12:21]; k.rod(top, 1.25, k.n(7, 4, 3), "reed", n=k.n(5, 3, 2), flat=.9); T = rot(0, 90); k.v = [T @ p for p in k.v]; k.hand = T @ top[4]; return k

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
    opt, ids = _args(a); Q = People(); clip, t = opt.get("clip", "idle"), float(opt.get("t", 0)); out, lab = Kit(), []; views = [float(x) for x in opt.get("turns", "-35,150").split(",")]; who = opt.get("who", "kid,woman,heavy,man,old").split(","); x = 0; n = len(who) * len(views)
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
def palm(a):
    """How high fingers and thumb stand out of a flat palm: highest point of each part for some bends of the thumb (in the hand's own directions: along the fingers, to the thumb, out of the palm)."""
    Q = People(); W_ = np.array(Q.body.w); J0 = J["handL"]
    for c in ((-.15, -.08, .1), (-.12, 0, .1), (-.05, 0, .1)):
        for th in (-2.4, -2.0, -1.6, -1.2, -.8, -.4, 0, .4):
            L, hp, _ = rig.solve(dict(footL=dict(at=(0, 0, 0)), footR=dict(at=(0, 0, 0)), armR=loose(0), armL=reach((0, -.9, .8), (-.1, .02, 1), (1, 0, .1), "flat") | dict(curl=(c[0], c[1], th), index=(c[0], c[1])))); G, X = rig.fk(L, hp); P = np.array(Q.body.v); out = np.zeros_like(P)
            for i, b in enumerate(BONES): out += W_[:, i:i + 1] * ((P - J[b]) @ G[b].T + X[b])
            H = G["handL"]; ax = [H @ AD, H @ V3(0, 0, 1), H @ PN]; K = np.stack([(out - X["handL"]) @ x for x in ax], axis=1); r = {}
            for n, bs in (("thumb", ("thumbL",)), ("fingers", ("indxL", "indtL", "fingL", "tipL")), ("palm", ("handL",))): m = W_[:, [BI[b] for b in bs]].sum(axis=1) > .5; k = K[m][np.argmax(K[m][:, 2])]; r[n] = [round(float(v), 3) for v in k]
            print(c[:2], th, r, flush=True)
def poses(a):
    """The clips "hold_…" of HOLDS, written with the lead's own build script."""
    import types, clips
    M = types.ModuleType("clips_props"); M.CLIPS = {"hold_" + n: dict(fn=(lambda t, n=n: pose(n, t)), dur=2.0, loop=True, fps=6, meta=dict(hold=1)) for n in HOLDS}; OWNER.update({"clip:" + n: "clips_props" for n in M.CLIPS}); sys.modules["clips_props"] = M; sys.argv = [sys.argv[0], "--", "clips_props"]; import build
if __name__ == "__main__":
    import props_all; a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    for x in a[0].split("+"): getattr(props_all, {"look": "look", "worn": "worn", "poses": "poses", "check": "check", "palm": "palm"}[x])(a[1:])
