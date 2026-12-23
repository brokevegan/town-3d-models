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

# ---------- how things are held ----------
def hand(f, th): f = unit(V3(*f)); th = unit(V3(*th) - f * np.dot(V3(*th), f)); return dict(fing=f, back=np.cross(th, f))      # f: from the wrist to the knuckles, th: out of the fist at the thumb
GRIP = { # how the fingers close: (fingers, tips, thumb), index finger, where the held thing lies in the hand (along the fingers, to the thumb, out of the palm)
    "fist": ((.35, .80, .6), (.15, .95), (.32, 0, .125)), "neck": ((.2, .6, 1.2), (.2, .6), (.30, 0, .165)), "glass": ((.2, .4, 1.7), (.2, .4), (.28, 0, .235)), "flat": ((-.15, -.08, .1), (-.12, -.06), (.30, 0, .085)), "sheet": ((.10, .30, .9), (.08, .34), (.42, .03, .125)), "pen": ((.7, .6, .5), (.45, .75), (.36, .10, .13))}
def reach(off, f, th, grip, pole=(.30, -.8, -.7), clav=(0, 0)): g = GRIP[grip]; return dict(at=SH + V3(*off), pole=pole, clav=clav, curl=g[0], index=g[1], **hand(f, th))
def loose(t, k=1): at, pole = rig.fk_arm(.02 * k, .15, .34, .32); return dict(at=at, pole=pole, wrist=(.10, 0, 0), curl=(.34, .40, .25))
SHAFT = unit(V3(-.10, .74, -.66)); s_ = lambda t, a=.012, ph=0.0: a * sin(tau * (t + ph))
def _over(t): # a long shaft over the shoulder: the hand in front, thumb along the shaft
    return reach((.03, -.46 + s_(t), .56), np.cross((1, 0, .12), SHAFT), SHAFT, "fist", (.5, -1, -.2))
_side = lambda t: reach((.52 + s_(t), -1.63, .10 + s_(t, .02, .2)), (.10, -1, .04), (0, .04, 1), "fist", (.3, 0, -1)); _front = lambda t: reach((-.25, -.92 + s_(t), .66), (-.10, .02, 1), (1, 0, .1), "flat", (.45, -.7, -.7)); _one = lambda t: reach((-.06, -.74 + s_(t), .84), (-.30, .10, 1), (0, 1, 0), "fist")
HOLDS = { # name -> arms, pose of (right, left) arm for a moment t (both written for the left side, the right one is mirrored), the grip, how the thing is turned
    "side": ("R", lambda t: (_side(t), None), "fist", None),
    "front": ("LR", lambda t: (_front(t), _front(t)), "flat", None),
    "one": ("R", lambda t: (_one(t), None), "fist", None),
    "glass": ("R", lambda t: (reach((-.06, -.80 + s_(t), .80), (-.35, .05, 1), (0, 1, 0), "glass"), None), "glass", None),
    "neck": ("R", lambda t: (reach((-.06, -.80 + s_(t), .80), (-.35, .05, 1), (0, 1, 0), "neck"), None), "neck", None),
    "flat": ("R", lambda t: (reach((.0, -.84 + s_(t), .64), (-.22, .02, 1), (1, 0, .2), "flat", (.45, -.8, -.6)), None), "flat", None),
    "sheet": ("R", lambda t: (reach((-.20, -.66 + s_(t), .72), (-.42, .62, .62), (.75, .55, .1), "sheet"), None), "sheet", "palm"),
    "shoulder": ("R", lambda t: (_over(t), None), "fist", "thumb"),
    "high": ("R", lambda t: (reach((-.10, -.52 + s_(t), .62), (-.40, .25, 1), (0, 1, 0), "fist"), None), "fist", None),
}
def pose(name, t=0.0, base=None):
    r, l = HOLDS[name][1](t); z = (0, 0, 0); return dict(base or dict(footL=dict(at=z), footR=dict(at=z)), armR=r or loose(t), armL=l or loose(t))
