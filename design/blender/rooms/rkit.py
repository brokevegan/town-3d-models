"""The modelling kit of the rooms (runs inside Blender, headless). README.md explains how to use it in plain steps.

It is the town's kit (../town/kit.py: boxes with worn edges, bars, turned shapes, tubes, balls, plants) with the rooms' own surfaces
(layers.py) and with everything a home needs besides: upholstery, cushions, piping, draped cloth, curtains, turned legs, panel doors,
books, china, glass and house plants.
Units: 1 room unit = 2.1 m (a person is 0.8 high). x right, y up, z towards the viewer. Room: x -1.2 .. 1.2, z -1 .. 1, floor y 0.
Colours are what the eye should see in even light: muted and warm, never pure."""
import sys, os, math, random
from contextlib import contextmanager
HERE = os.path.dirname(os.path.abspath(__file__)); TOWN = os.path.normpath(os.path.join(HERE, "..", "town"))
for p in (TOWN, HERE):
    if p not in sys.path: sys.path.insert(0, p)
import layers, layout, kit
from kit import M, T, RY, RX, RZ, SC, add, sub, mul, dot, cross, norm, lerp, rnd, noise3
# Our own process: the town's tables are replaced by the rooms' tables (no file of the town is changed).
layout.B.clear(); layout.B.update(layers.ART); layout.W.clear()
IRON, STEEL, CHROME, BRASS, COPPER = "#3B3D42", "#A9AEB3", "#C7CBD0", "#BE9A55", "#B5714A"
kit.METALS.clear(); kit.METALS.update({IRON: 4, STEEL: 5, CHROME: 5, BRASS: 6, COPPER: 6, "#C89B3C": 6})
kit.FINISH.clear(); kit.FINISH.update(dull=0, satin=1, varnish=2, glass=3, iron=4, chrome=5, zinc=5, brass=6, cloth=7, china=8, mirror=9, lamp=10, bulb=11, screen=12, sky=13, water=14, pile=15)
kit.NODARK.add("glass")
#   dull      rough: plaster, clay, soil              cloth   soft bright rim, no shine          lamp    a shade that glows when the lamps are on
#   satin     oiled wood, matt paint                  pile    like cloth, deeper: rug, towel     bulb    the light itself
#   varnish   polished wood, stone, leather           china   glazed: plates, tiles, bath tub    screen  television, laptop: always bright
#   glass     only with the surface "glass"           mirror  shows the room                     sky     the view from the window (follows the hour)
#   iron, chrome, brass   metals (come by themselves with the metal colours)                     water
DEFAULT = dict(painted="satin", timber="satin", metal="chrome", plaster="dull", linen="cloth", wool="cloth", corduroy="cloth", tweed="cloth", jersey="cloth", leather="varnish", pile="pile", walltile="china", wicker="satin", paper="dull", stone="varnish", clay="dull", art="dull", cut="cloth", leaf="dull", glass="glass", grass="dull", soil="dull")
CLOTH = {"linen", "wool", "corduroy", "tweed", "jersey", "pile"}
ALIAS = dict(planks="timber", ashlar="stone", stonewall="stone", paving="stone", soil="clay", straw="wicker", bark="timber", rock="stone", brick="clay")
OUTSIDE = dict(rock="ashlar", stone="ashlar", clay="plaster", leather="painted", jersey="linen", corduroy="linen", tweed="wool", pile="wool", brick="rooftile", paper="painted", walltile="painted")   # in the garden set
OAK, WALNUT, PINE, BEECH, DARKOAK, CREAM, SOIL = "#B98E5C", "#7A5236", "#D3AC74", "#D8B58A", "#5E4330", "#EDE4D0", "#4A372A"

def use(name):
    """Which set of surfaces the kit works with: inside or garden."""
    kit.LAYERS.clear(); kit.LAYERS.update(layers.SETS[name])
def tone(c, f):
    """The same colour, lighter (f > 1) or darker."""
    return "#" + "".join(f"{max(0, min(255, round(int(c[i:i + 2], 16) * f))):02X}" for i in (1, 3, 5))
def mixc(a, b, t): return "#" + "".join(f"{round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t):02X}" for i in (1, 3, 5))
def curve(pts, n=6):
    """A soft line through the given points (n steps between two)."""
    ext = lambda a, b: tuple(2 * u - v for u, v in zip(a, b)); q = [ext(pts[0], pts[1])] + list(pts) + [ext(pts[-1], pts[-2])]; out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for i in range(n): t = i / n; out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in range(len(b))))
    return out + [tuple(pts[-1])]

