# Town people: curly, coily and braided hair.
#   python design/blender/any.py --online design/blender/people/build.py hair_coils
#   python design/blender/any.py --online design/blender/people/hair_coils.py look NAME curly,afro who=woman,man turn=30,180 q=0
#       quick pictures without the app: out/coils-NAME.jpg, one row per style (any part of hair_*.py or headgear_*.py works, several joined with +)
# How this hair is made: always real shapes, the strand picture only adds the fine lines.
#   H.shell(...)     the closed volume. A square net laid over the head like a cloth (no pole at the crown), with soft lobes; it may roll over
#                    the hairline (ov), so that no hard edge shows. It answers H.vol, so all locks of the kit lie on it.
#   H.cover(...)     the volume is laid out with whorls: small flat curls, each wound from a dark middle outwards, tilted so that they lie over each
#                    other like scales and make an uneven outline. This, not the strand picture, is what makes afro, coils and puffs look curly.
#   H.ringlet(...)   a corkscrew lock: a rounded ribbon wound round a line
#   s.hold(...)      points that belong together (a whorl, one ring of a loc) hang on the same places of the skin: they keep their shape on every
#                    head, and the file gets about a fifth smaller (deflate finds the same numbers again)
#   H.rope(...)      twists (two strands: a flat section that turns), locs (round, uneven), plaits (three strands: weave=True lays them in Vs)
#   H.tufts(...)     little open ends that stand on the volume and break its outline
#   H.pom(...)       a round volume away from the head (puffs)
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from hair import *
TAU = 2 * pi
Y_ = V3(0, 1, 0)
def square(i, j, n):
    """The corner i, j of a square net of n x n, laid on a disc: (distance from the middle 0…1, angle: 0 ahead)."""
    p, q = 2 * i / n - 1, 2 * j / n - 1
    if abs(p) < 1e-9 and abs(q) < 1e-9: return 0.0, 0.0
    x, t = (p, pi / 4 * q / p) if abs(p) > abs(q) else (q, pi / 2 - pi / 4 * p / q); return (x, pi / 2 - t) if x > 0 else (-x, -pi / 2 - t)
class Deep:
    """Stands among the shapes that cast the baked shadow (core.bake_ao) and darkens a point by its depth in the hair: no extra points are needed for it."""
    def __init__(s, f, dist): s.f, s.d, s.k, s.v = f, dist, None, 0
    def ray_cast(s, o, d, dist):
        if s.k != tuple(o): s.k = tuple(o); s.v = float(s.f(np.array(o)))
        return (o, d, 0, dist * (1 - s.v)) if s.v > .01 else (None,) * 4
class Shade:
    """Like Deep, with a darkness for single points: dark = {index: 0…1}."""
    def __init__(s, m, N, dark, dist, deep=None): s.d, s.k, s.v, s.deep = dist, None, 0, deep; s.t = {tuple(Vector(m.v[i] + N[i] * .014)): v for i, v in dark.items()}
    def ray_cast(s, o, d, dist):
        if s.k != tuple(o): s.k = tuple(o); s.v = s.t.get(s.k); s.v = (float(s.deep(np.array(o))) if s.deep else 0) if s.v is None else s.v
        return (o, d, 0, dist * (1 - s.v)) if s.v > .01 else (None,) * 4
def tied(B, m, hold):
    """The points i of m hang on the skin where hold[i] does: a small thing keeps its shape on every head instead of being drawn out point by point."""
    if not hasattr(B, "_tie"):
        B._tie = {}; old = B.bind; B.bind = lambda P: old(np.array([B._tie.get(p.tobytes(), p) for p in np.asarray(P, float)]))
    for i, c in hold.items(): B._tie[np.asarray(m.v[i], float).tobytes()] = np.array(c, float)
