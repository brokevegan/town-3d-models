# Town animals, part 2: from a field to a light mesh. Only the left half is made (the other side mirrors it and shares its
# picture, which doubles the sharpness): surface nets → Blender's Decimate → charts → unwrap → packing.
import bpy, bmesh, math
import numpy as np
from kit import F, surface, axis, unit, ss

def obj(P, faces, name="m"):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, p)) for p in P], [], [tuple(map(int, f)) for f in faces]); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def fast_obj(P, Q, name="m"):
    me = bpy.data.meshes.new(name); n = len(Q); k = Q.shape[1]
    me.vertices.add(len(P)); me.vertices.foreach_set("co", P.astype(F).ravel()); me.loops.add(n * k); me.loops.foreach_set("vertex_index", Q.astype(np.int32).ravel())
    me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(0, n * k, k, dtype=np.int32)); me.update(calc_edges=True); me.validate()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def kill(o):
    me = o.data; bpy.data.objects.remove(o, do_unlink=True); bpy.data.meshes.remove(me)
def tris_of(me, uv=False):
    me.calc_loop_triangles(); nt = len(me.loop_triangles); T = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get("vertices", T)
    P = np.empty(len(me.vertices) * 3, F); me.vertices.foreach_get("co", P); P = P.reshape(-1, 3); T = T.reshape(-1, 3)
    if not uv: return P, T
    L = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get("loops", L); U = np.empty(len(me.loops) * 2, F); me.uv_layers.active.data.foreach_get("uv", U)
    return P, T, U.reshape(-1, 2)[L].reshape(-1, 3, 2)

def decimate(o, tris, weight=None, factor=1.0):
    n0 = len(o.data.loop_triangles) if False else sum(p.loop_total - 2 for p in o.data.polygons)
    if weight is not None:
        g = o.vertex_groups.new(name="keep"); q = np.round((1 - 0.72 * np.clip(weight, 0, 1)) * 20) / 20 # Decimate removes MORE where the group weight is high
        for v in np.unique(q):
            if v > 0: g.add(np.nonzero(q == v)[0].tolist(), float(v), "REPLACE")
    m = o.modifiers.new("d", "DECIMATE"); m.decimate_type = "COLLAPSE"; m.ratio = min(1.0, tris / max(n0, 1)); m.use_collapse_triangulate = True
    if weight is not None: m.vertex_group = "keep"; m.vertex_group_factor = factor
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); return me

def half_lowpoly(solid, tris):
    """→ P, T of the left half (x >= 0) with about `tris` triangles, points on the true skin, plus the fine mesh's size."""
    X, Y, Z = solid.grid; P, Q = surface(solid, X, Y, Z); P = solid.onto(P, 2, cap=0.006)
    o = fast_obj(P, Q)
    if solid.half:
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_inner=True)
        bm.to_mesh(o.data); bm.free()
    n = len(o.data.vertices); P = np.empty(n * 3, F); o.data.vertices.foreach_get("co", P); P = P.reshape(-1, 3); fine = sum(p.loop_total - 2 for p in o.data.polygons)
    w = solid.detail(P) if solid.detail else None
    if w is not None: w = np.where(w < 0, 0, np.maximum(w, .42)) # the large plain parts must stay round in outline too; below 0: hidden under hair
    me = decimate(o, tris, w); P, T = tris_of(me); kill(o); bpy.data.meshes.remove(me)
    if solid.half: P[np.abs(P[:, 0]) < 0.0012, 0] = 0
    mid = P[:, 0] == 0 if solid.half else np.zeros(len(P), bool); P2 = solid.onto(P, 2, cap=0.004); P2[mid, 0] = 0
    keep = np.ones(len(T), bool)
    if solid.half: keep = ~(mid[T].all(1)) # no walls on the middle plane
    T = T[keep]; _, ix, cn = np.unique(np.sort(T, 1), axis=0, return_inverse=True, return_counts=True); T = T[cn[ix.reshape(-1)] == 1]; used = np.unique(T); # no double faces (thin ear tips)
    if solid.half: # the open rim is the middle line, also where a point slipped off it: else a hair-thin slit stays between the two halves
        e = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); u, c = np.unique(e, axis=0, return_counts=True); rim = np.unique(u[c == 1]); P2[rim[np.abs(P2[rim, 0]) < .012 * np.ptp(P2, 0).max()], 0] = 0
    m = np.full(len(P), -1); m[used] = np.arange(len(used)); return P2[used], m[T], fine

