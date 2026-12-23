# Town people: short and medium hair. Built from solid LOCKS instead of flat cards: every lock is a rounded, pointed piece of hair
# with its own light side and dark side, so that a hairstyle has an outline and grooves one can see from far away.
#   shell(H, line, lift)     the closed volume under everything (like H.cap, but with fewer points and any height at the hairline)
#   stream / arc / hang      lines on the head: along a direction field, from place to place, hanging on round the neck
#   lock(H, line, w, h)      a lock along such a line: w how wide, h how high its back stands, both a number or f(0 root … 1 tip)
#   curl(H, place, r)        the line of a comma-shaped curl
# Every style draws itself at all four levels (H.q 0..3) with fewer, wider locks; so the outline stays the same from near and far.
#   pictures:  python design/cloud/cloud.py run hair-short-look design/blender/people/hair_short.py quiff messy bob
import sys, os, time, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from hair import *
from core import _rays
ME = "hair_short"; LEAST = (.007, .008, .026, .052)

def finish(H):
    m = H.m
    for k, f in enumerate(m.f):      # every face looks the way its points do
        p = [m.v[i] for i in f]; n = np.cross(p[1] - p[0], p[2] - p[0]) + (np.cross(p[2] - p[0], p[3] - p[0]) if len(f) > 3 else 0)
        if np.dot(n, sum(H.N[i] for i in f)) < 0: m.f[k] = tuple(reversed(f)); H.uv[k] = H.uv[k][::-1]
    return m, dict(corner=H.uv, normals=H.N, asis=True, noao=False, aodist=.17, meta=H.meta)
def cut(*names, seed=1):
    """Registers a hairstyle: fn(H) draws it at level H.q."""
    def deco(fn):
        for n in names:
            def go(B, q, fn=fn, n=n): H = Hair(B, q, seed); H.id = n; fn(H); H.clear(); return finish(H)
            PARTS["style:" + n] = go; OWNER["style:" + n] = ME
        return fn
    return deco
def curve(*v):
    """Heights or widths along a lock: evenly spaced numbers, joined smoothly."""
    f = table([(i / (len(v) - 1), x) for i, x in enumerate(v)]); return lambda k: float(f(k)[0])
def cnt(H, n, s=(1, .55, .42, .28)): return max(1, round(n * s[H.q]))
def fat(H, s=(1, 1.42, 1.8, 2.5)): return s[H.q]
def drc(t, ph): return V3(math.sin(ph) * math.sin(t), math.cos(ph), math.sin(ph) * math.cos(t))

# ---------- the volume ----------
def shell(H, line, lift, round_=.42, tone=.74, body=None, kind="straight", n=None, rows=None, edge=.965, us=.5, slot_v=(.10, .62)):
    """The closed volume: lift(t, ph) or a number = how far it stands off the skin; round_ (number or f(t)): within which angle it comes down to the hairline."""
    B, q = H.B, H.q; f = lift if callable(lift) else (lambda t, ph: lift); A = [2 * pi * i / 120 for i in range(121)]; up_ = LEAST[q]; rn = round_ if callable(round_) else (lambda t: round_)
    def find(t, y):
        for ph in np.linspace(.2, pi * .91, 110):
            if B.SC[1] + math.cos(ph) * B.radius(t, ph) <= CHIN + y * CROWN: return ph
        return pi * .80
    E = np.array([find(t, line(t)) for t in A]); Eb = E if body is None else np.array([find(t, body(t)) for t in A]); e_ = lambda t: float(np.interp(t % (2 * pi), A, E)); r_ = lambda t: float(np.interp(t % (2 * pi), A, Eb))
    H.edge_at = e_; H.vol = lambda t, ph: f(wrap(t), ph) * (lambda e: 1 - (1 - e) ** 2.4)(min(1, max(0, (r_(t) - ph) / rn(wrap(t))))) + up_ - LEAST[0]
    P = n or ((5, 7, 3, 3, 5), (3, 5, 2, 2, 3), (2, 2, 1, 1, 2), (1, 2, 1, 0, 1))[q]; K = rows or (8, 5, 4, 3)[q]; Z = ((0, .84), (.84, 1.30), (1.30, 1.84), (1.84, 2.14), (2.14, pi)); T = [x for (a, b), k in zip(Z, P) for x in np.linspace(a, b, k, endpoint=False)]; T = T + [pi] + [2 * pi - x for x in T[:0:-1]]; n = len(T)
    u0, u1 = sheets.STRIPS[kind + "0"]; mid = (u0 + u1) / 2; ua_, ub_ = lerp(mid, u0, us), lerp(mid, u1, us); g = lambda k: 1 - (1 - k / K) ** 1.45; G = []
    for k in range(1, K + 1): G.append([H._v(B.at_ph(t, e_(t) * g(k), H.vol(t, e_(t) * g(k)) + (LEAST[0] if k < K else .003)), B, t) for t in T])
    top = H._v(B.at_ph(0, 0.0, H.vol(0, 0) + LEAST[0]), B, 0); U = lambda i: ua_ if i % 2 else ub_; V = [lerp(*slot_v, g(k)) if k < K else edge for k in range(1, K + 1)]
    for i in range(n): H.m.face((top, G[0][i], G[0][(i + 1) % n]), slot="hair", tone=tone, reg="under"); H.uv.append([(U(i), slot_v[0]), (U(i), V[0]), (U(i + 1), V[0])])
    for k in range(K - 1):
        for i in range(n): j = (i + 1) % n; H.m.face((G[k][i], G[k][j], G[k + 1][j], G[k + 1][i]), slot="hair", tone=tone, reg="under"); H.uv.append([(U(i), V[k]), (U(i + 1), V[k]), (U(i + 1), V[k + 1]), (U(i), V[k + 1])])
    N = np.zeros((len(H.m.v), 3))      # the light follows the real shape of the volume
    for fa in H.m.f: p = [H.m.v[i] for i in fa]; c = np.cross(p[1] - p[0], p[2] - p[0]); c = c if np.dot(c, p[0] - B.SC) > 0 else -c; N[list(fa)] += c
    for i in range(len(N)): H.N[i] = unit(unit(N[i]) + .5 * unit(H.m.v[i] - B.SC))
