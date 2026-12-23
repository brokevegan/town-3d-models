# Town people, part 2: the body as one box-modelled cage (torso rings with arms and legs growing out of it), and
# the generator that turns the same cage into clothes: the clothes share its rings and weights, so nothing pokes through.
from core import *
from sdf import *

# torso profile: y -> half width, front z, back z
TORSO = table([(2.84, .500, .270, -.330), (3.05, .530, .285, -.365), (3.25, .515, .275, -.320), (3.45, .450, .255, -.245), (3.62, .412, .250, -.212), (3.80, .436, .278, -.222), (4.05, .500, .325, -.275), (4.30, .545, .338, -.320), (4.52, .548, .300, -.335), (4.72, .455, .195, -.300), (4.85, .285, .085, -.262)])
NECK = table([(4.85, .285, .085, -.262), (4.92, .212, .070, -.262), (5.02, .184, .066, -.270), (5.16, .176, .066, -.282), (5.42, .172, .06, -.285)])
# arm: distance from the shoulder joint -> radius up/down, front/back
ARM = table([(0, .188, .172), (.12, .184, .168), (.28, .156, .150), (.55, .134, .138), (.85, .110, .112), (1.10, .106, .104), (1.28, .114, .112), (1.52, .098, .102), (1.82, .070, .083), (2.02, .062, .082), (2.12, .060, .085)])
# leg: y -> radius x, radius z, centre x, centre z
LEG = table([(.20, .088, .110, .250, -.045), (.34, .084, .098, .250, -.045), (.52, .088, .100, .250, -.046), (.80, .116, .126, .250, -.050), (1.14, .148, .168, .250, -.050), (1.42, .142, .150, .250, -.010), (1.64, .148, .158, .250, .018), (1.86, .162, .170, .254, .014), (2.20, .205, .216, .260, .006), (2.60, .240, .258, .264, -.004), (2.92, .262, .286, .262, -.014)])
A12 = [math.radians(30 * i) for i in range(12)]
HI, MI, LO = 4.72, 4.52, 4.30        # the rows of the armhole

def torso_w(y, x=0.0):
    c = W(hips=1)
    for a, b, lo, hi in (("hips", "spine", 3.28, 3.78), ("spine", "chest", 3.86, 4.28), ("chest", "neck", 4.78, 5.02), ("neck", "head", 5.10, 5.36)):
        if y > lo: c = wmix(W(**{a: 1}), W(**{b: 1}), smooth(lo, hi, y))
    s = "L" if x > 0 else "R"; ax = abs(x)
    if 4.3 < y < 4.92 and ax > .16: c = wmix(c, W(**{"clav" + s: 1}), .55 * smooth(.16, .46, ax) * smooth(4.28, 4.56, y) * (1 - smooth(4.80, 4.92, y)))
    if y < 3.2 and ax > .04: c = wmix(c, W(**{"leg" + s: 1}), .42 * smooth(3.24, 2.88, y) * smooth(0, .36, ax))
    return c
def arm_w(d, s="L"):
    a = W(**{"clav" + s: .42, "arm" + s: .5, "chest": .08}); k = W(**{"arm" + s: 1}); f = W(**{"fore" + s: 1}); h = W(**{"hand" + s: 1}); c = wmix(a, k, smooth(-.02, .34, d))
    if d > .8: c = wmix(k, f, smooth(.92, 1.28, d))
    if d > 1.8: c = wmix(f, h, .5 * smooth(1.90, 2.08, d))
    return c
def leg_w(y, s="L"):
    c = wmix(W(hips=.38, **{"leg" + s: .62}), W(**{"leg" + s: 1}), smooth(2.94, 2.44, y))
    if y < 2.0: c = wmix(W(**{"leg" + s: 1}), W(**{"shin" + s: 1}), smooth(1.90, 1.40, y))
    if y < .5: c = wmix(W(**{"shin" + s: 1}), W(**{"foot" + s: 1}), .6 * smooth(.46, .18, y))
    return c

def torso_ring(y, off=0.0, neck=False, z=0.0):
    hw, zf, zb = (NECK if neck else TORSO)(y); pts = []; zc = (zf + zb) / 2 if neck else lerp(0, (zf + zb) / 2, smooth(4.6, 4.86, y)); p = .9
    for a in A12:
        c, s = math.cos(a), math.sin(a); d = zf - zc if s >= 0 else zc - zb
        pts.append(V3((hw + off) * math.copysign(abs(c) ** p, c), y, zc + (d + off) * math.copysign(abs(s) ** p, s) + z))
    return pts