# ---------- charts ----------
def neighbours(T):
    """For every triangle the triangle across each edge (-1: none), edge i is opposite corner i."""
    E = np.concatenate([T[:, [1, 2]], T[:, [2, 0]], T[:, [0, 1]]]); E.sort(1); k = E[:, 0].astype(np.int64) * (T.max() + 1) + E[:, 1]; o = np.argsort(k, kind="stable"); ks = k[o]
    N = np.full(len(k), -1, np.int64); m = np.nonzero(ks[1:] == ks[:-1])[0]; n = len(T); N[o[m]] = o[m + 1] % n; N[o[m + 1]] = o[m] % n; return N.reshape(3, n).T
def charts(P, T, lab, small=10, rounds=4):
    """Cleans face labels and splits them into connected islands."""
    N = neighbours(T); lab = lab.copy()
    for _ in range(rounds):
        L = np.where(N >= 0, lab[np.maximum(N, 0)], -9); maj = np.where((L[:, 0] == L[:, 1]) | (L[:, 0] == L[:, 2]), L[:, 0], np.where(L[:, 1] == L[:, 2], L[:, 1], -9)); m = (maj >= 0) & (maj != lab); lab[m] = maj[m]
    def comps():
        c = np.full(len(T), -1); k = 0
        for s in range(len(T)):
            if c[s] >= 0: continue
            st = [s]; c[s] = k
            while st:
                a = st.pop()
                for b in N[a]:
                    if b >= 0 and c[b] < 0 and lab[b] == lab[a]: c[b] = k; st.append(b)
            k += 1
        return c, k
    for _ in range(6):
        c, k = comps(); size = np.bincount(c, minlength=k); bad = [i for i in range(k) if size[i] < small]
        if not bad: break
        done = False
        for i in bad:
            f = np.nonzero(c == i)[0]; nb = N[f].ravel(); nb = nb[nb >= 0]; nb = nb[c[nb] != i]
            if len(nb): v = np.bincount(lab[nb]); lab[f] = v.argmax(); done = True
        if not done: break
    return comps()[0], lab

def smooth(P, T, n):
    """Irons out lumps (only for the unwrap)."""
    E = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0); P = P.astype(np.float64); c = np.bincount(E.ravel(), minlength=len(P))[:, None]
    for _ in range(n): s = np.zeros_like(P); np.add.at(s, E[:, 0], P[E[:, 1]]); np.add.at(s, E[:, 1], P[E[:, 0]]); P = .4 * P + .6 * s / np.maximum(c, 1)
    return P.astype(F)
