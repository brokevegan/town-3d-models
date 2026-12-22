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

def decimate(o, tris, weight=None, symmetric=False):
    n0 = len(o.data.loop_triangles) if False else sum(p.loop_total - 2 for p in o.data.polygons)
    if weight is not None:
        g = o.vertex_groups.new(name="keep"); q = np.round((1 - 0.72 * np.clip(weight, 0, 1)) * 20) / 20 # Decimate removes MORE where the group weight is high
        for v in np.unique(q):
            if v > 0: g.add(np.nonzero(q == v)[0].tolist(), float(v), "REPLACE")
    m = o.modifiers.new("d", "DECIMATE"); m.decimate_type = "COLLAPSE"; m.ratio = min(1.0, tris / max(n0, 1)); m.use_collapse_triangulate = True
    if weight is not None: m.vertex_group = "keep"; m.vertex_group_factor = 1.0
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
    me = decimate(o, tris, w); P, T = tris_of(me); kill(o); bpy.data.meshes.remove(me)
    if solid.half: P[np.abs(P[:, 0]) < 0.0012, 0] = 0
    mid = P[:, 0] == 0 if solid.half else np.zeros(len(P), bool); P2 = solid.onto(P, 2, cap=0.004); P2[mid, 0] = 0
    keep = np.ones(len(T), bool)
    if solid.half: keep = ~(mid[T].all(1)) # no walls on the middle plane
    T = T[keep]; used = np.unique(T); m = np.full(len(P), -1); m[used] = np.arange(len(used)); return P2[used], m[T], fine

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

def unwrap(P, T, isl):
    """Blender's unwrap, one island per chart. → uv per corner (n, 3, 2), scaled so that 1 unit = 1 metre of skin."""
    o = fast_obj(P, T); me = o.data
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
    a3 = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1) / 2; d1 = U[:, 1] - U[:, 0]; d2 = U[:, 2] - U[:, 0]; a2 = (d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) / 2
    flips = 0
    for i in np.unique(isl):
        f = isl == i; s = math.sqrt(a3[f].sum() / max(np.abs(a2[f]).sum(), 1e-12)); U[f] *= s
        if a2[f].sum() < 0: U[f, :, 0] *= -1; a2[f] *= -1
        flips += int((a2[f] <= 0).sum())
    print("  charts", len(np.unique(isl)), "flipped triangles", flips, "of", n); return U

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

def lod_from(P, T, U, tris, solid, weight=None):
    """A lighter version of a finished half mesh, keeping its place in the picture."""
    o = fast_obj(P, T); me = o.data; me.uv_layers.new(name="uv"); me.uv_layers.active.data.foreach_set("uv", U.astype(F).ravel())
    m2 = decimate(o, tris, weight); P2, T2, U2 = tris_of(m2, True); kill(o); bpy.data.meshes.remove(m2)
    if solid is not None and solid.half: # the open edge stays on the middle plane, so the two halves meet
        N = neighbours(T2)
        for a in range(3): e = N[:, a] < 0; P2[T2[e][:, [(a + 1) % 3, (a + 2) % 3]].ravel(), 0] = 0
        P2[:, 0] = np.maximum(P2[:, 0], 0)
    return P2, T2, U2
