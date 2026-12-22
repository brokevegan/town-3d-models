"""The homes and the public houses: fachwerk, altbau, bungalow, stadtvilla, wohnhaus, wohnhaus2, rathaus, bahnhof, buecherei, and the
building site. The first part of the file holds small helpers (hedge, fence, little tree, climbing plants, firewood, bicycle ...) that are
cheaper in triangles than the big parts of the kit; every house below is one function."""
import random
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
    c_ = .078 if min(w, d) > .11 else .05; k.box(w - c_, h - .045, d - c_, "#D8E0C4", xm, 0, zm, surf="grass", b=.02, hide="-y", keep=True, wob=0)
    g = gap * (1, 1.75, 4)[k.lod]; s = size * (1, 1.6, 3)[k.lod]; mid = (xm, -.05, zm)
    for n, u, v, o in (((0, 0, 1), w, h, d / 2), ((0, 0, -1), w, h, d / 2), ((1, 0, 0), d, h, w / 2), ((-1, 0, 0), d, h, w / 2), ((0, 1, 0), w, d, h)):
        if k.far and n[1] == 0: continue
        nu, nv = max(1, round(u / g)), max(1, round(v / g)); U = (0, 0, 1) if n[0] else (1, 0, 0); V = (0, 0, 1) if n[1] else (0, 1, 0)
        for i in range(nu):
            for j in range(nv):
                a, b = (i + .2 + .6 * r.random()) / nu - .5, (j + .1 + .6 * r.random()) / nv - (.5 if n[1] else 0); q = add((xm, 0, zm), add(mul(U, a * u * .94), add(mul(V, b * v * .92), mul(n, o - .045)))); dd = norm(add(mul(n, .50), (r.uniform(-.55, .55), .55 + r.random() * .4, r.uniform(-.55, .55)))); lit = .62 + .38 * min(1, q[1] / h)
                k.spray(add(q, mul(dd, -s * .24)), dd, s * r.uniform(.85, 1.2), pic, r.uniform(-.4, .4), .2, 1, mid, (.72 * lit, lit), f"leaf*{round(r.uniform(*tone), 2)}", (.05, .22), 1, .3)
def shrub(k, x, z, w=.26, h=.28, pic="shrub", n=15, y=0, seed=1, tone=(.8, 1.08)):
    """A loose bush: twigs from the ground, leaning outwards."""
    r = random.Random(seed); n = max(3, round(n * (1, .45, .2)[k.lod])); g = (1, 1.25, 1.7)[k.lod]
    for i in range(n): a = i * 2.39996 + r.random(); t = (i + .5) / n; inc = .15 + 1.05 * t; d = (math.sin(a) * math.sin(inc), math.cos(inc), math.cos(a) * math.sin(inc)); k.spray((x + d[0] * w * .10, y - .02, z + d[2] * w * .10), d, h * (1.12 - .30 * t) * g * r.uniform(.85, 1.1), pic, r.uniform(-.5, .5), .22, .95, (x, y + h * .30, z), (.42, 1), f"leaf*{round(r.uniform(*tone), 2)}", (.05, .5), soft=.5)
def boxball(k, x, z, r0=.10, y=0, seed=1, pic="shrub"):
    """A clipped ball of box."""
    r = random.Random(seed); k.ball(r0 * .82, "#D8E0C4", x, y + r0 * .92, z, seg=9, surf="grass", keep=True); n = round(26 * (1, .4, .0)[k.lod])
    for i in range(n): c = 1 - 1.75 * (i + .5) / n; a = i * 2.39996; s = math.sqrt(1 - c * c); d = (s * math.sin(a), c, s * math.cos(a)); q = (x + d[0] * r0 * .55, y + r0 * .92 + c * r0 * .55, z + d[2] * r0 * .55); k.spray(q, norm(add(d, (0, .4, 0))), r0 * (1.05 if k.near else 1.5) * r.uniform(.8, 1.05), pic, r.uniform(-.6, .6), .3, 1, (x, y + r0 * .9, z), (.45, .75 + .25 * max(0, c)), f"leaf*{round(r.uniform(.72, 1.0), 2)}", (.02, .12), 1, .7)
