# The duck („die Ente“): a mallard as on every town pond. Boat-shaped body carried level, folded wings with a blue bar, a real
# bill, webbed feet. Standing height 0.38 m. Swims with the water line at MARKS["water"].
from rig import *
SCALE = .34; GROUND = .030; SIZE = (640, 680); RIG = "bird"
H = Local((0, .372, .176), (0, -.07, 1))
J = dict(hips=(0, .185, -.05), chest=(0, .185, .05), neck1=(0, .225, .115), neck2=(0, .275, .152), neck3=(0, .322, .163), head=(0, .356, .180), jaw=H(.066, -.011), tail1=(0, .222, -.165),
         wing1=(.066, .225, .085), wing2=(.060, .240, -.065), h1=(.045, .150, -.015), h2=(.056, .118, .032), h3=(.052, .080, -.016), h4=(.052, .042, -.006))
BONES = bird_bones(J); MIRROR = mirror_of(BONES); MARKS = dict(nose=H(.118, -.012), belly=(0, .10, 0), top=(0, .415, .20), water=(0, .150, 0))
REGS = ["body", "neck", "head", "bill", "tail", "wing", "leg", "foot"]
HEAD = (H(.03, -.02), .20); FOOT = ((.05, .04, .0), .16)
EYE = dict(pupil=(.52, .52), iris=.84, light=(.20, .32)); CARDS = dict(tail=(96, 160, "feather"), curl=(256, 96, "feather"), prim=(352, 160, "feather"))
GAIN = {"head": 1.35, "bill": 1.5, "billu": 1.2, "wingo": 1.15, "wingi": .25, "footu": 1.0, "footd": .5, "belly": .75, "tailu": 1.0, "taild": .5}

