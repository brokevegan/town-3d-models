# Short straight hair. blender -b --python hair_short.py -- short quiff messy crop buzz side slick spiky curtain bangs undercut mullet receding pixie
# Every style = a coat over the skull (coat) + a few broad locks on it (Locks), each with its own light and shade + single tufts that break the outline.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from std import *
SK = Clay(); SK.add(skull(0))
_Part = Part


class Part(_Part):
    """The same, but saved so that it packs small: rounded a little (nobody sees it), points and triangles in the order in which they lie beside each other."""
    def save(s):
        for L in s.lv.values():
            for e in L:
                I, P = e["I"], e["P"]; c = P[I].mean(1); a = np.floor((np.degrees(np.arctan2(c[:, 0], c[:, 2])) + 180) / 24); t = np.lexsort((np.where(a % 2 == 0, c[:, 1], -c[:, 1]), a)); I = I[t]; u, k = np.unique(I.ravel(), return_index=True); o = u[np.argsort(k)]; m = np.zeros(len(P), int); m[o] = np.arange(len(o))
                e["I"] = m[I]
                for x, g in (("P", 256), ("N", 127 / 6), ("U", 32), ("A", 34)): e[x] = np.round(np.asarray(e[x])[o] * g) / g
                e["S"] = e["S"][o]; e["G"] = e["G"][o]
        super().save()


def on(d, y, off=0.0):
    """Points on the standard head: degrees from the nose (+ = right in the picture), height, distance."""
    d, y, off = np.broadcast_arrays(np.asarray(d, float), np.asarray(y, float), np.asarray(off, float)); a = np.radians(d); r = np.sqrt(np.clip(1.25 - np.clip(y, 0, 1.12) ** 2, .0, 1)); p = np.stack([1.1 * r * np.sin(a), y, 1.1 * r * np.cos(a)], -1); return SK.pull(p, off[..., None][..., 0], 16)


def turned(line, k=7, neck=0):
    """The drawing's hairline (degrees, y down) as heights here; at the temples a little further back, as the drawing does it from the side. In the neck it falls from behind the ear to the middle (neck: that much lower; None: as in the list)."""
    if neck is not None: line = [(-a, np.interp(a, (112, 126, 150, 180), (14, 29, 47, 57)) + neck) for a in (180, 165, 150, 138, 126, 112)] + [q for q in line if abs(q[0]) < 111] + [(a, np.interp(a, (112, 126, 150, 180), (14, 29, 47, 57)) + neck) for a in (112, 126, 138, 150, 165, 180)]
    return [(a + math.copysign(k * math.sin(math.pi * (abs(a) - 24) / 88), a) if 24 < abs(a) < 112 else a, -y / 100) for a, y, *_ in line]


def both(l): return [(-a, *q) for a, *q in reversed(l) if a > 0] + list(l)


class Coat:
    """Hair lying on the skull above the line; vol(y) = its thickness; it grows thinner towards the hairline, so that there is no step."""
    def __init__(s, line, vol, soft=.15, thin=.42, k=.03, round_=2.2):
        g = np.arange(-180, 181.0); h = np.interp(g, [q[0] for q in line], [q[1] for q in line]); w = np.exp(-.5 * (np.arange(-12, 13) / round_) ** 2); w /= w.sum(); h = np.convolve(np.concatenate([h[-13:-1], h, h[1:13]]), w, "valid"); s.g, s.h = g, h; s.sl = np.sqrt(1 + (np.gradient(h) / .0175) ** 2); s.vol, s.soft, s.thin, s.k = vol, soft, thin, k
    def at(s, d): return np.interp(d, s.g, s.h)
    def over(s, x, y, z): d = np.degrees(angle(x, z)); return (y - np.interp(d, s.g, s.h)) / np.interp(d, s.g, s.sl)
    def prim(s):
        S = skull(0)
        def f(x, y, z): e = s.over(x, y, z); return smax(S(x, y, z) - s.vol(y) * lerp(s.thin, 1, step(0, s.soft, e)) - .022 * np.sin(2 * angle(x, z)) ** 2, -e * .8, s.k)  # (the head in the app is a little squarer than an ellipse)
        return Prim(f, (-1.35, -1.3, -1.4), (1.35, 1.45, 1.35))


