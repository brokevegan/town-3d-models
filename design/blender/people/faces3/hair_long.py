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
            if q > 1: # few triangles cut the corners of a round head: the coarse nets are pushed out, so the skin never shows through
                out = P + n_ * (.012 if q == 2 else .035); mid = out[I].mean(1); low = np.maximum(0, (.012 if q == 2 else .022) - skull(0)(*mid.T)); low[skull(0)(*mid.T) < -.05] = 0; up = np.zeros(len(P))
                for c in range(3): np.maximum.at(up, I[:, c], low)
                P = out + n_ * np.minimum(up, .05)[:, None]
            sh = np.clip(1 - dirt * np.clip(cr[idx], 0, 1) + .08 * np.clip(-cr[idx], 0, 1), .3, 1.1)
            if tone is not None: sh = sh * tone(P)
            s.lv[q].append(dict(P=P, N=n_, I=I, U=np.stack([np.arctan2(P[:, 0], P[:, 2]) * .9, P[:, 1]], 1), S=slot(P) if callable(slot) else np.full(len(P), SLOTS.index(slot)), A=sh, G=np.zeros(len(P)))); print("  level", q, len(I))
        bpy.data.objects.remove(o); return s

    def save(s):
        """Smaller files: neighbours stand beside each other in the lists, and nothing is stored finer than the eye can see."""
        for q, L in s.lv.items():
            for e in L:
                I = e["I"]; at = {}
                for t, f in enumerate(I):
                    for v in f: at.setdefault(int(v), []).append(t)
                seen = np.zeros(len(I), bool); order = []; stack = []
                for t0 in np.argsort(-e["P"][I].mean(1)[:, 1]):
                    if seen[t0]: continue
                    stack = [t0]
                    while stack:
                        t = stack.pop()
                        if seen[t]: continue
                        seen[t] = True; order.append(t); near = [x for v in I[t] for x in at[int(v)] if not seen[x]]; near.sort(key=lambda x: len(set(I[x]) & set(I[t]))); stack += near
                I = I[order]; new = {}
                for v in I.ravel(): new.setdefault(int(v), len(new))
                old = np.array(list(new)); e["I"] = np.array([[new[int(v)] for v in f] for f in I])
                for k, st in (("P", 1 / 256 if q == 1 else 1 / 128), ("N", 8 / 127), ("U", 1 / 64), ("A", 6 / 204), ("S", None), ("G", None)): e[k] = np.asarray(e[k])[old] if st is None else np.round(np.asarray(e[k])[old] / st) * st
        Part.save(s)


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


def shades(L, dark=.72, light=1.06, seam=.56, vary=.10, seed=1):
    """Light and shade of locks lying beside each other. L = [(points of the middle line, radius at every point)]; each lock is a little lighter or darker than the next, a soft dark line where two meet."""
    Q = [(curve(p, 26), np.interp(np.linspace(0, 1, 26), np.linspace(0, 1, len(r)), r)) for p, r in L]; own = 1 + (R(seed).random(len(Q)) - .5) * 2 * vary; u = unit((-.62, .30, .45))
    def f(P):
        D, S = [], []
        for c, r in Q:
            d = np.linalg.norm(P[:, None] - c[None], axis=2) / np.maximum(r, .07); j = d.argmin(1); D.append(d[np.arange(len(P)), j]); S.append(((P - c[j]) @ u) / np.maximum(r[j], .07))
        D, S = np.array(D), np.array(S); o = np.argsort(D, 0); n = np.arange(len(P)); a = o[0]; g = D[o[1], n] - D[a, n] if len(Q) > 1 else np.ones(len(P))
        return lerp(dark, light, step(-.9, .8, S[a, n])) * own[a] * lerp(seam, 1, step(0, .30, g))
    return f


def strokes(p, items, w, slot="light", levels=(1,), wide_at=(.15, 1, .9, .1), tone=1.0, soft=None):
    """Drawn strokes: items = [(points, directions)], laid onto the finished net of each level, so they neither float nor sink."""
    from mathutils.bvhtree import BVHTree
    for lv in levels: _strokes(p, items, w, slot, lv, wide_at, tone, soft, BVHTree.FromPolygons(np.vstack([e["P"] for e in p.lv[lv]]).tolist(), np.vstack([e["I"] + a for e, a in zip(p.lv[lv], np.cumsum([0] + [len(e["P"]) for e in p.lv[lv]]))]).tolist()))


