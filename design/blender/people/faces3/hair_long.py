# Long and tied-up hair. blender -b --python hair_long.py -- bob bluntbob shoulder wavy long longbangs sweptlong halfup pony highpony bun messybun bunlow manbun spacebuns
# Two builders: loose() = hair that hangs (one soft volume with an opening for the face and one for the neck, broad locks laid over it), pulled() = hair combed tight to a knot or a tail.
# Every lock has its own width, end, light and shade. What lies inside the head is left out of the net.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from std import *
import bpy
R = lambda s: np.random.default_rng(s)
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-9)


class Hair(Part):
    """A part whose faces inside the head are thrown away before it is made coarser: no triangle that nobody sees."""
    def form(s, vox, slot="hair", tris=(1500, 480, 170), relax=2, dirt=.35, tone=None, keep=None, inside=-.035, hide=None):
        m = vox.mesh(); m.relax(relax); N = m.N; cr = np.clip(m.crease(2), -1, 1); hi = m.P; T = np.vstack([m.Q[:, [0, 1, 2]], m.Q[:, [0, 2, 3]]] + ([m.T] if len(m.T) else []))
        gone = skull(0)(*hi.T) < inside if inside is not None else np.zeros(len(hi), bool)
        if hide is not None: gone |= hide(hi)
        T = T[~gone[T].all(1)]; used = np.unique(T); new = np.full(len(hi), -1); new[used] = np.arange(len(used)); hi, N, cr, T = hi[used], N[used], cr[used], new[T]
        from mathutils.kdtree import KDTree
        me = bpy.data.meshes.new("m"); me.from_pydata(hi.tolist(), [], T.tolist()); me.update(); o = bpy.data.objects.new("m", me); bpy.context.scene.collection.objects.link(o)
        if keep is not None:
            g = o.vertex_groups.new(name="k"); w = np.clip(keep(hi), 0, 1)
            for i in np.nonzero(w > .02)[0]: g.add([int(i)], float(w[i]), "REPLACE")
        kd = KDTree(len(hi))
        for i, p in enumerate(hi): kd.insert(p, i)
        kd.balance(); print(s.name, slot if isinstance(slot, str) else "mixed", "fine:", len(T))
        for q, n in zip((1, 2, 3), tris):
            if not n: continue
            md = o.modifiers.new("d", "DECIMATE"); md.ratio = min(1, n / len(T))
            if keep is not None: md.vertex_group = "k"; md.invert_vertex_group = True; md.vertex_group_factor = 1.0
            e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); k = e.to_mesh(); k.calc_loop_triangles(); P = np.array([v.co[:] for v in k.vertices]); I = np.array([t.vertices[:] for t in k.loop_triangles]); e.to_mesh_clear(); o.modifiers.remove(md)
            idx = np.array([kd.find(p)[1] for p in P]); n_ = N[idx].copy()
            if q > 1:
                for a, p in enumerate(P):
                    r = [i for _, i, _ in kd.find_range(p, .06 * q) if N[i] @ N[idx[a]] > .2]; n_[a] = N[r].mean(0) if r else n_[a]
                n_ /= np.linalg.norm(n_, axis=1, keepdims=True) + 1e-9
            sh = np.clip(1 - dirt * np.clip(cr[idx], 0, 1) + .08 * np.clip(-cr[idx], 0, 1), .3, 1.1)
            if tone is not None: sh = sh * tone(P)
            s.lv[q].append(dict(P=P, N=n_, I=I, U=np.stack([np.arctan2(P[:, 0], P[:, 2]) * .9, P[:, 1]], 1), S=slot(P) if callable(slot) else np.full(len(P), SLOTS.index(slot)), A=sh, G=np.zeros(len(P)))); print("  level", q, len(I))
        bpy.data.objects.remove(o); return s