def treelet(k, x, z, H=1.4, R=.42, seed=3, pics=("beech0", "linden"), n=60, size=.25, fruit=None, r0=.032, first=.40, tone=(.82, 1.12), bark="#FFFFFF", flat=.88):
    """A small garden tree (about 700 triangles near)."""
    r = random.Random(seed)
    with k.at(x, 0, z):
        k.block(-r0 * 1.3, r0 * 1.3, -r0 * 1.3, r0 * 1.3); P = pathway(r, (0, -.02, 0), (r.uniform(-.16, .16), 1, r.uniform(-.16, .16)), H * .74, 6, .3, .4); k.tube(P, [r0 * (1.25, 1, .92, .80, .62, .42, .2)[i] for i in range(7)], bark, 7, "bark", keep=True)
        c = (P[4][0], H - R * flat, P[4][2])
        for i in range(6 if not k.far else 0): p, _ = along(P, min(.97, first / .74 + (.95 - first / .74) * i / 5)); a = i * 2.4 + seed; e = add(c, (math.sin(a) * R * .62, R * flat * (-.45 + .16 * i), math.cos(a) * R * .62)); e = (e[0], max(e[1], p[1] + R * .25), e[2]); k.tube([p, add(lerp(p, e, .5), (0, R * .05, 0)), e], [r0 * .46, r0 * .30, r0 * .12], bark, 5, "bark")
        m = max(6, round(n * (1, .42, .16)[k.lod])); g = (1, 1.4, 2.1)[k.lod]; ph = [r.uniform(0, 6) for _ in range(3)]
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
    r = random.Random(seed); s = (.050, .10, .2)[k.lod]; rows = max(1, round(h / (s * .86))); cols = max(1, round((x1 - x0) / s)); k.poly([(x0, y0, z - .02), (x1, y0, z - .02), (x1, y0 + h * .97, z - .02), (x0, y0 + h * .97, z - .02)], [(0, 0), (.5, 0), (.5, .5), (0, .5)], "#4A3A2E", "timber", (0, 0, 1), ao=.3)
    for j in range(rows):
        for i in range(cols):
            x = x0 + (x1 - x0) * (i + .5 + (.25 if j % 2 else -.25)) / cols; y = y0 + h * (j + .5) / rows; zz = z + r.uniform(-.012, .014); q = r.random(); m = 3 if q < .25 else 4 if q < .4 else 6; ra = s * .53 * (1.12 if m < 6 else 1) * r.uniform(.86, 1.06); a0 = r.random() * 6; P = [(x + math.cos(a0 + 6.2832 * t / m) * ra * r.uniform(.9, 1.05), y + math.sin(a0 + 6.2832 * t / m) * ra * .95) for t in range(m)]; o = r.random() * 3
            k.poly([(*p, zz) for p in P], [(p[0] * 1.2 + o, p[1] * 1.2 + o) for p in P], ("#C8A274", "#B98F62", "#A98259", "#CDB08A")[int(r.random() * 4)], "timber", (0, 0, 1), wear=.6, ao=.92)
            if k.near:
                for p, q in zip(P, P[1:] + P[:1]): k.poly([(*p, zz), (*p, zz - .03), (*q, zz - .03), (*q, zz)], [(0, 0), (.06, 0), (.06, .05), (0, .05)], "#7A614A", "bark", norm((q[1] - p[1], p[0] - q[0], 0)), ao=[.7, .25, .25, .7])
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

