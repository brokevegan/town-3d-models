"""The homes and the public houses: fachwerk, altbau, bungalow, stadtvilla, wohnhaus, wohnhaus2, rathaus, bahnhof, buecherei, and the
building site. The first part of the file holds small helpers (hedge, fence, little tree, climbing plants, firewood, bicycle ...) that are
cheaper in triangles than the big parts of the kit; every house below is one function."""
import random
from contextlib import contextmanager, nullcontext
from registry import asset
from kit import *
from models_trees import pathway, along

SAND, SAND2, OAK, OAK2, LIME = "#EDE7DC", "#D9CDB8", "#4C382B", "#6A4E39", "#EDE6D6"   # the stone colours are tints: ashlar is beige by itself

# ---------- helpers ----------
def lite(k, p, q, w, h, color, surf="timber", up=(0, 0, 1), hide="", keep=False, grid=0):
    """A sharp-edged beam (12 triangles): for everything nobody looks at closely."""
    k.bar(p, q, w, h, color, surf, up, 0, 0, 9, hide, True, keep, 1, grid)
def head(k, x, y, z0, z1, color=OAK, w=.055, h=.062):
    """The end of a beam that sticks out of a wall (in the frame of the wall)."""
    k.bar((x, y, z0), (x, y, z1), w, h, color, "timber", (0, 1, 0), .006, 0, 9, "-x", "flat")
