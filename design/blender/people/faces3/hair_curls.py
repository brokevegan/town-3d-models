# Short curls, coils, round afro, high-top, perm. blender -b --python hair_curls.py -- curly coily afro hightop perm
# Every style is ONE closed form over the skull (Coat: hairline all round, thickness) with a calm outline. On it lie tufts of several sizes, sunk in deeply, so that they are curls in one head of hair and not balls;
# light and shade are painted for each tuft and for its valleys; a few drawn curls lie on the lit side.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hair_short import *
MID = A(0, .10, -.08)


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
        if R < big or i % every: continue
        a = F.pull(q + n * .1, 0, 12); t = r.uniform(20, 90) + (180 if i % 3 == 0 else 0); s = 1 if i % 2 else -1; S.append(cee(a, F.normal(a), R * r.uniform(*k), t, t + s * turn))
    S = [x for x in S if np.abs(F(*F.pull(x, 0, 12).T)).max() < .02]; p.ribbons(F, S, w, "light", off=off, seg=seg, levels=levels, wide_at=(.3, .9, 1, .8, .15)); return len(S)


def grid(C, h=.026, lo=(-1.5, -1.0, -1.55), hi=(1.5, 1.7, 1.5), cut=-.05, smooth=1): v = Vox(lo, hi, h).clay(C); v.cut(skull(cut), .015); v.smooth(smooth); return v


def curly():
    """Short loose curls: large and small tufts, higher on the crown, short at the sides; ears and nape are free."""
    p = Part("style:curly"); X = Coat(turned(line_(-10, 0)), lambda y: lerp(.055, .185, np.clip((y - .1) / .85, 0, 1)), soft=.20, thin=.45); V = Clay(); V.add(X.prim(), 0); high = lambda q: q[:, 1] > .35
    def build(sizes, rim_, sink, k, h):
        C = Clay(); C.add(V.p[0][0], 0); E = edge(V, X, *rim_); T = spots(V, X, sizes, 4, .60, inside=.17); M = lumps(C, T, sink, k) + lumps(C, E, .35, k * .7, 1.1, 6); return grid(C, h), T, E, M
    v, T, E, M = build([(.235, 16), (.19, 30), (.15, 60), (.115, 60)], (.215, .112, .035), .52, .05, .026); F = Field(v); p.form(v, "hair", (2150, 0, 0), relax=1, dirt=.3, tone=painted(V, M, .11), keep=rim(X, .16, .45))
    n = drawn(p, F, [t for t in T if t[2] > .14], .022, (.46, .58), every=2, seg=5)
    v, T, E, M = build([(.27, 16), (.22, 40)], (.30, .14, .03), .50, .05, .035); F = Field(v); p.form(v, "hair", (0, 720, 270), relax=1, dirt=.3, tone=painted(V, M, .12)); drawn(p, F, T, .030, (.42, .5), (2,), 3, every=4); p.save(); print("curls drawn", n)


def coily():
    """Short dense coils: small and even, close to the head, a clear soft hairline."""
    p = Part("style:coily"); X = Coat(turned(line_(-6, 2)), lambda y: lerp(.035, .135, np.clip((y - .1) / .9, 0, 1)), soft=.16, thin=.5); V = Clay(); V.add(X.prim(), 0)
    C = Clay(); C.add(V.p[0][0], 0); E = edge(V, X, .125, .068, .02, vary=.12); T = spots(V, X, [(.108, 60), (.095, 400)], 7, .70, inside=.10); M = lumps(C, T, .50, .022, 1.12) + lumps(C, E, .35, .02, 1.05, 6); v = grid(C, .021, hi=(1.45, 1.45, 1.4)); F = Field(v); print("coils", len(T), len(E))
    p.form(v, "hair", (2250, 0, 0), relax=1, dirt=.2, tone=painted(V, M, .055, .70, 1.08, .74, .58), keep=rim(X, .12, .35)); drawn(p, F, T, .015, (.42, .55), every=3, seg=3, turn=200, off=.008)
    C = Clay(); C.add(V.p[0][0], 0); T = spots(V, X, [(.17, 200)], 7, .66, inside=.12); M = lumps(C, T, .55, .03, 1.1) + lumps(C, edge(V, X, .21, .10, .03), .35, .03, 1.05, 6); v = grid(C, .035); F = Field(v); p.form(v, "hair", (0, 720, 260), relax=1, dirt=.2, tone=painted(V, M, .06, .72, 1.08, .78, .66)); drawn(p, F, T, .022, (.40, .5), (2,), 3, every=4); p.save()


