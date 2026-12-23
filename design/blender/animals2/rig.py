# Town animals: the two skeletons (four-legged, bird) and helpers shared by the kinds.
import numpy as np
from kit import *
import skin

def quad_bones(J):
    """29 bones. J: joint positions of the middle and the LEFT side."""
    B = [("root", None, (0, 0, 0)), ("hips", "root", J["hips"]), ("spine", "hips", J["spine"]), ("chest", "spine", J["chest"]), ("neck1", "chest", J["neck1"]), ("neck2", "neck1", J["neck2"]), ("head", "neck2", J["head"]), ("jaw", "head", J["jaw"])]
    B += [("tail1", "hips", J["tail1"]), ("tail2", "tail1", J["tail2"]), ("tail3", "tail2", J["tail3"])]
    for s, k in (("L", 1), ("R", -1)):
        m = lambda n: (J[n][0] * k, J[n][1], J[n][2]); B.append(("ear" + s, "head", m("ear")))
        for l, par in (("f", "chest"), ("h", "hips")):
            for i in range(1, 5): B.append((f"{l}{i}{s}", par if i == 1 else f"{l}{i - 1}{s}", m(f"{l}{i}")))
    return B
def bird_bones(J):
    """22 bones: three neck joints, wings with a tip, legs with thigh, shank, tarsus and toes."""
    B = [("root", None, (0, 0, 0)), ("hips", "root", J["hips"]), ("chest", "hips", J["chest"]), ("neck1", "chest", J["neck1"]), ("neck2", "neck1", J["neck2"]), ("neck3", "neck2", J["neck3"]), ("head", "neck3", J["head"]), ("jaw", "head", J["jaw"]), ("tail1", "hips", J["tail1"])]
    for s, k in (("L", 1), ("R", -1)):
        m = lambda n: (J[n][0] * k, J[n][1], J[n][2])
        for n, par in (("wing1", "chest"), ("wing2", "wing1"), ("h1", "hips"), ("h2", "h1"), ("h3", "h2"), ("h4", "h3")): B.append((n + s, par + (s if par[-1].isdigit() and par != "chest" else ""), m(n)))
    return B
def mirror_of(B):
    n = [b[0] for b in B]; sw = lambda k: k[:-1] + {"L": "R", "R": "L"}[k[-1]] if k[-1] in "LR" else k; return [n.index(sw(k)) for k in n]
def torso(J, zs, soft):
    """hips → spine → chest along z."""
    return along((0, 0, 1), [("hips", -9), ("spine", zs[0]), ("chest", zs[1])], soft)
class Local:
    """A frame for the head: at(t forward, y up, x left)."""
    def __init__(s, o, fwd, up=(0, 1, 0)): s.o = V(*o); s.f, s.u, s.l = frame(fwd, up)
    def __call__(s, t, y=0.0, x=0.0): return tuple(float(v) for v in s.o + s.f * t + s.u * y + s.l * x)
    def d(s, t, y=0.0, x=0.0): return tuple(float(v) for v in s.f * t + s.u * y + s.l * x)
def floor(s, k=0.004):
    """Flat soles: cuts everything below the ground."""
    f = lambda P: P[:, 1] - 0.0; s.sub(f, k)
def toes(s, c, fwd, bone, n=4, spread=0.012, r=(0.0105, 0.016, 0.02), k=0.004, reg="paw", arc=0.004, fan=0.18, lift=0.0):
    """Toes side by side at the front of a paw, the middle ones ahead; c = middle, on the ground."""
    f, u, l = frame(fwd); c = V(*c)
    for i in range(n):
        q = i - (n - 1) / 2; p = c + l * (q * spread) - f * (abs(q) ** 1.6 * arc) + u * (r[1] * 0.86 + lift); s.add(ell(p, r, fwd=f + l * (q * fan)), bone, k, reg, flow=f)
def fur(px, w=0.0045, l=0.03, amp=0.0011, tl=None, tw=None, sp=None, tamp=0.0016, seed=1, tmask=None):
    """Fur: strands plus overlapping clumps. tl/tw/sp: length, width and spacing of the clumps per texel. → height, shade, clump tips"""
    st = skin.strands(px.p, px.flow, w, l, seed); st2 = skin.strands(px.p, px.flow, w * 2.7, l * 1.8, seed + 5, 3); h = 1.35 * amp * (st * 0.7 + st2 * 0.8); s = 0.64 + 0.44 * st + 0.20 * (st2 - 0.5); tip = np.zeros(len(px.p), F)
    if tl is not None:
        n = len(px.p); tl, tw, sp = [np.broadcast_to(np.asarray(a, F), (n,)) for a in (tl, tw, sp)]; ro = skin.scatter(px.p, sp, seed); A, B, I_ = skin.shingles(px.p, px.n, px.p[ro], px.n[ro], px.flow[ro], tl[ro], tw[ro], "tuft", seed); on = I_ >= 0; m = (np.ones(n, F) if tmask is None else tmask) * (.35 + .65 * ss(0, 1.6, np.abs(px.x) / tw)); # both halves mirror each other: locks right on the middle line would join to rings
        rnd = np.random.default_rng(seed + 9).random(len(ro)).astype(F); r = np.where(on, rnd[np.maximum(I_, 0)], 0.5)
        h = h + m * tamp * np.where(on, A * 1.0 + (1 - B * B) * 0.9, 0); s = s + m * np.where(on, 0.09 * (A - 0.35) + 0.05 * (1 - B * B) - 0.03 + (r - 0.5) * 0.09, -0.05); tip = np.where(on, A, 0); px.tufts = len(ro)
    return h, s, tip
