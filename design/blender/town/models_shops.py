"""The shops: Café, Sandwichladen, Eisdiele, Gasthaus (levels 1 to 3), Friseur, Wochenmarkt, Spielplatz with Kiosk.
First the furniture and goods they share, then one function per model. All designs are our own."""
import math
from contextlib import contextmanager
from registry import asset
from kit import *
import layout

PI = math.pi
def have(name, other): return name if name in layout.B else other      # a picture the lead has not drawn yet falls back to another one

# ---------- places ----------
def side(k, s, X, Z, w, d, out=0):
    """A wall of a building w x d around (X, Z): "f" front, "r" right, "l" left, "b" back; x = 0 is its middle."""
    face, o, c = {"f": ("+z", Z + d / 2, X), "r": ("+x", X + w / 2, -Z), "l": ("-x", w / 2 - X, Z), "b": ("-z", d / 2 - Z, -X)}[s]; return k.on(face, o + out, c)
def plain(k):
    """For the back of a house: every part is there, but without rounded edges; at middle distance flat (saves triangles)."""
    return k.having(near=False) if k.lod != 1 else k.having(far=True, lod=2)
def corner(k, x, y0, y1, side=1, h=.12, **o):
    """Corner stones: k.quoins, with larger ones at a distance."""
    if k.far: k._flat(x - side * .05, (y0 + y1) / 2, .10, y1 - y0, .008, "#FFFFFF", "ashlar", 0, 0, True)
    else: k.quoins(x, y0, y1, side=side, h=h if k.near else h * 2.1, w=.13 if k.near else .115, **o)
def octa(k): return {0: 8, 1: 15, 2: 22}[k.lod]     # number of sides for k.lathe that stays 8 in every detail level

