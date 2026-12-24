# Town people: all tops, from the T-shirt to the dress. One kit, 26 cuts.
#   shell    the cloth itself (cage round the body), with its own width, length and sleeves
#   cut      slices the cloth along a curve g(point) = 0: necklines, armholes, open fronts, slits, seams
#   rims     the open edges after that (neck, hem, sleeve ends) as rings of points
#   tail     goes on from an edge: ribbed hems, cuffs, turn-ups, flounces;  bind: a binding along a cut edge
#   neckring, collar, flat   collars;  placket, pocket, stud, frill, skirt   the rest;  bare   skin inside a low neckline
# Regions: "under" = what a jacket may hide (hood, big collars, pouch pocket); "skirt" takes the skirt's folds.
# Pictures without the app:  any.py --online design/blender/people/clothes_tops.py NAME top:tee,top:hoodie who=woman,man turn=20,180 pose=idle@0 q=0 near=torso
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from clothes import *
from sdf import reduce as fewer
pi = math.pi; TAU = 2 * pi; UPV = V3(1, 1, 0) / math.sqrt(2); FAR = (0, 0, .028, .034)      # large triangles cut corners: the far levels stand off a little more
RIB = 1.001      # the tone that marks a knitted band (hem, cuff, collar): done() lays its weave so that it shows upright ribs, without folds and without the pattern of the cloth
EVEN = 1.002     # the tone of what lies flat without folds (belts, sashes)
def tb(rows): f = table(rows); return lambda x: float(f(x)[0])
def wrap_(a): return (a + pi) % TAU - pi
def arm_at(p):
    """(distance along the arm, angle round it: 0 outside, pi/2 front; how far from its middle)"""
    r = V3(abs(p[0]), p[1], p[2]) - SH; t = float(np.dot(r, ARM_DIR)); a, b = float(np.dot(r, UPV)), r[2]; return da(t), math.atan2(b, a), math.hypot(a, b)

# ---------- the cloth ----------
ROW = ([3.22, 3.50, 3.80, 4.07, 4.30, 4.52, 4.72], [3.22, 3.48, 3.80, 4.07, 4.30, 4.52, 4.72], [3.30, 3.86, 4.30, 4.52, 4.72], [3.62, 4.30, 4.52, 4.72])
ARM = ([.05, .22, .46, .76, 1.02, 1.22, 1.50], [.05, .34, .70, 1.04, 1.30, 1.64], [.05, .56, 1.08], [.05, 1.0])
NECK_ = ([4.85, (-.03, .024), (.02, .020)], [4.85, (-.03, .024), (.02, .020)], [(.012, .026)], [(.014, .028)])
TUCK = ([(3.25, .000), (3.400, .000), (3.470, .008), (3.436, .040), (3.474, .066), (3.560, .070)], [(3.24, .000), (3.41, .000), (3.432, .060), (3.52, .078)], [(3.38, .016), (3.46, .072)], [(3.42, .060)])
def shell(B, q, hem=3.0, sl=1.93, body=((3.0, .080), (3.45, .056), (3.72, .056), (4.5, .022)), sleeve=((0, .012), (1.1, .034), (1.93, .028)), drape=.5, tuck=False, slot="top", arm_slot=None, soft=4, least=(.018, .024, .044, .054)):
    """body: how far the cloth stands off by pattern height; sleeve: the same along the arm; sl: where the sleeve ends (0 = no arms); tuck: worn inside the trousers and falling over the waistband."""
    if slot != "white": shell.now = (B, q)
    x = FAR[q]; o, ao = tb(body), tb(sleeve); low = dict(TUCK[q]) if tuck else {hem: o(hem) + x}; top_ = [y for y in ROW[q] if y > (3.60 if tuck else hem + .07)]; T = list(low) + top_
    A = None if not sl else [d for d in ARM[q] if d < sl - (.24 if q == 0 and .6 < sl < .95 else .10 if q == 0 else .16)]  + ([sl - .13] if q == 0 and .6 < sl < .95 else []) + [sl]
    m = cage(B, torso=T, neck=NECK_[q], arms=A, off=lambda y: (low[y] if y in low else o(y) + x) + ((.016, .054, .040, .036)[q] * smooth(3.45, 3.15, y) if not tuck else 0), aoff=lambda d: ao(d) + x * .55, neckoff=lambda y: .024, slot=slot, drape=drape, arm_slot=arm_slot)
    if q == 0: m = m.subdiv(); m.even_weights(1)
    if q < 2: m.relax(soft if q == 0 else 1, .5, lambda p: abs(p[0]) < .95 and 4.15 < dn(p[1]) < ((5.1 if q == 0 else 4.8) if abs(p[0]) > .10 else 4.7))
    m.orient(); keep = up(3.50) if tuck else -9; short = .5 < sl < .95; ends = {i: m.v[i].copy() for i in (armpoints(m) if sl else ()) if arm_at(m.v[i])[0] > sl - .02}
    B.lift(m, least[q], only=lambda p: p[1] > keep)
    if q == 3 and not tuck and slot != "white": B.lift(m, .088, only=lambda p: p[2] < -.05 and p[1] < up(3.55))      # the seat: one long face would cut through the trousers
    if q < 2 and slot != "white" and sl: B.lift(m, (.032, .038)[q], only=lambda p: abs(p[0]) > .30 and p[1] > 4.45)
    if q < 2 and slot != "white":
        for i, p in enumerate(m.v):
            t = smooth(.0, -.08, p[2]) * smooth(.08, .26, abs(p[0])) * smooth(.90, .72, abs(p[0])) * smooth(4.30, 4.58, p[1]) * smooth(5.04, 4.88, p[1])
            if t > .02: k, n, d, _ = B.near(p); e = lerp(.020, (.042, .056)[q], t); m.v[i] = k + n * e if d < e else p
    if short: B.lift(m, .056, only=lambda p: .34 < arm_at(p)[0] < .95 and abs(p[0]) > .75 and math.cos(arm_at(p)[1]) < -.25); B.lift(m, .044, only=lambda p: .34 < arm_at(p)[0] < .95 and abs(p[0]) > .85)
    for i, p in ends.items(): ax = ARM_DIR * V3(1 if p[0] > 0 else -1, 1, 1); m.v[i] = m.v[i] - ax * np.dot(m.v[i] - p, ax)      # the sleeve ends in one plane
    if q < 2 and short:
        for sd in (1, -1):
            I = [i for i in armpoints(m) if m.v[i][0] * sd > 0 and arm_at(m.v[i])[0] > sl - .24]; c = np.mean([m.w[i] for i in I], axis=0)
            for i in I: m.w[i] = wmix(m.w[i], c, 1 if i in ends else .6)
    if not tuck and q < 3 and slot != "white" and hem > 2.7:      # at the sides, where arms and hands hang, the cloth falls straight instead of standing off like a bell
        arms_ = set(armpoints(m)) if sl else set()
        for i, p in enumerate(m.v):
            if i not in arms_ and p[1] < up(3.62): t = math.cos(math.atan2(p[2] + .02, p[0])) ** 2 * smooth(3.62, 3.20, dn(p[1])); d = B.near(p, SKIN)[2]; m.v[i] = p - V3(math.copysign(1, p[0]), 0, 0) * max(0, d - (.040, .048, .058)[q]) * .8 * t
    m.tucked = tuck
    if tuck and q < 2:
        for i, p in enumerate(m.v):
            if dn(p[1]) < 3.424: k, n, d, _ = B.near(p, SKIN); m.v[i] = k + n * min(d, lerp(-.020, .003, smooth(3.25, 3.40, dn(p[1]))) if q == 0 else lerp(-.040, .000, smooth(3.24, 3.40, dn(p[1])))) + V3(0, 0, .04 * smooth(.30, .12, abs(p[0])) if p[2] < -.1 else 0)      # (large triangles: well inside the trousers)
    return fill(m) if q and slot != "white" else m
def armpoints(m): return sorted({i for f, a in zip(m.f, m.a) if a[2][:3] == "arm" for i in f})
def crumple(m, places, seed=0.0, sl=None, back=True, hem=3.0):
    """Cross folds of a sleeve in the shape itself: places = [(where along the arm, how far, how high, folds per unit)]; strongest inside the elbow."""
    N = m.normals()
    for i in armpoints(m):
        p = m.v[i]; d, a, r = arm_at(p); s = 0 if p[0] > 0 else 1.7
        if d > .14: m.v[i] = p + N[i] * sum(k * 1.1 * gauss(d - c, w) * math.sin(TAU * f * .56 * d + 1.4 * math.sin(a + seed + s) + seed * 2.1 + s) * (.62 + .38 * math.cos(a - 1.9)) for c, w, k, f in places)
    return thin(m, hem, sl or max(arm_at(m.v[i])[0] for i in armpoints(m)), back)
def thin(m, hem, sl, back=True):
    """Level 0: fewer triangles where the cloth is smooth and carries nothing (along the sleeves, the lower back, the belly); edges, elbows, folds and short sleeves keep theirs."""
    arms = [f for f, a in zip(m.f, m.a) if a[2][:3] == "arm"] if sl > 1 else []; now = sum(len(f) - 2 for f in m.f); cut_ = .66 * sum(len(f) - 2 for f in arms); y0, y1 = up(hem) + .18, 4.28; yb = max(y0, up(3.34))
    rear = lambda p: p[2] < -.12 and yb < p[1] < y1 and abs(p[0]) < .45; belly = lambda p: p[2] > .12 and y0 < p[1] < y1 - .08 and abs(p[0]) < .33
    def keep(p):
        d, _, r = arm_at(p)
        if abs(p[0]) > .80 or (abs(p[0]) > .55 and d > .22 and r < .3): return 1.0 if sl < 1 or d < .16 or d > sl - .13 else .55 * gauss(d - 1.10, .16)
        return .2 if back and rear(p) else .3 if belly(p) else 1.0 if p[1] < y0 or abs(p[0]) < .30 and p[1] > 4.55 else .75
    for fn, k in ((rear, .62 * back), (belly, .50)): cut_ += k * sum(len(f) - 2 for f in m.f if all(fn(m.v[i]) for i in f))
    rest = [f for f, a in zip(m.f, m.a) if a[2][:3] != "arm" and not all(rear(m.v[i]) for i in f) and not all(belly(m.v[i]) for i in f)]; cut_ += .20 * sum(len(f) - 2 for f in rest)
    r = fewer(m, now - cut_, keep=keep); m.v, m.w, m.f, m.a = r.v, r.w, r.f, r.a; unfold(fill(room(m)))
    E, C = {}, {}
    for f in m.f:
        for k in range(len(f)): a, b = f[k - 1], f[k]; E.setdefault(a, set()).add(b); E.setdefault(b, set()).add(a); C[frozenset((a, b))] = C.get(frozenset((a, b)), 0) + 1
    edge = {i for e, c in C.items() if c == 1 for i in e}; go = [i for i in E if i not in edge and rear(m.v[i])]
    for _ in range(3):
        new = {i: lerp(m.v[i], np.mean([m.v[j] for j in E[i]], axis=0), .5) for i in go}
        for i, p in new.items(): m.v[i] = p
    groove = [i for i in E if i not in edge and .46 < abs(m.v[i][0]) < 1.0 and m.v[i][1] > up(4.38) and m.v[i][2] > .03]
    for _ in range(4):      # the groove in front of the armpit: a raised arm would close it to a dark slit
        N = m.normals(); new = {i: float(np.dot(np.mean([m.v[j] for j in E[i]], axis=0) - m.v[i], N[i])) for i in groove}
        for i, k in new.items():
            if k > .001: m.v[i] = m.v[i] + N[i] * min(k, .03)
    return room(room(m), .012, .026, 2)
def fill(m, times=5):
    """Cloth spans over the hollows of the back, of the seat and under the chest: points that lie in a dent come out as far as their neighbours."""
    B = shell.now[0]; E, C = {}, {}
    for f in m.f:
        for k in range(len(f)): a, b = f[k - 1], f[k]; E.setdefault(a, set()).add(b); E.setdefault(b, set()).add(a); C[frozenset((a, b))] = C.get(frozenset((a, b)), 0) + 1
    edge = {i for e, c in C.items() if c == 1 for i in e}; seat = lambda p: p[2] < -.05 and not getattr(m, "tucked", False) and p[1] < up(3.75); go = []; arms = set(armpoints(m))
    for i in E:
        p = m.v[i]
        if i in arms: continue
        if p[1] < up(4.86) and (seat(p) and abs(p[0]) < (.40 if i in edge else .50) or i not in edge and p[1] > up(3.66) and abs(p[0]) < .56): go.append(i)
    N = {i: B.near(m.v[i], ("torso",))[1] for i in go}; N = {i: unit(n * V3(1, 0, 1)) if seat(m.v[i]) else n for i, n in N.items()}
    for _ in range(times):
        L = {i: float(np.dot(np.mean([m.v[j] for j in E[i] if i not in edge or j in edge], axis=0) - m.v[i], N[i])) for i in go}
        for i, k in L.items():
            if k > .001: m.v[i] = m.v[i] + N[i] * min(k, .03)
    return m
def unfold(m, times=6):
    """After the thinning: faces that stand across the cloth or lie the wrong way round are drawn smooth again."""
    B = shell.now[0]; m.orient(); E, C = {}, {}
    for f in m.f:
        for k in range(len(f)): a, b = f[k - 1], f[k]; E.setdefault(a, set()).add(b); E.setdefault(b, set()).add(a); C[frozenset((a, b))] = C.get(frozenset((a, b)), 0) + 1
    edge = {i for e, c in C.items() if c == 1 for i in e}; S = {}
    for k, f in enumerate(m.f): [S.setdefault(frozenset((f[x - 1], f[x])), []).append(k) for x in range(len(f))]
    for _ in range(times):
        bad, FN = set(), []
        for f in m.f: P = [m.v[i] for i in f]; n = np.cross(P[1] - P[0], P[2] - P[0]); FN.append(unit(n) if np.linalg.norm(n) > 1e-12 else V3(0, 0, 0))
        for k, (f, a) in enumerate(zip(m.f, m.a)):
            c = np.mean([m.v[i] for i in f], axis=0)
            if c[1] > up(4.84): continue
            if np.dot(FN[k], B.near(c, (a[2],) if a[2] in ("armL", "armR") else SKIN)[1]) < .30: bad |= set(f); continue
            if c[2] < -.10 and abs(c[0]) < .50 and up(3.0) < c[1] < up(4.4):      # the smooth lower back: no ledges between neighbours
                if min([1.0] + [float(np.dot(FN[k], FN[j])) for x in range(len(f)) for j in S[frozenset((f[x - 1], f[x]))] if j != k]) < .80: bad |= set(f)
        bad -= edge
        if not bad: break
        new = {i: lerp(m.v[i], np.mean([m.v[j] for j in E[i]], axis=0), .6) for i in bad}
        for i, p in new.items(): m.v[i] = p
    return m
def root(p): r = V3(abs(p[0]), p[1], p[2]) - SH; return 1.0 if .21 < float(np.dot(r, ARM_DIR)) < .34 and math.hypot(float(np.dot(r, UPV)), r[2]) < .33 else 0      # the ring of the sleeve at the armpit stays: without it one long face would run from the ribs to the sleeve's end
def follow(m):
    """Far levels: past the armpit every point of a sleeve goes with the arm. One point left behind on the ribs would tear the inner side open as soon as the arm hangs down."""
    arm = {s: [BONES.index(b + s) for b in ("arm", "fore", "hand")] for s in "LR"}
    for i in {i for f, a in zip(m.f, m.a) if a[2][:3] == "arm" and a[0] != "skin" for i in f}:
        p = m.v[i]; s = "L" if p[0] > 0 else "R"; t = float(np.dot(V3(abs(p[0]), p[1], p[2]) - SH, ARM_DIR)); want = .95 * smooth(.19, .28, t); have = float(sum(m.w[i][k] for k in arm[s]))
        if have < want: w = np.array(m.w[i], float) * (1 - want) / max(1 - have, 1e-6); w[arm[s]] = np.array([m.w[i][k] for k in arm[s]]) + 0.0; w[arm[s][0]] += want - have; m.w[i] = w / w.sum()
    return m
def room(m, least=.012, arm=None, times=2):
    """No face of the cloth cuts through the skin between its points. arm: only the sleeves, and there with more room (the app has no skin under the rest)."""
    B = shell.now[0]; tucked = getattr(m, "tucked", False); at = lambda p, a: B.near(p, (a[2], "hand" + a[2][3:]) if a[2] in ("armL", "armR") else SKIN)
    for _ in range(times):
        push = {}
        for f, a in zip(m.f, m.a):
            sl = a[2][:3] == "arm"
            if a[0] == "skin" or a[2] in ("skirt", "under_") or arm and not sl: continue
            h = arm if arm else least; X = [m.v[i] for i in f]
            if tucked and not sl and min(p[1] for p in X) < up(3.43): continue      # inside the trousers it lies on the skin
            for c, ix in [(np.mean(X, axis=0), f)] + ([((X[k] + X[k - 1]) / 2, (f[k], f[k - 1])) for k in range(len(f))] if arm else []):
                d = at(c, a)[2]
                if d < h:
                    for i in ix: push[i] = max(push.get(i, (0, a))[0], h - d + .002), a
        for i, (h, a) in push.items(): m.v[i] = m.v[i] + at(m.v[i], a)[1] * h
    return m
def wave(m, hem, amp, k=5, ph=.4, top=3.7):
    """The lower edge of loose cloth is never a clean ellipse."""
    arms = set(armpoints(m))
    for i, p in enumerate(m.v):
        s = smooth(top, hem, dn(p[1])) if i not in arms else 0
        if s > 0: a = math.atan2(p[2], p[0]); m.v[i] = p + V3(math.cos(a), 0, math.sin(a)) * amp * s * (math.sin(k * a + ph) + .5 * math.sin((k + 3) * a + 2.1 * ph))
    return m
def droop(m, hem, fn):
    """Curved hems: the lowest cloth moves down by fn(direction: 0 front, pi/2 its left, pi back)."""
    arms = set(armpoints(m))
    for i, p in enumerate(m.v):
        s = smooth(hem + .34, hem, dn(p[1])) if i not in arms else 0
        if s > 0: m.v[i] = p - V3(0, fn(abs(math.atan2(p[0], p[2]))) * s, 0)
    return m

# ---------- slicing ----------
def cut(m, g, other=None, snap=.36):
    """Slices the cloth so that edges lie exactly on g(point) = 0. Where g > 0 it is cut away, or kept with the attribute other(attr). Points near the line are moved onto it, so there are no slivers."""
    G = [float(g(p)) for p in m.v]; E = {(min(a, b), max(a, b)) for f in m.f for a, b in zip(f, f[1:] + f[:1])}
    def root(a, b):
        pa, pb, lo, hi, s = m.v[a], m.v[b], 0.0, 1.0, G[a] > 0
        for _ in range(14):
            t = (lo + hi) / 2
            if (g(lerp(pa, pb, t)) > 0) == s: lo = t
            else: hi = t
        return (lo + hi) / 2
    C = []
    for a, b in E:
        if G[a] * G[b] < 0: t = root(a, b); C.append((min(t, 1 - t), a if t < .5 else b, a, b, t))
    for k, v, a, b, t in sorted(C):
        if k < snap and G[a] and G[b]: p, w = lerp(m.v[a], m.v[b], t), lerp(m.w[a], m.w[b], t); m.v[v], m.w[v], G[v] = p, w, 0.0
    new, F_, A_ = {}, [], []
    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in new: t = root(*k); new[k] = m.vert(lerp(m.v[k[0]], m.v[k[1]], t), lerp(m.w[k[0]], m.w[k[1]], t))
        return new[k]
    for f, a in zip(m.f, m.a):
        s = [G[i] for i in f]
        if max(s) <= 0 and min(s) == 0 and max(s) == 0 and not any(s): s = [g(np.mean([m.v[i] for i in f], axis=0))] * len(f)
        if max(s) <= 0: F_.append(f); A_.append(a); continue
        if min(s) >= 0: (F_.append(f), A_.append(other(a))) if other else None; continue
        P, Q = [], []
        for i in range(len(f)):
            u, v = f[i], f[(i + 1) % len(f)]
            if s[i] <= 0: P.append(u)
            if s[i] >= 0: Q.append(u)
            if s[i] * s[(i + 1) % len(f)] < 0: c = mid(u, v); P.append(c); Q.append(c)
        if len(P) > 2: F_.append(tuple(P)); A_.append(a)
        if len(Q) > 2 and other: F_.append(tuple(Q)); A_.append(other(a))
    m.f, m.a = F_, A_; return m
def rims(m):
    """The open edges, each as a closed ring of point numbers: dict(neck, hem, L, R, armL, armR …) by where they lie."""
    m.orient(); D = {(a, b) for f in m.f for a, b in zip(f, f[1:] + f[:1])}; nxt = {}
    for a, b in D:
        if (b, a) not in D: nxt.setdefault(a, []).append(b)
    out, L = {}, []
    while nxt:
        a = next(iter(nxt)); r = [a]
        while True:
            c = nxt.get(r[-1])
            if not c: break
            b = c.pop()
            if not c: del nxt[r[-1]]
            if b == a: break
            r.append(b)
        if len(r) > 3: L.append(r)
    for r in L:
        c = np.mean([m.v[i] for i in r], axis=0); k = "L" if c[0] > .32 else "R" if c[0] < -.32 else "neck" if dn(c[1]) > 4.2 else "hem"
        if k not in out or len(r) > len(out[k]): out[k] = r
    return out
