"""Things that only the running game has, made with the town kit: what lies on the road, what spans it, and what stands beside it.
1 kit unit = 2.6 m, so U(x) turns metres into units. LIST: name -> options for world.py (which levels of detail, which view)."""
import math, random
from registry import asset
from kit import *
PI = math.pi
def U(x): return x / 2.6
LIST = {}
def prop(name, w=1, d=1, lods=(1, 2), view="side", ground=True, reach=.42, seed=None, colors=None, **o):
    LIST[name] = dict(lods=lods, view=view, **o); return asset(name, w, d, "runner", seed, colors, reach, ground, "prop")
RED, WHITE, YEL = "#B23A2C", "#EFE9DC", "#E0A72C"

# ---------- on the road (seen from near: finest level) ----------
@prop("kiste", lods=(0,), view="all")
def kiste(k):
    """A wooden transport crate .95 x .74 x .95 m: boards with gaps, corner posts, slanting braces, iron corners, a loose lid."""
    w, h = U(.95), U(.74); c, c2 = "#B08350", "#EDE3CC"; t = U(.045)      # (the frame is painted cream: a brown crate on a brown forest road must be seen in time)
    k.box(w - 2 * t, h - .01, w - 2 * t, "#3A2A1C", 0, .004, 0, surf="planks", b=0)
    for f in ("+z", "-z", "+x", "-x"):
        with k.on(f, w / 2 - t):
            for i in range(4): hh = (h - .012) / 4; k.plaque((k.R.random() - .5) * .004, .006 + hh * (i + .5), w - .004, hh - .007, t * .55, c if i % 2 else "#B58B58", surf="planks", b=.004, grid=4)
            for s in (-1, 1): k.plaque(s * (w / 2 - .024), h / 2, .052, h, t, c2, z=0, surf="painted", b=.005, wob=None)
            k.bar((-w / 2 + .05, .035, t * .5 + .004), (w / 2 - .05, h - .035, t * .5 + .004), .050, t * .9, c2, "painted", (0, 0, 1), .005, hide="-z")
            for s in (-1, 1):
                for y in (.022, h - .022): k.plaque(s * (w / 2 - .020), y, .042, .040, .006, IRON, z=t, b=.002); k.ball(.0045, IRON, s * (w / 2 - .022), y, t + .007, seg=6)
    for i in range(5): d = w / 5; k.box(w + .010, .020, d - .006, "#B58B58" if i % 2 else c, (k.R.random() - .5) * .008, h - .006, -w / 2 + d * (i + .5), surf="planks", b=.004)
    for s in (-1, 1): k.box(.044, .016, w - .02, c2, s * w * .30, h + .013, 0, surf="painted", b=.004)
@prop("kiste2", lods=(0,), view="all")
def kiste2(k):
    """The same size, open and full of apples and straw."""
    w, h = U(.95), U(.70); c, c2 = "#A07C50", "#EDE3CC"; t = U(.04)
    k.box(w - 2 * t, h * .80, w - 2 * t, "#4A3522", 0, .004, 0, surf="planks", b=0)
    for f in ("+z", "-z", "+x", "-x"):
        with k.on(f, w / 2 - t):
            for i in range(3): hh = h / 3; k.plaque(0, hh * (i + .5), w - .004, hh - .016, t * .55, c if i % 2 else "#A2845A", surf="planks", b=.004, grid=4)
            for s in (-1, 1): k.plaque(s * (w / 2 - .024), h / 2 + .006, .050, h + .012, t, c2, surf="painted", b=.005)
            k.plaque(0, h - .022, w - .06, .044, t * .9, c2, surf="painted", b=.005)
    r = random.Random(5); k.lathe([(w * .60, h * .80), (w * .44, h * .90), (0, h * .97)], "#C8A860", 12, surf="straw", cap=False)
    for i in range(34):
        a, q = i * 2.4, math.sqrt((i + .5) / 34) * w * .43; x, z = math.sin(a) * q, math.cos(a) * q; k.ball(.030 + r.random() * .004, ("#B4392A", "#C24A30", "#C98A34", "#A6402C")[i % 4], x * 1.02, h * .93 + (1 - (q / w / .43) ** 2) * .035, z * 1.02, seg=7, surf="painted")
@prop("schranke", lods=(0,), view="all")
def schranke(k):
    """A road-works barrier: a red and white board on two trestles, two amber lamps, a sagging chain. Bar 1.36 x .30 m, middle at .64 m."""
    W, H, Y = U(1.36), U(.30), U(.64); y0, y1 = Y - H / 2, Y + H / 2; t = .012
    for z, s in ((t, 1), (-t, -1)):
        k.poly([(-s * W / 2, y0, z), (s * W / 2, y0, z), (s * W / 2, y1, z), (-s * W / 2, y1, z)], [(0, 0), (.9, 0), (.9, .2), (0, .2)], WHITE, "painted", (0, 0, s))
        n = 5; p = W / n
        for i in range(-1, n):   # slanting stripes, cut at the ends of the board
            x = -W / 2 + p * i; q = [(x, y0), (x + p * .5, y0), (x + p * .5 + H * .8, y1), (x + H * .8, y1)]; out = []
            for lim, sg in ((-W / 2, 1), (W / 2, -1)):
                src = q; q = []
                for a, b in zip(src, src[1:] + src[:1]):
                    ia, ib = sg * (a[0] - lim) >= 0, sg * (b[0] - lim) >= 0
                    if ia: q.append(a)
                    if ia != ib: u = (lim - a[0]) / (b[0] - a[0]); q.append((lim, a[1] + (b[1] - a[1]) * u))
                if len(q) < 3: break
            if len(q) >= 3: q = q if s > 0 else q[::-1]; k.poly([(a, b, z + s * .009) for a, b in q], [(a / .6, b / .6) for a, b in q], RED, "painted", (0, 0, s))
    for y in (y0, y1): k.box(W + .012, .012, .034, "#D8D2C4", 0, y - .006, 0, b=.004)
    for s in (-1, 1): k.box(.012, H, .034, "#D8D2C4", s * W / 2, y0, 0, b=.004, vert=True)
    for s in (-1, 1):
        x = s * U(.52)
        for q in (-1, 1): k.bar((x, .006, q * U(.27)), (x, y1 + .006, q * .018), .034, .022, "#C98A34", "timber", (1, 0, 0), .004); k.box(.050, .014, .070, "#2E2C2A", x, 0, q * U(.27), b=.004, surf="painted")
        k.box(.022, .020, U(.36), "#C98A34", x, U(.22), 0, surf="timber", b=.004)
        k.lathe([(.022, 0), (.024, .008), (.014, .014)], "#3A3A3C", 10, x, y1 + .006, 0)
        with k.having(finish="glass"): k.lathe([(.024, 0), (.030, .012), (.030, .036), (.020, .050), (0, .054)], "#E8961E", 12, x, y1 + .018, 0, cap=False)
@prop("pfosten", lods=(0,), view="all")
def pfosten(k):
    """The road sign with the two arrows: a cast-iron foot, a red and white pole, a yellow board (the game draws the arrows on it)."""
    k.lathe([(.075, 0), (.078, .012), (.050, .026), (.040, .050), (.046, .062), (.030, .075)], IRON, 14)
    for i in range(8): a, b = .07 + i * .078, .07 + (i + 1) * .078; k.lathe([(.027, a), (.027, b)], RED if i % 2 else WHITE, 12, cap=False)
    k.lathe([(.031, .690), (.034, .700), (.031, .712)], IRON, 12); k.tube([(0, .69, 0), (0, 1.0, 0)], .020, IRON, 10); k.ball(.026, GOLD, 0, 1.008, 0, seg=10)
    w, h, y = U(1.25), U(.60), U(2.25)
    with k.at(0, y - h / 2, .026):
        k.box(w, h, .016, "#D9A02A", 0, 0, 0, b=.006, vert=False)
        for s in (-1, 1): k.box(w + .016, .018, .026, "#2F2A26", 0, (h - .010) if s > 0 else -.008, 0, b=.004); k.box(.018, h, .026, "#2F2A26", s * (w / 2), 0, 0, b=.004, vert=True)
        for s in (-1, 1): k.box(w * .7, .014, .010, IRON, 0, h * (.5 + s * .3), -.012, b=.002)