def arm_axis(d):
    """The arm starts flatter at the shoulder and settles into the bind direction."""
    return unit(V3(1, lerp(-.34, -1, smooth(-.08, .4, d)), 0))
def arm_ring(d, off=0.0):
    ru, rf = ARM(max(d, 0)); ax = arm_axis(d); up = V3(-ax[1], ax[0], 0); c = SH + ARM_DIR * d; pts = []
    for i in range(8): # top, top front, front, bottom front, bottom, bottom back, back, top back
        q = math.radians(45 * i); pts.append(c + up * math.cos(q) * (ru + off) + V3(0, 0, 1) * math.sin(q) * (rf + off))
    return pts
def leg_ring(y, off=0.0, z=0.0, cx=0.0):
    rx, rz, x0, z0 = LEG(y); pts = []
    for i in range(8): # 0 = outside (+x), then front, inside, back
        q = math.radians(45 * i); pts.append(V3(max(.014, x0 + cx + math.cos(q) * (rx + off)), y, z0 + z + math.sin(q) * (rz + off)))
    return pts

def F(v): return v if callable(v) else (lambda t: v)
def cage(B=None, torso=(), neck=(), arms=None, legs=None, off=0.03, aoff=None, loff=None, slot="top", neckoff=None, open_front=None, legcx=0.0, sides="LR", crotch=2.84, arm_slot=None, leg_slot=None, legz=0.0, drape=.6):
    """The body (off = 0) or a piece of clothing around it.
    B: the body from base.load(): sections come from its surface (without it: from the tables above).
    torso: ring heights from bottom to top; neck: rings above 4.85; arms: distances along the arm; legs: heights going down.
    off/aoff/loff: how far the cloth stands off, a number or a function."""
    m = Mesh(); off, aoff, loff = F(off), F(aoff if aoff is not None else off), F(loff if loff is not None else off); neckoff = F(neckoff if neckoff is not None else off); R, ys = [], []
    for y in torso: r = B.hang(y, off(y), drape) if B else torso_ring(y, off(y)); R.append(m.ring(r, [torso_w(y, p[0]) for p in r])); ys.append(y)
    for y in neck:
        if isinstance(y, tuple): r = [B.neck(math.pi / 2 - a, y[0], y[1]) for a in A12]; R.append(m.ring(r, "chest")); ys.append(9); continue    # (height over the foot of the neck, distance)
        r = B.ring(y, neckoff(y), neck=True) if B else torso_ring(y, neckoff(y), neck=True); R.append(m.ring(r, [torso_w(y, p[0]) for p in r])); ys.append(y)
    hole = [k for k in range(len(ys) - 1) if arms and ys[k] >= LO - .01 and ys[k + 1] <= HI + .01]
    for k in range(len(R) - 1):
        for i in range(12):
            j = (i + 1) % 12
            if k in hole and i in (0, 11, 5, 6): continue
            if open_front and i in (2, 3) and open_front(ys[k]): continue
            m.face((R[k][i], R[k][j], R[k + 1][j], R[k + 1][i]), slot=slot, reg="torso")
    if arms:
        lo, mi, hi = R[hole[0]], R[hole[0] + 1], R[hole[0] + 2]
        for s in sides:
            prev = [hi[0], hi[1], mi[1], lo[1], lo[0], lo[11], mi[11], hi[11]] if s == "L" else [hi[6], hi[5], mi[5], lo[5], lo[6], lo[7], mi[7], hi[7]]; mm = V3(1 if s == "L" else -1, 1, 1)
            for d in arms: r = m.ring([p * mm for p in (B.arm(d, aoff(d)) if B else arm_ring(d, aoff(d)))], arm_w(d, s)); m.bridge(*((r, prev) if s == "L" else (prev, r)), slot=arm_slot or slot if d != arms[0] else slot, reg="arm" + s if d != arms[0] else "torso"); prev = r      # the first ring is the shoulder of the garment; the seam of the sleeve lies after it
    if legs:
        bot = R[0]; cr = m.vert(V3(0, (up(crotch) if B else crotch) - off(crotch) * .3, -.03), W(hips=.7, legL=.15, legR=.15))
        for s in sides:
            prev = [bot[0], bot[1], bot[2], bot[3], cr, bot[9], bot[10], bot[11]] if s == "L" else [bot[6], bot[5], bot[4], bot[3], cr, bot[9], bot[8], bot[7]]; mm = V3(1 if s == "L" else -1, 1, 1)
            for y in legs: r = m.ring([p * mm for p in (B.leg(y, loff(y)) if B else leg_ring(y, loff(y), cx=legcx, z=legz))], leg_w(y, s)); m.bridge(*((r, prev) if s == "L" else (prev, r)), slot=leg_slot or slot, reg="leg" + s); prev = r
    m.rings = R; m.ys = ys
    if B: m.weigh(lambda p: B.weights(p, SKIN))
    return m
