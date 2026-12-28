# Plaited and roped hair. blender -b --python hair_braids.py -- braid braids crownbraid boxbraids cornrows twists locs longlocs puffs
# Three builders: plait() = a thick plait of real overlapping strands; rope() = a thin braid or loc, its pattern lies in form and tone together; row() = a braid that lies flat on the head.
# Partings follow the drawing: rows run from the forehead over the crown to the nape, single braids start at the hairline all round the head.
# Long ones part at the shoulder: in front they lie before the chest, behind on the back. meta hang = (from, to): between these heights they pass from the head to the chest when the head turns.
import os, sys, inspect; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from std import *
import hair_long
from hair_long import *
exec(inspect.getsource(pulled).replace("def pulled", "def swept").replace("np.interp(np.abs(angle(x, z)), a, h)", "np.interp(angle(x, z), a, h)").replace("np.radians(abs(q))", "np.radians(q)").replace("math.radians(abs(q))", "math.radians(q)"))  # the same cap with a hairline that differs left and right
TAU = 2 * math.pi


def put(p, q, P, N, I, slot, tone):
    P = np.round(np.asarray(P, float) * 128) / 128; N = np.asarray(N, float); N = np.round(N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9) * 8) / 8; tone = np.round(np.asarray(tone, float) * 17) / 17; I = np.array(I); g = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); f = (g * N[I].sum(1)).sum(1) < 0; I[f] = I[f][:, ::-1]
    S = np.asarray(slot) if not isinstance(slot, str) else np.full(len(P), SLOTS.index(slot)); p.lv[q].append(dict(P=P, N=N, I=I, U=np.stack([np.arctan2(P[:, 0], P[:, 2]) * .9, P[:, 1]], 1), S=S, A=np.broadcast_to(np.asarray(tone, float), (len(P),)).copy(), G=np.zeros(len(P))))


def frame(C, out=None):
    """Along the line: tangent, outward (away from the middle of head and body), sideways."""
    T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; O = (C - A(0, 0, -.15)) * A(1, 0, 1) if out is None else out(C); O = O - (O * T).sum(1, keepdims=True) * T; O /= np.linalg.norm(O, axis=1, keepdims=True) + 1e-9; return T, O, np.cross(T, O)


def path(pts, n):
    C = curve(pts, 200); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); t = np.linspace(0, d[-1], n); return np.stack([np.interp(t, d, C[:, i]) for i in range(3)], 1), d[-1]


HAIR_, LIGHT_, ACC_ = (SLOTS.index(k) for k in ("hair", "light", "acc"))


def tubes(p, q, pts, w, m, n, plaited=True, prof=(.75, 1, 1, .95, .75), shade=1.0, out=None, slot=HAIR_):
    """A thin braid (plaited: strands left and right in turn stand out) or a loc (one line winds round it)."""
    C, L = path(pts, n + 1); T, O, B = frame(C, out); r = np.interp(np.linspace(0, 1, n + 1), np.linspace(0, 1, len(prof)), prof) * w / 2; P, N, S, A_ = [], [], [], []
    for i in range(n + 1):
        for j in range(m):
            a = TAU * (j + .5) / m; d = O[i] * math.cos(a) + B[i] * math.sin(a); up = lerp(.80, 1.06, .5 + .5 * float(d @ unit((-.5, .35, .75))))
            if q > 1: k, t, s = 1.0, up * ((1.10 if (i + j) % 2 else .66) if plaited else 1 if (i + j) % 2 else .80), slot
            elif plaited: k, t, s = (1.16, up * 1.16, slot) if (i + j) % 2 else (.84, up * .60, slot)
            else: k, t, s = ((1.10, up * 1.22, slot), (1.0, up, slot), (.94, up * .72, slot), (1.0, up * .94, slot))[(i + j) % 4]
            P.append(C[i] + d * r[i] * k); N.append(d); S.append(s); A_.append(t * shade)
    I = []
    for i in range(n):
        for j in range(m):
            a, b, c, d = i * m + j, i * m + (j + 1) % m, (i + 1) * m + j, (i + 1) * m + (j + 1) % m; I += [[a, b, c], [b, d, c]]
    e = len(P); P.append(C[-1] + T[-1] * r[-1] * .8); N.append(T[-1]); S.append(slot); A_.append(.6 * shade); I += [[n * m + j, n * m + (j + 1) % m, e] for j in range(m)]; put(p, q, P, N, I, np.array(S), A_); return C, T


