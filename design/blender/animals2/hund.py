# 2026-12-22: hind legs changed at the user's wish (nothing may hang under the tail); keep the back of the thigh one clean line.
# The dog („der Hund“): a friendly medium town dog with a soft coat, drop ears and a feathered tail. Shoulder height 0.56 m.
from rig import *
SCALE = 0.56; SIZE = (512, 680)
H = Local((0, 0.690, 0.300), (0, -0.20, 0.98))
J = dict(hips=(0, .47, -.19), spine=(0, .50, -.08), chest=(0, .49, .06), neck1=(0, .50, .20), neck2=(0, .585, .285), head=(0, .660, .315), jaw=H(.075, -.03), ear=H(.045, .045, .052),
         tail1=(0, .515, -.285), tail2=(0, .47, -.385), tail3=(0, .415, -.49),
         f1=(.088, .415, .225), f2=(.097, .305, .135), f3=(.090, .130, .168), f4=(.090, .045, .186), h1=(.075, .455, -.215), h2=(.098, .312, -.135), h3=(.090, .160, -.305), h4=(.090, .045, -.285))
BONES = quad_bones(J); MIRROR = mirror_of(BONES)
REGS = ["body", "neck", "head", "muzzle", "nose", "ear", "tail", "fleg", "hleg", "paw"]
HEAD = (H(.10, -.01), .40); FOOT = ((.09, .1, .15), .4)
MARKS = dict(nose=H(.252, .008), belly=(0, .26, .1), top=(0, .765, .33))
EYE = dict(pupil=(0.50, 0.50), iris=0.90, light=(0.24, 0.32)); CARDS = dict(tail=(96, 160, "hair"), ruff=(256, 128, "fringe"), leg=(384, 128, "fringe"))
GAIN = {"head": 1.5, "headu": 1.3, "earo": 1.2, "eari": 0.8, "legi": 0.85, "pawi": 0.7, "tail": 0.9, "body": 0.95}