class Coils(Hair):
    ao = .10
    grid = 6      # points lie on a grid of 6 / 32767 of 7 units: less than half a millimetre
    noao = True
    deep = None      # deep(point) 0…1: how dark it is there, because hair lies over it
    def roots(s, low, high, most=.8):
        """Dark at the volume, light at the ends: between low and high above the skin."""
        s.deep = lambda p: most * smooth(high, low, s.B.where(p)[2]) if p[1] > s.B.SC[1] - .30 else 0.0
    def __init__(s, B, q, seed=1): super().__init__(B, q, seed); s.held, s.dark = {}, {}
    def hold(s, i0, c): s.held.update({i: c for i in range(i0, len(s.m.v))})      # everything made since point i0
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
    def shell(s, line, lift, n=(24, 12), ov=0.0, bump=None, kind="coil", tone=.86, tile=.055, round_=.40, u=(.36, .64), radial=False, shade=None, slit=None, reg="under", flow=False, rimv=.93, roll=True):
        """flow: the strands run from the crown down to the hairline (short, brushed hair) and not across (curls).
        lift(t, ph): thickness; ov(t): how far (angle) it hangs over the hairline; bump(direction): added to the thickness;
        shade(t, ph): tone of a face; slit: (half width, how far back -1…1) opens the volume along the middle, so that a parting shows the skin."""
        n = n[min(s.q, len(n) - 1)]; B = s.B; E = s.rim(line); ov = F(ov); lf = lift if callable(lift) else (lambda t, ph: lift); u0, u1 = sheets.STRIPS[kind if kind in sheets.STRIPS else kind + "0"]; a, b = lerp(u0, u1, u[0]), lerp(u0, u1, u[1])
        def thick(t, ph): e = (E(t) + ov(t) - ph) / round_; g = min(1, max(0, e)); k = 1 - (1 - g) ** 2.4; return lf(t, ph) * (k if ov(t) <= .02 else lerp(.50, 1, k)) + (bump(s.dir(t, ph)) * min(1, g * 3) if bump else 0)
        s.vol, s.E = thick, E
        at = lambda t, ph, d: B.SC + s.dir(t, ph) * (B.radius(t, ph) + d) if radial else B.at_ph(t, max(ph, .02), d); s.at = at
        P = {}; I = {}; g3 = np.random.default_rng(3); shift = g3.uniform(-.05, .05, n + 1); jit = g3.uniform(-1, 1, (n + 1, n + 1, 2)); J_ = {}; s.ov = ov; uv_ = lambda c, h, L: (lerp(a, b, (c[0] % 2) * .56 + .22 + .22 * jit[c][0]), wave(c[1] * h / L + shift[c[0]] + .035 * jit[c][1]))
        for i in range(n + 1):
            for j in range(n + 1):
                x, t = square(i, j, n); P[i, j] = (x, t); ph = (E(t) + ov(t)) * x; I[i, j] = s._v(at(t, ph, thick(t, ph) + (.006 if x < .999 or ov(t) > .02 else .003)), B)
                if slit and i * 2 == n and j * 2 / n - 1 > slit[1]: p = s.m.v[I[i, j]].copy(); s.m.v[I[i, j]] = p - V3(slit[0], .006, 0); J_[i, j] = s._v(p + V3(slit[0], -.006, 0), B)      # the right side of the parting has points of its own
        L = tile * 12; wave = lambda v: .33 + .42 * abs((v / .42) % 2 - 1); h = 1.35 / n
        if flow: uv_ = lambda c, h, L: (lerp(a, b, lerp(.5, float((c[1] if abs(c[0] - n / 2) >= abs(c[1] - n / 2) else c[0]) % 2), smooth(.05, .45, P[c][0]))), lerp(.30, rimv, P[c][0] ** 1.3) - .05 * (P[c][0] > .99) * (sum(c) % 2))      # along the lines of the net, which run outwards from the crown
        for i in range(n):
            for j in range(n):
                f = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                s.m.face([(J_ if i * 2 >= n else I).get(c, I[c]) for c in f], slot="hair", tone=tone if not shade else round(tone * shade(np.mean([P[c][1] for c in f]) if j * 2 != n else P[f[2]][1], np.mean([P[c][0] * E(P[c][1]) for c in f])), 2), reg=reg); s.uv.append([uv_(c, h, L) for c in f])
        if roll and any(ov(TAU * k / 16) > .02 for k in range(16)):      # rolls under, back to the hairline
            loop = [(i, 0) for i in range(n)] + [(n, j) for j in range(n)] + [(i, n) for i in range(n, 0, -1)] + [(0, j) for j in range(n, 0, -1)]; R = [[I[c] for c in loop]]
            for ph_, d_ in (((.35, .30), (-.04, .004)) if s.q == 0 else ((-.04, .004),)): R.append([s._v(at(P[c][1], E(P[c][1]) + ov(P[c][1]) * ph_, max(.004, lf(P[c][1], E(P[c][1])) * d_ if d_ > .01 else d_)), B, n=unit(s.dir(P[c][1], E(P[c][1])) - V3(0, .9, 0))) for c in loop])
            for r0, r1 in zip(R, R[1:]):
                for k in range(len(loop)): k1 = (k + 1) % len(loop); s.m.face((r0[k], r0[k1], r1[k1], r1[k]), slot="hair", tone=tone * .72, reg=reg); s.uv.append([(a if k % 2 else b, .34), (b if k % 2 else a, .34), (b if k % 2 else a, .40), (a if k % 2 else b, .40)])
        return I, P
    def spots(s, k, lo=0.0, hi=1.0, wild=.12):
        """k places spread evenly over the hair: (direction t, angle ph, place 0 crown … 1 hairline)."""
        M = 1500; f = lambda i, m: (i * 2.399963, math.acos(1 - (i + .5) * 2 / m)); e = lambda t: s.E(t) + s.ov(t); share = sum(lo <= f(i, M)[1] / e(f(i, M)[0]) <= hi for i in range(M)) / M; m = max(1, int(round(k / max(share, .01)))); w = 3.5 / math.sqrt(m) * wild
        for i in range(m):
            t, ph = f(i, m); ph = abs(ph + s.r.uniform(-w, w)); t += s.r.uniform(-w, w) / max(.25, math.sin(ph)); x = ph / e(t)
            if lo <= x <= hi: yield t, ph, x
    def smooth_normals(s, keep=.35):
        """The light follows the shape as it really is, a little calmer."""
        m = Mesh(); m.v = s.m.v; m.f = s.m.f; N = m.normals()
        for i in range(len(s.N)): v = N[i] if np.dot(N[i], s.N[i]) >= 0 else -N[i]; s.N[i] = unit(lerp(v, s.N[i], keep))
    # ---- locks
    def _face(s, f, uv, tone, slot="hair", reg=""): s.m.face(f, slot=slot, tone=round(tone, 2), reg=reg); s.uv.append(uv)
    def ringlet(s, P, r, w, turns, phase=0.0, hand=1, seg=7, tone=1.0, v=(.05, .97), tip=.6, out=.45, reg="", round_=0.0, shade=0.0):
        """A coil: a ribbon wound round P (two points a step). round_: its light is that of a rounded strand; shade: how dark its inner side is."""
        n = max(4, int(round(seg * turns))); Q = spline(P, n + 1); fr = frames(Q, up=unit(Q[0] - s.B.SC)); a, b = s._strip("straight"); R = []; s.pts += Q
        for i in range(n + 1): x = i / n; t, sd, up_ = fr[i]; th = phase + hand * TAU * turns * x; d = up_ * math.cos(th) + sd * math.sin(th); p = Q[i] + d * r * lerp(.4, 1, smooth(0, .3, x)) * lerp(1, .55, smooth(.7, 1, x)); hw = w / 2 * lerp(.6, 1, smooth(0, .2, x)) * lerp(1, tip, smooth(.5, 1, x)); o_ = unit(Q[i] - s.B.SC); nn = d * (1 - out) + o_ * out; i0 = len(s.m.v); R.append([s._v(p - t * hw, s.B, n=unit(nn - t * round_)), s._v(p + t * hw, s.B, n=unit(nn + t * round_))]); s.hold(i0, Q[i]); s.dark.update({j: shade * smooth(.35, -.9, float(np.dot(d, o_))) for j in R[-1]})
        for i in range(n): g = lambda k: lerp(v[0], v[1], k / n); s._face((R[i][0], R[i][1], R[i + 1][1], R[i + 1][0]), [(a, g(i)), (b, g(i)), (b, g(i + 1)), (a, g(i + 1))], tone, reg=reg)
    def curl(s, P, r, thick, turns, phase=0.0, hand=1, per=7, arc=3, kind="straight", tone=1.0, tip=.30, v=(.04, .97), reg="", bone=None):
        """A strand of half width `thick` wound round the line P at the distance r, tapering to its tip."""
        n = max(5, int(round(per * turns))); Q = spline(P, n + 1); fr = frames(Q, up=unit(Q[0] - s.B.SC)); C = []
        for i in range(n + 1): x = i / n; th = phase + hand * TAU * turns * x; C.append(Q[i] + (fr[i][2] * math.cos(th) + fr[i][1] * math.sin(th)) * r * lerp(.45, 1, smooth(0, .25, x)) * lerp(1, .75, smooth(.6, 1, x)))
        s.rope(C, lambda x: thick * lerp(.75, 1, smooth(0, .2, x)) * lerp(1, tip, smooth(.55, 1, x)), n, arc=arc, open_=360, kind=kind, tone=round(tone, 2), u=(.12, .88), v=v, up_=unit(Q[0] - s.B.SC), reg=reg, bone=bone)
    def rope(s, P, r, n, arc=4, open_=250, form=None, spin=None, weave=False, kind="straight", tone=1.0, u=(.24, .76), v=(.05, .72), cap=True, reg="", up_=None, slot="hair", bone=None, asis=False):
        """A rounded strand along P. r: (half width, half height) or number, number or f(0…1); arc: points of the section, spread over open_ degrees (the back stays open; 360 = closed).
        form(x, angle) -> factor, shift: changes the section along the line. spin(x): turns the section (twists). weave: the strand picture runs in Vs, one V per step (plaits; arc = 3)."""
        Q = P if asis else spline(P, n + 1); fr = frames(Q, up=unit(Q[0] - s.B.SC) if up_ is None else up_); a, b = s._strip(kind); r = F(r); R = []; s.pts += Q; closed = open_ >= 360
        A = [TAU * k / arc for k in range(arc)] if closed else [math.radians(lerp(-open_ / 2, open_ / 2, k / (arc - 1))) for k in range(arc)]
        for i in range(n + 1):
            x = i / n; t, _, _ = fr[i]; o = unit(Q[i] - (s.B.SC + V3(0, min(0, Q[i][1] - s.B.SC[1] + .25), 0))); o = unit(o - t * np.dot(o, t)) if up_ is None else fr[i][2]; sd = np.cross(t, o); rr = r(x); wa, wb = rr if isinstance(rr, tuple) else (rr, rr); ring = []
            if spin: c_, s_ = math.cos(spin(x)), math.sin(spin(x)); o, sd = o * c_ + sd * s_, sd * c_ - o * s_
            i0 = len(s.m.v)
            for g in A: k, sh = form(x, g) if form else (1, 0); q = Q[i] + sd * (math.sin(g) * wa * k + sh * wa) + o * math.cos(g) * wb * k; ring.append(s._v(q, s.B, n=unit(sd * math.sin(g) / max(wa, 1e-6) + o * math.cos(g) / max(wb, 1e-6))))
            if bone: [s.m.w.__setitem__(j, bone(Q[i])) for j in ring]
            if weave: s.dark.update({ring[0]: (.10, .62)[i % 2], ring[1]: .05, ring[2]: (.62, .10)[i % 2]})      # a strand comes up from one edge, the next from the other
            s.hold(i0, Q[i]); R.append(ring)
        U = [lerp(a, b, lerp(u[0], u[1], (1 - abs(2 * k / arc - 1)) if closed else k / (arc - 1))) for k in range(arc + 1)]; g = lambda i: lerp(v[0], v[1], i / n); T = tone if callable(tone) else (lambda x: tone)
        for i in range(n):
            if weave:      # each step is one crossing: a strand runs from the edge at one step to the middle at the next, its picture from border to border (all points shared)
                e0, e1 = [(lerp(a, b, .21), lerp(a, b, .79))[(i + z) % 2] for z in (0, 1)]; w = lambda z: .16 + .5 * abs(((i + z) * .045) % 2 - 1); m0, m1 = (e1, w(.4)), (e0, w(1.4)); s0, s1 = (e0, w(0)), (e1, w(1))
                for e in (0, 2): L, M, M1, L1 = R[i][e], R[i][1], R[i + 1][1], R[i + 1][e]; s._face((L, M, M1), [s0, m0, m1], T(0), slot=slot, reg=reg); s._face((L, M1, L1), [s0, m1, s1], T(0), slot=slot, reg=reg)
                continue
            for k in range(arc if closed else arc - 1): j = (k + 1) % arc; s._face((R[i][k], R[i][j], R[i + 1][j], R[i + 1][k]), [(U[k], g(i)), (U[k + 1], g(i)), (U[k + 1], g(i + 1)), (U[k], g(i + 1))], T(i / n), slot=slot, reg=reg)
        if cap: c = s._v(Q[-1] + fr[-1][0] * (r(1)[1] if isinstance(r(1), tuple) else r(1)) * .9, s.B, n=fr[-1][0]); bone and s.m.w.__setitem__(c, bone(Q[-1])); [s._face((R[-1][k], R[-1][(k + 1) % arc], c), [(U[k], v[1]), (U[k + 1], v[1]), ((U[k] + U[k + 1]) / 2, v[1])], T(1) * .9, slot=slot, reg=reg) for k in range(arc if closed else arc - 1)]
        return R
    WHORL = staticmethod(table([(0, .20, .18, .36), (.25, .38, .32, .32), (.6, .50, .40, .16), (.85, .62, .30, .08), (1, .82, .12, .18)]))      # along the winding: how far out, how wide (half), how high, all as shares of its radius
    def whorl(s, c, n, r, seg, turns=1.2, hand=1, start=0.0, tone=1.0, reg="", kind="curly"):
        """A small curl seen from above: a ribbon wound outwards round c, its light made round by the directions of its points; the middle is dark, the end lies free."""
        x_ = unit(np.cross(n, V3(.31, .22, .93))); y_ = np.cross(n, x_); a, b = s._strip(kind); a, b = lerp(a, b, .02), lerp(a, b, .98); R = []; i0 = len(s.m.v); s.pts.append(c)
        for i in range(seg + 1):
            k = i / seg; o, w, h = s.WHORL(k); t = start + hand * TAU * turns * k; d = x_ * math.cos(t) + y_ * math.sin(t); R.append((s._v(c + d * r * (o - w) + n * r * (h + .10), s.B, n=unit(n - d * .55)), s._v(c + d * r * (o + w) + n * r * (h - .14), s.B, n=unit(n * .62 + d * .9)))); s.dark[R[-1][0]] = lerp(.92, .30, smooth(0, .75, k)); s.dark[R[-1][1]] = lerp(.34, .10, k)
        for i in range(seg): v = lambda j: lerp(.10, .97, j / seg); s._face((R[i][0], R[i][1], R[i + 1][1], R[i + 1][0]), [(a, v(i)), (b, v(i)), (b, v(i + 1)), (a, v(i + 1))], tone, reg=reg)
        s.hold(i0, c)
    def scale(s, p, n, d, long, wide, tone=1.0, stand=(-.06, .20), kind="coil", part=None, reg=""):
        """A short coil lying on the volume at p in direction d: two triangles with a piece of the coil picture; its root dives in, its end stands off a little."""
        d = unit(d - n * np.dot(d, n)); sd = np.cross(d, n); a, b = s._strip(kind); v0, v1 = part or [(.72, .985), (.36, .62), (.54, .80)][int(s.r.integers(3))]; i0 = len(s.m.v); u = unit(n - d * .25); e = unit(n + d * .45); a, b = (b, a) if s.r.random() < .5 else (a, b)
        I = [s._v(p + d * long * k + sd * wide * j + n * long * h, s.B, n=unit(m + sd * j * .8)) for k, j, h, m in ((-.5, -.5, stand[0], u), (-.5, .5, stand[0], u), (.5, .5, stand[1], e), (.5, -.5, stand[1], e))]; s.dark.update({I[0]: .72, I[1]: .72, I[2]: .06, I[3]: .06}); s.hold(i0, p); s._face(I, [(a, v0), (b, v0), (b, v1), (a, v1)], tone, reg=reg)
    def scales(s, k, long, wide, lo=0.0, hi=1.0, lean=.5, most=lambda t, x, ph: True, tone=(.86, 1.12), size=lambda t, x: 1.0, rim=(0, 0), rima=1.05, rimr=.8, **o):
        """k (level 0, level 1) of them spread over the volume; lean: how much they follow the fall of the hair."""
        g = s.r; q = min(s.q, 1); long, wide = [x[q] if isinstance(x, tuple) else x for x in (long, wide)]
        for t, ph, x in s.spots(k[q], lo, hi, .6):
            if most(wrap(t), x, ph): m = size(wrap(t), x); s.scale(s.at(t, ph, s.vol(t, ph)), s.nrm(t, ph), s.flow(t, ph) * lean + unit(g.normal(0, 1, 3)), long * m * g.uniform(.8, 1.2), wide * m * g.uniform(.85, 1.2), g.uniform(*tone), **o)
        for i in range(rim[q]):      # over the hairline: their ends lie on the forehead
            t = lerp(-rima, rima, (i + g.uniform(.2, .8)) / rim[q]); e = s.E(t) + s.ov(t); ph = e + g.uniform(-.045, .035); s.scale(s.at(t, ph, max(.012, s.vol(t, e * .95) * .85)), unit(s.dir(t, ph) + V3(0, -.1, 0)), s.flow(t, ph, g.uniform(-.9, .9)), long * rimr * g.uniform(.75, 1.25), wide * rimr * g.uniform(.85, 1.2), g.uniform(*tone), stand=(-.02, .06), part=(.72, .985))
    def locks(s, k, long, wide, lo=0.0, hi=1.0, kind="curly", tone=(.86, 1.04), wild=.5, lift=(-.012, .012, .004), most=lambda t, x, ph: True):
        """k locks of painted curls lying on the volume and falling from the crown."""
        g = s.r; q = min(s.q, 1); n = 2
        for t, ph, x in s.spots(k[q], lo, hi, .4):
            if not most(wrap(t), x, ph): continue
            i0 = len(s.m.v); s.card(s.lay(s._on(s.dir(t, ph), 0), s.flow(t, ph, g.uniform(-wild, wild)), g.uniform(*long) * lerp(1, .7, smooth(.7, 1, x)), lift, 6), lambda k_: (wide[q] if isinstance(wide, tuple) else wide) * lerp(.8, 1, smooth(0, .3, k_)), kind, round(g.uniform(*tone), 2), fine=False)
            for j in range(i0, len(s.m.v), n): c = (s.m.v[j] + s.m.v[j + 1]) / 2; s.held.update({j: c, j + 1: c})
    def nrm(s, t, ph):
        """The direction in which the volume looks."""
        e = .05; f = lambda t, ph: s.at(t, ph, s.vol(t, ph)); n = np.cross(f(t, ph + e) - f(t, max(.01, ph - e)), f(t + e / max(.2, math.sin(ph)), ph) - f(t - e / max(.2, math.sin(ph)), ph)); n = unit(n); return n if np.dot(n, s.dir(t, ph)) > 0 else -n
    def cover(s, k, r, seg=(6, 4), lo=0.0, hi=1.0, tilt=.55, up=.10, size=lambda t, x: 1.0, most=lambda t, x, ph: True, tone=(.88, 1.12), rim=(0, 0), rima=1.05, rimx=.985, rimr=.85, turns=(1.2, 1.05)):
        """k (level 0, level 1) whorls spread over the volume made last; rim: more of them along the front hairline up to the angle rima."""
        q = min(s.q, 1); g = s.r; L = [(t, ph, x, 1) for t, ph, x in s.spots(k[q], lo, hi, .35) if most(wrap(t), x, ph)] + [(t, (s.E(t) + s.ov(t)) * rimx * g.uniform(.975, 1.01), 1, rimr) for t in (lerp(-rima, rima, (i + g.uniform(.25, .75)) / max(1, rim[q])) for i in range(rim[q]))]; r = F(r[q] if isinstance(r, tuple) else r)
        for t, ph, x, m in L: rr = r(x) * m * size(wrap(t), x) * g.uniform(.82, 1.20); n = s.nrm(t, ph); e = unit(np.cross(n, g.normal(0, 1, 3))); s.whorl(s.at(t, ph, s.vol(t, ph) + rr * up), unit(n + e * g.uniform(.2, 1) * tilt), rr, seg[q], turns[q], 1 if g.random() < .5 else -1, g.uniform(0, TAU), g.uniform(*tone))
    def tuft(s, p, n, d, long, wide, turn=0.0, kind="coil", tone=1.0, v=(.80, .995), reg="", bone=None):
        """One small open end: a strip of two triangles from p in direction d; it takes the light of the volume (n)."""
        a, b = s._strip(kind); sd = unit(np.cross(d, n + V3(.013, .02, .031))); e = np.cross(sd, d); sd = sd * math.cos(turn) + e * math.sin(turn); I = [s._v(q, s.B, n=n) for q in (p - sd * wide / 2, p + sd * wide / 2, p + d * long + sd * wide / 2, p + d * long - sd * wide / 2)]
        if bone: [s.m.w.__setitem__(j, bone(p)) for j in I]
        if s.r.random() < .5: a, b = b, a
        s._face(I, [(a, v[0]), (b, v[0]), (b, v[1]), (a, v[1])], tone, reg=reg)
    def tufts(s, k, long, wide, lean=.6, most=lambda t, x: True, tone=(.92, 1.08), sink=.35, spread=1.0, **o):
        """k tufts spread evenly over the volume made last."""
        k = k[min(s.q, 1)]; r = s.r
        for t, ph, x in s.spots(k, 0, spread, .5):
            if not most(wrap(t), x): continue
            p = s.at(t, ph, s.vol(t, ph)); e = .05; n = unit(np.cross(s.at(t, ph + e, s.vol(t, ph + e)) - s.at(t, max(.01, ph - e), s.vol(t, max(.01, ph - e))), s.at(t + e / max(.2, math.sin(ph)), ph, s.vol(t + e, ph)) - s.at(t - e / max(.2, math.sin(ph)), ph, s.vol(t - e, ph)))); n = n if np.dot(n, s.dir(t, ph)) > 0 else -n
            l = long * r.uniform(.75, 1.2); d = unit(n + r.normal(0, lean * .5, 3) + V3(0, -.25 * lean, 0)); s.tuft(p - d * l * sink, n, d, l, wide * r.uniform(.8, 1.2), r.uniform(0, pi), tone=r.uniform(*tone), **o)
    def rimtufts(s, n, long, wide, a=1.05, x=.985, fall=.8, out=.55, sink=.35, v=(.66, .995), tone=1.0, kind="coil"):
        """Small open ends along the front edge of the volume made last: the hairline is soft and never a cut."""
        n = n[min(s.q, 1)]; r = s.r
        for i in range(n): t = lerp(-a, a, (i + r.uniform(.2, .8)) / n); ph = (s.E(t) + s.ov(t)) * x * r.uniform(.96, 1.0); p = s.at(t, ph, s.vol(t, ph) * .7); d = unit(s.flow(t, ph, r.uniform(-.5, .5)) * fall + s.dir(t, ph) * out); l = long * r.uniform(.7, 1.25); s.tuft(p - d * l * sink, unit(s.dir(t, ph) + V3(0, -.2, 0)), d, l, wide * r.uniform(.8, 1.2), r.uniform(-.5, .5), v=v, tone=tone * r.uniform(.92, 1.06), kind=kind)
    def pom(s, c, axis, r, n, bump=None, kind="coil", tone=.9, tile=.05, u=(.36, .64), reg="updo", flat=1.0, end=2.75):
        """A round volume at c, open where it is tied (away from axis). -> places on it for tufts: f(k) gives (point, normal)"""
        n = n[min(s.q, len(n) - 1)]; z = unit(axis); x_ = unit(np.cross(Y_, z)); y_ = np.cross(z, x_); jit = np.random.default_rng(4).uniform(-1, 1, (n + 1, n + 1, 2)); a, b = lerp(*sheets.STRIPS[kind if kind in sheets.STRIPS else kind + "0"], u[0]), lerp(*sheets.STRIPS[kind if kind in sheets.STRIPS else kind + "0"], u[1]); I = {}
        def at(x, t): p = x * end; d = z * math.cos(p) * flat + (x_ * math.cos(t) + y_ * math.sin(t)) * math.sin(p); e = unit(d); return c + d * r * (1 - (.55 if s.q < 1 else .12) * smooth(.80, 1.0, x)) * (1 + (bump(e) if bump else 0)), e
        for i in range(n + 1):
            for j in range(n + 1): x, t = square(i, j, n); p, e = at(x, t); I[i, j] = s._v(p, s.B, n=e)
        wave = lambda v: .33 + .42 * abs((v / .42) % 2 - 1); h = 4.6 * r / n / (tile * 12)
        for i in range(n):
            for j in range(n): f = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; s._face([I[k] for k in f], [(lerp(a, b, (k[0] % 2) * .56 + .22 + .22 * jit[k][0]), wave(k[1] * h + .05 * jit[k][1])) for k in f], tone, reg=reg)
        return at
    def soft(s, line, n=(22, 0), a=1.0, long=.085, width=.075, over_=.020, tone=.95, slant=.3):
        """Fine short hair that lies over the hairline with its tips on the forehead, uneven, so that the edge is never a cut."""
        for i in range(n[min(s.q, 1)]):
            t = lerp(-a, a, (i + s.r.uniform(.2, .8)) / n[min(s.q, 1)]); y = line(t); d = s.r.uniform(.3, 1) * over_ / CROWN; P = [s.B.on_head(t + slant * k * (1 if t > 0 else -1) * .12, lerp(y + long / CROWN, y - d, k), lerp(.022, .004, smooth(0, .8, k))) for k in (0, .35, .7, 1)]; s.card(P, width, "short", round(tone * s.r.uniform(.94, 1.05), 2), fine=False)
    # ---- the finished part
    def finish(s, q):
        G = lambda f: (lambda P: sum((np.cross(P[i] - P[0], P[i + 1] - P[0]) for i in range(1, len(P) - 1)), V3(0, 0, 0)))([s.m.v[i] for i in f])
        for k, f in enumerate(s.m.f):      # from both sides visible, but the light needs to know the outside
            if np.dot(G(f), sum(s.N[i] for i in f)) < 0: s.m.f[k] = tuple(reversed(f)); s.uv[k] = s.uv[k][::-1]
        s.m.v = [np.round(p / 7 * 32767 / s.grid) * s.grid * 7 / 32767 for p in s.m.v]; N = [np.round(n * 16) / 16 for n in s.N]; s.uv = [[(round(a * 512) / 512, round(b * 256) / 256) for a, b in c] for c in s.uv]
        if s.held: tied(s.B, s.m, {i: np.round(c, 4) for i, c in s.held.items()})
        return s.m, dict(corner=s.uv, normals=N, asis=True, noao=q == 3 and s.noao, aodist=s.ao, ao=[Shade(s.m, N, s.dark, s.ao, s.deep)] if s.dark else [Deep(s.deep, s.ao)] if s.deep else (), meta=s.meta)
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
nape = lambda t, ph: smooth(1.45, 1.95, ph) * smooth(1.7, 2.5, abs(wrap(t)))      # thin volumes are thicker here: the neck fold of heavy people came through

