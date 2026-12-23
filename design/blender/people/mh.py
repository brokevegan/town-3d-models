# Town people: reads the free (CC0) MakeHuman base body in design/blender/src/body as plain data (see src/SOURCES.md) and makes our
# people from it: a woman, a man, a child, somebody old …, brought into OUR rest pose and proportions (about 7 heads).
#   M = data()                    the mesh once: points in dm, quads per group, joints
#   person(gender, age, …)        its points for one kind of person; tweak = {target: weight} adds single changes
#   posed(V, J2=None)             -> points in body units standing in our rest pose, and the joints of that person
# Everything drawn from it (faces, hair, clothes, characters) is our own design. The body is always clothed.
import json, gzip, os
import numpy as np
from core import HERE, BONES, BI, NB, PARENT, V3, unit, ARM_DIR, CHIN
SRC = os.path.normpath(os.path.join(HERE, "..", "src", "body")); BU = .3596; ZS = -.05; HU = 1.11        # body units per dm; the head is a little larger than life
_D = {}; _T = {}
def at(*p): p = os.path.normpath(os.path.join(SRC, *p)); return "\\\\?\\" + p if os.name == "nt" else p   # long folder names
def data():
    if _D: return _D
    V, F, G, g = [], [], [], None
    with open(at("3dobjs", "base.obj")) as f:
        for l in f:
            if l[:2] == "v ": V.append([float(x) for x in l.split()[1:4]])
            elif l[:2] == "g ": g = l.split()[1]
            elif l[:2] == "f ": F.append(tuple(int(x.split("/")[0]) - 1 for x in l.split()[1:])); G.append(g)
    _D["V"] = np.array(V); _D["groups"] = {k: [f for f, h in zip(F, G) if h == k] for k in set(G)}; _D["joint"] = {k[6:]: sorted({i for f in v for i in f}) for k, v in _D["groups"].items() if k[:6] == "joint-"}; _D["body"] = 13380
    w = json.load(open(at("rigs", "standard", "weights.game_engine.json")))["weights"]; M = np.zeros((len(V), NB))
    for k, L in w.items():
        s = {"_l": "L", "_r": "R"}.get(k[-2:], ""); n = k[:-2] if s else k; b = {"Root": "hips", "pelvis": "hips", "spine_01": "spine", "spine_02": "spine", "spine_03": "chest", "neck_01": "neck", "head": "head", "clavicle": "clav", "upperarm": "arm", "lowerarm": "fore", "hand": "hand", "thigh": "leg", "calf": "shin", "foot": "foot", "ball": "toe"}.get(n) or ("thumb" if n[:5] == "thumb" else ("indx" if n[-1] == "1" else "indt") if n[:5] == "index" else "fing" if n[-1] == "1" else "tip")
        for i, x in L: M[i, BI[b + s]] += x
    M /= np.maximum(M.sum(axis=1, keepdims=True), 1e-9); _D["W"] = M; _D["fingers"] = {}
    for q, nm in enumerate(("thumb", "index", "middle", "ring", "pinky"), 1):
        for sd in "lr":
            a = np.zeros(len(V))
            for j in (1, 2, 3):
                for i, x in w[f"{nm}_0{j}_{sd}"]: a[i] += x
            for j in range(2, 5): a[_D["joint"].get(f"{sd}-finger-{q}-{j}", [])] = 1
            _D["fingers"][q, sd] = np.minimum(a, 1)
    return _D
