# The budgerigar („der Wellensittich“): sits upright on a perch, y = 0 is the top of the perch; the long tail hangs below it.
# 0.18 m from head to tail tip.
from rig import *
SCALE = .13; SIZE = (256, 680); RIG = "bird"; PERCH = True
H = Local((0, .128, .024), (0, -.08, 1)); A = Local((0, .055, -.006), (0, .88, .475), (0, .475, -.88)) # A: the body's axis from tail to neck, "up" is the back
J = dict(hips=(0, .045, -.010), chest=(0, .075, .004), neck1=(0, .100, .012), neck2=(0, .110, .016), neck3=(0, .118, .019), head=(0, .124, .021), jaw=H(.016, -.006), tail1=(0, .014, -.034),
         wing1=(.021, .098, .002), wing2=(.021, .050, -.022), h1=(.012, .040, -.003), h2=(.0150, .026, .010), h3=(.0140, .0135, -.0015), h4=(.0135, .0035, .0010))
BONES = bird_bones(J); MIRROR = mirror_of(BONES); MARKS = dict(nose=H(.0245, -.010), belly=(0, .05, .02), top=(0, .150, .024))
REGS = ["body", "neck", "head", "beak", "cere", "tail", "wing", "leg", "foot"]
HEAD = (H(.002, 0), .075); FOOT = ((.012, .012, .002), .06)
EYE = dict(pupil=(.66, .66), iris=.86, white=.55, light=(.22, .34)); CARDS = dict(tail=(96, 160, "feather"))
GAIN = {"head": 1.35, "beak": 1.3, "cere": 1.3, "wingo": 1.1, "wingi": .25, "foot": .8, "body": .9, "tail": .8}
def solids():
    s = Solid("body"); s.tris = (3000, 900, 210); b = along(A.f, [("hips", -9), ("chest", .062), ("neck1", .098), ("neck2", .110), ("neck3", .1165), ("head", .1235)], .008)
    s.add(loft([(-.052, .006, -.008, .008), (-.036, .013, -.017, .0155), (-.012, .019, -.0245, .0222), (.016, .021, -.0270, .0248), (.044, .0195, -.0240, .0230), (.066, .0180, -.0190, .0195), (.080, .0150, -.0150, .0165)], o=A.o, fwd=A.f, up=A.u, ends=(.008, .008)), b, .005, "body", A.d(-1), soft=.004)
    s.add(loft([(-.019, .007, -.014, .0125), (-.007, .0185, -.0185, .0185), (.005, .0195, -.0185, .0192), (.014, .0135, -.0155, .0155), (.0195, .0050, -.0110, .0098)], o=H.o, fwd=H.f, ends=(.009, .004)), "head", .010, "head", H.d(-1, -.35), soft=.0025)
    s.add(loft([(-.004, .0075, -.0040, .0058), (.003, .0068, -.0040, .0052), (.0095, .0042, -.0036, .0034), (.0135, .0008, -.0026, .0012)], o=H(.0195, .0010), fwd=H.d(.42, -.90), up=H.d(.90, .42), ends=(.002, .001)), "head", .0010, "beak", H.d(.4, -1), soft=.0006)
    s.add(ell(H(.0165, -.0095), (.0044, .0034, .0040), H.f), "jaw", .0012, "beak", H.d(1), soft=.0006); s.add(ell(H(.0200, .0058, .0024), (.0036, .0026, .0022), H.f), "head", .0011, "cere", soft=.0006); s.sub(ell(H(.0222, .0062, .0026), (.0008, .0008, .0014), H.f), .0005)
    fn, k = eye(s, H(.0070, .0040, .0164), .0040, H.d(.30, .05, .95), H.d(0, 1), slit=(1.12, .96), lid=.13, k=.45); s.add(fn, "head", k, "head", H.d(-1)); finish_eyes(s)
    s.add(tube([(0, .020, -.028), (0, -.018, -.050), (0, -.055, -.069), (0, -.086, -.084)], [.0118, .0092, .0066, .0024], flat=((0, .5, -.86), .55)), "tail1", .008, "tail", (0, -.88, -.475), soft=.004)
    s.add(ell((.0130, .034, .003), (.0092, .013, .011)), "h1L", .006, "leg", (0, -1, 0)); s.add(cap((.0148, .027, .0085), (.0140, .0150, .0000), .0062, .0034), "h2L", .003, "leg", (0, -1, -.3), soft=.0015); s.add(cap((.0140, .0135, -.0012), (.0135, .0045, .0008), .0027, .0026), "h3L", .0015, "foot", (0, -1, 0), soft=.001)
    for dx, z1, z2, y2 in ((-.0036, .0105, .0135, -.0050), (.0042, .0110, .0138, -.0045), (-.0030, -.0100, -.0130, -.0055), (.0044, -.0095, -.0126, -.0055)): s.add(cap((.0135, .0036, .001 * np.sign(z1)), (.0135 + dx, .0016, z1 * .72), .0025, .0021), "h4L", .0012, "foot", (0, 0, np.sign(z1)), soft=.001); s.add(cap((.0135 + dx, .0016, z1 * .72), (.0135 + dx * 1.1, y2, z2 * .92), .0021, .0008), "h4L", .0008, "foot", (0, -1, 0), soft=.001)
    s.detail = lambda P: np.clip(ss(.108, .116, P[:, 1]) + .4 * ss(.02, .012, P[:, 1]) * ss(-.02, -.012, P[:, 2]), 0, 1); s.grid = (axis(-.0025, .032, .0015, [(-.0025, .012, .0007), (.012, .024, .0010)]), axis(-.092, .156, .0017, [(-.008, .010, .0007), (.112, .140, .0008)]), axis(-.092, .056, .0017, [(-.016, .016, .0009), (.028, .054, .0007)]))
    w = Solid("wing"); w.tris = (900, 240, 60); wing(w, (.0205, .104, .008), (.0030, -.012, -.0535), .0210, .0060, -.105, -.50, ("wing1L", "wing2L"), .045, k=.0015, side=(-.20, .475, -.88)); w.ops[-1]["w"] = along(A.d(-1), [("wing1L", -9), ("wing2L", -.040)], .010) if False else w.ops[-1]["w"]; w.detail = None; w.grid = (axis(-.004, .036, .0014), axis(-.022, .114, .0017), axis(-.062, .026, .0015)); w.half = False; return [s, w]
