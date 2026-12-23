# Hats and glasses, all of them (ids: PARTS2.hat and PARTS2.glasses in js/cast2/parts.js).
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from headgear import *

def probe(B):
    """Prints the measures of the head, the ear, the neck and the foot that hats, glasses and shoes are designed with."""
    r = lambda p: "(" + " ".join(f"{x:.3f}" for x in p) + ")"
    for k, v in B.mark.items(): print(k, r(v))
    for y in (1, .95, .9, .85, .8, .75, .7, .65, .6, .55, .5, .45, .4, .35, .3, .25, .2, .1, 0): print(f"y {y:.2f}", " ".join(f"{t:.2f}:{r(B.on_head(t, y))}" for t in (0, .4, .8, 1.2, 1.57, 2, 2.5, pi)))
    ears = sorted({i for f, g in zip(B.F, B.reg) if g == "ear" for i in f}); E = B.V[ears]; E = E[E[:, 0] > 0]; print("ear box", r(E.min(axis=0)), r(E.max(axis=0)))
    for y in np.arange(5.2, 5.85, .04): e = E[abs(E[:, 1] - y) < .02]; print("ear at", round(y, 2), (f"x {e[:, 0].min():.3f}..{e[:, 0].max():.3f} z {e[:, 2].min():.3f}..{e[:, 2].max():.3f}" if len(e) else "-"))
    for i in E[np.argsort(-E[:, 1])][:12]: print("  ear top", r(i), [round(float(x), 3) for x in B.where(i)])
    for t in (0, .5, 1, 1.57, 2.2, pi): print("neck", round(t, 2), " ".join(r(B.neck(t, h)) for h in (-.1, 0, .1, .2)))
    ft = [i for f, z in zip(B.F, B.zone) if z == "foot" for i in f if B.V[i][0] > 0]; F_ = B.V[sorted(set(ft))]; print("foot", r(F_.min(axis=0)), r(F_.max(axis=0)), len(F_))
    for z in np.arange(-.36, .72, .06): f = F_[abs(F_[:, 2] - z) < .03]; print("foot at", round(z, 2), f"x {f[:, 0].min():.3f}..{f[:, 0].max():.3f} y {f[:, 1].min():.3f}..{f[:, 1].max():.3f}" if len(f) else "-")
    for y in (.15, .25, .4, .6, .9, 1.2, 1.5, 1.64): P = np.array(B.leg(y)); print("leg", y, round(up(y), 3), r(P.min(axis=0)), r(P.max(axis=0)))
    import head; print("noses", {k: round(float(head.moves("nose:" + k)[B.bridge][2]) * .867, 4) for k in head.NOSES})
if __name__ == "__main__":
    import base, time
    a = sys.argv[sys.argv.index("--") + 1:]; t0 = time.time(); B = base.load(); print("body", round(time.time() - t0, 1), "s")
    if "probe" in a: probe(B)
