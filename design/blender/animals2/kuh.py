# The cow („die Kuh“): 1.42 m at the withers; hip bones, deep barrel, udder, cloven hooves, a broad wet muzzle, a tag in the ear.
from rig import *
SCALE = 1.42; SIZE = (768, 680)
H = Local((0, 1.405, 1.10), (0, -.60, .80))
J = dict(hips=(0, 1.12, -.52), spine=(0, 1.15, -.15), chest=(0, 1.12, .28), neck1=(0, 1.16, .66), neck2=(0, 1.26, .90), head=(0, 1.345, 1.11), jaw=H(.10, -.09), ear=H(.03, .02, .10), tail1=(0, 1.34, -.79), tail2=(0, 1.02, -.885), tail3=(0, .70, -.89),
         f1=(.19, .93, .64), f2=(.20, .74, .47), f3=(.165, .415, .525), f4=(.160, .075, .535), h1=(.16, 1.08, -.54), h2=(.235, .75, -.36), h3=(.185, .50, -.735), h4=(.175, .075, -.665))
BONES = quad_bones(J); MIRROR = mirror_of(BONES); MARKS = dict(nose=H(.53, -.03), belly=(0, .55, 0), top=(0, 1.55, 1.12))
REGS = ["body", "neck", "head", "nose", "ear", "horn", "udder", "tail", "fleg", "hleg", "hoof"]
FAR_FEAT = {5: 3}; HEAD = (H(.24, -.03), .82); FOOT = ((.17, .3, .5), .9)
EYE = dict(pupil=(.66, .34), shape="slot", iris=.80, light=(.10, .36)); CARDS = dict(tail=(96, 224, "hair"), poll=(320, 128, "fringe"))
GAIN = {"head": 1.45, "headu": 1.2, "earo": 1.0, "eari": 1.1, "horn": .9, "udder": .9, "fsole": .4, "hsole": .4, "fhoofi": .7, "hhoofi": .7, "flegi": .8, "hlegi": .8, "body": .92}

