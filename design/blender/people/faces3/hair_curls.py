# Short curls, coils, round afro, high-top, perm. blender -b --python hair_curls.py -- curly coily afro hightop perm
# Every style is ONE closed form over the skull (Coat: hairline all round, thickness) with a calm outline. On it lie tufts of several sizes, sunk in deeply, so that they are curls in one head of hair and not balls;
# light and shade are painted for each tuft and for its valleys; a few drawn curls lie on the lit side.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hair_short import *
MID = A(0, .10, -.08)
_P2 = Part


class Part(_P2):
    """Rounded a little more than usual (nobody sees it), so that the file stays small."""
    def save(s):
        for L in s.lv.values():
            for e in L:
                n = np.round(np.asarray(e["N"]) * 7) / 7; e["N"] = n; e["P"] = np.round(np.asarray(e["P"]) * 128) / 128 if e["S"][0] != 1 else np.asarray(e["P"]); e["U"] = np.round(np.asarray(e["U"]) * 8) / 8; e["A"] = np.round(np.asarray(e["A"]) * 17) / 17
        super().save()


class Field(Clay):
    """The finished grid as clay: asking it is quick however many tufts it holds."""
    def __init__(s, v): s.v = v
    def __call__(s, x, y, z): x, y, z = np.broadcast_arrays(x, y, z); return s.v.sample(s.v.d, np.stack([x.ravel(), y.ravel(), z.ravel()], 1)).reshape(x.shape)


def line_(h=0, s=0, n=0):
    """The drawing's hairline for short hair (js: LINE). h: higher forehead, s: longer sideburns, n: lower nape."""
    return both([(0, -70 - h), (18, -70 - h), (38, -60 - h * .8), (52, -42 - h * .4), (62, -14), (68, 14 + s), (76, 16 + s), (83, -8), (92, -14), (104, -10), (112, 18), (126, 38 + n), (152, 46 + n), (180, 48 + n)])


def spots(V, coat, sizes, seed=1, gap=.62, n=5000, inside=.05, ok=None):
    """Places for the tufts, spread like the seeds of a sunflower but in no order: first the large ones, then smaller ones in what is left. sizes: [(radius, at most so many)]. Returns [(place, direction, radius)]."""
    i = np.arange(n); r = np.random.default_rng(seed); u = 1 - 2 * (i + .5) / n; a = i * 2.39996; s = np.sqrt(1 - u * u); q = V.pull(MID + np.stack([s * np.sin(a), u, s * np.cos(a)], 1) * 1.9, 0, 40); o = coat.over(q[:, 0], q[:, 1], q[:, 2]); g = (np.abs(V(*q.T)) < .02) & (o > inside)
    if ok is not None: g &= ok(q)
    q = q[g][r.permutation(int(g.sum()))]; N = V.normal(q); L = []
    for k, most_ in sizes:
        m = 0
        for p, d in zip(q, N):
            if m >= most_: break
            if L and (np.linalg.norm(np.array([x[0] for x in L]) - p, axis=1) < (np.array([x[2] for x in L]) + k) * gap).any(): continue
            L.append((p, d, k)); m += 1
    return L


def edge(V, coat, gap, r, up=.0, seed=2, vary=.2):
    """Tufts along the hairline all round, evenly: the soft scalloped rim."""
    g = np.arange(-180, 180.0, 2); h = coat.at(g); p = V.pull(on(g, h + up), 0); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([p, p[:1]]), axis=0), axis=1))]); n = max(3, round(d[-1] / gap)); t = (np.arange(n) + .5) / n * d[-1]; R = np.random.default_rng(seed); Q = np.stack([np.interp(t, d, np.append(p[:, i], p[0, i])) for i in range(3)], 1); N = V.normal(Q); return [(q, m, r * R.uniform(1 - vary, 1 + vary)) for q, m in zip(Q, N)]