def tim(k, p, q, w=.046, t=.013, color=OAK, z=0):
    """One beam of a timber frame that ends at other beams (no end faces: half the triangles of k.timber). Thin ones vanish far away."""
    L = math.dist(p, q)
    if abs(p[0] - q[0]) > .02 and abs(p[1] - q[1]) > .02: u = ((q[0] - p[0]) / L * .022, (q[1] - p[1]) / L * .022); p, q, t = (p[0] - u[0], p[1] - u[1]), (q[0] + u[0], q[1] + u[1]), t * .74   # braces run in under the posts and rails
    w *= 1 + (k.R.random() - .5) * .16; j = [(k.R.random() - .5) * .008 if k.near else 0 for _ in range(4)]
    if k.far:
        if w > .050 or L > .55: k._flat((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, L, w * 1.05, t, color, "timber", z, math.atan2(q[1] - p[1], q[0] - p[0]), False)
        return
    k.bar((p[0] + j[0], p[1] + j[1], z + t / 2), (q[0] + j[2], q[1] + j[3], z + t / 2), w, t, color, "timber", (0, 0, 1), min(.005, t * .4), .0026, .27, "-z", False, keep=True)
def tub(k, x, z, plant="daisy", s=1, y=0, color=CLAY):
    """A flower pot (about 110 triangles; the one of the kit has 250)."""
    if k.far: return
    k.lathe([(.044 * s, 0), (.060 * s, .074 * s), (.071 * s, .080 * s), (.070 * s, .100 * s), (.058 * s, .090 * s)], color, 11, x, y, z, cap=False, surf="plaster"); k.disc(.060 * s, "#FFFFFF", x, y + .090 * s, z, 8, surf="soil"); k.plant(plant, x, y + .085 * s, z, .20 * s, .20 * s, n=3)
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
def hedge(k, x0, x1, z0, z1, h=.30, pic="shrub", seed=1, tone=(.72, 1.02), size=.155, gap=.092):
    """A clipped hedge: a dark core and twigs that grow out of it on all sides."""
    r = random.Random(seed); w, d, xm, zm = x1 - x0, z1 - z0, (x0 + x1) / 2, (z0 + z1) / 2; k.block(x0, x1, z0, z1)
    c_ = .078 if min(w, d) > .11 else .05; 
    with k.having(ao=.62, dirt=0, moss=0): k.box(w - c_, h - .045, d - c_, "#E6EDD2", xm, 0, zm, surf="grass", b=.02, hide="-y", keep=True, wob=0)
    g = gap * (1, 1.75, 4)[k.lod]; s = size * (1, 1.6, 3)[k.lod]; mid = (xm, -.05, zm)
    for n, u, v, o in (((0, 0, 1), w, h, d / 2), ((0, 0, -1), w, h, d / 2), ((1, 0, 0), d, h, w / 2), ((-1, 0, 0), d, h, w / 2), ((0, 1, 0), w, d, h)):
        if k.far and n[1] == 0: continue
        nu, nv = max(1, round(u / g)), max(1, round(v / g)); U = (0, 0, 1) if n[0] else (1, 0, 0); V = (0, 0, 1) if n[1] else (0, 1, 0)
        for i in range(nu):
            for j in range(nv):
                a, b = (i + .2 + .6 * r.random()) / nu - .5, (j + .1 + .6 * r.random()) / nv - (.5 if n[1] else 0); q = add((xm, 0, zm), add(mul(U, a * u * .94), add(mul(V, b * v * .92), mul(n, o - .045)))); dd = norm(add(mul(n, .50), (r.uniform(-.55, .55), .55 + r.random() * .4, r.uniform(-.55, .55)))) if n[1] else norm(add(mul(n, .40), add(mul(U, r.uniform(-.16, .16)), (0, .75, 0)))); lit = .76 + .24 * min(1, q[1] / h)
                k.spray(add(q, mul(dd, -s * .24)), dd, s * r.uniform(.85, 1.2), pic, r.uniform(-.4, .4), .2, 1, mid, (.72 * lit, lit), f"leaf*{round(r.uniform(*tone), 2)}", (.05, .22), 1, .3)
def shrub(k, x, z, w=.26, h=.28, pic="shrub", n=15, y=0, seed=1, tone=(.8, 1.08)):
    """A loose bush: twigs from the ground, leaning outwards."""
    r = random.Random(seed); n = max(3, round(n * (1, .45, .2)[k.lod])); g = (1, 1.25, 1.7)[k.lod]
    for i in range(n): a = i * 2.39996 + r.random(); t = (i + .5) / n; inc = .15 + 1.05 * t; d = (math.sin(a) * math.sin(inc), math.cos(inc), math.cos(a) * math.sin(inc)); k.spray((x + d[0] * w * .10, y - .02, z + d[2] * w * .10), d, h * (1.12 - .30 * t) * g * r.uniform(.85, 1.1), pic, r.uniform(-.5, .5), .22, .95, (x, y + h * .30, z), (.42, 1), f"leaf*{round(r.uniform(*tone), 2)}", (.05, .5), soft=.5)
def boxball(k, x, z, r0=.10, y=0, seed=1, pic="shrub"):
    """A clipped ball of box."""
    r = random.Random(seed); k.ball(r0 * .82, "#D8E0C4", x, y + r0 * .92, z, seg=8 if not k.far else 9, surf="grass", keep=True); n = round(26 * (1, .4, .0)[k.lod])
    for i in range(n): c = 1 - 1.75 * (i + .5) / n; a = i * 2.39996; s = math.sqrt(1 - c * c); d = (s * math.sin(a), c, s * math.cos(a)); q = (x + d[0] * r0 * .55, y + r0 * .92 + c * r0 * .55, z + d[2] * r0 * .55); k.spray(q, norm(add(d, (0, .4, 0))), r0 * (1.05 if k.near else 1.5) * r.uniform(.8, 1.05), pic, r.uniform(-.6, .6), .3, 1, (x, y + r0 * .9, z), (.45, .75 + .25 * max(0, c)), f"leaf*{round(r.uniform(.72, 1.0), 2)}", (.02, .12), 1, .7)
def treelet(k, x, z, H=1.4, R=.42, seed=3, pics=("beech0", "linden"), n=60, size=.25, fruit=None, r0=.032, first=.40, tone=(.82, 1.12), bark="#FFFFFF", flat=.88):
    """A small garden tree (about 700 triangles near)."""
    r = random.Random(seed)
    with k.at(x, 0, z):
        k.block(-r0 * 1.3, r0 * 1.3, -r0 * 1.3, r0 * 1.3); P = pathway(r, (0, -.02, 0), (r.uniform(-.16, .16), 1, r.uniform(-.16, .16)), H * .74, 6, .3, .4); k.tube(P, [r0 * (1.25, 1, .92, .80, .62, .42, .2)[i] for i in range(7)], bark, 7, "bark", keep=True)
        c = (P[4][0], H - R * flat, P[4][2])
        for i in range(6 if not k.far else 0): p, _ = along(P, min(.97, first / .74 + (.95 - first / .74) * i / 5)); a = i * 2.4 + seed; e = add(c, (math.sin(a) * R * .62, R * flat * (-.45 + .16 * i), math.cos(a) * R * .62)); e = (e[0], max(e[1], p[1] + R * .25), e[2]); k.tube([p, add(lerp(p, e, .5), (0, R * .05, 0)), e], [r0 * .46, r0 * .30, r0 * .12], bark, 5, "bark")
        if k.far: k.ball(R * .62, "#5E7D3A", *c, sy=flat, seg=16, surf="plaster", keep=True, rough=.14)
        m = max(6, round(n * (1, .42, .22)[k.lod])); g = (1, 1.4, 1.8)[k.lod]; ph = [r.uniform(0, 6) for _ in range(3)]
        for i in range(m):
            v = 1 - 1.72 * (i + .5) / m; a = i * 2.39996; s = math.sqrt(max(0, 1 - v * v)); lump = 1 + .17 * math.sin(2 * a + ph[0] + 3 * v) + .10 * math.sin(3 * a + ph[1]); f = r.uniform(.42, .78) * lump; q = add(c, (s * math.sin(a) * R * f, v * R * flat * f, s * math.cos(a) * R * f)); d = norm((s * math.sin(a) + r.uniform(-.4, .4), v * .8 + .25 + r.uniform(-.3, .3), s * math.cos(a) + r.uniform(-.4, .4))); e = min(1, f / .85)
            k.spray(add(q, mul(d, -size * .25 * g)), d, size * g * r.uniform(.85, 1.15), pics[i % len(pics)], r.uniform(0, 6.28), r.uniform(.1, .3), 1, c, (.34 + .3 * e, .62 + .30 * e + .08 * v), f"leaf*{round(r.uniform(*tone), 2)}", (.2, .6), None if k.near else 1, .55)
        if fruit and not k.far:
            for i in range(7 if k.near else 3): a = i * 2.39996 + 1; v = .35 - .13 * i; s = math.sqrt(1 - v * v); k.ball(fruit[1], fruit[0], c[0] + s * math.sin(a) * R * .90, c[1] + v * R * flat, c[2] + s * math.cos(a) * R * .90, seg=6, keep=True)
def pickets(k, a, b, h=.33, color="#A2978A", gap=.084, posts=(1, 1), w=.047, seed=1):
    """A garden fence of split pales between two points (about 220 triangles per unit)."""
    r = random.Random(seed); L = math.dist(a, b); ry = -math.atan2(b[1] - a[1], b[0] - a[0]); n = max(2, round(L / (gap * (1, 1, 1.9)[k.lod]))); w = w * (1, 1.06, 1.7)[k.lod]; S = .7
    with k.at(a[0], 0, a[1], ry=ry):
        k.block(0, L, -.03, .03)
        for y in (.085, h * .70): lite(k, (0, y, -.014), (L, y, -.014), .016, .028, color + "*.86" if color[0] != "#" else color, "timber", (0, 1, 0), keep=not k.far)
        for i in range(n):
            x = L * (i + .5) / n; hh = h * r.uniform(.94, 1.05); ww = w * r.uniform(.86, 1.12); t = .012; o = r.random() * 9; F = [(-ww / 2, .02), (ww / 2, .02), (ww / 2, hh - ww * .5), (0, hh), (-ww / 2, hh - ww * .5)]; tn = f"{color}*{round(r.uniform(.82, 1.12), 2)}"
            with k.at(x, 0, 0, rz=r.uniform(-.03, .03)):
                U = [(p[1] / S + o, p[0] / S + o) for p in F]
                if not k.near: k.poly([(*p, 0) for p in F] if k.lod == 1 else [(*F[0], 0), (*F[1], 0), (ww / 2, hh, 0), (-ww / 2, hh, 0)], U if k.lod == 1 else U[:4], tn, "timber", (0, 0, 1), two=True); continue
                k.poly([(*p, t / 2) for p in F], U, tn, "timber", (0, 0, 1), wear=.2); k.poly([(*p, -t / 2) for p in F[::-1]], U[::-1], tn, "timber", (0, 0, -1), wear=.2)
                for p, q in zip(F[1:], F[2:] + F[:1]): k.poly([(*p, t / 2), (*p, -t / 2), (*q, -t / 2), (*q, t / 2)], [(p[1] / S + o, 0), (p[1] / S + o, .02), (q[1] / S + o, .02), (q[1] / S + o, 0)], tn, "timber", norm((q[1] - p[1], p[0] - q[0], 0)), wear=.8)
        for i, x in enumerate((0, L)):
            if posts[i]: k.box(.050, h * 1.12, .050, color, x, 0, -.02, surf="timber", vert=True, b=.007, wob=0, keep=not k.far, seg=9)
def plate(k, x, y, n, z=0):
    """A blue enamel house number."""
    if not k.near: return
    SEG = {"1": [(0, 0, 0, 2), (0, 2, -.45, 1.5)], "2": [(-.5, 1.6, 0, 2), (0, 2, .5, 1.5), (.5, 1.5, -.5, 0), (-.5, 0, .5, 0)], "3": [(-.5, 2, .5, 2), (.5, 2, 0, 1.1), (0, 1.1, .5, .5), (.5, .5, 0, 0), (0, 0, -.5, .2)], "4": [(.2, 0, .2, 2), (.2, 2, -.5, .7), (-.5, .7, .6, .7)], "5": [(.5, 2, -.4, 2), (-.4, 2, -.45, 1.15), (-.45, 1.15, .5, .7), (.5, .7, .1, 0), (.1, 0, -.5, .15)], "7": [(-.5, 2, .5, 2), (.5, 2, -.1, 0)], "8": [(-.4, 1.6, .4, .5), (.4, 1.6, -.4, .5), (-.4, 1.6, 0, 2), (0, 2, .4, 1.6), (-.4, .5, 0, 0), (0, 0, .4, .5)], "9": [(.4, 1.5, 0, 2), (0, 2, -.4, 1.5), (-.4, 1.5, 0, 1), (0, 1, .4, 1.5), (.4, 1.5, .1, 0)]}
    s = .0165; w = .040 + .026 * len(n); k.plaque(x, y, w, .062, .006, "#2F4E7C", z=z, b=.004, wob=0)
    with k.having(finish="varnish"):
        for i, c in enumerate(n):
            cx = x + (i - (len(n) - 1) / 2) * .026
            for a, b, c_, d in SEG[c]: p, q = (cx + a * s * .55, y - s + b * s), (cx + c_ * s * .55, y - s + d * s); u = norm((q[1] - p[1], p[0] - q[0], 0)); e = .0028; k.poly([(p[0] - u[0] * e, p[1] - u[1] * e, z + .0072), (p[0] + u[0] * e, p[1] + u[1] * e, z + .0072), (q[0] + u[0] * e, q[1] + u[1] * e, z + .0072), (q[0] - u[0] * e, q[1] - u[1] * e, z + .0072)], [(0, 0), (.02, 0), (.02, .02), (0, .02)], "#F4F1E8", "painted", (0, 0, 1), ao=1)
def letterbox(k, x, y, color="#4B5A50", news=True):
    """A letter box on the wall with a rolled newspaper."""
    k.plaque(x, y, .105, .125, .046, color, b=.006, wob=0, vert=False); k.bar((x, y + .062, .024), (x, y + .072, .030), .118, .060, color, "painted", (0, 0, 1), .003, 0, 9, caps="flat"); k.plaque(x, y + .034, .070, .010, .004, "#1E2220", z=.046, slim=True)
    if news: k.tube([(x - .052, y - .080, .030), (x + .052, y - .080, .030)], .013, "#D9D5C8", 7, "plaster"); k.tube([(x, y - .080, .030), (x + .004, y - .080, .030)], .0138, "#B5483C", 7)
def woodpile(k, x0, x1, y0, h, z=0, seed=1):
    """Stacked firewood: the ends of the logs, round and split (in the frame of a wall)."""
    r = random.Random(seed); s = (.062, .11, .2)[k.lod]; rows = max(1, round(h / (s * .86))); cols = max(1, round((x1 - x0) / s)); k.poly([(x0, y0, z - .02), (x1, y0, z - .02), (x1, y0 + h * .97, z - .02), (x0, y0 + h * .97, z - .02)], [(0, 0), (.5, 0), (.5, .5), (0, .5)], "#4A3A2E", "timber", (0, 0, 1), ao=.3)
    for j in range(rows):
        for i in range(cols):
            x = x0 + (x1 - x0) * (i + .5 + (.25 if j % 2 else -.25)) / cols; y = y0 + h * (j + .5) / rows; zz = z + r.uniform(-.012, .014); q = r.random(); m = 3 if q < .25 else 4 if q < .4 else 6; ra = s * .53 * (1.12 if m < 6 else 1) * r.uniform(.86, 1.06); a0 = r.random() * 6; P = [(x + math.cos(a0 + 6.2832 * t / m) * ra * r.uniform(.9, 1.05), y + math.sin(a0 + 6.2832 * t / m) * ra * .95) for t in range(m)]; o = r.random() * 3
            k.poly([(*p, zz) for p in P], [(p[0] * 1.2 + o, p[1] * 1.2 + o) for p in P], ("#C8A274", "#B98F62", "#A98259", "#CDB08A")[int(r.random() * 4)], "timber", (0, 0, 1), wear=.6, ao=.92)
            if k.near:
                for p, q in zip(P, P[1:] + P[:1]):
                    if p[0] > q[0]: k.poly([(*p, zz), (*p, zz - .03), (*q, zz - .03), (*q, zz)], [(0, 0), (.06, 0), (.06, .05), (0, .05)], "#7A614A", "bark", norm((q[1] - p[1], p[0] - q[0], 0)), ao=[.7, .25, .25, .7])
def stool(k, x, z, w=.40, ry=0, color="#8B7B69", h=.172):
    """A plain garden bench: one thick board on two legs."""
    with k.at(x, 0, z, ry=ry):
        for s in (-1, 1): k.box(.040, h - .024, .12, color, s * (w / 2 - .055), 0, 0, surf="timber", vert=True, b=.005, wob=0, seg=9, keep=not k.far)
        k.box(w, .028, .150, color, 0, h - .026, 0, surf="timber", b=.007, keep=True); k.block(-w / 2, w / 2, -.075, .075); k.anchor("seat", -w * .22, h + .004, .02); k.anchor("seat", w * .22, h + .004, .02)
def bucket(k, x, y, z, s=1, color=ZINC, water=False):
    k.lathe([(.036 * s, 0), (.050 * s, .075 * s), (.053 * s, .078 * s), (.050 * s, .080 * s), (.047 * s, .070 * s)], color, 12, x, y, z, cap=False); k.disc(.046 * s, "#5E7F86" if water else "#3A3B3D", x, y + .058 * s, z, 10, surf="painted")
    if k.near: k.tube([(x - .051 * s, y + .076 * s, z), (x - .036 * s, y + .108 * s, z + .012), (x, y + .122 * s, z + .016), (x + .036 * s, y + .108 * s, z + .012), (x + .051 * s, y + .076 * s, z)], .0028, IRON, 4)
def wateringcan(k, x, z, ry=0, color="#6E8577", y=.018):
    if k.far: return
    with k.at(x, y, z, ry=ry): k.lathe([(.040, 0), (.042, .004), (.040, .072), (.034, .080), (.028, .082)], color, 12, surf="metal"); k.tube([(.034, .022, 0), (.074, .060, 0), (.104, .098, 0)], [.009, .007, .006], color, 6, "metal"); k.lathe([(.006, 0), (.017, .014)], color, 8, .104, .096, 0, surf="metal"); k.tube([(-.036, .030, 0), (-.066, .052, 0), (-.058, .092, 0), (-.018, .104, 0), (.016, .084, 0)], .0040, color, 5, "metal")
def barrel(k, x, z, r=.095, h=.26, y=0, color="#7A5B40", water=True):
    """A rain barrel with iron hoops under a downpipe."""
    k.block(x - r, x + r, z - r, z + r); k.lathe([(r * .84, 0), (r * .97, h * .28), (r, h * .5), (r * .97, h * .75), (r * .86, h), (r * .78, h), (r * .78, h - .03)], color, 14, x, y, z, surf="planks", cap=False, keep=True); k.disc(r * .80, "#48605F", x, y + h - .025, z, 12, surf="painted") if water else None
    for q, m in ((.14, .905), (.86, .925)): k.lathe([(r * m + .004, 0), (r * m + .006, .016)], IRON, 14, x, y + h * q, z, cap=False)
def bike(k, x, z, ry=0, color="#4C6E72", lean=.12):
    """A town bicycle leaning on something."""
    if k.far: return
    with k.at(x, 0, z, ry=ry, rx=-lean):
        R, a, b = .108, -.165, .165
        for c in (a, b): k.pic(c, .012, R * 2, R * 2, "wheel", 0, surf="cut", two=True, n=(0, 0, 1))
        J = dict(hub=(a, R + .012), cr=(-.045, .095), seat=(-.075, .262), head=(.105, .268), fork=(.112, .235), front=(b, R + .012)); T_ = lambda p, q, r=.0058, c=color: k.tube([(*J[p], 0), (*J[q], 0)], r, c, 6)
        T_("cr", "seat"); T_("cr", "fork", .0066); T_("seat", "fork"); T_("hub", "cr", .004); T_("hub", "seat", .004); T_("head", "front", .0052)
        k.tube([(-.078, .262, 0), (-.084, .298, 0)], .0045, ZINC, 5); k.ball(.026, "#4A3427", -.090, .305, 0, sx=1.35, sy=.42, sz=.75, seg=8, keep=k.near); k.tube([(.105, .268, 0), (.098, .312, 0)], .0045, ZINC, 5); k.tube([(.055, .318, -.052), (.092, .322, -.040), (.100, .314, 0), (.092, .322, .040), (.055, .318, .052)], .0052, ZINC, 5)
        k.lathe([(.022, 0), (.022, .004)], IRON, 10, -.045, .095, 0); k.tube([(-.045, .095, -.022), (-.045, .095, .022)], .004, IRON, 4)
        k.box(.115, .060, .080, "#A98556", .150, .262, 0, surf="straw", b=.006)   # a basket at the front
def flat(k, pts, color, surf="painted", n=None, **o):
    """One flat piece given by its corners; the surface lies on it from its own plane."""
    a, b, c = pts[0], pts[1], pts[-1]; X = norm(sub(b, a)); N = norm(cross(sub(b, a), sub(c, a))); Y = cross(N, X); S = LAYERS[surf]["size"]; k.poly(pts, [(dot(sub(p, a), X) / S, dot(sub(p, a), Y) / S) for p in pts], color, surf, n or N, **o)
def joists(k, x0, x1, y, z0, z1, n, color=OAK, w=.055, h=.060):
    """A row of beam ends that carry a storey standing out, with the boards between them seen from below."""
    if k.near: [head(k, x0 + (x1 - x0) * i / (n - 1), y, z0, z1, color, w, h) for i in range(n)]
    elif not k.far: lite(k, (x0, y, z1 - .02), (x1, y, z1 - .02), .03, h, color, up=(0, 1, 0), keep=True)
    S = .8; k.poly([(x0 - .05, y + h / 2, z0), (x1 + .05, y + h / 2, z0), (x1 + .05, y + h / 2, z1), (x0 - .05, y + h / 2, z1)], [(x0 / S, 0), (x1 / S, 0), (x1 / S, .1), (x0 / S, .1)], OLDWOOD, "planks", (0, -1, 0), ao=.35)

# ---------- cheaper versions of kit parts (large houses would need 35,000 triangles with the full ones) ----------
@contextmanager
def low(k, lod=1):
    """Everything inside is drawn as it looks from farther away: for sides hardly anybody sees."""
    old = (k.lod, k.near, k.far); l = max(lod, k.lod); k.lod, k.near, k.far = l, l == 0, l == 2; yield; k.lod, k.near, k.far = old
def slab(k, w, h, d, color, x=0, y=0, z=0, surf="ashlar", b=.007, hide="", vert=False, keep=False, wob=0, grid=0, seg=9):
    """Like k.box, with rounded edges but flat ends (28 triangles instead of 60 to 110)."""
    ax = "y" if vert else max((("x", w), ("z", d), ("y", h)), key=lambda t: t[1])[0]; hid = [hide[i:i + 2] for i in range(0, len(hide), 2)]
    P, up, dims, names = {"x": (((x - w / 2, y + h / 2, z), (x + w / 2, y + h / 2, z)), (0, 1, 0), (d, h), {"x": ("x", 1), "y": ("z", 1), "z": ("y", -1)}), "y": (((x, y, z), (x, y + h, z)), (0, 0, 1), (w, d), {"y": ("x", 1), "z": ("z", 1), "x": ("y", 1)}), "z": (((x, y + h / 2, z - d / 2), (x, y + h / 2, z + d / 2)), (0, 1, 0), (w, h), {"z": ("x", 1), "y": ("z", 1), "x": ("y", 1)})}[ax]
    fl = lambda q, sg: q if sg > 0 else ("-" if q == "+" else "+"); k.bar(P[0], P[1], dims[0], dims[1], color, surf, up, b, wob, seg, "".join(fl(q[0], names[q[1]][1]) + names[q[1]][0] for q in hid), "flat", keep, 1, grid)
def tor(k, *a, **o):
    """k.door; far away it stands a little more in front of the wall, which is one large and not quite even face there."""
    k.has_door = k.far
    with k.at(0, 0, .012 if k.far else 0): return k.door(*a, **o)
def wand(k, *a, detail=None, **o):
    """k.wall with a wider net in the middle distance; far away a wall with a door is laid in four or six pieces, so that it bulges with its door."""
    if k.far and getattr(k, "has_door", False):
        k.has_door = False; x0, x1, y0, y1, *r = a; holes = r.pop(1) if len(r) > 1 else o.pop("holes", ()); g = o.pop("gable", None); o = {**o, "corners": 0}; ny = max(2, round((y1 - y0) / .65))
        for i in range(ny):
            for j in range(2): k.wall(x0 + (x1 - x0) * j / 2, x0 + (x1 - x0) * (j + 1) / 2, y0 + (y1 - y0) * i / ny, y0 + (y1 - y0) * (i + 1) / ny, *r, holes=() if i or j else holes, **o)
        if g: k.wall(x0, x1, y1, y1, *r, gable=g, **o)
        return
    k.wall(*a, detail=1.6 if k.lod == 1 else detail, **o)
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
        k.pane(H, look, d + .003, finish=finish); fl = lambda xm, ym, ww, hh, z, c, sf="painted", v=None: k._flat(xm, ym, ww, hh, z, c, sf, d, 0, hh > ww if v is None else v)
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
            if arch: k.arc(x, Y1, X + tw / 2, arch + tw / 2, tw, .016, trim, surf=ts, n=7 if k.near else 5); k.plaque(x, y + h + tw * .5, tw * 1.2, tw * 1.7, .026, trim, surf=ts, b=0, slim=True) if k.near else None
            elif k.near: k.bar((x - X - tw - .012, y + h + tw * .6, .011), (x + X + tw + .012, y + h + tw * .6, .011), tw * 1.25, .022, trim, ts, (0, 0, 1), .006, 0, 9, "-z", "flat", True)
            else: k._flat(x, y + h + tw * .6, w + tw * 2 + .024, tw * 1.25, .020, trim, ts, 0, 0, False)
        if hood: slab(k, w + .13, .026, .055, trim or sill, x, y + h + tw * 1.15, .024, ts, hide="-z") if k.near else k._flat(x, y + h + tw * 1.6, w + .13, .03, .05, trim or sill, ts, 0, 0, False)
        if box: k.flowerbox(x, y - .012, w + .05, box)
        if sill and k.lod == 1: k._flat(x, y - .012, w + .07 + (tw * 2 if trim else 0), .036, .030, sill, "timber" if sill[0] == "#" and lum(sill) < .30 else "ashlar", 0, 0, False)
        elif sill: e = .035 + (tw if trim else 0); k.bar((x - X - e, y - .012, .014), (x + X + e, y - .012, .014), .075, .028, sill, "timber" if sill[0] == "#" and lum(sill) < .30 else "ashlar", norm((0, 1, .10)), .006 if k.near else 0, 0, 9, "", "flat" if k.near else True, True)
        if shutters:
            for s in (-1, 1): k.shutter(x + s * (X + (tw if trim else .006)), y - .004, s * w * .5, Y1 - y + .008 + arch * .5, shutters, leaf)
    H["make"] = make; return H
def tuer(k, x, y, w, h, color="door", trim=None, frame=OAK, step=True, arch=0, tw=.036, straps=True):
    """A plain door of boards for a back or side entrance (about 100 triangles; the front door comes from the kit and opens)."""
    H = dict(x=x, y=y, w=w, h=h, depth=.055, arch=arch, open_bottom=True); k.has_door = k.far
    def make(k):
        X, Y1 = w / 2, y + h - arch; S = LAYERS["planks"]["size"]; o = math.floor(k.R.random() * 12) / 12; z = -.055 if not k.far else .024; N = 6
        pts = [(x - X, y), (x + X, y), (x + X, Y1)] + [(x + X * math.cos(math.pi * i / N), Y1 + arch * math.sin(math.pi * i / N)) for i in range(1, N)] * (arch > 0) + [(x - X, Y1)]
        k.poly([(*p, z) for p in pts], [(p[1] / S, -p[0] / S + o) for p in pts], color, "planks", (0, 0, 1))
        if not k.far:
            for s in (-1, 1): k.bar((x + s * (X - .010), y, z + .012), (x + s * (X - .010), Y1, z + .012), .020, .024, frame, "timber", (0, 0, 1), 0, 0, 9, "-z", False, True)
            if straps:
                for q in (.16, .80): k.bar((x - X * .85, y + (h - arch) * q, z + .004), (x + X * .5, y + (h - arch) * q, z + .004), .016, .008, IRON, "metal", (0, 0, 1), 0, 0, 9, "-z", True)
            if k.near: k.box(.016, .060, .006, IRON, x + X * .74, y + (h - arch) * .46, z + .003, b=0, surf="metal"); k.tube([(x + X * .74, y + (h - arch) * .53, z + .004), (x + X * .74, y + (h - arch) * .53, z + .024), (x + X * .46, y + (h - arch) * .53, z + .026)], .0045, IRON, 5)
            if trim:
                ts = "timber" if lum(trim) < .30 else "ashlar"
                for s in (-1, 1): k.bar((x + s * (X + tw / 2), y, .009), (x + s * (X + tw / 2), Y1, .009), tw, .018, trim, ts, (0, 0, 1), .005, 0, 9, "-z", False, True)
                if arch: k.arc(x, Y1, X + tw / 2, arch + tw / 2, tw, .018, trim, surf=ts, n=7)
                else: k.bar((x - X - tw - .01, y + h + tw * .6, .011), (x + X + tw + .01, y + h + tw * .6, .011), tw * 1.25, .024, trim, ts, (0, 0, 1), .006, 0, 9, "-z", "flat", True)
        if step: slab(k, w + .12, .040, .15, "#FFFFFF", x, y - .042, .055, hide="-y", b=.010, keep=not k.far)
    H["make"] = make; return H
def roof2(k, *a, **o):
    """k.gable with a simple back slope."""
    n = [0]; full = Kit.slope
    def slope(*q, **p):
        n[0] += 1
        if n[0] == 2:
            with low(k): full(k, *q, **p)
        else: full(k, *q, **p)
    k.slope = slope; k.gable(*a, **o); del k.slope
def gaube(k, x, y, z, w, h, d, wall, roof, look=0, face=0, rise=None, trim=None, frame="#E9E3D4", surf="plaster", **o):
    """A dormer with a cheap window."""
    with k.at(x, y, z, ry=face):
        r = rise or w * .48; wand(k, -w / 2, w / 2, 0, h, wall, [fen(k, 0, h * .18, w * .58, h * .66, look, frame=frame, depth=.03, trim=trim, **o)], gable=(0, h + r, w / 2), ground=False, detail=.6, surf=surf, corners=0); S = LAYERS[surf]["size"]
        for s in (-1, 1): p = [(s * w / 2, 0, 0), (s * w / 2, 0, -d), (s * w / 2, h, -d), (s * w / 2, h, 0)]; p = p if s > 0 else p[::-1]; k.poly(p, [(-q[2] * s / S, q[1] / S) for q in p], wall, surf)
        k.gable(d, w, h, r, roof, over=.035, ends=.045, ridge="z", z=-d / 2, thick=.02, rafters=None, sag=0, gutter=False, barge=None)
        if not k.far:
            for s in (-1, 1): n = norm((r, w / 2, 0)); k.bar((s * (w / 2 + .032), h - .032 * r * 2 / w - .010, .040), (0, h + r - .010, .040), .034, .014, trim or "#E9E0CC", "timber" if trim and lum(trim) < .3 else "painted", (s * n[0], n[1], 0), 0, 0, 9, "", False, True)
def parkbench(k, x, z, ry=0, w=.60, color="#8A6440"):
    """A town bench: two cast-iron sides, slats (about 300 triangles)."""
    with k.at(x, 0, z, ry=ry):
        for s in (-1, 1):
            X = s * (w / 2 - .055)
            if not k.far: k.tube([(X, .016, .105), (X, .09, .094), (X, .160, .112)], .0095, IRON, 5, keep=True); k.tube([(X, .016, -.110), (X, .13, -.072), (X, .20, -.084), (X, .37, -.140)], .0090, IRON, 5, keep=True); k.tube([(X, .155, .112), (X, .152, -.074)], .008, IRON, 5)
            if k.near: k.tube([(X, .158, .110), (X, .236, .112), (X, .248, .04), (X, .240, -.094)], .0075, IRON, 5)
        for zz in ((-.042, .004, .050, .092) if k.near else (.024,)): k.bar((-w / 2, .168, zz), (w / 2, .168, zz), .040 if k.near else .17, .018, color, "timber", (0, 1, 0), .004 if zz > .06 else 0, 0, 9, "", "flat", True)
        for yy, zz in (((.245, -.088), (.305, -.107), (.357, -.124)) if k.near else ((.30, -.105),)): k.bar((-w / 2, yy, zz), (w / 2, yy, zz), .046 if k.near else .15, .016, color, "timber", (0, .30, 1), 0, 0, 9, "", "flat", True)
        k.block(-w / 2, w / 2, -.12, .10); k.anchor("seat", -w * .24, .177, .02); k.anchor("seat", w * .24, .177, .02)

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
                for a, b in G: k.slope((a, .035 * s, hw - .035), (b, .035 * s, hw - .035), (b, yc, zc), (a, yc, zc), color, thick, surf, hidden_under=True, edge=False)
                if cut: k.slope((-lx, yc, zc), (lx, yc, zc), (rx, rise, 0), (-rx, rise, 0), color, thick, surf, hidden_under=True)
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
        k.ridgetiles((-rx - .004, rise + thick * .8, 0), (rx + .004, rise + thick * .8, 0), color)
        if k.near and not cut: [k.ball(.038, color, q * (rx + .004), rise + thick * .8 - .002, 0, sx=.6, seg=8, surf="plaster") for q in (-1, 1)]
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
            for e, ye, j, sg in ((a, ya, i - 1, -1), (b, yb, i + 1, 1)):
                if k.near and abs(e - (x0 + bw * (i + (sg > 0)))) < 1e-6 and zb(j) < z: f = [(e, lo, z - dz), (e, lo, z), (e, ye, z), (e, ye, z - dz)]; f = f if sg > 0 else f[::-1]; k.poly(f, [(p[1] / S + o, p[2] / S) for p in f], f"{color}*{t}", "timber", (sg, 0, 0), wear=.4)
    for H in wins:
        if not k.far:
            xa, xb, ya, yb, d = H["x"] - H["w"] / 2, H["x"] + H["w"] / 2, H["y"], H["y"] + H["h"], -H["depth"]
            for f, nn in (([(xa, ya, .01), (xa, ya, d), (xa, yb, d), (xa, yb, .01)], (1, 0, 0)), ([(xb, ya, d), (xb, ya, .01), (xb, yb, .01), (xb, yb, d)], (-1, 0, 0)), ([(xa, yb, d), (xb, yb, d), (xb, yb, .01), (xa, yb, .01)], (0, -1, 0)), ([(xa, ya, .01), (xb, ya, .01), (xb, ya, d), (xa, ya, d)], (0, 1, 0))): k.poly(f, [(0, 0), (.1, 0), (.1, .3), (0, .3)], color, "timber", nn, ao=.55)
        H["make"](k)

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
    if not k.far: [k.cyl(.032, .026, .085, CLAY, x + (i - (pots - 1) / 2) * w * (.55 if pots == 2 else .36) * (1 if d <= w or pots > 1 else 0), y + h, z, 9, keep=True) for i in range(pots)]
    if smoke: k.anchor("smoke", x, y + h + .12, z)
def cornerstones(k, x, y0, y1, side=1, h=.165, w=.15, t=.012, color=SAND, surf="ashlar"):
    """Corner stones up the edge of a wall (10 triangles each); do it on both faces. side 1: the wall lies to the left of x."""
    if k.far: return
    h *= (1, 1.9)[k.lod]; n = max(1, round((y1 - y0) / h)); hh = (y1 - y0) / n; f = abs(k.m.X[0]) > .5
    for i in range(n):
        ww = w * (.62 if (i % 2 == 0) == f else 1) * (1 + (k.R.random() - .5) * .12); xm, ym = x - side * (ww / 2 - t), y0 + hh * (i + .5)
        if k.near: k.bar((xm - ww / 2, ym, t / 2), (xm + ww / 2, ym, t / 2), hh - .004, t, color, surf, (0, 0, 1), 0, 0, 9, "-z")
        else: k._flat(xm, ym, ww, hh - .006, t, color, surf, 0, 0, False)
def course(k, x0, x1, y, h=.045, d=.036, color=SAND, z=0, surf="ashlar", b=.007):
    """A band of stone along a wall."""
    if k.far: k._flat((x0 + x1) / 2, y, x1 - x0, h, z + d, color, surf, 0, 0, False); return
    k.bar((x0, y, z + d / 2), (x1, y, z + d / 2), h, d, color, surf, (0, 0, 1), b, 0, 9, "-z", "flat" if k.near else True, keep=True)
def ironrail(k, a, b, y, h=.17, color=IRON):
    """A forged railing between two points (x, z): a cut-out picture with a real hand rail and feet."""
    L = math.dist(a, b); u = L / (h * 2); ry = -math.atan2(b[1] - a[1], b[0] - a[0])
    with k.at(a[0], y, a[1], ry=ry):
        m = max(1, round(u / (3 if k.far else 1))); w = L / m
        for i in range(m): k.pic(w * (i + .5), 0, w, h, "rail", 0, "#4A4C50", "cut", (0, 0, 1, 1), two=True, n=(0, 0, 1))
        k.bar((-.006, h, 0), (L + .006, h, 0), .016, .010, color, "metal", (0, 1, 0), .002, 0, 9, caps="flat", keep=not k.far)
def lamppost(k, x, z, h=1.35, y=.016):
    """A street lamp like the one of the town, simpler."""
    k.block(x - .05, x + .05, z - .05, z + .05)
    if k.far: k.tube([(x, y, z), (x, y + h - .1, z)], .02, IRON, 3, keep=True); k.lathe([(.05, 0), (.07, .12), (.01, .22)], "#D9CBA0", 11, x, y + h - .11, z, keep=True, surf="painted"); k.anchor("light", x, y + h - .03, z); return
    k.lathe([(.060, 0), (.056, .03), (.036, .10), (.022, .17), (.015, .40), (.012, h - .20), (.018, h - .17), (.010, h - .12)], IRON, 9, x, y, z, keep=True); k.tube([(x - .07, y + h - .25, z), (x + .07, y + h - .25, z)], .005, IRON, 5); k.lantern(x, y + h - .115, z, 1.35); k.anchor("light", x, y + h - .03, z)
def oct_(k, prof, color, x=0, y=0, z=0, surf="metal", n=8, **o):
    """An eight-sided turned shape (the same eight sides at every distance)."""
    prof = prof if k.near or len(prof) < 4 else [prof[0]] + prof[1:-1][1::2 if k.lod == 1 else 5] + [prof[-1]]; k.lathe(prof, color, (n if not k.far else 6) / (1, .55, .36)[k.lod], x, y, z, surf=surf, smooth="facet", start=math.pi / (8 if not k.far else 6), keep=True, **o)
def cloth(k, w, h, colors, amp=.020, seed=0, z=0):
    """A hanging flag in upright stripes: its top edge from (0, 0) to (w, 0), falling to -h, in soft folds."""
    r = random.Random(seed); ph = r.uniform(0, 6); cols, rows = ((3 * len(colors) + (len(colors) % 2), 6), (len(colors) * 2, 3), (len(colors), 1))[k.lod]; S = LAYERS["painted"]["size"]
    g = lambda u, v: amp * (.25 + v) * (math.sin(u * 5.6 + ph + v * 2.2) + .5 * math.sin(u * 11 - v * 3.1 + ph)); P = lambda u, v: (u * w * (1 - .06 * v), -v * h - .012 * math.sin(u * 3.1), z + g(u, v))
    def N(u, v): a, b = sub(P(u + .02, v), P(u - .02, v)), sub(P(u, v - .02), P(u, v + .02)); return norm(cross(a, b))
    for i in range(cols):
        c = colors[min(len(colors) - 1, int((i + .5) / cols * len(colors)))]
        for j in range(rows): q = [(i / cols, (j + 1) / rows), ((i + 1) / cols, (j + 1) / rows), ((i + 1) / cols, j / rows), (i / cols, j / rows)]; k.poly([P(*t) for t in q], [(t[0] * w / S, -t[1] * h / S) for t in q], c, "painted", [N(*t) for t in q], two=True)

# ---------- the player's own house, first style ----------
@asset("fachwerk", 2, 2, "homes", seed=12, colors=dict(wall="#E9DFC9", roof="#97523D", door="#46614F"))
def fachwerk(k):
    """A half-timbered house with its gable to the street: a stone ground floor, an upper floor that stands out on its beams, a steep roof."""
    Z, gw, gd, w, d, P, H1, H2, rise = -.20, 1.20, 1.10, 1.34, 1.24, .12, .93, 1.82, 1.04; Ht = H1 + .034; f0, f = Z + gd / 2, Z + d / 2; T_ = lambda *a, **o: tim(k, *a, **o)
    k.patch([(-.42, .98), (-.03, .98), (-.02, f0 - .02), (-.44, f0 - .02)], "paving"); k.plinth(gw, gd, P, z=Z)
    win = dict(frame="#EAE3D2", bars=(2, 1), sill=None, depth=.05)
    # ---- ground floor: rubble stone, a round-arched door
    with k.on("+z", f0):
        wand(k, -gw / 2, gw / 2, .10, Ht, BRICK, [tor(k, -.22, .075, .34, .78, "door", arch=.10, trim=SAND, frame=OAK, step=2, lamp=False, kind="board"), fen(k, .30, .42, .27, .36, 4, trim=SAND, bars=(2, 1), box="red", shutters="door")], surf="stonewall", ground=False, reveal=LIME)
        k.walllamp(-.49, .64); plate(k, .035, .66, "7"); climber(k, [(.56, .05), (.555, .55), (.52, .90)], "rose", .17, .070, .035, seed=3)
        joists(k, -gw / 2 + .03, gw / 2 - .03, H1 + .002, -.02, f - f0 + .012, 8)
    for s, face in ((1, "+x"), (-1, "-x")):
        with k.on(face, gw / 2, -s * Z):
            wand(k, -gd / 2, gd / 2, .10, Ht, BRICK, [fen(k, -.30, .42, .24, .34, 1, trim=SAND, bars=(2, 1))] if s > 0 else [fen(k, .02, .42, .26, .34, 0, trim=SAND, bars=(2, 1), shutters="door")], surf="stonewall", ground=False, reveal=LIME)
            joists(k, -gd / 2 + .06, gd / 2 - .06, H1 + .002, -.02, w / 2 - gw / 2 + .012, 6)
    with k.on("-z", -(Z - gd / 2)):
        wand(k, -gw / 2, gw / 2, .10, Ht, BRICK, [fen(k, -.30, .42, .24, .34, trim=SAND, bars=(2, 1)), tuer(k, .22, .06, .32, .74)], surf="stonewall", ground=False, reveal=LIME); joists(k, -gw / 2 + .03, gw / 2 - .03, H1 + .002, -.02, d / 2 - gd / 2 + .012, 8)
    # ---- upper floor: the timber frame
    y0, y1 = H1 + .032, H2; sy = y0 + .41
    def corner(x0, x1, lo, hi, flip=1):   # a leaning brace in a narrow panel
        a, b = (x0, x1) if flip > 0 else (x1, x0); T_((a, lo), (b, hi), w=.040)
    with k.on("+z", f):
        wand(k, -w / 2, w / 2, y0, y1, "wall", [fen(k, -.33, sy, .245, .34, 3, box="red", **win), fen(k, .33, sy, .245, .34, 0, box="red", **win), fen(k, 0, H2 + .20, .22, .28, 5, **win), fen(k, 0, H2 + .635, .13, .15, look="dark", frame=OAK, bars=(1, 1), sill=None, depth=.03)], gable=(0, y1 + rise, w / 2), ground=False, corners=.010)
        k.bar((-w / 2 - .030, y0 + .035, .015), (w / 2 + .030, y0 + .035, .015), .075, .030, OAK, "timber", (0, 0, 1), .005, .002, .27, "-z", "flat", keep=True); T_((-w / 2 - .010, y1 - .035), (w / 2 + .010, y1 - .035), w=.062, t=.016); T_((-w / 2, y1 + .035), (w / 2, y1 + .035), w=.062, t=.032)
        for x in (-.655, -.478, -.182, .182, .478, .655): T_((x, y0 + .07), (x, y1 - .065), w=.050)
        T_((0, y0 + .07), (0, y1 - .065), w=.054)
        for s in (-1, 1):
            T_((s * .182, sy - .02), (s * .478, sy - .02), w=.044, t=.016); T_((s * .182, sy + .362), (s * .478, sy + .362), w=.040)
            T_((s * .20, y0 + .08), (s * .46, sy - .045), w=.036); T_((s * .46, y0 + .08), (s * .20, sy - .045), w=.036, t=.015)     # St. Andrew's crosses under the windows
            T_((s * .175, y0 + .08), (s * .010, y0 + .56), w=.040); T_((s * .175, y1 - .075), (s * .010, y1 - .29), w=.036)       # the "wild man" in the middle
            T_((s * .640, y0 + .08), (s * .485, y0 + .62), w=.040)
            # the gable
            T_((s * .150, y1 + .066), (s * .150, y1 + .56), w=.044); T_((s * .400, y1 + .066), (s * .400, y1 + .375), w=.044); T_((s * .385, y1 + .075), (s * .170, y1 + .46), w=.036); T_((s * .535, y1 + .070), (s * .418, y1 + .255), w=.034)
            T_((s * .150, y1 + .60), (s * .030, y1 + .84), w=.034)
        T_((-.300, y1 + .565), (.300, y1 + .565), w=.050, t=.018); T_((-.150, y1 + .185), (.150, y1 + .185), w=.036, t=.016); T_((0, y1 + .80), (0, y1 + rise - .06), w=.040); T_((-.40, y1 + .30), (-.15, y1 + .30), w=.032); T_((.40, y1 + .30), (.15, y1 + .30), w=.032)
        for x, y in ((0, rise - .075), (-.335, rise * .5 - .060), (.335, rise * .5 - .060), (-.655, -.020), (.655, -.020)): head(k, x, y1 + y, -.02, .115, OAK, .056, .064)   # the purlins that carry the eaves of the gable
    for s, face in ((1, "+x"), (-1, "-x")):
        with k.on(face, w / 2, -s * Z):
            wand(k, -d / 2, d / 2, y0, y1, "wall", [fen(k, -.30, sy, .235, .31, 7 if s < 0 else 5, box="mix" if s < 0 else None, **win), fen(k, .30, sy, .235, .31, 0 if s < 0 else 1, **win)], ground=False, corners=.010); T_((-d / 2, y0 + .035), (d / 2, y0 + .035), w=.075, t=.030); T_((-d / 2, y1 - .10), (d / 2, y1 - .10), w=.052, t=.016)
            for x in (-.605, -.440, -.160, .160, .440, .605): T_((x, y0 + .07), (x, y1 - .12), w=.046)
            for q in (-1, 1): T_((q * .16, sy - .02), (q * .44, sy - .02), w=.040, t=.016); T_((q * .592, y0 + .08), (q * .447, y0 + .58), w=.036); T_((q * .18, y0 + .09), (q * .42, sy - .045), w=.034)
            T_((-.145, y0 + .08), (.145, y1 - .13), w=.038); T_((-.145, sy + .06), (.145, sy + .06), w=.034)
    with k.on("-z", -(Z - d / 2)):
        wand(k, -w / 2, w / 2, y0, y1, "wall", [fen(k, -.30, sy, .24, .32, 2, **win)], gable=(0, y1 + rise, w / 2), ground=False, corners=.010); T_((-w / 2, y0 + .035), (w / 2, y0 + .035), w=.075, t=.030); T_((-w / 2, y1), (w / 2, y1), w=.066, t=.026); T_((-.300, y1 + .565), (.300, y1 + .565), w=.050, t=.018)
        for x in (-.645, -.45, -.15, .15, .45, .645): T_((x, y0 + .07), (x, y1 - .03), w=.050)
        for s in (-1, 1): T_((s * .150, y1 + .03), (s * .150, y1 + .56), w=.044); T_((s * .400, y1 + .03), (s * .400, y1 + .375), w=.044); T_((s * .625, y0 + .08), (s * .47, y0 + .66), w=.040)
        T_((-.45, sy - .02), (.45, sy - .02), w=.040)
    # ---- the roof, a dormer to the garden side, the chimney
    roof2(k, d, w, y1, rise, "roof", ridge="z", z=Z, over=.125, ends=.125, barge=OAK2, rafters=OAK, rafter_gap=.21, sag=.034, pipes=[(d / 2 - .02, -y1 + .02)])
    gaube(k, -.475, y1 + .275, Z + .06, .34, .29, .36, "wall", "roof", trim=OAK, face=-math.pi / 2)
    schlot(k, .30, y1 + .42, Z - .28, .86, .17, pots=1)
    for z, s in ((f + .125, 1), (Z - d / 2 - .125, -1)): k.ball(.042, "roof", 0, y1 + rise + .012, z - s * .012, sz=.7, seg=8, surf="plaster") if k.near else None   # the last ridge tiles are closed
    # ---- the lean-to with the firewood, on the right side
    with k.on("+x", gw / 2, -Z):
        x0, x1 = -.06, .54; k.block(x0, x1, 0, .30); k.slope((x0 - .05, .60, .335), (x1 + .04, .60, .335), (x1 + .04, .83, .0), (x0 - .05, .83, .0), "#7D7163", .016, "shingle"); lite(k, (x0, .615, .275), (x1, .615, .275), .034, .038, OAK, keep=True)
        for x in (x0 + .02, x1 - .02): k.box(.040, .60, .040, OAK, x, 0, .275, surf="timber", vert=True, b=.005, wob=.002)
        for x in (x0 + .02, x1 - .02): lite(k, (x, .40, .275), (x + (.13 if x < .2 else -.13), .60, .275), .024, .024, OAK) if k.near else None
        woodpile(k, x0 + .05, x1 - .05, .015, .40, .205, 5); k.box(.05, .02, .19, OAK, x0 + .03, .0, .11, b=0, surf="timber"); k.box(.05, .02, .19, OAK, x1 - .03, .0, .11, b=0, surf="timber")
    # ---- the front garden: fence, flower bed, a well, a bench under the window
    pickets(k, (-.94, .94), (-.45, .94), seed=2); pickets(k, (-.01, .94), (.94, .94), seed=3); pickets(k, (.94, .92), (.94, .12), seed=4, posts=(0, 1)); hedge(k, -.97, -.84, -.62, .88, .31, seed=6)
    with k.at(-.44, 0, .955, ry=1.30): pickets(k, (0, 0), (.36, 0), .31, posts=(0, 0), seed=8)     # the gate stands open
    stool(k, .33, f0 + .135, .40); tub(k, -.50, f0 + .13, "daisy", .95); tub(k, .045, f0 + .10, "lavender", .82); wateringcan(k, .60, f0 + .16, -.6, y=0)
    with k.having(moss=1.5): k.patch([(.06, .90), (.90, .90), (.90, .76), (.06, .78)], "soil", .012)
    for i in range(7 if not k.far else 0): k.plant(("tulip", "lavender", "daisy", "poppy", "lavender", "tulip", "daisy")[i], .12 + .125 * i, .01, .835 + .02 * (i % 2), .19, .19, n=2 if k.near else 1)
    well(k, .66, .58); treelet(k, .80, -.80, 1.55, .40, 5, ("beech0", "linden"), fruit=("#B23A2C", .022))
    for x, z, s in ((-.70, .62, 1), (-.66, .30, 2)): shrub(k, x, z, .28, .30, "rose" if s == 1 else "leafy", 12, seed=s)
    k.anchor("work", .10, 0, .66); k.seam(gw + .04, gd + .04, 0, Z, skip=[(-.42, .0, .2, .6)]); k.tufts([(-.93, .80), (-.52, .95), (.30, .97), (.93, .5), (.93, -.35), (-.9, -.85), (-.2, -.95), (.5, -.95)])

def well(k, x, z):
    """A draw well: a ring of stone, two posts, a little shingle roof, a windlass with rope and bucket."""
    if k.far: return k.lathe([(.135, 0), (.14, .21)], "#FFFFFF", 14, x, 0, z, surf="stonewall", keep=True)
    with k.at(x, 0, z, ry=.18):
        k.block(-.14, .14, -.14, .14); k.lathe([(.138, 0), (.130, .175), (.142, .180), (.146, .205), (.138, .215), (.100, .215), (.096, .200), (.096, .08)], "#FFFFFF", 16, surf="stonewall", cap=False, rough=.05, keep=True); k.disc(.098, "#3D5A60", 0, .10, 0, 12, surf="painted")
        for s in (-1, 1): k.box(.030, .56, .034, OAK2, s * .128, .10, 0, surf="timber", vert=True, b=.004, wob=.002, seg=9)
        k.tube([(-.150, .43, 0), (.165, .43, 0)], .018, OLDWOOD, 7, "timber"); k.tube([(.165, .43, 0), (.170, .37, .02), (.205, .365, .02)], .005, IRON, 5); k.tube([(.01, .425, .016), (.012, .30, .018)], .004, "#B9A57E", 4, "straw"); bucket(k, .012, .21, .018, .85, "#8A6A4A")
        for s in (-1, 1):   # two slopes of boards on a ridge pole
            with k.at(0, .705, 0, ry=0 if s > 0 else math.pi, rx=.72):
                for i in range(3 if k.near else 1): k.box(.36 + .012 * (i % 2), .012, .068 if k.near else .19, f"#8B7E70*{(.92, 1.08, 1.0)[i]}", .004 * (i - 1), -.004 * i, .034 + .060 * i if k.near else .09, b=.003, surf="timber", wob=0, keep=True)
        lite(k, (-.19, .706, 0), (.19, .706, 0), .030, .022, OAK2, up=(0, 1, 0))

# ---------- the town hall ----------
@asset("rathaus", 3, 3, "homes", seed=17, colors=dict(wall="#DDC594", roof="#8F4C3A", door="#5C3B28"))
def rathaus(k):
    """The town hall: vaulted arches below, tall windows above, a stepped gable over the balcony, and a clock tower with a copper roof."""
    Z, bw, bd, P, H, rise, MF = -.50, 2.30, 1.30, .16, 2.00, .86, 1.08; f = Z + bd / 2; pw, pf, PH = .92, .32, 2.10; TV = "#EAE3D2"
    k.patch(k.rectpts(-1.44, 1.44, -1.26, 1.44), "paving", cell=.40); k.plinth(bw, bd, P, z=Z); k.plinth(pw, pf - f + .10, P, z=(pf + f - .10) / 2)
    big = dict(frame=TV, trim=SAND, bars=(2, 2), tw=.030)
    def niche(x, w, h, arch, fill):   # a deep vault in the wall with something of its own inside
        D = .17; o = dict(x=x, y=P, w=w, h=h, depth=D, arch=arch, open_bottom=True)
        def make(k):
            if k.far: k._flat(x, P + h * .45, w, h * .9, .022, "#4A3F36", "plaster", 0, 0, True); return
            with k.at(x, 0, -D): wand(k, -w / 2 - .006, w / 2 + .006, P - .02, P + h + .01, "wall*.92", [fill(k)], ground=False, corners=0, detail=.3)
            k.poly([(x - w / 2, P + .005, 0), (x + w / 2, P + .005, 0), (x + w / 2, P + .005, -D), (x - w / 2, P + .005, -D)], [(0, 0), (w, 0), (w, .2), (0, .2)], "#FFFFFF", "paving", (0, 1, 0))
            for s in (-1, 1): k.plaque(x + s * (w / 2 + .024), (P + P + h - arch) / 2, .048, h - arch, .020, SAND, surf="ashlar", b=.006, wob=.0015); k.plaque(x + s * (w / 2 + .024), P + h - arch - .012, .070, .034, .034, SAND, surf="ashlar", b=.006)
            k.arc(x, P + h - arch, w / 2 + .024, arch + .024, .048, .020, SAND, surf="ashlar"); k.plaque(x, P + h + .026, .062, .085, .034, SAND, surf="ashlar")
        o["make"] = make; return o
    with k.on("+z", f):
        for s in (-1, 1):
            a, b = sorted((s * pw / 2, s * bw / 2)); m = s * .755
            arch = niche(m, .46, .80, .21, (lambda k: tuer(k, 0, P + .01, .34, .66, "door*.8", step=False)) if s < 0 else (lambda k: fen(k, 0, P + .27, .30, .36, 2, frame=OAK, bars=(2, 2), trim=SAND, depth=.03)))
            wand(k, a, b, .12, H, "wall", [arch] + [fen(k, m + q * .155, MF + .24, .19, .50, (4, 6, 6, 5)[(s > 0) * 2 + (q > 0)], box="red", **big) for q in (-1, 1)], ground=False, corners=(0, .016) if s > 0 else (.016, 0), detail=(.30, .7, 9)[k.lod]); cornerstones(k, s * bw / 2, P + .02, MF - .03, s); cornerstones(k, s * bw / 2, MF + .04, H - .05, s)
            course(k, a, b + (.012 if s > 0 else 0), MF, .050, .040); course(k, a, b, H - .025, .060, .046); course(k, a, b, MF + .785, .028, .034)
    with k.on("+z", pf):   # the middle: door, balcony, name, stepped gable
        wand(k, -pw / 2, pw / 2, .12, PH, "wall", [tor(k, 0, P - .01, .46, .84, "door", arch=.17, trim=SAND, tw=.052, frame=OAK, step=3, lamp=False), fen(k, 0, 1.185, .32, .66, 4, arch=.13, frame=TV, trim=SAND, bars=(2, 3), sill=None, tw=.040)], ground=False)
        for s in (-1, 1):
            cornerstones(k, s * pw / 2, P + .02, MF - .04, s); cornerstones(k, s * pw / 2, MF + .06, PH - .05, s); k.walllamp(s * .355, .68)
            for y, d in ((1.045, .16), (.985, .09)): slab(k, .070, .062, d, SAND, s * .30, y, d / 2 - .01, surf="ashlar", b=.010, hide="-z", keep=k.near)
        slab(k, .86, .050, .250, SAND, 0, 1.107, .118, surf="ashlar", b=.010, hide="-z", keep=True); course(k, -pw / 2 - .012, pw / 2 + .012, PH - .022, .050, .044)
        ironrail(k, (-.415, .225), (.415, .225), 1.157); [ironrail(k, (s * .415, .005), (s * .415, .225), 1.157) for s in (-1, 1)]
        for s in (-1, 1): slab(k, .018, .185, .018, IRON, s * .415, 1.157, .225, surf="metal", b=.002); k.ball(.014, GOLD, s * .415, 1.355, .225, seg=7)
        k.flowers(0, 1.215, .245, .80, "red", .135); k.box(.80, .060, .055, "#6E5138", 0, 1.165, .262, surf="planks", b=.004) if not k.far else None
        # the stepped gable
        k.sign("rathaus", 0, 2.200, .72, .010); D = .15
        for w, y0, y1 in ((.92, PH, 2.31), (.70, 2.31, 2.49), (.48, 2.49, 2.67), (.25, 2.67, 2.83)):
            if w == .92 or w == .25: slab(k, w, y1 - y0, D, "wall", 0, y0, -D / 2, surf="plaster", b=.010, hide="-y", keep=True, wob=0)
            for s in (-1, 1): q = {.92: .70, .70: .48, .48: .25, .25: .0}[w]; m = (w - q) / 2 + .030; None if k.far else slab(k, m, .036, D + .050, SAND, s * (w / 2 + .022 - m / 2), y1 - .002, -D / 2, surf="ashlar", b=.009, keep=not k.far) if w > .25 else None
        slab(k, .70, .18, D, "wall", 0, 2.31, -D / 2, surf="plaster", b=.010, hide="-y+z", keep=True, wob=0); slab(k, .48, .18, D, "wall", 0, 2.49, -D / 2, surf="plaster", b=.010, hide="-y+z", keep=True, wob=0)
        wand(k, -.24, .24, 2.31, 2.67, "wall", [fen(k, 0, 2.375, .18, .24, 4, arch=.08, frame=TV, trim=SAND, bars=(2, 2), depth=.05)], ground=False, corners=0); [wand(k, min(s * .24, s * .35), max(s * .24, s * .35), 2.31, 2.49, "wall", [], ground=False, corners=0) for s in (-1, 1)]
        slab(k, .32, .040, D + .06, SAND, 0, 2.828, -D / 2, surf="ashlar", b=.010, keep=True, wob=0)
        spike = lambda x, y, q=1: k.near and k.lathe([(.030 * q, 0), (.026 * q, .030 * q), (.026 * q, .050 * q), (.010 * q, .125 * q), (0, .150 * q)], SAND, 6, x, y, -D / 2, surf="ashlar")
        for s in (-1, 1): spike(s * .405, 2.343); spike(s * .295, 2.523); spike(s * .185, 2.703)
        spike(0, 2.866, 1.2)
        with k.at(0, 2.755, .010): shield(k, .046)
    for s, face in ((1, "+x"), (-1, "-x")):
        with k.on(face, pw / 2, -s * (pf + f) / 2): wand(k, -(pf - f) / 2, (pf - f) / 2, .12, PH, "wall", [], ground=False, corners=0, detail=.4)
        with k.on(face, bw / 2, -s * Z):   # the gable ends rise above the roof and carry a stone coping
            holes = [fen(k, -.33, .52, .24, .42, 1, **big), fen(k, .33, .52, .24, .42, 6, **big)] if s > 0 else [fen(k, .33, .52, .24, .42, 0, **big)]
            wand(k, -bd / 2, bd / 2, .12, H, "wall", holes + [fen(k, q * .33, MF + .24, .22, .48, 3 + int(q > 0) * 4, **big) for q in (-1, 1)] + [fen(k, 0, H + .20, .22, .34, 5, arch=.09, frame=TV, trim=SAND, bars=(2, 2))], gable=(0, H + rise + .075, bd / 2 + .032), ground=False, detail=(.45, .7, 9)[k.lod]); course(k, -bd / 2, bd / 2, MF, .050, .040); course(k, -bd / 2, bd / 2, H - .025, .055, .040)
            for q in (-1, 1): cornerstones(k, q * bd / 2, P + .02, MF - .03, q); cornerstones(k, q * bd / 2, MF + .04, H - .05, q)
            n = norm((rise, bd / 2, 0))
            for q in (-1, 1): k.bar((q * (bd / 2 + .055), H - .020, -.050), (q * .02, H + rise + .085, -.050), .135, .040, SAND, "ashlar", (q * n[0], n[1], 0), .010 if k.near else 0, .002, .22, "", "flat" if k.near else True, keep=True); slab(k, .13, .075, .145, SAND, q * (bd / 2 + .015), H - .065, -.050, surf="ashlar", b=.012, keep=not k.far)
            k.ball(.036, SAND, 0, H + rise + .150, -.050, seg=9, surf="ashlar", keep=not k.far)
    with k.on("-z", -(Z - bd / 2)), low(k):
        wand(k, -bw / 2, bw / 2, .12, H, "wall", detail=(.34, .7, 9)[k.lod], holes=[fen(k, -.72, .52, .24, .42, 1, **big), fen(k, .72, .52, .24, .42, 6, **big), fen(k, -.36, MF + .24, .22, .48, 0, **big), fen(k, .36, MF + .24, .22, .48, 3, **big), tuer(k, 0, .08, .34, .76, trim=SAND)], ground=False); course(k, -bw / 2, bw / 2, MF, .050, .040)
        for s in (-1, 1): cornerstones(k, s * bw / 2, P + .02, H - .05, s)
    # ---- roofs
    roof2(k, bw - .10, bd, H, rise, "roof", z=Z, over=.10, ends=-.045, barge=None, rafters=OAK2, rafter_gap=.32, sag=.022, pipes=[(-bw / 2 + .10, -H + .03), (bw / 2 - .10, -H + .03)])
    with low(k): k.gable(.62, pw, 2.04, .56, "roof", z=-.15, ridge="z", barge=None, over=.05, ends=0, rafters=None, sag=.004, gutter=False)   # hidden behind the stepped gable
    for x in (-.80, .80): gaube(k, x, H + .255, f - .175, .30, .27, .40, "wall", "roof", 2 if x < 0 else 5, frame=TV, trim=SAND)
    schlot(k, -.86, H + .36, Z - .26, .72, .16, pots=1)
    # ---- the tower
    with k.at(0, 0, -.62):
        a = .30
        for s in ("+z", "+x", "-x", "-z"):
            with k.on(s, a): wand(k, -a, a, 2.30, 2.93, "wall", [fen(k, 0, 2.69, .10, .16, "dark", arch=.05, frame=OAK, sill=None, depth=.04, bars=(1, 1))] if s[1] == "x" else [], ground=False, detail=9); [cornerstones(k, q * a, 2.42, 2.90, q, .13, .11) for q in (-1, 1)]
            with k.on(s, a - .015): wand(k, -a + .015, a - .015, 2.95, 3.49, "wall", [], ground=False, detail=9)
            with k.on(s, a - .012):
                if s != "-z":
                    with k.at(0, 3.222, .006, rx=math.pi / 2): clockface(k, .185); k.lathe([(.222, 0), (.222, .022), (.180, .026), (.180, .010)] if k.near else [(.222, .008), (.180, .020)], SAND, 20, surf="ashlar", cap=False) if not k.far else None
                if k.near and s != "-z":
                    for ang, L, w in ((-1.05, .085, .014), (.62, .128, .010)): k.bar((0, 3.222, .0195), (math.sin(ang) * L, 3.222 + math.cos(ang) * L, .0195), w, .004, "#23232A", "painted", (0, 0, 1), 0, 0, 9, "-z")
                    [k.plaque(q * .245, 3.222, .055, .46, .012, SAND, surf="ashlar", b=.004, slim=True) for q in (-1, 1)]
        for y, w, h in ((2.910, .68, .050), (3.452, .66, .035), (3.482, .72, .045)): slab(k, w, h, w, SAND, 0, y, 0, surf="ashlar", b=.012, keep=True)
        if k.far: oct_(k, [(.27, 0), (.27, .28)], "#6B6257", 0, 3.527, 0, "painted")
        for i in range(0 if k.far else 8):   # the open bell room
            t = math.pi / 8 + i * math.pi / 4
            with k.at(math.sin(t) * .262, 3.527, math.cos(t) * .262, ry=t): slab(k, .046, .28, .046, TV, 0, 0, 0, surf="painted", vert=True, b=.005, keep=True)
            with k.at(0, 3.527, 0, ry=i * math.pi / 4): slab(k, .16, .075, .020, TV, 0, 0, .243, "painted", .004, "-z"); slab(k, .16, .030, .030, TV, 0, .25, .243, "painted", 0) if k.near else None
        k.lathe([(.012, .150), (.036, .146), (.052, .125), (.060, .085), (.072, .040), (.096, .012), (.098, 0), (.086, .004), (.060, .040)][::1 if k.near else 2], GOLD, 14, 0, 3.590, 0, cap=False) if not k.far else None; k.box(.44, .030, .034, OAK, 0, 3.745, 0, surf="timber", b=.004)
        oct_(k, [(.300, 0), (.335, .012), (.335, .034), (.300, .052), (.262, .090), (.228, .145), (.208, .200), (.172, .260), (.118, .308), (.080, .330)], COPPER, 0, 3.795, 0); k.disc(.30, OLDWOOD, 0, 3.797, 0, 8, -1, "planks")
        oct_(k, [(.066, 0), (.066, .070)], TV, 0, 4.120, 0, "painted"); oct_(k, [(.072, 0), (.108, .010), (.104, .026), (.066, .062), (.038, .120), (.021, .200), (.006, .300)], COPPER, 0, 4.186, 0)
        k.ball(.028, GOLD, 0, 4.495, 0, seg=9, keep=True); k.tube([(0, 4.51, 0), (0, 4.645, 0)], .006, GOLD, 5, keep=True)
        with k.part("fahne", (0, 4.59, 0)):   # the weather vane: a small copper flag with two tails
            for z in (.003, -.003): k.poly([(.010, 4.553, z), (.105, 4.553, z), (.085, 4.588, z), (.115, 4.622, z), (.010, 4.622, z)][::1 if z > 0 else -1], [(0, 0), (.2, 0), (.2, .1), (.2, .15), (0, .15)][::1 if z > 0 else -1], GOLD, "metal", (0, 0, 1 if z > 0 else -1))
            k.tube([(-.070, 4.587, 0), (.010, 4.587, 0)], .005, GOLD, 5); k.ball(.011, GOLD, -.075, 4.587, 0, seg=7)
        k.anim("fahne", "sway", "y", .35, .8)
    # ---- the square in front
    for s in (-1, 1):
        k.block(s * .62 - .05, s * .62 + .05, .93, 1.03); k.lathe([(.050, 0), (.046, .045), (.022, .060)], "#FFFFFF", 9, s * .62, .012, .98, surf="ashlar"); k.tube([(s * .62, .05, .98), (s * .62, 1.2, .98), (s * .62, 2.40, .98)], [.0165, .0135, .009], "#E8E4DA", 7, keep=True); k.ball(.024, GOLD, s * .62, 2.42, .98, seg=8)
        with k.part("flagge" + ("1" if s < 0 else "2"), (s * .62, 2.3, .98)): k.tube([(s * .62, 2.335, .98), (s * .62 + s * .250, 2.335, .98)], .006, IRON, 5); flag(k, s)
        k.anim("flagge" + ("1" if s < 0 else "2"), "sway", "y", .9, .16, s)
        parkbench(k, s * 1.02, .60, -s * .12); stonetub(k, s * .46, .60)
    board = lambda: (k.box(.40, .34, .050, OAK2, 0, .50, .026, surf="timber", b=.006, wob=0), k.pic(-.09, .535, .15, .26, "times", .054), k.pic(.09, .545, .13, .22, "poster1", .054), course(k, -.23, .23, .865, .026, .085, OAK2, surf="timber"))
    with k.on("-x", bw / 2, Z - .33): board() if not k.far else None
    k.anchor("read", -bw / 2 - .42, 0, Z - .33, math.pi / 2); bike(k, bw / 2 + .12, Z + .02, math.pi / 2, "#7C3F38", -.10)
    k.anchor("queue", 0, 0, 1.12, math.pi); k.anchor("work", .22, 0, .78); k.seam(bw + .04, bd + .04, 0, Z, skip=[(-1.3, 1.3, f - .1, f + .4)], gap=.14); k.tufts([(-1.42, .2), (1.43, -.3), (-1.41, 1.36), (1.42, 1.40), (-.6, -1.27), (.7, -1.28)])

COPPER = "#6F9C8B"
def clockface(k, r):
    with k.having(finish="glass"): k.disc(r, "#FFFFFF", 0, .010, 0, (20, 16, 20)[k.lod], pic="clock")   # glass: the clock is lit at night
def flag(k, s):
    with k.at(s * .62 + (.018 if s > 0 else -.243), 2.325, .98): cloth(k, .225, .90, ("#67588C", "#CFA64B"), .020, 3 + s)
def shield(k, r):
    """The arms of the town: a shield, half violet, half gold, with a white band."""
    if k.far: return
    P = [(-.8, 1), (0, 1), (0, -1.15), (-.45, -.70), (-.8, -.05)]
    for s, c in ((1, "#67588C"), (-1, "#CFA64B")): q = [(s * a * r, b * r, .014) for a, b in P]; k.poly(q, [(p[0], p[1]) for p in q], c, "painted", (0, 0, 1))
    k.bar((-.8 * r, .25 * r, .016), (.8 * r, .25 * r, .016), .016, .004, "#EFE9DC", "painted", (0, 0, 1), 0, 0, 9, "-z")
def stonetub(k, x, z, r=.115, ball=.115, seed=2):
    """A stone tub with a clipped ball of box."""
    if k.far: k.box(r * 1.7, .15, r * 1.7, "#FFFFFF", x, 0, z, b=0, surf="ashlar", hide="-y+y", keep=True); k.ball(ball * .95, "#C9D6A6", x, .15 + ball * .9, z, seg=6, surf="grass", keep=True); k.block(x - r, x + r, z - r, z + r); return
    k.block(x - r, x + r, z - r, z + r); k.lathe([(r * .62, 0), (r * .66, .030), (r * .98, .128), (r * 1.06, .158), (r * .88, .150)], "#FFFFFF", 11, x, .016, z, surf="ashlar", cap=False, keep=not k.far); k.disc(r * .9, "#FFFFFF", x, .160, z, 7, surf="soil"); boxball(k, x, z, ball, .150, seed)

# ---------- the family houses ----------
WOOD, WOOD2 = "#8C6B4E", "#A08468"
def latch(k, x, z, y=.30):
    """A small ball on a gate post."""
    k.ball(.026, "#CFC8B8", x, y, z, seg=7)
def beds(k, x0, x1, z0, z1, kinds, gap=.12, size=.17, seed=1):
    """A flower bed: dark soil and mixed plants in drifts."""
    r = random.Random(seed)
    with k.having(moss=1.3): k.patch([(x0, z1), (x1, z1), (x1, z0), (x0, z0)], "soil", .012)
    if k.far: k.pic((x0 + x1) / 2, .0, x1 - x0, .14, "row:mix", (z0 + z1) / 2, surf="leaf", n=(0, .6, .7)); return
    n = max(1, round((x1 - x0) / (gap * (1, 1.8)[k.lod]))); i = 0
    for a in range(n):
        for z in ((z0 * .72 + z1 * .28, z0 * .28 + z1 * .72) if z1 - z0 > .11 else ((z0 + z1) / 2,)): v = size * r.uniform(.8, 1.2) * (1, 1.35)[k.lod]; k.plant(kinds[int((a / n * len(kinds) * 1.7 + r.random() * .8)) % len(kinds)], x0 + (x1 - x0) * (a + .3 + .4 * r.random()) / n, .008, z + r.uniform(-.02, .02), v, v, n=2 if k.near else 1)

@asset("wohnhaus", 2, 2, "homes", seed=23, colors=dict(wall="#EFE3C8", roof="#A9573B", door="#3F6F55"))
def wohnhaus(k):
    """A family house of one storey under a steep roof: a tall gable house over the parlour window, a little porch, boarded gables, a front garden."""
    Z, bw, bd, P, H, rise = -.22, 1.38, 1.12, .12, 1.04, .80; f = Z + bd / 2; T = "#EDE6D8"
    k.plinth(bw, bd, P, z=Z); k.patch([(-.50, .97), (-.18, .97), (-.20, f + .02), (-.48, f + .02)], "paving")
    with k.on("+z", f):
        wand(k, -bw / 2, bw / 2, .10, H, "wall", [tor(k, -.34, .075, .33, .76, "door", trim=T, trimsurf="plaster", frame="#E9E3D4", step=2, lamp=False, kind="panel"), fen(k, .30, .42, .40, .40, 3, trim=T, trimsurf="plaster", bars=(3, 2), box="red", shutters="door", tw=.030)], ground=False)
        k.walllamp(-.075, .70); plate(k, -.555, .70, "4")
        # the porch: two posts on the step, a beam, a small tiled roof
        for s in (-1, 1): k.box(.044, .80, .044, WOOD, -.34 + s * .235, .0, .285, surf="timber", vert=True, b=.006, wob=.002, keep=not k.far); lite(k, (-.34 + s * .235, .66, .270), (-.34 + s * .235, .80, .150), .026, .026, WOOD); lite(k, (-.34 + s * .235, .815, 0), (-.34 + s * .235, .815, .31), .036, .040, WOOD, up=(0, 1, 0))
        k.bar((-.62, .810, .285), (-.06, .810, .285), .046, .046, WOOD, "timber", (0, 0, 1), .005, .002, .3, "", "flat", keep=True); k.slope((-.655, .825, .360), (-.025, .825, .360), (-.025, .985, .0), (-.655, .985, .0), "roof", .020)
    for s, face in ((1, "+x"), (-1, "-x")):
        with k.on(face, bw / 2, -s * Z):
            wand(k, -bd / 2, bd / 2, .10, H, "wall", [fen(k, -.16 * s, .42, .29, .38, 0 if s > 0 else 7, trim=T, trimsurf="plaster", shutters="door", box="mix" if s > 0 else None)] + ([fen(k, .36, .46, .18, .30, 5, trim=T, trimsurf="plaster", bars=(1, 2))] if s > 0 else []), ground=False)
            boarding(k, -bd / 2 - .004, bd / 2 + .004, H - .035, lambda x: H + rise * (1 - abs(x) / (bd / 2)) + .008, WOOD, [fen(k, 0, H + .17, .23, .31, 4 if s > 0 else 1, trim=T, trimsurf="painted", sill=T, tw=.024, depth=.045)], breaks=(0,), seed=4 + s); lite(k, (-bd / 2 - .01, H - .040, .014), (bd / 2 + .01, H - .040, .014), .030, .040, WOOD, up=(0, 0, 1), keep=not k.far)
            if k.near: k.pic(0, H + .545, .060, .100, "heart", .017, WOOD2)
    with k.on("-z", -(Z - bd / 2)): wand(k, -bw / 2, bw / 2, .10, H, "wall", [fen(k, -.40, .42, .28, .38, 2, trim=T, trimsurf="plaster"), fen(k, .42, .42, .28, .38, 6, trim=T, trimsurf="plaster"), tuer(k, .02, .06, .30, .74, trim=T)], ground=False)
    # roof: the gable house above the parlour, the chimney
    dach(k, bw, bd, H, rise, "roof", z=Z, gaps=[(.045, .555)], pipes=[(bw / 2 - .03, -H + .02), (-bw / 2 + .03, -H + .02)])
    gaube(k, .30, H - .01, f, .48, .42, .56, "wall", "roof", 0, rise=.27, trim=T, bars=(2, 2), sill=T, trimsurf="plaster"); schlot(k, -.36, H + .34, Z - .15, .68, .15, pots=2)
    # the front garden
    for a, b, q in (((-.95, .93), (-.54, .93), 1), ((-.14, .93), (.95, .93), 2)): pickets(k, a, b, .27, "#D9D3C6", seed=q)
    pickets(k, (-.95, .91), (-.95, .10), .27, "#D9D3C6", seed=3, posts=(0, 1)); hedge(k, .84, .97, -.86, .80, .36, seed=5); hedge(k, -.94, .80, -.97, -.85, .40, seed=8)
    beds(k, .06, .56, f + .045, f + .150, ("lavender", "daisy", "rose", "tulip"), seed=2); beds(k, -.10, .78, .76, .885, ("tulip", "daisy", "poppy", "lavender", "tulip"), seed=3); shrub(k, -.76, .66, .30, .32, "rose", 13, seed=3); shrub(k, -.84, .30, .24, .24, "leafy", 9, seed=4)
    treelet(k, .72, .60, 1.25, .33, 4, ("birch", "birch"), n=46, size=.21, r0=.024, bark="#FFFFFF"); stool(k, -.80, -.08, .44, -math.pi / 2)
    tub(k, -.625, f + .10, "daisy", .85); wateringcan(k, .66, f + .12, .5, y=0); k.ball(.045, "#B5483C", .30, .045, .62, seg=12)   # a ball left in the grass
    with k.at(-.54, 0, .93): k.box(.024, .36, .024, "#D9D3C6", 0, 0, 0, surf="timber", vert=True, b=.003, wob=0); k.box(.10, .085, .070, "#C9A440", 0, .345, .008, b=.012, wob=0, surf="painted"); k.plaque(0, .400, .070, .010, .003, "#1E2220", z=.043, slim=True)
    k.anchor("work", .02, 0, .62); k.seam(bw + .04, bd + .04, 0, Z, skip=[(-.62, .60, .2, .6)]); k.tufts([(-.93, .95), (-.50, .97), (-.16, .96), (.40, .96), (.94, .94), (-.95, -.3), (-.95, -.8)])

@asset("wohnhaus2", 2, 2, "homes", seed=31, colors=dict(wall="#E2C583", roof="#8A5640", door="#3F6488"))
def wohnhaus2(k):
    """The larger family house: two storeys, a half-hipped roof over boarded gables, a wooden balcony above the door, washing on the line."""
    Z, bw, bd, P, H1, H, rise, cut = -.22, 1.38, 1.12, .12, 1.00, 1.86, .74, .42; f = Z + bd / 2; T = "#EDE6D8"; win = dict(trim=T, trimsurf="plaster", tw=.028)
    k.plinth(bw, bd, P, z=Z); k.patch([(-.52, .97), (-.17, .97), (-.18, f + .02), (-.50, f + .02)], "paving")
    with k.on("+z", f):
        wand(k, -bw / 2, bw / 2, .10, H, "wall", [tor(k, -.34, .075, .33, .76, "door", trim=T, trimsurf="plaster", frame="#E9E3D4", step=2, lamp=False, kind="panel"), fen(k, .30, .42, .38, .40, 1, bars=(3, 2), shutters="door", **win), fen(k, .34, 1.27, .27, .38, 4, shutters="door", box="red", **win), fen(k, -.34, 1.075, .30, .60, 6, bars=(2, 2), sill=None, **win)], ground=False)
        course(k, .02, bw / 2 + .010, H1 + .03, .040, .022, T, surf="plaster"); k.walllamp(-.075, .68); plate(k, -.565, .66, "12"); climber(k, [(.63, .06), (.615, .55), (.58, 1.04), (.20, 1.13), (.02, 1.10)], "ivy", .15, .070, .035, seed=5)
        # the balcony
        for s in (-1, 1): slab(k, .060, .070, .30, WOOD, -.34 + s * .22, .930, .150, surf="timber", hide="-z", keep=not k.far); lite(k, (-.34 + s * .22, .74, .012), (-.34 + s * .22, .935, .20), .036, .036, WOOD)
        k.box(.70, .034, .34, WOOD, -.34, 1.000, .165, surf="planks", b=.004, keep=True)
        for x in (-.675, -.005): lite(k, (x, 1.03, .315), (x, 1.335, .315), .036, .036, WOOD, keep=True)
        for a, b in (((-.675, .315), (-.005, .315)), ((-.675, .0), (-.675, .315)), ((-.005, .315), (-.005, .0))):
            k.bar((a[0], 1.335, a[1]), (b[0], 1.335, b[1]), .046, .026, WOOD, "timber", (0, 1, 0), .004, 0, 9, "", "flat", keep=True); L = math.dist(a, b); n = max(2, round(L / (.066 if k.near else .13)))
            with k.at(a[0], 0, a[1], ry=-math.atan2(b[1] - a[1], b[0] - a[0])): boarding(k, .018, L - .018, 1.012, 1.318, WOOD2, w=.075, seed=2); k.poly([(L - .02, 1.02, -.002), (.02, 1.02, -.002), (.02, 1.315, -.002), (L - .02, 1.315, -.002)], [(0, 0), (0, 1), (.4, 1), (.4, 0)], WOOD2, "timber", (0, 0, -1))
        balconybox(k, -.34, 1.235, .345, .58)
    for s, face in ((1, "+x"), (-1, "-x")):
        with k.on(face, bw / 2, -s * Z):
            yc = H + rise * (1 - cut); cap = yc + .035
            wand(k, -bd / 2, bd / 2, .10, H, "wall", [fen(k, -.18 * s, .42, .28, .38, 2 if s > 0 else 0, shutters="door", **win), fen(k, -.24, 1.27, .24, .36, 7 if s > 0 else 3, shutters="door", **win), fen(k, .24, 1.27, .24, .36, 0 if s > 0 else 4, shutters="door", **win)], ground=False); course(k, -bd / 2, bd / 2, H1 + .03, .040, .022, T, surf="plaster")
            top = lambda x: min(cap, H + rise * (1 - abs(x) / (bd / 2)) + .008); xb = bd / 2 * (1 - (cap - H - .008) / rise)
            boarding(k, -bd / 2 - .004, bd / 2 + .004, H - .035, top, WOOD, [fen(k, 0, H + .11, .24, .26, 5 if s > 0 else 2, trim=T, trimsurf="painted", sill=T, tw=.022, depth=.045)], breaks=(-xb, 0, xb), seed=7 + s); lite(k, (-bd / 2 - .01, H - .040, .014), (bd / 2 + .01, H - .040, .014), .030, .040, WOOD, up=(0, 0, 1), keep=not k.far)
    with k.on("-z", -(Z - bd / 2)): wand(k, -bw / 2, bw / 2, .10, H, "wall", [fen(k, -.40, .42, .28, .38, 4, **win), tuer(k, .20, .06, .30, .74, trim=T), fen(k, -.40, 1.27, .26, .36, 3, **win), fen(k, .36, 1.27, .26, .36, 1, **win)], ground=False)
    dach(k, bw, bd, H, rise, "roof", z=Z, cut=cut, barge=WOOD2, pipes=[(bw / 2 - .03, -H + .28)]); schlot(k, .30, H + .32, Z - .14, .62, .16, pots=2)
    # the garden: a rain barrel under the pipe, washing, a hedge, dustbins
    barrel(k, bw / 2 - .02, f + .115); hedge(k, -.96, -.84, -.86, .90, .34, seed=5); hedge(k, -.80, .94, -.97, -.86, .38, seed=9); lowwall(k, (-.80, .92), (-.56, .92)); lowwall(k, (-.13, .92), (.95, .92))
    washing(k, .86, .16, -.72, 5); beds(k, .02, .50, f + .045, f + .155, ("rose", "daisy", "lavender"), seed=4); beds(k, -.10, .90, .74, .855, ("daisy", "tulip", "lavender", "poppy", "daisy"), seed=6); shrub(k, -.70, .62, .26, .30, "leafy", 11, seed=8); tub(k, -.115, f + .12, "poppy", .9)
    dustbin(k, -.76, -.02, math.pi / 2, "#3F5B77"); dustbin(k, -.76, -.19, math.pi / 2, "#C2A33E"); stool(k, .62, .60, .42, 0)
    k.anchor("work", .10, 0, .64); k.seam(bw + .04, bd + .04, 0, Z, skip=[(-.62, .62, .2, .6)]); k.tufts([(-.54, .97), (-.14, .97), (.30, .985), (.95, .98), (.96, -.2), (.95, -.82), (.5, .7)])

def balconybox(k, x, y, z, w):
    """A flower box on the outside of a railing."""
    if not k.far: slab(k, w, .060, .062, "#6E5138", x, y, z, surf="timber", b=.004)
    k.pic(x, y + .010, w + .04, .15, "row:red", z + .032, surf="leaf", n=(0, .5, .8))
    if k.near: k.pic(x, y + .025, w + .02, .15, "row:mix", z - .010, surf="leaf", n=(0, .6, .7))
def lowwall(k, a, b, h=.15, t=.075):
    """A knee-high garden wall of stone with a coping."""
    L = math.dist(a, b); ry = -math.atan2(b[1] - a[1], b[0] - a[0])
    with k.at(a[0], 0, a[1], ry=ry): k.block(0, L, -t / 2, t / 2); k.box(L, h, t, "#FFFFFF", L / 2, 0, 0, surf="stonewall", b=.010, hide="-y+y", keep=True, wob=.003); m = 1 if k.lod else max(1, round(L / .28)); [k.box(L / m - .006 + .02 * (m == 1), .034, t + .034, SAND, L * (i + .5) / m, h - .004, 0, surf="ashlar", b=.009, wob=.002, keep=True, seg=9) for i in range(m)]
def dustbin(k, x, z, ry=0, lid="#C2A33E"):
    """A wheeled dustbin."""
    k.block(x - .07, x + .07, z - .07, z + .07)
    with k.at(x, 0, z, ry=ry):
        slab(k, .115, .225, .120, "#4A4F52", 0, .012, 0, "painted", .012, vert=True, keep=not k.far); slab(k, .130, .024, .142, lid, 0, .238, .004, "painted", .008, keep=not k.far)
        if k.near: k.tube([(-.050, .235, -.082), (.050, .235, -.082)], .006, "#33373A", 6)
def washing(k, x, z0, z1, n=5, h=.62):
    """A washing line between two posts, with clothes that move in the wind."""
    k.block(x - .03, x + .03, z0 - .03, z0 + .03); k.block(x - .03, x + .03, z1 - .03, z1 + .03); r = random.Random(3); L = z0 - z1; Y = lambda t: h - .012 - .10 * t * (1 - t)
    for z in (z0, z1): k.box(.034, h + .02, .034, WOOD2, x, 0, z, surf="timber", vert=True, b=.004, wob=.003, keep=not k.far); lite(k, (x - .075, h, z), (x + .075, h, z), .024, .024, WOOD2, up=(0, 1, 0))
    if k.far: return
    k.tube([(x, Y(t), z0 - L * t) for t in (0, .25, .5, .75, 1)], .003, "#D8D4C8", 4, keep=True); C = [("#E9E4D8", .17, .25), ("#8FA9BC", .13, .19), ("#C98C7A", .13, .19), ("#E4DCC8", .20, .27), ("#7F9A86", .09, .13)]; t = .07
    for i in range(n):
        c, w, hh = C[i % len(C)]
        with k.part(f"tuch{i}" if i in (0, 3) else "body", (x, Y(t + w / L / 2), z0 - L * (t + w / L / 2)) if i in (0, 3) else (0, 0, 0)) if i in (0, 3) else nullcontext():
            with k.at(x, Y(t + w / L / 2) + .004, z0 - L * t, ry=math.pi / 2): cloth(k, w, hh, (c,), .010, i)
            [slab(k, .008, .026, .014, "#B98F5E", x, Y(t) - .010, z0 - L * (t + e * w / L), "painted", 0) for e in (.08, .92)] if k.near else None
        if i in (0, 3): k.anim(f"tuch{i}", "sway", "z", .8, .10, i)
        t += w / L + .035

# ---------- the player's own house: town house with a turret, bungalow, villa ----------
def faces8(k, x, z, r, which=(-90, -45, 0, 45, 90)):
    """The outer frames of an eight-sided bay (r: from its middle to a face); each face is .828 r wide."""
    for a in which:
        with k.at(x, 0, z, ry=math.radians(a)):
            with k.at(0, 0, r): yield a
def mansard(k, L, W, y, h1, inn, h2, color, z=0, over=.07, surf="shingle"):
    """A mansard roof: steep slate below, nearly flat above, rolls of zinc along the edges."""
    ax, az = L / 2 + over, W / 2 + over; bx, bz = ax - inn, az - inn; r = max(0, bx - bz)
    with k.at(0, y, z):
        k.poly([(-ax, 0, -az), (ax, 0, -az), (ax, 0, az), (-ax, 0, az)], [(0, 0), (2, 0), (2, 2), (0, 2)], OLDWOOD, "planks", (0, -1, 0))
        for f, w, d, w2, d2 in ((0, ax, az, bx, bz), (math.pi / 2, az, ax, bz, bx), (math.pi, ax, az, bx, bz), (-math.pi / 2, az, ax, bz, bx)):
            with k.at(ry=f):
                with (low(k) if f > 2 else nullcontext()): k.slope((-w, 0, d), (w, 0, d), (w2, h1, d2), (-w2, h1, d2), color, .020, surf, hidden_under=True, edge=False)
                q = r if f in (0, math.pi) else 0
                with low(k): k.slope((-w2 - .02, h1 + .012, d2 + .02), (w2 + .02, h1 + .012, d2 + .02), (q, h1 + h2, r if f in (math.pi / 2, -math.pi / 2) else 0), (-q, h1 + h2, r if f in (math.pi / 2, -math.pi / 2) else 0), color, .016, surf, hidden_under=True, edge=False)
                if not k.far: k.tube([(-w2 - .02, h1 + .022, d2 + .014), (w2 + .02, h1 + .022, d2 + .014)], .013, ZINC, 6, keep=True); k.tube([(-w, .020, d), (-w2, h1 + .015, d2)], .011, ZINC, 6, keep=True); k.gutter(-w, w, .010, d + .012)

@asset("altbau", 2, 2, "homes", seed=41, colors=dict(wall="#D6AD82", roof="#59646F", door="#4F5F4A"))
def altbau(k):
    """A town house of three storeys from about 1900: stone below, plaster above, an eight-sided bay that ends as a turret, a slate mansard roof."""
    Z, bw, bd, P, H1, H2, H3 = -.26, 1.30, 1.00, .14, 1.00, 1.80, 2.54; f = Z + bd / 2; TV = "#EDE5D3"; bx, r = .24, .27; bc = f - .05; R = r / math.cos(math.pi / 8); s_ = r * .8284 / 2; win = dict(frame=TV, trim=SAND, bars=(2, 2), tw=.030)
    k.plinth(bw, bd, P, z=Z); k.patch([(-.50, .96), (-.21, .96), (-.20, f + .02), (-.52, f + .02)], "paving")
    with k.on("+z", f):
        wand(k, -bw / 2, bw / 2, .12, H1, "#FFFFFF", [tor(k, -.36, P - .02, .35, .80, "door", arch=.13, trim=SAND, tw=.048, frame=TV, step=3, lamp=False, kind="panel"), fen(k, .24, .40, .42, .34, 1, frame=TV, trim=SAND, bars=(3, 2), tw=.034, box="red")], surf="ashlar", ground=False)
        wand(k, -bw / 2, bw / 2, H1, H3, "wall", [fen(k, -.36, 1.28, .26, .44, 0, hood=True, **win), fen(k, -.36, 2.07, .25, .36, 4, **win)], ground=False); k.walllamp(-.095, .74); plate(k, -.605, .72, "9")
        ironrail(k, (-.53, .070), (-.19, .070), 1.255, .15); [ironrail(k, (-.36 + q * .17, .004), (-.36 + q * .17, .070), 1.255, .15) for q in (-1, 1)] if k.near else None
        climber(k, [(-.62, .14), (-.625, .60), (-.61, 1.10), (-.60, 1.60), (-.58, 1.92)], "ivy", .15, .075, .032, seed=4)
    for s, face in ((1, "+x"), (-1, "-x")):
        with k.on(face, bw / 2, -s * Z):
            wand(k, -bd / 2, bd / 2, .12, H1, "#FFFFFF", [fen(k, q * .24, .42, .24, .38, (2, 6)[q > 0] if s > 0 else (7, 5)[q > 0], **win) for q in (-1, 1)], surf="ashlar", ground=False)
            wand(k, -bd / 2, bd / 2, H1, H3, "wall", [fen(k, q * .24, 1.28, .23, .42, (4, 3)[q > 0] if s > 0 else (6, 0)[q > 0], hood=True, **win) for q in (-1, 1)] + [fen(k, q * .24, 2.07, .22, .34, (5, 0)[q > 0] if s > 0 else (4, 1)[q > 0], **win) for q in (-1, 1)], ground=False, detail=(.30, .7, 9)[k.lod])
    with k.on("-z", -(Z - bd / 2)), low(k):
        wand(k, -bw / 2, bw / 2, .12, H1, "#FFFFFF", [fen(k, -.36, .42, .24, .38, 5, **win), tuer(k, .30, .08, .32, .76, trim=SAND)], surf="ashlar", ground=False); k.has_door = k.far; wand(k, -bw / 2, bw / 2, H1, H3, "wall", [fen(k, q * .36, 1.28, .23, .42, 4 + q, **win) for q in (-1, 1)] + [fen(k, q * .36, 2.07, .22, .34, 2 + q, **win) for q in (-1, 1)] + [fen(k, 0, 1.62, .20, .40, "lead", arch=.09, **win)], ground=False)
    for fc, w, d, o in (("+z", bw, f, 0), ("+x", bd, bw / 2, -Z), ("-x", bd, bw / 2, Z), ("-z", bw, -(Z - bd / 2), 0)):   # bands and the main cornice
        with k.on(fc, d, o):
            course(k, -w / 2 - .02, w / 2 + .02, H1, .058, .036); course(k, -w / 2 - .012, w / 2 + .012, H2 + .10, .034, .022); course(k, -w / 2 - .055, w / 2 + .055, H3 - .015, .060, .062, b=.010)
            if k.near and fc != "-z": n = round(w / .085); [k._flat(-w / 2 + w * (i + .5) / n, H3 - .068, .034, .040, .026, SAND, "ashlar", 0, 0, True) for i in range(n)]
            for q in (-1, 1): (cornerstones(k, q * w / 2, H1 + .05, H3 - .07, q, .16, .10), cornerstones(k, q * w / 2, P + .02, H1 - .03, q, .16, .13, .016)) if fc != "-z" else None
    # the bay and its turret
    y0, y1 = 1.00, 2.98; looks = {-45: (4, 7, "dark"), 0: (0, 3, "dark"), 45: (6, 4, "dark")}
    for a in faces8(k, bx, bc, r):
        if k.far: wand(k, -s_, s_, y0, y1, "wall", [fen(k, 0, y, .13, h, looks[a][i]) for i, (y, h) in enumerate(((1.30, .42), (2.08, .36)))] if abs(a) < 60 else [], ground=False, corners=0, detail=9); continue
        wand(k, -s_, s_, y0, y1, "wall", [fen(k, 0, 1.30, .145, .42, looks[a][0], frame=TV, trim=SAND, bars=(1, 2), tw=.022, depth=.045), fen(k, 0, 2.08, .145, .36, looks[a][1], frame=TV, trim=SAND, bars=(1, 2), tw=.022, depth=.045), fen(k, 0, 2.70, .115, .16, looks[a][2], frame=TV, trim=SAND, bars=(1, 1), tw=.018, depth=.040, arch=.05)] if abs(a) < 60 else [], ground=False, corners=0, detail=(.4, .7, 9)[k.lod])
        if k.near and abs(a) < 60: k.plaque(0, 1.155, .150, .125, .010, "wall*1.10", b=.004, surf="plaster"); k.plaque(0, 1.945, .150, .090, .010, "wall*1.10", b=.004, surf="plaster")
    ring = lambda y, h=.045, o=1.06: oct_(k, [(R, -.012), (R * o, 0), (R * o, h * .7), (R, h)], SAND, bx, y, bc, "ashlar", cap=False)
    oct_(k, [(.02, 0), (R * .22, .02), (R * .30, .055), (R * .55, .10), (R * .62, .135), (R * .92, .185), (R * 1.06, .195), (R * 1.06, .235), (R, .245)], SAND, bx, .800, bc, "ashlar"); ring(1.80); ring(2.50, .06, 1.08); ring(2.93, .055, 1.12)
    oct_(k, [(R * 1.28, 0), (R * 1.25, .012), (R * 1.02, .085), (R * .82, .22), (R * .56, .45), (R * .28, .70), (R * .07, .88)], "roof", bx, 2.975, bc, "shingle"); k.lathe([(.028, 0), (.034, .02), (.016, .05), (.030, .075), (.016, .10), (.006, .20), (0, .26)], ZINC, 9, bx, 3.84, bc, surf="metal", keep=True)
    # roof, dormers, chimneys
    mansard(k, bw, bd, H3 + .02, .42, .17, .10, "roof", Z)
    gaube(k, -.36, H3 + .09, f + .048, .30, .27, .30, "wall", "roof", 0, trim=TV, frame=TV, trimsurf="plaster", rise=.15); gaube(k, bw / 2 + .048, H3 + .09, Z - .02, .30, .27, .30, "wall", "roof", 4, face=math.pi / 2, trim=TV, frame=TV, trimsurf="plaster", rise=.15); gaube(k, -bw / 2 - .048, H3 + .09, Z - .02, .30, .27, .30, "wall", "roof", 7, face=-math.pi / 2, trim=TV, frame=TV, trimsurf="plaster", rise=.15)
    schlot(k, -.34, H3 + .40, Z - .20, .58, .22, .15, pots=3); schlot(k, .42, H3 + .40, Z - .24, .46, .15, pots=1, smoke=False)
    with k.on("+z", f): k.pipe(.615, H3 + .02, .075, .020, .02)
    # the front garden behind an iron fence
    for a, b in (((-.95, .92), (-.555, .92)), ((-.165, .92), (.95, .92)), ((.95, .90), (.95, .32))):
        lowwall(k, a, b, .075, .06); ironrail(k, a, b, .105, .22)
    for x in (-.545, -.175): slab(k, .078, .36, .078, SAND, x, 0, .92, b=.010, vert=True, keep=True); slab(k, .100, .026, .100, SAND, x, .355, .92, b=.008, keep=not k.far); k.ball(.036, SAND, x, .412, .92, seg=9, surf="ashlar"); k.block(x - .05, x + .05, .87, .97)
    with k.at(-.505, 0, .90, ry=1.25): ironrail(k, (0, 0), (.29, 0), .06, .24)
    lamppost(k, -.80, .66, 1.30); bike(k, .60, .815, 0, "#57707A", .16); stonetub(k, -.62, f + .13, .080, .085, 5); beds(k, .0, .52, f + .20, f + .30, ("lavender", "rose", "daisy"), seed=3); beds(k, -.08, .90, .70, .84, ("rose", "lavender", "rose", "leafy", "daisy"), size=.19, seed=9)
    shrub(k, .80, .30, .30, .36, "shrub", 15, seed=6); shrub(k, -.86, .30, .22, .26, "leafy", 9, seed=7); k.seam(bw + .04, bd + .04, 0, Z, skip=[(-.62, -.10, .2, .6)]); k.tufts([(-.95, .97), (.3, .975), (.96, .6), (-.93, -.4), (.93, -.6), (.1, -.93)]); k.anchor("work", -.02, 0, .60)

@asset("bungalow", 2, 2, "homes", seed=53, colors=dict(wall="#EFE2C6", roof="#6E5A50", door="#A8623A"))
def bungalow(k):
    """A long low house from the sixties, made fit for today: a wide shallow roof with solar panels, a chimney wall of rough stone, a glass front to the terrace."""
    Z, bw, bd, P, H, rise = -.32, 1.60, .90, .05, 1.02, .30; f = Z + bd / 2; DK = "#4E4A46"
    k.plinth(bw, bd, P, z=Z); k.patch([(-.70, .97), (-.40, .97), (-.40, f + .02), (-.70, f + .02)], "paving", cell=.16)
    with k.on("+z", f):
        wand(k, -bw / 2, -.24, .02, H, WOOD, [tor(k, -.55, .045, .33, .78, "door", trim=DK, trimsurf="painted", frame=DK, step=1, lamp=False, kind="panel"), fen(k, -.315, .34, .10, .48, 5, frame=DK, sill=None, bars=(1, 1))], surf="planks", ground=False)
        panes = [fen(k, .375 + q * .262, .075, .260, .80, (4, 7, 0)[q + 1], frame=DK, sill=None, bars=(1, 1), t=.017) for q in (-1, 0, 1)]
        def glassfront(k): [w["make"](k) for w in panes]
        wand(k, -.04, bw / 2, .02, H, "wall", [dict(x=.375, y=.075, w=.788, h=.80, depth=.060, arch=0, open_bottom=False, make=glassfront)], ground=False); slab(k, .84, .026, .05, DK, .375, .885, .020, "painted", .004, "-z", keep=not k.far); slab(k, .82, .024, .08, SAND, .375, .050, .020, b=.006, keep=not k.far); k.walllamp(-.735, .72); plate(k, -.735, .50, "3")
    # the chimney wall
    quader(k, .21, 1.66, .56, -.14, 0, f - .16, "stonewall"); slab(k, .27, .045, .62, SAND, -.14, 1.655, f - .16, b=.012, keep=True); k.block(-.25, -.03, f - .4, f + .13)
    for z in (-.10, .10): k.lathe([(.040, 0), (.046, .01), (.040, .02), (.034, .10), (.040, .11), (.040, .12), (.028, .12)], CLAY, 9, -.14, 1.695, f - .16 + z)
    k.anchor("smoke", -.14, 1.90, f - .06)
    for s, face in ((1, "+x"), (-1, "-x")):
        with k.on(face, bw / 2, -s * Z):
            wand(k, -bd / 2, bd / 2, .02, H, "wall", [fen(k, .0, .40, .50, .40, "shop:buch", frame=DK, bars=(3, 1), sill=SAND)] if s > 0 else [fen(k, -.14, .44, .32, .36, 1, frame=DK, bars=(2, 1), box="mix"), fen(k, .26, .52, .16, .26, 5, frame=DK, bars=(1, 1))], ground=False)
            boarding(k, -bd / 2 - .004, bd / 2 + .004, H - .02, lambda x: H + rise * (1 - abs(x) / (bd / 2)) + .008, WOOD, breaks=(0,), seed=14 + s)
    with k.on("-z", -(Z - bd / 2)): wand(k, -bw / 2, bw / 2, .02, H, "wall", [fen(k, -.50, .42, .34, .36, 2, frame=DK), tuer(k, .02, .05, .30, .76, frame=DK, trim=None), fen(k, .50, .42, .34, .36, 3, frame=DK)], ground=False, detail=(.3, .6, 9)[k.lod])
    dach(k, bw, bd, H, rise, "roof", z=Z, over=.24, ends=.15, barge="#EDE6D8", rafters=WOOD, gap=.20, sag=.008, pipes=[(bw / 2 + .08, -H + .02)])
    a = math.atan2(rise, bd / 2)   # solar panels on the sunny side
    with k.at(0, H + rise, Z, rx=a):
        for i in range(3):
            x = .235 + i * .262
            with k.having(finish="varnish"): k.bar((x, .044, .13), (x, .044, .52), .250, .014, "#22304A", "painted", (0, 1, 0), 0, 0, 9, "-z", True, keep=True)
            if k.near:
                for q in (-1, 1): k.bar((x + q * .125, .046, .125), (x + q * .125, .046, .525), .010, .020, "#B9BDC0", "metal", (0, 1, 0), 0, 0, 9, "-z", True)
                for z in (.125, .2585, .392, .525): k.bar((x - .125, .0520, z), (x + .125, .0520, z), .006 if .13 < z < .5 else .012, .004, "#B9BDC0", "metal", (0, 1, 0), 0, 0, 9, "-z", True)
    # the terrace: wooden deck, parasol, two deck chairs, a small table
    k.box(.90, .050, .52, "#A98B69", .43, 0, f + .29, surf="planks", b=.006, hide="-y", keep=True); parasol(k, .74, .50, .92, .36, ("#C9694A", "#EFE6D2")); deckchair(k, .19, .44, .15, "#7E9AA6", .05); deckchair(k, .47, .46, -.12, "#C9A24B", .05)
    if not k.far: k.lathe([(.055, 0), (.050, .008), (.010, .02), (.010, .13), (.075, .140), (.078, .150), (.070, .154)], WOOD2, 10, .335, .050, .40, surf="timber"); k.lathe([(.013, 0), (.017, .040), (.015, .040)], "#D9A441", 7, .320, .204, .40); k.lathe([(.012, 0), (.015, .036), (.013, .036)], "#C95F4A", 7, .355, .204, .415)
    tub(k, .84, f + .10, "lavender", 1.05, .05); tub(k, .845, f + .50, "leafy", 1.0, .05); swing(k, -.10, .76); grill(k, -.02, .33)
    # the garden
    hedge(k, -.94, .94, -.98, -.87, .42, seed=5); treelet(k, -.86, .68, 1.72, .34, 6, ("linden", "beech0"), n=52, size=.24); shrub(k, .84, .80, .22, .26, "shrub", 11, seed=29)
    [shrub(k, -.86, .24 + .22 * i, .20, .22, ("leafy", "shrub", "fern", "rose")[i], 9, seed=20 + i) for i in range(4)]; beds(k, .36, .66, .80, .93, ("tulip", "daisy", "lavender"), seed=3)
    with k.at(-.35, 0, .93): k.box(.030, .30, .030, DK, 0, 0, 0, b=.003, wob=0, vert=True); k.box(.115, .085, .070, DK, 0, .290, .006, b=.008, wob=0); k.plaque(0, .350, .080, .008, .003, "#C9C4B8", z=.041, slim=True)
    k.anchor("work", .02, 0, .52); k.seam(bw + .04, bd + .04, 0, Z, skip=[(-.75, .95, 0, .5)]); k.tufts([(-.72, .97), (-.38, .96), (.2, .97), (-.95, -.4), (.95, .3), (.96, -.5), (-.94, .98)])

def parasol(k, x, z, h=.90, r=.34, colors=("#C9694A", "#EFE6D2"), y=.05):
    """A garden parasol: eight strips of cloth, a wooden pole, a stone foot."""
    k.lathe([(.085, 0), (.085, .030), (.030, .045), (.022, .080)], "#FFFFFF", 12, x, y, z, surf="ashlar", keep=not k.far); k.tube([(x, y, z), (x + .008, y + h, z)], .0095, WOOD2, 6, "timber", keep=True); S = .7
    for i in range(8):
        a0, a1 = math.pi / 4 * i, math.pi / 4 * (i + 1); P = lambda a, t, dn=0: (x + math.sin(a) * r * t, y + h - .02 - .125 * t ** 1.35 - dn, z + math.cos(a) * r * t); am = (a0 + a1) / 2; c = colors[i % len(colors)]
        for t0, t1 in (((0, .5), (.5, 1)) if not k.far else ((0, 1),)):
            q = [P(a0, t1), P(am, t1 * .955, .012 * t1), P(a1, t1), P(a1, t0), P(am, t0 * .955, .012 * t0), P(a0, t0)] if t0 else [P(a0, t1), P(am, t1 * .955, .012 * t1), P(a1, t1), P(0, 0)]; n = norm((math.sin(am) * .35, 1, math.cos(am) * .35)); k.poly(q, [(p[0] / S, p[2] / S) for p in q], c, "painted", n, two=True)
        if not k.far: q = [P(a0, 1, .045), P(am, .955, .058), P(a1, 1, .045), P(a1, 1), P(am, .955, .012), P(a0, 1)]; k.poly(q, [(j * .1, p[1] / S) for j, p in enumerate((q[0], q[1], q[2]))] + [(j * .1, p[1] / S) for j, p in zip((2, 1, 0), (q[3], q[4], q[5]))], c, "painted", (math.sin(am), .2, math.cos(am)), two=True)
        if k.near: k.tube([add(P(a0, .06), (0, -.006, 0)), add(P(a0, .98), (0, -.006, 0))], .003, WOOD, 4, "timber")
    k.ball(.016, WOOD2, x + .008, y + h + .004, z, seg=7)
def deckchair(k, x, z, ry=0, color="#7E9AA6", y=0):
    """A folding deck chair: a wooden frame and a hanging cloth."""
    if k.far: return
    k.block(x - .08, x + .08, z - .12, z + .12)
    with k.at(x, y, z, ry=ry):
        for s in (-1, 1): lite(k, (s * .078, .010, .150), (s * .078, .300, -.135), .012, .018, WOOD2, up=(1, 0, 0)); lite(k, (s * .064, .010, -.115), (s * .064, .165, .120), .012, .018, WOOD2, up=(1, 0, 0))
        for a, b in (((-.085, .292, -.128), (.085, .292, -.128)), ((-.072, .160, .114), (.072, .160, .114)), ((-.07, .016, -.110), (.07, .016, -.110))): k.tube([a, b], .007, WOOD2, 5, "timber")
        C = [(.292, -.128), (.205, -.070), (.125, -.012), (.098, .040), (.118, .085), (.160, .114)]; C = C if k.near else C[::2] + C[-1:]
        for i, ((y0, z0), (y1, z1)) in enumerate(zip(C, C[1:])): k.poly([(-.062, y1, z1), (.062, y1, z1), (.062, y0, z0), (-.062, y0, z0)], [(0, i * .1 + .1), (.2, i * .1 + .1), (.2, i * .1), (0, i * .1)], color, "painted", norm((0, abs(z1 - z0) + .02, y0 - y1 + .02)), two=True)
        k.anchor("seat", 0, .125, .02)
def swing(k, x, z, h=.72, w=.42):
    """A child's swing in a wooden frame; the seat moves."""
    for s in (-1, 1):
        X = x + s * w / 2; k.block(X - .03, X + .03, z - .13, z + .13)
        for q in (-1, 1): k.bar((X + s * .02, 0, z + q * .135), (X, h, z), .028, .028, WOOD, "timber", (1, 0, 0), .004, 0, 9, "", "flat", keep=True)
        lite(k, (X + s * .012, .26, z - .09), (X + s * .012, .26, z + .09), .020, .024, WOOD, up=(0, 1, 0))
    k.bar((x - w / 2 - .04, h, z), (x + w / 2 + .04, h, z), .032, .034, WOOD, "timber", (0, 1, 0), .004, 0, 9, "", "flat", keep=True)
    with k.part("schaukel", (x, h - .015, z)): [k.tube([(x + q * .075, h - .015, z), (x + q * .075, .172, z)], .0035, "#CFC4A6", 4, keep=not k.far) for q in (-1, 1)]; k.box(.180, .016, .070, "#B5583E", x, .160, z, b=.003, surf="timber", keep=not k.far)
    k.anim("schaukel", "sway", "x", 1.1, .22)
def grill(k, x, z):
    """A kettle barbecue on three legs."""
    if k.far: return
    k.block(x - .06, x + .06, z - .06, z + .06)
    for i in range(3): a = i * 2.094 + .5; k.tube([(x + math.sin(a) * .075, .006, z + math.cos(a) * .075), (x + math.sin(a) * .040, .185, z + math.cos(a) * .040)], .0050, ZINC, 5)
    with k.having(finish="varnish"): k.lathe([(.018, .160), (.052, .175), (.074, .205), (.080, .235), (.083, .238), (.080, .243), (.072, .275), (.048, .302), (.012, .312)], "#2B2C2F", 14, x, 0, z)
    k.tube([(x - .018, .312, z), (x - .014, .328, z), (x + .014, .328, z), (x + .018, .312, z)], .0045, WOOD, 5)

@asset("stadtvilla", 2, 2, "homes", seed=61, colors=dict(wall="#DDB39A", roof="#5E6A70", door="#4B5F58"))
def stadtvilla(k):
    """A small villa, the same on both sides of its door: a porch on two columns with a balcony, tall windows, a hipped roof with a lookout on top."""
    Z, bw, bd, P, H1, H = -.26, 1.25, 1.10, .16, 1.04, 1.92; f = Z + bd / 2; TV = "#F0EADC"; win = dict(frame=TV, trim=SAND, bars=(2, 3), tw=.030)
    k.plinth(bw, bd, P, z=Z); k.patch([(-.27, .97), (.27, .97), (.27, .80), (.46, .66), (.46, f + .02), (-.46, f + .02), (-.46, .66), (-.27, .80)], "gravel", .014)
    with k.on("+z", f):
        wand(k, -bw / 2, bw / 2, .12, H, "wall", [tor(k, 0, P, .36, .82, "door", arch=.12, trim=SAND, tw=.040, frame=TV, step=0, lamp=False, kind="panel")] + [fen(k, q * .405, .42, .21, .48, (0, 2)[q > 0], hood=True, **win) for q in (-1, 1)] + [fen(k, q * .405, 1.30, .20, .42, (4, 7)[q > 0], **win) for q in (-1, 1)] + [fen(k, 0, 1.155, .30, .62, 6, frame=TV, trim=SAND, bars=(2, 3), tw=.030, sill=None)], ground=False)
        for q in (-1, 1): k.plaque(q * .405, .315, .23, .10, .010, TV, b=.004, surf="plaster") if k.near else None
        [k.walllamp(q * .225, .80) for q in (1,)]; plate(k, -.235, .82, "5")
    # the porch
    D = .30; k.box(.76, P - .02, D, SAND, 0, 0, f + D / 2, surf="ashlar", b=.010, hide="-y-z", keep=True, wob=0); [slab(k, .60, .050, .10, SAND, 0, (.055, .0)[i], f + D + .045 + .085 * i, b=.010, hide="-y", keep=not k.far) for i in (0, 1)]; k.block(-.38, -.27, f, f + D); k.block(.27, .38, f, f + D)
    for q in (-1, 1) if not k.far else (): k.lathe([(.062, 0), (.062, .024), (.050, .036), (.054, .050), (.042, .066), (.043, .30), (.036, .745), (.036, .765), (.048, .775), (.048, .790), (.058, .800), (.058, .826)][::1 if k.near else 2], TV, 14, q * .300, P - .02, f + D - .075, surf="plaster", keep=True); k.plaque(q * .300, .56, .085, .80, .030, TV, b=.006, surf="plaster", z=f) if k.near else None
    if k.far: [k.box(.080, .82, .080, TV, q * .300, P, f + D - .075, b=0, surf="plaster", vert=True, hide="-y+y", keep=True) for q in (-1, 1)]
    slab(k, .78, .070, D + .02, TV, 0, .965, f + D / 2, "plaster", .010, "-z", keep=True); slab(k, .84, .034, D + .06, SAND, 0, 1.035, f + D / 2 + .01, b=.010, hide="-z", keep=True)
    ironrail(k, (-.385, f + D), (.385, f + D), 1.068, .19); [ironrail(k, (q * .385, f + .01), (q * .385, f + D), 1.068, .19) for q in (-1, 1)]; [slab(k, .034, .215, .034, TV, q * .385, 1.068, f + D, "plaster", .004, vert=True, keep=not k.far) for q in (-1, 1)]; balconybox(k, 0, 1.115, f + D + .035, .52)
    for s, face in ((1, "+x"), (-1, "-x")):
        with k.on(face, bw / 2, -s * Z): wand(k, -bd / 2, bd / 2, .12, H, "wall", [fen(k, q * .28, .42, .24, .48, (7, 5)[q > 0] if s > 0 else (6, 0)[q > 0], hood=True, **win) for q in (-1, 1)] + [fen(k, q * .28, 1.30, .22, .42, (3, 0)[q > 0] if s > 0 else (4, 2)[q > 0], **win) for q in (-1, 1)], ground=False, detail=(.28, .7, 9)[k.lod])
    with k.on("-z", -(Z - bd / 2)), low(k): wand(k, -bw / 2, bw / 2, .12, H, "wall", [fen(k, q * .40, .42, .24, .48, 4 + q, **win) for q in (-1, 1)] + [fen(k, q * .40, 1.30, .22, .42, 3 + q, **win) for q in (-1, 1)] + [tuer(k, 0, .09, .32, .78, trim=SAND)], ground=False)
    for fc, w, d, o in (("+z", bw, f, 0), ("+x", bd, bw / 2, -Z), ("-x", bd, bw / 2, Z), ("-z", bw, -(Z - bd / 2), 0)):
        with k.on(fc, d, o):
            course(k, -w / 2 - .014, w / 2 + .014, 1.105, .044, .026); course(k, -w / 2 - .012, w / 2 + .012, H - .09, .030, .018)
            for q in (-1, 1): cornerstones(k, q * w / 2, P + .02, H - .11, q, .17, .095 if fc == "+z" else .125) if fc != "-z" else None
            if k.near and fc != "-z": n = round(w / .115); [slab(k, .030, .044, .075, TV, -w / 2 + w * (i + .5) / n, H - .065, .036, "painted", 0, "-z") for i in range(n)]   # small brackets under the eaves
    k.hip(bw, bd, H, .52, "roof", ridge=.12, z=Z, over=.125, fascia=TV)
    # the lookout on the roof: glass on all sides, its own little roof
    with k.at(0, 0, Z):
        a = .185; y0, y1 = H + .30, H + .70
        for s in ("+z", "+x", "-z", "-x"):
            with k.on(s, a): wand(k, -a, a, y0, y1, TV, [fen(k, q * .085, y1 - .205, .135, .165, "win:4", frame=TV, sill=None, bars=(1, 2), depth=.03, t=.014) for q in (-1, 1)] if not k.far else [fen(k, 0, y1 - .20, .30, .16, "win:4", sill=None)], ground=False, detail=9, surf="painted"); course(k, -a - .012, a + .012, y1 - .235, .024, .020, SAND)
        k.hip(2 * a, 2 * a, y1, .19, "roof", over=.060, fascia=TV, gutter=False); k.lathe([(.022, 0), (.030, .016), (.014, .040), (.028, .062), (.026, .076), (.008, .10), (.005, .20), (0, .25)], ZINC, 9, 0, y1 + .20, 0, surf="metal", keep=True)
    schlot(k, -.40, H + .16, Z - .12, .62, .14, pots=2); schlot(k, .40, H + .16, Z - .12, .58, .14, pots=1, smoke=False)
    # the front garden: gate posts, low wall with a railing, box balls, a bird bath
    for q in (-1, 1):
        slab(k, .095, .44, .095, SAND, q * .325, 0, .92, b=.012, vert=True, keep=True); slab(k, .125, .030, .125, SAND, q * .325, .435, .92, b=.010, keep=not k.far); k.ball(.046, SAND, q * .325, .508, .92, seg=10, surf="ashlar"); k.block(q * .325 - .05, q * .325 + .05, .87, .97)
        a, b = sorted((q * .375, q * .95)); lowwall(k, (a, .92), (b, .92), .12, .07); ironrail(k, (a, .92), (b, .92), .150, .17); hedge(k, a + (.02 if q > 0 else 0), b - (0 if q > 0 else .02), .77, .865, .22, seed=3 + q, size=.12, gap=.08); stonetub(k, q * .50, f + .16, .090, .100, 4 + q)
        with k.at(q * .275, 0, .90, ry=math.pi / 2 + q * -.25): ironrail(k, (0, 0), (.25, 0), .05, .30)
    if not k.far: k.block(.60, .74, .50, .64); k.lathe([(.060, 0), (.052, .02), (.022, .04), (.026, .14), (.020, .20), (.050, .225), (.090, .250), (.095, .262), (.084, .262), (.060, .248)], "#FFFFFF", 12, .67, .010, .57, surf="ashlar", cap=False); k.disc(.080, "#5F8790", .67, .266, .57, 12, surf="painted")
    parkbench(k, -.74, .56, math.pi / 2, .42); treelet(k, -.78, -.72, 1.9, .42, 7, ("oak", "beech1"), n=58, size=.27); hedge(k, .84, .96, -.90, .30, .40, seed=8)
    for i, x in enumerate((-.60, .60)): shrub(k, x * .98, f + .075, .16, .20, ("leafy", "rose")[i], 9, seed=30 + i)
    k.anchor("work", .52, 0, .74); k.seam(bw + .04, bd + .04, 0, Z, skip=[(-.42, .42, .2, .7)]); k.tufts([(-.96, .97), (-.44, .97), (.45, .98), (.95, .97), (-.94, .1), (-.95, -.4), (.2, -.94), (.6, .50)])

# ---------- a building site ----------
YEL, RED, WHT, STEEL, CONC = "#D9A52E", "#B5423A", "#E9E5DA", "#8D959B", "#BDB9AF"
def treppe(w, h0, h1, n):
    """The end of an unfinished wall: it steps down course by course."""
    return [(w / n, h0 + (h1 - h0) * i / max(1, n - 1)) for i in range(n)]
def mauer(k, a, b, steps, t=.080, y=.075):
    """An unfinished brick wall from a to b (x, z): steps = [(share of the length, height or (sill, head, top) for a window), ...]."""
    L = math.dist(a, b); ry = -math.atan2(b[1] - a[1], b[0] - a[0]); x = 0; run = []
    for w, h in steps:   # neighbours of equal height become one piece
        if run and run[-1][1] == h and not isinstance(h, tuple): run[-1][0] += w * L
        else: run.append([w * L, h])
    with k.at(a[0], y, a[1], ry=ry):
        k.block(0, L, -t / 2, t / 2); hide = ("-y", "-x", "+x") if k.far else ("-y",)
        for w, h in run:
            c = x + w / 2; x += w
            if not isinstance(h, tuple):
                if h: quader(k, w, h, t, c, 0, 0, hide=hide)
                continue
            lo, hi, top = h; quader(k, w, lo, t, c, 0, 0, hide=hide); slab(k, w + .10, .055, t + .008, CONC, c, hi, 0, "plaster", .003 if k.near else 0, keep=True)
            if top > hi + .06: quader(k, w, top - hi - .055, t, c, hi + .055, 0, hide=hide)
def striped(k, x0, x1, y, z=0, h=.050, n=None):
    """A red and white barrier board."""
    n = n or max(3, round((x1 - x0) / (.115 * (1, 1, 2.6)[k.lod]))); w = (x1 - x0) / n
    if k.far: [k.poly([(x0 + w * i, y, z), (x0 + w * i + w, y, z), (x0 + w * i + w, y + h, z), (x0 + w * i, y + h, z)], [(0, 0), (.1, 0), (.1, .1), (0, .1)], RED if i % 2 == 0 else WHT, "painted", (0, 0, 1), two=True) for i in range(n)]; return
    for i in range(n): k.box(w, h, .014, RED if i % 2 == 0 else WHT, x0 + w * (i + .5), y, z, b=0, hide=("-x" if i else "") + ("+x" if i < n - 1 else ""), wob=0, keep=True)
def barrier(k, x0, x1, z, lamp=True):
    """A stand of barrier boards on rubber feet, with a yellow lamp."""
    k.block(x0, x1, z - .04, z + .04)
    with k.at(0, 0, z):
        striped(k, x0, x1, .235); striped(k, x0, x1, .105)
        for x in (x0 + .05, x1 - .05): slab(k, .030, .320, .022, WHT, x, .012, -.018, "painted", .003, vert=True, keep=not k.far); slab(k, .060, .030, .220, "#3B3A3A", x, 0, 0, "painted", .008, keep=not k.far)
        if lamp and not k.far:
            for x in (x0 + .05,): k.cyl(.020, .020, .022, "#3B3A3A", x, .330, -.018, 8); k.ball(.027, "#E8A23A", x, .372, -.018, seg=9); k.anchor("light", x, .372, 0)
def meshfence(k, a, b, h=.46):
    """Panels of a wire fence in concrete feet."""
    L = math.dist(a, b); n = max(1, round(L / (1.3 if k.far else .62))); w = L / n; ry = -math.atan2(b[1] - a[1], b[0] - a[0])
    with k.at(a[0], 0, a[1], ry=ry):
        k.block(0, L, -.03, .03)
        for i in range(n):
            x0, x1 = w * i + .012, w * (i + 1) - .012; k.pic((x0 + x1) / 2, .045, x1 - x0, h - .05, "wire", 0, "#A9AEB2", "cut", (0, 0, 1, 1), two=True, n=(0, 0, 1))
            if not k.far:
                for x in (x0, x1): k.tube([(x, .02, 0), (x, h, 0)], .0075, STEEL, 5, "metal", keep=True)
                for y in (.045, h - .004): k.tube([(x0, y, 0), (x1, y, 0)], .0060, STEEL, 5, "metal", keep=k.near)
            slab(k, .050, .050, .170, CONC, x0 - .012, 0, 0, "plaster", .010, keep=False)
def cone(k, x, z, s=1):
    """A traffic cone."""
    if k.far: return
    k.box(.085 * s, .010, .085 * s, "#C4582E", x, .012, z, b=.003, wob=0); k.lathe([(.033 * s, 0), (.025 * s, .040 * s)], "#C4582E", 10, x, .022, z, cap=False); k.lathe([(.025 * s, 0), (.017 * s, .036 * s)], WHT, 10, x, .022 + .040 * s, z, cap=False); k.lathe([(.017 * s, 0), (.007 * s, .045 * s)], "#C4582E", 10, x, .022 + .076 * s, z)
def pallet(k, x, z, load="brick", ry=0, w=.27, d=.21, h=.17):
    """A pallet with bricks, sacks of cement or planks."""
    k.block(x - w / 2, x + w / 2, z - d / 2, z + d / 2)
    with k.at(x, .014, z, ry=ry):
        for q in (-1, 0, 1): k.box(w, .022, .030, WOOD2, 0, 0, q * (d / 2 - .015), b=0, surf="timber", wob=0) if not k.far else None
        k.box(w, .012, d, WOOD2, 0, .022, 0, b=0, surf="planks", wob=0) if not k.far else None
        if load == "brick": quader(k, w - .02, h, d - .02, 0, .034, 0); quader(k, w * .46, .055, d - .03, -w * .22, .034 + h, 0) if not k.far else None; [k.box(.010, h + .004, d - .012, "#4E5357", q * w * .26, .034, 0, b=0, wob=0) for q in (-1, 1)] if k.near else None
        else:
            r = random.Random(5)
            for j in range(3 if not k.far else 1):
                for q in (-1, 1): k.box(w * .47, .046 * (1 if not k.far else 3), d - .03, "#CFC7B2" if (j + q) % 3 else "#C4BAA2", q * w * .245 + r.uniform(-.006, .006), .034 + .042 * j, r.uniform(-.006, .006), b=.018, surf="plaster", keep=not k.far)
def scaffold(k, x0, x1, z, depth=.17, h=1.62, levels=(.50, 1.02), bays=3):
    """A steel scaffold: standards in two rows, decks of planks, rails, a brace, a ladder."""
    R, C = .0095, "#A6ADB1"; T = lambda p, q, r=R: k.tube([p, q], r, C, 5, "metal", keep=True); xs = [x0 + (x1 - x0) * i / bays for i in range(bays + 1)]
    for x in xs:
        for zz in (z, z + depth):
            if k.far and zz == z: continue
            T((x, .02, zz), (x, h, zz), R * (1 if not k.far else 1.6)); slab(k, .055, .012, .055, STEEL, x, .012, zz, "metal", 0, keep=False)
        k.block(x - .02, x + .02, z + depth - .03, z + depth + .03)
        if not k.far: [T((x, y - .012, z), (x, y - .012, z + depth), .008) for y in levels]
    for y in levels:
        k.box(x1 - x0 + .05, .018, depth + .01, "#B08F63", (x0 + x1) / 2, y, z + depth / 2, surf="planks", b=.003, wob=.002, keep=True)
        for dy in ((.16, .30) if not k.far else (.30,)): T((x0, y + dy, z + depth), (x1, y + dy, z + depth), .0075)
        if k.near: slab(k, x1 - x0, .045, .010, "#B08F63", (x0 + x1) / 2, y + .018, z + depth - .012, "timber", 0)
    if not k.far:
        T((xs[0], .03, z + depth + .012), (xs[1], levels[0] + .42, z + depth + .012), .007); T((xs[-1], .03, z + depth + .012), (xs[-2], levels[0] + .42, z + depth + .012), .007); T((x0, levels[1] + .30, z), (x0, levels[1] + .30, z + depth), .0075); T((x1, levels[1] + .30, z), (x1, levels[1] + .30, z + depth), .0075)
        xl = xs[1] + .10   # the ladder
        for q in (0, .085): k.tube([(xl + q, .02, z + depth + .13), (xl + q, levels[0] + .30, z + depth - .01)], .0070, WOOD2, 5, "timber", keep=True)
        m = 9 if k.near else 5
        for i in range(1, m): t = i / m; k.tube([(xl, .02 + t * (levels[0] + .28), z + depth + .13 - t * .14), (xl + .085, .02 + t * (levels[0] + .28), z + depth + .13 - t * .14)], .0050, WOOD2, 4, "timber", keep=True)
def crane(k, x, z, H=2.75, jib=1.35, back=.50, ry=-.79 * math.pi):
    """A small tower crane; its jib turns slowly to and fro."""
    a = .085; k.block(x - .17, x + .17, z - .17, z + .17); lat = lambda x0, y0, w, h, zz: k.pic(x0, y0, w, h, "lattice", zz, YEL, "cut", (0, 0, 1, 1), two=True, n=(0, 0, 1))
    k.box(.34, .10, .34, CONC, x, .0, z, surf="plaster", b=.010, keep=True); [k.box(.10, .10, .30, CONC, x + q * .11, .10, z, surf="plaster", b=.010) for q in (-1, 1)] if not k.far else None
    n = round(H / (.17 * (1, 2, 6)[k.lod]))
    with k.at(x, .10, z):
        for q, r in ((-1, -1), (1, -1), (1, 1), (-1, 1)): k.tube([(q * a, 0, r * a), (q * a, H - .10, r * a)], .0105 * (1 if not k.far else 1.5), YEL, 4, keep=True)
        for f in ("+z", "+x", "-z", "-x"):
            with k.on(f, a): [lat(0, (H - .10) * i / n, 2 * a, (H - .10) / n, 0) for i in range(n)]
    with k.part("ausleger", (x, H, z)):
        with k.at(x, H, z, ry=ry):
            k.cyl(.10, .10, .045, "#5C6266", 0, -.010, 0, 12, keep=not k.far); b = .055; L = jib
            for q in (-1, 1): k.tube([(-back, .055, q * b), (L, .055, q * b)], .0090, YEL, 4, keep=True)
            k.tube([(0, .165, 0), (L - .06, .165, 0)], .0090, YEL, 4, keep=True); m = round(L / (.15 * (1, 2, 4)[k.lod]))
            for q in (-1, 1):   # the leaning sides of the jib
                for i in range(m): x0, x1 = L * i / m, L * (i + 1) / m; k.quad([(x0, .055, q * b), (x1, .055, q * b), (x1, .165, 0), (x0, .165, 0)], "lattice", YEL, "cut", n=(0, .3, q), two=True)
            k.tube([(-.030, .04, 0), (0, .46, 0), (.030, .04, 0)], .012, YEL, 5, keep=True); k.tube([(0, .455, 0), (L * .72, .168, 0)], .0040, "#4C5054", 4, keep=not k.far); k.tube([(0, .455, 0), (-back + .06, .060, 0)], .0040, "#4C5054", 4, keep=not k.far)
            k.box(.17, .17, .15, CONC, -back + .09, -.07, 0, surf="plaster", b=.008, keep=True)
            k.box(.105, .150, .105, "#E6E2D6", .085, -.115, .115, b=.010, keep=True, wob=0)   # the driver's cabin
            if not k.far:
                with k.at(.085, -.115, .115): k._flat(0, .092, .086, .080, .0545, "#7E9AA6", "painted", 0, 0, False); k.poly([(.0545, .052, .043), (.0545, .052, -.043), (.0545, .132, -.043), (.0545, .132, .043)], [(0, 0), (.1, 0), (.1, .1), (0, .1)], "#7E9AA6", "painted", (1, 0, 0))
            xh = L * .74; k.box(.09, .024, .10, "#5C6266", xh, .030, 0, b=.003, wob=0) if not k.far else None
            [k.tube([(xh + q * .016, .03, 0), (xh + q * .016, -.70, 0)], .0030, "#4C5054", 4, keep=not k.far) for q in (-1, 1)]; k.box(.050, .055, .030, YEL, xh, -.755, 0, b=.004, wob=0) if not k.far else None
            if k.near: k.tube([(xh, -.755, 0), (xh, -.785, 0), (xh + .018, -.800, 0), (xh + .022, -.780, 0)], .0055, "#4C5054", 5)
            k.lathe([(.052, 0), (.066, .115), (.070, .118), (.060, .110)], "#8E5A3A", 11, xh, -.945, 0, cap=False, keep=k.lod == 1) if not k.far else k.box(.12, .115, .12, "#8E5A3A", xh, -.945, 0, b=0); k.disc(.060, "#8F8A80", xh, -.840, 0, 10, surf="gravel") if k.near else None; [k.tube([(xh + q * .064, -.828, 0), (xh, -.790, 0)], .0035, "#4C5054", 4) for q in (-1, 1)] if k.near else None
    k.anim("ausleger", "sway", "y", .16, .42)
def mixer(k, x, z, ry=0):
    """A concrete mixer on two wheels."""
    k.block(x - .13, x + .13, z - .10, z + .10); C = "#CB6A2C"
    with k.at(x, .014, z, ry=ry):
        if k.far: k.ball(.10, C, 0, .24, 0, seg=9, keep=True); return
        for q in (-1, 1): k.tube([(-.10, .0, q * .075), (-.03, .22, q * .085), (.09, .05, q * .080)], .0090, "#3D4246", 5, keep=True)
        k.tube([(-.10, .004, -.075), (-.10, .004, .075)], .0090, "#3D4246", 5); k.tube([(.09, .052, -.105), (.09, .052, .105)], .0070, "#3D4246", 5)
        for q in (-1, 1):
            with k.at(.09, .052, q * .105, rx=math.pi / 2): k.lathe([(.020, -.011), (.050, -.011), (.052, 0), (.050, .011), (.020, .011)], "#2E2F31", 13)
        with k.at(-.015, .235, 0, rz=-.62):
            k.lathe([(.022, -.125), (.070, -.105), (.098, -.050), (.102, .010), (.078, .085), (.060, .125), (.064, .130), (.054, .128), (.050, .100)], C, 16, surf="painted", cap=False, keep=True); k.disc(.052, "#8C877D", 0, .104, 0, 10, surf="gravel"); k.lathe([(.103, -.006), (.110, -.004), (.110, .010), (.103, .012)], "#3D4246", 16, cap=False)
        k.box(.075, .095, .070, "#3D4246", -.095, .150, 0, b=.006, wob=0); k.tube([(-.02, .24, .10), (-.02, .24, .135)], .005, "#3D4246", 5)
        with k.at(-.02, .24, .140, rx=math.pi / 2): k.lathe([(.046, 0), (.052, .004), (.046, .008)], "#3D4246", 12, cap=False)
def barrow(k, x, z, ry=0):
    """A wheelbarrow with sand."""
    if k.far: return
    with k.at(x, .014, z, ry=ry):
        T_, B_ = [(-.10, .175, .075), (.115, .165, .060), (.115, .165, -.060), (-.10, .175, -.075)], [(-.055, .085, .045), (.060, .080, .038), (.060, .080, -.038), (-.055, .085, -.045)]
        for i in range(4): j = (i + 1) % 4; flat(k, [B_[i], B_[j], T_[j], T_[i]], "#6E8577", "metal", two=True)
        flat(k, B_[::-1], "#6E8577", "metal"); k.poly([lerp(p, q, .75) for p, q in zip(B_, T_)], [(0, 0), (.3, 0), (.3, .2), (0, .2)], "#D0B078", "plaster", (0, 1, 0))
        with k.at(.150, .048, 0, rx=math.pi / 2): k.lathe([(.018, -.010), (.044, -.010), (.047, 0), (.044, .010), (.018, .010)], "#2E2F31", 12)
        for q in (-1, 1): k.tube([(.150, .048, q * .018), (.02, .078, q * .045), (-.215, .150, q * .066)], .0062, "#8A5A34", 5, "timber"); k.tube([(-.045, .085, q * .045), (-.065, .0, q * .055)], .0055, "#3D4246", 5)
def cabin(k, x, z, ry=0, color="#3F6C86"):
    """The little cabin every building site has."""
    k.block(x - .12, x + .12, z - .12, z + .12)
    with k.at(x, .012, z, ry=ry):
        slab(k, .235, .52, .235, color, 0, .02, 0, "painted", .012, vert=True, keep=True); slab(k, .255, .050, .255, "#DAD8CF", 0, .535, 0, "painted", .014, keep=True); slab(k, .255, .030, .255, "#4A4F52", 0, 0, 0, "painted", .006)
        if not k.far: k.plaque(0, .265, .175, .430, .008, "#4F7F9B", z=.1175, b=.004, wob=0); [k.plaque(0, .430 + i * .016, .085, .006, .004, "#24394A", z=.1255, slim=True) for i in range(4)] if k.near else None; k.plaque(.070, .270, .018, .040, .010, "#DAD8CF", z=.1255, b=.002, wob=0)
        k.cyl(.012, .012, .10, "#4A4F52", .07, .56, -.07, 7)

def baustelle(k, w, d):
    """A building site: the first brick walls on their slab, a scaffold, a crane, sand, bricks, a mixer, and a fence around it all."""
    hw, hd = w / 2 - .05, d / 2 - .05; bw, bd = w * .60, d * .46; bx, bz = -.10 * (w / 2), -d * .10; x0, x1, z0, z1 = bx - bw / 2, bx + bw / 2, bz - bd / 2, bz + bd / 2; r = random.Random(4)
    k.patch(k.rectpts(-hw, hw, -hd, hd), "soil", .012, "#FFFFFF", .22); k.patch([(x1 - .10, hd - .01), (hw - .05, hd - .01), (hw - .05, z1 + .05), (x1 - .10, z1 + .08)], "gravel", .018)
    k.box(bw + .12, .065, bd + .12, CONC, bx, .010, bz, surf="plaster", b=.008, hide="-y", keep=True)
    # brick walls that grow course by course
    mauer(k, (x0, z0), (x1, z0), [(.12, .92), (.19, (.36, .76, .92)), (.13, .92), (.19, (.36, .76, .92)), (.07, .92)] + treppe(.30, .85, .40, (8, 5, 2)[k.lod])); mauer(k, (x0, z0 + .04), (x0, z1 - .04), [(.16, .92), (.26, (.36, .76, .92)), (.12, .92)] + treppe(.46, .85, .56, (5, 4, 2)[k.lod]))
    mauer(k, (x0, z1), (x1, z1), [(.13, .56), (.19, .34), (.13, .56), (.21, 0), (.12, .56)] + treppe(.22, .50, .34, (4, 3, 1)[k.lod])); mauer(k, (x1, z0 + .04), (x1, z1 - .04), treppe(1, .40, .32, (3, 2, 1)[k.lod]))
    for x, z, h in ((x0 + bw * .52, z0 + bd * .52, 1.04), (x1, z0, 1.10)):   # concrete posts with their steel still showing
        slab(k, .085, h, .085, CONC, x, .07, z, "plaster", .006, vert=True, keep=True); k.block(x - .05, x + .05, z - .05, z + .05)
        for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1)): k.tube([(x + p * .026, h + .05, z + q * .026), (x + p * .030, h + .23 + r.random() * .05, z + q * .030)], .0040, "#7A4B34", 4, "metal") if not k.far else None
    xb = x0 + bw * .26   # a lintel on two props, planks leaning on the wall
    slab(k, bw * .30, .060, .090, CONC, xb, .415, z0, "plaster", .004); [k.tube([(xb + q * bw * .08, .07, z0 + .065), (xb + q * bw * .08, .50, z0 + .065)], .0085, RED, 5) for q in (-1, 1)] if not k.far else None
    for i in range(3 if not k.far else 0): k.bar((x0 + .16 + .045 * i, .075, z0 + .22), (x0 + .15 + .05 * i, .70 + .05 * (i % 2), z0 + .055), .040, .012, "#B9986A", "timber", (0, 0, 1), 0, 0, 9, "", True)
    scaffold(k, x0 - .04, x0 + bw * .82, z1 + .075, bays=3 if w < 2.5 else 4)
    crane(k, hw - .20, -hd + .20)
    # material
    X = hw - .22; pallet(k, X, .02 * d); pallet(k, X + .02, -.17 * d, ry=.08); pallet(k, X - .36 if w > 2.5 else X, .17 * d + .02, "sack", -.06)
    k.lathe([(.205, 0), (.150, .060), (.085, .125), (.030, .165), (0, .172)], "#D6B67E", 18, hw - .30, .008, hd - .30, surf="plaster", rough=.16, sx=1.12, sz=.86, keep=True); k.block(hw - .48, hw - .12, hd - .44, hd - .16)
    if not k.far: k.tube([(hw - .33, .13, hd - .31), (hw - .27, .46, hd - .35)], .0070, "#8A5A34", 5, "timber"); k.box(.060, .075, .008, "#6B7176", hw - .335, .090, hd - .305, rx=.12, rz=-.16, b=.002, surf="metal", wob=0); k.tube([(hw - .295, .462, hd - .35), (hw - .245, .458, hd - .35)], .0070, "#8A5A34", 5, "timber")
    mixer(k, x0 + bw * .56, hd - .20, -.5); barrow(k, x0 + bw * .28, hd - .19, .35); cabin(k, -hw + .15, -hd + .15, .06)
    for i in range(5 if not k.far else 0): y, xx = (.040, i) if i < 3 else (.090, i - 2.5); k.tube([(-hw + .10 + xx * .055, y, .06), (-hw + .10 + xx * .055, y, .62)], .026, "#A35B3C", 8, "plaster", keep=True)   # drain pipes
    k.box(.10, .050, .60, "#B9986A", -hw + .16, .012, .34, b=0, wob=0) if k.far else None
    for i in range(12 if k.near else 0): k.rock(r.uniform(-hw + .1, hw - .1), .010, r.uniform(-hd + .1, hd - .1), .030 + r.random() * .03, .022, .030 + r.random() * .02, seed=i, sub_=0)
    # the fence: barriers in front with a way in, wire panels on the other sides
    g0, g1 = hw - .74, hw - .30; barrier(k, -hw + .62, g0, hd - .01); barrier(k, g1, hw, hd - .01); meshfence(k, (-hw, -hd), (hw, -hd)); meshfence(k, (hw, -hd), (hw, hd - .06)); meshfence(k, (-hw, hd), (-hw, -hd))
    for q in (-1, 1): k.box(.034, .74, .034, WHT, -hw + .30 + q * .26, 0, hd - .02, vert=True, b=.004, wob=.002, keep=True); k.block(-hw + .02, -hw + .58, hd - .05, hd + .02)
    with k.at(0, 0, hd): k.sign("baustelle", -hw + .30, .640, .56, .002); striped(k, -hw + .02, -hw + .58, .30, -.010)
    cone(k, g0 + .02, hd - .10); cone(k, g1 + .03, hd - .13, .92); cone(k, x1 + .06, z1 + .10, .95); k.anchor("work", x0 + bw * .40, .02, hd - .10); k.tufts([(-hw - .01, hd - .2), (-hw + .1, -hd - .02), (.2, -hd - .02), (hw + .01, .2), (hw, -.4)])

