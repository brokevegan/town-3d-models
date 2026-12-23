"""The village school: brick with sandstone, a slate roof with a bell turret, a clock over the door, a noticeboard in the yard."""
from registry import asset
from kit import *

SAND, SLATE = "#D9C49A", "roof"

def noticeboard(k, x, z, ry=0):
    """Two posts, a little shingle roof, and the week's papers. Readable from the front."""
    with k.at(x, 0, z, ry=ry):
        k.block(-.33, .33, -.05, .05)
        for s in (-1, 1): k.post(s * .28, 0, .74, "#5F4734", .042)
        k.box(.54, .36, .022, "#6B4F39", 0, .30, 0, surf="planks", b=.005, grid=12)
        for s in (-1, 1): k.plaque(0, .48 + s * .175, .56, .030, .016, "#5F4734", z=.011, surf="timber"); k.plaque(s * .265, .48, .030, .33, .016, "#5F4734", z=.011, surf="timber")
        for px, py, w, h, name, rz in ((-.165, .485, .15, .20, "times", .03), (.015, .505, .16, .16, "map", -.02), (.17, .475, .12, .17, "poster1", .05)):
            with k.at(px, py, .0125 + .002, rz=rz): k.pic(0, -h / 2, w, h, name, .001)
        k.gable(.60, .10, .70, .085, "#6B5442", over=.055, ends=.03, thick=.016, barge=None, rafters=None, sag=.006, gutter=False, surf="shingle")

def hopscotch(k, x, z, s=.115):
    """Chalk squares on the paving, for hopping."""
    if not k.near: return
    line = lambda a, b: k.bar((x + a[0] * s, .0205, z - a[1] * s), (x + b[0] * s, .0205, z - b[1] * s), .007, .0016, "#E9E6DE", "plaster", (0, 1, 0), 0, 0, 9, hide="-z", caps=False)
    for r, wide in enumerate((0, 0, 1, 0, 1, 0)):
        X = 1 if wide else .5
        for a, b in (((-X, r), (X, r)), ((-X, r), (-X, r + 1)), ((X, r), (X, r + 1)), ((-X, r + 1), (X, r + 1))): line(a, b)
        if wide: line((0, r), (0, r + 1))

