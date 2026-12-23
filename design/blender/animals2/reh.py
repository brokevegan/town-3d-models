# The roe deer („das Reh“): slender legs, a level back, a black nose with a white chin, big dark eyes, large ears, a pale rump
# and hardly any tail. Shoulder 0.70 m. The fawn („das Kitz“) uses the same mesh with other proportions and white spots.
from rig import *
SCALE = .70; SIZE = (512, 680)
H = Local((0, .945, .450), (0, -.36, .933))
J = dict(hips=(0, .60, -.22), spine=(0, .61, -.07), chest=(0, .58, .12), neck1=(0, .61, .28), neck2=(0, .75, .385), head=(0, .895, .465), jaw=H(.045, -.035), ear=H(.010, .024, .034), tail1=(0, .665, -.355), tail2=(0, .645, -.375), tail3=(0, .625, -.385),
         f1=(.066, .465, .255), f2=(.073, .390, .165), f3=(.060, .215, .190), f4=(.058, .030, .197), h1=(.070, .575, -.235), h2=(.086, .430, -.140), h3=(.060, .265, -.338), h4=(.056, .030, -.300))
BONES = quad_bones(J); MIRROR = mirror_of(BONES); MARKS = dict(nose=H(.218, -.012), belly=(0, .37, 0), top=(0, 1.05, .45))
REGS = ["body", "neck", "head", "nose", "ear", "tail", "fleg", "hleg", "hoof"]
HEAD = (H(.07, .02), .42); FOOT = ((.06, .13, .18), .36)
EYE = dict(pupil=(.74, .56), iris=.92, light=(.22, .34)); CARDS = dict(rump=(96, 128, "fringe"))
GAIN = {"head": 1.5, "headu": 1.2, "earo": 1.0, "eari": 1.25, "body": .95, "fsole": .4, "hsole": .4, "fhoofi": .8, "hhoofi": .8, "tail": .8}
KITZ = dict(hips=.355, trunk=[.58, .58, .54], neck=.56, head=.72, leg=.60, ear=.84, tail=[.6, .6, .6])
def solids():
    s = Solid("body"); s.tris = (5500, 1450, 300); b = torso(J, (-.11, .07), .075)
    s.add(loft([(-.368, .660, .590, .040), (-.340, .705, .555, .072), (-.265, .738, .480, .098), (-.15, .728, .412, .104, .05), (-.02, .708, .372, .114, .05), (.10, .704, .348, .114, .05), (.20, .716, .354, .102), (.28, .704, .392, .082), (.345, .645, .470, .048)], ends=(.035, .035)), b, .025, "body", (0, -.25, -1), soft=.025)
    s.add(cap((.050, .640, .165), (.070, .465, .250), .036, .044, ((1, 0, 0), .6)), "chest", .04, "body", (0, -.8, -.5))
    s.add(tube([(0, .575, .265), (0, .690, .345), (0, .805, .415), (0, .905, .465)], [.108, .076, .056, .049], flat=((1, 0, 0), .84)), along((0, .84, .54), [("chest", -9), ("neck1", .69), ("neck2", .83), ("head", .985)], .035), .045, "neck", (0, -.85, -.45), soft=.02)
    hoofed(s, J, dict(f=dict(up=(.048, .036), mid=(.0275, .0150), joint=.0170, bone=.0112, hoof=.0185), h=dict(up=(.088, .058), mid=(.045, .0160), joint=.0170, bone=.0118, hoof=.0180, flat=.60)))
    s.add(tube([(.044, .640, -.312), (.062, .545, -.322), (.076, .440, -.302), (.068, .345, -.310)], [.046, .052, .038, .0185], flat=((1, 0, 0), .72)), "h1L", .035, "hleg", (0, -1, -.15)) # back of the thigh: one line from the seat bone to the hock
    s.add(ell((0, .652, -.368), (.020, .026, .018)), "tail1", .014, "tail", (0, -.6, -1), soft=.008)
    s.add(loft([(-.015, .022, -.045, .034), (.018, .040, -.062, .0455), (.050, .042, -.066, .0490, .1), (.085, .034, -.060, .0420, .1), (.120, .023, -.049, .0310), (.155, .019, -.042, .0255), (.185, .017, -.038, .0245, 0, 2.3), (.212, .005, -.030, .0185)], o=H.o, fwd=H.f, ends=(.028, .014)), "head", .016, "head", H.d(-1, -.15), soft=.008)
    s.add(ell(H(.045, -.030, .026), (.021, .032, .042), H.f), "head", .018, "head", H.d(-1, -.4)); s.add(cap(H(.055, -.048), H(.185, -.034), .022, .0130, (H.l, 1.3)), "jaw", .007, "head", H.d(-1), soft=.004)
    s.add(ell(H(.2065, .0005), (.0178, .0145, .0105), H.f), "head", .004, "nose", soft=.0024)
    fn, k = eye(s, H(.072, .0100, .0378), .0152, H.d(.36, .10, .93), H.d(-.12, 1), slit=(1.24, .84), tilt=.06, lid=.12); s.add(fn, "head", k * .8, "head", H.d(-1)); finish_eyes(s)
    s.add(leaf(H(.004, .020, .028), (.118, 1.062, .408), (.55, -.35, .55), .0385, .0100, cup=-.40, curve=-.05, wmid=.50, base_w=.40), "earL", .009, "ear", (.6, .8, -.2), soft=.006)
    s.sub(ell(H(.2145, .0015, .0085), (.0032, .0034, .0060), H.d(1, .1, .6)), .002); s.disp(groove([H(.2145, -.016, .002), H(.203, -.0225, .012), H(.180, -.0245, .0215), H(.150, -.0230, .0255), H(.128, -.0170, .0310)], .0026, .0034)); s.disp(groove([H(.219, -.004), H(.216, -.016)], .0016, .002))
    floor(s, .0025); s.detail = lambda P: np.clip(ss(.44, .49, P[:, 2]) * ss(.7, .8, P[:, 1]) + .8 * ss(.94, .98, P[:, 1]) + .7 * ss(.07, .03, P[:, 1]) + .45 * ss(.36, .26, P[:, 1]), 0, 1)
    s.grid = (axis(-.010, .150, .0070, [(-.010, .072, .0036)]), axis(-.02, 1.085, .0078, [(-.02, .05, .0036), (.83, 1.02, .0040)]), axis(-.415, .680, .0080, [(.44, .675, .0038), (.17, .235, .0042), (-.325, -.255, .0042)])); return [s]