@asset("site", 2, 2, "homes", seed=71)
def site(k): baustelle(k, 2, 2)
@asset("site-3x2", 3, 2, "homes", seed=73)
def site32(k): baustelle(k, 3, 2)

# ---------- station and library ----------
def trolley(k, x, z, ry=0):
    """A luggage cart with suitcases."""
    if k.far: return
    k.block(x - .16, x + .16, z - .10, z + .10)
    with k.at(x, .016, z, ry=ry):
        k.box(.30, .018, .16, "#6A4E39", 0, .070, 0, surf="planks", b=.003, wob=0)
        for a in (-.10, .10):
            for q in (-1, 1):
                with k.at(a, .038, q * .070, rx=math.pi / 2): k.lathe([(.012, -.007), (.034, -.007), (.036, 0), (.034, .007), (.012, .007)], IRON, 10)
        k.tube([(-.145, .080, -.06), (-.165, .30, -.06), (-.165, .30, .06), (-.145, .080, .06)], .0065, IRON, 5)
        for w, h, d, c, X, Y in ((.17, .115, .070, "#8A5A3A", .02, .088), (.13, .095, .065, "#3F5F6B", -.03, .203), (.095, .14, .060, "#A8453A", .105, .088)): slab(k, w, h, d, c, X, Y, 0, "painted", .010, keep=True); [slab(k, .012, h + .004, d + .006, "#5B3E2B", X + q * w * .28, Y - .002, 0, "painted", 0) for q in (-1, 1)] if k.near else None; k.tube([(X - .022, Y + h, 0), (X - .018, Y + h + .016, 0), (X + .018, Y + h + .016, 0), (X + .022, Y + h, 0)], .004, "#5B3E2B", 5) if k.near else None