@prop("tor", lods=(1,), view="all")
def tor(k):
    """The gate of a question: two carved oak posts on stone feet, a beam with braces, and above it the frame of the sign with a small
    shingle roof. Posts at +-.8 m, beam at 2.3 m, sign 1.64 x .82 m around 2.82 m."""
    X, Y = U(.80), U(2.30); c, c2 = "#7C5836", "#5E4028"
    for s in (-1, 1):
        k.lathe([(.062, 0), (.066, .02), (.066, .070), (.050, .088)], "#FFFFFF", 12, s * X, 0, 0, surf="ashlar"); k.lathe([(.034, .085), (.036, .30), (.030, .33), (.036, .36), (.034, Y)], c, 12, s * X, 0, 0, surf="timber", cap=False)
        for y in (.30, .62): k.lathe([(.0385, y), (.0385, y + .020)], IRON, 12, s * X, 0, 0, cap=False)
        k.bar((s * X, Y - .16, 0), (s * (X - .16), Y - .015, 0), .030, .034, c2, "timber", (0, 0, 1), .005, keep=True)
    k.box(U(1.72), U(.15), U(.15), c, 0, Y - .029, 0, surf="timber", b=.010, keep=True)
    w, h, y = U(1.64), U(.82), U(2.82); y0, y1 = y - h / 2, y + h / 2
    k.box(w + .01, h, .022, "#E9DFC8", 0, y0, -.012, b=.004)
    for yy in (y0 - .014, y1 - .010): k.box(w + .05, .024, .040, c2, 0, yy, 0, surf="timber", b=.006, keep=True)
    for s in (-1, 1): k.box(.026, h, .040, c2, s * (w / 2 + .010), y0, 0, surf="timber", b=.006, vert=True, keep=True)
    e = .064
    for s in (1, -1): k.poly([(-s * (w / 2 + .05), y1 + .012, s * e), (s * (w / 2 + .05), y1 + .012, s * e), (s * (w / 2 + .05), y1 + .052, 0), (-s * (w / 2 + .05), y1 + .052, 0)], [(0, 0), (.9, 0), (.9, .10), (0, .10)], "#8A5A44", "shingle"); k.poly([(-s * (w / 2 + .05), y1 + .002, s * e), (s * (w / 2 + .05), y1 + .002, s * e), (s * (w / 2 + .05), y1 + .012, s * e), (-s * (w / 2 + .05), y1 + .012, s * e)], [(0, 0), (.9, 0), (.9, .02), (0, .02)], c2, "timber")
    k.poly([(-w / 2 - .05, y1 + .002, -e), (w / 2 + .05, y1 + .002, -e), (w / 2 + .05, y1 + .002, e), (-w / 2 - .05, y1 + .002, e)], [(0, 0), (.9, 0), (.9, .2), (0, .2)], c2, "planks")

# ---------- over the road ----------
@prop("stadttor", 4, 1, view="front", reach=.8)
def stadttor(k):
    """The old gate tower: the road runs through its arch (6.4 m wide, 5.6 m high). Stone below, timber and plaster above, a steep roof."""
    X, D, A = U(3.25), U(1.9), U(5.7); W = U(5.3); sp = A - X * .92; N = (18, 12, 8)[k.lod]; T0 = U(8.2); S = LAYERS["ashlar"]["size"]
    pts = [(-X, 0)] + [(-X * math.cos(PI * i / N), sp + X * .92 * math.sin(PI * i / N)) for i in range(N + 1)] + [(X, 0)]
    for z, s in ((D, 1),):
        with k.at(0, 0, z):
            for sx in (-1, 1): k.poly([(-W, 0, 0), (-X, 0, 0), (-X, sp, 0), (-W, sp, 0)] if sx < 0 else [(X, 0, 0), (W, 0, 0), (W, sp, 0), (X, sp, 0)], [(q / 1.0, r) for q, r in ([(-W, 0), (-X, 0), (-X, sp), (-W, sp)] if sx < 0 else [(X, 0), (W, 0), (W, sp), (X, sp)])], "#FFFFFF", "stonewall", (0, 0, 1))
            for i in range(N):
                a, b = pts[1 + i], pts[2 + i]; u = lambda p: (p[0], p[1]); xa, xb = -W + 2 * W * i / N, -W + 2 * W * (i + 1) / N; q = [a, b, (xb, T0), (xa, T0)]; k.poly([(*p, 0) for p in q], [u(p) for p in q], "#FFFFFF", "stonewall", (0, 0, 1))
            q = [(-W, sp), (-X, sp), (-W, T0)]; k.poly([(*p, 0) for p in q], q, "#FFFFFF", "stonewall", (0, 0, 1)); q = [(X, sp), (W, sp), (W, T0)]; k.poly([(*p, 0) for p in q], q, "#FFFFFF", "stonewall", (0, 0, 1))
            for i in range(N):   # the ring of cut stones
                a, b = pts[1 + i], pts[2 + i]; f = 1.13; o = lambda p: (p[0] * f, sp + (p[1] - sp) * f); q = [b, a, o(a), o(b)]; tt = .030 if i % 2 else .020; k.poly([(p[0], p[1], tt) for p in q[::-1]], [(i * .37, 0), (i * .37 + .20, 0), (i * .37 + .20, .2), (i * .37, .2)], "#F2E8D4", "ashlar", (0, 0, 1)); k.poly([(o(a)[0], o(a)[1], 0), (o(b)[0], o(b)[1], 0), (o(b)[0], o(b)[1], tt), (o(a)[0], o(a)[1], tt)][::-1], [(0, 0), (.2, 0), (.2, .04), (0, .04)], "#F2E8D4", "ashlar")
            for s_ in (-1, 1): k.quoins(s_ * W, .1, T0 - .05, side=-s_ if False else s_, h=.16, w=.24)
            for x in (-X * .80, X * .80): k.lantern(x * 1.42, U(3.4), .14, 1.8); k.tube([(x * 1.42, U(4.35), 0), (x * 1.42, U(4.35), .14)], .012, IRON, 6, keep=True)
            with k.at(0, A + .22, .02):   # the coat of arms: a pretzel under a crown
                k.lathe([(.24, 0), (.24, .02), (.21, .035), (0, .036)], "#C9A24A", 16, 0, 0, 0, surf="painted", cap=False) if False else None
                k.mesh([(-.17, .22, 0), (.17, .22, 0), (.17, 0, 0), (0, -.20, 0), (-.17, 0, 0), (-.17, .22, .03), (.17, .22, .03), (.17, 0, .03), (0, -.20, .03), (-.17, 0, .03)], [(5, 9, 8, 7, 6), (0, 1, 6, 5)[::-1], (1, 2, 7, 6)[::-1], (2, 3, 8, 7)[::-1], (3, 4, 9, 8)[::-1], (4, 0, 5, 9)[::-1]], "#7E2F28", "painted", 20)
                P = [(math.sin(t) * .11, .10 - .075 * math.cos(t) - .02) for t in (0,)]; R = [(-.10, .11), (-.13, .02), (-.06, -.06), (0, -.02), (.06, .10), (0, .13), (-.06, .10), (0, -.02), (.06, -.06), (.13, .02), (.10, .11)]
                k.tube([(x, y - .01, .045) for x, y in R], .016, GOLD, 6, keep=True)
    n = N
    for i in range(len(pts) - 1): a, b = pts[i], pts[i + 1]; k.poly([(a[0], a[1], D), (b[0], b[1], D), (b[0], b[1], -D), (a[0], a[1], -D)][::-1], [(0, i * .4), (0, i * .4 + .4), (2 * D, i * .4 + .4), (2 * D, i * .4)][::-1], "#FFFFFF", "stonewall", ao=.62)
    for f, w, o in (("+x", 2 * D, W), ("-x", 2 * D, W)):
        with k.on(f, o): k.wall(-w / 2, w / 2, 0, T0, "#FFFFFF", surf="stonewall")
    k.box(2 * W + .10, .07, 2 * D + .10, "#F2E8D4", 0, T0 - .03, 0, surf="ashlar", keep=True)
    H = U(2.7); wl = "#D9C39A"
    with k.on("+z", D - .03):
        k.wall(-W + .05, W - .05, T0 + .03, T0 + H, wl, [k.win(x, T0 + .30, .30, .44, None, frame="#E9E3D4", trim=DARKWOOD, box="red", bars=(1, 2)) for x in (-1.35, -.45, .45, 1.35)], ground=False)
        for x in (-W + .07, -1.75, -.90, 0, .90, 1.75, W - .07): k.timber((x, T0 + .04), (x, T0 + H), w=.075, t=.022)
        for y in (T0 + .07, T0 + H - .05): k.timber((-W + .05, y), (W - .05, y), w=.085, t=.024)
        for s in (-1, 1): k.timber((s * 1.79, T0 + .1), (s * (W - .12), T0 + H - .1), w=.06, t=.018); k.timber((s * 1.71, T0 + H - .1), (s * 1.62, T0 + .1), w=.06, t=.018)
    for f in ("+x", "-x"):
        with k.on(f, W - .05): k.wall(-D + .03, D - .03, T0 + .03, T0 + H, wl, [k.win(0, T0 + .30, .30, .44, None, trim=DARKWOOD)], ground=False)
    k.hip(2 * W - .1, 2 * D - .06, T0 + H, U(3.6), "#A8644A", ridge=2.2, over=.16)
    with k.at(0, T0 + H + U(2.6), 0): k.box(.44, .36, .44, WHITE, 0, .10, 0, surf="plaster", keep=True); k.pic(0, .13, .30, .30, "clock", .224); k.hip(.44, .44, .46, .62, "#5F6E68", over=.07, surf="shingle"); k.lathe([(.012, 1.06), (.03, 1.12), (.004, 1.32)], GOLD, 6, keep=True)
