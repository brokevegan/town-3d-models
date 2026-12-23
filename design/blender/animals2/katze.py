# The cat („die Katze“): lean, loose shoulders, a long tail, a short wide face with a small nose, whisker pads and upright ears.
# Shoulder 0.27 m.
from rig import *
SCALE = .27; SIZE = (512, 680)
H = Local((0, .312, .188), (0, -.10, .995))
J = dict(hips=(0, .215, -.105), spine=(0, .225, -.045), chest=(0, .205, .055), neck1=(0, .215, .125), neck2=(0, .252, .168), head=(0, .290, .198), jaw=H(.045, -.022), ear=H(.030, .028, .025), tail1=(0, .242, -.158), tail2=(0, .212, -.255), tail3=(0, .200, -.335),
         f1=(.038, .182, .142), f2=(.043, .140, .092), f3=(.038, .056, .112), f4=(.037, .016, .121), h1=(.034, .205, -.115), h2=(.046, .138, -.062), h3=(.039, .076, -.160), h4=(.038, .016, -.138))
BONES = quad_bones(J); MIRROR = mirror_of(BONES); MARKS = dict(nose=H(.100, -.005), belly=(0, .13, 0), top=(0, .395, .215))
REGS = ["body", "neck", "head", "nose", "ear", "tail", "fleg", "hleg", "paw"]
HEAD = (H(.045, .012), .22); FOOT = ((.04, .05, .11), .18)
EYE = dict(pupil=(.62, .74), iris=.96, light=(.26, .34)); CARDS = dict(whisk=(96, 224, "whisker"))
GAIN = {"head": 1.5, "headu": 1.2, "earo": 1.0, "eari": 1.2, "body": .95, "tail": .9}
for k_ in "fh": GAIN[k_ + "sole"] = .5; GAIN[k_ + "legi"] = .8
TAIL = [(0, .244, -.150), (0, .226, -.205), (0, .206, -.265), (0, .198, -.325), (0, .212, -.385), (0, .246, -.430)]
def solids():
    s = Solid("body"); s.tris = (8800, 2600, 310); b = torso(J, (-.055, .03), .04)
    s.add(loft([(-.170, .240, .208, .020), (-.148, .260, .194, .036), (-.105, .271, .168, .048), (-.040, .263, .136, .0515), (.025, .258, .120, .055), (.075, .262, .116, .054), (.120, .262, .124, .047), (.155, .248, .142, .037), (.176, .228, .165, .024)], ends=(.02, .02)), b, .014, "body", (0, -.15, -1), soft=.014)
    s.add(cap((.024, .246, .105), (.040, .184, .140), .0165, .0230, ((1, 0, 0), .62)), "chest", .018, "body", (0, -.8, -.5))
    s.add(tube([(0, .205, .130), (0, .245, .166), (0, .290, .200)], [.049, .0415, .0385], flat=((1, 0, 0), .92)), along((0, .77, .64), [("chest", -9), ("neck1", .248), ("neck2", .300), ("head", .343)], .015), .022, "neck", (0, -.75, -.6), soft=.010)
    s.add(cap(J["f1"], J["f2"], .025, .0185, ((1, 0, 0), .8)), "f1L", .016, "fleg", (0, -1, -.3)); s.add(cap((.043, .145, .089), (.039, .064, .109), .0170, .0112), "f2L", .010, "fleg", (0, -1, 0)); s.add(ell((.0385, .057, .111), (.0118, .0135, .0122)), "f3L", .007, "fleg", (0, -1, 0)); s.add(cap((.038, .054, .112), (.037, .020, .120), .0106, .0112), "f3L", .006, "fleg", (0, -1, .1))
    s.add(ell((.0375, .0135, .1285), (.0148, .0130, .0205)), "f4L", .007, "paw", (0, -.3, 1)); toes(s, (.0378, 0, .1430), (.05, 0, 1), "f4L", 4, .0073, (.0054, .0083, .0095), .002, arc=.0021)
    s.add(cap((.034, .206, -.112), (.045, .146, -.066), .046, .0275, ((1, 0, 0), .60)), "h1L", .022, "hleg", (0, -1, -.35)); s.add(tube([(.026, .230, -.142), (.036, .188, -.142), (.044, .145, -.128), (.040, .106, -.146)], [.0190, .0215, .0165, .0095], flat=((1, 0, 0), .78)), "h1L", .016, "hleg", (0, -1, -.15)); # the thigh covers the rump and runs to the hock in one line
    s.add(cap(J["h2"], (.040, .086, -.152), .0225, .0112, ((1, 0, 0), .85)), "h2L", .014, "hleg", (0, -1, -.5)); s.add(cap((.040, .125, -.125), (.039, .084, -.169), .0088, .0058), "h2L", .009, "hleg", (0, -1, -.4))
    s.add(ell((.039, .079, -.162), (.0092, .0112, .0110)), "h3L", .006, "hleg", (0, -1, 0)); s.add(cap((.039, .075, -.160), (.038, .020, -.140), .0095, .0105), "h3L", .006, "hleg", (0, -1, .1)); s.add(ell((.0385, .0130, -.1300), (.0142, .0125, .0205)), "h4L", .007, "paw", (0, -.3, 1)); toes(s, (.0388, 0, -.1155), (.05, 0, 1), "h4L", 4, .0071, (.0053, .0081, .0093), .002, arc=.0021)
    s.add(tube(TAIL, [.0165, .0145, .0135, .0135, .0132, .0105]), along((0, -.15, -1), [("tail1", -9), ("tail2", .215), ("tail3", .305)], .02), .014, "tail", (0, -.1, -1))
    s.add(loft([(-.010, .014, -.024, .022), (.010, .034, -.036, .0400), (.032, .0390, -.038, .0465, -.05), (.052, .0335, -.036, .0445, -.1), (.068, .0200, -.032, .0320, -.15), (.080, .0075, -.028, .0220, -.1), (.090, .0025, -.022, .0160)], o=H.o, fwd=H.f, ends=(.018, .009)), "head", .014, "head", H.d(-1, -.1), soft=.008)
    s.add(ell(H(.044, -.015, .030), (.0185, .0205, .023), H.f), "head", .010, "head", H.d(-1, -.4)); s.add(ell(H(.0838, -.0135, .0082), (.0108, .0092, .0122), H.f), "head", .0070, "head", H.d(-1, -.2)); s.add(ell(H(.0800, -.0265, 0), (.0110, .0065, .0110), H.f), "jaw", .005, "head", H.d(-1), soft=.003)
    s.add(cap(H(.060, .012), H(.0930, -.0030), .0100, .0052, (H.l, 1.1)), "head", .008, "head", H.d(-1, .5)); s.add(ell(H(.0965, -.0045, 0), (.0062, .0042, .0036), H.f), "head", .0018, "nose", soft=.0012)
    fn, k = eye(s, H(.0615, .0058, .0207), .0116, H.d(.88, .08, .46), H.d(-.05, 1), slit=(1.12, .85), tilt=.02, lid=.13, k=.4); s.add(fn, "head", k, "head", H.d(-1)); finish_eyes(s)
    s.add(leaf(H(.026, .016, .022), H(.017, .073, .0375), H.d(-.42, 0, 1), .0212, .0066, cup=-.45, curve=.0, wmid=.16, base_w=.98, point=1.5), "earL", .006, "ear", H.d(-.1, 1, .2), soft=.004)
    s.disp(groove([H(.0985, -.0080), H(.0965, -.0170)], .0011, .0020)); s.disp(groove([H(.0960, -.0172, .0004), H(.0945, -.0205, .0040), H(.0905, -.0212, .0085), H(.0855, -.0190, .0122)], .0010, .0014)); s.disp(groove([H(.1015, -.0050, .0018), H(.0985, -.0035, .0055)], .0009, .0015))
    floor(s, .0018); s.detail = lambda P: np.clip(ss(.175, .198, P[:, 2]) * ss(.24, .265, P[:, 1]) + .6 * ss(.045, .02, P[:, 1]) + .15 * ss(.14, .09, P[:, 1]) + ss(.045, .020, np.linalg.norm(P - V(*TAIL[-1]), axis=1)), 0, 1)
    s.grid = (axis(-.006, .086, .0034, [(-.006, .046, .0018)]), axis(-.008, .415, .0036, [(-.008, .024, .0018), (.278, .345, .0017)]), axis(-.452, .305, .0038, [(.225, .302, .0017), (.125, .160, .0022), (-.135, -.10, .0022)])); return [s]
