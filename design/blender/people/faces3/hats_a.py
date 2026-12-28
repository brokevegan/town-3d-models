# Hats, first batch. blender -b --python hats_a.py -- postcap baker
# A hat sits on the standard head: its lower edge at about y .56 (above the brows). In the app the hair above that edge is pressed under the hat.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from std import *


def disc(a, b): return lambda x, z: (np.sqrt((x / a) ** 2 + (z / b) ** 2) - 1) * min(a, b)
def ringwall(a, b, y0, y1, k=.03): D = disc(a, b); return Prim(lambda x, y, z: smax(D(x, z), np.abs(y - (y0 + y1) / 2) - (y1 - y0) / 2, k), (-a - .1, y0 - .1, -b - .1), (a + .1, y1 + .1, b + .1))
def tilted(q, deg, at=(0, .7, 0)):
    """The same form, tipped backwards (deg > 0)."""
    R = rot(-deg, 0, 0); at = A(*at); f = q.f
    def g(x, y, z): p = (x - at[0], y - at[1], z - at[2]); u = [R[0, i] * p[0] + R[1, i] * p[1] + R[2, i] * p[2] + at[i] for i in range(3)]; return f(*u)
    return Prim(g, q.lo - .25, q.hi + .25)


def postcap():
    """A postman's cap: a wide soft crown that stands out all round, a dark blue band, a short peak, an envelope in front."""
    p = Part("hat:postcap"); T = 5; C = Clay()
    for x, y, z, a, b, c in ((0, 1.36, -.04, 1.42, .52, 1.36), (-.50, 1.58, .10, .82, .46, .88), (.55, 1.48, -.10, .80, .42, .90)): C.add(ell((x, y, z), (a, b, c)), .25)
    C.add(ringwall(1.00, 1.04, .78, 1.10, .10), .22); v = Vox((-1.75, .7, -1.7), (1.75, 2.25, 1.7), .035).clay(Clay().add(tilted(Prim(C, (-1.6, .8, -1.55), (1.6, 2.05, 1.5)), T), 0)); v.smooth(2)
    fold = lambda P: 1 - .20 * step(.10, .02, np.abs(np.sin(angle(P[:, 0], P[:, 2]) * 4.5 + .6))) * step(1.35, 1.0, P[:, 1])
    p.form(v, "hat", (620, 260, 110), relax=2, dirt=.15, tone=lambda P: lerp(.70, 1.06, step(.95, 1.45, P[:, 1])) * fold(P))
    v = Vox((-1.3, .4, -1.3), (1.3, 1.15, 1.3), .028).clay(Clay().add(tilted(ringwall(1.03, 1.07, .43, .90), T), 0)); p.form(v, "hat2", (260, 120, 56), relax=1, dirt=0)
    peak = Prim(lambda x, y, z: smax(smax((np.sqrt((x / .98) ** 2 + ((z - .62) / .82) ** 2) - 1) * .8, np.abs(y - (.50 - .30 * np.clip(z - .85, 0, 1) - .10 * x * x)) - .035, .03), .70 - z, .02), (-1.1, .3, .6), (1.1, .9, 1.6))
    v = Vox((-1.2, .2, .5), (1.2, 1.0, 1.7), .022).clay(Clay().add(tilted(peak, T), 0)); p.form(v, "navy", (220, 90, 30), relax=1, dirt=0)
    S = tilted(Prim(C, (-1.6, .8, -1.55), (1.6, 2.05, 1.5)), T); W = Clay(); W.add(S)  # the envelope lies on the crown
    e = Prim(lambda x, y, z: smax(smax(np.abs(x) - .24, np.abs(y - 1.17) - .17, .02), np.maximum(S(x, y, z) - .045, .3 - z), .01), (-.3, .95, .7), (.3, 1.45, 1.8)); v = Vox((-.35, .9, .8), (.35, 1.5, 1.8), .02).clay(Clay().add(e, 0)); p.form(v, "white", (120, 60, 24), relax=1, dirt=0)
    p.ribbons(W, [W.on(np.linspace(-.20, .20, 5), np.array([1.30, 1.21, 1.14, 1.21, 1.30]))], .017, "gold", off=.055, levels=(1, 2), seg=6, wide_at=(1, 1, 1)); p.meta = dict(edge=-42); p.save()


def baker():
    """A baker's hat: a plain band and a wide low cloud above it, with pleats."""
    p = Part("hat:baker"); T = 4; C = Clay(); C.add(ell((0, 1.32, -.02), (1.12, .42, 1.10))); L = [(A(0, 1.55, 0), .8)]; n = 12
    for i in range(n): a = 2 * math.pi * (i + .5) / n; k = .37 + .03 * (i % 2); q = A(1.00 * math.sin(a), 1.36 + .05 * (i % 3), 1.00 * math.cos(a)); C.add(ell(q, (k, k * .98, k)), .05); L.append((q, k))
    for i in range(6): a = 2 * math.pi * i / 6; q = A(.52 * math.sin(a), 1.60, .52 * math.cos(a)); C.add(ell(q, (.36, .24, .36)), .07); L.append((q, .36))
    C.add(ringwall(.98, 1.02, .82, 1.12, .08), .14); f = clumps(L, dark=.80, light=1.06, seam=.80); v = Vox((-1.75, .7, -1.75), (1.75, 2.1, 1.75), .032).clay(Clay().add(tilted(Prim(C, (-1.5, .75, -1.5), (1.5, 1.95, 1.5)), T), 0)); v.smooth(1)
    pleat = lambda P: 1 - .30 * step(.16, .03, np.abs(np.sin(angle(P[:, 0], P[:, 2]) * n / 2))) * step(1.42, 1.15, P[:, 1]) * step(.80, .95, P[:, 1])
    p.form(v, "hat", (1250, 460, 170), relax=2, dirt=.25, tone=lambda P: f(P) * pleat(P)); v = Vox((-1.3, .4, -1.3), (1.3, 1.15, 1.3), .028).clay(Clay().add(tilted(ringwall(1.02, 1.06, .50, .95), T), 0)); p.form(v, "hat", (260, 120, 56), relax=1, dirt=0, tone=lambda P: lerp(.86, 1.02, step(.55, .7, P[:, 1]))); p.save()


if __name__ == "__main__":
    t = __import__("time").time()
    for a in sys.argv[sys.argv.index("--") + 1:]: globals()[a](); print(a, round(__import__("time").time() - t), "s")
