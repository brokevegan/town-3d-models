"""Examples of the lead: the living room without furniture, the sofa and the bookcase. Measure your own pieces by these."""
import math
from rkit import *

@shell("wohnzimmer")
def wohnzimmer(k):
    with k.on("+z", -1): k.wallface(-1.2, 1.2); k.skirting(-1.2, 1.2)
    with k.on("+x", -1.2):   # x along the wall = minus z of the room
        k.wallface(-1, 1, [(.25, .80, .50, .45)]); k.skirting(-1, 1); k.window(.25, .80, .50, .45)
        k.rod(-.10, .60, 1.105, .050, rings=10); G = "#75907A"
        k.curtain(-.085, .065, .50, 1.098, G, .050, folds=5, amp=.015, tie=.74, side=-1, seed=2); k.curtain(.435, .585, .50, 1.098, G, .050, folds=5, amp=.015, tie=.74, side=1, seed=5)
        with k.having(finish="satin"):   # a radiator with ribs
            E = "#EBE6DB"
            for i in range(11): x = .05 + i * .040; k.softbox(.030, .35, .036, E, x, .085, .034, r=.012, puff=.001, surf="painted", n=1, cs=1, hide="-z")
            for y in (.115, .400): k.tube([(.03, y, .032), (.47, y, .032)], .0095, E, 8)
            k.tube([(.035, .118, .032), (-.005, .118, .032), (-.010, .10, .032), (-.010, 0, .032)], .0055, E, 7); k.box(.020, .026, .022, "#F3F0E8", -.004, .106, .034, b=.004)
        for y, sock in ((.55, 0), (.13, 1)):   # light switch and socket
            k.plaque(-.90, y, .040, .040, .005, "#F4F1E8", b=.002, wob=0); k.disc_(.0145, "#E9E5DA", -.90, y, .0045, 16, t=.002) if sock else k.plaque(-.90, y, .026, .026, .003, "#FBF9F3", z=.0045, b=.002, wob=0)
            if sock: [k.ball(.0022, "#3A3733", -.90 + s * .0055, y, .0065, seg=6) for s in (-1, 1)]
    k.wallcaps()
    with k.at(.92, 0, -1):   # the little wall shelf
        k.board(.42, .018, .115, WALNUT, 0, .960, .0585)
        for s in (-1, 1): k.box(.012, .075, .010, IRON, s * .145, .884, .006, b=.002, surf="metal"); k.tube(curve([(s * .145, .892, .010), (s * .145, .905, .050), (s * .145, .955, .092)], 4), .0042, IRON, 6)
        k.vase(-.115, .978, .056, .118, "#54768E", 0)
        for i in range(7): a = i * 2.4; k.spray((-.115, 1.085, .056), (math.cos(a) * .45, 1.0, math.sin(a) * .38), .125 + .03 * (i % 3), ("oats", "leafy", "lavender")[i % 3], bend=.25, wd=.55, ao=(.6, 1), segs=2)
        k.turned([(.021, 0), (.022, .004), (.008, .010), (.007, .030), (.013, .036), (.013, .042)], BRASS, .010, .978, .058, 16, finish=None); k.turned([(.0085, 0), (.0085, .062), (.006, .066), (0, .064)], "#F2E9D4", .010, 1.018, .058, 12, finish="satin"); k.tube([(.010, 1.080, .058), (.0108, 1.090, .058)], .0010, "#2B2622", 4)
        k.book(.118, .978, .096, .020, .125, .085, 7, lie=True, ry=.10); k.book(.112, .998, .092, .016, .108, .078, 3, lie=True, ry=-.16); k.turned([(.014, 0), (.024, .010), (.030, .026), (.028, .026), (.021, .010), (0, .008)], "#C98F5E", .112, 1.0145, .050, 18)
    k.light(-.05, 1.30, .10, .9, "#FFD9A8", "room")

@piece("sofa", "wohnzimmer", at=(.30, 0, -.74, 0))
def sofa(k):
    B, D = "#52708F", "#46627F"
    for sx in (-1, 1):
        for z in (-.17, .175): k.leg(sx * .43, z, .055, WALNUT, .0165, lean=(sx * .008, .008 if z > 0 else -.008))
    k.softbox(.90, .080, .405, B, 0, .048, -.005, r=.016, puff=.003, n=2, cs=1, hide="-z-y")
    k.softbox(.985, .355, .105, B, 0, .072, -.172, r=.038, puff=.010, n=3, cs=2, hide="-y", shape=lambda x, y, z: (x, y, z - .030 * max(0, y + .05)))
    for s in (-1, 1):   # arms, a little rolled outwards at the top
        k.softbox(.092, .262, .415, B, s * .445, .048, .005, r=.034, puff=.008, n=3, cs=2, hide="-y", shape=lambda x, y, z: (x * (1 + .22 * max(0, y / .131) ** 2) + s * .010 * max(0, y / .131), y, z))
        f = k.outline(.082, .238, .034, 3); k.cord([(s * .445 + a * (1 + .24 * max(0, -b / .119) ** 2) + s * .010 * max(0, -b / .119), .186 - b, .211) for a, b in f], .0042, D, seg=4)
    k.cord([(x, .052, .1985) for x in (-.392, -.2, 0, .2, .392)], .0040, D, closed=False, seg=4)
    for s, dent in ((-1, .55), (1, .9)):
        k.cushion(.396, .092, .345, B, s * .1995, .126, .030, dent=dent)
        k.cushion(.390, .088, .262, tone(B, 1.03), s * .1975, .308, -.066, rx=1.30, crown=.026, dent=.5, n=5)
    k.pillow(.205, .200, "#C99A3F", -.300, .226, .055, t=.105, surf="tweed", ry=.50, rx=-.30)
    k.pillow(.180, .178, "#B4623F", -.150, .228, .085, t=.090, surf="corduroy", ry=.20, rx=-.42, piping="#8E4A2E")
    k.pillow(.245, .150, "#FFFFFF", .235, .228, .070, t=.080, pic="floral", back="#E7DCC4", ry=-.24, rx=-.36, chop=.15)
    k.drape(.20, .50, .435, .43, .02, "#E6DCC6", "wool", ry=math.pi / 2, nx=13, frames=54, stiff=2.2, hem=.0045, fringe=.026, keep=.006)