TAIL = [(0, .512, -.270), (0, .482, -.360), (0, .435, -.445), (0, .400, -.535), (0, .402, -.620)]; TR = [.034, .024, .020, .016, .007]
def solids():
    s = Solid("body"); s.tris = (8200, 2500, 300); b = torso(J, (-.10, .05), .075)
    # the trunk: rump, tucked loin, deep chest
    s.add(loft([(-.305, .505, .405, .046), (-.27, .537, .375, .078), (-.20, .548, .345, .096), (-.11, .552, .335, .094), (-.03, .553, .308, .106, .05), (.06, .560, .275, .115, .08), (.14, .574, .258, .110, .05), (.21, .562, .266, .096), (.27, .533, .312, .073), (.305, .495, .372, .046)], ends=(.03, .03)), b, .02, "body", (0, -.25, -1), soft=.02)
    s.add(ell((.056, .474, -.205), (.048, .055, .085)), "hips", .03, "body", (0, -.5, -1))                                   # croup muscle
    s.add(cap((.062, .492, .128), (.090, .425, .222), .038, .050, ((1, 0, 0), .62)), "chest", .035, "body", (0, -.8, -.5)) # shoulder blade
    s.add(tube([(0, .475, .195), (0, .560, .262), (0, .645, .305)], [.104, .088, .073], flat=((1, 0, 0), .86)), along((0, .72, .6), [("chest", -9), ("neck1", .46), ("neck2", .578), ("head", .672)], .035), .055, "neck", (0, -.8, -.55), soft=.02)
    s.add(ell((0, .395, .255), (.062, .070, .062)), "chest", .05, "body", (0, -1, 0))                                          # the breast
    # front leg: upper arm, elbow, forearm, wrist, pastern, paw
    s.add(cap(J["f1"], J["f2"], .054, .040, ((1, 0, 0), .8)), "f1L", .035, "fleg", (0, -1, -.3))
    s.add(cap((.097, .315, .130), (.092, .15, .163), .0375, .0205), "f2L", .022, "fleg", (0, -1, 0)); s.add(ell((.097, .318, .112), (.018, .024, .02)), "f2L", .02, "fleg", (0, -1, -.2))
    s.add(ell((.090, .134, .167), (.0225, .025, .0225)), "f3L", .014, "fleg", (0, -1, 0)); s.add(cap((.090, .125, .168), (.090, .05, .188), .0195, .0205, ((1, 0, 0), 1.12)), "f3L", .012, "fleg", (0, -1, .1))
    s.add(ell((.091, .028, .202), (.031, .027, .043)), "f4L", .014, "paw", (0, -.3, 1)); toes(s, (.092, 0, .236), (.06, 0, 1), "f4L", 4, .0138, (.0108, .0165, .024), .0075)
    # hind leg: thigh, stifle, second thigh, hock with its tendon, pastern, paw
    s.add(cap((.074, .445, -.205), (.094, .325, -.142), .080, .053, ((1, 0, 0), .60)), "h1L", .045, "hleg", (0, -1, -.35)); s.add(tube([(0.062, 0.472, -0.246), (0.076, 0.4, -0.236), (0.087, 0.325, -0.212), (0.091, 0.255, -0.226)], [0.042, 0.043, 0.034, 0.021], flat=((1, 0, 0), 0.8)), "h1L", 0.035, "hleg", (0, -1, -.15)) # back of the thigh: one line from the seat bone to the hock, nothing may hang here
    s.add(cap(J["h2"], (.091, .178, -.292), .045, .0215, ((1, 0, 0), .85)), "h2L", .03, "hleg", (0, -1, -.4)); s.add(cap((.091, .27, -.235), (.090, .176, -.322), .018, .0115), "h2L", .02, "hleg", (0, -1, -.4))
    s.add(ell((.090, .166, -.308), (.0175, .021, .021)), "h3L", .012, "hleg", (0, -1, 0)); s.add(cap((.090, .158, -.306), (.090, .05, -.287), .0185, .0195, ((1, 0, 0), 1.05)), "h3L", .012, "hleg", (0, -1, .1))
    s.add(ell((.091, .027, -.270), (.030, .026, .042)), "h4L", .014, "paw", (0, -.3, 1)); toes(s, (.092, 0, -.237), (.06, 0, 1), "h4L", 4, .0134, (.0105, .016, .023), .0075)
    # tail
    s.add(tube(TAIL, TR, flat=((1, 0, 0), .88)), along((0, -.15, -1), [("tail1", -9), ("tail2", .315), ("tail3", .425)], .03), .03, "tail", (0, -.35, -1))
    # head: skull, stop, muzzle, cheeks, lips
    s.add(loft([(-.012, .036, -.045, .045), (.03, .058, -.058, .058), (.07, .063, -.062, .0635), (.105, .056, -.060, .056, -.1), (.13, .038, -.057, .042, -.15), (.155, .027, -.054, .0345, -.2), (.19, .024, -.050, .0325, -.15, 2.4), (.222, .022, -.043, .029, -.1, 2.4), (.240, .018, -.034, .023)], o=H.o, fwd=H.f, ends=(.03, .018)), "head", .035, "head", H.d(-1, -.15), soft=.012)
    s.add(ell(H(.075, -.026, .036), (.029, .034, .044), H.f), "head", .025, "head", H.d(-1, -.4)); s.add(ell(H(.188, -.030, .0175), (.0175, .020, .046), H.f), "head", .014, "muzzle", H.d(-1, -.35), soft=.012)
    s.add(cap(H(.09, -.052), H(.205, -.047), .026, .0155, (H.l, 1.25)), "jaw", .012, "muzzle", H.d(-1, -.1), soft=.005)
    s.add(ell(H(.104, .037, .031), (.016, .009, .016), H.f), "head", .024, "head", H.d(-1, .1))                                  # brow
    s.add(ell(H(.236, .012), (.0185, .0135, .0135), H.f), "head", .005, "nose", H.d(1), soft=.0025)
    fn, k = eye(s, H(.122, .0185, .0345), .0150, H.d(.84, .10, .54), H.d(-.05, 1), slit=(1.12, .84), tilt=-.06, lid=.12); s.add(fn, "head", k * .8, "head", H.d(-1, -.1))
    finish_eyes(s)
    # drop ears
    s.add(leaf(H(.034, .050, .040), H(.078, -.080, .088), H.d(1, .30), .042, .0125, cup=-.10, curve=.13, wmid=.58, base_w=.42), "earL", .012, "ear", H.d(.3, -1, .3), soft=.006)
    s.sub(ell(H(.2475, .0125, .0088), (.0040, .0036, .008), H.d(1, .1, .45)), .003); s.disp(groove([H(.2525, .008), H(.247, -.012), H(.240, -.024)], .0022, .003))
    s.disp(groove([H(.243, -.023, .002), H(.236, -.028, .012), H(.215, -.0345, .0235), H(.185, -.0375, .032), H(.150, -.033, .039), H(.118, -.019, .046)], .0036, .0062)); s.disp(bump(H(.145, -.004, .036), (.02, .012, .02), -.003))
    # small forms: the furrow of the back, ribs, elbow fold
    s.disp(groove([(0, .56, .12), (0, .55, -.05), (0, .56, -.2)], .012, .003)); s.disp(bump((.09, .36, -.055), (.03, .05, .05), -.008)); floor(s)
    s.detail = lambda P: np.clip(1.0 * ss(.27, .33, P[:, 2]) * ss(.55, .60, P[:, 1]) + .75 * ss(.09, .05, P[:, 1]) + .25 * ss(.3, .1, P[:, 1]) + .7 * ss(-.29, -.34, P[:, 2]) * ss(.36, .39, P[:, 1]), 0, 1) # (the tail too: from far it has little hair to hide behind)
    s.far = lambda P: 2.0 * ss(-.29, -.34, P[:, 2]) * ss(.36, .39, P[:, 1])
    z = H(.12)[2]; s.grid = (axis(-.012, .19, .006, [(-.012, .06, .0033)]), axis(-.02, .80, .0065, [(-.02, .05, .0036), (H(.12)[1] - .05, H(.12)[1] + .05, .0032)]), axis(-.66, .60, .0068, [(H(.09)[2], H(.255)[2], .0031), (.19, .25, .0045), (-.28, -.21, .0045)]))
    return [s]

