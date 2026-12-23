# The hen („das Huhn“) and, with ROOSTER set by hahn.py, the rooster („der Hahn“): deep breast, saddle back, upright tail,
# red comb and wattles, scaly legs with three toes in front and one behind. Hen 0.41 m, rooster 0.60 m with its tail.
from rig import *
ROOSTER = globals().get("ROOSTER", False); K = 1.0 if ROOSTER else 0.0
SCALE = .36; SIZE = (704, 680); RIG = "bird"; GROUND = .026; UNIT = 1.20 if ROOSTER else 1.0
NY = .042 * K # the rooster's longer neck
H = Local((0, .392 + NY, .140 - .006 * K), (0, -.05, 1))
J = dict(hips=(0, .215, -.045), chest=(0, .210, .040), neck1=(0, .255, .092), neck2=(0, .308 + NY * .4, .122), neck3=(0, .352 + NY * .8, .131), head=(0, .378 + NY, .139 - .006 * K), jaw=H(.030, -.007), tail1=(0, .285, -.108),
         wing1=(.062, .255, .070), wing2=(.064, .228, -.040), h1=(.042, .185, -.012), h2=(.049, .142, .030), h3=(.046, .102, -.012), h4=(.046, .040, -.004))
BONES = bird_bones(J); MIRROR = mirror_of(BONES); MARKS = dict(nose=H(.056, -.006), belly=(0, .13, 0), top=(0, .425 + NY + .03 * K, .14))
REGS = ["body", "neck", "head", "beak", "comb", "tail", "wing", "leg", "foot"]
HEAD = (H(.008, .002), .17 + .05 * K); FOOT = ((.045, .05, .01), .19)
EYE = dict(pupil=(.44, .44), iris=.86, light=(.20, .32)); CARDS = dict(tail=(96, 176, "feather"), hackle=(272, 176, "fringe"), sickle=(448, 256, "feather"))
GAIN = {"head": 1.5, "comb": 1.3, "beak": 1.5, "wingo": 1.05, "wingi": .25, "footu": 1.1, "footd": .5, "body": .95, "tail": .8}

def comb(P):
    """The blade on the head with its points; everything in the head's own frame."""
    q = P - H.o; t, u, x = q @ H.f, q @ H.u, np.abs(P[:, 0]); a, b, hh = (-.030, .036, .036) if ROOSTER else (-.016, .032, .0225); s = np.clip((t - a) / (b - a), 0, 1); n = 5
    saw = np.abs(np.sin(s * math.pi * n)) ** .75; out = .013 + hh * (np.sin(np.clip(s, .02, .98) * math.pi) ** .45) * (.55 + .45 * saw) - (.010 * K) * ss(.25, 0, s); th = .0042 * (1 + .35 * K) * (1 - .55 * np.clip((u - .012) / (hh + .001), 0, 1))
    return (np.maximum.reduce([x - th, u - out, np.maximum(a - t, t - b), .004 - u]) * .62).astype(F)