@prop("wimpel", 4, 1, view="all", lods=(1,), ground=False)
def wimpel(k):
    """A line of little flags across the street, hung between two houses at 5.6 m."""
    X, Y = U(5.6), U(6.0); C = ("#B23A2C", "#E3B23C", "#4F7F78", "#EFE6D2", "#6B5AA8"); y = lambda x: Y - .24 * (1 - (x / X) ** 2); n = 19
    k.tube([(x * X / 6, y(x * X / 6), 0) for x in range(-6, 7)], .0055, "#5B4A38", 4, keep=True)
    for i in range(n):
        x = -X + 2 * X * (i + .5) / n; w, h = .072, .165; a, b = (x - w, y(x - w), 0), (x + w, y(x + w), 0); q = .05 * math.sin(i * 1.7); c = (x, y(x) - h, q)
        k.poly([a, c, b], [(0, 0), (.1, .2), (.2, 0)], C[i % 5], "painted", (0, 0, 1), ao=1); k.poly([b, c, a], [(0, 0), (.1, .2), (.2, 0)], C[i % 5], "painted", (0, 0, -1), ao=.9)
@prop("sbahn", 5, 2, view="front")
def sbahn(k):
    """The city railway crosses the road on a riveted steel bridge (5.2 m of room below), with a yellow and red train on it."""
    L, Y, D = U(13), U(5.3), U(1.9); G = "#4F6B62"
    for z in (D,):
        k.box(2 * L, .30, .05, G, 0, Y, z, b=.010, keep=True); k.box(2 * L, .035, .15, G, 0, Y - .02, z, keep=True); k.box(2 * L, .035, .15, G, 0, Y + .28, z, keep=True)
        for i in range(-14, 15): k.box(.030, .27, .09, G, i * L / 14, Y + .01, z + .02, vert=True, keep=True, b=0) if not k.far or i % 2 == 0 else None
        for i in range(-7, 8): k.tube([(i * L / 7, Y + .30, z), (i * L / 7, Y + .62, z)], .010, G, 5, keep=True)
        for y in (.46, .62): k.tube([(-L, Y + y, z), (L, Y + y, z)], .010, G, 5, keep=True)
    k.poly([(-L, Y, D), (-L, Y, -D), (L, Y, -D), (L, Y, D)][::-1], [(0, 0), (0, 2), (8, 2), (8, 0)][::-1], "#5A5148", "planks", (0, -1, 0), ao=.5)
    for i in range(-6, 7): k.box(.06, .12, 2 * D, G, i * L / 6.5, Y - .10, 0, b=0, hide="+y", keep=True)
    for s in (-1, 1):
        x = s * U(4.35); k.box(U(1.2), Y - .10, 2 * D + .1, "#FFFFFF", x + s * .14, 0, 0, surf="stonewall", b=.02, keep=True, vert=True); k.box(U(1.36), .12, 2 * D + .2, "#FFFFFF", x + s * .14, Y - .20, 0, surf="ashlar", keep=True)
        with k.on("+z", D + .05): k.quad([(x + s * .14 - .16, .62, .006), (x + s * .14 + .16, .62, .006), (x + s * .14 + .16, 1.12, .006), (x + s * .14 - .16, 1.12, .006)], "poster1" if s < 0 else "poster2")
    ty = Y + .20; tw, th = U(2.7), U(3.1)
    for c, x0, x1 in ((0, -U(12.4), -.06), (1, .06, U(12.4))):
        k.box(x1 - x0, .10, tw * .8, "#33322F", (x0 + x1) / 2, ty, 0, keep=True)
        k.box(x1 - x0, .42, tw, "#A6352B", (x0 + x1) / 2, ty + .10, 0, b=.03, hide="+y", keep=True); k.box(x1 - x0, .58, tw, "#E2B13A", (x0 + x1) / 2, ty + .50, 0, b=.03, hide="-y+y", keep=True); k.box(x1 - x0 - .02, .10, tw - .06, "#8E8B84", (x0 + x1) / 2, ty + 1.07, 0, b=.04, keep=True)
        n = 8
        for i in range(n):
            w = (x1 - x0) / n; x = x0 + w * (i + .5)
            if i % 3 == 1:
                for q in (-1, 1): k.pic(x + q * w * .20, ty + .16, w * .36, .84, "win:%d" % ((i + q) % 8), tw / 2 + .004)
            else: k.pic(x, ty + .56, w * .82, .40, "win:%d" % (i % 8), tw / 2 + .004, crop=(0, .3, 1, .7))