def chart(q, reg):
    out = []
    for r, n, p in zip(reg, q.n, q.p):
        if r in ("body", "neck"): out.append("body")
        elif r in ("head", "muzzle", "nose"): h = p - H.o; out.append("headu" if n @ H.u < -.55 and h @ H.f < .235 else "head")
        elif r == "ear": out.append("earo" if n[0] > 0 else "eari")
        elif r in ("fleg", "hleg", "paw"): f = "f" if p[2] > 0 else "h"; out.append(f + ("sole" if n[1] < -.8 and p[1] < .012 else "lego" if n[0] > 0 else "legi"))
        else: out.append(r)
    return out
for k in "fh": GAIN[k + "sole"] = .5; GAIN[k + "legi"] = .85

def shag(P):
    """Where the coat is long: breast, neck, breeches, tail, belly."""
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    return np.clip(ss(.12, .26, z) * ss(.30, .36, y) * ss(.70, .62, y) + 0.35 * ss(-.20, -.29, z) * ss(.22, .30, y) * ss(.49, .43, y) + .8 * ss(.36, .29, y) * ss(.27, .30, y) * ss(.2, .1, np.abs(z)) + ss(-.33, -.38, z) * ss(.33, .36, y), 0, 1)
def paint(px):
    L = shag(px.p); hd = px.r("head", "muzzle"); short = np.clip(hd + px.r("paw") + ss(.24, .14, px.y), 0, 1); nose = ss(.35, .75, px.r("nose")); ear = px.r("ear")
    ln = .022 + .034 * L - .010 * short + .012 * ear; h, s, tip = fur(px, .0034, .024, .0010, ln, ln * .26, ln * .31, .0011, 3, np.clip(1 - .75 * short, 0, 1))
    q = px.p - H.o; t, y = q @ H.f, q @ H.u; x = px.x
    mouth = np.exp(-(seg(px.p, [H(.243, -.023, .002), H(.236, -.028, .012), H(.215, -.0345, .0235), H(.185, -.0375, .032), H(.150, -.033, .039), H(.118, -.019, .046)]) / .0026) ** 2) * hd
    e = SOL_EYE(); d = np.linalg.norm(px.p * np.array([1, 1, 1]) - e["c"], axis=1) / e["r"]; lid = ss(1.19, 1.09, d); pore = skin.cells3(px.p, 420, 2)[0]
    h = h * (1 - nose) * (1 - .9 * lid) + nose * .0005 * pore; s = s * (1 - nose) + nose * (.72 + .25 * pore); feat = np.clip(np.maximum(np.maximum(nose, lid), mouth * .9), 0, 1)
    pads = ss(-.55, -.85, px.n[:, 1]) * px.r("paw") * ss(.014, .006, px.y); cl = claws(px); feat = np.maximum(feat, np.maximum(pads, cl)); return dict(h=h, s=s, feat=feat)
