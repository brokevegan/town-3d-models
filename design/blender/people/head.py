# Town people, part 3: the head, sculpted as a distance field (skull, brow ridge, sockets, cheekbones, nose, jaw, chin
# blended into each other) and then caught by one fixed net of points with real loops round the eyes and the mouth.
# The net never changes, so every other face (jaw, nose, eyes, lips, ages) and every expression is simply the same
# points somewhere else: a "morph". Head units: chin 0, crown 1, z forward, x the figure's left.
from core import *
rad = math.radians; tau_ = 2 * math.pi

BASE = dict(
    # skull and face
    skull_w=.340, skull_d=.420, skull_z=-.045, skull_top=1.0, face_w=.268, temple=.010, forehead=0.0, brow=.031, brow_y=.578,
    cheek=.070, cheek_x=.190, cheek_y=.395, cheek_z=.196, fat=0.0, hollow=0.0, jaw_x=.168, jaw_y=.212, jaw_r=.068, chin_y=.058, chin_x=.026, chin_r=.064, chin_z=.290, cleft=0.0, neck=.200,
    # nose
    root_z=.340, bridge_r=.023, bridge_z=.408, tip_y=.336, tip_z=.438, tip_r=.031, wing_x=.032, wing_r=.0205, wing_z=.388, base_y=.300, hump=0.0,
    # eyes: place, half width, heights of the lids, tilt of the outer corner, how far the lids stay open
    eye_x=.146, eye_y=.488, eye_w=.074, eye_up=.039, eye_lo=.025, tilt=.005, peak=-.06, crease=.017, ball=.069, ball_z=.246, open_l=1.0, open_r=1.0, squint=0.0, socket=.034,
    # mouth: height, half width, lips
    mouth_y=.205, mouth_w=.092, up=.026, lo=.034, pout=.017, bow=.006, corner=.001, corner_z=0.0, gape=0.0, jaw_drop=0.0, round=0.0, part=0.0, muzzle=.028, lift_up=0.0, asym=0.0,
    # brows (they are painted, so moving the skin moves them): inner end, middle, outer end
    b_in=0.0, b_mid=0.0, b_out=0.0, frown=0.0, asymb=0.0,
    # signs of age
    sag=0.0, folds=0.0)

def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def ell(p, c, r): q = (p - np.array(c)); r = np.array(r); k0 = np.linalg.norm(q / r, axis=1); k1 = np.linalg.norm(q / (r * r), axis=1); return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
def cap(p, a, b, ra, rb=None):
    a, b = np.array(a, float), np.array(b, float); rb = ra if rb is None else rb; pa, ba = p - a, b - a; h = np.clip(pa @ ba / (ba @ ba), 0, 1); return np.linalg.norm(pa - h[:, None] * ba, axis=1) - (ra + (rb - ra) * h)
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def ga(x, s): return np.exp(-(x / s) ** 2)

_CV = {}
def curve(pts, s=.022):
    """A soft line through (height, value) pairs, as a dense table."""
    k = tuple((round(float(a), 5), round(float(b), 5)) for a, b in pts)
    if k not in _CV: x = np.linspace(-.6, 1.4, 401); y = np.interp(x, [a for a, b in k], [b for a, b in k]); g = np.exp(-(np.arange(-20, 21) * .005 / s) ** 2); _CV[k] = (x, np.convolve(np.pad(y, 20, "edge"), g / g.sum(), "valid"))
    return _CV[k]
