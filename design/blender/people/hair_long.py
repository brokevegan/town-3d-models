# Town people: long and tied hair (shoulder wavy long longbangs sweptlong longcurly halfup pony highpony bun messybun bunlow manbun spacebuns
# braid braids crownbraid pigtails).
#   How it works: 1. a FLOW says how the hair is combed: a net of guide lines from the root to the end (H.down = from a parting, H.gather = pulled
#   to one place, H.fringe, H.tail, H.knob).  2. H.sheet lays a closed surface on the flow (the body of the hair, all levels of detail).
#   3. H.lock lays single thick locks on it, arched and pointed, given in the coordinates of the flow: they can never leave it or cut through it.
#   Levels 2 and 3 are the same flows with fewer points and without locks, so the outline is the same.
#   python design/blender/any.py --online design/blender/people/hair_long.py view shoulder bun q=0      quick pictures without the app (out/view-hl-*.png)
import sys, os, time
T0 = time.time()
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from hair import *
AX = Hair.AX
def dr(t, ph): return V3(math.sin(ph) * math.sin(t), math.cos(ph), math.sin(ph) * math.cos(t))
def tp_of(u): return math.atan2(u[0], u[2]), math.acos(max(-1.0, min(1.0, float(u[1]))))
def f_ph(u): return tp_of(u)[1]
def angle(u, v): return math.acos(max(-1.0, min(1.0, float(np.dot(u, v)))))
def sl(u, v, k): w = angle(u, v); return unit(u * math.sin((1 - k) * w) + v * math.sin(k * w)) if .02 < w < 3.1 else unit(lerp(u, v, k))
def even(P, n): P = np.array(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; x = np.linspace(0, L[-1], n); return np.column_stack([np.interp(x, L, P[:, c]) for c in range(3)])
def soften(G, n, closed): # neighbours share their way, roots stay where they are
    for _ in range(n):
        if closed: G[:, 1:] = (np.roll(G, 1, 0)[:, 1:] + 2 * G[:, 1:] + np.roll(G, -1, 0)[:, 1:]) / 4
        else: G[1:-1, 1:] = (G[:-2, 1:] + 2 * G[1:-1, 1:] + G[2:, 1:]) / 4
    return G
def spaced(G, n):
    """n of many guide lines, spread evenly over the surface (a little closer together at both edges)."""
    m = G.shape[1]; d = np.linalg.norm(np.diff(G[:, [m // 4, m // 2, 3 * m // 4]], axis=0), axis=2).max(axis=1) + 1e-5; c = np.r_[0, np.cumsum(d)]; x = np.linspace(0, 1, n); x = lerp(x, x * x * (3 - 2 * x), .35) * c[-1]; i = np.interp(x, c, np.arange(len(G))); a = np.minimum(i.astype(int), len(G) - 2); u = (i - a)[:, None, None]; return G[a] * (1 - u) + G[a + 1] * u
# where the columns of a surface run, per level: round the hairline (one side, dense at temple and ear) and from the parting to the back
RING = ([0, .16, .32, .48, .64, .78, .90, .98, 1.05, 1.12, 1.18, 1.24, 1.36, 1.55, 1.76, 1.90, 2.02, 2.16, 2.34, 2.56, 2.84, pi], [0, .32, .64, .90, 1.05, 1.18, 1.36, 1.76, 2.02, 2.34, 2.84, pi], [0, .48, .90, 1.05, 1.24, 1.76, 2.16, pi], [0, .64, 1.05, 1.55, 2.16, pi])
NEAR = [0, .32, .64, .90, 1.05, 1.12, 1.18, 1.24, 1.36, 1.76, 1.90, 2.02, 2.16, 2.34, 2.56, 2.84, pi]
COMB = ([0, .04, .09, .15, .22, .30, .38, .47, .56, .66, .77, .88, 1], [0, .04, .15, .30, .47, .66, .88, 1], [0, .09, .22, .38, .56, .77, 1], [0, .22, .56, 1])

class Flow:
    """Guide lines side by side: G[i][j] = guide i, row j from root to end; N = away from the head. a counts guides, v goes from 0 (root) to 1 (end)."""
    def __init__(s, G, out=None, N=None, closed=False):
        s.G = G = np.array(G, float); s.n, s.m = G.shape[:2]; s.closed = closed; s.cut = (); s.root = np.zeros(s.n)      # root 0: the guide begins in the skin (hairline), 1: it begins above it (parting)
        A = np.roll(G, -1, 0) - np.roll(G, 1, 0) if closed else np.gradient(G, axis=0); R = np.gradient(G, axis=1)
        if N is None:
            O = np.array([[out(p) for p in g] for g in G]); C = np.cross(R, A); l = np.linalg.norm(C, axis=2, keepdims=True); C = np.where(l > 1e-8, C / np.maximum(l, 1e-12), O); C = np.where((C * O).sum(axis=2, keepdims=True) < 0, -C, C); f = np.clip(np.linalg.norm(A, axis=2, keepdims=True) / .03, 0, 1) * .85; N = C * f + O * (1 - f)
            for _ in range(2):
                P = N.copy(); N[:, 1:-1] += (P[:, :-2] + P[:, 2:]) * .5
                if closed: N += (np.roll(P, 1, 0) + np.roll(P, -1, 0)) * .5
                else: N[1:-1] += (P[:-2] + P[2:]) * .5
        s.N = np.array(N, float); s.N /= np.maximum(np.linalg.norm(s.N, axis=2, keepdims=True), 1e-9); s.long = np.linalg.norm(np.diff(G, axis=1), axis=2).sum(axis=1)
    def at(s, a, v):
        a = a % s.n if s.closed else min(max(a, 0), s.n - 1.00001); x = min(max(v, 0), 1) * (s.m - 1); i, j = int(a), min(int(x), s.m - 2); u, w = a - i, x - j; k = (i + 1) % s.n; f = lambda M: (M[i, j] * (1 - w) + M[i, j + 1] * w) * (1 - u) + (M[k, j] * (1 - w) + M[k, j + 1] * w) * u
        p = f(s.G); p = p + (lerp(s.G[i, -1] - s.G[i, -2], s.G[k, -1] - s.G[k, -2], u) * (v - 1) * (s.m - 1) if v > 1 else lerp(s.G[i, 1] - s.G[i, 0], s.G[k, 1] - s.G[k, 0], u) * v * (s.m - 1) if v < 0 else 0); return p, unit(f(s.N))
    def steps(s, n, v0=0.0, v1=1.0, a=None):
        """n heights from v0 to v1, close together where the hair bends, wide where it hangs straight."""
        G = s.G if a is None else s.G[[int(a) % s.n]]; D = np.diff(G, axis=1); l = np.linalg.norm(D, axis=2); t = D / np.maximum(l[..., None], 1e-9); b = np.arccos(np.clip((t[:, 1:] * t[:, :-1]).sum(axis=2), -1, 1)); w = l * 1.3 + (np.pad(b, ((0, 0), (1, 0))) + np.pad(b, ((0, 0), (0, 1)))) * .22
        c = np.r_[0, np.cumsum(w.mean(axis=0))]; V = np.linspace(0, 1, s.m); g = w.mean() * (s.m - 1); f = lambda v: float(np.interp(v, V, c)) + (max(0, v - 1) + min(0, v)) * g; return [float(np.interp(y, c, V)) if 0 <= y <= c[-1] else y / g if y < 0 else 1 + (y - c[-1]) / g for y in np.linspace(f(v0), f(v1), n)]
    def sunk(s, depth, share=.2, root=0.0, both=(1, 1), late=0.0):
        """The same flow with both outer edges (and the roots) pressed down into the hair below, so that no rim is seen."""
        i = np.arange(s.n) / (s.n - 1); e = np.maximum(both[0] * (1 - np.array([smooth(0, share, x) for x in i])), both[1] * (1 - np.array([smooth(0, share, 1 - x) for x in i]))); k = np.array([1 - smooth(0, .22, x) for x in np.linspace(0, 1, s.m)]); z = np.array([smooth(0, late, x) if late else 1.0 for x in np.linspace(0, 1, s.m)]); F_ = Flow(s.G - s.N * (np.maximum(e[:, None] * z[None, :] * depth, k[None, :] * root))[..., None], N=s.N, closed=s.closed); F_.root, F_.cut = s.root, s.cut; return F_
    def spread(s, n, v=.5, lo=0.0, hi=1.0, phase=.5):
        """n places at equal distances across the flow, measured at height v."""
        c = min(s.m - 1, int(v * (s.m - 1))); X = s.G[:, c]; X = np.vstack([X, X[:1]]) if s.closed else X; d = np.linalg.norm(np.diff(X, axis=0), axis=1); d[list(s.cut)] = 1e-4; L = np.r_[0, np.cumsum(d)]; return [float(np.interp(lerp(lo, hi, (i + phase) / n) * L[-1], L, np.arange(len(L)))) for i in range(n)]
    def waved(s, side, off, turns, phase, start=.18):
        """The same hair in waves: side and off = how far they go sideways and off the head, phase(i) for guide i."""
        G = s.G.copy(); T = np.gradient(s.G, axis=1); T /= np.maximum(np.linalg.norm(T, axis=2, keepdims=True), 1e-9); S = np.cross(s.N, T); v = np.linspace(0, 1, s.m); k = np.clip((v - start * .4) / start, 0, 1) ** 1.5
        for i in range(s.n): q = 2 * pi * turns * v + phase(i); G[i] += S[i] * (side * k * np.sin(q))[:, None] + s.N[i] * (off * k * np.cos(q))[:, None]
        F_ = Flow(G, N=s.N, closed=s.closed); F_.root, F_.cut = s.root, s.cut; return F_
    def keep(s, a, lean=0.0):
        """A lock at guide a that drifts by lean stays on its own side of a slit (cut: where hair that lies over the shoulder parts into front and back)."""
        b = a + lean
        for c in s.cut: a = (c if a - c < .5 else c + 1) if c < a < c + 1 else a; b = min(b, c) if a <= c else max(b, c + 1)
        return a, b - a

def holds(B, V, at):
    """The kit ties every point to the control points nearest to it. My points know their own place on the head (Long.pt), so that is what counts; the weights go in fifteenths, all other points stay as the kit ties them."""
    key = lambda p: tuple(int(x) for x in np.round(np.asarray(p, float) / 7.0 * 32767))
    if not hasattr(B, "hold_"):
        old = B.bind
        def bind(P):
            P = np.asarray(P, float); A = [B.hold_.get(key(p)) for p in P]; mine = np.array([a is not None for a in A], bool)
            if not mine.any(): return old(P)
            I, q = old(np.array([p if a is None else a for p, a in zip(P, A)])); w = np.round(q / 17.0).astype(int); w[np.arange(len(w)), np.argmax(q, axis=1)] += 15 - w.sum(axis=1); o = np.argsort(I, axis=1); return np.where(mine[:, None], np.take_along_axis(I, o, axis=1), I), np.where(mine[:, None], np.take_along_axis(w, o, axis=1) * 17, q)
        B.bind = bind
    B.hold_ = {key(p): at[i] for i, p in enumerate(V) if i in at}

BODIES = (({}, None), (dict(fem=1), "oval"), (dict(masc=1), "square"), (dict(masc=1, heavy=.9), "jowl"), (dict(kid=1, masc=.1), "round"), (dict(fem=1, elder=1), "thin"), (dict(masc=1, slim=.5), "diamond"), (dict(fem=1), "long"), (dict(fem=1, elder=1, heavy=.4), "soft"), (dict(fem=1, heavy=.8), "round"))
def rest(B): return getattr(B, "rest_", B.shaped)      # the body as it stands still: the sheet mode `pose=` bends B.shaped
RUFF = ((-.15, .120), (-.06, .125), (.02, .122), (.09, .114), (.15, .098), (.21, .074), (.27, .050), (.33, .032))      # height over the foot of the neck, distance from the skin: every collar of the shirts and jackets has room below it
def stoop(B, P, W_, mix, face):
    """Old people stand a little bent (figure.js: spine, chest, neck, head): the back comes towards the hair, so the clearance over the clothes is measured like that."""
    V = rest(B)(P, W_, mix, face); k = mix.get("elder", 0)
    if not k: return V
    W_ = np.asarray(W_, float); Q = B.joints(mix); G, X, out = {"root": np.eye(3)}, {"root": Q["root"]}, np.zeros_like(V); T_ = {b: np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]) for b, a in (("spine", .055 * k), ("chest", .085 * k), ("neck", -.02 * k), ("head", -.16 * k))}      # the head a little further back than there: people look around and up
    for b in BONES[1:]: p = PARENT[b]; X[b] = X[p] + G[p] @ (Q[b] - Q[p]); G[b] = G[p] @ T_.get(b, np.eye(3))
    for i, b in enumerate(BONES): out += W_[:, i:i + 1] * ((V - Q[b]) @ G[b].T + X[b])
    return out
def hull(B, m, more=.050):
    """What hanging hair lies on: the shirt of the kit, further out by the thickness of a jacket, and a funnel round the neck that holds the collars. A shape of its own, so that the hair does not depend on the clothes of other files."""
    keep = [f for f, a in zip(m.f, m.a) if a[0] == "top"]; V = np.array(m.v); N = np.zeros_like(V)
    for f in keep:
        for i in range(1, len(f) - 1): a, b, c = V[f[0]], V[f[i]], V[f[i + 1]]; n = np.cross(b - a, c - a); N[f[0]] += n; N[f[i]] += n; N[f[i + 1]] += n
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); P = [p + n * more for p, n in zip(V, N)]; W_ = list(m.w); F_ = [tuple(f) for f in keep]; k = 28; o = len(P)
    for h, off in RUFF: Q = [B.neck(2 * pi * i / k, h, off) for i in range(k)]; P += Q; W_ += [B.weights(q, ("head", "neck", "torso")) for q in Q]
    ring = [(o + j * k + i, o + j * k + (i + 1) % k, o + (j + 1) * k + (i + 1) % k, o + (j + 1) * k + i) for j in range(len(RUFF) - 1) for i in range(k)]; f = ring[0]; n = np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]])
    if n[2] < 0: ring = [r_[::-1] for r_ in ring]      # the first one lies in front of the neck
    return np.array(P), np.array(W_), F_ + ring
def bodies(B):
    """Skin of head and neck, the shirt of the kit and the hull for hanging hair on every kind of body, as trees that know the distance to them."""
    if not hasattr(B, "skins_"):
        import clothes
        m = clothes.shirt(B, 1)[0]      # the kit's own shirt: clothes_tops.py puts another one under the same name into PARTS, and the hair must not depend on which file was loaded first
        ids = [i for i, x in enumerate(B.reg) if x in ("head", "neck")]; tr = lambda V, F_: BVHTree.FromPolygons([Vector(p) for p in V], [tuple(int(i) for i in f) for f in F_]); keep = [f for f, a in zip(m.f, m.a) if a[0] == "top"]; B.skins_ = []; HV, HW, HF = hull(B, m)
        for mix, face in BODIES: face = face if face in B.heads else None; B.skins_.append(((mix, face), tr(rest(B)(B.V, B.W, mix, face), [B.F[i] for i in ids]), tr(stoop(B, np.array(m.v), np.array(m.w), mix, face), keep), tr(stoop(B, HV, HW, mix, face), HF)))
    return B.skins_
def lack(tree, p, need, way, far=.16):
    """What is missing until p lies `need` outside the head: a ray outwards tells whether it is inside (the folds of the flattened ears have no reliable normals)."""
    h = tree.ray_cast(Vector(p), Vector(way), far)
    if h[0] is not None: return h[3] + need
    q, _, _, d = tree.find_nearest(Vector(p), max(need, 1e-4)); return need - d if q is not None else 0
def over(tree, p, need, reach=.08):
    """The same for clothes, along their normal; next to an open edge the normal says nothing."""
    q, n, i, d = tree.find_nearest(Vector(p), max(need, reach))
    if q is None or d < 1e-6: return 0, None
    n = np.array(n); c = float(np.dot(np.array(p) - np.array(q), n)) / d; return (need - d * (1 if c > 0 else -1), n) if abs(c) > .8 and d * (1 if c > 0 else -1) < need else (0, None)

