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
LEAF = {"broad": ("linden", (159, 360), (158, 281), 30), "light": ("linden", (305, 101), (316, 40), 24), "dark": ("beech1", (342, 379), (340, 290), 28), "lime": ("beech1", (222, 426), (241, 346), 23), "sun": ("sunflower", (102, 437), (27, 429), 25), "kohl": ("cabbage", (163, 186), (228, 184), 22), "kohl2": ("cabbage", (96, 172), (31, 171), 23), "kohl3": ("cabbage", (150, 200), (243, 200), 30)}
OVAL = {2: (0, 1, 0), 3: (0, .95, .72, 0), 4: (0, .88, 1, .66, 0)}
def leaf3(k, p, d, ln, wd, pic="broad", bend=.35, fold=.25, color="#FFFFFF", ao=(.6, 1), wind=(0, .3), n=3, shape=None, mid=None, roll=0, frill=0):
    """One leaf as a bent, folded shape of its own: from p along d, falling over by `bend`."""
    if k.lod: n = 2; shape = None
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
            k.box(w, .150, .014, "#A58D6C", 0, 0, 0, b=.004, surf="timber", keep=True, wob=0); named = "crop:" + crop in layout.B; y0 = .046 if named else .012; ph = .138 - y0; pw = w - .022; k.poly([(-pw / 2, y0, .0078), (pw / 2, y0, .0078), (pw / 2, y0 + ph, .0078), (-pw / 2, y0 + ph, .0078)], k.cell("white", .3, .3, .7, .7), "#E9DFC4", "art", (0, 0, 1))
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
    top = lambda x, z: (hc * wave(x, z) * (1 - .30 * low(x, z)) + n8(x, z) * .5) * smooth((min(x1 - x, x - x0, z1 - z, z - z0) - .03 + n8(x, z)) / .07 + .15)
    q = .06; nn = (9, 4, 2)[k.lod]; fx = lambda a, b, n: [a + q * .5, a + q * 1.6] + [a + q * 1.6 + (b - a - q * 3.2) * i / (n - 1) for i in range(1, n - 1)] + [b - q * 1.6, b - q * .5] if not k.far else [a + q, a + q * 2, b - q * 2, b - q]
    with k.having(moss=0, dirt=.6 if not k.far else 0): field(k, top, 0, 0, 0, 0, fx(x0, x1, nn), fx(z0, z1, nn), "straw", tint(straw if ripe else "#8FB25E", .80 if not k.far else .95), ao=(lambda x, z: .42 + .30 * min(1, top(x, z) / hc)) if not k.far else (lambda x, z: .45 + .5 * min(1, top(x, z) / hc)))
    def one(x, z, ry, w, h, cut, segs, a, lean): lo = low(x, z); d = (lean[0] + lo * .9, lean[1] + lo * .35); hh = h * wave(x, z) * (1 - .22 * lo); stand(k, name, x, z, w, hh * (1 - cut), ry, d, tint(C, r.uniform(*tone) * (1 + .10 * noise3(x * 1.4, 3, z * 1.4, seed))), hh * cut * .92, segs, (a, 1), (0, cut * .93, 1, .985), (.25 * cut, .75), 1.25)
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
    with k.at(x, 0, z, ry=ry, rx=lean):
        k.lathe([(.060, -.01), (.044, h * .30), (.036, h * .42), (.048, h * .58), (.052, h * .66)], tint("#E6CB8C", .85), 10, surf="straw", cap=False, keep=True, rough=.10); k.lathe([(.040, h * .385), (.0415, h * .42), (.040, h * .455)], "#8E7038", 10, surf="straw", cap=False)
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
    cushions(k, [(.05, .32, -.03, .20), (-.18, .19, .05, .17), (.17, .17, .13, .165), (.11, .16, -.18, .15), (-.08, .14, .20, .14), (-.15, .15, -.17, .14), (.03, .51, -.05, .12), (-.08, .40, .04, .12)], ("beech1", "linden", "beech0"), .20, (0, .16, 0), (.80, 1.16), count=30, seed=5); k.tufts([(.27, .16), (-.26, .20), (-.12, -.28), (.10, .32)], h=.10)