def even(P, n, closed=True, at=None):
    """n points evenly along a ring (or line) of points; at: the point the ring starts from (the tip of a V)."""
    P = [np.array(p, float) for p in P]
    if closed: k = int(np.argmin([np.linalg.norm(p - at) for p in P])) if at is not None else 0; P = P[k:] + P[:k] + [P[k]]
    L = np.r_[0, np.cumsum([np.linalg.norm(b - a) for a, b in zip(P, P[1:])])]; T = [L[-1] * i / (n if closed else n - 1) for i in range(n)]; X = np.array(P); return [np.array([np.interp(t, L, X[:, c]) for c in range(3)]) for t in T]
def soften(P, k=2, closed=True, fix=()):
    for _ in range(k): n = len(P); P = [p if i in fix or (not closed and i in (0, n - 1)) else (P[i - 1] + 2 * p + P[(i + 1) % n]) / 4 for i, p in enumerate(P)]
    return P
def clear(B, P, least, regs=SKIN):
    out = []
    for p in P: s, n, d, _ = B.near(p, regs); out.append(s + n * least if d < least else p)
    return out

# ---------- edges ----------
def tail(m, B, ring, rows, n=None, slot="top", rib=0.0, tone=1.0, reg=None, least=.012, shape=None, tones=None, own=False):
    """Goes on from an open edge with rings of its own: rows = [(how far on: along the arm or down, how far out)]. rib: ribs of that height."""
    P = [m.v[i] for i in ring]; c = np.mean(P, axis=0); sd = "L" if c[0] > .32 else "R" if c[0] < -.32 else ""; ax = unit(ARM_DIR * V3(1 if sd == "L" else -1, 1, 1)) if sd else V3(0, -1, 0); n = n or len(P); regs = ("arm" + sd, "hand" + sd) if sd else SKIN; reg = reg or ("arm" + sd if sd else "torso")
    if n != len(P): P = even(P, n)
    c = np.mean(P, axis=0); O = [unit(p - c - ax * np.dot(p - c, ax)) for p in P]; R = []
    for j, (al, out) in enumerate(rows):
        Q = [p + ax * al + o * (out + (rib * (1 if i % 2 else -1) if 0 < j < len(rows) - 1 else 0) + (shape(i / n, j) if shape else 0)) for i, (p, o) in enumerate(zip(P, O))]; Q = clear(B, Q, least, regs); Q = Q if sd or own or shell.now[1] else soften(Q, 3, fix={i for i, p in enumerate(Q) if p[2] > -.05 or abs(p[0]) > .26}); w = [m.w[i].copy() for i in ring] if own and n == len(ring) else [B.weights(p, regs) for p in Q]
        if sd and not own: k = np.mean(w, axis=0); w = [wmix(v, k, .6) for v in w]
        R.append(m.ring(Q, w))
    for j, (a, b) in enumerate(zip(R, R[1:])): m.bridge(a, b, slot=slot, reg=reg, tone=tones[j] if tones else tone)
    return R
def bind(m, B, P, rows, slot="top", reg="torso", closed=True, tone=1.0, into=None, least=.010, rib=0.0, base=None, on=SKIN):
    """A binding along the edge P: rows = [(how far beyond the edge, how high above it)]."""
    n = len(P); N = [B.near(p, on)[1] for p in P]; N = [unit(N[i - 1] * (closed or i > 0) + 2 * N[i] + N[(i + 1) % n] * (closed or i < n - 1)) for i in range(n)]; T = [unit(P[(i + 1) % n if closed else min(i + 1, n - 1)] - P[i - 1 if closed else max(i - 1, 0)]) for i in range(n)]
    D = [unit(np.cross(N[i], T[i])) for i in range(n)]; c = np.mean(P, axis=0) if into is None else np.array(into, float); D = [-d for d in D] if sum(np.dot(d, c - p) for d, p in zip(D, P)) < 0 else D; R = []
    for j, (d, h) in enumerate(rows):
        Q = clear(B, [p + e * d + k * (h + (rib * (1 if i % 2 else -1) if 0 < j < len(rows) - 1 else 0)) for i, (p, e, k) in enumerate(zip(P, D, N))], least)
        if base is not None and j == 0: Q = [np.array(base.find_nearest(Vector(q))[0]) + k * h for q, k in zip(Q, N)]
        R.append(m.ring(Q, wt(B, Q)))
    for a, b in zip(R, R[1:]): m.bridge(a, b, closed=closed, slot=slot, reg=reg, tone=tone)
    return R
def frill(m, B, P, wide, waves, high=.020, slot="top", reg="torso", closed=True, into=None, up_=.016, away=False, q=0):
    """A gathered strip along P: flat where it is sewn on, waves at its free edge."""
    tr = m.bvh()
    n = len(P); N = [B.near(p, SKIN)[1] for p in P]; T = [unit(P[(i + 1) % n if closed else min(i + 1, n - 1)] - P[i - 1 if closed else max(i - 1, 0)]) for i in range(n)]; D = [unit(np.cross(N[i], T[i])) for i in range(n)]; c = np.mean(P, axis=0) if into is None else np.array(into, float)
    if (sum(np.dot(d, c - p) for d, p in zip(D, P)) < 0) != away: D = [-d for d in D]
    for _ in range(7): D = [unit(D[i - 1] + 2 * D[i] + D[(i + 1) % n]) for i in range(n)] if closed else D
    R = []; w = F(wide)
    for k, (d, h, v) in enumerate(((-.10, .3, 0), (.10, 1.0, .25), (.55, 1.25, .75), (1.0, 1.0, 1.25)) + ((.985, .45, 1.25),) * (q == 0)):
        Q = [p + D[i] * w(i / n) * d + N[i] * (up_ * h + high * v * math.sin(TAU * waves * i / n)) + T[i] * high * .22 * v * math.cos(TAU * waves * i / n) for i, p in enumerate(P)]; Q = outside(tr, clear(B, Q, .012), (.004, .012, .012, .012, .004)[k]) if q == 0 else outside(tr, clear(B, Q, .012), .004) if k == 0 else clearof(tr, Q, .036); R.append(m.ring(Q, wt(B, Q)))
    for k, (a, b) in enumerate(zip(R, R[1:])): m.bridge(a, b, closed=closed, slot=slot, reg=reg, tone=1.0)
    return R

# ---------- collars ----------
def neckring(m, B, rows, n, slot="top", rib=0.0, reg="collar", gap=0, tone=1.0, back=0.0, tones=None, arc=0):
    """A collar round the neck, closed or (gap) open in front: rows = [(height over the foot of the neck, distance from the skin)], numbers or functions of the angle from the front."""
    A = [lerp(-arc, arc, i / n) for i in range(n + 1)] if arc else [TAU * i / n for i in range(n)] if not gap else [lerp(gap, TAU - gap, i / n) for i in range(n + 1)]; fr = lambda a: min(abs(a), TAU - abs(a)); R = []
    for j, (h, o) in enumerate(rows): h, o = F(h), F(o); P = [B.neck(a, h(fr(a)) + back * smooth(1.2, 2.6, fr(a)), o(fr(a)) + (rib * (1 if i % 2 else -1) if 0 < j < len(rows) - 1 else 0)) for i, a in enumerate(A)]; R.append(m.ring(P, wt(B, P)))
    for j, (a, b) in enumerate(zip(R, R[1:])): m.bridge(a, b, closed=not (gap or arc), slot=slot, reg=reg, tone=tones[j] if tones else tone)
    return R
def ends_at(m, B, q, h=-.004):
    """Under a collar with a stand the cloth stops at height h over the foot of the neck."""
    if q < 2: cut(m, lambda p: p[1] - B.neck(math.atan2(p[0], p[2] + .01), h)[1] if abs(p[0]) < .34 and p[1] > 4.6 else -1)
    return m
def crew(m, B, q, wide=.215, front=.045, back=.018, w=.052, high=.017, slot="top", rib=.0, n=34, tone=RIB, pw=2.8):
    """A round neck: the cloth is cut out and gets a knitted band of width w."""
    if q > 1: return
    cut(m, dip(B, wide, front, back, pw)); bound(m, B, q, (n, 18), slot=slot, tone=tone, rib=rib, rows=[(-w, -.004), (-w + .003, high * .95), (.006, high), (.014, high * .2), (.002, -.012)] if q == 0 else [(-w, .002), (0, high), (.008, -.010)])
def collar(m, B, q, gap=.06, stand=.118, fall=.114, tip=.125, at=.30, wide=.26, flare=.012, slot="top", spread=.0, n=None):
    """A shirt collar: a stand round the neck and two leaves folded over it. tip: how long the points are; at, wide: where and how broad; spread: how far the leaves lean outwards."""
    ends_at(m, B, q); n = n or (22 if q == 0 else 12); fr = lambda a: min(a, TAU - a); A = [lerp(gap, TAU - gap, i / n) for i in range(n + 1)]; s_ = 1 if q == 0 else .3; pt = lambda a: tip * gauss(fr(a) - at, wide); side = lambda a: gauss(fr(a) - 1.55, .55); R = []
    rows = [(-.060, .010, 0), (.05, .024, 0), (stand, .030, 0), (stand + .012, .042, 0), (stand - .002, .053, 0), (stand - .52 * fall, .062, .35), (stand - fall, .066, 1), (stand - fall + .006, .050, 1)] if q == 0 else [(-.060, .010, 0), (stand + .010, .034, 0), (stand - .002, .053, 0), (stand - fall, .066, 1)]
    rad = lambda p: math.hypot(p[0], p[2] + .01); foot = [rad(B.neck(a, .05, .024)) + .16 for a in A]
    for j, (h, o, k) in enumerate(rows):
        P = [B.neck(a, h * (1 - .25 * smooth(.9, 0, fr(a))) - pt(a) * k + .034 * side(a) * k * s_, o + flare * k + spread * k * gauss(fr(a) - at, .5) - .020 * side(a) * (k > 0) * s_) for a in A]
        if j == 0: P = [p if rad(p) < f else V3(p[0] * f / rad(p), p[1], (p[2] + .01) * f / rad(p) - .01) for p, f in zip(P, foot)]      # below the foot of the neck the body's radius jumps out to the shoulder; the hidden foot of the collar must not follow it through the cloth
        R.append(m.ring(P, wt(B, P)))
    for a, b in zip(R, R[1:]): m.bridge(a, b, closed=False, slot=slot, reg="collar")
    return R
def far_collar(m, B, q, rows, slot="top", n=(10, 6), dip=.0, gap=0.0):
    """From afar: a collar in one piece."""
    k = n[q - 2]; R = []; fr = lambda a: min(a, TAU - a); dip *= (1, .35)[q - 2]; rows = [(h, o + (.024 if q == 3 and j == len(rows) - 1 and len(rows) > 2 - (q == 3) and o > .06 else 0)) for j, (h, o) in enumerate(rows)]
    for h, o in rows: P = [B.neck(a, h - dip * gauss(fr(a), .4), o) for a in (TAU * i / k if not gap else lerp(gap, TAU - gap, i / (k - 1)) for i in range(k))]; R.append(m.ring(P, wt(B, P)))
    for a, b in zip(R, R[1:]): m.bridge(a, b, closed=not gap, slot=slot, reg="collar")
_WALK = {}
def down(B, t, s, off):
    """A point on the skin s away from the foot of the neck in direction t, walking down over chest, shoulder or back."""
    k = round(wrap_(t), 4)
    if k not in _WALK: P = [np.mean([B.neck(t + e, .03 - .01 * i, 0) for e in (-.18, -.09, 0, .09, .18)], axis=0) for i in range(3, 44)]; L = np.cumsum([0] + [min(.06, np.linalg.norm(b - a)) for a, b in zip(P, P[1:])]); _WALK[k] = (L, np.array(P))
    L, X = _WALK[k]; p = np.array([np.interp(s, L, X[:, c]) for c in range(3)]) if s >= 0 else B.neck(t, -s, 0); q, n, d, _ = B.near(p, SKIN); return q + n * off

# ---------- details ----------
def stud(m, p, n, r=.022, w=None, slot="button", reg="torso", k=6, q=0):
    """A small button: a flat dome; at level 1 a little pyramid."""
    if reg == "torso" and p[1] < up(4.14): reg = "under"      # the lower buttons go under a jacket: figure.js moves their points one by one and would pull them out of shape in a narrow opening
    if q: x = unit(np.cross(V3(0, 1, .01), n)); y = np.cross(n, x); c = m.vert(p + n * .022, w); R = m.ring([p + (x * math.cos(a) + y * math.sin(a)) * r - n * .002 for a in [TAU * i / 5 for i in range(5)]], w); [m.face((R[i], R[(i + 1) % 5], c), slot=slot, reg=reg) for i in range(5)]; return
    x = unit(np.cross(V3(0, 1, .01), n)); y = np.cross(n, x); k = 8 if r > .03 else 7; c = m.vert(p + n * .024, w); R = m.ring([p + (x * math.cos(a) + y * math.sin(a)) * r * 1.05 + n * .005 for a in [TAU * i / k for i in range(k)]], w); [m.face((R[i], R[(i + 1) % k], c), slot=slot, reg=reg) for i in range(k)]
def hits(tree, P, z=1, off=.0):
    """Points (x, y) of a drawing laid on the front (z = 1) or the back (-1) of the cloth. -> places, normals"""
    A, N = [], []
    for x, y in [(p[0], p[1]) for p in P]:
        h = tree.ray_cast(Vector((x, y, 2.0 * z)), Vector((0, 0, -z)))
        if h[0] is None: h = tree.find_nearest(Vector((x, y, .3 * z)))
        n = np.array(h[1]); n = -n if n[2] * z < 0 else n; A.append(np.array(h[0]) + n * off); N.append(n)
    return A, N
def seat(tree, x, y, r=.022, z=1):
    """Where a button sits: on the highest spot under it, facing the way the cloth faces there on average."""
    A, N = hits(tree, [(x, y), (x - r, y), (x + r, y), (x, y - r), (x, y + r)], z); n = unit(np.mean(N, axis=0)); return A[0] + n * max([0.004] + [float(np.dot(a - A[0], n)) for a in A]), n
def strip(m, B, tree, P, w, z=1, h=.010, slot="top", reg="torso", tone=1.0, off=.002, n=None):
    """A flat strip on the cloth along a drawn line."""
    if n: P = [(p[0], p[1]) for p in even([V3(x, y, 0) for x, y in P], n, closed=False)]
    return lay(m, B, tree, P, w, z, h, slot, reg, tone, off)
def lay(m, B, tree, P, w, z=1, h=.010, slot="top", reg="torso", tone=1.0, off=.002):
    """The body of a strip: left edge, right edge and the way over it, each point set down on the cloth by itself."""
    k = len(P); L, R = [], []; w, hh = F(w), F(h); H = [hh(i / (k - 1)) for i in range(k)]
    for i in range(k): d = unit(V3(P[min(i + 1, k - 1)][0], P[min(i + 1, k - 1)][1], 0) - V3(P[max(i - 1, 0)][0], P[max(i - 1, 0)][1], 0)); e = V3(-d[1], d[0], 0) * w(i / (k - 1)) / 2; L.append((P[i][0] + e[0], P[i][1] + e[1])); R.append((P[i][0] - e[0], P[i][1] - e[1]))
    (A, Na), (C, Nc) = hits(tree, L, z), hits(tree, R, z); W1, W2 = wt(B, A), wt(B, C); r = [m.ring([a - m_ * .006 for a, m_ in zip(A, Na)], W1), m.ring([lerp(a, c, .06) + m_ * (h + off) for a, c, m_, h in zip(A, C, Na, H)], W1), m.ring([lerp(c, a, .06) + m_ * (h + off) for a, c, m_, h in zip(A, C, Nc, H)], W2), m.ring([c - m_ * .006 for c, m_ in zip(C, Nc)], W2)]
    for a, b in zip(r, r[1:]): m.bridge(a, b, closed=False, slot=slot, reg=reg, tone=tone)
    return m
def patch(m, B, tree, corners, nx=4, ny=3, z=1, off=.015, slot="top", reg="torso", tone=1.02, puff=.0, lip=.0):
    """A pocket or panel sewn on: corners (x, y) = bottom left, bottom right, top right, top left; its edge goes down to the cloth. puff: stands off in the middle."""
    a, b, c, d = [np.array(p, float) for p in corners]; G = []
    for j in range(ny + 1): v = j / ny; A, N = hits(tree, [tuple(lerp(lerp(a, b, i / nx), lerp(d, c, i / nx), v)) for i in range(nx + 1)], z); G.append([p + n * (off + puff * math.sin(pi * i / nx) * math.sin(pi * min(1, .25 + v * .75)) + (lip if j == ny else 0)) for i, (p, n) in enumerate(zip(A, N))])
    edge = lambda P: m.ring(P, wt(B, P)); R = [edge(r) for r in G]
    for x, y in zip(R, R[1:]): m.bridge(x, y, closed=False, slot=slot, reg=reg, tone=tone)
    rim = [G[0][i] for i in range(nx + 1)] + [G[j][nx] for j in range(1, ny + 1)] + [G[ny][i] for i in range(nx - 1, -1, -1)] + [G[j][0] for j in range(ny - 1, 0, -1)]; ids = [R[0][i] for i in range(nx + 1)] + [R[j][nx] for j in range(1, ny + 1)] + [R[ny][i] for i in range(nx - 1, -1, -1)] + [R[j][0] for j in range(ny - 1, 0, -1)]
    A, N = hits(tree, [(p[0], p[1]) for p in rim], z, -.002); low = edge(A); m.bridge(low, ids, slot=slot, reg=reg, tone=.93); return G
def placket(m, B, q, y1, y0, w=.085, buttons=7, x=0.0, slot="top", bslot="button", tone=1.03, r=.022, first=.06):
    """The strip with the buttons down the front, from height y1 to y0 (real heights)."""
    t = m.bvh(); n = max(6, min(19, int((y1 - y0) / .10) + 2)) if q == 0 else 7; lay(m, B, t, [(x, y) for y in np.linspace(y1, y0, n)], w, 1, .011, slot, "torso", tone, .002 if q == 0 else .018)
    if buttons:
        t = m.bvh()
        for y in np.linspace(y1 - first, y0 + .10, buttons): p, n_ = seat(t, x, y, r); stud(m, p, n_, r * (1 + .3 * q), B.weights(p, SKIN), bslot, q=q)
def app_zone(B):
    """The zones of the skin as build.py cuts them: "collar" ends a little under the foot of the neck."""
    if not hasattr(B, "_az"):
        f = lambda c: B.neck(math.atan2(c[0], c[2] + .01), -.045)[1]; B._az = [("neck" if c[1] > f(c) else "collar") if z in ("neck", "collar") and abs(c[0]) < .5 else z for z, c in zip(B.zone, B.C)]
    return B._az
def bare(m, B, q, g=None, arms=False, most=(280, 72, 46, 26)):
    """The skin a neckline shows. The app has none for the chest, and the shoulders of the body would come through the cloth as soon as an arm goes up: so the garment brings its own piece of skin and hides the zone "collar" (arms: the zone "uparmA" as well, for straps and wide armholes).
    g: the function of the cut. Under the cloth the piece sinks away; round the foot of the neck and on the upper arm it runs on a little under the skin of the body."""
    m.own = "arms" if arms else "neck"
    if q > 1 and g is None or q > 2 and not arms: return m      # (level 3 cuts no necklines)
    r = dip(B, .205, .05, .03); foot = lambda p: p[1] - B.neck(math.atan2(p[0], p[2] + .01), 0)[1]; val = lambda p: float(max(g(p) if g else -9, r(p) if p[1] > 4.4 else -9)); Z = app_zone(B); margin = (.10 if q == 1 else .12 + .03 * (q > 0)) if arms else .22 + .03 * (q > 0)
    def want(i, z): return z in ("chest", "collar") or z == "neck" and foot(B.C[i]) < (.08 if q else .10 if B.C[i][2] > 0 else .03) or arms and q > 1 and (z == "uparmA" or z == "uparmB" and arm_at(B.C[i])[0] < .64) or arms and q < 2 and z == "uparmA" and arm_at(B.C[i])[0] < .32
    f = [B.F[i] for i, z in enumerate(Z) if want(i, z) and max(val(B.V[j]) for j in B.F[i]) > -margin]
    if not f: return m
    if not hasattr(B, "_nn"): B._nn = np.array(B.as_mesh().orient().normals())
    u = sorted({i for t in f for i in t}); at = {j: i for i, j in enumerate(u)}; s = Mesh(); s.v = [B.V[i].copy() for i in u]; s.w = [B.W[i].copy() for i in u]; s.f = [tuple(at[i] for i in t) for t in f]; s.a = [("skin", 1.0, "torso")] * len(f)
    if sum(len(t) - 2 for t in f) > most[q]: s = fewer(s, most[q], keep=lambda p: ((.8 if q == 0 else .55) if .46 < abs(p[0]) < .86 and p[1] > 4.3 or p[1] > 4.5 and abs(p[0]) < .30 else .30) if arms and q < 2 else (1.0 if q == 0 and p[2] > 0 else .8) if p[1] > 4.5 and abs(p[0]) < .30 or arms and abs(p[0]) > .8 else 0); s.w = [B.weights(p) for p in s.v]
    s.v = [np.array(B.near(p)[0]) for p in s.v]; X = B.V[u]; NN = B._nn[u]; NN = NN * np.sign((NN * (X - X.mean(axis=0) * V3(0, 1, 0))).sum() or 1); o = len(m.v); m.nn = getattr(m, "nn", {}); d = .007 if q == 0 else .010
    for i, p in enumerate(s.v):
        n = NN[int(np.argmin(np.linalg.norm(X - p, axis=1)))]; k = ((.020, .068, .034, .034) if arms else (.030, .052, .060, .065))[q] * (smooth(-.02, -.8 * margin, val(p)) if q != 1 else smooth(.0, -.5 * margin, val(p))) + (d * (smooth(-.056, -.034, foot(p)) if q == 0 else smooth(-.01, .03, foot(p))) if p[1] > 4.5 and abs(p[0]) < .34 else 0)
        if arms and abs(p[0]) > .55: k += 0 if q < 2 else .003
        s.v[i] = p - n * k; m.nn[o + i] = n
    # (core.py knows six regions only and turns unknown ones into "body"; a jacket never covers the region "leg" of a top)
    s.a = [("skin", 1.0, "leg_" if abs(x) < .46 or not arms else "armL" if x > 0 else "armR") for x in (float(np.mean([s.v[i][0] for i in f])) for f in s.f)]
    m.add(s); return m