def chart(q, reg):
    out = []; fr = H.d(.9, 0, .44)
    for r, n, p in zip(reg, q.n, q.p):
        if r in ("body", "neck"): out.append("body")
        elif r in ("head", "nose"): out.append("headu" if n @ H.u < -.6 and (p - H.o) @ H.f < .085 else "head")
        elif r == "ear": out.append("eari" if n @ np.array(fr) > .05 else "earo")
        elif r in ("fleg", "hleg", "paw"): f = "f" if p[2] > 0 else "h"; out.append(f + ("sole" if n[1] < -.75 and p[1] < .010 else "lego" if n[0] > 0 else "legi"))
        else: out.append(r)
    return out
def ear_in(v): return v.r("ear") * ss(.05, .5, v.n @ unit(H.d(.9, 0, .44)))
def stripes(px):
    """Tabby marks: bands down the flanks, rings on legs and tail, the M on the forehead, lines on the cheeks."""
    x, y, z = px.x, px.y, px.z; w = (skin.fbm3(px.p, 28, 5, 3) - .5); q = np.stack([x, y, z], 1) - H.o; t, u = q @ H.f, q @ H.u; b = px.r("body", "neck"); band = np.sin((z + .10 * (y - .2) * np.sign(z + .02) + w * .030) * 2 * math.pi / .030); body = ss(.10, .55, band + 1.6 * w) * ss(.135, .175, y) * b
    back = ss(.0065, .0035, np.abs(x) + .004 * w) * ss(.245, .255, y) * b + ss(.0035, .001, np.abs(x - .013)) * ss(.248, .256, y) * b * .7; lg = px.r("fleg", "hleg"); leg = ss(.15, .6, np.sin((y + w * .012) * 2 * math.pi / .025)) * lg * ss(.022, .045, y) * ss(-.5, .1, px.n[:, 0]); tl = px.r("tail"); s_ = -z - .150 + .8 * np.maximum(y - .2, 0) * ss(-.33, -.36, z); tail = np.maximum(ss(.0, .5, np.sin(s_ * 2 * math.pi / .034)), ss(.245, .275, s_)) * tl
    hd = px.r("head"); m = ss(.0028, .0014, np.abs(x - .0055 - .10 * np.maximum(t - .055, 0) - .006 * np.abs(np.sin(t * 90)))) * ss(.068, .060, t) * ss(.010, .020, u) + ss(.0030, .0012, np.abs(x - .0165 - .08 * (.06 - t))) * ss(.058, .050, t) * ss(.018, .026, u); ch = ss(.0024, .0010, np.abs(u + .002 + (t - .055) * .55)) * ss(.052, .045, t) * ss(.026, .032, x) + ss(.0024, .0010, np.abs(u + .015 + (t - .055) * .35)) * ss(.052, .045, t) * ss(.026, .032, x)
    return np.clip(np.maximum.reduce([body, back, leg, tail, (m + ch) * hd]), 0, 1)