def skull_at(deg, y, off):
    """As onskull, also right on the crown: measured from the middle of the head."""
    d = math.radians(deg); e = math.asin(min(1, (y - .14) / .985)); C = Clay(); C.add(skull(off)); return C.pull(A(0, .14, -.02) + 1.2 * A(math.cos(e) * math.sin(d), math.sin(e), math.cos(e) * math.cos(d)), 0, 20)


def bead(p, c, t, r, h, levels=((1, 5),)):
    """A round bead threaded on a braid."""
    t = unit(t); e = unit(np.cross(t, A(0, 0, 1) if abs(t[2]) < .8 else A(1, 0, 0))); f = np.cross(t, e)
    for q, m in levels:
        P, N, A_ = [], [], []
        for z, k in ((-1, .62), (0, 1), (1, .62)):
            for j in range(m): d = e * math.cos(TAU * j / m) + f * math.sin(TAU * j / m); P.append(np.asarray(c) + t * z * h + d * r * k); N.append(d - t * z * -.6); A_.append(lerp(.72, 1.2, .5 + .5 * float(d @ unit((-.5, .4, .7)))))
        put(p, q, P, N, [x for i in range(2) for j in range(m) for x in ([i * m + j, i * m + (j + 1) % m, (i + 1) * m + j], [i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j])], "acc", A_)


def rope(p, pts, w, plaited=True, step_=.80, far=0, tip="", mid=(3, 5), shade=1.0, end=.75, m=4):
    """One thin braid or loc in all three finenesses; tip = "bead": a bead and a small loose end. far: how many times as thick it stands for its neighbours far away (0: left out)."""
    L = path(pts, 2)[1]; n = max(3, round(L / (w * step_))); prof = (.80, 1, 1, 1, end); C, T = tubes(p, 1, pts, w, m, n, plaited, prof, shade)
    if mid: tubes(p, 2, pts, w * 1.12, *mid, plaited, prof, shade)
    if far: tubes(p, 3, pts, w * far, 3, 3, plaited, prof, shade)
    if tip == "bead": e, t = C[-1], unit(T[-1]); bead(p, e + t * w * .1, t, w * .60, w * .42, ((1, 5), (2, 3)) if mid else ((1, 5),)); tubes(p, 1, [e + t * w * .4, e + t * w * .9, e + t * w * 1.5], w * .8, 4, 2, False, (.9, .9, .25), shade * .9)