def chart(q, reg):
    out = []
    for r, n, p in zip(reg, q.n, q.p):
        if r == "wing": out.append("wingo" if n @ np.array([1, 0, -.7]) > 0 else "wingi")
        elif r in ("body", "neck", "leg"): out.append("body" if p[1] > .03 or r != "leg" else "leg")
        elif r == "tail": out.append("tail" if n[2] < .1 else "tailu")
        elif r == "foot": out.append("foot" + ("a" if n[1] > 0 else "b"))
        else: out.append(r)
    return out
def paint(px):
    w = px.r("wing"); hd = np.clip(px.r("head"), 0, 1); tl = px.r("tail"); ax = np.stack([px.x, px.y, px.z], 1); q = ax - A.o; ta = q @ A.f; t = np.clip((.055 - ta) / .125, 0, 1); L = .0085 + .003 * w + .013 * w * ss(.35, .7, t) + .022 * tl - .002 * hd; W_ = L * (.80 - .38 * w * ss(.4, .7, t) - .5 * tl); h, s, a, b, r, edge = feathers(px, L, W_, seed=5, amp=.00028, barb=.5)
    st = skin.strands(px.p, px.flow, .0011, .006, 3); h = h * (1 - .7 * hd) + st * .00008; s = mix(s, .78 + .22 * st, .6 * hd); e = ax - H.o; te, u = e @ H.f, e @ H.u; bk = ss(.4, .6, px.r("beak")); ce = ss(.4, .6, px.r("cere")); ft = ss(.4, .6, px.r("foot")); d = np.linalg.norm(ax - V(*H(.0070, .0040, .0164)), axis=1) / .0040; lid = ss(1.24, 1.12, d)
    cheek = ss(1.15, .85, np.hypot((te - .0035) / .0042, (u + .0100) / .0036)) * hd; f = np.clip(np.maximum.reduce([bk, ce, ft, lid, cheek]), 0, 1); spot = ss(1.1, .8, np.hypot((px.x - .0070) / .0024, (px.y - .1045) / .0024)) * ss(.0, .01, px.z)
    wave = ss(-.05, .45, np.sin((te * .82 - u * .55 + .012) * 2 * math.pi / .0038 + .8 * np.sin(px.x * 500))) * ss(.0065, .0005, te + .30 * np.maximum(-u, 0)) * np.clip(hd + px.r("neck") + ss(.028, .045, ta) * ss(-.002, .006, q @ A.u), 0, 1) # fine waves on the back of the head and the nape
    lace = np.where(t < .42, ss(.30, .50, a) * ss(.90, .74, a) * ss(1.0, .8, np.abs(b)), ss(.0, .25, .75 - np.abs(b)) * .85) * w; pat = np.maximum.reduce([wave * (1 - w), lace, spot, tl * ss(.75, .4, np.abs(b)) * .9]); return dict(h=h * (1 - f), s=s * (1 - f) + bk * .92 + ce * .95 + lid * .8 + cheek * .92 + ft * (.7 + .3 * skin.cells3(px.p, 900, 3)[0]), feat=f, pat=pat)
