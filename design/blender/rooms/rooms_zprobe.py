from rkit import *
import math, traceback
def tryit(name, f):
    try: f(); print("   ok      ", name)
    except Exception as e: print("   FAILS   ", name, type(e).__name__, str(e)[:120])
@piece("probe3", "garten", at=(0, 0, 0, 0))
def p3(k):
    def back(f):
        with k.on("+z", -1): f()
    T_ = tryit
    T_("wallface holes", lambda: back(lambda: k.wallface(-1.2, 1.2, [(-.6, .76, .30, .34)], y1=1.2)))
    T_("window", lambda: back(lambda: k.window(-.6, .76, .30, .34, view="white")))
    T_("win", lambda: back(lambda: k.win(.85, .76, .30, .34, shutters="#6F8F7A", trim="#E9E0CC")))
    T_("door", lambda: back(lambda: k.door(.12, 0, .36, .84, "#556B5F", glass=True, lamp=False, number=None)))
    T_("timber", lambda: back(lambda: [k.timber((x, 0), (x, 1.2)) for x in (-1.1, -.25, .48, 1.17)]))
    T_("flowerbox", lambda: back(lambda: k.flowerbox(.85, .56, .32)))
    T_("slope", lambda: k.slope((-1.3, 1.18, -.72), (1.3, 1.18, -.72), (1.3, 1.36, -1.05), (-1.3, 1.36, -1.05), "#A9573B"))
    T_("gutter", lambda: k.gutter(-1.3, 1.3, 1.16, -.70))
    T_("patch paving", lambda: k.patch([(-.16, -.3), (1.18, -.3), (1.18, -1), (-.16, -1)], "paving"))
    T_("grass box", lambda: k.box(2.4, .06, 2.0, "#FFFFFF", 0, -.06, 0, surf="grass", b=.01))
    T_("tufts", lambda: k.tufts([(-.9 + i * .3, .9) for i in range(5)]))
    T_("bench", lambda: k.bench(-.42, -.80, w=.54))
    T_("plant", lambda: [k.plant(n, -1 + i * .16, 0, .5, .16, .18) for i, n in enumerate(("tulip", "lavender", "leafy", "grass0"))])
    T_("pot", lambda: k.pot(-.3, .5))
    T_("spray", lambda: k.spray((.3, 0, .5), (0, 1, .2), .2, "lavender"))
    T_("planks box", lambda: k.box(.5, .14, .56, "#A87B4E", .85, 0, .58, surf="planks", b=.006))
    T_("soil", lambda: k.box(.44, .02, .5, "#FFFFFF", .85, .13, .58, surf="soil", b=0))
    T_("bark trunk", lambda: k.tube(curve([(-.92, 0, .22), (-.90, .35, .20), (-.93, .7, .24)]), [.07, .05, .045] + [.045] * 10, "#FFFFFF", 10, "bark"))
    T_("lantern", lambda: back(lambda: k.walllamp(.40, .72)))
    T_("cloth", lambda: k.softbox(.3, .05, .3, "#C99A3F", .3, .3, .1, surf="linen", r=.02))
    T_("wicker", lambda: k.box(.12, .1, .12, "#B98E5C", .0, .0, .2, surf="wicker"))
    T_("rock", lambda: k.rock(-.2, 0, .8, .14, .08, .1))
    T_("iron ball", lambda: k.ball(.12, IRON, .3, .3, -.2))
    T_("trailing", lambda: k.trailing(.6, .5, .3))