def unwrap(P, T, isl, iron=0):
    """Blender's unwrap, one island per chart. → uv per corner (n, 3, 2), scaled so that 1 unit = 1 metre of skin."""
    o = fast_obj(smooth(P, T, iron) if iron else P, T); me = o.data
    ek = {}
    for i, t in enumerate(T):
        for a in range(3): ek.setdefault(tuple(sorted((int(t[a]), int(t[a - 2])))), []).append(isl[i])
    for e in me.edges:
        q = ek.get(tuple(sorted(e.vertices)), []); e.use_seam = bool(len(q) != 2 or q[0] != q[1])
    me.uv_layers.new(name="uv"); bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method="ANGLE_BASED", fill_holes=False, correct_aspect=False, margin=0.002)
    try: bpy.ops.uv.minimize_stretch(fill_holes=False, blend=0.0, iterations=60)
    except RuntimeError as e: print("minimize:", e)
    bpy.ops.object.mode_set(mode="OBJECT")
    n = len(T); U = np.empty(n * 6, F); me.uv_layers.active.data.foreach_get("uv", U); U = U.reshape(n, 3, 2); V = np.empty(n * 3, np.int32); me.loops.foreach_get("vertex_index", V)
    assert (V.reshape(n, 3) == T).all(); kill(o)
    c3 = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); a3 = np.linalg.norm(c3, axis=1) / 2
    for i in np.unique(isl): # an island Blender could not open is laid flat along its mean direction
        f = isl == i; u = U[f]; e1, e2 = u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]
        if np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum() < 1e-9: n_ = unit(c3[f].sum(0)); t_ = unit(np.cross(n_, (0, 0, 1) if abs(n_[2]) < .9 else (0, 1, 0))); U[f] = np.stack([P[T[f]] @ t_, P[T[f]] @ np.cross(n_, t_)], -1); print("  laid flat: island", i, int(f.sum()), "triangles")
    d1 = U[:, 1] - U[:, 0]; d2 = U[:, 2] - U[:, 0]; a2 = (d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) / 2
    U = unfold(U, T, isl, a3); d1 = U[:, 1] - U[:, 0]; d2 = U[:, 2] - U[:, 0]; a2 = (d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) / 2; flips = 0
    for i in np.unique(isl):
        f = isl == i; s = math.sqrt(a3[f].sum() / max(np.abs(a2[f]).sum(), 1e-12)); U[f] *= s
        if a2[f].sum() < 0: U[f, :, 0] *= -1; a2[f] *= -1
        flips += int((a2[f] <= 0).sum())
    print("  charts", len(np.unique(isl)), "flipped triangles", flips, "of", n); return U

def unfold(U, T, isl, a3):
    """Opens folds and pinched spots of an unwrap: their points move to the middle of their neighbours, the outline stays."""
    U = U.copy()
    for k in np.unique(isl):
        f = np.nonzero(isl == k)[0]; q, ix = np.unique(np.concatenate([T[f].reshape(-1, 1).astype(np.float64), np.round(U[f].reshape(-1, 2), 6)], 1), axis=0, return_inverse=True); ix = ix.reshape(-1, 3); p = q[:, 1:].copy(); n = len(p); N = neighbours(ix); rim = np.zeros(n, bool)
        for a in range(3): e = N[:, a] < 0; rim[ix[e][:, [(a + 1) % 3, (a + 2) % 3]].ravel()] = True
        def area(): a, b = p[ix[:, 1]] - p[ix[:, 0]], p[ix[:, 2]] - p[ix[:, 0]]; return (a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) / 2
        s = np.sign(area().sum()); r = np.abs(area()).sum() / max(a3[f].sum(), 1e-12); E = np.concatenate([ix[:, [0, 1]], ix[:, [1, 2]], ix[:, [2, 0]]]); E = np.unique(np.sort(E, 1), axis=0)
        for it in range(240):
            bad = area() * s < .22 * r * a3[f]
            if not bad.any(): break
            m = np.zeros(n, bool); m[ix[bad].ravel()] = True; m[E[m[E].any(1)].ravel()] = True; m &= ~rim; sm = np.zeros((n, 2)); c = np.zeros(n)
            for a, b in ((0, 1), (1, 0)): np.add.at(sm, E[:, a], p[E[:, b]]); np.add.at(c, E[:, a], 1)
            p[m] = .35 * p[m] + .65 * (sm[m] / c[m, None])
        U[f] = p[ix]
    return U.astype(F)
