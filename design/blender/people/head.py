# Town people, part 3: the head. One fixed net of points (from the free base head, mh.py) with loops round the eyes and the mouth.
# Other faces, noses, eyes, mouths, ages and every expression are the same points somewhere else: a "set" of moves that the app adds up.
# "Head units": chin 0, crown 1, z forward, x the figure's left; base.head_at puts them on the body.
import math
import numpy as np
import mh
from core import V3, BI, CHIN, smooth, lerp, table
HEAD_K = .867; ZH = .161                       # one head unit in body units; how far forward the head's own zero lies
O = V3(0, CHIN, ZH); rad = math.radians; pi = math.pi

# ---------- the faces people can have (ids of js/cast2/parts.js): mixtures of single changes. "x/l-…" means both sides ----------
FACE_SHAPES = {
    "oval": {"head/head-oval": .55}, "round": {"head/head-round": .75, "cheek/l-cheek-volume-incr": .65}, "square": {"head/head-square": .75, "chin/chin-width-incr": .25}, "long": {"head/head-rectangular": .45, "head/head-scale-vert-incr": .30},
    "heart": {"head/head-invertedtriangular": .55, "cheek/l-cheek-bones-incr": .30, "chin/chin-width-decr": .30}, "soft": {"head/head-round": .35, "head/head-fat-incr": .30, "cheek/l-cheek-volume-incr": .20}, "wide": {"head/head-scale-horiz-incr": .55, "cheek/l-cheek-bones-incr": .25}, "thin": {"head/head-scale-horiz-decr": .45, "head/head-fat-decr": .50},
    "jowl": {"head/head-fat-incr": .75, "head/head-square": .25, "neck/neck-double-incr": .40}, "diamond": {"head/head-diamond": .70, "cheek/l-cheek-bones-incr": .45}, "pear": {"head/head-triangular": .60, "head/head-fat-incr": .25}, "chin": {"chin/chin-prominent-incr": .45, "chin/chin-width-incr": .45, "chin/chin-cleft-incr": .50, "chin/chin-height-incr": .25}}
NOSES = {
    "button": {}, "snub": {"nose/nose-point-up": .60, "nose/nose-curve-concave": .55}, "round": {"nose/nose-point-width-incr": .60, "nose/nose-volume-incr": .35}, "straight": {"nose/nose-greek-incr": .50, "nose/nose-scale-vert-incr": .20}, "long": {"nose/nose-scale-vert-incr": .60, "nose/nose-scale-depth-incr": .25}, "hook": {"nose/nose-hump-incr": .65, "nose/nose-point-down": .55},
    "broad": {"nose/nose-scale-horiz-incr": .50, "nose/nose-flaring-incr": .45}, "wide": {"nose/nose-width1-incr": .45, "nose/nose-width2-incr": .50, "nose/nose-width3-incr": .50}, "point": {"nose/nose-point-width-decr": .60, "nose/nose-scale-depth-incr": .40}, "small": {"nose/nose-scale-vert-decr": .40, "nose/nose-scale-horiz-decr": .35, "nose/nose-scale-depth-decr": .30},
    "bump": {"nose/nose-hump-incr": .60}, "bulb": {"nose/nose-point-width-incr": .85, "nose/nose-volume-incr": .50}}
EYES = {
    "round": {"eyes/l-eye-height2-incr": .28, "eyes/l-eye-height1-incr": .20, "eyes/l-eye-scale-incr": .10}, "almond": {}, "big": {"eyes/l-eye-scale-incr": .55}, "droopy": {"eyes/l-eye-corner2-down": .65, "eyes/l-eye-eyefold-angle-down": .50}, "upturned": {"eyes/l-eye-corner2-up": .65}, "sleepy": {"eyes/l-eye-height2-decr": .30, "eyes/l-eye-eyefold-down": .45}, "narrow": {"eyes/l-eye-height2-decr": .38, "eyes/l-eye-height1-decr": .25, "eyes/l-eye-height3-decr": .25},
    "monolid": {"eyes/l-eye-epicanthus-in": .60, "eyes/l-eye-eyefold-down": .60, "eyes/l-eye-height2-decr": .08}, "hooded": {"eyes/l-eye-eyefold-down": .85, "eyes/l-eye-eyefold-convex": .40}, "lashes": {"eyes/l-eye-corner2-up": .25, "eyes/l-eye-height3-incr": .30}, "wide": {"eyes/l-eye-trans-out": .35, "eyes/l-eye-height2-incr": .15, "eyes/l-eye-scale-incr": .12}, "twinkle": {"eyes/l-eye-bag-incr": .35, "eyes/l-eye-height2-decr": .25},
    "deep": {"eyes/l-eye-push1-in": .25, "eyes/l-eye-push2-in": .25, "eyebrows/eyebrows-trans-forward": .15}, "small": {"eyes/l-eye-scale-decr": .50}}
MOUTHS = {
    "soft": {"smile": .10}, "small": {"mouth/mouth-scale-horiz-decr": .50}, "wide": {"mouth/mouth-scale-horiz-incr": .50}, "full": {"mouth/mouth-lowerlip-volume-incr": .16, "mouth/mouth-upperlip-volume-incr": .14, "mouth/mouth-upperlip-height-incr": .14, "mouth/mouth-lowerlip-height-incr": .10}, "thin": {"mouth/mouth-lowerlip-volume-decr": .50, "mouth/mouth-upperlip-volume-decr": .50, "mouth/mouth-upperlip-height-decr": .40, "mouth/mouth-lowerlip-height-decr": .40},
    "smirk": {"smirk": .35}, "grin": {"smile": .28, "mouth/mouth-scale-horiz-incr": .30, "mouth/mouth-dimples-in": .40}, "shy": {"mouth/mouth-scale-horiz-decr": .30, "smile": .12}, "gap": {"smile": .20}, "braces": {"smile": .18}, "bow": {"mouth/mouth-cupidsbow-incr": .70, "mouth/mouth-upperlip-volume-incr": .35, "mouth/mouth-scale-horiz-decr": .25}, "gruff": {"mouth/mouth-angles-down": .45, "mouth/mouth-laugh-lines-in": .40}}
E_ = "expression/units/caucasian/"
FACES = {     # smile, grin, joy, smirk and lop are shaped by hand further down (Smile); the rest are units of the base head
    "frown": {E_ + "mouth-depression": .70}, "aa": {E_ + "mouth-open": .42}, "oo": {E_ + "mouth-pursing": .70, E_ + "mouth-open": .12}, "ee": {E_ + "mouth-retraction": .50, E_ + "mouth-parling": .55}, "oh": {E_ + "mouth-open": .45, E_ + "mouth-pursing": .45}, "press": {E_ + "mouth-compression": .70},
    "brow_up": {E_ + "eyebrows-left-up": .80, E_ + "eyebrows-right-up": .80}, "brow_down": {E_ + "eyebrows-left-down": .80, E_ + "eyebrows-right-down": .80}, "brow_sad": {E_ + "eyebrows-left-inner-up": .85, E_ + "eyebrows-right-inner-up": .85}, "brow_one": {E_ + "eyebrows-left-up": 1.0}, "blink_l": {E_ + "eye-left-closure": 1.0}, "blink_r": {E_ + "eye-right-closure": 1.0},
    "smile": {"own": 1}, "grin": {"own": 1}, "joy": {"own": 1}, "joy_fem": {"own": 1}, "joy_masc": {"own": 1}, "joy_kid": {"own": 1}, "joy_elder": {"own": 1}, "smirk": {"own": 1}, "lop": {"own": 1}}