# ---------- open curls ----------
def lumps(H, q, line, lift, ov, amp, seed=3, radial=False, nn=(None, None, 13, 7), dark=.62, k=(26, 12)):
    """Levels 2 and 3: the volume alone. Every second point of the net stands out, the ones between lie deep and dark: curls seen from afar, with an uneven outline."""
    b = H.lobes(k[q - 2], seed, .8); ov = F(ov); H.q = 1; I, P = H.shell(line, lift, n=(0, nn[q]), ov=lambda t: min(.02, ov(t)), bump=lambda d: amp * b(d), radial=radial, tone=1.0, round_=.32, reg=""); H.q = q; r = np.random.default_rng(seed)
    for (i, j), v in I.items():
        x = P[i, j][0]; up_ = (i + j) % 2
        if x < .99: p = H.m.v[v]; H.m.v[v] = p + unit(p - H.B.SC) * amp * (r.uniform(.5, 1.1) if up_ else -r.uniform(.2, .7))
        H.dark[v] = 0 if up_ else dark * r.uniform(.7, 1) * (1 if x < .99 else .5)
    for n_, f in enumerate(H.m.f):      # the edges inside the squares run from high to high point: full swellings, small pits
        if len(f) == 4 and H.dark.get(f[0], 0) > 0: H.m.f[n_] = f[1:] + f[:1]; H.uv[n_] = H.uv[n_][1:] + H.uv[n_][:1]
    H.smooth_normals(.45); plain(H); H.noao = False; H.ao = .03
