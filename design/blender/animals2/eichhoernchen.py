# The squirrel („das Eichhörnchen“): the red European squirrel: crouched on strong hind legs, tufted ears, a pale belly and a
# bushy tail laid up over its back. Body 0.20 m, tail as long again.
from rig import *
SCALE = .13; SIZE = (512, 680)
H = Local((0, .110, .062), (0, -.20, .98))
J = dict(hips=(0, .068, -.045), spine=(0, .078, -.018), chest=(0, .068, .026), neck1=(0, .076, .046), neck2=(0, .092, .058), head=(0, .103, .070), jaw=H(.022, -.010), ear=H(.007, .013, .0105), tail1=(0, .082, -.074), tail2=(0, .125, -.122), tail3=(0, .185, -.130),
         f1=(.017, .054, .044), f2=(.022, .036, .026), f3=(.0185, .0125, .042), f4=(.0180, .0045, .047), h1=(.024, .060, -.042), h2=(.036, .038, -.004), h3=(.0290, .0100, -.060), h4=(.0275, .0045, -.024))
BONES = quad_bones(J); MIRROR = mirror_of(BONES); MARKS = dict(nose=H(.0535, -.003), belly=(0, .02, 0), top=(0, .150, .07))
REGS = ["body", "neck", "head", "nose", "ear", "tail", "fleg", "hleg", "paw"]
HEAD = (H(.018, .008), .135); FOOT = ((.028, .03, -.01), .13)
EYE = dict(pupil=(.72, .72), iris=.95, light=(.22, .34)); CARDS = dict(brush=(96, 224, "hair"), tuft=(320, 96, "hair"))
GAIN = {"head": 1.5, "headu": 1.2, "earo": 1.0, "eari": 1.1, "body": 1.05, "tail": 1.0}
for k_ in "fh": GAIN[k_ + "sole"] = .5; GAIN[k_ + "legi"] = .8
TAIL = [(0, .078, -.066), (0, .086, -.092), (0, .110, -.118), (0, .148, -.133), (0, .188, -.130), (0, .220, -.110), (0, .234, -.082), (0, .228, -.060)]; TR = [.0105, .0150, .0235, .0290, .0300, .0275, .0205, .0070]
def solids():
    s = Solid("body"); s.tris = (4600, 1300, 280); b = torso(J, (-.022, .012), .018)
    s.add(loft([(-.086, .078, .040, .014), (-.070, .098, .026, .028), (-.045, .110, .018, .0355, -.1), (-.012, .110, .019, .0350, -.1), (.018, .101, .025, .0295), (.042, .094, .033, .0245), (.058, .084, .046, .0165)], ends=(.014, .014)), b, .007, "body", (0, -.15, -1), soft=.007)
    s.add(tube([(0, .070, .044), (0, .088, .058), (0, .104, .070)], [.0245, .0210, .0180]), along((0, .75, .66), [("chest", -9), ("neck1", .086), ("neck2", .107), ("head", .124)], .006), .010, "neck", (0, -.7, -.7), soft=.005)
    s.add(ell((.0300, .046, -.028), (.0165, .032, .034), (0, -.3, .95)), "h1L", .005, "hleg", (0, -.5, -.85), soft=.005); s.add(ell((.0345, .036, -.008), (.0110, .0165, .0170)), "h1L", .006, "hleg", (0, -.8, -.4), soft=.005); s.add(cap((.035, .032, -.006), (.0295, .012, -.058), .0098, .0062), "h2L", .006, "hleg", (0, -.4, -1))
    s.add(cap((.029, .0088, -.060), (.0275, .0060, -.026), .0060, .0058), "h3L", .003, "paw", (0, 0, 1), soft=.003); s.add(ell((.0275, .0056, -.016), (.0078, .0056, .0120)), "h4L", .003, "paw", (0, -.1, 1)); toes(s, (.0275, 0, -.0055), (.06, 0, 1), "h4L", 5, .0036, (.0021, .0032, .0072), .0010, arc=.0013, fan=.16)
    s.add(cap((.017, .056, .044), (.0215, .037, .027), .0125, .0092, ((1, 0, 0), .85)), "f1L", .007, "fleg", (0, -1, -.3)); s.add(cap((.0215, .038, .0265), (.0185, .0135, .041), .0082, .0050), "f2L", .005, "fleg", (0, -1, .3)); s.add(cap((.0185, .0130, .0415), (.018, .0055, .046), .0048, .0046), "f3L", .003, "paw", (0, -1, .5)); s.add(ell((.018, .0046, .0500), (.0055, .0045, .0068)), "f4L", .0025, "paw", (0, -.1, 1)); toes(s, (.018, 0, .0560), (.05, 0, 1), "f4L", 4, .0030, (.0018, .0028, .0060), .0009, arc=.0011, fan=.16)
    tl = tube(TAIL, TR, flat=((1, 0, 0), .86)); s.add(tl, tailw, .010, "tail", (0, .7, -.7), soft=.006)
    s.add(loft([(-.006, .0070, -.0110, .0115), (.006, .0165, -.0165, .0172), (.018, .0180, -.0172, .0186, -.05), (.029, .0140, -.0160, .0165, -.1), (.039, .0080, -.0138, .0120, -.1), (.047, .0035, -.0105, .0086)], o=H.o, fwd=H.f, ends=(.009, .006)), "head", .007, "head", H.d(-1, -.1), soft=.004)
    s.add(ell(H(.021, -.0065, .0125), (.0080, .0090, .0115), H.f), "head", .005, "head", H.d(-1, -.4)); s.add(ell(H(.0425, -.0058, .0044), (.0056, .0052, .0064), H.f), "head", .0024, "head", H.d(-1, -.2)); s.add(ell(H(.0380, -.0125, 0), (.0054, .0034, .0064), H.f), "jaw", .003, "head", H.d(-1), soft=.002); s.add(ell(H(.0462, -.0014, 0), (.0034, .0027, .0030), H.f), "head", .0016, "nose", soft=.0007)
    fn, k = eye(s, H(.0245, .0042, .0138), .0057, H.d(.40, .14, .90), H.d(-.05, 1), slit=(1.14, .94), tilt=.05, lid=.13, k=.4); s.add(fn, "head", k, "head", H.d(-1)); finish_eyes(s)
    s.add(leaf(H(.006, .009, .0095), H(.001, .0385, .0150), H.d(-.5, 0, 1), .0098, .0038, cup=-.42, wmid=.35, base_w=.80), "earL", .003, "ear", H.d(-.1, 1, .15), soft=.002)
    s.disp(groove([H(.0510, -.0030), H(.0495, -.0082)], .0006, .0011)); s.disp(groove([H(.0490, -.0086, .0004), H(.0465, -.0108, .0040), H(.0410, -.0112, .0080)], .0007, .0011)); s.disp(groove([(.0465, .076, -.030), (.0500, .060, .004), (.0455, .034, .013)], .0040, .0024))
    floor(s, .0009); s.detail = lambda P: np.clip(ss(.055, .066, P[:, 2]) * ss(.08, .09, P[:, 1]) + .6 * ss(.016, .007, P[:, 1]), 0, 1)
    s.grid = (axis(-.004, .056, .0019, [(-.004, .028, .0010)]), axis(-.004, .272, .0022, [(-.004, .010, .0009), (.088, .128, .0010)]), axis(-.172, .126, .0021, [(.072, .122, .0009), (-.018, .006, .0012)])); return [s]