def seg(P, pts): return seg_dist(np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1), pts)[0]
def paint(px):
    hd = px.r("head", "nose"); sh = np.clip(hd + px.r("paw") + px.r("ear"), 0, 1); ln = .015 - .005 * sh + .006 * px.r("tail"); h, s, tip = fur(px, .0018, .012, .00040, ln, ln * .27, ln * .34, .00042, 7, np.clip(1 - .75 * sh, 0, 1)); ax = np.stack([px.x, px.y, px.z], 1); nose = ss(.35, .75, px.r("nose")); d = np.linalg.norm(ax - V(*H(.0615, .0058, .0207)), axis=1) / .0116; lid = ss(1.17, 1.08, d); inn = ear_in(px) * .85 * ss(.0205, .013, seg(px.p, [H(.026, .016, .022), H(.018, .066, .035)]))
    lip = np.exp(-(seg(px.p, [H(.0985, -.0080), H(.0965, -.0170)]) / .0009) ** 2) * hd + np.exp(-(seg(px.p, [H(.0960, -.0172, .0004), H(.0945, -.0205, .0040), H(.0905, -.0212, .0085), H(.0855, -.0190, .0122)]) / .0007) ** 2) * hd; q = ax - H.o; t, u = q @ H.f, q @ H.u; dots = ss(.42, .30, skin.cells3(px.p, 260, 4)[0]) * hd * ss(.082, .087, t) * ss(-.006, -.010, u) * ss(-.024, -.019, u) * ss(.006, .010, px.x)
    pads = ss(-.55, -.85, px.n[:, 1]) * px.r("paw") * ss(.008, .004, px.y); f = np.clip(np.maximum.reduce([nose, lid, inn, lip * .7, dots * .45, pads]), 0, 1); f2 = np.clip(nose + lid + pads, 0, 1); return dict(h=h * (1 - f2), s=s * (1 - f2) + f2 * .86, feat=f, pat=stripes(px))
