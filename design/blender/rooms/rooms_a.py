"""Living room and bedroom: furniture and the shell of the bedroom. The helpers at the top (my_...) belong to this file; designs further down."""
import math
from rkit import *
import rkit
pi, sin, cos = math.pi, math.sin, math.cos
IVORY, HONEY, NUT, MAHOG, GOLD = "#EDE6D8", "#C39B69", "#77513A", "#5C382A", "#C2A05E"
smooth = lambda t: (lambda q: q * q * (3 - 2 * q))(max(0.0, min(1.0, t)))

# ---------- helpers ----------
def mitre(O):
    """For each corner of an outline (anticlockwise in x, y): the vector that moves both its edges outwards by 1."""
    N, out = len(O), []
    for i in range(N):
        a, b, c = O[i - 1], O[i], O[(i + 1) % N]; l0, l1 = math.dist(a, b) or 1, math.dist(b, c) or 1; n0, n1 = ((b[1] - a[1]) / l0, (a[0] - b[0]) / l0), ((c[1] - b[1]) / l1, (b[0] - c[0]) / l1); s = (n0[0] + n1[0], n0[1] + n1[1]); q = s[0] * n0[0] + s[1] * n0[1]; q = q if q > .4 else .4; out.append((s[0] / q, s[1] / q))
    return out
def rr(w, h, r=.004, n=2):
    """Section of a board with round edges: points (a, b), anticlockwise."""
    r = min(r, w * .5 - 1e-4, h * .5 - 1e-4); return [(sx * (w / 2 - r) + r * cos(a0 + pi / 2 * i / n), sy * (h / 2 - r) + r * sin(a0 + pi / 2 * i / n)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, pi / 2), (-1, -1, pi), (1, -1, 1.5 * pi)) for i in range(n + 1)]
def rect(w, h, x=0, y=0): return [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)]
def arch(w, h, rise, n=10):
    """A door shape from (0, 0) upwards: straight sides, a bow as top, anticlockwise from the lower left."""
    return [(-w / 2, 0), (w / 2, 0)] + [(w / 2 * cos(pi * i / n), h - rise + rise * sin(pi * i / n)) for i in range(n + 1)]
def loop(k, rows, color, surf, uv, angle=45, wear=None, cap0=False, cap1=False, close=True, two=False):
    """Skin over closed rows of points (each row anticlockwise seen against the direction in which the rows run on)."""
    N = len(rows[0]); V = [p for r in rows for p in r]; F, U = [], []; m = N if close else N - 1
    for i in range(len(rows) - 1):
        for j in range(m): a, b = i * N + j, i * N + (j + 1) % N; F.append([a, b, b + N, a + N]); U.append([uv(i, j), uv(i, j + 1), uv(i + 1, j + 1), uv(i + 1, j)])
    fl = lambda ix: [(V[i][0] + V[i][2] * .3, V[i][1] + V[i][2]) for i in ix]
    if cap0: ix = list(range(N))[::-1]; F.append(ix); U.append(fl(ix))
    if cap1: ix = [(len(rows) - 1) * N + j for j in range(N)]; F.append(ix); U.append(fl(ix))
    k.soft(V, F, color, surf, U, angle, [w for w in wear for _ in range(N)] if wear else None, two=two)
def my_sweep(k, path, sec, color, surf="timber", up=(0, 0, 1), scale=None, angle=48, caps=True, wear=0, closed=False):
    """A board or moulding along any curve: sec = section (a across, b along `up`). scale(t) -> (sa, sb): thicker or thinner on its way (t 0..1)."""
    n = len(path); L = [0]; rows = []; P = [0]
    for a, b in zip(path, path[1:]): L.append(L[-1] + math.dist(a, b))
    for a, b in zip(sec, sec[1:] + sec[:1]): P.append(P[-1] + math.dist(a, b))
    for i, p in enumerate(path):
        t = norm(sub(path[(i + 1) % (n - 1)] if closed else path[min(n - 1, i + 1)], path[(i - 1) % (n - 1)] if closed else path[max(0, i - 1)])); N = norm(sub(up, mul(t, dot(up, t)))); A = cross(N, t); s = scale(L[i] / L[-1]) if scale else (1, 1); rows.append([add(p, add(mul(A, a * s[0]), mul(N, b * s[1]))) for a, b in sec])
    loop(k, rows, color, surf, lambda i, j: (L[i], P[j]), angle, [wear] * n, caps and not closed, caps and not closed)
