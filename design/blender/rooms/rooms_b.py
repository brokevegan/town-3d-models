"""Kitchen, bathroom, the garden behind the house, and the vehicles and tools of farm and street.
Who lives here: people who bake their own bread, cook on an old enamel range and grow their vegetables behind the house. Cream and sage,
beech and brass, now and then a warm red; everything is used every day and well looked after."""
import functools, math
from rkit import *

RED, SAGE, BUTTER = "#96413A", "#7F978A", "#E6D5AC"
TAU = 2 * math.pi

# ---------- helpers of this file ----------
@contextmanager
def scaled(**f):
    """The pictures of these surfaces f times as large: smooth lacquer without brush marks (painted=10), a finer grain for small wood (timber=.5)."""
    old = {n: kit.LAYERS[n] for n in f if n in kit.LAYERS}
    for n, v in old.items(): kit.LAYERS[n] = dict(v, size=v["size"] * f[n])
    try: yield
    finally: kit.LAYERS.update(old)
def loop(k, pts, r, color, seg=8, surf="painted"):
    """A closed ring through the points, without the gap a tube leaves where it begins."""
    a = len(k.polys); k.tube([pts[-1], *pts, pts[0], pts[1]], r, color, seg, surf, closed=True, keep=True); b = len(k.polys); assert b - a == seg * (len(pts) + 2); del k.polys[b - seg:b]; del k.polys[a:a + seg]
def bands(k, pts, place, low, high, n=10, v0=None, v1=None, normal=None, surf="painted"):
    """A convex flat shape whose colour goes from low to high: glass and mirrors look deep with it. pts: (u, v) in the shape, place(u, v): point in space."""
    v0 = min(v for _, v in pts) if v0 is None else v0; v1 = max(v for _, v in pts) if v1 is None else v1
    def cut(P, at, s):
        out = []
        for (a, b), (c, d) in zip(P, P[1:] + P[:1]):
            p, q = (b - at) * s >= 0, (d - at) * s >= 0
            if p: out.append((a, b))
            if p != q: f = (at - b) / (d - b); out.append((a + (c - a) * f, at))
        return out
    for i in range(n):
        P = cut(cut(list(pts), v0 + (v1 - v0) * i / n, 1), v0 + (v1 - v0) * (i + 1) / n, -1)
        if len(P) > 2 and max(p[1] for p in P) - min(p[1] for p in P) > 1e-5: k.poly([place(*p) for p in P], P, mixc(low, high, (i + .5) / n), surf, normal)
def washing(k, x, y, z, rx, ry, rz, color, seed=0, seg=20, rings=11, surf="jersey"):
    """A crumpled piece of washing: soft ridges and hollows run over it, no smooth ball."""
    s, c = math.sin(seed * 1.7), math.cos(seed * 1.7)
    def f(a, b, d): u = a * c + d * s; v = d * c - a * s; w = math.sin(u * 5.2 + 2.6 * noise3(a * 1.6 + seed, b * 1.6, d * 1.6) + b * 1.8); g = math.sin(v * 7 + 3 * noise3(d * 2 + seed, a * 2, b * 2)); q = .84 + .13 * abs(w) ** .7 * (1 if w > 0 else -.55) + .05 * g; return (x + a * rx * q, y + b * ry * (q + .06 * w), z + d * rz * q)
    ball_(k, f, color, seg, rings, surf)
def rrect(w, h, r, n=2, m=4, y=0):
    """A rounded rectangle seen from the front, anticlockwise from the lower left corner. m: steps per corner, n: per side."""
    out = []; C = [(-1, -1, 180), (1, -1, 270), (1, 1, 0), (-1, 1, 90)]; arc = lambda q: [(q[0] * (w / 2 - r) + r * math.cos(math.radians(q[2] + 90 * i / m)), y + q[1] * (h / 2 - r) + r * math.sin(math.radians(q[2] + 90 * i / m))) for i in range(m + 1)]
    for i, q in enumerate(C): a = arc(q); out += a; e = arc(C[(i + 1) % 4])[0]; out += [(a[-1][0] + (e[0] - a[-1][0]) * j / n, a[-1][1] + (e[1] - a[-1][1]) * j / n) for j in range(1, n)]
    return out
def oval(w, d, n=24, e=2.0, x=0, z=0):
    """A ring seen from above, anticlockwise from the right: e 2 = ellipse, 3 to 5 = more and more a rounded box."""
    f = lambda v: math.copysign(abs(v) ** (2 / e), v); return [(x + w / 2 * f(math.cos(TAU * i / n)), z - d / 2 * f(math.sin(TAU * i / n))) for i in range(n)]