def _strokes(p, items, w, slot, level, wide_at, tone, soft, net):
    P, N, I, U = [], [], [], []; levels = (level,)
    for q, n in items:
        q, n = np.array(q, float), np.array(n, float)
        for j in range(len(q)): # from outside straight onto the net
            hit = net.ray_cast((q[j] + n[j] * .12).tolist(), (-n[j]).tolist(), .26)[0]; q[j] = q[j] if hit is None else np.array(hit)
        # calm sideways: only a soft curve is left of the way across the surface; in depth it goes on following the hair
        m = len(q); u = np.linspace(-1, 1, m); fit = q.copy()
        if soft is None: V = np.vander(u, min(5, m - 1)); fit = V @ np.linalg.lstsq(V, q, rcond=None)[0]
        else:
            for _ in range(soft): fit[1:-1] = (fit[:-2] + 2 * fit[1:-1] + fit[2:]) / 4
        for c in range(3): n[:, c] = np.convolve(np.pad(n[:, c], 2, "edge"), [.1, .25, .3, .25, .1], "valid")
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; q = fit + n * ((q - fit) * n).sum(1)[:, None]; up = np.zeros(m)
        for j in range(m - 1): # where the net rises between two points, the stroke is lifted over it
            for t in (0, .25, .5, .75, 1):
                c, m_ = lerp(q[j], q[j + 1], t), unit(lerp(n[j], n[j + 1], t)); hit = net.ray_cast((c + m_ * .10).tolist(), (-m_).tolist(), .20)[0]
                if hit is not None: e = float((np.array(hit) - c) @ m_); up[j] = max(up[j], e); up[j + 1] = max(up[j + 1], e)
        if up.max() > .045: continue
        up = np.maximum(up, np.convolve(np.pad(up, 2, "edge"), [.1, .25, .3, .25, .1], "valid")); up = np.convolve(np.pad(up, 1, "edge"), [.25, .5, .25], "valid"); q = q + n * up[:, None]
        q = q + n * (.009 if level == 1 else .02); m = len(q); t = np.gradient(q, axis=0); b = np.cross(n, t); b /= np.linalg.norm(b, axis=1, keepdims=True) + 1e-9; h = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(wide_at)), wide_at) * w; base = sum(len(x) for x in P)
        z = np.empty((2 * m, 3)); z[0::2] = q - b * h[:, None]; z[1::2] = q + b * h[:, None]; P.append(z); N.append(np.repeat(n, 2, 0)); U.append(np.stack([np.tile([0, .1], m), np.repeat(np.linspace(0, .6, m), 2)], 1))
        for i in range(m - 1): j = base + 2 * i; I += [[j, j + 1, j + 3], [j, j + 3, j + 2]]
    if not P: return
    P, N, U, I = np.vstack(P), np.vstack(N), np.vstack(U), np.array(I); g = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); f = (g * N[I[:, 0]]).sum(1) < 0; I[f] = I[f][:, ::-1]
    for q in levels: p.lv[q].append(dict(P=P, N=N, I=I, U=U, S=np.full(len(P), SLOTS.index(slot)), A=np.full(len(P), float(tone)), G=np.zeros(len(P))))


def smoothly(x, u):
    # soft curve through the points of a lock (Catmull-Rom), so waves have no corners
    x = np.asarray(x, float); e = np.vstack([2 * x[0] - x[1], x, 2 * x[-1] - x[-2]]); i = np.clip(np.floor(u).astype(int), 0, len(x) - 2); t = (u - i)[:, None]; a, b, c, d = e[i], e[i + 1], e[i + 2], e[i + 3]
    return .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)


def crest(v, c, n, r, fl, k, a, b, m=6, off=.008):
    """A line on the back of a lock (k = -1 .. 1 across it) between the places a and b (0 .. 1) of its length, just above the finished surface."""
    u = np.linspace(a, b, m) * (len(c) - 1); g = lambda x: smoothly(x, u); C, N = g(c), g(n); N /= np.linalg.norm(N, axis=1, keepdims=True); R_ = np.interp(u, np.arange(len(c)), r); t = np.gradient(C, axis=0); s = np.cross(t, N); s /= np.linalg.norm(s, axis=1, keepdims=True) + 1e-9
    P = C + s * (R_ * k)[:, None] + N * (R_ * fl * math.sqrt(1 - min(.99, k * k)))[:, None]; h = v.sample(v.d, P); P = P - N * (np.clip(h, -.09, .05))[:, None]; h = v.sample(v.d, P); L = np.convolve(np.pad(np.clip(h, -.05, .05), 2, "edge"), [.1, .2, .4, .2, .1], "valid"); return P + N * (off - L)[:, None], N, float(np.abs(h).max())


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