def solids():
    s = Solid("body"); s.tris = (9000, 2700, 310); b = torso(J, (-.26, .20), .16)
    s.add(loft([(-.82, 1.28, 1.08, .080), (-.755, 1.355, .97, .155, .2), (-.60, 1.405, .78, .238, .25), (-.38, 1.385, .60, .280, .1), (-.08, 1.365, .545, .315, -.1), (.22, 1.375, .555, .302, -.1), (.46, 1.415, .60, .245, 0), (.62, 1.39, .66, .205), (.76, 1.30, .74, .150), (.86, 1.17, .85, .085)], ends=(.06, .07)), b, .05, "body", (0, -.35, -1), soft=.05)
    s.add(cap((.115, 1.28, .47), (.195, .93, .63), .075, .105, ((1, 0, 0), .55)), "chest", .09, "body", (0, -1, -.4)); s.add(ell((0, .80, .76), (.075, .17, .13)), "chest", .10, "body", (0, -1, 0))
    s.add(tube([(0, 1.10, .62), (0, 1.235, .88), (0, 1.335, 1.10)], [.265, .190, .145], flat=((1, 0, 0), .62)), along((0, .45, .9), [("chest", -9), ("neck1", 1.06), ("neck2", 1.33), ("head", 1.58)], .07), .10, "neck", (0, -.7, -.7), soft=.05)
    s.add(tube([(0, .86, .82), (0, .99, .97), (0, 1.13, 1.09)], [.12, .10, .06], flat=((1, 0, 0), .34)), along((0, .45, .9), [("chest", -9), ("neck1", 1.10), ("neck2", 1.33)], .07), .06, "neck", (0, -1, -.3)) # dewlap
    hoofed(s, J, dict(f=dict(up=(.115, .092), mid=(.078, .046), joint=.050, bone=.034, hoof=.050), h=dict(up=(.185, .125), mid=(.098, .050), joint=.050, bone=.036, hoof=.049, flat=.56)))
    s.add(tube([(.10, 1.17, -.700), (.150, .97, -.705), (.195, .76, -.655), (.188, .58, -.690)], [.100, .112, .086, .047], flat=((1, 0, 0), .75)), "h1L", .08, "body", (0, -1, -.15))
    s.add(ell((.190, .800, -.575), (.058, .150, .115)), "h1L", .08, "body", (0, -1, -.15)) # the thigh runs into the lower leg without a dent
    s.add(ell((.055, .605, -.40), (.105, .115, .165)), "hips", .05, "udder", (0, -1, 0), soft=.012)
    for z in (-.32, -.47): s.add(cap((.068, .52, z), (.074, .445, z + .005), .019, .012), "hips", .014, "udder", soft=.006)
    s.add(tube([(0, 1.355, -.77), (0, 1.315, -.865), (0, 1.12, -.90), (0, .82, -.90), (0, .60, -.89), (0, .47, -.885)], [.050, .040, .027, .021, .030, .012]), along((0, -1, 0), [("tail1", -9), ("tail2", -1.06), ("tail3", -.74)], .06), .03, "tail", (0, -1, 0))
    s.add(loft([(-.03, .055, -.13, .080), (.04, .080, -.175, .110, .1), (.11, .080, -.185, .124, .25), (.18, .070, -.172, .118, .25), (.26, .056, -.148, .092, .1), (.35, .046, -.128, .075), (.43, .044, -.118, .080, 0, 2.4), (.485, .036, -.108, .083, 0, 2.5), (.525, .012, -.088, .066)], o=H.o, fwd=H.f, ends=(.05, .035)), "head", .05, "head", H.d(-1, -.2), soft=.02)
    s.add(ell(H(.07, -.085, .070), (.050, .080, .095), H.f), "head", .05, "head", H.d(-1, -.4)); s.add(cap(H(.12, -.135), H(.455, -.108), .060, .040, (H.l, 1.35)), "jaw", .02, "head", H.d(-1), soft=.008)
    s.add(ell(H(.500, -.018), (.074, .050, .034), H.f), "head", .015, "nose", H.d(1), soft=.006); s.add(ell(H(.480, -.090), (.060, .026, .040), H.f), "jaw", .012, "nose", H.d(1), soft=.008)
    s.add(ell(H(.135, .056, .088), (.026, .018, .045), H.f), "head", .04, "head", H.d(-1)); s.add(ell(H(-.015, .070), (.060, .035, .045), H.f), "head", .04, "head", H.d(.5, -.5))
    fn, k = eye(s, H(.158, .026, .099), .0345, H.d(.38, .08, .92), H.d(-.32, .95), slit=(1.18, .84), tilt=-.02, lid=.13); s.add(fn, "head", k * .8, "head", H.d(-1)); finish_eyes(s)
    s.add(leaf(H(.028, .010, .085), (.325, 1.335, 1.075), (0, 1, .25), .068, .020, cup=.30, curve=-.06, wmid=.5, base_w=.42), "earL", .022, "ear", (1, -.1, -.1), soft=.012)
    s.add(tube([H(-.015, .055, .070), (.165, 1.475, 1.115), (.215, 1.535, 1.155), (.205, 1.590, 1.185)], [.030, .026, .018, .006]), "head", .010, "horn", (0, 1, 0), soft=.004)
    s.sub(ell(H(.527, -.002, .047), (.013, .009, .022), H.d(1, .1, .6)), .008); s.disp(groove([H(.538, -.040, .0), H(.520, -.052, .045), H(.478, -.066, .080), H(.40, -.078, .080), H(.33, -.080, .085)], .010, .012)); s.disp(groove([H(.545, .02), H(.545, -.04)], .006, .005))
    s.disp(bump((.225, 1.335, -.50), (.06, .05, .09), .028)); s.disp(bump((.095, 1.27, -.80), (.045, .05, .05), .02)); s.disp(bump((.22, 1.12, -.42), (.08, .13, .10), -.030)) # hooks, pins, the hollow of the flank
    for i in range(4): s.disp(groove([(.25, 1.22, .10 - i * .085), (.31, .95, .06 - i * .085), (.27, .72, .04 - i * .085)], .026, .0022))
    floor(s, .008); s.detail = lambda P: np.clip(ss(.95, 1.08, P[:, 2]) * ss(1.0, 1.1, P[:, 1]) + .7 * ss(.16, .09, P[:, 1]) + .35 * ss(.62, .5, P[:, 1]), 0, 1)
    s.grid = (axis(-.03, .36, .016, [(-.03, .13, .0085)]), axis(-.05, 1.64, .017, [(-.05, .11, .0095), (1.02, 1.50, .0095)]), axis(-.98, 1.60, .018, [(1.08, 1.60, .0088), (.49, .63, .010), (-.72, -.57, .010)])); return [s]