class Locks:
    """Broad flat locks. pts: points in space; r: half the width along the lock; flat: thickness; tone: this one a little lighter or darker."""
    def __init__(s): s.L = []
    def add(s, pts, r, flat=.5, k=.03, tone=1.0, n=9): P = curve(pts, n); s.L.append((P, np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(r)), r), flat, k, tone)); return s
    def way(s, w, r, flat=.5, k=.03, tone=1.0, n=9): return s.add([on(*q) for q in w], r, flat, k, tone, n)   # w: [(degrees, height, distance)]
    def onto(s, C):
        for P, r, flat, k, _ in s.L: N = SK.normal(P); C.add(tube(P, r, flat=flat, nrm=N), k)
        return C
    def paint(s, dark=.70, light=1.08, seam=.68, root=.88, u=(-.42, .80, .42), base=.86):
        """Across every lock from light to dark, a soft dark line where two meet, darker at its root."""
        A_, B_, R0, R1, I, T0, T1, S_ = ([] for _ in range(8))
        for i, (P, r, _, _, t) in enumerate(s.L):
            for j in range(len(P) - 1): A_.append(P[j]); B_.append(P[j + 1]); R0.append(r[j]); R1.append(r[j + 1]); I.append(i); T0.append(j / (len(P) - 1)); T1.append((j + 1) / (len(P) - 1)); S_.append(t)
        A_, B_, R0, R1, I, T0, T1, S_ = (np.array(v) for v in (A_, B_, R0, R1, I, T0, T1, S_)); V = B_ - A_; l2 = (V * V).sum(1) + 1e-9; u = A(*u) / np.linalg.norm(u); m = I.max() + 1
        def f(P):
            W = P[:, None] - A_[None]; t = np.clip((W * V[None]).sum(2) / l2, 0, 1); C = W - t[..., None] * V[None]; r = np.maximum(R0 + (R1 - R0) * t, .05); d = np.sqrt((C * C).sum(2)) / r; best = np.full((len(P), m), 9.0); arg = np.zeros((len(P), m), int)
            for i in range(m): c = np.nonzero(I == i)[0]; k = d[:, c].argmin(1); arg[:, i] = c[k]; best[:, i] = d[np.arange(len(P)), c[k]]
            o = np.argsort(best, 1)[:, :2]; j = np.arange(len(P)); a = best[j, o[:, 0]]; b = best[j, o[:, 1]] if m > 1 else a + 9; c = arg[j, o[:, 0]]; side = (C[j, c] @ u) / r[j, c]; al = lerp(T0[c], T1[c], t[j, c])
            v = lerp(dark, light, step(-.8, .8, side)) * lerp(seam, 1, step(.0, .30, b - a)) * lerp(root, 1, step(.0, .35, al)) * S_[c]; return lerp(v, base, step(1.25, 1.9, a))
        return f
    def strokes(s, which, C, out=.0, a=.12, b=.86, n=6, side=.25):
        """Drawn brush lines along some of the locks, on their lit half."""
        res = []
        for i in which: P, r, *_ = s.L[i]; q = curve(P[max(0, int(a * (len(P) - 1))):int(b * (len(P) - 1)) + 1], n); t = np.gradient(q, axis=0); w = np.cross(SK.normal(q), t); w /= np.linalg.norm(w, axis=1, keepdims=True) + 1e-9; g = np.sign(w @ A(-.5, .7, .3)); g[g == 0] = 1; res.append(q + w * (g * np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(r)), r) * side)[:, None] + SK.normal(q) * .1)
        return res


def rim(coat, w=.16, a=.55): return lambda P: step(w, w * .4, np.abs(coat.over(P[:, 0], P[:, 1], P[:, 2]))) * a
def most(*f): return lambda P: np.max([g(P) for g in f], 0)
def tips(at, r=.12, a=.9):
    """Keeps the net fine round these points (tips in the outline)."""
    q = np.array(at); return lambda P: step(r, r * .4, np.sqrt(((P[:, None] - q[None]) ** 2).sum(2)).min(1)) * a


def done(p, coat, L, tris=(2100, 640, 220), lo=(-1.5, -1.0, -1.55), hi=(1.5, 1.7, 1.5), h=.028, paint=None, keep=None, lines=None, w=.017, smooth=1, dirt=.25, slot="hair", cut=-.05):
    C = Clay(); C.add(coat.prim(), 0); L.onto(C); v = Vox(lo, hi, h).clay(C); v.cut(skull(cut), .015); v.smooth(smooth); p.form(v, slot, tris, relax=1, dirt=dirt, tone=paint or L.paint(), keep=keep or rim(coat))
    if lines is not None: p.ribbons(C, L.strokes(lines, C), w, "light", off=.008, seg=5, wide_at=(.15, 1, .8, .1))
    return C


# the same skirts for several styles: from the crown down over the sides and the back
def skirt(L, coat, r, degs, y0=.86, vol=.10, w=.17, lean=6, end=.05, lift=.03, rnd=.12):
    for i, d in enumerate(degs):
        h = float(coat.at(d)); t = y0 + r.uniform(-.06, .06); k = w * r.uniform(.8, 1.25); m = lerp(t, h, .5); e = h + end + r.uniform(-rnd, rnd) * .4; L.way([(d * .86, t, vol * .55), (d + lean * .4, m, lerp(lift, vol, .6)), (d + lean, e, lift)], [k * .7, k, k * .75, .03], .36, .04, r.uniform(.92, 1.05))


def burns(L, w=.10, low=-.20, d=76, vol=.03):
    """The hair in front of the ears."""
    for s in (1, -1): L.way([(s * (d - 9), .42, vol + .03), (s * (d - 2), .12, vol), (s * d, low, vol - .01)], [w, w, .025], .45, .05, 1.0)
def nape(L, coat, r, n=7, w=.15, low=.07, vol=.03):
    """Soft ends of different length in the neck."""
    for i in range(n): d = 118 + i * 124 / (n - 1); h = float(coat.at(d if d < 180 else d - 360)); L.way([(d, h + .36, vol + .03), (d + 2, h + .14, vol + .02), (d + 5, h - low * r.uniform(.6, 1.4), vol - .005)], [w * .8, w, .03], .4, .05, r.uniform(.92, 1.05))


SWEPT = turned([(-180, 52), (-152, 50), (-126, 42), (-112, 20), (-104, -10), (-92, -14), (-83, -8), (-76, 19), (-68, 17), (-62, -10), (-53, -38), (-40, -48), (-20, -56), (0, -64), (20, -72), (38, -66), (52, -46), (62, -14), (68, 17), (76, 19), (83, -8), (92, -14), (104, -10), (112, 20)])