def seg(P, pts): return seg_dist(np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1), pts)[0]
def SOL_EYE(): return dict(c=V(*H(.122, .0185, .0345)), r=.0150)
def claws(px):
    m = np.zeros(len(px.p), F)
    for c in ((.092, 0, .236), (.092, 0, -.237)):
        f, u, l = frame((.06, 0, 1))
        for i in range(4):
            q = i - 1.5; p = V(*c) + l * (q * .0137) - f * (abs(q) ** 1.6 * .004) + u * .010 + f * .0195; m = np.maximum(m, ss(.0062, .0042, np.linalg.norm((px.p - p) * [1.5, 1, .8], axis=1)))
    return m
def feat(v):
    """Which feature colour: 1 nose and lips, 2 pads and claws, 3 lids."""
    return np.where(v.p[:, 1] < .1, 2, np.where(near_eye(v, H(.122, .0185, .0345), .0150), 3, 1))

VARIANTS = {
    "gold": dict(lid="#B07C42", c=["#C28A4A", "#E9CFA0", "#F3E4C6", "#8E5526", "#5A3416"], f=["#5B3418", "#241B1A", "#2E2624", "#4A3426"], rag=.35, soft=.26),
    "schwarz": dict(lid="#2A2422", c=["#1F1B1B", "#A4602C", "#F2EDE4", "#0E0C0D", "#0E0C0D"], f=["#4A2A14", "#151213", "#231F1F", "#1C1817"], rag=.40, soft=.15),
    "braun": dict(lid="#5C331C", c=["#6B3D22", "#F1E8DA", "#F1E8DA", "#43230F", "#43230F"], f=["#7A5226", "#3A2119", "#4A332B", "#45291E"], rag=.40, soft=.15),
}
LOOK = ["side", "front", "back", "q", "top", "head", "headf", "headq", "q@schwarz", "q@braun", "clay_side", "clay_headq", "foot", "lod1", "lod2", "under"]
def coat(var, v):
    P = v.p; x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; sx = P[:, 0]; q = P - H.o; q = np.stack([x, q[:, 1], q[:, 2]], 1); t, u = q @ H.f, q @ H.u; hd = v.r("head", "muzzle", "nose"); ear = v.r("ear"); L = shag(P)
    if var == "gold": # paler underneath, darker ears and back
        pale = np.clip(ss(.40, .29, y) * ss(-.3, -.2, z) * ss(.12, .03, x) + .75 * L * ss(.47, .33, y) + .6 * ss(-.32, -.44, z) * ss(.01, -.05, y - (.51 + (z + .27) * .42)) + .55 * hd * ss(-.02, -.05, u) + .5 * ss(.16, .05, y) * (x > 0), 0, 1)
        return np.stack([pale, np.clip(.9 * pale - .45, 0, .4), np.clip(.55 * ear + .22 * ss(.50, .56, y) * (1 - hd) * ss(.3, .2, z), 0, 1), 0 * y], 1)
    if var == "schwarz": # tan eyebrows, cheeks and legs, white blaze, breast and toes
        tan = np.maximum.reduce([half((y - .235) - .03 * ss(.0, -.2, z), .05) * (v.r("fleg", "hleg", "paw") > .2), blob(q, V(.030, 0, 0) + H.f * .108 + H.u * .047, (.010, .009, .012), .5), hd * half(np.abs(u + .032) - .022, .012) * ss(.05, .09, t), blob(P * [1, 1, 1] * np.array([1, 1, 1]) * 1 + 0, (np.sign(1) * .06, .36, .285), (.045, .05, .05), .5) + blob(P, (-.06, .36, .285), (.045, .05, .05), .5)])
        wh = np.maximum.reduce([half(np.abs(x) - .006 - .010 * ss(.10, .03, t) - .013 * ss(.13, .22, t), .012) * hd * ss(.0, .04, t), blob(P, (0, .39, .30), (.055, .12, .09), .35, .25, 30), half(y - .055, .02) * v.r("paw", "fleg", "hleg"), ss(-.545, -.60, z)]); return np.stack([tan, wh, .0 * y, .0 * y], 1)
    n = skin.fbm3(P, 5.5, 4, 2); m = half(.50 - n + .22 * ss(.36, .28, y), .10); m = np.maximum.reduce([m * (1 - hd) * (1 - ear), half(y - .17, .05), blob(P, (0, .42, .29), (.075, .14, .12), .4, .25, 25), half(np.abs(x) - .008 - .018 * ss(.10, .20, t), .012) * hd, ss(-.52, -.56, z)]); return np.stack([m, 0 * y, np.clip(.35 * ear, 0, 1), 0 * y], 1)