def plait(p, pts, w, out=None, end=True, slim=.62, pitch=.42, k=(6, 2), mid=4, far=3, closed=False):
    """A thick plait: strands overlap left and right in turn, each a lobe of its own, lit from above and dark where it dips under the next."""
    L = path(pts, 2)[1]; n = max(4, round(L / (w * pitch))); C, _ = path(pts, n + 1); T, O, B = frame(C, out); size = lambda i: 1.0 if closed else lerp(1.05, slim, i / n); m, rings = k; P, N, S, A_, I = [], [], [], [], []
    for i in range(n):
        s = 1 if i % 2 else -1; r = w / 2 * size(i); t, o = unit(T[i] + T[i + 1]), unit(O[i] + O[i + 1]); b = np.cross(t, o); c = (C[i] + C[i + 1]) / 2 + b * s * r * .40; u = t * math.cos(.62) - b * s * math.sin(.62); v = np.cross(o, u); base = len(P); R_ = A(r * 1.32, r * .78, r * .86)
        def add(d, tone, slot=HAIR_): P.append(c + u * d[0] * R_[0] + v * d[1] * R_[1] + o * d[2] * R_[2]); N.append(u * d[0] / R_[0] + v * d[1] / R_[1] + o * d[2] / R_[2]); S.append(slot); A_.append(tone * (1.0 if s < 0 else .93))
        add((-1, 0, 0), .80)
        for g in range(rings):
            e = math.cos(math.pi * (g + 1) / (rings + 1)) * -1; f = math.sqrt(1 - e * e)
            for j in range(m): a = TAU * j / m; d = (e, f * math.sin(a), f * math.cos(a)); out_ = float((v * d[1]) @ (b * s)); add(d, lerp(1.16, .74, g / max(1, rings - 1)) * lerp(.82, 1.06, .5 + .5 * np.clip(out_ * 1.4, -1, 1)), HAIR_)
        add((1, 0, 0), .46); z = len(P) - 1; I += [[base, base + 1 + j, base + 1 + (j + 1) % m] for j in range(m)] + [[z, base + 1 + (rings - 1) * m + j, base + 1 + (rings - 1) * m + (j + 1) % m] for j in range(m)]
        for g in range(rings - 1):
            for j in range(m): a, b_, c_, d_ = base + 1 + g * m + j, base + 1 + g * m + (j + 1) % m, base + 1 + (g + 1) * m + j, base + 1 + (g + 1) * m + (j + 1) % m; I += [[a, b_, c_], [b_, d_, c_]]
    put(p, 1, P, N, I, np.array(S), A_); prof = (1, 1) if closed else (1.05, slim)
    if mid: tubes(p, 2, pts, w * 1.08, mid, max(4, round(n * .9)), True, prof, out=out)
    if far: tubes(p, 3, pts, w * 1.10, far, 9 if closed else 3, True, prof, out=out)
    if end: # the tie and the loose end below it, like a brush
        e, t = C[-1], unit(T[-1]); r = w / 2 * slim; bead(p, e + t * .01, t, r * .95, r * .42, ((1, 7), (2, 4), (3, 3)))
        for q, a, b_ in ((1, 5, 3), (2, 3, 2), (3, 3, 1)): tubes(p, q, [e + t * r * .3, e + t * r * 1.3 + O[-1] * .01, e + t * r * 2.6], w * slim * 1.02, a, b_, False, (.75, 1.05, .12), .92)


def sheet(p, a0, a1, rows, n=10, shade=.60):
    """The dark mass behind single braids: seen between them, from outside and from inside. rows: [(height, half the width, depth behind)]"""
    for q, m in ((1, n), (2, 6), (3, 5)):
        t = np.radians(np.linspace(a0, a1, m + 1)); P, N = [], []
        for y, x, z in rows:
            for a in t: P.append((x * math.sin(a), y, -.10 + (z - .10) * math.cos(a) if math.cos(a) < 0 else -.10 + .3 * math.cos(a))); N.append((math.sin(a), 0, math.cos(a)))
        I = [x for i in range(len(rows) - 1) for j in range(m) for x in ([i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j], [i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j])]
        A_ = np.repeat(np.linspace(shade, shade * .85, len(rows)), m + 1); put(p, q, P, N, I, "hair", A_); put(p, q, np.array(P) * A(.985, 1, .985), -np.array(N), I, "hair", A_ * .8)


# ---------- plaits ----------
MIDDLE = [(0, .88), (8, .78), (24, .62), (40, .44), (53, .22), (62, -.02), (70, -.20), (78, -.14), (86, -.06), (100, -.14), (114, -.38), (126, -.52), (180, -.58)]  # a parting in the middle, the ear free


def braids():
    """Two plaits from behind the ears, over the shoulders to the front."""
    p, C = pulled("braids", MIDDLE, (.88, -.34, -.34), off=.085, seed=31, part=0.0, two=True, n=15, tris=(860, 300, 110), wisps=((-63, -.02, 4, -.20), (62, -.02, -3, -.18)))
    for s in (1, -1): plait(p, [(s * .90, -.24, -.26), (s * .99, -.50, -.14), (s * .97, -.86, .12), (s * .82, -1.28, .46), (s * .70, -1.80, .58)], .34)
    p.meta = dict(hang=[-.55, -1.70, .35]); p.save()