def short():
    """Short hair, combed to one side: soft tips over the forehead, three small tufts on the crown."""
    p = Part("style:short"); r = np.random.default_rng(3); C = Coat(SWEPT, lambda y: lerp(.05, .12, np.clip((y - .2) / .85, 0, 1))); L = Locks()
    skirt(L, C, r, [s * d for d in (76, 98, 120, 142, 163) for s in (1, -1)] + [180], .84, .09, .18)
    for (a, y), (b, z), k in (((24, .98), (54, .44), .15), ((18, 1.0), (32, .64), .15), ((2, 1.02), (-60, .20), .15), ((6, 1.0), (-47, .37), .15), ((10, .99), (-31, .47), .16), ((12, .98), (-13, .53), .16), ((15, .97), (6, .60), .14)):  # the fringe: from the parting to the left, each lock a little further
        L.way([(a, y, .10), (lerp(a, b, .45), lerp(y, z, .42), .12), (b, z, .035)], [k * .6, k, k * .85, .022], .42, .03, r.uniform(.95, 1.06))
    burns(L); nape(L, C, r); T = [(-.20, 1.10, .16, -.16), (.05, 1.14, .10, -.20), (.30, 1.09, .04, -.16), (-.06, 1.10, -.30, -.12), (.22, 1.04, -.46, -.05), (-.28, 1.0, -.48, -.12)]; E = []
    for i, (x, y, z, e) in enumerate(T): n = SK.normal(A(x, y, z)); q = A(x, y, z); t = q + n * (.26 - .04 * (i % 3)) + A(e, 0, -.03); L.add([q - n * .05 + A(-e * .7, 0, 0), q + n * .06, t], [.17, .13, .028], .75, .05, 1.03); E.append(t)
    done(p, C, L, (1700, 560, 210), keep=most(rim(C), tips(E)), lines=(0, 1, 4, 5, 8, 10, 12, 14, 15, 16)); p.save()


def quiff():
    """Clipped sides, in front a high wave that is brushed up and back."""
    p = Part("style:quiff"); line = turned(both([(0, -68), (18, -68), (38, -60), (52, -42), (62, -14), (68, 18), (76, 20), (83, -8), (92, -14), (104, -10), (112, 18), (126, 38), (152, 46), (180, 48)])); C = Coat(line, lambda y: lerp(.028, .07, np.clip((y - .4) / .6, 0, 1)), thin=.5); L = Locks(); r = np.random.default_rng(2)
    n = 7
    for i in range(n):  # the wave: seven broad locks beside each other, up from the forehead, over and back down to the crown
        u = i / (n - 1) * 2 - 1; x = u * .60; h = 1.47 - .15 * u * u + .02 * (i % 2) + .12 * u; b = .85 - .22 * u * u
        L.add([(x * .92, .66 + .02 * (i % 2), b - .10), (x * 1.02 - .03, .92, b + .03), (x * 1.06 + .06, h - .17, b + .01), (x * 1.04 + .17, h, b - .24), (x * 1.0 + .19, h - .12, b - .62), (x * .98 + .07, 1.09 - .10 * u * u, b - 1.08), (x * 1.02 + .03, .87 - .10 * u * u, -.62 + .10 * u * u), (x * 1.04, .42 + .07 * (i % 2), -.96 + .16 * u * u)], [.11, .18, .20, .20, .18, .15, .13, .03], .58, .06, 1 + .04 * (-1) ** i, 17)
    B = Clay(); B.add(C.prim(), 0); B.add(ell((.02, 1.02, .22), (.66, .30, .62)), .14); S = Locks(); burns(S); skirt(S, C, r, [s * d for d in (100, 126, 152) for s in (1, -1)] + [180], .70, .05, .18, lift=.02); nape(S, C, r); [L.L.append((q[0], q[1], .22, .05, q[4])) for q in S.L]; L.onto(B)
    v = Vox((-1.4, -.9, -1.45), (1.4, 1.75, 1.35), .028).clay(B); v.cut(skull(-.05), .015); v.smooth(1); g = L.paint(dark=.72, seam=.76, root=.80)
    p.form(v, "hair", (1900, 600, 220), relax=1, dirt=.3, tone=g, keep=most(rim(C, .14, .6), tips([(q[0][3]) for q in L.L[:7]], .3, .35)))
    p.ribbons(B, L.strokes(range(7), B, a=.05, b=.8, n=8), .018, "light", off=.008, seg=7, wide_at=(.15, 1, .8, .1)); p.ribbons(B, L.strokes((10, 11, 13, 14), B), .013, "light", off=.008, seg=5, wide_at=(.15, 1, .8, .1)); p.save()


