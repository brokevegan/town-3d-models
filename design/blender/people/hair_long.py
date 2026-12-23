# Town people: long and tied hair (shoulder wavy long longbangs sweptlong longcurly halfup pony highpony bun messybun bunlow manbun spacebuns
# braid braids crownbraid pigtails).
#   How it works: 1. a FLOW says how the hair is combed: a net of guide lines from the root to the end (H.down = from a parting, H.gather = pulled
#   to one place, H.fringe, H.tail, H.knob).  2. H.sheet lays a closed surface on the flow (the body of the hair, all levels of detail).
#   3. H.lock lays single thick locks on it, arched and pointed, given in the coordinates of the flow: they can never leave it or cut through it.
#   Levels 2 and 3 are the same flows with fewer points and without locks, so the outline is the same.
#   python design/blender/any.py --online design/blender/people/hair_long.py view shoulder bun q=0      quick pictures without the app (out/view-hl-*.png)
import sys, os, time
T0 = time.time()
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from hair import *
AX = Hair.AX
def dr(t, ph): return V3(math.sin(ph) * math.sin(t), math.cos(ph), math.sin(ph) * math.cos(t))
def tp_of(u): return math.atan2(u[0], u[2]), math.acos(max(-1.0, min(1.0, float(u[1]))))
def angle(u, v): return math.acos(max(-1.0, min(1.0, float(np.dot(u, v)))))
def sl(u, v, k): w = angle(u, v); return unit(u * math.sin((1 - k) * w) + v * math.sin(k * w)) if .02 < w < 3.1 else unit(lerp(u, v, k))
def even(P, n): P = np.array(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; x = np.linspace(0, L[-1], n); return np.column_stack([np.interp(x, L, P[:, c]) for c in range(3)])
def soften(G, n, closed): # neighbours share their way, roots stay where they are
    for _ in range(n):
        if closed: G[:, 1:] = (np.roll(G, 1, 0)[:, 1:] + 2 * G[:, 1:] + np.roll(G, -1, 0)[:, 1:]) / 4
        else: G[1:-1, 1:] = (G[:-2, 1:] + 2 * G[1:-1, 1:] + G[2:, 1:]) / 4
    return G
# where the columns of a surface run, per level: round the hairline (one side, dense at temple and ear) and from the parting to the back
RING = ([0, .16, .32, .48, .64, .78, .90, .98, 1.05, 1.12, 1.18, 1.24, 1.36, 1.55, 1.76, 1.90, 2.02, 2.16, 2.34, 2.56, 2.84, pi], [0, .32, .64, .90, 1.05, 1.18, 1.36, 1.76, 2.02, 2.34, 2.84, pi], [0, .48, .90, 1.05, 1.24, 1.76, 2.16, pi], [0, .64, 1.05, 1.55, 2.16, pi])
COMB = ([0, .04, .09, .15, .22, .30, .38, .47, .56, .66, .77, .88, 1], [0, .09, .22, .38, .56, .77, 1], [0, .09, .22, .38, .56, .77, 1], [0, .22, .56, 1])

class Flow:
    """Guide lines side by side: G[i][j] = guide i, row j from root to end; N = away from the head. a counts guides, v goes from 0 (root) to 1 (end)."""
    def __init__(s, G, out=None, N=None, closed=False):
        s.G = G = np.array(G, float); s.n, s.m = G.shape[:2]; s.closed = closed
        A = np.roll(G, -1, 0) - np.roll(G, 1, 0) if closed else np.gradient(G, axis=0); R = np.gradient(G, axis=1)
        if N is None:
            O = np.array([[out(p) for p in g] for g in G]); C = np.cross(R, A); l = np.linalg.norm(C, axis=2, keepdims=True); C = np.where(l > 1e-8, C / np.maximum(l, 1e-12), O); C = np.where((C * O).sum(axis=2, keepdims=True) < 0, -C, C); f = np.clip(np.linalg.norm(A, axis=2, keepdims=True) / .03, 0, 1) * .85; N = C * f + O * (1 - f)
            for _ in range(2):
                P = N.copy(); N[:, 1:-1] += (P[:, :-2] + P[:, 2:]) * .5
                if closed: N += (np.roll(P, 1, 0) + np.roll(P, -1, 0)) * .5
                else: N[1:-1] += (P[:-2] + P[2:]) * .5
        s.N = np.array(N, float); s.N /= np.maximum(np.linalg.norm(s.N, axis=2, keepdims=True), 1e-9); s.long = np.linalg.norm(np.diff(G, axis=1), axis=2).sum(axis=1)
    def at(s, a, v):
        a = a % s.n if s.closed else min(max(a, 0), s.n - 1.00001); x = min(max(v, 0), 1) * (s.m - 1); i, j = int(a), min(int(x), s.m - 2); u, w = a - i, x - j; k = (i + 1) % s.n; f = lambda M: (M[i, j] * (1 - w) + M[i, j + 1] * w) * (1 - u) + (M[k, j] * (1 - w) + M[k, j + 1] * w) * u
        p = f(s.G); return (p + (lerp(s.G[i, -1] - s.G[i, -2], s.G[k, -1] - s.G[k, -2], u) * (v - 1) * (s.m - 1) if v > 1 else 0)), unit(f(s.N))
    def spread(s, n, v=.5, lo=0.0, hi=1.0, phase=.5):
        """n places at equal distances across the flow, measured at height v."""
        c = min(s.m - 1, int(v * (s.m - 1))); X = s.G[:, c]; X = np.vstack([X, X[:1]]) if s.closed else X; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; return [float(np.interp(lerp(lo, hi, (i + phase) / n) * L[-1], L, np.arange(len(L)))) for i in range(n)]
    def waved(s, side, off, turns, phase, start=.18):
        """The same hair in waves: side and off = how far they go sideways and off the head, phase(i) for guide i."""
        G = s.G.copy(); T = np.gradient(s.G, axis=1); T /= np.maximum(np.linalg.norm(T, axis=2, keepdims=True), 1e-9); S = np.cross(s.N, T); v = np.linspace(0, 1, s.m); k = np.clip((v - start * .4) / start, 0, 1) ** 1.5
        for i in range(s.n): q = 2 * pi * turns * v + phase(i); G[i] += S[i] * (side * k * np.sin(q))[:, None] + s.N[i] * (off * k * np.cos(q))[:, None]
        return Flow(G, N=s.N, closed=s.closed)

class Long(Hair):
    def __init__(s, B, q, seed=1): super().__init__(B, q, seed); s.ln = hairline(); s.nrm = s.N; s.vol = lambda t, ph: .05
    def out(s, p): return unit(V3(p[0], (p[1] - s.B.SC[1]) * smooth(-.15, .20, p[1] - s.B.SC[1]), p[2] - lerp(AX, s.B.SC[2], smooth(-.1, .2, p[1] - s.B.SC[1]))))
    def wt(s, p, sway=0.0):
        """What lies on the shoulders stays there when the head turns; `sway`: the part that swings after the head."""
        y = p[1] - CHIN; k = .70 * smooth(.02, -.36, y) + .25 * smooth(-.28, -.80, y); n = k * .45 * smooth(-.75, -.30, y); t = sway * smooth(.02, -.50, y); w = np.round(np.array([k, n, t]) * 32) / 32; k, n, t = w; return W(head=(1 - k) * (1 - t), neck=n * (1 - t), chest=(k - n) * (1 - t), tail=t)
    def pt(s, p, n, w=None): s.N.append(unit(n)); return s.m.vert(p, s.wt(p, .22) if w is None else w(p) if callable(w) else w)
    # ---------- laying hair on a flow
    def sheet(s, F, A, rows, d=-.010, end=1.0, v0=0.0, tone=.92, reg="under", kind="straight", wt=None, edge=0.0, bend=1.0, uv=(.11, .72), slot="hair", inside=False):
        """The closed surface. A: which guides; rows: how many; d: height over the flow (number or f(v)); edge: its open sides are rolled in by this much."""
        fd = d if callable(d) else (lambda v: d); a, b = s._strip(kind); a, b = lerp(a, b, .27), lerp(a, b, .73); V = [v0 + (end - v0) * (j / (rows - 1)) ** bend for j in range(rows)]; I = []; cols = [(x, 0) for x in A]
        if edge: cols = [(A[0], 1)] + cols + [(A[-1], -1)]
        for i, (x, e) in enumerate(cols):
            col = []
            for v in V:
                p, n = F.at(x, v); d_ = fd(v)
                if e: p2, _ = F.at(x + e * .6, v); sd = unit(p2 - p) if np.linalg.norm(p2 - p) > 1e-4 else V3(0, 0, 0); k = smooth(0, .12, v); p = p + sd * edge * .30 * k; d_ = lerp(d_, d_ - edge, k); n = unit(n * .2 - sd)
                col.append(s.pt(p + n * d_ if not e else p + F.at(x, v)[1] * d_, -n if inside else n, wt))
            I.append(col)
        n = len(cols)
        for i in range(n if F.closed else n - 1):
            k = (i + 1) % n; u = (a, b) if i % 2 else (b, a)
            for j in range(rows - 1):
                f = [I[i][j], I[k][j], I[k][j + 1], I[i][j + 1]]; g = lambda y: lerp(uv[0], uv[1], y / (rows - 1)); c = [(u[0], g(j)), (u[1], g(j)), (u[1], g(j + 1)), (u[0], g(j + 1))]; s._face(f, c, slot, tone, reg)
        return I
    def _face(s, f, c, slot, tone, reg):
        P = [s.m.v[i] for i in f]; g = np.cross(P[2] - P[0], P[-1] - P[1]) if len(f) == 4 else np.cross(P[1] - P[0], P[2] - P[0])
        if np.linalg.norm(g) < 1e-9: return
        if np.dot(g, sum(s.N[i] for i in f)) < 0: f, c = f[::-1], c[::-1]
        s.m.face(f, slot=slot, tone=tone, reg=reg); s.uv.append(c)
    def ribbon(s, C, N, w, h=.17, tone=1.0, kind="straight", reg="", uv=(.11, .77), slot="hair", tip=True, root=False, wt=None, tilt=.85):
        """One thick lock along the points C (N: outward there): arched across, pointed at the end. w(r): width from root 0 to tip 1; h: height of the arch per width."""
        n = len(C); a, b = s._strip(kind); a, b = lerp(a, b, .24), lerp(a, b, .76); a, b = (b, a) if s.r.random() < .5 else (a, b); R = []; w = F(w); h = F(h)
        for i in range(n):
            r = i / (n - 1); t = unit(C[min(i + 1, n - 1)] - C[max(i - 1, 0)]); sd = np.cross(N[i], t); sd = unit(sd) if np.linalg.norm(sd) > 1e-4 else V3(1, 0, 0); nn = unit(np.cross(t, sd)); v = lerp(uv[0], uv[1], r); ww = w(r)
            if (tip and i == n - 1) or (root and i == 0): R.append([(s.pt(C[i], nn, wt), ((a + b) / 2, v))]); continue
            R.append([(s.pt(C[i] - sd * ww / 2 - nn * h(r) * ww, nn - sd * tilt, wt), (a, v)), (s.pt(C[i], nn, wt), ((a + b) / 2, v)), (s.pt(C[i] + sd * ww / 2 - nn * h(r) * ww, nn + sd * tilt, wt), (b, v))])
        for x, y in zip(R, R[1:]):
            for k in range(2):
                q = [x[0], y[k], y[k + 1]] if len(x) == 1 else [x[k], y[0], x[k + 1]] if len(y) == 1 else [x[k], y[k], y[k + 1], x[k + 1]]
                s._face([i for i, _ in q], [c for _, c in q], slot, tone, reg)
    def lock(s, F_, a, v0, v1, w, lift=(0, .016, .012), lean=0.0, rows=8, wave=None, h=.17, tone=None, shape=(.45, 1, .92, .55), far=False, **k):
        """A lock on a flow, from height v0 to v1 (over 1: longer than the sheet) at guide a. lean: how many guides it drifts to the side; wave(r) -> (sideways, off the head)."""
        if s.q > 1 and not far: return
        n = rows if s.q == 0 else max(4, int(rows * .55 + .5)); C, N = [], []
        for i in range(n): r = i / (n - 1); p, nn = F_.at(a + lean * smooth(0, 1, r), lerp(v0, v1, r)); C.append(p + nn * float(np.interp(r, np.linspace(0, 1, len(lift)), lift))); N.append(nn)
        if wave:
            D = [unit(np.cross(N[i], unit(C[min(i + 1, n - 1)] - C[max(i - 1, 0)]))) for i in range(n)]
            for i in range(n): x, y = wave(i / (n - 1)); C[i] = C[i] + D[i] * x + N[i] * y
        g = np.linspace(0, 1, len(shape)); wd = (lambda r: w(r)) if callable(w) else (lambda r: w * float(np.interp(r, g, shape))); s.ribbon(C, N, wd, h, tone=s.r.uniform(.93, 1.05) if tone is None else tone * s.r.uniform(.97, 1.03), **k)
    def free(s, P, w, rows=7, face=None, h=.2, tone=None, far=False, **k):
        """A lock along any points; it looks away from the head."""
        if s.q > 1 and not far: return
        C = spline(P, rows if s.q == 0 else max(4, int(rows * .6 + .5))); N = [s.out(p) if face is None else np.array(face, float) for p in C]; s.ribbon(C, N, w if callable(w) else (lambda r: w * float(np.interp(r, (0, .3, .65, 1), (.45, 1, .9, .4)))), h, tone=s.r.uniform(.95, 1.05) if tone is None else tone, **k)
    # ---------- flows
    def hang(s, P, end, ang, lift=.05, body=.105, close=.35, flare=0.0, curl=0.0, step=.06):
        """Goes on from the last point of P and falls to `end` (body units above the chin), round neck, shoulders and back. ang(y): its place round the body; curl: how far the ends turn in (minus: flick out)."""
        p = P[-1]; r0, y0 = math.hypot(p[0], p[2] - AX), p[1] - CHIN; Y = list(np.arange(y0 - step, end + step * .5, -step)) + [end]; A = [ang(y) for y in Y]; low = [s.around(a, y) + lerp(lift, body, smooth(.08, -.10, y)) for a, y in zip(A, Y)]
        R = [r0] + [max(b, lerp(r0, min(r0, b), close * smooth(0, .60, y0 - y)) + flare * smooth(.25, min(-.05, end), y)) for b, y in zip(low, Y)]
        for _ in range(4): R = [R[0]] + [max(low[i - 1] - .012, (R[i - 1] + 2 * R[i] + R[min(i + 1, len(R) - 1)]) / 4) for i in range(1, len(R))]
        n = len(Y); R = [r - curl * smooth(.55, 1, (i + 1) / n) ** 1.5 for i, r in enumerate(R[1:])]; return list(P) + [V3(math.sin(a) * r, CHIN + y, AX + math.cos(a) * r) for a, y, r in zip(A, Y, R)]
    def down(s, end, vol, front, part=0.0, t0=(.92, .92), y1=(.66, .50), sag=(0, 0), bump=(0, 0), split=None, crown=.40, M=30, soft=2, turn=None, **k):
        """Hair that falls from a parting to both sides. part: angle of the parting at the hairline; t0: how far in front the hair passes the temple (its left, right); sag: how low it swings over the forehead;
        bump: height next to the parting; end(side, g): length, front(side, y): front edge beside the face as an angle; g = 0 at that edge, 1 at the back. split: long hair parts at the shoulders."""
        B = s.B; s.vol = vol; U0 = dr(part, B.ph_of(part, s.ln(part) - .006)); U1 = dr(pi, crown); s.K = K = COMB[0]; G = []
        for sd, ks in ((1, K), (-1, K[-2::-1])):
            x = 0 if sd > 0 else 1; a00 = None
            for k_, probe in [(0, True)] + [(k_, False) for k_ in ks]:      # first measured only: the front edge of this side
                U = sl(U0, U1, k_ ** .9); V = unit(B.on_head(sd * lerp(t0[x], pi - .0005, k_ ** .85), lerp(*y1, smooth(0, .22, k_))) - B.SC); w = angle(U, V) * .42; P = []
                for i in range(15): r = i / 14; q = sl(U, V, r); q = unit(q - V3(0, sag[x] * math.sin(pi * r) * (1 - smooth(0, .30, k_)), 0)); t, ph = tp_of(q); P.append(B.at_ph(t, ph, lerp(-.006, vol(t, ph), smooth(0, .11 / max(w, .11), r)) + bump[x] * smooth(0, .12, r * w) * smooth(.34, .10, r * w) * (1 - smooth(.25, .75, k_))))
                p = P[-1]; a0 = abs(math.atan2(p[0], p[2] - AX)); a0 = pi if k_ == 1 else a0; a00 = a0 if probe else a00
                if probe: continue
                g = max(0, min(1, (a0 - a00) / (pi - a00))); y0 = p[1] - CHIN
                def ang(y):
                    f = g
                    if split: b = smooth(.05, -.40, y); f = lerp(g, g * split[1] / split[0] if g < split[0] else lerp(split[2], 1, (g - split[0]) / (1 - split[0])), b)
                    a = lerp(front(sd, y), pi, f); a = lerp(a0, a, smooth(y0, y0 - .22, y)); return sd * (a + (turn(sd, g, y) if turn else 0))
                G.append(even(s.hang(P, end(sd, g), ang, **k), M))
        n = len(K); s.comb = lambda q: [K.index(x) for x in COMB[q]] + [2 * (n - 1) - K.index(x) for x in COMB[q][-2::-1]]; return Flow(soften(np.array(G), soft, False), s.out)
    def body(s, F_, rows=(9, 6, 7, 4), edge=.045, tone=.92, lining=None, kind="straight", **k):
        """The closed surface of hair that hangs: comb columns, front edges rolled in, the slit of the parting closed. lining: from which height on the inside is dark."""
        q = s.q; A = s.comb(q); I = s.sheet(F_, A, rows[q], d=(-.010, -.008, .010, .014)[q], tone=tone, edge=edge, kind=kind, **k)
        if lining is not None and q < 2: s.sheet(F_, A[1:-1:2] if q == 0 else A[1:-1], 4 if q == 0 else 3, d=-.045, v0=lining, end=.97, tone=.55, inside=True, reg="body")
        return I
    def ring(s, q): return [RING[0].index(x) for x in RING[q]] + [2 * len(RING[0]) - 2 - RING[0].index(x) for x in RING[q][-2:0:-1]]
    def gather(s, to, vol, half=0, cut=.06, up_=.045, M=16, soft=2, above=.014, root=-.004):
        """Hair pulled from the hairline to one place on the head, to = (t, ph). half = 1 / -1: only the left / right half, from the hairline and from the parting in the middle."""
        B, ln = s.B, s.ln; s.vol = vol; V = dr(*to); T = RING[0]; hl = lambda t: (t, B.ph_of(t, ln(t) - .002))
        if half: a, b = hl(pi)[1], hl(0)[1]; back = [(pi, lerp(a, .12, i / 8)) for i in range(1, 9)] + [(0, lerp(.02, b, i / 6)) for i in range(0, 6)]; R = [hl(half * t) for t in T] + [(half * (pi - .004) if t else half * .004, ph) for t, ph in back]; R = R
        else: R = [hl(t) for t in T] + [hl(-t) for t in T[-2:0:-1]]
        G = []; RR = B.radius(*to)
        for t, ph in R:
            U = dr(t, ph); w = angle(U, V); e = max(.55, 1 - cut / max(RR * w, .01)); P = []
            for i in range(M):
                r = i / (M - 1); q = sl(U, V, r * e); t_, p_ = tp_of(q); y = (B.SC[1] + math.cos(p_) * B.radius(t_, p_) - CHIN) / CROWN
                if i and .9 < abs(t_) < 2.6 and y < ln(t_) + above: p_ = B.ph_of(t_, ln(t_) + above * smooth(0, .3, r))
                P.append(B.at_ph(t_, p_, lerp(root, vol(t_, p_), smooth(0, .17 / max(w * RR, .17), r)) + up_ * smooth(.72, 1, r) ** 2))
            G.append(P)
        s.half = half; F_ = Flow(soften(np.array(G), soft, True), lambda p: unit(p - B.SC), closed=True); s.nr = len(T); return F_
    def crown(s, F_, rows=(7, 4, 5, 3), tone=.92, **k):
        """The closed surface of hair that is pulled up."""
        q, n = s.q, s.nr; A = s.ring(q) if not s.half else [RING[0].index(x) for x in RING[q]] + [n + i for i in ((0, 2, 4, 6, 7, 8, 10, 12), (2, 5, 8, 11), (3, 7, 11), (3, 9))[q]]; return s.sheet(F_, A, rows[q], d=(-.010, -.008, .006, .010)[q], tone=tone, **k)
    def fringe(s, t=.82, y=lambda t: .615, back=.42, squeeze=.60, off=.034, shift=lambda t: 0, M=10, n=13, lift=.012):
        """Hair that falls over the forehead: from a little behind the hairline to the height y(t) over the brows."""
        B = s.B; G = []
        for x in np.linspace(-t, t, n) if not isinstance(t, tuple) else np.linspace(*t, n):
            U = dr(x * squeeze, max(.05, B.ph_of(x * squeeze, s.ln(x * squeeze)) - back)); V = unit(B.on_head(x + shift(x), y(x)) - B.SC); P = []
            for i in range(M): r = i / (M - 1); q = sl(U, V, r); a, ph = tp_of(q); P.append(B.at_ph(a, ph, lerp(s.vol(a, ph) + lerp(-.016, lift, smooth(0, .3, r)), off, smooth(.35, 1, r))))
            G.append(P)
        return Flow(soften(np.array(G), 1, False), lambda p: unit(p - B.SC))
    def tail(s, P, rad, n=16, M=16, flat=1.0, up_=V3(0, 0, 1), twist=0.0):
        """A bundle of hair along the points P, rad(v): its radius; flat: how thick it is against its width."""
        P = spline(P, M); fr = frames(P, up_); G, N = np.zeros((n, M, 3)), np.zeros((n, M, 3))
        for j in range(n):
            for i in range(M): v = i / (M - 1); q = 2 * pi * j / n + twist * v; _, x, y = fr[i]; e = x * math.cos(q) + y * math.sin(q) * flat; G[j, i] = P[i] + e * rad(v); N[j, i] = unit(x * math.cos(q) * flat + y * math.sin(q))
        F_ = Flow(G, N=N, closed=True); F_.P, F_.fr = P, fr; return F_
    def swing(s, F_, start=.0, full=.45, most=1.0):
        """Weights for a bundle that hangs from the head and swings with it."""
        P = np.array(F_.P); m = len(P)
        def w(p): v = float(np.argmin(np.linalg.norm(P - p, axis=1))) / (m - 1); k = round(most * smooth(start, full, v) * 32) / 32; return W(head=1 - k, tail=k)
        return w
    def bundle(s, F_, locks=16, w=.10, wt=None, reg="", rows=(7, 5, 5, 4), cols=(12, 8, 6, 4), ends=(.84, 1.08), lift=(-.004, .014, .012), start=(0, .12), tone=None, seed_lean=.8, wave=None, kind="straight", lrows=7, base=.90):
        """Surface and locks of a tail."""
        q = s.q; s.sheet(F_, [F_.n * i / cols[q] for i in range(cols[q])], rows[q], d=(-.012, -.010, .008, .012)[q], end=(.93, .95, 1.0, 1.0)[q], tone=base, reg=reg or "body", wt=wt, kind=kind)
        if q > 1: return
        m = locks if q == 0 else max(5, int(locks * .5)); k_ = 1 if q == 0 else 1.5
        for i in range(m): a = F_.n * (i + s.r.uniform(-.2, .2)) / m; s.lock(F_, a, s.r.uniform(*start), s.r.uniform(*ends), w * k_ * s.r.uniform(.9, 1.15), lift, lean=s.r.uniform(-seed_lean, seed_lean), rows=lrows, reg=reg, wt=wt, tone=tone, wave=wave, kind=kind)
    def band(s, c, ax, R, r, slot="acc", wt=None, reg="", flat=1.0, x=None):
        """A hair tie: a soft ring round the direction ax."""
        n, m = ((12, 5), (8, 4), (5, 3), (0, 0))[s.q]
        if not n: return
        ax = unit(np.array(ax, float)); x = unit(np.cross(ax, V3(1, 0, 0) if abs(ax[0]) < .7 else V3(0, 0, 1))) if x is None else unit(x - ax * np.dot(x, ax)); y = np.cross(ax, x); u0, u1 = sheets.STRIPS["straight1"]; I = []; uv_ = ((u0 + u1) / 2, .4)
        for i in range(n):
            q = 2 * pi * i / n; e = x * math.cos(q) + y * math.sin(q) * flat; o = c + e * R; I.append([s.pt(o + unit(e) * r * math.cos(p) + ax * r * 1.25 * math.sin(p), unit(e) * math.cos(p) + ax * math.sin(p), wt) for p in [2 * pi * j / m for j in range(m)]])
        for i in range(n):
            for j in range(m): f = [I[i][j], I[(i + 1) % n][j], I[(i + 1) % n][(j + 1) % m], I[i][(j + 1) % m]]; s._face(f, [uv_] * 4, slot, 1.0, reg)
    def knob(s, c, ax, R, tall=.82, turns=2.1, w=.62, reg="updo", wt=None, strands=2, messy=0.0, spin=0.0, flat=None):
        """A bun: a rounded core and thick strands wound round it into its middle. ax: away from the head."""
        ax = unit(np.array(ax, float)); x = unit(np.cross(ax, V3(0, 0, 1) if abs(ax[2]) < .8 else V3(1, 0, 0))); y = np.cross(ax, x); n, M = 16, 12; G, N = np.zeros((n, M, 3)), np.zeros((n, M, 3)); rng_ = np.random.default_rng(5); bl = [1 + messy * rng_.uniform(-.5, .5) for _ in range(n)]; bl = [(bl[i - 1] + bl[i] + bl[(i + 1) % n]) / 3 for i in range(n)]
        P = lambda q, p, k=1.0: (c + (x * math.cos(q) + y * math.sin(q)) * R * k * math.sin(p) + ax * R * tall * k * -math.cos(p), unit((x * math.cos(q) + y * math.sin(q)) * math.sin(p) * tall - ax * math.cos(p)))
        for i in range(n):
            for j in range(M): G[i, j], N[i, j] = P(2 * pi * i / n, pi * lerp(.10, .985, j / (M - 1)), bl[i])
        F_ = Flow(G, N=N, closed=True); q = s.q; cols, rows = ((10, 6), (8, 5), (7, 5), (5, 4))[q]; s.sheet(F_, [n * i / cols for i in range(cols)], rows, d=(-.014, -.010, .012, .014)[q], tone=.84, reg=reg, wt=wt)
        if q > 1: return F_
        for k in range(strands):
            m = int(turns * (9 if q == 0 else 6)) + 2; C, Q = [], []
            for i in range(m): r = i / (m - 1); th = spin + 2 * pi * (turns * r + k / strands); ph = pi * lerp(.40, .93, r ** .85); p, nn = P(th, ph, 1 + messy * .22 * math.sin(3 * th + k)); C.append(p + nn * .012); Q.append(nn)
            s.ribbon(C, Q, lambda r: R * w * float(np.interp(r, (0, .12, .6, 1), (.35, 1, .82, .35))), h=.20, tone=s.r.uniform(.96, 1.05), reg=reg, wt=wt, root=True, uv=(.12, .70))
        return F_
    def plait(s, P, N, w, n=14, reg="", wt=None, end=1.0, thick=.40):
        """A three-strand braid along the points P (N(p): its outer side), w(v): its width. Every visible piece comes from the outside and dives under the next one in the middle."""
        P = spline(P, 40); T = [unit(P[min(i + 1, 39)] - P[max(i - 1, 0)]) for i in range(40)]; NN = [unit(N(p) - t * np.dot(N(p), t)) for p, t in zip(P, T)]; L = sum(np.linalg.norm(P[i + 1] - P[i]) for i in range(39)); w = F(w)
        def at(v): x = min(max(v, 0), 1) * 39; i = min(int(x), 38); u = x - i; p = lerp(P[i], P[i + 1], u) + T[i] * max(0, v - 1) * L; t = unit(lerp(T[i], T[i + 1], u)); n_ = unit(lerp(NN[i], NN[i + 1], u)); return p, unit(np.cross(t, n_)), n_
        q = s.q
        if q > 1:      # from afar: one bumpy band
            rows, cols = ((max(6, int(n * .62)), 5), (4, 3))[q - 2]; G = []; NG = []
            for j in range(cols):
                a = 2 * pi * j / cols + (.3 if cols == 5 else pi / 2); col = [at(i / (rows - 1)) for i in range(rows)]; k = [w(i / (rows - 1)) * (.54 if i % 2 else .44) * (.55 if i == rows - 1 else 1) for i in range(rows)]; G.append([p + sd * math.cos(a) * r + nn * math.sin(a) * r * .72 for (p, sd, nn), r in zip(col, k)]); NG.append([unit(sd * math.cos(a) + nn * math.sin(a)) for _, sd, nn in col])
            s.sheet(Flow(G, N=NG, closed=True), list(range(cols)), rows, d=.004, reg=reg or "body", wt=wt, tone=.95); return at
        m = n if q == 0 else max(6, int(n * .62)); pitch = 1 / (m + .2)
        for i in range(m):
            sg = 1 if i % 2 else -1; v = (i + .5) * pitch; W_ = w(v); S = [(-1.15, .05, .02, .30), (-.55, .36, .20, .95), (.10, .40, .30, 1.0), (.85, .12, .32, .86), (1.55, -.16, .08, .30)] if q == 0 else [(-1.1, .10, .05, .5), (.05, .42, .30, 1.0), (1.5, -.12, .10, .4)]
            C, Q, RD = [], [], []
            for dv, x, z, rd in S: p, sd, nn = at(v + dv * pitch); C.append(p + sd * sg * x * W_ + nn * z * W_ * thick / .40); Q.append((sd, nn)); RD.append(rd)
            u0, u1 = s._strip("straight"); u0, u1 = lerp(u0, u1, .26), lerp(u0, u1, .74); R = []; k_ = 6 if q == 0 else 4; tn = s.r.uniform(.95, 1.05); mid = len(C) - 1
            for j in range(len(C)):
                t = unit(C[min(j + 1, mid)] - C[max(j - 1, 0)]); vv = lerp(.14, .66, j / mid)
                if j in (0, mid): R.append([(s.pt(C[j], Q[j][1], wt), ((u0 + u1) / 2, vv))]); continue
                nn = unit(Q[j][1] - t * np.dot(Q[j][1], t)); sd = np.cross(t, nn); rr = W_ * .30 * RD[j]; R.append([(s.pt(C[j] + (sd * math.cos(b) * 1.08 + nn * math.sin(b) * .86) * rr, sd * math.cos(b) + nn * math.sin(b), wt), (lerp(u0, u1, abs(1 - 2 * c / k_)), vv)) for c, b in enumerate([2 * pi * c / k_ + pi / k_ for c in range(k_)])])
            for x, y in zip(R, R[1:]):
                for c in range(k_):
                    e = (c + 1) % k_; f = [x[0], y[c], y[e]] if len(x) == 1 else [x[c], x[e], y[0]] if len(y) == 1 else [x[c], x[e], y[e], y[c]]; s._face([i_ for i_, _ in f], [c_ for _, c_ in f], "hair", tn, reg)
        return at
    def done(s):
        k = 7.0 / 32767 * 8; s.m.v = [np.round(p / k) * k for p in s.m.v]; q = s.q      # half a millimetre is fine enough, and the file gets smaller
        return s.m, dict(corner=s.uv, normals=[np.round(n * 31.75) / 31.75 for n in s.N], asis=True, noao=False, ao=(s.B.tree(("head", "neck"))[0],), aodist=.24, meta=s.meta)

def look(*names):
    def deco(fn):
        def go(B, q): H = Long(B, min(q, 1)); H.q = q; fn(H, q); H.clear(.006); return H.done()
        for n in names: PARTS["style:" + n] = go; OWNER["style:" + n] = fn.__module__
        return fn
    return deco
def curve(*rows): f = table(rows); return lambda x: float(f(x)[0])

# ---------- hair that hangs ----------
def crowned(top=.060, side=.048, back=.022, low=.052):
    """Height of the hair over the skull: full on top and at the back of the head, close at the temples."""
    return lambda t, ph: lerp(top, side, smooth(.55, 1.45, ph)) + back * gauss(ph - .95, .55) * smooth(1.5, 2.6, abs(wrap(t))) + (low - side) * smooth(1.4, 1.8, ph)
def layers(H, F_, plan):
    """plan: rows of (how many, from, to, width, lift, tone, more): layers of locks from below to the top."""
    for n, v0, v1, w, lift, tone, kw in plan:
        n = n if H.q == 0 else max(4, int(n * .5)); w = w if H.q == 0 else w * 1.45; kw = dict(kw); ph = kw.pop("phase", .5); lean = kw.pop("lean", .5); at = kw.pop("at", .6); lo, hi = kw.pop("side", (0, 1)); mk = kw.pop("make", None)
        for a in F_.spread(n, at, lo, hi, ph): x = dict(kw); x.update(mk(a) if mk else {}); H.lock(F_, a + H.r.uniform(-.12, .12), H.r.uniform(*v0), H.r.uniform(*v1), w * H.r.uniform(.88, 1.14), lift, lean=H.r.uniform(-lean, lean), tone=tone * H.r.uniform(.96, 1.05), **x)

@look("shoulder")
def shoulder(H, q):
    """To the shoulders, parted at the side, full, the ends flick out."""
    H.meta["noears"] = 1; end = lambda sd, g: lerp(-.17, -.27, smooth(.25, .8, g)); fr = curve((-.4, 1.02), (-.1, 1.04), (.15, 1.06), (.35, 1.00), (.55, .90), (.8, .84))
    F_ = H.down(end, crowned(.062, .050, .022, .060), lambda sd, y: fr(y), part=.34, t0=(.90, .80), sag=(.02, .05), bump=(.012, .026), flare=.035, curl=-.045, close=.55); H.body(F_, lining=.60)
    layers(H, F_, [(15, (.28, .40), (.98, 1.06), .165, (-.004, .014, .012), .93, dict(rows=7, phase=.2)), (16, (.02, .08), (.86, 1.03), .150, (-.004, .020, .022), 1.0, dict(rows=9)), (9, (.03, .10), (.62, .80), .125, (-.004, .030, .030), 1.04, dict(rows=7, phase=.35, side=(.06, .94)))])

@look("long")
def long_(H, q):
    """Long and smooth, parted in the middle, over chest and back."""
    H.meta["noears"] = 1; S = (.34, .13, .50); end = lambda sd, g: lerp(lerp(-.92, -1.02, smooth(.5, 1, g)), -.20, gauss(g - S[0], .13)); fr = curve((-1.0, .52), (-.6, .60), (-.3, .80), (0, .98), (.2, 1.02), (.4, .98), (.6, .88), (.8, .82))
    F_ = H.down(end, crowned(.056, .044, .018, .050), lambda sd, y: fr(y), part=0, t0=(.86, .86), sag=(.03, .03), bump=(.014, .014), split=S, close=.40, M=36); H.body(F_, rows=(11, 7, 8, 5), lining=.45)
    layers(H, F_, [(14, (.30, .42), (.98, 1.03), .160, (-.004, .012, .008), .94, dict(rows=9, phase=.2, lean=.2)), (16, (.02, .08), (.90, 1.01), .145, (-.004, .018, .014), 1.0, dict(rows=11, lean=.3)), (6, (.03, .08), (.50, .75), .110, (-.004, .026, .022), 1.04, dict(rows=8, phase=.4, side=(.03, .97), lean=.3))])

# ---------- hair that is pulled up ----------
def pulled(top=.040, side=.030, back=.010): return lambda t, ph: lerp(top, side, smooth(.6, 1.5, ph)) + back * gauss(ph - .8, .5) * smooth(1.4, 2.4, abs(wrap(t)))
def combed(H, F_, n=34, w=.105, lift=(-.004, .012, .006), rows=7, v0=(0, .05), v1=(.94, 1.0), lo=0, hi=1, at=.25, tone=1.0, w1=.42):
    """Locks from the hairline to the tie; they start softly and at different heights and get narrower where they meet."""
    n = n if H.q == 0 else max(8, int(n * .45)); w = w if H.q == 0 else w * 1.7
    if H.q > 1: return
    for i, a in enumerate(F_.spread(n, at, lo, hi)): long = np.interp(a, range(F_.n), F_.long); H.lock(F_, a + H.r.uniform(-.15, .15), H.r.uniform(*v0), H.r.uniform(*v1), w * H.r.uniform(.85, 1.15), lift, lean=H.r.uniform(-.3, .3), rows=max(4, int(round(rows * min(1, .45 + .55 * long / .9)))), shape=(.55, 1, .85, w1), tone=tone * H.r.uniform(.94, 1.06), uv=(.05, .72))
def wisps(H, L, w=.05, **k):
    """Fine loose locks: rows of points (t, y, off the skin) on the head."""
    for P in L: H.free([H.B.on_head(*p) for p in P], w, **k)

@look("bun")
def bun(H, q):
    """Everything combed up into a round bun on top of the head, a few loose locks at the temples and the nape."""
    H.ln = hairline(burn=.50); to = (pi, .20); F_ = H.gather(to, pulled(.040, .032, .012)); H.crown(F_); combed(H, F_); B = H.B; ax = unit(dr(pi, .24)); c = B.at_ph(*to, .155)
    H.knob(c, ax, .160, tall=.80); H.band(B.at_ph(*to, .070), ax, .085, .020, reg="updo")
    for sd in (1, -1): wisps(H, [[(sd * .93, .70, .012), (sd * 1.02, .60, .030), (sd * 1.08, .45, .030), (sd * 1.05, .28, .035), (sd * .98, .17, .030)], [(sd * 2.5, .16, .010), (sd * 2.42, .08, .03), (sd * 2.30, -.02, .035)]], .055, rows=6)

# ---------- quick pictures (Cycles, needs no graphics chip) ----------
def view(ids, q=0, views=(0, 40, 90, 180), out="view-hl", look_=None, size=440, shot="head", col=(.23, .115, .06), samples=20):
    import bpy, clothes, base
    from mathutils import Matrix
    B = base.load(); sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.cycles.transparent_max_bounces = 12; sc.view_settings.view_transform = "Standard"
    top, kw = clothes.PARTS["top:shirt"](B, 1); hide = set(kw["meta"]["hide"]); SUIT = ("collar", "chest", "belly", "hips", "uparmA", "uparmB", "thighA", "thighB", "shinA"); rows = []; Bl = lambda v: (v[0], -v[2], v[1])
    n = 512; t, s_, o = sheets.hair(n); px = np.ones((n, n, 4), "f4"); px[..., 0], px[..., 1], px[..., 2] = t, s_ * .5 + .5, o; img = bpy.data.images.new("strands", n, n, float_buffer=False); img.colorspace_settings.name = "Non-Color"; img.pixels.foreach_set(px[::-1].ravel()); img.update(); print("strands", round(time.time() - T0, 1), flush=True)
    def material(name, hair):
        mt = bpy.data.materials.new(name); mt.use_nodes = True; nt = mt.node_tree; bs = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"); at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "Col"; bs.inputs["Roughness"].default_value = .45 if hair else .7
        if not hair: nt.links.new(at.outputs["Color"], bs.inputs["Base Color"]); return mt
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = img; se = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(tx.outputs["Color"], se.inputs[0]); ma = nt.nodes.new("ShaderNodeMath"); ma.operation = "MULTIPLY_ADD"; ma.inputs[1].default_value = 1.15; ma.inputs[2].default_value = .42; nt.links.new(se.outputs[0], ma.inputs[0]); mu = nt.nodes.new("ShaderNodeVectorMath"); mu.operation = "SCALE"; nt.links.new(at.outputs["Color"], mu.inputs[0]); nt.links.new(ma.outputs[0], mu.inputs["Scale"]); nt.links.new(mu.outputs[0], bs.inputs["Base Color"])
        st = nt.nodes.new("ShaderNodeMath"); st.operation = "GREATER_THAN"; st.inputs[1].default_value = .4; nt.links.new(se.outputs[2], st.inputs[0]); nt.links.new(st.outputs[0], bs.inputs["Alpha"]); return mt
    M0, M1 = material("cloth", False), material("hair", q < 2); w_ = bpy.data.worlds.new("w"); w_.use_nodes = True; bg = next(x for x in w_.node_tree.nodes if x.type == "BACKGROUND"); bg.inputs[0].default_value = (.62, .72, .82, 1); bg.inputs[1].default_value = .75; sc.world = w_
    for name in ids:
        for ob in list(bpy.data.objects): bpy.data.objects.remove(ob)
        m, k = PARTS["style:" + name](B, q); print(name, sum(len(f) - 2 for f in m.f), "triangles", len(m.v), "points", {r: sum(len(f) - 2 for f, a in zip(m.f, m.a) if a[2] == r) for r in {a[2] for a in m.a}}, round(time.time() - T0, 1), "s", flush=True); b = B.as_mesh([z for z in ZONES if z not in hide]); zones = [z for z in B.zone if z not in hide]; slots = [B.slot[f[0]] for f in B.F]; slots = [x for x, z in zip(slots, B.zone) if z not in hide]; b.a = [("dark" if z in SUIT else x, 1, "") for x, z in zip(slots, zones)]
        AO = bake_ao(m, k["normals"], k["ao"], dist=k["aodist"]) if q < 3 else np.ones(len(m.v))
        for x, N, A in ((b, None, None), (top, None, None), (m, k["normals"], AO)):
            V = np.array(x.v) if not look_ else B.shaped(x.v, x.w, {n_: 1.0 for n_ in look_.split(",")}); me = bpy.data.meshes.new("p"); me.from_pydata([Bl(p) for p in V], [], [list(f) for f in x.f]); C = {"skin": (.78, .50, .36), "hair": col, "top": (.80, .79, .74), "acc": (.90, .50, .12), "eye": (.9, .9, .9), "dark": (.10, .10, .12)}; at = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER"); data = []
            for f, a in zip(x.f, x.a):
                for i in f: t = a[1] * (A[i] if A is not None else 1); data += [*(c * t for c in C.get(a[0], (.6, .6, .6))), 1]
            at.data.foreach_set("color", data); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.materials.append(M1 if N is not None else M0)
            if N is not None:
                uv = me.uv_layers.new(name="UV"); uv.data.foreach_set("uv", [y for c in k["corner"] for u, v in c for y in (u, 1 - v)]); me.normals_split_custom_set_from_vertices([Bl(n_) for n_ in N])
            ob = bpy.data.objects.new("p", me); bpy.context.collection.objects.link(ob)
        ims = []; ctr, h = {"head": ((0, 5.62, 0), 1.45), "bust": ((0, 5.05, 0), 2.7)}[shot]; w = size; sc.render.resolution_x = sc.render.resolution_y = w; cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.ortho_scale = h; co = bpy.data.objects.new("c", cam); bpy.context.collection.objects.link(co); sc.camera = co
        l = bpy.data.lights.new("sun", "SUN"); l.energy = 3.0; l.angle = .05; lo = bpy.data.objects.new("sun", l); bpy.context.collection.objects.link(lo); d = unit(V3(2.6, 3.6, 3.0)); lo.rotation_mode = "QUATERNION"; lo.rotation_quaternion = Vector(Bl(d)).to_track_quat("Z", "Y")
        for a in views:
            r = math.radians(a); el = math.radians(8); d = V3(math.sin(r) * math.cos(el), math.sin(el), math.cos(r) * math.cos(el)); e = V3(*ctr) + d * 20; x = unit(np.cross(V3(0, 1, 0), d)); y = np.cross(d, x); co.matrix_world = Matrix([[Bl(x)[i], Bl(y)[i], Bl(d)[i], Bl(e)[i]] for i in range(3)] + [[0, 0, 0, 1]])
            f_ = os.path.join(OUT, "_v.png"); sc.render.filepath = f_; sc.render.image_settings.file_format = "PNG"; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f_); a_ = np.empty(w * w * 4, "f4"); im.pixels.foreach_get(a_); ims.append(a_.reshape(w, w, 4)); bpy.data.images.remove(im)
        rows.append(np.concatenate(ims, axis=1)); print("  drawn", round(time.time() - T0, 1), flush=True)
    os.remove(f_); A = np.concatenate(rows[::-1], axis=0); A[..., 3] = 1; im = bpy.data.images.new("o", A.shape[1], A.shape[0]); im.pixels.foreach_set(A.ravel()); im.filepath_raw = os.path.join(OUT, out + ".png"); im.file_format = "PNG"; im.save(); print("picture", out)
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; opt = dict(x.split("=", 1) for x in a if "=" in x); ids = [x for x in a if "=" not in x and x != "view"] or [n[6:] for n in PARTS if OWNER.get(n) == __name__]
    os.makedirs(OUT, exist_ok=True); view(ids, int(opt.get("q", 0)), tuple(int(x) for x in opt.get("turn", "0,40,90,180").split(",")), opt.get("out", "view-hl"), opt.get("look"), shot=opt.get("shot", "head"))