def field(q, P):
    """Distance to the head's surface (roughly), for many points at once; left and right are the same."""
    p = q.copy(); p[:, 0] = np.abs(p[:, 0]); g = lambda k: P[k]; drop = g("jaw_drop"); top = g("skull_top")
    d = ell(p, (0, top - .372, g("skull_z")), (g("skull_w"), .372, g("skull_d")))
    d = smin(d, ell(p, (0, .605, .072), (g("face_w") + .018, .29, .294 + g("forehead"))), .10)            # forehead
    # the front of the face: a profile per height (half width, front, back), rounded across; then one continuous jaw bone
    fat = g("fat"); jw = g("jaw_x") + g("jaw_r") * .66; W_ = curve([(-.1, .10), (.05, jw * .62), (.12, jw * .86), (g("jaw_y"), jw + fat * .7), (.30, lerp(jw, g("face_w"), .60) + fat * .8), (g("cheek_y"), g("face_w") - .004 + fat * .4), (.49, g("face_w") + .002), (.60, g("face_w") + .004), (.72, g("face_w") - .006), (.9, .20)])
    Z_ = curve([(-.1, .29), (.04, .296), (.12, .300), (g("mouth_y"), .312), (.30, .318), (.395, .320), (.49, .318), (.58, .336), (.68, .344), (.80, .300), (.95, .20)]); B_ = curve([(-.1, .05), (.12, .07), (.22, .10), (.32, .18), (.42, .27), (.6, .34), (.95, .30)])
    y, x, z = p[:, 1], p[:, 0], p[:, 2] - .02; w, f, bk = np.interp(y, *W_), np.interp(y, *Z_) - .02, np.interp(y, *B_); n_ = 2.15 + fat * 9; r = ((x / w) ** n_ + (np.abs(z) / np.where(z > 0, f, bk)) ** n_ + 1e-12) ** (1 / n_); face = np.sqrt(x * x + z * z + 1e-9) * (1 - 1 / np.maximum(r, .2)) * .86
    face = smax(face, g("chin_y") + .012 + .30 * np.maximum(0, .22 - z) ** 1.2 - drop * .85 - y, .05); face = smax(face, y - .74, .10); d = smin(d, face, .06)
    J0, J1, J2, J3 = (g("jaw_x"), g("jaw_y"), -.012), (g("jaw_x") * .90, lerp(g("chin_y"), g("jaw_y"), .50) - drop * .35, .105), (g("chin_x") + .066, lerp(g("chin_y"), g("jaw_y"), .10) - drop * .75, g("chin_z") - .078), (0, g("chin_y") + .004 - drop, g("chin_z") - .016); jr = g("jaw_r") * .76
    jaw = smin(smin(cap(p, J0, J1, jr, jr), cap(p, J1, J2, jr, g("chin_r") * .84), .03), cap(p, J2, J3, g("chin_r") * .84, g("chin_r") * .94), .03); d = smin(d, jaw, .055)
    d = smin(d, cap(p, J0, (.250, .43, -.02), jr, .050), .06)
    d = smin(d, ell(p, (0, g("chin_y") + .006 - drop, g("chin_z") + .006), (g("chin_r") * .72 + g("chin_x"), g("chin_r") * .84, g("chin_r") * .84)), .05)       # chin
    d = smin(d, ell(p, (g("cheek_x") - .004, g("cheek_y"), g("cheek_z") - .008), (g("cheek"), .046, .066)), .085)       # cheekbone
    if g("hollow"): d = smax(d, -ell(p, (.236, .275, .225), (.05, .075, .05 + g("hollow"))), .10)
    if g("temple"): d = smax(d, -ell(p, (.375 - g("temple"), .62, .150), (.05, .11, .12)), .08)
    d = smin(d, cap(p, (.026, g("brow_y") - .012, .350), (.196, g("brow_y") + .008, .256), g("brow"), g("brow") * .82), .055)     # brow ridge
    d = smax(d, -ell(p, (g("eye_x") + .002, g("eye_y") + .002, .392), (.092, .052, .058 + g("socket"))), .045)  # sockets
    d = smax(d, -ell(p, (.052, g("eye_y") + .010, .372), (.020, .045, .030)), .035)                          # beside the root of the nose
    d = smin(d, ell(p, (0, g("mouth_y") + .010 - drop * .35, .262), (.125, .094, .080 + g("muzzle"))), .055)                 # the teeth behind the lips
    d = smax(d, -ell(p, (0, .118 - drop * .7, .400), (.070, .016, .030)), .035)                               # the dip above the chin
    # nose: root, bridge, tip, wings with their crease, the wall between the nostrils
    rb = g("bridge_r"); mid = (0, (.532 + g("tip_y")) / 2, (g("root_z") + g("tip_z")) / 2 + .003 + g("hump")); n = smin(cap(p, (0, .556, g("root_z") - .012), mid, rb * 1.0, rb * .95), cap(p, mid, (0, g("tip_y") + .010, g("tip_z") - g("tip_r") * .45), rb * .95, g("tip_r") * .80), .02)
    n = smin(n, ell(p, (0, g("tip_y"), g("tip_z") - g("tip_r") * .25), (g("tip_r") * .98, g("tip_r") * .86, g("tip_r"))), .020)
    n = smin(n, cap(p, (g("tip_r") * .38, g("tip_y") - .004, g("tip_z") - g("tip_r") * .30), (g("wing_x"), g("base_y") + .022, g("wing_z") + .012), g("tip_r") * .55, g("wing_r") * .8), .014)
    n = smin(n, ell(p, (g("wing_x"), g("base_y") + .017, g("wing_z")), (g("wing_r"), g("wing_r") * .90, g("wing_r") * 1.35)), .014)
    n = smin(n, cap(p, (0, g("base_y") + .002, g("wing_z") - .02), (0, g("tip_y") - g("tip_r") * .60, g("tip_z") - g("tip_r") * .62), .0115, .014), .012)
    n = smax(n, -ell(p, (.0165 + (g("wing_x") - .032) * .5, g("base_y") + .000, g("wing_z") + .022), (.0095, .012, .019)), .008)           # nostrils
    d = smin(d, n, .020)
    # the groove under the nose, the folds beside the mouth, a dimpled chin
    d = d + .0045 * ga(p[:, 0], .010) * sm(g("mouth_y") + .02, g("mouth_y") + .045, p[:, 1]) * (1 - sm(g("base_y") - .012, g("base_y") + .004, p[:, 1])) * (p[:, 2] > .2)
    fo = .0016 + g("folds"); d = d + fo * ga(p[:, 0] - (.060 + (.315 - p[:, 1]) * .46), .013) * sm(.15, .20, p[:, 1]) * (1 - sm(.285, .32, p[:, 1])) * (p[:, 2] > .15)
    if g("sag"): d = smin(d, ell(p, (.160, .128 - drop * .5, .165), (.052, .052, .052 + g("sag"))), .06)
    if g("cleft"): d = d + g("cleft") * ga(p[:, 0], .013) * ga(p[:, 1] - g("chin_y"), .032) * (p[:, 2] > .2)
    nr = g("neck") * .80; return smin(d, cap(p, (0, .26, nr - g("neck") * 1.52), (0, -.40, nr - g("neck") * 1.44), nr, nr * .94), .07)   # slimmer than the body's own neck, which covers it
def cast(o, d, P, far=1.0):
    """From points o along directions d, from outside in: the outermost surface."""
    t = np.full(len(o), far); live = np.arange(len(o))
    for _ in range(110):
        f = field(o[live] + d[live] * t[live][:, None], P); t[live] = np.maximum(t[live] - f * .72, 0.0); live = live[(np.abs(f) > 3e-5) & (t[live] > 0)]
        if not len(live): break
    return o + d * t[:, None]
def grad(p, P, e=2e-3):
    G = np.stack([field(p + np.array(v) * e, P) - field(p - np.array(v) * e, P) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], axis=1); return G / np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-9)