def loose(name, ye, sect, xs, part=0.0, left=DEEP, right=DEEP, off=.115, cut=.0, wave=0.0, fringe=False, seed=3, gaps=(15, 23), tip=.10, taper=.30, hole=(.60, -.72), tris=(1500, 500, 170), front=None, more=None, meta=None, ends=1.0, phis=None, parting=True):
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
    edge = [min((i for i, d in enumerate(ph) if d * s > 0), key=lambda i: abs(ph[i])) for s in (1, -1)]; NN = []; C = Clay(); C.add(Prim(B, B.p[1][0].lo - .15, A(1.5, 1.5, 1.45)), 0); low = -(ye - tip) + .22; base = lambda d, y: march(B, d, max(y, low), z0=lerp(0, -.35, float(step(.6, -.2, y)))) + A(0, min(0, y - low), 0) # (below its lower edge the volume has no side: go straight down)
    for i, d in enumerate(ph):
        k = abs(d); w = math.radians((gaps[0] + gaps[1]) / 2) * rn.uniform(.50, .78); s = 1 if d > 0 else -1; z = lerp(.56, -.62, (k - 66) / 114); e = ye + rn.uniform(-.09, .08) * ends
        x0 = part + s * .07; top = B.pull(A(x0, 1.3, z), -.022, 25); mid = base(lerp(d, s * 90, .10) if k < 100 else d, .72); ys = [.34, -.05, *np.linspace(-.42, -e + .16, max(2, int((e - .5) / (.42 if not wave else .16)) + 1))]
        rows = [base(d + (rn.uniform(-1.5, 1.5) if not wave else 0) * (y < -.3) + math.degrees(wave) * 2.0 * math.sin((y + .10) / .135 + .9) * float(step(.3, -.4, y)), y) for y in ys]; P = [top, mid] + rows
        if i in edge and not fringe: # the lock at the face runs along the opening, then down beside the cheek
            l = sorted(right if d > 0 else left, key=lambda t: -t[1] if t[0] > 0 else -9 - t[1]); xe = [float(wide(b)) * math.sin(math.radians(a)) * s for a, b in l]; ue = lambda t: (np.interp(t, np.linspace(0, 1, len(l)), xe), np.interp(t, np.linspace(0, 1, len(l)), [b for _, b in l])); P = [B.pull(A(part + s * .06, 1.2, .52), -.030, 25)]
            for t in (.18, .42, .68, .90): x_, y_ = ue(t); g = lerp(.10, w * .86, t); P.append(B.pull(A(x_ + s * g, y_ + g * lerp(.9, .1, t), 1.25 if t < .8 else .7), -.020 if t < .3 else 0, 30))
            P += [q for q, y in zip(rows, ys) if y < -.3]
        q = P[-1].copy(); q[1] = -e; q[0] *= .975; q[2] = q[2] * .985; P.append(q); P = np.array(P); N = np.array([unit(B.normal(A(q[0], max(q[1], low), q[2])[None])[0] * A(1, .4 if j > 1 else 1, 1)) for j, q in enumerate(P)]); r = np.full(len(P), w); r[0] *= .55; r[1] *= .85 if i not in edge else .62; r[-2] *= .92; r[-1] = .05
        fl = .42; P = P - N * (r * fl * .62)[:, None]; n = 6 * len(P) // 2; P2 = curve(P, n); N2 = curve(N, n); r2 = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(r)), r); C.add(tube(P2, r2, flat=fl, nrm=N2), .022); L.append((P2, r2)); NN.append(N2)
    NN = NN; fl = .42
    if more: more(C, L, NN, B, base)
    C.cut(Prim(lambda x, y, z: (zlim(y) - z) * .8, (-2, -4, .2), (2, 1.3, 2)), .10)
    out = opening(part, left, right, xs); face = poly(out); C.cut(Prim(lambda x, y, z: smax(face(x, y), (.02 + cut - z), .04) * .9, (-1.2, -3.2, -.1), (1.2, 1.1, 2)), .05)
    hx, hz = hole; hw = np.array([(y, x) for y, x in xs]); neck = Prim(lambda x, y, z: smax(smax(((np.abs(x) / np.interp(y, hw[::-1, 0], np.minimum(hw[::-1, 1], 9)) ) ** 3 + (np.minimum(z + .05, 0) / (hz + .05)) ** 4) ** (1 / 3.4) * .55 - .55, (y + .50) * .7, .1), -9 - y, 0), (-1.2, -3.2, hz - .15), (1.2, -.35, 2)); C.cut(neck, .08)
    if fringe:
        for i, d in enumerate((-63, -44, -23, -4, 17, 37, 60)): # broad locks beside each other, each with its own end; notches between them
            y = (.31, .20, .285, .165, .27, .19, .32)[i] - (.10 if abs(d) > 55 else 0); a, b, e = onskull(d * .45, .93, off * .7), onskull(d * .92, .58, off * .72), onskull(d + 2, y, off * .75); P2 = curve([a, b, e], 9); N2 = np.array([unit(q * A(1, .7, 1)) for q in P2]); r2 = np.interp(np.linspace(0, 1, 9), [0, .45, .82, 1], np.array([.12, .205, .185, .07]) * (.86, 1.16, .74, 1.24, .82, 1.14, .92)[i]); C.add(tube(P2, r2, flat=.42, nrm=N2, power=2.6), .02); L.append((P2, r2)); NN.append(N2)
    lo, hi = (-1.42, -ye - .16, -1.62), (1.42, 1.42, 1.36); v = Vox(lo, hi, .029).clay(C); v.smooth(1)
    f = shades(L, seed=seed); isin = lambda P: step(.07, .0, neck(*P.T)) * (P[:, 1] < -.35)
    def tone(P): i = isin(P); g = lerp(.93, 1.03, step(-ye, -.2, P[:, 1])); return lerp(.98, f(P), step(1.04, .55, P[:, 1])) * g * (1 - i) + .60 * i
    rim = lambda P: step(.10, .02, np.abs(face(P[:, 0], P[:, 1]))) * (P[:, 2] > .15) * (P[:, 1] > -.6) * .7
    p.form(v, "hair", tris, tone=tone, keep=rim)
    # brush strokes: thin light ones along the locks, a few dark ones between them, and the parting
    free = lambda q: float(neck(*q.T).min()) > .05 and float(face(q[:, 0], np.where(q[:, 2] > .1, q[:, 1], 9)).min()) > .03
    G, G2, D = [], [], []
    for i, (c, n, r) in enumerate(zip([x[0] for x in L], NN, [x[1] for x in L])):
        a1, a2 = rn.uniform(.10, .34), rn.uniform(.06, .22)
        for k, a, b, to, need in ((-.22, a1, a1 + rn.uniform(.34, .60), G, i % 4 != 1), (.30, a2, a2 + rn.uniform(.16, .30), G, i % 3 == 0), (.02, .16, .85, G2, i % 2 == 0), (.86, .06, rn.uniform(.55, .90), D, i % 3 == 0)):
            if not need: continue
            b = min(b, .94)
            if wave: b = min(b, a + .50)
            q, m, bad = crest(v, c, n, r, fl, k, a, b, (10 if not wave else 24) if to is not G2 else 5, .008 if to is not G2 else .02)
            if bad < (.022 if to is not D else .05) and free(q): to.append((q, m))
    sf = 3 if wave else None; strokes(p, G, .017, wide_at=(.1, .8, 1, .7, .1), soft=sf); strokes(p, D, .015, "deep", wide_at=(.1, 1, .8, .1), soft=sf); strokes(p, G2, .032, levels=(2,), wide_at=(.2, 1, .2))
    if not fringe and parting: q = np.array([B.pull(A(part, 1.2, z), 0, 25) for z in np.linspace(.60, .36, 5)]); n = B.normal(q); q = q - n * v.sample(v.d, q)[:, None]; strokes(p, [(q + n * .012, n)], .012, "deep", levels=(1, 2), wide_at=(.7, 1, .6, .02), tone=1.15)
    p.meta = dict(ears=1, **(meta or {})); return p, C, B, L