def my_top(k, O, t, color, y=0, b=.006, surf="timber", rings=0, turn=False, wear=.6, foot=None):
    """A table top or cushion board with any outline O (x, z; anticlockwise from above, starting front left) and a rounded edge. rings: finer top for soft shade under things. foot: inset of the lower edge."""
    Q = [(x, -z) for x, z in O]; m = mitre(Q); at = lambda i, d: (Q[i][0] - m[i][0] * d, Q[i][1] - m[i][1] * d); N = len(O); L = [0]
    for i in range(N): L.append(L[-1] + math.dist(O[i], O[(i + 1) % N]))
    cx, cz = sum(q[0] for q in Q) / N, sum(q[1] for q in Q) / N; lv = [(foot if foot is not None else b * .8, 0, 0), (0 if foot is None else foot * .3, b, wear), (0, t - b, wear * .5), (b * .3, t - b * .3, wear), (b, t, wear * .4)]; rows = [[(at(i, d)[0], y + h, -at(i, d)[1]) for i in range(N)] for d, h, _ in lv]; V = [p for r in rows for p in r]; W = [w for _, _, w in lv for _ in range(N)]; F, U = [], []; f = (lambda p: (p[2], p[0])) if turn else (lambda p: (p[0], -p[2]))
    for r in range(len(rows) - 1):
        for i in range(N): j = (i + 1) % N; F.append([r * N + i, r * N + j, r * N + N + j, r * N + N + i]); U.append([(L[i], lv[r][1]), (L[i + 1], lv[r][1]), (L[i + 1], lv[r + 1][1]), (L[i], lv[r + 1][1])])
    last = [(len(rows) - 1) * N + i for i in range(N)]
    for s in range(rings):
        q = 1 - (s + 1) / (rings + 1); new = []
        for i in range(N): p = V[(len(rows) - 1) * N + i]; new.append(len(V)); V.append((cx + (p[0] - cx) * q, p[1], -cz + (p[2] + cz) * q)); W.append(0)
        for i in range(N): j = (i + 1) % N; F.append([last[i], last[j], new[j], new[i]]); U.append([f(V[v]) for v in F[-1]])
        last = new
    F.append(last); U.append([f(V[v]) for v in last]); k.soft(V, F, color, surf, U, 50, W)
def my_mould(k, O, prof, color, surf="timber", angle=38, wear=.35):
    """A moulded frame round an outline O (x, y; anticlockwise from the front) with real mitres: prof = [(inset, height above the wall), ...] from outside to inside."""
    m = mitre(O); N = len(O); V = [(O[i][0] - m[i][0] * d, O[i][1] - m[i][1] * d, h) for d, h in prof for i in range(N)]; F, U, L, P = [], [], [0], [0]
    for i in range(N): L.append(L[-1] + math.dist(O[i], O[(i + 1) % N]))
    for a, b in zip(prof, prof[1:]): P.append(P[-1] + math.dist(a, b))
    for r in range(len(prof) - 1):
        for i in range(N): j = (i + 1) % N; F.append([r * N + i, r * N + j, r * N + N + j, r * N + N + i]); U.append([(L[i], P[r]), (L[i + 1], P[r]), (L[i + 1], P[r + 1]), (L[i], P[r + 1])])
    k.soft(V, F, color, surf, U, angle, [wear if 0 < r < len(prof) - 1 else 0 for r in range(len(prof)) for _ in range(N)])
def my_limb(k, pts, r, color, surf="pile", seg=12, n=5):
    """A stuffed limb: a soft roll along points with round ends. r: a list of radii along it."""
    c = curve(pts, n); L = [0]
    for a, b in zip(c, c[1:]): L.append(L[-1] + math.dist(a, b))
    at = lambda s: next(((lerp(c[i], c[i + 1], (s - L[i]) / (L[i + 1] - L[i] or 1))) for i in range(len(c) - 1) if s <= L[i + 1] + 1e-9), c[-1]); rad = lambda s: (lambda x: r[int(x)] + (r[min(len(r) - 1, int(x) + 1)] - r[int(x)]) * (x - int(x)))(min(len(r) - 1 - 1e-6, max(0, s / L[-1] * (len(r) - 1)))); S, R0, R1 = [], r[0], r[-1]
    for e in (0, .10, .32, .65): S.append((R0 * e, R0 * math.sqrt(max(0, 1 - (1 - e) ** 2)) + 1e-4))
    m = max(2, len(c) - 1); S += [(R0 + (L[-1] - R0 - R1) * i / m, None) for i in range(m + 1)]
    for e in (.65, .32, .10, 0): S.append((L[-1] - R1 * e, R1 * math.sqrt(max(0, 1 - (1 - e) ** 2)) + 1e-4))
    k.tube([at(s) for s, _ in S], [q if q is not None else rad(s) for s, q in S], color, seg, surf, keep=True)
def my_pleats(k, x, y, z, r0, r1, h, color="#EFE3C8", n=34, deep=.006, trim="#9A7B4B"):
    """A pleated lamp shade that glows in the evening."""
    a = [2 * pi * i / (2 * n) for i in range(2 * n + 1)]; ring = lambda r, yy, d: [(x + sin(t) * (r - d * (i % 2)), yy, z + cos(t) * (r - d * (i % 2))) for i, t in enumerate(a)]
    with k.having(finish="lamp", solid=False): k.sheet_([ring(r0, y, deep), ring(r1, y + h, deep * .7)], color, "linen", angle=20); k.sheet_([ring(r0 - deep * .4, y, deep), ring(r1 - deep * .4, y + h, deep * .7)], tone(color, 1.04), "linen", angle=60, flip=True)
    k.ring(x, y, z, r0 - deep * .3, .0032, trim, seg=28, tube=4, surf="linen"); k.ring(x, y + h, z, r1 - deep * .2, .0032, trim, seg=24, tube=4, surf="linen")
def my_picsheet(k, P, name, color="#FFFFFF", two=False, finish="satin", crop=(0, 0, 1, 1)):
    """A drawn picture on a bent sheet of points P[row from below][column]."""
    R, C = len(P), len(P[0]); q = k.cell(name, *crop); nn = lambda a, b: norm(cross(sub(P[a][min(C - 1, b + 1)], P[a][max(0, b - 1)]), sub(P[min(R - 1, a + 1)][b], P[max(0, a - 1)][b])))
    with k.having(finish=finish):
        for i in range(R - 1):
            for j in range(C - 1): f = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; k.poly([P[a][b] for a, b in f], [(q[0][0] + (q[1][0] - q[0][0]) * b / (C - 1), q[0][1] + (q[3][1] - q[0][1]) * a / (R - 1)) for a, b in f], color, "art", [nn(a, b) for a, b in f], two=two)