# ---------- beside the road: town ----------
@prop("brunnen", 2, 2, lods=(1,), view="all")
def brunnen(k):
    """The market fountain: an eight-sided basin of worn stone, a column with four iron spouts and a golden pretzel on top."""
    seg = 15 if k.lod == 1 else 8; st = "#FFFFFF"
    k.lathe([(.80, 0), (.80, .06), (.72, .062), (.72, .07)], st, seg, surf="ashlar", smooth=False, keep=True); k.lathe([(.64, .06), (.66, .10), (.62, .30), (.68, .33), (.68, .38), (.60, .385), (.58, .36), (.56, .22)], st, seg, surf="ashlar", smooth=False, cap=False, keep=True)
    with k.having(finish="wet"): k.disc(.585, "#4E7480", 0, .335, 0, 16, surf="painted")
    k.lathe([(.16, .2), (.17, .40), (.13, .44), (.11, .50), (.085, .90), (.13, .96), (.14, 1.00), (.06, 1.03), (.05, 1.10)], st, 16, surf="ashlar", keep=True)
    for a in range(4):
        with k.at(ry=a * PI / 2): k.tube([(0, .70, .09), (0, .74, .20), (0, .73, .27), (0, .70, .29)], .012, IRON, 6, keep=True); k.having(finish="glass"); k.tube([(0, .70, .29), (0, .60, .33), (0, .44, .355), (0, .34, .36)], [.009, .010, .012, .018], "#BFD6DC", 6, keep=True)
    R = [(-.10, .11), (-.13, .02), (-.06, -.06), (0, -.02), (.06, .10), (0, .13), (-.06, .10), (0, -.02), (.06, -.06), (.13, .02), (.10, .11)]
    Q = [];
    for i in range(41): t = i / 40 * (len(R) - 1); j = min(len(R) - 2, int(t)); Q.append(lerp(R[j], R[j + 1], t - j))
    k.tube([(x * 1.25, y * 1.25 + 1.24, .012 * math.sin(i * .5)) for i, (x, y) in enumerate(Q)], .024, GOLD, 8, keep=True)
    for i in range(6): a = i * PI / 3 + .4; k.pot(math.sin(a) * .74, math.cos(a) * .74, "tulip" if i % 2 else "rose", 1.1, .062) if i % 3 else None
@prop("litfass", lods=(1,), view="all")
def litfass(k):
    """The round advertising column: printed posters under a little green tin roof."""
    r = U(.62); H = U(2.6); k.lathe([(r + .03, 0), (r + .03, .09), (r + .005, .12)], "#FFFFFF", 16, surf="ashlar", cap=False, keep=True); k.lathe([(r, .11), (r, H)], "#C9BFA8", 16, cap=False, surf="plaster", keep=True)
    for i, n in enumerate(("poster1", "poster2", "menu", "poster2", "poster1", "menu2")):
        a0 = i * PI / 3; e = .46; m = 3; c = k.cell(n); h0, h1 = .24 + .05 * (i % 2), .24 + .05 * (i % 2) + .58
        for j in range(m):
            b0, b1 = a0 - e + 2 * e * j / m, a0 - e + 2 * e * (j + 1) / m; R = r + .006; u = lambda t: c[0][0] + (c[1][0] - c[0][0]) * t; k.poly([(math.sin(b0) * R, h0, math.cos(b0) * R), (math.sin(b1) * R, h0, math.cos(b1) * R), (math.sin(b1) * R, h1, math.cos(b1) * R), (math.sin(b0) * R, h1, math.cos(b0) * R)], [(u(j / m), c[0][1]), (u((j + 1) / m), c[0][1]), (u((j + 1) / m), c[2][1]), (u(j / m), c[2][1])], "#FFFFFF", "art", [(math.sin(b), 0, math.cos(b)) for b in (b0, b1, b1, b0)])
    k.lathe([(r + .02, H), (r + .06, H + .02), (r + .06, H + .06), (r * .7, H + .15), (.05, H + .24), (.03, H + .32), (0, H + .34)], "#4C6A58", 16, cap=False, keep=True)
@prop("fahrrad", lods=(1,), view="all", ground=False)
def fahrrad(k):
    """A town bicycle with a basket, leaning a little to one side."""
    with k.at(rz=0, rx=-.10):
        c = "#3F6E72"; wr = U(.34); X = U(.55); tb = lambda p, r=.0075, col=c: k.tube([(a, b, e) for a, b, e in p], r, col, 5, keep=True)
        for x in (-X, X):
            n = 14; k.tube([(x + math.sin(2 * PI * i / n) * wr, wr + math.cos(2 * PI * i / n) * wr, 0) for i in range(n + 1)], .010, "#2B2A29", 5, closed=True, keep=True, surf="painted")
            q = [(x - wr, 0, 0), (x + wr, 0, 0), (x + wr, 2 * wr, 0), (x - wr, 2 * wr, 0)]; k.poly(q, k.cell("wheel"), "#D8D8D8", "cut", (0, 0, 1), two=True) if False else [tb([(x, wr, 0), (x + math.sin(a) * wr, wr + math.cos(a) * wr, 0)], .0022, ZINC) for a in (0, 1.05, 2.1, 3.14, 4.2, 5.25)]
            tb([(x + math.sin(a) * (wr + .02), wr + math.cos(a) * (wr + .02), 0) for a in ((-1.4, -.7, 0, .7, 1.2) if x < 0 else (-1.2, -.6, 0, .6))], .012)
        s, h, b = (-U(.18), U(.80), 0), (U(.36), U(.86), 0), (-U(.06), U(.28), 0); tb([b, s]); tb([b, h]); tb([(-X, wr, 0), b]); tb([(-X, wr, 0), lerp(b, s, .8)]); tb([(U(.33), U(1.05), 0), (X, wr, 0)], .009); tb([(U(.33), U(1.05), 0), (U(.30), U(1.08), .10), (U(.18), U(1.05), .13)], .007, ZINC); tb([(U(.33), U(1.05), 0), (U(.30), U(1.08), -.10), (U(.18), U(1.05), -.13)], .007, ZINC)
        k.box(.13, .030, .075, "#5A3B28", s[0] - .02, s[1] + .02, 0, b=.012, keep=True); k.lathe([(.055, 0), (.075, .11), (.070, .11)], "#A9804F", 10, X * .92, U(.80), 0, surf="straw", cap=False, sx=1, sz=1.2, keep=True); k.plant("tulip", X * .92, U(.86), 0, .13, .16, n=3)
        k.lathe([(.016, -.008), (.016, .008)], IRON, 8, b[0], b[1], .0, keep=True); tb([(b[0], b[1], .02), (b[0] + .05, b[1] - .05, .03)], .006, IRON); k.box(.045, .012, .03, "#2B2A29", b[0] + .05, b[1] - .06, .045, b=0, keep=True)
@prop("poller", lods=(1,), view="all")
def poller(k): k.lathe([(.050, 0), (.052, .03), (.036, .045), (.032, .27), (.040, .285), (.036, .30), (.030, .33), (0, .345)], IRON, 10, keep=True)
@prop("kasten", lods=(1,), view="all")
def kasten(k):
    """A yellow letter box on a post."""
    k.box(.03, .30, .03, IRON, 0, 0, 0, vert=True, keep=True)
    with k.at(0, .28, 0): k.box(.20, .24, .13, "#D9A21E", 0, 0, 0, b=.018, vert=True, keep=True); k.box(.22, .03, .15, "#D9A21E", 0, .235, 0, b=.012, keep=True); k.plaque(0, .185, .13, .018, .006, "#2B2622", z=.065, keep=True); k.plaque(0, .08, .11, .07, .004, "#F2ECDC", z=.065, keep=True)
@prop("steinbruestung", 2, 1, lods=(1,), view="all")
def steinbruestung(k):
    """4 m of the parapet of an old stone bridge."""
    L = U(4.0); k.box(L - .02, .26, .15, "#FFFFFF", 0, -.35 + .35, 0, surf="stonewall", b=.012, hide="-y", keep=True); k.box(L, .05, .21, "#F2E8D4", 0, .255, 0, surf="ashlar", b=.012, keep=True)
    k.box(.24, .40, .24, "#FFFFFF", -L / 2, -.02, 0, surf="ashlar", b=.014, vert=True, keep=True); k.box(.29, .05, .29, "#F2E8D4", -L / 2, .38, 0, surf="ashlar", b=.014, keep=True); k.ball(.085, "#F2E8D4", -L / 2, .50, 0, seg=12, surf="ashlar", keep=True)
    with k.at(0, 0, 0): k.poly([(-L / 2, -.75, .105), (L / 2, -.75, .105), (L / 2, 0, .105), (-L / 2, 0, .105)], [(0, 0), (L, 0), (L, .75), (0, .75)], "#FFFFFF", "stonewall", (0, 0, 1)); k.poly([(L / 2, -.75, -.105), (-L / 2, -.75, -.105), (-L / 2, 0, -.105), (L / 2, 0, -.105)], [(0, 0), (L, 0), (L, .75), (0, .75)], "#FFFFFF", "stonewall", (0, 0, -1))
