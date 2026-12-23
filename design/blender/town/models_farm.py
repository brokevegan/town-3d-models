"""Group "farm": muehle (windmill), bauernhof (barn with silo; levels: 1 plain, 2 watering can, 3 tractor, 4 both), huehnerstall, kuhweide,
schafweide, obstgarten, foersterhaus, teich. The animals are not in here: the pens leave room for them (the game puts them in).
Order: general helpers (the first block is copied from models_homes.py and models_small.py, so that a change there cannot break the farm),
farm helpers (sacks, hay, wheels, rail fences ...), then one function per model."""
import random
from contextlib import contextmanager, nullcontext
from registry import asset
from kit import *
import layout
from models_trees import pathway, along, conifer, broadleaf

SAND, SAND2, OAK, OAK2, LIME = "#EDE7DC", "#D9CDB8", "#4C382B", "#6A4E39", "#EDE6D6"
GREY, GREY2, HAY, JUTE, FLOUR = "#8E8273", "#A59987", "#F2E2B4*1.10", "#B09670", "#D8CCB2"      # weathered boards, hay (a tint on straw), sacks
PI = math.pi
def have(name, other=None): return name if name in layout.B else other      # a picture the lead has not drawn yet

# ---------- general helpers (from models_homes.py and models_small.py) ----------
def lite(k, p, q, w, h, color, surf="timber", up=(0, 0, 1), hide="", keep=False, grid=0):
    """A sharp-edged beam (12 triangles): for everything nobody looks at closely."""
    k.bar(p, q, w, h, color, surf, up, 0, 0, 9, hide, True, keep, 1, grid)