def semaphore(k, x, z, h=1.95):
    """An old railway signal with a red and white arm."""
    k.block(x - .05, x + .05, z - .05, z + .05); k.box(.12, .07, .12, CONC, x, 0, z, b=.008, surf="plaster", keep=not k.far); k.tube([(x, .05, z), (x, h, z)], .020, "#D9D5CA", 6, "metal", keep=True)
    with k.at(x, h - .12, z + .030, rz=.0): slab(k, .42, .058, .010, RED, .19, -.029, 0, "painted", .002, keep=True); slab(k, .05, .060, .012, WHT, .30, -.030, 0, "painted", 0) if not k.far else None; slab(k, .080, .090, .012, RED, .395, -.045, 0, "painted", .003, keep=not k.far)
    if not k.far:
        k.box(.045, .075, .045, IRON, x - .045, h - .165, z, b=.004, wob=0); k.ball(.014, "#7FB08A", x - .045, h - .125, z + .028, seg=7)
        for i in range(11 if k.near else 5): y = .22 + (h - .5) * i / (10 if k.near else 4); k.tube([(x - .045, y, z - .012), (x + .045, y, z - .012)], .0045, IRON, 4)
    k.ball(.026, "#D9D5CA", x, h + .012, z, seg=7)
def track(k, x0, x1, z, gauge=.20):
    """A piece of railway line."""
    k.patch(k.rectpts(x0, x1, z - .17, z + .17), "gravel", .020)
    for i in range(round((x1 - x0) / (.125 * (1, 2, 5)[k.lod]))): lite(k, (x0 + .06 + .125 * (1, 2, 5)[k.lod] * i, .030, z - .145), (x0 + .06 + .125 * (1, 2, 5)[k.lod] * i, .030, z + .145), .050, .030, "#54443A", up=(0, 1, 0), keep=not k.far)
    for q in (-1, 1): lite(k, (x0, .060, z + q * gauge / 2), (x1, .060, z + q * gauge / 2), .016, .034, "#7A6A5E", "metal", up=(0, 1, 0), keep=True); k.block(x0, x1, z + q * gauge / 2 - .01, z + q * gauge / 2 + .01)