# ---------- hair that is tied up ----------
LINE = [(0, .69), (18, .69), (38, .59), (52, .41), (62, .14), (68, -.10), (76, -.12), (83, .08), (92, .14), (104, .10), (112, -.18), (126, -.38), (152, -.46), (180, -.48)]


def pulled(name, line, K, off=.07, n=15, groove=.026, seed=2, tris=(900, 320, 120), part=None, wisps=(), slot="hair", p=None, two=False, hide=None, drawn=True, wispw=.017):
    """A cap from the hairline to the knot at K, combed towards it: shallow furrows of different width, light and dark."""
    p = p or Hair("style:" + name); a, h = np.radians([q[0] for q in line]), [q[1] for q in line]; S0 = skull(0); K = A(*K); ax = unit(K - A(0, .05, -.05)); e1 = unit(np.cross(ax, A(1, 0, 0) if abs(ax[0]) < .8 else A(0, 0, 1))); e2 = np.cross(ax, e1); rn = R(seed); c0 = rn.uniform(0, 6.28, 3)
    psi_ = lambda x, y, z: psi0(np.abs(x) if two else x, y, z)
    psi0 = lambda x, y, z: np.arctan2(x * e2[0] + (y - .05) * e2[1] + (z + .05) * e2[2], x * e1[0] + (y - .05) * e1[1] + (z + .05) * e1[2])
    fur = lambda x, y, z: (lambda q: np.abs(np.sin(q * n / 2 + .9 * np.sin(q * 2 + c0[0]) + .5 * np.sin(q * 3 + c0[1]))))(psi_(x, y, z))
    yl = lambda x, z: np.interp(np.abs(angle(x, z)), a, h)
    def d(x, y, z):
        u = y - yl(x, z); far = np.sqrt(((np.abs(x) if two else x) - K[0]) ** 2 + (y - K[1]) ** 2 + (z - K[2]) ** 2); g = groove * step(.10, .35, u) * step(.25, .6, far)
        o = .014 + (off - .014) * step(-.03, .24, u) - g * (1 - fur(x, y, z)) ** 2
        if part is not None: o = o - .024 * np.exp(-((x - part) / .035) ** 2) * step(.5, .8, y) * step(-.55, -.30, z)
        return smax(S0(x, y, z) - o, -u * .8, .02)
    C = Clay(); C.add(Prim(d, (-1.3, -.9, -1.35), (1.3, 1.35, 1.2)), 0); f = lambda P: lerp(.66, 1.05, step(.0, .60, fur(*P.T))) * lerp(.90, 1.0, step(1.0, -.5, P[:, 0])) * lerp(1.04, .97, step(-.2, .8, -P[:, 1]))
    v = Vox((-1.3, -1.0, -1.35), (1.3, 1.36, 1.25), .026).clay(C); v.smooth(1); rim = lambda P: step(.16, .03, P[:, 1] - yl(P[:, 0], P[:, 2])) * .55
    v.cut(skull(-.055), .01); p.form(v, slot, tris, relax=1, tone=f, keep=rim, dirt=.25, hide=hide)
    if not drawn: return p, C
    E = Clay(); E.add(skull(.0), 0); M = Clay(); M.add(skull(off), 0); o0 = A(0, .05, -.05)
    def path(deg, y0, t0, t1, m=6):
        g = ax * A(-1, 1, 1) if two and deg < 0 else ax; q = np.array([M.pull(unit((1 - t) * unit(onskull(deg, y0, 0) - o0) + t * g) * 1.25 + o0, 0, 25) for t in np.linspace(t0, t1, m)]); n = M.normal(q); q = q - n * np.clip(C(*q.T), -.06, .06)[:, None]; return q + n * .008, n
    G = [path(q, float(np.interp(math.radians(abs(q)), a, h)) + .03, rn.uniform(.04, .2), rn.uniform(.55, .85)) for q in (-60, -47, -33, -20, -6, 9, 24, 40, 57, 100, -100, 122, -122, 145, -145, 168, -168)]
    inhair = lambda g: float((g[0][:, 1] - yl(g[0][:, 0], g[0][:, 2]))[1:].min()) > .05 and float((g[0][:, 1] - yl(g[0][:, 0], g[0][:, 2]))[0]) > -.01; G = [g for g in G if inhair(g)]
    strokes(p, G, .015); strokes(p, G[1::3], .030, levels=(2,), wide_at=(.2, 1, .2))
    strokes(p, [g for g in [path(q, float(np.interp(math.radians(abs(q)), a, h)) + .02, .03, .6) for q in (-52, -14, 32, 50, 88, -88, 134, -134)] if inhair(g)], .012, "deep", wide_at=(.1, 1, .8, .1))
    if part is not None: q = np.array([M.pull(A(part, 1.2, z), 0, 25) for z in np.linspace(.64, .36, 5)]); m = M.normal(q); q = q - m * np.clip(C(*q.T), -.07, .06)[:, None]; strokes(p, [(q + m * .012, m)], .012, "deep", levels=(1, 2), wide_at=(.7, 1, .6, .02), tone=1.15)
    # small loose hairs at temple and nape
    W = [np.array([E.pull(onskull(q + dx * t, y + dy * t, .03), .012 if wispw < .02 else lerp(.05, .035, t)) for t in np.linspace(0, 1, 5)]) for q, y, dx, dy in wisps]
    if W: p.ribbons(E, W, wispw, "hair", off=.013, seg=4, wide_at=(1, .8, .45, .05), tone=.95)
    return p, C