def pack(U, isl, gain, W, H, margin=5, q=4):
    """Places the islands in a W x H picture, as large as they fit. gain: extra sharpness per island. → uv in pixels, pixels per metre."""
    ids = np.unique(isl); shapes = []
    for i in ids:
        f = isl == i; u = U[f] * gain.get(int(i), 1.0); area = u.reshape(-1, 2); best = None
        for a in np.arange(0, 90, 7.5): # the angle with the smallest box
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); r = area @ np.array([[c, s], [-s, c]], F); b = r.max(0) - r.min(0)
            if best is None or b[0] * b[1] < best[0]: best = (b[0] * b[1], r - r.min(0), b)
        shapes.append((i, best[1].reshape(-1, 3, 2), best[2]))
    shapes.sort(key=lambda s: -s[2][0] * s[2][1]); gw, gh = W // q, H // q
    def raster(u, sc):
        u = u * sc / q; w, h = np.ceil(u.reshape(-1, 2).max(0)).astype(int) + 1; m = np.zeros((h, w), bool)
        for t in u:
            lo = np.floor(t.min(0)).astype(int); hi = np.ceil(t.max(0)).astype(int); x, y = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1)); p = np.stack([x, y], -1) + 0.5
            inside = np.ones(x.shape, bool); ar = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[1, 1] - t[0, 1]) * (t[2, 0] - t[0, 0]); sg = 1 if ar >= 0 else -1
            for a in range(3):
                e = t[(a + 1) % 3] - t[a]; l = math.hypot(*e) or 1; inside &= sg * (e[0] * (p[..., 1] - t[a, 1]) - e[1] * (p[..., 0] - t[a, 0])) / l > -0.75
            ys, xs = y[inside], x[inside]; ok = (ys < h) & (xs < w); m[ys[ok], xs[ok]] = True
        g = max(1, round(margin / 2 / q + 0.25)); out = np.zeros((h + 2 * g, w + 2 * g), bool)
        for dy in range(2 * g + 1):
            for dx in range(2 * g + 1): out[dy:dy + h, dx:dx + w] |= m
        return out, g
    def attempt(sc):
        occ = np.zeros((gh, gw), F); place = {}
        for i, u, b in shapes:
            m0, g = raster(u, sc); best = None
            for r in range(4):
                m = np.rot90(m0, r); h, w = m.shape
                if h > gh or w > gw: continue
                k = np.zeros((gh, gw), F); k[:h, :w] = m; c = np.fft.irfft2(np.fft.rfft2(occ) * np.conj(np.fft.rfft2(k)), (gh, gw))[:gh - h + 1, :gw - w + 1]
                fr = np.argwhere(c < 0.5)
                if len(fr):
                    sc_ = fr[:, 0] * 1.0 + fr[:, 1] * 0.25 + h * 0.6; j = sc_.argmin()
                    if best is None or sc_[j] < best[0]: best = (sc_[j], r, fr[j], m)
            if best is None: return None
            _, r, (y, x), m = best; occ[y:y + m.shape[0], x:x + m.shape[1]] += m; place[int(i)] = (r, y, x, m0.shape, g)
        return place
    A = sum(float(s[2][0] * s[2][1]) for s in shapes); hi = math.sqrt(W * H / A) * 1.5; lo = hi * 0.3; got = None
    for _ in range(9):
        sc = (lo * hi) ** 0.5; p = attempt(sc)
        if p: lo, got = sc, (sc, p)
        else: hi = sc
    sc, place = got; out = np.zeros_like(U)
    for i, u, b in shapes:
        r, y, x, (h, w), g = place[int(i)]; v = u * sc / q + g # cell units in the unrotated mask
        for _ in range(r): v = np.stack([v[..., 1], w - v[..., 0]], -1); h, w = w, h # np.rot90 turns rows into columns
        out[isl == i] = (v + np.array([x, y], F)) * q
    return out, sc

def lod_from(P, T, U, tris, solid, weight=None, factor=1.0):
    """A lighter version of a finished half mesh, keeping its place in the picture."""
    o = fast_obj(P, T); me = o.data; me.uv_layers.new(name="uv"); me.uv_layers.active.data.foreach_set("uv", U.astype(F).ravel())
    m2 = decimate(o, tris, weight, factor); P2, T2, U2 = tris_of(m2, True); kill(o); bpy.data.meshes.remove(m2)
    if solid is not None and solid.half: # the open edge stays on the middle plane, so the two halves meet
        N = neighbours(T2)
        for a in range(3): e = N[:, a] < 0; P2[T2[e][:, [(a + 1) % 3, (a + 2) % 3]].ravel(), 0] = 0
        P2[:, 0] = np.maximum(P2[:, 0], 0)
    return P2, T2, U2