def messy():
    """Tousled: tufts of different size that lie across each other and lift off at the tips; the outline is ragged all round."""
    p = Part("style:messy"); r = np.random.default_rng(6); line = turned(both([(0, -62), (20, -60), (40, -50), (54, -30), (64, 0), (70, 16), (78, 12), (85, -10), (104, -10), (114, 20), (126, 40), (180, 48)])); C = Coat(line, lambda y: lerp(.06, .15, np.clip((y - .1) / .9, 0, 1))); L = Locks(); E = []
    for i, (a, b, z) in enumerate(((-30, -62, .10), (-26, -46, .30), (4, -30, .40), (-8, -12, .44), (22, 4, .47), (20, 22, .44), (34, 38, .38), (30, 53, .22), (52, 66, .02))): k = .15 + .03 * (i % 3 == 1); L.way([(a, .92, .13), (lerp(a, b, .55), .74, .17), (b, z, .07 + .03 * (i % 2))], [k * .7, k, k * .8, .016], .5, .025, r.uniform(.94, 1.06))  # fringe
    for row, (y, n, ln, up) in enumerate(((-.26, 7, .30, .16), (.10, 8, .34, .25), (.46, 8, .34, .29), (.76, 7, .32, .30))):
        for i in range(n):
            d = (i + .5 * (row % 2) + r.uniform(-.2, .2)) * 360 / n - 180
            if y - .24 < float(C.at(d)) or (abs(d) < 60 and y < .9): continue
            s = 1 if d > 0 else -1; k = r.uniform(.16, .23); e = on(d + s * r.uniform(0, 14) + r.uniform(-8, 8), y - ln * r.uniform(.6, 1.0), up * r.uniform(.75, 1.15) * (.42 if y < .3 and 55 < abs(d) < 118 else 1)); m = on(d + s * 3, y, .13); L.add([on(d - s * 4, min(1.06, y + .28), .08), m, e], [k * .8, k, .03], .6, .03, r.uniform(.9, 1.08)); E.append(e)
    for x, z, a, b in ((-.42, .22, -.22, .08), (-.12, .30, -.16, .14), (.20, .28, .10, .16), (.48, .16, .22, .08), (-.30, -.30, -.18, -.16), (.06, -.10, .12, -.04), (.40, -.36, .20, -.14)): q = A(x, float(1.10 - .30 * (x * x + z * z)), z); t = q + A(a, .27, b); L.add([q - A(a * .7, .06, b * .7), q + A(a * .2, .12, b * .2), t], [.20, .16, .03], .75, .04, 1.03); E.append(t)
    burns(L, .11, -.22, vol=.05); nape(L, C, r, 7, .17, .12, .06)
    done(p, C, L, (2300, 760, 270), keep=most(rim(C, .14, .6), tips(E, .13, .6)), lines=[i for i in range(len(L.L)) if i < 9 or i % 2], paint=L.paint(dark=.66, seam=.62)); p.save(); print("locks", len(L.L))


TOP = lambda a, y0, y1, lo, hi: (lambda y: lerp(lo, hi, np.clip((y - y0) / (y1 - y0), 0, 1)))
def top(x, z, off=.0): return SK.pull(A(x, 1.12 - .45 * (x * x + z * z), z), off, 16)
def sheaf(L, r, tips_, root, w, vol=.10, end=.035, sweep=.42, tip=.028, flat=.42):
    """The front hair: tips = [(degrees, height)], root(degrees) -> where that lock begins."""
    for b, z in tips_: a, y = root(b); k = w * r.uniform(.80, 1.22); L.way([(a, y, vol * .5), (lerp(a, b, sweep), lerp(y, z, .42), vol * 1.15), (b, z, end)], [k * .6, k, k * .85, tip], flat, .03, r.uniform(.94, 1.06))


def shaved(p, C, tris, h, tone):
    """The thin coat of a shaved head; further away it is a little thicker, because there the head itself has only a few corners."""
    for up, n in ((0, (tris[0], 0, 0)), (.028, (0, *tris[1:]))):
        c = C.vol; C.vol = lambda y: c(y) + up; K = Clay(); K.add(C.prim()); v = Vox((-1.3, -.8, -1.4), (1.3, 1.4, 1.3), h).clay(K); C.vol = c; v.cut(skull(-.04), .01); v.smooth(1); p.form(v, "thin", n, relax=1, dirt=0, tone=tone, keep=rim(C, .10, .7))


def crop():
    """Cropped, with a fringe of small tips and short tufts that stand up on the crown."""
    p = Part("style:crop"); r = np.random.default_rng(8); C = Coat(turned(both([(0, -48), (28, -47), (46, -42), (56, -28), (64, -8), (69, 12), (76, 14), (83, -8), (92, -14), (104, -10), (112, 18), (126, 38), (152, 46), (180, 48)])), TOP(0, .3, 1.0, .05, .10)); L = Locks()
    sheaf(L, r, ((-55, .25), (-39, .34), (-22, .37), (-6, .385), (11, .375), (27, .355), (42, .34), (56, .24)), lambda b: (b * .8, .95), .135, .09); n = len(L.L)
    skirt(L, C, r, [s * d for d in (80, 104, 128, 153) for s in (1, -1)] + [180], .82, .08, .18); burns(L, .09, -.14); nape(L, C, r); E = []
    for x, z, a, b, e in ((-.62, .10, -.12, .0, .15), (-.36, .24, -.10, .04, .16), (-.08, .10, -.03, .02, .20), (.22, .24, -.05, .04, .17), (.46, .08, .10, .0, .18), (.68, .02, .08, -.03, .13), (-.46, -.40, -.10, -.08, .17), (-.10, -.40, .03, -.10, .19), (.30, -.44, .08, -.08, .17), (-.24, -.80, -.06, -.14, .16), (.18, -.82, .05, -.14, .15)):
        q = top(x, z, .06); t = q + SK.normal(q) * e + A(a, .05, b); L.add([q - A(a, .10, b), q + SK.normal(q) * e * .4, t], [.20, .15, .028], .75, .06, 1.03); E.append(t)
    done(p, C, L, (1800, 580, 230), keep=most(rim(C), tips(E, .13, .8)), lines=(0, 2, 3, 5, 6, 8, 9, 11, 13, 15)); p.save()