class SoftTree:
    """A tree for the baked shadow in which locks darken each other only half as much: with so few points a covered lock would show a black field where it comes out."""
    def __init__(s, tree, soft, pts=()):
        from mathutils.kdtree import KDTree
        s.tree, s.soft, s.own = tree, soft, KDTree(max(1, len(pts)))
        for i, p in enumerate(pts): s.own.insert(p, i)
        s.own.balance()
    def ray_cast(s, o, d, dist=9.0):
        h = s.tree.ray_cast(o, d, dist)
        if h[0] is None: return h
        if s.soft[h[2]]: return h[0], h[1], h[2], lerp(h[3], dist, .55)
        if h[1].dot(d) > 0:      # a lock that dips under the closed surface and looks at it from below: on another body this piece can come out, so it stays nearly as light as its neighbours
            q = s.own.find(o)
            if q[0] is not None and q[2] < .0155: return h[0], h[1], h[2], lerp(h[3], dist, .80)
        return h
    def __getattr__(s, k): return getattr(s.__dict__["tree"], k)
class SoftMesh(Mesh):
    def bvh(s): return SoftTree(super().bvh(), [k for f, k in zip(s.f, s.soft) for _ in range(len(f) - 2)], [s.v[i] for i in sorted({i for f, k in zip(s.f, s.soft) if k for i in f})])