@prop("bude", 1, 1, view="side")
def bude(k):
    """A market stall: striped cloth over trays of fruit, a barrel, a chalk board."""
    wood, wl = "#6E5139", "#9C7A54"; w = .92
    k.patch(k.rectpts(-.5, .5, -.5, .5), "paving")
    for s in (-1, 1): k.post(s * w / 2, -.30, 1.02, wood, .034); k.post(s * w / 2, .20, .92, wood, .034)
    k.awning(0, 1.02, w + .10, .66, ("#A8402F", "#EFE6D2"), .13, -.32, valance=.07)
    k.box(w - .04, .028, .52, wl, 0, .285, -.05, surf="planks", keep=True); k.box(w - .06, .27, .02, wood, 0, .015, .19, surf="planks", keep=True)
    with k.at(0, .315, 0, rx=.16):
        for i, n in enumerate(("apfel", "karotte", "salat", "orange")):
            for z in (-.18, .06): k.crate(-.33 + i * .22, .03 if z < 0 else 0, z, ("apfel", "tomate", "salat", "orange", "brot", "kaese")[(i + (z > 0) * 2) % 6], .20, .20, .07)
    k.lathe([(.10, 0), (.13, .14), (.10, .28)], "#8A6440", 12, .56, 0, .22, surf="planks", keep=True); k.heap("kartoffel", .16, .16, .27) if False else None
    with k.at(-.60, 0, .24, ry=.25, rx=-.18): k.box(.26, .40, .018, wood, 0, 0, 0, surf="timber", vert=True, keep=True); k.pic(0, .04, .20, .32, "menu", .011)

# ---------- beside the road: city ----------
def rows(k, w, y0, n, H, cols, ww, wh, frame, trim, colr, surf, seed=0, sill=None, bars=(1, 1), first=0, box=0):
    out = []
    for f in range(n):
        for c in range(cols): x = -w / 2 + w * (c + .5) / cols; out.append(k.win(x, y0 + f * H + (H - wh) * .45, ww, wh, (c * 3 + f * 5 + seed) % 8, frame=frame, trim=trim, sill=sill, bars=bars, box="red" if box and (c + f * 2) % box == 0 else None))
    return out
@prop("block1", 2, 2)
def block1(k):
    """A city house of five storeys: a glass shop front below, brick above, white windows, a set-back top floor with a roof garden."""
    w, d, z = 1.86, 1.20, -.30; f = z + d / 2; G = 1.10; H = .92; top = G + 4 * H
    k.patch(k.rectpts(-1, 1, -.9, 1), "paving")
    with k.on("+z", f):
        k.wall(-w / 2, w / 2, 0, G, "#8C8880", [k.win(-.46, .12, .78, .80, "shop:cafe", frame="#2F3436", sill=None, bars=(2, 1), depth=.10), k.win(.62, .12, .46, .80, "shop:buch", frame="#2F3436", sill=None, depth=.10), k.door(.17, .02, .34, .86, "#3A4A4E", glass=True, frame="#2F3436", step=1, lamp=False)], surf="ashlar", ground=False)
        k.wall(-w / 2, w / 2, G, top, "#FFFFFF", rows(k, w, G, 4, H, 4, .28, .54, "#EDE9DF", "#E4DAC6", "", "brick", 1, STONE), surf="brick", ground=False); k.plaque(0, G - .03, w + .04, .12, .05, "#E4DAC6", surf="ashlar", keep=True); k.plaque(0, top, w + .08, .10, .07, "#E4DAC6", surf="ashlar", keep=True)
        k.awning(-.46, .98, .84, .36, ("#2F5D5A", "#EFE6D2"), .10, .01)
        with k.at(0, G - .03, .052): k.sign("cafe", -.46, 0, .44, 0)
    for s in ("+x", "-x"):
        with k.on(s, w / 2, -z if s == "+x" else z): k.wall(-d / 2, d / 2, 0, G, "#8C8880", surf="ashlar", ground=False); k.wall(-d / 2, d / 2, G, top, "#FFFFFF", rows(k, d, G, 4, H, 2, .28, .54, "#EDE9DF", "#E4DAC6", "", "brick", 4, STONE), surf="brick", ground=False)
    k.box(w + .02, .03, d + .02, "#7E7A74", 0, top + .02, z, surf="gravel", keep=True); k.box(w - .5, .62, d - .4, "#D9D3C6", 0, top + .03, z - .1, surf="plaster", keep=True)
    with k.on("+z", f - .30): k.pic(-.3, top + .10, .5, .46, "win:3", .004); k.pic(.32, top + .10, .5, .46, "win:6", .004)
    k.box(w - .42, .05, d - .32, "#5F6468", 0, top + .65, z - .1, keep=True)
    for i in range(5): k.plant(("shrub", "leafy", "lavender")[i % 3], -.75 + i * .37, top + .03, f - .10, .34, .34, n=2)
@prop("block2", 2, 2)
def block2(k):
    """A plastered block of flats with balconies: flower boxes, a bay on the corner, a bakery-sized shop below."""
    w, d, z = 1.84, 1.20, -.30; f = z + d / 2; G = 1.06; H = .86; n = 5; top = G + n * H; wall = "wall"
    k.patch(k.rectpts(-1, 1, -.9, 1), "paving")
    with k.on("+z", f):
        k.wall(-w / 2, w / 2, 0, G, "#B9AFA0", [k.win(.42, .14, .84, .74, "shop:friseur", frame="#EDE9DF", sill=None, bars=(2, 1), depth=.10), k.door(-.60, .02, .34, .84, "door", glass=True, step=1, lamp=False), k.win(-.20, .26, .26, .52, 2, frame="#EDE9DF")], surf="ashlar", ground=False)
        k.wall(-w / 2, w / 2, G, top, wall, rows(k, w, G, n, H, 3, .34, .60, "#EDE9DF", "#EFE8DA", "", "plaster", 2, None, (2, 1)), ground=False); k.plaque(0, G, w + .04, .07, .05, "#EFE8DA", surf="ashlar", keep=True); k.plaque(0, top, w + .10, .09, .09, "#EFE8DA", surf="ashlar", keep=True)
        for i in range(n):
            x = -w / 3 if i % 2 == 0 else 0
            for x in ((-w / 3, w / 3) if i % 2 == 0 else (0,)):
                y = G + i * H + .04; k.box(.52, .045, .28, "#D8D0C0", x, y, .14, surf="plaster", keep=True)
                for a, b in (((x - .25, .27), (x + .25, .27)), ((x - .25, .0), (x - .25, .27)), ((x + .25, .0), (x + .25, .27))):
                    p, q = (a[0], y + .045, a[1]), (b[0], y + .045, b[1]); c = k.cell("rail", 0, 0, .9 if a[1] == b[1] else .45, 1); k.poly([p, q, add(q, (0, .24, 0)), add(p, (0, .24, 0))], c, "#3B3D42", "cut", two=True); k.tube([add(p, (0, .245, 0)), add(q, (0, .245, 0))], .009, IRON, 4, keep=True)
                k.flowers(x, y + .24, .285, .40, "red" if i % 2 else "mix", .13) if not k.far else None
        k.awning(.42, .97, .90, .34, ("#B8862F", "#EFE6D2"), .10, .01)
    for s in ("+x", "-x"):
        with k.on(s, w / 2, -z if s == "+x" else z): k.wall(-d / 2, d / 2, 0, G, "#B9AFA0", surf="ashlar", ground=False); k.wall(-d / 2, d / 2, G, top, wall, rows(k, d, G, n, H, 2, .28, .54, "#EDE9DF", "#EFE8DA", "", "plaster", 5, None), ground=False)
    k.hip(w, d, top + .04, .55, "roof", ridge=.9, over=.09, z=z, surf="metal")