def turn(v, ax, a): ax = unit(ax); return v * np.cos(a) + np.cross(ax, v) * np.sin(a) + np.outer(v @ ax, ax) * (1 - np.cos(a))
def relax(V):
    """The free body spreads its fingers; at rest they lie together, more bent towards the little finger, the thumb nearer to the palm."""
    V = V.copy(); D = data(); c = lambda k: V[D["joint"][k]].mean(axis=0)
    for s in "lr":
        k = lambda f, j: c(f"{s}-finger-{f}-{j}"); d3 = unit(k(3, 2) - k(3, 1)); lat = k(2, 1) - k(5, 1); lat = unit(lat - d3 * (lat @ d3)); palm = unit(k(3, 4) - k(3, 3)); nn = np.cross(d3, lat); nn = nn if palm @ nn > 0 else -nn
        for f, keep, curl in ((2, .15, .03), (3, 1, .05), (4, .10, .10), (5, .20, .17)):
            o = k(f, 1); d = unit(k(f, 2) - o); a = np.arctan2(d @ lat, d @ d3); ax = np.cross(d3, lat); w = D["fingers"][f, s][:, None]; V += w * (turn(turn(V - o, ax, -a * (1 - keep)), np.cross(d3, nn), curl) + o - V)
        o = k(1, 1); d = unit(k(1, 2) - o); w = D["fingers"][1, s][:, None]; ax = np.cross(d, d3); V += w * (turn(V - o, ax, .22) + o - V)
    return V
def target(name):
    """One shape change as (points, their moves)."""
    if name not in _T:
        with gzip.open(at("targets", name + ".target.gz"), "rt") as f: R = [l.split() for l in f if l.strip() and l[0] != "#"]
        _T[name] = (np.array([int(r[0]) for r in R], int), np.array([[float(x) for x in r[1:4]] for r in R]).reshape(-1, 3))
    return _T[name]
def delta(tweak):
    D = np.zeros_like(data()["V"])
    for k, w in tweak.items():
        for n in ([k, k.replace("/l-", "/r-")] if "/l-" in k else [k]): i, d = target(n); D[i] += w * d      # "…/l-…" always means both sides
    return D
RACES = {"caucasian": .5, "asian": .25, "african": .25}   # a mixture nobody can place; skin, hair and features are chosen freely in the app
def person(gender, age="young", muscle="average", weight="average", ideal=.5, tweak=None):
    q = f"{gender}-{age}-{muscle}muscle-{weight}weight"; t = {"macrodetails/universal-" + q: 1.0, **{f"macrodetails/{r}-{gender}-{age}": w for r, w in RACES.items()}}
    if ideal and age != "baby": t[f"macrodetails/proportions/{q}-idealproportions"] = ideal
    return data()["V"] + delta(t) + (delta(tweak) if tweak else 0)
def joints(V):
    """Our joints, in dm, for this person."""
    c = lambda k: V[data()["joint"][k]].mean(axis=0); o = {"root": V3(0, 0, 0), "hips": c("pelvis"), "spine": c("spine-3"), "chest": c("spine-2"), "neck": c("neck"), "head": c("head")}
    for s, S in (("l", "L"), ("r", "R")): o.update({"clav" + S: c(s + "-clavicle"), "arm" + S: c(s + "-shoulder"), "fore" + S: c(s + "-elbow"), "hand" + S: c(s + "-hand"), "thumb" + S: c(s + "-finger-1-1"), "indx" + S: c(s + "-finger-2-1"), "indt" + S: c(s + "-finger-2-2"), "fing" + S: c(s + "-finger-3-1"), "tip" + S: c(s + "-finger-3-2"), "leg" + S: c(s + "-upper-leg"), "shin" + S: c(s + "-knee"), "foot" + S: c(s + "-ankle"), "toe" + S: c(s + "-foot-1")})
    return o
def align(a, b):
    """The smallest turn that brings direction a to b."""
    a, b = unit(a), unit(b); v = np.cross(a, b); c = float(np.dot(a, b)); K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
