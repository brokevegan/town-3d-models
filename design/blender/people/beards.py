# Town people: beards and moustaches. They move with the mouth: near (levels 0 and 1) every point hangs on three points of the face net
# (head.py) and keeps its distance to them, so figure.js moves the beard with every smile, word and yawn. Far away (levels 2 and 3) a beard
# is one still shape on the head, and the face picture is painted with the same outline.
#   python design/blender/any.py --online design/blender/people/beards.py          everything -> out/people-beards.bin and -hi.bin
#   python beards.py near [names …]                                                only levels 0 and 1; plain Python with numpy is enough
# How a beard is described (head units: chin 0, crown 1; t = degrees round the jaw, 0 ahead, + = the figure's left):
#   Sheet   a closed volume from an upper edge (a height per t) round the jaw to a lower edge (an angle), with a thickness and a pull
#           (how far it hangs down); locks lie on it and run out at its end.
#   Lock    half a moustache: a tapering volume along a line from the middle outwards, perhaps with a free end.
# Rules: the lower lip and the line of the mouth stay free (check() measures it for every mood); no edge stands off the skin.
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from core import *
import head, sheets
N = head.NET; X0 = N.X0; UVN = np.array(head.net_uv()); pi = math.pi; rad = math.radians
K = V3(0, .12, .06)      # the middle of the jaw: everything is seen from here

class Skin:
    """The skin round the jaw, found along rays from outside towards K."""
    def __init__(s):
        T = head.tris([f for f, sl in N.faces[:N.nskin] if sl == "skin"]); c = X0[T].mean(axis=1); fl = np.linalg.norm(N.flat_ears(), axis=1) > .012
        T = T[(c[:, 1] < .62) & (c[:, 1] > -.25) & (c[:, 2] > -.25) & ~fl[T].any(axis=1)]; s.T = T; s.A, B, C = X0[T[:, 0]], X0[T[:, 1]], X0[T[:, 2]]; s.e1, s.e2 = B - s.A, C - s.A; fn = np.cross(s.e1, s.e2); nn = np.zeros_like(X0)
        for k in range(3): np.add.at(nn, T[:, k], fn)
        s.N = nn / np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-12); G = (s.A + B + C) / 3 - K; gl = np.linalg.norm(G, axis=1); s.G = G / gl[:, None]; s.R = np.max([np.arccos(np.clip(((q - K) * s.G).sum(1) / np.linalg.norm(q - K, axis=1), -1, 1)) for q in (s.A, B, C)], axis=0) + .01; s.CR = np.cos(np.minimum(s.R, 3.1)); s.TT = np.arange(-112, 113, 4.0); s.EE = np.arange(-86, 74, 3.0); s.Y = np.array([[s.cast(t, e)[0][1] for e in s.EE] for t in s.TT]); s.memo = {}
    def cast(s, t, e):
        """-> (point, normal, three net points, their weights) in direction t, e (degrees; e = up)."""
        a, b = rad(t), rad(e); d = V3(math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)); o = K + d * 1.2; J_ = np.where(s.G @ d >= s.CR)[0]; A, e1, e2 = s.A[J_], s.e1[J_], s.e2[J_]; h = np.cross(-d, e2); q = (e1 * h).sum(1); ok = np.abs(q) > 1e-12; f = np.where(ok, 1 / np.where(ok, q, 1), 0); r = o - A; u = f * (r * h).sum(1); g = np.cross(r, e1); v = f * (g @ -d); z = f * (e2 * g).sum(1)
        ok &= (u >= -1e-5) & (v >= -1e-5) & (u + v <= 1 + 1e-5) & (z > 0) & (z < 1.19)
        if not ok.any(): return s.cast(t * .985, e + (.8 if e < 0 else -.8))
        k = np.where(ok)[0]; k = k[np.argmin(z[k])]; w = np.array([1 - u[k] - v[k], u[k], v[k]]); i = s.T[J_[k]]; n = unit((s.N[i] * w[:, None]).sum(0)); return o - d * z[k], unit(n * .6 + d * .4), i, w
    def elev(s, t, y):
        """The angle at which the skin in direction t is y high."""
        a = np.clip((t + 112) / 4, 0, len(s.TT) - 1.001); j = int(a); u = a - j; Y = s.Y[j] * (1 - u) + s.Y[j + 1] * u; Y = np.maximum.accumulate(Y); return float(np.interp(y, Y + np.arange(len(Y)) * 1e-7, s.EE))
SK = Skin()
LIPY = np.array(sorted(((math.degrees(math.atan2(p[0], p[2] - K[2])), p[1]) for p in N.lip_edge if p[1] >= N.mouth_y - .001))); lip_top = lambda t: float(np.interp(t, LIPY[:, 0], LIPY[:, 1]))      # the upper border of the lips
F = lambda v: v if callable(v) else (lambda *a: v)
def T_(*rows):
    """A smooth table over the absolute angle."""
    f = table(rows); return lambda t: float(f(abs(t))[0])

