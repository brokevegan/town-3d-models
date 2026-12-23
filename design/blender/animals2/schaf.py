# The sheep („das Schaf“) and, with the same mesh and other proportions, its lamb („das Lamm“): thick curled wool in locks,
# a smooth face with a gentle Roman nose, ears held out to the sides, slim legs with cloven hooves. Withers 0.76 m in the wool.
from rig import *
SCALE = .76; SIZE = (512, 680); IRON = 10
H = Local((0, .885, .515), (0, -.50, .866))
J = dict(hips=(0, .58, -.25), spine=(0, .60, -.09), chest=(0, .57, .12), neck1=(0, .62, .33), neck2=(0, .73, .44), head=(0, .825, .535), jaw=H(.05, -.045), ear=H(.02, .012, .050), tail1=(0, .63, -.42), tail2=(0, .53, -.475), tail3=(0, .45, -.48),
         f1=(.095, .46, .30), f2=(.105, .355, .205), f3=(.090, .200, .232), f4=(.088, .036, .240), h1=(.09, .52, -.27), h2=(.118, .365, -.185), h3=(.095, .245, -.362), h4=(.092, .036, -.330))
BONES = quad_bones(J); MIRROR = mirror_of(BONES); MARKS = dict(nose=H(.272, -.015), belly=(0, .27, 0), top=(0, .95, .52))
REGS = ["wool", "head", "nose", "ear", "tail", "fleg", "hleg", "hoof", "body", "topknot"]
HEAD = (H(.10, .0), .46); FOOT = ((.09, .15, .22), .42)
EYE = dict(pupil=(.78, .56), shape="slot", iris=.94, light=(.20, .36)); CARDS = dict(wisp=(96, 128, "down"))
GAIN = {"head": 1.55, "headu": 1.2, "earo": 1.2, "eari": 1.2, "woolf": .92, "woolh": .92, "neck": .95, "top": .95, "fsole": .4, "hsole": .4, "fhoofi": .8, "hhoofi": .8, "tail": .8}
LAMB = dict(hips=.355, trunk=[.62, .60, .56], neck=.60, head=.80, leg=.72, ear=.86, tail=[.55, 1.0, .55])  # read by animal.js (shapes)

def curls(P):
    """Wool in locks: rounded clumps of about 5 cm with small curls on them."""
    d, r = skin.cells3(P, (17, 19, 17), 3); d2, r2 = skin.cells3(P + .01, (42, 46, 42), 5); return (1 - np.clip(d, 0, 1.1) ** 2) * .022 + (1 - np.clip(d2, 0, 1) ** 2) * .0065, d, d2