def solids():
    s = Solid("body"); s.tris = (6200, 1850, 270); b = along((0, 0, 1), [("hips", -9), ("chest", .0)], .05)
    s.add(loft([(-.205, .245, .205, .024), (-.17, .259, .176, .054, .1, 2.4), (-.11, .271, .138, .082, .12, 2.6), (-.04, .276, .113, .095, .10, 2.6), (.03, .271, .102, .097, .05, 2.4), (.09, .254, .106, .085, -.1), (.135, .236, .128, .062), (.165, .212, .158, .036)], ends=(.02, .03)), b, .012, "body", (0, .05, -1), soft=.012)
    s.add(tube([(0, .195, .098), (0, .245, .138), (0, .290, .158), (0, .330, .164), (0, .364, .184)], [.062, .043, .0345, .0330, .034]), along((0, .85, .5), [("chest", -9), ("neck1", .232), ("neck2", .305), ("neck3", .350), ("head", .388)], .018), .035, "neck", (0, -1, -.25), soft=.010)
    s.add(loft([(-.022, .010, -.022, .016), (-.004, .031, -.034, .0285), (.020, .040, -.036, .0335, .05), (.042, .036, -.032, .0315, 0), (.060, .021, -.025, .0235), (.072, .010, -.019, .0155)], o=H.o, fwd=H.f, ends=(.016, .006)), "head", .012, "head", H.d(-1, -.25), soft=.006)
    s.add(ell(H(.030, -.012, .017), (.017, .018, .022), H.f), "head", .010, "head", H.d(-1, -.3))                              # cheeks
    # the bill: deep at the root, a dip, a broad rounded tip with the nail
    s.add(loft([(.056, .012, -.013, .0135), (.072, .0085, -.0125, .0128), (.090, .0010, -.0135, .0138, -.3), (.106, -.0050, -.0140, .0162, -.4), (.118, -.0085, -.0150, .0148, -.4)], o=H.o, fwd=H.f, ends=(.004, .010)), "head", .0035, "bill", H.d(1), soft=.0016)
    s.add(loft([(.050, -.0105, -.0215, .0105), (.080, -.0118, -.0205, .0120), (.105, -.0128, -.0190, .0145), (.115, -.0135, -.0188, .0120)], o=H.o, fwd=H.f, ends=(.006, .009)), "jaw", .0025, "bill", H.d(1), soft=.0010)
    s.sub(ell(H(.082, .0030, .0085), (.0016, .0013, .0042), H.d(1, -.35, .1)), .0012); s.disp(groove([H(.118, -.0145), H(.114, -.0148, .010), H(.100, -.0143, .0158), H(.080, -.0138, .0136), H(.062, -.0135, .0135)], .0011, .0016))
    fn, k = eye(s, H(.040, .0135, .0268), .0072, H.d(.28, .12, .95), H.d(0, 1), slit=(1.12, .92), lid=.13, k=.5); s.add(fn, "head", k, "head", H.d(-1)); finish_eyes(s)
    # tail wedge, legs
    s.add(leaf((0, .222, -.155), (0, .252, -.262), (1, 0, 0), .056, .016, curve=-.02, wmid=.4, base_w=.75), "tail1", .016, "tail", (0, .1, -1), soft=.008)
    s.add(ell((.046, .135, .006), (.026, .034, .036)), "h1L", .016, "leg", (0, -1, 0)); s.add(cap((.054, .118, .026), (.0525, .083, -.014), .0145, .0085), "h2L", .008, "leg", (0, -1, -.4), soft=.004)
    s.add(cap((.052, .080, -.016), (.052, .046, -.008), .0068, .0062, ((0, 0, 1), 1.2)), "h3L", .004, "foot", (0, -1, 0), soft=.003)
    for dx, dz, l in ((-.018, .058, .0052), (.004, .066, .0056), (.024, .052, .0050)): s.add(cap((.052, .0385, -.004), (.052 + dx, .0352, dz - .004), l, .0036), "h4L", .0035, "foot", (0, 0, 1), soft=.003); s.add(cap((.052 + dx, .0352, dz - .004), (.052 + dx * 1.12, .0330, dz + .0045), .0028, .0010), "h4L", .001, "foot", soft=.002)
    s.add(cap((.052, .040, -.008), (.050, .036, -.028), .0036, .0020), "h4L", .003, "foot", (0, 0, -1), soft=.003)
    web = lambda P: np.maximum(np.maximum(np.abs(P[:, 1] - .0352) - .0030, np.maximum(-(P[:, 2] + .006), P[:, 2] - .057 - .0035 * np.cos((P[:, 0] - .056) * 290))), np.maximum((P[:, 0] - .052) - (P[:, 2] + .004) * .49, -(P[:, 0] - .052) - (P[:, 2] + .004) * .37) * .9).astype(F)
    s.add(web, "h4L", .002, "foot", (0, 0, 1), soft=.003); s.sub(lambda P: P[:, 1] - .030, .001)
    s.detail = lambda P: np.clip(ss(.335, .365, P[:, 1]) + .45 * ss(.075, .055, P[:, 1]), 0, 1)
    s.grid = (axis(-.006, .115, .0038, [(-.006, .034, .0019), (.03, .08, .0024)]), axis(.022, .43, .0040, [(.026, .048, .0012), (.342, .395, .0018)]), axis(-.275, .305, .0042, [(.205, .300, .0018), (-.035, .065, .0026)]))
    w = Solid("wing"); w.tris = (1500, 480, 56); wing(w, (.050, .201, .118), (.024, .240, -.225), .060, .015, -.135, -.62, ("wing1L", "wing2L"), .075, side=(-.66, 1, .12))
    w.detail = None; w.grid = (axis(.0, .135, .0036), axis(.12, .31, .0036), axis(-.245, .135, .0044)); w.half = False; return [s, w]