def buzz():
    """A few millimetres of hair: the skin is seen through it."""
    p = Part("style:buzz"); C = Coat(turned(both([(0, -73), (18, -73), (38, -63), (52, -44), (62, -14), (68, 10), (76, 13), (83, -8), (92, -14), (104, -10), (112, 18), (126, 38), (152, 46), (180, 48)])), lambda y: .052 + 0 * y, thin=.55, soft=.10); shaved(p, C, (900, 320, 130), .024, lambda P: lerp(.76, .90, step(-.4, .8, P[:, 1]))); p.save()


def side():
    """A parting on the left of the picture; from there broad smooth locks over to the other side."""
    p = Part("style:side"); r = np.random.default_rng(5); line = turned([(-180, 48), (-126, 40), (-114, 20), (-104, -8), (-85, -8), (-78, 14), (-70, 16), (-64, -6), (-54, -32), (-48, -48), (-38, -58), (-20, -68), (0, -68), (20, -60), (40, -46), (54, -31), (64, -6), (70, 16), (78, 14), (85, -8), (104, -8), (114, 20), (126, 40), (180, 48)]); C = Coat(line, TOP(0, .15, 1.0, .05, .14), thin=.5); L = Locks()
    for (a, y), m, (b, z), k in (((-35, .72), (10, .80, .13), (57, .26), .17), ((-37, .80), (12, .92, .15), (63, .08), .18), ((-42, .88), (30, 1.00, .15), (78, .10), .19), ((-52, .95), (70, 1.02, .15), (98, .16), .20), ((-34, .70), (-8, .73, .11), (22, .60), .10)): L.way([(a, y, .10), m, (lerp(m[0], b, .55), lerp(m[1], z, .42), .10), (b, z, .035)], [k * .7, k, k, .03], .42, .035, r.uniform(.95, 1.06), 11)
    for (a, y), (b, z), k in (((-40, .74), (-60, .22), .13), ((-46, .84), (-78, .06), .15), ((-58, .94), (-100, .14), .17)): L.way([(a, y, .08), (lerp(a, b, .5), lerp(y, z, .4), .09), (b, z, .035)], [k * .7, k, .03], .42, .035, r.uniform(.95, 1.06))
    skirt(L, C, r, (118, 140, 162, 184, -118, -140, -160), .88, .11, .19); burns(L); nape(L, C, r); K = Clay(); K.add(C.prim(), 0); L.onto(K); K.cut(tube(np.vstack([on(-39, y, .15) for y in (.64, .74, .84, .92)] + [top(-.33, z, .16) for z in (.25, .0, -.2)]), [.04, .055, .05, .012]), .05)
    v = Vox((-1.45, -.95, -1.5), (1.45, 1.5, 1.4), .028).clay(K); v.cut(skull(-.05), .015); v.smooth(1); p.form(v, "hair", (1650, 560, 210), relax=1, dirt=.35, tone=L.paint(root=.78), keep=rim(C)); p.ribbons(K, L.strokes((0, 1, 2, 3, 5, 6, 7, 8, 10, 12, 13), K), .017, "light", off=.008, seg=6, wide_at=(.15, 1, .8, .1)); p.save()


def slick():
    """Combed back from the forehead over the crown down to the neck."""
    p = Part("style:slick"); r = np.random.default_rng(9); C = Coat(turned(both([(0, -77), (16, -76), (32, -72), (46, -56), (58, -26), (66, 8), (72, 15), (79, 12), (86, -10), (104, -10), (114, 20), (126, 42), (152, 50), (180, 52)])), TOP(0, .3, .95, .05, .16), thin=.65, soft=.16); L = Locks()
    for i, a in enumerate((-47, -32, -16, 0, 16, 32, 47)): x = math.sin(math.radians(a)) * .86; y = float(C.at(a)); L.add([on(a, y + .10, .06), on(a * .97, y + (.19 if abs(a) < 40 else .24), .14), top(x * .92, .34 - .2 * abs(x), .19), top(x * .96, -.28, .17), on(180 - a * 1.05, .58, .12), on(180 - a * .92, .0 - .05 * (i % 2), .06)], [.05, .15, .165, .17, .16, .03], .36, .035, r.uniform(.95, 1.06), 14)
    for s in (1, -1):
        for (a, y), (m, h), (b, z), k in (((61, .42), (95, .66), (140, .10), .15), ((70, .18), (100, .38), (140, -.18), .14)): L.way([(s * a, y, .03), (s * m, h, .09), (s * lerp(m, b, .6), lerp(h, z, .5), .09), (s * b, z, .035)], [k * .6, k, k, .03], .42, .035, r.uniform(.95, 1.06), 11)
    burns(L, .08); nape(L, C, r); done(p, C, L, (1650, 560, 210), lines=range(11), keep=rim(C), paint=L.paint(root=.92)); p.save()