# ---------- the far level: Blender's Decimate gets rough below a few hundred triangles, so this one is our own ----------
def simplify(P, T, tris, weight=None):
    """Edge collapse by area-weighted plane errors. weight: importance per point (thin legs, the head). Points on the middle
    plane (x = 0, open edge) stay on it. → P, T"""
    import heapq
    P = P.astype(np.float64); n = len(P); w = np.ones(n) if weight is None else weight.astype(np.float64); N = neighbours(T); edge = np.zeros(n, bool)
    for a in range(3): e = N[:, a] < 0; edge[T[e][:, [(a + 1) % 3, (a + 2) % 3]].ravel()] = True
    c = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); ar = np.linalg.norm(c, axis=1); nn = c / np.maximum(ar, 1e-20)[:, None]; pl = np.concatenate([nn, -(nn * P[T[:, 0]]).sum(1, keepdims=True)], 1); K = pl[:, :, None] * pl[:, None, :] * (ar * w[T].mean(1))[:, None, None]
    Q = np.zeros((n, 4, 4)); [np.add.at(Q, T[:, a], K) for a in range(3)]; F_ = [set() for _ in range(n)]; tri = [list(map(int, t)) for t in T]; alive = [True] * len(tri); gone = [False] * n; stamp = [0] * n
    for i, t in enumerate(tri):
        for v in t: F_[v].add(i)
    ring = lambda v: {u for f in F_[v] for u in tri[f]} - {v}
    def best(a, b):
        q = Q[a] + Q[b]; ea, eb = edge[a], edge[b]; m = (P[a] + P[b]) / 2; m = P[a].copy() if ea and not eb else P[b].copy() if eb and not ea else m; e = 1e-3 * (np.trace(q[:3, :3]) / 3 + 1e-18); A = q[:3, :3] + e * np.eye(3); r = -q[:3, 3] + e * m
        x = np.concatenate([[0], np.linalg.solve(A[1:, 1:], r[1:])]) if ea or eb else np.linalg.solve(A, r)
        L = np.linalg.norm(P[a] - P[b])
        if np.linalg.norm(x - m) > L * 1.5: x = m
        h = np.append(x, 1); return float(h @ q @ h) + 1e-7 * L ** 4 * (w[a] + w[b]), x
    heap = []
    def push(a, b):
        if edge[a] and edge[b] and len(F_[a] & F_[b]) != 1: return
        c_, x = best(a, b); heapq.heappush(heap, (c_, a, b, stamp[a], stamp[b], tuple(x)))
    for a in range(n):
        for b in ring(a):
            if a < b: push(a, b)
    left = len(tri)
    while left > tris and heap:
        _, a, b, sa, sb, x = heapq.heappop(heap)
        if gone[a] or gone[b] or stamp[a] != sa or stamp[b] != sb: continue
        sh = F_[a] & F_[b]
        if len(ring(a) & ring(b)) != len(sh): continue
        x = np.array(x); ok = True
        for v in (a, b):
            for f in F_[v] - sh:
                p = [P[u] for u in tri[f]]; q = [x if u == v else P[u] for u in tri[f]]; n0 = np.cross(p[1] - p[0], p[2] - p[0]); n1 = np.cross(q[1] - q[0], q[2] - q[0]); l0, l1 = np.linalg.norm(n0), np.linalg.norm(n1); e2 = max(((q[i] - q[i - 1]) ** 2).sum() for i in range(3))
                if n0 @ n1 < .25 * l0 * l1 or l1 < .06 * e2: ok = False; break
            if not ok: break
        if not ok: continue
        P[a] = x; Q[a] = Q[a] + Q[b]; edge[a] = edge[a] or edge[b]; w[a] = max(w[a], w[b]); gone[b] = True
        for f in list(F_[b]):
            if f in sh:
                alive[f] = False; left -= 1
                for u in tri[f]: F_[u].discard(f)
            else: tri[f][tri[f].index(b)] = a; F_[a].add(f)
        stamp[a] += 1; r = ring(a)
        for u in r: stamp[u] += 1
        for u in r:
            push(a, u)
            for v in ring(u):
                if v != a and (v not in r or u < v): push(u, v)
    T2 = np.array([t for i, t in enumerate(tri) if alive[i]]); us = np.unique(T2); mp = np.full(n, -1); mp[us] = np.arange(len(us)); return P[us].astype(F), mp[T2]