def braid():
    """One thick plait on one side, a parting on the other."""
    line = [(-180, -.56), (-126, -.50), (-112, -.40), (-98, -.26), (-84, -.20), (-72, -.26), (-62, -.06), (-48, .30), (-30, .54), (-8, .66), (12, .76), (24, .88), (34, .70), (46, .44), (56, .18), (65, -.10), (74, -.20), (86, -.06), (104, -.14), (126, -.46), (180, -.56)]
    p, C = swept("braid", line, (-.84, -.36, -.36), off=.085, seed=33, part=.24, n=15, tris=(860, 300, 110), wisps=((-60, .0, -4, -.28),))
    plait(p, [(-.86, -.26, -.30), (-.99, -.50, -.16), (-.98, -.86, .14), (-.84, -1.28, .50), (-.72, -1.88, .62)], .45); p.meta = dict(hang=[-.55, -1.70, .35]); p.save()


def crownbraid():
    """Hair combed up into a plait that lies round the head like a crown."""
    line = [(a, y + (.03 if a < 50 else 0)) for a, y in LINE]; p, C = pulled("crownbraid", line, (0, 1.10, -.10), off=.075, seed=35, n=17, tris=(820, 300, 110), wisps=((-62, -.02, 4, -.24), (62, -.02, -4, -.20)))
    a = [0, 30, 58, 84, 110, 134, 158]; y = [.86, .83, .74, .62, .47, .36, .29]; Q = [onskull(d, h, .085) for d, h in zip(a, y)]; ring = [*Q, onskull(180, .27, .085), *[q * A(-1, 1, 1) for q in Q[1:][::-1]], Q[0]]; S = skull(0)
    out = lambda C_: np.stack([(S(*(C_ + e).T) - S(*(C_ - e).T)) for e in np.eye(3) * .02], 1); plait(p, ring, .30, out=out, end=False, pitch=.46, k=(5, 2), closed=True); p.save()


# ---------- single braids and locs ----------
def fall(a, X, Z, ye, y0, off=.06, s=1):
    """The way of one long braid: down the head, clear of cheek and ear, before or behind the shoulder."""
    y0 = y0 + .05 * math.sin(a * 7 + s); q, m = onskull(a, y0, off - .05), onskull(a, y0 - .42, off + .045); f = Z > -.3; return [q * A(s, 1, 1), m * A(s, 1, 1), (s * lerp(m[0], X, .55), -.62, lerp(m[2], Z, .35 if f else .8)), (s * X, -1.18, Z if not f else Z * .85), (s * X * .99, ye, Z)]


def boxbraids():
    """Single braids from partings all round the head, down to the chest and the back, a bead at every end."""
    p, C = pulled("boxbraids", LINE, (0, 1.13, -.06), off=.085, seed=41, n=20, groove=.030, tris=(620, 260, 100))
    for s in (1, -1):
        for i, (a, X, Z, ye) in enumerate(((55, .66, .60, -1.62), (67, .82, .54, -1.80), (79, .97, .42, -1.68), (92, 1.07, .24, -1.74))): rope(p, fall(a, X, Z, ye, .40 if a < 60 else .30, s=s), .165, step_=1.62, tip="bead", far=(0, 2.0, 0, 1.7)[i])
        for i, (a, X, Z, ye) in enumerate(((106, 1.04, -1.00, -1.80), (120, .92, -1.10, -1.90), (134, .75, -1.17, -1.82), (147, .56, -1.21, -1.94), (160, .36, -1.23, -1.84), (173, .14, -1.24, -1.92))): rope(p, fall(a, X, Z, ye + .02 * s, .24, s=s), .165, step_=1.7, tip="bead", far=(1.9, 0, 2.2, 0, 2.2, 0)[i], shade=.94, mid=(3, 4))
        for a, X, Z, ye in ((98, 1.10, -.08, -1.16), (102, 1.11, -.42, -1.14)): q, m = onskull(a, .26, .06), onskull(a, -.16, .11); rope(p, [q * A(s, 1, 1), m * A(s, 1, 1), (s * 1.09, -.62, lerp(m[2], Z, .6)), (s * X, ye, Z)], .165, step_=1.7, tip="bead", mid=(3, 3))
    sheet(p, 78, 282, [(.30, .98, .98), (-.40, .98, 1.02), (-1.05, .96, 1.04), (-1.50, .90, 1.10)]); p.meta = dict(ears=1, hang=[-.55, -1.60, .55]); p.save()


