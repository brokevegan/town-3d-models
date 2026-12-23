"""Living room and bedroom: furniture and the shell of the bedroom. The helpers at the top (my_...) belong to this file; designs further down."""
import math
from rkit import *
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
            if (a + b) % 2: continue
            x = -w / 2 + a * A
            with k.at(x, y0 + H(x) * b * B, .004 + deep * .26, rx=pi / 2): k.lathe([(br * 1.2, 0), (br, br * .55), (0, br * .75)], button or tone(color, .9), 6, surf="jersey", cap=False)
def my_solid(k, a, b=None):
    """From now on the faces a..b stop falling cloth and throw soft shade into their own folds."""
    b = len(k.polys) if b is None else b; k.polys[a:b] = [q[:7] + (True,) + q[8:] for q in k.polys[a:b]]
def my_fringe(k, pts, ln, color, n=(0, .3, 1), lean=.05): my_tassels(k, pts, ln, color, (0, -1, lean * n[2]), n, .0085, True, "wool")

def my_hang(k, w, d, x, y, z, color, half, over=.35, slope=(0, 0), surf="wool", n=14, m=18, fringe=.024, seed=1, amp=.007, narrow=.10, hem=.0042):
    """A cloth hanging over a rail along local x (y: its top edge), worked out by hand: it hangs straight down in a few folds. over: part in front (+z).
    slope: how far the thing under it comes forward (front, back) per unit of height, so that nothing pokes through."""
    P, a, b = [], over * d, (1 - over) * d
    for i in range(m + 1):
        t = -b + d * i / m; s = 1 if t > 0 else -1; q = abs(t); r = half * 1.5; h = max(0, q - r); v = h / max(a, b); row = []
        for j in range(n + 1):
            u = j / n - .5; f = (sin(u * 15 + seed * 2.1 + s) + .5 * sin(u * 27 + seed)) * amp * min(1, h / .10); zz = (half + .005) * sin(min(1, q / r) * pi / 2) + h * (slope[0] if s > 0 else slope[1]) + .5 * abs(f) + .010 * v
            row.append((x + u * w * (1 - narrow * v) + .004 * sin(t * 25 + seed), y + .004 - (0 if h else .006 * (q / r) ** 2) - (h + .006 if h else 0) + .003 * sin(u * 6 + seed) * v, z + s * zz + (f if h else 0)))
        P.append(row)
    P = P[::-1]; Q = P[::-1]; e = len(k.polys); k.sheet_(Q, color, surf, two=True, angle=89, flip=True); k.cord([p for p in Q[0]] + [r[-1] for r in Q[1:-1]] + [p for p in Q[-1][::-1]] + [r[0] for r in Q[1:-1][::-1]], hem, tone(color, .92), "linen", 4)
    if fringe: my_fringe(k, Q[0], fringe, tone(color, 1.12), (0, .3, -1)); my_fringe(k, Q[-1], fringe, tone(color, 1.12), (0, .3, 1))
def my_duvet(k, w, d, x, y, z, color, pads=(4, 4), top=.045, nx=34, stiff=.8, hem=.012, surf="jersey", on=.92, quilt=None, **o):
    """A filled cover: real cloth falls over soft pads which are taken away again. on: width of the bed under it; y: top of the mattress. Returns the first face and the points."""
    c = len(k.polys); cx, cz = on / pads[0], d / pads[1]
    for i in range(pads[0]):
        for j in range(pads[1]): k.ball(1, color, x - on / 2 + cx * (i + .5), y, z - d / 2 + cz * (j + .5), sx=cx * .66, sy=top * (.90 + .22 * rnd(i * 3 + j * 7)), sz=cz * .66, seg=12, half=True)
    k.box(on, top * .42, d, color, x, y, z, b=.012, hide="-y"); e = len(k.polys); Q = k.drape(w, d, x, y + top + .02, z, color, surf=surf, nx=nx, hem=hem, stiff=stiff, **o); del k.polys[c:e]
    if quilt:   # stitched lines: the filling stands up between them. quilt: (points per field, height, "square" or "diamond", flat strip at the upper end)
        m, up, kind, flat = quilt; del k.polys[c:]; N = len(Q) - 1; g = lambda a, b: Q[max(0, min(N, a))][max(0, min(nx, b))]; P, A = [], []; y0 = max(r[nx // 2][1] for r in Q)
        for i in range(N + 1):
            row, sh = [], []
            for j in range(nx + 1):
                a, b = j / m, i / m; f = (abs(sin(pi * a) * sin(pi * b)) if kind == "square" else abs(sin(pi * (a + b) / 2) * sin(pi * (a - b) / 2))) ** .5; e = smooth((d * (N - i) / N - flat) / .03)
                nn = norm(cross(sub(g(i - 1, j), g(i + 1, j)), sub(g(i, j + 1), g(i, j - 1)))); row.append(add(Q[i][j], mul(nn, up * (f - .35 * max(0, nn[1])) * e + .0005))); sh.append((1 - .46 * (1 - f) * e) * (.60 + .40 * smooth(1 - (y0 - Q[i][j][1]) / .20)))
            P.append(row); A.append(sh)
        Q = P; k.sheet_(Q, color, surf, [[(j / nx * w, i / N * d) for j in range(nx + 1)] for i in range(N + 1)], two=True, angle=89)
        if len(k.polys) - c == N * nx:   # our own soft shade: the seams must read from across the room
            for i in range(N):
                for j in range(nx):
                    q = list(k.polys[c + i * nx + j]); q[6] = [A[a][b] for a, b in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))]
                    if kind != "square" and (i + j + 1) % (2 * m) == 0:   # split this field along its seam
                        for t in (2, 3, 4, 6): q[t] = list(q[t][1:]) + [q[t][0]]
                    k.polys[c + i * nx + j] = tuple(q)
    my_solid(k, c); return c, Q
def my_cup(k, x, y, z, color="#E7DFCF", ry=0, drink="#6B4128"):
    """A tea cup on its saucer."""
    with k.at(x, y, z, ry): k.turned([(.013, 0), (.016, .002), (.031, .006), (.033, .008), (.030, .0085), (.014, .005), (0, .005)], color, seg=20); k.turned([(.010, .005), (.012, .007), (.020, .018), (.0225, .031), (.0205, .031), (.018, .025)], color, seg=18); k.disc(.0185, drink, 0, .0265, 0, 14); k.tube(curve([(.020, .028, 0), (.031, .028, 0), (.030, .016, 0), (.018, .013, 0)], 3), .0021, color, 6)

# ---------- second round: finer surfaces, softer shapes ----------
def my_finer(k, a, fu, fv=None, only=None):
    """The weave, fur or grain of everything drawn since a becomes finer (2 = half the size). fu along the grain, fv across it."""
    fv = fv or fu
    for i in range(a, len(k.polys)):
        q = k.polys[i]
        if q[1] not in ("art", "cut", "leaf", "glass") and (not only or q[1] == only): k.polys[i] = q[:4] + ([(u * fu, v * fv) for u, v in q[4]],) + q[5:]
def my_wood(k, a, fu=.62, fv=2): my_finer(k, a, fu, fv, "timber")   # long, fine, straight grain: good furniture instead of a plank
def my_upright(k, a):
    """Turned wood: the grain of a lathe runs round it; here it runs up the leg as in real wood."""
    for i in range(a, len(k.polys)):
        q = k.polys[i]
        if q[1] == "timber": k.polys[i] = q[:4] + ([(v, u) for u, v in q[4]],) + q[5:]
def my_shade(k, a, f):
    """Soft shade of our own for everything drawn since a: f(point) -> 0..1 (point in the frame of the piece)."""
    inv = lambda p: tuple(dot(sub(p, k.m.o), A) for A in (k.m.X, k.m.Y, k.m.Z))
    for i in range(a, len(k.polys)): q = k.polys[i]; k.polys[i] = q[:6] + ([max(.12, min(1, f(inv(p)))) for p in q[2]],) + q[7:]
def my_outline(w, d, r=.03, n=6, c=6, bow=0, sup=1.0):
    """Like k.outline, with c steps in every corner instead of three: no corners to see close up."""
    out = []; C = [(-1, 1, 180), (1, 1, 270), (1, -1, 0), (-1, -1, 90)]; inward = [(0, -1), (-1, 0), (0, 1), (1, 0)]
    arc = lambda q: [(q[0] * (w / 2 - r) + r * cos(math.radians(q[2] + 90 * i / c)), q[1] * (d / 2 - r) - r * sin(math.radians(q[2] + 90 * i / c))) for i in range(c + 1)]
    for i, q in enumerate(C):
        A = arc(q); out += A; e = arc(C[(i + 1) % 4])[0]
        for j in range(1, n): t = j / n; b = bow * sin(pi * t); out.append((A[-1][0] + (e[0] - A[-1][0]) * t + inward[i][0] * b, A[-1][1] + (e[1] - A[-1][1]) * t + inward[i][1] * b))
    return out
def my_loft(k, O, st, color, surf="linen", cord=None, cr=.0042, turn=False, e=.016, puff=.008):
    """An upholstered roll (arm rest, bolster): outline O (x, y; anticlockwise seen from +z) pushed along z through stations st = [(z, inset, dx, height factor), ...];
    the front ends in a round edge and a filled face. cord: colour of the piping round the front."""
    m = mitre(O); N = len(O); y0 = min(p[1] for p in O); at = lambda z, i, dx, h: [((x - a * i) + dx, y0 + (y - b * i - y0) * h, z) for (x, y), (a, b) in zip(O, m)]; z1, i1, dx, h1 = st[-1]
    rows = [at(*q) for q in st] + [at(z1 + e * .45, i1 + e * .10, dx, h1), at(z1 + e * .85, i1 + e * .42, dx, h1), at(z1 + e, i1 + e, dx, h1)]; c = [sum(p[j] for p in rows[-1]) / N for j in (0, 1)]
    for t, u in ((.70, .55), (.35, .9)): rows.append([(c[0] + (p[0] - c[0]) * t, c[1] + (p[1] - c[1]) * t, z1 + e + puff * u) for p in rows[-3 if t == .70 else -4]])
    Z = [0]; P = [0]
    for a, b in zip(rows, rows[1:]): Z.append(Z[-1] + math.dist(a[0], b[0]))
    for a, b in zip(O, O[1:] + O[:1]): P.append(P[-1] + math.dist(a, b))
    loop(k, rows, color, surf, (lambda i, j: (P[j], Z[i])) if turn else (lambda i, j: (Z[i], P[j])), 62, cap0=True, cap1=True)
    if cord: k.cord([add(p, (0, 0, .001)) for p in at(z1 + e * .62, i1 + e * .16, dx, h1)], cr, cord, surf if surf != "wool" else "linen", 5)
def my_scroll(w, h, r, out=0, n=9, foot=0):
    """The outline of a rolled arm rest: a slim body with a round roll on top that leans outwards (out > 0: to +x). Foot at (0, 0)."""
    cy = h - r; b = w / 2; a0, a1 = -pi * .16, pi * 1.16; return [(-b, 0), (b - foot, 0), (b * 1.16, (cy - r) * .40), (b * 1.10, (cy - r) * .85)] + [(out + r * cos(a0 + (a1 - a0) * i / n), cy + r * sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)] + [(-b * 1.10, (cy - r) * .85), (-b * 1.16, (cy - r) * .40)]
def my_slats(k, x, y, w, h, n, color, z=0, deep=.0050):
    """Upright half-round slats in a door frame (x, y: middle), dark in the grooves."""
    prof = [(0, 0), (.13, .72), (.36, .97), (.64, .97), (.87, .72)]; X, D = [], []
    for i in range(n): X += [x - w / 2 + w * (i + a) / n for a, _ in prof]; D += [d for _, d in prof]
    X.append(x + w / 2); D.append(0); c = len(k.polys); k.sheet_([[(a, y - h / 2, z + deep * d) for a, d in zip(X, D)], [(a, y + h / 2, z + deep * d) for a, d in zip(X, D)]], color, "timber", [[(0, a) for a in X], [(h, a) for a in X]], angle=70); my_shade(k, c, lambda p: .30 + .70 * min(1, max(0, (p[2] - z) / deep)) ** .7)
def my_curtain(k, *a, **o):
    """k.curtain with a soft, round tie band (the one of the kit has only six corners)."""
    old = k.cord
    def cord(pts, r, color, surf="linen", seg=5, closed=True):
        if closed and len(pts) == 6:
            c = mul(add(pts[0], pts[3]), .5); u = sub(pts[0], c); v = mul(sub(add(pts[1], pts[2]), mul(c, 2)), 1 / 1.7320508); pts = [add(c, add(mul(u, cos(t) * .96), mul(v, sin(t) * .96))) for t in (2 * pi * i / 20 for i in range(20))]
            sec = [(cos(q) * .0034, sin(q) * .0115) for q in (2 * pi * i / 8 for i in range(8))]; my_sweep(k, pts + [pts[0]], sec, color, surf, up=(0, 1, 0), closed=True, angle=80); return
        old(pts, r, color, surf, seg, closed)
    k.cord = cord
    try: k.curtain(*a, **o)
    finally: del k.cord
