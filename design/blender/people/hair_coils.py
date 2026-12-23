# Town people: curly, coily and braided hair.
#   python design/blender/any.py --online design/blender/people/build.py hair_coils
#   python design/blender/any.py --online design/blender/people/hair_coils.py look NAME curly,afro who=woman,man turn=30,180 q=0
#       quick pictures without the app: out/coils-NAME.jpg, one row per style (any part of hair_*.py or headgear_*.py works, several joined with +)
# How this hair is made: always real shapes, the strand picture only adds the fine lines.
#   H.shell(...)     the closed volume. A square net laid over the head like a cloth (no pole at the crown), with soft lobes; it may roll over
#                    the hairline (ov), so that no hard edge shows. It answers H.vol, so all locks of the kit lie on it.
#   H.ringlet(...)   a corkscrew: a ribbon of strands wound round an axis
#   H.rope(...)      twists (two strands), locs (round, uneven), plaits (three strands): the section turns or sways along the line
#   H.tufts(...)     little open ends that stand on the volume and break its outline
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from hair import *
TAU = 2 * pi
class Coils(Hair):
    ao = .10
    # ---- places
    def dir(s, t, ph): return V3(math.sin(ph) * math.sin(t), math.cos(ph), math.sin(ph) * math.cos(t))
    def flow(s, t, ph, swirl=0.0): return V3(math.cos(ph) * math.sin(t), -math.sin(ph), math.cos(ph) * math.cos(t)) + V3(math.cos(t), 0, -math.sin(t)) * swirl      # away from the crown, down the head
    def rim(s, line):
        """The angle down from the crown at which a hairline lies, for every direction."""
        B = s.B; A = [TAU * i / 96 for i in range(97)]; E = []
        for t in A:
            y = CHIN + line(t) * CROWN; E.append(next((ph for ph in np.linspace(.2, pi * .91, 130) if B.SC[1] + math.cos(ph) * B.radius(t, ph) <= y), pi * .80))
        return lambda t: float(np.interp(t % TAU, A, E))
    def lobes(s, n, seed=1, sharp=.5):
        """Soft swellings of different sizes, as hair gathers in clumps: -> f(direction), about -.5 (between them) to .5"""
        r = np.random.default_rng(seed); g = (np.arange(n) + .5) / n; a = np.arange(n) * 2.399963; y = 1 - 1.75 * g; D = np.column_stack([np.sqrt(1 - y * y) * np.cos(a), y, np.sqrt(1 - y * y) * np.sin(a)]) + r.normal(0, .22 / math.sqrt(n / 30), (n, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; w = r.uniform(.0, .10, n)
        def f(d): c = np.sort(np.arccos(np.clip(D @ d, -1, 1)) - w * .6)[:2]; return min(1, (c[1] - c[0]) * math.sqrt(n) * .42) ** sharp - .5
        return f
    # ---- the volume
    def shell(s, line, lift, n=(24, 12), ov=0.0, bump=None, kind="coil", tone=.86, tile=.055, round_=.40, u=(.22, .78), radial=False, keep=None, reg="under"):
        """lift(t, ph): thickness; ov(t): how far (angle) it hangs over the hairline; bump(direction): added to the thickness; keep(t, x): leave out faces (partings)."""
        n = n[min(s.q, len(n) - 1)]; B = s.B; E = s.rim(line); ov = F(ov); lf = lift if callable(lift) else (lambda t, ph: lift); u0, u1 = sheets.STRIPS[kind if kind in sheets.STRIPS else kind + "0"]; a, b = lerp(u0, u1, u[0]), lerp(u0, u1, u[1])
        def thick(t, ph): e = (E(t) + ov(t) - ph) / round_; g = min(1, max(0, e)); k = 1 - (1 - g) ** 2.4; return lf(t, ph) * (k if ov(t) <= .02 else lerp(.50, 1, k)) + (bump(s.dir(t, ph)) * min(1, g * 3) if bump else 0)
        s.vol, s.E = thick, E
        at = lambda t, ph, d: B.SC + s.dir(t, ph) * (B.radius(t, ph) + d) if radial else B.at_ph(t, max(ph, .02), d); s.at = at
        P = {}; I = {}
        for i in range(n + 1):
            for j in range(n + 1):
                p, q = 2 * i / n - 1, 2 * j / n - 1
                if abs(p) < 1e-9 and abs(q) < 1e-9: x, t = 0.0, 0.0
                elif abs(p) > abs(q): x, t = p, pi / 4 * q / p
                else: x, t = q, pi / 2 - pi / 4 * p / q
                if x < 0: x, t = -x, t + pi
                t = pi / 2 - t; P[i, j] = (x, t); ph = (E(t) + ov(t)) * x; I[i, j] = s._v(at(t, ph, thick(t, ph) + (.006 if x < .999 or ov(t) > .02 else .003)), B)
        L = tile * 12; wave = lambda v: .18 + .56 * abs((v / .56) % 2 - 1); h = 1.35 / n
        for i in range(n):
            for j in range(n):
                f = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                if keep and not keep(*np.mean([(P[c][0] * math.sin(P[c][1]), P[c][0] * math.cos(P[c][1])) for c in f], axis=0)): continue
                s.m.face([I[c] for c in f], slot="hair", tone=tone, reg=reg); s.uv.append([(a if c[0] % 2 else b, wave(c[1] * h / L * 1.0)) for c in f])
        if any(ov(TAU * k / 16) > .02 for k in range(16)):      # rolls under, back to the hairline
            loop = [(i, 0) for i in range(n)] + [(n, j) for j in range(n)] + [(i, n) for i in range(n, 0, -1)] + [(0, j) for j in range(n, 0, -1)]; R = [[I[c] for c in loop]]
            for ph_, d_ in (((.35, .30), (-.04, .004)) if s.q == 0 else ((-.04, .004),)): R.append([s._v(at(P[c][1], E(P[c][1]) + ov(P[c][1]) * ph_, max(.004, lf(P[c][1], E(P[c][1])) * d_ if d_ > .01 else d_)), B, n=unit(s.dir(P[c][1], E(P[c][1])) - V3(0, .9, 0))) for c in loop])
            for r0, r1 in zip(R, R[1:]):
                for k in range(len(loop)): k1 = (k + 1) % len(loop); s.m.face((r0[k], r0[k1], r1[k1], r1[k]), slot="hair", tone=tone * .72, reg=reg); s.uv.append([(a if k % 2 else b, .30), (b if k % 2 else a, .30), (b if k % 2 else a, .36), (a if k % 2 else b, .36)])
        return I, P
    def smooth_normals(s, keep=.35):
        """The light follows the shape as it really is, a little calmer."""
        m = Mesh(); m.v = s.m.v; m.f = s.m.f; N = m.normals()
        for i in range(len(s.N)): v = N[i] if np.dot(N[i], s.N[i]) >= 0 else -N[i]; s.N[i] = unit(lerp(v, s.N[i], keep))
    # ---- locks
    def _face(s, f, uv, tone, slot="hair", reg=""): s.m.face(f, slot=slot, tone=round(tone, 2), reg=reg); s.uv.append(uv)
    def ringlet(s, P, r, w, turns, phase=0.0, hand=1, seg=7, kind="straight", tone=1.0, v=(.03, 1.0), reg="", tip=.55, out=.45, bone=None):
        """A ribbon of strands wound round the line P. r: radius (number or f(0 root … 1 tip)), w: width of the ribbon."""
        n = max(4, int(round(seg * turns))); Q = spline(P, n + 1); fr = frames(Q, up=unit(Q[0] - s.B.SC)); a, b = s._strip(kind); r, w = F(r), F(w); R = []; s.pts += Q
        for i in range(n + 1):
            x = i / n; t, sd, up_ = fr[i]; th = phase + hand * TAU * turns * x; d = up_ * math.cos(th) + sd * math.sin(th); rr = r(x) * lerp(.35, 1, smooth(0, .22, x)); hw = w(x) / 2 * lerp(1, tip, smooth(.55, 1, x)); p = Q[i] + d * rr; o = unit(Q[i] - s.B.SC); nn = unit(d * (1 - out) + o * out); R.append([s._v(p - t * hw, s.B, n=nn), s._v(p + t * hw, s.B, n=nn)])
            if bone: s.m.w[R[-1][0]] = s.m.w[R[-1][1]] = bone(p)
        for i in range(n): g = lambda k: lerp(v[0], v[1], k / n); s._face((R[i][0], R[i][1], R[i + 1][1], R[i + 1][0]), [(a, g(i)), (b, g(i)), (b, g(i + 1)), (a, g(i + 1))], tone * lerp(.88, 1, smooth(0, .3, i / n)), reg=reg)
    def rope(s, P, r, n, arc=4, open_=250, form=None, kind="straight", tone=1.0, u=(.24, .76), v=(.05, .72), cap=True, reg="", up_=None, slot="hair", bone=None):
        """A rounded strand along P. r: (half width, half height) or number, number or f(0…1); arc: points of the section, spread over open_ degrees (the back stays open; 360 = closed).
        form(x, angle) -> factor, shift: changes the section along the line (twist, plait, knots)."""
        Q = spline(P, n + 1); fr = frames(Q, up=unit(Q[0] - s.B.SC) if up_ is None else up_); a, b = s._strip(kind); r = F(r); R = []; s.pts += Q; closed = open_ >= 360
        A = [TAU * k / arc for k in range(arc)] if closed else [math.radians(lerp(-open_ / 2, open_ / 2, k / (arc - 1))) for k in range(arc)]
        for i in range(n + 1):
            x = i / n; t, _, _ = fr[i]; o = unit(Q[i] - (s.B.SC + V3(0, min(0, Q[i][1] - s.B.SC[1] + .25), 0))); o = unit(o - t * np.dot(o, t)) if up_ is None else fr[i][2]; sd = np.cross(t, o); rr = r(x); wa, wb = rr if isinstance(rr, tuple) else (rr, rr); ring = []
            for g in A: k, sh = form(x, g) if form else (1, 0); q = Q[i] + sd * (math.sin(g) * wa * k + sh * wa) + o * math.cos(g) * wb * k; ring.append(s._v(q, s.B, n=unit(sd * math.sin(g) / max(wa, 1e-6) + o * math.cos(g) / max(wb, 1e-6))))
            if bone: [s.m.w.__setitem__(j, bone(Q[i])) for j in ring]
            R.append(ring)
        U = [lerp(a, b, lerp(u[0], u[1], (1 - abs(2 * k / arc - 1)) if closed else k / (arc - 1))) for k in range(arc + 1)]; g = lambda i: lerp(v[0], v[1], i / n)
        for i in range(n):
            for k in range(arc if closed else arc - 1): j = (k + 1) % arc; s._face((R[i][k], R[i][j], R[i + 1][j], R[i + 1][k]), [(U[k], g(i)), (U[k + 1], g(i)), (U[k + 1], g(i + 1)), (U[k], g(i + 1))], tone(i / n) if callable(tone) else tone, slot=slot, reg=reg)
        if cap: c = s._v(Q[-1] + fr[-1][0] * (r(1)[1] if isinstance(r(1), tuple) else r(1)) * .8, s.B, n=fr[-1][0]); [s._face((R[-1][k], R[-1][(k + 1) % arc], c), [(U[k], v[1]), (U[k + 1], v[1]), ((U[k] + U[k + 1]) / 2, v[1])], (tone(1) if callable(tone) else tone) * .9, slot=slot, reg=reg) for k in range(arc if closed else arc - 1)]
        return R
    def tuft(s, p, n, d, long, wide, turn=0.0, kind="coil", tone=1.0, v=(.80, .995), reg="", bone=None):
        """One small open end: a strip of two triangles from p in direction d; it takes the light of the volume (n)."""
        a, b = s._strip(kind); sd = unit(np.cross(d, n + V3(.013, .02, .031))); e = np.cross(sd, d); sd = sd * math.cos(turn) + e * math.sin(turn); I = [s._v(q, s.B, n=n) for q in (p - sd * wide / 2, p + sd * wide / 2, p + d * long + sd * wide / 2, p + d * long - sd * wide / 2)]
        if bone: [s.m.w.__setitem__(j, bone(p)) for j in I]
        if s.r.random() < .5: a, b = b, a
        s._face(I, [(a, v[0]), (b, v[0]), (b, v[1]), (a, v[1])], tone, reg=reg)
    def tufts(s, k, long, wide, lean=.6, most=lambda t, x: True, tone=(.92, 1.08), sink=.35, spread=1.0, **o):
        """k tufts spread evenly over the volume made last."""
        k = k[min(s.q, 1)]; r = s.r
        for i in range(k):
            x = math.sqrt((i + .5) / k) * spread; t = i * 2.399963 + r.uniform(-.2, .2)
            if not most(wrap(t), x): continue
            ph = (s.E(t)) * x; p = s.at(t, ph, s.vol(t, ph)); e = .05; n = unit(np.cross(s.at(t, ph + e, s.vol(t, ph + e)) - s.at(t, max(.01, ph - e), s.vol(t, max(.01, ph - e))), s.at(t + e / max(.2, math.sin(ph)), ph, s.vol(t + e, ph)) - s.at(t - e / max(.2, math.sin(ph)), ph, s.vol(t - e, ph)))); n = n if np.dot(n, s.dir(t, ph)) > 0 else -n
            l = long * r.uniform(.75, 1.2); d = unit(n + r.normal(0, lean * .5, 3) + V3(0, -.25 * lean, 0)); s.tuft(p - d * l * sink, n, d, l, wide * r.uniform(.8, 1.2), r.uniform(0, pi), tone=r.uniform(*tone), **o)
    # ---- the finished part
    def finish(s, q):
        G = lambda f: (lambda P: sum((np.cross(P[i] - P[0], P[i + 1] - P[0]) for i in range(1, len(P) - 1)), V3(0, 0, 0)))([s.m.v[i] for i in f])
        for k, f in enumerate(s.m.f):      # from both sides visible, but the light needs to know the outside
            if np.dot(G(f), sum(s.N[i] for i in f)) < 0: s.m.f[k] = tuple(reversed(f)); s.uv[k] = s.uv[k][::-1]
        s.m.v = [np.round(p / 7 * 32767 / 4) * 4 * 7 / 32767 for p in s.m.v]; N = [np.round(n * 16) / 16 for n in s.N]; s.uv = [[(round(a * 512) / 512, round(b * 256) / 256) for a, b in c] for c in s.uv]
        return s.m, dict(corner=s.uv, normals=N, asis=True, noao=q == 3, aodist=s.ao, meta=s.meta)
def coils(*names, far=None):
    """@coils("curly"): fn(H, q, id) builds the levels 0 and 1. far(H, q, id) the levels 2 and 3; without it the kit draws one shape round the locks."""
    def deco(fn):
        for n in names:
            def go(B, q, n=n):
                H = Coils(B, q if q < 2 or far else 0); (fn if q < 2 or not far else far)(H, q, n); H.clear()
                if q > 1 and not far: return H.pleats(q)
                return H.finish(q)
            PARTS["style:" + n] = go; OWNER["style:" + n] = "hair_coils"
        return fn
    return deco
def pleats(H, q, deep=.016):
    """The kit's far shape with folds down its sides, so that ropes and plaits stay ropes from afar."""
    m, o = H.far(q); nt, rows = ((20, 9), (12, 5))[q - 2]; c = 0
    for i in range(nt):
        for k in range(rows): j = 1 + i * rows + k; p = m.v[j]; d = unit(V3(p[0], (p[1] - H.B.SC[1]) if p[1] > H.B.SC[1] else 0, p[2])); m.v[j] = p + d * (deep if i % 2 else -deep) * min(1, k / 2)
    m.a = [(a[0], round(a[1] * (1.02 if i % 2 else .90), 2), a[2]) for i, a in enumerate(m.a)]; return m, o
Coils.pleats = pleats
R_ = lambda r, a, b: r.uniform(a, b)

# ---------- curls ----------
def lumps(H, q, line, lift, ov, n, amp, seed=3, radial=False, nn=(None, None, 12, 7), tone=1.0):
    """Levels 2 and 3: the volume alone, with larger lobes and shades of its own."""
    b = H.lobes(n, seed); H.q = 1; H.shell(line, lift, n=(0, nn[q]), ov=ov, bump=lambda d: amp * b(d), radial=radial, tone=1.0, reg=""); H.q = q; H.smooth_normals(.2); r = np.random.default_rng(5)
    H.m.a = [(a[0], round(a[1] * tone * r.uniform(.86, 1.06), 2), a[2]) for a in H.m.a]; H.uv = [[(.02, .3)] * len(c) for c in H.uv]
CURLY = dict(line=hairline(burn=.42, ear=.62, back=.11), lift=lambda t, ph: lerp(.095, .060, smooth(.3, 1.5, ph)) + .025 * gauss(ph - .75, .35) * smooth(1.5, .4, abs(wrap(t))), ov=lambda t: .10 * smooth(1.1, .7, abs(wrap(t))) + .05)
@coils("curly", far=lambda H, q, id: lumps(H, q, CURLY["line"], lambda t, ph: CURLY["lift"](t, ph) + .045, CURLY["ov"], 22, .06))
def curly(H, q, id):
    """A mop of big loose ringlets that fall from the crown to all sides and into the forehead; ears free."""
    r = H.r; b = H.lobes(40, 4); H.shell(CURLY["line"], CURLY["lift"], n=(16, 10), ov=CURLY["ov"], bump=lambda d: .035 * b(d), kind="curly", tone=.66, tile=.10); H.smooth_normals(.3)
    rows = [(.12, 5, .050), (.36, 10, .052), (.60, 15, .052), (.80, 19, .048), (.99, 22, .042)] if q == 0 else [(.14, 4, .06), (.45, 9, .06), (.72, 13, .055), (.97, 17, .05)]
    for k, (x, c, rad) in enumerate(rows):
        for i in range(c):
            t = TAU * (i + .5 * (k % 2) + R_(r, -.22, .22)) / c; a = abs(wrap(t)); ph = H.E(t) * x * R_(r, .92, 1.06); low = x > .9; side = 1.05 < a < 2.05
            if low and side and i % 2: continue
            l = R_(r, .20, .29) * (.66 if low else 1) * (.75 if side and x > .7 else 1); hand = 1 if r.random() < .5 else -1; rr = rad * R_(r, .8, 1.15); P = H.lay(H._on(H.dir(t, ph), 0), H.flow(t, ph, R_(r, -.55, .55)), l, (-rr * .3, rr * .55, rr * R_(r, .5, 1.5)), 6); tu = max(1.1, l / (rr * 2.1))
            if q == 0: H.ringlet(P, lambda x: rr * lerp(1.05, .62, smooth(.4, 1, x)), l / tu * 1.02, tu, r.uniform(0, TAU), hand, seg=7, tone=R_(r, .88, 1.10), tip=.45)
            else: H.card(P, rr * 2.3, "curly", round(R_(r, .92, 1.06), 2))

# ---------- afro ----------
def round_afro(H):
    """Its outline: fuller at the sides and behind than in front, a little flat on top, tapering to the nape."""
    B = H.B
    def lift(t, ph):
        d = H.dir(t, ph); c = V3(0, .105, -.045); ax = V3(.545, .525, .545); o = -c / ax; v = d / ax; A, Bq, C = v @ v, 2 * (o @ v), o @ o - 1; R = (-Bq + math.sqrt(max(0, Bq * Bq - 4 * A * C))) / (2 * A); return max(.06, R - B.radius(t, ph)) * lerp(1, .50, smooth(1.55, 2.25, ph)) * lerp(1, .88, smooth(1.2, .5, abs(wrap(t))) * smooth(.7, 1.2, ph))
    return lift
AFRO = dict(line=hairline(burn=.44, ear=.64, back=.14), ov=lambda t: lerp(.12, .20, smooth(.7, 1.4, abs(wrap(t)))) * smooth(2.9, 2.0, abs(wrap(t))) + .05)
def afro_far(H, q, id): lumps(H, q, AFRO["line"], round_afro(H), AFRO["ov"], 26, .055, radial=True)
@coils("afro", far=afro_far)
def afro(H, q, id):
    """Round and full, of thousands of small coils that gather in soft clumps; an airy edge."""
    b, c = H.lobes(48, 7, .6), H.lobes(210, 9, .7); H.shell(AFRO["line"], round_afro(H), n=(30, 13), ov=AFRO["ov"], bump=lambda d: .060 * b(d) + (.022 * c(d) if q == 0 else 0), radial=True, tone=.90, tile=.050, u=(.34, .66), round_=.7); H.smooth_normals(.2)
    H.tufts((330, 80), .15 if q == 0 else .20, .085 if q == 0 else .13, lean=1.5, spread=1.10, v=(.60, .995), sink=.25); H.ao = .16

# ---------- plaits ----------
def plait(x0, k): 
    """The section of a three-strand plait: the strands swell left and right in turn. k: crossings over the whole length."""
    return lambda x, g: (1 + .22 * math.sin(TAU * k * x) * math.sin(g), .10 * math.sin(TAU * k * x))
def veil(s, end, lift=.040, n=(20, 12), K=(6, 4), front=None, tone=.6, kind="straight", top=.80, close=.6):
    """The closed back of long ropes and plaits (as the kit's curtain, with fewer points): seen only as shade between them."""
    n, K = n[min(s.q, 1)], K[min(s.q, 1)]; s.front = (lambda y: float(np.ravel(front(y))[0])) if front else (lambda y: 1.05); a0 = s.front(.40); a, b = [lerp(*sheets.STRIPS[kind + "0"], x) for x in (.3, .7)]; C = []
    for i in range(n + 1):
        t = wrap(lerp(a0, TAU - a0, i / n)); P = s.drop([s.B.on_head(t, y, s.vol(t, s.B.ph_of(t, y)) - .012) for y in np.linspace(top, .50, 5)], end(t), lift, close); C.append(spline(P, K + 1))
    I = [[s._v(p, s.B, n=unit(V3(p[0], (p[1] - s.B.SC[1]) * .5 if p[1] > s.B.SC[1] else 0, p[2] - s.AX))) for p in c] for c in C]
    for i in range(n):
        for k in range(K): u = (a, b) if i % 2 else (b, a); g = lambda j: .06 + .66 * j / K; s._face((I[i][k], I[i + 1][k], I[i + 1][k + 1], I[i][k + 1]), [(u[0], g(k)), (u[1], g(k)), (u[1], g(k + 1)), (u[0], g(k + 1))], tone, reg="under")
Coils.veil = veil
def hanging(H, c, w, end, lifts=((.022, 0), (.050, .5)), part=.0, back=.8):
    """The lines of ropes and plaits that hang from a middle parting (x = part) to both sides: -> (points, half width, which side, place from front 0 to back 1).
    The first ones start on the hairline itself and pass over the temple, so the forehead is framed by them."""
    r = H.r; ln = hairline()
    for sd in (1, -1):
        for lay_, (lift, off) in enumerate(lifts):
            for i in range(c):
                k = (i + off) / c; t1 = sd * lerp(1.03, 3.08, k ** .85); y1 = lerp(.66, .50, smooth(0, .25, k)); f = smooth(.16, .0, k)
                if k < .16: t0 = lerp(.03, .42, 1 - k / .16) if lay_ else lerp(.05, .70, 1 - k / .16); root = (sd * t0, ln(t0) + .022)      # on the hairline
                else: root = H.parting(part + sd * (.022 if not lay_ else .10) * (1 if k < back else .5), lerp(.25, -.27, ((k - .16) / .84) ** .95))
                P = H.over(root, (t1, y1), lift, start=-.002, rise=.12, sway=-sd * .16 * f + sd * .06 * (1 - k)); yield H.drop(P, end(abs(t1)) + R_(r, -.06, .06), .036 + lift * .7, close=.5, curl=-.01), w * R_(r, .90, 1.10), sd, k
@coils("boxbraids")
def boxbraids(H, q, id):
    """Long box braids from a clean middle parting, hanging over shoulders and back; a few gold cuffs."""
    r = H.r; H.meta["noears"] = 1; H.ao = .08; w = .043 if q == 0 else .070
    H.shell(hairline(), lambda t, ph: .020, n=(14, 8), kind="straight", tone=.60, keep=lambda x, z: abs(x) > .035 or z < -.35)
    veil(H, lambda t: -.60 if abs(t) > 1.9 else -.38, .030, front=table([(-.7, .95), (-.15, 1.05), (.12, 1.14), (.30, 1.14), (.46, 1.05), (.7, .98)]), close=.55, tone=.55)
    for i, (P, rad, sd, k) in enumerate(hanging(H, 11 if q == 0 else 7, w, lambda a: lerp(-.50, -.90, smooth(1.0, 2.6, a)), ((.022, 0), (.056, .5)) if q == 0 else ((.03, 0),))):
        L = sum(np.linalg.norm(P[j + 1] - P[j]) for j in range(len(P) - 1)); n = int(L / (.088 if q == 0 else .20)); H.rope(P, lambda x: (rad * lerp(1.1, .72, x), rad * lerp(.95, .7, x)), n, arc=3, open_=210, kind="coil", u=(.08, .92), v=(.12, min(.90, .12 + L / (rad * 26))), tone=round(R_(r, .88, 1.08), 2), form=plait(0, L / .20) if q == 0 else None)
        if q == 0 and i % 4 == 1: at = .80 if i % 8 == 1 else .70; Q = spline(P, 41); c = Q[int(at * 40)]; d = unit(Q[int(at * 40) + 1] - c); H.rope([c - d * .028, c + d * .028], rad * .98, 1, arc=6, open_=360, kind="straight", u=(.4, .6), v=(.4, .42), slot="metal", cap=False)

# ---------- pictures without the app ----------
WHO = {"woman": dict(fem=1), "man": dict(masc=1), "child": dict(kid=1, masc=.1), "heavy": dict(masc=1, heavy=.9), "old": dict(fem=1, elder=1), "tall": dict(masc=1, slim=.5)}
LOOKS = {"woman": ("#8A5638", "#6A3E26", "oval"), "man": ("#5E3724", "#3A2620", "square"), "child": ("#B87A50", "#3A2016", "round"), "heavy": ("#E3AE88", "#7A3E1E", "jowl"), "old": ("#6E452E", "#B9B2A8", "soft"), "tall": ("#E9B48C", "#C08A48", "diamond")}
def strands(n=1024):
    """The strand picture of sheets.py, drawn quickly (all rows at once), for these pictures only."""
    tone, op = np.full((n, n), .45), np.zeros((n, n)); r = np.random.default_rng(5); W_ = n // len(sheets.STRIPS); v = (np.arange(n) + .5) / n; Y = np.arange(n)
    for name, (a, b) in sheets.STRIPS.items():
        kind = name.rstrip("0123456789"); x0, x1 = a * n + 3, b * n - 3; c, hw = (x0 + x1) / 2, (x1 - x0) / 2; N = {"wisp": 26, "short": 120, "coil": 90, "curly": 95}.get(kind, 105); K = {"straight": 4, "wavy": 4, "curly": 5, "coil": 7, "wisp": 2, "short": 5}[kind]; cl = np.linspace(-.74, .74, K) + r.uniform(-.07, .07, K); ce = r.uniform(.88, 1.0, K); cv = {"wisp": .25, "short": .50, "coil": .75, "curly": .70}.get(kind, .62)
        for i in range(N):
            z = i / N; d = r.normal(0, .42) if kind != "wisp" else r.uniform(-.75, .75); d = np.clip(d, -.88, .88); wd = r.uniform(1.3, 3.0) * (1.35 - .5 * z); end = r.uniform(.72, 1.0) if kind != "short" else r.uniform(.55, .98); start = r.uniform(0, .05 + .09 * max(0, abs(d) - .35)) if kind != "wisp" else r.uniform(0, .25); j = int(np.argmin(np.abs(cl - d))); q_ = d - cl[j]; end = ce[j] * (1 - .16 * min(1, abs(q_) * K / 1.5) - r.uniform(0, .05)); t_ = np.clip((v - cv) / (1 - cv), 0, 1); d = lerp(d, cl[j] + q_ * .30, t_ * t_ * (3 - 2 * t_))
            amp, fr = {"straight": (.03, 1), "wavy": (.13, 2.2), "curly": (.24, 4.6), "coil": (.34, 11), "wisp": (.10, 1.4), "short": (.03, 1)}[kind]; ph = r.uniform(0, .9) + (i % 5) * .25; x = c + hw * (d * (1 - .20 * v ** 2.2) * (.80 + .2 * np.sin(v * 3 + d)) + amp * np.sin(TAU * fr * v * (1 + .1 * d) + ph) * np.minimum(1, v * 5)); wd_ = wd * np.clip((end - v) * 11, 0, 1) ** .6 * (np.clip((v - start) * 9, 0, 1) if start else 1) * (W_ / 85); t = r.uniform(.30, .72) * (.75 + .25 * z) + .22 * z; ok = wd_ >= .25
            for o in range(-6, 7):
                X = np.floor(x).astype(int) + o; k = ok & (X >= int(a * n)) & (X < int(b * n)); q = (X + .5 - x) / np.maximum(wd_, .25); cov = np.clip((1 - np.abs(q)) * wd_, 0, 1) * k; Xc = np.clip(X, 0, n - 1); s_ = np.sqrt(np.clip(1 - q * q, 0, 1)); tone[Y, Xc] = tone[Y, Xc] * (1 - cov) + cov * t * (.62 + .38 * s_); op[Y, Xc] = np.maximum(op[Y, Xc], cov)
    return tone, op
def look(B, name, want, opt):
    import bpy, importlib; from mathutils import Matrix; ALL = {}
    for f in sorted(os.listdir(HERE)):
        if f.endswith(".py") and (f[:-3] in ("clothes", "hair", "hair_coils", "headgear", "headgear_small") or f[:-3] in opt.get("from", "").split(",")): ALL.update(importlib.import_module(f[:-3]).PARTS)
    ALL.update(PARTS); lin = lambda h: np.array([(lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)]); made = {}; Q = [int(x) for x in opt.get("q", "0").split(",")]
    def part_(n, q):
        if (n, q) not in made: made[n, q] = ALL[n](B, q)
        return made[n, q]
    W_ = int(opt.get("w", 330)); H_ = int(opt.get("h", W_ * 1.1)); who = opt.get("who", "woman").split(","); turns = [float(x) for x in opt.get("turn", "30,180").split(",")]; up_ = float(opt.get("up", 6)); sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; sc.render.engine = "CYCLES"; sc.cycles.samples = int(opt.get("spp", 14)); sc.cycles.use_denoising = False; sc.cycles.max_bounces = 3; sc.cycles.transparent_max_bounces = 24; sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y = W_, H_
    wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*lin("#a9bccb"), 1); bg.inputs[1].default_value = .85; sun = bpy.data.lights.new("s", "SUN"); sun.energy = 3.2; sun.angle = .06; so = bpy.data.objects.new("s", sun); so.rotation_euler = (math.radians(50), 0, math.radians(38)); bpy.context.collection.objects.link(so); cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); bpy.context.collection.objects.link(co); sc.camera = co
    t, o = strands(); im = bpy.data.images.new("strands", 1024, 1024, alpha=True, float_buffer=True); im.colorspace_settings.name = "Non-Color"; px = np.ones((1024, 1024, 4), "f4"); px[..., 0] = px[..., 1] = px[..., 2] = t[::-1] * 1.15 + .42; px[..., 3] = (o[::-1] > .35); im.alpha_mode = "CHANNEL_PACKED"; im.pixels.foreach_set(px.ravel()); im.update(); mats = {}
    def mat(k):
        if k in mats: return mats[k]
        mt = bpy.data.materials.new(str(k)); mt.use_nodes = True; nt = mt.node_tree; bs = nt.nodes["Principled BSDF"]; at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "col"; bs.inputs["Roughness"].default_value = k[1]; bs.inputs["Metallic"].default_value = k[2]; bs.inputs["Specular IOR Level"].default_value = .15 if k[0] else .5
        if k[0]: tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = im; mx = nt.nodes.new("ShaderNodeVectorMath"); mx.operation = "MULTIPLY"; nt.links.new(at.outputs[0], mx.inputs[0]); nt.links.new(tx.outputs[0], mx.inputs[1]); nt.links.new(mx.outputs[0], bs.inputs["Base Color"]); nt.links.new(tx.outputs[1], bs.inputs["Alpha"])
        else: nt.links.new(at.outputs[0], bs.inputs["Base Color"])
        mats[k] = mt; return mt
    def draw(P, m, cols, kw, card, q=0):
        me = bpy.data.meshes.new("p"); me.from_pydata([(p[0], -p[2], p[1]) for p in P], [], [list(f) for f in m.f]); ca = me.color_attributes.new("col", "FLOAT_COLOR", "CORNER"); buf = np.ones((len(me.loops), 4), "f4"); keys, li = {}, 0; mt_ = kw.get("meta", {}).get("mats", {}); N = kw.get("normals"); A = bake_ao(m, np.asarray(N) if N is not None else m.normals(), dist=kw.get("aodist", .7)) if kw and not kw.get("noao") else np.ones(len(m.v)); UVS = kw.get("corner") if card else None; uv = me.uv_layers.new() if card else None; ub = np.zeros((len(me.loops), 2), "f4")
        for i, (f, a) in enumerate(zip(m.f, m.a)):
            c = lin(cols.get(a[0], "#ff00ff")) * a[1]; buf[li:li + len(f), :3] = c[None] * A[list(f)][:, None]
            if UVS: ub[li:li + len(f)] = [(x, 1 - y) for x, y in UVS[i]]
            li += len(f); s = mt_.get(a[0]) or SLOT[a[0]]; k = (card, .55 if card else s[1], 0 if card else s[2] if len(s) > 2 else SLOT[a[0]][2])
            if k not in keys: keys[k] = len(me.materials); me.materials.append(mat(k))
            me.polygons[i].material_index = keys[k]
        ca.data.foreach_set("color", buf.ravel()); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); uv and uv.data.foreach_set("uv", ub.ravel())
        if N is not None: me.normals_split_custom_set_from_vertices([(n[0], -n[2], n[1]) for n in np.asarray(N, float)])
        ob = bpy.data.objects.new("p", me); bpy.context.collection.objects.link(ob); return ob
    PAL = dict(top="#C9BBA4", top2="#A89A84", button="#EFE9DC", metal=opt.get("metal", "#E8B437"), acc=opt.get("acc", "#E0457F"), eye="#F4F0EA", dark="#3A3340", black="#26232B", white="#FBF8F1", bottom="#46597A", wood="#B9854F", yellow="#F2C230", green="#3B8F55", cream="#F6EBD2", steel="#AEB6C2", gold="#E8B437", glass="#DDEBF2", red="#C93A3A", blue="#2F6BD0", leather="#8C5A34", frame="#3A2A5A", hat="#3BA55D", hat2="#6BC58D", skin="")
    sheet = np.ones((H_ * len(want), W_ * len(who) * len(turns) * len(Q), 4), "f4"); tmp = os.path.join(OUT, "_c.png"); os.makedirs(OUT, exist_ok=True); near = opt.get("near", "head")
    for ri, row in enumerate(want):
        ci = 0
        for q in Q:
            for w in who:
                skin, hc, face = LOOKS[w]; hc = "#" + opt["hair"] if "hair" in opt else hc; mix = WHO[w]; cols = {**PAL, "skin": skin, "hair": hc}; ps = row.split("+") + ["top:shirt"]; noears = any(part_(n, q)[1].get("meta", {}).get("noears") for n in ps); hide = {z for n in ps for z in part_(n, q)[1].get("meta", {}).get("hide", ())}; b = B.as_mesh([z for z in ZONES if z not in hide]); zn = [z for z in B.zone if z not in hide]; rg = [r for r, z in zip(B.reg, B.zone) if z not in hide]
                b.a = [("bottom" if z[:5] in ("thigh", "shinA") or z == "hips" else "top", 1, r) if z in ("collar", "chest", "belly", "hips", "uparmA", "uparmB", "forearmA", "thighA", "thighB") else ("eye" if B.slot[f[0]] == "eye" and np.linalg.norm(np.array(B.V[list(f)].mean(axis=0))[:2] - (math.copysign(.126, B.V[f[0]][0]), 5.59)) > .030 else "black" if B.slot[f[0]] == "eye" else "skin", 1.0, r) for f, z, r in zip(b.f, zn, rg)]
                b.f, b.a = zip(*[(f, a) for f, a in zip(b.f, b.a) if a[2] != "ear" or (not noears and B.near(B.V[list(f)].mean(axis=0), ("head",))[2] > .006)]); V_ = lambda P, Wt: B.shaped(P, Wt, mix, face); obs = [draw(V_(b.v, b.w), b, cols, {}, False)]
                for n in ps: m, kw = part_(n, q); obs.append(draw(V_(np.array(m.v), m.w), m, cols, kw, bool(kw.get("meta", {}).get("card")) and q < 2))
                hd = V_(np.array([B.SC]), [W(head=1)])[0]; tgt, wide = {"head": (hd + V3(0, float(opt.get("lift", .02)), 0), 1.55), "bust": (hd + V3(0, -.22 + float(opt.get("lift", 0)), 0), 2.2), "far": (V3(0, hd[1] * .55, 0), hd[1] * 1.3), "neck": (V3(0, up(4.75), .05), 1.1)}[near]; wide *= float(opt.get("zoom", 1)); dist = 6.0; cam.angle = 2 * math.atan(wide / 2 / dist * max(W_ / H_, 1))
                for tr in turns:
                    r, el = math.radians(tr), math.radians(up_); d = V3(math.sin(r) * math.cos(el), math.sin(el), math.cos(r) * math.cos(el)); e = tgt + d * dist; x = unit(np.cross(V3(0, 1, 0), d)); y = np.cross(d, x); Bx = lambda v: (v[0], -v[2], v[1]); co.matrix_world = Matrix([[Bx(x)[i], Bx(y)[i], Bx(d)[i], Bx(e)[i]] for i in range(3)] + [[0, 0, 0, 1]]); so.rotation_euler = (math.radians(48), 0, math.radians(38) + (r if abs(tr) > 100 else 0))
                    sc.render.filepath = tmp; bpy.ops.render.render(write_still=True); im_ = bpy.data.images.load(tmp); a = np.empty(W_ * H_ * 4, "f4"); im_.pixels.foreach_get(a); bpy.data.images.remove(im_); a = a.reshape(H_, W_, 4); a[:, 0] = a[0] = 1; y0 = H_ * (len(want) - 1 - ri); sheet[y0:y0 + H_, ci * W_:(ci + 1) * W_] = a; ci += 1
                for o_ in obs: me = o_.data; bpy.data.objects.remove(o_); bpy.data.meshes.remove(me)
        for n in row.split("+"):
            for q in Q: pk = Pack("x", B); d = pk.part(n, part_(n, q)[0], q, **part_(n, q)[1]); print(f"{n} level {q}: {d['t']} triangles, {d['n']} points, {len(zlib.compress(bytes(pk.buf[int(q == 0)]), 9)) / 1024:.1f} kB", flush=True)
    os.remove(tmp); sheet[..., 3] = 1; im_ = bpy.data.images.new("o", sheet.shape[1], sheet.shape[0]); im_.pixels.foreach_set(sheet.ravel()); im_.filepath_raw = os.path.join(OUT, f"coils-{name}.jpg"); im_.file_format = "JPEG"; im_.save(quality=88); print("picture coils-" + name, sheet.shape)
if __name__ == "__main__":
    import base, time
    a = sys.argv[sys.argv.index("--") + 1:]; t0 = time.time(); B = base.load(); opt = dict(x.split("=", 1) for x in a[1:] if "=" in x); rest = [x for x in a[1:] if "=" not in x]; print("body", round(time.time() - t0, 1))
    if a[0] == "look": look(B, rest[0], [x if ":" in x else "style:" + x for x in rest[1].split(",")], opt)
    print("time", round(time.time() - t0, 1))
