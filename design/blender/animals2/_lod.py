import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import numpy as np
from kit import *
import mesh, view
def uvislands(T, q):
    N = mesh.neighbours(T); c = np.full(len(T), -1); k = 0
    for s0 in range(len(T)):
        if c[s0] >= 0: continue
        st = [s0]; c[s0] = k
        while st:
            a = st.pop()
            for i in range(3):
                b = N[a, i]
                if b < 0 or c[b] >= 0: continue
                e = {T[a, (i + 1) % 3]: tuple(q[a, (i + 1) % 3]), T[a, (i + 2) % 3]: tuple(q[a, (i + 2) % 3])}
                if all(tuple(q[b, list(T[b]).index(v)]) == u for v, u in e.items()): c[b] = k; st.append(b)
        k += 1
    return c
argv = sys.argv[sys.argv.index("--") + 1:]; rows = []; FA = [0, 1, 3, 8]
for name in argv:
    kind = importlib.import_module(name); so = kind.solids()[0]; z = np.load(os.path.join(HERE, "work", name + ".npz")); P, T, U, co = z["l0_P"], z["l0_T"], z["l0_U"], z["l0_co"][0] / 255.; G = getattr(kind, "GROUND", 0); P = P + [0, G, 0]; S = kind.SCALE
    n = len(T); half = T[: (n if True else 0)]; m = (P[T][:, :, 0] >= 0).all(1); fe = z["l0_fe"]; T = T[m]; k = np.round(P * 1e5).astype(np.int64); uq, first, ix = np.unique(k, axis=0, return_index=True, return_inverse=True); ix = ix.reshape(-1); PT = ix[T]; ok = (PT[:, 0] != PT[:, 1]) & (PT[:, 1] != PT[:, 2]) & (PT[:, 0] != PT[:, 2]); T, PT = T[ok], PT[ok]; ncard = int(z["l0_cards"]); PP = P[first]
    # body triangles only: those before the eyes and cards
    body = np.ones(len(T), bool); f = so.big_field(PP.astype(F)); body = (np.abs(f[PT]) < S * .012).all(1); T, PT = T[body], PT[body]; us = np.unique(PT); mp = np.full(len(PP), -1); mp[us] = np.arange(len(us)); P1 = PP[us].astype(F); T1 = mp[PT]; U1 = U[T]; cells = []
    for fa in FA:
        y = P1[:, 1] - G; w = np.clip(.9 * ss(.62 * S, .42 * S, y) + .3 * (so.detail(P1) if so.detail else 0), 0, 1); q_ = np.round(U1 * 8).astype(np.int64); isl = mesh.charts(P1, T1, np.zeros(len(T1), np.int64))[0]; isl = uvislands(T1, q_); a, b, c = mesh.far_lod(P1, T1, U1, isl, 150, S, 1 + fa * w); g = so.grad(a, S * .03)[0]; g /= np.linalg.norm(g, axis=1, keepdims=True); d = ((a[:, None] - P1[None]) ** 2).sum(2).argmin(1); cc = co[first[us][d]]
        idx = b.ravel(); p = a[idx]; q = g[idx]; u = c.reshape(-1, 2); t = np.arange(len(p)).reshape(-1, 3); ccc = cc[idx]; fe_ = fe[first[us][d]][idx]; L = len(p); p2 = np.concatenate([p, p * [-1, 1, 1]]) - [0, G, 0]; q2 = np.concatenate([q, q * [-1, 1, 1]]); t2 = np.concatenate([t, t[:, ::-1] + L]); tex = {k: z["tex_" + k] / 255. for k in "nsm"}
        cells.append(view.render((p2.astype(F), q2.astype(F), np.concatenate([u, u]), t2, np.concatenate([ccc, ccc]), np.concatenate([fe_, fe_])), tex, kind.VARIANTS[list(kind.VARIANTS)[0]], (360, 320), 50, 10, None, None)); print(name, fa, len(t2), flush=True)
    rows.append(np.concatenate(cells, 1))
view.save(os.path.join(HERE, "work", "_lod.png"), np.concatenate(rows, 0))