SKIN = ("torso", "neck", "armL", "armR", "legL", "legR", "handL", "handR", "footL", "footR")

ARM_ROWS = [.04, .20, .46, .76, .98, 1.10, 1.22, 1.46, 1.76, 2.02]
LEG_ROWS = [2.62, 2.26, 1.90, 1.74, 1.62, 1.48, 1.14, .74, .40, .24]
def cloth_uv(p, a, fc):
    """Cloth coordinates in head units: round the body or limb (0 = front middle, or the outside of an arm), and along it."""
    reg = a[2]; un = lambda a0, ac: a0 + round((ac - a0) / (2 * math.pi)) * 2 * math.pi
    if reg[:3] == "arm":
        s = 1 if reg[3] == "L" else -1; rel = lambda q: V3(q[0] * s, q[1], q[2]) - SH; q, c = rel(p), rel(fc); up = V3(1, 1, 0) / math.sqrt(2); an = lambda r: math.atan2(r[2], np.dot(r, up)); return (un(an(q), an(c)) * .15, 4.6 - da(np.dot(q, ARM_DIR)))
    if reg[:3] == "leg":
        s = 1 if reg[3] == "L" else -1; an = lambda r: math.atan2(r[0] * s - .361, r[2] + 1e-9); return (un(an(p), an(fc)) * .22, dn(p[1]))
    an = lambda r: math.atan2(r[0], r[2] + 1e-9); return (un(an(p), an(fc)) * .45, dn(p[1]))

# ---------- skin pieces ----------
def skin_neck(lod):
    m = Mesh(); ys = [(4.52, 0), (4.72, 0), (4.85, 1), (4.92, 1), (5.02, 1), (5.16, 1), (5.34, 1)]; R = []
    for y, n in ys: r = torso_ring(y, -.006 if y < 4.8 else 0, neck=bool(n)); R.append(m.ring(r, [torso_w(y, p[0]) for p in r]))
    for a, b in zip(R, R[1:]): m.bridge(a, b, slot="skin", reg="torso")
    m = m if lod else m.subdiv()
    # collar bones and the hollow between them
    def sculpt(p):
        x, y, z = p; ax = abs(x)
        if z > -.05: k = .020 * gauss(y - (4.80 + ax * .10), .030) * smooth(.03, .10, ax) * (1 - smooth(.30, .42, ax)) - .024 * gauss(ax, .045) * gauss(y - 4.835, .040); return V3(x, y, z + k)
        return p
    return m if lod else m.map(sculpt)
def skin_arm(lod, a, b):
    ds = [d for d in ARM_ROWS if a <= d <= b]; m = Mesh(); prev = None
    for d in ds: r = m.ring(arm_ring(d, -.008), arm_w(d)); (m.bridge(prev, r, slot="skin", reg="armL") if prev else None); prev = r
    return (m if lod else m.subdiv()).both()
def skin_leg(lod, a, b):
    ys = [y for y in [2.86] + LEG_ROWS if a >= y >= b]; m = Mesh(); prev = None
    for y in ys: r = m.ring(leg_ring(y, -.008), leg_w(y)); (m.bridge(prev, r, slot="skin", reg="legL") if prev else None); prev = r
    return (m if lod else m.subdiv()).both()