def locks():
    """The feathered tail: long hair hanging below, short hair lying on top."""
    bn = lambda k: "tail1" if k < 1.2 else "tail2" if k < 2.5 else "tail3"; LEN = lambda k, ph: (.052 + .062 * (.5 + .5 * math.cos(ph)) ** 1.3) * (.70 + .45 * math.sin(math.pi * min(k / 4.6, 1))); WID = lambda k: .040 + .012 * math.sin(math.pi * k / 4)
    o = brush(TAIL, TR, bn, LEN, WID, "tail", rows=9, around=4, span=(.55, 3.75), lift=.42, droop=(0, -.42, 0), core=.70, seed=4) + tip(TAIL[-1], (0, -.12, -1), .075, .042, "tail", "tail3", (0,), (.004, .400, -.590), 3, .22)
    o += brush(TAIL, TR, bn, lambda k, ph: LEN(k, ph) * 1.7, lambda k: WID(k) * 2.4, "tail", rows=3, around=1, span=(.9, 3.5), lift=.30, droop=(0, -.42, 0), core=.4, lv=(2,), seed=10, cast=True)
    return o + brush(TAIL, TR, bn, lambda k, ph: LEN(k, ph) * 1.25, lambda k: WID(k) * 1.9, "tail", rows=5, around=2, span=(.8, 3.6), lift=.38, droop=(0, -.40, 0), core=.6, lv=(1,), seed=9, cast=True) + tip(TAIL[-1], (0, -.12, -1), .075, .055, "tail", "tail3", (1,), (.004, .400, -.590), 1, .2)