def my_magazine(k, x, y, z, ry, name, w=.090, h=.125, t=.0045, curl=.006):
    """A magazine lying flat; its lower right corner stands up a little."""
    with k.at(x, y, z, ry):
        k.box(w - .003, t, h - .003, "#E9E2D2", 0, 0, 0, b=0, surf="paper", hide="-y")
        my_picsheet(k, [[((j / 3 - .5) * w, t + .0008 + curl * (j / 3) ** 3 * (1 - i / 3) ** 2, (.5 - i / 3) * h) for j in range(4)] for i in range(4)], name)
def my_open_book(k, x, y, z, ry, w=.075, h=.105, cover="#7E3B34"):
    """A book lying open, face up."""
    with k.at(x, y, z, ry):
        k.box(w * 2 + .006, .003, h + .006, cover, 0, 0, 0, b=.001, surf="linen", hide="-y"); up = lambda u: .003 + .013 * (abs(u) ** .45) * (1 - .45 * abs(u))
        k.sheet_([[(u * w, up(u), (.5 - i) * h) for u in (-1, -.7, -.4, -.18, -.05, 0, .05, .18, .4, .7, 1)] for i in (0, 1)], "#EFE8D8", "jersey", angle=60)
        with k.having(finish="dull"):
            for s in (-1, 1): k.poly([(s * u * w, .003, h / 2) for u in (0, .4, 1)] + [(s * u * w, up(u), h / 2) for u in (1, .7, .4, .18, .05)], [(0, 0)] * 8, "#D9D0BC", "paper", (0, 0, 1))
            for s in (-1, 1):
                for i in range(7): xx = s * w * .56; k.box(w * (.62 if i != 6 else .35), .0004, .0022, "#8C8273", xx - (0 if i != 6 else w * .13), up(.56) + .0006, (-.36 + i * .115) * h, b=0, hide="-y", rz=-s * .055)
def my_glasses(k, x, y, z, ry, s=1, color="#3A2A22"):
    with k.at(x, y, z, ry, s=s):
        for q in (-1, 1): k.ring(q * .0165, .013, 0, .0125, .0014, color, axis="z", seg=12, tube=4); k.tube([(q * .029, .015, 0), (q * .030, .015, -.028), (q * .027, .004, -.050)], .0012, color, 4)
        k.tube([(-.005, .016, 0), (0, .018, .001), (.005, .016, 0)], .0013, color, 4)
def my_tips(k, pts, h=.020, r=.0105, color=BRASS):
    """Brass shoes on the feet: pts = [(x, z of the foot, lean x, lean z per unit of height)]."""
    for x, z, lx, lz in pts: k.tube([(x, 0, z), (x + lx * h, h, z + lz * h)], [r * .92, r * 1.05], color, 12, keep=True)
def my_tuft(k, H, w, color, nx, ny, y0=0, deep=.020, m=4, surf="jersey", button=None, br=.0052, x0=None):
    """Buttoned upholstery on a face: diamonds between buttons. H(x) -> height of the upper edge over y0. nx, ny: half diamonds across and up."""
    A, B = w / nx, 1 / ny; C, R = nx * m, ny * m; P = []
    for i in range(R + 1):
        row = []
        for j in range(C + 1):
            u, v = j / m, i / m; x = -w / 2 + u * A; f = (abs(sin(pi * (u + v) / 2)) * abs(sin(pi * (u - v) / 2))) ** .42; e = min(1, min(j, C - j) / (m * .55)) ** .5 * min(1, min(i, R - i) / (m * .55)) ** .5; row.append((x, y0 + H(x) * v * B, .004 + deep * (.30 + .70 * f) * (.25 + .75 * e)))
        P.append(row)
    k.sheet_(P, color, surf, [[(j / m * A, i / m * .06) for j in range(C + 1)] for i in range(R + 1)], angle=70)
    for a in range(1, nx):
        for b in range(1, ny):
            if (a + b) % 2 == 0: x = -w / 2 + a * A; k.ball(br, button or tone(color, .9), x, y0 + H(x) * b * B, .004 + deep * .34, sz=.7, seg=7, surf="jersey")
def my_firm(k, a, b):
    """Copies of the faces a..b that only stop falling cloth; take them away with del k.polys[c:d] afterwards. Returns (c, d)."""
    c = len(k.polys); k.polys += [q[:7] + (True,) + q[8:] for q in k.polys[a:b]]; return c, len(k.polys)
def my_duvet(k, w, d, x, y, z, color, pads=(4, 4), top=.045, inner=None, nx=34, stiff=.8, hem=.012, surf="jersey", quilt=1.0, on=.92, **o):
    """A filled cover: real cloth falls over soft pads which are taken away again. on: width of the bed under it; y: top of the mattress. Returns the first and last face."""
    c = len(k.polys); cx, cz = on / pads[0], d / pads[1]
    for i in range(pads[0]):
        for j in range(pads[1]): k.ball(1, color, x - on / 2 + cx * (i + .5), y, z - d / 2 + cz * (j + .5), sx=cx * .66, sy=top * (.92 + .16 * rnd(i * 3 + j * 7)) * quilt, sz=cz * .66, seg=12, half=True)
    k.box(on, top * .62, d, color, x, y, z, b=.012, hide="-y"); e = len(k.polys); Q = k.drape(w, d, x, y + top + .02, z, color, surf=surf, nx=nx, hem=hem, stiff=stiff, **o); g = len(k.polys); del k.polys[c:e]; return c, c + g - e, Q
