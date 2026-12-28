# Beards, second batch. blender -b --python beards_b.py -- full short long goatee circle chinstrap chops wild braided
# Only the body is made here; the colour is the drawing (painted into the picture of the face). Round the mouth (y about -.72) the surface is smooth and lies close to the head.
# Measures from beardShape() and beard2() of the drawings: lo = how far below the chin, v = how far it stands out at the cheeks.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hair_short import *
CHEEK = [(0, -.51), (30, -.54), (50, -.545), (60, -.47), (67, -.30), (72, -.08), (76, .10), (79, .20), (83, .20), (85, .02), (87, -.34), (94, -.47), (101, -.64), (106, -.86), (110, -2.5), (180, -2.5)]  # upper edge: from under the nose over the cheek up in front of the ear, below the ear back to the jaw


def both(line): return [(-d, h) for d, h in line[:0:-1]] + list(line)   # the same line on the left and on the right


def loft(rows, k=.03):
    """A form given by its cross-sections: rows = [(height, half width, back, front)]."""
    R = curve(rows, 60); R = R[np.argsort(R[:, 0])]; Y, w, b, f = R.T; hi, lo = Y[-1], Y[0]
    def g(x, y, z):
        a = np.maximum(np.interp(y, Y, w), .02); zb, zf = np.interp(y, Y, b), np.interp(y, Y, f); h = np.maximum((zf - zb) / 2, .02); r = np.sqrt((x / a) ** 2 + ((z - (zb + zf) / 2) / h) ** 2); return smax(smax((r - 1) * np.minimum(a, h), y - hi, k), lo - y, k)
    return Prim(g, (-w.max() - .05, lo - .02, b.min() - .05), (w.max() + .05, hi + .02, f.max() + .05))


def mass(lo, v, line=CHEEK, slim=1.0, front=.5, wave=(0, 5)):
    """The even body of a beard. At its upper edge it lies on the skin like paint, below it stands out a little. wave: (height, number) of the wide shallow waves of its lower edge."""
    E = Coat(both(line), None, round_=1.4); E.h = np.where(np.abs(E.g) > 109, -2.5, E.h); S = skull(0); a, n = wave
    W = lambda x, y, z: y + a * (.5 + .5 * np.cos(n * angle(x, z) + .5)) * step(-.70, -1.08, y)
    def g(x, y, z):
        y = W(x, y, z); e = -E.over(x, y, z); d = np.abs(np.degrees(angle(x, z))); t = .022 + v * lerp(front, 1, step(18, 60, d)) * step(.0, .34, e) * step(.05, -.62, y) * step(108, 88, d) + .012 * np.sin(2 * angle(x, z)) ** 2 * step(0, .2, e); return smax(smax(S(x, y, z) - t, -e * .85, .02), lerp(-1.02, -.93, step(60, 104, d)) - y, .05)
    C = Clay(); C.add(Prim(g, (-1.3, -1.2, -.7), (1.3, .5, 1.2)), 0); b = 1.08
    m = .11 * step(.1, .5, lo); P = loft([(-.66, .68 + v, -.02, .84), (-.78, .64 + v, .02, .86), (-.90, .58 + v, -.02, .87), (-1.02, .52 + v * .8, .04, .885 + v * .3), (-b - .30 * lo, (.46 + m) * slim, .10, .875 + v * .3), (-b - .62 * lo, (.36 + m) * slim, .20, .83 + v * .3), (-b - .90 * lo, (.22 + m * .6) * slim, .34, .74), (-b - lo, .10, .44, .60)], .06)
    C.add(Prim(lambda x, y, z: P.f(x, W(x, y, z), z), tuple(A(*P.lo) - (0, a, 0)), P.hi), .10); return C


CALM = lambda P: step(.50, .34, np.abs(P[:, 0])) * step(-.34, -.44, P[:, 1]) * step(-1.02, -.92, P[:, 1]) * step(.2, .4, P[:, 2])   # where the mouth lives
def edge(line=CHEEK, w=.10, a=.5): E = Coat(both(line), None, round_=1.4); return lambda P: step(w, w * .4, np.abs(E.over(P[:, 0], P[:, 1], P[:, 2]))) * step(0, -.1, -np.abs(P[:, 1]) + .0) * a
def on_(B, d, y, off=0.0, z0=.12): a = np.radians(d); return B.pull(A(1.25 * math.sin(a), y, z0 + 1.25 * math.cos(a)), off, 24)
def grid(C, lo, hi, h=.024, inner=-.05): v = Vox(lo, hi, h).clay(C); v.cut(skull(inner), .015); return v.smooth(1)
def under(P): return lerp(.84, 1.03, step(-1.22, -.62, P[:, 1]))   # the light comes from above
def plain(P): return lerp(under(P), .98, CALM(P))


