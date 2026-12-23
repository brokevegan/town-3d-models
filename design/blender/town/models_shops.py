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
@contextmanager
def plainback(k):
    """Inside, the second plane of a roof (the one away from the street) is laid with drawn instead of single tiles: a third fewer triangles."""
    real, n = k.slope, [0]
    def slope(*a, **o):
        n[0] += 1
        if n[0] == 2 and k.near:
            with k.having(near=False): real(*a, **o)
        else: real(*a, **o)
    k.slope = slope; yield; del k.slope
def corner(k, x, y0, y1, side=1, h=.12, **o):
    """Corner stones: k.quoins, with larger ones at a distance."""
    if k.far: k._flat(x - side * .05, (y0 + y1) / 2, .10, y1 - y0, .008, "#FFFFFF", "ashlar", 0, 0, True)
    else: k.quoins(x, y0, y1, side=side, h=h if k.near else h * 2.1, w=.13 if k.near else .115, **o)
def calm(k):
    """At a distance walls are single large faces and windows lie flat on them: less crookedness there, or the windows would sink in."""
    if not k.near: k.wob = .0025
def octa(k): return {0: 8, 1: 15, 2: 22}[k.lod]     # number of sides for k.lathe that stays 8 in every detail level

# ---------- smooth things ----------
@contextmanager
def glazed(k, finish="varnish", only=("painted",)):
    """China, glazed tiles, enamel, tin and fine cloth show no brush marks: inside, everything with one of the surfaces in `only` is plain."""
    old, real = k.__dict__.get("poly"), k.poly; x, y, w, h = layout.B["white"]; spot = (x + w / 2, y + h / 2)
    def poly(pts, uv, color, surf="plaster", *a, **o): plain_ = surf in only; real(pts, [spot] * len(pts) if plain_ else uv, color, "art" if plain_ else surf, *a, **o)
    k.poly = poly
    with k.having(finish=finish): yield
    if old: k.poly = old
    else: del k.poly
def smooth(finish="dull"):
    """Decorator: the painted parts of the whole thing are plain, see glazed."""
    def deco(f):
        def g(k, *a, **o):
            with glazed(k, finish): return f(k, *a, **o)
        g.__doc__ = f.__doc__; return g
    return deco