# ---------- the player's own house, first style ----------
@asset("fachwerk", 2, 2, "homes", seed=12, colors=dict(wall="#E9DFC9", roof="#97523D", door="#46614F"))
def fachwerk(k):
    """A half-timbered house with its gable to the street: a stone ground floor, an upper floor that stands out on its beams, a steep roof."""
    Z, gw, gd, w, d, P, H1, H2, rise = -.20, 1.20, 1.10, 1.34, 1.24, .12, .93, 1.82, 1.04; Ht = H1 + .034; f0, f = Z + gd / 2, Z + d / 2; T_ = lambda *a, **o: tim(k, *a, **o)
    k.patch([(-.42, .98), (-.03, .98), (-.02, f0 - .02), (-.44, f0 - .02)], "paving"); k.plinth(gw, gd, P, z=Z)
    win = dict(frame="#EAE3D2", bars=(2, 1), sill=None, depth=.05)
    # ---- ground floor: rubble stone, a round-arched door
    with k.on("+z", f0):
        k.wall(-gw / 2, gw / 2, .10, Ht, BRICK, [k.door(-.22, .075, .34, .78, "door", arch=.10, trim=SAND, frame=OAK, step=2, lamp=False, kind="board"), k.win(.30, .42, .27, .36, 4, trim=SAND, bars=(2, 1), box="red", shutters="door")], surf="stonewall", ground=False, reveal=LIME)
        k.walllamp(-.49, .64); plate(k, .035, .66, "7"); climber(k, [(.56, .05), (.555, .55), (.52, .90)], "rose", .17, .070, .035, seed=3)
        joists(k, -gw / 2 + .03, gw / 2 - .03, H1 + .002, -.02, f - f0 + .012, 8)
    for s, face in ((1, "+x"), (-1, "-x")):
        with k.on(face, gw / 2, -s * Z):
            k.wall(-gd / 2, gd / 2, .10, Ht, BRICK, [k.win(-.30, .42, .24, .34, 1, trim=SAND, bars=(2, 1))] if s > 0 else [k.win(.02, .42, .26, .34, 0, trim=SAND, bars=(2, 1), shutters="door")], surf="stonewall", ground=False, reveal=LIME)
            joists(k, -gd / 2 + .06, gd / 2 - .06, H1 + .002, -.02, w / 2 - gw / 2 + .012, 6)
    with k.on("-z", -(Z - gd / 2)):
        k.wall(-gw / 2, gw / 2, .10, Ht, BRICK, [k.win(-.30, .42, .24, .34, trim=SAND, bars=(2, 1)), k.door(.22, .06, .32, .74, "door", step=1, lamp=False, glass=False, name=None, kind="board", frame=OAK)], surf="stonewall", ground=False, reveal=LIME); joists(k, -gw / 2 + .03, gw / 2 - .03, H1 + .002, -.02, d / 2 - gd / 2 + .012, 8)
    # ---- upper floor: the timber frame
    y0, y1 = H1 + .032, H2; sy = y0 + .41
    def corner(x0, x1, lo, hi, flip=1):   # a leaning brace in a narrow panel
        a, b = (x0, x1) if flip > 0 else (x1, x0); T_((a, lo), (b, hi), w=.040)
    with k.on("+z", f):
        k.wall(-w / 2, w / 2, y0, y1, "wall", [k.win(-.33, sy, .245, .34, 3, box="red", **win), k.win(.33, sy, .245, .34, 0, box="red", **win), k.win(0, H2 + .20, .22, .28, 5, **win), k.win(0, H2 + .635, .13, .15, look="dark", frame=OAK, bars=(1, 1), sill=None, depth=.03)], gable=(0, y1 + rise, w / 2), ground=False, corners=.010)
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
            k.wall(-d / 2, d / 2, y0, y1, "wall", [k.win(-.30, sy, .235, .31, 7 if s < 0 else 5, box="mix" if s < 0 else None, **win), k.win(.30, sy, .235, .31, 0 if s < 0 else 1, **win)], ground=False, corners=.010); T_((-d / 2, y0 + .035), (d / 2, y0 + .035), w=.075, t=.030); T_((-d / 2, y1 - .10), (d / 2, y1 - .10), w=.052, t=.016)
            for x in (-.605, -.440, -.160, .160, .440, .605): T_((x, y0 + .07), (x, y1 - .12), w=.046)
            for q in (-1, 1): T_((q * .16, sy - .02), (q * .44, sy - .02), w=.040, t=.016); T_((q * .592, y0 + .08), (q * .447, y0 + .58), w=.036); T_((q * .18, y0 + .09), (q * .42, sy - .045), w=.034)
            T_((-.145, y0 + .08), (.145, y1 - .13), w=.038); T_((-.145, sy + .06), (.145, sy + .06), w=.034)
    with k.on("-z", -(Z - d / 2)):
        k.wall(-w / 2, w / 2, y0, y1, "wall", [k.win(-.30, sy, .24, .32, 2, **win)], gable=(0, y1 + rise, w / 2), ground=False, corners=.010); T_((-w / 2, y0 + .035), (w / 2, y0 + .035), w=.075, t=.030); T_((-w / 2, y1), (w / 2, y1), w=.066, t=.026); T_((-.300, y1 + .565), (.300, y1 + .565), w=.050, t=.018)
        for x in (-.645, -.45, -.15, .15, .45, .645): T_((x, y0 + .07), (x, y1 - .03), w=.050)
        for s in (-1, 1): T_((s * .150, y1 + .03), (s * .150, y1 + .56), w=.044); T_((s * .400, y1 + .03), (s * .400, y1 + .375), w=.044); T_((s * .625, y0 + .08), (s * .47, y0 + .66), w=.040)
        T_((-.45, sy - .02), (.45, sy - .02), w=.040)
    # ---- the roof, a dormer to the garden side, the chimney
    k.gable(d, w, y1, rise, "roof", ridge="z", z=Z, over=.125, ends=.125, barge=OAK2, rafters=OAK, rafter_gap=.21, sag=.034, pipes=[(d / 2 - .02, -y1 + .02)])
    k.dormer(-.475, y1 + .275, Z + .06, .34, .29, .36, "wall", "roof", frame="#EAE3D2", trim=OAK, face=-math.pi / 2)
    k.chimney(.30, y1 + .42, Z - .28, .86, .17, pots=1)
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
