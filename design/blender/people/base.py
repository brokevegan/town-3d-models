# Town people, part 2: the naked body everything is fitted to. Two sources deliver the same thing:
#   own()  - the body made by body.py and head.py (stands in until the CC0 body is there)
#   cc0()  - the CC0 base body with its shape targets, posed onto our skeleton (core.J)        [added when the files arrive]
# Nothing outside this file may care which one is used. BODY = load() gives:
#   V, F        points and quads in the rest pose (body units), reg: a region per face, zone: a skin zone per face
#   W           bone weights per point;  J (core.py) never changes, whatever the body: clips do not depend on it
#   ring / arm / leg   sections of the surface, for clothes;  lift()  keeps cloth off the skin;  weights(p)  from the skin
#   shapes      fem, masc, kid, elder, heavy, slim, strong: how body and joints change; heads: one set per face shape
#   bind(P)     ties any points to ~560 control points, so that whatever is worn follows every shape in the app
import pickle, hashlib
from core import *
SHAPES = ["fem", "masc", "kid", "elder", "heavy", "slim", "strong"]
CACHE = os.path.join(HERE, "out", "base.cache")

def region(b):
    b = BONES[b]; s = b[-1] if b[-1] in "LR" and b not in ("root",) else ""; k = b[:-1] if s else b
    return "head" if k in ("head", "tail") else "neck" if k == "neck" else ("hand" if k in ("hand", "thumb", "indx", "indt", "fing", "tip") else "arm" if k in ("arm", "fore") else "foot" if k in ("foot", "toe") else "leg" if k in ("leg", "shin") else "torso") + (s if k != "clav" and s else "")
def zone_of(p, reg):
    if reg in ("head", "ear"): return "head"
    if reg == "neck": return "neck" if p[1] > 4.93 else "collar"
    if reg[:3] == "arm": d = np.dot(p * V3(1 if p[0] > 0 else -1, 1, 1) - SH, ARM_DIR); return "uparmA" if d < .52 else "uparmB" if d < 1.10 else "forearmA" if d < 1.62 else "forearmB"
    if reg[:3] == "leg": return "thighA" if p[1] > 2.28 else "thighB" if p[1] > 1.64 else "shinA" if p[1] > .98 else "shinB"
    if reg[:4] in ("hand", "foot"): return reg[:4]
    return "collar" if p[1] > 4.58 else "chest" if p[1] > 4.02 else "belly" if p[1] > 3.42 else "hips"