def my_vessel(k, prof, color, x, y, z, seg=20, finish="china"): k.turned(prof, color, x, y, z, seg, finish=finish)
def my_cup(k, x, y, z, color="#E7DFCF", ry=0, drink="#6B4128"):
    """A tea cup on its saucer."""
    with k.at(x, y, z, ry): k.turned([(.013, 0), (.016, .002), (.031, .006), (.033, .008), (.030, .0085), (.014, .005), (0, .005)], color, seg=20); k.turned([(.010, .005), (.012, .007), (.020, .018), (.0225, .031), (.0205, .031), (.018, .025)], color, seg=18); k.disc(.0185, drink, 0, .0265, 0, 14); k.tube(curve([(.020, .028, 0), (.031, .028, 0), (.030, .016, 0), (.018, .013, 0)], 3), .0021, color, 6)

# ---------- the living room ----------
@piece("ecksofa", "wohnzimmer", at=(.32, 0, -.74, 0))
def ecksofa(k):
    """The dear one: a deep corner sofa in grey herringbone on a walnut plinth, its side sweeping down to the long seat."""
    C, D, W = "#8D8E8C", "#5E6266", "#6E4A34"
    for x, z in ((-.49, .175), (-.49, -.17), (.13, .175), (.24, .62), (.535, .62), (.535, -.17)): k.leg(x, z, .048, W, .0150, lean=((.006 if x > .2 else -.006), .006 if z > 0 else -.006)); k.tube([(x + (.006 if x > .2 else -.006), 0, z + (.006 if z > 0 else -.006)), (x + (.004 if x > .2 else -.004), .016, z + (.004 if z > 0 else -.004))], [.0100, .0112], BRASS, 10, keep=True)
    k.board(.70, .024, .392, W, -.180, .046, .010, b=.005); k.board(.400, .024, .845, W, .372, .046, .230, b=.005)   # plinth of walnut
    k.softbox(.690, .074, .400, C, -.190, .070, .012, r=.016, puff=.004, surf="tweed", n=2, cs=1, hide="-z-y+x"); k.softbox(.405, .074, .862, C, .370, .070, .232, r=.016, puff=.004, surf="tweed", n=2, cs=1, hide="-z-y-x")
    k.softbox(1.010, .388, .100, C, -.010, .100, -.176, r=.036, puff=.010, surf="tweed", n=3, cs=2, hide="-y-z", shape=lambda x, y, z: (x, y, z - .022 * max(0, y + .05)))
    side = curve([(-.300, .0), (.225, .0), (.232, .20), (.230, .345), (.205, .384), (.150, .392), (.040, .378), (-.060, .325), (-.140, .245), (-.215, .188), (-.270, .180), (-.300, .160)], 3); side = [p for p in side if p[1] >= 0]
    k.upholster(side, .086, C, .570, .072, .000, "tweed", e=.012, puff=.005, piping=D, ry=pi / 2, back=True)   # the sweeping side
    arm = [(-.040, 0), (.040, 0)] + [(.043 * cos(pi * i / 6), .165 + .034 * sin(pi * i / 6)) for i in range(7)]; k.upholster(arm, .400, C, -.505, .072, .012, "tweed", e=.011, puff=.004, piping=D)
    for x, dent in ((-.307, .9), (.012, .4)): k.cushion(.314, .096, .330, C, x, .140, .040, surf="tweed", dent=dent, crown=.022, n=5, cord=D)
    k.cushion(.336, .096, .765, C, .346, .140, .262, surf="tweed", dent=.5, crown=.020, n=5, cord=D)
    for x, a, dent in ((-.305, .02, .7), (.020, -.02, .3), (.345, .0, .5)): k.cushion(.312, .100, .235, tone(C, 1.05), x, .268, -.062, surf="tweed", rx=1.28, ry=a, crown=.030, dent=dent, n=4, cord=D)
    k.pillow(.200, .195, "#456057", -.385, .243, .070, t=.105, n=8, surf="corduroy", ry=.42, rx=-.34); k.pillow(.170, .165, "#B98A45", -.245, .243, .100, t=.085, n=8, surf="jersey", ry=.12, rx=-.50); k.pillow(.190, .185, "#FFFFFF", .440, .245, .070, t=.090, n=8, pic="ticking", back="#D8D2C4", ry=-.62, rx=-.36, repeat=2)
    k.drape(.300, .440, .345, .272, .560, "#E3D8C2", surf="wool", nx=14, frames=52, stiff=2.0, hem=.0045, fringe=.024, keep=.006, pin=("row=0.65",))