def plain(H, tone=lambda c: 1.0):
    H.m.a = [(a[0], round(a[1] * tone(k), 2), a[2]) for k, a in enumerate(H.m.a)]; H.uv = [[(.02, .3)] * len(c) for c in H.uv]
def mop(H, k, rad, long, thick, turn, wild=.55, stand=(.4, 1.4), kind="curly", front=(0, 0)):
    """k curls spread over the volume, from the crown down. rad: radius, thick: share of it that is the strand, turn: length of one turn."""
    r = H.r; q = H.q
    more = [(lerp(-.92, .92, (i + R_(r, .2, .8)) / front[q]), i) for i in range(front[q])]      # the fringe
    for t, ph, x in list(H.spots(k[q], .04, 1.03)) + [(t, H.E(t) * (.74 if i % 2 else .90), .74) for t, i in more]:
        a = abs(wrap(t)); low = smooth(.70, .98, x); side = 1.05 < a < 2.05; l = R_(r, *long) * lerp(1, .62, low) * (.75 if side and x > .7 else 1); rr = rad * R_(r, .85, 1.18) * lerp(1, .85, low); l *= .74 if q and a < .6 and x > .6 else 1; P = H.lay(H._on(H.dir(t, ph), 0), H.flow(t, ph, R_(r, -wild, wild)), l, (-rr * .5, rr * .6, rr * R_(r, *stand)), 6)
        if q == 0: H.curl(P, rr * .60, rr * thick, l / (turn * R_(r, .85, 1.15)), r.uniform(0, TAU), 1 if r.random() < .5 else -1, per=6, arc=3, tone=R_(r, .90, 1.10))
        else:      # level 1: fat curls, open at the back (4 triangles a step), so that enough of them cover the volume and make the outline
            if x < .3: P = [p - unit(p - H.B.SC) * rr * .55 * min(1, k_ / 2) for k_, p in enumerate(P)]      # no handle on the crown
            n = 4; Q = spline(P, n + 1); fr = frames(Q, up=unit(Q[0] - H.B.SC)); hand = 1 if r.random() < .5 else -1; f0 = r.uniform(0, TAU); C = [Q[i] + (fr[i][2] * math.cos(f0 + hand * TAU * 1.05 * i / n) * .75 + fr[i][1] * math.sin(f0 + hand * TAU * 1.05 * i / n)) * rr * (.45 if i == 0 else .85) for i in range(n + 1)]
            H.rope(C, lambda x: rr * .74 * lerp(.8, 1, smooth(0, .25, x)) * lerp(1, .32, smooth(.5, 1, x)), n, arc=3, open_=215, kind="straight", tone=R_(r, .86, 1.14), u=(.12, .88), v=(.10, .97), cap=False)
def springs(H, places, rad, long, wide, seg=4, turns=1.4, sink=.010, tone=(.96, 1.16), fall=.012, wild=.45):
    """Single small coils that stand on the volume. places: (t, ph)"""
    r = H.r
    for i, (t, ph) in enumerate(places):
        k = R_(r, .8, 1.2); p = H._on(H.dir(t, ph), -sink); d = unit(unit(p - H.B.SC) + H.flow(t, ph) * .35 + r.normal(0, wild, 3)); H.ringlet([p, p + d * long * k * .5, p + d * long * k + V3(0, -fall, 0)], rad * k, wide, turns, r.uniform(0, TAU), 1 if i % 2 else -1, seg=seg, tone=R_(r, *tone), out=.6)