LIST["block2"]["colors"] = {}
@prop("block3", 2, 2)
def block3(k):
    """An office house: pale stone ribs, tall glass, a recessed entrance, a green roof edge. Seven storeys."""
    w, d, z = 1.90, 1.24, -.30; f = z + d / 2; G = 1.16; H = .80; n = 6; top = G + n * H; st = "#EEE7DA"
    k.patch(k.rectpts(-1, 1, -.9, 1), "paving")
    for s, L, o, c in (("+z", w, f, 0), ("+x", d, w / 2, -z), ("-x", d, w / 2, z)):
        with k.on(s, o, c):
            m = 4 if s == "+z" else 3; p = L / m
            k.poly([(-L / 2, 0, -.03), (L / 2, 0, -.03), (L / 2, top, -.03), (-L / 2, top, -.03)], [(0, 0), (1, 0), (1, 2), (0, 2)], "#3A4144", "painted", (0, 0, 1))
            for i in range(m):
                x = -L / 2 + p * (i + .5)
                k.pic(x, .10, p * .90, G - .22, ("shop:imbiss", "shop:buch", "shop:cafe", "shop:brot", "shop:eis")[i % 5], -.022, crop=(.15, 0, .85, 1), finish=None) if False else None
                with k.having(finish="glass"):
                    k.pic(x, .08, p * .92, G - .22, ("shop:imbiss", "shop:buch", "shop:cafe", "shop:brot", "shop:eis")[i % 5], -.022, crop=(.15, 0, .85, 1))
                    for j in range(n):
                        y = G + j * H
                        for q in ((-1, 1) if not k.far else (0,)): k.pic(x + q * p * .22, y + .06, p * (.42 if q else .88), H - .14, "win:%d" % ((i * 3 + j * 5 + (q > 0) * 2) % 8), -.020, crop=(.04, .10, .96, .90))
            for i in range(m + 1): x = -L / 2 + p * i; k.box(.075, top + .04, .05, st, min(L / 2 - .02, max(-L / 2 + .02, x)), 0, .0, surf="plaster", vert=True, b=.008, hide="-y-z", keep=True)
            for j in range(n + 1): k.plaque(0, G + j * H - .02, L, .085 if j else .16, .030, st, z=-.028, surf="plaster", keep=True)
    k.box(w + .10, .10, d + .10, st, 0, top + .02, z, surf="ashlar", keep=True)
    for i in range(6): k.plant(("shrub", "ivy", "leafy")[i % 3], -.80 + i * .32, top + .10, f - .03, .36, .30, n=2)
    k.box(.7, .34, .5, "#8E8B84", .3, top + .1, z - .1, surf="metal", keep=True)
@prop("ubahn", lods=(1,), view="all")
def ubahn(k):
    """The entrance of the underground: a blue cube with a white U on a mast, railings, steps going down."""
    k.tube([(0, 0, 0), (0, 1.22, 0)], .022, "#5B6468", 8, keep=True); k.lathe([(.07, 0), (.07, .02), (.03, .05)], IRON, 10, keep=True); s = .36
    k.box(s, s, s, "#1F4F9A", 0, 1.20, 0, b=.02, keep=True, vert=True)
    for a in range(4):
        with k.at(0, 1.20, 0, ry=a * PI / 2):
            z = s / 2 + .004
            for x0, x1, y0, y1 in ((-.10, -.045, .11, .29), (.045, .10, .11, .29), (-.10, .10, .065, .118)): k.poly([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 0), (.1, 0), (.1, .1), (0, .1)], "#F6F4EE", "painted", (0, 0, 1))
    for x in (-.16, .16): pass
@prop("ampel", lods=(1,), view="all")
def ampel(k):
    """A traffic light on a mast: green."""
    k.tube([(0, 0, 0), (0, 1.02, 0)], .020, "#6E767A", 8, keep=True); k.lathe([(.05, 0), (.05, .02), (.024, .05)], IRON, 10, keep=True); k.box(.13, .36, .10, "#2C3430", 0, .92, .02, b=.014, vert=True, keep=True)
    for i, c in enumerate(("#2FB36A", "#5A4416", "#5A1E1A")):
        with k.at(0, .98 + i * .115, .072, rx=PI / 2):
            with k.having(finish="glass"): k.lathe([(.042, 0), (.030, .010), (0, .014)], c, 10, cap=False, keep=True)
@prop("wartehaus", 1, 1, lods=(1,))
def wartehaus(k):
    """A bus shelter: glass on a steel frame, a bench, the yellow and green H of a German stop."""
    G = "#5B6468"; w, d, h = .92, .40, .86
    for x in (-w / 2, w / 2):
        for z in (-d / 2, d / 2): k.box(.030, h, .030, G, x, 0, z, vert=True, keep=True)
    k.box(w + .12, .035, d + .16, "#4C5A5E", 0, h, .02, b=.010, keep=True)
    with k.having(finish="glass"): k.quad([(-w / 2 + .02, .10, -d / 2), (w / 2 - .02, .10, -d / 2), (w / 2 - .02, h - .06, -d / 2), (-w / 2 + .02, h - .06, -d / 2)], k.cell("map"), "#CFE0E0")
    k.box(w * .7, .025, .14, "#8A6440", -.05, .17, -.08, surf="timber", keep=True); [k.box(.02, .17, .10, G, x, 0, -.08, vert=True, keep=True) for x in (-.3, .2)]
    k.tube([(w / 2 + .18, 0, .15), (w / 2 + .18, 1.02, .15)], .014, G, 6, keep=True)
    with k.at(w / 2 + .18, .95, .15, rx=PI / 2): k.lathe([(.105, -.008), (.105, .008)], "#2E7D4F", 16, keep=True); k.disc(.088, "#E8C23A", 0, .010, 0, 16); [k.poly([(a, .012, b), (c, .012, b), (c, .012, e), (a, .012, e)], [(0, 0), (.1, 0), (.1, .1), (0, .1)], "#2E7D4F", "painted", (0, 1, 0)) for a, c, b, e in ((-.050, -.026, .05, -.05), (.026, .050, .05, -.05), (-.03, .03, .012, -.012))]

# ---------- beside the road: forest and mountains ----------
@prop("holzstapel", 1, 1, lods=(1,), view="all")
def holzstapel(k):
    """Cut logs piled between two stakes."""
    r = random.Random(3); L = U(1.7)
    for j, n in enumerate((5, 4, 5, 4)):
        for i in range(n):
            q = .066 + r.random() * .012; x = (i - (n - 1) / 2) * .148 + r.uniform(-.008, .008); y = .070 + j * .124; o = r.uniform(-.03, .03); k.tube([(x, y, -L / 2 + o), (x, y, L / 2 + o)], q, "#FFFFFF", 9, "bark", keep=True)
            with k.at(x, y, L / 2 + o + .001, rx=PI / 2): k.disc(q * .96, "#D9B27E", 0, 0, 0, 14, surf="timber")
    for s in (-1, 1): [k.box(.05, .56, .05, "#8A6440", s * .40, -.02, z, surf="timber", vert=True, keep=True) for z in (-L * .3, L * .3)]