def spiky():
    """Spikes of different length all over the top; the hairline has small soft tips."""
    p = Part("style:spiky"); r = np.random.default_rng(12); C = Coat(turned(both([(0, -62), (18, -62), (38, -54), (52, -38), (62, -14), (68, 14), (76, 16), (83, -8), (92, -14), (104, -10), (112, 18), (126, 38), (152, 46), (180, 48)])), TOP(0, .3, 1.0, .05, .09)); L = Locks()
    sheaf(L, r, ((-55, .28), (-38, .43), (-20, .50), (-3, .52), (14, .51), (31, .45), (48, .34)), lambda b: (b * .85, .92), .12, .07); skirt(L, C, r, [s * d for d in (78, 102, 128, 153) for s in (1, -1)] + [180], .62, .06, .17); burns(L, .09, -.16); nape(L, C, r); n0 = len(L.L)
    def spikes(n, w, seed, grow=1.0):
        q = np.random.default_rng(seed); out = []
        for i in range(n):
            y = 1 - (i + .5) / n * .70; d = i * 137.5 + q.uniform(-10, 10); s = math.sqrt(1 - y * y); u = A(s * math.sin(math.radians(d)), y, s * math.cos(math.radians(d)))
            if u[2] > .55 and u[1] < .55: continue
            e = SK.pull(u * 1.05 + A(0, .06, 0), 0.0, 16); m = u + A(0, .30, 0); m /= np.linalg.norm(m); k = grow * (.46 + .13 * q.uniform(-1, 1)); b = np.cross(m, A(0, 0, 1)) * q.uniform(-.07, .07); out.append(([e - m * .04, e + m * k * .5 + b, e + m * k + b * .4], w * q.uniform(.85, 1.15)))
        return out
    S = spikes(19, .215, 3); E = []
    for q, k in S: L.add(q, [k, k * .60, .03], 1.0, .035, 1.0, 7); E.append(q[2])
    K = Clay(); K.add(C.prim(), 0); L.onto(K); v = Vox((-1.75, -.95, -1.75), (1.75, 1.8, 1.6), .028).clay(K); v.cut(skull(-.05), .015); v.smooth(1); g = L.paint(root=.80, seam=.66); p.form(v, "hair", (2500, 820, 0), relax=1, dirt=.3, tone=g, keep=most(rim(C, .14, .6), tips(E, .26, .55)))
    B = Clay(); B.add(C.prim(), 0); M = Locks()
    for q, k in spikes(13, .27, 3, 1.08): M.add(q, [k, k * .6, .04], 1.0, .03, 1.0, 5)
    M.onto(B); v = Vox((-1.75, -.95, -1.75), (1.75, 1.8, 1.6), .036).clay(B); v.cut(skull(-.05), .015); v.smooth(1); p.form(v, "hair", (0, 0, 300), relax=1, dirt=.2, tone=M.paint(root=.8), keep=tips([q[2] for q, _ in spikes(13, .27, 3, 1.08)], .3, .6))
    p.ribbons(K, L.strokes([n0 + i for i in range(0, len(S), 2)] + [1, 3, 5, 8, 9, 12], K, a=.0, b=.8), .017, "light", off=.008, seg=4, wide_at=(.3, 1, .5, .1)); p.save(); print("spikes", len(S))


def curtain():
    """Parted in the middle: on both sides a smooth curtain from the parting past the eye to the cheek."""
    p = Part("style:curtain"); r = np.random.default_rng(4); C = Coat(turned(both([(0, -90), (8, -78), (20, -59), (34, -42), (48, -22), (58, 0), (65, 14), (72, 10), (80, 4), (88, -8), (104, -6), (114, 24)])), TOP(0, .0, 1.0, .07, .14), thin=.5); L = Locks()
    for s in (1, -1):
        for w, k in (([(2, .90, .06), (17, .74, .11), (36, .46, .11), (52, .14, .09), (62, -.24, .045)], .13), ([(4, .98, .11), (28, .84, .14), (52, .48, .13), (68, .04, .09), (73, -.20, .04)], .17), ([(8, 1.05, .13), (52, .92, .15), (76, .48, .13), (86, .10, .07)], .19), ([(30, 1.08, .13), (88, .92, .15), (104, .48, .12), (108, .06, .06)], .20), ([(150, 1.08, .12), (124, .90, .14), (128, .40, .12), (130, -.25, .06)], .21)): L.way([(s * a, y, o) for a, y, o in w], [k * .6, k, k, k * .8, .03], .42, .035, r.uniform(.95, 1.06), 12)
    skirt(L, C, r, (152, 180, -152), .95, .12, .20); nape(L, C, r); K = Clay(); K.add(C.prim(), 0); L.onto(K); K.cut(tube(np.vstack([on(0, y, .13) for y in (.80, .90, 1.0)] + [top(0, z, .16) for z in (.35, .1, -.15, -.35)]), [.05, .05, .045, .012]), .06)
    v = Vox((-1.45, -.95, -1.5), (1.45, 1.5, 1.4), .028).clay(K); v.cut(skull(-.05), .015); v.smooth(1); p.form(v, "hair", (1700, 560, 210), relax=1, dirt=.35, tone=L.paint(root=.80), keep=rim(C)); p.ribbons(K, L.strokes((0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 11), K), .017, "light", off=.008, seg=6, wide_at=(.15, 1, .8, .1)); p.save()