# ---------- anatomy ----------
def torso_f(q):
    """Rib cage, belly, pelvis, chest and back muscles, collar bones, neck; soft blends, as if under skin and a little fat."""
    p = q.copy(); p[:, 0] = np.sqrt(p[:, 0] ** 2 + 1e-5); x, y, z = p.T
    d = ell(p, (0, 4.12, -.020), (.455, .66, .295)); d = smin(d, ell(p, (0, 3.62, .012), (.398, .60, .232)), .20); d = smin(d, ell(p, (0, 3.16, -.010), (.475, .38, .272)), .22)
    d = smin(d, cap(p, (.0, 4.60, -.09), (.44, 4.63, -.040), .175, .130), .16)                                           # shoulder girdle
    d = smin(d, cap(p, (.0, 5.02, -.165), (.43, 4.725, -.065), .085, .070), .16)                                         # trapezius
    d = smin(d, ell(p, (.270, 4.12, -.150), (.190, .44, .115)), .16); d = smin(d, ell(p, (.235, 4.42, -.215), (.150, .190, .060)), .11)   # broad back muscle, shoulder blade
    d = smin(d, ell(p, (.195, 4.350, .180), (.235, .165, .074)), .11)                                                    # chest muscle
    d = smin(d, cap(p, (.050, 4.735, .078), (.27, 4.765, .056), .022, .020), .045); d = smin(d, cap(p, (.27, 4.765, .056), (.49, 4.765, -.045), .020, .022), .045)  # collar bone
    d = smin(d, ell(p, (.185, 3.030, -.150), (.225, .250, .185)), .13); d = smin(d, ell(p, (.340, 3.30, .0), (.120, .26, .170)), .14)     # buttock, hip
    d = smin(d, cap(p, (0, 4.70, -.105), (0, 5.36, -.080), .172, .160), .13); d = smin(d, cap(p, (.040, 4.785, .048), (.140, 5.26, -.065), .026, .034), .055); d = smin(d, ell(p, (0, 5.035, .068), (.034, .055, .026)), .04)   # neck with its two cords and the larynx
    d = d + .007 * ga(x, .035) * sm(3.10, 3.40, y) * (1 - sm(4.45, 4.62, y)) * (z > 0) + .009 * ga(x, .045) * sm(3.1, 3.5, y) * (1 - sm(4.75, 5.0, y)) * (z < 0)    # middle line, spine
    d = d + .004 * ga(x - .175, .035) * sm(3.35, 3.6, y) * (1 - sm(3.95, 4.15, y)) * (z > 0) + .020 * ga(x, .032) * ga(y - 3.52, .028) * (z > 0)                     # edge of the belly muscle, navel
    return d + .014 * ga(x, .050) * ga(y - 4.80, .050) * (z > 0)                                                         # the hollow between the collar bones
def arm_f(q):
    """Deltoid, biceps, triceps, elbow, the two forearm muscles, wrist."""
    p = q.copy(); p[:, 0] = np.abs(p[:, 0]); at = lambda t, u=0.0, v=0.0: SH + ARM_DIR * t + V3(1, 1, 0) / math.sqrt(2) * u + V3(0, 0, 1) * v; T = turn(ARM_DIR)
    d = cap(p, at(-.02, .025, .0), at(.42, .020, .008), .172, .105); d = smin(d, cap(p, at(.05, -.01), at(1.12, 0), .140, .096), .10); d = smin(d, ell(p, at(.62, .008, .048), (.118, .30, .078), T), .09); d = smin(d, ell(p, at(.55, .0, -.058), (.120, .36, .078), T), .09)
    d = smin(d, ell(p, at(1.115, .0, -.056), (.056, .080, .048), T), .06)                                                # tip of the elbow
    d = smin(d, cap(p, at(1.08, 0), at(2.05, -.002, .0), .098, .059, flat=((0, 0, 1), 1.26)), .08); d = smin(d, ell(p, at(1.34, .026, .036), (.082, .32, .086), T), .08); d = smin(d, ell(p, at(1.38, -.024, -.034), (.078, .34, .082), T), .08)
    return smin(d, ell(p, at(1.965, .030, -.050), (.024, .034, .026), T), .035)                                          # the little bone on the wrist
def turn(a):
    """A frame whose second direction is a (for ellipsoids along a limb)."""
    a = unit(np.array(a, float)); z = V3(0, 0, 1); return np.column_stack([unit(np.cross(a, z)), a, z])