# ---------- tools ----------
def table(*rows):
    """[(y, value ...)] from the top down -> a function of y for every column"""
    r = np.array(sorted(rows), float); return [lambda y, c=c: np.interp(y, r[:, 0], r[:, c]) for c in range(1, r.shape[1])]


def poly(pts):
    """Distance to a closed outline in the picture plane (< 0 inside)."""
    Q = np.array(pts, float)
    def f(x, y):
        x, y = np.broadcast_arrays(x, y); d = np.full(x.shape, 9e9); s = np.ones(x.shape)
        for a, b in zip(Q, np.roll(Q, 1, 0)):
            ex, ey = b - a; wx, wy = x - a[0], y - a[1]; t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey + 1e-12), 0, 1); d = np.minimum(d, (wx - ex * t) ** 2 + (wy - ey * t) ** 2)
            c1, c2, c3 = y >= a[1], y < b[1], ex * wy > ey * wx; s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
        return s * np.sqrt(d)
    return f


def march(C, deg, y, z0=-.25, off=0.0):
    """The point of the surface that is seen from far away in the direction deg (0 = the nose, + = right in the picture) at the height y."""
    a = math.radians(deg); u = A(math.sin(a), 0, math.cos(a)); r = 2.3
    for _ in range(70): p = A(0, y, z0) + u * r; r -= float(np.clip(C(*p) * .75, -.05, .25))
    return A(0, y, z0) + u * (r + off)


def shades(L, dark=.80, light=1.07, seam=.70, vary=.09, seed=1):
    """Light and shade of locks lying beside each other. L = [(points of the middle line, radius at every point)]; each lock is a little lighter or darker than the next, a soft dark line where two meet."""
    Q = [(curve(p, 26), np.interp(np.linspace(0, 1, 26), np.linspace(0, 1, len(r)), r)) for p, r in L]; own = 1 + (R(seed).random(len(Q)) - .5) * 2 * vary; u = unit((-.62, .30, .45))
    def f(P):
        D, S = [], []
        for c, r in Q:
            d = np.linalg.norm(P[:, None] - c[None], axis=2) / np.maximum(r, .07); j = d.argmin(1); D.append(d[np.arange(len(P)), j]); S.append(((P - c[j]) @ u) / np.maximum(r[j], .07))
        D, S = np.array(D), np.array(S); o = np.argsort(D, 0); n = np.arange(len(P)); a = o[0]; g = D[o[1], n] - D[a, n] if len(Q) > 1 else np.ones(len(P))
        return lerp(dark, light, step(-.9, .8, S[a, n])) * own[a] * lerp(seam, 1, step(0, .30, g))
    return f


def ringline(c, rx, ry, R_=np.eye(3), n=15): t = np.linspace(0, 2 * math.pi, n); return A(*c) + np.stack([np.cos(t) * rx, 0 * t, np.sin(t) * ry], 1) @ np.asarray(R_).T


def band(p, c, rx, ry, r, R_=np.eye(3), tris=(130, 60, 24)):
    """A hair tie: a soft ring."""
    T = Clay(); T.add(tube(ringline(c, rx, ry, R_), r), 0); lo, hi = T.p[0][0].lo - .06, T.p[0][0].hi + .06; p.form(Vox(lo, hi, .02).clay(T), "acc", tris, relax=1, dirt=0, inside=None)


# ---------- hair that hangs ----------
def opening(part, left, right, xs, top=None):
    """The outline of the opening, seen from in front. left, right: [(degrees from the nose, height)] of the hairline from the parting down to the cheek; xs: [(height, half the width)] from the cheek down."""
    side = lambda l, s: [(s * float(wide(y)) * math.sin(math.radians(a)), y) for a, y in l]
    a, b = side(right, 1), side(left, -1); lo = [(x, y) for y, x in xs]; L = curve(np.array(a), 22).tolist() + curve(np.array(lo), 12).tolist(); M = [(-x, y) for x, y in curve(np.array(lo), 12)][::-1] + curve(np.array(b[::-1]), 22).tolist(); return L + M