def locs_(name, ye, w, long_, seed):
    p, C = pulled(name, [(a, y + .02) for a, y in LINE], (0, 1.13, -.06), off=.10, seed=seed, n=17, groove=.034, tris=(740, 280, 100)); rn = np.random.default_rng(seed)
    if long_: F, B_ = ((61, .70, .58), (74, .87, .50), (87, 1.04, .32)), ((108, 1.06, -1.04), (121, .92, -1.16), (134, .74, -1.24), (147, .54, -1.28), (160, .33, -1.30), (173, .11, -1.31))
    else: F, B_ = ((62, .80, .52), (74, .92, .34), (86, 1.02, .12), (98, 1.06, -.12)), ((111, 1.02, -.42), (124, .92, -.68), (137, .76, -.88), (150, .56, -1.00), (163, .34, -1.06), (175, .11, -1.08))
    for s in (1, -1):
        for i, (a, X, Z) in enumerate((*F, *B_)):
            y = ye + rn.uniform(-.10, .10); y0 = .36 if a < 70 else .26; f = (1.7 if i % 2 == 0 else 0)
            if long_: P = fall(a, X, Z, y, y0, .07, s)
            else: y0 = y0 + .05 * math.sin(a * 7 + s); q, m = onskull(a, y0, .02), onskull(a, y0 - .38, .12); P = [q * A(s, 1, 1), m * A(s, 1, 1), (s * lerp(m[0], X, .7), lerp(m[1], y, .55), lerp(m[2], Z, .7)), (s * X * .98, y, Z)]
            rope(p, P, w, False, step_=1.05, far=f * .75, end=.90, shade=1.0 if a < 100 else .94, mid=(3, 5 if long_ else 3))
    rope(p, [onskull(-12, .86, .10), onskull(-36, .66, .115), onskull(-55, .34, .11), onskull(-63, -.04, .10)], w * .92, False, step_=.95, end=.6, mid=(3, 3))  # one that falls across the temple
    if long_:
        for s in (1, -1):
            for a, Z in ((96, -.02), (102, -.40)): q, m = onskull(a, .24, .07), onskull(a, -.18, .12); rope(p, [q * A(s, 1, 1), m * A(s, 1, 1), (s * 1.10, -.62, lerp(m[2], Z, .6)), (s * 1.11, -1.18, Z)], w, False, step_=1.0, end=.7, mid=(3, 3))
        sheet(p, 84, 276, [(.24, .96, .98), (-.40, .96, 1.02), (-1.05, .94, 1.08), (-1.62, .86, 1.16)], shade=.74)
    p.meta = dict(ears=1, **(dict(hang=[-.55, -1.60, .55]) if long_ else {})); p.save()


def locs(): locs_("locs", -.88, .235, False, 43)
def longlocs(): locs_("longlocs", -1.82, .215, True, 45)


