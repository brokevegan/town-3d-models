"""The modelling kit of the town (runs inside Blender, headless).

Every model is a list of flat-shaded or softly shaded polygons that point into the shared atlases (textures.py, art.py).
Colours that the player can change are "slots" ("wall", "roof", "door"), everything else is a fixed colour.
Units: one town cell = 1. Frame: x right, y up, z towards the viewer (the front of every building is +z), as in the app.
The same script makes both detail levels: k.far is True for the far one (plain boxes, painted windows, no small parts).
"""
import math, random
from contextlib import contextmanager
import layout
from textures_layout import STRIPS

A, D, G, F = 0, 1, 2, 3          # materials: architecture strips, drawn details, glossy + glowing (same picture as D), foliage
PAVE, PATH, GRASS, COBBLE = 4, 5, 6, 7   # ground pictures that repeat (one picture = one cell)
DENS = {"tile": 753, "plaster": 400, "ashlar": 560, "rubble": 520, "brick": 850, "plank": 460, "beam": 800, "paint": 400, "plain": 400}
def strip_h(s): return STRIPS[s][1] / DENS[s]     # how much wall one strip covers, in units

def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def mul(a, s): return (a[0] * s, a[1] * s, a[2] * s)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def norm(a): l = math.sqrt(dot(a, a)) or 1; return (a[0] / l, a[1] / l, a[2] / l)
def lerp(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))
def rnd(i): x = math.sin(i * 127.1 + 311.7) * 43758.5453; return x - math.floor(x)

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

IRON, ZINC, GOLD, STONE, WOOD, DARKWOOD, WHITE, BRICK = "#3A3E4A", "#AEB7BF", "#E8B53F", "#DCD2BE", "#B07C4C", "#6B4429", "#FBF6EA", "#E08C6A"