def seat(name, k, turn=None):
    """meta["grip"]: where a thing sits on the hand bone, so that its point k.hand lies in the grip."""
    arms, _, g, T = HOLDS[name]; T = turn if turn is not None else T if T is not None else np.eye(3); L, hp, _ = rig.solve(pose(name)); G, _ = rig.fk(L, hp); s = "R" if "R" in arms else "L"; mx = V3(-1, 1, 1) if s == "R" else V3(1, 1, 1); x, y, z = GRIP[g][2]; c = (AD * x + V3(0, 0, y) + PN * z) * mx; r4 = lambda a: [round(float(v), 4) for v in a]
    if isinstance(T, str): # "thumb": +y runs out of the fist at the thumb, +z towards the fingers; "palm": the thing lies flat in the hand, its -z side faces the palm's way (to the person)
        H = G["hand" + s]; th, fi, out = H @ V3(0, 0, 1), H @ (AD * mx), H @ (PN * mx); yy, zz = (th, fi) if T == "thumb" else (unit(V3(0, 1, 0) + out * -out[1]), -out); T = np.column_stack([np.cross(yy, zz), yy, zz])
    R = G["hand" + s].T @ T; h = np.array(k.hand, float) * CM; m = dict(bone="hand" + s, at=r4(c - R @ h), turn=r4(rig.quat(R)), pose="hold_" + name, arms=arms, hand=r4(h))
    if k.hand2 is not None: m["hand2"] = r4(np.array(k.hand2) * CM)
    if arms == "LR" and k.hand2 is not None: m["palm"] = r4(c); m["palm2"] = r4(c * V3(-1, 1, 1))      # it lies on both palms: the app puts it in the middle between them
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
    tidy(k); turned_out(k); seen(k); tidy(k); n = sum(len(f) - 2 for f in k.f); k.raw = n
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
def thing(id, hold, turn=None, up=0, other=None, **kw):
    """Registers prop:<id>. up: 1 = always upright, however the arm moves; other: a second thing for the other hand."""
    def deco(fn): THINGS[id] = (lambda q: fn(q, **kw), hold, turn, up, other); OWNER["prop:" + id] = "props_all"; PARTS["prop:" + id] = lambda B, q: part_of(B, id, q); return fn
    return deco
def make(id, q): return finish(THINGS[id][0](q), q)
def part_of(B, id, q):
    if q == 0: return None      # the app shows level 1 in the hand of the player too
    fn, hold, turn, up, other = THINGS[id]; k = make(id, q); g = seat(hold, k, turn); meta = paint(k, q); g.update({"up": up} if up else {}, **({"with": other} if other else {})); V = np.array(k.v) * CM; k.v = list(V); B.bind = lambda P: (np.zeros((len(P), 4), int), np.tile([255, 0, 0, 0], (len(P), 1)))      # (nothing moves it but the hand)
    meta["grip"] = g; meta["box"] = [round(float(x), 3) for x in (*V.min(axis=0), *V.max(axis=0))]
    if len(k.f) > LIMIT[q]: print("   TOO MANY triangles:", id, q, len(k.f), flush=True)
    return k, dict(corner=[u or [(0, 0)] * 3 for u in k.u], asis=True, aodist=.38, meta=meta)

# ========================= CONTAINERS =========================
def basket(k, r=13, h=12, high=20, liner=None):
    """A round wicker basket: staves, a plaited rim, a handle of twisted cane with a bound grip. Contents lie at about y = h - 1."""
    seg = k.n(24, 9, 7); wave = lambda a, rr, y: 1 + (.016 * math.cos(a * seg / 2) if k.q == 1 else 0)
    k.lathe([(r * .62, 0), (r * .70, .6), (r * .86, h * .45), (r * .97, h * .92), (r, h)] if k.q == 1 else [(r * .62, 0), (r * .85, h * .45), (r, h)], seg, "wicker", wob=wave); k.lathe([(r * .94, h), (r * .82, h * .5), (r * .6, 1.2), (0, 1.0)] if k.q == 1 else [(r * .94, h), (0, h * .35)], seg, "wicker", .72); k.tex("cyl", 1)
    k.rope(circle(r * .985, h + .2, 32), 1.25, "wicker2", n=33); P = arch(r * .95, high, h - 1.5, 11, e=.8); k.rope(P, .75, "wicker2", n=19)
    top = [p for p in spline(P, 33)][12:21]; k.rod(top, 1.25, k.n(7, 4, 3), "reed", n=k.n(5, 3, 2), flat=.9); k.hand = top[4]; return k