def mantle(H, end, lift=.045, front=None, top=.80, close=.5, curl=.03, tone=.74, n=None, k=None, tip=.98, kind="straight"):
    """The closed sheet of hanging hair, from inside the volume down to end(t), round the back from one side of the face to the other."""
    q = H.q; fr = front or (lambda y: 1.0); H.front = lambda y: float(np.ravel(fr(y))[0]); n = n or (30, 18, 12, 8)[q]; K = k or (9, 6, 4, 3)[q]; a0 = H.front(.40); u0, u1 = sheets.STRIPS[kind + "0"]; a, b = lerp(u0, u1, .24), lerp(u0, u1, .76); C = []
    for i in range(n + 1):
        s_ = (i / n - .5) * 2; s_ = math.copysign(abs(s_) ** .85, s_); t = wrap(pi + s_ * (pi - a0)); P = [H.B.on_head(t, y, H.vol(t, H.B.ph_of(t, y)) + lerp(-.012, .004, smooth(top, .62, y))) for y in np.linspace(top, .50, 5)]; P = H.drop(P, end(t), lift + LEAST[q] - LEAST[0], close, curl=curl); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; C.append(np.column_stack([np.interp(np.linspace(0, L[-1], K + 1), L, np.array(P)[:, c]) for c in range(3)]))
    C = np.array(C); C[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4
    I = [[H._v(p, H.B, n=unit(V3(p[0], (p[1] - H.B.SC[1]) * .5 if p[1] > H.B.SC[1] else 0, p[2] - H.AX))) for p in c] for c in C]; g = lambda j: .10 + (tip - .10) * j / K
    for i in range(n):
        for j in range(K): u = (a, b) if i % 2 else (b, a); H.m.face((I[i][j], I[i + 1][j], I[i + 1][j + 1], I[i][j + 1]), slot="hair", tone=tone, reg="under"); H.uv.append([(u[0], g(j)), (u[1], g(j)), (u[1], g(j + 1)), (u[0], g(j + 1))])

# ---------- lines ----------
def on(H, u, d, skin=False): t, ph = math.atan2(u[0], u[2]), math.acos(max(-1, min(1, u[1]))); return H.B.at_ph(t, ph, d + (LEAST[H.q] if skin else H.vol(t, ph)))
def arc(H, a, b, lift, sway=0.0, n=14, skin=False):
    """The shortest way over the head from a to b. lift: f(k) above the volume (or above the skin); sway: how far it swings to the side."""
    u, v = H._u(a), H._u(b); w = math.acos(max(-1, min(1, float(np.dot(u, v))))); sd = unit(np.cross(u, v)); lf = F(lift); return [on(H, unit((u * math.sin((1 - i / n) * w) + v * math.sin(i / n * w)) / math.sin(w) + sd * sway * math.sin(i / n * pi)), lf(i / n), skin) for i in range(n + 1)]
def stream(H, root, way, long, lift, n=8, stop=None, skin=False):
    """Follows a direction field from root. way: f(u, k) -> direction (u: where, seen from the middle of the head; k: 0 root … 1 tip) or one direction."""
    u = H._u(root); lf, wf = F(lift), way if callable(way) else (lambda u, k: np.array(way, float)); P = [on(H, u, lf(0), skin)]; SC = H.B.SC; R = np.linalg.norm(H.B.on_head(*root) - SC) if len(root) == 2 else .36
    for i in range(n):
        k = (i + 1) / n; w = np.array(wf(u, i / n), float); p = P[-1]
        if stop and i > 1 and (p[1] - CHIN) / CROWN < stop(math.atan2(p[0], p[2] - SC[2])): break
        if p[1] < SC[1] - .16 and abs(math.atan2(p[0], p[2] - SC[2])) > 1.7:      # below the ears the head is a neck: down round it
            a = math.atan2(p[0], p[2] - H.AX) + w[0] * long / n * .8; y = p[1] - long / n; r = H.around(a, y - CHIN) + lf(k) + .012 + LEAST[H.q] - LEAST[0]; r0 = math.hypot(p[0], p[2] - H.AX); r = max(r, lerp(r0, r, .75)); P.append(V3(math.sin(a) * r, y, H.AX + math.cos(a) * r)); continue
        t = w - u * np.dot(w, u); t = unit(t) if np.linalg.norm(t) > 1e-6 else V3(0, -1, 0); u = unit(u + t * long / n / R); P.append(on(H, u, lf(k), skin))
    return P
def whorl(c, spin=.0, down=.0, wild=0.0):
    """A field: away from the crown c, turning round it, and more and more downwards."""
    def f(u, k): a = u - c * np.dot(u, c); a = unit(a) if np.linalg.norm(a) > .02 else V3(0, 0, -1); s = np.cross(u, a); return unit(a + s * (spin + wild * k)) + V3(0, -down, 0)
    return f
def curl(H, place, r=.055, turn=1.35, a0=0.0, lift=(-.006, .020, .030), n=9, hand=1):
    """A comma: a lock that rolls into itself, lying on the volume."""
    c = H._u(place); e = np.cross(c, V3(0, 1, .01)); e = unit(e); f = np.cross(c, e); R = .36; lf = curve(*lift); return [on(H, unit(c + (e * math.cos(a0 + hand * turn * 2 * pi * k * .75) + f * math.sin(a0 + hand * turn * 2 * pi * k * .75)) * r * lerp(1, .30, k ** .8) / R), lf(k)) for k in np.linspace(0, 1, n)]
def scatter(H, n, inside, seed=3, tries=14):
    """n places (t, y) spread evenly over the part of the head where inside(t, y) is true."""
    r = np.random.default_rng(seed); S = []; U = []
    for _ in range(n):
        best, bd = None, -1
        for _ in range(tries):
            for _ in range(60):
                z = r.uniform(-.75, 1); a = r.uniform(-pi, pi); u = V3(math.sqrt(1 - z * z) * math.sin(a), z, math.sqrt(1 - z * z) * math.cos(a)); ph = math.acos(z); y = (H.B.SC[1] + math.cos(ph) * H.B.radius(a, ph) - CHIN) / CROWN
                if inside(a, y, ph): break
            else: continue
            d = min([np.linalg.norm(u - v) for v in U], default=9)
            if d > bd: best, bd = (a, y, ph, u), d
        if best: S.append(best[:3]); U.append(best[3])
    return S
def at(H, t, ph): return (t, (H.B.SC[1] + math.cos(ph) * H.B.radius(t, ph) - CHIN) / CROWN)

# ---------- locks ----------
SPIKE = curve(.72, 1.0, .98, .78, .42, .06); LEAF = curve(.60, 1.0, 1.0, .84, .50, .12); BLUNT = curve(.70, .95, 1.0, 1.0, .92, .72)
def lock(H, P, w=.13, h=.026, shape=LEAF, kind="straight", tone=1.0, stand=.35, cols=3, n=7, us=.52, v=(.07, .84), tilt=.85, reg="", roll=0.0, point=True, back=None):
    """A solid lock along P. shape: how its width changes; stand: 0 = its sides come down to the volume (a closed roof), 1 = they stay as high as its middle; point: it ends in one point."""
    B, q = H.B, H.q; n = (n, max(4, round(n * .62)), max(3, round(n * .48)), 3)[q]; Q = spline(P, n); w_, h_, ro = F(w), F(h), F(roll); X = (-1, -.5, 0, .5, 1) if cols == 5 and q == 0 else (-1, 0, 1); a, b = H._strip(kind); m = lerp(a, b, .5 + H.r.uniform(-.09, .09)); ua_, ub_ = m - (b - a) * us / 2, m + (b - a) * us / 2; tone = tone * H.r.uniform(.95, 1.05); R = []; o0 = None; SC = B.SC; H.pts += Q
    for i, p in enumerate(Q):
        k = i / (n - 1); t = unit(Q[min(i + 1, n - 1)] - Q[max(i - 1, 0)]); c = SC + V3(0, min(0, p[1] - SC[1] + .25), 0); rad = unit(p - c) if back is None else np.array(back, float); fl = rad - t * np.dot(rad, t); g = np.linalg.norm(fl)
        if o0 is None: o = unit(fl)
        else: o1 = unit(o0 - t * np.dot(o0, t)); g = smooth(.25, .8, g); o = unit(o1 * (1 - g) + unit(fl) * g)      # where a lock stands up, it keeps its side
        o0 = o; sd = np.cross(t, o); rr = ro(k); o, sd = o * math.cos(rr) + sd * math.sin(rr), sd * math.cos(rr) - o * math.sin(rr); W2, hh = w_(k) * shape(k) * .5, h_(k) * lerp(.55, 1, smooth(0, .35, k)) * lerp(1, .35, smooth(.6, 1, k)); t0, p0, r0 = B.where(p); off = r0 - H.vol(t0, p0) if p[1] > SC[1] - .24 else 9; fr = max(smooth(.055, .12, off), smooth(SC[1] - .04, SC[1] - .16, p[1])); row = []
        for x in ((0,) if point and i == n - 1 else X):
            d = 1 - x * x; free = p + sd * W2 * x + o * (hh * d - W2 * .22 * x * x)
            if fr < 1: s = p + sd * W2 * x; t1, p1, _ = B.where(s); lie = SC + drc(t1, p1) * (B.radius(t1, p1) + H.vol(t1, p1) + lerp(off * stand - .004, off, d) + hh * d); free = lerp(lie, free, fr)
            row.append(H._v(free, B, n=unit(o + sd * x * tilt)))
        R.append(row)
    ve = lambda i: lerp(v[0], v[1], i / (n - 1)); uu = [lerp(ua_, ub_, (x + 1) / 2) for x in X]
    for i in range(n - 1):
        for j in range(len(X) - 1):
            A, C = R[i], R[i + 1]
            if len(C) == 1: H.m.face((A[j], A[j + 1], C[0]), slot="hair", tone=tone, reg=reg); H.uv.append([(uu[j], ve(i)), (uu[j + 1], ve(i)), ((ua_ + ub_) / 2, ve(i + 1))])
            else: H.m.face((A[j], A[j + 1], C[j + 1], C[j]), slot="hair", tone=tone, reg=reg); H.uv.append([(uu[j], ve(i)), (uu[j + 1], ve(i)), (uu[j + 1], ve(i + 1)), (uu[j], ve(i + 1))])
def sides(H, ln, ys, n, long=.27, w=.125, h=.012, a0=1.0, lift=(-.010, .004, .014), kind="short", tone=.95, top=None, way=None, shape=LEAF, jig=.02):
    """Rows of short flat locks on the sides and the back, lying over each other like tiles. Only near; from far the volume alone shows there."""
    if H.q > 1: return
    r = H.r; lf = curve(*lift); wy = way or (lambda u, k: V3(-u[0] * .25 * smooth(.2, -.5, u[1]), -1, -.75 * smooth(-.35, .45, u[2])))
    for j, y in enumerate(ys):
        c = cnt(H, n, (1, .5))
        for i in range(c):
            t = pi + lerp(-(pi - a0), pi - a0, (i + (.5 if j % 2 else .0) + .25 + r.uniform(-.14, .14)) / c); y_ = y + r.uniform(-jig, jig)
            if y_ < ln(t) + .055 or (top and y_ > top(t)): continue
            lock(H, stream(H, (t, y_), wy, long * r.uniform(.85, 1.15), lf, 6, stop=lambda t: ln(t) + .012), w * fat(H), h, shape, kind, tone, n=5, us=.5)

# ---------- the styles ----------
@cut("quiff")
def quiff(H):
    """Short sides; the hair of the forehead is brushed up, high over the head, and rolls back."""
    r = H.r; ln = hairline(burn=.47, ear=.645, back=.14); bd = lambda t: lerp(1.30, .90, smooth(.40, .95, abs(t)))
    H_top = lambda t, ph: lerp(.050, .105, smooth(1.7, .2, abs(t)) * smooth(.15, .6, ph))
    shell(H, ln, lambda t, ph: lerp(.018, H_top(t, ph), smooth(bd(t) + .14, bd(t) - .14, ph)), round_=lambda t: lerp(.22, .36, smooth(.3, 1.0, abs(t))))
    sides(H, ln, (.74, .63, .52, .41, .31), 15, long=.25, top=lambda t: .80)
    c = cnt(H, 9, (1, .65, .55, .45)); f = fat(H, (1, 1.3, 1.5, 1.8))
    for i in range(c):      # the roll
        s = lerp(-1, 1, (i + .5) / c); t = s * .80; e = 1 - .55 * s * s; j = r.uniform(-.02, .02)
        lock(H, arc(H, (t, ln(t) + .004), (pi - s * 1.0 + .25, .93 + j), curve(-.012, .085 * e, .135 * e, .115 * e, .06 * e, .012), sway=.10 + .05 * s, skin=False), .17 * f, .045, curve(.62, 1.0, 1.05, .95, .70, .16), tone=1.0, cols=5, n=10, stand=.8, v=(.05, .80))
    for i in range(cnt(H, 7, (1, .6, 0, 0)) if H.q < 2 else 0):      # finer ones over it
        s = lerp(-.85, .85, (i + .5) / 7 if H.q == 0 else (i + .5) / 4); t = s * .74 + .05; e = 1 - .5 * s * s
        lock(H, arc(H, (t, ln(t) + .012), (pi - s * .9 + .35, .90), curve(-.01, .110 * e, .165 * e, .140 * e, .085 * e, .03), sway=.16), .085 * f, .026, SPIKE, tone=1.06, n=8, stand=.9)
    for i in range(cnt(H, 9, (1, .55, .5, .34))):      # the crown behind it falls to the back
        c2 = cnt(H, 9, (1, .55, .5, .34)); s = lerp(-1, 1, (i + .5) / c2); lock(H, arc(H, (s * 1.9, .93), (pi - s * 1.35, lerp(.62, .72, abs(s))), curve(-.01, .035, .040, .018), sway=.06), .15 * f, .026, LEAF, tone=.97, n=6)

@cut("messy", seed=4)
def messy(H):
    """Grown out and never combed: locks in all directions round a whorl, tips that stand off, a loose fringe."""
    r = H.r; ln = hairline(burn=.40, ear=.60, back=.07); c = drc(pi - .55, .32); fl = whorl(c, .35, .25)
    shell(H, ln, lambda t, ph: lerp(.075, .050, smooth(.6, 1.5, ph)) + .016 * math.sin(3 * t + 1) * smooth(.3, .9, ph), round_=.34)
    f = fat(H, (1, 1.4, 1.9, 2.5)); n = (60, 26, 14, 8)[H.q]
    for i, (t, y, ph) in enumerate(scatter(H, n, lambda t, y, ph: y > ln(t) + .07 and not (abs(t) < .75 and ph > .55))):
        a = r.uniform(-.75, .75); lk = r.uniform(.30, .46); up_ = r.uniform(.02, .075); wy = lambda u, k: (lambda d: unit(d + np.cross(u, unit(d)) * (a + .9 * a * k)))(fl(u, k))
        lock(H, stream(H, (t, y), wy, lk, curve(-.012, .020, .030, .034 + up_ * .5, .03 + up_), 8, stop=lambda t: ln(t) - .03), .135 * f * r.uniform(.8, 1.15), .030, SPIKE, "straight", r.uniform(.93, 1.05), n=7, stand=.45)
    m = cnt(H, 9, (1, .7, .55, .45))
    for i in range(m):      # the fringe
        s = lerp(-1, 1, (i + .5) / m); t = s * .72; dx = (.55 if i % 3 else -.5) + r.uniform(-.2, .2); yl = r.uniform(.36, .46)
        lock(H, stream(H, (t * .8, .955), lambda u, k: V3(dx * (.3 + k), -.75 - .5 * k, 1.0 - k), yl, curve(.05, .098, .100, .070, .050, .046), 10, skin=True), .125 * f * r.uniform(.85, 1.1), .026, SPIKE, "straight", r.uniform(.97, 1.06), n=8, stand=.9)

@cut("bob", seed=2)
def bob(H):
    """To the jaw, longer in front, parted at the side, the ends turned in."""
    r = H.r; ln = hairline(); lo = hairline(burn=.12, ear=.10, back=.02); H.meta["noears"] = 1; px = .13; f = fat(H, (1, 1.45, 1.9, 2.6))
    gr = lambda t, ph: gauss(math.sin(ph) * math.sin(t) * .36 - px, .035) * smooth(-.15, .1, math.cos(t) * math.sin(ph))
    shell(H, ln, lambda t, ph: lerp(.070, .052, smooth(.5, 1.5, ph)) - .045 * gr(t, ph), body=lambda t: lerp(ln(t), lo(t), smooth(.80, 1.05, abs(t))), round_=.36)
    end = lambda t: lerp(-.075, .055, smooth(1.3, 2.6, abs(wrap(t)))); fr = table([(-.40, 1.02), (-.10, 1.00), (.10, 1.06), (.30, 1.08), (.46, .98), (.7, .90)])
    mantle(H, end, .058, fr, close=.30, curl=.055)
    for lf, tn, sh, w, m in ((.004, .92, 0, .175, 11), (.014, 1.03, .5, .125, 11)):
        c = cnt(H, m, (1, .55, .5, .36) if sh == 0 else (1, .4, 0, 0))
        if sh and H.q > 1: continue
        for sd in (1, -1):
            for i in range(c):
                k = min(1, max(0, (i + sh + r.uniform(-.12, .12)) / c)); root = H.parting(px * (1 - smooth(.45, .85, k)) + sd * .006, lerp(.262, -.17, k ** .9)); t1 = sd * lerp(1.06, 3.05, k ** .85)
                P = H.over(root, (t1, lerp(.66, .52, smooth(0, .22, k))), lf + .006, start=-.010, rise=.12, bulge=.014, sway=sd * .12 * (1 - k)); lock(H, H.drop(P, end(t1) + r.uniform(-.045, .012), .062 + lf, close=.30, curl=.060), w * f, .026, curve(.62, .92, 1.0, 1.0, .86, .30), tone=tn, n=9, v=(.05, .86), stand=.5)

# ---------- pictures of this file alone (never used by the app) ----------
def strands(n=1024):
    """sheets.hair() again, but quick: the same strands, whole columns at once."""
    tone, op = np.full((n, n), .45), np.zeros((n, n)); r = np.random.default_rng(5); W_ = n // len(sheets.STRIPS); v = (np.arange(n) + .5) / n; Y = np.arange(n)[:, None]
    for name, (a, b) in sheets.STRIPS.items():
        kind = name.rstrip("0123456789"); x0, x1 = a * n + 3, b * n - 3; c, hw = (x0 + x1) / 2, (x1 - x0) / 2; N = {"wisp": 26, "short": 120, "coil": 90, "curly": 95}.get(kind, 105); K = {"straight": 4, "wavy": 4, "curly": 5, "coil": 7, "wisp": 2, "short": 5}[kind]; cl = np.linspace(-.74, .74, K) + r.uniform(-.07, .07, K); ce = r.uniform(.88, 1.0, K); cv = {"wisp": .25, "short": .50, "coil": .75, "curly": .70}.get(kind, .62)
        for i in range(N):
            z = i / N; d = r.normal(0, .42) if kind != "wisp" else r.uniform(-.75, .75); d = np.clip(d, -.88, .88); wd = r.uniform(1.3, 3.0) * (1.35 - .5 * z); end = r.uniform(.72, 1.0) if kind != "short" else r.uniform(.55, .98); start = r.uniform(0, .05 + .09 * max(0, abs(d) - .35)) if kind != "wisp" else r.uniform(0, .25); j = int(np.argmin(np.abs(cl - d))); q_ = d - cl[j]; end = ce[j] * (1 - .16 * min(1, abs(q_) * K / 1.5) - r.uniform(0, .05)); t_ = np.clip((v - cv) / (1 - cv), 0, 1); d = lerp(d, cl[j] + q_ * .30, t_ * t_ * (3 - 2 * t_))
            amp, fr = {"straight": (.03, 1), "wavy": (.13, 2.2), "curly": (.24, 4.6), "coil": (.34, 11), "wisp": (.10, 1.4), "short": (.03, 1)}[kind]; ph = r.uniform(0, .9) + (i % 5) * .25; pinch = 1 - .20 * v ** 2.2
            x = c + hw * (d * pinch * (.80 + .2 * np.sin(v * 3 + d)) + amp * np.sin(2 * pi * fr * v * (1 + .1 * d) + ph) * np.minimum(1, v * 5)); wd_ = wd * np.clip((end - v) * 11, 0, 1) ** .6 * (np.clip((v - start) * 9, 0, 1) if start else 1) * (W_ / 85); t = r.uniform(.30, .72) * (.75 + .25 * z) + .22 * z
            X = np.floor(x)[:, None].astype(int) + np.arange(-7, 8); ok = (X >= int(a * n)) & (X < int(b * n)); q = (X + .5 - x[:, None]) / np.maximum(wd_, .01)[:, None]; cov = np.clip((1 - np.abs(q)) * wd_[:, None], 0, 1) * ok * (wd_ >= .25)[:, None]; X = np.clip(X, 0, n - 1); s_ = np.sqrt(np.clip(1 - q * q, 0, 1)); tone[Y, X] = tone[Y, X] * (1 - cov) + cov * t * (.62 + .38 * s_); op[Y, X] = np.maximum(op[Y, X], cov)
    return tone, op
FOLK = {"woman": (dict(fem=1), "heart", (.78, .50, .36)), "man": (dict(masc=1), "square", (.70, .42, .28)), "child": (dict(kid=1, masc=.1), "round", (.86, .60, .46)), "old": (dict(fem=1, elder=1), "soft", (.86, .62, .50)), "heavy": (dict(masc=1, heavy=.9), "jowl", (.80, .52, .40)), "dark": (dict(fem=1), "oval", (.20, .09, .045))}
TINT = {"brown": (.105, .045, .022), "blond": (.56, .32, .10), "black": (.016, .012, .010), "red": (.40, .085, .025), "grey": (.52, .50, .47)}
def look(cells, path, w=330, h=360, cols=6, B=None):
    """cells: (style, level, who, hair colour, degrees round, degrees up). One picture."""
    import bpy, base; B = B or base.load(); sc = bpy.context.scene
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 20; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.cycles.transparent_max_bounces = 24; sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.image_settings.file_format = "PNG"; tn, op = strands(); im = bpy.data.images.new("strands", 1024, 1024, float_buffer=False, alpha=True); im.colorspace_settings.name = "Non-Color"; im.alpha_mode = "CHANNEL_PACKED"; px = np.ones((1024, 1024, 4), "f4"); px[..., 0] = tn[::-1]; px[..., 1] = op[::-1]; im.pixels.foreach_set(px.ravel()); im.update()
    def mat(name, col, tex):
        m = bpy.data.materials.new(name); m.use_nodes = True; T = m.node_tree; bs = T.nodes["Principled BSDF"]; bs.inputs["Roughness"].default_value = .55; bs.inputs["Base Color"].default_value = (*col, 1)
        if tex is None: return m
        at_ = T.nodes.new("ShaderNodeVertexColor"); at_.layer_name = "tone"; mx = T.nodes.new("ShaderNodeVectorMath"); mx.operation = "MULTIPLY"; mx.inputs[1].default_value = col; T.links.new(at_.outputs[0], mx.inputs[0]); T.links.new(mx.outputs[0], bs.inputs["Base Color"])
        if tex: ti = T.nodes.new("ShaderNodeTexImage"); ti.image = im; sp = T.nodes.new("ShaderNodeSeparateColor"); T.links.new(ti.outputs[0], sp.inputs[0]); ma = T.nodes.new("ShaderNodeMath"); ma.operation = "MULTIPLY_ADD"; ma.inputs[1].default_value = 1.15; ma.inputs[2].default_value = .42; T.links.new(sp.outputs[0], ma.inputs[0]); m2 = T.nodes.new("ShaderNodeVectorMath"); m2.operation = "SCALE"; T.links.new(mx.outputs[0], m2.inputs[0]); T.links.new(ma.outputs[0], m2.inputs["Scale"]); T.links.new(m2.outputs[0], bs.inputs["Base Color"]); g = T.nodes.new("ShaderNodeMath"); g.operation = "GREATER_THAN"; g.inputs[1].default_value = .35; T.links.new(sp.outputs[1], g.inputs[0]); T.links.new(g.outputs[0], bs.inputs["Alpha"])
        return m
    X = lambda p: (p[0], -p[2], p[1]); made, bodies, info = {}, {}, {}; M0 = B.as_mesh(); SUIT = ("collar", "chest", "belly", "hips", "uparmA", "uparmB", "forearmA", "forearmB", "hand", "thighA", "thighB", "shinA", "shinB", "foot")
    def body(who):
        if who not in bodies:
            mix, face, col = FOLK[who]; V = B.shaped(M0.v, M0.w, mix, face); me = bpy.data.meshes.new(who); me.from_pydata([X(p) for p in V], [], [list(f) for f in M0.f]); ob = bpy.data.objects.new(who, me); bpy.context.collection.objects.link(ob)
            for n, c in (("skin", col), ("suit", (.10, .16, .30)), ("eye", (.10, .07, .05))): me.materials.append(mat(who + n, c, None))
            for i, p in enumerate(me.polygons): p.use_smooth = True; p.material_index = 1 if B.zone[i] in SUIT else 2 if B.slot and all(B.slot[j] != "skin" for j in M0.f[i]) else 0
            bodies[who] = ob
        return bodies[who]
    def hair_(st, q, who, tint):
        k = (st, q, who, tint)
        if k not in made:
            t0 = time.time()
            if (st, q) not in info: m, kw = PARTS["style:" + st](B, q); A = bake_ao(m, np.asarray(kw["normals"]), dist=kw["aodist"]) if q < 3 else np.ones(len(m.v)); pk = Pack("x", B); pk.part("style:x", m, 1, **kw); info[st, q] = (m, kw, A, len(zlib.compress(bytes(pk.buf[0]), 9)) / 1024); print(f"  {st} level {q}: {sum(len(f) - 2 for f in m.f)} triangles, {len(m.v)} points, {info[st, q][3]:.0f} kB, {time.time() - t0:.1f} s", flush=True)
            m, kw, A, _ = info[st, q]; mix, face, _c = FOLK[who]; V = B.shaped(m.v, m.w, mix, face); me = bpy.data.meshes.new("hair"); me.from_pydata([X(p) for p in V], [], [list(f) for f in m.f]); uv = me.uv_layers.new(name="uv"); ca = me.color_attributes.new("tone", "FLOAT_COLOR", "CORNER"); L = 0
            for f, a, u in zip(m.f, m.a, kw["corner"]):
                for i, c in zip(f, u): uv.data[L].uv = (c[0], 1 - c[1]); s = A[i] * a[1]; ca.data[L].color = (s, s, s, 1); L += 1
            for p in me.polygons: p.use_smooth = True
            me.normals_split_custom_set_from_vertices([X(n) for n in kw["normals"]]); me.materials.append(mat("h", TINT[tint], q < 2)); ob = bpy.data.objects.new("hair", me); bpy.context.collection.objects.link(ob); made[k] = ob
        return made[k]
    wd = bpy.data.worlds.new("w"); wd.use_nodes = True; wd.node_tree.nodes["Background"].inputs[0].default_value = (.55, .68, .82, 1); wd.node_tree.nodes["Background"].inputs[1].default_value = .75; sc.world = wd; su = bpy.data.lights.new("sun", "SUN"); su.energy = 3.2; su.angle = .06; so = bpy.data.objects.new("sun", su); bpy.context.collection.objects.link(so); cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); bpy.context.collection.objects.link(co); sc.camera = co; cam.lens_unit = "FOV"; from mathutils import Matrix
    S = np.ones((h * math.ceil(len(cells) / cols), w * cols, 4), "f4")
    for n, (st, q, who, tint, a, el, *far) in enumerate(cells):
        b = body(who); hr = hair_(st, q, who, tint); [setattr(o, "hide_render", o not in (b, hr)) for o in bpy.data.objects if o.type == "MESH"]; mix = FOLK[who][0]; c = B.shaped([B.SC], [W(head=1)], mix)[0] - V3(0, .06, 0); a, el = math.radians(a), math.radians(el); d = V3(math.sin(a) * math.cos(el), math.sin(el), math.cos(a) * math.cos(el)); dist = far[0] if far else 4.4; cam.angle = math.radians(20); e = c + d * dist; x = unit(np.cross(V3(0, 1, 0), d)); y = np.cross(d, x); co.matrix_world = Matrix([[*(X(x)[i], X(y)[i], X(d)[i], X(e)[i])] for i in range(3)] + [[0, 0, 0, 1]])
        l = unit(V3(math.sin(a + .75) * .8, .8, math.cos(a + .75) * .8)); lx = unit(np.cross(V3(0, 1, 0), l)); ly = np.cross(l, lx); so.matrix_world = Matrix([[*(X(lx)[i], X(ly)[i], X(l)[i], 0)] for i in range(3)] + [[0, 0, 0, 1]])
        sc.render.filepath = os.path.join(OUT, "_v.png"); bpy.ops.render.render(write_still=True); pi_ = bpy.data.images.load(sc.render.filepath); buf = np.empty(w * h * 4, "f4"); pi_.pixels.foreach_get(buf); bpy.data.images.remove(pi_); r_, c_ = n // cols, n % cols; r_ = math.ceil(len(cells) / cols) - 1 - r_; S[r_ * h:(r_ + 1) * h, c_ * w:(c_ + 1) * w] = buf.reshape(h, w, 4)
    os.remove(os.path.join(OUT, "_v.png")); S[..., 3] = 1; o = bpy.data.images.new("o", S.shape[1], S.shape[0]); o.pixels.foreach_set(S.ravel()); o.filepath_raw = path; o.file_format = "JPEG"; o.save(); print("picture", os.path.basename(path), S.shape, flush=True)