@piece("teppich", "wohnzimmer", at=(.25, 0, -.18, 0), flat=True)
def teppich(k):
    """An old carpet from grandmother's flat: red, blue and gold, worn soft, its edges no longer quite straight."""
    W, D, N, M = 1.25, .85, 6, 5; edge = lambda x, z: (x + .0035 * sin(z * 17 + 1), .0085 + .0016 * sin(x * 9 + z * 5) + .0012 * sin(x * 21), z + .0040 * sin(x * 11))
    with k.having(flat=1, solid=False, finish="pile"):
        X, Y, cw, ch = k.cell("rug")[3] + k.cell("rug")[1]; cw, ch = cw - X, ch - Y
        for sx in (-1, 1):
            for sz in (-1, 1):
                for i in range(N):
                    for j in range(M):
                        f = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; P = [edge(sx * W / 2 * (1 - a / N), sz * D / 2 * (1 - b / M)) for a, b in f]
                        k.poly(P, [(X + cw * a / N, Y + ch * b / M) for a, b in f], "#FFFFFF", "art", (0, 1, 0))
        ring = [edge(-W / 2 + W * i / 14, D / 2) for i in range(14)] + [edge(W / 2, D / 2 - D * i / 10) for i in range(10)] + [edge(W / 2 - W * i / 14, -D / 2) for i in range(14)] + [edge(-W / 2, -D / 2 + D * i / 10) for i in range(10)]; k.cord([(p[0], .0062, p[2]) for p in ring], .0060, "#4A3230", "linen", 6)
        for s in (-1, 1): P = [edge(-W / 2 + W * i / 24, s * D / 2) for i in range(25)]; k.fringe([(p[0], .0075, p[2] + s * .003) for p in P], [norm((.10 * sin(i * 2.1), -.10, s)) for i in range(25)], .040)

@piece("couchtisch", "wohnzimmer", at=(.15, 0, -.13, 0))
def couchtisch(k):
    """Walnut, fifties: a soft-cornered top, splayed legs, a rack of slats for the magazines. Tea for two."""
    C = "#80573C"; my_top(k, k.outline(.520, .340, .060, 6, bow=-.012), .024, C, .211, b=.008, rings=3)
    for s in (-1, 1): k.board(.400, .026, .012, C, 0, .186, s * .112, b=.003); k.board(.012, .026, .220, C, s * .200, .186, 0, b=.003)
    for sx in (-1, 1):
        for sz in (-1, 1): k.leg(sx * .196, sz * .110, .208, C, .0165, lean=(sx * .030, sz * .018))
    my_tips(k, [(sx * .226, sz * .128, -sx * .144, -sz * .087) for sx in (-1, 1) for sz in (-1, 1)], .022, .0112)
    for s in (-1, 1): k.tube([(s * .213, .088, -.120), (s * .213, .088, .120)], .0062, C, 8, "timber", keep=True)
    for i in range(7): z = -.099 + i * .033; k.bar((-.219, .0975, z), (.219, .0975, z), .014, .0075, C, "timber", (0, 1, 0), .002, 0, caps="flat", keep=True)
    my_magazine(k, -.070, .102, .010, .10, "mag1", .10, .14, .010, 0); my_magazine(k, -.060, .112, .006, -.12, "mag0", .10, .14, .006, .004); k.box(.060, .020, .046, "#8A6A48", .130, .102, -.030, b=.004, surf="wicker")
    t = .2355; my_magazine(k, -.150, t, .055, .42, "mag1"); my_glasses(k, -.150, t + .0065, .052, -.5)
    with k.at(.045, t, -.060, ry=.6):   # the tea pot
        G = "#5F7F7E"; k.turned([(.022, 0), (.026, .003), (.041, .018), (.046, .034), (.041, .050), (.026, .061), (.021, .062)], G, seg=24); k.turned([(.0225, .061), (.020, .066), (.010, .071), (.0035, .073), (.0065, .079), (.005, .084), (0, .086)], G, seg=18)
        k.tube(curve([(.036, .022, 0), (.058, .030, 0), (.066, .048, 0), (.078, .058, 0)], 4), [.0105, .0090, .0065, .0055], G, 10, keep=True); k.tube(curve([(-.036, .052, 0), (-.062, .058, 0), (-.070, .038, 0), (-.042, .020, 0)], 4), .0042, "#A98455", 8, keep=True)
    my_cup(k, .150, t, .040, ry=.8); my_cup(k, .185, t, -.075, "#5F7F7E", ry=2.4)