def tomato(q, s=1.0, seed=1):
    k = Kit(q); r = 3.7 * s; f = noise(seed, .05); ribs = lambda d: f(d) * (1 + .05 * math.cos(5 * math.atan2(d[2], d[0])) * max(0, d[1])) * (1 - .16 * max(0, d[1]) ** 8)
    k.ball((r, r * .84, r), k.n(10, 6, 5), k.n(6, 4, 3), "tomato", wob=ribs)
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
    k = Kit(q); w, h = 21, 14.5; puff = lambda x, y: .5 * (1 - (2 * x / w) ** 4) * (1 - (2 * y / h) ** 4)
    for s in (1, -1): k.grid(lambda u, v: V3((u - .5) * w, (v - .5) * h, s * (.12 + puff((u - .5) * w, (v - .5) * h))), k.n(8, 2, 1), k.n(6, 2, 1), "paper")
    # the side with the address (towards the person): stamp, postmark, lines of writing
    if q < 3: k.slab((-7.4, 3.9, -.62), (3.6, 4.4, .14), "white", 0); k.slab((-7.4, 3.9, -.68), (2.8, 3.6, .16), "blue", 0)
    if q == 1:
        k.put(Kit(q).lathe([(1.0, 0), (1.0, .06), (0, .06)], 8, "yellow"), (-7.4, 4.1, -.76), rot(-90))
        for j in range(3): k.line([(-3.2 + .4 * x - .0, 4.8 - j * 1.3 + .35 * sin(x * 1.5), -.72) for x in range(-6, 9)], .28, "ink", up=V3(0, 0, -1))
        for j, l in enumerate((9.5, 8, 6)): k.line([(6 - l * i / 12 , -.4 - j * 2.2 + .30 * sin(i * 2.3 + j), -.72) for i in range(13)], .42, "ink", up=V3(0, 0, -1))
    elif q == 2: [k.slab((3 - j, -.6 - j * 2.4, -.62), (8 - j, .7, .1), "ink", 0) for j in range(2)]
    # the back: the pointed flap and a red seal
    tip = V3(0, -1.6, .95); A, B_, C = V3(-w / 2 + .2, h / 2, .16), V3(w / 2 - .2, h / 2, .16), tip; mid = V3(0, h / 2, .30); i = [k.vert(p, "root") for p in (A, mid, B_, tip, V3(-w / 4, 2.4, .72), V3(w / 4, 2.4, .72), V3(0, 2.6, .86))]; f = [(i[0], i[4], i[6], i[1]), (i[1], i[6], i[5], i[2]), (i[4], i[3], i[6]), (i[6], i[3], i[5])]
    for x in f: k.face(x, "paper2" if q > 1 else "paper", .96)
    if q == 1: d = V3(0, -.18, -.12); lo = [k.vert(k.v[j] + d, "root") for j in (i[0], i[4], i[3], i[5], i[2])]; hi = (i[0], i[4], i[3], i[5], i[2]); [k.face((hi[a], lo[a], lo[a + 1], hi[a + 1]), "paper2", .8) for a in range(4)]
    k.put(Kit(q).lathe([(1.9, 0), (2.0, .3), (1.5, .55), (1.3, .42), (0, .40)] if q == 1 else [(1.9, 0), (1.6, .5), (0, .5)], k.n(14, 6, 4), "red", wob=lambda a, r, y: 1 + .05 * sin(a * 3) + .04 * sin(a * 5 + 1)), (0, -1.4, .92), rot(90))
    k.hand = V3(-7.5, -5.6, 0); return k

# ========================= CROPS =========================
@thing("tomate", "side", up=1)
def tomate(q):
    k = basket(Kit(q))
    for i, (p, r) in enumerate(dome(k.n(8, 7, 5), 8.2, 9.8, 4.2, 3)): k.put(tomato(q, r.uniform(.92, 1.12), i), p, rot(r.uniform(-28, 28), r.uniform(0, 360), r.uniform(-28, 28)))
    return k

# ========================= CUPS AND PLATES =========================
def cup(q, what="coffee", foam=None, body="china", band="china2", r=4.1, h=6.2, saucer=True):
    k = Kit(q); y0 = 1.0 if saucer else 0; n = k.n(14, 7, 5); bow = lambda t: r * (.56 + .44 * math.sin(min(1, t * 1.05) * pi / 2) ** .8)
    k.lathe([(0, y0), (r * .55, y0), (r * .55, y0 + .5), (bow(.25), y0 + 1.0), (bow(.55), y0 + h * .5), (r * .985, y0 + h * .80), (r, y0 + h * .90, band), (r * 1.02, y0 + h, body), (r * .93, y0 + h, body), (r * .90, y0 + h * .82, body), (0, y0 + h * .82, foam or what)] if q == 1 else [(r * .5, y0), (r * .9, y0 + h * .45), (r, y0 + h, body), (r * .9, y0 + h * .85), (0, y0 + h * .85, foam or what)], n, body)
    if q < 3: k.rod([(r * .93, y0 + h * .80, 0), (r * 1.5, y0 + h * .82, 0), (r * 1.62, y0 + h * .50, 0), (r * .98, y0 + h * .28, 0)], .48, k.n(5, 3), body, n=k.n(7, 4), flat=1.5, caps=(False, False))
    if saucer: k.lathe([(0, .1), (r * .9, 0), (r * 1.1, .5), (r * 1.85, 1.35), (r * 1.88, 1.55), (r * 1.7, 1.45, band), (r * .9, .85, body), (0, .85)] if q == 1 else [(r * .9, 0), (r * 1.88, 1.5), (0, .9)], n + (2 if q == 1 else 0), body)
    return k