def chart(q, reg):
    out = []
    for r, n, p in zip(reg, q.n, q.p):
        if r == "wing": out.append("wingo" if n @ np.array([1, .35, 0]) > .1 else "wingi")
        elif r in ("body", "neck"): out.append("body")
        elif r == "bill": out.append("bill" if n[1] > -.35 else "billu")
        elif r == "tail": out.append("tailu" if n[1] > 0 else "taild")
        elif r in ("leg", "foot"): out.append("legb" if p[1] > .10 else ("footu" if n[1] > -.2 or p[1] > .042 else "footd") if p[1] < .05 else "leg" + ("o" if n[0] > 0 else "i"))
        else: out.append(r)
    return out
def bill_mask(v): return ss(.4, .6, v.r("bill"))
def paint(px):
    P = px.p; x, y, z = px.x, px.y, px.z; w = px.r("wing"); hd = px.r("head"); nk = px.r("neck"); t = np.clip((.112 - z) / .337, 0, 1); lo = ss(.245, .200, y + (t - .4) * .05) # along the wing, and how low on it
    L = .020 + .016 * ss(.13, -.05, z) - .010 * np.clip(hd + nk * .6, 0, 1) + w * (.004 + .055 * ss(.25, .75, t)) + .040 * px.r("tail"); W_ = L * (.72 - .42 * w * ss(.2, .6, t) - .25 * px.r("tail")); W_ = np.where(hd + nk > .5, L * .55, W_)
    h, s, a, b, r, edge = feathers(px, L, W_, seed=4, amp=.00060); soft = np.clip(hd + .55 * nk, 0, 1); st = skin.strands(P, px.flow, .0021, .012, 3); h = h * (1 - .8 * soft) + st * .00022 * soft; s = mix(s, .74 + .26 * st, soft * .8)
    bill = bill_mask(px); foot = ss(.35, .65, px.r("foot")); ax = np.stack([x, y, z], 1); d = np.linalg.norm(ax - V(*H(.040, .0135, .0268)), axis=1) / .0072; lid = ss(1.24, 1.12, d)
    spec = w * ss(.40, .46, t + .05 * (r - .5) + .05 * lo) * ss(.66, .58, t + .06 * (r - .5) + .04 * lo) * ss(.42, .80, lo + .10 * (r - .5)) * ss(.05, .22, a) # the blue bar of the wing
    scale_ = skin.cells3(P, (260, 260, 330), 5)[0]; f = np.clip(np.maximum.reduce([bill, foot, lid, spec]), 0, 1); smooth = np.clip(bill + lid, 0, 1)
    bill_s = .92 - .30 * ss(.006, .0, np.linalg.norm(ax - V(*H(.082, .003, .0125)), axis=1)) - .25 * ss(.0065, .003, np.linalg.norm(ax - V(*H(.121, -.012, 0)), axis=1))
    h = h * (1 - np.clip(bill + foot + lid, 0, 1)) + foot * (.00030 * (1 - scale_)); s = s * (1 - np.clip(bill + foot + lid, 0, 1)) + bill * bill_s + foot * (.74 + .24 * (1 - scale_)) + lid * .8
    # marks: a dark middle and a pale edge on each feather (the brown duck), fine wavy lines (the drake)
    core = ss(.86, .5, np.abs(b)) * ss(.93, .72, a) * ss(.05, .3, a); pat = np.where(w + px.r("body") + px.r("tail") > .5, core, st * .9); px.core = core
    return dict(h=h, s=s, pat=np.clip(pat, 0, 1) * (1 - f), feat=f)
def feat(v):
    """1 bill, 2 legs and feet, 3 the wing bar"""
    r = v.Rg.argmax(1); n = {k: i for i, k in enumerate(REGS)}; return np.select([r == n["bill"], (r == n["leg"]) | (r == n["foot"]), r == n["wing"]], [1, 2, 3], 4)
