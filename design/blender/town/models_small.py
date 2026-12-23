"""Group "small": the fields (four growth stages each), fruit trees, bushes, flower beds, berries, mushrooms, fountain, maypole, signs, gate,
reeds, stones, signpost and bridge. They stand in large numbers, so every card and corner is counted.
Fields: level = stage + 1 (1 bare soil ... 4 ripe). pilzstelle, beerenstrauch: level = ripe + 1. tor: level 1 shut, 2 open."""
import random
from registry import asset
from kit import *
import layout
from models_trees import broadleaf, pathway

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
LEAF = {"broad": ("linden", (159, 360), (158, 281), 30), "light": ("linden", (305, 101), (316, 40), 24), "dark": ("beech1", (342, 379), (340, 290), 28), "lime": ("beech1", (222, 426), (241, 346), 23), "sun": ("sunflower", (102, 437), (27, 429), 25), "kohl": ("cabbage", (163, 186), (228, 184), 22), "kohl2": ("cabbage", (96, 172), (31, 171), 23), "kohl3": ("cabbage", (150, 200), (243, 200), 30), "fanl": ("cabbage", (100, 176), (12, 180), 64), "fanr": ("cabbage", (156, 176), (253, 182), 64)}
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

# ---------- fields ----------
FX, FZ0, FZ1 = .93, -.94, .74      # the soil; in front of it is a strip of grass for the label, tools and the harvest
def soil(k, rows=5, hump=.045, sharp=1.0, seed=1, rough=.008, extra=None, nz=8):
    """Dug earth in ridges that run away from the viewer, crumbling into the grass at the edge. Returns the places of the ridges and the height."""
    pitch = 2 * (FX - .09) / rows; R_ = [-FX + .09 + pitch * (i + .5) for i in range(rows)]
    def h(x, z):
        e = min(FX - abs(x), FZ1 - z, z - FZ0) + .035 * noise3(x * 5, 0, z * 5, seed); t = (x - R_[0]) / pitch; c = .5 + .5 * math.cos(2 * math.pi * t); y = .008 + hump * c ** sharp * (1 + .25 * noise3(x * 3, 1, z * 4, seed + 2)) + rough * noise3(x * 9, 2, z * 9, seed + 4) + (extra(x, z) if extra else 0); return -.022 + (y + .022) * smooth((e + .015) / .11)
    if k.far: field(k, lambda x, z: .012, -.88, .88, -.89, .69, 1, 1, "soil", ao=lambda x, z: .8); return R_, h
    div = (4 if rows < 7 else 2) if k.near else (2 if rows < 7 else 1); xs = [-FX - .03, -FX + .03] + [R_[0] - pitch / 2 + pitch * i / div for i in range(rows * div + 1)] + [FX - .03, FX + .03]; xs = sorted(set(round(x, 4) for x in xs)); zs = [FZ0 - .03, FZ0 + .06] + [FZ0 + .06 + (FZ1 - FZ0 - .12) * i / (nz if k.near else 2) for i in range(1, nz if k.near else 2)] + [FZ1 - .06, FZ1 + .03]
    with k.having(moss=.35, dirt=.4): field(k, h, 0, 0, 0, 0, xs, zs, "soil")
    return R_, h
def fringe(k, seed, n=24, h=.11, kinds=("grass0", "grass1", "grass0", "grass2"), front=True):
    """Grass that grows into the field from all sides: no straight edge is left."""
    if k.far: return
    r = random.Random(seed * 31); n = n if k.near else n // 2; L = [(2 * FX, 0), (FZ1 - FZ0, 1), (2 * FX, 2), (FZ1 - FZ0, 3)]; T_ = sum(l for l, _ in L)
    for i in range(n):
        s = T_ * (i + r.uniform(.1, .9)) / n; g = 0
        while s > L[g][0]: s -= L[g][0]; g += 1
        o = r.uniform(-.02, .035); x, z = {0: (-FX + s, FZ1 + o), 1: (FX + o, FZ1 - s), 2: (FX - s, FZ0 - o), 3: (-FX - o, FZ0 + s)}[g]; hh = h * r.uniform(.5, 1.0) * (1.5 if r.random() < .22 else 1)
        for j in range((3 if r.random() < .3 else 2 if r.random() < .7 else 1) if k.near else 1): stand(k, kinds[int(r.random() * len(kinds))], x + r.uniform(-.07, .07), z + r.uniform(-.02, .02), hh * 1.5 * (1 if k.near else 1.4), hh, r.uniform(0, 3.1), (r.uniform(-.2, .2), r.uniform(-.2, .2)), tint("leaf", r.uniform(.85, 1.1)), segs=1, wind=(0, .35))
PICT = {"weizen": ("wheat", (.02, .62, .98, 1)), "hafer": ("oats", (0, .45, 1, .97)), "mais": ("corn", (.22, .34, .80, .66)), "sonnenblume": ("sunflower", (.13, .70, .55, .91)), "erdbeere": ("berry", (.45, .12, 1, .62)), "kohl": ("cabbage", (.02, .02, .98, .70)), "karotte": "fill:karotte", "tomate": "fill:tomate", "salat": "fill:salat", "kartoffel": "fill:kartoffel"}
def label(k, crop, x=.80, z=.86, ry=-.12):
    """The gardener's label: a split stake with a small board, the picture of the plant and its name."""
    if k.far: return
    with k.at(x, 0, z, ry=ry, rz=.03):
        k.bar((0, -.02, -.012), (0, .255, -.012), .026, .016, "#8D7B63", "timber", (0, 0, 1), .004, keep=True); w = .185
        with k.at(0, .150, 0, rx=-.12):
            k.box(w, .150, .014, "#A58D6C", 0, 0, 0, b=.004, surf="timber", keep=True, wob=0); named = "crop:" + crop in layout.B; y0 = .046 if named else .012; ph = .138 - y0; pw = w - .022; k.poly([(-pw / 2, y0, .0078), (pw / 2, y0, .0078), (pw / 2, y0 + ph, .0078), (-pw / 2, y0 + ph, .0078)], k.cell("white", .3, .3, .7, .7), "#E9DFC4" if crop not in ("weizen", "hafer") else "#71805C", "art", (0, 0, 1))
            q = PICT.get(crop); m = .0095
            if crop == "kuerbis": k.ball(.040, "#C9701F", 0, y0 + ph * .47, .004, sx=1.15, sy=.92, sz=.34, seg=10, surf="plaster", keep=True); k.bar((0, y0 + ph * .47 + .034, .008), (.008, y0 + ph * .47 + .050, .010), .008, .008, "#6F7A3C", "timber", keep=True)
            elif isinstance(q, str): f = min(pw, ph * 1.55); k.poly([(-f / 2, y0 + .006, m), (f / 2, y0 + .006, m), (f / 2, y0 + ph - .006, m), (-f / 2, y0 + ph - .006, m)], k.cell(q, 0, 0, .62, .40), "#FFFFFF", "art", (0, 0, 1))
            else:
                n, c = q; _, _, cw, ch = layout.L[n]; f = (ph - .008) * (c[2] - c[0]) * cw / ((c[3] - c[1]) * ch); g = min(1, pw / f); f *= g; hh = (ph - .008) * g; k.poly([(-f / 2, y0 + .004, m), (f / 2, y0 + .004, m), (f / 2, y0 + .004 + hh, m), (-f / 2, y0 + .004 + hh, m)], k.cell(n, *c), "#FFFFFF", "leaf", (0, .3, 1), ao=1, wind=0)
            if named: k.poly([(-pw / 2, .010, .0078), (pw / 2, .010, .0078), (pw / 2, .042, .0078), (-pw / 2, .042, .0078)], k.cell("crop:" + crop), "#FFFFFF", "art", (0, 0, 1))
    k.tufts([(x + .02, z + .01)], h=.07)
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