def feat(v):
    """1 nose and pads, 2 lids and lips, 3 inside of the ear"""
    r = v.Rg.argmax(1); n = {k: i for i, k in enumerate(REGS)}; q = np.stack([np.abs(v.p[:, 0]), v.p[:, 1], v.p[:, 2]], 1) - H.o; t, u = q @ H.f, q @ H.u; return np.select([r == n["ear"], (t > .088) & (u > -.0095) & (r != n["paw"]), v.p[:, 1] < .03], [3, 1, 1], 2)
_g = [.06, .45, .5, .7]
VARIANTS = {
    "rot": dict(lid="#A56C3E", c=["#B87B49", "#F3EADB", "#F3EADB", "#DDB586", "#83492A"], f=["#A98A2A", "#C98A7E", "#4A2A1C", "#DDAA98"], rag=.30, soft=.24, gloss=_g),
    "grau": dict(lid="#7E766B", c=["#8F877B", "#F1EDE6", "#F1EDE6", "#B9AF9F", "#2F2A28"], f=["#8C9444", "#B9766C", "#231C1A", "#C99C90"], rag=.30, soft=.24, gloss=_g),
    "schwarz": dict(lid="#2A2628", c=["#201D1F", "#F1EEE8", "#F1EEE8", "#2E2A2B", "#161415"], f=["#B79B22", "#5A4444", "#141112", "#6B5552"], rag=.30, soft=.20, gloss=_g),
    "dreifarbig": dict(lid="#7A4E30", c=["#F2ECE1", "#B87443", "#2B2423", "#E9DCC8", "#7E431D"], f=["#90964C", "#D08F86", "#2E2220", "#DCAA9C"], rag=.35, soft=.14, gloss=_g),
}
LOOK = ["side", "front", "back", "q", "head", "headf", "headq", "q@grau", "q@schwarz", "q@dreifarbig", "foot", "lod2"]
def coat(var, v):
    P = v.p; ax = np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1); x, y, z = ax.T; q = ax - H.o; t, u = q @ H.f, q @ H.u; hd = v.r("head", "nose"); ear = v.r("ear"); lg = v.r("fleg", "hleg", "paw"); tl = v.r("tail")
    pd = np.sqrt(((t - .086) / .020) ** 2 + ((u + .0165) / .0145) ** 2 + ((x - .007) / .0165) ** 2); muzzle = hd * ss(1.35, .55, pd); bib = ss(.235, .205, y) * ss(.135, .160, z) * (1 - lg) * ss(.045, .030, x); belly = ss(.150, .132, y) * (1 - lg)
    if var == "rot": return np.stack([np.maximum.reduce([.95 * muzzle, bib * .9]), 0 * y, np.clip(.7 * belly + .45 * lg * ss(.06, .02, y) + .6 * ear * 0 + .45 * hd * ss(2.3, .9, pd), 0, 1), np.clip(1 - muzzle, 0, 1) * .85], 1)
    if var == "grau": sock = half(y - .034, .008) * lg; w = np.maximum.reduce([muzzle, bib, .8 * belly, sock]); return np.stack([w, 0 * y, .35 * ss(.2, .15, y), np.clip(1 - 2 * w, 0, 1) * .85], 1)
    if var == "schwarz": sock = half(y - .022, .006) * lg; blaze = hd * np.maximum(muzzle, half(x - .003 - .10 * np.maximum(t - .06, 0), .003) * ss(.055, .07, t)); return np.stack([np.maximum.reduce([blaze, bib, sock, .9 * ss(.135, .125, y) * (1 - lg)]), 0 * y, .3 * ss(.24, .2, y), 0 * y], 1)
    a = skin.fbm3(P, 9, 31, 2); b = skin.fbm3(P, 8, 47, 2); up = ss(.145, .19, y); L = P[:, 0] > 0; o = half(.46 - a, .05) * up; k = half(.53 - b, .05) * up; o = np.maximum(o * (1 - hd) * (1 - ear), (hd * ss(-.002, .008, u) * ss(.078, .066, t) + ear) * L * half(.003 - x, .003)); k = np.maximum(k * (1 - hd) * (1 - ear), (hd * ss(-.002, .008, u) * ss(.078, .066, t) + ear) * (~L) * half(.003 - x, .003)); k = np.maximum(k, tl * ss(-.24, -.27, z)); return np.stack([o, k, .3 * belly, np.clip(o - k, 0, 1) * .8], 1)
def locks():
    return [dict(pts=[H(.0850, -.0125, .0140), H(.0830, -.0110, .0360), H(.0720, -.0150, .0600)], w=(.0090, .020, .034), side=H.d(.25, 1), card="whisk", n=(0, .6, .8), **{"from": H(.09, -.02, .008)})]
