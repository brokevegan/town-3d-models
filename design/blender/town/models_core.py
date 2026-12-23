"""The examples: the bakery (a building with levels) and street furniture. Trees: models_trees.py. Copy from here."""
from registry import asset
from kit import *

ROPE = [[[89, 69], [80, 64.6], [68, 53], [60, 47]], [[60, 47], [52.8, 41.6], [47.5, 26], [38.5, 26]], [[38.5, 26], [28.5, 26], [21, 42], [21, 60]], [[21, 60], [21, 82], [37, 101], [60, 101]],
        [[60, 101], [83, 101], [99, 82], [99, 60]], [[99, 60], [99, 42], [91.5, 26], [81.5, 26]], [[81.5, 26], [72.5, 26], [67.2, 41.6], [60, 47]], [[60, 47], [52, 53], [40, 64.6], [31, 69]]]
def pretzel(k, x, y, z, size, thick, color="#A8652A", tube=48, seg=9, surf="painted", keep=False):
    pts = []; rad = []; s = size / 78; r = thick / 2; per = max(2, round(tube / 8))
    for si, sg in enumerate(ROPE):
        for i in range(1 if si else 0, per + 1):
            t = i / per; a = 1 - t; b = lambda j: a ** 3 * sg[0][j] + 3 * a * a * t * sg[1][j] + 3 * a * t * t * sg[2][j] + t ** 3 * sg[3][j]
            zz = {0: r * (1.7 - .8 * t), 1: r * .9 * max(0, 1 - t * 1.6), 6: -r * .9 * max(0, (t - .4) / .6), 7: r * (-.9 + 2.6 * t)}.get(si, 0); pts.append((x + (b(0) - 60) * s, y + (63.5 - b(1)) * s, z + zz))
            u = (si + t) / 8; rad.append(r * (.62 + .62 * math.sin(math.pi * u) ** .7))
    k.tube(pts, rad, color, seg, surf=surf, keep=keep)
def loaf(k, x, y, z, s=1, ry=0, color="#B06E33"):
    """A long country loaf with three floury cuts."""
    with k.at(x, y, z, ry=ry):
        k.ball(.045 * s, color, 0, .022 * s, 0, sx=1.42, sy=.72, sz=.92, seg=10, surf="plaster", rough=.05, seed=x * 9)
        if k.near:
            for i in (-1, 0, 1):
                with k.at(i * .027 * s, (.022 + .0324 * math.sqrt(1 - (i * .027 / .064) ** 2) - .0012) * s, 0, ry=.55, rz=-i * .32): k.ball(.024 * s, "#E4CA9C", 0, 0, 0, sx=.25, sy=.17, sz=1, seg=6, surf="plaster")