def solids():
    s = Solid("body"); s.tris = (3700, 980, 220) if not ROOSTER else (3500, 960, 220); b = along((0, 0, 1), [("hips", -9), ("chest", -.004)], .045)
    s.add(loft([(-.135, .292, .238, .020), (-.112, .306, .198, .041), (-.075, .300, .160, .064), (-.025, .288, .136, .080, .05, 2.3), (.030, .285, .126, .084, .05, 2.3), (.075, .286, .137, .074), (.106, .278, .164, .056), (.126, .252, .194, .032)], ends=(.018, .024)), b, .014, "body", (0, .02, -1), soft=.012)
    s.add(tube([(0, .230, .084), (0, .290 + NY * .3, .115), (0, .342 + NY * .7, .128), (0, .388 + NY, .138 - .006 * K)], [.064, .0465 - .003 * K, .0325, .0245]), along((0, .9, .43), [("chest", -9), ("neck1", .270), ("neck2", .334 + NY * .4), ("neck3", .376 + NY * .8), ("head", .402 + NY)], .016), .034, "neck", (0, -1, -.35), soft=.010)
    s.add(loft([(-.019, .009, -.015, .014), (-.003, .0195, -.0220, .0205), (.013, .0205, -.0225, .0215), (.027, .0145, -.0190, .0170), (.037, .0075, -.0135, .0110)], o=H.o, fwd=H.f, ends=(.010, .006)), "head", .010, "head", H.d(-1, -.3), soft=.004)
    s.add(loft([(.030, .0090, -.0050, .0088), (.044, .0055, -.0058, .0064), (.054, -.0005, -.0072, .0036), (.058, -.0040, -.0088, .0014)], o=H.o, fwd=H.f, ends=(.004, .002)), "head", .0022, "beak", H.d(1), soft=.0012)
    s.add(loft([(.028, -.0060, -.0125, .0078), (.042, -.0072, -.0118, .0056), (.0515, -.0082, -.0112, .0026)], o=H.o, fwd=H.f, ends=(.004, .002)), "jaw", .0016, "beak", H.d(1), soft=.0010)
    s.add(comb, "head", .0030, "comb", H.d(-.2, 1), soft=.0016); w = .0145 + .013 * K; s.add(ell(H(.027, -.022 - w * .75, .0070 + .001 * K), (.0040, w, .0072 + .004 * K), H.f), "jaw", .0036, "comb", H.d(0, -1), soft=.0016); s.add(ell(H(.002, -.0110, .0205), (.0026, .0072, .0050), H.f), "head", .0022, "comb", soft=.0014)
    s.sub(ell(H(.0425, .0022, .0052), (.0012, .0011, .0030), H.d(1, -.4, .1)), .0008); s.disp(groove([H(.0575, -.0070), H(.050, -.0068, .0042), H(.038, -.0064, .0080), H(.028, -.0066, .0110)], .0008, .0012))
    fn, k = eye(s, H(.0125, .0050, .0178), .0054, H.d(.26, .06, .96), H.d(0, 1), slit=(1.14, .90), lid=.13, k=.5); s.add(fn, "head", k, "head", H.d(-1)); finish_eyes(s)
    s.add(tube([(0, .276, -.095), (0, .322, -.146), (0, .372 + .01 * K, -.182)], [.044, .036, .010], flat=((1, 0, 0), .52)), along((0, .6, -.8), [("hips", -9), ("tail1", .238)], .02), .022, "tail", (0, .75, -.65), soft=.010)
    s.add(ell((.043, .158, .006), (.030, .044, .038)), "h1L", .018, "leg", (0, -1, 0)); s.add(cap((.048, .140, .024), (.046, .104, -.008), .0200, .0098), "h2L", .009, "leg", (0, -1, -.4), soft=.004)
    s.add(ell((.046, .099, -.012), (.0080, .0092, .0092)), "h3L", .004, "foot", (0, -1, 0), soft=.003); s.add(cap((.046, .098, -.012), (.046, .044, -.005), .0068, .0062, ((0, 0, 1), 1.15)), "h3L", .004, "foot", (0, -1, 0), soft=.003)
    for dx, dz, l in ((-.025, .044, .0054), (.002, .056, .0060), (.028, .042, .0054)): s.add(cap((.046, .0358, -.002), (.046 + dx, .0316, dz), l + .0006, .0040), "h4L", .0030, "foot", (0, 0, 1), soft=.002); s.add(cap((.046 + dx, .0316, dz), (.046 + dx * 1.18, .0286, dz + .0105), .0030, .0008), "h4L", .001, "foot", soft=.0015)
    s.add(cap((.046, .0380, -.006), (.041, .0320, -.030), .0046, .0030), "h4L", .0026, "foot", (0, 0, -1), soft=.002); s.add(cap((.041, .0320, -.030), (.0395, .0284, -.038), .0024, .0008), "h4L", .001, "foot", soft=.0015)
    if ROOSTER: s.add(cap((.0415, .066, -.012), (.0385, .060, -.027), .0040, .0010), "h3L", .002, "foot", soft=.0015) # the spur
    s.sub(lambda P: P[:, 1] - .026, .0008); s.detail = lambda P: np.clip(ss(.355 + NY, .375 + NY, P[:, 1]) * ss(.09, .11, P[:, 2]) + .45 * ss(.10, .08, P[:, 1]), 0, 1); t = .435 + NY + .035 * K
    s.grid = (axis(-.006, .100, .0036, [(-.006, .030, .0015), (.03, .075, .0024)]), axis(.018, t, .0038, [(.022, .048, .0014), (.350 + NY - .02 * K, t, .0016)]), axis(-.205, .215, .0040, [(.105, .205, .0015), (-.04, .06, .0024)])); w = Solid("wing"); w.tris = (900, 240, 56)
    wing(w, (.054, .254, .092), (.046, .216, -.125), .052, .015, -.150, -.50, ("wing1L", "wing2L"), .045, side=(-.52, 1, .15)); w.detail = None; w.grid = (axis(.012, .125, .0036), axis(.145, .325, .0036), axis(-.150, .115, .0040)); w.half = False; return [s, w]