def tim(k, p, q, w=.046, t=.013, color=OAK, z=0):
    """One beam of a timber frame that ends at other beams (no end faces: half the triangles of k.timber). Thin ones vanish far away."""
    L = math.dist(p, q)
    if abs(p[0] - q[0]) > .02 and abs(p[1] - q[1]) > .02: u = ((q[0] - p[0]) / L * .022, (q[1] - p[1]) / L * .022); p, q, t = (p[0] - u[0], p[1] - u[1]), (q[0] + u[0], q[1] + u[1]), t * .74   # braces run in under the posts and rails
    w *= 1 + (k.R.random() - .5) * .16; j = [(k.R.random() - .5) * .008 if k.near else 0 for _ in range(4)]
    if k.far:
        if w > .050 or L > .55: k._flat((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, L, w * 1.05, t, color, "timber", z, math.atan2(q[1] - p[1], q[0] - p[0]), False)
        return
    k.bar((p[0] + j[0], p[1] + j[1], z + t / 2), (q[0] + j[2], q[1] + j[3], z + t / 2), w, t, color, "timber", (0, 0, 1), min(.005, t * .4), .0026, .27, "-z", False, keep=True)
@contextmanager
def low(k, lod=1):
    """Everything inside is drawn as it looks from farther away: for sides hardly anybody sees."""
    old = (k.lod, k.near, k.far); l = max(lod, k.lod); k.lod, k.near, k.far = l, l == 0, l == 2; yield; k.lod, k.near, k.far = old
def slab(k, w, h, d, color, x=0, y=0, z=0, surf="ashlar", b=.007, hide="", vert=False, keep=False, wob=0, grid=0, seg=9):
    """Like k.box, with rounded edges but flat ends (28 triangles instead of 60 to 110)."""
    b = b if k.near else 0; ax = "y" if vert else max((("x", w), ("z", d), ("y", h)), key=lambda t: t[1])[0]; hid = [hide[i:i + 2] for i in range(0, len(hide), 2)]
    P, up, dims, names = {"x": (((x - w / 2, y + h / 2, z), (x + w / 2, y + h / 2, z)), (0, 1, 0), (d, h), {"x": ("x", 1), "y": ("z", 1), "z": ("y", -1)}), "y": (((x, y, z), (x, y + h, z)), (0, 0, 1), (w, d), {"y": ("x", 1), "z": ("z", 1), "x": ("y", 1)}), "z": (((x, y + h / 2, z - d / 2), (x, y + h / 2, z + d / 2)), (0, 1, 0), (w, h), {"z": ("x", 1), "y": ("z", 1), "x": ("y", 1)})}[ax]
    fl = lambda q, sg: q if sg > 0 else ("-" if q == "+" else "+"); k.bar(P[0], P[1], dims[0], dims[1], color, surf, up, b, wob, seg, "".join(fl(q[0], names[q[1]][1]) + names[q[1]][0] for q in hid), "flat", keep, 1, grid)
def quader(k, w, h, d, x=0, y=0, z=0, surf="brick", color="#FFFFFF", hide=("-y",), wear=.35):
    """A block of masonry whose courses always lie level (k.box lets the pattern run along its longest side)."""
    S = LAYERS[surf]["size"]; o = round(k.m.o[0] * 2 + x * 3 + z, 2); n = max(1, round(h / .35)) if k.near else 1; X0, X1, Z0, Z1 = x - w / 2, x + w / 2, z - d / 2, z + d / 2
    for nm, a, b, nn, u in (("+z", (X0, Z1), (X1, Z1), (0, 0, 1), X0), ("+x", (X1, Z1), (X1, Z0), (1, 0, 0), X1), ("-z", (X1, Z0), (X0, Z0), (0, 0, -1), X1 + d), ("-x", (X0, Z0), (X0, Z1), (-1, 0, 0), X1 + d + w)):
        if nm in hide: continue
        L = math.dist(a, b)
        for i in range(n): y0, y1 = y + h * i / n, y + h * (i + 1) / n; k.poly([(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], [(u / S + o, y0 / S), ((u + L) / S + o, y0 / S), ((u + L) / S + o, y1 / S), (u / S + o, y1 / S)], color, surf, nn, wear=wear)
    if "+y" not in hide: k.poly([(X0, y + h, Z1), (X1, y + h, Z1), (X1, y + h, Z0), (X0, y + h, Z0)], [(X0 / S + o, 0), (X1 / S + o, 0), (X1 / S + o, d / S), (X0 / S + o, d / S)], color, surf, (0, 1, 0), wear=wear)
def schlot(k, x, y, z, h, w=.14, d=None, pots=1, smoke=True):
    """The chimney of the kit; from farther away a plain one."""
    if k.near: k.chimney(x, y, z, h, w, d, pots=pots, smoke=smoke); return
    d = d or w; quader(k, w, h, d, x, y, z); k.box(w + .05, .035, d + .05, SAND, x, y + h - .03, z, b=0, surf="ashlar", keep=True)
    if not k.far: [k.cyl(.032, .026, .085, CLAY, x + (i - (pots - 1) / 2) * w * (.55 if pots == 2 else .36) * (1 if d <= w or pots > 1 else 0), y + h, z, 9 if k.near else 5, keep=True) for i in range(pots)]
    if smoke: k.anchor("smoke", x, y + h + .12, z)
def bogen(k, x, y, rx, ry, w, t, color, surf="ashlar", n=5):
    """The curved trim of an arch for the middle distance: only its front."""
    S = LAYERS[surf]["size"]; C = lambda i, q: (x + (rx + q * w / 2) * math.cos(math.pi * i / n), y + (ry + q * w / 2) * math.sin(math.pi * i / n), t)
    for i in range(n): p = [C(i, -1), C(i, 1), C(i + 1, 1), C(i + 1, -1)]; k.poly(p, [(a[0] / S, a[1] / S) for a in p], color, surf, (0, 0, 1))
def fleck(k, q, n, s, pic, roll, mid, ao, tone, wind=.12, crop=(0, 0, 1, 1), soft=.35):
    """A twig seen from the front: a leaf picture that lies on a hedge or crown with its face along n, lit as part of the round shape about mid."""
    n = norm(n); X = norm(cross((0, 1, 0) if abs(n[1]) < .92 else (0, 0, -1), n)); Y = cross(n, X); c, d = math.cos(roll) * s / 2, math.sin(roll) * s / 2; X, Y = add(mul(X, c), mul(Y, d)), add(mul(X, -d), mul(Y, c)); P = [add(q, add(mul(X, u), mul(Y, v))) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    k.poly(P, k.cell(pic, *crop), f"leaf*{round(tone, 2)}", "leaf", [norm(add(norm(sub(p, mid)), mul(n, soft))) for p in P], ao=[ao * .86, ao * .86, min(1, ao * 1.06), min(1, ao * 1.06)], wind=[wind * .6, wind * .6, wind, wind])
def leafcard(k, x, y, z, w, h, name, rz=0, tilt=0, yaw=0, tone=1.0, ao=(.6, 1), crop=(0, 0, 1, 1), wind=.3):
    """A drawn leaf picture hanging on a wall or lying on a hedge."""
    with k.at(x, y, z, ry=yaw, rx=-tilt, rz=rz): k.poly([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], k.cell(name, *crop), f"leaf*{round(tone, 2)}", "leaf", [(-.3, .3, 1), (.3, .3, 1), (.3, .7, .8), (-.3, .7, .8)], ao=[ao[0], ao[0], ao[1], ao[1]], wind=[0, 0, wind, wind])
def climber(k, pts, name="rose", s=.17, gap=.075, spread=.07, stem=True, seed=1, tone=(.82, 1.1)):
    """A plant that climbs a wall along pts (in the frame of the wall): a woody stem and overlapping leaves."""
    r = random.Random(seed); L = [0]
    for a, b in zip(pts, pts[1:]): L.append(L[-1] + math.dist(a, b))
    def at(t):
        for i in range(len(pts) - 1):
            if t <= L[i + 1] or i == len(pts) - 2: f = (t - L[i]) / max(1e-6, L[i + 1] - L[i]); return tuple(p + (q - p) * f for p, q in zip(pts[i], pts[i + 1]))
    if stem and k.near: n = max(3, round(L[-1] / .14)); k.tube([(*add((*at(L[-1] * i / n), 0), (r.uniform(-1, 1) * .012, 0, 0))[:2], .012) for i in range(n + 1)], [.011 * (1 - .7 * i / n) for i in range(n + 1)], "#6B5642", 5, "bark")
    n = max(2, round(L[-1] / (gap * (1, 2.2, 5)[k.lod]))); g = (1, 1.5, 2.5)[k.lod]
    for i in range(n):
        x, y = at(L[-1] * (i + r.random()) / n)
        for q in range(2 if k.near else 1): w = s * g * r.uniform(.8, 1.25); leafcard(k, x + r.uniform(-1, 1) * spread, y + r.uniform(-1, 1) * spread * .6, .026 + .018 * q + r.random() * .012, w, w, name, r.uniform(-.7, .7), r.uniform(-.1, .45), r.uniform(-.4, .4), r.uniform(*tone), (.55 + .2 * q, .85 + .15 * q))
def shrub(k, x, z, w=.26, h=.28, pic="shrub", n=15, y=0, seed=1, tone=(.8, 1.08)):
    """A loose bush: twigs from the ground, leaning outwards."""
    r = random.Random(seed); n = max(3, round(n * (1, .45, .2)[k.lod])); g = (1, 1.25, 1.7)[k.lod]
    for i in range(n): a = i * 2.39996 + r.random(); t = (i + .5) / n; inc = .15 + 1.05 * t; d = (math.sin(a) * math.sin(inc), math.cos(inc), math.cos(a) * math.sin(inc)); k.spray((x + d[0] * w * .10, y - .02, z + d[2] * w * .10), d, h * (1.12 - .30 * t) * g * r.uniform(.85, 1.1), pic, r.uniform(-.5, .5), .22, .95, (x, y + h * .30, z), (.42, 1), f"leaf*{round(r.uniform(*tone), 2)}", (.05, .5), soft=.5)
def treelet(k, x, z, H=1.4, R=.42, seed=3, pics=("beech0", "linden"), n=60, size=.25, fruit=None, r0=.032, first=.40, tone=(.82, 1.12), bark="#FFFFFF", flat=.88, lime=False):
    """A small garden tree: a crooked trunk, five to seven limbs, each of which carries its own cushion of leaves, so that the crown has lumps, light and gaps."""
    r = random.Random(seed)
    with k.at(x, 0, z):
        k.block(-r0 * 1.3, r0 * 1.3, -r0 * 1.3, r0 * 1.3); top = H - R * flat; hs = max(.34, min(.62, first)) * H * .92; P = pathway(r, (0, -.02, 0), (r.uniform(-.16, .16), 1, r.uniform(-.16, .16)), top + R * .15, 6, .3, .45)
        k.tube(P if not k.far else [P[0], P[3], P[5]], [r0 * (1.45, 1.08, .95, .82, .64, .44, .2)[i] for i in (range(7) if not k.far else (0, 3, 5))], bark, 8, "bark", keep=True, flare=(lambda a, i: 1 + .22 * math.cos(3 * a + seed) * math.exp(-1.3 * i)) if k.near else None); (k.tube([(P[0][0], -.02, P[0][2]), lerp(P[0], P[1], .35), P[1], P[2]], [r0 * 2.15, r0 * 1.66, r0 * 1.22, r0 * 1.03], "#E6E0D2", 8, "plaster") if lime and not k.far else None); c = (P[5][0], top, P[5][2]); m = 7 if R > .36 else 6; B = [(add(c, (0, R * flat * .52, 0)), .50)]
        for i in range(m):
            a = i * 2.39996 + seed + r.uniform(-.25, .25); lv = (i + .5) / m; e = add(c, (math.sin(a) * R * r.uniform(.50, .66) * (1.05 - .30 * lv), R * flat * (-.42 + .66 * lv) + r.uniform(-.03, .03), math.cos(a) * R * r.uniform(.50, .66) * (1.05 - .30 * lv))); B.append((e, r.uniform(.40, .52)))
            t = min(.95, (hs + (e[1] - hs) * .30) / (top + R * .15)); p, _ = along(P, max(.3, t)); (k.tube([p, add(lerp(p, e, .45), (r.uniform(-.02, .02), -R * .05, r.uniform(-.02, .02))), add(e, (0, -R * .06, 0))], [r0 * .56, r0 * .38, r0 * .14], bark, 5, "bark") if not k.far else None)
        each = max(2, round(n * 3.0 * (1, .33, .10)[k.lod] / len(B))); g = size * (.84, 1.5, 2.1)[k.lod]; low_ = c[1] - R * flat
        if k.far: k.ball(R * .52, "#5F7348", *c, sy=flat, seg=9, surf="grass", keep=True)
        for b, (e, q) in enumerate(B):
            for i in range(each):
                v = 1 - 1.62 * (i + .5) / each; a = i * 2.39996 + b; s = math.sqrt(max(0, 1 - v * v)); d = (s * math.sin(a), v, s * math.cos(a)); f = R * q * r.uniform(.62, 1.0) * (.82 if k.far else 1); p = add(e, (d[0] * f, d[1] * f * .86, d[2] * f)); out = sub(p, c); far = min(1, math.sqrt(dot(out, out)) / R); hh = min(1, max(0, (p[1] - low_) / (2 * R * flat))); ao = (.40 + .60 * far ** 1.3) * (.66 + .34 * hh) * (1 - .26 * max(0, v) ** 2); nn = add(d, mul((r.uniform(-.55, .55), r.uniform(-.15, .75), r.uniform(-.55, .55)), .35 if k.far else 1)); mid = lerp(c, e, .45)
                if i % 4 == 3: k.spray(add(p, mul(d, -g * .30)), norm(add(d, (r.uniform(-.4, .4), .1, r.uniform(-.4, .4)))), g * r.uniform(.85, 1.1), pics[i % len(pics)], r.uniform(0, 6.28), .22, 1, mid, (ao * .62, min(1, ao * 1.05)), f"leaf*{round(r.uniform(*tone), 2)}", (.2, .6), 1, .45)
                else: fleck(k, p, nn, g * r.uniform(.85, 1.18), pics[(i + b) % len(pics)], r.uniform(0, 6.28), mid, ao, r.uniform(*tone), .45, soft=.40)
        if fruit and not k.far:
            for i in range(9 if k.near else 4): e, q = B[1 + i % (len(B) - 1)]; a = i * 2.39996 + 1; k.ball(fruit[1], fruit[0], e[0] + math.sin(a) * R * q * .95, e[1] - R * q * .45, e[2] + math.cos(a) * R * q * .95, seg=7, keep=True)
    return [(add(e, (x, 0, z)), R * q) for e, q in B]
def twig(k, p, n, size, pic, roll, c, ao, color, wind=(.1, .4), tilt=.45, wd=1.0, bend=.16):
    """A twig that lies on a cushion of leaves like a shingle: p its middle, n where the cushion faces there, c the middle of the cushion."""
    n = norm(n); t = sub((0, 1, 0), mul(n, n[1])); t = norm(t) if dot(t, t) > .02 else norm(cross(n, (math.sin(roll * 9), .1, math.cos(roll * 9)))); s = cross(t, n); cr, sr = math.cos(roll), math.sin(roll); t = add(mul(t, cr), mul(s, sr)); d = norm(add(mul(t, math.cos(tilt)), mul(n, math.sin(tilt)))); X = norm(cross(d, n)); Z = cross(X, d); Z = Z if dot(Z, n) > 0 else mul(Z, -1); cl = k.cell(pic); w = size * wd / 2
    q = [(-1, 0), (1, 0), (1, 1), (-1, 1)]; V = [add(p, add(mul(X, u * w), add(mul(d, size * (v - .5)), mul(Z, -bend * size * ((v - .4) ** 2 * 2 + .35))))) for u, v in q]; k.poly(V, cl, color, "leaf", [add(norm(sub(e, c)), add(mul(n, .5), (0, .15, 0))) for e in V], ao=[ao[0], ao[0], ao[1], ao[1]], wind=[wind[0], wind[0], wind[1], wind[1]])
def cushions(k, lobes, pics, size, mid, tone=(.82, 1.10), count=24, seed=1, low=-.55, wind=.5, loose=.18, floor=0, grow=(1, 1.5, 2.6), keep=(1, .42, .10), dark=.62):
    """Foliage in cushions: each lobe (x, y, z, r) carries its own coat of twigs, so that a crown has lumps, light and gaps. loose: how many
    twigs stick out of the coat."""
    r = random.Random(seed); hi = max(l[1] + l[3] for l in lobes); R0 = sum(l[3] ** 2 for l in lobes); far = max(math.dist(l[:3], mid) + l[3] for l in lobes)
    for li, (cx, cy, cz, rr) in enumerate(lobes):
        n = max(3 if k.near else 2, round(count * len(lobes) * rr * rr / R0 * keep[k.lod]))
        for i in range(n):
            t = 1 - (1 - low) * (i + .5) / n; a = i * 2.39996 + li * 1.7; e = math.sqrt(max(0, 1 - t * t)); d = norm((e * math.sin(a) + r.uniform(-.2, .2), t + r.uniform(-.1, .2), e * math.cos(a) + r.uniform(-.2, .2))); ln = size * r.uniform(.82, 1.18) * grow[k.lod]; ot = rr * (r.uniform(.72, .98) if not k.far else .55); p = (cx + d[0] * ot, max(floor + ln * .42, cy + d[1] * ot), cz + d[2] * ot)
            deep = min((math.dist(p, l[:3]) / l[3] for q, l in enumerate(lobes) if q != li), default=2)
            if deep < .62 and not k.far: continue      # inside a neighbour: nobody sees it
            u = min(1, math.dist(p, mid) / far); hh = min(1, max(0, (p[1] - floor) / (hi - floor))); lit = (dark + (1 - dark) * hh) * (.66 + .34 * u) * (.74 + .26 * min(1, max(0, deep - .5) * 1.5)); out = r.random() < loose
            twig(k, p, d, ln, pics[(i + li) % len(pics)], r.uniform(-.9, .9), lerp((cx, cy, cz), mid, .35), (lit * .68, min(1, lit * 1.12)), tint("leaf", r.uniform(*tone) * (.90 + .14 * hh)), (wind * .3, wind * (.5 + .5 * hh)), r.uniform(.70, 1.0) if out else r.uniform(.15, .6))
def flaked(k, x, y, w, h, seed=0, surf="brick"):
    """A place where the plaster has come off in an uneven patch and shows the bricks (k.bare makes a rounder one)."""
    if not k.near: return
    n = 26; S = LAYERS[surf]["size"]; r = random.Random(seed * 31 + 7); f = [.66 + .50 * noise3(math.cos(6.2832 * i / n) * 1.7, math.sin(6.2832 * i / n) * 1.7, seed * 3.1, seed) + r.uniform(-.07, .07) for i in range(n)]; o = [(x + math.cos(6.2832 * i / n) * w / 2 * f[i], y + math.sin(6.2832 * i / n) * h / 2 * f[i]) for i in range(n)]; j_ = [(x + (a - x) * .945, y + (b - y) * .925) for a, b in o]
    for i in range(n):
        j = (i + 1) % n; N = (math.cos(6.2832 * i / n), math.sin(6.2832 * i / n)); t = [(x, y), j_[i], j_[j]]; k.poly([(*p, .0025) for p in t], [(a / S, b / S) for a, b in t], "#F2DCCB", surf, (0, 0, 1), ao=[.95, .55, .55]); k.poly([(*o[i], .0010), (*o[j], .0010), (*j_[j], .0060), (*j_[i], .0060)], [o[i], o[j], j_[j], j_[i]], "#D9CDB4", "plaster", (N[0] * .55, N[1] * .55, .8), wear=.6)
def bush(k, x, z, s=1, pics=("beech1", "shrub", "beech0"), seed=5, tone=(.80, 1.14), count=17):
    """A round, loose bush of several cushions, taller on one side."""
    q = random.Random(seed); L = [(x + dx * s, y * s, z + dz * s, r * s * q.uniform(.9, 1.1)) for dx, y, dz, r in ((.02, .20, .0, .17), (-.12, .14, .05, .13), (.13, .13, .06, .13), (.05, .33, -.03, .12), (-.06, .28, -.05, .11), (.03, .11, .15, .11), (-.03, .11, -.14, .11))]; k.block(x - .10 * s, x + .10 * s, z - .10 * s, z + .10 * s); cushions(k, L, pics, .19 * s, (x, .10 * s, z), tone, count, seed, loose=.38, keep=(1, .38, .14))
def oldtree(k, x, z, seed, H, r0, first, R, lobes, pics, size, tone=(.84, 1.18), count=30, bark="#FFFFFF", lean=.3, inc=(1.25, .5), lime=0, keep=(1, .36, .10), wood=1.0):
    """An old garden tree: a crooked trunk that forks low, limbs that carry cushions of leaves. lime: how high the trunk is whitewashed.
    Gives back the cushions (x, y, z, r), so that fruit can hang in them."""
    with k.at(x, 0, z):
        r = random.Random(seed); T_ = pathway(r, (0, -.03, 0), (r.uniform(-1, 1) * lean, 1, r.uniform(-1, 1) * lean), H * .78, 9, .25, .55); k.block(-r0 * 1.2, r0 * 1.2, -r0 * 1.2, r0 * 1.2); ph = r.uniform(0, 6); fl = lambda a, i: 1 + .55 * (.55 + .45 * math.cos(4 * a + ph)) * math.exp(-i * 1.3) + .07 * math.cos(3 * a + ph + i); rad = lambda i: r0 * (1 - .78 * (i / 9) ** .8)
        with k.having(moss=1.2, dirt=.5): k.tube(T_ if not k.far else T_[::4] + [T_[9]], [rad(i) for i in (range(10) if not k.far else (0, 4, 8, 9))], bark, 9, "bark", flare=fl if k.lod < 2 else None, keep=True, wind=[.1 * (i / 9) ** 2 for i in (range(10) if not k.far else (0, 4, 8, 9))])
        if lime and not k.far:      # old whitewash: thin, dirty, with a ragged edge where the rain has washed it off
            m = lime / H / .78 * 9; at = lambda t: lerp(T_[min(8, int(t))], T_[min(8, int(t)) + 1], t - min(8, int(t))); ts = [.12, m * .4, m * .78, m, m * 1.12]
            with k.having(moss=.9, dirt=1.1): k.tube([at(t) for t in ts], [rad(t) * f for t, f in zip(ts, (1.10, 1.07, 1.05, 1.03, .97))], "#BFB7A6", 9, "plaster", flare=lambda a, i: fl(a, ts[min(4, i)]) * (1 + (0, 0, .02, .05, .09)[min(4, i)] * math.sin(3 * a + ph) + (0, 0, .015, .05, .08)[min(4, i)] * math.sin(7 * a + 2 * ph)), keep=True)
        L = []; a0 = r.uniform(0, 6)
        for i in range(lobes):
            f = i / max(1, lobes - 1); y0 = first + (H * .76 - first) * f ** 1.15; t = min(.98, max(0, y0 / (H * .78))); q = int(t * 9); p = lerp(T_[min(8, q)], T_[min(9, q + 1)], t * 9 - q); a = a0 + i * 2.39996 + r.uniform(-.2, .2); e = inc[0] + (inc[1] - inc[0]) * f; d = (math.sin(a) * math.sin(e), math.cos(e), math.cos(a) * math.sin(e)); ln = R * (1 - .34 * f) * r.uniform(.80, 1.12); P = pathway(r, p, d, ln * .82, 5, .35, .8); br = r0 * (.52 - .26 * f) * wood
            if not k.far:
                with k.having(moss=1.0): k.tube(P, [br, br * .74, br * .54, br * .38, br * .22, br * .10], bark, 6, "bark", wind=[.1, .2, .3, .35, .4, .5])
            L.append((P[5][0], P[5][1] + .02, P[5][2], R * (.42 - .08 * f) * r.uniform(.72, 1.20)))
            if f < .85: m = lerp(P[1], P[3], r.uniform(.2, .8)); L.append((m[0] + r.uniform(-.05, .05), m[1] + R * (.14 + .10 * f), m[2] + r.uniform(-.05, .05), R * .40 * r.uniform(.80, 1.15)))
        top = T_[9]; L.append((top[0], top[1] + .02, top[2], R * .36)); F_ = sorted(L, key=lambda l: -l[3])[:8] if k.far else L; mid = (T_[5][0], first + (H - first) * .42, T_[5][2]); cushions(k, F_, pics, size, mid, tone, count=count, seed=seed, low=-.75, loose=.42, wind=.7, keep=keep, grow=(1, 1.5, 3.1))
    return [(a + x, b, c + z, d) for a, b, c, d in L]
def hang(k, L, fruit, n, seed=1, low=-.80, high=.45):
    """Fruit in a crown from oldtree: all round, half hidden in the leaves. fruit(k, x, y, z, i, r)."""
    if k.far: return
    r = random.Random(seed); m = i = 0; want = n if k.near else n // 4
    while m < want and i < 400:
        i += 1; l = L[i % len(L)]; a = i * 2.39996 + seed; t = r.uniform(low, high); e = math.sqrt(1 - t * t); o = l[3] * r.uniform(.84, .98); c = (l[0] + math.sin(a) * e * o, l[1] + t * o, l[2] + math.cos(a) * e * o)
        if min(math.dist(c, q[:3]) / q[3] for q in L if q is not l) < .95: continue
        fruit(k, *c, m, r); m += 1
def apple(k, x, y, z, i, r, tones=("#8E2620", "#9A3524", "#7E2222", "#A9622E"), s=1):
    with k.glazed("satin"): k.ball(.0245 * s * r.uniform(.86, 1.08) * (1 if k.near else 1.4), tones[i % len(tones)], x, y, z, sy=.90, seg=7 if k.near else 5, surf="painted", keep=True)
def pollard(k, x, z, H=.60, r0=.082, R=.66, rods=34, seed=5, to=(.4, .4)):
    """A pollard willow (Kopfweide), as they stand at every village pond: a short thick trunk, a gnarled head that has been cut back again
    and again, and a fan of long rods with narrow leaves that bend over at their ends."""
    r = random.Random(seed)
    with k.at(x, 0, z):
        k.block(-r0 * 1.3, r0 * 1.3, -r0 * 1.3, r0 * 1.3); lean = norm((to[0], 0, to[1])); T_ = [(lean[0] * .10 * t * t + .012 * math.sin(t * 7), -.03 + (H + .03) * t, lean[2] * .10 * t * t + .012 * math.cos(t * 5)) for t in (0, .12, .3, .5, .7, .86, 1)]; fl = lambda a, i: 1 + .42 * (.5 + .5 * math.cos(5 * a + 1)) * math.exp(-i * 1.1) + .10 * math.cos(3 * a + i * .7) + .06 * math.cos(7 * a - i * .9)
        with k.having(moss=1.5, dirt=.8): k.tube(T_, [r0 * f for f in (1.35, 1.08, .94, .90, .96, 1.16, 1.02)], "#FFFFFF", 12, "bark", flare=fl if not k.far else None, keep=True)
        c = T_[-1]
        with k.having(moss=1.6, dirt=.9): k.ball(r0 * 1.42, "#E8DCCB", c[0], c[1], c[2], sy=.80, seg=12, surf="bark", rough=.34, seed=seed, keep=True); [k.ball(r0 * r.uniform(.42, .66), "#E8DCCB", c[0] + math.sin(a) * r0 * 1.25, c[1] + r.uniform(-.05, .05), c[2] + math.cos(a) * r0 * 1.25, seg=8, surf="bark", rough=.4, seed=i) for i, a in enumerate((.5, 1.7, 2.9, 4.1, 5.2))]
        n = (rods, round(rods * .5), 11)[k.lod]; m = 4 if k.near else 2; mid = add(c, (0, R * .45, 0))
        for i in range(n):
            f = (i + .5) / n; a = i * 2.39996 + r.uniform(-.25, .25); e = .06 + 1.24 * f ** .60; L = R * (1.10 - .20 * f) * r.uniform(.78, 1.12); d = norm((math.sin(a) * math.sin(e), math.cos(e) + .16, math.cos(a) * math.sin(e))); dr = .06 + .50 * f * f * r.uniform(.4, 1.5); at = lambda t: add(add(c, mul(d, r0 * .8)), add(mul(d, L * t), (0, -dr * L * .62 * t ** 2.4, 0))); P = [at(j / m) for j in range(m + 1)]
            if not k.far: k.tube(P, [.0095, .0075, .0055, .0034, .0012] if k.near else [.010, .006, .002], "#B7A35E", 4 if k.near else 3, "bark", keep=k.near, wind=[.1 + .6 * j / m for j in range(m + 1)])
            tw = (7, 3, 2)[k.lod]; ln = R * (.40, .60, 1.05)[k.lod]; wd = (.50, .62, .95)[k.lod]      # narrow twigs: the leaves of a willow are long and slim
            for j in range(tw):
                t = .16 + .84 * (j + r.uniform(.1, .7)) / tw; p = at(t); u = norm(sub(at(min(1.08, t + .1)), at(t - .1))); sd = norm((math.cos(a), r.uniform(-.4, .4), -math.sin(a))); sg = 1 if j % 2 else -1; dd = norm(add(u, add(mul(sd, sg * r.uniform(.15, .70) * (j < tw - 1)), (0, r.uniform(-.45, .10) * f, 0)))); q = math.dist(p, mid) / R; ao = min(1, .34 + .62 * q) * (.72 + .28 * (1 - f) + .10 * t)
                k.spray(add(p, mul(dd, -ln * .12)), dd, ln * r.uniform(.80, 1.18), "shrub", r.uniform(-1.2, 1.2), r.uniform(.05, .30), wd, mid, (ao * .72, min(1, ao * 1.12)), tint("leaf", r.uniform(1.12, 1.52)), (.15 + .5 * t, .45 + .55 * t), segs=1, soft=.5)
def pickets(k, a, b, h=.33, color="#A2978A", gap=.084, posts=(1, 1), w=.047, seed=1):
    """A garden fence of split pales between two points (about 220 triangles per unit)."""
    r = random.Random(seed); L = math.dist(a, b); ry = -math.atan2(b[1] - a[1], b[0] - a[0]); n = max(2, round(L / (gap * (1, 1, 1.9)[k.lod]))); w = w * (1, 1.06, 1.7)[k.lod]; S = .7
    with k.at(a[0], 0, a[1], ry=ry):
        k.block(0, L, -.03, .03)
        if k.far: k.poly([(0, h * .66, -.014), (L, h * .66, -.014), (L, h * .74, -.014), (0, h * .74, -.014)], [(0, 0), (L, 0), (L, .03), (0, .03)], color, "timber", (0, 0, 1), two=True)
        for y in (.085, h * .70) if not k.far else (): lite(k, (0, y, -.014), (L, y, -.014), .016, .028, color + "*.86" if color[0] != "#" else color, "timber", (0, 1, 0), keep=True)
        for i in range(n):
            x = L * (i + .5) / n; hh = h * r.uniform(.94, 1.05); ww = w * r.uniform(.86, 1.12); t = .012; o = r.random() * 9; F = [(-ww / 2, .02), (ww / 2, .02), (ww / 2, hh - ww * .5), (0, hh), (-ww / 2, hh - ww * .5)]; tn = f"{color}*{round(r.uniform(.82, 1.12), 2)}"
            with k.at(x, 0, 0, rz=r.uniform(-.03, .03)):
                U = [(p[1] / S + o, p[0] / S + o) for p in F]
                if not k.near: k.poly([(*p, 0) for p in F] if k.lod == 1 else [(*F[0], 0), (*F[1], 0), (ww / 2, hh, 0), (-ww / 2, hh, 0)], U if k.lod == 1 else U[:4], tn, "timber", (0, 0, 1), two=True); continue
                k.poly([(*p, t / 2) for p in F], U, tn, "timber", (0, 0, 1), wear=.2); k.poly([(*p, -t / 2) for p in F[::-1]], U[::-1], tn, "timber", (0, 0, -1), wear=.2)
                for p, q in zip(F[1:], F[2:] + F[:1]): k.poly([(*p, t / 2), (*p, -t / 2), (*q, -t / 2), (*q, t / 2)], [(p[1] / S + o, 0), (p[1] / S + o, .02), (q[1] / S + o, .02), (q[1] / S + o, 0)], tn, "timber", norm((q[1] - p[1], p[0] - q[0], 0)), wear=.8)
        for i, x in enumerate((0, L)):
            if posts[i]: k.box(.050, h * 1.12, .050, color, x, 0, -.02, surf="timber", vert=True, b=.007, wob=0, keep=not k.far, seg=9)
def woodpile(k, x0, x1, y0, h, z=0, seed=1):
    """Stacked firewood: cut ends with a rim of bark, round, halved and quartered logs (in the frame of a wall)."""
    r = random.Random(seed); s = (.064, .11, .15)[k.lod]; dy = s * .86; rows = max(1, int(h / dy)); w = x1 - x0; cols = max(1, round(w / s)); k.poly([(x0, y0, z - .03), (x1, y0, z - .03), (x1, y0 + rows * dy, z - .03), (x0, y0 + rows * dy, z - .03)], [(0, 0), (.5, 0), (.5, .5), (0, .5)], *(("#B79C82", "bark") if k.near else ("#6E5643", "timber")), (0, 0, 1), ao=.55 if k.near else .8)
    for j in range(rows):
        odd = j % 2; c = cols - odd * 1
        for i in range(c):
            x = x0 + s * .5 + (w - s) * (i + (.5 if odd else 0)) / max(1, cols - 1) + r.uniform(-.003, .003); y = y0 + dy * j + s * .5; zz = z + r.uniform(-.012, .014); q = r.random(); ra = s * r.uniform(.49, .56); kind = 0 if q < .5 else 1 if q < .78 else 2; a0 = r.choice((0, 2.1, 4.2)) + r.uniform(-.25, .25) if kind else r.random() * 6; N = (7, 6, 5)[k.lod]
            # outline: a round log, half a log, or a wedge
            O = [(math.cos(a0 + 6.2832 * t / N), math.sin(a0 + 6.2832 * t / N)) for t in range(N)] if kind == 0 else [(math.cos(a0 + math.pi * t / (N - 2)) * 1.12, math.sin(a0 + math.pi * t / (N - 2)) * 1.12) for t in range(N - 1)] if kind == 1 else [(-.85 * math.cos(a0 + .8), -.85 * math.sin(a0 + .8))] + [(math.cos(a0 + 1.6 * t / (N - 3)) * 1.12, math.sin(a0 + 1.6 * t / (N - 3)) * 1.12) for t in range(N - 2)]
            if kind == 1: O = [(p[0] - .45 * math.cos(a0 + math.pi / 2), p[1] - .45 * math.sin(a0 + math.pi / 2)) for p in O]
            P = [(x + p[0] * ra * r.uniform(.95, 1.03), y + p[1] * ra * r.uniform(.95, 1.03)) for p in O]; xm, ym = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P); o = r.random() * 3; I = [(xm + (p[0] - xm) * .84, ym + (p[1] - ym) * .84) for p in P]; tone = ("#C9A67A", "#BC9468", "#AB855E", "#D2B793")[int(r.random() * 4)]
            if not k.far: k.poly([(*p, zz - .0015) for p in P], [(p[0] * 2 + o, p[1] * 2 + o) for p in P], "#C9AE92", "bark", (0, 0, 1), ao=.95)
            k.poly([(*p, zz) for p in (I if not k.far else P)], [(p[0] * 1.4 + o, p[1] * .25 + o) for p in (I if not k.far else P)], tone, "timber", (0, 0, 1), wear=.35, ao=.95)
            if k.near:
                for p, q_ in zip(P, P[1:] + P[:1]): n_ = norm((q_[1] - p[1], p[0] - q_[0], 0)); (k.poly([(*p, zz - .0015), (*p, zz - .035), (*q_, zz - .035), (*q_, zz - .0015)], [(0, 0), (.06, 0), (.06, .05), (0, .05)], "#C9AE92", "bark", n_, ao=[.8, .4, .4, .8]) if n_[1] > -.2 else None)
def holzseiten(k, x0, x1, y0, h, z1):
    """The two sides and the top of a pile of firewood: the logs lie across, from the wall (z = 0) to z1."""
    n = (6, 3, 1)[k.lod]; d = h / n
    for x, s in ((x0, -1), (x1, 1)):
        k.poly([(x, y0, 0), (x, y0, z1), (x, y0 + h, z1), (x, y0 + h, 0)], [(0, 0), (.5, 0), (.5, 1), (0, 1)], *(("#D8C0A6*1.3", "bark") if k.near else ("#8F7258", "timber")), (s, 0, 0), ao=.6 if k.near else .9)
        for i in range(n if k.near else 0): k.tube([(x - s * .010, y0 + d * (i + .5), .004), (x - s * .012, y0 + d * (i + .5), z1 - .004)], d * .50, ("#E6CDB2*1.4", "#EFD8BE*1.4", "#D6BB9F*1.4")[i % 3], 6, "bark")
    k.poly([(x0, y0 + h, z1), (x1, y0 + h, z1), (x1, y0 + h, 0), (x0, y0 + h, 0)], [(0, 0), (0, 1), (.5, 1), (.5, 0)], *(("#E6CDB2*1.3", "bark") if k.near else ("#9A7D62", "timber")), (0, 1, 0), ao=.85 if k.near else .95)
def tuer(k, x, y, w, h, color="door", trim=None, frame=OAK, step=True, arch=0, tw=.036, straps=True):
    """A plain door of upright boards for a back or side entrance (about 120 triangles; the front door comes from the kit and opens)."""
    H = dict(x=x, y=y, w=w, h=h, depth=.055, arch=arch, open_bottom=True)
    def make(k):
        X, Y1 = w / 2, y + h - arch; S = LAYERS["timber"]["size"]; z = -.055 if not k.far else .024; N = 6; top = lambda q: Y1 + (arch * math.sqrt(max(0, 1 - ((q - x) / X) ** 2)) if arch else 0)
        pts = [(x - X, y), (x + X, y), (x + X, Y1)] + [(x + X * math.cos(math.pi * i / N), Y1 + arch * math.sin(math.pi * i / N)) for i in range(1, N)] * (arch > 0) + [(x - X, Y1)]
        k.poly([(*p, z - .004 if not k.far else z) for p in pts], [(p[1] / S, -p[0] / S) for p in pts], color + "*.40" if not k.far else color, "timber", (0, 0, 1)); nb = (max(3, round(w / .062)), 3, 0)[k.lod]
        for i in range(nb):
            a, b = x - X + w * i / nb + .0022, x - X + w * (i + 1) / nb - .0022; o = k.R.random() * 9; q = [(a, y), (b, y), (b, top(b))] + ([((a + b) / 2, top((a + b) / 2))] if arch else []) + [(a, top(a))]; k.poly([(*p, z + .0015 * (i % 2)) for p in q], [(p[1] / S + o, p[0] / S + o) for p in q], f"{color}*{round(k.R.uniform(.86, 1.10), 2)}", "timber", (0, 0, 1), wear=[.5, .5] + [0] * (len(q) - 2))
        if not k.far:
            for s in (-1, 1): k.bar((x + s * (X - .010), y, z + .012), (x + s * (X - .010), Y1, z + .012), .020, .024, frame, "timber", (0, 0, 1), 0, 0, 9, "-z", False, True)
            if straps:
                for q in (.16, .80): k.bar((x - X * .85, y + (h - arch) * q, z + .004), (x + X * .5, y + (h - arch) * q, z + .004), .016, .008, IRON, "metal", (0, 0, 1), 0, 0, 9, "-z", True)
            if k.near: k.box(.016, .060, .006, IRON, x + X * .74, y + (h - arch) * .46, z + .003, b=0, surf="metal"); k.tube([(x + X * .74, y + (h - arch) * .53, z + .004), (x + X * .74, y + (h - arch) * .53, z + .024), (x + X * .46, y + (h - arch) * .53, z + .026)], .0045, IRON, 5)
            if trim:
                ts = "timber" if lum(trim) < .30 else "ashlar"
                for s in (-1, 1): k.bar((x + s * (X + tw / 2), y, .009), (x + s * (X + tw / 2), Y1, .009), tw, .018, trim, ts, (0, 0, 1), .005, 0, 9, "-z", False, True)
                if arch and k.lod == 1: bogen(k, x, Y1, X + tw / 2, arch + tw / 2, tw, .018, trim, ts)
                elif arch: k.arc(x, Y1, X + tw / 2, arch + tw / 2, tw, .018, trim, surf=ts, n=7)
                else: k.bar((x - X - tw - .01, y + h + tw * .6, .011), (x + X + tw + .01, y + h + tw * .6, .011), tw * 1.25, .024, trim, ts, (0, 0, 1), .006, 0, 9, "-z", "flat", True)
        if step: slab(k, w + .12, .040, .15, "#FFFFFF", x, y - .042, .055, hide="-y", b=.010, keep=not k.far)
    H["make"] = make; return H
def wand(k, *a, detail=None, **o):
    """k.wall with a wider net in the middle distance, laid storey by storey (a line of the net through every window of a tall front costs too much)."""
    if k.near: k.wall(*a, detail=detail or .24, **o); return
    if k.far: k.wall(*a, **o); return
    x0, x1, y0, y1, *r = a; holes = r.pop(1) if len(r) > 1 else o.pop("holes", ()); g = o.pop("gable", None); H = sorted((h for h in holes if h), key=lambda h: h["y"]); rows = []
    for h in H:
        h["joint"] = False
        if rows and (h["y"] < rows[-1][1] + .02 or g and rows[-1][0][0]["y"] > y1 - .02): rows[-1][0].append(h); rows[-1][1] = max(rows[-1][1], h["y"] + h["h"])
        else: rows.append([[h], h["y"] + h["h"]])
    lo = y0
    for i, (hs, up) in enumerate(rows):
        nxt = min(h["y"] for h in rows[i + 1][0]) if i + 1 < len(rows) else None; hi = y1 if nxt is None or (nxt > y1 and up < y1) else min(y1, (up + nxt) / 2); last = nxt is None
        if last and g and lo >= y1 - 1e-6: k.wall(x0, x1, y1, y1, *r, holes=hs, gable=g, detail=1.6, **o); g = None
        elif last and up > y1 and g: k.wall(x0, x1, lo, y1, *r, holes=hs, gable=g, detail=1.6, **o); g = None
        else: k.wall(x0, x1, lo - (.012 if i else 0), hi + (.012 if not last else 0), *r, holes=hs, detail=1.6, **o); lo = hi
    if not rows: k.wall(x0, x1, y0, y1, *r, gable=g, detail=1.6, **o); g = None
    if g: k.wall(x0, x1, y1, y1, *r, gable=g, detail=1.6, **o)
def fen(k, x, y, w, h, look=0, arch=0, frame="#E9E3D4", trim=None, sill=SAND, shutters=None, box=None, bars=(2, 1), depth=.060, tw=.032, t=.019, trimsurf=None, leaf="louvre", hood=False, finish="glass"):
    """A window for k.wall() at a third of the cost of k.win(): the same look from two steps away."""
    look = f"win:{look}" if isinstance(look, int) else look; H = dict(x=x, y=y, w=w, h=h, depth=depth, arch=arch); ts = trimsurf or ("timber" if trim and lum(trim) < .30 else "ashlar")
    def make(k):
        X, Y1, d = w / 2, y + h - arch, -depth
        if k.far:
            k.pane(H, look, .016); k._flat(x, y - .014, w + .08, .034, .022, sill, "ashlar", 0, 0, False) if sill and w > .2 else None
            if shutters: [k._flat(x + s * w * .77, y + h / 2, w * .48, h, .014, shutters, "planks", 0, 0, True) for s in (-1, 1)]
            if box: k.pic(x, y - .05, w + .06, .13, "row:" + box, .05, surf="leaf", n=(0, .5, .8))
            return
        k.pane(H, look, d + .003, finish=finish, color="#857F74" if look == "dark" else "#FFFFFF"); fl = lambda xm, ym, ww, hh, z, c, sf="painted", v=None: k._flat(xm, ym, ww, hh, z, c, sf, d, 0, hh > ww if v is None else v)
        if k.near:   # frame: a face and the side towards the glass
            z = .024
            for s in (-1, 1): k.bar((x + s * (X - t / 2), y, d + z / 2), (x + s * (X - t / 2), Y1, d + z / 2), t, z, frame, "painted", (0, 0, 1), 0, 0, 9, "-z" + ("+y" if s > 0 else "-y"), False, True)
            k.bar((x - X, y + t * .6, d + z / 2), (x + X, y + t * .6, d + z / 2), t * 1.2, z + .004, frame, "painted", (0, 0, 1), 0, 0, 9, "-z", False, True)
            if arch: k.arc(x, Y1, X - t / 2, arch - t / 2, t, z, frame, z=d, n=6)
            else: k.bar((x - X, y + h - t / 2, d + z / 2), (x + X, y + h - t / 2, d + z / 2), t, z, frame, "painted", (0, 0, 1), 0, 0, 9, "-z", False, True)
        else:
            for s in (-1, 1): fl(x + s * (X - t * .6), (y + Y1) / 2, t * 1.2, Y1 - y, .024, frame)
            fl(x, y + t * .7, w, t * 1.4, .025, frame); fl(x, y + h - t * .6 - arch * .2, w * (1 if not arch else .7), t * 1.2, .025, frame)
        for q in range(1, bars[0]):
            bx = x - X + w * q / bars[0]; tp = Y1 + (arch * math.sqrt(max(0, 1 - ((bx - x) / X) ** 2)) if arch else 0); main = bars[0] == 2 or (bars[0] == 4 and q == 2); ww = t * (1.25 if main else .60)
            if k.near: k.bar((bx, y + t, d + .011), (bx, tp - t * .5, d + .011), ww, .022 if main else .014, frame, "painted", (0, 0, 1), 0, 0, 9, "-z", False, True)
            elif main or k.lod == 1 and bars[0] < 4: fl(bx, (y + tp) / 2, ww * 1.15, tp - y - t, .020, frame)
        for q in range(1, bars[1]):
            yy = y + (Y1 - y) * (q / bars[1] if bars[1] > 2 else .66)
            if k.near: k.bar((x - X + t, yy, d + .008), (x + X - t, yy, d + .008), t * .60, .016, frame, "painted", (0, 0, 1), 0, 0, 9, "-z", False, True)
            else: fl(x, yy, w - t, t * .75, .016, frame)
        if trim:
            for s in (-1, 1): k.bar((x + s * (X + tw / 2), y, .008), (x + s * (X + tw / 2), Y1, .008), tw, .016, trim, ts, (0, 0, 1), .005, 0, 9, "-z" + ("" if k.near else ("-y" if s > 0 else "+y")), False, True) if k.near else k._flat(x + s * (X + tw / 2), (y + Y1) / 2, tw, Y1 - y, .014, trim, ts, 0, 0, True)
            if arch and k.lod == 1: bogen(k, x, Y1, X + tw / 2, arch + tw / 2, tw, .014, trim, ts)
            elif arch: k.arc(x, Y1, X + tw / 2, arch + tw / 2, tw, .016, trim, surf=ts, n=7); k.plaque(x, y + h + tw * .5, tw * 1.2, tw * 1.7, .026, trim, surf=ts, b=0, slim=True) if k.near else None
            elif k.near: k.bar((x - X - tw - .012, y + h + tw * .6, .011), (x + X + tw + .012, y + h + tw * .6, .011), tw * 1.25, .022, trim, ts, (0, 0, 1), .006, 0, 9, "-z", "flat", True)
            else: k._flat(x, y + h + tw * .6, w + tw * 2 + .024, tw * 1.25, .020, trim, ts, 0, 0, False)
        if hood: slab(k, w + .13, .026, .055, trim or sill, x, y + h + tw * 1.15, .024, ts, hide="-z") if k.near else k._flat(x, y + h + tw * 1.6, w + .13, .03, .05, trim or sill, ts, 0, 0, False)
        if box: k.flowerbox(x, y - .012, w + .05, box)
        if sill and k.lod == 1: k._flat(x, y - .012, w + .07 + (tw * 2 if trim else 0), .036, .030, sill, "timber" if sill[0] == "#" and lum(sill) < .30 else "ashlar", 0, 0, False)
        elif sill: e = .035 + (tw if trim else 0); k.bar((x - X - e, y - .012, .014), (x + X + e, y - .012, .014), .075, .028, sill, "timber" if sill[0] == "#" and lum(sill) < .30 else "ashlar", norm((0, 1, .10)), .006 if k.near else 0, 0, 9, "", "flat" if k.near else True, True)
        if shutters:
            for s in (-1, 1): k.shutter(x + s * (X + (tw if trim else .006)), y - .004, s * w * .5, Y1 - y + .008 + arch * .5, shutters, leaf)
    H["make"] = make; return H
def dach(k, L, W, y, rise, color, z=0, x=0, ry=0, over=.12, ends=.11, cut=0, run=.9, gaps=(), barge="#E9E0CC", rafters=OAK2, gap=.24, sag=.022, gutter=True, pipes=(), thick=.026, surf="rooftile", backlow=True):
    """A gable roof (ridge along x) that can do more than k.gable: cut: the part of each gable that a small hip cuts off at the top
    (0: none); gaps: (x0, x1) places at the front eave where a gable house stands in the roof."""
    with k.at(x, y, z, ry=ry):
        hw = W / 2; s = rise / hw; ez, ey, lx = hw + over, -over * s, L / 2 + ends; yc, zc = (rise * (1 - cut), hw * cut) if cut else (rise, 0); r = zc * run; rx = lx - r; n = norm((0, hw, rise)); k.sags.append((k.m, lx, rise, sag, ey)); bs = "painted" if barge and lum(barge) > .3 else "timber"
        for f in (1, -1):
            with k.at(ry=0 if f > 0 else math.pi), (low(k) if f < 0 and backlow else nullcontext()):
                G = sorted(gaps) if f > 0 else []; e = [-lx] + [q for g in G for q in g] + [lx]
                for i in range(0, len(e), 2):
                    a, b = e[i], e[i + 1]; k.slope((a, ey, ez), (b, ey, ez), (b, yc, zc), (a, yc, zc), color, thick, surf)
                    if gutter and not k.far: k.gutter(a + .01, b - .01, ey - .004 + thick, ez + .020)
                for a, b in G: k.slope((a, .035 * s, hw - .035), (b, .035 * s, hw - .035), (b, yc, zc), (a, yc, zc), color, thick, surf, edge=False); lite(k, (a, .026, hw - .006), (b, .026, hw - .006), .030, .090, barge, bs, up=(0, 1, 0), keep=True)
                if cut: k.slope((-lx, yc, zc), (lx, yc, zc), (rx, rise, 0), (-rx, rise, 0), color, thick, surf)
                for sx in (-1, 1):
                    if barge and not k.far: k.bar(add((sx * (lx - .010), ey + .004, ez - .004), mul(n, -.016)), add((sx * (lx - .010), yc + .004, zc), mul(n, -.016)), .064, .022, barge, bs, (sx, 0, 0), .005, .0015, .2, keep=True)
                    elif barge: p, q = (sx * lx, ey, ez), (sx * lx, yc, zc); u, t = mul(n, -.045), mul(n, thick); g = [add(p, u), add(p, t), add(q, t), add(q, u)]; k.poly(g if sx < 0 else g[::-1], [(0, 0), (0, .1), (1, .1), (1, 0)] if sx < 0 else [(1, 0), (1, .1), (0, .1), (0, 0)], barge, bs)
                if rafters and k.near:
                    m = max(3, round(L / gap))
                    for i in range(m + 1):
                        xx = -L / 2 + L * i / m
                        if any(a - .02 < xx < b + .02 for a, b in G): continue
                        k.bar(add((xx, ey + .012, ez - .016), mul(n, -.024)), add((xx, .008 + .02 * s, hw - .02), mul(n, -.024)), .034, .040, rafters, "timber", n, .0045, 0, 9, "+z", "flat", keep=True)
                for px, top in (pipes if f > 0 else ()): k.pipe(px, ey + thick - .02, ez + .020, hw + .022, top)
        if cut:
            s2 = (rise - yc) / r; o = .05; u = thick * .8
            for q in (1, -1):
                with k.at(ry=0 if q > 0 else math.pi):
                    A_, B_, Q = (lx + o, yc - o * s2, zc + o * s2 / s), (lx + o, yc - o * s2, -zc - o * s2 / s), (rx, rise, 0); k.slope(A_, B_, Q, Q, color, thick, surf, edge=False)
                    for a in (A_, B_):
                        k.ridgetiles(add(a, (0, u, 0)), add(Q, (0, u, 0)), color, .032)
                        if k.near: k.ball(.030, color, a[0] + .002, a[1] + u, a[2], seg=7, surf="plaster")
                    if barge: lite(k, (lx + .012, yc - o * s2 - .030, -zc - .02), (lx + .012, yc - o * s2 - .030, zc + .02), .022, .060, barge, bs, up=(0, 1, 0), keep=True)
        if surf == "shingle":   # two boards nailed over the ridge
            for f in (-1, 1): k.bar((-rx - .004, rise + thick * .95 - .034 * rise / math.hypot(hw, rise), f * .034 * hw / math.hypot(hw, rise)), (rx + .004, rise + thick * .95 - .034 * rise / math.hypot(hw, rise), f * .034 * hw / math.hypot(hw, rise)), .078, .014, color + "*.82", "timber", norm((0, hw, f * rise)), 0, .001 if k.near else 0, .2, "", "flat", True)
            return
        k.ridgetiles((-rx - .004, rise + thick * .8, 0), (rx + .004, rise + thick * .8, 0), color)
        if k.near and not cut: [k.ball(.038, color, q * (rx + .004), rise + thick * .8 - .002, 0, sx=.6, seg=8, surf="plaster") for q in (-1, 1)]
def gaube(k, x, y, z, w, h, d, wall, roof, look=0, face=0, rise=None, trim=None, frame="#E9E3D4", surf="plaster", **o):
    """A dormer with a cheap window."""
    with k.at(x, y, z, ry=face):
        r = rise or w * .48; wand(k, -w / 2, w / 2, 0, h, wall, [fen(k, 0, h * .18, w * .58, h * .66, look, frame=frame, depth=.03, trim=trim, **o)], gable=(0, h + r, w / 2), ground=False, detail=.6, surf=surf, corners=0); S = LAYERS[surf]["size"]
        for s in (-1, 1): p = [(s * w / 2, 0, 0), (s * w / 2, 0, -d), (s * w / 2, h, -d), (s * w / 2, h, 0)]; p = p if s > 0 else p[::-1]; k.poly(p, [(-q[2] * s / S, q[1] / S) for q in p], wall, surf)
        k.gable(d, w, h, r, roof, over=.035, ends=.045, ridge="z", z=-d / 2, thick=.02, rafters=None, sag=0, gutter=False, barge=None); k.ball(.036, roof, 0, h + r + .012, .046, sz=.45, seg=6, surf="plaster") if k.near else None
        if not k.far:
            for s in (-1, 1): n = norm((r, w / 2, 0)); k.bar((s * (w / 2 + .032), h - .032 * r * 2 / w - .010, .040), (0, h + r - .010, .040), .034, .014, trim or "#E9E0CC", "timber" if trim and lum(trim) < .3 else "painted", (s * n[0], n[1], 0), 0, 0, 9, "", False, True)
def boarding(k, x0, x1, y0, top, color, wins=(), w=.088, breaks=(), dz=.011, seed=1, tone=(.84, 1.12)):
    """Upright boards on a wall, every second one on top of its neighbours. top: height at x (a function) or a number; breaks: the x where
    the top edge has a corner; wins: windows from fen(), left open in the boards."""
    r = random.Random(seed); tp = top if callable(top) else (lambda x: top); n = max(1, round((x1 - x0) / (w * (1, 2, 6)[k.lod]))); bw = (x1 - x0) / n; S = LAYERS["timber"]["size"]; T = [(round(r.uniform(*tone), 2), r.random() * 9) for _ in range(n)]; zb = lambda i: (.003 + dz * (i % 2)) if k.near and 0 <= i < n else .003
    X = sorted({x0 + bw * i for i in range(n + 1)} | {b for b in breaks if x0 < b < x1} | {q for H in wins for q in (H["x"] - H["w"] / 2, H["x"] + H["w"] / 2)})
    for a, b in zip(X, X[1:]):
        if b - a < 1e-4: continue
        m = (a + b) / 2; i = min(n - 1, int((m - x0) / bw)); z = zb(i); t, o = T[i]; sp = [(y0, None)]
        for H in wins:
            if abs(m - H["x"]) < H["w"] / 2: sp = [(y0, H["y"]), (H["y"] + H["h"], None)]
        for lo, hi in sp:
            ya, yb = (max(lo, tp(a)), max(lo, tp(b))) if hi is None else (hi, hi)
            if max(ya, yb) - lo < .004: continue
            k.poly([(a, lo, z), (b, lo, z), (b, yb, z), (a, ya, z)], [(lo / S + o, a / S + o), (lo / S + o, b / S + o), (yb / S + o, b / S + o), (ya / S + o, a / S + o)], f"{color}*{t}", "timber", (0, 0, 1), wear=[.5, .5, 0, 0])
            if k.near: k.poly([(a - .007, lo - .004, -.004), (b + .007, lo - .004, -.004), (b + .007, yb, -.004), (a - .007, ya, -.004)], [(0, 0), (.1, 0), (.1, .3), (0, .3)], "#3B2E24", "timber", (0, 0, 1), ao=.5)
            for e, ye, j, sg in ((a, ya, i - 1, -1), (b, yb, i + 1, 1)):
                if k.near and abs(e - (x0 + bw * (i + (sg > 0)))) < 1e-6 and zb(j) < z: f = [(e, lo, z - dz), (e, lo, z), (e, ye, z), (e, ye, z - dz)]; f = f if sg > 0 else f[::-1]; k.poly(f, [(p[1] / S + o, p[2] / S) for p in f], f"{color}*{t}", "timber", (sg, 0, 0), wear=.4)
    for H in wins:
        if not k.far:
            xa, xb, ya, yb, d = H["x"] - H["w"] / 2, H["x"] + H["w"] / 2, H["y"], H["y"] + H["h"], -H["depth"]
            for f, nn in (([(xa, ya, .01), (xa, ya, d), (xa, yb, d), (xa, yb, .01)], (1, 0, 0)), ([(xb, ya, d), (xb, ya, .01), (xb, yb, .01), (xb, yb, d)], (-1, 0, 0)), ([(xa, yb, d), (xb, yb, d), (xb, yb, .01), (xa, yb, .01)], (0, -1, 0)), ([(xa, ya, .01), (xb, ya, .01), (xb, ya, d), (xa, ya, d)], (0, 1, 0))): k.poly(f, [(0, 0), (.1, 0), (.1, .3), (0, .3)], color, "timber", nn, ao=.55)
        H["make"](k)
def tub(k, x, z, plant="daisy", s=1, y=0, color=CLAY):
    """A flower pot (about 110 triangles; the one of the kit has 250)."""
    if k.far: return
    k.lathe([(.044 * s, 0), (.060 * s, .074 * s), (.071 * s, .080 * s), (.070 * s, .100 * s), (.058 * s, .090 * s)], color, 11, x, y, z, cap=False, surf="plaster"); k.disc(.060 * s, "#FFFFFF", x, y + .090 * s, z, 8, surf="soil"); k.plant(plant, x, y + .085 * s, z, .20 * s, .20 * s, n=3)
def blend(a, b, t): return "#" + "".join("%02X" % round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t) for i in (1, 3, 5))
def smooth(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
def tint(c, f): return f"{c}*{round(f * 20) / 20:.2f}"
def stand(k, name, x, z, w, h, ry, lean=(0, 0), color="#FFFFFF", y=0, segs=None, ao=(.42, 1), crop=(0, 0, 1, 1), wind=(0, .6), up=1.1, spread=.55):
    """One standing picture of a plant, bent over towards lean (x, z in parts of its height); lit as part of a soft mass."""
    c = k.cell(name, *crop); n = segs or (2 if k.near else 1); X = (math.cos(ry), 0, -math.sin(ry)); F = (math.sin(ry), 0, math.cos(ry)); hw = w / 2
    for i in range(n):
        T_ = (i / n, i / n, (i + 1) / n, (i + 1) / n); S_ = (-1, 1, 1, -1); P = []; U = []; N = []
        for s, t in zip(S_, T_): P.append((x + X[0] * s * hw + lean[0] * h * t * t, y + h * t * (1 - .35 * (lean[0] ** 2 + lean[1] ** 2) * t), z + X[2] * s * hw + lean[1] * h * t * t)); U.append((c[0][0] + (c[1][0] - c[0][0]) * (s + 1) / 2, c[0][1] + (c[3][1] - c[0][1]) * t)); N.append((X[0] * s * spread + F[0] * .2 + lean[0] * .5, up, X[2] * s * spread + F[2] * .2 + lean[1] * .5))
        k.poly(P, U, color, "leaf", N, ao=[ao[0] + (ao[1] - ao[0]) * t ** .8 for t in T_], wind=[wind[0] + (wind[1] - wind[0]) * t for t in T_])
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
def fruitball(k, x, y, z, r, color, sy=.92, seg=6, stalk=None, **o):
    k.ball(r, color, x, y, z, sy=sy, seg=seg, surf="painted", keep=k.lod < 2, **o)

# ---------- farm helpers ----------
def calm(k):
    """Call first in every model. Farther away the nets are coarse: there the building bends less, and its ridge follows the sagging roof in
    several pieces. Polygons that have shrunk to a line or a point are left out."""
    real = k.poly
    def poly(pts, uv, color, surf="plaster", n=None, ao=None, two=False, wear=0, wind=None):
        q = [tuple(round(c * 2500) for c in p) for p in pts]; keep = [i for i in range(len(q)) if q[i] != q[i - 1]]
        if len(keep) < 3 or len({q[i] for i in keep}) < len(keep): return
        if len(keep) < len(q): f = lambda v: [v[i] for i in keep] if isinstance(v, (list, tuple)) and len(v) == len(q) and not isinstance(v, str) else v; pts, uv, ao, wear, wind = f(pts), f(uv), f(ao), f(wear), f(wind); n = f(n) if n is not None and not isinstance(n[0], (int, float)) else n
        real(pts, uv, color, surf, n, ao, two, wear, wind)
    k.poly = poly
    if k.near: return
    k.wob *= (1, .55, .22)[k.lod]; full = Kit.ridgetiles
    def tiles(p, q, color, r=.040, surf="plaster"):
        n = max(1, round(math.dist(p, q) / (.5 if k.lod == 1 else 1.2)))
        for i in range(n): full(k, lerp(p, q, i / n), lerp(p, q, (i + 1) / n), color, r, surf)
    k.ridgetiles = tiles
def tone(c, r, lo=.86, hi=1.12): return f"{c}*{round(r.uniform(lo, hi), 2)}" if "*" not in c else f"{c.split('*')[0]}*{round(float(c.split('*')[1]) * r.uniform(lo, hi), 2)}"
def ropeline(k, p, q, sag=.0, r=.0045, color="#A08B66", n=6):
    """A rope from p to q."""
    if k.far: return
    n = n if sag else 1; k.tube([add(lerp(p, q, i / n), (0, -sag * 4 * (i / n) * (1 - i / n), 0)) for i in range(n + 1)], r, color, 4, "straw", keep=k.near)
def pillow(k, x, y, z, w=.20, h=.075, d=.125, ry=0, rz=0, color=FLOUR, seed=1, tie=False):
    """A filled sack that lies on its side: fat in the middle, with a flat seam and ears at both ends."""
    if k.far: k.box(w * .9, h * .85, d * .9, color, x, y, z, ry=ry, b=0, surf="plaster", keep=True); return
    n, m = (9, 10) if k.near else (5, 6); V, F = [], []; r = random.Random(seed); a1, a2 = r.uniform(0, 6), r.uniform(0, 6)
    for i in range(n + 1):
        t = -1 + 2 * i / n; e = abs(t); hh = h / 2 * max(.10, (1 - e ** 3.2)) ** .62; dd = d / 2 * (1 - .16 * e ** 2 + (.05 if i in (0, n) else 0)); xx = w / 2 * t * (1 - .03 * math.sin(a1 + i))
        for j in range(m):
            a = 2 * PI * j / m; c, s = math.cos(a), math.sin(a); c = math.copysign(abs(c) ** .85, c); f = 1 + .05 * math.sin(3 * a + a1 + i * .8) + .04 * math.sin(5 * a + i * 1.9 + a2); yy = s * hh * f; V.append((xx, max(-h / 2 * .84, yy) + h / 2 * .84 + .010 * math.sin(i * 1.3 + a2) * (1 - e), c * dd * f))
    for i in range(n):
        for j in range(m): b = (j + 1) % m; F.append([i * m + j, (i + 1) * m + j, (i + 1) * m + b, i * m + b])
    F += [list(range(m)), [n * m + j for j in range(m)][::-1]]
    with k.at(x, y, z, ry=ry, rz=rz), k.having(dirt=.5, moss=0): k.mesh(V, F, color, "plaster", 80, 2.0)
def upright(k, x, z, h=.20, r=.062, ry=0, color=FLOUR, seed=1, y=0, tied=True):
    """A full sack that stands, tied at the neck."""
    if k.far: k.lathe([(r * 1.05, 0), (r * 1.1, h * .5), (r * .4, h)], color, 5, x, y, z, surf="plaster", keep=True, cap=False); return
    m = 12 if k.near else 5; P = [(.86, 0), (1.16, .10), (1.20, .32), (1.08, .56), (.80, .74), (.40, .83), (.34, .86), (.58, .95), (.66, 1.0)] if k.near else [(1.0, 0), (1.2, .3), (.76, .76), (.42, .87), (.62, 1.0)]; V, F = [], []
    for i, (q, t) in enumerate(P):
        for j in range(m): a = 2 * PI * j / m; f = 1 + (.05 * math.cos(3 * a + t * 5 + seed) + (.10 * math.cos(m / 2 * a) if t > .7 else .02 * math.cos(5 * a + seed)) if k.near else 0); V.append((math.sin(a) * r * q * f * 1.08 + .014 * t * math.sin(seed), h * t, math.cos(a) * r * q * f * .90))
    n = len(P); F = [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(n - 1) for j in range(m)] + [[(n - 1) * m + j for j in range(m)]]
    with k.at(x, y, z, ry=ry), k.having(dirt=.7, moss=0):
        k.mesh(V, F, color, "plaster", 80, 2.0)
        if k.near and tied: k.lathe([(r * .38, 0), (r * .42, .005), (r * .38, .010)], "#7A6242", 8, .014 * .85 * math.sin(seed), h * .835, 0, surf="straw", cap=False, keep=True)
def wheel(k, x, y, z, r, w=.034, spokes=8, color="#7C5A3C", iron=True, ry=0, rz=0, lean=0):
    """A wooden cartwheel with an iron tyre; its axle points along z."""
    with k.at(x, y, z, ry=ry, rx=lean, rz=rz):
        if k.far: k.pic(0, -r, 2 * r, 2 * r, "wheel", 0, "#6A5138", "cut", two=True, n=(0, 0, 1)); return
        n = (16 if r > .1 else 12) if k.near else 9; ring = lambda r0, r1, w0, w1, c, sf: [k.poly([(math.cos(a) * ra, math.sin(a) * ra, za) for a, ra, za in q], [(a * r / .7, (ra + za) / .7) for a, ra, za in q], c, sf, nn) for i in range(n) for a0, a1 in ((2 * PI * i / n, 2 * PI * (i + 1) / n),) for am in ((a0 + a1) / 2,) for q, nn in (([(a0, r0, w1), (a0, r1, w1), (a1, r1, w1), (a1, r0, w1)], (0, 0, 1)), ([(a1, r0, w0), (a1, r1, w0), (a0, r1, w0), (a0, r0, w0)], (0, 0, -1)), ([(a0, r1, w1), (a0, r1, w0), (a1, r1, w0), (a1, r1, w1)], [(math.cos(a0), math.sin(a0), 0), (math.cos(a0), math.sin(a0), 0), (math.cos(a1), math.sin(a1), 0), (math.cos(a1), math.sin(a1), 0)]), ([(a0, r0, w0), (a0, r0, w1), (a1, r0, w1), (a1, r0, w0)], (-math.cos(am), -math.sin(am), 0)))]
        if not k.near:
            k.pic(0, -r, 2 * r, 2 * r, "wheel", 0, color, "cut", two=True, n=(0, 0, 1))
            for i in range(n): a0, a1 = 2 * PI * i / n, 2 * PI * (i + 1) / n; k.poly([(math.cos(a) * r, math.sin(a) * r, q * w * .5) for a, q in ((a0, 1), (a0, -1), (a1, -1), (a1, 1))], [(a * r / .7, q * w / .7) for a, q in ((a0, 1), (a0, 0), (a1, 0), (a1, 1))], color + "*.8", "timber", [(math.cos(a), math.sin(a), 0) for a in (a0, a0, a1, a1)])
            return
        ring(r * .84, r * .965, -w * .42, w * .42, color, "timber"); ring(r * .965, r, -w * .5, w * .5, "#5B544E" if iron else color, "metal" if iron else "timber")
        for i in range(spokes): a = 2 * PI * (i + .5) / spokes; k.bar((math.cos(a) * r * .14, math.sin(a) * r * .14, 0), (math.cos(a) * r * .86, math.sin(a) * r * .86, 0), r * .085, w * .5, color, "timber", (0, 0, 1), 0, 0, 9, "", False, True, .75)
        with k.at(0, 0, -w * .8, rx=PI / 2): k.lathe([(r * .13, 0), (r * .17, w * .35), (r * .17, w * 1.2), (r * .13, w * 1.65), (0, w * 1.66)], color, 9, surf="timber", keep=True)
def rails(k, pts, h=.36, color=GREY, n=2, gap=.62, seed=1, r=.017, post=.026, gaps=(), split=True):
    """A pasture fence: round or split rails nailed to rough posts, along the points pts (x, z). gaps: numbers of the stretches that stay open."""
    rr = random.Random(seed); rows = ((.42, .84), (.32, .60, .90))[n - 2] if n > 1 else (.8,)
    for s, (a, b) in enumerate(zip(pts, pts[1:])):
        if s in gaps: continue
        L = math.dist(a, b); m = max(1, round(L / gap / (1.9 if k.far else 1))); P = [(a[0] + (b[0] - a[0]) * i / m, a[1] + (b[1] - a[1]) * i / m) for i in range(m + 1)]; k.block(min(a[0], b[0]) - .02, max(a[0], b[0]) + .02, min(a[1], b[1]) - .02, max(a[1], b[1]) + .02); u = norm((b[0] - a[0], 0, b[1] - a[1])); sd = (-u[2], 0, u[0])
        for i, p in enumerate(P):
            if i == 0 and s and s - 1 not in gaps: continue
            hh = h * rr.uniform(.98, 1.14); lx, lz = rr.uniform(-.014, .014), rr.uniform(-.014, .014); k.tube([(p[0], -.02, p[1]), (p[0] + lx * .5, hh * .5, p[1] + lz * .5), (p[0] + lx, hh, p[1] + lz)] if k.near else [(p[0], -.02, p[1]), (p[0] + lx, hh, p[1] + lz)], [post * 1.06, post, post * .92], tone(color, rr, .8, 1.0), 7, "timber", keep=True)
            if k.near and i % 2 == 0: k.tufts([(p[0] + rr.uniform(-.03, .03), p[1] + rr.uniform(-.03, .03))], h=.10)
        for y in rows:
            for i in range(m):   # each rail runs a little past its posts
                p, q = P[i], P[i + 1]; o = rr.uniform(.012, .030) * (1 if i % 2 else -1) * .4 + .024; e0, e1 = rr.uniform(.01, .05), rr.uniform(.01, .05); y0, y1 = h * y + rr.uniform(-.018, .018), h * y + rr.uniform(-.018, .018); A = (p[0] - u[0] * e0 + sd[0] * o, y0, p[1] - u[2] * e0 + sd[2] * o); B = (q[0] + u[0] * e1 + sd[0] * o, y1, q[1] + u[2] * e1 + sd[2] * o); c = tone(color, rr, .9, 1.14)
                if k.far: k.poly([add(A, (0, -.021, 0)), add(B, (0, -.021, 0)), add(B, (0, .021, 0)), add(A, (0, .021, 0))], [(0, 0), (.6, 0), (.6, .06), (0, .06)], c, "timber", (0, .7, .7), two=True)
                elif split: k.bar(A, B, .016, .044, c, "timber", (0, 1, 0), .004, .004, .3, "", "flat" if k.near else False, True)
                else: k.tube([A, add(lerp(A, B, .5), (0, -.006, 0)), B], [r, r * .94, r * .86], c, 7, "timber", keep=True)
def bale(k, x, y, z, w=.21, h=.125, d=.13, ry=0, color=HAY, seed=1):
    """A pressed bale of hay with two strings, loose stalks sticking out."""
    with k.at(x, y, z, ry=ry), k.having(moss=0, dirt=.5):
        if not k.near: k.box(w, h, d, color, surf="straw", b=0, hide="-y", keep=True); return
        n = 4; r = random.Random(seed); V, F = [], []; idx = {}
        def v(p):
            q = tuple(round(c, 5) for c in p)
            if q not in idx: e = sum(1 for c in q if abs(c) > .999); j = [r.uniform(-1, 1) * .006 for _ in range(3)]; s = 1 - .030 * max(0, e - 1); g = 1 - (.045 if abs(abs(q[0]) - .5) < .01 else 0); idx[q] = len(V); V.append((q[0] * w / 2 * s + j[0], (q[1] * g * s + 1) * h / 2 + j[1], q[2] * d / 2 * g * s + j[2]))
            return idx[q]
        g = lambda i, n: -1 + 2 * i / n
        for ax, (nu, nv) in ((0, (2, 2)), (1, (2, 4)), (2, (4, 2))):
            for sg in (-1, 1):
                if ax == 1 and sg < 0: continue
                for i in range(nu):
                    for j in range(nv):
                        def c(a, b): p = [0, 0, 0]; p[ax] = sg; p[(ax + 1) % 3] = g(a, nu); p[(ax + 2) % 3] = g(b, nv); return v(p)
                        f = [c(i, j), c(i + 1, j), c(i + 1, j + 1), c(i, j + 1)]; F.append(f if sg > 0 else f[::-1])
        k.mesh(V, F, color, "straw", 40, 1.0)
        for s in (-1, 1): X = s * w * .25; k.tube([(X, .004, d * .47), (X, h * .95, d * .47), (X, h * .97, -d * .47), (X, .004, -d * .47)], .0028, "#C0673A", 4, "straw", keep=True)
def hayheap(k, x, y, z, r=.2, h=.14, seed=1, color=HAY, sx=1, sz=1, surf="straw"):
    """A loose heap of hay or dung: a rough dome with stalks lying on it."""
    n, m = ((4, 13), (2, 8), (1, 6))[k.lod]; q = random.Random(seed); V = [(x, y + h, z)]; F = []
    for i in range(1, n + 1):
        t = i / n
        for j in range(m): a = 2 * PI * (j + .5 * (i % 2)) / m; f = 1 + .16 * math.sin(3 * a + seed) + q.uniform(-.09, .09); V.append((x + math.sin(a) * r * t * f * sx, y - .01 * (i == n) + h * (1 - t ** 1.7) * q.uniform(.86, 1.10), z + math.cos(a) * r * t * f * sz))
    F = [[0, 1 + j, 1 + (j + 1) % m] for j in range(m)] + [[1 + (i - 1) * m + j, 1 + i * m + j, 1 + i * m + (j + 1) % m, 1 + (i - 1) * m + (j + 1) % m] for i in range(1, n) for j in range(m)]
    with k.having(moss=0, dirt=.6):
        k.mesh(V, F, color, surf, 80, 1.0)
        if k.near:
            for i in range(round(26 * r / .2)): a, t = q.uniform(0, 6.28), q.random() ** .6; l = q.uniform(.03, .07); b = q.uniform(0, 6.28); p = (x + math.sin(a) * r * t * sx, y + h * (1 - t ** 1.7) + .006, z + math.cos(a) * r * t * sz); d = (math.sin(b) * l, q.uniform(-.2, .5) * l, math.cos(b) * l); s = (math.cos(b) * .004, .003, -math.sin(b) * .004); k.poly([sub(p, s), add(p, s), add(add(p, d), s), sub(add(p, d), s)], [(0, 0), (.015, 0), (.015, .1), (0, .1)], "#E8D9AE*1.2", "straw", (0, 1, .2), two=True)
def fork(k, p, q, color="#9A7A50", tines=3):
    """A hay fork: p the point of its tines, q the end of its handle."""
    if k.far: return
    d = norm(sub(q, p)); s = norm(cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0))); a = add(p, mul(d, .10)); k.tube([a, q], .0075, color, 6, "timber")
    for i in range(tines): o = (i - (tines - 1) / 2) * .024; k.tube([add(p, mul(s, o)), add(add(p, mul(d, .055)), mul(s, o)), add(p, add(mul(d, .085), mul(s, o * .6))), a], .0028, IRON, 4)