def my_tassels(k, pts, ln, color, out=(0, -1, 0), n=(0, 1, .1), per=.012, two=False, surf="linen"):
    """Fringe of real threads along an edge (a cut-out picture glitters from across the room). out: the way they lie, one direction or one per point. per: distance between two."""
    L = [0]; O_ = out if isinstance(out[0], (tuple, list)) else [out] * len(pts)
    for a, b in zip(pts, pts[1:]): L.append(L[-1] + math.dist(a, b))
    m = max(2, round(L[-1] / per)); i = 0
    for q in range(m):
        s = (q + .5) / m * L[-1]
        while i < len(pts) - 2 and L[i + 1] < s: i += 1
        t = (s - L[i]) / max(1e-9, L[i + 1] - L[i]); p = lerp(pts[i], pts[i + 1], t); e = norm(sub(pts[i + 1], pts[i])); d = norm(add(lerp(O_[i], O_[i + 1], t), mul(e, .5 * (rnd(q * 1.7 + 3) - .5)))); l = ln * (.84 + .26 * rnd(q * 2.3)); a, b = L[-1] / m * .36, L[-1] / m * .30; c = add(p, mul(d, l))
        k.poly([add(p, mul(e, -a)), add(c, mul(e, -b)), add(c, mul(e, b)), add(p, mul(e, a))], [(0, 0), (l * 2, 0), (l * 2, b * 4), (0, b * 4)], tone(color, .90 + .18 * rnd(q * 3.1)), surf, n, two=two, ao=[.72, 1, 1, .72])

# ---------- the living room ----------
@piece("ecksofa", "wohnzimmer", at=(.32, 0, -.74, 0))
def ecksofa(k):
    """The dear one: a deep corner sofa in warm grey tweed, two round arms like the small sofa, fat loose cushions and a long seat for the feet."""
    C, D, W = "#93908A", "#6F6D6A", "#6E4A34"; c = len(k.polys)
    for x, z in ((-.49, .175), (-.49, -.17), (.13, .175), (.21, .62), (.485, .62), (.572, .165), (.572, -.17)): k.leg(x, z, .050 if x < .55 else .074, W, .0150, lean=((.006 if x > .2 else -.006), .006 if z > 0 else -.006)); k.tube([(x + (.006 if x > .2 else -.006), 0, z + (.006 if z > 0 else -.006)), (x + (.004 if x > .2 else -.004), .016, z + (.004 if z > 0 else -.004))], [.0100, .0112], BRASS, 10, keep=True)
    k.board(.70, .022, .392, W, -.180, .048, .010, b=.005); k.board(.352, .022, .845, W, .345, .048, .230, b=.005); my_wood(k, c)   # plinth of walnut
    k.softbox(.690, .076, .400, C, -.190, .068, .012, r=.018, puff=.006, surf="tweed", n=2, cs=2, hide="-z-y+x"); k.softbox(.362, .076, .862, C, .346, .068, .232, r=.018, puff=.006, surf="tweed", n=2, cs=2, hide="-z-y-x")
    B = lambda x, y, z: (x, y + .012 * cos(x * 3.0) * max(0, y) / .16, z - .030 * max(0, y + .05))   # the back: low, round, a little fuller in the middle
    k.softbox(1.020, .335, .100, C, 0, .096, -.158, r=.046, puff=.008, surf="tweed", n=4, cs=3, hide="-y-z", shape=B)
    O = my_scroll(.074, .232, .046, .012, 10)
    for s, x, z1 in ((-1, -.500, .190), (1, .572, .190)):   # the two arms: one hand with the small sofa
        Q = O if s > 0 else (lambda q: q[-2:] + q[:-2])([(-a, b) for a, b in O[::-1]])
        with k.at(x, .070, 0): my_loft(k, Q, [(-.200, 0, 0, 1.10), (-.060, 0, 0, 1.06), (.060, 0, 0, 1.01), (z1, 0, 0, 1.0)], C, "tweed", cord=D, e=.018, puff=.008, turn=True)
        k.cord([(x + s * .0385, .074, z) for z in (-.200, 0, .100, z1 + .004)], .0044, D, "linen", 5, closed=False)
    for x, dent in ((-.304, .9), (.014, .5)): k.cushion(.316, .092, .335, C, x, .140, .040, surf="tweed", dent=dent, crown=.030, n=4, cord=D, r=.036)
    k.cushion(.340, .092, .765, C, .348, .140, .262, surf="tweed", dent=.5, crown=.026, n=5, cord=D, r=.036)
    for x, a, tilt, dent, w in ((-.302, .05, 1.24, .8, .318), (.022, -.03, 1.29, .4, .322), (.350, .03, 1.25, .6, .330)): k.cushion(w, .118, .262, tone(C, 1.05), x, .262, -.050, surf="tweed", rx=tilt, ry=a, crown=.046, dent=dent, n=4, cord=D, r=.058, sag=.9)   # loose cushions, higher than the back behind them
    k.pillow(.200, .195, "#50625B", -.400, .250, .088, t=.110, n=8, surf="corduroy", ry=.42, rx=-.34); k.pillow(.170, .165, "#A98B58", -.262, .250, .122, t=.090, n=8, surf="jersey", ry=.12, rx=-.52); k.pillow(.190, .185, "#FFFFFF", .462, .250, .082, t=.095, n=8, pic="ticking", back="#D8D2C4", ry=-.55, rx=-.36, repeat=2)
    c = len(k.polys); Q = k.drape(.296, .420, .345, .2640, .550, "#DDD1B8", surf="wool", nx=14, frames=64, stiff=.7, hem=.0042, keep=.0055, pin=("row=0.70",))
    my_finer(k, c, 1.4); my_tassels(k, Q[0], .026, "#E6DBC4", (0, -1, .10), (0, .35, 1), .0105, True, "wool"); my_tassels(k, Q[-1], .024, "#E6DBC4", (0, -.10, -1), (0, 1, .1), .0105, False, "wool")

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
                        k.poly(P, [(X + cw * a / N, Y + ch * b / M) for a, b in f], "#C2B6A6", "art", (0, 1, 0))
        ring = [edge(-W / 2 + W * i / 14, D / 2) for i in range(14)] + [edge(W / 2, D / 2 - D * i / 10) for i in range(10)] + [edge(W / 2 - W * i / 14, -D / 2) for i in range(14)] + [edge(-W / 2, -D / 2 + D * i / 10) for i in range(10)]; k.cord([(p[0], .0062, p[2]) for p in ring], .0060, "#4A3230", "linen", 6)
        for s in (-1, 1): P = [edge(-W / 2 + W * i / 24, s * D / 2) for i in range(25)]; my_tassels(k, [(p[0], .0080, p[2] + s * .003) for p in P], .040, "#D3C4A4", [norm((.13 * sin(i * 2.1), -.14, s)) for i in range(25)], (0, 1, .12 * s), .0155)

@piece("couchtisch", "wohnzimmer", at=(.15, 0, -.13, 0))
def couchtisch(k):
    """Walnut, fifties: a soft-cornered top, splayed legs, a rack of slats for the magazines. Tea for two."""
    C = "#80573C"; c = len(k.polys); my_top(k, my_outline(.520, .340, .066, 5, 7, bow=-.012), .024, C, .211, b=.008, rings=3)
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
    my_wood(k, c)