DEEP = [(0, .84), (23, .73), (40, .56), (55, .26), (64, -.08), (68, -.40)]                    # the hairline of parted hair
SWEEPL = [(0, .80), (14, .74), (28, .60), (46, .36), (58, .10), (66, -.38)]                   # hair swept over from the other side: lower and flatter


def loose(name, ye, sect, xs, part=0.0, left=DEEP, right=DEEP, off=.115, cut=.0, wave=0.0, fringe=False, seed=3, gaps=(15, 23), tip=.10, taper=.30, hole=(.60, -.72), tris=(1750, 560, 180), front=None, more=None, meta=None, ends=1.0, phis=None):
    """sect: [(y, half the width, front, behind)]: how wide and deep the hair is from the temple down to its ends."""
    p = Hair("style:" + name); rn = R(seed); wa, zf, zb = table(*sect); sw = lambda y: wave * np.sin((y + .10) / .135) * step(.45, -.35, y)
    S = skull(off); cap = Prim(lambda x, y, z: smax(S(x, y, z), (-.10 - y) * .8, .10), S.lo, S.hi)
    def hang(x, y, z):
        a, f, b = wa(y) + sw(y), zf(y) + sw(y) * .6, zb(y) + sw(y); m, h = (f - b) / 2, (f + b) / 2; n = np.where(z > m, 3.6, 2.5); r = ((np.abs(x) / a) ** n + (np.abs(z - m) / h) ** n) ** (1 / n)
        return smax(smax((r - 1) * np.minimum(a, h) * .85, (y - .42) * .8, .16), (-(ye - tip) - y), .06)
    hang = Prim(hang, (-1.45, -ye - .1, -1.75), (1.45, .5, 1.0)); B = Clay(); B.add(cap, 0); B.add(hang, .12)
    zlim = table(*(front or [(1.2, 1.6), (.82, 1.25), (.55, .96), (.30, .66), (0, .46), (-.4, .36), (-.9, .33), (-1.3, .42), (-1.6, .62), (-3, .70)]))[0]
    # the locks: from the parting over the side of the head and down; the narrow ones lie between the broad ones
    L = []; ph = phis or None
    if ph is None:
        ph = []
        for s in (1, -1):
            a = 70 + rn.uniform(-2, 2)
            while a < 172: ph.append(s * a); a += rn.uniform(*gaps)
        ph.append(178)
    C = Clay(); C.add(Prim(B, B.p[1][0].lo - .15, A(1.5, 1.5, 1.45)), 0); base = lambda d, y: march(B, d, y, z0=lerp(0, -.35, float(step(.6, -.2, y))))
    for i, d in enumerate(ph):
        k = abs(d); w = math.radians((gaps[0] + gaps[1]) / 2) * rn.uniform(.50, .78); s = 1 if d > 0 else -1; z = lerp(.56, -.62, (k - 66) / 114); e = ye + rn.uniform(-.09, .08) * ends
        x0 = part + s * .05; top = B.pull(A(x0, 1.3, z), 0, 25); mid = base(lerp(d, s * 90, .10) if k < 100 else d, .72); ys = [.34, -.05, *np.linspace(-.42, -e + .16, max(2, int((e - .5) / .42) + 1))]
        P = [top, mid] + [base(d + rn.uniform(-1.5, 1.5) * (y < -.3), y) for y in ys]; q = P[-1].copy(); q[1] = -e; q[0] *= .975; q[2] = q[2] * .985; P.append(q); P = np.array(P); N = np.array([unit(B.normal(q[None])[0] * A(1, .4 if j > 1 else 1, 1)) for j, q in enumerate(P)]); r = np.full(len(P), w); r[0] *= .55; r[1] *= .85; r[-2] *= .92; r[-1] = .05
        fl = .42; P = P - N * (r * fl * .62)[:, None]; n = 6 * len(P) // 2; P2 = curve(P, n); N2 = curve(N, n); r2 = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(r)), r); C.add(tube(P2, r2, flat=fl, nrm=N2), .022); L.append((P2, r2))
    if fringe:
        for i, d in enumerate((-63, -45, -27, -9, 8, 26, 44, 62)): # broad locks beside each other, each with its own end; notches between them
            y = (.27, .24, .285, .25, .275, .24, .28, .25)[i] - (.10 if abs(d) > 55 else 0); a, b, e = onskull(d * .45, .93, off * .7), onskull(d * .92, .58, off * .72), onskull(d + 2, y, off * .75); P2 = curve([a, b, e], 9); N2 = np.array([unit(q * A(1, .7, 1)) for q in P2]); r2 = np.interp(np.linspace(0, 1, 9), [0, .45, .82, 1], [.11, .185, .165, .06]); C.add(tube(P2, r2, flat=.42, nrm=N2, power=2.6), .02); L.append((P2, r2))
    if more: more(C, L, B, base)
    C.cut(Prim(lambda x, y, z: (zlim(y) - z) * .8, (-2, -4, .2), (2, 1.3, 2)), .10) if not fringe else C.cut(Prim(lambda x, y, z: smax((zlim(y) - z) * .8, (np.abs(y + 1) - 1.17) * .8, .05), (-2, -4, .2), (2, .3, 2)), .10)
    out = opening(part, left, right, xs); face = poly(out); C.cut(Prim(lambda x, y, z: smax(face(x, y), (.02 + cut - z), .04) * .9, (-1.2, -3.2, -.1), (1.2, 1.1, 2)), .05)
    hx, hz = hole; hw = np.array([(y, x) for y, x in xs]); neck = Prim(lambda x, y, z: smax(smax(((np.abs(x) / np.interp(y, hw[::-1, 0], np.minimum(hw[::-1, 1], 9)) ) ** 3 + (np.minimum(z + .05, 0) / (hz + .05)) ** 4) ** (1 / 3.4) * .55 - .55, (y + .50) * .7, .1), -9 - y, 0), (-1.2, -3.2, hz - .15), (1.2, -.35, 2)); C.cut(neck, .08)
    lo, hi = (-1.42, -ye - .16, -1.62), (1.42, 1.42, 1.36); v = Vox(lo, hi, .029).clay(C); v.smooth(1)
    f = shades(L, seed=seed); isin = lambda P: step(.07, .0, neck(*P.T)) * (P[:, 1] < -.35)
    def tone(P): i = isin(P); g = lerp(.93, 1.03, step(-ye, -.2, P[:, 1])); return f(P) * g * (1 - i) + .60 * i
    rim = lambda P: step(.10, .02, np.abs(face(P[:, 0], P[:, 1]))) * (P[:, 2] > .15) * (P[:, 1] > -.6) * .7
    p.form(v, "hair", tris, tone=tone, keep=rim)
    # brush strokes: thin light ones along the locks, a few dark ones between them
    on = lambda q: (np.abs(v.sample(v.d, C.pull(q, 0))).max() < .05) and float(neck(*C.pull(q, 0).T).min()) > .06 and float(face(q[:, 0], np.where(q[:, 2] > .1, q[:, 1], 9)).min()) > .05
    G, K = [], []
    for i, (c, r) in enumerate(L):
        n = len(c); a, b = int(n * rn.uniform(.08, .30)), int(n * rn.uniform(.55, .9)); t = np.gradient(c, axis=0); m = B.normal(c); side = np.cross(t, m); side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-9
        g = lambda k, a, b: (c + side * (r * k)[:, None])[np.linspace(a, b, 7).astype(int)]
        if on(g(-.28, a, b)): G.append(g(-.28, a, b))
        if i % 2 and on(g(.30, b // 3, b)): G.append(g(.30, b // 3, b))
        if i % 3 == 0 and on(g(.95, 2, n - 3)): K.append(g(.95, 2, n - 3))
    p.ribbons(C, G, .016, "light", off=.009, seg=6, wide_at=(.15, 1, .9, .1)); p.ribbons(C, K, .012, "deep", off=.009, seg=6, wide_at=(.1, 1, .8, .1)); p.ribbons(C, G[::3], .030, "light", off=.022, seg=3, levels=(2,), wide_at=(.2, 1, .2))
    p.meta = dict(ears=1, **(meta or {})); return p, C, B, L


# ---------- hair that is tied up ----------
LINE = [(0, .69), (18, .69), (38, .59), (52, .41), (62, .14), (68, -.10), (76, -.12), (83, .08), (92, .14), (104, .10), (112, -.18), (126, -.38), (152, -.46), (180, -.48)]


def pulled(name, line, K, off=.07, n=15, groove=.026, seed=2, tris=(1050, 360, 130), part=None, low=None, wisps=(), volume=None):
    """A cap from the hairline to the knot at K, combed towards it: shallow furrows of different width, light and dark."""
    p = Hair("style:" + name); a, h = np.radians([q[0] for q in line]), [q[1] for q in line]; S0 = skull(0); K = A(*K); ax = unit(K - A(0, .05, -.05)); e1 = unit(np.cross(ax, A(1, 0, 0) if abs(ax[0]) < .8 else A(0, 0, 1))); e2 = np.cross(ax, e1); rn = R(seed); c0 = rn.uniform(0, 6.28, 3)
    if part is not None: # with a parting the hair first falls away from it: the furrows start there
        psi = lambda x, y, z: np.where(True, np.arctan2((z + .30) * 1.0, np.maximum(y - .25, -.6) + .001) + 0 * x, 0)
    psi_ = lambda x, y, z: np.arctan2(x * e2[0] + (y - .05) * e2[1] + (z + .05) * e2[2], x * e1[0] + (y - .05) * e1[1] + (z + .05) * e1[2])
    fur = lambda x, y, z: (lambda q: np.abs(np.sin(q * n / 2 + .9 * np.sin(q * 2 + c0[0]) + .5 * np.sin(q * 3 + c0[1]))))(psi_(x, y, z))
    yl = lambda x, z: np.interp(np.abs(angle(x, z)), a, h); vol = volume or (lambda x, y, z: 1.0)
    def d(x, y, z):
        u = y - yl(x, z); far = np.sqrt((x - K[0]) ** 2 + (y - K[1]) ** 2 + (z - K[2]) ** 2); g = groove * step(.10, .35, u) * step(.25, .6, far)
        o = .014 + (off * vol(x, y, z) - .014) * step(-.03, .24, u) - g * (1 - fur(x, y, z)) ** 2; return smax(S0(x, y, z) - o, -u * .8, .02)
    C = Clay(); C.add(Prim(d, (-1.3, -.9, -1.35), (1.3, 1.35, 1.2)), 0); f = lambda P: lerp(.76, 1.05, step(.0, .55, fur(*P.T))) * lerp(.90, 1.0, step(1.0, -.5, P[:, 0])) * lerp(1.04, .97, step(-.2, .8, -P[:, 1]))
    v = Vox((-1.3, -1.0, -1.35), (1.3, 1.36, 1.25), .026).clay(C); v.smooth(1); rim = lambda P: step(.16, .03, P[:, 1] - yl(P[:, 0], P[:, 2])) * .55
    v.cut(skull(-.055), .01); p.form(v, "hair", tris, relax=1, tone=f, keep=rim, dirt=.25)
    E = Clay(); E.add(skull(.0), 0); path = lambda deg, y0, t0, t1, m=7: np.array([C.pull(unit(lerp(1 - t, 0, 0) * unit(onskull(deg, y0, 0) - A(0, .05, -.05)) + t * ax) * 1.25 + A(0, .05, -.05), 0, 25) for t in np.linspace(t0, t1, m)])
    G = [path(q, float(np.interp(math.radians(abs(q)), a, h)) + .03, rn.uniform(.04, .2), rn.uniform(.55, .85)) for q in (-60, -47, -33, -20, -6, 9, 24, 40, 57, 100, -100, 122, -122, 145, -145, 168, -168)]
    p.ribbons(C, G, .016, "light", off=.007, seg=5, wide_at=(.2, 1, .8, .1)); p.ribbons(C, G[1::3], .030, "light", off=.02, seg=3, levels=(2,), wide_at=(.2, 1, .2))
    D = [path(q, float(np.interp(math.radians(abs(q)), a, h)) + .02, .03, .6) for q in (-52, -14, 32, 50, 88, -88, 134, -134)]; p.ribbons(C, D, .010, "deep", off=.007, seg=5, wide_at=(.1, 1, .8, .1))
    # small loose hairs at temple and nape
    W = [np.array([E.pull(onskull(q + dx * t, y + dy * t, .03), .012) for t in np.linspace(0, 1, 5)]) for q, y, dx, dy in wisps]
    if W: p.ribbons(E, W, .017, "hair", off=.013, seg=4, wide_at=(1, .8, .45, .05), tone=.95)
    return p, C


def knot(p, c, r, seed=1, sq=.90, wild=0.0, tilt=(0, 0, 0), tris=(420, 160, 60), turns=2.3, fat=.36):
    """A knot of hair: strands wound round into a soft ball."""
    c = A(*c); M = rot(*tilt); rn = R(seed); C = Clay(); C.add(ell(c, (r * .84, r * .84 * sq, r * .84), M), 0); L = []; n = 5 if not wild else 6
    for i in range(n): # each strand runs from low on the ball over it to the middle on top
        a0 = i / n * 2 * math.pi + rn.uniform(-.2, .2); t = np.linspace(0, 1, 9); la = np.radians(lerp(-52, 80, t ** .9)); lo = a0 + t * turns; P = np.stack([np.cos(la) * np.cos(lo), np.sin(la) * sq, np.cos(la) * np.sin(lo)], 1) * r * (.72 + wild * rn.uniform(-.1, .22)); P = c + P @ M.T; w = r * fat * rn.uniform(.8, 1.15) * np.array([.35, .8, 1, 1.05, 1, .95, .85, .7, .45]); C.add(tube(P, w), .02); L.append((P, w))
    if wild:
        for i in range(7): # ends that stand out
            a = i / 7 * 2 * math.pi + rn.uniform(-.3, .3); e = rn.uniform(-.35, 1.0); u = unit((math.cos(a), e, math.sin(a))); s = unit(np.cross(u, (0, 1, .2))); P = curve([c + u * r * .7, c + u * r * 1.05 + s * r * .10, c + u * r * rn.uniform(1.25, 1.42) + s * r * .34], 6); w = r * np.array([.24, .21, .15, .10, .06, .02]); C.add(tube(P, w), .03); L.append((P, w))
    m = r * 1.6; v = Vox(c - m, c + m, max(.017, r * .062)).clay(C); v.smooth(1); f = shades(L, dark=.74, light=1.08, seam=.62, vary=.05); p.form(v, "hair", tris, relax=1, dirt=.4, tone=f, inside=-.05)
    p.ribbons(C, [q[np.linspace(2, 7, 5).astype(int)] + unit((-.4, .8, .3)) * r * .16 for q, _ in L[:n]][::1], r * .05, "light", off=.006, seg=4, wide_at=(.2, 1, .8, .1)); return C


def tail(p, line, w, seed=1, prof=(.40, .85, 1, .92, .72, .10), n=6, tris=(620, 220, 80), spread=1.0):
    """A tail of hair: strands side by side along a line, narrow at the tie, with ends of different length."""
    c = curve(line, 12); C = Clay(); L = []; rn = R(seed); t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); s1 = np.cross(t, A(0, 0, 1) if abs(c[-1][0] - c[0][0]) > .1 else A(1, 0, .01)); s1 /= np.linalg.norm(s1, axis=1, keepdims=True) + 1e-9; s2 = np.cross(t, s1); u = np.linspace(0, 1, 12); k = np.interp(u, np.linspace(0, 1, len(prof)), prof) * w * .5
    C.add(tube(c, k * np.interp(u, [0, .8, 1], [1, .85, .1]) * .86), 0)
    for i in range(n):
        a = i / n * 2 * math.pi + rn.uniform(-.25, .25); e = rn.uniform(.86, 1.06); tw = a + u * .5; P = c + (s1 * np.cos(tw)[:, None] + s2 * np.sin(tw)[:, None]) * (k * .52 * lerp(1, spread, u))[:, None]; P = P[0] + (P - P[0]) * 1.0; P[-3:] += (P[-1] - P[-4]) * (e - 1) * np.array([.3, .7, 1.0])[:, None] * 2; q = k * rn.uniform(.46, .66); q[-1] = .014; q[-2] = max(q[-2], .05); C.add(tube(P, q), .018); L.append((P, q))
    lo, hi = c.min(0) - w * .8, c.max(0) + w * .8; v = Vox(lo, hi, .026).clay(C); v.smooth(1); f = shades(L, dark=.76, light=1.07, seam=.64, vary=.06); p.form(v, "hair", tris, relax=1, dirt=.35, tone=lambda P: f(P) * lerp(.90, 1.02, step(-1.1, .2, P[:, 1])), inside=-.05)
    p.ribbons(C, [P[np.linspace(2, 9, 6).astype(int)] + unit((-.5, .4, .3)) * w * .12 for P, _ in L], .017, "light", off=.008, seg=5, wide_at=(.15, 1, .8, .1)); return C


# ---------- the styles ----------
STRAIGHT = [(.42, 1.09, .34, 1.14), (0, 1.105, .40, 1.165), (-.4, 1.10, .38, 1.17), (-.8, 1.075, .38, 1.19)]


def bob():
    p, *_ = loose("bob", .98, [(.42, 1.09, .34, 1.13), (0, 1.11, .42, 1.16), (-.4, 1.135, .42, 1.18), (-.7, 1.15, .42, 1.19), (-.88, 1.11, .40, 1.14), (-1.05, 1.04, .36, 1.06)], [(-.55, .87), (-.80, .79), (-1.05, .74), (-3, .74)], part=-.30, left=[(18, .84), (28, .75), (42, .56), (55, .26), (64, -.08), (68, -.40)], right=[(-18, .84), (-6, .79), (10, .67), (30, .46), (48, .20), (60, -.06), (67, -.40)], tip=.05, ends=.35, seed=5, gaps=(18, 27), tris=(1500, 500, 170)); p.save()


def long():
    p, *_ = loose("long", 2.04, STRAIGHT + [(-1.2, 1.05, .44, 1.23), (-1.6, 1.03, .54, 1.29), (-2.2, 1.00, .56, 1.27)], [(-.55, .86), (-.9, .77), (-1.3, .70), (-3, .70)], seed=3, tip=.16); p.save()


def bun():
    p, C = pulled("bun", LINE, (.05, 1.13, -.17), off=.062, wisps=[(-63, .02, 4, -.20), (62, .02, -3, -.18)]); knot(p, (.05, 1.36, -.18), .345, sq=.92, seed=4, tilt=(-12, 0, 6)); p.save()


if __name__ == "__main__":
    t = __import__("time").time()
    for a in sys.argv[sys.argv.index("--") + 1:]: globals()[a](); print(a, round(__import__("time").time() - t), "s", flush=True)