CURLY = dict(line=hairline(burn=.42, ear=.62, back=.11), lift=lambda t, ph: lerp(.076, .050, smooth(.3, 1.5, ph)) + .018 * gauss(ph - .75, .35) * smooth(1.5, .4, abs(wrap(t))), ov=lambda t: .10 * smooth(1.1, .7, abs(wrap(t))) + .05)
@coils("curly", far=lambda H, q, id: lumps(H, q, CURLY["line"], lambda t, ph: CURLY["lift"](t, ph) + .045, CURLY["ov"], .032))
def curly(H, q, id):
    """A mop of loose corkscrew curls that fall from the crown to all sides and into the forehead; ears free."""
    r = H.r; b = H.lobes(40, 4); H.shell(CURLY["line"], CURLY["lift"], n=(14, 9), ov=CURLY["ov"], bump=lambda d: .035 * b(d), kind="curly", tone=.60, tile=.10, u=(.26, .74)); H.smooth_normals(.3)
    H.cover((104, 66), (.098, .130), up=(.10, .07)[q], tilt=(.8, .5)[q], seg=(5, 3), turns=(.80, .62), hi=1.0, size=lambda t, x: lerp(1, .8, smooth(.8, 1, x)), tone=(.84, 1.12))
    fr = (13, 8)[q]; P_ = [(t, ph, x) for t, ph, x in H.spots((38, 13)[q], .10, .96, .3)] + [(lerp(-.92, .92, (i + R_(r, .2, .8)) / fr), None, .74 if i % 2 else .90) for i in range(fr)]
    for t, ph, x in P_:
        ph = H.E(t) * x if ph is None else ph; a = abs(wrap(t)); low = smooth(.70, .98, x); l = R_(r, .22, .32) * lerp(1, .66, low) * (.75 if 1.05 < a < 2.05 and x > .7 else 1); rr = (.050, .060)[q] * R_(r, .85, 1.18) * lerp(1, .85, low)
        P = H.lay(H._on(H.dir(t, ph), 0), H.flow(t, ph, R_(r, -.55, .55)), l, (-rr * .4, rr * (.8, .5)[q], rr * R_(r, *((.6, 1.5), (.4, .9))[q])), 6); tn = l / (.135 * R_(r, .88, 1.15)); H.ringlet(P, rr, .135 * .88, tn, r.uniform(0, TAU), 1 if r.random() < .5 else -1, seg=(8, 6)[q], tone=R_(r, .94, 1.14), tip=.25, out=.25, round_=.55, shade=.75)

# ---------- small coils ----------
def ball_lift(H, c, ax, least=.05, n=2.0):
    """Thickness that gives the hair the outline of an ellipsoid (n = 2) or of a rounded block (n = 5 and more) round the middle of the skull + c."""
    B = H.B
    def lift(t, ph):
        d = H.dir(t, ph)
        if n == 2.0: o = -c / ax; v = d / ax; A, Bq, C = v @ v, 2 * (o @ v), o @ o - 1; R = (-Bq + math.sqrt(max(0, Bq * Bq - 4 * A * C))) / (2 * A)
        else:
            lo, hi = .1, 1.4
            for _ in range(16): m = (lo + hi) / 2; lo, hi = (m, hi) if (np.abs((d * m - c) / ax) ** n).sum() < 1 else (lo, m)
            R = lo
        return max(least, R - B.radius(t, ph))
    return lift
def afro_shape(H):
    """Fuller at the sides and behind than in front, a little flat on top, tapering to the nape."""
    f = ball_lift(H, V3(0, .105, -.045), V3(.545, .525, .545)); return lambda t, ph: f(t, ph) * lerp(1, .50, smooth(1.55, 2.25, ph)) * lerp(1, .88, smooth(1.2, .5, abs(wrap(t))) * smooth(.7, 1.2, ph))
AFRO = dict(line=hairline(burn=.44, ear=.64, back=.14), ov=lambda t: lerp(.09, .20, smooth(.7, 1.4, abs(wrap(t)))) * smooth(2.9, 2.0, abs(wrap(t))) + .05)
@coils("afro", far=lambda H, q, id: lumps(H, q, AFRO["line"], afro_shape(H), AFRO["ov"], .030, seed=7, radial=True))
def afro(H, q, id):
    """Round and full, of many small coils that gather in soft clumps; an airy edge."""
    b = H.lobes(48, 7, .6); H.shell(AFRO["line"], afro_shape(H), n=(14, 10), ov=AFRO["ov"], bump=lambda d: .066 * b(d), radial=True, tone=.60, tile=.040, round_=.45, u=(.44, .56)); H.smooth_normals(.2); H.ao = .09
    H.scales((350, 230), (.170, .205), (.098, .118), rim=(22, 14), rima=1.15, rimr=.62); H.cover((44, 16), (.085, .110), up=.12, seg=(6, 5))
COILY = dict(line=(lambda f: lambda t: f(t) + .022 * smooth(1.02, .8, abs(wrap(t))))(hairline(burn=.46, ear=.64, back=.13)), lift=lambda t, ph: lerp(.074, .036, smooth(.5, 1.6, ph)) + .022 * nape(t, ph))
@coils("coily", far=lambda H, q, id: lumps(H, q, COILY["line"], lambda t, ph: COILY["lift"](t, ph) + .020, .03, .020, seed=5, k=(34, 14)))
def coily(H, q, id):
    """Short and close: dense little coils over the whole head, a shade higher on top."""
    b = H.lobes(80, 5, .6); H.shell(COILY["line"], COILY["lift"], n=(12, 8), ov=.03, bump=lambda d: .016 * b(d), tone=.60, tile=.034, round_=.5, u=(.44, .56)); H.smooth_normals(.2); H.ao = .07; sz = lambda t, x: lerp(1, .78, smooth(.75, 1, x))
    H.scales((230, 180), (.118, .140), (.068, .083), size=sz, rim=(32, 18), rimr=.82); H.cover((56, 16), (.060, .080), up=.12, size=sz, seg=(6, 5))
TOP = dict(line=hairline(burn=.46, ear=.64, back=.12))
def top_shape(H, more=0.0):
    f = ball_lift(H, V3(0, .02, -.030), V3(.330, .570, .392), .026, 5.5); return lambda t, ph: lerp(f(t, ph), .026, smooth(1.08, 1.62, ph)) + .030 * nape(t, ph) + more * smooth(1.5, 1.0, ph)
@coils("hightop", far=lambda H, q, id: lumps(H, q, TOP["line"], top_shape(H, .014), 0, .013, seed=8, radial=True))
def hightop(H, q, id):
    """Sides and back cut close, on top a high block of coils with a flat top and soft edges, a touch higher at the front."""
    up_ = lambda t: lerp(1.25, 1.02, smooth(.7, 1.3, abs(wrap(t)))); H.shell(TOP["line"], top_shape(H), n=(16, 12), kind="short", radial=True, tone=.92, round_=.16, flow=True, u=(.16, .84)); H.smooth_normals(.15); H.ao = .07; H.deep = lambda p: (lambda t, ph, d: .55 * smooth(.16, -.06, ph - up_(t)))(*H.B.where(p))
    H.scales((560, 380), (.112, .140), (.065, .082), most=lambda t, x, ph: ph < up_(t) + .03, rim=(22, 12), rima=.90, rimr=.78); H.cover((110, 40), (.060, .080), up=.12, tilt=.45, most=lambda t, x, ph: ph < up_(t), seg=(6, 5))

# ---------- twists, locs, plaits ----------
@coils("twists", far=lambda H, q, id: lumps(H, q, hairline(burn=.44, ear=.63, back=.12), lambda t, ph: .092, .02, .034, seed=6, dark=.55))
def twists(H, q, id):
    """Short two-strand twists that stand off the crown and fall to all sides."""
    r = H.r; H.shell(hairline(burn=.44, ear=.63, back=.12), lambda t, ph: .034 + .022 * nape(t, ph), n=(14, 9), kind="short", tone=.66, round_=.3, u=(.24, .76), flow=True, rimv=.84)
    for t, ph, x in list(H.spots((52, 40)[q], 0, .97, .3)) + [(t, H.E(t) * .46, .46) for t in ((-.60, -.22, .16, .54) if q == 0 else (-.5, 0, .5))] + [(t, H.E(t) * .80, .80) for t in ((-.74, -.40, -.05, .32, .70) if q == 0 else (-.25, .25))]:
        a = abs(wrap(t)); l = R_(r, .24, .32) * lerp(1, .72, smooth(.72, .95, x)); k = lerp(.066, .030, x) * lerp(.5, 1, smooth(0, .35, x)); P = H.lay(H._on(H.dir(t, ph), 0), H.flow(t, ph, R_(r, -.24, .24)), l, (-.012, k * .7, k, k * R_(r, .5, 1.2)), 7)
        if x > .85 and 1.15 < a < 2.0: l *= .75
        w = .043 * R_(r, .9, 1.1); m = max(6, int(l / .037)); ph0 = r.uniform(0, pi)
        H.rope(P, lambda x: w * (1.25 if x < 1 else .5) * lerp(1, .8, x), 4, arc=3, open_=235, kind="straight", u=(.10, .90), v=(.10, .70), tone=round(R_(r, .88, 1.12), 2), form=lambda x, g: (1, .20 * math.cos(pi * 4 * x + ph0)), cap=False) if q else H.rope(P, lambda x: (w * lerp(1, .74, x), w * .56 * lerp(1, .8, x)), m, arc=4, open_=360, spin=lambda x: ph0 + pi * l / .098 * x, kind="straight", u=(.10, .90), v=(.08, .70), tone=round(R_(r, .90, 1.12), 2))
    H.ao = .07; H.roots(.03, .085, .75)