def full():
    """A round full beard from ear to ear, one smooth form."""
    p = Part("beard:full"); p.form(grid(mass(.17, .045, wave=(.035, 6)), (-1.3, -1.45, -.6), (1.3, .5, 1.2)).smooth(1), "hair", (1000, 340, 120), relax=3, dirt=0, tone=plain, keep=edge()); p.save()


def short():
    """Trimmed short: it follows the jaw."""
    p = Part("beard:short"); p.form(grid(mass(.05, .018), (-1.2, -1.3, -.6), (1.2, .5, 1.15)), "hair", (900, 300, 110), relax=3, dirt=0, tone=plain, keep=edge()); p.save()


def long():
    """Long and combed down to a soft rounded end."""
    p = Part("beard:long"); p.form(grid(mass(.56, .045, slim=.92, wave=(.03, 6)), (-1.3, -1.85, -.6), (1.3, .5, 1.2)).smooth(1), "hair", (1100, 370, 130), relax=3, dirt=0, tone=lambda P: plain(P) * (1 + .05 * np.sin(11 * np.arctan2(P[:, 0], P[:, 2] + .3)) * step(-.95, -1.2, P[:, 1])), keep=edge()); p.save()


def wild():
    """Bushy: larger and wider than the full one, with a few broad waves, no points."""
    p = Part("beard:wild"); p.form(grid(mass(.36, .12, wave=(.09, 5)), (-1.4, -1.75, -.7), (1.4, .5, 1.3)).smooth(1), "hair", (1100, 370, 130), relax=3, dirt=0, tone=plain, keep=edge()); p.save()


def braided():
    """Curly, with a plait at the chin and a bead at its end (slot acc)."""
    def plait(p, C):
        L = []
        for i in range(8): s = 1 if i % 2 else -1; k = .100 - .004 * i; c = A(s * .046, -1.25 - .068 * i, .62 + .004 * i); C.add(ell(c, (k * 1.0, k * .72, k), rot(0, 0, s * 32)), .012); L.append((c, k))
        C.add(ell((0, -1.90, .65), (.052, .075, .052)), .02); K = Clay(); K.add(ell((0, -1.80, .65), (.088, .062, .088))); p.form(Vox((-.2, -1.95, .4), (.2, -1.6, .9), .016).clay(K).smooth(1), "acc", (60, 28, 12), relax=1, dirt=0)
    p = Part("beard:braided"); C = mass(.19, .04, wave=(.03, 6)); plait(p, C)
    g = lambda P: lerp(1.04, .80, step(.2, .9, ((-P[:, 1] - 1.22) / .068) % 1)); q = lambda P: step(-1.27, -1.33, P[:, 1])
    p.form(grid(C, (-1.3, -2.02, -.6), (1.3, .5, 1.2)), "hair", (1300, 430, 150), relax=1, dirt=.1, tone=lambda P: lerp(plain(P), g(P), q(P)), keep=most(edge(), lambda P: .7 * q(P))); p.save()


CHIN = [(-.84, .20, .66, .875), (-.93, .235, .56, .885), (-1.02, .24, .50, .90), (-1.10, .205, .50, .89), (-1.17, .13, .56, .85), (-1.225, .03, .66, .76)]
def goatee():
    """A small beard at the chin only."""
    p = Part("beard:goatee"); C = Clay(); C.add(loft(CHIN), 0); C.cut(ell((0, -.80, .92), (.11, .10, .12)), .03); p.form(Vox((-.4, -1.35, .3), (.4, -.7, 1.1), .016).clay(C).smooth(1), "hair", (320, 120, 44), relax=2, dirt=0, tone=lambda P: lerp(.76, 1.05, step(-1.20, -.90, P[:, 1])) * lerp(1.03, .92, step(-.2, .22, P[:, 0]))); p.save()


