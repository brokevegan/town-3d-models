# a look at single points of the shoulder (temporary)
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import clothes_tops as T
from clothes_tops import *
import base, clips
from mathutils.bvhtree import BVHTree
B = base.load(); goal = clips.CLIPS["idle"]["fn"](.1); mix = dict(fem=1)
print("faces of the body", len(B.F), {z: sum(1 for k in T.app_zone(B) if k == z) for z in ("collar", "chest", "uparmA", "neck")})
SP = B.shaped(B.V, B.W, mix); SX = T.posed(B, SP, B.W, mix, goal); t1 = BVHTree.FromPolygons([Vector(p) for p in SP], [list(f) for f in B.F]); t2 = BVHTree.FromPolygons([Vector(p) for p in SX], [list(f) for f in B.F])
def dist(t, p): q, n, i, d = t.find_nearest(Vector(p)); return round(d if np.dot(np.array(p) - np.array(q), np.array(n)) > 0 else -d, 3)
for n in ("tank", "sundress"):
    m, kw = PARTS["top:" + n](B, 0); P, Wt = np.array(m.v), np.array(m.w); Q = B.shaped(P, Wt, mix); X = T.posed(B, Q, Wt, mix, goal); u = {i for f, a in zip(m.f, m.a) if a[0] != "skin" for i in f}
    print("==", n)
    for i in sorted(u, key=lambda i: (round(P[i][0], 1), P[i][2])):
        if (P[i][0] > .37 if n == "tank" else P[i][0] > .24) and P[i][1] > up(4.68) : print("  ", np.round(P[i], 2), "off", dist(B.tree(SKIN)[0], P[i]), "shaped", dist(t1, Q[i]), "posed", dist(t2, X[i]), {BONES[j]: round(float(w), 2) for j, w in enumerate(Wt[i]) if w > .02}, {BONES[j]: round(float(w), 2) for j, w in enumerate(B.weights(P[i], SKIN)) if w > .02})