# ---------- bent surfaces ----------
def sheet(k, f, nu, nv, color, surf="painted", under=.55, ao=None, level=False):
    """A bent surface f(u, v), u and v from 0 to 1, with soft normals; its front is where u x v points. under: shade of the back (0: none).
    level: the surface pattern lies straight on it, as seen from above (sand, soil)."""
    S = LAYERS[surf]["size"]; E = .004; nu, nv = max(1, nu), max(1, nv); o = k.R.random() * 5
    def nrm(u, v): u, v = min(1 - E, max(E, u)), min(1 - E, max(E, v)); return norm(cross(sub(f(u + E, v), f(u - E, v)), sub(f(u, v + E), f(u, v - E))))
    P = [[f(i / nu, j / nv) for j in range(nv + 1)] for i in range(nu + 1)]; N = [[nrm(i / nu, j / nv) for j in range(nv + 1)] for i in range(nu + 1)]; LU = sum(math.dist(P[i][nv // 2], P[i + 1][nv // 2]) for i in range(nu)); LV = sum(math.dist(P[-1][j], P[-1][j + 1]) for j in range(nv))
    for i in range(nu):
        for j in range(nv):
            q = []
            for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                if not any(math.dist(P[a][b], P[c][e]) < 1e-6 for c, e in q): q.append((a, b))
            if len(q) < 3: continue
            pts, uv, nn = [P[a][b] for a, b in q], [(a / nu * LU / S + o, b / nv * LV / S + o) for a, b in q], [N[a][b] for a, b in q]; uv = [(p[0] / S, -p[2] / S) for p in pts] if level else uv; k.poly(pts, uv, color, surf, nn, ao=ao)
            if under: k.poly(pts[::-1], uv[::-1], color, surf, [mul(n, -1) for n in nn[::-1]], ao=under)

@smooth()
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

@smooth()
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
        if k.lod:
            k.box(.108, .012, .108, c, 0, .162, .004, b=0, surf="timber", keep=True); hp = [(-.047, 0, -.060), (-.047, .258, -.060), (0, .300, -.072), (.047, .258, -.060), (.047, 0, -.060)]; k.tube(hp, .0065, metal, 3, keep=True); [k.tube([(s_ * .040, .163, .044), (s_ * .048, 0, .058)], .0060, metal, 3, keep=True) for s_ in (-1, 1)]; return
        k.lathe([(.055, 0), (.061, .005), (.060, .011), (.046, .014)], c, 11, 0, .160, .004, surf="timber"); t = lambda p, r, s=5: k.tube(p, r, metal, s)
        hoop = lambda R, y, z0: [(math.cos(a) * -R, y + math.sin(a) * R * 1.05, z0 - .014 * math.sin(a)) for a in ([PI * i / 6 for i in range(7)] if k.near else [0, PI / 3, 2 * PI / 3, PI])]
        t([(-.052, 0, -.066), (-.047, .165, -.048)] + hoop(.047, .258, -.060) + [(.047, .165, -.048), (.052, 0, -.066)], .0055)
        for s in (-1, 1): t([(s * .038, .163, .040), (s * .050, 0, .060)], .0050, 4)
        if k.near: t([(-.026, .170, -.050)] + hoop(.026, .236, -.060) + [(.026, .170, -.050)], .0040, 4); t([(-.045, .080, -.057), (0, .070, .0), (.045, .080, -.057)], .0032, 3)
@smooth("varnish")
def cup(k, x, y, z, c="#EFE9DC", s=1.0, fill="#4A2E1E", turn=0):
    if k.lod: return
    with k.at(x, y, z, ry=turn, s=s): k.lathe([(.008, .001), (.025, .005)], c, 9, cap=False, surf="painted"); k.lathe([(.009, .004), (.015, .012), (.0165, .027)], c, 8, cap=False); k.disc(.0152, fill, 0, .023, 0, 8); k.tube([(.014, .022, 0), (.024, .021, 0), (.024, .012, 0), (.013, .010, 0)], .0022, c, 3)
@smooth("varnish")
def glass(k, x, y, z, fill="#C98A2E", h=.045, r=.014, foam=None):
    """A filled drinking glass (a mug with foam, a lemonade, a sundae)."""
    if k.lod: return
    with k.having(finish="glass"): k.lathe([(r * .78, 0), (r * .92, h * .5), (r, h * .84)], fill, 8, x, y, z, cap=False)
    k.lathe([(r * 1.02, h * .82), (r * 1.08, h * .95), (r * .7, h * 1.06), (0, h * 1.10)] if foam else [(r, h * .84), (0, h * .84)], foam or fill, 8, x, y, z, cap=False)
def table(k, x, z, r=.125, h=.285, top="#C9BEA8", surf="ashlar", ry=0, block=True, legs=IRON, vase=True):
    """A round café table on a cast-iron foot."""
    with k.at(x, 0, z, ry=ry):
        if block: k.block(-r * .7, r * .7, -r * .7, r * .7)
        with glazed(k): k.lathe([(r * .94, 0), (r, .005), (r, .014), (r * .97, .019)] if k.near else [(r, 0), (r, .019)], top, 18, 0, h - .019, 0, surf=surf, keep=True)
        if not k.near: k.tube([(0, 0, 0), (0, h - .02, 0)], .02 if k.far else .013, legs, 4, keep=True); k.far or k.lathe([(r * .62, .004), (.014, .040)], legs, 8, cap=False); return
        k.lathe([(.020, .030), (.012, .050), (.0085, .12), (.015, .150), (.0085, .175), (.010, h - .035), (.030, h - .019)], legs, 7, cap=False)
        for i in range(3): a = 2.0944 * i; s, c = math.sin(a), math.cos(a); k.tube([(0, .052, 0), (s * .055, .044, c * .055), (s * .098, .010, c * .098)], [.0115, .008, .0095], legs, 4)
        if vase and k.near: k.lathe([(.009, 0), (.014, .012), (.008, .030), (.010, .036)], "#7F9AA0", 7, .02, h, -.02, cap=False); k.plant("daisy", .02, h + .026, -.02, .055, .055, n=2)
def aboard(k, x, z, ry=0, picture="menu", wood="#6B4A33", h=.36, w=.21):
    """A folding price board on the pavement; its two halves lean against each other at the top."""
    with k.at(x, .016, z, ry=ry):
        for s in (-1, 1):
            with k.at(0, 0, s * .058, rx=-.16, ry=0 if s > 0 else PI): k.box(w, h, .015, wood, surf="timber", b=.004, wob=0, keep=not k.far); k.pic(0, .025, w - .034, h - .055, picture, .0118)
        k.near and [k.tube([(s * (w / 2 + .002), .10, -.040), (s * (w / 2 + .002), .085, 0), (s * (w / 2 + .002), .10, .040)], .0024, IRON, 3) for s in (-1, 1)]
ICON = (.060, .12, .250, .88)     # where the emblem is on a painted name board
def bsign(k, name, x, y, make, w=.19, h=.19, picture="cafe", ground=None):
    """k.bracketsign with a painted ground; further away the arm and a board with the emblem of the painted name board."""
    if k.near:
        def face(k): ground and k._flat(0, 0, w - .037, h - .037, .0006, ground, "painted", 0, 0, False); make(k)
        k.bracketsign(name, x, y, face, w, h); return
    k.box(.012, .012, .33, IRON, x, y + .014, .165, b=0, keep=True)
    with k.part(name, (x, y + .016, .20)) if not k.far else k.having():
        k.box(.022, h, w, "#5B4030", x, y - .03 - h, .20, b=0, surf="timber", keep=True)
        for sg in (1, -1):
            with k.at(x + sg * .0125, y - .03 - h / 2, .20, ry=sg * PI / 2): k.pic(0, .014 - h / 2, w - .028, h - .028, "sign:" + picture, 0, crop=ICON)
def bulb(k, x, y, z, r=.013):
    """A small lamp that glows at night."""
    if k.far: return
    c = layout.B["lamp"]; uv = [(c[0] + 8, c[1] + 24), (c[0] + 24, c[1] + 24), (c[0] + 16, c[1] + 8)]; R = [(math.sin(a) * r, 0, math.cos(a) * r) for a in (0, 2.0944, 4.1888)]
    with k.having(finish="glass", solid=False):
        for i in range(3):
            for yy in (r * 1.15, -r * 1.35): f = [R[i], R[(i + 1) % 3], (0, yy, 0)]; f = f if yy > 0 else f[::-1]; k.poly([add(p, (x, y, z)) for p in f], uv, "#FFF1C4", "art", [norm(p) for p in f], ao=1)
    if k.near and r > .0125: k.box(r * .9, r * 1.1, r * .9, IRON, x, y + r * .8, z, b=0)
def garland(k, a, b, n=8, sag=.10, r=.012):
    """A string of lamps between two points."""
    P = [add(lerp(a, b, i / n), (0, -sag * 4 * (i / n) * (1 - i / n), 0)) for i in range(n + 1)]; k.tube(P, .0030, "#2E2A28", 3)
    if not k.far: [bulb(k, *add(p, (0, -.022, 0)), r) for i, p in enumerate(P[1:-1]) if k.near or i % 2 == 0]
def lamppost(k, x, z, color="#3F4A44"):
    """A thin turned post that carries strings of lamps."""
    if k.near: k.lathe([(.034, 0), (.034, .02), (.020, .045), (.0135, .10), (.0115, 1.08), (.020, 1.10), (.020, 1.115), (.010, 1.125), (.017, 1.145), (.0, 1.165)], color, 8, x, .012, z, surf="metal")
    else: k.box(.026, 1.16, .026, color, x, .012, z, b=0, vert=True, surf="metal", keep=True, hide="-y")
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
        m = n or max(2, round(w / (.078 if k.near else .15))); mid = (0, h - .02, 0)
        for i in range(m if not k.far else 2):
            for s in ((-1, 1) if k.near else (0,)): xx = -w / 2 + w * (i + .5) / (m if not k.far else 2); k.spray((xx, h - .03, s * d * .16), (k.R.uniform(-.25, .25), 1, s * .25), tall * k.R.uniform(.85, 1.15) * (1 if k.near else 1.15), what[i % len(what)], k.R.uniform(-.7, .7), .05, (.8, 1.1, 1.9)[k.lod], (xx, h - .05, 0), (.45, 1), wind=(0, .25), segs=1 if k.lod else 2)
def worn(k, x, y, w, h, seed=0, edge="#CDBF9F", surf="brick"):
    """Plaster that the damp has eaten away just above the stone foot: a ragged upper edge, the bricks behind. (x: middle, y: top of the foot)"""
    if not k.near: return
    n = 18; S = LAYERS[surf]["size"]; lean = 1 + .45 * math.sin(seed * 2.4); X = [x - w / 2 + w * i / n for i in range(n + 1)]; Y = [y + h * (math.sin(PI * (i / n) ** lean) ** .75 if 0 < i < n else 0) * (.80 + .42 * noise3(i * 5.2 / n, seed * 3.7, 0) + .10 * noise3(i * .9, seed * 1.3, 5)) for i in range(n + 1)]   # a soft, lopsided edge
    for i in range(n):
        a, b, p, q = X[i], X[i + 1], Y[i], Y[i + 1]; f = [(a, y - .02), (b, y - .02), (b, q), (a, p)]; k.poly([(*c, .0035) for c in f], [(c / S, d / S) for c, d in f], "#FFFFFF", surf, (0, 0, 1), ao=.82); m = norm((p - q, b - a, 0)); o = .007
        k.poly([(a, p, .0068), (b, q, .0068), (b + m[0] * o, q + m[1] * o, .0010), (a + m[0] * o, p + m[1] * o, .0010)], [(a, p), (b, q), (b, q + .01), (a, p + .01)], edge, "plaster", [(0, 0, 1), (0, 0, 1), (m[0] * .6, m[1] * .6, .8), (m[0] * .6, m[1] * .6, .8)]); k.poly([(a, p, .0032), (b, q, .0032), (b, q, .0068), (a, p, .0068)], [(a, p), (b, p), (b, p + .004), (a, p + .004)], edge, "plaster", (-m[0], -m[1], .3), ao=.5)
def log(k, x, y, z, l, r):
    """Firewood: a round of bark with a pale sawn end towards the yard."""
    k.tube([(x, y, z), (x, y, z + l)], [r, r], ("#A58C70", "#94785A", "#B09A80")[int(x * 97) % 3], 8, "timber")
    with k.at(x, y, z + l + .0005, rx=PI / 2): k.disc(r, ("#E2C59A", "#D3B285")[int(x * 61) % 2], 0, 0, 0, 8, surf="plaster")
def dustbin(k, x, z, s=1.0):
    """A dented zinc bin with a lid and two handles."""
    if k.far: return
    k.lathe([(.058 * s, 0), (.064 * s, .16 * s), (.068 * s, .162 * s), (.068 * s, .170 * s), (.020 * s, .186 * s), (0, .187 * s)], ZINC, 13, x, .012, z, cap=False, rough=.03)
    if k.near: k.tube([(x - .016, .012 + .186 * s, z), (x - .012, .012 + .202 * s, z), (x + .012, .012 + .202 * s, z), (x + .016, .012 + .186 * s, z)], .0032, IRON, 4); [k.tube([(x + q * .064 * s, .012 + .135 * s, z - .018), (x + q * .076 * s, .012 + .125 * s, z), (x + q * .064 * s, .012 + .135 * s, z + .018)], .0032, IRON, 4) for q in (-1, 1)]
def ballplant(k, x, z, s=1.0, pot="#8C8578", what="shrub", stem=.0, R=.105, potsurf="ashlar"):
    """A clipped bay tree or a round bush in a stone pot."""
    if k.far: k.lathe([(.062 * s, 0), (.084 * s, .124 * s)], pot, 12, x, .012, z, surf=potsurf)
    else: k.lathe([(.060 * s, 0), (.066 * s, .008), (.080 * s, .10 * s), (.086 * s, .106 * s), (.086 * s, .124 * s), (.074 * s, .126 * s), (.070 * s, .112 * s)], pot, 12, x, .012, z, cap=False, surf=potsurf); k.disc(.074 * s, "#FFFFFF", x, .012 + .112 * s, z, 8, surf="soil")
    y0 = .012 + .11 * s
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
            with k.at(-.030, .110, .010, rx=PI / 2): k.lathe([(.030, 0), (.030, .006)], ZINC, 10)
            for s in (-1, 1): k.tube([(-.030, .110, s * .012), (-.030 + s * .030, .110 - s * .036, s * .022), (-.030 + s * .030, .110 - s * .036, s * .050)], .0042, IRON, 3)
            k.box(.13, .006, .075, IRON, a + .02, .272, 0, b=0); k.tube([(a, r, .012), (a - .02, .272, .03)], .0030, IRON, 3); k.tube([(a, r, -.012), (a - .02, .272, -.03)], .0030, IRON, 3)
        if basketful is not None:
            k.lathe([(.048, 0), (.060, .062), (.063, .066), (.058, .066), (.047, .010)], "#A07B4C", 9, .218, .268, 0, cap=False, surf="planks", sz=1.25)
            if k.near and basketful: [k.ball(.020, c, .218 + dx, .330, dz, seg=6, surf="plaster") for c, dx, dz in basketful]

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
def croissant(k, x, y, z, s=1, ry=0, c="#A96B30"):
    """A croissant lies on its belly and leans towards the customer, so that its shape can be read."""
    if k.lod: return
    A = [-1.35, -1.02, -1.0, -.62, -.60, -.21, .21, .60, .62, 1.0, 1.02, 1.35]; Q = [.0035, .0100, .0085, .0148, .0128, .0180, .0180, .0128, .0148, .0085, .0100, .0035]
    with k.at(x, y, z, ry=ry, s=s), k.at(0, .016, 0, rx=.55): k.tube([(math.sin(a) * .032, 0, -math.cos(a) * .032 + .020) for a in A], Q, c, 7, "plaster")
def mixhex(a, b, t): return "#" + "".join(f"{round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t):02X}" for i in (1, 3, 5))

# ---------- Café ----------
@asset("cafe", 2, 2, "shops", seed=7, colors=dict(roof="#656A6B"))
def cafe(k):
    """A corner café: a plastered house with a glazed, eight-sided bay under a bell roof. Level 2: parasols, hedges and strings of lamps on
    the terrace. Level 3: a flat above, and the bay becomes a little tower."""
    calm(k)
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
    def ring(y, w=.050, out=.030, c=cream): k.lathe([(R - .01, 0), (R + out * .7, .004), (R + out, w * .35), (R + out, w * .7), (R + out * .4, w), (R - .01, w)], c, octa(k), cx, y, cz, surf="plaster", smooth=False, start=PI / 8, cap=False, keep=not k.far)
    k.lathe([(R + .022, 0), (R + .022, .13), (R, .148)], "#FFFFFF", octa(k), cx, 0, cz, surf="stonewall", smooth=False, start=PI / 8, cap=False)
    look = [(.02, .28), (.30, .56), (.52, .78), (.70, .96), (.10, .36)]
    bay(.10, H, lambda i: [shopwin(k, 0, .36, .168, .60, "shop:cafe", (look[i][0], .12, look[i][1], 1), .050, (1, 2), wine, t=.016, front=.018, board=None)] if i < 4 else [])
    for i, a in enumerate(sides()):
        with k.at(cx, 0, cz, ry=a), k.at(0, 0, ap): k.plaque(0, .245, .150, .125, .014, wine, b=.006, wob=0); k.box(s8 + .012, .022, .034, cream, 0, .335, .012, surf="plaster", hide="-z", b=.005)
    ring(H - .075, .075, .034); posts(.36, H - .07)
    # the street front: door, cake window, name, round blind
    with side(k, "f", X, Z, bw, bd):
        def cakes(k):
            cake(k, -.150, 0, -.080, .040, .030, "#5B3526", "#E9DDC6", "#A02C36", stand=.030, slice_=.9); bundt(k, -.035, .002, -.078, .040); cake(k, .075, 0, -.080, .040, .036, "#C98F58", "#D98F98", None, stand=.046); cake(k, .170, 0, -.075, .034, .024, "#7E4A2C", "#B8733C", None)
            for i in range(4): croissant(k, -.110 + .066 * i, .002, -.030 + .010 * (i % 2), .92, .35 * (i % 3) - .3)
        k.wall(-bw / 2, bw / 2, .10, H, wall, [k.door(-.38, .075, .33, .77, wine, trim=cream, trimsurf="plaster", frame=cream, step=2, lamp=False, kind="panel", surf="painted"), shopwin(k, .085, .34, .44, .52, "shop:cafe", (.10, .12, .82, 1), .14, (2, 2), wine, goods=cakes, rail=None)], ground=False, corners=(.016, 0))
        for s in (-1, 1): k.plaque(.085 + s * .240, .575, .040, .60, .030, wine); k.plaque(.085 + s * .240, .215, .052, .15, .040, wineD)
        k.plaque(.085, .222, .435, .150, .018, wineD, wob=0); [k.plaque(.085 + s * .107, .222, .178, .096, .026, wine, b=.008, wob=0) for s in (-1, 1)]; k.box(.54, .028, .085, wine, .085, .302, .030, hide="-z"); k.box(.52, .044, .054, wine, .085, .875, .018, hide="-z")
        basket(k, .085, .900, .51, .27, .17, (wine, "#E6DCC6"), 6); k.sign("cafe", .03, 1.055, .66, .010); k.walllamp(-.618, .80); corner(k, -bw / 2, .14, H - .06, side=-1); k.anchor("shelf", .085, .36, .02)
        k.box(bw - .20, .034, .030, cream, -.10, H - .055, .008, surf="plaster", hide="-z")
    with side(k, "r", X, Z, bw, bd):
        k.wall(-bd / 2, bd / 2, .10, H, wall, [k.win(.16, .42, .32, .46, trim=cream, trimsurf="plaster", shutters="#5F7468", box="mix", bars=(2, 1))], ground=False, corners=0); corner(k, bd / 2, .14, H - .06, side=1); k.box(bd, .034, .030, cream, 0, H - .055, .008, surf="plaster", hide="-z"); k.anchor("work", -.12, 0, .34)
    with side(k, "l", X, Z, bw, bd):
        k.wall(-bd / 2, bd / 2, .10, H, wall, [k.win(-.24, .44, .26, .42, trim=cream, trimsurf="plaster", bars=(2, 1)), k.win(.12, .44, .26, .42, trim=cream, trimsurf="plaster", bars=(2, 1))], ground=False, corners=(0, .016)); [corner(k, s * bd / 2, .14, H - .06, side=s) for s in (-1, 1)]; k.box(bd, .034, .030, cream, 0, H - .055, .008, surf="plaster", hide="-z")
        def emblem(k):   # a cup in low relief, steam above it
            k.lathe([(.022, -.030), (.040, -.018), (.046, .012), (.047, .022)], wine, 10, sz=.28, surf="painted"); k.tube([(.044, .012, .004), (.066, .012, .004), (.064, -.012, .004), (.040, -.016, .004)], .0050, wine, 5); k.box(.120, .008, .012, wine, 0, -.044, .004, b=.002); [k.tube([(x, .036, .004), (x + .009, .046, .004), (x - .004, .058, .004), (x + .005, .070, .004)], .0032, "#8C8478", 4) for x in (-.016, .012)]
        bsign(k, "schild", bd / 2 - .13, 1.06, emblem, picture="cafe", ground="#EADCD2"); climber(k, -.40, .0, .26, .92, 11, "rose"); worn(k, .20, .145, .40, .15, 4, "#C3C3AE")
    with side(k, "b", X, Z, bw, bd), plain(k):
        k.walllamp(-.50, .80); dustbin(k, .10, .095); [k.crate(.36 + .015 * i, .014 + .104 * i, .072, None, .20, .115, .10, .09 * (1 - i), ("#9C7A54", "#8A6440")[i]) for i in range(2 if not k.far else 0)]
        k.wall(-bw / 2, bw / 2, .10, H, wall, [k.door(-.30, .06, .32, .72, wineD, trim=cream, trimsurf="plaster", step=1, lamp=False, glass=False, name=None, kind="board"), k.win(.28, .46, .30, .38, trim=cream, trimsurf="plaster", bars=(2, 1))], ground=False); [corner(k, s * bw / 2, .14, H - .06, side=s) for s in (-1, 1)]; k.box(bw, .034, .030, cream, 0, H - .055, .008, surf="plaster", hide="-z")
    def roof(y):
        with plainback(k): k.hip(bw, bd, y, .56, "roof", ridge=.42, x=X, z=Z, surf="shingle", over=.10)
        k.far or [k.ball(.030, "roof", X + a * (bw / 2 + .092), y + .026, Z + c * (bd / 2 + .092), sy=.8, seg=7, surf="plaster") for a in (-1, 1) for c in (-1, 1)]; k.chimney(X - .30, y + .22, Z - .22, .52, .15, pots=2)
    def pipes(y):
        with k.at(X, y, Z): k.pipe(-bw / 2 + .05, .015, -(bd / 2 + .115), -(bd / 2 + .024), -y + .03); k.pipe(bw / 2 - .05, .015, -(bd / 2 + .115), -(bd / 2 + .024), -y + .03)
    with k.level(1, 2): roof(H); bell(H + .010); pipes(H)
    # the terrace
    table(k, .68, .72, .120, top="#DDD7CA", surf="painted"); chair(k, .68 + .17, .72 + .10, -2.1); chair(k, .68 - .15, .72 + .14, 2.35); cup(k, .72, .285, .75); cup(k, .645, .285, .76, turn=2)
    table(k, .02, .68, .115, ry=.5, top="#DDD7CA", surf="painted"); chair(k, .02 + .19, .68 + .02, -1.7); chair(k, .02 - .16, .68 + .11, 2.1); cup(k, .06, .285, .70, "#C9A59C"); cake(k, -.02, .285, .72, .022, .020, "#6A3F2A", "#EADFC8", None)
    aboard(k, -.90, .52, .35, "menu", "#6B4A33"); ballplant(k, -.86, f + .10, .95); k.anchor("queue", X - .38, 0, f + .56, PI)
    k.seam(bw + .04, bd + .04, X, Z, skip=[(-.80, -.36, f - .1, f + .3), (.0, .9, f - .3, f + .5)]); k.tufts([(-.95, .85), (-.94, -.88), (.94, -.90), (.96, .30), (.40, .95), (-.20, -.94), (.95, .95)])
    with k.level(1, 1): parasol(k, .66, .64, .97, .315, (wine, "#E6DCC6"), tilt=.05)
    with k.level(2):
        parasol(k, .66, .64, 1.00, .325, (wine, "#E6DCC6"), tilt=.04); parasol(k, .735, -.30, .90, .245, (wine, "#E6DCC6"), tilt=-.04, ry=.3)
        table(k, .74, -.30, .105, top="#DDD7CA", surf="painted"); chair(k, .74, -.50, 0); chair(k, .76, -.10, PI); cup(k, .77, .285, -.27); cup(k, .71, .285, -.34, turn=2.5)
        planter(k, .935, .22, .46, .11, .15, PI / 2); planter(k, .935, -.74, .40, .11, .15, PI / 2); planter(k, .34, .925, .34, .11, .15, flowers="mix")
        for x, z in ((.93, .93), (.93, -.93)): lamppost(k, x, z, "#3F4A44")
        garland(k, (.93, 1.08, .93), (cx + .24, 1.14, cz + .24), 8, .07); garland(k, (.93, 1.08, .93), (.93, 1.08, -.93), 14, .13); garland(k, (.93, 1.08, -.93), (X + bw / 2, 1.12, -.80), 5, .04)
    with k.level(3):
        Y = H + U; k.box(bw + .05, .050, bd + .05, cream, X, H - .010, Z, surf="plaster", b=.010, keep=True)
        with side(k, "f", X, Z, bw, bd): k.wall(-bw / 2, bw / 2, H + .03, Y, wall, [k.win(x, H + .24, .27, .42, trim=cream, trimsurf="plaster", shutters="#5F7468", box="red" if x < 0 else "mix", bars=(2, 1)) for x in (-.36, .12)], ground=False, corners=(.016, 0)); corner(k, -bw / 2, H + .06, Y - .04, side=-1)
        with side(k, "r", X, Z, bw, bd): k.wall(-bd / 2, bd / 2, H + .03, Y, wall, [k.win(.16, H + .24, .27, .42, trim=cream, trimsurf="plaster", shutters="#5F7468", box="mix", bars=(2, 1))], ground=False, corners=0); corner(k, bd / 2, H + .06, Y - .04, side=1)
        with side(k, "l", X, Z, bw, bd): k.wall(-bd / 2, bd / 2, H + .03, Y, wall, [k.win(-.18, H + .24, .27, .42, trim=cream, trimsurf="plaster", shutters="#5F7468", bars=(2, 1))], ground=False, corners=(0, .016)); [corner(k, s * bd / 2, H + .06, Y - .04, side=s) for s in (-1, 1)]
        with side(k, "b", X, Z, bw, bd), plain(k): k.wall(-bw / 2, bw / 2, H + .03, Y, wall, [k.win(x, H + .26, .25, .38, trim=cream, trimsurf="plaster", bars=(2, 1)) for x in (-.30, .30)], ground=False)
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
    calm(k)
    plas, fill, wood, sand, green = "#D6C29A", "#E8DEC8", "#523D2F", "#F6ECD8", "#4C6552"; X, Z, bw, bd, H, U, rise, J = -.325, -.30, 1.65, 1.20, 1.18, .76, .96, .05; f = Z + bd / 2; T1 = H + U; WX, WZ, ww, wd, WH = .825, -.36, .67, 1.02, 1.0
    k.patch(k.rectpts(-1.47, 1.47, -.96, .97), "gravel", .012, cell=.20); k.patch(k.rectpts(-.23, .23, f, .97), "paving", .022)
    k.plinth(bw, bd, .17, x=X, z=Z); k.plinth(ww, wd, .10, x=WX, z=WZ)
    # ground floor
    sh = dict(trim=sand, shutters=green, bars=(2, 2), leaf="heart")
    with side(k, "f", X, Z, bw, bd):
        W, rest = pairwin(k, -.385, .42, .235, .42, (1, 5), sand, green); k.wall(-bw / 2, bw / 2, .12, H, plas, W + [k.door(.325, .080, .38, .80, "door", arch=.12, trim=sand, frame="#4A3A2C", step=2, lamp=False, kind="panel", glass=False)], ground=False, corners=(.016, 0)); rest()
        corner(k, -bw / 2, .18, H - .05, side=-1, h=.155); corner(k, bw / 2, .18, H - .05, side=1, h=.155); k.sign("gasthaus", .325, 1.040, .74, .012); k.walllamp(.066, .84); k.walllamp(.615, .82)
        k.pic(.690, .50, .115, .165, "menu2", .020); k.plaque(.690, .5825, .140, .190, .018, wood, surf="timber", b=.004, wob=0)   # the menu in its case
    for s in "lr":
        with side(k, s, X, Z, bw, bd): k.wall(-bd / 2, bd / 2, .12, H, plas, [k.win(-.31, .42, .22, .42, 2, **sh), k.win(.23, .42, .22, .42, 0, **sh)] if s == "l" else [], ground=False, corners=(0, .016) if s == "l" else 0, detail=None if s == "l" else .6)
    with side(k, "l", X, Z, bw, bd): [corner(k, s * bd / 2, .18, H - .05, side=s, h=.155) for s in (-1, 1)]; climber(k, -.46, 0, .34, 1.12, 11, "ivy"); worn(k, .06, .185, .46, .17, 9)
    with side(k, "b", X, Z, bw, bd):   # the yard behind the kitchen
        k.walllamp(.25, .82); climber(k, -.76, 0, .20, 1.05, 6, "rose"); k.far or [log(k, .82 - .068 * (i % 5) - .034 * (i // 5 % 2), .050 + .056 * (i // 5), .004, .085 + .028 * (i * 7 % 3), .028 + .003 * (i * 5 % 3)) for i in range(15) if (i // 5 % 2 == 0 or i % 5 < 4) and (k.near or i > 9)]
    with side(k, "b", X, Z, bw, bd), plain(k): k.wall(-bw / 2, bw / 2, .12, H, plas, [k.win(-.52, .44, .25, .38, trim=sand, bars=(2, 1)), k.win(.52, .44, .25, .38, trim=sand, bars=(2, 1)), k.door(0, .06, .33, .74, "door", trim=sand, step=1, lamp=False, glass=False, name=None, kind="board")], ground=False); [corner(k, s * bw / 2, .18, H - .05, side=s) for s in (-1, 1)]
    # the half-timbered storey leans out over the street and over the side
    x0, x1, z0, z1 = X - bw / 2 - J, X + bw / 2, Z - bd / 2, f + J; UX, UZ, uw, ud = (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0; wy, wh = H + .27, .34; b = beams(k, wood)
    k.box(uw, .012, ud, OLDWOOD, UX, H - .004, UZ, b=0, surf="planks", hide="+y", keep=True)
    if not k.far:
        for i in range(11): k.box(.044, .046, .085, wood, x0 + .06 + (uw - .12) * i / 10, H - .046, f + .012, b=0, surf="timber", hide="-z+y", keep=True)
        for i in range(8): k.box(.085, .046, .044, wood, X - bw / 2 - .012, H - .046, z0 + .08 + (ud - .16) * i / 7, b=0, surf="timber", hide="+x+y", keep=True)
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
    with plainback(k): k.gable(uw, ud, T1, rise, "roof", x=UX, z=UZ, barge=wood, over=.13, ends=.12, rafters=wood, rafter_gap=.33, pipes=[(uw / 2 - .05, -T1 + 1.0)])
    with plain(k): k.chimney(-.86, T1 + .44, UZ - .24, .68, .18, .16, pots=1)
    # the cellar wing: field stones, a round gate, a low roof
    with side(k, "f", WX, WZ, ww, wd):
        k.wall(-ww / 2, ww / 2, 0, WH, "#FFFFFF", [k.door(.01, .030, .44, .74, "#6B4B34", arch=.20, trim=sand, frame="#4A3A2C", step=1, lamp=False, glass=False, name=None, kind="board", surf="timber")], surf="stonewall", ground=False)
        k.near and [k.plaque(.01 - .160 + .064 * i, .300, .060, .505, .0075, ("#6B4B34", "#745238", "#64452F")[i * 2 % 3], b=0, surf="timber", z=-.0535, vert=True, wob=0, caps="flat") for i in range(6)]   # its boards
    with side(k, "r", WX, WZ, ww, wd), plain(k): k.wall(-wd / 2, wd / 2, 0, WH, "#FFFFFF", [k.win(0, .50, .22, .22, 6, trim=sand, bars=(3, 1))], surf="stonewall", gable=(0, WH + .60, wd / 2), ground=False); b(-wd / 2 + .06, WH + .02, wd / 2 - .06, WH + .02, .05) if not k.far else None
    with side(k, "b", WX, WZ, ww, wd), plain(k): k.wall(-ww / 2, ww / 2, 0, WH, "#FFFFFF", [k.win(0, .50, .22, .22, 6, trim=sand, bars=(3, 1))], surf="stonewall", ground=False)
    with plainback(k): k.gable(ww, wd, WH, .60, "roof", x=WX, z=WZ, barge=wood, over=.11, ends=.10, rafters=None, sag=.02, pipes=[(ww / 2 - .03, -WH + .02)])
    # yard
    barrel(k, .60, .016, .30, .070, .19); barrel(k, 1.09, .016, .30, .078, .20, .4)
    beerset(k, -.90, .665, mugs=2, cloth="#A8453C"); yardtree(k, 1.20, .60, 2.45, .58, .058, .58, 7, 50, seed=6)
    ballplant(k, -.30, f + .12, 1.0); ballplant(k, .29, f + .12, .95); aboard(k, -.36, .86, .25, "menu2", wood)
    k.anchor("queue", 0, 0, f + .52, PI); k.anchor("work", .30, 0, f + .22); k.anchor("shelf", -.90, .30, .665)
    k.seam(bw + .04, bd + .04, X, Z, gap=.19, skip=[(-.26, .26, f - .1, f + .3)]); k.seam(ww + .04, wd + .04, WX, WZ, gap=.30, skip=[(.55, 1.1, .0, .3)]); k.tufts([(-1.45, .90), (-1.44, -.40), (1.30, .74), (1.12, .74), (1.42, -.9), (-.40, .95), (.50, .96), (1.45, .95), (-1.44, .35)])
    with side(k, "l", UX, UZ, uw, ud):
        def mug(k): k.lathe([(.034, -.052), (.036, -.048), (.036, .016)], "#D09A34", 10, sz=.30); k.lathe([(.040, .010), (.043, .024), (.036, .036), (.018, .044), (0, .046)], "#F4EBD6", 10, sz=.36, cap=False); k.tube([(.034, .004, .004), (.062, .000, .004), (.062, -.034, .004), (.034, -.040, .004)], .0055, "#D09A34", 5)
    with side(k, "l", X, Z, bw, bd): bsign(k, "schild", bd / 2 - .10, 1.03, mug, .20, .20, "gasthaus", "#3E5F4C")
    k.anim("schild", "sway", "x", 1.1, .06)
    with k.level(2):   # the beer garden
        beerset(k, .62, .69, PI / 2, w=.46, mugs=2)
        for x in (-1.37, -.92, -.47): pole(k, x, .925, .98, wood, .042, y=.010)
        k.bar((-1.45, 1.000, .925), (-.39, 1.000, .925), .046, .050, wood, "timber", (0, 1, 0), .005, keep=True); k.bar((-1.45, 1.040, f + .03), (-.44, 1.040, f + .03), .030, .050, wood, "timber", (0, 1, 0), .005)
        for i in range(8 if not k.far else 3): xx = -1.40 + .97 * i / (7 if not k.far else 2); k.bar((xx, 1.075, f + .01), (xx, 1.035, .985), .026, .034, wood, "timber", (0, 1, 0), .004, wob=0, caps="flat", keep=True)
        if not k.far: [k.tube([(x + .026 * math.sin(i * 1.25), .02 + .20 * i, .925 + .026 * math.cos(i * 1.25)) for i in range(6)], .0055, "#6E6A48", 4, "bark") for x in (-1.37, -.47)]
        for i in range((34, 14, 5)[k.lod]):   # hops over the beams and down the posts
            t = k.R.random(); top = i % 3 != 0; p = (-1.42 + 1.02 * t, 1.055 + .03 * k.R.random(), f + .06 + .62 * k.R.random()) if top else ((-1.37, -.47, -1.37)[i // 3 % 3] + .01, .15 + .85 * ((i // 3 * .37) % 1), .935); d = (k.R.uniform(-1, .7), k.R.uniform(.0, .4), k.R.uniform(-.4, 1)) if top and i % 2 else (k.R.uniform(-.5, .4), -1, k.R.uniform(.1, .5)) if top else (k.R.uniform(-.5, .5), 1, k.R.uniform(.1, .6)); d = (-abs(d[0]) - .3, d[1], d[2]) if top and p[0] > -.62 else d; hang = top and not i % 2; p = (p[0], 1.05, k.R.choice((.955, .955, f + .10))) if hang else p   # nothing hangs in front of the door
            k.spray(p, d, (.24 if top else .15) * (1, 1.4, 2)[k.lod] * (.72 if hang else 1), "hop" if i % 4 else "ivy", k.R.uniform(-.4, .4) if hang else k.R.uniform(-1, 1), .3, 1, (p[0], p[1] - .12, p[2] - .06), (.6, 1), wind=(.05, .35), segs=1)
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
        for i in range(n): x = bl + .05 + (br_ - bl - .10) * i / (n - 1); k.plaque(x, by + .135, .038, .178, .010, wood if i % 2 else "#6A4A36", z=bz - .017, surf="timber", b=0, wob=0, caps=False)
        if k.lod: k.box(br_ - bl - .04, .178, .010, wood, (bl + br_) / 2, by + .046, bz - .012, surf="planks", b=0, keep=True, vert=False)
        for i in range(3): xx = bl + (br_ - bl) * (i + .5) / 3; k.flowerbox(xx, by + .215, (br_ - bl) / 3 - .07, "red", z=bz + .002)
        k.dormer(WX, WH + .16, WZ + wd / 2 - .10, .30, .24, .40, fill, "roof", 4, trim=wood)

# ---------- Sandwichladen ----------
def sandwich(k, x, y, z, s=1.0, ry=0, bread="#C08A4C"):
    """A filled roll: small ones for the counter (s = 1: .075 wide)."""
    if k.far: return
    with k.at(x, y, z, ry=ry, s=s):
        k.lathe([(.030, 0), (.037, .008), (.036, .016)], bread, 9, sx=1.15, surf="plaster", cap=False); n = 14 if k.near else 7
        sheet(k, lambda u, v: (math.sin(2 * PI * v) * (.030 + .014 * u) * 1.15, .019 + .005 * u * math.sin(16 * PI * v), math.cos(2 * PI * v) * (.030 + .014 * u)), 1, n, "#6F9A3E", "plaster", under=.7)
        k.lathe([(.037, .020), (.0375, .024)], "#A9382C", 8, sx=1.12, surf="painted", cap=False); k.lathe([(.037, .025), (.0375, .034), (.028, .046), (0, .051)], bread, 9, sx=1.15, surf="plaster", cap=False)
@smooth()
def clothroof(k, *a, **o): k.awning(*a, **o)
def bigsandwich(k, x, y, z, s=1.0):
    """The giant sandwich above the shop: bread, lettuce, cheese, tomatoes, bread with seeds, a skewer with an olive."""
    bread, crumb = "#BE8543", "#E3C48D"; N = (26, 13, 7)[k.lod]
    with k.at(x, y, z, s=s):
        k.lathe([(.128, 0), (.158, .012), (.166, .032), (.158, .050)], bread, 22, sx=1.12, surf="plaster", cap=False, rough=.012, keep=True); k.lathe([(.158, .050), (.100, .054)], crumb, 22, sx=1.12, surf="plaster", cap=False)
        ruf = lambda R, y0, am, w, ph: (lambda u, v: (math.sin(2 * PI * v) * (R + .040 * u) * 1.12, y0 + u * am * math.sin(2 * PI * v * w + ph) - .012 * u, math.cos(2 * PI * v) * (R + .040 * u)))
        sheet(k, ruf(.142, .066, .016, 9, 0), 1 if k.lod else 2, N * 2 if k.near else N, "#6C9440", "plaster", under=.72)
        if not k.far:
            for i in range(5): a = 1.2566 * i + .4; k.lathe([(.052, 0), (.055, .006), (.052, .014)], "#A83A2B", 12, math.sin(a) * .118, .068, math.cos(a) * .108, cap=False, surf="painted"); k.near and k.disc(.052, "#C4604A", math.sin(a) * .118, .082, math.cos(a) * .108, 10)
            c = [(math.sin(a) * .222 * 1.05, .088 - .030, math.cos(a) * .214) for a in (.5, .5 + PI / 2, .5 + PI, .5 + 1.5 * PI)]; m = (0, .092, 0)
            for i in range(4): p, q = c[i], c[(i + 1) % 4]; h = lerp(p, q, .5); h = (h[0], .092, h[2]); f = [m, p, h], [m, h, q]; [(k.poly([m, a_, b_], [(0, 0), (.2, 0), (.2, .2)], "#DDA63E", "plaster", (0, 1, 0)), k.poly([m, b_, a_], [(0, 0), (.2, 0), (.2, .2)], "#DDA63E", "plaster", (0, -1, 0), ao=.7)) for a_, b_ in ((p, h), (h, q))]
        sheet(k, ruf(.138, .104, .013, 8, 1.4), 1, N, "#83A84C", "plaster", under=.72)
        k.lathe([(.100, .106), (.158, .108)], crumb, 22, sx=1.12, surf="plaster", cap=False); top = [(.158, .108), (.168, .124), (.166, .146), (.142, .182), (.092, .208), (.040, .218), (0, .219)]; k.lathe(top, bread, 22, sx=1.12, surf="plaster", cap=False, rough=.012, keep=True)
        if k.near:
            for i in range(34):
                t = math.sqrt((i + .5) / 34) * .86; a = i * 2.39996; r = .160 * t; yy = .219 - .080 * t ** 3.2 - .008 * t; k.ball(.0085, "#EFE0B8", math.sin(a) * r * 1.12, yy + .001, math.cos(a) * r, sx=.55, sy=.5, sz=1.0, seg=5, surf="plaster")
        k.tube([(.01, .20, 0), (.014, .345, 0)], .0062, "#C9A46A", 5, "timber"); k.ball(.026, "#7F8A3C", .013, .305, 0, sy=1.2, seg=9, surf="painted", keep=True); k.near and k.ball(.009, "#A83A2B", .0135, .335, 0, seg=6)
def tiles(k, x0, x1, y0, y1, cols=("#4F7264", "#5A7D6E", "#46685B", "#648576"), w=.085, h=.062, z=.012):
    """Glazed wall tiles, each a little out of line; a rounded course on top."""
    if not k.near:
        with glazed(k): k._flat((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, z, mixhex(cols[0], cols[-1], .25), "painted", 0, 0, False); k.box(x1 - x0, .026, .026, cols[2], (x0 + x1) / 2, y1 - .004, .012, b=0, hide="-z", keep=not k.far)
        return
    nx, ny = max(1, round((x1 - x0) / w)), max(1, round((y1 - y0) / h)); w, h = (x1 - x0) / nx, (y1 - y0) / ny; g = .0022
    for i in range(4):   # the grout in fields, so that it bends with the wall and stays behind the tiles
        for j in range(3): k._flat(x0 + (x1 - x0) * (i + .5) / 4, y0 + (y1 - y0) * (j + .5) / 3, (x1 - x0) / 4, (y1 - y0) / 3, z - .005, "#B9B2A2", "plaster", 0, 0, False)
    with glazed(k):
        for j in range(ny):
            for i in range(nx):
                a, b = x0 + w * i, y0 + h * j; n = norm((k.R.uniform(-.05, .05), k.R.uniform(-.05, .05), 1)); u = k.R.random(); k.poly([(a + g, b + g, z), (a + w - g, b + g, z), (a + w - g, b + h - g, z), (a + g, b + h - g, z)], [(u, u), (u + w, u), (u + w, u + h), (u, u + h)], f"{cols[int(k.R.random() * len(cols))]}*{round(.84 + .30 * k.R.random(), 2)}", "painted", n)
        k.box(x1 - x0, .026, .026, cols[2], (x0 + x1) / 2, y1 - .004, .012, hide="-z", b=.007, wob=0)
def stool(k, x, z, h=.21, c="#8A6440", metal="#3F4A44"):
    k.anchor("seat", x, h, z)
    if k.far: return
    k.lathe([(.050, 0), (.054, .008), (.050, .016)], c, 11, x, h - .016, z, surf="timber", keep=True)
    for i in range(4): a = PI / 4 + i * PI / 2; k.tube([(x + math.sin(a) * .030, h - .014, z + math.cos(a) * .030), (x + math.sin(a) * .058, 0.012, z + math.cos(a) * .058)], .0052, metal, 4 if k.near else 3)
    if k.near: k.tube([(x + math.sin(PI / 4 + i * PI / 2) * .046, .085, z + math.cos(PI / 4 + i * PI / 2) * .046) for i in range(5)], .0038, metal, 3)
@smooth("varnish")
def bottle(k, x, y, z, c, h=.075, r=.013, cap="#E9E3D4"):
    if k.near:
        with k.having(finish="varnish"): k.lathe([(r * .9, 0), (r, .004), (r, h * .58), (r * .42, h * .78), (r * .38, h)], c, 8, x, y, z, cap=False)
        k.lathe([(r * .48, 0), (r * .48, h * .10)], cap, 6, x, y + h * .97, z)
def cargobike(k, x, z, ry=0, color="#3E5F56", box="#B08A58"):
    """A delivery bicycle with a wooden box in front."""
    with k.at(x, .004, z, ry=ry):
        k.block(-.30, .42, -.09, .09)
        if k.far: k.box(.24, .15, .16, box, .20, .06, 0, b=0, surf="planks", keep=True); return
        t = lambda p, r, c=color, s=5: k.tube(p, r, c, s, keep=True); [k.pic(w, 0, 2 * r, 2 * r, "wheel", zz, surf="cut", two=True) for w, r, zz in ((-.215, .125, 0), (.215, .085, .098), (.215, .085, -.098))]
        with k.having(finish="varnish"): t([(-.215, .125, 0), (-.055, .100, 0), (.070, .100, 0)], .0062); t([(-.055, .100, 0), (-.105, .285, 0)], .0068); t([(-.215, .125, 0), (-.095, .250, 0)], .0050); t([(-.095, .235, 0), (.055, .215, 0), (.070, .070, 0)], .0072); t([(.055, .215, 0), (.040, .345, 0)], .0062)
        t([(.215, .085, -.108), (.215, .085, .108)], .0062, ZINC, 4); t([(.020, .362, .10), (.040, .350, .06), (.040, .345, -.06), (.020, .362, -.10)], .0050, ZINC); k.ball(.036, "#5A3A28", -.115, .300, 0, sx=1.25, sy=.45, sz=.80, seg=8, keep=True)
        k.box(.25, .135, .165, box, .215, .105, 0, surf="planks", grid=12, b=.004, keep=True); k.box(.262, .016, .180, "#8A6440", .215, .240, 0, surf="timber", b=.005, keep=True)
        with k.at(.215, .150, .0835): k.pic(0, 0, .20, .050, have("sign:sandwichladen", "sign:sandwich"), .001)
        with k.at(.215, .150, -.0835, ry=PI): k.pic(0, 0, .20, .050, have("sign:sandwichladen", "sign:sandwich"), .001)
        if k.near: k.lathe([(.032, 0), (.032, .006)], ZINC, 10, -.055, .097, .010); k.box(.12, .006, .07, IRON, -.225, .262, 0, b=0); t([(-.215, .125, .012), (-.235, .262, .03)], .003, IRON, 3); t([(-.215, .125, -.012), (-.235, .262, -.03)], .003, IRON, 3); [k.tube([(-.055 + sg * .03, .100 - sg * .034, sg * .02), (-.055 + sg * .03, .100 - sg * .034, sg * .05)], .0055, IRON, 4) for sg in (-1, 1)]

@asset("sandwichladen", 2, 2, "shops", seed=23, colors=dict(roof="#74493B", door="#5A6F65"))
def sandwichladen(k):
    """A narrow brick house with a stepped gable, a wide serving hatch over green glazed tiles, and a giant sandwich turning on the top step.
    Level 2: striped blind, standing tables, delivery bicycle. Level 3: a glazed timber veranda with a second hatch, lamps."""
    calm(k); k.wob = min(k.wob, .006)
    brick, stone, green, greenD, creme = "#FFFFFF", "#E9DFCB", "#5A6F65", "#4B5F56", "#E9E1CF"; X, Z, bw, bd, H, rise = -.18, -.36, 1.36, .98, 1.02, .60; f = Z + bd / 2; steps = ((.70, 1.20), (.53, 1.38), (.345, 1.56), (.17, 1.72)); sb = dict(surf="ashlar", b=.007, wob=.0015)
    k.patch(k.rectpts(-.97, .97, -.95, .97), "paving"); k.plinth(bw, bd, .10, x=X, z=Z); o = dict(surf="brick", ground=False, reveal=stone)
    with side(k, "f", X, Z, bw, bd):
        def lunch(k):
            [sandwich(k, -.235 + .105 * i, .001, -.045 - .012 * (i % 2), .92 + .12 * (i % 2), .5 * i) for i in range(4)]; bottle(k, .185, 0, -.055, "#A8382C"); bottle(k, .220, 0, -.040, "#CFA23A"); bottle(k, .262, 0, -.060, "#4F6B3A", .095, .014, "#C89B3C")
        k.wall(-bw / 2, bw / 2, .10, 1.20, brick, [shopwin(k, -.21, .42, .66, .44, "shop:imbiss", (0, .06, 1, .98), .15, (1, 1), green, goods=lunch, board="#9A7048", t=.026), k.door(.425, .070, .32, .76, "door", trim=stone, trimsurf="plaster", frame=creme, step=2, lamp=False, surf="painted")], corners=(.012, .012), **o)
        k.wall(-.17, .17, 1.20, 1.72, brick, [k.win(0, 1.255, .20, .30, 5, arch=.10, trim=stone, trimsurf="plaster", bars=(2, 1), frame=creme)], corners=0, **o)
        for s in (-1, 1):
            for (w0, y0), (w1, y1) in zip(steps, steps[1:3]): a, b_ = sorted((s * .17, s * w1)); k.wall(a, b_, y0, y1, brick, corners=0, detail=.5, **o)
        # the parapet has thickness; every step carries a stone slab
        for (w0, y0), (w1, y1) in zip(((.70, 1.02),) + steps, steps): k.box(2 * min(w1, bw / 2), y1 - y0, .10, brick, 0, y0, -.0505, surf="brick", hide="+z-y+y", b=0, keep=True, wob=0)
        for i, (w, y1) in enumerate(steps):
            nx = steps[i + 1][0] if i < 3 else 0
            for s in ((-1, 1) if nx else (0,)): ln = (w - nx + .030) if nx else 2 * w + .05; k.box(ln, .034, .150, stone, s * (nx + ln / 2 - .004) if s else 0, y1 - .002, -.045, keep=True, **sb)
            if i < 3 and not k.far: [k.box(ln * .72, .018, .100, stone, s * (nx + ln / 2 - .004), y1 + .030, -.045, **sb) for s in (-1, 1)]
        if not k.far:   # a dentil course and wall anchors
            for i in range(15 if k.near else 0): k.box(.045, .034, .022, brick, -bw / 2 + .055 + (bw - .11) * i / 14, 1.140, .010, surf="brick", b=0, hide="-z")
            k.box(bw + .02, .026, .034, stone, 0, 1.174, .012, hide="-z", **sb)
            for s in (-1, 1): k.plaque(s * .43, 1.275, .012, .13, .012, IRON, rz=s * .7); k.plaque(s * .43, 1.275, .012, .13, .012, IRON, rz=-s * .7)
        tiles(k, -bw / 2 + .012, .262, .115, .385, z=.019); k.box(.80, .036, .165, "#9A7048", -.21, .392, .078, surf="planks", b=.008, keep=True, hide="-z"); [k.bar((-.21 + s * .30, .392, .125), (-.21 + s * .30, .250, .016), .026, .030, "#6E4F34", "timber", (0, 1, 0), .004, wob=0, caps=False) for s in (-1, 1)]
        k.sign("sandwichladen" if have("sign:sandwichladen", "") else "sandwich", -.10, 1.036, .82, .012); k.walllamp(.637, .80); corner(k, -bw / 2, .42, 1.13, side=-1, h=.115); corner(k, bw / 2, .94, 1.13, side=1, h=.10); k.anchor("shelf", -.21, .44, .05)
        if k.near: sandwich(k, -.42, .428, .085, 1.0, .3); sandwich(k, -.31, .428, .095, .95, 1.2); k.lathe([(.020, 0), (.026, .040), (.024, .042)], "#D8CDB8", 9, .02, .428, .085, cap=False); [k.tube([(.02 + a, .432, .085), (.02 + a * 2.2, .492, .085 + c)], .0026, c_, 3) for a, c, c_ in ((-.007, .004, "#A8382C"), (.006, -.004, "#E9E1CF"), (.001, .008, "#3E5F56"))]
        with k.level(1, 1):   # the wooden flap, held up by two irons
            with k.at(-.21, .872, .016, rx=-.10): k.box(.70, .022, .30, "#7E5A3E", 0, 0, .15, surf="planks", b=.005, keep=True, grid=12); [k.box(.036, .018, .27, "#5B4030", s * .27, -.018, .15, surf="timber", b=.003) for s in (-1, 1)]
            [k.tube([(-.21 + s * .32, .60, .006), (-.21 + s * .32, .880, .270)], .0045, IRON, 4) for s in (-1, 1)]
        with k.level(2): clothroof(k, -.225, .935, .74, .30, (green, creme), drop=.10); k.anchor("light", -.21, .80, .16); garland(k, (-.58, .845, .285), (.13, .845, .285), 8, .025, .011)
    k.anchor("work", X - .21, 0, f - .28)
    with side(k, "l", X, Z, bw, bd):
        k.wall(-bd / 2, bd / 2, .10, H, brick, [k.win(-.20, .44, .28, .40, 1, arch=.06, trim=stone, trimsurf="plaster", bars=(2, 1), frame=creme), k.win(.20, .44, .28, .40, 6, arch=.06, trim=stone, trimsurf="plaster", bars=(2, 1), frame=creme)], corners=(0, .012), **o)
        corner(k, bd / 2, .14, H - .02, side=1, h=.115)
        def emblem(k): k.lathe([(.040, -.034), (.052, -.026), (.050, -.012)], "#BE8543", 10, sz=.28, surf="plaster"); k.plaque(0, -.004, .112, .010, .012, "#6C9440", b=.002, wob=0); k.plaque(0, .007, .100, .009, .011, "#A83A2B", b=.002, wob=0); k.lathe([(.052, .014), (.050, .028), (.030, .044), (0, .048)], "#BE8543", 10, sz=.28, surf="plaster", cap=False)
        bsign(k, "schild", bd / 2 - .10, 1.00, emblem, .19, .19, "sandwichladen", "#E6DCB8"); climber(k, -.42, 0, .22, .84, 9, "ivy")
    with side(k, "r", X, Z, bw, bd):
        k.wall(-bd / 2, bd / 2, .10, H, brick, [k.win(.02, .44, .28, .40, 3, arch=.06, trim=stone, trimsurf="plaster", bars=(2, 1), frame=creme)], corners=(.012, 0), **o)
        with k.level(1, 2): corner(k, bd / 2, .14, H - .02, side=1, h=.115); k.pic(-.30, .47, .20, .28, "poster1", .0395); k.plaque(-.30, .61, .235, .315, .036, "#6B4A33", surf="timber", b=.005, wob=0)
    with side(k, "b", X, Z, bw, bd), plain(k):
        k.wall(-bw / 2, bw / 2, .10, H, brick, [k.door(.34, .06, .32, .72, greenD, trim=stone, trimsurf="plaster", step=1, lamp=False, glass=False, name=None, kind="board"), k.win(-.25, .46, .30, .36, 5, trim=stone, trimsurf="plaster", bars=(2, 1), frame=creme)], gable=(0, H + rise, bw / 2), corners=(.012, .012), **o)
    with side(k, "b", X, Z, bw, bd):   # the kitchen side: a fan pipe, a lamp, crates and a bin
        k.tube([(.02, .66, .0), (.02, .66, .055), (.02, .72, .062), (.02, 1.30, .062)], .034, ZINC, 9, "metal", keep=not k.far); k.lathe([(.056, 0), (.050, .018), (.014, .040)], ZINC, 10, .02, 1.315, .062, surf="metal"); k.near and [k.box(.088, .014, .080, IRON, .02, yy, .045, b=0, surf="metal") for yy in (.84, 1.16)]; k.walllamp(.60, .82); k.far or k.plaque(.02, .66, .13, .13, .018, "#8C9296", surf="metal", b=.004, wob=0)
        for i in range(3 if not k.far else 0): k.crate(-.56 + .012 * i, .014 + .104 * i, .10, None, .20, .14, .10, .07 * (i - 1), ("#9C7A54", "#8A6440", "#5E7A6C")[i])
        dustbin(k, -.36, .090)
    L = bd - .02; k.gable(L, bw, H, rise, "roof", x=X, z=Z - .055, ridge="z", barge="#D9CDB6", over=.10, ends=.0, rafters=None, sag=.012, pipes=[(L / 2 - .06, -H + .03),])
    with k.at(X - .34, H + .24, Z - .10): k.tube([(0, 0, 0), (0, .40, 0)], .034, ZINC, 10, keep=True); k.lathe([(.060, 0), (.012, .045)], ZINC, 10, 0, .415, 0); k.near and k.lathe([(.040, .28), (.040, .30)], ZINC, 10, cap=False); k.anchor("smoke", 0, .47, 0)
    with k.at(X, 1.752, f - .045):
        k.lathe([(.075, 0), (.060, .018), (.036, .030), (.030, .052), (.050, .060)], ZINC, 14, cap=False, keep=True)
        with k.part("sandwich", (0, .06, 0)): bigsandwich(k, 0, .060, 0, 1.12)
    k.anim("sandwich", "spin", "y", .35); k.anim("schild", "sway", "x", 1.2, .07)
    aboard(k, .46, .86, .25, "menu2", "#6B4A33"); ballplant(k, X + .425 + .29, f + .10, .92, what="leafy"); k.anchor("queue", X - .21, 0, f + .50, PI)
    k.seam(bw + .04, bd + .04, X, Z, skip=[(.05, .50, f - .1, f + .3)]); k.tufts([(-.95, .92), (-.95, -.9), (.94, -.90), (.96, .60), (.10, .95), (-.35, -.95)])
    with k.level(1, 1): k.crate(.66, .016, .12, None, ry=.2); fullcrate(k, .70, .016, -.10, "tomate", ry=-.15); fullcrate(k, .67, .118, .10, "salat", ry=.30)
    with k.level(2):
        for x, z in ((-.60, .70), (.04, .68)): table(k, x, z, .105, .40, "#A9835A", "timber", vase=False); stool(k, x - .17, z + .03, .24); stool(k, x + .16, z + .06, .24); sandwich(k, x + .03, .401, z + .02, .9, .6); glass(k, x - .045, .401, z - .01, "#B9502F", .055, .014)
        cargobike(k, -.86, .32, PI / 2 - .18, green)
    with k.level(3):
        x0, x1, z0, z1, V0, V1 = X + bw / 2, .93, -.82, .06, .80, 1.00; k.box(x1 - x0, .07, z1 - z0, "#FFFFFF", (x0 + x1) / 2, .0, (z0 + z1) / 2, surf="ashlar", keep=True); k.block(x0, x1 + .02, z0, z1 + .02); wood = green
        with k.on("+x", x1 - .02, -(z0 + z1) / 2):
            W = z1 - z0; n = 4; pw = W / n; k.wall(-W / 2, W / 2, .07, V0, wood, [shopwin(k, -W / 2 + pw * (i + .5), .36, pw - .055, .40, ("win:3", "win:7", "win:0", "win:4")[i], (0, 0, 1, 1), .045, (1, 2), creme, t=.016, front=.016, board=None) for i in range(n)], surf="painted", ground=False, corners=0, detail=.6)
            for i in range(n + 1): k.box(.040, V0 - .07, .034, wood, -W / 2 + pw * i, .07, .004, surf="painted", vert=True, b=.006, keep=not k.far, hide="-z")
            k.far or [k.plaque(-W / 2 + pw * (i + .5), .205, pw - .085, .19, .012, greenD, b=.007, wob=0) for i in range(n)]
            k.box(W + .03, .036, .050, wood, 0, V0 - .036, .004, surf="painted", b=.006, keep=True); k.box(W + .03, .026, .040, creme, 0, .334, .006, b=.005, hide="-z")
        with k.on("+z", z1 - .02, (x0 + x1) / 2):
            W = x1 - x0
            def bits(k): sandwich(k, -.07, .001, -.03, .8, .4); bottle(k, .06, 0, -.03, "#CFA23A", .065); bottle(k, .09, 0, -.035, "#A8382C", .065)
            k.wall(-W / 2, W / 2, .07, V0, wood, [shopwin(k, 0, .40, W - .10, .33, "shop:imbiss", (.55, .10, 1, .9), .08, (1, 1), creme, goods=bits, t=.018, front=.020)], surf="painted", ground=False, corners=0, detail=.6); k.poly([(-W / 2, V0, 0), (W / 2, V0, 0), (-W / 2, V1, 0)], [(0, 0), (.5, 0), (0, .3)], wood, "painted", (0, 0, 1))
            for s in (-1, 1): k.box(.040, V0 - .07, .034, wood, s * (W / 2 - .02), .07, .004, surf="painted", vert=True, b=.006, keep=not k.far, hide="-z")
            k.box(W - .02, .030, .13, "#9A7048", 0, .380, .055, surf="planks", b=.006, keep=True); clothroof(k, 0, .83, W - .02, .20, (green, creme), drop=.07, valance=.04); k.anchor("shelf", 0, .41, .05)
        with k.on("-z", -z0 - .0, -(x0 + x1) / 2), plain(k): W = x1 - x0; k.wall(-W / 2, W / 2, .07, V0, wood, [], surf="painted", ground=False, corners=0, detail=.6); k.poly([(-W / 2, V0, 0), (W / 2, V0, 0), (W / 2, V1, 0)], [(0, 0), (.5, 0), (.5, .3)], wood, "painted", (0, 0, 1))
        rf = lambda u, v: (x1 + .06 - (x1 + .06 - x0) * u, V0 - .012 + (V1 - V0 + .032) * u, z1 + .05 - (z1 - z0 + .09) * v); sheet(k, rf, 1, 1, "#7E8A88", "metal", under=.6)
        if not k.far: [k.bar(add(rf(0, i / 7), (0, .006, 0)), add(rf(1, i / 7), (0, .006, 0)), .012, .014, "#7E8A88", "metal", b=0, wob=0, caps="flat", keep=True) for i in range(8)]
        k.tube([(x1 + .068, V0 - .016, z1 + .05), (x1 + .068, V0 - .024, z0 - .04)], .014, ZINC, 6); stool(k, .60, .40, .24); stool(k, .80, .38, .24); k.anchor("light", .70, .70, .16); k.anchor("queue", .72, 0, .52, PI)
        for x, z in ((.93, .90),): lamppost(k, x, z, "#3F4A44")
        garland(k, (.93, 1.08, .90), (X + bw / 2 - .02, 1.10, f + .02), 10, .09); garland(k, (.93, 1.08, .90), (x1 + .05, .86, z1 + .04), 9, .06); planter(k, .02, .94, .34, .11, .14, flowers="red")

# ---------- Eisdiele ----------
def icecream(k, x, y, z, s=1.0, cone=True):
    """The giant cone on the roof: a rolled wafer with a crossed pattern, three balls that sink into each other, a wafer stick, a cherry."""
    waf, waf2 = "#C6924E", "#A8733A"; N = 20
    with k.at(x, y, z, s=s):
        P = [(.018, 0), (.040, .10), (.078, .24), (.106, .34), (.122, .40)]; k.lathe(P, waf, N, surf="plaster", cap=False, keep=True)
        if k.near:
            for sg in (-1, 1):
                for i in range(8): a0 = i * PI / 4; k.tube([(math.sin(a0 + sg * t * 1.5) * (r + .001), h, math.cos(a0 + sg * t * 1.5) * (r + .001)) for t, (r, h) in zip((0, .25, .6, .85, 1), P)], .0042, waf2, 3, "plaster")
        k.lathe([(.116, .385), (.136, .392), (.140, .425), (.126, .432)], waf, N, surf="plaster", cap=False)
        balls = (("#E9D3A4", 0, .470, .012, .128), ("#C9808A", -.050, .585, -.010, .108), ("#8A5B42", .056, .600, .016, .100)); [k.ball(r, c, bx, by, bz, sy=.92, seg=(20, 12, 8)[k.lod], surf="plaster", rough=.035, seed=i, keep=True) for i, (c, bx, by, bz, r) in enumerate(balls)]
        if not k.far:
            k.lathe([(.118, .428), (.142, .440), (.136, .456)], "#E9D3A4", N, surf="plaster", cap=False, rough=.09)
            with k.at(.075, .66, -.03, rz=-.38): k.lathe([(.017, 0), (.017, .19)], waf, 9, surf="plaster"); k.near and k.tube([(math.sin(t * 1.1) * .018, .19 * t / 11, math.cos(t * 1.1) * .018) for t in range(12)], .0035, "#7A4A2E", 3)
            k.ball(.032, "#9E2F33", -.045, .705, -.005, seg=10, surf="painted"); k.near and k.tube([(-.045, .73, -.005), (-.035, .765, 0), (-.012, .785, .004)], .003, "#5B6B3A", 3)
def facet(k, R, n=8, start=PI / 8):
    """Runs over the sides of an eight-sided thing: yields (index, angle of the side, corner a, corner b) with corners as (sin, cos)."""
    for i in range(n): a0 = start + (i - 1) * 2 * PI / n; yield i, a0 + PI / n, (math.sin(a0), math.cos(a0)), (math.sin(a0 + 2 * PI / n), math.cos(a0 + 2 * PI / n))
@smooth("satin")
def tent(k, x, y, z, prof, cols, per=3, valance=.06, seams=True, sides=range(8), hidden=()):
    """An eight-sided, hollow-curved roof of coloured sheet metal with standing seams and a scalloped edge. prof: [(corner radius, height)] from eave to top.
    hidden: (side, strip) where the scalloped edge would stick in another roof."""
    rows = len(prof) - 1; pt = lambda A, B, t, r: ((A[0] + (B[0] - A[0]) * t) * r, (A[1] + (B[1] - A[1]) * t) * r); sm = prof if not k.far else [prof[0], prof[len(prof) // 2], prof[-1]]; q_ = per if not k.far else 1
    with k.at(x, y, z), k.having(finish="satin"):
        for i, am, A, B in facet(k, 1):
            if i not in sides: continue
            for j in range(q_):
                c = cols[(i * per + j) % len(cols)] if not k.far else cols[i % len(cols)]; t0, t1 = j / q_, (j + 1) / q_
                def f(u, v): w = u * (len(sm) - 1); m = min(len(sm) - 2, int(w)); r, h = lerp(sm[m], sm[m + 1], w - m); p = pt(A, B, t1 + (t0 - t1) * v, r); return (p[0], h, p[1])
                sheet(k, f, len(sm) - 1, 1, c, "metal", under=0)
                if valance and not k.far and (i, j) not in hidden:
                    r, h = prof[0]; sheet(k, lambda u, v: (lambda p: (p[0], h - u * valance * (.35 + .65 * math.sin(PI * v)), p[1]))(pt(A, B, t0 + (t1 - t0) * v, r + .004)), 1, 5 if k.near else 2, c, "painted", under=.6)
                if seams and k.near: k.tube([(p[0], h + .005, p[1]) for r, h in prof for p in (pt(A, B, t0, r),)], .0058 if j else .0095, cols[1] if j else mixhex(cols[0], "#5A4038", .35), 3 if j else 4, "metal")
TIN = "#D6DADB"
def tub(k, x, y, z, c, s=1.0):
    with glazed(k, "iron", ("metal",)): k.box(.066 * s, .020, .088, TIN, x, y, z, b=0, hide="-y", surf="metal")
    k.ball(.030 * s, c, x, y + .014, z, sy=.62, sz=1.28, seg=9 if k.near else 6, surf="plaster", rough=.10, seed=x * 9)
@smooth("varnish")
def icecart(k, x, z, ry=0, body="#EDE4D2", trim="#A8606A"):
    """A push cart for ice-cream: a painted box on two spoked wheels, round lids, a striped umbrella."""
    with k.at(x, .012, z, ry=ry):
        k.block(-.22, .22, -.13, .13); k.box(.40, .20, .22, body, 0, .150, 0, b=.012, wob=0, keep=True)
        k.box(.43, .022, .25, trim, 0, .350, 0, b=.008, wob=0, keep=True)
        if k.far: k.poly([(-.15, .185, .113), (.15, .185, .113), (.15, .26, .113), (-.15, .26, .113)], k.cell("sign:eisdiele"), "#FFFFFF", "art", (0, 0, 1)); return
        k.box(.40, .018, .235, mixhex(body, "#8A6A5A", .10), 0, .330, 0, b=0, wob=0); k.box(.42, .024, .24, trim, 0, .138, 0, b=.006, wob=0)
        for s in (-1, 1):
            k.pic(-.085, .0, .22, .22, "wheel", s * .135, surf="cut", two=True); k.tube([(.150, .15, s * .09), (.158, .0, s * .10)], .009, trim, 6, "metal")
        with k.on("+z", .112, 0): k.pic(0, .185, .30, .075, "sign:eisdiele", .003); k.near and [k.plaque(0, yy, .33, .008, .006, trim, wob=0, b=0) for yy in (.176, .268)]
        with k.on("-z", .112, 0): k.pic(0, .185, .30, .075, "sign:eisdiele", .003)
        for xx in (-.115, 0, .115): k.lathe([(.043, 0), (.044, .006), (.026, .020), (0, .026)], TIN, 12, xx, .372, .02, cap=False); k.ball(.007, trim, xx, .402, .02, seg=6)
        k.tube([(.20, .33, -.09), (.29, .37, -.09), (.29, .37, .09), (.20, .33, .09)], .0075, TIN, 6, keep=True); k.near and [k.lathe([(.013, 0), (.017, .070)], "#C6924E", 7, -.165, .372, -.06 + .035 * i, cap=False, surf="plaster") for i in range(3)]

@asset("eisdiele", 2, 2, "shops", seed=31, colors=dict(door="#8C4F59"))
def eisdiele(k):
    """An ice-cream pavilion like in an old spa garden: eight-sided, with a hollow-curved roof of striped sheet metal, a curved shop front with
    a counter, and a giant cone on top. Level 2: a terrace with tables and parasol. Level 3: a glazed lantern storey lifts the cone."""
    calm(k)
    creme, rose, roseD, mint, wood = "#F3ECDD", "#B26C74", "#8C4F59", "#9DB5A6", "#A98458"; vanilla = "#F0DFB8"; X, Z, R, H = -.20, -.34, .66, 1.08; ap = R * math.cos(PI / 8); s8 = 2 * R * math.sin(PI / 8); PW, pf = 1.10, .44; pb = Z + .10; k.dirt = .28; k.moss = .5; k.wob = min(k.wob, .004)
    k.patch(k.rectpts(-.97, .97, -.95, .97), "paving"); k.lathe([(R + .030, 0), (R + .030, .10), (R + .004, .118)], "#FFFFFF", octa(k), X, 0, Z, surf="stonewall", smooth=False, start=PI / 8, cap=False, keep=True); k.block(X - .56, X + .56, Z - .56, Z + .56)
    # the eight walls: white boards, tall round-headed windows; the front three are covered by the shop front
    for i, a in enumerate([j * PI / 4 for j in range(8)]):
        if i in (0,): continue
        with k.at(X, 0, Z, ry=a), k.at(0, 0, ap):
            vis = i in (2, 6, 3, 5); hol = [k.win(0, .40, .27, .50, "win:%d" % (0, 0, 3, 7, 0, 5, 0, 0)[i], arch=.12, frame=creme, bars=(2, 2), sill=None)] if vis else [k.door(0, .10, .30, .74, roseD, frame=creme, step=1, lamp=False, glass=False, name=None, kind="board")] if i == 4 else []
            k.wall(-s8 / 2, s8 / 2, .10, H, vanilla, hol, surf="painted", ground=False, corners=0, detail=.5)
            if k.near: [k.plaque(xx, (.40 + H - .09) / 2 if vis else (H + .02) / 2, .016, H - .49 if vis else H - .16, .010, creme, z=0, b=0, wob=0, slim=True) for xx in ((-.175, .175) if vis else (-.2, -.1, 0, .1, .2) if i != 4 else (-.2, .2))]
            if vis: k.plaque(0, .235, s8 - .12, .18, .012, mint, wob=0, b=.007); k.box(s8 - .02, .022, .040, creme, 0, .368, .012, hide="-z", b=.005)
            k.far or k.box(s8 + .01, .040, .026, rose, 0, H - .075, .010, hide="-z", b=.005)
    for i, am, A, B in facet(k, 1):
        if not k.far and i not in (0,): k.bar((X + A[0] * (R + .004), .10, Z + A[1] * (R + .004)), (X + A[0] * (R + .004), H - .02, Z + A[1] * (R + .004)), .050, .050, creme, "painted", (A[0], 0, A[1]), .008, wob=0, caps=False, keep=True)
    # the shop front with its curved head
    x0, x1 = X - PW / 2, X + PW / 2; k.plinth(PW, pf - pb, .10, x=X, z=(pf + pb) / 2); CH = .29; top = lambda x: H + .02 + CH * max(0, 1 - (abs(x) / (PW / 2 - .10)) ** 2.4)
    with k.on("+z", pf, X):
        def tubs(k):
            for i, c in enumerate(("#E9D3A4", "#8A5B42", "#C9808A", "#A9BE8E", "#D9A05A", "#C4B4C8")): tub(k, -.205 + .082 * i, .012, -.060, c); k.near and k.tube([(-.205 + .082 * i + .015, .035, -.08), (-.205 + .082 * i + .022, .075, -.045)], .0028, "#E8E4DA", 3)
        k.wall(-PW / 2, PW / 2, .10, H, vanilla, [shopwin(k, -.185, .42, .52, .42, "shop:eis", (0, .16, 1, .98), .16, (1, 1), roseD, goods=tubs, t=.024), k.door(.345, .070, .30, .76, "door", trim=creme, trimsurf="painted", frame=creme, step=2, lamp=False, surf="painted")], ground=False, corners=(.014, .014))
        n = (16, 8, 4)[k.lod]; xs = [-PW / 2 + .10 + (PW - .20) * i / n for i in range(n + 1)]
        for a, b in zip(xs, xs[1:]): k.poly([(a, H, 0), (b, H, 0), (b, top(b), 0), (a, top(a), 0)], [(a, H), (b, H), (b, top(b)), (a, top(a))], vanilla, "plaster", (0, 0, 1))
        if not k.far: k.tube([(x, top(x) + .012, .008) for x in xs], .020, rose, 7, "painted", keep=True); [k.plaque(s * (PW / 2 - .035), (H + .10) / 2, .070, H - .10, .028, creme, b=.007, wob=0) for s in (-1, 1)]; [k.ball(.034, GOLD, s * (PW / 2 - .055), H + .062, .0, seg=10, surf="painted") for s in (-1, 1)]
        k.box(PW + .05, .046, .070, rose, 0, H - .020, .016, hide="-z", b=.010, wob=0, keep=True); k.sign("eisdiele", 0, H + .122, .60, .012)
        # the counter: rose and cream boards, a stone slab
        for j in range(7): k.plaque(-.185 - .261 + .087 * j, .245, .083, .26, .026, (rose, creme)[j % 2], b=.006, wob=0) if not k.far else None
        k.far and k._flat(-.185, .245, .61, .26, .02, mixhex(rose, creme, .45), "painted", 0, 0, False); k.box(.655, .030, .170, "#F4EEE2", -.185, .392, .070, surf="ashlar", b=.010, keep=True, hide="-z")
        with glazed(k, "iron", ("metal",)): k.near and k.lathe([(.026, 0), (.030, .055), (.028, .055)], TIN, 9, .098, .422, .095, cap=False, surf="metal")
        if k.near: [k.lathe([(.006, 0), (.016, .055)], "#C6924E", 6, .098 + dx, .455, .095 + dz, cap=False, surf="plaster") for dx, dz in ((-.012, 0), (.012, .006), (0, -.012))]; cup(k, .030, .422, .09, "#D9E0D8", 1.1, "#C9808A")
        basket(k, -.185, .905, .61, .24, .13, (rose, creme), 7, .036)
        k.anchor("shelf", -.185, .44, .06)
    for s in (-1, 1):   # the cheeks of the shop front and its lead roof
        with k.on("+x" if s > 0 else "-x", X * s + PW / 2, -(pf + pb) / 2 * s): d = pf - pb; k.wall(-d / 2, d / 2, .10, H, vanilla, [k.win(.07, .42, .25, .47, 7, arch=.125, frame=creme, trim=rose, trimsurf="painted", bars=(2, 2), box="mix")] if s < 0 else [], ground=False, corners=(.014, 0) if s > 0 else (0, .014), detail=.5); s > 0 and (k.pic(-.03, .46, .21, .28, "menu:eis", .018), k.plaque(-.03, .60, .235, .305, .016, roseD, b=.005, wob=0), k.walllamp(-.23, .72)); k.plaque(-.02 * s, .24, d - .14, .17, .012, mint, b=.007, wob=0)
    ns = (12, 6, 3)[k.lod]; hd = lambda v: top(PW / 2 - PW * v) + .004 if abs(PW / 2 - PW * v) < PW / 2 - .10 else H + .012; sheet(k, lambda u, v: (X + PW / 2 - PW * v, hd(v), pf - .004 - (pf - pb - .02) * u), 1, ns, "#A3B9AC", "metal", under=0)
    for j in range(0 if k.lod else 4): k.tube([(X + PW / 2 - PW * i / 12, hd(i / 12) + .006, pf - .10 - .115 * j) for i in range(13)], .0085, "#93AA9D", 3, "metal")
    k.anchor("work", X - .185, 0, pf - .30); k.anchor("queue", X - .185, 0, pf + .46, PI)
    IN = ((0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (7, 1), (7, 2)); E = [(R + .115, 0), (R + .02, .055), (.50, .150), (.34, .275), (.205, .420), (.115, .560)]
    k.lathe([(R - .01, -.03), (R + .110, -.004)], creme, octa(k), X, H + .015, Z, smooth=False, start=PI / 8, cap=False)
    with k.level(1, 2):
        tent(k, X, H + .02, Z, E, (rose, creme), hidden=IN); k.lathe([(.125, 0), (.135, .020), (.110, .045), (.070, .060), (.040, .095)], LEAD, 16, X, H + .565, Z, cap=False, surf="metal", keep=True)
        with k.part("eis", (X, H + .65, Z)): icecream(k, X, H + .625, Z, .98)
    with k.level(3):
        tent(k, X, H + .02, Z, [(R + .115, 0), (R + .02, .055), (.52, .135), (.435, .205)], (rose, creme), hidden=IN); y = H + .20; r2 = .41; a2 = r2 * math.cos(PI / 8); w2 = 2 * r2 * math.sin(PI / 8); h2 = .40
        for i in range(8):
            with k.at(X, y, Z, ry=i * PI / 4), k.at(0, 0, a2):
                k.wall(-w2 / 2, w2 / 2, 0, h2, vanilla, [k.win(0, .085, .20, .25, "win:%d" % (0, 3, 7, 5, 0, 4, 3, 7)[i], arch=.10 if k.near else 0, frame=creme, bars=(1, 1), sill=None, depth=.035)], surf="plaster", ground=False, corners=0, detail=.6); k.far or k.box(w2 + .008, .030, .026, rose, 0, .040, .008, hide="-z", b=.005)
        for i, am, A, B in facet(k, 1): k.far or k.bar((X + A[0] * r2, y, Z + A[1] * r2), (X + A[0] * r2, y + h2, Z + A[1] * r2), .034, .034, creme, "painted", (A[0], 0, A[1]), .006, wob=0, caps=False, keep=True)
        k.lathe([(r2 - .01, -.02), (r2 + .085, 0)], creme, octa(k), X, y + h2 + .005, Z, smooth=False, start=PI / 8, cap=False); tent(k, X, y + h2 + .01, Z, [(r2 + .090, 0), (r2 + .01, .045), (.30, .125), (.19, .235), (.115, .350)], (rose, creme), valance=.045)
        k.lathe([(.125, 0), (.135, .020), (.110, .045), (.070, .060), (.040, .095)], LEAD, 16, X, y + h2 + .355, Z, cap=False, surf="metal", keep=True)
        with k.part("eis2", (X, y + h2 + .44, Z)): icecream(k, X, y + h2 + .430, Z, .98)
        for i in range(8): a = PI / 8 + i * PI / 4; bulb(k, X + math.sin(a) * (R + .10), H - .070, Z + math.cos(a) * (R + .10), .020) if i not in (0, 7) else None
    k.anim("eis", "spin", "y", .3); k.anim("eis2", "spin", "y", .3)
    icecart(k, .66, .34, -.35); parasol(k, .80, .16, .92, .27, (rose, creme), tilt=-.06)
    ballplant(k, X + PW / 2 + .06, pf + .10, .9, pot="#B9AF9C"); ballplant(k, X - PW / 2 - .01, pf + .13, .9, pot="#B9AF9C"); k.tufts([(-.95, .92), (-.95, -.9), (.94, -.90), (.95, .62), (.30, .95), (-.60, -.95)]); k.seam(1.30, 1.30, X, Z, skip=[(-1, .5, .0, .6)])
    with k.level(1, 1): k.bench(.62, -.52, -PI / 2, .56, "#A98458")
    with k.level(2):
        for x, z, r in ((-.73, .78, .4), (.42, .85, 2.2)): table(k, x, z, .112, top="#EFE9DC", surf="painted", ry=r, legs="#7F8F86"); chair(k, x + .17, z + .03, -1.6, "#9A6E4C", "#E4DCCB"); chair(k, x - .165, z + .05, 1.75, "#9A6E4C", "#E4DCCB"); [glass(k, x + dx, .285, z + dz, c, .046, .016, "#F2E8D4") for dx, dz, c in ((.04, .02, "#C9808A"), (-.045, -.01, "#D9A05A"))]
        parasol(k, -.76, .72, 1.09, .255, (mint, creme), tilt=.04); planter(k, .70, -.36, .44, .12, .15, PI / 2, flowers="mix"); planter(k, .70, -.80, .30, .12, .15, PI / 2); k.bench(.90, -.52, -PI / 2, .50, "#A98458")
    with k.level(3):
        for x, z in ((.92, .92), (-.92, .92)): lamppost(k, x, z, "#EFE6D4"); garland(k, (x, 1.08, z), (X + (PW / 2 - .02) * (1 if x > 0 else -1), H + .02, pf + .03), 9, .07)
        garland(k, (-.92, 1.08, .92), (.92, 1.08, .92), 18, .12); planter(k, -.11, .945, .30, .11, .14, flowers="red")

# ---------- Friseur ----------
def scissors(k, s=1.0, metal=GOLD):
    """Big open shears seen from the front (x, y): two blades, two rings. The pin is at the origin."""
    with k.at(s=s):
        for sg in (-1, 1):
            with k.at(0, 0, sg * .006, rz=sg * .24):
                k.poly([(-.016, -.015, .004), (.016, -.015, .004), (.010, -.13, .004), (sg * .012, -.215, .004), (-.012, -.13, .004)], [(0, 0), (.03, 0), (.03, .1), (.02, .2), (0, .1)], "#C9CDD0", "metal", (0, 0, 1)); k.poly([(-.016, -.015, -.004), (.016, -.015, -.004), (.010, -.13, -.004), (sg * .012, -.215, -.004), (-.012, -.13, -.004)][::-1], [(0, 0), (.03, 0), (.03, .1), (.02, .2), (0, .1)], "#C9CDD0", "metal", (0, 0, -1))
                k.bar((0, -.02, 0), (sg * .010, .095, 0), .026, .016, metal, "painted", b=.004, wob=0, keep=True); N = 11 if k.near else 6; k.tube([(sg * .030 + math.sin(2 * PI * i / N) * .040, .145 + math.cos(2 * PI * i / N) * .052, 0) for i in range(N)], .0115, metal, 6 if k.near else 4, "painted", closed=True, keep=True)
        k.ball(.017, metal, 0, 0, .008, sz=.7, seg=8)
@smooth("satin")
def wighead(k, x, y, z, skin="#DDC4A4", hair="#6E432E"):
    """A wooden head on a foot that wears a bobbed wig."""
    k.lathe([(.026, 0), (.026, .006), (.009, .012), (.009, .028), (.017, .040), (.013, .058)], skin, 10, x, y, z, cap=False); k.ball(.027, skin, x, y + .078, z, sy=1.25, sz=1.10, seg=10); k.ball(.0045, skin, x, y + .074, z + .031, seg=5)
    k.ball(.0325, hair, x, y + .088, z - .006, sx=1.04, sy=1.08, sz=1.04, seg=11, half=True); k.ball(.031, hair, x, y + .074, z - .017, sx=1.10, sy=1.22, sz=.78, seg=10); [k.ball(.013, hair, x + s * .028, y + .070, z + .004, sy=1.9, sz=1.1, seg=7) for s in (-1, 1)]
def towels(k, a, b, cols, w=.115, L=.20):
    """A clothes line with towels: every one hangs a little differently."""
    P = lambda t: add(lerp(a, b, t), (0, -.045 * 4 * t * (1 - t), 0)); k.tube([P(i / 8) for i in range(9)], .0028, "#C9BFA8", 3); n = len(cols); d = norm(sub(b, a)); nn = norm((-d[2], 0, d[0])); D = math.dist(a, b)
    if k.far: return
    with glazed(k, "dull"):
        for i, c in enumerate(cols):
            t0 = (i + .5) / n; ln = L * k.R.uniform(.86, 1.08); ph = k.R.uniform(0, 6); ww = w * k.R.uniform(.9, 1.08) / D
            def f(u, v): p = P(t0 + (v - .5) * ww * (1 - .06 * u)); q = .010 * math.sin(v * 7 + ph) * u + .012 * u * u; return (p[0] + nn[0] * q, p[1] + .003 - ln * u, p[2] + nn[2] * q)
            sheet(k, f, 3 if k.near else 1, 5 if k.near else 1, c, under=.85); k.near and [k.box(.006, .020, .008, "#A8804E", *add(P(t0 + s * ww * .40), (0, -.010, 0)), b=0, surf="timber") for s in (-1, 1)]
@smooth("varnish")
def barberpole(k, x, y, z, h=.40, r=.040, name="stab"):
    """A turning pole with slanted stripes under a glass-like shine, between two caps."""
    k.lathe([(r * .7, -.055), (r * 1.25, -.040), (r * 1.35, -.012), (r * 1.18, 0)], ZINC, 14, x, y, z, surf="metal"); k.lathe([(r * 1.18, h), (r * 1.35, h + .012), (r * 1.25, h + .040), (r * .8, h + .065), (r * .3, h + .080), (0, h + .082)], ZINC, 14, x, y, z, cap=False, surf="metal"); cols = ("#A83A35", "#EFE9DC", "#3F5E86", "#EFE9DC")
    for yy in (-.03, h + .025): k.box(.026, .020, z, IRON, x, y + yy - .01, z / 2, b=0)
    with k.part(name, (x, y, z)), k.having(finish="varnish"):
        if k.far: [k.box(r * 1.8, h / 3, r * 1.8, cols[i], x, y + h / 3 * i, z, b=0, hide="-y+y", keep=True) for i in range(3)]; return
        nu, nv = (18, 3) if k.near else (6, 2)
        for i, c in enumerate(cols): f = lambda u, v: (lambda a: (x + math.sin(a) * r, y + h * u, z + math.cos(a) * r))(2 * PI * (i / 4 + v / 4 + u * 1.15)); sheet(k, lambda u, v: f(u, v), nu, nv, c, under=0)
    k.anim(name, "spin", "y", 1.6)

@asset("friseur", 2, 2, "shops", seed=37, colors=dict(roof="#5F6468", door="#5A6E70"))
def friseur(k):
    """A narrow town house: a wooden shop front with a deep window, a flat above with flower boxes, a slate mansard with two dormers, golden
    shears on an iron arm and a turning striped pole."""
    calm(k)
    wall, creme, teal, tealD = "#E2D3B4", "#EFE8D8", "#64787A", "#4C5F62"; X, Z, bw, bd, H, U = -.14, -.32, 1.36, 1.04, 1.16, .84; f = Z + bd / 2; Y = H + U; plr = dict(trimsurf="plaster")
    k.patch(k.rectpts(-.97, .97, -.95, .97), "paving"); k.plinth(bw, bd, .13, x=X, z=Z)
    with side(k, "f", X, Z, bw, bd):
        def goods(k):
            for i, (c, h) in enumerate((("#7FA0A4", .095), ("#C9A04A", .080), ("#A8606A", .100), ("#6F8A5A", .075))): bottle(k, -.30 + .048 * i, 0, -.05 - .012 * (i % 2), c, h, .016, "#EFE9DC")
            k.lathe([(.040, 0), (.050, .05), (.052, .056), (.046, .056)], "#8C8578", 10, .27, 0, -.055, cap=False, surf="ashlar"); k.plant("fern", .27, .05, -.055, .17, .15, n=4); k.near and wighead(k, .02, 0, -.055)
        k.wall(-bw / 2, bw / 2, .10, H, wall, [shopwin(k, -.215, .36, .74, .54, "shop:friseur", (.05, .06, .98, .98), .15, (3, 2), teal, goods=goods), k.door(.440, .075, .32, .80, "door", frame=creme, step=2, lamp=False, surf="painted")], ground=False, corners=(.014, .014))
        # the wooden front: pilasters, panels under the window, a cornice with small teeth, the name board
        for x, w in ((-.635, .070), (.215, .082), (.645, .058)):
            k.plaque(x, .60, w, .74, .030, teal, wob=0, b=.007); k.plaque(x, .185, w + .014, .11, .042, tealD, wob=0, b=.007); k.box(w + .018, .034, .050, teal, x, .922, .020, hide="-z", b=.007, wob=0); k.near and [k.plaque(x + q * w * .20, .60, w * .16, .58, .036, tealD, b=.003, wob=0) for q in (-1, 1)]
        k.plaque(-.215, .245, .76, .170, .016, tealD, wob=0); k.far or [k.plaque(-.215 + .245 * q, .245, .205, .110, .026, teal, b=.009, wob=0) for q in (-1, 0, 1)]; k.box(.80, .030, .080, teal, -.215, .328, .028, hide="-z", b=.007, wob=0, keep=True)
        k.box(bw + .01, .182, .036, teal, 0, .948, .016, hide="-z", b=.006, wob=0, keep=True); k.box(bw + .07, .034, .100, teal, 0, 1.128, .046, hide="-z", b=.009, wob=0, keep=True); k.near and [k.box(.030, .024, .030, tealD, -bw / 2 + .03 + .0685 * i, 1.105, .046, hide="-z+y", b=0) for i in range(20)]
        k.sign("friseur", -.05, 1.037, .62, .038); barberpole(k, .215, .43, .082, .38, .038); k.anchor("shelf", -.215, .38, .03)
    with side(k, "f", X, Z, bw, bd):
        k.wall(-bw / 2, bw / 2, H, Y, wall, [k.win(x, H + .25, .28, .43, l, trim=creme, shutters=teal, box=b_, bars=(2, 2), **plr) for x, l, b_ in ((-.36, 4, "red"), (.28, 7, "mix"))], ground=False, corners=(.014, .014)); [corner(k, s * bw / 2, H + .05, Y - .06, side=s, h=.15) for s in (-1, 1)]; k.box(bw + .06, .060, .060, creme, 0, Y - .055, .024, hide="-z", surf="plaster", b=.010, keep=True)
        # the shears hang between the windows
        with k.at(-.04, H + .60, 0):
            k.plaque(0, 0, .040, .16, .010, IRON); k.tube([(0, .04, 0), (0, .05, .16), (0, .04, .34)], .0080, IRON, 6, keep=not k.far); k.tube([(0, -.05, .006), (0, -.02, .09), (0, .035, .17)], .0060, IRON, 5); k.ball(.014, GOLD, 0, .04, .345, seg=8)
            with k.part("schere", (0, .04, .22)):
                k.far or [k.tube([(0, .04, .22 + q * .045), (0, -.028, .22 + q * .045)], .0032, IRON, 4) for q in (-1, 1)]
                with k.at(0, -.165, .22, ry=.72): scissors(k, .95)
        k.anim("schere", "sway", "x", 1.1, .08); k.anchor("light", -.36, .86, .20)
    for s in "lr":
        with side(k, s, X, Z, bw, bd):
            q = 1 if s == "r" else -1; k.wall(-bd / 2, bd / 2, .10, Y, wall, [k.win(-.24, .46, .27, .42, 1, trim=creme, bars=(2, 2), **plr), k.win(.22, .46, .27, .42, 6, trim=creme, bars=(2, 2), **plr) if s == "r" else None, k.win(.22, H + .25, .25, .40, 5, trim=creme, shutters=teal, bars=(2, 2), **plr), k.win(-.24, H + .25, .25, .40, 0, trim=creme, shutters=teal, bars=(2, 2), **plr)], ground=False, corners=(.014, .014)); [corner(k, z * bd / 2, .14, Y - .06, side=z, h=.15) for z in (-1, 1)]; k.box(bd + .02, .040, .036, creme, 0, H - .010, .012, hide="-z", surf="plaster", b=.008); k.box(bd + .06, .060, .060, creme, 0, Y - .055, .024, hide="-z", surf="plaster", b=.010)
            if s == "l": climber(k, .10, 0, .42, 1.55, 17, "ivy", size=.30)
            else: worn(k, -.13, .145, .30, .17, 7, "#D8C9A8"); climber(k, -.45, 0, .24, 1.30, 11, "rose", size=.25)
    with side(k, "b", X, Z, bw, bd), plain(k): k.wall(-bw / 2, bw / 2, .10, Y, wall, [k.door(-.36, .06, .32, .72, tealD, trim=creme, step=1, lamp=False, glass=False, name=None, kind="board", **plr), k.win(.28, .46, .30, .40, 1, trim=creme, bars=(2, 1), **plr), k.win(-.33, H + .26, .26, .40, 4, trim=creme, bars=(2, 1), **plr), k.win(.33, H + .26, .26, .40, 5, trim=creme, bars=(2, 1), **plr)], ground=False); [corner(k, z * bw / 2, .14, Y - .06, side=z) for z in (-1, 1)]; k.box(bw, .040, .034, creme, 0, H - .010, .012, hide="-z", surf="plaster")
    with side(k, "b", X, Z, bw, bd):   # the yard side: a lamp, a bin, a rain pipe, a vine
        k.walllamp(-.10, .84); climber(k, .02, 0, .30, 1.72, 13, "ivy", size=.27); dustbin(k, .52, .080); k.tube([(bw / 2 - .16, Y - .02, .030), (bw / 2 - .16, .06, .030), (bw / 2 - .16, .03, .062)], .017, ZINC, 7, "metal"); k.near and [k.box(.050, .012, .040, ZINC, bw / 2 - .16, yy, .022, b=0, surf="metal") for yy in (.45, 1.05, 1.62)]
    # the mansard: steep slate sides, a flat cap, a moulding between them
    ox, oz, ix, iz, mh = bw / 2 + .085, bd / 2 + .085, bw / 2 - .115, bd / 2 - .115, .56; q = dict(surf="shingle", hidden_under=True, edge=False); A, B, C, D = (-ox, 0, oz), (ox, 0, oz), (ox, 0, -oz), (-ox, 0, -oz); a, b, c, d = (-ix, mh, iz), (ix, mh, iz), (ix, mh, -iz), (-ix, mh, -iz)
    with k.at(X, Y + .010, Z):
        for P in ((A, B, b, a), (B, C, c, b), (C, D, d, c), (D, A, a, d)): k.slope(*P, "roof", .024, **q)
        k.poly([D, C, B, A], [(p[0], p[2]) for p in (D, C, B, A)], OLDWOOD, "planks"); [k.ridgetiles(add(p, (0, .018, 0)), add(q_, (0, .018, 0)), LEAD, .020, "metal") for p, q_ in ((A, a), (B, b), (C, c), (D, d))]
        if not k.far: [k.gutter(-w, w, .016, e + .012) if ang == 0 else None for ang, w, e in ((0, ox, oz),)]; 
        k.box(2 * ix + .05, .040, 2 * iz + .05, creme, 0, mh - .012, 0, b=.010, surf="plaster", keep=True)
    with k.having(near=False): k.hip(2 * ix, 2 * iz, Y + mh + .034, .20, "roof", ridge=.50, x=X, z=Z, surf="shingle", over=.045, gutter=False, fascia=None)
    k.chimney(X + .40, Y + mh + .02, Z - .20, .46, .16, pots=2)
    for x, l in ((-.32, 3), (.32, 6)): k.dormer(X + x, Y + .060, f + .078, .34, .32, .36, creme, "roof", l, trim=creme, rise=.17)
    ballplant(k, X + .77, f + .10, .92, stem=.20, pot="#B9AF9C"); k.bench(X - .30, f + .34, 0, .56, "#8A6440"); aboard(k, X + .20, .74, .2, "menu:friseur", "#6B4A33"); k.anchor("work", X - .10, 0, f - .35); k.anchor("queue", X + .44, 0, f + .58, PI)
    pole(k, .925, -.875, 1.02, "#6E5139", .030, y=.010); towels(k, (X + bw / 2 + .02, .99, .06), (.925, .985, -.875), ("#E9E3D4", "#64868C", "#E9E3D4", "#B9707A", "#E9E3D4"))   # every barber has towels to dry
    planter(k, .72, -.50, .44, .12, .15, PI / 2, flowers="mix"); bike(k, -.915, .02, PI / 2, "#7A4A42", .10, ())
    k.seam(bw + .04, bd + .04, X, Z, skip=[(.05, .55, f - .1, f + .3)]); k.tufts([(-.95, .92), (-.95, -.9), (.94, -.90), (.96, .30), (.10, .95), (.70, .94)])

# ---------- Wochenmarkt ----------
def pole(k, x, z, h, color, w=.03, y=0): k.box(w, h, w, color, x, y, z, surf="timber", vert=True, b=.006, keep=True, hide="-y+y" if k.far else "-y")
@smooth()
def cloth(k, x0, x1, zb, yb, zf, yf, cols, n=8, sag=.035, val=.055, side_=True):
    """A stall roof of striped cloth from the back beam (zb, yb) down to the front beam (zf, yf); it sags between them."""
    sw = (x1 - x0) / n; rows = (4, 2, 1)[k.lod]
    for i in range(n):
        a, c = x0 + sw * i, cols[i % len(cols)]; g = lambda u, v: (a + sw * v, yf + (yb - yf) * u - sag * math.sin(PI * u) * (.7 + .3 * math.sin(PI * (a + sw * v - x0) / (x1 - x0))), zf + (zb - zf) * u)
        sheet(k, lambda u, v: g(u, 1 - v), rows, 1, c, under=.6)
        if not k.far: sheet(k, lambda u, v: (lambda p: (p[0], p[1] - u * val * (.55 + .45 * math.sin(PI * v)), p[2] + .004))(g(0, v)), 1, 4 if k.near else 1, c, under=.62)
FRUIT = dict(apfel=(.0200, ("#A63A2E", "#B24A30", "#C4963A", "#9A2F2A", "#98A24A", "#A63A2E"), .92, "painted"), tomate=(.0185, ("#B0392B", "#A83226", "#BE4A30"), .82, "painted"), orange=(.0200, ("#D08A35", "#C97C2B", "#D9963F"), .96, "plaster"), kartoffel=(.0170, ("#B08E5E", "#A07E50", "#BC9C6C", "#94744A"), .80, "plaster"))
def fruit(k, x, y, z, r, c, sx=1.0, sy=.92, ry=0.0, n=6, surf="painted"):
    """The part of a round fruit that shows in a full crate: 18 triangles with soft shading."""
    with k.at(x, y, z, ry=ry):
        q = lambda e, a: (math.cos(e) * math.sin(a), math.sin(e), math.cos(e) * math.cos(a)); E = (-.15, .72, PI / 2); o = k.R.random() * 5
        for i in range(n):
            a, b = 2 * PI * i / n, 2 * PI * (i + 1) / n
            for e0, e1 in zip(E, E[1:]): d = [q(e0, a), q(e0, b), q(e1, b)] + ([q(e1, a)] if e1 < 1.5 else []); k.poly([(p[0] * r * sx, p[1] * r * sy, p[2] * r) for p in d], [(o + p[0] * r / .6, o + p[2] * r / .6) for p in d], c, surf, d)
def leafbowl(k, x, y, z, r, ry=0, heart="#9FB56E"):
    """A head of lettuce: a bowl of drawn leaves around a pale heart."""
    c = k.cell("cabbage", .04, .02, .96, .68); m = (sum(p[0] for p in c) / 4, sum(p[1] for p in c) / 4); co, si = math.cos(ry), math.sin(ry); q = [(x + (a * co + b * si) * r * 1.35, y + r * .55, z + (b * co - a * si) * r * 1.35) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    for i in range(4): j = (i + 1) % 4; k.poly([q[i], q[j], (x, y, z)], [c[i], c[j], m], "#FFFFFF", "leaf", [(0, 1, .2)] * 3, ao=[1, 1, .55])
    fruit(k, x, y + r * .16, z, r * .62, heart, sy=.95, ry=ry, surf="plaster")
def heaped(k, fill, w, d, y, high=.028):
    """Fruit and vegetables lying close together: near by every piece is modelled (only the half one can see), further away they are drawn."""
    if not k.near: k.heap(fill, w, d, y, high); return
    X, Z = w / 2, d / 2; R = k.R; k.poly([(-X, y, Z), (X, y, Z), (X, y, -Z), (-X, y, -Z)], [(0, 0), (w, 0), (w, d), (0, d)], "#4A3524" if fill != "salat" else "#4E6035", "plaster", (0, 1, 0), ao=.55)
    if fill == "karotte":
        n = max(4, round(w / .022))
        for j in (0, 1):
            for i in range(n - j): x = (i + .5 + j * .5) / n * w - X; a = R.uniform(-.007, .007); yy = y + .006 + .017 * j; k.tube([(x + a, yy + .004, -d * .34), (x, yy + .007, -d * .02), (x - a, yy + .001, d * R.uniform(.34, .47))], [.0118, .0108, .0028], ("#CC7430", "#C2692A", "#D58038")[(i + j) % 3], 5, "plaster")
        for i in range(max(3, n // 2)): k.plant("leafy", -X + w * (i + .5) / max(3, n // 2), y + .012, -d * .40, .075, .062, n=1, lean=-.3)
        return
    if fill == "salat":
        nx, nz = max(2, round(w / .070)), max(1, round(d / .072))
        for i in range(nx):
            for j in range(nz): leafbowl(k, (i + .5) / nx * w - X + R.uniform(-.005, .005), y + .010 + R.uniform(0, .006), (j + .5) / nz * d - Z, .034 * R.uniform(.92, 1.10), R.uniform(0, 6))
        return
    r, cols, sy, surf = FRUIT[fill]
    with glazed(k, "satin"):
        for lay in (0, 1):
            nx, nz = max(1, round(w / (r * 2.02)) - lay), max(1, round(d / (r * 1.95)) - lay); px, pz = w / max(1, round(w / (r * 2.02))), d / max(1, round(d / (r * 1.95)))
            for i in range(nx):
                for j in range(nz):
                    s = .14 + .16 * lay; x, z = (i - (nx - 1) / 2) * px + R.uniform(-s, s) * r, (j - (nz - 1) / 2) * pz + R.uniform(-s, s) * r; q = r * R.uniform(.90, 1.10); yy = y + r * (.30 + R.uniform(1.02, 1.30) * lay) - .004 * (abs(x) / X) ** 2; fruit(k, x, yy, z, q, cols[int(R.random() * len(cols))], 1.28 if fill == "kartoffel" else 1, sy, R.uniform(0, 6), surf=surf)
                    if fill == "tomate" and lay: k.disc(.0068, "#5E7A3A", x, yy + q * sy + .0006, z, 5, surf="plaster")
def tray(k, x, y, z, fill, w=.215, d=.165, rx=.30, h=.060, wood="#9C7A54"):
    """A flat fruit crate that leans towards the customer."""
    with k.at(x, y, z, rx=rx):
        if k.far: k.heap(fill, w, d, h * .7); return
        for s in (-1, 1): k.box(w, h, .010, wood, 0, 0, s * (d / 2 - .005), b=0, surf="planks", grid=12); k.box(.010, h, d - .02, wood, s * (w / 2 - .005), 0, 0, b=0, surf="planks", grid=12)
        heaped(k, fill, w - .022, d - .022, h * (.62 if k.near else .72), .030)
def fullcrate(k, x, y, z, fill, w=.20, d=.14, h=.10, ry=0, color="#9C7A54"):
    """k.crate, with modelled fruit when somebody stands next to it."""
    if not k.near: k.crate(x, y, z, fill, w, d, h, ry, color); return
    k.crate(x, y, z, None, w, d, h, ry, color)
    with k.at(x, y, z, ry=ry): heaped(k, fill, w - .024, d - .024, h * .74)
def tag(k, x, y, z, i, w=.054, ry=0, rx=-.16):
    """A price card on a stick: 0: 1,50 Euro, 1: 2,80, 2: 4,00 (taken from the drawn ice-cream board)."""
    if not k.near: return
    v = (.555, .390, .219)[i % 3]
    with k.at(x, y, z, ry=ry, rx=rx): k.box(.0045, .040, .0035, "#8A6A48", 0, -.034, -.002, b=0, surf="timber"); k.box(w + .007, w * .60 + .007, .0030, "#7A3B34", 0, -.0035, 0, b=0, surf="plaster"); k.pic(0, 0, w, w * .60, "menu:eis", .0022, crop=(.600, v - .074, .940, v + .074))
def skirt(k, x0, x1, y0, y1, z, c, folds=11, deep=.010):
    """Cloth that hangs in folds in front of a table."""
    if k.lod: k._flat((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, z, c, "painted", 0, 0, False); return
    with glazed(k, "dull"): sheet(k, lambda u, v: (x0 + (x1 - x0) * v, y1 + (y0 - y1) * u + .004 * u * math.sin(17 * v), z + deep * (.45 + .75 * u) * math.sin(2 * PI * folds * v + 1.1 * math.sin(8 * v))), 2, folds * 4, c, under=0)
def hanglamp(k, x, y, z, drop=.08, c="#4C5F56", r=.048):
    """An enamel lamp shade on a wire; the lamp in it glows at night."""
    if k.far: return
    yy = y - drop - r; k.tube([(x, y, z), (x, yy + r * .9, z)], .0026, IRON, 3)
    with glazed(k, "satin"): k.lathe([(r, 0), (r * .94, r * .26), (r * .50, r * .62), (r * .22, r * .80), (r * .20, r * 1.02), (0, r * 1.06)], c, 12, x, yy, z, cap=False); k.lathe([(r * .20, r * .60), (r * .60, r * .42), (r * .97, .001)], "#F1EBDD", 12, x, yy, z, cap=False)
    with k.having(finish="glass", solid=False): k.disc(r * .62, "#FFF1C4", x, yy + r * .16, z, 9, up=-1, pic="lamp")
def braid(k, x, y, z, L=.17, c="#E4DAC6", n=5):
    """Garlic or onions plaited on a string."""
    if not k.near: k.far or k.box(.045, L, .040, c, x, y - L, z, b=0, surf="plaster"); return
    k.tube([(x, y + .02, z), (x, y - L, z)], .0045, "#B79F6C", 4, "plaster")
    for i in range(n):
        for s in (-1, 1): k.ball(.0165 * k.R.uniform(.9, 1.1), c, x + s * .0150, y - L * (i + .5 + .18 * s) / n, z + .004 * (i % 2), sy=.92, seg=6, surf="plaster")
def bananas(k, x, y, z, ry=0):
    """A bunch of bananas on a hook."""
    if not k.near: return
    with k.at(x, y, z, ry=ry), glazed(k, "satin"):
        k.tube([(0, .05, 0), (0, 0, 0)], .0030, IRON, 3); k.lathe([(.006, -.035), (.009, .004)], "#7A6A34", 6, surf="plaster")
        for row, (n, y0, L) in enumerate(((6, -.008, .085), (4, -.030, .078))):
            for i in range(n): a = (i - (n - 1) / 2) * .42 + .2 * row; s, c = math.sin(a), math.cos(a); k.tube([(s * .008, y0, c * .008), (s * .034, y0 - .018, c * .034), (s * .048, y0 - .052, c * .048), (s * .042, y0 - L, c * .042)], [.0045, .0108, .0112, .0036], ("#D2B23E", "#C9A636", "#D8BC4C")[(i + row) % 3], 5)
def bucket(k, x, y, z, flower, s=1.0, c=ZINC, h=.20, w=.17, n=4):
    if k.far: k.plant(flower, x, y, z, w * 1.2, h + .10, n=1); return
    k.lathe([(.040 * s, 0), (.052 * s, .092 * s), (.056 * s, .096 * s), (.050 * s, .096 * s), (.046 * s, .070 * s)], c, 11, x, y, z, cap=False, surf="metal" if c in (ZINC, LEAD) else "plaster"); k.disc(.047 * s, "#FFFFFF", x, y + .074 * s, z, 8, surf="soil"); k.plant(flower, x, y + .070 * s, z, w * s, h * s, n=n if k.near else 2)
def cheese(k, x, y, z, r=.050, h=.034, c="#D9A545", cut=.9, ry=0):
    if k.far: return
    arc = 2 * PI - cut; k.lathe([(r * .96, 0), (r, h * .2), (r, h * .8), (r * .94, h), (0, h)] if k.near else [(r, 0), (r, h), (0, h)], c, 14 if k.near else 12, x, y, z, cap=False, surf="plaster", arc=arc, start=ry)
    if k.near and cut:
        for a, sg in ((ry, -1), (ry + arc, 1)): p = [(0, 0, 0), (math.sin(a) * r, 0, math.cos(a) * r), (math.sin(a) * r, h, math.cos(a) * r), (0, h, 0)]; p = [add(q, (x, y, z)) for q in p]; k.poly(p if sg > 0 else p[::-1], [(0, 0), (.1, 0), (.1, .1), (0, .1)], "#EFD58C", "plaster")
def loaf(k, x, y, z, w=.085, r=.030, c="#A9713A", ry=0):
    if k.far: return
    with k.at(x, y, z, ry=ry): k.ball(r, c, 0, r * .66, 0, sx=w / r / 2, sy=.78, seg=9 if k.near else 6, surf="plaster", rough=.05, seed=x * 7); k.near and r > .028 and [k.box(.006, .003, .036, "#E2C08A", q * w * .24, r * 1.42 - abs(q) * .003, 0, b=0, ry=.5, surf="plaster") for q in (-1, 0, 1)]
def sack(k, x, z, h=.17, r=.075, fill=None, c="#A58F6A", seed=1):
    k.lathe([(r * .92, 0), (r * 1.08, h * .22), (r, h * .60), (r * .86, h * .84), (r * 1.0, h * 1.0), (r * .90, h * 1.02), (r * .76, h * .86)], c, 13, x, .012, z, cap=False, surf="plaster", rough=.10, keep=not k.far)
    if fill and k.near:
        k.disc(r * .84, "#4A3524", x, .012 + h * .84, z, 10, surf="soil"); fr, cols, sy, surf = FRUIT[fill]
        for i in range(12): a, q = i * 2.39996, r * .80 * math.sqrt((i + .4) / 12); fruit(k, x + math.sin(a) * q, .012 + h * (1.0 - .10 * (q / r) ** 2) - fr * .55, z + math.cos(a) * q, fr * k.R.uniform(.95, 1.2), cols[i % len(cols)], 1.25, sy, a, surf=surf)
    elif fill and not k.far:
        with k.at(x, 0, z): k.heap(fill, r * 1.35, r * 1.35, h * .84, .028)
@smooth()
def pennants(k, a, b, n=9, sag=.10, cols=("#A8534A", "#E6DCC6", "#5F7F72", "#C79A4A")):
    """A string of small flags."""
    P = lambda t: add(lerp(a, b, t), (0, -sag * 4 * t * (1 - t), 0)); k.tube([P(i / 6) for i in range(7)], .0032, "#E6DCC6", 3)
    if k.far: return
    d = norm(sub((b[0], 0, b[2]), (a[0], 0, a[2]))); nn = (-d[2], 0, d[0]); L = math.dist(a, b) / n * .36
    for i in range(n):
        t = (i + .5) / n; p = P(t); q = (k.R.random() - .5) * .05; f = [add(p, mul(d, -L)), add(add(p, (0, -.085, 0)), mul(nn, q)), add(p, mul(d, L))]; c = cols[i % len(cols)]; uv = [(0, .1), (.05, 0), (.1, .1)]; m = nn if nn[2] >= 0 else mul(nn, -1); w = cross(sub(f[1], f[0]), sub(f[2], f[0])); f = f if dot(w, m) > 0 else f[::-1]; k.poly(f, uv, c, "painted", m); k.poly(f[::-1], uv[::-1], c, "painted", mul(m, -1), ao=.7)

@asset("markt", 3, 2, "shops", seed=43)
def markt(k):
    """Market day on cobbles: a fruit stall under striped cloth, a cheese wagon on spoked wheels, a flower stand under a big umbrella,
    a wooden gate with the name, flags, crates and sacks."""
    calm(k)
    wood, woodL, creme, green, red, ochre = "#6E5139", "#9C7A54", "#EADFC8", "#66785A", "#9A4F45", "#C09A55"
    k.wob = min(k.wob, .005); k.patch(k.rectpts(-1.47, 1.47, -.96, .97), "cobble", .014)
    # 1: fruit and vegetables
    X, Z = -.95, -.50; w, zb, zf = .84, Z - .24, Z + .30
    for sx in (-1, 1): pole(k, X + sx * (w / 2 - .02), zb, 1.20, wood, .032, y=.010); pole(k, X + sx * (w / 2 - .02), zf - .02, 1.04, wood, .032, y=.010); k.far or (k.bar((X + sx * (w / 2 - .02), 1.160, zb), (X + sx * (w / 2 - .02), 1.012, zf - .02), .020, .024, wood, "timber", (1, 0, 0), .003, wob=0), k.bar((X + sx * (w / 2 - .02), .90, zb), (X + sx * (w / 2 - .02), 1.102, zb + .20), .020, .022, wood, "timber", (1, 0, 0), .003, wob=0, caps=False))
    for zz, yy in ((zb, 1.178), (zf - .02, 1.034)): k.bar((X - w / 2 - .02, yy, zz), (X + w / 2 + .02, yy, zz), .034, .030, wood, "timber", (0, 1, 0), .004, keep=True)
    cloth(k, X - w / 2 - .05, X + w / 2 + .05, zb - .04, 1.235, zf + .10, 1.050, (green, creme), 9)
    with k.at(0, 0, zf + .108): k.sign("obst", X, 1.115, .60, 0)
    k.block(X - w / 2, X + w / 2, Z - .16, zf + .02); k.box(w - .06, .024, .20, woodL, X, .300, zf - .10, surf="planks", keep=True, rx=.22); k.box(w - .06, .024, .19, woodL, X, .425, Z - .02, surf="planks", keep=True, rx=.22); skirt(k, X - w / 2 + .015, X + w / 2 - .015, .022, .305, zf - .002, "#5F7259"); k.box(w - .010, .032, .020, woodL, X, .298, zf + .003, surf="planks", b=.004, keep=True)
    for sx in (-1, 1): k.box(.026, .40, .40, wood, X + sx * (w / 2 - .055), .010, Z + .06, surf="planks", b=.004, vert=True) if not k.far else None
    for i, (a, b) in enumerate((("apfel", "salat"), ("tomate", "karotte"), ("orange", "kartoffel"))): xx = X - .245 + .245 * i; tray(k, xx, .325, zf - .10, a, .235, .185, .22); tray(k, xx, .450, Z - .02, b, .235, .175, .22)
    if k.near:
        for i, xx in enumerate((-.245, 0, .245)): tag(k, X + xx + .055, .425, zf - .165, i); tag(k, X + xx - .055, .548, Z - .085, i + 1)
        # the hanging scales
        sx = X + .30; sz = zf - .04; k.tube([(sx, 1.04, sz), (sx, .93, sz)], .003, IRON, 3)
        with k.at(sx, .895, sz, rx=PI / 2): k.lathe([(.038, -.010), (.040, 0), (.038, .010)], ZINC, 12); k.disc(.033, "#F1EBDD", 0, .0115, 0, 12)
        [k.tube([(sx, .86, sz), (sx + math.sin(a) * .060, .735, sz + math.cos(a) * .060)], .0022, IRON, 3) for a in (0, 2.09, 4.19)]; k.lathe([(.020, -.022), (.052, -.010), (.066, .004)], ZINC, 12, sx, .735, sz, cap=False); k.lathe([(.064, .004), (.050, -.008), (.0, -.016)], ZINC, 12, sx, .735, sz, cap=False)
        [k.ball(.020, c, sx + dx, .745, sz + dz, seg=7, surf="plaster") for dx, dz, c in ((-.02, 0, "#A8382C"), (.018, .012, "#B5452F"), (.004, -.022, "#C08A3A"))]
    fullcrate(k, X - .46, .014, zf + .16, "apfel", ry=.2); sack(k, X + .46, zf - .16, .19, .070, "kartoffel"); fullcrate(k, X - .45, .014, Z - .06, "karotte", d=.13, ry=1.5)
    hanglamp(k, X - .02, 1.085, Z + .02, .035, "#4C5F56"); bananas(k, X - .29, .985, zf - .03, .1); braid(k, X - .16, .985, zf - .03); braid(k, X - .105, .985, zf - .03, .14, "#B4713C", 4)
    k.near and [k.spray((X + .12 + .022 * i, 1.00, zf - .03), (.12 * (i - 1), -1, .05), .16, "lavender", .6 * i, .1, .7, None, (.7, 1), wind=(0, .2), segs=1) for i in range(3)]
    k.anchor("work", X, 0, Z - .36); k.anchor("queue", X, 0, zf + .42, PI); k.anchor("shelf", X, .42, zf - .10)
    # 2: the cheese wagon
    X, Z = .03, -.50; w, d = .86, .44; y0, y1 = .150, 1.02; zf = Z + d / 2; zb = Z - d / 2; k.block(X - w / 2, X + w / 2, zb, zf + .05)
    k.box(w, .040, d, wood, X, y0 - .035, Z, surf="timber", b=.006, keep=True); k.box(w - .02, y1 - y0, .020, red, X, y0, zb + .01, surf="painted", b=.004, keep=True)
    for s in (-1, 1): k.box(.020, y1 - y0, d - .01, red, X + s * (w / 2 - .010), y0, Z, surf="painted", b=.005, keep=True); k.box(.034, y1 - y0, .034, mixhex(red, "#3A2420", .35), X + s * (w / 2 - .016), y0, zf - .012, surf="painted", b=.006, vert=True, keep=not k.far)
    k.box(w - .04, .250, .022, red, X, y0, zf - .012, surf="painted", b=.005, keep=True); k.far or [k.plaque(X + q * .262, y0 + .125, .235, .175, .010, creme, z=zf - .003, b=.008, wob=0) for q in (-1, 0, 1)]
    k.box(w + .02, .026, .165, woodL, X, .402, zf + .030, surf="planks", b=.007, keep=True); k.poly([(X - w / 2 + .02, .428, zf - .04), (X + w / 2 - .02, .428, zf - .04), (X + w / 2 - .02, .428, zb + .02), (X - w / 2 + .02, .428, zb + .02)], [(0, 0), (1, 0), (1, .5), (0, .5)], woodL, "planks", (0, 1, 0))
    k.poly([(X - w / 2 + .02, y0, zb + .021), (X + w / 2 - .02, y0, zb + .021), (X + w / 2 - .02, y1, zb + .021), (X - w / 2 + .02, y1, zb + .021)], [(0, 0), (1.2, 0), (1.2, 1.2), (0, 1.2)], "#D9CBA8", "painted", (0, 0, 1))
    for yy in (.600, .765): k.box(w - .04, .014, .11, woodL, X, yy, zb + .075, surf="planks", b=0, hide="-z")
    if k.far: k.pic(X, .600, w - .10, .12, "fill:kaese", zb + .06); k.pic(X, .770, w - .10, .12, "fill:brot", zb + .06)
    for i in range(6 if not k.far else 0): xx = X - .34 + .136 * i; cheese(k, xx, .614, zb + .075, .046, .032 + .012 * (i % 3), ("#D9A545", "#E2C98A", "#B8492F", "#D9A545", "#E8DDBB", "#C98A35")[i], .9 if i % 2 else 0, i * 1.1 - .4); loaf(k, xx, .779, zb + .075, .090 + .02 * (i % 2), .032, ("#A9713A", "#8A5630", "#B98245")[i % 3], .3 * (i % 3) - .3)
    for i in range(3): cheese(k, X - .33 + .125 * i, .428, zf + .045, .052, .040, ("#D9A545", "#E8DDBB", "#C98A35")[i], (1.1, .8, 0)[i], .5 * i - .6)
    if not k.far:
        with k.at(X + .19, 0, zf + .035):   # rolls in a flat basket on a cloth
            if k.near: k.box(.27, .032, .105, "#A07B4C", 0, .428, 0, surf="planks", hide="-y", b=.004); k.box(.25, .004, .098, "#E6DCC6", 0, .460, .004, b=0, surf="plaster", hide="-y"); [loaf(k, -.092 + .061 * i + .012 * j, .463 + .004 * (1 - j), -.024 + .046 * j, .064, .0225, ("#A9713A", "#B98245", "#9A6432")[(i + j) % 3], .9 + .25 * ((i * 3 + j) % 3)) for j in (0, 1) for i in range(4)]
            else: k.box(.27, .050, .105, "#A07B4C", 0, .428, 0, surf="planks", hide="-y+y", b=.004); k.heap("brot", .25, .09, .470, .026)
        tag(k, X + .345, .487, zf - .015, 0, .048); tag(k, X - .335, .480, zf - .004, 1, .048); tag(k, X - .21, .480, zf - .004, 2, .048); hanglamp(k, X, 1.015, Z - .02, .012, "#8A4A42", .046)
        k.tube([(X - w / 2 + .03, .925, zf - .06), (X + w / 2 - .03, .925, zf - .06)], .0055, IRON, 5); saus = lambda i, L, r_: [(X - .34 + .076 * i + dx, .915 - L * t_, zf - .060) for dx, t_ in ((0, 0), (.004, .12), (.007, .5), (.003, .88), (0, 1.0))] if k.near else [(X - .34 + .076 * i, .915, zf - .06), (X - .34 + .076 * i, .915 - L, zf - .06)]
        for i in range(10): r_ = (.0125, .0165, .0105)[i % 3]; k.tube(saus(i, (.12, .15, .10, .17)[i % 4], r_), [.0025, r_ * .85, r_, r_ * .85, .0025] if k.near else r_, ("#8A4438", "#A65A44", "#6E342C")[i % 3], 6 if k.near else 4, "plaster")
    k.box(w + .08, .016, d + .17, "#D9CBA8", X, y1 - .006, Z, b=0, keep=True)
    with k.on("-z", -zb, -X):   # its back: three painted fields and a small shuttered window
        k.far or [k.plaque(q * .270, y0 + .200, .235, .30, .012, creme, b=.008, wob=0) for q in (-1, 0, 1)]; k.far or [k.plaque(q * .270, y0 + .625, .235, .38, .012, creme, b=.008, wob=0) for q in (-1, 1)]; k.pic(0, y0 + .47, .22, .30, "louvre", .012, ochre); k.far or k.plaque(0, y0 + .62, .255, .335, .009, mixhex(red, "#3A2420", .35), b=.004, wob=0); k.pic(.270, y0 + .49, .17, .26, "poster1", .014)
    for s_ in "rl":
        with side(k, s_, X, Z, w, d): k.far or k.plaque(0, y0 + .200, d - .12, .30, .012, creme, b=.008, wob=0); k.far or k.plaque(0, y0 + .625, d - .12, .38, .012, creme, b=.008, wob=0)
    # its rounded roof with a scalloped board, the name on top
    n = (10, 6, 3)[k.lod]; ns = 6 if not k.far else 1; sw = (w + .14) / ns
    rf = lambda u: (Z - (d / 2 + .10) * math.cos(PI * u), y1 + .005 + .165 * math.sin(PI * u) ** .8)
    for i in range(ns): a = X - w / 2 - .07 + sw * i; sheet(k, lambda u, v: (a + sw * (1 - v), rf(1 - u)[1], rf(1 - u)[0]), n, 1, (ochre, creme)[i % 2], "painted", under=0)
    pts = [rf(i / n) for i in range(n + 1)]
    for s in (-1, 1): xe = X + s * (w / 2 + .060); q = [(xe, yy, zz) for zz, yy in pts]; q = q[::-1] if s < 0 else q; q = q[::-1]; k.poly(q, [(p[2], p[1]) for p in q], red, "painted", (s, 0, 0)); k.poly(q[::-1], [(p[2], p[1]) for p in q[::-1]], red, "painted", (-s, 0, 0))
    if not k.far:
        for i in range(8): sw2 = (w + .14) / 8; a = X - w / 2 - .07 + sw2 * i; sheet(k, lambda u, v: (a + sw2 * v, y1 + .012 - u * .062 * (.5 + .5 * math.sin(PI * v)), Z + d / 2 + .101), 1, 5 if k.near else 2, (creme, ochre)[i % 2], "painted", under=.6)
    with k.at(0, 0, zf + .108): k.sign("kaese", X, 1.105, .58, 0)
    for s in (-1, 1):
        for zz in (zf + .012, zb - .012): k.pic(X + s * .27, .0, .26, .26, "wheel", zz, surf="cut", two=True) if not k.far else None
        k.tube([(X + s * .27, .13, zb - .02), (X + s * .27, .13, zf + .02)], .010, IRON, 5)
    k.tube([(X + w / 2, .13, Z), (X + w / 2 + .12, .12, Z), (X + w / 2 + .17, .03, Z)], .011, wood, 6, "timber"); k.box(.26, .04, .15, wood, X - .20, .012, zb - .10, surf="planks", b=.006) if not k.far else None; k.box(.26, .04, .08, wood, X - .20, .052, zb - .065, surf="planks", b=.006) if not k.far else None
    k.anchor("work", X, 0, zb - .14); k.anchor("queue", X, 0, zf + .44, PI); k.anchor("shelf", X, .45, zf + .03)
    # 3: flowers under a big umbrella
    X, Z = .98, -.48; parasol(k, X, Z - .02, 1.32, .52, ("#A86A5E", creme), tilt=.03, wood=wood); k.block(X - .38, X + .38, Z - .20, Z + .24)
    for i, (yy, zz) in enumerate(((.34, -.14), (.21, .02), (.08, .18))):
        k.box(.78, .022, .150, woodL, X, yy, Z + zz, surf="planks", b=.005, keep=True); k.far or [k.box(.022, yy, .12, wood, X + s * .35, 0.012, Z + zz, surf="timber", b=.003, vert=True) for s in (-1, 1)]
        F = (("sunflower", "rose", "lavender", "sunflower"), ("tulip", "daisy", "poppy", "tulip"), ("rose", "lavender", "daisy", "poppy"))[i]
        for j in range(4): fl = F[j]; bucket(k, X - .285 + .19 * j, yy + .022, Z + zz, fl, .92, (ZINC, ZINC, "#A9573B", ZINC)[(i + j) % 4], h=.30 if fl == "sunflower" else .20, w=.15 if fl == "sunflower" else .19)
    with k.at(X - .05, .012, Z + .345, rx=-.14): k.box(.50, .15, .014, wood, 0, 0, 0, surf="planks", b=.004); k.sign("blumen", 0, .076, .46, .008)
    for x_, z_, fl in ((X - .47, Z + .16, "sunflower"), (X + .40, Z + .33, "rose"), (X - .46, Z - .08, "leafy")): bucket(k, x_, .014, z_, fl, 1.15, "#A9573B" if fl == "leafy" else ZINC, h=.26, w=.20)
    k.anchor("work", X, 0, Z - .36); k.anchor("queue", X, 0, Z + .72, PI); k.anchor("shelf", X, .30, Z + .02)
    # the gate with the name, flags, odds and ends
    for x_ in (-1.38, -.34): pole(k, x_, .84, 1.30, wood, .046, y=.010); k.far or (k.lathe([(.040, 0), (.044, .012), (.012, .030), (.020, .050), (0, .070)], wood, 9, x_, 1.31, .84, cap=False, surf="timber"), k.bar((x_, 1.00, .84), (x_ + (.16 if x_ < -1 else -.16), 1.16, .84), .024, .026, wood, "timber", (0, 0, 1), .003, wob=0, caps=False))
    k.bar((-1.46, 1.185, .84), (-.26, 1.185, .84), .040, .046, wood, "timber", (0, 1, 0), .005, keep=True); k.sign("markt", -.86, 1.345, .98, .840); k.box(1.0, .262, .012, wood, -.86, 1.215, .834, surf="planks", b=.003, keep=True)
    pole(k, 1.40, .84, 1.26, wood, .034, y=.010)
    pennants(k, (-.32, 1.27, .84), (1.40, 1.24, .84), 16, .12)
    for x_ in (-1.38, 1.38): bucket(k, x_ + (.0 if x_ < 0 else -.0), .014, .72, "tulip" if x_ < 0 else "daisy", 1.25, "#A9573B", h=.18, w=.20)
    barrel(k, 1.38, .014, .30, .075, .19); fullcrate(k, -.49, .014, .04, "salat", ry=.1); fullcrate(k, -.49, .118, .04, "tomate", ry=-.12); k.crate(-.45, .014, -.82, None, ry=.1); k.anchor("light", -.95, .98, -.22); k.anchor("light", .03, .95, -.30); k.anchor("light", .55, 1.12, .80)
    garland(k, (-.33, 1.275, .845), (1.40, 1.235, .845), 14, .10, .0125); garland(k, (-1.38, 1.27, .84), (-1.36, 1.03, -.21), 8, .07, .0125); garland(k, (1.40, 1.235, .84), (1.02, 1.34, -.48), 9, .10, .0125); k.near and k.tufts([(-1.44, .30), (1.44, -.90), (-1.40, -.93), (.52, .90)], h=.09)

# ---------- Spielplatz with Kiosk ----------
def glazedlathe(k, *a, **o):
    with glazed(k, "glass"): k.lathe(*a, **o)
def logs(k, x, y, z, h, r, c, n=8): k.lathe([(r, 0), (r * 1.02, h * .5), (r * .96, h - r * .3), (r * .60, h)] if not k.far else [(r, 0), (r * .9, h)], c, n, x, y, z, surf="timber", keep=not k.far)
@asset("spielplatz", 3, 2, "shops", seed=53, colors=dict(roof="#7C4A3A"))
def spielplatz(k):
    """A playground of round timber: a climbing tower with a crooked shingle roof and a steel slide, swings, a sand pit, a rocking bird on a
    spring, and a small kiosk with rounded corners under a wide flat roof."""
    calm(k)
    wood, woodL, creme, blue, red, ochre = "#7A5A3E", "#A07B50", "#EDE5D3", "#748A90", "#A0524A", "#C39A4C"; k.wob = min(k.wob, .007); k.dirt = .6
    k.patch(k.rectpts(-1.47, 1.47, -.96, .97), "gravel", .012); k.patch(k.rectpts(-1.47, -.42, -.16, .55), "paving", .020)
    k.patch([(.18, .93), (.70, .95), (.74, .22), (.20, .20)], "soil", .017, "#D9B48C"); k.patch([(.80, .93), (1.44, .94), (1.45, -.08), (.80, -.06)], "soil", .017, "#D9B48C")   # bark under the slide and the swings
    # the kiosk: rounded front corners, tiles below, a wide window, a flat roof that hangs over
    X, Z, w, d, H = -.88, -.52, .98, .66, .98; f = Z + d / 2; r = .16; k.block(X - w / 2, X + w / 2, Z - d / 2, f + .06); n = 5 if k.near else 3 if not k.far else 1; dark = "#66777A"
    arc = lambda s, rr: [(X + s * (w / 2 - r) + s * rr * math.sin(a), f - r + rr * math.cos(a)) for a in [PI / 2 * i / n for i in range(n + 1)]]
    def band(y0, y1, out, c, surf="painted"):   # a strip around both rounded corners and along the cheeks
        for s in (-1, 1):
            P = arc(s, r + out) + [(X + s * (w / 2 + out), Z - d / 2)]
            for i, (a, b) in enumerate(zip(P, P[1:])):
                an = lambda j: (s * math.sin(PI / 2 * min(j, n) / n), 0, math.cos(PI / 2 * min(j, n) / n)); q = [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])]; N = [an(i), an(i + 1), an(i + 1), an(i)] if i < n else [(s, 0, 0)] * 4; S = LAYERS[surf]["size"]; u = i * .06 + (0 if i < n else 0); uv = [(u, y0 / S), (u + (.06 if i < n else .46), y0 / S), (u + (.06 if i < n else .46), y1 / S), (u, y1 / S)]; k.poly(q if s > 0 else q[::-1], uv if s > 0 else uv[::-1], c, surf, N if s > 0 else N[::-1])
    with glazed(k, "satin"): band(.02, .40, .012, dark); band(.86, .885, .012, dark)
    band(.40, .425, .026, creme); band(.40, H, .0, creme, "plaster")
    with k.on("+z", f, X):
        W = w - 2 * r
        def goods(k):
            for i, c in enumerate(("#A8382C", "#C9A04A", "#6F8A5A", "#7FA0A4")): bottle(k, -.27 + .042 * i, 0, -.045 - .010 * (i % 2), c, .080, .014)
            for i, c in enumerate(("#D98F98", "#E8DDBB", "#8FB0A0")): k.near and (glazedlathe(k, [(.022, 0), (.026, .010), (.026, .045), (.018, .055)], "#DDE3DF", 9, .02 + .060 * i, 0, -.055, cap=False), k.ball(.020, c, .02 + .060 * i, .030, -.055, seg=7, surf="plaster"), k.ball(.012, IRON, .02 + .060 * i, .062, -.055, seg=6))
        k.wall(-W / 2, W / 2, .41, H, creme, [shopwin(k, 0, .425, W - .02, .42, "shop:imbiss", (0, .10, 1, .98), .13, (2, 1), dark, goods=goods, t=.018, front=.012)], ground=False, corners=0)
        k.far or [k.box(.026, H - .44, .012, creme, s * (W / 2 + .003), .42, .002, surf="plaster", b=.004, hide="-z", wob=0) for s in (-1, 1)]   # covers the joint with the round corners
        tiles(k, -W / 2, W / 2, .02, .405, ("#6F8488", "#7D9094", "#647A7F", "#EDE5D3"), .083, .064, .010); k.box(W + .10, .026, .15, woodL, 0, .418, .062, surf="planks", b=.007, keep=True, hide="-z"); k.anchor("shelf", 0, .44, .05)
    with k.on("-x", w / 2 - X, Z): k.pic(-.06, .47, .20, .27, "menu:kiosk", .014); k.plaque(-.06, .605, .225, .295, .012, dark, b=.004, wob=0); k.pic(-.06, .06, .20, .30, "poster1", .018)
    with k.on("+x", X + w / 2, -Z):   # a rack with papers and picture cards
        k.pic(.08, .46, .19, .30, "poster2", .014)
        if not k.far:
            for i in range(3): k.box(.30, .010, .040, IRON, .05, .10 + .105 * i, .030, b=0); [k.pic(-.06 + .075 * j, .110 + .105 * i, .062, .085, ("poster1", "poster2", "map", "menu")[(i + j) % 4], .022 + .010 * (j % 2)) for j in range(4)]
    with k.on("-z", d / 2 - Z, -X):   # the back: door, a small barred window, deliveries
        with plain(k): k.wall(-w / 2, w / 2, .02, H, creme, [k.door(.17, .03, .32, .72, dark, frame=creme, trim=creme, trimsurf="painted", step=1, lamp=False, glass=False, name=None, kind="board"), k.win(-.24, .52, .24, .22, 6, trim=creme, trimsurf="painted", bars=(2, 1), frame=dark)], ground=False, corners=0)
        k.poly([(-w / 2 + .01, .02, -.12), (w / 2 - .01, .02, -.12), (w / 2 - .01, H, -.12), (-w / 2 + .01, H, -.12)], [(0, 0), (1, 0), (1, 1), (0, 1)], "#2A2624", "plaster", (0, 0, 1))   # nobody looks through the joints
        with glazed(k, "satin"): [k.plaque((a + b) / 2, .21, b - a, .38, .012, dark, b=0, wob=0, z=0, keep=True) for a, b in ((-w / 2 - .012, -.034), (.374, w / 2 + .012))]
        k.box(.462, .025, .026, creme, -.272, .40, .012, hide="-z", b=.004); k.box(.135, .025, .026, creme, .440, .40, .012, hide="-z", b=.004); k.near and [k.tube([(-.24 + q * .06, .525, .010), (-.24 + q * .06, .735, .010)], .0045, IRON, 4) for q in (-1, 0, 1)]
        for i in range(3 if not k.far else 0): k.crate(-.36 + .02 * (i == 1), .014 + .104 * i, .10, None, .19, .14, .10, .06 * (i - 1), ("#8A4A42", "#5E7A84", "#A8834A")[i])
        if k.near: [bottle(k, -.42 + .042 * (i % 4), .232, .072 + .055 * (i // 4), ("#5F7A4E", "#8A5A32")[i // 4], .092, .015) for i in range(8)]
        dustbin(k, -.12, .095, 1.05); k.walllamp(.17, .86)
    def slab(y0, y1, out, c, top=None):
        P = [(p, q) for p, q in arc(-1, r + out)][::-1] + arc(1, r + out) + [(X + w / 2 + out, Z - d / 2 - out * .6), (X - w / 2 - out, Z - d / 2 - out * .6)]
        for a, b in zip(P, P[1:] + P[:1]): L = math.dist(a, b); k.poly([(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], [(0, 0), (L, 0), (L, y1 - y0), (0, y1 - y0)], c, "painted")
        k.poly([(p, y1, q) for p, q in P], [(p, -q) for p, q in P], top or c, "metal" if top else "painted", (0, 1, 0)); k.poly([(p, y0, q) for p, q in P[::-1]], [(p, q) for p, q in P[::-1]], creme, "painted", (0, -1, 0))
    slab(H, H + .050, .17, creme); slab(H + .050, H + .075, .185, red, LEAD); slab(H + .075, H + .105, .10, creme, LEAD)
    with k.at(0, 0, f + .06): k.box(.66, .015, .02, IRON, X, H + .105, -.02, b=0); k.box(.70, .180, .020, red, X, H + .128, -.018, b=.006, wob=0, keep=True); k.sign("kiosk", X, H + .218, .64, 0); k.far or [k.bar((X + s * .24, H + .10, -.16), (X + s * .24, H + .25, -.02), .012, .012, IRON, "metal", b=0, wob=0, caps=False) for s in (-1, 1)]
    k.far or [bulb(k, X - .36 + .18 * i, H - .020, f + .10, .018) for i in range(5)]; k.anchor("light", X, H - .05, f + .10); k.anchor("work", X, 0, Z); k.anchor("queue", X, 0, f + .44, PI)
    stool(k, X - .36, f + .22, .24, red); stool(k, X + .36, f + .24, .24, red); k.crate(X + .62, .014, Z + .18, None, ry=.2); [bottle(k, X + .56 + .045 * i, .030, Z + .16 + .03 * (i % 2), "#6F8A5A", .080, .015) for i in range(3)]
    # the climbing tower
    TX, TZ, h = .46, -.50, .60; t = .23
    P = [(TX + sx * t, TZ + sz * t) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; hs = (1.34, 1.40, 1.36, 1.31)
    for (x, z), hh in zip(P, hs): logs(k, x, .005, z, hh, .030, wood)
    k.block(TX - t - .03, TX + t + .03, TZ - t - .03, TZ + t + .03)
    k.box(2 * t + .06, .034, 2 * t + .06, woodL, TX, h - .034, TZ, surf="planks", b=.005, keep=True, grid=12)
    for i, ((x, z), (x2, z2)) in enumerate(zip(P, P[1:] + P[:1])):
        L_ = dict(surf="timber", b=.006, keep=not k.far)
        k.bar((x, h - .055, z), (x2, h - .055, z2), .036, .040, wood, "timber", (0, 1, 0), .006, keep=not k.far); k.bar((x, 1.22, z), (x2, 1.24, z2), .034, .034, wood, "timber", (0, 1, 0), .006, keep=not k.far)
        if i in (2, 1): k.bar((x, h + .25, z), (x2, h + .25, z2), .030, .030, wood, "timber", (0, 1, 0), .006)
        if i == 2 and not k.far: [k.bar((lerp((x, 0, z), (x2, 0, z2), q)[0], h, lerp((x, 0, z), (x2, 0, z2), q)[2]), (lerp((x, 0, z), (x2, 0, z2), q)[0], h + .25, lerp((x, 0, z), (x2, 0, z2), q)[2]), .050, .014, (red, ochre, blue, creme)[j % 4], "painted", (0, 0, 1), .004, wob=0, caps="flat") for j, q in enumerate((.18, .34, .50, .66, .82))]
    # its roof: four crooked shingle planes, and a weather cock
    E = [(x + (x - TX) * .42, hs[i] - .085 + (.03 if i in (1,) else 0), z + (z - TZ) * .42) for i, (x, z) in enumerate(P)]; top = (TX + .02, 1.80, TZ - .01)
    for i in range(4): a, b = E[i], E[(i + 1) % 4]; k.slope(a, b, top, top, "roof", .018, "shingle", .008, OLDWOOD, False, True); k.far or k.ridgetiles(add(a, (0, .020, 0)), add(top, (0, .020, 0)), LEAD, .016, "metal")
    k.tube([(top[0], 1.78, top[2]), (top[0], 1.98, top[2])], .006, IRON, 5); k.ball(.016, GOLD, top[0], 1.83, top[2], seg=8)
    if k.near:
        with k.part("hahn", (top[0], 1.95, top[2])):   # a golden arrow
            k.tube([(top[0] - .105, 1.96, top[2]), (top[0] + .085, 1.96, top[2])], .0055, GOLD, 5)
            for q in (((.075, 1.930), (.140, 1.960), (.075, 1.990)), ((-.130, 1.925), (-.070, 1.960), (-.130, 1.995), (-.110, 1.960))): f_ = [(top[0] + x, y, top[2]) for x, y in q]; k.poly(f_, [(p[0], p[1]) for p in f_], GOLD, "metal", (0, 0, 1)); k.poly(f_[::-1], [(p[0], p[1]) for p in f_[::-1]], GOLD, "metal", (0, 0, -1))
        k.anim("hahn", "sway", "y", .7, .5)
    # the slide to the front, the ladder on the left, ropes at the back
    zs = TZ + t + .02; prof = [(zs - .02, h + .015), (zs + .06, h - .005), (zs + .22, h - .16), (zs + .42, h - .34), (zs + .58, .125), (zs + .70, .085), (zs + .84, .075)]; nn = 18 if k.near else 6 if not k.far else 2; sw = .115
    def sl(u): w_ = u * (len(prof) - 1); m = min(len(prof) - 2, int(w_)); e = w_ - m; p0, p1, p2, p3 = prof[max(0, m - 1)], prof[m], prof[m + 1], prof[min(len(prof) - 1, m + 2)]; return tuple(.5 * (2 * p1[i] + (p2[i] - p0[i]) * e + (2 * p0[i] - 5 * p1[i] + 4 * p2[i] - p3[i]) * e * e + (3 * p1[i] - p0[i] - 3 * p2[i] + p3[i]) * e ** 3) for i in (0, 1))
    with glazed(k, "iron", ("metal",)): sheet(k, lambda u, v: (TX - sw + 2 * sw * v, sl(u)[1] + .030 * abs(2 * v - 1) ** 4, sl(u)[0]), nn, 7 if k.near else 2 if not k.far else 1, "#AEB4B6", "metal", under=.6)
    for s in (-1, 1): k.tube([(TX + s * (sw + .004), sl(i / nn)[1] + .032, sl(i / nn)[0]) for i in range(nn + 1)], .0125, red, 6 if k.near else 4, "painted", keep=not k.far)
    k.far or [k.tube([(TX + s * sw, .012, zs + .40), (TX + s * sw, h - .33, zs + .40)], .012, ZINC, 5) for s in (-1, 1)]; k.block(TX - .13, TX + .13, zs, zs + .84)
    with k.on("-x", t - TX, TZ):
        for s in (-1, 1): k.bar((s * .115, .0, .20), (s * .115, h + .16, .02), .030, .034, wood, "timber", (0, 0, 1), .005, keep=not k.far)
        for i in range(5): u = .10 + .17 * i; k.tube([(-.125, u * h + .03, .20 - u * .16), (.125, u * h + .03, .20 - u * .16)], .013, woodL, 6, "timber")
    with k.on("+x", TX + t, -TZ): k.far or k.poly([(-.20, .02, .30), (.20, .02, .30), (.20, h, .035), (-.20, h, .035)], k.cell("net"), "#C9B48A", "cut", (0, .4, 1)); k.far or k.poly([(-.20, .02, .30), (.20, .02, .30), (.20, h, .035), (-.20, h, .035)][::-1], k.cell("net")[::-1], "#C9B48A", "cut", (0, -.4, -1)); k.tube([(-.215, .02, .31), (-.215, h, .040)], .012, woodL, 5, "timber"); k.tube([(.215, .02, .31), (.215, h, .040)], .012, woodL, 5, "timber")
    # swings: a beam on two pairs of leaning posts
    SX, SZ, sh = 1.13, .42, 1.06; k.bar((SX, sh, SZ - .46), (SX, sh, SZ + .46), .046, .046, wood, "timber", (0, 1, 0), .008, keep=True)
    for sz in (-1, 1): [k.tube([(SX + s * .24, .0, SZ + sz * .47), (SX + s * .015, sh + .03, SZ + sz * .41)], [.027, .022], wood, 7, "timber", keep=True) for s in (-1, 1)]; k.far or k.tube([(SX - .14, .42, SZ + sz * .452), (SX + .14, .42, SZ + sz * .452)], .015, wood, 5, "timber")
    for i, zz in enumerate((-.20, .20)):
        with k.part("schaukel" + str(i + 1), (SX, sh - .03, SZ + zz)):
            k.box(.085, .016, .190, (red, blue)[i], SX, .235, SZ + zz, surf="painted", b=.005, keep=True); [k.tube([(SX, sh - .02, SZ + zz + q * .080), (SX, .245, SZ + zz + q * .080)], .0042, "#C9B48A", 4, keep=not k.far) for q in (-1, 1)]
        k.anim("schaukel" + str(i + 1), "sway", "z", (1.5, 1.7)[i], (.10, .16)[i]); k.anchor("seat", SX, .250, SZ + zz, -PI / 2)
    # the sand pit with toys
    SX2, SZ2, R = -.22, .56, .36; m = 9
    ring = [(SX2 + math.sin(2 * PI * i / m) * R * (1.12 + .05 * math.sin(i * 2.3)), SZ2 + math.cos(2 * PI * i / m) * R * .86) for i in range(m)]
    for i in range(m if not k.far else 0): a, b = ring[i], ring[(i + 1) % m]; hh = .070 + .020 * ((i * 5) % 3); k.bar((a[0], hh * .45, a[1]), (b[0], hh * .45, b[1]), hh, .060, woodL if i % 2 else wood, "timber", (b[1] - a[1], 0, a[0] - b[0]), .010, keep=True); not k.near or logs(k, a[0], 0, a[1], hh + .030, .034, woodL)
    if k.far: k.lathe([(R * 1.16, 0), (R * 1.12, .08), (R * .96, .05)], woodL, 22, SX2, 0, SZ2, surf="timber", cap=False, sz=.78, keep=True)
    sand = lambda a, q: (SX2 + math.sin(a) * R * 1.10 * q, .040 + .030 * (1 - q) + .012 * math.sin(3 * a + q * 7) * q * (1 - q) * 4, SZ2 + math.cos(a) * R * .85 * q); sheet(k, lambda u, v: sand(-2 * PI * v, 1 - u), 4 if k.near else 1, 18 if k.near else 9, "#D8C08E", "plaster", under=0, level=True)
    if not k.far:
        [k.lathe([(.043, 0), (.036, .046), (.033, .050), (0, .051)], "#D2B984", 11, SX2 + x, .052, SZ2 + z, surf="plaster", cap=False, rough=.05) for x, z in ((-.17, -.06), (-.075, -.10), (-.16, .045))]; k.lathe([(.024, 0), (.034, .058), (.036, .060), (.031, .060)], red, 11, SX2 + .10, .055, SZ2 + .06, cap=False); k.near and (k.tube([(SX2 + .066, .110, SZ2 + .06), (SX2 + .10, .150, SZ2 + .07), (SX2 + .134, .110, SZ2 + .06)], .0025, creme, 4), k.tube([(SX2 - .03, .07, SZ2 + .13), (SX2 + .06, .085, SZ2 + .17)], .0055, blue, 5), k.ball(.022, blue, SX2 - .045, .068, SZ2 + .125, sy=.3, sx=1.3, seg=7))
        k.ball(.052, ochre, SX2 + .26, .062, SZ2 - .40, seg=14 if k.near else 8, surf="painted"); k.near and k.lathe([(.0525, -.010), (.0530, 0), (.0525, .010)], red, 14, SX2 + .26, .062, SZ2 - .40, cap=False)
    for x, z in ((SX2 - .36, SZ2 + .02), (SX2 + .34, SZ2 + .10)): k.anchor("seat", x, .10, z, PI / 2 if x < SX2 else -PI / 2)
    # a rocking bird on a spring
    BX, BZ = -1.02, .66
    k.far or k.lathe([(.070, 0), (.070, .010), (.050, .016), (.046, .024)], "#5E6466", 12, BX, .012, BZ, surf="metal", cap=False)
    if not k.far: k.tube([(BX + math.sin(i * .62) * .040, .026 + .0044 * i, BZ + math.cos(i * .62) * .040) for i in range(36 if k.near else 13)], .0072, IRON, 5 if k.near else 3, "metal")
    with k.part("vogel", (BX, .02, BZ)), glazed(k, "satin"):   # a round wooden hen with a saddle
        S_ = [(-.205, .392, .012), (-.180, .352, .034), (-.130, .300, .058), (-.060, .266, .075), (.015, .260, .079), (.080, .286, .067), (.120, .336, .053), (.138, .386, .048), (.143, .422, .040), (.144, .450, .018)]
        if k.near: S_ = [tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(S_[max(0, i - 1)], S_[i], S_[i + 1], S_[min(len(S_) - 1, i + 2)])) for i in range(len(S_) - 1) for t in (0, .5)] + [S_[-1]]
        k.tube([(BX + x, y, BZ) for x, y, r in S_], [r for x, y, r in S_], "#C9A25A", 20 if k.near else 12, keep=True)
        for s in (-1, 1) if not k.far else (): k.ball(.062, "#A0623E", BX - .045, .288, BZ + s * .066, sx=1.35, sy=.78, sz=.30, seg=16 if k.near else 9); k.ball(.0085, "#2A2624", BX + .165, .425, BZ + s * .033, seg=6)
        for i in range(3 if not k.far else 0): k.ball(.036, ("#A0623E", "#8A4A38", "#A0623E")[i], BX - .205 - .012 * (i == 1), .372 + .036 * i, BZ, sx=1.0, sy=1.25, sz=.34, seg=13 if k.near else 7); k.ball(.0165, "#A03A34", BX + .118 + .026 * i, .462 + (.008 if i == 1 else 0), BZ, sz=.55, sy=1.2, seg=7)
        with k.at(BX + .180, .400, BZ, rz=-PI / 2 - .15): k.lathe([(.019, 0), (.012, .022), (0, .040)], "#C97F34", 8, cap=False)
        k.ball(.013, "#A03A34", BX + .178, .366, BZ, sy=1.4, sz=.6, seg=6)
        k.box(.150, .020, .118, woodL, BX - .040, .334, BZ, surf="timber", b=.007, wob=0, keep=not k.far); k.box(.016, .085, .108, woodL, BX - .118, .345, BZ, surf="timber", b=.006, wob=0, rz=.22); k.tube([(BX + .098, .400, BZ - .088), (BX + .098, .400, BZ + .088)], .0085, "#8A4A38", 6); k.tube([(BX + .050, .205, BZ - .105), (BX + .050, .205, BZ + .105)], .0085, "#8A4A38", 6)
    k.anim("vogel", "sway", "z", 1.3, .10); k.anchor("seat", BX - .03, .354, BZ, PI / 2); k.block(BX - .10, BX + .10, BZ - .06, BZ + .06)
    # the name on two round posts, a bench for the parents, a tree, a fence behind
    k.box(.60, .165, .014, wood, TX, 1.085, TZ + t + .024, surf="planks", b=.004, keep=True); k.sign("spielplatz", TX, 1.168, .56, TZ + t + .031)
    k.bench(1.24, -.38, -PI / 2, .54, "#8A6440"); bike(k, -1.425, -.56, PI / 2, "#A0524A", .10, ()); yardtree(k, 1.16, -.76, 2.3, .50, .055, .50, 7, 84, pics=("birch", "linden"), seed=9)
    for x0, x1, n in ((-.32, .20, 6), (.72, 1.42, 8)):
        if k.far: k.pic((x0 + x1) / 2, .02, x1 - x0 + .04, .33, "rail", -.915, creme, "cut", crop=(0, 0, min(1, (x1 - x0) / .66), 1), two=True); continue
        for y in (.10, .27): k.bar((x0 - .02, y, -.912), (x1 + .02, y, -.912), .022, .014, creme, "painted", (0, 1, 0), .003, keep=True)
        for i in range(n if not k.far else 0): x = x0 + (x1 - x0) * i / (n - 1); k.bar((x, .02, -.926), (x + k.R.uniform(-.006, .006), .335 + .018 * (i % 3 == 1), -.926), .036, .013, creme, "painted", (0, 0, 1), .004, caps="flat")
    k.tufts([(-1.45, .30), (1.44, -.92), (-1.42, -.93), (.52, .93), (1.42, .96), (.18, -.80), (.75, -.80), (-.62, .20), (1.44, .0)])