STACHE = [(0, .01, -.15), (.12, .04, -.16), (.28, .0, -.20), (.40, -.10, -.25), (.47, -.21, -.27)]   # chevron: half its outline
def circle():
    """Moustache and chin beard joined into a ring round the mouth."""
    p = Part("beard:circle"); C = Clay(); C.add(loft([(y, w * 1.32, b, f) for y, w, b, f in CHIN]), 0); C.cut(ell((0, -.80, .92), (.18, .115, .14)), .03)
    for s in (1, -1): C.add(tube(curve([SK.pull(A(s * x, y, 1.1), .022, 20) for x, y in ((.30, -.55), (.385, -.68), (.385, -.80), (.34, -.93))], 9), [.05, .062, .07, .08], flat=.62, nrm=(s * .4, 0, .9)), .04)
    P = [(s * x, -.49 + (a + b) / 2, (a - b) / 2) for s in (-1, 1) for x, a, b in (STACHE[::-1] if s < 0 else STACHE[1:])]; C.add(tube(curve([SK.pull(A(x, y, 1.1), .03, 20) for x, y, _ in P], 17), [h * .95 for *_, h in P], flat=.75, nrm=(0, 0, 1)), .03)
    p.form(Vox((-.65, -1.35, .2), (.65, -.3, 1.15), .017).clay(C).smooth(1), "hair", (760, 260, 90), relax=2, dirt=.1, tone=lambda P: lerp(.78, 1.05, step(-1.20, -.90, P[:, 1])) * lerp(1.0, .90, step(-.52, -.66, P[:, 1]) * step(-.80, -.70, P[:, 1]))); p.save()


def chinstrap():
    """A narrow band from one ear along the jaw to the other."""
    p = Part("beard:chinstrap"); C = Clay(); Q = [(77, .16), (80, -.08), (86, -.36), (90, -.62), (88, -.84), (76, -1.00), (52, -1.06), (24, -1.075), (0, -1.075)]; at = lambda d, y: on(d, max(y, -1.0), .012) + A(0, min(y + 1.0, 0), 0); P = [at(-d, y) for d, y in Q] + [at(d, y) for d, y in Q[-2::-1]]; P = curve(P, 49); N = SK.normal(P); N[:, 1] = np.clip(N[:, 1], -.75, 1); C.add(tube(P, [.035, .075, .085, .09, .095, .10, .105, .105, .105, .10, .105, .105, .105, .10, .095, .09, .085, .075, .035], flat=.46, nrm=N), 0)
    C.add(ell(SK.pull(A(0, -.905, 1.1), .0, 20), (.05, .045, .03)), .01); p.form(Vox((-1.2, -1.35, -.5), (1.2, .4, 1.15), .02).clay(C).smooth(1), "hair", (620, 220, 90), relax=1, dirt=0, tone=lambda P: lerp(.80, 1.03, step(-1.15, -.8, P[:, 1]))); p.save()


def chops():
    """Mutton chops: broad on the cheeks, the chin is free."""
    p = Part("beard:chops"); C = Clay(); Q = np.array([(82, .14), (75, .14), (70, -.14), (64, -.32), (44, -.44), (32, -.54), (28, -.68), (32, -.81), (48, -.87), (72, -.86), (90, -.75), (102, -.54), (98, -.38), (84, -.10)], float); X = np.stack([np.radians(Q[:, 0]) * .82, Q[:, 1]], 1); S = skull(0); L = []
    def poly(u, y):
        d = np.full(np.broadcast(u, y).shape, 9.0); w = np.zeros(d.shape, bool)
        for a, b in zip(X, np.roll(X, -1, 0)): v = b - a; t = np.clip(((u - a[0]) * v[0] + (y - a[1]) * v[1]) / (v @ v), 0, 1); d = np.minimum(d, np.hypot(u - a[0] - t * v[0], y - a[1] - t * v[1])); w ^= ((a[1] > y) != (b[1] > y)) & (u < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1] + 1e-9) + a[0])
        return np.where(w, -d, d)
    def g(x, y, z): e = poly(np.abs(angle(x, z)) * .82, y); return smax(S(x, y, z) - .022 - .042 * step(.0, -.17, e) * step(.1, -.45, y) - .014 * np.sin(2 * angle(x, z)) ** 2, e, .03)
    C.add(Prim(g, (-1.25, -1.1, -.5), (1.25, .3, 1.1)), 0); p.form(grid(C, (-1.3, -1.25, -.6), (1.3, .35, 1.2), .022), "hair", (760, 260, 90), relax=2, dirt=0, tone=lambda P: lerp(.86, 1.02, step(-.90, -.5, P[:, 1]))); p.save()


if __name__ == "__main__":
    t = __import__("time").time()
    for a in sys.argv[sys.argv.index("--") + 1:]: globals()[a](); print(a, round(__import__("time").time() - t), "s")
