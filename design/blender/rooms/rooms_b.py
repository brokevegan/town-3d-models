"""Kitchen, bathroom, the garden behind the house, and the vehicles and tools of farm and street.
Who lives here: people who bake their own bread, cook on an old enamel range and grow their vegetables behind the house. Cream and sage,
beech and brass, now and then a warm red; everything is used every day and well looked after."""
import math
from rkit import *

RED, SAGE, BUTTER, ENAMEL, WATER = "#A5463B", "#7F978A", "#E6D5AC", "#EDE6D6", "#A9CBCB"
TAU = 2 * math.pi

# ---------- helpers of this file ----------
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
def bread(k, x, y, z, r, sx=1.0, ry=0, color="#B9803F", cuts=3, sy=.72, seed=1):
    """A loaf: baked, floured, cut on top."""
    with k.at(x, y, z, ry=ry):
        with k.having(finish="dull"): k.ball(r, color, 0, r * sy * .8, 0, sx=sx, sy=sy, seg=14, surf="clay", rough=.05, seed=seed)
        for i in range(cuts): q = (i - (cuts - 1) / 2) * r * sx * .55; h = r * sy * .8 + r * sy * math.sqrt(max(.05, 1 - (q / (r * sx)) ** 2)) - .0035; k.tube([(q - r * .16, h - r * .16, -r * .55), (q, h, 0), (q + r * .16, h - r * .16, r * .55)], [r * .035, r * .085, r * .035], "#E8CD9A", 5, "clay")
def apple(k, x, y, z, r, color=RED, tilt=.3, ry=0, leaf=False, pear=False):
    p = [(.10, -.92), (.45, -.98), (.80, -.70), (1.0, -.15), (.98, .25), (.78, .66), (.45, .82), (.16, .74), (0, .60)] if not pear else [(.10, -.95), (.55, -.98), (.95, -.62), (1.0, -.20), (.78, .30), (.50, .75), (.40, 1.12), (.24, 1.30), (0, 1.26)]
    with k.at(x, y + r * .95, z, ry=ry, rx=tilt), k.having(finish="varnish"):
        k.lathe([(a * r, b * r) for a, b in p], color, 14, surf="painted", cap=False); t = r * (.62 if not pear else 1.26); k.tube([(0, t, 0), (r * .06, t + r * .28, 0), (r * .16, t + r * .48, 0)], r * .055, "#5B4028", 4); leaf and k.leafblade((r * .06, t + r * .25, 0), (1, .5, .3), r * .9, r * .45, "#6D8F4B", n=2)
def basket(k, w, d, h, x=0, y=0, z=0, color="#A9804E", flare=1.18, handles=True, e=2.6, liner=None):
    """A woven basket with a plaited rim; liner: a cloth laid over its edge."""
    n = 22; ring = lambda f, yy: [(x + a * f, y + yy, z + b * f) for a, b in oval(w, d, n, e)]; b = 1 / flare
    loft(k, [ring(b * .96, 0), ring(b, h * .06), ring((b + 1) / 2 + .02, h * .55), ring(1, h), ring(.955, h), ring(.90, h * .72)], color, "wicker", 50)
    k.poly([ring(.92, h * .70)[i] for i in range(n)], [(p[0], p[1]) for p in oval(w, d, n, e)], tone(color, .6), "wicker", (0, 1, 0)); k.tube(ring(1.0, h) + ring(1.0, h)[:1], .0065, tone(color, .92), 5, "wicker", closed=True)
    if handles: [k.tube(curve([(x + s * w * .50, y + h * .86, z - d * .16), (x + s * (w * .50 + .010), y + h * 1.22, z - d * .10), (x + s * (w * .50 + .010), y + h * 1.22, z + d * .10), (x + s * w * .50, y + h * .86, z + d * .16)], 3), .0055, tone(color, .85), 5, "wicker") for s in (-1, 1)]
    if liner:
        P = [[(p[0] + .003 * math.sin(i * 2.1 + 1), y + yy + .006 * math.sin(i * 1.7) * (j == 0), p[2]) for i, p in enumerate(ring(f, 0) + ring(f, 0)[:1])] for j, (f, yy) in enumerate(((1.045, h * .52), (1.055, h * .80), (1.035, h + .009), (.94, h + .006), (.86, h * .74)))]; k.sheet_(P, liner, "linen", two=True, angle=89)