def chart(q, reg):
    out = []
    for r, n, p in zip(reg, q.n, q.p):
        if r == "wing": out.append("wingo" if n[0] > .0 else "wingi")
        elif r in ("body", "neck", "tail"): out.append("neck" if p[1] - .275 > (.06 - p[2]) * .9 and p[2] > 0 else "tail" if p[2] < -.118 and p[1] > .26 else "body")
        elif r in ("leg", "foot"): out.append("legb" if p[1] > .106 else ("footu" if n[1] > -.25 or p[1] > .041 else "footd") if p[1] < .045 else "leg" + ("o" if n[0] > 0 else "i"))
        else: out.append(r)
    return out
def face(P): q = np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1) - H.o; t, u = q @ H.f, q @ H.u; return np.clip(1.6 - np.hypot((t - .016) / (.0150 + .004 * K), (u - .000) / (.0125 + .004 * K)), 0, 1) * ss(.004, .010, q[:, 0])
def paint(px):
    w = px.r("wing"); hd = px.r("head"); nk = px.r("neck"); tl = px.r("tail"); t = np.clip((.088 - px.z) / .213, 0, 1); small = np.clip(hd + .75 * nk, 0, 1)
    L = .030 + .004 * ss(.05, -.08, px.z) - .010 * hd + nk * .006 + w * (.002 + .042 * ss(.30, .7, t)) + .030 * tl; W_ = L * (.70 - .30 * w * ss(.3, .6, t) - .20 * tl - .30 * nk); h, s, a, b, r, edge = feathers(px, L, W_, seed=6, amp=.00055); st = skin.strands(px.p, px.flow, .0022, .016, 3)
    h = h * (1 - .75 * hd - .45 * nk) + st * .00025 * small; s = mix(s, .72 + .30 * st, np.clip(hd + .45 * nk, 0, 1)); cb = np.clip(ss(.04, .22, px.r("comb")) + ss(.35, .7, face(px.p)) * hd * (1 - px.r("beak")), 0, 1); bk = ss(.4, .6, px.r("beak")); ft = ss(.4, .6, px.r("foot")); ax = np.stack([px.x, px.y, px.z], 1); d = np.linalg.norm(ax - V(*H(.0125, .0050, .0178)), axis=1) / .0054; lid = ss(1.20, 1.10, d)
    wart = skin.cells3(px.p, 420, 5)[0]; scale_ = np.abs(np.sin(px.y * 2 * math.pi / .0056)) ** .5 * ss(.048, .056, px.y) + (1 - skin.cells3(px.p, 300, 7)[0]) * ss(.056, .048, px.y); f = np.clip(np.maximum.reduce([cb, bk, ft, lid]), 0, 1)
    h = h * (1 - f) + cb * (1 - wart) * .0005 + ft * scale_ * .0005; s = s * (1 - f) + cb * (.80 + .20 * (1 - wart)) * (1 - lid * .4) + bk * .92 + ft * (.66 + .30 * scale_); bars = ss(-.25, .25, np.sin((a * L) * 2 * math.pi / (.0088 + .006 * w * ss(.3, .7, t)) + 1.2 * r)) * ss(.98, .9, np.abs(b)); return dict(h=h, s=np.minimum(s, 1.5), feat=f, pat=bars * (1 - .5 * hd))