def leg_f(q):
    """Thigh muscles, kneecap, calf with its two heads, shin bone, Achilles tendon, ankle bones, foot without toes."""
    p = q.copy(); p[:, 0] = np.abs(p[:, 0]); d = cap(p, (.262, 2.95, -.010), (.252, 1.70, .016), .245, .138); d = smin(d, cap(p, (.300, 2.75, .050), (.290, 1.94, .062), .155, .096), .12)
    d = smin(d, cap(p, (.215, 2.70, -.085), (.235, 1.86, -.060), .155, .095), .12); d = smin(d, ell(p, (.190, 1.920, .070), (.078, .180, .076)), .09); d = smin(d, ell(p, (.318, 1.980, .058), (.068, .200, .078)), .09)
    d = smin(d, ell(p, (.251, 1.655, .098), (.074, .092, .058)), .075); d = smin(d, cap(p, (.250, 1.62, .026), (.250, .30, -.036), .112, .070), .09); d = smin(d, cap(p, (.234, 1.50, .070), (.236, .45, .022), .044, .030), .08)
    d = smin(d, ell(p, (.205, 1.255, -.062), (.100, .340, .108)), .11); d = smin(d, ell(p, (.298, 1.300, -.056), (.088, .310, .100)), .11); d = smin(d, cap(p, (.250, 1.0, -.100), (.250, .16, -.140), .066, .042), .10)
    d = smin(d, ell(p, (.178, .315, -.030), (.028, .040, .036)), .045); d = smin(d, ell(p, (.324, .290, -.050), (.026, .040, .036)), .045)
    f = smin(ell(p, (.250, .100, -.145), (.095, .100, .118)), cap(p, (.250, .240, -.025), (.240, .115, .330), .108, .064, flat=((1, 0, 0), 1.18)), .10); f = smin(f, ell(p, (.246, .078, .340), (.132, .062, .120)), .08); f = smax(f, .012 - p[:, 1], .03)
    return smin(d, f, .08)
def body_f(q): return smin(smin(torso_f(q), arm_f(q), .12), leg_f(q), .10)

HF = {"index": (.100, .262, .0380, .085, .325), "middle": (.034, .296, .0395, .020, .338), "ring": (-.031, .276, .0380, -.040, .330), "little": (-.092, .220, .0335, -.110, .304)}   # fingers: sideways, length, radius, fan, where they start
def hand_pts():
    """Joints of the relaxed left hand: {finger: [knuckle, middle joint, last joint, tip]}, in the hand's own (along, to the thumb, to the back)."""
    o = {}
    for k, (u, L, r, fan, d0) in HF.items(): o[k] = [(d0, u, .008), (d0 + L * .44, u + L * .44 * fan, -.002), (d0 + L * .74, u + L * .74 * fan, -.026), (d0 + L * .97, u + L * .95 * fan, -.062)]
    o["thumb"] = [(.045, .060, -.018), (.155, .150, -.030), (.245, .198, -.040), (.325, .222, -.058)]; return o
def hand_f(q):
    """Palm with the balls of thumb and little finger, knuckles, tendons, webbing, four fingers with joints and nails, thumb. Points in (along, to the thumb, to the back)."""
    p = q; a, u, v = p.T; P = hand_pts(); d = cap(p, (-.16, 0, 0), (.02, .002, 0), .060, .060, flat=((0, 1, 0), 1.32)); d = smin(d, bar(p, (.175, .004, .002), (.165, .124, .046), .044), .05)
    d = smin(d, ell(p, (.120, .080, -.030), (.115, .062, .048)), .035); d = smin(d, ell(p, (.140, -.090, -.026), (.125, .040, .040)), .035); d = smax(d, -ell(p, (.205, -.004, -.080), (.100, .060, .042)), .03); fi = None
    for k, J_ in P.items():
        r = .0415 if k == "thumb" else HF[k][2]; f = cap(p, J_[0], J_[1], r * 1.04, r * .93); f = smin(f, cap(p, J_[1], J_[2], r * .95, r * .88), .008); f = smin(f, cap(p, J_[2], J_[3], r * .88, r * .74), .008)
        for j in (1, 2): f = smin(f, ell(p, J_[j], (r * 1.02, r * 1.03, r * 1.05)), .012); f = f + .0022 * ga(np.linalg.norm(p - np.array(J_[j]) - V3(0, 0, r), axis=1), .010)
        t = np.array(J_[3]) - np.array(J_[2]); t = unit(t); up = unit(V3(0, 0, 1) - t * t[2]); c = np.array(J_[3]) - t * r * .10 + up * r * .62; f = smin(f, ell(p, c, (r * .72, r * .58, r * .20), np.column_stack([t, np.cross(up, t), up])), .003)      # nail
        if k != "thumb": f = smin(f, ell(p, V3(*J_[0]) + V3(-.012, 0, .020), (.036, .030, .026)), .020); f = smin(f, cap(p, V3(*J_[0]) + V3(-.02, 0, .030), (.06, HF[k][0] * .45, .040), .009, .006), .02)
        fi = f if fi is None else smin(fi, f, .012 if k != "thumb" else .02)
    return smin(d, fi, .026)
