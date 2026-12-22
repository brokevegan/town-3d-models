# Town people: sculpting with distance fields. A field is a function of many points (n,3) -> distance to a surface
# (negative inside). Simple shapes melt into each other with smin / are carved with smax, so results look modelled, not
# assembled. `organic` turns a field into a Mesh of any size; `settle` lays an existing mesh onto a field.
from core import *
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def ell(p, c, r, R=None):
    """Ellipsoid: centre, three radii; R: a 3x3 turn."""
    q = p - np.array(c); q = q @ R if R is not None else q; r = np.array(r); k0 = np.linalg.norm(q / r, axis=1); k1 = np.linalg.norm(q / (r * r), axis=1); return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
def cap(p, a, b, ra, rb=None, flat=None):
    """A rod from a to b whose radius goes from ra to rb. flat=(axis, factor): thinner (<1) or wider along that direction."""
    a, b = np.array(a, float), np.array(b, float); rb = ra if rb is None else rb; k = 1
    if flat is not None: n = unit(np.array(flat[0], float)); g = 1 / flat[1] - 1; p = p + np.outer((p - a) @ n, n) * g; b = b + n * np.dot(b - a, n) * g; k = min(1, flat[1])
    pa, ba = p - a, b - a; h = np.clip(pa @ ba / max(ba @ ba, 1e-12), 0, 1); return (np.linalg.norm(pa - h[:, None] * ba, axis=1) - (ra + (rb - ra) * h)) * k
def bar(p, c, s, r=.02, R=None):
    """A box with rounded edges: centre, half sizes, edge radius."""
    q = p - np.array(c); q = q @ R if R is not None else q; d = np.abs(q) - np.array(s) + r; return np.linalg.norm(np.maximum(d, 0), axis=1) + np.minimum(d.max(axis=1), 0) - r
def ring(p, c, R, r, n=(0, 1, 0)): n = unit(np.array(n, float)); q = p - np.array(c); h = q @ n; return np.hypot(np.linalg.norm(q - np.outer(h, n), axis=1) - R, h) - r
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def ga(x, s): return np.exp(-(x / s) ** 2)
def grad(f, p, e=2e-3): G = np.stack([f(p + np.array(v) * e) - f(p - np.array(v) * e) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], axis=1); return G / np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-9)
def settle(X, f, n=5, most=.25):
    """Moves points onto the surface of f along its slope."""
    X = np.array(X, float)
    for _ in range(n): d = f(X); X = X - grad(f, X) * np.clip(d, -most, most)[:, None] * .9
    return X
def organic(f, lo, hi, step, tris=None, slot="skin", tone=1.0, reg="", smooth_=1):
    """A closed mesh of field f inside the box lo..hi (surface nets), cells of size step, reduced to about `tris` triangles."""
    lo, hi = np.array(lo, float), np.array(hi, float); n = np.ceil((hi - lo) / step).astype(int) + 1; ax = [lo[i] + np.arange(n[i]) * step for i in range(3)]; G = np.stack(np.meshgrid(*ax, indexing="ij"), axis=-1).reshape(-1, 3); D = np.concatenate([f(G[i:i + 200000]) for i in range(0, len(G), 200000)]).reshape(n); I = D < 0
    c = np.zeros(n - 1, int); P = np.zeros((*(n - 1), 3)); W_ = np.zeros(n - 1); off = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]; sl = lambda o: tuple(slice(o[i], n[i] - 1 + o[i]) for i in range(3))
    for a in off:
        c += I[sl(a)]
        for d in range(3):
            if a[d]: continue
            b = list(a); b[d] = 1; A, B = D[sl(a)], D[sl(b)]; x = (A < 0) != (B < 0); t = np.where(x, A / np.where(x, A - B, 1), 0)
            for q in range(3): P[..., q] += np.where(x, a[q] + (t if q == d else 0), 0)
            W_ += x
    act = (c > 0) & (c < 8); num = np.full(n - 1, -1); num[act] = np.arange(act.sum()); ijk = np.argwhere(act); V = lo + (ijk + P[act] / np.maximum(W_[act], 1)[:, None]) * step; F = []
    for d in range(3):
        u, v = (d + 1) % 3, (d + 2) % 3; s0 = [slice(1, n[i] - 1) for i in range(3)]; s0[d] = slice(0, n[d] - 1); s1 = list(s0); s1[d] = slice(1, n[d]); A, B = I[tuple(s0)], I[tuple(s1)]
        for flip, x in ((0, A & ~B), (1, ~A & B)):
            q = np.argwhere(x); q += np.array([0 if i == d else 1 for i in range(3)])
            def at(du, dv): r = q.copy(); r[:, u] -= du; r[:, v] -= dv; return num[r[:, 0], r[:, 1], r[:, 2]]
            f4 = np.stack([at(0, 0), at(1, 0), at(1, 1), at(0, 1)], axis=1); F.append(f4[:, ::-1] if flip else f4)
    F = np.vstack(F); F = F[(F >= 0).all(axis=1)]; V = settle(V, f, 3, step); m = Mesh(); m.v = list(V); m.f = [tuple(int(i) for i in t) for t in F]; m.a = [(slot, tone, reg)] * len(F); m.w = [np.zeros(NB)] * len(V)
    if tris: m = reduce(m, tris); m.v = list(settle(m.v, f, 2, step))
    return m
def reduce(m, tris, keep=None):
    """Fewer triangles (Blender's collapse), keeping weights, slots, tones and regions. keep(point) -> 0..1: how much to protect a place."""
    import bpy
    me = bpy.data.meshes.new("r"); me.from_pydata([tuple(p) for p in m.v], [], [list(f) for f in m.f]); ob = bpy.data.objects.new("r", me); bpy.context.collection.objects.link(ob); kinds = sorted(set(m.a)); ki = {a: i for i, a in enumerate(kinds)}
    for _ in kinds: me.materials.append(None)
    me.polygons.foreach_set("material_index", [ki[a] for a in m.a]); now = sum(len(f) - 2 for f in m.f); mod = ob.modifiers.new("d", "DECIMATE"); mod.ratio = min(1, tris / now)
    if keep: vg = ob.vertex_groups.new(name="k"); [vg.add([i], 1 - float(keep(p)), "REPLACE") for i, p in enumerate(m.v)]; mod.vertex_group = "k"; mod.vertex_group_factor = 1.0
    dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg).to_mesh(); o = Mesh(); src = np.array(m.v); Ws = np.array(m.w); from mathutils.kdtree import KDTree; kd = KDTree(len(src)); [kd.insert(Vector(p), i) for i, p in enumerate(src)]; kd.balance()
    for v in ev.vertices:
        p = np.array(v.co); nb = kd.find_n(v.co, 3); w = np.array([1 / (d + 1e-5) for _, _, d in nb]); w /= w.sum(); o.v.append(p); o.w.append((Ws[[i for _, i, _ in nb]] * w[:, None]).sum(axis=0))
    o.f = [tuple(p.vertices) for p in ev.polygons]; o.a = [kinds[p.material_index] for p in ev.polygons]; bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); return o
