# Straight hair and hair under hats. blender -b --python hair_b.py -- pigtails ring fade clips
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from std import *


def combed(P, n=11, deep=.16, to=.5):
    """Soft light and dark from the crown down, as locks lie beside each other."""
    a = angle(P[:, 0], P[:, 2]); w = np.sin(a * n + 1.3 * np.sin(a * 3)) * .5 + .5; return 1 - deep * w * step(1.12, to, P[:, 1])


def strokes(C, degs, y0, y1, lean=.0, off=0.0, r=None):
    """Brush lines from the crown downwards: for every direction the points of one stroke."""
    out = []
    for i, d in enumerate(degs):
        a, b = y0 + (r.uniform(-.06, .06) if r else 0), y1 + (r.uniform(-.14, .14) if r else 0); out.append(np.array([C.pull(onskull(d * lerp(.72, 1, t) + lean * t, lerp(a, b, t), .1), off) for t in np.linspace(0, 1, 6)]))
    return out


def pigtails():
    """A child's hair: a smooth round cap with a fringe, two bunches with ties, a sprout on the crown."""
    p = Part("style:pigtails"); r = np.random.default_rng(4)
    line = [(0, .42), (52, .40), (64, .16), (74, -.02), (84, .06), (96, .02), (112, -.16), (140, -.46), (180, -.52)]
    C = Clay(); C.add(shell(.115, line, k=.05))
    for i, d in enumerate((-56, -38, -20, -3, 14, 31, 48)):  # the fringe: broad locks beside each other, each with its own tip
        y = .43 + .02 * (i % 2); q = onskull(d, y, .07); e = onskull(d + 5, .22 + .04 * ((i * 2) % 3), .10); C.add(tube(curve([onskull(d - 4, .80, .05), q, e], 7), [.10, .155, .025], flat=.55, nrm=q / np.linalg.norm(q)), .035)
    for s in (1, -1):  # beside the ears a small lock
        C.add(tube(curve([onskull(s * 68, .35, .05), onskull(s * 73, .06, .07), onskull(s * 70, -.16, .08)], 6), [.13, .09, .02], flat=.6), .05)
    for d in range(118, 243, 21): C.add(tube(curve([onskull(d, .1, .05), onskull(d, -.30, .08), onskull(d + 4, -.62, .10)], 6), [.20, .17, .03], flat=.6), .05)  # nape
    v = Vox((-1.4, -1.0, -1.4), (1.4, 1.5, 1.35), .026).clay(C); v.cut(skull(-.05), .02); v.smooth(1); near = lambda P: step(.62, .50, P[:, 1]) * (P[:, 2] > -.1) * .55
    p.form(v, "hair", (1250, 420, 150), relax=2, dirt=.35, tone=lambda P: combed(P, 13, .14), keep=near)
    B = Clay(); ball = []
    for s in (1, -1):
        for j, (dx, dy, dz, tx, ty) in enumerate(((.10, .10, .04, .06, -.60), (.28, .10, .12, .22, -.70), (.44, .02, .02, .42, -.64), (.32, .06, -.14, .32, -.78), (.14, .06, -.12, .12, -.66))):
            B.add(tube(curve([(s * 1.02, .22, -.14), (s * (1.08 + dx), .30 + dy, -.14 + dz), (s * (1.16 + dx * 1.15), -.10, -.14 + dz * 1.4), (s * (1.06 + tx), ty, -.12 + dz)], 9), [.09, .20, .21, .015]), .05)
    v = Vox((-2.0, -1.1, -.75), (2.0, .9, .5), .028).clay(B); v.smooth(1); p.form(v, "hair", (760, 300, 110), relax=2, dirt=.45, tone=lambda P: lerp(.74, 1.08, step(-.75, .35, P[:, 1])) * (1 - .16 * (np.sin((np.abs(P[:, 0]) - 1.1) * 17 + P[:, 2] * 9) * .5 + .5)))
    T = Clay()
    for s in (1, -1): T.add(ell((s * 1.05, .24, -.14), (.085, .15, .15), rot(0, 0, s * 12)))
    v = Vox((-1.3, 0, -.4), (1.3, .5, .15), .025).clay(T); p.form(v, "acc", (150, 60, 0), relax=1, dirt=0)
    S = Clay()
    for i, (x, z, h) in enumerate(((-.17, .02, 1.42), (.02, .06, 1.56), (.19, -.02, 1.44), (.04, -.14, 1.40))): S.add(tube(curve([(.03, 1.04, 0), (.03 + x * .45, 1.22, z * .6), (.03 + x * 1.25, h, z * 1.6)], 6), [.075, .075, .008]), .02)
    v = Vox((-.5, .95, -.5), (.6, 1.65, .4), .02).clay(S); p.form(v, "hair", (170, 70, 28), relax=1, dirt=.2, tone=lambda P: lerp(.7, 1.05, step(1.05, 1.4, P[:, 1])))
    p.ribbons(C, strokes(C, (-60, -47, -29, -14, 5, 22, 40, 57), .98, .52, r=r) + strokes(C, (-150, -125, 128, 155, 180), .95, .0, r=r), .017, "light", off=.008, seg=5, wide_at=(.2, 1, .8, .1))
    p.ribbons(B, [np.array([(s * (1.12 + d * .5), .34, .06), (s * (1.20 + d), .02, .08), (s * (1.16 + d), -.36, .06)]) for s in (1, -1) for d in (.0, .18, .34)], .018, "light", off=.008, seg=5, wide_at=(.2, 1, .8, .1)); p.meta = dict(); p.save()