def plain(w):
    """Weights in steps of 1/51, at most four, adding up to 1."""
    o = np.argsort(-w)[:4]; k = w[o] / max(w[o].sum(), 1e-9) * 51; f = np.floor(k); r = int(round(51 - f.sum())); f[np.argsort(-(k - f))[:r]] += 1; out = np.zeros_like(w); out[o] = f / 51; return out
RAYS = [unit(V3(math.sin(i * 2.39996) * math.sqrt(1 - (1 - 2 * (i + .5) / 40) ** 2), 1 - 2 * (i + .5) / 40, math.cos(i * 2.39996) * math.sqrt(1 - (1 - 2 * (i + .5) / 40) ** 2))) for i in range(40)]
def unseen(m, B, far=.32):
    """Leaves out the faces nobody can see: cloth under a collar, a hood, a pocket or a cuff, the backs of strips. A face stays as soon as one free line leads out from it."""
    side = lambda a: a[2][:4] if a[2][:3] == "arm" else "body"; occ = {}
    for sd in {side(a) for a in m.a}: t = Mesh(); t.v = m.v; t.f = [f for f, a in zip(m.f, m.a) if side(a) == sd and a[2] not in ("skirt", "under_")]; t.a = [("top", 1.0, "")] * len(t.f); occ[sd] = t.bvh() if t.f else None
    skin = B.tree(SKIN)[0]; keep = []
    for f, a in zip(m.f, m.a):
        if a[0] == "skin" or a[2] in ("skirt", "under_") or not occ[side(a)]: keep.append(True); continue
        P = [m.v[i] for i in f]; c = np.mean(P, axis=0); n = np.cross(P[1] - P[0], P[2] - P[0]); n = unit(n) if np.linalg.norm(n) > 1e-12 else V3(0, 1, 0); D = sorted(RAYS, key=lambda d: -float(np.dot(d, n))); seen = False
        for p in [c] + [lerp(c, x, .82) for x in P]:
            for d in D:
                e = float(np.dot(d, n))
                if abs(e) < .08: continue
                o = Vector(p + n * (.006 if e > 0 else -.006)); v = Vector(d)
                if occ[side(a)].ray_cast(o, v, far)[0] is None and skin.ray_cast(o, v, far)[0] is None: seen = True; break
            if seen: break
        keep.append(seen)
    E = {}
    for i, f in enumerate(m.f): [E.setdefault(frozenset((f[k - 1], f[k])), []).append(i) for k in range(len(f))]
    q = shell.now[1]; keep = [k or (abs(m.v[f[0]][0]) > .17 and m.v[f[0]][1] > up((4.40, 3.95)[q]) and a[2] == "torso") or q == 1 and g and a[2][:3] == "arm" for k, f, a, g in zip(keep, m.f, m.a, largest(m))]
    for _ in range(2 - q): keep = [k or any(keep[j] for x in range(len(f)) for j in E[frozenset((f[x - 1], f[x]))]) for k, f in zip(keep, m.f)]      # and the row next to it, so that no hole opens when a collar moves
    m.f, m.a = [f for f, k in zip(m.f, keep) if k], [a for a, k in zip(m.a, keep) if k]; return m
def largest(m):
    """For every face: does it belong to the largest connected piece of cloth?"""
    up_ = list(range(len(m.v)))
    def find(i):
        while up_[i] != i: up_[i] = up_[up_[i]]; i = up_[i]
        return i
    for f in m.f: [up_.__setitem__(find(i), find(f[0])) for i in f[1:]]
    c = {}; own = [find(f[0]) for f in m.f]; [c.__setitem__(o, c.get(o, 0) + (a[0] != "skin" and a[2] != "skirt")) for o, a in zip(own, m.a)]; big = max(c, key=c.get); return [o == big for o in own]
def sewn(m, B, ring, rows, slot, tone, into, on=SKIN):
    """Level 1: the binding is sewn on last, along the edge the simplified cloth really has, so that no gap opens between them."""
    t = Mesh(); t.v, t.w = m.v, m.w; ks = [k for k, b in enumerate(largest(m)) if b]; t.f, t.a = [m.f[k] for k in ks], [m.a[k] for k in ks]; R = rims(t)
    if ring not in R: return
    X = [np.array(m.v[i]) for i in R[ring]]; j = min((k for k in range(len(X)) if X[k][2] > 0), key=lambda k: X[k][1]); u, v = unit(X[j] - X[j - 1]), unit(X[(j + 1) % len(X)] - X[j])
    for i, p in zip(R[ring], clear(B, soften(X, 2, fix=(j,) if np.dot(u, v) < .55 else ()), .018)):      # the edge of the cloth itself runs smoothly, unless a face turned over
        ks = [k for k, f in enumerate(m.f) if i in f and m.a[k][0] != "skin"]; nr = lambda: [np.cross(np.asarray(m.v[m.f[k][1]]) - m.v[m.f[k][0]], np.asarray(m.v[m.f[k][2]]) - m.v[m.f[k][0]]) for k in ks]; sk = [B.near(np.mean([m.v[x] for x in m.f[k]], axis=0), SKIN)[1] for k in ks]; ok = lambda: [float(np.dot(a, b)) / (np.linalg.norm(a) or 1) for a, b in zip(nr(), sk)]; n0, old = ok(), m.v[i]
        for h in (1, .5, .25, 0):
            m.v[i] = lerp(np.asarray(old), p, h)
            if all(b > min(.4, a - .02) for a, b in zip(n0, ok())): break
    P = []
    for i in R[ring]:
        if not P or np.linalg.norm(m.v[i] - P[-1]) > .035: P.append(np.array(m.v[i]))
    if on is TRUNK_: P = even(P, 30)      # (the sundress: figure.js lays the skin of the arm under the points of the cloth, so the edge needs some)
    bind(m, B, P, rows, slot, tone=tone, into=into, base=t.bvh(), on=on)
def snug(m, B, y0, y1, most=(.016, .026, .038, .046)):
    """Straps and the edge of a bodice lie close: from height y0 to y1 the cloth comes down to `most` from the skin and moves exactly as the skin under it does."""
    k = most[shell.now[1]]
    for i, p in enumerate(m.v):
        t = smooth(y0, y1, dn(p[1]))
        if t > 0: s, n, d, _ = B.near(p, SKIN); m.v[i] = s + n * lerp(d, min(d, k), t); m.w[i] = wmix(m.w[i], B.weights(p, SKIN), t)
    return m
def cap(m, most, keep=None, floor=0):
    """Not more than `most` triangles. The skin stays as it is; floor > 0: only the cloth itself (the largest connected piece) gives way, down to that share of its faces, collars, strips and buttons stay whole."""
    n = sum(len(f) - 2 for f in m.f)
    if n <= most: return m
    give = [a[0] != "skin" for a in m.a]
    if floor:
        big = largest(m); give = [g and b for g, b in zip(give, big)]
    C, S = Mesh(), Mesh()
    for t, w in ((C, True), (S, False)): ks = [k for k, g in enumerate(give) if g == w]; u = sorted({i for k in ks for i in m.f[k]}); at = {j: i for i, j in enumerate(u)}; t.v = [m.v[i] for i in u]; t.w = [m.w[i] for i in u]; t.f = [tuple(at[i] for i in m.f[k]) for k in ks]; t.a = [m.a[k] for k in ks]; t.u = u
    e = {}; [e.__setitem__(frozenset((f[k - 1], f[k])), e.get(frozenset((f[k - 1], f[k])), 0) + 1) for f in C.f for k in range(len(f))]; edge = {tuple(np.round(C.v[i], 5)) for k, c in e.items() if c == 1 for i in k}; sl = {}; [sl.setdefault(i, set()).add(a[0]) for f, a in zip(C.f, C.a) for i in f]; edge |= {tuple(np.round(C.v[i], 5)) for i, k in sl.items() if len(k) > 1}; kp = (1.0 if floor else .7)
    nc = sum(len(f) - 2 for f in C.f); r = fewer(C, max(most - (n - nc), int(floor * nc)), keep=lambda p: kp if tuple(np.round(p, 5)) in edge else keep(p) if keep else 0); nn = getattr(m, "nn", {}); o = len(r.v); r.nn = {o + i: nn[j] for i, j in enumerate(S.u) if j in nn}; r.add(S) if S.f else None; r.own = getattr(m, "own", False); return r
def weld(m, B, d):
    """Far levels: two points of the cloth closer than d become one, if no edge, no seam of colour and no face suffers; a face that lies upside down (thinning folds one now and then) goes in the same way. Slivers and folded faces draw dark lines over the shoulder."""
    ks = [k for k, (a, b) in enumerate(zip(m.a, largest(m))) if b and a[0] != "skin" and a[2] in ("torso", "armL", "armR")]; E, kinds, at = {}, {}, {}; mine = set(ks)
    for k in ks:
        f = m.f[k]
        for x in range(len(f)): e = frozenset((f[x - 1], f[x])); E[e] = E.get(e, 0) + 1; kinds.setdefault(f[x], set()).add((m.a[k][0], m.a[k][1] == RIB)); at.setdefault(f[x], set()).add(k)
    for k, f in enumerate(m.f):
        if k not in mine: [kinds.setdefault(i, set()).add("other") for i in f]
    hard = {i for e, c in E.items() if c == 1 for i in e} | {i for i, k in kinds.items() if len(k) > 1 or getattr(m, "tucked", False) and m.v[i][1] < up(3.62)}; dead, gone = set(), set()
    def out(f):      # 1: the face looks away from the body, -1: upside down
        P = [np.asarray(m.v[i]) for i in f]; x = sum(np.cross(P[i] - P[0], P[i + 1] - P[0]) for i in range(1, len(P) - 1)); l = np.linalg.norm(x); return float(np.dot(x / l, B.near(np.mean(P, axis=0), SKIN)[1])) if l > 1e-7 else -1.0
    def join(a, b, least):
        if a in gone or b in gone or a in hard and b in hard: return False
        if a in hard: a, b = b, a      # a goes, b stays
        A, C = at[a] - dead, at[b] - dead; nb = lambda K, i: {j for k in K for j in m.f[k]} - {i}; both = A & C
        if len(both) != 2 or len({j for j in nb(A, a) & nb(C, b) if any({a, j} <= set(m.f[k]) and frozenset((a, j)) in E for k in A)}) > 4: return False
        old = {k: out(m.f[k]) for k in A | C}; p0, w0 = m.v[b], m.w[b]; new = {k: tuple(b if i == a else i for i in m.f[k]) for k in A - both}; drop = {k for k in both if len(m.f[k]) == 3}; quad = {k: tuple(i for i in m.f[k] if i != a) for k in both - drop}
        if b not in hard: m.v[b], m.w[b] = (np.asarray(m.v[a]) + m.v[b]) / 2, (np.asarray(m.w[a]) + m.w[b]) / 2
        if any(out(g) < min(least, old[k] - .05) for k, g in {**{k: m.f[k] for k in C - both}, **new, **quad}.items()): m.v[b], m.w[b] = p0, w0; return False
        for k, g in {**new, **quad}.items(): m.f[k] = g; at[b].add(k); [E.setdefault(frozenset((g[x - 1], g[x])), 2) for x in range(len(g))]
        dead.update(drop); gone.add(a); return True
    for _, (a, b) in sorted(((float(np.linalg.norm(np.asarray(m.v[a]) - m.v[b])), (a, b)) for a, b in (tuple(e) for e, c in E.items() if c == 2)), key=lambda t: t[0]):
        if np.linalg.norm(np.asarray(m.v[a]) - m.v[b]) > d: break
        if min(m.v[a][1], m.v[b][1]) > up(4.45): join(a, b, .45)
    bad = [k for k in ks if k not in dead and np.mean([m.v[i][1] for i in m.f[k]]) > up(3.70) and out(m.f[k]) < -.05]; left = 0
    for k in bad:
        if k in dead: continue
        f = m.f[k]; ok = any(l < lim and join(a, b, .0) for lim in (.13, .40) for l, a, b in sorted((float(np.linalg.norm(np.asarray(m.v[f[x - 1]]) - m.v[f[x]])), f[x - 1], f[x]) for x in range(len(f))))
        if not ok and np.linalg.norm(np.cross(np.asarray(m.v[f[1]]) - m.v[f[0]], np.asarray(m.v[f[2]]) - m.v[f[0]])) < .004 and any(E.get(frozenset((f[x - 1], f[x]))) == 1 for x in range(len(f))): dead.add(k); ok = True      # at an edge: the edge runs behind it
        left += not ok; (print("   weld: level", shell.now[1], "still upside down at", [round(float(x), 2) for x in (np.mean([m.v[i][0] for i in f]), dn(np.mean([m.v[i][1] for i in f])), np.mean([m.v[i][2] for i in f]))], "edges", [round(float(np.linalg.norm(np.asarray(m.v[f[x - 1]]) - m.v[f[x]])), 2) for x in range(len(f))], flush=True) if not ok else None)
    if bad: print("   weld:", len(bad), "faces upside down,", left, "left", flush=True)
    m.f, m.a = [f for k, f in enumerate(m.f) if k not in dead], [a for k, a in enumerate(m.a) if k not in dead]; return m
def under_arm(m, B, g, least=.012, times=10):
    """Without sleeves: when the arms hang, the skin at the front of the armpit bulges. There the cloth moves out until the body's own arm stays under it (level 1: a coarse face has no point where the bulge is)."""
    import clips; from mathutils.bvhtree import BVHTree
    goal = clips.CLIPS["idle"]["fn"](.1); I = [i for i in sorted({i for f, z in zip(B.F, app_zone(B)) if z == "uparmA" for i in f}) if B.V[i][1] > up(3.8) and g(B.V[i]) < .03]; ks = [k for k, a in enumerate(m.a) if a[0] != "skin" and a[2] == "torso"]; far = {}
    if not I: return m
    for mix in ({}, dict(fem=1), dict(masc=1, heavy=.9)):
        S = posed(B, B.shaped(B.V[I], B.W[I], mix), B.W[I], mix, goal)
        for _ in range(times):
            P, Wt = np.array(m.v), np.array(m.w); X = posed(B, B.shaped(P, Wt, mix), Wt, mix, goal); tr = BVHTree.FromPolygons([Vector(p) for p in X], [tuple(m.f[k]) for k in ks]); push = {}; N = m.normals()
            for p in S:
                h = tr.find_nearest(Vector(p), .2)
                if h[0] is None: continue
                d = float(np.dot(p - np.array(h[0]), np.array(h[1])))
                if d > -least and np.linalg.norm(np.cross(p - np.array(h[0]), np.array(h[1]))) < .05:
                    for i in m.f[ks[h[2]]]: push[i] = max(push.get(i, 0), d + least)
            if not push: break
            for i, h in push.items():
                h = min(h, .05 - far.get(i, 0)); far[i] = far.get(i, 0) + max(h, 0); m.v[i] = np.asarray(m.v[i]) + np.asarray(N[i]) * max(h, 0) * .7
    print("   armpit cover: most", round(max(far.values(), default=0), 3), flush=True); return m
def crisp(m):
    """Far levels fold an edge over in one step: there the outside and the inside get points of their own (same place), or the light on the edge is the average of both and makes a dark rim. No more triangles."""
    N = []; at = {}; nn = getattr(m, "nn", {})
    for k, f in enumerate(m.f):
        P = [np.asarray(m.v[i]) for i in f]; n = sum(np.cross(P[i] - P[0], P[i + 1] - P[0]) for i in range(1, len(P) - 1)); N.append(n / (np.linalg.norm(n) or 1)); [at.setdefault(i, []).append(k) for i in f]
    for i, ks in at.items():
        a, b = min(((x, y) for x in ks for y in ks), key=lambda c: float(np.dot(N[c[0]], N[c[1]])))
        if i in nn or np.dot(N[a], N[b]) > -.35: continue
        j = len(m.v); m.v.append(np.array(m.v[i])); m.w.append(np.array(m.w[i]))
        for k in ks:
            if np.dot(N[k], N[b]) > np.dot(N[k], N[a]): m.f[k] = tuple(j if x == i else x for x in m.f[k])
def rib_uv(p, a, c, mic):
    """Knitted bands: the weave is read along ONE row only, so every column of stitches becomes an upright rib, a whole number of them all the way round. (Near height 0 the patterns of figure.js have a gap: stripes, dots and hearts leave the band plain.)"""
    u, v = cloth_uv(p, a, c); arm = a[2][:3] == "arm"
    if mic == "rib": return round(u * (.995 if not arm else 1.035) * 1000) / 1000, round(v * 200) / 200
    at = min((2.72, 3.86) if arm else (3.15, 4.95), key=lambda x: abs(x - v)); k = {("knit", 2.72): .39, ("knit", 3.86): .52, ("knit", 3.15): .48, ("knit", 4.95): .27}.get((mic, at), .45); return round(u * k * 2000) / 2000, round((-.0106 + .01 * (v - at)) * 2000) / 2000
def posed(B, P, Wt, mix, goal, spread=0.0, normals=None):
    """Points of the shape `mix` in a pose, as figure.js moves them."""
    import rig
    L, hp, e = rig.solve(goal); JJ = B.joints(mix)
    for b, k in (("armL", 1), ("armR", -1)):
        if spread: c, s = math.cos(math.radians(spread * k)), math.sin(math.radians(spread * k)); L[b] = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ L[b]
    G, X = {"root": np.eye(3)}, {"root": V3(0, 0, 0)}
    for b in BONES[1:]: p = PARENT[b]; X[b] = X[p] + G[p] @ (JJ[b] - JJ[p]) + (hp if b == "hips" else 0); G[b] = G[p] @ L.get(b, np.eye(3))
    if normals is not None: N, Wt = np.asarray(normals, float), np.asarray(Wt); Z = sum(Wt[:, i:i + 1] * (N @ G[b].T) for i, b in enumerate(BONES)); return Z / np.maximum(np.linalg.norm(Z, axis=1), 1e-9)[:, None]      # directions instead of places: turned with the bones, as in the app
    P, Wt = np.asarray(P), np.asarray(Wt); out = np.zeros_like(P); [np.add(out, Wt[:, i:i + 1] * ((P - JJ[b]) @ G[b].T + X[b]), out=out) for i, b in enumerate(BONES)]; return out
def settle(m, B, times=16):
    """When the arms come down, no face at the armpit may turn inside out (from behind it was a black patch): there weights and places are evened out until none does."""
    import clips
    ks = [k for k, (f, a) in enumerate(zip(m.f, m.a)) if a[0] != "skin" and a[2] in ("torso", "armL", "armR") and all(.28 < abs(m.v[i][0]) < 1.1 and m.v[i][1] > up(3.9) for i in f)]; E, nb = {}, {}
    for k in ks:
        f = m.f[k]
        for x in range(len(f)): a, b = f[x - 1], f[x]; E.setdefault(frozenset((a, b)), []).append(k); nb.setdefault(a, set()).add(b); nb.setdefault(b, set()).add(a)
    adj = {k: [j for x in range(len(m.f[k])) for j in E[frozenset((m.f[k][x - 1], m.f[k][x]))] if j != k] for k in ks}; goal = clips.CLIPS["idle"]["fn"](0)
    def turn(X):
        N = {}
        for k in ks: P = [X[i] for i in m.f[k]]; c = sum(np.cross(P[i] - P[0], P[i + 1] - P[0]) for i in range(1, len(P) - 1)); N[k] = c / (np.linalg.norm(c) or 1)
        return {k: float(np.dot(N[k], unit(sum(N[j] for j in adj[k]) + 1e-9))) if adj[k] else 1.0 for k in ks}
    for t in range(times):
        P, Wt = np.array(m.v), np.array(m.w); r0 = turn(P); bad = set()
        for mix in ({}, dict(masc=1, heavy=.9), dict(fem=1), dict(kid=1, masc=.1)): r1 = turn(posed(B, B.shaped(P, Wt, mix), Wt, mix, goal)); bad |= {k for k in ks if r0[k] > .2 and r1[k] < -.05}
        if not bad: break
        go = {i for k in bad for i in m.f[k]}; go |= {j for i in go for j in nb[i]} if t > 5 else set(); new = {i: (lerp(P[i], P[list(nb[i])].mean(axis=0), .3), lerp(Wt[i], Wt[list(nb[i])].mean(axis=0), .6)) for i in go}
        for i, (p, w) in new.items(): m.v[i], m.w[i] = p, w
    if bad: print("   armpit: still", len(bad), "faces turn over", flush=True)
    return m
def behind_(m, B, d):
    """Levels 1 and 2: the few points at the seat stand off a little more, or the trousers come through between them when somebody sits down."""
    ids = {i for f, a in zip(m.f, m.a) if a[2] == "torso" and a[0] != "skin" for i in f}
    for i in ids: p = m.v[i]; w = smooth(-.02, -.13, p[2]) * smooth(up(3.80), up(3.45), p[1]); m.v[i] = p + unit(V3(p[0], 0, p[2] - .03)) * d * w; k = smooth(up(3.22), up(3.0), p[1]) * smooth(-.02, -.13, p[2]); m.w[i] = wmix(m.w[i], skirt_w(B, m.v[i]), k) if k > .02 else m.w[i]