def knot(p, c, r, seed=1, sq=.90, wild=0.0, tilt=(0, 0, 0), tris=(340, 130, 52), turns=2.3, fat=.36):
    """A knot of hair: strands wound round into a soft ball."""
    c = A(*c); M = rot(*tilt); rn = R(seed); C = Clay(); C.add(ell(c, (r * .84, r * .84 * sq, r * .84), M), 0); L = []; n = 5 if not wild else 6
    for i in range(n): # each strand runs from low on the ball over it to the middle on top
        a0 = i / n * 2 * math.pi + rn.uniform(-.2, .2); t = np.linspace(0, 1, 9); la = np.radians(lerp(-52, 80, t ** .9)); lo = a0 + t * turns; P = np.stack([np.cos(la) * np.cos(lo), np.sin(la) * sq, np.cos(la) * np.sin(lo)], 1) * r * (.72 + wild * rn.uniform(-.1, .22)); P = c + P @ M.T; w = r * fat * rn.uniform(.8, 1.15) * np.array([.35, .8, 1, 1.05, 1, .95, .85, .7, .45]); C.add(tube(P, w), .02); L.append((P, w))
    if wild:
        for i in range(9): u = unit((math.cos(i * 2.4), rn.uniform(-.45, .95), math.sin(i * 2.4))); w = r * rn.uniform(.30, .40); q = c + u * r * .78; C.add(ell(q, (w, w, w)), .02); L.append((np.array([q - unit(np.cross(u, (0, 1, .1))) * w * .3, q + unit(np.cross(u, (0, 1, .1))) * w * .3]), np.array([w, w])))
        for i in range(12): # ends that stand out, some of them long
            a = i * 2.4 + rn.uniform(-.3, .3); e = rn.uniform(-.6, .9); u = unit((math.cos(a), e, math.sin(a))); s = unit(np.cross(u, (0, 1, .2))) * (1 if i % 2 else -1); h = rn.uniform(1.12, 1.40); g = rn.uniform(.45, .85) # they come out, bend and fall back in a curl
            P = curve([c + u * r * .75, c + u * r * 1.02 + s * r * .10, c + u * r * h + s * r * g * .55, c + u * r * (h - .04) + s * r * g, c + u * r * (h - .20) + s * r * (g + .16) + A(0, -.12 * r, 0)], 9); w = r * np.array([.24, .24, .22, .20, .17, .14, .11, .08, .03]); C.add(tube(P, w), .03); L.append((P, w))
    m = r * (1.6 if not wild else 2.05); v = Vox(c - m, c + m, max(.017, r * .062)).clay(C); v.smooth(1); f = shades(L, dark=.74, light=1.08, seam=.62, vary=.05); p.form(v, "hair", tris, relax=1, dirt=.4, tone=f, inside=-.05)
    U_ = lambda q: (lambda z: z / np.linalg.norm(z, axis=1, keepdims=True))(q - c); T_ = [q[np.linspace(1.6, 7, 6).astype(int)] + unit((-.4, .8, .3)) * r * .12 for q, _ in L[:n]]; strokes(p, [(c + U_(q) * r * 1.05, U_(q)) for q in T_], r * .05, wide_at=(.2, 1, .8, .1)); return C


