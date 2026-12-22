"""First set: the bakery, the half-timbered house, trees and street furniture."""
from registry import asset
from kit import *

LEAF, LEAF2, FIR = "#A4D66A", "#8CCB5E", "#7FBB88"

def tufts(k, spots, kinds=("grass0", "grass1"), h=.13):
    for i, (x, z) in enumerate(spots): k.plant(kinds[int(k.R.random() * len(kinds))], x, 0, z, h * 1.15, h * (.8 + k.R.random() * .5), n=2)

def bread_emblem(k):
    pretzel(k, 0, 0, 0, .125, .020, tube=26, seg=5)
ROPE = [[[89, 69], [80, 64.6], [68, 53], [60, 47]], [[60, 47], [52.8, 41.6], [47.5, 26], [38.5, 26]], [[38.5, 26], [28.5, 26], [21, 42], [21, 60]], [[21, 60], [21, 82], [37, 101], [60, 101]],
        [[60, 101], [83, 101], [99, 82], [99, 60]], [[99, 60], [99, 42], [91.5, 26], [81.5, 26]], [[81.5, 26], [72.5, 26], [67.2, 41.6], [60, 47]], [[60, 47], [52, 53], [40, 64.6], [31, 69]]]
def pretzel(k, x, y, z, size, thick, color="#C9822F", tube=48, seg=7, mat=A, strip="paint"):
    pts = []; rad = []; s = size / 78; r = thick / 2; per = max(2, round(tube / 8))
    for si, sg in enumerate(ROPE):
        for i in range(1 if si else 0, per + 1):
            t = i / per; a = 1 - t; b = lambda j: a ** 3 * sg[0][j] + 3 * a * a * t * sg[1][j] + 3 * a * t * t * sg[2][j] + t ** 3 * sg[3][j]
            zz = {0: r * (1.7 - .8 * t), 1: r * .9 * max(0, 1 - t * 1.6), 6: -r * .9 * max(0, (t - .4) / .6), 7: r * (-.9 + 2.6 * t)}.get(si, 0); pts.append((x + (b(0) - 60) * s, y + (63.5 - b(1)) * s, z + zz))
            u = (si + t) / 8; rad.append(r * (.62 + .62 * math.sin(math.pi * u) ** .7))
    k.tube(pts, rad, color, seg, mat=mat, strip=strip)