def straight(m, B, N):
    """Levels 1 to 3: where a hem folds over, the light on a corner came from the average of outside and inside and made a dark wedge beside the neck. There the outer faces alone decide."""
    at = {}
    for f, a in zip(m.f, m.a):
        if a[0] == "skin": continue
        P = [np.asarray(m.v[i]) for i in f]; n = sum(np.cross(P[k] - P[0], P[k + 1] - P[0]) for k in range(1, len(P) - 1)); l = np.linalg.norm(n)
        if l > 1e-9: [at.setdefault(i, []).append((n, n / l)) for i in f]
    c = 0
    for i, F_ in at.items():
        b = B.near(m.v[i], SKIN)[1]; O = [(n, u) for n, u in F_ if float(np.dot(u, b)) > .25]
        if O and min(float(np.dot(N[i], u)) for _, u in O) < .45:
            s = unit(sum(n for n, _ in O))
            if min(float(np.dot(s, u)) for _, u in O) > min(float(np.dot(N[i], u)) for _, u in O): N[i] = s; c += 1
    return c
def done(m, hide, covers=("waist",), mats=None, sheet=("torso", "sleeve"), **meta):
    """The finished garment with what the app has to know about it."""
    B, q = shell.now; sk = any(a[2] == "skirt" for a in m.a)
    if "collar" not in hide:
        if not getattr(m, "own", False): bare(m, B, q)
        hide = tuple(hide) + ("collar",) + (("uparmA",) if m.own == "arms" else ())
    todo, arm_g = getattr(m, "todo", []), getattr(m, "arm_g", None); m.orient(); m = cap(m, ((9999, 600, 310, 192), (9999, 760, 350, 198))[sk][q] - 56 * len(todo), (lambda p, k=getattr(m, "tucked", False): 1.0 if k and p[1] < up(3.62) else root(p)) if q == 1 else None, (1, .60, .40, .30)[q]); (weld(m, B, (0, .070, .060, .060)[q]) if q and not arm_g else None); m.orient()
    if q in (1, 2) and not sk and not getattr(m, "tucked", False): behind_(m, B, (0, .012, .036)[q])
    if q: room(m, .012, .022, 3); follow(m)
    if any(a[2][:3] == "arm" and a[0] != "skin" for a in m.a): settle(m, B)
    if q == 1 and arm_g: under_arm(m, B, arm_g)
    for t in todo: sewn(m, B, *t)
    if todo: m.orient()
    if q in (1, 2): crisp(m)
    N = np.array(m.normals()); [N.__setitem__(i, n) for i, n in getattr(m, "nn", {}).items()]
    if q: straight(m, B, N)
    if q < 2: unseen(m, B)
    m.a = [(a, t if t in (RIB, EVEN) else 1.0 if r != "under_" and (abs(t - 1) < .13 or t <= .6) else round(t, 1), r) for a, t, r in m.a]
    m.v = [np.round(p * 32767 / 56) * 56 / 32767 for p in m.v]; m.w = [plain(w) for w in m.w]      # steps of half a millimetre, 2 % and 2 degrees: a quarter less to download
    mic = lambda a: ((mats or {}).get(a[0]) or SLOT[a[0]])[0]
    return m, dict(uv=lambda p, a, c: rib_uv(p, a, c, mic(a)) if a[1] == RIB else tuple(round(float(x) * 200) / 200 for x in cloth_uv(p, a, c)), sheet=lambda a: None if a[1] in (RIB, EVEN) or a[0] == "skin" else sheet[1] if a[2][:3] == "arm" else "skirt" if a[2] == "skirt" else None if a[2] not in ("torso", "under") else sheet[0],
        normals=np.round(N * 28) / 28, asis=True, meta=dict(hide=list(hide), **({"covers": list(covers)} if covers else {}), **({"mats": mats} if mats else {}), **meta))
TRUNK_ = ("torso", "neck"); TRUNK = ("chest", "belly", "hips"); LONG = ("uparmA", "uparmB", "forearmA")

# ---------- skirts ----------
def girth(B, y, a, drape=1.0):
    """How far the cloth lies from the middle at height y in direction a (0 = its left, pi/2 = front)."""
    k = ("g", round(y, 3), drape)
    if k not in B._h: P = B.hang(y, 0, drape, 36); o = V3(0, up(y), lerp(.03, -.05, smooth(4.6, 4.9, y))); B._h[k] = np.array([np.linalg.norm(p - o) for p in P])
    r = B._h[k]; x = (a / TAU * 36) % 36; i = int(x); return float(lerp(r[i % 36], r[(i + 1) % 36], x - i))
def skirt_w(B, p):
    """Weights of a skirt: the hips above, the legs below; the hem goes over to the shins, so it falls over the knees of a person who sits."""
    y = dn(p[1]); k = .97 * smooth(3.42, 2.60, y); s = smooth(-.24, .24, p[0]); d = smooth(2.40, 1.84, y) * (.45 + .16 * smooth(-.1, .3, p[2])); w = W(hips=1 - k, legL=k * s * (1 - d), shinL=k * s * d, legR=k * (1 - s) * (1 - d), shinR=k * (1 - s) * d); return w if y < 2.90 else wmix(w, B.weights(p, SKIN), smooth(2.90, 3.42, y))