@piece("buecherregal", "wohnzimmer", at=(-.55, 0, -.87, 0))
def buecherregal(k):
    W, C, zb = .50, "#D2B083", -.118
    for s in (-1, 1):
        k.board(.022, .90, .215, C, s * (W / 2 - .011), .045, -.008, vert=True); k.board(.026, .045, .225, C, s * (W / 2 - .012), 0, -.004)
    with k.at(0, 0, zb):   # back wall of narrow boards
        for i in range(9): w = (W - .044) / 9; k.plaque(-W / 2 + .022 + w * (i + .5), .495, w - .0015, .90, .006, "#B99A70", b=.002, surf="timber", vert=True, wob=0, slim=True)
    k.board(W - .03, .040, .012, C, 0, .004, .092); k.board(W - .040, .016, .212, C, 0, .048, -.010)
    ys = [.262, .448, .628, .800]
    for y in ys: k.board(W - .040, .016, .206, C, 0, y - .016, -.012)
    k.board(W + .012, .012, .228, C, 0, .940, -.004); k.board(W + .040, .020, .244, C, 0, .952, 0, b=.007); k.board(W - .044, .030, .010, C, 0, .910, .092)   # cornice
    with k.at(0, 0, .083):   # two panel doors at the bottom
        for s in (-1, 1): k.panel(s * (W - .044) / 4, .155, (W - .044) / 2, .178, C, .016, surf="timber", knob=BRASS, knobx=-s * .36, knoby=.12, rail=.026)
    x0, x1 = -W / 2 + .026, W / 2 - .026
    y = ys[0]; e = k.books(x0, .075, y, .072, .158, .135, 3)                                     # books, a globe
    with k.at(.158, y, .012):
        k.turned([(.030, 0), (.032, .005), (.020, .010), (.0045, .016), (.0045, .030)], "#6B4630", seg=18, finish="varnish")
        with k.at(0, .078, 0, rz=-.38): k.lathe([(max(1e-6, .047 * math.sin(math.pi * i / 12)), -.047 * math.cos(math.pi * i / 12)) for i in range(13)], "#FFFFFF", 22, pic="globe", cap=False); k.tube([(.053 * math.sin(t), -.053 * math.cos(t), 0) for t in (math.pi * i / 12 for i in range(13))], .0024, BRASS, 5); [k.ball(.0038, BRASS, 0, q * .053, 0, seg=6) for q in (-1, 1)]
    y = ys[1]; k.books(-.075, x1, y, .072, .152, .130, 11, lean=False)                            # a photo, a stack, books
    with k.at(-.155, y, .050, ry=.22, rx=-.10): k.frame(0, .066, .100, .128, "photo3", WALNUT, .010, .011, mat=.008); k.box(.012, .085, .004, WALNUT, 0, .004, -.022, rx=.22, b=0, surf="timber")
    y = ys[2]; k.books(x0, -.035, y, .072, .145, .125, 23); k.book(.090, y, .078, .024, .150, .110, 0, lie=True, ry=.06); k.book(.094, y + .024, .074, .020, .138, .102, 12, lie=True, ry=-.10); k.book(.088, y + .044, .072, .016, .120, .096, 16, lie=True, ry=.18)
    k.turned([(.012, 0), (.022, .008), (.030, .024), (.031, .040), (.029, .040), (.027, .026), (0, .012)], "#E8DFCB", .088, y + .060, .024, 18); k.vase(.186, y, .020, .118, "#7E9A86", 1)
    y = ys[3]; k.books(-.110, .050, y, .070, .100, .110, 31, lean=False)                            # upper shelf: low things
    with k.at(-.165, y, .015): k.box(.095, .070, .130, "#A9824F", 0, 0, 0, b=.006, surf="wicker"); k.box(.101, .014, .136, "#A9824F", 0, .064, 0, b=.005, surf="wicker"); k.box(.030, .012, .006, "#6E4A30", 0, .030, .066, b=.002, surf="leather")
    with k.at(.140, y, .040): k.box(.090, .082, .040, "#6B4630", 0, 0, 0, b=.010, surf="timber", vert=False); k.disc_(.031, BRASS, 0, .042, .0195, 22, t=.004); k.disc_(.027, "#FFFFFF", 0, .042, .021, 22, pic="alarm", t=.003, finish="china"); [k.ball(.006, BRASS, q * .032, -.001, .006, seg=6) for q in (-1, 1)]
    t = .972; s = k.pottery(-.130, t, .015, .052, .078, "#D9CDB6", "painted", finish="china"); k.fernplant(-.130, s, .015, .135, 15, "fern", up=.75); k.trailing(-.105, s + .002, .058, .26, 5, out=(0, 0, 1), width=.075)
    k.book(.150, t, .070, .030, .165, .120, 6, lie=True, ry=-.12); k.book(.146, t + .030, .066, .022, .150, .112, 10, lie=True, ry=.10); k.vase(.150, t + .052, .010, .075, "#B4623F", 2)