def bangs():
    """Short and smooth, with a full fringe of broad locks."""
    p = Part("style:bangs"); r = np.random.default_rng(7); C = Coat(turned(both([(0, -40), (24, -38), (42, -32), (52, -30), (60, -12), (68, 10), (73, 14), (80, 10), (86, -10), (95, -14), (106, -6), (114, 20), (126, 40), (152, 48), (180, 50)])), TOP(0, -.1, .8, .07, .12)); L = Locks()
    sheaf(L, r, ((-60, .08), (-44, .23), (-28, .29), (-11, .25), (7, .28), (24, .25), (40, .27), (57, .12)), lambda b: (b * .7, .98), .165, .11, .04); skirt(L, C, r, [s * d for d in (76, 97, 119, 141, 162) for s in (1, -1)] + [180], .94, .12, .20, 3, .02); burns(L, .09, -.16, vol=.05); nape(L, C, r, 7, .17, .05, .05)
    done(p, C, L, (1650, 560, 210), lines=(0, 1, 2, 3, 4, 5, 6, 8, 9, 11, 12, 14, 16)); p.save()


def undercut():
    """Shaved sides through which the skin is seen; long hair on top, combed over to the right of the picture."""
    p = Part("style:undercut"); r = np.random.default_rng(6); C = Coat(turned(both([(0, -70), (18, -70), (38, -60), (52, -42), (62, -14), (68, 13), (76, 15), (83, -8), (92, -14), (104, -10), (112, 18), (126, 38), (152, 46), (180, 48)])), lambda y: .052 + 0 * y, thin=.55, soft=.10); shaved(p, C, (640, 220, 90), .026, lambda P: lerp(.90, 1.0, step(-.4, .6, P[:, 1])))
    M = Coat([(-180, .62), (-140, .68), (-95, .74), (-60, .72), (-44, .66), (-28, .70), (-8, .72), (12, .69), (28, .60), (42, .46), (56, .30), (70, .36), (95, .52), (140, .58), (180, .62)], TOP(0, .5, 1.05, .09, .17), soft=.08, thin=.75, round_=5); L = Locks()
    for (a, y), m, (b, z), k in (((-42, .72), (2, .86, .17), (52, .27), .16), ((-50, .76), (14, 1.0, .20), (62, .34), .17), ((-66, .79), (60, 1.06, .20), (76, .42), .18), ((-92, .80), (110, 1.06, .20), (96, .52), .18), ((-120, .78), (140, 1.02, .18), (122, .56), .18), ((-150, .74), (175, .90, .16), (152, .58), .17)): L.way([(a, y, .07), (lerp(a, m[0], .5) if abs(a) < 80 else a + 8, lerp(y, m[1], .75), .15), m, (lerp(m[0], b, .6), lerp(m[1], z, .5), .14), (b, z, .07)], [k * .6, k, k * 1.05, k, .03], .42, .045, r.uniform(.95, 1.07), 12)
    K = Clay(); K.add(M.prim(), 0); L.onto(K); v = Vox((-1.45, -.1, -1.5), (1.45, 1.6, 1.45), .028).clay(K); v.cut(skull(-.05), .015); v.smooth(1); p.form(v, "hair", (1250, 420, 160), relax=1, dirt=.3, tone=L.paint(root=.82), keep=rim(M, .12, .6)); p.ribbons(K, L.strokes(range(6), K, a=.1, b=.9, n=8) + L.strokes((1, 2, 3), K, a=.2, b=.85, n=8, side=-.4), .018, "light", off=.008, seg=8, wide_at=(.15, 1, .8, .1)); p.save()


def mullet():
    """Tousled and short in front, long in the neck."""
    p = Part("style:mullet"); r = np.random.default_rng(15); C = Coat(turned(both([(0, -54), (16, -52), (34, -48), (50, -38), (60, -12), (67, 16), (74, 14), (82, -8), (96, -12), (106, 4), (114, 40), (126, 56), (180, 56)]), neck=None), TOP(0, .1, 1.0, .06, .15)); L = Locks(); E = []
    sheaf(L, r, ((-58, .14), (-41, .32), (-25, .36), (-5, .45), (12, .38), (30, .42), (44, .28), (58, .14)), lambda b: (b * .75, .95), .155, .13, .05); n = len(L.L)
    for row, (y, m, ln, up) in enumerate(((.26, 7, .34, .19), (.62, 8, .34, .24))):
        for i in range(m):
            d = 64 + (i + .4 * row) * 232 / (m - 1 + .4); d = d if d < 180 else d - 360; s = 1 if d > 0 else -1; k = r.uniform(.17, .23); e = on(d + s * r.uniform(0, 10), y - ln * r.uniform(.7, 1.0), up * r.uniform(.8, 1.15)); L.add([on(d - s * 3, y + .30, .09), on(d + s * 2, y, .13), e], [k * .8, k, .03], .6, .03, r.uniform(.92, 1.07)); E.append(e)
    for x, z, a, b in ((-.42, .16, -.20, .06), (-.12, .26, -.14, .10), (.20, .24, .10, .12), (.48, .12, .20, .04), (-.30, -.34, -.16, -.14), (.06, -.12, .10, -.04), (.40, -.38, .18, -.12)): q = top(x, z); t = q + A(a, .23, b); L.add([q - A(a * .7, .06, b * .7), q + A(a * .2, .11, b * .2), t], [.20, .16, .03], .75, .04, 1.03); E.append(t)
    burns(L, .09, -.18, vol=.05); RX, RZ = (lambda y: np.interp(y, (-1.3, -.6, 0), (.76, .81, .98))), (lambda y: -np.interp(y, (-1.3, -.6, 0), (.74, .84, 1.06)))
    for i in range(9):  # the long hair in the neck: broad locks beside each other, uneven at the end
        a = math.radians(107 + i * 146 / 8); lo = -1.18 - .16 * (i % 2) - r.uniform(0, .10); at = lambda y, f=1.0: A(RX(y) * math.sin(a) * f, y, RZ(y) * abs(math.cos(a)) ** .8 * f); L.add([at(.25), at(-.15, 1.03), at(-.6, 1.02), at(-.95), at(lo, 1.02 + .03 * (i % 2))], [.16, .20, .20, .15, .03], .42, .05, r.uniform(.92, 1.06), 11)
    K = Clay(); K.add(C.prim(), 0); L.onto(K); v = Vox((-1.65, -1.45, -1.7), (1.65, 1.7, 1.45), .030).clay(K); v.cut(skull(-.05), .015); v.smooth(1); p.form(v, "hair", (2500, 780, 280), relax=1, dirt=.3, tone=L.paint(dark=.66, seam=.64), keep=most(rim(C, .14, .5), tips(E, .13, .5), lambda P: step(-.95, -1.15, P[:, 1]) * .5))
    p.ribbons(K, L.strokes([i for i in range(len(L.L)) if i < 8 or i % 2], K), .017, "light", off=.008, seg=5, wide_at=(.15, 1, .8, .1)); p.save()


