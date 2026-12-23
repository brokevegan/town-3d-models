# The rabbit („das Kaninchen“): sits on its long hind feet with big folded haunches under an arched back; short front legs, a
# rounded nose with a split lip, upright ears that are hollow inside, a white scut. Back height 0.22 m, ears 0.36 m.
from rig import *
SCALE = .24; SIZE = (512, 680)
H = Local((0, .206, .114), (0, -.24, .97))
J = dict(hips=(0, .145, -.085), spine=(0, .165, -.035), chest=(0, .130, .055), neck1=(0, .145, .090), neck2=(0, .172, .114), head=(0, .194, .130), jaw=H(.035, -.018), ear=H(.012, .026, .013), tail1=(0, .112, -.148), tail2=(0, .116, -.162), tail3=(0, .120, -.172),
         f1=(.034, .098, .098), f2=(.040, .068, .062), f3=(.034, .026, .094), f4=(.034, .010, .104), h1=(.046, .125, -.080), h2=(.068, .082, .010), h3=(.056, .022, -.122), h4=(.054, .010, -.040))
BONES = quad_bones(J); MIRROR = mirror_of(BONES); MARKS = dict(nose=H(.106, -.006), belly=(0, .03, 0), top=(0, .35, .13))
REGS = ["body", "neck", "head", "nose", "ear", "tail", "fleg", "hleg", "paw"]
HEAD = (H(.035, .03), .27); FOOT = ((.05, .06, -.04), .26)
EYE = dict(pupil=(.62, .62), iris=.92, light=(.22, .32)); CARDS = dict(puff=(96, 128, "down"), cheek=(224, 128, "fringe"), ruff=(352, 160, "fringe"))
GAIN = {"head": 1.35, "headu": 1.1, "earo": 1.0, "eari": 1.15, "legi": .7, "sole": .5, "body": 1.0, "haunch": 1.0}

def solids():
    s = Solid("body"); s.tris = (8200, 2500, 300); b = torso(J, (-.045, .03), .035)
    s.add(loft([(-.165, .140, .075, .026), (-.140, .184, .042, .054), (-.095, .216, .028, .070, -.1), (-.045, .222, .030, .074, -.1), (.010, .208, .038, .067, -.05), (.055, .188, .050, .057), (.095, .172, .062, .047), (.122, .152, .082, .032)], ends=(.03, .03)), b, .014, "body", (0, -.12, -1), soft=.014)
    s.add(tube([(0, .125, .085), (0, .160, .112), (0, .191, .134)], [.052, .049, .043], flat=((1, 0, 0), .95)), along((0, .72, .69), [("chest", -9), ("neck1", .168), ("neck2", .205), ("head", .232)], .014), .022, "neck", (0, -.6, -.8), soft=.012)
    s.add(ell((0, .092, .112), (.030, .032, .030)), "chest", .022, "body", (0, -1, 0))
    # the haunch: the folded thigh with the knee well forward, shank under it, the long foot flat on the ground
    s.add(ell((.061, .092, -.058), (.033, .066, .066), (0, -.35, .94)), "h1L", .010, "hleg", (0, -.5, -.85), soft=.010); s.add(ell((.066, .066, -.012), (.021, .034, .036), (0, -.3, .95)), "h1L", .012, "hleg", (0, -.8, -.4), soft=.010)
    s.add(cap((.068, .062, .0), (.057, .026, -.118), .019, .0125), "h2L", .012, "hleg", (0, -.4, -1)); s.add(ell((.056, .020, -.124), (.0115, .0145, .0145)), "h3L", .008, "hleg", (0, -.3, 1))
    s.add(cap((.056, .0165, -.120), (.054, .0125, -.045), .0125, .0125, ((1, 0, 0), 1.15)), "h3L", .006, "paw", (0, 0, 1), soft=.006); s.add(ell((.054, .012, -.022), (.0165, .0125, .026)), "h4L", .007, "paw", (0, -.1, 1)); toes(s, (.054, 0, -.0005), (.03, 0, 1), "h4L", 4, .0078, (.0056, .0085, .0115), .002, arc=.0022, fan=.12)
    # front legs
    s.add(cap((.034, .104, .096), (.040, .068, .064), .024, .018, ((1, 0, 0), .8)), "f1L", .014, "fleg", (0, -1, -.3)); s.add(cap((.0395, .070, .063), (.034, .028, .092), .0165, .0112), "f2L", .010, "fleg", (0, -1, .3)); s.add(cap((.034, .028, .092), (.034, .014, .102), .0112, .0112), "f3L", .006, "paw", (0, -1, .5)); s.add(ell((.034, .0105, .112), (.0118, .0105, .0165)), "f4L", .006, "paw", (0, -.1, 1)); toes(s, (.034, 0, .1235), (.04, 0, 1), "f4L", 4, .0056, (.0042, .0066, .0082), .0016, arc=.0017)
    s.add(ell((0, .123, -.169), (.016, .020, .016)), "tail1", .004, "tail", (0, .4, -1), soft=.005)
    # head: a long oval from the side, cheeks, a blunt nose
    s.add(loft([(-.012, .012, -.024, .020), (.010, .034, -.037, .0340), (.035, .0410, -.041, .0390, -.1), (.058, .0350, -.040, .0365, -.2), (.078, .0245, -.036, .0300, -.2), (.093, .0145, -.029, .0235, -.15), (.103, .004, -.021, .0155)], o=H.o, fwd=H.f, ends=(.018, .012)), "head", .016, "head", H.d(-1, -.2), soft=.008)
    s.add(ell(H(.040, -.016, .023), (.021, .025, .029), H.f), "head", .012, "head", H.d(-1, -.4)); s.add(ell(H(.090, -.0125, .0115), (.0135, .0135, .0155), H.f), "head", .007, "head", H.d(-1, -.4)); s.add(ell(H(.080, -.029, 0), (.012, .009, .016), H.f), "jaw", .008, "head", H.d(-1), soft=.004)
    s.add(ell(H(.1045, -.0010, 0), (.0074, .0050, .0045), H.f), "head", .003, "nose", soft=.0014)
    fn, k = eye(s, H(.050, .0105, .0325), .0106, H.d(.26, .12, .95), H.d(-.05, 1), slit=(1.15, .92), tilt=0, lid=.13, k=.5); s.add(fn, "head", k, "head", H.d(-1)); finish_eyes(s)
    s.add(leaf(H(.004, .022, .010), (.037, .354, .086), (1, -.1, .45), .0225, .0084, cup=-.42, curve=-.05, wmid=.52, base_w=.45), "earL", .008, "ear", (0, 1, -.15), soft=.005)
    s.disp(groove([H(.110, -.004), H(.108, -.0125), H(.103, -.019)], .0014, .0022)); s.disp(groove([H(.104, -.0185, .001), H(.098, -.0195, .008), H(.088, -.0205, .0155), H(.078, -.0195, .0205)], .0015, .0022)); s.disp(groove([H(.1125, -.0005, .0025), H(.1085, .0015, .0062)], .0011, .0018))
    s.disp(groove([(.080, .150, -.045), (.092, .118, .004), (.088, .070, .030), (.074, .040, .030)], .0075, .0048)) # the edge of the haunch
    floor(s, .0015); s.detail = lambda P: np.clip(ss(.095, .115, P[:, 2]) * ss(.14, .155, P[:, 1]) + .6 * ss(.035, .015, P[:, 1]), 0, 1)
    s.grid = (axis(-.006, .100, .0036, [(-.006, .045, .0021)]), axis(-.006, .368, .0036, [(-.006, .022, .0018), (.165, .235, .0020)]), axis(-.200, .250, .0038, [(.136, .235, .0020), (-.03, .015, .0026)])); return [s]