def skirt(m, B, q, rows, n, folds=7, deep=.05, slot="top", ph=.3, lining=True, hem=.016, sway=.35):
    """A skirt that hangs from the waist: rows = [(pattern height, distance from the body, flare to the side, flare to front and back)] from above to below."""
    R, big = [], None; A = [TAU * i / n for i in range(n)]; y1, y0 = rows[0][0], rows[-1][0]
    for y, o, fx, fz in rows:
        r = [girth(B, y, a) for a in A]; big = r if big is None else [max(b * .995, c) for b, c in zip(big, r)]; k = (y1 - y) / (y1 - y0); P = []
        for a, b in zip(A, big): w = math.sin(folds * a + ph + sway * math.sin(2 * a)) * .72 + math.sin((folds + 2) * a + 1.3 * ph) * .28; e = b + o + FAR[q] * (1 - .5 * k) + deep * k * w * (1 - .75 * abs(math.cos(a)) ** 3 * smooth(2.2, 2.6, y)); P.append(V3(math.cos(a) * (e + fx), up(y) + .012 * gauss(wrap_(a + pi / 2), .5) * smooth(3.0, 3.4, y), .03 + math.sin(a) * (e + fz * (.55 if math.sin(a) > 0 else 1))))
        R.append(m.ring(P, [skirt_w(B, p) for p in P]))
    for a, b in zip(R, R[1:]): m.bridge(b, a, slot=slot, reg="skirt")
    if q < 2: L = [m.v[i] for i in R[-1]]; c = np.mean(L, axis=0); I = [p - unit((p - c) * V3(1, 0, 1)) * hem + V3(0, .004, 0) for p in L]; I = m.ring(I, [m.w[i].copy() for i in R[-1]]); m.bridge(R[-1], I, slot=slot, reg="skirt")
    if q < 2 and lining:      # closes the view up into the skirt
        k = max(1, n // 20); t = min(.9, .20 / max(.05, rows[-2][0] - y0)); I = range(0, n, k); C = (np.mean([m.v[i] for i in R[-1]], axis=0), np.mean([m.v[i] for i in R[-2]], axis=0)); P = [lerp(m.v[R[-1][i]], m.v[R[-2][i]], t) for i in I]; c = lerp(C[0], C[1], t); P = [p - unit((p - c) * V3(1, 0, 1)) * .022 for p in P]; r = m.ring(P, [wmix(m.w[R[-1][i]], m.w[R[-2][i]], t) for i in I]); m.face(tuple(r), slot=slot, reg="under_", tone=.56)      # just above the hem: when a person sits, nobody looks up to where the legs are left out
    return R

# necklines: functions that are positive where cloth is cut away
def dip(B, wide, front, back, pw=2.2):
    """A round neckline: half width at the shoulder, depth in front and at the back below the foot of the neck."""
    yc = B.neck(pi / 2, 0)[1] + .05; f0, b0 = B.neck(0, 0)[1], B.neck(pi, 0)[1]
    def g(p): b = lerp(yc - b0 + back, yc - f0 + front, smooth(-.12, .10, p[2])); return 1 - (abs(p[0]) / wide) ** pw - (max(0, yc - p[1]) / b) ** pw
    return g
def vee(B, wide, front, back=.02, bend=.85, x0=0.0):
    """A V: half width at the shoulder, depth of its tip; bend < 1 makes its sides a little hollow. x0: where the tip lies."""
    r = dip(B, wide, .02, back); yc = B.neck(pi / 2, 0)[1] + .05; y0 = B.neck(0, 0)[1] - front
    def g(p): k = (p[1] - y0) / (yc - y0); c = x0 * (1 - smooth(0, 1, k)); v = max(k, 0) ** bend - abs(p[0] - c) / wide + min(k, 0) * 3; return lerp(r(p), v, smooth(-.06, .08, p[2]))
    return g

def tails(front=.075, back=.115): return lambda a: front * gauss(a, .75) + back * gauss(pi - a, .85)

# ====================================================================== the garments ======================================================================
def lips(m, B, q, which="hem L R", thick=.014, deep=.036, tone=.97):
    """Every free edge gets a visible thickness: the cloth turns inwards."""
    if q > 1: return m
    E = rims(m)
    for k in which.split():
        if k in E: tail(m, B, E[k], [(0, 0), (.001, -thick)] if q == 0 else [(0, 0), (-deep * .6, -thick)], least=.004, own=True)
    return m
def rim(m, thick=.015, keep=None):
    """Like Mesh.hem, with the visible thickness only: every free edge, slits too, gets a narrow turned-in side."""
    n = len(m.f); m.hem(thick, .03, keep=keep); new = list(range(n, len(m.f))); drop = set(new[1::2]); m.f, m.a = [f for i, f in enumerate(m.f) if i not in drop], [a for i, a in enumerate(m.a) if i not in drop]; return m
def hemband(m, B, q, ring, high=.15, tight=.0, slot="top", tone=.95, gap=.012):
    """A knitted band that goes on from a hem or a sleeve and gathers it."""
    arm = abs(np.mean([m.v[i][0] for i in ring])) > .32; o = -tight; rows = [(-.040, o - .016), (-.022, o + gap * .9), (high, o + gap * .5), (high - .008, o - .016)] if q == 0 else [(-.02, o + .006), (high, o), (high * .6, o - .016)] if q == 1 else [(-.02, o + .004), (high, o)]
    return tail(m, B, ring, rows, slot=slot, tone=RIB, n=(min(len(ring), 38) if not arm else 18) if q == 0 else None, least=.034 if not arm else .014)
def necklace(m, n):
    """The edge of the neckline as n even points, starting from its lowest point in front (the tip of a V)."""
    P = [m.v[i] for i in rims(m)["neck"]]; return even(P, n, at=min((p for p in P if p[2] > 0), key=lambda p: p[1]))
def bound(m, B, q, n=(36, 18), rows=None, slot="top", tone=1.04, k=2, fix=(), ring="neck", rib=0.0):
    """A binding round the cut edge of a neckline or an armhole."""
    if q > 1: return
    R = rims(m)
    if ring not in R: return
    P = soften(necklace(m, n[q]) if ring == "neck" else even([m.v[i] for i in R[ring]], n[q]), k, fix=fix); c = np.mean(P, axis=0); r = max(np.linalg.norm(p - c) for p in P) + .06; B.lift(m, .018, only=lambda p: np.linalg.norm(p - c) < r); P = clear(B, P, .018)
    later(m, ring, rows or [(-.032, .002), (.004, .015), (.008, -.010)], slot, tone, None if ring == "neck" else c) if q else bind(m, B, P, rows or [(-.032, -.002), (-.029, .014), (.004, .016), (.012, .004), (.004, -.012)], slot, tone=tone, into=None if ring == "neck" else c, rib=rib)
def later(m, *what): m.todo = getattr(m, "todo", []) + [what]
def slit(y0, y1, w=.05, z0=.0):
    """Side slits: open from the hem (y1) up to y0 (pattern heights)."""
    a, b = up(y0), up(y1); return lambda p: w * (a - p[1]) / (a - b) - abs(p[2] - z0) if abs(p[0]) > .25 and p[1] < a + .1 and arm_at(p)[2] > .24 else -1
def cuff(m, B, q, ring, high=.17, loose=.0, slot="top", button=True, gap=.010):
    """A shirt cuff: a firm band with an edge, buttoned at the outside."""
    R = tail(m, B, ring, [(-.014, -loose - .012), (-.012, gap - loose), (high, gap * .8 - loose), (high - .006, -.014 - loose)] if q == 0 else [(-.02, .004 - loose), (high, gap * .7 - loose), (high * .5, -.012 - loose)] if q == 1 else [(-.02, .004 - loose), (high, -loose)], n=18 if q == 0 else None, slot=slot, least=.012)
    if q == 0 and button:
        c = np.mean([m.v[i] for i in R[2]], axis=0); P = [m.v[i] for i in R[2]]; i = max(range(len(P)), key=lambda i: abs(P[i][0]) - .6 * P[i][2]); p = P[i]; s = 1 if c[0] > 0 else -1; ax = ARM_DIR * V3(s, 1, 1); n = p - c; n = unit(n - ax * np.dot(n, ax)); stud(m, p + n * .002, n, .020, B.weights(p, SKIN), reg="arm" + ("L" if s > 0 else "R"))
    return R
def flat(m, B, tree, P, w, z=1, slot="top2", tone=1.0, off=.006, reg="torso", n=None):
    """Something printed or sewn on without height: one row of faces along a drawn line."""
    P = [(p[0], p[1]) for p in even([V3(x, y, 0) for x, y in P], n, closed=False)] if n else P; k = len(P); L, R = [], []; w = F(w)
    for i in range(k): d = unit(V3(*P[min(i + 1, k - 1)], 0) - V3(*P[max(i - 1, 0)], 0)); s = V3(-d[1], d[0], 0) * w(i / max(k - 1, 1)) / 2; L.append((P[i][0] + s[0], P[i][1] + s[1])); R.append((P[i][0] - s[0], P[i][1] - s[1]))
    a, b = (hits(tree, Q, z, off)[0] for Q in (L, R)); A, C = m.ring(a, wt(B, a)), m.ring(b, wt(B, b)); m.bridge(A, C, closed=False, slot=slot, reg=reg, tone=tone)
def behind(m, n0, side=9):
    """What was sewn on the back since face n0 (cables, a number, the back of a frill) is hidden by a jacket: it would stand out through it."""
    m.a = [(*t[:2], "under") if i >= n0 and np.mean([m.v[j][2] for j in f]) < -.04 or i >= n0 and min(abs(m.v[j][0]) for j in f) > side else t for i, (f, t) in enumerate(zip(m.f, m.a))]
def number(m, B, tree, text, c, h, z, slot="button", q=0):
    """A shirt number, drawn with strokes."""
    D = {"1": [[(.10, .74), (.34, .98)], [(.34, 1.0), (.34, .5), (.34, 0)]], "5": [[(.62, .94), (.10, .94)], [(.13, 1.0), (.08, .52)], [(.05, .53), (.24, .62), (.46, .60), (.61, .46), (.63, .28), (.52, .11), (.32, .05), (.12, .09), (.02, .20)]]}; w = .17 * h; x = -.76 * len(text) / 2 * h
    for ch in text:
        for S in D[ch]: flat(m, B, tree, [(c[0] + (x + a * h) * z, c[1] + (b - .5) * h) for a, b in S], w, z, slot, off=(.013 if z > 0 else .018) + .010 * q, n=max(3, int(4 + 9 * (len(S) - 2) / 7)))
        x += .76 * h * (.86 if ch == "1" else 1)
def plait(m, B, tree, x, y1, y0, turns, w=.050, wide=.040, z=1, per=5, slot="top"):
    """A cable of a knitted jumper: two thick strands wind round each other from height y1 to y0. x: where it runs (a function of the height)."""
    k = turns * per + 1; x = F(x)
    for sd in (0, 1):
        T = [pi * turns * i / (k - 1) + pi * sd for i in range(k)]; Y = np.linspace(y1, y0, k); A, N = hits(tree, [(x(y) + wide * math.sin(t), y) for y, t in zip(Y, T)], z); A = [a + n * (.012 + .013 * math.cos(t)) for a, n, t in zip(A, N, T)]; ribbon(m, A, N, w, slot, "torso", .017, 1.03, wt(B, A))
def ridge(m, B, tree, x, y1, y0, z=1, n=6, w=.034, slot="top"):
    """One raised rib of the knit."""
    x = F(x); strip(m, B, tree, [(x(y), y) for y in np.linspace(y1, y0, n)], w, z, .014, slot, tone=.99, off=.010)
def armrib(m, B, tree, side, a, d0=.10, d1=1.62, n=8, w=.034, h=.013):
    """A raised rib of the knit along a sleeve, at the angle a from its outer side."""
    ax = ARM_DIR * V3(side, 1, 1); u = UPV * V3(side, 1, 1); k = u * math.cos(a) + V3(0, 0, 1) * math.sin(a); c = SH * V3(side, 1, 1); A, N = [], []
    for d in np.linspace(d0, d1, n): o = c + ax * ua(d); x = tree.ray_cast(Vector(o + k * .8), Vector(-k)); p, f = np.array(x[0]), np.array(x[1]); A.append(p - k * .004); N.append(f if np.dot(f, k) > 0 else -f)
    ribbon(m, A, N, w, "top", "arm" + ("L" if side > 0 else "R"), h, 1.0, [B.weights(p, ("arm" + ("L" if side > 0 else "R"), "torso")) for p in A])
def extend(m, B, q, ring, rows):
    """The cloth goes on below a hem without a seam: rows = [(pattern height, distance from the body, flare to the side, flare to front and back)]."""
    P = [m.v[i] for i in ring]; A = [math.atan2(p[2] - .03, p[0]) for p in P]; y0 = dn(np.mean([p[1] for p in P])); R0 = [math.hypot(p[0], p[2] - .03) for p in P]; big = R0; prev = ring
    for k, (y, o, fx, fz) in enumerate(rows):
        big = [max(b, girth(B, y, a) + o + FAR[q] * .7) for a, b in zip(A, big)]; Q = [V3(math.cos(a) * (b + fx), up(y) + (p[1] - up(y0)) * .5 ** (k + 1), .03 + math.sin(a) * (b + fz)) for a, b, p in zip(A, big, P)]; r = m.ring(Q, [wmix(skirt_w(B, p), B.weights(p, SKIN), .85 * smooth(.08, .24, abs(p[0])) * smooth(2.50, 2.92, y)) for p in Q]); m.bridge(r, prev, slot=m.a[0][0], reg="torso"); prev = r      # (beside the thighs it goes with them: sitting down, they came through at the hip)
    return m
def over(B, x, a0, a1, n, off):
    """A line over the shoulder at distance x from the middle, from the front (angle a0) over the top to the back (a1); angles from straight ahead, upwards. -> places, normals"""
    c = V3(x, up(4.52), -.06); A, N = [], []
    for i in range(n): t = math.radians(lerp(a0, a1, i / (n - 1))); d = V3(0, math.sin(t), math.cos(t)); h = B.tree(SKIN)[0].ray_cast(Vector(c + d), Vector(-d)); p, nn = np.array(h[0]), np.array(h[1]); nn = nn if np.dot(nn, d) > 0 else -nn; A.append(p + nn * off); N.append(nn)
    return A, N
def pit(B): return B.neck(0, 0)[1]
def low(m, x=0.0, z=1):
    """The height of the hem in the middle of the front (z = 1) or the back."""
    return min(p[1] for p in m.v if abs(p[0] - x) < .10 and p[2] * z > 0 and p[1] > 2.2)

# ---------- shirts of jersey ----------
@part("top:tee")
def tee(B, q):
    """The plain T-shirt: a straight, easy cut, short wide sleeves, a ribbed collar."""
    m = shell(B, q, hem=3.0, sl=.76, body=((3.0, .084), (3.45, .070), (3.75, .062), (4.1, .042), (4.5, .022)), sleeve=((0, .014), (.4, .040), (.76, .062)), drape=.75)
    if q == 0: wave(m, 3.0, .012, 4); thin(m, 3.0, .76)
    crew(m, B, q); lips(m, B, q)
    return done(m, TRUNK + ("uparmA",))
@part("top:longsleeve")
def longsleeve(B, q):
    """A slim long-sleeved top: close to the body, sleeves that reach over the wrist and bunch there, a longer curved hem."""
    m = shell(B, q, hem=3.02, sl=1.98, body=((3.02, .062), (3.45, .036), (3.72, .032), (4.1, .026), (4.5, .018)), sleeve=((0, .010), (1.1, .020), (1.75, .024), (1.98, .014)), drape=.35)
    if q == 0: crumple(m, [(1.08, .16, .011, 7), (1.80, .16, .015, 9)], 1.1)
    droop(m, 3.02, lambda a: .055 * gauss(a, 1.0) + .06 * gauss(pi - a, 1.0)); crew(m, B, q, .200, .032, .010, .034, .014, n=36); lips(m, B, q, thick=.012)
    return done(m, TRUNK + LONG)
@part("top:henley")
def henley(B, q):
    """A soft long-sleeved shirt without a collar: a short row of buttons, the top one open, ribbed cuffs, shirt tails."""
    m = shell(B, q, hem=3.06, sl=1.86, body=((3.06, .078), (3.45, .054), (3.75, .050), (4.1, .036), (4.5, .020)), sleeve=((0, .012), (.5, .028), (1.1, .036), (1.7, .042), (1.86, .022)), drape=.6); droop(m, 3.06, tails(.07, .10)); y = pit(B)
    r = dip(B, .205, .030, .014); moon = lambda p: min(1 - (abs(p[0]) / .205) ** 2.6 - (max(0, y + .24 - p[1]) / .33) ** 2.6, -p[2] * 9) if p[1] > 4 else -1      # a half moon of the second colour inside the back of the neck
    if q < 3: cut(m, r); cut(m, moon, other=lambda a: ("top2", *a[1:]))
    if q == 0: crumple(m, [(1.08, .20, .014, 6), (1.66, .14, .012, 8)], 2.0); wave(m, 3.0, .008, 5)
    lips(m, B, q, "hem"); E = rims(m)
    for s in "LR": hemband(m, B, q, E[s], .10, tight=.004, gap=.010) if q < 3 else None
    bound(m, B, q, (44, 20), [(-.044, -.004), (-.040, .015), (.004, .016), (.010, .003), (.002, -.010)] if q == 0 else [(-.044, .002), (.004, .015), (.006, -.008)], "top2", tone=RIB, k=3)
    if q < 2: placket(m, B, q, y - .085, y - .52, .110, 0, tone=1.04)
    if q == 0:
        t = m.bvh()
        for d in (.15, .28, .41): p, n = seat(t, 0, y - d); stud(m, p, n, .023, B.weights(p, SKIN))
    return done(m, TRUNK + LONG)
@part("top:scoop")
def scoop(B, q):
    """A close-fitting top with a wide round neckline and very short sleeves."""
    m = shell(B, q, hem=3.03, sl=.56, body=((3.03, .066), (3.45, .034), (3.75, .028), (4.1, .026), (4.5, .018)), sleeve=((0, .010), (.3, .022), (.56, .032)), drape=.3); g = dip(B, .335, .27, .13, 2.3)
    if q < 3: cut(m, g)
    if q == 0: thin(m, 3.03, .56)
    droop(m, 3.03, lambda a: .03 * gauss(a, .9) + .03 * gauss(pi - a, .9)); lips(m, B, q, thick=.011); bound(m, B, q, (40, 18)); bare(m, B, q, g)
    return done(m, TRUNK + ("uparmA",))
@part("top:boat")
def boat(B, q):
    """A straight sailor's top: a wide, shallow neckline from shoulder to shoulder, sleeves that end below the elbow, small slits at the hem."""
    m = shell(B, q, hem=2.98, sl=1.46, body=((2.98, .082), (3.45, .062), (3.75, .054), (4.1, .040), (4.5, .022)), sleeve=((0, .012), (.5, .032), (1.1, .044), (1.46, .056)), drape=.8); g = dip(B, .43, .045, .075, 2.8)
    if q < 3: cut(m, g)
    if q == 0: cut(m, slit(3.12, 2.98, .035)); crumple(m, [(1.08, .20, .015, 6)], .3); rim(m, .013, keep=lambda p: dn(p[1]) > 4.4)
    else: lips(m, B, q)
    bound(m, B, q, (40, 18)); bare(m, B, q, g); return done(m, TRUNK + ("uparmA", "uparmB"))
@part("top:tank")
def tank(B, q):
    """A sleeveless top with broad straps, a deep round neckline and large armholes."""
    m = shell(B, q, hem=3.0, sl=0, body=((3.0, .078), (3.45, .054), (3.75, .046), (4.1, .034), (4.5, .018)), drape=.5); g = dip(B, .285, .27, .16, 2.4); y = up(4.72) + .03; h = lambda p: 1 - (abs(abs(p[0]) - .70) / .285) ** 2.3 - (max(0, y - p[1]) / .50) ** 2.3 if p[1] > 4 else -1; cut(m, g); cut(m, h); snug(m, B, 4.25, 4.52); m.arm_g = lambda p: max(g(p), h(p))
    if q == 0: wave(m, 3.0, .010, 5); thin(m, 3.0, 0)
    lips(m, B, q, "hem"); [bound(m, B, q, n, ring=r) for r, n in (("neck", (36, 18)), ("L", (28, 14)), ("R", (28, 14)))]; bare(m, B, q, lambda p: max(g(p), 1.2 * (1 - (max(0, .70 - abs(p[0])) / .285) ** 2.3 - (max(0, y - p[1]) / .50) ** 2.3) if p[1] > 4 and abs(p[0]) < .80 else -1, 1.0 if abs(p[0]) >= .80 else -1), arms=True, most=(560, 210, 130, 64))
    return done(m, TRUNK)
@part("top:raglan")
def raglan(B, q):
    """A baseball shirt: sleeves in a second colour that run up to the neck, three-quarter long, a curved hem."""
    m = shell(B, q, hem=3.06, sl=1.52, body=((3.06, .080), (3.45, .062), (3.75, .056), (4.1, .040), (4.5, .022)), sleeve=((0, .014), (.5, .036), (1.1, .048), (1.52, .060)), drape=.7); ya, yn = up(4.26), B.neck(pi / 2, 0)[1]; droop(m, 3.06, tails(.09, .11))
    line = lambda p: abs(p[0]) - (lerp(.590, .175, max(0, min(1.2, (p[1] - ya) / (yn - ya))) ** .85) if p[1] > ya else .600 + .5 * (ya - p[1]))
    if q == 0: crumple(m, [(1.08, .20, .014, 6)], .8); wave(m, 3.0, .009, 5)
    cut(m, line, other=lambda a: ("acc", a[1], a[2]))      # (last, or the thinning would nibble at the seam)
    crew(m, B, q, .205, .030, .014, .042, slot="acc"); lips(m, B, q); m.a = [("acc", *a[1:]) if a[2][:3] == "arm" and min(abs(m.v[i][0]) for i in f) > .70 else a for f, a in zip(m.f, m.a)]
    return done(m, TRUNK + ("uparmA", "uparmB"), mats={"acc": ["cotton", .88]})
@part("top:jersey")
def jersey(B, q):
    """A football shirt: wide and long, a V-neck and sleeve ends in the second colour, a number on the chest and a big one on the back."""
    m = shell(B, q, hem=2.95, sl=.88, body=((2.95, .098 - .012 * (q == 0)), (3.45, .086 - .006 * (q == 0)), (3.75, .078), (4.1, .056), (4.5, .030)), sleeve=((0, .016), (.4, .050), (.88, .088)), drape=.95); g = vee(B, .235, .20, .03, .95)
    if q < 3: cut(m, g)
    if q == 0: wave(m, 2.95, .012, 4); thin(m, 2.95, .88, back=False)
    if q < 3: side = lambda p: .075 - abs(p[2] - .02) if abs(p[0]) > .30 and p[1] < up(4.18) and arm_at(p)[2] > .20 else -1; cut(m, side, other=lambda a: a if a[2][:3] == "arm" else ("top2", *a[1:]))
    ends = lambda p: arm_at(p)[0] - .76 if abs(p[0]) > .75 else -1; cut(m, ends, other=lambda a: ("top2", *a[1:])) if q < 2 else None; lips(m, B, q); bound(m, B, q, (36, 18), slot="top2", tone=RIB, k=1, fix=(0,), rows=[(-.050, -.002), (-.046, .015), (.004, .016), (.010, .004), (.002, -.012)] if q == 0 else None)
    n0 = len(m.f)
    if q < 2: t = m.bvh(); number(m, B, t, "15", (0, up(4.05)), .27, 1, q=q); number(m, B, t, "15", (0, up(4.12)), .46, -1, q=q)
    if q == 2: t = m.bvh(); flat(m, B, t, [(.15, up(4.0)), (.15, up(4.25))], .07, -1, "button", off=.02); flat(m, B, t, [(-.06, up(4.0)), (-.06, up(4.25))], .19, -1, "button", off=.02)
    behind(m, n0); bare(m, B, q, g)
    return done(m, TRUNK + ("uparmA",), mats={"top": ["knit", .58], "top2": ["knit", .58], "button": ["plain", .6]})
@part("top:polo")
def polo(B, q):
    """A polo shirt: soft knitted collar and sleeve bands with a thin line in the second colour, three buttons, longer behind."""
    m = shell(B, q, hem=3.04, sl=.70, body=((3.04, .078), (3.45, .058), (3.75, .052), (4.1, .038), (4.5, .022)), sleeve=((0, .014), (.35, .038), (.70, .056)), drape=.6); droop(m, 3.04, lambda a: .075 * smooth(1.6, 2.2, a)); y = pit(B); v = vee(B, .10, .15, 0, 1.0)
    if q == 0: thin(m, 3.04, .70)
    if q < 2: cut(m, v)
    lips(m, B, q, "hem"); E = rims(m)
    for s in "LR":
        if q < 2: R = hemband(m, B, q, E[s], .095, tight=.0, gap=.026 if q == 0 else .012, tone=1.0); k = set(R[1] + R[2]) if q == 0 else set(); m.a = [("top2", *a[1:]) if k and set(f) <= k else a for f, a in zip(m.f, m.a)]
    if q > 1: far_collar(m, B, q, [(.0, .020), (.085, .034), (-.02, .094)], dip=.06); return done(m, TRUNK + ("uparmA",))
    R = collar(m, B, q, gap=.17, stand=.085, fall=.112, tip=.110, at=.42, wide=.26, flare=.004, spread=.010)
    if q == 0: m.a = [("top2", *a[1:]) if set(f) <= set(R[-1] + R[-2]) else a for f, a in zip(m.f, m.a)]
    placket(m, B, q, y - .12, y - .44, .095, 0, tone=1.04)
    if q == 0:
        t = m.bvh()
        for d in (.20, .32): p, n = seat(t, 0, y - d); stud(m, p, n, .022, B.weights(p, SKIN))
    bare(m, B, q, v); return done(m, TRUNK + ("uparmA",), mats={"top": ["knit", .84], "top2": ["knit", .84]})

# ---------- knitwear ----------
@part("top:turtle")
def turtle(B, q):
    """A fine, close-fitting jumper with a high folded collar."""
    m = shell(B, q, hem=(3.10, 3.10, 3.10, 2.98)[q], sl=(1.84, 1.84, 1.84, 1.95)[q], body=((3.10, .058 + .02 * (q == 3)), (3.45, .038 + .02 * (q == 3)), (3.72, .034), (4.1, .028), (4.5, .020)), sleeve=((0, .012), (1.1, .024), (1.84, .018)), drape=.4)
    if q == 0: crumple(m, [(1.08, .18, .011, 7), (1.70, .12, .008, 9)], .4)
    E = rims(m)
    for s in ("hem", "L", "R"): hemband(m, B, q, E[s], .13 if s == "hem" else .12, tight=.004, gap=.006, tone=.97) if q < 3 else None
    ends_at(m, B, q, .022 if q == 0 else -.004); neckring(m, B, [(-.03, .016), (.150, .020), (.172, .034), (.150, .050), (.030, .052), (.024, .034)] if q == 0 else [(-.04, .032), (.158, .034), (.165, .054), (.030, .066)] if q == 1 else ([(-.03, .024), (.165, .034), (.04, .062)] if q == 2 else [(-.03, .054), (.165, .066)]), (34, 18, 10, 8)[q], tone=RIB)
    return done(m, TRUNK + LONG + ("collar",) * (q < 2), mats={"top": ["knit", .88]}, sheet=("knit", "sleeve"))
def jumper(B, q, body, sleeve, seed, plain_back=True):
    m = shell(B, q, hem=(3.12, 3.12, 3.12, 2.97)[q], sl=(1.78, 1.78, 1.78, 1.92)[q], body=body, sleeve=sleeve, drape=.85, soft=6)
    if q == 0: crumple(m, [(1.08, .22, .018, 5.0), (1.62, .14, .014, 7.0)], seed, back=plain_back, hem=3.12); wave(m, 3.2, .008, 4)
    E = rims(m)
    for s in ("hem", "L", "R"): hemband(m, B, q, E[s], .155 if s == "hem" else .15, tight=.004 if s == "hem" else .010, gap=.012) if q < 3 else None
    return m
@part("top:sweater")
def sweater(B, q):
    """An easy wool jumper: round ribbed collar, dropped shoulders, cloth that falls over the ribbed hem and cuffs."""
    m = jumper(B, q, ((3.12, .056), (3.25, .090), (3.5, .084), (3.75, .074), (4.1, .054), (4.5, .034)), ((0, .020), (.4, .042), (1.1, .050), (1.6, .056), (1.78, .034)), 1.4)
    if q < 2: crew(m, B, q, .235, .060, .030, .085, .026, n=40)
    if q == 0:      # the pointed knit where a collar is sewn in
        t = m.bvh(); strip(m, B, t, [(-.095, pit(B) - .150), (0, pit(B) - .27), (.095, pit(B) - .150)], .022, 1, .007, tone=.90, n=7)
    return done(m, TRUNK + LONG, mats={"top": ["knit", .93]}, sheet=("knit", "jsleeve"))
@part("top:cable")
def cable_(B, q):
    """A heavy fisherman's jumper: a thick plaited cable down the front and the back, raised ribs beside it and along the sleeves, a big rolled collar."""
    m = jumper(B, q, ((3.12, .064), (3.25, .096), (3.5, .090), (3.75, .080), (4.1, .060), (4.5, .040)), ((0, .024), (.4, .050), (1.1, .058), (1.6, .062), (1.78, .038)), .2, plain_back=False); y = pit(B)
    if q < 3:
        t = m.bvh(); lo = up(3.27); n0 = len(m.f)
        if q == 0: plait(m, B, t, 0, y - .20, lo, 5, per=4); plait(m, B, t, 0, up(4.70), lo, 5, z=-1, per=4); [ridge(m, B, t, lambda v, s=s_: s * lerp(.135, .150, smooth(lo, y, v)), y - (.10 if z > 0 else .26), lo, z, 5) for s_ in (1, -1) for z in (1, -1)]; [armrib(m, B, t, s_, e) for s_ in (1, -1) for e in (.32, -.32)]
        elif q == 1: [strip(m, B, t, [(s_ * w_, v) for v in np.linspace(a, lo, 5)], .055, z, .022, off=.014, tone=1.04) for a, z in ((y - .20, 1), (up(4.66), -1)) for s_, w_ in ((1, .042), (-1, .042), (1, .160), (-1, .160))]
        else: [strip(m, B, t, [(s_ * .075, v) for v in np.linspace(a, lo, 4)], .070, z, .026, off=.048, tone=1.05) for a, z in ((y - .24, 1), (up(4.60), -1)) for s_ in (1, -1)]
        behind(m, n0)
    ends_at(m, B, q)
    if q < 3: neckring(m, B, [(-.05, .024), (.05, .026), (.150, .050), (.155, .100), (.070, .128), (-.015, .112), (-.034, .070)] if q == 0 else [(-.05, .026), (.140, .050), (.120, .115), (-.02, .110), (-.03, .050)] if q == 1 else [(.0, .030), (.150, .070), (-.03, .125)], (28, 14, 9)[q], reg="under", tone=RIB)
    return done(m, TRUNK + LONG, mats={"top": ["knit", .95]}, sheet=("knit", "jsleeve"))
def outside(tree, P, least):
    """Points moved out of the cloth they lie on: at least `least` above it."""
    o = []
    for p in P: h = tree.find_nearest(Vector(p)); s, n = np.array(h[0]), np.array(h[1]); o.append(s + n * least if np.dot(p - s, n) < least else p)
    return o
#        way out and up from the foot of the neck, row by row from the inside over the roll to the lower edge: in front, beside, behind
HOOD = (((.004, -.085), (.012, -.030), (.034, -.012), (.066, -.022), (.084, -.062), (.080, -.108), (.062, -.140), (.044, -.156), (.030, -.160)),
        ((.004, -.010), (.014, .066), (.042, .108), (.092, .110), (.138, .070), (.158, .010), (.154, -.040), (.138, -.070), (.118, -.080)),
        ((.006, -.010), (.020, .085), (.056, .142), (.118, .146), (.196, .084), (.258, -.050), (.272, -.190), (.236, -.320), (.160, -.395)))
def hood(m, B, q, n):
    """A hood that lies on the back: a thick roll round the neck, crossing in front, that falls into a soft pouch behind."""
    tr = m.bvh(); rows = (0, 1, 2, 3, 4, 5, 7, 8) if q == 0 else (0, 2, 4, 6, 8) if q == 1 else (1, 3, 5, 8); R = []
    for j in rows:
        P = []
        for i in range(n): a = TAU * i / n; t = abs(wrap_(a)); f, k = 1 - smooth(.10, 1.05, t), smooth(1.45, 2.75, t); r, h = [HOOD[0][j][c] * f + HOOD[2][j][c] * k + HOOD[1][j][c] * (1 - f - k) for c in (0, 1)]; P.append(B.neck(a, 0, 0) + V3(math.sin(a) * r, h, math.cos(a) * r))
        P = outside(tr, P, .010 + .016 * min(j, 8 - j) / 2) if j > 2 else P; R.append(m.ring(P, wt(B, P)))
    for j, (a, b) in enumerate(zip(R, R[1:])): m.bridge(a, b, slot="top", reg="under", tone=.7 if q == 0 and j < 1 else 1.0)
@part("top:hoodie")
def hoodie(B, q):
    """A thick hooded sweatshirt: dropped wide sleeves, ribbed cuffs and hem that gather the cloth, a hood lying on the back, a pouch pocket and two cords."""
    m = shell(B, q, hem=(3.10, 3.10, 3.10, 2.98)[q], sl=(1.80, 1.80, 1.80, 1.92)[q], body=((3.10, .060), (3.24, .092), (3.45, .086), (3.72, .076), (4.1, .058), (4.5, .038)), sleeve=((0, .022), (.40, .046), (1.1, .056), (1.62, .062), (1.80, .040)), drape=.8, soft=5)
    if q == 0: crumple(m, [(1.10, .22, .020, 5.2), (1.66, .14, .016, 7.5)], .6); wave(m, 3.2, .008, 4)
    E = rims(m)
    for s in ("hem", "L", "R"): hemband(m, B, q, E[s], .125, tight=.006 if s == "hem" else .012, slot="top2", gap=.014) if q < 3 else None
    if q < 3: hood(m, B, q, (28, 14, 9)[q])
    if q < 2:
        t = m.bvh(); patch(m, B, t, [(-.34, up(3.17)), (.34, up(3.17)), (.20, up(3.62)), (-.20, up(3.62))], 6 if q == 0 else 3, 4 if q == 0 else 2, off=.012 + .016 * q, puff=.022, reg="under", tone=1.0)
        if q == 0:
            for s in (1, -1): strip(m, B, m.bvh(), [(s * .335, up(3.24)), (s * .205, up(3.60))], .020, h=.008, reg="under", tone=.62, n=4)
            for s in (1, -1): A, N = hits(m.bvh(), [(s * lerp(.075, .10, i / 5), lerp(up(4.62), up(4.16) - .03 * s, i / 5)) for i in range(6)], 1, .014); tube(A, .011, 5, m=m, slot="white", reg="under", w=lambda p: B.weights(p, SKIN))
    return done(m, TRUNK + LONG, mats={"top": ["fleece", .94], "top2": ["rib", .92]}, sheet=("jacket", "jsleeve"))

# ---------- shirts with buttons ----------
def turnup(m, B, q, ring, wide=.13, thick=.030, slot="top"):
    """A sleeve rolled up twice: a thick soft band with a second fold in it."""
    rows = [(-wide, -.012), (-wide * .96, thick), (-wide * .54, thick * 1.10), (-wide * .46, thick * .72), (.008, thick * .95), (.010, -.012)]
    return tail(m, B, ring, rows if q == 0 else [rows[0], rows[2], rows[4], rows[5]] if q == 1 else [rows[0], rows[2], rows[4]], n=18 if q == 0 else None, slot=slot)
def yoke(m, B, y=4.53, wide=.55, drop=.02, point=0.0, w=.013):
    """The seam across the shoulder blades from armhole to armhole, a fine dark line. point: how far it runs to a point in the middle. -> the line as a function of x"""
    at = lambda x, e=0: (x, up(y) + e - drop * math.cos(pi * x / (2 * wide)) - point * max(0, 1 - abs(x) / .34) + .045 * smooth(.34, wide, abs(x))); flat(m, B, m.bvh(), [at(x) for x in np.linspace(-wide, wide, 27)], w, -1, slot="top", tone=.66, off=.007); return at
def seam(m, B, x, y1, y0, w=.012, z=-1, n=7, lean=0.0, tone=.70):
    """The dark line of a pleat or a gather that starts at a seam and runs out in the cloth."""
    flat(m, B, m.bvh(), [(x + lean * t, lerp(y1, y0, t)) for t in np.linspace(0, 1, n)], lambda t: w * (1 - .85 * t), z, slot="top", tone=tone, off=.007)
def pleat(m, B, x, y1, y0, w=.05, h=.014, z=-1, n=6, start=1.0):
    """A soft fold that starts at a seam and runs out in the cloth."""
    strip(m, B, m.bvh(), [(x, v) for v in np.linspace(y1, y0, n)], lambda t: w * (1 - .35 * t), z, lambda t: h * lerp(start, 1, smooth(0, .3, t)) * smooth(1.0, .45, t), off=.001)
def pocket(m, B, x0=.150, x1=.340, y0=4.10, y1=4.35, tip=.025):
    """A chest pocket with a hemmed upper edge and a shallow point."""
    t = m.bvh(); patch(m, B, t, [(x0, up(y0)), (x1, up(y0)), (x1, up(y1)), (x0, up(y1))], 4, 3, off=.013); flat(m, B, m.bvh(), [(x0 + .006, up(y1) - .034), (x1 - .006, up(y1) - .034)], .012, slot="top", tone=.78, off=.004, n=5)
def buttons(m, B, ys, x=0.0, r=.022, slot="button", q=0):
    t = m.bvh()
    for y in ys: p, n = seat(t, x, y, r); stud(m, p, n, r * (1 + .3 * q), B.weights(p, SKIN), slot, q=q)
FARC = [(.0, .020), (.105, .034), (.112, .062), (-.02, .104)]
@part("top:shirt")
def shirt_(B, q):
    """The smart shirt: worn inside the trousers, a firm collar, buttoned cuffs, a yoke at the back."""
    m = shell(B, q, tuck=True, sl=1.77, body=((3.5, .068), (3.75, .058), (4.1, .040), (4.5, .022)), sleeve=((0, .012), (.5, .028), (1.1, .036), (1.62, .048), (1.77, .034)), drape=.6)
    if q == 0: crumple(m, [(1.08, .20, .015, 6), (1.64, .12, .012, 8)], 0.0, hem=3.55)
    E = rims(m)
    for s in "LR": cuff(m, B, q, E[s], .175, .004) if q < 3 else None
    if q > 1: far_collar(m, B, q, FARC if q == 2 else FARC[1:], dip=.10); return done(m, TRUNK + LONG, covers=())
    collar(m, B, q); placket(m, B, q, pit(B), up(3.50), buttons=6 * (q < 2))
    if q == 0: at = yoke(m, B); [seam(m, B, k * .25, at(.25)[1], up(3.98), .014, lean=-.02 * k) for k in (1, -1)]
    return done(m, TRUNK + LONG, covers=())
@part("top:shirt_rolled")
def shirt_rolled(B, q):
    """A casual shirt worn outside the trousers: sleeves rolled up to the elbow, the top button open, a pocket, a hem with shirt tails."""
    m = shell(B, q, hem=3.06, sl=1.12, body=((3.06, .088), (3.45, .072), (3.75, .064), (4.1, .046), (4.5, .024)), sleeve=((0, .014), (.5, .040), (1.12, .052)), drape=.75); droop(m, 3.06, tails(.085, .125)); v = vee(B, .125, .15, .0, 1.0)
    if q < 2: cut(m, v)
    if q == 0: crumple(m, [(.80, .22, .016, 5.5)], .2); wave(m, 3.0, .010, 5)
    lips(m, B, q, "hem"); E = rims(m)
    for s in "LR": turnup(m, B, q, E[s]) if q < 3 else None
    if q > 1: far_collar(m, B, q, FARC if q == 2 else FARC[1:], dip=.10); return done(m, TRUNK + ("uparmA", "uparmB"))
    collar(m, B, q, gap=.20, stand=.105, tip=.150, at=.42, wide=.24, spread=.016); placket(m, B, q, pit(B) - .12, low(m) + .008, buttons=6 * (q < 2))
    if q == 0: pocket(m, B); n0 = len(m.f); at = yoke(m, B, 4.50); [seam(m, B, k * .040, at(0)[1], up(3.62), .014, n=10) for k in (1, -1)]; strip(m, B, m.bvh(), [(0, at(0)[1] + e) for e in (.006, -.028, -.062)], .026, -1, .009); behind(m, n0)
    return done(m, TRUNK + ("uparmA", "uparmB"))
@part("top:shirt_open")
def shirt_open(B, q):
    """A wide shirt worn open like a light jacket over a white T-shirt, sleeves turned up, loose shirt tails."""
    m = shell(B, q, hem=3.03, sl=1.16, body=((3.03, .118 - .028 * (q == 0)), (3.45, .102 - .016 * (q == 0)), (3.75, .090), (4.1, .068), (4.5, .042)), sleeve=((0, .018), (.5, .050), (1.16, .062)), drape=.9); w = tb([(2.7, .285), (3.4, .235), (4.0, .165), (4.55, .115), (4.85, .100), (5.2, .10)]); droop(m, 3.03, tails(.08, .12)); g = lambda p: w(dn(p[1])) - abs(p[0]) if p[2] > .0 else -1; cut(m, g)
    if q == 0: crumple(m, [(.82, .22, .018, 5.0)], 1.7); wave(m, 3.0, .016, 5)
    if q < 2: rim(m, .016, keep=lambda p: abs(p[0]) > .72 or dn(p[1]) > 4.80)
    E = rims(m); [turnup(m, B, q, E[s], .15, .034) for s in "LR"] if q < 3 else None
    if q == 0: [strip(m, B, m.bvh(), [(s * (w(y) + .034), up(y)) for y in np.linspace(4.66, 3.0, 12)], .050, h=.008, tone=1.03, off=.010) for s in (1, -1)]; yoke(m, B, 4.52, point=.105)
    if q < 2: collar(m, B, q, gap=.40, stand=.095, fall=.120, tip=.165, at=.66, wide=.30, spread=.030, flare=.020)
    else: far_collar(m, B, q, FARC if q == 2 else FARC[1:], n=(11, 7), dip=.12, gap=.62)
    # the T-shirt that shows in the opening
    i = shell(B, q, hem=3.0, sl=0, body=((3.0, .056), (3.45, .036), (3.75, .032), (4.1, .024), (4.5, .014)), drape=.5, slot="white", least=(.012, .012, .020, .024)); cut(i, lambda p: abs(p[0]) - w(dn(p[1])) - lerp(.075, .035, smooth(4.4, 4.65, dn(p[1]))) if p[2] > .0 else 1); m.add(i)
    if q < 2: thin = lambda o: lambda a: o * lerp(1, .35, smooth(.55, 1.0, a)); neckring(m, B, [(-.050, thin(.018)), (-.044, thin(.034)), (.014, thin(.032)), (.020, .010)] if q == 0 else [(-.050, thin(.020)), (.014, thin(.032)), (.020, .010)], 14 if q == 0 else 6, slot="white", arc=1.0)
    return done(m, TRUNK + ("uparmA", "uparmB"))
@part("top:mandarin")
def mandarin(B, q):
    """A long, straight shirt with a small standing collar: slits at the sides, wide sleeve ends, a narrow row of buttons."""
    m = shell(B, q, hem=3.34 if q in (1, 2) else 2.80, sl=1.86, body=((2.80, .122), (3.2, .100), (3.45, .070), (3.75, .056), (4.1, .040), (4.5, .022)), sleeve=((0, .012), (.5, .028), (1.1, .040), (1.86, .066)), drape=.8)
    if q in (1, 2): extend(m, B, q, rims(m)["hem"], [(3.06, .112, .000, .026), (2.80, .112, .004, .030)])      # with rows of their own the few points follow the thighs when somebody sits down
    if q < 2: cut(m, slit(3.10, 2.80, .06))
    if q == 0: crumple(m, [(1.08, .20, .015, 5.5)], 2.6); wave(m, 2.85, .010, 4); rim(m, .015, keep=lambda p: dn(p[1]) > 4.6)
    else: lips(m, B, q)
    y = pit(B)
    if q < 2: ends_at(m, B, q, .020 if q == 0 else -.004); g = .022; neckring(m, B, [(-.030, .022), (-.022, .032), (.10, .036), (.112, .030), (.100, .020), (.0, .018)] if q == 0 else [(-.036, .030), (.108, .034), (.03, .018)], 26 if q == 0 else 14, gap=g); placket(m, B, q, y - .01, up(3.24), .060, 0)
    else: far_collar(m, B, q, [(-.02, .034), (.105, .036), (.03, .016)] if q == 2 else [(-.03, .056), (.105, .060)], n=(10, 8))
    if q < 2: buttons(m, B, np.linspace(y - .05, up(3.31), 7), 0, .021, q=q)
    if q == 0: E = rims(m); tail(m, B, E["L"], [(-.110, -.012), (-.104, .022), (-.002, .020), (.004, -.004)], 16) if "L" in E else None; tail(m, B, E["R"], [(-.110, -.012), (-.104, .022), (-.002, .020), (.004, -.004)], 16) if "R" in E else None
    return done(m, TRUNK + LONG)
@part("top:blouse")
def blouse(B, q):
    """A soft blouse worn inside the skirt or trousers: open collar with long points, full sleeves gathered into narrow cuffs."""
    m = shell(B, q, tuck=True, sl=1.80, body=((3.5, .074), (3.75, .066), (4.1, .044), (4.5, .022)), sleeve=((0, .024), (.18, .052), (.45, .050), (1.1, .066), (1.52, .120), (1.70, .096), (1.80, .040)), drape=.75); v = vee(B, .140, .24, .0, .9)
    if q < 2: cut(m, v)
    if q == 0: crumple(m, [(1.08, .22, .014, 5), (1.66, .13, .020, 6)], 1.2, hem=3.55)
    E = rims(m)
    for s in "LR": cuff(m, B, q, E[s], .115, .016) if q < 3 else None
    if q > 1: far_collar(m, B, q, FARC if q == 2 else FARC[1:], dip=.14); return done(m, TRUNK + LONG, covers=())
    collar(m, B, q, gap=.26, stand=.080, fall=.125, tip=.190, at=.52, wide=.24, spread=.022, flare=.008); placket(m, B, q, pit(B) - .20, up(3.50), .062, 0)
    if q < 2: buttons(m, B, np.linspace(pit(B) - .24, up(3.62), 5), 0, .020, q=q)
    if q == 0: [pleat(m, B, k * x, up(y1), up(y1 - l), .044, .011, 1, 5, .2) for k in (1, -1) for x, y1, l in ((.24, 4.60, .30), (.325, 4.55, .38), (.40, 4.49, .30))]; at = yoke(m, B, 4.62, drop=.035); [seam(m, B, x, at(x)[1], up(4.08 + abs(x)), .015, lean=x * .12) for x in (-.24, -.16, -.08, 0, .08, .16, .24)]      # gathered at the shoulders and under a high yoke
    bare(m, B, q, v); return done(m, TRUNK + LONG, covers=(), mats={"button": ["plain", .22]})
@part("top:ruffle")
def ruffle(B, q):
    """A blouse with a frill round its V-neck and frills at the elbow-length sleeves, worn inside the skirt or trousers."""
    m = shell(B, q, tuck=True, sl=1.14, body=((3.5, .072), (3.75, .060), (4.1, .042), (4.5, .022)), sleeve=((0, .020), (.25, .046), (.8, .056), (1.14, .046)), drape=.7); g = vee(B, .215, .30, .05, .95)
    if q < 3: cut(m, g)
    if q == 0: crumple(m, [(.80, .22, .013, 5)], 2.2, hem=3.55)
    n0 = len(m.f)
    if q < 2: n = 84 if q == 0 else 30; P = soften(necklace(m, n), 1, fix=(0,)); P = soften(P, 2); frill(m, B, P, lambda t: lerp(lerp(.125, .200, smooth(.0, .10, min(t, 1 - t))), .135, smooth(.16, .42, min(t, 1 - t))) * (1 + (.09 * math.sin(TAU * 11 * t + 1.2) if q == 0 else 0)), 11 if q == 0 else 5, .036, slot="top2", away=True, up_=.022, q=q)
    behind(m, n0, .23); E = rims(m)
    for s in "LR":
        if s in E and q < 3: tail(m, B, E[s], [(-.012, -.012), (.0, .012), (.10, .050), (.23, .085)] if q == 0 else [(-.02, .0), (.18, .055)], n=(26, 12, 6)[q], shape=(lambda u, j: .030 * j / 3 * math.sin(TAU * 7 * u)) if q == 0 else None)
    bare(m, B, q, g); return done(m, TRUNK + ("uparmA", "uparmB"), covers=())
@part("top:peter")
def peter(B, q):
    """A blouse with a flat round collar and short puffed sleeves in a band, worn inside the skirt or trousers."""
    m = shell(B, q, tuck=True, sl=.86, body=((3.5, .066), (3.75, .054), (4.1, .038), (4.5, .020)), sleeve=((0, .026), (.16, .080), (.45, .104), (.72, .094), (.86, .056)), drape=.6)
    if q == 0: crumple(m, [(.14, .10, .012, 6), (.70, .14, .014, 6)], .5, hem=3.55)
    E = rims(m)
    for s in "LR": cuff(m, B, q, E[s], .10, .010, button=False, slot="top2") if q < 3 else None
    # the collar lies flat on chest and shoulders; its two halves are round in front
    n = (30, 18, 18, 14)[q]; w = .185; A = [lerp(.045, TAU - .045, i / n) for i in range(n + 1)]; fr = lambda a: min(a, TAU - a); wide = lambda a: w * math.sqrt(max(0, 1 - (max(0, .52 - fr(a)) / .50) ** 2)) + .012; R = []
    if q < 2: cut(m, dip(B, .250, .075, .060))
    tr = m.bvh(); wide_ = lambda a: wide(a) * (1 - .22 * gauss(fr(a) - 1.55, .5))
    for k, o, h in ((-.045, .008, 0), (.0, .042, .024), (.35, .040, .034), (.72, .036, .030), (.97, .030, .027), (1.0, .016, .002)) if q == 0 else ((-.05, .034, .024) if q > 1 else (-.03, .030, .010), (.4, .040 + FAR[q], .034 + FAR[q] + .014 * (q == 1)), (1.0, .034 + FAR[q], .018 + .012 * (q == 1) + FAR[q] * (1.2 if q == 2 else 1.5))): P = [down(B, a, k * wide_(a) if k > 0 else k, o) for a in A]; P = P if k < 0 else clearof(tr, P, h - .008) if q == 1 else outside(tr, P, h); R.append(m.ring(P, wt(B, P)))
    n0 = len(m.f); [m.bridge(a, b, closed=False, slot="top2", reg="collar") for a, b in zip(R, R[1:])]
    m.a = [(*t[:2], "under") if i >= n0 and abs(np.mean([m.v[j][0] for j in f])) > .25 else t for i, (f, t) in enumerate(zip(m.f, m.a))]      # a jacket hides it beside the neck
    if q < 2: placket(m, B, q, pit(B) - .03, up(3.50), .058, 0)
    if q < 2: buttons(m, B, np.linspace(pit(B) - .06, up(3.62), 6), 0, .021, q=q)
    return done(m, TRUNK + ("uparmA",), covers=())

# ---------- at work ----------
@part("top:chef")
def chef(B, q):
    """A cook's jacket: thick straight cloth, two rows of buttons over a wide overlap, a standing collar, turned-back cuffs."""
    m = shell(B, q, hem=2.90, sl=1.90, body=((2.90, .106), (3.2, .094), (3.45, .084), (3.75, .076), (4.1, .056), (4.5, .034)), sleeve=((0, .018), (.5, .040), (1.1, .050), (1.90, .056)), drape=.95, soft=5); y = pit(B); x = tb([(2.7, -.235), (3.6, -.250), (4.45, -.235), (4.75, -.130), (4.95, -.02)])
    if q == 0: crumple(m, [(1.08, .22, .017, 5)], 1.9); wave(m, 2.95, .007, 4)
    lips(m, B, q, "hem", thick=.018); E = rims(m)
    for s in "LR": tail(m, B, E[s], [(.0, -.016), (.006, .004), (.002, .022), (-.175, .030), (-.182, .020), (-.17, .002)] if q == 0 else [(.0, -.014), (.002, .022), (-.175, .026), (-.17, .0)] if q == 1 else [(.0, .012), (-.17, .020)]) if q < 3 else None
    if q < 2: ends_at(m, B, q, .020 if q == 0 else -.004); neckring(m, B, [(-.030, .028), (-.020, .042), (.10, .046), (.114, .038), (.100, .026), (.0, .022)] if q == 0 else [(-.036, .038), (.110, .042), (.03, .022)], 26 if q == 0 else 14, gap=.012)
    else: far_collar(m, B, q, [(-.02, .040), (.108, .044), (.03, .020)] if q == 2 else [(-.03, .062), (.108, .066)], n=(10, 8))
    if q < 3:
        t = m.bvh(); Y = np.linspace(4.90, dn(low(m, -.24)) + .05, (24, 9, 4)[q]); strip(m, B, t, [(x(v), up(v)) for v in Y], .030 if q else .024, h=.012, tone=.96, off=.002 + .024 * q) if q < 2 else None
        if q == 0: strip(m, B, m.bvh(), [(x(v) - .020, up(v)) for v in Y], .016, h=.012, slot="top2", off=.004)
        [buttons(m, B, list(np.linspace(up(4.34), up(3.24), 5)), s * .150, .037, "gold", q) for s in (1, -1)] if q < 2 else [flat(m, B, t, [(s * .150, up(v) - .026), (s * .150, up(v) + .026)], .052, slot="gold", off=.026) for s in (1, -1) for v in (4.28, 3.94, 3.60, 3.26)]
    return done(m, TRUNK + LONG, mats={"top": ["twill", .82], "top2": ["twill", .82], "gold": ["plain", .32, .6]}, sheet=("jacket", "jsleeve"))
@part("top:scrubs")
def scrubs(B, q):
    """What nurses and doctors wear: a boxy tunic with a V-neck band, wide short sleeves, pockets, slits at the sides."""
    m = shell(B, q, hem=2.90, sl=.80, body=((2.90, .108 - .012 * (q == 0)), (3.45, .088 - .006 * (q == 0)), (3.75, .078), (4.1, .054), (4.5, .028)), sleeve=((0, .016), (.4, .052), (.80, .084)), drape=1.0); g = vee(B, .215, .27, .03, 1.0)
    if q == 0: thin(m, 2.90, .80)
    if q < 3: cut(m, g)
    if q < 2: cut(m, slit(3.11, 2.90, .045))
    if q == 0: wave(m, 2.92, .010, 4); rim(m, .015, keep=lambda p: dn(p[1]) > 4.2 and abs(p[0]) < .5)
    else: lips(m, B, q)
    bound(m, B, q, (34, 18), k=1, fix=(0,), rows=[(-.066, -.002), (-.062, .015), (.004, .016), (.010, .004), (.002, -.012)] if q == 0 else None, tone=.93)
    if q == 0: pocket(m, B, .150, .355, 4.02, 4.30); t = m.bvh(); [patch(m, B, t, [(s * .13, up(3.02)), (s * .40, up(3.02)), (s * .40, up(3.32)), (s * .13, up(3.32))], 4, 2, off=.014) for s in (1, -1)]
    bare(m, B, q, g); return done(m, TRUNK + ("uparmA",))

# ---------- wrap top, dresses, tunic ----------
def bow(m, B, p, n, size=.13, slot="top", tails_=(.30, .36), q=0):
    """A tied bow lying on the cloth: two loops, a knot, two ends."""
    w = B.weights(p, SKIN); s = unit(np.cross(V3(0, 1, 0), n)); u = np.cross(n, s); at = lambda a, b, c: p + s * a * size + u * b * size + n * c * size
    for k in (1, -1): tube(spline([at(0, 0, .12), at(k * .55, .34, .30), at(k * 1.05, .18, .26), at(k * .95, -.22, .24), at(k * .45, -.12, .14), at(0, 0, .12)], 8 if q == 0 else 5), (.012, .034), 4, up=n, m=m, slot=slot, reg="under", w=w, caps=(False, False))
    for k, L in zip((1, -1), tails_): e = spline([at(0, 0, .10), at(k * .25, -.5, .20), at(k * .42, -L / size * .6, .16), at(k * .55, -L / size, .22)], 6 if q == 0 else 3); ribbon(m, e, [n] * len(e), .058, slot, "under", .008, ws=[w] * len(e))
    ball(at(0, 0, .20), (.030, .034, .026), 6, 4, w=w, m=m, slot=slot, reg="under")
@part("top:wrap")
def wrap(B, q):
    """A wrap top: its left half lies over the right one, the edge runs from the neck across to the right hip and is tied there with a bow; narrow at the waist, it swings out below, the sleeves are wide."""
    m = shell(B, q, hem=2.98, sl=1.48, body=((2.98, .114), (3.25, .076), (3.50, .030), (3.72, .032), (4.1, .032), (4.5, .020)), sleeve=((0, .014), (.5, .030), (1.1, .050), (1.48, .086)), drape=.45); y0, yc, r = pit(B) - .47, B.neck(pi / 2, 0)[1] + .05, dip(B, .205, .02, .03); H = yc - y0; g = lambda p: lerp(r(p), min(p[0] - lerp(-.205, -.07, (yc - p[1]) / H), lerp(.205, -.07, (yc - p[1]) / H) - p[0]) * 5, smooth(-.06, .08, p[2]))
    if q < 3: cut(m, g)
    if q == 0: crumple(m, [(1.05, .20, .014, 5)], .9); wave(m, 2.98, .010, 6, top=3.45)
    lips(m, B, q)
    if q < 2:
        P = soften(necklace(m, 40 if q == 0 else 18), 1, fix=(0,)); bind(m, B, P, [(-.060, .002), (-.054, .014), (.004, .016), (.010, .004), (.002, -.012)], tone=1.03) if q == 0 else later(m, "neck", [(-.055, .004), (.004, .016), (.006, -.010)], "top", 1.0, None)
        L = math.hypot(.275, H); e = lambda t: V3(lerp(.205, -.07, t) + .026 * H / L, lerp(yc, y0, t) - .026 * .275 / L, 0); strip(m, B, m.bvh(), spline([e(.66), e(.84), e(1.02), V3(-.165, y0 - .24, 0), V3(-.285, up(3.78), 0), V3(-.385, up(3.55), 0)], 15 if q == 0 else 6), lambda t: .012 + .046 * smooth(-.02, .16, t), h=lambda t: .002 + .014 * smooth(-.02, .16, t))      # the edge goes on over the other half as one line
    k = (30, 14, 14, 10)[q]; A = [TAU * i / k for i in range(k)]; sash(m, B, q, A, 3.42 if q == 0 else 3.46, 3.56 if q == 0 else 3.585, (.034, .046, .056, .090)[q], "top", crease=.012, seat=(0, .030, .034, .044)[q])
    if q < 2: (p,), (n,) = hits(m.bvh(), [(-.38, up(3.49))]); bow(m, B, p, n, .165, tails_=(.38, .46), q=q)
    bare(m, B, q, g); return done(m, TRUNK + ("uparmA", "uparmB"))
def clearof(tree, P, least):
    """A closed ring that stays outside the cloth between its points too."""
    P = outside(tree, P, least); n = len(P)
    for _ in range(2):
        need = [0.0] * n
        for i in range(n):
            for t in (.3, .5, .7):
                p = lerp(P[i], P[(i + 1) % n], t); h = tree.find_nearest(Vector(p)); d = float(np.dot(p - np.array(h[0]), np.array(h[1])))
                if d < least * .6: need[i] = max(need[i], least * .6 - d); need[(i + 1) % n] = max(need[(i + 1) % n], least * .6 - d)
        P = [p + unit(p * V3(1, 0, 1) - V3(0, 0, .03)) * k for p, k in zip(P, need)]
    return P
def sash(m, B, q, A, y0, y1, o, slot, tone=1.0, thick=.020, crease=0.0, seat=0.0):
    """A flat band round the waist between two heights."""
    R = []; tr_ = m.bvh(); tone = EVEN; o += (0, .018, .022, .016)[q]; T = o + thick; e = (y1 - y0) / 4
    for y, d in ([(y0, o - .004), (y0 + .004, T * .97)] + ([(y0 + e, T), (y0 + 2 * e, T - crease)] + [(y1 - e, T)] if y1 - y0 > .08 else []) + [(y1 - .004, T * .97), (y1, o - .006)]) if q == 0 else ((y0, o - .004), (y0 + .004, T), (y1 - .004, T), (y1, o - .006)) if q == 1 else ((y0, o + .024), (y1, o + .020)):
        bk = lambda a: (.016 + seat) * smooth(.2, -.6, math.sin(a)); P = [V3(math.cos(a) * (girth(B, y, a, .8) + d + FAR[q] + bk(a)), up(y) + .012 * gauss(wrap_(a + pi / 2), .5), .03 + math.sin(a) * (girth(B, y, a, .8) + d + FAR[q] + bk(a))) for a in A]; P = clearof(tr_, P, (0, .014, .016, .016)[q]) if q and d > o else P; w = wt(B, P); c = np.mean(w, axis=0); R.append(m.ring(P, [wmix(v, c, .6) for v in w]))
    for a, b in zip(R, R[1:]): m.bridge(a, b, slot=slot, reg="torso", tone=tone)
    return R
@part("top:dress")
def dress(B, q):
    """A summery day dress: fitted bodice with short sleeves and a round neckline, a belt, a skirt that swings down to the knee."""
    m = shell(B, q, hem=3.46, sl=.72, body=((3.46, .030), (3.62, .026), (3.9, .032), (4.5, .022)), sleeve=((0, .014), (.35, .038), (.72, .060)), drape=.35); g = dip(B, .27, .20, .055)
    if q == 0: thin(m, 3.48, .72)
    if q < 3: cut(m, g)
    lips(m, B, q, "L R"); bound(m, B, q, (30, 16)); bare(m, B, q, g)
    skirt(m, B, q, [(3.50, .034, 0, 0), (3.34, .046, .0, .0), (3.12, .042, .000, .003), (2.84, .040, .002, .018), (2.52, .042, .012, .066), (2.16, .052, .052, .118), (1.78, .060, .110, .150)] if q < 2 else [(3.50, .034, 0, 0), (2.95, .046, .0, .03), (1.78, .060, .125, .150)], (40, 16, 12, 8)[q], folds=(7, 5, 4, 3)[q], deep=(.055, .050, .045, .03)[q])
    n = (30, 16, 14, 10)[q]; sash(m, B, q, [TAU * i / n for i in range(n)], 3.455, 3.545, .036, "acc")
    if q == 0: (p,), (nn,) = hits(m.bvh(), [(0, up(3.50))]); w = B.weights(p, SKIN); x, y = V3(1, 0, 0), V3(0, 1, 0); L = [p + nn * .010 + x * .058 * math.cos(a) + y * .046 * math.sin(a) for a in [TAU * i / 8 for i in range(9)]]; tube(L, .0085, 4, m=m, slot="metal", reg="torso", w=w, caps=(False, False))
    return done(m, TRUNK + ("uparmA", "thighA"), covers=(), mats={"acc": ["leather", .55]})
@part("top:sundress")
def sundress(B, q):
    """A summer dress: narrow straps, a straight gathered bodice, a wide skirt in two tiers, each with its own frill of folds."""
    m = shell(B, q, hem=3.46, sl=0, body=((3.46, .028), (3.62, .026), (3.9, .030), (4.5, .020)), drape=.35); f, b, s = up(4.50), up(4.40), up(4.22); L = lambda p: lerp(lerp(b, s, smooth(.26, .54, abs(p[0]))), lerp(f - .012 * math.cos(9 * p[0]), s, smooth(.27, .54, abs(p[0]))), smooth(-.08, .06, p[2])); g = lambda p: p[1] - L(p); cut(m, g); snug(m, B, 3.98, 4.20, (.022, .028, .044, .052)); B.lift(m, (.020, .026, .044, .052)[q], only=lambda p: p[1] > up(4.05)); m.arm_g = g
    if q < 2: P = clear(B, soften(necklace(m, 64 if q == 0 else 20), 1), .024); bind(m, B, P, [(-.060, -.004), (-.045, .015), (.006, .017), (.012, .004), (.004, -.010)], tone=1.03, into=V3(0, 5.3, 0), on=TRUNK_) if q == 0 else later(m, "neck", [(-.050, .003), (.006, .030), (.010, -.008)], "top", 1.0, V3(0, 5.3, 0), TRUNK_)
    bare(m, B, q, lambda p: g(p) * (1.2 if q == 1 else 3), arms=True, most=(560, 210, 130, 64))
    for k in (1, -1): A, N = over(B, k * .262, (-7, -13, -10, -8)[q], 206, (15, 8, 6, 4)[q], .013 + .015 * (q > 0)); ribbon(m, A, N, .062, "top", h=.012, ws=wt(B, A)) if q < 3 else m.bridge(*(m.ring([a + V3(e, 0, 0) for a in A], wt(B, A)) for e in (-.035, .035)), closed=False, slot="top", reg="torso")
    n = (48, 16, 12, 8)[q]; k = (36, 16, 12, 8)[q]; sash(m, B, q, [TAU * i / k for i in range(k)], 3.455, 3.525, .030, "top", thick=.012, seat=.012 * (q == 0))
    skirt(m, B, q, [(3.50, .030, 0, 0), (3.36, .050, .0, .0), (3.12, .046, .000, .005), (2.84, .046, .004, .024), (2.60, .064, .032, .086), (2.575, .040, .034, .088), (2.53, .096, .040, .096), (2.24, .078, .090, .140), (1.84, .062, .150, .190)] if q < 2 else [(3.50, .030, 0, 0), (3.0, .052, .0, .03), (2.60, .050, .030, .084), (2.52, .090, .040, .096), (1.84, .060, .150, .190)], n, ph=3.0, folds=(8, 5, 4, 3)[q], deep=(.062, .05, .045, .03)[q])
    return done(m, TRUNK + ("thighA",), covers=())
@part("top:tunic")
def tunic(B, q):
    """A long loose tunic: a slit at the round neck, wide sleeves, side slits, borders and small stitched dots in the second colour."""
    m = shell(B, q, hem=3.34, sl=1.68, body=(((3.34, .054), (3.45, .054), (3.75, .056)) if q == 0 else ((3.34, .080), (3.45, .074), (3.75, .066))) + ((4.1, .046), (4.5, .024)), sleeve=((0, .016), (.5, .038), (1.1, .058), (1.68, .112)), drape=.9); E = rims(m); extend(m, B, q, E["hem"], [(3.16, .050, .000, .000), (2.96, .048, .000, .002), (2.76, .050, .004, .008), (2.57, .062, .022, .032), (2.40, .078, .042, .062)] if q == 0 else [(3.06, .116, .000, .030), (2.76, .112, .008, .034), (2.40, .096, .034, .052)] if q < 3 else [(2.90, .09, .004, .010), (2.40, .10, .024, .040)])
    y = pit(B); r = dip(B, .205, .035, .02); g = lambda p: max(r(p), (.050 * smooth(y - .30, y + .02, p[1]) + .004 - abs(p[0])) * 6 if p[2] > 0 and y - .30 < p[1] else -1)
    if q < 3: cut(m, g if q < 2 else r)
    if q < 2: cut(m, slit(3.02, 2.40, .085))
    if q == 0: crumple(m, [(1.08, .22, .015, 5)], .7); wave(m, 2.45, .016, 5, top=2.75)
    if q < 3: band_ = lambda p: up(2.40) + .085 - p[1] if arm_at(p)[2] > .30 or abs(p[0]) < .7 else -1; cut(m, band_, other=lambda a: ("top2", *a[1:])); cut(m, lambda p: arm_at(p)[0] - 1.60 if abs(p[0]) > .9 else -1, other=lambda a: ("top2", *a[1:]) if a[2][:3] == "arm" else a)
    if q == 0: rim(m, .015, keep=lambda p: dn(p[1]) > 4.0 and abs(p[0]) < .5)
    else: lips(m, B, q)
    if q < 2: P = necklace(m, 56 if q == 0 else 24); bind(m, B, P, [(-.040, .002), (-.035, .013), (.003, .014), (.008, -.008)], "top2") if q == 0 else later(m, "neck", [(-.040, .003), (.003, .014), (.006, -.008)], "top2", 1.0, None)
    if q == 0: t = m.bvh(); [stud(m, *(lambda h: (h[0][0], h[1][0]))(hits(t, [(s * x, v)])), .016, None, "acc", k=5) for s in (1, -1) for x, v in [(.098, y - .06 - .075 * i) for i in range(5)] + [(.045, y - .40)]]; m.w = [w if w.sum() > 0 else B.weights(p, SKIN) for p, w in zip(m.v, m.w)]
    bare(m, B, q, g if q < 3 else None)
    return done(m, TRUNK + LONG)

# ====================================================================== pictures ======================================================================
WHO = {"woman": dict(fem=1), "man": dict(masc=1), "child": dict(kid=1, masc=.1), "girl": dict(kid=1, fem=.25), "heavy": dict(masc=1, heavy=.9), "old": dict(fem=1, elder=1), "oldman": dict(masc=1, elder=1), "slim": dict(masc=1, slim=.8), "bigwoman": dict(fem=1, heavy=.8), "teen": dict(kid=.42, fem=.68)}
SKINS = {"woman": ("#E9B48C", "#5A3520", "shoulder", "heart"), "man": ("#7A4A30", "#1C1412", "side", "square"), "child": ("#F0C4A0", "#C08A48", "side", "round"), "girl": ("#C98A62", "#3A1E16", "side", "round"), "heavy": ("#E6B090", "#8A8078", "side", "jowl"), "old": ("#EFCDB2", "#D8D4CC", "shoulder", "soft"), "oldman": ("#E9BE9C", "#C9C4BC", "side", "soft"), "slim": ("#C98A62", "#3A1E16", "side", "oval"), "bigwoman": ("#8A5A3C", "#1C1412", "shoulder", "round"), "teen": ("#C98A62", "#3A1E16", "shoulder", "round")}
TINT = ["#6C5CD0", "#1F9C8C", "#E06A34", "#D2477C", "#4F7FC0", "#C8A23A", "#5C8F4A", "#B2483E", "#8A6FC4", "#E8E2D4"]
def mask(name, size=(1600, 1440), box=(-2.0, 2.0, 1.5, 5.1)):
    """A pattern of figure.js (GLSL_PAT) as a picture over the cloth coordinates."""
    w, h = size; V, U = np.mgrid[0:h, 0:w] + .5; U = box[0] + U * (box[1] - box[0]) / w; V = box[2] + V * (box[3] - box[2]) / h; px = (box[1] - box[0]) / w; fr = lambda x: x - np.floor(x)
    st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); band = lambda x, duty, g: 1 - st(duty - 2 * px * g, duty + 2 * px * g, np.abs(fr(x) - .5) * 2); disc = lambda x, y, r: 1 - st(-px, px, np.hypot(x, y) - r)
    polar = lambda x, y, n, a, b: 1 - st(-px, px, np.hypot(x, y) - lerp(a, b, .5 + .5 * np.cos(np.arctan2(y, x) * n)))
    def cell(s_): gy = V / s_; gx = U / s_ + .5 * (np.floor(gy) % 2); return (fr(gx) - .5) * s_, (fr(gy) - .5) * s_
    x, y = U, V - 4.22; one = (np.abs(U) < .16) & (np.abs(y) < .16)
    if name == "stripes": return band(V / .15, .42, 1 / .15)
    if name == "wide_stripes": return band(V / .34, .5, 1 / .34)
    if name == "pinstripes": return band(U / .055, .16, 1 / .055)
    if name == "checks": return .45 * band(U / .16, .5, 6) + .45 * band(V / .16, .5, 6)
    if name == "dots": return disc(*cell(.115), .026)
    if name == "flowers": c = cell(.17); return np.maximum(polar(*c, 5, .026, .052) - disc(*c, .014), 0)
    if name == "stars": c = cell(.17); return polar(c[1], c[0], 5, .020, .050)
    if name == "hearts": c = cell(.16); a, b = np.abs(c[0] / .05), c[1] / .05 + .15; return 1 - st(-px * 20, px * 20, np.hypot(a, b - .55 * np.sqrt(a)) - .8)
    if name == "knit": r = np.floor(V / .11) % 3; a, b = fr(U / .11) - .5, fr(V / .11) - .5; d = np.where(r < .5, np.abs(a) + np.abs(b) - .34, np.where(r < 1.5, np.abs(b + np.abs(a) - .25) - .12, np.maximum(np.abs(b) - .2, np.abs(fr(a * 2) - .5) - .25))); return 1 - st(-px * 9, px * 9, d)
    if name == "zigzag": return band(V / .15 + np.abs(fr(U / .13) - .5) * .9, .3, 7)
    if name == "leaf": a, b = .8 * x - .6 * y, .6 * x + .8 * y; return one * (1 - st(-px, px, np.maximum(np.hypot(a - .07, b), np.hypot(a + .07, b)) - .125)) * (1 - band(a / .4 + .5, .02, 2.5))
    if name == "paw": a = np.abs(x); return one * np.maximum.reduce([disc(x, y + .03, .05), disc(a - .026, y - .055, .022), disc(a - .066, y - .025, .021)])
    if name == "note": return one * np.maximum.reduce([disc(x + .03, (y + .055) * 1.25, .036), ((np.abs(x) < .007) & (np.abs(y - .01) < .07)) * 1.0, ((np.abs(x - .03) < .036) & (np.abs(y - .06 + (x - .03) * .4) < .013)) * 1.0])
    return one * np.maximum(disc(x, y, .046), polar(x, y, 10, .040, .095) - disc(x, y, .058))