def receding():
    """The hair has gone back at both temples, a tongue is left in the middle; flat, combed back."""
    p = Part("style:receding"); r = np.random.default_rng(3); C = Coat(turned(both([(0, -83), (9, -84), (17, -92), (28, -98), (38, -92), (48, -70), (57, -38), (64, 4), (70, 15), (78, 12), (85, -8), (104, -8), (114, 20), (126, 38), (180, 47)])), TOP(0, .0, .6, .05, .065), thin=.4, soft=.12); L = Locks()
    for x, z0 in ((-.10, .56), (.11, .54), (-.40, .22), (.40, .22)): L.add([top(x, z0, .04), top(x * 1.1, z0 - .35, .07), top(x * 1.3, -.40, .08), on(180 - math.copysign(20 + 60 * abs(x), x), .50, .06)], [.06, .13, .17, .03], .36, .03, r.uniform(.95, 1.05), 10)
    for s in (1, -1):
        for w, k in (([(47, .78, .03), (62, .66, .06), (84, .30, .06), (92, .12, .03)], .15), ([(62, .30, .03), (72, .14, .05), (77, -.14, .02)], .10), ([(66, .92, .05), (94, .74, .07), (110, .30, .06), (118, -.18, .03)], .18)): L.way([(s * a, y, o) for a, y, o in w], [k * .6, k, k, .03], .36, .035, r.uniform(.95, 1.06), 10)
    skirt(L, C, r, (134, 157, 180, -157, -134), .72, .07, .18); nape(L, C, r); done(p, C, L, (1500, 520, 200), lines=(0, 1, 2, 3, 4, 6, 7, 9, 10, 12, 14), keep=rim(C, .14, .8)); p.save()


def pixie():
    """Short and soft: from a parting on the right of the picture the fringe sweeps over; pointed locks in front of the ears."""
    p = Part("style:pixie"); r = np.random.default_rng(11); C = Coat(turned([(-180, 54), (-152, 50), (-126, 40), (-112, 22), (-100, 4), (-90, -4), (-80, 16), (-72, 22), (-64, 8), (-54, -18), (-40, -38), (-22, -49), (-4, -55), (14, -64), (32, -60), (48, -43), (58, -20), (66, 6), (74, 18), (82, 4), (92, -6), (104, -2), (114, 20), (126, 40), (152, 50), (180, 54)]), TOP(0, .1, 1.0, .06, .15)); L = Locks()
    for (a, y), (b, z), k in (((26, .84), (6, .54), .13), ((26, .88), (-16, .46), .16), ((25, .92), (-34, .36), .17), ((24, .97), (-50, .20), .18), ((20, 1.02), (-65, -.02), .18), ((28, .84), (44, .44), .13), ((32, .92), (58, .20), .16)): L.way([(a, y, .11), (lerp(a, b, .42), lerp(y, z, .32), .15), (lerp(a, b, .8), lerp(y, z, .72), .11), (b, z, .04)], [k * .6, k, k * .95, .028], .44, .03, r.uniform(.95, 1.06), 11)
    for s, low in ((-1, -.42), (1, -.34)): L.way([(s * 58, .52, .11), (s * 70, .20, .08), (s * 77, -.10, .05), (s * 77, low, .025)], [.13, .15, .11, .022], .42, .04, 1.0)
    skirt(L, C, r, [s * d for d in (88, 112, 136, 159) for s in (1, -1)] + [180], .92, .13, .20); nape(L, C, r, 7, .17, .10, .05); T = [(.05, .05, -.10, -.02), (-.25, -.30, -.12, -.08), (.28, -.32, .06, -.12)]; E = []
    for x, z, a, b in T: q = top(x, z, .08); t = q + SK.normal(q) * .15 + A(a, 0, b); L.add([q - A(a, .08, b), q + A(0, .05, 0), t], [.18, .14, .03], .7, .05, 1.03); E.append(t)
    done(p, C, L, (1800, 580, 220), lines=(0, 1, 2, 3, 4, 5, 6, 9, 10, 12, 14, 16), keep=most(rim(C), tips(E))); p.save()


if __name__ == "__main__":
    t = __import__("time").time()
    for a in sys.argv[sys.argv.index("--") + 1:]: globals()[a](); print(a, round(__import__("time").time() - t), "s")
