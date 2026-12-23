# Town people, part 2: the body everything is fitted to, made from the free base body (mh.py) in our rest pose and proportions.
# It is only a dress form: nobody ever sees it without clothes, and the parts under clothes never reach the app. BODY = load() gives:
#   V, F        points and faces in the rest pose (body units), reg: a region per face, zone: a skin zone per face
#   W           bone weights per point;  J (core.py) never changes, whatever the body: clips do not depend on it
#   ring / arm / leg   sections of the surface at "pattern" heights (core.up), for clothes;  lift()  keeps cloth off the skin;  weights(p)  from the skin
#   shapes      fem, masc, kid, elder, heavy, slim, strong: how body and joints change; heads: one set per face shape
#   bind(P)     ties any points to ~600 control points, so that whatever is worn follows every shape in the app
import pickle, hashlib
from core import *
SHAPES = ["fem", "masc", "kid", "elder", "heavy", "slim", "strong"]
CACHE = os.path.join(HERE, "out", "base.cache")

def region(b):
    b = BONES[b]; s = b[-1] if b[-1] in "LR" and b not in ("root",) else ""; k = b[:-1] if s else b
    return "head" if k in ("head", "tail") else "neck" if k == "neck" else ("hand" if k in ("hand", "thumb", "indx", "indt", "fing", "tip") else "arm" if k in ("arm", "fore") else "foot" if k in ("foot", "toe") else "leg" if k in ("leg", "shin") else "torso") + (s if k != "clav" and s else "")
def zone_of(p, reg):
    if reg in ("head", "ear"): return "head"
    if reg == "neck": return "neck" if dn(p[1]) > 4.93 else "collar"
    if reg[:3] == "arm": d = da(np.dot(p * V3(1 if p[0] > 0 else -1, 1, 1) - SH, ARM_DIR)); return "uparmA" if d < .52 else "uparmB" if d < 1.10 else "forearmA" if d < 1.62 else "forearmB"
    y = dn(p[1])
    if reg[:3] == "leg": return "thighA" if y > 2.28 else "thighB" if y > 1.64 else "shinA" if y > .98 else "shinB"
    if reg[:4] in ("hand", "foot"): return reg[:4]
    return "collar" if y > 4.58 else "chest" if y > 4.02 else "belly" if y > 3.42 else "hips"