def pictures_():
    """The weave tiles and the fold sheets of sheets.py as pictures for the preview: slope across, slope up, shade."""
    import bpy, sheets as S_; out = {"micro": {}, "fold": {}}
    def img(name, nx, ny, sh): n = nx.shape[0]; im = bpy.data.images.new(name, n, n, float_buffer=True); im.colorspace_settings.name = "Non-Color"; px = np.ones((n, n, 4), "f4"); px[..., 0], px[..., 1], px[..., 2] = nx[::-1] * .5 + .5, ny[::-1] * .5 + .5, sh[::-1]; im.pixels.foreach_set(px.ravel()); im.update(); return im
    for k, (h, sh, a) in zip(MICRO, S_.micro()):
        T = (*S_.slopes(h - h.mean(), 2.6 * a), np.clip(sh * np.ones_like(h), 0, 1.25) / 1.25)
        if k in S_.PHOTO:
            try: T = S_.photo(*S_.PHOTO[k])
            except Exception as e: print("no photo", k, repr(e)[:120])
        out["micro"][k] = img("m" + k, *T)
    for k, c in zip(SHEETS, S_.folds()): c.h = S_.blur(c.h, 1.6, False); nx, ny = S_.slopes(c.h, c.n / (c.box[1] - c.box[0]), False)[0], S_.slopes(c.h, c.n / (c.box[3] - c.box[2]), False)[1]; px = c.n / (c.box[1] - c.box[0]); low = S_.blur(c.h, .10 * px, False); out["fold"][k] = img("f" + k, nx, ny, np.clip(1 + (c.h - low) * 9, .55, 1.12) / 1.25)
    return out