def nearest(X, NX, P, T, bias):
    """Closest triangle of (P, T) that looks the same way. → triangle, barycentric weights"""
    A, B, C = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; ab, ac = B - A, C - A; n = np.cross(ab, ac); l = np.maximum(np.linalg.norm(n, axis=1), 1e-12); n = n / l[:, None]; out, bar = [], []
    d00, d01, d11 = (ab * ab).sum(1), (ab * ac).sum(1), (ac * ac).sum(1); den = np.maximum(d00 * d11 - d01 * d01, 1e-20)
    for x, nx in zip(X, NX):
        q = x - A; d20, d21 = (q * ab).sum(1), (q * ac).sum(1); v = (d11 * d20 - d01 * d21) / den; w = (d00 * d21 - d01 * d20) / den; b = np.stack([1 - v - w, v, w], 1); b = np.clip(b, 0, None); b /= b.sum(1, keepdims=True); p = A * b[:, :1] + B * b[:, 1:2] + C * b[:, 2:]; d = ((p - x) ** 2).sum(1) + bias ** 2 * (1 - n @ nx); i = int(d.argmin()); out.append(i); bar.append(b[i])
    return np.array(out), np.array(bar)
def far_lod(P, T, U, isl, tris, S, weight=None):
    """→ P, T, uv per corner; every triangle takes its picture from one island only."""
    P2, T2 = simplify(P, T, tris, weight); c = np.cross(P2[T2[:, 1]] - P2[T2[:, 0]], P2[T2[:, 2]] - P2[T2[:, 0]]); c /= np.maximum(np.linalg.norm(c, axis=1, keepdims=True), 1e-20); ti, _ = nearest(P2[T2].mean(1), c, P, T, S * .12); U2 = np.zeros((len(T2), 3, 2), F)
    for k in np.unique(isl[ti]):
        f = np.nonzero(isl[ti] == k)[0]; g = np.nonzero(isl == k)[0]; j, b = nearest(P2[T2[f]].reshape(-1, 3), np.repeat(c[f], 3, 0), P, T[g], S * .02); U2[f] = (U[g[j]] * b[:, :, None]).sum(1).reshape(-1, 3, 2)
    return P2, T2, U2