def chart(q, reg):
    out = []; fr = unit((.45, 0, .9))
    for r, n, p in zip(reg, q.n, q.p):
        if r in ("body", "neck"): out.append("body")
        elif r in ("head", "nose"): out.append("headu" if n @ H.u < -.55 else "head")
        elif r == "ear": out.append("eari" if n @ fr > .05 else "earo")
        elif r in ("fleg", "hleg", "paw"): f = "f" if p[2] > .035 else "h"; out.append(f + ("sole" if n[1] < -.75 and p[1] < .012 else "lego" if n[0] > -.1 else "legi"))
        else: out.append(r)
    return out
for k_ in "fh": GAIN[k_ + "sole"] = .45; GAIN[k_ + "legi"] = .7
def ear_in(v): return v.r("ear") * ss(.05, .55, v.n @ unit((.45, 0, .9)))
def paint(px):
    hd = px.r("head", "nose"); pw = px.r("paw"); ear = px.r("ear"); fluff = np.clip(px.r("tail") + ss(.05, .1, px.z) * ss(.16, .12, px.y) + .5 * px.r("neck"), 0, 1); ln = .017 + .008 * fluff - .006 * np.clip(hd + pw + ear, 0, 1)
    h, s, tip = fur(px, .0019, .013, .00042, ln, ln * .30, ln * .36, .00050, 6, np.clip(1 - .7 * np.clip(hd + pw + ear, 0, 1), 0, 1)); ax = np.stack([px.x, px.y, px.z], 1); nose = ss(.35, .75, px.r("nose")); d = np.linalg.norm(ax - V(*H(.050, .0105, .0325)), axis=1) / .0106; lid = ss(1.17, 1.08, d)
    inn = ear_in(px); q = ax - V(*H(.004, .022, .010)); m = seg(px.p, [H(.004, .022, .010), (.037, .354, .086)]); inn = inn * ss(.0185, .0135, m); vein = skin.fbm3(px.p, (300, 60, 300), 4); lip = np.exp(-(seg(px.p, [H(.110, -.004), H(.108, -.0125), H(.103, -.019)]) / .0011) ** 2) * hd
    f = np.clip(np.maximum.reduce([nose, lid, inn * .9, lip * .8]), 0, 1); h = h * (1 - f); s = s * (1 - f) + f * (.84 + .20 * vein * inn) - .2 * ss(1.1, .9, np.linalg.norm((ax - V(*H(.109, .001, .0052))) / .0022, axis=1)) * nose; return dict(h=h, s=s, feat=f)