@asset("schule", 3, 3, "public", seed=31, colors=dict(roof="#5D666E", door="#3F5E4C"))
def schule(k):
    Z, bw, bd, H, rise = -.47, 2.34, 1.12, 1.14, .80; f, B = Z + bd / 2, "#FFFFFF"; pw, pf, PH, pr = .92, .42, 1.24, .52   # the entrance bay: width, front, wall height, gable
    k.patch(k.rectpts(-1.42, 1.42, -1.16, 1.42), "paving"); k.plinth(bw, bd, .16, z=Z); k.plinth(pw, pf - f + .10, .16, z=(pf + f - .10) / 2)
    big = dict(frame="#E6E0D2", trim=SAND, bars=(3, 3), arch=.10)
    with k.on("+z", f):
        for s in (-1, 1):
            a, b = sorted((s * (pw / 2 - .05), s * bw / 2)); k.wall(a, b, .12, H, B, [k.win(s * .765, .38, .46, .58, "shop:klasse", **big)], surf="brick", ground=False, corners=(0, .016) if s > 0 else (.016, 0)); k.quoins(s * bw / 2, .16, H - .02, side=s, w=.11)   # runs on behind the entrance bay: no gap in the corner
            k.box(.70, .040, .030, SAND, s * .815, .165, .008, surf="ashlar", hide="-z"); k.box(.70, .050, .044, SAND, s * .815, H - .055, .014, surf="ashlar", hide="-z")
    with k.on("+z", pf):   # the entrance: steps, a double door under an arch, the name, the clock
        k.wall(-pw / 2, pw / 2, .12, PH, B, [k.door(0, .13, .46, .74, "door", arch=.12, trim=SAND, frame="#4A3A2C", step=3, lamp=False, number=None)], surf="brick", gable=(0, PH + pr, pw / 2), ground=False)
        for s in (-1, 1): k.quoins(s * pw / 2, .16, PH - .02, side=s); k.walllamp(s * .355, .66)
        k.sign("schule", 0, 1.095, .66, .014); k.box(pw + .02, .040, .040, SAND, 0, PH - .02, .012, surf="ashlar", hide="-z")
        with k.at(0, PH + .205, .016, rx=math.pi / 2): k.disc(.112, "#FFFFFF", 0, .006, 0, 28 if k.near else 14, pic="clock"); k.lathe([(.108, 0), (.136, 0), (.136, .016), (.122, .026), (.108, .016)], SAND, 28 if k.near else 12, surf="ashlar", cap=False)
        with k.at(0, PH + .205, 0): k.clockhands(.10, z=.026)
    for s, face in ((1, "+x"), (-1, "-x")):
        with k.on(face, pw / 2, -s * (pf + f) / 2): k.wall(-(pf - f) / 2 - (.05 if s < 0 else 0), (pf - f) / 2 + (.05 if s > 0 else 0), .12, PH, B, [], surf="brick", ground=False); k.quoins(-s * (pf - f) / 2, .16, PH - .02, side=-s, w=.11)   # reaches into the wing: no gap in the corner
        with k.on(face, bw / 2, -s * Z):
            k.wall(-bd / 2, bd / 2, .12, H, B, [k.win(-.26, .40, .30, .54, frame="#E6E0D2", trim=SAND, bars=(2, 2)), k.win(.26, .40, .30, .54, frame="#E6E0D2", trim=SAND, bars=(2, 2)), k.win(0, H + .16, .24, .30, frame="#E6E0D2", trim=SAND, bars=(2, 2), arch=.10)], surf="brick", gable=(0, H + rise, bd / 2), ground=False)
            k.box(bd + .01, .044, .034, SAND, 0, H - .02, .010, surf="ashlar", hide="-z")
            k.quoins(-s * bd / 2, .16, H - .03, side=-s, w=.11)   # the front corners: corner stones need both faces, one alone looks loose from the side
    with k.on("-z", -(Z - bd / 2)):
        k.wall(-bw / 2, bw / 2, .12, H, B, [k.win(x, .40, .30, .54, frame="#E6E0D2", trim=SAND, bars=(2, 2)) for x in (-.62, .82)] + [k.door(.28, .06, .32, .72, "door", trim=SAND, step=1, lamp=False, glass=False, name=None, kind="board")], surf="brick", ground=False)
    k.gable(bw, bd, H, rise, SLATE, z=Z, barge="#D8CFBC", over=.12, ends=.08, surf="shingle", rafters="#6A5240", rafter_gap=.27, pipes=[(-bw / 2 + .035, -H + .02), (bw / 2 - .035, -H + .02)])
    k.gable(pf + .34, pw, PH, pr, SLATE, z=(pf - .34) / 2, ridge="z", barge="#D8CFBC", over=.09, ends=.07, surf="shingle", rafters=None, sag=.008, gutter=False)
    k.chimney(-.86, H + .46, Z - .20, .56, .15, pots=2)
    # the bell turret, astride the ridge
    y = H + rise - .10
    with k.at(0, y, Z):
        k.box(.36, .24, .36, "#6E5540", 0, 0, 0, surf="planks", vert=True, b=.006, keep=True, grid=12); k.box(.41, .030, .41, "#D8CFBC", 0, .235, 0, b=.008, keep=True)
        for a in (-1, 1): [k.post(a * .145, c * .145, .27, "#D8CFBC", .040, y=.26, surf="painted") for c in (-1, 1)]
        for r in (0, math.pi / 2, math.pi, -math.pi / 2):
            with k.at(ry=r): k.box(.26, .018, .018, "#D8CFBC", 0, .34, .150) if not k.far else None
        k.hip(.40, .40, .53, .40, SLATE, over=.045, gutter=False, fascia="#D8CFBC", surf="shingle", thick=.018); k.tube([(0, .90, 0), (0, 1.13, 0)], .0075, IRON, 6, keep=True); k.ball(.024, GOLD, 0, 1.02, 0, seg=10, keep=True)
        k.box(.30, .030, .034, "#5F4734", 0, .495, 0, surf="timber")
        with k.part("glocke", (0, .495, 0)): k.lathe([(.012, .150), (.036, .146), (.050, .125), (.056, .085), (.066, .040), (.086, .012), (.088, 0), (.078, .004), (.058, .040)], GOLD, 20 if k.near else 10, 0, .335, 0, cap=False, keep=True); k.ball(.017, IRON, 0, .338, 0, seg=8); k.tube([(0, .50, 0), (0, .345, 0)], .005, IRON, 5)
        k.anim("glocke", "free", "x")
    # the yard
    noticeboard(k, -.98, .74, .28); k.bench(.98, .52, 0); hopscotch(k, .92, 1.34)
    for x in (-.60, .60): k.pot(x, pf + .14, "lavender", 1.15)
    for x0, x1 in ((-1.14, -.56), (.56, 1.14)): [k.plant("lavender" if i % 2 else "daisy", x0 + (x1 - x0) * (i + .5) / 4, .018, f + .085, .16, .16, n=2) for i in range(4)]
    k.anchor("queue", 0, 0, 1.12, math.pi); k.anchor("work", .40, 0, .74); k.anchor("read", -.98 + .45 * math.sin(.28), 0, .74 + .45 * math.cos(.28), math.pi + .28)
    k.seam(bw + .04, bd + .04, 0, Z, skip=[(-1.3, 1.3, f - .1, f + .4)]); k.tufts([(-1.40, .1), (1.41, -.2), (-1.38, 1.30), (1.40, 1.36), (-.9, -1.15), (.5, -1.17), (-.35, 1.41), (1.40, -1.0)])