VARIANTS = {
    "erpel": dict(lid="#24503A", c=["#B9B5AC", "#F1EEE6", "#123F2C", "#5B3524", "#6D665E"], f=["#2A1A10", "#C9A63C", "#D9702A", "#2C4C9A", "#24201C"], rag=.22, soft=.12, rough=.62, fuzz=.25, gloss=[.08, .38, .5, .35, .6]),
    "stockente": dict(lid="#A98E6A", c=["#A98A63", "#D6C09A", "#E8DCC4", "#6A4B31", "#4A3323"], f=["#2A1A10", "#B8763A", "#D06F30", "#2C4C9A", "#2E241C"], rag=.4, soft=.20, rough=.72, fuzz=.3, gloss=[.08, .42, .5, .35, .6]),
    "weiss": dict(lid="#E4DED2", c=["#F1EFE8", "#F7F3E6", "#FFFFFF", "#E6DDC8", "#D9D3C6"], f=["#25384A", "#E8912D", "#E6862C", "#ECE9E1", "#5A3A22"], rag=.2, soft=.2, rough=.7, fuzz=.35, gloss=[.08, .4, .5, .6, .6]),
}
LOOK = ["side", "front", "back", "q", "head", "headq", "q@stockente", "q@weiss", "clay_side", "foot", "top", "lod2"]
def coat(var, v):
    P = v.p; x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; hd = v.r("head"); w = v.r("wing"); tl = v.r("tail"); nh = np.clip(hd + v.r("bill") + v.r("neck"), 0, 1); up = .92 * (y - .268) + .39 * (z - .148); t = np.clip((.112 - z) / .337, 0, 1)
    if var == "erpel":
        collar = half(-up - .0062, .022); green = half(-up + .0062, .022); breast = ss(.055, .085, z + (.2 - y) * .15) * ss(-.002, -.006, up) * (1 - w); rump = ss(-.135, -.155, z) * (1 - w) * (1 - ss(.232, .240, y) * 0) * (1 - tl); back = ss(.235, .262, y) * (1 - w) * ss(.10, .06, z); nh = np.clip(nh, 0, 1)
        return np.stack([np.maximum(collar, tl * .9), np.maximum(green, rump), np.clip(np.maximum.reduce([breast * .95, .45 * back, w * (.30 + .35 * ss(.55, .8, t))]), 0, 1), .30 * (1 - nh) * (1 - w) * (1 - rump) + .25 * w], 1)
    if var == "stockente":
        eye_l = hd * half(np.abs(y - (H(.03, .0125)[1] - (z - H(.03)[2]) * .08)) - .0035, .004); return np.stack([np.clip(.55 * hd + .35 * nh + .30 * ss(.16, .12, y), 0, 1), 0 * y, np.clip(np.maximum(eye_l * .9, .55 * hd * ss(.385, .402, y)) + .15 * w, 0, 1), np.clip(.95 - .45 * nh - .15 * ss(.15, .11, y), 0, 1)], 1)
    return np.stack([.3 * nh, 0 * y, .55 * ss(.17, .11, y) * (1 - nh), .10 + 0 * y], 1)
def locks():
    o = []
    for i, x in enumerate((.0, .018, .034)): # tail feathers
        a = .20 * i; o.append(dict(pts=[(x * .6, .243 - i * .003, -.205), (x * 1.0 + .002, .256 - i * .004, -.255), (x * 1.45, .266 - i * .006, -.300 + i * .010)], w=(.030, .034, .026), side=(math.cos(a), -.25 * (i > 0), math.sin(a)), card="tail", both=i > 0, bone="tail1", fold=.10, n=(0.1, .95, .1), lod=1 if i == 1 else 0))
    for i in range(3): # tips of the long wing feathers, crossed over the back
        o.append(dict(pts=[(.045 - i * .003, .232 + i * .006, -.175 + i * .015), (.030 - i * .003, .243 + i * .006, -.225 + i * .015), (.012 + i * .001, .252 + i * .006, -.272 + i * .022)], w=(.022, .024, .016), side=(.45, .85, .1), card="prim", solid=1, bone="wing2L", n=(.7, .7, 0), lod=0, **{"from": (.04, .235, -.18)}))
    return o
