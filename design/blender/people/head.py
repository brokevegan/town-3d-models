# Town people, part 3: the head. One fixed net of points (from the free base head, mh.py) with loops round the eyes and the mouth.
# Other faces, noses, eyes, mouths, ages and every expression are the same points somewhere else: a "set" of moves that the app adds up.
# "Head units": chin 0, crown 1, z forward, x the figure's left; base.head_at puts them on the body.
import math
import numpy as np
import mh
from core import V3, BI, CHIN, smooth, lerp
HEAD_K = .867; ZH = .161                       # one head unit in body units; how far forward the head's own zero lies
O = V3(0, CHIN, ZH); rad = math.radians; pi = math.pi

# ---------- the faces people can have (ids of js/cast2/parts.js): mixtures of single changes. "x/l-…" means both sides ----------
FACE_SHAPES = {
    "oval": {"head/head-oval": .55}, "round": {"head/head-round": .75, "cheek/l-cheek-volume-incr": .35}, "square": {"head/head-square": .75, "chin/chin-width-incr": .25}, "long": {"head/head-rectangular": .45, "head/head-scale-vert-incr": .30},
    "heart": {"head/head-invertedtriangular": .55, "cheek/l-cheek-bones-incr": .30, "chin/chin-width-decr": .30}, "soft": {"head/head-round": .35, "head/head-fat-incr": .30, "cheek/l-cheek-volume-incr": .20}, "wide": {"head/head-scale-horiz-incr": .55, "cheek/l-cheek-bones-incr": .25}, "thin": {"head/head-scale-horiz-decr": .45, "head/head-fat-decr": .50},
    "jowl": {"head/head-fat-incr": .75, "head/head-square": .25, "neck/neck-double-incr": .40}, "diamond": {"head/head-diamond": .70, "cheek/l-cheek-bones-incr": .45}, "pear": {"head/head-triangular": .60, "head/head-fat-incr": .25}, "chin": {"chin/chin-prominent-incr": .45, "chin/chin-width-incr": .45, "chin/chin-cleft-incr": .50, "chin/chin-height-incr": .25}}
NOSES = {
    "button": {}, "snub": {"nose/nose-point-up": .60, "nose/nose-curve-concave": .55}, "round": {"nose/nose-point-width-incr": .60, "nose/nose-volume-incr": .35}, "straight": {"nose/nose-greek-incr": .50, "nose/nose-scale-vert-incr": .20}, "long": {"nose/nose-scale-vert-incr": .60, "nose/nose-scale-depth-incr": .25}, "hook": {"nose/nose-hump-incr": .65, "nose/nose-point-down": .55},
    "broad": {"nose/nose-scale-horiz-incr": .50, "nose/nose-flaring-incr": .45}, "wide": {"nose/nose-width1-incr": .45, "nose/nose-width2-incr": .50, "nose/nose-width3-incr": .50}, "point": {"nose/nose-point-width-decr": .60, "nose/nose-scale-depth-incr": .40}, "small": {"nose/nose-scale-vert-decr": .40, "nose/nose-scale-horiz-decr": .35, "nose/nose-scale-depth-decr": .30},
    "bump": {"nose/nose-hump-incr": .60}, "bulb": {"nose/nose-point-width-incr": .85, "nose/nose-volume-incr": .50}}
EYES = {
    "round": {"eyes/l-eye-height2-incr": .55, "eyes/l-eye-height1-incr": .30}, "almond": {}, "big": {"eyes/l-eye-scale-incr": .55}, "droopy": {"eyes/l-eye-corner2-down": .65, "eyes/l-eye-eyefold-angle-down": .50}, "upturned": {"eyes/l-eye-corner2-up": .65}, "sleepy": {"eyes/l-eye-height2-decr": .45, "eyes/l-eye-eyefold-down": .45}, "narrow": {"eyes/l-eye-height2-decr": .60, "eyes/l-eye-height1-decr": .35, "eyes/l-eye-height3-decr": .35},
    "monolid": {"eyes/l-eye-epicanthus-in": .60, "eyes/l-eye-eyefold-down": .80, "eyes/l-eye-height2-decr": .30}, "hooded": {"eyes/l-eye-eyefold-down": .85, "eyes/l-eye-eyefold-convex": .40}, "lashes": {"eyes/l-eye-corner2-up": .25, "eyes/l-eye-height3-incr": .30}, "wide": {"eyes/l-eye-trans-out": .35, "eyes/l-eye-height2-incr": .35}, "twinkle": {"eyes/l-eye-bag-incr": .35, "eyes/l-eye-height2-decr": .25},
    "deep": {"eyes/l-eye-push1-in": .40, "eyes/l-eye-push2-in": .40, "eyebrows/eyebrows-trans-forward": .30}, "small": {"eyes/l-eye-scale-decr": .50}}