def spade(k, p, q, color="#9A7A50"):
    if k.far: return
    d = norm(sub(q, p)); s = norm(cross(d, (0, 0, 1))); n = cross(s, d); a = add(p, mul(d, .11)); k.tube([a, q], .0075, color, 6, "timber"); k.tube([add(q, mul(s, -.028)), add(q, mul(s, .028))], .007, color, 5, "timber"); k.poly([add(p, mul(s, -.022)), add(p, mul(s, .022)), add(a, mul(s, .036)), add(a, mul(s, -.036))], [(0, 0), (.1, 0), (.1, .2), (0, .2)], IRON, "metal", n, two=True)
def staves(k, x, z, y0, y1, r, n=18, color="#9C8B76", belly=.0, seed=1):
    """A round wall of upright boards: silo, barrel."""
    n = max(8, round(n * (1, .6, .45)[k.lod])); q = random.Random(seed); S = LAYERS["timber"]["size"]; m = 3 if belly and not k.far else 1
    for i in range(n):
        a, b = 2 * PI * i / n, 2 * PI * (i + 1) / n; c = tone(color, q, .84, 1.14) if k.near else color; o = q.random() * 7; N = lambda t: (math.sin(t), 0, math.cos(t)); R_ = lambda t: r + belly * math.sin(PI * t); d = q.uniform(-.0025, .0025) if k.near else 0
        for j in range(m):
            t0, t1 = j / m, (j + 1) / m; p = lambda t, u: (x + math.sin(t) * (R_(u) + d), y0 + (y1 - y0) * u, z + math.cos(t) * (R_(u) + d)); k.poly([p(a, t0), p(b, t0), p(b, t1), p(a, t1)], [((y0 + (y1 - y0) * u) / S + o, t * r / S + o) for t, u in ((a, t0), (b, t0), (b, t1), (a, t1))], c, "timber", [N(a), N(b), N(b), N(a)])
def churn(k, x, z, y=0, s=1, color=ZINC):
    """A milk can with a lid and two handles."""
    k.lathe([(.040 * s, 0), (.044 * s, .006 * s), (.044 * s, .105 * s), (.040 * s, .120 * s), (.025 * s, .140 * s), (.024 * s, .160 * s), (.031 * s, .166 * s), (.031 * s, .176 * s), (.010 * s, .184 * s), (0, .185 * s)] if k.near else [(.044 * s, 0), (.044 * s, .112 * s), (.024 * s, .145 * s), (.030 * s, .172 * s), (0, .185 * s)] if not k.far else [(.044 * s, 0), (.044 * s, .115 * s), (.022 * s, .18 * s)], color, 13 if k.near else 12, x, y, z, surf="metal", keep=True)
    if k.near: [k.lathe([(.0446 * s, 0), (.0458 * s, .005 * s)], LEAD, 13, x, y + q * s, z, surf="metal", cap=False, keep=True) for q in (.012, .098)]; [k.tube([(x + q * .040 * s, y + .100 * s, z), (x + q * .058 * s, y + .112 * s, z), (x + q * .050 * s, y + .136 * s, z), (x + q * .030 * s, y + .132 * s, z)], .0040 * s, color, 5, "metal") for q in (-1, 1)]
def trough(k, x, z, w=.46, d=.17, h=.13, ry=0, stone=False, fill="water", color="#7D6A55"):
    """A long trough, hewn from a log or from stone; fill: "water", "hay" or None."""
    with k.at(x, 0, z, ry=ry):
        k.block(-w / 2, w / 2, -d / 2, d / 2); sf, c, t, o = ("ashlar", "#FFFFFF", .030, .0) if stone else ("timber", color, .020, .030); y0 = o
        if k.far: k.box(w, h, d, c, 0, 0, 0, b=0, surf=sf, hide="-y", keep=True); k.poly([(-w * .46, h + .002, d * .38), (w * .46, h + .002, d * .38), (w * .46, h + .002, -d * .38), (-w * .46, h + .002, -d * .38)], [(0, 0), (.5, 0), (.5, .2), (0, .2)], "#51696B" if fill == "water" else "#C2AC74", "painted" if fill == "water" else "straw", (0, 1, 0)); return
        for s in (-1, 1): slab(k, w, h - y0, t, c, 0, y0, s * (d / 2 - t / 2), sf, keep=True, wob=.002); slab(k, t, h - y0 - .006, d - 2 * t, c, s * (w / 2 - t / 2 - (0 if stone else .02)), y0, 0, sf, hide="+z-z", keep=True)
        if not stone: [slab(k, .036, y0 + .004, d + .03, color + "*.85", s * w * .34, 0, 0, "timber", hide="+y") for s in (-1, 1)]
        yy = h * .78; P = [(-w / 2 + t, yy, d / 2 - t), (w / 2 - t, yy, d / 2 - t), (w / 2 - t, yy, -d / 2 + t), (-w / 2 + t, yy, -d / 2 + t)]
        if fill == "water":
            with k.having(finish="glass", dirt=0, moss=0): k.poly(P, [(p[0], p[2]) for p in P], "#4B6264", "painted", (0, 1, 0), ao=.85)
        else: k.poly(P, [(p[0] / .6, p[2] / .6) for p in P], "#FFFFFF", "straw" if fill else "soil", (0, 1, 0), ao=.6); hayheap(k, 0, yy - .01, 0, w * .42, .05, 3, sz=d * .36 / (w * .42)) if fill == "hay" and k.near else None
def handcart(k, x, z, ry=0, color="#8A6B4A", L=.46, W=.25, load=None):
    """A wooden hand cart on four spoked wheels, its pole on the ground; load(k): things in it (the floor is y = 0 there)."""
    with k.at(x, 0, z, ry=ry):
        k.block(-L / 2, L / 2, -W / 2 - .03, W / 2 + .03); r = .080
        for sx in (-1, 1):
            for s in (-1, 1): wheel(k, sx * L * .33, r, s * (W / 2 + .016), r, .020, 8, "#8C3F32")
            if not k.far: k.tube([(sx * L * .33, r, -W / 2 - .03), (sx * L * .33, r, W / 2 + .03)], .008, IRON, 5); slab(k, .03, .028, W * .8, color + "*.8", sx * L * .33, r + .012, 0, "timber")
        y = r + .040; k.box(L, .016, W, color, 0, y, 0, b=0, surf="planks", keep=True)
        for s in (-1, 1):   # sides like ladders
            for yy in (.040, .105): lite(k, (-L / 2 - .02, y + yy, s * (W / 2 - .004 + yy * .22)), (L / 2 + .02, y + yy, s * (W / 2 - .004 + yy * .22)), .012, .020, color, up=(0, 1, 0), keep=not k.far)
            for i in range(6 if k.near else 0): xx = -L / 2 + .02 + (L - .04) * i / 5; lite(k, (xx, y, s * (W / 2 - .004)), (xx, y + .125, s * (W / 2 + .022)), .016, .010, color + "*.88", up=(0, 0, 1))
        for s in (-1, 1): k.box(.012, .085, W - .02, color + "*.92", s * (L / 2 - .008), y + .014, 0, b=0, surf="planks", keep=not k.far)
        if not k.far: k.tube([(L * .33, r + .01, 0), (L * .33 + .16, .045, .02), (L * .33 + .34, .022, .03)], .009, color, 5, "timber"); k.tube([(L * .33 + .34, .022, -.03), (L * .33 + .34, .022, .09)], .008, color, 5, "timber")
        if load:
            with k.at(0, y + .017, 0): load(k)
def barrow(k, x, z, ry=0, color="#7E6A52", load=None):
    """A wooden wheelbarrow (its handles point to -x)."""
    with k.at(x, 0, z, ry=ry):
        k.block(-.12, .20, -.10, .10); wheel(k, .215, .066, 0, .066, .022, 6, "#7A5E42")
        if k.far: k.box(.24, .11, .19, color, 0, .10, 0, b=0, surf="planks", keep=True); return
        for s in (-1, 1): lite(k, (.215, .068, s * .026), (-.30, .175, s * .095), .018, .022, color, up=(0, 1, 0), keep=True); lite(k, (-.085, .13, s * .078), (-.115, .0, s * .090), .018, .018, color)
        B = [(-.13, .125, .070), (.10, .090, .055), (.10, .090, -.055), (-.13, .125, -.070)]; T_ = [(-.165, .215, .110), (.150, .205, .090), (.150, .205, -.090), (-.165, .215, -.110)]; S = .8
        k.poly(B, [(p[0] / S, p[2] / S) for p in B], color, "planks", (0, 1, 0), two=True)
        for i in range(4): j = (i + 1) % 4; q = [B[i], B[j], T_[j], T_[i]]; k.poly(q, [((p[0] + p[2]) / S, p[1] / S) for p in q], color, "planks", two=True)
        if load:
            with k.at(-.005, .135, 0): load(k)
def ladder(k, p, q, w=.13, color="#A08560", n=None, r=.0095):
    """A wooden ladder from p to q (the middle of both ends)."""
    d = sub(q, p); L = math.sqrt(dot(d, d)); u = norm(d); s = norm(cross(u, (0, 1, 0))) if abs(u[1]) < .97 else (1, 0, 0); n = n or max(2, round(L / .11))
    if abs(u[1]) < .97 and abs(s[1]) > .3: s = (1, 0, 0)
    for g in (-1, 1): k.tube([add(p, mul(s, g * w / 2)), add(q, mul(s, g * w * .42))], [r * 1.15, r], color, 6, "timber", keep=not k.far)
    for i in range(n if not k.far else 0): t = (i + .6) / n; m = lerp(p, q, t); h = w / 2 * (1 - .16 * t); k.tube([sub(m, mul(s, h)), add(m, mul(s, h))], .0065, color, 5, "timber")
def stones(k, pts, h=.20, t=.11, seed=1, cap=True, dips=(), bend=.13):
    """A dry-stone wall along pts (x, z): bellied, a little crooked, round at its corners, wide at the foot, with stones on edge along its
    top. dips: how far along the wall (in units) it has crumbled; the fallen stones lie in the grass before it."""
    r = random.Random(seed); S = LAYERS["stonewall"]["size"]; Q = [pts[0]]
    for p, c, n in zip(pts, pts[1:], pts[2:]):      # the corners
        u, v = [((a[0] - c[0]) / math.dist(a, c), (a[1] - c[1]) / math.dist(a, c)) for a in (p, n)]; A, B = (c[0] + u[0] * bend, c[1] + u[1] * bend), (c[0] + v[0] * bend, c[1] + v[1] * bend); m = (4, 2, 1)[k.lod]; Q += [tuple(A[j] * (1 - w) ** 2 + 2 * c[j] * w * (1 - w) + B[j] * w * w for j in (0, 1)) for w in (i / m for i in range(m + 1))]
    Q.append(pts[-1]); P = [Q[0]]
    for a, b in zip(Q, Q[1:]): n = max(1, round(math.dist(a, b) / (.13, .5, 1.3)[k.lod])); P += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)]
    for a, b in zip(pts, pts[1:]): k.block(min(a[0], b[0]) - t * .5, max(a[0], b[0]) + t * .5, min(a[1], b[1]) - t * .5, max(a[1], b[1]) + t * .5)
    R_ = [0]
    for a, b in zip(P, P[1:]): R_.append(R_[-1] + math.dist(a, b))
    V = []; W_ = {}
    for i in range(len(P)): a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; l = math.dist(a, b); V.append((-(b[1] - a[1]) / l, (b[0] - a[0]) / l))
    if k.near: P = [(p[0] + v[0] * .012 * noise3(d * 2.3, seed, 1, 7), p[1] + v[1] * .012 * noise3(d * 2.3, seed, 1, 7)) for p, v, d in zip(P, V, R_)]
    H = lambda d: h * (1 + .15 * noise3(d * 3.1, seed, 0, 2) + .07 * noise3(d * 9, seed, 4, 5)) * (1 - sum(.42 * math.exp(-((d - e) / .13) ** 2) for e in dips)); lv = ((0, .60), (.22, .52), (.62, .46), (1, .37)) if k.near else ((0, .56), (1, .38)); X = lambda i, o, y: (P[i][0] + V[i][0] * o, y, P[i][1] + V[i][1] * o)
    B = lambda i, sg, o, y: X(i, sg * t * (o + (.075 * noise3(R_[i] * 8, y * 9, sg, 3) if k.near else 0)), -.02 if y == 0 else H(R_[i]) * y); n = len(P)
    for sg in (1, -1):
        W_[sg] = [0]
        for i in range(1, n): W_[sg].append(W_[sg][-1] + math.dist(X(i - 1, sg * t * .5, 0), X(i, sg * t * .5, 0)))
    with k.having(moss=1.3, dirt=.5):
        for i in range(n - 1):
            j = i + 1
            for sg in (1, -1):
                for (y0, o0), (y1, o1) in zip(lv, lv[1:]): q = [B(i, sg, o0, y0), B(j, sg, o0, y0), B(j, sg, o1, y1), B(i, sg, o1, y1)]; ao = [.62 if y0 == 0 else 1] * 2 + [1, 1]; k.poly(q, [(W_[sg][e] / S + sg * .3, y * H(R_[e]) / S) for e, y in ((i, y0), (j, y0), (j, y1), (i, y1))], "#FFFFFF", "stonewall", [(V[e][0] * sg, .15, V[e][1] * sg) for e in (i, j, j, i)], ao=ao)
            k.poly([X(i, t * .38, H(R_[i])), X(j, t * .38, H(R_[j])), X(j, -t * .38, H(R_[j])), X(i, -t * .38, H(R_[i]))], [(R_[i] / S, 0), (R_[j] / S, 0), (R_[j] / S, t / S), (R_[i] / S, t / S)], "#E8DCC8", "stonewall", (0, 1, 0), ao=.6)
        for i, sg in ((0, -1), (n - 1, 1)): u = (V[i][1] * sg, .1, -V[i][0] * sg); k.poly([X(i, -t * .55, -.02), X(i, t * .55, -.02), X(i, t * .38, H(R_[i])), X(i, -t * .38, H(R_[i]))], [(0, 0), (t / S, 0), (t / S, h / S), (0, h / S)], "#FFFFFF", "stonewall", u)
    if k.far: return
    def at(d): i = max(j for j in range(n - 1) if R_[j] <= d); f = min(1, (d - R_[i]) / max(1e-6, R_[i + 1] - R_[i])); a, b = P[i], P[i + 1]; return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f), V[i] if f < .5 else V[i + 1]
    WARM = ("#F2E2C6", "#E6D4B6", "#D8CBB4", "#EADBC4*.9"); d = .012
    while cap and d < R_[-1] - .02:      # stones on top, close to each other, some flat, some on edge
        edge = r.random() < .55; w = (r.uniform(.034, .060) if edge else r.uniform(.080, .150)) * (1 if k.near else 2.6); hh = r.uniform(.050, .078) if edge else r.uniform(.028, .044); m = min(R_[-1], d + w / 2); (px, pz), v = at(m); low_ = any(abs(m - e) < .10 for e in dips)
        if not low_:
            with k.at(px, H(m) - .012, pz, ry=math.atan2(v[0], v[1]) + r.uniform(-.13, .13), rz=r.uniform(-.16, .16) if edge else r.uniform(-.05, .05), rx=r.uniform(-.06, .06)): stone(k, w * 1.10, hh, t * r.uniform(.86, 1.14), r, r.choice(WARM), boxy=.42)
        d += w * r.uniform(.97, 1.04)
    if not k.near: return
    d = r.uniform(.05, .2)
    while d < R_[-1] - .06:      # the largest stones lie at the foot, weeds between them
        (px, pz), v = at(d); sg = r.choice((1, 1, -1)); o = sg * t * r.uniform(.52, .70); w = r.uniform(.07, .15)
        if r.random() < .55:
            with k.at(px + v[0] * o, -.012, pz + v[1] * o, ry=math.atan2(v[0], v[1]) + r.uniform(-.2, .2), rx=r.uniform(-.1, .1)): stone(k, w, r.uniform(.035, .075), r.uniform(.05, .08), r, r.choice(WARM), boxy=.5)
        if r.random() < .8: g = r.choice((1, 1, -1)); e = g * (t * .62 + r.uniform(.0, .03)); s_ = r.uniform(.06, .15); k.plant(r.choice(("grass0", "grass1", "grass0", "grass2")), px + v[0] * e + v[1] * r.uniform(-.06, .06), 0, pz + v[1] * e - v[0] * r.uniform(-.06, .06), s_ * 1.3, s_, n=2, wind=.7)
        d += r.uniform(.10, .24)
    for e in dips:
        (px, pz), v = at(e)
        for i in range(6): w = r.uniform(.045, .100); o = t * .6 + abs(r.gauss(.05, .05)); f = r.gauss(0, .075); k.rock(px + v[0] * o + v[1] * f, 0, pz + v[1] * o - v[0] * f, w, w * r.uniform(.45, .7), w * r.uniform(.6, .9), r.choice(WARM), i, sub_=2)
def stone(k, w, h, d, r, color="#FFFFFF", surf="rock", y=0, boxy=.72):
    """One flat field stone: a six-cornered slab with worn edges (about 24 triangles)."""
    n = 7 if k.near else 5; a0 = r.uniform(0, 6); R0 = [r.uniform(.82, 1.08) for _ in range(n)]; sq = lambda c: math.copysign(abs(c) ** boxy, c); ring = lambda f, yy: [(sq(math.cos(a0 + 2 * PI * i / n)) * w / 2 * R0[i] * f, y + yy, sq(math.sin(a0 + 2 * PI * i / n)) * d / 2 * R0[i] * f) for i in range(n)]
    V = ring(.96, 0) + ring(1.0, h * .62) + ring(.80, h); F = [[j, (j + 1) % n, n + (j + 1) % n, n + j][::-1] for j in range(n)] + [[n + j, n + (j + 1) % n, 2 * n + (j + 1) % n, 2 * n + j][::-1] for j in range(n)] + [[2 * n + j for j in range(n)][::-1]]; k.mesh(V, F, tone(color, r, .84, 1.10), surf, 50, 1.0)
def plank_board(k, name, x, y, w, z=.0, t=.018, h=None, wood="#8B7456"):
    """A painted board. Without a finished picture: bare wood and an anchor, so that the game can write on it."""
    if have("sign:" + name): k.sign(name, x, y, w, z, t); return
    h = h or w / 4; k.plaque(x, y, w, h, t, wood, b=.005, surf="timber", z=z, wob=.002); k.anchor("sign", x, y, z + t, w=w, h=h, name=name)
def strut(k, p, q, w=.030, h=.030, color=OAK, up=(0, 1, 0), keep=False, taper=1): k.bar(p, q, w, h, color, "timber", up, .004 if k.near and max(w, h) > .035 else 0, .0012 if k.near else 0, .5, "", "flat", keep, taper)
def solid(k, V, F, color, surf="painted", angle=50, scale=1.0):
    """k.mesh for a closed shape whose faces may be given in either direction."""
    v = sum(dot(V[f[0]], cross(V[f[i]], V[f[i + 1]])) for f in F for i in range(1, len(f) - 1)); k.mesh(V, F if v > 0 else [f[::-1] for f in F], color, surf, angle, scale)
def loft(k, rings, color, surf="painted", angle=50, scale=1.0):
    """A skin over cross-sections (lists of points, all of the same length), closed at both ends."""
    m = len(rings[0]); n = len(rings); solid(k, [p for r in rings for p in r], [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(n - 1) for j in range(m)] + [list(range(m))[::-1], [(n - 1) * m + j for j in range(m)]], color, surf, angle, scale)
def pump(k, x, z, ry=0, h=.44, color="#4E5E58"):
    """A cast-iron hand pump on a stone foot."""
    with k.at(x, 0, z, ry=ry):
        k.block(-.05, .05, -.05, .05); k.box(.13, .040, .13, "#FFFFFF", 0, 0, 0, b=.008 if k.near else 0, surf="ashlar", hide="-y", keep=not k.far)
        k.lathe([(.034, .04), (.034, .052), (.022, .062), (.020, h * .55), (.027, h * .57), (.032, h * .62), (.032, h * .86), (.038, h * .88), (.036, h * .91), (.016, h * .97), (.010, h), (0, h * 1.02)] if not k.far else [(.03, .04), (.03, h)], color, 11, surf="metal", keep=True)
        if not k.far:
            k.tube([(0, h * .72, .028), (0, h * .73, .075), (0, h * .69, .098), (0, h * .64, .100)], .013, color, 7, "metal"); k.tube([(0, h * .92, .0), (0, h * 1.05, -.03), (0, h * 1.02, -.09), (0, h * .74, -.15), (0, h * .60, -.155)], .0075, color, 6, "metal"); k.ball(.012, color, 0, h * .59, -.155, seg=6)
def bucket(k, x, z, y=0, r=.045, h=.075, color=ZINC, fill=None, tilt=0, ry=0):
    """A zinc bucket with its handle down; fill: a colour of what is in it."""
    with k.at(x, y, z, ry=ry, rz=tilt):
        k.lathe([(r * .72, 0), (r, h), (r * 1.06, h + .002), (r * 1.02, h + .006), (r * .94, h - .002), (r * .72, h * .3)], color, 12, surf="metal", cap=False, keep=not k.far)
        if fill and not k.far: k.disc(r * .92, fill, 0, h * .80, 0, 10, surf="soil", up=1)
        if k.near: k.tube([(math.cos(a) * r * 1.02, h * .93 - math.sin(a) * r * .35, math.sin(a) * r * 1.10) for a in (0, .5, 1.05, 1.57, 2.1, 2.64, PI)], .0030, IRON, 4)
def can(k, x, z, ry=0, y=0, color="#6E8C84"):
    """A watering can."""
    with k.at(x, y, z, ry=ry):
        k.lathe([(.046, 0), (.050, .006), (.047, .088), (.036, .100), (.034, .100), (.040, .086)], color, 13, surf="metal", cap=False, keep=not k.far)
        if k.far: return
        k.tube([(.040, .020, 0), (.085, .050, 0), (.128, .112, 0)], [.012, .009, .007], color, 7, "metal"); k.lathe([(.007, 0), (.020, .016), (0, .019)], color, 9, .128, .110, 0, surf="metal") if k.near else None; k.tube([(-.046, .030, 0), (-.085, .050, 0), (-.080, .105, 0), (-.030, .130, 0), (.026, .102, 0)], .0055, color, 5, "metal")
def weathercock(k, x, y, z, s=1, ry=.5):
    """An iron cock over an arrow, on a rod."""
    if k.far: return
    with k.at(x, y, z, ry=ry, s=s):
        k.tube([(0, -.02, 0), (0, .17, 0)], .0055, IRON, 5, "metal"); k.ball(.014, GOLD, 0, .045, 0, seg=8); k.tube([(-.10, .085, 0), (.10, .085, 0)], .0045, IRON, 4); q = lambda P: k.poly([(a, b, .0) for a, b in P], [(a, b) for a, b in P], IRON, "metal", (0, 0, 1), two=True)
        q([(.10, .072), (.135, .085), (.10, .098)]); q([(-.13, .070), (-.095, .085), (-.13, .100)]); q([(-.020, .160), (.030, .165), (.052, .200), (.040, .232), (.010, .212), (-.045, .205)]); q([(.030, .205), (.052, .200), (.062, .238), (.052, .262), (.038, .252)]); q([(.052, .262), (.064, .278), (.044, .280), (.030, .262)]); q([(.060, .246), (.082, .240), (.060, .234)]); q([(-.045, .205), (-.012, .208), (-.050, .255), (-.092, .262), (-.110, .228), (-.082, .195)]); q([(-.020, .160), (-.082, .195), (-.045, .205)])
def cwheel(k, x, r, z, w, rim, tyre="#474340", lugs=0):
    """A tractor wheel; its axle points along x; the outside is +x."""
    with k.at(x, r, z, rz=-PI / 2), k.having(moss=0, dirt=.7):
        if not k.near:   # from afar: a plain tyre and a plain dish
            k.lathe([(r * .56, -w / 2), (r * .97, -w * .42), (r * .97, w * .42), (r * .56, w / 2)] if not k.far else [(r, -w * .4), (r, w * .4), (r * .56, w * .44)], tyre, 20, surf="plaster", cap=False, keep=True); k.lathe([(r * .60, w * .46), (r * .22, w * .12), (0, w * .30)] if not k.far else [(r * .58, w * .48), (0, w * .3)], rim, 16, surf="painted", cap=False, keep=True); k.lathe([(0, -w * .30), (r * .60, -w * .42)], rim, 12, surf="painted", cap=False) if not k.far else None; return
        k.lathe([(r * .58, -w / 2), (r * .90, -w / 2), (r * .985, -w * .34), (r * .985, w * .34), (r * .90, w / 2), (r * .58, w / 2)], tyre, 20, surf="plaster", cap=False, keep=True); k.lathe([(r * .60, w * .42), (r * .52, w * .20), (r * .22, w * .10), (r * .20, w * .34), (0, w * .36)], rim, 16, surf="painted", cap=False, keep=True); k.lathe([(0, -w * .30), (r * .60, -w * .42)], rim, 14, surf="painted", cap=False) if not k.far else None
        if k.near and lugs:
            for i in range(lugs):
                a = 2 * PI * i / lugs
                for s in (-1, 1): b = a + .13; k.bar((math.sin(a) * r * .985, s * w * .04, math.cos(a) * r * .985), (math.sin(b) * r * .965, s * w * .47, math.cos(b) * r * .965), .020, .026, tyre, "plaster", (math.sin(a), 0, math.cos(a)), 0, 0, 9, "", False, True)