def feat(v):
    """1 beak, 2 cere, 3 feet and lids, 4 cheek spot"""
    r = v.Rg.argmax(1); n = {k: i for i, k in enumerate(REGS)}; e = np.stack([np.abs(v.p[:, 0]), v.p[:, 1], v.p[:, 2]], 1) - H.o; return np.select([r == n["beak"], r == n["cere"], (r == n["head"]) & (e @ H.u < -.0035)], [1, 2, 4], 3)
_c = dict(rag=.2, soft=.10, rough=.72, fuzz=.35, gloss=[.06, .35, .4, .6, .7])
VARIANTS = {
    "gruen": dict(c=["#6FA83C", "#EBCF4E", "#4E8F4A", "#3F7A34", "#25241F"], f=["#16110E", "#C9B26A", "#4A6FB5", "#A58D86", "#5A56A8"], **_c),
    "blau": dict(c=["#6FA6CF", "#F0EEE6", "#4F86BC", "#3F6FA8", "#262628"], f=["#16110E", "#C2B48A", "#4468AE", "#A08C8A", "#4F4AA0"], **_c),
    "gelb": dict(c=["#EBCB4A", "#F2DF86", "#E2B834", "#CFA32E", "#B99A5A"], f=["#3A1614", "#D9B060", "#B58A6A", "#C99A8E", "#E8E2D6"], **_c),
}
LOOK = ["side", "front", "back", "q", "head", "headf", "headq", "bq", "q@blau", "q@gelb", "clay_side", "lod2"]
def coat(var, v):
    P = v.p; ax = np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1); hd = v.r("head", "neck", "beak", "cere"); w = v.r("wing"); tl = v.r("tail"); q = ax - A.o; ta = q @ A.f; mask = half(.1065 - P[:, 1] - .10 * np.maximum(P[:, 2], 0), .008) * (1 - w); t = np.clip((.055 - ta) / .125, 0, 1)
    return np.stack([np.maximum(mask, w * .62 * ss(.75, .4, t)), .7 * tl, .25 * w * ss(.4, .8, t) + .15 * ss(.02, -.02, ta) * (1 - tl) * (1 - w), np.clip(1.0 - .25 * tl, 0, 1)], 1)
def locks():
    return [dict(pts=[(.002 + i * .003, -.030 + i * .014, -.0585 + i * .006), (.0035 + i * .0035, -.066 + i * .016, -.0765 + i * .007), (.003 + i * .003, -.100 + i * .020, -.0925 + i * .008)], w=(.009, .010, .0065), side=(1, 0, 0), card="tail", bone="tail1", n=(.15, .45, -.88), lod=1 if i == 0 else 0, **{"from": (.003, -.03, -.058)}) for i in (0, 1)]