def cereal(k, name, H, ripe, seed, tone=(.86, 1.10), green="#A6D68A", gold="#FFFFFF", straw="#D9BE7E", x0=-.86, x1=.86, z0=-.88, z1=.66, thick=1.0):
    """A stand of corn, thick as a carpet: a dark heart of straw, whole stalks all round it and a sea of ears on top."""
    r = random.Random(seed * 7 + (3 if ripe else 1)); C = gold if ripe else green; wave = lambda x, z: 1 + .10 * noise3(x * 1.9, seed, z * 1.9, seed) + .04 * noise3(x * 6, 1, z * 6, seed); hc = H * .60; n8 = lambda x, z: .03 * noise3(x * 4, 5, z * 4, seed)
    lying = (x0 * .35 + .1, z0 * .4)      # where the wind has pressed the stalks down
    def low(x, z): return max(0, 1 - math.hypot(x - lying[0], (z - lying[1]) * 1.3) / .42)
    top = lambda x, z: (hc * wave(x, z) * (1 - .16 * low(x, z)) + n8(x, z) * .5) * smooth((min(x1 - x, x - x0, z1 - z, z - z0) - .03 + n8(x, z)) / .07 + .15)
    q = .06; nn = (9, 4, 2)[k.lod]; fx = lambda a, b, n: [a + q * .5, a + q * 1.6] + [a + q * 1.6 + (b - a - q * 3.2) * i / (n - 1) for i in range(1, n - 1)] + [b - q * 1.6, b - q * .5] if not k.far else [a + q, a + q * 2, b - q * 2, b - q]
    with k.having(moss=0, dirt=.6 if not k.far else 0): field(k, top, 0, 0, 0, 0, fx(x0, x1, nn), fx(z0, z1, nn), "straw", tint(straw if ripe else "#8FB25E", .80 if not k.far else .95), ao=(lambda x, z: .42 + .30 * min(1, top(x, z) / hc)) if not k.far else (lambda x, z: .45 + .5 * min(1, top(x, z) / hc)))
    def one(x, z, ry, w, h, cut, segs, a, lean): lo = low(x, z); d = (lean[0] + lo * .6, lean[1] + lo * .25); hh = h * wave(x, z) * (1 - .16 * lo); stand(k, name, x, z, w, hh * (1 - cut), ry, d, tint(C, r.uniform(*tone) * (1 + .10 * noise3(x * 1.4, 3, z * 1.4, seed))), hh * cut * .92, segs, (a, 1), (0, cut * .93, 1, .985), (.25 * cut, .75), 1.25)
    g = (.088, .22, .62)[k.lod]; w0 = (.19, .34, .72)[k.lod]
    for row in range(2 if k.near else 1):       # whole stalks round the edge
        ins = .035 + row * .06
        for ax, (a, b), o, sg in ((0, (x0, x1), z1 - ins, 1), (0, (x0, x1), z0 + ins, -1), (1, (z0, z1), x1 - ins, 1), (1, (z0, z1), x0 + ins, -1)):
            m = max(2, round((b - a) / g))
            for i in range(m):
                s = a + (b - a) * (i + r.uniform(.2, .8)) / m; e = o + sg * (r.uniform(-.02, .03) + 1.2 * n8(s, o)); x, z = (s, e) if ax == 0 else (e, s); out = sg * r.uniform(.02, .20); one(x, z, (0 if ax == 0 else math.pi / 2) + r.uniform(-.45, .45), w0, H * r.uniform(.88, 1.08), 0, None, .36, (r.uniform(-.1, .1), out) if ax == 0 else (out, r.uniform(-.1, .1)))
    g = (.108 / thick, .25, .50)[k.lod]; mx, mz = max(2, round((x1 - x0 - .14) / g)), max(2, round((z1 - z0 - .14) / g))
    for i in range(mx):
        for j in range(mz): x, z = x0 + .07 + (x1 - x0 - .14) * (i + r.uniform(.05, .95)) / mx, z0 + .07 + (z1 - z0 - .14) * (j + r.uniform(.05, .95)) / mz; one(x, z, r.uniform(0, 3.14), w0 * 1.02, H * r.uniform(.90, 1.10), .44, 1, .46, (r.uniform(-.22, .22), r.uniform(-.22, .22)))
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
        cereal(k, "wheat", .42, True, 6); r = random.Random(9); sheaf(k, "wheat", -.72, .84, .38, .3, .05, seed=2)
        for i, (x, z) in enumerate(((-.42, .70), (.18, .71), (.86, .1), (.88, -.52), (-.90, .22), (-.88, -.62), (.50, .69), (-.12, -.92))[:8 if k.near else 4 if k.lod == 1 else 0]): [stand(k, "poppy", x + r.uniform(-.07, .07), z + r.uniform(-.02, .02), .155, r.uniform(.22, .32), r.uniform(0, 3) + q * 1.4, (r.uniform(-.15, .15), r.uniform(-.1, .2)), tint("#FFFFFF", r.uniform(.95, 1.15)), 0, 1, (.5, 1)) for q in range(3 if k.near else 1)]

# ---------- bushes ----------
def fleck(k, p, n, size, pic, roll, c, ao, color, wind=(.1, .4), tilt=.45, wd=1.0, bend=.16, segs=1):
    """A twig that lies on a cushion of leaves like a shingle: p its middle, n where the cushion faces there, c the middle of the cushion."""
    n = norm(n); t = sub((0, 1, 0), mul(n, n[1])); t = norm(t) if dot(t, t) > .02 else norm(cross(n, (math.sin(roll * 9), .1, math.cos(roll * 9)))); s = cross(t, n); cr, sr = math.cos(roll), math.sin(roll); t = add(mul(t, cr), mul(s, sr)); d = norm(add(mul(t, math.cos(tilt)), mul(n, math.sin(tilt)))); X = norm(cross(d, n)); Z = cross(X, d); Z = Z if dot(Z, n) > 0 else mul(Z, -1); cl = k.cell(pic); w = size * wd / 2
    P = lambda u, v: add(p, add(mul(X, u * w), add(mul(d, size * (v - .5)), mul(Z, -bend * size * ((v - .4) ** 2 * 2 + .35 * u * u)))))
    for i in range(segs):
        a, b = i / segs, (i + 1) / segs; q = [(-1, a), (1, a), (1, b), (-1, b)]; V = [P(*e) for e in q]; k.poly(V, [(cl[0][0] if u < 0 else cl[1][0], cl[0][1] + (cl[3][1] - cl[0][1]) * v) for u, v in q], color, "leaf", [add(norm(sub(e, c)), add(mul(n, .5), (0, .15, 0))) for e in V], ao=[ao[0] + (ao[1] - ao[0]) * v for _, v in q], wind=[wind[0] + (wind[1] - wind[0]) * v for _, v in q])
def cushions(k, lobes, pics, size, mid, tone=(.82, 1.10), color="leaf", count=24, seed=1, low=-.55, wind=.5, loose=.18, wd=1.0, floor=0, segs=1, grow=(1, 1.5, 2.3), keep=(1, .42, .15)):
    """Foliage in cushions: each lobe (x, y, z, r) carries its own coat of twigs, so that the bush has lumps, light and gaps. loose: how
    many twigs stick out of the coat."""
    r = random.Random(seed); hi = max(l[1] + l[3] for l in lobes); R0 = sum(l[3] ** 2 for l in lobes); far = max(math.dist(l[:3], mid) + l[3] for l in lobes)
    for li, (cx, cy, cz, rr) in enumerate(lobes):
        n = max(3 if k.near else 2, round(count * len(lobes) * rr * rr / R0 * keep[k.lod]))
        for i in range(n):
            t = 1 - (1 - low) * (i + .5) / n; a = i * 2.39996 + li * 1.7; e = math.sqrt(max(0, 1 - t * t)); d = (e * math.sin(a), t, e * math.cos(a)); d = norm(add(d, (r.uniform(-.2, .2), r.uniform(-.1, .2), r.uniform(-.2, .2)))); ln = size * r.uniform(.82, 1.18) * grow[k.lod]; ot = rr * (r.uniform(.72, .98) if not k.far else .55); p = (cx + d[0] * ot, max(floor + ln * .30, cy + d[1] * ot), cz + d[2] * ot)
            deep = min((math.dist(p, l[:3]) / l[3] for q, l in enumerate(lobes) if q != li), default=2)
            if deep < .62 and not k.far: continue      # inside a neighbour: nobody sees it
            u = min(1, math.dist(p, mid) / far); hh = min(1, max(0, (p[1] - floor) / (hi - floor))); lit = (.50 + .50 * hh) * (.62 + .38 * u) * (.72 + .28 * min(1, max(0, deep - .5) * 1.5)); stick = r.random() < loose
            fleck(k, p, d, ln, pics[(i + li) % len(pics)], r.uniform(-.9, .9), lerp((cx, cy, cz), mid, .35), (lit * .66, min(1, lit * 1.12)), tint(color, r.uniform(*tone) * (.90 + .14 * hh)), (wind * .3, wind * (.5 + .5 * hh)), r.uniform(.9, 1.25) if stick else r.uniform(.15, .6), wd, segs=segs if k.near else 1)