@asset("baeckerei", 2, 2, "core", seed=4, colors=dict(roof="#B9654A"))
def baeckerei(k):
    wall, wood, roof, cream = "#F6DFB4", "#8A5230", "#B9654A", "#FFF6E2"; Z, bw, bd, H = -.27, 1.46, 1.14, 1.22; f = Z + bd / 2
    k.patch(k.rectpts(-.95, .95, -.93, .95), PAVE, scale=1.4)
    k.box(bw + .05, .11, bd + .05, "#CFC3AE", 0, 0, Z, b=.012, strip="ashlar", hide="-y")
    with k.on("+z", f):
        # shop front: a wooden frame with a big window and the door beside it
        k.wall(-bw / 2, bw / 2, 0, H, wall, [k.win(.27, .27, .74, .46, "shop:brot", frame=wood, bars=(3, 2), depth=.055, sill=None, t=.026), k.door(-.46, .055, .30, .62, "#7A4526", trim=cream, frame=wood, step=1, lamp=False)])
        for x in (-.135, .675): k.plaque(x, .43, .06, .72, .026, wood, strip="beam"); k.plaque(x, .10, .08, .10, .036, wood, strip="beam"); k.plaque(x, .775, .08, .05, .036, wood, strip="beam")
        k.plaque(.27, .162, .76, .16, .018, wood, strip="plank"); 
        for x in (.04, .27, .50): k.plaque(x, .162, .19, .10, .026, "#9C6239", b=.008)
        k.box(.80, .028, .085, wood, .27, .245, .03, strip="beam", hide="-z")
        k.box(bw + .02, .034, .055, wood, 0, .80, .02, strip="beam", hide="-z"); k.sign("baeckerei", .10, .935, .84, .012)
        k.awning(.27, .80, .88, .30, ["#E2703F", "#FFF3DC"], z=.03)
        k.walllamp(-.72, .60); k.walllamp(-.20, .60)
        for i, x in enumerate((-.12, .06, .24, .42)): k.anchor("shelf", x, .27, .02) if i == 1 else None
    with k.on("+x", bw / 2, -Z):
        k.wall(-bd / 2, bd / 2, 0, H, wall, [k.win(-.22, .40, .25, .33, shutters="#5F8F6B", trim=cream, box="red", bars=(2, 1))], gable=(0, H + .74, bd / 2))
        for q in ((-.20, 1.20, 0), (0, 1.20, 0), (.20, 1.32, 0)): k.timber((q[0], H + .02), (q[0], H + .74 - abs(q[0]) * 1.298 - .06), wood)
        k.timber((-bd / 2, H + .01), (bd / 2, H + .01), wood, .055, .018); k.timber((-.36, H + .24), (.36, H + .24), wood)
        k.anchor("work", .30, 0, .22)
    with k.on("-x", bw / 2, Z):
        k.wall(-bd / 2, bd / 2, 0, H, wall, [k.win(-.18, .40, .25, .33, shutters="#5F8F6B", trim=cream), k.win(.22, .40, .25, .33, shutters=None, trim=cream), k.win(0, H + .20, .19, .24, trim=cream, arch=.08, shutters=None)], gable=(0, H + .74, bd / 2))
        k.timber((-bd / 2, H + .01), (bd / 2, H + .01), wood, .055, .018)
        k.bracketsign("schild", bd / 2 - .12, .88, bread_emblem)
    with k.on("-z", -(Z - bd / 2)): k.wall(-bw / 2, bw / 2, 0, H, wall, [k.win(-.36, .42, .25, .30, trim=cream), k.win(.36, .42, .25, .30, trim=cream), k.door(0, .04, .27, .56, "#7A4526", trim=cream, step=1, lamp=False, glass=False, name=None, kind="board")])
    k.gable(bw, bd, H, .74, "roof", z=Z, barge=cream, over=.12, ends=.09, pipes=[(-bw / 2 + .03, -H + .02)])
    # the baker's oven: a brick stack that climbs the side of the house
    with k.at(bw / 2 + .085, 0, Z - .24):
        for s, o, w in (("+z", .16, .19), ("-z", .16, .19), ("+x", .095, .32)):
            with k.on(s, o): k.wall(-w / 2, w / 2, 0, .92, BRICK, strip="brick", detail=.2)
        k.lathe([(.19, 0), (.10, .10)], "#CFC3AE", 4, 0, .92, 0, strip="ashlar", smooth=False, start=math.pi / 4, sx=.72, sz=1.22)
    k.chimney(bw / 2 + .085, .98, Z - .24, 1.08, .145, pots=2)
    # in front of the shop
    k.crate(.52, .018, f + .22, "brot", ry=.12); k.crate(.30, .018, f + .25, "brot", ry=-.10); k.crate(.44, .118, f + .22, "brot", w=.17, d=.12, h=.08, ry=.2)
    k.pot(-.70, f + .13, "tulip", 1.05); k.pot(-.21, f + .13, "daisy", 1.0)
    with k.at(.80, 0, .62, ry=-.5):   # price board
        for s in (-1, 1):
            with k.at(0, .02, s * .045, rx=-s * .17, ry=0 if s > 0 else math.pi): k.box(.17, .27, .014, "#7A5230", strip="beam"); k.pic(0, .02, .15, .235, "menu", .0085)
    k.bench(-.62, .76, 0)
    k.anchor("queue", -.46, 0, f + .55, math.pi); k.anchor("work", .27, 0, f - .28)
    tufts(k, [(-.93, .55), (-.95, -.4), (.94, .30), (-.55, -.90), (.45, -.92)])
    with k.level(2):    # a second awning and a bread table
        with k.on("-x", bw / 2, Z): k.awning(-.18 + .20, .80, .72, .17, ["#E2703F", "#FFF3DC"], drop=.07)
        with k.at(-.12, .018, .70):
            for sx in (-1, 1):
                for sz in (-1, 1): k.post(sx * .15, sz * .07, .19, wood)
            k.box(.36, .022, .20, "#C08D55", 0, .19, 0, strip="plank")
            k.crate(-.08, .212, 0, "brot", w=.17, d=.15, h=.05); k.crate(.09, .212, 0, "kaese", w=.15, d=.15, h=.05)
        k.pot(.93 - .08, .28, "lavender", 1.1)
    with k.level(3):    # the attic becomes a flat, and the golden pretzel goes up
        k.dormer(-.30, H + .13, f - .05, .30, .27, .42, cream, "roof", frame=wood, trim=wood); k.dormer(.30, H + .13, f - .05, .30, .27, .42, cream, "roof", frame=wood, trim=wood)
        k.tube([(0, H + .70, Z), (0, H + .98, Z)], .014, IRON, 6)
        with k.part("brezel", (0, H + 1.18, Z), (3, 9)): pretzel(k, 0, H + 1.18, Z, .46, .085, "#F0B040", 56, 8, mat=G, strip="metal")
        k.anim("brezel", "sway", "y", .8, .45)
    k.anim("schild", "sway", "x", 1.3, .07)