_H = np.column_stack([ARM_DIR, V3(0, 0, 1), V3(1, 1, 0) / math.sqrt(2)]); WR = SH + ARM_DIR * (UPPER + FORE)
def hand_w(p):
    a, u, v = (p - WR) @ _H; H = W(handL=1)
    if a < .06 and u < .11: return wmix(arm_w(UPPER + FORE + a), H, smooth(-.10, .02, a))
    # which finger is nearest
    best, bd = "middle", 9
    for k, J_ in hand_pts().items():
        for i in range(3): e = float(cap(np.array([[a, u, v]]), J_[i], J_[i + 1], 0)[0]); (best, bd) = (k, e) if e < bd - 1e-9 else (best, bd)
    if best == "thumb": return wmix(H, W(thumbL=1), smooth(.10, .19, u))
    m, t = ("indxL", "indtL") if best == "index" else ("fingL", "tipL"); d0, L = HF[best][4], HF[best][1]; return wmix(wmix(H, W(**{m: 1}), smooth(d0 - .045, d0 + .035, a)), W(**{t: 1}), smooth(d0 + L * .36, d0 + L * .54, a))
def hand(lod):
    """The left and the right hand, relaxed. About 1500, 700, 220 and 60 triangles each."""
    n = [1500, 700, 220, 60][lod]; g = (lambda q: hand_f(q)) if lod < 3 else (lambda q: smin(cap(q, (-.12, 0, 0), (.30, 0, 0), .09, .10, flat=((0, 0, 1), .5)), cap(q, (.30, 0, 0), (.55, 0, -.05), .10, .06, flat=((0, 0, 1), .45)), .05)); f = lambda q: smax(g(q), -.105 - q[:, 0], .004)
    m = organic(f, (-.135, -.20, -.13), (.70, .29, .10), .0105 if lod < 2 else .016, n); cut = [i for i, t in enumerate(m.f) if np.mean([m.v[j][0] for j in t]) > -.1035]; m.f = [m.f[i] for i in cut]; m.a = [("skin", 1.0, "handL")] * len(cut); m.v = [WR + _H @ p for p in m.v]; m.weigh(hand_w); return m.both()