_TQ = np.array(TAIL, dtype=F)
def tailw(Q):
    d, t = seg_dist(Q, _TQ); w2 = ss(.22, .42, t); w3 = ss(.50, .68, t); return dict(tail1=1 - w2, tail2=w2 * (1 - w3), tail3=w2 * w3)
def chart(q, reg):
    out = []; fr = H.d(.85, 0, .5)
    for r, n, p in zip(reg, q.n, q.p):
        if r in ("body", "neck"): out.append("body")
        elif r in ("head", "nose"): out.append("headu" if n @ H.u < -.6 and (p - H.o) @ H.f < .044 else "head")
        elif r == "ear": out.append("eari" if n @ np.array(fr) > .05 else "earo")
        elif r in ("fleg", "hleg", "paw"): f = "f" if p[2] > .015 else "h"; out.append(f + ("sole" if n[1] < -.75 and p[1] < .005 else "lego" if n[0] > -.05 else "legi"))
        else: out.append(r)
    return out
def ear_in(v): return v.r("ear") * ss(.05, .5, v.n @ unit(H.d(.85, 0, .5)))
def paint(px):
    hd = px.r("head", "nose"); tl = px.r("tail"); sh = np.clip(hd + px.r("paw") + px.r("ear"), 0, 1); fl = tail_flow(px); px.flow = skin.tangent(px.flow * (1 - tl)[:, None] + fl * tl[:, None], px.n); ln = .0095 - .003 * sh + .024 * tl; brush = skin.strands(px.p, px.flow if False else tail_flow(px), .0030, .040, 21, 3)
    h, s, tip = fur(px, np.where(tl > .5, .0016, .0012), .008 + .012 * tl, .00026, ln, ln * (.28 - .06 * tl), ln * (.33 - .07 * tl), .00026, 8, np.clip(1 - .75 * sh - .35 * tl, 0, 1)); ax = np.stack([px.x, px.y, px.z], 1); nose = ss(.35, .75, px.r("nose")); d = np.linalg.norm(ax - V(*H(.0245, .0042, .0138)), axis=1) / .0057; lid = ss(1.17, 1.08, d); f = np.clip(np.maximum.reduce([nose, lid, ear_in(px) * .5]), 0, 1); f2 = np.clip(nose + lid, 0, 1); return dict(h=h * (1 - f2) * (1 + .6 * tl), s=(s + .22 * tl * (brush - .5)) * (1 - f2) + f2 * .86, feat=f, pat=tl * np.clip(.15 + .75 * brush, 0, 1))
