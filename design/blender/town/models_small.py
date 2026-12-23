"""Group "small": the fields (four growth stages each), fruit trees, bushes, flower beds, berries, mushrooms, fountain, maypole, signs, gate,
reeds, stones, signpost and bridge. They stand in large numbers, so every card and corner is counted.
Fields: level = stage + 1 (1 bare soil ... 4 ripe). pilzstelle, beerenstrauch: level = ripe + 1. tor: level 1 shut, 2 open."""
import random
from registry import asset
from kit import *
import layout
from models_trees import broadleaf, pathway
from models_core import pretzel

# ---------- helpers ----------
def smooth(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
def tint(c, f): return f"{c}*{round(f * 20) / 20:.2f}"
def stand(k, name, x, z, w, h, ry, lean=(0, 0), color="#FFFFFF", y=0, segs=None, ao=(.42, 1), crop=(0, 0, 1, 1), wind=(0, .6), up=1.1, spread=.55):
    """One standing picture of a plant, bent over towards lean (x, z in parts of its height); lit as part of a soft mass."""
    c = k.cell(name, *crop); n = segs or (2 if k.near else 1); X = (math.cos(ry), 0, -math.sin(ry)); F = (math.sin(ry), 0, math.cos(ry)); hw = w / 2
    for i in range(n):
        T_ = (i / n, i / n, (i + 1) / n, (i + 1) / n); S_ = (-1, 1, 1, -1); P = []; U = []; N = []
        for s, t in zip(S_, T_): P.append((x + X[0] * s * hw + lean[0] * h * t * t, y + h * t * (1 - .35 * (lean[0] ** 2 + lean[1] ** 2) * t), z + X[2] * s * hw + lean[1] * h * t * t)); U.append((c[0][0] + (c[1][0] - c[0][0]) * (s + 1) / 2, c[0][1] + (c[3][1] - c[0][1]) * t)); N.append((X[0] * s * spread + F[0] * .2 + lean[0] * .5, up, X[2] * s * spread + F[2] * .2 + lean[1] * .5))
        k.poly(P, U, color, "leaf", N, ao=[ao[0] + (ao[1] - ao[0]) * t ** .8 for t in T_], wind=[wind[0] + (wind[1] - wind[0]) * t for t in T_])
# single leaves in the sheet: cell, foot of the leaf, tip, half its width (pixels in the cell, y down)
LEAF = {"broad": ("linden", (159, 360), (158, 281), 30), "light": ("linden", (305, 101), (316, 40), 24), "dark": ("beech1", (342, 379), (340, 290), 28), "lime": ("beech1", (222, 426), (241, 346), 23), "sun": ("sunflower", (102, 437), (27, 429), 25), "kohl": ("cabbage", (163, 186), (228, 184), 22), "kohl2": ("cabbage", (96, 172), (31, 171), 23), "kohl3": ("cabbage", (150, 200), (243, 200), 30), "fanl": ("cabbage", (100, 176), (12, 180), 64), "fanr": ("cabbage", (156, 176), (253, 182), 64), "frond": ("fern", (131, 236), (153, 58), 22)}
OVAL = {2: (0, 1, 0), 3: (0, .95, .72, 0), 4: (0, .88, 1, .66, 0)}
def leaf3(k, p, d, ln, wd, pic="broad", bend=.35, fold=.25, color="#FFFFFF", ao=(.6, 1), wind=(0, .3), n=3, shape=None, mid=None, roll=0, frill=0):
    """One leaf as a bent, folded shape of its own: from p along d, falling over by `bend`."""
    if k.lod and not (shape and shape[-1] >= .99): n = 2; shape = None
    elif k.lod: n = 1; shape = (1, 1)
    cell, a, b, hw = LEAF[pic]; ox, oy = layout.L[cell][:2]; a, b = (ox + a[0], oy + a[1]), (ox + b[0], oy + b[1]); g = (b[0] - a[0], b[1] - a[1]); l = math.hypot(*g); q = (-g[1] / l * hw, g[0] / l * hw)
    d = norm(d); ref = (0, 1, 0) if abs(d[1]) < .95 else (1, 0, 0); X = norm(cross(d, ref)); Z = cross(X, d); c, s = math.cos(roll), math.sin(roll); X, Z = add(mul(X, c), mul(Z, s)), add(mul(X, -s), mul(Z, c)); sh = shape or OVAL[n]
    rib = lambda t: add(p, add(mul(d, ln * t * (1 - .25 * bend * t)), (0, -bend * ln * t * t, 0))); w = lambda t, i: wd * .5 * sh[i]
    def at(t, sd, i):
        wv = 1 + (frill * math.sin(i * 2.1 + sd * 1.3 + p[0] * 40) if frill else 0); P = add(rib(t), add(mul(X, sd * w(t, i) * wv), mul(Z, fold * w(t, i) * abs(sd) + (frill * wd * .35 * math.sin(i * 3.3 + sd) if frill else 0)))); m = add(Z, add(mul(X, -sd * fold), mul(d, bend * t))); m = m if m[1] >= 0 or mid else mul(m, -1)
        if mid: m = add(mul(m, .4), norm(sub(P, mid)))
        return P, (a[0] + g[0] * t + q[0] * sd * sh[i] * .96, a[1] + g[1] * t + q[1] * sd * sh[i] * .96), m, ao[0] + (ao[1] - ao[0]) * t, wind[0] + (wind[1] - wind[0]) * t
    for i in range(n):
        for sd in (-1, 1):
            V = [at(i / n, 0, i), at(i / n, sd, i), at((i + 1) / n, sd, i + 1), at((i + 1) / n, 0, i + 1)]
            if sh[i] == 0: V.pop(1)
            elif sh[i + 1] == 0: V.pop(2)
            k.poly([v[0] for v in V], [v[1] for v in V], color, "leaf", [v[2] for v in V], ao=[v[3] for v in V], wind=[v[4] for v in V])
def field(k, h, x0, x1, z0, z1, nx, nz, surf, color="#FFFFFF", ao=None, scale=1.0, turn=False):
    """A soft sheet over the ground (soil, straw, canopies): h(x, z) gives its height. nx, nz: divisions, or the lists of places."""
    S = LAYERS[surf]["size"] / scale; xs = nx if isinstance(nx, list) else [x0 + (x1 - x0) * i / nx for i in range(nx + 1)]; zs = nz if isinstance(nz, list) else [z0 + (z1 - z0) * i / nz for i in range(nz + 1)]; e = .02
    N = lambda x, z: norm(((h(x - e, z) - h(x + e, z)) / (2 * e), 1, (h(x, z - e) - h(x, z + e)) / (2 * e))); Y = {(x, z): (h(x, z), N(x, z)) for x in xs for z in zs}
    def uv(x, z, m): return (z / S, x / S) if turn and m[1] > .5 else (x / S, -z / S) if m[1] >= max(abs(m[0]), abs(m[2])) * .8 else (z / S, Y[x, z][0] / S) if abs(m[0]) > abs(m[2]) else (x / S, Y[x, z][0] / S)
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(zs, zs[1:]): q = [(a, d), (b, d), (b, c), (a, c)]; m = norm(cross(sub((b, Y[b, c][0], c), (a, Y[a, d][0], d)), sub((a, Y[a, c][0], c), (b, Y[b, d][0], d)))); k.poly([(x, Y[x, z][0], z) for x, z in q], [uv(x, z, m) for x, z in q], color, surf, [Y[x, z][1] for x, z in q], ao=[ao(x, z) for x, z in q] if ao else None)

def fern(k, x, z, s, r, y=0, n=10, color="#E4F2B4", tone=(.95, 1.35)):
    """A fern: narrow feathers rise from the heart and fall over in an arch, short ones inside."""
    a0 = r.uniform(0, 6); n = n if k.near else 6 if k.lod == 1 else 3; fat = (.205, .27, .42)[k.lod]
    for i in range(n): a = a0 + 2.39996 * i + r.uniform(-.2, .2); ins = i % 3 == 0; up = 2.6 if ins else r.uniform(1.0, 1.5); ln = (.20 if ins else .27) * s * r.uniform(.85, 1.12); leaf3(k, (x + math.sin(a) * .008, y, z + math.cos(a) * .008), (math.sin(a), up, math.cos(a)), ln, ln * fat, "frond", .62 if ins else .92, .30, tint(color, r.uniform(*tone)), (.40, 1), (0, .35), 3, (.40, 1, .72, .10))

def bead(k, p, r, color, surf="painted"):
    """A berry: 15 triangles, round enough from one metre."""
    n = 5; R_ = [(0, -1), (.86, -.5), (.90, .45), (0, 1)]; o = p[0] * 90
    for (a, b), (c, d) in zip(R_[:-1], R_[1:]):
        for i in range(n):
            q = [(a, b, i), (a, b, i + 1), (c, d, i + 1), (c, d, i)]
            if a == 0: q.pop(0)
            if c == 0: q.pop(2)
            V = [(s * math.sin(6.2832 * j / n + o), h, s * math.cos(6.2832 * j / n + o)) for s, h, j in q]; k.poly([add(p, mul(v, r)) for v in V], [(v[0] * .1, v[1] * .1) for v in V], color, surf, V)

def clods(k, h, n, seed):
    """Crumbs of earth that the rake has left."""
    if not k.near: return
    r = random.Random(seed * 5 + 2)
    for i in range(n): x, z, q = r.uniform(-.84, .84), r.uniform(-.86, .66), r.uniform(.010, .024); k.ball(q, "#FFF0DC*1.10", x, h(x, z) + q * .15, z, sx=1.25, sy=.75, seg=5, surf="soil", rough=.5, seed=i + seed)

def crag(k, x, y, z, w, h, d, seed, n, cuts, color="#FFFFFF", rough=.07, strata=.035, power=2.7, sink=.14, moss=1.7, angle=36, tilt=.25):
    """A stone that has split: a blocky body, flat broken faces with crisp edges, layers, chips. cuts: [(direction), distance] or a number of random ones."""
    r = random.Random(seed * 13 + 1); n = n if k.near else max(2, round(n * .45)) if k.lod == 1 else 2; V, F = {}, []
    if isinstance(cuts, int): cuts = [((r.uniform(-1, 1), r.uniform(-.15, .9), r.uniform(-1, 1)), r.uniform(.66, .88)) for _ in range(cuts)]
    cuts = [(norm(c), e) for c, e in cuts]
    def vid(ax, sg, i, j): c = [0, 0, 0]; c[ax] = sg; c[(ax + 1) % 3] = 2 * i / n - 1; c[(ax + 2) % 3] = 2 * j / n - 1; return tuple(round(q, 5) for q in c)
    for ax in range(3):
        for sg in (-1, 1):
            for i in range(n):
                for j in range(n):
                    f = [vid(ax, sg, i, j), vid(ax, sg, i + 1, j), vid(ax, sg, i + 1, j + 1), vid(ax, sg, i, j + 1)]; [V.setdefault(q, len(V)) for q in f]; F.append([V[q] for q in (f if sg > 0 else f[::-1])])
    P = []
    for q in V:
        u = norm(tuple(math.tan(c * .72) for c in q)); v = mul(u, 1 / sum(abs(c) ** power for c in u) ** (1 / power))
        for c, e in cuts:
            t = dot(v, c) - e; v = sub(v, mul(c, t)) if t > 0 else v
        la = (v[1] + tilt * v[0]) * 5.2 + seed; la = la - math.floor(la); s = 1 + strata * (1 - la * 2) + rough * noise3(v[0] * 1.9 + seed, v[1] * 1.9, v[2] * 1.9, seed) + rough * .5 * noise3(v[0] * 5, v[1] * 5, v[2] * 5, seed + 3); P.append((x + v[0] * s * w / 2, y + (v[1] * (1 + rough * .5 * noise3(v[0] * 3, seed, v[2] * 3, 1)) * .5 + .5 - sink) * h, z + v[2] * s * d / 2))
    with k.having(moss=moss): k.mesh(P, F, color, "rock", angle if k.near else 50, 1.0)

def gourd(k, x, y, z, r0, color="#BF6418", tilt=0, ry=0, seed=0, rows=(.12, .34, .62, .90), squash=1):
    """A pumpkin: deep ribs (each with its own shading), sunk at the stalk, never quite round, lying in its own weight."""
    with k.at(x, y, z, ry=ry, rz=tilt), k.having(moss=.15, dirt=.8):
        nr = (8 + seed % 3, 6, 5)[k.lod]; m = nr * 2 if not k.far else 5; rows = rows if k.near else (.12, .45, .72, .93) if k.lod == 1 else (.12, .5, .9); sq = .66 + .20 * rnd(seed); lob = [1 + .07 * (rnd(seed * 3 + i) - .5) for i in range(nr)]; dep = .15 if not k.far else 0
        def at(t, j, side):
            t *= math.pi; a = 6.2832 * j / m; valley = j % 2 == 1 and not k.far; q = math.sin(t) ** .82 * ((1 - dep * math.sin(t) ** .5) if valley else lob[(j // 2) % nr] if not k.far else 1) * (1 + .06 * math.sin(a + seed)); up = max(0, -math.cos(t)); yy = r0 * sq * (1 - math.cos(t) * (1 - .30 * up * (1 - math.sin(t)) ** 1.2)) * (1 + .04 * math.sin(a * 2 + seed)); b = a + (.85 * side if valley else 0); n = norm((math.sin(b) * math.sin(t), -math.cos(t) * .9 + .15, math.cos(b) * math.sin(t))); return (math.sin(a) * q * r0, yy, math.cos(a) * q * r0 * squash), n, (j / m * 2.2, t * r0 * 1.6), (.48 if valley else 1) * (.45 + .55 * smooth(t / 1.3))
        for t0, t1 in zip(rows, rows[1:]):
            for j in range(m): sd = 1 if j % 2 == 0 else -1; q = [at(t0, j, sd), at(t0, j + 1, sd), at(t1, j + 1, sd), at(t1, j, sd)]; k.poly([p[0] for p in q], [p[2] for p in q], color, "painted", [p[1] for p in q], ao=[p[3] for p in q])
        c = (0, r0 * sq * 1.72, 0)
        for j in range(m): sd = 1 if j % 2 == 0 else -1; a, b = at(rows[-1], j, sd), at(rows[-1], j + 1, sd); k.poly([a[0], b[0], c], [a[2], b[2], (0, 0)], color, "painted", [a[1], b[1], (0, 1, 0)], ao=[a[3], b[3], .5])
        if not k.far: k.tube([(0, r0 * sq * 1.66, 0), (.004, r0 * sq * 1.95, .002), (r0 * .10, r0 * sq * 2.20, .01), (r0 * .30, r0 * sq * 2.30, .012)], [r0 * .21, r0 * .11, r0 * .085, r0 * .11], "#7D7C4C", 5, "timber", keep=True)

PAD = ((-150, .50), (-122, .82), (-100, .84), (-83, .72), (-66, .92), (-46, .94), (-29, .82), (-10, 1.0), (10, 1.0), (29, .82), (46, .94), (66, .92), (83, .72), (100, .84), (122, .82), (150, .50))

def pad(k, p, a, s, r, color, nod=0.0):
    """A pumpkin leaf: broad, with five blunt lobes and a notch where the stalk sits, wavy, hanging a little. a: where it points."""
    O = PAD if k.near else PAD[1::2] if k.lod == 1 else ((-150, .72), (-95, .95), (-35, .95), (35, .95), (95, .95), (150, .72)); F = norm((math.sin(a), nod, math.cos(a))); X = (math.cos(a), 0, -math.sin(a)); N = norm(cross(F, X)); N = N if N[1] > 0 else mul(N, -1); cell, u0, u1, hw = LEAF["sun"]; ox, oy = layout.L[cell][:2]; ph = r.uniform(0, 6); pts, uv, nn, ao = [], [], [], []
    for i, (t, R) in enumerate(O):
        t = math.radians(t); q = R * s * r.uniform(.94, 1.06); f, c = math.cos(t), math.sin(t); hh = s * (.10 * math.sin(t * 2 + ph) + (.07 if R < .83 else -.05) - .20 * max(0, f) * R); pts.append(add(p, add(add(mul(F, f * q), mul(X, c * q)), mul(N, hh)))); T_ = (f * R + .62) / 1.62; T_ = .06 + .88 * T_; W = min(1, 3.4 * T_ * (1 - T_) + .18); uv.append((ox + u0[0] + (u1[0] - u0[0]) * T_, oy + u0[1] + (u1[1] - u0[1]) * T_ + c * R * hw * .92 * W)); nn.append(norm(add(N, add(mul(F, f * .45), mul(X, c * .45))))); ao.append(1 if R > .7 else .7)
    T_ = .06 + .88 * .62 / 1.62; c = (ox + u0[0] + (u1[0] - u0[0]) * T_, oy + u0[1] + (u1[1] - u0[1]) * T_); m = add(p, mul(N, -s * .06))
    if k.far: k.poly(pts, uv, color, "leaf", nn, ao=1, wind=.1); return
    for i in range(len(pts) - 1): k.poly([m, pts[i], pts[i + 1]], [c, uv[i], uv[i + 1]], color, "leaf", [N, nn[i], nn[i + 1]], ao=[.62, ao[i], ao[i + 1]], wind=[.05, .2, .2])

def cabbage(k, x, y, z, s, r, n=4, core="#8FAE72"):
    """The head: leaves with pale ribs folded tightly round each other, the outer ones curling away at the rim."""
    k.ball(s * .93, core, x, y, z, sy=.90, seg=5, surf="painted", keep=True); a0 = r.uniform(0, 6); tn = ("#D3EBD0", "#E3F5CF", "#EDF9CC", "#F3FBCB")
    if not k.near: n = 2
    for i in range(n):
        a = a0 + i * 2.2; sd = i % 2; cell, u0, u1, hw = LEAF[("fanl", "fanr")[sd]]; ox, oy = layout.L[cell][:2]; S, C = math.sin(a), math.cos(a); X = (C, 0, -S); g = (u1[0] - u0[0], u1[1] - u0[1]); wv = r.uniform(0, 6); c = tint(tn[i % 4], r.uniform(.98, 1.12)); nv, nu = (3, 2) if k.near else (2, 1)
        def at(u, v):
            psi = math.radians(112 - 134 * v); lam = u * math.radians((52, 62, 46)[i % 3]) * (1 - .28 * v); m = (S * math.sin(psi), math.cos(psi), C * math.sin(psi)); q = add(mul(m, math.cos(lam)), mul(X, math.sin(lam))); R = s * (1.0 + .022 * i + (.10 * abs(u) ** 2 * v + .05 * max(0, v - .6) * 2 + .03 * math.sin(v * 7 + u * 4 + wv)) * (1 if k.near else 0)); return (x + q[0] * R, y + q[1] * R * .92, z + q[2] * R), (ox + u0[0] + g[0] * (.04 + .92 * v), oy + u0[1] + g[1] * v + u * hw * .72), norm(add(q, (0, .15, 0))), (.50 + .5 * smooth(v * 1.6)) * (1 - .10 * abs(u) * (v < .5)), .06
        U = [-1 + 2 * i_ / nu for i_ in range(nu + 1)] if nu > 1 else [-1, 1]
        for v0, v1 in ((j / nv, (j + 1) / nv) for j in range(nv)):
            for ua, ub in zip(U, U[1:]): q = [at(ua, v0), at(ub, v0), at(ub, v1), at(ua, v1)]; k.poly([p[0] for p in q], [p[1] for p in q], c, "leaf", [p[2] for p in q], ao=[p[3] for p in q], wind=[p[4] for p in q])

def lettuce(k, x, y, z, s, r, red, big=True):
    """Green or red-brown lettuce: the red one is dark outside, bronze between, green in the heart."""
    if not red: rosette(k, x, y, z, s, ((5, .86, 1.0), (4, .52, .86), (3, .22, .66)) if big else ((3, .72, 1.0), (2, .25, .7)), r, GREEN, (1.0, 1.25), .50, frill=.13); return
    rosette(k, x, y, z, s, ((5, .74, 1.0),) if big else ((3, .62, 1.0),), r, RED, (1.05, 1.35), .38, frill=.13); rosette(k, x, y + s * .06, z, s, ((4, .46, .92),) if big else ((2, .25, .8),), r, BRONZE, (1.0, 1.25), .40, frill=.13)
    if big: rosette(k, x, y + s * .12, z, s, ((3, .20, .56),), r, "#F4E08C", (1.0, 1.15), .3)

def cratefill(k, x, z, w, d, y, ry, n, thing):
    """Fruit that really lies in the crate: a full layer and a few on top. thing(x, y, z, i)."""
    with k.at(x, 0, z, ry=ry):
        a, b = n
        up = lambda u, v: y + .020 * (1 - (2 * u) ** 2) * (1 - (2 * v) ** 2)
        for i in range(a * b): thing((-.5 + (i % a + .5) / a) * w + .003 * math.sin(i * 5), up(-.5 + (i % a + .5) / a, -.5 + (i // a + .5) / b) + .004 * math.sin(i * 3), (-.5 + (i // a + .5) / b) * d, i)
        for i in range(max(2, a * b // 3)): thing((-.33 + .66 * ((i + .5) / max(2, a * b // 3))) * w, y + .034, (-.28 + .56 * rnd(i + b + 9)) * d, i + a * b)

SHOOT = (.26, .69, .72, .925)      # the leafy tip of the drawn tomato plant, without fruit

def stump(k, cx, cz, r0, h, seed):
    """A felled tree: roots that grip the ground, torn bark, year rings and a crack in the cut."""
    n = (20, 9, 6)[k.lod]; T_ = (0, .16, .42, .78, 1) if k.near else (0, .4, 1) if k.lod == 1 else (0, 1); A = [6.2832 * i / n for i in range(n)]; root = lambda a: max(0, math.cos(2.5 * a + seed) * math.cos(2.5 * a + seed)) ** 2
    H_ = lambda a: h * (1 + .10 * math.sin(a + 1.2) + .07 * noise3(math.sin(a) * 3, 1, math.cos(a) * 3, seed)); rad = lambda a, t: r0 * (1 + .07 * noise3(math.sin(a) * 2.4, t, math.cos(a) * 2.4, seed) + .05 * math.sin(a * 2)) + (.105 * root(a) + .02) * (1 - t) ** 2.6; V = [(cx + math.sin(a) * rad(a, t), -.012 + (H_(a) + .012) * t, cz + math.cos(a) * rad(a, t)) for t in T_ for a in A]; F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(len(T_) - 1) for j in range(n)]
    with k.having(moss=1.9, dirt=.6): k.mesh(V, F, "#F2E6D4*1.15", "bark", 70)
    P = lambda a, f, d=0: (cx + math.sin(a) * rad(a, 1) * f, H_(a) * f + h * (1 - f) - d, cz + math.cos(a) * rad(a, 1) * f); rings = ((1, .90, "#7A6248", .8), (.90, .62, "#BFA277", 1), (.62, .34, "#A98A60", 1), (.34, .10, "#B4966B", 1)) if k.near else ((1, .1, "#B4966B", 1),)
    for f0, f1, col, ao in rings:
        for i in range(n): a, b = A[i], A[i] + 6.2832 / n; k.poly([P(a, f0), P(b, f0), P(b, f1), P(a, f1)], [(a * .22, f0 * .5), (b * .22, f0 * .5), (b * .22, f1 * .5), (a * .22, f1 * .5)], col, "timber", (0, 1, 0), wear=.3 if f0 == 1 else 0, ao=ao)
    k.poly([P(a, .10) for a in A[::2 if n > 6 else 1]], [(math.sin(a) * .03, math.cos(a) * .03) for a in A[::2 if n > 6 else 1]], "#8E6E48", "timber", (0, 1, 0), ao=.9)
    if k.near:
        for a, w, l in ((.9, .045, .86), (3.3, .035, .55), (5.0, .03, .7)): k.poly([add(P(a, .05), (0, .0015, 0)), add(P(a - w, l), (0, .0015, 0)), add(P(a + w, l), (0, .0015, 0))], [(0, 0), (.02, 0), (.02, .02)], "#4A3524", "timber", (0, 1, 0), ao=.5)

def straws(k, h, places, seed, ln=(.10, .17), color="#FFF2D6*1.12"):
    """Loose stalks that lie flat where they fell, a few together."""
    if not k.near: return
    r = random.Random(seed); u0 = [.08, .30, .52, .74]
    for x, z in places:
        a = r.uniform(0, 3.14); l, w = r.uniform(*ln) / 2, r.uniform(.012, .022) / 2; D, X = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a)); u = r.choice(u0); q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; P = [(x + X[0] * i * w + D[0] * j * l, z + X[1] * i * w + D[1] * j * l) for i, j in q]; lift = r.uniform(.006, .022); k.poly([(X_, h(X_, Z_) + (.007 if j < 0 else lift), Z_) for (X_, Z_), (i, j) in zip(P, q)], k.cell("wheat", u, .0, u + .16, .30), tint(color, r.uniform(.85, 1.15)), "leaf", (0, 1, 0), ao=1, wind=0)

# ---------- fields ----------
FX, FZ0, FZ1 = .93, -.94, .74      # the soil; in front of it is a strip of grass for the label, tools and the harvest
def soil(k, rows=5, hump=.045, sharp=1.0, seed=1, rough=.008, extra=None, nz=8):
    """Dug earth in ridges that run away from the viewer, crumbling into the grass at the edge. Returns the places of the ridges and the height."""
    pitch = 2 * (FX - .09) / rows; R_ = [-FX + .09 + pitch * (i + .5) for i in range(rows)]; zc, hz, rc = (FZ0 + FZ1) / 2, (FZ1 - FZ0) / 2, .17
    def edge(x, z): dx, dz = abs(x) - FX + rc, abs(z - zc) - hz + rc; return rc - math.hypot(max(dx, 0), max(dz, 0)) - min(max(dx, dz), 0) + .026 * noise3(x * 2.4, 0, z * 2.4, seed) + .010 * noise3(x * 6, 4, z * 6, seed)
    def h(x, z):
        t = (x - R_[0]) / pitch; c = .5 + .5 * math.cos(2 * math.pi * t); y = .008 + hump * c ** sharp * (1 + .25 * noise3(x * 3, 1, z * 4, seed + 2)) + rough * noise3(x * 9, 2, z * 9, seed + 4) + (extra(x, z) if extra else 0); return -.022 + (y + .022) * smooth((edge(x, z) + .015) / .10)
    if k.far: field(k, lambda x, z: .012, -.88, .88, -.89, .69, 1, 1, "soil", ao=lambda x, z: .8); return R_, h
    div = (4 if rows < 7 else 2) if k.near else (2 if rows < 7 else 1); xs = [-FX - .03, -FX + .03] + [R_[0] - pitch / 2 + pitch * i / div for i in range(rows * div + 1)] + [FX - .03, FX + .03]; xs = sorted(set(round(x, 4) for x in xs)); n = nz if k.near else 2; zs = [FZ0 - .03, FZ0 + .05] + [FZ0 + .05 + (FZ1 - FZ0 - .10) * i / n for i in range(1, n)] + [FZ1 - .05, FZ1 + .03]
    with k.having(moss=.35, dirt=.4): field(k, h, 0, 0, 0, 0, xs, zs, "soil")
    with k.level(1, 1): clods(k, h, 17, seed)
    with k.level(2, 2): clods(k, h, 9, seed)
    return R_, h
def fringe(k, seed, n=24, h=.11, kinds=("grass0", "grass1", "grass0", "grass2"), front=True):
    """Grass that grows into the field from all sides: no straight edge is left."""
    if k.far: return
    r = random.Random(seed * 31); n = round(n * 1.5) if k.near else n // 2; L = [(2 * FX, 0), (FZ1 - FZ0, 1), (2 * FX, 2), (FZ1 - FZ0, 3)]; T_ = sum(l for l, _ in L)
    for i in range(n):
        s = T_ * (i + r.uniform(.1, .9)) / n; g = 0
        while s > L[g][0]: s -= L[g][0]; g += 1
        c = min(s, L[g][0] - s); o = r.uniform(-.03, .03) - .07 * max(0, 1 - c / .16) ** 2; x, z = {0: (-FX + s, FZ1 + o), 1: (FX + o, FZ1 - s), 2: (FX - s, FZ0 - o), 3: (-FX - o, FZ0 + s)}[g]; hh = h * r.uniform(.40, .95) * (1.6 if r.random() < .20 else 1)
        for j in range((3 if r.random() < .3 else 2 if r.random() < .7 else 1) if k.near else 1): stand(k, kinds[int(r.random() * len(kinds))], x + r.uniform(-.07, .07), z + r.uniform(-.02, .02), hh * 1.5 * (1 if k.near else 1.4), hh, r.uniform(0, 3.1), (r.uniform(-.25, .25), r.uniform(-.25, .25)), tint("#FFF4B4", r.uniform(.95, 1.25)), segs=1, wind=(0, .35), ao=(.55, 1))
PICT = {"weizen": ("wheat", (.02, .62, .98, 1)), "hafer": ("oats", (0, .45, 1, .97)), "mais": ("corn", (.22, .34, .80, .66)), "sonnenblume": ("sunflower", (.13, .70, .55, .91)), "erdbeere": ("berry", (.45, .12, 1, .62)), "kohl": ("cabbage", (.02, .02, .98, .70)), "karotte": "fill:karotte", "tomate": "fill:tomate", "salat": "fill:salat", "kartoffel": "fill:kartoffel"}
def label(k, crop, x=.78, z=.86, ry=-.12):
    """The gardener's label: a split stake with a board that can be read from the path: the plant and its German name."""
    if k.far: return
    with k.at(x, 0, z, ry=ry, rz=.03):
        k.bar((0, -.02, -.014), (0, .333, -.050), .032, .018, "#8D7B63", "timber", (0, 0, 1), .004, keep=True); w, hb = .272, .212
        with k.at(0, .135, 0, rx=-.12):
            k.box(w, hb, .016, "#A58D6C", 0, 0, 0, b=.005, surf="timber", keep=True, wob=0); named = "crop:" + crop in layout.B; pw = w - .026; sh = pw * 32 / 88; y0 = .010 + (sh + .003 if named else 0); ph = hb - .010 - y0; g0 = .0088
            k.poly([(-pw / 2, y0, g0), (pw / 2, y0, g0), (pw / 2, y0 + ph, g0), (-pw / 2, y0 + ph, g0)], k.cell("white", .3, .3, .7, .7), "#E9DFC4" if crop not in ("weizen", "hafer") else "#71805C", "art", (0, 0, 1)); q = PICT.get(crop); m = g0 + .002
            if crop == "kuerbis": gourd(k, 0, y0 + .010, .002, .046, "#BF6418", 0, .2, 4, rows=(.2, .5, .8), squash=.42)
            elif isinstance(q, str): f = min(pw - .02, ph * 1.55); k.poly([(-f / 2, y0 + .006, m), (f / 2, y0 + .006, m), (f / 2, y0 + ph - .006, m), (-f / 2, y0 + ph - .006, m)], k.cell(q, 0, 0, .62, .40), "#FFFFFF", "art", (0, 0, 1))
            else:
                n, c = q; _, _, cw, ch = layout.L[n]; f = (ph - .008) * (c[2] - c[0]) * cw / ((c[3] - c[1]) * ch); g = min(1, pw / f); f *= g; hh = (ph - .008) * g; k.poly([(-f / 2, y0 + .004, m), (f / 2, y0 + .004, m), (f / 2, y0 + .004 + hh, m), (-f / 2, y0 + .004 + hh, m)], k.cell(n, *c), "#FFFFFF", "leaf", (0, .3, 1), ao=1, wind=0)
            if named: k.poly([(-pw / 2, .010, g0), (pw / 2, .010, g0), (pw / 2, .010 + sh, g0), (-pw / 2, .010 + sh, g0)], k.cell("crop:" + crop), "#FFFFFF", "art", (0, 0, 1))
    k.tufts([(x + .02, z + .01), (x - .06, z)], h=.08)
def spade(k, x, z, ry=0, lean=.10, fork=False):
    """A spade (or digging fork) stuck into the earth: ash handle with a grip, forged blade."""
    if k.far: return
    with k.at(x, 0, z, ry=ry, rx=-lean, rz=lean * .6):
        k.tube([(0, .10, 0), (0, .24, .004), (0, .40, .0)], [.0085, .0075, .0075], "#A88256", 6, "timber", keep=True); k.bar((-.034, .405, 0), (.034, .405, 0), .014, .014, "#A88256", "timber", (0, 1, 0), .004, keep=True)
        if fork:
            k.bar((-.040, .105, 0), (.040, .105, 0), .010, .012, IRON, "metal", (0, 1, 0), .002, keep=True)
            for i in range(4 if k.near else 2): q = (-.036 + .024 * i) if k.near else (-.03 + .06 * i); k.tube([(q, .105, 0), (q, .05, .006), (q, -.02, .0)], .0042, IRON, 4, keep=True)
        else:
            for sg in (1, -1): V = [(-.042, .125, 0), (0, .130, -.008 * 1), (.042, .125, 0), (.040, .02, .002), (0, -.03, -.004), (-.040, .02, .002)]; V = [(a, b, c + sg * .002) for a, b, c in V]; k.poly(V, [(a * 2, b * 2) for a, b, _ in V], "#6E6F72", "metal", (0, 0, sg), wear=[.8, .3, .8, .6, 1, .6])
            k.bar((0, .12, 0), (0, .17, 0), .020, .020, IRON, "metal", keep=True)
def pegs(k, x0, z0, x1, z1, y=.10):
    """A gardener's string between two pegs."""
    if k.far: return
    for x, z in ((x0, z0), (x1, z1)): k.bar((x, -.02, z), (x + .004, y + .02, z), .013, .013, "#9A8464", "timber", (0, 0, 1), .003, keep=k.near)
    if k.near: n = 5; P = [(x0 + (x1 - x0) * i / n, y - .012 * math.sin(math.pi * i / n), z0 + (z1 - z0) * i / n) for i in range(n + 1)]; k.tube(P, .0022, "#D8CDB2", 3, "plaster")

def cereal(k, name, H, ripe, seed, tone=(.86, 1.10), green="#A6D68A", gold="#FFFFFF", straw="#D9BE7E", x0=-.86, x1=.86, z0=-.88, z1=.66, thick=1.0, under=None, lie=.42):
    """A stand of corn, thick as a carpet: a dark heart of straw, whole stalks all round it and a sea of ears on top. under: (surface, colour) of the heart."""
    r = random.Random(seed * 7 + (3 if ripe else 1)); C = gold if ripe else green; wave = lambda x, z: 1 + .10 * noise3(x * 1.9, seed, z * 1.9, seed) + .04 * noise3(x * 6, 1, z * 6, seed); hc = H * .60; n8 = lambda x, z: .03 * noise3(x * 4, 5, z * 4, seed)
    lying = (x0 * .35 + .1, z0 * .4)      # where the wind has pressed the stalks down
    def low(x, z): return max(0, 1 - math.hypot(x - lying[0], (z - lying[1]) * 1.3) / .42)
    zc, hx, hz, rc = (z0 + z1) / 2, (x1 - x0) / 2, (z1 - z0) / 2, .22 if not k.far else .04      # the corners are walked round, never square
    def edge(x, z): dx, dz = abs(x - (x0 + x1) / 2) - hx + rc, abs(z - zc) - hz + rc; return rc - math.hypot(max(dx, 0), max(dz, 0)) - min(max(dx, dz), 0)
    top = lambda x, z: -.05 + (.05 + hc * wave(x, z) * (1 - .16 * low(x, z)) + n8(x, z) * .5) * smooth((edge(x, z) - .050 + n8(x, z) * .5) / .055)
    q = .06; nn = (9, 4, 2)[k.lod]; fx = lambda a, b, n: [a + q * .5, a + q * 1.6] + [a + q * 1.6 + (b - a - q * 3.2) * i / (n - 1) for i in range(1, n - 1)] + [b - q * 1.6, b - q * .5] if not k.far else [a + q * .3, a + q * 2.6, b - q * 2.6, b - q * .3]; us, uc = under or ("straw", tint(straw if ripe else "#8FB25E", (1.10, 1.10, 1.15)[k.lod]))
    with k.having(moss=0, dirt=.6 if not k.far else 0): field(k, top, 0, 0, 0, 0, fx(x0, x1, nn), fx(z0, z1, nn), us, uc, ao=(lambda x, z: .34 + .54 * max(0, min(1, top(x, z) / hc)) ** 2) if not k.far else (lambda x, z: .45 + .5 * max(0, min(1, top(x, z) / hc))))
    def one(x, z, ry, w, h, cut, segs, a, lean): lo = low(x, z); d = (lean[0] + lo * .6, lean[1] + lo * .25); hh = h * wave(x, z) * (1 - .16 * lo); stand(k, name, x, z, w, hh * (1 - cut), ry, d, tint(C, r.uniform(*tone) * (1 + .10 * noise3(x * 1.4, 3, z * 1.4, seed))), hh * cut * .92, segs, (a, 1), (0, cut * .93, 1, .985), (.25 * cut, .75), 1.25)
    g = (.088, .16, .42)[k.lod]; w0 = (.19, .30, .60)[k.lod]
    for row in range(2 if k.near else 1):       # whole stalks round the edge
        ins = .035 + row * .06
        for ax, (a, b), o, sg in ((0, (x0, x1), z1 - ins, 1), (0, (x0, x1), z0 + ins, -1), (1, (z0, z1), x1 - ins, 1), (1, (z0, z1), x0 + ins, -1)):
            m = max(2, round((b - a) / g))
            for i in range(m):
                s = a + (b - a) * (i + r.uniform(.2, .8)) / m; c = min(s - a, b - s); back = rc - math.sqrt(max(0, rc * rc - max(0, rc - c) ** 2))
                if back > .12 and not k.far: continue      # the other side of the corner has it
                e = o + sg * (r.uniform(-.035, .025) + 1.2 * n8(s, o) - back); x, z = (s, e) if ax == 0 else (e, s); turn = sg * max(0, 1 - c / rc) * .7 * (1 if s > (a + b) / 2 else -1) * (1 if ax == 0 else -1); out = sg * r.uniform(.02, .20); one(x, z, (0 if ax == 0 else math.pi / 2) + turn + r.uniform(-.45, .45), w0, H * r.uniform(.84, 1.10), 0, None, .36, (r.uniform(-.1, .1), out) if ax == 0 else (out, r.uniform(-.1, .1)))
    g = (.108 / thick, .165, .34)[k.lod]; mx, mz = max(2, round((x1 - x0 - .14) / g)), max(2, round((z1 - z0 - .14) / g))
    for i in range(mx):
        for j in range(mz):
            x, z = x0 + .07 + (x1 - x0 - .14) * (i + r.uniform(.05, .95)) / mx, z0 + .07 + (z1 - z0 - .14) * (j + r.uniform(.05, .95)) / mz; ry, lx, lz = r.uniform(0, 3.14), r.uniform(-lie, lie), r.uniform(-lie, lie)
            if edge(x, z) > .02: one(x, z, ry, w0 * 1.02, H * r.uniform(.90, 1.10), .44, 1, .46, (lx, lz))
def sheaf(k, name, x, z, h=.36, ry=0, lean=0, color="#FFFFFF", seed=1):
    """A bound sheaf standing on its stubble end."""
    if k.far: return
    r = random.Random(seed)
    with k.at(x, 0, z, ry=ry, rx=lean), k.having(dirt=.3, moss=0):
        k.lathe([(.060, -.01), (.044, h * .30), (.036, h * .42), (.048, h * .58), (.052, h * .66)], "#FFF3D0*1.25", 10, surf="straw", cap=False, keep=True, rough=.10); k.lathe([(.040, h * .385), (.0415, h * .42), (.040, h * .455)], "#C9A868", 10, surf="straw", cap=False)
        for i in range(9 if k.near else 4): a = i * 2.4; o = .022 + .012 * (i % 3); stand(k, name, math.sin(a) * o, math.cos(a) * o, .15, h * .66, a, (math.sin(a) * .40, math.cos(a) * .40), tint(color, r.uniform(.88, 1.12)), h * .42, 1, (.6, 1), (0, .50, 1, .985), (.1, .3))
def seedrows(k, xs, h, name="grass0", seed=1, w=.17, step=.15, color="#C6E07A", tone=(.95, 1.25), z0=-.86, z1=.66, y=None):
    """Young corn in drills: thin green lines in the brown."""
    r = random.Random(seed); m = max(2, round((z1 - z0) / (step * (1, 1.7, 5)[k.lod]))); xs = xs if not k.far else xs[::3]
    for x in xs:
        for j in range(m):
            z = z0 + (z1 - z0) * (j + r.uniform(.15, .85)) / m
            if r.random() < .07 and not k.far: continue
            hh = h * r.uniform(.75, 1.25) * (1, 1.1, 1.2)[k.lod]; stand(k, name, x + r.uniform(-.012, .012), z, w * (1, 1.7, 4.6)[k.lod], hh, math.pi / 2 + r.uniform(-.35, .35), (r.uniform(-.25, .25), r.uniform(-.2, .2)), tint(color, r.uniform(*tone)), y(x, z) - .006 if y else .008, 1, (.55, 1), (0, 0, 1, .9), (0, .3))
            if k.near and j % 2: stand(k, name, x, z, w * .5, hh * .9, r.uniform(-.4, .4), (r.uniform(-.2, .2), .1), tint(color, r.uniform(*tone)), y(x, z) - .006 if y else .008, 1, (.55, 1), (.1, 0, .7, .9), (0, .3))

@asset("feld-weizen", 2, 2, "small", seed=6, kind="prop")
def feld_weizen(k):
    k.wob = .004; R_, h = soil(k, 9, .020, seed=6, rough=.010); fringe(k, 6, 26)
    with k.level(1, 1):     # the empty field: raked, a line stretched, the spade waits
        spade(k, .52, .60, .5); pegs(k, R_[2], .62, R_[2], -.82)
        if k.near: r = random.Random(3); [k.rock(r.uniform(-.8, .8), 0, r.uniform(-.85, .6), .035, .028, .03, seed=i, sub_=2, sink=.45) for i in range(5)]
    with k.level(2): label(k, "weizen")
    with k.level(2, 2): seedrows(k, R_, .075, y=h, seed=4)
    with k.level(3, 3): cereal(k, "wheat", .30, False, 6, (.80, 1.12), "#8CC07A")
    with k.level(4, 4):
        cereal(k, "wheat", .42, True, 6, under=("straw", "#FFE2A0*1.30") if k.far else None); r = random.Random(9); sheaf(k, "wheat", -.72, .84, .38, .3, .05, seed=2)
        for i, (x, z) in enumerate(((-.42, .70), (.18, .71), (.86, .1), (.88, -.52), (-.90, .22), (-.88, -.62), (.50, .69), (-.12, -.92))[:8 if k.near else 4 if k.lod == 1 else 0]): [stand(k, "poppy", x + r.uniform(-.07, .07), z + r.uniform(-.02, .02), .155, r.uniform(.22, .32), r.uniform(0, 3) + q * 1.4, (r.uniform(-.15, .15), r.uniform(-.1, .2)), tint("#FFFFFF", r.uniform(.95, 1.15)), 0, 1, (.5, 1)) for q in range(3 if k.near else 1)]

# ---------- bushes ----------
def fleck(k, p, n, size, pic, roll, c, ao, color, wind=(.1, .4), tilt=.45, wd=1.0, bend=.16, segs=1):
    """A twig that lies on a cushion of leaves like a shingle: p its middle, n where the cushion faces there, c the middle of the cushion."""
    n = norm(n); t = sub((0, 1, 0), mul(n, n[1])); t = norm(t) if dot(t, t) > .02 else norm(cross(n, (math.sin(roll * 9), .1, math.cos(roll * 9)))); s = cross(t, n); cr, sr = math.cos(roll), math.sin(roll); t = add(mul(t, cr), mul(s, sr)); d = norm(add(mul(t, math.cos(tilt)), mul(n, math.sin(tilt)))); X = norm(cross(d, n)); Z = cross(X, d); Z = Z if dot(Z, n) > 0 else mul(Z, -1); cl = k.cell(pic); w = size * wd / 2
    P = lambda u, v: add(p, add(mul(X, u * w), add(mul(d, size * (v - .5)), mul(Z, -bend * size * ((v - .4) ** 2 * 2 + .35 * u * u)))))
    for i in range(segs):
        a, b = i / segs, (i + 1) / segs; q = [(-1, a), (1, a), (1, b), (-1, b)]; V = [P(*e) for e in q]; k.poly(V, [(cl[0][0] if u < 0 else cl[1][0], cl[0][1] + (cl[3][1] - cl[0][1]) * v) for u, v in q], color, "leaf", [add(norm(sub(e, c)), add(mul(n, .5), (0, .15, 0))) for e in V], ao=[ao[0] + (ao[1] - ao[0]) * v for _, v in q], wind=[wind[0] + (wind[1] - wind[0]) * v for _, v in q])
def cushions(k, lobes, pics, size, mid, tone=(.82, 1.10), color="leaf", count=24, seed=1, low=-.55, wind=.5, loose=.18, wd=1.0, floor=0, segs=1, grow=(1, 1.5, 2.6), keep=(1, .42, .10), stick=(.70, 1.0), dark=.62):
    """Foliage in cushions: each lobe (x, y, z, r) carries its own coat of twigs, so that the bush has lumps, light and gaps. loose: how
    many twigs stick out of the coat. color: one, or a list with one per lobe."""
    r = random.Random(seed); hi = max(l[1] + l[3] for l in lobes); R0 = sum(l[3] ** 2 for l in lobes); far = max(math.dist(l[:3], mid) + l[3] for l in lobes)
    for li, (cx, cy, cz, rr) in enumerate(lobes):
        n = max(3 if k.near else 2, round(count * len(lobes) * rr * rr / R0 * keep[k.lod])); col = color if isinstance(color, str) else color[li % len(color)]
        for i in range(n):
            t = 1 - (1 - low) * (i + .5) / n; a = i * 2.39996 + li * 1.7; e = math.sqrt(max(0, 1 - t * t)); d = (e * math.sin(a), t, e * math.cos(a)); d = norm(add(d, (r.uniform(-.2, .2), r.uniform(-.1, .2), r.uniform(-.2, .2)))); ln = size * r.uniform(.82, 1.18) * grow[k.lod]; ot = rr * (r.uniform(.72, .98) if not k.far else .55); p = (cx + d[0] * ot, max(floor + ln * .42, cy + d[1] * ot), cz + d[2] * ot)
            deep = min((math.dist(p, l[:3]) / l[3] for q, l in enumerate(lobes) if q != li), default=2)
            if deep < .62 and not k.far: continue      # inside a neighbour: nobody sees it
            u = min(1, math.dist(p, mid) / far); hh = min(1, max(0, (p[1] - floor) / (hi - floor))); lit = (dark + (1 - dark) * hh) * (.66 + .34 * u) * (.74 + .26 * min(1, max(0, deep - .5) * 1.5)); out = r.random() < loose
            fleck(k, p, d, ln, pics[(i + li) % len(pics)], r.uniform(-.9, .9), lerp((cx, cy, cz), mid, .35), (lit * .68, min(1, lit * 1.12)), tint(col, r.uniform(*tone) * (.90 + .14 * hh)), (wind * .3, wind * (.5 + .5 * hh)), r.uniform(*stick) if out else r.uniform(.15, .6), wd, segs=segs if k.near else 1)
def canes(k, n, R, H, r0, seed, color="#8A7560", surf="bark"):
    """Bare stems from the ground: seen under the leaves."""
    if k.far: return
    r = random.Random(seed)
    for i in range(n if k.near else n // 2): a = i * 2.4 + r.random(); P = [(math.sin(a) * .03, -.02, math.cos(a) * .03), (math.sin(a) * R * .35, H * .45, math.cos(a) * R * .35), (math.sin(a) * R, H, math.cos(a) * R)]; k.tube(P, [r0, r0 * .75, r0 * .35], color, 5, surf, wind=[0, .1, .3])

@asset("busch", 1, 1, "small", seed=31, colors=dict(leaf="#FFFFFF"), kind="tree")
def busch(k):
    """A hazel: round, loose, taller on one side."""
    k.block(-.20, .20, -.20, .20); canes(k, 7, .20, .30, .015, 4)
    cushions(k, [(.03, .33, -.02, .24), (-.17, .26, .05, .19), (.18, .25, .10, .18), (.12, .22, -.18, .17), (-.05, .19, .22, .17), (-.17, .18, -.16, .16), (.10, .47, -.07, .15), (-.10, .44, .06, .14), (.24, .14, -.05, .14), (-.27, .14, .02, .12), (.12, .13, .25, .13)], ("beech1", "linden", "beech0"), .245, (0, .16, 0), (.88, 1.20), count=21, seed=5, loose=.20, stick=(.5, .8), dark=.86); k.tufts([(.29, .20), (-.30, .20), (-.12, -.30), (.02, .37)], h=.10)

# ---------- more fields ----------
def fruitball(k, x, y, z, r, color, sy=.92, seg=6, stalk=None, **o):
    k.ball(r, color, x, y, z, sy=sy, seg=seg, surf="painted", keep=k.lod < 2, **o)
def tuber(k, x, y, z, s=1, ry=0, color="#B58D5E"):
    with k.at(x, y, z, ry=ry): k.ball(.023 * s, color, 0, .012 * s, 0, sx=1.45, sy=.82, seg=7, surf="plaster", rough=.16, seed=x * 31 + z * 17)
def carrot(k, x, y, z, ry=0, s=1, top=True):
    """A pulled carrot lying on its side, its leaves cut to a tuft."""
    with k.at(x, y + .013 * s, z, ry=ry, rz=-math.pi / 2):
        k.lathe([(.003, -.10 * s), (.010 * s, -.055 * s), (.0145 * s, -.01 * s), (.0150 * s, .012 * s), (.006 * s, .020 * s)], "#CC6A22", 6, surf="plaster", cap=False, keep=k.near, rough=.12)
        if top and not k.far: [k.spray((0, .012 * s, 0), (math.sin(a) * .25, 1, math.cos(a) * .25), .115 * s, "leafy", a, .3, .55, None, (.6, 1), "leaf*1.05", (0, .1), 1) for a in ((.4, 2.0) if k.near else (.4,))]
def sack(k, x, z, h=.18, r=.066, ry=0, fill=None, color="#B9A078", seed=3):
    """A jute sack that has slumped, with folds and a rolled edge."""
    if k.far: return
    m = 14 if k.near else 8; prof = ((.80, -.004), (1.14, .10), (1.20, .30), (1.06, .55), (.94, .74), (1.02, .84), (1.14, .90), (1.10, .985), (.92, .96), (.84, .84)); V, F = [], []
    for i, (q, t) in enumerate(prof):
        for j in range(m): a = 6.2832 * j / m; f = 1 + .055 * math.cos(3 * a + t * 5 + seed) + .06 * t * math.cos(7 * a + seed) * (1 if k.near else 0); V.append((math.sin(a) * r * q * f * 1.10 + .012 * t, h * t * (1 + .05 * math.sin(a + 1) * t), math.cos(a) * r * q * f * .88))
    for i in range(len(prof) - 1):
        for j in range(m): b = (j + 1) % m; F.append([i * m + j, i * m + b, (i + 1) * m + b, (i + 1) * m + j])
    with k.at(x, 0, z, ry=ry), k.having(dirt=.7, moss=0):
        k.mesh(V, F, color, "plaster", 75, 2.0)
        if fill: k.disc(r * .86, "#FFFFFF", .012, h * .86, 0, 10, surf="soil"); [fill(.012 + math.sin(i * 2.4) * r * .55 * (i > 0), h * .86, math.cos(i * 2.4) * r * .5 * (i > 0), i) for i in range(7 if k.near else 3)]
def basket(k, x, z, r=.075, h=.075, ry=0, handle=True, color="#FFE4B8*1.15", y=0):
    """A round willow basket."""
    if k.far: return
    with k.at(x, y, z, ry=ry), k.having(dirt=.4, moss=0):
        k.lathe([(r * .74, 0), (r * .88, h * .35), (r * .98, h * .80), (r * .90, h * .80), (r * .80, h * .30)], color, 12, surf="straw", cap=False, keep=True, rough=.04); k.disc(r * .82, "#4A3524", 0, h * .34, 0, 10, surf="straw"); k.tube([(math.sin(a) * r * .97, h * .82 + .003 * math.sin(a * 5), math.cos(a) * r * .97) for a in (6.2832 * i / 14 for i in range(15))], .0065, color, 5, "straw", closed=True, keep=True)
        if handle and k.near: k.tube([(math.cos(math.pi * i / 8) * r * .95, h * .8 + math.sin(math.pi * i / 8) * r * 1.25, 0) for i in range(9)], .0055, color, 5, "straw", keep=True)
def plants(xs, n, seed, z0=-.85, z1=.64, jx=.025, jz=.3, miss=.03):
    """Places along the ridges: [(x, z, i)], none exactly in line."""
    r = random.Random(seed); return [(x + r.uniform(-jx, jx), z0 + (z1 - z0) * (j + .5 + r.uniform(-jz, jz)) / n, i * n + j) for i, x in enumerate(xs) for j in range(n) if r.random() > miss]
def tuft3(k, name, x, y, z, w, h, r, n=2, tone=(.9, 1.1), color="leaf", lean=.25, crop=(0, 0, 1, 1), ao=.45, segs=None, wind=.5):
    """A plant of crossing pictures that lean apart."""
    a = r.uniform(0, 3.14); m = max(1, round(n * (1, .5, .34)[k.lod]))
    for i in range(m): q = a + math.pi * i / m; sg = 1 if i % 2 else -1; l = lean * r.uniform(.4, 1.2) * sg; stand(k, name, x + math.sin(q) * w * .06 * sg, z + math.cos(q) * w * .06 * sg, w * (1, 1.12, 1.35)[k.lod], h * r.uniform(.88, 1.12), q, (math.sin(q) * l, math.cos(q) * l), tint(color, r.uniform(*tone)), y - .006, segs, (ao, 1), crop, (0, wind))

def rowtops(k, name, R_, n, seed, w, y, color, tone, crop):
    """Far away, mostly from the build view: every ridge is a closed row of leaves, one lying and one standing picture per plant."""
    r = random.Random(seed); c = k.cell(name, *crop)
    for x in R_:
        for j in range(n):
            z = -.80 + 1.40 * (j + r.uniform(.3, .7)) / n; a = r.uniform(0, 6.28); s = w * r.uniform(.90, 1.15) * .5; q = tint(color, r.uniform(*tone)); C, S = math.cos(a) * s, math.sin(a) * s; X = x + r.uniform(-.015, .015); t = r.uniform(-.25, .25)
            k.poly([(X - C + S, y - s * t, z - S - C), (X + C + S, y + s * t, z + S - C), (X + C - S, y + s * t, z + S + C), (X - C - S, y - s * t, z - S + C)][::-1], c, q, "leaf", (0, 1, 0), ao=.95); stand(k, name, X, z, w * 1.1, y * 1.45, math.pi / 2 + r.uniform(-.3, .3), (0, 0), q, 0, 1, (.5, 1), crop, (0, .2))

@asset("feld-karotte", 2, 2, "small", seed=14, kind="prop")
def feld_karotte(k):
    k.wob = .004; R_, h = soil(k, 6, .046, .8, seed=14); fringe(k, 14, 22); label(k, "karotte")
    with k.level(1, 1): pegs(k, R_[1], .66, R_[1], -.86); pegs(k, R_[4], .66, R_[4], -.86)
    for lv, n, w, hh, tone, m in ((2, 13, .080, .065, (1.0, 1.2), 2), (3, 12, .150, .135, (.90, 1.10), 3), (4, 12, .190, .190, (.80, 1.05), 3)):
        with k.level(lv, lv):
            r = random.Random(lv * 5)
            if k.far: rowtops(k, "leafy", R_, 6, 14 + lv, (.17, .26, .32)[lv - 2], hh * .75, "#E9F19A" if lv < 4 else "#DDE98C", tone, (.02, .22, .98, .96)); continue
            for x, z, i in plants(R_, (n, 7)[k.lod], 14 + lv):
                if lv == 4 and x > .60 and z > .18 and not k.far: continue       # the first ones are out already
                y = h(x, z); crown = lv == 4 and k.near and (i % 12 > 5 or i % 3 == 0)
                tuft3(k, "leafy", x, y + (.016 if crown else 0), z, w * (1, 1.5, 3)[k.lod], hh, r, m, tone, "#E9F19A" if lv < 4 else "#DDE98C", lean=.55, ao=.38)
                if crown:      # the shoulders push out of the ridge, dusty with earth
                    with k.at(x, y - .016, z, rx=r.uniform(-.25, .25), rz=r.uniform(-.25, .25)), k.having(dirt=1.6): k.lathe([(.0215, 0), (.0210, .020), (.0080, .031)], ("#B8571C", "#C26422", "#A84E1A")[i % 3], 6, surf="plaster", cap=False, rough=.10, keep=True)
    with k.level(4):
        k.crate(-.60, .0, .87, None if k.near else "karotte", .24, .16, .10, .12); (k.box(.215, .066, .135, "#7E4018", -.60, .010, .87, b=0, ry=.12, surf="plaster") if k.near else None); r = random.Random(2)
        for i in range(7): carrot(k, .60 + (i % 4) * .040 + r.uniform(-.01, .01), h(.66, .3) - .012 + .018 * (i > 3), .30 + r.uniform(-.03, .05), 1.5 + r.uniform(-.25, .25), r.uniform(.85, 1.15))
        if k.near: cratefill(k, -.60, .87, .195, .02, .074, .12, (8, 1), lambda x, y, z, i: carrot(k, x, y, z - .032 + .006 * math.sin(i * 2), 1.57 + .10 * math.sin(i * 2.3), .86, i % 2 == 0))
        spade(k, .70, .56, 2.6, .12, True)

def rosette(k, x, y, z, r0, rings, r, color="#FFFFFF", tone=(.9, 1.1), bend=.55, fold=.22, wind=.12, frill=.10, wd=1.45, lift=.05):
    """Lettuce and cabbage: rings of ruffled leaves that overlap. rings: (number, how flat 0..1, length)."""
    for ri, (n, flat, ln) in enumerate(rings):
        a0 = r.uniform(0, 6); n = n if k.near else max(3, n - 1)
        if k.lod and ri > 1: continue
        for i in range(n):
            a = a0 + 6.2832 * i / n + r.uniform(-.2, .2); e = flat * 1.45 + r.uniform(-.10, .10); d = (math.sin(a) * math.sin(e), math.cos(e), math.cos(a) * math.sin(e)); l = r0 * ln * r.uniform(.90, 1.14)
            leaf3(k, (x + d[0] * r0 * .16, y + r0 * lift * ri, z + d[2] * r0 * .16), d, l, l * wd * r.uniform(.92, 1.10), ("fanl", "fanr")[(i + ri) % 2], bend * (.4 + flat), fold, tint(color, r.uniform(*tone) * (.90 + .13 * ri)), (.40 + .18 * ri, .94 + .05 * ri), (0, wind), 2, (1, 1, 1), mid=(x, y - r0 * .3, z), frill=frill if k.near else 0)
def seen_from_above(k, name, x, y, z, w, r, color, crop=(.02, .03, .98, .68)):
    """Far away: a cabbage is one lying and one standing picture."""
    c = k.cell(name, *crop); a = r.uniform(0, 6); C, S = math.cos(a) * w / 2, math.sin(a) * w / 2; k.poly([(x - C + S, y, z - S - C), (x + C + S, y, z + S - C), (x + C - S, y, z + S + C), (x - C - S, y, z - S + C)][::-1], c, color, "leaf", (0, 1, 0), ao=.9); stand(k, name, x, z, w * 1.1, w * .62, a, (0, 0), color, y - w * .28, 1, (.6, 1), crop, (0, 0))
GREEN, RED, BRONZE, HEART, BLUE = "#E2F79C", "#F0606A", "#F48A6E", "#E9F8D0", "#D8F0E2"
def heads(k, kind, lv, R_, h, n, size, seed):
    r = random.Random(seed * 3 + lv)
    for x, z, i in plants(R_, n, seed, jx=.02, jz=.11, miss=.02):
        row = min(range(len(R_)), key=lambda q: abs(R_[q] - x)); y = h(x, z) - .004; s = size * r.uniform(.88, 1.12); red = kind == "salat" and row % 2
        if k.far: seen_from_above(k, "cabbage", x, y + s * .50, z, s * 2.1, r, ("#D0705C" if red else GREEN) if kind == "salat" else BLUE); continue
        if kind == "salat": lettuce(k, x, y, z, s, r, red, lv > 2)
        elif lv < 4: rosette(k, x, y, z, s, ((5, .80, 1.05), (3, .42, .86)) if lv > 2 else ((3, .74, 1.0), (2, .32, .7)), r, BLUE, (.90, 1.12), .35)
        else: rosette(k, x, y, z, s, ((5, 1.0, 1.34),), r, "#C4E4D4", (.90, 1.10), .10, fold=.30, wd=1.35); cabbage(k, x, y + s * .56, z, s * .66, r)

@asset("feld-salat", 2, 2, "small", seed=15, kind="prop")
def feld_salat(k):
    k.wob = .004; R_, h = soil(k, 5, .030, .7, seed=15); fringe(k, 15, 22); label(k, "salat")
    with k.level(1, 1): pegs(k, R_[1], .66, R_[1], -.86); pegs(k, R_[3], .66, R_[3], -.86)
    with k.level(2, 2): heads(k, "salat", 2, R_, h, 6, .075, 15)
    with k.level(3, 3): heads(k, "salat", 3, R_, h, 6, .122, 15)
    with k.level(4, 4):
        heads(k, "salat", 4, R_, h, 6, .165, 15); k.crate(-.62, 0, .87, None if k.near else "salat", .26, .18, .09, .10); r = random.Random(4)
        if k.near: k.box(.235, .02, .155, "#5B4A34", -.62, .015, .87, b=0, ry=.10, surf="planks"); [lettuce(k, -.62 + dx, .036, .87 + dz, .092, r, red) for dx, dz, red in ((-.062, .025, False), (.062, .0, True))]
@asset("feld-kohl", 2, 2, "small", seed=16, kind="prop")
def feld_kohl(k):
    k.wob = .004; R_, h = soil(k, 5, .042, .9, seed=16); fringe(k, 16, 22); label(k, "kohl")
    with k.level(1, 1): pegs(k, R_[0], .66, R_[0], -.86); pegs(k, R_[4], .66, R_[4], -.86)
    with k.level(2, 2): heads(k, "kohl", 2, R_, h, 5, .080, 16)
    with k.level(3, 3): heads(k, "kohl", 3, R_, h, 5, .132, 16)
    with k.level(4, 4):
        heads(k, "kohl", 4, R_, h, 5, .134, 16); k.crate(-.60, 0, .87, None if k.near else "salat", .27, .19, .09, -.10); r = random.Random(4)
        if k.near: k.box(.245, .02, .165, "#5B4A34", -.60, .015, .87, b=0, ry=-.10, surf="planks"); [cabbage(k, -.60 + dx, .092 + dy, .87 + dz, .060, r) for dx, dy, dz in ((-.068, 0, .028), (.060, .004, .020), (.0, .012, -.045))]

@asset("feld-kartoffel", 2, 2, "small", seed=17, kind="prop")
def feld_kartoffel(k):
    dug = lambda x, z: -.040 * smooth((x - .44) / .08) * smooth((z - .02) / .10) * smooth((.72 - z) / .06)
    k.wob = .004; R_, h = soil(k, 5, .092, .85, seed=17); fringe(k, 17, 22); label(k, "kartoffel"); r = random.Random(8); SK = ("#A98254", "#B7905F", "#987148")
    with k.level(1, 1):      # seed potatoes wait in the furrow
        for i in range(6 if k.near else 3 if k.lod == 1 else 0): x, z = (R_[2] + R_[3]) / 2 + r.uniform(-.015, .015), .58 - .17 * i; tuber(k, x, h(x, z) - .002, z, .9, r.uniform(0, 3))
        spade(k, .36, .58, .3, .1, True)
    for lv, n, w, hh, m in ((2, 6, .110, .080, 2), (3, 6, .245, .200, 4), (4, 6, .255, .190, 4)):
        with k.level(lv, lv):
            r = random.Random(lv * 7)
            if k.far: rowtops(k, "potato", R_, 6, 17 + lv, (.18, .33, .36)[lv - 2], h(R_[0], 0) + hh * .7, "#F4FFC8" if lv < 4 else "#FFE27C", (1.0, 1.25) if lv < 4 else (1.30, 1.65), (.02, .02, .98, .74)); continue
            for x, z, i in plants(R_, (n, 5)[k.lod], 17 + lv):
                if lv == 4 and x > .55 and z > -.02 and not k.far: continue
                tuft3(k, "potato", x, h(x, z), z, w * (1, 1.2, 3)[k.lod], hh, r, m, (1.0, 1.25) if lv < 4 else (1.35, 1.75), "#F4FFC8" if lv < 4 else ("#FFE27C" if i % 3 else "#FFD070"), .42 if lv < 4 else .62, (0, 0, 1, .62 if lv != 3 or i % 3 else 1), .42)
    with k.level(4):
        r = random.Random(5); spade(k, .80, .20, -1.2, .16, True)
        for i in range(17 if k.near else 6 if k.lod == 1 else 0): x, z = R_[4] + r.uniform(-.13, .10), r.uniform(.02, .62); tuber(k, x, h(x, z) - .006, z, r.uniform(.8, 1.25), r.uniform(0, 3), SK[i % 3])
        k.crate(-.62, 0, .87, "kartoffel", .24, .17, .10, .1); sack(k, -.36, .88, fill=lambda x, y, z, i: tuber(k, x, y, z, 1.05, i, SK[i % 2]))
        if k.near: cratefill(k, -.62, .87, .20, .13, .088, .1, (4, 3), lambda x, y, z, i: tuber(k, x, y, z, 1.05 + .3 * rnd(i), i * 1.3, SK[i % 3]))

@asset("feld-tomate", 2, 2, "small", seed=18, kind="prop")
def feld_tomate(k):
    k.wob = .004; R_, h = soil(k, 4, .036, .8, seed=18); fringe(k, 18, 22); label(k, "tomate"); r = random.Random(3); P = plants(R_, 5, 18, jx=.012, jz=.08, miss=0); TOM = ("#9E1F16", "#A8241A", "#B4481F", "#8E1A14")
    if not k.far:
        for x, z, i in P: k.bar((x, -.02, z - .012), (x + r.uniform(-.012, .012), .63 + r.uniform(-.03, .03), z - .012 + r.uniform(-.012, .012)), .017, .017, ("#A48A66", "#95805F", "#B0966E")[i % 3], "timber", (0, 0, 1), .003, .003, 9, caps="flat" if k.near else False, keep=True)
        for x in R_: [k.tube([(x + .009, y, .60), (x + .009, y - .010, -.10), (x + .009, y, -.80)], .0026, "#C9BB98", 3, "plaster", keep=k.near) for y in (.30, .56)]
    with k.level(1, 1): pegs(k, (R_[1] + R_[2]) / 2, .64, (R_[1] + R_[2]) / 2, -.8)
    for lv in (2, 3, 4):
        with k.level(lv, lv):
            r = random.Random(lv)
            for x, z, i in P:
                y = h(x, z)
                if lv == 2: tuft3(k, "tomato", x, y, z, .155 * (1, 1, 1.4)[k.lod], .165, r, 3, (1.0, 1.25), "#EAFFAA", .35, SHOOT, .5)
                elif lv == 3:
                    m = 4 if k.near else 2
                    for j in range(m): f = j / max(1, m - 1); tuft3(k, "tomato", x + r.uniform(-.02, .02), y + .01 + .32 * f, z + r.uniform(-.02, .02), (.27 - .09 * f) * (1, 1.25, 1.5)[k.lod], .20 if k.near else .32, r, 2 if k.near else 3, (.95, 1.25), "#E6FA9C", .45, SHOOT, .42 + .25 * f, 1 if j % 2 else None)
                    if k.near:
                        for q in range(4): a = i + q * 2.2; fruitball(k, x + math.sin(a) * .058, y + .13 + q * .07, z + math.cos(a) * .058, .0165, "#8FA04C", seg=6)
                else:
                    tuft3(k, "tomato", x, y, z, .35 * (1, 1.05, 1.15)[k.lod], .64 * r.uniform(.94, 1.06), r, 3, (1.0, 1.25), "#EDFFB8", .10, (0, .02, 1, .92), .5); a = r.uniform(0, 6)
                    if k.near:
                        for q in range(1 + i % 2): b = a + q * 2.3; rr = r.uniform(.060, .095); fruitball(k, x + math.sin(b) * rr, y + .14 + q * .13 + r.uniform(-.03, .03), z + math.cos(b) * rr, r.uniform(.022, .028), TOM[(i + q) % 4], .88, 6)
    with k.level(4):
        k.crate(-.60, 0, .87, None if k.near else "tomate", .24, .17, .10, .12); (k.box(.215, .066, .145, "#5E1712", -.60, .010, .87, b=0, ry=.12, surf="plaster") if k.near else None); basket(k, -.30, .88, .070, .07)
        if k.near:
            cratefill(k, -.60, .87, .205, .135, .086, .12, (5, 3), lambda x, y, z, i: fruitball(k, x, y, z, .0250, TOM[i % 3], .88, 6)); [k.disc(.014, "#5F7F35", -.60 + dx, .1125, .87 + dz, 5, surf="plaster") for dx, dz in ((-.075, .045), (.028, .05), (.075, -.0))]
            [fruitball(k, -.30 + math.sin(i * 2.4) * .034 * (i > 0), .062 + .012 * (i < 1), .88 + math.cos(i * 2.4) * .034 * (i > 0), .024, TOM[i % 4], .88, 7) for i in range(5)]

def strawberry(k, x, y, z, s=1, ry=0, color="#B02025", mid=False):
    if k.lod and not mid: return
    with k.at(x, y + .012 * s, z, ry=ry, rx=1.25), k.having(dirt=.2, solid=False): k.lathe([(0, -.024 * s), (.0145 * s, -.007 * s), (.0125 * s, .013 * s)] if mid else [(0, -.024 * s), (.011 * s, -.013 * s), (.0165 * s, .002 * s), (.012 * s, .013 * s)], color, 4 if k.lod else 5, surf="painted", cap=False, keep=True); k.disc(.014 * s, "#6F9440", 0, .0135 * s, 0, 4 if mid else 5, surf="plaster")
@asset("feld-erdbeere", 2, 2, "small", seed=19, kind="prop")
def feld_erdbeere(k):
    k.wob = .004; R_, h = soil(k, 5, .050, .7, seed=19); fringe(k, 19, 22); label(k, "erdbeere"); p = R_[1] - R_[0]
    with k.having(moss=0, dirt=.5):       # straw between the rows keeps the berries clean: seen from the first day on
        for i, x in enumerate([R_[0] - p * .46] + [q + p / 2 for q in R_]):
            if k.far: q = .115 if 0 < i < 5 else .050; k.poly([(x - q, .020, .65), (x + q, .020, .65), (x + q, .020, -.87), (x - q, .020, -.87)], [(1.1 + i * .37, (x - q) / .6), (1.1 + i * .37, (x + q) / .6), (-1.4 + i * .37, (x + q) / .6), (-1.4 + i * .37, (x - q) / .6)], "#E9EEFF*1.55", "straw", (0, 1, 0), ao=.95); continue
            w = .122 if 0 < i < 5 else .062; N_ = 12 if k.near else 3; wv = lambda z, sd: .016 * noise3(z * 4, i * 3.1, sd, 7) if k.near else 0; zs = [-.87 + 1.52 * j / N_ for j in range(N_ + 1)]; H_ = lambda a, z: h(a, z) + .009 + .012 * noise3(a * 16, 1, z * 11, i)
            for a, b in zip(zs, zs[1:]):
                for u, v in ((-1, 0), (0, 1)): q = [(x + u * w + wv(b, u) * abs(u), b), (x + v * w + wv(b, v) * abs(v), b), (x + v * w + wv(a, v) * abs(v), a), (x + u * w + wv(a, u) * abs(u), a)]; k.poly([(X, H_(X, Z) - (.018 if abs(e) else -.006), Z) for (X, Z), e in zip(q, (u, v, v, u))], [(Z / .6 + i * .37, X / .6) for X, Z in q], "#E9EEFF*1.55", "straw", (0, 1, 0), ao=[.72 if e else 1 for e in (u, v, v, u)])
            r_ = random.Random(i); straws(k, H_, [(x + (-1, 1, 0)[j % 3] * w * r_.uniform(.75, 1.10), -.86 + 1.50 * (j + r_.random()) / 26) for j in range(26)], i)
    for lv, n, w, hh, m in ((2, 7, .110, .055, 2), (3, 8, .190, .115, 3), (4, 8, .215, .130, 3)):
        with k.level(lv, lv):
            r = random.Random(lv * 11)
            if k.far:
                rowtops(k, "potato" if lv == 2 else "berry", R_, 6, 19 + lv, (.15, .23, .25)[lv - 2], .035 + hh * .6, "#EFFFB4", (1.05, 1.30), (.02, .02, .98, .74 if lv == 2 else .60))
                if lv == 4:      # red dots on the straw tell from above that the berries are ripe
                    for x, z, i in plants(R_, 7, 5):
                        for sd in (-1, 1): X, Z, e = x + sd * r.uniform(.095, .125), z + r.uniform(-.05, .05), r.uniform(.024, .031); k.poly([(X - e, .050, Z), (X, .050, Z + e), (X + e, .050, Z), (X, .050, Z - e)], [(0, 0), (.05, 0), (.05, .05), (0, .05)], ("#C4141C*1.15", "#CC2A24*1.1")[i % 2], "painted", (0, 1, 0), ao=1)
                continue
            for x, z, i in plants(R_, (n, 6)[k.lod], 19 + lv):
                y = h(x, z); tuft3(k, ("potato", "potato", "berry")[lv - 2], x, y, z, w * (1, 1.25, 2.4)[k.lod], hh, r, m, (1.0, 1.25), "#EFFFB4", .55, (0, 0, 1, .60 if lv == 2 else 1 if lv == 3 else .92), .45, 1, .25)
                if k.near and lv > 2:
                    for q in range(1 + (i % 3 == 0)): a = r.uniform(0, 6.28); leaf3(k, (x, y + hh * .35, z), (math.sin(a), .75, math.cos(a)), hh * .72, hh * .62, ("broad", "dark")[q], .9, .3, tint("#EFFFB4", r.uniform(.95, 1.15)), (.6, 1), (0, .2), 2, (.2, 1, .35))
                    pass
                if lv == 4 and not k.far:      # ripe berries hang out on both sides over the straw, in twos and threes: big, or nobody sees them from the path
                    for q in range(2 if k.near else 1): s = 1 if (i + q) % 2 else -1; X, Z = x + s * r.uniform(.092, .120), z + r.uniform(-.055, .055); strawberry(k, X, h(X, Z) + .016, Z, r.uniform(1.40, 1.75), r.uniform(0, 6), ("#C4141C*1.1", "#B81620*1.15", "#CC2A24*1.1")[(i + q) % 3], True)
    with k.level(4):
        for x, z in ((-.64, .86), (-.44, .89)):
            basket(k, x, z, .072, .062, x * 3)
            if not k.far: r = random.Random(x); [strawberry(k, x + math.sin(i * 2.4) * .018 * i ** .6, .048 + .014 * (i < 3), z + math.cos(i * 2.4) * .018 * i ** .6, 1.4, i, ("#C4141C*1.1", "#B81620*1.1")[i % 2], True) for i in range(7 if k.near else 4)]

@asset("feld-mais", 2, 2, "small", seed=20, kind="prop")
def feld_mais(k):
    k.wob = .004; R_, h = soil(k, 5, .034, .8, seed=20); fringe(k, 20, 22); label(k, "mais")
    with k.level(1, 1):
        pegs(k, R_[2], .66, R_[2], -.86); r = random.Random(1)       # holes with yellow seed corn in them
        if k.near: [k.ball(.011, "#D9A52E", R_[2] + .03 + r.uniform(-.01, .01), h(R_[2] + .03, .55 - .12 * i) + .004, .55 - .12 * i, seg=5) for i in range(8)]
    with k.level(2, 2):
        r = random.Random(2)
        for x, z, i in plants(R_, (7, 5, 4)[k.lod], 22):
            y = h(x, z)
            if k.far: stand(k, "grass1", x, z, .22, .13, r.uniform(0, 3), (0, 0), "#C9EE80*1.1", y, 1); continue
            a0 = r.uniform(0, 3.1)
            for q in range(5 if k.near else 3): a = a0 + (math.pi if q % 2 else 0) + r.uniform(-.4, .4); leaf3(k, (x, y + .012 * q, z), (math.sin(a) * .55, 1, math.cos(a) * .55), .150 - .012 * q, .030, ("light", "lime")[q % 2], 1.0, .5, tint("#DDEB9C", r.uniform(.90, 1.08)), (.5, 1), (0, .35), 3 if k.near else 2, (0, .9, .7, 0))
    for lv, H, col, tone in ((3, .60, "#C9E39A", (1.0, 1.25)), (4, .96, "#FFFFFF", (.92, 1.18))):
        with k.level(lv, lv):
            r = random.Random(lv * 3)
            for x, z, i in plants(R_, (7, 6, 3)[k.lod], 20 + lv, jz=.2):
                y = h(x, z); hh = H * r.uniform(.88, 1.08); tuft3(k, "corn", x, y, z, hh * .50 * (1, 1.1, 1.5)[k.lod], hh, r, 4, tone, col, .07, (0, 0, 1, .80 if lv == 3 else 1), .38, None, .7)
                if k.near:
                    for q in range(3): a = r.uniform(0, 6.28); leaf3(k, (x, y + hh * (.10 + .16 * q), z), (math.sin(a) * .8, 1, math.cos(a) * .8), hh * .34, .040, ("dark", "broad", "light")[q], 1.1, .5, tint("leaf", r.uniform(1.0, 1.25)), (.45, .95), (.1, .5), 3, (0, 1, .7, 0))
                    if lv == 4 and i % 3 < 2:
                        a = r.uniform(0, 6.28); yy = y + hh * r.uniform(.40, .52)
                        with k.at(x + math.sin(a) * .024, yy, z + math.cos(a) * .024, ry=a, rx=.32): k.lathe([(.012, 0), (.0185, .025), (.0175, .062), (.008, .088)], "#D3A02C", 5, surf="painted", rough=.05); [leaf3(k, (0, -.012, 0), (math.sin(b) * .22, 1, math.cos(b) * .22 + .1), .082, .040, "light", .15, .8, "#E4F3B4*1.1", (.6, 1), (.2, .3), 2, (.5, 1, .1)) for b in (.3, 2.4, 4.5)]
    with k.level(4):
        k.crate(-.60, 0, .87, None if k.near else "kaese", .26, .17, .09, .1); r = random.Random(6)
        if not k.far:
            for i in range(7 if k.near else 4):
                with k.at(-.60 + r.uniform(-.045, .045), .075 + .018 * (not k.near) + .020 * (i > 3), .815 + .032 * (i % 4), ry=r.uniform(-.2, .2), rz=-math.pi / 2): k.lathe([(.010, -.075), (.0175, -.05), (.0180, .02), (.008, .070)], ("#D3A02C", "#DDB044")[i % 2], 7, surf="painted", rough=.05, keep=True); k.spray((0, -.055, 0), (.1, -1, .1), .08, "clump2", i, .4, .5, None, (.7, 1), "#E4F3B4*1.2", (0, 0), 1) if k.near else None

def flowerface(k, c, n, r, bud=False, petal=("#FFFFFF", 1.0)):
    """The head of a sunflower: a swollen dark disc, a collar of petals that bends back, green behind."""
    n = norm(n); X = norm(cross((0, 1, 0), n)); Y = cross(n, X); m = (8, 6, 4)[k.lod]; ox, oy, _, _ = layout.L["sunflower"]; ux, uy, ur = ox + 87.5, oy + 97, 48; P = lambda a, q, o: add(c, add(add(mul(X, math.cos(a) * q), mul(Y, math.sin(a) * q)), mul(n, o)))
    if k.far: k.poly([P(math.pi / 4 + math.pi / 2 * i, r * 1.40, 0) for i in range(4)], [(ux + math.cos(math.pi / 4 + math.pi / 2 * i) * ur * 1.38, uy - math.sin(math.pi / 4 + math.pi / 2 * i) * ur * 1.38) for i in range(4)], "#FFFFFF", "leaf", add(n, (0, .5, 0)), ao=1); return
    e = 1 / math.cos(math.pi / m); f = lambda q, s: (ux + math.cos(q) * ur * s, uy - math.sin(q) * ur * s); rad = lambda q: add(mul(X, math.cos(q)), mul(Y, math.sin(q))); col = tint(*petal); wob = lambda i: .10 * math.sin(i * 2.4 + r * 300) - .10
    for i in range(m):
        a, b = 6.2832 * i / m, 6.2832 * (i + 1) / m; na, nb = add(n, mul(rad(a), .75)), add(n, mul(rad(b), .75)); k.poly([P(0, 0, r * .24), P(a, r * .55, r * .10), P(b, r * .55, r * .10)], [(ux, uy), f(a, .53), f(b, .53)], col, "leaf", [n, na, nb], ao=[1, .72, .72], wind=.5)
        k.poly([P(a, r * .55, r * .10), P(a, r * e, r * wob(i)), P(b, r * e, r * wob((i + 1) % m)), P(b, r * .55, r * .10)], [f(a, .53), f(a, e), f(b, e), f(b, .53)], col, "leaf", [add(n, mul(rad(q), g)) for q, g in ((a, -.15), (a, .30), (b, .30), (b, -.15))], ao=[.62, 1, 1, .62], wind=.5)
        if k.near: g = LEAF["dark"]; gx, gy = layout.L[g[0]][0] + 341, layout.L[g[0]][1] + 335; k.poly([P(0, 0, -r * .36), P(b, r * .74 * e, -r * .04), P(a, r * .74 * e, -r * .04)], [(gx, gy), (gx + 18 * math.cos(b), gy + 26 * math.sin(b)), (gx + 18 * math.cos(a), gy + 26 * math.sin(a))], "#D9E8A8*1.1", "leaf", [add(mul(n, -1), mul(rad(q), .5)) for q in (a, b, a)], ao=.8, wind=.5)
@asset("feld-sonnenblume", 2, 2, "small", seed=21, kind="prop")
def feld_sonnenblume(k):
    k.wob = .004; R_, h = soil(k, 5, .034, .8, seed=21); fringe(k, 21, 22); label(k, "sonnenblume"); cut = .385      # the lower half of the drawn plant ends between two pairs of leaves
    with k.level(1, 1): pegs(k, R_[1], .66, R_[1], -.86); pegs(k, R_[3], .66, R_[3], -.86)
    for lv, H in ((2, .13), (3, .52), (4, .80)):
        with k.level(lv, lv):
            r = random.Random(lv * 5)
            for x, z, i in plants(R_, 6 if lv > 2 else 7, 21 + lv, jz=.2):
                y = h(x, z); hh = H * r.uniform(.80, 1.14); lx, lz = r.uniform(-.05, .05), r.uniform(-.02, .07); at_ = lambda t: (x + lx * t * t, y + hh * t, z + lz * t * t)
                if k.far:
                    stand(k, "sunflower", x, z, .26 * (hh / .5 if lv < 4 else 1), hh, r.uniform(-.6, .6), (0, 0), tint("#FFFFFF", r.uniform(.9, 1.1)), y, 1, (.4, 1), (0, .08, 1, .56))
                    if lv == 4: flowerface(k, add(at_(1), (0, 0, .03)), (.25, .1, 1), .085)
                    continue
                if lv > 2:
                    k.tube([at_(0), at_(.55), at_(1)], [.0115, .0095, .0075], "#7D9150", 4 if k.near else 3, "plaster", keep=True, wind=None); a = r.uniform(0, 3); f = .62 if lv == 3 else .40; c = tint("#F2FDC0", r.uniform(.90, 1.10))
                    for q in range(2): stand(k, "sunflower", x, z, hh * f * 1.40, hh * f, a + 1.57 * q, (0, 0), c, y, 1, (.40, .85), (0, .04, 1, cut), (0, .3))
                    if not k.near: stand(k, "sunflower", x, z, hh * f * 1.5, hh * f, a + .8, (0, 0), c, y + hh * f * .85, 1, (.65, 1), (0, .04, 1, cut), (.2, .5))
                m = {2: 4, 3: 3, 4: 4}[lv] if k.near else (3 if lv == 2 else 0); a0 = r.uniform(0, 6)
                for q in range(m):
                    t = (.50 if lv == 3 else .34) + (.38 if lv == 3 else .52) * q / max(1, m - 1) if lv > 2 else .5 + .1 * q; a = a0 + q * 2.4; s = ((.225 - .11 * max(0, t - .3)) if lv > 2 else .085) * r.uniform(.88, 1.15) * (1 if k.near else 1.4); p = at_(t); leaf3(k, p if lv > 2 else (x, y + .02 + .012 * q, z), (math.sin(a), r.uniform(.05, .40) if lv > 2 else .7, math.cos(a)), s, s * .74, ("sun", "broad", "sun")[q % 3], r.uniform(.30, .62) if lv > 2 else .8, .16, tint("#E2F0B4", r.uniform(.88, 1.12)), (.5, 1), (.1, .55), 3, (.22, .96, .82, 0) if k.near else None)
                back = lv == 4 and i % 7 == 3; yaw = .30 + r.uniform(-.55, .55) + (2.2 if back else 0); n_ = (math.sin(yaw), r.uniform(-.34, .12), math.cos(yaw)); c = add(at_(1), (n_[0] * .030, .004, n_[2] * .030))
                if lv == 4: flowerface(k, c, n_, r.uniform(.068, .098), petal=("#FFFFFF", r.uniform(.92, 1.10)))
                if lv == 3:      # the bud: green leaves folded round a first glimpse of yellow
                    b0 = at_(1); k.ball(.032, "#8DA24C", b0[0], b0[1] + .010, b0[2], sy=.72, seg=4, surf="plaster", keep=True); (k.ball(.025, "#D0B23C", b0[0], b0[1] + .026, b0[2], sy=.72, seg=4, surf="plaster", keep=True) if k.near else None)
                    if k.near: [leaf3(k, add(b0, (0, .002, 0)), (math.sin(b), .42, math.cos(b)), .062, .044, "light", -.95, .35, tint("#DCEBA4", 1 + .12 * (q % 2)), (.6, 1), (.4, .5), 2, (.5, 1, 0)) for q, b in enumerate(6.2832 * v / 4 + i for v in range(4))]
    with k.level(4):       # seeds are gathered in a basket; one ripe head lies beside it
        basket(k, -.58, .87, .085, .075, .4)
        if not k.far: k.disc(.070, "#8A7E74", -.58, .062, .87, 10, surf="gravel"); flowerface(k, (-.38, .030, .88), (.3, 1, .35), .080)

@asset("feld-kuerbis", 2, 2, "small", seed=22, kind="prop")
def feld_kuerbis(k):
    H5 = [(-.52, .30), (.10, .42), (.58, .02), (-.18, -.20), (-.62, -.58), (.36, -.60)]
    mound = lambda x, z: sum(.050 * math.exp(-((x - a) ** 2 + (z - b) ** 2) / .018) for a, b in H5)
    k.wob = .004; R_, h = soil(k, 5, .012, 1, seed=22, rough=.014, extra=mound, nz=11); fringe(k, 22, 22); label(k, "kuerbis")
    with k.level(1, 1): [k.bar((a + .02, -.02, b), (a + .025, .15, b + .01), .012, .012, "#9A8464", "timber", keep=k.near) for a, b in H5] if not k.far else None
    vine = lambda i, t: (H5[i][0] + math.sin(i * 1.9 + .6) * .46 * t + .05 * math.sin(t * 7 + i), H5[i][1] + math.cos(i * 1.9 + .6) * .40 * t + .05 * math.cos(t * 6 + i)); ins = lambda p: (max(-.84, min(.84, p[0])), max(-.86, min(.64, p[1])))
    G = [(-.30, .50, .120), (.34, .52, .138), (.74, .26, .098), (-.74, .20, .108), (.08, .06, .118), (-.46, -.30, .125), (.62, -.40, .130), (-.10, -.66, .105)]; ORANGE = ("#BF6012", "#C97420", "#AF5210", "#C2882E")
    for lv in (2, 3, 4):
        with k.level(lv, lv):
            r = random.Random(lv * 9)
            for i, (a, b) in enumerate(H5):
                if lv == 2:      # four leaves on short stalks
                    for q in range(4 if k.near else 3): w = q * 1.57 + i; ln = .030 + .012 * (q % 2); c = (a + math.sin(w) * ln, h(a, b) + .040 + .010 * (q % 3), b + math.cos(w) * ln); pad(k, c, w, .070 * r.uniform(.8, 1.15) * (1, 1.1, 1.5)[k.lod], r, tint("#EFFCA6", r.uniform(1.0, 1.2)), .1); k.tube([(a, h(a, b), b), c], .0045, "#93A85A", 3, "plaster", keep=True) if k.near else None
                    continue
                if not k.far: pts = [ins(vine(i, t / 6)) for t in range(7)]; k.tube([(x, h(x, z) + .012, z) for x, z in pts], [.011, .010, .009, .008, .007, .006, .004], "#7F9450", 4, "plaster", keep=k.near)
                n = (11 if lv == 4 else 13, 8, 6)[k.lod]
                for q in range(n):
                    t = (q + r.random()) / n; x0, z0 = vine(i, t); sd = 1 if q % 2 else -1; w = i * 1.9 + .6 + sd * r.uniform(.9, 1.9); o = r.uniform(.03, .16); x, z = ins((x0 + math.sin(w) * o, z0 + math.cos(w) * o)); s = r.uniform(.088, .130) * (1, 1.25, 1.45)[k.lod]
                    if lv == 4 and any(math.hypot(x - a_, z - b_) < s_ * .85 for a_, b_, s_ in G) and q % 3: continue      # leaves leave the fruit in view
                    y = h(x, z) + r.uniform(.050, .135); pad(k, (x, y, z), w + r.uniform(-.6, .6), s, r, tint("#EFFCA6" if lv == 3 or q % 4 else "#F6DE7C", r.uniform(.82, 1.12)), r.uniform(-.30, .20))
                    if k.near and q % 3 == 0: x1, z1 = ins((x0, z0)); k.tube([(x1, h(x1, z1) + .01, z1), (x, y - .006, z)], .0045, "#8FA25E", 3, "plaster", keep=True)
            if lv == 3:
                for i, (x, z, s) in enumerate(G[:7] if not k.far else G[:4]): gourd(k, x, h(x, z) - .008, z, s * .54, ("#6F8040", "#8A8C40")[i % 2], .1, i, i, (.12, .45, .72, .92))
                if k.near:
                    for i in range(8): x, z = ins(vine(i % 6, .3 + .08 * i)); y = h(x, z) + .11; [leaf3(k, (x, y, z), (math.sin(q * 1.2566) * .7, 1, math.cos(q * 1.2566) * .7), .066, .036, "light", .5, .3, "#F5B82A*1.8", (.8, 1), (.1, .2), 2) for q in range(5)]
            if lv == 4: [gourd(k, x, h(x, z) - .012, z, s, ORANGE[i % 4], r.uniform(-.2, .2), i * 1.3, i) for i, (x, z, s) in enumerate(G)]
    with k.level(4): gourd(k, -.62, -.004, .88, .095, "#BF6012", .05, .6, 3); (gourd(k, -.43, -.004, .89, .066, "#CFA24A", .0, 1.6, 5) if not k.far else None)

@asset("feld-hafer", 2, 2, "small", seed=23, kind="prop")
def feld_hafer(k):
    k.wob = .004; R_, h = soil(k, 7, .022, seed=23, rough=.010); fringe(k, 23, 26); label(k, "hafer")
    with k.level(1, 1): pegs(k, R_[2], .62, R_[2], -.82); pegs(k, R_[4], .62, R_[4], -.82)
    with k.level(2, 2): seedrows(k, R_, .105, "grass2", y=h, seed=9, w=.15, color="#A8DDA0", tone=(.95, 1.2))
    with k.level(3, 3): cereal(k, "oats", .34, False, 23, (.82, 1.10), "#A6D49A", thick=1.08, under=("grass", "#CFE8C0*1.30"), lie=.62)
    with k.level(4, 4):
        cereal(k, "oats", .44, True, 23, (.90, 1.18), gold="#FFF2CE", thick=1.08, under=("straw", "#FFF6E0*1.45"), lie=.62); r = random.Random(9)
        for i, (x, z) in enumerate(((-.30, .70), (.40, .71), (.88, -.1), (-.90, .05), (-.89, -.60), (.10, .70))[:6 if k.near else 3 if k.lod == 1 else 0]): [stand(k, "daisy", x + r.uniform(-.07, .07), z + r.uniform(-.02, .02), .11, r.uniform(.13, .19), r.uniform(0, 3) + q * 1.4, (r.uniform(-.15, .15), r.uniform(-.1, .2)), "#EFE8D6*.92", 0, 1, (.5, 1)) for q in range(2 if k.near else 1)]
        for i in range(3): a = i * 2.094 + .5; sheaf(k, "oats", -.68 + math.sin(a) * .068, .86 + math.cos(a) * .060, .37, a + math.pi, .20, "#FFF6DC", seed=i)      # three sheaves lean together to dry

# ---------- fruit trees, more bushes ----------
def fruittree(k, seed, H, r0, first, R, lobes, pics, size, tone, fruit, nf, count, bark="#FFFFFF", lean=.3, inc=(1.25, .5), flat=.85, levels=(1, .40, .12)):
    """An old garden tree: a crooked trunk that forks low, limbs that carry cushions of leaves, fruit on their undersides."""
    r = random.Random(seed); T_ = pathway(r, (0, -.03, 0), (r.uniform(-1, 1) * lean, 1, r.uniform(-1, 1) * lean), H * .78, 9, .25, .55); k.block(-r0 * 1.2, r0 * 1.2, -r0 * 1.2, r0 * 1.2); ph = r.uniform(0, 6); fl = lambda a, i: 1 + .55 * (.55 + .45 * math.cos(4 * a + ph)) * math.exp(-i * 1.3) + .07 * math.cos(3 * a + ph + i)
    with k.having(moss=1.2, dirt=.5): k.tube(T_, [r0 * (1 - .78 * (i / 9) ** .8) for i in range(10)], bark, 9, "bark", flare=fl if k.lod < 2 else None, keep=True, wind=[.1 * (i / 9) ** 2 for i in range(10)])
    L = []; a0 = r.uniform(0, 6)
    for i in range(lobes):
        f = i / max(1, lobes - 1); y0 = first + (H * .76 - first) * f ** 1.15; t = min(.98, max(0, y0 / (H * .78))); q = int(t * 9); p = lerp(T_[min(8, q)], T_[min(9, q + 1)], t * 9 - q); a = a0 + i * 2.39996 + r.uniform(-.2, .2); e = inc[0] + (inc[1] - inc[0]) * f; d = (math.sin(a) * math.sin(e), math.cos(e), math.cos(a) * math.sin(e)); ln = R * (1 - .52 * f) * r.uniform(.88, 1.08); P = pathway(r, p, d, ln * .82, 5, .35, .8); br = r0 * (.52 - .26 * f)
        if not k.far or i < 3:
            with k.having(moss=1.0): k.tube(P, [br, br * .74, br * .54, br * .38, br * .22, br * .10], bark, 6, "bark", wind=[.1, .2, .3, .35, .4, .5])
        L.append((P[5][0], P[5][1] + .02, P[5][2], R * (.42 - .08 * f) * r.uniform(.9, 1.12)))
        if f < .85: m = lerp(P[1], P[3], r.uniform(.2, .8)); L.append((m[0] + r.uniform(-.05, .05), m[1] + R * (.14 + .10 * f), m[2] + r.uniform(-.05, .05), R * .36 * r.uniform(.85, 1.1)))
    top = T_[9]; L.append((top[0], top[1] + .02, top[2], R * .36)); L.sort(key=lambda l: -l[3]) if k.far else None; F_ = L[:9] if k.far else L; mid = (T_[5][0], first + (H - first) * .42, T_[5][2]); cushions(k, F_, pics, size, mid, tone, count=count, seed=seed, low=-.75, loose=.30, wind=.7, keep=levels, grow=(1, 1.45, 3.0))
    if k.far: return
    n = 0; want = nf if k.near else nf // 3; i = 0        # fruit hangs all round, half hidden in the leaves
    while n < want and i < 400:
        i += 1; l = L[i % len(L)]; a = i * 2.39996; t = r.uniform(-.80, .45); e = math.sqrt(1 - t * t); o = l[3] * r.uniform(.84, .96); c = (l[0] + math.sin(a) * e * o, l[1] + t * o, l[2] + math.cos(a) * e * o)
        if min(math.dist(c, q[:3]) / q[3] for q in L if q is not l) < .95: continue
        fruit(k, *c, n, r); n += 1
def apple(k, x, y, z, i, r, s=1):
    c = ("#8E2620", "#9A3524", "#7E2222", "#A9622E")[i % 4]; k.ball(.0275 * s, c, x, y, z, sy=.90, seg=7, surf="painted", keep=True)
    if k.near and i % 2 == 0: k.tube([(x, y + .022 * s, z), (x + .004, y + .045 * s, z)], .0028, "#5A4632", 3, keep=True)
def pear(k, x, y, z, i, r, s=1):
    k.lathe([(0, -.030 * s), (.020 * s, -.022 * s), (.025 * s, -.004 * s), (.018 * s, .016 * s), (.009 * s, .032 * s), (0, .038 * s)], ("#C2A83E", "#B5A744", "#C99B40")[i % 3], 7, x, y, z, surf="painted", cap=False, keep=True)
@asset("obstbaum", 1, 1, "small", seed=41, colors=dict(leaf="#FFFFFF"), kind="tree")
def obstbaum(k):
    """An apple tree, low and wide, with windfalls in the grass."""
    fruittree(k, 6, 1.62, .074, .50, .70, 10, ("beech1", "linden", "beech0"), .240, (.84, 1.20), apple, 34, 33, lean=.14); r = random.Random(1)
    if k.near: [apple(k, math.sin(a) * o, .020, math.cos(a) * o, i * 2 + 1, r, .95) for i, (a, o) in enumerate(((.6, .32), (1.3, .20), (2.9, .36), (4.6, .27)))]
    k.tufts([(.08, .06), (-.09, .02), (.02, -.10), (.30, .22)], h=.10)
@asset("obstbaum2", 1, 1, "small", seed=42, colors=dict(leaf="#FFFFFF"), kind="tree")
def obstbaum2(k):
    """A pear tree: tall, narrow, its limbs climbing steeply."""
    fruittree(k, 15, 2.16, .066, .58, .58, 9, ("beech0", "birch", "beech1"), .225, (.90, 1.22), pear, 28, 29, inc=(.80, .30), lean=.12); r = random.Random(1)
    if k.near: [pear(k, math.sin(a) * o, .022, math.cos(a) * o, i, r, .95) for i, (a, o) in enumerate(((.9, .26), (3.3, .22), (5.0, .31)))]
    k.tufts([(.08, .06), (-.09, .02), (.02, -.10), (-.28, .20)], h=.10)

@asset("busch2", 1, 1, "small", seed=32, colors=dict(leaf="#FFFFFF"), kind="tree")
def busch2(k):
    """A wild rose: low and broad, arching shoots, full of blossoms."""
    k.block(-.22, .22, -.18, .18); canes(k, 6, .26, .24, .010, 7, "#8C8258"); L = [(0, .26, 0, .21), (-.22, .20, .03, .17), (.21, .22, -.03, .18), (.08, .16, .19, .16), (-.12, .15, .20, .14), (-.06, .17, -.20, .16), (.17, .13, .14, .12), (-.31, .12, -.08, .11), (.12, .36, -.06, .13), (.31, .13, .06, .11)]
    cushions(k, L, ("shrub", "rose", "shrub"), .215, (0, .12, 0), (.86, 1.20), count=20, seed=8, loose=.32)
    if not k.far:       # whole blossoms on the outside: petals of their own
        r = random.Random(4)
        for i in range(13 if k.near else 6): l = L[i % len(L)]; a = r.uniform(0, 6.28); t = r.uniform(.05, .85); e = math.sqrt(1 - t * t); d = (math.sin(a) * e, t, math.cos(a) * e); fleck(k, add(l[:3], mul(d, l[3] * 1.10)), d, .125 if k.near else .19, "rose", r.uniform(-1, 1), l[:3], (.9, 1), "#FFF2F2*1.15", (.2, .4), .2)
    k.tufts([(.33, .16), (-.34, .14), (.04, .36), (-.15, -.33)], h=.10)
@asset("busch3", 1, 1, "small", seed=33, colors=dict(leaf="#FFFFFF"), kind="tree")
def busch3(k):
    """A copper barberry: upright shoots of small leaves, bronze where the sun gets in, dark wine red in the shade."""
    k.block(-.16, .16, -.16, .16); canes(k, 7, .15, .52, .0085, 9, "#A88C74"); L = [(0, .44, 0, .15), (.14, .56, .05, .12), (-.14, .54, -.05, .13), (.02, .68, -.10, .11), (-.05, .60, .13, .11), (.12, .36, -.14, .14), (-.15, .32, .10, .15), (.16, .28, .12, .14), (-.08, .20, -.14, .14), (.02, .17, .12, .15), (.12, .15, -.05, .14), (-.13, .15, .03, .14), (-.15, .66, .03, .10), (.16, .67, -.01, .10), (.05, .78, .03, .10), (-.05, .72, -.03, .10)]
    cushions(k, L, ("shrub",), .150, (0, .16, 0), (.88, 1.22), ("#FF7A78*1.60", "#FF8670*1.62", "#FF747C*1.55", "#FF8A76*1.62"), count=22, seed=12, loose=.55, low=-.60, stick=(.35, .75), dark=.92); k.tufts([(.25, .12), (-.24, .16), (-.05, -.27), (.08, .28)], h=.11)

# ---------- flower beds ----------
def cobblering(k, n, rx, rz, seed, h=.080, d=.085, surf="rock"):
    """Field stones set in a ring, each turned its own way."""
    r = random.Random(seed); m = n if k.lod < 2 else 6
    for i in range(m):
        a = 6.2832 * (i + r.uniform(-.10, .10)) / m; L = 6.2832 * (rx + rz) / 2 / m * r.uniform(1.0, 1.18)
        with k.at(math.sin(a) * rx, 0, math.cos(a) * rz, ry=a + r.uniform(-.15, .15)): k.rock(0, 0, 0, L, h * r.uniform(.8, 1.25), d * r.uniform(.85, 1.2), ("#FFFFFF", "#E9DFCF", "#D8DAD6")[i % 3], i + seed, surf, 2 if k.near else 1, .20, .22, .8)
def mound(k, rx, rz, h, y=0, n=12, color="#FFFFFF"):
    """Heaped soil inside a bed."""
    n = n if k.near else 8 if k.lod == 1 else 5; S = 1.0; ring = lambda f, yy: [(math.sin(6.2832 * i / n) * rx * f, yy, math.cos(6.2832 * i / n) * rz * f) for i in range(n)]; A, B = ring(1, y), ring(.55, y + h * .8)
    for i in range(n):
        j = (i + 1) % n; k.poly([A[i], A[j], B[j], B[i]], [(p[0], p[2]) for p in (A[i], A[j], B[j], B[i])], color, "soil", [norm((p[0], .5, p[2])) for p in (A[i], A[j])] + [norm((p[0] * .5, .6, p[2] * .5)) for p in (B[j], B[i])]); k.poly([B[i], B[j], (0, y + h, 0)], [(p[0], p[2]) for p in (B[i], B[j], (0, 0, 0))], color, "soil", (0, 1, 0))
def flowers(k, name, x, z, y, w, h, r, n=2, tone=(.95, 1.15), color="#FFFFFF", lean=.2, crop=(0, 0, 1, 1)): tuft3(k, name, x, y, z, w, h, r, n, tone, color, lean, crop, .45, 1, .4)
@asset("blumenbeet", 1, 1, "small", seed=51, kind="prop")
def blumenbeet(k):
    """Round, ringed with field stones: a cottage mixture, tall in the middle."""
    k.wob = .003; cobblering(k, 13, .375, .375, 3) if not k.far else k.lathe([(.42, -.01), (.40, .07), (.34, .06)], "#FFFFFF", 18, surf="rock", cap=False, keep=True); mound(k, .345, .345, .060, .030); r = random.Random(5)
    for i in range((30, 14, 8)[k.lod]):
        o = .30 * math.sqrt((i + .5) / (30, 14, 8)[k.lod]); a = i * 2.39996; q = o / .30; nm, w, h = (("tulip", .17, .25), ("poppy", .17, .27), ("lavender", .17, .24))[i % 3] if q < .55 else (("row:mix", .165, .155), ("daisy", .16, .145), ("row:mix", .165, .155))[i % 3]
        flowers(k, nm, math.sin(a) * o, math.cos(a) * o, .080 - .045 * q * q, w * (1, 1.25, 2.0)[k.lod], h, r, 2, crop=(.25 * (i % 3), 0, .25 * (i % 3) + .5, 1) if nm == "row:mix" else (0, 0, 1, 1))
    k.tufts([(.41, .10), (-.36, .24), (.10, -.42), (-.25, -.34)], h=.08)
@asset("blumenbeet2", 1, 1, "small", seed=52, kind="prop")
def blumenbeet2(k):
    """A raised bed of old boards: rows of tulips behind a border of daisies."""
    k.wob = .003; W, D, H = .82, .50, .15; r = random.Random(6)
    for sz in (-1, 1):
        for q in range(2 if not k.far else 0): k.bar((-W / 2 + r.uniform(-.008, .008), .038 + q * .074, sz * D / 2), (W / 2 + r.uniform(-.008, .008), .038 + q * .074, sz * D / 2), .026, .070, ("#94805F", "#85735A")[q], "timber", (0, 1, 0), .006, .003, .4, keep=True, caps="flat")
        if k.far: k.bar((-W / 2, .075, sz * D / 2), (W / 2, .075, sz * D / 2), .026, .142, "#8C7A5E", "timber", (0, 1, 0), keep=True, caps=False, hide="-z")
    for sx in (-1, 1):
        k.bar((sx * W / 2, .075, -D / 2), (sx * W / 2, .075, D / 2), .026, .142, "#8C7A5E", "timber", (0, 1, 0), .006, .002, .4, keep=True, caps=False)
        for sz in (-1, 1): k.box(.046, .185, .046, "#7A6A52", sx * (W / 2 - .008), -.01, sz * (D / 2 - .008), surf="timber", vert=True, keep=k.near, wob=0, hide="-y")
    k.poly([(-W / 2, .118, D / 2), (W / 2, .118, D / 2), (W / 2, .118, -D / 2), (-W / 2, .118, -D / 2)], [(0, 0), (W, 0), (W, D), (0, D)], "#FFFFFF", "soil", (0, 1, 0))
    for j, (z, nm, w, h) in enumerate(((-.16, "tulip", .20, .29), (-.02, "tulip", .19, .25), (.10, "daisy", .17, .165))):
        n = (7, 4, 3)[k.lod]
        if k.far and j == 1: continue
        for i in range(n): flowers(k, nm, -.34 + .68 * (i + .5 + r.uniform(-.15, .15)) / n, z + r.uniform(-.02, .02), .115, w * (1, 1.4, 2.2)[k.lod], h, r, 2)
    if not k.far: [stand(k, "row:mix", -.34 + .085 * i, .195 + .012 * (i % 2), .115 * (1 if k.near else 1.6), .105 + .02 * (i % 3), .5 * (i % 3 - 1), (.1 * (i % 3 - 1), .22), "#FFFFFF", .108, 1, (.6, 1), (.17 * (i % 4), 0, .17 * (i % 4) + .48, 1), (0, .2)) for i in range(9) if k.near or i % 2 == 0]
    k.tufts([(-.44, .22), (.45, -.10), (-.10, .31), (.28, -.30), (-.46, -.25)], h=.09)
@asset("blumenbeet3", 1, 1, "small", seed=53, kind="prop")
def blumenbeet3(k):
    """Half a wine barrel full of geraniums, two clay pots beside it."""
    k.wob = .003; r = random.Random(7); P = [(.185, -.005), (.212, .07), (.226, .15), (.224, .215), (.206, .215)] if not k.far else [(.190, -.005), (.226, .215)]; m = 16 if k.near else 8 if k.lod == 1 else 6
    for (r0, y0), (r1, y1) in zip(P, P[1:]):
        for i in range(m):
            a, b = 6.2832 * i / m, 6.2832 * (i + 1) / m; q = ((r0, y0, a), (r0, y0, b), (r1, y1, b), (r1, y1, a)); lift = .004 * (i % 2) if k.near else 0; k.poly([(math.sin(t) * (o + lift), y, math.cos(t) * (o + lift)) for o, y, t in q], [(y * 1.4 + i * .37, (0 if t == a else .10) + i * .19) for o, y, t in q], ("#8A6A48", "#7C5E40", "#94744F")[i % 3], "timber", [norm((math.sin(t), (0 if y1 > y0 + .001 else 1), math.cos(t))) for o, y, t in q], wear=.5 if y1 == y0 else 0)
    for y, o in ((.045, .2085), (.165, .2300)) if not k.far else (): k.lathe([(o - .003, -.012), (o + .002, -.011), (o + .003, .011), (o - .002, .012)], IRON, m, 0, y, 0, cap=False, keep=k.lod < 2)
    k.disc(.205, "#FFFFFF", 0, .195, 0, 12, surf="soil")
    for i in range((13, 7, 5)[k.lod]):
        n = (13, 7, 5)[k.lod]; o = .165 * math.sqrt((i + .3 * (k.lod < 2)) / n); a = i * 2.39996; flowers(k, "row:red", math.sin(a) * o, math.cos(a) * o, .195, .22 * (1, 1.2, 1.5)[k.lod], .20 - .04 * o / .16, r, 2 if k.lod < 2 else 4, crop=(.12 * (i % 4), 0, .12 * (i % 4) + .5, 1), lean=.35)
    if not k.far:
        for i in range(10 if k.near else 5): a = 6.2832 * i / (10 if k.near else 5) + .2; stand(k, "row:red", math.sin(a) * .190, math.cos(a) * .190, .17, .150, a, (math.sin(a) * .38, math.cos(a) * .38), "#FFFFFF", .180, 1, (.6, 1), (.1 * (i % 5), 0, .1 * (i % 5) + .5, 1), (0, .3))
    if not k.far: k.pot(.30, .16, "daisy", .80); k.pot(-.29, .20, "lavender", .92)
    k.tufts([(.20, -.14), (-.23, -.08), (.05, .26), (.36, .06)], h=.09)
@asset("blumenbeet4", 1, 1, "small", seed=54, kind="prop")
def blumenbeet4(k):
    """An old wooden wheelbarrow, planted with lavender and roses."""
    k.wob = .003; r = random.Random(8); C1, C2 = "#8E7A5C", "#7B694F"
    with k.at(0, 0, 0, ry=-.35):
        for sz in (-1, 1): k.bar((-.44, .235, sz * .115), (.34, .100, sz * .050), .026, .030, C2, "timber", (0, 1, 0), .005, .002, .4, keep=True, caps="flat" if k.near else False); k.bar((-.17, .185, sz * .10), (-.19, -.01, sz * .135), .026, .026, C2, "timber", (0, 0, 1), .004, .001, .4, keep=k.lod < 2, caps=False)
        with k.at(.335, .098, 0, rx=math.pi / 2):    # the wheel, forged tyre and spokes
            k.lathe([(.082, -.013), (.098, -.013), (.098, .013), (.082, .013), (.082, -.013)], IRON, 14, cap=False, keep=k.lod < 2); k.lathe([(.022, -.026), (.026, -.010), (.026, .010), (.022, .026)], C2, 8, surf="timber")
            if not k.far: [k.bar((math.sin(a) * .02, 0, math.cos(a) * .02), (math.sin(a) * .086, 0, math.cos(a) * .086), .014, .014, C1, "timber", (0, 1, 0), .003, 0, 1, caps=False, keep=k.near) for a in (i * 1.0472 for i in range(6))]
        A = [(-.24, .205, .135), (.17, .135, .105), (.17, .135, -.105), (-.24, .205, -.135)]; B = [(-.30, .350, .200), (.26, .290, .165), (.26, .290, -.165), (-.30, .350, -.200)]
        for i in range(4):
            j = (i + 1) % 4; f = [A[i], A[j], B[j], B[i]]; L = math.dist(A[i], A[j]); k.poly(f, [(0, 0), (L * 1.2, 0), (L * 1.2, .22), (0, .22)], C1, "planks", wear=[0, 0, .8, .8]); g = [lerp(p, (0, .25, 0), .06) for p in f]; k.poly(g[::-1], [(0, .22), (L * 1.2, .22), (L * 1.2, 0), (0, 0)], C2, "planks"); k.poly([B[i], B[j], g[2], g[3]], [(0, 0), (L, 0), (L, .02), (0, .02)], C1, "planks", (0, 1, 0), wear=.8)
        S_ = [lerp(a, b, .80) for a, b in zip(A, B)]; k.poly(S_, [(p[0], p[2]) for p in S_], "#FFFFFF", "soil", (0, 1, 0))
        for i in range((15, 8, 3)[k.lod]):
            n = (15, 8, 3)[k.lod]; u, v = ((i * .618) % 1 - .5), ((i + .5) / n - .5); x, z = v * .50 - .02, u * .28; y = .315 - .10 * (x + .02); nm, w, h = (("lavender", .17, .215), ("rose", .17, .17), ("daisy", .15, .15))[i % 3]; flowers(k, nm, x, z, y, w * (1, 1.25, 1.8)[k.lod], h, r, 2, lean=.35)
    k.tufts([(.30, .13), (-.10, .20), (-.20, -.13), (.36, .02), (.10, -.18)], h=.09)

# ---------- wild things ----------
@asset("beerenstrauch", 1, 1, "small", seed=61, kind="prop")
def beerenstrauch(k):
    """Wild blueberries; level 1: small green berries, 2: the first are blue, 3: bunches everywhere, a basket stands ready."""
    k.block(-.18, .18, -.18, .18); L = [(0, .22, 0, .16), (.17, .16, .07, .13), (-.17, .17, -.03, .14), (.05, .15, -.17, .13), (-.06, .13, .18, .12), (.10, .30, -.04, .10), (-.09, .31, .05, .10), (.24, .10, -.10, .09), (-.26, .10, .12, .09), (.05, .09, .17, .11)]; canes(k, 5, .16, .18, .006, 3, "#A98C72"); cushions(k, L, ("shrub",), .150, (0, .08, 0), (.95, 1.30), "#F2FFD2", count=18, seed=9, loose=.35, stick=(.6, .95)); GR, BL = ("#8E9E58", "#A7A964", "#A98A70"), ("#39404F", "#4A5266", "#2F3442", "#59566E")
    def bunches(lo, hi, cols, s, m=5):
        for i in range(lo, hi):      # berries hang in bunches under the tips of the twigs
            r = random.Random(i * 7 + 1); l = L[i % len(L)]; a = i * 2.39996 + .8; t = r.uniform(-.05, .80); e = math.sqrt(1 - t * t); o = l[3] * 1.10; c = (l[0] + math.sin(a) * e * o, max(.045, l[1] + t * o), l[2] + math.cos(a) * e * o); X = (math.cos(a), 0, -math.sin(a))
            for q in range(m if k.near else 1): u, v = ((0, 0), (1.5, .5), (-1.4, .7), (.8, -1.4), (-.8, -1.5))[q]; g = s * r.uniform(.85, 1.15) * (1 if k.near else 1.9); bead(k, add(c, add(mul(X, u * s), (0, v * s, 0))), g, cols[(i + q) % len(cols)])
    if not k.far:
        with k.level(1, 1): bunches(0, 9, GR, .0095, 4)
        with k.level(2, 2): bunches(0, 6, (*BL, GR[2]), .0125); bunches(6, 12, GR, .0105, 3)
        with k.level(3):
            bunches(0, 16, BL, .0140); basket(k, .32, .30, .068, .060, .5); k.disc(.056, "#2C3140", .32, .042, .30, 8, surf="painted"); [bead(k, (.32 + math.sin(i * 2.4) * .0145 * i ** .55, .048 + .007 * (i < 4), .30 + math.cos(i * 2.4) * .0145 * i ** .55), .0135, BL[i % 4]) for i in range(12 if k.near else 0)]
    r = random.Random(3); [fern(k, x, z, s, r, n=6) for x, z, s in ((-.31, .29, .80), (.34, -.24, .7), (-.34, -.20, .75))[:3 if k.near else 1 if k.lod else 0]]; k.tufts([(.10, .33), (-.16, -.33), (.22, .22)], h=.08)
def cep(k, x, z, s, y=0, tilt=0, seed=0):
    """A cep: thick pale stem, brown cap with a light underside."""
    with k.at(x, y - .006, z, ry=seed * 1.7, rx=tilt): m = 9 if k.near else 6; k.lathe([(.024 * s, 0), (.030 * s, .016 * s), (.019 * s, .062 * s)], "#D9CBB0", m, surf="plaster", cap=False, keep=k.lod < 2, rough=.05); k.lathe([(.017 * s, .058 * s), (.048 * s, .055 * s)], "#CDBD8E", m, surf="plaster", cap=False, keep=k.lod < 2); k.lathe([(.048 * s, .055 * s), (.0525 * s, .064 * s), (.044 * s, .082 * s), (.024 * s, .094 * s), (0, .097 * s)], ("#7A4C2C", "#8A5833", "#6B4227")[seed % 3], m, surf="painted", cap=False, keep=k.lod < 2, rough=.05)
def chanterelle(k, x, z, s, y=0, tilt=0, seed=0):
    with k.at(x, y - .006, z, ry=seed * 1.3, rx=tilt): m = 8 if k.near else 5; k.lathe([(.008 * s, 0), (.011 * s, .024 * s), (.022 * s, .046 * s), (.040 * s, .058 * s), (.036 * s, .061 * s), (.012 * s, .048 * s)], ("#C98A2C", "#D39A38")[seed % 2], m, surf="plaster", cap=False, keep=k.near, rough=.22)
@asset("pilzstelle", 1, 1, "small", seed=62, kind="prop")
def pilzstelle(k):
    """An old stump in the moss with ferns; ceps and chanterelles come back one after the other (level = ripe + 1)."""
    k.block(-.30, -.04, -.27, -.01); r = random.Random(3); cx, cz = -.17, -.14; stump(k, cx, cz, .118, .165, 5)
    for i in range((14, 5, 2)[k.lod]):       # moss cushions, on the ground and over the roots
        a = i * 2.39996; o = .05 + .085 * math.sqrt(i); x, z = -.02 + math.sin(a) * o, .02 + math.cos(a) * o; w = r.uniform(.15, .23) * (1, 1.6, 2.4)[k.lod]; q = r.uniform(0, 6); C, S = math.cos(q) * w / 2, math.sin(q) * w / 2; y = .008 + .002 * (i % 5); P = [(x - C - S, y, z + S - C), (x - C + S, y, z + S + C), (x + C + S, y, z - S + C), (x + C - S, y, z - S - C)]; k.poly(P, k.cell("moss"), tint("#F2FFC0", r.uniform(1.0, 1.35)), "leaf", (0, 1, 0), ao=.9)
    if k.near: [fleck(k, (cx + math.sin(a) * .135, .035 + .05 * (i % 3), cz + math.cos(a) * .135), (math.sin(a), .5, math.cos(a)), .12, "moss", i, (cx, 0, cz), (.7, 1), "#F2FFC0*1.2", (0, 0), .1) for i, a in enumerate((.3, 1.1, 2.0, 2.9, 4.4, 5.5))]
    for x, z, s in ((.24, -.24, 1.0), (-.36, .10, .75), (.02, -.33, .85), (.37, .02, .62))[:(4, 3, 1)[k.lod]]: fern(k, x, z, s, r, n=8 if s > .8 else 6)
    k.tufts([(-.33, -.30), (.36, .24), (-.20, .37)], h=.085)
    spots = [(.06, .10, 1.05, 0), (.19, .03, .95, 1), (-.13, .20, .9, 1), (.24, .22, .95, 0), (-.27, .12, .70, 0), (.03, -.03, .85, 1), (-.01, .31, .72, 0), (.30, -.09, .95, 1), (.13, .29, .85, 1)]
    if k.far: return
    with k.level(1, 1): cep(k, .06, .10, .45); chanterelle(k, .19, .03, .5)
    for lv, lo, hi in ((2, 0, 4), (3, 4, 6), (4, 6, 9)):
        with k.level(lv):
            for i in range(lo, hi): x, z, s, kind = spots[i]; (chanterelle if kind else cep)(k, x, z, s, .004, r.uniform(-.14, .14), i); (chanterelle(k, x + .045, z + .022, s * .62, .004, .15, i + 1) if kind and k.near else None)
@asset("schilf", 1, 1, "small", seed=63, kind="prop", ground=False)
def schilf(k):
    """Reed with bulrushes; stands in water or at its edge."""
    r = random.Random(5)
    for i in range((17, 7, 5)[k.lod]): a = i * 2.39996; o = .068 * math.sqrt(i); h = r.uniform(.55, .95) * (1 - .28 * o / .28); u = r.choice((0, .25, .42)) if k.near else 0; tuft3(k, "reed", math.sin(a) * o, -.03 - .03 * r.random(), math.cos(a) * o, h * (.27 if k.near else .44) * (1, 1.2, 1.7)[k.lod], h, r, 2 if k.lod < 2 else 3, (.92, 1.28), "#FFFFFF", .24, (u, 0, u + .58, 1) if k.near else (0, 0, 1, 1), ao=.35, segs=2 if k.near else 1, wind=.8)
    if k.near:
        for i in range(7): a = i * .9; o = r.uniform(.16, .30); d = (math.sin(a) * .7, 1, math.cos(a) * .7); leaf3(k, (math.sin(a) * .10, 0, math.cos(a) * .10), d, r.uniform(.32, .5), .026, "lime", .9, .5, "#D8DDA0", (.45, 1), (0, .7), 3, (.8, 1, .7, 0))

@asset("stein", 1, 1, "small", seed=71, kind="prop")
def stein(k):
    """A boulder that the ice has left: split on one side, moss on its back, a broken piece at its foot."""
    k.block(-.27, .26, -.19, .19)
    with k.at(0, 0, 0, ry=.25): crag(k, -.02, 0, -.02, .60, .42, .44, 4, 8, [((.55, .80, .25), .74), ((-.75, .45, .45), .80), ((-.2, .25, 1), .80), ((.9, -.05, .5), .78), ((-.4, 1, -.5), .70), ((.2, .3, -1), .82), ((-1, -.1, -.3), .84)])
    if not k.far: crag(k, .27, 0, .17, .20, .15, .16, 9, 4, 5, "#F2ECE2"); crag(k, -.20, 0, .235, .11, .08, .09, 12, 3, 4) if k.near else None
    k.tufts([(-.29, .10), (.12, .25), (.36, .06), (-.10, -.25), (-.26, -.12), (.18, .30)], h=.10)
@asset("stein2", 1, 1, "small", seed=72, kind="prop")
def stein2(k):
    """Slabs that have slid over each other, fern in the gap."""
    k.block(-.32, .32, -.20, .22)
    with k.at(-.12, 0, -.03, ry=.3, rz=-.05): crag(k, 0, 0, 0, .50, .17, .42, 14, 6, [((.1, 1, .1), .62), ((-.8, .3, .6), .80), ((.9, .1, .3), .84), ((-.1, .2, 1), .84), ((-.5, .3, -.9), .8)], "#F4EEE4", strata=.06)
    with k.at(.17, .095, .03, ry=-.25, rz=-.50): crag(k, 0, 0, 0, .50, .105, .32, 21, 6,     # its foot stands on the ground, its head lies on the broad one
        [((.0, 1, .1), .58), ((.9, .1, .5), .84), ((-.6, .2, .8), .84), ((.4, 0, -1), .82)], "#FFF6E6*1.14", strata=.03, sink=.0, moss=.5)
    if not k.far: crag(k, .01, 0, .27, .18, .12, .15, 30, 4, 5); crag(k, .36, 0, .19, .09, .07, .08, 33, 3, 4) if k.near else None
    k.tufts([(-.36, .06), (-.14, .22), (.38, .10), (.16, -.20), (-.20, -.24)], h=.10); (fern(k, .30, -.14, .75, random.Random(2), n=6) if not k.far else None)
@asset("stein3", 1, 1, "small", seed=73, kind="prop")
def stein3(k):
    """A standing slab with a broken shoulder, taller than wide."""
    k.block(-.19, .19, -.15, .15)
    with k.at(0, 0, 0, ry=-.2, rz=.09, rx=-.07): crag(k, 0, 0, 0, .40, .74, .25, 33, 8, [((-.80, .75, .10), .62), ((.45, 1, .0), .84), ((0, .25, 1), .80), ((.1, .1, -1), .82), ((1, .12, .25), .84), ((-1, -.05, .4), .86), ((.7, .1, .9), .92)], "#F2F0E8", rough=.06, strata=.045, power=3.4, sink=.10, tilt=.5)
    if not k.far: crag(k, -.23, 0, .10, .22, .17, .18, 5, 4, 5); crag(k, .21, 0, .15, .12, .09, .10, 8, 3, 4) if k.near else None
    k.tufts([(-.10, .20), (.24, .06), (.16, -.16), (-.22, -.10), (-.30, .17)], h=.11)

# ---------- fountain, maypole, signs, gate, footbridge ----------
def prism(k, prof, n, color, surf="ashlar", x=0, y=0, z=0, turn=.5, cap=True, wear=0):
    """A stone with n flat sides: prof = [(radius to the corner, height), ...] from the bottom up."""
    S = k._side(surf); h = 0; C = [(math.sin(6.2832 * (i + turn) / n), math.cos(6.2832 * (i + turn) / n)) for i in range(n + 1)]
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        d = math.hypot(r1 - r0, y1 - y0)
        for i in range(n): a, b = C[i], C[i + 1]; L = 2 * math.sin(math.pi / n); k.poly([(x + a[0] * r0, y + y0, z + a[1] * r0), (x + b[0] * r0, y + y0, z + b[1] * r0), (x + b[0] * r1, y + y1, z + b[1] * r1), (x + a[0] * r1, y + y1, z + a[1] * r1)], [((i * .37 - L * r0 / 2) / S, h / S), ((i * .37 + L * r0 / 2) / S, h / S), ((i * .37 + L * r1 / 2) / S, (h + d) / S), ((i * .37 - L * r1 / 2) / S, (h + d) / S)], color, surf, wear=[0, 0, wear, wear])
        h += d
    if cap: r, yy = prof[-1]; k.poly([(x + a[0] * r, y + yy, z + a[1] * r) for a in C[:n]], [(a[0] * r / S, a[1] * r / S) for a in C[:n]], color, surf, (0, 1, 0))
@asset("brunnen", 1, 1, "small", seed=81, kind="prop")
def brunnen(k):
    """The town's fountain: an eight-sided sandstone trough with carved panels, a turned column with a bowl, four iron spouts; the golden pretzel turns on top."""
    k.wob = .003; k.block(-.41, .41, -.41, .41); ST, r = "#FFFFFF", random.Random(3); side = lambda i: k.at(0, 0, 0, ry=math.pi * i / 4)
    with k.having(moss=1.7, dirt=1.2):
        prism(k, [(.500, -.02), (.500, .026), (.490, .036)], 8, "#E6DFD2", cap=True)
        prism(k, [(.428, .034), (.424, .056), (.402, .072), (.398, .180), (.420, .194), (.444, .206), (.444, .236), (.432, .247), (.366, .247), (.358, .238), (.358, .150)] if not k.far else [(.420, .036), (.405, .19), (.440, .205), (.440, .247), (.360, .247), (.360, .19)], 8, ST, cap=False, wear=.35)
        if k.near:      # a raised frame on every side, carvings in the middle: pretzel and rosette in turn
            for i in range(8):
                with side(i):
                    z = .3685; [k.bar((-.118, y, z), (.118, y, z), .018, .014, "#EFE6D6", "ashlar", (0, 0, 1), .004, 0, 1, caps=False, hide="-z") for y in (.086, .170)]; [k.bar((s * .124, .078, z), (s * .124, .178, z), .020, .016, "#EFE6D6", "ashlar", (0, 0, 1), .004, 0, 1, caps=False, hide="-z") for s in (-1, 1)]
                    if i % 2 == 0: pretzel(k, 0, .127, z + .004, .062, .016, "#E9DECB", 14, 3, surf="ashlar")
                    else: k.ball(.012, "#E9DECB", 0, .128, z + .004, sz=.7, seg=6, surf="ashlar"); [bead(k, (math.sin(a) * .024, .128 + math.cos(a) * .024, z + .001), .0125, "#E9DECB", "ashlar") for a in (6.2832 * q / 5 for q in range(5))]
    m = (16, 8, 8)[k.lod]; RW = ((.362, .60), (.27, .95), (.17, .80), (.09, .42)) if k.near else ((.362, .60), (.20, .95), (.09, .5)); wn = lambda a, q: norm((.10 * math.sin(a * 5 + q * 30), 1, .10 * math.cos(a * 4 + q * 23)))
    with k.having(finish="glass", dirt=0, moss=0):      # still dark water: the rim shades it, the sky lies in it
        w8 = lambda a: math.cos(math.pi / 8) / math.cos((a + math.pi / 8) % (math.pi / 4) - math.pi / 8)
        for (r0, a0), (r1, a1) in zip(RW, RW[1:]):
            for i in range(m): a, b = 6.2832 * i / m, 6.2832 * (i + 1) / m; q = [(a, r0, a0), (b, r0, a0), (b, r1, a1), (a, r1, a1)]; k.poly([(math.sin(t) * o * w8(t), .206, math.cos(t) * o * w8(t)) for t, o, _ in q], k.cell("white", .4, .4, .6, .6), "#465B56", "art", [wn(t, o) for t, o, _ in q], ao=[c for _, _, c in q])
    with k.having(moss=.8, dirt=.8):
        prism(k, [(.112, .15), (.112, .258), (.098, .276), (.080, .286)], 8, ST, cap=False, wear=.3); COL = "#C7B798"
        k.lathe([(.074, .282), (.076, .300), (.062, .312), (.052, .335), (.050, .365), (.060, .400), (.071, .425), (.073, .470), (.064, .488), (.054, .498), (.066, .510), (.066, .524), (.046, .540), (.040, .570), (.050, .590)], COL, 12, surf="ashlar", cap=False, keep=True, rough=.015)
        k.lathe([(.050, .588), (.082, .602), (.128, .624), (.158, .652), (.166, .668), (.160, .678), (.148, .672), (.120, .655)], COL, 14, surf="ashlar", cap=False, keep=True, rough=.02)      # the bowl
        k.lathe([(.040, .650), (.034, .675), (.026, .700), (.034, .722), (.030, .738), (.012, .752), (.008, .762)], COL, 8, surf="ashlar", cap=False, keep=True)
    with k.having(finish="glass", dirt=0, moss=0): k.disc(.150, "#52675F", 0, .667, 0, 12, surf="painted")
    for i in range(4):       # bronze rosette, spout, a thin arc of water
        with k.at(0, 0, 0, ry=i * math.pi / 2):
            if not k.far: k.ball(.024, GOLD, 0, .448, .066, sz=.45, seg=8); k.tube([(0, .448, .066), (0, .458, .096), (0, .456, .118), (0, .444, .128)], [.0085, .0070, .0065, .0080], IRON, 6)
            with k.having(finish="glass", solid=False): k.tube([(0, .444, .128), (0, .436, .146), (0, .404, .172), (0, .340, .194), (0, .204, .216)], [.0032, .0036, .0040, .0046, .0060], "#BFD3D2", 4, "painted", keep=k.lod < 2)
    if k.near:      # rings on the water where the jets fall in; they rise and sink, so the water is never quite still
        with k.part("wellen", (0, 0, 0)), k.having(finish="glass", dirt=0, moss=0, solid=False):
            for i in range(4): a = i * math.pi / 2; k.lathe([(.008, .2095), (.024, .2060), (.040, .2078), (.062, .2050)], "#A9C2BE", 9, math.sin(a) * .216, 0, math.cos(a) * .216, cap=False, surf="painted")
        k.anim("wellen", "bob", "y", 4.2, .0016)
    with k.part("brezel", (0, .905, 0)): k.tube([(0, .755, 0), (0, .800, 0)], .008, GOLD, 6, keep=True); k.ball(.016, GOLD, 0, .780, 0, seg=8, keep=not k.far); pretzel(k, 0, .905, 0, .200, .042, GOLD, 32 if k.near else 24, 6, keep=True)
    k.anim("brezel", "spin", "y", .35)
    for i in range(4):       # troughs of geraniums on every second side of the rim
        with k.at(0, 0, 0, ry=math.pi * (i * 2 + 1) / 4):
            nm = "row:red" if i % 2 else "row:mix"
            if k.far: stand(k, nm, 0, .385, .24, .12, 0, (0, .2), "#FFFFFF", .240, 1, (.7, 1), (0, 0, .9, 1)); continue
            k.box(.215, .052, .066, "#6E5138", 0, .246, .368, surf="planks", b=.004); n = 5 if k.near else 2
            for q in range(n): u = (-.5 + (q + .5) / n) * .19; flowers(k, nm, u, .366, .292, .135 * (1 if k.near else 1.6), .125, r, 2, lean=.3, crop=(.12 * q, 0, .12 * q + .5, 1))
            [stand(k, nm, (-.5 + (q + .5) / n) * .20, .396, .13 * (1 if k.near else 1.6), .085, r.uniform(-.3, .3), (r.uniform(-.2, .2), .28), "#FFFFFF", .280, 1, (.7, 1), (.11 * q + .04, 0, .11 * q + .54, 1), (0, .3)) for q in range(n)]
    if not k.far: k.lathe([(.040, 0), (.056, .092), (.058, .094), (.052, .090), (.044, .02)], ZINC, 12, .345, .036, .285, cap=False); k.tube([(.345 + math.cos(t) * .056, .126 + math.sin(t) * .050, .285 + .01) for t in (math.pi * i / 8 for i in range(9))], .003, IRON, 4)
    k.tufts([(.47, .10), (-.44, -.22), (-.18, .47), (.12, -.48), (-.46, .14), (.36, -.34)], h=.07)

def ribbonpole(k, r0, r1, y0, y1, pitch, cols, seg):
    """A round pole painted in a spiral: two bands that climb side by side (no paint lies over another)."""
    R_ = lambda y: r0 + (r1 - r0) * (y - y0) / (y1 - y0); n = seg; T_ = math.ceil((y1 - y0) / pitch) + 1; S = LAYERS["painted"]["size"]
    for j, col in enumerate(cols):
        for i in range(-n, T_ * n):
            a, b = 6.2832 * i / n, 6.2832 * (i + 1) / n; ya, yb = y0 + pitch * (i / n + j / 2), y0 + pitch * ((i + 1) / n + j / 2); f = lambda y: max(y0, min(y1, y)); q = [(a, f(ya)), (b, f(yb)), (b, f(yb + pitch / 2)), (a, f(ya + pitch / 2))]
            if q[3][1] - q[0][1] < 1e-4 and q[2][1] - q[1][1] < 1e-4: continue
            pts = [(math.sin(t) * R_(y), y, math.cos(t) * R_(y)) for t, y in q]; N = [(math.sin(t), 0, math.cos(t)) for t, _ in q]; keep = [m for m in range(4) if math.dist(pts[m], pts[m - 1]) > 1e-4]; k.poly([pts[m] for m in keep], [(q[m][0] * r0 / S, q[m][1] / S) for m in keep], col, "painted", [N[m] for m in keep])
def shield(k, x, y, z, s, name, crop, edge):
    """A guild shield, painted on both sides, hung from two rings."""
    O = [(-.5, 0), (-.5, -.55), (-.36, -.86), (0, -1.12), (.36, -.86), (.5, -.55), (.5, 0)]; c = k.cell("sign:" + name, *crop); U = lambda u, v: (c[0][0] + (c[1][0] - c[0][0]) * (u + .5), c[3][1] + (c[0][1] - c[3][1]) * (-v / 1.12)); t = .011; g = 1.13; E = [(u * g, v * 1.09 + .05) for u, v in O]
    for sg in (1, -1):
        if not k.far: k.poly([(x + u * s, y + v * s, z + sg * t) for u, v in E], [(u, v) for u, v in E], edge, "painted", (0, 0, sg))
        k.poly([(x + u * s, y + v * s, z + sg * (t + .0035)) for u, v in O], [U(u, v) for u, v in O], "#FFFFFF", "art", (0, 0, sg))
    if k.far: return
    for (a, b), (c_, d) in zip(E, E[1:] + E[:1]): k.poly([(x + a * s, y + b * s, z + t), (x + a * s, y + b * s, z - t), (x + c_ * s, y + d * s, z - t), (x + c_ * s, y + d * s, z + t)], [(0, 0), (.02, 0), (.02, .1), (0, .1)], edge, "painted")
    [k.tube([(x + e * s * .34, y - .004, z), (x + e * s * .34, y + .040, z)], .0035, IRON, 4) for e in (-1, 1)] if k.near else None
def wreath(k, y, R, n, seed, ribbons=6, ln=.34):
    """A fir wreath, bound thick and round, that hangs level round the pole on ribbons, with more ribbons below it."""
    r = random.Random(seed); m = (round(n * 1.6), n // 2, 6)[k.lod]; pt = lambda a: (math.sin(a) * R, y + .012 * math.sin(a * 2 + seed), math.cos(a) * R)
    if not k.far: k.tube([pt(6.2832 * i / 14) for i in range(15)], .022, "#7E9C58", 5, "bark", closed=True, keep=True)
    for i in range(m):
        a = 6.2832 * i / m
        for q in range(4 if k.near else 1): p = pt(a + .12 * q); b = a + math.pi / 2; o = (.50, -.45, .15, -.25)[q]; d = (math.sin(b) + math.sin(a) * o, (.30, -.40, -.75, .60)[q], math.cos(b) + math.cos(a) * o); k.spray(p, d, (.128 if k.near else .30 if k.lod == 1 else .44), "fir", r.uniform(-.5, .5) + (0, 1.2, 1.57, .6)[q], .30, .62, (p[0] * .8, y - .06, p[2] * .8), (.55, 1), tint("#EAFFD2", r.uniform(.85, 1.20)), (0, .2), 1)
    if k.far: return
    cols = ("#3F6DA8", "#E6E1D4", "#B8463A", "#D3A640")
    for i in range(4): a = i * math.pi / 2 + .4; k.tube([(math.sin(a) * .036, y + R * 1.05, math.cos(a) * .036), pt(a)], .0045, cols[i % 2], 4, "painted")
    for i in range(ribbons if k.near else ribbons // 2):
        a = 6.2832 * (i + r.uniform(-.2, .2)) / ribbons * (1 if k.near else 2); L = ln * r.uniform(.75, 1.15); w = .013; X = (math.cos(a) * w, 0, -math.sin(a) * w); c = pt(a); P = [add(c, (math.sin(a) * (.028 + .02 * math.sin(t * 5 + i)) + .02 * t * t, -L * t, math.cos(a) * (.028 + .02 * math.sin(t * 5 + i)))) for t in (0, .33, .67, 1)]
        for q in range(3): f = [sub(P[q], X), sub(P[q + 1], X), add(P[q + 1], X), add(P[q], X)]; uv = [(0, 0), (0, .1), (.03, .1), (.03, 0)]; n_ = (math.sin(a), .1, math.cos(a)); k.poly(f, uv, cols[i % 4], "painted", n_, ao=1, wind=[.6 * q / 3, .6 * (q + 1) / 3, .6 * (q + 1) / 3, .6 * q / 3]); k.poly([add(v, mul(n_, -.002)) for v in f][::-1], uv[::-1], cols[i % 4], "painted", mul(n_, -1), ao=.85, wind=[.6 * q / 3, .6 * (q + 1) / 3, .6 * (q + 1) / 3, .6 * q / 3][::-1])
@asset("maibaum", 1, 1, "small", seed=82, kind="prop")
def maibaum(k):
    """The maypole, 11 metres high: spiral in blue and white, the guilds' shields, two wreaths, a young fir on top."""
    k.wob = .004; k.block(-.17, .17, -.12, .12); r = random.Random(2); H = 3.86
    ribbonpole(k, .056, .032, .02, H, .46, ("#E8E3D6", "#4672A6"), (10, 6, 3)[k.lod])
    for sx in (-1, 1): k.bar((sx * .098, -.03, 0), (sx * .098, .66, 0), .072, .105, "#8B7358", "timber", (0, 0, 1), .009, .004, .3, keep=True, caps=True)      # the oak shoe that holds it
    if not k.far:
        for y in (.20, .52): k.bar((-.150, y, 0), (.150, y, 0), .017, .017, IRON, "metal", caps="flat"); [k.box(.010, .038, .038, IRON, sx * .139, y - .019, 0, b=0) for sx in (-1, 1)]
        for sz in (-1, 1): k.bar((0, .285, sz * .056), (0, .36, sz * .070), .040, .030, "#7A6248", "timber", (0, 0, 1), caps="flat")
        cobblering(k, 11, .27, .23, 6, .070, .085)
    mound(k, .25, .21, .035, .012)
    if not k.far: [flowers(k, ("row:red", "row:mix", "daisy")[i % 3], math.sin(a) * .185, math.cos(a) * .150, .030, .14, .115, r, 2, crop=(0, 0, .5, 1) if i % 3 < 2 else (0, 0, 1, 1)) for i, a in enumerate(.45 + 6.2832 * q / 8 for q in range(8)) if abs(math.sin(a)) < .93]
    E_ = {"baeckerei": (.075, .13, .245, .87), "friseur": (.075, .13, .245, .87), "gasthaus": (.085, .13, .255, .87), "schule": (.075, .13, .245, .87), "blumen": (.075, .13, .245, .87), "cafe": (.075, .13, .245, .87)}
    for y, w, a, b in ((3.02, .30, "blumen", "cafe"), (2.52, .39, "schule", "friseur"), (1.98, .48, "baeckerei", "gasthaus")):
        k.bar((-w, y, 0), (w, y, 0), .030, .034, "#7C6448", "timber", (0, 1, 0), .006, .002, .3, keep=True, caps="flat")
        for sx, nm in ((-1, a), (1, b)): shield(k, sx * (w - .115), y - .055, 0, .205, nm, E_[nm], {"friseur": "#C9A65A", "gasthaus": "#C9A65A", "schule": "#E3DCC8"}.get(nm, "#7A4A2C"))
        if k.near: [k.ball(.020, "#4672A6", sx * (w + .012), y, 0, seg=7) for sx in (-1, 1)]
    wreath(k, 1.50, .20, 19, 3, 6, .30); wreath(k, 3.42, .27, 24, 5, 8, .38)
    tiers = ((3.70, .30, 7), (3.84, .25, 6), (3.98, .20, 6), (4.12, .145, 5), (4.24, .10, 4)) if k.near else ((3.72, .32, 5), (3.95, .24, 4), (4.16, .15, 3)) if k.lod == 1 else ((3.75, .34, 4), (4.05, .24, 3))
    k.tube([(0, H - .20, 0), (0, 4.34, 0)], [.022, .006], "#6B563F" if not k.far else "#4C6142", 5, "bark", keep=True)
    for t, (y, ln, n) in enumerate(tiers): [k.spray((0, y + .02 * (i % 2), 0), (math.sin(a), .30 + .12 * t, math.cos(a)), ln * r.uniform(.9, 1.12), "fir", .15, -.30, .85, (0, y - .25, 0), (.50, 1), tint("#FFFFFF", r.uniform(.85, 1.15)), (.1, .4), 1) for i in range(n) for a in (6.2832 * (i + .5 * (t % 2)) / n + r.uniform(-.15, .15),)]
    [k.spray((0, 4.22, 0), (0, 1, 0), .22, "fir", a, .02, .55, (0, 4.0, 0), (.7, 1), "#FFFFFF", (.3, .5), 1) for a in (0, 1.57)]
    k.tufts([(.33, .10), (-.30, .18), (.08, -.32)], h=.08)

def board(k, x, y, w, h, z=0, name=None, color="#EADBB6", frame="#6B4A33", t=.020, both=True, crop=(0, 0, 1, 1), anchor=True):
    """A framed board that can be read from both sides (or has battens behind); with a name it shows a sign, without one it is blank."""
    for sg in (1, -1) if both else (1,):
        with k.at(x, 0, z, ry=0 if sg > 0 else math.pi):
            q = [(-w / 2, y - h / 2, t * .35), (w / 2, y - h / 2, t * .35), (w / 2, y + h / 2, t * .35), (-w / 2, y + h / 2, t * .35)]
            k.poly(q, k.cell("sign:" + name, *crop) if name else k.cell("white", .3, .3, .7, .7), "#FFFFFF" if name else color, "art", (0, 0, 1))
            if anchor: k.anchor("sign", 0, y, t * .5, w=w, h=h, name=name or "")
    with k.at(x, 0, z):
        if k.far: return
        f = .020
        for s in (-1, 1): k.bar((-w / 2 - f / 2, y + s * h / 2, 0), (w / 2 + f / 2, y + s * h / 2, 0), t * 1.25, f, frame, "timber", (0, 1, 0), .004, .001, .3, caps="flat", keep=True); k.bar((s * w / 2, y - h / 2, 0), (s * w / 2, y + h / 2, 0), f, t * 1.2, frame, "timber", (0, 0, 1), .004, .001, .3, caps=False, keep=True)
        if not both: k.poly([(w / 2, y - h / 2, -t * .3), (-w / 2, y - h / 2, -t * .3), (-w / 2, y + h / 2, -t * .3), (w / 2, y + h / 2, -t * .3)], [(0, 0), (w, 0), (w, h), (0, h)], "#8D775A", "planks", (0, 0, -1)); [k.bar((sx * w * .33, y - h * .46, -t * .7), (sx * w * .33, y + h * .46, -t * .7), .030, .014, "#7D684E", "timber", (0, 0, -1), 0, 0, 1, caps="flat") for sx in (-1, 1)]
@asset("schild", 1, 1, "small", seed=83, kind="prop")
def schild(k):
    """The board on land that is for sale; the price hangs below on two hooks (the game writes on both)."""
    k.wob = .005; r = random.Random(4)
    for sx in (-1, 1):
        with k.at(sx * .345, 0, -.004, rz=.014 * sx, rx=.012 * sx): k.bar((0, -.03, 0), (0, .725, 0), .046, .046, ("#8D7657", "#7F6A4E")[sx > 0], "timber", (0, 0, 1), .007, .004, .2, keep=True, caps=True)
        if not k.far: k.lathe([(.036, .722), (.030, .738), (0, .758)], "#6E5A44", 4, sx * (.345 - .010), 0, -.004, surf="timber", cap=False, smooth=False, start=math.pi / 4); k.rock(sx * .345 + .05 * sx, 0, .045, .10, .06, .085, seed=sx + 4, sub_=2, sink=.3); k.rock(sx * .345 - .04 * sx, 0, .055, .075, .05, .07, seed=sx + 9, sub_=2, sink=.3) if k.near else None
    with k.at(0, 0, .012, rz=-.008):
        board(k, 0, .565, .64, .160, .012, "verkauf", both=False)
        if not k.far: [k.tube([(sx * .20, .485, .012), (sx * .205, .438, .012)], .0032, IRON, 4) for sx in (-1, 1)]; [k.ball(.0065, IRON, sx * .300, .565 + dy, .026, seg=5) for sx in (-1, 1) for dy in (-.05, .05)] if k.near else None
        board(k, 0, .365, .48, .130, .012, None, "#DCC58E", "#7A5A30", both=False)
    k.tufts([(-.36, .05), (.33, .07), (.38, -.04), (-.30, -.05), (-.05, .06), (.12, -.03)], h=.11)
    if not k.far: [stand(k, "daisy", x, z, .13, .13, r.uniform(0, 3), (0, 0), "#FFFFFF", 0, 1) for x, z in ((-.24, .08), (.26, .10), (.45, .03))]

@asset("wegweiser", 1, 1, "small", seed=84, kind="prop")
def wegweiser(k):
    """A finger post: four arms with places of the town."""
    k.wob = .003; k.block(-.05, .05, -.05, .05); k.bar((0, -.03, 0), (0, 1.06, 0), .060, .060, "#8D7657", "timber", (0, 0, 1), .014, .004, .3, caps="flat", keep=True); r = random.Random(1)
    if not k.far: k.lathe([(.046, 1.055), (.046, 1.070), (.018, 1.115), (.012, 1.122)], ZINC, 8, cap=False, smooth=False); k.ball(.018, GOLD, 0, 1.135, 0, seg=8); k.lathe([(.090, -.01), (.084, .055), (.060, .075), (.034, .080)], "#FFFFFF", 8, surf="ashlar", cap=False, smooth=False, rough=.05)
    arms = (("rathaus", (.16, .19, .84, .81), .335, .95, .10, "#E9DAB4"), ("bahnhof", (.19, .20, .81, .80), .325, .835, 2.55, "#3D66A0"), ("markt", (.075, .20, .925, .80), .440, .725, -.55, "#E9DAB4"), ("muehle", (.20, .18, .80, .82), .275, .615, 3.60, "#E9DAB4"))
    for nm, c, w, y, ry, col in arms:
        h, t, x0 = .086, .012, .028; w += .028
        with k.at(0, y, 0, ry=ry, rz=r.uniform(-.025, .025)):
            O = [(x0, -h / 2), (x0 + w + .012, -h / 2), (x0 + w + .062, 0), (x0 + w + .012, h / 2), (x0, h / 2)]
            for sg in (1, -1):
                k.poly([(x, yy, sg * t / 2) for x, yy in O], [(x, yy) for x, yy in O], col, "painted", (0, 0, sg)); q = [(x0 + .034, -h * .43), (x0 + w + .004, -h * .43), (x0 + w + .012, h * .43), (x0 + .034, h * .43)]; q = q if sg > 0 else [q[1], q[0], q[3], q[2]]; k.poly([(x, yy, sg * (t / 2 + .003)) for x, yy in q], k.cell("sign:" + nm, *c), "#FFFFFF", "art", (0, 0, sg))
            if not k.far:
                for (a, b), (c_, d) in zip(O, O[1:] + O[:1]): k.poly([(a, b, t / 2), (a, b, -t / 2), (c_, d, -t / 2), (c_, d, t / 2)], [(0, 0), (.02, 0), (.02, .3), (0, .3)], "#6B4A33", "timber", norm((d - b, a - c_, 0)))
                [k.box(.012, .024, t + .010, IRON, x0 + .016, dy - .012, 0, b=0) for dy in (-.022, .022)] if k.near else None
    k.tufts([(.09, .05), (-.08, .07), (-.05, -.10), (.10, -.07)], h=.12)
    if not k.far: [flowers(k, nm, x, z, 0, .15, h, r, 2) for nm, x, z, h in (("lavender", .14, .10, .19), ("daisy", -.15, .02, .13), ("daisy", .03, .16, .12))]

def tub(k, x, z, s=1, kind="red"):
    """A small half barrel with summer flowers."""
    r = random.Random(x * 9 + z)
    with k.at(x, 0, z), k.having(dirt=.8):
        k.lathe([(.100 * s, -.005), (.118 * s, .07 * s), (.122 * s, .135 * s), (.108 * s, .135 * s)], "#86684A", 14, surf="planks", cap=False, keep=True)
        if not k.far: [k.lathe([(o * s, (y - .008) * s), ((o + .003) * s, y * s), ((o + .001) * s, (y + .008) * s)], IRON, 14, cap=False) for y, o in ((.035, .1105), (.105, .1215))]; k.disc(.110 * s, "#FFFFFF", 0, .122 * s, 0, 10, surf="soil")
        for i in range((7, 4, 2)[k.lod]): a = i * 2.39996; o = .034 * s * math.sqrt(i); flowers(k, "row:" + kind, math.sin(a) * o, math.cos(a) * o, .118 * s, .15 * s * (1, 1.2, 1.7)[k.lod], .145 * s, r, 2, crop=(.12 * (i % 4), 0, .12 * (i % 4) + .5, 1), lean=.4)
@asset("tor", 1, 1, "small", seed=85, kind="prop")
def tor(k):
    """The gate over the road to the forest: two peeled trunks, a beam under a shingle roof, the name on both faces. The road runs along x."""
    k.wob = .005; r = random.Random(5); LOG = "#F6E6CE*1.55"
    for sz in (-1, 1):
        z = sz * .82; k.block(-.09, .09, z - .09, z + .09); P = [(.0, -.04, z), (.008, .45, z + .010 * sz), (-.006, .95, z - .006), (.004, 1.40, z)]
        with k.having(moss=1.2): k.tube(P, [.092, .080, .076, .072], LOG, 10, "bark", keep=True, flare=(lambda a, i: 1 + .22 * math.exp(-i * 2) * (1 + .5 * math.cos(3 * a + sz))) if k.near else None)
        k.bar((0, .98, z - sz * .055), (0, 1.27, z - sz * .34), .060, .065, "#8A7050", "timber", (1, 0, 0), .009, .004, .15, keep=not k.far, caps="flat")
        if not k.far: [k.rock(math.sin(a) * .12, 0, z + math.cos(a) * .115, .12 + .03 * (i % 2), .075, .10, ("#FFFFFF", "#E9DFCF")[i % 2], i + 3 * sz, sub_=2 if k.near else 1, sink=.28) for i, a in enumerate((.3, 1.5, 2.6, 3.9, 5.2))]
    k.bar((0, 1.315, -.99), (0, 1.315, .99), .105, .105, "#8F7555", "timber", (0, 1, 0), .016, .005, .18, keep=True)
    k.gable(1.92, .16, 1.395, .165, "#7A6350", over=.13, ends=.12, ridge="z", thick=.020, barge="#6B543E", rafters="#7A6248" if k.near else None, rafter_gap=.27, sag=.016, gutter=False, surf="shingle")
    if not k.far: [k.bar((0, 1.36, z), (0, 1.53, z), .05, .05, "#7A6248", "timber", (0, 0, 1), caps=False) for z in (-.95, 0, .95)]; [k.tube([(sx * .012, 1.265, z), (sx * .012, 1.085, z)], .0055, IRON, 5) for z in (-.42, .42) for sx in (-1, 1)]
    with k.at(0, 0, 0, ry=math.pi / 2): board(k, 0, .945, 1.10, .275, 0, "wald", frame="#5E4632", t=.034)
    if k.near: k.tube([(0, 1.03, -.745), (0, 1.06, -.68), (0, 1.03, -.640)], .0065, IRON, 5)      # a lantern for the way home
    k.lantern(0, .855, -.640, .85) if not k.far else None; k.anchor("light", 0, .90, -.640)
    k.tufts([(.13, .74), (-.12, .88), (.10, -.92), (-.14, -.76), (.02, .97), (.03, -.70)], h=.13)
    if not k.far: [fern(k, x, z, .85, r, n=6) for x, z in ((-.19, .95), (.18, -.98))]
    with k.level(1, 1):      # shut: a barrier with a counterweight, resting in a fork
        for i in range(8): z0 = -.70 + i * .175; k.bar((0, .470, z0), (0, .470, z0 + .175), .052, .052, ("#A93A30", "#E6E0D2")[i % 2], "painted", (0, 1, 0), .008, 0, 1, caps=False, keep=True)
        if not k.far:
            for sz in (-1, 1): k.bar((.115 * 1, -.02, sz * .66), (.115, .53 if sz < 0 else .47, sz * .66), .045, .045, "#8A7050", "timber", (0, 0, 1), .007, .003, .2, caps=True, keep=True); k.bar((-.01, .47, sz * .66), (.125, .47, sz * .66), .020, .020, IRON, "metal", caps="flat")
            k.tube([(0, .445, 0), (0, .40, 0)], .005, IRON, 4)
        with k.at(0, .285, 0, rz=math.pi / 2):
            k.lathe([(.122, -.009), (.126, 0), (.122, .009)], "#A93A30", 20, cap=False, keep=True)
            for sg in (1, -1): k.disc(.123, "#A93A30", 0, sg * .009, 0, 20, sg); k.poly([(-.016 if sg > 0 else .016, sg * .0125, -.082), (.016 if sg > 0 else -.016, sg * .0125, -.082), (.016 if sg > 0 else -.016, sg * .0125, .082), (-.016 if sg > 0 else .016, sg * .0125, .082)], [(0, 0), (.03, 0), (.03, .16), (0, .16)], "#E9E4D8", "painted", (0, sg, 0))
    with k.level(2): tub(k, .0, 1.03, 1.05, "red"); tub(k, .02, -1.05, .98, "mix")

@asset("bruecke", 3, 1, "small", seed=86, kind="prop", ground=False)
def bruecke(k):
    """A wooden footbridge, 2.4 long and .78 wide, with the game's own curve of the deck: y = .1 + .16 cos(pi x / 2.4)."""
    k.wob = .004; S_ = 2.4; Y = lambda x: .1 + .16 * math.cos(math.pi * max(-S_ / 2, min(S_ / 2, x)) / S_); r = random.Random(7); n = (19, 12, 6)[k.lod]; g = S_ / n
    for i in range(n):       # every plank a little different
        x = -S_ / 2 + g * (i + .5); a = math.atan2(Y(x + .05) - Y(x - .05), .1); e = r.uniform(-.012, .012); up = (-math.sin(a), math.cos(a), 0); c = (x, Y(x) - .016, 0); k.bar(add(c, (0, r.uniform(-.002, .002), -.395 + e)), add(c, (0, r.uniform(-.002, .002), .395 + e)), g * (.90 if k.near else .97), .030, ("#9A8263", "#8C7557", "#A48D6E", "#93795A")[int(r.random() * 4)], "timber", up, .006, .003, .42, keep=True, caps="flat", hide="" if k.near else "-z")
    m = (8, 5, 3)[k.lod]; X = [-S_ / 2 + S_ * i / m for i in range(m + 1)]
    for sz in (-1, 1):
        for a, b in zip(X, X[1:]): k.bar((a, Y(a) - .075, sz * .335), (b, Y(b) - .075, sz * .335), .060, .090, "#7C664B", "timber", (0, 1, 0), .008, .002, .4, keep=True, caps=False)
        U = (-1.10, -.56, 0, .56, 1.10)
        for u in U if not k.far else (-1.1, 0, 1.1):
            k.bar((u, Y(u) - .115, sz * .405), (u, Y(u) + .485, sz * .400), .056, .050, "#826B4E", "timber", (0, 0, 1), .008, .003, .2, keep=True, caps=True if k.near else "flat")
            if k.near: [k.ball(.0085, IRON, u, Y(u) + dy, sz * .432, sz=.5, seg=6) for dy in (-.05, -.09)]
        H_ = [-1.17, -.86, -.56, -.28, 0, .28, .56, .86, 1.17]; k.tube([(x, Y(x) + .495 + .004 * math.sin(x * 9), sz * .400) for x in H_], .024, "#9C8362", 7, "timber", keep=True); k.tube([(x, Y(x) + .255 + .005 * math.sin(x * 7 + sz), sz * .402) for x in H_], .015, "#8D7657", 5, "timber", keep=True) if not k.far else None
    for sx in (-1, 1):       # it rests on field stones at both banks
        if k.far: continue
        for i, z in enumerate((-.36, -.13, .11, .35)): k.rock(sx * (1.17 + .02 * (i % 2)), -.055, z, .16, .135, .245, ("#FFFFFF", "#E6DED0", "#D9DCD8")[i % 3], i + 7 * sx, sub_=3 if k.near else 1, rough=.14, sink=.2, moss=1.8)
    for x, z in ((1.24, .47), (-1.22, .50), (1.20, -.48), (-1.25, -.46)): (tuft3(k, "reed", x, -.03, z, .19, .64, r, 3, (.95, 1.2), "#FFFFFF", .25, (0, 0, .58, 1)) if not k.far and x * z > 0 else None)
    k.tufts([(1.12, .46), (-1.10, .47), (1.13, -.47), (-1.16, -.45), (1.29, .2), (-1.29, -.16)], h=.13)