def lumps(C, L, sink=.45, k=.045, long_=1.18, seed=3, tilt=50, thick=1.0):
    """Puts the tufts into the clay: longish, each lying askew in its own way. Returns [(middle, radius)] for the painter."""
    g = np.random.default_rng(seed); M = []
    for q, n, r in L:
        u = np.cross(A(0, 1, 0), n); u /= np.linalg.norm(u) + 1e-9; w = np.cross(n, u); t = math.radians(g.uniform(-tilt, tilt)); e = g.uniform(1, long_); R = np.stack([u * math.cos(t) + w * math.sin(t), w * math.cos(t) - u * math.sin(t), n], 1); c = q - n * r * sink; C.add(ell(c, (r / e ** .5, r * e ** .5, r * thick), R), k); M.append((c, r))
    return M


def painted(V, L, amp, dark=.60, light=1.08, seam=.66, low=.62, side=.0):
    """Light and shade: each tuft lit from above left, its valley darker (low: how dark the ground between the tufts is), the whole head darker below and on its right side."""
    f = clumps(L, dark=dark, light=light, seam=seam)
    def g(P): h = step(-.25 * amp, .75 * amp, V(*P.T)); n = V.normal(P); return f(P) * lerp(low, 1.04, h) * lerp(1 - side, 1, step(-.7, .5, n @ A(-.45, .75, .35)))
    return g


def drawn(p, F, L, w=.024, k=(.44, .56), levels=(1,), seg=5, seed=5, off=.012, every=1, big=0, turn=230):
    """Drawn curls (an open C each) on the tufts, looking all ways."""
    r = np.random.default_rng(seed); S = []
    for i, (q, n, R) in enumerate(L):
        if R < big or (i % every and not (n[2] > .45 and q[1] > .55 and len(levels) and levels[0] == 1 and i % 3)): continue
        a = F.pull(q + n * .1, 0, 12); t = r.uniform(20, 90) + (180 if i % 3 == 0 else 0); s = 1 if i % 2 else -1; S.append(cee(a, F.normal(a), R * r.uniform(*k), t, t + s * turn))
    S = [x for x in S if np.abs(F(*F.pull(x, 0, 12).T)).max() < .02]; p.ribbons(F, S, w, "light", off=off, seg=seg, levels=levels, wide_at=(.3, .9, 1, .8, .15)); return len(S)


def grid(C, h=.026, lo=(-1.5, -1.0, -1.55), hi=(1.5, 1.7, 1.5), cut=-.05, smooth=1): v = Vox(lo, hi, h).clay(C); v.cut(skull(cut), .015); v.smooth(smooth); return v


def far(p, V, X, r, sink=.74, n=260, calm=2, h=.045, lo=(-1.75, -1.1, -1.8), hi=(1.75, 1.85, 1.6), ok=None, tone=None):
    """Far away: the same outline with few low tufts, light and shade as a whole."""
    C = Clay(); C.add(V.p[0][0], 0); [C.add(*q[:2]) for q in V.p[1:]]; T = spots(V, X, [(r, 60)], 5, .66, inside=.12, ok=ok); M = lumps(C, T, sink, .10, 1.1); v = Vox(lo, hi, h).clay(C); v.cut(skull(-.05), .015); v.smooth(calm); F = Field(v); f = painted(V, M, .06, .80, 1.05, .86, .88, .16); p.form(v, "hair", (0, 0, n), relax=calm, dirt=.1, tone=f if tone is None else lambda P: tone(P, f(P)))