class Beard:
    """Collects points (each tied to the net), faces, picture places, tones. slot 0 = hair, 1 = metal."""
    def __init__(s, q, seed): s.q, s.r = q, np.random.default_rng(seed); s.p, s.i, s.w, s.uv, s.tone, s.sl, s.f, s.n, s.area, s.fn = [], [], [], [], [], [], [], [], [], []
    def v(s, p, bind, uv, tone, n=None, slot=0): s.p.append(np.array(p, float)); s.i.append(bind[0]); s.w.append(bind[1]); s.uv.append(uv); s.tone.append(tone); s.sl.append(slot); s.n.append(n); return len(s.p) - 1
    def face(s, *f): s.f += [(f[0], f[k], f[k + 1]) for k in range(1, len(f) - 1)]
    def strip(s, kind): k = [n for n in sheets.STRIPS if n.rstrip("0123456789") == kind]; return sheets.STRIPS[k[int(s.r.integers(len(k)))]]
    def grid(s, P, uv, tone, hint, slot=0):
        """P[i][j] = (point, bind): a sheet of points with smooth normals that look away from hint(i, j)."""
        Q = np.array([[p for p, _ in row] for row in P]); a = np.gradient(Q, axis=0); b = np.gradient(Q, axis=1); n = np.cross(a, b); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9); H = np.array([[Q[i, j] - hint(i, j) for j in range(Q.shape[1])] for i in range(Q.shape[0])]); sg = np.sign((n * H).sum(axis=2, keepdims=True)); sg[sg == 0] = 1; n = n * sg
        I = [[s.v(P[i][j][0], P[i][j][1], uv(i, j), tone(i, j), n[i, j], slot) for j in range(len(P[0]))] for i in range(len(P))]
        for i in range(len(P) - 1):
            for j in range(len(P[0]) - 1): s.face(I[i][j], I[i + 1][j], I[i + 1][j + 1], I[i][j + 1])
        return I, n
    def card(s, pts, nrm, bind, width, kind="short", tone=1.0, tip=1.0):
        """A lock along points; nrm: the direction its flat side looks at every point; bind: what every point hangs on."""
        n = len(pts); a, b = s.strip(kind); X = [(-1, 0), (0, 1), (1, 0)] if s.q == 0 else [(-1, 0), (1, 0)]; R = []; w = F(width)
        for i in range(n):
            k = i / (n - 1); t = unit(pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]); sd = unit(np.cross(t, nrm[i])); o = unit(np.cross(sd, t)); o = o if o @ nrm[i] > 0 else -o; h = w(k); R.append([s.v(pts[i] + sd * h * x / 2 + o * h * (.16 * c - .04), bind[i], (lerp(a, b, (x + 1) / 2), k * tip), tone * lerp(.86, 1, smooth(0, .4, k)), unit(o + sd * x * .42)) for x, c in X])
        for i in range(n - 1):
            for j in range(len(X) - 1): s.face(R[i][j], R[i][j + 1], R[i + 1][j + 1], R[i + 1][j])