def blob(P, c, r, soft=0.35, wob=0.0, freq=20.0, seed=0):
    """A soft mark for coats: 1 inside, 0 outside, 0.5 at the wobbly outline."""
    d = np.sqrt((((P - np.asarray(c, F)) / np.asarray(r, F)) ** 2).sum(1)) - 1; d = d + wob * (skin.fbm3(P, freq, seed) - 0.5) * 2; return np.clip(0.5 - d / (2 * soft), 0, 1)
def half(d, soft): return np.clip(0.5 - d / (2 * soft), 0, 1)

def hoofed(s, J, r, flow_up=True):
    """Four legs with cloven hooves. r: radii dict (metres) for the front (f..) and hind (h..) leg; J: joints."""
    for l in "fh":
        a, b, c, d = [V(*J[f"{l}{i}"]) for i in (1, 2, 3, 4)]; R = r[l]; reg = l + "leg"; fl = R.get("flat", .7)
        s.add(cap(a, b, R["up"][0], R["up"][1], ((1, 0, 0), fl)), l + "1L", R["up"][1] * .8, "body", (0, -1, -.3)); s.add(cap(mix(b, c, .04), mix(b, c, .9), R["mid"][0], R["mid"][1], ((1, 0, 0), .86)), l + "2L", R["mid"][1] * .8, reg, (0, -1, -.1))
        s.add(ell(c + V(0, 0, R["mid"][1] * (.12 if l == "f" else -.15)), (R["joint"], R["joint"] * 1.35, R["joint"] * 1.12)), l + "3L", R["joint"] * .6, reg, (0, -1, 0))
        if l == "h": t = mix(b, c, .45) + V(0, .0, -R["mid"][0] * .75); s.add(cap(t, c + V(0, R["joint"] * 1.0, -R["joint"] * 1.05), R["joint"] * .75, R["joint"] * .48), "h2L", R["joint"] * .9, reg, (0, -1, -.2))
        f = V(d[0], d[1] * 1.0, d[2]); fet = f + V(0, R["hoof"] * 1.75, -R["hoof"] * .55); s.add(cap(c, fet, R["bone"], R["bone"] * 1.02, ((0, 0, 1), 1.12)), l + "3L", R["bone"] * .7, reg, (0, -1, 0))
        s.add(ell(fet, (R["bone"] * 1.28, R["bone"] * 1.35, R["bone"] * 1.38)), l + "3L", R["bone"] * .6, reg, (0, -1, 0)); s.add(cap(fet, f + V(0, 0, R["hoof"] * .1), R["bone"] * 1.05, R["bone"] * 1.12), l + "4L", R["bone"] * .6, reg, (0, -1, .2))
        h = R["hoof"]
        for sx in (-1, 1): s.add(loft([(-h * .80, h * .95, -h, h * .44), (-h * .2, h * 1.02, -h, h * .55), (h * .55, h * .52, -h, h * .52), (h * 1.45, -h * .45, -h, h * .30)], o=(d[0] + sx * h * .56, h * 1.0, d[2] + h * .35), fwd=(-sx * .07, 0, 1), ends=(h * .4, h * .25)), l + "4L", h * .10, "hoof", (0, -1, .5), soft=h * .06)
        s.add(ell(fet + V(0, -h * .25, -R["bone"] * 1.55), (R["bone"] * .75, R["bone"] * .5, R["bone"] * .5)), l + "4L", R["bone"] * .3, "hoof", soft=h * .05)  # dew claws
def near_eye(v, c, r): return np.linalg.norm(np.stack([np.abs(v.p[:, 0]), v.p[:, 1], v.p[:, 2]], 1) - V(*c), axis=1) < r * 1.7
def leg_marks(px): return ss(.35, .65, px.r("hoof"))
def hoof_chart(r, n, p):
    f = "f" if p[2] > 0 else "h"
    if r == "hoof": return f + ("sole" if n[1] < -.7 else "hoofo" if n[0] > 0 else "hoofi")
    return f + ("lego" if n[0] > 0 else "legi")