# Our proportions, on everybody: longer and straighter legs, a shorter torso, shoulders that sit further in, a slightly fuller neck.
# The two heights cancel out, so the neck and the head stay exactly where they were.
LEG_K, TOR_K, KNEE_K, CHEST_K, CLAV_K, NECK_K = 1.06, .9070, .3, .975, .918, 1.05
def posed(V, J2=None, hu=HU, bu=BU):
    """Arms straight at 45 degrees, legs upright, feet on the ground, head enlarged round its joint. J2: joints to fit exactly (default: this person's own)."""
    V = relax(V); D = data(); j = joints(V); n = D["body"]; low = V[:n, 1].min(); z0 = (j["hips"][2] + j["neck"][2]) / 2; T = {}   # bone -> (3x3, joint in dm, joint in body units)
    plain = lambda p: V3(p[0], p[1] - low, p[2] - z0) * bu + V3(0, 0, ZS); S = np.eye(3) * bu; X = {}
    yl = plain(j["legL"])[1]; tor = lambda p, kx=1.0: (lambda q: V3(q[0] * kx, yl + (q[1] - yl) * TOR_K, q[2]))(plain(p)); K = {"hips": (1, TOR_K, 1), "spine": (1, TOR_K, 1), "chest": (CHEST_K, TOR_K, 1), "neck": (NECK_K, 1, NECK_K), "head": (hu, hu, hu)}
    up_ = plain(j["head"])[1] - plain(j["neck"])[1]
    for b in ("root", "hips", "spine", "chest", "neck", "head"): X[b] = tor(j[b]) if b != "root" else V3(0, 0, 0); T[b] = (S @ np.diag(K.get(b, (1, 1, 1))).astype(float), j[b])
    X["head"][1] = X["neck"][1] + up_
    T["root"] = (S, V3(0, low, z0 - ZS / bu))
    for s, m in (("L", 1), ("R", -1)):
        f = V3(m, 1, 1); Kc = S @ np.diag([CLAV_K, TOR_K, 1.0]); X["clav" + s] = tor(j["clav" + s], CHEST_K); T["clav" + s] = (Kc, j["clav" + s]); X["arm" + s] = X["clav" + s] + Kc @ (j["arm" + s] - j["clav" + s]); a = ARM_DIR * f
        for b, c in (("arm", "fore"), ("fore", "hand"), ("hand", "fing")): v = j[c + s] - j[b + s]; R = align(v, a); T[b + s] = (R * bu, j[b + s]); X[c + s] = X[b + s] + a * np.linalg.norm(v) * bu
        for b in ("thumb", "indx", "fing"): T[b + s] = (T["hand" + s][0], j[b + s]); X[b + s] = X["hand" + s] + T["hand" + s][0] @ (j[b + s] - j["hand" + s])
        for b, c in (("indx", "indt"), ("fing", "tip")): T[c + s] = (T["hand" + s][0], j[c + s]); X[c + s] = X["hand" + s] + T["hand" + s][0] @ (j[c + s] - j["hand" + s])
        X["leg" + s] = plain(j["leg" + s])
        d = j["foot" + s] - j["leg" + s]; Kl = np.diag([1.0, LEG_K, 1.0]) * bu      # the knee comes almost onto the line from hip to ankle
        for b, c in (("leg", "shin"), ("shin", "foot")): v = j[c + s] - j[b + s]; z = d[2] / d[1] * v[1]; w = V3(0, v[1], z + (v[2] - z) * KNEE_K); w = w / np.linalg.norm(w) * np.linalg.norm(v); R = align(v, w); T[b + s] = (Kl @ R, j[b + s]); X[c + s] = X[b + s] + Kl @ w
        v = j["toe" + s] - j["foot" + s]; R = align(V3(v[0], 0, v[2]), V3(.10 * m, 0, 1)); T["foot" + s] = (R * bu, j["foot" + s]); X["toe" + s] = X["foot" + s] + R @ v * bu; T["toe" + s] = (R * bu, j["toe" + s])
    drop = min(X["footL"][1] + (T["footL"][0] @ (V[i] - j["footL"]))[1] for i in np.where(D["W"][:n, BI["footL"]] > .6)[0]); 
    for b in X: X[b] = X[b] - V3(0, drop if b != "root" else 0, 0)
    X["tail"] = X["head"] + V3(0, .40, -.33); T["tail"] = T["head"]; own = dict(X)
    if J2 is not None: X = J2
    P = np.zeros_like(V)
    for b, i in BI.items(): R, o = T[b]; P += D["W"][:, i:i + 1] * ((V - o) @ R.T + X[b])
    return P, own