@thing("tray", "front", up=1)
def tray(q):
    k = Kit(q); n = k.n(28, 10, 8); sq = lambda a, r, y: (abs(cos(a)) ** 4 + abs(sin(a)) ** 4) ** -.25; oval = (1.0, .68)
    k.lathe([(0, 0), (19.5, 0), (20.6, .8), (21.8, 3.2), (21.2, 3.5), (20.0, 1.4), (19.2, 1.0), (0, 1.0)] if q == 1 else [(0, 0), (19.5, 0), (21.8, 3.4), (19.5, .9), (0, .9)], n, "wood", sq=oval, wob=sq).tex("box", 0)
    for s in (-1, 1): k.rod([(s * 21.0, 2.8, -4.5), (s * 22.6, 5.4, -3.6), (s * 23.2, 6.0, 0), (s * 22.6, 5.4, 3.6), (s * 21.0, 2.8, 4.5)], .62, k.n(6, 3, 3), "brass", n=k.n(9, 4, 3), caps=(False, False))
    for x, z, a, w in ((-10.5, 4.5, 40, "coffee"), (10.5, 3.6, 150, "coffee"), (.3, -5.2, 250, "coffee")): k.put(cup(q, w, "crema" if x > 1 else None), (x, 1.0, z), rot(0, a), .86)
    k.hand, k.hand2 = V3(-10.5, 0, -2), V3(10.5, 0, -2); return k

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
        k = make(id, q); V = np.array(k.v); print(id, "triangles", len(k.f), "" if len(k.f) <= LIMIT[q] else "TOO MANY", "uncut", k.raw, "points", len(k.v), "colours", len({a[0] for a in k.a}), "size cm", np.round(np.ptp(V, axis=0), 1), flush=True); jobs.append((id, k))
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
        g = seat(THINGS[id][1], k, THINGS[id][2]); return place(np.array(k.v) * CM, g, G, X, THINGS[id][3] if level else 0)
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
                    q, n, i, d = T.find_nearest(Vector(p), .6)
                    if q is not None and (Vector(p) - q).dot(n) < 0 and d > deep[w][0]: deep[w] = (d, f"{c} {t:.2f} y {p[1]:.1f} x {p[0]:.1f} z {p[2]:.1f}")
        flag = max(d for d, _ in deep.values()) > .03 or low[0] < .05; bad += flag; print(("FAULT " if flag else "ok    ") + f"{id:16s} " + ", ".join(f"{w} {d:.2f} ({x})" for w, (d, x) in deep.items() if d > .02) + f"  lowest {low[0]:.2f} ({low[1]})", flush=True)
    print("faults:", bad, "of", len(ids))
def poses(a):
    """The clips "hold_…" of HOLDS, written with the lead's own build script."""
    import types, clips
    M = types.ModuleType("clips_props"); M.CLIPS = {"hold_" + n: dict(fn=(lambda t, n=n: pose(n, t)), dur=2.0, loop=True, fps=6, meta=dict(hold=1)) for n in HOLDS}; OWNER.update({"clip:" + n: "clips_props" for n in M.CLIPS}); sys.modules["clips_props"] = M; sys.argv = [sys.argv[0], "--", "clips_props"]; import build
def debug(a):
    from collections import Counter
    k = Kit(1); k.rope(arch(12, 20, 0, 11, e=.8), .75, "wicker2", n=19); print("raw", len(k.f), Counter(len(f) for f in k.f), np.round(k.v[:9], 2)); tidy(k); turned_out(k); print("turned", len(k.f)); seen(k); print("seen", len(k.f)); cut(k); edges(k); print("edges", len(k.f), len(k.v), np.round(np.ptp(np.array(k.v), axis=0), 2))
if __name__ == "__main__":
    import props_all; a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    for x in a[0].split("+"): getattr(props_all, {"look": "look", "worn": "worn", "poses": "poses", "check": "check", "debug": "debug"}[x])(a[1:])