@piece("sessel", "wohnzimmer", at=(.98, 0, .22, -pi / 2 - .35))
def sessel(k):
    """A small shell armchair from the fifties in golden velvet: round padded channels, seen from behind most of the time."""
    C = "#BC8F45"; nc, m = 11, 4; R, zc, zf = .172, -.012, .188; La = zf - zc; LL = 2 * La + pi * R; n = nc * m; T_ = []
    for i in range(n + 1):
        s = LL * i / n; q = i / m % 1; pf = abs(sin(pi * q)) ** .62
        if s < La: p, nn = (R, zf - s), (1, 0)
        elif s > LL - La: p, nn = (-R, zc + (s - (LL - La))), (-1, 0)
        else: a = (s - La) / R; p, nn = (R * cos(a), zc - R * sin(a)), (cos(a), -sin(a))
        c = 1 - abs(2 * s / LL - 1); h = .292 + .158 * smooth((c - .16) / .70) + .013 * pf; T_.append((s, p, nn, h, .0105 * pf, 1.0, 0))
    s0, p0, n0, h0, _, _, _ = T_[0]; s1, p1, n1, h1, _, _, _ = T_[-1]; T_ = [(-.014, (p0[0], p0[1] + .014), n0, h0 - .022, 0, .45, 0), (-.007, (p0[0], p0[1] + .010), n0, h0 - .008, 0, .80, 0)] + T_ + [(s1 + .007, (p1[0], p1[1] + .010), n1, h1 - .008, 0, .80, 0), (s1 + .014, (p1[0], p1[1] + .014), n1, h1 - .022, 0, .45, 0)]
    sec = lambda h, f: [(.021, .064), (.029, .078), (.030 + f, .5 * h), (.028 + f, h - .050), (.021 + f * .6, h - .016), (.006, h), (-.012, h - .004), (-.024 - f * .4, h - .026), (-.029 - f, h - .070), (-.028 - f * .6, .150)]; rows = []; vs = []
    for r in range(10): rows.append([(p[0] + nn[0] * (sec(h, f)[r][0] * g + .024 * (sec(h, f)[r][1] / .45) ** 2), sec(h, f)[r][1], p[1] + nn[1] * (sec(h, f)[r][0] * g + .024 * (sec(h, f)[r][1] / .45) ** 2)) for s, p, nn, h, f, g, _ in T_])
    v = 0
    for r in range(10): v += math.dist(rows[r][20], rows[r - 1][20]) if r else 0; vs.append(v)
    k.sheet_(rows, C, "corduroy", [[(t[0], vs[r]) for t in T_] for r in range(10)], angle=64)
    for e in (0, -1): f = [rows[r][e] for r in range(10)]; k.poly(f, [(p[0], p[1] / .22) for p in f], C, "corduroy", (0, 0, 1))
    k.cord([(p[0] + nn[0] * .024, .066, p[1] + nn[1] * .024) for _, p, nn, _, _, _, _ in T_[1:-1]], .0045, tone(C, .72), "linen", 5, closed=False)
    k.softbox(.320, .090, .350, C, 0, .064, .012, r=.022, puff=.004, surf="corduroy", n=2, cs=1, hide="-y-z-x+x"); k.cushion(.308, .078, .330, tone(C, 1.06), 0, .150, .030, surf="corduroy", dent=.8, crown=.026, n=5, r=.04)
    for sx in (-1, 1):
        for sz in (-1, 1): k.leg(sx * .135, sz * .125 - .006, .068, NUT, .0150, lean=(sx * .016, sz * .016))
    k.drape(.215, .430, .030, .486, -.196, "#FFFFFF", start=lambda u, v: (lambda t: ((u - .5) * .215, -max(0, abs(t) - .036) * .97 - (min(1, abs(t) / .036)) ** 2 * .006, (1 if t > 0 else -1) * (min(abs(t), .036) + max(0, abs(t) - .036) * .22)))((.30 - v) * .43), pin=("row=0.3",), pic="patchwork", repeat=2, nx=12, frames=52, stiff=1.6, hem=.0042, keep=.006)
    k.book(-.196, .328, .115, .016, .098, .070, 4, lie=True, ry=1.3)

@piece("schaukelstuhl", "wohnzimmer", at=(.98, 0, .22, -pi / 2 - .35))
def schaukelstuhl(k):
    """Grandmother's rocking chair: turned spindles, a carved top rail, worn arms; the knitting still lies on the seat."""
    C = "#7E4F31"; R, yc = .56, .572; pr = lambda x, a, dy=0: (x, yc - (R - dy) * cos(a), R * sin(a) - .006); turned = lambda p, q, r, prof=None, seg=9: k.tube([lerp(p, q, t) for t, _ in prof or TP], [r * a for _, a in prof or TP], C, seg, "timber", keep=True); TP = [(0, .62), (.05, .75), (.12, .62), (.20, .95), (.34, 1.12), (.46, .80), (.50, 1.05), (.54, .80), (.70, 1.0), (.88, .78), (.93, .95), (1, .75)]
    for s in (-1, 1):
        x = s * .168; my_sweep(k, [pr(x + s * .004 * (i / 12), -.335 + .80 * i / 12) for i in range(13)], rr(.020, .026, .006), C, up=(0, 1, 0), scale=lambda t: (1, .70 + .30 * min(1, 5 * t, 5 * (1 - t))), wear=.4)   # rockers
        turned(pr(x, .245, .012), (s * .132, .250, .108), .0125); turned(pr(x, -.235, .012), (s * .128, .250, -.108), .0125); turned((s * .152, .135, -.120), (s * .153, .135, .125), .0075, [(0, .7), (.3, 1), (.5, 1.25), (.7, 1), (1, .7)], 8)
        turned((s * .142, .262, -.132), (s * .172, .640, -.176), .0118); turned((s * .160, .262, .095), (s * .186, .428, .100), .0105)
        my_sweep(k, curve([(s * .157, .440, -.150), (s * .174, .444, -.060), (s * .188, .436, .050), (s * .194, .424, .125), (s * .194, .408, .140)], 4), rr(.036, .015, .006), C, up=(0, 1, 0), scale=lambda t: (.62 + .55 * smooth(t * 1.3), 1), wear=.7)   # arms
    turned((-.150, .135, 0), (.150, .135, 0), .0078, [(0, .7), (.25, 1), (.44, .8), (.5, 1.35), (.56, .8), (.75, 1), (1, .7)], 8)
    my_top(k, [(-.150, .150), (-.075, .164), (0, .168), (.075, .164), (.150, .150), (.182, .115), (.184, .040), (.168, -.060), (.155, -.120), (.120, -.150), (.045, -.162), (-.045, -.162), (-.120, -.150), (-.155, -.120), (-.168, -.060), (-.184, .040), (-.182, .115)], .028, C, .236, b=.010, rings=1)
    zt = lambda x: -.176 - .030 * (1 - (x / .175) ** 2)
    for i in range(6): x = -.108 + i * .0432; turned((x * .86, .262, -.146), (x, .648, zt(x)), .0066, [(0, .8), (.15, .75), (.38, 1.25), (.55, .8), (1, .7)], 7)
    my_sweep(k, [(x, .664 + .012 * cos(x / .20 * pi / 2) ** 2, zt(x)) for x in (-.206 + .412 * i / 14 for i in range(15))], rr(.017, .062, .007), C, up=(0, 1, 0), scale=lambda t: (1, .62 + .56 * sin(pi * t) ** .7 + .06 * cos(2 * pi * t * 3) * sin(pi * t)), wear=.6)   # the carved top rail
    k.cushion(.292, .034, .268, "#96483C", 0, .264, .012, surf="tweed", dent=.8, crown=.020, n=5, r=.045, cord="#6E3128")
    k.throw(.175, .500, -.070, .716, -.203, "#7F937F", half=.014, over=.36, surf="wool", nx=12, frames=52, stiff=2.0, hem=.0045, fringe=.026, keep=.006)
    k.ball(.029, "#C9A04E", .070, .330, .020, seg=12, surf="wool"); k.tube([(.040, .325, .050), (.120, .372, -.030)], .0021, "#D9C39A", 5); k.tube([(.050, .372, -.020), (.112, .324, .055)], .0021, "#D9C39A", 5)

