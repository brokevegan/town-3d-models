# Hairstyles, first batch. blender -b --python hair_a.py -- curls bunches ring fade
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from std import *


def curls():
    """Long curls: large round tufts with their own light and shadow; the outline is scalloped from every side. It ends on the shoulders and leaves face and neck free."""
    p = Part("style:longcurly"); V = Clay(); V.add(ell((0, .20, -.24), (1.28, 1.08, 1.06)))
    for s in (1, -1): V.add(ell((s * .92, -.44, -.28), (.42, .66, .54)), .30)
    V.add(ell((0, -.44, -.70), (1.12, .70, .50)), .30)
    # from the side the face is free: beside it the hair ends between ear and eye
    side = Prim(lambda x, y, z: (.40 + .95 * step(.05, .75, y) - z) * .85, (-2.2, -2.2, .1), (2.2, 1.0, 2.2)); V.cut(side, .22)
    hole = Prim(lambda x, y, z: np.maximum(np.where(y > -.05, np.sqrt((x / .84) ** 2 + ((y + .05) / .78) ** 2 + 0 * z) - 1, np.abs(x) / (.84 + .10 * np.clip(-.05 - y, 0, 1)) - 1), .02 - z) * .8, (-1.1, -2.2, -.1), (1.1, .9, 2.2)); V.cut(hole, .12)
    # the opening: a round arch over the forehead
    face = Prim(lambda x, y, z: np.maximum(np.sqrt(np.abs(x / (.79 + .13 * step(-.12, -.42, y))) ** (2 + .9 * step(-.3, .1, y)) + ((y + .20) / np.where(y > -.2, .88, 2.2)) ** 2 + 0 * z) - 1, .02 - z) * .75, (-1.05, -2., -.1), (1., .9, 2.2))
    neck = Prim(lambda x, y, z: np.maximum(np.sqrt((x / .60) ** 2 + (np.minimum(z + .10, 0) / .56) ** 2) - 1, (y + .62) / .6) * .5, (-.75, -2.2, -.80), (.75, -.5, 1.3)); V.cut(neck, .10)
    front = lambda q: q[2] > .10 and abs(q[0]) < (.84 if q[1] < 0 else .84 * math.sqrt(max(0, 1 - (max(q[1], 0) / .82) ** 2)))
    under = lambda q: q[1] < -.95 and abs(q[0]) < .72 and q[2] > -.85
    def tufts(n, k0, k1, sink, c0=A(0, -.05, -.25), turn=0.0):
        r = np.random.default_rng(5); L = []
        for i in range(n):
            q = around(V, c0, i * 2.39996 + turn, math.asin(1 - 2 * (i + .5) / n))
            if under(q) or front(q): continue
            k = r.uniform(k0, k1); L.append((q - V.normal(q) * k * sink, k))
        return L
    L = tufts(66, .33, .42, .14); C = Clay(); C.add(Prim(V, (-1.8, -1.5, -1.6), (1.8, 1.6, 1.2)), 0)
    for c, k in L: C.add(ell(c, (k, k, k)), .015)
    # smaller tufts along the hairline: a scalloped arch over the forehead, and down beside the cheeks
    edge = [(.92 * math.cos(math.radians(a)), -.05 + .88 * math.sin(math.radians(a)), .20 + .04 * (i % 2)) for i, a in enumerate((2, 24, 46, 68, 90, 112, 134, 156, 178))] + [(s * .99, -.24, .20) for s in (1, -1)] + [(s * 1.10, y, .27) for s in (1, -1) for y in (-.56, -.92)]
    for x, y, k in edge: z = float(C.front(np.array([x * 1.10]), np.array([y + .05 * (y > 0)]))[0]); c = A(x, y, min(z, 1.05) - k * .40); C.add(ell(c, (k, k, k)), .03); L.append((c, k))
    calm = lambda P: np.where(((np.abs(P[:, 0]) < .95) & (P[:, 2] > -.02) & (P[:, 2] < .50) & (P[:, 1] < .7)) | ((np.abs(P[:, 0]) < .72) & (P[:, 1] < -.7) & (P[:, 2] > -.9)), 1.0, 0.0)  # the smooth wall behind face and neck
    def paint(L):
        f = clumps(L); return lambda P: f(P) * (1 - calm(P)) + .72 * calm(P)
    rim = lambda P: step(.16, .04, np.abs(np.sqrt((P[:, 0] / .80) ** 2 + ((P[:, 1] + .20) / np.where(P[:, 1] > -.2, .85, 2.2)) ** 2) - 1)) * (P[:, 2] > .30) * .85
    v = Vox((-2.0, -1.7, -1.8), (2.0, 1.9, 1.40), .030).clay(C); v.cut(skull(-.06), .02); v.cut(face, .05); v.cut(neck, .10); v.smooth(1); v1 = v; p.form(v, "hair", (2900, 900, 0), relax=2, dirt=.25, tone=paint(L), keep=rim)
    # far away: fewer, larger tufts, so that the outline stays scalloped with few triangles
    B = Clay(); B.add(Prim(V, (-1.8, -1.5, -1.6), (1.8, 1.6, 1.2)), 0); K = tufts(22, .54, .60, .36, turn=.5)
    for c, k in K: B.add(ell(c, (k, k, k)), .06)
    v = Vox((-2.1, -1.8, -1.85), (2.1, 1.95, 1.40), .05).clay(B); v.cut(skull(-.06), .02); v.cut(hole, .10); v.cut(neck, .10); v.smooth(1); p.form(v, "hair", (0, 0, 330), relax=2, dirt=.2, tone=paint(K))
    # a thin drawn curl on every second tuft, along its lit edge
    r = np.random.default_rng(3); S = []
    for i, (c, k) in enumerate(L):
        n = V.normal(c); n = n / (np.linalg.norm(n) + 1e-9)
        if i % 2 and c[2] < .2 or c[2] < -.5 and i % 3: continue
        t = r.uniform(-25, 25); a = C.pull(c + n * k + A(0, k * .12, 0), 0); S.append(cee(a, C.normal(a), k * r.uniform(.34, .46), *((60 + t, 250 + t) if c[0] < .1 else (120 + t, -70 + t))))
    S = [x for x in S if np.abs(v1.sample(v1.d, C.pull(x, 0))).max() < .05]  # (none where the opening has been cut)
    p.ribbons(C, S, .026, "light", off=.010, seg=7); p.ribbons(C, S[::2], .040, "light", off=.03, seg=4, levels=(2,)); p.meta = dict(ears=1); p.save(); print("tufts:", len(L), "curls drawn:", len(S))


if __name__ == "__main__":
    t = __import__("time").time()
    for a in sys.argv[sys.argv.index("--") + 1:]: globals()[a](); print(a, round(__import__("time").time() - t), "s")