class Sheet:
    def __init__(s, t0, t1, top, bot, thick, drop=0.0, taper=0.0, fwd=0.0, ends=0.0, curve=1.6):
        """top(t): height of the upper edge; bot(t): angle of the lower edge; thick(t): how far it stands off; drop: how far it hangs below the chin; taper: how much it narrows there;
        fwd: how far the hanging end stands forward; ends: within how many degrees it thins out at both sides."""
        s.t0, s.t1, s.top, s.bot, s.thick, s.drop, s.taper, s.fwd, s.ends, s.curve = t0, t1, F(top), F(bot), F(thick), F(drop), taper, fwd, ends, curve; s.et, s.sp = {}, {}
    def raw(s, t, k, lift=0.0):
        if t not in s.et: s.et[t] = SK.elev(t, s.top(t))
        e = lerp(s.et[t], s.bot(t), k); p, n, i, w = SK.cast(t, e); env = 1 if not s.ends else smooth(-.02, s.ends, min(t - s.t0, s.t1 - t)); body = min(1, k / .34); body = (1 - (1 - body) ** s.curve) * (1 - smooth(.82, 1.0, k)); d = s.thick(t) * body * env + .002 - .012 * smooth(.90, 1, k)
        g = smooth(.22, .62, k) * (1 - smooth(.66, 1.0, k)); L = s.drop(t) * env; q = p + n * (d + lift) + V3(-p[0] * s.taper * g * min(1, L / max(1e-6, s.drop(0))), -L * g, s.fwd * g * min(1, L / max(1e-6, s.drop(0)))); return q, (i, w)
    def col(s, t):
        """Places along one column, evenly spaced by length: f(0 … 1) -> k. And the place of its lowest point."""
        t = float(np.clip(round(t / 3) * 3, s.t0, s.t1))
        if t not in s.sp: k = np.linspace(0, 1, 25); P = np.array([s.raw(t, x)[0] for x in k]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s.sp[t] = (k, L / L[-1], float(np.interp(k[int(np.argmin(P[:, 1]))], k, L / L[-1])), L[-1])
        return s.sp[t]
    def at(s, t, a, lift=0.0): k, L, _, _ = s.col(t); return s.raw(t, float(np.interp(a, L, k)), lift)
    def normal(s, t, a):
        p = [s.at(t + x, a + y)[0] for x, y in ((1.2, 0), (-1.2, 0), (0, .03), (0, -.03))]; n = unit(np.cross(p[0] - p[1], p[2] - p[3])); return n if n @ (s.at(t, a)[0] - K - V3(0, -s.drop(t) * .5, 0)) > 0 else -n
    def build(s, b, nt, nr, kind="short", tone=.84, locks=0, layers=3, width=.055, over=.02, stand=0.0, lock_kind=None, start=.02, far=False):
        """The volume as nt x nr faces and the locks on it."""
        T = np.linspace(s.t0, s.t1, nt + 1); T = np.array([round(float(t), 3) for t in T]); g = lambda j: (j / nr) ** .85; P = [[s.at(t, g(j)) for j in range(nr + 1)] for t in T]
        u0, u1 = sheets.STRIPS[kind + "0"]; a_, b_ = lerp(u0, u1, .25), lerp(u0, u1, .75); vv = lambda i, j: .04 + .50 * (1 - math.exp(-g(j) * s.col(T[i])[3] / .045)) + .08 * g(j); tips = [s.col(t)[2] for t in T]
        b.grid(P, lambda i, j: (b_ if i % 2 else a_, vv(i, j)), lambda i, j: tone * lerp(1.0, .72, smooth(tips[i] - .08, 1.0, g(j))) * (.92 if j == 0 else 1), lambda i, j: K + V3(0, -s.drop(T[i]) * .5, 0))
        b.area.append([s.uv(t, 0) for t in T] + [s.uv(t, 1) for t in T[::-1]])
        n = locks; m = 4 if b.q == 0 else 3
        for l in range(layers):
            for i in range(n):
                t = lerp(s.t0, s.t1, (i + (.25 if l % 2 else .75) + b.r.uniform(-.2, .2)) / n)
                if s.ends and min(t - s.t0, s.t1 - t) < s.ends * .35: continue
                k_, L_, tip, ln = s.col(t); a0 = lerp(start, tip * .50, l / max(1, layers - 1)) + b.r.uniform(-.03, .03) * (layers > 1); a1 = min(tip, a0 + lerp(.42, .60, b.r.uniform()) * (1 if l < layers - 1 else 9)); a0 = max(.004, a0); free = over * b.r.uniform(.5, 1.2) if a1 > tip - .06 else 0; dt = b.r.uniform(-4, 4); w = width * b.r.uniform(.85, 1.2); pts, nr_, bi = [], [], []
                for j in range(m + 1):
                    x = j / m; a = lerp(a0, a1, min(1, x / (.80 if free else 1))); tt = float(np.clip(t + dt * x, s.t0, s.t1)); p, bd = s.at(tt, a, lerp(-.004, .007 + .004 * l / layers, smooth(0, .3, x)) + stand * x * x); nn = s.normal(tt, min(a, tip - .02))
                    if free and x > .80: q = unit(pts[-1] - pts[-2]); p = pts[-1] + unit(q + V3(0, -.5, 0) + nn * .25) * (free + ln * .05); bd = bi[-1]
                    pts.append(p); nr_.append(nn); bi.append(bd)
                b.card(pts, nr_, bi, lambda k, w=w: w * lerp(1, .62, smooth(.55, 1, k)), lock_kind or kind, b.r.uniform(.94, 1.08) * (.95 if l == 0 else 1.0))
    def uv(s, t, k):
        e = lerp(SK.elev(t, s.top(t)), s.bot(t), k); _, _, i, w = SK.cast(t, e); u = UVN[i]; return (float(u[:, 0] @ w), float(min(.80, u[:, 1] @ w)))

class Lock:
    """Half a moustache. way: rows (t, y, half width, thickness) from the middle outwards, on the face laid flat; hang: how far the lower edge hangs over the lip; tail: a free end, rows (x, y, z, radius) from its last point."""
    X = .0049      # one degree is about this wide in front of the mouth
    def __init__(s, way, hang=0.0, tail=None): R = [(i / (len(way) - 1), t * Lock.X, y, h, d) for i, (t, y, h, d) in enumerate(way)]; s.f, s.hang, s.tail = table(R), hang, tail
    def raw(s, sg, a, c, lift=0.0):
        """a: 0 middle … 1 end; c: 1 upper edge … -1 lower edge."""
        x, y, h, d = s.f(a); x2, y2, *_ = s.f(min(1, a + .03)); x1, y1, *_ = s.f(max(0, a - .03)); t = unit(V3(x2 - x1, y2 - y1, 0)); nx, ny = -t[1], t[0]; px, py = x + nx * h * c, y + ny * h * c; low = max(0, -c) ** 1.6 * s.hang * (1 - smooth(.75, 1, a)); py -= low; tt = px / Lock.X
        lim = lip_top(sg * tt) + .004 if abs(tt) < 21 else -1; yb = max(py, lim); p, n, i, w = SK.cast(sg * tt, SK.elev(sg * tt, yb)); up_ = d * math.sqrt(max(0, 1 - c * c)) ** .8; return p + n * (up_ + .0015 + lift + (.010 if yb > py else 0) * min(1, (yb - py) / .01)) + V3(0, py - yb, 0), (i, w)
    def normal(s, sg, a, c):
        P = [s.raw(sg, min(1, a + .05), c)[0], s.raw(sg, max(0, a - .05), c)[0], s.raw(sg, a, min(.97, c + .2))[0], s.raw(sg, a, max(-.97, c - .2))[0]]; n = unit(np.cross(P[0] - P[1], P[2] - P[3])); return n if n[2] > 0 or n @ (s.raw(sg, a, c)[0] - K) > 0 else -n
    def build(s, b, na, nc, tone=.86, locks=0, width=.036, kind="short", volume=True, over=.012, lock_kind=None):
        u0, u1 = sheets.STRIPS[kind + "0"]; C = [math.cos(pi * j / nc) for j in range(nc + 1)]
        for sg in (1, -1):
            if volume: b.grid([[s.raw(sg, i / na, c) for c in C] for i in range(na + 1)], lambda i, j: (lerp(u0, u1, .24 + .52 * j / nc), .10 + .50 * i / na), lambda i, j: tone * (.90 if j in (0, nc) else 1.0), lambda i, j: s.raw(sg, i / na, 0)[0] - V3(sg * .3 * (i / na), 0, 1) * .2)
            b.area.append([s.uv(sg, a, 1) for a in np.linspace(0, 1, 9)] + [s.uv(sg, a, -1) for a in np.linspace(1, 0, 9)])
            if s.tail:
                e, bd = s.raw(sg, .97, 0); ty = s.f(.97)[3]; m, k = ((7, 6), (5, 4), (3, 3), (2, 3))[b.q]; P = spline([e - V3(sg * .012, -.002, .004), *[e + V3(sg * x, y, z) for x, y, z, _ in s.tail]], m + 1); R = table([(i / len(s.tail), r) for i, r in enumerate([ty * .9] + [r for *_, r in s.tail])]); rows = []
                for i, p in enumerate(P): d = unit(P[min(i + 1, m)] - P[max(i - 1, 0)]); o = unit(np.cross(d, V3(0, 0, 1))); z = np.cross(o, d); r = float(R(i / m)[0]); rows.append([(p + (o * math.cos(2 * pi * j / k) + z * math.sin(2 * pi * j / k)) * r, bd) for j in range(k + 1)])
                b.grid(rows, lambda i, j: (lerp(u0, u1, .28 + .44 * abs(j / k * 2 - 1)), .20 + .55 * i / m), lambda i, j: tone * 1.04, lambda i, j: P[i])
            m = 4 if b.q == 0 else 2
            for i in range(locks):
                c = lerp(.62, -.72, ((i * .618) % 1)); a0 = lerp(0, .62, i / max(1, locks - 1)) + b.r.uniform(0, .05); a1 = min(1, a0 + b.r.uniform(.34, .48)); pts, nr_, bi = [], [], []
                for j in range(m + 1): x = j / m; a = lerp(a0, a1, x); cc = lerp(c, c * .8 - .12, x); p, bd = s.raw(sg, a, cc, lerp(-.003, .005, smooth(0, .4, x))); pts.append(p); nr_.append(s.normal(sg, a, cc)); bi.append(bd)
                if a1 > .93 and not s.tail: pts[-1] = pts[-1] + unit(pts[-1] - pts[-2]) * over
                b.card(pts, nr_, bi, lambda k: width * lerp(1, .6, smooth(.5, 1, k)), lock_kind or kind, b.r.uniform(.96, 1.10))
    def uv(s, sg, a, c):
        x, y, h, d = s.f(a); x2, y2, *_ = s.f(min(1, a + .03)); x1, y1, *_ = s.f(max(0, a - .03)); t = unit(V3(x2 - x1, y2 - y1, 0)); px, py = x - t[1] * h * c, y + t[0] * h * c; tt = sg * px / Lock.X; py = max(py, lip_top(tt) + .002) if abs(tt) < 21 else py; _, _, i, w = SK.cast(tt, SK.elev(tt, py)); u = UVN[i]; return (float(u[:, 0] @ w), float(min(.80, u[:, 1] @ w)))

def plait(b, sh, long=.30, r=.036, n=6, tuft=.05):
    """A plait that hangs from the lowest point of a sheet, with a small metal band."""
    p0, bd = sh.at(0, sh.col(0)[2] - .02); q = b.q; n = n if q == 0 else 4; u0, u1 = sheets.STRIPS["straight0"]; step = long / (n + .5); wd = lambda k: r * lerp(1.15, .72, k); mid = lambda y: p0 + V3(0, -y, -.012 + .010 * math.sin(y / long * pi))
    m, c = (4, 3) if q == 0 else (3, 2)
    for k in range(n * 2):      # strands crossing to and fro
        sg = 1 if k % 2 else -1; y0 = step * (k * .5 - .55); R = wd(k / (2 * n)); rows = []
        for i in range(m + 1):
            x = i / m; row = []; ce = mid(max(-.01, y0 + step * 1.25 * x)) + V3(sg * R * lerp(1.0, -.25, x), 0, R * (.30 + .55 * math.sin(pi * min(1, x * 1.1)) ** .8)); h = step * .50 * math.sin(pi * lerp(.16, .86, x)) + .004
            for j in range(c + 1): z = j / c * 2 - 1; row.append((ce + V3(sg * .35 * z * h, z * h, -abs(z) ** 2 * R * .42), bd))
            rows.append(row)
        b.grid(rows, lambda i, j: (lerp(u0, u1, .22 + .56 * j / c), .14 + .46 * i / m), lambda i, j: lerp(.80, 1.06, math.sin(pi * i / m)) * (.86 if j in (0, c) else 1), lambda i, j: mid(y0 + step * .6) - V3(0, 0, .05))
    kk = 6 if q == 0 else 4; back = [[(mid(long * i / 3) + V3(math.sin(a) * wd(i / 3) * .86, 0, -math.cos(a) * wd(i / 3) * .7), bd) for a in np.linspace(-1.5, 1.5, 4)] for i in range(4)]; b.grid(back, lambda i, j: (lerp(u0, u1, .3 + .13 * j), .2 + .12 * i), lambda i, j: .74, lambda i, j: mid(long * i / 3) + V3(0, 0, .02))
    e = mid(long); ring = [[(e + V3(math.sin(a) * R, y, math.cos(a) * R * .85), bd) for a in np.linspace(0, 2 * pi, kk + 1)] for y, R in ((.008, wd(1) * .85), (.004, wd(1) * 1.05), (-.014, wd(1) * 1.05), (-.018, wd(1) * .85))]; b.grid(ring, lambda i, j: (lerp(u0, u1, .5), .35), lambda i, j: 1.0, lambda i, j: e, slot=1)
    for k in range(5 if q == 0 else 3): a = lerp(-1.1, 1.1, k / (4 if q == 0 else 2)); d = V3(math.sin(a) * .5, -1, .25 * math.cos(a)); P = [e + V3(math.sin(a) * .016, -.010, .012 * math.cos(a)) + unit(d) * tuft * x * V3(1 - .4 * x, 1, 1) for x in np.linspace(0, 1, 4)]; b.card(P, [V3(math.sin(a), 0, 1)] * 4, [bd] * 4, .040, "straight", 1.0)

# ---------- the beards ----------
EAR = 106      # here the beard meets the sideburn, just before the ear
CHEEK = [(0, .087), (5, .083), (11, .068), (16, .074), (20, .100), (24, .135), (29, .168), (38, .200), (52, .240), (68, .290), (82, .350), (91, .420), (97, .510), (101, .550), (EAR, .556)]; low = T_((0, -64), (30, -60), (60, -50), (85, -40), (98, -16), (EAR, 6))
cheek = lambda d=0.0: (lambda g: lambda t: g(t) + d * smooth(24, 45, abs(t)) * smooth(100, 80, abs(t)))(T_(*CHEEK))
side = lambda mid, ear, burn: T_((0, mid), (30, lerp(mid, ear, .25)), (76, ear), (96, burn), (EAR, burn))
def full_(b, thick, drop, taper, fwd, locks, width, over, kind="short", stand=0.0, d=0.0, burn=.014, layers=3, ear=.8, nt=(24, 14, 10, 7), nr=(7, 5, 3, 2), lump=None):
    th = side(thick, thick * ear, burn); f = th if lump is None else (lambda t: th(t) * lump(t)); dr = T_((0, 1), (16, .93), (30, .62), (46, .22), (62, 0), (EAR, 0)); s = Sheet(-EAR, EAR, cheek(d), low, f, lambda t: drop * dr(t), taper, fwd, ends=6); q = b.q; s.build(b, nt[q], nr[q], "short", locks=(locks, round(locks * .42), 0, 0)[q], layers=layers if q == 0 else 2, width=width * (1, 1.7, 1, 1)[q], over=over, lock_kind=kind, stand=stand); return s
def m_(b, way, hang=0.0, tail=None, locks=9, width=.036, tone=.88, **k): q = b.q; Lock(way, hang, tail).build(b, (7, 4, 3, 2)[q], (4, 3, 2, 2)[q], tone, (locks, round(locks * .45), 0, 0)[q], width * (1, 1.5, 1, 1)[q], **k)
B_, WITH = {}, {}
def beard(name, with_=None):
    def deco(fn): B_[name] = fn; WITH.update({name: with_} if with_ else {}); return fn
    return deco
@beard("beard:short", "moustache:_trim")
def short(b): full_(b, .021, .010, 0, 0, 22, .052, .010, burn=.010, layers=2)
@beard("beard:full", "moustache:_plain")
def full(b): full_(b, .046, .060, .05, .012, 18, .062, .030, d=.008, burn=.015)
@beard("beard:long", "moustache:_plain")
def long_(b): full_(b, .050, .34, .42, .030, 18, .066, .06, "straight", d=.008, burn=.015, nr=(10, 7, 4, 3), layers=3)
@beard("beard:wild", "moustache:_bushy")
def wild(b): full_(b, .082, .155, .02, .030, 19, .080, .055, "wavy", stand=.016, d=.024, burn=.026, lump=lambda t: 1 + .13 * math.sin(t * .19 + .6) + .08 * math.sin(t * .47), nr=(8, 6, 4, 2))
@beard("beard:braided", "moustache:_plain")
def braided(b):
    s = full_(b, .046, .075, .25, .020, 18, .062, .012, d=.008, burn=.015)
    if b.q < 3: plait(b, s)
@beard("beard:goatee")
def goatee(b): q = b.q; s = Sheet(-21, 21, T_((0, .070), (7, .066), (14, .046), (21, .010)), T_((0, -60), (21, -50)), .036, T_((0, .105), (10, .080), (21, .0)), .30, .020, ends=7); s.build(b, (12, 7, 4, 3)[q], (8, 5, 3, 2)[q], locks=(9, 4, 0, 0)[q], layers=3 if q == 0 else 2, width=.044 * (1, 1.5, 1, 1)[q], over=.034)
@beard("beard:circle", "moustache:_ring")
def circle(b): q = b.q; s = Sheet(-30, 30, T_((0, .087), (5, .082), (11, .066), (16, .072), (20, .098), (24, .128), (30, .135)), T_((0, -58), (18, -50), (30, -22)), T_((0, .026), (30, .018)), T_((0, .030), (20, .010), (30, 0)), .10, .006, ends=5); s.build(b, (14, 8, 5, 4)[q], (7, 4, 3, 2)[q], locks=(11, 5, 0, 0)[q], layers=3 if q == 0 else 2, width=.040 * (1, 1.5, 1, 1)[q], over=.014)
@beard("beard:chinstrap")
def chinstrap(b): q = b.q; s = Sheet(-EAR, EAR, T_((0, .030), (18, .034), (40, .045), (60, .075), (78, .135), (89, .240), (95, .400), (100, .545), (EAR, .556)), T_((0, -60), (30, -55), (60, -42), (85, -30), (98, 0), (EAR, 25)), side(.022, .018, .011), T_((0, .014), (30, .006), (60, 0), (EAR, 0)), ends=4); s.build(b, (24, 14, 10, 7)[q], (5, 4, 3, 2)[q], locks=(38, 14, 0, 0)[q], layers=1, width=.044 * (1, 1.8, 1, 1)[q], over=.010)
@beard("beard:chops")
def chops(b):
    q = b.q
    for sg in (1, -1): s = Sheet(*sorted((sg * 40, sg * EAR)), T_((40, .125), (48, .175), (62, .235), (78, .310), (90, .400), (97, .510), (101, .550), (EAR, .556)), T_((40, 0), (50, -20), (70, -36), (90, -30), (EAR, 5)), T_((40, .020), (56, .040), (76, .046), (96, .016), (EAR, .014)), T_((40, .008), (60, .020), (84, .010), (EAR, 0)), ends=9); s.build(b, (10, 6, 4, 3)[q], (7, 4, 3, 2)[q], locks=(9, 4, 0, 0)[q], layers=3 if q == 0 else 2, width=.056 * (1, 1.5, 1, 1)[q], over=.026)
# ---------- the moustaches: (t, y, half width, thickness) from the middle outwards ----------
@beard("moustache:_trim")
def m_trim(b): m_(b, [(0, .211, .018, .011), (9, .206, .021, .015), (17, .184, .020, .015), (23, .150, .019, .016), (26, .112, .018, .016)], locks=6, width=.030)
@beard("moustache:_plain")
def m_plain(b): m_(b, [(0, .210, .022, .020), (9, .204, .026, .028), (17, .180, .026, .030), (24, .143, .025, .030), (28, .100, .022, .024)], hang=.004, locks=8, width=.038)
@beard("moustache:_bushy")
def m_bushy(b): m_(b, [(0, .210, .025, .028), (9, .202, .030, .040), (17, .177, .032, .044), (25, .138, .032, .046), (30, .095, .026, .036)], hang=.010, locks=9, width=.046, lock_kind="wavy")
@beard("moustache:_ring")
def m_ring(b): m_(b, [(0, .210, .015, .012), (9, .205, .018, .017), (17, .184, .017, .018), (23, .150, .016, .018), (26, .112, .016, .018)], locks=6, width=.028)
@beard("moustache:chevron")
def chevron(b): m_(b, [(0, .212, .024, .022), (8, .208, .029, .032), (16, .188, .027, .031), (22, .162, .015, .018)], hang=.008, locks=9, width=.038)
@beard("moustache:walrus")
def walrus(b): m_(b, [(0, .210, .027, .034), (8, .204, .033, .048), (17, .176, .037, .052), (24, .132, .032, .044), (27, .092, .015, .020)], hang=.018, locks=11, width=.046, over=.018)
@beard("moustache:handlebar")
def handlebar(b): m_(b, [(0, .211, .018, .020), (8, .208, .023, .029), (16, .190, .019, .026), (22, .172, .013, .016)], hang=.004, tail=[(.022, -.006, .000, .012), (.046, -.004, -.006, .0095), (.066, .014, -.012, .0075), (.070, .038, -.012, .0055), (.054, .050, -.006, .0035)], locks=8, width=.030)
@beard("moustache:pencil")
def pencil(b): m_(b, [(1.2, .1945, .0055, .0045), (8, .193, .0075, .0065), (16, .175, .0065, .006), (21, .159, .003, .003)], locks=5, width=.016)
@beard("moustache:horseshoe")
def horseshoe(b): m_(b, [(0, .212, .021, .022), (9, .206, .025, .029), (17, .186, .023, .028), (23.5, .150, .020, .026), (26, .100, .019, .025), (26.5, .045, .018, .024), (26, .002, .014, .016)], hang=.004, locks=13, width=.036)
@beard("moustache:soft")
def soft(b): m_(b, [(1, .206, .013, .003), (8, .203, .016, .004), (16, .184, .013, .003), (21, .164, .006, .001)], locks=6, width=.024, tone=.80, volume=False, kind="short", lock_kind="wisp")
PAINT = {"moustache:soft": .30, "moustache:pencil": .62, "beard:short": .80, "moustache:_trim": .80, "beard:chinstrap": .78}      # how strongly the skin under it takes the colour of the hair (else .86)

def near(name, q): b = Beard(q, sum(map(ord, name)) + 7); B_[name](b); return b
def check(names):
    """How much of the mouth a beard hides, seen from the front and a little from the side: percent of the line of the mouth and of the lower lip, the worst of many moods."""
    MO = {"rest": {}, "smile": {"x:smile": 1.05}, "grin": {"x:grin": 1}, "aa": {"x:aa": .8}, "oo": {"x:oo": .8}, "sad": {"x:frown": .9}}; lipv = np.array(N.lipv); near_ = lambda P: lipv[np.argmin(np.linalg.norm(X0[lipv][None] - P[:, None], axis=2), axis=1)]; e = N.lip_edge; low_ = e[e[:, 1] < N.mouth_y - .012]; low_ = low_ * [1, .45, 1] + [0, .55 * N.mouth_y, 0]; line_ = N.lip_line[8:21]; out = {}
    for name in names:
        bs = [near(name, 0)] + ([near(WITH[name], 0)] if name in WITH else []); row = {}
        for mood, w in MO.items():
            Y = X0 + sum((k * head.moves(n) for n, k in w.items()), np.zeros_like(X0)); D = Y - X0; tr = [];
            for b in bs: P = np.array(b.p) + (D[np.array(b.i)] * np.array(b.w)[..., None]).sum(axis=1); tr.append(P[np.array(b.f)])
            R = np.concatenate(tr); P = R.reshape(-1, 3); T = np.arange(len(P)).reshape(-1, 3)
            for lab, L in (("line", line_), ("lower lip", low_)):
                o = L + D[near_(L)] + [0, 0, .004]; worst = 0
                for d in ((0, 0, 1), (.42, .05, .9), (-.42, .05, .9)): d = unit(V3(*d)); worst = max(worst, float((head.hits(o, np.tile(d, (len(o), 1)), P, T) < 8).mean()))
                row[lab] = max(row.get(lab, (0, "")), (worst, mood))
        out[name] = row; print(f"  mouth  {name:22s}" + "   ".join(f"{k} hidden {v * 100:3.0f} % ({m})" for k, (v, m) in row.items()), flush=True)
    return out

def far(name, q, B):
    """One still shape for people further away, in body units; it stands a little further off, because the far head is coarser."""
    import base; b = near(name, q); m = Mesh(); P = np.array(b.p); f = np.array(b.f); keep = np.array(b.sl) >= 0
    if not len(P): return None
    n = np.array(b.n); flip = (np.cross(P[f[:, 1]] - P[f[:, 0]], P[f[:, 2]] - P[f[:, 0]]) * n[f].sum(axis=1)).sum(axis=1) < 0; f[flip] = f[flip][:, ::-1]      # every face looks the way its normals do
    m.v = [base.head_at(p + k * (.010 if q == 2 else .016)) for p, k in zip(P, n)]; m.w = [W(head=1)] * len(P); m.f = [tuple(x) for x in f]; m.a = [("metal" if b.sl[x[0]] else "hair", float(np.mean([b.tone[i] for i in x])), "") for x in f]; u0, u1 = sheets.STRIPS["straight0"]
    return m, dict(corner=[[(lerp(u0, u1, .3 + .4 * (j % 2)), .3) for j in range(3)] for _ in m.f], normals=n, asis=True, noao=True, meta=dict(card=1))

if __name__ == "__main__":
    a = [x for x in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])]; only = "near" in a; names = [x for x in a if x != "near"] or list(B_); t0 = time.time(); B = None
    if not only: import base; B = base.load()
    pk = Pack("beards", B); info = [{}, {}]
    for name in names:
        rec = [{}, {}]; tri = []
        for q in (0, 1):
            b = near(name, q); put = lambda x: pk.put(x, int(q == 0)); P = np.array(b.p); I = np.array(b.i); Wt = np.round(np.array(b.w) * 255).astype(int); Wt = np.clip(Wt, 0, 255); Wt[np.arange(len(Wt)), Wt.argmax(axis=1)] += 255 - Wt.sum(axis=1); O = P - (X0[I] * (Wt / 255.)[..., None]).sum(axis=1)
            rec[int(q == 0)][q] = dict(n=len(P), t=len(b.f), b=put(I.astype("<u2")), w=put(Wt.astype("u1")), o=put(np.round(O * 32767).astype("<i2")), nr=put(np.round(np.array(b.n) * 127).astype("i1")), uv=put(np.round(np.array(b.uv) * 4000).astype("<i2")), c=put(np.clip(np.round(np.array(b.tone) / 1.25 * 255), 0, 255).astype("u1")), s=put(np.array(b.sl, "u1")), i=put(np.array(b.f, "<u2"))); tri.append(len(b.f))
            if q == 1: area = [[round(v, 4) for p in A for v in p] for A in b.area]
        for h in (0, 1): info[h][name] = dict(q=rec[h], **({"with": WITH[name]} if name in WITH and h == 0 else {}), **({"area": area, "paint": PAINT.get(name, .86)} if h == 0 else {}))
        if B is not None:
            for q in (2, 3):
                if q == 3 and name.split(":")[0] == "moustache" and name not in ("moustache:walrus", "moustache:_bushy"): continue
                if name in ("moustache:soft", "moustache:pencil"): continue
                r = far(name, q, B)
                if r: pk.part(name, r[0], q, **r[1]); tri.append(len(r[0].f))
        print(f"  {name}: {' / '.join(map(str, tri))} triangles", flush=True)
    pk.extra["beards"] = info[0]
    if pk.parts[1] or True:      # the finest level is a file of its own, loaded later
        import struct as _s
        hi = save("people-beards-hi.bin", {"module": "beards", "beards": info[1], "parts": {}}, pk.buf[1]); lo = save("people-beards.bin", {"module": "beards", **pk.extra, "parts": pk.parts[0]}, pk.buf[0]); print("written kB", round(lo / 1024), round(hi / 1024))
    check([n for n in names if ":_" not in n]); print("time", round(time.time() - t0, 1))