def twists():
    """Short two-strand twists in tiers: over the forehead they hang, on the crown they stand off a little."""
    line = [(0, .62), (18, .62), (38, .53), (52, .38), (62, .12), (68, -.12), (76, -.14), (83, .06), (92, .12), (104, .08), (112, -.18), (126, -.38), (152, -.46), (180, -.48)]
    p, C = pulled("twists", line, (0, 1.13, -.06), off=.07, seed=47, n=19, tris=(560, 230, 100), drawn=False); rn = np.random.default_rng(5); a_, h_ = [q[0] for q in line], [q[1] for q in line]
    for tier, (y, off, d) in enumerate(((.36, .05, 18), (.62, .07, 21), (.84, .08, 27), (1.00, .08, 40), (1.09, .08, 72))):
        for j, a in enumerate(np.arange(-180 + tier * 10, 180 + tier * 10 - 1, d)):
            e = abs((a + 180) % 360 - 180); low = float(np.interp(e, a_, h_)); y_ = max(y, low + .16) if e < 100 else y - (.22 if tier == 0 else .06 if tier == 1 else 0); q = onskull(a, y_, off - .03) if y_ < .60 else skull_at(a, y_, off - .03); n = unit(q - A(0, .15, -.05)); l = .29 + .08 * rn.random(); g = a + rn.uniform(-14, 14); t = unit(A(math.sin(math.radians(g)), 0, math.cos(math.radians(g)))); h = step(.8, 1.1, y)
            rope(p, [q, q + n * (.09 + .04 * h) + t * .03 * h, q + n * (.10 + .02 * h) + t * lerp(.04, .16, h) + A(0, -l * lerp(.55, .28, h), 0), q + n * .02 + t * lerp(.05, .26, h) + A(0, -l * lerp(1, .74, h), 0)], .15, False, step_=.80, far=2.0 if (j + tier) % 4 == 0 and tier < 4 else 0, end=.62, mid=(3, 2), shade=rn.uniform(.92, 1.06))
    p.save()


def cornrows():
    """Nine braids that lie flat on the head, from the forehead over the crown to the nape, skin-coloured partings between them; short ends with beads."""
    line = [(0, .68), (18, .68), (38, .58), (52, .41), (62, .13), (68, -.10), (76, -.10), (83, .10), (92, .14), (104, .10), (112, -.16), (126, -.34), (152, -.42), (180, -.44)]; a_, h_ = [q[0] for q in line], [q[1] for q in line]
    p = Hair("style:cornrows"); C = Clay(); C.add(shell(.022, line, k=.015)); v = Vox((-1.2, -.8, -1.25), (1.2, 1.25, 1.1), .026).clay(C); v.smooth(1); rim = lambda P: step(.14, .03, P[:, 1] - np.interp(np.degrees(np.abs(angle(P[:, 0], P[:, 2]))), a_, h_)) * .5; p.form(v, "thin", (460, 190, 100), relax=1, dirt=.1, keep=rim); w = .150
    for r, X0 in enumerate((-.86, -.66, -.44, -.215, .01, .235, .46, .68, .87)):
        yt = max(y for y in np.linspace(-.2, 1.10, 131) if wide(y) > abs(X0) + .015); fz = lambda y, x, b: (-1 if b else 1) * float(np.interp(y, Y, DB if b else DF)) * math.sqrt(max(0, 1 - (x / max(wide(y), abs(x) + 1e-3)) ** 2))
        ys = [y for y in np.linspace(yt, -.3, 200) if fz(y, X0, 0) > 0]; y0 = min(y for y in ys if y > np.interp(math.degrees(abs(math.atan2(X0, fz(y, X0, 0)))), a_, h_) + .02) if ys else yt; G = []
        for t in np.linspace(-1, 1, 41): # one plane from the forehead over the crown; towards the nape the rows draw together
            b = t > 0; x = X0 * (lerp(1, .80, step(.2, 1, t)) if b else 1); y = lerp(-.36 if b else y0, yt, math.sqrt(max(0, 1 - t * t))); z = fz(y, x, b); q = A(x, y, z); n = unit(q - A(0, .1, -.05)); G.append(q + n * .028)
        G = np.array(G); G = A(*[G[max(0, i - 1):i + 2].mean(0) for i in range(len(G))]).reshape(-1, 3)
        for q, n, m in ((1, max(9, round(path(G, 2)[1] / .135)), 4), (2, 9, 3), (3, 4, 3)): # the row itself: open below, plaited above
            C_, L = path(G, n + 1); T, O, B = frame(C_, lambda c: c - A(0, .1, -.05)); P, N, A_, S, I = [], [], [], [], []
            for i in range(n + 1):
                k = .55 if i in (0, n) else 1
                for j in range(m):
                    e = (j / (m - 1) - .5) * 2; hi = 1 - abs(e) ** 2 * .98 if m == 3 else (.0 if j in (0, 3) else 1); u = (i + j) % 2; top = m == 4 and j in (1, 2); P.append(C_[i] + B[i] * e * w / 2 * k * (1 if not top else (1.25 if u else .95)) + O[i] * (hi * (.060 + (.016 if u else -.010) * top) - .022) * k); N.append(O[i] * (.35 + hi) + B[i] * e); A_.append((1.22 if u else .62) if top else (.60 if m == 4 else (.95 if j == 1 else .68 if q == 2 else .80))); S.append(HAIR_)
            for i in range(n):
                for j in range(m - 1): a, b, c, d = i * m + j, i * m + j + 1, (i + 1) * m + j, (i + 1) * m + j + 1; I += [[a, b, c], [b, d, c]] if (i + j) % 2 else [[a, b, d], [a, d, c]]
            put(p, q, P, N, I, np.array(S), A_)
        e = G[-1]; s = 1 if X0 > 0 else -1; X = X0 * .84; Z = -(.99 - .40 * (X / .75) ** 2); rope(p, [e + A(0, .06, -.0), e + A(0, -.10, -.05), (X, -.72, Z - .02), (X * .97, -1.08 - .05 * (r % 3), Z)], .125, tip="bead", far=2.2 if r % 3 == 1 else 0, mid=(3, 3), shade=.95)
    p.save()