# ---------- shoes ----------
FX = .250
def foot_w(p): return wmix(W(footL=1), W(toeL=1), smooth(.26, .46, p[2]))
def bend(z): return .030 * smooth(.05, .55, z) # shoes turn a little inwards at the toes
SHOE = table([(-.255, .060, .120, .300), (-.215, .104, .085, .350), (-.080, .122, .075, .400), (.060, .122, .075, .370), (.200, .130, .075, .290), (.340, .150, .075, .232), (.480, .148, .075, .196), (.600, .116, .080, .164), (.680, .062, .092, .136)])
def shoe(lod, style="sneakers"):
    """Upper, sole with a heel, laces or straps, and a shaft for boots."""
    m = Mesh(); zs = [-.255, -.225, -.150, -.060, .040, .130, .230, .340, .450, .550, .630, .680] if not lod else [-.25, -.12, .06, .30, .52, .675]; seg = 12 if not lod else 6; S = []
    low = {"flats": .72, "heels": .74, "loafers": .86, "slippers": .84, "clogs": .92, "sandals": .5}.get(style, 1); slim = {"loafers": .92, "heels": .84, "flats": .86, "boots": 1.05, "wellies": 1.10, "hiking": 1.08, "clogs": 1.08, "slippers": 1.05, "ankleboots": .97}.get(style, 1); point = {"heels": 1.08, "loafers": 1.04, "ankleboots": 1.03}.get(style, 1)
    heel = {"heels": .20, "boots": .055, "ankleboots": .070, "loafers": .035, "hiking": .03, "wellies": .03}.get(style, 0); tilt = lambda z: heel * (1 - smooth(-.05, .34, z)); th = {"clogs": .10, "hiking": .085, "sneakers": .085, "hightops": .085}.get(style, .062)
    for z in zs:
        hw, y0, y1 = SHOE(z); hw *= slim; y1 = .06 + (y1 - .06) * (low if z < .35 else lerp(low, 1, .5)); pts = []
        for j in range(seg):
            q = 2 * math.pi * (j + .5) / seg; c, s = math.cos(q), math.sin(q); w = hw * math.copysign(abs(c) ** .78, c) * (1 - .18 * max(0, s)); pts.append(V3(FX + w - bend(z), (y0 + y1) / 2 + (y1 - y0) / 2 * math.copysign(abs(s) ** .8, s) + tilt(z), z * (point if z > 0 else 1)))
        S.append(pts)
    if style != "sandals": loft(S, m=m, slot="shoes", reg="shoe")
    n = 9 if not lod else 5; o = [] # outline of the sole
    for i in range(n + 1): z = lerp(-.262, .695, (1 - math.cos(math.pi * i / n)) / 2); hw = SHOE(max(-.25, min(z, .675)))[0] * slim + .012; o.append((z, hw * (.70 if i in (0, n) else 1)))
    out = [(FX + h - bend(z), z) for z, h in o] + [(FX - h - bend(z), z) for z, h in reversed(o)]; toe = lambda z: .030 * smooth(.42, .70, z); ps = lambda x, y, z: V3(x, y, z * (point if z > 0 else 1))
    lo = lambda z: toe(z) + (.028 * smooth(.0, .10, z) * (1 - smooth(.18, .32, z)) if heel or style in ("hiking",) else 0) + (tilt(z) - (.0 if z < .02 else 0) if style == "heels" and z > -.06 else 0)
    r0 = [ps(x, lo(z), z) for x, z in out]; r1 = [ps(x, th + toe(z) + tilt(z), z) for x, z in out]; a, b = m.ring(r0, None), m.ring(r1, None); m.bridge(a, b, slot="sole", reg="shoe")
    c = m.ring(r1, None); d = m.ring([V3(FX - bend(p[2]) + (p[0] - FX + bend(p[2])) * .86, p[1] + .008, p[2] * .975) for p in r1], None); m.bridge(c, d, slot="sole", reg="shoe"); m.cap(d, slot="sole", reg="shoe"); m.cap(m.ring(r0, None), slot="sole", tone=.6, reg="shoe")
    if not lod:
        top = lambda z: .06 + (SHOE(z)[2] - .06) * (low if z < .35 else lerp(low, 1, .5)) + tilt(z)
        if style in ("sneakers", "hightops", "hiking", "boots", "ankleboots"):
            col = "sole" if style in ("sneakers", "hightops") else "shoes2"
            for i, z in enumerate((.10, .165, .23, .295) if style != "ankleboots" else ()):
                y = top(z); x0 = FX - bend(z); tube([V3(x0 - .068, y - .024, z - .012), V3(x0, y + .008, z + .004), V3(x0 + .068, y - .024, z - .012)], .0125, 4, m=m, slot=col, reg="shoe")
        if style in ("sneakers", "hightops"): # toe cap and a stripe on the side
            loft([[V3(FX - bend(z) + math.cos(q) * (SHOE(z)[0] * slim + .007), .085 + math.sin(q) * (top(z) - .075), z) for q in np.linspace(.12, math.pi - .12, 7)] for z in (.50, .56, .62, .672)], m=m, caps=(False, False), slot="sole", reg="shoe", tone=.98)
        if style == "loafers": tube([V3(FX - .128 - bend(.27), .17, .25), V3(FX - .075 - bend(.27), top(.27) - .01, .265), V3(FX - bend(.27), top(.27) + .012, .27), V3(FX + .075 - bend(.27), top(.27) - .01, .265), V3(FX + .128 - bend(.27), .17, .25)], lambda t: (.034, .010), 6, m=m, slot="shoes2", reg="shoe")
        if style == "clogs": tube([V3(FX - .13, .22, -.02), V3(FX - .10, .30, -.20), V3(FX, .32, -.27), V3(FX + .10, .30, -.20), V3(FX + .13, .22, -.02)], lambda t: (.012, .034), 6, m=m, slot="shoes", reg="shoe")
        if style == "slippers": ball((FX - bend(.4), .235, .42), .06, 8, 5, m=m, slot="shoes2", reg="shoe")
    if style == "sandals":
        for z0, y in ((.36, .215), (.06, .335)): tube([V3(FX - .15 - bend(z0), .07, z0 + .02), V3(FX - .115 - bend(z0), y - .04, z0), V3(FX - bend(z0), y + .012, z0 - .02), V3(FX + .115 - bend(z0), y - .04, z0), V3(FX + .15 - bend(z0), .07, z0 + .02)], lambda t: (.045, .012), 6, m=m, slot="shoes", reg="shoe")
        tube([V3(FX - .11, .20, .03), V3(FX - .085, .25, -.16), V3(FX, .265, -.225), V3(FX + .085, .25, -.16), V3(FX + .11, .20, .03)], lambda t: (.010, .030), 6, m=m, slot="shoes", reg="shoe")
    if heel and style == "heels" and not lod: tube([V3(FX, .20, -.20), V3(FX, .10, -.205), V3(FX, .0, -.200)], lambda t: lerp(.055, .026, t), 8, up=V3(0, 0, 1), m=m, slot="sole", reg="shoe")
    m.weigh(foot_w); hi = {"boots": 1.16, "wellies": 1.22, "ankleboots": .56, "hiking": .54, "hightops": .56}.get(style)
    if hi: # a shaft up the shin
        q = Mesh(); prev = None; ys = [.24, .36] + ([.56, .82, 1.02] if hi > 1 else [.46]) + [hi]; loose = {"wellies": .055, "boots": .040}.get(style, .034)
        for y in ys: r = q.ring(leg_ring(y, loose + (.03 * smooth(.6, .3, y) if hi > 1 else 0) + (.012 if y == hi else 0)), leg_w(y)); (q.bridge(prev, r, slot="shoes", reg="legL") if prev else None); prev = r
        q = q if lod else q.subdiv().hem(.022, along=0); m.add(q)
        if style in ("boots", "wellies", "ankleboots") and not lod: b = Mesh(); y = hi - .05; rr = [b.ring(leg_ring(yy, loose + .020), leg_w(yy)) for yy in (y - .05, y)]; b.bridge(rr[0], rr[1], slot="shoes2", reg="legL"); m.add(b.subdiv(1))
    return m.both()