def feathers(px, L, Wd, sp=.42, seed=2, amp=.0009, barb=1.0, w=None):
    """Lays feathers over the bird. L, Wd: length and width per texel. → height, shade, a, b, a random number per feather, on"""
    L = np.broadcast_to(np.asarray(L, F), (len(px.p),)); Wd = np.broadcast_to(np.asarray(Wd, F), (len(px.p),)); ro = skin.scatter(px.p, np.minimum(L * sp, Wd * 1.05), seed); a, b, i = skin.shingles(px.p, px.n, px.p[ro], px.n[ro], px.flow[ro], L[ro], Wd[ro] * .62, "feather", seed); on = i >= 0; rnd = np.random.default_rng(seed + 3).random(len(ro)).astype(F); r = np.where(on, rnd[np.maximum(i, 0)], .5)
    k = L / np.median(L); shaft = np.exp(-(b * Wd * .5 / (.0011 * np.sqrt(k))) ** 2) * on; bar = .5 + .5 * np.sin((a * L + np.abs(b) * Wd * .35) * (2 * math.pi / np.maximum(.0034 * k, .0022)))
    h = np.where(on, amp * k * (a * 1.6 + (1 - b * b) * .8) + shaft * .0002 * k, 0) + bar * .00010 * barb; edge = np.maximum(ss(.80, 1.0, a), ss(.72, 1.0, np.abs(b)) * ss(.25, .6, a)) * on
    s = .80 + np.where(on, .16 * (a - .45) + (r - .5) * .10, -.10) + .07 * (bar - .5) * barb + .05 * shaft + .05 * edge; px.tufts = len(ro); return h, s, a * on, b, r, edge
def wing(s, base, tip, w, thick, curve, cup, bones, split, reg="wing", k=.004, side=(0, 1, .12)):
    """A folded wing as its own closed skin, lying on the body."""
    s.add(leaf(base, tip, side, w, thick, cup=cup, curve=curve, wmid=.34, base_w=.52, point=1.25), along((0, 0, -1), [(bones[0], -9), (bones[1], split)], .02), k, reg, V(*tip) - V(*base))
def brush(pts, radii, bones, L, W, card, rows=9, around=4, span=None, lift=.6, droop=(0, 0, 0), core=.7, lv=(0,), seed=3, solid=0, n_out=.85, close=.35, cast=False):
    """A bushy tail: overlapping rows of locks all round a line in the middle plane (x = 0), shorter and longer, more or less raised.
    L(k, phi), W(k): length and width of a lock; k: place along pts, phi: 0 on the back (outside of the bend) .. pi inside.
    bones(k) → name. close: how far the tips lean back along the line."""
    P = Table([(i, *p, r) for i, (p, r) in enumerate(zip(pts, radii))]); n = len(pts) - 1; a, b = span or (.6, n - .2); rnd = np.random.default_rng(seed); o = []
    at = lambda k: P(np.array([min(max(k, 0), n)]))[0]; tan = lambda k: unit(at(min(k + .12, n))[:3] - at(min(k + .12, n) - .24)[:3])
    for i in range(rows):
        k0 = a + (b - a) * i / max(rows - 1, 1)
        for j in range(around):
            ph = (j + .5 + (.22 if i % 2 else -.22) + rnd.uniform(-.14, .14)) / around * math.pi; k = min(max(k0 + rnd.uniform(-.35, .35) * (b - a) / rows, 0), n - .02); c = at(k); f = tan(k); f2 = tan(min(k + .7, n)); back = unit(np.cross(f, (1, 0, 0))); q = back * math.cos(ph) + V(1, 0, 0) * math.sin(ph); r = float(c[3]) * core
            l = L(k, ph) * rnd.uniform(.80, 1.18); w = W(k) * rnd.uniform(.85, 1.15); li = lift * rnd.uniform(.72, 1.25); d0 = f * math.cos(li) + q * math.sin(li); g = V(*droop); p0 = c[:3] + q * r; d1 = unit(d0 + g * .6); p1 = p0 + d1 * l * .52; d2 = unit(d0 * (1 - close) + f2 * close + g * 1.4); p2 = p1 + d2 * l * .50; side = unit(-back * math.sin(ph) + V(1, 0, 0) * math.cos(ph) + f * rnd.uniform(-.12, .12))
            o.append(dict(pts=[p0, p1, p2], w=(w * .80, w, w * .72), side=side, card=card, bone=bones(k), lv=lv, solid=solid, n=unit(q * n_out + f * .15), round=.60, cast=cast, **{"from": c[:3] + q * float(c[3]) + V(.001, 0, 0)}))
    return o
def tip(p, d, length, width, card, bone, lv, frm, n=3, spread=.35):
    """The last tuft: locks that fan out round the direction d."""
    d = unit(d); u = unit(np.cross(d, (1, 0, 0))); o = []
    for i in range(n):
        a = math.pi * (i + .5) / n; q = u * math.cos(a) + V(1, 0, 0) * math.sin(a); e = unit(d + q * spread); o.append(dict(pts=[V(*p) - d * length * .25 + q * width * .15, V(*p) + e * length * .4, V(*p) + unit(e + d * .5) * length], w=(width * .8, width, width * .55), side=unit(np.cross(q, d)), card=card, bone=bone, lv=lv, n=q, round=.6, **{"from": frm}))
    return o
