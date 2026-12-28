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


def turned(line, k=7):
    """The drawing's hairline (degrees, y down) as heights here; at the temples a little further back, as the drawing does it from the side."""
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
        def f(x, y, z): e = s.over(x, y, z); return smax(S(x, y, z) - s.vol(y) * lerp(s.thin, 1, step(0, s.soft, e)), -e * .8, s.k)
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


def rim(coat, w=.16, a=.8): return lambda P: step(w, w * .4, np.abs(coat.over(P[:, 0], P[:, 1], P[:, 2]))) * a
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
        h = float(coat.at(d)); t = y0 + r.uniform(-.06, .06); k = w * r.uniform(.8, 1.25); m = lerp(t, h, .5); e = h + end + r.uniform(-rnd, rnd) * .4; L.way([(d * .86, t, vol), (d + lean * .4, m, vol * .85), (d + lean, e, lift)], [k * .7, k, k * .75, .03], .42, .04, r.uniform(.92, 1.05))


def burns(L, w=.10, low=-.20, d=76, vol=.03):
    """The hair in front of the ears."""
    for s in (1, -1): L.way([(s * (d - 9), .42, vol + .03), (s * (d - 2), .12, vol), (s * d, low, vol - .01)], [w, w, .025], .45, .05, 1.0)
def nape(L, coat, r, n=7, w=.15, low=.07, vol=.03):
    """Soft ends of different length in the neck."""
    for i in range(n): d = 118 + i * 124 / (n - 1); h = float(coat.at(d if d < 180 else d - 360)); L.way([(d, h + .36, vol + .03), (d + 2, h + .14, vol + .02), (d + 5, h - low * r.uniform(.6, 1.4), vol - .005)], [w * .8, w, .03], .4, .05, r.uniform(.92, 1.05))


SWEPT = turned([(-180, 52), (-152, 50), (-126, 42), (-112, 20), (-104, -10), (-92, -14), (-83, -8), (-76, 19), (-68, 17), (-62, -10), (-53, -38), (-40, -48), (-20, -56), (0, -64), (20, -72), (38, -66), (52, -46), (62, -14), (68, 17), (76, 19), (83, -8), (92, -14), (104, -10), (112, 20), (126, 42), (152, 50), (180, 52)])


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
        u = i / (n - 1) * 2 - 1; x = u * .60; h = 1.47 - .17 * u * u + .05 * (i % 2) + .03 * u; b = .85 - .22 * u * u
        L.add([(x * .92, .66 + .02 * (i % 2), b - .10), (x * 1.02 - .03, .92, b + .03), (x * 1.06, h - .17, b + .01), (x * 1.04 + .06, h, b - .24), (x * 1.0 + .10, h - .07, b - .62), (x * .92 + .08, 1.17 - .10 * u * u, b - 1.10), (x * .74 + .04, .92, b - 1.52)], [.11, .18, .20, .20, .19, .17, .04], .80, .035, 1 + .04 * (-1) ** i, 14)
    B = Clay(); B.add(C.prim(), 0); B.add(ell((.02, 1.02, .22), (.66, .30, .62)), .14); S = Locks(); burns(S); skirt(S, C, r, [s * d for d in (100, 126, 152) for s in (1, -1)] + [180], .70, .05, .18, lift=.02); nape(S, C, r); [L.L.append((q[0], q[1], .22, .05, q[4])) for q in S.L]; L.onto(B)
    v = Vox((-1.4, -.9, -1.45), (1.4, 1.75, 1.35), .028).clay(B); v.cut(skull(-.05), .015); v.smooth(1); g = L.paint(dark=.68, seam=.62, root=.80)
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
            s = 1 if d > 0 else -1; k = r.uniform(.16, .23); e = on(d + s * r.uniform(0, 14) + r.uniform(-8, 8), y - ln * r.uniform(.6, 1.0), up * r.uniform(.75, 1.15)); m = on(d + s * 3, y, .13); L.add([on(d - s * 4, min(1.06, y + .28), .08), m, e], [k * .8, k, .03], .6, .03, r.uniform(.9, 1.08)); E.append(e)
    for x, z, a, b in ((-.42, .22, -.22, .08), (-.12, .30, -.16, .14), (.20, .28, .10, .16), (.48, .16, .22, .08), (-.30, -.30, -.18, -.16), (.06, -.10, .12, -.04), (.40, -.36, .20, -.14)): q = A(x, float(1.10 - .30 * (x * x + z * z)), z); t = q + A(a, .27, b); L.add([q - A(a * .7, .06, b * .7), q + A(a * .2, .12, b * .2), t], [.20, .16, .03], .75, .04, 1.03); E.append(t)
    burns(L, .11, -.22, vol=.05); nape(L, C, r, 7, .17, .12, .06)
    done(p, C, L, (2300, 760, 270), keep=most(rim(C, .14, .6), tips(E, .13, .6)), lines=[i for i in range(len(L.L)) if i < 9 or i % 2], paint=L.paint(dark=.66, seam=.62)); p.save(); print("locks", len(L.L))


if __name__ == "__main__":
    t = __import__("time").time()
    for a in sys.argv[sys.argv.index("--") + 1:]: globals()[a](); print(a, round(__import__("time").time() - t), "s")