def tail(p, line, w, seed=1, prof=(.40, .85, 1, .95, .80, .45), n=7, tris=(760, 260, 92), spread=1.0):
    """A tail of hair: strands side by side along a line, narrow at the tie, with ends of different length."""
    c = curve(line, 12); C = Clay(); L = []; rn = R(seed); t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); s1 = np.cross(t, A(0, 0, 1) if abs(c[-1][0] - c[0][0]) > .1 else A(1, 0, .01)); s1 /= np.linalg.norm(s1, axis=1, keepdims=True) + 1e-9; s2 = np.cross(t, s1); u = np.linspace(0, 1, 12); k = np.interp(u, np.linspace(0, 1, len(prof)), prof) * w * .5
    C.add(tube(c, k * np.interp(u, [0, .55, .80, 1], [1, .85, .30, .05]) * .86), 0)
    for i in range(n):
        a = i / n * 2 * math.pi + rn.uniform(-.25, .25); e = [1.10, .86, 1.0, .78, 1.05, .92, .82, 1.0][i % 8] + rn.uniform(-.03, .03); tw = a + u * .5; out = np.interp(u, [0, .5, .78, 1], [1, 1, 1.35 * spread, 2.3 * spread]); kk = np.maximum(k, w * .5 * np.interp(u, [0, .6, 1], [0, 0, .42]))
        P = c + (s1 * np.cos(tw)[:, None] + s2 * np.sin(tw)[:, None]) * (kk * .52 * out)[:, None]; P = smoothly(P, np.linspace(0, 11, 12)); P[-4:] += (P[-1] - P[-4]) * (e - 1) * np.array([.15, .4, .7, 1.0])[:, None] * 2; q = k * rn.uniform(.48, .66); q = np.where(u > .62, np.interp(u, [.62, .80, .92, 1], [q[7], w * .15, w * .085, .014]), q); C.add(tube(P, q), .016); L.append((P, q))
    lo, hi = c.min(0) - w * .8, c.max(0) + w * .8; v = Vox(lo, hi, .026).clay(C); v.smooth(1); f = shades(L, dark=.76, light=1.07, seam=.64, vary=.06); p.form(v, "hair", tris, relax=1, dirt=.35, tone=lambda P: f(P) * lerp(.90, 1.02, step(-1.1, .2, P[:, 1])), inside=-.05)
    j = np.linspace(1, 10, 8).astype(int); out = [(P[j] - c[j]) / (np.linalg.norm(P[j] - c[j], axis=1, keepdims=True) + 1e-6) for P, _ in L]; strokes(p, [(P[j] + m * q[j][:, None], m) for (P, q), m in zip(L, out)], .016, wide_at=(.15, 1, .8, .1)); return C


# ---------- the styles ----------
STRAIGHT = [(.42, 1.09, .34, 1.14), (0, 1.105, .40, 1.165), (-.4, 1.10, .38, 1.17), (-.8, 1.075, .38, 1.19)]


PARTED = [(0, .84), (23, .73), (40, .56), (55, .26), (64, -.08), (67, -.42)]
BANGS = [(0, .37), (20, .37), (40, .36), (55, .28), (62, .10), (67, -.12), (69, -.42)]
BOB = [(.42, 1.09, .34, 1.13), (0, 1.11, .42, 1.17), (-.4, 1.135, .42, 1.20), (-.66, 1.155, .42, 1.17), (-.84, 1.13, .40, 1.08), (-1.02, 1.0, .33, .90)]
BOBX = [(-.55, .87), (-.80, .79), (-1.05, .74), (-3, .74)]
LONG = STRAIGHT + [(-1.2, 1.05, .44, 1.23), (-1.6, 1.03, .54, 1.29), (-2.2, 1.00, .56, 1.27)]
LONGX = [(-.55, .86), (-.9, .77), (-1.3, .70), (-3, .70)]