class Long(Hair):
    def __init__(s, B, q, seed=1): super().__init__(B, q, seed); s.ln = hairline(); s.nrm = s.N; s.hold, s.on, s.skin, s.inner = {}, None, [], []; s.locks, s.is_lock, s.hung, s.loose = set(), False, set(), False; s.vol = lambda t, ph: .05
    def out(s, p): return unit(V3(p[0], (p[1] - s.B.SC[1]) * smooth(-.15, .20, p[1] - s.B.SC[1]), p[2] - lerp(AX, s.B.SC[2], smooth(-.1, .2, p[1] - s.B.SC[1]))))
    def wt(s, p, sway=0.0):
        """What lies on the shoulders stays there when the head turns; `sway`: the part that swings after the head."""
        y = p[1] - CHIN; k = .70 * smooth(.02, -.36, y) + .25 * smooth(-.28, -.80, y); n = k * .45 * smooth(-.75, -.30, y); t = sway * smooth(.02, -.50, y); w = np.round(np.array([k, n, t]) * 32) / 32; k, n, t = w; return W(head=(1 - k) * (1 - t), neck=n * (1 - t), chest=(k - n) * (1 - t), tail=t)      # not the weights of the skin below: with them the neck pulls the hair in at the nape
    def pt(s, p, n, w=None, at=None):
        """at: the place on the hair or head this point goes with when body and face change shape (s.on: one place for everything that follows, such as a bun)."""
        s.N.append(unit(n)); i = s.m.vert(p, s.wt(p, .22) if w is None else w(p) if callable(w) else w); s.hold[i] = s.on if s.on is not None else p if at is None else at; return i
    def hangs(s, F_): return (F_.G[:, -1, 1] < CHIN - .04) & s.loose      # strands that end below the chin lie on collars and jackets, tied ones stay close to the neck
    def lie(s, F_, skin=.016, cloth=.060, root=0.0, most=.075):
        """Lifts a flow off the head, the neck and the clothes, on every kind of body. root: how much of the distance counts at the very beginning."""
        G = s_ = F_.G.copy(); n, m = G.shape[:2]; W_ = np.array([s.wt(p, .22) for p in G.reshape(-1, 3)]); rt = np.broadcast_to(np.array(root, float), (n,)).copy(); F_.root = rt; k = np.array([lerp(rt, 1, smooth(0, .14, j / (m - 1))) for j in range(m)]).T.ravel()
        fall = s.hangs(F_); hg = np.repeat(fall, m); most = np.where(fall, .21, most)[:, None, None]
        for _ in range(6 if fall.any() else 3):
            P = G.reshape(-1, 3); U = np.zeros_like(P); best = np.zeros(len(P))
            for mix, sk, sh, hu in bodies(s.B):
                Q = rest(s.B)(P, W_, *mix) if mix[0] else P; Z = stoop(s.B, P, W_, *mix) if mix[0].get("elder") else Q
                for i, p in enumerate(Q):
                    y = p[1] - CHIN
                    if y > -.15:      # the neck fold of heavy people needs room for the surface and the locks over it
                        w = s.out(p); l = lack(sk, p, skin * k[i] + .026 * k[i] * gauss(P[i][1] - CHIN - .30, .16) * smooth(1.7, 2.4, abs(math.atan2(P[i][0], P[i][2] - AX))), w) * min(1, k[i] * 2)
                        if l > best[i]: best[i] = l; U[i] = w * l
                    if y < (.24 if hg[i] else .10):
                        l, w = over(hu, Z[i], (.046 if Z is Q else .062) * smooth(.24, -.02, y), .24) if hg[i] else over(sh, Z[i], cloth * smooth(.10, -.06, y))
                        if l > best[i]: best[i] = l; U[i] = w * l
            if best.max() < .002: break
            U = U.reshape(n, m, 3); V = U.copy(); V[1:-1] = np.where(np.linalg.norm(U[1:-1], axis=2, keepdims=True) > 1e-6, U[1:-1], (U[:-2] + U[2:]) / 3); V[:, 1:-1] = V[:, 1:-1] * .6 + (V[:, :-2] + V[:, 2:]) * .25; G = G + V; X = G - s_; l_ = np.linalg.norm(X, axis=2, keepdims=True); G = s_ + X * np.minimum(1, most / np.maximum(l_, 1e-9))
        if np.abs(G - s_).max() > 1e-6: c_ = F_.cut; F_ = Flow(G, s.out, closed=F_.closed); F_.root, F_.cut = rt, c_
        return F_
    def edged(s, F_, root, *a, **k):
        """Lifted off the head, outer edges pressed into it. From afar the pressing comes last, otherwise the front stands off like a visor."""
        return s.lie(F_.sunk(*a, **k), root=root) if s.q < 2 else s.lie(F_, root=root).sunk(*a, **k)
    def cover(s):
        """The surfaces: no face cuts through skin or shirt between its corners. Coarse levels are lifted more, their faces are large."""
        if not s.skin: return
        ids = sorted({i for f, _ in s.skin for i in f}); at = {j: i for i, j in enumerate(ids)}; need = dict(x for _, d in s.skin for x in d.items()); T = np.array([[at[i] for i in t] for f, _ in s.skin for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3]), (f[0], f[1], f[3]), (f[1], f[2], f[3])) if len(set(t)) == 3]); K = np.array([need[i] for i in ids]); P = P0 = np.array([s.m.v[i] for i in ids]); W_ = np.array([s.m.w[i] for i in ids]); least, cloth = ((.007, .030), (.012, .035), (.016, .050), (.018, .055))[s.q]
        A = np.array([(1/3, 1/3, 1/3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6), (.5, .5, 0), (0, .5, .5), (.5, 0, .5), (.25, .75, 0), (.75, .25, 0), (0, .25, .75), (0, .75, .25), (.25, 0, .75), (.75, 0, .25)][:7 if s.q < 2 else 13]); holds(s.B, P, {i: s.hold[j] for i, j in enumerate(ids)}); D = [(rest(s.B)(P, W_, *mix) - P if mix[0] else 0, stoop(s.B, P, W_, *mix) - P if mix[0].get("elder") else None) for mix, _, _, _ in bodies(s.B)]; KN = K[T] @ A.T
        for _ in range(((4, 9, 10, 10) if s.loose else (4, 4, 6, 10))[s.q]):
            U = np.zeros_like(P); best = np.zeros(len(P)); O = [s.out(p) for p in P]      # each corner is lifted straight up: the halves beside a parting must not move apart
            for (mix, sk, sh, hu), (d, z_) in zip(bodies(s.B), D):
                Q = np.einsum("tcx,ac->tax", (P + d)[T], A); Z = Q if z_ is None else np.einsum("tcx,ac->tax", (P + z_)[T], A)
                for t in range(len(T)):
                    hg = all(ids[i] in s.hung for i in T[t])
                    for a in range(len(A)):
                        p = Q[t, a]; y = p[1] - CHIN
                        for on_skin in ((True, False) if s.loose or s.q == 0 else (True,)):      # tied hair ends above the collar: pushed by it, the large faces never come to rest
                            if on_skin and y > -.12: w = s.out(p); l = lack(sk, p, least * KN[t, a], w, .16 if s.q < 2 else .30) * min(1, KN[t, a] * 1.5)
                            elif not on_skin and y < (.20 if hg else .08): l, w = over(hu, Z[t, a], cloth * .5 * smooth(.20, -.04, y), .14) if hg else over(sh, Z[t, a], cloth * smooth(.08, -.08, y))
                            else: continue
                            if l <= .0005: continue
                            b = A[a]; b = b / (b @ b)
                            for c in range(3):
                                i = T[t][c]; z = l * min(b[c], 1.0) * (1 if s.q < 2 else min(1, max(.2, K[i] * 1.5)))
                                if b[c] and z > best[i] and K[i] > .02: best[i] = z; U[i] = O[i] * z / max(.6, float(O[i] @ w)) if on_skin else w * z
            if best.max() < .001: break
            P = P + U; X = P - P0; l_ = np.linalg.norm(X, axis=1, keepdims=True); P = P0 + X * np.minimum(1, ((.04, .10, .12, .16) if s.loose else (.04, .05, .08, .15))[s.q] / np.maximum(l_, 1e-9))
        for i, j in enumerate(ids): s.m.v[j] = P[i]
    def settle(s):
        """The outermost tips bend down on to the shoulder; lifted like the rest they would stand off as stiff corners."""
        if not s.loose: return
        for i, p in enumerate(s.m.v):
            y = p[1] - CHIN; k = (.026, .034, .070, .085)[s.q] * smooth(.34, .56, abs(p[0])) * smooth(-.02, -.14, y) * smooth(-.95, -.70, y)
            if k > .001: s.m.v[i] = p - V3(0, k, 0)
    def clear(s, least=.007):
        """As in the kit, but the dark inside stays where it is: pushed out of the skull it would lie on top of the hair."""
        V = {i: s.m.v[i] for i in s.inner}; super().clear(least)
        for i, p in V.items(): s.m.v[i] = p
    # ---------- laying hair on a flow
    def sheet(s, F, A, rows, d=-.010, end=1.0, v0=0.0, tone=.92, reg="under", kind="straight", wt=None, edge=0.0, uv=(.41, .70), slot="hair", inside=False, cover=True, rim=.25, last=None, puff=0.0, jag=0.0):
        """The closed surface. A: which guides; rows: how many; d: height over the flow (number or f(v)); edge: its open sides are rolled in by this much; puff: height at the parting; jag: how unevenly the ends are cut."""
        fd = d if callable(d) else (lambda v: d); a, b = s._strip(kind); a, b = lerp(a, b, .27), lerp(a, b, .73); V = F.steps(rows, v0, end); I = []; A = list(A); cols = [(x, 0) for x in A]
        if edge: cols = [(A[0], 1)] + cols + [(A[-1], -1)]
        for i, (x, e) in enumerate(cols):
            col = []; near = i in (0, 1, len(cols) - 2, len(cols) - 1) or any(x in (c, c + 1) for c in F.cut); cut_ = 1 - jag * (1.15 if near else (0, .75, .3, 1, .5)[i % 5])
            for v in V:
                v = v * lerp(1, cut_, smooth(.45, .9, v)); p, n = F.at(x, v); o = p; d_ = fd(v)
                if e: p2, _ = F.at(x + e * .6, v); sd = unit(p2 - p) if np.linalg.norm(p2 - p) > 1e-4 else V3(0, 0, 0); k = smooth(0, .12, v); p = p + sd * edge * .30 * k; d_ = lerp(d_, d_ - edge, k); n = unit(n * .2 - sd)
                if v < .001 and F.root[min(int(round(x)), F.n - 1)] > .3: p = p - unit(F.at(x, .06)[0] - p) * (.008, .010, .012, .014)[s.q] * (0 if last is not None and s.q > 1 else 1) + n * puff * min(1, min(x, F.n - 1 - x) / 5)
                col.append(s.pt(p + n * d_ if not e else p + F.at(x, v)[1] * d_, -n if inside else n, wt, o))
            I.append(col); s.inner += col if inside else []; s.hung |= set(col) if s.loose and F.G[min(int(round(x)), F.n - 1), -1, 1] < CHIN - .04 else set()
        n = len(cols)
        for i in range(n if F.closed else n - 1):
            k = (i + 1) % n; u = (a, b) if i % 2 else (b, a); slit = any(cols[i][0] <= c and cols[k][0] >= c + 1 for c in F.cut)
            for j in range(rows - 1):
                if slit and min(s.m.v[z][1] for z in (I[i][j], I[k][j], I[k][j + 1], I[i][j + 1])) < CHIN - (.19, .15, .12, .08)[s.q]: continue
                f = [I[i][j], I[k][j], I[k][j + 1], I[i][j + 1]]; g = lambda y: lerp(uv[0], uv[1], y / (rows - 1)); c = [(u[0], g(j)), (u[1], g(j)), (u[1], g(j + 1)), (u[0], g(j + 1))]; s._face(f, c, slot, tone, reg)
                if cover and not inside and s.on is None: s.skin.append((f, {i_: lerp(max(.01, float(F.root[min(int(round(cols[c_][0])), F.n - 1)])), 1, smooth(0, .12, V[z_])) * ((rim if c_ == 0 or last is None else last) if s.q > 1 and not F.closed and (c_ == 0 or c_ == n - 1) else 1) for i_, c_, z_ in zip(f, (i, k, k, i), (j, j, j + 1, j + 1))}))
        return I
    def _face(s, f, c, slot, tone, reg):
        P = [s.m.v[i] for i in f]; g = np.cross(P[2] - P[0], P[-1] - P[1]) if len(f) == 4 else np.cross(P[1] - P[0], P[2] - P[0])
        if np.linalg.norm(g) < 1e-9: return
        if np.dot(g, sum(s.N[i] for i in f)) < 0: f, c = f[::-1], c[::-1]
        s.m.face(f, slot=slot, tone=tone, reg=reg); s.uv.append(c); s.is_lock and s.locks.add(len(s.m.f) - 1)
    def ribbon(s, C, N, w, h=.17, tone=1.0, kind="straight", reg="", uv=(.20, .76), slot="hair", tip=True, root=False, wt=None, tilt=.85, on=None, calm=1.0):
        """One thick lock along the points C (N: outward there): arched across, pointed at the end. w(r): width from root 0 to tip 1; h: height of the arch per width; calm: how much of the arch it has at the root (below 1 the locks melt into one smooth crown)."""
        n = len(C); on = C if on is None else on; a, b = s._strip(kind); a, b = lerp(a, b, .24), lerp(a, b, .76); a, b = (b, a) if s.r.random() < .5 else (a, b); R = []; w = F(w); h = F(h)
        for i in range(n):
            r = i / (n - 1); t = unit(C[min(i + 1, n - 1)] - C[max(i - 1, 0)]); sd = np.cross(N[i], t); sd = unit(sd) if np.linalg.norm(sd) > 1e-4 else V3(1, 0, 0); nn = unit(np.cross(t, sd)); v = lerp(uv[0], uv[1], r); ww = w(r); e = lerp(calm, 1, smooth(0, .34, r)); hh, tl = h(r) * lerp(e, 1, .25), tilt * e
            if (tip and i == n - 1) or (root and i == 0): R.append([(s.pt(C[i], nn, wt, on[i]), ((a + b) / 2, v))]); continue
            R.append([(s.pt(C[i] - sd * ww / 2 - nn * hh * ww, nn - sd * tl, wt, on[i]), (a, v)), (s.pt(C[i], nn, wt, on[i]), ((a + b) / 2, v)), (s.pt(C[i] + sd * ww / 2 - nn * hh * ww, nn + sd * tl, wt, on[i]), (b, v))])
        s.is_lock = True
        for x, y in zip(R, R[1:]):
            for k in range(2):
                q = [x[0], y[k], y[k + 1]] if len(x) == 1 else [x[k], y[0], x[k + 1]] if len(y) == 1 else [x[k], y[k], y[k + 1], x[k + 1]]
                s._face([i for i, _ in q], [c for _, c in q], slot, tone, reg)
        s.is_lock = False
    def lock(s, F_, a, v0, v1, w, lift=(0, .016, .012), lean=0.0, rows=8, wave=None, h=.23, tone=None, shape=(.45, 1, .92, .55), far=False, **k):
        """A lock on a flow, from height v0 to v1 (over 1: longer than the sheet) at guide a. lean: how many guides it drifts to the side; wave(r) -> (sideways, off the head)."""
        if s.q > 1 and not far: return
        if s.q == 1 and v0 < .5: lift, h = [lift[0]] + [z + (.013 if F_.cut or v0 > .2 else .003) for z in lift[1:]], h * .78
        a, lean = F_.keep(a, lean); k.setdefault("calm", 1.0 if v0 > .12 or k.get("root") else .22)
        n = max(4, int(rows * .82 + .5)) if s.q == 0 else max(4, int(rows * .5 + .5)); C, N, on = [], [], []; V = F_.steps(n, v0, v1, a)
        for i in range(n): r = (V[i] - v0) / (v1 - v0); p, nn = F_.at(a + lean * smooth(0, 1, r), V[i]); on.append(p); C.append(p + nn * float(np.interp(r, np.linspace(0, 1, len(lift)), lift))); N.append(nn)
        if wave:
            D = [unit(np.cross(N[i], unit(C[min(i + 1, n - 1)] - C[max(i - 1, 0)]))) for i in range(n)]
            for i in range(n): x, y = wave(i / (n - 1)); C[i] = C[i] + D[i] * x + N[i] * y
        g = np.linspace(0, 1, len(shape)); wd = (lambda r: w(r)) if callable(w) else (lambda r: w * float(np.interp(r, g, shape))); s.ribbon(C, N, wd, h, tone=s.r.uniform(.93, 1.05) if tone is None else tone * s.r.uniform(.97, 1.03), on=on, **k)
    def ringlet(s, F_, a, v0, v1, R, pitch=.14, lift=.03, lean=0.0, hand=1, phase=0.0, tone=1.0, reg="", wt=None, kind="wavy", deep=.42):
        """A corkscrew curl round a line of the flow: only its outer half is built and the edges run along its groove."""
        if s.q > 1: return
        a, lean = F_.keep(a, lean); n0 = 24; V = np.linspace(v0, v1, n0); C = [F_.at(a + lean * (v - v0) / (v1 - v0), v) for v in V]; r_ = np.linspace(0, 1, n0); L = np.r_[0, np.cumsum([np.linalg.norm(y[0] - x[0]) for x, y in zip(C, C[1:])])]; l = L[-1]; per, cols, arc = ((3, 5, 1.75), (2, 4, 1.6))[s.q]; turns = l / pitch; pitch = l / max(1, round(turns * per)) * per; turns = l / pitch
        def at(z): z = min(max(z, 0), l); i = min(int(np.searchsorted(L, z, "right")) - 1, n0 - 2); u = (z - L[i]) / max(L[i + 1] - L[i], 1e-9); p = lerp(C[i][0], C[i + 1][0], u); t = unit(C[i + 1][0] - C[i][0]); n = unit(lerp(C[i][1], C[i + 1][1], u)); return p, t, unit(n - t * np.dot(n, t))
        rows = int(turns * per) + 1; I = []; prof = ((1 - deep, 0), (1.0, -.7), (1.0, .7)) if per == 3 else ((1 - deep * .8, 0), (1.0, 0)); x0, x1 = s._strip(kind); x0, x1 = lerp(x0, x1, .36), lerp(x0, x1, .64)
        for i in range(rows + 1):
            row = []; o = at((i / per + phase - .5) * pitch)[0]
            for j in range(cols):
                q = lerp(-arc, arc, j / (cols - 1)); z = (i / per + phase + hand * q / (2 * pi) - .5) * pitch; z = min(max(z, 0), l); u = z / l; p, t, n = at(z); sd = np.cross(t, n); k, tl = prof[i % per]; e = n * math.cos(q) + sd * math.sin(q); g = R * k * float(np.interp(u, (0, .14, .38, .75, .93, 1), (.22, .55, 1, .95, .66, .16)))
                row.append((s.pt(p + n * lerp(-.030, lift, smooth(0, .42, u)) + e * g, unit(e + t * tl), wt, o), (lerp(x0, x1, (.0, .55, 1.0)[i % per] if per == 3 else i % 2), .14 + .5 * j / (cols - 1))))
            I.append(row)
        tn = tone * s.r.uniform(.94, 1.06)
        for x, y in zip(I, I[1:]):
            for j in range(cols - 1): c = [x[j], x[j + 1], y[j + 1], y[j]]; s._face([k for k, _ in c], [k for _, k in c], "hair", tn, reg)
    def free(s, P, w, rows=7, face=None, h=.2, tone=None, far=False, **k):
        """A lock along any points; it looks away from the head."""
        if s.q > 1 and not far: return
        C = spline(P, rows if s.q == 0 else max(4, int(rows * .6 + .5))); N = [s.out(p) if face is None else np.array(face, float) for p in C]; s.ribbon(C, N, w if callable(w) else (lambda r: w * float(np.interp(r, (0, .3, .65, 1), (.45, 1, .9, .4)))), h, tone=s.r.uniform(.95, 1.05) if tone is None else tone, **k)
    # ---------- flows
    def hang(s, P, end, ang, lift=.05, body=.115, close=.35, flare=0.0, curl=0.0, step=.06):
        """Goes on from the last point of P and falls to `end` (body units above the chin), round neck, shoulders and back. ang(y): its place round the body; curl: how far the ends turn in (minus: flick out)."""
        p = P[-1]; r0, y0 = math.hypot(p[0], p[2] - AX), p[1] - CHIN; Y = list(np.arange(y0 - step, end + step * .5, -step)) + [end]; A = [ang(y) for y in Y]; low = [s.around(a, y) + lerp(lift, body, smooth(.08, -.10, y)) for a, y in zip(A, Y)]
        R = [r0] + [max(b, lerp(r0, min(r0, b), close * smooth(0, .60, y0 - y)) + flare * smooth(.25, min(-.05, end), y)) for b, y in zip(low, Y)]
        for _ in range(4): R = [R[0]] + [max(low[i - 1] - .012, (R[i - 1] + 2 * R[i] + R[min(i + 1, len(R) - 1)]) / 4) for i in range(1, len(R))]
        n = len(Y); R = [r - curl * smooth(.55, 1, (i + 1) / n) ** 1.5 for i, r in enumerate(R[1:])]; return list(P) + [V3(math.sin(a) * r, CHIN + y, AX + math.cos(a) * r) for a, y, r in zip(A, Y, R)]
    def down(s, end, vol, front, part=0.0, behind=0.0, t0=(.92, .92), y1=(.66, .50), sag=(0, 0), bump=(0, 0), split=None, cut=(0, 0), crown=.40, M=30, soft=2, turn=None, **k):
        """Hair that falls from a parting to both sides. part: angle of the parting at the hairline; t0: how far in front the hair passes the temple (its left, right); sag: how low it swings over the forehead;
        bump: height next to the parting; end(side, g): length, front(side, y): front edge beside the face as an angle; g = 0 at that edge, 1 at the back. split: long hair parts at the shoulders; cut: on which side (left, right) it opens there, one part before and one behind the shoulder. behind: the parting starts this far behind the hairline."""
        s.loose = True; B = s.B; s.vol = vol; U0 = dr(part, B.ph_of(part, s.ln(part) - .006) - behind); U1 = dr(pi, crown); s.K = K = COMB[0]; G, GS = [], []
        for sd, ks in ((1, K), (-1, K[-2::-1])):
            x = 0 if sd > 0 else 1; a00 = None
            for k_, probe in [(0, True)] + [(k_, False) for k_ in ks]:      # first measured only: the front edge of this side
                U = sl(U0, U1, k_ ** .9); U = unit(U * V3(1 - smooth(.30, .80, k_), 1, 1)); V = unit(B.on_head(sd * lerp(t0[x], pi - .0005, k_ ** .85), lerp(*y1, smooth(0, .22, k_))) - B.SC); w = angle(U, V) * .42; P = []
                for i in range(15): r = i / 14; q = sl(U, V, r); q = unit(q - V3(0, sag[x] * math.sin(pi * r) * (1 - smooth(0, .30, k_)), 0)); t, ph = tp_of(q); P.append(B.at_ph(t, ph, lerp(lerp(lerp(.015, .020, smooth(0, .10, k_)), vol(t, ph) * .85, smooth(.28, .80, k_ ** .9)), vol(t, ph), smooth(0, .11 / max(w, .11), r)) + bump[x] * smooth(0, .12, r * w) * smooth(.34, .10, r * w) * (1 - smooth(.25, .75, k_))))
                p = P[-1]; a0 = abs(math.atan2(p[0], p[2] - AX)); a0 = pi if k_ == 1 else a0; a00 = a0 if probe else a00
                if probe: continue
                g = max(0, min(1, (a0 - a00) / (pi - a00))); y0 = p[1] - CHIN
                def ang(y):
                    f = g
                    if split: b = smooth(.05, -.40, y); f = lerp(g, g * split[1] / split[0] if g < split[0] else lerp(split[2], 1, (g - split[0]) / (1 - split[0])), b)
                    a = lerp(front(sd, y), pi, f); a = lerp(a0, a, smooth(y0, y0 - .22, y)); return sd * (a + (turn(sd, g, y) if turn else 0))
                G.append(even(s.hang(P, end(sd, g), ang, **k), M)); GS.append(g)
        n = len(K); slit = tuple(i for i in range(len(G) - 1) if split and cut[0 if i < n - 1 else 1] and (GS[i] - split[0]) * (GS[i + 1] - split[0]) <= 0); G = np.array(G); G1 = soften(G.copy(), soft, False)
        if slit:      # below the chin the two parts must not pull at each other
            e = [0, *[c + 1 for c in slit], len(G)]; G2 = np.concatenate([soften(G[x:y].copy(), soft, False) for x, y in zip(e, e[1:])]); b = np.clip((.06 - (G[..., 1] - CHIN)) / .22, 0, 1)[..., None]; G1 = G1 * (1 - b) + G2 * b
        def comb(q):
            L = {K.index(x) for x in COMB[q]} | {2 * (n - 1) - K.index(x) for x in COMB[q]}
            for c in slit if q else (): L = {x for x in L if x in (0, n - 1, 2 * n - 2) or min(abs(x - c), abs(x - c - 1)) > 1} | {c, c + 1}
            return sorted(L)
        F_ = Flow(G1, s.out); F_.cut = slit; s.wide = float(np.mean([next((j for j in range(M) if g[j][1] < CHIN + .02), M) for g in G])) / M; s.comb = comb; return s.lie(F_, root=.4)
    def body(s, F_, rows=(11, 7, 7, 4), edge=.045, tone=.92, lining=None, kind="straight", jag=.09, near=.007, **k):
        """The closed surface of hair that hangs: comb columns, front edges rolled in, the slit of the parting closed. lining: from which height on the inside is dark. near: so much further out at level 1, whose large faces cut the corners of the round head."""
        q = s.q; A = s.comb(q); h = s.wide if s.loose else 9; near = near if s.loose else 0; I = s.sheet(F_, A, rows[q], d=(lambda v: lerp(-.002, -.016, smooth(.22, .42, v)), lambda v: near + lerp(-.002, -.016, smooth(.22, .42, v)), lambda v: lerp(.012, .036, smooth(h - .1, h + .1, v)), lambda v: lerp(.016, .066, smooth(h - .1, h + .1, v)))[q], tone=tone, edge=edge, kind=kind, puff=(0, 0, .018, .022)[q], jag=jag if q < 2 else 0, **k)
        for j in range((len(I) - 1) // 2 if q < 3 else 0):      # a strip under the parting: no skin and no hole between the halves
            a_, b_, c_, d_ = I[j][0], I[j + 1][0], I[-2 - j][0], I[-1 - j][0]; f = [a_, b_, d_] if b_ == c_ else [a_, b_, c_, d_]; s._face(f, [(.5, .42), (.5, .44), (.5, .44), (.5, .42)][:len(f)], "hair", tone * .9, "body")
        if lining is not None and q < 2: s.sheet(F_, A[1:-1:2] if q == 0 else A[1:-1], 6 if q == 0 else 5, d=-.105, v0=lining + .10, end=max(lining + .22, min(.94, h + .10)), tone=.55, inside=True, reg="body")
        return I
    def ring(s, q): R = RING[q] if q else NEAR; return [RING[0].index(x) for x in R] + [2 * len(RING[0]) - 2 - RING[0].index(x) for x in R[-2:0:-1]]
    def gather(s, to, vol, half=0, cut=.06, up_=.045, M=20, soft=2, above=.014, root=-.004, ts=None, low=False):
        """Hair pulled from the hairline to one place on the head, to = (t, ph). half = 1 / -1: only the left / right half, from the hairline and from the parting in the middle. ts: only these places of the hairline."""
        B, ln = s.B, s.ln; s.vol = vol; V = dr(*to); T = RING[0]; hl = lambda t: (t, B.ph_of(t, ln(t) - .002))
        if half: a, b = hl(pi)[1], hl(0)[1]; back = [(pi, lerp(a, .12, i / 8)) for i in range(1, 9)] + [(0, lerp(.02, b, i / 6)) for i in range(0, 6)]; mid = len(T); R = [hl(half * t) for t in T] + [(half * (pi - .004) if t else half * .004, ph) for t, ph in back]
        elif ts: R = [hl(t) for t in ts]
        else: R = [hl(t) for t in T] + [hl(-t) for t in T[-2:0:-1]]
        G = []; RR = B.radius(*to); s.top = vol(*to) + up_
        for n_, (t, ph) in enumerate(R):
            rt = lerp(.020, vol(t, ph) * .70, smooth(.15, .6, ph) * smooth(2.0, 1.6, ph) if t == half * (pi - .004) else 0) if half and n_ >= mid else root
            U = dr(t, ph); w = angle(U, V); e = max(.55, 1 - cut / max(RR * w, .01)); P = []
            for i in range(M):
                r = i / (M - 1); q = sl(U, V, r * e) if not ts or not low else dr(t + wrap(to[0] - t) * r * e, lerp(ph, to[1], r * e) - .10 * math.sin(pi * r * e)); t_, p_ = tp_of(q); y = (B.SC[1] + math.cos(p_) * B.radius(t_, p_) - CHIN) / CROWN
                if i and .9 < abs(t_) < 2.6 and y < ln(t_) + above: p_ = B.ph_of(t_, ln(t_) + above * smooth(0, .3, r))
                P.append(B.at_ph(t_, p_, lerp(rt, vol(t_, p_), smooth(0, .17 / max(w * RR, .17), r)) + up_ * smooth(.72, 1, r) ** 2))
            G.append(P)
        s.half = half; F_ = s.lie(Flow(soften(np.array(G), soft, not ts), lambda p: unit(p - B.SC), closed=not ts), root=[0.0 if i < mid else 1.0 for i in range(len(G))] if half else 0.0); s.nr = len(T); return F_
    def parted(s, part, way, vol, sag=(0, 0), bump=(0, 0), whole=False, crown=.40, cut=.06, up_=.012, M=28, soft=2, via=None, nape_=0.0):
        """Hair drawn from a parting over forehead and temples and above the ears to a tie. way[side] = the places (t, y) the front edge passes, the last one is the tie. Further back the hair takes the shortest way.
        via[side]: a way half way between the front edge and the shortest one, needed when the tie lies far on the other side. nape_: with `whole`, the parting ends this far above the hairline of the nape. whole: the parting goes down to the nape (two ties): gives {side: flow}; otherwise one flow from the left front edge round the back to the right one."""
        B, ln = s.B, s.ln; s.vol = vol; dirs = lambda L: [unit(B.on_head(*p) - B.SC) for p in L]; f0 = dr(part, B.ph_of(part, ln(part) - .006)); K = [i / 40 for i in range(41)]; nape = B.ph_of(pi, ln(pi) - .002 + nape_); G = {1: [], -1: []}
        def track(L):      # even steps along a line of directions
            X = np.array(spline(L, 40) if len(L) > 2 else [sl(L[0], L[1], i / 39) for i in range(40)]); return even(X, M)
        for sd in (1, -1):
            i_ = 0 if sd > 0 else 1; W_ = dirs(way[sd])
            for k in K:
                if whole: ph = lerp(-f_ph(f0), nape, k); U = dr(sd * .004, -ph) if ph < 0 else dr(sd * (pi - .004), ph)
                else: U = sl(f0, dr(pi, crown), k ** .9)
                a = track([U] + W_); b = track([U, W_[-1]]); c = smooth(.0, .85, k); P = []
                if via and sd in via: v_ = track([U] + dirs(via[sd]) + [W_[-1]]); c *= 2; a, b, c = (a, v_, c) if c < 1 else (v_, b, c - 1)
                full = sum(np.linalg.norm(np.diff((a * (1 - c) + b * c), axis=0), axis=1)) * .42; e = max(.6, 1 - cut / max(full, .05)); L = []
                for i in range(M): x = i * e; j = min(int(x), M - 2); q = sl(unit(lerp(a[j], a[j + 1], x - j)), unit(lerp(b[j], b[j + 1], x - j)), c); L.append(q)
                for i, q in enumerate(L):
                    r = i / (M - 1); q = unit(q - V3(0, sag[i_] * math.sin(pi * min(1, r / .45)) * (1 - smooth(0, .30, k)) * (r < .45), 0)); t, ph = tp_of(q); y = (B.SC[1] + math.cos(ph) * B.radius(t, ph) - CHIN) / CROWN
                    if i and 1.12 < abs(t) < (3.2 if whole else 2.3) and y < ln(t) + .03: ph = B.ph_of(t, ln(t) + .03 * smooth(0, .3, r))
                    s_ = r * full; rt = lerp((.034 if s.q < 2 else .058) if whole else lerp(.006, .020, smooth(0, .10, k)), vol(t, ph) * (.6 if whole else .85), smooth(.28, .60, k) * (smooth(1.0, .85, k) if whole else 1)); P.append(B.at_ph(t, ph, lerp(rt, vol(t, ph), smooth(0, .11, s_)) + bump[i_] * smooth(0, .05, s_) * smooth(.30, .10, s_) * (1 - smooth(.25, .75, k)) + up_ * smooth(.8, 1, r) ** 2))
                G[sd].append(even(P, M))
        s.half = 0; s.wide = 9; out = lambda p: unit(p - B.SC)
        if whole:
            R = {sd: s.lie(Flow(spaced(soften(np.array(g), 3 * soft, False), 15), out), root=1) for sd, g in G.items()}
            s.pick = ([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14], [0, 2, 4, 6, 8, 10, 12, 14], [0, 2, 5, 8, 11, 14], [0, 4, 9, 14])
            return R
        g = soften(np.array(G[1] + G[-1][-2::-1]), 3 * soft, False); g = np.concatenate([spaced(g[:41], 14), spaced(g[40:], 14)[1:]]); s.comb = lambda q: [list(range(27)), [0, 2, 4, 6, 8, 10, 13, 16, 18, 20, 22, 24, 26], [0, 2, 4, 6, 8, 10, 13, 16, 18, 20, 22, 24, 26], [0, 4, 8, 13, 18, 22, 26]][q]; return s.lie(Flow(g, out), root=.4)
    def crown(s, F_, rows=(9, 5, 5, 4), tone=.92, **k):
        """The closed surface of hair that is pulled up."""
        q, n = s.q, s.nr; A = s.ring(q) if not s.half else [RING[0].index(x) for x in (RING[q] if q else NEAR)] + [n + i for i in ((0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12), (1, 3, 5, 7, 9, 11), (2, 5, 7, 11), (2, 6, 10))[q]]; A = [x for x in A if q < 3 or x != RING[0].index(1.55)]; rows = (rows[0], rows[1], rows[2] - 1, rows[3] - 1) if s.half else rows; return s.sheet(F_, A, rows[q], d=(-.002, -.002, .008, .012)[q], tone=tone, **k)
    def fringe(s, t=.82, y=lambda t: .615, back=.42, squeeze=.60, off=.034, shift=lambda t: 0, M=10, n=13, lift=.012):
        """Hair that falls over the forehead: from a little behind the hairline to the height y(t) over the brows."""
        B = s.B; G = []
        for x in np.linspace(-t, t, n) if not isinstance(t, tuple) else np.linspace(*t, n):
            U = dr(x * squeeze, max(.05, B.ph_of(x * squeeze, s.ln(x * squeeze)) - back)); V = unit(B.on_head(x + shift(x), y(x)) - B.SC); P = []
            for i in range(M): r = i / (M - 1); q = sl(U, V, r); a, ph = tp_of(q); P.append(B.at_ph(a, ph, lerp(s.vol(a, ph) + lerp(-.016, lift, smooth(0, .3, r)), off, smooth(.35, 1, r))))
            G.append(P)
        return Flow(soften(np.array(G), 1, False), lambda p: unit(p - B.SC))
    def tail(s, P, rad, n=16, M=26, flat=1.0, up_=V3(0, 0, 1), twist=0.0):
        """A bundle of hair along the points P, rad(v): its radius; flat: how thick it is against its width."""
        P = spline(P, M); fr = frames(P, up_); G, N = np.zeros((n, M, 3)), np.zeros((n, M, 3))
        for j in range(n):
            for i in range(M): v = i / (M - 1); q = 2 * pi * j / n + twist * v; _, x, y = fr[i]; e = x * math.cos(q) + y * math.sin(q) * flat; G[j, i] = P[i] + e * rad(v); N[j, i] = unit(x * math.cos(q) * flat + y * math.sin(q))
        F_ = Flow(G, N=N, closed=True); F_.P, F_.fr = P, fr; return F_
    def swing(s, F_, start=.0, full=.45, most=1.0):
        """Weights for a bundle that hangs from the head and swings with it."""
        P = np.array(F_.P); m = len(P)
        def w(p): v = float(np.argmin(np.linalg.norm(P - p, axis=1))) / (m - 1); k = round(most * smooth(start, full, v) * 32) / 32; return W(head=1 - k, tail=k)
        return w
    def bundle(s, F_, locks=16, w=.10, wt=None, reg="", rows=(7, 5, 5, 4), cols=(12, 8, 6, 4), ends=(.84, 1.08), lift=(-.004, .012, .018), start=(0, .10), tone=None, seed_lean=.8, wave=None, kind="straight", lrows=7, base=.90):
        """Surface and locks of a tail."""
        q = s.q; s.sheet(F_, [F_.n * i / cols[q] for i in range(cols[q])], rows[q], d=(-.006, -.004, .010, .014)[q], end=(.90, .93, 1.0, 1.0)[q], tone=base, reg=reg or "body", wt=wt, kind=kind, cover=False)
        if q > 1: return
        m = locks if q == 0 else max(5, int(locks * .5)); k_ = 1 if q == 0 else 1.5
        for i in range(m): a = F_.n * (i + s.r.uniform(-.2, .2)) / m; s.lock(F_, a, s.r.uniform(*start), s.r.uniform(*ends), w * k_ * s.r.uniform(.9, 1.15), lift, lean=s.r.uniform(-seed_lean, seed_lean), rows=lrows, reg=reg, wt=wt, tone=tone, wave=wave, kind=kind)
    def band(s, c, ax, R, r, slot="acc", wt=None, reg="", flat=1.0, x=None):
        """A hair tie: a soft ring round the direction ax."""
        n, m = ((12, 5), (8, 4), (4, 3), (0, 0))[s.q]
        if not n: return
        s.on = np.array(c, float); ax = unit(np.array(ax, float)); x = unit(np.cross(ax, V3(1, 0, 0) if abs(ax[0]) < .7 else V3(0, 0, 1))) if x is None else unit(x - ax * np.dot(x, ax)); y = np.cross(ax, x); u0, u1 = sheets.STRIPS["straight1"]; I = []; uv_ = ((u0 + u1) / 2, .4)
        for i in range(n):
            q = 2 * pi * i / n; e = x * math.cos(q) + y * math.sin(q) * flat; o = c + e * R; I.append([s.pt(o + unit(e) * r * math.cos(p) + ax * r * 1.25 * math.sin(p), unit(e) * math.cos(p) + ax * math.sin(p), wt) for p in [2 * pi * j / m for j in range(m)]])
        for i in range(n):
            for j in range(m): f = [I[i][j], I[(i + 1) % n][j], I[(i + 1) % n][(j + 1) % m], I[i][(j + 1) % m]]; s._face(f, [uv_] * 4, slot, 1.0, reg)
        s.on = None
    def knob(s, c, ax, R, tall=.82, turns=2.1, w=.62, reg="updo", wt=None, strands=2, messy=0.0, spin=0.0, flat=None):
        """A bun: a rounded core and thick strands wound round it into its middle. ax: away from the head."""
        ax = unit(np.array(ax, float)); x = unit(np.cross(ax, V3(0, 0, 1) if abs(ax[2]) < .8 else V3(1, 0, 0))); y = np.cross(ax, x); n, M = 16, 12; G, N = np.zeros((n, M, 3)), np.zeros((n, M, 3)); rng_ = np.random.default_rng(5); bl = [1 + messy * rng_.uniform(-.5, .5) for _ in range(n)]; bl = [(bl[i - 1] + bl[i] + bl[(i + 1) % n]) / 3 for i in range(n)]
        P = lambda q, p, k=1.0: (c + (x * math.cos(q) + y * math.sin(q)) * R * k * math.sin(p) + ax * R * tall * k * -math.cos(p), unit((x * math.cos(q) + y * math.sin(q)) * math.sin(p) * tall - ax * math.cos(p)))
        for i in range(n):
            for j in range(M): G[i, j], N[i, j] = P(2 * pi * i / n, pi * lerp(.10, .9995, j / (M - 1)), bl[i])
        F_ = Flow(G, N=N, closed=True); q = s.q; cols, rows = ((10, 6), (8, 5), (6, 5), (5, 3) if s.half else (4, 4))[q]; s.on = np.array(c, float); s.sheet(F_, [n * i / cols for i in range(cols)], rows, d=(-.012, -.010, .012, .014)[q], tone=.88, reg=reg, wt=wt)
        if q > 1: s.on = None; return F_
        for k in range(strands):
            m = int(turns * (12 if q == 0 else 7)) + 2; C, Q = [], []
            for i in range(m): r = i / (m - 1); th = spin + 2 * pi * (turns * r + k / strands); ph = pi * lerp(.40, .975, r ** .85); p, nn = P(th, ph, 1 + messy * .22 * math.sin(3 * th + k)); C.append(p + nn * .012); Q.append(nn)
            s.ribbon(C, Q, lambda r: R * w * float(np.interp(r, (0, .12, .6, 1), (.35, 1, .82, .35))), h=.24, tone=s.r.uniform(.96, 1.05), reg=reg, wt=wt, root=True, uv=(.12, .70))
        s.on = None; return F_
    def plait(s, P, N, w, n=None, reg="", wt=None, end=1.0, thick=.40, far=(0, 4)):
        """A three-strand braid along the points P (N(p): its outer side), w(v): its width. Every visible piece comes from the outside and dives under the next one in the middle."""
        P = spline(P, 40); T = [unit(P[min(i + 1, 39)] - P[max(i - 1, 0)]) for i in range(40)]; NN = [unit(N(p) - t * np.dot(N(p), t)) for p, t in zip(P, T)]; L = sum(np.linalg.norm(P[i + 1] - P[i]) for i in range(39)); w = F(w); n = n or int(round(L / (.47 * w(.5))))
        def at(v): x = min(max(v, 0), 1) * 39; i = min(int(x), 38); u = x - i; p = lerp(P[i], P[i + 1], u) + T[i] * max(0, v - 1) * L; t = unit(lerp(T[i], T[i + 1], u)); n_ = unit(lerp(NN[i], NN[i + 1], u)); return p, unit(np.cross(t, n_)), n_
        q = s.q
        if q > 1:      # from afar: one bumpy band
            rows, cols = ((far[0] or max(8, int(n * .50)), 4), (far[1], 3))[q - 2]; G = []; NG = []
            for j in range(cols):
                a = 2 * pi * j / cols + (pi / 4 if cols == 4 else pi / 2); col = [at(i / (rows - 1)) for i in range(rows)]; k = [w(i / (rows - 1)) * (.60 if i % 2 else .36) * (.55 if i == rows - 1 else 1) for i in range(rows)]; G.append([p + sd * math.cos(a) * r + nn * math.sin(a) * r * .72 for (p, sd, nn), r in zip(col, k)]); NG.append([unit(sd * math.cos(a) + nn * math.sin(a)) for _, sd, nn in col])
            s.sheet(Flow(G, N=NG, closed=True), list(range(cols)), rows, d=.004, reg=reg or "body", wt=wt, tone=.95, cover=False); return at
        m = n if q == 0 else max(6, int(n * .74)); pitch = 1 / (m + .2)
        for i in range(m):
            sg = 1 if i % 2 else -1; v = (i + .5) * pitch; o = at(v)[0]; W_ = w(v); S = [(-1.15, .05, .02, .30), (-.55, .36, .20, .95), (.10, .40, .30, 1.0), (.85, .12, .32, .86), (1.55, -.16, .08, .30)] if q == 0 else [(-1.1, .10, .05, .5), (-.40, .34, .20, .92), (.55, .30, .26, .95), (1.5, -.12, .10, .4)]
            C, Q, RD = [], [], []
            for dv, x, z, rd in S: p, sd, nn = at(v + dv * pitch); C.append(p + sd * sg * x * W_ + nn * z * W_ * thick / .40); Q.append((sd, nn)); RD.append(rd)
            u0, u1 = s._strip("straight"); u0, u1 = lerp(u0, u1, .26), lerp(u0, u1, .74); R = []; k_ = 5 if q == 0 else 3; tn = s.r.uniform(.95, 1.05); mid = len(C) - 1
            for j in range(len(C)):
                t = unit(C[min(j + 1, mid)] - C[max(j - 1, 0)]); vv = lerp(.14, .66, j / mid)
                if j in (0, mid): R.append([(s.pt(C[j], Q[j][1], wt, o), ((u0 + u1) / 2, vv))]); continue
                nn = unit(Q[j][1] - t * np.dot(Q[j][1], t)); sd = np.cross(t, nn); rr = W_ * (.30 if q == 0 else .37) * RD[j]; R.append([(s.pt(C[j] + (sd * math.cos(b) * 1.08 + nn * math.sin(b) * .86) * rr, sd * math.cos(b) + nn * math.sin(b), wt, o), (lerp(u0, u1, abs(1 - 2 * c / k_)), vv)) for c, b in enumerate([2 * pi * c / k_ + pi / k_ for c in range(k_)])])
            for x, y in zip(R, R[1:]):
                for c in range(k_):
                    e = (c + 1) % k_; f = [x[0], y[c], y[e]] if len(x) == 1 else [x[c], x[e], y[0]] if len(y) == 1 else [x[c], x[e], y[e], y[c]]; s._face([i_ for i_, _ in f], [c_ for _, c_ in f], "hair", tn, reg)
        return at
    def done(s):
        k = 7.0 / 32767 * 16; s.m.v = [np.round(p / k) * k for p in s.m.v]; q = s.q; holds(s.B, s.m.v, s.hold); s.m.__class__ = SoftMesh; s.m.soft = [i in s.locks for i in range(len(s.m.f))]      # half a millimetre is fine enough, and the file gets smaller
        return s.m, dict(corner=s.uv, normals=[np.round(n * 28) / 28 for n in s.N], asis=True, noao=False, ao=(s.B.tree(("head", "neck"))[0],), aodist=.24, meta=s.meta)

def look(*names):
    def deco(fn):
        def go(B, q): H = Long(B, min(q, 1)); H.q = q; fn(H, q); H.cover(); H.settle(); H.clear(.006); q == 3 and fewer(H); return H.done()
        for n in names: PARTS["style:" + n] = go; OWNER["style:" + n] = fn.__module__
        return fn
    return deco
def curve(*rows): f = table(rows); return lambda x: float(f(x)[0])

# ---------- hair that hangs ----------
def low_front(H, v, k=.45, ln=None, wide=1.15):
    """The same volume, but close to the skin along the forehead: no brim."""
    ln = ln or H.ln; f = [H.B.ph_of(t, ln(t)) for t in np.linspace(-pi, pi, 129)]; g = lambda t: float(np.interp(wrap(t), np.linspace(-pi, pi, 129), f)); return lambda t, ph: v(t, ph) * lerp(lerp(k, 1, smooth(0, .34, g(t) - ph)), 1, smooth(wide - .35, wide, abs(wrap(t))))
def uneven(ln, a=.011, p=0.0):
    """A hairline that is not drawn with a ruler."""
    return lambda t: ln(t) + (a * math.sin(6.3 * t + 1.1 + p) + a * .7 * math.sin(14.7 * t + .4 + p)) * smooth(1.05, .75, abs(wrap(t))) + .024 * gauss(abs(wrap(t)) - .50, .17)
def crowned(top=.060, side=.048, back=.022, low=.052):
    """Height of the hair over the skull: full on top and at the back of the head, close at the temples."""
    return lambda t, ph: lerp(top, side, smooth(.55, 1.45, ph)) + back * gauss(ph - .95, .55) * smooth(1.5, 2.6, abs(wrap(t))) + (low - side) * smooth(1.4, 1.8, ph)
def layers(H, F_, plan):
    """plan: rows of (how many, from, to, width, lift, tone, more): layers of locks from below to the top. Every second one lies a little higher, so that neighbours overlap cleanly."""
    for n, v0, v1, w, lift, tone, kw in plan:
        n = n if H.q == 0 else max(4, int(n * .5)); w = w if H.q == 0 else w * 1.68; kw = dict(kw); ph = kw.pop("phase", .5); fit = kw.pop("fit", 0); L_ = F_.long / F_.long.max(); lean = kw.pop("lean", .5); at = kw.pop("at", .6); lo, hi = kw.pop("side", (0, 1)); mk = kw.pop("make", None)
        if H.q > 1 or (H.q == 1 and H.loose and (n < 7 or v0[0] < .1 and v1[0] < .8)): continue      # from a few steps away the upper layer would only look like patches ...
        if H.q == 1 and H.loose: v0 = (max(v0[0], .40), max(v0[1], .56))      # ... and the crown is the closed surface alone
        for i, a in enumerate(F_.spread(n, at, lo, hi, ph)): x = dict(kw); x.update(mk(a) if mk else {}); e = .007 * (i % 2); H.lock(F_, a + H.r.uniform(-.12, .12), H.r.uniform(*v0), H.r.uniform(*v1), w * H.r.uniform(.86, 1.16) * lerp(1, float(np.interp(a, range(F_.n), L_)), fit), [lift[0] if v0[0] < .1 else -.024] + [z + e for z in lift[1:]], lean=H.r.uniform(-lean, lean), tone=tone * H.r.uniform(.95, 1.05), **x)
LONG = (.34, .15, .60)
def curtain(H, F_, plan, sides=(1, -1), bow=.030):
    """Large locks that frame the face: from the parting up and over the forehead, past the temple, each with a soft S. plan: rows of (guide, from, to, width, height off the hair, bow)."""
    if H.q > 1: return
    for sd in sides:
        for i, (a, v0, v1, w, up_, b) in enumerate(plan if H.q == 0 else plan[::2]):
            g = lambda r, b=b, sd=sd: (-sd * bow * b * (math.sin(pi * min(1, r / .42)) * smooth(0, .10, r) - 1.1 * smooth(.45, .75, r) * smooth(1.0, .80, r) + .9 * smooth(.82, 1, r)), 0)
            H.lock(F_, a if sd > 0 else F_.n - 1 - a, v0, v1, w * (1 if H.q == 0 else 1.45), (.002, up_, up_ * .9, up_ * .8, .010), rows=13, wave=g, shape=(.70, 1, 1, .74, .30), h=.24, tone=1.0 + .03 * (i % 2), calm=.45)
def long_front(sd, y, f=curve((-1.0, .46), (-.6, .54), (-.3, .74), (0, .96), (.2, 1.03), (.4, 1.02), (.6, .96), (.8, .90))): return f(y)
def long_end(front=-.92, back=-1.02, side=.10): return lambda sd, g: lerp(front, back, smooth(.5, 1, g)) + side * gauss(g - LONG[0], .16)      # the strands next to the slit over the shoulder are a little shorter

@look("shoulder")
def shoulder(H, q):
    """To the shoulders, parted at the side, full, the ends just touch the shoulders and turn a little."""
    H.meta["noears"] = 1; end = lambda sd, g: lerp(lerp(-.15, -.08, smooth(.08, .40, g)), -.13, smooth(.45, .72, g)); fr = curve((-.4, .92), (-.1, .98), (.15, 1.04), (.35, 1.04), (.55, .98), (.8, .90))
    F_ = H.down(end, low_front(H, crowned(.078, .069, .026, .073)), lambda sd, y: fr(y), part=.34, t0=(1.0, .94), y1=(.50, .46), sag=(-.02, .03), bump=(.016, .034), body=.095, flare=.012, curl=-.014, close=.30); H.body(F_, rows=(11, 9, 8, 5), lining=.60, end=.95 if q < 2 else 1.0)
    layers(H, F_, [(13, (.26, .38), (.95, 1.04), .175, (-.004, .012, .010), .93, dict(rows=8, phase=.2, shape=(.45, 1, .95, .6))), (18, (0, .02), (.90, 1.06), .150, (-.004, .016, .017, .020), 1.0, dict(rows=11, shape=(.85, 1, .95, .55))), (8, (.02, .06), (.62, .84), .120, (-.004, .017, .024, .026), 1.04, dict(rows=9, phase=.35, side=(.08, .92), shape=(.6, 1, .9, .5)))]); curtain(H, F_, [(.3, .0, .74, .150, .034, 1.0), (1.5, .01, .90, .160, .038, .8), (2.9, .01, .80, .140, .036, .5)])

@look("wavy")
def wavy(H, q):
    """Loose waves over the shoulders, layered, ragged ends."""
    H.meta["noears"] = 1; end = lambda sd, g: lerp(-.44, -.54, smooth(.5, 1, g)) + .08 * gauss(g - .33, .15); fr = curve((-.6, .66), (-.3, .80), (0, .98), (.2, 1.05), (.4, 1.03), (.6, .96), (.8, .90))
    F_ = H.down(end, low_front(H, crowned(.076, .068, .030, .074)), lambda sd, y: fr(y), part=-.20, t0=(.94, 1.0), y1=(.50, .46), sag=(.02, -.01), bump=(.034, .022), split=(.33, .17, .58), cut=(1, 1), flare=.050, close=.25, M=44).waved(.038, .026, 2.3, lambda i: i * .50, .24); H.body(F_, rows=(13, 10, 10, 6), lining=.50, kind="wavy", end=.95 if q < 2 else 1.0)
    wv = lambda a: dict(wave=(lambda p, f: lambda r: (.014 * math.sin(f * r + p) * smooth(.1, .4, r), .008 * math.cos(f * r + p) * smooth(.1, .4, r)))(H.r.uniform(0, 6), H.r.uniform(8, 12)))
    layers(H, F_, [(11, (.24, .36), (.98, 1.08), .180, (-.004, .012, .010), .92, dict(rows=11, phase=.2, kind="wavy", make=wv)), (17, (0, .02), (.84, 1.05), .150, (-.004, .016, .017, .022), 1.0, dict(rows=14, kind="wavy", make=wv, shape=(.85, 1, .95, .55))), (9, (.02, .07), (.56, .78), .125, (-.004, .017, .024, .030), 1.04, dict(rows=11, phase=.35, side=(.06, .94), kind="wavy", make=wv, shape=(.6, 1, .9, .5)))]); curtain(H, F_, [(.3, .0, .62, .150, .036, 1.5), (1.6, .01, .86, .160, .040, 1.2)])

@look("long")
def long_(H, q):
    """Long and smooth, parted in the middle, over chest and back."""
    H.meta["noears"] = 1; F_ = H.down(long_end(-.86, -1.12), low_front(H, crowned(.078, .070, .028, .070)), long_front, part=0, t0=(.98, .98), y1=(.50, .46), sag=(-.01, -.01), bump=(.026, .026), split=LONG, cut=(1, 1), close=.30, M=36); H.body(F_, rows=(13, 10, 10, 6), lining=.42, end=.93 if q < 2 else 1.0)
    layers(H, F_, [(12, (.26, .38), (.95, 1.05), .170, (-.004, .011, .008), .94, dict(rows=10, phase=.2, lean=.2, shape=(.45, 1, .85, .40))), (18, (0, .02), (.84, 1.02), .150, (-.004, .016, .015, .016), 1.0, dict(rows=13, lean=.3, shape=(.85, 1, .90, .40))), (5, (.02, .06), (.45, .72), .110, (-.004, .016, .020, .018), 1.04, dict(rows=9, phase=.4, side=(.10, .90), lean=.3, shape=(.6, 1, .9, .5)))]); curtain(H, F_, [(.3, .0, .56, .150, .032, 1.0), (1.6, .01, .74, .150, .034, .7)])

@look("longbangs")
def longbangs(H, q):
    """Long smooth hair with a thick fringe down to the brows, cut straight at the ends."""
    H.meta["noears"] = 1; F_ = H.down(long_end(-.80, -.86, .0), crowned(.076, .070, .026, .070), lambda sd, y: long_front(sd, y) - .02, part=0, t0=(1.0, 1.0), y1=(.54, .48), sag=(0, 0), split=LONG, cut=(1, 1), close=.30, M=36); H.body(F_, rows=(13, 10, 10, 6), lining=.42, end=.995, jag=0)
    layers(H, F_, [(11, (.26, .38), (.994, 1.004), .180, (-.004, .011, .008), .94, dict(rows=10, phase=.2, lean=.2, shape=(.45, 1, 1, 1), tip=False)), (17, (0, .02), (.99, 1.0), .150, (-.004, .016, .015, .014), 1.0, dict(rows=13, lean=.3, shape=(.85, 1, 1, .95), tip=False))])
    B_ = H.fringe(.98, lambda t: lerp(.628, .46, smooth(.45, 1.0, abs(t))), back=.60, squeeze=.60, off=.040, lift=.016).sunk(.050, .16, root=.045); bangs(H, B_, 14, .140, v1=(.93, 1.03))

@look("sweptlong")
def sweptlong(H, q):
    """Parted far at the side and swept over: everything falls over the left shoulder, the right ear is free."""
    ear = lambda t, ph: .050 * gauss(wrap(t) - 1.55, .55) * gauss(ph - 1.62, .55); v = low_front(H, crowned(.076, .040, .026, .046)); vol = lambda t, ph: v(t, ph) + ear(t, ph) + .012 * smooth(0, 1.2, math.sin(t) * ph)
    left, right = curve((-1.0, .46), (-.6, .54), (-.3, .74), (0, .94), (.2, 1.00), (.4, .96), (.6, .86), (.8, .80)), curve((-1.0, 2.6), (-.4, 2.45), (0, 2.25), (.2, 2.16), (.36, 2.10), (.50, 1.90), (.62, 1.40), (.8, 1.2))
    end = lambda sd, g: lerp(-.95, -.78, smooth(.5, 1, g)) + .08 * gauss(g - LONG[0], .14) if sd > 0 else lerp(-.45, -.78, smooth(0, .8, g)); turn = lambda sd, g, y: smooth(.15, -.75, y) * (.62 * (1 - .5 * (1 - g)) if sd < 0 else -.50 * smooth(.45, 1, g))
    F_ = H.down(end, vol, lambda sd, y: left(y) if sd > 0 else right(y), part=-.52, t0=(.86, 1.22), y1=(.56, .48), sag=(.045, 0), bump=(.046, .010), split=(.34, .17, .60), cut=(1, 0), close=.40, M=36, turn=turn); H.body(F_, rows=(13, 10, 10, 6), lining=.42, end=.94 if q < 2 else 1.0)
    layers(H, F_, [(11, (.26, .38), (.98, 1.05), .180, (-.004, .011, .010), .94, dict(rows=10, phase=.2, lean=.3)), (18, (0, .02), (.88, 1.03), .150, (-.004, .016, .015, .018), 1.0, dict(rows=13, lean=.4, shape=(.85, 1, .95, .55))), (5, (.02, .06), (.50, .75), .115, (-.004, .016, .020, .018), 1.04, dict(rows=9, phase=.4, side=(.06, .60), lean=.4, shape=(.6, 1, .9, .5)))]); curtain(H, F_, [(.4, .0, .60, .170, .036, 1.2), (2.0, .01, .78, .160, .038, .8)], sides=(1,))

@look("longcurly")
def longcurly(H, q):
    """A big mane of soft ringlets down to the chest."""
    H.meta["noears"] = 1; end = lambda sd, g: lerp(-.42, -.54, smooth(.5, 1, g)) + .06 * gauss(g - .34, .14); fr = curve((-.6, .66), (-.3, .80), (0, .98), (.2, 1.06), (.4, 1.04), (.6, .96), (.8, .88))
    v = low_front(H, crowned(.098, .074, .036, .094), .55); F_ = H.down(end, lambda t, ph: v(t, ph) + .010 * math.sin(7 * t) * math.sin(9 * ph), lambda sd, y: fr(y), part=.16, t0=(.98, .94), y1=(.52, .46), sag=(.0, .02), bump=(.03, .036), split=(.34, .18, .58), cut=(1, 1), lift=.085, body=.12, flare=.11, close=.15, curl=.02, M=48); W_ = F_.waved(.036, .024, 2.8, lambda i: i * 1.25, .12); H.body(W_, rows=(13, 10, 10, 6), lining=.45, kind="wavy", tone=.80, end=.90 if q < 2 else 1.0, near=.016)
    if q > 1: return
    if q == 0: layers(H, W_, [(17, (0, .02), (.36, .54), .155, (-.004, .018, .024), .98, dict(rows=8, kind="wavy", shape=(.85, 1, .95, .5)))])
    C_ = F_.waved(.045, .014, 1.7, lambda i: i * 2.1, .45)
    for n, v0, v1, R, pt, lf, tn in ((8, (.44, .56), (.96, 1.08), .092, .235, .006, .93), (8, (.16, .28), (.76, 1.0), .092, .235, .024, 1.0), (6, (.09, .18), (.46, .68), .082, .215, .032, 1.05)):
        n = n if q == 0 else n * 7 // 10; k = 1 if q == 0 else 1.18
        for i, a in enumerate(F_.spread(n, .7, .01, .99)): H.ringlet(C_, a + H.r.uniform(-.25, .25), H.r.uniform(*v0), H.r.uniform(*v1), R * k * H.r.uniform(.80, 1.18), pt * k * H.r.uniform(.88, 1.12), lf, lean=H.r.uniform(-1.6, 1.6), hand=H.r.choice((-1, 1)), phase=H.r.uniform(0, 1), tone=tn)
    for sd in (1, -1):      # curls beside the face
        for a, v0, v1, R in ((.35, .18, .76, .076), (1.8, .12, .94, .086)) if q == 0 else ((.8, .14, .90, .096),): H.ringlet(C_, a if sd > 0 else F_.n - 1 - a, v0, v1, R, .20 if q == 0 else .25, .030, lean=.5 * sd, hand=sd, phase=.3 * a, tone=1.03)

@look("halfup")
def halfup(H, q):
    """Long hair, the upper half pulled back into a small bun."""
    H.meta["noears"] = 1; v = crowned(.046, .056, .018, .066); F_ = H.down(long_end(-.80, -.94), v, long_front, part=0, behind=.30, t0=(1.04, 1.04), y1=(.60, .48), split=LONG, cut=(1, 1), close=.30, M=36); H.body(F_, rows=(11, 9, 9, 5), lining=.42, end=.94 if q < 2 else 1.0)
    layers(H, F_, [(10, (.26, .40), (.98, 1.05), .180, (-.004, .011, .008), .94, dict(rows=10, phase=.2, lean=.2)), (16, (.24, .32), (.90, 1.03), .150, (-.014, .013, .014), 1.0, dict(rows=11, lean=.3))])
    T_ = H.gather((pi, .66), lambda t, ph: v(t, ph) + lerp(.032, .022, smooth(.45, 1.0, abs(math.sin(t) * math.sin(ph)) * 1.3)), ts=[x * (1 if q == 0 else .90) for x in (1.0, .84, .68, .52, .36, .18, 0, -.18, -.36, -.52, -.68, -.84, -1.0)], up_=.006, cut=.05); T_ = T_.sunk((.040, .060, .050, .050)[q], .24); H.sheet(T_, [0, 3, 6, 9, 12] if q == 3 else [0, 2, 4, 6, 8, 10, 12] if q else range(13), (9, 5, 5, 3)[q], d=(-.002, .004, lambda v: lerp(.032, .002, smooth(.4, .9, v)), lambda v: lerp(.034, .002, smooth(.4, .9, v)))[q]); combed(H, T_, 19, .115, w1=.6, lo=0 if q == 0 else .10, hi=1 if q == 0 else .90); fringe_line(H, T_, 12)
    ax = dr(pi, .62); H.knob(H.B.at_ph(pi, .62, H.top + .046), ax, .138, tall=.82)
def stray(H, F_, n, w=.036, out=.020, sides=(1, -1)):
    """Fine locks that lie along the front edges of a flow and leave it here and there, so that the edge is not a rim."""
    if H.q > 1: return
    for sd in sides:
        for i in range(n if H.q == 0 else n // 2):
            v0 = lerp(.0, .55, (i + H.r.uniform(.1, .9)) / n) if H.q == 0 else lerp(.0, .55, (i + .5) / (n // 2)); a = H.r.uniform(.0, 1.1); o = out * H.r.uniform(.3, 1.2); H.lock(F_, a if sd > 0 else F_.n - 1.001 - a, v0, min(1.0, v0 + H.r.uniform(.30, .46)), w * H.r.uniform(.7, 1.3) * (1 if H.q == 0 else 1.6), (-.006, .012, .010, -.004), rows=6, wave=lambda r, o=o, sd=sd: (-sd * o * math.sin(pi * min(1, r * 1.15)), 0), shape=(.35, 1, .8, .3), root=True, h=.2, tone=H.r.uniform(.95, 1.04))
def fringe_line(H, T_, n=18):
    """Small locks along the forehead for a flow that covers only the front (guides 0 to n-1 from left to right)."""
    if H.q > 1: return
    n = n if H.q == 0 else n // 3
    for i in range(n): a = lerp(0, T_.n - 1.01, (i + H.r.uniform(.1, .9)) / n); H.lock(T_, a, -H.r.uniform(.0, .034), H.r.uniform(.14, .30), H.r.uniform(.024, .056) * (1 if H.q == 0 else 1.7), (0, .012, .012), lean=H.r.uniform(-.4, .4), rows=4, shape=(.4, 1, .9, .5), root=True, uv=(.12, .5), h=.2, tone=H.r.uniform(.93, 1.03))

# ---------- hair that is pulled up ----------
def pulled(top=.040, side=.030, back=.010): return lambda t, ph: lerp(top, side, smooth(.6, 1.5, ph)) + back * gauss(ph - .8, .5) * smooth(1.4, 2.4, abs(wrap(t)))
def combed(H, F_, n=36, w=.105, lift=(-.002, .013, .007), rows=10, v0=(-.012, .03), v1=(.95, 1.0), lo=0, hi=1, at=.25, tone=1.0, w1=.42, fine=0, reach=1.05, root=True, h=.25):
    """Locks from the hairline to the tie; they start pointed and at different heights and get narrower where they meet. fine: so many small locks more along the forehead, a little below the edge."""
    if H.q > 1: return
    n = n if H.q == 0 else max(8, int(n * .45)); w = w if H.q == 0 else w * 1.7; L = lambda a: float(np.interp(a, range(F_.n), F_.long))
    for i, a in enumerate(F_.spread(n, at, lo, hi)): e = .006 * (i % 2); l = L(a); H.lock(F_, a + H.r.uniform(-.15, .15), H.r.uniform(*v0) / max(l, .3), H.r.uniform(*v1), w * H.r.uniform(.85, 1.15), (lift[0], lift[1] + e, lift[1] + e, lift[2] + e), lean=H.r.uniform(-.3, .3), rows=max(5, int(round(rows * min(1, .45 + .55 * l / .9)))), shape=(.50, 1, .85, w1), tone=tone * H.r.uniform(.94, 1.06), uv=(.16, .72), root=root, h=h)
    m = fine if H.q == 0 else fine // 3; ix = lambda t: float(np.interp(abs(t), RING[0], range(len(RING[0])))) if t >= 0 or H.half else 2 * len(RING[0]) - 2 - float(np.interp(-t, RING[0], range(len(RING[0]))))
    for i in range(m): t = lerp(0 if H.half else -reach, reach, (i + H.r.uniform(.1, .9)) / m); a = ix(t); l = L(a); H.lock(F_, a, -H.r.uniform(.0, .034) / l, H.r.uniform(.14, .30) / max(l, .5), H.r.uniform(.024, .056) * (1 if H.q == 0 else 1.7), (0, .012, .012), lean=H.r.uniform(-.5, .5), rows=4, shape=(.4, 1, .9, .5), root=True, uv=(.12, .5), h=.2, tone=H.r.uniform(.93, 1.03))
def wisps(H, L, w=.05, **k):
    """Fine loose locks: rows of points (t, y, off the skin) on the head."""
    for P in L: H.free([H.B.on_head(*p) for p in P], w, **k)
def bangs(H, F_, n=13, w=.12, v0=(.02, .10), v1=(.90, 1.06), lift=(-.004, .014, .010), rows=8, lean=.35, body=True, tone=1.0):
    q = H.q
    if q == 3: H.sheet(F_, [0, 6, 12], 3, d=.018, reg="body"); return
    if body: H.sheet(F_, range(0, 13, (1, 2, 2)[q]), (6, 4, 4)[q], d=(-.008, -.004, .018)[q], end=(.93, .95, 1)[q], reg="body", edge=.028)
    for i, a in enumerate(F_.spread(n if q == 0 else n // 2 + 1, .8)): H.lock(F_, a, H.r.uniform(*v0), H.r.uniform(*v1), w * (1 if q == 0 else 1.6) * H.r.uniform(.85, 1.15), (lift[0], lift[1] + .006 * (i % 2), lift[2] + .006 * (i % 2)), lean=H.r.uniform(-lean, lean), rows=rows, shape=(.6, 1, .95, .55), tone=tone * H.r.uniform(.95, 1.06))
def fall(H, c, n, out, end, clear=.12, rise=.0, sway=0.0, step=.09, ess=.03):
    """The way of a tail: from the tie outwards along n, over a soft bow and down in a light S, clear of neck and back."""
    n = unit(np.array(n, float)); P = [c, c + n * out * .55 + V3(0, rise * .8, 0), c + n * out + V3(0, rise - .02, 0)]; p = P[-1]; a, r, y = math.atan2(p[0], p[2] - AX), math.hypot(p[0], p[2] - AX), p[1] - CHIN; y0 = y
    while y > end + .02: y = max(end, y - step); k = (y0 - y) / (y0 - end); R = max(H.around(a, y) + clear, r * lerp(1, .90, k)) + ess * math.sin(k * 5.2) * smooth(0, .2, k); P.append(V3(math.sin(a + sway * k) * R, CHIN + y, AX + math.cos(a + sway * k) * R))
    P = np.array(P)
    for _ in range(3): P[2:-1] = (P[1:-2] + 2 * P[2:-1] + P[3:]) / 4      # no kink where the way over the neck begins
    return list(P)
taper = lambda R, a=.45, tip=.36, full=.34: (lambda v: R * float(np.interp(v, (0, .07, .17, full, .64, .85, 1), (a, a * 1.25, a * 1.25 + (1 - a * 1.25) * .62, 1, 1.0, .80, tip))))

@look("pony")
def pony(H, q):
    """A full tail at the middle of the back of the head, loose locks beside the face."""
    H.ln = uneven(hairline(burn=.50), p=2.8); B = H.B; to = (pi, 1.12); F_ = H.gather(to, pulled(.050, .034, .016), up_=.020, cut=.045); H.crown(F_, v0=.03); combed(H, F_, fine=14)
    P = fall(H, B.at_ph(*to, H.top - .015), dr(pi, 1.25), .15, -.52, clear=.14, sway=.10); T_ = H.tail(P, taper(.158, .32 if q < 3 else .60, tip=.36 if q < 2 else .14, full=.42), flat=.72); w = H.swing(T_); H.bundle(T_, 20, .120, wt=w, ends=(.76, 1.12), lrows=12, rows=(13, 8, 7, 4), lift=(-.004, .012, .024)); H.band(B.at_ph(*to, H.top + .008), dr(pi, 1.18), .052, .019)
    for sd, z in ((1, 0), (-1, .04)): wisps(H, [[(sd * .52, .80, .020), (sd * .78, .70, .050), (sd * .98, .56, .048), (sd * 1.04, .38, .042), (sd * .98, .20 - z, .030)], [(sd * .75, .755, .015), (sd * .95, .62, .040), (sd * 1.08, .44, .040), (sd * 1.10, .30 + z, .032)]], .070, rows=8)

@look("highpony")
def highpony(H, q):
    """Pulled up tightly to a long tail that starts high at the crown."""
    H.ln = uneven(hairline(burn=.50), p=5.6); B = H.B; to = (pi, .62); F_ = H.gather(to, pulled(.036, .028, .006), up_=.040, cut=.045); H.crown(F_, v0=.03); combed(H, F_, 38, .098, fine=14)
    ax = dr(pi, .60); P = fall(H, B.at_ph(*to, H.top - .01), ax, .235, -.46, clear=.15, rise=.015, sway=-.12, ess=.045); T_ = H.tail(P, taper(.158, .31 if q < 3 else .55, tip=.36 if q < 2 else .14, full=.40), flat=.72); w = H.swing(T_); H.bundle(T_, 20, .120, wt=w, reg="updo", ends=(.76, 1.10), lrows=13, rows=(15, 9, 7, 5), lift=(-.004, .012, .024)); H.band(B.at_ph(*to, H.top + .012), ax, .054, .024, reg="updo")
    wisps(H, [[(.62, .775, .012), (.86, .68, .045), (1.02, .52, .042), (1.02, .36, .030)], [(-.66, .77, .012), (-.88, .67, .04), (-1.03, .50, .040), (-1.0, .32, .030)]], .045, rows=7)

@look("bun")
def bun(H, q):
    """Everything combed up into a round bun on top of the head, a few loose locks at the temples and the nape."""
    H.ln = uneven(hairline(burn=.50), p=2.1); to = (pi, .20); B = H.B; F_ = H.gather(to, pulled(.044, .034, .012), up_=.010, cut=.09); H.crown(F_, v0=.03); combed(H, F_, fine=14); ax = unit(dr(pi, .22))
    H.knob(B.at_ph(*to, H.top + .042), ax, .172, tall=.80, turns=2.3)
    for sd in (1, -1): wisps(H, [[(sd * .93, .70, .012), (sd * 1.02, .60, .036), (sd * 1.08, .45, .034), (sd * 1.05, .28, .035), (sd * .98, .17, .030)]], .055, rows=7)

def spikes(H, c, ax, R, n, long, w, reg="updo", up=.3, seed=4, wt=None):
    """Ends of hair that stick out of a loose bun."""
    if H.q > 1: return
    r = np.random.default_rng(seed); ax = unit(ax); x = unit(np.cross(ax, V3(0, 0, 1) if abs(ax[2]) < .8 else V3(1, 0, 0))); y = np.cross(ax, x); n = n if H.q == 0 else n // 2
    for i in range(n): q = 2 * pi * (i + r.uniform(-.3, .3)) / n; e = r.uniform(-.1, .9); d = unit(x * math.cos(q) + y * math.sin(q) + ax * e); s_ = unit(np.cross(d, ax)) * r.choice((-1, 1)); l = long * r.uniform(.7, 1.25); P = [c + d * R * .55 - s_ * R * .5, c + d * R * 1.02 - s_ * R * .1, c + d * (R + l * .5) + s_ * l * .30 + ax * up * l * .3, c + d * (R + l) + s_ * l * .9 + ax * up * l * .1]; H.on = np.array(c, float); H.free(P, w * r.uniform(.8, 1.2) * (1 if H.q == 0 else 1.5), rows=6, face=unit(d + ax * .4), h=.22, reg=reg, wt=wt); H.on = None

def loops(H, c, ax, R, n, w, reg="updo", tall=.80, seed=11, wt=None, far=(1.10, 1.24)):
    """Loops of hair that come out of a loose bun and go back in again."""
    if H.q > 1: return
    r = np.random.default_rng(seed); ax = unit(ax); x = unit(np.cross(ax, V3(0, 0, 1) if abs(ax[2]) < .8 else V3(1, 0, 0))); y = np.cross(ax, x); n = n if H.q == 0 else n // 2
    for i in range(n):
        q = 2 * pi * (i + r.uniform(-.25, .25)) / n; m = unit(x * math.cos(q) + y * math.sin(q) + ax * r.uniform(.05, 1.2)); u = unit(np.cross(m, ax) + ax * r.uniform(-.7, .7)); u = unit(u - m * np.dot(u, m)); a = r.uniform(.75, 1.05); up = r.uniform(*far); P = []
        for j in range(7): z = j / 6; b = lerp(-a, a, z); d = m * math.cos(b) + u * math.sin(b); d = d + ax * np.dot(d, ax) * (tall - 1); P.append(c + d * R * lerp(.80, up, math.sin(pi * z)))
        H.on = np.array(c, float); H.free(P, lambda t, w_=w * r.uniform(.8, 1.2) * (1 if H.q == 0 else 1.5): w_ * float(np.interp(t, (0, .2, .8, 1), (.5, 1, 1, .4))), rows=8, face=m, h=.26, reg=reg, wt=wt); H.on = None

@look("messybun")
def messybun(H, q):
    """A loose, tousled bun high on the head, ends sticking out, soft locks round the face."""
    H.ln = uneven(hairline(burn=.48), p=5.6); to = (pi, .34); B = H.B; F_ = H.gather(to, lambda t, ph: pulled(.058, .042, .018)(t, ph) + .008 * math.sin(6 * t + 1) * smooth(.3, .8, ph), up_=.010, cut=.09); H.crown(F_, v0=.03); combed(H, F_, 34, .115, lift=(-.002, .018, .010), fine=16)
    ax = unit(dr(pi, .30)); c = B.at_ph(*to, H.top + .052); H.knob(c, ax, .178, tall=.84, messy=.45, turns=1.25, strands=3, w=.74, spin=.6); loops(H, c, ax, .180, 11, .100, far=(1.12, 1.46)); spikes(H, c, ax, .180, 8, .085, .042, up=.5)
    wisps(H, [[(.10, .81, .016), (.34, .755, .032), (.62, .67, .036), (.80, .54, .036), (.84, .42, .028)], [(-.12, .81, .016), (-.40, .745, .032), (-.70, .65, .036), (-.86, .50, .040), (-.84, .36, .030)], [(.80, .73, .012), (1.0, .60, .045), (1.08, .42, .040), (1.0, .24, .034)], [(-.82, .73, .012), (-1.02, .58, .045), (-1.08, .40, .040), (-.98, .20, .034)]], .062, rows=7)

@look("bunlow")
def bunlow(H, q):
    """Parted at the side, drawn softly over the forehead and the ears into a bun low at the nape."""
    H.ln = hairline(burn=.46); B = H.B; g = (-2.72, B.ph_of(-2.72, .27)); G_ = (g[0], .27); N_ = H.gather(g, pulled(.030, .030, 0), root=.004, ts=[1.9, 2.02, 2.16, 2.34, 2.56, 2.84, pi, -2.84, -2.56, -2.34, -2.16, -2.02, -1.9], up_=0, low=True); H.sheet(N_, range(0, 13, (1, 2, 3, 6)[q]), (5, 4, 3, 2)[q], d=(.000, .000, .006, .010)[q], v0=.0); combed(H, N_, 12, .10, rows=6)
    F_ = H.parted(.36, {1: [(.86, .68), (1.50, .69), (2.10, .52), (2.75, .34), G_], -1: [(-.82, .675), (-1.42, .69), (-2.05, .48), G_]}, low_front(H, pulled(.066, .050, .024)), sag=(.010, .025), bump=(.010, .016)); F_ = H.edged(F_, .4, .034 if q < 2 else .055, .10, late=.35); stray(H, F_, 7); H.body(F_, rows=(10, 6, 6, 5), edge=.020); layers(H, F_, [(15, (.0, .05), (.94, 1.0), .150, (-.002, .012, .012, .006), .96, dict(rows=11, phase=.2, lean=.3, at=.55, shape=(.7, 1, .9, .40), h=.22)), (13, (0, .04), (.55, .86), .125, (-.002, .020, .024, .014), 1.03, dict(rows=10, phase=.6, lean=.4, at=.45, shape=(.6, 1, .9, .5), h=.22))])
    ax = dr(-2.72, 1.95); c = B.on_head(*G_, .115); H.knob(c, ax, .155, tall=.80, reg="body", turns=1.9, spin=1.0)
    wisps(H, [[(-.66, .72, .030), (-.90, .56, .052), (-1.02, .38, .045), (-.96, .18, .034)], [(.80, .70, .024), (.98, .55, .046), (1.05, .38, .040), (1.0, .22, .032)]], .058, rows=7)

@look("manbun")
def manbun(H, q):
    """Combed back tightly into a small knot at the back of the crown."""
    H.ln = uneven(hairline(burn=.44), p=4.2); to = (pi, .78); B = H.B; F_ = H.gather(to, pulled(.034, .022, .004), up_=.020, cut=.05); H.crown(F_, v0=.03); combed(H, F_, 38, .094, lift=(-.002, .011, .005), fine=14)
    ax = dr(pi, .80); c = B.at_ph(*to, H.top + .046); H.knob(c, ax, .116, tall=.90, messy=.16, turns=1.5, strands=2, w=.72); spikes(H, c, ax, .105, 5, .036, .030, seed=8, up=.8)

@look("spacebuns")
def spacebuns(H, q):
    """Parted in the middle down to the nape, a bun high on each side, a light fringe."""
    H.ln = hairline(burn=.48); B = H.B
    for sd in (1, -1):
        to = (sd * 1.42, .66); F_ = H.gather(to, pulled(.046, .036, .006), half=sd, up_=.012, cut=.07); H.crown(F_, v0=.0); combed(H, F_, 18, .125, v0=(-.02, .04), fine=6); ax = dr(sd * 1.40, .62); H.knob(B.at_ph(*to, H.top + .055), ax, .148, tall=.84, spin=sd, turns=2.0)
        wisps(H, [[(sd * .90, .71, .012), (sd * 1.03, .56, .042), (sd * 1.07, .38, .038), (sd * .98, .18, .032)]], .066, rows=7)
    H.vol = pulled(.046, .036, .006); bangs(H, H.fringe(.62, lambda t: .655 - .03 * abs(t), back=.30, squeeze=.45, off=.034, shift=lambda t: .12 * np.sign(t), lift=.014), 11, .095, v1=(.80, 1.06))

@look("braid")
def braid(H, q):
    """Parted at the side; everything meets behind the left ear in a thick braid that lies over the shoulder."""
    H.ln = hairline(burn=.46); B = H.B; G_ = (2.12, .16); g = (G_[0], B.ph_of(*G_)); N_ = H.gather(g, pulled(.034, .030, 0), root=.004, ts=[2.02, 2.16, 2.34, 2.56, 2.84, pi, -2.84, -2.56, -2.34, -2.16, -2.02, -1.9], up_=0, low=True); H.sheet(N_, range(0, 12, (1, 2, 3, 5)[q]), (6, 4, 3, 2)[q], d=(.000, .000, .006, .010)[q], v0=.0); combed(H, N_, 12, .10, rows=7)
    F_ = H.parted(-.36, {1: [(.80, .672), (1.40, .69), (1.88, .52), G_], -1: [(-.86, .68), (-1.50, .69), (-2.10, .48), (-2.85, .24), (2.70, .16), G_]}, low_front(H, pulled(.066, .050, .024)), sag=(.025, .010), bump=(.016, .010), via={-1: [(-1.75, .84), (-2.45, .62), (2.95, .40)]}); F_ = H.edged(F_, .4, .030 if q < 2 else .055, .10, late=.35); stray(H, F_, 6); H.body(F_, rows=(10, 6, 6, 5), edge=.020); layers(H, F_, [(15, (.0, .05), (.94, 1.0), .150, (-.002, .012, .012, .006), .96, dict(rows=11, phase=.2, lean=.3, at=.55, shape=(.7, 1, .9, .40), h=.22)), (13, (0, .04), (.55, .86), .125, (-.002, .020, .024, .014), 1.03, dict(rows=10, phase=.6, lean=.4, at=.45, shape=(.6, 1, .9, .5), h=.22))])
    drape(H, 1, G_, -.98, .165)
    wisps(H, [[(.62, .72, .030), (.88, .56, .052), (1.0, .38, .045), (.95, .18, .034)], [(-.90, .70, .012), (-1.04, .52, .042), (-1.05, .34, .034)]], .058, rows=7)
def drape(H, sd, at, end, w, turn=((.06, 1.86), (-.06, 1.46), (-.18, 1.10), (-.36, .84), (-.62, .68), (-1.0, .60)), tie=.92):
    """A braid that starts behind the ear and lies over the shoulder on the chest, with a tie and a loose end."""
    B = H.B; p = B.on_head(sd * at[0], at[1] + .05, .050); y0 = p[1] - CHIN; ang = table([(y, a) for y, a in turn if y < y0 - .04] + [(y0, at[0])]); f = lambda y: sd * float(ang(y)[0]); Y_ = np.linspace(y0, end, 15)[1:]; R0 = math.hypot(p[0], p[2] - AX); P = [p]
    R = [max(H.around(f(y), y) + lerp(.075, .105, smooth(.05, -.15, y)) + w * .30, 0) for y in Y_]; R = [R0] + [max(r, lerp(R0, r, smooth(0, .25, y0 - y))) for r, y in zip(R, Y_)]
    for _ in range(3): R = [R[0]] + [max(R[i], (R[i - 1] + 2 * R[i] + R[min(i + 1, len(R) - 1)]) / 4) for i in range(1, len(R))]
    P += [V3(math.sin(f(y)) * r, CHIN + y, AX + math.cos(f(y)) * r) for y, r in zip(Y_, R[1:])]; Q = spline(P, 40); cut = int(39 * tie); wt = lambda p: H.wt(p, .16); out = lambda p: unit(V3(p[0], .10 + .5 * smooth(-.1, -.4, p[1] - CHIN) * smooth(.25, .45, abs(p[0])), p[2] - AX))
    T0_ = H.tail([Q[0] - (Q[3] - Q[0]) * .7, Q[0], Q[2], Q[5]], lambda v: w * float(np.interp(v, (0, .35, .7, 1), (.34, .52, .50, .36))), n=10, M=8, flat=.80); H.q < 3 and H.sheet(T0_, [10 * i / c_ for c_ in ((8, 6, 4, 3)[H.q],) for i in range(c_)], (5, 4, 2, 2)[H.q], d=0, tone=.98, reg="body", wt=wt, cover=False)      # the hair runs together into the braid
    H.plait(Q[:cut + 1], out, lambda v: w * float(np.interp(v, (0, .12, .6, 1), (.90, 1.0, .94, .72))), wt=wt); e, d = Q[cut], unit(Q[-1] - Q[cut - 2]); T_ = H.tail([e - d * .01, e + d * .05, e + d * .11, e + d * .17], lambda v: w * float(np.interp(v, (0, .35, 1), (.26, .42, .12))), n=10, M=8, flat=.8)
    H.bundle(T_, 7, w * .46, wt=wt, reg="body", rows=(4, 3, 3, 3), cols=(8, 6, 4, 3), ends=(.85, 1.2), lrows=5); H.band(e, d, w * .27, .015, wt=wt)

@look("braids")
def braids(H, q):
    """Parted in the middle from the forehead to the nape, two braids over the shoulders."""
    H.ln = hairline(burn=.46); B = H.B; G_ = (2.08, .16)
    for sd in (1, -1) if q == 0 else ():      # the nape is combed sideways to the braids
        N_ = H.gather((sd * G_[0], B.ph_of(sd * G_[0], G_[1])), pulled(.034, .030, 0), root=.004, ts=[sd * t for t in (2.02, 2.16, 2.34, 2.56, 2.84, 3.14)], up_=0, low=True); H.sheet(N_, range(6), 5, d=.0, v0=.0); combed(H, N_, 6, .10, rows=6)
    J_ = []
    for sd, F_ in H.parted(0, {s_: [(s_ * .82, .67), (s_ * 1.42, .69), (s_ * 1.92, .52), (s_ * G_[0], G_[1])] for s_ in (1, -1)}, low_front(H, pulled(.064, .050, .020)), sag=(.018, .018), bump=(.020, .020), whole=True, nape_=.02 if q == 0 else 0).items():
        F_ = H.edged(F_, 1, .030 if q < 2 else .055, .16, both=(1, 0 if q == 0 else .8), late=.35); stray(H, F_, 6 if q == 0 else 1, sides=(1,), out=.020 * sd)
        I_ = H.sheet(F_, H.pick[q], (9, 6, 5, 4)[q], d=(-.002, -.002, .008, .012)[q], edge=.035 if q < 3 else 0, last=1); J_.append([c_[0] for c_ in I_]); layers(H, F_, [(9, (.0, .03), (.94, 1.0), .150, (-.002, .014, .012, .006), .96, dict(fit=1, side=(0, .93), rows=11, phase=.2, lean=.3, at=.55, shape=(.7, 1, .9, .40), h=.22)), (6, (0, .04), (.55, .86), .125, (-.002, .020, .024, .014), 1.03, dict(fit=1, side=(0, .80), rows=10, phase=.6, lean=.4, at=.45, shape=(.6, 1, .9, .5), h=.22))]); drape(H, sd, G_, -.80, .148)
        wisps(H, [[(sd * .84, .70, .022), (sd * 1.02, .54, .046), (sd * 1.05, .36, .040), (sd * .98, .20, .032)]], .055, rows=7)
    for i in range(len(J_[0]) - 1 if q > 1 else 0): H._face([J_[0][i], J_[0][i + 1], J_[1][i + 1], J_[1][i]], [(.5, .42)] * 4, "hair", .90, "under")      # from afar the parting is a strip between the halves

@look("crownbraid")
def crownbraid(H, q):
    """A thick braid laid round the head like a crown."""
    H.ln = uneven(hairline(burn=.48), p=7.0); B = H.B; F_ = H.gather((pi, .10), pulled(.040, .034, .008), up_=0, cut=.004); H.crown(F_, v0=.03); combed(H, F_, 36, .105, fine=14, v1=(.90, .98), w1=.30, lift=(-.002, .013, .001))
    yy = lambda t: float(np.interp(abs(wrap(t)), (0, .5, 1.0, 1.55, 2.1, 2.6, pi), (.915, .908, .885, .835, .75, .66, .63))); P = [B.at_ph(t, B.ph_of(t, yy(t)), lerp(.018, -.004, smooth(1.3, 2.4, abs(t)))) for t in np.linspace(pi, -pi, 41)]; P = [p + unit(p - B.SC) * (0, 0, .058, .070)[q] for p in P]; H.plait(P, lambda p: unit(p - B.SC + V3(0, .10, 0)), .142 if q < 2 else .175, reg="updo", wt=W(head=1), thick=.42, far=(19, 9))
    for sd in (1, -1): wisps(H, [[(sd * .90, .71, .012), (sd * 1.03, .57, .038), (sd * 1.07, .42, .036), (sd * 1.0, .26, .030)]], .055, rows=7)

@look("pigtails")
def pigtails(H, q):
    """Two bouncy bunches at the sides of the head, a parting from front to nape, a short choppy fringe."""
    H.ln = hairline(burn=.48); B = H.B
    for sd in (1, -1):
        to = (sd * 1.86, 1.36); F_ = H.gather(to, pulled(.046, .034, .008), half=sd, up_=.012, cut=.05); H.crown(F_, v0=.0); combed(H, F_, 18, .125, v0=(-.02, .04), fine=6); ax = unit(dr(sd * 1.80, 1.34) + V3(0, .12, 0)); c = B.at_ph(*to, H.top - .01)
        T_ = H.tail(fall(H, c, ax, .20, -.05, clear=.15, rise=.05, ess=.045), lambda v: .168 * float(np.interp(v, (0, .07, .18, .34, .52, .70, .86, 1), (.28, .42, .74, .95, 1, .84, .52, .14))), n=14, flat=.86); H.bundle(T_, 12, .135, wt=H.swing(T_, most=.75), ends=(.80, 1.12), lrows=9, rows=(9, 6, 5, 4), cols=(10, 7, 5, 3), lift=(-.004, .012, .030)); H.band(B.at_ph(*to, H.top + .006), ax, .050, .021)
        wisps(H, [[(sd * .90, .71, .012), (sd * 1.04, .56, .042), (sd * 1.08, .40, .038), (sd * 1.02, .24, .030)]], .062, rows=7)
    H.vol = pulled(.046, .034, .008); bangs(H, H.fringe(.72, lambda t: .650 - .05 * smooth(.3, .8, abs(t)), back=.40, squeeze=.55, off=.036, lift=.016), 13, .110, v1=(.76, 1.10), lean=.7)

# ---------- quick pictures (Cycles, needs no graphics chip) ----------
def view(ids, q=0, views=(0, 40, 90, 180), out="view-hl", look_=None, size=440, shot="head", col=(.23, .115, .06), samples=20):
    import bpy, clothes, base
    from mathutils import Matrix
    B = base.load(); sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.cycles.transparent_max_bounces = 12; sc.view_settings.view_transform = "Standard"
    top, kw = clothes.PARTS["top:shirt"](B, 1); hide = set(kw["meta"]["hide"]); SUIT = ("collar", "chest", "belly", "hips", "uparmA", "uparmB", "thighA", "thighB", "shinA"); rows = []; Bl = lambda v: (v[0], -v[2], v[1])
    n = 512; t, s_, o = sheets.hair(n); px = np.ones((n, n, 4), "f4"); px[..., 0], px[..., 1], px[..., 2] = t, s_ * .5 + .5, o; img = bpy.data.images.new("strands", n, n, float_buffer=False); img.colorspace_settings.name = "Non-Color"; img.pixels.foreach_set(px[::-1].ravel()); img.update(); print("strands", round(time.time() - T0, 1), flush=True)
    def material(name, hair):
        mt = bpy.data.materials.new(name); mt.use_nodes = True; nt = mt.node_tree; bs = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"); at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "Col"; bs.inputs["Roughness"].default_value = .45 if hair else .7
        if not hair: nt.links.new(at.outputs["Color"], bs.inputs["Base Color"]); return mt
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = img; se = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(tx.outputs["Color"], se.inputs[0]); ma = nt.nodes.new("ShaderNodeMath"); ma.operation = "MULTIPLY_ADD"; ma.inputs[1].default_value = 1.15; ma.inputs[2].default_value = .42; nt.links.new(se.outputs[0], ma.inputs[0]); mu = nt.nodes.new("ShaderNodeVectorMath"); mu.operation = "SCALE"; nt.links.new(at.outputs["Color"], mu.inputs[0]); nt.links.new(ma.outputs[0], mu.inputs["Scale"]); nt.links.new(mu.outputs[0], bs.inputs["Base Color"])
        st = nt.nodes.new("ShaderNodeMath"); st.operation = "GREATER_THAN"; st.inputs[1].default_value = .4; nt.links.new(se.outputs[2], st.inputs[0]); nt.links.new(st.outputs[0], bs.inputs["Alpha"]); return mt
    M0, M1 = material("cloth", False), material("hair", q < 2); w_ = bpy.data.worlds.new("w"); w_.use_nodes = True; bg = next(x for x in w_.node_tree.nodes if x.type == "BACKGROUND"); bg.inputs[0].default_value = (.62, .72, .82, 1); bg.inputs[1].default_value = .75; sc.world = w_
    for name in ids:
        for ob in list(bpy.data.objects): bpy.data.objects.remove(ob)
        m, k = PARTS["style:" + name](B, q); print(name, sum(len(f) - 2 for f in m.f), "triangles", len(m.v), "points", {r: sum(len(f) - 2 for f, a in zip(m.f, m.a) if a[2] == r) for r in {a[2] for a in m.a}}, round(time.time() - T0, 1), "s", flush=True); b = B.as_mesh([z for z in ZONES if z not in hide]); zones = [z for z in B.zone if z not in hide]; slots = [B.slot[f[0]] for f in B.F]; slots = [x for x, z in zip(slots, B.zone) if z not in hide]; b.a = [("dark" if z in SUIT else x, 1, "") for x, z in zip(slots, zones)]
        AO = bake_ao(m, k["normals"], k["ao"], dist=k["aodist"]) if q < 3 else np.ones(len(m.v))
        for x, N, A in ((b, None, None), (top, None, None), (m, k["normals"], AO)):
            V = np.array(x.v) if not look_ else B.shaped(x.v, x.w, {n_: 1.0 for n_ in look_.split(",")}); me = bpy.data.meshes.new("p"); me.from_pydata([Bl(p) for p in V], [], [list(f) for f in x.f]); C = {"skin": (.78, .50, .36), "hair": col, "top": (.80, .79, .74), "acc": (.90, .50, .12), "eye": (.9, .9, .9), "dark": (.10, .10, .12)}; at = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER"); data = []
            for f, a in zip(x.f, x.a):
                for i in f: t = a[1] * (A[i] if A is not None else 1); data += [*(c * t for c in C.get(a[0], (.6, .6, .6))), 1]
            at.data.foreach_set("color", data); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.materials.append(M1 if N is not None else M0)
            if N is not None:
                uv = me.uv_layers.new(name="UV"); uv.data.foreach_set("uv", [y for c in k["corner"] for u, v in c for y in (u, 1 - v)]); me.normals_split_custom_set_from_vertices([Bl(n_) for n_ in N])
            ob = bpy.data.objects.new("p", me); bpy.context.collection.objects.link(ob)
        ims = []; ctr, h = {"head": ((0, 5.62, 0), 1.45), "bust": ((0, 5.05, 0), 2.7)}[shot]; w = size; sc.render.resolution_x = sc.render.resolution_y = w; cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.ortho_scale = h; co = bpy.data.objects.new("c", cam); bpy.context.collection.objects.link(co); sc.camera = co
        l = bpy.data.lights.new("sun", "SUN"); l.energy = 3.0; l.angle = .05; lo = bpy.data.objects.new("sun", l); bpy.context.collection.objects.link(lo); d = unit(V3(2.6, 3.6, 3.0)); lo.rotation_mode = "QUATERNION"; lo.rotation_quaternion = Vector(Bl(d)).to_track_quat("Z", "Y")
        for a in views:
            r = math.radians(a); el = math.radians(8); d = V3(math.sin(r) * math.cos(el), math.sin(el), math.cos(r) * math.cos(el)); e = V3(*ctr) + d * 20; x = unit(np.cross(V3(0, 1, 0), d)); y = np.cross(d, x); co.matrix_world = Matrix([[Bl(x)[i], Bl(y)[i], Bl(d)[i], Bl(e)[i]] for i in range(3)] + [[0, 0, 0, 1]])
            f_ = os.path.join(OUT, "_v.png"); sc.render.filepath = f_; sc.render.image_settings.file_format = "PNG"; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f_); a_ = np.empty(w * w * 4, "f4"); im.pixels.foreach_get(a_); ims.append(a_.reshape(w, w, 4)); bpy.data.images.remove(im)
        rows.append(np.concatenate(ims, axis=1)); print("  drawn", round(time.time() - T0, 1), flush=True)
    os.remove(f_); A = np.concatenate(rows[::-1], axis=0); A[..., 3] = 1; im = bpy.data.images.new("o", A.shape[1], A.shape[0]); im.pixels.foreach_set(A.ravel()); im.filepath_raw = os.path.join(OUT, out + ".png"); im.file_format = "PNG"; im.save(); print("picture", out)
def folk(name, rows, opt):
    """Many people, bodies, jackets and moments of a movement in one picture: hair_coils.look draws, this adds the movement. rows: 'long+jacket:puffer', ...; who=, turn=, q= as there; pose=walk@.25"""
    import base, hair_coils, rig, clips; B = base.load(); opt = dict(opt); opt["from"] = "hair_long,clothes_outer,clothes_tops" + ("," + opt["more"] if "more" in opt else ""); put = opt.pop("pose", None); shaped = B.shaped
    if put:
        n, t = (put.split("@") + ["0"])[:2]; n in clips.CLIPS or __import__("clips_moves"); T_, hp, _ = rig.solve(clips.CLIPS[n]["fn"](float(t)))
        def moved(P, Wt, mix, head=None):
            V = shaped(P, Wt, mix, head); Wt = np.asarray(Wt, float); Q = B.joints(mix); G, X = {"root": np.eye(3)}, {"root": V3(0, 0, 0)}; out = np.zeros_like(V)
            for b in BONES[1:]: p = PARENT[b]; X[b] = X[p] + G[p] @ (Q[b] - Q[p]) + (hp if b == "hips" else 0); G[b] = G[p] @ T_.get(b, np.eye(3))
            for i, b in enumerate(BONES): out += Wt[:, i:i + 1] * ((V - Q[b]) @ G[b].T + X[b])
            return out
        B.rest_, B.shaped = shaped, moved
    hair_coils.look(B, "x", [("" if ":" in x.split("+")[0] else "style:") + x for x in rows], opt); os.replace(os.path.join(OUT, "coils-x.jpg"), os.path.join(OUT, "long-" + name + ".jpg"))
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; opt = dict(x.split("=", 1) for x in a if "=" in x); ids = [x for x in a if "=" not in x and x != "view"] or [n[6:] for n in PARTS if OWNER.get(n) == __name__]
    if ids[:1] == ["folk"]: folk(ids[1], ids[2].split(","), opt); sys.exit(0)
    if ids[:1] == ["try"]:      # only some styles, in files of their own that install.py does not see: try NAME STYLE ... q=0,1,2,3 (out/try-NAME.bin, out/try-NAME-hi.bin)
        import base; B = base.load(); pk = Pack("hair", B)
        for n in ids[2:]:
            for q in [int(x) for x in opt.get("q", "0,1,2,3").split(",")]: r_ = PARTS["style:" + n](B, q); d = pk.part("style:" + n, r_[0], q, **r_[1]); print(n, q, d["t"], "triangles", d["n"], "points", round(time.time() - T0, 1), "s", flush=True)
        for h in (0, 1): save(f"try-{ids[1]}{'-hi' if h else ''}.bin", {"module": "hair", "parts": pk.parts[h]}, pk.buf[h]) if pk.parts[h] else None
        sys.exit(0)
    if ids[:1] == ["wear"]:      # how far shirt and jackets stand off the body, round the body (left to right) and downwards
        import base, clothes, clothes_outer; kit = clothes.PARTS["top:shirt"]; import clothes_tops; B = base.load(); H = Long(B, 1); ta = [0, .4, .8, 1.2, 1.57, 1.9, 2.2, 2.5, 2.8, pi]; ys = [0, -.08, -.16, -.24, -.32, -.42, -.54, -.68, -.84, -1.0, -1.16]
        ys = [.35, .28, .21, .14, .07] + ys[:11]
        for n in ["kit", "style:long", "top:shirt", "top:polo", "top:turtle", "top:mandarin", "top:sweater", "top:hoodie"] + ["jacket:" + x for x in "blazer denim bomber puffer raincoat coat fleece".split()]:
            m = (kit if n == "kit" else {**PARTS, **clothes.PARTS, **clothes_outer.PARTS, **clothes_tops.PARTS}[n])(B, 1)[0]; T_ = m.bvh(); T_ = T_[0] if isinstance(T_, tuple) else T_; print(n)
            for y in ys:
                row = []
                for t in ta:
                    d = Vector((math.sin(t), 0, math.cos(t))); far = Vector((0, CHIN + y, AX)) + d * 3; h = T_.ray_cast(far, -d); r_ = 3 - h[3] if h[0] is not None else 0; row.append("%5.2f" % (r_ - H.around(t, y)) if r_ > .05 else "  -  ")
                print("  %5.2f" % y, " ".join(row))
        sys.exit(0)
    if ids[:1] == ["gap"]:      # how far the closed surfaces stand off the skull, before and after lifting: gap STYLE q
        import base; B = base.load(); q = int(ids[2]); keep_ = {k_: getattr(Long, k_) for k_ in ("cover", "settle", "clear")}
        def tell(H, tag):
            holds(B, H.m.v, H.hold); V0, W0 = np.array(H.m.v), np.array(H.m.w)
            for name, (mix, sk, sh, hu) in (("rest", bodies(B)[0]), ("woman", bodies(B)[1]), ("heavy", bodies(B)[3])):
                V = rest(B)(V0, W0, *mix) if mix[0] else V0; low = []
                for n_, (f, d_) in enumerate(H.skin):
                    for tri in ((0, 1, 2), (0, 2, 3), (0, 1, 3), (1, 2, 3)):
                        for u_ in ((1/3, 1/3, 1/3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6)):
                            p = sum(x * V[f[i]] for x, i in zip(u_, tri))
                            if p[1] - CHIN > -.1: low.append((-lack(sk, p, 0, H.out(p), .4), n_, tuple(np.round(p - V3(0, CHIN, 0), 2)), tuple(round(float(d_[i]), 2) for i in f), tuple(round(float(np.linalg.norm(V0[i] - H.was[i])), 3) for i in f)))
                low.sort(); print(tag, name, len(H.skin), "faces;", " ".join("%.3f#%d@%s k%s moved%s" % x for x in low[:1] + [y for y in low[1:40] if y[1] != low[0][1]][:3]))
        for k_ in keep_:
            def go(H, *a, k_=k_):
                if k_ == "cover": H.was = [np.array(p) for p in H.m.v]; tell(H, "before")
                keep_[k_](H, *a); tell(H, "after " + k_)
            setattr(Long, k_, go)
        PARTS["style:" + ids[1]](B, q); sys.exit(0)
    if ids[:1] == ["prof"]:      # half width / depth behind of the shaped hair at each height, under different conditions: prof STYLE
        import base, collections; B = base.load()
        def show(tag):
            B.__dict__.pop("skins_", None)
            m, kw = PARTS["style:" + ids[1]](B, 0); print("==", tag, "regs", dict(collections.Counter(B.reg)).get("neck"), dict(collections.Counter(B.reg)).get("collar"), "raw", np.round(np.ptp(np.array(m.v), axis=0), 3))
            for who, mix, face in (("rest", {}, None), ("woman", dict(fem=1), None), ("heavy", dict(masc=1, heavy=.9), "jowl")):
                V = B.shaped(np.array(m.v), np.array(m.w), mix, face if face in B.heads else None) if mix else np.array(m.v); y0 = B.joints(mix)["head"][1]; row = []
                for y in (.5, .35, .2, .1, 0, -.1, -.2, -.3, -.4): Q = V[(abs(V[:, 1] - y0 - y) < .05) & (V[:, 2] < 0)]; row.append("%.2f/%.2f" % (Q[:, 0].max(), Q[:, 2].min()) if len(Q) else "-")
                T_ = BVHTree.FromPolygons([tuple(p) for p in V], [tuple(f) for f in m.f]); far = lambda x, y: (lambda h: h[0][2] if h[0] is not None else 9)(T_.ray_cast(Vector((x, y0 + y, -3)), Vector((0, 0, 1)))); print("  %-6s" % who, " ".join(row), "| behind", " ".join("%.2f" % far(0, y) for y in (.5, .35, .2, .1, 0, -.1, -.2, -.3, -.4, -.5)), "| at .2", " ".join("%.2f" % far(.2, y) for y in (.5, .35, .2, .1, 0, -.1, -.2, -.3, -.4, -.5)))
        show("as built"); import clothes_outer; show("after clothes_outer"); import clothes_tops; show("after clothes_tops"); clothes_tops.PARTS["top:shirt"](B, 0); show("after its shirt was made"); clothes_tops.PARTS["top:shirt"](B, 1); show("again"); sys.exit(0)
    if ids[:1] == ["hit"]:      # what is seen from behind, ray by ray: hit STYLE q x0,x1 y0,y1
        import base; B = base.load(); q = int(ids[2]); m, kw = PARTS["style:" + ids[1]](B, q); A_ = bake_ao(m, np.asarray(kw["normals"]), dist=.24); A_ = [float(np.mean([A_[i] for i in f])) for f in m.f]; X, Y = ([float(z) for z in s_.split(",")] for s_ in ids[3:5]); from mathutils.bvhtree import BVHTree; top = max(p[1] for p in m.v)
        for name, mix, face in (("base", {}, None), ("heavy", dict(masc=1, heavy=.9), "jowl")):
            V = B.shaped(np.array(m.v), np.array(m.w), mix, face if face in B.heads else None) if mix else np.array(m.v); T_ = BVHTree.FromPolygons([tuple(p) for p in V], [tuple(f) for f in m.f]); S_ = B.shaped(B.V, B.W, mix, face if face in B.heads else None) if mix else B.V; K_ = BVHTree.FromPolygons([tuple(p) for p in S_], [tuple(f) for f in B.F]); rise = max(p[1] for p in V) - top; print(name, "head higher by", round(rise, 3))
            for y in np.linspace(Y[0], Y[1], 17):
                row = []
                for x in np.linspace(X[0], X[1], 9):
                    o = Vector((x, CHIN + y + rise, -4)); h = T_.ray_cast(o, Vector((0, 0, 1))); k = K_.ray_cast(o, Vector((0, 0, 1))); row.append("%4d%s%.2f/%.2f%+.2f" % (h[2], m.a[h[2]][2][:1] or "-", m.a[h[2]][1], A_[h[2]], (k[3] if k[0] is not None else 9) - h[3]) if h[0] is not None else "      -        ")
                print("  %5.2f" % y, " | ".join(row))
        sys.exit(0)
    if "probe" in opt:
        import base; B = base.load(); keep = Long.body
        def body(H, F_, *x, **k):
            for i in range(F_.n): print(i, " ".join("%.2f/%.2f/%.3f" % tuple(B.where(F_.G[i, int(j * (F_.m - 1))])) for j in (0, .2, .4, .6, .8, 1)))
            return keep(H, F_, *x, **k)
        Long.body = body; PARTS["style:" + ids[0]](B, 0); sys.exit(0)
    os.makedirs(OUT, exist_ok=True); view(ids, int(opt.get("q", 0)), tuple(int(x) for x in opt.get("turn", "0,40,90,180").split(",")), opt.get("out", "view-hl"), opt.get("look"), shot=opt.get("shot", "head"))