# ---------- the middle level: near points only, collapsed along the picture's seams, so the coat stays exactly where it was ----------
def seam_lod(P, T, U, isl, tris, weight=None, half=True):
    """Half-edge collapse. Points on a seam or on the middle plane only slide along it, corners stay. → P, T, uv per corner"""
    import heapq
    P = P.astype(np.float64); n = len(P); w = np.ones(n) if weight is None else weight.astype(np.float64); tri = [list(map(int, t)) for t in T]; ti = list(map(int, isl)); uv = [dict() for _ in range(n)]; lock = np.zeros(n, bool)
    for f, t in enumerate(tri):
        for a in range(3):
            q = uv[t[a]].get(ti[f])
            if q is None: uv[t[a]][ti[f]] = U[f, a]
            elif np.abs(q - U[f, a]).max() > .3: lock[t[a]] = True # one island meets itself here
    c = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); ar = np.linalg.norm(c, axis=1); nn = c / np.maximum(ar, 1e-20)[:, None]; pl = np.concatenate([nn, -(nn * P[T[:, 0]]).sum(1, keepdims=True)], 1); K = pl[:, :, None] * pl[:, None, :] * (ar * w[T].mean(1))[:, None, None]
    Q = np.zeros((n, 4, 4)); [np.add.at(Q, T[:, a], K) for a in range(3)]; N = neighbours(T); line = set(); deg = np.zeros(n, int)
    for f in range(len(T)):
        for a in range(3):
            g = N[f, a]; i, j = int(T[f, (a + 1) % 3]), int(T[f, (a + 2) % 3])
            if g >= 0 and ti[g] == ti[f]: continue
            if g >= 0 and g < f: continue
            line.add((min(i, j), max(i, j))); deg[i] += 1; deg[j] += 1; e = P[j] - P[i]; l = np.linalg.norm(e); m = np.cross(e / max(l, 1e-20), nn[f]); k = np.append(m, -m @ P[i]); kk = np.outer(k, k) * l * l * (2.0 if g < 0 else .5) * (w[i] + w[j]) / 2; Q[i] += kk; Q[j] += kk # keeps the line itself in shape
    lock |= (deg != 0) & (deg != 2); F_ = [set() for _ in range(n)]; alive = [True] * len(tri); gone = [False] * n; stamp = [0] * n
    for f, t in enumerate(tri):
        for v in t: F_[v].add(f)
    ring = lambda v: {u for f in F_[v] for u in tri[f]} - {v}; key = lambda a, b: (a, b) if a < b else (b, a); heap = []
    def push(a, b): # a goes to b
        if lock[a] or (deg[a] and key(a, b) not in line): return
        h = np.append(P[b], 1); heapq.heappush(heap, (float(h @ (Q[a] + Q[b]) @ h) + 1e-7 * float(((P[a] - P[b]) ** 2).sum()) ** 2 * (w[a] + w[b]), a, b, stamp[a], stamp[b]))
    for a in range(n):
        for b in ring(a): push(a, b)
    left = len(tri)
    while left > tris and heap:
        _, a, b, sa, sb = heapq.heappop(heap)
        if gone[a] or gone[b] or stamp[a] != sa or stamp[b] != sb: continue
        sh = F_[a] & F_[b]; ra = ring(a)
        if len(ra & ring(b)) != len(sh): continue
        ok = True
        for f in F_[a] - sh:
            if ti[f] not in uv[b]: ok = False; break
            p = [P[u] for u in tri[f]]; q = [P[b] if u == a else P[u] for u in tri[f]]; n0 = np.cross(p[1] - p[0], p[2] - p[0]); n1 = np.cross(q[1] - q[0], q[2] - q[0]); l0, l1 = np.linalg.norm(n0), np.linalg.norm(n1); e2 = max(((q[i] - q[i - 1]) ** 2).sum() for i in range(3)); g = [uv[b][ti[f]] if u == a else uv[u][ti[f]] for u in tri[f]]
            if n0 @ n1 < .35 * l0 * l1 or l1 < .07 * e2 or (g[1][0] - g[0][0]) * (g[2][1] - g[0][1]) - (g[1][1] - g[0][1]) * (g[2][0] - g[0][0]) <= 1e-3: ok = False; break
        if not ok: continue
        Q[b] = Q[a] + Q[b]; w[b] = max(w[a], w[b]); gone[a] = True
        if deg[a]:
            for u in ra:
                if key(a, u) in line: line.discard(key(a, u)); (u != b) and line.add(key(u, b))
        for f in list(F_[a]):
            if f in sh:
                alive[f] = False; left -= 1
                for u in tri[f]: F_[u].discard(f)
            else: tri[f][tri[f].index(a)] = b; F_[b].add(f)
        stamp[b] += 1; r = ring(b)
        for u in r: stamp[u] += 1
        for u in r:
            push(b, u); push(u, b)
            for v in ring(u):
                if v != b: push(u, v); (v not in r) and push(v, u)
    keep = [f for f in range(len(tri)) if alive[f]]; T2 = np.array([tri[f] for f in keep]); U2 = np.array([[uv[v][ti[f]] for v in tri[f]] for f in keep], F); us = np.unique(T2); mp = np.full(n, -1); mp[us] = np.arange(len(us)); return P[us].astype(F), mp[T2], U2