def ring():
    """An old man's hair: a thick ring from temple to temple, round tufts above and behind the ears; bald above (usually a cap sits there)."""
    p = Part("style:ring"); C = Clay(); band = [(0, 3), (57, 3), (60, .10), (72, -.02), (82, -.02), (92, .04), (104, -.34), (122, -.56), (180, -.62)]
    C.add(shell(.13, band, k=.06)); C.cut(Prim(lambda x, y, z: (.56 - y) * .9, (-2, .4, -2), (2, 2, 2)), .10); L = []
    for s in (1, -1):
        for d, y, k in ((64, .34, .21), (66, .10, .17), (82, .38, .23), (92, .14, .19), (104, -.10, .25), (108, .28, .25), (124, -.36, .26), (128, .08, .27), (148, -.42, .27), (152, .10, .27), (172, -.44, .26)): q = onskull(s * d, y, .03); C.add(ell(q, (k, k * 1.15, k)), .05); L.append((q, k * 1.1))
    v = Vox((-1.5, -1.1, -1.5), (1.5, .9, .9), .028).clay(C); v.cut(skull(-.05), .02); v.smooth(1); f = clumps(L, dark=.78, light=1.06, seam=.82)
    p.form(v, "hair", (1150, 420, 150), relax=2, dirt=.3, tone=lambda P: f(P) * combed(P, 16, .10, -.6)); r = np.random.default_rng(2)
    p.ribbons(C, [np.array([C.pull(onskull(s * (d + 3 * t), lerp(y0, y1, t), .15), 0) for t in np.linspace(0, 1, 5)]) for s in (1, -1) for d, y0, y1 in ((68, .40, .02), (80, .42, .08), (98, .40, -.18), (114, .36, -.44), (134, .34, -.48), (158, .32, -.5))], .016, "light", off=.008, seg=5, wide_at=(.2, 1, .8, .1)); p.save()


def fade():
    """Very short hair with a clean edge: dense on top, thin at the sides, so that the skin is seen through it."""
    p = Part("style:fade"); C = Clay(); line = [(0, .62), (46, .60), (56, .50), (62, .06), (74, .02), (80, .16), (96, .14), (104, -.20), (130, -.42), (180, -.48)]
    C.add(shell(.045, line, k=.02)); C.add(Prim(lambda x, y, z: smax(skull(.10)(x, y, z), (.66 - y) * .8, .10), (-1.4, .5, -1.4), (1.4, 1.4, 1.4)), .08)
    v = Vox((-1.3, -.8, -1.4), (1.3, 1.4, 1.3), .024).clay(C); v.cut(skull(-.04), .01); v.smooth(1); a, b = SLOTS.index("hair"), SLOTS.index("thin")
    p.form(v, lambda P: np.where((P[:, 1] < .02) & (np.abs(angle(P[:, 0], P[:, 2])) > 1.7) | (P[:, 1] < .22) & (np.abs(angle(P[:, 0], P[:, 2])) < 1.5), b, a), (950, 330, 120), relax=1, dirt=.1, keep=lambda P: step(.75, .5, P[:, 1]) * .5); p.save()


def clips():
    """Two slides above the left temple."""
    p = Part("hairAcc:clips"); S = Clay(); S.add(skull(.15)); V = Clay(); L = []
    for i in (0, 1): a, b = onskull(-50 + i * 15, .60 + i * .10, .16), onskull(-22 + i * 14, .74 + i * .10, .16); q = S.pull(curve([a, (a + b) / 2, b], 7), .0); V.add(tube(q, [.030, .042, .030]), 0); L.append(q)
    v = Vox((-1.2, .4, 0), (.4, 1.3, 1.3), .018).clay(V); p.form(v, "acc", (150, 60, 24), relax=1, dirt=0); p.save()


if __name__ == "__main__":
    t = __import__("time").time()
    for a in sys.argv[sys.argv.index("--") + 1:]: globals()[a](); print(a, round(__import__("time").time() - t), "s")
