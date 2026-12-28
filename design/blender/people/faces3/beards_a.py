# Beards, first batch. blender -b --python beards_a.py -- full
# The colour comes from the drawing (painted into the picture of the face), here only the body is made: slot "hair", tone = light and dark of the tufts.
# Round the mouth (y about -.72) the surface must be smooth and lie close to the head: the living mouth is drawn on it.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from std import *


def body(top, low, thick):
    """The even mass of a beard: top = [(degrees from the nose, upper edge)], low = how far below the chin, thick = how far it stands out."""
    a, h = np.radians([q[0] for q in top]), [q[1] for q in top]; S = skull(.012); C = Clay()  # (at its upper edge it lies on the skin like paint, below it stands out)
    C.add(Prim(lambda x, y, z: smax(S(x, y, z) - thick * lerp(1, 1.15, step(40, 60, np.abs(angle(x, z - .10)) * 57.3)) * step(.10, -.14, y - np.interp(np.abs(angle(x, z - .10)), a, h)), np.maximum(y - .10 - np.interp(np.abs(angle(x, z - .10)), a, h), -1.06 - y) * .8, .03), (-1.4, -1.3, -1.2), (1.4, .60, 1.4))); C.add(ell((0, -.98, .36), (.62, .10 + low, .48)), .22); return C


def full():
    """A round full beard with curly tufts, from ear to ear."""
    p = Part("beard:full"); top = [(0, -.50), (30, -.50), (46, -.42), (58, -.20), (65, .06), (70, .34), (78, .38), (81, .10), (83, -.46), (94, -.72), (100, -3), (180, -3)]; B = body(top, .14, .07); r = np.random.default_rng(6); L = []; C = Clay(); C.add(Prim(B, (-1.5, -1.6, -1.2), (1.5, .6, 1.5)), 0)
    mouth = lambda q: abs(q[0]) < .38 and -.98 < q[1] < -.44 and q[2] > .3
    for i in range(120):
        q = around(B, A(0, -.62, .28), i * 2.39996, math.asin(1 - 2 * (i + .5) / 120)); d = abs(math.degrees(math.atan2(q[0], q[2] - .10)))
        if q[1] > np.interp(d, [t[0] for t in top], [t[1] for t in top]) - .12 or d > (76 if q[1] > -.45 else 92) or mouth(q) or q[2] < -.25 or q[1] < -.9 and q[2] < .15: continue
        k = r.uniform(.15, .20) * (1.12 if q[1] < -.7 else .92) * lerp(1, .50, step(-.60, .0, q[1])); c = q - B.normal(q) * k * lerp(.34, .70, step(-.60, .0, q[1]))  # (towards the ear thinner and flatter: it runs into the hair)
        C.add(ell(c, (k, k, k)), .02); L.append((c, k))
    v = Vox((-1.5, -1.6, -.6), (1.5, .62, 1.5), .024).clay(C); v.cut(skull(-.05), .02); v.cut(Prim(lambda x, y, z: z + .30, (-2, -2, -2), (2, 1, 0)), .04); v.smooth(1); f = clumps(L, dark=.66, light=1.08, seam=.70); calm = lambda P: step(.52, .36, np.abs(P[:, 0])) * step(-.36, -.46, P[:, 1]) * step(-1.06, -.94, P[:, 1]) * step(.2, .4, P[:, 2])
    p.form(v, "hair", (1300, 400, 130), relax=2, dirt=.2, tone=lambda P: f(P) * (1 - calm(P)) + .98 * calm(P), keep=lambda P: step(.25, .5, calm(P)) * .3); p.save(); print("tufts:", len(L))


if __name__ == "__main__":
    t = __import__("time").time()
    for a in sys.argv[sys.argv.index("--") + 1:]: globals()[a](); print(a, round(__import__("time").time() - t), "s")