@asset("fachwerk", 2, 2, "core", seed=6, colors=dict(wall="#FBF3E0", roof="#C2563C", door="#3F7A58"))
def fachwerk(k):
    wood, stone = "#6A4430", "#C9BDA8"; Z = -.24; w1, d1, h1 = 1.16, 1.06, .68; w2, d2, y2 = 1.32, 1.22, 1.26; rise = .86; f1, f2 = Z + d1 / 2, Z + d2 / 2
    k.patch([(-.38, .93), (-.06, .95), (-.04, f1), (-.40, f1)], PAVE)
    with k.on("+z", f1): k.wall(-w1 / 2, w1 / 2, 0, h1, stone, [k.door(-.22, .055, .30, .58, "door", arch=.12, trim="#E6DAC2", frame=wood, step=1, kind="board", glass=True), k.win(.30, .29, .25, .26, trim="#E6DAC2", frame="#FBF6EA", bars=(2, 2))], strip="rubble")
    for s, sg in (("+x", 1), ("-x", -1)):
        with k.on(s, w1 / 2, -sg * Z): k.wall(-d1 / 2, d1 / 2, 0, h1, stone, [k.win(-.20, .30, .23, .25, trim="#E6DAC2", bars=(2, 2)), k.win(.22, .30, .23, .25, trim="#E6DAC2", bars=(2, 2))], strip="rubble")
    with k.on("-z", -(Z - d1 / 2)): k.wall(-w1 / 2, w1 / 2, 0, h1, stone, [k.win(-.28, .30, .23, .25, trim="#E6DAC2"), k.door(.22, .04, .27, .54, "door", trim="#E6DAC2", kind="board", glass=False, step=1, lamp=False, name=None)], strip="rubble")
    # the upper floor juts out over carved beam ends
    k.box(w2 + .015, .055, d2 + .015, wood, 0, h1 - .005, Z, strip="beam")
    for s, o, L, c in (("+z", f1, w2, 0), ("+x", w1 / 2, d2, -Z), ("-x", w1 / 2, d2, Z)):
        with k.on(s, o, c):
            for i in range(8): x = -L / 2 + .06 + (L - .12) * i / 7; k.box(.045, .045, .085, "#7C5138", x, h1 - .052, .035, strip="beam", b=.008, hide="-z")
    def frame(L, cols, gable=False):
        b, t = h1 + .05, y2; k.timber((-L / 2, b + .024), (L / 2, b + .024), wood, .05, .016); k.timber((-L / 2, t - .02), (L / 2, t - .02), wood, .05, .016)
        for x in (-L / 2 + .024, L / 2 - .024): k.timber((x, b + .04), (x, t - .04), wood, .05, .016)
        for x in cols: k.timber((x, b + .04), (x, t - .04), wood, .042)
    def cross_(x0, x1, y0, y1): k.timber((x0, y0), (x1, y1), wood, .032, .010); k.timber((x0, y1), (x1, y0), wood, .032, .012)
    def brace(x0, y0, x1, y1): k.timber((x0, y0), (x1, y1), wood, .040, .011)
    b, t = h1 + .07, y2 - .04; wy, wh = h1 + .235, .27
    with k.on("+z", f2):
        k.wall(-w2 / 2, w2 / 2, h1 + .03, y2, "wall", [k.win(-.30, wy, .235, wh, box="red", bars=(2, 1)), k.win(.30, wy, .235, wh, box="red", bars=(2, 1)), k.win(0, y2 + .17, .20, .25, box="mix", bars=(2, 1))], gable=(0, y2 + rise, w2 / 2), ground=False)
        frame(w2, (-.445, -.155, .155, .445)); k.timber((-.155, wy - .02), (-.445, wy - .02), wood, .034); k.timber((.155, wy - .02), (.445, wy - .02), wood, .034)
        cross_(-.13, .13, b + .02, wy - .03); brace(-.42, wy - .04, -.18, b + .02); brace(.42, wy - .04, .18, b + .02); k.timber((-.13, wy - .02), (.13, wy - .02), wood, .034); brace(-.12, wy, .0, t - .02); brace(.12, wy, 0, t - .02)
        brace(-.63, b, -.47, t); brace(.63, b, .47, t)
        # the gable
        hy = lambda x: y2 + rise - abs(x) * rise / (w2 / 2)
        k.timber((-.36, y2 + .40), (.36, y2 + .40), wood, .042); 
        for x in (-.135, .135): k.timber((x, y2 + .02), (x, y2 + .39), wood, .042)
        k.timber((0, y2 + .42), (0, hy(0) - .08), wood, .042); brace(-.33, y2 + .03, -.155, y2 + .37); brace(.33, y2 + .03, .155, y2 + .37); brace(-.20, y2 + .42, -.02, y2 + .60); brace(.20, y2 + .42, .02, y2 + .60)
        for x in (-.44, .44): k.timber((x, y2 + .02), (x, hy(x) - .02), wood, .040)
        k.timber((-.135, y2 + .15), (.135, y2 + .15), wood, .034)
    for s, sg in (("+x", 1), ("-x", -1)):
        with k.on(s, w2 / 2, -sg * Z):
            k.wall(-d2 / 2, d2 / 2, h1 + .03, y2, "wall", [k.win(-.24, wy, .22, wh, bars=(2, 1), box="mix" if sg > 0 else None), k.win(.24, wy, .22, wh, bars=(2, 1))], ground=False)
            frame(d2, (-.375, -.105, .105, .375)); brace(-.58, b, -.40, t); brace(.58, b, .40, t); cross_(-.085, .085, b + .02, t - .02); 
            for x in (-.24, .24): k.timber((x - .12, wy - .02), (x + .12, wy - .02), wood, .034)
    with k.on("-z", -(Z - d2 / 2)):
        k.wall(-w2 / 2, w2 / 2, h1 + .03, y2, "wall", [k.win(-.30, wy, .22, wh, bars=(2, 1)), k.win(.30, wy, .22, wh, bars=(2, 1)), k.win(0, y2 + .18, .18, .22)], gable=(0, y2 + rise, w2 / 2), ground=False); frame(w2, (-.44, -.16, .16, .44)); cross_(-.13, .13, b, t); brace(-.63, b, -.47, t); brace(.63, b, .47, t); k.timber((-.36, y2 + .42), (.36, y2 + .42), wood, .042)
    k.gable(d2, w2, y2, rise, "roof", z=Z, ridge="z", over=.12, ends=.12, barge=wood, sag=.022, rafters="#7C5138")
    k.chimney(.30, y2 + .30, Z - .26, .66, .14)
    # garden: fence, hedge corner, flower beds, stepping stones, a climbing rose
    P = [(-.92, .92), (-.42, .92)], [(-.02, .92), (.92, .92)], [(.92, .92), (.92, -.10)], [(-.92, .92), (-.92, -.10)]
    for a, b_ in P: picket(k, a, b_)
    for x in (-.40, -.04): k.post(x, .92, .30, "#F4EEDF", .05, strip="paint"); k.ball(.028, "#F4EEDF", x, .32, .92, seg=8)
    bed(k, .20, .80, f1 + .10, f1 + .22, ("tulip", "daisy", "lavender")); bed(k, -.86, -.70, .15, .80, ("rose", "daisy"))
    with k.on("+z", f1):  # climbing rose beside the door
        k.tube([(.09, 0, .03), (.075, .25, .035), (.10, .45, .03), (.06, .62, .04)], .009, "#6E5138", 5)
        for i, (x, y, r) in enumerate(((.085, .30, .07), (.105, .44, .08), (.065, .57, .09), (.10, .66, .08))): leafy(k, x, y, .045, r, LEAF); 
        for x, y in ((.05, .40), (.12, .50), (.05, .60), (.11, .31), (.12, .64)): k.ball(.017, "#E0506A", x, y, .085, seg=6)
    tufts(k, [(.62, .72), (.40, .62), (-.60, .60), (-.62, .30), (.80, .30), (.76, -.55), (-.80, -.60), (.10, .62)], h=.12)
    k.anchor("work", .5, 0, .60); k.anchor("queue", -.22, 0, .72, math.pi)
    # a little well
    with k.at(.66, 0, .34): well(k, .62)