@asset("bahnhof", 3, 2, "homes", seed=83, colors=dict(roof="#5E666B", door="#4C5F55"))
def bahnhof(k):
    """The little station: a tall middle of brick with a clock in its gable, a waiting room under an iron canopy, a wooden goods shed with a ramp, a track behind."""
    f, b = .34, -.44; Z = (f + b) / 2; bd = f - b; P, H1, H, rise = .10, 1.00, 1.84, .50; mw = 1.00; TR = SAND; TV = "#E9E2CF"; win = dict(frame=TV, trim=TR, tw=.030)
    k.patch(k.rectpts(-1.44, 1.44, f - .05, .97), "paving", cell=.26); k.patch(k.rectpts(-1.44, 1.44, -.64, b + .05), "paving", cell=.4); track(k, -1.46, 1.46, -.81)
    lite(k, (-1.44, .045, -.635), (1.44, .045, -.635), .050, .09, SAND, "ashlar", up=(0, 1, 0), keep=True)
    # the middle
    k.plinth(mw, bd, P, z=Z)
    with k.on("+z", f):
        wand(k, -mw / 2, mw / 2, .08, H, "#FFFFFF", [tor(k, 0, P - .02, .44, .84, "door", arch=.16, trim=TR, tw=.046, frame=TV, step=1, lamp=False, kind="panel"), fen(k, -.27, 1.27, .23, .40, 4, arch=.10, bars=(2, 2), **win), fen(k, .27, 1.27, .23, .40, 0, arch=.10, bars=(2, 2), **win)], surf="brick", gable=(0, H + rise, mw / 2), ground=False)
        k.sign("bahnhof", 0, 1.125, .62, .006); course(k, -mw / 2 - .012, mw / 2 + .012, H - .01, .050, .034, TR)
        with k.at(0, H + .190, .006, rx=math.pi / 2): clockface(k, .115); k.lathe([(.142, 0), (.142, .022), (.112, .026), (.112, .010)] if k.near else [(.142, .008), (.112, .020)], SAND, 18, surf="ashlar", cap=False) if not k.far else None
        if k.near:
            for ang, L, w in ((-1.9, .052, .010), (.95, .078, .007)): k.bar((0, H + .190, .0195), (math.sin(ang) * L, H + .190 + math.cos(ang) * L, .0195), w, .004, "#23232A", "painted", (0, 0, 1), 0, 0, 9, "-z")
        for q in (-1, 1): cornerstones(k, q * mw / 2, P + .02, .90, q, .15, .10); cornerstones(k, q * mw / 2, 1.08, H - .05, q, .15, .10)
        [k.walllamp(q * .355, .74) for q in (-1, 1)]
    for s_, face in ((1, "+x"), (-1, "-x")):
        with k.on(face, mw / 2, -s_ * Z): wand(k, -bd / 2, bd / 2, .08, H, "#FFFFFF", [fen(k, 0, 1.33, .22, .34, 3 if s_ > 0 else 6, arch=.09, bars=(2, 2), **win)], surf="brick", ground=False, detail=(.4, .7, 9)[k.lod]); course(k, -bd / 2, bd / 2, H - .01, .050, .034, TR); [cornerstones(k, q * bd / 2, 1.50, H - .05, q, .15, .10) for q in (-1, 1)]
    with k.on("-z", -b), low(k): wand(k, -mw / 2, mw / 2, .08, H, "#FFFFFF", [tuer(k, 0, P - .02, .38, .80, arch=.12, trim=TR), fen(k, -.27, 1.27, .23, .40, 5, arch=.10, **win), fen(k, .27, 1.27, .23, .40, 6, arch=.10, **win)], surf="brick", gable=(0, H + rise, mw / 2), ground=False); course(k, -mw / 2, mw / 2, H - .01, .050, .034, TR)
    dach(k, bd, mw, H, rise, "roof", z=Z, ry=-math.pi / 2, over=.11, ends=.10, barge=TV, rafters=OAK2, gap=.22, sag=.010); schlot(k, .24, H + .26, Z - .12, .52, .14, pots=1)
    k.lathe([(.020, 0), (.028, .014), (.012, .034), (.024, .056), (.006, .10), (0, .19)], ZINC, 8, 0, H + rise + .03, f + .10, surf="metal")
    # the waiting room on the left
    lx0, lx1 = -1.36, -mw / 2; lw, lm = lx1 - lx0, (lx0 + lx1) / 2; ld, LZ = bd - .10, Z; lf = LZ + ld / 2; LH, lr = 1.02, .40
    k.plinth(lw, ld, P, x=lm, z=LZ)
    with k.on("+z", lf): wand(k, lx0, lx1, .08, LH, "#FFFFFF", [fen(k, -1.03, .38, .46, .44, "shop:bahn", frame=TV, trim=TR, bars=(4, 1), tw=.034), tuer(k, -.625, P, .19, .70, arch=.07, trim=TR, straps=False, step=False)], surf="brick", ground=False, corners=(.016, 0)); cornerstones(k, lx0, P + .02, LH - .04, -1, .15, .10)
    with k.on("-x", -lx0, LZ): wand(k, -ld / 2, ld / 2, .08, LH, "#FFFFFF", [fen(k, q * .16, .40, .20, .42, 5, arch=.09, bars=(2, 2), **win) for q in (-1, 1)], surf="brick", gable=(0, LH + lr, ld / 2), ground=False); [cornerstones(k, q * ld / 2, P + .02, LH - .04, q, .15, .10) for q in (-1, 1)]; course(k, -ld / 2, ld / 2, LH - .01, .044, .030, TR)
    with k.on("-z", -(LZ - ld / 2)), low(k): wand(k, -lx1, -lx0, .08, LH, "#FFFFFF", [fen(k, 1.15, .40, .22, .42, 5, **win), fen(k, .75, .40, .22, .42, 5, **win)], surf="brick", ground=False)
    dach(k, lw - .10, ld, LH, lr, "roof", x=lm - .05, z=LZ, over=.10, ends=.10, barge=TV, rafters=OAK2, gap=.22, sag=.010, gutter=True)
    # the goods shed on the right: boards on a stone foot, a sliding door, a ramp
    rx0, rx1 = mw / 2, 1.34; rw, rm = rx1 - rx0, (rx0 + rx1) / 2; rd = bd - .16; rf = Z + rd / 2; RH, rr = .98, .38
    k.plinth(rw, rd, .18, x=rm, z=Z)
    with k.on("+z", rf): boarding(k, rx0, rx1, .16, RH, WOOD, seed=3); slab(k, .62, .030, .030, IRON, rm + .03, .895, .034, "metal", 0, keep=not k.far)
    with k.on("+z", rf + .026):   # the sliding door hangs in front of the boards
        boarding(k, rm - .20, rm + .20, .20, .88, "door", w=.10, seed=8, dz=.004)
        if not k.far:
            for y in (.24, .54, .84): k.plaque(rm, y, .40, .045, .016, "door*.8", surf="timber", b=.003, wob=0)
            for q in (0, 1): lite(k, (rm - .18, .27 + .30 * q, .010), (rm + .18, .51 + .30 * q, .010), .036, .014, "door*.8", up=(0, 0, 1))
            [k.box(.030, .060, .030, IRON, rm + q * .14, .865, .012, b=0, wob=0, surf="metal") for q in (-1, 1)]
    with k.on("+x", rx1, -Z): boarding(k, -rd / 2 - .004, rd / 2 + .004, .16, lambda x: RH + rr * (1 - abs(x) / (rd / 2)) + .008, WOOD, [fen(k, 0, .52, .24, .26, "dark", frame=TV, trim=TV, trimsurf="painted", sill=TV, tw=.022, depth=.04)], breaks=(0,), seed=9)
    with k.on("-z", -(Z - rd / 2)): boarding(k, -rx1, -rx0, .16, RH, WOOD, seed=12)
    dach(k, rw - .09, rd, RH, rr, "roof", x=rm + .045, z=Z, over=.12, ends=.09, barge=WOOD2, rafters=OAK2, gap=.22, sag=.014, gutter=False)
    k.box(rw - .04, .170, .26, "#A98B69", rm + .02, 0, rf + .13, surf="planks", b=.006, hide="-y-z", keep=True); k.block(rx0 + .02, rx1, rf, rf + .26); slab(k, .20, .085, .10, "#A98B69", rx0 + .16, 0, rf + .31, "planks", .004, hide="-y", keep=not k.far)
    if not k.far: k.crate(rx1 - .13, .17, rf + .12, None, .17, .13, .11, .1); k.crate(rx1 - .13, .285, rf + .115, "apfel", .16, .12, .09, -.12); [k.lathe([(.036, 0), (.040, .010), (.040, .085), (.024, .110), (.026, .128), (.032, .132), (.030, .140), (0, .146)], ZINC, 11, rx0 + .075 + i * .090, .17, rf + .085 + .03 * i, surf="metal") for i in range(2)]
    # the iron canopy in front of the waiting room
    cy, cz, x0, x1 = .985, .76, lx0 + .02, lx1 - .015
    flat(k, [(x0, cy - .035, cz), (x1, cy - .035, cz), (x1, cy + .045, lf), (x0, cy + .045, lf)], ZINC, "metal", (0, 1, .15)); flat(k, [(x0, cy + .035, lf), (x1, cy + .035, lf), (x1, cy - .045, cz), (x0, cy - .045, cz)], WOOD2, "planks", (0, -1, 0))
    if k.near: [k.tube([(x0 + (x1 - x0) * i / 7, cy + .050, lf), (x0 + (x1 - x0) * i / 7, cy - .030, cz)], .0055, ZINC, 5, "metal") for i in range(8)]
    lite(k, (x0, cy - .050, cz - .012), (x1, cy - .050, cz - .012), .024, .044, "#3F5650", "painted", up=(0, 1, 0), keep=True); n = round((x1 - x0) / .062)
    if k.near: [k.poly([(x0 + (x1 - x0) * i / n + .003, cy - .070, cz + .002), (x0 + (x1 - x0) * (i + .5) / n, cy - .150, cz + .002), (x0 + (x1 - x0) * (i + 1) / n - .003, cy - .070, cz + .002), (x0 + (x1 - x0) * (i + 1) / n - .003, cy - .030, cz + .002), (x0 + (x1 - x0) * i / n + .003, cy - .030, cz + .002)], [(0, .08), (.03, 0), (.06, .08), (.06, .12), (0, .12)], TV, "painted", (0, 0, 1), two=True) for i in range(n)]
    for x in (x0 + .04, (x0 + x1) / 2, x1 - .04):
        k.block(x - .03, x + .03, cz - .06, cz); k.lathe([(.042, 0), (.042, .03), (.028, .045), (.024, .12), (.018, .14), (.015, .60), (.022, .62), (.015, .64), (.014, .90)] if k.near else [(.030, 0), (.017, .15), (.015, .90)], "#3F5650", 8, x, .016, cz - .03, keep=True)
        if not k.far: [k.tube([(x, .70, cz - .03), (x + q * .06, .86, cz - .03), (x + q * .15, .925, cz - .03)], .0065, "#3F5650", 5, keep=k.near) for q in (-1, 1) if x0 < x + q * .15 < x1]; k.tube([(x, .93, cz - .03), (x, 1.0, lf)], .008, "#3F5650", 5)
    parkbench(k, -1.07, lf + .13, 0, .46, "#8A5F3C"); trolley(k, -.70, .62, .5)
    with k.on("+z", f):
        if not k.far: k.plaque(.405, .42, .150, .26, .014, OAK2, surf="timber", b=.004, wob=0); k.pic(.405, .30, .130, .235, "times", .0155)
    k.anchor("read", .405, .016, f + .34, math.pi); stonetub(k, -.38, f + .13, .080, .085, 6); lamppost(k, 1.32, .82, 1.32)
    for i in range(3 if not k.far else 0): x = .72 + i * .17; k.tube([(x, .016, .80), (x, .20, .80), (x, .20, .58), (x, .016, .58)], .0070, ZINC, 5, "metal")   # bicycle stands
    bike(k, .785, .69, math.pi / 2, "#7C3F38", .05); semaphore(k, 1.28, -.58); k.anchor("queue", 0, .016, .80, math.pi); k.anchor("work", .20, .016, .56)
    k.seam(mw + .9, bd, 0, Z, skip=[(-1.4, 1.4, .1, .6)], gap=.16); k.tufts([(-1.45, .9), (1.45, .4), (-1.44, -.66), (1.0, -.62), (.2, -.985), (-.9, -.98), (1.44, -.95), (.55, .975)])