# ---------- the net ----------
HALF = [0, 3.0, 6.2, 10.0, 13.3, 16.7, 20.2, 23.8, 27.6, 31.6, 35.8, 40.2, 44.8, 49.5, 54.5, 60, 66.5, 74, 82, 90, 99, 110, 123, 137, 152, 166]
COLS = [-a for a in reversed(HALF[1:])] + HALF + [180]            # degrees round the head
ROWS = [("o", .16, .03, -72), ("o", .16, .03, -56), ("o", .16, .03, -43)] + [("h", y) for y in (.014, .044, .076, .106, .135, .170, .205, .240, .270, .286, .299, .311, .324, .340, .361, .390, .424, .456, .488, .522, .552, .578, .604, .634, .668, .706)] + [("o", .62, -.02, e) for e in (18, 27, 37, 48, 60, 74)]
C0 = COLS.index(0); NC = len(COLS); NR = len(ROWS); RW = {r[1]: i for i, r in enumerate(ROWS) if r[0] == "h"}
EYE = (C0 + 3, C0 + 13, RW[.424], RW[.552])      # columns and rows of the block the left eye sits in
MOU = (C0 - 6, C0 + 6, RW[.135], RW[.270])
def rim(b):
    """The block's border, once round: from the middle of the inner side up, over the top, down the outside and back below."""
    c0, c1, r0, r1 = b; rm = (r0 + r1) // 2
    return [(r, c0) for r in range(rm, r1)] + [(r1, c) for c in range(c0, c1)] + [(r, c1) for r in range(r1, r0, -1)] + [(r0, c) for c in range(c1, c0, -1)] + [(r, c0) for r in range(r0, rm)]
NE = len(rim(EYE)); NM = len(rim(MOU)); BS, BA = 20, [0, 9, 17, 25, 29, 42, 58, 80]  # the eyeball: points round it, rings (degrees)
class Net:
    """Which points there are, and the faces between them; places come from `places`."""
    def __init__(s):
        s.id, s.kind = {}, []; s.faces = []
        def v(key): s.id[key] = len(s.kind); s.kind.append(key); return s.id[key]
        inside = lambda r, c, b: b[2] < r < b[3] and b[0] < c < b[1]
        EB = [EYE, (2 * C0 - EYE[1], 2 * C0 - EYE[0], EYE[2], EYE[3])]
        for r in range(NR):
            for c in range(NC):
                if not any(inside(r, c, b) for b in EB + [MOU]): v(("g", r, c))
        v(("pole",)); v(("base",)); F = lambda idx, slot, reg="face": s.faces.append((idx, slot, reg)); G = lambda r, c: s.id[("g", r, c % NC)]
        block = lambda r, c, b: b[2] <= r < b[3] and b[0] <= c < b[1]
        for r in range(NR - 1):
            for c in range(NC):
                if not any(block(r, c, b) for b in EB + [MOU]): F((G(r, c), G(r, c + 1), G(r + 1, c + 1), G(r + 1, c)), "skin")
        for c in range(NC): F((G(NR - 1, c), G(NR - 1, c + 1), s.id[("pole",)]), "skin")
        def rings(name, border, slots, flip):
            prev = border; N = len(border)
            for k, sl in enumerate(slots):
                cur = [v((name, k, i)) for i in range(N)]
                for i in range(N): j = (i + 1) % N; q = (prev[i], prev[j], cur[j], cur[i]); F(q if flip else tuple(reversed(q)), sl)
                prev = cur
            return prev
        for name, mirror in (("eL", False), ("eR", True)): rings(name, [G(r, 2 * C0 - c if mirror else c) for r, c in rim(EYE)], ["skin"] * 5 + ["lash", "lash"], mirror)   # orbit, orbit, fold, lid, lid edge | inside
        e = rings("m", [G(r, c) for r, c in rim(MOU)], ["skin"] * 6 + ["maw", "maw"], False)     # out, out, lip edge, fullest, near the line, the line | inside
        m = v(("maw",)); [F((e[(i + 1) % NM], e[i], m), "maw") for i in range(NM)]
        for name in ("bL", "bR"):
            q = v((name, 0, 0)); prev = [v((name, 1, i)) for i in range(BS)]
            for i in range(BS): F((prev[i], prev[(i + 1) % BS], q), "eye")
            for k in range(2, len(BA)):
                cur = [v((name, k, i)) for i in range(BS)]
                for i in range(BS): j = (i + 1) % BS; F((cur[i], cur[j], prev[j], prev[i]), "eye")
                prev = cur
        for nm in ("tu", "tl"):
            t = [[v((nm, k, i)) for i in range(11)] for k in range(3)]
            for k in range(2):
                for i in range(10): F((t[k + 1][i], t[k + 1][i + 1], t[k][i + 1], t[k][i]), "teeth")
NET = Net()

def almond(P, k, side, grow=(0, 0, 0), s=1.0):
    """The eye opening: point k of NE, round from the inner corner over the top. grow = (sideways, up, down) extra. Offsets from the eye's middle."""
    n = NE // 2; w, up, lo = P["eye_w"] * s + grow[0], P["eye_up"] * s + grow[1], P["eye_lo"] * s + grow[2]; op = P["open_l"] if side > 0 else P["open_r"]
    if k == 0: x, y, top = -1, 0, 0
    elif k == n: x, y, top = 1, 0, 0
    else: top = 1 if k < n else -1; j = k if k < n else NE - k; a = math.pi * j / n; x = -math.cos(a); y = math.sin(a) ** .88
    v = y * up * (1 + P["peak"] * x) if top > 0 else -y * lo * (1 + .22 * x) if top < 0 else 0
    if top > 0 and op < 1: v = lerp(-.80 * y * lo if grow[1] == 0 else v * .55, v, op)
    if top < 0: v *= (1 - .55 * P["squint"]) * lerp(.85, 1, op)
    inner = smooth(-.72, -1, x) if x < -.72 else 0; return x * w - .004 * inner * (grow[0] == 0), v + P["tilt"] * x - .004 * inner

def _soft():
    """Grid points of cheeks, jaw and forehead with their neighbours, and how far each may be evened out (not at the nose)."""
    S = []
    for (k, i) in NET.id.items():
        if k[0] != "g" or not 0 < k[1] < NR - 1: continue
        r, c = k[1:]; b = abs(COLS[c]); y = ROWS[r][1] if ROWS[r][0] == "h" else 1; near = [NET.id.get(("g", r + dr, (c + dc) % NC)) for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1))]; w = (.9 if k[1] < 9 and b > 24 else max(smooth(14, 27, b), .55 * (b > 5) * (y > .33) * (b < 24)) if .27 < y < .56 or k[1] < 9 else 0) if .27 < y < .56 or k[1] < 9 else smooth(4, 14, b) if .56 <= y < .62 else .8
        if None not in near and w > 0: S.append((i, near, .55 * w))
    return np.array([a for a, _, _ in S]), np.array([b for _, b, _ in S]), np.array([c for _, _, c in S])[:, None, None]
