"""The modelling kit of the town (runs inside Blender, headless). README.md explains how to use it.

A model is a function that draws polygons with this kit. The same function makes all three detail levels:
  k.lod 0 near (k.near), 1 middle, 2 far (k.far).
Units: one town cell = 1 (about 2.6 m). x right, y up, z towards the viewer; the front of every building is +z.
Surfaces are the tiling pictures of textures_layout.LAYERS ("plaster", "timber", "rooftile" ...); "art" is the sheet of drawn
pictures (signs, windows), "cut" the same sheet with holes (railings, wheels), "leaf" the sheet of leaves and plants.
"""
import math, random
from contextlib import contextmanager
import layout
from textures_layout import LAYERS

def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def mul(a, s): return (a[0] * s, a[1] * s, a[2] * s)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def norm(a): l = math.sqrt(dot(a, a)) or 1; return (a[0] / l, a[1] / l, a[2] / l)
def lerp(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))
def rnd(i): x = math.sin(i * 127.1 + 311.7) * 43758.5453; return x - math.floor(x)
def noise3(x, y, z, s=0):
    """Smooth value noise, -1..1."""
    xi, yi, zi = math.floor(x), math.floor(y), math.floor(z); f = lambda t: t * t * (3 - 2 * t); u, v, w = f(x - xi), f(y - yi), f(z - zi); h = lambda a, b, c: rnd((xi + a) * 12.9898 + (yi + b) * 78.233 + (zi + c) * 37.719 + s * 3.7)
    l = lambda a, b, t: a + (b - a) * t; return 2 * l(l(l(h(0, 0, 0), h(1, 0, 0), u), l(h(0, 1, 0), h(1, 1, 0), u), v), l(l(h(0, 0, 1), h(1, 0, 1), u), l(h(0, 1, 1), h(1, 1, 1), u), v), w) - 1

class M:
    """A placement: rotation (columns X, Y, Z) and a point."""
    def __init__(s, o=(0, 0, 0), X=(1, 0, 0), Y=(0, 1, 0), Z=(0, 0, 1)): s.o, s.X, s.Y, s.Z = o, X, Y, Z
    def p(s, v): return tuple(s.o[i] + s.X[i] * v[0] + s.Y[i] * v[1] + s.Z[i] * v[2] for i in range(3))
    def d(s, v): return tuple(s.X[i] * v[0] + s.Y[i] * v[1] + s.Z[i] * v[2] for i in range(3))
    def __mul__(s, t): return M(s.p(t.o), s.d(t.X), s.d(t.Y), s.d(t.Z))
def T(x=0, y=0, z=0): return M((x, y, z))
def RY(a): c, s = math.cos(a), math.sin(a); return M((0, 0, 0), (c, 0, -s), (0, 1, 0), (s, 0, c))
def RX(a): c, s = math.cos(a), math.sin(a); return M((0, 0, 0), (1, 0, 0), (0, c, s), (0, -s, c))
def RZ(a): c, s = math.cos(a), math.sin(a); return M((0, 0, 0), (c, s, 0), (-s, c, 0), (0, 0, 1))
def SC(x, y=None, z=None): y = x if y is None else y; z = x if z is None else z; return M((0, 0, 0), (x, 0, 0), (0, y, 0), (0, 0, z))
FACE = {"+z": 0, "-z": math.pi, "+x": math.pi / 2, "-x": -math.pi / 2}

# Colours are what the eye should see in even light (the pale "tint" pictures are multiplied up to them in build.py).
IRON, ZINC, LEAD, GOLD = "#3B3D42", "#9AA1A6", "#70767C", "#C89B3C"
STONE, STONE2, WOOD, DARKWOOD, OLDWOOD, WHITE, CLAY, SOOT = "#C9BEA8", "#A79E8E", "#9A7048", "#54392A", "#8B8175", "#EFE9DC", "#A9573B", "#2A2526"
BRICK = "#FFFFFF"      # stone, brick, soil and so on have their own colours: white = as painted
METALS = {IRON: 4, ZINC: 5, LEAD: 5, GOLD: 6}      # finish of the metal colours
FINISH = dict(dull=0, satin=1, varnish=2, glass=3, iron=4, zinc=5, brass=6, wet=7)
NODARK = {"art", "boards", "cut", "leaf", "windows", "shops"}