BOOKS = ("#A8453A", "#3F5F7A", "#5C7A55", "#C9A24B", "#7A5478", "#D8CDB4", "#B9683E", "#46606A")
def books(k, x0, x1, y, z, h=.085, d=.06, seed=1):
    """A row of books standing on a board."""
    r = random.Random(seed); x = x0
    if not k.near: k.quad([(x0, y, z + d / 2), (x1, y, z + d / 2), (x1, y + h * .9, z + d / 2), (x0, y + h * .9, z + d / 2)], k.cell("shop:buch", .16, .46, .84, .60), surf="shops", n=(0, 0, 1)); return
    while x < x1 - .010:
        w = min(x1 - x, r.uniform(.012, .026)); hh = h * r.uniform(.72, 1); c = BOOKS[int(r.random() * len(BOOKS))]; k.box(w - .001, hh, d * r.uniform(.85, 1), c, x + w / 2, y, z, b=0, hide="-y", wob=0); x += w
def owl(k, x, y, z, s=1):
    """A stone owl, the bird of the library."""
    k.lathe([(.040 * s, 0), (.052 * s, .030 * s), (.054 * s, .070 * s), (.040 * s, .110 * s), (.036 * s, .120 * s)], "#FFFFFF", 11, x, y, z, surf="ashlar", keep=True); k.ball(.046 * s, "#FFFFFF", x, y + .142 * s, z, sy=.88, seg=11, surf="ashlar", keep=True)
    if k.near:
        for q in (-1, 1): k.lathe([(.014 * s, 0), (.004 * s, .020 * s), (0, .030 * s)], "#FFFFFF", 5, x + q * .026 * s, y + .168 * s, z, surf="ashlar"); k.ball(.015 * s, "#E3C36A", x + q * .017 * s, y + .148 * s, z + .036 * s, seg=7); k.ball(.007 * s, "#23232A", x + q * .017 * s, y + .148 * s, z + .048 * s, seg=5, keep=True); k.ball(.030 * s, "#FFFFFF", x + q * .040 * s, y + .060 * s, z - .004, sx=.55, sy=1.5, seg=7, surf="ashlar")
        k.lathe([(.007 * s, 0), (0, -.018 * s)][::-1], "#C99A4B", 5, x, y + .140 * s, z + .046 * s)