def chart(q, reg):
    out = []
    for r, n, p in zip(reg, q.n, q.p):
        if r in ("fleg", "hleg", "hoof"): out.append(hoof_chart(r, n, p))
        elif r in ("body", "neck"): out.append("body")
        elif r in ("head", "nose"): out.append("headu" if n @ H.u < -.6 and (p - H.o) @ H.f < .48 else "head")
        elif r == "ear": out.append("earo" if n[2] < .15 else "eari")
        else: out.append(r)
    return out
def paint(px):
    hd = px.r("head", "nose"); h, s, tip = fur(px, .0085, .06, .0016, .05, .013, .017, .0010, 3, .55 * (1 - hd)); nose = ss(.35, .75, px.r("nose")); horn = ss(.3, .7, px.r("horn")); hoof = leg_marks(px); ud = ss(.3, .75, px.r("udder")); ax = np.stack([px.x, px.y, px.z], 1)
    d = np.linalg.norm(ax - V(*H(.158, .026, .099)), axis=1) / .0345; lid = ss(1.18, 1.08, d); ear_in = px.r("ear") * ss(.0, .5, px.n[:, 2]) * ss(1.0, .6, np.abs((ax - V(.21, 1.355, 1.09)) @ V(0, 1, .2)) / .055); wet = skin.cells3(px.p, 95, 2)[0]
    ring = .5 + .5 * np.sin(px.y * 420) ; f = np.maximum.reduce([nose, horn, hoof, ud * .92, lid, ear_in * .8]); f1 = np.clip(f, 0, 1); hole = ss(1.6, .8, np.linalg.norm((ax - V(*H(.535, -.002, .050))) / .017, axis=1)) * nose
    h = h * (1 - f1) + nose * wet * .0022 + hoof * ring * .0008 + horn * (.5 + .5 * np.sin(px.x * 300)) * .0008 + ud * skin.fbm3(px.p, 40, 3) * .003; s = s * (1 - f1) + f1 * (.86 + .12 * skin.fbm3(px.p, 60, 1)) - nose * .15 * wet - hole * .5
    tag = ss(1.15, .9, np.maximum(np.abs(ax @ V(1, 0, 0) - .235) / .026, np.abs(px.y - 1.352) / .032)) * px.r("ear") * ss(-.3, -.6, px.n[:, 2]); return dict(h=h * (1 - tag), s=s * (1 - tag) + tag * .95, feat=np.maximum(f1, tag))
def feat(v):
    """1 nose and lids, 2 hoof, 3 udder and ear, 4 horn, 5 ear tag, 6 lids"""
    r = v.Rg.argmax(1); n = {k: i for i, k in enumerate(REGS)}; return np.select([near_eye(v, H(.158, .026, .099), .0345), r == n["hoof"], r == n["udder"], v.r("horn") > .08, (r == n["ear"]) & (v.n[:, 2] < -.1) & (v.lod == 0) & (np.abs(np.abs(v.p[:, 0]) - .235) < .06), r == n["ear"], v.p[:, 1] < .2], [6, 2, 3, 4, 5, 3, 2], 1)