def feat(v):
    """1 beak and legs, 2 comb, wattles and bare face"""
    r = v.Rg.argmax(1); n = {k: i for i, k in enumerate(REGS)}; return np.where((r == n["beak"])  | (r == n["foot"]) | (r == n["leg"]), 1, 2)
_c = dict(rag=.25, soft=.12, rough=.74, fuzz=.35, gloss=[.08, .42, .48])
VARIANTS = {
    "bunt": dict(lid="#A8503A", c=["#6E3522", "#18241F", "#BF8C48", "#4E2214", "#10201A"], f=["#B4641E", "#C9A23C", "#B3201C"], **_c),
    "weiss": dict(lid="#D9A89C", c=["#EFECE4", "#F7F4EC", "#F4EAD2", "#D8D0C0", "#D8D0C0"], f=["#B4641E", "#D9A83A", "#B8231E"], **_c),
    "gesperbert": dict(lid="#B9857A", c=["#BDBAB2", "#2A2826", "#D8D5CC", "#8A867E", "#4A4744"], f=["#B4641E", "#D3AF5C", "#B3201C"], **_c),
} if ROOSTER else {
    "weiss": dict(lid="#D9A89C", c=["#EFECE4", "#F7F4EC", "#F4EAD2", "#D8D0C0", "#D8D0C0"], f=["#B4641E", "#D9A83A", "#B62A24"], **_c),
    "braun": dict(lid="#A85A40", c=["#8E4E2A", "#3A2018", "#B4733C", "#6A3218", "#5A2A16"], f=["#B4641E", "#C9A24C", "#B62A24"], **_c),
    "creme": dict(lid="#D9A890", c=["#DCC7A2", "#F0E4CC", "#E6D2AC", "#BFA47A", "#A98A60"], f=["#B4641E", "#D3AF5C", "#B62A24"], **_c),
    "gesperbert": dict(lid="#B9857A", c=["#BDBAB2", "#3A3735", "#D8D5CC", "#8A867E", "#4A4744"], f=["#B4641E", "#D3AF5C", "#B62A24"], **_c),
}
LOOK = ["side", "front", "back", "q", "head", "headq", "bq", "q@weiss", "q@gesperbert", "clay_side", "foot", "lod2"] if ROOSTER else ["side", "front", "back", "q", "head", "headq", "q@braun", "q@creme", "q@gesperbert", "clay_side", "foot", "lod2"]
def coat(var, v):
    P = v.p; x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; w = v.r("wing"); tl = v.r("tail"); nk = np.clip(v.r("neck") + v.r("head"), 0, 1); t = np.clip((.088 - z) / .213, 0, 1); o = 0 * y; fluff = ss(.17, .13, y)
    if var == "bunt":
        dark = np.maximum.reduce([ss(.235, .205, y - .10 * np.maximum(z, 0)) * (1 - w) * (1 - ss(.10, .13, y - .30 + z)), tl, w * ss(.40, .55, t) * ss(.30, .55, t)]); gold = np.maximum(nk * ss(.262, .285, y), (1 - w) * (1 - tl) * ss(-.06, -.10, z) * ss(.22, .25, y)); return np.stack([dark * (1 - gold), gold, .25 * fluff + .3 * w * ss(.3, .1, t), .15 * gold], 1)
    if var == "braun": return np.stack([np.maximum(.85 * tl, w * ss(.62, .78, t) * .75), .8 * nk * ss(.27, .31, y), .25 + .3 * fluff * 0 + .25 * ss(.24, .3, y) * (1 - nk), .16 + 0 * y], 1)
    if var == "gesperbert": return np.stack([o, .6 * nk, .15 + o, .82 - .2 * nk], 1)
    if var == "creme": return np.stack([.8 * fluff, .6 * nk, .35 * tl + .25 * w * ss(.4, .8, t) + .10, .10 + .12 * w], 1)
    return np.stack([.4 * fluff, .45 * nk, .20 * tl + .15 * w * ss(.4, .8, t), .10 + o], 1)