def hands(B, ids, opt):
    """Do arms and hands go through a garment? Per shape and moment: how many points of forearm and hand lie inside its trunk or skirt, how deep, and where (pattern height; angle: 0 = its left, 90 = front). "skin": the same for the bare hips, which no garment can mend."""
    import clips; from mathutils.bvhtree import BVHTree; hb = [BONES.index(b + s) for s in "LR" for b in ("fore", "hand", "thumb", "indx", "indt", "fing", "tip")]; I = np.where(B.W[:, hb].sum(axis=1) > .9)[0][::3]; q = int(opt.get("q", 0)); sp = float(opt.get("spread", 0))      # spread: turns the arms outwards by so many degrees
    for n in ids:
        if n == "top:skin": P, Wt = B.V, B.W; fs = [f for f, z in zip(B.F, B.zone) if z in ("belly", "hips", "thighA")]
        else: m, kw = PARTS[n](B, q); P, Wt = np.array(m.v), np.array(m.w); fs = [f for f, a in zip(m.f, m.a) if a[2] in ("skirt", "torso", "under") and a[0] != "skin" and max(m.v[i][1] for i in f) < up(4.0)]
        for w, mix in WHO.items():
            if w in ("girl", "oldman", "slim"): continue
            line = []
            for c, t in [("idle", 0), ("idle", .5)] + [("walk", x / 6) for x in range(6)]:
                goal = clips.CLIPS[c]["fn"](t); X = posed(B, B.shaped(P, Wt, mix), Wt, mix, goal, sp); hp = posed(B, B.shaped(B.V[I], B.W[I], mix), B.W[I], mix, goal, sp); tr = BVHTree.FromPolygons([Vector(p) for p in X], fs); mid = X[sorted({i for f in fs for i in f})].mean(axis=0); worst, cnt, at = 0, 0, None
                for p in hp:
                    d = unit((p - mid) * V3(1, 0, 1)); o = p.copy(); hit = []
                    for _ in range(6):
                        h = tr.ray_cast(Vector(o), Vector(d), .6)
                        if h[0] is None: break
                        hit.append((float(np.dot(np.array(h[0]) - p, d)), h[2])); o = np.array(h[0]) + d * .002
                    if hit and len([1 for a, b in zip([-1] + [x[0] for x in hit], [x[0] for x in hit]) if b - a > .03]) % 2:
                        cnt += 1; f = fs[hit[-1][1]]
                        if hit[-1][0] > worst: worst = hit[-1][0]; g = P[list(f)].mean(axis=0); at = (round(dn(g[1]), 2), round(math.degrees(math.atan2(g[2], g[0]))))
                line.append(f"{c}{t:.1f}:{cnt}/{worst:.2f}{at or ''}" if cnt else f"{c}{t:.1f}:-")
            print(n, w, " ".join(line), flush=True)
def beneath(m, N, coats, base, gap=.03, most=.08, top=4.7):
    """fitted() of figure.js for the preview: what is worn under a jacket goes under its cloth, point by point (levels 0 and 1)."""
    from mathutils.kdtree import KDTree; from mathutils import Vector; CP = []
    for c, kw in coats: us = {i for f, a in zip(c.f, c.a) if a[0] != "skin" for i in f}; N = kw.get("normals"); N = c.normals() if N is None or len(N) != len(c.v) else N; CP += [(np.asarray(c.v[i], float), unit(np.asarray(N[i], float))) for i in us]
    kd = KDTree(len(CP)); [kd.insert(Vector(p), i) for i, (p, _) in enumerate(CP)]; kd.balance(); N = m.normals() if N is None or len(N) != len(m.v) else N; out = []
    for i, v in enumerate(m.v):
        v = np.asarray(v, float); out.append(v)
        if v[1] > top and abs(v[0]) < .36: continue
        c = next((c for c in kd.find_n(Vector(v), 16) if c[2] < .15 and float(np.dot(CP[c[1]][1], N[i])) >= .3), None)
        if not c: continue
        p, u = CP[c[1]]; s = float(np.dot(v - p, u)); off = math.sqrt(max(0, c[2] ** 2 - s * s)); low = base * (1 - smooth(4.7, 4.95, v[1])); g = gap + .02 * (base > 0 and v[1] > 4.5 and abs(v[0]) > .36)
        if s <= .075 and s > low - g + 1e-9: k = min(most, s - low + g) * (1 - smooth(.05, .12, off)); out[-1] = v - u * k if k > .002 else v
    return out