def loft(k, R, color, surf="painted", angle=60, cap0=False, cap1=False, wear=None, closed=True, two=False, flip=False):
    """A skin over rings of points (all the same number, anticlockwise seen from the side the rings run to): bodies of cars, tubs, fruit, animals."""
    n = len(R[0]); V = [p for r in R for p in r]; F, U = [], []; m = n if closed else n - 1; A = [0]; H = [0]; big = max(R, key=lambda r: math.dist(r[0], r[n // 2]))
    for j in range(n): A.append(A[-1] + math.dist(big[j], big[(j + 1) % n]))
    for a, b in zip(R, R[1:]): H.append(H[-1] + max(math.dist(p, q) for p, q in zip(a, b)))
    for i in range(len(R) - 1):
        for j in range(m): j2 = (j + 1) % n; f = [i * n + j, i * n + j2, (i + 1) * n + j2, (i + 1) * n + j]; u = [(A[j], H[i]), (A[j + 1], H[i]), (A[j + 1], H[i + 1]), (A[j], H[i + 1])]; F.append(f[::-1] if flip else f); U.append(u[::-1] if flip else u)
    for on, r, back in ((cap0, 0, True), (cap1, len(R) - 1, False)):
        if on:
            c = len(V); V.append(tuple(sum(p[i] for p in R[r]) / n for i in range(3))); ax = [max(p[i] for p in R[r]) - min(p[i] for p in R[r]) for i in range(3)]; o = sorted(range(3), key=lambda i: -ax[i])[:2]
            for j in range(n): f = [r * n + j, r * n + (j + 1) % n, c]; f = f[::-1] if back != flip else f; F.append(f); U.append([(V[q][o[0]], V[q][o[1]]) for q in f])
    k.soft(V, F, color, surf, U, angle, [w for r in range(len(R)) for w in [wear[r]] * n] + [0, 0] if wear else None, two=two)
def printed(k, P, name, ru, rv, color="#FFFFFF", two=True, hem=None):
    """A cloth with a printed picture (karo, stripes, towel ...) from rows of points; the picture repeats ru times across and rv times up
    (the number of steps must be a multiple of it)."""
    X, Y, cw, ch = layout.B[name]; nz, nx = len(P) - 1, len(P[0]) - 1; nn = lambda a, b: norm(cross(sub(P[a][min(nx, b + 1)], P[a][max(0, b - 1)]), sub(P[min(nz, a + 1)][b], P[max(0, a - 1)][b])))
    N = [[nn(a, b) for b in range(nx + 1)] for a in range(nz + 1)]
    with k.having(finish="cloth", solid=False):
        for i in range(nz):
            for j in range(nx): bx, by = j * ru // nx, i * rv // nz; f = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; k.poly([P[a][b] for a, b in f], [(X + 1 + (b * ru / nx - bx) * (cw - 2), Y + ch - 1 - (a * rv / nz - by) * (ch - 2)) for a, b in f], color, "art", [N[a][b] for a, b in f], two=two)
    if hem: k.cord([P[0][j] for j in range(nx + 1)], .0028, hem, "linen", 4, closed=False)
def hang(k, x, y, z, w, h, color, surf="linen", top=.22, folds=3, amp=.016, seed=0, n=14, m=8, pic=None, rep=(2, 4), sway=0):
    """A cloth that hangs from one peg at (x, y): narrow at the top, falling in folds. An apron, a tea towel, a dressing gown."""
    P = []
    for i in range(m + 1):
        v = 1 - i / m; g = top + (1 - top) * min(1, v * 1.25) ** .62; row = []
        for j in range(n + 1): u = j / n * 2 - 1; f = math.sin(u * folds * math.pi + seed + .6 * math.sin(v * 3 + seed)); row.append((x + u * w / 2 * g + sway * v * v, y - v * h * (1 - .05 * abs(u) ** 2 * (1 - v)) - (1 - v) * .012 * abs(u), z + amp * (.55 + f * .45) * (.5 + .5 * v) + .004 * noise3(u * 3 + seed, v * 4, 1)))
        P.append(row)
    if pic: printed(k, P, pic, *rep, color=color)
    else: k.sheet_(P, color, surf, two=True, angle=89)
    return P
def overrail(k, x, y, z, w, f, b, r=.006, color="#FFFFFF", pic="towel", rep=(1, 3), surf="linen", n=8, seed=0):
    """A towel folded over a rail along x: it hangs f in front and b behind."""
    prof = [(-b, -1), (-b * .4, -1), (0, -1), (r * .9, -.7), (r * 1.3, 0), (r * .9, .7), (0, 1)] + [(-f * t, 1) for t in (.2, .4, .6, .8, 1)]; prof = prof[::-1]
    P = [[(x + (j / n - .5) * w * (1 + .03 * q[0] / f * math.sin(seed)), y + q[0] + (.004 * math.sin(j * 1.3 + seed) if i == 0 else 0), z + q[1] * r * 1.3 + (.0045 * math.sin(j / n * 9 + seed) * min(1, -q[0] / f * 1.6) if q[0] < 0 and q[1] > 0 else 0)) for j in range(n + 1)] for i, q in enumerate(prof)]
    if pic: printed(k, P, pic, rep[0], rep[1], color) if (len(P) - 1) % rep[1] == 0 and n % rep[0] == 0 else k.sheet_(P, color, surf, two=True, angle=89)
    else: k.sheet_(P, color, surf, two=True, angle=89)
def tilefield(k, u0, u1, y0, y1, color, z=.006, o=(0, 0), size=.075, accents=(), colors=()):
    """Wall tiles that may be cut at the edges: all fields with the same corner o fit together. accents: [(column, row)] of single coloured tiles."""
    t = lambda a, b: ((a - o[0]) / size / 8, (b - o[1]) / size / 8)
    with k.having(flat=1, ao=1, solid=False):
        k.poly([(u0, y0, z), (u1, y0, z), (u1, y1, z), (u0, y1, z)], [t(u0, y0), t(u1, y0), t(u1, y1), t(u0, y1)], color, "walltile", (0, 0, 1))
        for i, (c, r) in enumerate(accents): a, b = o[0] + c * size, o[1] + r * size; k.poly([(a, b, z + .0006), (a + size, b, z + .0006), (a + size, b + size, z + .0006), (a, b + size, z + .0006)], [t(a, b), t(a + size, b), t(a + size, b + size), t(a, b + size)], colors[i % len(colors)], "walltile", (0, 0, 1))
def bread(k, x, y, z, r, sx=1.0, ry=0, color="#B9803F", cuts=3, sy=.72, seed=1, seg=14):
    """A loaf: baked, floured, cut on top."""
    with k.at(x, y, z, ry=ry):
        with k.having(finish="dull"): k.ball(r, color, 0, r * sy * .8, 0, sx=sx, sy=sy, seg=seg, surf="clay", rough=.05, seed=seed)
        for i in range(cuts): q = (i - (cuts - 1) / 2) * r * sx * .55; h = r * sy * .8 + r * sy * math.sqrt(max(.05, 1 - (q / (r * sx)) ** 2)) - .0035; k.tube([(q - r * .16, h - r * .16, -r * .55), (q, h, 0), (q + r * .16, h - r * .16, r * .55)], [r * .035, r * .085, r * .035], "#E8CD9A", 5, "clay")
def apple(k, x, y, z, r, color=RED, tilt=.3, ry=0, leaf=False, pear=False, seg=14):
    p = [(.10, -.92), (.45, -.98), (.80, -.70), (1.0, -.15), (.98, .25), (.78, .66), (.45, .82), (.16, .74), (0, .60)] if not pear else [(.10, -.95), (.55, -.98), (.95, -.62), (1.0, -.20), (.78, .30), (.50, .75), (.40, 1.12), (.24, 1.30), (0, 1.26)]
    with k.at(x, y + r * .95, z, ry=ry, rx=tilt), k.having(finish="varnish"):
        k.lathe([(a * r, b * r) for a, b in (p if seg > 10 else p[::2] + ([] if len(p) % 2 else p[-1:]))], color, seg, surf="painted", cap=False); t = r * (.62 if not pear else 1.26); k.tube([(0, t, 0), (r * .06, t + r * .28, 0), (r * .16, t + r * .48, 0)], r * .055, "#5B4028", 4); leaf and k.leafblade((r * .06, t + r * .25, 0), (1, .5, .3), r * .9, r * .45, "#6D8F4B", n=2)
def basket(k, w, d, h, x=0, y=0, z=0, color="#A9804E", flare=1.18, handles=True, e=2.6, liner=None, n=22):
    """A woven basket with a plaited rim; liner: a cloth laid over its edge."""
    ring = lambda f, yy: [(x + a * f, y + yy, z + b * f) for a, b in oval(w, d, n, e)]; b = 1 / flare
    loft(k, [ring(b * .96, 0), ring(b, h * .06), ring((b + 1) / 2 + .02, h * .55), ring(1, h), ring(.955, h), ring(.90, h * .72)], color, "wicker", 50)
    k.poly([ring(.92, h * .70)[i] for i in range(n)], [(p[0], p[1]) for p in oval(w, d, n, e)], tone(color, .6), "wicker", (0, 1, 0)); k.tube(ring(1.0, h) + ring(1.0, h)[:1], .0065, tone(color, .92), 5, "wicker", closed=True)
    if handles: [k.tube(curve([(x + s * w * .50, y + h * .86, z - d * .16), (x + s * (w * .50 + .010), y + h * 1.22, z - d * .10), (x + s * (w * .50 + .010), y + h * 1.22, z + d * .10), (x + s * w * .50, y + h * .86, z + d * .16)], 3), .0055, tone(color, .85), 5, "wicker") for s in (-1, 1)]
    if liner:
        P = [[(p[0] + .003 * math.sin(i * 2.1 + 1), y + yy + .006 * math.sin(i * 1.7) * (j == 0), p[2]) for i, p in enumerate(ring(f, 0) + ring(f, 0)[:1])] for j, (f, yy) in enumerate(((1.045, h * .52), (1.055, h * .80), (1.035, h + .009), (.94, h + .006), (.86, h * .74)))]; k.sheet_(P, liner, "linen", two=True, angle=89)
def jar(k, x, y, z, r, h, color="#C9B48A", lid=OAK, label=None, ry=0):
    """A storage jar (what is in it gives the colour) with a wooden or metal lid and a drawn label."""
    k.turned([(r * .86, 0), (r, h * .05), (r, h * .80), (r * .86, h * .90)], color, x, y, z, 12); k.lathe([(r * .90, h * .88), (r * .96, h * .90), (r * .96, h), (r * .86, h * 1.03)], lid, 12, x, y, z, "timber")
    if label is not None:
        X, Y, cw, ch = layout.B[f"label{label}"]; q = [-.62, -.21, .21, .62]
        for a, b in zip(q, q[1:]): f = lambda t, yy: (x + math.sin(t + ry) * (r + .0012), y + yy, z + math.cos(t + ry) * (r + .0012)); u = lambda t: X + 1 + (t + .62) / 1.24 * (cw - 2); k.poly([f(a, h * .20), f(b, h * .20), f(b, h * .20 + r * 1.2), f(a, h * .20 + r * 1.2)], [(u(a), Y + ch - 1), (u(b), Y + ch - 1), (u(b), Y + 1), (u(a), Y + 1)], "#FFFFFF", "art", [(math.sin(t + ry), 0, math.cos(t + ry)) for t in (a, b, b, a)])
def herb(k, x, y, z, s=1, name="leafy", pot="#B9684A", n=9, ln=.09):
    """A small pot with kitchen herbs."""
    r, h = .030 * s, .046 * s; t = y + h * .9; k.lathe([(r * .68, 0), (r * .92, h * .78), (r * 1.03, h * .80), (r * 1.03, h), (r * .88, h * .97), (r * .86, h * .88)], pot, 12, x, y, z, "clay", cap=False); k.disc(r * .9, SOIL, x, t, z, 10, surf="clay")
    for i in range(n): a = i * 2.4; k.spray((x, t - .004, z), (math.cos(a) * .55, .9 + .3 * (i % 2), math.sin(a) * .55), ln * s * (.8 + .4 * k.R.random()), name, bend=-.3, wd=.75, ao=(.5, 1), segs=2, mid=(x, t + .03 * s, z))
def cup(k, x, y, z, color, s=.95, ry=0):
    """A plain cup for the back of a shelf."""
    with k.at(x, y, z, ry=ry): k.turned([(.014 * s, 0), (.018 * s, .004), (.018 * s, .038 * s), (.015 * s, .036 * s), (.014 * s, .01)], color, seg=10); k.tube(curve([(.017 * s, .032 * s, 0), (.028 * s, .026 * s, 0), (.017 * s, .010 * s, 0)], 2), .0024 * s, color, 4)
def saucer(k, x, y, z, r=.032, color="#EFEAE0"): k.turned([(r * .5, 0), (r * .55, .003), (r, .008), (r * .98, .0095), (r * .55, .0052), (0, .0050)], color, x, y, z, 18)
def plate(k, x, y, z, r=.060, color="#EFEAE0", band="#6E8AA0"):
    k.turned([(r * .55, 0), (r * .60, .003), (r * .98, .011), (r, .013), (r * .97, .0135), (r * .84, .0100)], color, x, y, z, 22); k.turned([(r * .84, .0100), (r * .79, .0088)], band or color, x, y, z, 22); k.turned([(r * .79, .0088), (r * .60, .0050), (0, .0046)], color, x, y, z, 22)
def chair(k, x, z, ry=0, color=OAK, seat=.285, cushion=None, top=.63):
    """A farmhouse chair: saddled seat, turned legs with stretchers, a bent crest rail on five spindles."""
    with k.at(x, 0, z, ry=ry):
        for sx in (-1, 1):
            k.tube([(sx * .142, 0, .135), (sx * .136, .05, .129), (sx * .128, .13, .121), (sx * .122, .20, .115), (sx * .118, seat - .010, .110)], [.0095, .0125, .0155, .0120, .0140], color, 8, "timber", keep=True); k.tube([(sx * .138, 0, -.146), (sx * .118, seat - .010, -.112)], [.0100, .0135], color, 8, "timber", keep=True)
            k.tube([(sx * .132, .100, .125), (sx * .130, .112, 0), (sx * .131, .100, -.132)], [.0062, .0085, .0062], color, 6, "timber", keep=True)
        k.tube([(-.130, .108, 0), (0, .108, 0), (.130, .108, 0)], [.0062, .0090, .0062], color, 6, "timber", keep=True)
        k.softbox(.318, .030, .306, color, 0, seat - .022, 0, r=.013, puff=.001, surf="timber", n=3, cs=1, turn=True, shape=lambda a, b, c: (a * (1 - .16 * max(0, -c / .15)), b - (.008 * math.exp(-((a / .10) ** 2 + ((c + .02) / .10) ** 2)) if b > 0 else 0), c))
        lean = lambda t: -.128 - .070 * t; H = top - seat; bow = lambda u: .020 * (1 - u * u)
        for i in range(5): u = (i - 2) / 2 * .70; k.tube([(u * .118, seat, lean(0)), (u * .128, seat + H * .45, lean(.45) - bow(u) * .5), (u * .134, top - .04, lean(.93) - bow(u))], [.0060, .0075, .0055], color, 6, "timber", keep=True)
        for s in (-1, 1): k.tube([(s * .118, seat, lean(0) + .004), (s * .134, seat + H * .5, lean(.5) + .002), (s * .146, top - .005, lean(1))], [.0110, .0120, .0095], color, 8, "timber", keep=True)
        rows = []; q = [-1.10 + 2.2 * i / 10 for i in range(11)]
        for yy, zz in ((-.030, .008), (.016, .009), (.024, .004), (.024, -.004), (.016, -.009), (-.030, -.008), (-.030, .008)): rows.append([(u * .146, top + yy + .012 * (1 - (u / 1.1) ** 2) * (yy > 0) - .006 * abs(u) ** 6, lean(1) - bow(u / 1.1) + zz) for u in q])
        k.sheet_(rows, color, "timber", angle=50); [k.ball(.010, color, s * .160, top - .002, lean(1), sx=.5, sy=2.2, sz=.9, seg=8, surf="timber") for s in (-1, 1)]
        if cushion: k.cushion(.250, .022, .235, cushion, 0, seat + .004, .006, crown=.012, r=.05, n=4, dent=.7, surf="linen"); [k.tube([(s * .100, seat + .016, -.105), (s * .118, seat + .008, -.135), (s * .126, seat - .030, -.140)], .0022, tone(cushion, .8), 4, "linen") for s in (-1, 1)]

# ---------- the kitchen ----------
@shell("kueche")
def kueche(k):
    C, TOP, W = SAGE, "#C39A69", "#EFE9DB"; ZF = .400
    with k.on("+z", -1):
        k.wallface(-1.2, 1.2, [(.10, .94, .48, .38)]); k.skirting(-1.2, -.225); k.window(.10, .94, .48, .38, sill=TOP, sillsurf="timber", sillout=.055)
        o = (-.675, .48); T = "#ECE7DB"; ac = [(1, 1), (5, 2), (8, 0), (11, 2), (14, 1), (17, 3), (20, 1), (23, 2), (3, 3), (22, 0)]; A = ["#C3D0D0", "#DDD0AE", "#C3D0D0", "#CFD6C2"]
        tilefield(k, -.675, 1.2, .48, .73, T, o=o, accents=[a for a in ac if a[1] < 3], colors=A); tilefield(k, -.675, -.15, .73, .78, T, o=o); tilefield(k, .35, 1.2, .73, .78, T, o=o)
        for a, b in ((-.675, -.172), (.372, 1.2)): k.plaque((a + b) / 2, .785, b - a, .011, .012, "#93AFB4", b=.004, wob=0, slim=True)
        # base cabinets: a narrow one, the open place under the sink, drawers, two doors
        dark = tone(C, .55)
        for a, b in ((-.225, -.12), (.32, 1.182)): k.box(b - a, .372, .384, dark, (a + b) / 2, .068, .200, b=0, hide="-z-y+y"); k.box(b - a, .070, .330, "#4B4A44", (a + b) / 2, 0, .185, b=0, hide="-z-y+y")
        k.box(.018, .440, .398, C, 1.191, 0, .201, b=.003, hide="-z-y"); k.board(.44, .014, .37, "#B99468", .10, .070, .19, b=.002); k.box(.44, .070, .012, "#4B4A44", .10, 0, .345, b=0, hide="-z-y")
        with k.at(0, 0, .392):
            H = BRASS; k.panel(-.1725, .252, .105, .372, C, kind="slab", knob=("knob", H), knobx=0, knoby=.30)
            for y, h in ((.374, .128), (.245, .130), (.124, .112)): k.panel(.47, y, .30, h, C, kind="raised" if h > .12 else "slab", knob=("cup", H), knoby=.05)
            for x, s in ((.7575, 1), (1.0325, -1)): k.panel(x, .252, .275, .372, C, knob=H, knobx=s * .40, knoby=.38, rail=.036)
        k.board(1.425 + .012, .040, .430, TOP, .4935 - .006, .440, .215, b=.007, hide="-z")
        with k.at(.10, .084, .19): k.crate(-.095, 0, .02, None, .20, .22, .10); [k.ball(.030, ("#C9A66E", "#BE975C")[i % 2], -.095 + (i % 3 - 1) * .052, .075 + .012 * (i % 2), .02 + (i // 3 - .5) * .08, sx=1.25, sy=.85, seg=7, surf="clay", rough=.12, seed=i) for i in range(6)]
        with k.at(.215, .084, .19): k.lathe([(.055, 0), (.060, .006), (.075, .125), (.079, .128), (.079, .134), (.073, .134), (.066, .02), (0, .02)], "#8FA7AF", 18, cap=False); k.tube([(-.078, .125, 0), (-.060, .172, .035), (0, .192, .050), (.060, .172, .035), (.078, .125, 0)], .0035, IRON, 5); k.tube([(-.018, .188, .048), (.018, .188, .048)], .009, OAK, 7, "timber")
        # things on the worktop: spoons in a jar, a cutting board, three storage jars at the right end
        with k.at(.585, .480, .075):
            k.turned([(.026, 0), (.031, .004), (.034, .040), (.031, .070), (.033, .076), (.029, .076), (.027, .050), (0, .046)], "#D8CDB6", seg=18)
            for i, (a, h) in enumerate(((.3, .150), (1.7, .165), (2.9, .140), (4.4, .158), (5.3, .135))): d = (math.cos(a) * .024, h, math.sin(a) * .024); k.tube([(d[0] * .3, .045, d[2] * .3), d], .0034, (OAK, BEECH, WALNUT)[i % 3], 5, "timber"); (k.ball(.013, (OAK, BEECH, WALNUT)[i % 3], d[0] * 1.08, h + .010, d[2] * 1.08, sy=1.45, sz=.45, seg=9, surf="timber") if i != 3 else [k.tube(curve([d, (d[0] + q * .016, h + .022, d[2] + .004), (d[0], h + .052, d[2])], 3), .0011, STEEL, 3) for q in (-1, -.35, .35, 1)])
        for x, r, h, c, l, i in ((1.005, .040, .105, "#E7DCC2", 3, 0), (1.090, .036, .088, "#C9B083", 1, 1), (1.158, .030, .070, "#8E5A3A", 5, 2)): jar(k, x, .480, .085 + .02 * (i == 1), r, h, c, OAK, l, .25)
        # herbs on the window sill
        for x, n, p, s in ((-.075, "leafy", "#B9684A", 1), (.095, "shrub", "#D8CDB6", .9), (.250, "ivy", "#8FA7AF", .95)): herb(k, x, .757, .010, s, n, p, 8, .085)
        # wall cupboard: china behind glass on the left, a panel door on the right
        X0, X1, Y0, Y1, D = .53, 1.19, .86, 1.20, .270
        for x in (X0 + .009, .848, X1 - .009): k.box(.018, Y1 - Y0, D, C, x, Y0, D / 2, b=.003, hide="-z", vert=True)
        for y in (Y0, 1.030, Y1 - .016): k.box(X1 - X0 - .03, .014, D - (.02 if y == 1.030 else 0), C if y != 1.030 else tone(C, .9), .86, y, D / 2 - (.01 if y == 1.030 else 0), b=.002, hide="-z")
        k.box(X1 - X0, Y1 - Y0, .008, tone(C, 1.12), .86, Y0, .004, b=0, hide="-z"); k.board(X1 - X0 + .030, .018, D + .036, C, .86, Y1, D / 2 + .010, b=.006, surf="painted", hide="-z"); k.board(X1 - X0 + .014, .010, D + .024, C, .86, Y1 - .010, D / 2 + .006, b=.003, surf="painted", hide="-z")
        with k.at(0, 0, D): k.panel(.692, 1.029, .306, .322, C, kind="glass", knob=BRASS, knobx=.42, knoby=-.30, rail=.030); k.panel(1.018, 1.029, .322, .322, C, knob=BRASS, knobx=-.42, knoby=-.30, rail=.036)
        for i, x in enumerate((.605, .690, .775)):
            with k.at(x, 1.046 + .055, .040, rx=math.pi / 2 - .16), k.having(finish="china"): c = ("#6E8AA0", RED, "#6E8AA0")[i]; k.lathe([(.055, 0), (.056, .003), (.050, .003)], "#EFEAE0", 16, cap=False); k.lathe([(.050, .003), (.046, .002)], c, 16, cap=False); k.disc(.046, "#EFEAE0", 0, .002, 0, 16)
        for i, x in enumerate((.595, .665, .735, .800)): cup(k, x, .875, .13 + .03 * (i % 2), ("#E9E2D2", "#8FA7AF", "#C98F5E", "#E9E2D2")[i], ry=.7)
        k.turned([(.050, 0), (.060, .005), (.066, .05), (.062, .105), (.050, .120), (.052, .128), (.046, .128)], "#C7B491", .640, Y1 + .018, .13, 20); k.lathe([(.050, .126), (.053, .130), (.040, .142), (.010, .150), (.010, .160), (0, .162)], "#7A5236", 18, .640, Y1 + .018, .13, "timber", cap=False)
        k.lathe([(.075, 0), (.078, .003), (.078, .060), (.080, .062), (.080, .075), (.074, .079), (0, .080)], "#8E3F38", 18, .840, Y1 + .018, .135, cap=False); basket(k, .185, .150, .075, 1.055, Y1 + .018, .13, n=16)
        for i in range(3): bread(k, 1.055 + (i - 1) * .050, Y1 + .070, .13 + .02 * (i % 2), .030, 1.1, i, cuts=0, seed=i, seg=9)
        # a brass rail with ladle, slotted spoon and towel beside the window, hooks with cups under the cupboard
        k.tube([(.385, 1.085, .030), (.505, 1.085, .030)], .0045, BRASS, 7); [k.tube([(x, 1.085, 0), (x, 1.085, .030)], .004, BRASS, 6) for x in (.395, .495)]
        for i, x in enumerate((.412, .446, .480)):
            c = (COPPER, STEEL, COPPER)[i]; L = (.165, .150, .175)[i]; k.tube([(x, 1.078, .034), (x, 1.090, .036), (x, 1.084, .040), (x, 1.084 - L * .5, .036), (x, 1.084 - L, .030)], [.0018, .0018, .0022, .0030, .0036], c, 5)
            with k.at(x, 1.084 - L, .034, rx=-1.2 if i != 1 else -.05): k.lathe([(0, -.013), (.012, -.010), (.019, 0), (.017, 0), (.010, -.008), (0, -.010)], c, 12, cap=False) if i != 1 else k.softbox(.030, .044, .004, c, 0, -.040, 0, r=.002, puff=0, surf="metal", n=1, cs=1)
        # a shelf with spices over the cooker, and its lamp
        k.board(.42, .016, .090, OAK, -.45, .945, .046, b=.004)
        for s in (-1, 1): k.tube(curve([(-.45 + s * .16, .885, .004), (-.45 + s * .16, .900, .040), (-.45 + s * .16, .942, .070)], 4), .0040, IRON, 6)
        for i, (x, c) in enumerate(((-.625, "#B5623A"), (-.565, "#6E7F4A"), (-.505, "#D9B36A"), (-.445, "#8E5A3A"))): jar(k, x, .961, .044, .0225, .062, c, "#D6C29A", (4, 0, 1, 3)[i], .15)
        k.vase(-.300, .961, .046, .082, "#7E9A86", 0); [k.spray((-.300, 1.038, .046), (math.cos(i * 2.4) * .5, 1, math.sin(i * 2.4) * .4), .085, ("lavender", "oats")[i % 2], bend=.2, wd=.5, segs=2) for i in range(4)]
        k.disc_(.026, IRON, -.45, 1.165, 0, 14, t=.008); k.tube(curve([(-.45, 1.165, .006), (-.45, 1.215, .045), (-.45, 1.235, .100), (-.45, 1.205, .145)], 4), .0052, IRON, 7)
        with k.at(-.45, 1.205, .150, rx=.25): k.lathe([(.062, -.052), (.060, -.040), (.030, -.012), (.013, 0), (.010, .010), (0, .012)], "#54706A", 20, cap=False); k.lathe([(.012, -.012), (.029, -.016), (.058, -.044), (.060, -.051)][::-1], "#F1ECE0", 20, cap=False); k.ball(.016, "#FFE9BE", 0, -.040, 0, seg=9)
        k.light(-.45, 1.13, .17, .55)
    with k.on("+x", -1.2):   # the door to the hall, a peg rail with an apron and a shopping bag, a calendar
        k.wallface(-1, 1); k.skirting(-1, 1, gaps=[(-.68, -.22)]); DR = "#9E7C58"; x = -.45
        for s in (-1, 1): k.box(.040, .850, .026, W, x + s * .210, 0, .013, b=.006, hide="-z-y", vert=True)
        k.box(.480, .030, .030, W, x, .836, .015, b=.007, hide="-z"); k.box(.38, .022, .020, "#8C6A46", x, 0, .010, b=.004, surf="timber", hide="-z-y")
        for s in (-1, 1): k.plaque(x + s * .160, .432, .060, .820, .014, DR, b=.003, surf="timber", vert=True, wob=0, slim=True)
        for y, h in ((.062, .080), (.400, .070), (.806, .072)): k.plaque(x, y, .260, h, .014, DR, b=.003, surf="timber", vert=False, wob=0, slim=True)
        for y, h in ((.232, .262), (.603, .336)): k.plaque(x, y, .260, h, .006, tone(DR, .94), b=0, surf="timber", vert=True, wob=0, slim=True); k.plaque(x, y, .205, h - .055, .011, DR, b=.006, surf="timber", vert=True, wob=0)
        k.plaque(x + .160, .425, .026, .100, .018, BRASS, b=.004, wob=0); k.tube([(x + .160, .445, .016), (x + .160, .445, .036), (x + .148, .446, .041), (x + .105, .443, .041)], [.0052, .0052, .0055, .0042], BRASS, 7); k.ball(.0032, "#33302B", x + .160, .400, .018, seg=6)
        k.plaque(-.170, .525, .040, .040, .005, "#F4F1E8", b=.002, wob=0); k.plaque(-.170, .525, .026, .026, .003, "#FBF9F3", z=.0045, b=.002, wob=0)
        k.board(.44, .042, .014, OAK, .165, .800, .007, b=.004); P = [-.010, .107, .223, .340]
        for q in P: k.tube([(q, .820, .012), (q, .822, .036), (q, .830, .044)], [.0052, .0045, .0060], OAK, 6, "timber")
        hang(k, P[0], .824, .020, .150, .37, "#D3C7AD", "linen", folds=2.6, seed=1); k.tube(curve([(P[0] - .012, .800, .036), (P[0], .832, .046), (P[0] + .014, .800, .036)], 3), .0022, "#5D7287", 4, "linen")
        hang(k, P[1] + .004, .824, .018, .115, .23, "#B8574A", "linen", folds=2.2, seed=4, n=10, m=6)
        with k.at(P[3] - .010, 0, .028):   # string bag with onions
            for s in (-1, 1): k.tube(curve([(s * .040, .660, .014), (s * .020, .760, .012), (.008, .828, .014)], 4), .0024, "#D9CBA8", 4, "linen")
            loft(k, [[(a, yy, b + .016) for a, b in oval(w, w * .62, 14)] for yy, w in ((.500, .020), (.520, .095), (.570, .128), (.620, .120), (.662, .088))], "#CDBB93", "wool", 80); [k.ball(.021, c, dx, .672, .016 + dz, seg=9, surf="painted") for dx, dz, c in ((-.018, .006, "#B87A3E"), (.020, .004, "#C08A4A"), (0, -.014, "#A96A34"))]
    k.wallcaps(); k.light(-.05, 1.30, .10, .9, "#FFD9A8", "room")

@piece("kuehlschrank", "kueche", at=(-.95, 0, -.79, 0))
def kuehlschrank(k):
    C = BUTTER; k.box(.40, .040, .33, "#45433D", 0, .012, -.03, b=.004, hide="-z-y"); [k.leg(s * .175, .115, .022, CHROME, .012, "bun") for s in (-1, 1)]
    for i in range(3): k.box(.36, .005, .006, "#6B675C", 0, .018 + i * .010, .137, b=0)
    with k.having(finish="china"):
        O = rrect(.434, .985, .060, 3, 6); k.upholster([(a, b) for a, b in O], .345, C, 0, .5425, -.0375, "painted", e=.018, puff=.001, mid=1)
        k.upholster([(a * .955, b * .975) for a, b in O], .012, "#5E594C", 0, .5425, .139, "painted", e=.002, puff=0, mid=1)
        lo = [p for p in rrect(.434, .985, .058, 3, 6)]
        def door(y0, y1, up):   # the fridge's round corners belong to the doors: the lower ones below, the upper ones above
            r = .058; w, h = .434, y1 - y0; q = rrect(w, h, r, 3, 6, (y0 + y1) / 2); s = rrect(w, h, .012, 3, 6, (y0 + y1) / 2); mid = (y0 + y1) / 2; return [a if (a[1] > mid) == up else b for a, b in zip(q, s)]
        for y0, y1, up in ((.052, .716, False), (.728, 1.034, True)): k.upholster(door(y0, y1, up), .052, C, 0, 0, .173, "painted", e=.014, puff=.004, mid=1)
    k.plaque(0, .722, .420, .007, .040, CHROME, z=.150, b=.002, wob=0)
    for y0, y1 in ((.430, .625), (.775, .890)): k.tube(curve([(.172, y0, .196), (.172, y0 + .012, .222), (.172, (y0 + y1) / 2, .229), (.172, y1 - .012, .222), (.172, y1, .196)], 3), [.0095, .0085, .0075, .0075, .0085, .0085, .0075, .0075, .0085, .0095], CHROME, 9); [k.softbox(.026, .030, .010, CHROME, .172, y - .015, .199, r=.004, puff=.001, surf="metal", n=1, cs=1, hide="-z") for y in (y0, y1)]
    k.plaque(-.085, .955, .130, .016, .006, CHROME, z=.199, b=.003, wob=0); k.ball(.012, RED, -.168, .955, .204, sz=.5, seg=10)
    zf = .2035
    with k.at(-.085, .565, zf, rz=.05): k.pic(0, -.085, .165, .165, "notes")
    with k.at(.045, .470, zf, rz=-.07): k.pic(0, -.050, .115, .096, "photo2")
    with k.at(-.095, .405, zf, rz=.03): k.pic(0, -.055, .075, .102, "pic1")
    for x, y, c in ((-.120, .640, RED), (-.050, .632, "#C99A3F"), (.045, .512, "#4E7E8C"), (-.095, .445, "#6E8F5B"), (.085, .640, "#B4623F")): k.ball(.0095, c, x, y, zf + .002, sz=.55, seg=9)
    with k.at(-.01, 1.036, -.03):
        basket(k, .300, .200, .085, liner="#E8E0CC"); bread(k, -.055, .052, .010, .058, 1.25, .5, seed=3); bread(k, .070, .050, .030, .038, 1.0, 0, "#C48E4C", 1, seed=5); bread(k, .055, .055, -.045, .040, 1.1, 1, "#AD7436", 2, seed=8)
        with k.at(.02, .080, -.030, rz=.35, ry=.5): k.tube([(-.10, 0, 0), (-.04, .004, 0), (.04, .004, 0), (.11, 0, 0)], [.012, .021, .021, .010], "#C28D4B", 9, "clay")

@piece("herd", "kueche", at=(-.45, 0, -.79, 0))
def herd(k):
    E, D, F = "#5B6F6A", "#2C2E33", .190; w = .44
    for sx in (-1, 1): k.box(.016, .430, .385, E, sx * (w / 2 - .008), .040, -.012, b=.003, hide="-z-y", vert=True); [k.leg(sx * .185, z, .044, IRON, .014, "bun") for z in (.150,)]
    k.box(w - .03, .430, .01, D, 0, .04, -.195, b=0); k.box(w - .03, .010, .37, D, 0, .042, 0, b=0)
    with k.having(finish="china"):
        k.upholster(rrect(w - .006, .078, .008, 2, 2), .030, E, 0, .089, F, "painted", e=.005, puff=.001, mid=1)
        # oven door with a window: the frame is one skin with a hole
        o, i_ = rrect(w - .006, .226, .010, 3, 4), rrect(.300, .118, .022, 3, 4); y0 = .246; ring = lambda O, z, dx=0, yy=0: [(a, y0 + b + yy, z) for a, b in O]
        loft(k, [ring(o, F - .015), ring(o, F + .012), ring(rrect(w - .014, .218, .008, 3, 4), F + .017), ring(rrect(.312, .130, .026, 3, 4), F + .017), ring(i_, F + .012), ring(i_, F - .030)], E, "painted", 40, wear=[0, .5, .3, .2, .3, 0])
        k.box(w - .004, .088, .034, E, 0, .371, F - .004, b=.006, hide="-z")
        k.box(w, .058, .012, E, 0, .492, -.200, b=.005); k.box(w, .020, .400, D, 0, .463, .002, b=.006, hide="-z")
    k.tube(ring(rrect(.306, .124, .024, 3, 4), F + .018) + ring(rrect(.306, .124, .024, 3, 4), F + .018)[:1], .0030, BRASS, 5, closed=True)
    # what bakes inside
    with k.at(0, y0, F - .11):
        k.poly([(-.165, -.075, 0), (.165, -.075, 0), (.165, .075, 0), (-.165, .075, 0)], [(0, 0), (.3, 0), (.3, .1), (0, .1)], "#9A5F30", "painted", (0, 0, 1), ao=[.5, .5, 1, 1]); k.box(.31, .004, .07, STEEL, 0, -.045, .04, b=0)
        with k.having(ao=.95): [k.ball(.027, "#D59C4C", x, -.026, .045, sy=.72, seg=10, surf="clay") for x in (-.10, -.034, .034, .10)]
    k.pane_(0, y0, .300, .118, F - .004, "#CFC4B4")
    k.handle(0, .352, F + .014, .36, BRASS, False, .0062); overrail(k, .095, .352, F + .028, .105, .150, .120, .0075, rep=(1, 1), seed=2)
    for i in range(5):
        x = -.160 + i * .080
        if i == 2: k.pic(x, .399, .064, .024, "panel:oven", F + .0145); k.tube([(x - .034, .397, F + .014), (x + .034, .397, F + .014), (x + .034, .425, F + .014), (x - .034, .425, F + .014), (x - .034, .397, F + .014)], .0018, BRASS, 4, closed=True); continue
        with k.at(x, .412, F + .013, rx=math.pi / 2): k.lathe([(.019, 0), (.019, .004), (.0145, .006), (.0135, .020), (.011, .022), (0, .0225)], "#E9E2D2", 14, cap=False, surf="painted"); k.box(.0032, .004, .022, RED, 0, .021, 0, b=0, ry=(.2, -.5, 0, .1, 0)[i])
    # gas rings and iron grates
    B = [(-.100, -.090), (.100, -.090), (-.100, .085), (.100, .085)]; t = .483
    for x, z in B: k.lathe([(.040, 0), (.038, .004), (.026, .006), (.026, .013), (.022, .016), (0, .016)], IRON, 16, x, t, z, cap=False); k.ring(x, t + .0065, z, .031, .0022, BRASS, seg=16, tube=4)
    for sx in (-1, 1):
        x = sx * .104; g = lambda p, q: k.bar((p[0], t + .024, p[1]), (q[0], t + .024, q[1]), .0075, .0075, IRON, "metal", (0, 1, 0), 0, keep=True, caps="flat"); a, b, e, f = x - .090, x + .090, -.176, .170
        for p, q in (((a, e), (b, e)), ((a, f), (b, f)), ((a, e), (a, f)), ((b, e), (b, f)), ((a, -.003), (b, -.003))): g(p, q)
        for z in (-.090, .085): [g((x + u0, z + v0), (x + u1, z + v1)) for u0, v0, u1, v1 in ((-.088, 0, -.020, 0), (.020, 0, .088, 0), (0, -.084, 0, -.020), (0, .020, 0, .084))]
        for p in ((a, e), (b, e), (a, f), (b, f)): k.box(.009, .022, .009, IRON, p[0], t, p[1], b=0)
    T = t + .028
    with k.at(-.100, T, -.085):   # the red pot, its lid pushed aside, a wooden spoon in it
        k.turned([(.058, 0), (.066, .004), (.070, .020), (.071, .080), (.074, .084), (.071, .086), (.067, .080), (.064, .056)], RED, seg=26); k.disc(.066, "#C98A3E", 0, .062, 0, 20, surf="painted")
        for s in (-1, 1): k.tube(curve([(s * .068, .062, -.022), (s * .090, .064, -.018), (s * .090, .064, .018), (s * .068, .062, .022)], 3), .0052, tone(RED, .9), 6)
        with k.at(-.012, .088, .004, rz=.10): k.turned([(.072, 0), (.073, .003), (.060, .012), (.030, .020), (.012, .022)], RED, seg=26); k.turned([(.007, .021), (.006, .030), (.013, .035), (.013, .041), (0, .045)], BRASS, seg=12, finish=None)
        k.tube([(.050, .070, .030), (.085, .115, .052), (.120, .155, .072)], [.0045, .0042, .0050], BEECH, 6, "timber")
    with k.at(.100, T, .085):   # iron pan with two fried eggs
        k.lathe([(.050, 0), (.060, .003), (.068, .022), (.070, .023), (.066, .022), (.057, .006), (0, .005)], IRON, 26, surf="metal", cap=False); k.tube([(.050, .018, .046), (.078, .026, .074), (.100, .032, .096)], [.0065, .0055, .0065], IRON, 7); k.tube([(.096, .031, .092), (.135, .041, .131), (.152, .044, .148)], [.0085, .0095, .0060], WALNUT, 8, "timber")
        for x, z, s in ((-.022, -.014, 1), (.022, .018, .92)):   # the white runs out in soft lobes and is brown at its edge, the yolk stands up
            e = lambda f, h: [(x + math.cos(a) * .029 * s * f * (1 + .13 * math.sin(a * 3 + s * 9) + .07 * math.sin(a * 5 + s * 4)), h, z - math.sin(a) * .029 * s * f * (1 + .13 * math.sin(a * 3 + s * 9) + .07 * math.sin(a * 5 + s * 4))) for a in (TAU * i / 20 for i in range(20))]
            with k.having(finish="varnish"): loft(k, [e(1, .0062), e(.97, .0085)], "#C9964E", "painted", 80); loft(k, [e(.97, .0085), e(.86, .0106), e(.55, .0112)], "#F4EFE2", "painted", 80, cap1=True); k.ball(.0118 * s, "#E3982A", x + .002, .0108, z, sy=.66, seg=14, half=True)

@piece("spuele", "kueche", at=(.10, 0, -.80, 0))
def spuele(k):
    W = "#F0ECE2"; cz = .0425; ring = lambda i, y, r=.030: [(a, y, cz + b) for a, b in [(p[0], -p[1]) for p in rrect(.440 - 2 * i, .395 - 2 * i, max(.008, r - i * .3), 3, 4)]]
    with k.having(finish="china"): loft(k, [ring(.004, .322), ring(0, .330), ring(0, .520), ring(.003, .528), ring(.010, .532), ring(.018, .531), ring(.024, .525), ring(.030, .500), ring(.036, .490)], W, "painted", 50, cap0=False, wear=[0, .5, 0, .3, .5, .3, 0, 0, 0])
    with k.having(finish="water", solid=False): k.poly(ring(.030, .5015), [(p[0], -p[2]) for p in ring(.030, .5)], "#BFD5D2", "painted", (0, 1, 0), ao=.9)
    k.plaque(0, .425, .030, .010, .002, "#C9C3B4", z=.2405, b=.001)   # maker's mark
    foam(k, -.080, .501, cz - .02, .22, .23, .026, 3, 26, 7, 15, more=2.6); foam(k, .075, .501, cz + .105, .19, .10, .017, 8, 20, 6, 11, more=2.4)
    with k.at(.085, .508, cz - .030, rz=-1.05, ry=.45): plate(k, 0, 0, 0, .058)
    with k.at(.130, .503, cz + .040, rz=-.9, ry=-.2): plate(k, 0, 0, 0, .050, band=RED)
    # tap: two cross handles on a bridge, a swan's neck
    with k.at(0, .48, -.170):
        for s in (-1, 1):
            k.lathe([(.016, 0), (.016, .006), (.0095, .012), (.0085, .052), (.0125, .056), (.0125, .072), (.008, .078), (.008, .090)], CHROME, 12, s * .058, 0, 0); [k.tube([(s * .058 - math.cos(a) * .021, .094, -math.sin(a) * .021), (s * .058 + math.cos(a) * .021, .094, math.sin(a) * .021)], .0036, CHROME, 6) for a in (.5, .5 + math.pi / 2)]; k.disc(.0085, ("#A5463B", "#4E6E8C")[s > 0], s * .058, .1005, 0, 10); k.lathe([(.0095, .090), (.0095, .1003)], "#F0ECE2", 10, s * .058, 0, 0, cap=False)
        k.tube([(-.058, .064, 0), (.058, .064, 0)], .0072, CHROME, 8); k.tube(curve([(0, .064, 0), (0, .150, 0), (0, .205, .022), (0, .222, .066), (0, .198, .108), (0, .160, .114)], 4), [.0092] * 8 + [.0078] * 13, CHROME, 9); k.lathe([(.0105, 0), (.0105, .012)], CHROME, 10, 0, .150, .114)
    with k.at(.185, .533, .195, ry=.25): k.softbox(.052, .020, .034, "#D9B04A", r=.005, puff=.001, surf="pile", n=2, cs=1, wrinkle=.0015); k.softbox(.052, .006, .034, "#7E9A6A", 0, .020, 0, r=.002, puff=0, surf="pile", n=1, cs=1)
    with k.at(-.172, .532, -.125): k.turned([(.017, 0), (.019, .003), (.019, .058), (.009, .070), (.008, .078)], "#5E8A6B", seg=14, finish="varnish"); k.lathe([(.0095, .078), (.0095, .088), (.004, .090), (.003, .102)], "#E9E2D2", 10); k.pic(0, .010, .026, .038, "label4", .0195)
    # behind the cloth stand crates and a bucket (the empty kitchen shows them)
    k.tube([(-.216, .336, .196), (.216, .336, .196)], .0045, BRASS, 7); P = []
    for i in range(9):
        v = i / 8; P.append([(-.214 + .428 * j / 48, .068 + .270 * v, .196 + (.012 - .005 * v) * math.sin(j / 48 * TAU * 9 + .7 * math.sin(j * .4)) + .002 * math.sin(j * .9 + v * 3)) for j in range(49)])
    printed(k, P, "karo", 12, 8, two=False)

@piece("kaffeemaschine", "kueche", at=(.76, 0, -.83, 0), on=.48)
def kaffeemaschine(k):
    C, S, y = RED, STEEL, .480; soft = lambda *a, **o: k.softbox(*a, **dict(dict(surf="painted", n=1, cs=2, puff=.002), **o))
    [k.leg(sx * .075, z, .010, "#33353A", .009, "bun", y=y) for sx in (-1, 1) for z in (-.07, .10)]
    with k.having(finish="chrome"): soft(.196, .040, .222, STEEL, 0, y + .008, .012, r=.012, surf="metal", hide="-y")
    k.box(.168, .004, .105, "#26282C", 0, y + .0465, .058, b=0); [k.box(.160, .004, .0045, CHROME, 0, y + .0495, .014 + i * .0125, b=0) for i in range(8)]
    with k.having(finish="china"):
        soft(.186, .180, .090, C, 0, y + .044, -.052, r=.014, hide="-z-y"); soft(.200, .078, .180, C, 0, y + .216, -.008, r=.026, hide="-z")
    k.box(.202, .007, .182, CHROME, 0, y + .219, -.008, b=.003, hide="-z"); k.box(.176, .007, .150, CHROME, 0, y + .292, -.010, b=.003)
    k.tube([(a, y + .312, b - .010) for a, b in [(p[0], p[1]) for p in rrect(.166, .140, .02, 1, 3)] + [rrect(.166, .140, .02, 1, 3)[0]]], .0026, CHROME, 5, closed=True); [k.tube([(sx * .080, y + .296, z), (sx * .080, y + .312, z)], .0024, CHROME, 4) for sx in (-1, 1) for z in (-.070, .050)]
    for i, (x, z) in enumerate(((-.045, -.030), (.010, -.040), (.052, .008), (-.020, .018))): k.turned([(.021, .0), (.0215, .002), (.019, .016), (.013, .028), (.0125, .031), (0, .031)], ("#EFEAE0", "#EFEAE0", "#8FA7AF", "#EFEAE0")[i], x, y + .298, z, 14)
    k.lathe([(.022, 0), (.030, .004), (.031, .020), (.025, .026), (.025, .040)], CHROME, 18, -.020, y + .176, .045)   # brew head, handle, spouts
    k.lathe([(.020, 0), (.026, .003), (.027, .022)], STEEL, 18, -.020, y + .155, .045); k.tube([(-.030, y + .166, .066), (-.052, y + .163, .090)], .0060, CHROME, 7); k.tube([(-.050, y + .163, .088), (-.071, y + .161, .111), (-.090, y + .159, .132)], [.0085, .0105, .0088], WALNUT, 9, "timber")   # turned to the left: the cup stays in sight
    [k.tube([(-.020, y + .156, .045), (-.020 + s * .010, y + .146, .049), (-.020 + s * .011, y + .134, .050)], .0042, CHROME, 6) for s in (-1, 1)]
    k.tube(curve([(.074, y + .222, .070), (.078, y + .190, .095), (.080, y + .120, .100), (.084, y + .085, .108)], 3), .0036, CHROME, 7); k.ball(.0095, "#33353A", .078, y + .185, .097, seg=8)
    with k.at(.052, y + .252, .083): k.disc_(.021, CHROME, 0, 0, 0, 18, t=.006); k.disc_(.0175, "#F4F0E4", 0, 0, .005, 16, t=.002); k.box(.0020, .015, .001, RED, 0, -.002, .0075, b=0, rz=.7)
    for x in (-.060, -.022): k.disc_(.010, CHROME, x, y + .252, .082, 12, t=.010)
    k.turned([(.016, 0), (.019, .002), (.0235, .034), (.0220, .034), (.018, .026)], "#EFEAE0", -.020, y + .052, .050, 16); k.disc(.0205, "#4A2E1D", -.020, y + .0795, .050, 14)
    with k.at(.200, y, .100): saucer(k, 0, .001, 0, .036); k.mug(0, .007, 0, "#EFEAE0", 1.12, ry=-.6); k.box(.040, .0022, .0065, STEEL, -.004, .0105, .026, b=0, ry=.2); k.ball(.0085, "#B9803F", .024, .011, .012, sy=.45, sx=1.3, seg=8, surf="clay")

@piece("esstisch", "kueche", at=(.25, 0, .36, 0))
def esstisch(k):
    W = "#B78A56"
    for sx in (-1, 1):
        for sz in (-1, 1): k.leg(sx * .345, sz * .215, .440, W, .0205, "turned")
        k.board(.018, .060, .39, W, sx * .345, .378, 0, b=.003)
    for sz in (-1, 1): k.board(.65, .060, .018, W, 0, .378, sz * .215, b=.003)
    with k.at(0, 0, .224): k.panel(0, .408, .240, .044, W, .010, kind="slab", surf="timber", knob=BRASS)
    for i in range(5): k.board(.82, .032, .1105, tone(W, (1.06, 1.0, 1.10, 1.02, 1.07)[i]), 0, .446, -.224 + i * .112, b=.0045)
    R = "#994C42"; path = [(.408, .306), (.440, .302), (.470, .293), (.4835, .276), (.4835, .15), (.4835, 0), (.4835, -.15), (.4835, -.276), (.470, -.293), (.440, -.302), (.408, -.306)]
    P = [[((j / 6 - .5) * .205 + .002 * math.sin(i * 1.3 + j), y + (.0010 * math.sin(j * 1.9 + i)), z + (.003 * math.sin(j * 1.4) if abs(z) > .29 else 0)) for j in range(7)] for i, (y, z) in enumerate(path)]; k.sheet_(P, R, "linen", two=True, angle=60)
    for z in (.225, -.225): [k.poly([(-.1025, .4862, z + o + d), (.1025, .4862, z + o + d), (.1025, .4862, z + o - d), (-.1025, .4862, z + o - d)], [(0, 0), (.6, 0), (.6, .02), (0, .02)], "#E8DCC0", "linen", (0, 1, 0)) for o, d in ((0, .006), (-.018 * (1 if z > 0 else -1), .0025))]
    k.fringe(P[0], [(0, -1, .15)] * 7, .022, "#E8DCC0"); k.fringe(P[-1], [(0, -1, -.15)] * 7, .022, "#E8DCC0")
    for s in (-1, 1):   # two places are laid
        with k.at(s * .270, .480, .030, ry=s * math.pi / 2):
            plate(k, 0, 0, 0, .066); [k.softbox(.052 - .003 * q, .0055, .104 - .004 * q, tone("#93A892", 1 + .07 * q), -.104 + .001 * q, .0005 + .005 * q, .002, r=.0025, puff=.0012, n=2, cs=1, surf="linen", hide="-y", ry=.05 * q) for q in (0, 1)]   # a folded napkin
            k.tube([(-.104, .0135, .044), (-.104, .0130, .004), (-.104, .0140, -.014)], [.0036, .0024, .0040], STEEL, 6); k.box(.0130, .0018, .0080, STEEL, -.104, .0128, -.0195, b=0); [k.box(.0020, .0018, .0170, STEEL, -.104 + q * .0052, .0128, -.0315, b=0) for q in (-1, 0, 1)]   # a fork with three prongs
            k.tube([(.084, .003, .050), (.084, .003, .005)], [.0036, .0030], STEEL, 5); k.box(.0085, .0018, .062, STEEL, .084, .0025, -.028, b=0); k.mug(.098, 0, -.075, ("#8FA7AF", "#C98F5E")[s > 0], 1.1, ry=.5 * s)
    bread(k, -.262, .488, .030, .032, 1.1, .3, "#C48E4C", 1, seed=4)
    with k.at(.268, .487, .028): k.box(.058, .012, .050, "#D8AC68", 0, 0, 0, b=.005, surf="clay", ry=.4); k.box(.050, .003, .042, "#9E3A34", 0, .012, 0, b=.001, ry=.4)
    with k.at(-.085, .480, .190): k.turned([(.022, 0), (.025, .003), (.025, .040), (.021, .046), (.021, .050)], "#8E2F2C", seg=16, finish="varnish"); k.lathe([(.0235, .048), (.0240, .058), (.0205, .060), (0, .060)], "#D9C08A", 16, surf="linen", cap=False); k.pic(0, .010, .026, .026, "label2", .0252)
    chair(k, -.520, 0, math.pi / 2, "#B08654", cushion="#C69B48"); chair(k, .520, 0, -math.pi / 2, "#B08654", cushion="#C69B48")

@piece("obstschale", "kueche", at=(.25, 0, .36, 0), on=.484)
def obstschale(k):
    y = .484; B = "#EDE7DA"
    k.turned([(.044, 0), (.048, .003), (.044, .010), (.052, .014), (.092, .032), (.120, .054), (.129, .064)], B, 0, y, 0, 40); k.turned([(.129, .064), (.1305, .0665), (.126, .068), (.119, .061)], "#5F7F96", 0, y, 0, 40); k.turned([(.119, .061), (.090, .040), (.050, .022), (0, .019)], B, 0, y, 0, 40)
    A = [(-.050, .034, .040, .036, RED, .5, 1, 0), (.030, .036, .058, .035, "#B7A24A", -.4, 2, 0), (.062, .036, -.022, .037, "#B5503C", .3, 4, 0), (-.010, .032, -.055, .036, "#8FA34E", .2, 0, 0), (.004, .074, .004, .035, "#AF3F35", -.35, 3, 0)]
    for i, (x, h, z, r, c, t, ry, p) in enumerate(A): apple(k, x, y + h, z, r, c, t, ry, i in (0, 4), seg=18)
    for x, z, h in ((-.075, -.020, .050), (.030, -.070, .062)): k.ball(.036, "#D98A35", x, y + h + .02, z, sy=.95, seg=14, surf="leather")
    apple(k, .070, y + .070, .040, .029, "#B9AF55", 1.1, .8, pear=True)
    for i in range(3):   # bananas
        a = -.35 + i * .30; q = [(-.080, .000, .0), (-.055, .034, .0), (-.005, .055, .0), (.045, .046, .0), (.075, .022, .0), (.088, .008, 0)]
        with k.at(-.045, y + .062 + .004 * i, -.012 + i * .020, ry=.5 + a * .5, rx=(i - 1) * .30): k.tube(curve(q, 3), [.0045, .0060, .0120, .0150, .0160, .0165, .0165, .0165, .0165, .0160, .0150, .0130, .0095, .0060, .0040, .0040], "#D9B544", 7); k.ball(.0052, "#5B4028", *q[0], seg=5); k.ball(.0045, "#5B4028", *q[-1], seg=5)
    for i in range(22): t = i / 22; a = i * 2.4; r = .025 * (1 - t * .55); k.ball(.0114, ("#6B3F5C", "#7A4C68", "#5C3450")[i % 3], .098 + math.cos(a) * r + .020 * t, y + .092 - t * .072 + (.006 if i % 2 else 0), .046 + math.sin(a) * r + .040 * t, seg=9)
    k.tube([(.085, y + .100, .035), (.092, y + .108, .040), (.090, y + .122, .034)], .0024, "#6E5B40", 5)

@piece("uhr", "kueche", at=(-1.2, 0, .45, math.pi / 2), flat=True)
def uhr(k):
    y = .98
    with k.at(0, y, 0, rx=math.pi / 2), k.having(finish="china"): k.lathe([(.118, 0), (.124, .010), (.130, .022), (.129, .032), (.122, .038), (.114, .037), (.109, .030), (.108, .022)], RED, 40, cap=False); k.lathe([(.1105, .0305), (.1080, .0345), (.1045, .0305), (.1040, .022)], BRASS, 40, cap=False)
    with k.at(0, y, .022, rx=math.pi / 2), k.having(finish="satin"): k.disc(.108, "#FFFFFF", 0, 0, 0, 40, pic="clock", exact=True)
    for a, l, w in ((-.92, .052, .0095), (.35, .082, .0062)):
        with k.at(0, y, .026, rz=a): k.box(w, l + .018, .0025, "#33302B", 0, -.018, 0, b=.001); k.ball(w * .9, "#33302B", 0, l * .62, .0012, sz=.2, seg=8)
    k.disc_(.0085, RED, 0, y, .027, 12, t=.004); k.tube(curve([(-.020, y + .126, .012), (0, y + .150, .012), (.020, y + .126, .012)], 3), .0036, RED, 6)

# ---------- the bathroom ----------
PORC, DUSK, LINENW = "#F1EDE4", "#5E8090", "#E9E2D2"
def foam(k, x, y, z, w, d, h, seed=1, n=26, rings=8, lumps=11, color="#F7F4EE", more=1.6):
    """A heap of bath foam: many round bubbles grown together into one soft skin."""
    r = random.Random(seed * 13 + 1); L = [(math.sqrt(r.random()) * .86, r.random() * TAU, r.uniform(.30, .50)) for _ in range(lumps)]; L = [(a * math.cos(b), a * math.sin(b), c) for a, b, c in L]
    def H(u, v): q = math.hypot(u, v); e = max(0, 1 - q ** 3); return h * e * (.42 + .62 * max([0] + [math.sqrt(max(0, 1 - ((u - a) ** 2 + (v - b) ** 2) / c ** 2)) * (c / .50) for a, b, c in L]))
    out = lambda a: .82 + .16 * math.sin(a * 3 + seed) + .10 * math.sin(a * 5 + seed * 2); R = []
    for i in range(rings): t = 1 - i / rings; R.append([(x + math.cos(TAU * j / n) * t * out(TAU * j / n) * w / 2, y - .003 * (i == 0) + H(math.cos(TAU * j / n) * t, math.sin(TAU * j / n) * t), z - math.sin(TAU * j / n) * t * out(TAU * j / n) * d / 2) for j in range(n)])
    with k.having(finish="satin", solid=False):
        loft(k, [[(a, y + (b - y) * .8, c) for a, b, c in q] for q in R], color, "painted", 89, cap1=True)
        for i in range(round(lumps * more)): a, q = i * 2.4 + seed, (.88 if more < 2 else 1.03) * math.sqrt((i + .5) / (lumps * more)); u, v = math.cos(a) * q, math.sin(a) * q; b = r.uniform(.007, .0165) * (1.1 - .4 * q); k.ball(b, color if more < 2 or i % 3 else "#DCEBEC", x + u * out(a) * w / 2, y + H(u, -v) * .8 - b * .35, z + v * out(a) * d / 2, seg=8, half=True)
def folded(k, x, y, z, w, d, h, color, n=3, ry=0, surf="pile"):
    """A pile of folded towels: one round fold in front, the layers show at the side."""
    hh = h / n
    for i in range(n):
        c = color[i % len(color)]
        with k.at(x + .005 * math.sin(i * 5), y + i * hh * .96, z, ry=ry + .07 * math.sin(i * 3 + 1)):
            k.softbox(w * (1 - .03 * (i % 2)), hh, d * (1 - .02 * i), c, r=hh * .46, puff=.0035, surf=surf, n=3, cs=2, hide="-z-y", wrinkle=.0012)
            for q in (.36, .64): k.tube([(w / 2 * (1 - .03 * (i % 2)) + .0005, hh * q, -d / 2), (w / 2 * (1 - .03 * (i % 2)) + .001, hh * (q + .02), d * .10), (w / 2 * (1 - .03 * (i % 2)) - .003, hh * .5 + hh * (q - .5) * .7, d / 2 - hh * .5)], .0016, tone(c, .74), 4, "linen")
def stripedcloth(k, P, bands, surf="pile", hem=None):
    """A cloth from rows of points with woven bands: bands = [(from row, to row, colour)]."""
    for a, b, c in bands: k.sheet_([P[i] for i in range(a, b + 1)], c, surf, two=True, angle=89)
    if hem: k.cord([P[0][j] for j in range(len(P[0]))], .0035, hem, "linen", 4, closed=False)
def ball_(k, f, color, seg=16, rings=10, surf="painted"):
    """A ball pushed into another shape: f(x, y, z) -> point, x, y, z on the unit ball. For animals and soft things."""
    loft(k, [[f(math.sin(math.pi * i / rings) * math.cos(TAU * j / seg), -math.cos(math.pi * i / rings), -math.sin(math.pi * i / rings) * math.sin(TAU * j / seg)) for j in range(seg)] for i in range(1, rings)], color, surf, 80, cap0=True, cap1=True)

@shell("bad")
def bad(k):
    T, B, s = "#EDEAE1", "#7C9FAE", .62 / 8
    def tiled(u0, u1, o):
        tilefield(k, u0, u1, 0, .62 - s, T, o=o, size=s); tilefield(k, u0, u1, .62 - s, .62, B, o=o, size=s); k.plaque((u0 + u1) / 2, .627, u1 - u0, .016, .016, tone(B, .86), b=.006, wob=0, slim=True); k.plaque((u0 + u1) / 2, .62 - s, u1 - u0, .006, .0085, tone(B, .86), b=.002, wob=0, slim=True)
        k.plaque((u0 + u1) / 2, .030, u1 - u0, .060, .010, tone(B, .92), b=.004, wob=0, slim=True)
    with k.on("+z", -1):
        k.wallface(-1.2, 1.2, [(.65, 1.04, .36, .30)]); tiled(-1.2, 1.2, (-1.2, 0)); k.window(.65, 1.04, .36, .30, frosted=True, sillout=.045)
        with k.at(-.30, .905, 0):   # hook on a little oak board
            k.plaque(0, 0, .085, .050, .012, OAK, b=.004, surf="timber", vert=False); k.tube(curve([(0, .004, .010), (0, -.002, .040), (0, -.022, .058), (0, -.018, .072), (0, 0, .074)], 3), .0050, BRASS, 7); k.ball(.0075, BRASS, 0, .003, .074, seg=8)
        # on the window sill: a shell, a blue bottle, a little plant
        k.turned([(.014, 0), (.016, .003), (.016, .040), (.007, .052), (.006, .064), (.008, .066)], "#5F8CA0", .575, .8855, .010, 14, finish="varnish"); herb(k, .740, .886, .008, .85, "ivy", "#E6DECB", 7, .075)
        ball_(k, lambda a, b, c: (.655 + a * .020, .894 + b * .010 * (1 + .25 * math.cos(math.atan2(c, a) * 8)), .012 + c * .017), "#D9B99A", 16, 7)
    with k.on("+x", -1.2):
        k.wallface(-1, 1); tiled(-1, 1, (-1, 0))
        # a dressing gown on a peg near the front, a small shelf over the toilet with rolls and a plant, a picture
        for x in (-.86, -.70): k.disc_(.016, OAK, x, 1.02, 0, 12, "timber", t=.008); k.tube([(x, 1.02, .006), (x, 1.022, .040), (x, 1.032, .048)], [.0050, .0045, .0068], OAK, 7, "timber")
        hang(k, -.86, 1.028, .018, .235, .60, "#B9C6C2", "pile", top=.30, folds=2.3, amp=.026, seed=2, n=16, m=10); k.tube(curve([(-.925, .730, .058), (-.86, .722, .074), (-.800, .730, .056)], 4), .0062, "#93A6A2", 5, "linen"); k.tube(curve([(-.845, .724, .072), (-.838, .660, .074), (-.842, .600, .068)], 3), .0052, "#93A6A2", 5, "linen")
        hang(k, -.70, 1.028, .016, .085, .20, "#C98F6A", "linen", top=.35, folds=1.6, amp=.012, seed=6, n=8, m=5)   # wash bag
        S = .870; k.board(.36, .016, .105, OAK, -.36, S, .054, b=.004); [k.tube(curve([(-.36 + q * .13, S - .060, .004), (-.36 + q * .13, S - .045, .045), (-.36 + q * .13, S - .002, .080)], 4), .0040, BRASS, 6) for q in (-1, 1)]
        for i, (x, y) in enumerate(((-.480, 0), (-.480 + .072, 0), (-.480 + .036, .052))):
            with k.at(x, S + .016 + .032 + y, .055, rx=math.pi / 2): k.lathe([(.012, -.030), (.030, -.030), (.033, -.027), (.033, .027), (.030, .030), (.012, .030), (.010, .010)], "#F0ECE3", 14, surf="linen", cap=False)
        t = k.pottery(-.245, S + .016, .054, .036, .056, "#E6DECB", "painted", finish="china"); k.fernplant(-.245, t, .054, .105, 11, "fern", up=.8); k.trailing(-.235, t + .002, .088, .20, 4, out=(0, 0, 1), width=.05)
        k.frame(-.36, 1.10, .150, .190, "pic1", OAK, .012, .014, mat=.012)
    k.wallcaps(); k.light(-.05, 1.30, .10, .9, "#FFD9A8", "room")

@piece("badewanne", "bad", at=(.64, 0, -.74, 0))
def badewanne(k):
    lift = lambda x: .050 * max(0, min(1, (-x - .10) / .40)) ** 2 * (3 - 2 * max(0, min(1, (-x - .10) / .40))); N = 36
    def ring(w, d, y, e=2.6, dx=0, f=1): return [(x + dx, y + lift(x) * f, z) for x, z in oval(w, d, N, e)]
    with k.having(finish="china"):
        loft(k, [ring(.66, .24, .072, 2.4, f=0), ring(.80, .335, .092, 2.4, f=0), ring(.90, .410, .160, 2.5, f=.1), ring(.955, .452, .245, 2.6, f=.5), ring(.985, .474, .320, 2.6, f=.9), ring(.995, .480, .346, 2.6)], DUSK, "painted", 80)
        loft(k, [ring(.995, .480, .346), ring(1.022, .500, .350), ring(1.036, .512, .362), ring(1.032, .508, .374), ring(1.010, .490, .381), ring(.975, .458, .379), ring(.945, .430, .366), ring(.925, .412, .335), ring(.905, .396, .300), ring(.870, .366, .262, f=0)], PORC, "painted", 80, wear=[0, .3, .6, .5, .2, 0, 0, 0, 0, 0])
    with k.having(finish="water", solid=False): W = ring(.905, .398, .302, f=0); k.poly(W, [(p[0], -p[2]) for p in W], "#A7CDD2", "painted", (0, 1, 0), ao=.92)
    foam(k, -.330, .301, .050, .26, .27, .050, 2); foam(k, .230, .301, -.095, .26, .15, .034, 5, lumps=9); foam(k, -.080, .301, .135, .22, .09, .024, 7, 18, 6, 8); foam(k, .330, .301, .080, .15, .15, .036, 9, 18, 6, 7)
    for sx in (-1, 1):
        for sz in (-1, 1):   # lion's feet
            x, z = sx * .330, sz * .135; o = (sx * .5, sz * .8); P = lambda a, y: (x + o[0] * a, y, z + o[1] * a); k.tube(curve([P(-.012, .125), P(.040, .105), P(.052, .062), P(.028, .030), P(.045, .013)], 3), [.034, .032, .028, .024, .021, .018, .016, .0155, .016, .018, .019, .019, .016], BRASS, 9)
            sz > 0 and [k.ball(.0125, BRASS, x + o[0] * .058 + math.cos(a) * .016, .0110, z + o[1] * .058 + math.sin(a) * .016, sy=.9, seg=7) for a in (math.atan2(o[1], o[0]) + q for q in (-.95, 0, .95))]
    # taps with a hand shower on the wall at the foot end
    with k.at(.400, .470, -.26):
        for s in (-1, 1): k.disc_(.017, BRASS, s * .050, 0, 0, 14, t=.006); k.tube([(s * .050, 0, .004), (s * .050, 0, .050)], .0085, BRASS, 8); k.ball(.0135, BRASS, s * .050, 0, .050, seg=10); k.lathe([(.0080, 0), (.0060, .010), (.0100, .018), (.0100, .024)], BRASS, 10, s * .050, .010, .050); [k.tube([(s * .050 - math.cos(a) * .020, .038, .050 - math.sin(a) * .020), (s * .050 + math.cos(a) * .020, .038, .050 + math.sin(a) * .020)], [.0050, .0030, .0050], PORC, 6) for a in (.4, .4 + math.pi / 2)]
        k.tube([(-.062, 0, .050), (.062, 0, .050)], .0105, BRASS, 9); k.tube(curve([(0, 0, .050), (0, .004, .085), (0, -.014, .110), (0, -.040, .112)], 3), .0092, BRASS, 9)
        k.tube([(0, 0, .050), (0, .050, .050)], .0060, BRASS, 7); k.tube([(-.030, .062, .050), (0, .050, .050), (.030, .062, .050)], .0045, BRASS, 6)
        k.tube([(-.052, .066, .050), (.034, .066, .050)], [.0085, .0070], PORC, 9); k.tube(curve([(.034, .066, .050), (.062, .066, .052), (.074, .050, .060)], 3), .0058, BRASS, 7)
        with k.at(.076, .044, .064, rz=.5): k.lathe([(.024, -.010), (.026, -.006), (.012, .006), (.006, .012)], BRASS, 14)
        k.tube(curve([(-.052, .066, .050), (-.092, .040, .052), (-.095, -.060, .046), (-.040, -.105, .040), (.012, -.050, .046), (.012, -.010, .050)], 4), .0034, "#C9B27C", 6)
    # a board across the tub: a book, a candle, tea
    with k.at(.185, .385, 0):
        for x in (-.034, 0, .034): k.board(.031, .013, .560, OAK, x, 0, 0, b=.003)
        for z in (-.20, .20): k.board(.105, .010, .022, OAK, 0, -.010, z, b=.002)
        with k.at(.002, .0135, .070, ry=.25): k.box(.082, .009, .120, "#6E3A34", 0, 0, 0, b=.002); [k.softbox(.0385, .010, .114, "#EFE7D4", s * .020, .008, 0, r=.004, puff=.001, surf="paper", n=1, cs=1, hide="-y", rz=-s * .10) for s in (-1, 1)]; k.box(.005, .001, .150, RED, .003, .020, .018, b=0)
        k.mug(0, .013, -.090, "#C98F5E", .95, ry=.4); k.turned([(.018, 0), (.021, .002), (.022, .024), (.019, .024), (.017, .012), (0, .012)], "#8FA7AF", 0, .013, .205, 14); k.lathe([(.0150, .010), (.0150, .032), (0, .033)], "#EFE4C8", 12, 0, .013, .205); k.tube([(0, .045, .205), (.001, .053, .205)], .0012, "#33302B", 4)
    # a towel over the front rim
    pr = [(.935, .450, .205, .4), (.950, .463, .225, .45), (.980, .486, .265, .6), (1.008, .508, .315, .9), (1.050, .527, .350, 1), (1.050, .527, .380, 1), (1.005, .488, .394, 1), (.950, .436, .388, 1), (.915, .406, .345, 1)]; P = []
    for i, (w, d, y, fl) in enumerate(pr): P.append([(x + .004 * math.sin(i * .9), y + lift(x) * fl, d / 2 * (1 - abs(2 * x / w) ** 2.6) ** (1 / 2.6) + (.0035 * math.sin(x * 95 + .6) if i < 4 else 0)) for x in (-.300 + .150 * q / 8 for q in range(9))])
    stripedcloth(k, P, [(0, 1, "#EFE4CF"), (1, 2, "#A0574A"), (2, 8, "#EFE4CF")], "pile")

@piece("dusche", "bad", at=(.88, 0, -.69, 0))
def dusche(k):
    s, h, C = .62, 1.13, CHROME; X, Z = s / 2 - .012, s / 2 - .012
    with k.having(finish="china"):   # tray of cast stone with a sunk floor
        r = lambda i, y, q=.030: [(a, y, -b) for a, b in rrect(s - 2 * i, s - 2 * i, max(.006, q - i * .4), 3, 4)]
        loft(k, [r(0, 0), r(0, .046), r(.004, .054), r(.012, .056), r(.034, .055), r(.040, .050), r(.046, .034)], PORC, "painted", 50, cap1=True, wear=[0, 0, .5, .3, 0, 0, 0])
    k.lathe([(.030, 0), (.028, .003), (.020, .004), (0, .003)], C, 16, .12, .034, .10, cap=False)
    for i in range(6): k.board(.40, .011, .046, "#A9784A", -.045, .040, -.165 + i * .064, b=.003)   # a slatted board
    for x in (-.19, .10): k.board(.022, .007, .36, "#8F6239", x, .034, -.005, b=.001)
    # frame and clear glass in front, on the left and on the right; the front one is the door
    for x, z in ((-X, Z), (X, Z), (-X, -Z), (X, -Z)): k.box(.014, h - .055, .014, C, x, .055, z, b=.003, surf="metal")
    for a, b in (((-X, Z), (X, Z)), ((-X, Z), (-X, -Z)), ((X, Z), (X, -Z))): k.bar((a[0], h, a[1]), (b[0], h, b[1]), .016, .016, C, "metal", (0, 1, 0), .003); k.bar((a[0], .060, a[1]), (b[0], .060, b[1]), .012, .012, C, "metal", (0, 1, 0), .002)
    G = "#F3FAF8"; k.pane_(0, .595, s - .038, h - .080, Z + .002, G)
    with k.at(-X - .002, 0, 0, ry=-math.pi / 2): k.pane_(0, .595, s - .038, h - .080, 0, G)
    with k.at(X + .002, 0, 0, ry=math.pi / 2): k.pane_(0, .595, s - .038, h - .080, 0, G)
    glint = lambda a, w: [k.poly([(u, .30 + v * .56, .0015) for u, v in ((a, 0), (a + w, 0), (a + w + .150, 1), (a + .150, 1))], [(0, 0), (1, 0), (1, 1), (0, 1)], "#FFFFFF", "glass", (0, 0, 1), ao=1) for _ in (0,)]
    with k.having(solid=False, finish="glass"):   # light that runs slantwise over the panes
        with k.at(0, 0, Z + .003): glint(-.240, .060); glint(.040, .022)
        with k.at(X + .003, 0, 0, ry=math.pi / 2): glint(-.200, .070); glint(-.095, .020)
    k.box(.010, h - .10, .012, C, -.060, .070, Z, b=.002, surf="metal"); k.handle(-.085, .570, Z + .006, .150, C, True, .0062)
    for y in (.200, .950): k.box(.040, .034, .016, C, X - .016, y, Z, b=.003, surf="metal")
    overrail(k, .130, h + .008, Z, .200, .300, .200, .013, rep=(1, 1), n=10, seed=3)
    # shower: thermostat, riser, big round head, hand shower with hose
    x0, z0 = .150, -.31; k.tube([(x0 - .085, .520, z0 + .040), (x0 + .085, .520, z0 + .040)], .0155, C, 12); [(k.ball(.0215, C, x0 + q * .088, .520, z0 + .040, sx=.8, seg=12), k.tube([(x0 + q * .045, .520, z0), (x0 + q * .045, .520, z0 + .030)], .0105, C, 9)) for q in (-1, 1)]
    k.tube(curve([(x0, .530, z0 + .040), (x0, .800, z0 + .040), (x0, 1.040, z0 + .040), (x0, 1.095, z0 + .062), (x0, 1.105, z0 + .115), (x0, 1.098, z0 + .175)], 4), .0082, C, 9); k.lathe([(.078, 0), (.080, .003), (.078, .007), (.020, .013), (.010, .024)], C, 26, x0, 1.072, z0 + .178); k.tube([(x0, .930, z0), (x0, .930, z0 + .040)], .0065, C, 7)
    k.ball(.014, C, x0, .800, z0 + .046, seg=10); k.tube([(x0 + .004, .760, z0 + .062), (x0 + .014, .850, z0 + .078)], [.0068, .0085], C, 8)
    with k.at(x0 + .015, .862, z0 + .082, rx=1.0): k.lathe([(.032, .010), (.034, .006), (.030, -.004), (.012, -.012)][::-1], C, 16)
    k.tube(curve([(x0 + .004, .760, z0 + .062), (x0 - .035, .600, z0 + .075), (x0 - .055, .360, z0 + .070), (x0 - .010, .265, z0 + .062), (x0 + .030, .380, z0 + .058), (x0 + .012, .505, z0 + .050)], 4), .0042, "#B9BEC3", 6)
    # a wire basket with shampoo, a loofah on its cord, a stool with soap
    bx, by, bz = -.120, .600, -.300; k.board(.200, .012, .080, C, bx, by, bz + .044, b=.003, surf="metal"); k.tube([(bx - .100, by + .040, bz + .084), (bx + .100, by + .040, bz + .084)], .0030, C, 5)
    for i, (dx, r, hh, c, lab, cap) in enumerate(((-.062, .021, .105, "#C9763F", 1, "#F1EDE4"), (-.008, .019, .088, "#6E9A86", 6, "#33302B"), (.046, .023, .072, "#E6DDC8", 7, "#A8784A"))):
        k.turned([(r * .9, 0), (r, .004), (r, hh * .80), (r * .5, hh * .92), (r * .45, hh)], c, bx + dx, by + .012, bz + .042, 14, finish="varnish"); k.lathe([(r * .55, hh), (r * .55, hh + .016), (0, hh + .017)], cap, 10, bx + dx, by + .012, bz + .042); k.pic(bx + dx, by + .012 + hh * .16, r * 1.5, r * 1.7, f"label{lab}", bz + .042 + r + .001)
    k.tube(curve([(-.230, .860, -.306), (-.236, .800, -.292), (-.230, .745, -.290)], 3), .0020, "#D9CBA8", 4, "linen"); k.disc_(.012, C, -.230, .865, -.310, 10, t=.012); ball_(k, lambda a, b, c: (-.230 + a * .026 * (1 + .08 * math.sin(b * 9)), .690 + b * .062, -.280 + c * .022), "#D8BE8C", 12, 9, "wool")
    with k.at(-.175, .051, -.165): k.lathe([(.066, .150), (.070, .154), (.070, .166), (.066, .170), (0, .169)], "#A9784A", 20, surf="timber"); [k.tube([(math.cos(a) * .062, 0, math.sin(a) * .062), (math.cos(a) * .040, .152, math.sin(a) * .040)], [.0075, .0095], "#A9784A", 7, "timber") for a in (.5, .5 + TAU / 3, .5 + 2 * TAU / 3)]; k.softbox(.052, .018, .034, "#D9C6A6", 0, .170, 0, r=.008, puff=.002, n=1, cs=2, surf="painted", ry=.5)

@piece("waschbecken", "bad", at=(-1.2, 0, -.30, math.pi / 2))
def waschbecken(k):
    W, n = "#B78A56", 36; B = BRASS; cz = .170
    for sx in (-1, 1):   # the oak cupboard hangs on the wall: two brass brackets carry it, the floor below stays free
        k.disc_(.0150, B, sx * .150, .078, 0, 14, t=.006); k.tube(curve([(sx * .150, .078, .004), (sx * .150, .082, .040), (sx * .150, .112, .110), (sx * .150, .158, .165), (sx * .150, .184, .245)], 4), [.0085] * 12 + [.0075, .0070, .0066, .0062, .0062], B, 8); k.ball(.0105, B, sx * .150, .182, .252, seg=9); k.tube([(sx * .150, .092, .066), (sx * .150, .184, .066)], .0055, B, 7)
    basket(k, .190, .180, .085, -.030, 0, .175, handles=False)   # rolled towels in a basket on the floor
    for x, y, z, c, a in ((-.072, .068, .170, "#F0ECE3", 0), (-.012, .066, .176, "#8CAAB4", .1), (-.040, .108, .172, "#E4DBC6", -.08)):
        with k.at(x, y, z, ry=a, rx=math.pi / 2): k.lathe([(0, -.068), (.020, -.070), (.0275, -.064), (.0285, 0), (.0275, .064), (.020, .070), (.017, .064), (.013, .070), (.008, .065), (0, .069)], c, 16, surf="pile", cap=False)
    [k.box(.016, .270, .285, W, q * .192, .188, .160, b=.004, surf="timber", hide="-z+y", vert=True, wob=0) for q in (-1, 1)]; k.box(.380, .012, .270, W, 0, .190, .160, b=0, surf="timber"); k.box(.370, .250, .010, tone(W, .5), 0, .20, .294, b=0)
    with k.at(0, 0, .3015): k.panel(0, .425, .388, .058, W, .012, kind="slab", surf="timber", knob=("cup", B)); [k.panel(s * .097, .293, .194, .196, W, .012, kind="frame", surf="timber", knob=B, knobx=-s * .36, knoby=.28, rail=.028) for s in (-1, 1)]
    ring = lambda w, d, y, e, z=cz: [(a, y, b) for a, b in oval(w, d, n, e, 0, z)]
    with k.having(finish="china"): loft(k, [ring(.432, .330, .462, 9), ring(.440, .338, .470, 9), ring(.440, .338, .536, 9), ring(.434, .332, .546, 8), ring(.424, .322, .549, 7), ring(.330, .232, .548, 2.5, .185), ring(.322, .224, .556, 2.4, .185), ring(.308, .210, .5575, 2.4, .185), ring(.294, .196, .550, 2.3, .185), ring(.262, .170, .512, 2.2, .185), ring(.170, .110, .482, 2.1, .180), ring(.050, .034, .474, 2, .175)], PORC, "painted", 52, cap1=True, wear=[0, .4, 0, .5, .3, 0, .4, .4, .1, 0, 0, 0])
    k.lathe([(.014, 0), (.013, .003), (.004, .004), (0, .004)], B, 12, 0, .4745, .175, cap=False); k.plaque(0, .580, .436, .066, .014, PORC, b=.005, wob=0)
    with k.at(0, .549, .048):   # tap with two china handles
        for s in (-1, 1): k.lathe([(.017, 0), (.015, .006), (.0085, .012), (.0080, .030), (.0120, .034), (.0120, .042)], B, 12, s * .066, 0, 0); [k.tube([(s * .066 - math.cos(a) * .020, .046, -math.sin(a) * .020), (s * .066 + math.cos(a) * .020, .046, math.sin(a) * .020)], [.0052, .0032, .0052], PORC, 6) for a in (.7, .7 + math.pi / 2)]
        k.lathe([(.018, 0), (.016, .006), (.010, .012)], B, 14); k.tube(curve([(0, .008, 0), (0, .060, 0), (0, .098, .018), (0, .108, .048), (0, .090, .078), (0, .076, .080)], 4), .0082, B, 9)
    # mirror with a round top, a lamp on each side
    A = [(math.cos(math.pi * i / 14) * .150, .890 + math.sin(math.pi * i / 14) * .150) for i in range(15)] + [(-.150, .702), (.150, .702)]; ins = lambda f, z: [((x * f), .882 + (y - .882) * (1 - (1 - f) * .85), z) for x, y in A]
    loft(k, [ins(1.13, .002), ins(1.13, .012), ins(1.10, .018), ins(1.03, .018), ins(1.0, .012)], W, "timber", 40, wear=[0, .4, .4, .3, 0])
    M_ = [(p[0], p[1]) for p in ins(1.005, 0)]
    with k.having(finish="china", ao=1): bands(k, M_, lambda u, v: (u, v, .0125), "#8BA5A8", "#DDE5DF", 18, normal=(0, 0, 1))   # the glass: light above, deeper below
    with k.having(finish="china", ao=1, solid=False): [bands(k, [(a, .722), (a + w, .722), (a + w + .118, .958), (a + .118, .958)], lambda u, v: (u, v, .0131), "#9BB2B4", "#E9EEE8", 14, normal=(0, 0, 1)) for a, w in ((-.108, .046), (-.046, .016))]   # two soft reflections
    for s in (-1, 1):
        x = s * .212; k.disc_(.019, B, x, .880, 0, 14, t=.008); k.tube(curve([(x, .880, .006), (x, .872, .036), (x, .888, .056), (x, .908, .058)], 3), .0050, B, 7); k.lathe([(.013, 0), (.018, .006), (.018, .012)], B, 12, x, .906, .058)
        with k.having(finish="lamp"): k.lathe([(.015, .010), (.028, .024), (.033, .046), (.028, .068), (.015, .082), (0, .087)], "#F6EBD2", 16, x, .906, .058, cap=False)
    k.light(0, .960, .110, .6)
    with k.at(-.160, .5495, .105):   # cup with two toothbrushes, soap in its dish
        k.turned([(.021, 0), (.0225, .003), (.0245, .052), (.0225, .052), (.021, .010)], "#8FB2C2", seg=16)
        for a, c in ((.45, RED), (2.6, "#5E8A6B")): d = (math.cos(a), math.sin(a)); k.tube([(-d[0] * .012, .006, -d[1] * .012), (d[0] * .016, .070, d[1] * .016), (d[0] * .024, .104, d[1] * .024)], [.0030, .0028, .0034], c, 5); k.box(.009, .017, .009, "#F4F1E8", d[0] * .0245 + .002, .092, d[1] * .0245 + .004, b=.002, rz=-.15)
    with k.at(.168, .549, .100, ry=.2): k.turned([(.022, 0), (.030, .004), (.034, .011), (.031, .011), (.024, .006), (0, .005)], "#8FB2C2", sx=1.15, sz=.85, seg=16); k.softbox(.040, .014, .025, "#D9B99A", 0, .008, 0, r=.006, puff=.002, n=1, cs=2, surf="painted")

@piece("toilette", "bad", at=(-1.2, 0, .36, math.pi / 2))
def toilette(k):
    W, n = "#B07F4C", 28; bowl = lambda w, l, y, z, e=2.2: [(a, y, b) for a, b in oval(w, l, n, e, 0, z)]
    with k.having(finish="china"):
        loft(k, [bowl(.190, .300, 0, .185, 2.8), bowl(.196, .306, .006, .185, 2.8), bowl(.186, .296, .022, .185, 2.8), bowl(.142, .235, .070, .175, 2.5), bowl(.146, .240, .120, .185, 2.4), bowl(.205, .315, .185, .235, 2.3), bowl(.252, .352, .235, .260, 2.3), bowl(.262, .360, .252, .262, 2.3), bowl(.258, .356, .262, .262, 2.3), bowl(.200, .270, .262, .272, 2.2), bowl(.180, .250, .240, .272, 2.1), bowl(.120, .170, .200, .270, 2)], PORC, "painted", 70, wear=[0, .4, .2, 0, 0, 0, 0, .3, .4, 0, 0, 0])
        k.softbox(.322, .300, .118, PORC, 0, .272, .072, r=.024, puff=.003, n=2, cs=2, hide="-z", surf="painted"); k.softbox(.342, .036, .136, PORC, 0, .572, .074, r=.012, puff=.002, n=2, cs=2, hide="-z", surf="painted"); k.box(.200, .030, .120, PORC, 0, .246, .080, b=.008, hide="-z")
    with k.having(finish="water"): k.poly(bowl(.126, .176, .206, .270, 2), [(p[0], p[2]) for p in bowl(.12, .17, 0, 0)], "#B9D3D3", "painted", (0, 1, 0), ao=.8)
    def seat(f, y0, y1, hole):   # an oak ring with round edges
        o = lambda i, y: bowl(.268 - 2 * i, .336 - 2 * i, y, .272, 2.25); q = lambda i, y: bowl(.160 + 2 * i, .220 + 2 * i, y, .276, 2.1); loft(k, [o(.004, y0), o(0, y0 + .005), o(0, y1 - .006), o(.005, y1), *([q(.006, y1), q(0, y1 - .005), q(0, y0)] if hole else [])], W, "timber", 60, cap0=not hole, cap1=not hole, wear=[0, .4, .3, .3, .2, .3, 0][:7 if hole else 4])
    seat(1, .264, .282, True)
    with k.at(0, .284, .166, rx=-1.52), k.at(0, 0, -.106): seat(1, -.006, .010, False)   # the lid leans on the cistern
    for s in (-1, 1): k.tube([(s * .050 - .012, .282, .122), (s * .050 + .012, .282, .122)], .0085, BRASS, 8)
    k.lathe([(.026, 0), (.026, .005), (.020, .008), (.018, .006), (0, .006)], BRASS, 16, -.075, .608, .074, cap=False)
    with k.at(.070, .608, .072): t = k.pottery(0, 0, 0, .030, .046, "#7FA0AE", "painted", finish="china"); [k.leafblade((math.cos(i * 2.4) * .006, t, math.sin(i * 2.4) * .006), (math.cos(i * 2.4) * .8, .75 + .4 * (i % 3), math.sin(i * 2.4) * .8), .050, .020, mixc("#6E9468", "#A8B98A", (i % 4) / 4), bend=.3, fold=.35, n=3) for i in range(14)]
    # paper roll on an oak holder, brush, a basket with something to read
    with k.at(-.300, .450, 0): k.plaque(0, .045, .150, .030, .012, W, b=.004, surf="timber", vert=False); [k.box(.010, .064, .060, W, s * .066, -.012, .036, b=.003, surf="timber") for s in (-1, 1)]; k.tube([(-.064, 0, .048), (.064, 0, .048)], .0060, W, 7, "timber")
    with k.at(-.300, .450, .048, rz=math.pi / 2): k.lathe([(.014, -.050), (.041, -.050), (.043, -.047), (.043, .047), (.041, .050), (.014, .050)], "#F2EEE6", 20, surf="linen", cap=False)
    k.sheet_([[(-.300 + (j / 2 - .5) * .098, .450 + y, .048 + z) for j in range(3)] for y, z in ((-.120, .038), (-.080, .043), (-.040, .0445), (0, .0445))], "#F2EEE6", "linen", two=True, angle=89)
    with k.at(-.205, 0, .075): k.turned([(.040, 0), (.044, .004), (.046, .060), (.040, .100), (.024, .110), (.024, .114)], "#7FA0AE", seg=18); k.tube([(0, .110, 0), (0, .220, 0)], [.0055, .0045], W, 7, "timber"); k.ball(.010, W, 0, .226, 0, sy=1.2, seg=8, surf="timber")
    with k.at(.240, 0, .110, ry=.10): basket(k, .150, .200, .110, handles=False); [k.box(.110, .006, .150, c, .004 * i, .078 + .012 * i, .010, b=.001, rz=.10 + .06 * i, ry=.1 * i) for i, c in enumerate(("#8C6B45", "#4C6E7E"))]
    with k.at(.248, .118, .118, ry=.35, rx=-math.pi / 2 + .12, rz=.12): k.pic(0, -.080, .112, .158, "mag0")

@piece("waschmaschine", "bad", at=(-.95, 0, -.79, 0))
def waschmaschine(k):
    W, F = "#EFEBE1", .205; w, h = .420, .500
    [k.leg(s * .160, .150, .014, "#33353A", .014, "bun") for s in (-1, 1)]
    n = 32; sq = lambda i, z, r=.024: [(a, .262 + b, z) for a, b in rrect(w - 2 * i, .470 - 2 * i, r, 5, 4)]
    def match(R, r, z, cy=.208): return [(math.cos(a) * r, cy + math.sin(a) * r, z) for a in (math.atan2(y - cy, x) for x, y, _ in R)]
    with k.having(finish="china"):
        O = sq(0, 0); front = sq(.010, F); loft(k, [sq(0, -.205), sq(0, F - .010), sq(.003, F - .003), front, match(front, .150, F), match(front, .143, F - .012)], W, "painted", 40, wear=[0, .3, .5, .3, 0, 0])
        k.box(w - .02, .012, .40, W, 0, .490, -.004, b=.005)
    ring = lambda r, z: [(math.cos(TAU * i / n) * r, .208 + math.sin(TAU * i / n) * r, z) for i in range(n)]
    loft(k, [ring(.143, F - .012), ring(.146, F + .010), ring(.138, F + .020), ring(.120, F + .022), ring(.112, F + .014), ring(.108, F - .006)], CHROME, "metal", 50); loft(k, [ring(.108, F - .006), ring(.104, F - .030), ring(.110, F - .090)], "#5A5E63", "metal", 60); k.poly(ring(.110, F - .090), [(p[0], p[1]) for p in ring(.11, 0)], "#3B3E42", "metal", (0, 0, 1), ao=.4)
    for i, (x, y, rx, ry, c) in enumerate(((-.050, .152, .064, .040, "#A5463B"), (.040, .146, .066, .038, "#E4DBC6"), (.056, .184, .052, .030, "#5E8090"), (-.022, .188, .060, .028, "#D8A08A"))): washing(k, x, y, F - .056, rx, ry, .036, c, i + 1, 18, 9)
    with k.having(solid=False, finish="glass", ao=1): loft(k, [ring(r, F + z) for r, z in ((.112, .015), (.095, .023), (.060, .031), (.022, .034))], "#C9D8DC", "glass", 80, cap1=True)
    k.box(.018, .058, .018, CHROME, .136, .180, F + .016, b=.005, surf="metal"); k.tube([(-.140, .188, F + .008), (-.140, .228, F + .008)], .008, CHROME, 8)
    # the panel: drawer for the powder, dial, display
    k.plaque(0, .452, w - .024, .074, .006, "#DAD5C8", z=F, b=.003, wob=0); k.plaque(-.134, .452, .112, .056, .010, W, z=F + .001, b=.003, wob=0); k.plaque(-.134, .436, .070, .010, .004, "#C2BDB0", z=F + .010, b=.002, wob=0)
    with k.at(.010, .452, F + .006, rx=math.pi / 2): k.lathe([(.029, 0), (.029, .003), (.024, .005), (.022, .020), (.019, .023), (0, .0235)], CHROME, 20, cap=False); k.box(.004, .003, .018, "#33353A", 0, .0225, -.008, b=0)
    k.pic(.110, .436, .104, .034, "panel:wash", F + .0068); [k.disc_(.0055, ("#6E8F5B", "#C2BDB0", "#C2BDB0")[i], .078 + i * .026, .427, F + .006, 8, t=.003) for i in range(3)]
    k.plaque(.130, .052, .090, .048, .004, W, z=F, b=.002, wob=0); k.tube([(.112, .052, F + .005), (.148, .052, F + .005)], .0022, "#B9B4A6", 5)
    folded(k, -.090, .502, -.010, .190, .230, .114, ["#8CAAB4", "#E4DBC6", "#C98F7A"], 3, .06)   # what is clean lies on top
    with k.at(.120, .502, -.030, ry=-.2):
        k.softbox(.092, .130, .058, "#5F8CA0", r=.016, puff=.003, surf="painted", n=1, cs=2, hide="-y"); k.lathe([(.020, .128), (.022, .134), (.022, .156), (.018, .160)], "#E9E2D2", 14, -.018, 0, 0); k.tube(curve([(.020, .124, 0), (.044, .150, 0), (.058, .110, 0), (.044, .070, 0)], 3), .0075, "#5F8CA0", 7); k.pic(0, .030, .062, .062, "label2", .0325)
    with k.at(.360, 0, .100):   # the basket, full of washing
        basket(k, .260, .230, .190, color="#C2A06C", flare=1.22, e=2.2)
        for i, (x, y, z, r, h, c) in enumerate(((-.050, .182, .020, .074, .040, "#E9E2D2"), (.052, .178, .030, .068, .038, "#8CAAB4"), (.010, .198, -.040, .078, .038, "#D8A08A"), (-.008, .216, .018, .054, .030, "#C9A04A"))): washing(k, x, y, z, r, h, r * .9, c, i + 4)
        P = [[((j / 6 - .5) * .075 + .050 + .004 * math.sin(i + j), y, z + .004 * math.sin(j * 1.9 + i * .6)) for j in range(7)] for i, (y, z) in enumerate(((.085, .131), (.120, .134), (.155, .137), (.186, .139), (.203, .130), (.208, .108), (.206, .070)))]; stripedcloth(k, P, [(0, 1, "#F1EDE4"), (1, 2, RED), (2, 6, "#F1EDE4")], "jersey")

@piece("handtuch", "bad", at=(-.30, 0, -1.0, 0))
def handtuch(k):
    C, S = "#A0574A", "#EFE4CF"; n, m = 20, 18; P = []
    for i in range(m + 1):   # it hangs from its loop on the hook and falls in soft folds
        v = 1 - i / m; g = .24 + .76 * min(1, v * 1.9) ** .60; row = []
        for j in range(n + 1):
            u = j / n * 2 - 1; f = math.sin(u * 2.4 * math.pi + .8 + .8 * math.sin(v * 2.6)); d = .5 + .5 * math.cos(u * math.pi); row.append((u * .130 * g + .010 * math.sin(v * 3) * v, .880 - v * .450 * (1 - .035 * u * u * (1 - v)) - .050 * abs(u) ** 1.5 * (1 - v) * min(1, v * 9) - .010 * (u > .2) * v, .020 + .034 * (1 - v) + (.014 + .010 * v) * (1 + f) * (.45 + .55 * min(1, v * 3)) + .012 * d * (1 - v)))
        P.append(row)
    stripedcloth(k, P, [(0, 1, C), (1, 2, S), (2, 3, C), (3, 5, S), (5, 6, C), (6, 7, S), (7, 13, C), (13, 14, S), (14, 18, C)], "pile", hem=C)
    k.fringe(P[0], [(0, -1, .1)] * (n + 1), .016, S); k.tube(curve([(-.014, .872, .060), (-.006, .898, .068), (.006, .898, .068), (.014, .872, .060)], 3), .0026, S, 5, "linen")

@piece("badematte", "bad", at=(.62, 0, -.20, 0), flat=True)
def badematte(k):
    C, D = "#7FA6B5", "#E6E1D3"; r = lambda i, y: [(a, y, -b) for a, b in rrect(.56 - 2 * i, .32 - 2 * i, max(.012, .042 - i * .5), 5, 4)]
    with k.having(solid=False):
        loft(k, [r(.002, 0), r(0, .006), r(.006, .013), r(.022, .0145)], C, "pile", 80); loft(k, [r(.022, .0145), r(.030, .0155), r(.046, .0155), r(.054, .0145)], D, "pile", 80); loft(k, [r(.054, .0145), r(.090, .0150), r(.130, .0150)], C, "pile", 80, cap1=True)
        for i in range(6):   # tufted dots
            for j in range(3): x, z = (i - 2.5) * .076 + (.0 if j != 1 else .0), (j - 1) * .072; k.lathe([(.0205, .0140), (.0195, .0195), (.0110, .0225), (0, .0232)], D, 12, x, 0, z, "pile", cap=False)
    k.cord([(p[0], .008, p[2]) for p in r(.001, 0)], .0040, tone(C, .82), "linen", 4)

@piece("badeente", "bad", at=(.64, 0, -.74, 0), on=.30)
def badeente(k):
    def duck(x, z, s, ry, scarf=None):
        Y, O = "#E3B93C", "#D07F31"
        with k.at(x, .300, z, ry=ry, s=s), k.having(finish="varnish"):   # it looks along +x
            def body(a, b, c): t = max(0, -a - .25); return (a * .066, .030 + b * (.034 if b < 0 else .032) + .052 * t ** 1.4 - (.010 * max(0, a) if b > 0 else 0), c * .049 * (1 - .55 * t))
            ball_(k, body, Y, 20, 11); ball_(k, lambda a, b, c: (.030 + a * .036, .092 + b * .035, c * .034), Y, 20, 11)
            ball_(k, lambda a, b, c: (.069 + a * .019, .0835 + b * (.0072 if b > 0 else .0035) + .0055 * max(0, a) ** 2 - .0016 * c * c, c * .0170 * (1 - .22 * a * a)), O, 14, 7); ball_(k, lambda a, b, c: (.066 + a * .0165, .0805 + b * .0042 + .0030 * max(0, a) ** 2, c * .0138), tone(O, .80), 10, 5)   # a broad bill, a little open
            k.lathe([(.0290, .044), (.0255, .058), (.0285, .074)], Y, 14, .027, 0, 0, cap=False)   # neck
            def skin(x, y): a = x / .066; f = max(0, -a - .25); b = y - .030 - .052 * f ** 1.4 + .010 * max(0, a); b /= .034 if b < 0 else .032; return .049 * (1 - .55 * f) * math.sqrt(max(.03, 1 - a * a - b * b))   # how far the body reaches to the side there
            for q in (-1, 1):   # the wings lie on the body
                def wing(a, b, c): x, y = -.013 + a * .034, .037 + b * .0165 * (1 - .30 * max(0, -a)) + .010 * max(0, -a) ** 1.5; return (x, y, q * (skin(x, y) + (.0085 * abs(c) if c * q > 0 else -.006) - .0015 + .004 * max(0, -a) ** 3))
                ball_(k, wing, tone(Y, .95), 14, 8)
                with k.at(.030, .092, 0, ry=math.atan2(.70, q * .62), rx=-.32): k.ball(.0088, "#F7F4EC", 0, 0, .0325, sz=.38, seg=10); k.ball(.0056, "#2B2622", 0, .0003, .0345, sz=.50, seg=9); k.poly([(.0018 + math.cos(TAU * i / 6) * .0014, .0026 + math.sin(TAU * i / 6) * .0014, .0373) for i in range(6)], [(0, 0)] * 6, "#FFFFFF", "painted", (0, 0, 1))
            if scarf: loop(k, [(.022 + math.cos(TAU * i / 16) * .0295, .063 + .002 * math.sin(i), math.sin(TAU * i / 16) * .0285) for i in range(16)], .0064, scarf, 7, "linen")
    duck(-.14, -.02, 1, -.75, RED); duck(.015, .045, .68, -2.0 + 1.35)

# ---------- the garden behind the house ----------
BEAM, STONE, LEAF, BLUE, IVORY = "#5B4232", "#CFC6B4", "#4F7A45", "#416E7F", "#EFE8D8"
T1, T2 = (-.92, -.68), (-.92, .22)
def twig(k, p, d, ln, name, mid, ao=(.6, 1), color="#FFFFFF", segs=1, wd=1.0, bend=.18): k.spray(p, d, ln, name, roll=k.R.random() * 6.28, bend=bend, wd=wd, mid=mid, ao=ao, color=color, segs=segs, soft=.35)
def lay(k, q, n, s, pic, mid, ao=1.0, color="#FFFFFF", soft=.55, wind=.12, crop=(.10, .12, .97, .97)):
    """A leafy twig that lies on a crown or a hedge with its face towards n, like a shingle; mid: middle of the round shape it belongs to."""
    n = norm(n); X = norm(cross((0, 1, 0) if abs(n[1]) < .92 else (0, 0, -1), n)); Y = cross(n, X); a = k.R.random() * TAU; c, d = math.cos(a) * s / 2, math.sin(a) * s / 2; X, Y = add(mul(X, c), mul(Y, d)), add(mul(X, -d), mul(Y, c)); P = [add(q, add(mul(X, u), mul(Y, v))) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    k.poly(P, k.cell(pic, *crop), color, "leaf", [norm(add(norm(sub(p, mid)), mul(n, soft))) for p in P], ao=[min(1, ao * (.84 + .22 * (p[1] - q[1] > 0))) for p in P], wind=[wind] * 4)
def crown(k, x, y, z, rx, ry, rz, n, names, ln, color="#FFFFFF"):
    """A cushion of leaves round (x, y, z): a dark coat inside, over it small twigs that lie on it like shingles, and a few tips that stand out."""
    mid = (x, y - ry * .65, z); j = lambda f: (k.R.random() - .5) * f
    for i in range(n):
        t = 1 - 2 * (i + .5) / n; a = i * 2.39996 + x * 9; q = math.sqrt(1 - t * t); u = (math.cos(a) * q, t, math.sin(a) * q); lo = .5 + .5 * t; at = lambda s: (x + u[0] * rx * s, y + u[1] * ry * s, z + u[2] * rz * s); name = names[i % len(names)]; c = mixc("#D6D2AC", color, .3 + .7 * k.R.random())
        if i % 4 == 0: lay(k, at(.66), add(u, (j(.5), j(.5), j(.5))), ln * 1.18, name, mid, .50 + .14 * lo, mixc("#A9AE88", color, .3))
        elif i % 4 == 2: k.spray(at(.62), (u[0] + j(.5), u[1] * .8 + .28 + j(.4), u[2] + j(.5)), ln * (.72 + .30 * k.R.random()), name, roll=k.R.random() * TAU, bend=.22, wd=1.0, mid=mid, ao=(.55 + .15 * lo, .78 + .22 * lo), color=c, segs=1, soft=.4)
        else: lay(k, at(.88 + j(.16)), add(u, (j(.9), j(.7) + .15, j(.9))), ln * (.82 + .36 * k.R.random()), name, mid, .68 + .32 * lo, c)
def trunk_(k, x, z, sd, more=0):
    """The trunk of one of the two apple trees. more: a sleeve that lies just over it (what hangs on the tree brings its tree along)."""
    lean = (.012, -.010)[sd]; tr = curve([(x + .004, -.02, z), (x, .10, z), (x + lean, .45, z + .006), (x + lean * 1.6, .76, z), (x + lean, .96, z)], 3)
    k.tube(tr, [r + more for r in (.070, .058, .050, .047, .046, .045, .044, .043, .044, .047, .045, .040, .030)], "#FFFFFF", 11, "bark", flare=lambda a, i: 1 + (.34 * max(0, math.sin(a * 2.5 + sd)) ** 2 if i < 2 else 0)); return tr
def outwindow(k, x, y, w, h, frame="frame", shutter="door"):
    """A window of the house seen from the garden: curtains and warm light behind the glass, a stone sill, open shutters."""
    d = -.055; o = dict(surf="painted", b=.003, wob=0, keep=True)
    with k.having(solid=False):
        with k.having(finish="lamp"): k.poly([(x - w / 2, y - h / 2, d - .030), (x + w / 2, y - h / 2, d - .030), (x + w / 2, y + h / 2, d - .030), (x - w / 2, y + h / 2, d - .030)], [(0, 0), (.5, 0), (.5, .5), (0, .5)], "#C39A62", "painted", (0, 0, 1), ao=[.9, .9, .6, .6])
        for s in (-1, 1):   # gathered curtains
            P = [[(x + s * (w / 2 - .012 - (w * .30 * (1 - .55 * math.exp(-((v / 5 - .38) / .22) ** 2))) * (j / 8)), y - h / 2 + h * v / 5, d - .018 + .006 * math.sin(j * 1.9)) for j in range(9)] for v in range(6)]; P = P if s < 0 else [q[::-1] for q in P]
            with k.having(finish="lamp"): k.sheet_(P, "#EDE2C8", "linen")
    for s in (-1, 1): k.plaque(x + s * (w - .026) / 2, y, .026, h, .030, frame, z=d, vert=True, **o); k.plaque(x, y + s * (h - .026) / 2, w - .05, .026, .030, frame, z=d, vert=False, **o)
    k.plaque(x, y, .022, h - .05, .030, frame, z=d + .004, vert=True, **o); k.plaque(x, y + h * .14, w - .05, .013, .024, frame, z=d, vert=False, **o); k.pane_(x, y, w - .04, h - .04, d + .008, "#E3ECEA")
    k.box(w + .070, .026, .095, "#FFFFFF", x, y - h / 2 - .024, .010, b=.007, surf="ashlar", hide="-z")
    for s in (-1, 1):
        with k.at(x + s * (w / 2 + .004), y - h / 2, .010, ry=-s * .10):
            a = .118; c = s * a / 2
            for q in (0, 1): k.plaque(s * (.011 + q * (a - .022)), h / 2, .022, h, .015, shutter, b=.003, surf="painted", vert=True, slim=True)
            for q in (.012, h * .5, h - .012): k.plaque(c, q, a - .044, .022, .015, shutter, b=.003, surf="painted", vert=False, slim=True)
            for lo, hi in ((.024, h * .5 - .012), (h * .5 + .012, h - .024)): m = 5; [k.bar((c - a / 2 + .020, lo + (hi - lo) * (i + .5) / m, .008), (c + a / 2 - .020, lo + (hi - lo) * (i + .5) / m, .008), (hi - lo) / m * 1.2, .004, shutter, "painted", norm((0, .7, 1)), 0, 0, caps=False) for i in range(m)]
def glow(k, p):
    """One bulb of a string of lights: it hangs from p and shines in the evening."""
    with k.having(finish="lamp"): ball_(k, lambda u, v, w: (p[0] + u * .0140, p[1] - .029 + v * .0180, p[2] + w * .0140), "#FBE3B4", 8, 5)
def houseback(k):
    """The back of the player's house: plaster between beams on a stone foot, terrace door, two windows, the lowest rows of the roof."""
    with k.on("+z", -1):
        W = [(.12, .420, .36, .84), (-.60, .76, .30, .34), (.85, .76, .30, .34)]; k.wallface(-1.40, 1.2, W, "wall", 0, 1.36, reveal=.07)
        for a, b in ((-1.40, -.075), (.315, 1.2)): n = round((b - a) / .17); [k.plaque(a + (b - a) * (i + .5) / n, .044, (b - a) / n - .006, .088, .016 + .004 * k.R.random(), "#FFFFFF", surf="ashlar", b=.007, vert=False, wob=.001) for i in range(n)]
        t = lambda p, q, w=.046: k.timber(p, q, BEAM, w, .014)
        for a, b in ((-1.40, -.080), (.320, 1.2)): t((a, .108), (b, .108), .042)
        t((-1.40, .985), (1.2, .985), .044); t((-1.40, 1.318), (1.2, 1.318), .054)
        for x in (-1.372, -.268, .492, 1.176): t((x, .108), (x, 1.318))
        for x in (-.082, .322): t((x, .090), (x, .985), .034)
        for a, b in (((-1.34, 1.00), (-1.08, 1.30)), ((-.300, 1.00), (-.560, 1.30)), ((-.235, 1.00), (-.020, 1.30)), ((.462, 1.00), (.262, 1.30)), ((.525, 1.00), (.760, 1.30)), ((1.145, 1.00), (.910, 1.30)), ((-1.08, .13), (-1.35, .62)), ((-.560, .13), (-.290, .60)), ((.740, .13), (.515, .52))): t(a, b, .036)
        t((-.82, 1.00), (-.82, 1.30), .036); t((.835, 1.00), (.835, 1.30), .036); outwindow(k, -.60, .76, .30, .34); outwindow(k, .85, .76, .30, .34); k.flowerbox(.85, .535, .36, "mix", "#7A5A40")
        # terrace door with a glass half, a step, a lantern
        x = .12; z = -.050; o = dict(surf="painted", b=.003, wob=0, keep=True)
        for s in (-1, 1): k.plaque(x + s * .168, .420, .024, .84, .046, "frame", z=z, vert=True, **o)
        k.plaque(x, .828, .312, .024, .046, "frame", z=z, vert=False, **o)
        for s in (-1, 1): k.plaque(x + s * .131, .415, .050, .800, .024, "door", z=z, vert=True, **o)
        for y, h in ((.040, .052), (.330, .056), (.792, .048)): k.plaque(x, y, .212, h, .024, "door", z=z, vert=False, **o)
        k.plaque(x, .184, .212, .236, .010, "door*.9", z=z, vert=True, **o); k.plaque(x, .184, .160, .180, .018, "door", z=z, vert=True, **dict(o, b=.007)); k.plaque(x, .563, .012, .410, .018, "door", z=z, vert=True, **o); k.plaque(x, .563, .212, .012, .018, "door", z=z, vert=False, **o)
        with k.having(solid=False, finish="lamp"): k.poly([(x - .11, .355, z - .020), (x + .11, .355, z - .020), (x + .11, .770, z - .020), (x - .11, .770, z - .020)], [(0, 0), (.3, 0), (.3, .6), (0, .6)], "#C39A62", "painted", (0, 0, 1), ao=[.9, .9, .6, .6]); k.sheet_([[(x - .108 + .216 * j / 16, y, z - .010 + .005 * math.sin(j * 1.7)) for j in range(17)] for y in (.355, .56, .60)], "#EDE2C8", "linen")
        k.pane_(x, .563, .214, .412, z + .010, "#E3ECEA"); k.plaque(x + .131, .395, .020, .080, .006, BRASS, z=z + .024, b=.002, wob=0); k.tube([(x + .131, .412, z + .028), (x + .131, .412, z + .046), (x + .090, .410, z + .050)], .0045, BRASS, 7); k.box(.44, .034, .130, "#FFFFFF", x, -.004, .040, b=.009, surf="ashlar", hide="-z-y")
        k.walllamp(.405, .830, .95)
        for q in (-.62, -.10, .60, 1.08): k.box(.040, .046, .120, tone(BEAM, 1.15), q, 1.322, .055, b=.005, surf="timber", hide="-z")   # rafter ends
    # the eaves, broken off behind like a model
    k.slope((-1.47, 1.352, -.872), (1.270, 1.352, -.872), (1.270, 1.480, -1.085), (-1.47, 1.480, -1.085), "roof", .022, hidden_under=True, edge=False); k.gutter(-1.475, 1.275, 1.345, -.850, .018)
    for x in (-1.47, 1.27): s = 1 if x > 0 else -1; k.poly([(x, 1.330, -.872), (x, 1.352, -.872), (x, 1.480, -1.085), (x, 1.330, -1.085)][::-s], [(0, 0), (0, .03), (.3, .2), (.3, 0)][::-s], "#E9E0CC", "painted", (s, 0, 0))
    k.poly([(-1.40, 1.36, -1.085), (-1.40, 1.36, -1.0), (1.2, 1.36, -1.0), (1.2, 1.36, -1.085)], [(0, 0), (0, .1), (1, .1), (1, 0)], "wall", "plaster", (0, 1, 0), ao=.5); k.poly([(1.2, 0, -1.0), (1.2, 0, -1.085), (1.2, 1.36, -1.085), (1.2, 1.36, -1.0)], [(0, 0), (.085, 0), (.085, 1.36), (0, 1.36)], "wall", "plaster", (1, 0, 0))
    k.tube([(1.168, 1.330, -.862), (1.168, 1.290, -.880), (1.168, 1.250, -.966), (1.168, .060, -.966), (1.168, .025, -.930)], .0125, "#A9AEB3", 8)

@shell("garten")
def garten(k):
    X0, X1 = -1.40, 1.206
    with k.having(flat=1, ao=1, solid=False):   # the lawn, mown in stripes; it runs a little over the edge of the earth
        S = k._side("grass"); xs = [X0 + (X1 - X0) * i / 13 for i in range(14)]
        for i, (a, b) in enumerate(zip(xs, xs[1:])):
            c = ("#F4F6EA", "#E2EAD0")[i // 2 % 2]
            for z0, z1 in ((-1, -.3), (-.3, .35), (.35, 1.0)): k.poly([(a, 0, z1), (b, 0, z1), (b, 0, z0), (a, 0, z0)], [(p[0] / S, -p[1] / S) for p in ((a, z1), (b, z1), (b, z0), (a, z0))], c, "grass", (0, 1, 0))
        k.patch([(-.18, -.285), (.32, -.270), (.80, -.300), (1.19, -.280), (1.19, -.99), (-.17, -.99)], "paving", .011, wobble=.010, skirt=False)
    with k.having(ao=1, solid=False):   # the cut edge: turf, dark soil, a few stones
        S = k._side("soil"); e = lambda t: .012 * noise3(t * 6, 1, 2) + .008 * noise3(t * 17, 4, 1)
        def side(P, n, N):
            for i in range(n):
                a, b = P(i / n), P((i + 1) / n); u0, u1 = a[3], b[3]
                for y0, y1, o0, o1, col, sf, w in ((-.105, -.030, -.004, 0, "#FFFFFF", "soil", 0), (-.030, .0, .006, 0, "#D9DEC4", "grass", .3)):
                    q = lambda p, y, o, j=0: (p[0] + N[0] * o, y + (e(p[3] + j) if y == -.030 else 0), p[2] + N[2] * o); k.poly([q(a, y0, o0), q(b, y0, o0), q(b, y1, o1), q(a, y1, o1)], [(u0 / S, y0 / S), (u1 / S, y0 / S), (u1 / S, y1 / S), (u0 / S, y1 / S)], col, sf, N, ao=[.7, .7, .95, .95])
        side(lambda t: (X0 + (X1 - X0) * t, 0, 1.0, (X1 - X0) * t), 26, (0, 0, 1)); side(lambda t: (X1, 0, 1.0 - 2.085 * t, 3 + 2.085 * t), 20, (1, 0, 0))
        for i in range(9): t = rnd(i * 3.3); k.rock(X0 + .1 + (X1 - X0 - .2) * ((i + t) / 9), -.080 + .025 * rnd(i * 7), 1.0, .050 + .03 * t, .035, .020, "#FFFFFF", seed=i, surf="ashlar", sub_=2)
    houseback(k)
    # a clipped hedge: a dark core that never shows, leaves that lie on all its sides, fresh shoots on top, a rose that has grown through
    k.softbox(.110, .370, 1.90, "#4E5A44", -1.300, 0, -.030, r=.04, puff=.004, surf="grass", n=2, cs=1, hide="-y-x"); j = lambda f: (k.R.random() - .5) * f; H = .435; G = ("shrub", "beech1", "shrub", "beech0", "shrub"); c = lambda: mixc("#C9CEA2", "#FFFFFF", k.R.random())
    for i in range(23):
        z = -.965 + 1.93 * (i + .5) / 23
        for r in range(5): y = .030 + .395 * (r + .5) / 5 + j(.05); lay(k, (-1.205 + j(.030), y, z + j(.05)), (1, .30 + j(.6), j(.7)), .148 * (.86 + .36 * k.R.random()), G[(i + r * 2) % 5], (-1.42, .10, z), .52 + .46 * y / H, c())
        for r in range(2): lay(k, (-1.340 + .095 * r + j(.03), H + j(.022), z + j(.05)), (.25 + j(.5), 1, j(.6)), .150 * (.86 + .32 * k.R.random()), G[(i + r) % 5], (-1.36, .05, z), .96, c())
        for r in range(2): k.spray((-1.375 + .150 * k.R.random(), H - .055, z + j(.08)), (j(.7) + .15 * r, 1, j(.8)), .085 + .050 * k.R.random(), ("beech0", "shrub")[r], roll=k.R.random() * TAU, bend=.15, wd=.9, mid=(-1.38, .10, z), ao=(.7, 1), color=mixc("#E4E8BE", "#FFFFFF", k.R.random()), segs=1, soft=.3)
    for i in range(14): y = .030 + .40 * (i // 2 + .5) / 7; lay(k, (-1.345 + .105 * (i % 2) + j(.03), y + j(.03), .950 + j(.016)), (.15 + j(.6), .30 + j(.4), 1), .150 * (.9 + .3 * k.R.random()), G[i % 5], (-1.30, .10, .70), .52 + .46 * y / H, c())
    for y, z, s in ((.30, -.33, .17), (.37, -.22, .15), (.21, -.25, .14), (.40, -.36, .13), (.36, .47, .16), (.27, .55, .14)): lay(k, (-1.178, y, z), (1, .35 + j(.3), j(.4)), s, "rose", (-1.42, .10, z), .98, crop=(.02, .02, .98, .98))
    # two apple trees; the front one bears fruit
    for (x, z), sd, fr in ((T1, 0, 0), (T2, 1, 1)):
        tr = trunk_(k, x, z, sd); m = len(tr) - 1; top = tr[-1]
        for q, (a, l, up) in enumerate(((.4, .24, .16), (1.7, .20, .20), (2.9, .23, .17), (4.1, .21, .15), (5.2, .22, .22))): s_ = tr[-1 - q % 3 * 2]; k.tube(curve([s_, (s_[0] + math.cos(a) * l * .5, s_[1] + up * .45, s_[2] + math.sin(a) * l * .5), (s_[0] + math.cos(a) * l, s_[1] + up, s_[2] + math.sin(a) * l)], 3), [.024, .018, .014, .011, .008, .006], "#FFFFFF", 6, "bark")
        for dx, dy, dz, r, n in ((0, 1.16, 0, .240, 92), (.150, 1.050, .080, .165, 46), (-.110, 1.080, -.120, .160, 42), (-.070, 1.120, .140, .150, 40), (.090, 1.260, -.090, .150, 40)): crown(k, x + dx, dy, z + dz, r, r * .82, r, n, ("beech1", "birch", "beech0") if sd else ("beech0", "beech1", "linden"), .150)
        if fr:
            for i in range(11): a = -.9 + i * .47; r = .235 + .03 * (i % 3); yy = 1.00 + .24 * rnd(i * 5.1); apple(k, x + .02 + math.cos(a) * r, yy, z + .02 + math.sin(a) * r, .0235, ("#8C2C24", "#9C3C2B", "#8F3325")[i % 3], .3, i, seg=8)
            for i, (dx, dz) in enumerate(((.17, .13), (.09, .21), (.23, -.02))): apple(k, x + dx, 0, z + dz, .022, "#8F3325", 1.2, i * 2, seg=8)
    # a string of lights from the house to the front tree, for long evenings
    a, b = (.492, 1.000, -.965), (-.868, .985, .170); L = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - .150 * 4 * t * (1 - t), a[2] + (b[2] - a[2]) * t); k.tube([L(i / 18) for i in range(19)], .0034, "#3B3A38", 4, "linen", keep=True); k.light(*L(.55), .55, "#FFCF8E", "lamp")
    for i in range(12): p = L((i + .6) / 12.2); k.lathe([(.0075, -.014), (.0085, 0), (.0040, .006)], "#3B3A38", 6, *p, cap=False); glow(k, p)
    # tufts and flowers where the mower does not reach
    k.tufts([(x + a, z + b) for x, z in (T1, T2) for a, b in ((.07, .05), (-.06, .06), (.05, -.07))], h=.075); k.tufts([(-1.17, -.93 + i * .19) for i in range(11)], h=.08); k.tufts([(-.22, -.95), (-.20, -.42), (-.21, -.62)], h=.055)
    for x, z, n, s in ((-1.13, -.22, "daisy", .13), (-1.12, .44, "lavender", .17), (-1.14, -.80, "fern", .17), (-1.12, .02, "poppy", .15), (1.13, .94, "grass2", .11), (-1.12, .97, "daisy", .10), (-.30, .955, "daisy", .06), (.44, .965, "grass1", .055)): k.plant(n, x, 0, z, s * 1.05, s, n=3)

def rope(k, pts, r=.005, color="#D3C5A2", knots=()):
    k.tube(pts, r, color, 6, "wool", keep=True); [k.ball(r * 2.1, color, *p, seg=7, surf="wool", sy=1.2) for p in knots]
@piece("gartenbank", "garten", at=(-.42, 0, -.84, 0))
def gartenbank(k):
    W, w = "#A0764A", .443
    with k.at(s=1.22):   # cast-iron ends with a scroll at the arm, slats of oiled wood
        for sx in (-1, 1):
            X = sx * (w / 2 - .036); T_ = lambda P, r, n=7, m=3: k.tube(curve([(X, *p) for p in P], m), r, IRON, n, keep=True)
            T_([(.004, .126), (.040, .108), (.092, .096), (.135, .101), (.152, .112)], [.0105] + [.0085] * 11 + [.0095]); T_([(.004, -.130), (.050, -.102), (.110, -.082), (.160, -.080), (.230, -.097), (.310, -.122), (.386, -.147)], [.0105] + [.0085] * 16 + [.0065, .0060]); T_([(.150, .112), (.150, .020), (.149, -.078)], .0080, 6, 1)
            T_([(.258, -.104), (.272, -.064), (.273, .010), (.268, .076), (.248, .114), (.220, .116), (.206, .098), (.214, .080), (.230, .084)], [.0080] * 20 + [.0070, .0062, .0056, .0060, .0075]); T_([(.150, .110), (.178, .100), (.206, .104)], .0070, 6); T_([(.140, .088), (.098, .062), (.074, .010), (.090, -.050), (.124, -.080)], .0056, 6); k.ring(X, .210, .006, .0540, .0046, IRON, axis="x", seg=18, tube=5, surf="metal"); k.ring(X, .210, .006, .0200, .0038, IRON, axis="x", seg=12, tube=5, surf="metal"); [k.tube([(X, .210 + math.sin(a) * .020, .006 + math.cos(a) * .020), (X, .210 + math.sin(a) * .054, .006 + math.cos(a) * .054)], .0036, IRON, 4) for a in (.79, 2.36, 3.93, 5.50)]
        for i, z in enumerate((-.058, -.020, .018, .056, .094)): k.box(w, .018, .033, tone(W, (1, 1.07, .95, 1.04, .98)[i]), 0, .159 - .004 * (i == 4), z, surf="timber", b=.006, keep=True, wob=0, rx=.10 * (i == 4))
        for i, (y, z) in enumerate(((.214, -.0785), (.258, -.0925), (.302, -.1065), (.346, -.1200))): k.box(w, .036, .016, tone(W, (1.03, .96, 1.06, 1)[i]), 0, y, z, surf="timber", b=.006, rx=-.31, keep=True, wob=0)
        k.block(-w / 2, w / 2, -.12, .10); k.anchor("seat", -w * .24, .177, .02); k.anchor("seat", w * .24, .177, .02)
    k.pillow(.165, .160, "#C69B48", -.150, .224, -.018, t=.066, n=7, surf="linen", ry=.10, rx=-.34)
    with k.at(.130, .218, .010, ry=-.25):   # a straw hat and gardening gloves
        with k.having(solid=False): k.lathe([(.094, .006), (.080, .002), (.052, .006), (.048, .010), (.046, .036), (.036, .052), (.016, .058), (0, .058)], "#D9BE82", 22, surf="wicker", cap=False, sz=.92)
        k.lathe([(.0500, .010), (.0485, .022)], "#7F322B", 22, surf="linen", cap=False, sz=.92)
    for i, (x, z, a) in enumerate(((.012, .070, .5), (.030, .052, -.2))):
        with k.at(x, .222 + i * .008, z, ry=a): k.softbox(.030, .009, .050, "#7E8F62", r=.004, puff=.002, n=1, cs=1); [k.tube([((j - 1.5) * .0072, .005, -.022), ((j - 1.5) * .0090, .006, -.046 + .004 * abs(j - 1.5))], .0036, "#7E8F62", 5, "linen") for j in range(4)]; k.box(.032, .010, .012, "#C9B27C", 0, 0, .026, b=.003, surf="linen")

@piece("gartentisch", "garten", at=(.60, 0, -.62, 0))
def gartentisch(k):
    G, W, C = "#3F5148", "#A97C4E", BLUE
    for i in range(3):   # iron foot with three scrolls
        a = i * TAU / 3 + .5; P = lambda r, y: (math.cos(a) * r, y, math.sin(a) * r); k.tube(curve([P(.018, .200), P(.045, .110), P(.110, .050), P(.150, .012)], 4), [.0095] * 9 + [.0085, .0085, .0080, .0095], G, 7, "metal"); k.ball(.013, G, *P(.153, .010), sy=.7, seg=8, surf="metal"); k.tube(curve([P(.020, .300), P(.060, .345), P(.115, .392), P(.150, .398)], 3), .0065, G, 6, "metal")
    k.lathe([(.020, .10), (.024, .13), (.013, .16), (.011, .30), (.018, .33), (.018, .39)], G, 12, surf="metal", cap=False)
    R, n = .220, 9
    for i in range(n):   # planks sawn to a circle
        a, b = -R + 2 * R * i / n + .0014, -R + 2 * R * (i + 1) / n - .0014; m = 4; h = lambda x: math.sqrt(max(0, R * R - x * x)); xs = [a + (b - a) * j / m for j in range(m + 1)]; O = [(x, h(x)) for x in xs] + [(x, -h(x)) for x in xs[::-1]]; c = tone(W, (1.04, .97, 1.08, 1.0, .95, 1.06, .99, 1.05, .98)[i]); s_ = k._side("timber"); o = i * .37
        k.poly([(x, .425, z) for x, z in O], [(z / s_ + o, x / s_ + o) for x, z in O], c, "timber", (0, 1, 0), wear=.2)
        for (x0, z0), (x1, z1) in zip(O, O[1:] + O[:1]): N = norm((z1 - z0, 0, x0 - x1)); N = N if N[0] * (x0 + x1) + N[2] * (z0 + z1) > 0 else mul(N, -1); k.poly([(x0, .403, z0), (x1, .403, z1), (x1, .425, z1), (x0, .425, z0)], [(z0 / s_, 0), (z1 / s_, 0), (z1 / s_, .03), (z0 / s_, .03)], tone(c, .92), "timber", N, wear=[0, 0, .6, .6])
    k.ring(0, .404, 0, .200, .0060, G, seg=24, tube=5, surf="metal")
    def bistro(x, ry, cush):   # folding chair: iron frame, painted slats
        with k.at(x, 0, 0, ry=ry):
            for s in (-1, 1):
                q = s * .122; k.tube(curve([(q, .004, .140), (q, .130, .060), (q, .255, -.030), (q, .380, -.112), (q, .515, -.160)], 3), .0068, G, 7, "metal"); k.tube([(q * .90, .004, -.150), (q * .90, .130, -.010), (q * .90, .236, .108)], .0068, G, 7, "metal"); k.tube([(q, .238, -.10), (q, .240, .118)], .0060, G, 6, "metal"); k.ball(.0095, G, q, .004, .140, seg=6, surf="metal"); k.ball(.0095, G, q * .9, .004, -.150, seg=6, surf="metal")
            k.tube([(-.110, .060, -.095), (.110, .060, -.095)], .0052, G, 5, "metal"); k.tube(curve([(-.122, .515, -.160), (-.070, .548, -.170), (0, .560, -.173), (.070, .548, -.170), (.122, .515, -.160)], 3), .0068, G, 7, "metal")
            for i in range(6): k.board(.258, .012, .030, C, 0, .242, -.092 + i * .038, b=.004, surf="painted")
            for y, z in ((.350, -.095), (.405, -.122), (.460, -.143)): k.board(.236, .036, .010, C, 0, y - .018, z + .010, b=.004, surf="painted", rx=-.34)
            if cush: k.cushion(.225, .022, .215, cush, 0, .254, .004, crown=.010, r=.045, n=4, dent=.6)
    bistro(-.360, math.pi / 2, "#E6D9BC"); bistro(.360, -math.pi / 2, "#E6D9BC")
    T = .425
    with k.at(-.070, T, -.045):   # a jug of lemonade with slices
        with k.having(solid=False): k.lathe([(.033, .003), (.040, .020), (.041, .060), (.034, .088)], "#E8CF74", 18, surf="painted", cap=False); k.disc(.034, "#EBD680", 0, .088, 0, 18)
        for i, (x, z, a) in enumerate(((.008, .010, .3), (-.012, -.006, -.4), (.010, -.014, .2))): k.lathe([(.013, 0), (.013, .003), (.011, .0036), (0, .0036)], ("#DDB53A", "#DDB53A", "#93A94A")[i], 10, x, .087 + .002 * i, z, cap=False)
        k.glassware([(.036, 0), (.044, .018), (.046, .060), (.037, .100), (.034, .118), (.040, .136)], 0, 0, 0, "#E8F0EC", 18); k.tube(curve([(-.036, .118, 0), (-.070, .112, 0), (-.074, .070, 0), (-.044, .040, 0)], 3), .0046, "#DDE8E4", 7); k.tube([(.012, .070, .004), (.034, .165, .010)], [.0042, .0032], W, 6, "timber")
    for x, z, c in ((.085, .075, "#8A332A"), (.105, -.075, "#4E7E8C")):
        with k.having(solid=False): k.lathe([(.017, .002), (.021, .048), (0, .048)], "#E8CF74", 12, x, T, z, cap=False)
        k.glassware([(.019, 0), (.024, .072)], x, T, z, "#E8F0EC", 12); k.tube([(x - .008, T + .010, z), (x + .006, T + .070, z + .002), (x + .014, T + .102, z + .004)], .0026, c, 5)
    k.vase(-.050, T, .100, .082, "#4C6F94", 0)
    for a, h, s in ((.3, .165, 1), (2.4, .135, .85), (4.4, .150, .92)): sunflower(k, (-.050, T + .075, .100), (-.050 + math.cos(a) * .040, T + h, .100 + math.sin(a) * .035), .034 * s, (math.cos(a) * .6 + .35, .55, math.sin(a) * .5 + .75))
def sunflower(k, a, b, r, face, stem=.0032, leaves=1):
    """A sunflower: stalk from a to b, head of radius r that looks to `face`."""
    f = norm(face); X = norm(cross((0, 1, 0), f)); Y = cross(f, X); k.tube(curve([a, (a[0] + (b[0] - a[0]) * .35, a[1] + (b[1] - a[1]) * .6, a[2] + (b[2] - a[2]) * .35), b], 3), [stem * 1.15, stem], "#6E8B49", 6)
    for i in range(18):
        t = TAU * i / 18 + (i % 2) * .05; c, s = math.cos(t), math.sin(t); o = add(mul(X, c), mul(Y, s)); w = r * .30; p0 = add(b, mul(o, r * .42)); p1 = add(add(b, mul(o, r * (1.0 if i % 2 else .90))), mul(f, r * (.10 if i % 2 else .22))); tn = add(mul(X, -s), mul(Y, c)); m = add(lerp(p0, p1, .5), mul(f, r * .13))
        with k.having(solid=False): k.poly([p0, add(m, mul(tn, -w / 2)), p1, add(m, mul(tn, w / 2))], [(0, 0), (.05, .02), (.1, 0), (.05, -.02)], ("#DDAA2E", "#E3B93F", "#D39A28")[i % 3], "painted", [f] * 4, two=True, ao=[.7, .9, 1, .9])
    old = k.m; k.m = old * M(b, X, f, cross(X, f)); k.lathe([(r * .52, 0), (r * .50, r * .14), (r * .34, r * .20), (r * .18, r * .15), (0, r * .14)], "#5E3F28", 14, surf="wool", cap=False); k.m = old
    for i in range(leaves): t = .42 + .22 * i; q = lerp(a, b, t); s = 1 if i % 2 else -1; k.leafblade(q, (s * .8, .5, .5), r * 1.6, r * 1.1, "#6B8A48", bend=.9, n=3)

@piece("grill", "garten", at=(1.00, 0, -.22, 0))
def grill(k):
    B, S = "#36322E", STEEL; y0 = .335
    for i in range(3): a = i * TAU / 3 + 1.1; k.tube([(math.cos(a) * .150, .012 if i else .030, math.sin(a) * .150), (math.cos(a) * .075, y0 - .050, math.sin(a) * .075)], .0085, S, 8, "metal")
    for i in (1, 2): a = i * TAU / 3 + 1.1; k.ball(.0135, B, math.cos(a) * .152, .012, math.sin(a) * .152, seg=8)
    for s in (-1, 1):   # two little wheels
        with k.at(math.cos(1.1) * .150 + s * .030, .030, math.sin(1.1) * .150, rz=math.pi / 2, ry=0): k.lathe([(.030, -.007), (.030, .007), (.022, .009), (.010, .008), (0, .009)], B, 14, cap=False); k.lathe([(0, -.009), (.022, -.009), (.030, -.007)], B, 14, cap=False)
    k.lathe([(.040, .104), (.082, .118), (.084, .124), (.040, .113), (0, .112)], S, 18, surf="metal", cap=False); k.tube([(0, .12, 0), (0, y0 - .08, 0)], .006, S, 6, "metal")
    k.tube([(-.034, y0 + .008, -.156), (.034, y0 + .008, -.156)], .0085, S, 8, "metal"); k.box(.050, .046, .010, S, 0, y0 - .038, -.146, b=.003, surf="metal", rx=.35)   # the hinge of the lid and a stay that holds it open
    k.tube([(.146, y0 - .006, -.036), (.150, y0 + .060, -.108), (.147, y0 + .112, -.172)], .0036, S, 5, "metal"); [k.ball(.0075, S, *p, seg=7, surf="metal") for p in ((.146, y0 - .006, -.036), (.147, y0 + .112, -.172))]
    with k.at(0, y0 + .012, -.146, rx=-1.62): k.bar((0, .002, -.012), (0, .048, .000), .044, .006, S, "metal", (0, 0, 1), .002)
    with k.having(finish="dull"):   # bowl with a rolled rim, warm black: a shiny one mirrors the sky and turns blue
        k.lathe([(.030, y0 - .098), (.085, y0 - .080), (.128, y0 - .040), (.146, y0), (.150, y0 + .006), (.147, y0 + .012), (.141, y0 + .008), (.132, y0 - .028)], "#4A3D31", 30, cap=False)
        with k.at(0, y0 + .012, -.146, rx=-1.62), k.having(finish="satin"): k.lathe([(.149, .0), (.151, .006), (.142, .046), (.112, .082), (.062, .104), (.018, .110), (0, .110)], "#7A2C26", 30, z=.146, cap=False); k.lathe([(.143, .004), (.108, .070), (.060, .092), (0, .098)][::-1], "#3A3532", 24, z=.146, cap=False); k.lathe([(.149, 0), (.143, .004)][::-1], "#6B332D", 30, z=.146, cap=False); k.tube(curve([(-.040, .100, .146), (-.036, .134, .146), (.036, .134, .146), (.040, .100, .146)], 3), .0075, WALNUT, 7, "painted")
    k.disc(.134, "#2A2623", 0, y0 - .024, 0, 24, surf="soil")
    for i in range(26): a = i * 2.4; q = .122 * math.sqrt((i + .5) / 26); hot = i % 3 != 2; k.rock(math.cos(a) * q, y0 - .028, math.sin(a) * q, .030, .022, .028, "#E07A33" if hot else "#4A4542", seed=i, surf="painted", sub_=2) if not hot else hotcoal(k, math.cos(a) * q, y0 - .022, math.sin(a) * q, i)
    for i in range(11): x = -.125 + i * .025; h = math.sqrt(.140 ** 2 - x * x); k.tube([(x, y0 + .010, -h), (x, y0 + .010, h)], .0024, S, 4, "metal")
    k.ring(0, y0 + .010, 0, .140, .0034, S, seg=28, tube=5, surf="metal")
    G = y0 + .013
    for i, (x, z, a) in enumerate(((-.062, .020, .15), (-.030, .028, .10), (.002, .032, .2))):   # sausages, corn, a skewer, a steak
        with k.at(x, G + .010, z, ry=a): k.tube(curve([(0, 0, -.052), (.006, .002, -.020), (.006, .002, .020), (0, 0, .052)], 3), [.005, .0105, .0118, .0120, .0120, .0120, .0118, .0118, .0105, .005], "#9A4F33", 9); [k.box(.018, .0016, .0032, "#4A2A1E", .004, .0112, q * .017, b=0, ry=.5) for q in (-1, 0, 1)]
    with k.at(.062, G, .040, ry=-.3): k.softbox(.070, .015, .052, "#7A3F30", r=.007, puff=.002, n=3, cs=1, surf="painted", shape=lambda a, b, c: (a * (1 + .18 * math.sin(c * 40)), b, c + .012 * a / .035)); [k.box(.050, .0014, .0035, "#3C231B", 0, .0165, q * .013, b=0, ry=.6) for q in (-1, 0, 1)]
    with k.at(.020, G + .011, -.062, ry=1.45): k.tube([(0, 0, -.060), (0, 0, -.020), (0, 0, .030), (0, 0, .056)], [.007, .0130, .0135, .008], "#DDB040", 10, "wicker"); k.leafblade((0, 0, -.052), (-.3, .3, -1), .046, .020, "#93A96A", n=2); k.leafblade((0, 0, -.052), (.4, .2, -1), .040, .018, "#93A96A", n=2)
    k.light(0, y0 + .16, .05, .16, "#FF9A54", "lamp")
    # a shelf at the side with a plate and buns, tongs on a hook
    k.board(.150, .012, .150, "#A97C4E", -.235, y0 - .040, .010, b=.004); [k.tube([(-.170, y0 - .040, q * .055 + .01), (-.105, y0 - .060, q * .045 + .01)], .0050, S, 6, "metal") for q in (-1, 1)]
    with k.at(-.235, y0 - .028, .010): plate(k, 0, 0, 0, .052, band=RED); [k.ball(.021, "#C48E4C", x, .016 + y, z, sy=.7, seg=10, surf="plaster") for x, y, z in ((-.018, 0, .010), (.020, 0, .012), (.002, 0, -.020), (.002, .020, .004))]
    with k.at(-.315, y0 - .045, .060): [k.tube([(0, .010, q * .004), (0, -.060, q * .012), (0, -.120, q * .008)], .0026, CHROME, 5) for q in (-1, 1)]; k.ring(0, .012, 0, .006, .0016, CHROME, axis="x", seg=8, tube=4)
def hotcoal(k, x, y, z, i):
    with k.having(finish="lamp", ao=1): k.rock(x, y - .006, z, .032, .024, .030, ("#D96A2B", "#B8482A", "#E08A3C")[i % 3], seed=i, surf="painted", sub_=2)

@piece("trampolin", "garten", at=(0, 0, .38, 0))
def trampolin(k):
    S, y, R = "#9AA1A6", .300, .345; n = 48
    for i in range(4):   # W-shaped legs
        a = i * TAU / 4 + .6; P = lambda t, r, h: (math.cos(a + t) * r, h, math.sin(a + t) * r); k.tube(curve([P(-.33, R - .006, y - .010), P(-.32, R + .012, .150), P(-.29, R + .030, .025), P(-.20, R + .034, .010), P(.20, R + .034, .010), P(.29, R + .030, .025), P(.32, R + .012, .150), P(.33, R - .006, y - .010)], 3), .0115, S, 8, "metal"); [k.tube([P(q, R + .034, .010), P(q * .4, R + .034, .010)], .0135, "#403B36", 8) for q in (-.20, .20)]
    k.ring(0, y, 0, R, .0125, S, seg=36, tube=8, surf="metal")
    with k.having(solid=True): k.disc(.272, "#3A3632", 0, y - .004, 0, 40, surf="linen"); k.ring(0, y - .004, 0, .270, .0045, "#4A4E52", seg=36, tube=5, surf="linen")
    for i in range(40): a = TAU * i / 40; c, s = math.cos(a), math.sin(a); k.tube([(c * .270, y - .003, s * .270), (c * .318, y, s * .318)], .0030, CHROME, 4)
    for i in range(8):   # the soft cover, sewn from eight pieces
        a0, a1 = TAU * i / 8, TAU * (i + 1) / 8; m = 6; rows = []
        for r, h in ((.302, .010), (.305, .021), (.322, .029), (.345, .030), (.366, .023), (.374, .006), (.372, -.014)): rows.append([(math.cos(a) * r, y + h - .004 * (abs(2 * j / m - 1) ** 4) * (h > .02), -math.sin(a) * r) for j, a in enumerate(a0 + (a1 - a0) * j / m for j in range(m + 1))])
        k.sheet_(rows[::-1], (BLUE, tone(BLUE, 1.10))[i % 2], "linen", angle=80)
        with k.having(solid=False): k.tube([(math.cos(a0) * r, y + h, -math.sin(a0) * r) for r, h in ((.304, .021), (.322, .0275), (.345, .0285), (.366, .022), (.373, .005))], .0024, "#EFE8D8", 4, "linen")
    # ladder and a ball
    with k.at(.262, 0, .262, ry=math.pi / 4):
        for s in (-1, 1): k.tube(curve([(s * .062, .004, .085), (s * .062, .150, .040), (s * .060, y + .020, .004), (s * .060, y + .030, -.018)], 3), .0088, S, 7, "metal"); k.ball(.012, "#403B36", s * .062, .006, .085, seg=7)
        for t in (.075, .155, .235): k.board(.120, .010, .036, "#A97C4E", 0, t, .062 - t * .20, b=.003)
    with k.at(-.085, y + .046, .050, rx=.5, rz=.35): k.lathe([(max(1e-6, .046 * math.sin(math.pi * i / 12)), -.046 * math.cos(math.pi * i / 12)) for i in range(13)], "#FFFFFF", 20, pic="ball", cap=False)
    with k.at(.420, .022, .130, ry=1.0): shoe(k, 0, 0); shoe(k, .062, .014, .15)
def shoe(k, x, z, ry=0, color="#8A332A"):
    """A small canvas shoe, taken off."""
    with k.at(x, -.022, z, ry=ry):
        r = lambda s, y, l=1: [(a * s, y, b * s * l) for a, b in [(p * (1 + .10 * (q > 0)), q) for p, q in oval(.040, .092, 14, 2.5)]]
        loft(k, [r(1.04, 0), r(1.06, .004), r(1.04, .010)], "#EFE8D8", "painted", 60); loft(k, [r(1.0, .010), [(a, .024 + .010 * (c < 0), c) for a, _, c in r(.96, 0)], [(a, .030 + .012 * (c < -.01), c * .8 - .006) for a, _, c in r(.72, 0)], [(a, .024, c * .7 - .010) for a, _, c in r(.55, 0)]], color, "linen", 60); k.poly([(a, .024, c * .7 - .010) for a, _, c in r(.56, 0)], [(p[0], p[2]) for p in r(.5, 0)], "#5B4232", "painted", (0, 1, 0))

def airring(k, R, y, r, color, seed=0, n=50, m=10, pinch=5):
    """A ring of plastic full of air: round and tight, drawn in a little at every weld. Closed, without a seam."""
    def P(j, i): a, b = TAU * (j % n) / n, TAU * (i % m) / m + 3.5; q = r * (1 - .060 * (j % pinch == 0) - .014 * (j % pinch in (1, pinch - 1))); h = R * (1 + .005 * math.sin(2 * a + seed) + .003 * math.sin(5 * a + seed * 2)) + math.cos(b) * q; return (math.cos(a) * h, y + math.sin(b) * q, -math.sin(a) * h)
    def N(j, i): v = norm(cross(sub(P(j + 1, i), P(j - 1, i)), sub(P(j, i + 1), P(j, i - 1)))); a, b = TAU * j / n, TAU * i / m + 3.5; o = (math.cos(a) * math.cos(b), math.sin(b), -math.sin(a) * math.cos(b)); return v if dot(v, o) > 0 else mul(v, -1)
    for j in range(n):
        for i in range(m): q = [(j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1)]; k.poly([P(*t) for t in q], [(.06 * math.cos(TAU * t[0] / n), .06 * math.sin(TAU * t[0] / n) + .01 * math.cos(TAU * t[1] / m)) for t in q], color, "painted", [N(*t) for t in q])
def fish(k, a0, y0, R, r, s, color, way=1):
    """A little fish printed on an air ring (R, r: size of the ring, y0: its height), swimming round it."""
    def at(u, v, o=.0014): a = a0 + way * u * s / (R + r); v *= s; h = R + math.sqrt(max(0, r * r - v * v)) + o; return (math.cos(a) * h, y0 + v, -math.sin(a) * h)
    n = (math.cos(a0), 0, -math.sin(a0)); H = [(-.034, .0010), (-.027, .0095), (-.014, .0165), (.002, .0180), (.016, .0130), (.026, .0055), (.030, .0045), (.046, .0160)]
    with k.having(solid=False):
        for (u0, h0), (u1, h1) in zip(H, H[1:]): [k.poly([at(u0, 0), at(u1, 0), at(u1, q * h1), at(u0, q * h0)], [(0, 0)] * 4, color if q > 0 else tone(color, .90), "painted", n) for q in (1, -1)]
        k.poly([at(-.020 + math.cos(TAU * i / 7) * .0034, .0050 + math.sin(TAU * i / 7) * .0034, .0024) for i in range(7)], [(0, 0)] * 7, "#33302B", "painted", n); k.poly([at(-.004, .0010, .0022), at(.010, .0040, .0022), at(.008, -.0060, .0022)], [(0, 0)] * 3, tone(color, .72), "painted", n)

@piece("planschbecken", "garten", at=(0, 0, .38, 0))
def planschbecken(k):
    C = (BLUE, "#E9E2D0", BLUE)
    with k.having(finish="varnish"):
        for i, c in enumerate(C): airring(k, .290 - .004 * i, .045 + i * .080, .0455, c, i)   # three blown-up rings with their welds
        for i in (0, 1): k.ring(0, .085 + i * .080, 0, .3185, .0030, tone(BLUE, .8), seg=40, tube=4)
        for i in range(9): fish(k, TAU * (i + .5) / 9, .125, .286, .0455, 1.0 + .12 * math.sin(i * 2), ("#D08A52", "#A04330", "#7E9A6A")[i % 3], 1 if i % 4 else -1)
    with k.having(finish="water", solid=False): k.poly([(math.cos(TAU * j / 36) * .262, .172, -math.sin(TAU * j / 36) * .262) for j in range(36)], [(math.cos(TAU * j / 36) * .26, math.sin(TAU * j / 36) * .26) for j in range(36)], "#9CCBD3", "painted", (0, 1, 0), ao=.92)
    for x, z, r in ((.085, -.060, .070), (-.105, .085, .098)):   # rings in the water
        with k.having(solid=False, finish="satin"): k.lathe([(r, .1722), (r + .003, .1735), (r + .007, .1722)], "#D9ECEC", 26, x, 0, z, cap=False)
    with k.at(.085, .200, -.060, rx=.4, rz=-.5): k.lathe([(max(1e-6, .056 * math.sin(math.pi * i / 12)), -.056 * math.cos(math.pi * i / 12)) for i in range(13)], "#FFFFFF", 22, pic="ball", cap=False)
    with k.at(-.105, .183, .085, rx=.10, rz=-.06), k.having(finish="varnish"):   # swim ring in sections
        for i in range(8): P = [(math.cos(TAU * (i + q / 3) / 8) * .062, 0, -math.sin(TAU * (i + q / 3) / 8) * .062) for q in range(4)]; k.tube(P, .0225, ("#E9E2D0", "#A04330")[i % 2], 10, keep=True, closed=True)
    with k.at(-.010, .180, -.165, ry=1.1), k.having(finish="varnish"):   # a little boat
        r = lambda s, y, l=1: [(a, y, b) for a, b in [(p * (1 - .35 * max(0, -q / .06)), q) for p, q in oval(.050 * s, .110 * l, 14, 2.4)]]; loft(k, [r(.55, -.012, .8), r(.92, .006, .96), r(1, .020), r(.90, .020, .95), r(.80, .010, .88)], "#A97C4E", "timber", 50, cap1=True); k.tube([(0, .010, -.008), (0, .100, -.008)], .0026, "#7A5A40", 5, "timber"); k.poly([(0, .026, -.006), (0, .026, .044), (0, .092, -.006)], [(0, 0), (.1, 0), (0, .2)], "#EFE8D8", "linen", (1, 0, 0), two=True)
    with k.at(.330, 0, .150, ry=.6): k.lathe([(.032, 0), (.040, .062), (.043, .064), (.043, .070), (.038, .070), (.032, .012), (0, .012)], "#C69B48", 16, cap=False); k.tube(curve([(-.041, .066, 0), (-.030, .092, .026), (.030, .092, .026), (.041, .066, 0)], 3), .0030, "#EFE8D8", 5); k.tube([(.010, .020, .010), (.020, .100, -.016)], .0042, "#8A332A", 6)

@piece("haengematte", "garten", at=(-.92, 0, -.23, 0))
def haengematte(k):
    z0, z1, w = -.290, .290, .320; m, n = 22, 12; yy = lambda t: .600 - .200 * (1 - (2 * t - 1) ** 2); C, D = "#8F3A2E", "#EFE4CB"
    def P(t, u): f = math.sin(math.pi * t); return (u * w / 2 * (1 - .10 * f) + .004 * math.sin(t * 9 + u * 3), yy(t) + (u * u) * (.012 + .055 * f) - .006 + .004 * math.sin(u * 7 + t * 5) * f, z0 + (z1 - z0) * t)
    for a, b, c in ((0, 2, C), (2, 3, D), (3, 5, C), (5, 7, D), (7, 9, C), (9, 10, D), (10, 12, C)): k.sheet_([[P(1 - i / m, 2 * j / n - 1) for j in range(a, b + 1)] for i in range(m + 1)][::1], c, "linen", two=True, angle=89)
    for s in (-1, 1): e = [P(i / m, s) for i in range(m + 1)]; k.cord(e, .0050, D, "linen", 5, closed=False); k.fringe(e, [(s * .55, -.85, 0)] * (m + 1), .034, D)
    for z, zt in ((z0, -.390), (z1, .400)):   # spreader bars, a fan of cords, a rope round the trunk
        y = yy(0) + .010; k.tube([(-.175, y, z), (.175, y, z)], .0105, "#A97C4E", 8, "timber"); [k.ball(.0140, "#A97C4E", q * .178, y, z, seg=8, surf="timber") for q in (-1, 1)]; s = 1 if zt > 0 else -1
        for q in range(7): u = (q - 3) / 3; k.tube([(u * .160, y, z), (u * .076, y + (.735 - y) * .5 - .006, z + (zt - z) * .52), (0, .735, zt)], .0026, "#D9CBA8", 4, "wool")
        k.ring(0, .735, zt, .010, .0032, STEEL, axis="x", seg=12, tube=5, surf="metal"); ct = (-.45 if s < 0 else .45); k.tube([(math.sin(TAU * i / 14) * .054, .742 + .004 * math.sin(i), ct + math.cos(TAU * i / 14) * .054) for i in range(15)], .0062, "#D3C5A2", 6, "wool", closed=True); k.tube([(0, .735, zt), (0, .742, ct - s * .054)], .0052, "#D3C5A2", 6, "wool")
    for z, sd in ((-.45, 0), (.45, 1)): trunk_(k, 0, z, sd, .004); [crown(k, x, y, z + dz, r, r * .8, r, n, ("beech1", "birch", "beech0") if sd else ("beech0", "beech1", "linden"), .140) for x, y, dz, r, n in ((0, 1.090, 0, .180, 46), ((.110, -.110)[sd], 1.030, (-.090, .090)[sd], .120, 24))]   # it brings its two trees along: a sleeve over the trunks of the garden
    k.pillow(.215, .150, "#EDE6D6", 0, .495, z0 + .100, t=.075, n=7, surf="linen", rx=-1.05, piping="#8F3A2E")
    with k.at(.030, .425, .075, ry=.5, rx=.05, rz=.05): k.box(.110, .007, .078, "#3F6650", 0, 0, 0, b=.002); [k.softbox(.052, .009, .074, "#EFE7D4", s * .027, .006, 0, r=.004, puff=.001, surf="painted", n=1, cs=1, hide="-y", rz=-s * .12) for s in (-1, 1)]

@piece("schaukel", "garten", at=(-.55, 0, .22, 0))
def schaukel(k):
    br = curve([(-.355, .880, -.010), (-.250, .965, -.075), (-.115, 1.005, -.165), (-.015, 1.018, -.135), (.002, 1.024, 0), (.000, 1.020, .125), (.030, 1.045, .235)], 3); k.tube(br, [.040, .038, .036, .034, .033, .032, .031, .031, .030, .030, .029, .029, .028, .027, .026, .024, .020, .015, .010], "#FFFFFF", 9, "bark"); k.tube(curve([(-.100, 1.005, -.165), (-.020, 1.060, -.235), (.050, 1.110, -.270)], 3), [.016, .012, .009, .006], "#FFFFFF", 6, "bark")   # a crooked bough
    trunk_(k, T2[0] + .55, T2[1] - .22, 1, .004)   # its tree: a sleeve over the trunk of the garden
    for x, y, z, r, n in ((.045, 1.085, .250, .105, 30), (.060, 1.130, -.260, .100, 28), (-.370, 1.130, 0, .190, 56), (-.215, 1.120, -.060, .120, 32)): crown(k, x, y, z, r, r * .8, r, n, ("beech1", "birch", "beech0"), .135)
    for s in (-1, 1):
        z = s * .120; by = 1.020; k.tube([(math.sin(TAU * i / 12) * .032 + .003 * math.sin(i * 2), by + math.cos(TAU * i / 12) * .031, z + .010 * (i / 12 - .5)) for i in range(13)], .0066, "#D3C5A2", 6, "wool", closed=True); k.tube([(math.sin(TAU * i / 12) * .031, by + math.cos(TAU * i / 12) * .030, z + .013 + .008 * (i / 12 - .5)) for i in range(13)], .0062, "#C9BA95", 6, "wool", closed=True)
        rope(k, [(0, by - .028, z), (.002, .800, z * 1.01), (0, .620, z), (0, .398, z * .98)], .0066, knots=[(0, by - .046, z), (0, .392, z * .98)]); k.tube([(0, .395, z * .98), (.004, .365, z * .98 + .004), (-.003, .345, z * .98)], [.005, .008, .010], "#D9CBA8", 6, "wool")
    k.board(.145, .022, .310, "#7F322B", 0, .416, 0, b=.007, surf="painted"); [k.board(.128, .016, .026, "#7A3A33", 0, .401, q * .118, b=.004, surf="painted") for q in (-1, 1)]
    with k.at(0, .4385, .010): k.lathe([(.050, 0), (.046, .006), (0, .007)], "#7F9466", 14, surf="wool", cap=False, sx=1.1, sz=1.7)   # a little cushion

@piece("vogelhaus", "garten", at=(-.79, 0, -.68, 0))
def vogelhaus(k):
    W, R = "#B58C5C", "#8E4A3A"; y = .490
    k.board(.030, y, .030, "#86664A", .004, 0, 0, b=.004, vert=True); [k.bar((.004, y - .085, 0), (.004 + q * .056, y - .002, 0), .016, .018, "#86664A", "timber", (0, 0, 1), .003) for q in (-1, 1)]; k.tufts([(.022, .018), (-.016, .012), (.004, -.022)], h=.075)   # it stands on a post next to the hedge
    k.board(.140, .012, .150, W, .004, y, 0, b=.003)
    for s in (-1, 1): k.box(.110, .105, .010, W, 0, y + .012, s * .052, b=.002, surf="timber", vert=False)
    P = lambda x, n: [(x, y + .012, .052), (x, y + .012, -.052), (x, y + .117, -.052), (x, y + .162, 0), (x, y + .117, .052)]; k.poly(P(.055, 1), [(p[2] / .7, p[1] / .7) for p in P(0, 1)], tone(W, 1.06), "timber", (1, 0, 0)); k.poly(P(-.055, 1)[::-1], [(p[2] / .7, p[1] / .7) for p in P(0, 1)], W, "timber", (-1, 0, 0))
    for i in range(3): k.box(.003, .0016, .100, tone(W, .7), .0555, y + .045 + i * .030, 0, b=0)
    with k.at(.0555, y + .090, 0, rz=-math.pi / 2): k.lathe([(.024, 0), (.0225, .004), (.0170, .004), (.0165, .001)], "#7A5A40", 16, surf="timber", cap=False); k.disc(.0170, "#241E1A", 0, .0012, 0, 14)
    k.tube([(.050, y + .050, 0), (.092, y + .050, 0)], .0042, "#6E4F38", 6, "timber"); k.ball(.0052, "#6E4F38", .092, y + .050, 0, seg=6, surf="timber")
    for s in (-1, 1):   # roof of small shingles, moss on the ridge
        for i in range(4):
            t = i / 4; z, h = s * (.082 - .078 * t), y + .098 + .078 * t
            for j in range(4): k.box(.0400, .0055, .030, mixc(R, "#5E4A3E", rnd(i * 7 + j * 3 + s) * .5), -.066 + j * .0415 + (.004 if i % 2 else -.004), h + .003 * (i % 2), z - s * .010, b=.001, rx=s * .78, surf="painted")
    for s in (-1, 1): k.box(.178, .0060, .026, "#6B4636", 0, y + .1665, s * .0085, b=.0015, rx=s * .78, surf="timber")
    bluetit(k, .025, y + .183, .004, .5)
def bluetit(k, x, y, z, ry=0, s=1):
    """A blue tit, about as big as a real one is loved: yellow breast, blue cap, white cheeks. It looks along +x."""
    Y, B, G = "#D9BC4E", "#4C7296", "#6F8A62"
    with k.at(x, y, z, ry=ry, s=s):
        ball_(k, lambda a, b, c: (a * .030 - .004 * b, .024 + b * .020 + .006 * a, c * .019), Y, 14, 9, "linen"); ball_(k, lambda a, b, c: (-.007 + a * .029, .029 + b * .017 + .004 * a, c * .0205 * (1 if b > -.3 else .6)), G, 12, 8, "linen")
        ball_(k, lambda a, b, c: (.022 + a * .0155, .046 + b * .0145, c * .0145), "#EFEBDD", 12, 8, "linen"); ball_(k, lambda a, b, c: (.0205 + a * .0150, .0525 + b * .0095, c * .0142), B, 12, 7, "linen"); k.tube([(.036, .0470, .006), (.022, .0475, .0150), (.008, .0465, .0110)], .0016, "#2B2E36", 4); k.tube([(.036, .0470, -.006), (.022, .0475, -.0150), (.008, .0465, -.0110)], .0016, "#2B2E36", 4)
        k.tube([(.0350, .0455, 0), (.0450, .0440, 0)], [.0036, .0008], "#3A3732", 6); [k.ball(.0020, "#1E1B18", .0310, .0490, q * .0110, seg=6) for q in (-1, 1)]
        for q in (-1, 1): ball_(k, lambda a, b, c: (-.012 + a * .024, .028 + b * .011 + .003 * a, q * (.0185 + .0035 * abs(c)) + 0 * c), B, 10, 6, "linen"); k.tube([(.004, .008, q * .006), (.006, -.004, q * .007)], .0014, "#5B5046", 4)
        k.box(.034, .003, .011, B, -.046, .024, 0, b=.001, rz=-.12, surf="linen")

@piece("blumenbeet", "garten", at=(-1.04, 0, .72, 0))
def blumenbeet(k):
    w, d = .240, .500; k.patch(k.rectpts(-w / 2 + .02, w / 2 - .02, -d / 2 + .02, d / 2 - .02), "soil", .040, wobble=.004, skirt=False)
    per = [(-w / 2 + .02 + (w - .04) * i / 4, s * (d / 2 - .018)) for s in (-1, 1) for i in range(5)] + [(s * (w / 2 - .018), -d / 2 + .02 + (d - .04) * i / 8) for s in (-1, 1) for i in range(9)]
    for i, (x, z) in enumerate(per): k.rock(x, 0, z, .058 + .014 * rnd(i), .058 + .016 * rnd(i * 3), .052 + .012 * rnd(i * 5), "#FFFFFF", seed=i, surf="ashlar", sub_=2, sink=.12)
    for z, h, f in ((-.135, .470, (1, .15, .35)), (.020, .400, (1, .05, .75)), (.130, .445, (.9, .10, .60))): sunflower(k, (-.070, .035, z), (-.060, h, z + .012), .050, f, .0058, 3)
    A = [("tulip", -.02, -.170, .130), ("daisy", .045, -.110, .100), ("lavender", -.015, -.045, .135), ("poppy", .050, .030, .120), ("daisy", .000, .085, .095), ("tulip", .045, .135, .125), ("lavender", -.035, .185, .125), ("poppy", .055, -.185, .105)]
    for n, x, z, h in A: k.plant(n, x, .036, z, h * 1.0, h, n=4, ao0=.55, spread=.008)
    with k.at(.072, .035, .190, ry=.5, rz=-.18): k.board(.004, .085, .012, "#B58C5C", 0, 0, 0, b=0); k.box(.006, .034, .052, "#E9E2D0", .003, .058, 0, b=.002)

def lettuce(k, x, y, z, r, color, sd=0):
    """A head of lettuce: leaves with frilled edges round a pale heart."""
    k.ball(r * .55, mixc(color, "#E4E6A8", .6), x, y + r * .35, z, seg=9, sy=.9, surf="linen")
    for q in range(11):
        o = q < 6; a = (q if o else q + .5) * TAU / (6 if o else 5) + sd; R, h, w = (r * 1.08, r * .62, r * .62) if o else (r * .60, r * .98, r * .50); c, s_ = math.cos(a), math.sin(a); c0 = mixc(color, "#DDE39C", .05 if o else .40); P = []
        for i, (t, f) in enumerate(((0, .35), (.45, .95), (.80, 1.08), (1, .92))):
            row = []
            for j in range(6): u = j / 2.5 - 1; g = R * (.18 + .82 * math.sin(t * 1.45)); e = (t > .7) * .10 * r * (1 if j % 2 else -1); v = u * w * f; row.append((x + c * (g - .25 * r * u * u + e) - s_ * v, y + h * t ** 1.3 + .10 * r * u * u + e * .7, z + s_ * (g - .25 * r * u * u + e) + c * v))
            P.append(row)
        k.sheet_(P, c0, "linen", two=True, angle=80)
@piece("gemuesebeet", "garten", at=(.85, 0, .58, 0))
def gemuesebeet(k):
    W, w, d, h = "#9A744C", .500, .560, .140
    for y in (0, .071):
        for s in (-1, 1): k.board(w, .066, .024, tone(W, .95 + .1 * rnd(y * 50 + s)), 0, y, s * (d / 2 - .012), b=.005, surf="planks"); k.board(.024, .066, d - .048, tone(W, .92 + .1 * rnd(y * 70 + s)), s * (w / 2 - .012), y, 0, b=.005, surf="planks")
    for sx in (-1, 1):
        for sz in (-1, 1): k.board(.036, .165, .036, tone(W, .82), sx * (w / 2 - .034), 0, sz * (d / 2 - .034), b=.006, vert=True)
    S = k._side("soil"); n = 12; H = lambda x, z: .118 + .014 * math.cos(z * TAU / .165) + .006 * noise3(x * 22, z * 22, 1)
    P = [[(-w / 2 + .024 + (w - .048) * j / n, H(j * .04, d / 2 - .024 - (d - .048) * i / 14), d / 2 - .024 - (d - .048) * i / 14) for j in range(n + 1)] for i in range(15)]; k.sheet_(P, "#FFFFFF", "soil", angle=89)
    for i in range(3):   # lettuce heads
        x, z = -.145 + i * .145, -.170; c = ("#8FAE55", "#7E9E4C", "#93454A")[i]
        lettuce(k, x, .128, z, .058 - .003 * i, c, i)
    for i in range(5):   # carrots push out of the soil
        x, z = -.170 + i * .085, 0; k.lathe([(.0135, -.012), (.0150, .010), (.0110, .020), (0, .021)], "#CF7A35", 9, x, .124, z, cap=False); k.plant("leafy", x, .140, z, .062, .098, n=3, ao0=.7)
    for s in (-1, 1):   # tomatoes on stakes
        x, z = s * .125, .165; k.tube([(x, .100, z), (x + .004, .560, z)], .0070, "#B58C5C", 6, "timber"); k.plant("tomato", x, .115, z + .004, .200, .420, n=4, lean=.05, ao0=.6, wind=.4); [k.ball(.0165, ("#9C2E22", "#A5382A", "#C06C2C")[q % 3], x + math.cos(q * 2.2) * .052, .200 + q * .052, z + math.sin(q * 2.2) * .045 + .012, seg=9) for q in range(6)]; k.ring(x + .002, .330, z, .012, .0018, "#D9CBA8", seg=8, tube=4, surf="wool")
    with k.at(.215, .138, .060, ry=.5): k.tube([(0, .010, -.030), (0, .012, .040)], .0075, "#7F322B", 7); k.tube([(0, .012, .040), (0, .010, .062)], .0040, STEEL, 6, "metal"); loft(k, [[(-.015 * f, .012, .060 + t * .055), (0, .006, .060 + t * .055), (.015 * f, .012, .060 + t * .055)] for t, f in ((0, .8), (.4, 1), (.8, .8), (1, .15))], STEEL, "metal", closed=False, two=True)
    with k.at(-.245, .125, -.170, rz=.06): k.board(.004, .070, .014, "#B58C5C", 0, 0, 0, b=0); k.box(.005, .034, .050, "#E9E2D0", .002, .046, 0, b=.002)

# ---------- vehicles and tools of farm and street (they look along +z; true size: 1 unit = 2.1 m) ----------
RUBBER, FARMGREEN, WHEEL, STRAW = "#3B3733", "#48675B", "#D8C9A6", "#CBA65C"
def wheel_(k, x, y, z, R, w, side=1, rr=.55, rim=WHEEL, cap=CHROME, lugs=0, seg=22, dish=.12, back=True):
    """A rubber wheel, its axle along x. side: which way its outer face looks. rr: size of the rim. lugs: how many pairs of tractor treads. back=False: no inner side, for wheels under a body."""
    r = R * rr; big = R > .25
    with k.at(x, y, z, rz=-side * math.pi / 2):
        T = [(r, -w * .30), (R * .84, -w * .50), (R * .96, -w * .40), (R, -w * .20), (R, w * .20), (R * .96, w * .40), (R * .84, w * .50), (r * 1.10, w * .46), (r * 1.02, w * .34)] if big else [(r, -w * .30), (R * .86, -w * .50), (R * .985, -w * .28), (R * .985, w * .28), (R * .88, w * .50), (r * 1.10, w * .46), (r * 1.02, w * .34)]
        k.lathe(T if back else T[1:], RUBBER, seg, cap=False, surf="linen")
        with k.having(finish="satin"): k.lathe([(r * 1.02, w * .34), (r * .95, w * .33), (r * .86, w * dish), (r * .52, w * (dish + .02)), (r * .46, w * max(.24, dish + .04))], rim, seg, cap=False); k.lathe([(r * .46, w * max(.24, dish + .04)), (r * .36, w * max(.33, dish + .10)), (0, w * max(.42, dish + .15))], cap, 12, cap=False); back and k.lathe([(0, -w * .20), (r * .55, -w * .18), (r * 1.01, -w * .30)], tone(rim, .62), seg, cap=False)
        P = lambda t, h, q: (math.sin(t) * q, h, math.cos(t) * q)
        for i in range(lugs):   # treads: from the middle outwards and back, round the shoulder
            for s in (-1, 1):
                a = TAU * (i + .25 * s) / lugs; b = a + TAU * .46 / lugs; c = b + TAU * .16 / lugs; t = TAU * .17 / lugs; H = 1.055
                A = [(a, s * w * .02, R * .99, R * H), (b, s * w * .36, R * .97, R * (H - .03)), (c, s * w * .52, R * .86, R * .90)]
                for (a0, h0, i0, o0), (a1, h1, i1, o1) in zip(A, A[1:]):
                    k.poly([P(a0 - t, h0, o0), P(a1 - t, h1, o1), P(a1 + t, h1, o1), P(a0 + t, h0, o0)], [(0, 0), (.1, 0), (.1, .03), (0, .03)], "#47423C", "linen", P((a0 + a1) / 2, 0 if h1 < w * .5 else s * .3, 1), wear=.3)
                    for q in (-1, 1): k.poly([P(a0 + q * t, h0, i0), P(a1 + q * t, h1, i1), P(a1 + q * t, h1, o1), P(a0 + q * t, h0, o0)], [(0, 0), (.1, 0), (.1, .03), (0, .03)], "#322E29", "linen", P(a0 + q * 1.4, -s * .5 * q, .2))
        if big: [k.ball(r * .055, STEEL, math.sin(TAU * i / 6) * r * .66, w * .15, math.cos(TAU * i / 6) * r * .66, seg=5, half=True) for i in range(6)]
def lampglass(k, x, y, z, r, rim=CHROME, color="#F6EBCB", d=1.0):
    """A headlight that looks along +z and glows in the evening."""
    with k.at(x, y, z, rx=math.pi / 2):
        k.lathe([(r * .30, -r * 1.3 * d), (r * .80, -r * .8 * d), (r * 1.04, -r * .1), (r * 1.06, 0), (r * .94, r * .06)], rim, 16, cap=False)
        with k.having(finish="lamp"): k.lathe([(r * .94, r * .05), (r * .60, r * .20), (0, r * .28)], color, 16, cap=False)
def strawtuft(k, p, d, ln=.05, n=7, color=STRAW, spread=.5, w=.005):
    """A few stalks that stick out."""
    for i in range(n): o = norm(add(norm(d), ((k.R.random() - .5) * spread * 2, (k.R.random() - .5) * spread * 2, (k.R.random() - .5) * spread * 2))); k.leafblade(p, o, ln * (.6 + .6 * k.R.random()), w, mixc(color, "#F0DBA0", k.R.random() * .6), bend=.5, fold=.2, n=2, shape=2)
def balehay(k, x, y, z, w=.38, h=.17, d=.19, ry=0):
    """A bale of straw with its two strings."""
    with k.at(x, y, z, ry=ry):
        k.softbox(w, h, d, STRAW, r=.022, puff=.007, n=3, cs=1, surf="wool", wrinkle=.006, hide="-y")
        for s in (-1, 1): k.tube([(s * w * .24, .004, d / 2 + .006), (s * w * .24, h * .5, d / 2 + .010), (s * w * .24, h + .003, d / 2 - .010), (s * w * .24, h + .010, 0), (s * w * .24, h + .003, -d / 2 + .010), (s * w * .24, h * .5, -d / 2 - .010)], .0028, "#A5563F", 4, "wool")
        for i in range(14): s = (-1, 1)[i % 2]; k.leafblade((s * w / 2 * (i % 3 == 0) or (k.R.random() - .5) * w * .8, h * (.3 + .7 * k.R.random()) if i % 3 == 0 else h, (k.R.random() - .5) * d * .8), (s * (1 if i % 3 == 0 else .4), .5, k.R.random() - .5), .045, .005, "#E0C27A", bend=.8, n=2, shape=2)
def pumpkin(k, x, y, z, r, color="#C87A36", ry=0, seg=27):
    def f(a, b, c): t = math.atan2(c, a); q = 1 - .10 * abs(math.sin(t * 4.5)) ** .7 * (1 - b * b) ** .5; return (x + a * r * q, y + r * .74 + b * r * .74 * (1 - .22 * math.exp(-(a * a + c * c) * 8) * (1 if b > 0 else .5)), z + c * r * q)
    ball_(k, f, color, seg, 7 if seg > 20 else 6); k.tube([(x, y + r * 1.20, z), (x + r * .08, y + r * 1.52, z), (x + r * .26, y + r * 1.70, z + r * .05)], [r * .17, r * .10, r * .12], "#7E8450", 6, "timber")
def milkcan(k, x, y, z, s=1, color="#C9C6BC"):
    k.lathe([(a * s, b * s) for a, b in ((.066, 0), (.0675, .026), (.0690, .030), (.0675, .034), (.066, .150), (.040, .200), (.038, .218), (.046, .222), (.046, .234), (.040, .240), (.038, .254), (0, .258))], color, 14, x, y, z, surf="metal", cap=False)
    [k.tube(curve([(x + q * .058 * s, y + .176 * s, z), (x + q * .084 * s, y + .188 * s, z), (x + q * .064 * s, y + .128 * s, z)], 2), .0048 * s, color, 5, "metal") for q in (-1, 1)]
def sec(w, y0, yb, y1, rt, rb, z, bulge=.0, crown=.03, m=4):
    """Half of a car body's cross section and its mirror: from the bottom right over the roof to the bottom left; point m + 2 is the belt line."""
    X = w / 2; R = [(X - rb, y0)] + [(X - rb + rb * math.sin(t), y0 + rb - rb * math.cos(t)) for t in (math.pi / 2 * i / m for i in range(1, m + 1))] + [(X + bulge, (y0 + rb + yb) / 2), (X, yb)] + [(X - (y1 - rt - yb) * .06, y1 - rt)] + [(X - (y1 - rt - yb) * .06 - rt + rt * math.cos(t), y1 - rt + rt * math.sin(t)) for t in (math.pi / 2 * i / m for i in range(1, m))] + [(X * .52, y1 + crown * .55), (X * .2, y1 + crown * .95)]
    return [(a, b, z) for a, b in R] + [(-a, b, z) for a, b in R[::-1]]
def carskin(k, S, lower, upper, belt=6, close=(False, True), back=None):
    """Skin over sections: below the belt line in one colour, above in another."""
    n = len(S[0]); f = [i for i in range(n)]
    with k.having(finish="china"):
        loft(k, [[s[i] for i in f[belt:n - belt]] for s in S], upper, "painted", 50, closed=False); loft(k, [[s[i] for i in f[:belt + 1]] for s in S], lower, "painted", 50, closed=False); loft(k, [[s[i] for i in f[n - belt - 1:]] for s in S], lower, "painted", 50, closed=False)
        for s, o in ((S[0], close[0]), (S[-1], close[1])):
            if o: sg = 1 if s is S[-1] else -1; q = s if sg > 0 else s[::-1]; k.poly([p for p in q if p[1] >= s[belt][1] - 1e-6], [(p[0], p[1]) for p in q if p[1] >= s[belt][1] - 1e-6], upper, "painted", (0, 0, sg)); k.poly([p for p in q if p[1] <= s[belt][1] + 1e-6], [(p[0], p[1]) for p in q if p[1] <= s[belt][1] + 1e-6], back if back and sg < 0 else lower, "painted", (0, 0, sg))

@piece("traktor", "garten", at=(0, 0, 0, 0), reach=.6)
def traktor(k):
    C, D, M = FARMGREEN, "#45413C", "#544F48"; zc = .62; Rb, Rf = .330, .185
    def body():
        up = lambda w, h, yc, z, e=3.0, n=20: [(a, yc - b, z) for a, b in oval(w, h, n, e)]
        with k.having(finish="china"):   # bonnet, radiator, dashboard, tank
            loft(k, [up(.200, .200, .500, -.130), up(.222, .218, .505, -.060), up(.226, .226, .508, .150), up(.224, .230, .506, .360), up(.216, .228, .503, .450), up(.196, .214, .500, .488), up(.170, .190, .498, .500)], C, "painted", 60, cap0=True, cap1=False)
            loft(k, [up(.184, .240, .486, .440, 3.4), up(.190, .248, .486, .505, 3.4), up(.176, .234, .486, .516, 3.4), up(.158, .214, .486, .512, 3.4)], WHEEL, "painted", 50, cap1=False)
        k.poly(up(.160, .216, .486, .506, 3.4), [(p[0], p[1]) for p in up(.16, .216, .486, 0, 3.4)], "#2E2A27", "metal", (0, 0, 1)); [k.box(.0052, .200 - .016 * abs(i - 3) ** 1.3, .008, WHEEL, (i - 3) * .0225, .386 + .008 * abs(i - 3) ** 1.3, .510, b=0) for i in range(7)]
        k.plaque(0, .594, .046, .022, .006, CHROME, z=.514, b=.003, wob=0); [k.box(.004, .012, .420, CHROME, s * .1135, .520, .180, b=0) for s in (-1, 1)]
        for s in (-1, 1): [k.box(.004, .010, .070, tone(C, .55), s * .1125, .472 + i * .022, .285, b=0) for i in range(3)]   # louvres
        # engine, gearbox, frame
        k.box(.150, .150, .400, M, 0, .270, .160, b=.012, surf="metal"); k.box(.190, .180, .360, tone(C, .8), 0, .240, -.250, b=.020); [k.ball(.030, M, .080, .330 + .012 * (i % 2), .030 + i * .085, sz=.9, seg=8) for i in range(4)]; k.tube([(.085, .400, .010), (.105, .400, .020), (.105, .400, .270), (.092, .400, .300)], .013, "#7A4B38", 8, "metal")
        k.lathe([(.030, 0), (.034, .010), (.034, .080), (.024, .094)], D, 12, -.092, .250, .120, cap=True); k.tube(curve([(-.080, .330, .200), (-.110, .300, .160), (-.100, .270, .130)], 3), .0060, "#7A4B38", 6); [k.box(.030, .060, .500, M, s * .062, .225, .180, b=.006, surf="metal") for s in (-1, 1)]
        k.tube(curve([(-.070, .520, .130), (-.128, .530, .130), (-.140, .570, .130), (-.140, .660, .130)], 3), .0125, D, 9); k.lathe([(.0125, 0), (.022, .010), (.022, .100), (.013, .112), (.013, .170)], D, 12, -.140, .640, .130, cap=False); k.disc(.0150, D, -.140, .826, .134, 10); k.box(.030, .004, .030, D, -.140, .824, .122, b=0, rx=-.5)
        # front axle and wheels
        k.tube([(-.225, .180, .400), (-.120, .215, .400), (.120, .215, .400), (.225, .180, .400)], [.016, .022, .022, .016], C, 8); k.tube([(-.210, .190, .330), (.210, .190, .330)], .0068, D, 6)
        for s in (-1, 1): wheel_(k, s * .265, Rf, .400, Rf, .095, s, .56, WHEEL, C, 0, 20); k.tube([(s * .215, .19, .400), (s * .215, .19, .330)], .0085, D, 6); k.ring(s * .262, Rf, .400, Rf * 1.0, .0034, "#2A2B2E", axis="x", seg=20, tube=3, surf="linen")
        # rear axle, big wheels, mudguards with lamps
        k.tube([(-.250, Rb, -.400), (.250, Rb, -.400)], .042, tone(C, .8), 12)
        for s in (-1, 1):
            wheel_(k, s * .315, Rb, -.400, Rb, .155, s, .58, WHEEL, C, 12, 24); rows = []
            for x, dr in ((.205, -.004), (.215, .020), (.250, .026), (.360, .026), (.388, .018), (.396, -.012)): rows.append([(s * x, Rb + math.sin(a) * (Rb + .024 + dr), -.400 + math.cos(a) * (Rb + .024 + dr)) for a in (math.radians(12 + 146 * j / 16) for j in range(17))])
            with k.having(finish="china"): k.sheet_(rows if s < 0 else rows[::-1], C, "painted", angle=60, two=True)
            k.sheet_([[(s * .206, Rb + math.sin(a) * (Rb + .036) * f, -.400 + math.cos(a) * (Rb + .036) * f) for a in (math.radians(12 + 146 * j / 12) for j in range(13))] for f in (.62, 1)], tone(C, .82), "painted", two=True)
            k.ball(.018, "#8A332A", s * .355, .652, -.595, seg=8); lampglass(k, s * .152, .520, .430, .036)
            k.tube([(s * .100, .500, .400), (s * .152, .490, .415)], .0075, D, 6)
        # driver's place: seat with a cushion, wheel, levers, step
        k.box(.330, .012, .220, D, 0, .350, -.180, b=.003, surf="metal"); k.tube(curve([(0, .400, -.440), (0, .450, -.450), (0, .500, -.400), (0, .520, -.370)], 3), .013, D, 7)
        ball_(k, lambda a, b, c: (a * .100 * (1 + .1 * c), .538 + b * .022 + .055 * max(0, -c) ** 2 + .020 * a * a, -.375 + c * .080), "#8E4A3A", 16, 8, "wool"); k.tube([(0, .500, -.070), (0, .620, -.170)], .0085, D, 7)
        with k.at(0, .625, -.174, rx=-.66): k.ring(0, 0, 0, .082, .0072, "#2E2C2B", seg=22, tube=6); [k.tube([(0, -.006, 0), (math.cos(a) * .080, 0, math.sin(a) * .080)], .0045, D, 5) for a in (.5, .5 + TAU / 3, .5 + 2 * TAU / 3)]; k.ball(.013, D, 0, 0, 0, sy=.6, seg=8)
        for x, z, h, c in ((.070, -.200, .115, "#7F322B"), (-.075, -.190, .095, "#33302B")): k.tube([(x, .360, z), (x * 1.15, .360 + h, z - .025)], .0045, STEEL, 5); k.ball(.0110, c, x * 1.15, .364 + h, z - .025, seg=8)
        k.box(.050, .030, .110, D, 0, .255, -.560, b=.004, surf="metal"); k.poly([(x, Rb + math.sin(math.radians(a)) * .384, -.400 + math.cos(math.radians(a)) * .384) for x, a in ((-.350, 157), (-.245, 157), (-.245, 146), (-.350, 146))], [(0, 0), (.1, 0), (.1, .07), (0, .07)], "#EFE8D8", "painted", (0, .45, -.9))
    def trailer():
        W, L = "#9A744C", 1.00; w = .62; y = .300
        for s in (-1, 1): k.bar((s * .180, y - .030, -L / 2), (s * .180, y - .030, L / 2), .040, .050, tone(W, .7), "timber", (0, 1, 0), .005); wheel_(k, s * .355, .175, -.060, .175, .090, s, .56, WHEEL, "#7F322B", 0, 20, back=False)
        k.tube([(-.340, .175, -.060), (.340, .175, -.060)], .018, D, 8); [k.box(.040, .080, .050, D, s * .190, .190, -.060, b=.004, surf="metal") for s in (-1, 1)]
        for i in range(6): k.board(w / 6 - .003, .020, L, tone(W, (1, 1.08, .95, 1.05, .98, 1.1)[i]), -w / 2 + w / 6 * (i + .5), y, 0, b=.003, surf="planks")
        for s in (-1, 1):
            for j in (0, 1): k.board(.016, .066, L, ("#7F322B", "#8A3F34")[j], s * (w / 2 + .006), y + .012 + j * .072, 0, b=.004, surf="painted")
            for z in (-.44, 0, .44): k.board(.018, .170, .034, tone(W, .75), s * (w / 2 + .022), y - .010, z, b=.004, vert=True)
        for s in (-1, 1):
            for j in (0, 1): k.board(w + .02, .066, .016, ("#7F322B", "#8A3F34")[j], 0, y + .012 + j * .072, s * (L / 2 - .004), b=.004, surf="painted")
        for s in (-1, 1): k.tube([(s * .170, y - .030, L / 2), (0, y - .035, L / 2 + .220)], .014, D, 7)
        k.tube([(0, y - .035, L / 2 + .200), (0, y - .035, L / 2 + .310)], .016, D, 7); k.ring(0, y - .035, L / 2 + .318, .018, .008, D, seg=12, tube=6, surf="metal"); [k.ball(.016, "#8A332A", s * .270, y - .014, -L / 2 - .004, sz=.5, seg=8) for s in (-1, 1)]
        t = y + .020; balehay(k, -.100, t, -.330, ry=.05); balehay(k, -.110, t, -.110, ry=-.04); balehay(k, -.090, t + .172, -.230, .37, ry=.35)
        milkcan(k, .200, t, -.350, .92); milkcan(k, .210, t, -.190, .92); pumpkin(k, -.200, t, .150, .088, seg=20); pumpkin(k, -.030, t, .240, .070, "#B8682F", 1, 16); pumpkin(k, -.190, t, .340, .062, "#CF8A40", 2, 16)
        with k.at(.160, t, .260, ry=.10): k.crate(0, 0, 0, None, .230, .300, .120); k.box(.200, .010, .270, "#7A3A30", 0, .070, 0, b=0); [apple(k, (i % 3 - 1) * .064 + .012 * (i // 3 % 2), .076 + .010 * ((i * 7) % 3), (i // 3 - 2) * .056, .034, ("#8C2C24", "#9E3D2C", "#A09A46")[i % 3], .4, i * 1.3, seg=7) for i in range(12)]
        k.tube([(.060, t + .010, .02), (.262, t + .250, .06)], .0085, "#B58C5C", 6, "timber")
    with k.at(0, 0, zc): body()
    with k.at(0, 0, -.840): trailer()

@piece("giesskanne", "garten", at=(0, 0, 0, 0))
def giesskanne(k):
    C, B = "#55786E", BRASS; n = 26
    with k.at(0, 0, 0, ry=math.pi / 2 - .5):   # the spout points to the right in the picture
        r = lambda w, d, y: [(a, y, b) for a, b in oval(w, d, n, 2.3)]
        with k.having(finish="china"): loft(k, [r(.112, .142, 0), r(.116, .146, .003), r(.116, .146, .014), r(.108, .138, .018), r(.112, .142, .070), r(.110, .140, .128), r(.112, .142, .134), r(.108, .138, .140), r(.100, .128, .142)], C, "painted", 45, wear=[0, .5, .3, 0, 0, 0, .5, .3, 0])
        half = [p for p in r(.100, .128, .142)]; P = [(a, y, min(b, .012)) for a, y, b in half]
        with k.having(finish="china"): k.poly([(a, .142, b) for a, _, b in half if b >= -.004], [(p[0], p[2]) for p in half if p[2] >= -.004], C, "painted", (0, 1, 0))
        with k.having(finish="water"): k.poly([(a * .96, .124, b * .96) for a, _, b in half], [(p[0], p[2]) for p in half], "#A9CBCB", "painted", (0, 1, 0), ao=.8)
        k.sheet_([[(a * .98, y, b * .98) for a, _, b in (half + half[:1])][::-1] for y in (.124, .142)], tone(C, .8), "painted")
        for y in (.045, .100): k.tube(r(.1135, .1435, y) + r(.1135, .1435, y)[:1], .0022, tone(C, .86), 4, closed=True)
        sp = curve([(0, .030, .062), (0, .060, .110), (0, .130, .158), (0, .190, .198)], 4); k.tube(sp, [.0200, .0180, .0160, .0145, .0135, .0128, .0120, .0115, .0110, .0106, .0103, .0100, .0100], C, 12); k.tube([(0, .134, .070), (0, .140, .160)], .0045, C, 6)
        with k.at(0, .192, .200, rx=.72): k.lathe([(.0125, -.006), (.0140, .004), (.0290, .020), (.0300, .025), (.0285, .028), (0, .034)], B, 20, cap=False); [k.ball(.0014, "#4E4028", math.cos(i * 2.4) * .0250 * math.sqrt(i / 22), .0335 - .0050 * i / 22, math.sin(i * 2.4) * .0250 * math.sqrt(i / 22), seg=4) for i in range(1, 23)]
        k.tube(curve([(0, .138, .050), (0, .190, .036), (0, .220, -.012), (0, .200, -.066), (0, .136, -.092), (0, .070, -.088), (0, .036, -.070)], 4), [.0068] * 8 + [.0078] * 10 + [.0066] * 7, C, 8); k.tube(curve([(0, .200, .024), (0, .219, -.012), (0, .206, -.052)], 4), .0098, "#8A6440", 8, "painted")
        for p in ((0, .144, .048), (0, .040, -.071)): k.ball(.0095, C, *p, sy=.6, seg=8)
        with k.at(.0565, .070, .010, ry=math.pi / 2): k.disc_(.0230, "#EFE8D8", 0, 0, 0, 16, t=.0015); daisy(k, 0, 0, .0018, .019)   # a hand-painted daisy
def daisy(k, x, y, z, r, petal="#F2EEE2", heart="#D9A93A", n=9):
    with k.having(solid=False): [k.poly([(x + math.cos(a) * r * .25, y + math.sin(a) * r * .25, z), (x + math.cos(a - .24) * r * .75, y + math.sin(a - .24) * r * .75, z + .001), (x + math.cos(a) * r, y + math.sin(a) * r, z + .0005), (x + math.cos(a + .24) * r * .75, y + math.sin(a + .24) * r * .75, z + .001)], [(0, 0)] * 4, petal if petal != "#F2EEE2" else "#7E9FB0", "painted", (0, 0, 1)) for a in (TAU * i / n for i in range(n))]
    k.ball(r * .28, heart, x, y, z, sz=.4, seg=8)

@piece("vogelscheuche", "garten", at=(0, 0, 0, 0), reach=.5)
def vogelscheuche(k):
    P, SACK, COAT = "#8A6B4C", "#D3BC8E", "#536878"; k.tube([(0, 0, -.012), (.004, .40, -.012), (0, .800, -.010)], .0140, P, 8, "timber"); k.tube([(-.360, .628, -.012), (0, .615, -.012), (.360, .640, -.012)], .0115, P, 8, "timber")
    k.rock(0, 0, -.01, .110, .050, .100, "#FFFFFF", seed=3, surf="soil", sub_=3, sink=.3); k.tufts([(.05, .03), (-.06, .02)], h=.07)
    # shirt: a stuffed body with sleeves on the cross pole, checked cloth
    def ring(w, d, y, dx=0, e=2.5, n=24): return [(a + dx, y, b - .008) for a, b in oval(w, d, n, e)]
    B = [ring(.190, .110, .330, .004), ring(.236, .150, .350, .004), ring(.240, .156, .430), ring(.232, .150, .520, -.002), ring(.240, .140, .590), ring(.200, .110, .632), ring(.090, .080, .655)]
    B = [[(x + .005 * math.sin(i * 2.6 + j), y + (.012 * math.sin(i * 1.7) if j == 0 else 0), z + .005 * math.sin(i * 1.9 + j * 2)) for i, (x, y, z) in enumerate(r)] for j, r in enumerate(B)]
    loft(k, B, "#8C3F2F", "linen", 80)
    def sleeve(s):
        c = [(s * .100, .600, -.010), (s * .170, .608, -.010), (s * .250, .606, -.008), (s * .318, .598, -.004)]; r = [.052, .046, .043, .050]
        k.tube(curve(c, 3), [.056, .053, .050, .048, .046, .045, .044, .044, .047, .052], "#8C3F2F", 12, "linen", flare=lambda a, i: 1 + .07 * math.sin(a * 3 + i * 1.7)); k.tube([c[-1], (s * .322, .597, -.004)], .054, "#76342A", 12, "linen"); strawtuft(k, (s * .315, .600, -.006), (s, -.15, .1), .085, 13, w=.0065); strawtuft(k, (s * .315, .590, -.006), (s * .6, -.8, .1), .070, 7, w=.006)
    sleeve(-1); sleeve(1)
    # waistcoat, open in front, with a patch and buttons
    for s in (-1, 1):
        rows = []
        for j, (y, f, g) in enumerate(((.338, 1.10, .30), (.400, 1.08, .24), (.470, 1.07, .22), (.540, 1.08, .26), (.600, 1.07, .40), (.640, 1.06, .62))):
            w, d = (.236, .240, .238, .238, .226, .180)[j] / 2 * f, (.150, .156, .152, .146, .132, .104)[j] / 2 * f; o8 = lambda v: abs(v) ** .8 * (1 if v > 0 else -1); rows.append([(s * o8(math.sin(a)) * (w + .006), y + .006 * math.sin(i * 2 + j) * (j == 0), o8(math.cos(a)) * (d + .006) - .008) for i, a in enumerate(g + (math.pi - g) * q / 9 for q in range(10))])
        k.sheet_(rows if s > 0 else [r[::-1] for r in rows], COAT, "wool", two=True, angle=80); k.cord([(r[0][0], r[0][1], r[0][2]) for r in rows], .0042, tone(COAT, .8), "linen", 4, closed=False)
    for y in (.400, .455, .510): k.disc_(.0095, "#D9BE82", .040, y, .082 if y < .5 else .080, 8, t=.004)
    with k.at(-.086, .412, .080, ry=-.42, rz=.12): k.box(.060, .062, .004, "#C69B48", 0, -.030, 0, b=.001, surf="linen"); [k.tube([(q * .030 - .004, h, .003), (q * .030 + .006, h, .005)], .0014, "#EFE8D8", 3) for q in (-1, 1) for h in (-.022, -.006, .010, .024)]
    # trousers: two empty legs that swing, tied with rope
    k.tube(ring(.240, .152, .338) + ring(.240, .152, .338)[:1], .0068, "#D3C5A2", 6, "wool", closed=True); k.tube(curve([(.030, .338, .074), (.040, .300, .086), (.034, .262, .084)], 3), .0050, "#D3C5A2", 5, "wool")
    for s in (-1, 1):
        q = lambda w, d, y, dx, dz: [(a + dx, y + .010 * math.sin(i * 2.2 + s) * (y < .14), b + dz) for i, (a, b) in enumerate(oval(w, d, 16, 2.4))]; loft(k, [q(.115, .095, .118 + .014 * s, s * .072, .012 * s), q(.100, .085, .180, s * .068, .010 * s), q(.106, .090, .240, s * .062, .004), q(.112, .110, .300, s * .058, -.006), q(.118, .136, .345, s * .056, -.008)][::1], "#6E5F4C", "linen", 80); strawtuft(k, (s * .072, .130, .012 * s), (0, -1, .1), .060, 10, spread=.45, w=.006)
    with k.at(.070, .225, .056, rz=-.1): k.box(.050, .046, .004, "#5E8090", 0, -.02, 0, b=.001, surf="linen")
    # head: a stuffed sack with button eyes and a stitched smile, straw hair, an old hat, a scarf
    def head(a, b, c): return (a * .072 * (1 + .06 * b), .742 + b * .084 + .004 * math.sin(a * 5), -.004 + c * .070 * (1 + .05 * math.sin(b * 6)))
    ball_(k, head, SACK, 20, 12, "linen"); k.tube([(math.cos(TAU * i / 12) * .046, .664 + .002 * math.sin(i * 2), math.sin(TAU * i / 12) * .044 - .006) for i in range(13)], .0060, "#D3C5A2", 6, "wool", closed=True)
    k.tube([(math.cos(TAU * i / 14) * .064, .652 + .006 * math.sin(i * 1.4), math.sin(TAU * i / 14) * .058 - .004) for i in range(15)], .0190, "#C69B48", 8, "wool", closed=True); hang(k, .044, .652, .040, .060, .130, "#C69B48", "wool", top=.6, folds=1.2, amp=.012, n=6, m=5, seed=2)
    for s in (-1, 1): k.disc_(.0125, ("#33302B", "#4E6E8C")[s > 0], s * .027, .762, .0615, 10, t=.006); [k.ball(.0018, "#EFE8D8", s * .027 + u * .004, .762 + v * .004, .0690, seg=4) for u, v in ((-1, 0), (1, 0))]
    sm = curve([(-.040, .722, .0560), (-.022, .706, .0660), (0, .701, .0690), (.022, .707, .0660), (.042, .725, .0550)], 3); k.tube(sm, .0022, "#4A3226", 4); [k.tube([add(sm[i], (0, .007, 0)), add(sm[i], (0, -.007, .001))], .0018, "#4A3226", 3) for i in range(1, 12, 2)]
    with k.at(0, .738, .062, rx=math.pi / 2 - .15): k.lathe([(.0110, 0), (.0080, .016), (.0035, .036), (0, .040)], "#C7753A", 9, cap=False)   # a carrot for a nose
    for a in (-1.35, -1.0, -.7, .7, 1.0, 1.35, 2.2, -2.2): strawtuft(k, (math.sin(a) * .062, .790, math.cos(a) * .058), (math.sin(a) * .9, -.7, math.cos(a) * .5), .060, 4, spread=.35, w=.0055)
    with k.at(.004, .800, -.008, rz=-.10, rx=-.08), k.having(solid=True):
        n = 28; br = lambda R, y, q: [(math.cos(TAU * i / n) * R * (1 + .05 * math.sin(i * 1.9)), y + q * math.sin(TAU * i / n * 2 + .6), -math.sin(TAU * i / n) * R * (1 + .05 * math.sin(i * 1.9))) for i in range(n)]
        loft(k, [br(.066, .004, 0), br(.110, .000, .008), br(.142, -.004, .016), br(.142, .002, .016), br(.108, .008, .008), br(.076, .010, .002), br(.072, .030, 0), br(.066, .066, .003), br(.048, .082, .003), br(.020, .080, 0)], "#C9A765", "wicker", 60, cap1=True); k.tube(br(.0745, .020, 0) + br(.0745, .020, 0)[:1], .0080, "#7F322B", 6, "linen", closed=True); sunflower(k, (.056, .010, .046), (.062, .026, .058), .030, (.5, .4, .8), .002, 0)
    crow(k, .262, .649, -.010, -.6)
def crow(k, x, y, z, ry=0):
    """A crow that is not afraid of anything. It looks along +x."""
    C = "#3A3836"
    with k.at(x, y, z, ry=ry), k.having(finish="satin"):
        ball_(k, lambda a, b, c: (a * .062 - .006 * b, .046 + b * .034 + .018 * a, c * .032), C, 16, 9); ball_(k, lambda a, b, c: (.052 + a * .027, .094 + b * .025, c * .023), C, 14, 9); k.tube([(.036, .066, 0), (.050, .088, 0)], [.030, .022], C, 10)
        k.tube([(.072, .092, 0), (.090, .089, 0), (.106, .082, 0)], [.0095, .0070, .0015], "#5A5550", 8); [k.ball(.0045, "#EFE8D8", .064, .101, q * .0195, seg=7) for q in (-1, 1)]; [k.ball(.0028, "#1E1B18", .0665, .1015, q * .0218, seg=6) for q in (-1, 1)]
        for q in (-1, 1): ball_(k, lambda a, b, c: (-.022 + a * .058, .052 + b * .024 + .014 * a, q * (.0290 + .0060 * abs(c))), "#45423F", 12, 6); [k.tube([(.008 + .0, .016, q * .012), (.012, -.002, q * .014)], .0024, "#5A5550", 5), k.tube([(.002, -.001, q * .014), (.026, -.002, q * .016)], .0026, "#5A5550", 5)]
        for i in range(4): k.box(.070, .004, .016, C, -.086, .022 - i * .001, (i - 1.5) * .010, b=.001, rz=.28, ry=(i - 1.5) * .10)
def spokewheel(k, x, y, z, R, tyre, color="#3A3632", rim=CHROME, n=16, hub=.012, side=1):
    """A thin wheel with wire spokes, its axle along x."""
    k.ring(x, y, z, R - tyre, tyre, color, axis="x", seg=28, tube=6, surf="linen"); k.ring(x, y, z, R - tyre * 2.1, tyre * .55, rim, axis="x", seg=28, tube=4, surf="metal"); k.tube([(x - hub * 1.6, y, z), (x + hub * 1.6, y, z)], hub * .8, rim, 8, "metal")
    for i in range(n): a = TAU * i / n; b = a + (.5 if i % 2 else -.5); s = hub * (1 if i % 4 < 2 else -1); k.tube([(x + s, y + math.sin(b) * hub * .7, z + math.cos(b) * hub * .7), (x, y + math.sin(a) * (R - tyre * 2.2), z + math.cos(a) * (R - tyre * 2.2))], .0013, "#C9CCCE", 3, "metal")
def wheatear(k, x, y, s, z=0, lean=0, color="#C99B3F"):
    """A painted ear of wheat, flat on a sign that looks along +z."""
    with k.at(x, y, z, rz=lean), k.having(solid=False):
        k.poly([(-.03 * s, -.5 * s, 0), (.03 * s, -.5 * s, 0), (.02 * s, .4 * s, 0), (-.02 * s, .4 * s, 0)], [(0, 0)] * 4, color, "painted", (0, 0, 1))
        for i in range(4):
            for q in (-1, 1): h = (.02 + i * .13) * s; k.poly([(0, h, .0004), (q * .14 * s, h + .07 * s, .0004), (q * .16 * s, h + .24 * s, .0004), (q * .03 * s, h + .15 * s, .0004)], [(0, 0)] * 4, tone(color, 1 + .1 * (i % 2)), "painted", (0, 0, 1))
        k.poly([(-.06 * s, .52 * s, .0004), (.06 * s, .52 * s, .0004), (0, .78 * s, .0004)], [(0, 0)] * 3, color, "painted", (0, 0, 1))
def emblem(k, r, back="#EFE6D0", rim="#7F322B"):
    """The baker's sign: a loaf between two ears of wheat. Flat, looks along +z."""
    with k.having(solid=False):
        for q, c, h in ((1, rim, 0), (.93, back, .0006), (.87, rim, .0012), (.85, back, .0018)): k.poly([(math.cos(TAU * i / 28) * r * 1.25 * q, math.sin(TAU * i / 28) * r * q, h) for i in range(28)], [(math.cos(TAU * i / 28) * r, math.sin(TAU * i / 28) * r) for i in range(28)], c, "painted", (0, 0, 1))
        k.poly([(math.cos(TAU * i / 20) * r * .66, r * -.02 + math.sin(TAU * i / 20) * r * .40 * (1 if i < 10 else .75), .0024) for i in range(20)], [(0, 0)] * 20, "#B9803F", "painted", (0, 0, 1))
        for q in (-1, 0, 1): k.poly([(q * r * .34 - r * .14, -.12 * r, .0030), (q * r * .34 - r * .04, -.15 * r, .0030), (q * r * .34 + r * .14, .21 * r, .0030), (q * r * .34 + r * .04, .24 * r, .0030)], [(0, 0)] * 4, "#EBD3A0", "painted", (0, 0, 1))
        for s in (-1, 1): wheatear(k, s * r * .88, -.06 * r, r * .95, .0024, -s * .16)
def baguette(k, p, d, ln, r, color="#C08A48"):
    q = norm(d); P = [add(p, mul(q, ln * t)) for t in (0, .06, .25, .5, .75, .94, 1)]; k.tube(P, [r * .35, r * .8, r, r * 1.02, r, r * .8, r * .3], color, 8, "clay"); X = norm(cross(q, (0, 1, 0))); U = cross(X, q)
    for t in (.24, .42, .60, .78): c = add(add(p, mul(q, ln * t)), mul(U, r * .86)); k.bar(add(c, add(mul(X, -r * .5), mul(q, -r * .7))), add(c, add(mul(X, r * .5), mul(q, r * .7))), r * .42, r * .34, "#E6CB98", "clay", U, 0, 0, caps="flat")

@piece("lieferrad", "garten", at=(0, 0, 0, 0), reach=.5)
def lieferrad(k):
    F, M, L, D = "#3D6670", "#EBDFC4", "#7A4B30", "#403B36"; Rb, Rf, zb, zf = .158, .118, -.330, .400; BBx = (0, .140, -.095)
    spokewheel(k, 0, Rb, zb, Rb, .0105); spokewheel(k, 0, Rf, zf, Rf, .0115, n=12)
    seat, head, neck = (0, .395, -.172), (0, .430, .120), (0, .345, .150)
    with k.having(finish="china"):
        t = lambda P, r=.0092, n=8: k.tube(P, r, F, n)
        t([BBx, seat]); t(curve([(0, .350, -.156), (0, .372, -.020), (0, .405, .122)], 3)); t(curve([BBx, (0, .175, .000), (0, .348, .146)], 3), .0105); t([(0, .322, .158), (0, .450, .112)], .0125)
        for s in (-1, 1): t([(s * .010, .140, -.095), (s * .022, Rb, zb)], .0062, 6); t([(s * .008, .360, -.162), (s * .022, Rb, zb)], .0055, 6); t([(s * .016, Rf, zf), (s * .020, .245, zf - .020), (s * .030, .262, .330)], .0075, 6); t(curve([(s * .010, .180, -.010), (s * .060, .232, .130), (s * .105, .252, .260), (s * .105, .252, .540)], 3), .0080, 7)   # the carrying frame of the box
        t([(-.105, .252, .250), (.105, .252, .250)], .0070, 6); t([(-.105, .252, .535), (.105, .252, .535)], .0070, 6); t([(0, .330, .154), (0, .256, .250)], .0085)
    for c, R, a0, a1, w in ((zb, Rb + .010, 20, 205, .030), (zf, Rf + .010, 8, 172, .032)):   # mudguards
        k.sheet_([[(x, (Rb if c < 0 else Rf) + math.sin(a) * (R - abs(x) * .35), c - math.cos(a) * (R - abs(x) * .35)) for a in (math.radians(a0 + (a1 - a0) * i / 16) if c > 0 else math.radians(-25 + 175 * i / 16) for i in range(17))] for x in (-w / 2, -w / 4, 0, w / 4, w / 2)], M, "painted", two=True)
    # saddle, handlebar, lamp, bell
    k.tube([seat, (0, .440, -.186)], .0062, CHROME, 7); ball_(k, lambda a, b, c: (a * (.044 * (1 - .62 * max(0, c + .2) / 1.2)), .452 + b * .012 + .010 * max(0, -c) ** 2, -.190 + c * .072), L, 14, 8, "leather"); [k.ring(s * .020, .434, -.226, .010, .0026, CHROME, axis="x", seg=10, tube=4) for s in (-1, 1)]
    k.tube([(0, .450, .112), (0, .492, .098)], .0070, CHROME, 7); k.tube(curve([(-.128, .505, -.030), (-.130, .512, .030), (-.090, .512, .080), (0, .494, .098), (.090, .512, .080), (.130, .512, .030), (.128, .505, -.030)], 4), .0062, CHROME, 8); [k.tube([(s * .128, .505, -.034), (s * .1295, .511, .022)], .0098, L, 8, "leather") for s in (-1, 1)]; [k.tube([(s * .112, .508, .062), (s * .130, .492, .006)], .0030, CHROME, 5) for s in (-1, 1)]
    k.ball(.0135, BRASS, .062, .520, .088, sy=.8, seg=9); lampglass(k, 0, .392, .172, .020)
    # chain, cranks, pedals, stand
    k.ring(.014, *BBx[1:], .036, .0040, CHROME, axis="x", seg=18, tube=4); None
    k.sheet_([[(.020, y, z) for y, z in ((.142 + h * .35, -.040), (.141 + h * .85, -.055), (.140 + h, -.085), (.147 + h * .75, -.220), (.158 + h * .60, -.330), (.158 + h * .25, -.348))] for h in (-.034, .034)], M, "painted", two=True); k.tube([(.021, .154, -.040), (.021, .170, -.055), (.021, .174, -.085), (.021, .1725, -.220), (.021, .1784, -.330)], .0030, F, 4)
    for s, a in ((1, .9), (-1, .9 + math.pi)): p = (s * .030, .140 + math.sin(a) * -.062, -.095 + math.cos(a) * .062); k.tube([(s * .026, .140, -.095), p], .0050, CHROME, 6); k.box(.044, .012, .030, D, p[0] + s * .024, p[1] - .006, p[2], b=.003, surf="linen")
    for s in (-1, 1): k.tube([(s * .020, .150, -.300), (s * .055, .004, -.250)], .0052, D, 6)
    # rack with a basket behind
    for s in (-1, 1): k.tube([(s * .040, .350, -.205), (s * .042, .352, -.465), (s * .024, Rb, zb)], .0045, D, 5)
    [k.tube([(-.042, .352, z), (.042, .352, z)], .0040, D, 5) for z in (-.285, -.360, -.440)]
    basket(k, .145, .185, .095, 0, .356, -.368, "#A9804E", 1.15, False, liner=None, n=20); k.ball(1, "#6B4A34", 0, .425, -.368, sx=.062, sy=.012, sz=.080, seg=10, surf="soil"); [k.plant(n, x, .425, z, .085, h, n=3, spread=.010) for n, x, z, h in (("lavender", -.030, -.325, .125), ("daisy", .030, -.340, .105), ("lavender", .020, -.415, .115), ("poppy", -.028, -.400, .110))]
    k.box(.022, .026, .010, D, 0, .332, -.4655, b=.002, surf="metal");
    with k.at(0, .345, -.470, rx=-math.pi / 2): k.lathe([(.0135, 0), (.0135, .004), (.0100, .0095), (0, .0112)], "#A23A2C", 14, cap=False)   # the rear light sits on the end of the rack
    # the box: planks, brass corners, the baker's sign, bread under a cloth
    W, y0, y1, zc, w, d = "#A97C4E", .262, .440, .395, .270, .320
    k.box(w - .02, .012, d - .02, W, 0, y0, zc, b=0, surf="planks")
    for j in range(3):
        y = y0 + .002 + j * .058; c = tone(W, (1, 1.07, .96)[j])
        for s in (-1, 1): k.board(.012, .056, d, c, s * (w / 2 - .006), y, zc, b=.003); k.board(w - .024, .056, .012, c, 0, y, zc + s * (d / 2 - .006), b=.003)
    for sx in (-1, 1):
        for sz in (-1, 1): k.box(.026, .176, .026, F, sx * (w / 2 - .010), y0 - .001, zc + sz * (d / 2 - .010), b=.004, vert=True); [k.ball(.0035, BRASS, sx * (w / 2 + .003), y0 + h, zc + sz * (d / 2 - .010), seg=5) for h in (.030, .150)]
    for s in (-1, 1):
        with k.at(s * (w / 2 + .0015), .336, zc, ry=s * math.pi / 2): emblem(k, .064)
    with k.at(0, .338, zc + d / 2 + .0015): emblem(k, .062)
    k.sheet_([[(x, .405 + .014 * math.sin(i * 1.3 + j) * .5, z) for j, x in enumerate((-.122, -.06, 0, .06, .122))] for i, z in enumerate((zc + .147, zc + .07, zc, zc - .07, zc - .147))], "#E9E2D0", "linen")
    k.sheet_([[(-w / 2 - .0055, .424 + .004 * math.sin(z * 60), zc + z), (-w / 2 - .005, .445, zc + z), (-w / 2 + .008, .447, zc + z), (-w / 2 + .024, .415, zc + z)] for z in (.10, .05, 0, -.05, -.10)], "#96432F", "linen", two=True); k.sheet_([[(w / 2 + .0055, .422 + .004 * math.sin(z * 50), zc + z), (w / 2 + .005, .445, zc + z), (w / 2 - .008, .447, zc + z), (w / 2 - .024, .415, zc + z)] for z in (.11, .06, .01, -.04, -.08)], "#96432F", "linen", two=True)
    for x, z, a, ln in ((-.080, -.120, (-.10, .75, .60), .290), (-.045, -.130, (.05, .85, .50), .300), (-.095, -.080, (-.25, .70, .55), .270)): baguette(k, (x, .400, zc + z), a, ln, .0190)
    bread(k, .050, .408, zc - .080, .056, 1.25, .5, seg=12); bread(k, .055, .408, zc + .050, .052, 1.2, -.3, "#A9703A", seg=12); bread(k, -.045, .404, zc + .075, .044, 1.0, .9, "#C48E4C", 2, seg=10)
    with k.at(-.055, .400, zc + .010, rz=.12): k.box(.050, .110, .038, "#CDB48A", 0, 0, 0, b=.003, surf="linen", vert=True); k.box(.036, .020, .002, "#7F322B", 0, .055, .021, b=0)

@piece("handwagen", "garten", at=(0, 0, 0, 0), reach=.4)
def handwagen(k):
    W, G, I = "#A97C4E", "#6B4A34", "#544F48"; y, w, L = .150, .270, .480
    def spoked(x, z, R):
        k.ring(x, R, z, R - .010, .0115, tone(W, .92), axis="x", seg=22, tube=6, surf="timber"); s = 1 if x > 0 else -1; hh = .0115
        with k.at(x, R, z, rz=-math.pi / 2): k.lathe([(R - .0045, -.0095), (R + .0025, -.0095), (R + .0025, .0095), (R - .0045, .0095), (R - .0045, -.0095)], I, 22, surf="metal", cap=False); k.lathe([(.014, -.020), (.020, -.010), (.020, .010), (.014, .020)] if s < 0 else [(.014, -.020), (.020, -.010), (.020, .010), (.013, .022), (.008, .026), (0, .026)], G, 10, surf="timber", cap=False)
        for i in range(8): a = TAU * i / 8 + x; k.tube([(x, R + math.sin(a) * .015, z + math.cos(a) * .015), (x, R + math.sin(a) * (R - .012), z + math.cos(a) * (R - .012))], .0058, W, 5, "timber")
    for z, R in ((-.150, .105), (.155, .090)):
        for s in (-1, 1): spoked(s * (w / 2 + .034), z, R)
        k.tube([(-w / 2 - .034, R, z), (w / 2 + .034, R, z)], .0070, I, 6, "metal"); k.box(w - .06, y - R - .004, .036, G, 0, R, z, b=.004, surf="timber")
    for i in range(5): k.board(w / 5 - .002, .014, L, tone(W, (1, .94, 1.08, .97, 1.05)[i]), -w / 2 + w / 5 * (i + .5), y, 0, b=.003)
    for s in (-1, 1):   # ladder sides that lean out
        P = lambda h, z: (s * (w / 2 - .004 + h * .24), y + .010 + h, z)
        for h, t in ((.010, .020), (.130, .020)): k.bar(P(h, -L / 2 + .006), P(h, L / 2 - .006), .013, t, "#7F322B" if h > .1 else W, "painted" if h > .1 else "timber", (0, 1, 0), .003)
        for i in range(9): z = -L / 2 + .024 + (L - .048) * i / 8; k.tube([P(.012, z), P(.138, z)], .0050, tone(W, 1.05), 5, "timber")
        for z in (-L / 2 + .010, L / 2 - .010): k.bar(P(-.018, z), P(.156, z), .018, .016, G, "timber", (0, 0, 1), .003)
        for q, z in ((-1, -L / 2 + .008), (1, L / 2 - .008)): k.board(w + .010, .058, .012, "#7F322B", 0, y + .014, z, b=.003, surf="painted") if s > 0 else k.board(w + .036, .048, .012, "#8A3F34", 0, y + .076, z, b=.003, surf="painted")
    k.tube(curve([(0, .110, .200), (0, .120, .270), (0, .260, .420), (0, .400, .540)], 3), .0095, tone(W, .92), 8, "painted"); k.tube([(-.055, .404, .545), (.055, .404, .545)], .0100, G, 8, "painted"); k.tube([(-.055, .098, .160), (0, .112, .225), (.055, .098, .160)], .0065, I, 6, "metal"); k.ring(0, .118, .232, .012, .0035, I, axis="x", seg=10, tube=5, surf="metal")
    # home from the market: pumpkin, cabbage, leeks, a milk can, a check cloth, a rag doll that may ride
    t = y + .014; k.box(w - .02, .040, L - .03, STRAW, 0, t - .006, 0, b=.010, surf="wool"); [strawtuft(k, ((k.R.random() - .5) * .24, t + .034, (k.R.random() - .5) * .42), (k.R.random() - .5, .7, k.R.random() - .5), .055, 3, spread=.7) for _ in range(9)]
    pumpkin(k, -.056, t + .020, .130, .078); pumpkin(k, .078, t + .024, .176, .046, "#D9A24A", 1, 18); milkcan(k, .080, t + .020, .040, .78); t += .024
    for q in range(16): a = q * 2.4; e = .25 + 1.0 * (1 - q / 16); k.leafblade((-.070 + math.cos(a) * .012, t + .030, -.010 + math.sin(a) * .012), (math.cos(a) * e, .8, math.sin(a) * e), .082 - .020 * q / 16, .082 - .020 * q / 16, mixc("#6E9A5C", "#CFDDA0", .6 * q / 16), bend=-.8, fold=.3, n=3, shape=1)
    for i in range(3): a = (.050 + i * .026, t + .016 + .012 * (i % 2), -.060); b = (.020 + i * .034, t + .150, -.300 - .012 * i); m = lerp(a, b, .45); k.tube([a, m], [.0115, .0100], "#EDEBD8", 7); k.tube([m, lerp(a, b, .62)], [.0100, .0110], "#A9C07E", 7); [k.leafblade(lerp(a, b, .58), (j * .5, .9, -.8 - .1 * j), .150, .020, "#5E8A50", bend=.9, fold=.3, n=3, shape=2) for j in (-1, 0, 1)]
    doll(k, -.050, t + .012, -.150)
def doll(k, x, y, z, ry=.25):
    """A rag doll that sits: yarn hair, a dress with an apron."""
    S, D, H = "#E8C9A4", "#5E8090", "#8E4A2E"
    with k.at(x, y, z, ry=ry):
        loft(k, [[(a, 0, b) for a, b in oval(.092, .080, 16)], [(a, .030, b) for a, b in oval(.076, .064, 16)], [(a, .075, b) for a, b in oval(.044, .038, 16)], [(a, .092, b) for a, b in oval(.030, .026, 16)]], D, "linen", 70); k.sheet_([[(a, h, .020 + q) for a in (-f, 0, f)] for h, q, f in ((.004, .022, .026), (.036, .015, .022), (.070, .002, .014))], "#EFE8D8", "linen")
        for s in (-1, 1): k.tube([(s * .020, .014, .020), (s * .026, .020, .070)], .0095, "#EFE8D8", 7, "linen"); ball_(k, lambda a, b, c: (s * .026 + a * .011, .026 + b * .016, .074 + c * .011), "#7A4B30", 8, 5, "leather"); k.tube([(s * .018, .080, .002), (s * .042, .052, .018)], .0080, D, 7, "linen"); k.ball(.0085, S, s * .043, .050, .019, seg=7, surf="linen")
        k.ball(.034, S, 0, .122, .002, sy=1.02, seg=14, surf="linen"); ball_(k, lambda a, b, c: (a * .0375, .128 + b * .035, -.006 + c * .034 - .012 * (c > 0) * (b < .45)), H, 14, 8, "wool")
        for s in (-1, 1): k.tube([(s * .032, .122, .006), (s * .044, .100, .010), (s * .043, .076, .012), (s * .043, .062, .012)], [.0105, .0095, .0085, .0030], H, 7, "wool"); k.ring(s * .043, .076, .012, .0072, .0028, "#96432F", seg=8, tube=4); k.ball(.0034, "#33302B", s * .012, .124, .0345, seg=6); k.ball(.0058, "#D9907A", s * .020, .113, .0290, sz=.4, seg=6)
        k.tube([(-.008, .110, .0345), (0, .1065, .0358), (.008, .110, .0345)], .0013, "#7F322B", 4)

@piece("lieferwagen", "garten", at=(0, 0, 0, 0), reach=.7)
def lieferwagen(k):
    P, C, GL, D = "#3D6670", "#EFE5CD", "#3C4C54", "#3A3632"; X = .40; yb = .470
    Z = [(-.925, .66, .170, .455, .820, .06, .05), (-.900, .74, .130, .462, .880, .09, .06), (-.820, .79, .110, yb, .925, .11, .07), (-.560, .80, .105, yb, .940, .11, .07), (-.100, .80, .105, yb, .945, .11, .07), (.280, .80, .105, yb, .935, .11, .07), (.450, .795, .105, yb, .895, .11, .07), (.700, .780, .105, .462, .580, .055, .07), (.820, .750, .110, .452, .556, .055, .07), (.890, .690, .130, .438, .520, .050, .06), (.925, .600, .165, .425, .480, .035, .05)]
    S = [sec(w, y0, b, y1, rt, rb, z, .010 if abs(z) < .85 else 0, .022) for z, w, y0, b, y1, rt, rb in Z]; carskin(k, S, P, C, 6, (True, True), tone(P, 1.30))
    side = lambda y: X - max(0, y - yb) * .06
    for s in (-1, 1):   # a chrome line along the belt, windows, door, sign
        k.tube([add(q[6 if s > 0 else -7], (s * .003, 0, 0)) for q in S], .0062, CHROME, 5, "metal")
        def pane(pts, col=GL, o=.0025, fin="china"):
            with k.having(finish=fin, solid=False): k.poly([(s * (side(y) + o), y, z) for z, y in pts], [(z, y) for z, y in pts], col, "painted", (s, .06, 0))
        def frame(pts, r=.0065, col=CHROME, o=.003): k.tube([(s * (side(y) + o), y, z) for z, y in pts + pts[:1]], r, col, 5, "metal", closed=True)
        w1 = [(.520, .512), (.180, .512), (.180, .775), (.200, .795), (.390, .795), (.412, .775)]; pl = lambda o: lambda z, y: (s * (side(y) + o), y, z)
        with k.having(finish="china", solid=False): bands(k, w1, pl(.0025), "#323F43", "#728589", 24, normal=(s, .06, 0)); [bands(k, [(a, .512), (a - b, .512), (a - b - .072, .795), (a - .072, .795)], pl(.0032), "#445357", "#8A9C9F", 20, normal=(s, .06, 0)) for a, b in ((.440, .052), (.355, .018))]   # glass: sky above, the dark cab below
        frame(w1); k.tube([add(q[7 if s > 0 else -8], (s * .003, .004, 0)) for q in S[1:8]], .0060, tone(C, .90), 5); k.tube([(s * (X + .0062), .392, z) for z in (-.800, -.300, .200, .440)], .0034, C, 5)   # rain gutter, a thin line in cream
        with k.at(s * (X + .004), .425, -.770, ry=s * math.pi / 2): k.disc_(.020, CHROME, 0, 0, 0, 16, t=.007)   # fuel cap
        ln = lambda pts, r=.0028: k.tube([(s * (side(y) + .0015 + (.010 * math.sin(math.pi * min(1, max(0, (y - .17) / .30))) if y < yb else 0)), y, z) for z, y in pts], r, tone(P, .45), 4, keep=True)
        ln([(.150, .150), (.150, .30), (.150, .470), (.150, .820)]); ln([(.545, .300), (.545, .470)]); k.tube([(s * (X + .014), .432, .205), (s * (X + .022), .432, .225), (s * (X + .022), .432, .275), (s * (X + .014), .432, .290)], .0058, CHROME, 6)
        with k.at(s * (side(.660) + .003), .665, -.330, ry=s * math.pi / 2, rx=-.06): emblem(k, .150, "#EFE5CD", "#7F322B")
        for z in (-.560, .610):   # wheel arches and wheels
            R = .150; n = 12
            with k.having(solid=False): k.poly([(s * (X + .0125), .102, z + .185)] + [(s * (X + .0125), .150 + math.sin(math.pi * i / n) * .185, z + math.cos(math.pi * i / n) * .185) for i in range(n + 1)] + [(s * (X + .0125), .102, z - .185)], [(0, 0)] * (n + 3), "#232427", "linen", (s, 0, 0), ao=.4)
            k.tube([(s * (X + .012), .104, z + .188)] + [(s * (X + .012), .150 + math.sin(math.pi * i / n) * .188, z + math.cos(math.pi * i / n) * .188) for i in range(n + 1)] + [(s * (X + .012), .104, z - .188)], .0190, P, 5); wheel_(k, s * (X - .012), R, z, R, .090, s, .60, C, CHROME, 0, 20, .33, back=False); k.ring(s * (X + .0290), R, z, R * .755, .0085, "#E9E2D2", axis="x", seg=20, tube=3)
        k.bar((s * (X + .010), .112, -.350), (s * (X + .010), .112, .400), .050, .020, D, "metal", (0, 1, 0), .005)   # running board
        k.tube(curve([(s * .395, .560, .520), (s * .455, .600, .545), (s * .470, .650, .545)], 3), .0055, CHROME, 5)
        with k.at(s * .470, .672, .545, rx=math.pi / 2): k.lathe([(0, -.012), (.026, -.010), (.032, 0), (.030, .004), (0, .006)][::-1], CHROME, 12, cap=False)
        lampglass(k, s * .238, .372, .952, .052, CHROME, d=.75); k.ball(.017, "#D08A3A", s * .262, .270, .925, sz=.7, seg=8); k.box(.030, .080, .016, "#8A332A", s * .330, .330, -.912, b=.005)
        k.box(.034, .080, .030, CHROME, s * .150, .150, .945, b=.008, surf="metal")
    # front: windscreen in two parts, wipers, mouth of slats, bumper, sign of the baker
    A, B = (.700, .580), (.450, .895); cr = lambda x: .0209 if x < .079 else .0209 - (x - .079) / .126 * .0088 if x < .205 else max(0, .0121 * (1 - (x - .205) / .125)); q = lambda x, t, o=.004: (x, A[1] + (B[1] - A[1]) * t + cr(abs(x)) + o * .60, A[0] + (B[0] - A[0]) * t + o * .80); N = (0, .62, .78)
    for s in (-1, 1):
        E = [(.010, .10, .90), (.079, .09, .90), (.205, .08, .89), (.272, .08, .86), (.300, .10, .80), (.316, .15, .72)]; W = [(s * x, a) for x, a, _ in E] + [(s * x, b) for x, _, b in E[::-1]]
        def strip(E, col, o):
            for (x0, a0, b0), (x1, a1, b1) in zip(E, E[1:]): k.poly([q(s * x0, a0, o), q(s * x1, a1, o), q(s * x1, b1, o), q(s * x0, b0, o)], [(x0, a0 * .4), (x1, a1 * .4), (x1, b1 * .4), (x0, b0 * .4)], col, "painted", N)
        with k.having(finish="china", solid=False):
            for (x0, a0, b0), (x1, a1, b1) in zip(E, E[1:]): bands(k, [(s * x0, a0), (s * x1, a1), (s * x1, b1), (s * x0, b0)], lambda x, t: q(x, t, .004), "#313E42", "#768B91", 22, .08, .90, N)
            for g0, g1 in (((.100, .24), (.196, .10)), ((.216, .38), (.240, .30))): h = lambda x0, x1: (max(.10, .86 - (x0 - .02) * 2.6), max(.10, .86 - (x1 - .02) * 2.6)); bands(k, [(s * g0[0], .12), (s * g1[0], .12), (s * (g1[0] - .055), .84), (s * (g0[0] - .055), .84)], lambda x, t: q(x, t, .0075), "#435154", "#8EA1A5", 20, .08, .90, N)
        k.tube([q(x, t, .005) for x, t in W + W[:1]], .0070, CHROME, 5, "metal", closed=True); k.tube([q(s * .080, .02, .012), q(s * .150, .30, .012)], .0032, D, 4); k.tube([q(s * .150 - .035, .16, .010), q(s * .150 + .040, .50, .010)], .0036, D, 4)
    k.tube([(0, .600, .688), (0, .560, .790), (0, .515, .895)], .0055, CHROME, 5, "metal"); k.ball(.017, CHROME, 0, .520, .900, sx=.6, sz=1.6, seg=9)
    with k.having(finish="satin"): k.poly([(math.copysign(abs(math.cos(a)) ** .7, math.cos(a)) * .165, .300 + math.copysign(abs(math.sin(a)) ** .8, math.sin(a)) * .062, .927) for a in (TAU * i / 24 for i in range(24))], [(0, 0)] * 24, "#26282B", "linen", (0, 0, 1))
    k.tube([(math.copysign(abs(math.cos(a)) ** .7, math.cos(a)) * .168, .300 + math.copysign(abs(math.sin(a)) ** .8, math.sin(a)) * .065, .928) for a in (TAU * i / 24 for i in range(25))], .0080, CHROME, 4, "metal", closed=True); [k.bar((-x, h, .932), (x, h, .932), .010, .008, CHROME, "metal", (0, 1, 0), 0, 0, caps="flat") for h, x in ((.262, .140), (.288, .158), (.314, .158), (.340, .140))]
    k.tube(curve([(-.400, .150, .800), (-.372, .150, .905), (-.200, .150, .955), (.200, .150, .955), (.372, .150, .905), (.400, .150, .800)], 3), .0200, CHROME, 6, "metal"); k.tube(curve([(-.400, .160, -.830), (-.372, .160, -.920), (-.200, .160, -.952), (.200, .160, -.952), (.372, .160, -.920), (.400, .160, -.830)], 3), .0180, CHROME, 5, "metal")
    k.box(.150, .045, .006, "#EFE8D8", 0, .180, .972, b=.002); k.box(.150, .045, .006, "#EFE8D8", 0, .240, -.930, b=.002)
    # back: two doors with windows
    for s in (-1, 1):
        w2 = [(s * .030, .560), (s * .235, .560), (s * .235, .730), (s * .215, .752), (s * .030, .752)]
        with k.having(finish="china", solid=False): bands(k, w2, lambda x, y: (x, y, -.929), "#3F4D51", "#82959A", 16, normal=(0, 0, -1))
        k.tube([(x, y, -.930) for x, y in w2 + w2[:1]], .0060, CHROME, 5, "metal", closed=True); k.tube([(s * .022, .440, -.930), (s * .050, .440, -.944), (s * .085, .440, -.930)], .0055, CHROME, 5)
    k.tube([(0, .175, -.928), (0, .800, -.928)], .0030, tone(P, .45), 4)
    # roof rack: awning, baskets of bread, a crate of flowers
    y = .985
    for s in (-1, 1): k.tube([(s * .270, y + .030, -.720), (s * .270, y + .030, .180)], .0075, CHROME, 6, "metal"); [k.tube([(s * .290, y - .062, z), (s * .270, y + .030, z)], .0065, CHROME, 5, "metal") for z in (-.700, -.270, .160)]
    [k.tube([(-.270, y + .030, z), (.270, y + .030, z)], .0065, CHROME, 5, "metal") for z in (-.720, .180)]; [k.board(.540, .012, .055, "#A97C4E", 0, y, -.660 + i * .130, b=.003) for i in range(7)]
    y += .012; R = .040
    for i in range(9): z = -.690 + i * .095; k.tube([(.205, y + R, z), (.205, y + R, z + .095)], R, ("#96432F", "#EFE4CF")[i % 2], 10, "linen", keep=True)   # the rolled awning of the market stall
    for z in (-.689, .164): k.ball(.036, "#EFE4CF", .205, y + R, z, sz=.15, seg=10); 
    for z in (-.520, .000): k.ring(.205, y + R, z, .0425, .0042, "#7A4B30", axis="z", seg=12, tube=4)
    basket(k, .240, .300, .120, -.080, y, .000, "#A9804E", 1.15, False, n=20); [baguette(k, (-.140 + i * .034, y + .060, -.090 + .012 * (i % 2)), (.02 * (i - 2), .55, .75), .250, .0200) for i in range(4)]; bread(k, -.100, y + .080, .080, .062, 1.2, .3, seg=11); bread(k, -.020, y + .084, .075, .052, 1.1, -.5, "#A9703A", seg=11); k.box(.200, .070, .250, "#7A5A3A", -.080, y + .010, 0, b=0, surf="wicker")
    k.crate(-.080, y, -.420, None, .260, .300, .110); k.box(.230, .040, .270, "#FFFFFF", -.080, y + .050, -.420, b=0, surf="soil"); [k.plant(n, -.080 + a, y + .086, -.420 + b, .130, .150, n=4, spread=.014) for n, a, b in (("daisy", -.065, -.080), ("lavender", .060, -.085), ("tulip", -.060, .010), ("poppy", .062, .010), ("daisy", .050, .095), ("lavender", -.060, .095))]

# ---------- metal in the open ----------
def outdoors(fn):
    """Metal mirrors the blue sky and then looks like blue plastic: a warm tint keeps iron dark and chrome silver. Wraps a garden piece."""
    @functools.wraps(fn)
    def made(k):
        n = len(k.polys)
        with scaled(**({} if fn.__name__ == "garten" else dict(timber=dict(lieferrad=.32, vogelhaus=.32, handwagen=.32).get(fn.__name__, .52), painted=14 if fn.__name__ in ("traktor", "lieferwagen", "lieferrad", "giesskanne", "planschbecken", "grill") else 4))): fn(k)
        for i in range(n, len(k.polys)):
            p = k.polys[i]
            if p[1] == "metal" and p[10] in (4, 5) and str(p[5]).startswith("#"): c = [int(p[5][j:j + 2], 16) for j in (1, 3, 5)]; k.polys[i] = (*p[:5], "#%02X%02X%02X" % tuple(min(255, round(v * f)) for v, f in zip(c, (1.10, 1.00, .82))), *p[6:])
    return made
for _i in ("shell-garten gartenbank gartentisch grill trampolin haengematte schaukel vogelhaus blumenbeet gemuesebeet planschbecken traktor giesskanne vogelscheuche lieferrad handwagen lieferwagen").split():
    if _i in PIECES: PIECES[_i]["fn"] = outdoors(PIECES[_i]["fn"])