def chart(q, reg):
    out = []; fr = unit((.5, 0, .85))
    for r, n, p in zip(reg, q.n, q.p):
        if r in ("fleg", "hleg", "hoof"): out.append(hoof_chart(r, n, p))
        elif r in ("body", "neck", "tail"): out.append("body")
        elif r in ("head", "nose"): out.append("headu" if n @ H.u < -.6 and (p - H.o) @ H.f < .19 else "head")
        elif r == "ear": out.append("eari" if n @ fr > .05 else "earo")
        else: out.append(r)
    return out
def ear_in(v): return v.r("ear") * ss(.0, .5, v.n @ unit((.5, 0, .85)))
def spots(P):
    """Rows of white spots along the back of the fawn."""
    y, z, x = P[:, 1], P[:, 2], np.abs(P[:, 0]); g = np.zeros(len(P), F)
    for r, (yy, n) in enumerate(((.690, 12), (.655, 11), (.612, 10), (.565, 9))):
        for i in range(n): zz = -.31 + (i + .5 * (r % 2)) * .052 + .008 * math.sin(i * 5 + r); g = np.maximum(g, ss(.0115, .0072, np.hypot(y - yy - .010 * math.sin(i * 2.1 + r) - .02 * ss(.1, -.1, z), z - zz) * (1 + .15 * math.sin(i * 3 + r))))
    return g * ss(-.33, -.30, z) * ss(.29, .24, z)