def veil(s, end, lift=.040, n=(20, 12), K=(6, 4), front=None, fold=0.0, over=-.012, reg="under", tone=.6, kind="straight", top=.80, close=.6):
    """The closed back of long ropes and plaits (as the kit's curtain, with fewer points): seen only as shade between them."""
    n, K = n[min(s.q, 1)], K[min(s.q, 1)]; s.front = (lambda y: float(np.ravel(front(y))[0])) if front else (lambda y: 1.05); a0 = s.front(.40); fw = (lambda t, y: t) if over < 0 else (lambda t, y: math.copysign(pi - (pi - abs(t)) * (pi - s.front(y)) / (pi - a0), t)); a, b = [lerp(*sheets.STRIPS[kind + "0"], x) for x in (.3, .7)]; C = []
    for i in range(n + 1):
        t = wrap(lerp(a0, TAU - a0, i / n)); e_ = 1 if over < 0 else .12 + .88 * min(1, min(i, n - i) * TAU / n / .55); P = s.drop([s.B.on_head(fw(t, y), y, s.vol(fw(t, y), s.B.ph_of(fw(t, y), y)) + (over if over < 0 else lerp(-.012, over * e_, smooth(top, lerp(top, .5, .45), y)))) for y in np.linspace(top, .50, 5)], end(t), lift * lerp(.5, 1, e_) + fold * e_ * (i % 2), close); C.append([p + unit(V3(p[0], 0, p[2])) * fold * e_ * (i % 2) * (k > 0) for k, p in enumerate(spline(P, K + 1))])
    I = [[s._v(p, s.B, n=unit(V3(p[0], (p[1] - s.B.SC[1]) * .5 if p[1] > s.B.SC[1] else 0, p[2] - s.AX))) for p in c] for c in C]
    for i in range(n):
        for k in range(K): u = (a, b) if i % 2 else (b, a); g = lambda j: .06 + .66 * j / K; s._face((I[i][k], I[i + 1][k], I[i + 1][k + 1], I[i][k + 1]), [(u[0], g(k)), (u[1], g(k)), (u[1], g(k + 1)), (u[0], g(k + 1))], tone, reg=reg)
Coils.veil = veil
FARSIDES = table([(-.7, .88), (-.15, .95), (.12, 1.0), (.30, 1.0), (.46, .94), (.7, .84), (.95, .70)])
def ropes_far(H, q, end):
    """A cap for the front and over it a curtain in folds from the crown to the ends."""
    z = q - 2; end = (lambda e: lambda t: max(e(t), lerp((-.24, -.05)[z], -2, smooth(1.35, 2.0, abs(t)))))(end); H.q = 1; H.shell(hairline(), lambda t, ph: (.044, .075 + .040 * smooth(1.3, .7, abs(wrap(t))))[z], n=(0, (8, 4)[z]), ov=(0, .03)[z], roll=False, kind="straight", tone=1.0, round_=.18, reg=""); m = len(H.m.v); H.veil(lambda t: end(t) - .07 * (int(abs(t) * 7) % 2), (.055, .095)[z], n=(0, (20, 8)[z]), K=(0, (5, 4)[z]), front=FARSIDES, fold=(.034, .040)[z], reg="", tone=1.0, top=.96, close=(.55, .25)[z], over=(.036, .050)[z]); H.q = q; H.smooth_normals(.45); plain(H); H.noao = False; H.ao = .05; nk = (5, 4)[z] + 1
    dark = {tuple(np.round(p, 3)): .55 * ((i // nk + 1) % 2) * min(1, .4 + i % nk) for i, p in enumerate(H.m.v[m:])}; top = {tuple(np.round(p, 3)): .30 * (i % 2) for i, p in enumerate(H.m.v[:m])}; dark.update({k: v for k, v in top.items() if k not in dark}); H.deep = lambda p: min(((round(float(np.abs(np.array(k) - p).sum()), 4), v) for k, v in dark.items()))[1]
SIDES = table([(-.7, .95), (-.15, 1.05), (.12, 1.14), (.30, 1.14), (.46, 1.05), (.7, .98)])      # how far forward hanging hair comes beside the face
def hanging(H, c, w, end, lifts=((.022, 0), (.050, .5)), part=.0, front=4, back=.8, y=(.66, .50), wild=.06, close=.5, off=.036):
    """The lines of ropes and plaits that hang to both sides of a parting (x = part): -> (points, half width, layer, place from front 0 to back 1).
    The first `front` ones on each side start on the hairline, the one at the temple falls furthest forward: no bare edge at the forehead."""
    r = H.r; ln = hairline(); f = front / c; off_ = off
    for sd in (1, -1):
        for lay_, (lift, off) in enumerate(lifts):
            for i in range(c):
                k = min(1, (i + off) / (c - .5)); g = max(0, (k - f) / (1 - f)); t1 = sd * (lerp(1.02, 1.34, k / f) if k < f else lerp(1.34, 3.10, g ** .92)); y1 = lerp(*y, smooth(0, .25, k))
                if k < f: t0 = lerp(.86, .13, k / f); root = (sd * t0 + part * 1.5 * (k / f), ln(t0) + .024 + .03 * lay_)
                else: root = H.parting(part + sd * (.022 if not lay_ else .050) * (1 if k < back else .5), lerp(.27, -.27, g ** .95))
                P = H.over(root, (t1, y1), lift, start=-.006, rise=.12, sway=sd * .05 * (1 - k)); yield H.drop(P, end(abs(t1)) + R_(r, -wild, wild), off_ + lift * .7, close=close, curl=-.01), w * R_(r, .90, 1.10), lay_, k
def dense(P, n, k=1.45):
    """n + 1 points along P, closer together at the start, where a rope bends over the crown."""
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(P), axis=0), axis=1))]; return [V3(*[np.interp(L[-1] * (i / n) ** k, L, np.array(P)[:, c]) for c in range(3)]) for i in range(n + 1)]
length = lambda P: float(sum(np.linalg.norm(b - a) for a, b in zip(P, P[1:])))
BRAID_END, LOC_END, LOCS_END = (lambda t: lerp(-.50, -.88, smooth(1.0, 2.6, abs(t)))), (lambda t: lerp(-.44, -.92, smooth(1.0, 2.6, abs(t)))), (lambda t: lerp(.10, -.06, smooth(1.2, 2.4, abs(t))))
@coils("boxbraids", far=lambda H, q, id: (H.meta.update(noears=1), ropes_far(H, q, BRAID_END)))
def boxbraids(H, q, id):
    """Long box braids from a clean middle parting, hanging over shoulders and back; a few gold cuffs."""
    r = H.r; H.meta["noears"] = 1; H.ao = .07; w = .046 if q == 0 else .066; ln = hairline()
    H.shell(ln, lambda t, ph: .020, n=(14, 8), kind="straight", tone=.66, slit=(.013, -.3), u=(.26, .74)); veil(H, (lambda t: -.60 if abs(t) > 1.9 else -.38) if q == 0 else (lambda t: BRAID_END(t) + .05), .030, n=(20, 16), front=SIDES, close=.55, fold=0 if q == 0 else .022, tone=.60 if q == 0 else .82)
    for i, (P, rad, lay_, k) in enumerate(hanging(H, 9 if q == 0 else 8, w, lambda a: lerp(-.50, -.90, smooth(1.0, 2.6, a)), ((.022, 0), (.056, .5)) if q == 0 else ((.034, 0),), front=3, wild=.06 if q == 0 else .03)):
        L = length(P); wv = q == 0; n = int(L / ((.092 if lay_ else .105) if q == 0 else .20)); P = dense(P, n) if q else P; H.rope(P, lambda x: (rad * lerp(1.08, .74, x), rad * lerp(.85, .6, x)), n, asis=q > 0, arc=3, open_=210, kind="straight" if wv else "curly", u=(.20, .80), v=(.12, min(.72, .12 + L / (rad * 26))), weave=wv, tone=round(R_(r, .92, 1.10) * (1 if lay_ or q else .9), 2), form=(lambda x, g, n=n: (1, .13 * math.cos(pi * n * x))) if wv else None)
        if q == 0 and lay_ and i % 4 == 1: Q = spline(P, 41); j = 33 if i % 8 == 1 else 29; c = Q[j]; d = unit(Q[j + 1] - c); H.rope([c - d * .020, c + d * .020], lambda x: (rad * .98, rad * .84), 1, arc=6, open_=360, kind="straight", u=(.4, .6), v=(.4, .42), slot="metal", cap=False)
    H.soft(ln, (18, 0), .80, .06, .085, .030)