MOUTHS = {
    "soft": {"mouth/mouth-angles-up": .15}, "small": {"mouth/mouth-scale-horiz-decr": .50}, "wide": {"mouth/mouth-scale-horiz-incr": .50}, "full": {"mouth/mouth-lowerlip-volume-incr": .60, "mouth/mouth-upperlip-volume-incr": .60, "mouth/mouth-upperlip-height-incr": .30, "mouth/mouth-lowerlip-height-incr": .30}, "thin": {"mouth/mouth-lowerlip-volume-decr": .50, "mouth/mouth-upperlip-volume-decr": .50, "mouth/mouth-upperlip-height-decr": .40, "mouth/mouth-lowerlip-height-decr": .40},
    "smirk": {"mouth/mouth-angles-up": .30}, "grin": {"mouth/mouth-angles-up": .30, "mouth/mouth-scale-horiz-incr": .30, "mouth/mouth-dimples-in": .40}, "shy": {"mouth/mouth-scale-horiz-decr": .30, "mouth/mouth-angles-up": .20}, "gap": {"mouth/mouth-angles-up": .25}, "braces": {"mouth/mouth-angles-up": .20}, "bow": {"mouth/mouth-cupidsbow-incr": .70, "mouth/mouth-upperlip-volume-incr": .35, "mouth/mouth-scale-horiz-decr": .25}, "gruff": {"mouth/mouth-angles-down": .45, "mouth/mouth-laugh-lines-in": .40}}
E_ = "expression/units/caucasian/"
FACES = {
    "smile": {E_ + "mouth-corner-puller": .75, E_ + "eye-left-slit": .18, E_ + "eye-right-slit": .18, "cheek/l-cheek-volume-incr": .18}, "grin": {E_ + "mouth-corner-puller": .80, E_ + "mouth-parling": .60, E_ + "eye-left-slit": .30, E_ + "eye-right-slit": .30, "cheek/l-cheek-volume-incr": .25}, "laugh": {E_ + "mouth-corner-puller": .85, E_ + "mouth-open": .45, E_ + "mouth-parling": .40, E_ + "eye-left-slit": .40, E_ + "eye-right-slit": .40, "cheek/l-cheek-volume-incr": .30},
    "frown": {E_ + "mouth-depression": .70}, "aa": {E_ + "mouth-open": .42}, "oo": {E_ + "mouth-pursing": .70, E_ + "mouth-open": .12}, "ee": {E_ + "mouth-retraction": .50, E_ + "mouth-parling": .55}, "oh": {E_ + "mouth-open": .45, E_ + "mouth-pursing": .45}, "smirk": {E_ + "mouth-corner-puller": .80}, "press": {E_ + "mouth-compression": .70},
    "brow_up": {E_ + "eyebrows-left-up": .80, E_ + "eyebrows-right-up": .80}, "brow_down": {E_ + "eyebrows-left-down": .80, E_ + "eyebrows-right-down": .80}, "brow_sad": {E_ + "eyebrows-left-inner-up": .85, E_ + "eyebrows-right-inner-up": .85}, "brow_one": {E_ + "eyebrows-left-up": 1.0}, "blink_l": {E_ + "eye-left-closure": 1.0}, "blink_r": {E_ + "eye-right-closure": 1.0}}
WHO = ["fem", "masc", "kid", "elder", "heavy", "slim", "strong"]
GROUPS = (("face", FACE_SHAPES), ("nose", NOSES), ("eyes", EYES), ("mouth", MOUTHS), ("x", FACES))

# ---------- the net ----------
def hits(o, d, P, T, far=9.):
    """Nearest hit of rays o + t d with triangles T, plain numpy: -> t (far = none)."""
    A, B, C = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; e1, e2 = B - A, C - A; out = np.full(len(o), far)
    for i in range(len(o)):
        h = np.cross(d[i], e2); a = (e1 * h).sum(1); ok = np.abs(a) > 1e-9; f = np.where(ok, 1 / np.where(ok, a, 1), 0); s = o[i] - A; u = f * (s * h).sum(1); q = np.cross(s, e1); v = f * (q @ d[i]); t = f * (e2 * q).sum(1); g = ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 1e-4)
        if g.any(): out[i] = min(far, t[g].min())
    return out