@piece("stehlampe", "wohnzimmer", at=(-1.04, 0, -.86, 0))
def stehlampe(k):
    """Walnut and brass, with a pleated shade and a little chain to pull."""
    k.lathe([(.100, 0), (.104, .005), (.100, .012), (.070, .018), (.040, .028), (.024, .034)], BRASS, 30, surf="metal", cap=False)
    k.lathe([(.022, .032), (.026, .038), (.026, .046), (.014, .058), (.013, .075), (.023, .120), (.027, .165), (.022, .215), (.013, .255), (.012, .270), (.019, .280), (.019, .290), (.013, .300), (.0125, .420), (.016, .428), (.016, .438), (.010, .446)], "#7A5038", 16, surf="timber", cap=False)
    for y in (.052, .264, .444): k.ring(0, y, 0, .0140, .0032, BRASS, seg=14, tube=5)
    k.tube([(0, .44, 0), (0, .872, 0)], .0066, BRASS, 10); k.lathe([(.009, .862), (.016, .868), (.017, .884), (.011, .892), (.010, .905)], BRASS, 14, surf="metal", cap=False)
    for a in range(3): t = a * 2 * pi / 3 + .4; k.tube([(sin(t) * .012, .886, cos(t) * .012), (sin(t) * .122, .872, cos(t) * .122)], .0022, BRASS, 4)
    my_pleats(k, 0, .862, 0, .1365, .078, .188)
    with k.having(finish="bulb"): k.ball(.024, "#FFF0CC", 0, .930, 0, sy=1.2, seg=10)
    k.tube([(.042, .880, .036), (.044, .770, .038)], .0014, BRASS, 4, keep=True); k.ball(.0062, BRASS, .044, .766, .038, seg=8); k.light(0, .95, 0, 1.0)

@piece("fernseher", "wohnzimmer", at=(-1.03, 0, .52, pi / 2))
def fernseher(k):
    """A slim television on a walnut sideboard with slatted doors; the console is still switched on."""
    C, F = "#7C543A", "#B78D5E"; W, D = .84, .310
    for sx in (-1, 1):
        for sz in (-1, 1): k.leg(sx * .355, sz * .105, .058, C, .0150, lean=(sx * .012, sz * .010))
    my_tips(k, [(sx * .367, sz * .115, -sx * .2, -sz * .17) for sx in (-1, 1) for sz in (-1, 1)], .016, .0104)
    my_top(k, k.outline(W, D + .014, .030, 4), .022, C, .238, b=.007, rings=2); my_top(k, k.outline(W, D + .010, .030, 4), .020, C, .056, b=.006)
    for x in (-.408, .408, -.142, .142): k.board(.020 if abs(x) > .3 else .014, .166, D - .012, C, x, .074, 0, vert=True)
    k.box(.80, .164, .010, "#4F3626", 0, .075, -.140, b=0, surf="timber"); k.board(.272, .010, D - .040, C, 0, .152, -.010)
    with k.at(0, 0, D / 2 - .022):
        for s in (-1, 1): k.panel(s * .275, .157, .254, .160, F, .014, kind="slats", surf="timber", rail=.016); k.knob(s * .160, .157, .014, BRASS, .0075)
    k.softbox(.150, .030, .110, "#ECE8DF", -.030, .164, .045, r=.007, puff=0, surf="painted", n=1, cs=1); k.box(.030, .003, .003, "#7FB4D8", -.062, .176, .101, b=0)   # the console
    x = -.118
    for i, (t, c) in enumerate(((.008, 3), (.010, 0), (.007, 15), (.011, 12), (.008, 10), (.010, 1), (.008, 6), (.012, 8))): k.book(x + t / 2, .077, .110, t, .062 - .006 * rnd(i), .085, c); x += t + .0012
    k.pillow  # (nothing else on the shelf: the doors hide the cables)
    k.box(.742, .420, .020, "#26282C", 0, .322, -.062, b=.0045, surf="painted"); k.box(.50, .30, .022, "#202225", 0, .37, -.082, b=.008)   # the screen
    with k.having(finish="screen", solid=False): k.pic(0, .338, .722, .396, "tv", -.0512)
    k.box(.034, .0022, .002, "#8A9096", 0, .3285, -.0508, b=0)
    for s in (-1, 1): k.tube(curve([(s * .245, .266, .020), (s * .225, .288, -.030), (s * .215, .335, -.060)], 4), .0050, "#2C2E33", 6, keep=True); k.tube(curve([(s * .245, .266, -.125), (s * .228, .284, -.090), (s * .215, .330, -.064)], 4), .0050, "#2C2E33", 6, keep=True)
    t = .2605; k.softbox(.026, .010, .088, "#2B2D31", .250, t, .092, r=.0045, puff=0, surf="painted", n=1, cs=1, ry=.55); k.ball(.0036, "#B4483A", .234, t + .0105, .064, sy=.5, seg=6)   # remote control
    with k.at(-.170, t, .090, ry=-.35):   # game pad
        G = "#E6E2D8"; k.softbox(.052, .016, .034, G, 0, .002, 0, r=.008, puff=.001, surf="painted", n=1, cs=1)
        for s in (-1, 1): my_limb(k, [(s * .024, .010, -.006), (s * .034, .009, .010), (s * .037, .007, .024)], [.0105, .0095, .0070], G, "painted", 8, 2); k.ball(.0050, "#3A3C42", s * .012, .0205, .006, sy=.8, seg=7)
        for a, c in ((0, "#6FA07C"), (1, "#C9A04E"), (2, "#B4584A"), (3, "#5F86A8")): k.ball(.0026, c, .028 + .006 * cos(a * pi / 2), .0195, -.005 + .006 * sin(a * pi / 2), seg=6)
    with k.at(-.372, t, .070): s = k.pottery(0, 0, 0, .028, .038, "#D8CDB8", "painted", finish="china"); k.ball(.021, "#6E8F62", 0, s + .018, 0, sy=1.25, seg=12, surf="corduroy"); k.ball(.010, "#7D9C6E", .018, s + .034, .004, sy=1.3, seg=8, surf="corduroy"); k.ball(.0045, "#C96A5E", 0, s + .046, 0, seg=6)
    k.light(0, .53, .10, .30, "#A8C2EA")

