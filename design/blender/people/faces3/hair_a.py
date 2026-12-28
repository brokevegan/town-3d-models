# Hairstyles, first batch. blender -b --python hair_a.py -- curls bunches ring fade
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from std import *


def curls():
    """Long curls: a wide round cloud, open in front, clear round tufts, drawn curls on it. It ends on the shoulders and leaves the neck free."""
    p = Part("style:longcurly"); V = Clay(); V.add(ell((0, .20, -.24), (1.42, 1.22, 1.20)))
    for s in (1, -1): V.add(ell((s * .98, -.46, -.28), (.48, .74, .60)), .30)
    V.add(ell((0, -.46, -.72), (1.25, .78, .60)), .30)
    # the opening: wide at the cheeks, a soft arch over the forehead
    hole = Prim(lambda x, y, z: np.maximum(np.where(y > -.05, np.sqrt((x / .84) ** 2 + ((y + .05) / .76) ** 2 + 0 * z) - 1, np.abs(x) / (.84 + .10 * np.clip(-.05 - y, 0, 1)) - 1), .02 - z) * .8, (-1.1, -2.2, -.1), (1.1, .9, 2.2)); V.cut(hole, .12)
    # room for the neck: from under the jaw down, open to the front, a smooth wall behind it
    neck = Prim(lambda x, y, z: np.maximum(np.sqrt((x / .60) ** 2 + (np.minimum(z + .10, 0) / .56) ** 2) - 1, (y + .62) / .6) * .5, (-.75, -2.2, -.80), (.75, -.5, 1.3)); V.cut(neck, .10)
    r = np.random.default_rng(5); c0 = A(0, -.05, -.25); C = Clay(); C.add(Prim(V, (-1.8, -1.5, -1.6), (1.8, 1.6, 1.2)), 0); spots = []; n = 92
    front = lambda q: q[2] > .10 and abs(q[0]) < (.84 if q[1] < 0 else .84 * math.sqrt(max(0, 1 - (max(q[1], 0) / .82) ** 2)))
    under = lambda q: q[1] < -.95 and abs(q[0]) < .72 and q[2] > -.85
    for i in range(n):
        q = around(V, c0, i * 2.39996, math.asin(1 - 2 * (i + .5) / n))
        if under(q) or front(q): continue
        k = r.uniform(.29, .38); C.add(ell(q - V.normal(q) * k * .40, (k, k, k)), .05); spots.append(q)
    # beside the face and round the neck the wall is smooth: no crevices, no dark there
    def calm(P): x, y, z = P.T; return np.where(((np.abs(x) < 1.0) & (z > -.02) & (y < .8)) | ((np.abs(x) < .72) & (y < -.7)), 1.0, 0.0)
    def form(v, tris, dirt):
        a = len(p.lv[1]), len(p.lv[2]), len(p.lv[3]); p.form(v, "hair", tris, relax=3, dirt=dirt)
        for q, k in zip((1, 2, 3), a):
            for e in p.lv[q][k:]: w = calm(e["P"]); e["A"] = np.maximum(e["A"], .62) * (1 - w) + .86 * w
    v = Vox((-2.0, -1.65, -1.75), (2.0, 1.85, 1.35), .030).clay(C); v.cut(skull(-.06), .02); v.cut(hole, .10); v.cut(neck, .10); v.smooth(2); form(v, (4300, 1050, 0), .40)
    # far away: few large tufts, so that the outline stays round and bumpy with few triangles
    B = Clay(); B.add(Prim(V, (-1.8, -1.5, -1.6), (1.8, 1.6, 1.2)), 0); n = 22
    for i in range(n):
        q = around(V, c0, i * 2.39996 + .5, math.asin(1 - 2 * (i + .5) / n))
        if under(q) or q[2] > .10 and abs(q[0]) < .80 and q[1] < .75: continue
        B.add(ell(q - V.normal(q) * .34, (.60, .60, .60)), .12)
    v = Vox((-2.1, -1.8, -1.85), (2.1, 1.95, 1.35), .05).clay(B); v.cut(skull(-.06), .02); v.cut(hole, .10); v.cut(neck, .10); v.smooth(2); form(v, (0, 0, 460), .40)
    L, last = [], []
    for q in sorted(spots, key=lambda q: -q[2]):
        if q[2] > -.05 and abs(q[0]) < 1.12 and q[1] < .62: continue  # none on the edge beside the face: seen from the front it would stick out
        if any(np.linalg.norm(q - o) < .46 for o in last): continue
        last.append(q); a = C.pull(q, 0); L.append(cee(a, C.normal(a), r.uniform(.11, .18), *((50, 290) if q[0] < 0 else (130, -110))))
    p.ribbons(C, L, .032, "light", off=.012, seg=8); p.ribbons(C, L[::2], .045, "light", off=.03, seg=4, levels=(2,)); p.meta = dict(ears=1); p.save(); print("curls drawn:", len(L))


if __name__ == "__main__":
    t = __import__("time").time()
    for a in sys.argv[sys.argv.index("--") + 1:]: globals()[a](); print(a, round(__import__("time").time() - t), "s")
