# Beards, second batch. blender -b --python beards_b.py -- full short long goatee circle chinstrap chops wild braided
# Only the body is made here; the colour is the drawing (painted into the picture of the face). Round the mouth (y about -.72) the surface is smooth and lies close to the head.
# Measures from beardShape() and beard2() of the drawings: lo = how far below the chin, v = how far it stands out at the cheeks.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hair_short import *
CHEEK = [(0, -.50), (34, -.50), (46, -.47), (55, -.41), (62, -.28), (67, -.06), (71, .16), (74, .33), (79, .35), (82, .12), (84, -.36), (94, -.44), (103, -.60), (111, -.88), (118, -2.5), (180, -2.5)]  # upper edge: from under the nose over the cheek up in front of the ear, below the ear back to the jaw


def loft(rows, k=.03):
    """A form given by its cross-sections: rows = [(height, half width, back, front)]."""
    R = curve(rows, 60); R = R[np.argsort(R[:, 0])]; Y, w, b, f = R.T; hi, lo = Y[-1], Y[0]
    def g(x, y, z):
        a = np.maximum(np.interp(y, Y, w), .02); zb, zf = np.interp(y, Y, b), np.interp(y, Y, f); h = np.maximum((zf - zb) / 2, .02); r = np.sqrt((x / a) ** 2 + ((z - (zb + zf) / 2) / h) ** 2); return smax(smax((r - 1) * np.minimum(a, h), y - hi, k), lo - y, k)
    return Prim(g, (-w.max() - .05, lo - .02, b.min() - .05), (w.max() + .05, hi + .02, f.max() + .05))


def mass(lo, v, line=CHEEK, slim=1.0, front=.35):
    """The even body of a beard. At its upper edge it lies on the skin like paint, below it stands out."""
    E = Coat(line, None, round_=1.4); E.h = np.where(np.abs(E.g) > 112, -2.5, E.h); S = skull(0)
    def g(x, y, z):
        e = -E.over(x, y, z); d = np.abs(np.degrees(angle(x, z))); t = .014 + v * lerp(front, 1, step(18, 60, d)) * step(.0, .30, e) + .018 * np.sin(2 * angle(x, z)) ** 2 * step(0, .2, e); return smax(smax(S(x, y, z) - t, -e * .85, .02), -1.02 - y, .04)
    C = Clay(); C.add(Prim(g, (-1.3, -1.1, -.7), (1.3, .5, 1.2)), 0); b = 1.08
    C.add(loft([(-.74, .60 + v, -.10, .84), (-.90, .50 + v, .0, .87), (-1.02, .50 + v * .8, .05, .885 + v * .3), (-b - .30 * lo, .53 * slim, .09, .875 + v * .3), (-b - .62 * lo, .47 * slim, .18, .83 + v * .3), (-b - .90 * lo, .28 * slim, .34, .72), (-b - lo, .06, .46, .56)]), .07); return C


CALM = lambda P: step(.50, .34, np.abs(P[:, 0])) * step(-.34, -.44, P[:, 1]) * step(-1.02, -.92, P[:, 1]) * step(.2, .4, P[:, 2])   # where the mouth lives
def edge(line=CHEEK, w=.10, a=.5): E = Coat(line, None, round_=1.4); return lambda P: step(w, w * .4, np.abs(E.over(P[:, 0], P[:, 1], P[:, 2]))) * step(0, -.1, -np.abs(P[:, 1]) + .0) * a
def on_(B, d, y, off=0.0, z0=.12): a = np.radians(d); return B.pull(A(1.25 * math.sin(a), y, z0 + 1.25 * math.cos(a)), off, 24)
def grid(C, lo, hi, h=.024, inner=-.05): v = Vox(lo, hi, h).clay(C); v.cut(skull(inner), .015); return v.smooth(1)
def under(P): return lerp(.74, 1.04, step(-1.22, -.62, P[:, 1]))   # the light comes from above


def tufts(B, rows, seed=3, out=.42):
    """Round curls: rows = [(degrees, height, radius)], the same on both sides, a little irregular."""
    r = np.random.default_rng(seed); L = []
    for d, y, k in [q for a, *b in rows for q in ((a, *b), (-a, *b))[:2 if a else 1]]: k *= r.uniform(.9, 1.12); q = on_(B, d + r.uniform(-3, 3), y + r.uniform(-.025, .025)); L.append((q - B.normal(q) * k * (1 - out), k))
    return L


def curly(name, lo, v, rows, tris, more=None, out=.42):
    p = Part("beard:" + name); B = mass(lo, v); L = tufts(B, rows, out=out); C = Clay(); C.p = list(B.p); [C.add(ell(c, (k, k, k)), .035) for c, k in L]
    if more: more(p, C)
    V = grid(C, (-1.35, -1.75, -.6), (1.35, .55, 1.25)); f = clumps(L, dark=.70, light=1.08, seam=.74); flat = lambda P: step(-.52, -.36, P[:, 1])  # (towards the ear it is as smooth as the hair)
    p.form(V, "hair", tris, relax=2, dirt=.15, tone=lambda P: lerp(lerp(f(P), under(P), flat(P)), .98, CALM(P)), keep=most(edge(), lambda P: .25 * CALM(P))); p.save(); return p