class Kit:
    def __init__(k, far=False, seed=1):
        k.far = far; k.R = random.Random(seed); k.m = M(); k.polys = []; k.node = "body"; k.lv = (1, 9); k.nodes = {"body": dict(lv=(1, 9), pivot=(0, 0, 0))}
        k.anchors = {}; k.solid = True; k.sags = []; k.wob = .008; k.ao = None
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
    def anchor(k, kind, x, y, z, ry=0, **more):
        p = k.m.p((x, y, z)); f = k.m.d((math.sin(ry), 0, math.cos(ry)))
        k.anchors.setdefault(kind, []).append(dict(p=[round(v, 3) for v in p], ry=round(math.atan2(f[0], f[2]), 3), lv=k.lv[0], **more))
    # ----- the one place where polygons are made -----
    def poly(k, pts, uv, color, mat=A, n=None, ao=None, two=False):
        """pts anticlockwise seen from the front. uv in atlas pixels (x, y from the top). n: one normal, or one per point."""
        P = [k.m.p(p) for p in pts]
        if n is None:
            f = (0, 0, 0)
            for i in range(1, len(P) - 1): f = add(f, cross(sub(P[i], P[0]), sub(P[i + 1], P[0])))
            if dot(f, f) < 1e-16: return
            N = [norm(f)] * len(P)
        elif isinstance(n[0], (int, float)): N = [norm(k.m.d(n))] * len(P)
        else: N = [norm(k.m.d(q)) for q in n]
        a = ao if ao is not None else k.ao
        k.polys.append((k.node, mat, P, N, uv, color, a, k.solid and mat != F))
        if two: k.polys.append((k.node, mat, P[::-1], [mul(q, -1) for q in N[::-1]] if mat != F else N[::-1], uv[::-1], color, a if not isinstance(a, (list, tuple)) else a[::-1], False))
    # ----- picture coordinates -----
    def sv(k, strip, t):
        """Row of a strip for height t (units); taller things run back and forth, so there is no seam."""
        y0, h = STRIPS[strip]; f = t / strip_h(strip); i = math.floor(f + 1e-6); f -= i
        if i % 2: f = 1 - f
        f = min(1, max(0, f)); return y0 + 2 + (h - 4) * (1 - f)
    def su(k, strip, x): return x * DENS[strip]
    def cuts(k, strip, a, b):
        h = strip_h(strip); return [i * h for i in range(math.ceil(a / h + .02), math.floor(b / h - .02) + 1)]
    @staticmethod
    def cell(name, u0=0, v0=0, u1=1, v1=1):
        """Corners of a drawn picture (bottom left, bottom right, top right, top left)."""
        x, y, w, h = (layout.B if name in layout.B else layout.L)[name]; e = 1.2 if name in layout.B else 3
        X0, X1, Y0, Y1 = x + e + (w - 2 * e) * u0, x + e + (w - 2 * e) * u1, y + h - e - (h - 2 * e) * v0, y + h - e - (h - 2 * e) * v1
        return [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)]
    def anim(k, name, kind, axis="y", speed=1.0, amp=.1, phase=0): k.nodes.get(name, {})["anim"] = dict(k=kind, a=axis, s=speed, m=amp, p=phase)
    # ----- simple shapes -----
    def quad(k, pts, name, color="#FFFFFF", mat=D, **o): k.poly(pts, k.cell(name) if isinstance(name, str) else name, color, mat, **o)
    def pic(k, x, y, w, h, name, z=0, color="#FFFFFF", mat=D, crop=(0, 0, 1, 1), **o):
        """A drawn picture standing on a wall, centred on x, bottom at y."""
        k.poly([(x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, y + h, z), (x - w / 2, y + h, z)], k.cell(name, *crop), color, mat, **o)
    def box(k, w, h, d, color, x=0, y=0, z=0, b=.009, strip="paint", mat=A, hide="", ry=0, rx=0, rz=0, vert=False, off=None, dens=None):
        """Bottom at y, centred on x and z. b: how far the edges are worn off. hide: sides nobody sees, as in "-y-z". vert: grain runs up."""
        if k.far and max(w, h, d) < .055: return
        if ry or rx or rz:
            with k.at(x, y, z, ry, rx, rz): return k.box(w, h, d, color, 0, 0, 0, b, strip, mat, hide, vert=vert, off=off, dens=dens)
        X, Y, Z = w / 2, h / 2, d / 2; y += Y; b = 0 if k.far or b < .003 or max(w, h, d) < .085 else min(b, X * .7, Y * .7, Z * .7)
        off = k.R.random() * 2 if off is None else off
        F6 = {"+x": ((1, 0, 0), (0, 0, -1), (0, 1, 0), X, Z, Y), "-x": ((-1, 0, 0), (0, 0, 1), (0, 1, 0), X, Z, Y), "+y": ((0, 1, 0), (1, 0, 0), (0, 0, -1), Y, X, Z),
              "-y": ((0, -1, 0), (1, 0, 0), (0, 0, 1), Y, X, Z), "+z": ((0, 0, 1), (1, 0, 0), (0, 1, 0), Z, X, Y), "-z": ((0, 0, -1), (-1, 0, 0), (0, 1, 0), Z, X, Y)}
        hidden = {hide[i:i + 2] for i in range(0, len(hide), 2)}; corner = {}
        for key, (n, U, V, dn, du, dv) in F6.items():
            pts = []; uvs = []; bu, bv = min(b, du * .7), min(b, dv * .7)
            along = vert if key[1] != "y" else du < dv * .8   # which way the grain of this side runs
            if key[1] != "y" and not vert and strip in ("beam", "plank", "paint", "plain"): along = dv > du * 1.5 and strip != "plank"
            for su_, sv_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                u, v = su_ * (du - bu), sv_ * (dv - bv); p = tuple(n[i] * dn + U[i] * u + V[i] * v + (x, y, z)[i] for i in range(3)); pts.append(p)
                uvs.append(k._boxuv(strip, mat, v if along else u, u if along else v, du if along else dv, off, dens))
                corner[(key, tuple(int(round(n[i] + U[i] * su_ + V[i] * sv_)) for i in range(3)))] = (p, n, uvs[-1])
            if key not in hidden: k.poly(pts, uvs, color, mat, n)
        if b <= 0: return
        keys = list(F6)
        def bevel(a, c, s1, s2):  # the strip between two sides, from corner s1 to s2
            q = [corner[(a, s1)], corner[(a, s2)], corner[(c, s2)], corner[(c, s1)]]
            nn = add(F6[a][0], F6[c][0]); f = cross(sub(q[1][0], q[0][0]), sub(q[3][0], q[0][0]))
            if dot(f, nn) < 0: q = q[::-1]
            k.poly([t[0] for t in q], [t[2] for t in q], color, mat, [t[1] for t in q])
        for i, a in enumerate(keys):
            for c in keys[i + 1:]:
                if a[1] == c[1] or (a in hidden or c in hidden): continue
                na, nc = F6[a][0], F6[c][0]; fx = [na[j] + nc[j] for j in range(3)]; fr = fx.index(0); s1, s2 = list(fx), list(fx); s1[fr], s2[fr] = -1, 1
                bevel(a, c, tuple(s1), tuple(s2))
        if max(w, h, d) < .12: return
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    ks = ["+x" if sx > 0 else "-x", "+y" if sy > 0 else "-y", "+z" if sz > 0 else "-z"]
                    if any(q in hidden for q in ks): continue
                    q = [corner[(c, (sx, sy, sz))] for c in ks]
                    if dot(cross(sub(q[1][0], q[0][0]), sub(q[2][0], q[0][0])), (sx, sy, sz)) < 0: q = q[::-1]
                    k.poly([t[0] for t in q], [t[2] for t in q], color, mat, [t[1] for t in q])
    def patch(k, pts, mat=PAVE, y=.018, color="#FFFFFF", cell=.25, skirt=True, wobble=.012, scale=1.0):
        """A flat piece of paving, path or lawn: pts is an outline seen from above, anticlockwise from the front left, convex."""
        q = []   # soften the outline: a point every quarter cell, pushed about a little
        for a, b in zip(pts, pts[1:] + pts[:1]):
            n = 1 if k.far else max(1, round(math.dist(a, b) / cell))
            for i in range(n): t = i / n; w = wobble * (k.R.random() - .5) * 2 if i and not k.far else 0; dx, dz = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dz) or 1; q.append((a[0] + dx * t - dz / l * w, a[1] + dz * t + dx / l * w))
        cx, cz = sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q); uv = lambda x, z: (x * 512 * scale, z * 512 * scale); rings = [1] if k.far else [1, .72, .38]
        n = len(q); R_ = [[(cx + (p[0] - cx) * f, cz + (p[1] - cz) * f) for p in q] for f in rings]
        for a, b in zip(R_, R_[1:]):
            for i in range(n): j = (i + 1) % n; f = [a[i], a[j], b[j], b[i]]; k.poly([(p[0], y, p[1]) for p in f], [uv(*p) for p in f], color, mat, (0, 1, 0))
        for i in range(n): j = (i + 1) % n; f = [R_[-1][i], R_[-1][j], (cx, cz)]; k.poly([(p[0], y, p[1]) for p in f], [uv(*p) for p in f], color, mat, (0, 1, 0))
        if skirt and not k.far:
            for i in range(n): a, b = q[i], q[(i + 1) % n]; k.poly([(a[0], -.01, a[1]), (b[0], -.01, b[1]), (b[0], y, b[1]), (a[0], y, a[1])], [uv(a[0], a[1] + .04), uv(b[0], b[1] + .04), uv(*b), uv(*a)], color, mat)
    def rectpts(k, x0, x1, z0, z1): return [(x0, z1), (x1, z1), (x1, z0), (x0, z0)]
    def timber(k, p, q, color=DARKWOOD, w=.046, t=.013, z=0):
        """One beam of a timber frame, from p to q on the wall."""
        L = math.dist(p, q); k.plaque((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, L, w, t, color, strip="beam", z=z, rz=math.atan2(q[1] - p[1], q[0] - p[0]), b=t * .72)
    def crown(k, blobs, color, pics=("clump0", "clump1", "clump2"), n=26, size=1.0, mid=None, inner=.80, lo=.50, seed=0):
        """Leaves: a dark leafy ball inside, covered with clusters of drawn leaves that are lit as one round shape."""
        ys = [b[1] - b[3] for b in blobs] + [b[1] + b[3] for b in blobs]; y0, y1 = min(ys), max(ys); mid = mid or (sum(b[0] * b[3] for b in blobs) / sum(b[3] for b in blobs), (y0 + y1) / 2 - .05, sum(b[2] * b[3] for b in blobs) / sum(b[3] for b in blobs))
        shade = lambda p: lo + (1 - lo) * min(1, max(0, (p[1] - y0) / (y1 - y0))) ** .8
        for bi, (x, y, z, r) in enumerate(blobs):
            seg = 6 if k.far else 9; rings = 3 if k.far else 5; c = k.cell("hedge", .02, .02, .98, .88); ri = r * inner * (1.10 if k.far else 1)
            def pt(i, j): t = math.pi * i / rings; a = 6.2832 * j / seg; q = (math.sin(t) * math.sin(a), -math.cos(t), math.sin(t) * math.cos(a)); u = abs((j / seg * 2) % 2 - 1); v = i / rings; p = (x + q[0] * ri, y + q[1] * ri * .92, z + q[2] * ri); return p, q, (c[0][0] + (c[1][0] - c[0][0]) * u, c[0][1] + (c[3][1] - c[0][1]) * v), shade(p) * (.80 if k.far else .58)
            for i in range(rings):
                for j in range(seg):
                    q = [pt(i, j), pt(i, j + 1), pt(i + 1, j + 1), pt(i + 1, j)]
                    if i == 0: q.pop(0)
                    if i == rings - 1: q.pop(2)
                    k.poly([t[0] for t in q], [t[2] for t in q], color, F, [t[1] for t in q], ao=[t[3] for t in q])
            m = max(5, round(n * (r / blobs[0][3]) ** 1.3 * (.30 if k.far else 1)))
            for i in range(m):
                yy = 1 - 2 * (i + .5) / m; rr = math.sqrt(1 - yy * yy); a = i * 2.39996 + bi + seed; d = (math.cos(a) * rr, yy, math.sin(a) * rr); p = (x + d[0] * r * .84, y + d[1] * r * .80, z + d[2] * r * .84)
                if any(j != bi and math.dist(p, b[:3]) < b[3] * .62 for j, b in enumerate(blobs)): continue
                o = norm(add(d, tuple((k.R.random() - .5) * 1.1 for _ in range(3)))); U = norm(cross((0, 1, 0) if abs(o[1]) < .9 else (1, 0, 0), o)); V = cross(o, U); t = k.R.random() * 6.283; U, V = add(mul(U, math.cos(t)), mul(V, math.sin(t))), add(mul(U, -math.sin(t)), mul(V, math.cos(t)))
                h = r * .60 * size * (1.35 if k.far else 1) * (.85 + k.R.random() * .3); pic = pics[int(k.R.random() * len(pics))]; tone = .90 + k.R.random() * .14; pts = [add(p, add(mul(U, sx * h), mul(V, sy * h))) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                k.poly(pts, k.cell(pic), color, F, [norm(add(mul(norm(sub(q, mid)), 1.2), mul(d, .8))) for q in pts], ao=[min(1, shade(q) * tone) for q in pts])
    def _boxuv(k, strip, mat, along, across, half, off, dens=None):
        if mat in (D, G):
            x, y, w, h = layout.B[strip if strip in layout.B else "white"]; return (x + w / 2 + along / max(half, .001) * w * .2, y + h / 2 - across / max(half, .001) * h * .38) if strip in layout.B else (x + w / 2, y + h / 2)
        y0, h = STRIPS[strip]; dn = dens or DENS[strip]; px = 2 * half * dn
        if strip in ("beam", "paint", "plain") or px > h - 4: v = y0 + h / 2 - across / max(half, .0001) * (h / 2 - 2)
        else:
            if strip in ("plank", "ashlar", "brick"): r = {"plank": 32, "ashlar": 64, "brick": 32}[strip]; n = max(1, round(px / r)); lane = int(off * 97) % max(1, round(h / r) - n + 1); v = y0 + r * (lane + n / 2) - across / half * (r * n / 2 - 1.2)   # whole boards or courses
            else: v = y0 + 2 + px / 2 + (h - 4 - px) * (off * 7 % 1) - across * dn
        return ((along + off) * dn, v)
    def beam(k, p, q, w, h, color, up=(0, 0, 1), strip="beam", b=.006, hide="", mat=A):
        """A beam from p to q (both in the current frame); w across, h along `up`."""
        dv = sub(q, p); L = math.sqrt(dot(dv, dv)); X = norm(dv); Z = norm(sub(up, mul(X, dot(up, X)))); Y = cross(Z, X); old = k.m
        k.m = old * M(p, X, Y, Z); k.box(L, w, h, color, L / 2, -w / 2, 0, b, strip, mat, hide); k.m = old
    def plaque(k, x, y, w, h, t, color, b=.006, strip="paint", mat=A, z=0, rz=0, vert=False, off=None, slim=False):
        """Something flat on a wall (trim, a board, a beam of the timber frame): front, worn edges and sides, no back. (x, y) is its middle."""
        if k.far:
            if max(w, h) < .10: return
            with k.at(x, y, z + t, rz=rz): k.poly([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [k._boxuv(strip, mat, (v if vert else u) , (u if vert else v), (w / 2 if vert else h / 2), .3) for u, v in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))], color, mat)
            return
        off = k.R.random() * 2 if off is None else off; vert = vert or (strip == "beam" and h > w)
        if slim:   # window bars and such: the front and the two long sides
            with k.at(x, y, z, rz=rz):
                X, Y = w / 2, h / 2; uv = lambda p: k._boxuv(strip, mat, p[1] if vert else p[0], p[0] if vert else p[1], X if vert else Y, off); q = [(-X, -Y, t), (X, -Y, t), (X, Y, t), (-X, Y, t)]
                k.poly(q, [uv(p) for p in q], color, mat, (0, 0, 1))
                for i in ((1, 3) if h > w else (0, 2)): a, c = q[i], q[(i + 1) % 4]; g = [(a[0], a[1], 0), (c[0], c[1], 0), c, a]; k.poly(g, [uv(p) for p in g], color, mat)
            return
        with k.at(x, y, z, rz=rz):
            b = min(b, t * .8, w * .3, h * .3); X, Y = w / 2, h / 2; f = []; e = []
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                pf = (sx * (X - b), sy * (Y - b), t); pe = (sx * X, sy * Y, t - b); uv = lambda p: k._boxuv(strip, mat, p[1] if vert else p[0], p[0] if vert else p[1], X if vert else Y, off)
                f.append((pf, (0, 0, 1), uv(pf))); e.append((pe, (sx * .7, sy * .7, .5), uv(pe)))
            k.poly([a[0] for a in f], [a[2] for a in f], color, mat, (0, 0, 1))
            for i in range(4):
                j = (i + 1) % 4; nn = ((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))[i]
                k.poly([e[i][0], e[j][0], f[j][0], f[i][0]], [e[i][2], e[j][2], f[j][2], f[i][2]], color, mat, [add(nn, (0, 0, .5)), add(nn, (0, 0, .5)), (0, 0, 1), (0, 0, 1)])
                if t - b > .0045: k.poly([(e[i][0][0], e[i][0][1], 0), (e[j][0][0], e[j][0][1], 0), e[j][0], e[i][0]], [e[i][2], e[j][2], e[j][2], e[i][2]], color, mat, nn)
    def lathe(k, prof, color, seg=12, x=0, y=0, z=0, strip="paint", mat=A, cap=True, sx=1, sz=1, arc=2 * math.pi, start=0, smooth=True, pic=None):
        """Turned shapes: prof = [(radius, height), ...] from the bottom up."""
        if k.far:
            seg = max(5, round(seg * .55))
            if max(p[0] for p in prof) < .02 and prof[-1][1] - prof[0][1] < .15: return
        n = len(prof); L = [0]
        for a, b in zip(prof, prof[1:]): L.append(L[-1] + math.hypot(a[0] - b[0], a[1] - b[1]))
        nr = []
        for i in range(n - 1): a, b = prof[i], prof[i + 1]; nr.append(norm((b[1] - a[1], a[0] - b[0], 0)))
        off = k.R.random(); maxr = max(p[0] for p in prof); turns = max(1, round(maxr * arc * DENS.get(strip, 400) / 1024 * 8)) / 8 if strip in STRIPS else 1
        for i in range(n - 1):
            (r0, y0), (r1, y1) = prof[i], prof[i + 1]; na = nr[i]; n0 = norm(add(na, nr[i - 1])) if smooth and i > 0 and dot(na, nr[i - 1]) > .55 else na; n1 = norm(add(na, nr[i + 1])) if smooth and i < n - 2 and dot(na, nr[i + 1]) > .55 else na
            for j in range(seg):
                a0, a1 = start + arc * j / seg, start + arc * (j + 1) / seg; q = []
                for r, yy, a, nn, l in ((r0, y0, a0, n0, L[i]), (r0, y0, a1, n0, L[i]), (r1, y1, a1, n1, L[i + 1]), (r1, y1, a0, n1, L[i + 1])):
                    s, c = math.sin(a), math.cos(a); t = (a - start) / arc
                    if pic: cx, cy, cw, ch = (layout.B if pic in layout.B else layout.L)[pic]; uv = (cx + 1 + (cw - 2) * t, cy + ch - 1 - (ch - 2) * l / L[-1])
                    elif mat in (D, G): cx, cy, cw, ch = layout.B[strip if strip in layout.B else "white"]; uv = (cx + cw / 2 + math.cos(a) * cw * .3, cy + ch / 2 - math.sin(a) * ch * .3)
                    elif strip in ("beam", "paint", "plain"): y_, h_ = STRIPS[strip]; uv = ((l + off) * DENS[strip], y_ + 3 + (h_ - 6) * abs((t * 4) % 2 - 1))
                    else: uv = ((t * turns + off) * 1024, k.sv(strip, l))
                    q.append(((x + s * r * sx, y + yy, z + c * r * sz), (s * nn[0] / sx, nn[1], c * nn[0] / sz), uv))
                if r0 < 1e-5: q.pop(0)
                elif r1 < 1e-5: q.pop(2)
                k.poly([t[0] for t in q], [t[2] for t in q], color, mat, [t[1] for t in q])
        if cap and arc > 6.2:
            for r, yy, up in ((prof[-1][0], prof[-1][1], 1), (prof[0][0], prof[0][1], -1)):
                if r > .004 and not (up < 0 and y + yy < .03): k.disc(r, color, x, y + yy, z, seg, up, strip, mat, sx, sz)
    def disc(k, r, color, x=0, y=0, z=0, seg=12, up=1, strip="paint", mat=A, sx=1, sz=1, pic=None):
        pts = []; uvs = []
        for j in range(seg):
            a = 2 * math.pi * j / seg; s, c = math.sin(a), math.cos(a); pts.append((x + s * r * sx, y, z + c * r * sz))
            if pic: cx, cy, cw, ch = (layout.B if pic in layout.B else layout.L)[pic]; uvs.append((cx + cw / 2 + s * cw * .485, cy + ch / 2 + c * ch * .485))
            elif mat in (D, G): cx, cy, cw, ch = layout.B[strip if strip in layout.B else "white"]; uvs.append((cx + cw / 2 + s * cw * .4, cy + ch / 2 + c * ch * .4))
            else: y0, h = STRIPS[strip]; dn = min(DENS[strip], (h - 4) / (2 * r)); uvs.append(((x + s * r) * dn, y0 + h / 2 + c * r * dn))
        if up < 0: pts, uvs = pts[::-1], uvs[::-1]
        k.poly(pts, uvs, color, mat, (0, up, 0))
    def cyl(k, r0, r1, h, color, x=0, y=0, z=0, seg=10, **o): k.lathe([(r0, 0), (r1, h)], color, seg, x, y, z, **o)
    def ball(k, r, color, x=0, y=0, z=0, sx=1, sy=1, sz=1, seg=10, strip="paint", mat=A, half=False, rough=0, seed=0):
        """A ball or egg; rough: hand-made bumps (rocks, bushes, bread)."""
        if k.far:
            if r * max(sx, sy, sz) < .035: return
            seg = max(5, round(seg * .6))
        rings = max(3, round(seg * .55)); lo = rings // 2 if half else 0
        def pt(i, j):
            t = math.pi * i / rings; a = 2 * math.pi * (j % seg) / seg; q = (math.sin(t) * math.sin(a), -math.cos(t), math.sin(t) * math.cos(a)); s = 1
            if rough: s = 1 + rough * (math.sin(q[0] * 4.1 + seed * 1.7) * math.sin(q[1] * 3.7 + seed) + .6 * math.sin(q[2] * 5.3 + seed * 2.3 + q[0] * 2))
            u = (a / 6.2832) if j < seg else 1
            if mat in (D, G): cx, cy, cw, ch = layout.B[strip if strip in layout.B else "white"]; uv = (cx + 1.5 + (cw - 3) * abs(u * 2 - 1), cy + 1.5 + (ch - 3) * (1 - i / rings))
            else: y0, h = STRIPS[strip]; tn = max(1, round(6.28 * r * DENS[strip] / 1024 * 4)) / 4; uv = (u * 1024 * tn + seed * 97, k.sv(strip, math.pi * r * sy * i / rings) if strip in ("rubble", "plaster", "ashlar") else y0 + 2 + (h - 4) * abs((i / rings * 2) % 2 - 1))
            return (x + q[0] * r * sx * s, y + q[1] * r * sy * s, z + q[2] * r * sz * s), norm((q[0] / sx, q[1] / sy, q[2] / sz)), uv
        for i in range(lo, rings):
            for j in range(seg):
                q = [pt(i, j), pt(i, j + 1), pt(i + 1, j + 1), pt(i + 1, j)]
                if i == 0: q.pop(0)
                if i == rings - 1: q.pop(2)
                k.poly([t[0] for t in q], [t[2] for t in q], color, mat, [t[1] for t in q])
    def tube(k, pts, r, color, seg=6, strip="paint", mat=A, closed=False, taper=None):
        """A pipe, branch, rail or dough rope along points. r: number, or a list with one radius per point."""
        if k.far: seg = 3 if (r if isinstance(r, (int, float)) else max(r)) < .03 else max(4, seg - 2); pts = pts[::2] + ([pts[-1]] if len(pts) % 2 == 0 else []) if len(pts) > 5 and not closed else pts
        n = len(pts); rr = [r] * n if isinstance(r, (int, float)) else [r[min(len(r) - 1, round(i * (len(r) - 1) / max(1, n - 1)))] for i in range(n)]
        t0 = norm(sub(pts[1], pts[0])); ref = (0, 1, 0) if abs(t0[1]) < .9 else (1, 0, 0); N = norm(cross(cross(t0, ref), t0)); rings = []; L = 0; off = k.R.random()
        for i in range(n):
            t = norm(sub(pts[min(n - 1, i + 1)], pts[max(0, i - 1)])); N = norm(sub(N, mul(t, dot(N, t)))); B_ = cross(t, N)
            if i: d = sub(pts[i], pts[i - 1]); L += math.sqrt(dot(d, d))
            ring = []
            for j in range(seg + 1):
                a = 2 * math.pi * j / seg; q = add(mul(N, math.cos(a)), mul(B_, math.sin(a)))
                if mat in (D, G): cx, cy, cw, ch = layout.B[strip if strip in layout.B else "white"]; uv = (cx + cw / 2 + math.cos(a) * cw * .35, cy + ch / 2 - math.sin(a) * ch * .35)
                else: y0, h = STRIPS[strip]; uv = ((L + off) * DENS[strip], y0 + 3 + (h - 6) * abs(j / seg * 2 - 1))
                ring.append((add(pts[i], mul(q, rr[i])), q, uv))
            rings.append(ring)
        for a, b in zip(rings, rings[1:]):
            for j in range(seg): q = [a[j], a[j + 1], b[j + 1], b[j]]; k.poly([t[0] for t in q], [t[2] for t in q], color, mat, [t[1] for t in q])
        if not closed and not k.far:
            for ring, s in ((rings[0], -1), (rings[-1], 1)): q = ring[:-1] if s > 0 else ring[:-1][::-1]; k.poly([t[0] for t in q], [t[2] for t in q], color, mat)
    # ----- walls -----
    def wall(k, x0, x1, y0, y1, color, holes=(), strip="plaster", gable=None, detail=.32, depth=.05, ground=True, reveal=None):
        """A wall in the current frame (use k.on). holes: windows and doors from k.win() / k.door(). gable: (middle x, top y, half width)
        makes the top a pointed gable that starts at y1. The wall is cut into a net so that soft shadows can sit in it."""
        holes = [h for h in holes if h]
        top = gable[1] if gable else y1
        if k.far:
            xs, ys = {x0, x1}, {y0, top}; ys |= set(k.cuts(strip, y0, top))
            if gable: xs.add(gable[0]); ys.add(y1)
        else:
            xs, ys = {x0, x1}, {y0, top, y1}
            for h in holes: xs |= {h["x"] - h["w"] / 2, h["x"] + h["w"] / 2}; ys |= {h["y"], h["y"] + h["h"]}
            if gable: xs.add(gable[0])
            ys |= set(k.cuts(strip, y0, top))
            def fill(S, lo, hi, edge):
                S |= {q for q in edge if lo + .03 < q < hi - .03 and all(abs(q - s) > .035 for s in S)}
                L = sorted(S)
                for a, b in zip(L, L[1:]): n = math.ceil((b - a) / detail - .15); S |= {a + (b - a) * i / n for i in range(1, n)}
            fill(xs, x0, x1, [x0 + .07, x1 - .07]); fill(ys, y0, top, [y0 + .07, y0 + .18, y1 - .08] if ground else [y1 - .08])
        xs, ys = sorted(xs), sorted(ys)
        def inside(a, b, c, d): return any(h["x"] - h["w"] / 2 - 1e-6 <= a and b <= h["x"] + h["w"] / 2 + 1e-6 and h["y"] - 1e-6 <= c and d <= h["y"] + h["h"] + 1e-6 for h in holes) and not k.far
        def roofline(x): return y1 + (gable[1] - y1) * max(0, 1 - abs(x - gable[0]) / gable[2])
        for a, b in zip(xs, xs[1:]):
            for c, d in zip(ys, ys[1:]):
                if d - c < 1e-6 or b - a < 1e-6 or inside(a, b, c, d): continue
                pts = [(a, c), (b, c), (b, d), (a, d)]
                if gable and d > y1 + 1e-6:
                    la, lb = roofline(a), roofline(b)
                    out = []
                    for i in range(4):
                        p, q = pts[i], pts[(i + 1) % 4]; fp = (la + (lb - la) * (p[0] - a) / (b - a)) - p[1]; fq = (la + (lb - la) * (q[0] - a) / (b - a)) - q[1]
                        if fp >= -1e-9: out.append(p)
                        if (fp > 1e-9 and fq < -1e-9) or (fp < -1e-9 and fq > 1e-9): t = fp / (fp - fq); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
                    pts = out
                    if len(pts) < 3: continue
                mid = (c + min(d, max(p[1] for p in pts))) / 2 if pts else c
                def v(y):  # both edges of a row must use the same run of the strip
                    y0_, h_ = STRIPS[strip]; H = strip_h(strip); i = math.floor(mid / H); f = min(1, max(0, y / H - i)); f = 1 - f if i % 2 else f; return y0_ + 2 + (h_ - 4) * (1 - f)
                k.poly([(p[0], p[1], 0) for p in pts], [(k.su(strip, p[0] + k_off(color)), v(p[1])) for p in pts], color, A, (0, 0, 1))
        for h in holes:
            X0, X1, Y0, Y1 = h["x"] - h["w"] / 2, h["x"] + h["w"] / 2, h["y"], h["y"] + h["h"]; dp = h.get("depth", depth)
            if not k.far:
                rc = reveal or color; uv = lambda x, y: (k.su("plaster", x + y), STRIPS["plaster"][0] + 60 + x * 300)
                ar = h.get("arch", 0)
                sides = [((X0, Y0), (X0, Y1 - ar), (1, 0, 0)), ((X1, Y1 - ar), (X1, Y0), (-1, 0, 0))]
                if not h.get("open_bottom"): sides.append(((X1, Y0), (X0, Y0), (0, 1, 0)))
                if ar:  # a round or shallow arch: fill the two corners of the hole, then line the curve
                    N = 8; cx = h["x"]; hw = h["w"] / 2; C = [(cx - hw * math.cos(math.pi * i / N), Y1 - ar + ar * math.sin(math.pi * i / N)) for i in range(N + 1)]
                    for i in range(N):
                        corner = (X0, Y1) if i < N // 2 else (X1, Y1); tri = [corner, C[i], C[i + 1]] if True else None
                        if i == N // 2 - 1: tri = [(X0, Y1), C[i], C[i + 1]]
                        k.poly([(p[0], p[1], 0) for p in tri], [(k.su(strip, p[0] + k_off(color)), k.sv(strip, p[1])) for p in tri], color, A, (0, 0, 1))
                        a, b = C[i], C[i + 1]; sides.append((a, b, norm((cx - (a[0] + b[0]) / 2, -(a[1] + b[1]) / 2 + Y1 - ar, 0))))
                else: sides.append(((X0, Y1), (X1, Y1), (0, -1, 0)))
                for a, b, n in sides: k.poly([(a[0], a[1], 0), (a[0], a[1], -dp), (b[0], b[1], -dp), (b[0], b[1], 0)], [uv(0, a[1]), uv(dp, a[1]), uv(dp, b[1]), uv(0, b[1])], rc, A, n)
            h["make"](k)
    # ----- openings -----
    def pane(k, h, name, dp, mat=G, color="#FFFFFF"):
        X0, X1, Y0, Y1 = h["x"] - h["w"] / 2, h["x"] + h["w"] / 2, h["y"], h["y"] + h["h"]; c = k.cell(name); ar = h.get("arch", 0)
        def uv(x, y): s, t = (x - X0) / (X1 - X0), (y - Y0) / (Y1 - Y0); return (c[0][0] + (c[1][0] - c[0][0]) * s, c[0][1] + (c[3][1] - c[0][1]) * t)
        pts = [(X0, Y0), (X1, Y0), (X1, Y1 - ar)]
        if ar: N = 4 if k.far else 8; pts += [(h["x"] + h["w"] / 2 * math.cos(math.pi * i / N), Y1 - ar + ar * math.sin(math.pi * i / N)) for i in range(1, N)]
        pts.append((X0, Y1 - ar)); k.poly([(p[0], p[1], dp) for p in pts], [uv(*p) for p in pts], color, mat, (0, 0, 1))
    def win(k, x, y, w, h, look=None, arch=0, frame="#FBF8EE", trim=None, sill=STONE, shutters=None, box=None, bars=(1, 1), depth=.05, leaf="louvre", tw=.032, hood=False, t=.02):
        """A window: x middle, y bottom edge. look: which view (0-7) or a picture name. trim: a painted or wooden surround.
        shutters: colour. box: "red" or "mix" flowers. bars: panes across and up. Returns a hole for k.wall()."""
        look = f"win:{int(rnd(x * 7.3 + y * 13.1 + w * 3 + k.m.o[0] * 5 + k.m.X[2] * 9) * 8)}" if look is None else (f"win:{look}" if isinstance(look, int) else look); H = dict(x=x, y=y, w=w, h=h, depth=depth, arch=arch)
        def make(k):
            if k.far:
                k.plaque(x, y + h / 2, w + .05, h + .05, .006, frame); k.pane(H, look, .012)
                for q in range(1, bars[0]): k.plaque(x - w / 2 + w * q / bars[0], y + h / 2, .016, h, .016, frame) if h > .1 else None
                if shutters: [k.pic(x + s * (w / 2 + w * .27), y, w * .46, h, leaf, .014, shutters) for s in (-1, 1)]
                if box: k.pic(x, y - .06, w + .06, .12, "row:" + box, .05, mat=F, n=(0, .5, .8))
                return
            k.pane(H, look, -depth + .001); d = -depth
            Y1 = y + h - arch; X = w / 2
            for sx in (-1, 1): k.plaque(x + sx * (X - t / 2), (y + Y1) / 2, t, Y1 - y, .022, frame, z=d, slim=True)
            k.plaque(x, y + t / 2, w, t, .024, frame, z=d, slim=True)
            if arch: k.arc(x, Y1, X - t / 2, arch - t / 2, t, .022, frame, z=d)
            else: k.plaque(x, y + h - t / 2, w, t, .022, frame, z=d, slim=True)
            for q in range(1, bars[0]): bx = x - X + w * q / bars[0]; tp = Y1 + (arch * math.sqrt(max(0, 1 - ((bx - x) / X) ** 2)) if arch else 0); k.plaque(bx, (y + tp) / 2, t * .72, tp - y, .019, frame, z=d, slim=True)
            for q in range(1, bars[1]): k.plaque(x, y + (Y1 - y) * (q / bars[1] if bars[1] > 2 else .64), w - t, t * .62, .017, frame, z=d, slim=True)
            if trim:
                for sx in (-1, 1): k.plaque(x + sx * (X + tw / 2), (y + Y1) / 2, tw, Y1 - y, .014, trim)
                if arch: k.arc(x, Y1, X + tw / 2, arch + tw / 2, tw, .014, trim); 
                else: k.plaque(x, y + h + tw * .6, w + tw * 2 + .014, tw * 1.2, .019, trim)
            if arch and trim: k.plaque(x, y + h + tw * .55, tw * 1.1, tw * 1.7, .024, trim)   # keystone
            if hood: k.box(w + .12, .022, .05, trim or sill, x, y + h + tw * 1.15, .022, hide="-z")
            if box: k.flowerbox(x, y - .012, w + .05, box)
            elif sill: k.box(w + tw * 2 + .03, .026, .062, sill, x, y - .026, .022, b=.007, hide="-z")
            if shutters:
                sw = w * .5
                for s in (-1, 1): k.shutter(x + s * (X + (tw if trim else .006)), y - .004, s * sw, Y1 - y + .008 + (arch * .5 if arch else 0), shutters, leaf)
        H["make"] = make; return H
    def arc(k, x, y, rx, ry, w, t, color, z=0, a0=0, a1=math.pi, n=8, strip="paint"):
        """A curved flat bar (window heads, door arches)."""
        for i in range(n):
            q0, q1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
            P = lambda a, o, zz: (x + math.cos(a) * (rx + o), y + math.sin(a) * (ry + o), z + zz); hw = w / 2; y0, h_ = STRIPS[strip]; uv = lambda a, v: (a * (rx + ry) * 200, y0 + h_ / 2 + v * (h_ / 2 - 2))
            c = lambda a: (math.cos(a), math.sin(a), 0); m = lambda a: mul(c(a), -1)
            k.poly([P(q0, -hw, t), P(q0, hw, t), P(q1, hw, t), P(q1, -hw, t)], [uv(q0, -1), uv(q0, 1), uv(q1, 1), uv(q1, -1)], color, A, (0, 0, 1))
            k.poly([P(q0, hw, t), P(q0, hw, 0), P(q1, hw, 0), P(q1, hw, t)], [uv(q0, 1), uv(q0, .6), uv(q1, .6), uv(q1, 1)], color, A, [c(q0), c(q0), c(q1), c(q1)])
            k.poly([P(q0, -hw, 0), P(q0, -hw, t), P(q1, -hw, t), P(q1, -hw, 0)], [uv(q0, -.6), uv(q0, -1), uv(q1, -1), uv(q1, -.6)], color, A, [m(q0), m(q0), m(q1), m(q1)])
    def shutter(k, x, y, w, h, color, leaf="louvre", open_=.10):
        """An open shutter, hinged at x; w < 0: to the left. It stands a little off the wall."""
        s = 1 if w > 0 else -1; a = abs(w); lift = a * open_; t = .014; c = k.cell(leaf)
        def P(u, yy, o): return (x + s * u * a, yy, .008 + lift * u + o)
        n = norm((-s * lift, 0, a)); old = k.solid; k.solid = False; f = [P(0, y, t), P(1, y, t), P(1, y + h, t), P(0, y + h, t)]; b = [P(0, y, 0), P(1, y, 0), P(1, y + h, 0), P(0, y + h, 0)]; uv = c
        if s < 0: f = [f[1], f[0], f[3], f[2]]; b = [b[1], b[0], b[3], b[2]]
        k.poly(f, uv, color, D, n); W4 = [(c[0][0] + 3, c[0][1] - 3)] * 4
        for i in range(4): j = (i + 1) % 4; k.poly([b[i], b[j], f[j], f[i]], W4, color, D)
        k.solid = old
    def flowerbox(k, x, y, w, kind="red", color="#8F5D38", z=0):
        """A trough on the wall (top edge at y + .05) with flowers that stand up and hang over."""
        hb = .055; k.box(w, hb, .075, color, x, y - .03, z + .045, b=.006, strip="plank", hide="-z")
        k.flowers(x, y + .015, z + .05, w * 1.02, kind)
    def flowers(k, x, y, z, w, kind="red", h=.108, ry=0):
        """Rows of flowers seen from the front, three layers deep; y is the edge of the box."""
        span = min(1, w / (h * 3.4)); u0 = k.R.random() * (1 - span)
        for (dz, dy, tilt, sc, a) in ((-.018, .012, .15, .95, .72), (.012, .0, .42, 1, .9), (.036, -.045, .1, .92, 1.0)):
            u = min(1 - span, max(0, u0 + (k.R.random() - .5) * .3)); hh = h * sc
            pts = [(x - w / 2, y + dy - .01, z + dz), (x + w / 2, y + dy - .01, z + dz), (x + w / 2, y + dy + hh * math.cos(tilt), z + dz - hh * math.sin(tilt) * .4), (x - w / 2, y + dy + hh * math.cos(tilt), z + dz - hh * math.sin(tilt) * .4)]
            k.poly(pts, k.cell("row:" + kind, u, 0, u + span, 1), "#FFFFFF", F, [(0, .4, 1), (0, .4, 1), (0, 1, .7), (0, 1, .7)], ao=[a * .62, a * .62, a, a])
    def door(k, x, y, w, h, color="door", arch=0, glass=True, frame="#FBF8EE", trim=None, step=2, lamp=True, kind="panel", name="door", depth=.06, tw=.036, number=None):
        """A door: x middle, y sill. The leaf is its own node, hinged on its left, so it can open. Behind it is a dark hall."""
        H = dict(x=x, y=y, w=w, h=h, depth=depth, arch=arch, open_bottom=True)
        def make(k):
            Y1 = y + h - arch; X = w / 2; d = -depth
            if name: k.anchor("door", x, y, .02, w=round(w, 3), h=round(h, 3), out=.3)
            if k.far:
                k.plaque(x, y + h / 2, w + .06, h + .06, .006, trim or frame); k.plaque(x, y + (h - arch * .4) / 2, w, h - arch * .4, .012, color, strip="plank", vert=True)
                if glass: k.pic(x, y + h * .56, w * .55, h * .26, "lead" if kind == "lead" else "win:5", .016, mat=G)
                if step: k.box(w + .16, .05 * step, .10 + .06 * step, STONE, x, y - .05 * step + .012, .05, strip="ashlar")
                return
            k.pane(H, "dark", d - .012, D)
            for sx in (-1, 1): k.plaque(x + sx * (X - .011), (y + Y1) / 2, .022, Y1 - y, .02, frame, z=d, slim=True)
            if arch: k.arc(x, Y1, X - .011, arch - .011, .022, .02, frame, z=d)
            else: k.plaque(x, y + h - .011, w, .022, .02, frame, z=d, slim=True)
            leafh = Y1 - y - (.012 if not arch else 0); lw = w - .044
            if arch: k.arcpane(x, Y1, X - .02, arch - .02, d + .006, "lead" if glass else None, color); k.plaque(x, Y1, w - .03, .022, .02, frame, z=d, slim=True); leafh -= .012
            with k.part(name or "door2", (x - lw / 2, y, d + .006)):
                t = .018; k.plaque(x, y + leafh / 2, lw, leafh, t, color, z=d + .004, strip="plank", vert=True, b=.004); zf = d + .004 + t
                gl = leafh * .40 if glass and not arch or glass == "big" else 0
                if gl:
                    gy = y + leafh * .50; gw = lw * .64; G_ = dict(x=x, y=gy, w=gw, h=gl); k.pane(G_, "win:5" if kind != "lead" else "lead", zf + .001)
                    for sx in (-1, 1): k.plaque(x + sx * gw / 2, gy + gl / 2, .016, gl + .016, .009, color, z=zf, slim=True)
                    for sy in (0, 1): k.plaque(x, gy + gl * sy, gw + .016, .016, .009, color, z=zf, slim=True)
                    k.plaque(x, gy + gl / 2, .011, gl, .008, color, z=zf, slim=True); k.plaque(x, gy + gl * .5, gw, .011, .008, color, z=zf, slim=True)
                if kind == "board":
                    for q in (.16, .80): k.plaque(x, y + leafh * q, lw * .92, .034, .012, color, z=zf, strip="beam", b=.004); k.plaque(x - lw * .12, y + leafh * q, lw * .62, .013, .015, IRON, z=zf + .003, b=.003)
                else:
                    rows = ((.09, .34),) if gl else ((.07, .38), (.52, .38))
                    for r0, rh in rows:
                        for sx in (-1, 1): k.plaque(x + sx * lw * .22, y + leafh * (r0 + rh / 2), lw * .33, leafh * rh, .010, color, z=zf, b=.007)
                k.ball(.0125, GOLD, x + lw * .37, y + leafh * .47, zf + .022, seg=6, mat=G, strip="metal"); k.plaque(x + lw * .37, y + leafh * .47, .02, .055, .005, GOLD, z=zf, mat=G, strip="metal", b=.002)
            if trim:
                for sx in (-1, 1): k.plaque(x + sx * (X + tw / 2), (y + Y1) / 2, tw, Y1 - y, .018, trim, b=.005); k.plaque(x + sx * (X + tw / 2), y + .04, tw + .012, .08, .024, trim, b=.005)
                if arch: k.arc(x, Y1, X + tw / 2, arch + tw / 2, tw, .018, trim); k.plaque(x, y + h + tw * .6, tw * 1.3, tw * 2, .030, trim)
                else: k.plaque(x, y + h + tw * .7, w + tw * 2 + .02, tw * 1.4, .024, trim); k.box(w + tw * 2 + .05, .02, .05, trim, x, y + h + tw * 1.4, .02, hide="-z")
            for s in range(step): dd = .10 + .075 * (step - 1 - s); q = y - (s + 1) * .035 if False else y - .035 * (s + 1); k.box(w + .10 + .10 * s, .037, .10 + .075 * s, STONE, x, y - .036 * (s + 1), (.10 + .075 * s) / 2 - .02, b=.008, strip="ashlar", hide="-y")
            if lamp: k.walllamp(x + X + (tw if trim else 0) + .075, y + h * .80)
        H["make"] = make; return H
    def arcpane(k, x, y, rx, ry, z, name, color):
        N = 8; pts = [(x + rx * math.cos(math.pi * i / N), y + ry * math.sin(math.pi * i / N), z) for i in range(N + 1)]
        if name: c = k.cell(name); uvs = [(c[0][0] + (c[1][0] - c[0][0]) * ((p[0] - x) / rx * .5 + .5), c[0][1] + (c[3][1] - c[0][1]) * (.3 + .5 * (p[1] - y) / ry)) for p in pts]; k.poly(pts, uvs, "#FFFFFF", G, (0, 0, 1))
        else: k.poly(pts, [(k.su("plank", p[0]), STRIPS["plank"][0] + 40 - (p[1] - y) * 200) for p in pts], color, A, (0, 0, 1))
    def walllamp(k, x, y, s=1):
        """A small iron lantern on a bracket."""
        if k.far: return
        k.plaque(x, y, .022 * s, .06 * s, .008, IRON); k.tube([(x, y + .012, .006), (x, y + .045 * s, .035 * s), (x, y + .035 * s, .062 * s)], .0045 * s, IRON, 5)
        k.lantern(x, y - .052 * s, .062 * s, s * .62); k.anchor("light", x, y - .02, .07)
    def lantern(k, x, y, z, s=1):
        """The glass box of a lantern: y is its foot; about .14 tall at s = 1."""
        k.lathe([(.026 * s, 0), (.042 * s, .092 * s)], "#FFF1C4", 4 if k.far else 6, x, y + .010 * s, z, mat=G, strip="lamp", cap=False, smooth=False)
        k.lathe([(.034 * s, 0), (.030 * s, .012 * s)], IRON, 6, x, y, z, smooth=False)
        k.lathe([(.056 * s, 0), (.046 * s, .014 * s), (.018 * s, .040 * s), (.010 * s, .052 * s), (.012 * s, .060 * s), (0, .072 * s)], IRON, 6, x, y + .100 * s, z, smooth=False)
        if not k.far:
            for i in range(6): a = 6.283 * i / 6; c, q = math.sin(a), math.cos(a); k.tube([(x + c * .027 * s, y + .01 * s, z + q * .027 * s), (x + c * .043 * s, y + .102 * s, z + q * .043 * s)], .0035 * s, IRON, 3)
    # ----- roofs -----
    def slope(k, a, b, c, d, color, thick=.03, strip="tile", step=.013, under="#B98A5C", col=.30, hidden_under=False):
        """One roof plane: eave a (left) → b (right), ridge c (right) → d (left), seen from outside. Every row of tiles is a real step."""
        X = norm(sub(b, a)); n = norm(cross(sub(b, a), sub(lerp(d, c, .5), lerp(a, b, .5)))); up = norm(cross(n, X)); Ht = dot(sub(lerp(d, c, .5), a), up)
        rowh = 64 / DENS["tile"]; rows = max(2, round(Ht / rowh)); y0 = STRIPS["tile"][0]; Wd = dot(sub(b, a), X); base = k.R.random() * 1024 // 64 * 64
        L = lambda t, s, o: add(lerp(lerp(a, d, t), lerp(b, c, t), s), mul(n, thick + o))
        if k.far:
            g = max(1, round(rows / 4)); nc = 2 if Wd > .8 else 1
            for r in range(g):
                t0, t1 = r / g, (r + 1) / g
                for q in range(nc):
                    pts = [L(t0, q / nc, 0), L(t0, (q + 1) / nc, 0), L(t1, (q + 1) / nc, 0), L(t1, q / nc, 0)]; k.poly(pts, [(base + dot(sub(p, a), X) * DENS["tile"], y0 + (254 if i < 2 else 2)) for i, p in enumerate(pts)], color, A, n)
            e = [a, b, L(0, 1, 0), L(0, 0, 0)]; k.poly(e, [(base + dot(sub(p, a), X) * DENS["tile"], y0 + 60) for p in e], color, A)
        else:
            nc = max(1, round(Wd / col))
            for r in range(rows):
                t0, t1 = r / rows, (r + 1) / rows; q = (rows - 1 - r) % 4; v1, v0 = y0 + q * 64 + 1.5, y0 + q * 64 + 62.5; sh = 0 if (rows - 1) % 2 == 0 else 0
                for s in range(nc):
                    s0, s1 = s / nc, (s + 1) / nc; pts = [L(t0, s0, step), L(t0, s1, step), L(t1, s1, 0), L(t1, s0, 0)]
                    if math.dist(pts[2], pts[3]) < 1e-5: pts.pop()
                    U = [base + dot(sub(p, a), X) * DENS["tile"] for p in pts]; k.poly(pts, [(u, v0 if i < 2 else v1) for i, u in enumerate(U)], color, A, norm(add(n, mul(up, -.10))))
                    lo = [L(t0, s0, -thick if r == 0 else -.001), L(t0, s1, -thick if r == 0 else -.001), pts[1], pts[0]]; k.poly(lo, [(U[0], v0 - 2), (U[1], v0 - 2), (U[1], v0 - 13), (U[0], v0 - 13)], color, A, norm(add(mul(up, -1), mul(n, .3))))
        if not hidden_under:
            pts = [d, c, b, a]
            if math.dist(d, c) < 1e-5: pts.pop(0)
            k.poly(pts, [(dot(sub(p, a), X) * 460 + 40, STRIPS["plank"][0] + 2 + 92 * min(1, dot(sub(p, a), up) / max(.01, Ht))) for p in pts], under, A, mul(n, -1))
    def gable(k, L, W, y, rise, color, over=.10, ends=.09, ridge="x", x=0, z=0, thick=.032, barge="#FBF6EA", rafters="#8A5B38", sag=.018, caps=True, gutter=True, cut=None, pipes=()):
        """A gable roof. L: length along the ridge, W: width across it (of the walls below), y: top of the walls."""
        with k.at(x, y, z, ry=0 if ridge == "x" else math.pi / 2):
            hw = W / 2; s = rise / hw; ov = over; lx = L / 2 + ends; ey = -ov * s; ez = hw + ov
            k.sags.append((k.m, lx, rise, sag, y + ey))
            for f in (1, -1):
                with k.at(ry=0 if f > 0 else math.pi):
                    k.slope((-lx, ey, ez), (lx, ey, ez), (lx, rise, 0), (-lx, rise, 0), color, thick)
                    n = norm((0, hw, rise)); dn = norm((0, -s, 1))
                    for sx in (-1, 1):  # barge boards with a small moulding, on both gable ends
                        if barge:
                            p, q = (sx * (lx - .006), ey + .004, ez - .004), (sx * (lx - .006), rise + .004, 0); k.beam(add(p, mul(n, -.012)), add(q, mul(n, -.012)), .052, .024, barge, up=(sx, 0, 0), strip="paint")
                    if rafters and not k.far:
                        m = max(3, round(L / .20))
                        for i in range(m + 1): xx = -L / 2 + L * i / m; p = (xx, ey + .010, ez - .012); q = (xx, 0 + .008 + .02 * s, hw - .02); k.beam(add(p, mul(n, -.020)), add(q, mul(n, -.020)), .030, .034, rafters, up=n, b=0, hide="+z")
                    if gutter and not k.far: k.gutter(-lx + .01, lx - .01, ey - .004 + thick, ez + .018)
                    elif gutter: k.box(2 * lx, .035, .035, ZINC, 0, ey, ez + .012, hide="-z-x+x")
                    for px, top in (pipes if f > 0 else ()): k.pipe(px, ey + thick - .02, ez + .018, hw + .02, top)
            if caps: k.ridgetiles((-lx - .004, rise + thick * .9, 0), (lx + .004, rise + thick * .9, 0), color)
    def ridgetiles(k, p, q, color, r=.040):
        d = sub(q, p); L = math.sqrt(dot(d, d)); X = norm(d); Z = norm(cross(X, (0, 1, 0))); Y = cross(Z, X); old = k.m; k.m = old * M(p, X, Y, Z)
        if k.far:
            for sg in (1, -1): k.poly([(0, -r * .5, r * sg), (L, -r * .5, r * sg), (L, r * .7, 0), (0, r * .7, 0)][::sg], [(0, 50), (L * 753, 50), (L * 753, 10), (0, 10)][::sg], color, A)
            k.m = old; return
        n = max(2, round(L / .125)); seg = 5
        for i in range(n):
            x0, x1 = L * i / n, L * (i + 1) / n + .010; r0, r1 = r * 1.10, r * .94; base = i * 64
            for j in range(seg):
                a0, a1 = -.25 + (math.pi + .5) * j / seg, -.25 + (math.pi + .5) * (j + 1) / seg; P = lambda x, rr, a: (x, math.sin(a) * rr - .006, math.cos(a) * rr); N = lambda a: (0, math.sin(a), math.cos(a))
                k.poly([P(x0, r0, a0), P(x1, r1, a0), P(x1, r1, a1), P(x0, r0, a1)], [(base + 6 + 52 * j / seg, 44), (base + 6 + 52 * j / seg, 14), (base + 6 + 52 * (j + 1) / seg, 14), (base + 6 + 52 * (j + 1) / seg, 44)], color, A, [N(a0), N(a0), N(a1), N(a1)])
                k.poly([P(x0, r0 * .7, a0), P(x0, r0, a0), P(x0, r0, a1), P(x0, r0 * .7, a1)], [(base + 10, 58), (base + 10, 50), (base + 20, 50), (base + 20, 58)], color, A, (-1, 0, 0))
        k.m = old
    def gutter(k, x0, x1, y, z, r=.019):
        for j in range(4):
            a0, a1 = math.pi + math.pi * j / 4, math.pi + math.pi * (j + 1) / 4; P = lambda x, a: (x, y + math.sin(a) * r, z + math.cos(a) * r); N = lambda a: (0, math.sin(a), math.cos(a)); c = k.cell("metal", .1, .1, .9, .9)
            k.poly([P(x0, a0), P(x1, a0), P(x1, a1), P(x0, a1)][::-1], [c[0]] * 4, ZINC, G, [N(a0), N(a0), N(a1), N(a1)][::-1]); k.poly([P(x0, a0), P(x1, a0), P(x1, a1), P(x0, a1)], [c[0]] * 4, "#7E878F", G, [mul(N(a0), -1), mul(N(a0), -1), mul(N(a1), -1), mul(N(a1), -1)])
    def pipe(k, x, y, z, zw, foot):
        """A downpipe: from the gutter back to the wall (zw) and down to `foot` (relative to the roof's y)."""
        if k.far: return
        k.tube([(x, y, z), (x, y - .035, z), (x, y - .10, zw), (x, foot + .05, zw), (x, foot + .02, zw + .02), (x, foot + .005, zw + .05)], .0125, ZINC, 6, mat=G, strip="metal")
        for q in (.3, .75): k.box(.034, .012, .034, ZINC, x, foot + (y - foot) * q, zw, b=0, mat=G, strip="metal")
    def hip(k, L, W, y, rise, color, ridge=0, over=.10, x=0, z=0, thick=.032, fascia="#FBF6EA", ry=0, gutter=True):
        """A hipped roof (ridge 0: a pyramid)."""
        with k.at(x, y, z, ry=ry):
            lx, lz, r = L / 2 + over, W / 2 + over, ridge / 2; ey = 0; A_, B_, C_, D_ = (-lx, ey, lz), (lx, ey, lz), (lx, ey, -lz), (-lx, ey, -lz); P, Q = (-r, rise, 0), (r, rise, 0)
            k.slope(A_, B_, Q, P, color, thick, hidden_under=True); k.slope(C_, D_, P, Q, color, thick, hidden_under=True); k.slope(B_, C_, Q, Q, color, thick, hidden_under=True); k.slope(D_, A_, P, P, color, thick, hidden_under=True)
            k.poly([D_, C_, B_, A_], [(p[0] * 400, STRIPS["plank"][0] + 48 + p[2] / lz * 44) for p in (D_, C_, B_, A_)], "#B98A5C", A)
            if fascia: k.box(2 * lx - .02, .05, 2 * lz - .02, fascia, 0, ey - .03, 0, hide="+y")
            up = thick * .9
            for a, b in ((A_, P), (B_, Q), (C_, Q), (D_, P)): k.ridgetiles(add(a, (0, up, 0)), add(b, (0, up, 0)), color, .034)
            if r > .03: k.ridgetiles(add(P, (0, up, 0)), add(Q, (0, up, 0)), color)
            if gutter and not k.far:
                for ang, w, d_ in ((0, lx, lz), (math.pi, lx, lz), (math.pi / 2, lz, lx), (-math.pi / 2, lz, lx)):
                    with k.at(ry=ang): k.gutter(-w, w, ey + .022, d_ + .012)
    def dormer(k, x, y, z, w, h, d, wall, roof, look=None, frame="#FBF8EE", rise=None, face=0, trim=None):
        """A little house in the roof; y: its sill height, z: its front; d: how far it reaches back."""
        with k.at(x, y, z, ry=face):
            k.wall(-w / 2, w / 2, 0, h, wall, [k.win(0, h * .18, w * .58, h * .66, look, frame=frame, bars=(2, 1), sill=None if k.far else STONE, depth=.03, trim=trim)], gable=(0, h + (rise or w * .48), w / 2), ground=False, detail=.5)
            for s in (-1, 1):
                pts = [(s * w / 2, 0, 0), (s * w / 2, 0, -d), (s * w / 2, h, -d), (s * w / 2, h, 0)]; k.poly(pts if s > 0 else pts[::-1], [(p[2] * 400, STRIPS["plaster"][0] + 180 - p[1] * 400) for p in (pts if s > 0 else pts[::-1])], wall, A)
            k.gable(d, w, h, rise or w * .48, roof, over=.035, ends=.045, ridge="z", z=-d / 2 + .0, thick=.02, rafters=None, sag=0, gutter=False, barge=trim or "#FBF6EA")
    def chimney(k, x, y, z, h, w=.13, d=None, color=BRICK, smoke=True, pots=1):
        """y: a point below the roof surface where it starts; h: height above y."""
        d = d or w; n = 3 if not k.far else 1
        for s, (nx, wd, dp) in {"+z": (0, w, d), "-z": (0, w, d), "+x": (0, d, w), "-x": (0, d, w)}.items():
            with k.at(x, y, z): 
                with k.on(s, dp / 2): k.wall(-wd / 2, wd / 2, 0, h, color, strip="brick", detail=.14, ground=False)
        k.box(w + .035, .026, d + .035, color, x, y + h - .055, z, strip="brick", b=.006); k.box(w + .05, .028, d + .05, "#CFC4B2", x, y + h, z, b=.007)
        for i in range(pots): px = x + (i - (pots - 1) / 2) * w * .5; k.lathe([(.036, 0), (.030, .03), (.032, .075), (.038, .085)], "#C9764A", 8, px, y + h + .026, z, cap=False); k.disc(.028, "#2B2326", px, y + h + .088, z, 6)
        if smoke: k.anchor("smoke", x, y + h + .12, z)
    # ----- small things -----
    def post(k, x, z, h, color, w=.03, y=0, strip="beam"): k.box(w, h, w, color, x, y, z, strip=strip, vert=True, b=.005)
    def sign(k, name, x, y, w, z=.03, t=.022):
        """A painted name board on a wall; its picture has its own frame."""
        h = w / 4; c = k.cell("sign:" + name)
        X, Y = w / 2, h / 2; k.poly([(x - X, y - Y, z + t), (x + X, y - Y, z + t), (x + X, y + Y, z + t), (x - X, y + Y, z + t)], c, "#FFFFFF", D, (0, 0, 1)); f = [(x - X, y - Y), (x + X, y - Y), (x + X, y + Y), (x - X, y + Y)]
        for i in range(4): a, b = f[i], f[(i + 1) % 4]; k.poly([(a[0], a[1], z), (b[0], b[1], z), (b[0], b[1], z + t), (a[0], a[1], z + t)], [(c[0][0] + 2, c[0][1] - 2)] * 4, "#E8E0D2", D)
        k.anchor("sign", x, y, z + t, w=w, h=h, name=name)
    def bracketsign(k, name, x, y, make, w=.19, h=.19):
        """An iron arm sticking out of the wall with a board that swings (its own node); make(k) draws the emblem on it, facing +x."""
        if k.far: k.box(.012, h, w, "#F7E9CB", x, y - h - .03, .12 + w / 2); return
        old = k.solid; k.solid = False; k.plaque(x, y, .03, .10, .008, IRON); k.tube([(x, y + .02, .0), (x, y + .02, .16), (x, y + .02, .31)], .006, IRON, 5); k.ball(.012, GOLD, x, y + .02, .318, seg=6, mat=G, strip="metal")
        k.tube([(x, y - .05, .004), (x, y - .035, .05), (x, y - .005, .075), (x, y + .014, .06), (x, y + .004, .04), (x, y - .008, .055)], .0045, IRON, 4)
        k.tube([(x, y + .02, .26), (x, y + .055, .22), (x, y + .06, .17), (x, y + .035, .15), (x, y + .024, .175)], .004, IRON, 4)
        with k.part(name, (x, y + .016, .19)):
            for q in (.12, .26): k.tube([(x, y + .016, q), (x, y - .03, q)], .003, IRON, 4)
            k.box(.018, h, w, "#7A4A28", x, y - .03 - h, .19, b=.005, strip="beam"); k.box(.024, h - .035, w - .035, "#F7E9CB", x, y - .03 - h + .0175, .19, b=.003)
            for sg in (1, -1):
                with k.at(x + sg * .0125, y - .03 - h / 2, .19, ry=sg * math.pi / 2): make(k)
        k.solid = old
    def awning(k, x, y, w, depth, colors, drop=.13, z=.01, n=None, valance=.045):
        """A striped cloth on an iron frame, sagging a little, with a scalloped edge."""
        n = n or max(4, round(w / .105)); sw = w / n; rows = 1 if k.far else 3; T_ = lambda t: (y - drop * t - .022 * math.sin(math.pi * t), z + depth * t); y0 = STRIPS["paint"][0]
        for i in range(n):
            c = colors[i % len(colors)]; a, b = x - w / 2 + i * sw, x - w / 2 + (i + 1) * sw
            for r in range(rows):
                (ya, za), (yb, zb) = T_(r / rows), T_((r + 1) / rows); nn = norm((0, zb - za, ya - yb)); uv = [(i * 40, y0 + 4), (i * 40 + 30, y0 + 4), (i * 40 + 30, y0 + 20), (i * 40, y0 + 20)]
                k.poly([(a, yb, zb), (b, yb, zb), (b, ya, za), (a, ya, za)], uv, c, A, nn); k.poly([(a, ya, za), (b, ya, za), (b, yb, zb), (a, yb, zb)], uv, c, A, mul(nn, -1), ao=.62)
            ye, ze = T_(1); N = 1 if k.far else 5; pts = [(a, ye, ze)] + [(a + sw / 2 - math.cos(math.pi * j / N) * sw / 2, ye - valance * (.55 + .45 * math.sin(math.pi * j / N)), ze + .006) for j in range(N + 1)] + [(b, ye, ze)]
            k.poly(pts, [(i * 40 + j * 3, y0 + 10) for j in range(len(pts))], c, A, (0, .1, 1)); k.poly(pts[::-1], [(i * 40 + j * 3, y0 + 10) for j in range(len(pts))], c, A, (0, 0, -1), ao=.7)
        if not k.far:
            for sx in (-1, 1): k.tube([(x + sx * w / 2, y - .02, z), (x + sx * w / 2, y - drop - .012, z + depth - .01)], .005, IRON, 4); k.tube([(x + sx * w / 2, y - drop - .16, 0), (x + sx * w / 2, y - drop * .8 - .03, z + depth * .75)], .005, IRON, 4)
            k.tube([(x - w / 2, y - drop - .012, z + depth - .006), (x + w / 2, y - drop - .012, z + depth - .006)], .006, IRON, 4)
    def crate(k, x, y, z, fill=None, w=.20, d=.14, h=.10, ry=0, color="#C08D55"):
        """An open wooden crate with a heap of painted produce."""
        with k.at(x, y, z, ry=ry):
            if k.far: k.box(w, h, d, color, strip="plank", hide="-y+y" if fill else "-y")
            else:
                for sz in (-1, 1): k.box(w, h * .42, .010, color, 0, .004, sz * (d / 2 - .005), b=.002, strip="plank"); k.box(w, h * .42, .010, color, 0, h * .54, sz * (d / 2 - .005), b=.002, strip="plank")
                for sx in (-1, 1): k.box(.010, h, d - .02, color, sx * (w / 2 - .005), 0, 0, b=.002, strip="plank"); [k.box(.016, h, .016, "#8F6236", sx * (w / 2 - .018), 0, sz * (d / 2 - .018), b=0, hide="-y-x+x") for sz in (-1, 1)]
            if fill:
                c = k.cell("fill:" + fill, 0, 0, .75, .75 * d / w); N = 4; X, Z = w / 2 - .012, d / 2 - .012; H_ = lambda s, t: h * .86 + .038 * (1 - s * s) * (1 - t * t) + .004 * math.sin(s * 9 + t * 7)
                for i in range(1 if k.far else N):
                    for j in range(1 if k.far else 2):
                        nn = 1 if k.far else N; mm = 1 if k.far else 2; s0, s1, t0, t1 = -1 + 2 * i / nn, -1 + 2 * (i + 1) / nn, 1 - 2 * j / mm, 1 - 2 * (j + 1) / mm; uv = lambda s, t: (c[0][0] + (c[1][0] - c[0][0]) * (s + 1) / 2, c[0][1] + (c[3][1] - c[0][1]) * (1 - t) / 2)
                        P = lambda s, t: (s * X, H_(s, t) if not k.far else h * .96, t * Z); k.poly([P(s0, t0), P(s1, t0), P(s1, t1), P(s0, t1)], [uv(s0, t0), uv(s1, t0), uv(s1, t1), uv(s0, t1)], "#FFFFFF", D, [norm((s * .4, 1, t * .4)) for s, t in ((s0, t0), (s1, t0), (s1, t1), (s0, t1))])
    def pot(k, x, z, plant="tulip", s=1, y=0, color="#C8744A"):
        k.lathe([(.045 * s, 0), (.062 * s, .078 * s), (.070 * s, .080 * s), (.070 * s, .098 * s), (.058 * s, .098 * s), (.056 * s, .086 * s)], color, 10, x, y, z, cap=False); k.disc(.057 * s, "#5B3E2B", x, y + .087 * s, z, 8)
        k.plant(plant, x, y + .08 * s, z, .17 * s, .17 * s)
    def plant(k, name, x, y, z, w, h, n=3, color="#FFFFFF", ry=None, lean=.12, ao0=.55, crop=(0, 0, 1, 1)):
        """A tuft made of n standing pictures that cross each other."""
        ry = k.R.random() * 3 if ry is None else ry; n = min(n, 2) if k.far else n
        for i in range(n):
            a = ry + math.pi * i / n; c, s = math.cos(a) * w / 2, math.sin(a) * w / 2; lx, lz = -math.sin(a) * lean * h * (1 if i % 2 else -1), math.cos(a) * lean * h * (1 if i % 2 else -1)
            pts = [(x - c, y, z - s), (x + c, y, z + s), (x + c + lx, y + h, z + s + lz), (x - c + lx, y + h, z - s + lz)]
            k.poly(pts, k.cell(name, *crop), color, F, [(-c, .8, -s), (c, .8, s), (c * .6, 1, s * .6), (-c * .6, 1, -s * .6)], ao=[ao0, ao0, 1, 1])
    def bench(k, x, z, ry=0, w=.46, color="#B27A48"):
        with k.at(x, 0, z, ry=ry):
            for sx in (-1, 1):
                X = sx * (w / 2 - .045)
                k.tube([(X, 0, .085), (X, .06, .075), (X, .125, .088)], .009, IRON, 5); k.tube([(X, 0, -.085), (X, .12, -.055), (X, .20, -.072), (X, .30, -.10)], .009, IRON, 5); k.tube([(X, .118, .088), (X, .118, -.055)], .008, IRON, 5)
                if not k.far: k.tube([(X, .125, .088), (X, .185, .092), (X, .20, .05), (X, .195, -.07)], .007, IRON, 5); k.ball(.012, IRON, X, .188, .092, seg=6)
            for i, zz in enumerate((-.032, .010, .052) if not k.far else (.01,)): k.box(w, .017, .036 if not k.far else .12, color, 0, .124, zz + .012, strip="beam", b=.005)
            for i, (yy, zz) in enumerate(((.185, -.066), (.235, -.082), (.282, -.096)) if not k.far else ((.23, -.08),)): k.box(w, .038 if not k.far else .12, .015, color, 0, yy - (.019 if not k.far else .06), zz, strip="beam", b=.005, rx=-.28)
            k.anchor("seat", -w * .24, .13, .02); k.anchor("seat", w * .24, .13, .02)
def k_off(c): return (sum(map(ord, c)) % 13) * .11