class Body:
    def __init__(s, V, F, W, reg, slot=None, uv=None, first=()):
        s.first = list(first); s.V, s.F, s.W, s.reg, s.slot, s.uv = np.array(V, float), [tuple(f) for f in F], np.array(W, float), list(reg), slot, uv
        s.C = np.array([s.V[list(f)].mean(axis=0) for f in s.F]); s.zone = [zone_of(c, r) for c, r in zip(s.C, s.reg)]; s.shapes, s.heads = {}, {}; s._t, s._h = {}, {}; s._cp()
    # ---- finding places on the skin
    def tree(s, regs=None):
        k = regs or "all"
        if k not in s._t: ids = [i for i, r in enumerate(s.reg) if regs is None or r in regs]; s._t[k] = (BVHTree.FromPolygons([Vector(p) for p in s.V], [s.F[i] for i in ids]), ids)
        return s._t[k]
    def near(s, p, regs=None):
        """-> (point on the skin, its outward normal, signed distance, face number)"""
        t, ids = s.tree(regs); q, n, i, d = t.find_nearest(Vector(p)); q, n = np.array(q), np.array(n); v = np.array(p) - q; return q, n, (d if np.dot(v, n) >= 0 else -d), ids[i]
    def weights(s, p, regs=None):
        q, n, d, i = s.near(p, regs); f = list(s.F[i]); w = 1 / (np.linalg.norm(s.V[f] - q, axis=1) + 1e-4) ** 2; return (s.W[f] * (w / w.sum())[:, None]).sum(axis=0)
    def _out(s, o, d, regs, most, dflt):
        """How far the surface is from o along d, seen from inside, at most `most`."""
        h = s.tree(regs)[0].ray_cast(Vector(o), Vector(d), most); return h[3] if h[0] is not None else dflt
    HOLE = SH[0] - .006   # x of the armhole
    def _radii(s, y, n, neck):
        o = V3(0, up(y), lerp(.03, -.05, smooth(4.6, 4.9, y))); R = []
        for i in range(n):
            a = 2 * math.pi * i / n; d = V3(math.cos(a), 0, math.sin(a)); lim = s.HOLE / max(abs(d[0]), .05) if y > 4.0 else 1.2
            if y < 3.4: h = s.tree(("torso", "legL", "legR"))[0].ray_cast(Vector(o + d * 1.3), Vector(-d), 1.3); R.append(1.3 - h[3] if h[0] is not None else .3); continue      # from outside: between the legs there is nothing in the middle
            R.append(s._out(o, d, ("neck", "torso", "head") if neck else ("torso", "neck", "armL", "armR", "legL", "legR"), lim, lim if y > 4.0 else .3))
        return o, np.array(R)
    def ring(s, y, off=0.0, n=12, neck=False):
        """A section through the trunk at (pattern) height y, widened by off. Point 0 = the figure's left, then the front."""
        o, R = s._radii(y, n, neck); return [o + V3(math.cos(a), 0, math.sin(a)) * (r + off) for a, r in zip([2 * math.pi * i / n for i in range(n)], R)]
    def hang(s, y, off=0.0, drape=.6, n=12):
        """Like ring, but as cloth: it bridges hollows (drape 1 = pulled straight from bulge to bulge) and falls from the chest instead of following the belly in."""
        key = (y, n)
        if key not in s._h:
            o, R = s._radii(y, 36, False); A = np.arange(36) * 2 * math.pi / 36; X = np.column_stack([np.cos(A), np.sin(A)]); hull = np.array([(R * np.clip(X @ x, 0, 1) ** 1).max() for x in X]); hull = (R + np.minimum(hull, R * 1.25)) / 2
            for k in range(1, 5): # what hangs down from above
                yy = y + .16 * k
                if yy < 4.45: hull = np.maximum(hull, s._radii(yy, 36, False)[1] - .045 * k)
            s._h[key] = (o, R[::36 // n], hull[::36 // n])
        o, R, H = s._h[key]; r = lerp(R, np.maximum(R, H), drape) + off; return [o + V3(math.cos(a), 0, math.sin(a)) * q for a, q in zip([2 * math.pi * i / n for i in range(n)], r)]
    def arm(s, d, off=0.0, n=8):
        """A section through the left arm, d along it from the shoulder joint. Point 0 = top, then the front."""
        d = ua(d); u_, o = V3(1, 1, 0) / math.sqrt(2), SH + ARM_DIR * d; D = [u_ * math.cos(a) + V3(0, 0, 1) * math.sin(a) for a in [2 * math.pi * i / n for i in range(n)]]; return [o + v * (s._out(o, v, ("armL", "handL", "torso", "neck"), .27 if d < .3 else .33, .17) + off) for v in D]
    def leg(s, y, off=0.0, n=8):
        """A section through the left leg at height y. Point 0 = outside, then the front."""
        y = up(y); a, b, c = J["legL"], J["shinL"], J["footL"]; o = lerp(b, a, (y - b[1]) / (a[1] - b[1])) if y > b[1] else lerp(c, b, (y - c[1]) / (b[1] - c[1])); o = V3(o[0], y, o[2]); P = [o + v * (s._out(o, v, ("legL", "footL", "torso"), .42, .2) + off) for v in [V3(math.cos(t), 0, math.sin(t)) for t in [2 * math.pi * i / n for i in range(n)]]]
        return [V3(max(.014, p[0]), p[1], p[2]) for p in P]
    def lift(s, m, least=.012, regs=None, only=None):
        """Last step of every garment: points closer to the skin than `least` (or under it) are pushed out. -> how many"""
        c = 0
        for i, p in enumerate(m.v):
            if only and not only(p): continue
            q, n, d, f = s.near(p, regs)
            if d < least: m.v[i] = q + n * least; c += 1
        return c
    # ---- the foot of the neck: it lies low in front and high at the nape, so collars, necklaces and scarves follow this line
    def _nk(s):
        if "neck" not in s._h:
            nt, Y = 48, np.arange(5.34, 4.70, -.02); T = s.tree(("neck", "torso", "head"))[0]; R = np.ones((len(Y), nt)) * .9
            for j, y in enumerate(Y):
                for i in range(nt): t = 2 * math.pi * i / nt; h = T.ray_cast(Vector((0, y, -.01)), Vector((math.sin(t), 0, math.cos(t))), .9); R[j, i] = h[3] if h[0] is not None else .9
            lo = int(np.argmin(np.abs(Y - 5.22))); L = []
            for i in range(nt): j0 = lo + int(np.argmin(R[lo:lo + 14, i])); j = next((j for j in range(j0, len(Y)) if R[j, i] > R[j0, i] + .055), len(Y) - 1); L.append(Y[j])
            L = np.array(L)
            for _ in range(4): L = (np.roll(L, 1) + 2 * L + np.roll(L, -1)) / 4
            for i in range(nt): L[i] = lerp(L[i], (L[round(2.0 / (2 * math.pi) * nt)] + L[-round(2.0 / (2 * math.pi) * nt)]) / 2, smooth(1.6, 2.3, min(i, nt - i) * 2 * math.pi / nt))      # straight across the nape, as cloth lies
            s._h["neck"] = (Y, R, L)
        return s._h["neck"]
    def neck(s, t, h=0.0, off=0.0):
        """A point h above the foot of the neck in direction t (0 ahead, + the figure's left), off outside the skin."""
        Y, R, L = s._nk(); a = (t / (2 * math.pi) * 48) % 48; i, u = int(a) % 48, a - int(a); k = (i + 1) % 48; y = L[i] * (1 - u) + L[k] * u + h; b = min(max((Y[0] - y) / .02, 0), len(Y) - 1.001); j, v = int(b), b - int(b); r = (R[j, i] * (1 - u) + R[j, k] * u) * (1 - v) + (R[j + 1, i] * (1 - u) + R[j + 1, k] * u) * v + off; return V3(math.sin(t) * r, y, -.01 + math.cos(t) * r)
    # ---- the head as a map: t = angle round it (0 ahead, + = the figure's left), y = height from chin 0 to crown 1
    SC = V3(0, CHIN + .470, .015)     # the middle of the skull
    def _map(s):
        if "map" not in s._h:
            nt, np_ = 96, 72; R = np.zeros((np_ + 1, nt))
            for j in range(np_ + 1):
                for i in range(nt): p, t = math.pi * .92 * j / np_, 2 * math.pi * i / nt; d = V3(math.sin(p) * math.sin(t), math.cos(p), math.sin(p) * math.cos(t)); h = s.tree(("head", "neck", "torso"))[0].ray_cast(Vector(s.SC + d * 1.2), Vector(-d), 1.2); R[j, i] = 1.2 - h[3] if h[0] is not None else .2
            s._h["map"] = R
        return s._h["map"]
    def radius(s, t, ph):
        M = s._map(); a = (t / (2 * math.pi) * 96) % 96; b = min(max(ph / (math.pi * .92) * 72, 0), 72 - 1e-6); i, j = int(a) % 96, int(b); u, v = a - int(a), b - j; k = (i + 1) % 96; return (M[j, i] * (1 - u) + M[j, k] * u) * (1 - v) + (M[j + 1, i] * (1 - u) + M[j + 1, k] * u) * v
    def at_ph(s, t, ph, d=0.0):
        """The place on the head in direction t, ph (angle down from the crown), d off the skin along its normal."""
        dr = lambda t, p: V3(math.sin(p) * math.sin(t), math.cos(p), math.sin(p) * math.cos(t)); p = s.SC + dr(t, ph) * s.radius(t, ph)
        if not d: return p
        e = .04; q = max(ph, .03); b = dr(t, q + e) * s.radius(t, q + e) - dr(t, q - e) * s.radius(t, q - e); a = dr(t + e, q) * s.radius(t + e, q) - dr(t - e, q) * s.radius(t - e, q); n = np.cross(b, a); n = unit(n); return p + (n if np.dot(n, dr(t, q)) > 0 else -n) * d
    def ph_of(s, t, y):
        Y = CHIN + y * CROWN; lo, hi = 0.0, math.pi * .91
        for _ in range(22): m = (lo + hi) / 2; lo, hi = (m, hi) if s.SC[1] + math.cos(m) * s.radius(t, m) > Y else (lo, m)
        return (lo + hi) / 2
    def on_head(s, t, y, d=0.0): return s.at_ph(t, s.ph_of(t, y), d)
    def where(s, p):
        """(t, ph, how far off the head) of any point."""
        v = np.array(p) - s.SC; r = np.linalg.norm(v); t, ph = math.atan2(v[0], v[2]), math.acos(max(-1, min(1, v[1] / max(r, 1e-9)))); return t, ph, r - s.radius(t, ph)
    # ---- shapes: everything moves with the skin next to it (control points), and what stands off the skin is stretched like its bones
    def _cp(s, n=600):
        used = {i for f in s.F for i in f}; ok = [i for i in sorted(used) if not s.slot or s.slot[i] == "skin"]; pos = {i: k for k, i in enumerate(ok)}; X = s.V[ok].copy(); hd = X[:, 1] > 5.0; X[hd] *= 1.9; X[hd, 1] -= 5.0 * .9; pick = [int(np.argmax(X[:, 1]))] + [pos[i] for i in s.first]; d = np.min([np.linalg.norm(X - X[k], axis=1) for k in pick], axis=0)
        for _ in range(n - len(pick)): k = int(np.argmax(d)); pick.append(k); d = np.minimum(d, np.linalg.norm(X - X[k], axis=1))
        s.cp = np.array([ok[k] for k in pick]); s.CP = s.V[s.cp]
    def bind(s, P):
        P = np.asarray(P, float); I, Wt = [], []
        for a in range(0, len(P), 2000):
            D = np.linalg.norm(P[a:a + 2000, None] - s.CP[None], axis=2); o = np.argsort(D, axis=1)[:, :5]; d = np.take_along_axis(D, o, axis=1); w = (np.maximum(1 - d[:, :4] / np.maximum(d[:, 4:5], 1e-6), 0) ** 2 + 1e-6) / (d[:, :4] ** 2 + 1e-5); I.append(o[:, :4]); Wt.append(w / w.sum(axis=1, keepdims=True))
        w = np.vstack(Wt); q = np.round(w * 255).astype(int); q[:, 0] += 255 - q.sum(axis=1); return np.vstack(I), q
    def add_shape(s, name, V2, J2, H):
        """V2: the same points in the other shape; J2: its joints; H (4 x 3): the turn-and-stretch of the whole head, without what the face morphs do."""
        X = np.hstack([s.V, np.ones((len(s.V), 1))]); A = np.hstack([s.W[:, b:b + 1] * X for b in range(NB)]); D = V2 - s.V; lam = .02
        sol = np.linalg.solve(A.T @ A + lam * np.eye(A.shape[1]), A.T @ D); s.shapes[name] = dict(H=np.array(H), A=sol.reshape(NB, 4, 3), r=D[s.cp], j=np.array([J2[b] - J[b] for b in BONES]))
    def shaped(s, P, Wt, mix, head=None):
        """Where points P (weights Wt) lie for a mix of shapes, exactly as figure.js does it. head: name of a face shape."""
        P = np.asarray(P, float); Wt = np.asarray(Wt, float); I, w = s.bind(P); w = w / 255.; out = P.copy(); X = P - (s.CP[I] * w[..., None]).sum(axis=1)
        for k, v in mix.items(): S = s.shapes[k]; out += v * (np.einsum("nb,nc,bcd->nd", Wt, X, S["A"][:, :3]) + (S["r"][I] * w[..., None]).sum(axis=1))
        if head: out += (s.heads[head][I] * w[..., None]).sum(axis=1)
        return out
    def joints(s, mix): return {b: J[b] + sum(v * s.shapes[k]["j"][i] for k, v in mix.items()) for i, b in enumerate(BONES)}
    def as_mesh(s, zones=None):
        m = Mesh(); m.v = [p for p in s.V]; m.w = [w for w in s.W]; keep = [i for i, z in enumerate(s.zone) if zones is None or z in zones]; m.f = [s.F[i] for i in keep]; m.a = [("skin", 1.0, s.reg[i]) for i in keep]; return m

HEAD_K = .867; CROWN = .81   # the crown of a grown-up is .81 above the chin
# the head net is 1 high; a grown-up is 7 heads tall
def cc0():
    """The base body, its shapes and its face shapes."""
    import mh, head
    N, n, D = head.NET, mh.data()["body"], mh.data(); O = head.O; src = N.src; inner = {int(src[i]) for i in N.inner}; ear = sorted(int(src[i]) for i in N.ears); at = {j: i for i, j in enumerate(ear)}; flat = np.zeros((n, 3)); flat[src[src < n]] = N.flat_ears()[:len(src)][src < n] * HEAD_K
    def pts(P): return np.vstack([P[:n] + flat, O + N.ball(0, P) * HEAD_K, O + N.ball(1, P) * HEAD_K, P[ear]])
    F, slot, W_ = [], ["skin"] * n, D["W"][:n]
    for f in D["groups"]["body"]:
        if sum(i in inner for i in f) < 2: F.append(tuple(f))
    m0 = len(F); m = len(N.balls[0])
    for k in range(2): b0 = N.balls[k][0]; F += [tuple(i - b0 + n + k * m for i in f) for f, s_ in N.faces if s_ == "eye" and b0 <= f[0] < b0 + m]
    m1 = len(F); F += [tuple(at[i] + n + 2 * m for i in f) for f in D["groups"]["body"] if all(i in at for i in f)]; slot += ["eye"] * (2 * m) + ["skin"] * len(ear); Wt = np.vstack([W_, np.tile(W(head=1), (2 * m, 1)), W_[ear]])
    reg = [region(int(np.argmax(Wt[list(f)].sum(axis=0)))) if k < m0 else "head" if k < m1 else "ear" for k, f in enumerate(F)]; P, _ = mh.people()["mean"]; b = Body(pts(P), F, Wt, reg, slot, first=[int(src[i]) for i in N.rim])
    X = N.X0; br = min((i for i in N.nb if abs(X[i, 0]) < .003 and X[i, 2] > .2), key=lambda i: abs(X[i, 1] - (N.eye_c[0][1] + .012))); b.bridge = br; E = X[[i for i in N.ears if X[i, 0] > 0 and np.linalg.norm(N.flat_ears()[i]) > .012]]; hi = E[:, 1].max(); E = E[E[:, 1] > hi - .05]; root = V3(E[:, 0].min(), hi - .028, E[:, 2].mean())
    b.mark = {"eyeL": head_at(X[N.balls[0][0]]), "bridge": head_at(X[br]), "earL": head_at(root), "chin": P[mh.head_marks()["chin"]], "crown": b.SC + V3(0, b.radius(0, 0), 0)}
    for k in SHAPES: Q, J2 = mh.people()[k]; b.add_shape(k, pts(Q), J2, N.person(k)[0])
    for k, t in head.FACE_SHAPES.items(): d = mh.delta(t) * mh.BU * mh.HU; hw = np.clip((D["W"][:, BI["head"]] + D["W"][:, BI["tail"]]) * 4, 0, 1); d = d * hw[:, None]; b.heads[k] = np.vstack([d[:n], np.zeros((2 * m, 3)), d[ear]])[b.cp]
    return b
def head_at(p): return V3(p[0] * HEAD_K, CHIN + p[1] * HEAD_K, .161 + p[2] * HEAD_K)

def load():
    """The body, from the cache if none of its sources changed."""
    src = b"".join(open(os.path.join(HERE, f), "rb").read() for f in ("core.py", "base.py", "mh.py", "head.py")); key = hashlib.md5(src).hexdigest()
    if os.path.exists(CACHE):
        k, b = pickle.load(open(CACHE, "rb"))
        if k == key: b._t, b._h = {}, {}; return b
    b = cc0(); t, b._t, b._h = b._t, {}, {}; os.makedirs(OUT, exist_ok=True); pickle.dump((key, b), open(CACHE, "wb")); return b