RIM = [(0, -1.21, .16), (24, -1.17, .16), (47, -1.05, .17), (66, -.87, .17), (82, -.68, .155), (92, -.52, .115), (13, -1.03, .13), (36, -.96, .15), (56, -.76, .15), (70, -.56, .12)]
def full():
    """A round full beard with curls at its rim, from ear to ear."""
    curly("full", .15, .075, RIM, (1300, 400, 130))


def short():
    """Trimmed short: it follows the jaw."""
    p = Part("beard:short"); C = mass(.07, .035); p.form(grid(C, (-1.2, -1.3, -.6), (1.2, .55, 1.15)), "hair", (900, 300, 110), relax=2, dirt=0, tone=lambda P: lerp(under(P), .98, CALM(P)), keep=edge()); p.save()


def lock(B, C, L, pts, r, flat=.5, k=.03, tone=1.0, n=9):
    """A flat lock that lies on the body of the beard."""
    P = curve(pts, n); w = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(r)), r); C.add(tube(P, w, flat=flat, nrm=B.normal(P)), k); L.L.append((P, w, flat, k, tone))


def long():
    """Long and combed down, broad locks with soft ends."""
    p = Part("beard:long"); B = mass(.56, .10, slim=.94, front=.25); C = Clay(); C.p = list(B.p); L = Locks(); r = np.random.default_rng(4)
    for i, d in enumerate((-84, -66, -48, -31, -15, 0, 15, 31, 48, 66, 84)): s = abs(d) / 84; e = -1.66 + .50 * s ** 1.7 + r.uniform(-.03, .03); a = on_(B, d, -.50 - .42 * (1 - s) ** .7, -.03); m = on_(B, d * .92, (a[1] + e) / 2 - .02, .0, .25); t = A(m[0] * (.62 + .25 * s), e - .05, m[2] * (.86 if s < .7 else .7)); lock(B, C, L, [a, m, t], [.07, .14, .125, .02], .55, .035, r.uniform(.95, 1.06))
    f = L.paint(dark=.74, seam=.74, root=1.0, base=.92); p.form(grid(C, (-1.3, -1.85, -.6), (1.3, .55, 1.25)), "hair", (1300, 420, 140), relax=1, dirt=.15, tone=lambda P: lerp(lerp(f(P), 1, step(-.6, -.45, P[:, 1])), .98, CALM(P)), keep=most(edge(), tips([q[0][-1] for q in L.L], .12, .4))); p.save()


def wild():
    """Bushy: pointed tufts all round, the outline is ragged."""
    p = Part("beard:wild"); B = mass(.34, .15, front=.25); C = Clay(); C.p = list(B.p); L = Locks(); r = np.random.default_rng(7); E = []
    for s in (1, -1):
        for d, y, o, w, dn in ((84, -.42, .15, .10, .10), (82, -.62, .20, .13, .12), (76, -.84, .21, .14, .16), (62, -1.04, .20, .15, .20), (42, -1.22, .15, .15, .24), (20, -1.32, .10, .15, .24), (66, -.62, .10, .12, .24), (50, -.80, .10, .13, .26), (32, -1.02, .09, .13, .26)):
            d = s * (d + r.uniform(-3, 3)); a = on_(B, d * .92, y + .16, -.02); m = on_(B, d, y, .02); n = B.normal(m); t = m + n * o * r.uniform(.85, 1.15) + A(0, -dn, 0); lock(B, C, L, [a, m, t], [w * .7, w, w * .7, .015], .6, .035, r.uniform(.94, 1.06)); E.append(t)
    m = on_(B, 2, -1.24, .02); lock(B, C, L, [on_(B, 0, -1.05, -.02), m, m + A(.02, -.34, -.12)], [.10, .15, .11, .015], .6, .035); E.append(m + A(.02, -.34, -.12))
    f = L.paint(dark=.70, seam=.70, root=.95, base=.90); p.form(grid(C, (-1.5, -1.85, -.7), (1.5, .55, 1.35)), "hair", (1500, 480, 170), relax=1, dirt=.15, tone=lambda P: lerp(lerp(f(P), 1, step(-.5, -.36, P[:, 1])), .98, CALM(P)), keep=most(edge(), tips(E, .13, .6))); p.save()