def puffs():
    """Combed smooth from a parting in the middle into two round puffs of small coils, a gold tie at each."""
    line = [(0, .86), (8, .77), *[(a, y) for a, y in LINE if a > 20]]; p, C = pulled("puffs", line, (.76, .80, -.24), off=.080, seed=51, part=0.0, two=True, n=15, tris=(820, 300, 110)); G = math.pi * (3 - math.sqrt(5))
    for s in (1, -1):
        c = A(s * .99, 1.02, -.28); K = Clay(); K.add(ell(c, (.36, .35, .36)), 0); L = []
        for i in range(34):
            y = 1 - 2 * (i + .5) / 34; f = math.sqrt(1 - y * y); d = A(math.cos(G * i) * f, y, math.sin(G * i) * f)
            if d @ unit(A(-s * .75, -.55, .15)) > .80: continue
            q = c + d * .345; k = .125 + .02 * ((i * 7) % 3) / 2; K.add(ell(q, (k, k, k)), .02); L.append((q, k * 1.05))
        v = Vox(c - .62, c + .62, .024).clay(K); v.smooth(1); p.form(v, "hair", (560, 190, 64), relax=1, dirt=.4, tone=clumps(L, dark=.70, light=1.10, seam=.60)); face = [q for q, k in L if (q - c) @ unit(A(-s * .1, .1, 1)) > -.1 or (q - c) @ A(s, 0, 0) > .15]
        p.ribbons(K, [cee(K.pull(q + unit(q - c) * .12, 0), unit(q - c), .070, 70 + 67 * i, 300 + 67 * i) for i, q in enumerate(face)], .012, "light", off=.010, seg=5, wide_at=(.2, 1, 1, .2)); d = unit(A(s * .62, .62, .10)); e = c - A(s * .25, .235, -.03); band(p, e, .27, .27, .062, rot(6, 0, -s * 47), (120, 50, 18))
        k = onskull(s * 50, .80, .10); n = unit(k - A(0, .1, -.05)); K = Clay(); K.add(ell(k, (.055, .135, .055), rot(0, 0, s * 34)), 0); v = Vox(k - .2, k + .2, .018).clay(K); p.form(v, "acc", (70, 36, 16), relax=1, dirt=0, inside=None)  # the gold slide beside the parting
    p.meta = dict(hat="pigtails"); p.save()


if __name__ == "__main__":
    t = __import__("time").time()
    for a in sys.argv[sys.argv.index("--") + 1:]:
        try: globals()[a](); print(a, round(__import__("time").time() - t), "s", flush=True)
        except Exception: print("FAILED", a); __import__("traceback").print_exc()