class Body:
    def __init__(s, V, F, W, reg, slot=None, uv=None):
        s.V, s.F, s.W, s.reg, s.slot, s.uv = np.array(V, float), [tuple(f) for f in F], np.array(W, float), list(reg), slot, uv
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
    HOLE = .585   # x of the armhole
    def _radii(s, y, n, neck):
        o = V3(0, y, lerp(0, -.10, smooth(4.6, 4.9, y))); R = []
        for i in range(n):
            a = 2 * math.pi * i / n; d = V3(math.cos(a), 0, math.sin(a)); lim = s.HOLE / max(abs(d[0]), .05) if y > 4.0 else 1.2; R.append(s._out(o, d, ("neck", "torso", "head") if neck else ("torso", "neck", "armL", "armR", "legL", "legR"), lim, lim if y > 4.0 else .3))
        return o, np.array(R)
    def ring(s, y, off=0.0, n=12, neck=False):
        """A section through the trunk at height y, widened by off. Point 0 = the figure's left, then the front."""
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
        up, o = V3(1, 1, 0) / math.sqrt(2), SH + ARM_DIR * d; D = [up * math.cos(a) + V3(0, 0, 1) * math.sin(a) for a in [2 * math.pi * i / n for i in range(n)]]; return [o + v * (s._out(o, v, ("armL", "handL", "torso", "neck"), .24 if d < .3 else .3, .17) + off) for v in D]
    def leg(s, y, off=0.0, n=8):
        """A section through the left leg at height y. Point 0 = outside, then the front."""
        a, b, c = J["legL"], J["shinL"], J["footL"]; o = lerp(b, a, (y - b[1]) / (a[1] - b[1])) if y > b[1] else lerp(c, b, (y - c[1]) / (b[1] - c[1])); o = V3(o[0], y, o[2]); P = [o + v * (s._out(o, v, ("legL", "footL", "torso"), .42, .2) + off) for v in [V3(math.cos(t), 0, math.sin(t)) for t in [2 * math.pi * i / n for i in range(n)]]]
        return [V3(max(.014, p[0]), p[1], p[2]) for p in P]
    def lift(s, m, least=.012, regs=None, only=None):
        """Last step of every garment: points closer to the skin than `least` (or under it) are pushed out. -> how many"""
        c = 0
        for i, p in enumerate(m.v):
            if only and not only(p): continue
            q, n, d, f = s.near(p, regs)
            if d < least: m.v[i] = q + n * least; c += 1
        return c
    # ---- the head as a map: t = angle round it (0 ahead, + = the figure's left), y = height from chin 0 to crown 1
    SC = V3(0, CHIN + .486, -.045)     # the middle of the skull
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
        Y = CHIN + y * .867; lo, hi = 0.0, math.pi * .91
        for _ in range(22): m = (lo + hi) / 2; lo, hi = (m, hi) if s.SC[1] + math.cos(m) * s.radius(t, m) > Y else (lo, m)
        return (lo + hi) / 2
    def on_head(s, t, y, d=0.0): return s.at_ph(t, s.ph_of(t, y), d)
    def where(s, p):
        """(t, ph, how far off the head) of any point."""
        v = np.array(p) - s.SC; r = np.linalg.norm(v); t, ph = math.atan2(v[0], v[2]), math.acos(max(-1, min(1, v[1] / max(r, 1e-9)))); return t, ph, r - s.radius(t, ph)
    # ---- shapes: a stretch per bone (exact for growing and shrinking) plus the rest on control points
    def _cp(s, n=560):
        ok = [i for i in range(len(s.V)) if not s.slot or s.slot[i] == "skin"]; X = s.V[ok].copy(); hd = X[:, 1] > 4.95; X[hd] *= 1.9; X[hd, 1] -= 4.95 * .9; pick = [int(np.argmax(X[:, 1]))]; d = np.linalg.norm(X - X[pick[0]], axis=1)
        for _ in range(n - 1): k = int(np.argmax(d)); pick.append(k); d = np.minimum(d, np.linalg.norm(X - X[k], axis=1))
        s.cp = np.array([ok[k] for k in pick]); s.CP = s.V[s.cp]
    def bind(s, P):
        P = np.asarray(P, float); I, Wt = [], []
        for a in range(0, len(P), 2000):
            D = np.linalg.norm(P[a:a + 2000, None] - s.CP[None], axis=2); o = np.argsort(D, axis=1)[:, :5]; d = np.take_along_axis(D, o, axis=1); w = np.maximum(1 - d[:, :4] / np.maximum(d[:, 4:5], 1e-6), 0) ** 2 + 1e-6; I.append(o[:, :4]); Wt.append(w / w.sum(axis=1, keepdims=True))
        w = np.vstack(Wt); q = np.round(w * 255).astype(int); q[:, 0] += 255 - q.sum(axis=1); return np.vstack(I), q
    def add_shape(s, name, V2, J2, H):
        """V2: the same points in the other shape; J2: its joints; H: four head points before and after, without what the face morphs do."""
        X = np.hstack([s.V, np.ones((len(s.V), 1))]); A = np.hstack([s.W[:, b:b + 1] * X for b in range(NB)]); D = V2 - s.V; lam = .02
        sol = np.linalg.solve(A.T @ A + lam * np.eye(A.shape[1]), A.T @ D); s.shapes[name] = dict(H=np.linalg.solve(np.hstack([H[0], np.ones((4, 1))]), H[1]), A=sol.reshape(NB, 4, 3), r=(D - A @ sol)[s.cp], j=np.array([J2[b] - J[b] for b in BONES]))
    def shaped(s, P, Wt, mix, head=None):
        """Where points P (weights Wt) lie for a mix of shapes, exactly as figure.js does it. head: name of a face shape."""
        P = np.asarray(P, float); Wt = np.asarray(Wt, float); X = np.hstack([P, np.ones((len(P), 1))]); I, w = s.bind(P); w = w / 255.; out = P.copy()
        for k, v in mix.items(): S = s.shapes[k]; out += v * (np.einsum("nb,nc,bcd->nd", Wt, X, S["A"]) + (S["r"][I] * w[..., None]).sum(axis=1))
        if head: out += (s.heads[head][I] * w[..., None]).sum(axis=1)
        return out
    def joints(s, mix): return {b: J[b] + sum(v * s.shapes[k]["j"][i] for k, v in mix.items()) for i, b in enumerate(BONES)}
    def as_mesh(s, zones=None):
        m = Mesh(); m.v = [p for p in s.V]; m.w = [w for w in s.W]; keep = [i for i, z in enumerate(s.zone) if zones is None or z in zones]; m.f = [s.F[i] for i in keep]; m.a = [("skin", 1.0, s.reg[i]) for i in keep]; return m