if __name__ == "__main__":
    import time; a = sys.argv[sys.argv.index("--") + 1:]; opt = dict(x.split("=", 1) for x in a if "=" in x); ids = [x for x in a if "=" not in x] or [n[6:] for n in PARTS if OWNER[n] == ME]; os.makedirs(OUT, exist_ok=True); kind = opt.get("see", "all")
    if kind == "head":
        import base; B = base.load(); H = Hair(B, 0); ln = hairline(); print("radius per t (rows) and ph .2 .4 ..."); [print(f"  t {t:.2f}", " ".join(f"{B.radius(t, ph):.3f}" for ph in np.arange(0, 2.5, .2)), "  hairline at ph %.2f" % B.ph_of(t, ln(t)), "ear top ph %.2f" % B.ph_of(t, .66)) for t in (0, .3, .6, .9, 1.2, 1.57, 1.9, 2.3, 2.7, pi)]; print({k: np.round(v, 3).tolist() for k, v in B.mark.items()}, B.SC, "around neck", [round(H.around(t, 0), 3) for t in (1, 1.5, 2, 2.6, 3.1)], [round(H.around(t, .2), 3) for t in (1, 1.5, 2, 2.6, 3.1)], [round(H.around(t, .4), 3) for t in (1, 1.5, 2, 2.6, 3.1)]); sys.exit(0)
    ti = opt.get("hair", "brown").split(","); wh = opt.get("who", "man,woman").split(","); C = []
    for i, s in enumerate(ids):
        w, t = wh[i % len(wh)], ti[i % len(ti)]
        if kind == "all": C += [(s, 0, w, t, 0, 4), (s, 0, w, t, 38, 8), (s, 0, w, t, 90, 4), (s, 0, w, t, 145, 12), (s, 0, w, t, 180, 8), (s, 0, w, t, 20, 40)]
        if kind == "levels": C += [(s, 1, w, t, 35, 6), (s, 1, w, t, 160, 8), (s, 2, w, t, 35, 6, 9), (s, 2, w, t, 160, 8, 9), (s, 3, w, t, 35, 6, 9), (s, 3, w, t, 160, 8, 9)]
        if kind == "folk": C += [(s, 0, k, t, a_, 8) for k, a_ in (("woman", 30), ("man", 300), ("child", 40), ("old", 330), ("heavy", 20), ("dark", 215))]
        if kind == "back": C += [(s, 0, w, t, 165, 14)]
    N = int(opt.get("page", 24)); [look(C[k:k + N], os.path.join(OUT, f"hair_short_{opt.get('out', kind)}_{k // N}.jpg"), cols=int(opt.get("cols", 6))) for k in range(0, len(C), N)]