@piece("bild", "wohnzimmer", at=(.32, 0, -1, 0), flat=True)
def bild(k):
    """The lake in the mountains, painted on canvas, in a walnut frame with a gold slip, hanging from a cord."""
    with k.at(0, .910, 0):
        my_mould(k, rect(.520, .380), [(0, 0), (0, .017), (.003, .022), (.010, .025), (.017, .023), (.022, .017), (.030, .0155), (.034, .0165), (.040, .0140), (.044, .0085)], "#6E4931"); my_mould(k, rect(.436, .296), [(0, .008), (0, .0125), (.004, .0135), (.008, .0110), (.011, .0070)], GOLD, "metal")
        P = [[((j / 6 - .5) * .418, (i / 4 - .5) * .278, .0072 + .0010 * sin(j * 1.9 + i)) for j in range(7)] for i in range(5)]; my_picsheet(k, P, "painting", finish="satin")
        for s in (-1, 1): k.tube([(s * .125, .188, .010), (0, .262, .012)], .0017, "#8A7554", 4, keep=True)
        k.ball(.0075, BRASS, 0, .264, .012, seg=10); k.disc_(.009, BRASS, 0, .264, .001, 12)

@piece("pflanze", "wohnzimmer", at=(-1.03, 0, -.25, 0))
def pflanze(k):
    """A big-leaved plant somebody looks after: the watering can stands ready."""
    k.lathe([(.075, 0), (.092, .004), (.096, .014), (.090, .016), (.078, .008), (.02, .007)], "#A85F42", 24, surf="clay", cap=False); s = k.pottery(0, .008, 0, .084, .152, "#B26A4A"); r = k.R
    stems = 13
    for i in range(stems):
        t = i / (stems - 1); a = i * 2.39996 + .5; out = .020 + .108 * (1 - t) ** .8 + .016 * r.random(); top = s + .115 + .235 * t ** .9 + .020 * r.random(); wall = .72 if cos(a) * out < -.05 or sin(a) > 2 else 1; e = (cos(a) * out * wall, top, sin(a) * out); b = (cos(a) * .018, s, sin(a) * .018); c = curve([b, (cos(a) * (.018 + out * .25), s + (top - s) * .55, sin(a) * (.018 + out * .25)), e], 5)
        k.tube(c, [.0052, .0042, .0032], "#6F8A4C", 6, "painted", keep=True); L = .150 - .035 * t + .015 * r.random(); L *= .80 if cos(a) < -.3 else 1; k.leafblade(e, (cos(a), .50 + .65 * t, sin(a)), L, L * .66, mixc("#3E6A44", "#7FA257", .12 + .50 * t * r.random()), bend=1.25, fold=.20, n=6, shape=1)
        k.tube([e, add(e, mul(norm((cos(a), .5 + .65 * t, sin(a))), L * .5))], [.0022, .0008], "#9DB777", 4, "painted", keep=True)
    with k.at(.150, 0, .085, ry=-.55):   # the watering can
        E = "#7D97A0"; k.turned([(.036, 0), (.038, .003), (.036, .052), (.030, .064), (.031, .067), (.026, .067), (.026, .058)], E, seg=20, finish="satin"); k.tube(curve([(.030, .016, 0), (.056, .040, 0), (.076, .074, 0)], 4), [.0070, .0052, .0044], E, 8, keep=True)
        with k.at(.076, .074, 0, rz=-.75): k.lathe([(.0045, 0), (.0125, .010), (.0125, .013), (0, .0145)], E, 12, cap=False)
        k.tube(curve([(-.032, .018, 0), (-.060, .040, 0), (-.052, .078, 0), (-.018, .092, 0), (.020, .066, 0)], 4), .0036, E, 6, keep=True)