EARS = {"small": {"ears/l-ear-scale-decr": .55}, "big": {"ears/l-ear-scale-incr": .60, "ears/l-ear-wing-incr": .40}, "long": {"ears/l-ear-scale-vert-incr": .60, "ears/l-ear-lobe-incr": .50}}
WHO = ["fem", "masc", "kid", "elder", "heavy", "slim", "strong"]
GROUPS = (("face", FACE_SHAPES), ("nose", NOSES), ("eyes", EYES), ("mouth", MOUTHS), ("ears", EARS), ("x", FACES))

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
EYE_K, EYE_OUT = 1.15, .012      # our people have eyes 15 % larger than life and a little further apart
def lid_edges(L):
    """(edge of the upper lid, of the lower lid, middle, half width) as functions of the place across one eye; L: the line round it."""
    n = len(L) // 2; o = lambda A: A[np.argsort(A[:, 0])]; up, lo = o(L[:n + 1]), o(np.vstack([L[n:], L[:1]])); return (lambda x: np.interp(x, up[:, 0], up[:, 1])), (lambda x: np.interp(x, lo[:, 0], lo[:, 1])), (up[0, 0] + up[-1, 0]) / 2, (up[-1, 0] - up[0, 0]) / 2
class Net:
    """n points: first those of the base (s.src = their numbers there), then two eyeballs of our own.
    faces: (points, slot); slot "ghost" = one more row down the neck, never drawn, only there so that the light runs on over the seam."""
    def __init__(s):
        D = mh.data(); P, X = mh.people()["mean"]; G = D["groups"]; W = D["W"]; hw = W[:, BI["head"]] + W[:, BI["tail"]]; s.P = P; grp = lambda *k: [f for q in k for f in G[q]]
        body = [f for f in G["body"] if all(hw[i] > .5 for i in f)]; on = {i for f in body for i in f}; ghost = [f for f in G["body"] if any(i in on for i in f) and not all(hw[i] > .5 for i in f)]
        low_ = {i for f in G["helper-lower-teeth"] for i in f}; teeth, tongue, lash = grp("helper-upper-teeth", "helper-lower-teeth"), grp("helper-tongue"), grp("helper-l-eyelashes-2", "helper-r-eyelashes-2"); use = sorted({i for f in body + ghost + teeth + tongue + lash for i in f}); s.src = np.array(use); at = {j: i for i, j in enumerate(use)}; m = lambda F: [tuple(at[i] for i in f) for f in F]
        s.faces = [(f, "skin") for f in m(body)]; s.nskin = len(body); s.neck = 1 - hw[s.src]; X0 = (P[s.src] - O) / HEAD_K; T = tris([f for f, _ in s.faces]); N = np.zeros_like(X0)
        for f, _ in s.faces: q = X0[list(f)]; n = np.cross(q[2] - q[0], q[-1] - q[1]); N[list(f)] += n
        s.N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); s.nb = {}
        for f, _ in s.faces:
            for i in range(len(f)): s.nb.setdefault(f[i], set()).add(f[i - 1]); s.nb.setdefault(f[i - 1], set()).add(f[i])
        e = mh.delta({"ears/l-ear-scale-incr": 1.0})[s.src]; s.ears = {i for i in np.where(np.abs(e).max(axis=1) > .004)[0].tolist() if i in s.nb}; s.rim = sorted({at[i] for f in ghost for i in f if i in on})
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
        s.faces = [(f, "maw" if sum(i in s.inner for i in f) >= 2 else "skin") for f, _ in s.faces] + [(f, "teeth") for f in m([f for f in teeth if f[0] not in low_])] + [(f, "maw") for f in m(tongue)] + [(f, "lash") for f in m(lash)] + [(f, "ghost") for f in m(ghost)]; s.tongue = {at[i] for f in tongue for i in f}; s.tth = [sorted({at[i] for f in G[k] for i in f}) for k in ("helper-upper-teeth", "helper-lower-teeth")]; s.lash = sorted({at[i] for f in lash for i in f})
        s.eye_src = [np.array(sorted({i for f in G[f"helper-{c}-eye"] for i in f})) for c in "lr"]; s.balls = []; base = len(use)
        for k in range(2):
            ids = [base] + [base + 1 + (r - 1) * BS + i for r in range(1, len(BA)) for i in range(BS)]; s.balls.append(ids); g = lambda r, i: ids[0] if r == 0 else ids[1 + (r - 1) * BS + i % BS]
            for i in range(BS): s.faces.append(((g(1, i), g(1, i + 1), g(0, 0)), "eye"))
            for r in range(2, len(BA)):
                for i in range(BS): s.faces.append(((g(r, i), g(r, i + 1), g(r - 1, i + 1), g(r - 1, i)), "eye"))
            base += len(ids)
        s.n = base; s.neck = np.append(s.neck, np.zeros(base - len(s.neck))); s.own = 0; s.X0 = s.with_balls(P); s.balls_plain(); s._features(); D_ = s._lips(); Xb = s.X0; s.X0 = s.X0 + D_; keep = s.lip_line, s.lip_edge, s.mouth_y; D_ += s._style(); s.own = D_[:len(s.src)]; s.X0 = s.with_balls(P); s._features(); s.lip_line, s.lip_edge, s.mouth_y = s._moved(keep, D_, Xb)
        L = s.lid_up(); c0, _ = s.cover(np.zeros_like(s.X0)); c1, _ = s.cover(L * .01); s.own = s.own + (L * .01 * (c0 - 9) / (c0 - c1))[:len(s.src)]; keep = s.lip_line, s.lip_edge, s.mouth_y; s.X0 = s.with_balls(P); s._features(); s.lip_line, s.lip_edge, s.mouth_y = keep
    def balls_plain(s):
        """For the first look at the lids: the eyeballs at their natural size and place."""
        for k in range(2): b = s.balls[k]; B = s.X0[b]; r = np.ptp(B[:, 0]) / 2; c = V3(B[0][0], B[0][1], B[-BS:, 2].mean() - r * math.cos(rad(BA[-1]))); c0 = c - [math.copysign(EYE_OUT, c[0]), 0, -r / EYE_K * (EYE_K - 1) * .55]; s.X0[b] = c0 + (B - c) / EYE_K
    def _moved(s, keep, D, Xb):
        """The lines of the lips after a move of the net."""
        o = []; k = np.array(s.lipv)
        for L in keep[:2]: d = np.linalg.norm(L[:, None, :2] - Xb[k][None, :, :2], axis=2); i = np.argsort(d, axis=1)[:, :3]; w = 1 / (np.take_along_axis(d, i, 1) + .001); w /= w.sum(1, keepdims=True); o.append(L + (D[k][i] * w[..., None]).sum(1))
        return (*o, keep[2])
    def _style(s):
        """Our own proportions: larger eyes set a little wider, a small plain nose, flat small lips, full clean cheeks."""
        X = s.X0; D = np.zeros_like(X); x, y, z = X.T; sk = np.zeros(s.n, bool); sk[list(s.nb)] = True; sk[s.lash] = True
        for k in range(2):
            c = s.eye_c[k]; r = np.ptp(X[s.balls[k]][:, 0]) / 2; q = X - c; d = np.linalg.norm(q * [1, 1, .8], axis=1); w = np.clip((.168 - d) / .072, 0, 1); w = (w * w * (3 - 2 * w))[:, None] * sk[:, None] * (z > c[2] - .10)[:, None]; D += w * (q * (EYE_K - 1) + [math.copysign(EYE_OUT, c[0]), 0, -r * (EYE_K - 1) * .55])
        lip = np.zeros(s.n); lip[s.lipv] = 1; lip[sorted(s.inner)] = 1; hard = lip > 0; nb = [np.array(sorted(s.nb[i])) if i in s.nb else np.array([i]) for i in range(s.n)]
        for _ in range(6): lip = np.maximum(lip * .5 + np.array([lip[j].mean() for j in nb]) * .5, hard * .8)
        k = [i for i in s.nb if .02 < y[i] < .30 and abs(x[i]) < .25 and z[i] > .12 and lip[i] < .05]; f = lambda x, y: np.column_stack([np.ones(len(x)), x * x, x ** 4, y, y * y, x * x * y]); a = np.linalg.lstsq(f(x[k], y[k]), z[k], rcond=None)[0]; g = f(np.clip(x, -.25, .25), np.clip(y, 0, .32)) @ a; h = y - s.mouth_y
        D[:, 2] -= lip * np.maximum(0, z - g - .003) * .80; D[:, 0] -= x * .10 * lip * (np.abs(x) < .2); D[:, 1] -= h * .14 * lip      # lips
        fr = np.clip((z - .16) / .10, 0, 1) * (sk | (lip > .3)); D[:, 2] -= .011 * np.exp(-(x / .115) ** 2 - ((y - .160) / .062) ** 2) * fr; D[:, 2] += .013 * np.exp(-(x / .085) ** 2 - ((y - .045) / .050) ** 2) * fr      # no muzzle: the mouth goes back, the chin a little forward
        Y = X + D; m = np.exp(-((np.abs(x) - .035) / .035) ** 2 - ((y - .250) / .022) ** 2) * (z > .26) * (lip < .3) * sk
        for _ in range(6): A = np.array([Y[j].mean(axis=0) for j in nb]); Y += (A - Y) * (m * .5)[:, None]      # softer nostrils
        for k in range(2):      # short lashes: the same line from the front, but no thick wedge from the side
            c = s.eye_c[k]; g = np.array([i for i in s.lash if (x[i] > 0) == (c[0] > 0)]); r = np.ptp(X[s.balls[k]][:, 0]) / 2; q = Y[g] - c; e = np.hypot(q[:, 0], q[:, 2]) / r; u = Y[g, 0]; root = np.array([Y[g[(np.abs(u - v) < .014)], 2].min() for v in u]); root = np.array([np.sort(root[np.argsort(np.abs(u - v))[:9]]).mean() for v in u]); Y[g, 2] = np.minimum(Y[g, 2], root + (Y[g, 2] - root) * .36)
        return Y - X
    def lid_up(s):
        """Lifts the edge of both upper lids by 1, with a soft end below the brow."""
        X = s.X0; D = np.zeros_like(X); sk = np.array(sorted(s.nb))
        for k in range(2): U, L, m, hw = lid_edges(s.lids[k]); c = s.eye_c[k]; i = sk[(np.abs(X[sk, 0] - m) < hw * 1.2) & (X[sk, 2] > c[2] - .02) & (X[sk, 1] > (U(X[sk, 0]) + L(X[sk, 0])) / 2) & (X[sk, 1] < U(X[sk, 0]) + .10)]; q = (X[i, 0] - m) / hw; d = X[i, 1] - U(X[i, 0]); D[i, 1] = np.sqrt(np.clip(1.08 - q * q, 0, 1)) * np.where(d < 0, 1, np.exp(-(d / .040) ** 2)); D[i, 2] = -.45 * D[i, 1]
        return D
    def cover(s, D):
        """How much of the iris the lids hide after a move D: percent of its height, (above, below)."""
        b = s.balls[0]; B = s.X0[b] + D[b]; r = np.ptp(B[:, 1]) / 2; c = (B[:, 1].max() + B[:, 1].min()) / 2; ir = r * math.sin(rad(29)); up = s.lids[0][7][1] + D[s.top_lid].mean(axis=0)[1]; lo = s.lids[0][21][1] + D[s.bot_lid].mean(axis=0)[1]; return (c + ir - up) / (2 * ir) * 100, (lo - c + ir) / (2 * ir) * 100
    def set_lid(s, D, want):
        """The same move, but with the upper lid hiding `want` percent of the iris."""
        L = s.lid_up() * .01; a, b = s.cover(D)[0], s.cover(D + L)[0]; return D + L * ((a - want) / (a - b))
    def _lips(s):
        """What we change on everybody's mouth: closed lips that touch, and soft corners without a bulge."""
        X = s.X0; D = np.zeros_like(X); y, w = s.mouth_y, np.abs(s.lip_edge[:, 0]).max(); on = np.zeros(s.n); on[s.lipv] = 1; on[sorted(s.inner)] = 1; h = X[:, 1] - y; u = np.abs(X[:, 0]) / w; g = max(0, float(s.lip_line[7, 1] - s.lip_line[21, 1])) / 2 + .0008
        D[:, 1] = -np.sign(h) * np.minimum(np.abs(h), g) * np.exp(-(np.maximum(0, np.abs(h) - g) / .022) ** 2) * on * np.clip((1.05 - u) / .35, 0, 1); c = [i for i in s.nb if i not in s.inner and .74 < u[i] < 1.30 and abs(h[i]) < .034 and X[i, 2] > .2]; Q = X + D
        for _ in range(5): A = np.array([Q[sorted(j for j in s.nb[i] if j not in s.inner)].mean(axis=0) for i in c]); k = np.exp(-((u[c] - 1) / .20) ** 2 - (h[c] / .022) ** 2)[:, None] * .55; Q[c] += (A - Q[c]) * k
        return Q - X
    def ball(s, k, P):
        """Our eyeball where the base's eye helper is, for people points P (body units) -> head units."""
        E = P[s.eye_src[k]]; c = (E.max(axis=0) + E.min(axis=0)) / 2; r = np.ptp(E, axis=0).mean() / 2 / HEAD_K; c = (c - O) / HEAD_K; o = []; c2 = c + V3(math.copysign(EYE_OUT, c[0]), 0, -r * (EYE_K - 1) * .55)
        for q, a in enumerate(BA):
            for i in range(BS if q else 1): t = 2 * pi * i / BS; b = 1 + .050 * (1 - smooth(9, 29, a)); o.append(c2 + V3(math.sin(rad(a)) * math.cos(t), math.sin(rad(a)) * math.sin(t), math.cos(rad(a))) * r * EYE_K * b)
        return np.array(o)
    def with_balls(s, P):
        X = (P[s.src] - O) / HEAD_K + s.own; t = s.tth[0] + s.tth[1]; c = X[t].mean(axis=0); X[t] = c + (X[t] - c) * [.84, .94, .92]; z = X[t, 2].max(); X[t, 2] = z - (z - X[t, 2]) * .62 - .064; X[s.tth[0]] -= [0, .024, 0]; X[s.tth[0], 1] += .016 * np.clip(np.abs(X[s.tth[0], 0]) / .115, 0, 1) ** 2; X[s.tth[1]] -= [0, .012, .004]; return np.vstack([X, s.ball(0, P), s.ball(1, P)])
    def moves(s, tweak):
        """What a mixture of changes does to every point (head units)."""
        own = {k: w for k, w in tweak.items() if k in ("smile", "smirk")}
        if own: M = s.moves({k: w for k, w in tweak.items() if k not in own}); return M + sum(w * FACE.make(k) for k, w in own.items())
        D = mh.delta(tweak); k = mh.BU * mh.HU / HEAD_K; X = D[s.src] * k; e = [np.tile(D[i].mean(axis=0) * k, (len(s.balls[0]), 1)) for i in s.eye_src]
        for q in range(2):   # a larger or smaller eye
            i = s.eye_src[q]; P = mh.data()["V"][i]; c = P.mean(axis=0); g = ((P + D[i] - (P + D[i]).mean(axis=0)) * (P - c)).sum() / ((P - c) ** 2).sum() - 1; B = s.X0[s.balls[q]]; e[q] += (B - B.mean(axis=0)) * g * [1, 1, 1]
        return np.vstack([X, *e])
    def person(s, name):
        """One of the people of mh.py: the turn-and-stretch of the whole head H (4x3: x, y, z, 1 -> body units), and what its points do beyond that."""
        X = s.with_balls(mh.people()[name][0]); k = [i for i in s.nb if i not in s.inner and i not in s.ears and X0[i, 1] > .30]; A = np.hstack([O + X0[k] * HEAD_K, np.ones((len(k), 1))]); H = np.linalg.lstsq(A, O + X[k] * HEAD_K, rcond=None)[0]; B = np.vstack([H.T, [0, 0, 0, 1]]); R = np.hstack([O + X * HEAD_K, np.ones((len(X), 1))]) @ np.linalg.inv(B).T; return H, (R[:, :3] - O) / HEAD_K - X0
    def flat_ears(s):
        """Ears pressed against the head, for hair and hats that cover them."""
        D_ = np.zeros_like(s.X0); E = np.array(sorted(s.ears)); ed = [i for i in E if any(j not in s.ears for j in s.nb[i])]; A = np.abs(X0[ed])
        for i in E: w = 1 / (np.linalg.norm(A[:, 1:] - np.abs(X0[i, 1:]), axis=1) + .004) ** 3; r = (A[:, 0] * w).sum() / w.sum(); d = abs(X0[i, 0]) - r; k = min(1, max(0, (d - .010) / .025)); D_[i, 0] = -np.sign(X0[i, 0]) * (d + .006) * k * k * (3 - 2 * k) if i not in ed else 0      # what hardly stands out (the skin before the ear) stays
        return D_
    def blink(s, k):
        """Closes eye k completely, also when it is larger than a real one, and keeps the lid outside the ball."""
        M = s.moves({E_ + ("eye-left-closure", "eye-right-closure")[k]: 1.0}); c = s.eye_c[k]; r = np.ptp(s.X0[s.balls[k]][:, 0]) / 2; lid = np.array(sorted({i for i in s.nb if np.hypot(*(X0[i, :2] - c[:2])) < .10 and X0[i, 2] > c[2] + r * .3})); top = lid[M[lid, 1] < M[lid, 1].min() * .8]; gap = lambda X: np.mean(np.sort(X[top, 1])[:3]) - s.low_lid(k); g0, g1 = gap(X0), gap(X0 + M); f = max(1, min(1.8, g0 / max(g0 - g1, 1e-6))); M = M * f
        q = X0 + M - c; d = np.linalg.norm(q, axis=1); w = np.array([i for i in list(s.nb) + s.lash if abs(M[i]).max() > .002 and d[i] < r * 1.035 and q[i, 2] > 0], int)
        if len(w): M[w] += q[w] / d[w][:, None] * (r * 1.035 - d[w])[:, None]
        return M
    @property
    def top_lid(s): c = s.eye_c[0]; r = s.lids[0][7]; return sorted((i for i in s.nb if s.X0[i, 2] > c[2]), key=lambda i: np.linalg.norm(s.X0[i] - r))[:3]
    @property
    def bot_lid(s): c = s.eye_c[0]; r = s.lids[0][21]; return sorted((i for i in s.nb if s.X0[i, 2] > c[2]), key=lambda i: np.linalg.norm(s.X0[i] - r))[:3]
    def low_lid(s, k): return float(np.min(s.lids[k][:, 1]))
    def _features(s):
        """Where eyes, lips, nose lie on this head, as lines of points: the painter needs them."""
        X = s.X0; vis = np.array(sorted({i for f, sl in s.faces if sl == "skin" for i in f if i not in s.inner})); s.lids, s.eye_c = [], []; T = tris([f for f, sl in s.faces[:s.nskin]])
        for k in range(2):   # the edge of the lids: going outwards from the middle of the eye, where skin first covers the ball
            front = X[s.balls[k][0]]; r = (X[s.balls[k]][:, 0].max() - X[s.balls[k]][:, 0].min()) / 2; c = front - [0, 0, r]; s.eye_c.append(c); sg = 1 if c[0] > 0 else -1; near = T[(np.abs(X[T] - c).max(axis=2) < .16).all(axis=1)]; L = []; n, m = 28, 34
            for i in range(n):
                a = pi - 2 * pi * i / n; R = np.linspace(.004, .100, m); o = np.column_stack([c[0] + np.cos(a) * sg * R, c[1] + np.sin(a) * R, np.full(m, 1.0)]); z = 1.0 - hits(o, np.tile([0, 0, -1.], (m, 1)), X, near); ball = c[2] + np.sqrt(np.maximum(0, r * r - R * R)); j = np.where((z > ball - .001) & (z > -5))[0]; j = j[0] if len(j) else m - 1; L.append((o[j][0], o[j][1], z[j] if z[j] > -5 else ball[j]))
            L = np.array(L); L = (np.roll(L, 1, 0) + 2 * L + np.roll(L, -1, 0)) / 4; s.lids.append(L)
            g = [i for i in s.lash if (X[i, 0] > 0) == (c[0] > 0)]; up = L[:n // 2 + 1]; dn_ = np.array([lerp(up[j], up[j + 1], t) for j in range(len(up) - 1) for t in np.linspace(0, 1, 6)])
            for i in g: q = dn_[np.argmin(np.linalg.norm(dn_[:, :2] - X[i, :2], axis=1))]; o = np.clip((abs(X[i, 0]) - abs(c[0])) / .05, 0, 1); d = X[i] - q; X[i] = q + d * [lerp(.35, .60, o), lerp(.34, .52, o), 1]
        # rings of points round the mouth: 2 lies where the lips meet, 7 is the border of the lips
        ring, cur, R = set(s.inner), {i for i in s.inner if X[i, 2] > .29 and X[i, 1] < .19}, []; ring |= cur
        for _ in range(8): cur = {j for i in cur for j in s.nb[i] if j not in ring}; ring |= cur; R.append(cur)
        s.lipv = sorted(set().union(*R[1:7])); my = np.mean([X[i, 1] for i in R[1] if abs(X[i, 0]) < .004])
        def loop(P, n=28):  # from the figure's right corner over the top to the left one and back below
            P = X[list(P)]; w = np.abs(P[:, 0]).max(); a = np.arctan2((P[:, 1] - my) * 2.2, P[:, 0]); o = np.argsort(a); a, P = a[o], P[o]; t = [pi - 2 * pi * i / n for i in range(n)]; t = [v if v <= pi else v - 2 * pi for v in t]; return np.column_stack([np.interp(t, np.r_[a - 2 * pi, a, a + 2 * pi], np.tile(P[:, c], 3)) for c in range(3)])
        s.lip_edge = loop(R[6]); s.lip_line = loop(R[1]); s.mouth_y = float(my); nose = X[vis][np.abs(X[vis][:, 0]) < .02]; tip = nose[np.argmax(nose[:, 2])]; s.tip = tip
        below = nose[(nose[:, 1] < tip[1]) & (nose[:, 1] > s.mouth_y + .06)]; s.nose_base = float(below[np.argmin(np.abs(below[:, 2] - (tip[2] - .045))), 1])
        ri = nose[(nose[:, 1] > s.eye_c[0][1] + .02) & (nose[:, 1] < s.eye_c[0][1] + .2)]; s.brow_y = float(s.eye_c[0][1] + .104)
        z = lambda y: np.interp(y, [v for v, _ in sorted((v[1], v[2]) for v in nose)], [v for _, v in sorted((v[1], v[2]) for v in nose)]); s.zfront = z
NET = Net(); X0 = NET.X0
TEETH = np.array([0, 0, .044])
class Smile:
    """Smiles shaped by hand. The whole line of the lips takes part in one shallow curve: the corners move about twice as far outwards as up,
    round the teeth, and the cheeks, the fold beside the nose and the lower lids go with them. The upper lids stay where they are."""
    # how far along the lips (0 middle, 1 corner) -> share of the way outwards / upwards
    OUT = staticmethod(table([(0, 0), (.30, .16), (.60, .46), (.85, .84), (1.0, 1.0), (1.15, .99), (1.45, .80), (1.9, .42), (2.4, .12), (2.8, 0), (9, 0)]))
    UP = staticmethod(table([(0, -.22), (.25, -.17), (.50, .05), (.75, .42), (.95, .74), (1.12, .88), (1.35, .84), (1.7, .58), (2.2, .22), (2.7, 0), (9, 0)]))
    def __init__(s):
        s.w = float(np.abs(NET.lip_line[:, 0]).max() + np.abs(NET.lip_edge[:, 0]).max()) / 2 + .008; s.y = NET.mouth_y; s.lip = np.zeros(NET.n); s.lip[NET.lipv] = 1; s.lip[sorted(NET.inner)] = 1; s.nb = [np.array(sorted(NET.nb[i])) if i in NET.nb else np.array([i]) for i in range(NET.n)]; hard = s.lip.copy(); s.lip = np.maximum(s.even(s.lip, 7), hard * .85); s.hard = hard > 0; s.fix = np.zeros(NET.n, bool)
        for g in (*NET.tth, *NET.balls, NET.lash): s.fix[g] = True
        k = [i for i in NET.nb if .02 < X0[i, 1] < .33 and abs(X0[i, 0]) < .27 and X0[i, 2] > .10 and not s.hard[i]]; f = s._f(X0[k]); s.q = np.linalg.lstsq(f, X0[k, 2], rcond=None)[0]; s.done = {}
    def _f(s, P): x, y = P[:, 0], P[:, 1]; return np.column_stack([np.ones(len(x)), x * x, x ** 4, y, y * y, y ** 3, x * x * y])
    def even(s, D, n, only=None):
        """Spreads a move evenly over the net, so that no crease is left."""
        for _ in range(n): A = np.array([D[j].mean(axis=0) for j in s.nb]); E = D + (A - D) * .5; D = E if only is None else np.where(only[:, None] if D.ndim > 1 else only, E, D)
        return D
    def slide(s, D):
        """How far in or out a move has to go to stay on the round of the face."""
        P = X0.copy(); P[:, 0] = np.clip(P[:, 0], -.27, .27); P[:, 1] = np.clip(P[:, 1], .0, .34); return (s._f(P + D * [1, 1, 0]) - s._f(P)) @ s.q
    def lids(s, k):
        """(edge of the upper lid, of the lower lid, middle, half width) as functions of the place across eye k."""
        return lid_edges(NET.lids[k])
    def off_ball(s, D, k):
        c = NET.eye_c[k]; r = np.ptp(X0[NET.balls[k]][:, 0]) / 2; q = X0 + D - c; d = np.linalg.norm(q, axis=1); w = (~s.fix) & (np.abs(D).max(axis=1) > .0015) & (d < r * 1.035) & (q[:, 2] > 0); w[NET.lash] |= (d[NET.lash] < r * 1.05); D[w] += q[w] / d[w][:, None] * (r * 1.035 - d[w])[:, None]; return D
    def field(s, out, up, thin, flat, cheek, lid, mid=0.0, fold=.0032, pad=0.0):
        x, y = X0[:, 0], X0[:, 1]; sg = np.sign(x); u = np.abs(x) / s.w; h = y - s.y; D = np.zeros_like(X0); g = np.linspace(0, 3, 121); O_, U_ = [np.interp(u, g, [t(v)[0] for v in g]) for t in (s.OUT, s.UP)]
        v = np.exp(-(h / np.where(h > 0, .115, .085)) ** 2); near = np.exp(-(h / .050) ** 2) * np.clip(1.25 - u, 0, 1) ** .5
        D[:, 0] = sg * out * O_ * v; D[:, 1] = (up * U_ + mid * (np.exp(-((u - .52) / .30) ** 2) + .35 * np.exp(-(u / .3) ** 2)) * (h > -.004)) * v - thin * h * near * s.lip * np.where(h > 0, 1.15, 1.1)
        for sx in (1, -1):      # the cheeks lift, with a soft fold from the wing of the nose to the corner of the mouth
            e = ((x * sx - .165) / .075) ** 2 + ((y - .285) / .060) ** 2; b = np.exp(-e) * (x * sx > 0); D[:, 1] += cheek * b; D[:, 0] += sx * cheek * .25 * b; D[:, 2] += cheek * .55 * b
            e = ((x * sx - .150) / .062) ** 2 + ((y - .372) / .020) ** 2; b = np.exp(-e) * (x * sx > 0); D[:, 1] += pad * .5 * b; D[:, 2] += pad * b      # the soft pad under the eye
            t = np.clip((.262 - y) / .115, 0, 1); lx = .072 + .058 * t + .012 * np.sin(pi * t); e = np.abs(x * sx - lx) / .020; D[:, 2] -= fold * np.exp(-e * e) * (np.clip((.275 - y) / .03, 0, 1) * np.clip((y - .172) / .03, 0, 1))
        D[:, 2] += s.slide(D) * np.clip((X0[:, 2] - .02) / .12, 0, 1) - flat * s.lip * np.clip(1.2 - u, 0, 1); D[s.fix] = 0; tg = sorted(NET.tongue); D[tg] *= .3; D = s.even(D, 3, (X0[:, 1] < .34) & ~s.fix)
        for k in range(2):
            U, L_, m, hw = s.lids(k); q = (x - m) / hw; e = L_(x); d = e - y; w = np.sqrt(np.clip(1.10 - q * q, 0, 1)) * np.where(d < 0, np.exp(-(d / .008) ** 2), np.exp(-(d / .040) ** 2)) * (np.abs(x - m) < hw * 1.1) * (X0[:, 2] > .15) * ~s.fix; D[:, 1] += lid * w; D = s.off_ball(D, k)
        return D
    def shut(s):
        """Both eyes closed into soft arcs, as in a hearty laugh. The upper lid lies over the lower one, both on one smooth dome, so that no fold and no gap shows."""
        x, y = X0[:, 0], X0[:, 1]; D = np.zeros_like(X0); sk = np.array(sorted(NET.nb)); ss = lambda t: (lambda t: t * t * (3 - 2 * t))(np.clip(t, 0, 1))
        for k in range(2):
            U, L_, m, hw = s.lids(k); c = NET.eye_c[k]; R = np.ptp(X0[NET.balls[k]][:, 0]) / 2; cy = (U(m - hw) + U(m + hw)) / 2; arc = lambda q: cy + .012 - .022 * np.minimum(q * q, 1.6)
            i = sk[(np.abs(x[sk] - m) < hw * 1.75) & (np.abs(y[sk] - cy) < .15) & (X0[sk, 2] > c[2] - .01)]; q = (x[i] - m) / hw; a = arc(q); eu, el = U(x[i]), L_(x[i]); v = X0[i] - c; d0 = np.linalg.norm(v, axis=1)
            inner = ((NET.N[i] * v).sum(axis=1) / d0 < -.05) & (d0 < R * 1.14) & (np.abs(q) < 1.15); up = y[i] > (eu + el) / 2; side = ss((1.65 - np.abs(q)) / .60); d = np.maximum(np.where(up, y[i] - eu, el - y[i]), 0)
            f = np.exp(-(d / np.where(up, .052, .058)) ** 2) * side; w = v.copy(); w[:, 1] = y[i] + f * np.where(up, a - .005 - eu, a + .008 - el) - c[1]
            r = np.where(up, lerp(R * 1.115, np.maximum(d0, R * 1.115), ss(d / .060)), lerp(R * 1.045, np.maximum(d0, R * 1.045), ss(d / .050))); z2 = r ** 2 - w[:, 0] ** 2 - w[:, 1] ** 2; g = f * ss((1.12 - np.abs(q)) / .40); w[:, 2] = np.where(z2 > 0, lerp(w[:, 2], np.sqrt(np.maximum(z2, 0)), g), w[:, 2])
            rh = R * .74; w[inner] = np.column_stack([w[inner, 0], (a + .004 - c[1])[inner], np.sqrt(np.maximum(rh ** 2 - w[inner, 0] ** 2 - (a - c[1])[inner] ** 2, 1e-6))]); Y = X0.copy(); Y[i] = c + w
            soft = np.zeros(NET.n); soft[i] = side * np.where(inner, 0, ss((d - .004) / .012)); live = [n for n, t in zip(i, inner) if not t and soft[n] > 0]; hid = set(i[inner]); nb = {n: np.array([b for b in NET.nb[n] if b not in hid]) for n in live}      # iron out the old fold of the lid
            for _ in range(10):
                A = {n: Y[nb[n]].mean(axis=0) for n in live if len(nb[n])}
                for n, b in A.items(): Y[n] += (b - Y[n]) * .5 * soft[n]
            o = ~inner; v = Y[i] - c; d1 = np.linalg.norm(v, axis=1); far = np.where(up, R * 1.135, R * 1.080); push = 1 + (np.maximum(far / d1, 1) - 1) * ss((1.20 - np.abs(q)) / .30) * (np.abs(v[:, 1]) < R); Y[i[o]] = c + (v * push[:, None])[o]      # and back onto the dome
            D[i] = Y[i] - X0[i]; h_ = i[inner]; D[h_] -= moves("x:grin")[h_] + .4 * moves("x:brow_up")[h_]      # what the laugh does to hidden points is taken back, or they come through the lid
            g = [n for n in NET.lash if (x[n] > 0) == (m > 0)]; e = U(x[g]); q = np.clip((x[g] - m) / hw, -1.04, 1.04); h = np.column_stack([m + q * hw, arc(q) - .006 + np.clip(.9 * (y[g] - e), -.003, .0065) * (1 - .55 * np.abs(q) ** 3), X0[g, 2]]) - c; z2 = (R * 1.160) ** 2 - h[:, 0] ** 2 - h[:, 1] ** 2; h[:, 2] = np.where(z2 > 0, np.sqrt(np.maximum(z2, 0)), h[:, 2]); D[g] = c + h - X0[g]
        return D
    def iron(s, W):
        """What has to be added so that a body type's own folds round the eyes are smoothed out while the eyes are closed."""
        x, y = X0[:, 0], X0[:, 1]; ss = lambda t: (lambda t: t * t * (3 - 2 * t))(np.clip(t, 0, 1)); w = np.zeros(NET.n); hid = set()
        for k in range(2):
            U, L_, m, hw = s.lids(k); c = NET.eye_c[k]; R = np.ptp(X0[NET.balls[k]][:, 0]) / 2; v = X0 - c; d0 = np.linalg.norm(v, axis=1); q = np.abs(x - m) / hw; cy = (U(m - hw) + U(m + hw)) / 2
            sk = np.zeros(NET.n, bool); sk[[i for i in NET.nb if i < len(NET.N)]] = True; near = sk & (q < 1.9) & (np.abs(y - cy) < .125) & (X0[:, 2] > c[2] - .01); fr = np.zeros(NET.n); I = np.where(near)[0]; fr[I] = (NET.N[I] * v[I]).sum(axis=1) / d0[I]; hid |= set(np.where(near & (fr < -.05) & (d0 < R * 1.14))[0]); w[near] = np.maximum(w[near], (ss((1.85 - q) / .6) * ss((.120 - np.abs(y - cy)) / .045))[near])
        live = [i for i in np.where(w > 0)[0] if i not in hid]; nb = {i: np.array([j for j in NET.nb[i] if j not in hid]) for i in live}; K = W.copy()
        for _ in range(40):
            A = {i: K[nb[i]].mean(axis=0) for i in live if len(nb[i])}
            for i, a in A.items(): K[i] += (a - K[i]) * .6 * w[i]
        D = K - W
        for i in hid: D[i] = 0
        return D
    def make(s, name):
        if name in s.done: return s.done[name]
        if name == "smile": D = s.field(.036, .0240, .26, .004, .020, .012, pad=.007); t = np.array(NET.tth[0]); D[t, 2] -= .026; D[t, 0] -= X0[t, 0] * .15
        elif name == "grin":      # a small, wide opening; the upper teeth show, the lower ones do not
            D = s.field(.038, .0215, .30, .005, .023, .013, mid=.0045, pad=.008) + s.jaw(.038); D[NET.tth[0]] += TEETH
        elif name == "joy":
            D = s.shut() + s.field(0, 0, 0, 0, .010, 0, fold=0)
            for g in NET.balls: D[g, 2] -= .045      # nobody sees them now, so they step back
        elif name[:4] == "joy_": D = s.iron(moves("who:" + name[4:]))
        else: S = s.make("smile"); a = np.tanh(X0[:, 0:1] / .035); D = S * a if name == "lop" else S * (1 + a) * .60
        s.done[name] = D; return D
    def jaw(s, drop):
        """The lower jaw goes down by `drop` in the middle; towards the corners the opening closes in one round curve."""
        M = NET.moves({E_ + "mouth-open": 1.0}); lo = [i for i in NET.lipv if abs(X0[i, 0]) < .02 and X0[i, 1] < s.y - .01]; M = M * (drop / -M[lo, 1].min()); u = np.abs(X0[:, 0]) / s.w; ref = np.interp(u, *s._prof(M)); want = drop * np.clip(1 - np.minimum(u, 1) ** 2, 0, 1)
        k = np.where(ref > drop * .08, want / np.maximum(ref, 1e-6), 1); k = np.clip(k, 0, 1.5); near = np.exp(-((X0[:, 1] - s.y + .02) / .06) ** 2) * s.lip * np.clip((1.5 - u) / .4, 0, 1); M[:, 1] *= 1 + (k - 1) * near; M[NET.tth[0]] = 0; return s.even(M, 3, (X0[:, 1] < .34) & ~s.fix)
    def _prof(s, M):
        """How far the edge of the lower lip goes down, from the middle to the corner."""
        i = np.array([i for i in NET.lipv if X0[i, 1] < s.y - .002]); u = np.abs(X0[i, 0]) / s.w; b = np.linspace(0, 1.05, 12); v = [np.median(-M[i[np.abs(u - c) < .09], 1]) if (np.abs(u - c) < .09).any() else 0 for c in b]; return b, np.array(v)
FACE = Smile()
LID = {"who:fem": 8, "who:masc": 10, "who:kid": 6, "who:elder": 11, "eyes:round": 5, "eyes:big": 6, "eyes:droopy": 11, "eyes:upturned": 9, "eyes:sleepy": 17, "eyes:narrow": 14, "eyes:monolid": 11, "eyes:hooded": 13, "eyes:lashes": 7, "eyes:wide": 5, "eyes:twinkle": 10, "eyes:deep": 9, "eyes:small": 9, "who:heavy": 9, "who:slim": 9, "who:strong": 9, "face:thin": 9, "face:wide": 9, "face:heart": 9, "face:long": 9}
MOVES = {}
def _lid_near():
    o = {}
    for i in NET.lash:
        k = 0 if X0[i, 0] > 0 else 1; c = NET.eye_c[k]; U = FACE.lids(k)[0]; j = [j for j in NET.nb if abs(X0[j, 0] - X0[i, 0]) < .05 and abs(X0[j, 1] - U(X0[j, 0])) < .008 and X0[j, 2] > c[2] + .01]; d = np.linalg.norm(X0[j] - X0[i], axis=1); a = np.argsort(d)[:4]; w = 1 / (d[a] + .002) ** 2; o[i] = (np.array(j)[a], w / w.sum())
    return o
LID_NEAR = _lid_near()
def with_lid(D):
    for i, (j, w) in LID_NEAR.items(): D[i] = (D[j] * w[:, None]).sum(axis=0)
    return D
def moves(name):
    """The moves of one set, by its name in the app: "nose:snub", "x:smile", "who:kid" …"""
    if name not in MOVES:
        g, k = name.split(":"); D_ = NET.person(k)[1] if g == "who" else NET.flat_ears() if name == "ears:flat" else NET.blink(0 if k == "blink_l" else 1) if k[:5] == "blink" else FACE.make(k) if g == "x" and "own" in FACES[k] else NET.moves(dict(GROUPS)[g][k])
        if name in ("x:aa", "x:ee"): D_[NET.tth[0]] += TEETH * (.5 if k == "aa" else .9)
        if name in LID: D_ = NET.set_lid(D_, LID[name])
        if name != 'x:joy': D_ = with_lid(D_)
        MOVES[name] = D_
    return MOVES[name]
ALL = [g + ":" + k for g, t in GROUPS for k, v in t.items() if v] + ["ears:flat"] + ["who:" + k for k in WHO]
def points(sets=()):
    """The net for a list of (group:id, weight)."""
    X = X0.copy()
    for name, w in sets: X = X + w * moves(name) if name in ALL else X
    return X

# ---------- the face picture: ±90 degrees round and heights -.08 … .90 fill its upper 80 %; below lie the eye, teeth and plain colours ----------
PIC_Y, PIC_H = (-.08, .90), .80
def canon(p):
    """Angle and height of a skin point, stretched so that every feature lies where the painter expects it: mouth .205, nose .30, eyes .488 at 30.7 degrees, brows .58."""
    a = math.degrees(math.atan2(p[0], p[2] + .035)); e = NET.eye_c[0]; ea = math.degrees(math.atan2(e[0], X0[NET.balls[0][0]][2] + .035)); y = float(np.interp(p[1], [-.3, 0, NET.mouth_y, NET.nose_base, e[1], NET.brow_y, 1.1], [-.3, 0, .205, .300, .488, .580, 1.1])); return math.copysign(float(np.interp(abs(a), [0, ea, 90, 180], [0, 30.7, 90, 180])), a), y
def pic(p): a, y = canon(p); return (.5 + max(-1, min(1, a / 90)) * .5, min(.794, (1 - (y - PIC_Y[0]) / (PIC_Y[1] - PIC_Y[0])) * PIC_H))
def net_uv():
    U = np.array([pic(p) for p in X0]); maw = {i for f, s in NET.faces if s == "maw" for i in f if i in NET.inner or i in NET.tongue or X0[i, 2] < .27}
    ym = (NET.lip_line[7, 1] + NET.lip_line[21, 1]) / 2
    for i in maw: U[i] = pic(V3(np.clip(X0[i, 0], -.046, .046) * .8, ym, .34))
    U[sorted(NET.tongue)] = (.55, .90)
    U[NET.lash] = (.47, .90)
    for g in NET.tth: Y = X0[g]; lo, hi = Y.min(axis=0), Y.max(axis=0); U[g] = np.column_stack([.23 + .10 * (Y[:, 0] - lo[0]) / (hi[0] - lo[0]), .83 + .14 * (hi[1] - Y[:, 1]) / (hi[1] - lo[1])])
    for ids in NET.balls:
        k = 0
        for q, a in enumerate(BA):
            r = .62 * a / 29 if a < 29 else .62 + .38 * (a - 29) / 51
            for i in range(BS if q else 1): t = 2 * pi * i / BS; U[ids[k]] = (.10 + math.cos(t) * r * .092, .90 - math.sin(t) * r * .092); k += 1
    return U
def lines():
    """Eyelid edges (from the outer … over the top), lip border and mouth line as places on the picture."""
    return dict(lids=[[pic(p) for p in l] for l in NET.lids], lip=[pic(p) for p in NET.lip_edge], line=[pic(p) for p in NET.lip_line])
def surface():
    """Per point: roughness and shade (0..1): wet lips, dark mouth."""
    ro, sh = np.full(NET.n, .47), np.ones(NET.n); lip = set(NET.lipv)
    for i in lip: ro[i] = .33
    for i in NET.inner | NET.tongue: ro[i], sh[i] = .45, lerp(.50, 1.0, smooth(.02, .28, X0[i, 2]))
    for g in NET.tth: ro[g] = .22; sh[g] = 1 - .45 * np.clip(np.abs(X0[g, 0]) / .115, 0, 1) ** 2
    for b in NET.balls: ro[b] = .055
    ro[NET.lash] = .75; sh[NET.lash] = .8
    return ro, sh
def far_faces(): return [f for f, s in NET.faces[:NET.nskin] if s == "skin"]

# ---------- fewer triangles for people further away: points are only left out, never moved, so every set still fits ----------
def fewer(F, X, n, keep):
    """F: triangles, n: how many should stay, keep(i) -> 0 (free) … 1 (must stay). -> triangles"""
    import heapq
    F = [tuple(f) for f in F]; at = {}; Q = {}; alive = [True] * len(F); cnt = {}
    for k, f in enumerate(F):
        nn = np.cross(X[f[1]] - X[f[0]], X[f[2]] - X[f[0]]); ar = np.linalg.norm(nn); v = np.append(nn / max(ar, 1e-12), 0); v[3] = -v[:3] @ X[f[0]]; q = np.outer(v, v) * ar
        for i in f: at.setdefault(i, set()).add(k); Q[i] = Q.get(i, np.zeros((4, 4))) + q
        for i in range(3): e = frozenset((f[i], f[i - 1])); cnt[e] = cnt.get(e, 0) + 1
    fix = {i for e, c in cnt.items() if c != 2 for i in e} | {i for i in at if keep(i) >= 1}; left, h = len(F), []
    nbs = lambda i: {j for k in at[i] for j in F[k]} - {i}
    def push(u):
        if u in fix: return
        best = None
        for v in nbs(u): p = np.append(X[v], 1); c = float(p @ Q[u] @ p) * (1 + 30 * keep(u)) + 1e-9 * np.linalg.norm(X[u] - X[v]) * (1 + 30 * keep(u)); best = min(best, (c, u, v)) if best else (c, u, v)
        if best: heapq.heappush(h, best)
    for u in at: push(u)
    while left > n and h:
        c, u, v = heapq.heappop(h)
        if not at.get(u) or v not in nbs(u) or len(nbs(u) & nbs(v)) != 2: continue
        bad = False; new = []
        for k in at[u]:
            f = F[k]
            if v in f: continue
            g = tuple(v if i == u else i for i in f); a = np.cross(X[f[1]] - X[f[0]], X[f[2]] - X[f[0]]); b = np.cross(X[g[1]] - X[g[0]], X[g[2]] - X[g[0]])
            if a @ b < .45 * np.linalg.norm(a) * np.linalg.norm(b): bad = True; break
            new.append((k, g))
        if bad: heapq.heappush(h, (c * 8 + 1e-7, u, v)) if c < .1 else None; continue
        for k in list(at[u]):
            if v in F[k]:
                for i in F[k]: at[i].discard(k)
                alive[k] = False; left -= 1
        for k, g in new: F[k] = g; at[v].add(k)
        at[u] = set(); Q[v] = Q[v] + Q[u]
        for w in nbs(v) | {v}: push(w)
    return [f for f, a in zip(F, alive) if a]
def triangles(level):
    """(points, slot) of the net at level 0 (about 7000) or 1 (about 3600); the ghost row comes last."""
    T = [((f[0], f[i], f[i + 1]), s) for f, s in NET.faces for i in range(1, len(f) - 1)]
    if 1:
        care = np.zeros(NET.n); care[list(set(NET.lipv) | set(NET.rim))] = 1
        for c in NET.eye_c: care = np.maximum(care, np.clip(1.6 - np.hypot(X0[:, 0] - c[0], X0[:, 1] - c[1]) / .085, 0, .9) * (X0[:, 2] > c[2] - .02))
        nose = np.linalg.norm(X0 - (NET.tip - [0, .02, .05]), axis=1); care = np.maximum(care, np.clip(1.3 - nose / .12, 0, .5)); care[sorted(NET.ears)] = np.maximum(care[sorted(NET.ears)], .06); sk = fewer([f for f, s in T if s == "skin"], X0, 2350 if level else 5450, lambda i: care[i]); mw = fewer([f for f, s in T if s == "maw"], X0, 420 if level else 560, lambda i: 0); T = [(f, "skin") for f in sk] + [(f, "maw") for f in mw] + [t for t in T if t[1] not in ("skin", "maw")]
    return [t for t in T if t[1] != "ghost"], [t for t in T if t[1] == "ghost"]