def curly():
    """Short loose curls: large tufts on the crown, smaller ones at the sides; ears and nape are free."""
    p = Part("style:curly"); X = Coat(turned(line_(-10, 0), neck=-3), lambda y: lerp(.040, .165, np.clip((y - .1) / .85, 0, 1)), soft=.20, thin=.45); V = Clay(); V.add(X.prim(), 0)
    def build(sizes, rim_, sink, k, h):
        C = Clay(); C.add(V.p[0][0], 0); E = edge(V, X, *rim_); T = spots(V, X, sizes, 4, .62, inside=.19); M = lumps(C, T, sink, k, 1.12) + lumps(C, E, .30, k * .7, 1.1, 6, tilt=20); return grid(C, h), T, E, M
    v, T, E, M = build([(.31, 9), (.265, 26), (.21, 40)], (.29, .150, .045), .40, .04, .026); F = Field(v); p.form(v, "hair", (2200, 0, 0), relax=1, dirt=.15, tone=painted(V, M, .15, .72, 1.06, .80, .78, .14), keep=rim(X, .16, .4))
    n = drawn(p, F, [t for t in T if t[2] > .2], .026, (.42, .52), every=2, seg=7, off=.008, seed=7)
    v, T, E, M = build([(.27, 16), (.22, 40)], (.30, .14, .03), .46, .05, .035); F = Field(v); p.form(v, "hair", (0, 720, 0), relax=1, dirt=.15, tone=painted(V, M, .13, .74, 1.06, .82, .78, .14)); drawn(p, F, T, .030, (.42, .5), (2,), 3, every=4); far(p, V, X, .33, .46, 270, 1); p.save(); print("curls drawn", n)


def coily():
    """Short dense coils: small and even, close to the head, a clear soft hairline."""
    p = Part("style:coily"); X = Coat(turned(line_(-6, 2), neck=-2), lambda y: lerp(.035, .13, np.clip((y - .1) / .9, 0, 1)), soft=.16, thin=.5); V = Clay(); V.add(X.prim(), 0)
    C = Clay(); C.add(V.p[0][0], 0); E = edge(V, X, .135, .074, .02, vary=.1); T = spots(V, X, [(.112, 400)], 7, .70, inside=.10); M = lumps(C, T, .40, .018, 1.05) + lumps(C, E, .30, .018, 1.05, 6); v = grid(C, .021, hi=(1.45, 1.45, 1.4)); F = Field(v); print("coils", len(T), len(E))
    p.form(v, "hair", (1950, 0, 0), relax=1, dirt=.1, tone=painted(V, M, .065, .76, 1.08, .84, .72, .12), keep=rim(X, .12, .3)); cees(p, F, [t for i, t in enumerate(T) if i % 2], .016, .055)
    C = Clay(); C.add(V.p[0][0], 0); T = spots(V, X, [(.17, 200)], 7, .66, inside=.12); M = lumps(C, T, .50, .03, 1.05) + lumps(C, edge(V, X, .21, .10, .03), .32, .03, 1.05, 6); v = grid(C, .035); F = Field(v); p.form(v, "hair", (0, 700, 0), relax=1, dirt=.1, tone=painted(V, M, .07, .78, 1.08, .84, .78, .12)); cees(p, F, T[::3], .024, .07, (2,), 2); far(p, V, X, .22, .70); p.save()


def cees(p, F, T, w, r, levels=(1,), seg=3, seed=8):
    """Small light arcs, one on a coil, nearly all open to the same side: the drawing's pattern for coils."""
    g = np.random.default_rng(seed); S = []
    for q, n, _ in T: a = F.pull(q + n * .1, 0, 12); t = g.uniform(-15, 15); S.append(cee(a, F.normal(a), r, 215 + t, 45 + t))
    p.ribbons(F, S, w, "light", off=.010, seg=seg, levels=levels, wide_at=(.35, 1, 1, .35))