def canes(k, n, R, H, r0, seed, color="#8A7560", surf="bark"):
    """Bare stems from the ground: seen under the leaves."""
    if k.far: return
    r = random.Random(seed)
    for i in range(n if k.near else n // 2): a = i * 2.4 + r.random(); P = [(math.sin(a) * .03, -.02, math.cos(a) * .03), (math.sin(a) * R * .35, H * .45, math.cos(a) * R * .35), (math.sin(a) * R, H, math.cos(a) * R)]; k.tube(P, [r0, r0 * .75, r0 * .35], color, 5, surf, wind=[0, .1, .3])

@asset("busch", 1, 1, "small", seed=31, colors=dict(leaf="#FFFFFF"), kind="tree")
def busch(k):
    """A hazel: round, loose, taller on one side."""
    k.block(-.20, .20, -.20, .20); canes(k, 7, .20, .30, .015, 4)
    cushions(k, [(.03, .33, -.02, .24), (-.17, .26, .05, .19), (.18, .25, .10, .18), (.12, .22, -.18, .17), (-.05, .19, .22, .17), (-.17, .18, -.16, .16), (.10, .47, -.07, .15), (-.10, .44, .06, .14), (.24, .14, -.05, .14), (-.27, .14, .02, .12), (.12, .13, .25, .13)], ("beech1", "linden", "beech0"), .245, (0, .16, 0), (.80, 1.18), count=21, seed=5, loose=.34); k.tufts([(.29, .20), (-.30, .20), (-.12, -.30), (.02, .37)], h=.10)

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

@asset("feld-karotte", 2, 2, "small", seed=14, kind="prop")
def feld_karotte(k):
    k.wob = .004; R_, h = soil(k, 6, .046, .8, seed=14); fringe(k, 14, 22); label(k, "karotte")
    with k.level(1, 1): pegs(k, R_[1], .66, R_[1], -.86); pegs(k, R_[4], .66, R_[4], -.86)
    for lv, n, w, hh, tone, m in ((2, 13, .075, .060, (1.05, 1.25), 2), (3, 12, .140, .130, (.95, 1.15), 3), (4, 12, .185, .185, (.85, 1.10), 3)):
        with k.level(lv, lv):
            r = random.Random(lv * 5); z1 = .64
            for x, z, i in plants(R_, (n, 7, 3)[k.lod], 14 + lv):
                if lv == 4 and x > .60 and z > .18 and not k.far: continue       # the first ones are out already
                tuft3(k, "leafy", x, h(x, z), z, w * (1, 1.5, 3)[k.lod], hh, r, m, tone, lean=.35)
                if lv == 4 and k.near and i % 5 < 3:
                    for q in range(1): xx, zz = x + r.uniform(-.035, .035), z + r.uniform(.035, .06); k.lathe([(.0165, -.010), (.0165, .006), (.0095, .0145), (0, .0150)], "#CC6A22", 6, xx, h(xx, zz), zz, surf="plaster", cap=False)
    with k.level(4):
        k.crate(-.60, .0, .87, "karotte", .24, .16, .10, .12); r = random.Random(2)
        for i in range(7): carrot(k, .60 + (i % 4) * .040 + r.uniform(-.01, .01), h(.66, .3) - .012 + .018 * (i > 3), .30 + r.uniform(-.03, .05), 1.5 + r.uniform(-.25, .25), r.uniform(.85, 1.15))
        spade(k, .70, .56, 2.6, .12, True)

def rosette(k, x, y, z, r0, rings, r, color="#FFFFFF", tone=(.9, 1.1), bend=.55, fold=.22, wind=.12, frill=.10, wd=1.45, lift=.05):
    """Lettuce and cabbage: rings of ruffled leaves that overlap. rings: (number, how flat 0..1, length)."""
    for ri, (n, flat, ln) in enumerate(rings):
        a0 = r.uniform(0, 6)
        if k.lod and ri > 1: continue
        for i in range(n):
            a = a0 + 6.2832 * i / n + r.uniform(-.2, .2); e = flat * 1.45 + r.uniform(-.10, .10); d = (math.sin(a) * math.sin(e), math.cos(e), math.cos(a) * math.sin(e)); l = r0 * ln * r.uniform(.90, 1.14)
            leaf3(k, (x + d[0] * r0 * .16, y + r0 * lift * ri, z + d[2] * r0 * .16), d, l, l * wd * r.uniform(.92, 1.10), ("fanl", "fanr")[(i + ri) % 2], bend * (.4 + flat), fold, tint(color, r.uniform(*tone) * (.90 + .13 * ri)), (.40 + .18 * ri, .94 + .05 * ri), (0, wind), 2, (1, 1, 1), mid=(x, y - r0 * .3, z), frill=frill if k.near else 0)
def seen_from_above(k, name, x, y, z, w, r, color, crop=(.02, .03, .98, .68)):
    """Far away: a cabbage is one lying and one standing picture."""
    c = k.cell(name, *crop); a = r.uniform(0, 6); C, S = math.cos(a) * w / 2, math.sin(a) * w / 2; k.poly([(x - C + S, y, z - S - C), (x + C + S, y, z + S - C), (x + C - S, y, z + S + C), (x - C - S, y, z - S + C)][::-1], c, color, "leaf", (0, 1, 0), ao=.9); stand(k, name, x, z, w * 1.1, w * .62, a, (0, 0), color, y - w * .28, 1, (.6, 1), crop, (0, 0))
GREEN, RED, HEART, BLUE = "#E2F79C", "#D8608A*1.5", "#E9F8D0", "#D8F0E2"
def heads(k, kind, lv, R_, h, n, size, seed):
    r = random.Random(seed * 3 + lv)
    for x, z, i in plants(R_, n, seed, jx=.02, jz=.11, miss=.02):
        row = min(range(len(R_)), key=lambda q: abs(R_[q] - x)); y = h(x, z) - .004; s = size * r.uniform(.88, 1.12); red = kind == "salat" and row % 2; tone = (1.0, 1.25) if kind == "salat" else (.90, 1.12)
        if k.far: seen_from_above(k, "cabbage", x, y + s * .50, z, s * 2.1, r, (RED if red else GREEN) if kind == "salat" else BLUE); continue
        if kind == "salat":
            c = RED.split("*")[0] if red else GREEN; tone = (1.35, 1.90) if red else tone; rosette(k, x, y, z, s, ((5, .86, 1.0), (4, .52, .86), (3, .22, .66)) if lv > 2 else ((3, .72, 1.0), (2, .25, .7)), r, c, tone, .50, frill=.24 if red else .15)
            if red and k.near and lv > 2: rosette(k, x, y + s * .16, z, s, ((3, .30, .50),), r, GREEN, (.95, 1.1), .3)
        elif lv < 4: rosette(k, x, y, z, s, ((5, .80, 1.05), (3, .42, .86)) if lv > 2 else ((3, .74, 1.0), (2, .32, .7)), r, BLUE, tone, .35)
        else:
            rosette(k, x, y, z, s, ((5, 1.0, 1.28),), r, BLUE, tone, .14, fold=.30); k.ball(s * .60, tint("#9FBC80", r.uniform(.94, 1.08)), x, y + s * .52, z, sy=.88, seg=8, surf="plaster", rough=.05, seed=i, keep=True)
            if k.near: rosette(k, x, y + s * .04, z, s, ((4, .60, 1.00),), r, HEART, (.95, 1.10), -.34, fold=.46, wd=1.25)

@asset("feld-salat", 2, 2, "small", seed=15, kind="prop")
def feld_salat(k):
    k.wob = .004; R_, h = soil(k, 5, .030, .7, seed=15); fringe(k, 15, 22); label(k, "salat")
    with k.level(1, 1): pegs(k, R_[1], .66, R_[1], -.86); pegs(k, R_[3], .66, R_[3], -.86)
    with k.level(2, 2): heads(k, "salat", 2, R_, h, 6, .075, 15)
    with k.level(3, 3): heads(k, "salat", 3, R_, h, 6, .122, 15)
    with k.level(4, 4):
        heads(k, "salat", 4, R_, h, 6, .165, 15); k.crate(-.62, 0, .87, None, .24, .17, .09, .10); r = random.Random(4)
        if not k.far: [rosette(k, -.62 + dx, .040, .87 + dz, .090, ((4, .62, .95), (3, .25, .8)), r, c, t, .15) for dx, dz, c, t in ((-.055, .02, GREEN, (1.1, 1.3)), (.055, -.01, "#D8608A", (1.4, 1.8)))]
@asset("feld-kohl", 2, 2, "small", seed=16, kind="prop")
def feld_kohl(k):
    k.wob = .004; R_, h = soil(k, 5, .042, .9, seed=16); fringe(k, 16, 22); label(k, "kohl")
    with k.level(1, 1): pegs(k, R_[0], .66, R_[0], -.86); pegs(k, R_[4], .66, R_[4], -.86)
    with k.level(2, 2): heads(k, "kohl", 2, R_, h, 5, .080, 16)
    with k.level(3, 3): heads(k, "kohl", 3, R_, h, 5, .132, 16)
    with k.level(4, 4):
        heads(k, "kohl", 4, R_, h, 5, .134, 16); k.crate(-.60, 0, .87, None, .27, .19, .09, -.10)
        if not k.far:
            r = random.Random(4)
            for dx, dz in ((-.07, .02), (.07, -.02)): k.ball(.060, "#9FBC80", -.60 + dx, .085, .87 + dz, sy=.88, seg=9, surf="plaster", rough=.05, seed=dx, keep=True); rosette(k, -.60 + dx, .035, .87 + dz, .10, ((4, .58, 1.0),), r, HEART, (.95, 1.1), -.34, fold=.46, wd=1.25)

@asset("feld-kartoffel", 2, 2, "small", seed=17, kind="prop")
def feld_kartoffel(k):
    dug = lambda x, z: -.040 * smooth((x - .44) / .08) * smooth((z - .02) / .10) * smooth((.72 - z) / .06)
    k.wob = .004; R_, h = soil(k, 5, .092, .85, seed=17); fringe(k, 17, 22); label(k, "kartoffel"); r = random.Random(8)
    with k.level(1, 1):      # seed potatoes wait in the furrow
        for i in range(6 if k.near else 3 if k.lod == 1 else 0): x, z = (R_[2] + R_[3]) / 2 + r.uniform(-.015, .015), .58 - .17 * i; tuber(k, x, h(x, z) - .002, z, .9, r.uniform(0, 3))
        spade(k, .36, .58, .3, .1, True)
    for lv, n, w, hh, m in ((2, 6, .110, .080, 2), (3, 6, .245, .200, 4), (4, 6, .255, .190, 4)):
        with k.level(lv, lv):
            r = random.Random(lv * 7)
            for x, z, i in plants(R_, (n, 5, 2)[k.lod], 17 + lv):
                if lv == 4 and x > .55 and z > -.02 and not k.far: continue
                tuft3(k, "potato", x, h(x, z), z, w * (1, 1.2, 3)[k.lod], hh, r, m, (1.0, 1.25) if lv < 4 else (1.35, 1.75), "#F4FFC8" if lv < 4 else ("#FFE27C" if i % 3 else "#FFD070"), .42 if lv < 4 else .62, (0, 0, 1, .62 if lv != 3 or i % 3 else 1), .42)
    with k.level(4):
        r = random.Random(5); spade(k, .80, .20, -1.2, .16, True)
        for i in range(17 if k.near else 6 if k.lod == 1 else 0): x, z = R_[4] + r.uniform(-.13, .10), r.uniform(.02, .62); tuber(k, x, h(x, z) - .006, z, r.uniform(.8, 1.25), r.uniform(0, 3), ("#B58D5E", "#C49C6A", "#A67C50")[i % 3])
        k.crate(-.62, 0, .87, "kartoffel", .24, .17, .10, .1); sack(k, -.36, .88, fill=lambda x, y, z, i: tuber(k, x, y, z, 1.05, i, ("#B58D5E", "#C49C6A")[i % 2]))

@asset("feld-tomate", 2, 2, "small", seed=18, kind="prop")
def feld_tomate(k):
    k.wob = .004; R_, h = soil(k, 4, .036, .8, seed=18); fringe(k, 18, 22); label(k, "tomate"); r = random.Random(3); P = plants(R_, 5, 18, jx=.012, jz=.08, miss=0)
    if not k.far:
        for x, z, i in P: k.bar((x, -.02, z - .012), (x + r.uniform(-.012, .012), .63 + r.uniform(-.03, .03), z - .012 + r.uniform(-.012, .012)), .017, .017, ("#A48A66", "#95805F", "#B0966E")[i % 3], "timber", (0, 0, 1), .003, .003, 9, caps="flat" if k.near else False, keep=True)
        for x in R_: [k.tube([(x + .009, y, .60), (x + .009, y - .010, -.10), (x + .009, y, -.80)], .0026, "#C9BB98", 3, "plaster", keep=k.near) for y in (.30, .56)]
    with k.level(1, 1): pegs(k, (R_[1] + R_[2]) / 2, .64, (R_[1] + R_[2]) / 2, -.8)
    for lv in (2, 3, 4):
        with k.level(lv, lv):
            r = random.Random(lv)
            for x, z, i in P:
                y = h(x, z)
                if lv == 2: tuft3(k, "tomato", x, y, z, .17 * (1, 1, 1.4)[k.lod], .19, r, 3, (1.0, 1.25), "#D2F29A", .3, (.10, .60, .90, .92), .5)
                elif lv == 3:
                    for j in range(2 if k.near else 1): tuft3(k, "potato", x + r.uniform(-.02, .02), y + .02 + j * .17, z, .25 * (1, 1.05, 1.3)[k.lod], .25 if k.near else .42, r, 3, (.95, 1.15), "#F2F08C", .30, (0, 0, 1, 1), .45 + .2 * j)
                    if k.near: [k.ball(.017, "#93A84E", x + math.sin(i + q * 2.2) * .075, y + .16 + q * .10, z + math.cos(i + q * 2.2) * .075, seg=6) for q in range(2)]
                else:
                    tuft3(k, "tomato", x, y, z, .27 * (1, 1.05, 1.15)[k.lod], .64 * r.uniform(.94, 1.06), r, 3, (1.05, 1.30), "#F0FFC4", .10, (0, .02, 1, .92), .5); a = r.uniform(0, 6)
                    if k.near:
                        for q in range(2 + i % 2): b = a + q * 2.3; rr = r.uniform(.055, .085); col = ("#B0281C", "#B0281C", "#C4502A", "#A32318")[(i + q) % 4]; X, Y, Z = x + math.sin(b) * rr, y + .14 + q * .13 + r.uniform(-.03, .03), z + math.cos(b) * rr; k.ball(r.uniform(.022, .028), col, X, Y, Z, sy=.88, seg=6, surf="painted")
    with k.level(4): k.crate(-.60, 0, .87, "tomate", .24, .17, .10, .12); basket(k, -.30, .88, .070, .07)
    with k.level(4):
        if k.near: [k.ball(.024, "#B0281C", -.30 + math.sin(i * 2.4) * .034 * (i > 0), .062 + .012 * (i < 1), .88 + math.cos(i * 2.4) * .034 * (i > 0), sy=.88, seg=7) for i in range(5)]

def strawberry(k, x, y, z, s=1, ry=0, color="#B02025"):
    with k.at(x, y + .012 * s, z, ry=ry, rx=1.25): k.lathe([(0, -.024 * s), (.011 * s, -.013 * s), (.0165 * s, .002 * s), (.012 * s, .013 * s)], color, 6, surf="painted", cap=False, keep=k.near); k.disc(.014 * s, "#5F7F35", 0, .0135 * s, 0, 5, surf="plaster")
@asset("feld-erdbeere", 2, 2, "small", seed=19, kind="prop")
def feld_erdbeere(k):
    k.wob = .004; R_, h = soil(k, 5, .050, .7, seed=19); fringe(k, 19, 22); label(k, "erdbeere"); p = R_[1] - R_[0]
    with k.having(moss=0, dirt=.5):       # straw between the rows keeps the berries clean: seen from the first day on
        for i, x in enumerate([R_[0] - p * .46] + [q + p / 2 for q in R_]):
            if k.far: continue
            w = .118 if 0 < i < 5 else .060; N_ = 14 if k.near else 3; wv = lambda z, sd: .040 * noise3(z * 7, i * 3.1, sd, 7) + .018 * noise3(z * 19, i, sd, 3) if k.near else 0; zs = [-.87 + 1.52 * j / N_ + (.03 * noise3(j, i, 1) if 0 < j < N_ else .05 * noise3(j, i, 5)) for j in range(N_ + 1)]; H_ = lambda a, z: h(a, z) + .010 + .010 * noise3(a * 20, 1, z * 14, i)
            for a, b in zip(zs, zs[1:]):
                for u, v in ((-1, 0), (0, 1)): q = [(x + u * w + wv(b, u) * abs(u), b), (x + v * w + wv(b, v) * abs(v), b), (x + v * w + wv(a, v) * abs(v), a), (x + u * w + wv(a, u) * abs(u), a)]; k.poly([(X, H_(X, Z) - (.018 if abs(e) else -.006), Z) for (X, Z), e in zip(q, (u, v, v, u))], [(Z / .6 + i * .37, X / .6) for X, Z in q], "#E9EEFF*1.55", "straw", (0, 1, 0))
            if k.near: [stand(k, "grass0", x + r_.uniform(-.09, .09), z_, r_.uniform(.09, .15), .045, r_.uniform(0, 3), (r_.uniform(-.9, .9), r_.uniform(-.9, .9)), "#FFE9A8*1.9", h(x, z_) + .006, 1, (.8, 1), (0, 0, 1, .9), (0, .1)) for r_ in [random.Random(i)] for z_ in [r_.uniform(-.82, .60) for _ in range(8)]]
    for lv, n, w, hh, m in ((2, 7, .110, .055, 2), (3, 8, .190, .115, 3), (4, 8, .215, .130, 3)):
        with k.level(lv, lv):
            r = random.Random(lv * 11)
            for x, z, i in plants(R_, (n, 6, 3)[k.lod], 19 + lv):
                y = h(x, z); tuft3(k, ("potato", "potato", "berry")[lv - 2], x, y, z, w * (1, 1.25, 2.4)[k.lod], hh, r, m, (1.05, 1.32), "#F4FFC4", .55, (0, 0, 1, .60 if lv == 2 else 1 if lv == 3 else .92), .45, 1, .25)
                if k.near and lv > 2:
                    for q in range(2): a = r.uniform(0, 6.28); leaf3(k, (x, y + hh * .35, z), (math.sin(a), .75, math.cos(a)), hh * .72, hh * .62, ("broad", "dark")[q], .9, .3, tint("#F4FFC4", r.uniform(.95, 1.15)), (.6, 1), (0, .2), 2, (.2, 1, .35))
                    if lv == 4 and i % 5 < 4: s = 1 if r.random() < .5 else -1; X, Z = x + s * r.uniform(.095, .125), z + r.uniform(-.05, .05); strawberry(k, X, h(X, Z) + .012, Z, r.uniform(1.15, 1.5), r.uniform(0, 6), "#B02025" if r.random() < .8 else "#C9544A")
    with k.level(4):
        for x, z in ((-.64, .86), (-.44, .89)):
            basket(k, x, z, .072, .062, x * 3)
            if not k.far: r = random.Random(x); [strawberry(k, x + math.sin(i * 2.4) * .016 * i ** .6, .046 + .012 * (i < 4), z + math.cos(i * 2.4) * .016 * i ** .6, 1.15, i, ("#B02025", "#BC2C2C")[i % 2]) for i in range(8 if k.near else 4)]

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
                        with k.at(x + math.sin(a) * .024, yy, z + math.cos(a) * .024, ry=a, rx=.32): k.lathe([(.012, 0), (.0185, .025), (.0175, .062), (.008, .088)], "#D3A02C", 6, surf="painted", rough=.05); [leaf3(k, (0, -.012, 0), (math.sin(b) * .22, 1, math.cos(b) * .22 + .1), .082, .040, "light", .15, .8, "#E4F3B4*1.1", (.6, 1), (.2, .3), 2, (.5, 1, .1)) for b in (.3, 2.4, 4.5)]
    with k.level(4):
        k.crate(-.60, 0, .87, None, .26, .17, .09, .1); r = random.Random(6)
        if not k.far:
            for i in range(7 if k.near else 4):
                with k.at(-.60 + r.uniform(-.045, .045), .075 + .020 * (i > 3), .815 + .032 * (i % 4), ry=r.uniform(-.2, .2), rz=-math.pi / 2): k.lathe([(.010, -.075), (.0175, -.05), (.0180, .02), (.008, .070)], ("#D3A02C", "#DDB044")[i % 2], 7, surf="painted", rough=.05, keep=True); k.spray((0, -.055, 0), (.1, -1, .1), .08, "clump2", i, .4, .5, None, (.7, 1), "#E4F3B4*1.2", (0, 0), 1) if k.near else None

def flowerface(k, c, n, r, bud=False, petal=("#FFFFFF", 1.0)):
    """The head of a sunflower: a shallow dish of petals with the drawn face, green behind."""
    n = norm(n); X = norm(cross((0, 1, 0), n)); Y = cross(n, X); m = (8, 6, 4)[k.lod]; ox, oy, _, _ = layout.L["sunflower"]; ux, uy, ur = ox + 87.5, oy + 97, 48; P = lambda a, q, o: add(c, add(add(mul(X, math.cos(a) * q), mul(Y, math.sin(a) * q)), mul(n, o)))
    if k.far: k.poly([P(math.pi / 4 + math.pi / 2 * i, r * 1.40, 0) for i in range(4)], [(ux + math.cos(math.pi / 4 + math.pi / 2 * i) * ur * 1.38, uy - math.sin(math.pi / 4 + math.pi / 2 * i) * ur * 1.38) for i in range(4)], "#FFFFFF", "leaf", add(n, (0, .5, 0)), ao=1); return
    for i in range(m):
        a, b = 6.2832 * i / m, 6.2832 * (i + 1) / m; e = 1 / math.cos(math.pi / m); f = lambda q: (ux + math.cos(q) * ur * e, uy - math.sin(q) * ur * e); k.poly([P(0, 0, r * .10), P(a, r * e, 0), P(b, r * e, 0)], [(ux, uy), f(a), f(b)], tint(*petal), "leaf", [add(n, (0, .25, 0))] * 3, ao=[.9, 1, 1], wind=.5)
        if k.near: g = LEAF["dark"]; gx, gy = layout.L[g[0]][0] + 341, layout.L[g[0]][1] + 335; k.poly([P(0, 0, -r * .30), P(b, r * .80 * e, -r * .05), P(a, r * .80 * e, -r * .05)], [(gx, gy), (gx + 18 * math.cos(b), gy + 26 * math.sin(b)), (gx + 18 * math.cos(a), gy + 26 * math.sin(a))], "#D9E8A8*1.1", "leaf", [mul(n, -1)] * 3, ao=.8, wind=.5)
@asset("feld-sonnenblume", 2, 2, "small", seed=21, kind="prop")
def feld_sonnenblume(k):
    k.wob = .004; R_, h = soil(k, 5, .034, .8, seed=21); fringe(k, 21, 22); label(k, "sonnenblume")
    with k.level(1, 1): pegs(k, R_[1], .66, R_[1], -.86); pegs(k, R_[3], .66, R_[3], -.86)
    for lv, H in ((2, .13), (3, .52), (4, .80)):
        with k.level(lv, lv):
            r = random.Random(lv * 5)
            for x, z, i in plants(R_, 6 if lv > 2 else 7, 21 + lv, jz=.2):
                y = h(x, z); hh = H * r.uniform(.84, 1.12); lx, lz = r.uniform(-.05, .05), r.uniform(-.02, .07); at_ = lambda t: (x + lx * t * t, y + hh * t, z + lz * t * t)
                if k.far:
                    stand(k, "sunflower", x, z, .26 * (hh / .5 if lv < 4 else 1), hh, r.uniform(-.6, .6), (0, 0), tint("#FFFFFF", r.uniform(.9, 1.1)), y, 1, (.4, 1), (0, .08, 1, .56))
                    if lv == 4: flowerface(k, add(at_(1), (0, 0, .03)), (.25, .1, 1), .085)
                    continue
                if lv > 2:
                    k.tube([at_(0), at_(.5), at_(1)], [.0115, .0095, .007], "#7D9150", 4 if k.near else 3, "plaster", keep=True, wind=None); a = r.uniform(0, 3)
                    for q in range(4 if k.near and lv > 3 else 2): b = q % 2 if lv > 3 else 0; f = (.50 if lv > 3 else .92); stand(k, "sunflower", x + lx * .4 * b, z + lz * .4 * b, hh * f * (1.0 if k.near else 1.15), hh * f, a + 1.57 * (q // 2 if lv > 3 else q) + .8 * b, (0, 0), tint("#F6FFD4", r.uniform(.92, 1.14)), y + hh * .44 * b, 1, (.40 + .25 * b, .8 + .2 * b), (0, .04, 1, .555), (.2 * b, .3 + .3 * b))
                m = {2: 4, 3: 3, 4: 4}[lv] if k.near else (3 if lv == 2 else 1); a0 = r.uniform(0, 6)
                for q in range(m):
                    t = .28 + .52 * q / max(1, m - 1) if lv > 2 else .5 + .1 * q; a = a0 + q * 2.4; s = ((.20 - .05 * t) if lv > 2 else .085) * r.uniform(.9, 1.15) * (1 if k.near else 1.4); p = at_(t); leaf3(k, p if lv > 2 else (x, y + .02 + .012 * q, z), (math.sin(a), .55 if lv > 2 else .7, math.cos(a)), s, s * .90, ("sun", "broad", "sun")[q % 3], .75, .22, tint("#F6FFD4", r.uniform(.95, 1.18)), (.5, 1), (.1, .55), 2, (.25, 1, .30) if k.near else None)
                n_ = (.22 + r.uniform(-.22, .22), -.12 + r.uniform(-.18, .18), 1); c = add(at_(1), (0, .008, .022))
                if lv == 4: flowerface(k, c, n_, r.uniform(.070, .092), petal=("#FFFFFF", r.uniform(.95, 1.12)))
                if lv == 3: k.ball(.026, "#8FA653", at_(1)[0], at_(1)[1] + .010, at_(1)[2], sy=.8, seg=6, surf="plaster", keep=True); [leaf3(k, add(at_(1), (0, .010, 0)), (math.sin(b), 1.1, math.cos(b)), .042, .016, "light", -.4, .4, "#E8C23A*1.3" if q % 2 else "leaf*1.2", (.8, 1), (.4, .5), 2) for q, b in enumerate((.3, 1.3, 2.3, 3.4, 4.4, 5.5))] if k.near else None
    with k.level(4):       # seeds are gathered in a basket; one ripe head lies beside it
        basket(k, -.58, .87, .085, .075, .4)
        if not k.far: k.disc(.070, "#4A3A30", -.58, .062, .87, 10, surf="gravel"); flowerface(k, (-.38, .030, .88), (.3, 1, .35), .080)

def lobed(k, p, d, r0, r, color, rise=.0):
    """A pumpkin leaf: round, with five blunt lobes, a little cupped, lying across the view from above."""
    n = 10 if k.near else 5; d = norm(d); X = norm(cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0))); Y = cross(d, X); cell, a, b, hw = LEAF["sun"]; ox, oy = layout.L[cell][:2]; cx, cy = ox + 64, oy + 434; ph = r.uniform(0, 6); pts, uv, N = [], [], []
    for i in range(n): t = 6.2832 * i / n; q = r0 * ((1.06 if i % 2 == 0 else .74) if k.near else 1) * r.uniform(.93, 1.07); w = math.cos(t + ph), math.sin(t + ph); pts.append(add(p, add(add(mul(X, w[0] * q), mul(Y, w[1] * q)), mul(d, -r0 * .10 * (i % 2 == 0) + r0 * .05 * math.sin(t + ph * 2))))); uv.append((cx + math.cos(t) * 27, cy + math.sin(t) * 17)); N.append(add(d, mul(sub(pts[-1], p), 3.0)))
    m = sub(p, mul(d, r0 * .10))
    for i in range(n): j = (i + 1) % n; k.poly([m, pts[i], pts[j]], [(cx, cy), uv[i], uv[j]], color, "leaf", [d, N[i], N[j]], ao=[.68, 1, 1], wind=[.05, .2, .2])
def pumpkin(k, x, y, z, r0, color="#C8691C", tilt=0, ry=0, seed=0):
    """Ribbed, never quite round, with a dry stalk."""
    with k.at(x, y, z, ry=ry, rz=tilt), k.having(moss=.2, dirt=.6):
        m, R = ((15, 5), (9, 3), (5, 2))[k.lod]; sq = .74 + .12 * rnd(seed); P = {}; V = []; F = []
        for i in range(R + 1):
            t = math.pi * (.06 + .88 * i / R)
            for j in range(m): a = 6.2832 * j / m; rib = 1 - (.085 * (1 - abs(math.cos(a * 5 + .3))) ** 1.6 * 1.0 if k.near else 0); q = math.sin(t) * rib * (1 + .05 * noise3(math.sin(a), i * .5, math.cos(a), seed)); dip = .16 * (1 - math.sin(t)) ** 2; V.append((math.sin(a) * q * r0, r0 * sq * (1 - math.cos(t) * (1 - dip)) * (1 + .03 * math.sin(a + seed)), math.cos(a) * q * r0))
        for i in range(R):
            for j in range(m): b = (j + 1) % m; F.append([i * m + j, i * m + b, (i + 1) * m + b, (i + 1) * m + j])
        F.append([R * m + j for j in range(m)]); k.mesh(V, F, color, "plaster", 80)
        if not k.far: k.tube([(0, r0 * sq * 1.70, 0), (.004, r0 * sq * 1.95, .002), (r0 * .16, r0 * sq * 2.18, .01)], [r0 * .17, r0 * .10, r0 * .12], "#8A8350", 5, "plaster", keep=True)
@asset("feld-kuerbis", 2, 2, "small", seed=22, kind="prop")
def feld_kuerbis(k):
    H5 = [(-.52, .30), (.10, .42), (.58, .02), (-.18, -.20), (-.62, -.58), (.36, -.60)]
    mound = lambda x, z: sum(.050 * math.exp(-((x - a) ** 2 + (z - b) ** 2) / .018) for a, b in H5)
    k.wob = .004; R_, h = soil(k, 5, .012, 1, seed=22, rough=.014, extra=mound, nz=11); fringe(k, 22, 22); label(k, "kuerbis")
    with k.level(1, 1): [k.bar((a + .02, -.02, b), (a + .025, .15, b + .01), .012, .012, "#9A8464", "timber", keep=k.near) for a, b in H5] if not k.far else None
    vine = lambda i, t: (H5[i][0] + math.sin(i * 1.9 + .6) * .46 * t + .05 * math.sin(t * 7 + i), H5[i][1] + math.cos(i * 1.9 + .6) * .40 * t + .05 * math.cos(t * 6 + i)); ins = lambda p: (max(-.84, min(.84, p[0])), max(-.86, min(.64, p[1])))
    for lv in (2, 3, 4):
        with k.level(lv, lv):
            r = random.Random(lv * 9)
            for i, (a, b) in enumerate(H5):
                if lv == 2: [lobed(k, (a + math.sin(q * 1.6 + i) * .055, h(a, b) + .045 + .008 * q, b + math.cos(q * 1.6 + i) * .055), (math.sin(q * 1.6 + i) * .45, 1, math.cos(q * 1.6 + i) * .45), .062, r, tint("leaf", r.uniform(1.05, 1.3))) for q in range(5 if k.near else 3)]; continue
                if not k.far:
                    pts = [ins(vine(i, t / 6)) for t in range(7)]; k.tube([(x, h(x, z) + .012, z) for x, z in pts], [.011, .010, .009, .008, .007, .006, .004], "#7F9450", 4, "plaster", keep=k.near)
                n = (15 if lv == 4 else 19, 9, 3)[k.lod]
                for q in range(n):
                    t = (q + r.random()) / n; x, z = vine(i, t); sd = 1 if q % 2 else -1; x, z = ins((x + sd * r.uniform(.02, .20) * math.cos(i * 1.9), z + sd * r.uniform(.02, .20) * math.sin(i * 1.9 + 2))); y = h(x, z) + r.uniform(.055, .150); s = r.uniform(.090, .132) * (1, 1.30, 2.0)[k.lod]; lobed(k, (x, y, z), (r.uniform(-.45, .45), 1, r.uniform(-.25, .55)), s, r, tint("#F0FFC4" if lv == 3 or q % 4 else "#FFE690", r.uniform(.88, 1.20)))
                    if k.near and q % 5 == 0: k.tube([(x, h(x, z), z), (x, y - .01, z)], .0045, "#8FA25E", 3, "plaster", keep=True)
            G = [(-.30, .50, .120), (.34, .52, .135), (.74, .26, .100), (-.74, .20, .105), (.08, .06, .115), (-.46, -.30, .125), (.62, -.40, .130), (-.10, -.66, .105)]
            if lv == 3:
                for i, (x, z, s) in enumerate(G[:7] if not k.far else G[:4]): pumpkin(k, x, h(x, z) - .008, z, s * .52, ("#7E8F45", "#94983F")[i % 2], .1, i, i)
                if k.near:
                    for i in range(8): x, z = ins(vine(i % 6, .3 + .08 * i)); y = h(x, z) + .10; [leaf3(k, (x, y, z), (math.sin(q * 1.2566) * .7, 1, math.cos(q * 1.2566) * .7), .062, .034, "light", .5, .3, "#F5B82A*1.8", (.8, 1), (.1, .2), 2) for q in range(5)]
            if lv == 4: [pumpkin(k, x, h(x, z) - .010, z, s, ("#C8691C", "#D07A24", "#BD5C18")[i % 3], r.uniform(-.2, .2), i * 1.3, i) for i, (x, z, s) in enumerate(G)]
    with k.level(4): pumpkin(k, -.62, -.004, .88, .092, "#C8691C", .05, .6, 3); pumpkin(k, -.44, -.004, .89, .066, "#D9A648", .0, 1.6, 5)

@asset("feld-hafer", 2, 2, "small", seed=23, kind="prop")
def feld_hafer(k):
    k.wob = .004; R_, h = soil(k, 7, .022, seed=23, rough=.010); fringe(k, 23, 26); label(k, "hafer")
    with k.level(1, 1): pegs(k, R_[2], .62, R_[2], -.82); pegs(k, R_[4], .62, R_[4], -.82)
    with k.level(2, 2): seedrows(k, R_, .105, "grass2", y=h, seed=9, w=.15, color="#A8DDA0", tone=(.95, 1.2))
    with k.level(3, 3): cereal(k, "oats", .34, False, 23, (.82, 1.10), "#9FD0A0")
    with k.level(4, 4):
        cereal(k, "oats", .44, True, 23, (.95, 1.22), gold="#FFF6DC", straw="#E6D6A6"); r = random.Random(9)
        for i, (x, z) in enumerate(((-.30, .70), (.40, .71), (.88, -.1), (-.90, .05), (-.89, -.60), (.10, .70))[:6 if k.near else 3 if k.lod == 1 else 0]): [stand(k, "daisy", x + r.uniform(-.07, .07), z + r.uniform(-.02, .02), .14, r.uniform(.15, .22), r.uniform(0, 3) + q * 1.4, (r.uniform(-.15, .15), r.uniform(-.1, .2)), "#FFFFFF", 0, 1, (.5, 1)) for q in range(3 if k.near else 1)]
        for i in range(3): a = i * 2.094 + .5; sheaf(k, "oats", -.68 + math.sin(a) * .068, .86 + math.cos(a) * .060, .37, a + math.pi, .20, "#FFF6DC", seed=i)      # three sheaves lean together to dry

# ---------- fruit trees, more bushes ----------
def fruittree(k, seed, H, r0, first, R, lobes, pics, size, tone, fruit, nf, count, bark="#FFFFFF", lean=.3, inc=(1.25, .5), flat=.85, levels=(1, .40, .12)):
    """An old garden tree: a crooked trunk that forks low, limbs that carry cushions of leaves, fruit on their undersides."""
    r = random.Random(seed); T_ = pathway(r, (0, -.03, 0), (r.uniform(-1, 1) * lean, 1, r.uniform(-1, 1) * lean), H * .78, 9, .25, .55); k.block(-r0 * 1.2, r0 * 1.2, -r0 * 1.2, r0 * 1.2); ph = r.uniform(0, 6); fl = lambda a, i: 1 + .55 * (.55 + .45 * math.cos(4 * a + ph)) * math.exp(-i * 1.3) + .07 * math.cos(3 * a + ph + i)
    with k.having(moss=1.2, dirt=.5): k.tube(T_, [r0 * (1 - .78 * (i / 9) ** .8) for i in range(10)], bark, 9, "bark", flare=fl if k.lod < 2 else None, keep=True, wind=[.1 * (i / 9) ** 2 for i in range(10)])
    L = []; a0 = r.uniform(0, 6)
    for i in range(lobes):
        f = i / max(1, lobes - 1); y0 = first + (H * .76 - first) * f ** 1.15; t = min(.98, max(0, y0 / (H * .78))); q = int(t * 9); p = lerp(T_[min(8, q)], T_[min(9, q + 1)], t * 9 - q); a = a0 + i * 2.39996 + r.uniform(-.2, .2); e = inc[0] + (inc[1] - inc[0]) * f; d = (math.sin(a) * math.sin(e), math.cos(e), math.cos(a) * math.sin(e)); ln = R * (1 - .52 * f) * r.uniform(.85, 1.1); P = pathway(r, p, d, ln * .82, 5, .35, .8); br = r0 * (.52 - .26 * f)
        with k.having(moss=1.0): k.tube(P, [br, br * .74, br * .54, br * .38, br * .22, br * .10], bark, 6, "bark", wind=[.1, .2, .3, .35, .4, .5])
        L.append((*P[5][:1], P[5][1] + .02, P[5][2], R * (.40 - .08 * f) * r.uniform(.9, 1.12)))
        if f < .75: m = lerp(P[2], P[3], .5); L.append((m[0] + r.uniform(-.06, .06), m[1] + R * .12, m[2] + r.uniform(-.06, .06), R * .30 * r.uniform(.85, 1.1)))
    top = T_[9]; L.append((top[0], top[1] + .02, top[2], R * .34)); mid = (T_[5][0], first + (H - first) * .42, T_[5][2]); cushions(k, L, pics, size, mid, tone, count=count, seed=seed, low=-.75, loose=.30, wind=.7, keep=levels, grow=(1, 1.5, 2.6))
    if k.far: return
    for i in range(nf if k.near else nf // 3):
        l = L[(i * 5 + 1) % (len(L) - 1)]; a = r.uniform(0, 6.283); t = r.uniform(-.75, .35); e = math.sqrt(1 - t * t); o = l[3] * r.uniform(.92, 1.06); fruit(k, l[0] + math.sin(a) * e * o, l[1] + t * o * .9, l[2] + math.cos(a) * e * o, i, r)
def apple(k, x, y, z, i, r, s=1):
    c = ("#A8302A", "#B5452E", "#9C2A2A", "#C06A38")[i % 4]; k.ball(.030 * s, c, x, y, z, sy=.90, seg=7, surf="painted", keep=True)
    if k.near and i % 2 == 0: k.tube([(x, y + .022 * s, z), (x + .004, y + .045 * s, z)], .0028, "#5A4632", 3, keep=True)
def pear(k, x, y, z, i, r, s=1):
    k.lathe([(0, -.030 * s), (.020 * s, -.022 * s), (.025 * s, -.004 * s), (.018 * s, .016 * s), (.009 * s, .032 * s), (0, .038 * s)], ("#C2A83E", "#B5A744", "#C99B40")[i % 3], 7, x, y, z, surf="painted", cap=False, keep=True)
@asset("obstbaum", 1, 1, "small", seed=41, colors=dict(leaf="#FFFFFF"), kind="tree")
def obstbaum(k):
    """An apple tree, low and wide, with windfalls in the grass."""
    fruittree(k, 6, 1.72, .072, .50, .72, 8, ("beech1", "linden", "beech0"), .245, (.84, 1.20), apple, 30, 34); r = random.Random(1)
    if k.near: [apple(k, math.sin(a) * o, .020, math.cos(a) * o, i * 2 + 1, r, .95) for i, (a, o) in enumerate(((.6, .32), (1.3, .20), (2.9, .36), (4.6, .27)))]
    k.tufts([(.08, .06), (-.09, .02), (.02, -.10), (.30, .22)], h=.10)
@asset("obstbaum2", 1, 1, "small", seed=42, colors=dict(leaf="#FFFFFF"), kind="tree")
def obstbaum2(k):
    """A pear tree: tall, narrow, its limbs climbing steeply."""
    fruittree(k, 15, 2.16, .066, .58, .58, 9, ("beech0", "birch", "beech1"), .225, (.90, 1.22), pear, 26, 34, inc=(.80, .30), lean=.12); r = random.Random(1)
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
    """A copper-red ornamental shrub that stands up like a fountain."""
    k.block(-.16, .16, -.16, .16); canes(k, 8, .20, .52, .012, 9, "#6E5648"); L = [(0, .46, 0, .16), (.15, .58, .05, .13), (-.14, .56, -.05, .14), (.02, .70, -.10, .12), (-.05, .60, .15, .12), (.12, .36, -.14, .15), (-.17, .32, .10, .15), (.18, .28, .12, .14), (-.08, .22, -.16, .14), (.02, .20, .13, .15), (-.21, .68, .06, .08), (.24, .70, -.03, .08), (.05, .82, .06, .08)]
    cushions(k, L, ("shrub", "beech0"), .195, (0, .16, 0), (1.05, 1.60), "#D7787A", count=17, seed=12, loose=.45); k.tufts([(.25, .12), (-.24, .16), (-.05, -.27)], h=.11)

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
    k.wob = .003; cobblering(k, 13, .375, .375, 3); mound(k, .345, .345, .060, .030); r = random.Random(5)
    for i in range((30, 14, 6)[k.lod]):
        o = .30 * math.sqrt((i + .5) / (30, 14, 6)[k.lod]); a = i * 2.39996; q = o / .30; nm, w, h = (("tulip", .17, .25), ("poppy", .17, .27), ("lavender", .17, .24))[i % 3] if q < .55 else (("row:mix", .24, .125), ("daisy", .16, .145), ("row:mix", .24, .125))[i % 3]
        flowers(k, nm, math.sin(a) * o, math.cos(a) * o, .080 - .045 * q * q, w * (1, 1.25, 2.0)[k.lod], h, r, 2, crop=(.25 * (i % 3), 0, .25 * (i % 3) + .5, 1) if nm == "row:mix" else (0, 0, 1, 1))
    k.tufts([(.41, .10), (-.36, .24), (.10, -.42), (-.25, -.34)], h=.08)
@asset("blumenbeet2", 1, 1, "small", seed=52, kind="prop")
def blumenbeet2(k):
    """A raised bed of old boards: rows of tulips behind a border of daisies."""
    k.wob = .003; W, D, H = .82, .50, .15; r = random.Random(6)
    for sz in (-1, 1):
        for q in range(2): k.bar((-W / 2 + r.uniform(-.008, .008), .038 + q * .074, sz * D / 2), (W / 2 + r.uniform(-.008, .008), .038 + q * .074, sz * D / 2), .026, .070, ("#94805F", "#85735A")[q], "timber", (0, 1, 0), .006, .003, .4, keep=True, caps="flat")
    for sx in (-1, 1):
        k.bar((sx * W / 2, .075, -D / 2), (sx * W / 2, .075, D / 2), .026, .142, "#8C7A5E", "timber", (0, 1, 0), .006, .002, .4, keep=True, caps=False)
        for sz in (-1, 1): k.box(.046, .185, .046, "#7A6A52", sx * (W / 2 - .008), -.01, sz * (D / 2 - .008), surf="timber", vert=True, keep=not k.far, wob=0, hide="-y")
    k.poly([(-W / 2, .118, D / 2), (W / 2, .118, D / 2), (W / 2, .118, -D / 2), (-W / 2, .118, -D / 2)], [(0, 0), (W, 0), (W, D), (0, D)], "#FFFFFF", "soil", (0, 1, 0))
    for j, (z, nm, w, h) in enumerate(((-.16, "tulip", .20, .29), (-.02, "tulip", .19, .25), (.13, "daisy", .17, .17))):
        n = (7, 4, 2)[k.lod]
        for i in range(n): flowers(k, nm, -.34 + .68 * (i + .5 + r.uniform(-.15, .15)) / n, z + r.uniform(-.02, .02), .115, w * (1, 1.4, 2.2)[k.lod], h, r, 2)
    if not k.far: [stand(k, "row:mix", x, .262, .34, .10, 0, (0, .6), "#FFFFFF", .125, 1, (.6, 1), (u, .1, u + .5, 1), (0, .2)) for x, u in ((-.22, 0), (.20, .4))]
    k.tufts([(-.44, .22), (.45, -.10), (-.10, .31), (.28, -.30), (-.46, -.25)], h=.09)
@asset("blumenbeet3", 1, 1, "small", seed=53, kind="prop")
def blumenbeet3(k):
    """Half a wine barrel full of geraniums, two clay pots beside it."""
    k.wob = .003; r = random.Random(7); P = [(.185, -.005), (.212, .07), (.226, .15), (.224, .215), (.206, .215)]; m = 16 if k.near else 8 if k.lod == 1 else 6
    for (r0, y0), (r1, y1) in zip(P, P[1:]):
        for i in range(m):
            a, b = 6.2832 * i / m, 6.2832 * (i + 1) / m; q = ((r0, y0, a), (r0, y0, b), (r1, y1, b), (r1, y1, a)); lift = .004 * (i % 2) if k.near else 0; k.poly([(math.sin(t) * (o + lift), y, math.cos(t) * (o + lift)) for o, y, t in q], [(y * 1.4 + i * .37, (0 if t == a else .10) + i * .19) for o, y, t in q], ("#8A6A48", "#7C5E40", "#94744F")[i % 3], "timber", [norm((math.sin(t), (0 if y1 > y0 + .001 else 1), math.cos(t))) for o, y, t in q], wear=.5 if y1 == y0 else 0)
    for y, o in ((.045, .2085), (.165, .2300)): k.lathe([(o - .003, -.012), (o + .002, -.011), (o + .003, .011), (o - .002, .012)], IRON, m, 0, y, 0, cap=False, keep=k.lod < 2)
    k.disc(.205, "#FFFFFF", 0, .195, 0, 12, surf="soil")
    for i in range((13, 7, 3)[k.lod]):
        n = (13, 7, 3)[k.lod]; o = .165 * math.sqrt((i + .3) / n); a = i * 2.39996; flowers(k, "row:red", math.sin(a) * o, math.cos(a) * o, .195, .22 * (1, 1.2, 1.7)[k.lod], .20 - .04 * o / .16, r, 2, crop=(.12 * (i % 4), 0, .12 * (i % 4) + .5, 1), lean=.35)
    if not k.far:
        for i in range(8 if k.near else 4): a = 6.2832 * i / (8 if k.near else 4) + .2; stand(k, "row:red", math.sin(a) * .215, math.cos(a) * .215, .20, .125, a, (math.sin(a) * .5, math.cos(a) * .5), "#FFFFFF", .165, 1, (.6, 1), (.1 * (i % 5), .1, .1 * (i % 5) + .45, 1), (0, .3))
    with k.at(.30, 0, .16): k.pot(0, 0, "daisy", .80)
    with k.at(-.29, 0, .20): k.pot(0, 0, "lavender", .92)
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
    """Wild blueberries; level 1: green berries only, 2: some are ripe, 3: full, a basket stands ready."""
    k.block(-.18, .18, -.18, .18); L = [(0, .22, 0, .16), (.17, .16, .07, .13), (-.17, .17, -.03, .14), (.05, .15, -.17, .13), (-.06, .13, .18, .12), (.10, .30, -.04, .10), (-.09, .31, .05, .10), (.24, .10, -.10, .09), (-.26, .10, .12, .09)]; canes(k, 5, .16, .18, .008, 3, "#7A5C46"); cushions(k, L, ("shrub",), .165, (0, .08, 0), (.92, 1.30), "#EEFFE6", count=17, seed=9, loose=.35)
    def berries(lo, hi, cols, s):
        for i in range(lo, hi):
            r = random.Random(i * 7 + 1); l = L[i % len(L)]; a = i * 2.39996 + .8; t = r.uniform(-.35, .70); e = math.sqrt(1 - t * t); o = l[3] * 1.06
            for q in range(2 if k.near else 1): b = a + .20 * q; k.ball(s * r.uniform(.9, 1.12), cols[(i + q) % len(cols)], l[0] + math.sin(b) * e * o, l[1] + t * o - .012 * q, l[2] + math.cos(b) * e * o, seg=5, surf="plaster", keep=k.near or i % 3 == 0)
    if not k.far:
        with k.level(1, 1): berries(0, 9, ("#8FA05C", "#A39A62"), .0135)
        with k.level(2): berries(0, 10, ("#3E4C80", "#4A5A92", "#34406E"), .0185)
        with k.level(3):
            berries(10, 20, ("#3E4C80", "#4A5A92", "#34406E"), .0185); basket(k, .32, .30, .068, .060, .5); [k.ball(.0175, ("#3E4C80", "#4A5A92")[i % 2], .32 + math.sin(i * 2.4) * .012 * i ** .7, .046 + .008 * (i < 3), .30 + math.cos(i * 2.4) * .012 * i ** .7, seg=5, surf="plaster") for i in range(8 if k.near else 0)]; k.disc(.056, "#3E4C80", .32, .042, .30, 8, surf="plaster")
    for i, (x, z) in enumerate(((-.30, .30), (.34, -.24), (-.34, -.20))[:3 if k.near else 1 if k.lod else 0]): r = random.Random(i); tuft3(k, "fern", x, .004, z, .20, .13, r, 2, (.95, 1.15), "#FFFFFF", .45)
    k.tufts([(.10, .33), (-.16, -.33)], h=.08)
def cep(k, x, z, s, y=0, tilt=0, seed=0):
    """A cep: thick pale stem, brown cap with a light underside."""
    with k.at(x, y - .006, z, ry=seed * 1.7, rx=tilt): m = 9 if k.near else 6; k.lathe([(.024 * s, 0), (.030 * s, .016 * s), (.019 * s, .062 * s)], "#D9CBB0", m, surf="plaster", cap=False, keep=k.lod < 2, rough=.05); k.lathe([(.017 * s, .058 * s), (.048 * s, .055 * s)], "#CDBD8E", m, surf="plaster", cap=False, keep=k.lod < 2); k.lathe([(.048 * s, .055 * s), (.0525 * s, .064 * s), (.044 * s, .082 * s), (.024 * s, .094 * s), (0, .097 * s)], ("#7A4C2C", "#8A5833", "#6B4227")[seed % 3], m, surf="painted", cap=False, keep=k.lod < 2, rough=.05)
def chanterelle(k, x, z, s, y=0, tilt=0, seed=0):
    with k.at(x, y - .006, z, ry=seed * 1.3, rx=tilt): m = 8 if k.near else 5; k.lathe([(.008 * s, 0), (.011 * s, .024 * s), (.022 * s, .046 * s), (.040 * s, .058 * s), (.036 * s, .061 * s), (.012 * s, .048 * s)], ("#C98A2C", "#D39A38")[seed % 2], m, surf="plaster", cap=False, keep=k.near, rough=.22)
@asset("pilzstelle", 1, 1, "small", seed=62, kind="prop")
def pilzstelle(k):
    """An old stump in the moss with ferns; ceps and chanterelles come back one after the other (level = ripe + 1)."""
    k.block(-.30, -.04, -.27, -.01); r = random.Random(3); n = 12 if k.near else 7 if k.lod == 1 else 5; H_ = lambda a: .150 + .035 * math.sin(a * 2 + 1) + .02 * noise3(math.sin(a) * 2, 1, math.cos(a) * 2, 5); cx, cz = -.17, -.14
    rad = lambda a, t: (.118 + .055 * (1 - t) ** 2.2 * (.6 + .6 * math.cos(5 * a + 1)) + .010 * math.cos(3 * a)) * (1 if t < 1 else 1); V, F = [], []; rows = (0, .22, .55, 1) if k.near else (0, 1)
    for t in rows: V += [(cx + math.sin(6.2832 * i / n) * rad(6.2832 * i / n, t), -.012 + (H_(6.2832 * i / n) + .012) * t, cz + math.cos(6.2832 * i / n) * rad(6.2832 * i / n, t)) for i in range(n)]
    for i in range(len(rows) - 1): F += [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for j in range(n)]
    with k.having(moss=2, dirt=.6): k.mesh(V, F, "#FFFFFF", "bark", 70)
    top = V[-n:]; c = (cx, .150, cz); ox = [k.R.random()] * 2
    for i in range(n): j = (i + 1) % n; k.poly([top[i], top[j], c], [((p[2] - cz) * 2.2, .5 + (p[0] - cx) * 2.2) for p in (top[i], top[j], c)], "#B79A72", "timber", (0, 1, 0), wear=0)
    for i in range((13, 5, 2)[k.lod]):       # moss cushions, on the ground and over the roots
        a = i * 2.39996; o = .05 + .085 * math.sqrt(i); x, z = -.02 + math.sin(a) * o, .02 + math.cos(a) * o; w = r.uniform(.15, .23) * (1, 1.6, 2.4)[k.lod]; q = r.uniform(0, 6); C, S = math.cos(q) * w / 2, math.sin(q) * w / 2; y = .008 + .002 * (i % 5); P = [(x - C - S, y, z + S - C), (x - C + S, y, z + S + C), (x + C + S, y, z - S + C), (x + C - S, y, z - S - C)]; k.poly(P, k.cell("moss"), tint("#F2FFC0", r.uniform(1.0, 1.35)), "leaf", (0, 1, 0), ao=.9)
    if k.near: [fleck(k, (cx + math.sin(a) * .135, .035 + .05 * (i % 3), cz + math.cos(a) * .135), (math.sin(a), .5, math.cos(a)), .12, "moss", i, (cx, 0, cz), (.7, 1), "#F2FFC0*1.2", (0, 0), .1) for i, a in enumerate((.3, 1.1, 2.0, 2.9, 4.4, 5.5))]
    for i, (x, z, s) in enumerate(((.24, -.24, 1.1), (-.36, .10, .8), (.02, -.32, .9), (.36, .02, .65))[:(4, 2, 1)[k.lod]]): tuft3(k, "fern", x, .004, z, .27 * s, .185 * s, r, 3, (1.0, 1.2), "#FFFFFF", .5, ao=.4, wind=.3)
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
    for i in range((9, 5, 2)[k.lod]): a = i * 2.39996; o = .085 * math.sqrt(i); h = r.uniform(.62, .95) * (1 - .25 * o / .25); tuft3(k, "reed", math.sin(a) * o, -.02, math.cos(a) * o, h * .44 * (1, 1.2, 1.7)[k.lod], h, r, 2 if k.lod < 2 else 3, (.95, 1.28), "#FFFFFF", .22, ao=.35, segs=2 if k.near else 1, wind=.8)
    if k.near:
        for i in range(7): a = i * .9; o = r.uniform(.16, .30); d = (math.sin(a) * .7, 1, math.cos(a) * .7); leaf3(k, (math.sin(a) * .10, 0, math.cos(a) * .10), d, r.uniform(.32, .5), .026, "lime", .9, .5, "#D8DDA0", (.45, 1), (0, .7), 3, (.8, 1, .7, 0))

@asset("stein", 1, 1, "small", seed=71, kind="prop")
def stein(k): k.block(-.24, .24, -.18, .18); k.rock(0, 0, 0, .58, .40, .44, seed=4, sub_=7 if k.near else 3 if k.lod == 1 else 2, rough=.30, sink=.18); k.rock(.27, 0, .17, .19, .13, .16, seed=9, sub_=3 if k.near else 1, sink=.22) if not k.far else None; k.tufts([(-.27, .12), (.12, .24), (.33, .03), (-.10, -.25), (-.24, -.12)], h=.10)
@asset("stein2", 1, 1, "small", seed=72, kind="prop")
def stein2(k):
    """Three flat stones fallen against each other."""
    k.block(-.30, .30, -.18, .20); k.rock(-.13, 0, -.02, .44, .20, .36, "#F1EADF", 14, sub_=5 if k.near else 2, rough=.30, sink=.18)
    with k.at(.17, .02, .05, ry=.5, rz=.32): k.rock(0, 0, 0, .40, .15, .30, "#DADCD8", 21, sub_=5 if k.near else 2, rough=.28, sink=.25)
    if not k.far: k.rock(.02, 0, .25, .17, .11, .14, "#FFFFFF", 30, sub_=3 if k.near else 1, sink=.22)
    k.tufts([(-.34, .06), (-.10, .20), (.36, .12), (.16, -.18), (-.20, -.22)], h=.10); (tuft3(k, "fern", .30, .0, -.12, .20, .13, random.Random(2), 2, (.95, 1.1), "#FFFFFF", .5) if not k.far else None)
@asset("stein3", 1, 1, "small", seed=73, kind="prop")
def stein3(k):
    """A leaning slab, taller than wide."""
    k.block(-.18, .18, -.14, .14)
    with k.at(0, 0, 0, rz=.14, rx=-.08): k.rock(0, 0, 0, .36, .66, .25, "#EFEDE6", 33, sub_=7 if k.near else 3 if k.lod == 1 else 2, rough=.26, sink=.14)
    if not k.far: k.rock(-.22, 0, .10, .21, .15, .18, "#FFFFFF", 5, sub_=3 if k.near else 1, sink=.2)
    k.tufts([(-.10, .19), (.20, .10), (.16, -.14), (-.20, -.10)], h=.11)