@prop("stamm", 1, 1, lods=(1,), view="all")
def stamm(k):
    """A fallen trunk with moss, ferns and red mushrooms."""
    with k.having(moss=2.0): k.tube([(-U(1.9), .10, .02), (-U(.8), .115, 0), (U(.4), .11, .03), (U(1.7), .09, -.02)], [.125, .12, .108, .09], "#FFFFFF", 12, "bark", keep=True); k.tube([(U(.3), .15, .02), (U(.5), .32, .08), (U(.55), .42, .16)], [.04, .03, .015], "#FFFFFF", 6, "bark", keep=True)
    with k.at(-U(1.9) - .001, .10, .02, rz=PI / 2): k.disc(.120, "#CFA874", 0, 0, 0, 14, surf="timber")
    for x, z in ((-.5, .17), (-.1, .19), (.45, .15), (.15, -.18)): k.plant("fern", x, 0, z, .34, .28, n=3)
    for i, (x, z) in enumerate(((-.30, .20), (-.24, .23), (-.35, .245), (.32, .21))): s = (1, .7, .5, .8)[i]; k.lathe([(.016 * s, 0), (.011 * s, .05 * s), (.010 * s, .07 * s)], "#EFE6D2", 8, x, 0, z, keep=True); k.lathe([(.042 * s, .062 * s), (.040 * s, .075 * s), (.024 * s, .096 * s), (0, .104 * s)], "#B4281E", 11, x, 0, z, cap=False, keep=True); [k.ball(.005, WHITE, x + math.sin(a) * .026 * s, .090 * s, z + math.cos(a) * .026 * s, seg=5, keep=True) for a in (0, 1.6, 3.1, 4.7)]
@prop("farn", 1, 1, lods=(1,), view="all")
def farn(k):
    """Undergrowth: ferns, grass, a small stone."""
    r = random.Random(8)
    for i in range(7): k.plant(("fern", "grass1", "fern", "leafy")[i % 4], r.uniform(-.42, .42), 0, r.uniform(-.40, .40), .40, .34, n=2)
    k.rock(.2, 0, .1, .30, .20, .26, seed=4)
@prop("felsen", 1, 1, view="all")
def felsen(k):
    """Weathered rocks, one large and two small, with grass at the foot."""
    with k.having(solid=True): k.rock(-.05, 0, -.05, .92, .74, .80, seed=2, sub_=5 if k.lod else None); k.rock(.42, 0, .22, .44, .32, .42, seed=9); k.rock(-.44, 0, .30, .34, .24, .30, seed=6)
    for i in range(5): a = i * 1.3; k.plant(("fern", "grass0")[i % 2], math.sin(a) * .5, 0, math.cos(a) * .46, .30, .22, n=2)
@prop("steg", 2, 1, lods=(1,), view="all")
def steg(k):
    """4 m of the railing of a wooden bridge."""
    L = U(4.0); c = "#8A6440"
    for x in (-L / 2, 0): k.box(.07, .46, .07, c, x, -.06, 0, surf="timber", vert=True, keep=True); k.box(.085, .02, .085, "#6E5139", x, .40, 0, surf="timber", keep=True)
    for y in (.18, .345): k.bar((-L / 2, y, .0), (L / 2, y, .0), .050, .040, c, "timber", (0, 1, 0), .006, keep=True)
    for s in (0, 1): k.bar((-L / 2 + s * L / 2 + .04, .02, -.012), (s * L / 2 - .04, .34, -.012), .034, .022, "#7A5836", "timber", (0, 0, 1), .005, keep=True)
    k.bar((-L / 2, -.05, .04), (L / 2, -.05, .04), .16, .10, "#6E5139", "timber", (0, 1, 0), .008, keep=True)