def look(B, name, ids, opt):
    """A sheet: one row per garment (its id under it), one column per person, moment and direction (views=woman/25/idle@0,heavy/180/sit or who=, turn=, pose=). The cloth is drawn as figure.js draws it: weave, folds, pattern=dots. Bright green = a place without skin in the app (must never show). per=2: two garments side by side."""
    import bpy, importlib, hair, rig, clips; from mathutils import Matrix; from mathutils.kdtree import KDTree
    lin = lambda h: np.array([(lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)]); hx = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); to = lambda c: "#" + "".join(f"{int(round(max(0, min(1, x)) * 255)):02x}" for x in c); lum = lambda h: float(np.dot(hx(h), (.3, .59, .11)))
    q, made = int(opt.get("q", 0)), {}
    for x in opt.get("with", "").replace("+", " ").split():
        try: x in PARTS or importlib.import_module({"jacket": "clothes_outer", "neck": "clothes_outer", "bottom": "clothes_bottoms", "bag": "clothes_bags"}[x.split(":")[0]]) if x != "bottom:jeans" and not x.startswith("shoes") else None
        except Exception as e: print("not readable now:", x, repr(e)[:200])
    def get(n, lv=q):
        if (n, lv) not in made:
            try: made[(n, lv)] = {**hair.PARTS, **PARTS}[n](B, lv) or (Mesh(), {})
            except Exception: import traceback; print("BROKEN", n, lv, " | ".join(traceback.format_exc().splitlines()[-5:]), flush=True); made[(n, lv)] = (Mesh(), {})
        return made[(n, lv)]
    near = opt.get("near", "torso"); W_, H_, cy, hh = {"torso": (300, 380, .70, .62), "body": (230, 520, .53, 1.14), "neck": (380, 330, .87, .30), "dress": (300, 480, .58, .92), "chest": (420, 420, .72, .42)}[near]; k = float(opt.get("size", 1)); W_, H_ = int(W_ * k), int(H_ * k); hh *= float(opt.get("zoom", 1)); cy += float(opt.get("lift", 0)); per = int(opt.get("per", 1))
    views = [tuple(v.split("/")) for v in opt["views"].split(",")] if "views" in opt else [(w, t, p) for w in opt.get("who", "woman,man").split(",") for p in opt.get("pose", "idle@0.1").split(",") for t in opt.get("turn", "25,180").split(",")]; group = []
    for w, t, p in views: (group[-1][2].append(float(t)) if group and group[-1][:2] == [w, p] else group.append([w, p, [float(t)]]))
    sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; sc.render.engine = "CYCLES"; sc.cycles.samples = int(opt.get("spp", 10)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 2; sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y = W_, H_; wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes["Background"].inputs[0].default_value = (*lin("#b4c4d2"), 1); wd.node_tree.nodes["Background"].inputs[1].default_value = .75
    sun = bpy.data.lights.new("s", "SUN"); sun.energy = 2.9; sun.angle = .06; sun.use_shadow = opt.get("shadow", "1") == "1"; sun.color = (1, .94, .86); so = bpy.data.objects.new("s", sun); bpy.context.collection.objects.link(so); cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; co = bpy.data.objects.new("c", cam); bpy.context.collection.objects.link(co); sc.camera = co; mats = {}; PIC = pictures_() if opt.get("app", "1") == "1" else None; pat = {}
    def patimg(n):
        if n not in pat: M = mask(n); im = bpy.data.images.new("pat" + n, M.shape[1], M.shape[0], float_buffer=True); im.colorspace_settings.name = "Non-Color"; px = np.ones((*M.shape, 4), "f4"); px[..., :3] = M[..., None]; im.pixels.foreach_set(px.ravel()); im.update(); pat[n] = im
        return pat[n]
    def mat(ro, me, mic="plain", fold=None, pt=None):
        """The surface as figure.js draws it: weave and folds bend the light and darken their hollows."""
        k = (round(ro, 2), round(me, 2), mic, fold, pt)
        if k in mats: return mats[k]
        mt = bpy.data.materials.new(str(k)); mt.use_nodes = True; nt = mt.node_tree; bs = nt.nodes["Principled BSDF"]; at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "col"; bs.inputs["Roughness"].default_value = ro; bs.inputs["Metallic"].default_value = me; mats[k] = mt; col = at.outputs[0]
        if PIC:
            N_ = nt.nodes.new; ln = nt.links.new; uv = N_("ShaderNodeUVMap").outputs[0]; slope = None
            def mth(op, a, b=None):
                n = N_("ShaderNodeVectorMath"); n.operation = op
                for i, v in enumerate((a, b)):
                    if v is None: continue
                    if isinstance(v, tuple): n.inputs[i].default_value = v
                    else: ln(v, n.inputs[i])
                return n.outputs["Value"] if op == "DOT_PRODUCT" else n.outputs[0]
            if pt: t = N_("ShaderNodeTexImage"); t.image = patimg(pt[0]); t.extension = "CLIP"; ln(mth("DIVIDE", mth("SUBTRACT", uv, (-2.0, 1.5, 0)), (4.0, 3.6, 1.0)), t.inputs[0]); mx = N_("ShaderNodeMix"); mx.data_type = "RGBA"; ln(t.outputs[0], mx.inputs[0]); ln(col, mx.inputs[6]); mx.inputs[7].default_value = (*lin(pt[1]), 1); col = mx.outputs[2]
            for im, off, size, amp, dark in ((PIC["micro"].get(mic), (0, 0, 0), (MICRO_SIZE[MICRO.index(mic)],) * 2, 2.0, .85), (PIC["fold"].get(fold), (SHEET_BOX[fold][0], SHEET_BOX[fold][2], 0) if fold else 0, (SHEET_BOX[fold][1] - SHEET_BOX[fold][0], SHEET_BOX[fold][3] - SHEET_BOX[fold][2]) if fold else 0, 2.4, .75)):
                if im is None: continue
                t = N_("ShaderNodeTexImage"); t.image = im; ln(mth("DIVIDE", mth("SUBTRACT", uv, off), (*size, 1.0)), t.inputs[0]); sl = mth("MULTIPLY", mth("SUBTRACT", t.outputs[0], (.5, .5, 0)), (amp, amp, 0)); slope = sl if slope is None else mth("ADD", slope, sl)
                sp = N_("ShaderNodeSeparateColor"); ln(t.outputs[0], sp.inputs[0]); mm = N_("ShaderNodeMath"); mm.operation = "MULTIPLY_ADD"; ln(sp.outputs[2], mm.inputs[0]); mm.inputs[1].default_value = 1.25 * dark; mm.inputs[2].default_value = 1 - dark; col = mth("MULTIPLY", col, mm.outputs[0])
            d2 = mth("DOT_PRODUCT", slope, slope); a = N_("ShaderNodeMath"); a.operation = "MINIMUM"; ln(d2, a.inputs[0]); a.inputs[1].default_value = .95; b = N_("ShaderNodeMath"); b.operation = "SUBTRACT"; b.inputs[0].default_value = 1; ln(a.outputs[0], b.inputs[1]); c = N_("ShaderNodeMath"); c.operation = "SQRT"; ln(b.outputs[0], c.inputs[0]); cb = N_("ShaderNodeCombineXYZ"); ln(c.outputs[0], cb.inputs[2]); full = mth("ADD", mth("MULTIPLY", mth("ADD", slope, cb.outputs[0]), (.5, .5, .5)), (.5, .5, .5)); nm = N_("ShaderNodeNormalMap"); ln(full, nm.inputs["Color"]); ln(nm.outputs[0], bs.inputs["Normal"])
        nt.links.new(col, bs.inputs["Base Color"]); return mt
    plain_ = lambda: mats.setdefault("text", bpy.data.materials.new("text"))
    def draw(P, m, cols, kw=None, pt=None):
        kw = kw or {}; sf = kw.get("meta", {}).get("mats", {}); me = bpy.data.meshes.new("p"); me.from_pydata([(p[0], -p[2], p[1]) for p in P], [], [list(f) for f in m.f]); ca = me.color_attributes.new("col", "FLOAT_COLOR", "CORNER"); buf = np.ones((len(me.loops), 4), "f4"); keys, li = {}, 0; uvf, sh_ = kw.get("uv"), kw.get("sheet"); uvl = me.uv_layers.new(name="u") if uvf and PIC else None; ub = np.zeros((len(me.loops), 2), "f4")
        for i, (f, a) in enumerate(zip(m.f, m.a)):
            if uvl: fc = np.mean([m.v[j] for j in f], axis=0); ub[li:li + len(f)] = [uvf(m.v[j], a, fc) for j in f]
            buf[li:li + len(f), :3] = lin(cols.get(a[0], "#ff00ff")) * a[1]; li += len(f); z = sf.get(a[0]) or SLOT[a[0]]; kk = (z[1], z[2] if len(z) > 2 else SLOT[a[0]][2] if a[0] not in sf else 0, *((z[0], sh_(a) if callable(sh_) else sh_, pt if a[0] == "top" else None) if uvl else ()))
            if kk not in keys: keys[kk] = len(me.materials); me.materials.append(mat(*kk))
            me.polygons[i].material_index = keys[kk]
        ca.data.foreach_set("color", buf.ravel()); (uvl.data.foreach_set("uv", ub.ravel()) if uvl else None); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); ob = bpy.data.objects.new("p", me); bpy.context.collection.objects.link(ob)
        nn = kw.get("normals"); Z = kw.get("turned") if opt.get("own", "1") == "1" else None
        if Z is not None and len(Z) == len(P): me.normals_split_custom_set_from_vertices([(z[0], -z[2], z[1]) for z in Z]); return ob
        if nn is not None and opt.get("own", "1") == "1" and len(P) == len(nn) and getattr(m, "rest", None) is not None:      # the normals the file brings with it, turned with the cloth
            u = Mesh(); u.v, u.f, u.a = m.rest, m.f, m.a; A0, A1 = np.array(u.normals()), None; u.v = list(P); A1 = np.array(u.normals()); D = np.asarray(nn) - A0; Z = A1 + D; Z /= np.maximum(np.linalg.norm(Z, axis=1), 1e-9)[:, None]; me.normals_split_custom_set_from_vertices([(z[0], -z[2], z[1]) for z in Z])
        return ob
    def goals(spec):
        n, t = (spec.split("@") + ["0"])[:2]
        if n not in clips.CLIPS and n not in ("sit", "reach"):
            for m_ in ("clips_moves", "clips_work"):
                try: importlib.import_module(m_)
                except Exception as e: print("clips not loaded:", m_, repr(e)[:200])
        if n in clips.CLIPS: return clips.CLIPS[n]["fn"](float(t))
        if n == "sit": return dict(hips=(0, -1.42, -.30), footL=dict(at=(.02, 0, 1.12), yaw=.08, pole=(.05, 1, .6)), footR=dict(at=(.02, 0, 1.12), yaw=.08, pole=(.05, 1, .6)), armL=clips.hang(.45, .14, .85), armR=clips.hang(.45, .14, .85))
        return dict(clips.CLIPS["idle"]["fn"](0), armL=clips.hang(1.5, .5, .4), armR=clips.hang(.1, .1, 1.5))      # reach: one arm up, one bent
    nr = -(-len(ids) // per); sheet = np.ones((H_ * nr, W_ * len(views) * per, 4), "f4"); tmp = os.path.join(OUT, "_t.png"); os.makedirs(OUT, exist_ok=True); extra = [x for x in opt.get("with", "bottom:jeans+shoes:sneakers").split("+") if x]; pats = [x for x in opt.get("pattern", "").split("+") if x]
    for ri, n in enumerate(ids):
        ci = (ri % per) * len(views); row = ri // per; tint = TINT[(ri + int(opt.get("tint", 0))) % len(TINT)] if "top" not in opt else "#" + opt["top"]; ps = [n] + [x for x in extra if not (x.startswith("bottom") and n in ("top:dress", "top:sundress"))]; hide = set(); [hide.update(get(x)[1].get("meta", {}).get("hide", ())) for x in ps]; bare_ = q < 2 and any(a[0] == "skin" and any(abs(get(n)[0].v[i][0]) > .8 for i in f) for f, a in zip(get(n)[0].f, get(n)[0].a)); (hide.discard("uparmA") if bare_ else None); pt = (pats[ri % len(pats)], "#" + opt.get("pc", "FBF3E2")) if pats else None
        for w, spec, turns in group:
            skin, hc, sty, face = SKINS[w]; mix = WHO[w]; cols = dict(skin=skin, hair=hc, top=tint, top2=to(hx(tint) * .82) if lum(tint) > .72 else to(hx(tint) * .72 + .28), bottom="#46597A", bottom2="#36455F", button="#B9B2A4" if lum(tint) > .85 else "#EFE9DC", white="#FBF8F1", acc="#F2B33D", metal="#C9CDD6", gold="#E8B437", dark="#3A3340", black="#26232B", eye="#F4F0EA", cream="#F6EBD2", shoes="#F1EDE4", shoes2="#D8D2C6", sole="#EFE8DA", leather="#8C5A34", neck="#D94848", jacket="#4A5A48", jacket2="#6A7A68", bag="#8C5A34", bag2="#6A4228")
            b = B.as_mesh(); Z_ = app_zone(B); b.f = [f for f, z in zip(B.F, Z_) if z not in hide]
            if q: nn = B.as_mesh().orient().normals(); b.v = [p - nn[i] * (.030 if q == 1 else .040) if abs(p[0]) < .62 and 4.5 < p[1] < B.neck(math.atan2(p[0], p[2] + .01), 0)[1] else p for i, p in enumerate(b.v)]
            zn = [z for z in Z_ if z not in hide]; cols["lash"] = "#19E04A"
            b.a = [("lash", 1, "") if z in ("chest", "belly", "hips", "collar") else ("bottom", 1, "") if z[:5] in ("thigh", "shinA") and not n.endswith("dress") else ("black" if B.slot[f[0]] == "eye" and np.linalg.norm(np.array(B.V[list(f)].mean(axis=0))[:2] - (math.copysign(.126, B.V[f[0]][0]), 5.59)) < .030 else "eye" if B.slot[f[0]] == "eye" else "skin", 1.0, "") for f, z in zip(b.f, zn)]
            if q < 2:      # fitted(skin, cloth) of figure.js: the skin goes under the cloth
                cl = [get(x) for x in ps if x.split(":")[0] in ("top", "bottom", "jacket")]; CP = []
                for m0, kw0 in cl: us = {i for f, a in zip(m0.f, m0.a) if a[0] != "skin" for i in f}; nn0 = kw0.get("normals"); nn0 = m0.normals() if nn0 is None or len(nn0) != len(m0.v) else nn0; CP += [(m0.v[i], nn0[i]) for i in us]
                if CP:
                    kd0 = KDTree(len(CP)); [kd0.insert(Vector(p), i) for i, (p, _) in enumerate(CP)]; kd0.balance(); bn = B.as_mesh().orient().normals(); b.v = list(b.v)
                    for i in {i for f in b.f for i in f}:
                        p = np.asarray(b.v[i])
                        if p[1] > 4.95 and abs(p[0]) < .36: continue
                        c_ = next((c for c in kd0.find_n(Vector(p), 12) if c[2] < .15 and float(np.dot(CP[c[1]][1], bn[i])) >= .3), None)
                        if not c_: continue
                        u_ = np.asarray(CP[c_[1]][1], float); u_ = u_ / (np.linalg.norm(u_) or 1); s_ = float(np.dot(p - CP[c_[1]][0], u_)); of = math.sqrt(max(0, c_[2] ** 2 - s_ * s_))
                        if -.035 < s_ <= .075: b.v[i] = p - u_ * min(.08, s_ + .035) * (1 - smooth(.05, .12, of))
            shp = lambda P, Wt: B.shaped(P, Wt, mix, face); V_ = lambda P, Wt: posed(B, shp(P, Wt), Wt, mix, goals(spec)); Tn = lambda N, Wt: posed(B, None, Wt, mix, goals(spec), normals=N); obs = [draw(V_(b.v, b.w), b, dict(cols, skin="#4060ff") if opt.get("mark") else cols, dict(turned=Tn(B.as_mesh().orient().normals(), b.w)))]; obs[0].visible_shadow = False
            for x in ps + (["style:" + sty] if opt.get("hair", "1") == "1" else []):
                m0, kw = get(x, 2 if x.startswith("style") else q); m = m0.copy(); m.rest = [np.array(v) for v in m.v]; over_ = dict(bottom=("top", "jacket"), top=("jacket",)).get(x.split(":")[0], ()); gone = {c for y in ps if y.split(":")[0] in over_ for c in get(y)[1].get("meta", {}).get("covers", ())}; keep = [i for i, t in enumerate(m.a) if t[2] not in gone and t[2][:3] not in gone]; m.f = [m.f[i] for i in keep]; m.a = [m.a[i] for i in keep]
                if bare_ and x == n: k_ = [i for i, (f, t) in enumerate(zip(m.f, m.a)) if not (t[0] == "skin" and all(abs(m.v[j][0]) > .7 for j in f))]; m.f = [m.f[i] for i in k_]; m.a = [m.a[i] for i in k_]; sk_ = {j for f, t in zip(m.f, m.a) if t[0] == "skin" for j in f}; vis = sorted({j for f in b.f for j in f if 4.2 < b.v[j][1] < 5.3}); kd = KDTree(len(vis)); [kd.insert(Vector(b.v[j]), j) for j in vis]; kd.balance(); BN = B.as_mesh().orient().normals(); near_ = {i: kd.find(Vector(m.v[i])) for i in sk_}; m.v = [v - BN[near_[i][1]] * min(.08, max(0, float(np.dot(v - b.v[near_[i][1]], BN[near_[i][1]])) + .014)) if i in sk_ and near_[i][2] < .15 else v for i, v in enumerate(m.v)]      # bareArms() and fitted(join) of figure.js
                if not m.f: continue
                if q < 2 and x.split(":")[0] in ("top", "bottom") and any(y.startswith("jacket:") for y in ps): m.v = beneath(m, kw.get('normals'), [get(y) for y in ps if y.startswith("jacket:")], .028 if x[:4] == "top:" else 0)
                if x.startswith("top:") and any(y.startswith("jacket:") for y in ps): N_ = kw.get("normals"); N_ = m0.normals() if N_ is None or len(N_) != len(m.v) else N_; m.v = [v - N_[i] * V3(1, 0, 1) * (.028 if q < 2 else .055) * (1 - smooth(4.7, 4.95, v[1])) for i, v in enumerate(m.v)]      # as figure.js does it: what lies under an open jacket stays under it
                nn = kw.get("normals"); nn = m0.normals() if nn is None or len(nn) != len(m.v) else nn; obs.append(draw(V_(m.v, m.w), m, cols, dict(kw, turned=Tn(nn, m.w)), pt if x == n else None))
            hd = V_(np.array([B.SC]), [W(head=1)])[0]; tall = hd[1] if spec.split("@")[0] != "sit" else hd[1] + 1.2; tgt = V3(hd[0] * .6, hd[1] - tall * (1 - cy), 0)
            for tr in turns:
                r, el = math.radians(tr), math.radians(float(opt.get("up", 6))); d = V3(math.sin(r) * math.cos(el), math.sin(el), math.cos(r) * math.cos(el)); e = tgt + d * 14; x = unit(np.cross(V3(0, 1, 0), d)); y = np.cross(d, x); Bx = lambda v: (v[0], -v[2], v[1]); M = Matrix([[Bx(x)[i], Bx(y)[i], Bx(d)[i], Bx(e)[i]] for i in range(3)] + [[0, 0, 0, 1]]); co.matrix_world = M; h_ = tall * hh; cam.ortho_scale = h_ * max(1, W_ / H_); cu = bpy.data.curves.new("t", "FONT"); cu.body = n.split(":")[1] + f"  {w}" + (f"  {pt[0]}" if pt else ""); cu.size = h_ * .045; tx = bpy.data.objects.new("t", cu); bpy.context.collection.objects.link(tx); tx.matrix_world = M @ Matrix.Translation((-h_ * W_ / H_ * .47, -h_ * .485, -2)); cu.materials.append(plain_()); so.rotation_euler = (math.radians(50), 0, math.radians(38) + r)
                sc.render.filepath = tmp; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(tmp); a = np.empty(W_ * H_ * 4, "f4"); im.pixels.foreach_get(a); bpy.data.images.remove(im); y0 = H_ * (nr - 1 - row); a = a.reshape(H_, W_, 4); a[:, 0] = a[0] = 1; sheet[y0:y0 + H_, ci * W_:(ci + 1) * W_] = a; ci += 1; bpy.data.objects.remove(tx); bpy.data.curves.remove(cu)
            for o in obs: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        print(n, "triangles", sum(len(f) - 2 for f in get(n)[0].f), flush=True)
    os.remove(tmp); sheet[..., 3] = 1; im = bpy.data.images.new("o", sheet.shape[1], sheet.shape[0]); im.pixels.foreach_set(sheet.ravel()); im.filepath_raw = os.path.join(OUT, f"tops-{name}.jpg"); im.file_format = "JPEG"; im.save(filepath=os.path.join(OUT, f"tops-{name}.jpg"), quality=88); print("picture", sheet.shape)
if __name__ == "__main__":
    import base, time; import clothes_tops as me
    a = sys.argv[sys.argv.index("--") + 1:]; t0 = time.time(); B_ = base.load(); opt = dict(x.split("=", 1) for x in a[1:] if "=" in x); want = [x if ":" in x else "top:" + x for x in a[1].split(",")] if a[1] != "all" else [n for n in PARTS if OWNER.get(n) == "clothes_tops"]
    if opt.get("count"): [print(n, " / ".join(str(sum(len(f) - 2 for f in PARTS[n](B_, q)[0].f)) for q in range(4)), flush=True) for n in want]
    elif opt.get("hands"): me.hands(B_, want, opt)
    else: me.look(B_, a[0], want, opt)
    print("time", round(time.time() - t0, 1))