# ---------- the stand-in body ----------
HEAD_K = .867   # the head net is 1 high; a grown-up is 7 heads tall
def head_at(p): return V3(p[0] * HEAD_K, CHIN + p[1] * HEAD_K, -.015 + p[2] * HEAD_K)
def own():
    import body, head
    m = body.cage(None, torso=[2.90, 3.05, 3.25, 3.45, 3.62, 3.80, 4.05, 4.30, 4.52, 4.72], neck=[4.85, 4.92, 5.02, 5.16, 5.34], arms=[.04, .20, .46, .76, .98, 1.10, 1.22, 1.46, 1.76, 2.02], legs=[2.62, 2.26, 1.90, 1.74, 1.62, 1.48, 1.14, .74, .40, .27], off=0, slot="skin").subdiv(2)
    body.anatomy(m)
    m.add(body.hand(0)).add(body.barefoot(0)); hd = Mesh(); X = head.places({}); hd.v = [head_at(x) for x in X]; hd.w = [W(head=1)] * len(X); keep = [(f, a) for f, a, r in head.NET.faces]; hd.f = [f for f, a in keep]; hd.a = [(a, 1.0, "head") for f, a in keep]; n0 = len(m.v); m.add(hd)
    e = head.ear(0); e.v = [head_at(p - V3(0, CHIN, 0)) for p in e.v]; e.bone("head"); ear0 = len(m.v); m.add(e); m.orient(); slot = ["skin"] * len(m.v)
    for f, a in zip(m.f, m.a):
        for i in f: slot[i] = a[0]
    reg = [region(int(np.argmax(np.sum([m.w[i] for i in f], axis=0)))) for f in m.f]; reg = ["ear" if min(f) >= ear0 else "neck" if r == "head" and max(f) < n0 else r for f, r in zip(m.f, reg)]; b = Body(m.v, m.f, m.w, reg, slot); b.head0 = n0; ex, ey, ez = (head.BASE[k] for k in ("eye_x", "eye_y", "ball_z")); h = b.tree(("head",))[0].ray_cast(Vector(head_at((0, .492, 1.2))), Vector((0, 0, -1)))
    b.mark = {"eyeL": head_at((ex, ey, ez + head.BASE["ball"])), "bridge": np.array(h[0]), "earL": max((p for p in e.v if p[0] > 0), key=lambda p: p[1]) + V3(-.012, -.004, .0), "chin": head_at((0, 0, .29)), "crown": b.SC + V3(0, b.radius(0, 0), 0)}
    # simple stand-in shapes: smooth changes of width, depth and limb length
    def grow(k): # per height: (scale across, scale front to back, new height)
        w, d, h = table(k["w"]), table(k["d"]), table(k["h"]); sh, ar, al, hs, hy = k.get("sh", 1), k.get("ar", 1), k.get("al", 1), k.get("hs", 1), k.get("hy", 0)
        def f(p, w_=None):
            x, y, z = p; ax = abs(x); top = max(y, 0); inarm = 0 if w_ is None else sum(w_[BI[q + s]] for q in ("arm", "fore", "hand", "thumb", "indx", "indt", "fing", "tip") for s in "LR"); inhead = 0 if w_ is None else w_[BI["head"]] + w_[BI["tail"]]
            q = V3(x * float(w(y)[0]), float(h(y)[0]), z * float(d(y)[0])); s = 1 if x > 0 else -1; S0 = SH * V3(s, 1, 1); S1 = V3(SH[0] * s * sh, float(h(SH[1])[0]), SH[2]); r = p - S0; a = ARM_DIR * V3(s, 1, 1); t = np.dot(r, a); q2 = S1 + a * t * al + (r - a * t) * ar; q = lerp(q, q2, inarm); c0 = V3(0, CHIN, -.015); q3 = V3(0, float(h(CHIN)[0]) + hy, -.015) + (p - c0) * hs; return lerp(q, q3, inhead)
        return f
    L = lambda *r: [(y, v) for y, v in r]; same = [(0, 1), (6, 1)]; eq = [(0, 0), (6.2, 6.2)]
    K = {"fem": dict(w=L((0, .96), (2.2, 1.0), (3.05, 1.05), (3.62, .90), (4.3, .90), (4.72, .90), (4.95, .88), (6, 1)), d=L((0, .95), (3.0, 1.04), (3.62, .92), (4.25, 1.06), (4.7, .94), (6, 1)), h=[(0, 0), (6.2, 6.08)], sh=.91, ar=.88, al=.96, hs=.97),
         "masc": dict(w=L((0, 1.04), (3.05, .98), (3.62, 1.06), (4.3, 1.07), (4.72, 1.08), (4.95, 1.10), (6, 1)), d=L((0, 1.04), (3.0, .98), (3.62, 1.05), (4.3, 1.03), (6, 1)), h=[(0, 0), (6.2, 6.30)], sh=1.07, ar=1.09, al=1.03, hs=1.02),
         "kid": dict(w=L((0, .74), (3.05, .74), (3.7, .82), (4.5, .72), (5, .74), (6, 1)), d=L((0, .74), (3, .74), (3.7, .86), (4.5, .74), (6, 1)), h=[(0, 0), (3.04, 1.80), (4.61, 2.90), (5.2, 3.32), (6.2, 4.3)], sh=.72, ar=.74, al=.64, hs=.93),
         "elder": dict(w=L((0, .97), (3.0, 1.02), (3.7, 1.08), (4.5, .95), (6, 1)), d=L((0, .97), (3.4, 1.12), (3.9, 1.10), (4.5, 1.02), (6, 1)), h=[(0, 0), (3.0, 2.95), (6.2, 6.0)], sh=.95, ar=.95, al=.98, hs=1.0),
         "heavy": dict(w=L((0, 1.06), (1.2, 1.14), (2.6, 1.20), (3.5, 1.34), (4.1, 1.22), (4.6, 1.08), (5, 1.10), (6, 1)), d=L((0, 1.05), (1.2, 1.14), (2.6, 1.20), (3.5, 1.52), (4.1, 1.30), (4.6, 1.10), (6, 1)), h=eq, sh=1.07, ar=1.24, hs=1.01),
         "slim": dict(w=L((0, .95), (1.2, .90), (2.6, .86), (3.5, .90), (4.1, .92), (4.6, .97), (6, 1)), d=L((0, .95), (1.2, .90), (2.6, .87), (3.5, .84), (4.1, .90), (6, 1)), h=eq, sh=.98, ar=.88, hs=.99),
         "strong": dict(w=L((0, 1.02), (1.2, 1.08), (2.6, 1.08), (3.5, 1.02), (4.3, 1.12), (4.6, 1.10), (5, 1.12), (6, 1)), d=L((0, 1), (2.6, 1.08), (3.5, 1.02), (4.3, 1.14), (6, 1)), h=eq, sh=1.07, ar=1.18)}
    hid = np.arange(n0, n0 + len(X)); base = head.places({}); who = {"fem": "f", "masc": "m", "kid": "kid", "elder": "elder", "heavy": "heavy"}; T4 = np.array([[0, 5.3, 0], [.3, 5.3, 0], [0, 5.9, 0], [0, 5.3, .3]])
    for k in SHAPES: f = grow(K[k]); V1 = b.V.copy(); V1[hid] += (head.places(head.WHO[who[k]]) - base) * HEAD_K if k in who else 0; JW = {q: W(**{q if q != "root" else "hips": 1}) for q in BONES}; b.add_shape(k, np.array([f(p, w) for p, w in zip(V1, b.W)]), {q: f(J[q], JW[q]) if q != "root" else J[q] for q in BONES}, (T4, np.array([f(p, W(head=1)) for p in T4])))
    for k, P in head.FACE_SHAPES.items(): D = np.zeros((len(b.V), 3)); D[hid] = (head.places(P) - base) * HEAD_K; b.heads[k] = D[b.cp]
    return b

def load():
    """The body, from the cache if none of its sources changed."""
    src = b"".join(open(os.path.join(HERE, f), "rb").read() for f in ("core.py", "sdf.py", "base.py", "body.py", "head.py")); key = hashlib.md5(src).hexdigest()
    if os.path.exists(CACHE):
        k, b = pickle.load(open(CACHE, "rb"))
        if k == key: b._t, b._h = {}, {}; return b
    b = own(); t, b._t, b._h = b._t, {}, {}; os.makedirs(OUT, exist_ok=True); pickle.dump((key, b), open(CACHE, "wb")); return b