@prop("huette", 3, 2, colors=dict(roof="#8C7B66"))
def huette(k):
    """An alpine hut: a rubble-stone foot, dark logs, a wide shingle roof held by stones, red flowers, a stack of firewood."""
    w, d, z = 1.95, 1.35, -.10; f = z + d / 2; H0, H1 = .62, 1.28; lg = "#7A5636"
    k.plinth(w, d, H0, z=z)
    with k.on("+z", f + .02): k.wall(-w / 2, w / 2, 0, H0, "#FFFFFF", [k.door(-.52, 0, .36, .56, "#5E4028", glass=False, step=1, lamp=False), k.win(.42, .20, .30, .28, 3, frame="#E9E3D4", trim=DARKWOOD)], surf="stonewall", ground=False)
    with k.on("+z", f + .02): k.wall(-w / 2 - .02, w / 2 + .02, H0, H1, lg, [k.win(x, H0 + .18, .28, .32, i, frame="#EFE8DA", shutters="#4F6B4A", box="red") for i, x in ((1, -.55), (5, .05), (2, .62))], surf="planks", ground=False, gable=(0, H1 + .62, w / 2 + .02))
    for s in ("+x", "-x"):
        with k.on(s, w / 2 + .02, -z if s == "+x" else z): k.wall(-d / 2, d / 2, H0, H1, lg, [k.win(0, H0 + .18, .28, .32, 6, frame="#EFE8DA", shutters="#4F6B4A")], surf="planks", ground=False)
    if not k.far:
        with k.on("+z", f + .03): k.box(w * .98, .05, .30, "#8A6440", 0, H0 - .02, .15, surf="planks", keep=True); [k.box(.034, .24, .034, "#8A6440", -w / 2 + .06 + i * (w - .12) / 8, H0 + .03, .285, surf="timber", vert=True, keep=True) for i in range(9)]; k.box(w * .98, .034, .05, "#8A6440", 0, H0 + .26, .285, surf="timber", keep=True); [k.flowers(-.62 + i * .62, H0 + .26, .30, .52, "red", .15) for i in range(3)]
    k.gable(d + .1, w, H1, .62, "roof", over=.26, ends=.30, ridge="z", z=z, surf="shingle", barge="#6E5139")
    for i in range(8 if not k.far else 0): s = 1 if i % 2 else -1; t = (.3, .75)[(i // 2) % 2]; k.rock(s * (w / 2 + .1) * t, H1 + .62 - .62 * t + .02, z - .5 + (i // 2) * .34, .15, .10, .14, seed=i, sink=.1)
    k.chimney(.35, H1 + .30, z - .2, .56, .18, surf="stonewall")
    for j in range(3): [k.tube([(w / 2 + .10 + .0, .05 + j * .085, z - .4 + i * .09), (w / 2 + .34, .05 + j * .085, z - .4 + i * .09)], .042, "#FFFFFF", 7, "bark", keep=True) for i in range(8)] if not k.far else None
@prop("heu", 1, 1, lods=(1,), view="all")
def heu(k):
    """Round hay bales on a mown meadow."""
    for x, z, a, r in ((0, 0, .3, .26), (.52, .18, 1.1, .24)):
        with k.at(x, r, z, ry=a, rz=PI / 2): k.lathe([(r * .55, -.215), (r * .96, -.205), (r, -.18), (r, .18), (r * .96, .205), (r * .55, .215), (0, .212)], "#EAD9A8", 18, surf="straw", cap=True, keep=True, rough=.02)
@prop("wegweiser", lods=(1,), view="all")
def wegweiser(k):
    """The yellow signs of a mountain path."""
    k.box(.055, 1.0, .055, "#8A6440", 0, 0, 0, surf="timber", vert=True, keep=True)
    for y, s, w in ((.86, 1, .46), (.72, -1, .40), (.59, 1, .36)):
        a, b = s * (-.05), s * (w - .05); tip = s * (w + .03); q = [(a, y, .032), (b, y, .032), (tip, y + .05, .032), (b, y + .10, .032), (a, y + .10, .032)]; q = q if s > 0 else q[::-1]
        k.poly(q, [(p[0], p[1]) for p in q], "#E0AE2E", "painted", (0, 0, 1)); k.poly([(p[0], p[1], .014) for p in q[::-1]], [(p[0], p[1]) for p in q[::-1]], "#8A7430", "painted", (0, 0, -1)); k.poly([(min(a, b) + .05, y + .036, .034), (max(a, b) - .05, y + .036, .034), (max(a, b) - .05, y + .062, .034), (min(a, b) + .05, y + .062, .034)], [(0, 0), (.3, 0), (.3, .03), (0, .03)], "#2B2622", "painted", (0, 0, 1))
@prop("bergkreuz", lods=(1,), view="all")
def bergkreuz(k):
    """A cairn of flat stones, as walkers build them."""
    for i, (r, h) in enumerate(((.24, .10), (.19, .09), (.15, .08), (.11, .07), (.07, .07))): k.rock((i % 2) * .02, sum((.10, .09, .08, .07, .07)[:i]) * .92, 0, r * 2, h * 1.5, r * 1.8, seed=20 + i, sink=.1)

# ---------- far away ----------
@prop("kirche", 3, 2, lods=(2,), view="front", ground=False)
def kirche(k):
    """The minster above the roofs: a long nave and a stone spire."""
    st = "#E9D8BC"; k.box(1.0, 2.2, 2.4, st, .9, 0, -.6, surf="ashlar", keep=True, vert=True); k.gable(2.4, 1.0, 2.2, 1.1, "#8E5A46", over=.08, ridge="z", x=.9, z=-.6)
    k.box(1.0, 4.4, 1.0, st, -.2, 0, 0, surf="ashlar", keep=True, vert=True); k.box(1.16, .10, 1.16, st, -.2, 3.0, 0, surf="ashlar", keep=True); k.box(1.16, .12, 1.16, st, -.2, 4.4, 0, surf="ashlar", keep=True)
    with k.on("+z", .5, -.2):
        for y, h in ((.5, 1.6), (3.2, .95)): [k.pic(x, y, .22, h, "lead", .004, color="#5A5A5A") for x in (-.2, .2)]
        k.pic(0, 2.3, .56, .56, "clock", .006)
    k.lathe([(.56, 4.5), (.44, 5.0), (.20, 6.4), (.03, 8.0), (0, 8.1)], "#D8C6A8", 15, -.2, 0, 0, surf="ashlar", cap=False, keep=True, smooth=False)
    for a in range(4): k.lathe([(.10, 4.5), (.08, 4.8), (0, 5.4)], st, 6, -.2 + (-.48, .48)[a % 2], 0, (-.48, .48)[a // 2], surf="ashlar", cap=False, keep=True)
@prop("fernsehturm", 2, 2, lods=(2,), view="front", ground=False)
def fernsehturm(k):
    """A television tower of our own: a slender concrete shaft with a basket and a red and white mast."""
    C = "#CFC9BE"; k.lathe([(.50, 0), (.30, 1.2), (.22, 4), (.17, 9)], C, 22, surf="plaster", cap=False, keep=True); k.lathe([(.17, 8.6), (.62, 9.0), (.80, 9.3), (.80, 9.5), (.62, 9.7), (.62, 9.95), (.46, 10.1), (.46, 10.35), (.14, 10.5)], C, 30, surf="plaster", cap=False, keep=True)
    with k.having(finish="glass"): k.lathe([(.815, 9.32), (.815, 9.48)], "#4A5A66", 30, cap=False, keep=True); k.lathe([(.635, 9.74), (.635, 9.90)], "#4A5A66", 30, cap=False, keep=True)
    for i in range(6): k.lathe([(.09 - i * .011, 10.5 + i * .5), (.085 - i * .011, 11.0 + i * .5)], RED if i % 2 else WHITE, 14, cap=False, keep=True)
@prop("burg", 5, 3, lods=(1,), view="hill", ground=False)
def burg(k):
    """A castle on its rock: a curtain wall with a gatehouse and two round towers, behind it the great hall, the keep and a stair turret."""
    st, pl, RT, SL = "#FFF3DA", "#F4E6C8", "#A2583F", "#5F7288"
    def teeth(x0, x1, y, z, d=.10, w=.15, h=.17, step=.29):
        n = max(1, round((x1 - x0 - w) / step))
        for i in range(n + 1): k.box(w, h, d, st, x0 + w / 2 + (x1 - x0 - w) * i / n, y, z, surf="stonewall", keep=True, b=0)
    def tower(x, z, r, y0, y1, cone, c=SL, seg=16):
        k.lathe([(r * 1.12, y0), (r, y0 + .5), (r * .97, y1 - .30), (r * 1.20, y1 - .12), (r * 1.20, y1)], st, seg, x, 0, z, surf="stonewall", cap=False, keep=True); k.lathe([(r * 1.42, y1 - .03), (r * .92, y1 + cone * .30), (r * .40, y1 + cone * .70), (0, y1 + cone)], c, seg, x, 0, z, surf="shingle", cap=False, keep=True); k.cyl(.012, .008, .34, "#D9A93A", x, y1 + cone - .02, z, 5, keep=True)
    k.rock(0, -1.6, -.1, 6.6, 3.1, 4.0, seed=12, sub_=7); k.rock(-2.3, -1.2, .7, 2.2, 1.9, 1.7, seed=5, sub_=4); k.rock(2.1, -1.4, .8, 2.6, 2.0, 1.6, seed=8, sub_=4)
    # the curtain wall
    k.box(4.4, 1.35, .22, st, 0, .30, 1.0, surf="stonewall", keep=True, b=0); teeth(-2.2, 2.2, 1.65, 1.06); tower(-2.2, .95, .40, .1, 2.15, .95); tower(2.2, .95, .44, .1, 2.45, 1.10)
    # the gatehouse
    for i in range(3): k.box(.92, .65, .50, st, .30, .30 + .65 * i, 1.12, surf="stonewall", keep=True, b=0)      # (in courses: a block that is higher than wide would get upright stones)
    teeth(-.20, .80, 2.25, 1.35, h=.18, w=.16, step=.28)
    with k.on("+z", 1.375):
        k.plaque(.30, .72, .40, .72, .02, "#2A1F18", b=0, keep=True); k.arc(.30, 1.08, .20, .20, .05, .04, "#EFE2C6", n=8, surf="ashlar"); [k.pic(x, 1.55, .13, .30, "win:%d" % i, .004) for i, x in ((1, .08), (4, .52))]
    # the great hall, plastered, with a steep red roof and two rows of windows
    k.box(2.0, 1.75, .95, pl, .95, .95, -.25, surf="plaster", keep=True, b=0); k.hip(2.0, .95, 2.70, 1.15, RT, ridge=1.35, x=.95, z=-.25); tower(1.98, -.05, .22, 1.0, 3.55, .95, seg=12)
    with k.on("+z", .228): [k.pic(x, y, .17, .32, "win:%d" % (i % 8), .004) for i, (x, y) in enumerate((x, y) for y in (2.35, 1.86) for x in (.18, .52, .86, 1.20, 1.54))]
    # the keep
    for i in range(4): k.box(.98, .84, .98, st, -.80, .84 + .84 * i, -.35, surf="stonewall", keep=True, b=0)
    k.box(1.16, .16, 1.16, st, -.80, 4.18, -.35, surf="stonewall", keep=True, b=0); teeth(-1.38, -.22, 4.34, .18, h=.20, w=.18, step=.32); k.hip(.80, .80, 4.36, 1.05, SL, x=-.80, z=-.40)
    with k.on("+z", .144): [k.pic(x, y, .12, .30, "win:%d" % i, .004) for i, (x, y) in enumerate(((-1.02, 3.70), (-.58, 3.70), (-.80, 2.95), (-.80, 2.20)))]
    # the chapel
    k.box(.62, 1.05, .60, pl, -1.72, .95, .10, surf="plaster", keep=True, b=0); k.hip(.62, .60, 2.0, .80, RT, x=-1.72, z=.10)
    with k.on("+z", .404): k.pic(-1.72, 1.66, .16, .42, "win:5", .004)