def bob():
    p, *_ = loose("bob", .98, BOB, BOBX, part=-.24, left=[(16, .84), (34, .72), (47, .54), (58, .24), (64, -.10), (67, -.42)], right=[(-16, .82), (2, .72), (23, .52), (43, .25), (57, -.04), (66, -.42)], tip=.04, ends=.18, seed=5, gaps=(18, 27), tris=(1250, 440, 150)); p.save()


def bluntbob():
    p, *_ = loose("bluntbob", .98, BOB, BOBX, left=BANGS, right=BANGS, fringe=True, tip=.04, ends=.18, seed=8, gaps=(18, 27), tris=(1400, 460, 160)); p.save()


def shoulder():
    p, *_ = loose("shoulder", 1.40, STRAIGHT + [(-1.1, 1.10, .42, 1.23), (-1.5, 1.13, .46, 1.26)], [(-.55, .86), (-.9, .80), (-1.3, .76), (-3, .76)], left=PARTED, right=PARTED, seed=11, tip=.12, gaps=(17, 25), tris=(1350, 460, 160)); p.save()


def wavy():
    p, *_ = loose("wavy", 1.72, [(.42, 1.11, .34, 1.15), (0, 1.13, .42, 1.18), (-.4, 1.12, .40, 1.18), (-.8, 1.11, .40, 1.20), (-1.2, 1.12, .46, 1.26), (-1.8, 1.10, .54, 1.28)], [(-.55, .86), (-.9, .78), (-1.3, .74), (-3, .74)], left=PARTED, right=PARTED, off=.14, wave=.055, seed=14, tip=.12, gaps=(17, 26), tris=(1650, 540, 190)); p.save()


def long():
    p, *_ = loose("long", 2.04, LONG, LONGX, left=PARTED, right=PARTED, seed=3, tip=.16); p.save()


def longbangs():
    p, *_ = loose("longbangs", 2.04, LONG, LONGX, left=BANGS, right=BANGS, fringe=True, seed=21, tip=.16, tris=(1650, 530, 180)); p.save()


def sweptlong():
    p, *_ = loose("sweptlong", 2.06, LONG, LONGX, part=-.32, left=[(26, .84), (40, .72), (50, .54), (59, .24), (64, -.10), (67, -.42)], right=[(-26, .82), (-4, .72), (19, .50), (41, .24), (57, -.04), (66, -.42)], seed=17, tip=.14); p.save()


def halfup():
    K = A(.0, 1.12, -.32)
    def back(C, L, NN, B, base): # what is combed back from forehead and temples to the knot
        for d, y, m in ((-14, .80, (-.12, 1.15, .05)), (12, .80, (.10, 1.15, .05)), (-38, .62, (-.40, 1.03, .0)), (36, .62, (.38, 1.03, .0)), (-58, .34, (-.80, .72, -.12)), (58, .34, (.80, .72, -.12)), (-68, .10, (-1.02, .44, -.22)), (68, .10, (1.02, .44, -.22))):
            a, b = onskull(d, y, .07), B.pull(A(*m), .0, 25); c = B.pull((b + K * 1.1) / 2 + A(0, .1, -.1), 0, 25); e = B.pull(K * 1.1, 0, 25); P = curve([a, b, c, e], 13); N = np.array([unit(q * A(1, .8, 1)) for q in P]); r = np.interp(np.linspace(0, 1, 13), [0, .3, .7, 1], [.14, .165, .15, .08]); P = P - N * (r * .42 * .55)[:, None]; C.add(tube(P, r, flat=.42, nrm=N), .02); L.append((P, r)); NN.append(N)
    up = [(0, .77), (24, .72), (41, .58), (55, .30), (65, -.06), (67, -.42)]
    p, *_ = loose("halfup", 1.76, STRAIGHT + [(-1.2, 1.05, .44, 1.23), (-1.8, 1.02, .52, 1.27)], [(-.55, .86), (-.9, .78), (-1.3, .72), (-3, .72)], left=up, right=up, seed=25, tip=.14, off=.105, more=back, parting=False, tris=(1550, 500, 170)); knot(p, (0, 1.42, -.33), .235, sq=.92, seed=6, tilt=(-14, 0, 0), tris=(300, 110, 44)); band(p, (0, 1.225, -.28), .155, .155, .052, rot(-6, 0, 0), (110, 50, 0)); p.save()


SIDE = ((-63, .02, 4, -.20), (62, .02, -3, -.18))


