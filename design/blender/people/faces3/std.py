# The standard head on which all hair, hats and hair accessories are modelled, and the way a sculpted form becomes small meshes.
# Measures: x = right in the picture, y = up, z = towards the viewer; half a head is 1 wide, the crown lies at 1.12, the chin at -1.08.
# At run time every head has its own width and depth at each height; the forms are stretched to it there (same tables, W and D below).
import bpy, os, sys, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clay import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
Y = A(-1.20, -1.05, -1.00, -.90, -.80, -.60, -.40, -.20, 0, .20, .40, .60, .80, 1.00, 1.08, 1.12)
W = A(.10, .163, .284, .456, .596, .791, .867, .927, .98, 1.0, .965, .889, .771, .533, .35, .164)
DF = A(.40, .637, .757, .826, .868, .887, .886, .879, .897, .913, .911, .870, .780, .545, .34, .072)
DB = A(.60, .60, .60, .60, .62, .70, .78, .933, 1.035, 1.056, 1.025, .949, .807, .536, .36, .063)  # behind the neck the head goes on straight down: hair hangs there


def wide(y): return np.interp(y, Y, W)
def deep(y, z): return np.where(z > 0, np.interp(y, Y, DF), np.interp(y, Y, DB))


def skull(off=0.0):
    def f(x, y, z):
        yy = np.clip(y, -1.2, 1.119); w, d = wide(yy), deep(yy, z); r = np.sqrt((x / w) ** 2 + (z / d) ** 2); m = np.minimum(w, d); e = (r - 1) * m
        # near the crown the tables fall quickly: an ellipsoid is the better distance there
        t = np.sqrt((x / .98) ** 2 + ((y - .14) / .985) ** 2 + (z / .98) ** 2); top = (t - 1) * .98; k = np.clip((y - .45) / .35, 0, 1); return e * (1 - k) + top * k - off
    return Prim(f, (-1.2 - off, -1.3, -1.3 - off), (1.2 + off, 1.2 + off, 1.2 + off))


SLOTS = ["hair", "light", "deep", "acc", "hat", "hat2", "white", "gold", "dark", "red", "thin", "navy"]  # thin: hair through which the skin is seen


class Part:
    """One part of the wardrobe: forms (closed volumes) and ribbons (brush strokes) in three finenesses."""
    def __init__(s, name): s.name = name; s.lv = {q: [] for q in (1, 2, 3)}; s.meta = {}
    def form(s, vox, slot="hair", tris=(3000, 900, 240), relax=2, dirt=.55, tone=None, uv=None, smooth=0, group=0, keep=None):
        """vox: the grid with the sculpted form. Its normals come from the fine form, so few triangles still look round.
        slot: a name, or a function of the points that gives names' numbers; tone: light and dark painted on; keep: 0..1, where the net must stay finer (an outline that is seen close by)."""
        if smooth: vox.smooth(smooth)
        m = vox.mesh(); m.relax(relax); N = m.N; cr = np.clip(m.crease(2), -1, 1); hi = m.P
        me = bpy.data.meshes.new("m"); T = np.vstack([m.Q[:, [0, 1, 2]], m.Q[:, [0, 2, 3]], m.T]) if len(m.T) else np.vstack([m.Q[:, [0, 1, 2]], m.Q[:, [0, 2, 3]]])
        me.from_pydata(hi.tolist(), [], T.tolist()); me.update(); o = bpy.data.objects.new("m", me); bpy.context.scene.collection.objects.link(o)
        from mathutils.kdtree import KDTree
        if keep is not None:
            g = o.vertex_groups.new(name="k"); w = np.clip(keep(hi), 0, 1)
            for i in np.nonzero(w > .02)[0]: g.add([int(i)], float(w[i]), "REPLACE")
        kd = KDTree(len(hi))
        for i, p in enumerate(hi): kd.insert(p, i)
        kd.balance(); print(s.name, slot if isinstance(slot, str) else "mixed", "fine:", len(T))
        for q, n in zip((1, 2, 3), tris):
            if not n: continue
            md = o.modifiers.new("d", "DECIMATE"); md.ratio = min(1, n / len(T)); md.use_symmetry = False
            if keep is not None: md.vertex_group = "k"; md.invert_vertex_group = True; md.vertex_group_factor = 1.0
            dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); k = e.to_mesh(); k.calc_loop_triangles()
            P = np.array([v.co[:] for v in k.vertices]); I = np.array([t.vertices[:] for t in k.loop_triangles]); e.to_mesh_clear(); o.modifiers.remove(md)
            idx = np.array([kd.find(p)[1] for p in P]); n_ = N[idx].copy()
            if q > 1: # the coarse forms take the mean direction of their surroundings
                for a, p in enumerate(P): r = [i for _, i, _ in kd.find_range(p, .07 * q)]; n_[a] = N[r].mean(0) if r else n_[a]
                n_ /= np.linalg.norm(n_, axis=1, keepdims=True) + 1e-9
            sh = np.clip(1 - dirt * np.clip(cr[idx], 0, 1) + .10 * np.clip(-cr[idx], 0, 1), .25, 1.1)
            if tone is not None: sh = sh * tone(P)
            u = np.stack([np.arctan2(P[:, 0], P[:, 2]) * .9, P[:, 1]], 1) if uv is None else uv(P)
            s.lv[q].append(dict(P=P, N=n_, I=I, U=u, S=slot(P) if callable(slot) else np.full(len(P), SLOTS.index(slot)), A=sh, G=np.full(len(P), group))); print("  level", q, len(I))
        bpy.data.objects.remove(o); return s
    def ribbons(s, C, lines, w, slot="light", off=.006, levels=(1,), seg=7, tone=1.0, wide_at=(.25, .85, 1, .9, .2), group=0):
        """Brush strokes on the form C: flat bands, two triangles a step."""
        P, N, I, U = [], [], [], []
        for L in lines:
            p = C.pull(curve(L, seg + 1), off); n = C.normal(p); t = np.gradient(p, axis=0); b = np.cross(n, t); b /= np.linalg.norm(b, axis=1, keepdims=True) + 1e-9
            h = np.interp(np.linspace(0, 1, seg + 1), np.linspace(0, 1, len(wide_at)), wide_at) * w; a = len(P) * 1; base = sum(len(x) for x in P)
            q = np.empty((2 * (seg + 1), 3)); q[0::2] = p - b * h[:, None]; q[1::2] = p + b * h[:, None]; q = C.pull(q, off, 4); P.append(q); N.append(np.repeat(n, 2, 0)); U.append(np.stack([np.tile([0, .1], seg + 1), np.repeat(np.linspace(0, .6, seg + 1), 2)], 1))
            for i in range(seg): j = base + 2 * i; I += [[j, j + 1, j + 3], [j, j + 3, j + 2]]
        if not P: return s
        P, N, U, I = np.vstack(P), np.vstack(N), np.vstack(U), np.array(I)
        g = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); f = (g * N[I[:, 0]]).sum(1) < 0; I[f] = I[f][:, ::-1]
        for q in levels: s.lv[q].append(dict(P=P, N=N, I=I, U=U, S=np.full(len(P), SLOTS.index(slot)), A=np.full(len(P), float(tone)), G=np.full(len(P), group)))
        return s
    def save(s):
        os.makedirs(OUT, exist_ok=True); d = {}
        for q, L in s.lv.items():
            if not L: continue
            n = np.cumsum([0] + [len(x["P"]) for x in L]); d[f"{q}I"] = np.vstack([x["I"] + a for x, a in zip(L, n)]).astype(np.uint16)
            for k, t in (("P", np.float32), ("N", np.float32), ("U", np.float32), ("S", np.uint8), ("A", np.float32), ("G", np.uint8)): d[f"{q}{k}"] = np.concatenate([x[k] for x in L]).astype(t)
            print("saved", s.name, "level", q, len(d[f"{q}I"]), "triangles", len(d[f"{q}P"]), "points")
        import json
        np.savez_compressed(os.path.join(OUT, s.name.replace(":", "-") + ".npz"), meta=np.array(json.dumps(s.meta)), **d)