def paint(px):
    hd = px.r("head", "nose"); lg = px.r("fleg", "hleg"); short = np.clip(hd + lg, 0, 1); h, s, tip = fur(px, .0042, .030, .00095, .034, .009, .0115, .0009, 5, .85 * (1 - .7 * short)); ax = np.stack([px.x, px.y, px.z], 1); nose = ss(.35, .75, px.r("nose")); hoof = leg_marks(px); d = np.linalg.norm(ax - V(*H(.072, .0100, .0378)), axis=1) / .0152; lid = ss(1.17, 1.08, d); inn = ear_in(px) * .55; pore = skin.cells3(px.p, 380, 2)[0]
    f = np.clip(np.maximum.reduce([nose, hoof, lid, inn]), 0, 1); f2 = np.clip(nose + hoof + lid, 0, 1); hole = ss(1.5, .8, np.linalg.norm(ax - V(*H(.216, .0015, .0095)), axis=1) / .005); return dict(h=h * (1 - f2) + nose * pore * .0004, s=s * (1 - f2) + f2 * (.80 + .15 * pore * nose + .06 * np.sin(px.y * 1000) * hoof) - .4 * hole * nose, feat=f, pat=spots(px.p) * (1 - short))
def feat(v):
    """1 nose, 2 hoof, 3 inside of the ear, 4 lids"""
    r = v.Rg.argmax(1); n = {k: i for i, k in enumerate(REGS)}; return np.select([near_eye(v, H(.072, .0100, .0378), .0152), r == n["hoof"], r == n["ear"], v.p[:, 1] < .1], [4, 2, 3, 2], 1)
_g = [.06, .32, .5, .75, .6]
VARIANTS = {
    "sommer": dict(lid="#7A5238", c=["#8A5E40", "#E9D6BA", "#F4EEE2", "#6A3A1E", "#F2EADC"], f=["#20130C", "#1A1615", "#231E1B", "#D9B8A0", "#2E211B"], rag=.5, soft=.20, gloss=_g),
    "winter": dict(lid="#6B5A4C", c=["#7D6B5A", "#CDBFAC", "#F2EDE3", "#4A3D33", "#F2EADC"], f=["#20130C", "#1A1615", "#231E1B", "#CDB3A2", "#2A211C"], rag=.55, soft=.20, gloss=_g),
    "kitz": dict(lid="#80593C", c=["#906848", "#EAD9C0", "#F4EEE2", "#6A3F22", "#F6EFE2"], f=["#20130C", "#1E1918", "#2A231F", "#DDBCA6", "#33251E"], rag=.45, soft=.20, gloss=_g),
}
SHAPES = {"kitz": KITZ}
LOOK = ["side", "front", "back", "q", "head", "headq", "q@winter", "q@kitz", "clay_side", "foot", "headf", "lod2"]
def coat(var, v):
    P = v.p; ax = np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1); x, y, z = ax.T; q = ax - H.o; t, u = q @ H.f, q @ H.u; hd = v.r("head", "nose"); ear = v.r("ear"); lg = v.r("fleg", "hleg", "hoof")
    belly = np.maximum.reduce([ss(.44, .37, y) * (1 - lg) * ss(.09, .05, x), .55 * lg * ss(.03, -.02, v.n[:, 0] * np.sign(P[:, 0] + 1e-6)), hd * ss(-.020, -.038, u) * ss(.17, .10, t), .55 * ear_in(v)]); rump = ss(1.12, .92, np.linalg.norm((ax - V(0, .600, -.375)) / V(.075, .090, .060), axis=1)) * (1 - lg)
    chin = hd * np.maximum(ss(-.018, -.026, u) * ss(.145, .165, t), 0 * y); dark = np.clip(.45 * ss(.68, .72, y) * (1 - hd) * (1 - ear) + .75 * hd * ss(.165, .188, t) * ss(-.018, -.010, u) + .30 * hd * ss(.02, .04, u) * ss(.12, .06, t) + .35 * lg * ss(.2, .06, y) + .5 * ear * ss(1.02, 1.055, y), 0, 1)
    return np.stack([np.clip(belly, 0, 1), np.maximum(rump, chin), dark, (var == "kitz") * np.ones(len(y))], 1)
def locks():
    return [dict(pts=[(.030, .655 - i * .055, -.368 + i * .004), (.034, .632 - i * .055, -.385 + i * .006), (.036, .600 - i * .055, -.384 + i * .010)], w=(.05, .058, .045), side=(.95, 0, .3), card="rump", n=(.25, .1, -.95)) for i in (0, 1)]