def afro():
    """A round soft cloud, even all round, down to the jaw behind the ears; over the forehead and at the temples it begins at the hairline and swells."""
    line = turned(both([(0, -68), (18, -68), (38, -58), (52, -40), (62, -16), (68, 2), (76, 0), (83, -14), (92, -16), (100, -4), (106, 20), (114, 42), (126, 50), (152, 54), (180, 55)]), 4, None); p = Part("style:afro"); X = Coat(line, lambda y: 0 * y + .4)
    # the cloud: nearly a ball, a little squarer, its middle above and behind the middle of the head; in front it stands only a little over the forehead
    def cloud(x, y, z): n = 2.0 + .45 * step(.3, -.2, y); q = (np.abs(x / (1.41 - .10 * step(.15, -.5, y))) ** n + np.abs((y - .24) / np.where(y > .24, 1.29, .84)) ** n + np.abs((z + .30) / np.where(z > -.30, 1.27, 1.16)) ** n) ** (1 / n); return (q - 1) * .95
    def body(x, y, z): return smax(cloud(x, y, z), -X.over(x, y, z) * .75, .16 + .10 * step(.1, -.3, y))
    V = Clay(); V.add(Prim(body, (-1.6, -1.0, -1.7), (1.6, 1.75, 1.3)), 0); B = ((-1.75, -1.1, -1.8), (1.75, 1.85, 1.5)); ok = lambda q: np.linalg.norm(q - A(0, .1, 0), axis=1) > 1.12; f0 = SK
    def build(sizes, rim_, sink, k, h):
        C = Clay(); C.add(V.p[0][0], 0); T = spots(V, X, sizes, 9, .62, inside=.10, ok=ok, n=9000); M = lumps(C, T, sink, k, 1.10) + lumps(C, edge(V, X, *rim_), .35, k * .6, 1.08, 6); return grid(C, h, *B), T, M
    v, T, M = build([(.26, 30), (.21, 80), (.155, 90)], (.20, .10, .035), .47, .05, .030); F = Field(v); p.form(v, "hair", (2150, 0, 0), relax=1, dirt=.12, tone=painted(V, M, .10, .76, 1.06, .84, .80, .16), keep=rim(X, .14, .4)); drawn(p, F, [t for t in T if t[2] > .2], .024, (.44, .58), every=3, seg=6)
    v, T, M = build([(.29, 80)], (.28, .13, .03), .60, .06, .04); F = Field(v); p.form(v, "hair", (0, 740, 0), relax=1, dirt=.12, tone=painted(V, M, .11, .78, 1.06, .84, .82, .16)); drawn(p, F, T, .030, (.36, .46), (2,), 3, every=5); far(p, V, X, .34, .74, ok=ok); p.meta = dict(ramp=84); p.save()  # ramp: under a hat it comes out slowly below the brim


def hightop():
    """Clipped sides and nape, on top a block with a flat top, a little wider above; fine coils on the block."""
    p = Part("style:hightop"); X = Coat(turned(line_(-2, 2)), lambda y: lerp(.040, .060, np.clip((y - .2) / .5, 0, 1)), soft=.10, thin=.5)
    def block(x, y, z): t = np.clip((y - .60) / 1.0, 0, 1); a, b = .80 + .055 * t, .82 + .03 * t; q = (np.abs(x / a) ** 4.5 + np.abs((z + .03) / b) ** 4.5) ** (1 / 4.5); return smax((q - 1) * .80, np.maximum(y - 1.585 - .02 * (1 - q * q), .62 - y), .09)
    W = Prim(block, (-1.0, .5, -1.0), (1.0, 1.75, 1.0)); V = Clay(); V.add(X.prim(), 0); V.add(W, .05); up = lambda q: (q[:, 1] > .84) & (W(*q.T) < .02)
    def build(sizes, sink, k, h): C = Clay(); C.add(V.p[0][0], 0); C.add(W, .05); T = spots(V, X, sizes, 11, .68, inside=.05, ok=up); M = lumps(C, T, sink, k, 1.1); return grid(C, h, hi=(1.4, 1.85, 1.4)), T, M
    v, T, M = build([(.115, 400)], .45, .02, .022); F = Field(v); print("coils", len(T)); top = lambda P: step(.74, .86, P[:, 1]); f = painted(V, M, .06, .76, 1.08, .84, .72, .12); comb = lambda P: lerp(.80, .98, .5 + .5 * np.sin(np.degrees(angle(P[:, 0], P[:, 2])) * .5)) * lerp(1.0, .80, step(.45, .80, P[:, 1]))
    p.form(v, "hair", (2000, 0, 0), relax=1, dirt=.2, tone=lambda P: lerp(comb(P), f(P), top(P)), keep=rim(X, .12, .35)); cees(p, F, [t for i, t in enumerate(T) if i % 2], .016, .055)
    v, T, M = build([(.18, 200)], .62, .03, .035); F = Field(v); g = painted(V, M, .05, .74, 1.08, .8, .7); p.form(v, "hair", (0, 720, 0), relax=1, dirt=.2, tone=lambda P: lerp(comb(P), g(P), top(P))); cees(p, F, T[::3], .024, .07, (2,), 2); V.add(Coat(turned(line_(-2, 2)), lambda y: .085, soft=.10, thin=.9).prim(), .02); far(p, V, X, .22, .80, ok=up, tone=lambda P, f: lerp(comb(P), f, top(P))); p.save()