def seg(P, pts): return seg_dist(np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1), pts)[0]
def feat(v):
    """1 nose and lip, 2 lids, 3 inside of the ear"""
    r = v.Rg.argmax(1); n = {k: i for i, k in enumerate(REGS)}; q = np.stack([np.abs(v.p[:, 0]), v.p[:, 1], v.p[:, 2]], 1) - H.o; return np.select([r == n["ear"], (q @ H.f) > .08], [3, 1], 2)
VARIANTS = {
    "wildgrau": dict(lid="#7A6654", c=["#8A7460", "#F0EAE0", "#CDB394", "#4F4137", "#4F4137"], f=["#2A1A12", "#C48F84", "#3A2E28", "#D9A79A"], rag=.55, soft=.22, gloss=[.07, .5, .5, .7]),
    "weiss": dict(lid="#E2DCD2", c=["#F1EEE8", "#FFFFFF", "#FFFFFF", "#D9CFC2", "#D9CFC2"], f=["#3B5570", "#E0A29A", "#D9B0A6", "#EBB9AE"], rag=.3, soft=.2, gloss=[.07, .5, .5, .7]),
    "gescheckt": dict(lid="#3A302C", c=["#F0EBE2", "#3A302C", "#3A302C", "#C9BBA8", "#3A302C"], f=["#22150E", "#C98F86", "#2A2220", "#B98A80"], rag=.35, soft=.14, gloss=[.07, .5, .5, .7]),
    "zimt": dict(lid="#8C6140", c=["#A1714A", "#F0E2CC", "#DFC29A", "#70452A", "#70452A"], f=["#2A170C", "#C98A7A", "#5A3422", "#DDA892"], rag=.55, soft=.22, gloss=[.07, .5, .5, .7]),
}
LOOK = ["side", "front", "back", "q", "head", "headq", "q@weiss", "q@gescheckt", "q@zimt", "foot", "clay_q", "lod2"]
def coat(var, v):
    P = v.p; ax = np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1); x, y, z = ax.T; q = ax - H.o; t, u = q @ H.f, q @ H.u; hd = v.r("head", "nose"); ear = v.r("ear"); tl = v.r("tail")
    belly = np.maximum.reduce([ss(.075, .045, y) * (1 - v.r("hleg", "paw", "fleg")), tl * ss(.150, .134, y), hd * ss(-.016, -.028, u)])
    if var == "gescheckt":
        n = skin.fbm3(P, 13, 7, 2); m = half(.44 - n - .22 * ss(.18, .21, y), .07) * (1 - hd) * (1 - ear) * ss(.05, .08, y); m = np.maximum.reduce([m, ear, hd * blob(ax, H(.050, .012, .032), (.018, .017, .020), .4), hd * blob(ax, H(.104, -.006, .010), (.012, .010, .014), .5)]); return np.stack([m, 0 * y, .3 * ss(.05, .0, y), 0 * y], 1)
    dark = np.clip(.55 * ss(.16, .22, y) * (1 - hd) * (1 - ear) + .7 * ear * ss(.30, .35, y) + .25 * hd * ss(.015, .035, u), 0, 1); ring = hd * blob(ax, H(.050, .0095, .031), (.0165, .0160, .018), .45); return np.stack([np.clip(belly, 0, 1), .75 * np.maximum(ring * .8, .55 * v.r("neck") * ss(.13, .10, z)), dark if var != "weiss" else .5 * ss(.05, 0, y), 0 * y], 1)
def locks():
    line, r = [(0, .112, -.146), (0, .122, -.166), (0, .134, -.182)], [.012, .017, .012]; LEN = lambda k, ph: .026 - .003 * math.cos(ph) # the scut: a ball of short, soft hair
    return brush(line, r, lambda k: "tail2", LEN, lambda k: .027, "puff", rows=4, around=4, span=(.25, 1.9), lift=1.0, core=.75, seed=2, close=.1) + tip(line[-1], (0, .35, -1), .021, .024, "puff", "tail2", (0,), (.004, .112, -.186), 2, .6) + brush(line, r, lambda k: "tail2", lambda k, ph: .031, lambda k: .036, "puff", rows=2, around=2, span=(.4, 1.8), lift=.95, core=.6, lv=(1,), seed=3, close=.1, cast=True)