def solids():
    s = Solid("body"); s.tris = (9000, 2700, 310); b = torso(J, (-.13, .07), .09)
    s.add(loft([(-.455, .66, .48, .060), (-.415, .715, .385, .125), (-.32, .755, .315, .178), (-.18, .768, .285, .200, -.05), (0, .765, .268, .208, -.1), (.16, .765, .275, .198, -.05), (.29, .752, .315, .162), (.38, .705, .385, .110), (.425, .64, .46, .060)], ends=(.05, .05)), b, .03, "wool", (0, -.4, -1), soft=.03)
    s.add(tube([(0, .585, .31), (0, .700, .43), (0, .805, .505)], [.158, .125, .092], flat=((1, 0, 0), .88)), along((0, .77, .64), [("chest", -9), ("neck1", .69), ("neck2", .845), ("head", .955)], .04), .06, "wool", (0, -.8, -.5), soft=.02)
    hoofed(s, J, dict(f=dict(up=(.062, .046), mid=(.033, .0195), joint=.0215, bone=.0145, hoof=.024), h=dict(up=(.090, .062), mid=(.047, .0205), joint=.0215, bone=.0150, hoof=.0235, flat=.62)))
    for o in s.ops: o["reg"] = "wool" if o["reg"] == "body" else o["reg"]
    s.add(ell((.112, .370, .205), (.034, .055, .05)), "f1L", .03, "wool", (0, -1, 0)); s.add(ell((.115, .400, -.215), (.046, .075, .082)), "h1L", .04, "wool", (0, -1, 0))
    s.add(tube([(0, .640, -.42), (0, .575, -.475), (0, .49, -.485), (0, .425, -.478)], [.050, .042, .036, .018]), along((0, -1, 0), [("tail1", -9), ("tail2", -.56), ("tail3", -.48)], .03), .03, "tail", (0, -1, 0))
    s.disp(lambda P: -wool_at(P, s) * curls(P)[0])
    s.add(loft([(-.015, .030, -.062, .042), (.020, .048, -.088, .058, .1), (.060, .050, -.094, .063, .2), (.100, .046, -.088, .056, .15), (.145, .041, -.074, .044), (.190, .034, -.062, .0385), (.228, .025, -.055, .0385, 0, 2.3), (.262, .008, -.044, .029)], o=H.o, fwd=H.f, ends=(.03, .02)), "head", .014, "head", H.d(-1, -.2), soft=.008)
    s.add(ell(H(.055, -.045, .034), (.026, .042, .050), H.f), "head", .025, "head", H.d(-1, -.4)); s.add(cap(H(.07, -.072), H(.228, -.052), .030, .0195, (H.l, 1.3)), "jaw", .010, "head", H.d(-1), soft=.005)
    s.add(ell(H(.255, -.012), (.026, .017, .013), H.f), "head", .007, "nose", soft=.004)
    fn, k = eye(s, H(.082, .0135, .0525), .0178, H.d(.46, .02, .89), H.d(-.42, .90), slit=(1.12, .86), tilt=-.03, lid=.13, low=.02); s.add(fn, "head", k * .8, "head", H.d(-1)); finish_eyes(s)
    s.add(leaf(H(.012, .010, .046), (.178, .845, .468), (0, 1, .35), .030, .0115, cup=.32, curve=-.08, wmid=.5, base_w=.42), "earL", .010, "ear", (1, -.2, -.1), soft=.005)
    tk = ell(H(-.016, .026), (.062, .030, .062), H.f); s.add(lambda P: tk(P) - curls(P)[0] * .55, "head", .016, "topknot", H.d(.6, -.5), soft=.006)
    s.sub(ell(H(.268, -.004, .0135), (.0036, .0030, .0078), H.d(1, .2, .7)), .002); s.disp(groove([H(.274, -.010), H(.270, -.024)], .0022, .003)); s.disp(groove([H(.267, -.026, .002), H(.252, -.034, .018), H(.222, -.036, .034), H(.185, -.037, .037), H(.160, -.030, .042)], .0032, .0042))
    floor(s, .003); s.detail = lambda P: np.clip(ss(.50, .56, P[:, 2]) * ss(.6, .7, P[:, 1]) + .6 * ss(.07, .04, P[:, 1]) + .45 * ss(.32, .24, P[:, 1]), 0, 1)
    s.grid = (axis(-.012, .245, .0090, [(-.012, .075, .0046)]), axis(-.02, .985, .0092, [(-.02, .05, .0045), (.70, .93, .0048)]), axis(-.565, .775, .0095, [(.54, .775, .0046), (.215, .28, .005), (-.355, -.29, .005)])); return [s]
_W = None
def wool_at(P, s):
    """How woolly the skin is here: 1 on the fleece, 0 on the face and the bare legs."""
    y, z = P[:, 1], P[:, 2]; x = np.abs(P[:, 0]); body = ss(.245, .30, y + .10 * ss(.06, .02, x)); face = ss(.075, .035, np.linalg.norm(np.stack([x, y - H(.10)[1] - .02, z - H(.10)[2]], 1) * [1, .8, .8], axis=1) - .06); return body * (1 - face)
def chart(q, reg):
    out = []
    for r, n, p in zip(reg, q.n, q.p):
        if r in ("fleg", "hleg", "hoof"): out.append(hoof_chart(r, n, p))
        elif r == "topknot": out.append("top")
        elif r in ("wool", "body"): out.append("neck" if p[1] - .62 > (.33 - p[2]) * 1.4 else "woolf" if p[2] > .02 else "woolh")
        elif r in ("head", "nose"): out.append("headu" if n @ H.u < -.6 and (p - H.o) @ H.f < .24 else "head")
        elif r == "ear": out.append("earo" if n[1] > .0 else "eari")
        else: out.append(r)
    return out
