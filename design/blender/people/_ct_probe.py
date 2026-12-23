# a look at single points of the shoulder (temporary)
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import clothes_tops as T
from clothes_tops import *
import base, clips
B = base.load(); goal = clips.CLIPS["idle"]["fn"](.1); mix = dict(masc=1, heavy=.9)
for n in ("tee", "longsleeve"):
    m, kw = PARTS["top:" + n](B, 1); P, Wt = np.array(m.v), np.array(m.w); X = T.posed(B, B.shaped(P, Wt, mix), Wt, mix, goal); nr = lambda V, f: np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])
    print("==", n, "neck", len(rims(m).get("neck", ())))
    I = sorted({i for f, a in zip(m.f, m.a) if a[0] != "skin" for i in f if P[i][0] > .30 and P[i][1] > up(4.55) and P[i][0] < 1.1})
    for i in I: print("  ", i, np.round(P[i], 2), "->", np.round(X[i], 2), "arm", round(float(Wt[i][BONES.index("armL")]), 2))
    for f, a in zip(m.f, m.a):
        if a[0] != "skin" and all(i in I for i in f): b, c = nr(P, f), nr(X, f); print("   face", f, a[2], "up", np.round(b / (np.linalg.norm(b) + 1e-9), 1), "->", np.round(c / (np.linalg.norm(c) + 1e-9), 1), "area", round(np.linalg.norm(b) / 2, 4))
