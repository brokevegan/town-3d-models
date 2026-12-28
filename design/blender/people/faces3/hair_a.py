# Hairstyles, first batch. blender -b --python hair_a.py -- curls bunches ring fade
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from std import *


def curls():
    """Long curls: a wide round cloud, open in front, drawn curls on it."""
    p = Part("style:longcurly"); V = Clay(); V.add(ell((0, .20, -.24), (1.42, 1.24, 1.22)))
    for s in (1, -1): V.add(ell((s * .98, -.52, -.28), (.50, .80, .62)), .30)
    V.add(ell((0, -.50, -.72), (1.25, .84, .62)), .30)
    # the opening: wide at the cheeks, a soft arch over the forehead
    hole = Prim(lambda x, y, z: np.maximum(np.where(y > -.05, np.sqrt((x / .84) ** 2 + ((y + .05) / .76) ** 2 + 0 * z) - 1, np.abs(x) / (.84 + .10 * np.clip(-.05 - y, 0, 1)) - 1), .02 - z) * .8, (-1.1, -2.2, -.1), (1.1, .9, 2.2)); V.cut(hole, .12)
    r = np.random.default_rng(5); c0 = A(0, -.05, -.25); C = Clay(); C.add(Prim(V, (-1.8, -1.5, -1.6), (1.8, 1.6, 1.2)), 0); spots = []; n = 104
    for i in range(n):
        z = 1 - 2 * (i + .5) / n; q = around(V, c0, i * 2.39996, math.asin(z)); inside = q[2] > .10 and abs(q[0]) < (.80 if q[1] < 0 else .80 * math.sqrt(max(0, 1 - (max(q[1], 0) / .80) ** 2)))
        if q[1] < -1.18 and q[2] > -.2 and abs(q[0]) < .55 or inside: continue
        k = r.uniform(.26, .36); C.add(ell(q - V.normal(q) * k * .42, (k, k, k)), .045); spots.append(q)
    v = Vox((-2.0, -1.65, -1.75), (2.0, 1.85, 1.35), .030).clay(C); v.cut(skull(-.06), .02); v.cut(hole, .06); p.form(v, "hair", (4600, 1150, 0), relax=2, dirt=.5)
    # far away: fewer and larger curls, so that the outline stays round and bumpy
    B = Clay(); B.add(Prim(V, (-1.8, -1.5, -1.6), (1.8, 1.6, 1.2)), 0); n = 30
    for i in range(n):
        q = around(V, c0, i * 2.39996, math.asin(1 - 2 * (i + .5) / n))
        if q[1] < -1.18 and q[2] > -.2 and abs(q[0]) < .55 or q[2] > .10 and abs(q[0]) < .80 and q[1] < .75: continue
        B.add(ell(q - V.normal(q) * .22, (.52, .52, .52)), .05)
    v = Vox((-2.1, -1.8, -1.85), (2.1, 1.95, 1.35), .05).clay(B); v.cut(skull(-.06), .02); v.cut(hole, .06); p.form(v, "hair", (0, 0, 420), relax=2, dirt=.7)
    L, last = [], []
    for q in sorted(spots, key=lambda q: -q[2]):
        if q[2] > -.05 and abs(q[0]) < 1.12 and q[1] < .62: continue  # none on the edge beside the face: seen from the front it would stick out
        if any(np.linalg.norm(q - o) < .50 for o in last): continue
        last.append(q); a = C.pull(q, 0); L.append(cee(a, C.normal(a), r.uniform(.12, .20), *((50, 290) if q[0] < 0 else (130, -110))))
    p.ribbons(C, L, .034, "light", off=.010, seg=8); p.ribbons(C, L[::2], .045, "light", off=.03, seg=4, levels=(2,)); p.meta = dict(ears=1); p.save(); print("curls drawn:", len(L))


if __name__ == "__main__":
    t = __import__("time").time()
    for a in sys.argv[sys.argv.index("--") + 1:]: globals()[a](); print(a, round(__import__("time").time() - t), "s")