def afro():
    """A round soft cloud, even all round; over the forehead it begins thin and swells; the ears are free, behind them it reaches down to the jaw."""
    line = turned(both([(0, -68), (18, -68), (38, -58), (52, -41), (62, -14), (68, 14), (76, 14), (83, -12), (92, -20), (102, -8), (112, 24), (126, 50), (152, 58), (180, 60)]), 4, None); p = Part("style:afro"); X = Coat(line, lambda y: lerp(.35, .40, np.clip((y + .3) / 1.4, 0, 1)), soft=.62, thin=.18, k=.09); V = Clay(); V.add(X.prim(), 0)
    ball = ell((0, .34, -.12), (1.44, 1.20, 1.36)); V = Clay(); V.add(Prim(lambda x, y, z: smax(X.prim()(x, y, z), ball(x, y, z), .10), (-1.6, -1.2, -1.7), (1.6, 1.7, 1.6)), 0); B = ((-1.75, -1.1, -1.8), (1.75, 1.85, 1.6))
    def build(sizes, rim_, sink, k, h):
        C = Clay(); C.add(V.p[0][0], 0); T = spots(V, X, sizes, 9, .62, inside=.14); M = lumps(C, T, sink, k, 1.15) + lumps(C, edge(V, X, *rim_), .35, k * .6, 1.08, 6); return grid(C, h, *B), T, M
    v, T, M = build([(.25, 30), (.19, 70), (.14, 120)], (.17, .088, .035), .62, .06, .030); F = Field(v); p.form(v, "hair", (2250, 0, 0), relax=1, dirt=.2, tone=painted(V, M, .08, .70, 1.06, .74, .70, .14), keep=rim(X, .14, .5)); drawn(p, F, [t for t in T if t[2] > .13], .022, (.42, .56), every=4)
    v, T, M = build([(.28, 80)], (.28, .13, .03), .62, .06, .04); F = Field(v); p.form(v, "hair", (0, 740, 280), relax=1, dirt=.2, tone=painted(V, M, .09, .72, 1.06, .78, .74, .14)); drawn(p, F, T, .030, (.36, .46), (2,), 3, every=5); p.save()


def hightop():
    """Clipped sides and nape, on top a block with a flat top, a little wider above; fine coils on the block."""
    p = Part("style:hightop"); X = Coat(turned(line_(-2, 2)), lambda y: lerp(.022, .055, np.clip((y - .2) / .5, 0, 1)), soft=.10, thin=.5)
    def block(x, y, z): t = np.clip((y - .60) / 1.0, 0, 1); a, b = .80 + .055 * t, .82 + .03 * t; q = (np.abs(x / a) ** 4.5 + np.abs((z + .03) / b) ** 4.5) ** (1 / 4.5); return smax((q - 1) * .80, np.maximum(y - 1.585 - .02 * (1 - q * q), .62 - y), .09)
    W = Prim(block, (-1.0, .5, -1.0), (1.0, 1.75, 1.0)); V = Clay(); V.add(X.prim(), 0); V.add(W, .05); up = lambda q: (q[:, 1] > .84) & (W(*q.T) < .02)
    def build(sizes, sink, k, h): C = Clay(); C.add(V.p[0][0], 0); C.add(W, .05); T = spots(V, X, sizes, 11, .68, inside=.05, ok=up); M = lumps(C, T, sink, k, 1.1); return grid(C, h, hi=(1.4, 1.85, 1.4)), T, M
    v, T, M = build([(.112, 60), (.098, 400)], .60, .025, .022); F = Field(v); print("coils", len(T)); top = lambda P: step(.74, .86, P[:, 1]); f = painted(V, M, .045, .70, 1.08, .74, .62); comb = lambda P: lerp(.80, .98, .5 + .5 * np.sin(np.degrees(angle(P[:, 0], P[:, 2])) * .5)) * lerp(1.0, .80, step(.45, .80, P[:, 1]))
    p.form(v, "hair", (2250, 0, 0), relax=1, dirt=.2, tone=lambda P: lerp(comb(P), f(P), top(P)), keep=rim(X, .12, .35)); drawn(p, F, T, .015, (.42, .55), every=3, seg=3, turn=200, off=.008)
    v, T, M = build([(.18, 200)], .62, .03, .035); F = Field(v); g = painted(V, M, .05, .74, 1.08, .8, .7); p.form(v, "hair", (0, 720, 270), relax=1, dirt=.2, tone=lambda P: lerp(comb(P), g(P), top(P))); drawn(p, F, T, .022, (.40, .5), (2,), 3, every=4); p.save()