def pony():
    line = [(0, .70), (20, .68), (38, .56), (52, .34), (62, .06), (69, -.18), (76, -.10), (85, .10), (104, .10), (114, -.20), (126, -.40), (180, -.48)]
    p, C = pulled("pony", line, (.0, .42, -1.10), off=.075, seed=5, wisps=SIDE + ((-150, -.42, 4, -.18),)); tail(p, [(.0, .44, -1.04), (.30, .52, -1.27), (.82, .24, -1.24), (1.08, -.32, -1.08), (1.18, -1.02, -1.06)], .66, seed=5); band(p, (.02, .45, -1.15), .125, .125, .05, rot(80, 0, 0)); p.save()


def highpony():
    p, C = pulled("highpony", LINE, (.0, 1.04, -.50), off=.066, seed=7, wisps=SIDE[:1]); tail(p, [(.0, 1.10, -.50), (.26, 1.50, -.64), (.82, 1.40, -.80), (1.20, .66, -.90), (1.20, -.16, -.90), (1.30, -.84, -.96)], .70, seed=9, prof=(.32, .8, 1, .95, .80, .45), n=7, tris=(860, 300, 104)); band(p, (.02, 1.15, -.53), .15, .15, .055, rot(-24, 0, 6)); p.meta = dict(hat="pony"); p.save()


def bun():
    p, C = pulled("bun", LINE, (.05, 1.13, -.17), off=.062, wisps=SIDE); knot(p, (.05, 1.37, -.18), .365, sq=.92, seed=4, tilt=(-12, 0, 6)); p.save()


def messybun():
    line = [(0, .66), (18, .66), (36, .56), (50, .36), (60, .08), (66, -.26), (71, -.34), (76, -.12), (84, .08), (104, .08), (114, -.24), (126, -.46), (180, -.56)]
    p, C = pulled("messybun", line, (.05, 1.10, -.24), off=.092, n=12, groove=.040, seed=11, wispw=.036, wisps=((-62, .02, 7, -.52), (62, .02, -6, -.46), (-70, -.20, -3, -.30), (72, -.22, 5, -.34), (-122, -.40, -7, -.32), (-148, -.50, 8, -.30), (156, -.50, -6, -.34), (128, -.42, 6, -.26))); knot(p, (.05, 1.49, -.30), .45, seed=12, sq=.92, wild=1, tilt=(-14, 0, 5), tris=(760, 240, 84)); band(p, (.05, 1.125, -.22), .25, .25, .05, rot(-14, 0, 5)); p.save()


def bunlow():
    line = [(0, .84), (10, .76), (26, .62), (42, .44), (54, .22), (64, -.10), (71, -.18), (78, -.08), (86, .08), (104, .04), (114, -.26), (126, -.48), (180, -.60)]
    p, C = pulled("bunlow", line, (.34, -.56, -.88), off=.085, seed=13, part=0.0, n=17, wisps=((-62, -.04, 3, -.22), (62, -.04, -3, -.20))); knot(p, (.56, -.86, -.88), .37, sq=.95, seed=15, tilt=(-72, 0, 0)); p.save()


def manbun():
    top = [(0, .74), (20, .73), (36, .66), (48, .52), (62, .46), (90, .40), (120, .30), (150, .22), (180, .18)]; a, h = np.radians([q[0] for q in top]), [q[1] for q in top]
    p, _ = pulled("manbun", [(0, .82), (20, .81), (36, .74), (46, .60)] + LINE[3:], (0, 1.0, -.66), off=.052, n=9, groove=.004, seed=19, slot="thin", tris=(600, 190, 66), hide=lambda P: P[:, 1] > np.interp(np.abs(angle(P[:, 0], P[:, 2])), a, h) + .09, drawn=False)
    pulled("manbun", top, (0, 1.08, -.40), off=.098, seed=20, p=p, tris=(760, 260, 96)); knot(p, (0, 1.38, -.42), .235, sq=.94, seed=22, tilt=(-18, 0, 0), tris=(320, 120, 48)); band(p, (0, 1.195, -.36), .150, .150, .052, rot(-8, 0, 0)); p.save()


def spacebuns():
    line = [(0, .88), (8, .78), (24, .62), (40, .44), (53, .22), (62, -.06), (70, -.22), (78, -.14), (86, -.06), (100, -.14), (114, -.34), (126, -.48), (180, -.58)]
    p, C = pulled("spacebuns", line, (.60, .98, -.14), off=.085, seed=23, part=0.0, two=True, n=15, wisps=((-63, -.02, 4, -.20), (62, -.02, -3, -.20)))
    for s in (1, -1): knot(p, (s * .66, 1.17, -.14), .33, seed=26 + s, sq=.90, tilt=(-6, 0, -s * 30), tris=(330, 120, 46)); band(p, (s * .555, .965, -.11), .225, .225, .05, rot(-4, 0, -s * 30), (110, 48, 0))
    p.save()


if __name__ == "__main__":
    t = __import__("time").time()
    for a in sys.argv[sys.argv.index("--") + 1:]: globals()[a](); print(a, round(__import__("time").time() - t), "s", flush=True)