def leafy(k, x, y, z, r, color):
    """A few leaf clusters on a wall."""
    for i in range(2 if k.far else 4):
        a = i * 1.7 + x * 9; p = (x + math.cos(a) * r * .5, y + math.sin(a) * r * .5, z + .012 * i); t = k.R.random() * 6; U, V = (math.cos(t) * r * .8, math.sin(t) * r * .8, .02), (-math.sin(t) * r * .8, math.cos(t) * r * .8, -.01)
        pts = [add(p, add(mul(U, sx), mul(V, sy))) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; k.poly(pts, k.cell(f"clump{i % 3}"), color, F, [norm((math.cos(a) * .4, .5, 1))] * 4, ao=.72 + .09 * i)
def bed(k, x0, x1, z0, z1, kinds, h=.17, soil="#6B4A33", rim="#C9BDA8"):
    """A flower bed with a low stone edge."""
    w, d = x1 - x0, z1 - z0; cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    k.box(w, .022, d, soil, cx, 0, cz, b=.01, strip="paint", hide="-y")
    if rim and not k.far:
        for x, z, ww, dd in ((cx, z1, w, .03), (cx, z0, w, .03), (x0, cz, .03, d), (x1, cz, .03, d)): k.box(ww + .02, .038, dd, rim, x, 0, z, b=.008, strip="ashlar", hide="-y", dens=900)
    n = max(1, round(w * d / .016)); long = w >= d
    if k.far: n = max(1, n // 3)
    for i in range(n):
        t = (i + .5) / n; s = (rnd(i * 3.3 + x0 * 7) - .5) * .6; x, z = (x0 + w * t, cz + d * s) if long else (cx + w * s, z0 + d * t); k.plant(kinds[i % len(kinds)], x, .012, z, h * 1.0, h * (.85 + rnd(i * 1.9) * .3), n=2)
def picket(k, a, b, color="#F4EEDF", h=.20, gap=.075):
    """A white picket fence from a to b (x, z)."""
    L = math.dist(a, b); ang = math.atan2(-(b[1] - a[1]), b[0] - a[0]); n = max(2, round(L / gap))
    with k.at(a[0], 0, a[1], ry=ang):
        for y in (.055, .135): k.box(L, .020, .014, color, L / 2, y, -.008, b=.003, hide="-x+x")
        if k.far: k.box(L, h * .82, .004, color, L / 2, .02, .004, hide="-x+x-y"); return
        for i in range(n):
            x = L * (i + .5) / n; w = .036; hh = h * (.97 + .06 * k.R.random()); lean = (k.R.random() - .5) * .05; z0, z1 = 0, .012; y0 = STRIPS_PAINT; P = [(-w / 2, .012), (w / 2, .012), (w / 2, hh - .022), (0, hh), (-w / 2, hh - .022)]
            with k.at(x, 0, 0, rz=lean):
                uv = [(p[1] * 400, y0 + 12 + p[0] * 200) for p in P]; k.poly([(p[0], p[1], z1) for p in P], uv, color, A, (0, 0, 1)); k.poly([(p[0], p[1], z0) for p in P][::-1], uv[::-1], color, A, (0, 0, -1))
                for i2 in range(1, 5): p, q = P[i2], P[(i2 + 1) % 5]; k.poly([(p[0], p[1], z1), (p[0], p[1], z0), (q[0], q[1], z0), (q[0], q[1], z1)], [uv[i2]] * 4, color, A)
STRIPS_PAINT = 976
def well(k, s=1):
    r = .20 * s
    k.lathe([(r * 1.08, 0), (r, .03 * s), (r, .24 * s), (r * 1.1, .245 * s), (r * 1.1, .28 * s), (r * .82, .285 * s), (r * .80, .20 * s)], STONE, 12, strip="ashlar", cap=False)
    k.disc(r * .82, "#FFFFFF", 0, .21 * s, 0, 12, mat=G, pic="water")
    for sx in (-1, 1): k.post(sx * r * .98, 0, .62 * s, "#7C5138", .035 * s)
    k.gable(.42 * s, .34 * s, .60 * s, .15 * s, "roof" if s < .9 else "#B9654A", over=.03 * s, ends=.04 * s, thick=.018 * s, barge=None, rafters=None, sag=0, gutter=False)
    k.tube([(-r * 1.15, .46 * s, 0), (r * 1.15, .46 * s, 0)], .014 * s, "#9A6A44", 6); k.tube([(r * 1.15, .46 * s, 0), (r * 1.3, .46 * s, 0), (r * 1.3, .38 * s, 0), (r * 1.5, .38 * s, 0)], .008 * s, IRON, 4)
    k.tube([(0, .46 * s, .012 * s), (0, .33 * s, .012 * s)], .005 * s, "#D9C39A", 4); k.lathe([(.034 * s, 0), (.042 * s, .07 * s)], "#A9764A", 8, 0, .255 * s, .012 * s, strip="plank")

# ---------- trees ----------
def trunk(k, h, r, color="#8B6248", lean=.04, seed=0, branches=3):
    a = seed * 2.1; dx, dz = math.cos(a) * lean, math.sin(a) * lean; pts = [(0, -.02, 0), (dx * .1, h * .12, dz * .1), (dx * .5, h * .5, dz * .4), (dx, h, dz)]
    k.tube(pts, [r * 1.55, r * 1.05, r * .85, r * .62], color, 8, strip="beam")
    if k.far: return
    for i in range(4): b = a + i * 1.6; k.tube([(math.cos(b) * r * .4, .06, math.sin(b) * r * .4), (math.cos(b) * r * 1.5, .022, math.sin(b) * r * 1.5), (math.cos(b) * r * 2.5, -.012, math.sin(b) * r * 2.5)], [r * .55, r * .42, r * .12], color, 5, strip="beam")
    for i in range(branches): b = a + .6 + i * 6.283 / branches; k.tube([(dx * .8, h * .72, dz * .8), (dx + math.cos(b) * h * .16, h * .95, dz + math.sin(b) * h * .16), (dx + math.cos(b) * h * .34, h * 1.18, dz + math.sin(b) * h * .34)], [r * .5, r * .38, r * .2], color, 5, strip="beam")
def leaftree(k, s, blobs, color="leaf", seed=0, n=30, pics=("clump0", "clump1", "clump2"), th=.46, tr=.05, bark="#8B6248"):
    k.wob = 0; trunk(k, th * s, tr * s, bark, seed=seed); k.crown([(x * s, y * s, z * s, r * s) for x, y, z, r in blobs], color, pics, n, seed=seed)
@asset("baum", 1, 1, "core", colors=dict(leaf="#9AD25F"), ground=True)
def baum(k): leaftree(k, 1, [(0, .84, 0, .34), (.20, .66, .10, .22), (-.19, .68, .08, .23), (.02, .66, -.20, .21), (-.03, 1.06, -.02, .22)], seed=1)
@asset("baum2", 1, 1, "core", colors=dict(leaf="#B8DC6A"))
def baum2(k): leaftree(k, 1, [(0, .92, 0, .29), (.02, 1.22, .02, .21), (.15, .70, .06, .20), (-.15, .74, -.06, .20)], seed=2, n=28, th=.50)
@asset("baum3", 1, 1, "core", colors=dict(leaf="#82C763"))
def baum3(k): leaftree(k, 1, [(-.14, .82, .04, .28), (.17, .92, -.02, .29), (.04, .74, .20, .21), (.02, .72, -.19, .22), (0, 1.12, 0, .20)], seed=3, n=28, th=.48, tr=.056)
def conifer(k, H, R_, color="leaf", tiers=7, seed=0, bark="#7A5642"):
    k.wob = 0; seg = 6 if k.far else 10; tiers = 4 if k.far else tiers; k.tube([(0, -.02, 0), (0, H * .3, 0), (.01, H * .9, 0)], [.050, .042, .012], bark, 7, strip="beam")
    x, y, w, h = layout.L["fir"]; y0 = H * .15
    for t in range(tiers):
        f = t / (tiers - 1); r = R_ * (1 - f) ** .86 + .055 * H; yb = y0 + (H - y0) * (f ** .93) * .80; top = yb + (H - y0) * (.36 - .12 * f); off = seed + t * .7; shade = .62 + .38 * f
        for i in range(seg):
            a0, a1 = off + 6.2832 * i / seg, off + 6.2832 * (i + 1) / seg; rj = lambda q: r * (1 + .13 * math.sin(q * 3 + t * 2.1 + seed)); dj = lambda q: -.025 * math.sin(q * 4 + t) - .04 * (1 - f)
            P = lambda q, rr, yy: (math.sin(q) * rr, yy, math.cos(q) * rr); N = lambda q, up: norm((math.sin(q), up, math.cos(q))); u0, u1 = x + w * ((i * 2) % seg) / seg, x + w * (((i * 2) % seg) + 2) / seg
            u1 = min(u1, x + w - 1); ym = yb + (top - yb) * .42; q = [P(a0, rj(a0), yb + dj(a0)), P(a1, rj(a1), yb + dj(a1)), P(a1, rj(a1) * .66, ym), P(a0, rj(a0) * .66, ym)]
            k.poly(q, [(u0, y + h - 14), (u1, y + h - 14), (u1, y + h * .45), (u0, y + h * .45)], color, F, [N(a0, .35), N(a1, .35), N(a1, .6), N(a0, .6)], ao=[min(1, shade + .22), min(1, shade + .22), shade, shade])
            q = [q[3], q[2], P(a1, .012, top), P(a0, .012, top)]; k.poly(q, [(u0, y + h * .45), (u1, y + h * .45), (u1, y + 3), (u0, y + 3)], color, F, [N(a0, .6), N(a1, .6), N(a1, .9), N(a0, .9)], ao=[shade, shade, shade * .72, shade * .72])
    if not k.far: k.plant("pine", 0, H * .93, 0, .13, .16, 2, "leaf", ao0=.9)
@asset("tanne", 1, 1, "core", colors=dict(leaf="#8CC48E"))
def tanne(k): conifer(k, 1.32, .33, seed=1)
@asset("tanne2", 1, 1, "core", colors=dict(leaf="#7CB687"))
def tanne2(k): conifer(k, 1.62, .36, tiers=8, seed=2.4)

# ---------- street furniture ----------
@asset("laterne", 1, 1, "core")
def laterne(k): k.wob = .003; lamp(k)
def lamp(k, h=1.02):
    s = 6 if k.far else 8
    k.lathe([(.062, 0), (.062, .03), (.050, .036), (.046, .075), (.032, .10), (.028, .17), (.034, .18), (.034, .195), (.019, .21), (.016, h - .10), (.022, h - .09), (.022, h - .075), (.012, h - .06), (.012, h - .01), (.034, h)], IRON, s, strip="paint")
    if not k.far:
        k.tube([(-.095, h - .15, 0), (.095, h - .15, 0)], .006, IRON, 5); k.ball(.012, IRON, -.10, h - .15, 0, seg=6); k.ball(.012, IRON, .10, h - .15, 0, seg=6)
        for i in range(4):
            with k.at(ry=i * math.pi / 2): k.tube([(.012, h - .11, 0), (.045, h - .085, 0), (.052, h - .045, 0), (.030, h - .02, 0)], .0045, IRON, 4)
    k.lantern(0, h, 0, 1.45); k.anchor("light", 0, h + .09, 0)
@asset("bank", 1, 1, "core")
def bank(k): k.wob = 0; k.bench(0, 0)
@asset("blumenbeet", 1, 1, "core")
def blumenbeet(k):
    k.wob = 0; n = 14 if not k.far else 8
    for i in range(n):   # a ring of hand-laid stones
        a = 6.2832 * i / n; r = .37 + (rnd(i) - .5) * .012; k.box(.150, .072 + rnd(i * 2.1) * .016, .085, ("#D3C7B2", "#C5B8A3", "#DDD2BE")[i % 3], math.sin(a) * r, -.004, math.cos(a) * r, b=.018, strip="ashlar", ry=a + (rnd(i * 5) - .5) * .1, hide="-y")
    k.lathe([(.34, .03), (.22, .062), (0, .078)], "#6B4A33", 10, cap=False)
    rings = ((0, 1, "rose", .24), (.12, 5, "tulip", .20), (.215, 9, "daisy", .17), (.295, 12, "lavender", .145)); 
    for r, m, name, h in rings:
        m = max(1, m // 2) if k.far else m
        for i in range(m): a = 6.2832 * (i + .3 * r * 10) / m; k.plant(name, math.sin(a) * r, .055 * (1 - r * 1.6) + .012, math.cos(a) * r, h * .95, h * (.9 + rnd(i * 1.7 + r * 50) * .25), n=2)
@asset("zaun", 1, 1, "core")
def zaun(k):   # one cell of fence along x, in the middle of the cell: repeats without a gap
    k.wob = 0; picket(k, (-.5, 0), (.5, 0)); k.post(-.5, 0, .235, "#F4EEDF", .040, strip="paint"); k.ball(.024, "#F4EEDF", -.5, .245, 0, seg=8)
@asset("grasbueschel", 1, 1, "core")
def grasbueschel(k): k.plant("grass0", 0, 0, 0, .20, .17, 3); k.plant("grass1", .12, 0, .06, .15, .15, 2)
