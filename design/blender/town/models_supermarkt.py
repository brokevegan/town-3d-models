"""The supermarket: a small modern shop of today that belongs beside timber-framed houses. All designs, signs and posters are our own.
Its signs, posters and the rooms behind its windows lie on the second sheet of boards (town-b2.webp): the signs in the upper half, the
four rooms (interiors_supermarkt.py) in the lower half. The loader treats the lower half of that sheet as rooms with depth."""
import math
from contextlib import nullcontext
from registry import asset
from kit import *
import layout
from models_shops import climber, PI, side, plain, plainback, calm, glazed, smooth, sheet, shopwin, bulb, garland, ballplant, bike, aboard, dustbin, fullcrate, tray, basket, bucket, hanglamp, lamppost, pennants, bottle, cloth, fruit, planter, mixhex

# ---------- where the pictures lie (pixels of town-b2.webp; x + 1024 sends them to that sheet) ----------
CARDS = ("aepfel", "orangen", "tomaten", "karotten", "salat", "kartoffeln")
SHEET2 = {"sign:supermarkt": (308, 152, 608, 104), "sign:wagen": (0, 232, 304, 76), "sign:getraenke": (0, 312, 304, 76), "poster:angebot": (308, 264, 128, 176), "poster:obst": (440, 264, 128, 176), "poster:milch": (572, 264, 128, 176), "poster:kaese": (704, 264, 128, 176), "poster:zeiten": (836, 264, 128, 176),
          "board:angebot": (920, 4, 96, 128), "altglas": (924, 140, 96, 64), "banner:region": (308, 446, 256, 60), "banner:backen": (568, 446, 256, 60), "eingang": (828, 446, 152, 40), "trolley": (345, 162, 80, 80), **{f"card:{n}": ((i % 3) * 92, 392 + (i // 3) * 44, 88, 40) for i, n in enumerate(CARDS)}}
ROOMS = {"room:regal": (0, 512), "room:kasse": (512, 512), "room:obst": (0, 768), "room:theke": (512, 768)}      # cells of 512 x 256; the opening is the middle 80 %
for n, (x, y, w, h) in SHEET2.items(): layout.B[n] = (x + 1024, y, w, h)
for n, (x, y) in ROOMS.items(): layout.B[n] = (x + 1024 + 50, y + 24.4, 412, 207.2)

TEAL, TEALD, CREAM, HONEY, HONEYD, LARCH, WALL, GRAPH = "#2F625F", "#234A49", "#E9DFC8", "#B27F4C", "#94683C", "#B58B5A", "#DDD3BC", "#3C4446"
def lit(k): return k.having(moss=-1)      # what stands behind glass or hangs on it: lit at night like the room (the mark LIT of build.py)
def poster(k, x, y, name, w=.150, z=.0, rz=0):
    if k.far and w < .14: return
    with k.at(x, y, z, rz=rz), lit(k): k.pic(0, 0, w, w * 1.375, "poster:" + name)
def pane(k, x, y, w, h, room, crop=(0, 0, 1, 1), z=0):
    with k.having(finish="glass"): k.pic(x, y, w, h, room, z, crop=crop, ao=1)
def framed(k, x, y, w, h, name, t=.012, z=.004, c="#5B4030"):
    """A drawn board with a thin wooden frame."""
    k.pic(x, y - h / 2, w, h, name, z + t * .5)
    if not k.far:
        for s in (-1, 1): k.plaque(x, y + s * h / 2, w + t * 1.6, t, t * 1.4, c, z=z - .002, surf="timber", b=.003, wob=0); k.plaque(x + s * w / 2, y, t, h - t, t * 1.4, c, z=z - .002, surf="timber", b=.003, slim=True, wob=0)

# ---------- things in front of a supermarket ----------
def cart(k, x, z, ry=0, bar=TEAL):
    """A shopping trolley; its handle looks towards -z, the next one slides into it from behind."""
    if k.far: return
    with k.at(x, .010, z, ry=ry):
        t = lambda p, r=.0048, c=ZINC, s=4: k.tube(p, r, c, s if k.near else 3, keep=True); W0, W1 = .100, .074; Y0, Y1 = .185, .325; zb, zf = -.130, .165      # wide at the handle, narrow in front
        rim = [(-W0, Y1 + .012, zb), (W0, Y1 + .012, zb), (W1, Y1 - .010, zf), (-W1, Y1 - .010, zf)]; low = [(-W0 * .82, Y0 - .012, zb + .025), (W0 * .82, Y0 - .012, zb + .025), (W1 * .82, Y0 + .012, zf - .030), (-W1 * .82, Y0 + .012, zf - .030)]
        def wire(a, b, c, d, u=1.6, v=.8): cx, cy, cw, ch = layout.B["wire"]; f = lambda s, q: (cx + 1 + (cw - 2) * min(1, s * u / 1.6), cy + ch - 1 - (ch - 2) * min(1, q * v)); k.poly([a, b, c, d], [f(0, 0), f(1, 0), f(1, 1), f(0, 1)], "#C9CED2", "cut", two=True)
        wire(low[1], low[2], rim[2], rim[1]); wire(low[3], low[0], rim[0], rim[3]); wire(low[2], low[3], rim[3], rim[2], 1.0); wire(low[0], low[1], rim[1], rim[0], 1.1); wire(low[0], low[3], low[2], low[1])
        t([*rim, rim[0]], .0050); k.tube([(-W0 - .006, Y1 + .052, zb - .034), (W0 + .006, Y1 + .052, zb - .034)], .0092, bar, 6, keep=True)
        for s in (-1, 1): t([(s * W0, Y1 + .052, zb - .034), (s * W0, Y1 + .012, zb), (s * W0 * .86, .060, zb + .050), (s * W1 * .95, .044, zf - .010)], .0056)
        if k.near:
            t([*low, low[0]], .0036, s=3); t([(-W1 * .95, .044, zf - .010), (W1 * .95, .044, zf - .010)], .0046); t([(-W0 * .86, .062, zb + .050), (W0 * .86, .062, zb + .050)], .0046); k.box(W0 * 1.4, .030, .006, "#C9743A", 0, Y1 + .000, zb + .010, b=0, rx=-.2)
            for sx, sz in ((-1, 0), (1, 0), (-1, 1), (1, 1)):
                X, Z = sx * (W0 * .84 if not sz else W1 * .92), zb + .050 if not sz else zf - .014
                with k.at(X, .020, Z, rz=PI / 2): k.lathe([(.017, -.006), (.017, .006)], "#26282B", 8, surf="painted")
BANK = 1.35      # so high is a real one of this kind: 1.40 m beside a person of 1.75 m (.543 units beside .68)
def bottlebank(k, x, z, ry=0, c="#3F6E54", s=1.0):
    """A round container for old glass with openings in its dome; the board says what belongs in it."""
    with k.at(x, 0, z, ry=ry, s=s):
        k.block(-.125, .125, -.125, .125); body = ([(.108, .012), (.122, .030), (.128, .200), (.124, .262), (.104, .322), (.064, .362), (.026, .376), (0, .378)], [(.112, .012), (.128, .100), (.125, .256), (.100, .326), (.056, .366), (0, .378)], [(.122, .012), (.127, .236), (.080, .350), (0, .378)])[k.lod]
        k.lathe(body, c, 20, surf="plaster", cap=False, keep=True)
        if k.far: return
        k.lathe([(.129, .196), (.134, .204), (.129, .214)] if k.near else [(.1335, .196), (.1335, .214)], mixhex(c, "#1E2A26", .35), 20, surf="painted", cap=False); k.tube([(0, .372, -.018), (0, .402, -.014), (0, .402, .014), (0, .372, .018)], .0052, ZINC, 4)
        for a in (-.62, .62, PI - .62, PI + .62)[:4 if k.near else 3]:      # the holes: a rubber ring and a dark disc (middle shape: only at levels 1 and 2, because at level 3 the builder would throw them out, and then at every level)
            with k.level(1, 2) if k.lod == 1 else nullcontext(), k.at(ry=a), k.at(0, .286, .1165, rx=PI / 2 - .56): k.disc(.031, "#1C2220", 0, .004 if k.near else .011, 0, 12, surf="painted"); k.near and k.tube([(math.sin(i * PI / 5) * .032, .004, math.cos(i * PI / 5) * .032) for i in range(11)], .0050, "#2A2E2C", 4)
        with k.at(0, .118, .1262): k.pic(0, -.044, .132, .088, "altglas", .004); k.box(.140, .096, .006, "#D8CDB4", 0, -.048, -.003, b=0, surf="painted")
def cyclestand(k, x, z, n=3, gap=.115, ry=0):
    """Hoops of steel tube to lean a bicycle on."""
    if k.far: return
    with k.at(x, 0, z, ry=ry):
        for i in range(n): X = (i - (n - 1) / 2) * gap; k.tube([(X, .010, -.095), (X, .200, -.095), (X, .238, -.070), (X, .238, .070), (X, .200, .095), (X, .010, .095)], .0085, ZINC, 6 if k.near else 4, keep=True)
        for s in (-1, 1): k.box(n * gap + .04, .010, .024, ZINC, 0, .008, s * .095, b=0, surf="metal")
def streetlamp(k, x, z, ry=0, h=1.16):
    """A plain modern lamp: a slim post, a bent arm, a wide enamel shade."""
    with k.at(x, 0, z, ry=ry):
        if k.far: k.box(.028, h, .028, GRAPH, 0, .012, 0, b=0, vert=True, keep=True, hide="-y"); k.box(.13, .030, .20, TEAL, 0, h, .09, b=0, keep=True, hide="+z"); return
        k.lathe([(.030, .012), (.030, .10), (.016, .115), (.013, h)], GRAPH, 10, surf="metal", cap=False, keep=True); k.tube([(0, h - .01, 0), (0, h + .05, .012), (0, h + .075, .060), (0, h + .070, .130)], .0085, GRAPH, 6, "metal", keep=True)
        with glazed(k, "satin"): k.lathe([(.074, -.002), (.066, .024), (.030, .044), (.014, .060), (0, .064)], TEAL, 14, 0, h + .008, .130, cap=False, keep=True); k.lathe([(.016, .040), (.050, .022), (.071, .000)], "#F1EBDD", 14, 0, h + .008, .130, cap=False)
        with k.having(finish="glass", solid=False): k.disc(.046, "#FFF1C4", 0, h + .018, .130, 10, up=-1, pic="lamp")
        k.anchor("light", 0, h - .02, .130)
def groceries(k, x, y, z, s=1.0, ry=0):
    """The paper bag on the roof, so that the shop is known from afar: baguette, leek, carrots, an apple, a bottle of milk."""
    paper, inside = "#C49A64", "#8E6A40"
    with k.at(x, y, z, ry=ry, s=s):
        w, d, h = .115, .078, .235; up = lambda i: (.010 * math.sin(i * 2.1), .012 * (i % 2))
        P = [(-w, 0, d), (w, 0, d), (w, 0, -d), (-w, 0, -d)]; Q = [(-w * 1.10, h, d * 1.12), (w * 1.12, h + .012, d * 1.10), (w * 1.10, h - .006, -d * 1.12), (-w * 1.12, h + .008, -d * 1.10)]; S = .6
        for i in range(4):
            j = (i + 1) % 4; a, b, c, e = P[i], P[j], Q[j], Q[i]; L = math.dist(a, b)
            if k.near:      # each side has a soft fold down its middle
                m0, m1 = lerp(a, b, .5), lerp(e, c, .5); o = (0, 0, 0) if i % 2 == 0 else ((-.014 if i == 1 else .014), 0, 0); m0, m1 = add(m0, o), add(m1, mul(o, 1.6)); f = [(a, m0, m1, e), (m0, b, c, m1)]
                for q, g in enumerate(f): k.poly(list(g), [(q * L / 2 / S, 0), ((q + 1) * L / 2 / S, 0), ((q + 1) * L / 2 / S, h / S), (q * L / 2 / S, h / S)], paper, "plaster")
            else: k.poly([a, b, c, e], [(0, 0), (L / S, 0), (L / S, h / S), (0, h / S)], paper, "plaster")
            if not k.far: r = lambda p: (p[0] * .90, p[1] - .006, p[2] * .88); k.poly([r(c), r(e), e, c][::-1], [(0, 0), (.1, 0), (.1, .1), (0, .1)], paper, "plaster", (0, 1, 0)); k.poly([r(e), r(c), (c[0] * .86, h * .62, c[2] * .84), (e[0] * .86, h * .62, e[2] * .84)], [(0, 0), (.1, 0), (.1, .1), (0, .1)], inside, "plaster", ao=.5)
        k.poly([(-w * .92, h * .74, d * .9), (w * .92, h * .74, d * .9), (w * .92, h * .74, -d * .9), (-w * .92, h * .74, -d * .9)], [(0, 0), (.2, 0), (.2, .2), (0, .2)], "#6A4C2E", "plaster", (0, 1, 0), ao=.45)
        b0, b1 = (.035, h * .7, -.030), (.108, h + .250, -.044)      # the baguette leans out
        T = [lerp(b0, b1, t) for t in (0, .30, .60, .86, 1)]; k.tube(T, [.030, .033, .032, .025, .008], "#B8783A", 10, "plaster", keep=True)
        if k.near:
            for t in (.34, .50, .66, .82): p = lerp(b0, b1, t); k.ball(.016, "#E6C48C", p[0] - .004, p[1], p[2] + .025, sx=1.25, sy=.42, sz=.62, seg=7, surf="plaster")
        for dx, dz, lean, L, g in ((-.062, -.026, -.10, .235, "#E8E6CE"), (-.030, -.040, -.02, .262, "#E8E6CE")):      # leeks
            a = (dx, h * .7, dz); m = (dx + lean * .45, h + L * .42, dz - .004); e = (dx + lean, h + L, dz - .012); k.tube([a, m], [.0165, .0150], g, 8, "plaster", keep=True); k.tube([m, lerp(m, e, .5), e], [.0150, .0175, .0130], "#7E9E52", 7, "plaster", keep=True)
            [k.spray(lerp(m, e, .55), (math.sin(q * 2.1) * .55 + lean, 1, math.cos(q * 2.1) * .55), .135 if not k.far else .19, "leafy", q * 1.1, .5, .62, (m[0], m[1] - .06, m[2]), (.7, 1), "#A9C27E", wind=(.1, .4), segs=1) for q in range((4, 2, 1)[k.lod])]
        for i, (cx, cz, a) in enumerate(((-.070, .036, -.35), (-.028, .044, -.10), (.012, .042, .18))):      # carrots with their green
            if k.far: break
            e = (cx + math.sin(a) * .05, h + .052, cz + .010); k.tube([(cx, h * .7, cz), (cx + math.sin(a) * .03, h + .024, cz + .006), e], [.012, .0190, .0150], ("#D9752E", "#CC6A26", "#E08038")[i], 8, "plaster", keep=True); [k.spray(e, (math.sin(a) + .5 * math.sin(q * 2.4), 1, .5 * math.cos(q * 2.4)), .085, "potato", q, .3, .8, e, (.7, 1), wind=(.1, .5), segs=1) for q in range(3 if k.near else 1)]
        if not k.far:      # milk and an apple
            with glazed(k, "satin"): k.box(.058, .120, .050, "#F1F0E8", .066, h * .7, .030, b=.004, ry=.12, keep=True); k.near and k.box(.0592, .036, .0512, "#4E82A6", .066, h + .004, .030, b=0, ry=.12); fruit(k, .012, h * .96, .010, .034, "#B23B2C", n=9); k.poly([(.038, h * .7 + .120, .026), (.094, h * .7 + .120, .026), (.092, h * .7 + .152, .030), (.040, h * .7 + .152, .030)], [(0, 0)] * 4, "#F1F0E8", "painted", two=True)
def fanplate(k, r=.068, n=12):
    """A fan in the middle shape: a dark round plate and four slim light blades that meet in its middle (near they are tubes)."""
    ring = lambda a, q=r, y=0: (math.sin(a) * q, y, math.cos(a) * q); k.poly([ring(2 * PI * j / n) for j in range(n)], [(0, 0)] * n, "#2E3436", "metal", (0, 1, 0))
    for i in range(4): a = i * PI / 2 + .4; k.poly([(0, .003, 0), ring(a - .16, r, .003), ring(a + .16, r, .003)], [(0, 0), (.02, 0), (.02, .02)], "#A9B3B6", "metal", (0, 1, 0))
def solar(k, x, w=.205, d=.335, n=2, rows=1):
    """A panel of dark glass with fine silver lines, lying on the roof (in the frame of the slope: y is its normal, z down the slope)."""
    for i in range(n):
        for j in range(rows):
            cx, cz = x + (i - (n - 1) / 2) * (w + .008), (j - (rows - 1) / 2) * (d + .008)
            with k.having(finish="glass"): k.poly([(cx - w / 2, .030, cz + d / 2), (cx + w / 2, .030, cz + d / 2), (cx + w / 2, .030, cz - d / 2), (cx - w / 2, .030, cz - d / 2)], [(0, 0), (.3, 0), (.3, .5), (0, .5)], "#22344E", "metal", (0, 1, 0), ao=1)
            if k.far: continue
            if not k.near:      # farther away: a light sheet a little larger than the panel, and its lower edge
                a, b = w / 2 + .005, d / 2 + .005; k.poly([(cx - a, .029, cz + b), (cx + a, .029, cz + b), (cx + a, .029, cz - b), (cx - a, .029, cz - b)], [(0, 0), (.3, 0), (.3, .5), (0, .5)], ZINC, "metal", (0, 1, 0), ao=1); k.poly([(cx - a, 0, cz + b), (cx + a, 0, cz + b), (cx + a, .029, cz + b), (cx - a, .029, cz + b)], [(0, 0), (.3, 0), (.3, .05), (0, .05)], ZINC, "metal", (0, 0, 1)); continue
            for s in (-1, 1): k.box(.009, .034, d, ZINC, cx + s * w / 2, 0, cz, b=0, hide="-y"); k.box(w, .034, .009, ZINC, cx, 0, cz + s * d / 2, b=0, hide="-y")
            if k.near:
                L = [(q / 4 * w - w / 2, None) for q in (1, 2, 3)] + [(None, q / 6 * d - d / 2) for q in range(1, 6)]
                for a, b in L: r = .0011; f = [(cx + a - r, cz + d / 2), (cx + a + r, cz + d / 2), (cx + a + r, cz - d / 2), (cx + a - r, cz - d / 2)] if a is not None else [(cx - w / 2, cz + b + r), (cx + w / 2, cz + b + r), (cx + w / 2, cz + b - r), (cx - w / 2, cz + b - r)]; k.poly([(p, .0312, q) for p, q in f], [(0, 0)] * 4, "#8FA3B4", "metal", (0, 1, 0), ao=1)

# ---------- the house ----------
def crumbs(k, least=.125):
    """Middle shape: leaves out separate pieces smaller than `least` before the builder counts. At level 3 it would throw them out anyway, and at every level;
    but it goes through levels 1 and 2 first, and there it took the holes of the glass containers ("lv1-2"), which level 3 does not have."""
    up = {}
    def top(a):
        while up.setdefault(a, a) != a: a = up[a]
        return a
    key = lambda q, p: (q[0], q[1], q[5], *(round(c * 2000) for c in p)); G = {}
    for q in k.polys:
        for p in q[2][1:]: up[top(key(q, p))] = top(key(q, q[2][0]))
    for q in k.polys: G.setdefault(top(key(q, q[2][0])), []).append(q)
    size = lambda Q: sum((max(p[c] for q in Q for p in q[2]) - min(p[c] for q in Q for p in q[2])) ** 2 for c in range(3)) ** .5 * (1.6 if Q[0][1] == "leaf" else 1)
    gone = {id(q) for Q in G.values() if Q[0][0] != "lv1-2" and Q[0][1] not in ("windows", "shops", "boards") and size(Q) < least for q in Q}; k.polys = [q for q in k.polys if id(q) not in gone]
@asset("supermarkt", 3, 2, "shops", seed=29, colors=dict(roof="#74493D"))
def supermarkt(k):
    """A low hall with a tiled roof that reaches far out over the pavement on wooden posts, and a glazed porch with a gable of honey-coloured
    beams: the timber-framed house of today. Level 2: a striped blind, more fruit, flowers, garlands of lamps. Level 3: solar panels, a glazed
    drinks store at the side, pennants."""
    calm(k); k.wob = min(k.wob, .0050)
    X, Z, bw, bd, f = .18, -.32, 2.36, 1.08, .22; xl, xr, zb = X - bw / 2, X + bw / 2, Z - bd / 2      # the hall
    zr, hw, Y, rise, fe = -.20, .66, 1.02, .44, .46; s_ = rise / hw; roofy = lambda z: Y + rise * (1 - abs(z - zr) / hw); over, ends = .12, .10; TF = roofy(f)      # ridge, posts in front at fe
    px, pw, pf, PY, prise = .16, .98, .64, 1.06, .40      # the porch: middle, width, front, top of its walls
    k.patch(k.rectpts(-1.47, 1.47, -.97, .97), "paving"); k.plinth(bw, bd, .11, x=X, z=Z, surf="ashlar", out=.014); k.block(px - pw / 2, px + pw / 2, f, pf)
    beam = lambda p, q, w=.05, h=.05, c=HONEY, up=(0, 1, 0), keep=True, caps="flat", b=.005, **o: k.bar(p, q, w, h, c, "timber", up, b if k.near else 0, .0012, caps=caps, keep=keep, **o)
    frame = dict(frame=TEALD, t=.026, front=.030, board="#8A6A48")
    # ----- the street front, left and right of the porch -----
    with side(k, "f", X, Z, bw, bd):
        pl, pr = px - pw / 2 - X, px + pw / 2 - X; a0, a1 = -bw / 2, bw / 2; lx, lw = (a0 + pl) / 2 + .015, .50; rx, rw = (pr + a1) / 2 - .02, .55
        for m0, m1, xw, ww, room, crop in ((a0, pl + .03, lx, lw, "room:obst", (.10, .02, .90, 1)), (pr - .03, a1, rx, rw, "room:kasse", (.04, 0, .96, 1))):
            k.wall(m0, m1, .10, TF, WALL, [shopwin(k, xw, .34, ww, .56, room, crop, .11, (2, 1), **dict(frame, board=None))], ground=False, corners=(.014 if m0 == a0 else 0, .014 if m1 == a1 else 0))
            if not k.far: k.box(ww + .06, .022, .060, HONEY, xw, .318, .022, b=.005, surf="timber", hide="-z", keep=True); k.plaque(xw, .225, ww + .02, .150, .014, TEAL, b=.004, wob=0); [k.plaque(xw + q * (ww + .02) / 4, .225, .010, .150, .018, TEALD, b=0) for q in (-1, 0, 1)]
        poster(k, lx - lw / 2 + .100, .40, "angebot", .140, -.013); poster(k, rx + rw / 2 - .100, .40, "milch", .140, -.013); poster(k, rx - rw / 2 + .100, .40, "zeiten", .140, -.013)
        k.anchor("shelf", lx, .36, .02)
        if not k.far: k.walllamp(a1 - .075, .80, .9)
    # ----- the porch -----
    def gate(k):
        t = .046; W = pw / 2; yh = .815; dw = .195
        for s in (-1, 1): beam((s * (W - t / 2), 0.02, -t / 2), (s * (W - t / 2), PY - .01, -t / 2), t, t, up=(0, 0, 1))
        beam((-W, yh, -t / 2), (W, yh, -t / 2), t * .9, .055); beam((-W - .015, PY - .012, -t / 2 + .004), (W + .015, PY - .012, -t / 2 + .004), t + .010, .058)
        k.box(pw - .02, .030, .07, "#FFFFFF", 0, 0, -.045, b=.006, surf="ashlar", hide="-y"); k._flat(0, (yh + PY) / 2, pw - .08, PY - yh, -.030, TEALD, "painted", 0, 0, False)
        k.pic(0, .863, .905, .1548, "sign:supermarkt", .010); k.anchor("sign", 0, .940, .02, w=.905, h=.155, name="supermarkt")
        if not k.far: [k.plaque(0, .940 + s * .0774, .925, .014, .022, CREAM, b=.004, z=-.002) for s in (-1, 1)]; [k.plaque(s * .4525, .940, .014, .142, .022, CREAM, b=.004, z=-.002, slim=True) for s in (-1, 1)]
        # glass at both sides, two sliding leaves in the middle, the tills behind them
        room = "room:kasse"; u = lambda x: .5 + x / (pw * 1.04)
        pane(k, 0, .030, dw * 2 + .05, yh - .055, room, (u(-dw - .02), 0, u(dw + .02), .98), -.062 if not k.far else -.024)
        for s in (-1, 1):
            x0, x1 = sorted((s * (dw - .01), s * (W - t))); pane(k, (x0 + x1) / 2, .030, x1 - x0, yh - .055, room, (u(x0), 0, u(x1), .98), -.040 if not k.far else -.022)
            if not k.far: [k.plaque((x0 + x1) / 2, yy, x1 - x0, .022, .018, TEALD, z=-.040, b=.002, wob=0) for yy in (.041, yh - .036)]; k.plaque(s * dw, .42, .020, yh - .07, .018, TEALD, z=-.040, b=.002, slim=True, wob=0)
        poster(k, (dw + W - t) / 2 + .004, .30, "kaese", .150, -.030); poster(k, -(dw + W - t) / 2 - .004, .30, "obst", .150, -.030)
        k.anchor("door", 0, .030, .02, w=dw * 2, h=.75, out=.3)
        for s, n in ((-1, "door-l"), (1, "door-r")):
            with k.part(n, (s * dw / 2, .030, -.016)):
                x0, x1 = sorted((0, s * dw)); h_ = yh - .030 - .032
                if not k.far: pane(k, (x0 + x1) / 2, .036, dw - .006, h_ - .010, room, (u(x0), .0, u(x1), .97), -.014)
                if k.far: continue
                for q in (x0 + .010, x1 - .010): k.plaque(q, .030 + h_ / 2, .018, h_, .014, TEALD, z=-.018, b=.002, slim=True, wob=0, keep=True)
                for yy, hh in ((.044, .028), (.030 + h_ - .010, .018)): k.plaque((x0 + x1) / 2, yy, dw - .036, hh, .014, TEALD, z=-.018, b=.002, wob=0, keep=True)
                k.plaque(s * .016, .40, .009, .16, .012, ZINC, z=-.005, b=.003, slim=True)
                with lit(k): k.pic(s * dw * .52, .470, .118, .118 * 40 / 152, "eingang", -.006) if k.near else None
        # the gable: a timber frame filled with plaster, a round sign with the trolley on it
        top = PY + prise; hx = W - .045; g = lambda x: PY + .02 + (prise - .075) * (1 - abs(x) / (W - .02)); T = [(-hx, PY + .016), (hx, PY + .016), (0, g(0))]
        k.poly([(x, y, -.030) for x, y in T], [(x / .8, y / .8) for x, y in T], WALL, "plaster", (0, 0, 1))
        rake = lambda s: ((s * (W + .035), PY - .032, -t / 2 + .006), (0, top - .022, -t / 2 + .006)); [beam(*rake(s), t + .006, .052, up=(s * prise, W, 0)) for s in (-1, 1)]; beam((0, PY + .01, -t / 2), (0, top - .05, -t / 2), .040, .036, up=(0, 0, 1))
        if not k.far: [beam((s * .02, PY + .035, -t / 2 - .003), (s * .245, g(.245) - .012, -t / 2 - .003), .030, .030, up=(0, 0, 1)) for s in (-1, 1)]
        with k.at(0, PY + .148, .004, rx=PI / 2):      # the player sees the middle shape from the pavement: ring and plate have the same 20 / 16 / 8 corners, so no edge of one looks out behind the other
            if k.far: k.disc(.100, CREAM, 0, -.004, 0, 8, surf="painted", exact=True)
            else: k.lathe([(.098, -.016), (.100, -.004), (.094, .004), (.088, .001)] if k.near else [(.100, -.012), (.094, .004), (.088, .001)], CREAM, 20 if k.near else 29, surf="painted", cap=False, keep=True)      # (29 * .55 = 16)
            k.disc(.090, "#3D716B", 0, .001, 0, (20, 16, 8)[k.lod], surf="painted", exact=True)
        k.pic(0, PY + .148 - .056, .112, .112, "trolley", .0075)
    with k.on("+z", pf, px): gate(k)
    for s, fc in ((-1, "-x"), (1, "+x")):      # its sides: a narrow pane between posts, boards above it
        with k.on(fc, pw / 2 + s * px, (f + pf) / 2 * -s if fc == "+x" else (f + pf) / 2):
            D = pf - f; k.wall(-D / 2, D / 2, .02, PY + .01, LARCH, [shopwin(k, 0, .10, D - .10, .66, "room:regal", (.34, 0, .64, .96), .050, (1, 1), **dict(frame, board=None, t=.018, front=.012))], surf="planks", ground=False, corners=0, detail=.6)
    # ----- the arcade: posts, a beam, rafters -----
    posts = [xl + .035, px - pw / 2 - .20, px + pw / 2 + .20, xr - .035]
    for i, x in enumerate(posts):
        k.box(.052, .040, .052, "#FFFFFF", x, .012, fe, surf="ashlar", b=.006, hide="-y"); beam((x, .045, fe), (x, Y - .060, fe), .046, .046, up=(0, 0, 1))
        for s in ((1,), (-1, 1), (-1, 1), (-1,))[i]:
            if not k.far and not (i in (1, 2) and s == (1 if i == 1 else -1)): beam((x + s * .015, Y - .235, fe), (x + s * .165, Y - .075, fe), .030, .032, up=(0, 0, 1), keep=k.near)
    for x0, x1 in ((xl - .04, px - pw / 2 - .005), (px + pw / 2 + .005, xr + .04)):
        beam((x0, Y - .050, fe), (x1, Y - .050, fe), .046, .064); n = 7 if k.near else 0
        for i in range(n): x = x0 + .05 + (x1 - x0 - .10) * i / (n - 1); beam((x, roofy(fe + .108) - .030, fe + .108), (x, roofy(f) - .030, f + .01), .030, .038, HONEYD, up=(0, 1, 0), hide="+z", b=0)
    # ----- the other walls -----
    gb = lambda s: dict(gable=(s * (Z - zr) * -1, Y + rise, hw))
    def flank(s, holes, wall2=()):
        k.wall(-bd / 2, bd / 2, .10, .88, WALL, holes, ground=False, corners=0); k.wall(-bd / 2, bd / 2, .88, Y, LARCH, wall2, surf="planks", gable=(-s * (zr - Z), Y + rise, hw), ground=False, corners=0, detail=.45 if k.near else None); k.plaque(0, .885, bd, .030, .018, HONEYD, surf="timber", b=.004)
        for e in (-1, 1): k.plaque(e * (bd / 2 - .020), (.10 + (TF if e == -s else Y)) / 2, .040, (TF if e == -s else Y) - .10, .016, HONEY, surf="timber", b=.004, slim=True, keep=True)
    with side(k, "l", X, Z, bw, bd): flank(-1, [shopwin(k, .10, .34, .52, .44, "room:theke", (.08, .04, .92, .98), .09, (2, 1), **dict(frame, board=None))], [k.win(.115, 1.10, .20, .16, "room:regal", frame=TEALD, sill=None, bars=(1, 1), depth=.03)] if not k.far else []); poster(k, -.36, .40, "kaese", .15, .006); k.walllamp(.46, .78, .9)
    with side(k, "r", X, Z, bw, bd): flank(1, [shopwin(k, -.18, .34, .46, .44, "room:regal", (.06, .04, .86, .98), .09, (2, 1), **dict(frame, board=None)), k.door(.30, .070, .30, .72, TEALD, frame=CREAM, step=1, lamp=False, glass=False, name=None, kind="panel")], [k.win(-.115, 1.10, .20, .16, "room:regal", frame=TEALD, sill=None, bars=(1, 1), depth=.03)] if not k.far else []); k.walllamp(.10, .80, .9); climber(k, .505, 0, .16, .92, 7, "rose", size=.21)
    with side(k, "b", X, Z, bw, bd), plain(k):      # the yard: a gate for deliveries, the cooling machine, pallets, bins
        k.wall(-bw / 2, bw / 2, .10, Y, WALL, [k.door(-.22, .030, .52, .74, "#6E7A78", frame=CREAM, step=0, lamp=False, glass=False, name=None, kind="board", surf="planks"), k.win(.42, .60, .36, .20, "room:regal", frame=TEALD, bars=(3, 1)), k.win(.88, .60, .36, .20, "room:regal", frame=TEALD, bars=(3, 1)), k.win(-.86, .60, .30, .20, "room:theke", frame=TEALD, bars=(3, 1))], ground=False, corners=0)
        for e in (-1, 1): k.plaque(e * (bw / 2 - .020), (.10 + Y) / 2, .040, Y - .10, .016, HONEY, surf="timber", b=.004, slim=True, keep=True)
        k.box(bw, .055, .024, HONEYD, 0, Y - .075, .006, b=0, surf="timber", hide="-z"); k.walllamp(.215, .80, .9)
    with side(k, "b", X, Z, bw, bd):
        k.box(.32, .20, .085, "#D5D3C8", .56, .28, .048, b=.006, surf="painted", hide="-z", keep=True)
        if not k.far:
            for q in (-1, 1):
                with k.at(.56 + q * .076, .38, .0915, rx=PI / 2): k.disc(.062, "#2E3436", 0, 0, 0, 16, surf="metal") if k.near else fanplate(k); k.near and [k.tube([(0, .003, 0), (math.sin(i * PI / 2 + .4) * .055, .003, math.cos(i * PI / 2 + .4) * .055)], .0085, "#8E989C", 3, "metal") for i in range(4)]; k.near and k.tube([(math.sin(i * PI / 6) * .063, .002, math.cos(i * PI / 6) * .063) for i in range(13)], .004, "#B9BDB8", 4)
            dustbin(k, .92, .085, 1.05); dustbin(k, 1.07, .080, .95); climber(k, 1.02, 0, .30, .98, 9, "ivy", size=.25)
        k.bar((-.56, .862, .085), (.12, .862, .085), .20, .014, "#7D8A8C", "metal", norm((0, 1, .22)), .003, 0, 9, keep=True, caps="flat"); [k.bar((-.22 + s * .31, .700, .010), (-.22 + s * .31, .838, .150), .022, .022, HONEYD, "timber", (0, 1, 0), 0, 0, caps=False) for s in (-1, 1) if not k.far]      # a small roof over the gate
        for i in range((4, 2, 0)[k.lod]):      # empty pallets
            y = .014 + .046 * i; dx = .012 * (i % 2)
            if k.near: [k.box(.30, .009, .030, ("#A98A62", "#9A7A54", "#B29468")[(i + q) % 3], -.86 + dx, y + .034, .032 + q * .037, b=0, surf="planks", grid=12) for q in range(3)]; [k.box(.030, .034, .11, "#8C6E4A", -.86 + dx + q * .13, y, .069, b=0, surf="planks", grid=12) for q in (-1, 0, 1)]
            else: k.box(.30, .086, .11, "#9A7A54", -.86, .014, .069, b=0, surf="planks", keep=True) if not i else None
        [k.crate(-.60 + .012 * i, .014 + .096 * i, .070, None, .19, .11, .092, .06 * (1 - i), ("#4E7F78", "#9C7A54")[i]) for i in range(2 if not k.far else 0)]
    # ----- roofs -----
    with plainback(k): k.gable(bw, 2 * hw, Y, rise, "roof", x=X, z=zr, over=over, ends=ends, barge=HONEYD, rafters=None, sag=.012, pipes=[(bw / 2 - .04, -Y + .02)], gutter=True)
    L_ = pf - zr - .02; k.gable(L_, pw, PY, prise, "roof", x=px, z=(pf + zr) / 2, over=.095, ends=.085, ridge="z", barge=HONEY, rafters=None, sag=.004, gutter=False)
    if k.near:      # lead where the two roofs meet
        for s in (-1, 1): e = (PY - Y) ; xe = lambda y: px + s * (pw / 2) * (1 - (y - PY) / prise); ys = (Y - .038, Y + rise); k.bar((xe(ys[0]), ys[0] + .046, zr + hw * (1 - (ys[0] - Y) / rise)), (xe(ys[1]), ys[1] + .040, zr), .044, .008, IRON, "metal", (0, 1, .4), 0, 0, 9, caps=False)
    k.box(.22, .030, .17, HONEYD, px, PY + prise + .012, pf - .06, surf="planks", b=.005, keep=True); groceries(k, px, PY + prise + .040, pf - .06, 1.22, -.10)
    # ----- in front of the shop -----
    def fruitstand(x, z, fills, w=.185):      # a stand with two steps, a price card at every crate
        n = len(fills) // 2; W = n * (w + .010); k.block(x - W / 2, x + W / 2, z - .12, z + .16)
        if k.far: k.box(W, .20, .26, HONEYD, x, .012, z + .01, b=0, surf="planks", keep=True)
        else: k.box(W + .01, .016, .150, HONEY, x, .245, z - .055, surf="planks", b=.003); k.box(W + .01, .016, .150, HONEY, x, .140, z + .085, surf="planks", b=.003); [k.box(.022, .245, .022, HONEYD, x + s * (W / 2 - .012), .012, z + q, surf="timber", b=.003, wob=0) for s in (-1, 1) for q in (-.115,)]; [k.box(.022, .135, .022, HONEYD, x + s * (W / 2 - .012), .012, z + .145, surf="timber", b=.003, wob=0) for s in (-1, 1)]
        for i, q in enumerate(fills):
            a, b = i % n, i // n; xx = x - W / 2 + (a + .5) * W / n; y, zz = (.262, z - .055) if b == 0 else (.157, z + .085)
            if k.far:
                with k.at(xx, 0 if b == 0 else -.085, zz): k.heap(q, w, .14, .30, .03)
                continue
            tray(k, xx, y, zz, q, w, .135, .22, .052); nm = dict(apfel="aepfel", orange="orangen", tomate="tomaten", karotte="karotten", salat="salat", kartoffel="kartoffeln")[q]
            with k.at(xx + .02, y - .004, zz + .079, rx=-.10): k.pic(0, .004, .092, .092 * 40 / 88, "card:" + nm, .004); k.near and k.box(.098, .048, .004, "#5B4030", 0, 0, -.001, b=0, surf="timber")
    fruitstand(-.72, .60, ("salat", "tomate", "apfel", "kartoffel")); aboard(k, -.415, .905, .30, "board:angebot", HONEYD); k.anchor("work", -.72, 0, .84, PI)
    # the trolleys under their own little roof
    tx = -1.255; k.block(tx - .15, tx + .15, .02, .84)
    for x in (-1, 1):
        for z in (.05, .80): beam((tx + x * .165, .012, z), (tx + x * .165, .600 if x < 0 else .655, z), .030, .030, HONEY, up=(0, 0, 1))
        beam((tx + x * .165, .596 if x < 0 else .652, -.01), (tx + x * .165, .596 if x < 0 else .652, .88), .030, .032)
    k.bar((tx, .660, -.045), (tx, .660, .915), .43, .014, "#7D8A8C", "metal", norm((-.17, 1, 0)), .003, 0, 9, keep=True, caps="flat"); k.tube([(tx - .222, .614, -.04), (tx - .222, .614, .91)], .014, ZINC, 5)
    if not k.far: k.tube([(tx - .118, .10, .04), (tx - .118, .10, .82)], .007, ZINC, 4, keep=True); k.tube([(tx + .118, .10, .04), (tx + .118, .10, .82)], .007, ZINC, 4, keep=True)
    with k.at(tx, .564, .826): framed(k, 0, 0, .32, .080, "sign:wagen", .010)      # its left upper corner must stay under the slanting roof (.626 there)
    if k.far: k.box(.18, .26, .52, "#9AA4A8", tx, .05, .36, b=0, surf="metal", keep=True)
    for i in range(4): cart(k, tx, .22 + .092 * i, 0)
    # bottles, bicycles, light
    bottlebank(k, 1.235, .69, -.35, s=BANK); cyclestand(k, .92, .74, 2, .135); bike(k, .90, .74, PI / 2 + .03, "#A5503C", .10, basketful=((("#B23B2C", -.01, .01), ("#98A24A", .02, -.02)))); k.block(.82, 1.02, .52, .95); streetlamp(k, 1.425, .925, PI * 1.12)
    k.anchor("queue", px + .02, 0, pf + .30, PI); k.anchor("light", px, .80, pf + .06)
    hanglamp(k, px - pw / 2 - .11, Y - .085, fe - .10, .02, TEAL, .042); hanglamp(k, px + pw / 2 + .11, Y - .085, fe - .10, .02, TEAL, .042)
    k.seam(bw + .03, bd + .03, X, Z, gap=.24, skip=[(-1.1, 1.45, .15, .4)]); k.tufts([(-1.45, .94), (1.45, .52), (1.45, .30), (-1.44, -.94), (1.40, -.92), (.55, .95), (-1.02, -.93), (1.05, .93)])
    with k.level(1, 2):      # beside the hall: two more containers for glass
        bottlebank(k, -1.27, -.355, -PI / 2, "#8A6A3E", BANK); bottlebank(k, -1.27, -.735, -PI / 2, "#C9CCC0", BANK)
    with k.level(2):
        sheet_ = ("#2F6F6A", "#EADFC6"); clothblind(k, -.72, Y - .100, fe + .030, .62, .22, .115, sheet_)
        for i, (x, fl) in enumerate(((.745, "tulip"), (.865, "daisy"), (.985, "lavender"), (1.105, "rose"))): bucket(k, x, .125 if i % 2 == 0 else .012, .325 if i % 2 == 0 else .385, fl, .92, ZINC if i % 2 else "#7E9A94", .19, .15, 4)
        if not k.far: k.box(.42, .014, .11, HONEY, .87, .110, .310, surf="planks", b=.003); [k.box(.018, .10, .09, HONEYD, .87 + s * .19, .012, .310, surf="planks", b=0) for s in (-1, 1)]
        fullcrate(k, -.93, .012, .845, "karotte", .19, .135, .10, .10); fullcrate(k, -.93 + .01, .112, .842, "orange", .18, .13, .09, -.06)
        bx = (posts[2] + posts[3]) / 2      # a board hangs from the beam on the right
        with k.at(0, 0, fe + .026): framed(k, bx, .872, .385, .0903, "banner:region", .010); [k.tube([(bx + q * .150, .918, .004), (bx + q * .150, .950, .004)], .0045, ZINC, 4) for q in (-1, 1) if k.near]
        garland(k, (xl - .02, Y - .02, fe + .10), (px - pw / 2 - .02, Y - .02, fe + .10), 7, .030); garland(k, (px + pw / 2 + .02, Y - .02, fe + .10), (xr + .02, Y - .02, fe + .10), 8, .030)
    with k.level(3):
        A = math.atan(s_); zc = .215      # solar panels on both sides of the porch roof
        with k.at(0, roofy(zc) + .034, zc, rx=A), k.at(0, 0, -.298): solar(k, -.62, .195, .29, 2, 1); solar(k, .98, .195, .29, 3, 1)
        # the drinks store: a glazed lean-to along the left wall
        ax0, ax1, az0, az1, ah = -1.455, xl, -.80, -.05, .74; AW, AD = ax1 - ax0, az1 - az0; ac, am = (ax0 + ax1) / 2, (az0 + az1) / 2; k.block(ax0, ax1, az0, az1)
        with k.on("-x", -ax0, am):
            k.wall(-AD / 2, AD / 2, .012, ah, LARCH, [shopwin(k, .155, .10, .36, .50, "room:regal", (.05, 0, .52, .72), .045, (2, 1), **dict(frame, board=None, t=.018, front=.012)), shopwin(k, -.215, .10, .24, .50, "room:regal", (.55, 0, .86, .72), .045, (1, 1), **dict(frame, board=None, t=.018, front=.012))], surf="planks", ground=False, corners=.010)
            framed(k, 0, ah - .058, .34, .085, "sign:getraenke", .010, .006)
        with k.on("+z", az1, ac): k.wall(-AW / 2, AW / 2, .012, ah, LARCH, [shopwin(k, -.02, .10, .27, .50, "room:regal", (.30, 0, .60, .72), .045, (1, 1), **dict(frame, board=None, t=.018, front=.012))], surf="planks", ground=False, corners=(.010, 0))
        with k.on("-z", -az0, -ac): k.wall(-AW / 2, AW / 2, .012, ah, LARCH, [], surf="planks", ground=False, corners=(0, .010))
        k.bar(((ax0 + ax1) / 2 - .02, ah + .075, az0 - .05), ((ax0 + ax1) / 2 - .02, ah + .075, az1 + .05), AW + .10, .016, "#7D8A8C", "metal", norm((-.30, 1, 0)), .003, 0, 9, keep=True, caps="flat")
        for s_z, z in ((1, az1), (-1, az0)): t3 = [(ax0, ah - .001, z), (ax1, ah - .001, z), (ax1, ah + .125, z)]; k.poly(t3 if s_z > 0 else t3[::-1], [(p[0] / .8, p[1] / .8) for p in (t3 if s_z > 0 else t3[::-1])], LARCH, "planks")
        pennants(k, (xl - .06, Y - .03, fe + .13), (px - pw / 2 - .06, PY + .03, pf + .10), 8, .04, ("#C9743A", "#EADFC6", "#2F6F6A", "#D9A441")); pennants(k, (px + pw / 2 + .06, PY + .03, pf + .10), (xr + .06, Y - .03, fe + .13), 9, .04, ("#C9743A", "#EADFC6", "#2F6F6A", "#D9A441"))
        for i in range(2): cart(k, tx, .22 + .092 * (4 + i), 0)
        planter(k, .55, .905, .30, .10, .12, 0, flowers="mix")
    if k.lod == 1: crumbs(k)
@smooth()
def clothblind(k, x, y, z, w, d, drop, cols):
    with k.at(0, 0, z): k.awning(x, y, w, d, cols, drop=drop, z=0, n=7, valance=.045)