SOFT = _soft(); SOFT_LOW = [NET.kind[i][1] < 7 for i in SOFT[0]]
def soften(X, n=3):
    i, near, w = SOFT
    for _ in range(n): d = X[near] - X[i][:, None]; k = 1 / np.maximum(np.linalg.norm(d, axis=2, keepdims=True), 1e-4); M = (d * k * w).sum(axis=1) / k.sum(axis=1); X[i, 2] += M[:, 2]; X[i, 0] += M[:, 0] * .7; X[i, 1] += M[:, 1] * np.array([.8 if j else 0 for j in SOFT_LOW])
    return X
JAWLINE = table([(0, 0), (12, .010), (29, .048), (45, .078), (70, .112), (90, .124), (106, .120), (125, .060), (150, 0), (180, 0)])
def places(P):
    """Where every point of the net lies for this face."""
    P = {**BASE, **P}; n = len(NET.kind); X = np.zeros((n, 3)); O, D, at = [], [], []; ey, up, lo_ = P["eye_y"], P["eye_up"], P["eye_lo"]; ty, tr, by = P["tip_y"], P["tip_r"], P["base_y"]
    # features may sit higher or lower than in the net: heights are stretched between fixed points
    fix = [(-.2, -.2), (.014, P["chin_y"] - .042), (.076, P["chin_y"] + .020), (.205, P["mouth_y"]), (.270, lerp(P["mouth_y"], by, .68)), (.299, by - .001), (.311, lerp(by, ty - tr * .85, .55)), (.324, ty - tr * .42), (.340, ty + .007), (.361, ty + .028), (.424, min(ey - lo_ - .038, ey - .062)), (.488, ey), (.552, max(ey + .064, ey + up + .028)), (.604, max(P["brow_y"] + .026, ey + up + .072)), (.706, .712), (1.2, 1.2)]
    even = [f for f in fix if not .25 < f[0] < .40]; IP = lambda T, y: float(np.interp(y, [a for a, b in T], [b for a, b in T])); fy = lambda y, b=0.0: lerp(IP(fix, y), IP(even, y), smooth(14, 32, b)); drop = P["jaw_drop"]; ex = P["eye_x"] / .146; ew = P["eye_w"] / .071
    def ray(r, c):
        a = COLS[c]; s = 1 if a >= 0 else -1; b = abs(a); rise = float(JAWLINE(b)[0]) # the rows follow the edge of the jaw up to the ear
        if ROWS[r][0] == "h":
            y0 = ROWS[r][1]; y = fy(y0, b) + rise * (1 - smooth(.02, .28, y0))
            if y0 < .20 and b < 100: y -= drop * (1 - .75 * smooth(30, 100, b))
            if .40 < y0 < .57 and 5 < b < 66: b = b * lerp(1, ex, smooth(5, 17, b) * (1 - smooth(46, 66, b))) + (ew - 1) * 14 * smooth(26, 48, b) * (1 - smooth(50, 66, b))
            if .13 < y0 < .28 and b < 24: b *= lerp(1, max(.8, P["mouth_w"] / .092), .6 * (1 - smooth(16, 24, b)))
            if .28 < y0 < .40 and b < 20: b *= lerp(1, .74 * lerp(1, P["wing_x"] / .032, .7), (1 - smooth(9, 20, b)) * smooth(.28, .30, y0) * (1 - smooth(.35, .40, y0)))
            k = {.522: .15, .552: .5, .578: .95, .604: 1, .634: .75, .668: .35}.get(y0, 0)
            if k and b < 58: # frown lines pull the brows together, the brow muscles move the skin over the bone
                t = b / 44; mv = lerp(P["b_in"], P["b_mid"], smooth(.15, .6, t)) if t < .6 else lerp(P["b_mid"], P["b_out"], smooth(.6, 1, t)); mv += P["asymb"] * (1 if s > 0 else 0); y += mv * k * (1 - smooth(48, 58, b)); b -= P["frown"] * k * (1 - smooth(8, 24, b)) * min(1, b / 8) * 2.2
            return V3(0, y, 0), V3(math.sin(rad(b)) * s, 0, math.cos(rad(b)))
        _, oy, oz, el = ROWS[r]; oy = oy if oy > .5 else oy + rise - drop * .7 * (1 - smooth(60, 130, b)); return V3(0, oy, oz), V3(math.sin(rad(a)) * math.cos(rad(el)), math.sin(rad(el)), math.cos(rad(a)) * math.cos(rad(el)))
    for i, k in enumerate(NET.kind):
        if k[0] == "g": o, d = ray(*k[1:]); O.append(o); D.append(d); at.append(i)
        elif k[0] == "pole": O.append(V3(0, .62, -.02)); D.append(V3(0, 1, 0)); at.append(i)
    X[at] = cast(np.array(O), np.array(D), P); X[NET.id[("base",)]] = V3(0, .1, 0); X = soften(X)
    front = lambda xy: cast(np.column_stack([xy[:, 0], xy[:, 1], np.zeros(len(xy))]), np.tile([0, 0, 1.0], (len(xy), 1)), P)
    # ---- eyes: the lids lie on the ball, with a fold above and a soft bag below
    R, ez = P["ball"], P["ball_z"]
    for nm, s in (("eL", 1), ("eR", -1)):
        c = V3(s * P["eye_x"], ey, ez); q = lambda k, g=(0, 0, 0), sc=1.0: (lambda a: V3(s * a[0] + c[0], a[1] + c[1], 0))(almond(P, k, s, g, sc)); border = [X[NET.id[("g", r, 2 * C0 - cc if s < 0 else cc)]] for r, cc in rim(EYE)]
        def ball(p, r): h = math.hypot(p[0] - c[0], p[1] - c[1]); return V3(p[0], p[1], c[2] + (math.sqrt(r * r - h * h) if h < r * .80 else r * .6 - (h - r * .80) * 1.05))
        fold = np.array([q(k, (.009, P["crease"], .013)) for k in range(NE)]); o1 = np.array([lerp(border[k], fold[k], .36) * V3(1, 1, 0) for k in range(NE)]); o2 = np.array([lerp(border[k], fold[k], .70) * V3(1, 1, 0) for k in range(NE)]); Z1, Z2, Zf = front(o1), front(o2), front(fold)
        for k in range(NE):
            hi = 0 < k < NE // 2; X[NET.id[(nm, 0, k)]] = Z1[k]; f = ball(fold[k], R + .008); f[2] = max(min(f[2], Zf[k][2] + .002), Zf[k][2] - .022) - (.004 if hi else 0); X[NET.id[(nm, 2, k)]] = f; z2 = Z2[k]; z2[2] = max(z2[2], lerp(Z1[k][2], f[2], .6)); X[NET.id[(nm, 1, k)]] = z2
            X[NET.id[(nm, 3, k)]] = ball(q(k, (.004, P["crease"] * .52, .006)), R + (.0115 if hi else .0085)); X[NET.id[(nm, 4, k)]] = ball(q(k), R + (.0100 if hi else .0060))
            cor = k in (0, NE // 2); X[NET.id[(nm, 5, k)]] = ball(q(k, (0, 0, 0), .975 if cor else .95), R + (.0050 if hi else .0015)); X[NET.id[(nm, 6, k)]] = ball(q(k, (0, 0, 0), .95 if cor else .88), R - .006)
        for k in NET.kind:
            if k[0] == ("bL" if s > 0 else "bR"): a = rad(BA[k[1]]); t = tau_ * k[2] / BS; bulge = 1 + .055 * (1 - smooth(9, 29, BA[k[1]])); X[NET.id[k]] = c + V3(math.sin(a) * math.cos(t), math.sin(a) * math.sin(t), math.cos(a)) * R * bulge
    # ---- mouth
    n = NM // 2; my, w = P["mouth_y"], P["mouth_w"] * (1 - .42 * P["round"]); up, lo = P["up"], P["lo"]; border = [X[NET.id[("g", r, cc)]] for r, cc in rim(MOU)]; par = [[None] * NM for _ in range(6)]
    for k in range(NM):
        side = k in (0, n); t = k if k < n else NM - k; a = math.pi * t / n; x = -math.cos(a); top = 0 < k < n; ax = abs(x); th = math.sin(a) ** .85
        cy = P["corner"] * smooth(.30, 1, ax) + P["asym"] * (x + .3) * (x > 0); gape = P["gape"] * max(0, 1 - ax ** 2.4) ** .6; cup = -P["bow"] * gauss(ax, .15) + P["bow"] * .9 * gauss(ax - .28, .18)
        um = gape * .22 + P["lift_up"] * (1 - ax * .6); lm = -gape * .78 - drop * .55 * (1 - ax); line = my + cy - .003 * (1 - ax) + .0022 * math.cos(ax * 6.3); yl = line + (0 if side else um + P["part"] * .3 if top else lm - P["part"] * .7); ed = line + (0 if side else um + (up + cup) * th if top else lm - lo * th)
        b = border[k]; far = (x * w * (1.10 if side else 1.03), ed + (0 if side else .009 if top else -.011))
        par[0][k] = (lerp(b[0], far[0], .48), lerp(b[1], far[1], .48)); par[1][k] = far; par[2][k] = (x * w, ed); par[3][k] = (x * w * .99, lerp(yl, ed, .56)); par[4][k] = (x * w * .975, lerp(yl, ed, .16)); par[5][k] = (x * w * .965, yl)
    Z = front(np.array([(*q, 0) for r in par for q in r])).reshape(6, NM, 3); pz = P["pout"]
    for k in range(NM):
        x = abs(par[5][k][0]) / max(w, 1e-6); top = 0 < k < n; full = 1 - min(1, x) ** 2.2; prot = P["round"] * .028; cz = P["corner_z"] * smooth(.4, 1, x)
        for r, dz in enumerate((0, 0, .0030 + .002 * full, pz * (.82 if top else 1.02) * full + .002, pz * (.62 if top else .74) * full, pz * .20 * full - .005)): X[NET.id[("m", r, k)]] = Z[r][k] + V3(0, 0, dz + prot * [.15, .5, .8, 1, 1, 1][r] + cz * [.3, .8, 1, 1, 1, 1][r])
        q = X[NET.id[("m", 5, k)]]; X[NET.id[("m", 6, k)]] = q + V3(-q[0] * .04, (.004 if top else -.004) * full, -.026); X[NET.id[("m", 7, k)]] = V3(q[0] * .85, q[1] + (.012 if top else -.012) * full, q[2] - .085)
    X[NET.id[("maw",)]] = V3(0, my - drop * .4, .18); lz = X[NET.id[("m", 5, n // 2)]]
    for k in NET.kind:
        if k[0] in ("tu", "tl"): t = (k[2] - 5) / 5; up_ = k[0] == "tu"; a = t * .95; z = lz[2] - .022 - .060 * (1 - math.cos(a * 1.25)); h = k[1] / 2; X[NET.id[k]] = V3(math.sin(a) * .078, (lz[1] + .012 - h * .036) if up_ else (my - drop * .55 - P["gape"] * .78 + .004 - h * .024), z - .004 * abs(h - .5))
    return X

PIC_Y, PIC_H = (-.08, .90), .80 # the face picture: ±90 degrees round and these heights fill its upper 80 %; below it lie the eye, the teeth and plain colours
def net_uv():
    """Where each point lies on the face picture (v runs down): by its place in the plain face, so paint always lands on the same feature."""
    X = places({}); U = np.zeros((len(X), 2))
    for i, k in enumerate(NET.kind):
        x, y, z = X[i]; a = 180 if k[0] in ("pole", "base") or (k[0] == "g" and k[2] == NC - 1) else math.degrees(math.atan2(x, z)); U[i] = (.5 + max(-1, min(1, a / 90)) * .5, min(.794, (1 - (y - PIC_Y[0]) / (PIC_Y[1] - PIC_Y[0])) * PIC_H))
        if k[0] in ("bL", "bR"): a = BA[k[1]]; a = .62 * a / 29 if a < 29 else .62 + .38 * (a - 29) / 51; t = tau_ * k[2] / BS; U[i] = (.10 + math.cos(t) * a * .092, .90 - math.sin(t) * a * .092)
        if k[0] in ("tu", "tl"): U[i] = (.23 + k[2] * .010, .83 + k[1] * .03 + (0 if k[0] == "tu" else .07))
        if k[0] == "maw" or (k[0] == "m" and k[1] == 7): U[i] = (.40, .90)
    return U
def mesh(X):
    m = Mesh(); m.v = [x.copy() for x in X]; m.w = [W(head=1) for _ in X]; m.f = [f for f, s, r in NET.faces]; m.a = [(s, 1.0, r) for f, s, r in NET.faces]; return m

# ---------- the faces people can have (ids of js/cast2/parts.js) ----------
FACE_SHAPES = {
    "oval": {}, "round": dict(jaw_x=.190, jaw_r=.080, fat=.018, chin_r=.058, cheek=.080, face_w=.280, chin_x=.028), "square": dict(jaw_x=.208, jaw_y=.180, jaw_r=.076, chin_x=.044, chin_r=.064, face_w=.278),
    "long": dict(chin_y=.034, jaw_y=.180, face_w=.258, cheek_x=.180, jaw_x=.172, mouth_y=.194), "heart": dict(jaw_x=.160, jaw_y=.222, chin_x=.010, chin_r=.055, cheek=.080, cheek_x=.198, face_w=.278), "soft": dict(fat=.012, jaw_r=.080, chin_x=.028, cheek=.076, brow=.026),
    "wide": dict(face_w=.296, jaw_x=.206, cheek_x=.208, cheek=.080, chin_x=.036, skull_w=.350), "thin": dict(face_w=.248, jaw_x=.164, cheek_x=.180, hollow=.010, chin_x=.014, chin_r=.056, skull_w=.328, temple=.03),
    "jowl": dict(fat=.028, jaw_x=.212, jaw_y=.172, jaw_r=.088, chin_x=.042, chin_r=.070, face_w=.286), "diamond": dict(cheek_x=.212, cheek=.084, cheek_y=.405, jaw_x=.166, chin_x=.014, chin_r=.056, temple=.03, hollow=.006),
    "pear": dict(jaw_x=.208, jaw_r=.086, jaw_y=.176, fat=.018, skull_w=.330, face_w=.272, chin_x=.030), "chin": dict(chin_x=.046, chin_r=.070, chin_z=.304, jaw_x=.200, cleft=.007, chin_y=.052)}
NOSES = {
    "button": {}, "snub": dict(tip_y=.344, tip_z=.442, tip_r=.027, base_y=.309, bridge_z=.402, hump=-.006), "round": dict(tip_r=.036, tip_z=.446, wing_r=.024, wing_x=.036, bridge_r=.024), "straight": dict(tip_z=.462, tip_y=.328, tip_r=.027, bridge_z=.430, root_z=.350, base_y=.296, hump=.003),
    "long": dict(tip_z=.466, tip_y=.312, tip_r=.029, base_y=.280, bridge_r=.022, root_z=.350, hump=.003), "hook": dict(tip_z=.460, tip_y=.312, tip_r=.029, base_y=.290, hump=.013, root_z=.354, bridge_r=.022), "broad": dict(wing_x=.042, wing_r=.028, tip_r=.036, bridge_r=.029, tip_z=.446),
    "wide": dict(wing_x=.046, wing_r=.027, tip_r=.034, bridge_r=.026, tip_z=.434, root_z=.336, bridge_z=.402), "point": dict(tip_z=.470, tip_y=.334, tip_r=.022, bridge_r=.018, wing_r=.018, wing_x=.029), "small": dict(tip_z=.430, tip_r=.025, wing_r=.018, wing_x=.028, bridge_r=.018, root_z=.336),
    "bump": dict(tip_z=.460, tip_y=.318, hump=.011, root_z=.350, bridge_r=.023, base_y=.292), "bulb": dict(tip_r=.041, tip_z=.448, tip_y=.328, wing_r=.027, wing_x=.039, bridge_r=.026)}
EYES = {
    "round": dict(eye_w=.067, eye_up=.041, eye_lo=.029), "almond": {}, "big": dict(eye_w=.076, eye_up=.042, eye_lo=.028, ball=.072), "droopy": dict(tilt=-.008, eye_up=.033, peak=-.12), "upturned": dict(tilt=.014, eye_up=.034, peak=.06), "sleepy": dict(eye_up=.027, crease=.021, tilt=-.003),
    "narrow": dict(eye_up=.026, eye_lo=.018, eye_w=.073), "monolid": dict(eye_up=.029, eye_lo=.019, crease=.010, socket=.018, tilt=.007, eye_w=.073), "hooded": dict(eye_up=.029, crease=.009, brow_y=.566, brow=.036), "lashes": dict(eye_up=.038, eye_w=.073, tilt=.007), "wide": dict(eye_up=.043, eye_lo=.029, eye_w=.072),
    "twinkle": dict(eye_up=.032, eye_lo=.018, squint=.10, tilt=-.002), "deep": dict(socket=.048, brow=.037, eye_up=.032, ball_z=.236), "small": dict(eye_w=.063, eye_up=.031, eye_lo=.021)}
MOUTHS = {
    "soft": dict(corner=.004), "small": dict(mouth_w=.078, up=.025, lo=.032), "wide": dict(mouth_w=.106, corner=.004), "full": dict(up=.034, lo=.043, pout=.024, bow=.008), "thin": dict(up=.016, lo=.022, pout=.010, bow=.003), "smirk": dict(asym=.014, corner=.002), "grin": dict(mouth_w=.102, corner=.008), "shy": dict(mouth_w=.083, corner=.004, up=.022, lo=.028),
    "gap": dict(mouth_w=.096, corner=.006), "braces": dict(mouth_w=.094, corner=.005), "bow": dict(mouth_w=.081, up=.031, lo=.035, bow=.012, pout=.022), "gruff": dict(corner=-.008, up=.018, lo=.028, mouth_w=.095)}
# who somebody is: added on top
WHO = {
    "f": dict(brow=.025, jaw_x=.172, jaw_r=.069, chin_r=.058, chin_x=.018, eye_up=.039, up=.029, lo=.038, neck=.186, tip_r=.027, wing_r=.019), "m": dict(brow=.038, jaw_x=.196, jaw_y=.190, jaw_r=.076, chin_r=.067, chin_x=.034, eye_up=.032, up=.021, lo=.029, tip_r=.032, wing_r=.0225, wing_x=.035, brow_y=.568, neck=.216),
    "kid": dict(jaw_x=.158, jaw_y=.235, jaw_r=.072, chin_y=.080, chin_r=.054, chin_x=.014, chin_z=.278, cheek_y=.345, fat=.022, brow=.020, brow_y=.556, eye_y=.444, eye_w=.078, eye_up=.049, eye_lo=.033, eye_x=.150, ball=.080, tip_y=.318, tip_z=.408, tip_r=.027, bridge_z=.368, root_z=.326, base_y=.288, wing_x=.029, wing_r=.018, wing_z=.362, mouth_y=.205, mouth_w=.076, bridge_r=.018, neck=.176),
    "teen": dict(jaw_x=.170, jaw_y=.216, chin_y=.064, fat=.009, brow=.024, eye_y=.472, eye_w=.075, eye_up=.042, eye_lo=.028, ball=.073, tip_z=.434, bridge_z=.400, neck=.186), "older": dict(folds=.0045, hollow=.005, sag=.006, eye_up=.033, crease=.014),
    "elder": dict(folds=.0085, sag=.016, hollow=.014, eye_up=.030, crease=.011, up=.019, lo=.026, tip_y=.322, tip_r=.032, socket=.046, temple=.028, cheek=.078), "heavy": dict(fat=.024, jaw_r=.086, jaw_x=.196, chin_r=.068, neck=.222)}
# expressions, added while the game runs
FACES = {
    "smile": dict(corner=.022, corner_z=-.010, mouth_w=.104, cheek_y=.406, cheek=.077, up=.022, lo=.029, squint=.25), "grin": dict(corner=.026, corner_z=-.012, mouth_w=.112, part=.022, lift_up=.007, cheek_y=.410, cheek=.080, up=.020, lo=.027, squint=.35), "laugh": dict(corner=.026, corner_z=-.010, mouth_w=.110, gape=.062, jaw_drop=.034, cheek_y=.412, cheek=.082, up=.020, lo=.027, squint=.5),
    "frown": dict(corner=-.018, mouth_w=.086, lo=.037, pout=.021), "aa": dict(gape=.048, jaw_drop=.034, mouth_w=.088), "oo": dict(round=.75, gape=.026, jaw_drop=.012, up=.029, lo=.036), "ee": dict(mouth_w=.108, part=.018, corner=.007, up=.021, lo=.027), "oh": dict(round=.55, gape=.056, jaw_drop=.042), "smirk": dict(asym=.028, corner=.004), "press": dict(up=.016, lo=.021, pout=.008),
    "brow_up": dict(b_in=.020, b_mid=.027, b_out=.019), "brow_down": dict(b_in=-.016, b_mid=-.010, b_out=.002, frown=1.0), "brow_sad": dict(b_in=.021, b_mid=.002, b_out=-.013, frown=.4), "brow_one": dict(asymb=.024, b_in=-.003), "blink_l": dict(open_l=0.0), "blink_r": dict(open_r=0.0)}

# ---------- the head's surface as a map: everything worn on the head is placed with these ----------
SC = V3(0, .56, -.035)           # the middle of the skull; directions: t = angle round the head (0 ahead, + = the figure's left), ph = angle down from the crown
_NT, _NP = 96, 72; _MAP = {}
_NOSELESS = dict(tip_z=.355, bridge_z=.355, wing_z=.325, root_z=.325)
def surface_map(P=None):
    key = json.dumps(P or {}, sort_keys=True)
    if key not in _MAP:
        D = np.array([[math.sin(p) * math.sin(t), math.cos(p), math.sin(p) * math.cos(t)] for p in [math.pi * .90 * j / _NP for j in range(_NP + 1)] for t in [tau_ * i / _NT for i in range(_NT)]]); X = cast(np.tile(SC, (len(D), 1)), D, {**BASE, **(P or {})}); _MAP[key] = np.linalg.norm(X - SC, axis=1).reshape(_NP + 1, _NT)
    return _MAP[key]
def radius(t, ph):
    M = surface_map(_NOSELESS); a = (t / tau_ * _NT) % _NT; b = min(max(ph / (math.pi * .90) * _NP, 0), _NP - 1e-6); i, j = int(a), int(b); u, v = a - i, b - j; i %= _NT; k = (i + 1) % _NT
    return (M[j, i] * (1 - u) + M[j, k] * u) * (1 - v) + (M[j + 1, i] * (1 - u) + M[j + 1, k] * u) * v
def dirv(t, ph): return V3(math.sin(ph) * math.sin(t), math.cos(ph), math.sin(ph) * math.cos(t))
def norm_ph(t, ph):
    e = .03; ph = max(ph, .02); b = dirv(t, ph + e) * radius(t, ph + e) - dirv(t, ph - e) * radius(t, ph - e); a = dirv(t + e, ph) * radius(t + e, ph) - dirv(t - e, ph) * radius(t - e, ph); n = np.cross(b, a)
    if np.linalg.norm(n) < 1e-9: return V3(0, 1, 0)
    n = unit(n); return n if np.dot(n, dirv(t, ph)) > 0 else -n
def at_ph(t, ph, d=0.0):
    """A point on the head, d off the skin, in body units (chin at CHIN). The nose is left out."""
    p = SC + dirv(t, ph) * radius(t, ph); return (p + norm_ph(t, ph) * d if d else p) + V3(0, CHIN, 0)
def ph_of(t, y):
    """The angle from the crown at which the surface has height y (chin 0 … crown 1)."""
    lo, hi = 0.0, math.pi * .89
    for _ in range(22):
        m = (lo + hi) / 2; lo, hi = (m, hi) if SC[1] + math.cos(m) * radius(t, m) > y else (lo, m)
    return (lo + hi) / 2
def on_head(t, y, d=0.0): return at_ph(t, ph_of(t, y), d)
def head_n(t, y): return norm_ph(t, ph_of(t, y))
def wrap(t): return (t + math.pi) % tau_ - math.pi
def where(p):
    """(t, ph, distance from the skin along the direction) of a point in body units."""
    v = np.array(p) - V3(0, CHIN, 0) - SC; r = np.linalg.norm(v); t, ph = math.atan2(v[0], v[2]), math.acos(max(-1, min(1, v[1] / max(r, 1e-9)))); return t, ph, r - radius(t, ph)

# ---------- how a face shape moves what is worn: a small table of shifts, by direction and height ----------
WARP_T = 24; WARP_Y = [-.45, -.10, .0, .05, .10, .15, .20, .26, .32, .40, .48, .56, .64, .72, .80, .88, .95, 1.02]
_WK = ("skull_w", "skull_d", "skull_z", "skull_top", "face_w", "temple", "forehead", "brow", "brow_y", "cheek", "cheek_x", "cheek_y", "cheek_z", "fat", "hollow", "jaw_x", "jaw_y", "jaw_r", "chin_y", "chin_x", "chin_r", "chin_z", "sag", "neck")
def warp_table(P):
    pts = [(tau_ * i / WARP_T, y) for y in WARP_Y for i in range(WARP_T)]; O = np.array([[0, max(y, -.02), .02 if y < .15 else -.02] for t, y in pts]); D = np.array([[math.sin(t), 0, math.cos(t)] for t, y in pts]); f = {**BASE, **_NOSELESS}; d = cast(O, D, {**f, **{k: v for k, v in P.items() if k in _WK}}) - cast(O, D, f)
    d[:, 1] = [-(BASE["chin_y"] - P.get("chin_y", BASE["chin_y"])) * (1 - smooth(.02, .30, y)) for t, y in pts]; d = d.reshape(len(WARP_Y), WARP_T, 3); d[0] = 0
    for _ in range(2): d = (np.roll(d, 1, 1) + 2 * d + np.roll(d, -1, 1)) / 4
    return d

# ---------- ears ----------
def ear(q, kind="ear"):
    """Rim (helix), inner ridge, hollow and lobe."""
    m = Mesh(); n = [20, 16, 8, 5][q]; R = {"ear": 1, "small": .86, "big": 1.12, "long": 1.08}[kind]; lean = {"big": .050}.get(kind, .020); base = on_head(rad(97), .440, 0); out = unit(V3(1, .03, -.30)); up = unit(V3(-.05, 1, -.16)); up = unit(up - out * np.dot(up, out)); fw = np.cross(up, out); fw = fw if fw[2] > 0 else -fw
    def ring(k, o, sx=0.0):
        pts = []
        for i in range(n):
            a = tau_ * i / n; c, s = math.cos(a), math.sin(a); x = c * .062 * (1 + .20 * s) * (1 if c < 0 else .74) * R; y = s * .116 * (1 if s > 0 else 1.10 * (1.12 if kind == "long" else 1)) * R; rise = max(0, -c) * lean + .012 * max(0, s); lobe = smooth(-.55, -.95, s) if s < -.55 else 0
            pts.append(base + fw * (x * k - .010 + sx) + up * (y * k + .004) + out * (o * (1 - .55 * lobe) + rise * (.4 + .6 * k)))
        return pts
    S = [(.62, -.035), (.95, .004), (1.0, .018), (.97, .030), (.90, .033), (.82, .026), (.71, .014), (.60, .023), (.46, .018), (.34, .004), (.18, -.006)]; T = [1, 1, 1, 1, 1, .90, .84, .97, .84, .70, .55]; use = [range(11), range(11), (0, 2, 4, 6, 9), (0, 2, 7)][q]; rs = [m.ring(ring(*S[i]), "head") for i in use]
    for k, (a, b) in enumerate(zip(rs, rs[1:])): m.bridge(a, b, slot="skin", tone=T[list(use)[k + 1]], reg="ear")
    m.cap(rs[-1], slot="skin", tone=T[list(use)[-1]], reg="ear"); return m.both()

def far_head(q):
    """The head for people further away, without loops: eyes, brows and lips are painted on its picture."""
    T = [-150, -122, -98, -78, -60, -45, -32, -20, -9, 0, 9, 20, 32, 45, 60, 78, 98, 122, 150, 180] if q < 3 else [-140, -95, -60, -28, 0, 28, 60, 95, 140, 180]; Y = [.0, .06, .13, .205, .25, .295, .33, .40, .49, .58, .70, .84] if q < 3 else [.0, .10, .25, .34, .49, .62, .82]; O, D = [], []; m = Mesh()
    for y in Y:
        for t in T: O.append((0, y + float(JAWLINE(abs(t))[0]) * (1 - smooth(.03, .27, y)), 0)); D.append((math.sin(rad(t)), 0, math.cos(rad(t))))
    X = cast(np.array(O), np.array(D), dict(BASE)) + V3(0, CHIN, 0); G = [[m.vert(X[j * len(T) + i], "head") for i in range(len(T))] for j in range(len(Y))] + [[m.vert(at_ph(rad(t), .42), "head") for t in T]]
    for a, b in zip(G, G[1:]): m.bridge(a, b, slot="skin")
    m.cap(G[-1], slot="skin", lift=.03)
    def uv(p, a, fc): an, fa = (math.degrees(math.atan2(v[0], v[2])) for v in (p, fc)); an += round((fa - an) / 360) * 360; return (.5 + max(-1, min(1, an / 90)) * .5, (1 - (p[1] - CHIN - PIC_Y[0]) / (PIC_Y[1] - PIC_Y[0])) * PIC_H)
    return m, uv