def jar(k, x, y, z, r, h, color="#C9B48A", lid=OAK, label=None, ry=0):
    """A storage jar (what is in it gives the colour) with a wooden or metal lid and a drawn label."""
    k.turned([(r * .86, 0), (r, h * .05), (r, h * .80), (r * .86, h * .90)], color, x, y, z, 14); k.lathe([(r * .90, h * .88), (r * .96, h * .90), (r * .96, h), (r * .86, h * 1.03)], lid, 14, x, y, z, "timber")
    if label is not None:
        X, Y, cw, ch = layout.B[f"label{label}"]; q = [-.62, -.21, .21, .62]
        for a, b in zip(q, q[1:]): f = lambda t, yy: (x + math.sin(t + ry) * (r + .0012), y + yy, z + math.cos(t + ry) * (r + .0012)); u = lambda t: X + 1 + (t + .62) / 1.24 * (cw - 2); k.poly([f(a, h * .20), f(b, h * .20), f(b, h * .20 + r * 1.2), f(a, h * .20 + r * 1.2)], [(u(a), Y + ch - 1), (u(b), Y + ch - 1), (u(b), Y + 1), (u(a), Y + 1)], "#FFFFFF", "art", [(math.sin(t + ry), 0, math.cos(t + ry)) for t in (a, b, b, a)])