# ---------- bent surfaces ----------
def sheet(k, f, nu, nv, color, surf="painted", under=.55, ao=None):
    """A bent surface f(u, v), u and v from 0 to 1, with soft normals; its front is where u x v points. under: shade of the back (0: none)."""
    S = LAYERS[surf]["size"]; E = .004; nu, nv = max(1, nu), max(1, nv); o = k.R.random() * 5
    def nrm(u, v): u, v = min(1 - E, max(E, u)), min(1 - E, max(E, v)); return norm(cross(sub(f(u + E, v), f(u - E, v)), sub(f(u, v + E), f(u, v - E))))
    P = [[f(i / nu, j / nv) for j in range(nv + 1)] for i in range(nu + 1)]; N = [[nrm(i / nu, j / nv) for j in range(nv + 1)] for i in range(nu + 1)]; LU = sum(math.dist(P[i][nv // 2], P[i + 1][nv // 2]) for i in range(nu)); LV = sum(math.dist(P[-1][j], P[-1][j + 1]) for j in range(nv))
    for i in range(nu):
        for j in range(nv):
            q = []
            for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                if not any(math.dist(P[a][b], P[c][e]) < 1e-6 for c, e in q): q.append((a, b))
            if len(q) < 3: continue
            pts, uv, nn = [P[a][b] for a, b in q], [(a / nu * LU / S + o, b / nv * LV / S + o) for a, b in q], [N[a][b] for a, b in q]; k.poly(pts, uv, color, surf, nn, ao=ao)
            if under: k.poly(pts[::-1], uv[::-1], color, surf, [mul(n, -1) for n in nn[::-1]], ao=under)

def parasol(k, x, z, h=.96, R=.34, cols=("#8A3E48", "#E8DFCB"), n=8, tilt=0, ry=0, wood="#A98458"):
    """A market umbrella: cloth that sags between its ribs, a cut valance, a wooden pole in a stone foot."""
    with k.at(x, 0, z, ry=ry):
        k.lathe([(.088, .012), (.088, .030), (.074, .042), (.024, .048), (.022, .10), (.016, .102)], "#FFFFFF", 12, surf="ashlar", cap=False); k.tube([(0, .05, 0), (0, h - .02, 0)], .0115, wood, 6, "timber", keep=True); rise = R * .44
        with k.at(0, h - rise, 0, rz=tilt, rx=tilt * .6):
            k.ball(.017, wood, 0, rise + .012, 0, sy=1.3, seg=7, surf="timber"); rows, cc = ((3, 2), (2, 1), (1, 1))[k.lod]
            for i in range(n):
                a0, da, c = 2 * PI * i / n, 2 * PI / n, cols[i % len(cols)]
                def f(t, v): a = a0 + da * v; s = math.sin(PI * v); r = R * t * (1 - .07 * s * t); return (math.sin(a) * r, rise * (1 - t) - .030 * math.sin(PI * t) * (.4 + .6 * s), math.cos(a) * r)
                sheet(k, f, rows, cc, c, under=.62 if not k.far else 0)
                if not k.far: sheet(k, lambda u, v: (lambda p, d: (p[0] * (1 + .012 * u), p[1] - u * d, p[2] * (1 + .012 * u)))(f(1, v), R * .125 * (.62 + .38 * math.sin(PI * v))), 1, 4 if k.near else 1, c, under=.62)
                if k.near: k.tube([(0, rise - .07, 0), (math.sin(a0) * R * .55, rise * .45 - .030, math.cos(a0) * R * .55)], .0032, wood, 3, "timber")

def basket(k, x, y, w, d, h, cols, n=None, val=.040, z=.012):
    """A round shop blind: striped cloth over curved hoops, closed at both ends; (x, y) is the middle of its upper edge."""
    n = n or max(4, round(w / .10)); sw = w / n; rows = (6, 3, 2)[k.lod]; c_ = lambda t: (y - h * (1 - math.cos(t * PI / 2)), z + d * math.sin(t * PI / 2))
    for i in range(n):
        a, c = x - w / 2 + sw * i, cols[i % len(cols)]; sheet(k, lambda t, v: (a + sw * v, *c_(t)), rows, 1, c, under=.55 if not k.far else 0)
        if not k.far: sheet(k, lambda u, v: (a + sw * v, c_(1)[0] - u * val * (.60 + .40 * math.sin(PI * v)), c_(1)[1] + .004 * u), 1, 4 if k.near else 1, c, under=.62)
    for s in (-1, 1):
        X = x + s * w / 2; pts = [(X, y - h, z)] + [(X, *c_(j / rows)) for j in range(rows + 1)][::-1]; pts = pts if s > 0 else pts[::-1]; uv = [(p[2] / .6, p[1] / .6) for p in pts]; k.poly(pts, uv, cols[0], "painted", (s, 0, 0)); k.poly(pts[::-1], uv[::-1], cols[0], "painted", (-s, 0, 0), ao=.6)

# ---------- furniture ----------
def chair(k, x, z, ry=0, c="#7A4A34", metal=IRON):
    """A light café chair: a bent hoop for the back, a round wooden seat; somebody can sit on it facing its front (ry)."""
    with k.at(x, 0, z, ry=ry):
        k.anchor("seat", 0, .176, 0)
        if k.far: return
        k.lathe([(.055, 0), (.061, .005), (.060, .011), (.046, .014)], c, 11, 0, .160, .004, surf="timber"); t = lambda p, r, s=5: k.tube(p, r, metal, s)
        hoop = lambda R, y, z0: [(math.cos(a) * -R, y + math.sin(a) * R * 1.05, z0 - .014 * math.sin(a)) for a in ([PI * i / 6 for i in range(7)] if k.near else [0, PI / 3, 2 * PI / 3, PI])]
        t([(-.052, 0, -.066), (-.047, .165, -.048)] + hoop(.047, .258, -.060) + [(.047, .165, -.048), (.052, 0, -.066)], .0055)
        for s in (-1, 1): t([(s * .038, .163, .040), (s * .050, 0, .060)], .0050, 4)
        if k.near: t([(-.026, .170, -.050)] + hoop(.026, .236, -.060) + [(.026, .170, -.050)], .0040, 4); t([(-.045, .080, -.057), (0, .070, .0), (.045, .080, -.057)], .0032, 3); t([(-.044, .080, .050), (0, .070, .0), (.044, .080, .050)], .0032, 3)
def cup(k, x, y, z, c="#EFE9DC", s=1.0, fill="#4A2E1E", turn=0):
    if k.lod: return
    with k.at(x, y, z, ry=turn, s=s): k.lathe([(.008, .001), (.025, .005)], c, 9, cap=False, surf="painted"); k.lathe([(.009, .004), (.015, .012), (.0165, .027)], c, 8, cap=False); k.disc(.0152, fill, 0, .023, 0, 8); k.tube([(.014, .022, 0), (.024, .021, 0), (.024, .012, 0), (.013, .010, 0)], .0022, c, 3)
def glass(k, x, y, z, fill="#C98A2E", h=.045, r=.014, foam=None):
    """A filled drinking glass (a mug with foam, a lemonade, a sundae)."""
    if k.lod: return
    with k.having(finish="glass"): k.lathe([(r * .78, 0), (r * .92, h * .5), (r, h * .84)], fill, 8, x, y, z, cap=False)
    k.lathe([(r * 1.02, h * .82), (r * 1.08, h * .95), (r * .7, h * 1.06), (0, h * 1.10)] if foam else [(r, h * .84), (0, h * .84)], foam or fill, 8, x, y, z, cap=False)
def table(k, x, z, r=.125, h=.285, top="#C9BEA8", surf="ashlar", ry=0, block=True, legs=IRON, vase=True):
    """A round café table on a cast-iron foot."""
    with k.at(x, 0, z, ry=ry):
        if block: k.block(-r * .7, r * .7, -r * .7, r * .7)
        k.lathe([(r * .94, 0), (r, .005), (r, .014), (r * .97, .019)], top, 18, 0, h - .019, 0, surf=surf, keep=True)
        if k.far: k.tube([(0, 0, 0), (0, h - .02, 0)], .02, legs, 4, keep=True); return
        k.lathe([(.020, .030), (.012, .050), (.0085, .12), (.015, .150), (.0085, .175), (.010, h - .035), (.030, h - .019)], legs, 7, cap=False)
        for i in range(3): a = 2.0944 * i; s, c = math.sin(a), math.cos(a); k.tube([(0, .052, 0), (s * .055, .044, c * .055), (s * .098, .010, c * .098)], [.0115, .008, .0095], legs, 4)
        if vase and k.near: k.lathe([(.009, 0), (.014, .012), (.008, .030), (.010, .036)], "#7F9AA0", 7, .02, h, -.02, cap=False); k.plant("daisy", .02, h + .026, -.02, .055, .055, n=2)
def aboard(k, x, z, ry=0, picture="menu", wood="#6B4A33", h=.36, w=.21):
    """A folding price board on the pavement."""
    with k.at(x, .016, z, ry=ry):
        for s in (-1, 1):
            with k.at(0, 0, s * .058, rx=-s * .16, ry=0 if s > 0 else PI): k.box(w, h, .015, wood, surf="timber", b=.004, wob=0, keep=not k.far); k.pic(0, .025, w - .034, h - .055, picture, .0118) if not k.far else None
def bulb(k, x, y, z, r=.013):
    """A small lamp that glows at night."""
    if k.far: return
    c = layout.B["lamp"]; uv = [(c[0] + 8, c[1] + 24), (c[0] + 24, c[1] + 24), (c[0] + 16, c[1] + 8)]; R = [(math.sin(a) * r, 0, math.cos(a) * r) for a in (0, 2.0944, 4.1888)]
    with k.having(finish="glass", solid=False):
        for i in range(3):
            for yy in (r * 1.15, -r * 1.35): f = [R[i], R[(i + 1) % 3], (0, yy, 0)]; f = f if yy > 0 else f[::-1]; k.poly([add(p, (x, y, z)) for p in f], uv, "#FFF1C4", "art", [norm(p) for p in f], ao=1)
    if k.near: k.box(r * .9, r * 1.1, r * .9, IRON, x, y + r * .8, z, b=0)
def garland(k, a, b, n=8, sag=.10, r=.012):
    """A string of lamps between two points."""
    P = [add(lerp(a, b, i / n), (0, -sag * 4 * (i / n) * (1 - i / n), 0)) for i in range(n + 1)]; k.tube(P, .0030, "#2E2A28", 3)
    if not k.far: [bulb(k, *add(p, (0, -.022, 0)), r) for i, p in enumerate(P[1:-1]) if k.near or i % 2 == 0]
def planter(k, x, z, w, d=.13, h=.15, ry=0, what=("leafy", "shrub"), wood="#7A5B40", tall=.17, n=None, flowers=None):
    """A long wooden box with a clipped hedge or flowers."""
    with k.at(x, 0, z, ry=ry):
        k.block(-w / 2, w / 2, -d / 2, d / 2)
        if k.lod: k.box(w, h, d, wood, 0, .012, 0, surf="planks", hide="-y", keep=True, grid=12)
        else:
            for s in (-1, 1): [k.box(w - .02, h * .46, .014, wood, 0, .018 + q * h * .49, s * (d / 2 - .007), b=.003, surf="planks", grid=12) for q in (0, 1)]; k.box(.014, h * .95, d - .03, wood, s * (w / 2 - .012), .018, 0, b=0, surf="planks", grid=12)
            for s in (-1, 1): [k.box(.026, h + .022, .026, wood, s * (w / 2 - .013), .006, q * (d / 2 - .013), b=.003, surf="timber", wob=0) for q in (-1, 1)]
        k.poly([(-w / 2 + .015, h - .012, d / 2 - .015), (w / 2 - .015, h - .012, d / 2 - .015), (w / 2 - .015, h - .012, -d / 2 + .015), (-w / 2 + .015, h - .012, -d / 2 + .015)], [(0, 0), (w, 0), (w, d), (0, d)], "#FFFFFF", "soil", (0, 1, 0))
        if flowers: k.flowers(0, h - .01, 0, w * .92, flowers, .13); return
        m = n or max(2, round(w / (.055 if k.near else .13))); mid = (0, h - .02, 0)
        for i in range(m if not k.far else 2):
            for s in ((-1, 1) if k.near else (0,)): xx = -w / 2 + w * (i + .5) / (m if not k.far else 2); k.spray((xx, h - .03, s * d * .16), (k.R.uniform(-.25, .25), 1, s * .25), tall * k.R.uniform(.85, 1.15) * (1 if k.near else 1.15), what[i % len(what)], k.R.uniform(-.7, .7), .05, (.8, 1.1, 1.9)[k.lod], (xx, h - .05, 0), (.45, 1), wind=(0, .25), segs=1 if k.lod else 2)
def ballplant(k, x, z, s=1.0, pot="#8C8578", what="shrub", stem=.0, R=.105, potsurf="ashlar"):
    """A clipped bay tree or a round bush in a stone pot."""
    k.lathe([(.060 * s, 0), (.066 * s, .008), (.080 * s, .10 * s), (.086 * s, .106 * s), (.086 * s, .124 * s), (.074 * s, .126 * s), (.070 * s, .112 * s)], pot, 12, x, .012, z, cap=False, surf=potsurf); k.disc(.074 * s, "#FFFFFF", x, .012 + .112 * s, z, 8, surf="soil"); y0 = .012 + .11 * s
    if stem: k.tube([(x, y0, z), (x + .006, y0 + stem * .5, z), (x, y0 + stem, z)], .011 * s, "#FFFFFF", 5, "bark")
    c = (x, y0 + stem + R * s * .75, z); n = (18, 7, 3)[k.lod]
    for i in range(n): t = 1 - 1.75 * (i + .5) / n; a = i * 2.39996; r = math.sqrt(max(0, 1 - t * t)); d = (r * math.sin(a), t, r * math.cos(a)); k.spray(add(c, mul(d, R * s * .10)), d, R * s * (1.0, 1.15, 1.35)[k.lod], what, i * 1.7, .25, (1.05, 1.35, 1.6)[k.lod], c, (.38, 1), wind=(0, .15), segs=1)
def climber(k, x, y, w, h, n=12, name="ivy", lean=.035, size=.26, ao=(.62, 1.0)):
    """Leaves that climb a wall (in the frame of the wall): dense at the foot, ragged at the top."""
    if k.far: n = max(2, n // 4); size *= 1.7
    elif k.lod: n = max(3, n // 2); size *= 1.25
    for i in range(n):
        t = ((i + .5) / n) ** 1.15; s = size * k.R.uniform(.75, 1.15) * (1 - .25 * t); cx = x + (k.R.random() - .5) * w * (1 - .45 * t); cy = y + s * .4 + (h - s * .6) * t; a = k.R.uniform(-.5, .5); c, q = math.cos(a) * s / 2, math.sin(a) * s / 2; z0, z1 = .006 + .004 * (i % 4), .012 + .004 * (i % 4) + lean * k.R.random()
        f = [(cx - c + q, max(.01, cy - q - c), z0), (cx + c + q, max(.01, cy + q - c), z0), (cx + c - q, cy + q + c, z1), (cx - c - q, cy - q + c, z1)]; k.poly(f, k.cell(name), "#FFFFFF", "leaf", [(-.5, .3, 1), (.5, .3, 1), (.5, .9, .8), (-.5, .9, .8)], ao=[ao[0], ao[0], ao[1], ao[1]], wind=[0, 0, .08, .08])
def bike(k, x, z, ry=0, color="#4E6B5C", lean=.13, basketful=None):
    """A town bicycle leaning on something: spoked wheels, a low frame, a wicker basket."""
    if k.far: return
    with k.at(x, .004, z, ry=ry, rx=lean):
        r, a, b = .128, -.212, .212; t = lambda p, q, c=color, s=5: k.tube(p, q, c, s, keep=True)
        for w in (a, b): k.pic(w, 0, 2 * r, 2 * r, "wheel", 0, surf="cut", two=True)
        with k.having(finish="varnish"):
            t([(a, r, 0), (-.030, .110, 0)], .0055); t([(-.030, .110, 0), (-.082, .272, 0)], .0068); t([(a, r, 0), (-.074, .250, 0)], .0050); t([(-.030, .110, 0), (.045, .150, 0), (.148, .262, 0)], .0075); t([(-.052, .175, 0), (.055, .200, 0), (.146, .290, 0)], .0060); t([(.143, .310, 0), (.165, .225, 0), (b, r, 0)], .0060)
            if k.near: [k.tube([(w + math.cos(g) * (r + .008), r + math.sin(g) * (r + .008), 0) for g in gs], .0075, color, 4) for w, gs in ((a, [.3 + .42 * i for i in range(7)]), (b, [.6 + .40 * i for i in range(5)]))]
        t([(-.082, .272, 0), (-.090, .302, 0)], .0050, ZINC); k.ball(.034, "#5A3A28", -.094, .312, 0, sx=1.25, sy=.42, sz=.80, seg=8)
        if k.near:
            t([(.143, .310, 0), (.136, .345, 0)], .0055, ZINC); t([(.085, .352, .098), (.120, .356, .070), (.140, .346, .02), (.140, .346, -.02), (.120, .356, -.070), (.085, .352, -.098)], .0048, ZINC, 5); [k.tube([(.083, .352, s * .098), (.060, .349, s * .102)], .0078, "#5A3A28", 5) for s in (-1, 1)]
            k.lathe([(.026, -.004), (.026, .004)], IRON, 10, 0, 0, 0) if False else None
            with k.at(-.030, .110, .010, rx=PI / 2): k.lathe([(.030, 0), (.030, .006)], ZINC, 10)
            for s in (-1, 1): k.tube([(-.030, .110, s * .012), (-.030 + s * .030, .110 - s * .036, s * .022), (-.030 + s * .030, .110 - s * .036, s * .050)], .0042, IRON, 3)
            k.box(.13, .006, .075, IRON, a + .02, .272, 0, b=0); k.tube([(a, r, .012), (a - .02, .272, .03)], .0030, IRON, 3); k.tube([(a, r, -.012), (a - .02, .272, -.03)], .0030, IRON, 3)
        if basketful is not None:
            k.lathe([(.048, 0), (.060, .062), (.063, .066), (.058, .066), (.047, .010)], "#A07B4C", 9, .218, .268, 0, cap=False, surf="straw" if False else "planks", sz=1.25)
            if k.near and basketful: [k.ball(.020, c, .218 + dx, .330, dz, seg=6, surf="plaster") for c, dx, dz in basketful]
def crateof(k, x, y, z, fill, **o): k.crate(x, y, z, fill, **o)

# ---------- windows with a real room behind them ----------
def shopwin(k, x, y, w, h, look, crop=(0, 0, 1, 1), depth=.13, bars=(2, 1), frame="#6B4A33", t=.022, front=.030, arch=0, goods=None, board="#7E5A3E", glow="glass", rail=None):
    """An opening with depth: the picture of the room hangs far back, the bars stand near the front, and `goods(k)` lie on a board in
    between (x = 0 the middle of the window, y = 0 the board, z = 0 the wall face)."""
    H = dict(x=x, y=y, w=w, h=h, depth=depth, arch=arch)
    def make(k):
        X, Y1 = w / 2, y + h - arch; c = k.cell(look, *crop)
        def pane(z, sw=1.0):
            pts = [(-X * sw, 0), (X * sw, 0), (X * sw, h - arch)] + ([(X * sw * math.cos(PI * i / 6), h - arch + arch * math.sin(PI * i / 6)) for i in range(1, 6)] if arch else []) + [(-X * sw, h - arch)]
            with k.having(finish=glow): k.poly([(x + p, y + q, z) for p, q in pts], [(c[0][0] + (c[1][0] - c[0][0]) * (p / X / sw * .5 + .5), c[0][1] + (c[3][1] - c[0][1]) * q / h) for p, q in pts], "#FFFFFF", k.sheet(look), (0, 0, 1), ao=1)
        if k.far: pane(.010); return
        pane(-depth + .003); b = dict(surf="painted", slim=True, z=-front - .012, b=.003, keep=True, wob=0)
        for s in (-1, 1): k.plaque(x + s * (X - t / 2), (y + Y1) / 2, t, Y1 - y, .028, frame, **b)
        k.plaque(x, y + t * .6, w - 2 * t, t * 1.2, .030, frame, **b)
        if arch: k.arc(x, Y1, X - t / 2, arch - t / 2, t, .028, frame, z=-front - .012); k.plaque(x, Y1, w - 2 * t, t * .8, .024, frame, **b)
        else: k.plaque(x, y + h - t / 2, w - 2 * t, t, .028, frame, **b)
        for q in range(1, bars[0]): bx = x - X + w * q / bars[0]; tp = Y1 + (arch * math.sqrt(max(0, 1 - ((bx - x) / X) ** 2)) if arch else 0); k.plaque(bx, (y + tp) / 2, t * .8, tp - y - t, .022, frame, **b)
        for q in range(1, bars[1]): k.plaque(x, y + (Y1 - y) * (q / bars[1] if bars[1] > 2 else .70), w - 2 * t, t * .6, .018, frame, **dict(b, b=0))
        if board: k.box(w - .004, .012, depth - front - .02, board, x, y + t, -(depth + front) / 2 - .008, b=0, surf="planks", hide="-y-z-x+x")
        if rail: k.box(w - .004, .008, .05, rail, x, y + h * .56, -depth + .035, b=0, surf="timber", hide="-z-x+x")
        if goods:
            with k.at(x, y + t + .012, 0), k.having(solid=False): goods(k)
    H["make"] = make; return H
def pairwin(k, x, y, w, h, looks, trim, shutters=None, gap=.036, sw=.13, bars=(2, 2), tw=.034, frame="#E9E3D4", box=None):
    """Two windows side by side in one stone frame, with a shutter at each outer end. Returns their holes; call the second value after the wall."""
    d = (w + gap) / 2; X = d + w / 2; holes = [k.win(x + s * d, y, w, h, l, bars=bars, frame=frame, sill=None, box=box) for s, l in zip((-1, 1), looks)]
    def rest():
        o = dict(surf="ashlar", b=.006, wob=.0015, z=0); k.plaque(x, y + h / 2, gap, h, .016, trim, slim=True, **o); [k.plaque(x + s * (X + tw / 2), y + h / 2, tw, h, .016, trim, slim=True, **o) for s in (-1, 1)]; k.plaque(x, y + h + tw * .6, 2 * X + tw * 2 + .024, tw * 1.25, .022, trim, **o)
        k.bar((x - X - tw - .03, y - .012, .014), (x + X + tw + .03, y - .012, .014), .075, .028, trim, "ashlar", norm((0, 1, .10)), .007, keep=True)
        if shutters: [k.shutter(x + s * (X + tw), y - .004, s * sw, h + .008, shutters, "heart") for s in (-1, 1)]
    return holes, rest
def cake(k, x, y, z, r=.042, h=.030, c="#6A3F2A", top="#EADFC8", dots="#A8323A", stand=0, slice_=0):
    if k.far: return
    if stand: k.lathe([(.026, 0), (.008, .006), (.008, stand - .006), (r * 1.15, stand - .002), (r * 1.18, stand + .004)], "#E6E0D2", 10, x, y, z); y += stand + .004
    arc = 2 * PI - slice_; k.lathe([(r, 0), (r * 1.01, h * .30), (r * .99, h * .92), (r * .88, h), (0, h * 1.02)], c, 12, x, y, z, cap=False, surf="plaster", arc=arc, start=.4)
    k.lathe([(r * 1.012, h * .72), (r * 1.03, h * .94), (r * .90, h * 1.07), (0, h * 1.09)], top, 12, x, y, z, cap=False, surf="plaster", arc=arc, start=.4)
    if slice_ and k.near:
        for a, s in ((.4, -1), (.4 + arc, 1)): p = [(0, 0, 0), (math.sin(a) * r, 0, math.cos(a) * r), (math.sin(a) * r, h, math.cos(a) * r), (0, h, 0)]; p = [add(q, (x, y, z)) for q in p]; k.poly(p if s > 0 else p[::-1], [(0, 0), (.1, 0), (.1, .1), (0, .1)], mixhex(c, "#E8C58A", .45), "plaster")
    if dots and k.near: [k.ball(.0065, dots, x + math.sin(.4 + arc * (i + .5) / 6) * r * .70, y + h * 1.09, z + math.cos(.4 + arc * (i + .5) / 6) * r * .70, seg=5) for i in range(6)]
def bundt(k, x, y, z, r=.042, c="#A8703C"):
    """A ring cake (Gugelhupf), dusted with sugar."""
    if k.far: return
    N = 14 if k.near else 8; P = [(1.0, 0), (1.04, .28), (.86, .72), (.52, .92), (.26, .80), (.22, .50)]
    def f(u, v): a = 2 * PI * v; i = min(len(P) - 2, int(u * (len(P) - 1))); q = lerp(P[i], P[i + 1], u * (len(P) - 1) - i); g = 1 + .07 * math.cos(a * 8 + u * 2) * (q[0] > .4); return (x + math.sin(a) * q[0] * r * g, y + q[1] * r, z + math.cos(a) * q[0] * r * g)
    sheet(k, lambda u, v: f(v, u), N, 4 if k.near else 2, c, "plaster", under=0)
def croissant(k, x, y, z, s=1, ry=0, c="#B57A3A"):
    if k.lod: return
    with k.at(x, y, z, ry=ry, s=s): k.tube([(math.sin(a) * .028, .013, math.cos(a) * .028 - .02) for a in (-1.5, -.9, -.45, 0, .45, .9, 1.5)], [.004, .010, .012, .0165, .012, .010, .004], c, 6, "plaster")
def mixhex(a, b, t): return "#" + "".join(f"{round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t):02X}" for i in (1, 3, 5))

# ---------- Café ----------
@asset("cafe", 2, 2, "shops", seed=7, colors=dict(roof="#5E6A74"))
def cafe(k):
    """A corner café: a plastered house with a glazed, eight-sided bay under a bell roof. Level 2: parasols, hedges and strings of lamps on
    the terrace. Level 3: a flat above, and the bay becomes a little tower."""
    wall, cream, wine, wineD = "#BFC4AC", "#E7DFCC", "#743A44", "#5E2F38"; X, Z, bw, bd, H, U = -.20, -.36, 1.30, 1.00, 1.20, .84; f = Z + bd / 2; cx, cz, R = X + bw / 2 - .02, f - .01, .30; ap = R * math.cos(PI / 8); s8 = 2 * R * math.sin(PI / 8)
    k.patch(k.rectpts(-.97, .97, -.95, .97), "paving"); k.plinth(bw, bd, .13, x=X, z=Z); k.block(cx - .22, cx + .28, cz - .2, cz + .28)
    sides = lambda: [(i * PI / 4) for i in (-1, 0, 1, 2, 3)]
    def bay(y0, y1, holes, foot=.13):
        for i, a in enumerate(sides()):
            with k.at(cx, 0, cz, ry=a), k.at(0, 0, ap): k.wall(-s8 / 2, s8 / 2, y0, y1, cream, holes(i), ground=False, corners=.010, detail=.4)
    def bell(y, s=1.0):   # the bell roof with lead ridges, a ball and a point
        P = [(R + .070, -.012), (R + .078, .010), (R + .045, .050), (.262, .115), (.222, .190), (.190, .260), (.140, .335), (.082, .400), (.040, .455), (.022, .510), (.015, .560)]; P = [(r, h * s) for r, h in P]
        k.lathe([(R - .02, -.030), (R + .070, -.012)], cream, octa(k), cx, y, cz, smooth=False, start=PI / 8, cap=False); k.lathe(P if k.near else P[::2], "roof", octa(k), cx, y, cz, surf="shingle", smooth=False, start=PI / 8, cap=False, keep=True)
        if k.near: [k.tube([(cx + math.sin(a) * (r + .003), y + h + .002, cz + math.cos(a) * (r + .003)) for r, h in P[1:]], .0065, LEAD, 4) for a in [PI / 8 + i * PI / 4 for i in range(8)]]
        k.tube([(cx, y + .50 * s, cz), (cx, y + .86 * s, cz)], .0085, LEAD, 6, keep=True); k.ball(.030, GOLD, cx, y + .645 * s, cz, seg=10, keep=True); k.ball(.013, GOLD, cx, y + .87 * s, cz, seg=7)
    def posts(y0, y1):   # a narrow post on each corner of the bay
        for i in range(-1, 5 if k.near else 4):
            a = (i - .5) * PI / 4
            with k.at(cx, 0, cz, ry=a): k.bar((0, y0, R - .008), (0, y1, R - .008), .036, .030, cream, "painted", b=.007, hide="-z", caps=False, keep=not k.far)
    def ring(y, w=.050, out=.030, c=cream): k.lathe([(R - .01, 0), (R + out * .7, .004), (R + out, w * .35), (R + out, w * .7), (R + out * .4, w), (R - .01, w)], c, octa(k), cx, y, cz, surf="ashlar", smooth=False, start=PI / 8, cap=False, keep=not k.far)
    k.lathe([(R + .022, 0), (R + .022, .13), (R, .148)], "#FFFFFF", octa(k), cx, 0, cz, surf="stonewall", smooth=False, start=PI / 8, cap=False)
    look = [(.02, .28), (.30, .56), (.52, .78), (.70, .96), (.10, .36)]
    bay(.10, H, lambda i: [shopwin(k, 0, .36, .168, .60, "shop:cafe", (look[i][0], .12, look[i][1], 1), .050, (1, 2), wine, t=.016, front=.018, board=None)] if i < 4 else [])
    for i, a in enumerate(sides()):
        with k.at(cx, 0, cz, ry=a), k.at(0, 0, ap): k.plaque(0, .245, .150, .125, .014, wine, b=.006, wob=0); k.box(s8 + .012, .022, .034, cream, 0, .335, .012, surf="ashlar", hide="-z", b=.005)
    ring(H - .075, .075, .034); posts(.36, H - .07)
    # the street front: door, cake window, name, round blind
    with side(k, "f", X, Z, bw, bd):
        def cakes(k):
            cake(k, -.150, 0, -.080, .040, .030, "#5B3526", "#E9DDC6", "#A02C36", stand=.030, slice_=.9); bundt(k, -.035, .002, -.078, .040); cake(k, .075, 0, -.080, .040, .036, "#C98F58", "#D98F98", None, stand=.046); cake(k, .170, 0, -.075, .034, .024, "#7E4A2C", "#B8733C", None)
            for i in range(4): croissant(k, -.100 + .052 * i, .002, -.022, .80, .3 * i - .4)
        k.wall(-bw / 2, bw / 2, .10, H, wall, [k.door(-.38, .075, .33, .77, wine, trim=cream, frame=cream, step=2, lamp=False, kind="panel", surf="painted"), shopwin(k, .075, .34, .46, .52, "shop:cafe", (.10, .12, .82, 1), .14, (2, 2), wine, goods=cakes, rail=None)], ground=False, corners=(.016, 0))
        for s in (-1, 1): k.plaque(.075 + s * .254, .575, .050, .60, .030, wine); k.plaque(.075 + s * .254, .215, .066, .15, .040, wineD)
        k.plaque(.075, .222, .455, .150, .018, wineD, wob=0); [k.plaque(.075 + s * .112, .222, .185, .096, .026, wine, b=.008, wob=0) for s in (-1, 1)]; k.box(.60, .028, .085, wine, .075, .302, .030, hide="-z"); k.box(.60, .044, .054, wine, .075, .875, .018, hide="-z")
        basket(k, .075, .900, .60, .27, .17, (wine, "#E6DCC6"), 6); k.sign("cafe", .03, 1.055, .66, .010); k.walllamp(-.585, .80); k.walllamp(-.175, .80); corner(k, -bw / 2, .14, H - .06, side=-1); k.anchor("shelf", .075, .36, .02)
        k.box(bw - .20, .034, .030, cream, -.10, H - .055, .008, surf="ashlar", hide="-z")
    with side(k, "r", X, Z, bw, bd):
        k.wall(-bd / 2, bd / 2, .10, H, wall, [k.win(.16, .42, .32, .46, trim=cream, shutters="#5F7468", box="mix", bars=(2, 1))], ground=False, corners=0); corner(k, bd / 2, .14, H - .06, side=1); k.box(bd, .034, .030, cream, 0, H - .055, .008, surf="ashlar", hide="-z"); k.anchor("work", -.12, 0, .34)
    with side(k, "l", X, Z, bw, bd):
        k.wall(-bd / 2, bd / 2, .10, H, wall, [k.win(-.24, .44, .26, .42, trim=cream, bars=(2, 1)), k.win(.12, .44, .26, .42, trim=cream, bars=(2, 1))], ground=False, corners=(0, .016)); [corner(k, s * bd / 2, .14, H - .06, side=s) for s in (-1, 1)]; k.box(bd, .034, .030, cream, 0, H - .055, .008, surf="ashlar", hide="-z")
        def emblem(k):   # a cup in low relief, steam above it
            k.lathe([(.022, -.030), (.040, -.018), (.046, .012), (.047, .022)], wine, 10, sz=.28, surf="painted"); k.tube([(.044, .012, .004), (.066, .012, .004), (.064, -.012, .004), (.040, -.016, .004)], .0050, wine, 5); k.box(.120, .008, .012, wine, 0, -.044, .004, b=.002); [k.tube([(x, .036, .004), (x + .009, .046, .004), (x - .004, .058, .004), (x + .005, .070, .004)], .0032, "#8C8478", 4) for x in (-.016, .012)]
        k.bracketsign("schild", bd / 2 - .13, 1.06, emblem, .19, .19); climber(k, -.40, .0, .26, .92, 11, "rose"); k.bare(.36, .30, .13, .16, "brick", 4)
    with side(k, "b", X, Z, bw, bd), plain(k):
        k.wall(-bw / 2, bw / 2, .10, H, wall, [k.door(-.30, .06, .32, .72, wineD, trim=cream, step=1, lamp=False, glass=False, name=None, kind="board"), k.win(.28, .46, .30, .38, trim=cream, bars=(2, 1))], ground=False); [corner(k, s * bw / 2, .14, H - .06, side=s) for s in (-1, 1)]; k.box(bw, .034, .030, cream, 0, H - .055, .008, surf="ashlar", hide="-z")
    def roof(y): k.hip(bw, bd, y, .56, "roof", ridge=.42, x=X, z=Z, surf="shingle", over=.10); k.far or [k.ball(.030, "roof", X + a * (bw / 2 + .092), y + .026, Z + c * (bd / 2 + .092), sy=.8, seg=7, surf="plaster") for a in (-1, 1) for c in (-1, 1)]; k.chimney(X - .30, y + .22, Z - .22, .52, .15, pots=2)
    def pipes(y):
        with k.at(X, y, Z): k.pipe(-bw / 2 + .045, .015, bd / 2 + .115, bd / 2 + .024, -y + .03); k.pipe(bw / 2 - .05, .015, -(bd / 2 + .115), -(bd / 2 + .024), -y + .03)
    with k.level(1, 2): roof(H); bell(H + .010); pipes(H)
    # the terrace
    table(k, .68, .72, .120, top="#DDD7CA", surf="painted"); chair(k, .68 + .17, .72 + .10, -2.1); chair(k, .68 - .15, .72 + .14, 2.35); cup(k, .72, .285, .75); cup(k, .645, .285, .76, turn=2)
    table(k, .02, .68, .115, ry=.5, top="#DDD7CA", surf="painted"); chair(k, .02 + .19, .68 + .02, -1.7); chair(k, .02 - .16, .68 + .11, 2.1); cup(k, .06, .285, .70, "#C9A59C"); cake(k, -.02, .285, .72, .022, .020, "#6A3F2A", "#EADFC8", None)
    aboard(k, -.90, .52, .35, "menu", wineD); ballplant(k, -.86, f + .10, .95); k.anchor("queue", X - .38, 0, f + .56, PI)
    bike(k, -.935, -.30, PI / 2, "#56705C", -.16, [("#B57A3A", -.02, .01), ("#C99A5A", .02, -.02)]) if False else None
    k.seam(bw + .04, bd + .04, X, Z, skip=[(-.80, -.36, f - .1, f + .3), (.0, .9, f - .3, f + .5)]); k.tufts([(-.95, .85), (-.94, -.88), (.94, -.90), (.96, .30), (.40, .95), (-.20, -.94), (.95, .95)])
    with k.level(1, 1): parasol(k, .66, .64, .97, .315, (wine, "#E6DCC6"), tilt=.05)
    with k.level(2):
        parasol(k, .66, .64, 1.00, .325, (wine, "#E6DCC6"), tilt=.04); parasol(k, .02, .60, .93, .310, ("#E6DCC6", "#E6DCC6"), tilt=-.05, ry=.3)
        table(k, .74, -.30, .105, top="#DDD7CA", surf="painted"); chair(k, .74, -.50, 0); chair(k, .76, -.10, PI); cup(k, .77, .285, -.27); cup(k, .71, .285, -.34, turn=2.5)
        planter(k, .935, .22, .46, .11, .15, PI / 2); planter(k, .935, -.74, .40, .11, .15, PI / 2); planter(k, .34, .925, .34, .11, .15, flowers="mix")
        for x, z in ((.93, .93), (.93, -.93)): k.lathe([(.034, 0), (.034, .02), (.020, .045), (.0135, .10), (.0115, 1.08), (.020, 1.10), (.020, 1.115), (.010, 1.125), (.017, 1.145), (.0, 1.165)], "#3F4A44", 8, x, .012, z, keep=not k.far, surf="metal")
        garland(k, (.93, 1.08, .93), (cx + .24, 1.14, cz + .24), 8, .07); garland(k, (.93, 1.08, .93), (.93, 1.08, -.93), 14, .13); garland(k, (.93, 1.08, -.93), (X + bw / 2, 1.12, -.80), 5, .04)
    with k.level(3):
        Y = H + U; k.box(bw + .05, .050, bd + .05, cream, X, H - .010, Z, surf="ashlar", b=.010, keep=True)
        with side(k, "f", X, Z, bw, bd): k.wall(-bw / 2, bw / 2, H + .03, Y, wall, [k.win(x, H + .24, .27, .42, trim=cream, shutters="#5F7468", box="red" if x < 0 else "mix", bars=(2, 1)) for x in (-.36, .12)], ground=False, corners=(.016, 0)); corner(k, -bw / 2, H + .06, Y - .04, side=-1)
        with side(k, "r", X, Z, bw, bd): k.wall(-bd / 2, bd / 2, H + .03, Y, wall, [k.win(.16, H + .24, .27, .42, trim=cream, shutters="#5F7468", box="mix", bars=(2, 1))], ground=False, corners=0); corner(k, bd / 2, H + .06, Y - .04, side=1)
        with side(k, "l", X, Z, bw, bd): k.wall(-bd / 2, bd / 2, H + .03, Y, wall, [k.win(-.18, H + .24, .27, .42, trim=cream, shutters="#5F7468", bars=(2, 1))], ground=False, corners=(0, .016)); [corner(k, s * bd / 2, H + .06, Y - .04, side=s) for s in (-1, 1)]
        with side(k, "b", X, Z, bw, bd), plain(k): k.wall(-bw / 2, bw / 2, H + .03, Y, wall, [k.win(x, H + .26, .25, .38, trim=cream, bars=(2, 1)) for x in (-.30, .30)], ground=False)
        bay(H - .02, Y + .02, lambda i: [k.win(0, H + .27, .158, .44, (0, 3, 7, 4)[i], frame=wine, sill=None, bars=(1, 2), depth=.045, t=.015)] if i < 4 else []); posts(H + .04, Y - .03); ring(H - .004, .044, .022); ring(H + .235, .022, .014); ring(Y - .04, .070, .034); roof(Y); bell(Y + .035, 1.12); pipes(Y)
    k.anim("schild", "sway", "x", 1.2, .07)

# ---------- Gasthaus ----------
def beams(k, color, w=.046, t=.015):
    """Returns b(x0, y0, x1, y1): one hewn beam lying on the wall (cheaper than k.timber, for big half-timbered walls)."""
    def b(x0, y0, x1, y1, ww=None, caps=False):
        ww = (ww or w) * (1 + (k.R.random() - .5) * .16); j = lambda: (k.R.random() - .5) * .007 if k.near else 0
        if k.far: k._flat((x0 + x1) / 2, (y0 + y1) / 2, math.dist((x0, y0), (x1, y1)), ww, t, color, "timber", 0, math.atan2(y1 - y0, x1 - x0), False); return
        k.bar((x0 + j(), y0 + j(), t / 2), (x1 + j(), y1 + j(), t / 2), ww, t, color, "timber", (0, 0, 1), .005, .0028, .32, "-z", caps, keep=True)
    return b
def barrel(k, x, y, z, r=.075, h=.19, ry=0, lying=False, wood="#8A6340"):
    if k.far and not lying and h < .15: return
    with k.at(x, y + (r * 1.12 if lying else 0), z, ry=ry, rx=PI / 2 if lying else 0), k.at(0, -h / 2 if lying else 0, 0):
        n = (14, 8, 5)[k.lod]; g = lambda t: r * (.86 + .26 * math.sin(PI * (.12 + .76 * t)) ** 1.0 - .02); sheet(k, lambda u, v: (math.sin(-2 * PI * v) * g(u), h * u, math.cos(-2 * PI * v) * g(u)), (4, 2, 1)[k.lod], n, wood, "planks", under=0)
        for e, up in ((h - .010, 1), (.010, -1)): k.disc(g(1) * .97, wood, 0, e, 0, n, up, "planks", exact=True) if up > 0 or lying else None
        if not k.far: [k.lathe([(g(a) + .0035, h * a), (g(a + .055) + .0035, h * (a + .055))], IRON, n if k.near else 13, cap=False) for a in ((.05, .26, .68, .88) if k.near else (.24, .70))]
def beerset(k, x, z, ry=0, w=.62, wood="#A07B50", mugs=2, cloth=None):
    """A long folding table with two benches."""
    with k.at(x, .012, z, ry=ry):
        k.block(-w / 2, w / 2, -.09, .09)
        for zz, yy, d, n in ((0, .272, .19, 3), (-.195, .160, .085, 2), (.195, .160, .085, 2)):
            if k.lod: k.box(w, .016, d, wood, 0, yy, zz, surf="planks", keep=True, b=0)
            else: [k.box(w * (1 - .012 * k.R.random()), .015, d / n - .004, wood, 0, yy, zz - d / 2 + d / n * (q + .5), surf="timber", b=.003, wob=0) for q in range(n)]
            if not k.far:
                for s in (-1, 1):
                    X = s * (w / 2 - .085); D = d * .42; k.tube([(X, 0, zz - D * 1.15), (X - s * .012, yy * .92, zz - D * .72), (X - s * .012, yy - .003, zz + D * .72), (X, 0, zz + D * 1.15)][::1], .0060, "#4C5A50", 4, "metal"); k.tube([(X, yy * .25, zz - D), (X, yy * .25, zz + D)], .0045, "#4C5A50", 3, "metal") if k.near else None
        for s in (-1, 1): [k.anchor("seat", q * w * .26, .178, s * .195, 0 if s < 0 else PI) for q in (-1, 1)]
        if cloth and not k.far: sheet(k, lambda u, v: (-.13 + .26 * u, .290 + .003 * math.sin(u * 9) - (.055 * max(0, abs(v - .5) * 2 - .74) / .26), (.5 - v) * -.24 * -1), 4 if k.near else 1, 6 if k.near else 3, cloth, "painted", under=0)
        for i in range(mugs): glass(k, -.16 + .17 * i + .03 * (i % 2), .288, .040 * (-1) ** i, "#D09A34", .052, .0155, "#F4EBD6")
def hipcross(k, b, x0, y0, x1, y1): b(x0, y0, x1, y1, .036); b(x0, y1, x1, y0, .036)
def yardtree(k, x, z, H, R, r0=.055, first=.42, limbs=7, cards=95, pics=("beech1", "linden"), size=.34, seed=3, bark="#FFFFFF"):
    """A modest tree for a yard: a leaning trunk, a few limbs and a full, uneven crown; much cheaper than the park trees."""
    r = random.Random(seed); P = [(.05 * math.sin(i * .9 + seed) * i / 8, H * .80 * i / 8 - .02, .05 * math.cos(i * .7 + seed) * i / 8) for i in range(9)]; mid = (0, H * .70, 0); C = []
    with k.at(x, 0, z):
        k.block(-r0 * 1.3, r0 * 1.3, -r0 * 1.3, r0 * 1.3); k.tube(P, [r0 * (1.25 if i == 0 else 1 - .78 * (i / 8)) for i in range(9)], bark, 9, "bark", keep=True, flare=lambda a, i: 1 + .28 * math.cos(5 * a) * math.exp(-i))
        for i in range(limbs):
            t = first + (.97 - first) * i / (limbs - 1); p = lerp(P[min(7, int(t * 8))], P[min(8, int(t * 8) + 1)], t * 8 % 1); a = i * 2.39996 + r.uniform(-.3, .3); L = R * (1 - .45 * (i / limbs) ** 1.5) * r.uniform(.8, 1.1); up = .35 + .75 * i / limbs; d = norm((math.sin(a), up, math.cos(a))); m = add(p, add(mul(d, L * .5), (0, -.02, 0))); e = add(p, add(mul(d, L), (0, .05, 0))); k.tube([p, m, e], [r0 * .42, r0 * .26, r0 * .08], bark, 5, "bark"); C.append((m, e, a))
        n = round(cards * (1, .40, .14)[k.lod]); g = (1, 1.45, 2.3)[k.lod]
        for i in range(n):
            m, e, a = C[i % limbs]; q = lerp(m, e, r.uniform(.15, 1.05)); d = norm((math.sin(a) * .6 + r.uniform(-1, 1), r.uniform(-.35, 1.0), math.cos(a) * .6 + r.uniform(-1, 1))); q = add(q, mul(d, R * .12)); far = min(1, math.dist(q, mid) / (R * 1.15)); hh = min(1, max(0, (q[1] - H * .4) / (H * .55))); ao = (.44 + .56 * far) * (.82 + .18 * hh); k.spray(add(q, mul(d, -size * g * .15)), d, size * g * r.uniform(.85, 1.15), pics[i % len(pics)], r.uniform(0, 6), r.uniform(.1, .3), 1, mid, (ao * .72, min(1, ao * 1.1)), f"#FFFFFF*{round(.84 + .26 * r.random(), 2)}", (.3, .8), soft=.55)

@asset("gasthaus", 3, 2, "shops", seed=15, colors=dict(roof="#7C4A3A", door="#4F3A2A"))
def gasthaus(k):
    """An old inn: plaster below, a half-timbered storey that leans out above, a steep roof, and a low cellar wing of field stones.
    Level 2: a pergola with hops, a second table, lamps. Level 3: a gabled bay in the roof and a long balcony full of geraniums."""
    plas, fill, wood, sand, green = "#D6C29A", "#E8DEC8", "#54392B", "#C6AE86", "#4C6552"; X, Z, bw, bd, H, U, rise, J = -.325, -.30, 1.65, 1.20, 1.18, .76, .96, .05; f = Z + bd / 2; T1 = H + U; WX, WZ, ww, wd, WH = .825, -.36, .67, 1.02, 1.0
    k.patch(k.rectpts(-1.47, 1.47, -.96, .97), "gravel", .012); k.patch(k.rectpts(-.23, .23, f, .97), "paving", .022)
    k.plinth(bw, bd, .17, x=X, z=Z); k.plinth(ww, wd, .10, x=WX, z=WZ)
    # ground floor
    sh = dict(trim=sand, shutters=green, bars=(2, 2), leaf="heart")
    with side(k, "f", X, Z, bw, bd):
        W, rest = pairwin(k, -.385, .42, .235, .42, (1, 5), sand, green); k.wall(-bw / 2, bw / 2, .12, H, plas, W + [k.door(.325, .080, .38, .80, "door", arch=.12, trim=sand, frame="#4A3A2C", step=2, lamp=False, kind="panel", glass=False)], ground=False, corners=(.016, 0)); rest()
        corner(k, -bw / 2, .18, H - .05, side=-1, h=.135); corner(k, bw / 2, .18, H - .05, side=1, h=.135); k.sign("gasthaus", .325, 1.040, .74, .012); k.walllamp(.066, .84); k.walllamp(.615, .82); k.bare(-.42, .27, .20, .13, "brick", 2)
        k.pic(.690, .50, .115, .165, "menu2", .020); k.plaque(.690, .5825, .140, .190, .018, wood, surf="timber", b=.004)   # the menu in its case
    for s in "lr":
        with side(k, s, X, Z, bw, bd): k.wall(-bd / 2, bd / 2, .12, H, plas, [k.win(-.31, .42, .22, .42, 2, **sh), k.win(.23, .42, .22, .42, 0, **sh)] if s == "l" else [], ground=False, corners=(0, .016) if s == "l" else 0, detail=None if s == "l" else .6)
    with side(k, "l", X, Z, bw, bd): [corner(k, s * bd / 2, .18, H - .05, side=s, h=.135) for s in (-1, 1)]; climber(k, -.50, 0, .30, 1.12, 13, "ivy")
    with side(k, "b", X, Z, bw, bd), plain(k): k.wall(-bw / 2, bw / 2, .12, H, plas, [k.win(-.52, .44, .25, .38, trim=sand, bars=(2, 1)), k.win(.52, .44, .25, .38, trim=sand, bars=(2, 1)), k.door(0, .06, .33, .74, "door", trim=sand, step=1, lamp=False, glass=False, name=None, kind="board")], ground=False); [corner(k, s * bw / 2, .18, H - .05, side=s) for s in (-1, 1)]
    # the half-timbered storey leans out over the street and over the side
    x0, x1, z0, z1 = X - bw / 2 - J, X + bw / 2, Z - bd / 2, f + J; UX, UZ, uw, ud = (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0; wy, wh = H + .27, .34; b = beams(k, wood)
    k.box(uw, .012, ud, OLDWOOD, UX, H - .004, UZ, b=0, surf="planks", hide="+y", keep=True)
    if not k.far:
        for i in range(11): k.box(.044, .046, .085, wood, x0 + .06 + (uw - .12) * i / 10, H - .046, f + .012, b=0 if k.lod else .006, surf="timber", hide="-z+y", keep=True)
        for i in range(8): k.box(.085, .046, .044, wood, X - bw / 2 - .012, H - .046, z0 + .08 + (ud - .16) * i / 7, b=0 if k.lod else .006, surf="timber", hide="+x+y", keep=True)
    wins = (-.53, .01, .54); bx = dict(box="red", bars=(2, 2), frame="#E9E3D4", sill=None)
    with side(k, "f", UX, UZ, uw, ud):
        k.wall(-uw / 2, uw / 2, H, T1, fill, [k.win(x, wy, .26, wh, (4, 6, 3)[i], **bx) for i, x in enumerate(wins)], ground=False, corners=0); L, Rr = -uw / 2, uw / 2
        b(L - .015, H + .030, Rr + .015, H + .030, .060, "flat"); b(L - .015, T1 - .022, Rr + .015, T1 - .022, .046, "flat"); b(L - .015, wy - .022, Rr + .015, wy - .022, .040, "flat"); [b(s * (uw / 2 - .016), H + .06, s * (uw / 2 - .016), T1 - .04, .060) for s in (-1, 1)]
        for x in wins: [b(x + s * .152, H + .06, x + s * .152, T1 - .04, .040) for s in (-1, 1)]; k.far or b(x - .13, wy + wh + .020, x + .13, wy + wh + .020, .036)
        if not k.far:
            for xa, xb in ((-.378, -.142), (.162, .388)): b(xa + .02, wy + .01, xb - .02, T1 - .05, .036); b(xb - .02, wy + .01, xa + .02, T1 - .05, .036)
            for x in wins: hipcross(k, b, x - .13, H + .065, x + .13, wy - .045)
            for s in (-1, 1): b(s * (uw / 2 - .05), wy + .02, s * .695, T1 - .10, .034) if s > 0 else b(-uw / 2 + .05, T1 - .10, -.69, wy + .02, .034)
    with side(k, "l", UX, UZ, uw, ud):
        L, Rr = -ud / 2, ud / 2; k.wall(L, Rr, H, T1, fill, [k.win(x, wy, .24, wh, 2 if x < 0 else 7, **dict(bx, box="red" if x > 0 else None)) for x in (-.28, .28)] + [k.win(0, T1 + .20, .22, .28, 5, bars=(2, 1), sill=None)], gable=(0, T1 + rise, ud / 2), ground=False, corners=0); g = lambda x: T1 + rise * (1 - abs(x) / (ud / 2)) - .04
        b(L, H + .030, Rr, H + .030, .060); b(L, T1 - .005, Rr, T1 - .005, .056); b(L, wy - .022, Rr, wy - .022, .040); b(-.36, T1 + .50, .36, T1 + .50, .042) if not k.far else None
        for x in (-.43, -.13, .13, .43): b(x, H + .06, x, T1 - .03, .040)
        [b(s * (ud / 2 - .023), H + .06, s * (ud / 2 - .023), T1 - .03, .050) for s in (-1, 1)]
        if not k.far:
            for x in (-.13, .13, -.34, .34): b(x, T1 + .02, x, g(x) - .02 if abs(x) > .2 else T1 + .48, .038)
            for s in (-1, 1): b(s * .32, T1 + .04, s * .15, T1 + .46, .034); b(s * .56, T1 + .03, s * .37, T1 + .30, .034); hipcross(k, b, s * .28 - .13, H + .065, s * .28 + .13, wy - .045); b(s * .45, wy + .02, s * .555, T1 - .06, .034)
            b(0, T1 + .52, 0, g(0) - .03, .038); b(-.11, wy + .01, .11, T1 - .04, .034); b(.11, wy + .01, -.11, T1 - .04, .034)
    with side(k, "r", UX, UZ, uw, ud), plain(k):
        k.wall(-ud / 2, ud / 2, H, T1, fill, [k.win(.02, T1 + .20, .22, .28, 0, bars=(2, 1), sill=None)], gable=(0, T1 + rise, ud / 2), ground=False, corners=0); g = lambda x: T1 + rise * (1 - abs(x) / (ud / 2)) - .04
        b(-ud / 2, T1 - .005, ud / 2, T1 - .005, .056); [b(s * (ud / 2 - .023), H + .02, s * (ud / 2 - .023), T1 - .03, .050) for s in (-1, 1)]
        if not k.far: b(-.36, T1 + .50, .36, T1 + .50, .042); [b(x, H + .30, x, T1 + (.48 if abs(x) < .2 else .24), .038) for x in (-.36, -.12, .16, .36)]; [b(s * .55, T1 - .06, s * .38, H + .36, .034) for s in (-1, 1)]; b(0, T1 + .52, 0, g(0) - .03, .038)
    with side(k, "b", UX, UZ, uw, ud), plain(k):
        k.wall(-uw / 2, uw / 2, H, T1, fill, [k.win(x, wy, .24, wh, None, bars=(2, 1), sill=None) for x in (-.5, .0, .5)], ground=False, corners=0); b(-uw / 2, H + .03, uw / 2, H + .03, .060); b(-uw / 2, T1 - .02, uw / 2, T1 - .02, .046)
        if not k.far: b(-uw / 2, wy - .022, uw / 2, wy - .022, .040); [b(x, H + .06, x, T1 - .04, .040) for x in (-.80, -.64, -.36, -.14, .14, .36, .64, .80)]; b(-.33, H + .28, -.17, T1 - .05, .034); b(.33, H + .28, .17, T1 - .05, .034)
    k.gable(uw, ud, T1, rise, "roof", x=UX, z=UZ, barge=wood, over=.13, ends=.12, rafters=wood, pipes=[(uw / 2 - .05, -T1 + 1.0)]); k.chimney(-.86, T1 + .44, UZ - .24, .68, .18, .16, pots=2)
    # the cellar wing: field stones, a round gate, a low roof
    with side(k, "f", WX, WZ, ww, wd):
        k.wall(-ww / 2, ww / 2, 0, WH, "#FFFFFF", [k.door(.01, .030, .44, .74, "#6B4B34", arch=.20, trim=sand, frame="#4A3A2C", step=1, lamp=False, glass=False, name=None, kind="board")], surf="stonewall", ground=False)
    with side(k, "r", WX, WZ, ww, wd), plain(k): k.wall(-wd / 2, wd / 2, 0, WH, "#FFFFFF", [k.win(0, .50, .22, .22, 6, trim=sand, bars=(3, 1))], surf="stonewall", gable=(0, WH + .60, wd / 2), ground=False); b(-wd / 2 + .06, WH + .02, wd / 2 - .06, WH + .02, .05) if not k.far else None
    with side(k, "b", WX, WZ, ww, wd), plain(k): k.wall(-ww / 2, ww / 2, 0, WH, "#FFFFFF", [k.win(0, .50, .22, .22, 6, trim=sand, bars=(3, 1))], surf="stonewall", ground=False)
    k.gable(ww, wd, WH, .60, "roof", x=WX, z=WZ, barge=wood, over=.11, ends=.10, rafters=None, sag=.02, pipes=[(ww / 2 - .03, -WH + .02)])
    # yard
    barrel(k, .60, .016, .30, .070, .19); barrel(k, 1.07, .016, .26, .078, .20, .4); barrel(k, 1.11, .016, .43, .062, .15, .8)
    beerset(k, -.90, .665, mugs=3, cloth="#A8453C"); yardtree(k, 1.20, .60, 2.45, .58, .058, .58, 7, 104, seed=6)
    ballplant(k, -.30, f + .12, 1.0); ballplant(k, .29, f + .12, .95); aboard(k, -.38, .84, .3, "menu2", wood)
    k.anchor("queue", 0, 0, f + .52, PI); k.anchor("work", .30, 0, f + .22); k.anchor("shelf", -.90, .30, .665)
    k.seam(bw + .04, bd + .04, X, Z, skip=[(-.26, .26, f - .1, f + .3)]); k.seam(ww + .04, wd + .04, WX, WZ, skip=[(.55, 1.1, .0, .3)]); k.tufts([(-1.45, .90), (-1.44, -.40), (1.30, .74), (1.12, .74), (1.42, -.9), (-.40, .95), (.50, .96), (1.45, .95), (-1.44, .35)])
    with side(k, "l", UX, UZ, uw, ud):
        def mug(k): k.lathe([(.034, -.052), (.036, -.048), (.036, .016)], "#D09A34", 10, sz=.30); k.lathe([(.040, .010), (.043, .024), (.036, .036), (.018, .044), (0, .046)], "#F4EBD6", 10, sz=.36, cap=False); k.tube([(.034, .004, .004), (.062, .000, .004), (.062, -.034, .004), (.034, -.040, .004)], .0055, "#D09A34", 5)
    with side(k, "l", X, Z, bw, bd): k.bracketsign("schild", bd / 2 - .10, 1.03, mug, .20, .20)
    k.anim("schild", "sway", "x", 1.1, .06)
    with k.level(2):   # the beer garden
        beerset(k, .62, .69, PI / 2, w=.46, mugs=2)
        for x in (-1.37, -.92, -.47): k.post(x, .925, .98, wood, .042, y=.010)
        k.bar((-1.45, 1.000, .925), (-.39, 1.000, .925), .046, .050, wood, "timber", (0, 1, 0), .005, keep=True); k.bar((-1.45, 1.040, f + .03), (-.44, 1.040, f + .03), .030, .050, wood, "timber", (0, 1, 0), .005)
        for i in range(8 if not k.far else 3): xx = -1.40 + .97 * i / (7 if not k.far else 2); k.bar((xx, 1.075, f + .01), (xx, 1.035, .985), .026, .034, wood, "timber", (0, 1, 0), .004, wob=0, caps="flat", keep=True)
        for i in range((34, 14, 5)[k.lod]):   # hops over the beams and down the posts
            t = k.R.random(); top = i % 3 != 0; p = (-1.42 + 1.02 * t, 1.055 + .03 * k.R.random(), f + .06 + .62 * k.R.random()) if top else ((-1.37, -.92, -.47)[i // 3 % 3] + .02, .15 + .85 * ((i // 3 * .37) % 1), .935); d = (k.R.uniform(-1, 1), k.R.uniform(.0, .5) if i % 2 else k.R.uniform(-1.2, -.2), k.R.uniform(-.4, 1)) if top else (k.R.uniform(-1, 1), .6, k.R.uniform(.1, 1)); k.spray(p, d, (.26 if top else .17) * (1, 1.4, 2)[k.lod], "hop" if i % 4 else "ivy", k.R.uniform(-1, 1), .3, 1, (p[0], p[1] - .12, p[2] - .06), (.6, 1), wind=(.05, .35), segs=1)
        for i in range(4): bulb(k, -1.22 + .22 * i, .955, .66, .016); k.tube([(-1.22 + .22 * i, .975, .66), (-1.22 + .22 * i, 1.05, .66)], .0025, IRON, 3)
        k.anchor("light", -.9, .95, .66); garland(k, (-1.42, .985, .955), (-.42, .985, .955), 9, .035); garland(k, (X + bw / 2, 1.13, f + .05), (1.17, 1.22, .60), 7, .07); barrel(k, -1.36, .016, .47, .066, .18)
    with k.level(3):
        dz = z1 + .012; dw, dh, dr = .66, .40, .44; k.dormer(UX + .01, T1 - .02, dz, dw, dh, .60, fill, "roof", 0, trim=wood, rise=dr)
        with k.at(UX + .01, T1 - .02, dz):   # timber on the gabled bay
            b(-dw / 2, .03, dw / 2, .03, .056); [b(s * (dw / 2 - .022), .05, s * (dw / 2 - .022), dh, .046) for s in (-1, 1)]; b(-dw / 2 + .02, dh + .02, dw / 2 - .02, dh + .02, .044)
            if not k.far: [b(s * .215, .05, s * .215, dh, .036) for s in (-1, 1)]; [b(s * .30, .06, s * .23, dh - .02, .030) for s in (-1, 1)]; b(0, dh + .04, 0, dh + dr - .07, .036); [b(s * .17, dh + .04, s * .03, dh + dr * .66, .030) for s in (-1, 1)]
        by, bz, bl, br_ = H + .035, z1 + .225, x0 + .02, x1 - .02   # the balcony
        k.box(br_ - bl, .026, bz - z1 + .02, "#7A583C", (bl + br_) / 2, by - .026, (bz + z1) / 2, surf="planks", b=.004, keep=True); k.bar((bl - .02, by + .235, bz - .012), (br_ + .02, by + .235, bz - .012), .036, .030, wood, "timber", (0, 1, 0), .005, keep=True); k.bar((bl, by + .035, bz - .012), (br_, by + .035, bz - .012), .024, .026, wood, "timber", (0, 1, 0), 0, keep=True)
        for x in (bl + .02, bl + (br_ - bl) * .335, bl + (br_ - bl) * .665, br_ - .02): k.post(x, bz - .012, .27, wood, .036, y=by - .03); -.40 < x < .40 or k.bar((x, by - .19, z1 - J + .012), (x, by - .02, bz - .03), .032, .030, wood, "timber", (0, 1, 0), .004, wob=0, keep=not k.far)
        n = 26 if k.near else 0
        for i in range(n): x = bl + .05 + (br_ - bl - .10) * i / (n - 1); k.plaque(x, by + .135, .038, .178, .010, wood if i % 2 else "#6A4A36", z=bz - .017, surf="timber", b=0, wob=0, caps=False); k.plaque(x, by + .135, .038, .178, .003, "#6A4A36", z=bz - .019, surf="timber", b=0, wob=0, caps=False) if False else None
        if k.lod: k.box(br_ - bl - .04, .178, .010, wood, (bl + br_) / 2, by + .046, bz - .012, surf="planks", b=0, keep=True, vert=False)
        for i in range(3): xx = bl + (br_ - bl) * (i + .5) / 3; k.flowerbox(xx, by + .215, (br_ - bl) / 3 - .07, "red", z=bz + .002)
        k.dormer(WX, WH + .16, WZ + wd / 2 - .10, .30, .24, .40, fill, "roof", 4, trim=wood)