class Room(kit.Kit):
    def __init__(k, seed=1, inside=True): super().__init__(0, seed); k.tone = 1.0; k.flat = 0; k.inside = inside; k.lights = []
    def poly(k, pts, uv, color, surf="plaster", n=None, ao=None, two=False, wear=0, wind=None):
        surf = surf if surf in kit.LAYERS else (ALIAS if k.inside else OUTSIDE).get(surf, surf)
        if surf not in kit.LAYERS and surf not in ("art", "cut", "leaf", "glass"): raise ValueError(f"there is no surface {surf!r} here; there are: {', '.join(kit.LAYERS)}, art, cut, leaf, glass")
        of = k.finish; k.finish = of if of is not None else DEFAULT.get(surf, "satin"); k.moss, k.dirt = k.tone, k.flat + (4 if two else 0); super().poly(pts, uv, color, surf, n, ao, False, wear, wind); k.finish = of   # two: seen from both sides (drawn by the app, costs nothing here)
    def light(k, x, y, z, power=1.0, color="#FFC98A", kind="lamp"):
        """A lamp that is on in the evening: where its light starts. power 1 = a floor lamp."""
        p = k.m.p((x, y, z)); k.lights.append(dict(p=[round(v, 3) for v in p], power=power, color=color, kind=kind))
    # ---------- soft things ----------
    def soft(k, V, F, color, surf="linen", uv=None, angle=70, wear=None, ao=None, two=False):
        """A free shape with soft shading. V: points; F: faces (point numbers, anticlockwise from outside); uv: per face a list of (u, v) in room units."""
        fn, by = [], {}
        for i, f in enumerate(F):
            n = (0, 0, 0)
            for a, b in zip(f[1:], f[2:]): n = add(n, cross(sub(V[a], V[f[0]]), sub(V[b], V[f[0]])))
            fn.append(n); [by.setdefault(j, []).append(i) for j in f]
        un = [norm(n) for n in fn]; lim = math.cos(math.radians(angle)); S = k._side(surf); o = (k.R.random() * 5, k.R.random() * 5)
        for i, f in enumerate(F):
            if dot(fn[i], fn[i]) < 1e-20: continue
            N = []
            for j in f:
                s = (0, 0, 0)
                for q in by[j]:
                    if dot(un[q], un[i]) >= lim: s = add(s, fn[q])
                N.append(norm(s))
            if uv: T_ = [(a / S + o[0], b / S + o[1]) for a, b in uv[i]]
            else: u = un[i]; ax = max(range(3), key=lambda c: abs(u[c])); T_ = [(((-V[j][2] if u[0] > 0 else V[j][2]) if ax == 0 else V[j][0] if ax == 1 or u[2] > 0 else -V[j][0]) / S + o[0], (-V[j][2] if ax == 1 else V[j][1]) / S + o[1]) for j in f]
            k.poly([V[j] for j in f], T_, color, surf, N, ao=ao, two=two, wear=[wear[j] for j in f] if wear else 0)
    def sheet_(k, P, color, surf="linen", uv=None, two=False, angle=80, wear=None, flip=False):
        """A bent sheet from rows of points P[row][column]. Seen from the side where rows run up and columns to the right."""
        R, C = len(P), len(P[0]); V = [p for r in P for p in r]; id_ = lambda i, j: i * C + j; F, U = [], []; L = [[0] * C for _ in range(R)]; H = [[0] * C for _ in range(R)]
        for i in range(R):
            for j in range(C):
                if j: L[i][j] = L[i][j - 1] + math.dist(P[i][j], P[i][j - 1])
                if i: H[i][j] = H[i - 1][j] + math.dist(P[i][j], P[i - 1][j])
        for i in range(R - 1):
            for j in range(C - 1):
                q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; q = q[::-1] if flip else q; F.append([id_(*t) for t in q]); U.append([uv[a][b] if uv else (L[a][b], H[a][b]) for a, b in q])
        k.soft(V, F, color, surf, U, angle, wear, two=two)
    @staticmethod
    def _lines(L, r, n, cs):
        c = [math.tan(math.pi / 4 * i / cs) for i in range(1, cs + 1)]; h = L / 2 - r; return [-h - r * t for t in c[::-1]] + [-h + 2 * h * i / n for i in range(n + 1)] + [h + r * t for t in c]
    def softbox(k, w, h, d, color, x=0, y=0, z=0, r=.03, puff=.008, surf="linen", hide="", n=3, cs=2, ry=0, rx=0, rz=0, wrinkle=0, turn=False, shape=None, wear=.35):
        """An upholstered block (frame of a sofa, arm rest, mattress): round edges, faces a little filled. Bottom at y, centred on x and z.
        hide: sides nobody sees ("-y-z"). turn: the weave runs the other way. shape(x, y, z) -> point: bends the block (last step)."""
        with k.at(x, y + h / 2, z, ry, rx, rz):
            D = (w, h, d); r = min(r, w * .49, h * .49, d * .49); hid = {hide[i:i + 2] for i in range(0, len(hide), 2)}; V, ix, F, U, W = [], {}, [], [], []; sd = k.R.random() * 40; ln = [k._lines(q, r, max(1, round(n * min(1.6, max(.45, q / .35)))), cs) for q in D]
            def vid(p, ax, sg):
                c = [max(-D[i] / 2 + r, min(D[i] / 2 - r, p[i])) for i in range(3)]; dl = [p[i] - c[i] for i in range(3)]; l = math.sqrt(sum(q * q for q in dl)) or 1; q = [c[i] + dl[i] / l * r for i in range(3)]; edge = sum(abs(v) > r * .3 for v in dl) > 1
                a, b = (ax + 1) % 3, (ax + 2) % 3; e = lambda i: max(0, 1 - (2 * p[i] / D[i]) ** 2); q[ax] += sg * puff * (e(a) * e(b)) ** .6
                if wrinkle: f = wrinkle * noise3(q[0] * 9 + sd, q[1] * 9, q[2] * 9) + wrinkle * .5 * noise3(q[0] * 21 + sd, q[1] * 21, q[2] * 21); q = [q[i] + dl[i] / l * f for i in range(3)]
                if shape: q = shape(*q)
                key = tuple(round(v, 6) for v in q)
                if key not in ix: ix[key] = len(V); V.append(tuple(q)); W.append(wear if edge else 0)
                return ix[key]
            for ax in range(3):
                a, b = (ax + 1) % 3, (ax + 2) % 3
                for sg in (-1, 1):
                    if ("-" if sg < 0 else "+") + "xyz"[ax] in hid: continue
                    for a0, a1 in zip(ln[a], ln[a][1:]):
                        for b0, b1 in zip(ln[b], ln[b][1:]):
                            q = []
                            for s, t in ((a0, b0), (a1, b0), (a1, b1), (a0, b1)): p = [0, 0, 0]; p[ax], p[a], p[b] = sg * D[ax] / 2, s, t; q.append((vid(p, ax, sg), p))
                            q = q if sg > 0 else q[::-1]
                            if len({i for i, _ in q}) < 3: continue
                            F.append([i for i, _ in q]); f = lambda p: ((p[2] * -sg, p[1]) if ax == 0 else (p[0], -p[2] * sg) if ax == 1 else (p[0] * sg, p[1])); U.append([f(p)[::-1] if turn else f(p) for _, p in q])
            k.soft(V, F, color, surf, U, 75, W)
    @staticmethod
    def outline(w, d, r=.03, n=6, bow=0):
        """A rounded rectangle seen from above, anticlockwise from the front left; bow > 0: the sides are pulled in a little."""
        out = []; C = [(-1, 1, 180), (1, 1, 270), (1, -1, 0), (-1, -1, 90)]; inward = [(0, -1), (-1, 0), (0, 1), (1, 0)]
        arc = lambda q: [(q[0] * (w / 2 - r) + r * math.cos(math.radians(q[2] + 30 * i)), q[1] * (d / 2 - r) - r * math.sin(math.radians(q[2] + 30 * i))) for i in range(4)]
        for i, q in enumerate(C):
            A = arc(q); out += A; e = arc(C[(i + 1) % 4])[0]
            for j in range(1, n): t = j / n; b = bow * math.sin(math.pi * t); out.append((A[-1][0] + (e[0] - A[-1][0]) * t + inward[i][0] * b, A[-1][1] + (e[1] - A[-1][1]) * t + inward[i][1] * b))
        return out
    def upholster(k, O, d, color, x=0, y=0, z=0, surf="linen", e=.010, puff=.006, piping=None, pr=.0042, ry=0, rx=0, rz=0, mid=2, back=False):
        """An upholstered piece with any outline: O = [(x, y), ...] seen from the front, anticlockwise; d deep; front face filled a little,
        piping (colour, True: same cloth, darker, None: none) round the front edge. For arm rests, headboards, wings, stools. z is its middle."""
        N = len(O); cx, cy = sum(p[0] for p in O) / N, sum(p[1] for p in O) / N; ins = lambda p, q: (lambda l: (cx + (p[0] - cx) * (1 - q / l), cy + (p[1] - cy) * (1 - q / l)))(math.hypot(p[0] - cx, p[1] - cy) or 1); sc = lambda p, t: (cx + (p[0] - cx) * t, cy + (p[1] - cy) * t)
        with k.at(x, y, z, ry, rx, rz):
            V, F, W = [], [], []; zf = d / 2; rows = []
            for f, zz, w in [(lambda p: p, -d / 2 + (d - e) * i / mid, 0) for i in range(mid + 1)] + [(lambda p: ins(p, e * .3), zf - e * .3, .5), (lambda p: ins(p, e), zf, .3), (lambda p: sc(ins(p, e), .72), zf + puff * .75, 0), (lambda p: sc(ins(p, e), .36), zf + puff, 0)]:
                row = []
                for p in O: q = f(p); row.append(len(V)); V.append((q[0], q[1], zz)); W.append(w)
                rows.append(row)
            c = len(V); V.append((cx, cy, zf + puff)); W.append(0)
            for a, b in zip(rows, rows[1:]): F += [[a[i], a[(i + 1) % N], b[(i + 1) % N], b[i]] for i in range(N)]
            F += [[rows[-1][i], rows[-1][(i + 1) % N], c] for i in range(N)]; L = [0]
            for i in range(N): L.append(L[-1] + math.dist(O[i], O[(i + 1) % N]))
            U = [[(V[a[i]][2], L[i]), (V[a[i]][2], L[i + 1]), (V[b[i]][2], L[i + 1]), (V[b[i]][2], L[i])] for a, b in zip(rows[:mid + 2], rows[1:mid + 2]) for i in range(N)]; U += [[(V[j][0], V[j][1]) for j in f] for f in F[len(U):]]
            if back: F.append(rows[0][::-1]); U.append([(V[j][0], V[j][1]) for j in rows[0][::-1]])
            k.soft(V, F, color, surf, U, 62, W)
            if piping: k.cord([(*ins(p, e * .25), zf - e * .15) for p in O], pr, tone(color, .86) if piping is True else piping, surf, 4)
    def cord(k, pts, r, color, surf="linen", seg=5, closed=True):
        """Piping along a seam: a thin round cord."""
        with k.having(solid=False): k.tube(list(pts) + ([pts[0], pts[1]] if closed else []), r, color, seg, surf, closed=closed, keep=True)
    def cushion(k, w, h, d, color, x=0, y=0, z=0, surf="linen", crown=.018, r=.025, piping=True, ry=0, rx=0, rz=0, n=6, dent=0, cord=None, cr=.0042, bottom=False, sag=.5):
        """A boxed seat or back cushion: a side band between two seams, a filled top, small pulls along the seams. y is its lower side.
        rx: lean it back (a back cushion is a cushion turned with rx=1.4). dent 0..1: where somebody has just sat."""
        with k.at(x, y + h / 2, z, ry, rx, rz):
            O = k.outline(w, d, r, max(2, n - 1), bow=.004); N = len(O); hb = h / 2 - crown * .15; sd = k.R.random() * 50; pull = [(.35 + .65 * rnd(sd + i * 1.7)) * .0030 for i in range(N)]; V = []; F = []; U = []; W = []
            fr = [1, .955, .86, .68, .44, .20]; ring = []
            for t in fr:
                row = []
                for i, (a, b) in enumerate(O):
                    e = (1 - t ** 2.6) ** .62; px, pz = a * t, b * t; q = hb + crown * e - pull[i] * math.exp(-((t - .955) / .05) ** 2) + .0022 * noise3(px * 14 + sd, 0, pz * 14) * e - dent * .016 * math.exp(-((px / (w * .27)) ** 2 + ((pz - d * .05) / (d * .27)) ** 2)); row.append(len(V)); V.append((px, q, pz)); W.append(.5 if t > .97 else 0)
                ring.append(row)
            c = len(V); V.append((0, hb + crown - dent * .016, 0)); W.append(0)
            for r0, r1 in zip(ring, ring[1:]):
                for i in range(N): j = (i + 1) % N; F.append([r0[i], r0[j], r1[j], r1[i]])
            for i in range(N): F.append([ring[-1][i], ring[-1][(i + 1) % N], c])
            U = [[(V[q][0], -V[q][2]) for q in f] for f in F]
            if bottom: m = len(V); V += [(a, -b, c_) for a, b, c_ in V[:m]]; W += W[:m]; F += [[q + m for q in f[::-1]] for f in F[:]]; U += [u[::-1] for u in U[:]]
            k.soft(V, F, color, surf, U, 88, W); L = [0]
            for i in range(N): L.append(L[-1] + math.dist(O[i], O[(i + 1) % N]))
            rows = []; ctr = lambda i, e: (O[i % N][0] * (1 + e / (w / 2)), O[i % N][1] * (1 + e / (d / 2)))
            for t in (-1, -.55, 0, .55, 1): b_ = .005 * (1 - t * t) * sag * 2; rows.append([(ctr(i, b_)[0], t * hb, ctr(i, b_)[1]) for i in range(N + 1)])
            k.sheet_(rows, color, surf, [[(L[j], q[1]) for j, q in enumerate(row)] for row in rows], angle=88)
            if piping:
                for s in (1, -1): k.cord([(a * 1.002, s * hb - (pull[i] * .2 if s > 0 else 0), b * 1.002) for i, (a, b) in enumerate(O)], cr, cord or tone(color, .86), surf if surf != "wool" else "linen", 4)
    def pillow(k, w, h, color, x=0, y=0, z=0, t=.10, surf="linen", ry=0, rx=0, rz=0, back=None, pic=None, n=9, piping=None, chop=.4, ears=.10, tassel=None, repeat=1):
        """A throw pillow standing on its lower edge at (x, y, z), seen from +z: thin at the seams, corners like ears, a few folds from the corners.
        rx < 0 leans it back. pic: a cloth picture ("karo", "stripes", "floral", "dots", "ticking", "patchwork") instead of a plain colour. chop: dent in the upper edge."""
        sd = k.R.random() * 60; q = [math.sin(math.pi / 2 * (2 * i / n - 1)) * .55 + (2 * i / n - 1) * .45 for i in range(n + 1)]
        def P(u, v, s):
            e = max(0, (1 - u ** 4) * (1 - v ** 4)); th = t / 2 * e ** .55; px, py = u * w / 2 * (1 - ears * (1 - v * v)), v * h / 2 * (1 - ears * (1 - u * u)); f = 0
            for cx, cy in ((-1, -1), (1, -1), (1, 1), (-1, 1)): dx, dy = u - cx, v - cy; l = math.hypot(dx, dy); f += math.sin(math.atan2(dy * cy, dx * cx) * 9 + sd + cx) * math.exp(-((l - .55) / .30) ** 2) * .0038
            c = chop * .22 * math.exp(-(u / .30) ** 2) * max(0, v + .1) ** 2; return (px, py - c * h / 2 + h / 2, s * (th * (1 - c * .9) + f * e + .003 * noise3(u * 2.2 + sd, v * 2.2, s)))
        with k.at(x, y, z, ry, rx, rz):
            for s in (1, -1):
                col = color if s > 0 or not back else back; rows = [[P(u * s, v, s) for u in q] for v in q]
                if pic and (s > 0 or not back):
                    X, Y, cw, ch = layout.B[pic]; V = [p for r in rows for p in r]
                    for i in range(n):
                        for j in range(n):
                            for ii, jj in ((0, 0),): f = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
                            uv = [((q[b] * .5 + .5) * repeat, (q[a] * .5 + .5) * repeat) for a, b in f]; o = (math.floor(min(a for a, _ in uv) + 1e-6), math.floor(min(b for _, b in uv) + 1e-6)); uv = [(X + .7 + min(1, max(0, a - o[0])) * (cw - 1.4), Y + ch - .7 - min(1, max(0, b - o[1])) * (ch - 1.4)) for a, b in uv]
                            def nn(a, b): r0, r1, c0, c1 = rows[max(0, a - 1)][b], rows[min(n, a + 1)][b], rows[a][max(0, b - 1)], rows[a][min(n, b + 1)]; return norm(cross(sub(c1, c0), sub(r1, r0)))
                            with k.having(finish="cloth"): k.poly([rows[a][b] for a, b in f], uv, col, "art", [nn(a, b) for a, b in f])
                else: k.sheet_(rows, col, surf, [[(a * w / 2, b * h / 2) for a in q] for b in q], angle=88)
            edge = [P(u, -1, 0) for u in q[:-1]] + [P(1, v, 0) for v in q[:-1]] + [P(u, 1, 0) for u in q[:0:-1]] + [P(-1, v, 0) for v in q[:0:-1]]
            if piping is not False: k.cord(edge, .0040, piping or tone(color, .85), surf if surf in ("linen", "jersey") else "linen", 4)
            if tassel:
                for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)): p = P(u, v, 0); k.ball(.007, tassel, *p, seg=6, surf="linen"); k.tube([p, add(p, (u * .008, -.020, .004)), add(p, (u * .009, -.036, .004))], [.004, .007, .008], tassel, 6, "wool")
    def drape(k, w, d, x, y, z, color, surf="wool", ry=0, nx=26, frames=46, stiff=1.0, hem=.0035, fringe=None, pin=(), pic=None, turn=False, floor=0.0, keep=.0045, start=None, shrink=0.0, repeat=1):
        """Real falling cloth: a cloth w x d is dropped flat from height y over everything built so far (Blender's cloth simulation) and stays as it
        falls: throws, blankets, table cloths, towels. Build what it lies on first. pin: corners that are held, for example ("-x-z", "+x-z"), an
        edge ("-z",) or a line across ("row=0.5",): the cloth cannot slide off.
        start(u, v) -> point: another shape to start from (u, v 0..1). stiff: 0.3 silk, 1 cotton, 4 thick wool. Costs 2 * nx * nx * d / w triangles.
        pic: a cloth picture; repeat: how often across the width (nx must be a multiple of it)."""
        import bpy
        S = 2.1; nz = max(3, round(nx * d / w)); m = k.m * T(x, y, z) * RY(ry); to = lambda p: (p[0] * S, -p[2] * S, p[1] * S); scene = bpy.context.scene
        vs, fs = [], []
        for q in k.polys:
            if q[7]: b = len(vs); vs += [to(p) for p in q[2]]; fs.append(tuple(range(b, b + len(q[2]))))
        for pl in ([(-3, floor, 3), (3, floor, 3), (3, floor, -3), (-3, floor, -3)], [(-3, -1, -1), (3, -1, -1), (3, 3, -1), (-3, 3, -1)], [(-1.2, -1, 3), (-1.2, -1, -3), (-1.2, 3, -3), (-1.2, 3, 3)]): b = len(vs); vs += [to(p) for p in pl]; fs.append((b, b + 1, b + 2, b + 3))
        me = bpy.data.meshes.new("solid"); me.from_pydata(vs, [], fs); me.update(); import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0004); bm.to_mesh(me); bm.free(); so = bpy.data.objects.new("solid", me); scene.collection.objects.link(so); so.modifiers.new("c", "COLLISION"); so.collision.thickness_outer = .004; so.collision.cloth_friction = 22; so.collision.damping = .6
        g = [[(start(j / nx, i / nz) if start else ((j / nx - .5) * w, .002 * noise3(j * .7, i * .7, 3), (.5 - i / nz) * d)) for j in range(nx + 1)] for i in range(nz + 1)]; V = [to(m.p(p)) for r in g for p in r]; id_ = lambda i, j: i * (nx + 1) + j
        ce = bpy.data.meshes.new("cloth"); ce.from_pydata(V, [], [(id_(i, j), id_(i, j + 1), id_(i + 1, j + 1), id_(i + 1, j)) for i in range(nz) for j in range(nx)]); ce.update(); co = bpy.data.objects.new("cloth", ce); scene.collection.objects.link(co); mod = co.modifiers.new("cloth", "CLOTH"); s, c = mod.settings, mod.collision_settings
        s.quality = 9; s.mass = .35; s.tension_stiffness = s.compression_stiffness = 18; s.shear_stiffness = 6; s.bending_stiffness = .35 * stiff; s.tension_damping = s.compression_damping = 6; s.bending_damping = .8; s.air_damping = 1.6; s.shrink_min = shrink; c.collision_quality = 5; c.distance_min = keep * S; c.friction = 14; c.use_self_collision = True; c.self_distance_min = keep * S * .8
        if pin:
            vg = co.vertex_groups.new(name="pin"); ids = []
            for q in pin: ids += [id_(round(float(q[4:]) * nz), j) for j in range(nx + 1)] if q[:4] == "row=" else [id_(0 if "+z" in q else nz, 0 if "-x" in q else nx)] if len(q) == 4 else [id_({"+z": 0, "-z": nz}[q], j) for j in range(nx + 1)] if q[1] == "z" else [id_(i, {"-x": 0, "+x": nx}[q]) for i in range(nz + 1)]
            vg.add(ids, 1.0, "REPLACE"); s.vertex_group_mass = "pin"
        mod.point_cache.frame_start = 1; mod.point_cache.frame_end = frames; scene.frame_start, scene.frame_end = 1, frames
        for f in range(1, frames + 1): scene.frame_set(f)
        ev = co.evaluated_get(bpy.context.evaluated_depsgraph_get()); R = [v.co.copy() for v in ev.to_mesh().vertices]; bpy.data.objects.remove(co); bpy.data.objects.remove(so)
        inv = lambda p: tuple(dot(sub(p, k.m.o), A) for A in (k.m.X, k.m.Y, k.m.Z)); Q = [[inv((R[id_(i, j)][0] / S, R[id_(i, j)][2] / S, -R[id_(i, j)][1] / S)) for j in range(nx + 1)] for i in range(nz + 1)]
        for _ in range(1): Q = [[mul(add(add(mul(Q[i][j], 4), Q[max(0, i - 1)][j]), add(Q[min(nz, i + 1)][j], add(Q[i][max(0, j - 1)], Q[i][min(nx, j + 1)]))), 1 / 8) for j in range(nx + 1)] for i in range(nz + 1)]
        uv = [[((i / nz * d, j / nx * w) if turn else (j / nx * w, i / nz * d)) for j in range(nx + 1)] for i in range(nz + 1)]; old = k.solid; k.solid = False
        if pic:
            X, Y, cw, ch = layout.B[pic]; rz = max(1, round(repeat * d / w))
            for i in range(nz):
                for j in range(nx):
                    bx, by = j * repeat // nx, i * rz // nz; f = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; nn = lambda a, b: norm(cross(sub(Q[a][min(nx, b + 1)], Q[a][max(0, b - 1)]), sub(Q[min(nz, a + 1)][b], Q[max(0, a - 1)][b])))
                    with k.having(finish="cloth"): k.poly([Q[a][b] for a, b in f], [(X + 1 + (b * repeat / nx - bx) * (cw - 2), Y + ch - 1 - (a * rz / nz - by) * (ch - 2)) for a, b in f], color, "art", [nn(a, b) for a, b in f], two=True)
        else: k.sheet_(Q, color, surf, uv, two=True, angle=89)
        k.solid = old
        if hem: k.cord([Q[0][j] for j in range(nx)] + [Q[i][nx] for i in range(nz)] + [Q[nz][j] for j in range(nx, 0, -1)] + [Q[i][0] for i in range(nz, 0, -1)], hem, tone(color, .92), surf if surf in ("linen", "jersey") else "linen", 4)
        if fringe:
            for e, o in ((0, 1), (nz, nz - 1)): k.fringe([Q[e][j] for j in range(nx + 1)], [norm(sub(Q[e][j], Q[o][j])) for j in range(nx + 1)], fringe if isinstance(fringe, (int, float)) else .03)
        return Q
    def throw(k, w, d, x, y, z, color, half=.055, ry=0, over=.5, **o):
        """A blanket hung over an arm rest, a back or a rail that runs along local x and is 2 * half thick: y = its top edge. d: length of the
        blanket across it, over: which part hangs in front (+z). It is held along the top and falls by itself, so it never slides off."""
        def start(u, v):
            t = (over - v) * d; a = abs(t); s = 1 if t > 0 else -1; return ((u - .5) * w * (1 + .03 * noise3(u * 3, v * 3, 5)), .006 - max(0, a - half) * .97 - (a / half) ** 2 * .004 * (a < half), s * (min(a, half) + max(0, a - half) * .24 + .012 * (a > half)))
        return k.drape(w, d, x, y, z, color, ry=ry, start=start, pin=(f"row={over}",), **o)
    def fringe(k, pts, out, ln=.03, color="#FFFFFF"):
        """Loose threads along an edge: pts along it, out: the way they lie."""
        X, Y, cw, ch = layout.B["fringe"]; L = [0]
        for a, b in zip(pts, pts[1:]): L.append(L[-1] + math.dist(a, b))
        n = max(1, round(L[-1] / (ln * 8)))
        for i in range(len(pts) - 1):
            t0, t1 = L[i] / L[-1] * n, L[i + 1] / L[-1] * n; b0 = math.floor(t0 + 1e-6); u0, u1 = t0 - b0, min(1, t1 - b0); lo = lambda p, o: add(p, add(mul(o, ln), (0, -.25 * ln if p[1] > ln else -min(p[1] * .8, .004), 0)))
            k.poly([lo(pts[i], out[i]), lo(pts[i + 1], out[i + 1]), pts[i + 1], pts[i]], [(X + 1 + u0 * (cw - 2), Y + ch - 1), (X + 1 + u1 * (cw - 2), Y + ch - 1), (X + 1 + u1 * (cw - 2), Y + 1), (X + 1 + u0 * (cw - 2), Y + 1)], color, "cut", (0, 1, .15), two=True)
    def curtain(k, x0, x1, y0, y1, color, z=.045, surf="linen", folds=5, amp=.016, tie=None, side=1, n=None, header=.022, seed=0, lining=True):
        """A curtain on a wall (use k.on): hangs from y1 to y0 in deep, uneven folds. tie: height at which a band pulls it to one side (side -1 left, 1 right)."""
        w = x1 - x0; n = n or folds * 6; m = 11 if tie else 7; ph = [0]; r = random.Random(seed * 13 + 3)
        for i in range(folds): ph.append(ph[-1] + .75 + r.random() * .5)
        P = []
        for i in range(m + 1):
            v = i / m; yy = y0 + (y1 - y0) * v; row = []; gather = 1; shift = 0
            if tie: t = (yy - tie) / (y1 - tie) if yy > tie else (tie - yy) / max(.01, tie - y0) * .55; gather = .30 + .70 * min(1, t) ** 1.5 if yy > tie else .30 + .24 * min(1, (tie - yy) / max(.01, tie - y0)) ** .7; shift = side * (1 - gather) * w / 2
            for j in range(n + 1):
                u = j / n; q = u * folds; a = int(min(folds - 1, q)); s = (ph[a] + (ph[a + 1] - ph[a]) * (q - a)) / ph[-1]; p = q * 2 * math.pi; f = math.sin(p + .5 * math.sin(p + a)) * (.62 + .38 * rnd(a * 3.3 + seed)); low = 1 - .25 * v
                row.append((x0 + w / 2 + shift + (s - .5) * w * gather + .005 * math.sin(v * 7 + a * 2 + seed) * (1 - v), yy + .004 * f * (1 - v), z + amp * f * low * (.75 + .25 * gather) + .004 * noise3(u * 5, v * 4, seed)))
            P.append(row)
        U = [[(j / n * w * 1.7, (r_[j][1])) for j in range(n + 1)] for r_ in P]; k.sheet_(P, color, surf, U, two=lining, angle=89)
        k.cord([(p[0], p[1], p[2]) for p in P[0]], .0035, tone(color, .9), "linen", 4, closed=False)
        if header:
            for j in range(folds): t = (j + .25) / folds; i = round(t * n); p = P[-1][i]; k.box(.010, header * 1.4, .008, tone(color, .92), p[0], y1 - header * 1.2, p[2] - .002, b=.002, surf=surf)
        if tie: i = min(range(m + 1), key=lambda i: abs(P[i][0][1] - tie)); a, b = P[i][0], P[i][-1]; cx = (a[0] + b[0]) / 2; q = [(cx + math.cos(t) * (b[0] - a[0]) * .56, tie + .010 * math.cos(t) * side, z + math.sin(t) * amp * 1.7) for t in (math.pi * j / 6 * 2 for j in range(7))]; k.cord(q[:-1], .0065, tone(color, .72), "linen", 6)
    def rod(k, x0, x1, y, z=.045, color=BRASS, r=.0065, rings=0):
        """A curtain rod with knobs, brackets and rings."""
        k.tube([(x0, y, z), (x1, y, z)], r, color, 10)
        for s, x in ((-1, x0), (1, x1)): k.ball(r * 2.1, color, x + s * r * 1.6, y, z, seg=10); k.tube([(x - s * .035, y - .004, 0), (x - s * .035, y - .004, z)], r * .75, color, 6); k.disc_(.013, color, x - s * .035, y - .004, .001)
        for i in range(rings): x = x0 + .02 + (x1 - x0 - .04) * (i + .5) / rings; k.ring(x, y - .006, z, .012, .0018, color, axis="x")
    def disc_(k, r, color, x, y, z, seg=12, surf="painted", t=.004, pic=None, finish=None):
        """A round plate on a wall (seen from +z)."""
        with k.at(x, y, z, rx=math.pi / 2):
            with k.having(finish=finish if finish else k.finish): k.lathe([(r, 0), (r, t * .6), (r * .94, t)], color, seg, surf=surf, cap=False); k.disc(r * .94, color, 0, t, 0, seg, 1, surf, pic=pic, exact=True)
    def ring(k, x, y, z, R, r, color, axis="y", seg=18, tube=6, surf="painted"):
        f = {"y": lambda c, s: (x + c, y, z + s), "z": lambda c, s: (x + c, y + s, z), "x": lambda c, s: (x, y + c, z + s)}[axis]; k.tube([f(R * math.cos(2 * math.pi * i / seg), R * math.sin(2 * math.pi * i / seg)) for i in range(seg + 1)], r, color, tube, surf, closed=True, keep=True)
    # ---------- wood ----------
    def leg(k, x, z, h, color=OAK, r=.018, kind="taper", y=0, lean=(0, 0), surf="timber"):
        """A furniture leg, y at its foot. kind: taper (round, modern), square, turned (with rings and a bulb), sabre (bent), bun (a flat ball)."""
        if kind == "square": k.bar((x + lean[0], y, z + lean[1]), (x, y + h, z), r * 1.7, r * 1.7, color, surf, (0, 0, 1), .003, 0, taper=1.25); return
        if kind == "bun": k.lathe([(r * .7, 0), (r * 1.25, h * .22), (r * 1.4, h * .5), (r * 1.1, h * .82), (r * .8, h)], color, 14, x, y, z, surf); return
        if kind == "turned": prof = [(.62, 0), (.70, .03), (.55, .07), (.50, .10), (.78, .20), (.92, .34), (.72, .50), (.60, .58), (1.0, .60), (1.02, .64), (.66, .66), (.95, .72), (1.05, .76), (1.05, 1)]
        elif kind == "sabre": k.tube(curve([(x + lean[0], y, z + lean[1]), (x + lean[0] * .35, y + h * .4, z + lean[1] * .35), (x, y + h, z)], 4), [r * .6, r * .75, r], color, 8, surf); return
        else: prof = [(.60, 0), (.62, .02), (1.0, .96), (1.0, 1)]
        if lean != (0, 0): k.tube([(x + lean[0], y, z + lean[1]), (x, y + h, z)], [r * .6, r], color, 12, surf)
        else: k.lathe([(a * r, b * h) for a, b in prof], color, 14, x, y, z, surf)
    def board(k, w, h, d, color=OAK, x=0, y=0, z=0, b=.004, **o):
        """A planed board with fine round edges: the grain runs along its longest side."""
        k.box(w, h, d, color, x, y, z, b, o.pop("surf", "timber"), wob=0, seg=9, **o)
    def panel(k, x, y, w, h, color, t=.016, z=0, kind="frame", surf="painted", knob=None, rail=.030, gap=.0025, knobx=.36, knoby=0):
        """A cupboard door or a drawer front on a face (use k.on or k.at; x, y: its middle). kind: frame (frame and sunk panel), slab, raised, glass, slats.
        knob: colour of a knob; ("bar", colour) for a long handle; ("cup", colour) for a shell handle."""
        W, H = w - 2 * gap, h - 2 * gap; o = dict(surf=surf, b=.0028, slim=False, wob=0, keep=True)
        with k.having(ao=None):
            if kind in ("slab", "raised"): k.plaque(x, y, W, H, t, color, z=z, **o); kind == "raised" and k.plaque(x, y, W - rail * 1.6, H - rail * 1.6, .005, color, z=z + t - .001, **dict(o, b=.004))
            else:
                for s in (-1, 1): k.plaque(x + s * (W - rail) / 2, y, rail, H, t, color, z=z, vert=True, **o); k.plaque(x, y + s * (H - rail) / 2, W - 2 * rail, rail, t, color, z=z, vert=False, **o)
                iw, ih = W - 2 * rail, H - 2 * rail
                if kind == "glass": k.pane_(x, y, iw, ih, z + t * .4)
                elif kind == "slats":
                    n = max(2, round(ih / .020))
                    for i in range(n): yy = y - ih / 2 + ih * (i + .5) / n; k.bar((x - iw / 2, yy, z + t * .5), (x + iw / 2, yy, z + t * .5), ih / n * 1.15, .004, color, surf, norm((0, .8, 1)), 0, 0, caps=False)
                else: k.plaque(x, y, iw, ih, t * .45, color, z=z, vert=ih > iw, **dict(o, b=0, slim=True))
            if knob:
                kind_, c = knob if isinstance(knob, tuple) else ("knob", knob); kx, ky = x + knobx * w, y + knoby * h
                if kind_ == "bar": L = .55 * (h if h > w * 1.3 else w); k.handle(kx if h > w * 1.3 else x, ky, z + t, L, c, h > w * 1.3)
                elif kind_ == "cup":
                    with k.at(x, ky, z + t): k.ball(.020, c, sx=1.3, sy=.62, sz=.8, seg=10, half=True)
                else: k.knob(kx if w < h * 1.6 else x, ky, z + t, c)
    def knob(k, x, y, z, color=BRASS, r=.0085):
        with k.at(x, y, z, rx=math.pi / 2): k.lathe([(r * .55, 0), (r * .42, r * .5), (r * .5, r * .9), (r, r * 1.3), (r * 1.02, r * 1.7), (r * .7, r * 2.1), (0, r * 2.2)], color, 10, cap=False)
    def handle(k, x, y, z, L, color=STEEL, vert=True, r=.0034):
        d = (0, L / 2, 0) if vert else (L / 2, 0, 0); a, b = sub((x, y, z + .014), d), add((x, y, z + .014), d); k.tube([a, b], r, color, 8)
        for t in (.12, .88): p = lerp(a, b, t); k.tube([(p[0], p[1], z), p], r * .85, color, 6)
    # ---------- china, glass, small things ----------
    def turned(k, prof, color, x=0, y=0, z=0, seg=20, surf="painted", finish="china", **o):
        """Vases, bowls, cups, lamp feet: prof = [(radius, height), ...] from the bottom up, over the rim and down inside."""
        with k.having(finish=finish): k.lathe(prof, color, seg, x, y, z, surf, cap=False, **o)
    def vase(k, x, y, z, h, color="#5C7F95", kind=0, r=None):
        """kind 0 round belly, 1 slim bottle, 2 wide bowl vase."""
        r = r or h * (.34, .24, .48)[kind]; p = ([(.55, 0), (.60, .02), (.92, .28), (1, .45), (.86, .66), (.48, .84), (.42, .91), (.55, 1), (.50, .995), (.36, .92)], [(.80, 0), (.86, .02), (1, .30), (.92, .48), (.40, .68), (.34, .90), (.46, 1), (.40, .995), (.28, .92)], [(.50, 0), (.55, .04), (.94, .45), (1, .75), (.96, 1), (.90, .98), (.88, .7), (.45, .10), (0, .07)])[kind]; k.turned([(a * r, b * h) for a, b in p], color, x, y, z)
    def mug(k, x, y, z, color="#E9E2D2", s=1, ry=0, drink="#5A3A26"):
        with k.at(x, y, z, ry=ry): k.turned([(.015 * s, 0), (.0175 * s, .002), (.018 * s, .040 * s), (.0165 * s, .040 * s), (.0155 * s, .034 * s)], color, seg=16); k.tube(curve([(.017 * s, .032 * s, 0), (.029 * s, .030 * s, 0), (.029 * s, .014 * s, 0), (.017 * s, .009 * s, 0)], 3), .0024 * s, color, 6); drink and k.disc(.016 * s, drink, 0, .033 * s, 0, 14)
    def pane_(k, x, y, w, h, z=0, color="#DDE8E6", finish="glass"):
        """A sheet of clear glass on a face."""
        with k.having(solid=False, finish=finish): k.poly([(x - w / 2, y - h / 2, z), (x + w / 2, y - h / 2, z), (x + w / 2, y + h / 2, z), (x - w / 2, y + h / 2, z)], [(0, 0), (1, 0), (1, 1), (0, 1)], color, "glass", (0, 0, 1), ao=1)
    def lantern(k, x, y, z, s=1, power=.5):
        """A small iron lantern that glows in the evening, about .17 tall at s = 1 (k.walllamp hangs one on a bracket)."""
        for i in range(6): a = math.pi * i / 3; c, q = math.sin(a), math.cos(a); k.tube([(x + c * .027 * s, y + .01 * s, z + q * .027 * s), (x + c * .043 * s, y + .102 * s, z + q * .043 * s)], .0032 * s, IRON, 4)
        with k.having(finish="lamp"): k.lathe([(.022 * s, .012 * s), (.036 * s, .098 * s)], "#F6E3B8", 6, x, y, z, smooth=False, cap=False)
        for p in ([(.012, -.012), (.020, -.004), (.034, 0), (.030, .012)], [(.040, .098), (.058, .102), (.048, .116), (.022, .138), (.012, .152), (.014, .160), (0, .166)]): k.lathe([(a * s, b * s) for a, b in p], IRON, 6, x, y, z, smooth=False)
        k.light(x, y + .06 * s, z + .05, power)
    def glassware(k, prof, x, y, z, color="#DDE8E6", seg=16):
        """Something blown from glass (a drinking glass, a vase, a lamp glass): prof as in turned."""
        with k.having(solid=False, finish="glass", ao=1): k.lathe(prof, color, seg, x, y, z, "glass", cap=False)
    def frame(k, x, y, w, h, pic, color=OAK, t=.016, fw=.022, z=0, mat=0, surf="timber", glass=False, finish=None):
        """A framed picture on a wall (x, y: middle, w x h: outside). mat: width of a white card round the picture."""
        for s in (-1, 1): k.plaque(x + s * (w - fw) / 2, y, fw, h, t, color, z=z, vert=True, surf=surf, b=.004, wob=0, keep=True); k.plaque(x, y + s * (h - fw) / 2, w - 2 * fw + .004, fw, t, color, z=z, vert=False, surf=surf, b=.004, wob=0, keep=True)
        iw, ih = w - 2 * fw, h - 2 * fw; mat and k.pic(x, y - ih / 2, iw, ih, "paperwhite", z + t * .30); k.pic(x, y - ih / 2 + mat, iw - 2 * mat, ih - 2 * mat, pic, z + t * (.34 if mat else .30)); glass and k.pane_(x, y, iw, ih, z + t * .5)
    def book(k, x, y, z, t, h, d, spine, color=None, lie=False, ry=0, rz=0, cover=None):
        """One book, its back towards +z. t thick, h high, d deep. spine: number 0..19 of a drawn book back. lie: flat on the table, back to +z."""
        cols = ("#7E2F2C", "#2F4A6B", "#C79A3F", "#3F6650", "#5E3A4E", "#B5623A", "#26364C", "#CFC4AC", "#8C6B45", "#4C6E7E", "#A8433A", "#E2D5B8", "#55613C", "#8E3B4B", "#3A3532", "#6C86A0", "#D9B36A", "#5A7A5E", "#9A5230", "#44506E"); c = color or cols[spine]; X, Y, cw, ch = layout.B[f"spine{spine}"]
        with k.at(x, y + (t / 2 if lie else 0), z, ry=ry):
            with k.at(rz=-math.pi / 2 if lie else rz):   # local: thick along x, high along y, back at z = 0
                y0 = -h / 2 if lie else 0; a = t / 2; b = .0022; cur = [(-a, -.006), (-a * .82, -.001), (-a * .35, .0016), (a * .35, .0016), (a * .82, -.001), (a, -.006)]; nn = [(-1, 0, .15), (-.6, 0, .8), (-.2, 0, 1), (.2, 0, 1), (.6, 0, .8), (1, 0, .15)]
                with k.having(finish="satin", tone=.92 + k.R.random() * .16):
                    for i in range(5): u0, u1 = i / 5, (i + 1) / 5; k.poly([(cur[i][0], y0, cur[i][1]), (cur[i + 1][0], y0, cur[i + 1][1]), (cur[i + 1][0], y0 + h, cur[i + 1][1]), (cur[i][0], y0 + h, cur[i][1])], [(X + 1 + u0 * (cw - 2), Y + ch - 1), (X + 1 + u1 * (cw - 2), Y + ch - 1), (X + 1 + u1 * (cw - 2), Y + 1), (X + 1 + u0 * (cw - 2), Y + 1)], "#FFFFFF", "art", [nn[i], nn[i + 1], nn[i + 1], nn[i]])
                    for s in (-1, 1):   # two covers
                        q = [(s * a, y0, -.006), (s * a, y0, -d), (s * a, y0 + h, -d), (s * a, y0 + h, -.006)]; q = q if s > 0 else q[::-1]
                        if cover is not None and s < 0: A = k.cell(f"cover{cover}"); k.poly(q, [A[2], A[3], A[0], A[1]] if False else [A[1], A[2], A[3], A[0]][::-1] if False else [(A[1] if p[2] > -.01 and p[1] < y0 + h / 2 else A[2] if p[2] > -.01 else A[0] if p[1] < y0 + h / 2 else A[3]) for p in q], "#FFFFFF", "art", (s, 0, 0))
                        else: k.poly(q, [(p[2] / .5, p[1] / .5) for p in q], c, "painted", (s, 0, 0))
                        k.poly([(s * a, y0 + h, -.004), (s * a, y0 + h, -d), (s * (a - b), y0 + h, -d), (s * (a - b), y0 + h, -.004)], [(0, 0), (.1, 0), (.1, .01), (0, .01)], c, "painted", (0, 1, 0), wear=.6)
                S = k._side("paper"); hh = y0 + h - .003; k.poly([(-a + b, hh, -.002), (a - b, hh, -.002), (a - b, hh, -d + .003), (-a + b, hh, -d + .003)], [(0, 0), (0, t / S), (d / S, t / S), (d / S, 0)], "#E9DFC8", "paper", (0, 1, 0))
                if lie:
                    k.poly([(a - b, y0 + h - .003, -d + .003), (a - b, y0 + .003, -d + .003), (-a + b, y0 + .003, -d + .003), (-a + b, y0 + h - .003, -d + .003)], [(0, t / S), (h / S, t / S), (h / S, 0), (0, 0)], "#E9DFC8", "paper", (0, 0, -1)); k.poly([(-a + b, y0 + .003, -d + .003), (a - b, y0 + .003, -d + .003), (a - b, y0 + .003, -.002), (-a + b, y0 + .003, -.002)], [(0, 0), (0, t / S), (d / S, t / S), (d / S, 0)], "#E9DFC8", "paper", (0, -1, 0))
    def books(k, x0, x1, y, z, h=.17, d=.13, seed=1, lean=True, only=None):
        """A row of books on a shelf from x0 to x1, backs at z (towards +z); the last one leans. h: the tallest."""
        r = random.Random(seed * 71 + 5); x = x0; last = -1
        while True:
            t = r.uniform(.013, .032); hh = h * r.uniform(.72, 1); left = x1 - x
            if left < t + (.05 if lean else .002): break
            s = r.choice(only) if only else r.randrange(20)
            if s == last: s = (s + 7) % 20
            last = s; k.book(x + t / 2, y, z - r.uniform(0, .010), t, hh, d * r.uniform(.86, 1), s); x += t + .0006
        if lean and x1 - x > .03: t = .018; hh = h * .84; a = min(.30, (x1 - x - t) / hh * .9); k.book(x + t / 2 + .002, y, z - .004, t, hh, d * .9, r.randrange(20), rz=0) if a < .05 else k.book(x + math.sin(a) * hh + t / 2 * math.cos(a), y + .002, z - .004, t, hh, d * .9, r.randrange(20), rz=a)
        return x
    def shade(k, x, y, z, r0, r1, h, color="#F1E2C4", seg=24, surf="linen", trim=None, open_=True):
        """A lamp shade of cloth (r0 below, r1 above): glows in the evening. Put k.light at its middle."""
        with k.having(finish="lamp", solid=False):
            k.lathe([(r0, 0), (r0 * .5 + r1 * .5 + .001, h * .5), (r1, h)], color, seg, x, y, z, surf, cap=False)
            with k.at(x, y, z): O = [(math.sin(2 * math.pi * i / seg), math.cos(2 * math.pi * i / seg)) for i in range(seg)]; [k.poly([(O[(i + 1) % seg][0] * r0 * .985, .001, O[(i + 1) % seg][1] * r0 * .985), (O[i][0] * r0 * .985, .001, O[i][1] * r0 * .985), (O[i][0] * r1 * .985, h, O[i][1] * r1 * .985), (O[(i + 1) % seg][0] * r1 * .985, h, O[(i + 1) % seg][1] * r1 * .985)], [(0, 0), (.1, 0), (.1, .3), (0, .3)], tone(color, 1.03), surf, [mul((O[(i + 1) % seg][0], 0, O[(i + 1) % seg][1]), -1), mul((O[i][0], 0, O[i][1]), -1), mul((O[i][0], 0, O[i][1]), -1), mul((O[(i + 1) % seg][0], 0, O[(i + 1) % seg][1]), -1)], ao=.9) for i in range(seg)]
        for yy, rr in ((0, r0), (h, r1)): k.ring(x, y + yy, z, rr, .0030, trim or tone(color, .82), seg=seg, tube=4, surf="linen")
    # ---------- plants ----------
    def leafblade(k, p, d, ln, w, color, bend=.5, fold=.25, n=4, up=(0, 1, 0), shape=0, back=None):
        """One real leaf that grows from p along d and bends down. fold: how much the halves rise from the middle rib. shape 0 pointed, 1 round, 2 sword."""
        d = norm(d); X = norm(cross(d, up)) if abs(dot(d, up)) < .97 else (1, 0, 0); q = p; dirn = d; C, L_, R_ = [], [], []
        for i in range(n + 1):
            t = i / n; wd = (math.sin(math.pi * min(1, t * .92 + .08)) ** (.75 if shape != 1 else .5) * (1 - .35 * t if shape == 0 else 1) if shape != 2 else (1 - t ** 3) * (.6 + .4 * math.sin(math.pi * min(1, t + .25)))) * w / 2 if i < n else 0; Z = norm(cross(X, dirn)); C.append(q); s = add(mul(X, wd), mul(Z, wd * fold)); L_.append(add(q, add(mul(X, -wd), mul(Z, wd * fold)))); R_.append(add(q, s)); dirn = norm(add(dirn, (0, -bend / n, 0))); q = add(q, mul(dirn, ln / n))
        with k.having(solid=False, finish="varnish" if shape == 1 else "satin", tone=.86 + k.R.random() * .28):
            for A, B in ((L_, C), (C, R_)):
                for i in range(n): f = [A[i], B[i], B[i + 1], A[i + 1]]; f = f if math.dist(f[2], f[3]) > 1e-6 else f[:3]; f = f if math.dist(f[0], f[1]) > 1e-6 else f[1:]; len(f) > 2 and k.poly(f, [(j * .3, j * .1) for j in range(len(f))], color, "painted", two=True)
    def pottery(k, x, y, z, r, h, color="#B9684A", surf="clay", rim=True, finish=None):
        """A flower pot with a rim and soil in it; returns the height of the soil."""
        with k.having(finish=finish or k.finish): k.lathe([(r * .68, 0), (r * .72, h * .02), (r * .92, h * .78)] + ([(r * .94, h * .79), (r * 1.02, h * .80), (r * 1.03, h * .97), (r, h), (r * .92, h), (r * .88, h * .9)] if rim else [(r, h * .97), (r * .98, h), (r * .92, h), (r * .88, h * .9)]), color, 22, x, y, z, surf, cap=False)
        k.disc(r * .9, SOIL, x, y + h * .90, z, 18, surf="clay"); return y + h * .90
    def rubberplant(k, x, y, z, h, leaves=17, color="#3F6B45", ln=.15, stems=3, spread=.10, shape=1):
        """A rubber plant or fig: a few stems with big shining leaves."""
        r = k.R; tops = []
        for s in range(stems): a = 2 * math.pi * s / stems + r.random(); hh = h * (.74 + .26 * r.random()); e = (x + math.cos(a) * spread, y + hh, z + math.sin(a) * spread); c = curve([(x + math.cos(a) * .012, y, z + math.sin(a) * .012), (x + math.cos(a) * spread * .3, y + hh * .5, z + math.sin(a) * spread * .3), e], 5); k.tube(c, [.0075, .006, .004], "#6E5B40", 6, "timber", keep=True); tops.append(c)
        for i in range(leaves): c = tops[i % stems]; t = .28 + .72 * ((i // stems) + .5) / math.ceil(leaves / stems); p = c[min(len(c) - 1, int(t * (len(c) - 1)))]; a = i * 2.4 + r.random() * .6; L = ln * (1.05 - .45 * t) * (.85 + .3 * r.random()); k.leafblade(p, (math.cos(a), .75 + .6 * t, math.sin(a)), L, L * .50, mixc(color, "#8FA95B", r.random() * .30 + (.25 if t > .85 else 0)), bend=1.1, shape=shape)
    def fernplant(k, x, y, z, ln=.16, n=13, name="fern", color="#FFFFFF", up=.9):
        """Bushy plant from drawn twigs of the leaf sheet: "fern", "ivy", "leafy", "grass0"."""
        for i in range(n): a = i * 2.4 + k.R.random() * .5; k.spray((x, y, z), (math.cos(a), up * (.6 + .9 * k.R.random()), math.sin(a)), ln * (.8 + .4 * k.R.random()), name, bend=-.55, wd=.8, ao=(.45, 1), color=color, segs=3, mid=(x, y + ln * .2, z))
    def trailing(k, x, y, z, ln=.30, n=5, color="#5E8453", out=(0, 0, 1), width=.08):
        """Stems with small leaves that hang over an edge."""
        for i in range(n):
            s = (i + .5) / n - .5; L = ln * (.55 + .5 * k.R.random()); p = [(x + s * width, y, z), add((x + s * width * 1.4, y + .012, z), mul(out, .035)), add((x + s * width * 1.8, y - L * .4, z), mul(out, .045)), add((x + s * width * 1.7 + .015 * math.sin(i * 5), y - L, z), mul(out, .040))]; c = curve(p, 5); k.tube(c, .0014, "#6E7F4A", 3, "painted", keep=True)
            for j, q in enumerate(c[2:]): sd = 1 if j % 2 else -1; k.leafblade(q, (sd * .8, .1, out[2] * .6 + .1), .032, .026, mixc(color, "#9DB56A", k.R.random() * .5), bend=.9, n=2, shape=1)
    # ---------- the shell of a room ----------
    def wallface(k, u0, u1, holes=(), color="wall", y0=0, y1=1.35, surf="plaster", z=0, reveal=.075, revealcolor=None):
        """A wall seen from inside (use k.on("+z", -1) for the back wall, k.on("+x", -1.2) for the left one, where x runs from z = 1 (-1) to z = -1 (1)).
        holes: [(x, y of the middle, w, h)]. Its shade comes from the shade picture, not from the points."""
        S = k._side(surf); us = sorted({u0, u1, *[h[0] - h[2] / 2 for h in holes], *[h[0] + h[2] / 2 for h in holes]}); vs = sorted({y0, y1, *[h[1] - h[3] / 2 for h in holes], *[h[1] + h[3] / 2 for h in holes]})
        with k.having(flat=1, ao=1, solid=False):
            for a, b in zip(us, us[1:]):
                for c, d in zip(vs, vs[1:]):
                    if any(abs((a + b) / 2 - h[0]) < h[2] / 2 and abs((c + d) / 2 - h[1]) < h[3] / 2 for h in holes): continue
                    k.poly([(a, c, z), (b, c, z), (b, d, z), (a, d, z)], [(a / S, c / S), (b / S, c / S), (b / S, d / S), (a / S, d / S)], color, surf, (0, 0, 1))
        for x, y, w, h in holes:
            X0, X1, Y0, Y1 = x - w / 2, x + w / 2, y - h / 2, y + h / 2; e = -reveal
            for q, n in (([(X0, Y0, z), (X0, Y1, z), (X0, Y1, e), (X0, Y0, e)], (1, 0, 0)), ([(X1, Y0, e), (X1, Y1, e), (X1, Y1, z), (X1, Y0, z)], (-1, 0, 0)), ([(X0, Y1, z), (X1, Y1, z), (X1, Y1, e), (X0, Y1, e)], (0, -1, 0)), ([(X0, Y0, e), (X1, Y0, e), (X1, Y0, z), (X0, Y0, z)], (0, 1, 0))): k.poly(q, [((p[0] + p[2]) / S, (p[1] + p[2]) / S) for p in q], revealcolor or color, surf, n)
    def skirting(k, u0, u1, h=.050, t=.012, color="#EFEADF", gaps=()):
        """A skirting board with a moulded top. gaps: [(from, to)] where a door is."""
        cuts = [u0] + [v for g in gaps for v in g] + [u1]; prof = [(t, 0), (t, h * .72), (t * .72, h * .80), (t * .72, h * .88), (t * .3, h), (0, h)]; S = k._side("painted")
        for a, b in zip(cuts[::2], cuts[1::2]):
            for (z0, y0), (z1, y1) in zip(prof, prof[1:]): n = norm((0, z0 - z1, y1 - y0)); k.poly([(a, y0, z0), (b, y0, z0), (b, y1, z1), (a, y1, z1)], [(a / S, y0 / S), (b / S, y0 / S), (b / S, y1 / S + .02), (a / S, y1 / S + .02)], color, "painted", n, wear=.3 if y0 > h * .6 else 0)
    def window(k, x, y, w, h, frame="#F1EDE3", view="view", bars=(2, 1), sill="#EFEADF", sillsurf="painted", reveal=.075, crop=(0, 0, 1, 1), frosted=False, sillout=.035, handle=True):
        """The window in a hole of k.wallface (same x, y, w, h): frame, casements, glass, sill and the view outside, which follows the hour of the day."""
        z = -reveal; t = .020; o = dict(surf="painted", b=.0030, wob=0, keep=True, z=z)
        with k.having(finish="satin"):
            for s in (-1, 1): k.plaque(x + s * (w - t) / 2, y, t, h, .030, frame, vert=True, **o); k.plaque(x, y + s * (h - t) / 2, w - 2 * t, t, .030, frame, vert=False, **o)
            iw, ih = w - 2 * t, h - 2 * t; n = bars[0]; c = .022
            for i in range(n):
                cx = x - iw / 2 + iw * (i + .5) / n; cw = iw / n
                for s in (-1, 1): k.plaque(cx + s * (cw - c) / 2, y, c, ih, .026, frame, vert=True, **dict(o, z=z + .010)); k.plaque(cx, y + s * (ih - c) / 2, cw - 2 * c, c, .026, frame, vert=False, **dict(o, z=z + .010))
                for q in range(1, bars[1]): k.plaque(cx, y - ih / 2 + ih * q / bars[1], cw - 2 * c, .011, .018, frame, vert=False, **dict(o, z=z + .014))
                k.pane_(cx, y, cw - 2 * c, ih - 2 * c, z + .020, "#F1F4F2" if frosted else "#DDE8E6")
            if handle: k.box(.010, .040, .006, CHROME, x + .012, y - .02, z + .036, b=.002); k.box(.008, .036, .007, CHROME, x + .012, y - .038, z + .042, b=.003)
        P, N = k.m.p((x, y, 0)), k.m.d((0, 0, 1)); k.lights.append(dict(kind="window", p=[round(v, 3) for v in P], n=[round(v) for v in N], w=round(w - .06, 3), h=round(h - .06, 3), power=0))   # the app lets the sun in here
        if sill: k.box(w + .06, .022, reveal + sillout - .012, sill, x, y - h / 2 - .016, (sillout - reveal - .012) / 2 + .014, b=.005, surf=sillsurf)
        with k.having(finish="sky", solid=False, ao=1): k.pic(x, y - h / 2 - .06, w + .24, h + .14, view, z - .055, crop=crop) if not frosted else k.pic(x, y - h / 2 - .06, w + .24, h + .14, "white", z - .055, color="#DCE8EC")
    def wallcaps(k, color="#E9E2D3", t=.08, h=1.35):
        """The cut edges of the two walls: top and front ends, like a fine architect's model."""
        S = k._side("plaster"); X0, Z0 = -1.2, -1.0; e = .004; P = [(X0 - t, h, 1.0), (X0, h, 1.0), (X0, h, Z0), (1.2, h, Z0), (1.2, h, Z0 - t), (X0 - t, h, Z0 - t)]; u = lambda p: (p[0] / S, -p[2] / S)
        for f in ([0, 1, 2, 5], [2, 3, 4, 5]): k.poly([P[i] for i in f], [u(P[i]) for i in f], color, "plaster", (0, 1, 0), ao=1)
        k.poly([(X0 - t, 0, 1.0), (X0, 0, 1.0), (X0, h, 1.0), (X0 - t, h, 1.0)], [(0, 0), (t / S, 0), (t / S, h / S), (0, h / S)], color, "plaster", (0, 0, 1), ao=[.8, .8, 1, 1]); k.poly([(1.2, 0, Z0), (1.2, 0, Z0 - t), (1.2, h, Z0 - t), (1.2, h, Z0)], [(0, 0), (t / S, 0), (t / S, h / S), (0, h / S)], color, "plaster", (1, 0, 0), ao=[.8, .8, 1, 1])
        k.slab(t)
    def slab(k, t=.08, color=DARKOAK, h=.085):
        """What carries the room: the cut edge of the floor and a beam below it, in front and on the right."""
        with k.having(ao=1, solid=False):
            for p, q, up in (((-1.2 - t, -.007, 1.006), (1.212, -.007, 1.006), (0, 0, 1)), ((1.206, -.007, 1.0), (1.206, -.007, -1.0 - t), (1, 0, 0))): k.bar(p, q, .014, .012, "floor*.62", "timber", up, .002, 0, 9, "-z", False)
        with k.having(ao=None, solid=False): k.box(2.4 + t + .012, h, .07, color, -t / 2 + .006, -.014 - h, .977, b=.006, surf="timber", wob=0, seg=9); k.box(.07, h, 1.94 + t, color, 1.177, -.014 - h, -.028 - t / 2, b=.006, surf="timber", wob=0, seg=9)
    def tiles(k, u0, u1, y0, y1, color="#EDEBE4", z=0, size=.075, border=None, edge=True, t=.006):
        """Wall tiles on a face, starting on a joint. border: colour of the top row."""
        S = k._side("walltile"); o = S / 8; rows = max(1, round((y1 - y0) / size)); sc = size / o; bh = (y1 - y0) / rows
        with k.having(flat=1, ao=1, solid=False):
            for a, b, c in [(0, rows - (1 if border else 0), color)] + ([(rows - 1, rows, border)] if border else []): k.poly([(u0, y0 + a * bh, z + t), (u1, y0 + a * bh, z + t), (u1, y0 + b * bh, z + t), (u0, y0 + b * bh, z + t)], [(0, a / 8), ((u1 - u0) / size / 8, a / 8), ((u1 - u0) / size / 8, b / 8), (0, b / 8)], c, "walltile", (0, 0, 1))
        if edge: k.plaque((u0 + u1) / 2, y1 + .004, u1 - u0, .010, t + .003, border or color, z=z, b=.003, wob=0, slim=True)

# ---------- the list of pieces ----------
PIECES = {}
def piece(id, room, at=(0, 0, 0, 0), flat=False, on=None, seed=None, walls=True, reach=.42, garden=None):
    """@piece("sofa", "wohnzimmer", at=(x, y, z, ry))   def sofa(k): ...     (k: Room; draw round (0, 0, 0), front = +z)
    at: the place in the room, exactly as in the README. flat: lies on the floor or hangs flat on the wall and gets the shade of the others (rug, picture).
    on: height of the table it stands on (soft shade under it). walls=False: nothing is darkened by the back and left wall."""
    def reg(fn): PIECES[id] = dict(id=id, room=room, at=at, flat=flat, on=on, seed=seed or sum(map(ord, id)) % 97 + 1, walls=walls, reach=reach, set="garden" if (garden if garden is not None else room == "garten") else "inside", fn=fn, shell=False); return fn
    return reg
def shell(room, seed=3):
    """@shell("wohnzimmer")   def make(k): ...    walls, window, skirting; everything that belongs to the house. The floor comes from the app."""
    def reg(fn): PIECES["shell-" + room] = dict(id="shell-" + room, room=room, at=(0, 0, 0, 0), flat=False, on=None, seed=seed, walls=True, reach=.42, set="garden" if room == "garten" else "inside", fn=fn, shell=True); return fn
    return reg