@coils("locs", "longlocs", far=lambda H, q, id: (H.meta.update(noears=1), ropes_far(H, q, LOC_END if id == "longlocs" else LOCS_END)))
def locs(H, q, id):
    """Locs: round, a little uneven, matt. The short ones fall from a side parting to the jaw, the long ones from a middle parting over shoulders and back."""
    r = H.r; long = id == "longlocs"; H.meta["noears"] = 1; H.ao = .08; w = (.052 if not long else .048) * (1 if q == 0 else 1.45); part = 0 if long else .06; ln = hairline()
    H.shell(ln, lambda t, ph: .026, n=(12, 8), kind="short", tone=.66, u=(.26, .74)); veil(H, (lambda t: LOC_END(t) + .05 if long else LOCS_END(t) + .03) if q else (lambda t: -.62 if abs(t) > 1.9 else -.36) if long else (lambda t: .10 if abs(t) < 1.9 else .02), .030, n=(20, 16), K=(6, 4) if long else (3, 3), front=SIDES, close=.55, fold=.022 if q else 0, tone=.82 if q else .60)
    end = (lambda a: lerp(-.44, -.94, smooth(1.0, 2.6, a))) if long else (lambda a: lerp(.10, -.06, smooth(1.2, 2.4, a)))
    for i, (P, rad, lay_, k) in enumerate(hanging(H, 9 if q == 0 else 8, w, end, ((.026, 0), (.066, .5)) if q == 0 else ((.036, 0),), part=part, front=3, wild=.09 if q == 0 else .03, close=.5 if long else .8, off=.036 if long else .022)):
        L = length(P); n = int(L / (.125 if q == 0 else .20)); P = dense(P, n) if q else P; s1, s2 = r.uniform(0, 9, 2); knob = lambda x: 1 + (.10 * math.sin(x * L * 21 + s1) + .07 * math.sin(x * L * 47 + s2) if q == 0 else 0); H.rope(P, lambda x: rad * knob(x) * lerp(1.0, .86, x), n, asis=q > 0, arc=4 if q == 0 else 3, open_=235, kind="curly", u=(.24, .76), v=(.12, min(.70, .12 + L / (rad * 34))), tone=round(R_(r, .86, 1.12) * (1 if lay_ or q else .92), 2))
    H.soft(ln, (18, 0), .85, .06, .085, .030)
@coils("cornrows", far=lambda H, q, id: rows_far(H, q))
def cornrows(H, q, id):
    """Eleven neat plaits close to the head, from the hairline over the crown to the nape, with bare partings between them; short ends hang at the neck."""
    r = H.r; ln = hairline(burn=.46, back=.12); H.ao = .06; B = H.B; H.vol = None
    for j in range(-5, 6):
        t0 = j * .200; a = j * .275; s_ = 1 if j > 0 else -1; P = [B.on_head(t0, ln(t0) - .004, -.006), B.on_head(t0 * 1.04, ln(t0) + .050, .006)] + [(lambda d: B.at_ph(math.atan2(d[0], d[2]), math.acos(d[1]), .022 if h > .5 else .046))(unit(V3(math.sin(a) * k, math.cos(a) * h, z))) for h, z, k in ((1, .45, .96), (1, -.05, 1.0), (1, -.62, .98), (.42, -1.0, .90))]
        t1 = pi - j * .15; P += [B.on_head(t1, .30, .058), B.on_head(t1, .15, .044)]; P = H.drop(P, -.05 - .03 * (j % 2), .040, close=.4); L = length(P); n = int(L / (.056 if q == 0 else .16)); wd = lambda x: lerp(.42, 1, smooth(0, .10, x)) * lerp(1, 1.24, smooth(.32, .50, x)) * lerp(1, .55, smooth(.78, 1, x)); H.rope(P, lambda x: (.041 * wd(x), .036 * wd(x) * lerp(.35, 1, smooth(0, .14, x))), n, arc=3, open_=190, kind="straight", weave=q == 0, u=(.22, .78), v=(.12, .74), tone=round(R_(r, .92, 1.06), 2), form=(lambda x, g, n=n: (1, .08 * math.cos(pi * n * x))) if q == 0 else None)
        if q == 0: Q = spline(P, 41); c, d = Q[38], unit(Q[39] - Q[37]); H.rope([c - d * .014, c + d * .014], .030, 1, arc=5, open_=360, u=(.4, .6), v=(.4, .42), slot="acc", cap=False)
def rows_far(H, q):
    """From afar: a close cap with ridges from front to back."""
    k = (12, 7)[q - 2]; H.q = 1; I, P = H.shell(hairline(burn=.46, back=.12), lambda t, ph: .036 if q == 2 else .066, n=(0, k), kind="straight", tone=1.0, reg=""); H.q = q; plain(H); D = {}
    for (i, j), v in I.items(): p = H.m.v[v]; H.m.v[v] = p = p + unit(p - H.B.SC) * (.012 if i % 2 else -.006) * (P[i, j][0] < .99); D[tuple(np.round(p, 3))] = 0 if i % 2 else .60
    H.smooth_normals(.5); H.noao = False; H.ao = .04; H.deep = lambda p: min(((round(float(np.abs(np.array(k) - p).sum()), 4), v) for k, v in D.items()))[1]