tris = lambda F: np.array([(f[0], f[i], f[i + 1]) for f in F for i in range(1, len(f) - 1)])
BS, BA = 20, [0, 9, 17, 25, 29, 42, 58, 80]      # the eyeball: points round it, rings (degrees)
class Net:
    """n points: first those of the base head (s.src = their numbers there), then two eyeballs of our own."""
    def __init__(s):
        D = mh.data(); P, X = mh.people()["mean"]; G = D["groups"]; W = D["W"]; hw = W[:, BI["head"]] + W[:, BI["tail"]]; s.P = P
        body = [f for f in G["body"] if all(hw[i] > .5 for i in f)]; teeth = G["helper-upper-teeth"] + G["helper-lower-teeth"]; tongue = G["helper-tongue"]; use = sorted({i for f in body + teeth + tongue for i in f}); s.src = np.array(use); at = {j: i for i, j in enumerate(use)}; m = lambda F: [tuple(at[i] for i in f) for f in F]
        s.faces = [(f, "skin") for f in m(body)]; s.nskin = len(body); X0 = (P[s.src] - O) / HEAD_K; T = tris([f for f, _ in s.faces]); N = np.zeros_like(X0)
        for f, _ in s.faces: q = X0[list(f)]; n = np.cross(q[2] - q[0], q[-1] - q[1]); N[list(f)] += n
        s.N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); mouth = X0[[at[i] for i in sorted({i for f in teeth for i in f})]]; mid = mouth.mean(axis=0); s.teeth_mid = mid
        # inside of the mouth: points that no direction from outside reaches, joined to the ones behind the teeth
        near = np.where((np.abs(X0[:, 0]) < .20) & (X0[:, 1] > .02) & (X0[:, 1] < .34) & (X0[:, 2] > -.12) & (np.abs(N).sum(1) > 0))[0]; hid = np.ones(len(near), bool)
        for d in ((0, 0, 1), (.5, 0, .85), (-.5, 0, .85), (0, .5, .85), (0, -.5, .85), (0, -.9, .4), (.9, 0, .3), (-.9, 0, .3)):
            k = np.where(hid)[0]; hid[k[hits(X0[near[k]] + s.N[near[k]] * .002, np.tile(np.array(d) / np.linalg.norm(d), (len(k), 1)), X0, T) > 8]] = False
        hid = set(near[hid].tolist()); nb = {i: set() for i in hid}
        for f, _ in s.faces:
            for i in f:
                if i in hid: nb[i] |= {j for j in f if j in hid}
        seed = min((i for i in hid if abs(X0[i, 0]) < .02 and .1 < X0[i, 1] < .22), key=lambda i: abs(X0[i, 2] - .312)); todo, s.inner = [seed], {seed}
        while todo:
            for j in nb[todo.pop()] - s.inner: s.inner.add(j); todo.append(j)
        s.faces = [(f, "maw" if sum(i in s.inner for i in f) >= 2 else "skin") for f, _ in s.faces] + [(f, "teeth") for f in m(teeth)] + [(f, "maw") for f in m(tongue)]; s.tongue = {at[i] for f in tongue for i in f}; s.tth = [sorted({at[i] for f in G[k] for i in f}) for k in ("helper-upper-teeth", "helper-lower-teeth")]
        s.eye_src = [np.array(sorted({i for f in G[f"helper-{c}-eye"] for i in f})) for c in "lr"]; s.balls = []; base = len(use)
        for k in range(2):
            ids = [base] + [base + 1 + (r - 1) * BS + i for r in range(1, len(BA)) for i in range(BS)]; s.balls.append(ids); g = lambda r, i: ids[0] if r == 0 else ids[1 + (r - 1) * BS + i % BS]
            for i in range(BS): s.faces.append(((g(1, i), g(1, i + 1), g(0, 0)), "eye"))
            for r in range(2, len(BA)):
                for i in range(BS): s.faces.append(((g(r, i), g(r, i + 1), g(r - 1, i + 1), g(r - 1, i)), "eye"))
            base += len(ids)
        s.n = base; s.X0 = s.with_balls(P); s.rim = sorted({i for f in body for i in f if hw[i] < .62})
        s._features()
    def ball(s, k, P):
        """Our eyeball where the base's eye helper is, for people points P (body units) -> head units."""
        E = P[s.eye_src[k]]; c = (E.max(axis=0) + E.min(axis=0)) / 2; r = np.ptp(E, axis=0).mean() / 2 / HEAD_K; c = (c - O) / HEAD_K; o = []
        for q, a in enumerate(BA):
            for i in range(BS if q else 1): t = 2 * pi * i / BS; b = 1 + .050 * (1 - smooth(9, 29, a)); o.append(c + V3(math.sin(rad(a)) * math.cos(t), math.sin(rad(a)) * math.sin(t), math.cos(rad(a))) * r * b)
        return np.array(o)
    def with_balls(s, P): return np.vstack([(P[s.src] - O) / HEAD_K, s.ball(0, P), s.ball(1, P)])
    def moves(s, tweak):
        """What a mixture of changes does to every point (head units)."""
        D = mh.delta(tweak); k = mh.BU * mh.HU / HEAD_K; X = D[s.src] * k; e = [np.tile(D[i].mean(axis=0) * k, (len(s.balls[0]), 1)) for i in s.eye_src]
        for q in range(2):   # a larger or smaller eye
            i = s.eye_src[q]; P = mh.data()["V"][i]; c = P.mean(axis=0); g = ((P + D[i] - (P + D[i]).mean(axis=0)) * (P - c)).sum() / ((P - c) ** 2).sum() - 1; B = s.X0[s.balls[q]]; e[q] += (B - B.mean(axis=0)) * g * [1, 1, 1]
        return np.vstack([X, *e])
    def _features(s):
        """Where eyes, lips, nose lie on this head, as lines of points: the painter needs them."""
        X = s.X0; vis = np.array(sorted({i for f, sl in s.faces if sl == "skin" for i in f if i not in s.inner})); s.lids, s.eye_c = [], []; T = tris([f for f, sl in s.faces[:s.nskin]])
        for k in range(2):   # the edge of the lids: going outwards from the middle of the eye, where skin first covers the ball
            front = X[s.balls[k][0]]; r = (X[s.balls[k]][:, 0].max() - X[s.balls[k]][:, 0].min()) / 2; c = front - [0, 0, r]; s.eye_c.append(c); sg = 1 if c[0] > 0 else -1; near = T[(np.abs(X[T] - c).max(axis=2) < .16).all(axis=1)]; L = []; n, m = 28, 34
            for i in range(n):
                a = pi - 2 * pi * i / n; R = np.linspace(.004, .100, m); o = np.column_stack([c[0] + np.cos(a) * sg * R, c[1] + np.sin(a) * R, np.full(m, 1.0)]); z = 1.0 - hits(o, np.tile([0, 0, -1.], (m, 1)), X, near); ball = c[2] + np.sqrt(np.maximum(0, r * r - R * R)); j = np.where((z > ball - .001) & (z > -5))[0]; j = j[0] if len(j) else m - 1; L.append((o[j][0], o[j][1], z[j] if z[j] > -5 else ball[j]))
            L = np.array(L); L = (np.roll(L, 1, 0) + 2 * L + np.roll(L, -1, 0)) / 4; s.lids.append(L)
        mo = s.moves({E_ + "mouth-open": 1.0}); lipf = {k for k in (i for i in vis) if True}; import json, gzip
        F = mh.data()["groups"]; allf = []; [allf.append(f) for f in F["body"]]; lip = {int(i) for i in json.load(gzip.open(mh.at("uv_layers", "lips_solid.json.gz")))}; at = {j: i for i, j in enumerate(s.src)}; s.lipv = sorted({at[i] for k in lip if k < len(allf) for i in allf[k] if i in at}); lv = np.array([i for i in s.lipv if i not in s.inner]); low = mo[lv, 1] < mo[lv, 1].min() * .45; U, Lw = X[lv[~low]], X[lv[low]]
        w = np.abs(X[lv, 0]).max() * .985; n = 28; ed, li = [], []
        def at_x(P, x, f, r=.016): k = np.abs(P[:, 0] - x) < r; return f(P[k, 1]) if k.any() else None
        ymid = np.median(X[lv, 1])
        for i in range(n):
            t = i if i < n // 2 else n - i; x = -math.cos(pi * t / (n // 2)) * w; top = i < n // 2; a = at_x(U, x, np.max); b = at_x(Lw, x, np.min); c1 = at_x(U, x, np.min); c2 = at_x(Lw, x, np.max); m_ = np.mean([v for v in (c1, c2) if v is not None]) if (c1 is not None or c2 is not None) else ymid; e = (a if top else b); ed.append((x, m_ if e is None or abs(x) > w * .985 else e)); li.append((x, m_))
        s.lip_edge, s.lip_line = np.array(ed), np.array(li); s.mouth_y = float(np.mean(li, axis=0)[1]); nose = X[vis][np.abs(X[vis][:, 0]) < .02]; tip = nose[np.argmax(nose[:, 2])]; s.tip = tip
        base_ = nose[(nose[:, 1] < tip[1] - .01) & (nose[:, 1] > s.mouth_y + .04)]; s.nose_base = float(base_[np.argmin(np.abs(base_[:, 2] - (tip[2] - .10))), 1]) if len(base_) else float(tip[1] - .04)
        ri = nose[(nose[:, 1] > s.eye_c[0][1] + .02) & (nose[:, 1] < s.eye_c[0][1] + .2)]; s.brow_y = float(ri[np.argmax(ri[:, 2]), 1]) if len(ri) else s.eye_c[0][1] + .09
        z = lambda y: np.interp(y, [v for v, _ in sorted((v[1], v[2]) for v in nose)], [v for _, v in sorted((v[1], v[2]) for v in nose)]); s.zfront = z
