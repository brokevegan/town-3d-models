from rkit import *
import math
@piece("probe1", "wohnzimmer", at=(0, 0, 0, 0))
def p1(k):
    for i, kd in enumerate(("taper", "square", "turned", "sabre", "bun")): k.leg(-1.0 + i * .12, .8, .22 if kd != "bun" else .05, OAK, .018, kd, lean=(.02, .02) if kd in ("sabre", "square") else (0, 0))
    with k.at(-.3, 0, -.5):
        k.board(.5, .02, .3, WALNUT, 0, .30, 0)
        for i, kd in enumerate(("frame", "slab", "raised", "glass", "slats")): k.panel(-.8 + i * .26, .15, .24, .28, ("#8FA58C", OAK, "#E9E2D2", OAK, "#DAD2C0")[i], kind=kd, surf=("painted", "timber", "painted", "timber", "painted")[i], z=.152, knob=(BRASS, ("bar", STEEL), ("cup", BRASS), BRASS, IRON)[i])
    k.board(.9, .02, .4, OAK, .5, .30, .3); y = .32
    for i in range(3): k.vase(.15 + i * .12, y, .2, .12, ("#5C7F95", "#C9A46A", "#8A4E3A")[i], i)
    k.mug(.5, y, .25); k.glassware([(.014, 0), (.017, .002), (.019, .055)], .6, y, .25); k.glassware([(.014, 0), (.017, .002), (.019, .055)], .66, y, .28, "#8FC0A8")
    k.pillow(.18, .18, "#FFFFFF", .8, y, .2, pic="karo", repeat=3, rx=-.3, tassel="#C99A3F"); k.pillow(.16, .16, "#FFFFFF", .95, y, .3, pic="stripes", rx=-1.2, repeat=2)
    k.leg(.8, -.4, .06, BRASS, .07, "bun"); k.tube([(.8, .05, -.4), (.8, .55, -.4)], .006, BRASS); k.shade(.8, .5, -.4, .10, .075, .13); k.ball(.02, "#FFE9C8", .8, .56, -.4); k.light(.8, .56, -.4, .8)
    s = k.pottery(-.9, 0, .3, .07, .12); k.rubberplant(-.9, s, .3, .42); s = k.pottery(-.5, 0, .5, .06, .10, "#D9CDB6", "painted", finish="china"); k.fernplant(-.5, s, .5, .16, name="leafy")
    k.upholster([(-.4, 0), (.4, 0), *[(.4 * math.cos(t), .32 + .12 * math.sin(t)) for t in (math.pi * i / 10 for i in range(11))]], .06, "#8C7A9A", .4, .0, -.8, surf="corduroy", piping=True)
    for i in range(7): t = .25 + i * .09; p = (-.1 + math.sin(t) * .01, 0, .7)
    for i in range(8): k.leafblade((-.1, .0, .75), (math.sin(i * .8) * .25, 1, math.cos(i * .8) * .25), .28 + .03 * (i % 3), .03, "#5E7F52", bend=.1, fold=.35, shape=2)
    k.book(.45, y, .45, .02, .12, .09, 3, lie=True, cover=1); k.book(.62, y, .45, .02, .14, .1, 5, cover=2)
    k.ring(.3, .322, .45, .03, .004, COPPER)
@piece("probe2", "bad", at=(0, 0, 0, 0))
def p2(k):
    with k.on("+z", -1): k.tiles(-1.2, 1.2, 0, .6, border="#7FB9CE"); k.frame(.5, .9, .3, .36, "painting", BRASS, mat=.02, surf="metal"); k.pic(-.5, .8, .3, .3, "patchwork", .002); k.disc_(.10, "#FFFFFF", 0, .95, .01, 28, pic="clock"); k.frame(-.9, .95, .2, .3, "white", OAK, finish=None)
    with k.having(finish="mirror"):
        with k.on("+z", -1): k.pic(-.9, .82, .15, .25, "white", .009)
    k.board(.5, .02, .4, OAK, -.5, .3, 0); k.drape(.7, .62, -.5, .36, 0, "#EDE4D0", "jersey", nx=24, stiff=.5, pic="karo", repeat=4); k.softbox(.4, .2, .3, "#E9E2D6", .5, 0, .2, r=.05, puff=.02, surf="jersey"); k.drape(.5, .45, .5, .26, .2, "#7F94A6", "tweed", nx=18, fringe=.03)
    k.turned([(.10, 0), (.12, .01), (.17, .09), (.18, .10), (.17, .10), (.15, .05), (0, .02)], "#F4F1EA", .1, 0, .7, 30); k.softbox(.1, .1, .1, "#C98A5A", -1, 0, .7, r=.02, surf="leather"); k.box(.2, .02, .2, "#CFC7B8", -.7, 0, .7, surf="stone"); k.box(.2, .1, .2, "#C9A878", -.3, 0, .8, surf="wicker"); k.softbox(.2, .05, .2, "#D7E3E8", .5, 0, .8, r=.02, surf="pile"); k.trailing(.8, .5, .8); k.box(.04, .5, .04, CHROME, .8, 0, .75)