@piece("sessel", "wohnzimmer", at=(.95, 0, .22, -pi / 2 - .35))
def sessel(k):
    """A small club chair in golden velvet: a channelled back that curves into two round rolled arms. One mostly sees it from behind, so the back is low and the arms stand out."""
    C, D = "#AF8A52", "#8E6C3C"; nc, m = 7, 6; R, zc, span = .176, -.004, 1.42; n = nc * m; T_ = []
    for i in range(n + 1):
        a = span - 2 * span * i / n; pf = abs(sin(pi * (i / m % 1))) ** .60; c = 1 - abs(a) / span; T_.append((R * a, (R * sin(a), zc - R * cos(a) * 1.02), (sin(a), -cos(a)), .312 + .094 * smooth(c / .60) + .015 * pf * (.4 + .6 * smooth(c / .3)), .017 * pf - .002))
    sec = lambda h, f: [(.014, .080), (.024 + f * .5, .092), (.028 + f, .42 * h), (.030 + f, .72 * h), (.031 + f, h - .046), (.025 + f * .7, h - .018), (.012 + f * .2, h - .002), (-.004, h), (-.018 - f * .3, h - .014), (-.026 - f * .6, h - .042), (-.026 - f * .5, h - .100), (-.020 - f * .2, .170)]
    lean = lambda y: .034 * (max(0, y - .08) / .33) ** 1.5; rows = [[(p[0] + nn[0] * (g + lean(y)), y, p[1] + nn[1] * (g + lean(y))) for s, p, nn, h, f in T_ for g, y in (sec(h, f)[r],)] for r in range(12)]; vs = [0]
    for r in range(1, 12): vs.append(vs[-1] + math.dist(rows[r][n // 2], rows[r - 1][n // 2]))
    k.sheet_(rows, C, "jersey", [[(t[0], vs[r]) for t in T_] for r in range(12)], angle=60); [k.cord([rows[r][i * m] for r in range(1, 11)], .0021, tone(C, .86), "linen", 4, closed=False) for i in range(1, nc)]
    k.cord([(p[0] + nn[0] * .018, .0800, p[1] + nn[1] * .018) for _, p, nn, _, _ in T_[::2]], .0046, D, "linen", 5, closed=False)
    O = my_scroll(.066, .222, .040, .013, 10, .017)
    for s in (-1, 1):   # the rolled arms: a little higher at the back, leaning outwards
        Q = O if s > 0 else [(-x, y) for x, y in O[::-1]]; Q = Q if s > 0 else Q[-2:] + Q[:-2]
        with k.at(s * .172, .076, 0): my_loft(k, Q, [(-.092, .024, -s * .012, 1.10), (-.086, .010, -s * .010, 1.11), (-.070, 0, -s * .006, 1.12), (-.010, 0, 0, 1.09), (.070, 0, 0, 1.02), (.150, 0, 0, 1.0), (.182, 0, 0, 1.0)], C, "jersey", cord=D, e=.018, puff=.007)
        with k.at(s * .172 + s * .013, .076 + .182, .2065, rx=pi / 2): k.lathe([(.0085, 0), (.0070, .004), (0, .0058)], D, 10, surf="jersey", cap=False)   # a covered button in the roll
        k.cord([(s * (.172 + .0170), .080, z) for z in (-.040, .040, .120, .186)], .0046, D, "linen", 5, closed=False)
    k.softbox(.300, .078, .100, C, 0, .078, .140, r=.018, puff=.005, surf="jersey", n=2, cs=2, hide="-y-z-x+x"); k.cushion(.276, .080, .330, tone(C, 1.05), 0, .150, .050, surf="jersey", dent=.7, crown=.030, n=6, r=.045, cord=D)
    W = "#70492F"; c = len(k.polys)
    for sx in (-1, 1):
        for sz in (-1, 1): k.leg(sx * .140, sz * .128 + .022, .084, W, .0160, lean=(sx * .020, sz * .020))
    my_wood(k, c); my_tips(k, [(sx * .160, sz * .148 + .022, -sx * .24, -sz * .24) for sx in (-1, 1) for sz in (-1, 1)], .018, .0105)
    # the small blanket lies folded over the far arm, so the back stays free
    H = lambda u, v: (lambda t: ((.5 - u) * .185, (.0415 * (cos(min(abs(t), .075) / .047) - 1) - max(0, abs(t) - .075)) * 1.0, (.050 * sin(min(1.45, abs(t) / .047))) * (1 if t > 0 else -1)))((v - .42) * .370)
    k.drape(.185, .370, -.187, .3065, .075, "#FFFFFF", ry=pi / 2, start=H, pin=("row=0.42",), pic="patchwork", repeat=2, nx=12, frames=46, stiff=1.6, hem=.0044, keep=.006)

@piece("schaukelstuhl", "wohnzimmer", at=(.95, 0, .22, -pi / 2 - .35))
def schaukelstuhl(k):
    """Grandmother's rocking chair: turned spindles, a carved top rail, worn arms; the knitting still lies on the seat."""
    c0 = len(k.polys)
    C = "#70482F"; R, yc = .56, .572; pr = lambda x, a, dy=0: (x, yc - (R - dy) * cos(a), R * sin(a) - .006); turned = lambda p, q, r, prof=None, seg=9: k.tube([lerp(p, q, t) for t, _ in prof or TP], [r * a for _, a in prof or TP], C, seg, "timber", keep=True); TP = [(0, .62), (.05, .75), (.12, .62), (.20, .95), (.34, 1.12), (.46, .80), (.50, 1.05), (.54, .80), (.70, 1.0), (.88, .78), (.93, .95), (1, .75)]
    for s in (-1, 1):
        x = s * .168; my_sweep(k, [pr(x + s * .004 * (i / 12), -.315 + .715 * i / 12) for i in range(13)], rr(.020, .026, .006), C, up=(0, 1, 0), scale=lambda t: (1, .70 + .30 * min(1, 5 * t, 5 * (1 - t))), wear=.4)   # rockers
        turned(pr(x, .245, .012), (s * .132, .250, .108), .0125); turned(pr(x, -.235, .012), (s * .128, .250, -.108), .0125); turned((s * .152, .135, -.120), (s * .153, .135, .125), .0075, [(0, .7), (.3, 1), (.5, 1.25), (.7, 1), (1, .7)], 8)
        turned((s * .142, .262, -.132), (s * .172, .640, -.176), .0118); turned((s * .160, .262, .095), (s * .186, .428, .100), .0105)
        my_sweep(k, curve([(s * .157, .440, -.150), (s * .174, .444, -.060), (s * .188, .436, .050), (s * .194, .424, .125), (s * .194, .408, .140)], 4), rr(.036, .015, .006), C, up=(0, 1, 0), scale=lambda t: (.62 + .55 * smooth(t * 1.3), 1), wear=.7)   # arms
    turned((-.150, .135, 0), (.150, .135, 0), .0078, [(0, .7), (.25, 1), (.44, .8), (.5, 1.35), (.56, .8), (.75, 1), (1, .7)], 8)
    my_top(k, [(-.150, .150), (-.075, .164), (0, .168), (.075, .164), (.150, .150), (.182, .115), (.184, .040), (.168, -.060), (.155, -.120), (.120, -.150), (.045, -.162), (-.045, -.162), (-.120, -.150), (-.155, -.120), (-.168, -.060), (-.184, .040), (-.182, .115)], .028, C, .236, b=.010, rings=1)
    zt = lambda x: -.176 - .030 * (1 - (x / .175) ** 2)
    for i in range(6): x = -.108 + i * .0432; turned((x * .86, .262, -.146), (x, .648, zt(x)), .0066, [(0, .8), (.15, .75), (.38, 1.25), (.55, .8), (1, .7)], 7)
    cr = lambda t: (1 - abs(2 * t - 1) ** 16) ** .5; my_sweep(k, [(x, .668 + .016 * cos(x / .212 * pi / 2) ** 2, zt(x * .97)) for x in (-.212 + .424 * i / 22 for i in range(23))], [(.0095 * cos(q) * (1 - .25 * abs(sin(q))), .034 * sin(q)) for q in (2 * pi * i / 12 for i in range(12))], C, up=(0, 1, 0), scale=lambda t: (.45 + .55 * cr(t), .30 + cr(t) * (.48 + .30 * math.exp(-((t - .5) / .16) ** 2) + .12 * math.exp(-((min(t, 1 - t) - .07) / .05) ** 2))), wear=.45)   # the carved top rail
    k.cushion(.292, .034, .268, "#8B5145", 0, .264, .012, surf="tweed", dent=.8, crown=.020, n=5, r=.045, cord="#673A31")
    my_hang(k, .170, .440, -.095, .715, -.196, "#7F937F", .0140, .40, (.16, -.09), seed=3, amp=.0055)
    k.ball(.029, "#C9A04E", .070, .330, .020, seg=12, surf="wool"); k.tube([(.040, .325, .050), (.120, .372, -.030)], .0021, "#D9C39A", 5); k.tube([(.050, .372, -.020), (.112, .324, .055)], .0021, "#D9C39A", 5)
    my_wood(k, c0, .8, 1.7)

@piece("stehlampe", "wohnzimmer", at=(-1.04, 0, -.86, 0))
def stehlampe(k):
    """Walnut and brass, with a pleated shade and a little chain to pull."""
    k.lathe([(.100, 0), (.104, .005), (.100, .012), (.070, .018), (.040, .028), (.024, .034)], BRASS, 30, surf="metal", cap=False)
    c = len(k.polys); k.lathe([(.022, .032), (.026, .038), (.026, .046), (.014, .058), (.013, .075), (.023, .120), (.027, .165), (.022, .215), (.013, .255), (.012, .270), (.019, .280), (.019, .290), (.013, .300), (.0125, .420), (.016, .428), (.016, .438), (.010, .446)], "#7A5038", 18, surf="timber", cap=False); my_upright(k, c); my_finer(k, c, .8, 1.6)
    for y in (.052, .264, .444): k.ring(0, y, 0, .0140, .0032, BRASS, seg=14, tube=5)
    k.tube([(0, .44, 0), (0, .872, 0)], .0066, BRASS, 10); k.lathe([(.009, .862), (.016, .868), (.017, .884), (.011, .892), (.010, .905)], BRASS, 14, surf="metal", cap=False)
    for a in range(3): t = a * 2 * pi / 3 + .4; k.tube([(sin(t) * .012, .886, cos(t) * .012), (sin(t) * .122, .872, cos(t) * .122)], .0022, BRASS, 4)
    my_pleats(k, 0, .862, 0, .1365, .078, .188, "#E6D3AA")
    with k.having(finish="bulb"): k.ball(.024, "#FFF0CC", 0, .930, 0, sy=1.2, seg=10)
    k.tube([(.042, .880, .036), (.044, .770, .038)], .0014, BRASS, 4, keep=True); k.ball(.0062, BRASS, .044, .766, .038, seg=8); k.light(0, .95, 0, 1.0)

def my_stag(k, z, w=.722, h=.396, y0=.338):
    """The evening film: a proud stag in front of the low sun, cut out of flat bands (points in the 960 x 544 pixels of the picture; the meadow is put together so that the small deer drawn there is left out)."""
    X, Y, cw, ch = k.cell("white")[3] + k.cell("white")[1]; uv = ((X + cw) / 2, (Y + ch) / 2); f = lambda x, y, d: ((x / 960 - .5) * w, y0 + (1 - y / 544) * h, z + d)
    A, B, tw, th = k.cell("tv")[3] + k.cell("tv")[1]; tw, th = tw - A, th - B if th > B else th
    for x0, x1, s0, s1 in ((0, 318, 0, 318), (318, 390, 318, 246), (390, 518, 250, 276), (518, 960, 518, 960)): k.poly([f(x0, 544, 0), f(x1, 544, 0), f(x1, 0, 0), f(x0, 0, 0)], [(A + .7 + a / 960 * (tw - 1.4), B + (th - 1 if b else 2)) for a, b in ((s0, 1), (s1, 1), (s1, 0), (s0, 0))], "#FFFFFF", "art", (0, 0, 1), ao=1)
    z += .0004
    def band(P, W, c, d=0, off=0):
        n = len(P); e = []
        for i in range(n): a, b = P[max(0, i - 1)], P[min(n - 1, i + 1)]; l = math.dist(a, b) or 1; m = ((a[1] - b[1]) / l, (b[0] - a[0]) / l); e.append((m, W[i] / 2))
        L, R = [(p[0] + m[0] * q, p[1] + m[1] * q) for p, (m, q) in zip(P, e)], [(p[0] - m[0] * q, p[1] - m[1] * q) for p, (m, q) in zip(P, e)]
        for i in range(n - 1): k.poly([f(*L[i], d), f(*L[i + 1], d), f(*R[i + 1], d), f(*R[i], d)], [uv] * 4, c, "art", (0, 0, 1), ao=1)
    sm = lambda P, W, n=4: (lambda Q: ([q[:2] for q in Q], [q[2] for q in Q]))(curve([(x, y, q) for (x, y), q in zip(P, W)], n)); D, M, G = "#3A251B", "#4B3022", "#B07A4E"
    for P in ([(334, 400), (331, 440), (337, 468), (333, 492)], [(430, 400), (432, 445), (429, 470), (432, 497)]): band(*sm(P, [40, 15, 10, 12], 3), D, 0)          # far legs
    band(*sm([(294, 384), (322, 374), (372, 378), (425, 374), (462, 354), (480, 330)], [62, 90, 80, 96, 90, 54]), M, .0002)            # body
    band(*sm([(438, 370), (470, 328), (489, 284), (500, 258)], [96, 66, 42, 35]), M, .0002); band(*sm([(478, 262), (500, 260), (524, 270), (548, 280)], [26, 38, 27, 15], 3), M, .0003); band([(484, 256), (466, 246), (450, 246)], [15, 15, 3], D, .0001)
    for P, W in (([(312, 390), (311, 432), (319, 462), (315, 499)], [60, 24, 12, 13]), ([(452, 392), (458, 440), (452, 468), (456, 500)], [54, 20, 12, 14]), ([(350, 402), (347, 440), (353, 466), (350, 495)], [40, 17, 10, 12]), ([(424, 402), (420, 445), (418, 470), (420, 496)], [34, 17, 11, 12])): band(*sm(P, W, 3), M, .0003)
    for s, d in ((1, .0003), (-1, 0)):   # antlers: one long bow with four points each
        c = D if s < 0 else M; b = lambda x, y: (500 + s * x, 250 - y); band(*sm([b(0, 0), b(26, 36), b(46, 78), b(40, 124)], [11, 10, 8, 3], 3), c, d); [band([b(*p), b(*q)], [8, 2], c, d) for p, q in (((14, 20), (34, 12)), ((33, 48), (64, 52)), ((46, 80), (74, 92)), ((44, 100), (22, 128)))]
    band(*sm([(292, 366), (320, 330), (372, 338), (420, 330), (452, 306), (468, 276), (482, 250)], [3, 5, 5, 5, 6, 5, 3], 3), G, .0005); band([(510, 246), (530, 262), (548, 275)], [3, 4, 2], G, .0005); band([(292, 366), (281, 380), (278, 398)], [16, 13, 4], D, .0001)   # the light of the evening on its back

@piece("fernseher", "wohnzimmer", at=(-1.03, 0, .52, pi / 2))
def fernseher(k):
    """A slim television on a walnut sideboard with slatted doors; the console is still switched on."""
    c0 = len(k.polys)
    C, F = "#7C543A", "#B78D5E"; W, D = .84, .310
    for sx in (-1, 1):
        for sz in (-1, 1): k.leg(sx * .355, sz * .105, .058, C, .0150, lean=(sx * .012, sz * .010))
    my_tips(k, [(sx * .367, sz * .115, -sx * .2, -sz * .17) for sx in (-1, 1) for sz in (-1, 1)], .016, .0104)
    my_top(k, my_outline(W, D + .014, .034, 3, 6), .022, C, .238, b=.007, rings=2); my_top(k, my_outline(W, D + .010, .034, 3, 6), .020, C, .056, b=.006)
    for x in (-.408, .408, -.142, .142): k.board(.020 if abs(x) > .3 else .014, .166, D - .012, C, x, .074, 0, vert=True)
    k.box(.80, .164, .010, "#4F3626", 0, .075, -.140, b=0, surf="timber"); k.board(.272, .010, D - .040, C, 0, .152, -.010)
    with k.at(0, 0, D / 2 - .022):
        for s in (-1, 1): k.panel(s * .275, .157, .254, .160, C, .012, kind="frame", surf="timber", rail=.014); my_slats(k, s * .275, .157, .254 - .033, .160 - .033, 17, F, .0052, .0058); k.knob(s * .160, .157, .014, BRASS, .0075)
    k.softbox(.150, .030, .110, "#ECE8DF", -.030, .164, .045, r=.007, puff=0, surf="painted", n=1, cs=1); k.box(.030, .003, .003, "#7FB4D8", -.062, .176, .101, b=0)   # the console
    x = -.118
    for i, (t, c) in enumerate(((.008, 3), (.010, 0), (.007, 15), (.011, 12), (.008, 10), (.010, 1), (.008, 6), (.012, 8))): k.book(x + t / 2, .077, .110, t, .062 - .006 * rnd(i), .085, c); x += t + .0012
    k.box(.742, .420, .020, "#26282C", 0, .322, -.062, b=.0045, surf="painted"); k.box(.50, .30, .022, "#202225", 0, .37, -.082, b=.008)   # the screen
    with k.having(finish="screen", solid=False): my_stag(k, -.0512)
    k.box(.034, .0022, .002, "#8A9096", 0, .3285, -.0508, b=0)
    for s in (-1, 1): k.tube(curve([(s * .245, .266, .020), (s * .225, .288, -.030), (s * .215, .335, -.060)], 4), .0050, "#2C2E33", 6, keep=True); k.tube(curve([(s * .245, .266, -.125), (s * .228, .284, -.090), (s * .215, .330, -.064)], 4), .0050, "#2C2E33", 6, keep=True)
    t = .2605; k.softbox(.026, .010, .088, "#2B2D31", .250, t, .092, r=.0045, puff=0, surf="painted", n=1, cs=1, ry=.55); k.ball(.0036, "#B4483A", .234, t + .0105, .064, sy=.5, seg=6)   # remote control
    with k.at(-.170, t, .090, ry=-.35):   # game pad
        G = "#E6E2D8"; k.softbox(.052, .016, .034, G, 0, .002, 0, r=.008, puff=.001, surf="painted", n=1, cs=1)
        for s in (-1, 1): my_limb(k, [(s * .024, .010, -.006), (s * .034, .009, .010), (s * .037, .007, .024)], [.0105, .0095, .0070], G, "painted", 8, 2); k.ball(.0050, "#3A3C42", s * .012, .0205, .006, sy=.8, seg=7)
        for a, c in ((0, "#6FA07C"), (1, "#C9A04E"), (2, "#B4584A"), (3, "#5F86A8")): k.ball(.0026, c, .028 + .006 * cos(a * pi / 2), .0195, -.005 + .006 * sin(a * pi / 2), seg=6)
    with k.at(-.372, t, .070): s = k.pottery(0, 0, 0, .028, .038, "#D8CDB8", "painted", finish="china"); k.ball(.021, "#6E8F62", 0, s + .018, 0, sy=1.25, seg=12, surf="corduroy"); k.ball(.010, "#7D9C6E", .018, s + .034, .004, sy=1.3, seg=8, surf="corduroy"); k.ball(.0045, "#C96A5E", 0, s + .046, 0, seg=6)
    k.light(0, .53, .10, .30, "#A8C2EA")
    my_wood(k, c0)

@piece("bild", "wohnzimmer", at=(.32, 0, -1, 0), flat=True)
def bild(k):
    """The lake in the mountains, painted on canvas, in a walnut frame with a gold slip, hanging from a cord."""
    with k.at(0, .910, 0):
        my_mould(k, rect(.520, .380), [(0, 0), (0, .017), (.003, .022), (.010, .025), (.017, .023), (.022, .017), (.030, .0155), (.034, .0165), (.040, .0140), (.044, .0085)], "#6E4931"); my_mould(k, rect(.436, .296), [(0, .008), (0, .0125), (.004, .0135), (.008, .0110), (.011, .0070)], GOLD, "metal")
        P = [[((j / 6 - .5) * .418, (i / 4 - .5) * .278, .0072 + .0010 * sin(j * 1.9 + i)) for j in range(7)] for i in range(5)]; my_picsheet(k, P, "painting", finish="satin")
        for s in (-1, 1): k.tube([(s * .125, .188, .010), (0, .262, .012)], .0017, "#8A7554", 4, keep=True)
        k.ball(.0075, BRASS, 0, .264, .012, seg=10); k.disc_(.009, BRASS, 0, .264, .001, 12)

def my_leaf(k, p, d, ln, w, color, bend=1.2, fold=.22, n=9, seed=0):
    """A big soft leaf: a round, full outline that runs out into a fine tip, a bright rib, a slightly wavy edge."""
    d = norm(d); X = norm(cross(d, (0, 1, 0))) if abs(d[1]) < .97 else (1, 0, 0); q, e, P = p, d, []; T_ = [.5 - .5 * cos(pi * (i / n) ** .92) for i in range(n + 1)]
    for i, t in enumerate(T_):
        hw = w / 2 * (max(0, sin(pi * t ** .74)) ** .72 * (1.03 - .10 * t) + .015) * (1 if i < n else .3); Z = norm(cross(X, e)); row = []
        for j in range(5): a = j / 2 - 1; row.append(add(q, add(mul(X, a * hw), mul(Z, hw * (fold * (1 - (1 - abs(a)) ** 2) + (.07 * sin(t * 9 + seed + a * 2) if abs(a) == 1 else 0)) - (.05 * hw if abs(a) == .5 else 0)))))
        P.append(row)
        if i < n: dt = T_[i + 1] - t; e = norm(add(e, (.10 * dt * sin(seed * 1.7), -bend * dt * (.6 + .8 * t), .10 * dt * cos(seed * 2.3)))); q = add(q, mul(e, ln * dt))
    with k.having(solid=False, finish="satin", tone=.86 + .26 * rnd(seed)):
        for a, b, c in ((0, 2, 1.0), (2, 4, .93)): k.sheet_([r[a:b + 1] for r in P], tone(color, c), "painted", angle=89, two=True)
        k.tube([add(r[2], mul(norm(cross(X, d)), .0006)) for r in P[:-1]], [.0023 * (1 - i / n) + .0005 for i in range(n)], mixc(color, "#C9D59A", .55), 4, "painted", keep=True)

@piece("pflanze", "wohnzimmer", at=(-1.03, 0, -.25, 0))
def pflanze(k):
    """A big-leaved plant somebody looks after: the watering can stands ready."""
    k.lathe([(.075, 0), (.092, .004), (.096, .014), (.090, .016), (.078, .008), (.02, .007)], "#A85F42", 24, surf="clay", cap=False); s = k.pottery(0, .008, 0, .084, .152, "#B26A4A"); r = k.R
    stems = 18
    for i in range(stems):
        t = i / (stems - 1); a = i * 2.39996 + .5; out = .022 + .112 * (1 - t) ** .7 + .016 * r.random(); top = s + .115 + .235 * t ** .9 + .020 * r.random(); wall = .50 if cos(a) < -.3 else 1; e = (cos(a) * out * wall, top, sin(a) * out); b = (cos(a) * .018, s, sin(a) * .018); c = curve([b, (cos(a) * (.018 + out * .25), s + (top - s) * .55, sin(a) * (.018 + out * .25)), e], 5)
        k.tube(c, [.0052, .0042, .0032], "#6F8A4C", 6, "painted", keep=True); L = (.172 - .052 * t) * (.86 + .28 * r.random()); L *= .62 if cos(a) < -.3 else 1; my_leaf(k, e, (cos(a), .50 + .65 * t, sin(a)), L, L * (.60 + .12 * r.random()), mixc("#33593A", "#6F944C", .10 + .55 * t * r.random()), 1.7, .20, 8, i)
    with k.at(.165, 0, .075, ry=-2.3, s=1.25):   # the watering can
        E = "#7D97A0"; k.turned([(.036, 0), (.038, .003), (.036, .052), (.030, .064), (.031, .067), (.026, .067), (.026, .058)], E, seg=20, finish="satin"); k.tube(curve([(.030, .016, 0), (.056, .040, 0), (.076, .074, 0)], 4), [.0070, .0052, .0044], E, 8, keep=True)
        with k.at(.076, .074, 0, rz=-.75): k.lathe([(.0045, 0), (.0125, .010), (.0125, .013), (0, .0145)], E, 12, cap=False)
        k.tube(curve([(-.032, .018, 0), (-.060, .040, 0), (-.052, .078, 0), (-.018, .092, 0), (.020, .066, 0)], 4), .0036, E, 6, keep=True)

# ---------- the bedroom ----------
def my_frame(k, x, y, w, h, name, color, fw=.018, mat=.014, surf="timber", t=.016):
    """A small framed picture with a moulded frame (k.on a wall; x, y: middle)."""
    with k.at(x, y, 0): my_mould(k, rect(w, h), [(0, 0), (0, t * .8), (.003, t), (fw * .55, t * .92), (fw * .75, t * .62), (fw, t * .45)], color, surf); iw, ih = w - 2 * fw + .004, h - 2 * fw + .004; mat and k.pic(0, -ih / 2, iw, ih, "paperwhite", t * .40); k.pic(0, -ih / 2 + mat, iw - 2 * mat, ih - 2 * mat, name, t * .46)

@shell("schlafzimmer")
def schlafzimmer(k):
    """A quiet room to the garden: rose curtains, tulips on the sill, three little prints over the bedside table."""
    with k.on("+z", -1):
        k.wallface(-1.2, 1.2); k.skirting(-1.2, 1.2)
        my_frame(k, .500, 1.080, .160, .205, "pic0", "#C39B69"); my_frame(k, .700, 1.135, .160, .205, "pic1", "#EDE6D8", surf="painted"); my_frame(k, .900, 1.080, .160, .205, "pic2", "#C39B69")
    with k.on("+x", -1.2):   # x along the wall = minus z of the room
        X, Y, W, H = -.35, .86, .50, .42; k.wallface(-1, 1, [(X, Y, W, H)]); k.skirting(-1, 1); k.window(X, Y, W, H); G = "#B98D8E"
        k.rod(X - .365, X + .365, 1.150, .050, color="#8A5F40", r=.0075, rings=12)
        my_curtain(k, X - .350, X - .175, .515, 1.142, G, .050, folds=6, amp=.016, tie=.76, side=-1, seed=4); my_curtain(k, X + .175, X + .350, .515, 1.142, G, .050, folds=6, amp=.016, tie=.76, side=1, seed=9)
        with k.having(finish="satin"):   # the radiator under the window
            E = "#EBE6DB"
            for i in range(11): x = X - .20 + i * .040; k.softbox(.030, .33, .036, E, x, .085, .034, r=.012, puff=.001, surf="painted", n=1, cs=1, hide="-z")
            for y in (.115, .380): k.tube([(X - .22, y, .032), (X + .22, y, .032)], .0095, E, 8)
            k.tube([(X + .215, .118, .032), (X + .255, .118, .032), (X + .260, .10, .032), (X + .260, 0, .032)], .0055, E, 7); k.box(.020, .026, .022, "#F3F0E8", X + .254, .106, .034, b=.004)
        with k.at(X + .150, Y - H / 2 + .006, .008):   # tulips on the sill
            k.turned([(.014, 0), (.019, .004), (.024, .030), (.019, .050), (.013, .060), (.016, .066), (.014, .065), (.011, .058)], "#D9CDB4", seg=16)
            for i in range(9): a = i * 2.4; k.spray((0, .058, 0), (cos(a) * .50, 1.0, abs(sin(a)) * .30), .110 + .018 * (i % 3), ("tulip", "tulip", "leafy")[i % 3], bend=.25, wd=.80, ao=(.6, 1), segs=2)
        k.book(X - .150, Y - H / 2 + .006, .020, .012, .095, .070, 9, lie=True, ry=.25)
        for y, sock in ((.55, 0), (.13, 1)):   # light switch and socket
            k.plaque(-.90, y, .040, .040, .005, "#F4F1E8", b=.002, wob=0); k.disc_(.0145, "#E9E5DA", -.90, y, .0045, 16, t=.002) if sock else k.plaque(-.90, y, .026, .026, .003, "#FBF9F3", z=.0045, b=.002, wob=0)
            if sock: [k.ball(.0022, "#3A3733", -.90 + s * .0055, y, .0065, seg=6) for s in (-1, 1)]
        k.board(.170, .028, .010, "#C39B69", -.875, .752, .006, b=.004)   # hooks with a straw hat
        for q in (-.052, .052): k.tube(curve([(-.875 + q, .765, .010), (-.875 + q, .757, .030), (-.875 + q, .772, .040)], 3), .0032, BRASS, 6, keep=True); k.ball(.0052, BRASS, -.875 + q, .775, .041, seg=7)
        with k.at(-.823, .725, .030, rx=pi / 2 - .16):
            k.lathe([(.098, .000), (.094, .004), (.058, .010), (.050, .016), (.047, .042), (.034, .054), (0, .057)], "#D2B27A", 26, surf="wicker", cap=False, rough=.06); k.lathe([(.0525, .012), (.0505, .028)], "#6F4038", 26, surf="linen", cap=False)
    k.wallcaps(); k.light(-.30, 1.42, .62, .9, "#FFD9A8", "room")   # not over the bed: its canopy would burn out

def my_bedpillow(k, x, y, z, ry, w=.385, h=.305, rx=-1.20, color=IVORY, cord="#8FA3BC", t=.170, dent=.62): k.pillow(w, h, color, x, y, z, t=t, n=10, surf="jersey", ry=ry, rx=rx, piping=cord, chop=dent, ears=.045)
def my_slipper(k, x, z, ry, color="#8B8F92", inner="#E4D9C4"):
    with k.at(x, 0, z, ry):
        O = [(-.018, .060), (0, .068), (.018, .060), (.026, .036), (.023, 0), (.019, -.030), (.012, -.056), (0, -.062), (-.012, -.056), (-.019, -.030), (-.022, 0), (-.025, .036)]; my_top(k, O, .010, "#5B4A3C", 0, b=.003, surf="linen"); my_top(k, [(a * .86, b * .92) for a, b in O], .004, inner, .010, b=.001, surf="wool")
        P = []
        for i in range(6): t = i / 5; zz = .066 - .070 * t; hw = (.0265 * math.sqrt(max(0, 1 - ((zz - .022) / .052) ** 2)) + .004) if zz > .022 else .0265; hh = .008 + .024 * sin(pi / 2 * min(1, t * 1.25)); P.append([(sin(a) * hw, .008 + cos(a) * hh, zz) for a in (-pi / 2 + pi * j / 8 for j in range(9))])
        k.sheet_(P, color, "wool", angle=80, two=True, flip=True); k.cord(P[-1], .0030, tone(color, .8), "linen", 5, closed=False)

def my_bedding(k, y, fall, color, back, nx=34, z0=-.245, z1=.590, pads=(4, 4), hem=.012, stiff=.5, surf="jersey", band=.13, top=.052, shrink=-.055, edge=None, quilt=None):
    """A filled cover with its upper edge folded back."""
    d = z1 - z0; a, Q = my_duvet(k, .92 + 2 * fall, d, 0, y, (z0 + z1) / 2, color, pads, top, nx=nx, hem=0, stiff=stiff, surf=surf, shrink=shrink, quilt=quilt and quilt + (band + .015,)); k.cord(Q[0], hem, edge or tone(color, .92), "linen", 6, closed=False); [k.cord([r[j] for r in Q], hem, edge or tone(color, .92), "linen", 5, closed=False) for j in (0, -1)]
    a = len(k.polys); R = k.drape(.945 + 2 * fall, band, 0, y + top + .045, z0 + band * .42, back, surf="jersey", nx=nx, hem=0, stiff=1.2, keep=.0085); my_solid(k, a); k.cord(R[0], .0075, tone(back, .95), "linen", 5, closed=False); return Q

@piece("bett", "schlafzimmer", at=(.12, 0, -.35, 0))
def bett(k):
    """A plain bed of beech with a bow in its back; blue covers, grandmother's patchwork across the feet, slippers beside it."""
    c0 = len(k.polys)
    W = "#C99F6C"; cap = [(.021, 0), (.0275, .004), (.0275, .010), (.014, .017), (.0125, .021), (.021, .031), (.0215, .040), (.013, .050), (0, .053)]
    for s in (-1, 1):
        k.box(.046, .520, .044, W, s * .487, 0, -.618, b=.008, surf="timber", vert=True, wob=0); k.lathe(cap, W, 16, s * .487, .519, -.618, "timber", cap=False); k.box(.046, .245, .044, W, s * .487, 0, .628, b=.008, surf="timber", vert=True, wob=0); k.lathe(cap, W, 16, s * .487, .244, .628, "timber", cap=False)
        k.board(.024, .130, 1.22, W, s * .478, .085, .005, b=.005)
    bow = lambda x, y0, h: y0 + h * (1 - (abs(x) / .47) ** 2.2); xs = [-.466 + .932 * i / 16 for i in range(17)]
    my_sweep(k, [(x, bow(x, .468, .100), -.618) for x in xs], rr(.030, .052, .008), W, up=(0, 1, 0), wear=.6); k.board(.93, .046, .024, W, 0, .285, -.618, b=.005)
    for i in range(9): x = -.400 + i * .100; h = bow(x, .445, .100) - .322; k.box(.052, h, .014, W, x, .326, -.618, b=.004, surf="timber", vert=True, wob=0, hide="-z")
    my_sweep(k, [(x, bow(x, .222, .040), .628) for x in xs], rr(.030, .046, .008), W, up=(0, 1, 0), wear=.6); k.board(.93, .150, .018, W, 0, .072, .628, b=.004)
    k.softbox(.925, .115, 1.225, "#ECE6D9", 0, .190, .005, r=.028, puff=.006, surf="jersey", n=2, cs=2, hide="-y")
    for s in (-1, 1): my_bedpillow(k, s * .222, .322, -.300 + .012 * s, -s * .05)
    my_bedding(k, .305, .115, "#7389AC", "#E6E3DC", z1=.612, nx=32, quilt=(4, .026, "square")); c = len(k.polys); k.drape(1.165, .270, .004, .425, .415, "#FFFFFF", pic="patchwork", repeat=4, nx=32, stiff=1.1, hem=.0060, keep=.007, ry=.015); my_solid(k, c)
    my_slipper(k, .600, .330, .18); my_slipper(k, .672, .300, -.10)
    my_wood(k, c0)

def my_bundle(k, x, z, y0, y1, tie, color, R=.050, n=30, m=10, seed=0, band=GOLD):
    """A bed curtain gathered round its post: deep folds from top to bottom, narrow where the cord holds it, wide at the hem."""
    P = []; A = []
    for i in range(m + 1):
        v = i / m; y = y0 + (y1 - y0) * v; up = y > tie; t = (y - tie) / (y1 - tie) if up else (tie - y) / (tie - y0) * .75; r = .0250 + (R * (1 if up else 1.22) - .0250) * smooth(min(1, t * 1.7)) ** .75; row = []; sh = []
        for j in range(n): a = 2 * pi * j / n; f = cos(a * 6 + .7 * sin(v * 3 + seed) + seed) * (.72 + .28 * rnd(round(((j * 6 / n) % 6)) + seed * 7)); q = r * (1 + .30 * f * min(1, .45 + t)); row.append((x + sin(a) * q, y, z + cos(a) * q)); sh.append(.70 + .34 * f if f < .8 else .97)
        P.append(row); A.append(sh)
    c = len(k.polys); loop(k, P, color, "linen", lambda i, j: (j / n * .5, (y1 - y0) * i / m), 80)
    if len(k.polys) - c == m * n:   # our own shade in the folds, darker right under the sky
        for i in range(m):
            for j in range(n): q = list(k.polys[c + i * n + j]); q[6] = [max(.25, min(1, A[a][b % n])) * (1 - .35 * smooth((a / m - .86) / .14)) for a, b in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))]; k.polys[c + i * n + j] = tuple(q)
    k.ring(x, tie, z, .0275, .0062, band, seg=18, tube=6, surf="linen"); a = .6 + seed; p = (x + sin(a) * .030, tie, z + cos(a) * .030); k.tube([p, add(p, (sin(a) * .008, -.022, cos(a) * .008))], .0024, band, 4, "linen", keep=True); k.tube([add(p, (sin(a) * .008, -.020, cos(a) * .008)), add(p, (sin(a) * .010, -.034, cos(a) * .010)), add(p, (sin(a) * .010, -.066, cos(a) * .010))], [.0055, .0070, .0095], band, 8, "wool", keep=True)

def my_valance(k, x0, x1, y, h, color, band, n, z=.0, s=10):
    """A gathered strip with soft bows along its lower edge and a gold border (use k.on or k.at: it faces +z)."""
    c = n * s; low = lambda u: h * (.66 + .34 * abs(sin(pi * u * n)) ** .62); fo = lambda u: sin(u * n * 2 * pi * 2 + .9 * sin(u * 9)); zz = lambda u, v: z - (0 if v else .011) + (.0030 + .0080 * v) * fo(u); at = lambda u, v, e=0: (x0 + (x1 - x0) * u, y - (low(u) - e) * v, zz(u, v)); us = [i / c for i in range(c + 1)]
    a = len(k.polys); k.sheet_([[at(u, 1, .012) for u in us], [at(u, .45) for u in us], [at(u, 0) for u in us]], color, "linen", two=True, angle=80); my_shade(k, a, lambda p: .78 + .22 * fo((p[0] - x0) / (x1 - x0)) - .22 * smooth((p[1] - y + .03) / .03)); k.sheet_([[at(u, 1) for u in us], [add(at(u, 1, .012), (0, 0, .0016)) for u in us]], band, "wool", two=True, angle=80)

@piece("himmelbett", "schlafzimmer", at=(.12, 0, -.35, 0))
def himmelbett(k):
    """The dearest piece: mahogany posts turned by hand, a sky of gathered linen, buttoned velvet and gold cord."""
    c0 = len(k.polys)
    W, V, L = "#643D2C", "#7E4650", "#DDCDB0"; X, Z = .490, .630
    fin = [(.019, 0), (.0235, .005), (.0150, .013), (.0125, .019), (.0225, .034), (.0245, .046), (.0170, .060), (0, .072)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            zz = sz * Z - (0 if sz > 0 else -.012); sg = 12 if sz > 0 else 9; k.lathe([(.017, 0), (.028, .010), (.029, .024), (.018, .036)], W, sg, sx * X, 0, zz, "timber", cap=False); k.box(.054, .238, .052, W, sx * X, .034, zz, b=.007, surf="timber", vert=True, wob=0); c = len(k.polys); k.lathe([(.0150, .270), (.0135, 1.182)], W, 8, sx * X, 0, zz, "timber", cap=False); my_upright(k, c); k.box(.046, .066, .044, W, sx * X, 1.178, zz, b=.006, surf="timber", vert=True, wob=0); k.lathe(fin, GOLD, sg, sx * X, 1.262, zz, "metal", cap=False)
    with k.having(finish="varnish"):
        for s in (-1, 1): k.board(.026, .135, 1.21, W, s * .480, .080, .005, b=.006); k.board(.026, .044, 1.20, W, s * X, 1.190, .005, b=.006); k.board(.044, .012, 1.29, W, s * X, 1.234, .003, b=.005)
        for z, h in ((Z, 1), (-.618, 0)): k.board(.94, .044, .026, W, 0, 1.190, z, b=.006); k.board(1.03, .012, .044, W, 0, 1.246, z, b=.005)
        k.board(.93, .165, .022, W, 0, .070, Z, b=.004); my_sweep(k, [(x, .243 + .026 * cos(x / .47 * pi / 2) ** 2, Z) for x in (-.466 + .932 * i / 12 for i in range(13))], rr(.036, .030, .009), W, up=(0, 1, 0), wear=.5)
        with k.at(0, .152, Z + .011): my_mould(k, rect(.80, .110), [(0, 0), (0, .004), (.004, .007), (.010, .006), (.014, .001)], W); k.plaque(0, 0, .30, .060, .004, tone(W, 1.12), b=.003, surf="timber", wob=0); k.ball(.0125, GOLD, 0, 0, .004, sz=.5, seg=12)
        top = lambda x: .565 + .085 * cos(x / .47 * pi / 2) ** 1.2; k.board(.93, .30, .020, W, 0, .26, -.630, b=0, hide="-z-y"); my_sweep(k, [(x, top(x), -.612) for x in (-.468 + .936 * i / 16 for i in range(17))], rr(.044, .036, .010), W, up=(0, 1, 0), wear=.5)
        k.ball(.026, GOLD, 0, .672, -.608, sy=.85, sz=.55, seg=12); [my_limb(k, [(s * .020, .668, -.606), (s * .055, .676, -.606), (s * .085, .660, -.606)], [.009, .007, .003], GOLD, "metal", 6, 2) for s in (-1, 1)]
    with k.at(0, 0, -.622): my_tuft(k, lambda x: top(x) - .330, .900, V, 10, 4, .315, .028, 3)
    k.softbox(.925, .115, 1.215, "#ECE6D9", 0, .190, .002, r=.028, puff=.006, surf="jersey", n=2, cs=1, hide="-y")
    for s in (-1, 1): my_bedpillow(k, s * .222, .322, -.306 + .010 * s, -s * .06, cord=GOLD)
    my_bedding(k, .305, .200, V, L, nx=36, pads=(5, 5), hem=.0060, stiff=.6, z1=.600, top=.050, edge=GOLD, quilt=(4, .024, "diamond"))
    k.pillow(.225, .215, "#C2A05E", .030, .372, -.180, t=.105, n=8, surf="jersey", rx=-.62, ry=-.10, tassel="#8E4A55")
    seg = 30; bays = 3; P = []   # the sky: linen gathered over three laths
    for i in range(bays * 4 + 1): v = i / (bays * 4); f = abs(sin(pi * v * bays)); P.append([(-.478 + .956 * j / seg, 1.246 - .050 * f ** .8 - .010 * f * (1 - abs(2 * j / seg - 1)) + (.0060 + .0065 * f) * sin(j * pi / 2 + .5 * sin(v * 9)) * (.75 + .5 * rnd(j // 4)), .616 - 1.220 * v) for j in range(seg + 1)])
    c = len(k.polys); k.sheet_(P, L, "linen", angle=80, two=True); my_solid(k, c)
    for v in (1 / 3, 2 / 3): k.board(.95, .010, .024, W, 0, 1.243, .616 - 1.220 * v, b=.003)
    with k.at(0, 0, Z + .020): my_valance(k, -.465, .465, 1.196, .098, L, GOLD, 6)
    with k.on("+x", X + .018): my_valance(k, -.600, .590, 1.196, .098, L, GOLD, 8)
    with k.on("+x", -X + .016): my_valance(k, -.600, .590, 1.196, .098, L, GOLD, 8, s=6)
    for sx in (-1, 1): my_bundle(k, sx * X, Z - .008, .100, 1.193, .660, L, seed=1 + sx); my_bundle(k, sx * X, -.588, .100, 1.193, .660, L, R=.040, n=18, m=6, seed=4 + sx)
    my_wood(k, c0, .8, 1.7)

@piece("nachttisch", "schlafzimmer", at=(.86, 0, -.84, 0))
def nachttisch(k):
    """The little table for the night: lamp, alarm clock, a book with the glasses on it, and the drawer never quite shut."""
    c0 = len(k.polys)
    C = "#C99F6C"; W, D = .320, .280
    for sx in (-1, 1):
        for sz in (-1, 1): k.box(.026, .345, .026, C, sx * (W / 2 - .013), 0, sz * (D / 2 - .013), b=.005, surf="timber", vert=True, wob=0)
    my_top(k, my_outline(W + .034, D + .030, .022, 3, 5), .020, C, .350, b=.007, rings=2)
    for s in (-1, 1): k.board(.012, .135, D - .050, C, s * (W / 2 - .012), .208, 0, b=.002)
    k.board(W - .05, .135, .012, C, 0, .208, -D / 2 + .012, b=0); k.board(W - .050, .012, .016, C, 0, .205, D / 2 - .012, b=.002); k.board(W - .050, .010, .016, C, 0, .338, D / 2 - .012, b=.002)
    k.box(W - .060, .010, D - .03, "#3E2C20", 0, .216, -.006, b=0, surf="timber")
    with k.at(0, .277, D / 2 + .010): k.panel(0, 0, W - .056, .112, "#E6DCC6", .016, kind="raised", surf="painted", rail=.020, knob=("cup", BRASS)); [k.box(.006, .080, .040, tone(C, .85), s * (W / 2 - .040), -.042, -.020, b=0, surf="timber") for s in (-1, 1)]
    my_top(k, k.outline(W - .022, D - .022, .006, 2), .014, C, .070, b=.004, rings=1); x = -.115
    for i, (t, c) in enumerate(((.026, 13), (.020, 5), (.030, 9), (.022, 2), (.018, 17))): k.book(x + t / 2, .084, .105, t, .105 - .012 * rnd(i + 2), .140, c); x += t + .001
    k.book(x + .034, .0865, .102, .020, .098, .135, 0, rz=.42); t = .3705
    with k.at(-.080, t, -.040):   # the lamp
        k.turned([(.030, 0), (.034, .004), (.030, .010), (.018, .016), (.024, .030), (.036, .055), (.036, .075), (.024, .098), (.012, .108), (.010, .116)], "#5F7E94", seg=24); k.ring(0, .012, 0, .0290, .0026, BRASS, seg=18, tube=4); k.tube([(0, .114, 0), (0, .150, 0)], .0050, BRASS, 8); k.ring(0, .117, 0, .0098, .0030, BRASS, seg=12, tube=4)
        my_pleats(k, 0, .134, 0, .078, .046, .104, "#E6D3AA", 24, .0045)
        with k.having(finish="bulb"): k.ball(.017, "#FFF0CC", 0, .176, 0, sy=1.2, seg=8)
        k.light(0, .190, 0, .5)
    with k.at(.085, t, .026, ry=-.20):   # the alarm clock
        R = "#A8443A"
        with k.at(0, .047, 0, rx=pi / 2): k.turned([(0, -.018), (.030, -.018), (.0365, -.012), (.0365, .012), (.0335, .017), (.0315, .0165)], R, seg=26, finish="varnish"); k.ring(0, .0165, 0, .0335, .0026, CHROME, seg=26, tube=5); k.disc(.0325, "#FFFFFF", 0, .0150, 0, 26, pic="alarm")
        with k.at(0, .047, .0172): k.box(.0030, .017, .0008, "#2B2927", 0, 0, 0, b=0, rz=-.95); k.box(.0022, .0245, .0008, "#2B2927", 0, 0, .0008, b=0, rz=.55); k.ball(.0028, "#2B2927", 0, 0, .001, sz=.5, seg=8)
        for s in (-1, 1):
            with k.at(s * .021, .080, 0, rz=-s * .52): k.lathe([(.0165, .002), (.0155, .010), (.0090, .016), (0, .018)], BRASS, 14, surf="metal", cap=False); k.tube([(0, -.004, 0), (0, .004, 0)], .0024, BRASS, 5); k.ball(.0028, BRASS, 0, .019, 0, seg=6)
            k.tube([(s * .020, .020, .004), (s * .030, 0, .008)], [.0050, .0032], BRASS, 7, keep=True)
        k.tube(curve([(-.024, .098, 0), (-.012, .113, 0), (.012, .113, 0), (.024, .098, 0)], 3), .0020, BRASS, 5, keep=True); k.tube([(0, .082, 0), (0, .097, 0)], .0022, BRASS, 5); k.ball(.0050, BRASS, 0, .098, 0, sx=1.4, seg=7)
    k.book(.068, t, -.048, .020, .118, .085, 7, lie=True, ry=-.25); my_glasses(k, .064, t + .020, -.080, -.35)
    my_wood(k, c0)

def my_petal(k, x, y, a, ln, w, color, z, n=9, tip=.62):
    """One stroke of the brush: a drop that starts at (x, y) and points towards a (0 = up, clockwise). tip: where it is widest."""
    P = []; d, r = (sin(a), cos(a)), (cos(a), -sin(a))
    for i in range(n): t = 2 * pi * i / n; u = .5 - .5 * cos(t); q = sin(t) * (.35 + .65 * (u / tip if u < tip else 1 - .25 * (u - tip) / (1 - tip))); P.append((x + d[0] * ln * u + r[0] * w / 2 * q, y + d[1] * ln * u + r[1] * w / 2 * q, z))
    k.poly(P, [(p[0] / .5, p[1] / .5) for p in P], color, "painted", (0, 0, 1))
def my_flower(k, x, y, r, kind, c, z, turn=0):
    """A painted farmhouse flower. kind: rose, daisy, tulip or bud. c: (dark, middle, light, heart)."""
    if kind == "rose":
        for i in range(6): my_petal(k, x, y, turn + i * pi / 3, r, r * .98, c[0], z)
        for i in range(5): my_petal(k, x, y, turn + .4 + i * 2 * pi / 5, r * .72, r * .74, c[1], z + .0004)
        for i in range(3): my_petal(k, x + r * .30 * sin(turn + i * 2.1), y + r * .30 * cos(turn + i * 2.1), turn + i * 2.1 + 1.3, r * .46, r * .20, c[2], z + .0008, 7)
        my_petal(k, x, y - r * .16, turn, r * .32, r * .32, c[3], z + .0012, 7)
    elif kind == "daisy":
        for i in range(8): my_petal(k, x + r * .16 * sin(turn + i * pi / 4), y + r * .16 * cos(turn + i * pi / 4), turn + i * pi / 4, r * .84, r * .46, c[1] if i % 2 else c[2], z, 7)
        my_petal(k, x, y - r * .24, 0, r * .48, r * .48, c[3], z + .0005, 8, .5)
    elif kind == "tulip":
        for s in (-1, 1): my_petal(k, x, y, turn + s * .42, r * 1.05, r * .62, c[0], z)
        my_petal(k, x, y, turn, r * 1.10, r * .66, c[1], z + .0004); my_petal(k, x + r * .1, y + r * .25, turn + .1, r * .6, r * .16, c[2], z + .0008, 7)
    else: my_petal(k, x, y, turn, r * 1.2, r * .75, c[0], z, 7); my_petal(k, x, y, turn, r * .8, r * .42, c[2], z + .0004, 7)
def my_bouquet(k, w, h, side=1, big=True):
    """Farmhouse painting on a door panel (its middle at (0, 0), facing +z): a jug with roses, tulips and small blue flowers; side -1 mirrors it. Own design."""
    RED, BLUE, GOLDEN, ROSE = ("#8F4038", "#B2584A", "#DBA08C", "#6F2F2C"), ("#4F6E8C", "#6F90AC", "#C3D2DA", "#D2A54E"), ("#B98638", "#D2A54E", "#EBD29A", "#8F4038"), ("#B77A72", "#D09A8E", "#F0DCCB", "#C98B3E"); G, L = ("#4F6D4B", "#6E8C5C"), "#A9BC83"; z = .0014; X = lambda v: v * side * w; Y = lambda v: v * h
    def stem(p, q, b=.06):
        c = curve([(X(p[0]), Y(p[1]), z), (X((p[0] + q[0]) / 2 + b), Y((p[1] + q[1]) / 2), z), (X(q[0]), Y(q[1]), z)], 4)
        for u, v in zip(c, c[1:]): n = mul(norm((u[1] - v[1], v[0] - u[0], 0)), .0011); k.poly([add(u, n), sub(u, n), sub(v, n), add(v, n)], [(0, 0)] * 4, G[0], "painted", (0, 0, 1))
        return c
    def leaf(x, y, a, ln): my_petal(k, X(x), Y(y), a * side, ln, ln * .42, G[int(abs(x * 37)) % 2], z + .0003, 8, .5); my_petal(k, X(x) + .10 * ln * sin(a * side), Y(y) + .10 * ln * cos(a * side), a * side + .10 * side, ln * .72, ln * .11, L, z + .0006, 6, .5)
    if big:
        T_ = [((0, -.27), (0, .20), "rose", .030, RED, .02), ((-.03, -.27), (-.27, .06), "daisy", .0235, BLUE, -.10), ((.03, -.27), (.28, .02), "tulip", .024, GOLDEN, .10), ((-.02, -.25), (-.20, .29), "tulip", .025, RED, -.06), ((.02, -.25), (.22, .25), "rose", .0225, ROSE, .08), ((0, 0), (.02, .37), "daisy", .0215, GOLDEN, .02), ((.03, -.27), (.13, -.09), "daisy", .0175, BLUE, .04), ((-.03, -.27), (-.13, -.11), "bud", .013, ROSE, -.05)]
        for p, q, kind, r, c, b in T_: stem(p, q, b)
        for x, y, a, ln in ((-.10, -.13, -1.1, .040), (.10, -.16, 1.2, .038), (-.13, .03, -.7, .036), (.12, .07, .8, .038), (-.06, .12, -.9, .032), (.08, .30, 1.0, .030), (-.09, .33, -.9, .030), (-.30, -.06, -2.0, .030), (.31, -.09, 2.1, .030), (.0, .02, -.6, .034), (.03, .05, .6, .034), (-.33, .20, -.3, .026), (.36, .16, .4, .026)): leaf(x, y, a, ln)
        for p, q, kind, r, c, b in T_: my_flower(k, X(q[0]), Y(q[1]), r, kind, c, z + .0010, (.25 if kind == "rose" else -q[0] * 0) + (math.atan2(q[0] - p[0], (q[1] - p[1]) * 2.4) * side if kind in ("tulip", "bud") else 0))
        J = [(-.12, -.44), (.12, -.44), (.17, -.40), (.215, -.34), (.17, -.285), (.12, -.262), (.15, -.235), (-.15, -.235), (-.12, -.262), (-.17, -.285), (-.215, -.34), (-.17, -.40)]; P = [(X(a), Y(b), z + .0008) for a, b in J]; P = P if side > 0 else P[::-1]; k.poly(P, [(0, 0)] * len(P), "#5F7E98", "painted", (0, 0, 1))   # the jug
        for yy, ww, hh, c in ((-.262, .245, .010, "#D9E0DF"), (-.41, .30, .008, "#D9E0DF")): k.poly([(-X(ww / 2) * side, Y(yy) - Y(hh / 2), z + .0012), (X(ww / 2) * side, Y(yy) - Y(hh / 2), z + .0012), (X(ww / 2) * side, Y(yy) + Y(hh / 2), z + .0012), (-X(ww / 2) * side, Y(yy) + Y(hh / 2), z + .0012)], [(0, 0)] * 4, c, "painted", (0, 0, 1))
        for i in range(5): my_petal(k, 0, Y(-.34) - .0025, i * 2 * pi / 5, .012, .008, "#E9DDC6", z + .0013, 7)
        my_petal(k, 0, Y(-.34) - .0055, 0, .006, .006, "#D2A54E", z + .0017, 7, .5)
    else:
        for q in (-1, 1): stem((0, -.06), (q * .30, -.10), 0); stem((0, -.06), (q * .20, .26), q * .02)
        for x, y, a, ln in ((-.14, -.22, -2.2, .036), (.14, -.22, 2.2, .036), (-.16, .14, -1.2, .034), (.16, .14, 1.2, .034), (-.05, .23, -.3, .034), (.05, .23, .3, .034), (-.30, -.22, -2.6, .026), (.30, -.22, 2.6, .026)): leaf(x, y, a, ln)
        my_flower(k, 0, Y(-.02), .031, "rose", RED, z + .0010, .3 * side); [my_flower(k, X(q * .31), Y(-.10), .0195, "daisy", BLUE, z + .0010) for q in (-1, 1)]; [my_flower(k, X(q * .21), Y(.24), .020, "tulip", GOLDEN, z + .0010, q * side * .55) for q in (-1, 1)]; my_flower(k, 0, Y(.30), .011, "bud", ROSE, z + .0010); my_flower(k, 0, Y(-.34), .012, "bud", ROSE, z + .0010, pi)
    for sx in (-1, 1):   # a fine line with small corners round the panel
        k.poly([(sx * (w / 2 - .0065) - .0007, -h / 2 + .006, z), (sx * (w / 2 - .0065) + .0007, -h / 2 + .006, z), (sx * (w / 2 - .0065) + .0007, h / 2 - .006, z), (sx * (w / 2 - .0065) - .0007, h / 2 - .006, z)], [(0, 0)] * 4, "#A9574A", "painted", (0, 0, 1))
        k.poly([(-w / 2 + .006, sx * (h / 2 - .0065) - .0007, z), (w / 2 - .006, sx * (h / 2 - .0065) - .0007, z), (w / 2 - .006, sx * (h / 2 - .0065) + .0007, z), (-w / 2 + .006, sx * (h / 2 - .0065) + .0007, z)], [(0, 0)] * 4, "#A9574A", "painted", (0, 0, 1))

@piece("kleiderschrank", "schlafzimmer", at=(-.88, 0, -.83, 0))
def kleiderschrank(k):
    """A painted farmhouse wardrobe with flowers in its panels; a denim shirt airs at its side, the suitcase waits on top."""
    C, P, G = "#6E857E", "#E6DCC6", "#4F645E"; W, D, z0 = .590, .320, -.005; zf = D / 2 + z0
    for sx in (-1, 1):   # bracket feet
        for sz in (-1, 1): k.lathe([(.020, 0), (.031, .012), (.031, .026), (.022, .040)], G, 14, sx * (W / 2 - .038), 0, z0 + sz * (D / 2 - .038), "painted")
    k.box(W + .016, .050, D + .012, C, 0, .036, z0, b=.008, hide="-z-y"); k.box(W, 1.040, D, C, 0, .084, z0, b=.009, hide="-z-y", vert=True)
    for o, y, h in ((.010, 1.098, .020), (.022, 1.116, .018), (.034, 1.132, .022)): k.box(min(.628, W + o * 2), h, D + o, C if o != .022 else P, 0, y, z0 + o / 2, b=.0065, hide="-z-y")
    Xs = (-.140, .140)
    with k.at(0, 0, zf):
        for s, x in zip((-1, 1), Xs):
            k.plaque(x, .602, .262, .950, .014, C, b=.005, wob=0)
            for y, h in ((.785, .500), (.295, .260)):
                with k.at(x, y, .014):
                    my_mould(k, rect(.206, h), [(0, 0), (0, .0045), (.004, .0072), (.009, .0065), (.013, .0015), (.016, .0005)], P, "painted"); w = .182; hh = h - .024; k.poly([(-w / 2, -hh / 2, .0009), (w / 2, -hh / 2, .0009), (w / 2, hh / 2, .0009), (-w / 2, hh / 2, .0009)], [(0, 0), (w / .5, 0), (w / .5, hh / .5), (0, hh / .5)], "#E9DDC6", "painted", (0, 0, 1)); my_bouquet(k, w, hh, s, h > .4)
            k.plaque(x, .1465, .206, .006, .0025, P, z=.014, b=.001, wob=0); k.plaque(x, .5325, .206, .008, .0030, P, z=.014, b=.001, wob=0)
        k.plaque(.004, .602, .024, .950, .021, G, b=.005, wob=0)
        with k.at(-.034, .560, .014): k.plaque(0, 0, .018, .044, .003, BRASS, b=.001, surf="metal", wob=0); k.tube([(0, 0, .002), (0, 0, .024)], .0030, BRASS, 6, keep=True); k.ring(0, .0, .030, .0085, .0020, BRASS, axis="z", seg=12, tube=4); k.tube([(0, -.008, .029), (.001, -.024, .024)], .0015, "#A8574C", 4, keep=True); k.tube([(.001, -.022, .024), (.001, -.030, .023), (.001, -.056, .021)], [.0040, .0055, .0075], "#A8574C", 8, "wool", keep=True)
        k.knob(.040, .560, .014, BRASS, .0095)
        for x in (-.278, .278): [k.tube([(x, y - .014, .008), (x, y + .014, .008)], .0045, BRASS, 7, keep=True) for y in (.22, .98)]
    with k.on("+x", W / 2):   # its right side: a frame, and the shirt on a hanger
        for y, h in ((.785, .500), (.295, .260)):
            with k.at(-z0, y, 0): my_mould(k, rect(.250, h), [(0, 0), (0, .004), (.005, .007), (.011, .006), (.016, .0005)], tone(C, 1.12), "painted")
        with k.at(-z0 - .010, 0, .012): my_shirt(k, .915)
    t = 1.1545
    c = len(k.polys)
    with k.at(-.085, t, z0 - .008, ry=.10):   # the suitcase
        L = "#7E5136"; k.softbox(.330, .118, .215, L, 0, 0, 0, r=.018, puff=.004, surf="leather", n=2, cs=2, hide="-y-z")
        for yy in (.052, .066): k.box(.334, .0055, .219, tone(L, .72), 0, yy, 0, b=.002, surf="leather", hide="-z")
        for s in (-1, 1): k.box(.024, .122, .221, "#A97A4E", s * .092, -.001, 0, b=.003, surf="leather", hide="-y-z"); k.box(.030, .020, .006, BRASS, s * .092, .068, .1095, b=.002, surf="metal"); k.box(.015, .009, .008, "#5B3A28", s * .092, .0735, .110, b=.001, surf="leather")
        k.tube(curve([(-.038, .058, .110), (-.032, .074, .128), (.032, .074, .128), (.038, .058, .110)], 4), .0052, "#5B3A28", 7, "leather", keep=True)
        for x, y, p, rz in ((-.142, .030, "label3", .16), (.140, .030, "label0", -.12)):
            with k.at(x, y - .010, .1105, rz=rz): k.pic(0, -.016, .034, .034, p, 0)
        with k.at(.018, .1215, .020, rx=-pi / 2, rz=.30): k.pic(0, -.030, .072, .060, "photo2", 0)
    my_finer(k, c, 2.4, only="leather")
    with k.at(.195, t, z0 + .010):   # the hat box
        B = "#B98D8E"; k.lathe([(.082, 0), (.084, .003), (.084, .078)], "#E9DFCB", 28, surf="linen", cap=False); k.lathe([(.088, .062), (.089, .064), (.089, .086), (.085, .091), (0, .092)], B, 28, surf="linen", cap=False); k.lathe([(.0850, .022), (.0850, .040)], B, 28, surf="linen", cap=False)
        k.tube(curve([(-.030, .092, .012), (-.012, .100, .004), (.012, .100, -.004), (.030, .092, -.012)], 4), .0034, "#EDE4D0", 6, "linen", keep=True)

def my_shirt(k, y, color="#5F7690"):
    """A shirt on a wooden hanger (on a wall; y: the hook)."""
    k.tube(curve([(0, y - .046, .010), (0, y - .020, .010), (.006, y - .008, .010), (0, y + .002, .010), (-.008, y - .006, .010)], 4), .0021, CHROME, 6, keep=True); k.tube([(0, y + .006, -.012), (0, y + .004, .014)], .0038, BRASS, 7, keep=True); k.disc_(.011, BRASS, 0, y + .006, -.012, 12)
    yo = y - .060; my_sweep(k, curve([(-.088, yo - .034, .010), (-.045, yo - .010, .010), (0, yo + .010, .010), (.045, yo - .010, .010), (.088, yo - .034, .010)], 3), rr(.012, .014, .004), "#B98A58", up=(0, 1, 0)); R, C, P = 9, 14, []; hem, L = yo - .335, .325
    for i in range(R + 1):
        v = i / R; row = []; hw = .090 + .006 * (1 - v) + .004 * sin(v * 5)
        for j in range(C + 1): u = 2 * j / C - 1; f = sin(u * 7.5 + 1.4 * v) * .0060 * (1 - v * .75) + sin(u * 15 + 2) * .0022; yy = hem + L * v - .042 * abs(u) ** 1.2 * smooth((v - .62) / .38) + (.010 * (1 - u * u) - .006) * (1 - v) * -1; row.append((u * hw, yy, .012 + .026 * math.sqrt(max(0, 1 - u * u)) * (.75 + .25 * v) + f * math.sqrt(max(0, 1 - u ** 4))))
        P.append(row)
    k.sheet_(P, color, "jersey", angle=85, two=True)
    for s in (-1, 1):
        my_sweep(k, curve([(s * .080, yo - .036, .018), (s * .100, yo - .095, .018), (s * .108, yo - .180, .016), (s * .104, yo - .262, .018)], 3), rr(.040, .026, .012, 3), color, "jersey", up=(0, 0, 1), scale=lambda t: (1.05 - .35 * t + .05 * sin(t * 19), 1 - .2 * t + .10 * sin(t * 15 + s)), angle=85); my_sweep(k, [(s * .1045, yo - .250, .018), (s * .1035, yo - .272, .018)], rr(.034, .025, .011, 3), tone(color, 1.16), "jersey", up=(0, 0, 1), angle=85)
        my_sweep(k, curve([(s * .004, yo - .036, .043), (s * .022, yo - .014, .038), (s * .026, yo + .010, .022)], 3), rr(.024, .0045, .002), tone(color, 1.10), "jersey", up=(s * .3, .2, 1), angle=60)
    k.box(.014, .285, .0022, tone(color, 1.10), 0, yo - .330, .0405, b=0, surf="jersey", vert=True); [k.ball(.0033, "#E9E2D2", 0, yo - .070 - i * .052, .0432, sz=.5, seg=7) for i in range(5)]
    k.box(.034, .038, .0030, tone(color, 1.06), .045, yo - .140, .0395, b=.001, surf="jersey", ry=.30)

@piece("schreibtisch", "schlafzimmer", at=(-1.00, 0, .36, pi / 2))
def schreibtisch(k):
    """A writing desk of oak with cream drawers; somebody learns here. A blue ladder-back chair with a satchel on it."""
    c0 = len(k.polys)
    C, F, K = "#B1834F", "#E6DCC6", "#4B6A86"
    my_top(k, my_outline(.760, .385, .034, 4, 6), .024, C, .4315, b=.008, rings=3)
    for z in (-1, 1): k.leg(-.330, z * .145, .432, C, .0185, lean=(-.016, z * .012))
    k.board(.500, .044, .014, C, -.115, .386, -.150, b=.003); k.board(.500, .044, .014, C, -.115, .386, .150, b=.003); k.board(.014, .044, .290, C, -.330, .386, 0, b=.003)
    with k.at(.245, 0, 0):   # the drawers
        k.box(.226, .318, .340, C, 0, .116, 0, b=.006, surf="timber", vert=True, hide="-z", wob=0)
        for sx in (-1, 1):
            for sz in (-1, 1): k.leg(sx * .092, sz * .145, .118, C, .0165, lean=(sx * .008, sz * .008))
        with k.at(0, 0, .170):
            for y, h, o in ((.382, .078, 0), (.292, .094, .020), (.180, .122, 0)): k.panel(0, y, .210, h, F, .012, z=o, kind="slab", knob=("cup", BRASS)); o and k.box(.196, h - .014, o, tone(C, .8), 0, y - h / 2 + .007, 0, b=0, surf="timber")
    t = .4560
    with k.at(-.085, t, .020, ry=.05):   # the laptop
        A = "#8E9399"; my_top(k, k.outline(.270, .185, .010, 3), .009, A, 0, b=.0025, surf="metal"); k.box(.232, .0012, .078, "#2C2E33", 0, .0085, -.026, b=0)
        for r in range(4): [k.box(.0165, .0022, .0145, "#3E4147", -.1035 + c * .0188, .0092, -.056 + r * .0190, b=0, hide="-y") for c in range(12)]
        k.box(.070, .0008, .038, tone(A, .86), 0, .0088, .050, b=0)
        with k.at(0, .010, -.092, rx=-.30):
            k.box(.270, .182, .007, A, 0, 0, -.004, b=.003, surf="metal"); k.box(.262, .174, .001, "#1F2125", 0, .004, 0, b=0)
            with k.having(finish="screen", solid=False): k.pic(0, .010, .250, .160, "screen", .0012)
        for s in (-1, 1): k.tube([(s * .08 - .02, .009, -.093), (s * .08 + .02, .009, -.093)], .0042, "#5C6066", 6, keep=True)
    with k.at(.290, t, -.110):   # the lamp with two arms
        Y = "#C49A42"; k.lathe([(.040, 0), (.042, .004), (.038, .010), (.012, .014), (.010, .020)], Y, 22, cap=False); a, b, c = (0, .018, 0), (-.055, .105, .010), (-.020, .205, .030)
        for p, q in ((a, b), (b, c)): [k.tube([add(p, (0, 0, s * .0055)), add(q, (0, 0, s * .0055))], .0026, Y, 6, keep=True) for s in (-1, 1)]
        for p in (a, b, c): k.ball(.0082, BRASS, *p, seg=8)
        with k.at(-.040, .196, .050, rz=.42, rx=-.34):
            with k.having(finish="satin"): k.lathe([(.043, -.030), (.041, -.022), (.026, .012), (.014, .026), (.012, .036), (0, .040)], Y, 22, cap=False)
            with k.having(finish="lamp"): k.disc(.0400, "#F4E3BC", 0, -.0255, 0, 20, -1)
        k.light(-.055, .160, .075, .45)
    for i, (h, d, c, a) in enumerate(((.145, .105, 1, .10), (.135, .098, 10, -.12), (.120, .088, 11, .16))): k.book(.245, t + sum((.022, .018, .020)[:i]), .115 - i * .003, (.022, .018, .020)[i], h, d, c, lie=True, ry=a)
    with k.at(-.310, t, -.115): k.turned([(.022, 0), (.0235, .002), (.0235, .056), (.0215, .056), (.021, .010), (0, .008)], "#B4694E", seg=18); [k.tube([(cos(a) * .008, .012, sin(a) * .008), (cos(a) * .019, .082 + .010 * rnd(i), sin(a) * .019)], .0027, c, 6, "timber", keep=True) for i, (a, c) in enumerate(((.3, "#C9A04E"), (1.7, "#8E4438"), (3.0, "#4F6E8E"), (4.4, "#5E7E5E"), (5.4, "#2F3238")))]
    my_open_book(k, -.300, t, .085, .18, .052, .078, "#6B7F5E"); k.tube([(-.330, t + .0185, .070), (-.268, t + .0175, .102)], .0026, "#C9A04E", 6, "timber", keep=True)
    with k.at(0, 0, .315, ry=pi - .22): my_chair(k, K)
    my_wood(k, c0); my_finer(k, c0, 2.4, only="leather")

def my_chair(k, C):
    """A ladder-back chair, painted blue and rubbed bare at the edges; its front is +z."""
    for s in (-1, 1): k.tube([(s * .142, 0, .138), (s * .138, .135, .134), (s * .134, .262, .130)], [.0095, .0125, .0135], C, 10, keep=True); k.tube(curve([(s * .134, 0, -.150), (s * .128, .262, -.126), (s * .134, .440, -.140), (s * .140, .578, -.168)], 4), [.0100, .0135, .0125, .0100], C, 10, keep=True); k.ball(.0125, C, s * .140, .582, -.169, seg=9); k.tube([(s * .139, .120, .134), (s * .129, .120, -.134)], .0070, C, 7, keep=True); k.tube([(s * .136, .225, .130), (s * .127, .225, -.128)], .0080, C, 7, keep=True)
    k.tube([(-.139, .095, .136), (.139, .095, .136)], .0072, C, 7, keep=True); k.tube([(-.127, .130, -.133), (.127, .130, -.133)], .0070, C, 7, keep=True)
    my_top(k, my_outline(.300, .285, .034, 3, 5, bow=.004), .020, C, .248, b=.007, surf="painted")
    for y, h, z in ((.362, .040, -.133), (.452, .044, -.143), (.540, .050, -.158)): my_sweep(k, [(x, y + .010 * cos(x / .134 * pi / 2), z - .016 * cos(x / .134 * pi / 2)) for x in (-.132 + .264 * i / 8 for i in range(9))], rr(.011, h, .004), C, "painted", up=(0, 1, -.12), scale=lambda t: (1, .72 + .28 * sin(pi * t)), wear=.8)
    k.cushion(.270, .030, .250, "#D8CDB4", 0, .268, .005, surf="linen", dent=.8, crown=.018, n=4, r=.030, cord="#A8574C")
    with k.at(.045, .335, -.186, rx=-.10, rz=.05):   # the satchel hangs from the back
        L = "#80522F"; k.softbox(.170, .125, .042, L, 0, .010, 0, r=.012, puff=.006, surf="leather", n=2, cs=1); k.softbox(.174, .086, .008, tone(L, 1.10), 0, .054, -.0245, r=.0035, puff=.003, surf="leather", n=2, cs=1)
        for s in (-1, 1): k.box(.016, .100, .003, tone(L, .55), s * .045, .026, -.0305, b=.001, surf="leather", vert=True); k.box(.024, .020, .004, BRASS, s * .045, .048, -.0325, b=.001, surf="metal")
        for s in (-1, 1): k.tube(curve([(s * .080, .128, 0), (s * .070, .190, .006), (s * .055, .238, .020)], 4), .0042, tone(L, .82), 5, "leather", keep=True)
        k.tube([(-.055, .238, .020), (.055, .238, .020)], .0042, tone(L, .82), 5, "leather", keep=True)

@piece("spiegel", "schlafzimmer", at=(-1.2, 0, -.28, pi / 2), flat=True)
def spiegel(k):
    """A bowed mirror in an old gilded frame; holiday snaps are stuck into its corner."""
    k.finish = "iron"
    O = [(x, y + .320) for x, y in arch(.340, .740, .150, 20)]; G = "#C9A766"
    my_mould(k, O, [(0, 0), (0, .014), (.004, .020), (.012, .0235), (.019, .021), (.023, .014), (.029, .0125), (.033, .0150), (.037, .0125), (.041, .0060)], G, "painted", wear=.6)
    m = mitre(O); I = [(p[0] - q[0] * .037, p[1] - q[1] * .037) for p, q in zip(O, m)]; X, Y, w, h = k.cell("white")[3] + k.cell("white")[1]
    with k.having(finish="mirror", solid=False): 
        mi = mitre(I); J = [(p[0] - q[0] * .016, p[1] - q[1] * .016) for p, q in zip(I, mi)]; uv = ((X + w) / 2, (Y + h) / 2); N = len(I); NN = [norm((q[0] * .34, q[1] * .34, 1)) for q in mi]; k.poly([(a, b, .0085) for a, b in J], [uv] * N, "#FFFFFF", "art", (0, 0, 1), ao=1)
        for x, w_ in ((-.052, .050), (.020, .016)): k.poly([(x - .085, .430, .0088), (x - .085 + w_, .430, .0088), (x + .085 + w_, .800, .0088), (x + .085, .800, .0088)], [uv] * 4, "#FFFFFF", "art", norm((0, .16, 1)), ao=1)
        for i in range(N): j = (i + 1) % N; k.poly([(*I[i], .0065), (*I[j], .0065), (*J[j], .0085), (*J[i], .0085)], [uv] * 4, "#FFFFFF", "art", [NN[i], NN[j], NN[j], NN[i]], ao=.86)
    with k.at(0, 1.045, .022):   # a small shell on top
        for i in range(7): a = (i - 3) * .36; my_limb(k, [(0, .002, 0), (sin(a) * .018, .004 + cos(a) * .018, .003), (sin(a) * .036, .002 + cos(a) * .034, .001)], [.0035, .0062, .0050], G, "painted", 7, 2)
        k.ball(.0095, G, 0, .001, .003, seg=9); [my_limb(k, [(s * .014, -.004, -.001), (s * .040, .000, -.001), (s * .066, -.014, -.003)], [.0060, .0065, .0030], G, "painted", 7, 3) for s in (-1, 1)]
    k.finish = None
    for x, y, rz, p in ((.098, .392, -.14, "photo0"), (.082, .452, .20, "photo2")):
        with k.at(x, y, .0165, rz=rz, rx=-.05): k.box(.070, .058, .0008, "#F2EDE0", 0, -.029, 0, b=0); k.pic(0, -.024, .060, .048, p, .0012)

@piece("kuscheltier", "schlafzimmer", at=(.36, 0, -.25, .38), on=.38)
def kuscheltier(k):
    """A teddy that has been loved for years: short soft plush, a felt patch on its knee, one ear lower than the other, a red knitted scarf."""
    C, B, D = "#A9794A", "#DCC29A", "#2A2320"; body = [(.001, .000), (.038, .003), (.058, .018), (.066, .042), (.0635, .068), (.052, .096), (.037, .114), (.020, .124), (.001, .127)]
    def rad(y): return next((a + (b - a) * (y - p) / (q - p) for (a, p), (b, q) in zip(body, body[1:]) if p <= y <= q), .01)
    with k.at(0, .380, 0):
        a0 = len(k.polys); k.lathe(body, C, 24, surf="pile", cap=False, sz=.92)
        P = []   # the light belly follows the body, with a seam round it
        for i in range(9):
            t = i / 8; y = .017 + .078 * t; w = .66 * math.sqrt(max(.0, 1 - (2 * t - 1) ** 2)) + .02; P.append([(sin(u) * (rad(y) + .0016), y, cos(u) * (rad(y) + .0016) * .92) for u in (w * (2 * j / 8 - 1) for j in range(9))])
        k.sheet_(P, B, "pile", angle=89); k.cord([p for p in P[0][4:5]] + [r[-1] for r in P[1:-1]] + [P[-1][4]] + [r[0] for r in P[1:-1][::-1]], .0013, "#8A6238", "linen", 4)
        with k.at(.003, .166, .006, rz=-.10, rx=.05):   # the head
            k.ball(.058, C, sx=1.08, sy=.96, sz=.95, seg=22, surf="pile"); k.ball(.0285, B, 0, -.012, .043, sx=1.12, sy=.86, sz=.95, seg=16, surf="pile"); k.tube([(0, .0555 * cos(t), .0553 * sin(t) + .0004) for t in (-.3 + 1.30 * i / 9 for i in range(10))], .0011, "#7C5530", 4, "linen", keep=True)
            with k.having(finish="varnish"): k.ball(.0088, D, 0, .0045, .0690, sx=1.35, sy=.85, sz=.8, seg=12)
            k.tube([(0, -.002, .0715), (0, -.013, .0705)], .0013, D, 4, keep=True); k.tube(curve([(-.011, -.018, .0660), (-.005, -.0205, .0690), (0, -.013, .0705), (.005, -.0205, .0690), (.011, -.018, .0660)], 3), .0013, D, 4, keep=True)
            for s in (-1, 1):
                with k.having(finish="varnish"): k.ball(.0066, D, s * .0225, .0120, .0490, seg=12)
                k.ball(.0016, "#F4EFE4", s * .0225 + .0025, .0150, .0550, seg=5)
                with k.at(s * .046, .040 - (.005 if s > 0 else 0), -.004, rz=-s * .55, ry=s * .30): k.ball(.0235, C, sz=.52, seg=16, surf="pile"); k.ball(.0165, B, 0, -.001, .0068, sz=.44, seg=14, surf="pile")
        my_limb(k, [(-.050, .098, .006), (-.078, .070, .026), (-.074, .040, .056)], [.0205, .0190, .0215], C, seg=14); my_limb(k, [(.050, .098, .004), (.082, .066, .014), (.086, .032, .036)], [.0205, .0190, .0215], C, seg=14)
        for s, a in ((-1, .10), (1, .22)):
            foot = (s * (.052 + a * .10), .0275, .106); my_limb(k, [(s * .036, .026, .022), (s * .046, .025, .064), foot], [.0290, .0265, .0275], C, seg=15); k.ball(.0275, C, foot[0], foot[1] + .006, foot[2] + .004, sy=1.22, sz=.72, seg=15, surf="pile"); k.ball(.0190, B, foot[0], foot[1] + .008, foot[2] + .0195, sy=1.25, sz=.30, seg=13, surf="pile")
        my_finer(k, a0, 2.6)
        # a patch of blue felt sewn round the knee
        c, d = (-.0455, .0250, .0560), norm((-.10, 0, .42)); X = norm(cross((0, 1, 0), d)); R = .0288; a1 = len(k.polys); P = [[add(add(c, mul(d, (i / 3 - .5) * .030)), add(mul(X, R * sin(u)), (0, R * cos(u), 0))) for u in (.62 - 1.05 * j / 6 for j in range(7))] for i in range(4)]
        k.sheet_(P, "#64809C", "tweed", angle=89, two=False); k.sheet_(P[::-1], "#64809C", "tweed", angle=89); my_finer(k, a1, 2); E = P[0] + [r[-1] for r in P[1:-1]] + P[-1][::-1] + [r[0] for r in P[1:-1][::-1]]
        for p, q in list(zip(E, E[1:] + E[:1]))[::2]: k.tube([add(p, mul(sub(p, c), .012)), add(q, mul(sub(q, c), .012))], .0009, "#E9DFC8", 3, keep=True)
        a1 = len(k.polys); R = "#97403B"; k.tube([(sin(a) * .043, .1185 + .004 * sin(a * 2 + 1), cos(a) * .040 + .002) for a in (2 * pi * i / 20 for i in range(21))], .0125, R, 10, "wool", closed=True, keep=True); k.ball(.0145, R, .016, .114, .042, sy=1.1, seg=11, surf="wool")
        for q, x1, ln in ((0, .018, .066), (1, .040, .054)):
            my_sweep(k, curve([(.016, .112, .046), (lerp((.016,), (x1,), .5)[0], .112 - ln * .5, .064 + .004 * q), (x1, .112 - ln, .068 + .005 * q)], 3), rr(.022, .0065, .003), R, "wool", up=(0, .3, 1), angle=70, scale=lambda t: (.75 + .25 * t, 1))
            for j in range(5): k.tube([(x1 - .009 + j * .0045, .113 - ln, .068 + .005 * q), (x1 - .010 + j * .0050, .103 - ln, .069 + .005 * q)], .0013, R, 3, "linen", keep=True)
        my_finer(k, a1, 1.6)


# ---------- the last step for every piece of this file ----------
SEEN = [(sin(y) * cos(p), sin(p), cos(y) * cos(p)) for y in (-.15, .16, .47, .78, 1.10, 1.41, 1.72) for p in (.28, .48, .68, .88)]   # every direction from which a room (turned .12 to 1.45) or a shop picture shows a point, with some room to spare
def my_unseen(k):
    """Leaves out faces that look away from the viewer in every allowed view (undersides, backs of cushions): about a sixth fewer triangles, the same picture. Thin cloth drawn from both sides stays whole."""
    def seen(q):
        if q[12] & 4 or q[1] in ("leaf", "cut", "glass"): return True
        P = q[2]
        for i in range(1, len(P) - 1):
            n = cross(sub(P[i], P[0]), sub(P[i + 1], P[0]))
            if dot(n, n) > 1e-18 and max(dot(n, v) for v in SEEN) > 0: return True
        return False
    k.polys[:] = [q for q in k.polys if seen(q)]
def my_last(fn):
    def done(k): fn(k); my_unseen(k)
    done.__name__, done.__doc__ = fn.__name__, fn.__doc__; return done
for a_ in PIECES.values():
    if a_["fn"].__globals__ is globals(): a_["fn"] = my_last(a_["fn"])