def perm():
    """A set perm: rolls of one size in rows round the head, each row shifted by half a roll; full at the sides, over the ears, short in the nape."""
    line = turned(both([(0, -62), (18, -62), (36, -54), (50, -38), (60, -10), (66, 14), (72, 24), (82, 27), (96, 29), (110, 38), (126, 48), (180, 54)]), 6, None); p = Part("style:perm"); X = Coat(line, lambda y: lerp(.15, .165, np.clip((y + .2) / 1.2, 0, 1)), soft=.24, thin=.45, k=.06); V = Clay(); V.add(X.prim(), 0)
    def build(rows, r, long_, sink, k, h, rim_):
        C = Clay(); C.add(V.p[0][0], 0); T = []; M = []; g = np.random.default_rng(3)
        for j, el in enumerate(rows):
            a = np.arange(0, 360, 2.0); e = math.radians(el); q = V.pull(MID + np.stack([math.cos(e) * np.sin(np.radians(a)), np.full(len(a), math.sin(e)), math.cos(e) * np.cos(np.radians(a))], 1) @ rot(-9, 0, 5).T * 1.8, 0, 40); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([q, q[:1]]), axis=0), axis=1))]); n = max(1, round(d[-1] / (2 * r * long_ * .86))); t = (np.arange(n) + (j % 2) / 2) / n * d[-1]; Q = np.stack([np.interp(t, d, np.append(q[:, i], q[0, i])) for i in range(3)], 1); N = V.normal(Q); o = X.over(*Q.T)
            for i in range(n):
                if o[i] < r * .7: continue
                u = np.cross(A(0, 1, 0), N[i]) if el < 85 else A(1, 0, 0); u /= np.linalg.norm(u) + 1e-9; w = np.cross(N[i], u); s = math.radians(g.uniform(-9, 9)); x = u * math.cos(s) + w * math.sin(s); y = np.cross(N[i], x); c = Q[i] - N[i] * r * sink; m = r * g.uniform(.95, 1.06); C.add(ell(c, (m * long_, m, m), np.stack([x, y, N[i]], 1)), k); T.append((Q[i], N[i], m)); M += [(c - x * m * .35, m), (c + x * m * .35, m)]
        E = edge(V, X, *rim_); M += lumps(C, E, .35, k, 1.15, 6, tilt=15); return grid(C, h), T, M
    v, T, M = build((76, 54, 34, 14, -6, -26), .195, 1.30, .36, .05, .026, (.29, .145, .04)); F = Field(v); print("rolls", len(T)); p.form(v, "hair", (2150, 0, 0), relax=1, dirt=.2, tone=painted(V, M, .14, .68, 1.08, .76, .74, .12), keep=rim(X, .16, .4)); drawn(p, F, T, .026, (.52, .62), seg=6, every=2, turn=240, off=.008)
    v, T, M = build((74, 42, 13, -12), .22, 1.3, .36, .03, .035, (.34, .14, .03)); F = Field(v); p.form(v, "hair", (0, 740, 0), relax=1, dirt=.3, tone=painted(V, M, .13, .70, 1.08, .76, .72, .12)); drawn(p, F, T, .030, (.45, .52), (2,), 3, every=3); far(p, V, X, .31, .40, 280, 1); p.meta = dict(ears=1); p.save()


if __name__ == "__main__":
    t = __import__("time").time()
    for a in sys.argv[sys.argv.index("--") + 1:]: globals()[a](); print(a, round(__import__("time").time() - t), "s", flush=True)