TOES = ((-.074, .135, .044, .070), (-.012, .120, .030, .058), (.036, .102, .028, .056), (.078, .080, .026, .054), (.110, .055, .025, .050))
def foot_f(q):
    p = q.copy(); p[:, 0] = np.abs(p[:, 0]); d = leg_f(q)
    for x, L, r, y in TOES: t = cap(p, (FX - .012 + x, y + .022, .41), (FX - .018 + x * .96, y, .455 + L), r * .9, r * .86); t = smin(t, ell(p, (FX - .018 + x * .96, y + r * .55, .465 + L), (r * .55, r * .25, r * .55)), .004); d = smin(d, t, .018)
    return smax(d, .010 - p[:, 1], .012)
def barefoot(lod):
    """Feet with toes, for sandals and going barefoot: the part below the ankle."""
    f = lambda q: smax(foot_f(q), q[:, 1] - .33, .004); m = organic(f, (.06, -.02, -.30), (.44, .36, .68), .0125 if lod < 2 else .02, [900, 420, 160, 60][lod]); cut = [i for i, t in enumerate(m.f) if np.mean([m.v[j][1] for j in t]) < .3285]; m.f = [m.f[i] for i in cut]; m.a = [("skin", 1.0, "footL")] * len(cut)
    m.weigh(lambda p: wmix(leg_w(p[1]), foot_w(p), smooth(.30, .20, p[1]))); return m.both()
def anatomy(m):
    """Lays a mesh of the whole body (cage, subdivided) onto the anatomy: arms, legs and trunk each keep to their own side of the armpit and the crotch."""
    X = np.array(m.v); reg = np.array([max(("torso", "arm", "leg"), key=lambda k: sum(w[BI[b + s]] for b in {"torso": (), "arm": ("arm", "fore"), "leg": ("leg", "shin", "foot")}[k] for s in "LR") + (.45 if k == "torso" else 0)) for w in m.w]); out = X.copy()
    for _ in range(3):
        out = settle(out, body_f, 3, .06); m.v = list(out); m.relax(3, .5); out = np.array(m.v)
    out = settle(out, body_f, 4, .06); m.v = list(out); return m