def head_marks():
    """Points of the mesh that mark places of the head (found once on the plain base)."""
    if "marks" not in _D:
        D = data(); V = D["V"]; n = D["body"]; W = D["W"]; h = [i for i in range(n) if W[i, BI["head"]] > .6]; mid = [i for i in h if abs(V[i][0]) < .02]; top = max(h, key=lambda i: V[i][1]); eye = V[sorted({i for f in D["groups"]["helper-l-eye"] for i in f})]; front = [i for i in mid if V[i][2] > eye[:, 2].min()]
        tip = max(front, key=lambda i: V[i][2]); low = [i for i in front if V[i][1] < V[tip][1] - .55]; chin = min((i for i in low if V[i][2] > V[tip][2] - .62), key=lambda i: V[i][1]); _D["marks"] = dict(crown=top, tip=tip, chin=chin)
    return _D["marks"]
LOOK = {"eyes/l-eye-scale-incr": .55, "eyes/l-eye-height2-incr": .14, "head/head-fat-incr": .10, "nose/nose-scale-vert-decr": .30, "nose/nose-scale-horiz-decr": .32, "nose/nose-scale-depth-decr": .15, "nose/nose-flaring-decr": .35, "nose/nose-nostrils-width-decr": .30, "nose/nose-point-width-decr": .12, "mouth/mouth-scale-horiz-decr": .08, "cheek/l-cheek-volume-incr": .22, "cheek/l-cheek-bones-incr": .15}   # our own look, on everybody
_P = {}
def people():
    """{shape: (points in body units, joints)}; "mean" is halfway between the woman and the man, the others are what the app mixes in."""
    if _P: return _P
    pair = lambda *a, **k: (person("female", *a, tweak={**LOOK, **k}) + person("male", *a, tweak={**LOOK, **k})) / 2; J = {**globals()["J0"]}
    V = {"mean": pair(), "fem": person("female", tweak={**LOOK, "eyes/l-eye-scale-incr": .74, "eyes/l-eye-height2-incr": .20, "eyes/l-eye-corner2-up": .20, "head/head-fat-incr": 0, "cheek/l-cheek-volume-incr": .16, "chin/chin-width-decr": .38, "nose/nose-point-width-decr": .20}), "masc": person("male", tweak={**LOOK, "eyes/l-eye-scale-incr": .42, "eyes/l-eye-height2-incr": .12, "head/head-square": .12, "chin/chin-width-incr": .08, "chin/chin-prominent-incr": .15, "eyebrows/eyebrows-trans-forward": .20}), "kid": pair("child", **{"eyes/l-eye-scale-incr": .80, "cheek/l-cheek-volume-incr": .55}), "elder": pair("old", **{"mouth/mouth-scale-horiz-incr": .45}), "heavy": pair("young", "average", "max"), "slim": pair("young", "average", "min"), "strong": pair("young", "max", "average")}
    for k, v in V.items(): _P[k] = posed(v, J if k == "mean" else None, hu={"kid": 1.24}.get(k, HU))
    return _P
from core import J as J0
if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True); D = data(); mk = head_marks(); print("marks", {k: D["V"][i] for k, i in mk.items()})
    for nm, a in (("woman", ("female",)), ("man", ("male",)), ("child f", ("female", "child")), ("old man", ("male", "old")), ("heavy man", ("male", "young", "average", "max"))):
        V = person(*a); n = D["body"]; P, X = posed(V); H = V[mk["crown"]][1] - V[mk["chin"]][1]; print(nm, "height dm %.2f, heads %.2f; posed: top %.3f chin %s crown %s" % (V[:n, 1].max() - V[:n, 1].min(), (V[:n, 1].max() - V[:n, 1].min()) / H, P[:n, 1].max(), P[mk["chin"]], P[mk["crown"]])); print("   ", {k: np.round(v, 3).tolist() for k, v in X.items() if k[-1] != "R"})