def curve(p, n):
    """A smooth line through the points p."""
    p = np.array(p, float); m = np.gradient(p, axis=0); k = len(p) - 1; out = []
    for t in np.linspace(0, k, n): i = min(int(t), k - 1); u = t - i; out.append((2 * u ** 3 - 3 * u ** 2 + 1) * p[i] + (u ** 3 - 2 * u ** 2 + u) * m[i] + (-2 * u ** 3 + 3 * u ** 2) * p[i + 1] + (u ** 3 - u ** 2) * m[i + 1])
    return np.array(out)
def locks():
    o = []
    if not ROOSTER:
        for i, (e, l, x) in enumerate(((1.36, .118, .004), (1.12, .130, .009), (.88, .128, .014), (.64, .112, .019), (.42, .092, .023))): # the fan of the tail, two leaves like a tent
            d = V(.10 + .05 * i, math.sin(e), -math.cos(e)); d = d / np.linalg.norm(d); p = V(x, .305 - .008 * i, -.128 + .004 * i); o.append(dict(pts=[p, p + d * l * .5 + V(.006, 0, 0), p + d * l], w=(.026, .038, .030), side=np.cross((1, .1, .1), d), card="tail", bone="tail1", n=(.92, .25, -.2), lod=1 if i % 2 == 0 else 0, **{"from": (.01, .335, -.155)}))
    else:
        for i, (up, back, dn, x, wd) in enumerate(((.150, .150, .100, .004, .034), (.125, .165, .150, .010, .034), (.095, .150, .170, .017, .032), (.060, .125, .165, .024, .030), (.120, .095, .040, .007, .030), (.085, .090, .075, .014, .030))): # sickle feathers
            p = V(x * .6, .325, -.135); q = curve([p, p + V(x * .5, up * .72, -back * .22), p + V(x * .9, up, -back * .58), p + V(x * 1.3, up * .86, -back * .92), p + V(x * 1.6, up - dn * .55, -back * 1.10), p + V(x * 1.8, up - dn, -back * 1.14)], 9 if i < 4 else 7); d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
            o.append(dict(pts=q, w=np.interp(np.linspace(0, 1, len(q)), (0, .2, .45, .7, .9, 1), (.6 * wd, wd, 1.08 * wd, wd, .75 * wd, .4 * wd)), side=np.cross((1, 0, 0), d), card="sickle", bone="tail1", n=(.92, .3, -.1), lod=(2, 1, 2, 1, 0, 0)[i], **{"from": (.01, .345, -.160)}))
        for i in range(3): z = -.070 - i * .022; o.append(dict(pts=[(.046 - i * .008, .285, z), (.064 - i * .008, .252, z - .016), (.066 - i * .008, .205, z - .026)], w=(.034, .042, .036), side=(.15, .1, 1), card="hackle", bone="hips", n=(.95, .2, -.1), **{"from": (.02, .296, -.095)})) # the saddle hangs down
    for i in range(4 if ROOSTER else 0): # hackle: the long neck feathers lie over the shoulders
        a = .55 + i * .62; r = .052; p = V(r * math.sin(a), .275 + NY * .4 - .012 * (1 - math.cos(a)), .098 + r * .72 * math.cos(a)); d = V(math.sin(a) * .35, -1, -.32 + .2 * math.cos(a)); d /= np.linalg.norm(d); o.append(dict(pts=[p - d * .012 - V(math.sin(a), 0, math.cos(a)) * .008, p + d * .018, p + d * .046], w=(.034, .042, .038), side=(math.cos(a), 0, -math.sin(a)), card="hackle", bone="neck1", n=(math.sin(a), .25, math.cos(a)), **{"from": (.03, .300 + NY * .3, .115)}))
    return o