VARIANTS = {
    "schwarzbunt": dict(lid="#2A2423", c=["#ECE7DE", "#1D1A1B", "#1D1A1B", "#C9BCA8", "#1D1A1B"], f=["#3A2414", "#4A3638", "#4A4038", "#E3A595", "#D8C9A6", "#E9B21E", "#2A2020"], rag=.30, soft=.16, gloss=[.1, .32, .5, .7, .45, .5, .6]),
    "fleckvieh": dict(lid="#6E3F2A", c=["#EDE5D8", "#7C4830", "#7C4830", "#C8B196", "#6B3216"], f=["#3A2414", "#D79A88", "#5A4636", "#E5AB9A", "#DCCBA2", "#E9B21E", "#B98272"], rag=.30, soft=.17, gloss=[.1, .32, .5, .7, .45, .5, .6]),
    "braunvieh": dict(lid="#5A4638", c=["#8C7562", "#5A4638", "#E3D9C9", "#4B3A30", "#4B3A30"], f=["#33200F", "#2B2425", "#3B332E", "#D09C8E", "#D9CDB4", "#E9B21E", "#33281F"], rag=.5, soft=.30, gloss=[.1, .3, .5, .7, .45, .5, .6]),
}
LOOK = ["side", "front", "back", "q", "head", "headq", "q@fleckvieh", "q@braunvieh", "clay_side", "foot", "lod1", "lod2"]
def coat(var, v):
    P = v.p; ax = np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1); y, z = P[:, 1], P[:, 2]; q = ax - H.o; t, u = q @ H.f, q @ H.u; hd = v.r("head", "nose", "horn"); ear = v.r("ear"); dirt = np.clip(.35 * ss(.5, .1, y) + .25 * ss(.80, .6, y) * v.r("body"), 0, 1)
    if var == "braunvieh": return np.stack([np.clip(ss(.9, 1.3, np.abs(z)) * .6 + .55 * ss(.7, .3, y) + hd * .5 + .3 * ss(1.25, 1.38, y), 0, 1), np.maximum(ss(.33, .37, t) * ss(.475, .43, t) * hd, .7 * ear * ss(.2, .6, v.n[:, 2])), .3 * ss(.5, .1, y), 0 * y], 1)
    n = skin.fbm3(P, 1.55, 11 if var == "schwarzbunt" else 23, 2, .35) + .05 * (skin.fbm3(P, 9, 3, 2) - .5)
    if var == "schwarzbunt": m = half(.50 - n - .06 * ss(.75, .55, y), .045); m = m * np.clip(1 - hd - ear, 0, 1) * (1 - v.r("fleg", "hleg")) + hd * half(.020 + .030 * ss(.30, .1, t) - ax[:, 0], .018) * ss(.47, .42, t) + ear; m = m * ss(.36, .60, y) * (1 - ss(-.86, -.875, z) * ss(.80, .72, y))
    else: m = half(.44 - n - .12 * ss(.75, .55, y), .045); m = m * np.clip(1 - hd - ear, 0, 1) + ear + .9 * hd * blob(ax, H(.150, .03, .110), (.05, .06, .06), .4); m = m * ss(.45, .55, y) * (1 - ss(1.02, 1.12, z) * (1 - hd) * (1 - ear)) * (1 - ss(-.86, -.875, z) * ss(.80, .72, y))
    m = m * (1 - np.clip(1.6 * v.r("udder"), 0, 1)); return np.stack([m, 0 * y, dirt * (1 - m), 0 * y], 1)
def locks():
    line = [(0, .72, -.893), (0, .62, -.890), (0, .52, -.886), (0, .42, -.880)]; r = [.024, .028, .024, .010]; o = brush(line, r, lambda k: "tail3", lambda k, ph: .20, lambda k: .075, "tail", rows=5, around=3, span=(.3, 2.8), lift=.30, core=.6, seed=7) + brush(line, r, lambda k: "tail3", lambda k, ph: .24, lambda k: .13, "tail", rows=2, around=2, span=(.6, 2.6), lift=.30, core=.5, lv=(1,), seed=8, cast=True)
    for x, y in ((.0, 0), (.035, .0)): o.append(dict(pts=[H(-.02, .095, x), H(.03, .105, x * 1.1), H(.085, .088, x * 1.2)], w=(.09, .10, .07), side=(1, 0, 0), card="poll", both=x > 0, n=H.d(.3, .95), round=.35, **{"from": H(.0, .08, x)}))
    return o