def around(C, c0, phi, el): d = A(math.cos(el) * math.sin(phi), math.sin(el), math.cos(el) * math.cos(phi)); return C.pull(c0 + d * 1.7, 0.0, 30)


def cee(p, n, r, a0, a1, up=(0, 1, 0)):
    """The points of a curl drawn as a C on the surface at p."""
    e = np.cross(A(*up), n); e /= np.linalg.norm(e) + 1e-9; f = np.cross(n, e); t = np.radians(np.linspace(a0, a1, 9)); k = np.linspace(1.1, .62, 9); return p + (e * np.cos(t)[:, None] + f * np.sin(t)[:, None]) * (r * k)[:, None]


# ---------- tools for hair and hats ----------
def clumps(L, u=(-.40, .80, .45), dark=.62, light=1.10, seam=.60):
    """Light and shadow of round tufts, each for itself: L = [(middle, radius)]. Lighter above, darker below, a soft dark line where two of them meet."""
    c = np.array([q for q, _ in L]); r = np.array([k for _, k in L]); u = A(*u) / np.linalg.norm(u)
    def f(P):
        d = np.linalg.norm(P[:, None] - c[None], axis=2) / r[None]; i = np.argsort(d, 1)[:, :2]; j = np.arange(len(P)); a, b = d[j, i[:, 0]], d[j, i[:, 1]]
        t = ((P - c[i[:, 0]]) @ u) / r[i[:, 0]]; return lerp(dark, light, step(-.75, .75, t)) * lerp(seam, 1, step(.0, .22, b - a))
    return f


def angle(x, z): return np.arctan2(x, z)      # 0 = the nose, half a turn = behind
def shell(off, line, lo=-1.3, k=.05):
    """A cap of hair of the thickness off, above the line: line = [(degrees from the nose, height)], the same on both sides."""
    a, h = np.radians([q[0] for q in line]), [q[1] for q in line]; S = skull(off)
    return Prim(lambda x, y, z: smax(S(x, y, z), (np.interp(np.abs(angle(x, z)), a, h) - y) * .8, k), (-1.35 - off, lo, -1.4 - off), (1.35 + off, 1.3 + off, 1.35 + off))


def onskull(deg, y, off=0.0):
    """A point on the standard head: degrees from the nose (+ = right in the picture), height, distance."""
    C = Clay(); C.add(skull(off)); d = math.radians(deg); return C.pull(A(1.2 * math.sin(d), y, 1.2 * math.cos(d)), 0, 20)