def paint(px):
    ax = np.stack([px.x, px.y, px.z], 1); wo = np.clip(px.r("wool", "tail", "topknot", "body"), 0, 1); hf, sf, _ = fur(px, .0042, .024, .0008, .024, .007, .009, .0007, 3, .6 * np.ones(len(px.p), F)); amp, d, d2 = curls(px.p); d3, r3 = skin.cells3(px.p, (95, 105, 95), 8); swirl = np.sin((d2 * 7 + r3 * 2 + d * 3)) * .5 + .5; fine = skin.strands(px.p, px.flow, .0048, .02, 4)
    hw = (1 - np.clip(d3, 0, 1) ** 2) * .0036 + swirl * .0016 + fine * .0008; sw = .74 + .16 * (1 - np.clip(d, 0, 1.1) ** 2) + .16 * (1 - np.clip(d2, 0, 1) ** 2) + .16 * (1 - np.clip(d3, 0, 1) ** 2) - .13 + .08 * (fine - .5) + .05 * (swirl - .5); h, s = mix(hf, hw, wo), mix(sf, sw, wo)
    nose = ss(.35, .75, px.r("nose")); hoof = leg_marks(px); e = np.linalg.norm(ax - V(*H(.082, .0135, .0525)), axis=1) / .0178; lid = ss(1.17, 1.08, e); ein = px.r("ear") * ss(.05, -.45, px.n[:, 1]) * .85; f = np.clip(np.maximum.reduce([nose, hoof, lid, ein]), 0, 1); hole = ss(1.5, .8, np.linalg.norm(ax - V(*H(.272, -.004, .0145)), axis=1) / .006)
    return dict(h=h * (1 - f), s=s * (1 - f) + f * (.86 + .08 * np.sin(px.y * 900) * hoof) - .45 * hole * nose, feat=f)
def feat(v):
    """1 nose and lids, 2 hoof, 3 inside of the ear"""
    r = v.Rg.argmax(1); n = {k: i for i, k in enumerate(REGS)}; return np.select([r == n["hoof"], r == n["ear"], v.p[:, 1] < .1], [2, 3, 2], 1)
_v = dict(rag=.35, soft=.10, rough=.93, fuzz=.7, gloss=[.1, .4, .55, .7])
VARIANTS = {
    "weiss": dict(lid="#DAD0C2", c=["#E6DECB", "#EFE8DC", "#EFE8DC", "#B7A78C", "#B7A78C"], f=["#7A5426", "#C79A8E", "#5B5048", "#DBAA9C"], **_v),
    "schwarzkopf": dict(lid="#3A3230", c=["#E6DECB", "#2A2422", "#2A2422", "#B7A78C", "#B7A78C"], f=["#7A5426", "#1C1818", "#2A2624", "#5A4642"], **_v),
    "fuchs": dict(lid="#7A4426", c=["#DCC7A4", "#8A4F2C", "#8A4F2C", "#A98A62", "#A98A62"], f=["#6A4A1E", "#5A342A", "#4A3C34", "#B9806C"], **_v),
    "lamm": dict(lid="#E2D9CB", c=["#EFE9DC", "#F3ECE0", "#F3ECE0", "#CFC2AB", "#CFC2AB"], f=["#4A3A22", "#D9A398", "#5B5048", "#E6B7AA"], **_v),
}
SHAPES = {"lamm": LAMB}
LOOK = ["side", "front", "back", "q", "head", "headq", "q@schwarzkopf", "q@fuchs", "clay_side", "foot", "lod1", "lod2"]
def coat(var, v):
    y = v.p[:, 1]; bare = np.clip(v.r("head", "nose", "ear", "fleg", "hleg", "hoof"), 0, 1); return np.stack([bare, 0 * y, np.clip(.55 * ss(.45, .27, y) * (1 - bare) + .20 * skin.fbm3(v.p, 9, 2, 2) * (1 - bare), 0, 1), 0 * y], 1)