def tractor(k, x, z, ry=0, color="#5C8078", rim="#DDCFAE"):
    """The farmer's old tractor (its own design): high rear wheels, a narrow bonnet, no cab. It looks along +z."""
    with k.at(x, 0, z, ry=ry), k.having(moss=0, dirt=.6):
        k.block(-.27, .27, -.40, .44); dark = "#57504A"
        for s in (-1, 1):
            with k.at(ry=0 if s > 0 else PI): cwheel(k, .205, .190, -.19 * s, .095, rim, lugs=13); cwheel(k, .165, .112, .30 * s, .060, rim)
        rect = lambda w, y0, y1, zz, c=.03: [(w / 2, y0, zz), (w / 2, y1 - c, zz), (w / 2 - c * .35, y1 - c * .3, zz), (w / 2 - c * 1.1, y1, zz), (-w / 2 + c * 1.1, y1, zz), (-w / 2 + c * .35, y1 - c * .3, zz), (-w / 2, y1 - c, zz), (-w / 2, y0, zz)]
        k.box(.115, .13, .46, dark, 0, .13, -.05, b=.012 if k.near else 0, surf="metal", keep=True); k.box(.125, .10, .30, dark, 0, .165, .23, b=.010 if k.near else 0, surf="metal", keep=True)
        loft(k, [rect(.165, .255, .405, .425, .040), rect(.180, .250, .420, .405, .040), rect(.185, .250, .432, .20, .038), rect(.190, .250, .440, .010, .036)], color, "metal", angle=42); k.tube([(0, .418, .41), (0, .438, .20), (0, .446, .015)], .007, color, 5, "metal") if k.near else None
        if k.far: k.box(.16, .06, .14, "#5A4636", 0, .34, -.20, b=0, surf="timber", keep=True); return
        with k.at(0, 0, .427):   # the radiator grille
            k._flat(0, .325, .120, .115, .002, "#2C2A28", "metal", 0, 0, True); [k.bar((-.055 + .0183 * i, .270, .006), (-.055 + .0183 * i, .380, .006), .005, .006, rim, "painted", (0, 0, 1), 0, 0, 9, "-z", False, True) for i in range(7)] if k.near else None; k._flat(0, .392, .13, .012, .004, rim, "painted", 0, 0, False)
        for s in (-1, 1):
            k.tube([(s * .085, .335, .385), (s * .128, .350, .392)], .007, dark, 5, "metal")
            with k.at(s * .135, .352, .385, rx=PI / 2): k.lathe([(0, -.026), (.018, -.020), (.027, .010), (.030, .015), (.026, .013)], color, 10, surf="metal", cap=False, keep=True); k.disc(.026, "#F2E6C4*1.1", 0, .013, 0, 10, surf="painted", up=1)
            if k.near: [k.bar((s * .0935, .275, .06 + .045 * i), (s * .0945, .345, .075 + .045 * i), .008, .006, "#3A4A46", "painted", (s, 0, 0), 0, 0, 9, "", False, True) for i in range(5)]
            n = 8 if k.near else 4; A = [(-.45 + 2.15 * i / n) for i in range(n + 1)]; R = .215; pt = lambda a, xx, rr=R: (s * xx, .190 + math.cos(a) * rr, -.19 - math.sin(a) * rr)
            for a, b in zip(A, A[1:]):
                N = lambda a: (0, math.cos(a), -math.sin(a)); k.poly([pt(a, .150), pt(a, .268), pt(b, .268), pt(b, .150)], [(0, a * .2), (.1, a * .2), (.1, b * .2), (0, b * .2)], color, "metal", [N(a), N(a), N(b), N(b)], two=True); k.poly([pt(a, .150), pt(b, .150), pt(b, .150, .12), pt(a, .150, .12)], [(0, a * .2), (0, b * .2), (.1, b * .2), (.1, a * .2)], color, "metal", (-s, 0, 0), two=True)
            k.tube([pt(a, .268) for a in A], .006, color, 5, "metal", keep=True) if k.near else None
        k.tube([(-.165, .112, .30), (.165, .112, .30)], .016, dark, 6, "metal", keep=True); k.box(.05, .08, .05, dark, 0, .11, .30, b=0, surf="metal"); k.tube([(-.20, .190, -.19), (.20, .190, -.19)], .026, dark, 7, "metal", keep=True); k.box(.29, .014, .15, "#8A7660", 0, .225, -.055, b=0, surf="planks", keep=True)
        k.tube([(.055, .425, .24), (.055, .520, .24), (.055, .600, .236), (.055, .640, .222)], [.011, .013, .011, .011], "#6B4A3A", 8, "metal", keep=True); k.lathe([(.017, 0), (.019, .008), (.019, .050), (.013, .058)], "#6B4A3A", 9, .055, .475, .24, surf="metal", keep=True)
        k.tube([(0, .40, .02), (0, .475, -.055)], .008, dark, 6, "metal", keep=True); c, u, v = (0, .478, -.058), (1, 0, 0), norm((0, .55, .83)); m = 14 if k.near else 8; ring = [add(add(c, mul(u, math.cos(2 * PI * i / m) * .058)), mul(v, math.sin(2 * PI * i / m) * .058)) for i in range(m + 1)]; k.tube(ring, .0065, "#3A3532", 6, keep=True); [k.tube([c, ring[j]], .004, IRON, 4) for j in (0, m // 3, 2 * m // 3)]
        k.tube([(0, .25, -.13), (0, .30, -.20), (0, .345, -.225)], .010, dark, 6, "metal"); k.lathe([(0, 0), (.052, .004), (.066, .020), (.068, .024), (.060, .020), (.0, .008)], "#7C4A38", 14, 0, .345, -.220, surf="painted", cap=False, keep=True); k.poly([(-.055, .362, -.262), (.055, .362, -.262), (.045, .425, -.292), (-.045, .425, -.292)], [(0, 0), (.1, 0), (.1, .06), (0, .06)], "#7C4A38", "painted", (0, .3, 1), two=True)
        k.tube([(0, .150, -.27), (0, .135, -.40)], .014, dark, 6, "metal", keep=True); k.tube([(.08, .24, .03), (.09, .31, .0)], .005, IRON, 5) if k.near else None
def hatch(k, x, y, w, h, color, hay=True, ry=1.9, leaves=(1, 1)):
    """An open loft hatch with its two leaves folded back; hay lies in it. For boarding(wins=...)."""
    H = dict(x=x, y=y, w=w, h=h, depth=.13 if not k.far else 0, arch=0)
    def make(k):
        d = -.13 if not k.far else .02; X = w / 2; k.poly([(x - X, y, d), (x + X, y, d), (x + X, y + h, d), (x - X, y + h, d)], [(0, 0), (.3, 0), (.3, .3), (0, .3)], "#2B221B", "timber", (0, 0, 1), ao=.45)
        if hay:
            n = 6 if k.near else 3; r = random.Random(4); T_ = [(x - X + w * i / n, y + h * (.30 + .34 * math.sin(PI * (i + .4) / n) + r.uniform(-.05, .05))) for i in range(n + 1)]
            for (a, ya), (b, yb) in zip(T_, T_[1:]): k.poly([(a, y, .012 if not k.far else .03), (b, y, .012 if not k.far else .03), (b, yb, d + .035), (a, ya, d + .035)], [(a, 0), (b, 0), (b, .2), (a, .2)], HAY, "straw", (0, .55, .8), ao=[.95, .95, .6, .6])
        for s, on in zip((-1, 1), leaves):
            if not on: continue
            with k.at(x + s * (X + .004), y - .004, .022, ry=s * (PI - ry)):   # the leaf hangs from its outer edge
                ww = X; k._flat(-s * ww / 2, h / 2, ww, h, .008, color, "planks", 0, 0, True) if k.far else None
                if not k.far:
                    slab(k, ww, h + .006, .013, color, -s * ww / 2, 0, 0, "planks", b=0, vert=True, keep=True); [k.box(ww * .9, .026, .009, color + "*.85", -s * ww / 2, h * q, -.011, b=0, surf="timber") for q in (.14, .74)]
    H["make"] = make; return H
def nest(k, x, y, z, r=.15, seed=2):
    """A stork's nest on an old wheel (the bird is an animal: place "tier")."""
    if k.far: k.lathe([(r * .60, .0), (r * 1.0, .062), (0, .070)], "#7A664E", 14, x, y, z, surf="straw", keep=True, cap=False); k.anchor("tier", x, y + .07, z, 0, name="storch"); return
    k.lathe([(r * .72, -.012), (r * .80, .0), (r * .80, .012)], "#6E5A46", 14, x, y, z, surf="timber", keep=True); q = random.Random(seed); n = (52, 12, 0)[k.lod]; k.lathe([(r * .55, .0), (r * .95, .030), (r * 1.0, .062), (r * .84, .088), (r * .55, .062), (0, .050)], "#7A664E", 12, x, y, z, surf="straw", rough=.10, keep=True, cap=False)
    for i in range(n): a, t = q.uniform(0, 6.28), q.uniform(.014, .092); d = a + PI / 2 + q.uniform(-.5, .5); l = q.uniform(.05, .10); c = (x + math.sin(a) * r * (.98 - abs(t - .05) * 1.6), y + t, z + math.cos(a) * r * (.98 - abs(t - .05) * 1.6)); e = (math.sin(d) * l, q.uniform(-.018, .026), math.cos(d) * l); k.bar(sub(c, e), add(c, e), .0062, .0062, tone("#7C6850", q, .7, 1.25), "timber", (0, 1, 0), 0, 0, 9, "", False, True)
    k.anchor("tier", x, y + .07, z, 0, name="storch")
def mesh_fence(k, a, b, h=.60, y=.03, posts=2, color=OAK2, top=True, seed=1, pic="wire"):
    """Wire netting between thin posts, from a to b (x, z)."""
    L = math.dist(a, b); ry = -math.atan2(b[1] - a[1], b[0] - a[0]); r = random.Random(seed)
    with k.at(a[0], 0, a[1], ry=ry):
        k.block(0, L, -.02, .02); n = max(1, posts - 1); m = max(1, round(L / (.20, .30, .6)[k.lod])); v = (3, 2, 1)[k.lod]
        for i in range(m):
            for j in range(v): k.pic(L * (i + .5) / m, y + (h - y) * j / v, L / m, (h - y) / v, pic, .0, "#8D918C", "cut", (0, 0, 1, 1), two=True, n=(0, 0, 1))
        for i in range(posts): xx = L * i / n; k.tube([(xx, -.02, 0), (xx + r.uniform(-.008, .008), h * r.uniform(1.0, 1.05), r.uniform(-.008, .008))], [.0165, .0145], tone(color, r, .85, 1.1), 7, "timber", keep=True)
        if top: lite(k, (-.02, h - .010, .0), (L + .02, h - .004 + r.uniform(-.008, .008), .0), .022, .022, color, up=(0, 1, 0), keep=True)
def eggs(k, x, y, z, n=6, r=.0155, seed=1, w=.10, d=.08):
    q = random.Random(seed)
    for i in range(n if k.near else 0): k.ball(r, ("#E8D3B4", "#D9B48C", "#F0E6D4")[i % 3], x + (i % 3 - 1) * w * .32 + q.uniform(-.004, .004), y + r * .8, z + (i // 3 - .5) * d * .55, sy=1.25 if q.random() < .3 else .9, seg=7, surf="painted")
def feeder(k, x, z, s=1):
    """A tin hopper with grain, and beside it a drinking bell."""
    k.lathe([(.075 * s, 0), (.085 * s, .022 * s), (.078 * s, .022 * s), (.046 * s, .010 * s), (.046 * s, .115 * s), (.060 * s, .120 * s), (.0, .160 * s)], "#A9AEAA", 13, x, .006, z, surf="metal", cap=False, keep=not k.far); k.lathe([(.047 * s, .018 * s), (.076 * s, .016 * s)], "#E9C878*1.1", 11, x, .006, z, surf="soil", cap=False) if k.near else None
def straws(k, x, z, r, n, seed=1, y=.012):
    """Loose straw on the ground."""
    q = random.Random(seed)
    for i in range(n if k.near else 0):
        a, t, b, l = q.uniform(0, 6.28), q.random() ** .5 * r, q.uniform(0, 6.28), q.uniform(.025, .06); p = (x + math.sin(a) * t, y + q.uniform(0, .006), z + math.cos(a) * t); d = (math.sin(b) * l, 0, math.cos(b) * l); s = (math.cos(b) * .0032, 0, -math.sin(b) * .0032); k.poly([sub(p, s), add(p, s), add(add(p, d), s), sub(add(p, d), s)], [(0, 0), (.012, 0), (.012, .1), (0, .1)], "#E8D9AE*1.2", "straw", (0, 1, 0))
def cheese(k, x, y, z, r=.055, h=.032, color="#D9A94E", cut=False, ry=0):
    """A wheel of cheese; cut: a wedge is missing."""
    with k.at(x, y, z, ry=ry):
        if not cut or not k.near: k.lathe([(r * .94, 0), (r, h * .2), (r, h * .8), (r * .94, h)] if k.near else [(r, 0), (r * .98, h)], color, 14, surf="plaster", keep=not k.far); return
        n = 11; A = [.45 + (2 * PI - .9) * i / n for i in range(n + 1)]; P = lambda a, yy: (math.sin(a) * r, yy, math.cos(a) * r)
        for a, b in zip(A, A[1:]): k.poly([P(a, 0), P(b, 0), P(b, h), P(a, h)], [(a * .1, 0), (b * .1, 0), (b * .1, .03), (a * .1, .03)], color, "plaster", [(math.sin(a), 0, math.cos(a)), (math.sin(b), 0, math.cos(b)), (math.sin(b), 0, math.cos(b)), (math.sin(a), 0, math.cos(a))]); k.poly([(0, h, 0), P(a, h), P(b, h)], [(0, 0), (.1, 0), (.1, .05)], color, "plaster", (0, 1, 0))
        for a in (A[0], A[-1]): k.poly([(0, 0, 0), P(a, 0), P(a, h), (0, h, 0)], [(0, 0), (.1, 0), (.1, .05), (0, .05)], "#F0D68C", "plaster", None, two=True)
def salvia(k, spots, names=("daisy", "poppy"), h=.13, n=2):
    """Flowers in the grass."""
    for i, (x, z) in enumerate(spots): k.plant(names[i % len(names)], x, 0, z, h * 1.1, h, n=n) if not k.far else None
def signpost(k, name, x, z, w=.44, y=.40, ry=0, wood=OAK2):
    """A name board between two posts."""
    with k.at(x, 0, z, ry=ry):
        h = w / 4
        for s in (-1, 1): k.box(.034, y + h + .05, .034, wood, s * (w / 2 + .012), 0, 0, b=.004 if k.near else 0, surf="timber", vert=True, wob=.002, keep=True)
        plank_board(k, name, 0, y + h / 2, w - .012, .004, .016); k.block(-w / 2 - .03, w / 2 + .03, -.03, .03)
def fruits(k, crown, color, r=.024, n=14, seed=1, sy=.94, pairs=False):
    """Fruit in a crown (from treelet): mostly low and on the outside. pairs: cherries, two on their stalks."""
    if k.far: return
    q = random.Random(seed)
    for i in range(n if k.near else n // 3):
        e, R = crown[1 + i % (len(crown) - 1)]; a, v = q.uniform(0, 6.28), q.uniform(-.75, .35); s = math.sqrt(1 - v * v); p = add(e, (math.sin(a) * s * R * 1.12, v * R * .98, math.cos(a) * s * R * 1.12)); g = r * q.uniform(.88, 1.1) * (1 if k.near else 1.5)
        if pairs and k.near:
            for o in (-1, 1): b = add(p, (o * r * .95, -.052 + .006 * o, 0)); k.ball(g, tone(color, q, .8, 1.15), *b, seg=5, keep=True); k.tube([p, b], .0022, "#6D7F45", 3, keep=True)
        else:
            with k.having(finish="satin", moss=0, dirt=0): k.ball(g, tone(color, q, .82, 1.14), *p, sy=sy, seg=8, surf="plaster", keep=True)
def windfall(k, pts, color, r=.022, seed=1):
    q = random.Random(seed); [k.ball(r * q.uniform(.85, 1.1), tone(color, q, .75, 1.1), x, r * .75, z, sy=.92, seg=8, surf="plaster") for x, z in pts] if k.near else None
def beehive(k, x, z, ry=0, color="#7FA0A0", boxes=2, stand_=True):
    """A bee hive: wooden boxes with grips, a landing board and a tin lid."""
    with k.at(x, 0, z, ry=ry):
        w, d, h = .20, .19, .105; y = .085; k.block(-.12, .12, -.12, .14); [k.box(.030, y, .19, OAK2, s * .075, 0, 0, b=0, surf="timber", hide="-y", keep=not k.far) for s in (-1, 1)] if stand_ else None
        if k.far: k.box(w, h * boxes, d, color, 0, y, 0, b=0, surf="painted", hide="-y", keep=True); k.box(w + .025, .024, d + .025, "#9AA0A0", 0, y + h * boxes, 0, b=0, surf="metal", keep=True); return
        for i in range(boxes): slab(k, w, h - .004, d, color if i % 2 == 0 else "#D9CFB4", 0, y + h * i, 0, "painted", keep=True); k.box(.070, .014, .012, OAK2, 0, y + h * i + h * .62, d / 2 + .004, b=0, surf="timber") if k.near else None
        slab(k, w - .03, .012, .06, "#A58B68", 0, y - .006, d / 2 + .02, "timber"); k.box(w * .5, .012, .004, "#1F1916", 0, y + .010, d / 2 + .001, b=0, surf="timber") if not k.far else None; slab(k, w + .025, .024, d + .025, "#9AA0A0", 0, y + h * boxes, 0, "metal", keep=True); k.rock(.03, y + h * boxes + .022, .01, .07, .035, .055, seed=int(x * 50), sub_=3) if k.near else None
def spinningwheel(k, x, z, ry=0, color="#8A5E3E"):
    """A spinning wheel: a bench on three legs, the wheel, the flyer, wool on the distaff."""
    if k.far: return
    with k.at(x, 0, z, ry=ry):
        k.block(-.14, .12, -.05, .05); k.bar((-.13, .115, 0), (.12, .165, 0), .055, .022, color, "timber", (0, 1, 0), 0, 0, 9, "", "flat", True)
        for p, q in (((-.11, .115, .0), (-.135, 0, .05)), ((-.11, .115, 0), (-.135, 0, -.05)), ((.10, .155, 0), (.125, 0, 0))): k.tube([p, q], [.010, .007], color, 6, "timber", keep=True)
        for s in (-1, 1): k.tube([(.055, .155, s * .024), (.055, .262, s * .024)], .0075, color, 6, "timber", keep=True)
        k.pic(.055, .262 - .088, .176, .176, "wheel", 0, color, "cut", two=True, n=(0, 0, 1)); m = 16 if k.near else 9; k.tube([(.055 + math.cos(2 * PI * i / m) * .088, .262 + math.sin(2 * PI * i / m) * .088, 0) for i in range(m + 1)], .0085, color, 5, "timber", keep=True); k.tube([(.055, .262, -.034), (.055, .262, .034)], .009, color, 6, "timber")
        for zz in (-.022, .022): k.tube([(-.095, .125, zz), (-.095, .215, zz)], .006, color, 5, "timber")
        k.tube([(-.095, .205, -.030), (-.095, .205, .046)], .005, IRON, 5); k.lathe([(.016, -.018), (.022, -.006), (.022, .010), (.014, .020)], "#E7DEC8", 9, -.095, .205, 0, surf="plaster") if k.near else None; k.tube([(-.12, .12, -.02), (-.125, .33, -.03)], .005, color, 5, "timber"); k.ball(.032, "#EFE8D8", -.125, .33, -.03, sy=1.5, seg=8, surf="plaster", rough=.12)
def skein(k, x, y, z, color, h=.14, w=.030):
    """A hank of dyed yarn over a pole, twisted a little."""
    if k.far: return
    k.lathe([(.006, 0), (w * .55, .010), (w * .60, h * .45), (w * .36, h * .88), (.004, h)], color, 9, x, y - h, z, surf="straw", sz=.55, keep=True, rough=.05)
def woolsack(k, x, z, ry=0, h=.24, r=.085, seed=1):
    """An open sack full of fleece."""
    sack(k, x, z, h, r, ry, None, "#B9A078", seed)
    if k.far: return
    q = random.Random(seed); [k.ball(r * q.uniform(.40, .56), tone("#EDE6D6", q, .92, 1.04), x + math.sin(i * 2.4) * r * .42 * (i > 0), h * (.94 + .06 * (i == 0)), z + math.cos(i * 2.4) * r * .38 * (i > 0), sy=.8, seg=7, surf="plaster", rough=.16, seed=i) for i in range(6 if k.near else 1)]
def shroom(k, x, z, s=1, color="#8E5B3A", y=0, dots=False):
    if k.far: return
    k.lathe([(.011 * s, 0), (.013 * s, .010 * s), (.009 * s, .034 * s)], "#E8DFCC", 7, x, y, z, surf="plaster", cap=False); k.lathe([(.010 * s, .030 * s), (.029 * s, .032 * s), (.027 * s, .044 * s), (.014 * s, .056 * s), (0, .059 * s)], color, 9, x, y, z, surf="plaster", cap=False)
def firlet(k, x, z, H=.9, R=.24, seed=1, tiers=9):
    """A young fir (100 to 250 triangles)."""
    q = random.Random(seed); n = (round(tiers * 1.4), round(tiers * .9), 4)[k.lod]; k.tube([(x, -.02, z), (x + q.uniform(-.01, .01), H * .92, z)], [.018, .004], "#FFFFFF", 6, "bark", keep=not k.far); k.block(x - .03, x + .03, z - .03, z + .03)
    for i in range(n):
        f = i / (n - 1) if n > 1 else 0; y = H * (.11 + .77 * f); l = R * (1 - f * .80) * (1.12, 1.30, 1.5)[k.lod]; m = max(3, round((7 - 3 * f) * (1, .70, .6)[k.lod])); a0 = q.uniform(0, 6)
        for j in range(m): a = a0 + 2 * PI * j / m + q.uniform(-.2, .2); b = q.uniform(-.20, .02) + .35 * f; k.spray((x, y + q.uniform(-.02, .02), z), (math.sin(a), b, math.cos(a)), l * q.uniform(.86, 1.12), "fir", q.uniform(-.35, .35), .20, .95, (x, y - .05, z), (.38, 1), f"leaf*{round(q.uniform(.72, 1.0), 2)}", (.05, .4), soft=.5)
    for a in (0, 2.1, 4.2): k.spray((x, H * .82, z), (math.sin(a) * .16, 1, math.cos(a) * .16), H * .19, "fir", a, .05, .34, (x, H * .7, z), (.55, .95), "leaf*.80", (.3, .6), segs=1)
def logs(k, x0, x1, y0, y1, holes=(), color="#8D6A4A", r=.037, over=.062, seed=1, lim=None):
    """A wall of round logs in the frame of a wall; their ends cross the ends of the next wall. lim(y): how far they may stick out at this height (under a sloping roof)."""
    holes = [h for h in holes if h]; q = random.Random(seed); th = math.radians(62); st = 2 * r * math.sin(th); n = max(1, round((y1 - y0) / st)); st = (y1 - y0) / n; r = st / 2 / math.sin(th); base = r * math.cos(th); S = LAYERS["timber"]["size"]; m = (3, 1, 1)[k.lod]
    if k.far: k.wall(x0, x1, y0, y1, color, [h for h in holes], surf="planks", corners=0, ground=False); return
    C = lambda i: {v for h in holes if h["y"] < y0 + st * (i + .5) < h["y"] + h["h"] for v in (h["x"] - h["w"] / 2, h["x"] + h["w"] / 2)}
    for i in range(n):
        ya, yb = y0 + st * i, y0 + st * (i + 1); ym = (ya + yb) / 2; more = C(i - 1) | C(i + 1); cuts = sorted((h["x"] - h["w"] / 2, h["x"] + h["w"] / 2) for h in holes if h["y"] < ym < h["y"] + h["h"]); e = [x0] + [v for c in cuts for v in c] + [x1]; c = tone(color, q, .80, 1.12); o = q.random() * 9
        for a, b in [s for A, B in zip(e[::2], e[1::2]) for v in ([A] + sorted(x for x in more if A + .004 < x < B - .004) + [B],) for s in zip(v, v[1:])]:      # split where the neighbours are cut: no slits where the wall bends
            if b - a < .004: continue
            for j in range(m):
                tg = th + .10 * (m > 1); t0, t1 = -tg + 2 * tg * j / m, -tg + 2 * tg * (j + 1) / m; P = lambda x, t: (x, ym + math.sin(t) * r, math.cos(t) * r - base) if m > 1 else (x, ym + math.sin(t) * r, r * .35); N = lambda t: (0, math.sin(t), math.cos(t)); u = lambda x, t: (x / S + o, t * r / S + o); k.poly([P(a, t0), P(b, t0), P(b, t1), P(a, t1)], [u(a, t0), u(b, t0), u(b, t1), u(a, t1)], c, "timber", [N(t0), N(t0), N(t1), N(t1)], ao=[.55, .55, 1, 1] if False else None)
        if over:
            for s, x in ((-1, x0), (1, x1)):
                l = over * q.uniform(.85, 1.15); yy = ym; l = min(l, lim(yy + r)) if lim else l
                if l < .012 or not k.near and i % 2: continue
                k.tube([(x - s * .02, yy, -base), (x + s * l, yy, -base)], r * .93, c, 7, "timber", keep=True); k.poly([(x + s * (l + .001), yy + math.sin(2 * PI * j / 7) * r * .9, -base + math.cos(2 * PI * j / 7) * r * .9) for j in range(7)], [(math.sin(j) * .05, math.cos(j) * .02) for j in range(7)], "#C7A57C", "timber", (s, 0, 0))
    for H in holes:
        xa, xb, ya, yb, d = H["x"] - H["w"] / 2, H["x"] + H["w"] / 2, H["y"], H["y"] + H["h"], -H["depth"] - .012; f1 = r - base + .006
        for f, nn in (([(xa, ya, f1), (xa, ya, d), (xa, yb, d), (xa, yb, f1)], (1, 0, 0)), ([(xb, ya, d), (xb, ya, f1), (xb, yb, f1), (xb, yb, d)], (-1, 0, 0)), ([(xa, yb, d), (xb, yb, d), (xb, yb, f1), (xa, yb, f1)], (0, -1, 0)), ([(xa, ya, f1), (xb, ya, f1), (xb, ya, d), (xa, ya, d)], (0, 1, 0))): k.poly(f, [(0, 0), (.1, 0), (.1, .3), (0, .3)], color + "*.8", "timber", nn, ao=.65)
        k.poly([(xa - .05, yb - .004, -.005), (xb + .05, yb - .004, -.005), (xb + .05, min(y1, yb + st * 1.3), -.005), (xa - .05, min(y1, yb + st * 1.3), -.005)], [(0, 0), (.3, 0), (.3, .1), (0, .1)], "#3B2A1E", "timber", (0, 0, 1))      # behind the joint over an opening
        H["make"](k)
def birdhouse(k, x, y, z, ry=0, s=1, wall="#9A7A58", roof="#7A4B3D", rx=0):
    """A nest box with a round hole and a perch."""
    if k.far:
        if y > .5: k.box(.10 * s, .13 * s, .09 * s, wall, x, y, z, b=0, surf="timber", ry=ry, hide="-y", keep=True)      # only those on the pole
        return
    with k.at(x, y, z, ry=ry, s=s, rx=rx):
        w, h, d = .085, .100, .080; pts = [(-w / 2, 0), (w / 2, 0), (w / 2, h), (0, h + .036), (-w / 2, h)]; k.poly([(a, b, d / 2) for a, b in pts], [(b / .8, a / .8) for a, b in pts], wall, "timber", (0, 0, 1)); k.poly([(a, b, -d / 2) for a, b in pts], [(b / .8, a / .8) for a, b in pts], wall, "timber", (0, 0, -1)); [k.poly([(g * w / 2, 0, d / 2), (g * w / 2, 0, -d / 2), (g * w / 2, h, -d / 2), (g * w / 2, h, d / 2)], [(0, 0), (.1, 0), (.1, .1), (0, .1)], wall, "timber", (g, 0, 0)) for g in (-1, 1)]
        for g in (-1, 1): n = norm((.036 * g, w / 2, 0)); k.bar((g * (w / 2 + .018), h - .012, 0), (0, h + .040, 0), d + .035, .010, roof, "timber", n, 0, 0, 9, "", "flat", True)
        k.poly([(math.cos(2 * PI * i / 9) * .0155, h * .64 + math.sin(2 * PI * i / 9) * .0155, d / 2 + .0015) for i in range(9)], [(0, 0)] * 9, "#17120F", "painted", (0, 0, 1), ao=.5) if False else k.poly([(math.cos(2 * PI * i / 9) * .0155, h * .64 + math.sin(2 * PI * i / 9) * .0155, d / 2 + .0015) for i in range(9)], [(math.cos(2 * PI * i / 9) * .02, math.sin(2 * PI * i / 9) * .02) for i in range(9)], "#17120F", "painted", (0, 0, 1), ao=.5); k.tube([(0, h * .36, d / 2), (0, h * .36, d / 2 + .026)], .0032, OAK2, 4, "timber")

# ---------- the windmill ----------
TAN8, SEC8 = math.tan(PI / 8), 1 / math.cos(PI / 8)     # an eight-sided tower: half a side, and the corner, as parts of the distance of its sides
@contextmanager
def side8(k, i, a):
    """Side i of an eight-sided tower (0 front, 2 right, 4 back, 6 left), a from its middle: x along the side, y up, z outwards."""
    with k.at(ry=i * PI / 4):
        with k.at(0, 0, a): yield
@contextmanager
def ray8(k, i):
    """Turned to corner i (or i.5: a side) of the tower; z points outwards from the middle."""
    with k.at(ry=(i + .5) * PI / 4): yield
def standing(k, x, y, w, h, z, look="win:4", kind="win", color="#E4DAC4", wood=OAK, roof="roof", back=.06):
    """A window or a door in a wall that leans back: an upright wooden case with a little roof of its own. z: the front of the wall at y."""
    zf = z + .046; t = .024; H = dict(x=x, y=y, w=w - 2 * t, h=h - t, depth=0, arch=0)
    if k.far: k.pane(H, look, z + .055) if kind == "win" else k._flat(x, y + h / 2, w, h, z + .04, color, "planks", 0, 0, True); return
    deep = zf + back
    for s in (-1, 1): k.bar((x + s * (w / 2 - t / 2), y, zf - deep / 2), (x + s * (w / 2 - t / 2), y + h, zf - deep / 2), t, deep, wood if kind == "door" else color, "timber" if kind == "door" else "painted", (0, 0, 1), 0, 0, 9, "-z", False, True)
    slab(k, w + .07, .022, .060, "#CFC4AE", x, y - .022, zf - .014, "timber", keep=True)
    if kind == "win":
        k.pane(H, look, zf - .030); bar = lambda p, q, a, c: k.bar((*p, zf - .022), (*q, zf - .022), a, .014, c, "painted", (0, 0, 1), 0, 0, 9, "-z", False, True); bar((x, y), (x, y + h - t), .012, color); bar((x - w / 2 + t, y + h * .60), (x + w / 2 - t, y + h * .60), .010, color); bar((x - w / 2 + t, y + .008), (x + w / 2 - t, y + .008), .016, color)
    else:
        n = 5 if k.near else 1; ww = (w - 2 * t) / n
        for i in range(n): k.bar((x - w / 2 + t + ww * (i + .5), y, zf - .030), (x - w / 2 + t + ww * (i + .5), y + h - t, zf - .030), ww - .004, .014, tone(color, k.R, .88, 1.08), "timber", (0, 0, 1), 0, 0, 9, "-z", False, True)
        if k.near: [k.box(w * .62, .014, .008, IRON, x - w * .08, y + h * q, zf - .020, b=0) for q in (.16, .76)]; k.ball(.010, IRON, x + w * .28, y + h * .46, zf - .008, seg=6)
    # the little roof: two layers of boards
    for q, (o, th) in enumerate(((.034, .014), (.016, .012)) if k.near else ((.03, .02),)): k.bar((x - w / 2 - o, y + h + .008 + .012 * q, zf - .010 - .012 * q), (x + w / 2 + o, y + h + .008 + .012 * q, zf - .010 - .012 * q), .085 - .02 * q, th, roof, "shingle", norm((0, 1, .38)), 0, 0, 9, "", "flat", True)
def tapered(k, y0, y1, a0, a1, color, corner="#D8CDB6"):
    """The shingled upper part of the tower: eight leaning sides with real shingles and boards over the corners."""
    for i in range(8):
        with k.at(ry=i * PI / 4): k.slope((-a0 * TAN8, y0, a0), (a0 * TAN8, y0, a0), (a1 * TAN8, y1, a1), (-a1 * TAN8, y1, a1), color, .010, "shingle", .009, hidden_under=True, edge=False)
        with ray8(k, i): k.bar((0, y0 - .01, a0 * SEC8 + .004), (0, y1, a1 * SEC8 + .004), .050, .026, corner, "timber", (0, 0, 1), .004 if k.near else 0, 0, 9, "-z", False, True)
def millcap(k, y, L, w0, h0, color, trim="#E2D8C4", green="door"):
    """The cap like an upturned boat, shingled row by row; it stands on a round curb and can turn."""
    W = lambda z: w0 * (1 - .20 * (z / L) ** 2 - (.05 if z < 0 else 0) * abs(z / L)); Hh = lambda z: h0 * (1 + .07 * z / L + .10 * (z / L) ** 2); E = .74
    def P(s, z, o=0):
        a = max(0., 1 - s); p = (W(z) * (a ** E if a else 0), y + Hh(z) * s, z)
        if not o: return p
        e = .004; b = max(e, a); t = norm((-W(z) * E * b ** (E - 1), Hh(z), 0)); return (p[0] + t[1] * o, p[1] - t[0] * o, z)
    N = lambda s, z: (lambda t: (t[1], -t[0], -.25 * z / L * .2))(norm((-W(z) * E * max(.02, 1 - s) ** (E - 1), Hh(z), 0)))
    rows, cols = (9, 9) if k.near else (3, 2) if k.lod == 1 else (2, 1); r = random.Random(5)
    for sg in (1, -1):
        m = lambda p: (p[0] * sg, p[1], p[2])
        if k.near:   # dark boards under the shingles
            for i in range(6): q = [P(i / 6, L, -.006), P(i / 6, -L, -.006), P((i + 1) / 6, -L, -.006), P((i + 1) / 6, L, -.006)]; k.poly([m(p) for p in q], [(0, 0), (.3, 0), (.3, .3), (0, .3)], "#2A2320", "planks", (sg * .7, .7, 0))
        for i in range(rows):
            s0, s1 = i / rows, (i + 1) / rows; v0 = -(rows - i) / 10 * (1 if k.near else 3)
            for j in range(-1 if k.near and i % 2 else 0, cols):
                za, zb = L * 1.02 - 2 * L * 1.02 * (j + (.5 if k.near and i % 2 else 0)) / cols, L * 1.02 - 2 * L * 1.02 * (j + 1 + (.5 if k.near and i % 2 else 0)) / cols; za, zb = min(za, L * 1.02), max(zb, -L * 1.02)
                if za - zb < .01: continue
                l0 = .012 + r.uniform(-.004, .005) if k.near else .006; tl = r.uniform(-.004, .004) if k.near else 0; dn = r.uniform(-.012, .012) if k.near else 0; hi = min(1, s1 + (.02 if k.near and i < rows - 1 else 0)); a, b, c, d = P(max(-.02, s0 + dn - (.06 if i == 0 else 0)), za, l0 + tl), P(max(-.02, s0 + dn - (.06 if i == 0 else 0)), zb, l0 - tl), P(hi, zb, .001), P(hi, za, .001); o = round((i % 2) * .5 + 3, 2); u = lambda z: -z + o; vh = .1 * (1.1 if k.near else 3)
                k.poly([m(a), m(b), m(c), m(d)], [(u(za), v0), (u(zb), v0), (u(zb), v0 + vh), (u(za), v0 + vh)], color, "shingle", [m(N(s0, za)), m(N(s0, zb)), m(N(s1, zb)), m(N(s1, za))], wear=[.5, .5, 0, 0])
                if k.near: e0, e1 = P(max(-.02, s0 + dn - (.06 if i == 0 else 0)), za, -.002), P(max(-.02, s0 + dn - (.06 if i == 0 else 0)), zb, -.002); k.poly([m(e0), m(e1), m(b), m(a)], [(u(za), v0 + .01), (u(zb), v0 + .01), (u(zb), v0), (u(za), v0)], color, "shingle", (sg * .4, -1, 0), wear=.4)
    k.poly([(W(L), y, L), (W(0), y, 0), (W(-L), y, -L), (-W(-L), y, -L), (-W(0), y, 0), (-W(L), y, L)], [(0, 0), (.5, 0), (1, 0), (1, 1), (.5, 1), (0, 1)], OLDWOOD, "planks", (0, -1, 0), ao=.4)
    k.ridgetiles((0, y + Hh(L) - .010, L * 1.03), (0, y + Hh(0) - .010, 0), color, .030, "shingle"); k.ridgetiles((0, y + Hh(0) - .010, 0), (0, y + Hh(-L) - .010, -L * 1.03), color, .030, "shingle")
    for f in (1, -1):   # both ends: upright boards with a cut board along the edge
        with k.at(ry=0 if f > 0 else PI):
            zz = L - .035; w, h = W(f * zz), Hh(f * zz); top = lambda x: y + h * (1 - min(1, abs(x) / w) ** (1 / E)) - .004
            if not k.far:
                with k.at(0, 0, zz): boarding(k, -w, w, y - .004, top, trim if f > 0 else "#9A8B74", (), .068, (0,), .008, 4 + f, (.86, 1.06))
            else: k.poly([(-w, y, zz), (w, y, zz), (w * .6, y + h * .5, zz), (0, y + h, zz), (-w * .6, y + h * .5, zz)], [(0, 0), (1, 0), (.8, .5), (.5, 1), (.2, .5)], trim, "timber", (0, 0, 1))
    for f in (1, -1):
        if k.far: continue
        with k.at(0, 0, 0, ry=0 if f > 0 else PI):
            zz = L + .004; w, h = W(f * L), Hh(f * L); n = 7 if k.near else 4
            for s in (-1, 1):
                Q = [(s * w * (1 - i / n) ** E * .985, y + h * i / n * .985, zz) for i in range(n + 1)]
                for a, b in zip(Q, Q[1:]): u = norm(sub(b, a)); k.bar(sub(a, mul(u, .008)), add(b, mul(u, .008)), .044, .020, green if f > 0 else "#7E7060", "painted", (0, 0, 1), 0, 0, 9, "", False, True)
def milltop(k):
    return
def sail(k, R=1.10, w=.215, seed=1, cloth="#DCD0B6", wood="#6E5846"):
    """One sail, pointing up: the stock, a twisted lattice on its trailing side, a wind board on the other, canvas over the outer part."""
    r = random.Random(seed); tw = lambda q: .40 - .30 * (q - .2) / .9; B = lambda q, s, o=0: (s * math.cos(tw(q)), q, -s * math.sin(tw(q)) + o); r0, r1 = .23, R - .012
    k.bar((0, -.02, 0), (0, R, 0), .046, .050, wood, "timber", (0, 0, 1), .005 if k.near else 0, 0, .4, "", "flat" if k.near else True, True, .55)
    if not k.far:
        n = 12 if k.near else 5
        for i in range(n + 1): q = r0 + (r1 - r0) * i / n; k.bar(B(q, .0), B(q, w), .013 if k.near else .018, .010, tone(wood, r, .95, 1.2), "timber", (0, 0, 1), 0, 0, 9, "", False, True)
        for s in (w * .36, w * .70, w - .004) if k.near else (w * .5, w - .004,): m = (r0 + r1) / 2; [k.bar(B(a, s, -.004), B(b, s, -.004), .013, .009, wood, "timber", (0, 0, 1), 0, 0, 9, "", False, True) for a, b in (((r0 - .008, m), (m, r1 + .008)) if k.near else ((r0, r1),))]
    n = (6, 3, 1)[k.lod]
    for i in range(n):   # the wind board
        a, b = r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n; q = [B(a, -.082, .010), B(a, -.014, .012), B(b, -.014, .012), B(b, -.082, .010)]; k.poly(q, [(a / .8, 0), (a / .8, .083), (b / .8, .083), (b / .8, 0)], "#BDAE94", "planks", None, two=True)
    n, m = ((9, 3), (3, 1), (1, 1))[k.lod]; c0 = .47; f = r.uniform(.93, 1.05); C = f"{cloth}*{round(f, 2)}"
    def cl(i, j, o=0): q, s = c0 + (r1 - c0 - .008) * i / n, .016 + (w - .022) * j / m; return B(q, s, .012 + o + (.011 * math.sin(PI * j / m) * (.75 + .25 * math.cos(i * PI)) + .003 * math.sin(i * 2.3 + j + seed) if k.near else .004))
    X = [(1, 0), (1, 1), (0, 1), (0, 0)]
    for i in range(n):
        for j in range(m): q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; k.poly([cl(*e) for e in q], [(e[1] * .1 + seed, e[0] * .1) for e in q], C, "plaster"); k.poly([cl(*e, -.002) for e in q[::-1]], [(e[1] * .1, e[0] * .1) for e in q], C + "" if False else f"{cloth}*{round(f * .92, 2)}", "plaster")
    if k.near:   # the furled part of the canvas, tied to the bars
        k.tube([B(c0 - .004 + .006 * math.sin(i * 2), .006 + (w - .010) * i / 5, .020) for i in range(6)], [.013, .019, .021, .019, .021, .012], f"{cloth}*{round(f * .97, 2)}", 7, "plaster", keep=True); [k.tube([B(c0 - .030, s, .006), B(c0 - .008, s, .044), B(c0 + .022, s, .010)], .0035, "#8C7650", 4, "straw", keep=True) for s in (w * .22, w * .62)]
        k.poly([cl(2.2, .8, .002), cl(2.2, 1.7, .002), cl(3.4, 1.7, .002), cl(3.4, .8, .002)], [(0, 0), (.06, 0), (.06, .06), (0, .06)], f"{cloth}*.86", "plaster") if seed == 2 else None      # mended once
def millstone(k, x, y, z, r=.17, t=.055, ry=0, lean=.3, lying=False):
    """An old millstone with its hole and furrows."""
    with k.at(x, y, z, ry=ry):
        with (k.at(0, 0, 0) if lying else k.at(0, r * math.cos(lean), 0, rx=PI / 2 - lean)):
            k.lathe([(r * .22, 0), (r * .97, 0), (r, .007), (r, t - .008), (r * .96, t), (r * .22, t), (r * .22, 0)] if not k.far else [(r, 0), (r, t), (r * .1, t)], "#F3EEE2", 20, 0, 0, 0, "ashlar", cap=False, keep=True, rough=.02)
            if k.far: return
            k.disc(r * .22, "#3A342C", 0, t * .5, 0, 9, surf="soil", up=1)
            if k.near:
                for i in range(10): a = 2 * PI * i / 10; b = a + .42; p, q = (math.sin(a) * r * .28, t + .0012, math.cos(a) * r * .28), (math.sin(b) * r * .92, t + .0012, math.cos(b) * r * .92); s = mul(norm(cross(sub(q, p), (0, 1, 0))), .0045); k.poly([sub(p, s), sub(q, s), add(q, s), add(p, s)], [(0, 0), (.2, 0), (.2, .01), (0, .01)], "#8A8072", "ashlar", (0, 1, 0), ao=.55)

@asset("muehle", 2, 2, "farm", seed=19, colors=dict(wall="#E9DFC9", roof="#71483B", door="#4C6A58"))
def muehle(k):
    """A gallery windmill: an eight-sided plastered foot, a shingled tower, a cap that turns, four sails with canvas. Level 2: the store with
    the oil press on its right side. Level 3: the fan wheel that turns the cap into the wind by itself, a sales hatch, a hand cart."""
    calm(k); A, H1, G, A0, A1, H2 = .56, 1.05, .80, .478, .325, 2.28; w = 2 * A * TAN8; HUB = 2.52; ZS = .605
    k.block(-.58, .58, -.25, .25); k.block(-.25, .25, -.58, .58); k.block(-.42, .42, -.42, .42)
    # ---- the foot
    door = k.door(0, .075, .30, .74, "door", arch=.09, trim=SAND, frame=OAK, step=2, lamp=False, kind="board", tw=.038)
    W_ = dict(frame="#EAE3D2", trim=SAND, bars=(2, 1), depth=.05)
    holes = {0: [door], 2: [fen(k, 0, .46, .20, .28, 4, **W_)], 4: [tuer(k, 0, .06, .30, .72, "door", trim=SAND)], 6: [fen(k, 0, .46, .21, .30, 1, box="red", **W_)], 7: [fen(k, 0, .48, .20, .28, 3, **W_)]}
    for i in range(8):
        with side8(k, i, A): wand(k, -w / 2, w / 2, .10, H1 + .032, "wall", holes.get(i, []), ground=False, corners=0, detail=.26)
        with side8(k, i, A + .024):
            X = (A + .024) * TAN8; k.wall(-X, X, 0, .13, BRICK, surf="stonewall", corners=0, detail=.24 if k.near else None)
            if not k.far: k.poly([(-X, .13, 0), (X, .13, 0), (X - .012, .148, -.026), (-X + .012, .148, -.026)], [(0, 0), (.46, 0), (.46, .03), (0, .03)], "#FFFFFF", "stonewall", (0, .8, .5), wear=.7)
        with ray8(k, i):   # dressed stones at the corners
            n = 5 if k.near else 1
            for j in range(n): y0, y1 = .14 + (H1 - .14) * j / n, .14 + (H1 - .14) * (j + 1) / n; ww = .098 if (j + i) % 2 else .074; k.bar((0, y0 + .003, A * SEC8 - .012), (0, y1 - .003, A * SEC8 - .012), ww if k.near else .085, .046, "#FFFFFF" if not k.near else tone("#FFFFFF", k.R, .92, 1.05), "ashlar", (0, 0, 1), .005 if k.near else 0, 0, 9, "-z", "flat" if k.near else False, True)
    with side8(k, 0, A): k.walllamp(-.245 + .02, .70, .8) if False else None
    with side8(k, 1, A): flaked(k, .05, .32, .25, .21, 3); climber(k, [(.16, .12), (.15, .55), (.10, .92)], "ivy", .15, .075, .04, seed=2) if not k.far else None
    with side8(k, 5, A): flaked(k, -.02, .60, .30, .26, 6)
    with side8(k, 7, A): k.walllamp(.165, .74, .85); climber(k, [(-.19, .10), (-.18, .42), (-.17, .60)], "rose", .15, .07, .03, seed=5) if not k.far else None
    # ---- the gallery
    for i in range(16 if not k.far else 0):
        with k.at(ry=i * PI / 8):
            f = SEC8 if i % 2 else 1; None if i % 2 and not k.near else lite(k, (0, H1 + .004, .44 * f), (0, H1 + .004, (G - .015) * f), .036, .046, OAK2, up=(0, 1, 0), hide="+z", keep=True); strut(k, (0, H1 - (.25 if i else .135), A * f + (.010 if not i % 2 else .02) + (.03 if not i else 0)), (0, H1 - .02, (G - .075) * f), .034, .034, OAK2, keep=k.near)
            if k.near and i: k.box(.040, .10, .024, OAK2, 0, H1 - .31, A * f + .014, b=0, surf="timber", vert=True)      # the corbel under it
    for i in range(8):
        with k.at(ry=i * PI / 4):
            a, b = .44, G; y = H1 + .030; S = .8; n = 5 if k.near else 1   # boards of uneven length, laid outwards from the tower
            for j in range(n):
                t0, t1 = -1 + 2 * j / n, -1 + 2 * (j + 1) / n; o = k.R.random() * 5; e = k.R.uniform(.001, .014) if k.near else 0; q = [(t0 * b * TAN8, b + e), (t1 * b * TAN8, b + e), (t1 * a * TAN8, a), (t0 * a * TAN8, a)]; c = tone("#A2937E", k.R, .86, 1.12) if k.near else "#A2937E"
                k.poly([(x, y + .022, z) for x, z in q], [(z / S + o, x / S + o) for x, z in q], c, "timber" if k.near else "planks", (0, 1, 0), wear=[.7, .7, 0, 0]); k.poly([(q[0][0], y - .002, q[0][1]), (q[1][0], y - .002, q[1][1]), (q[1][0], y + .022, q[1][1]), (q[0][0], y + .022, q[0][1])], [(0, 0), (.1, 0), (.1, .03), (0, .03)], c, "timber", (0, 0, 1), wear=.6)
                if k.near: k.poly([(t0 * b * TAN8, y - .002, b - .03), (t1 * b * TAN8, y - .002, b - .03), (q[1][0], y - .002, q[1][1]), (q[0][0], y - .002, q[0][1])], [(0, 0), (.1, 0), (.1, .03), (0, .03)], OLDWOOD, "timber", (0, -1, 0))
            k.poly([(-a * TAN8, y, a), (a * TAN8, y, a), (b * TAN8, y, b - .01), (-b * TAN8, y, b - .01)], [(a / S, 0), (a / S, .4), (b / S, .4), (b / S, 0)], OLDWOOD, "planks", (0, -1, 0))
            if k.far: k.pic(0, y + .02, 2 * G * TAN8, .25, "rail", G - .02, "#8E8273", "cut", (0, 0, 1, 1), two=True, n=(0, 0, 1)); continue
            X = (G - .035) * TAN8; yy = y + .022
            for h, tt, dd in ((.245, .034, .022), (.13, .014, .026)): k.bar((-X, yy + h, G - .035), (X, yy + h, G - .035), tt, dd, "#8E8273", "timber", (0, 1, 0), .004 if k.near and h > .2 else 0, .002 if k.near else 0, .3, "", False, True)
            for x in (-X, 0): k.box(.026, .245 if x == 0 else .27, .026, "#7E7263", x, yy, G - .035, b=0, surf="timber", vert=True, ry=PI / 8 * (x < 0) * -1, hide="-y", keep=True) if k.near or x < 0 else None
    with side8(k, 0, G - .022): k.sign("muehle", 0, H1 + .185, .56, .0)
    # ---- the shingled tower with its openings
    tapered(k, H1 + .045, H2, A0, A1, "#7C6A5A"); zw = lambda y: A0 + (A1 - A0) * (y - H1 - .045) / (H2 - H1 - .045)
    for i, y, ww, h, kind, look in ((0, 1.70, .17, .22, "win", "win:0"), (2, H1 + .055, .235, .66, "door", ""), (6, H1 + .055, .235, .66, "door", ""), (1, 1.42, .15, .20, "win", "win:4"), (7, 1.86, .14, .18, "win", "win:7"), (4, 1.55, .16, .20, "win", "win:5"), (3, 1.90, .13, .17, "win", "win:0")):
        with k.at(ry=i * PI / 4): standing(k, 0, y, ww, h, zw(y) + .008, look, kind, "door" if kind == "door" else "#E4DAC4")
    # ---- the hoist on the left: a beam, a pulley and a rope with a sack
    if not k.far:
        with k.at(ry=6 * PI / 4):
            strut(k, (0, 1.99, .30), (0, 1.99, .955), .044, .050, OAK2, keep=True); strut(k, (0, 1.80, zw(1.80) + .02), (0, 1.97, .70), .028, .030, OAK2)
            if k.near: k.tube([(-.014, 1.935, .90), (.014, 1.935, .90)], .026, IRON, 10, "metal"); k.tube([(0, 1.965, .90), (0, 1.935, .90)], .006, IRON, 5)
            with k.part("sack", (0, 1.93, .90)): ropeline(k, (0, 1.93, .90), (0, .70, .90)); upright(k, 0, .90, .20, .055, .4, "#C9B48C", 4, y=.52)
            k.anim("sack", "sway", "z", .9, .025)
    # ---- the cap
    k.lathe([(.350, 0), (.372, .012), (.372, .050), (.345, .062)] if not k.far else [(.360, 0), (.372, .060)], "#CFC4AE", 22, 0, H2 - .02, 0, surf="timber", cap=False, keep=True); Y = H2 + .035; millcap(k, Y, .46, .425, .56, "roof")
    if not k.far:
        k.box(.23, .040, .10, "door", 0, HUB - .085, .455, b=.006, surf="timber")
        for s in (-1, 1): k.bar((s * .115, HUB - .06, .478), (s * .115, HUB + .09, .478), .030, .030, "door", "timber", (0, 0, 1), 0, 0, 9, "-z", True, True)
        k.bar((-.13, HUB + .10, .478), (.13, HUB + .10, .478), .036, .040, "door", "timber", (0, 0, 1), 0, 0, 9, "-z", True, True)
        k.poly([(-.10, HUB - .05, .445), (.10, HUB - .05, .445), (.10, HUB + .085, .445), (-.10, HUB + .085, .445)], [(0, 0), (.2, 0), (.2, .2), (0, .2)], "#2A2320", "timber", (0, 0, 1), ao=.4)
        if k.near:   # the "beard": a cut board under the shaft, painted white and green
            for i in range(7): x = -.135 + .045 * i; k.poly([(x - .0215, HUB - .125, .470), (x - .012, HUB - .150, .470), (x + .012, HUB - .150, .470), (x + .0215, HUB - .125, .470), (x + .0215, HUB - .088, .470), (x - .0215, HUB - .088, .470)], [(0, 0), (.02, -.03), (.04, -.03), (.06, 0), (.06, .06), (0, .06)], "#EAE2D0" if i % 2 else "door", "painted", (0, 0, 1))
    with k.part("fluegel", (0, HUB, ZS)):
        k.lathe([(.052, 0), (.052, .235)], "#5A4636", 8, 0, 0, 0, "timber", keep=True) if False else k.tube([(0, HUB, .40), (0, HUB, ZS + .02)], .050, "#5A4636", 10, "timber", keep=True); k.box(.135, .135, .125, IRON, 0, HUB - .0675, ZS - .012, b=.012, keep=True)
        if k.near: k.lathe([(.036, 0), (.030, .020), (0, .028)], IRON, 10, 0, 0, 0) if False else k.ball(.034, IRON, 0, HUB, ZS + .056, sz=.6, seg=9)
        for i in range(4):
            with k.at(0, HUB, ZS + (.024 if i % 2 else -.026), rz=i * PI / 2 + .30): sail(k, 1.10, seed=i + 1)
    k.anim("fluegel", "spin", "z", .42)
    # ---- behind: the tail pole for turning the cap by hand, from level 3 the fan wheel
    with k.level(1, 2):
        if not k.far:
            strut(k, (0, H2 + .33, -.42), (0, H1 + .36, -.93), .044, .052, OAK2, (0, .4, -1), True)
            for s in (-1, 1): strut(k, (s * .40, H2 + .06, -.10), (s * .015, H1 + .46, -.875), .032, .036, OAK2, keep=True); strut(k, (s * .20, H2 + .13, -.44), (s * .015, H1 + .74, -.735), .026, .030, OAK2)
            k.tube([(-.075, H1 + .42, -.925), (.075, H1 + .42, -.925)], .022, OLDWOOD, 7, "timber"); [k.tube([(s * .072, H1 + .42 + q * .06, -.925), (s * .072, H1 + .42 - q * .06, -.925)], .005, OAK2, 4) for s in (-1, 1) for q in (1,)]; ropeline(k, (0, H1 + .42, -.925), (0, H1 + .30, -.80))
    with k.level(3):
        for s in (-1, 1): strut(k, (s * .15, H2 + .22, -.34), (s * .055, H2 + .66, -.72), .030, .036, "#D8CDB6", keep=True); strut(k, (s * .10, H2 + .10, -.46), (s * .055, H2 + .62, -.70), .022, .026, "#D8CDB6")
    with k.part("rose", (0, H2 + .68, -.72), (3, 9)):
        k.tube([(-.075, H2 + .68, -.72), (.075, H2 + .68, -.72)], .016, IRON, 6, "metal", keep=True)
        for i in range(8 if not k.far else 4):
            a = 2 * PI * i / (8 if not k.far else 4); c, s = math.cos(a), math.sin(a); R_ = lambda r_, b, o: (o, H2 + .68 + c * r_ - s * b, -.72 + s * r_ + c * b); q = [R_(.05, -.014, -.008), R_(.05, .014, .008), R_(.255, .058, .030), R_(.255, -.058, -.030)]; k.poly(q, [(0, 0), (.03, 0), (.10, .3), (0, .3)], ("door", "#E4DAC4")[i % 2], "painted", None, two=True)
            if k.near: k.tube([R_(.02, 0, 0), R_(.25, 0, 0)], .006, OAK2, 4, "timber")
    k.anim("rose", "spin", "x", 1.6)
    # ---- level 2: the store with the oil press
    with k.level(2):
        x0, x1, zb, zf = .40, .950, -.52, .27; k.block(x0, x1 + .02, zb - .01, zf + .01); eave, top = .56, .845; slope_y = lambda x: eave + .015 + (top - eave) * (x1 + .04 - x) / (x1 + .04 - .44)
        for f, o, a, b in (("+z", zf + .012, x0, x1 + .012), ("+x", x1 + .012, -zf - .012, -zb + .012), ("-z", -zb + .012, -x1 - .012, -x0)):
            with k.on(f, o): k.wall(a, b, 0, .12, BRICK, surf="stonewall", corners=0)
        zz = .015; wf = [fen(k, (x0 + x1) / 2 + .035, .28, .30, .22, "win:3", frame=OAK2, bars=(3, 1), sill=None, depth=.05)]
        with k.on("+z", zf): boarding(k, x0, x1, .11, lambda x: slope_y(x) - .02, "#86725C", wf, .066, (), .009, 3); [tim(k, (x, .11), (x, slope_y(x) - .03), .040, .022, OAK2) for x in (x1 - .02,)]; k.bar((x0, .275, .022), (x1, .275, .022), .036, .040, OAK2, "timber", (0, 0, 1), 0, 0, 9, "-z", False, True)
        with k.on("+x", x1): boarding(k, -zf, -zb, .11, eave, "#86725C", [fen(k, .14, .28, .22, .18, "win:4", frame=OAK2, bars=(2, 1), sill=None, depth=.05)], .070, (), .009, 6); [tim(k, (z, .11), (z, eave), .040, .022, OAK2) for z in (-zf + .02, -zb - .02)]
        with k.on("-z", -zb): boarding(k, -x1, -x0, .11, lambda x: slope_y(-x) - .02, "#86725C", (), .070, (), .009, 9)
        k.slope((x1 + .05, eave, zf + .055), (x1 + .05, eave, zb - .055), (.43, top, zb - .055), (.43, top, zf + .055), "roof", .020, "rooftile"); [k.bar((x1 + .045, eave - .004, z), (.45, top - .008, z), .050, .020, OAK2, "timber", (0, 0, 1), 0, 0, 9, "", False, True) for z in (zf + .050, zb - .050)]
        if not k.far: k.tube([(.80, .60, -.36), (.80, .98, -.36)], .026, ZINC, 9, keep=True); k.lathe([(.040, 0), (.0, .035)], ZINC, 9, .80, 1.0, -.36); k.tube([(.80, .97, -.36), (.80, 1.02, -.36)], .008, ZINC, 5, "metal"); k.anchor("smoke", .80, 1.05, -.36)
        for i, (x, z) in enumerate(((.865, .375), (.930, .485))): staves(k, x, z, 0, .175, .050, 13, ("#8E6E4E", "#9A7A58")[i], .011, i + 1); k.disc(.049, "#8A6E50", x, .166, z, 11, surf="timber", up=1); [k.lathe([(.0585 - .004 * (q > .1), 0), (.0600 - .004 * (q > .1), .012)], IRON, 12, x, q, z, cap=False) for q in (.028, .135)] if k.near else None
        k.block(.81, .985, .32, .54)
        k.anchor("work", .62, 0, .42)
    # ---- level 3: the hatch is a shop now, and the cart brings the flour to town
    with k.level(3):
        with k.on("+z", zf if False else .27):
            k.awning(.71, .545, .42, .20, ["door", "#E6DCC6"], drop=.09, z=.02); slab(k, .40, .022, .13, "#A58A66", .71, .262, .062, "timber", keep=True); [strut(k, (.71 + s * .15, .17, .02), (.71 + s * .15, .258, .11), .018, .018, OAK2) for s in (-1, 1)]
            if not k.far:
                for i, (x, c) in enumerate(((.575, "#E9DDC2"), (.632, "#D9C49A"), (.688, "#E9DDC2"))): upright(k, x, .070, .085, .024, i, c, i + 2, y=.284)
                for i, c in enumerate(("#C9962E", "#D0A03A", "#C08A28")): k.lathe([(.014, 0), (.016, .004), (.016, .050), (.007, .062), (.007, .076), (.009, .078), (.009, .086), (0, .087)] if k.near else [(.016, 0), (.016, .052), (.008, .064), (.008, .086)], c, 9, .76 + .042 * i, .284, .060 + .010 * (i % 2), surf="painted")
        k.anchor("shelf", .71, .30, .36)
    with k.level(3): handcart(k, -.60, .64, 2.55, load=lambda k: None if k.far else [pillow(k, -.08, 0, 0, .21, .075, .125, 1.45, 0, FLOUR, 3), pillow(k, .07, 0, .005, .21, .075, .125, 1.62, 0, "#CDBB98", 7), pillow(k, -.01, .062, 0, .21, .070, .125, 1.5, 0, FLOUR, 11)])
    # ---- on the ground
    k.patch([(-.20, .99), (.20, .99), (.24, .60), (-.24, .60)], "cobble", .014); k.patch([(.22, .82), (.62, .80), (.66, .42), (.36, .46), (.22, .62)], "gravel", .010)
    millstone(k, -.335, 0, .585, .165, .052, -.62, .24)
    with k.level(1, 2): millstone(k, -.62, .0, .55, .145, .055, 0, 0, True)
    for i, (x, z, ry, c) in enumerate(((.385, .57, .5, FLOUR), (.50, .505, 1.2, "#CDBB98"), (.475, .625, 2.0, FLOUR))[:1 if k.far else 3]): upright(k, x, z, .205, .062, ry, c, i + 1)
    pillow(k, .43, .185, .545, .205, .070, .125, .75, .10, FLOUR, 5); k.block(.33, .56, .45, .68)
    k.bench(-.62, .20, -PI / 2 + .02, .50) if False else None
    if not k.far:      # behind: a wheelbarrow with a sack, the long ladder for mending shingles
        barrow(k, -.44, -.76, -.5, load=lambda k: pillow(k, .0, .0, 0, .20, .085, .125, 1.45, 0, "#CDBB98", 9)); ladder(k, (.31, 0, -.80), (.245, 1.02, -.565), .13, "#9A8568", 9); k.block(.22, .40, -.82, -.60)
    tub(k, .215, .655, "lavender", .85); tub(k, -.225, .655, "daisy", .80)
    k.anchor("queue", 0, 0, .97, PI); k.anchor("work", .24, 0, .78)
    for i in range(8):
        with side8(k, i, A + .045): k.tufts([(x, 0) for x in (-.17, -.05, .10, .19) if not (i == 0 and abs(x) < .3) and not (i == 1)], h=.10)
    k.tufts([(-.93, .82), (.92, .88), (-.92, -.55), (.60, -.92), (-.35, -.95), (-.80, .90), (.30, .92)]); [k.plant("poppy", x, 0, z, .20, .20, n=2) for x, z in ((-.90, .20), (-.82, -.30), (-.60, -.82), (.05, -.93))] if not k.far else None

# ---------- the farm ----------
@asset("bauernhof", 2, 2, "farm", seed=23, colors=dict(wall="#8F7863", roof="#7B4B3D", door="#566B55"))
def bauernhof(k):
    """A barn with its gable to the yard: oak frame filled with brick, a boarded gable with an open hay loft, a half-hipped roof with a
    stork's nest, a stave silo. Level = 1 + watering can + 2 x tractor (the two extras of the shop)."""
    calm(k); X, Z, W, D, H, rise = -.24, -.27, 1.36, 1.10, 1.08, .98; w, d = W / 2, D / 2; f = Z + d; J = .055; k.block(X - w - .03, X + w + .03, Z - d - .03, f + .03); T_ = lambda *a, **o: tim(k, *a, **o); BR = "#EFE3D6"
    k.patch([(X - .36, .97), (X + .40, .97), (X + .34, f - .02), (X - .34, f - .02)], "cobble", .014)
    win = dict(frame="#A79A82", bars=(2, 3), sill="#CFC4AE", depth=.055); stall = dict(frame="#8B8F88", bars=(3, 2), sill="#CFC4AE", depth=.05)
    with k.at(X, 0, Z):
        for face, o, a in (("+z", d, w), ("+x", w, d), ("-z", d, w), ("-x", w, d)):   # the plinth, open at the gate
            with k.on(face, o + .020):
                for x0, x1 in (((-a - .02, -.35), (.35, a + .02)) if face == "+z" else ((-a - .02, a + .02),)):
                    k.wall(x0, x1, 0, .16, BRICK, surf="stonewall", corners=0); k.poly([(x0, .16, 0), (x1, .16, 0), (x1, .172, -.024), (x0, .172, -.024)], [(0, 0), ((x1 - x0) / .8, 0), ((x1 - x0) / .8, .03), (0, .03)], "#FFFFFF", "stonewall", (0, .9, .4), wear=.6) if not k.far else None
        # ---- the front: brick between the oak, a double gate (its right leaf is the door)
        with k.on("+z", d):
            wand(k, -w, w, .14, H + .045, BR, [tuer(k, -.165, .035, .30, .90, "door", step=False, frame=OAK, tw=.04), k.door(.165, .035, .30, .90, "door", glass=False, frame=OAK, step=0, lamp=False, kind="board"), fen(k, -.525, .625, .17, .19, "dark", **win), fen(k, .525, .625, .17, .19, "dark", **win)], surf="brick", ground=False, corners=.008, reveal="#8C5B49")
            T_((0, .035), (0, .95), w=.034, t=.030); T_((-.36, .985), (.36, .985), w=.086, t=.034)
            for s in (-1, 1):
                T_((s * .345, .06), (s * .345, H - .03), w=.060, t=.030); T_((s * .655, .17), (s * .655, H - .03), w=.054, t=.020); T_((s * .37, .195), (s * .66, .195), w=.050, t=.022); T_((s * .37, .560), (s * .64, .560), w=.044); T_((s * .37, .880), (s * .64, .880), w=.040)
                T_((s * .64, .225), (s * .385, .535), w=.038, t=.015); T_((s * .375, .75) if False else (s * .395, .58), (s * .395, .87), w=.026); T_((s * .625, .58), (s * .625, .87), w=.026)
            for i in range(9 if k.near else 5 if not k.far else 0): x = -w + .05 + (W - .10) * i / (8 if k.near else 4); k.bar((x, H + .010, -.02), (x, H + .010, J + .028), .052, .060, OAK2, "timber", (0, 1, 0), .004 if k.near else 0, 0, 9, "-z", "flat" if k.near else True, True)     # the ends of the beams carry the gable
            k.walllamp(.398, .83, .90); k.anchor("light", 0, 1.0, .1)
        # ---- the gable: boards, the hay loft, the name
        hw, cut = w + .0, .26
        def rake(x): return min(H + rise * (1 - abs(x) / hw), H + rise * (1 - cut) + .05) - .010
        with k.on("+z", d + J):
            y0 = H + .034; br = (-hw * cut * .8, 0, hw * cut * .8); boarding(k, -w, w, y0, rake, "wall", [hatch(k, 0, H + .345, .30, .34, "door*.95")], .080, br, .011, 5, (.82, 1.16)); k.bar((-w - .012, y0 + .012, .016), (w + .012, y0 + .012, .016), .050, .036, OAK, "timber", (0, 0, 1), .005 if k.near else 0, .002 if k.near else 0, .25, "-z", "flat", keep=True)
            T_((-.20, H + .325), (.20, H + .325), w=.034, t=.034); T_((-.20, H + .703), (.20, H + .703), w=.034, t=.030); k.sign("bauernhof", 0, H + .19, .64, .022)
            if not k.far:
                strut(k, (0, H + rise * (1 - cut) - .035, -.02), (0, H + rise * (1 - cut) - .035, .225), .046, .054, OAK, keep=True); y = H + rise * (1 - cut) - .035; k.tube([(-.012, y - .052, .185), (.012, y - .052, .185)], .024, IRON, 10, "metal"); k.tube([(0, y - .02, .185), (0, y - .05, .185)], .005, IRON, 5); ropeline(k, (0, y - .06, .205), (.0, H + .30, .175)); ropeline(k, (0, y - .06, .165), (.215, H + .26, .045), .01); k.tube([(0, H + .30, .175), (.012, H + .275, .175), (.004, H + .258, .175), (-.012, H + .270, .175)], .0045, IRON, 5) if k.near else None
            for s in (-1, 1): k.plaque(s * .45, H + .40, .07, .10, .012, "#3A2E26", surf="timber") if False else None
        # ---- the sides and the back
        for face, s in (("+x", 1), ("-x", -1)):
            with k.on(face, w), (nullcontext() if s > 0 else low(k)):
                wand(k, -d, d, .14, H, BR, [fen(k, q, .66, .23, .16, 1 if q > .2 else "dark", **stall) for q in (-.35, .015, .365)] if s > 0 else [fen(k, q, .66, .24, .16, "dark", **stall) for q in (-.27, .27)], surf="brick", ground=False, corners=.008, reveal="#8C5B49")
                T_((-d, .195), (d, .195), w=.050, t=.022); T_((-d, .560), (d, .560), w=.042); T_((-d, H - .05), (d, H - .05), w=.060, t=.022)
                for x in (-d + .025, -.16, .19, d - .025) if s > 0 else (-d + .025, 0, d - .025): T_((x, .17), (x, H - .06), w=.050, t=.020)
                for a, b in ((-.50, -.19), (.50, .22)) if s > 0 else ((-.50, -.10), (.50, .10)): T_((a, .225), (b, .535), w=.036, t=.015)
        with low(k), k.on("-z", d):
            wand(k, -w, w, .14, H, BR, [tuer(k, .30, .05, .32, .74, "door", step=True), fen(k, -.36, .66, .24, .16, "dark", **stall)], surf="brick", ground=False, corners=.008, reveal="#8C5B49"); T_((-w, .195), (.10, .195), w=.050, t=.022); T_((-w, H - .02), (w, H - .02), w=.080, t=.030)
            for x in (-w + .025, -.10, .10, .50, w - .025): T_((x, .17), (x, H - .05), w=.050, t=.020)
            boarding(k, -w, w, H + .02, rake, "wall", (), .090, br, .011, 8, (.82, 1.10))
        dach(k, D + 2 * J, W, H, rise, "roof", ry=PI / 2, over=.10, ends=.10, cut=cut, barge=OAK2, rafters=OAK, gap=.22, sag=.036, pipes=[(D / 2 - .02, -H + .02)] if False else (), backlow=False if k.near else True)
        k.block(-.64, -.24, -d - .14, -d)
        if not k.far:      # behind the barn: firewood under the eaves, a cart wheel that waits for the smith, a scythe
            with k.on("-z", d + .022):
                woodpile(k, -.62, -.26, .02, .34, .105, 11); holzseiten(k, -.62, -.26, .02, .33, .10); k.tube([(.575, .30, .030), (.590, .96, .030)], .0095, "#9A7A50", 6, "timber"); k.tube([(.575, .955, .032), (.52, .985, .036), (.44, .975, .036), (.385, .935, .034)], [.012, .010, .008, .002], IRON, 5, "metal")
        nest(k, 0, H + rise + .045, .05); k.box(.10, .06, .22, OAK2, 0, H + rise + .0, .05, b=0, surf="timber", keep=not k.far)
        if not k.far:   # a lightning rod is modern; a stack of tiles waits for the next storm
            with k.on("+x", w): climber(k, [(.52, .02), (.525, .45), (.50, .85)], "ivy", .15, .080, .04, seed=4)
    # ---- the silo: staves held by iron hoops, a tin hat, a ladder
    sx, sz, r, h = .765, -.60, .205, 1.62; k.block(sx - r, sx + r, sz - r, sz + r); k.lathe([(r + .030, 0), (r + .030, .085), (r + .010, .10)], "#FFFFFF", 18, sx, 0, sz, surf="stonewall", keep=True, cap=False)
    staves(k, sx, sz, .09, h, r, 20); [k.lathe([(r * 1.022 - .001 * i, 0), (r * 1.026 - .001 * i, .004), (r * 1.022 - .001 * i, .020)], "#6A625A", 20, sx, y, sz, surf="metal", cap=False) for i, y in enumerate(() if k.far else (.20, .44, .70, .98, 1.26, 1.52))]
    k.lathe([(r * 1.20, -.02), (r * 1.22, -.008), (r * .62, .150), (r * .12, .285), (0, .30)], "#9C9A92", 16, sx, h, sz, surf="metal", keep=True, cap=False); k.disc(r * 1.18, "#4A443E", sx, h - .012, sz, 14, surf="timber", up=-1) if not k.far else None; weathercock(k, sx, h + .29, sz, .95)
    with k.at(sx, 0, sz, ry=-.35):
        if not k.far:
            ladder(k, (0, .02, r + .055), (0, h - .02, r + .025), .12, "#8D7C68"); [k.bar((s * .055, y, r - .01), (s * .058, y, r + .045), .010, .010, IRON, "metal") for s in (-1, 1) for y in (.55, 1.25)] if k.near else None
            with k.at(ry=.75): slab(k, .15, .18, .020, "door", 0, .95, r + .004, "planks", keep=True); [k.box(.16, .012, .006, IRON, 0, .95 + q, r + .017, b=0) for q in (.04, .13)] if k.near else None
    # ---- the yard
    hayheap(k, -.815, 0, .56, .150, .135, 3, "#8A6B4C", 1.0, 1.15); fork(k, (-.775, .09, .575), (-.63, .52, .47)); k.block(-.97, -.66, .40, .74)
    if not k.far: [slab(k, l, .055, .018, GREY, x, 0, z, "timber", keep=True) if not ry else None for l, x, z, ry in ((.33, -.815, .745, 0),)]
    trough(k, .345, .70, .40, .17, .150, 0, True); pump(k, .345, .575, 0)
    for i, (x, z) in enumerate(((.235, .345), (.325, .355))[:1 if k.far else 2]): churn(k, x, z, 0, 1.0 + .08 * i)
    k.block(.19, .37, .30, .41); bucket(k, .115, .715, fill=None)
    with k.level(2, 2): can(k, .515, .885, .5)
    with k.level(4, 4): can(k, .085, .600, 2.4)
    with k.level(1, 2):
        for i, (x, y, z, ry) in enumerate(((.660, 0, .16, .06), (.875, 0, .15, -.05), (.770, .125, .155, .03), (.700, 0, .36, 1.45), (.885, 0, .375, 1.62))): bale(k, x, y, z, .205, .125, .135, ry, HAY if i % 2 else "#EAD8A6*1.10", i + 1)
        k.block(.55, .99, .08, .48); fork(k, (.575, .01, .43), (.605, .47, .235)); rails(k, [(.97, .93), (.97, -.22)], .33, GREY, 2, .56, 7)
    with k.level(3, 4): tractor(k, .715, .225, .06); rails(k, [(.985, .93), (.985, .60)], .33, GREY, 2, .5, 7) if False else None
    rails(k, [(-.96, .40), (-.96, .94), (-.63, .94)], .33, GREY, 2, .5, 3)
    k.anchor("queue", X, 0, .84, PI); k.anchor("work", -.60, 0, .66); k.anchor("work", .10, 0, .52)
    if not k.far: [k.plant(n, x, 0, z, a, b, n=c) for n, x, z, a, b, c in (("poppy", -.93, .30, .18, .2, 2), ("sunflower", .56, -.18, .26, .62, 2), ("sunflower", .55, -.02, .24, .52, 2), ("daisy", .60, .93, .16, .14, 2))]
    bush(k, -.80, -.90, .46, seed=9, count=13)
    k.tufts([(-.90, .90), (-.66, .34), (.52, .34), (.94, .90), (.80, .84), (.50, -.80), (-.95, -.05), (.10, -.90), (-.55, -.88), (.46, -.45), (.95, -.30), (-.60, .97)])

# ---------- the hens ----------
@asset("huehnerstall", 2, 2, "farm", seed=31, colors=dict(wall="#8A4B3C", roof="#6F665B", door="#E3D9C2"))
def huehnerstall(k):
    """A hen house on stilts with nest boxes, a ramp and a wired run. Level 2: the egg stall by the path. Level 3: a second, pointed house
    behind the run, and an iron cock on the roof. The run is empty: the hens belong to the animals."""
    calm(k); X, Z, W, D, F, H, rise = -.47, -.42, .78, .62, .255, .80, .40; w, d = W / 2, D / 2; tr = "#E3D9C2"; T_ = lambda *a, **o: tim(k, *a, **o); k.block(X - w, X + w, Z - d, Z + d)
    k.patch([(-.30, .86), (.90, .86), (.90, -.16), (-.30, -.16)], "gravel", .010, "#B4936B", wobble=.03, scale=1.8); k.patch([(-.86, .98), (-.36, .98), (-.36, -.06), (-.86, -.06)], "gravel", .010)
    with k.at(X, 0, Z):
        for sx in (-1, 0, 1):   # stilts on field stones, with braces
            for sz in (-1, 1):
                if sx == 0 and k.lod: continue
                k.box(.052, F, .052, OAK2, sx * (w - .035), .01, sz * (d - .035), b=.005 if k.near else 0, surf="timber", vert=True, keep=True); k.rock(sx * (w - .035), .0, sz * (d - .035), .11, .05, .10, seed=sx * 3 + sz + 5, sub_=3) if k.near else None
        for sz in (-1, 1):
            strut(k, (-w - .02, F - .020, sz * (d - .035)), (w + .02, F - .020, sz * (d - .035)), .044, .050, OAK2, keep=True)
            for sx in (-1, 1): strut(k, (sx * (w - .04), .07, sz * (d - .035)), (sx * (w - .20), F - .04, sz * (d - .035)), .024, .024, OAK2)
        k.poly([(-w, F, d), (w, F, d), (w, F, -d), (-w, F, -d)], [(0, 0), (.9, 0), (.9, .7), (0, .7)], OLDWOOD, "planks", (0, -1, 0), ao=.35)
        rk = lambda x: H + rise * (1 - abs(x) / d) - .008
        with k.on("+z", d):
            pop = hatch(k, .235, F + .055, .155, .215, "door", hay=False, leaves=(0, 0)); boarding(k, -w, w, F, H, "wall", [tuer(k, -.215, F + .025, .215, .42, "door", step=False, frame=tr, tw=.03, straps=True), fen(k, .02, F + .235, .15, .16, 4, frame=tr, bars=(2, 1), sill=None, depth=.03), pop], .062, (), .009, 3, (.84, 1.10))
            for s in (-1, 1): T_((s * (w - .018), F), (s * (w - .018), H), w=.044, t=.022, color=tr)
            for x0, x1, y0, y1 in ((-.215 - .1075, -.215 + .1075, F + .025, F + .445), (.02 - .075, .02 + .075, F + .235, F + .395), (.235 - .0775, .235 + .0775, F + .055, F + .270)):
                for x in (x0 - .012, x1 + .012): T_((x, y0 - .012), (x, y1 + .012), w=.024, t=.020, color=tr)
                T_((x0 - .028, y1 + .012), (x1 + .028, y1 + .012), w=.026, t=.024, color=tr); T_((x0 - .024, y0 - .012), (x1 + .024, y0 - .012), w=.024, t=.026, color=tr)
            slab(k, .17, .16, .012, "door", .235, F + .285, .018, "planks", b=0, vert=True, keep=True); [T_((.235 + s * .098, F + .055), (.235 + s * .098, H - .07), w=.018, t=.034, color=tr) for s in (-1, 1)]; ropeline(k, (.235, F + .445, .028), (.235, H - .01, .05))     # the slide of the hens' door hangs on a string
            for i in range(3): slab(k, .22, .022, .075, OAK2, -.215, .045 + .075 * i, .245 - .075 * i, "timber", keep=not k.far)
            for s in (-1, 1): strut(k, (-.215 + s * .10, .0, .30), (-.215 + s * .10, F + .02, .04), .020, .050, OAK2)
            for s in (-1, 1): k.bar((.225, .012, .43), (.235, F + .050, .02), .135, .016, "#9A866C", "planks", (0, 1, .5), 0, 0, 9, "", False, True) if s > 0 else None
            for i in range(8 if k.near else 0): t = (i + .8) / 8.6; k.box(.125, .012, .014, OAK2, .235 - .01 * (1 - t), .024 + (F + .038) * t, .43 - .41 * t, b=0, surf="timber", rx=-.6)
            k.walllamp(-.375 + .03, F + .40, .75) if False else None; k.sign("huehner", -.02, H + .100, .44, -.004); [strut(k, (-.02 + s * .15, H + .13, -.004), (-.02 + s * .15, H + .13, -.115), .018, .018, OAK2) for s in (-1, 1)]
        with low(k) if k.lod else nullcontext(), k.on("-z", d): boarding(k, -w, w, F, H, "wall", (), .070, (), .009, 6, (.82, 1.04)); [T_((q * (w - .018), F), (q * (w - .018), H), w=.044, t=.022, color=tr) for q in (-1, 1)]
        if not k.far:      # behind: the flap for mucking out, a rake and a shovel on their nails, the dung heap
            with k.on("-z", d):
                x0, x1, y0, y1 = -.17, .21, F + .045, F + .245; slab(k, x1 - x0, y1 - y0, .014, "door", (x0 + x1) / 2, y0, .020, "planks", keep=True); [T_((x0 - .012, y), (x1 + .012, y), w=.022, t=.034, color=tr) for y in (y0 + .02, y1 - .02)]; [k.box(.022, .060, .008, IRON, q, y1 - .045, .036, b=0) for q in (x0 + .06, x1 - .06)]; k.box(.05, .016, .022, OAK2, (x0 + x1) / 2, y0 + .010, .034, b=0, surf="timber")
                fork(k, (-.315, F + .07, .030), (-.300, H - .03, .030)); spade(k, (.315, F + .05, .030), (.305, H - .05, .030)); T_((-.35, H - .10), (.35, H - .10), w=.024, t=.022, color=OAK2)
            hayheap(k, .05, 0, -d - .10, .150, .085, 7, "#8A6B4C", 1.25, .62)
        for face, s in (("+x", 1), ("-x", -1)):
            with k.on(face, w):
                boarding(k, -d, d, F, rk, "wall", [fen(k, 0, F + .27, .17, .17, 5, frame=tr, bars=(2, 1), sill=None, depth=.03)] if s > 0 else (), .062, (0,), .009, 4 + s, (.84, 1.10)); [T_((q * (d - .018), F), (q * (d - .018), H), w=.044, t=.022, color=tr) for q in (-1, 1)]
                k.poly([(math.cos(a) * .055, H + .13 + math.sin(a) * .055, .024) for a in (2 * PI * i / 10 for i in range(10))], [(math.cos(2 * PI * i / 10) * .05, math.sin(2 * PI * i / 10) * .05) for i in range(10)], "#2B221B", "timber", (0, 0, 1), ao=.6) if k.near else None
                if s < 0:   # the nest boxes with their sloping lid
                    y0, y1, y2, o = F + .05, F + .20, F + .285, .165; x = .225
                    for q in (-1, 1): p = [(q * x, y0, 0), (q * x, y0, o), (q * x, y1, o), (q * x, y2, 0)]; k.poly(p, [(a[2] / .8, a[1] / .8) for a in p], "wall", "planks", (q, 0, 0))
                    k._flat(0, (y0 + y1) / 2, 2 * x, y1 - y0, 0, "wall", "planks", o, 0, True); k.poly([(-x, y0, 0), (x, y0, 0), (x, y0, o), (-x, y0, o)], [(0, 0), (.5, 0), (.5, .2), (0, .2)], OLDWOOD, "planks", (0, -1, 0), ao=.4)
                    k.slope((-x - .025, y1 - .005, o + .03), (x + .025, y1 - .005, o + .03), (x + .025, y2 + .010, 0), (-x - .025, y2 + .010, 0), "roof", .014, "shingle"); [T_((q, y0), (q, y1), w=.024, t=.012, color=tr, z=o) for q in (-x + .010, -.075, .075, x - .010)]; [strut(k, (q * .17, F - .01, .01), (q * .17, y0 + .005, .13), .020, .020, OAK2) for q in (-1, 1)]
        dach(k, W, D, H, rise, "roof", over=.09, ends=.095, barge=tr, rafters=OAK2, gap=.20, sag=.014, gutter=False, surf="shingle", thick=.018, backlow=k.lod > 0)
        k.walllamp(0, 0, 1) if False else None; k.anchor("tier", 0, H + rise + .05, 0, 0, name="hahn"); k.anchor("light", -.04, F + .50, d + .09)
        with k.level(3): weathercock(k, w - .02, H + rise + .035, 0, .85, .8)
    with k.at(X, 0, Z + d): k.walllamp(-.075, F + .47, .70)
    # ---- the run
    x0, x1, z0, z1, h = -.30, .915, -.17, .885, .62; G = (.02, .36)
    mesh_fence(k, (x0, z1), (G[0], z1), h, posts=2, seed=1); mesh_fence(k, (G[1], z1), (x1, z1), h, posts=3, seed=2); mesh_fence(k, (x1, z1), (x1, z0), h, posts=4, seed=3); mesh_fence(k, (x0, z1), (x0, Z + d + .0), h, posts=4, seed=5)
    with k.level(1, 2): mesh_fence(k, (x1, z0), (X + w + .02, z0), h, posts=3, seed=4)
    with k.level(3):   # an opening in the wire for the ramp of the second house
        mesh_fence(k, (x1, z0), (.670, z0), h, posts=2, seed=4); mesh_fence(k, (.462, z0), (X + w + .02, z0), h, posts=2, seed=6); mesh_fence(k, (.670, z0), (.462, z0), h, y=.31, posts=0, seed=7); lite(k, (.462, .31, z0), (.670, .31, z0), .024, .024, OAK2, keep=True)
    k.block(*G, z1 - .02, z1 + .02)
    if not k.far:   # the gate to the run: a frame with a diagonal
        a, b = G[0] + .022, G[1] - .022; [strut(k, (x, .04, z1), (x, h - .02, z1), .028, .024, "#A08B6E", (0, 0, 1), True) for x in (a, b)]; [strut(k, (a, y, z1), (b, y, z1), .028, .024, "#A08B6E", (0, 0, 1), True) for y in (.055, h - .03)]; strut(k, (a, .06, z1), (b, h - .04, z1), .022, .018, "#A08B6E", (0, 0, 1)); [k.pic(a + (b - a) * (i + .5) / 2, .05 + (h - .08) * j / 3, (b - a) / 2, (h - .08) / 3, "wire", z1 - .008, "#8D918C", "cut", two=True, n=(0, 0, 1)) for i in range(2) for j in range(3)]; k.box(.034, .012, .012, IRON, b - .01, .34, z1 + .016, b=0)
        lite(k, (G[0] - .02, h + .10, z1), (G[1] + .02, h + .10, z1), .030, .030, OAK2, keep=True); [k.tube([(x, 0, z1), (x, h + .10, z1)], .0165, OAK2, 7, "timber", keep=True) for x in G]
    if not k.far: feeder(k, .30, .50); k.lathe([(.060, 0), (.062, .020), (.052, .020), (.052, .012), (.040, .014), (.040, .085), (.020, .115), (0, .118)], "#7FA0A8", 12, .555, .008, .665, surf="metal", cap=False)
    if not k.far:   # a perch, an old stump, a dust bath
        k.tube([(.50, .235, -.02), (.86, .250, .30)], .013, "#8C735A", 7, "bark", keep=True); [k.tube([(p[0], 0, p[1]), (p[0], q, p[1])], .015, "#8C735A", 6, "bark") for p, q in (((.54, .015), .235), ((.83, .273), .25))]; k.lathe([(.085, 0), (.070, .03), (.066, .125)], "#E0D2BE", 10, .73, 0, .60, surf="bark", keep=True, cap=False); k.disc(.066, "#C6A77E", .73, .125, .60, 10, surf="timber")
        k.lathe([(.12, .004), (.10, .022), (.07, .012), (0, .010)], "#E6D3B0*1.2", 13, .10, 0, .14, surf="soil", cap=False)
    straws(k, .10, .30, .34, 42, 2); straws(k, .60, .20, .28, 24, 5); k.anchor("tier", .30, 0, .28, name="huehner", r=.42)
    # ---- in front, by the path
    with k.level(1, 1): k.crate(-.66, 0, .42, None, .24, .17, .13, .2); basket(k, -.66, .42, .070, .060, .5, y=.13); eggs(k, -.66, .165, .42, 6, .017, 2, .085, .075)
    bale(k, -.885, 0, .23, .125, .125, .21, .12, HAY, 4); fork(k, (-.93, .01, .37), (-.955, .50, .20)); bucket(k, -.46, .115, fill="#E3C076*1.1")
    with k.level(2):   # the egg stall
        with k.at(-.655, 0, .60, ry=.10):
            k.block(-.24, .24, -.12, .16); w2 = .44
            for sx in (-1, 1): k.box(.034, .70, .034, OAK2, sx * (w2 / 2 - .01), 0, -.09, b=.004 if k.near else 0, surf="timber", vert=True, keep=True); k.box(.034, .60, .034, OAK2, sx * (w2 / 2 - .01), 0, .10, b=.004 if k.near else 0, surf="timber", vert=True, keep=True)
            slab(k, w2 + .04, .024, .25, "#B39873", 0, .315, .01, "planks", keep=True); slab(k, w2 - .02, .018, .17, "#A58B68", 0, .10, .0, "planks"); k._flat(0, .21, w2 - .03, .19, .0, "wall", "planks", -.085, 0, True); k._flat(0, .47, w2 - .05, .28, .0, "#B39873", "planks", -.090, 0, True)
            k.slope((-w2 / 2 - .06, .585, .185), (w2 / 2 + .06, .585, .185), (w2 / 2 + .06, .735, -.145), (-w2 / 2 - .06, .735, -.145), "roof", .016, "shingle"); plank_board(k, "eier", 0, .512, .40, .118, .014)
            if not k.far:
                for i, (x, z, r_) in enumerate(((-.135, .0, .060), (.0, .015, .058))): basket(k, x, z, r_, .048, .3 * i, False, y=.340); eggs(k, x, .362, z, 6, .0165, i + 3, .075, .070)
                for j in range(3): k.box(.085, .026, .058, ("#A9B0A6", "#B5A99A", "#A9B0A6")[j], .140, .340 + .027 * j, .01 + .004 * j, b=.004 if k.near else 0, surf="plaster", ry=.05 * j)      # boxes of six
                k.box(.050, .055, .040, "#7D4A3C", .070, .340, .085, b=0, surf="metal"); k.box(.024, .003, .005, "#2A211C", .070, .3955, .085, b=0); [k.crate(x, .12, .0, None, .17, .12, .08) for x in (-.10, .10)] if k.near else None
        k.anchor("shelf", -.655, .36, .60); k.anchor("work", -.655, 0, .86, PI)
    with k.level(1, 1): k.anchor("work", .19, 0, .985, PI)
    with k.level(3):   # the little pointed house at the back of the run
        with k.at(.565, 0, -.545, ry=-.06):
            L, hw, hh, y = .56, .25, .60, .10; k.block(-.27, .27, -.28, .28)
            for s in (-1, 1): k.slope((s * hw * -1 * -1 if False else (hw + .02 if s > 0 else -hw - .02), y - .02, L / 2 if s > 0 else -L / 2), ((hw + .02 if s > 0 else -hw - .02), y - .02, -L / 2 if s > 0 else L / 2), (0, y + hh, -L / 2 if s > 0 else L / 2), (0, y + hh, L / 2 if s > 0 else -L / 2), "roof", .016, "shingle"); lite(k, (s * (hw - .02), y - .03, -L / 2), (s * (hw - .02), y - .03, L / 2), .05, .05, OAK2, keep=True); [k.rock(s * .22, 0, q * .22, .12, .09, .11, seed=q + s * 3 + 9, sub_=3) for q in (-1, 1)] if k.near else None
            k.ridgetiles((0, y + hh + .012, L / 2 + .01), (0, y + hh + .012, -L / 2 - .01), "roof", .024, "shingle"); tp = lambda x: y + hh * (1 - abs(x) / hw) - .02
            for f in (1, -1):
                with k.at(ry=0 if f > 0 else PI):
                    with k.at(0, 0, L / 2 - .035):
                        boarding(k, -hw + .02, hw - .02, y, tp, "wall", [hatch(k, 0, y + .04, .15, .20, "door", hay=False, leaves=(0, 0))] if f > 0 else (), .062, (0,), .008, 5 + f, (.86, 1.10)); [k.bar((s * hw, y - .01, .012), (0, y + hh - .01, .012), .034, .016, tr, "painted", (0, 0, 1), 0, 0, 9, "-z", False, True) for s in (-1, 1)]; T_((-hw + .02, y + .01), (hw - .02, y + .01), w=.026, t=.018, color=tr)
                        if f > 0: k.pic(0, y + .30, .10, .10, "heart", .013, "#FFFFFF") if False else None; k.bar((0, .012, .30), (0, y + .035, .0), .12, .014, "#9A866C", "planks", (0, 1, .4), 0, 0, 9, "", False, True)
        mesh_fence(k, (.29, z0), (.29, -.52), .40, posts=2, top=False, seed=8) if False else None
    k.anchor("queue", -.62, 0, .93, PI)
    bush(k, -.80, -.80, .74, seed=3); k.plant("sunflower", -.93, 0, -.10, .24, .62, n=2) if not k.far else None
    k.tufts([(-.32, .92), (.44, .93), (.95, .60), (.95, .15), (-.9, .92), (.10, -.24), (-.15, -.80), (-.80, -.10), (.90, -.90), (.70, .94), (-.52, -.80)]); salvia(k, [(.95, .93), (-.38, .95), (.02, -.70), (.95, -.35), (.25, -.92)])

# ---------- the cows ----------
def salt(k, x, z):
    """A salt lick: a reddish stone in a wooden tray on a post, with a little roof of boards against the rain."""
    k.box(.044, .235, .044, OAK2, x, 0, z, b=.004 if k.near else 0, surf="timber", vert=True, keep=not k.far)
    if not k.far:
        slab(k, .150, .022, .120, OAK2, x, .235, z, "timber", keep=True); k.box(.074, .056, .066, "#CFA58E", x - .004, .257, z, b=.013 if k.near else 0, surf="plaster", ry=.25, keep=True); [k.box(.018, .150, .018, OAK2, x + q * .064, .25, z, b=0, surf="timber", vert=True, keep=True) for q in (-1, 1)]; [k.bar((x - .100, .415, z + q * .042), (x + .100, .415, z + q * .042), .105, .012, "#8E8273", "timber", norm((0, 1, q * .55)), 0, 0, 9, "", "flat", True) for q in (-1, 1)]; k.bar((x - .102, .444, z), (x + .102, .444, z), .034, .010, "#7E7263", "timber", (0, 1, 0), 0, 0, 9, "", "flat")
    k.block(x - .03, x + .03, z - .03, z + .03)
def fieldgate(k, x, z, w=.56, h=.30, ry=0, color="#A08E78"):
    """A field gate of five bars, hung at its left end."""
    with k.at(x, 0, z, ry=ry):
        for i in range(4): y = .055 + (h - .055) * i / 3; k.bar((0, y, 0), (w, y - .004, 0), .034, .016, tone(color, k.R, .9, 1.1), "timber", (0, 0, 1), 0, .002 if k.near else 0, .3, "", False, True) if not k.far or i % 2 else None
        for xx in (.02, w - .02): k.bar((xx, .02, .012), (xx, h + .03, .012), .036, .016, color, "timber", (0, 0, 1), 0, 0, 9, "", False, True)
        k.bar((.03, .06, .013), (w - .03, h, .013), .030, .014, color + "*.9", "timber", (0, 0, 1), 0, 0, 9, "", False, True); k.block(0, w, -.02, .02)
@asset("kuhweide", 3, 2, "farm", seed=37, colors=dict(wall="#8F7B66", roof="#7E5042", door="#4F6A72"))
def kuhweide(k):
    """A pasture with an open cow shelter: posts, hay under the roof, a rack at the back. Level 2: the milk room of field stone beside it.
    Level 3: the cheese counter on its side. The cows belong to the animals: the middle and the right side stay free."""
    calm(k); T_ = lambda *a, **o: tim(k, *a, **o); X, Z, W, D, H, rise = -.90, -.47, .98, .76, .86, .52; w, d = W / 2, D / 2
    rails(k, [(.30, .90), (1.40, .90), (1.40, -.90), (-1.40, -.90), (-1.40, .90), (-.30, .90)], .36, GREY, 2, .56, 5)
    k.patch([(-.30, 1.0), (.30, 1.0), (.24, .52), (-.24, .52)], "gravel", .008, wobble=.03); k.patch([(X - w + .02, Z + d + .20), (X + w + .04, Z + d + .20), (X + w, Z - d), (X - w, Z - d)], "soil", .010, "#DCC7A4")
    fieldgate(k, -.30, .90, .56, .31, -2.05)
    with k.at(.585, 0, .937): k.sign("kuh", 0, .235, .46, .0)
    with k.at(X, 0, Z):
        k.block(-w, w, -d - .02, -d + .16); k.block(-w - .02, -w + .03, -d, d); k.block(w - .03, w + .02, -d, d)
        # a low wall of field stone, posts on it, boards between them
        for face, o, a in (("-z", d, w), ("-x", w, d), ("+x", w, d)):
            with k.on(face, o): k.wall(-a - .01, a + .01, 0, .20, BRICK, surf="stonewall", corners=.01)
            with k.on(face, o - .09), (low(k) if False else nullcontext()): k.poly([(-a, 0, 0), (a, 0, 0), (a, .20, 0), (-a, .20, 0)], [(0, 0), (1, 0), (1, .2), (0, .2)], "#FFFFFF", "stonewall", (0, 0, -1), ao=.7); k.poly([(-a, .20, 0), (a, .20, 0), (a, .20, .09), (-a, .20, .09)], [(0, 0), (1, 0), (1, .1), (0, .1)], "#FFFFFF", "stonewall", (0, 1, 0))
        rk = lambda x: H + rise * (1 - abs(x) / d) - .006
        if not k.far:
            with k.on("-z", d - .030):
                ladder(k, (-.34, .57, .022), (.30, .60, .022), .13, "#A08E78", 7); [k.box(.014, .05, .040, IRON, q, .505, 0, b=0) for q in (-.22, .18)]; wheel(k, .30, .135, .062, .135, .026, 8, "#8A6F54", lean=.12) if False else None
        with k.on("-z", d - .045): boarding(k, -w, w, .20, H, "wall", (), .080, (), .010, 2)
        with k.on("+z", -d + .038): k.poly([(-w, .20, 0), (w, .20, 0), (w, H, 0), (-w, H, 0)], [(0, 0), (1.2, 0), (1.2, .8), (0, .8)], "wall*.80", "planks", (0, 0, 1), ao=[.55, .55, .35, .35])
        for face, s in (("+x", 1), ("-x", -1)):
            with k.on(face, w - .045): boarding(k, -d, d, .20, rk, "wall", [fen(k, -.02 * s, .44, .24, .17, "dark", frame=OAK2, bars=(3, 1), sill=None, depth=.04)], .078, (0,), .010, 5 + s)
            with k.on("-x" if s > 0 else "+x", -w + .052): k.poly([(-d, .20, 0), (d, .20, 0), (d, H, 0), (0, H + rise, 0), (-d, H, 0)], [(0, 0), (.95, 0), (.95, .8), (.47, 1.4), (0, .8)], "wall*.80", "planks", (0, 0, 1), ao=[.6, .75, .5, .3, .35])
        for x in (-w + .035, 0, w - .035):   # the open front: posts with braces under a beam
            k.box(.062, H - .02, .062, OAK, x, .02, d - .035, b=.007 if k.near else 0, surf="timber", vert=True, wob=.003, keep=True); k.rock(x, 0, d - .035, .13, .05, .13, seed=int(x * 9) + 4, sub_=2) if k.near else None
            for s in (-1, 1):
                if abs(x + s * .1) < w: strut(k, (x, H - .20, d - .035), (x + s * .17, H - .015, d - .035), .036, .040, OAK, (0, 0, 1), k.near)
        k.bar((-w - .06, H + .005, d - .035), (w + .06, H + .005, d - .035), .066, .070, OAK, "timber", (0, 1, 0), .007 if k.near else 0, .003 if k.near else 0, .25, "", "flat", True); [k.bar((x, H + .035, d - .02), (x, H + .035, -d + .05), .050, .055, OAK2, "timber", (0, 1, 0), 0, 0, 9, "", False, True) for x in ((-w + .05, -.25, 0, .25, w - .05) if not k.far else (0,))]
        n = 9 if k.near else 3   # hay stored on the beams under the roof, hanging over the front
        r = random.Random(4); Q = [(-w + .06 + (W - .12) * i / n, r.uniform(-.018, .03), r.uniform(-.02, .03)) for i in range(n + 1)]
        for (a, ya, za), (b, yb, zb) in zip(Q, Q[1:]):
            k.poly([(a, H + .055 - ya, d - .10 + za), (b, H + .055 - yb, d - .10 + zb), (b, H + .20, d - .19 + zb), (a, H + .20, d - .19 + za)], [(a, 0), (b, 0), (b, .2), (a, .2)], HAY, "straw", (0, .2, 1), ao=[.8, .8, .9, .9]); k.poly([(a, H + .20, d - .19 + za), (b, H + .20, d - .19 + zb), (b, H + .32, d - .33), (a, H + .32, d - .33)], [(a, 0), (b, 0), (b, .2), (a, .2)], HAY, "straw", (0, .7, .7), ao=[.8, .8, .4, .4])
        k.poly([(-w, H + .05, d - .1), (w, H + .05, d - .1), (w, H + .05, -d), (-w, H + .05, -d)], [(0, 0), (1, 0), (1, .8), (0, .8)], "#8A7660", "planks", (0, -1, 0), ao=.35)
        # the rack: rungs lean out from the back wall, hay behind them
        for i in range(12 if k.near else 5 if not k.far else 0): x = -w + .10 + (W - .20) * i / (11 if k.near else 4); k.tube([(x, .30, -d + .10), (x, .60, -d + .24)], .0085, OAK2, 5, "timber")
        for y, z in ((.30, -d + .10), (.60, -d + .24)): lite(k, (-w + .06, y, z), (w - .06, y, z), .030, .030, OAK2, keep=not k.far)
        hayheap(k, 0, .40, -d + .155, W * .40, .19, 6, sz=.21); straws(k, 0, .05, .42, 50, 3, .016); hayheap(k, .28, .010, .02, .13, .045, 8)
        dach(k, W, D, H, rise, "roof", over=.12, ends=.085, barge=OAK2, rafters=OAK2, gap=.24, sag=.030, gutter=False, backlow=k.lod > 0)
        lampx = -w + .11
        if not k.far: k.tube([(0, H - .03, d + .045), (0, H + .01, d + .03)], .004, IRON, 4); k.lantern(0, H - .155, d + .045, .70)
        k.anchor("light", 0, H - .10, d + .05)
    # ---- the churns wait on their bench by the gate, a hollowed log full of water
    with k.at(-.80, 0, .62, ry=.0):
        k.block(-.22, .22, -.09, .09); slab(k, .44, .026, .17, "#A28E74", 0, .150, 0, "planks", keep=True); [slab(k, .030, .15, .14, OAK2, s * .17, 0, 0, "timber", hide="+y-y", keep=not k.far) for s in (-1, 1)]; [churn(k, a, b, .176, c) for a, b, c in ((-.125, .005, 1), (.0, -.01, 1.06), (.135, .012, .92)) if not k.far or a == 0]
    k.anchor("work", -.80, 0, .40); bucket(k, -.505, .60, ry=.6)
    trough(k, .62, -.760, .50, .15, .135, .02); pump(k, .64, -.862, 0, .42); salt(k, 1.27, .66)
    with k.at(1.02, 0, -.50): broadleaf(k, 27, 2.15, .092, first=.31, lean=.16, limbs=9, R=.73, angle=(1.30, .42), pics=("linden", "beech0", "linden"), size=.42, tones=(.84, 1.14), density=(.54, .40, .54)[k.lod], roots=.7)
    # ---- the meadow is used: a trodden track, molehills, cow pats, a boulder to rub against
    k.patch([(-.13, .60), (.14, .58), (.16, .36), (.02, .20), (-.22, .10), (-.52, .08), (-.66, .02), (-.66, .16), (-.46, .24), (-.24, .34)], "soil", .007, "#DCCBAA", wobble=.035) if not k.far else None
    if not k.far:
        for x, z, r in ((.88, .52, .070), (.99, .42, .052), (.80, .40, .040)): hayheap(k, x, -.006, z, r, r * .62, int(r * 900), "#C9AE8C", surf="soil")
        for x, z, r in ((.30, .36, .050), (.74, -.14, .044)): k.lathe([(r, 0), (r * .92, .010), (r * .62, .016), (r * .50, .024), (0, .026)], "#7A6644", 11, x, .001, z, surf="soil", cap=False, rough=.10)
    k.rock(1.24, 0, .10, .22, .20, .18, seed=8, sub_=5 if k.near else 3) if not k.far else None; k.block(1.13, 1.35, .01, .19)
    with k.level(1, 1):      # before there is a milk room: a hay cart stands there
        def hay(k): hayheap(k, 0, .0, 0, .225, .205, 5, sz=.62)
        with k.at(.10, 0, -.47, s=1.32): handcart(k, 0, 0, .35, load=hay)
        fork(k, (-.23, .01, -.24), (-.30, .52, -.42))
    with k.level(1, 2):
        for i, (x, y, z, ry) in enumerate(((.42, 0, -.60, .05), (.655, 0, -.585, -.06), (.53, .125, -.60, .02))): bale(k, x, y, z, .215, .125, .135, ry, HAY if i % 2 else "#EAD8A6*1.10", i + 1)
        k.block(.31, .77, -.68, -.50)
    # ---- level 2: the milk room
    with k.level(2):
        xm, zm, mw, md, mh, mr = .04, -.55, .52, .60, .80, .36; k.block(xm - mw / 2 - .02, xm + mw / 2 + .02, zm - md / 2 - .02, zm + md / 2 + .02); win = dict(frame="#E3DCCB", trim=SAND, bars=(2, 1), depth=.05)
        with k.at(xm, 0, zm):
            with k.on("+z", md / 2): wand(k, -mw / 2, mw / 2, 0, mh, "#EADFCB", [tuer(k, -.07, .035, .25, .66, "door", trim=SAND)], gable=(0, mh + mr, mw / 2), corners=.012); k.sign("milch", 0, mh + .035, .38, .012) if have("sign:milch") else None
            for face, hs in (("+x", [fen(k, 0, .42, .20, .24, 4, **win)]), ("-x", ())):
                with k.on(face, mw / 2): wand(k, -md / 2, md / 2, 0, mh, "#EADFCB", hs, corners=.012)
            with low(k), k.on("-z", md / 2):
                wand(k, -mw / 2, mw / 2, 0, mh, "#EADFCB", [fen(k, .06, .40, .17, .20, "dark", **win)], gable=(0, mh + mr, mw / 2), corners=.012); climber(k, [(-.20, .02), (-.19, .40), (-.13, .74), (-.02, .92)], "ivy", .15, .080, .04, seed=6) if not k.far else None
            for face, o, a in (("+x", mw / 2, md / 2), ("-z", md / 2, mw / 2), ("-x", mw / 2, md / 2)):
                with k.on(face, o + .014): k.wall(-a - .014, a + .014, 0, .13, BRICK, surf="stonewall", corners=0)
            with k.on("+z", md / 2 + .014): [k.wall(a, b, 0, .13, BRICK, surf="stonewall", corners=0) for a, b in ((-mw / 2 - .014, -.235), (.095, mw / 2 + .014))]; flaked(k, .185, .40, .13, .17, 4); k.walllamp(.185, .655, .72); k.anchor("light", .185, .66, .10)
            dach(k, md, mw, mh, mr, "roof", ry=PI / 2, over=.075, ends=.07, barge="#E0D6C2", rafters=OAK2, gap=.22, sag=.012, backlow=k.lod > 0); schlot(k, .10, mh + .12, -.12, .40, .10, pots=1)
        churn(k, .245, -.185, 0, 1.0); churn(k, .335, -.225, 0, .9) if not k.far else None; k.block(.19, .39, -.28, -.13)
    # ---- level 3: the cheese counter under its own little roof
    with k.level(3):
        x0, x1, zb, zf = .31, .76, -.80, -.42
        with k.at(.535, 0, -.50):
            k.block(-.215, .235, -.12, .14); slab(k, .43, .026, .23, "#B39873", 0, .335, 0, "planks", keep=True); k._flat(0, .19, .41, .29, 0, "wall", "planks", .085, 0, True); [k.box(.036, .815 if q < 0 else .72, .036, OAK2, s * .205, 0, q * .115, b=.004 if k.near else 0, surf="timber", vert=True, keep=q > 0 or not k.far) for s in (-1, 1) for q in (-1, 1)]
            k.awning(0, .84, .50, .36, ["door", "#E6DCC6"], drop=.13, z=-.135); slab(k, .39, .018, .10, "#A58B68", 0, .565, -.075, "planks", keep=not k.far); k._flat(0, .58, .40, .46, 0, "#A08B70", "planks", -.128, 0, True); plank_board(k, "hofkaese", 0, .235, .36, .088, .012)
            if not k.far:
                for x, y, z, r, c, cut in ((-.135, .361, .01, .058, "#D9A94E", False), (-.135, .394, .012, .052, "#E0BB6A", False), (.0, .361, .025, .062, "#C98A3C", True), (.135, .361, .0, .050, "#E9D9A8", False), (.135, .394, .004, .046, "#D9A94E", False)): cheese(k, x, y, z, r, .032, c, cut, 2.6)
                for i, x in enumerate((-.145, -.05, .05, .145)): cheese(k, x, .583, -.075, .042, .030 + .006 * (i % 2), ("#E0BB6A", "#C98A3C", "#E9D9A8", "#D9A94E")[i])
        trough_x = 0; k.anchor("shelf", .535, .38, -.42); k.anchor("work", .535, 0, -.20, PI)
    k.anchor("queue", 0, 0, .80, PI); k.anchor("tier", .62, 0, .28, name="kuehe", r=.46)
    k.tufts([(1.30, -.80), (1.33, .20), (-1.33, .30), (-1.30, .82), (.45, .84), (.95, .83), (-.40, .84), (.95, -.82), (.35, -.82), (-1.34, -.02), (1.05, -.48), (.20, .30), (.85, .45), (-.35, .25), (1.18, .12), (-.27, -.16), (.36, .60)]); salvia(k, [(.50, .55), (1.05, .30), (-1.15, .35), (1.2, -.2), (-.55, .82), (.80, .78), (.26, .04)], ("daisy", "daisy", "poppy"), .11)

# ---------- the sheep ----------
def cart_of_the_shepherd(k, x, z, ry=0, wall="#7F9088", roof="#8E9290"):
    """The shepherd's hut on wheels: boards, a rounded tin roof, a stove pipe, steps."""
    with k.at(x, 0, z, ry=ry):
        L, W, y, h = .56, .32, .15, .36; k.block(-L / 2, L / 2, -W / 2 - .03, W / 2 + .03); n = 7 if k.near else 4 if not k.far else 2; top = lambda t: .085 * math.sin(PI * t); hw = W / 2 + .025
        for sx in (-1, 1):
            for s in (-1, 1): wheel(k, sx * L * .32, .095, s * (W / 2 + .018), .095, .022, 8, "#6F4A35")
        k.box(L - .04, .040, W - .06, OAK2, 0, y - .042, 0, b=0, surf="timber", keep=True)
        with k.on("+z", W / 2): boarding(k, -L / 2, L / 2, y, y + h, wall, [fen(k, .10, y + .13, .13, .14, 4, frame="#E8E0CE", bars=(2, 1), sill=None, depth=.03)], .060, (), .008, 3)
        with k.on("-z", W / 2): boarding(k, -L / 2, L / 2, y, y + h, wall, (), .070, (), .008, 5)
        tp = lambda q: y + h + top(q / W + .5) - .006
        for face, s in (("-x", -1), ("+x", 1)):
            with k.on(face, L / 2): boarding(k, -W / 2, W / 2, y, tp, wall, [tuer(k, 0, y + .01, .17, .33, "door", step=False, frame="#E8E0CE", straps=False)] if s < 0 else (), .056, (0,), .008, 7)
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n; P = lambda t, xx: (xx, y + h + top(t) + .010 - .02 * (abs(t - .5) > .499), (t - .5) * 2 * hw); N = lambda t: norm((0, 1, (t - .5) * 1.7)); xx = L / 2 + .045; q = [P(t0, -xx), P(t0, xx), P(t1, xx), P(t1, -xx)]; k.poly(q, [(p[0], t0 if j in (0, 1) else t1) for j, p in enumerate(q)], roof, "metal", [N(t0), N(t0), N(t1), N(t1)]); k.poly([add(p, (0, -.012, 0)) for p in q[::-1]], [(p[0], p[2]) for p in q[::-1]], OAK2, "planks", (0, -1, 0))
            [k.poly([(e, P(t0, 0)[1] - .014, P(t0, 0)[2]), (e, P(t1, 0)[1] - .014, P(t1, 0)[2]), (e, P(t1, 0)[1], P(t1, 0)[2]), (e, P(t0, 0)[1], P(t0, 0)[2])], [(0, 0), (.1, 0), (.1, .02), (0, .02)], roof, "metal", (e, 0, 0)) for e in (-xx, xx)]
        if not k.far:
            k.tube([(.17, y + h + .05, -.07), (.17, y + h + .20, -.07)], .014, "#4F4A46", 7, "metal", keep=True); k.lathe([(.024, 0), (0, .018)], "#4F4A46", 8, .17, y + h + .205, -.07, surf="metal"); k.anchor("smoke", .17, y + h + .24, -.07)
            for i in range(2): slab(k, .085, .016, .15, "#8B745A", -L / 2 - .10 + .06 * i, .045 + .055 * i, 0, "planks", keep=True)
            k.tube([(L / 2 - .02, y - .02, 0), (L / 2 + .12, .06, .01), (L / 2 + .22, .022, .015)], .012, OAK2, 6, "timber")
@asset("schafweide", 2, 2, "farm", seed=41, colors=dict(wall="#E5DAC4", roof="#747B80", door="#5B7079"))
def schafweide(k):
    """A paddock inside a dry-stone wall, with the shepherd's little stone house. Level 2: a porch with the spinning wheel and dyed yarn.
    Level 3: the shepherd's hut on wheels with his cheeses. The sheep belong to the animals: the middle stays free."""
    calm(k); T_ = lambda *a, **o: tim(k, *a, **o); e = .905; g = .20
    stones(k, [(-g, e), (-e, e - .02), (-e - .01, -e), (e, -e - .01), (e, e - .01), (g, e)], .215, .115, 3, dips=(2.55, 5.42))
    for s in (-1, 1): k.box(.058, .40, .058, OAK2, s * (g - .015), 0, e, b=.006 if k.near else 0, surf="timber", vert=True, wob=.003, keep=True)
    fieldgate(k, -g + .02, e, .34, .26, 1.95); k.patch([(-.19, 1.0), (.19, 1.0), (.15, .45), (-.17, .45)], "gravel", .008, wobble=.03); signpost(k, "schaf", -.62, .985, .46, .235, 0) if False else None
    with k.at(-.565, 0, e + .063): k.sign("schaf", 0, .125, .46, .0) if have("sign:schaf") else None
    # ---- the stone house
    X, Z, W, D, H, rise = -.52, -.54, .64, .54, .84, .40; w, d = W / 2, D / 2; win = dict(frame="#E5DECE", trim=SAND, bars=(2, 1), depth=.06); k.block(X - w - .02, X + w + .02, Z - d - .02, Z + d + .02)
    with k.at(X, 0, Z):
        with k.on("+z", d): wand(k, -w, w, 0, H, BRICK, [k.door(-.10, .045, .29, .72, "door", glass=False, trim=SAND, frame=OAK, step=1, lamp=False, kind="board", tw=.034), fen(k, .20, .42, .15, .20, 4, **win), fen(k, 0, H + .10, .11, .13, "dark", frame=OAK2, bars=(1, 1), sill=None, depth=.04)], gable=(0, H + rise, w), surf="stonewall", reveal=LIME, ground=True)
        for face, hs in (("+x", [fen(k, -.02, .42, .19, .24, 7, **win)]), ("-x", ())):
            with k.on(face, w): wand(k, -d, d, 0, H, BRICK, hs, surf="stonewall", reveal=LIME)
        with low(k), k.on("-z", d): wand(k, -w, w, 0, H, BRICK, [fen(k, .05, .44, .18, .22, 1, **win)], gable=(0, H + rise, w), surf="stonewall", reveal=LIME)
        [k.box(.036, H - .01, .036, BRICK, q * (w - .0215), 0, z_ * (d - .0215), b=0, surf="stonewall", keep=True, wob=0) for q in (-1, 1) for z_ in (-1, 1)] if not k.far else None
        dach(k, D, W, H, rise, "roof", ry=PI / 2, over=.085, ends=.06, barge=OAK2, rafters=OAK2, gap=.20, sag=.020, surf="shingle", thick=.018, gutter=False, backlow=k.lod > 0); schlot(k, .14, H + .16, -.14, .42, .11, pots=1); k.walllamp(0, 0) if False else None
        with k.on("+z", d): k.walllamp(.085, .70, .75) if not False else None
    climb = [(.30 - .56, .05)]
    with k.at(X, 0, Z), k.on("+x", w): climber(k, [(-.20, .04), (-.205, .40), (-.17, .74)], "ivy", .14, .075, .035, seed=6)
    woolsack(k, -.115, -.62, .3, .25, .088, 2); woolsack(k, -.09, -.43, 1.2, .21, .080, 5); k.block(-.19, -.02, -.71, -.35)
    trough(k, .745, .06, .42, .16, .125, PI / 2 + .04); hayheap(k, .74, 0, -.26, .115, .085, 4) ; bucket(k, .60, -.12)
    with k.at(.620, 0, .54): broadleaf(k, 19, 1.72, .064, first=.36, lean=.24, limbs=8, R=.57, angle=(1.25, .40), pics=("beech1", "linden"), size=.33, tones=(.86, 1.18), density=(.62, .46, .62)[k.lod], roots=.6)
    k.anchor("work", .02, 0, -.40, -PI / 2)
    # ---- level 2: the porch where the wool is spun
    with k.level(2):
        zf = Z + d; z1 = zf + .27
        for x in (X - w + .02, X + w + .03): k.box(.044, .80, .044, OAK2, x, 0, z1 - .02, b=.005 if k.near else 0, surf="timber", vert=True, wob=.002, keep=True); strut(k, (x, .64, z1 - .02), (x + (.12 if x < X else -.12), .785, z1 - .02), .026, .028, OAK2, (0, 0, 1)); k.block(x - .03, x + .03, z1 - .05, z1 + .01)
        lite(k, (X - w - .03, .80, z1 - .02), (X + w + .08, .80, z1 - .02), .040, .046, OAK2, up=(0, 1, 0), keep=True); k.slope((X - w - .06, .805, z1 + .045), (X + w + .11, .805, z1 + .045), (X + w + .11, .935, zf + .0), (X - w - .06, .935, zf + .0), "roof", .016, "shingle")
        spinningwheel(k, X + .215, zf + .105, .35); k.tube([(X + .06, .725, z1 - .045), (X + w + .02, .725, z1 - .045)], .006, OAK2, 5, "timber")
        for i, c in enumerate(("#A4553F", "#C79A45", "#58708A", "#E9E0CC", "#6F8259")): skein(k, X + .085 + .057 * i, .728, z1 - .045, c, .135 + .012 * (i % 2))
        k.lathe([(.055, .115), (.062, .120), (.062, .134), (.0, .136)], "#8A6440", 11, X + .30, 0, z1 + .015, surf="timber", cap=False) if False else None; basket(k, X + .045 + .33, z1 + .06, .062, .055, .4, False)
        if k.near: [k.ball(.027, c, X + .375 + .030 * math.sin(i * 2.1), .055, z1 + .06 + .030 * math.cos(i * 2.1), seg=7, surf="straw") for i, c in enumerate(("#A4553F", "#E9E0CC", "#58708A"))]
        k.anchor("work", X + .22, 0, z1 + .10, PI)
    # ---- level 3: the shepherd's hut on wheels, cheeses on the table before it
    with k.level(3):
        cart_of_the_shepherd(k, .46, -.60, -.06)
        with k.at(.435, 0, -.335):
            k.block(-.16, .16, -.07, .07); slab(k, .30, .020, .13, "#A58B68", 0, .235, 0, "planks", keep=True); [strut(k, (s * .11, 0, q * .05), (s * .10, .235, -q * .05), .020, .020, OAK2) for s in (-1, 1) for q in (-1, 1)]; plank_board(k, "hofkaese", 0, .185, .24, .066, .010)
            for x, y, r, c, cut in ((-.095, .255, .044, "#EFE6CE", False), (-.095, .280, .040, "#E6D6AE", False), (.0, .255, .047, "#E6D6AE", True), (.095, .255, .040, "#EFE6CE", False)): cheese(k, x, y, 0, r, .025, c, cut, 2.7)
        k.anchor("shelf", .435, .28, -.33)
    k.anchor("queue", 0, 0, .80, PI); k.anchor("tier", .12, 0, .16, name="schafe", r=.36)
    k.tufts([(-.80, .80), (.80, .82), (-.84, .10), (.34, .82), (-.30, .84), (.84, .36), (-.25, -.84), (.86, -.84), (-.97, .97), (.95, .97), (-.86, -.12), (.52, .72)]); salvia(k, [(-.70, .45), (-.45, .72), (.40, .60), (-.80, .62), (.10, -.80), (.80, -.60)], ("daisy", "lavender", "daisy"), .12)

# ---------- the orchard ----------
def heap(k, x, y, z, w, d, ry, tones, r=.021, seed=1):
    """A crate full of apples: two layers of them, the upper one heaped up."""
    q = random.Random(seed); nx, nz = max(2, round(w / r / 2.05)), max(2, round(d / r / 2.05))
    with k.at(x, y, z, ry=ry):
        if not k.near: k.box(w, .030, d, tones[0], 0, 0, 0, b=0, surf="painted", hide="-y", keep=True); return
        k.box(w, .010, d, "#4A2A1C", 0, 0, 0, b=0, surf="painted", hide="-y")
        for l, (a, b) in enumerate(((nx, nz), (nx - 1, nz - 1))):
            for i in range(a):
                for j in range(b): k.ball(r * q.uniform(.92, 1.06), tones[int(q.random() * len(tones))], (i - (a - 1) / 2) * w / nx + q.uniform(-.002, .002), .012 + l * r * 1.25 + q.uniform(-.003, .003), (j - (b - 1) / 2) * d / nz + q.uniform(-.002, .002), sy=.92, seg=6, surf="painted")
def press(k, x, z, ry=0):
    """A fruit press: a basket of staves, the iron screw with its cross bar, a tray with a spout, the jug."""
    with k.at(x, 0, z, ry=ry):
        k.block(-.13, .13, -.11, .16); [strut(k, (s * .095, 0, q * .085), (s * .075, .135, q * .065), .028, .028, OAK2, keep=not k.far) for s in (-1, 1) for q in (-1, 1)]; k.lathe([(.120, .130), (.128, .136), (.128, .160), (.118, .160), (.116, .146)], "#8E6E4E", 14, surf="timber", cap=False, keep=True); k.disc(.118, "#7A4A2C", 0, .148, 0, 12, surf="painted", up=1); n = 15 if k.near else 8
        if k.far: k.lathe([(.085, .15), (.085, .32)], "#A9845C", 8, surf="planks", keep=True); return
        for i in range(n): a = 2 * PI * i / n; k.bar((math.sin(a) * .088, .150, math.cos(a) * .088), (math.sin(a) * .088, .320, math.cos(a) * .088), .028 * 15 / n, .010, tone("#A9845C", k.R, .86, 1.12), "timber", (math.sin(a), 0, math.cos(a)), 0, 0, 9, "", False, True)
        for y in (.185, .285): k.lathe([(.0975, 0), (.0975, .016)], IRON, 14, 0, y, 0, surf="metal", cap=False, keep=True)
        k.disc(.080, "#5A2F1E", 0, .30, 0, 10, surf="soil", up=1); k.lathe([(.076, 0), (.076, .024)], "#8E6E4E", 12, 0, .305, 0, surf="timber"); k.tube([(0, .32, 0), (0, .470, 0)], .011, IRON, 7, "metal", keep=True); k.lathe([(.022, 0), (.026, .010), (.022, .026)], IRON, 9, 0, .385, 0, surf="metal"); k.tube([(-.125, .400, .03), (.125, .400, -.03)], .0085, "#8E6E4E", 6, "timber", keep=True); k.tube([(0, .142, .12), (0, .138, .158)], .010, "#8E6E4E", 6, "timber")
        k.lathe([(.030, 0), (.040, .012), (.040, .052), (.022, .080), (.024, .094), (.019, .094)], "#C9BBA0", 11, 0, 0, .165, surf="painted", cap=False)
@asset("obstgarten", 2, 2, "farm", seed=43, colors=dict(wall="#B4A58C", roof="#7F6A58", door="#6B7F5E"))
def obstgarten(k):
    """A meadow with five old fruit trees (whitewashed trunks), a ladder, bee hives, baskets. The apples ripen at once, the cherries from
    level 2, the plums from level 3, when the fruit press stands by the gate."""
    calm(k); K = (.88, .22, .070)
    a = oldtree(k, -.55, -.50, 6, 1.42, .068, .46, .56, 8, ("beech1", "linden", "beech0"), .225, (.84, 1.16), 27, lean=.34, lime=.30, keep=K)      # low, wide, crooked
    b = oldtree(k, .10, -.60, 9, 1.76, .078, .58, .68, 9, ("linden", "beech1", "beech0"), .235, (.80, 1.10), 27, lean=.18, inc=(1.15, .35), lime=.34, keep=K)      # the oldest
    c = oldtree(k, .64, -.42, 15, 1.66, .054, .60, .50, 7, ("birch", "beech0", "birch"), .205, (.90, 1.20), 25, bark="#D9B9A6", lean=.14, inc=(.85, .28), keep=K)      # the cherry tree: slim, its limbs climb steeply
    d = oldtree(k, -.68, .16, 23, 1.22, .043, .42, .40, 6, ("beech0", "birch"), .185, (.76, 1.02), 24, lean=.42, inc=(1.0, .45), lime=.24, keep=K)      # the plum tree
    e = oldtree(k, .64, .16, 31, 1.08, .024, .50, .27, 5, ("beech0", "beech1"), .165, (.98, 1.26), 20, lean=.10, inc=(.95, .4), keep=K, wood=.8)      # a young one, tied to its stake
    k.tube([(.715, -.02, .175), (.708, .66, .165)], .015, "#9A8262", 7, "timber", keep=not k.far)
    if k.near: [k.tube([(.655, .50, .150), (.690, .515, .188), (.728, .50, .172), (.690, .490, .148)], .0060, "#A98F5E", 4, "straw", closed=True)]
    hang(k, a, apple, 20, 1); hang(k, b, lambda *q: apple(*q, ("#A2392A", "#8E2620", "#B0652F")), 20, 2); hang(k, e, lambda *q: apple(*q, ("#A3A544", "#B4A34A", "#8FA045")), 8, 3)
    def cherry(k, x, y, z, i, r):
        if not k.near: k.ball(.026, "#8A1C28", x, y, z, seg=5, surf="painted", keep=True); return
        for o in (-1, 1): k.ball(.0150, ("#8A1C28", "#A3222C", "#6E1622")[i % 3], x + o * .0145, y - .042 + .006 * o, z, seg=5, surf="painted", keep=True); k.tube([(x, y, z), (x + o * .0145, y - .034, z)], .0020, "#6D7F45", 3, keep=True)
    with k.level(2): hang(k, c, cherry, 26, 4)
    with k.level(3), k.glazed("satin"): hang(k, d, lambda k, x, y, z, i, r: k.ball(.0185 * (1 if k.near else 1.5), ("#4B3A5E", "#5A3F62", "#3F3654")[i % 3], x, y, z, sy=1.25, seg=7 if k.near else 5, surf="painted", keep=True), 18, 5)
    windfall(k, [(-.40, -.28), (-.30, -.42), (-.66, -.24), (.24, -.36), (-.05, -.42), (.14, -.44), (.00, -.30)], "#9A3524", .021, 3); windfall(k, [(.50, .30), (.76, .33)], "#A3A544", .021, 4)
    # ---- the gate with the name over it, the fence
    for i, (x, z, w, d, ry) in enumerate(((0, .80, .17, .12, .2), (.02, .60, .15, .12, 1.1), (-.03, .41, .16, .11, .4), (.01, .22, .14, .12, 2.0), (-.02, .04, .15, .11, .9), (.03, -.14, .13, .11, .1))):
        with k.at(x, .0, z, ry=ry): stone(k, w, .018, d, random.Random(i + 3)) if not k.far else None
    for s in (-1, 1): k.box(.060, 1.02, .060, OAK2, s * .265, 0, .90, b=.007 if k.near else 0, surf="timber", vert=True, wob=.003, keep=True); strut(k, (s * .265, .80, .90), (s * .14, .955, .90), .030, .032, OAK2, (0, 0, 1)); k.block(s * .265 - .04, s * .265 + .04, .86, .94)
    k.bar((-.36, .985, .90), (.36, .985, .90), .060, .056, OAK2, "timber", (0, 1, 0), .006 if k.near else 0, .003 if k.near else 0, .2, "", "flat", True); k.slope((-.37, 1.03, .985), (.37, 1.03, .985), (.37, 1.10, .90), (-.37, 1.10, .90), "roof", .012, "shingle"); k.slope((.37, 1.03, .815), (-.37, 1.03, .815), (-.37, 1.10, .90), (.37, 1.10, .90), "roof", .012, "shingle"); k.ridgetiles((-.375, 1.112, .90), (.375, 1.112, .90), "roof", .020, "shingle")
    if have("sign:obstgarten"): k.sign("obstgarten", 0, .885, .42, .915); k._flat(0, .885, .43, .11, 0, OAK2, "timber", .912, 0, False) if False else None; k.poly([(.215, .83, .914), (-.215, .83, .914), (-.215, .94, .914), (.215, .94, .914)], [(0, 0), (.5, 0), (.5, .12), (0, .12)], OAK2, "timber", (0, 0, -1)); [k.tube([(s * .17, .94, .915), (s * .17, .97, .905)], .004, IRON, 4) for s in (-1, 1)]
    pickets(k, (-.94, .92), (-.30, .92), .31, "wall", seed=2, posts=(1, 0)); pickets(k, (.30, .92), (.94, .92), .31, "wall", seed=3, posts=(0, 1)); pickets(k, (-.94, .90), (-.94, .36), .31, "wall", seed=4, posts=(0, 1)); pickets(k, (.94, .36), (.94, .90), .31, "wall", seed=5, posts=(1, 0))
    rails(k, [(-.94, .36), (-.95, -.93), (.95, -.93), (.94, .36)], .27, GREY2, 2, .64, 7, .013, .021, split=False)
    with k.at(-.235, 0, .885, ry=1.25): pickets(k, (0, 0), (.42, 0), .29, "wall", posts=(0, 0), seed=8)
    # ---- things people left there
    ladder(k, (.235, .0, -.26), (.105, 1.08, -.54), .15, "#B0946C", 9); k.block(.15, .32, -.32, -.20)
    beehive(k, -.76, .60, .5, "#86A19E"); beehive(k, -.52, .67, .25, "#C9A45A", 1)
    k.crate(.345, 0, .30, None, .20, .14, .10, .4); k.crate(.36, .102, .30, None, .20, .14, .10, .1) if not k.far else None; heap(k, .36, .165, .30, .17, .11, .1, ("#8E2620", "#9A3524", "#A9622E", "#A2392A"), .021) if not k.far else None; basket(k, .26, .12, .072, .070, .6); windfall(k, [(.24, .11), (.28, .13), (.26, .145)], "#B5402F", .024, 6) if False else None
    if k.near: [k.ball(.024, ("#B5402F", "#C0503A", "#B8883A")[i % 3], .26 + math.sin(i * 2.4) * .038 * (i > 0), .062 + .006 * (i == 0), .12 + math.cos(i * 2.4) * .036 * (i > 0), seg=8, surf="plaster") for i in range(7)]
    barrow(k, -.22, .16, 2.35, load=lambda k: [k.ball(.027, ("#B5402F", "#C0503A", "#A9B04A", "#B8883A")[i % 4], -.02 + math.sin(i * 2.4) * .021 * math.sqrt(i), .028 + .022 * (i < 4), math.cos(i * 2.4) * .015 * math.sqrt(i), seg=7, surf="plaster", keep=False) for i in range(16 if k.near else 6)])
    with k.level(2): k.crate(.80, 0, -.18, None, .20, .14, .09, 1.2); basket(k, .80, -.18, .06, .055, .2, True, y=.02); [k.ball(.0165, "#9C1F2C", .80 + math.sin(i * 2.4) * .011 * math.sqrt(i), .072, -.18 + math.cos(i * 2.4) * .011 * math.sqrt(i), seg=5) for i in range(14 if k.near else 0)]
    with k.level(3):
        press(k, .665, .62, -.35); k.crate(.43, 0, .665, None, .17, .13, .09, -.2); [k.lathe([(.015, 0), (.017, .004), (.017, .056), (.008, .072), (.008, .088), (0, .089)] if k.near else [(.017, 0), (.017, .056), (.007, .088)], ("#B87A2E", "#8E5A2A", "#C28A3A")[i % 3], 9, .43 + (i % 3 - 1) * .044, .018, .665 + (i // 3 - .5) * .048, surf="painted") for i in range(6 if not k.far else 0)]; k.anchor("shelf", .43, .10, .665); k.block(.34, .52, .59, .74)
    k.bench(-.40, .43, .10, .46) if False else None
    k.anchor("queue", 0, 0, .74, PI); k.anchor("work", .22, 0, -.10, PI); k.anchor("work", .09, 0, .16, -PI / 2); k.anchor("work", .45, 0, .02)
    k.tufts([(-.62, .04), (-.50, -.62), (.12, -.70), (.70, -.46), (.66, .20), (-.90, -.20), (.90, -.76), (-.20, -.86), (.36, -.84), (.90, .50), (-.88, .84), (.86, .84), (-.30, .74), (.34, .82), (-.88, -.84), (.22, .48)]); salvia(k, [(-.30, -.10), (.36, -.12), (-.42, -.84), (.32, -.60), (-.88, -.45), (.86, -.30), (-.16, .62), (.20, .70), (-.34, -.62)], ("daisy", "daisy", "poppy", "lavender"), .12)

# ---------- the forester ----------
def axe(k, p, q, color="#A8845A"):
    """An axe from its head p to the end of its handle q."""
    if k.far: return
    k.tube([p, lerp(p, q, .5), q], [.007, .0065, .0085], color, 6, "timber"); d = norm(sub(q, p)); s = norm(cross(d, (0, 0, 1))); n = norm(cross(s, d)); a = add(p, mul(d, .006)); f = lambda u, v, w: add(add(add(a, mul(s, u)), mul(d, v)), mul(n, w))
    for w in (1, -1): k.poly([f(.020, -.012, .008 * w), f(-.045, -.026, .001 * w), f(-.045, .030, .001 * w), f(.020, .014, .008 * w)], [(0, 0), (.1, 0), (.1, .05), (0, .05)], "#7F8486", "metal", mul(n, w))
def stub(k, x, z, h=.16, r=.10, seed=1):
    """A chopping block: bark all round, year rings on top, cuts from the axe."""
    k.block(x - r, x + r, z - r, z + r); k.lathe([(r * 1.18, -.01), (r * 1.03, .025), (r * .98, h * .6), (r, h)], "#E2D3BF", 13, x, 0, z, surf="bark", cap=False, keep=True, rough=.05); k.disc(r * .98, "#CDAE84", x, h, z, 13, surf="timber", up=1); k.lathe([(r * .5, 0), (r * .52, 0)], "#A9845C", 12, x, h + .001, z, surf="timber", cap=False) if k.near else None
def balcony_rail(k, x0, x1, y, z, h=.17, color=OAK2):
    """Boards with a cut-out waist between two rails."""
    for yy in (y + .02, y + h): lite(k, (x0, yy, z), (x1, yy, z), .026, .030, color, up=(0, 1, 0), keep=True)
    if k.far: k._flat((x0 + x1) / 2, y + h / 2, x1 - x0, h, z, color, "planks", 0, 0, False); return
    n = round((x1 - x0) / (.062 if k.near else .12))
    for i in range(n):
        x = x0 + (x1 - x0) * (i + .5) / n; w = (x1 - x0) / n * .43; P = [(-w, 0), (w, 0), (w * .45, h * .32), (w, h * .62), (w, h), (-w, h), (-w, h * .62), (-w * .45, h * .32)] if k.near else [(-w, 0), (w, 0), (w, h), (-w, h)]; c = tone(color, k.R, 1.05, 1.4); k.poly([(x + a, y + .02 + b * .92, z + .006) for a, b in P], [(b / .8, a / .8 + i * .3) for a, b in P], c, "timber", (0, 0, 1), two=True)
@asset("foersterhaus", 2, 2, "farm", seed=47, colors=dict(wall="#96704E", roof="#6C6459", door="#4F6B4A"))
def foersterhaus(k):
    """A log house at the edge of the wood: round logs with crossed corners, a boarded gable over the porch, a chimney of field stones, fire
    wood under the eaves. Level 2: the wood store and the saw-horse place. Level 3: the bird houses on their pole and the work bench."""
    calm(k); T_ = lambda *a, **o: tim(k, *a, **o); X, Z, W, D, P, H, rise = -.12, -.37, 1.10, .80, .13, .93, .86; w, d = W / 2, D / 2; PO = .33; zf = Z + d; win = dict(frame="#E0D6C0", bars=(2, 2), sill=OAK2, depth=.05); k.block(X - w - .05, X + w + .05, Z - d - .05, zf + .03)
    k.patch([(-.36, .99), (.02, .99), (.02, zf + PO + .06), (-.38, zf + PO + .06)], "paving", .014, wobble=.03)
    with k.at(X, 0, Z):
        for face, o, a in (("+z", d, w), ("+x", w, d), ("-z", d, w), ("-x", w, d)):
            with k.on(face, o + .010): k.wall(-a - .01, a + .01, 0, P + .01, BRICK, surf="stonewall", corners=0)
        with k.on("+z", d): logs(k, -w, w, P, H, [k.door(-.22, P + .005, .30, .73, "door", glass=False, frame=OAK, step=0, lamp=False, kind="board"), fen(k, .25, P + .31, .27, .31, 4, box="red", shutters="door", leaf="heart", **win)], "wall", seed=1, lim=lambda y: (H - .02 - y) * w / rise)
        for face, hs in (("+x", [fen(k, .16, P + .31, .24, .29, 6, **win)]), ("-x", [fen(k, -.20, P + .31, .22, .28, 0, **win)])):
            with k.on(face, w): logs(k, -d, d, P + .012, H, hs, "wall", seed=3 + len(face))
        with low(k) if k.lod else nullcontext(), k.on("-z", d): logs(k, -w, w, P, H, [fen(k, .10, P + .31, .24, .29, 2, **win)], "wall", seed=5, lim=lambda y: (H - .02 - y) * w / rise)
        # the gables: upright boards; in front a small balcony window with heart shutters and the name on the beam of the porch
        rk = lambda x: H + rise * (1 - abs(x) / w) - .008
        with k.on("+z", d + .008):
            boarding(k, -w, w, H - .01, rk, "wall*1.12", [fen(k, 0, H + .20, .23, .29, 7, frame="#E0D6C0", bars=(2, 2), sill=OAK2, depth=.04)], .076, (0,), .010, 4, (.82, 1.12)); T_((-w, H + .005), (w, H + .005), w=.060, t=.034)
            for s in (-1, 1): T_((s * .135, H + .19), (s * .135, H + .50), w=.030, t=.020); (k.shutter(s * .160, H + .195, s * .115, .295, "door", "heart") if not k.far else None)
            T_((-.17, H + .50), (.17, H + .50), w=.034, t=.026)
            if k.near: k.poly([(math.cos(2 * PI * i / 9) * .030, H + .635 + math.sin(2 * PI * i / 9) * .030, .018) for i in range(9)], [(math.cos(i) * .02, math.sin(i) * .02) for i in range(9)], "#1F1814", "timber", (0, 0, 1), ao=.5)
        with low(k) if k.lod else nullcontext(), k.on("-z", d + .014): boarding(k, -w, w, H - .03, rk, "wall*1.05", [fen(k, 0, H + .20, .22, .26, 5, frame="#E0D6C0", sill=OAK2, bars=(2, 1), depth=.04)], .086, (0,), .010, 8, (.82, 1.08))
        # ---- the porch: a deck on stones, two posts of peeled trunks with braces, the big roof runs over it
        yd = P + .0; z1 = d + PO; k.poly([(-w + .04, yd, z1), (w - .04, yd, z1), (w - .04, yd, d - .02), (-w + .04, yd, d - .02)], [(0, 0), (1.3, 0), (1.3, .45), (0, .45)], "#9C8468", "planks", (0, 1, 0)); k.bar((-w + .02, yd - .025, z1 - .012), (w - .02, yd - .025, z1 - .012), .050, .036, OAK2, "timber", (0, 0, 1), .005 if k.near else 0, .002 if k.near else 0, .25, "", "flat", True)
        for s in (-1, 0, 1): k.rock(s * (w - .09), 0, z1 - .05, .14, .12, .12, seed=s + 6, sub_=3) if not k.far else None
        slab(k, .40, .060, .14, "#FFFFFF", -.22, 0, z1 + .055, "ashlar", hide="-y", b=.012 if k.near else 0, keep=True)
        for s in (-1, 1):
            k.tube([(s * (w - .05), yd - .01, z1 - .045), (s * (w - .052), .52, z1 - .043), (s * (w - .05), H - .015, z1 - .045)], [.034, .030, .029], "#B08D66", 9, "timber", keep=True); k.block(X * 0 + s * (w - .05) - .035, s * (w - .05) + .035, z1 - .08, z1 - .01)
            k.tube([(s * (w - .052), H - .19, z1 - .045), (s * (w - .20), H - .015, z1 - .045)], .019, "#B08D66", 7, "timber", keep=k.near); k.tube([(s * (w - .095), H + .035, d - .02), (s * (w - .095), H + .035, z1 + .07)], .028, "#A17E58", 8, "timber", keep=True)
        k.tube([(-w + .012, H + .004, z1 - .045), (w - .012, H + .002, z1 - .045)], .032, "#A17E58", 9, "timber", keep=True); k.sign("foerster", 0, H + .112, .56, z1 - .035); T_((0, 0), (0, 0.001)) if False else None
        for s in (-1, 1): k.tube([(s * .30, H + .02, z1 - .045), (s * .30, H + rise * (1 - .30 / w) - .02, z1 - .045)], .020, "#A17E58", 7, "timber", keep=k.near)
        k.tube([(-.20, H + rise * .62, z1 - .045), (.20, H + rise * .62, z1 - .045)], .020, "#A17E58", 7, "timber", keep=k.near)
        k.tube([(0, H + rise - .055, d - .02), (0, H + rise - .055, z1 + .06)], .030, "#A17E58", 8, "timber", keep=True)
        balcony_rail(k, .02, w - .08, yd + .015, z1 - .045); k.tube([(.02, yd, z1 - .045), (.02, yd + .22, z1 - .045)], .020, "#B08D66", 7, "timber", keep=not k.far)     # the rail of the porch, open at the step
        # the bench under the window, the lantern, a broom, boots
        slab(k, .36, .024, .11, "#8C6A48", .25, yd + .135, d + .115, "timber", keep=not k.far); [slab(k, .030, .135, .10, OAK2, .25 + q * .14, yd, d + .115, "timber", hide="+y-y") for q in (-1, 1)]
        if not k.far:
            k.lantern(-.02, H - .19, d + .075, .72); k.tube([(-.02, H - .02, d + .02), (-.02, H - .02, d + .075), (-.02, H - .066, d + .075)], .005, IRON, 5); k.anchor("light", -.02, H - .13, d + .08)
            k.tube([(-.475, yd, d + .065), (-.462, yd + .50, d + .040)], .008, "#A8845A", 6, "timber"); k.lathe([(.030, 0), (.026, .055), (.010, .085)], "#D8BE7E", 9, -.477, yd, d + .067, surf="straw", cap=False)
            for q in (0, .055): k.box(.036, .070, .036, "#4A5A44", .035 + q, yd, d + .070, b=.006 if k.near else 0, surf="painted"); k.box(.036, .024, .070, "#4A5A44", .035 + q, yd, d + .088, b=.006 if k.near else 0, surf="painted")
        with k.at(0, 0, .5 * (PO - .02)): dach(k, D + PO - .02, W, H + .02, rise, "roof", ry=PI / 2, over=.135, ends=.105, barge=OAK2, rafters=OAK, gap=.22, sag=.030, surf="shingle", thick=.020, gutter=False, backlow=k.lod > 0)
        # ---- the chimney of field stones, outside on the left
        for ww, dd, y0, y1 in ((.24, .30, 0, .62), (.19, .22, .62, 1.62)): quader(k, ww, y1 - y0, dd, -w - .035 - ww / 2 + .06, y0, -.10, "stonewall")
        k.poly([(-w - .215, .62, .05), (-w - .165, .72, .01), (-w - .165, .72, -.21), (-w - .215, .62, -.25)], [(0, 0), (0, .1), (.3, .1), (.3, 0)], "#FFFFFF", "stonewall", (-1, .6, 0)) if not k.far else None; slab(k, .235, .045, .265, "#C9BDA6", -w - .070, 1.615, -.10, "ashlar", keep=True, b=.010); k.lathe([(.050, 0), (.043, .10), (.050, .11)], CLAY, 9, -w - .070, 1.665, -.10, surf="plaster", cap=False, keep=not k.far); k.anchor("smoke", -w - .070, 1.80, -.10)
        # ---- firewood under the eaves on the right
        with k.on("+x", w + .02):
            a, b = -.34, .30; [k.box(.034, .56, .034, OAK2, q, 0, .165, b=0, surf="timber", vert=True, keep=not k.far) for q in (a, b)]; k.box(b - a, .024, .15, OAK2, (a + b) / 2, .02, .09, b=0, surf="timber"); woodpile(k, a + .02, b - .02, .044, .38, .165, 7); holzseiten(k, a + .02, b - .02, .044, .365, .16); k.block(a, b, 0, .19)
    k.block(X - w - .20, X - w, Z - .26, Z + .06)
    # ---- the yard
    stub(k, .69, .43, .155, .092); axe(k, (.700, .163, .425), (.835, .345, .395)); [k.bar((.55 + q * .06, .022, .60 + (q % 2) * .05), (.66 + q * .04, .024, .66 + (q % 2) * .06), .042, .036, ("#C9A67A", "#B88F62", "#D2B793")[q % 3], "timber", (0, 1, .4 * q), 0, 0, 9, "", "flat") for q in range(4)] if not k.far else None
    q_ = random.Random(3); [k.box(.022, .005, .012, "#D9BC90", .69 + q_.uniform(-.20, .20), .004, .47 + q_.uniform(-.14, .20), b=0, surf="timber", ry=q_.uniform(0, 3)) for _ in range(12 if k.near else 0)]
    for x, z, sd, H_, R, n in ((-.78, -.78, 12, 1.62, .38, 17), (.70, -.77, 25, 1.14, .30, 12), (.90, -.50, 37, .46, .19, 6)):
        with k.at(x, 0, z): conifer(k, sd, H_, R, .030 * H_ / 1.4, .06, n if not k.far else round(n * .36), droop=.22, ragged=.22, power=.92)
    for x, z, s, c in ((-.80, -.55, 1.2, "#8E5B3A"), (-.75, -.60, .9, "#96643F"), (-.84, -.50, .7, "#8E5B3A"), (.86, -.42, 1.1, "#A34432"), (.92, -.47, .8, "#A34432")): shroom(k, x, z, s, c)
    [k.plant("fern", x, 0, z, s, s * .85, n=4, lean=.35) for x, z, s in ((-.88, -.20, .26), (-.86, .05, .22), (.93, -.30, .24), (.52, .02, .22))] if not k.far else None
    # ---- level 1: the saw horse by the path; from level 2 it stands before the wood store
    def sawhorse(k):
        for s in (-1, 1): [strut(k, (s * .11, 0, q * .085), (s * .11, .225, -q * .050), .026, .026, OAK2, keep=not k.far) for q in (-1, 1)]
        for q in (-1, 1): lite(k, (-.11, .055, q * .066), (.11, .055, q * .066), .020, .024, OAK2)
        k.tube([(-.23, .172, .0), (.22, .176, .0)], [.043, .040], "#D8C6AE", 9, "bark", keep=True); [k.disc(.0415, "#D2B793", 0, 0, 0, 9, surf="timber") if False else None for _ in ()]
        for s, x in ((-1, -.2305), (1, .2205)): k.poly([(x, .174 + math.sin(2 * PI * i / 9) * .042, math.cos(2 * PI * i / 9) * .042) for i in range(9)], [(math.cos(i * .7) * .05, math.sin(i * .7) * .02) for i in range(9)], "#D2B793", "timber", (s, 0, 0))
        k.tube([(.06, .216, -.12), (.06, .30, -.10), (.06, .30, .10), (.06, .216, .12)], .006, "#A5533E", 5) if k.near else None; k.bar((.06, .214, -.125), (.06, .214, .125), .016, .002, "#8E9496", "metal", (0, 1, 0), 0, 0, 9, "", "flat")
    with k.level(1, 1), k.at(-.72, 0, .58, ry=.5): k.block(-.23, .23, -.09, .09); sawhorse(k)
    with k.level(2):
        with k.at(-.725, 0, .70, ry=.08):   # the store: four posts, a shingled roof, logs to the top
            x0, x1 = -.215, .215; k.block(x0, x1, -.13, .13)
            for x in (x0 + .015, x1 - .015):
                for z, h in ((-.12, .74), (.12, .62))[1 if k.far else 0:]: k.box(.034, h, .034, OAK2, x, 0, z, b=.004 if k.near else 0, surf="timber", vert=True, keep=True)
            k.slope((x0 - .06, .60, .205), (x1 + .06, .60, .205), (x1 + .06, .785, -.185), (x0 - .06, .785, -.185), "roof", .016, "shingle"); lite(k, (x0 - .02, .615, .12), (x1 + .02, .615, .12), .030, .034, OAK2, keep=True); k.box(x1 - x0, .022, .24, OAK2, 0, .03, 0, b=0, surf="timber")
            with k.on("-z", .115): [k.bar((-x1 + .01, y, 0), (-x0 - .01, y, 0), .070, .012, tone("#8E8273", k.R, .85, 1.1), "timber", (0, 0, 1), 0, 0, 9, "", False, True) for y in ((.12, .215, .31, .405, .50) if not k.far else (.30,))]
            with k.on("+z", .0): woodpile(k, x0 + .035, x1 - .035, .052, .44, .095, 9)
            with k.on("+z", -.10): holzseiten(k, x0 + .035, x1 - .035, .052, .43, .19)
        with k.at(.78, 0, .80, ry=.35): k.block(-.16, .16, -.07, .07); sawhorse(k) if False else None
        # bundles of firewood, tied, ready to be fetched
        for i, (x, y, z, ry) in enumerate(((.60, .055, .84, .25), (.74, .055, .80, .15), (.67, .150, .82, .2))[2 if k.far else 0:]):
            with k.at(x, y if not k.far else .08, z, ry=ry, s=1.6 if k.far else 1):
                for j in range(7 if k.near else 1): a = j * 2 * PI / 6; o = (.036 * math.sin(a), .036 * math.cos(a)) if j < 6 else (0, 0); r = .0186 if k.near else .052; k.tube([(o[0], o[1], -.095), (o[0], o[1], .095)], r, ("#D8C6AE", "#C9A67A", "#CDB79A")[j % 3], 6 if k.near else 7, "bark" if j % 2 or not k.near else "timber", keep=not k.far); [k.poly([(o[0] + math.sin(b) * r, o[1] + math.cos(b) * r, z_) for b in (2 * PI * t / 6 for t in range(6))], [(math.sin(t) * .02, math.cos(t) * .02) for t in range(6)], "#D2B793", "timber", (0, 0, s_)) for z_, s_ in ((.0955, 1), (-.0955, -1))]
                if k.near: [k.lathe([(.0600, z_), (.0600, z_ + .010)], "#B0905C", 10, 0, 0, 0, surf="straw", cap=False) if False else k.tube([(math.sin(b) * .0585, math.cos(b) * .0585, z_) for b in (2 * PI * t / 10 for t in range(11))], .0045, "#B0905C", 4, "straw", keep=True) for z_ in (-.045, .045)]
        k.block(.52, .82, .70, .92); k.anchor("shelf", .67, .20, .82)
    with k.level(3):   # bird houses: a pole with three of them, a bench with the next one
        k.tube([(.885, -.02, .14), (.880, .70, .145), (.887, 1.32, .14)], [.026, .023, .020], "#B99B76", 8, "timber", keep=True); k.block(.85, .92, .10, .18)
        for y, ry, wl, rf in ((1.02, .1, "#8FA08C", "#6E4A3C"), (.80, 1.5, "#C2A06C", "#5E6E74"), (.62, -.9, "#A65F48", "#6C6459")): birdhouse(k, .885 + math.sin(ry) * .062, y, .14 + math.cos(ry) * .062, ry, 1.05, wl, rf)
        birdhouse(k, .887, 1.31, .14, .2, 1.35, "#D8C9A8", "#5F6F5C"); k.box(.60, .044, .17, "#A98B66", .0, 0, 0, b=0) if False else None
        with k.at(.62, 0, .135, ry=PI / 2 + .1):
            pass
        with k.at(.30, 0, .72, ry=-.12):
            k.block(-.19, .19, -.09, .09); slab(k, .36, .034, .16, "#A98B66", 0, .262, 0, "timber", keep=True); [strut(k, (s * .15, 0, q * .06), (s * .14, .262, q * .05), .030, .030, OAK2, keep=not k.far) for s in (-1, 1) for q in (-1, 1)]; slab(k, .30, .018, .11, OAK2, 0, .085, 0, "timber"); birdhouse(k, -.085, .296, 0, .25, 1.15, "#C9A67A", "#C9A67A"); birdhouse(k, .035, .296, -.02, -.2, .95, "#8FA08C", "#6E4A3C")
            if k.near: k.tube([(.09, .304, .045), (.155, .306, .015)], .007, "#A8845A", 5, "timber"); k.box(.016, .020, .045, IRON, .092, .297, .044, b=0, surf="metal", ry=.4); [k.bar((.10, .302 + .012 * i, -.055), (.175, .302 + .012 * i, -.045), .040, .010, "#D2B793", "timber", (0, 1, 0), 0, 0, 9, "", "flat") for i in range(3)]; birdhouse(k, .10, .103, 0, 0, .9, "#A65F48", "#6C6459")
        k.anchor("shelf", .30, .32, .72); k.anchor("work", .30, 0, .90, PI)
    k.anchor("queue", -.17, 0, .90, PI); k.anchor("work", .52, 0, .36, PI / 2)
    k.tufts([(-.93, .30), (-.50, .92), (.50, .94), (.93, .62), (.44, .20), (-.62, -.90), (.20, -.92), (-.95, .72), (.93, .92), (.05, .60), (-.92, -.35)]); salvia(k, [(-.42, .70), (.92, .34), (-.92, .92), (.30, -.88)], ("daisy", "poppy"), .11)

# ---------- the pond ----------
@asset("teich", 2, 2, "farm", seed=53, colors=dict(wall="#8A7157", roof="#6F655A", door="#5D7A72"))
def teich(k):
    """A village pond: an uneven shore of mud, stones and grass, a belt of reeds at the back, water lilies and duckweed, a landing stage with a
    rowing boat and a fishing rod, a duck house on stilts, an old willow whose twigs hang down. The water is a node of its own ("wasser"). The ducks belong to
    the animals: the middle stays free."""
    calm(k); sh = lambda a: .715 * (1 + .085 * math.sin(2 * a + 1) + .060 * math.sin(3 * a + 2.2) + .030 * math.sin(5 * a + .6) + .012 * math.sin(9 * a + 2)); N = (56, 24, 12)[k.lod]; q = random.Random(3); hy = lambda a: .036 + .012 * math.sin(4 * a + 1) + .008 * math.sin(7 * a)
    mud = lambda a: .045 + .050 * smooth((math.cos(a + .85) - .80) / .18) + .022 * smooth((math.sin(5 * a + 2) - .3) * 1.4)      # how wide the bare mud is: a place where the ducks climb out at the front left
    rings = [(lambda a: (min(.995, sh(a) + .235), -.012)), (lambda a: (min(.97, sh(a) + .060 + mud(a)), hy(a))), (lambda a: (sh(a) + mud(a), hy(a) * .90)), (lambda a: (sh(a) + mud(a) * .35, .023)), (lambda a: (sh(a) - .040, -.004))]; P = lambda f, a: (math.sin(a) * f(a)[0], f(a)[1], math.cos(a) * f(a)[0])
    for i in range(N):
        a, b = 2 * PI * i / N, 2 * PI * (i + 1) / N
        for j, (f, g) in enumerate(zip(rings, rings[1:])):
            sf, c = (("grass", "#FFFFFF"), ("grass", "#F0E6CE"), ("soil", "#CDB898*1.15"), ("soil", "#9C8A6C"))[j]; Z_ = LAYERS[sf]["size"]; p = [P(f, a), P(f, b), P(g, b), P(g, a)]; nn = [norm((math.sin(t) * o, 1, math.cos(t) * o)) for t, o in ((a, (.35, .1, -.25, -.4)[j]), (b, (.35, .1, -.25, -.4)[j]), (b, (.1, -.25, -.4, -.5)[j]), (a, (.1, -.25, -.4, -.5)[j]))]
            with k.having(finish="wet" if j == 3 else None, dirt=0 if j < 2 else .6): k.poly(p, [(v[0] / Z_, -v[2] / Z_) for v in p], c, sf, nn)
    W = .017   # the level of the water
    for x0, x1, z0, z1 in ((-.58, .58, -.42, .42), (-.42, .42, -.60, .60)): k.block(x0, x1, z0, z1)
    # ---- the water: brown and shallow at the edge, dark green in the middle, darkest under the reeds; small waves bend what it mirrors
    WV = ((21, 9, .3, .030), (-13, 24, 1.7, .026), (34, -19, 4.1, .020), (6, 41, 2.6, .018)); wn = lambda x, z: norm((sum(c * u * .0366 * math.cos(u * x + v * z + h) for u, v, h, c in WV), 1, sum(c * v * .0366 * math.cos(u * x + v * z + h) for u, v, h, c in WV)))
    with k.part("wasser", (0, W, 0)), k.having(finish="glass", dirt=0, moss=0):
        f = ((1.0, .965, .925, .88, .83, .77, .70, .62, .53, .43, .32, .20, .09) if k.near else (1.0, .88, .60) if not k.far else (1.0,)); col = [blend("#35463A", "#4C4C38", (t - .34) / .66 if t > .34 else 0) for t in f]; n = N if not k.far else 10; tw = lambda a, t: a + .05 * math.sin(3 * a + t * 9) * (1 - t); R_ = lambda a, t: (math.sin(tw(a, t)) * sh(a) * t, W, math.cos(tw(a, t)) * sh(a) * t)
        for i in range(n):
            a, b = 2 * PI * i / n, 2 * PI * (i + 1) / n
            for j in range(len(f)):
                p = [R_(a, f[j]), R_(b, f[j])] + ([R_(b, f[j + 1]), R_(a, f[j + 1])] if j + 1 < len(f) else [(0, W, 0)]); A = [max(.30, (.96 - .10 * (1 - min(1, math.hypot(v[0], v[2]) / .7))) * (1 - .52 * smooth((-v[2] - .18 + .22 * v[0] * v[0]) / .38))) for v in p]; k.poly(p, k.cell("white", .4, .4, .6, .6)[:len(p)], col[j], "art", [wn(v[0], v[2]) if k.near else (0, 1, 0) for v in p], ao=A)
    if k.near: k.anim("wasser", "bob", "y", 1.1, .0022)
    # ---- duckweed that the wind has driven under the reeds
    if not k.far:
        for x, z, w, t in ((-.36, -.46, .24, .2), (-.20, -.52, .20, 1.4), (.20, -.50, .22, 2.3), (.42, -.40, .24, .7), (-.50, -.30, .20, 2.9), (.56, -.22, .17, 1.9), (.06, -.55, .19, .4), (.31, -.38, .17, 1.1))[:8 if k.near else 5]:
            u, v = math.cos(t) * w / 2, math.sin(t) * w / 2; k.poly([(x - u + v, W + .0045, z + v + u), (x + u + v, W + .0045, z - v + u), (x + u - v, W + .0045, z - v - u), (x - u - v, W + .0045, z + v - u)], k.cell("moss"), "#C6E07A*1.35", "leaf", (0, 1, 0), ao=.9)
    # ---- stones: three groups, half in the water, and a few alone
    if not k.far:
        for a, n, w in ((5.42, 6, .15), (2.02, 4, .14), (3.95, 5, .13), (1.28, 3, .11), (.05, 2, .09), (4.72, 2, .10), (6.10, 2, .08), (2.75, 2, .10))[:8 if k.near else 4]:
            for i in range(n):
                b = a + (i - (n - 1) / 2) * .115 + q.uniform(-.04, .04); o = q.uniform(-.075, .085); s_ = w * (1.35 if i == n // 2 else q.choice((.42, .55, .75, .95))); x, z = math.sin(b) * (sh(b) + o), math.cos(b) * (sh(b) + o); y = .004 if o < 0 else .020
                if s_ > .13: k.rock(x, y - .02, z, s_ * 1.25, s_ * .85, s_, seed=i + int(a * 9), sub_=4 if k.near else 2)
                else:
                    with k.at(x, y - .012, z, ry=q.uniform(0, 3), rx=q.uniform(-.16, .16), rz=q.uniform(-.1, .1)): stone(k, s_, s_ * q.uniform(.40, .70), s_ * q.uniform(.62, .92), q)
    # ---- a belt of reeds along the back, thinner towards its ends; a few bulrushes stand above it
    n = (58, 26, 9)[k.lod]
    for i in range(n):
        u = (i + q.random()) / n; a = 1.72 + 3.0 * u; d = math.sin(PI * u) ** .5 * (.62 + .38 * math.sin(a * 9 + 1) * math.sin(a * 4)); row = q.uniform(-.13, .075)
        if d < .30 or abs(a - 3.95) < .10: continue
        o = sh(a) + row; hh = (.30 + .34 * d) * q.uniform(.78, 1.22) * (1.05 if row > 0 else .9); low_ = q.random() < .82; k.plant("reed", math.sin(a) * o, -.02, math.cos(a) * o, hh * .40 * (1, 1.35, 2.6)[k.lod], hh * (1 if not k.far else 1.1), n=2 if k.near else 1, lean=q.uniform(.08, .30), crop=(0, 0, 1, .66) if low_ and not k.far else (0, 0, 1, 1), color=tone("#FFFFFF", q, .82, 1.10), ry=q.uniform(0, 3), wind=1.2)
    for a, o, hh in ((2.30, .03, .56), (2.36, .05, .64), (2.72, -.03, .60), (2.78, .02, .52), (3.30, .04, .70), (3.36, -.02, .61), (3.42, .05, .56), (4.30, .02, .55), (4.36, .05, .47))[:9 if k.near else 0]:
        x_, z_ = math.sin(a) * (sh(a) + o), math.cos(a) * (sh(a) + o); lx, lz = q.uniform(-.06, .06), q.uniform(-.06, .06); T_ = [(x_, 0, z_), (x_ + lx * .4, hh * .55, z_ + lz * .4), (x_ + lx, hh, z_ + lz)]; k.tube(T_, .0040, "#8B8F55", 4, "timber", keep=True); u, v = lerp(T_[1], T_[2], .55), lerp(T_[1], T_[2], .86); k.tube([u, lerp(u, v, .08), lerp(u, v, .92), v], [.005, .0118, .0112, .004], "#5A3D2A", 6, "straw", keep=True)
    # ---- plants on the shore: grass that hangs over the water, loosestrife, a fern in the shade of the willow
    for i in range((30, 14, 0)[k.lod]):
        a = 4.55 + 4.75 * (i + q.uniform(-.35, .35)) / (30 if k.near else 14)
        if -.05 < (a - 6.2832) < .66 or math.cos(a + .85) > .93 or q.random() < .2: continue      # the landing stage, the mud
        o = sh(a) + mud(a) + q.uniform(.0, .055); hh = q.uniform(.07, .16); k.plant(("grass0", "grass1", "grass0", "grass2")[i % 4], math.sin(a) * o, hy(a) * .7, math.cos(a) * o, hh * 1.5, hh, n=2, lean=.35, wind=.8)
    if not k.far: [k.plant("lavender", math.sin(a) * (sh(a) + .07), .02, math.cos(a) * (sh(a) + .07), .17, hh, n=2, color="#F0B8E0*1.1") for a, hh in ((1.62, .27), (1.50, .23), (4.95, .28), (5.07, .22), (4.60, .24))]; [k.plant("fern", x, 0, z, .19, .15, n=3, lean=.45) for x, z in ((-.60, -.86), (-.90, -.62))]
    with k.at(-.720, 0, -.700): broadleaf(k, 33, 1.85, .082, first=.30, lean=.34, limbs=11, R=.66, angle=(1.15, .45), pics=("shrub", "birch", "shrub"), size=.32, tones=(.92, 1.24), density=(.80, .55, .70)[k.lod], droop=.42, roots=.7)
    # ---- water lilies
    def pad(x, z, r, ry, c):
        n = 9 if k.near else 6; p = [(x, W + .004, z)] + [(x + math.sin(ry + .28 + (2 * PI - .56) * i / (n - 1)) * r, W + .0055 + .0025 * math.sin(i * 1.9), z + math.cos(ry + .28 + (2 * PI - .56) * i / (n - 1)) * r) for i in range(n)]
        for a, b in zip(p[1:], p[2:]): k.poly([p[0], a, b], [(.5, .5), (.6, .5), (.6, .6)] if False else [((v[0] - x) * 1.2, (v[2] - z) * 1.2) for v in (p[0], a, b)], c, "leafskin" if False else "plaster", (0, 1, 0), wear=0)
    def lily(x, z, s, c):
        for n, r, y, up in ((8, .044, .006, .35), (7, .030, .013, .9)):
            for i in range(n): a = 2 * PI * i / n + (n == 7) * .4; d = (math.sin(a), 0, math.cos(a)); e = (d[2], 0, -d[0]); m = add((x, W + y * s, z), mul(add(d, (0, up * .5, 0)), r * .55 * s)); t = add((x, W + y * s, z), mul(add(d, (0, up, 0)), r * s)); k.poly([(x, W + y * s, z), sub(m, mul(e, .010 * s)), t, add(m, mul(e, .010 * s))], [(0, 0), (.02, .02), (0, .05), (-.02, .02)], c, "plaster", (d[0] * -.2, 1, d[2] * -.2), two=True)
        k.ball(.009 * s, "#D9A93A", x, W + .016 * s, z, seg=6)
    if not k.far:
        for x, z, r in ((-.42, .16, .066), (-.31, .23, .055), (-.35, .07, .046), (-.50, .24, .050), (-.27, .34, .040), (-.22, .15, .048), (-.44, .30, .034), (-.52, .10, .040), (.36, -.24, .054), (.46, -.16, .046), (.28, -.16, .038), (.42, -.30, .040)): pad(x, z, r, q.uniform(0, 6), tone(("#5F7F46", "#6E7F42", "#7A6B40")[int(q.random() * 2.4)], q, .82, 1.12))
        if k.near: lily(-.335, .150, .95, "#F0E3E0"); lily(-.465, .200, .75, "#E2B3B8"); lily(.405, -.195, .85, "#F0E3E0")
    # ---- the landing stage and the boat
    with k.at(.30, 0, .66, ry=.16):
        L, w = .60, .25; y = .100; n = 11 if k.near else 1
        for i in range(n): z = L / 2 - L * (i + .5) / n; e = q.uniform(-.012, .012) if k.near else 0; k.box(w + e, .016, L / n - (.006 if k.near else 0), tone("#9C8A74", q, .84, 1.12) if k.near else "#9C8A74", e / 2, y, z, b=0, surf="timber" if k.near else "planks", ry=q.uniform(-.02, .02) if k.near else 0, keep=True)
        for s in (-1, 1): lite(k, (s * .085, y - .014, L / 2 - .01), (s * .085, y - .014, -L / 2 + .01), .030, .028, OAK2, up=(0, 1, 0), keep=True); [k.tube([(s * (w / 2 - .005), -.02, z), (s * (w / 2 - .005), y + (.13 if z < -.2 else .02), z)], .017, "#7B6A56", 7, "timber", keep=not k.far) for z in (-L / 2 + .03, 0, L / 2 - .05)]
        k.tube([(w / 2 - .005, y + .085, -L / 2 + .03), (w / 2 + .005, y + .090, -L / 2 + .03)], .021, "#C8B48C", 7, "straw") if k.near else None; bucket(k, -.07, .16, y + .016) if k.near else None
    with k.at(.565, 0, .235, ry=-.62):
        k.block(-.26, .26, -.11, .11); n = 9 if k.near else 5 if not k.far else 3; hw = lambda t: .108 * (1 - abs(2 * t - .92) ** 2.6 * (.92 if t > .46 else .50)); kl = lambda t: W + .006 + .035 * abs(2 * t - 1) ** 3; gy = lambda t: W + .074 + .034 * abs(2 * t - .9) ** 2; ZZ = lambda t: -.26 + .52 * t; cc = "#5F7F88"
        sec = lambda t, f=1.0: [(-hw(t) * f, gy(t), ZZ(t)), (-hw(t) * .80 * f, W + .030 + (kl(t) - W), ZZ(t)), (0, kl(t), ZZ(t)), (hw(t) * .80 * f, W + .030 + (kl(t) - W), ZZ(t)), (hw(t) * f, gy(t), ZZ(t))]
        with k.at(ry=PI / 2):
            for i in range(n):
                A, B = sec(i / n), sec((i + 1) / n)
                for j in range(4):
                    p = [A[j], B[j], B[j + 1], A[j + 1]]; u = [(v[2] / .8, j * .08 + .08 * (e > 1)) for e, v in enumerate(p)]; c = norm(cross(sub(p[1], p[0]), sub(p[3], p[0]))); out = (sum(v[0] for v in p), -.3, 0); c = c if dot(c, out) > 0 else mul(c, -1); k.poly(p, u, cc if j in (0, 3) else cc + "*.8", "planks", c); k.poly([add(v, mul(c, -.007)) for v in p], u, "#A58B68", "planks", mul(c, -1), ao=.7)
                for j in (0, 4): k.bar(add(A[j], (0, .002, 0)), add(B[j], (0, .002, 0)), .014, .012, "#D9CDB4", "painted", (0, 1, 0), 0, 0, 9, "", False, True) if not k.far else None
            t = 1; e = sec(0); k.poly(e, [(v[0], v[1]) for v in e], cc, "planks", (0, 0, -1), two=True)
            if not k.far:
                for t in (.24, .56): k.box(hw(t) * 1.86, .012, .055, "#A58B68", 0, gy(t) - .020, ZZ(t), b=0, surf="timber")
                for s in (-1, 1): k.tube([(s * .035, gy(.3) - .004, -.20), (s * .05, gy(.8) + .006, .20)], .0065, "#B0946C", 5, "timber"); k.bar((s * .032, gy(.2) - .004, -.255), (s * .035, gy(.3) - .004, -.17), .034, .006, "#B0946C", "timber", (0, 1, 0), 0, 0, 9, "", "flat")
    if k.near: ropeline(k, (.425, .185, .375), (.455, .10, .305), .02, .0045)
    # ---- the duck house on its stilts, with a ramp down to the water
    with k.at(-.10, 0, -.36, ry=.35):
        y = .115; k.block(-.12, .12, -.11, .13); [k.tube([(s * .085, -.02, t * .07), (s * .082, y, t * .068)], .013, "#7B6A56", 6, "timber", keep=not k.far) for s in (-1, 1) for t in (-1, 1)]; slab(k, .25, .016, .24, "#A08C72", 0, y, .015, "planks", keep=True); h, r = .115, .075; b0 = y + .016
        with k.on("+z", .075): boarding(k, -.090, .090, b0, lambda x: b0 + h + r * (1 - abs(x) / .090), "wall", [hatch(k, 0, b0 + .006, .070, .095, "door", hay=False, leaves=(0, 0))], .046, (0,), .006, 3); k.poly([(math.cos(2 * PI * i / 8) * .012, b0 + h + .028 + math.sin(2 * PI * i / 8) * .012, .012) for i in range(8)], [(0, 0), (.01, 0), (.02, .01), (.02, .02), (.01, .03), (0, .03), (-.01, .02), (-.01, .01)], "#1F1814", "timber", (0, 0, 1), ao=.5) if k.near else None
        with k.on("-z", .075): boarding(k, -.090, .090, b0, lambda x: b0 + h + r * (1 - abs(x) / .090), "wall", (), .05, (0,), .006, 4)
        for face in ("+x", "-x"):
            with k.on(face, .090): boarding(k, -.075, .075, b0, b0 + h, "wall", (), .05, (), .006, 5)
        with k.at(0, 0, 0): dach(k, .15, .18, b0 + h, r, "roof", ry=PI / 2, over=.030, ends=.028, barge=None, rafters=None, sag=0, surf="shingle", thick=.012, gutter=False, backlow=k.lod > 0)
        k.bar((0, W - .01, .285), (0, y + .012, .130), .070, .010, "#A08C72", "planks", (0, 1, .5), 0, 0, 9, "", False, True)
    k.bench(-.80, .80, 2.55, .44) if False else None
    # ---- a fishing rod on the landing stage, its float on the water
    if not k.far:
        k.tube([(.235 - .335 * t, .118 + .70 * t - .218 * t ** 3, .72 - .47 * t) for t in (i / 8 for i in range(9))] if k.near else [(.235, .118, .72), (.07, .45, .485), (-.10, .60, .25)], [.0085, .0025], "#8A6A3C", 5, "timber", keep=True); k.tube([(.20, .11, .66), (.200, .215, .668)], .006, OAK2, 5, "timber")
        if k.near: k.tube([(-.10, .60, .25), (-.13, W, .16)], .0012, "#D8D6CC", 3, "painted", keep=True); k.ball(.012, "#A8332A", -.13, W + .008, .16, sy=1.3, seg=7); k.ball(.008, "#EDE6D6", -.13, W + .022, .16, seg=6)
    # ---- the meadow around it
    k.tufts([(.90, .88), (-.90, .84), (.93, .34), (.12, .95), (-.34, .90), (-.92, .30), (.58, .90), (.93, -.30)], ("grass0", "grass1", "grass2"), h=.12); salvia(k, [(-.84, .66), (.92, -.56), (.80, .74), (-.18, .93), (.90, .56), (-.90, -.20)], ("daisy", "poppy", "daisy"), .13)
    cushions(k, [(.80, .16, -.78, .17), (.68, .12, -.88, .13), (.90, .11, -.66, .12), (.82, .30, -.84, .12), (.90, .12, -.90, .11)], ("birch", "shrub"), .19, (.80, .10, -.80), (.80, 1.12), 15, 5, loose=.4)
    k.anchor("tier", 0, W, .10, 0, name="enten", r=.30); k.anchor("read", .30, 0, .93, PI) if False else None