@asset("baeckerei", 2, 2, "core", seed=4, colors=dict(roof="#8E5341"))
def baeckerei(k):
    wall, wood, cream, green = "#E3CB9C", "#6B4A33", "#E6DCC6", "#56705C"; Z, bw, bd, H, rise = -.27, 1.46, 1.14, 1.34, .86; f = Z + bd / 2
    k.patch(k.rectpts(-.95, .95, -.93, .95), "paving"); k.plinth(bw, bd, .13, z=Z)
    with k.on("+z", f):
        # the shop front: a wooden frame with a big window, the door beside it
        k.wall(-bw / 2, bw / 2, .10, H, wall, [k.win(.27, .30, .76, .50, "shop:brot", frame=wood, bars=(4, 3), depth=.075, sill=None, t=.024), k.door(-.44, .075, .34, .76, "#6B3F26", trim=cream, frame=wood, step=2, lamp=False)], ground=False)
        for x in (-.145, .685): k.plaque(x, .50, .066, .72, .034, wood, surf="timber"); k.plaque(x, .155, .086, .13, .044, wood, surf="timber"); k.plaque(x, .845, .092, .040, .050, wood, surf="timber")
        k.plaque(.27, .212, .77, .15, .020, wood, surf="planks", vert=True, grid=12); k.box(.80, .024, .046, wood, .27, .148, .014, surf="timber", hide="-z")
        for x in (.045, .27, .495): k.plaque(x, .215, .19, .098, .028, "#7E5236", b=.010, surf="timber", wob=0)
        k.box(.88, .030, .100, wood, .27, .286, .036, surf="timber", hide="-z"); k.box(bw + .03, .040, .068, wood, 0, .880, .026, surf="timber", hide="-z"); k.box(bw + .01, .022, .040, wood, 0, .858, .014, surf="timber", hide="-z")
        k.sign("baeckerei", .16, 1.075, .92, .012); k.awning(.27, .872, .92, .34, ["#8F3F2E", "#E2D8C2"], z=.03); k.walllamp(-.70, .80); k.anchor("shelf", .24, .30, .02)
        for s in (-1, 1): k.quoins(s * bw / 2, .92, H - .02, side=s)
    with k.on("+x", bw / 2, -Z):
        k.wall(-bd / 2, bd / 2, .10, H, wall, [k.win(-.24, .46, .26, .38, shutters=green, trim=cream, box="red", bars=(2, 1)), k.win(0, H + .16, .22, .28, trim=wood, bars=(2, 1))], gable=(0, H + rise, bd / 2), ground=False); y = lambda x: H + rise * (1 - abs(x) / (bd / 2)) - .05
        k.timber((-bd / 2, H + .01), (bd / 2, H + .01), wood, .062, .020); k.timber((-.31, H + .47), (.31, H + .47), wood, .046)
        for x in (-.17, .17, -.40, .40): k.timber((x, H + .03), (x, y(x)), wood)
        k.timber((-.37, H + .04), (-.19, H + .40), wood, .040); k.timber((.37, H + .04), (.19, H + .40), wood, .040); k.timber((0, H + .49), (0, H + rise - .07), wood)
        for s in (-1, 1): k.quoins(s * bd / 2, .13, H - .03, side=s)
        k.anchor("work", .30, 0, .22)
    with k.on("-x", bw / 2, Z):
        k.wall(-bd / 2, bd / 2, .10, H, wall, [k.win(-.24, .46, .26, .38, shutters=green, trim=cream), k.win(.24, .46, .26, .38, trim=cream), k.win(0, H + .20, .22, .30, trim=cream, arch=.10)], gable=(0, H + rise, bd / 2), ground=False); k.timber((-bd / 2, H + .01), (bd / 2, H + .01), wood, .062, .020)
        for s in (-1, 1): k.quoins(s * bd / 2, .13, H - .03, side=s)
        k.bracketsign("schild", bd / 2 - .13, 1.10, lambda k: pretzel(k, 0, 0, 0, .125, .022, tube=32, seg=6), picture="baeckerei"); k.bare(.02, .32, .22, .15, "brick", 5); k.bare(-.48, 1.12, .12, .18, "brick", 8)
    with k.on("-z", -(Z - bd / 2)):
        k.wall(-bw / 2, bw / 2, .10, H, wall, [k.win(-.42, .46, .26, .36, trim=cream), k.win(.42, .46, .26, .36, trim=cream), k.door(0, .06, .32, .72, "#6B3F26", trim=cream, step=1, lamp=False, glass=False, name=None, kind="board")], ground=False)
        for s in (-1, 1): k.quoins(s * bw / 2, .13, H - .03, side=s)
    k.gable(bw, bd, H, rise, "roof", z=Z, barge=wood, over=.13, ends=.10, rafters=wood, pipes=[(-bw / 2 + .035, -H + .02)])
    # the oven: a brick stack that climbs the side of the house
    with k.at(bw / 2 + .10, 0, Z - .24):
        k.block(-.12, .125, -.19, .19)
        for s, o, w in (("+z", .17, .21), ("-z", .17, .21), ("+x", .105, .34)):
            with k.on(s, o): k.wall(-w / 2, w / 2, 0, .98, BRICK, surf="brick", detail=.2, corners=.007)
        k.box(.225, .030, .36, "#FFFFFF", 0, .97, 0, surf="ashlar", b=.008); k.lathe([(.215, 0), (.115, .16)], BRICK, 4, 0, 1.0, 0, surf="brick", smooth=False, start=math.pi / 4, sx=.70, sz=1.12)
    k.chimney(bw / 2 + .10, 1.10, Z - .24, 1.22, .15, pots=2)
    # in front of the shop
    for x, z, w, d, h, ry, y in ((.52, .24, .21, .15, .10, .12, 0), (.28, .27, .20, .15, .10, -.10, 0), (.42, .25, .18, .13, .08, .2, .10)):
        k.crate(x, .018 + y, f + z, None, w, d, h, ry)
        for i in range(5 if k.near else 2): loaf(k, x + w * (-.20 + .20 * (i % 3) + (.10 if i > 2 else 0)), .018 + y + h * (.60 + .30 * (i > 2)), f + z + (.012 if i % 2 else -.012), .80, 1.5 + k.R.random() * .3 if i < 3 else k.R.random() * .4, ("#9C6838", "#86552D", "#B08455")[i % 3]) if y or i < 6 else None
    k.pot(-.70, f + .14, "tulip", 1.05); k.pot(-.17, f + .14, "daisy", .95)
    with k.at(.80, 0, .62, ry=-.5):   # price board
        for s in (-1, 1):
            with k.at(0, .015, s * .055, rx=-.17, ry=0 if s > 0 else math.pi): k.box(.20, .34, .016, wood, surf="timber", b=.005, wob=0); k.pic(0, .03, .165, .28, "menu", .0125)
    k.bench(-.87, -.16, -math.pi / 2); k.anchor("queue", -.44, 0, f + .55, math.pi); k.anchor("work", .27, 0, f - .28)
    k.seam(bw + .04, bd + .04, 0, Z, skip=[(-.70, -.20, f - .1, f + .3), (.0, .7, f - .1, f + .3)]); k.tufts([(-.93, .55), (-.95, -.4), (.94, .30), (-.55, -.92), (.45, -.93), (.93, -.5), (.90, .93), (-.30, .94)])
    with k.level(2):    # a second awning and a bread table
        with k.on("-x", bw / 2, Z): k.awning(.02, .90, .78, .20, ["#8F3F2E", "#E2D8C2"], drop=.08)
        with k.at(-.10, .018, .72):
            for sx in (-1, 1): [k.post(sx * .16, sz * .075, .235, wood, .028) for sz in (-1, 1)]
            k.box(.42, .024, .23, "#8A6440", 0, .235, 0, surf="planks")
            for i in range(7): loaf(k, -.15 + .10 * (i % 4), .259, -.05 + .09 * (i // 4), .95, i * 1.1, ("#9C6838", "#86552D", "#B08455")[i % 3])
            for i in range(3): k.ball(.026, "#B9803F", .10 + i * .035, .275, .06, sx=2.6, sz=.8, sy=.8, seg=8, surf="plaster")
        k.pot(.86, .30, "lavender", 1.15)
    with k.level(3):    # the attic becomes a flat, and the golden pretzel goes up
        for x in (-.32, .32): k.dormer(x, H + .16, f - .05, .34, .32, .46, cream, "roof", frame=cream, trim=wood)
        k.tube([(0, H + rise - .04, Z), (0, H + rise + .26, Z)], .016, IRON, 8, keep=True)
        with k.part("brezel", (0, H + rise + .45, Z), (3, 9)): pretzel(k, 0, H + rise + .45, Z, .46, .085, GOLD, 56, 10, keep=True)
        k.anim("brezel", "sway", "y", .8, .45)
    k.anim("schild", "sway", "x", 1.3, .07)

@asset("laterne", 1, 1, "core", seed=3, kind="prop")
def laterne(k):
    """A cast-iron street lamp, 1.55 high, in the corner of its cell as before."""
    k.block(-.05, .05, -.05, .05); k.box(.15, .035, .15, "#FFFFFF", 0, -.01, 0, surf="ashlar", b=.008, keep=True); k.lathe([(.066, 0), (.066, .02), (.056, .030), (.048, .085), (.054, .098), (.036, .118), (.026, .17), (.020, .34), (.024, .355), (.017, .375), (.013, .80), (.012, 1.10), (.020, 1.125), (.012, 1.145), (.010, 1.20)], IRON, 14, 0, .025, 0, keep=True)
    if k.near:
        for i in range(8): a = i * math.pi / 4; k.tube([(math.sin(a) * .050, .058, math.cos(a) * .050), (math.sin(a) * .045, .105, math.cos(a) * .045)], .0055, IRON, 4)
    k.tube([(-.085, 1.10, 0), (.085, 1.10, 0)], .0062, IRON, 6); [k.ball(.011, IRON, s * .088, 1.10, 0, seg=8) for s in (-1, 1)]
    for s in (-1, 1): k.tube([(s * .010, 1.165, 0), (s * .045, 1.150, 0), (s * .062, 1.120, 0), (s * .045, 1.104, 0)], .0042, IRON, 5)
    k.lantern(0, 1.235, 0, 1.55); k.anchor("light", 0, 1.32, 0); k.tufts([(.07, .05), (-.07, -.03)], h=.07)

@asset("bank", 1, 1, "core", seed=5, kind="prop")
def bank(k): k.bench(0, -.08); k.tufts([(-.24, -.18), (.25, -.17), (.22, .02)], h=.08)

@asset("zaun", 1, 1, "core", seed=8, kind="prop")
def zaun(k):
    """One cell of picket fence along x (z = 0): pales of split wood, each cut and leaning a little differently."""
    k.block(-.5, .5, -.03, .03); pale(k, (-.5, 0), (.5, 0))
def pale(k, a, b, h=.36, color="#A79B8B", posts=True):
    L = math.dist(a, b); ry = -math.atan2(b[1] - a[1], b[0] - a[0]); n = max(2, round(L / .083))
    with k.at(a[0], 0, a[1], ry=ry):
        for y in (.09, h * .70): k.bar((0, y, -.014), (L, y, -.014), .016, .030, color, "timber", (0, 1, 0), .004, .002, .2, keep=True)
        for i in range(n):
            x = L * (i + .5) / n; hh = h * (.95 + k.R.random() * .10); w = .046 * (.85 + k.R.random() * .3); t = .013; lean = (k.R.random() - .5) * .05
            if k.far: k._flat(x, hh / 2 + .02, w, hh, 0, color, "timber", 0, 0, True); k._flat(x, hh / 2 + .02, w, hh, 0, color, "timber", 0, 0, True) if False else None; continue
            with k.at(x, 0, 0, rz=lean):
                e = .003; S = .7; o = k.R.random() * 9; F = [(-w / 2, .025), (w / 2, .025), (w / 2, hh - w * .55), (0, hh), (-w / 2, hh - w * .55)]
                for z, sg in ((t / 2, 1), (-t / 2, -1)): g = F if sg > 0 else F[::-1]; k.poly([(p[0], p[1], z) for p in g], [(p[1] / S + o, p[0] / S + o) for p in g], color, "timber", (0, 0, sg), wear=.2)
                for p, q in zip(F, F[1:] + F[:1]): nn = norm((q[1] - p[1], p[0] - q[0], 0)); k.poly([(p[0], p[1], t / 2), (p[0], p[1], -t / 2), (q[0], q[1], -t / 2), (q[0], q[1], t / 2)], [(p[1] / S + o, 0), (p[1] / S + o, .02), (q[1] / S + o, .02), (q[1] / S + o, 0)], color, "timber", nn, wear=.8)
        for x in ((0, L) if posts else ()): k.box(.052, h * 1.10, .052, color, x, 0, -.02, surf="timber", vert=True, b=.008, keep=True)
    m = max(2, round(L / .2)); k.tufts([(a[0] + (b[0] - a[0]) * (i + .3 + k.R.random() * .4) / m, a[1] + (b[1] - a[1]) * (i + .5) / m) for i in range(m)], h=.10)