def braided():
    """Curly, with a plait at the chin and a bead at its end (slot acc)."""
    def plait(p, C):
        L = []
        for i in range(8): s = 1 if i % 2 else -1; k = .100 - .004 * i; c = A(s * .046, -1.25 - .068 * i, .62 + .004 * i); C.add(ell(c, (k * 1.0, k * .72, k), rot(0, 0, s * 32)), .012); L.append((c, k))
        C.add(ell((0, -1.90, .65), (.052, .075, .052)), .02); K = Clay(); K.add(ell((0, -1.80, .65), (.088, .062, .088))); p.form(Vox((-.2, -1.95, .4), (.2, -1.6, .9), .016).clay(K).smooth(1), "acc", (60, 28, 12), relax=1, dirt=0)
    p = Part("beard:braided"); B = mass(.19, .075); L = tufts(B, [(a, y - (.03 if y < -.9 else 0), k) for a, y, k in RIM]); C = Clay(); C.p = list(B.p); [C.add(ell(c, (k, k, k)), .035) for c, k in L]; plait(p, C)
    f = clumps(L, dark=.72, light=1.08, seam=.76); g = lambda P: lerp(1.05, .74, step(.2, .9, ((-P[:, 1] - 1.22) / .068) % 1)); q = lambda P: step(-1.27, -1.33, P[:, 1])
    p.form(grid(C, (-1.35, -2.02, -.6), (1.35, .55, 1.25)), "hair", (1500, 480, 170), relax=1, dirt=.3, tone=lambda P: lerp(lerp(lerp(f(P), under(P), step(-.52, -.36, P[:, 1])), .98, CALM(P)), g(P), q(P)), keep=most(edge(), lambda P: .7 * q(P))); p.save()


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
    p = Part("beard:chinstrap"); C = Clay(); Q = [(77, .16), (80, -.08), (84, -.34), (83, -.56), (76, -.76), (60, -.90), (38, -.995), (18, -1.04), (0, -1.055)]; P = [on(-d, y, .012) for d, y in Q] + [on(d, y, .012) for d, y in Q[-2::-1]]; P = curve(P, 49); N = SK.normal(P); N[:, 1] = np.clip(N[:, 1], -.75, 1); C.add(tube(P, [.035, .075, .085, .09, .095, .10, .105, .105, .105, .10, .105, .105, .105, .10, .095, .09, .085, .075, .035], flat=.46, nrm=N), 0)
    C.add(ell(SK.pull(A(0, -.905, 1.1), .0, 20), (.05, .045, .03)), .01); p.form(Vox((-1.2, -1.35, -.5), (1.2, .4, 1.15), .02).clay(C).smooth(1), "hair", (620, 220, 90), relax=1, dirt=0, tone=lambda P: lerp(.80, 1.03, step(-1.15, -.8, P[:, 1]))); p.save()


def chops():
    """Mutton chops: broad on the cheeks, the chin is free."""
    p = Part("beard:chops"); C = Clay(); Q = np.array([(82, .16), (74, .16), (68, -.10), (60, -.36), (42, -.50), (29, -.62), (29, -.78), (40, -.90), (62, -.95), (84, -.86), (100, -.66), (100, -.46), (86, -.38), (84, -.10)], float); X = np.stack([np.radians(Q[:, 0]) * .82, Q[:, 1]], 1); S = skull(0); L = []
    def poly(u, y):
        d = np.full(np.broadcast(u, y).shape, 9.0); w = np.zeros(d.shape, bool)
        for a, b in zip(X, np.roll(X, -1, 0)): v = b - a; t = np.clip(((u - a[0]) * v[0] + (y - a[1]) * v[1]) / (v @ v), 0, 1); d = np.minimum(d, np.hypot(u - a[0] - t * v[0], y - a[1] - t * v[1])); w ^= ((a[1] > y) != (b[1] > y)) & (u < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1] + 1e-9) + a[0])
        return np.where(w, -d, d)
    def g(x, y, z): e = poly(np.abs(angle(x, z)) * .82, y); return smax(S(x, y, z) - .016 - .085 * step(.0, -.15, e) - .018 * np.sin(2 * angle(x, z)) ** 2, e, .03)
    B = Clay(); B.add(Prim(g, (-1.25, -1.1, -.5), (1.25, .3, 1.1)), 0); C.p = list(B.p); L = tufts(B, [(90, -.56, .13), (92, -.72, .13), (76, -.84, .14), (56, -.84, .13), (74, -.62, .12), (44, -.72, .10)], out=.36); [C.add(ell(c, (k, k, k)), .035) for c, k in L]; f = clumps(L, dark=.72, light=1.08, seam=.76)
    p.form(grid(C, (-1.3, -1.25, -.6), (1.3, .35, 1.2), .022), "hair", (900, 300, 110), relax=2, dirt=.1, tone=lambda P: lerp(f(P), 1, step(-.5, -.36, P[:, 1]))); p.save()


if __name__ == "__main__":
    t = __import__("time").time()
    for a in sys.argv[sys.argv.index("--") + 1:]: globals()[a](); print(a, round(__import__("time").time() - t), "s")