class Kit:
    def __init__(k, lod=0, seed=1):
        k.lod = lod; k.near, k.far = lod == 0, lod == 2; k.R = random.Random(seed); k.m = M(); k.polys = []; k.node = "body"; k.lv = (1, 9); k.nodes = {"body": dict(lv=(1, 9), pivot=(0, 0, 0))}
        k.anchors = {}; k.blocks = []; k.solid = True; k.sags = []; k.wob = .012; k.ao = None; k.moss = 1.0; k.dirt = 1.0; k.finish = None
    # ----- state -----
    @contextmanager
    def at(k, x=0, y=0, z=0, ry=0, rx=0, rz=0, s=1):
        old = k.m; k.m = old * T(x, y, z) * RY(ry) * RX(rx) * RZ(rz) * (SC(s) if s != 1 else M()); yield; k.m = old
    @contextmanager
    def on(k, face, out, cx=0):
        """Work on a wall: x along it (to the right seen from outside), y up, z = 0 on its surface, z > 0 outside."""
        old = k.m; k.m = old * RY(FACE[face]) * T(cx, 0, out); yield; k.m = old
    @contextmanager
    def part(k, name, pivot=None, lv=None):
        """A separate node: a moving part (with the point it turns about) or something that only exists at some levels."""
        old = (k.node, k.lv); k.node = name; lv = lv or old[1]; k.nodes[name] = dict(lv=lv, pivot=k.m.p(pivot) if pivot else (0, 0, 0)); k.lv = lv; yield; k.node, k.lv = old
    def level(k, lo, hi=9): return k.part(f"lv{lo}" + (f"-{hi}" if hi < 9 else ""), None, (lo, hi))
    @contextmanager
    def having(k, **o):
        """Set moss, dirt (0..2), finish, ao or solid for everything inside the block."""
        old = {q: getattr(k, q) for q in o}; [setattr(k, q, v) for q, v in o.items()]; yield; [setattr(k, q, v) for q, v in old.items()]
    @contextmanager
    def glazed(k, finish="varnish", only=("painted",)):
        """China, glazed tiles, enamel, tin and fine cloth show no brush marks: inside, everything with one of the surfaces in `only` is plain."""
        old, real = k.__dict__.get("poly"), k.poly; x, y, w, h = layout.B["white"]; spot = (x + w / 2, y + h / 2)
        def poly(pts, uv, color, surf="plaster", *a, **o): f = surf in only; real(pts, [spot] * len(pts) if f else uv, color, "art" if f else surf, *a, **o)
        k.poly = poly
        try:
            with k.having(finish=finish): yield
        finally:
            if old: k.poly = old
            else: del k.poly
    def anchor(k, kind, x, y, z, ry=0, **more):
        p = k.m.p((x, y, z)); f = k.m.d((math.sin(ry), 0, math.cos(ry)))
        k.anchors.setdefault(kind, []).append(dict(p=[round(v, 3) for v in p], ry=round(math.atan2(f[0], f[2]), 3), lv=k.lv[0], **more))
    def block(k, x0, x1, z0, z1):
        """Nobody can walk through here (in the current place; seen from above)."""
        q = [k.m.p(p) for p in ((x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1))]; k.blocks.append(dict(x=[round(min(p[0] for p in q), 3), round(max(p[0] for p in q), 3)], z=[round(min(p[2] for p in q), 3), round(max(p[2] for p in q), 3)], lv=list(k.lv)))
    def anim(k, name, kind, axis="y", speed=1.0, amp=.1, phase=0): k.nodes.get(name, {})["anim"] = dict(k=kind, a=axis, s=speed, m=amp, p=phase)
    # ----- the one place where polygons are made -----
    def poly(k, pts, uv, color, surf="plaster", n=None, ao=None, two=False, wear=0, wind=None):
        """pts anticlockwise seen from the front. uv: repeats of the surface (x right, y up), or pixels of a drawn sheet.
        n: one normal, or one per point. wear: 0..1 (or a list) how much the point sits on a rubbed edge. wind: how far leaves move."""
        if len(pts) < 3: print("!! a face with fewer than 3 points was left out"); return
        if surf == "art" and min(u for u, _ in uv) >= 1024: surf, uv = "boards", [(u - 1024, v) for u, v in uv]   # the second sheet of signs
        P = [k.m.p(p) for p in pts]
        if n is None:
            f = (0, 0, 0)
            for i in range(1, len(P) - 1): f = add(f, cross(sub(P[i], P[0]), sub(P[i + 1], P[0])))
            if dot(f, f) < 1e-18: return
            N = [norm(f)] * len(P)
        elif isinstance(n[0], (int, float)): N = [norm(k.m.d(n))] * len(P)
        else: N = [norm(k.m.d(q)) for q in n]
        if n is not None and len(P) > 2:   # the order of the points follows the given normals, so a face can never be inside out
            f = (0, 0, 0); m = N[0]
            for i in range(1, len(P) - 1): f = add(f, cross(sub(P[i], P[0]), sub(P[i + 1], P[0])))
            for q in N[1:]: m = add(m, q)
            if dot(f, m) < 0 and surf != "leaf": rv = lambda q: q[::-1] if isinstance(q, (list, tuple)) else q; P, N, uv, ao, wear, wind = P[::-1], N[::-1], uv[::-1], rv(ao), rv(wear), rv(wind)
        a = ao if ao is not None else k.ao; W = list(wear) if isinstance(wear, (list, tuple)) else [wear] * len(P); wd = list(wind) if isinstance(wind, (list, tuple)) else [wind or 0] * len(P)
        fin = k.finish if k.finish is not None else 0
        k.polys.append((k.node, surf, P, N, uv, color, a, k.solid and surf not in ("leaf", "cut"), W, wd, FINISH.get(fin, fin), k.moss, k.dirt))
        if two: k.polys.append((k.node, surf, P[::-1], [mul(q, -1) for q in N[::-1]], uv[::-1], color, a if not isinstance(a, (list, tuple)) else a[::-1], False, W[::-1], wd[::-1], FINISH.get(fin, fin), k.moss, k.dirt))
    @staticmethod
    def cell(name, u0=0, v0=0, u1=1, v1=1):
        """Corners of a drawn picture (bottom left, bottom right, top right, top left)."""
        if name in layout.W: x, y, w, h = layout.W[name]; x, y, w, h, e = x + w * .1, y + h * .1, w * .8, h * .8, 0
        else: x, y, w, h = (layout.B if name in layout.B else layout.L)[name]; e = 1.2 if name in layout.B else 4
        X0, X1, Y0, Y1 = x + e + (w - 2 * e) * u0, x + e + (w - 2 * e) * u1, y + h - e - (h - 2 * e) * v0, y + h - e - (h - 2 * e) * v1
        return [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)]
    @staticmethod
    def sheet(name, surf="art"): return ("shops" if name.startswith("shop") else "windows") if name in layout.W and surf == "art" else surf   # rooms have their own layers
    def _surf(k, color, surf):   # metal colours bring their own surface and shine
        return ("metal", METALS[color]) if color in METALS and surf not in NODARK else (surf, None)
    # ----- simple shapes -----
    def quad(k, pts, name, color="#FFFFFF", surf="art", **o): k.poly(pts, k.cell(name) if isinstance(name, str) else name, color, k.sheet(name, surf) if isinstance(name, str) else surf, **o)
    def pic(k, x, y, w, h, name, z=0, color="#FFFFFF", surf="art", crop=(0, 0, 1, 1), **o):
        """A drawn picture standing on a wall, centred on x, bottom at y."""
        k.poly([(x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, y + h, z), (x - w / 2, y + h, z)], k.cell(name, *crop), color, k.sheet(name, surf), **o)
    def bar(k, p, q, w, h, color, surf="timber", up=(0, 0, 1), b=.007, wob=None, seg=.16, hide="", caps=True, keep=False, taper=1, grid=0):
        """A beam, post, board or block from p to q: w across, h along `up`, with worn round edges, a little crooked.
        The grain runs from p to q. hide: sides nobody sees, in its own frame (x along, y across, z up). wob: crookedness.
        caps: True worn round ends, "flat" sharp ends (half the triangles), False open ends that meet something."""
        dv = sub(q, p); L = math.sqrt(dot(dv, dv))
        if L < 1e-5: return
        if k.far and not keep and (max(w, h) < .05 or L < .14): return
        if k.lod == 1 and not keep and (max(w, h, L) < .035 or (max(w, h) < .010)): return
        if caps is True and min(w, h) < .027 and max(w, h) < .07: caps = "flat"   # nobody sees round ends on such thin pieces
        surf, fin = k._surf(color, surf); S = LAYERS[surf]["size"] if surf in LAYERS and surf not in NODARK else 1; X = norm(dv); Z = norm(sub(up, mul(X, dot(up, X)))); Y = cross(Z, X); hid = {hide[i:i + 2] for i in range(0, len(hide), 2)}
        of = k.finish; k.finish = fin if fin is not None else of; b = min(b, w * .32, h * .32, L * .3) if k.near and min(w, h) > .0065 else 0; wob = (min(.0035, .05 * min(w, h)) if surf in ("timber", "stonewall", "ashlar") else 0) if wob is None else wob; wob = wob if k.near else 0
        n = max(1, round(L / seg)) if wob > .0005 and k.near else 1; ou, ov = k.R.random() * 7, k.R.random() * 7
        if grid: ov = math.floor(ov * grid) / grid
        # profile: points with the side they belong to
        a, c = w / 2, h / 2; sides = [("+z", (0, 0, 1), [(a, c), (-a, c)], w), ("-y", (0, -1, 0), [(-a, c), (-a, -c)], h), ("-z", (0, 0, -1), [(-a, -c), (a, -c)], w), ("+y", (0, 1, 0), [(a, -c), (a, c)], h)]; prof = []; run = 0
        for name, nn, (s, e), ln in sides:
            d = ((e[0] - s[0]) / ln, (e[1] - s[1]) / ln); prof.append(((s[0] + d[0] * b, s[1] + d[1] * b), nn, name, run + b)); prof.append(((e[0] - d[0] * b, e[1] - d[1] * b), nn, name, run + ln - b)); run += ln
        xs = [L * i / n for i in range(n + 1)]; bev = b > 0 and caps is True
        if bev: xs = [0, b] + [x for x in xs if b * 2 < x < L - b * 2] + [L - b, L]
        else: b = b
        jit = [((k.R.random() - .5) * 2 * wob, (k.R.random() - .5) * 2 * wob, 1 + (k.R.random() - .5) * wob * 14) for _ in xs]
        if bev: jit[0] = jit[1]; jit[-1] = jit[-2]
        def pt(i, j):
            (yy, zz), nn, nm, _ = prof[j]; jy, jz, js = jit[i]; js *= 1 + (taper - 1) * xs[i] / L
            if bev and i in (0, len(xs) - 1): yy -= math.copysign(min(b, abs(yy)), yy); zz -= math.copysign(min(b, abs(zz)), zz)
            return add(p, add(mul(X, xs[i]), add(mul(Y, yy * js + jy), mul(Z, zz * js + jz))))
        nw = [add(mul(X, nn[0]), add(mul(Y, nn[1]), mul(Z, nn[2]))) for _, nn, _, _ in prof]; m = len(prof)
        for j in range(m):
            j2 = (j + 1) % m; na, nb = prof[j][2], prof[j2][2]
            if math.dist(prof[j][0], prof[j2][0]) < 1e-6 or na in hid and nb in hid: continue
            if na != nb and (na in hid or nb in hid): continue
            for i in range(len(xs) - 1):
                cap0, cap1 = bev and i == 0, bev and i == len(xs) - 2
                if (cap0 and "-x" in hid) or (cap1 and "+x" in hid): continue
                v0, v1 = prof[j][3], prof[j2][3] if j2 else run + prof[0][3]; mx0, mx1 = mul(X, -1) if cap0 else None, X if cap1 else None; wr = 1.0 if na != nb or cap0 or cap1 else 0
                N_ = [nw[j] if not mx0 else mx0, nw[j2] if not mx0 else mx0, nw[j2] if not mx1 else mx1, nw[j] if not mx1 else mx1]
                k.poly([pt(i, j), pt(i, j2), pt(i + 1, j2), pt(i + 1, j)][::-1], [(xs[i] / S + ou, v0 / S + ov), (xs[i] / S + ou, v1 / S + ov), (xs[i + 1] / S + ou, v1 / S + ov), (xs[i + 1] / S + ou, v0 / S + ov)][::-1], color, surf, N_[::-1], wear=wr)
        for nm, i, sg in (("-x", 0, -1), ("+x", len(xs) - 1, 1)):
            if nm in hid or not caps: continue
            pts = [pt(i, j) for j in range(m)]; keepj = [j for j in range(m) if math.dist(pts[j], pts[j - 1]) > 1e-6]; f = [pts[j] for j in keepj]; uv = [(prof[j][0][1] / S + ou, prof[j][0][0] / S + ov) for j in keepj]
            if sg < 0: f, uv = f, uv
            else: f, uv = f[::-1], uv[::-1]
            k.poly(f[::-1], uv[::-1], color, surf, mul(X, sg))
        k.finish = of
    def box(k, w, h, d, color, x=0, y=0, z=0, b=.009, surf="painted", hide="", ry=0, rx=0, rz=0, vert=False, wob=None, seg=.16, keep=False, grid=0):
        """A block: bottom at y, centred on x and z; the grain runs along its longest side (vert: upwards)."""
        if ry or rx or rz:
            with k.at(x, y, z, ry, rx, rz): return k.box(w, h, d, color, 0, 0, 0, b, surf, hide, vert=vert, wob=wob, seg=seg, keep=keep, grid=grid)
        ax = "y" if vert else max((("x", w), ("z", d), ("y", h)), key=lambda t: t[1])[0]; hid = [hide[i:i + 2] for i in range(0, len(hide), 2)]
        P, up, dims, names = {"x": (((x - w / 2, y + h / 2, z), (x + w / 2, y + h / 2, z)), (0, 1, 0), (d, h), {"x": ("x", 1), "y": ("z", 1), "z": ("y", -1)}), "y": (((x, y, z), (x, y + h, z)), (0, 0, 1), (w, d), {"y": ("x", 1), "z": ("z", 1), "x": ("y", 1)}), "z": (((x, y + h / 2, z - d / 2), (x, y + h / 2, z + d / 2)), (0, 1, 0), (w, h), {"z": ("x", 1), "y": ("z", 1), "x": ("y", 1)})}[ax]
        flip = lambda s, sg: s if sg > 0 else ("-" if s == "+" else "+"); k.bar(P[0], P[1], dims[0], dims[1], color, surf, up, b, wob, seg, "".join(flip(q[0], names[q[1]][1]) + names[q[1]][0] for q in hid), keep=keep, grid=grid)
    def beam(k, p, q, w, h, color, up=(0, 0, 1), surf="timber", b=.006, hide="", **o): k.bar(p, q, w, h, color, surf, up, b, hide=hide, **o)
    def plaque(k, x, y, w, h, t, color, b=.005, surf="painted", z=0, rz=0, vert=None, slim=False, wob=None, caps=None, keep=False, grid=0):
        """Something flat on a wall (trim, board, window bar); (x, y) is its middle, z where its back is. slim: no worn ends."""
        vert = h > w if vert is None else vert; c, s = math.cos(rz), math.sin(rz); d = (-s * h / 2, c * h / 2) if vert else (c * w / 2, s * w / 2)
        if k.far and max(w, h) > .10 and not keep: return k._flat(x, y, w, h, t, color, surf, z, rz, vert)
        k.bar((x - d[0], y - d[1], z + t / 2), (x + d[0], y + d[1], z + t / 2), w if vert else h, t, color, surf, (0, 0, 1), b, wob, hide="-z", caps=not slim if caps is None else caps, keep=keep or max(w, h) > .10, grid=grid)
    def _flat(k, x, y, w, h, t, color, surf, z, rz, vert):
        surf, fin = k._surf(color, surf); S = LAYERS[surf]["size"]; f = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
        with k.at(x, y, z + t, rz=rz): k.poly([(a, c, 0) for a, c in f], [((c if vert else a) / S, (-a if vert else c) / S) for a, c in f], color, surf, (0, 0, 1))
    def timber(k, p, q, color=DARKWOOD, w=.046, t=.013, z=0):
        """One beam of a timber frame, from p to q on the wall: hewn by hand, never quite straight."""
        w *= 1 + (k.R.random() - .5) * .18; j = lambda: (k.R.random() - .5) * .008 if k.near else 0; k.bar((p[0] + j(), p[1] + j(), z + t / 2), (q[0] + j(), q[1] + j(), z + t / 2), w, t, color, "timber", (0, 0, 1), min(.006, t * .5), .0030, .13, "-z", "flat", keep=True) if not k.far else k._flat((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, math.dist(p, q), w, t, color, "timber", z, math.atan2(q[1] - p[1], q[0] - p[0]), False)
    def mesh(k, V, F, color, surf="rock", angle=48, scale=1.0, uv=None, flatten=0, wear=None):
        """Any shape from points and faces (anticlockwise from outside): soft normals up to `angle` degrees, the surface laid on from the
        side each face looks to. For sculpted things: rocks, sacks, heaps, carved stone."""
        S = LAYERS[surf]["size"] / scale if surf in LAYERS else 1; fn = []; by = {}
        for i, f in enumerate(F):
            n = (0, 0, 0)
            for a, b in zip(f[1:], f[2:]): n = add(n, cross(sub(V[a], V[f[0]]), sub(V[b], V[f[0]])))
            fn.append(n); [by.setdefault(j, []).append(i) for j in f]
        lim = math.cos(math.radians(angle)); of = [k.R.random() * 5 for _ in range(6)]
        for i, f in enumerate(F):
            u = norm(fn[i]); N = []
            for j in f:
                s = (0, 0, 0)
                for o in by[j]:
                    if dot(norm(fn[o]), u) >= lim: s = add(s, fn[o])
                N.append(norm(s))
            ax = max(range(3), key=lambda c: abs(u[c])); T_ = [(-V[j][2] * (1 if u[0] > 0 else -1), V[j][1]) if ax == 0 else ((V[j][0], -V[j][2]) if ax == 1 else (V[j][0] * (1 if u[2] > 0 else -1), V[j][1])) for j in f]
            k.poly([V[j] for j in f], [uv[j] for j in f] if uv else [(t[0] / S + of[ax], t[1] / S + of[ax + 3]) for t in T_], color, surf, N, wear=[wear[j] for j in f] if wear else 0)
    def rock(k, x, y, z, w, h, d, color="#FFFFFF", seed=0, surf="rock", sub_=None, rough=.22, sink=.25, moss=1.3):
        """A weathered boulder: a cube-sphere pushed about by noise, with a few broken faces."""
        n = sub_ or (6 if k.near else 3 if k.lod == 1 else 2); V = {}; F = []; r = random.Random(seed * 77 + 5); cuts_ = [(norm((r.uniform(-1, 1), r.uniform(-.2, 1), r.uniform(-1, 1))), r.uniform(.62, .86)) for _ in range(5)]
        def vid(ax, sg, i, j):
            c = [0, 0, 0]; c[ax] = sg; c[(ax + 1) % 3] = (2 * i / n - 1); c[(ax + 2) % 3] = (2 * j / n - 1); return tuple(round(q, 5) for q in c)
        for ax in range(3):
            for sg in (-1, 1):
                for i in range(n):
                    for j in range(n):
                        f = [vid(ax, sg, i, j), vid(ax, sg, i + 1, j), vid(ax, sg, i + 1, j + 1), vid(ax, sg, i, j + 1)]
                        for q in f: V.setdefault(q, len(V))
                        F.append([V[q] for q in (f if sg > 0 else f[::-1])])
        pts = []
        for q in V:
            u = norm(tuple(c * (1.0 - .18 * (sum(e * e for e in q) - c * c)) for c in q)); s = 1 + rough * noise3(u[0] * 1.6 + seed, u[1] * 1.6, u[2] * 1.6, seed) + rough * .45 * noise3(u[0] * 4 + seed, u[1] * 4, u[2] * 4, seed + 3); v = mul(u, s)
            for cn, cd in cuts_: e = dot(v, cn) - cd; v = sub(v, mul(cn, e * .85)) if e > 0 else v
            pts.append((x + v[0] * w / 2, y + (v[1] * .5 + .5 - sink) * h, z + v[2] * d / 2))
        with k.having(moss=moss): k.mesh(pts, F, color, surf, 52, 1.0)
    def patch(k, pts, surf="paving", y=.018, color="#FFFFFF", cell=.13, wobble=.018, scale=1.0, skirt=True):
        """A flat piece of paving, gravel or soil with an uneven edge: pts is an outline from above, anticlockwise from the front left, convex."""
        q = []; S = LAYERS[surf]["size"] / scale
        for a, b in zip(pts, pts[1:] + pts[:1]):
            n = 1 if k.lod else max(1, round(math.dist(a, b) / cell))
            for i in range(n): t = i / n; w = wobble * (k.R.random() - .7) * 2 if not k.lod else 0; dx, dz = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dz) or 1; q.append((a[0] + dx * t - dz / l * w, a[1] + dz * t + dx / l * w))
        cx, cz = sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q); uv = lambda x, z: (x / S, -z / S); n = len(q); e = .012 if k.near else 0; rings = [0, 1] if k.near else [0]
        ins = lambda p, f: (cx + (p[0] - cx) * f, cz + (p[1] - cz) * f); R1 = [ins(p, .985) for p in q]; H = [y + (k.R.random() - .5) * .005 if k.near else y for _ in q]
        if k.near:
            for i in range(n): j = (i + 1) % n; k.poly([(q[i][0], H[i] - e, q[i][1]), (q[j][0], H[j] - e, q[j][1]), (R1[j][0], H[j], R1[j][1]), (R1[i][0], H[i], R1[i][1])], [uv(*q[i]), uv(*q[j]), uv(*R1[j]), uv(*R1[i])], color, surf, [(0, .4, 0), (0, .4, 0), (0, 1, 0), (0, 1, 0)], wear=.6)
        fs = [1, .66, .33] if k.near else [1]; R_ = [[ins(p, f) for p in R1] for f in fs]
        for r, (a, b) in enumerate(zip(R_, R_[1:])):
            for i in range(n): j = (i + 1) % n; f = [(a[i], H[i] if r == 0 else y), (a[j], H[j] if r == 0 else y), (b[j], y), (b[i], y)]; k.poly([(p[0], h, p[1]) for p, h in f], [uv(*p) for p, _ in f], color, surf, (0, 1, 0))
        for i in range(n): j = (i + 1) % n; f = [R_[-1][i], R_[-1][j], (cx, cz)]; k.poly([(p[0], y, p[1]) for p in f], [uv(*p) for p in f], color, surf, (0, 1, 0))
        if skirt and not k.far:
            for i in range(n): a, b = q[i], q[(i + 1) % n]; h0, h1 = H[i] - e, H[(i + 1) % n] - e; k.poly([(a[0], -.02, a[1]), (b[0], -.02, b[1]), (b[0], h1, b[1]), (a[0], h0, a[1])], [uv(a[0], a[1] + .04), uv(b[0], b[1] + .04), uv(*b), uv(*a)], color, surf)
    def rectpts(k, x0, x1, z0, z1): return [(x0, z1), (x1, z1), (x1, z0), (x0, z0)]
    def _side(k, surf): return LAYERS[surf]["size"] if surf in LAYERS and surf not in NODARK else 1
    def lathe(k, prof, color, seg=16, x=0, y=0, z=0, surf="painted", cap=True, sx=1, sz=1, arc=2 * math.pi, start=0, smooth=True, pic=None, rough=0, keep=False):
        """Turned shapes: prof = [(radius, height), ...] from the bottom up. rough: a hand-made unevenness (part of the radius)."""
        mr = max(p[0] for p in prof); hh = abs(prof[-1][1] - prof[0][1])
        if k.far and not keep and max(mr * 2, hh) < .12: return
        if k.lod == 1 and not keep and max(mr * 2, hh) < .035: return
        seg = max(4 if seg <= 6 else 5, round(seg * (1, .55, .36)[k.lod])); surf, fin = k._surf(color, surf); of = k.finish; k.finish = fin if fin is not None else of; S = k._side(surf); n = len(prof); L = [0]
        for a, b in zip(prof, prof[1:]): L.append(L[-1] + math.hypot(a[0] - b[0], a[1] - b[1]))
        nr = [norm((b[1] - a[1], a[0] - b[0], 0)) for a, b in zip(prof, prof[1:])]; off = (k.R.random() * 5, k.R.random() * 5); turns = max(1, round(mr * arc / S)) if surf not in ("painted", "metal", "plaster") else max(.25, round(mr * arc / S * 4) / 4); sd = k.R.random() * 50
        R_ = lambda r, i, a: r * (1 + rough * noise3(math.sin(a) * 1.7 + sd, prof[i][1] * 6, math.cos(a) * 1.7)) if rough and not k.far else r
        for i in range(n - 1):
            (r0, y0), (r1, y1) = prof[i], prof[i + 1]; na = nr[i]; c0 = i > 0 and dot(na, nr[i - 1]) > .5; c1 = i < n - 2 and dot(na, nr[i + 1]) > .5; n0 = norm(add(na, nr[i - 1])) if smooth and c0 else na; n1 = norm(add(na, nr[i + 1])) if smooth and c1 else na; sm = smooth is not False
            for j in range(seg):
                a0, a1 = start + arc * j / seg, start + arc * (j + 1) / seg; am = (a0 + a1) / 2; q = []
                for r, yy, a, nn, l, ii in ((r0, y0, a0, n0, L[i], i), (r0, y0, a1, n0, L[i], i), (r1, y1, a1, n1, L[i + 1], i + 1), (r1, y1, a0, n1, L[i + 1], i + 1)):
                    s, c = math.sin(a), math.cos(a); t = (a - start) / arc; s_, c_ = (s, c) if sm else (math.sin(am), math.cos(am)); r = R_(r, ii, a)
                    if pic: cx, cy, cw, ch = (layout.B if pic in layout.B else layout.L)[pic]; uv = (cx + 1 + (cw - 2) * t, cy + ch - 1 - (ch - 2) * l / L[-1])
                    else: uv = (t * turns + off[0], l / S + off[1])
                    q.append(((x + s * r * sx, y + yy, z + c * r * sz), (s_ * nn[0] / sx, nn[1], c_ * nn[0] / sz), uv))
                if r0 < 1e-5: q.pop(0)
                elif r1 < 1e-5: q.pop(2)
                k.poly([t[0] for t in q], [t[2] for t in q], color, surf if not pic else "art", [t[1] for t in q])
        if cap and arc > 6.2:
            for r, yy, up in ((prof[-1][0], prof[-1][1], 1), (prof[0][0], prof[0][1], -1)):
                if r > .004 and not (up < 0 and y + yy < .03): k.disc(r, color, x, y + yy, z, seg, up, surf, sx, sz, exact=True)
        k.finish = of
    def disc(k, r, color, x=0, y=0, z=0, seg=16, up=1, surf="painted", sx=1, sz=1, pic=None, exact=False):
        seg = seg if exact else max(5, round(seg * (1, .6, .4)[k.lod])); surf, fin = k._surf(color, surf); of = k.finish; k.finish = fin if fin is not None else "varnish" if pic == "clock" and of is None else of; S = k._side(surf); pts = []; uvs = []; o = k.R.random() * 5   # a clock face glows at night
        for j in range(seg):
            a = 2 * math.pi * j / seg; s, c = math.sin(a), math.cos(a); pts.append((x + s * r * sx, y, z + c * r * sz))
            if pic: cx, cy, cw, ch = (layout.B if pic in layout.B else layout.L)[pic]; uvs.append((cx + cw / 2 + s * cw * .485, cy + ch / 2 + c * ch * .485))
            else: uvs.append((s * r / S + o, -c * r / S + o))
        if up < 0: pts, uvs = pts[::-1], uvs[::-1]
        k.poly(pts, uvs, color, "art" if pic else surf, (0, up, 0)); k.finish = of
    def cyl(k, r0, r1, h, color, x=0, y=0, z=0, seg=12, **o): k.lathe([(r0, 0), (r1, h)], color, seg, x, y, z, **o)
    def ball(k, r, color, x=0, y=0, z=0, sx=1, sy=1, sz=1, seg=12, surf="painted", half=False, rough=0, seed=0, keep=False):
        """A ball or egg; rough: hand-made bumps (bread, fruit, bushes)."""
        d = r * 2 * max(sx, sy, sz)
        if not keep and (k.far and d < .09 or k.lod == 1 and d < .028): return
        seg = max(5, round(seg * (1, .6, .45)[k.lod])); rings = max(3, round(seg * .55)); lo = rings // 2 if half else 0; surf, fin = k._surf(color, surf); of = k.finish; k.finish = fin if fin is not None else of; S = k._side(surf); o = k.R.random() * 5; tn = max(.25, round(6.28 * r / S * 4) / 4)
        def pt(i, j):
            t = math.pi * i / rings; a = 2 * math.pi * (j % seg) / seg; q = (math.sin(t) * math.sin(a), -math.cos(t), math.sin(t) * math.cos(a)); s = 1 + (rough * noise3(q[0] * 1.8 + seed * 7.7, q[1] * 1.8, q[2] * 1.8) * 1.4 if rough else 0)
            return (x + q[0] * r * sx * s, y + q[1] * r * sy * s, z + q[2] * r * sz * s), norm((q[0] / sx, q[1] / sy, q[2] / sz)), (j / seg * tn + o, math.pi * r * sy * i / rings / S + o)
        for i in range(lo, rings):
            for j in range(seg):
                q = [pt(i, j), pt(i, j + 1), pt(i + 1, j + 1), pt(i + 1, j)]
                if i == 0: q.pop(0)
                if i == rings - 1: q.pop(2)
                k.poly([t[0] for t in q], [t[2] for t in q], color, surf, [t[1] for t in q])
        k.finish = of
    def tube(k, pts, r, color, seg=8, surf="painted", closed=False, keep=False, flare=None, wind=None, uscale=1):
        """A pipe, branch, rail or dough rope along points. r: number, or a list with one radius per point. flare(a, i): factor for the radius
        (buttress roots). wind: list per point."""
        mr = r if isinstance(r, (int, float)) else max(r); ln = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
        if not keep and (k.far and (mr < .018 or ln < .16) or k.lod == 1 and (mr < .0028 or ln < .035)): return
        if k.lod and len(pts) > 4 and not closed: st = 2 if k.lod == 1 else 3; ix = list(range(0, len(pts) - 1, st)) + [len(pts) - 1]; r = r if isinstance(r, (int, float)) else [r[min(len(r) - 1, round(i * (len(r) - 1) / (len(pts) - 1)))] for i in ix]; wind = [wind[i] for i in ix] if wind else None; pts = [pts[i] for i in ix]
        seg = seg if k.near else (3 if mr < .022 else max(4, round(seg * .6))) if k.lod == 1 else (3 if mr < .05 else 5); surf, fin = k._surf(color, surf); of = k.finish; k.finish = fin if fin is not None else of; S = k._side(surf)
        n = len(pts); rr = [r] * n if isinstance(r, (int, float)) else [r[min(len(r) - 1, round(i * (len(r) - 1) / max(1, n - 1)))] for i in range(n)]; per = max(1, round(2 * math.pi * mr / S * uscale)) if mr > .05 else max(.125, round(2 * math.pi * mr / S * 8) / 8)
        t0 = norm(sub(pts[1], pts[0])); ref = (0, 1, 0) if abs(t0[1]) < .9 else (1, 0, 0); N = norm(cross(cross(t0, ref), t0)); rings = []; L = 0; off = (k.R.random() * 5, k.R.random() * 5)
        for i in range(n):
            t = norm(sub(pts[min(n - 1, i + 1)], pts[max(0, i - 1)])); N = norm(sub(N, mul(t, dot(N, t)))); B_ = cross(t, N); L += math.dist(pts[i], pts[i - 1]) if i else 0; ring = []
            for j in range(seg + 1): a = 2 * math.pi * j / seg; q = add(mul(N, math.cos(a)), mul(B_, math.sin(a))); f = flare(a, i) if flare else 1; w = (L / S + off[0], j / seg * per + off[1]) if surf != "bark" else (j / seg * per + off[1], L / S + off[0]); ring.append((add(pts[i], mul(q, rr[i] * f)), q, w))
            rings.append(ring)
        for i, (a, b) in enumerate(zip(rings, rings[1:])):
            for j in range(seg): q = [a[j], a[j + 1], b[j + 1], b[j]]; k.poly([t[0] for t in q], [t[2] for t in q], color, surf, [t[1] for t in q], wind=[wind[i], wind[i], wind[i + 1], wind[i + 1]] if wind else None)
        if not closed and k.near and mr > .004:
            for ring, s in ((rings[0], -1), (rings[-1], 1)): q = ring[:-1] if s > 0 else ring[:-1][::-1]; k.poly([t[0] for t in q], [t[2] for t in q], color, surf)
        k.finish = of
    # ----- walls -----
    def wall(k, x0, x1, y0, y1, color, holes=(), surf="plaster", gable=None, detail=None, depth=.065, ground=True, reveal=None, corners=.016, foot=None):
        """A wall in the current frame (use k.on). holes: windows and doors from k.win() / k.door(). gable: (middle x, top y, half width)
        makes the top a pointed gable that starts at y1. The wall is a net, so that it can bulge and hold soft shadows; its corners and the
        edges of the openings are rounded. corners: radius, or (left, right); 0 where the wall meets something else."""
        holes = [h for h in holes if h]; top = gable[1] if gable else y1; S = LAYERS[surf]["size"]; ou, ov = k_off(color) + round(k.m.o[0] * 3 + k.m.X[2] * 2, 2), 0; r0, r1 = (corners, corners) if isinstance(corners, (int, float)) else corners; r0, r1 = (r0, r1) if k.near else (0, 0); re = .007 if k.near else 0; detail = detail or (.17, .6, 9)[k.lod]
        tc = lambda x, y: (x / S + ou, y / S + ov); X0_, X1_ = x0 + r0, x1 - r1; xs, ys = {X0_, X1_}, {y0, top}
        if gable: xs.add(gable[0]); ys.add(y1)
        big = []
        if not k.far:
            ys.add(y1)
            for h in holes: e = 0 if h.get("arch") else re; q = (h["x"] - h["w"] / 2 - e, h["x"] + h["w"] / 2 + e, max(y0, h["y"] - e), h["y"] + h["h"] + e); big.append(q); xs |= {q[0], q[1]}; ys |= {q[2], q[3]}
            def fill(V, lo, hi, edge):
                V |= {q for q in edge if lo + .03 < q < hi - .03 and all(abs(q - s) > .035 for s in V)}; L = sorted(V)
                for a, b in zip(L, L[1:]): n = math.ceil((b - a) / detail - .15); V |= {a + (b - a) * i / n for i in range(1, n)}
            fill(xs, X0_, X1_, [x0 + .07, x1 - .07] if k.near else []); fill(ys, y0, top, ([y0 + .05, y0 + .14, y1 - .08] if ground else [y1 - .08]) if k.near else [])
        xs, ys = sorted(xs), sorted(ys); inside = lambda a, b, c, d: any(q[0] - 1e-6 <= a and b <= q[1] + 1e-6 and q[2] - 1e-6 <= c and d <= q[3] + 1e-6 for q in big); roofline = lambda x: y1 + (gable[1] - y1) * max(0, 1 - abs(x - gable[0]) / gable[2])
        for a, b in zip(xs, xs[1:]):
            for c, d in zip(ys, ys[1:]):
                if d - c < 1e-6 or b - a < 1e-6 or inside(a, b, c, d): continue
                pts = [(a, c), (b, c), (b, d), (a, d)]
                if gable and d > y1 + 1e-6:
                    la, lb = roofline(a), roofline(b); out = []
                    for i in range(4):
                        p, q = pts[i], pts[(i + 1) % 4]; fp = (la + (lb - la) * (p[0] - a) / (b - a)) - p[1]; fq = (la + (lb - la) * (q[0] - a) / (b - a)) - q[1]
                        if fp >= -1e-9: out.append(p)
                        if (fp > 1e-9 and fq < -1e-9) or (fp < -1e-9 and fq > 1e-9): t = fp / (fp - fq); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
                    pts = out
                    if len(pts) < 3: continue
                k.poly([(p[0], p[1], 0) for p in pts], [tc(*p) for p in pts], color, surf, (0, 0, 1))
        for r, xe, sg in ((r0, X0_, -1), (r1, X1_, 1)):   # each wall turns half of the corner
            if r <= 0: continue
            o, zz = xe + sg * r * .7071, -r * .2929; yy = [y for y in ys if y <= y1 + 1e-6]
            for c, d in zip(yy, yy[1:]):
                q = [(xe, c, 0), (o, c, zz), (o, d, zz), (xe, d, 0)]; uv = [tc(xe, c), tc(xe + sg * r * .785, c), tc(xe + sg * r * .785, d), tc(xe, d)]; nn = [(0, 0, 1), (sg * .7071, 0, .7071), (sg * .7071, 0, .7071), (0, 0, 1)]; w = [0, .8, .8, 0]
                if sg < 0: q, uv, nn, w = q[::-1], uv[::-1], nn[::-1], w[::-1]
                k.poly(q, uv, color, surf, nn, wear=w)
        for h in holes:
            X0, X1, Y0, Y1 = h["x"] - h["w"] / 2, h["x"] + h["w"] / 2, h["y"], h["y"] + h["h"]; dp = h.get("depth", depth)
            if not k.far:
                rc = reveal or color; rs = "plaster" if surf in ("brick",) or reveal else surf; Sr = LAYERS[rs]["size"]; ar = h.get("arch", 0); e = 0 if ar else re; low = h.get("open_bottom") and Y0 - re <= y0 + .02
                def cuts(p, q):   # the points of the wall's net between p and q: the reveal is divided there too, or fine slits open where the wall bends
                    v = 1 if abs(p[0] - q[0]) < 1e-6 else 0; lo, hi = sorted((p[v], q[v])); L = [c for c in (ys if v else xs) if lo + .004 < c < hi - .004]; L = L if p[v] < q[v] else L[::-1]; return [(p[0], c) if v else (c, p[1]) for c in L]
                sides = [((X0, Y0), (X0, Y1 - ar), (1, 0, 0)), ((X1, Y1 - ar), (X1, Y0), (-1, 0, 0))]
                if not h.get("open_bottom"): sides.append(((X1, Y0), (X0, Y0), (0, 1, 0)))
                if ar:  # a round or shallow arch: fill the two corners of the hole, then line the curve
                    N = (12 if h["w"] > .4 else 8) if k.near else 6; cx = h["x"]; hw = h["w"] / 2; C = [(cx - hw * math.cos(math.pi * i / N), Y1 - ar + ar * math.sin(math.pi * i / N)) for i in range(N + 1)]
                    for i in range(N):
                        o = (X0, Y1) if i < N // 2 else (X1, Y1); tri = [o, C[i], C[i + 1]]
                        if i in (0, N // 2): tri[1:1] = cuts(o, C[i])
                        if i in (N // 2 - 1, N - 1): tri += cuts(C[i + 1], o)
                        k.poly([(p[0], p[1], 0) for p in tri], [tc(*p) for p in tri], color, surf, (0, 0, 1)); a, b = C[i], C[i + 1]; sides.append((a, b, norm((cx - (a[0] + b[0]) / 2, -(a[1] + b[1]) / 2 + Y1 - ar, 0))))
                else: sides.append(((X0, Y1), (X1, Y1), (0, -1, 0)))
                if h.get("joint", True):   # a dark strip behind the edge of the frame: where wall and frame bend apart, you see a shadow and not the sky
                    for a, b, n in sides + ([((X0, Y0), (X1, Y0), (0, 1, 0))] if h.get("open_bottom") else []):
                        u = ((b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)); r = .03 if len(sides) < 6 or abs(n[0]) == 1 or abs(n[1]) == 1 else .012
                        P = [(a[0] - n[0] * .03 - u[0] * r, a[1] - n[1] * .03 - u[1] * r), (b[0] - n[0] * .03 + u[0] * r, b[1] - n[1] * .03 + u[1] * r), (b[0] + n[0] * .010, b[1] + n[1] * .010), (a[0] + n[0] * .010, a[1] + n[1] * .010)]
                        if (P[1][0] - P[0][0]) * (P[2][1] - P[0][1]) - (P[1][1] - P[0][1]) * (P[2][0] - P[0][0]) < 0: P = P[::-1]
                        k.poly([(p[0], p[1], -dp - .002) for p in P], [tc(*p) for p in P], "#40372E", "plaster", (0, 0, 1))
                for a, b, n in [(p, q, n) for a, b, n in sides for L in [[a] + (cuts(a, b) if min(abs(a[0] - b[0]), abs(a[1] - b[1])) < 1e-6 else []) + [b]] for p, q in zip(L, L[1:])]:
                    l = math.dist(a, b); k.poly([(a[0], a[1], -e), (a[0], a[1], -dp), (b[0], b[1], -dp), (b[0], b[1], -e)], [(0, a[1] / Sr), (dp / Sr, a[1] / Sr), (dp / Sr, b[1] / Sr + (l / Sr if n[1] else 0)), (0, b[1] / Sr + (l / Sr if n[1] else 0))], rc, rs, n)
                    if e:   # the rounded edge of the opening
                        end = lambda v, lo, hi: -e if abs(v - lo) < 1e-6 else e if abs(v - hi) < 1e-6 else 0; o = lambda p: (p[0] - n[0] * e + (0 if n[0] else end(p[0], X0, X1)), p[1] - n[1] * e + (0 if n[1] else end(p[1], Y0, Y1)), 0); f = [o(a), (a[0], a[1], -e), (b[0], b[1], -e), o(b)]
                        if n[0] and h.get("open_bottom"): f = [(x, max(y, y0), z) for x, y, z in f]
                        k.poly(f, [tc(p[0] - p[2] * n[0], p[1] - p[2] * n[1]) for p in f], color, surf, [(0, 0, 1), n, n, (0, 0, 1)], wear=.8)
            h["make"](k)
    def quoins(k, x, y0, y1, color="#FFFFFF", side=1, h=.10, w=.13, t=.010, surf="ashlar"):
        """Corner stones up the edge of a wall at x (side 1: the wall lies to the left of x, -1: to the right). Do it on both faces."""
        n = max(1, round((y1 - y0) / h)); hh = (y1 - y0) / n; f = abs(k.m.X[0]) > .5
        for i in range(n): ww = w * (.62 if (i % 2 == 0) == f else 1) * (1 + (k.R.random() - .5) * .1); k.plaque(x - side * (ww / 2 - t), y0 + hh * (i + .5), ww, hh - .008, t, color, b=.006, surf=surf, vert=False, caps="flat", wob=0)
        if k.near:   # the stones stick out past the corner and have no back: closed here, or the sky shows through where the other face has no stones
            S = LAYERS[surf]["size"]; q = [(x - side * .016, y0), (x + side * t, y0), (x + side * t, y1), (x - side * .016, y1)]; k.poly([(a, c, 0) for a, c in q], [(c / S, a / S) for a, c in q], color, surf, (0, 0, -1), ao=.75)
    def plinth(k, w, d, h, color="#FFFFFF", x=0, z=0, surf="stonewall", out=.02, ledge=True):
        """The stone foot of a building: rough blocks with a sloping top edge."""
        with k.at(x, 0, z):
            k.block(-w / 2 - out, w / 2 + out, -d / 2 - out, d / 2 + out)
            for s, L, o in (("+z", w, d), ("-z", w, d), ("+x", d, w), ("-x", d, w)):
                with k.on(s, o / 2 + out):
                    k.wall(-L / 2 - out, L / 2 + out, 0, h, color, surf=surf, corners=.012)
                    if ledge and not k.far: S = LAYERS[surf]["size"]; X = L / 2 + out; k.poly([(-X, h, 0), (X, h, 0), (X - out, h + out * .8, -out), (-X + out, h + out * .8, -out)], [(-X / S, h / S), (X / S, h / S), (X / S, (h + out) / S), (-X / S, (h + out) / S)], color, surf, [(0, .5, .8), (0, .5, .8), (0, .8, .5), (0, .8, .5)], wear=.7)
    def bare(k, x, y, w, h, surf="brick", seed=0, color="#FFFFFF", edge="#CDBF9F"):
        """A place where the plaster has come off and shows the brick below."""
        if not k.near: return
        n = 13; S = LAYERS[surf]["size"]; r = random.Random(seed * 31 + 7); o = [(x + math.cos(6.2832 * i / n) * w / 2 * (f := .68 + .5 * r.random()), y + math.sin(6.2832 * i / n) * h / 2 * f) for i in range(n)]; i_ = [(x + (a - x) * .93, y + (b - y) * .90) for a, b in o]
        k.poly([(a, b, .0035) for a, b in i_], [(a / S, b / S) for a, b in i_], color, surf, (0, 0, 1), ao=.80)
        for i in range(n):
            j = (i + 1) % n; k.poly([(*o[i], .0012), (*o[j], .0012), (*i_[j], .0066), (*i_[i], .0066)], [(o[i][0], o[i][1]), (o[j][0], o[j][1]), i_[j], i_[i]], edge, "plaster", [(math.cos(6.2832 * i / n) * .6, math.sin(6.2832 * i / n) * .6, .7), (math.cos(6.2832 * j / n) * .6, math.sin(6.2832 * j / n) * .6, .7), (0, 0, 1), (0, 0, 1)]); k.poly([(*i_[i], .0066), (*i_[j], .0066), (*i_[j], .0030), (*i_[i], .0030)], [i_[i], i_[j], i_[j], i_[i]], "#CFC3AE", "plaster", (-math.cos(6.2832 * i / n), -math.sin(6.2832 * i / n), .3), ao=.55)
    # ----- openings -----
    def pane(k, h, name, dp, surf="art", color="#FFFFFF", finish="glass"):
        X0, X1, Y0, Y1 = h["x"] - h["w"] / 2, h["x"] + h["w"] / 2, h["y"], h["y"] + h["h"]; ar = h.get("arch", 0); c = k.cell(name)
        if name.startswith("shop") and name in layout.W and h["w"] / h["h"] < 1.3: part = max(.3, h["w"] / h["h"] / 1.5); u0 = (1 - part) * (.5 + (rnd(h["x"] * 5.1 + h["y"]) - .5) * .5); c = k.cell(name, u0, 0, u0 + part, 1)   # a narrow window shows a part of the room, not a squashed one
        def uv(x, y): s, t = (x - X0) / (X1 - X0), (y - Y0) / (Y1 - Y0); return (c[0][0] + (c[1][0] - c[0][0]) * s, c[0][1] + (c[3][1] - c[0][1]) * t)
        pts = [(X0, Y0), (X1, Y0), (X1, Y1 - ar)]
        if ar: N = (12 if h["w"] > .4 else 8, 6, 4)[k.lod]; pts += [(h["x"] + h["w"] / 2 * math.cos(math.pi * i / N), Y1 - ar + ar * math.sin(math.pi * i / N)) for i in range(1, N)]
        pts.append((X0, Y1 - ar))
        with k.having(finish=finish): k.poly([(p[0], p[1], dp) for p in pts], [uv(*p) for p in pts], color, k.sheet(name, surf), (0, 0, 1))
    def win(k, x, y, w, h, look=None, arch=0, frame="#E9E3D4", trim=None, sill=STONE, shutters=None, box=None, bars=(1, 1), depth=.065, leaf="louvre", tw=.034, hood=False, t=.020, trimsurf=None):
        """A window: x middle, y bottom edge. look: which view (0-7) or a picture name. trim: colour of a surround (stone or wood).
        shutters: colour. box: "red" or "mix" flowers. bars: panes across and up. Returns a hole for k.wall()."""
        look = f"win:{int(rnd(x * 7.3 + y * 13.1 + w * 3 + k.m.o[0] * 5 + k.m.X[2] * 9) * 8)}" if look is None else (f"win:{look}" if isinstance(look, int) else look); H = dict(x=x, y=y, w=w, h=h, depth=depth, arch=arch); ts = trimsurf or ("timber" if trim and lum(trim) < .30 else "ashlar" if trim else None)
        def make(k):
            X = w / 2; Y1 = y + h - arch
            if k.far:
                k.pane(dict(H, x=x), look, .010); k._flat(x, y - .012, w + .07, .035, .016, sill, "ashlar", 0, 0, False) if sill and w > .2 else None
                if shutters: [k._flat(x + s * (w / 2 + w * .27), y + h / 2, w * .48, h, .014, shutters, "planks", 0, 0, True) for s in (-1, 1)]
                if box: k.pic(x, y - .05, w + .06, .13, "row:" + box, .05, surf="leaf", n=(0, .5, .8))
                return
            d = -depth; k.pane(H, look, d + .004); b = dict(surf="painted", slim=True, z=d, b=.003, keep=True, wob=0); thin = dict(b, b=0); inn = w - 2 * t
            for sx in (-1, 1): k.plaque(x + sx * (X - t / 2), (y + Y1) / 2, t, Y1 - y, .026, frame, **b)
            k.plaque(x, y + t * .6, inn, t * 1.2, .030, frame, **b)
            if arch: k.arc(x, Y1, X - t / 2, arch - t / 2, t, .026, frame, z=d)
            else: k.plaque(x, y + h - t / 2, inn, t, .026, frame, **b)
            for q in range(1, bars[0]):
                bx = x - X + w * q / bars[0]; tp = Y1 + (arch * math.sqrt(max(0, 1 - ((bx - x) / X) ** 2)) if arch else 0); main = bars[0] == 2 or (bars[0] == 4 and q == 2); k.plaque(bx, (y + tp) / 2, t * (1.25 if main else .62), tp - y - t, .024 if main else .016, frame, **(b if main else thin))
                if main and k.near: k.box(.007, .030, .012, IRON, bx + .002, (y + Y1) / 2 - .03, d + .026, b=0)
            for q in range(1, bars[1]): k.plaque(x, y + (Y1 - y) * (q / bars[1] if bars[1] > 2 else .66), inn, t * .55, .015, frame, **thin)
            if trim:
                o = dict(surf=ts, b=.006, wob=.0015)
                for sx in (-1, 1): k.plaque(x + sx * (X + tw / 2), (y + Y1) / 2, tw, Y1 - y, .016, trim, slim=True, **o)
                if arch: k.arc(x, Y1, X + tw / 2, arch + tw / 2, tw, .016, trim, surf=ts)
                else: k.plaque(x, y + h + tw * .6, w + tw * 2 + .024, tw * 1.25, .022, trim, **o)
            if arch and trim and k.near: k.plaque(x, y + h + tw * .5, tw * 1.2, tw * 1.7, .027, trim, surf=ts)   # keystone
            if hood: k.box(w + .13, .026, .055, trim or sill, x, y + h + tw * 1.15, .024, hide="-z", surf=ts or "ashlar")
            if box: k.flowerbox(x, y - .012, w + .05, box)
            if sill: k.bar((x - w / 2 - .035 - (tw if trim else 0), y - .012, .014), (x + w / 2 + .035 + (tw if trim else 0), y - .012, .014), .075, .028, sill, "ashlar" if sill != trim or ts != "timber" else "timber", norm((0, 1, .10)), .007, hide="", keep=True)
            if shutters:
                sw = w * .5
                for s in (-1, 1): k.shutter(x + s * (X + (tw if trim else .006)), y - .004, s * sw, Y1 - y + .008 + (arch * .5 if arch else 0), shutters, leaf)
        H["make"] = make; return H
    def arc(k, x, y, rx, ry, w, t, color, z=0, a0=0, a1=math.pi, n=None, surf="painted"):
        """A curved flat bar (window heads, door arches)."""
        n = n or ((12 if rx > .19 else 8) if k.near else 6); S = LAYERS[surf]["size"]; hw = w / 2; e = min(.005, w * .25, t * .5) if k.near else 0; o_ = k.R.random() * 5
        for i in range(n):
            q0, q1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n; P = lambda a, o, zz: (x + math.cos(a) * (rx + o), y + math.sin(a) * (ry + o), z + zz); uv = lambda a, v: (a * (rx + ry) / 2 / S + o_, v / S + o_); c = lambda a: (math.cos(a), math.sin(a), 0); m = lambda a: mul(c(a), -1); F = (0, 0, 1)
            strip = [(-hw, 0, m), (-hw, t - e, m), (-hw + e, t, None), (hw - e, t, None), (hw, t - e, c), (hw, 0, c)]
            for (o1, z1, n1), (o2, z2, n2) in zip(strip, strip[1:]):
                if abs(o1 - o2) + abs(z1 - z2) < 1e-6: continue
                v1, v2 = o1 + z1, o2 + z2; k.poly([P(q0, o1, z1), P(q0, o2, z2), P(q1, o2, z2), P(q1, o1, z1)], [uv(q0, v1), uv(q0, v2 + .001), uv(q1, v2 + .001), uv(q1, v1)], color, surf, [n1(q0) if n1 else F, n2(q0) if n2 else F, n2(q1) if n2 else F, n1(q1) if n1 else F], wear=.7 if e and (n1 is None) != (n2 is None) else 0)
    def shutter(k, x, y, w, h, color, leaf="louvre", open_=.08):
        """An open shutter, hinged at x; w < 0: to the left. A frame with slanting slats, a little off the wall."""
        s = 1 if w > 0 else -1; a = abs(w); ang = -s * open_
        with k.at(x, y, .008, ry=ang):
            f = .024; cx = s * a / 2
            if not k.near: k._flat(cx, h / 2, a, h, .014, color, "planks", 0, 0, True); return
            for q in (0, 1): k.plaque(s * (f / 2 + q * (a - f)), h / 2, f, h, .016, color, b=.003, slim=True)
            for yy in (f / 2, h * .5, h - f / 2): k.plaque(cx, yy, a - 2 * f, f, .015, color, b=.003, slim=True)
            S = LAYERS["painted"]["size"]; k.poly([(cx - a / 2 + f, f, .002), (cx + a / 2 - f, f, .002), (cx + a / 2 - f, h - f, .002), (cx - a / 2 + f, h - f, .002)], [(0, 0), (.1, 0), (.1, .2), (0, .2)], color, "painted", (0, 0, 1), ao=.35)
            if leaf == "heart": 
                for lo, hi in ((f, h * .5 - f / 2), (h * .5 + f / 2, h - f)): k.plaque(cx, (lo + hi) / 2, a - 2 * f - .012, hi - lo - .012, .012, color, b=.006)
            else:
                for lo, hi in ((f, h * .5 - f / 2), (h * .5 + f / 2, h - f)):
                    n = max(2, round((hi - lo) / .019))
                    for i in range(n): yy = lo + (hi - lo) * i / n; dy = (hi - lo) / n; X = a / 2 - f; o = i * .37 % 1; k.poly([(cx - X, yy, .013), (cx + X, yy, .013), (cx + X, yy + dy * 1.15, .003), (cx - X, yy + dy * 1.15, .003)], [(o, 0), (o + 2 * X / S, 0), (o + 2 * X / S, .03), (o, .03)], color, "painted", [(0, .55, 1)] * 2 + [(0, .45, 1)] * 2, wear=[.9, .9, 0, 0])
            for yy in (.18, .82): k.box(.030, .010, .006, IRON, s * .012, h * yy, .018, b=0)
    def flowerbox(k, x, y, w, kind="red", color="#6E5138", z=0):
        """A wooden trough on two brackets with flowers that stand up and hang over (its top edge is at y + .05)."""
        k.box(w, .062, .080, color, x, y - .034, z + .050, b=.005, surf="planks", hide="-z")
        if k.near: [k.box(.008, .05, .07, IRON, x + s * w * .36, y - .050, z + .04, b=0) for s in (-1, 1)]
        k.flowers(x, y + .015, z + .05, w * 1.02, kind)
    def flowers(k, x, y, z, w, kind="red", h=.125, ry=0):
        """Flowers over the edge of a box, in overlapping bunches; y is the edge of the box."""
        n = max(2, round(w / (.052 if k.near else .12))); name = "row:" + kind; ar = layout.L[name][2] / layout.L[name][3]
        for i in range(n):
            for (dz, dy, tilt, sc, a) in (((-.012, .006, -.10, 1.0, .72), (.030, -.012, .60, 1.05, .95), (.045, -.030, .85, .80, 1.0)) if k.near else ((.01, -.01, .3, 1.15, .95),)):
                cx = x - w / 2 + w * (i + .5 + (k.R.random() - .5) * .7) / n; hh = h * sc * (.80 + k.R.random() * .45); ww = hh * (1.25 if k.near else 1.6); u = k.R.random() * (1 - 1.25 / ar); s, c = math.sin(tilt + (k.R.random() - .5) * .4), math.cos(tilt); yaw = (k.R.random() - .5) * .9; X = (math.cos(yaw) * ww / 2, (k.R.random() - .5) * .02, -math.sin(yaw) * ww / 2); up = (0, c * hh, s * hh * .8); o = (cx, y + dy, z + dz)
                pts = [sub(o, X), add(o, X), add(add(o, X), up), add(sub(o, X), up)]; k.poly(pts, k.cell(name, u, 0, u + 1.25 / ar, 1), "#FFFFFF", "leaf", [(-.3, .5, 1), (.3, .5, 1), (.3, 1, .7), (-.3, 1, .7)], ao=[a * .60, a * .60, a, a], wind=[0, 0, .25, .25])
    def door(k, x, y, w, h, color="door", arch=0, glass=True, frame="#E3DBC9", trim=None, step=2, lamp=True, kind="panel", name="door", depth=.075, tw=.042, number=None, trimsurf=None, surf="planks"):
        """A door: x middle, y sill. The leaf is its own node, hinged on its left, so it can open. Behind it is a dark hall."""
        surf = "painted" if kind == "panel" and surf == "planks" else surf   # panelled doors are painted; board doors show their planks
        H = dict(x=x, y=y, w=w, h=h, depth=depth, arch=arch, open_bottom=True); ts = trimsurf or ("timber" if trim and lum(trim) < .30 else "ashlar")
        def make(k):
            Y1 = y + h - arch; X = w / 2; d = -depth
            if name: k.anchor("door", x, y, .02, w=round(w, 3), h=round(h, 3), out=.3)
            steps = lambda: [k.box(w + .12 + .10 * s, .040, .12 + .080 * s, "#FFFFFF", x, y - .039 * (s + 1), (.12 + .080 * s) / 2 - .02, b=.011, surf="ashlar", hide="-y", keep=True, wob=.002) for s in range(step)]
            if k.far: k._flat(x, y + (h - arch * .4) / 2, w, h - arch * .4, .012, color, surf, 0, 0, True); k.pic(x, y + h * .56, w * .55, h * .26, "lead" if kind == "lead" else "win:5", .016) if glass else None; steps() if step else None; return
            k.pane(H, "dark", d - .014, finish=0); b = dict(surf="painted", slim=True, z=d, b=.004, keep=True)
            for sx in (-1, 1): k.plaque(x + sx * (X - .012), (y + Y1) / 2, .024, Y1 - y, .026, frame, **b)
            if arch: k.arc(x, Y1, X - .012, arch - .012, .024, .026, frame, z=d)
            else: k.plaque(x, y + h - .012, w - .048, .024, .026, frame, **b)
            leafh = Y1 - y - (.012 if not arch else 0); lw = w - .048
            if arch: k.arcpane(x, Y1, X - .02, arch - .02, d + .006, "lead" if glass else None, color); k.plaque(x, Y1, w - .048, .024, .024, frame, **b); leafh -= .012
            with k.part(name or "door2", (x - lw / 2, y, d + .006)):
                t = .018; k.plaque(x, y + leafh / 2, lw, leafh, t, color, z=d + .004, surf=surf, vert=True, b=.004, keep=True, grid=12, wob=0); zf = d + .004 + t; gl = leafh * .40 if glass and not arch or glass == "big" else 0; o = dict(surf=surf, z=zf, keep=True)
                if gl:
                    gy = y + leafh * .50; gw = lw * .64; G_ = dict(x=x, y=gy, w=gw, h=gl); k.pane(G_, "win:5" if kind != "lead" else "lead", zf + .004)
                    if k.near:
                        for sx in (-1, 1): k.plaque(x + sx * gw / 2, gy + gl / 2, .018, gl + .018, .010, color, slim=True, b=.004, **o)
                        for sy in (0, 1): k.plaque(x, gy + gl * sy, gw - .018, .018, .010, color, slim=True, b=.004, **o)
                        k.plaque(x, gy + gl / 2, .011, gl, .008, color, slim=True, b=.002, **o); k.plaque(x, gy + gl * .5, gw, .011, .008, color, slim=True, b=.002, **o)
                if kind == "board":
                    for q in (.16, .80): k.plaque(x, y + leafh * q, lw * .94, .038, .013, color, surf="timber", z=zf, b=.004); k.plaque(x - lw * .10, y + leafh * q, lw * .70, .014, .016, IRON, z=zf + .003, b=.003)
                    if k.near: [k.ball(.0045, IRON, x - lw * .40 + lw * .2 * i, y + leafh * q, zf + .020, sz=.6, seg=6) for q in (.16, .80) for i in range(4)]
                else:
                    for r0, rh in (((.09, .34),) if gl else ((.07, .38), (.52, .38))):
                        for sx in (-1, 1): k.plaque(x + sx * lw * .22, y + leafh * (r0 + rh / 2), lw * .33, leafh * rh, .012, color, b=.009, vert=True, wob=0, **dict(o, surf="painted" if surf == "painted" else "timber"))
                k.box(.022, .070, .005, GOLD, x + lw * .39, y + leafh * .43, zf + .002, b=.002); k.ball(.0095, GOLD, x + lw * .39, y + leafh * .48, zf + .022, seg=8); k.tube([(x + lw * .39, y + leafh * .48, zf + .02), (x + lw * .27, y + leafh * .482, zf + .024)], .0045, GOLD, 5)
            k.box(w, .014, .10, "#FFFFFF", x, y - .010, d + .06, b=.003, surf="ashlar", hide="-y")
            if trim:
                o = dict(surf=ts, wob=.0018)
                for sx in (-1, 1): k.plaque(x + sx * (X + tw / 2), (y + .10 + Y1) / 2, tw, Y1 - y - .10, .020, trim, b=.006, **o); k.plaque(x + sx * (X + tw / 2), y + .05, tw + .014, .10, .028, trim, b=.007, **o)
                if arch: k.arc(x, Y1, X + tw / 2, arch + tw / 2, tw, .020, trim, surf=ts); k.plaque(x, y + h + tw * .5, tw * 1.3, tw * 1.9, .034, trim, **o)
                else: k.plaque(x, y + h + tw * .7, w + tw * 2 + .03, tw * 1.4, .026, trim, b=.006, **o); k.box(w + tw * 2 + .06, .024, .058, trim, x, y + h + tw * 1.4, .024, hide="-z", surf=ts)
            steps()
            if lamp: k.walllamp(x + X + (tw if trim else 0) + .085, y + h * .84)
        H["make"] = make; return H
    def arcpane(k, x, y, rx, ry, z, name, color):
        N = 12 if k.near else 6; pts = [(x + rx * math.cos(math.pi * i / N), y + ry * math.sin(math.pi * i / N), z) for i in range(N + 1)]
        if name:
            c = k.cell(name); uvs = [(c[0][0] + (c[1][0] - c[0][0]) * ((p[0] - x) / rx * .5 + .5), c[0][1] + (c[3][1] - c[0][1]) * (.3 + .5 * (p[1] - y) / ry)) for p in pts]
            with k.having(finish="glass"): k.poly(pts, uvs, "#FFFFFF", k.sheet(name), (0, 0, 1))
        else: k.poly(pts, [(p[1] / .8, -p[0] / .8) for p in pts], color, "planks", (0, 0, 1))
    def clockhands(k, r, x=0, y=0, z=.012, name="uhr", color="#2B2622"):
        """The two hands on a clock face of radius r (picture "clock"), in front of it at z. In the game they show the time."""
        if k.far: return
        N_ = k.m.Z; ax = max(range(3), key=lambda i: abs(N_[i])); sg = 1 if N_[ax] > 0 else -1
        for part, l, w, sp, dz, turn in (("h", .50, .085, 1, 0, -.9), ("m", .76, .055, 12, .004, 1.05)):
            with k.part(f"{name}-{part}", (x, y, z + dz)):
                P = [(-w, -.14), (w, -.14), (w * .75, l * .8), (0, l), (-w * .75, l * .8)]; t = 0 if k.near else turn; q = [(x + (a * math.cos(t) + b * math.sin(t)) * r, y + (b * math.cos(t) - a * math.sin(t)) * r, z + dz) for a, b in P]   # farther away the hands stand still
                k.poly(q, [(p[0], p[1]) for p in q], color, "metal", (0, 0, 1)); k.poly(q[::-1], [(p[0], p[1]) for p in q[::-1]], color, "metal", (0, 0, -1)) if k.near else None
            k.anim(f"{name}-{part}", "clock", "xyz"[ax], sp * sg)
    def walllamp(k, x, y, s=1):
        """A small iron lantern on a scrolled bracket."""
        if not k.far:
            k.plaque(x, y, .024 * s, .07 * s, .008, IRON); k.tube([(x, y - .012 * s, .006), (x, y + .012 * s, .022 * s), (x, y + .044 * s, .038 * s), (x, y + .050 * s, .056 * s), (x, y + .038 * s, .066 * s)], .0045 * s, IRON, 6); k.lantern(x, y - .056 * s, .066 * s, s * .66)
        k.anchor("light", x, y - .02, .07)
    def lantern(k, x, y, z, s=1):
        """The glass box of a lantern: y is its foot; about .17 tall at s = 1."""
        c = layout.B["lamp"]; g = 4 if k.far else 6
        with k.having(finish="glass", solid=False):
            for i in range(g):
                a0, a1 = 6.2832 * i / g, 6.2832 * (i + 1) / g; am = (a0 + a1) / 2; P = lambda a, r, yy: (x + math.sin(a) * r * s, y + yy * s, z + math.cos(a) * r * s); k.poly([P(a0, .026, .010), P(a1, .026, .010), P(a1, .042, .102), P(a0, .042, .102)], [(c[0] + 6, c[1] + 26), (c[0] + 26, c[1] + 26), (c[0] + 26, c[1] + 6), (c[0] + 6, c[1] + 6)], "#FFF1C4", "art", (math.sin(am), -.17, math.cos(am)), ao=1)
        k.lathe([(.012 * s, -.012 * s), (.020 * s, -.004 * s), (.034 * s, 0), (.030 * s, .012 * s)], IRON, 6, x, y, z, smooth=False); k.lathe([(.040 * s, -.004 * s), (.058 * s, 0), (.048 * s, .014 * s), (.022 * s, .036 * s), (.012 * s, .050 * s), (.014 * s, .060 * s), (.006 * s, .070 * s), (0, .084 * s)], IRON, 6, x, y + .100 * s, z, smooth=False, keep=not k.far)
        if k.near:
            for i in range(6): a = 6.2832 * i / 6; c_, q = math.sin(a), math.cos(a); k.tube([(x + c_ * .027 * s, y + .01 * s, z + q * .027 * s), (x + c_ * .043 * s, y + .102 * s, z + q * .043 * s)], .0032 * s, IRON, 4)
    # ----- roofs -----
    def slope(k, a, b, c, d, color, thick=.026, surf="rooftile", step=.010, under=OLDWOOD, hidden_under=False, edge=True):
        """One roof plane: eave a (left) to b (right), ridge c (right) to d (left), seen from outside. Near: every tile lies on its own,
        exactly over its picture; farther away: rows, then flat."""
        X = norm(sub(b, a)); n = norm(cross(sub(b, a), sub(lerp(d, c, .5), lerp(a, b, .5)))); up = norm(cross(n, X)); Ht = dot(sub(lerp(d, c, .5), a), up); gx, gy = LAYERS[surf].get("grid", (10, 10)); S = LAYERS[surf]["size"]; tw, th = S / gx, S / gy; rows = max(2, round(Ht / th)); Wd = dot(sub(b, a), X); base = int(k.R.random() * gx); R0 = 2 * int(k.R.random() * 40) + rows * 2
        la, lb = [dot(sub(p, a), X) for p in (d, c)]; edges = lambda t: (la * t, Wd + (lb - Wd) * t); PT = lambda x, t, o: add(add(add(a, mul(X, x)), mul(up, Ht * t)), mul(n, thick + o))
        if not k.near or surf == "straw":
            g = 1 if k.far else max(2, round(rows / 5)); nc = max(1, round(Wd / (1.2 if k.far else .5)))
            for r in range(g):
                t0, t1 = r / g, (r + 1) / g; (x0, x1), (x2, x3) = edges(t0), edges(t1)
                for q in range(nc):
                    f = [(x0 + (x1 - x0) * q / nc, t0), (x0 + (x1 - x0) * (q + 1) / nc, t0), (x2 + (x3 - x2) * (q + 1) / nc, t1), (x2 + (x3 - x2) * q / nc, t1)]; k.poly([PT(x, t, step * .6) for x, t in f], [(x / S + base / gx, (t * rows / gy) + 3) for x, t in f], color, surf, n)
        else:
            nc, nr = max(2, math.ceil(Wd / .28)), max(1, math.ceil(Ht / .28)); K = [.004 + .992 * j / nr for j in range(nr + 1)]; E_ = [edges(t) for t in K]; at_ = lambda q, j: PT(E_[j][0] + (E_[j][1] - E_[j][0]) * q / nc, K[j], -.011)
            for q in range(nc):   # dark boards just under the tiles, so that no light falls through the joints
                for j in range(nr): k.poly([at_(q, j), at_(q + 1, j), at_(q + 1, j + 1), at_(q, j + 1)][:3 if abs(E_[j + 1][1] - E_[j + 1][0]) < 1e-4 else 4], [(0, 0), (.3, 0), (.3, .3), (0, .3)][:3 if abs(E_[j + 1][1] - E_[j + 1][0]) < 1e-4 else 4], "#2A2320", "planks", n)
            for r in range(rows):
                t0, t1 = r / rows, (r + 1) / rows; (x0, x1), (x2, x3) = edges(t0), edges(t1); row = R0 - r; sh = (row % 2) * .5 if surf == "rooftile" else 0; vb, vt = -(row + 1) / gy, -row / gy; w = tw if surf == "rooftile" else tw * 1.5; off = -((base + sh) % 1) * tw
                lo, hi = min(x0, x2), max(x1, x3); i0 = math.floor((lo + sh * tw) / w); i1 = math.ceil((hi + sh * tw) / w)
                for i in range(i0, i1):
                    l, rr = i * w - sh * tw, (i + 1) * w - sh * tw; L0, R0_, L1, R1 = max(l, x0), min(rr, x1), max(l, x2), min(rr, x3)
                    if R0_ - L0 < .004 and R1 - L1 < .004: continue
                    R0_, R1 = max(R0_, L0), max(R1, L1); j = [(k.R.random() - .5) for _ in range(4)]; lift = step * (1 + j[0] * .55); tl = j[1] * step * .5; hid = .14 if r < rows - 1 else 0; tt = t1 + hid / rows; vt = (-row + hid) / gy; dn = j[2] * .10 / rows * (0 if r == 0 and edge is False else 1); u = lambda x: x / S + base / gx; tb = t0 + dn
                    B = [PT(L0, tb, lift - tl), PT(R0_, tb, lift + tl)]; Tp = [PT(L1, tt, -step * .06), PT(R1, tt, -step * .06)]; UB = [(u(L0), vb), (u(R0_), vb)]; UT = [(u(L1), vt), (u(R1), vt)]; nl, nr_ = norm(add(n, mul(X, -.20))), norm(add(n, mul(X, .20))); dk = -.002 if r else -thick - step; ps, us, ns, ws = B + Tp[::-1], UB + UT[::-1], [nl, nr_, nr_, nl], [.5, .5, 0, 0]
                    if math.dist(*Tp) < 1e-5: ps, us, ns, ws = ps[:3], us[:3], ns[:3], ws[:3]
                    if math.dist(*B) > 1e-5: k.poly(ps, us, color, surf, ns, wear=ws); k.poly([PT(L0, tb, dk), PT(R0_, tb, dk), B[1], B[0]], [(UB[0][0], vb + .010), (UB[1][0], vb + .010), (UB[1][0], vb + .004), (UB[0][0], vb + .004)], color, surf, norm(sub(mul(n, .35), up)), wear=[0, 0, .5, .5])
                    for xe, B_, T_, sg in ((L0, B[0], Tp[0], -1), (R0_, B[1], Tp[1], 1)):   # the open sides at the gable
                        if edge and (sg < 0 and L0 <= x0 + 1e-6 or sg > 0 and R0_ >= x1 - 1e-6): f = [PT(xe, tb, -thick), PT((L1 if sg < 0 else R1), t1, -thick), T_, B_]; f = f if sg > 0 else f[::-1]; k.poly(f, [(u(xe), vb + .003 * q) for q in range(4)], color, surf, mul(X, sg))
        if not hidden_under:
            pts = [d, c, b, a]
            if math.dist(d, c) < 1e-5: pts.pop(0)
            k.poly(pts, [(dot(sub(p, a), X) / .8, dot(sub(p, a), up) / .8) for p in pts], under, "planks", mul(n, -1))
    def gable(k, L, W, y, rise, color, over=.12, ends=.10, ridge="x", x=0, z=0, thick=.026, barge="#E9E0CC", rafters="#6E503A", sag=.030, caps=True, gutter=True, pipes=(), surf="rooftile", rafter_gap=.17):
        """A gable roof. L: length along the ridge, W: width across it (of the walls below), y: top of the walls."""
        with k.at(x, y, z, ry=0 if ridge == "x" else math.pi / 2):
            hw = W / 2; s = rise / hw; ov = over; lx = L / 2 + ends; ey = -ov * s; ez = hw + ov; k.sags.append((k.m, lx, rise, sag, ey)); bs = "painted" if barge and lum(barge) > .3 else "timber"
            for f in (1, -1):
                with k.at(ry=0 if f > 0 else math.pi):
                    k.slope((-lx, ey, ez), (lx, ey, ez), (lx, rise, 0), (-lx, rise, 0), color, thick, surf); n = norm((0, hw, rise))
                    for sx in (-1, 1):  # barge boards on both gable ends
                        if barge and not k.far: p, q = (sx * (lx - .010), ey + .004, ez - .004), (sx * (lx - .010), rise + .004, 0); k.bar(add(p, mul(n, -.016)), add(q, mul(n, -.016)), .064, .022, barge, bs, (sx, 0, 0), .005, .0015, .2, hide="", keep=True)
                        elif barge: S = .6; p, q = (sx * lx, ey, ez), (sx * lx, rise, 0); e = mul(n, -.045); t = mul(n, thick); g = [add(p, e), add(p, t), add(q, t), add(q, e)]; k.poly(g if sx < 0 else g[::-1], [(0, 0), (0, .1), (1, .1), (1, 0)] if sx < 0 else [(1, 0), (1, .1), (0, .1), (0, 0)], barge, bs)
                    if rafters and not k.far:
                        m = max(3, round(L / rafter_gap)) if k.near else 0
                        for i in range(m + 1 if m else 0): xx = -L / 2 + L * i / m; p = (xx, ey + .012, ez - .016); q = (xx, 0 + .008 + .02 * s, hw - .02); k.bar(add(p, mul(n, -.024)), add(q, mul(n, -.024)), .034, .040, rafters, "timber", n, .0045, 0, 9, "+z", "flat", keep=True)
                    if gutter and not k.far: k.gutter(-lx + .01, lx - .01, ey - .004 + thick, ez + .020)
                    for px, top in (pipes if f > 0 else ()): k.pipe(px, ey + thick - .02, ez + .020, hw + .022, top)
            if caps: k.ridgetiles((-lx - .004, rise + thick * .8, 0), (lx + .004, rise + thick * .8, 0), color)
    def eaves(k, lx, lz, y, color, surf="rooftile", z=0):
        """The front edge of the lowest row of tiles all around a hipped or mansard roof, for the levels without single tiles (k.hip does it itself)."""
        if k.near: return
        S = LAYERS[surf]["size"]
        for ry, w, d in ((0, lx, lz), (math.pi, lx, lz), (math.pi / 2, lz, lx), (-math.pi / 2, lz, lx)):
            with k.at(0, y, z), k.at(ry=ry): k.poly([(-w - .016, -.014, d + .006), (w + .016, -.014, d + .006), (w + .016, .036, d + .018), (-w - .016, .036, d + .018)], [(0, 0), (2 * w / S, 0), (2 * w / S, .04 / S), (0, .04 / S)], color, surf, (0, .3, 1))
    def ridgetiles(k, p, q, color, r=.040, surf="plaster"):
        if not k.near and math.dist(p, q) > (.75, .75, 1.8)[k.lod]:   # in pieces, so that it follows a sagging roof: otherwise a slit of sky shows along the ridge
            n = math.ceil(math.dist(p, q) / (.5, .5, 1.2)[k.lod]); L_ = lambda t: tuple(a + (b - a) * t for a, b in zip(p, q))
            for i in range(n): k.ridgetiles(L_(i / n), L_((i + 1) / n), color, r, surf)
            return
        d = sub(q, p); L = math.sqrt(dot(d, d)); X = norm(d); Z = norm(cross(X, (0, 1, 0))); Y = cross(Z, X); old = k.m; k.m = old * M(p, X, Y, Z); S = LAYERS[surf]["size"]
        if not k.near:
            for sg in (1, -1): k.poly([(0, -r * .45, r * sg), (L, -r * .45, r * sg), (L, r * .8, 0), (0, r * .8, 0)][::sg], [(0, 0), (L / S, 0), (L / S, .06), (0, .06)][::sg], color, surf, [(0, .5, sg), (0, .5, sg), (0, 1, sg * .3), (0, 1, sg * .3)][::sg])
            k.m = old; return
        n = max(2, round(L / .135)); seg = 6
        for i in range(n):
            j = (k.R.random() - .5) * .006; x0, x1 = L * i / n, L * (i + 1) / n + .012; r0, r1 = r * 1.12, r * .95; o = k.R.random() * 7; dy = (k.R.random() - .5) * .005; a_ = lambda t: -.22 + (math.pi + .44) * t; P = lambda x, rr, a: (x, math.sin(a) * rr - .006 + dy, math.cos(a) * rr + j); N = lambda a: (0, math.sin(a), math.cos(a))
            for t in range(seg):
                a0, a1 = a_(t / seg), a_((t + 1) / seg); uv = lambda x, a: (x / S + o, a * r / S + o)
                k.poly([P(x0, r0, a0), P(x1, r1, a0), P(x1, r1, a1), P(x0, r0, a1)], [uv(x0, a0), uv(x1, a0), uv(x1, a1), uv(x0, a1)], color, surf, [N(a0), N(a0), N(a1), N(a1)], wear=[.7, 0, 0, .7]); k.poly([P(x0, r0 * .72, a0), P(x0, r0, a0), P(x0, r0, a1), P(x0, r0 * .72, a1)], [uv(0, a0), uv(.02, a0), uv(.02, a1), uv(0, a1)], color, surf, (-1, 0, 0), ao=.5 if i else None)
        k.m = old
    def gutter(k, x0, x1, y, z, r=.021):
        seg = 5 if k.near else 2; S = LAYERS["metal"]["size"]
        with k.having(finish="zinc"):
            for j in range(seg):
                a0, a1 = math.pi + math.pi * j / seg, math.pi + math.pi * (j + 1) / seg; N = lambda a: (0, math.sin(a), math.cos(a)); m = max(1, round((x1 - x0) / .4)) if k.near else 1
                for i in range(m):
                    xa, xb = x0 + (x1 - x0) * i / m, x0 + (x1 - x0) * (i + 1) / m; P = lambda x, a, rr=r: (x, y + math.sin(a) * rr, z + math.cos(a) * rr); u = lambda x, a: (x / S, a * r / S); k.poly([P(xa, a1), P(xb, a1), P(xb, a0), P(xa, a0)][::1] if False else [P(xa, a0), P(xa, a1), P(xb, a1), P(xb, a0)], [u(xa, a0), u(xa, a1), u(xb, a1), u(xb, a0)], ZINC, "metal", [N(a0), N(a1), N(a1), N(a0)])
                    if k.near: k.poly([P(xb, a0, r * .9), P(xb, a1, r * .9), P(xa, a1, r * .9), P(xa, a0, r * .9)], [u(xb, a0), u(xb, a1), u(xa, a1), u(xa, a0)], LEAD, "metal", [mul(N(a0), -1), mul(N(a1), -1), mul(N(a1), -1), mul(N(a0), -1)])
        if k.near: k.tube([(x0, y + .001, z + r), (x1, y + .001, z + r)], .0042, ZINC, 5)
    def pipe(k, x, y, z, zw, foot):
        """A downpipe: from the gutter back to the wall (zw) and down to `foot` (relative to the roof's y)."""
        if k.far: return
        k.tube([(x, y, z), (x, y - .030, z), (x, y - .06, z - (z - zw) * .3), (x, y - .10, zw), (x, y - .15, zw), (x, foot + .07, zw), (x, foot + .035, zw + .012), (x, foot + .015, zw + .045)], .0135, ZINC, 8, keep=True)
        if k.near: [k.lathe([(.0165, 0), (.0165, .014)], LEAD, 8, x, foot + (y - foot) * q, zw, keep=True) for q in (.12, .45, .78)]
    def hip(k, L, W, y, rise, color, ridge=0, over=.11, x=0, z=0, thick=.026, fascia="#E9E0CC", ry=0, gutter=True, surf="rooftile"):
        """A hipped roof (ridge 0: a pyramid)."""
        with k.at(x, y, z, ry=ry):
            lx, lz, r = L / 2 + over, W / 2 + over, ridge / 2; A_, B_, C_, D_ = (-lx, 0, lz), (lx, 0, lz), (lx, 0, -lz), (-lx, 0, -lz); P, Q = (-r, rise, 0), (r, rise, 0); o = dict(hidden_under=True, edge=False, surf=surf)
            k.slope(A_, B_, Q, P, color, thick, **o); k.slope(C_, D_, P, Q, color, thick, **o); k.slope(B_, C_, Q, Q, color, thick, **o); k.slope(D_, A_, P, P, color, thick, **o); k.sags.append((k.m, lx, rise, .012, 0))
            k.poly([D_, C_, B_, A_], [(p[0] / .8, p[2] / .8) for p in (D_, C_, B_, A_)], OLDWOOD, "planks")
            if fascia: k.box(2 * lx - .02, .055, 2 * lz - .02, fascia, 0, -.034, 0, hide="+y", keep=True)
            u = thick * .8
            for a, b in ((A_, P), (B_, Q), (C_, Q), (D_, P)): k.ridgetiles(add(a, (0, u, 0)), add(b, (0, u, 0)), color, .034)
            if r > .03: k.ridgetiles(add(P, (0, u, 0)), add(Q, (0, u, 0)), color)
            k.eaves(lx, lz, 0, color, surf)
            if gutter and not k.far:
                for ang, w, d_ in ((0, lx, lz), (math.pi, lx, lz), (math.pi / 2, lz, lx), (-math.pi / 2, lz, lx)):
                    with k.at(ry=ang): k.gutter(-w, w, .020, d_ + .014)
    def dormer(k, x, y, z, w, h, d, wall, roof, look=None, frame="#E9E3D4", rise=None, face=0, trim=None, surf="plaster"):
        """A little house in the roof; y: its sill height, z: its front; d: how far it reaches back."""
        with k.at(x, y, z, ry=face):
            k.wall(-w / 2, w / 2, 0, h, wall, [k.win(0, h * .18, w * .58, h * .66, look, frame=frame, bars=(2, 1), sill=None if k.far else STONE, depth=.03, trim=trim)], gable=(0, h + (rise or w * .48), w / 2), ground=False, detail=.5, surf=surf); S = LAYERS[surf]["size"]
            for s in (-1, 1): pts = [(s * w / 2, 0, 0), (s * w / 2, 0, -d), (s * w / 2, h, -d), (s * w / 2, h, 0)]; pts = pts if s > 0 else pts[::-1]; k.poly(pts, [(-p[2] * s / S, p[1] / S) for p in pts], wall, surf)
            k.gable(d, w, h, rise or w * .48, roof, over=.035, ends=.045, ridge="z", z=-d / 2, thick=.02, rafters=None, sag=0, gutter=False, barge=trim or "#E9E0CC")
    def chimney(k, x, y, z, h, w=.14, d=None, color=BRICK, smoke=True, pots=1, surf="brick"):
        """y: a point below the roof surface where it starts; h: height above y. Lead at its foot, a corbelled head, clay pots."""
        d = d or w
        for s, (wd, dp) in {"+z": (w, d), "-z": (w, d), "+x": (d, w), "-x": (d, w)}.items():
            with k.at(x, y, z):
                with k.on(s, dp / 2): k.wall(-wd / 2, wd / 2, 0, h, color, surf=surf, detail=.14, ground=False, corners=.006)
        k.box(w + .030, .030, d + .030, color, x, y + h - .085, z, surf=surf, b=.004, keep=not k.far); k.box(w + .052, .034, d + .052, color, x, y + h - .055, z, surf=surf, b=.004, keep=True); k.box(w + .064, .026, d + .064, "#FFFFFF", x, y + h - .021, z, b=.008, surf="ashlar", keep=True)
        for i in range(pots): px = x + (i - (pots - 1) / 2) * w * .5; k.lathe([(.040, 0), (.032, .02), (.030, .07), (.036, .078), (.038, .090), (.030, .092), (.028, .06)], CLAY, 12, px, y + h + .003, z, cap=False, surf="plaster"); k.disc(.028, SOOT, px, y + h + .055, z, 8) if k.near else None
        if smoke: k.anchor("smoke", x, y + h + .12, z)
    # ----- small things -----
    def post(k, x, z, h, color, w=.03, y=0, surf="timber"): k.box(w, h, w, color, x, y, z, surf=surf, vert=True, b=.006, keep=not k.far)
    def sign(k, name, x, y, w, z=.03, t=.020):
        """A painted name board on a wall: a wooden panel with a moulded frame."""
        h = w / 4; X, Y = w / 2, h / 2; f = .016; k.poly([(x - X, y - Y, z + t * .5), (x + X, y - Y, z + t * .5), (x + X, y + Y, z + t * .5), (x - X, y + Y, z + t * .5)], k.cell("sign:" + name), "#FFFFFF", "art", (0, 0, 1))
        if not k.far:
            for s in (-1, 1): k.plaque(x, y + s * Y, w + f, f, t, "#5B4030", z=z - .004, surf="timber", b=.005); k.plaque(x + s * X, y, f, h - f, t, "#5B4030", z=z - .004, surf="timber", b=.005, slim=True)
        k.anchor("sign", x, y, z + t, w=w, h=h, name=name)
    def bracketsign(k, name, x, y, make, w=.20, h=.20, picture=None):
        """A forged arm sticking out of the wall with a board that swings (its own node); make(k) draws the emblem on it, facing +x.
        picture: the name of a painted sign ("baeckerei"), whose emblem is shown far away."""
        if k.far:
            k.box(.014, h, w, "#E9DCC0", x, y - h - .03, .12 + w / 2, keep=True)
            for sg in (1, -1) if picture else ():
                with k.at(x + sg * .0085, y - .03 - h / 2, .12 + w / 2, ry=sg * math.pi / 2): k.pic(0, .014 - h / 2, w - .028, h - .028, "sign:" + picture, 0, crop=(.060, .12, .250, .88))
            return
        with k.having(solid=False):
            k.plaque(x, y, .034, .12, .008, IRON); k.tube([(x, y + .02, .0), (x, y + .02, .16), (x, y + .02, .33)], .0062, IRON, 6); k.ball(.012, GOLD, x, y + .02, .338, seg=8)
            sp = lambda cy, cz, r0, r1, a0, a1, n=11: [(x, y + cy + math.sin(a0 + (a1 - a0) * i / n) * (r0 + (r1 - r0) * i / n), cz + math.cos(a0 + (a1 - a0) * i / n) * (r0 + (r1 - r0) * i / n)) for i in range(n + 1)]
            k.tube([(x, y - .055, .004)] + sp(-.012, .062, .042, .010, -2.4, 4.2), .0042, IRON, 5); k.tube([(x, y + .02, .27)] + sp(.050, .19, .034, .008, .2, 6.6), .0040, IRON, 5)
            with k.part(name, (x, y + .016, .20)):
                for q in (.13, .27): k.tube([(x, y + .016, q), (x, y - .03, q)], .003, IRON, 5)
                k.box(.020, h, w, "#5B4030", x, y - .03 - h, .20, b=.005, surf="timber"); k.box(.026, h - .035, w - .035, "#E9DCC0", x, y - .03 - h + .0175, .20, b=.003)
                for sg in (1, -1):
                    with k.at(x + sg * .0135, y - .03 - h / 2, .20, ry=sg * math.pi / 2): make(k)
    def awning(k, x, y, w, depth, colors, drop=.13, z=.01, n=None, valance=.05):
        """A striped cloth on an iron frame: it sags between the ribs and has a scalloped edge."""
        n = n or max(4, round(w / .105)); sw = w / n; rows = (5, 2, 1)[k.lod]; S = LAYERS["painted"]["size"]; sg = lambda xx: .008 * math.sin((xx - x) * 9 + 1) if k.near else 0; T_ = lambda t, xx: (y - drop * t - .030 * math.sin(math.pi * t) + sg(xx) * math.sin(math.pi * t), z + depth * t)
        for i in range(n):
            c = colors[i % len(colors)]; a, b = x - w / 2 + i * sw, x - w / 2 + (i + 1) * sw
            for r in range(rows):
                t0, t1 = r / rows, (r + 1) / rows; q = [(a, t1), (b, t1), (b, t0), (a, t0)]; pts = [(xx, *T_(t, xx)) for xx, t in q]; nn = [norm((0, depth, drop + .030 * math.pi * math.cos(math.pi * t))) for _, t in q]; uv = [(xx / S, -t * depth / S) for xx, t in q]
                k.poly(pts, uv, c, "painted", nn); k.poly(pts[::-1], uv, c, "painted", [mul(m, -1) for m in nn], ao=.55)
            ye, ze = T_(1, a); N = (7, 3, 1)[k.lod]; pts = [(a, ye, ze)] + [(a + sw / 2 - math.cos(math.pi * j / N) * sw / 2, ye - valance * (.55 + .45 * math.sin(math.pi * j / N)), ze + .006 + .004 * math.sin(j * 1.3 + i)) for j in range(N + 1)] + [(b, T_(1, b)[0], ze)]; uv = [(p[0] / S, p[1] / S) for p in pts]; k.poly(pts, uv, c, "painted", (0, .1, 1)); k.poly(pts[::-1], uv[::-1], c, "painted", (0, 0, -1), ao=.62)
        if not k.far:
            for sx in (-1, 1): k.tube([(x + sx * w / 2, y - .02, z), (x + sx * w / 2, y - drop - .012, z + depth - .01)], .005, IRON, 5); k.tube([(x + sx * w / 2, y - drop - .16, 0), (x + sx * w / 2, y - drop * .8 - .03, z + depth * .75)], .005, IRON, 5)
            k.tube([(x - w / 2, y - drop - .012, z + depth - .006), (x + w / 2, y - drop - .012, z + depth - .006)], .006, IRON, 5)
    def heap(k, name, w, d, y, bulge=.040):
        """Drawn produce lying in a gentle heap."""
        c = k.cell("fill:" + name, 0, 0, .75, .75 * min(1.3, d / w)); N, Q = ((6, 4), (3, 2), (1, 1))[k.lod]; X, Z = w / 2, d / 2; H_ = lambda s, t: y + (bulge * (1 - s ** 4) * (1 - t ** 4) + .005 * math.sin(s * 9 + t * 7) * (1 - s * s) if not k.far else bulge * .5); uv = lambda s, t: (c[0][0] + (c[1][0] - c[0][0]) * (s + 1) / 2, c[0][1] + (c[3][1] - c[0][1]) * (1 - t) / 2)
        for i in range(N):
            for j in range(Q): f = [(-1 + 2 * i / N, 1 - 2 * j / Q), (-1 + 2 * (i + 1) / N, 1 - 2 * j / Q), (-1 + 2 * (i + 1) / N, 1 - 2 * (j + 1) / Q), (-1 + 2 * i / N, 1 - 2 * (j + 1) / Q)]; k.poly([(s * X, H_(s, t), t * Z) for s, t in f], [uv(s, t) for s, t in f], "#FFFFFF", "art", [norm((s ** 3 * .8, 1, t ** 3 * .8)) for s, t in f])
    def crate(k, x, y, z, fill=None, w=.20, d=.14, h=.10, ry=0, color="#9C7A54"):
        """An open wooden crate made of slats, with a heap of produce."""
        with k.at(x, y, z, ry=ry):
            if k.lod: k.box(w, h, d, color, surf="planks", hide="-y+y" if fill else "-y", keep=not k.far)
            else:
                for sz in (-1, 1): [k.box(w * (1 + k.R.random() * .02), h * .40, .009, color, (k.R.random() - .5) * .006, yy, sz * (d / 2 - .005), b=0, surf="planks", grid=12) for yy in (.004, h * .55)]
                for sx in (-1, 1): [k.box(.009, h * .40, d - .02, color, sx * (w / 2 - .005), yy, 0, b=0, surf="planks", grid=12) for yy in (.004, h * .55)]; [k.box(.016, h * 1.02, .016, "#7C5C3C", sx * (w / 2 - .018), 0, sz * (d / 2 - .018), b=0, hide="-y", surf="timber") for sz in (-1, 1)]
            if fill: k.heap(fill, w - .024, d - .024, h * .84)
    def pot(k, x, z, plant="tulip", s=1, y=0, color=CLAY):
        k.lathe([(.042 * s, 0), (.046 * s, .004 * s), (.060 * s, .074 * s), (.068 * s, .078 * s), (.072 * s, .084 * s), (.071 * s, .100 * s), (.064 * s, .102 * s), (.056 * s, .092 * s)], color, 16, x, y, z, cap=False, surf="plaster"); k.disc(.058 * s, "#FFFFFF", x, y + .090 * s, z, 12, surf="soil"); k.plant(plant, x, y + .085 * s, z, .20 * s, .20 * s, n=4)
    def plant(k, name, x, y, z, w, h, n=3, color="#FFFFFF", ry=None, lean=.16, ao0=.50, crop=(0, 0, 1, 1), wind=1.0, spread=0):
        """A tuft made of standing pictures that cross each other and lean apart; near ones bend."""
        ry = k.R.random() * 3 if ry is None else ry; n = n if k.near else max(1, min(n, 2)); c = k.cell(name, *crop); half = k.near and h > .09
        for i in range(n):
            a = ry + math.pi * i / n + (k.R.random() - .5) * .3; sg = 1 if i % 2 else -1; cx, cz = math.cos(a) * w / 2, math.sin(a) * w / 2; nx, nz = -math.sin(a) * sg, math.cos(a) * sg; o = (x + nx * spread, y, z + nz * spread); hh = h * (.86 + k.R.random() * .26); lv = [(0, 0, 0), (.5, lean * .22, .4), (1, lean, 1)] if half else [(0, 0, 0), (1, lean, 1)]
            for (t0, l0, w0), (t1, l1, w1) in zip(lv, lv[1:]):
                P = lambda s, t, l: (o[0] + cx * s + nx * l * hh, o[1] + hh * t * (1 - l * .12), o[2] + cz * s + nz * l * hh); U = lambda s, t: (c[0][0] + (c[1][0] - c[0][0]) * (s + 1) / 2, c[0][1] + (c[3][1] - c[0][1]) * t); N = lambda s: (cx * s * 1.2 + nx * .15, 1.0 * w * 2, cz * s * 1.2 + nz * .15); a0, a1 = ao0 + (1 - ao0) * t0 ** .7, ao0 + (1 - ao0) * t1 ** .7
                k.poly([P(-1, t0, l0), P(1, t0, l0), P(1, t1, l1), P(-1, t1, l1)], [U(-1, t0), U(1, t0), U(1, t1), U(-1, t1)], color, "leaf", [N(-1), N(1), N(1), N(-1)], ao=[a0, a0, a1, a1], wind=[w0 * wind * .6, w0 * wind * .6, w1 * wind * .6, w1 * wind * .6])
    def spray(k, p, d, ln, name, roll=0.0, bend=.18, wd=1.0, mid=None, ao=(.6, 1), color="#FFFFFF", wind=(.4, 1), segs=None, soft=.45):
        """One drawn twig as a bent card: it grows from p along d. roll: turned about its own axis. mid: middle of the crown, so that the
        whole crown is lit as one soft shape. ao: shade at the stalk and at the tip."""
        d = norm(d); ref = (0, 1, 0) if abs(d[1]) < .92 else (1, 0, 0); X = norm(cross(ref, d)); Z = cross(X, d); c, s = math.cos(roll), math.sin(roll); X, Z = add(mul(X, c), mul(Z, s)), add(mul(X, -s), mul(Z, c)); cl = k.cell(name); w = ln * wd / 2; n = segs or (2 if k.near else 1)
        if mid and dot(Z, sub(p, mid)) + .3 * Z[1] < 0: Z = mul(Z, -1); bend = -bend
        P = lambda u, t: add(p, add(mul(X, u * w), add(mul(d, ln * t * (1 - .12 * abs(bend) * t)), mul(Z, bend * ln * t * t - .10 * ln * u * u)))); V = lambda t: cl[0][1] + (cl[3][1] - cl[0][1]) * t
        def N(q): m = norm(sub(q, mid)) if mid else (0, .6, 0); return norm(add(m, mul(Z, soft)))
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n; f = [P(-1, t0), P(1, t0), P(1, t1), P(-1, t1)]; A = [ao[0] + (ao[1] - ao[0]) * t for t in (t0, t0, t1, t1)]; W = [wind[0] + (wind[1] - wind[0]) * t for t in (t0, t0, t1, t1)]
            k.poly(f, [(cl[0][0], V(t0)), (cl[1][0], V(t0)), (cl[1][0], V(t1)), (cl[0][0], V(t1))], color, "leaf", [N(q) for q in f], ao=A, wind=W)
    def tufts(k, spots, kinds=("grass0", "grass1"), h=.12):
        """Grass and weeds against a wall or post, so that nothing stands on the ground like a box."""
        for x, z in spots:
            if k.far: continue
            for i in range(3 if k.near else 1): s = h * (.65 + k.R.random() * .6); k.plant(kinds[int(k.R.random() * len(kinds))], x + (k.R.random() - .5) * .07 * (i > 0), 0, z + (k.R.random() - .5) * .07 * (i > 0), s * 1.25, s, n=2)
    def seam(k, w, d, x=0, z=0, gap=.10, h=.085, kinds=("grass0", "grass1"), skip=()):
        """Weeds all along the foot of a building w x d. skip: (x0, x1, z0, z1) places to leave free (doors, paths)."""
        pts = []
        for s, L, o in (("+z", w, d), ("+x", d, w), ("-z", w, d), ("-x", d, w)):
            for i in range(max(1, int(L / gap))): t = -L / 2 + L * (i + k.R.random()) / max(1, int(L / gap)); a = FACE[s]; q = (x + math.cos(a) * t + math.sin(a) * (o / 2 + .012), z - math.sin(a) * t + math.cos(a) * (o / 2 + .012)); pts.append(q)
        for q in pts:
            if any(a <= q[0] <= b and c <= q[1] <= e for a, b, c, e in skip) or k.R.random() < (.25 if k.near else .8) or k.far: continue
            s = h * (.5 + k.R.random() * .8); k.plant(kinds[int(k.R.random() * len(kinds))], q[0], 0, q[1], s * 1.3, s, n=2)
    def bench(k, x, z, ry=0, w=.62, color="#8A6440"):
        """A park bench with cast-iron ends; the seat is .17 high, for the new, taller people."""
        with k.at(x, 0, z, ry=ry):
            for sx in (-1, 1):
                X = sx * (w / 2 - .055); T_ = lambda pts, r: k.tube([(X, *p) for p in pts], r, IRON, 6, keep=not k.far)
                T_([(0, .105), (.05, .094), (.12, .100), (.158, .110)], [.0105, .0085, .0085, .0095]); T_([(0, -.105), (.06, -.078), (.13, -.070), (.20, -.082), (.30, -.112), (.375, -.140)], [.0105, .0085, .0085, .0085, .0085, .007]); T_([(.150, .112), (.150, .02), (.146, -.074)], .0085)
                if k.near: T_([(.158, .110), (.215, .118), (.246, .100), (.250, .05), (.246, -.02), (.240, -.094)], .0075); k.ball(.0125, IRON, X, .246, .112, seg=8); T_([(.06, .092), (.090, .04), (.094, -.02), (.07, -.074)], .006)
            for i, zz in enumerate((-.045, -.002, .041, .084) if not k.far else (.02,)): k.box(w, .019, .038 if not k.far else .17, color, 0, .158, zz, surf="timber", b=.005, keep=True, wob=0)
            for i, (yy, zz) in enumerate(((.235, -.084), (.290, -.100), (.343, -.117)) if not k.far else ((.29, -.10),)): k.box(w, .044 if not k.far else .15, .017, color, 0, yy - (.022 if not k.far else .07), zz, surf="timber", b=.005, rx=-.30, keep=True, wob=0)
            k.block(-w / 2, w / 2, -.12, .10); k.anchor("seat", -w * .24, .177, .02); k.anchor("seat", w * .24, .177, .02)
def lum(c):
    if not c.startswith("#"): return .5
    r, g, b = (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)); return (r * .3 + g * .59 + b * .11) ** 2.2
def k_off(c): return (sum(map(ord, c)) % 13) * .37