@coils("puffs", far=lambda H, q, id: puffs(H, q, id))
def puffs(H, q, id):
    """Hair brushed smooth to both sides of a parting and tied into two round puffs of coils high at the back of the head."""
    r = H.r; far_ = q > 1; H.q = min(q, 1); ln = hairline(burn=.44, ear=.64, back=.12); B = H.B; H.shell(ln, lambda t, ph: (.026, .036, .048, .105 + .030 * smooth(1.7, 2.5, abs(wrap(t))))[q] + .026 * nape(t, ph), n=(14, (10, 8, 4)[max(0, q - 1)]), ov=.03 if q == 3 else 0.0, roll=False, kind="short", tone=.84, slit=None if far_ else (.012, -.92), u=(.26, .74), reg="under" if not far_ else ""); H.ao = .11
    for sd in (1, -1):
        d = unit(V3(sd * .66, .74, -.10)); t, ph = math.atan2(d[0], d[2]), math.acos(d[1]); root = B.at_ph(t, ph, .03); ax = unit(d * V3(1, 1.0, 1) + V3(0, .12, -.10)); c = root + ax * .165; b1 = H.lobes(18, 11 + sd, .6); at = H.pom(c, ax, .205, (8, 6, 6, 4)[q:q + 1] or (4,), bump=lambda e: .13 * b1(e), tone=.94 if far_ else .62, tile=.04, flat=.90, end=(2.75, 2.75, 2.5, 2.15)[q])
        if not far_:
            n = (74, 44)[q]; l_, w_ = ((.128, .076), (.155, .092))[q]
            for i in range(n): p, e = at(math.sqrt((i + .5) / n) * .97, i * 2.399963); H.scale(p, e, unit(r.normal(0, 1, 3)), l_ * R_(r, .8, 1.2), w_ * R_(r, .85, 1.2), R_(r, .86, 1.12), stand=(-.10, .28), reg="updo")
            for i in range((13, 6)[q]): p, e = at(math.sqrt((i + .5) / (13, 6)[q]) * .92, i * 2.399963 + 1.2); H.whorl(p + e * .008, unit(e + r.normal(0, .28, 3)), .066 * R_(r, .85, 1.2), (6, 5)[q], 1.15, 1 if i % 2 else -1, r.uniform(0, TAU), R_(r, .92, 1.12), reg="updo")
            for i in range(11 if q == 0 else 6):      # smooth strands from the hairline to the tie
                k = i / (10 if q == 0 else 5); t0 = sd * lerp(.10, 3.02, k); a = abs(t0); y0 = ln(a) + (.03 if a < 1.05 or a > 2.1 else .04); H.card(H.over((t0, y0), root, .006, start=-.004, rise=.3, bulge=.004), .125 if q == 0 else .19, "short", round(R_(r, .92, 1.08), 2), fine=q == 0)
        sx = unit(np.cross(Y_, ax)); sy = np.cross(ax, sx)
        if q < 3: k = (10, 7, 5)[q]; R = [[H._v(root + ax * h + (sx * math.cos(TAU * i / k) + sy * math.sin(TAU * i / k)) * rr, B, n=sx * math.cos(TAU * i / k) + sy * math.sin(TAU * i / k)) for i in range(k)] for h, rr in ((-.012, .070), (.012, .082), (.036, .070))]; [H._face((a_[i], a_[(i + 1) % k], b_[(i + 1) % k], b_[i]), [(.04, .4)] * 4, 1.0 - .12 * (i % 2), slot="acc", reg="updo") for a_, b_ in zip(R, R[1:]) for i in range(k)]
    H.q = q; H.smooth_normals(.4)
    if far_: plain(H)
    else: H.soft(ln, (22, 10), .98, .07, (.085, .16)[q], .034)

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
    t, o = strands(); im = bpy.data.images.new("strands", 1024, 1024, alpha=True, float_buffer=True); im.colorspace_settings.name = "Non-Color"; px = np.ones((1024, 1024, 4), "f4"); px[..., 0] = px[..., 1] = px[..., 2] = t[::-1] * 1.15 + .42; px[..., 3] = (o[::-1] > .35); im.alpha_mode = "CHANNEL_PACKED"; im.pixels.foreach_set(px.ravel()); im.update(); mats = {}; suns = []
    def mat(k):
        if k in mats: return mats[k]
        mt = bpy.data.materials.new(str(k)); mt.use_nodes = True; nt = mt.node_tree; bs = nt.nodes["Principled BSDF"]; at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "col"; bs.inputs["Roughness"].default_value = k[1]; bs.inputs["Metallic"].default_value = k[2]; bs.inputs["Specular IOR Level"].default_value = .15 if k[0] else .5
        if k[0]:
            N_ = nt.nodes.new; tx = N_("ShaderNodeTexImage"); tx.image = im; ln_ = lambda a, b: nt.links.new(a, b); mx, m2 = N_("ShaderNodeVectorMath"), N_("ShaderNodeVectorMath"); mx.operation = "MULTIPLY"; m2.operation = "SCALE"; nr = N_("ShaderNodeAttribute"); nr.attribute_name = "nrm"; dt = N_("ShaderNodeVectorMath"); dt.operation = "DOT_PRODUCT"; ln_(nr.outputs[1], dt.inputs[0]); suns.append(dt); sp = N_("ShaderNodeSeparateXYZ"); ln_(nr.outputs[1], sp.inputs[0]); a1 = N_("ShaderNodeMath"); a1.operation = "MULTIPLY_ADD"; a1.use_clamp = True; a1.inputs[1].default_value = .92; a1.inputs[2].default_value = .08; ln_(dt.outputs[1], a1.inputs[0]); a2 = N_("ShaderNodeMath"); a2.operation = "MULTIPLY_ADD"; a2.inputs[1].default_value = .22; a2.inputs[2].default_value = .46; ln_(sp.outputs[2], a2.inputs[0]); a3 = N_("ShaderNodeMath"); a3.operation = "ADD"; ln_(a1.outputs[0], a3.inputs[0]); ln_(a2.outputs[0], a3.inputs[1])
            ln_(at.outputs[0], mx.inputs[0]); ln_(tx.outputs[0], mx.inputs[1]); ln_(mx.outputs[0], m2.inputs[0]); ln_(a3.outputs[0], m2.inputs[3]); em, tr_, mxs = N_("ShaderNodeEmission"), N_("ShaderNodeBsdfTransparent"), N_("ShaderNodeMixShader"); ln_(m2.outputs[0], em.inputs[0]); ln_(tx.outputs[1], mxs.inputs[0]); ln_(tr_.outputs[0], mxs.inputs[1]); ln_(em.outputs[0], mxs.inputs[2]); ln_(mxs.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
        else: nt.links.new(at.outputs[0], bs.inputs["Base Color"])
        mats[k] = mt; return mt
    def draw(P, m, cols, kw, card, q=0):
        me = bpy.data.meshes.new("p"); me.from_pydata([(p[0], -p[2], p[1]) for p in P], [], [list(f) for f in m.f]); ca = me.color_attributes.new("col", "FLOAT_COLOR", "CORNER"); buf = np.ones((len(me.loops), 4), "f4"); keys, li = {}, 0; mt_ = kw.get("meta", {}).get("mats", {}); N = kw.get("normals"); A = bake_ao(m, np.asarray(N) if N is not None else m.normals(), kw.get("ao", ()), dist=kw.get("aodist", .7)) if kw and not kw.get("noao") else np.ones(len(m.v)); UVS = kw.get("corner") if card else None; uv = me.uv_layers.new() if card else None; ub = np.zeros((len(me.loops), 2), "f4")
        for i, (f, a) in enumerate(zip(m.f, m.a)):
            c = lin(cols.get(a[0], "#ff00ff")) * a[1]; buf[li:li + len(f), :3] = c[None] * A[list(f)][:, None]
            if UVS: ub[li:li + len(f)] = [(x, 1 - y) for x, y in UVS[i]]
            li += len(f); s = mt_.get(a[0]) or SLOT[a[0]]; k = (card, .55 if card else s[1], 0 if card else s[2] if len(s) > 2 else SLOT[a[0]][2])
            if k not in keys: keys[k] = len(me.materials); me.materials.append(mat(k))
            me.polygons[i].material_index = keys[k]
        ca.data.foreach_set("color", buf.ravel()); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); uv and uv.data.foreach_set("uv", ub.ravel())
        if card: na = me.attributes.new("nrm", "FLOAT_VECTOR", "POINT"); na.data.foreach_set("vector", np.array([(n[0], -n[2], n[1]) for n in np.asarray(N, float)], "f4").ravel())
        if N is not None: me.normals_split_custom_set_from_vertices([(n[0], -n[2], n[1]) for n in np.asarray(N, float)])
        ob = bpy.data.objects.new("p", me); bpy.context.collection.objects.link(ob); return ob
    PAL = dict(top="#C9BBA4", top2="#A89A84", button="#EFE9DC", metal=opt.get("metal", "#E8B437"), acc=opt.get("acc", "#E0457F"), eye="#F4F0EA", dark="#3A3340", black="#26232B", white="#FBF8F1", bottom="#46597A", wood="#B9854F", yellow="#F2C230", green="#3B8F55", cream="#F6EBD2", steel="#AEB6C2", gold="#E8B437", glass="#DDEBF2", red="#C93A3A", blue="#2F6BD0", leather="#8C5A34", frame="#3A2A5A", hat="#3BA55D", hat2="#6BC58D", skin="")
    sheet = np.ones((H_ * len(want), W_ * len(who) * len(turns) * len(Q), 4), "f4"); tmp = os.path.join(OUT, "_c.png"); os.makedirs(OUT, exist_ok=True); near = opt.get("near", "head")
    for ri, row in enumerate(want):
        ci = 0
        for q in Q:
            for w in who:
                skin, hc, face = LOOKS[w]; hc = "#" + opt["hair"] if "hair" in opt else hc; mix = WHO[w]; cols = {**PAL, "skin": skin, "hair": hc}; ps = row.split("+") + ["top:" + opt.get("top", "shirt")]; noears = any(part_(n, q)[1].get("meta", {}).get("noears") for n in ps); hide = {z for n in ps for z in part_(n, q)[1].get("meta", {}).get("hide", ())}; b = B.as_mesh([z for z in ZONES if z not in hide]); zn = [z for z in B.zone if z not in hide]; rg = [r for r, z in zip(B.reg, B.zone) if z not in hide]
                b.a = [("bottom" if z[:5] in ("thigh", "shinA") or z == "hips" else "top", 1, r) if z in ("collar", "chest", "belly", "hips", "uparmA", "uparmB", "forearmA", "thighA", "thighB") else ("eye" if B.slot[f[0]] == "eye" and np.linalg.norm(np.array(B.V[list(f)].mean(axis=0))[:2] - (math.copysign(.126, B.V[f[0]][0]), 5.59)) > .030 else "black" if B.slot[f[0]] == "eye" else "skin", 1.0, r) for f, z, r in zip(b.f, zn, rg)]
                b.f, b.a = zip(*[(f, a) for f, a in zip(b.f, b.a) if a[2] != "ear" or (not noears and B.near(B.V[list(f)].mean(axis=0), ("head",))[2] > .006)]); V_ = lambda P, Wt: B.shaped(P, Wt, mix, face); obs = [draw(V_(b.v, b.w), b, cols, {}, False)]
                for n in ps: m, kw = part_(n, q); obs.append(draw(V_(np.array(m.v), m.w), m, cols, kw, bool(kw.get("meta", {}).get("card")) and q < 2))
                hd = V_(np.array([B.SC]), [W(head=1)])[0]; tgt, wide = {"head": (hd + V3(0, float(opt.get("lift", .02)), 0), 1.55), "bust": (hd + V3(0, -.22 + float(opt.get("lift", 0)), 0), 2.2), "far": (V3(0, hd[1] * .55, 0), hd[1] * 1.3), "neck": (V3(0, up(4.75) + float(opt.get("lift", 0)), .05), 1.1), "ear": (hd + V3(.40, -.17, 0), .62)}[near]; wide *= float(opt.get("zoom", 1)); dist = 6.0; cam.angle = 2 * math.atan(wide / 2 / dist * max(W_ / H_, 1))
                for tr in turns:
                    r, el = math.radians(tr), math.radians(up_); d = V3(math.sin(r) * math.cos(el), math.sin(el), math.cos(r) * math.cos(el)); e = tgt + d * dist; x = unit(np.cross(V3(0, 1, 0), d)); y = np.cross(d, x); Bx = lambda v: (v[0], -v[2], v[1]); co.matrix_world = Matrix([[Bx(x)[i], Bx(y)[i], Bx(d)[i], Bx(e)[i]] for i in range(3)] + [[0, 0, 0, 1]]); ro = (r if abs(tr) > 100 else 0); so.rotation_euler = (math.radians(48), 0, math.radians(38) + ro); L_ = V3(math.sin(math.radians(48)) * math.sin(math.radians(38) + ro), -math.sin(math.radians(48)) * math.cos(math.radians(38) + ro), math.cos(math.radians(48))); [setattr(n_.inputs[1], 'default_value', tuple(L_)) for n_ in suns]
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