def herb(k, x, y, z, s=1, name="leafy", pot="#B9684A", n=9, ln=.09):
    """A small pot with kitchen herbs."""
    t = k.pottery(x, y, z, .030 * s, .046 * s, pot, "clay")
    for i in range(n): a = i * 2.4; k.spray((x, t - .004, z), (math.cos(a) * .55, .9 + .3 * (i % 2), math.sin(a) * .55), ln * s * (.8 + .4 * k.R.random()), name, bend=-.3, wd=.75, ao=(.5, 1), segs=2, mid=(x, t + .03 * s, z))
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
        with k.at(.10, .084, .19): k.crate(-.095, 0, .02, None, .20, .22, .10); [k.ball(.030, ("#C9A66E", "#BE975C")[i % 2], -.095 + (i % 3 - 1) * .052, .075 + .012 * (i % 2), .02 + (i // 3 - .5) * .08, sx=1.25, sy=.85, seg=9, surf="clay", rough=.12, seed=i) for i in range(6)]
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
            with k.at(x, 1.046 + .055, .040, rx=math.pi / 2 - .16): plate(k, 0, 0, 0, .056, band=("#6E8AA0", RED, "#6E8AA0")[i])
        for i, x in enumerate((.595, .665, .735, .800)): k.mug(x, .875, .13 + .03 * (i % 2), ("#E9E2D2", "#8FA7AF", "#C98F5E", "#E9E2D2")[i], .95, ry=.7, drink=None)
        k.turned([(.050, 0), (.060, .005), (.066, .05), (.062, .105), (.050, .120), (.052, .128), (.046, .128)], "#C7B491", .640, Y1 + .018, .13, 20); k.lathe([(.050, .126), (.053, .130), (.040, .142), (.010, .150), (.010, .160), (0, .162)], "#7A5236", 18, .640, Y1 + .018, .13, "timber", cap=False)
        k.lathe([(.075, 0), (.078, .003), (.078, .060), (.080, .062), (.080, .075), (.074, .079), (0, .080)], "#8E3F38", 24, .840, Y1 + .018, .135, cap=False); basket(k, .185, .150, .075, 1.055, Y1 + .018, .13)
        for i in range(3): bread(k, 1.055 + (i - 1) * .050, Y1 + .070, .13 + .02 * (i % 2), .030, 1.1, i, cuts=0, seed=i)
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
        k.wallface(-1, 1); k.skirting(-1, 1, gaps=[(-.68, -.22)]); DR = "#A97B4E"; x = -.45
        for s in (-1, 1): k.box(.040, .862, .026, W, x + s * .210, 0, .013, b=.006, hide="-z-y", vert=True)
        k.box(.480, .046, .030, W, x, .846, .015, b=.007, hide="-z"); k.box(.38, .022, .020, "#8C6A46", x, 0, .010, b=.004, surf="timber", hide="-z-y")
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
        for x, z, s in ((-.024, -.012, 1), (.022, .020, .9)): n = 12; k.poly([(x + math.sin(TAU * i / n) * .024 * s * (1 + .22 * math.sin(i * 2.3 + s * 9)), .0085, z + math.cos(TAU * i / n) * .024 * s * (1 + .22 * math.sin(i * 2.3 + s * 9))) for i in range(n)], [(0, 0)] * n, "#F3EEDF", "painted", (0, 1, 0)); k.ball(.0095 * s, "#E0A02E", x + .002, .0085, z, sy=.62, seg=10, half=True)

@piece("spuele", "kueche", at=(.10, 0, -.80, 0))
def spuele(k):
    W = "#F0ECE2"; cz = .0425; ring = lambda i, y, r=.030: [(a, y, cz + b) for a, b in [(p[0], -p[1]) for p in rrect(.440 - 2 * i, .395 - 2 * i, max(.008, r - i * .3), 3, 4)]]
    with k.having(finish="china"): loft(k, [ring(.004, .322), ring(0, .330), ring(0, .520), ring(.003, .528), ring(.010, .532), ring(.018, .531), ring(.024, .525), ring(.030, .500), ring(.036, .490)], W, "painted", 50, cap0=False, wear=[0, .5, 0, .3, .5, .3, 0, 0, 0])
    with k.having(finish="water", solid=False): k.poly(ring(.030, .5015), [(p[0], -p[2]) for p in ring(.030, .5)], "#BFD5D2", "painted", (0, 1, 0), ao=.9)
    k.plaque(0, .425, .030, .010, .002, "#C9C3B4", z=.2405, b=.001)   # maker's mark
    for i in range(20): a, r = i * 2.4, .035 + .085 * math.sqrt(i / 20); k.ball(.012 + .010 * k.R.random(), "#F6F3EC", -.070 + math.cos(a) * r, .502, cz + .01 + math.sin(a) * r * .9, sy=.62, seg=7, surf="painted")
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
    k.lathe([(.020, 0), (.026, .003), (.027, .022)], STEEL, 18, -.020, y + .155, .045); k.tube([(-.014, y + .166, .070), (.000, y + .163, .100)], .0060, CHROME, 7); k.tube([(-.001, y + .163, .098), (.010, y + .161, .125), (.021, y + .159, .152)], [.0085, .0105, .0088], WALNUT, 9, "timber")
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
    R = "#A9564A"; path = [(.408, .306), (.440, .302), (.470, .293), (.4835, .276), (.4835, .15), (.4835, 0), (.4835, -.15), (.4835, -.276), (.470, -.293), (.440, -.302), (.408, -.306)]
    P = [[((j / 6 - .5) * .205 + .002 * math.sin(i * 1.3 + j), y + (.0010 * math.sin(j * 1.9 + i)), z + (.003 * math.sin(j * 1.4) if abs(z) > .29 else 0)) for j in range(7)] for i, (y, z) in enumerate(path)]; k.sheet_(P, R, "linen", two=True, angle=60)
    for z in (.225, -.225): [k.poly([(-.1025, .4842, z + o + d), (.1025, .4842, z + o + d), (.1025, .4842, z + o - d), (-.1025, .4842, z + o - d)], [(0, 0), (.6, 0), (.6, .02), (0, .02)], "#E8DCC0", "linen", (0, 1, 0)) for o, d in ((0, .006), (-.018 * (1 if z > 0 else -1), .0025))]
    k.fringe(P[0], [(0, -1, .15)] * 7, .022, "#E8DCC0"); k.fringe(P[-1], [(0, -1, -.15)] * 7, .022, "#E8DCC0")
    for s in (-1, 1):   # two places are laid
        with k.at(s * .270, .480, .030, ry=s * math.pi / 2):
            plate(k, 0, 0, 0, .066); k.poly([(-.118, .0015, -.045), (-.118, .0015, .055), (-.078, .0015, .055), (-.078, .0015, -.045)], [(0, 0), (0, .1), (.04, .1), (.04, 0)], "#DCE0D6", "linen", (0, 1, 0)); k.box(.036, .004, .088, "#DCE0D6", -.098, .001, .005, b=.001, surf="linen")
            k.tube([(-.098, .008, .050), (-.098, .008, .000), (-.098, .010, -.030)], [.0032, .0020, .0042], STEEL, 5); k.tube([(.084, .003, .050), (.084, .003, .005)], [.0036, .0030], STEEL, 5); k.box(.0085, .0018, .062, STEEL, .084, .0025, -.028, b=0); k.mug(.098, 0, -.075, ("#8FA7AF", "#C98F5E")[s > 0], 1.1, ry=.5 * s)
    bread(k, -.262, .488, .030, .032, 1.1, .3, "#C48E4C", 1, seed=4)
    with k.at(.268, .487, .028): k.box(.058, .012, .050, "#D8AC68", 0, 0, 0, b=.005, surf="clay", ry=.4); k.box(.050, .003, .042, "#9E3A34", 0, .012, 0, b=.001, ry=.4)
    with k.at(-.085, .480, .190): k.turned([(.022, 0), (.025, .003), (.025, .040), (.021, .046), (.021, .050)], "#8E2F2C", seg=16, finish="varnish"); k.lathe([(.0235, .048), (.0240, .058), (.0205, .060), (0, .060)], "#D9C08A", 16, surf="linen", cap=False); k.pic(0, .010, .026, .026, "label2", .0252)
    chair(k, -.520, 0, math.pi / 2, "#B08654", cushion="#C69B48"); chair(k, .520, 0, -math.pi / 2, "#B08654", cushion="#C69B48")

@piece("obstschale", "kueche", at=(.25, 0, .36, 0), on=.484)
def obstschale(k):
    y = .484; B = "#EDE7DA"
    k.turned([(.044, 0), (.048, .003), (.044, .010), (.052, .014), (.092, .032), (.120, .054), (.129, .064)], B, 0, y, 0, 30); k.turned([(.129, .064), (.130, .067), (.126, .068), (.119, .061)], "#5F7F96", 0, y, 0, 30); k.turned([(.119, .061), (.090, .040), (.050, .022), (0, .019)], B, 0, y, 0, 30)
    A = [(-.050, .034, .040, .036, RED, .5, 1, 0), (.030, .036, .058, .035, "#B7A24A", -.4, 2, 0), (.062, .036, -.022, .037, "#B5503C", .3, 4, 0), (-.010, .032, -.055, .036, "#8FA34E", .2, 0, 0), (.004, .074, .004, .035, "#AF3F35", -.35, 3, 0)]
    for i, (x, h, z, r, c, t, ry, p) in enumerate(A): apple(k, x, y + h, z, r, c, t, ry, i in (0, 4))
    for x, z, h in ((-.075, -.020, .050), (.030, -.070, .062)): k.ball(.036, "#D98A35", x, y + h + .02, z, sy=.95, seg=14, surf="leather")
    apple(k, .070, y + .070, .040, .029, "#B9AF55", 1.1, .8, pear=True)
    for i in range(3):   # bananas
        a = -.35 + i * .30; q = [(-.080, .000, .0), (-.055, .034, .0), (-.005, .055, .0), (.045, .046, .0), (.075, .022, .0), (.088, .008, 0)]
        with k.at(-.045, y + .062 + .004 * i, -.012 + i * .020, ry=.5 + a * .5, rx=(i - 1) * .30): k.tube(curve(q, 3), [.0045, .0060, .0120, .0150, .0160, .0165, .0165, .0165, .0165, .0160, .0150, .0130, .0095, .0060, .0040, .0040], "#D9B544", 7); k.ball(.0052, "#5B4028", *q[0], seg=5); k.ball(.0045, "#5B4028", *q[-1], seg=5)
    for i in range(26): t = i / 26; a = i * 2.4; r = .024 * (1 - t * .55); k.ball(.0105, ("#6B3F5C", "#7A4C68", "#5C3450")[i % 3], .098 + math.cos(a) * r + .020 * t, y + .092 - t * .072 + (.006 if i % 2 else 0), .046 + math.sin(a) * r + .040 * t, seg=7)
    k.tube([(.085, y + .100, .035), (.092, y + .108, .040), (.090, y + .122, .034)], .0024, "#6E5B40", 5)

@piece("uhr", "kueche", at=(-1.2, 0, .45, math.pi / 2), flat=True)
def uhr(k):
    y = .98
    with k.at(0, y, 0, rx=math.pi / 2), k.having(finish="china"): k.lathe([(.118, 0), (.124, .010), (.130, .022), (.129, .032), (.122, .038), (.114, .037), (.109, .030), (.108, .022)], RED, 40, cap=False); k.lathe([(.1105, .0305), (.1080, .0345), (.1045, .0305), (.1040, .022)], BRASS, 40, cap=False)
    with k.at(0, y, .022, rx=math.pi / 2), k.having(finish="satin"): k.disc(.108, "#FFFFFF", 0, 0, 0, 40, pic="clock", exact=True)
    for a, l, w in ((-.92, .052, .0095), (.35, .082, .0062)):
        with k.at(0, y, .026, rz=a): k.box(w, l + .018, .0025, "#33302B", 0, -.018, 0, b=.001); k.ball(w * .9, "#33302B", 0, l * .62, .0012, sz=.2, seg=8)
    k.disc_(.0085, RED, 0, y, .027, 12, t=.004); k.tube(curve([(-.020, y + .126, .012), (0, y + .150, .012), (.020, y + .126, .012)], 3), .0036, RED, 6)