def tail_flow(px):
    d, t = seg_dist(np.stack([px.x * 0, px.y, px.z], 1), _TQ); i = np.clip((t * (len(_TQ) - 1)).astype(int), 0, len(_TQ) - 2); f = _TQ[i + 1] - _TQ[i]; f /= np.linalg.norm(f, axis=1, keepdims=True); o = px.p - (_TQ[i] + f * ((px.p - _TQ[i]) * f).sum(1, keepdims=True)); o /= np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-6); return f + .35 * o
def feat(v):
    """1 nose, 2 lids and claws, 3 inside of the ear"""
    r = v.Rg.argmax(1); n = {k: i for i, k in enumerate(REGS)}; q = np.stack([np.abs(v.p[:, 0]), v.p[:, 1], v.p[:, 2]], 1) - H.o; return np.select([r == n["ear"], (q @ H.f) > .040], [3, 1], 2)
_g = [.05, .4, .5, .75]
VARIANTS = {
    "fuchsrot": dict(lid="#74402A", c=["#844A2C", "#F2E6D2", "#F2E6D2", "#62301C", "#A86C42"], f=["#1A0F0A", "#3A2420", "#2A1A14", "#B98468"], rag=.5, soft=.10, fuzz=.7, gloss=_g),
    "dunkelbraun": dict(lid="#452E22", c=["#4E3426", "#EFE4D4", "#EFE4D4", "#2E1E17", "#7A5238"], f=["#1A0F0A", "#2E201C", "#1E1412", "#8A6A5A"], rag=.5, soft=.10, fuzz=.7, gloss=_g),
    "schwarz": dict(lid="#2A2422", c=["#27211F", "#E9E0D2", "#E9E0D2", "#171313", "#4A3A32"], f=["#1A0F0A", "#241C1A", "#15100F", "#6A544A"], rag=.5, soft=.10, fuzz=.6, gloss=_g),
}
LOOK = ["side", "front", "back", "q", "head", "headf", "headq", "q@dunkelbraun", "clay_side", "foot", "lod1", "lod2"]
def coat(var, v):
    P = v.p; ax = np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1); x, y, z = ax.T; q = ax - H.o; t, u = q @ H.f, q @ H.u; hd = v.r("head", "nose"); tl = v.r("tail"); lg = v.r("fleg", "hleg", "paw"); belly = np.maximum.reduce([ss(.040, .030, y) * (1 - lg) * (1 - tl), ss(.055, .064, z + .10 * (.075 - y)) * ss(.088, .076, y) * (1 - hd) * ss(.021, .015, x) * (1 - lg), hd * ss(-.0085, -.0125, u) * ss(.046, .036, t)])
    return np.stack([np.clip(belly, 0, 1), 0 * y, np.clip(.45 * ss(.095, .108, y) * (1 - hd) * (1 - tl) + .55 * v.r("ear") + .30 * v.r("paw") + .30 * tl * ss(.13, .08, y), 0, 1), .75 * tl], 1)
def locks():
    o = []; T = Table([(i, *p, r) for i, (p, r) in enumerate(zip(TAIL, TR))])
    for i, k in enumerate((1.3, 2.0, 2.7, 3.4, 4.1, 4.8, 5.5, 6.2)): # the brush, both sides and behind
        a, b = T(np.array([k]))[0], T(np.array([min(k + .35, 7)]))[0]; f = unit(b[:3] - a[:3]); r = float(a[3]); L = .026 + .010 * math.sin(k * .5); p = a[:3]; bn = "tail1" if k < 2.2 else "tail2" if k < 4.2 else "tail3"; back = unit(np.cross(f, (1, 0, 0)))
        o.append(dict(pts=[p + V(r * .55, 0, 0), p + V(r * 1.05, 0, 0) + f * L * .55, p + V(r * 1.32, 0, 0) + f * L * 1.15], w=(.030, .036, .024), side=back, card="brush", bone=bn, n=(.8, .2, .3), lod=1 if i % 2 else 0, **{"from": p + V(r * .8, 0, 0)}))
        o.append(dict(pts=[p - back * r * .55, p - back * r * 1.0 + f * L * .55, p - back * r * 1.25 + f * L * 1.15], w=(.034, .040, .026), side=(1, 0, 0), card="brush", bone=bn, both=False, n=-back, lod=1 if i % 2 else 0, **{"from": p - back * r * .8}))
    e = T(np.array([6.7]))[0]; o.append(dict(pts=[e[:3], e[:3] + V(0, -.006, .018), e[:3] + V(0, -.022, .030)], w=(.026, .030, .014), side=(1, 0, 0), card="brush", bone="tail3", both=False, lod=1, n=(0, .7, .7)))
    o.append(dict(pts=[H(.003, .030, .0135), H(-.002, .044, .0155), H(-.009, .056, .0160)], w=(.0085, .0095, .0060), side=H.d(-.5, 0, 1), card="tuft", bone="earL", lod=1, n=(.5, .3, .6))); return o
