# a look at single points of the shoulder (temporary)
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import clothes_tops as T
from clothes_tops import *
import base, clips
B = base.load(); goal = clips.CLIPS["idle"]["fn"](.1)
S0 = T.settle
for n in ("tee", "scoop", "longsleeve"):
    for st in (1, 0):
        T.settle = S0 if st else (lambda m, B, times=0: m)
        m, kw = PARTS["top:" + n](B, 1); P, Wt = np.array(m.v), np.array(m.w); X = T.posed(B, B.shaped(P, Wt, dict(masc=1, heavy=.9)), Wt, dict(masc=1, heavy=.9), goal); u = {i for f, a in zip(m.f, m.a) if a[0] != "skin" for i in f}
        print("==", n, "settled" if st else "raw")
        for i in sorted(u, key=lambda i: P[i][0]):
            if P[i][0] > .45 and P[i][1] > up(4.45) and P[i][0] < 1.25: print("  ", np.round(P[i], 2), "arm", round(arm_at(P[i])[0], 2), "->", np.round(X[i], 2), {BONES[j]: round(float(w), 2) for j, w in enumerate(Wt[i]) if w > .02}, "off", round(B.near(P[i], SKIN)[2], 3))