def perm():
    """A set perm: rolls of one size in rows round the head, each row shifted by half a roll; full at the sides, over the ears, short in the nape."""
    line = turned(both([(0, -62), (18, -62), (36, -54), (50, -38), (60, -10), (66, 14), (72, 24), (82, 27), (96, 29), (110, 38), (126, 48), (180, 54)]), 6, None); p = Part("style:perm"); X = Coat(line, lambda y: lerp(.13, .17, np.clip((y + .2) / 1.2, 0, 1)), soft=.24, thin=.45, k=.06); V = Clay(); V.add(X.prim(), 0)
    def build(rows, r, long_, sink, k, h, rim_):
        C = Clay(); C.add(V.p[0][0], 0); T = []; M = []; g = np.random.default_rng(3)
        for j, el in enumerate(rows):
            a = np.arange(0, 360, 2.0); e = math.radians(el); q = V.pull(MID + np.stack([math.cos(e) * np.sin(np.radians(a)), np.full(len(a), math.sin(e)), math.cos(e) * np.cos(np.radians(a))], 1) * 1.8, 0, 40); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([q, q[:1]]), axis=0), axis=1))]); n = max(1, round(d[-1] / (2 * r * long_ * .86))); t = (np.arange(n) + (j % 2) / 2) / n * d[-1]; Q = np.stack([np.interp(t, d, np.append(q[:, i], q[0, i])) for i in range(3)], 1); N = V.normal(Q); o = X.over(*Q.T)
            for i in range(n):
                if o[i] < r * .7: continue
                u = np.cross(A(0, 1, 0), N[i]) if el < 85 else A(1, 0, 0); u /= np.linalg.norm(u) + 1e-9; w = np.cross(N[i], u); s = math.radians(g.uniform(-9, 9)); x = u * math.cos(s) + w * math.sin(s); y = np.cross(N[i], x); c = Q[i] - N[i] * r * sink; m = r * g.uniform(.95, 1.06); C.add(ell(c, (m * long_, m, m), np.stack([x, y, N[i]], 1)), k); T.append((Q[i], N[i], m)); M += [(c - x * m * .35, m), (c + x * m * .35, m)]
        E = edge(V, X, *rim_); M += lumps(C, E, .35, k, 1.15, 6, tilt=15); return grid(C, h), T, M
    v, T, M = build((90, 63, 40, 18, -4, -22), .155, 1.30, .30, .03, .026, (.25, .115, .035)); F = Field(v); print("rolls", len(T)); p.form(v, "hair", (2200, 0, 0), relax=1, dirt=.3, tone=painted(V, M, .12, .60, 1.08, .64, .60), keep=rim(X, .16, .4)); drawn(p, F, T, .022, (.55, .66), seg=5, every=2, turn=270)
    v, T, M = build((90, 56, 26, -2), .20, 1.3, .36, .03, .035, (.34, .14, .03)); F = Field(v); p.form(v, "hair", (0, 740, 280), relax=1, dirt=.3, tone=painted(V, M, .13, .62, 1.08, .68, .64)); drawn(p, F, T, .030, (.45, .52), (2,), 3, every=3); p.meta = dict(ears=1); p.save()


if __name__ == "__main__":
    t = __import__("time").time()
    for a in sys.argv[sys.argv.index("--") + 1:]: globals()[a](); print(a, round(__import__("time").time() - t), "s", flush=True)