NET = Net(); X0 = NET.X0
def points(sets=()):
    """The net for a list of (group:id, weight)."""
    X = X0.copy(); G = dict(GROUPS)
    for name, w in sets: g, k = name.split(":"); X = X + w * NET.moves(G[g][k])
    return X

# ---------- the face picture: ±90 degrees round and heights -.08 … .90 fill its upper 80 %; below lie the eye, teeth and plain colours ----------
PIC_Y, PIC_H = (-.08, .90), .80
def canon(p):
    """Angle and height of a skin point, stretched so that every feature lies where the painter expects it: mouth .205, nose .30, eyes .488 at 30.7 degrees, brows .58."""
    a = math.degrees(math.atan2(p[0], p[2] + .035)); e = NET.eye_c[0]; ea = math.degrees(math.atan2(e[0], X0[NET.balls[0][0]][2] + .035)); y = float(np.interp(p[1], [-.3, 0, NET.mouth_y, NET.nose_base, e[1], NET.brow_y, 1.1], [-.3, 0, .205, .300, .488, .580, 1.1])); return math.copysign(float(np.interp(abs(a), [0, ea, 90, 180], [0, 30.7, 90, 180])), a), y
def pic(p): a, y = canon(p); return (.5 + max(-1, min(1, a / 90)) * .5, min(.794, (1 - (y - PIC_Y[0]) / (PIC_Y[1] - PIC_Y[0])) * PIC_H))
def net_uv():
    U = np.array([pic(p) for p in X0]); maw = {i for f, s in NET.faces if s == "maw" for i in f if i in NET.inner or i in NET.tongue}
    for i in maw: U[i] = (.40, .90)
    for g in NET.tth: Y = X0[g]; lo, hi = Y.min(axis=0), Y.max(axis=0); U[g] = np.column_stack([.23 + .10 * (Y[:, 0] - lo[0]) / (hi[0] - lo[0]), .83 + .14 * (hi[1] - Y[:, 1]) / (hi[1] - lo[1])])
    for ids in NET.balls:
        k = 0
        for q, a in enumerate(BA):
            r = .62 * a / 29 if a < 29 else .62 + .38 * (a - 29) / 51
            for i in range(BS if q else 1): t = 2 * pi * i / BS; U[ids[k]] = (.10 + math.cos(t) * r * .092, .90 - math.sin(t) * r * .092); k += 1
    return U
def lines():
    """Eyelid edges (from the inner corner over the top), lip border and mouth line as places on the picture."""
    z = lambda x, y: NET.zfront(y) - .9 * x * x; L = [[pic(p) for p in l] for l in NET.lids]; return dict(lids=L, lip=[pic((x, y, z(x, y))) for x, y in NET.lip_edge], line=[pic((x, y, z(x, y))) for x, y in NET.lip_line])
def surface():
    """Per point: roughness and shade (0..1): wet lips, dark mouth."""
    ro, sh = np.full(NET.n, .47), np.ones(NET.n); lip = set(NET.lipv)
    for i in lip: ro[i] = .33
    for i in NET.inner | NET.tongue: ro[i], sh[i] = .45, .42
    for g in NET.tth: ro[g] = .22; sh[g] = .82
    for b in NET.balls: ro[b] = .055
    return ro, sh
def far_faces(): return [f for f, s in NET.faces[:NET.nskin] if s == "skin"]