@asset("buecherei", 2, 2, "homes", seed=97, colors=dict(wall="#AEB99C", roof="#8A4E3E", door="#7A3F33"))
def buecherei(k):
    """The town library: a round window in a broad curbed gable, tall windows full of books, an owl over the door, books to read outside."""
    Z, bw, bd, P, H = -.24, 1.38, 1.12, .12, 1.18; f = Z + bd / 2; TV = "#EEE8DA"; hw = bw / 2; kx, ky, top = .50, .46, .76; win = dict(frame=TV, trim=SAND, tw=.032)
    k.plinth(bw, bd, P, z=Z); k.patch([(-.24, .97), (.24, .97), (.26, .62), (.84, .60), (.84, f + .02), (-.30, f + .02)], "paving", cell=.2)
    with k.on("+z", f):
        wand(k, -hw, hw, .10, H, "wall", [tor(k, 0, P - .03, .38, .82, "door", arch=.14, trim=SAND, tw=.044, frame=TV, step=2, lamp=False, kind="panel")] + [fen(k, q * .455, .34, .30, .58, 2, arch=.13, bars=(2, 2), **win) for q in (-1, 1)], ground=False)
        wand(k, -kx, kx, H, H + ky, "wall", [fen(k, 0, H + .11, .52, .30, "shop:buch", arch=.24, bars=(4, 1), **win)], gable=(0, H + top, kx), ground=False, corners=0)
        S = LAYERS["plaster"]["size"]
        for q in (-1, 1): t = [(q * kx, H, 0), (q * hw, H, 0), (q * kx, H + ky, 0)]; t = t if q > 0 else [t[1], t[0], t[2]]; k.poly(t, [(a[0] / S, a[1] / S) for a in t], "wall", "plaster", (0, 0, 1))
        course(k, -hw - .014, hw + .014, H, .046, .030); [slab(k, .052, ky - .03, .016, "wall*1.12", q * kx, H + .046, .004, "plaster", .004, vert=True, hide="-y-z", keep=not k.far) for q in (-1, 1)]; k.sign("buecherei", 0, 1.058, .60, .008)
        for q in (-1, 1): k.walllamp(q * .245, .72); cornerstones(k, q * hw, P + .02, H - .04, q, .16, .115)
    for s_, face in ((1, "+x"), (-1, "-x")):
        with k.on(face, hw, -s_ * Z):
            wand(k, -bd / 2, bd / 2, .10, H, "wall", [fen(k, q * .33, .36, .25, .54, ((2, 4, 0), (6, 2, 4))[s_ < 0][q + 1], arch=.11, bars=(2, 2), **win) for q in (-1, 0, 1)], ground=False); course(k, -bd / 2, bd / 2, H, .046, .030)
            for q in (-1, 1): cornerstones(k, q * bd / 2, P + .02, H - .04, q, .16, .11)
    with k.on("-z", -(Z - bd / 2)), low(k):
        wand(k, -hw, hw, .10, H, "wall", [fen(k, q * .42, .40, .26, .46, 4 + q, **win) for q in (-1, 1)] + [tuer(k, 0, .08, .32, .76, trim=SAND)], ground=False); wand(k, -kx, kx, H, H + ky, "wall", [fen(k, 0, H + .12, .24, .30, 6, **win)], gable=(0, H + top, kx), ground=False, corners=0); S = LAYERS["plaster"]["size"]
        for q in (-1, 1): t = [(q * kx, H, 0), (q * hw, H, 0), (q * kx, H + ky, 0)]; t = t if q > 0 else [t[1], t[0], t[2]]; k.poly(t, [(a[0] / S, a[1] / S) for a in t], "wall", "plaster", (0, 0, 1))
        course(k, -hw, hw, H, .046, .030)
    # the curbed roof: steep below, flatter above
    L = bd / 2 + .11; e = .075; sl = ky / (hw - kx); st = (top - ky) / kx; k.sags.append((k.m, L, .8, .0, H))
    for q in (1, -1):
        with k.at(0, H, Z, ry=q * math.pi / 2):
            a = [(-L, -e * sl, hw + e), (L, -e * sl, hw + e), (L, ky + .012, kx + .012), (-L, ky + .012, kx + .012)]; k.slope(*a, "roof"); o = .050; k.slope((-L, ky + .036 - o * st, kx + o), (L, ky + .036 - o * st, kx + o), (L, top + .02, 0), (-L, top + .02, 0), "roof")
            if not k.far: k.gutter(-L + .01, L - .01, -e * sl + .020, hw + e + .020)
            for sx in (-1, 1):   # barge boards that follow the bend
                for p0, p1, n in (((sx * (L - .008), -e * sl, hw + e), (sx * (L - .008), ky + .01, kx + .01), norm((0, hw - kx, ky))), ((sx * (L - .008), ky + .030 - o * st, kx + o), (sx * (L - .008), top + .015, 0), norm((0, kx, top - ky)))):
                    k.bar(add(p0, mul(n, -.018)), add(p1, mul(n, -.018)), .066, .022, TV, "painted", (sx, 0, 0), .005 if k.near else 0, 0, 9, "", True if not k.near else "flat", keep=True)
            if q > 0: k.pipe(L - .06, -e * sl + .006, hw + e + .020, hw + .022, -H + .02)
            gaube(k, -.02, .10, kx + .176, .36, .27, .38, "wall", "roof", 4 if q > 0 else 0, trim=TV, frame=TV, trimsurf="plaster", rise=.16)
    k.ridgetiles((0, H + top + .04, Z + L + .004), (0, H + top + .04, Z - L - .004), "roof"); schlot(k, .26, H + ky + .02, Z - .26, .56, .15, pots=2); slab(k, .13, .05, .13, SAND, 0, H + top + .055, f + .055, b=.010, keep=not k.far); owl(k, 0, H + top + .10, f + .055, 1.25)
    # outside: a cart with books, the bookcase where everybody may take one, benches, a bicycle
    x, z = -.60, f + .20; k.block(x - .17, x + .17, z - .08, z + .09)
    with k.at(x, 0, z, ry=.12):
        for q in (-1, 1): slab(k, .020, .32, .13, WOOD, q * .160, .035, 0, "timber", .004, vert=True, keep=not k.far)
        for y in (.060, .185, .305): slab(k, .310, .014, .130, WOOD, 0, y, 0, "timber", 0, keep=not k.far)
        books(k, -.145, .145, .074, .010, .090, .085, 2); books(k, -.145, .145, .199, .010, .085, .085, 3); books(k, -.145, .06, .319, .0, .075, .085, 4)
        [k.ball(.016, IRON, q * .145, .016, r, seg=6) for q in (-1, 1) for r in (-.045, .045)] if k.near else None
    x, z = .815, .42; k.block(x - .13, x + .13, z - .10, z + .10)
    with k.at(x, 0, z, ry=.05):   # the open bookcase
        C = "#7A3F33"; slab(k, .26, .62, .16, C, 0, .10, 0, "painted", .008, vert=True, keep=True); slab(k, .30, .030, .20, C, 0, .72, 0, "painted", .008, keep=not k.far); k.box(.28, .10, .18, "#FFFFFF", 0, 0, 0, surf="ashlar", b=.006, hide="-y", keep=not k.far)
        for y in ((.155, .345, .535) if not k.far else ()): k._flat(0, y + .070, .205, .155, .082, "#3A2A24", "painted", 0, 0, False); books(k, -.095, .095, y, .072, .11, .035, round(y * 100))
        if not k.far: [k._flat(q * .108, .41, .016, .56, .100, TV, "painted", 0, 0, True) for q in (-1, 1)]; [k._flat(0, y, .23, .014, .100, TV, "painted", 0, 0, False) for y in (.135, .325, .515, .690)]
    parkbench(k, .50, .50, 0, .40); bike(k, -.80, -.18, math.pi / 2, "#4C6E72", -.10)
    if not k.far: k.box(.075, .012, .055, "#EFE9DA", .42, .182, .51, b=.002, wob=0, ry=.3); k.box(.080, .004, .060, "#A8453A", .42, .178, .51, b=0, wob=0, ry=.3)
    hedge(k, -.94, -.34, .84, .95, .24, seed=4, size=.13, gap=.085); beds(k, -.92, -.34, .66, .80, ("lavender", "daisy", "rose", "leafy"), seed=5); treelet(k, .92, -.93, 2.0, .42, 9, ("linden", "beech1"), n=60, size=.27); stonetub(k, .275, f + .12, .066, .080, 7)
    k.anchor("queue", 0, 0, .86, math.pi); k.anchor("work", .20, 0, .58); k.anchor("read", x, 0, z + .34, math.pi); k.seam(bw + .04, bd + .04, 0, Z, skip=[(-.35, .9, .2, .7)]); k.tufts([(-.95, .6), (-.95, -.2), (.94, -.2), (.90, .95), (.3, .97), (-.6, -.95), (.2, -.95)])
