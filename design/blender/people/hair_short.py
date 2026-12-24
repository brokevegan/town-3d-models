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
ME = "hair_short"; LEAST = (.007, .008, .026, .052)

EDGE = {}
def H_edge(B, name, q, t): f = EDGE.get((name, q)); return f(t) if f else 9
def finish(H):
    m = H.m; EDGE[H.id, H.q] = getattr(H, "edge_at", None); g = 8 * 7 / 32767      # positions on a grid of half a millimetre and normals in steps of three degrees pack a fifth smaller
    for k, f in enumerate(m.f):      # every face looks the way its points do
        p = [m.v[i] for i in f]; n = np.cross(p[1] - p[0], p[2] - p[0]) + (np.cross(p[2] - p[0], p[3] - p[0]) if len(f) > 3 else 0)
        if np.dot(n, sum(H.N[i] for i in f)) < 0: m.f[k] = tuple(reversed(f)); H.uv[k] = H.uv[k][::-1]
    m.v = [np.round(p / g) * g for p in m.v]; H.uv = [[(round(u * 500) / 500, round(v * 200) / 200) for u, v in c] for c in H.uv]; return m, dict(corner=H.uv, normals=[np.round(n * 21) * 6 / 127 for n in H.N], asis=True, noao=False, aodist=.17, meta=H.meta)
def cut(*names, seed=1):
    """Registers a hairstyle: fn(H) draws it at level H.q."""
    def deco(fn):
        for n in names:
            def go(B, q, fn=fn, n=n): H = Hair(B, q, seed); H.id = n; fn(H); H.clear(); q == 3 and fewer(H); return finish(H)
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
def shell(H, line, lift, round_=.42, tone=.74, body=None, kind="straight", n=None, rows=None, edge=.965, us=.5, slot_v=(.10, .62), thin=0, jag=0.0):
    """The closed volume: lift(t, ph) or a number = how far it stands off the skin; round_ (number or f(t)): within which angle it comes down to the hairline.
    thin: so many of the lowest rows are drawn with single hairs only, so that the skin shows through (clipped sides). jag: how uneven the edge is."""
    B, q = H.B, H.q; f = lift if callable(lift) else (lambda t, ph: lift); A = [2 * pi * i / 120 for i in range(121)]; up_ = LEAST[q]; rn = round_ if callable(round_) else (lambda t: round_)
    def find(t, y):
        for ph in np.linspace(.2, pi * .91, 110):
            if B.SC[1] + math.cos(ph) * B.radius(t, ph) <= CHIN + y * CROWN: return ph
        return pi * .80
    E = np.array([find(t, (line(t) if q < 2 or not 1.2 < abs(wrap(t)) < 1.85 or H.meta.get('noears') else max(line(t), line(1.45))) + jag * (math.sin(9 * t + .6) + .7 * math.sin(23 * t + 2) + .6 * math.sin(41 * t))) for t in A]); Eb = E if body is None else np.array([find(t, body(t)) for t in A]); e_ = lambda t: float(np.interp(t % (2 * pi), A, E)); r_ = lambda t: float(np.interp(t % (2 * pi), A, Eb))
    H.edge_at = e_; H.vol = lambda t, ph: f(wrap(t), ph) * (lambda e: 1 - (1 - e) ** 2.4)(min(1, max(0, (r_(t) - ph) / rn(wrap(t))))) + up_ - LEAST[0]
    P = n or ((5, 7, 3, 3, 5), (3, 4, 2, 2, 3), (2, 2, 1, 1, 2), (1, 1, 1, 0, 1))[q]; K = rows or (7, 4, 4, 3)[q]; thin = thin if q < 2 else 0; Z = ((0, .84), (.84, 1.30), (1.30, 1.84), (1.84, 2.14), (2.14, pi)); T = [x for (a, b), k in zip(Z, P) for x in np.linspace(a, b, k, endpoint=False)]; ears = q > 1 and not H.meta.get("noears")
    if ears: T = [0, .42, .84, 1.07, 1.28, 1.74, 2.08, 2.40, 2.78] if q == 2 else [0, .84, 1.28, 1.74, 2.10, 2.62]      # with few points: the edge passes over the ear and comes down behind it, and the nape stays round
    T = T + [pi] + [2 * pi - x for x in T[:0:-1]]; n = len(T)
    tone = lerp(tone, .92, (0, 0, .5, .8)[q]); u0, u1 = sheets.STRIPS.get(kind + "0") or sheets.STRIPS[kind]; mid = (u0 + u1) / 2; ua_, ub_ = lerp(mid, u0, us), lerp(mid, u1, us); g = lambda k: 1 - (1 - k / K) ** 1.45; G = []
    for k in range(1, K + 1): G.append([H._v(B.at_ph(t, e_(t) * g(k), H.vol(t, e_(t) * g(k)) + (LEAST[0] if k < K else .003)), B, t) for t in T])
    top = H._v(B.at_ph(0, 0.0, H.vol(0, 0) + LEAST[0]), B, 0); U = lambda i: ua_ if i % 2 else ub_; V = [lerp(*slot_v, g(k) / g(max(1, K - thin))) if k < K else edge for k in range(1, K + 1)]; w0, w1 = sheets.STRIPS["short1" if "short1" in sheets.STRIPS else "short0"]; WU = lambda i: lerp(w0, w1, .14 if i % 2 else .86); WV = lambda k: lerp(.60, .985, (k - (K - 1 - thin)) / (thin or 1))
    for i in range(n): H.m.face((top, G[0][i], G[0][(i + 1) % n]), slot="hair", tone=tone, reg="under"); H.uv.append([(U(i), slot_v[0]), (U(i), V[0]), (U(i + 1), V[0])])
    for k in range(K - 1):
        for i in range(n):
            j = (i + 1) % n; H.m.face((G[k][i], G[k][j], G[k + 1][j], G[k + 1][i]), slot="hair", tone=tone, reg="under"); u, v = (WU, WV) if thin and k >= K - 1 - thin else (U, lambda k: V[k])
            H.uv.append([(u(i), v(k)), (u(i + 1), v(k)), (u(i + 1), v(k + 1)), (u(i), v(k + 1))])
    keep_out(H, set(G[-1]), K); cover(H, set(G[-1]))
    N = np.zeros((len(H.m.v), 3))      # the light follows the real shape of the volume
    for fa in H.m.f: p = [H.m.v[i] for i in fa]; c = np.cross(p[1] - p[0], p[2] - p[0]); c = c if np.dot(c, p[0] - B.SC) > 0 else -c; N[list(fa)] += c
    last = set(G[-1]) | set(G[-2]); [H.N.__setitem__(i, unit(unit(N[i]) * (.25 if i in last else 1) + unit(H.m.v[i] - B.SC) * (1 if i in last else .5))) for i in range(len(N))]      # at its edge the volume rolls down to the skin: that must not catch the light

def full(B):
    """The skin of the heavy body, whose nape is the fullest of all: (tree of its head and neck, middle of its head, mix, face)."""
    if not hasattr(B, "short_full_"):
        mix, face, _ = FOLK["heavy"]; V = B.shaped(B.V, B.W, mix, face); F_ = [tuple(f) for f, z in zip(B.F, B.zone) if z in ("head", "neck")]; B.short_full_ = (BVHTree.FromPolygons([tuple(p) for p in V], F_), B.shaped([B.SC], [W(head=1)], mix)[0], mix, face)
    return B.short_full_
def spots(n, q):
    """Where on a face the distance to the skin is measured (weights of its corners). The large faces of the coarser levels are looked at closely, along both diagonals: a fold of the neck is narrower than they are."""
    W_ = [[1 / n] * n] + [[.5 if j in (i, (i + 1) % n) else 0 for j in range(n)] for i in range(n)] + ([[.375, .375, .125, .125], [.125, .125, .375, .375]] if n == 4 else [])
    if q:
        for tr in ([(0, 1, 2), (0, 2, 3), (0, 1, 3), (1, 2, 3)] if n == 4 else [(0, 1, 2)] if n == 3 else []):
            for i in range(5):
                for j in range(5 - i):
                    b = (i / 4, j / 4, 1 - (i + j) / 4)
                    if max(b) < 1: W_.append([b[tr.index(k)] if k in tr else 0 for k in range(n)])
    return [list(x) for x in dict.fromkeys(tuple(round(y, 4) for y in w) for w in W_)]
def keep_out(H, edge, K):
    """Between the points of the volume its faces lie deeper than its true shape: where the skin of the plain or of the heavy body would come through, the points around move out."""
    B, q = H.B, H.q; gap = (.004, .005, .012, .020)[q]; tree, mid, mix, face = full(B); X = []
    for fa in H.m.f:
        n = len(fa); low = [i in edge for i in fa]
        for w in spots(n, q):
            e = sum(a for a, l in zip(w, low) if l)
            if e <= .55: X.append((fa, w, low, 1 - .8 * e))      # the edge itself lies on the skin
    for k in range(6):
        push = {}; V2 = B.shaped(H.m.v, H.m.w, mix, face)
        for fa, w, low, g in X:
            d = gap * g - B.where(sum(a * H.m.v[i] for a, i in zip(w, fa)))[2]; c = sum(a * V2[i] for a, i in zip(w, fa)); o = unit(c - mid); h = tree.ray_cast(tuple(c + o * .30), tuple(-o), .60)
            if h[0] is not None and abs(h[1].dot(Vector(tuple(o)))) > .15 and h[3] < .42: d = max(d, .30 - h[3] + gap * g * .8)
            if d > .0005:
                for i, l in zip(fa, low):
                    if not l: push[i] = max(push.get(i, 0), min(d, .03))
        if not push: break
        for i, d in push.items(): H.m.v[i] = H.m.v[i] + unit(H.m.v[i] - B.SC) * d

def skins(B):
    """The skin of the head and the neck of all six bodies of the pictures: points, middles of edges and of faces, without the ears."""
    if not hasattr(B, "short_skins_"):
        W_ = {}; B.short_skins_ = []
        for f, z, r_ in zip(B.F, B.zone, B.reg):
            if z in ("head", "neck") and r_ != "ear":
                f = [int(i) for i in f]; W_[tuple(sorted(f))] = 1
                for i in range(len(f)): W_[(f[i],)] = 1; W_[tuple(sorted((f[i], f[(i + 1) % len(f)])))] = 1
        for mix, face, _ in FOLK.values(): V = B.shaped(B.V, B.W, mix, face); B.short_skins_.append((mix, face, B.shaped([B.SC], [W(head=1)], mix)[0], np.array([V[list(k)].mean(axis=0) for k in W_]), [B.where(B.V[list(k)].mean(axis=0))[:2] for k in W_]))
    return B.short_skins_
def cover(H, edge):
    """The other way round than keep_out: wherever a point of the skin (a fold of the neck, a round temple) would show through the volume, on any body, the corners of the face above it move out.
    Only well inside the hairline, and no corner further than a few millimetres: otherwise the skin beside the hairline drives single corners out like the peak of a cap."""
    B, m = H.B, H.m; F_ = [tuple(f) for f in m.f]; first = [np.array(p) for p in m.v]; most = (.008, .012, .016, .016)[H.q]; inner = [ph < H.edge_at(t) - .12 for t, ph in skins(B)[0][4]]
    for k in range(6):
        push = {}
        for mix, face, mid, P, _ in skins(B):
            V2 = B.shaped(m.v, m.w, mix, face); tree = BVHTree.FromPolygons([tuple(p) for p in V2], F_); O = P - mid; O = O / np.linalg.norm(O, axis=1)[:, None]
            for p, o, ok in zip(P, O, inner):
                if not ok: continue
                h = tree.ray_cast(tuple(p + o * .4), tuple(-o), .8)
                if h[0] is None or not .397 < h[3] < .46: continue
                fa = F_[h[2]]; near = [1 / (1e-6 + float(np.sum((V2[i] - np.array(h[0])) ** 2))) for i in fa]; e = sum(a for a, i in zip(near, fa) if i in edge) / sum(near); d = h[3] - .4 + .003 * (1 - e)
                if d <= .0004 or e > .6: continue
                for i in fa:
                    if i not in edge: push[i] = max(push.get(i, 0), min(d * 1.1, .02))
        if not push: break
        for i, d in push.items(): o = unit(first[i] - B.SC); m.v[i] = first[i] + o * min(most, float(np.dot(m.v[i] - first[i], o)) + d)

# ---------- lines ----------
def on(H, u, d, skin=False):
    """The place in direction u, d above the volume. skin: d counts from the skin, but never comes under the volume."""
    t, ph = math.atan2(u[0], u[2]), math.acos(max(-1, min(1, u[1]))); v = H.vol(t, ph); return H.B.at_ph(t, ph, max(d + LEAST[H.q] - LEAST[0], v + .010 if v > .02 else 0) if skin else d + v)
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
def lock(H, P, w=.13, h=.026, shape=LEAF, kind="straight", tone=1.0, stand=.35, cols=3, n=7, us=.52, v=(.07, .84), tilt=.85, reg="", roll=0.0, point=True, back=None, solid=False):
    """A solid lock along P. shape: how its width changes; stand: 0 = its sides come down to the volume (a closed roof), 1 = they stay as high as its middle;
    point: it ends in one point; solid: it also has a back (for locks that stand free)."""
    B, q = H.B, H.q; n = (n, max(4, round(n * .62)), max(3, round(n * .48)), 3)[q]; Q = spline(P, n); w_, h_, ro = F(w), F(h), F(roll); slim = min(1, sum(np.linalg.norm(np.subtract(b_, a_)) for a_, b_ in zip(P, P[1:])) / (1.45 * w_(.4)))
    if slim < .42: return
    X = (-1, -.5, 0, .5, 1) if cols == 5 and q == 0 else (-1, 0, 1); a, b = H._strip(kind); m = lerp(a, b, .5 + H.r.uniform(-.09, .09)); ua_, ub_ = m - (b - a) * us / 2, m + (b - a) * us / 2; tone = tone * H.r.uniform(.95, 1.05); R, K = [], []; o0 = None; SC = B.SC; H.pts += Q
    for i, p in enumerate(Q):
        k = i / (n - 1); t = unit(Q[min(i + 1, n - 1)] - Q[max(i - 1, 0)]); c = SC + V3(0, min(0, p[1] - SC[1] + .25), 0); rad = unit(p - c) if back is None else np.array(back, float); fl = rad - t * np.dot(rad, t); g = np.linalg.norm(fl)
        if o0 is None: o = unit(fl)
        else: o1 = unit(o0 - t * np.dot(o0, t)); g = smooth(.25, .8, g); o = unit(o1 * (1 - g) + unit(fl) * g)      # where a lock stands up, it keeps its side
        o0 = o; sd = np.cross(t, o); rr = ro(k); o, sd = o * math.cos(rr) + sd * math.sin(rr), sd * math.cos(rr) - o * math.sin(rr); W2, hh = w_(k) * slim * shape(k) * .5, h_(k) * slim * lerp(.55, 1, smooth(0, .35, k)) * lerp(1, .35, smooth(.6, 1, k)); t0, p0, r0 = B.where(p); off = r0 - B.radius(t0, p0) * 0 - H.vol(t0, p0) if p[1] > SC[1] - .24 else 9; fr = 1 if solid else max(smooth(.055, .12, off), smooth(SC[1] - .04, SC[1] - .16, p[1])); row = []; last = point and i == n - 1; sag = (0, .004, .018, .034)[q] * (1 - fr)      # sag: with few points the faces of the volume lie deeper than its true shape
        for x in ((0,) if last else X):
            d = 1 - x * x; free = p + sd * W2 * x + o * (hh * d - W2 * .22 * x * x)
            if fr < 1: s = p + sd * W2 * x; t1, p1, _ = B.where(s); lie = SC + drc(t1, p1) * (B.radius(t1, p1) + H.vol(t1, p1) + lerp(off * stand - .004, off, d) + hh * d - sag * (1 if last or i == 0 else 1 - d)); free = lerp(lie, free, fr)
            row.append(H._v(free, B, n=unit(o + sd * x * tilt)))
        R.append(row)
        if solid: K.append(row[0] if last else H._v(p - o * hh * .8, B, n=-o))
    ve = lambda i: lerp(v[0], v[1], i / (n - 1)); uu = [lerp(ua_, ub_, (x + 1) / 2) for x in X]; um = (ua_ + ub_) / 2
    for i in range(n - 1):
        for j in range(len(X) - 1):
            A, C = R[i], R[i + 1]
            if len(C) == 1: H.m.face((A[j], A[j + 1], C[0]), slot="hair", tone=tone, reg=reg); H.uv.append([(uu[j], ve(i)), (uu[j + 1], ve(i)), (um, ve(i + 1))])
            else: H.m.face((A[j], A[j + 1], C[j + 1], C[j]), slot="hair", tone=tone, reg=reg); H.uv.append([(uu[j], ve(i)), (uu[j + 1], ve(i)), (uu[j + 1], ve(i + 1)), (uu[j], ve(i + 1))])
        if solid:
            for a_, b_, u in ((R[i][0], R[i + 1][0], uu[0]), (R[i][-1], R[i + 1][-1], uu[-1])):      # its back
                if len(R[i + 1]) == 1: H.m.face((a_, K[i], K[i + 1]), slot="hair", tone=tone * .9, reg=reg); H.uv.append([(u, ve(i)), (um, ve(i)), (um, ve(i + 1))])
                else: H.m.face((a_, K[i], K[i + 1], b_), slot="hair", tone=tone * .9, reg=reg); H.uv.append([(u, ve(i)), (um, ve(i)), (um, ve(i + 1)), (u, ve(i + 1))])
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
VARY = (1.26, .84, 1.10, .68, 1.18, .92)      # no two neighbours are equally wide: equal ones look like roof tiles or corduroy
TRESS = curve(.30, .92, 1.0, .88, .54, .10)      # starts narrow, so that no blunt root shows
ROPE = curve(.50, .92, 1.0, 1.0, .92, .60)
def drift(u, a=0.0):
    """A slow wave over the head (-1.6 … 1.6): neighbours lean the same way, so that they flow together into tufts."""
    t = math.atan2(u[0], u[2]); return math.sin(2.7 * t + 5 * u[1] + a) + .6 * math.sin(5.1 * t - 3 * u[1] + 2 * a)
def east(u): return unit(V3(u[2], .0001, -u[0]))
def toward(d, sig, high):
    """A soft hill of the volume round the direction d: big shapes belong to the volume, the locks only lie on them."""
    c = drc(*d); return lambda t, ph: high * gauss(math.acos(max(-1, min(1, float(np.dot(drc(t, ph), c))))), sig)
def tress(H, ln, rows, a0=1.02, bend=.28, spin=0.0, h=.020, lift=(-.012, .010, .017, .020), kind="straight", stand=.38, phase=0.0, close=.55, shape=None, over_=.018):
    """Sides and back in a few rows of long soft locks that run together towards the nape. rows: (height of the roots, how many, how long, how wide)."""
    if H.q > 1: return
    r = H.r; lf = curve(*lift)
    def way(u, k): return V3(-u[0] * close * smooth(.15, -.55, u[1]), -1, -.75 * smooth(-.35, .45, u[2])) + east(u) * (spin * smooth(-.75, .5, u[1]) + bend * drift(u, phase))
    for j, (y, c, long, w) in enumerate(rows):
        m = cnt(H, c, (1, .6))
        for i in range(m):
            t = pi + lerp(-(pi - a0), pi - a0, (i + .25 + .5 * (j % 2) + r.uniform(-.13, .13)) / m); y_ = y + r.uniform(-.03, .03); g = VARY[(i * 5 + j * 2) % 6]
            if y_ < ln(t) + .05: continue
            lock(H, stream(H, (t, y_), way, long * r.uniform(.82, 1.18), lambda k, u_=r.uniform(-.003, .008) + (1 - g) * .012: lf(k) + u_ * k, 8, stop=lambda t: ln(t) + lerp(.012, -over_, smooth(2.15, 2.6, abs(wrap(t))))), w * g * fat(H, (1, 1.35)), h, shape or TRESS, kind, (.96, 1.03, .99, 1.05, .94, 1.01)[(i * 5 + j) % 6], n=7, stand=stand)
def ringlet(H, root, way, long, w, amp=.026, turns=1.0, lift=(-.014, .016, .024, .016, -.020), h=None, n=9, hand=1, a0=0.0, tone=1.0, kind="wavy", stop=None, rise=.5, stand=.12, mid=False):
    """A thick round curl that winds along the head and rolls in at its end. mid: root is its middle, not its beginning."""
    if mid: u = H._u(root); d = np.array(way(u, 0), float); d = unit(d - u * np.dot(d, u)); root = on(H, unit(u - d * long / 2 / .42), 0.0)
    lf = curve(*lift); P = stream(H, root, way, long, 0.0, 15, stop=stop); m = len(P); Q = []
    for i, p in enumerate(P): k = i / (m - 1); t = unit(P[min(i + 1, m - 1)] - P[max(i - 1, 0)]); o = unit(p - H.B.SC); s = unit(np.cross(t, o)); a = a0 + hand * 2 * pi * turns * k; e = smooth(0, .2, k) * smooth(1.02, .75, k); Q.append(p + o * (lf(k) + amp * rise * (1 + math.sin(a)) * e) + s * amp * math.cos(a) * e)
    lock(H, Q, w, h or w * .40, ROPE, kind, tone, n=n, stand=stand, tilt=1.05, v=(.10, .70), point=True)
def heading(H, place, fl, a=0.0):
    """One direction for a whole short curl: that of the field at its place, turned by a. So no curl folds where the field turns round the crown."""
    u = H._u(place); d = unit(fl(u, 0)); d = unit(d * math.cos(a) + np.cross(u, d) * math.sin(a)); return lambda u, k: d
def turned(d, u, a): return d + np.cross(u, d) * a
def nape_room(t, ph, k=.012):
    """A little more height where the back of the head bends in to the neck: skin must not come through there on any head."""
    return k * smooth(2.0, 2.6, abs(wrap(t))) * smooth(1.55, 2.0, ph)
def stubble(H, n, inside, way, long=.060, w=.050, seed=17, tone=(.95, 1.02), lift=.0074):
    """Clipped hair: small flat tufts, one triangle each, that end in single hairs and lean a little differently. They break the smooth light of the volume, which otherwise looks like a rubber cap."""
    if H.q: return
    r = np.random.default_rng(seed); k_ = 1
    for t, y, ph in scatter(H, n, inside, seed, 5):
        u = drc(t, ph); d = np.array(way(u, 0), float); d = unit(d - u * np.dot(d, u)); d = unit(d + np.cross(u, d) * r.uniform(-.28, .28)); s = np.cross(d, u); R = .36; a, b = H._strip("short"); x0 = r.uniform(0, .45); ua_, ub_ = lerp(a, b, x0 + .02), lerp(a, b, x0 + .53); tn = r.uniform(*tone); N = unit(u + s * r.uniform(-.07, .07)); hw = w * k_ * r.uniform(.8, 1.2) / 2 / R
        I = [H._v(on(H, unit(u + s * hw), .0065), H.B, n=unit(N + s * .25)), H._v(on(H, unit(u - s * hw), .0065), H.B, n=unit(N - s * .25)), H._v(on(H, unit(u + d * long * k_ * r.uniform(.8, 1.25) / R), lift), H.B, n=N)]
        H.m.face(tuple(I), slot="hair", tone=tn); H.uv.append([(ua_, .42), (ub_, .42), ((ua_ + ub_) / 2, .99)])
def egg(H, rx, ry, rb, rf, least=.016):
    """A height that rounds the head off to an egg of half widths rx (side), ry (up), rb (back), rf (front): the skull alone looks boxy."""
    def f(t, ph): d = drc(t, ph); x = 1 / math.sqrt((d[0] / rx) ** 2 + (d[1] / ry) ** 2 + (d[2] / (rf if d[2] > 0 else rb)) ** 2) - H.B.radius(t, ph); return (x + least + math.sqrt((x - least) ** 2 + .0006)) / 2
    return f
def capped(top, side, bd, soft=.13):
    """High on top, short at the sides; bd(t): the angle from the crown where one turns into the other."""
    g = F(side) if not callable(side) else None; s = side if callable(side) else (lambda t, ph: side); return lambda t, ph: lerp(s(t, ph), top(t, ph), smooth(bd(abs(t)) + soft, bd(abs(t)) - soft, ph))
def hang(H, P, end, bulge=.02, tuck=.05, gap=.045, step=.07, drift=0.0, close=0.0):
    """Hangs on from the end of P down to `end` (body units above the chin): bulge = how far it swings out on the way, tuck = how far the end turns in to the neck, close = how much it is drawn to the head beside the face."""
    p = P[-1]; a = math.atan2(p[0], p[2] - H.AX); r0 = math.hypot(p[0], p[2] - H.AX); y0 = p[1] - CHIN; n = max(2, round((y0 - end) / step)); sg = 1 if a > 0 else -1; wf = smooth(1.9, 1.05, abs(a)); L = [(a, y0, r0, 0.0)]
    if y0 <= end + .03: return list(P)
    for i in range(1, n + 1):
        k = i / n; y = lerp(y0, end, k); aa = a + sg * (drift * k + ((H.front(y) - H.front(y0)) * wf if H.front else 0)); lo = H.around(aa, y) + gap * lerp(1, .6, wf) + .03 * smooth(.02, -.10, y); r = r0 + bulge * math.sin(pi * min(1, k * 1.15)) - tuck * k ** 2.4; r = lerp(r, min(r, lo + .02), close * wf * smooth(0, .7, k)); L.append((aa, y, r, max(0, lo - r)))
    more = lambda i: max(d * gauss((i - j) / n, .45) for j, (_, _, _, d) in enumerate(L))      # where cheek, ear or shoulder is in the way, the whole lock swings round it, without a dent
    return list(P) + [V3(math.sin(aa) * (r + more(i)), CHIN + y, H.AX + math.cos(aa) * (r + more(i))) for i, (aa, y, r, _) in enumerate(L)][1:]
def mantle(H, end, front, top=.80, tone=.74, n=None, k=None, tip=.93, inset=.012, **kw):
    """The closed sheet under hanging hair, from inside the volume down to end(t), round the back from one side of the face to the other."""
    q = H.q; tone = lerp(tone, .92, (0, 0, .5, .8)[q]); H.front = lambda y: float(np.ravel(front(y))[0]); n = n or (28, 16, 8, 5)[q]; K = k or (9, 6, 3, 2)[q]; a0 = H.front(.40); u0, u1 = sheets.STRIPS["straight0"]; a, b = lerp(u0, u1, .24), lerp(u0, u1, .76); C = []
    for i in range(n + 1):
        s_ = (i / n - .5) * 2; s_ = math.copysign(abs(s_) ** .85, s_); t = wrap(pi + s_ * (pi - a0)); P = [H.B.on_head(t, y, H.vol(t, H.B.ph_of(t, y)) - lerp(.014, inset if q < 2 else 0, smooth(top, .62, y))) for y in np.linspace(top, .52, 5)]; P = hang(H, P, end(t), **kw); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; C.append(np.column_stack([np.interp(np.linspace(0, L[-1], K + 1), L, np.array(P)[:, c]) for c in range(3)]))
    C = np.array(C); C[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4
    I = [[H._v(p, H.B, n=unit(V3(p[0], (p[1] - H.B.SC[1]) * .5 if p[1] > H.B.SC[1] else 0, p[2] - H.AX))) for p in c] for c in C]; g = lambda j: .10 + (tip - .10) * j / K
    for i in range(n):
        for j in range(K): u = (a, b) if i % 2 else (b, a); H.m.face((I[i][j], I[i + 1][j], I[i + 1][j + 1], I[i][j + 1]), slot="hair", tone=tone, reg="under"); H.uv.append([(u[0], g(j)), (u[1], g(j)), (u[1], g(j + 1)), (u[0], g(j + 1))])
def spike(H, root, lean, long, up_=1.0, bend=.5, sink=.03):
    """The line of a lock that stands up: out of the volume, more and more to the side `lean` (a direction)."""
    u = H._u(root); p = on(H, u, -sink); d = unit(u * up_ + np.array(lean, float) * .35); g = np.array(lean, float); P = [p]
    for i in range(6): P.append(P[-1] + d * (long + sink) / 6); d = unit(d + g * bend / 6)
    return P
BD = lambda hi, lo, a=.40, b=.95: (lambda t: lerp(hi, lo, smooth(a, b, t)))      # where the long top ends: far down over the forehead, high up at the sides
DOWN = lambda u, k: V3(-u[0] * .25 * smooth(.2, -.5, u[1]), -1, -.75 * smooth(-.35, .45, u[2]))

@cut("short", seed=6)
def short(H):
    """The plain short cut: tidy sides, a finger's breadth of loose hair on top that stands up a little over the forehead."""
    r = H.r; ln = hairline(burn=.45, ear=.64, back=.13); f = fat(H); shell(H, ln, capped(egg(H, .330, .412, .395, .455), .020, BD(1.25, .95)), round_=.26, jag=.004)
    tress(H, ln, [(.84, 10, .40, .160), (.66, 11, .38, .150), (.47, 11, .30, .140), (.34, 8, .22, .125)], spin=.30, h=.017); fl = whorl(drc(pi - .3, .42), .45); whirl(H, (pi - .3, .93), (8, 8, 6, 0)[H.q], .30, .145, .9, kind="short")
    for t, y, ph in scatter(H, (17, 9, 6, 2)[H.q], lambda t, y, ph: ph < BD(.60, .92, .5, .9)(abs(t)) and y > ln(t) + .06 and abs(t) < 2.0, 5):
        a = .45 * drift(drc(t, ph), 1) - .25; lock(H, stream(H, (t, y), lambda u, k: turned(fl(u, k), u, a), r.uniform(.27, .36), curve(-.012, .012, .019, .018 + r.uniform(0, .014)), 6), .140 * f * r.uniform(.8, 1.2), .026, SPIKE, "short", r.uniform(.96, 1.04), n=6, stand=.15)
    c = cnt(H, 11, (1, .72, .55, .42))
    for i in range(c): s = lerp(-1, 1, (i + .5) / c) + r.uniform(-.03, .03); lf = 1 - .45 * s * s; lock(H, stream(H, (s * .72, ln(s * .72) + .004), lambda u, k: V3(-.45 + .40 * s - .5 * k, 1, -.45), r.uniform(.22, .32), curve(-.004, .020 * lf, .034 * lf, (.036 + r.uniform(0, .012)) * lf), 6), .150 * f * r.uniform(.85, 1.2), .032, SPIKE, "short", 1.03, n=6, stand=.05)

@cut("crop", seed=8)
def crop(H):
    """Combed forward from the crown, choppy, with a short ragged fringe; fuller at the sides than the plain short cut."""
    r = H.r; ln = hairline(burn=.42, ear=.62, back=.10); f = fat(H, (1, 1.35, 1.8, 2.4)); shell(H, ln, egg(H, .322, .400, .392, .452, .030), round_=.30, tone=.84); w = drc(pi + .25, .55); fl = whorl(w, -.55, .10); whirl(H, (pi + .25, .88), (8, 8, 7, 0)[H.q], .34, .155, -.9, kind="short")
    for t, y, ph in scatter(H, (42, 24, 9, 0)[H.q], lambda t, y, ph: y > ln(t) + .06 and not (abs(t) < .72 and ph > .72) and np.dot(drc(t, ph), w) < .92, 9):
        a = .40 * drift(drc(t, ph), 2); lock(H, stream(H, (t, y), lambda u, k: turned(fl(u, k), u, a) + V3(0, -.3, 0), r.uniform(.28, .40), curve(-.012, .010, .020, .026 + r.uniform(0, .012)), 7, stop=lambda t: ln(t) - .015), .150 * f * r.uniform(.72, 1.25), .024, LEAF, "short", r.uniform(.95, 1.05), n=7, stand=.38)
    c = cnt(H, 12, (1, .65, .55, .31))
    for i in range(c): s = lerp(-1, 1, (i + .5) / c); a = r.uniform(-.7, .7); lock(H, stream(H, (s * .84, .970 - .02 * (i % 2) - .05 * s * s), lambda u, k: V3(s * .5 + a * k, -.55 - .3 * k, 1), r.uniform(.25, .34) * (1 - .15 * s * s), curve(.045, .074, .064, .042, .030), 8, skin=True), .125 * f * r.uniform(.75, 1.25), .024, SPIKE, "short", r.uniform(.98, 1.05), n=7, stand=.6)

@cut("buzz", seed=5)
def buzz(H):
    """Clipped to a few millimetres: the shape of the head itself, an uneven hairline that ends in single short hairs."""
    ln = hairline(burn=.46, ear=.65, back=.16); rd = egg(H, .306, .368, .356, .412, .007); shell(H, ln, lambda t, ph: rd(t, ph) + nape_room(t, ph, .008), round_=lambda t: lerp(.12, .42, smooth(2.1, 2.6, abs(t))), tone=.80, kind="short", n=((5, 6, 4, 4, 8), (4, 6, 4, 4, 6), None, None)[H.q], rows=(10, 7, 4, 3)[H.q], edge=.99, us=.72, slot_v=(.24, .60), thin=2, jag=.007); speckle(H, 9, .95, 1.03)
    stubble(H, 190, lambda t, y, ph: y > ln(t) + .035 and ph > .12, whorl(drc(pi - .3, .42), .35, .15))

@cut("fade", seed=7)
def fade(H):
    """Small curls on top, the sides clipped shorter and shorter until the skin shows."""
    r = H.r; far = H.q > 1; ln = hairline(burn=.50, ear=.67, back=.20) if not far else hairline(burn=.60, ear=.72, back=.34); bd = BD(1.40, .96, .5, .95); bump = lambda t, ph: .050 * (grain(t, ph) - .5) if far else .010 * math.sin(9 * t) * math.sin(11 * ph); top = egg(H, .305, .420, .385, .462, .012)
    shell(H, ln, capped(lambda t, ph: top(t, ph) + (.026 if far else .004) + bump(t, ph), lambda t, ph: .006 + nape_room(t, ph, .010) + .003 * smooth(1.75, 2.15, ph), bd, .09), round_=lambda t: lerp(.14, .42, smooth(2.1, 2.6, abs(t))), tone=.88, kind="short", n=((5, 6, 4, 4, 8), (4, 5, 4, 3, 5), (3, 2, 2, 1, 2), None)[H.q], rows=(10, 7, 6, 4)[H.q], edge=.99, us=.72, slot_v=(.25, .60), thin=(4, 3, 0, 0)[H.q], jag=.008 if not far else 0)
    if H.q > 2: speckle(H, 1.0, .92, 1.08); return
    stubble(H, 80, lambda t, y, ph: ph > bd(abs(t)) and y > ln(t) + .07, DOWN, .060, .055)
    c = drc(pi, .25); fl = whorl(c, .2); m = (9, 8, 3)[H.q]; R_ = [(t, y, r.uniform(-1.6, 1.6)) for t, y, ph in scatter(H, (50, 21, 11)[H.q], lambda t, y, ph: ph < bd(abs(t)) - .01 and y > ln(t) + (.035 if abs(t) < .8 else .015), 11)] + [(lerp(-.86, .86, (i + .5) / m), ln(lerp(-.86, .86, (i + .5) / m)) + .012, (.9, -1.1, 1.3)[i % 3]) for i in range(m)]
    for i, (t, y, a) in enumerate(R_): ringlet(H, (t, y), heading(H, (t, y), fl, a * .75), .140 * r.uniform(.85, 1.2) * (1, 1.40, 1.5)[H.q], .082 * (1, 1.70, 2.1)[H.q] * r.uniform(.85, 1.15), .015 * (1, 1.3, 1.0)[H.q], 1.0, (-.014, .008, .016, .010, -.014), .032, (7, 9, 9)[H.q], 1 if i % 2 else -1, r.uniform(0, 6.3), r.uniform(.92, 1.08), "short", stop=lambda t: ln(t) - .015)

@cut("side", seed=2)
def side(H):
    """A straight parting on the left; the top is combed over it in one long wave that is highest at the front."""
    r = H.r; ln = hairline(burn=.45, ear=.63, back=.12); px = .150; f = fat(H, (1, 1.35, 1.7, 2.3)); X = lambda t, ph: math.sin(ph) * math.sin(t) * .345; base_ = capped(egg(H, .335, .418, .395, .462), .020, BD(1.28, .98)); wave = toward((-.25, .70), .42, .030)
    shell(H, ln, lambda t, ph: base_(t, ph) + wave(t, ph) - (base_(t, ph) - .012) * .75 * gauss(X(t, ph) - px, .030) * smooth(-.35, .05, math.cos(t) * math.sin(ph)) - .4 * (base_(t, ph) - .02) * smooth(px, px + .06, X(t, ph)), round_=.26)
    tress(H, ln, [(.74, 9, .36, .150), (.54, 10, .34, .145), (.38, 9, .25, .135)], spin=-.25, bend=.18, h=.013, lift=(-.012, .008, .013, .015), phase=1.5, over_=.010)
    for lf, w, sh, tn, m in ((.004, .230, 0, .97, 8), (.013, .115, .5, 1.05, 6)):
        if sh and H.q > 1: continue
        c = cnt(H, m, (1, .65, .7, .55))
        for i in range(c):
            k = (i + sh * .8 + .1) / c; z = lerp(.270, -.13, k); fr = 1 - smooth(0, .7, k); P = arc(H, tuple(H.parting(px - .006, z)), (-lerp(.98, 2.45, k), lerp(.72, .56, k) + r.uniform(-.04, .03)), curve(-.020, lf + .008 + .010 * fr, lf + .016 + .012 * fr, lf + .012, lf), sway=.20 * fr); lock(H, P, w * f * r.uniform(.85, 1.12), curve(.004, .014, .019, .017, .010), LEAF, tone=tn, n=8, stand=.25, cols=5 if not sh else 3)
    c = (8, 5, 3, 0)[H.q]
    for i in range(c): s = lerp(1, -1, (i + .5) / c); lock(H, arc(H, (pi - .55, .965), (pi + 1.15 * s - .15, (.36, .52, .42, .58)[i % 4] + .10 * abs(s)), curve(-.020, .016 + .003 * i, .022 + .003 * i, .010), sway=.10), .200 * f * VARY[(i * 5) % 6], .018, LEAF, tone=(.97, 1.03, 1.0)[i % 3], n=8, stand=.35)      # behind the parting everything turns round the crown and falls to the back
    for i in range(cnt(H, 5, (1, .6, 0, 0)) if H.q < 2 else 0): k = (i + .4) / cnt(H, 5, (1, .6)); lock(H, arc(H, tuple(H.parting(px + .008, lerp(.250, -.16, k))), (lerp(1.08, 2.0, k), .66 + r.uniform(-.04, .02)), curve(-.010, .006, .010, .008)), .165 * f, .014, LEAF, tone=.98, n=5)

@cut("slick", seed=3)
def slick(H):
    """Combed straight back with a wide comb, from the forehead and the temples to the nape, where it ends in a small tail."""
    r = H.r; ln = hairline(burn=.44, ear=.63, back=.09); f = fat(H, (1, 1.35, 1.75, 2.4)); shell(H, ln, lambda t, ph, e_=egg(H, .312, .398, .400, .448, .024), b=toward((0, .8), .5, .014): e_(t, ph) + b(t, ph), round_=lambda t: lerp(.20, .34, smooth(.5, 1.1, abs(t)))); back = lambda u, k: V3(-u[0] * (.75 * smooth(.2, -.6, u[2]) + 1.1 * smooth(-.2, -.7, u[1])), -.9 * smooth(.1, -.9, u[2]) - .15 * smooth(.5, .1, u[1]), -1)
    c = cnt(H, 10, (1, .7, .6, .34))
    for i in range(c): s = lerp(-1, 1, (i + .5) / c) + r.uniform(-.03, .03); t = s * .82; g = VARY[(i * 5) % 6]; lock(H, stream(H, (t, ln(t) + .002 + r.uniform(-.006, .008)), back, .84 * r.uniform(.85, 1.12), curve(-.008, .026 * (1 - .4 * s * s), .024, .016 + (1 - g) * .02, .012, .008), 12), .168 * f * g, .018, curve(.62, .95, 1, 1, .85, .30), tone=(.97, 1.03, 1.0, 1.05, .95)[i % 5], n=10, stand=.30, v=(.03, .86))      # from the forehead over the top
    c = cnt(H, 9, (1, .65, .5, .34))
    for i in range(c): s = lerp(-1, 1, (i + .5) / c); lock(H, stream(H, (s * 1.45, .97 - .10 * abs(s)), back, .74 * r.uniform(.88, 1.12), curve(-.014, .014, .018, .016, .012), 10, stop=lambda t: ln(t) + .02), .165 * f * VARY[(i * 5 + 2) % 6], .018, LEAF, tone=lerp(.96, 1.04, (i * 3 % 5) / 4), n=8, stand=.30)      # over the back of the head
    for i in range((6, 4, 1, 0)[H.q]): s = lerp(-1, 1, (i + .5) / (6, 4, 1, 1)[H.q]); lock(H, stream(H, (pi + s * .62, .86 - .06 * (i % 2)), lambda u, k: V3(-u[0] * 1.2, -1, -.2), .56 * r.uniform(.9, 1.1), curve(-.014, .014, .020, .022, .020), 9), .160 * f * VARY[(i * 5 + 1) % 6], .020, LEAF, tone=(.97, 1.03)[i % 2], n=8, stand=.32)      # down to the nape
    if H.q < 2:
        for sd in (1, -1):
            for ts, y0, l in ((1.00, .70, .55), (1.12, .63, .55), (1.0, .60, .34), (1.50, .68, .50), (2.0, .52, .42), (1.95, .64, .45))[::1 if H.q == 0 else 2]: lock(H, stream(H, (sd * ts, y0), lambda u, k: V3(-u[0] * .8 * smooth(.0, -.6, u[2]), -.20 - .75 * smooth(.2, -.6, u[2]), -1), l, curve(-.008, .012, .016, .012), 8, stop=lambda t: ln(t)), .130 * f, .018, LEAF, tone=.97, n=7, stand=.35)      # the temples and over the ears, back to the nape
    c = cnt(H, 7, (1, .6, .5, .30))
    for i in range(c): s = lerp(-1, 1, (i + .5) / c) + r.uniform(-.08, .08); g = VARY[(i * 5 + 3) % 6]; lock(H, stream(H, (pi + s * .78, .44 + r.uniform(-.03, .03)), lambda u, k: V3(-u[0] * 1.6 + .25 * math.sin(5 * s), -1, .1), .30 * (1 - .30 * s * s) * r.uniform(.62, 1.22), curve(-.006, .012, .018, .022), 7), .145 * f * g, .020, SPIKE, tone=(.95, 1.02)[i % 2], n=6, stand=.4, v=(.05, .72))

@cut("quiff")
def quiff(H):
    """Clipped sides; the hair of the forehead is brushed up, high over the head, to one side, and rolls back."""
    r = H.r; ln = hairline(burn=.46, ear=.645, back=.14); roll = toward((-.08, .74), .36, .074); under_ = capped(egg(H, .312, .414, .386, .466), .014, BD(1.30, .92), .10); f = fat(H, (1, 1.3, 1.5, 1.9))
    shell(H, ln, lambda t, ph: under_(t, ph) + roll(t, ph) + nape_room(t, ph, .008), round_=lambda t: lerp(.17, .30, smooth(.3, 1.0, abs(t))), n=((5, 6, 5, 4, 7), (4, 5, 3, 3, 4), None, None)[H.q], rows=(10, 7, 5, 4)[H.q], thin=(2, 1, 0, 0)[H.q], edge=.99, us=.72, slot_v=(.20, .62), kind="short", tone=.86, jag=.006)
    c = (8, 5, 4, 0)[H.q]
    for i in range(c): s = lerp(-1, 1, (i + .5) / c); lock(H, arc(H, (s * 2.0, .955), (pi - s * 1.45, lerp((.40, .56, .47)[i % 3], .70, abs(s)) + r.uniform(-.03, .02)), curve(-.01, .016, .018, .008), sway=.10), .170 * f * VARY[(i * 5) % 6], .020, LEAF, tone=(.95, 1.0)[i % 2], n=6)      # the crown falls to the back
    c = cnt(H, 8, (1, .62, .5, .45))
    for i in range(c):      # the roll
        s = lerp(-1, 1, (i + .5) / c); t = s * .74 + .02; g = VARY[(i * 5 + 1) % 6]
        lock(H, arc(H, (t, ln(t) + .004), (pi - s * .85 + .35, .90 - .05 * abs(s) + r.uniform(-.04, .02)), curve(-.012, .016, .026, .022, .012 + (1 - g) * .02, -.004), sway=.14 + .05 * s), .185 * f * lerp(1, g, .7), .032, curve(.62, 1.0, 1.05, .92, .62, .12), tone=(1.0, 1.04, .97)[i % 3], cols=5, n=10, stand=.12, v=(.05, .80))
    if H.q < 2:
        for t, d, l in ((-.50, .040, .9), (-.20, .052, 1), (.07, .056, 1.0), (.36, .046, .96))[::1 if H.q == 0 else 2]: lock(H, arc(H, (t, ln(t) + .010), (pi - t * 1.2 + .4, .87), curve(-.01, d * .7, d, d * .86, d * .50, .008), sway=.20), .080 * f, .022, SPIKE, tone=1.07, n=8, stand=.6)

@cut("spiky", seed=9)
def spiky(H):
    """Brushed up and back with gel: broad tufts that lie over each other at the root and stand off in points, highest over the forehead."""
    r = H.r; ln = hairline(burn=.45, ear=.64, back=.12); f = fat(H, (1, 1.3, 1.55, 2.0)); shell(H, ln, capped(egg(H, .318, .400, .388, .445), .022, BD(1.25, 1.10)), round_=.24); tress(H, ln, [(.56, 10, .30, .150), (.42, 9, .26, .140)], bend=.35, h=.020, lift=(-.010, .008, .018, .030), kind="short", shape=SPIKE)
    def way(a): return lambda u, k: V3(u[0] * .75 + a, .95 * smooth(-.35, .45, u[2]) + .25 * abs(u[0]) - .70 * smooth(.0, -.7, u[2]), -1)
    def tuft(t, y, long, up_, w, tn, a=0.0): lock(H, stream(H, (t, y), way(a + r.uniform(-.18, .18)), long * r.uniform(.80, 1.20), curve(-.014, up_ * .20, up_ * .52, up_ * r.uniform(.85, 1.18)), 7), w * f, .046, THORN, "short", tn * r.uniform(.96, 1.04), n=7, stand=.55, tilt=1.1, solid=H.q < 1)
    for t, y, ph in scatter(H, (27, 15, 9, 4)[H.q], lambda t, y, ph: ph < BD(.95, 1.22, .6, 1.4)(abs(t)) and y > ln(t) + .07 and not (abs(t) < .75 and ph > .88), 4): fr = smooth(-.5, .5, math.cos(t) * math.sin(ph)); tuft(t, y, lerp(.27, .30, fr), lerp(.100, .175, fr) * lerp(1, .72, smooth(.8, 1.3, abs(math.sin(t)) * ph)), .150 * r.uniform(.8, 1.2), 1.0, .22 * drift(drc(t, ph), 3))
    c = cnt(H, 9, (1, .7, .56, .45))
    for i in range(c): s = lerp(-1, 1, (i + .5) / c); t = s * .84; tuft(t, ln(t) + .006, .32 - .06 * abs(s), .200 - .075 * s * s, .135 * VARY[(i * 5) % 6], 1.03, .16 * math.sin(i * 2.1))

@cut("messy", seed=4)
def messy(H):
    """Grown out and never combed: locks in all directions round a whorl, tips that stand off, a loose fringe."""
    r = H.r; ln = hairline(burn=.40, ear=.60, back=.07); c = drc(pi - .55, .32); fl = whorl(c, .35, .25); eg = egg(H, .345, .425, .420, .466, .034)
    shell(H, ln, lambda t, ph: eg(t, ph) + .012 * math.sin(3 * t + 1) * smooth(.3, .9, ph), round_=.34); whirl(H, (pi - .55, .96), (7, 7, 6, 0)[H.q], .34, .15, .9, lift=(-.012, .018, .030, .050))
    f = fat(H, (1, 1.35, 1.9, 2.5)); n = (45, 21, 12, 3)[H.q]
    for i, (t, y, ph) in enumerate(scatter(H, n, lambda t, y, ph: y > ln(t) + .07 and not (abs(t) < .75 and ph > .70) and np.dot(drc(t, ph), c) < .95 and (H.q < 3 or ph > .8))):
        a = .30 * drift(drc(t, ph), 4) + r.uniform(-.35, .35); lk = r.uniform(.30, .46); up_ = r.uniform(.012, .060); wy = lambda u, k: turned(unit(fl(u, k)), u, a + .5 * a * k)
        lock(H, stream(H, (t, y), wy, lk, curve(-.012, .020, .028, .030 + up_ * .5, .024 + up_), 8, stop=lambda t: ln(t) - .03), .145 * f * r.uniform(.70, 1.22), .028, SPIKE, "straight", r.uniform(.94, 1.05), n=7, stand=.42)
    m = cnt(H, 11, (1, .7, .55, .36))
    for i in range(m):      # the fringe
        s = lerp(-1, 1, (i + .5) / m); t = s * .95; dx = (.55 if i % 3 else -.5) + r.uniform(-.2, .2)
        lock(H, stream(H, (t, .95 - .05 * abs(s)), lambda u, k: V3(dx * (.3 + k), -.75 - .5 * k, 1.0 - k), r.uniform(.27, .37), curve(.05, .090, .086, .062, .046, .042), 10, skin=True), .125 * f * r.uniform(.75, 1.2), .026, SPIKE, "straight", r.uniform(.97, 1.06), n=8, stand=.7)

def parted(H, px, z0, z1, end, y0, y1, layers, f, t0=1.02, t1=3.06, sway=.12, rise=.016, h=.018, shape=curve(.62, .92, 1.0, 1.0, .86, .30), n=9, hk={}, wave=0.0, v=(.05, .86), point=True, ends=.035):
    """Locks from a parting to both sides and down. layers: (lift, tone, shift, width, how many per side)."""
    r = H.r
    for lf, tn, sh, w, m in layers:
        c = cnt(H, m, (1, .62, .55, .26) if sh == 0 else (1, .5, 0, 0))
        if sh and H.q > 1: continue
        for sd in (1, -1):
            for i in range(c):
                k = min(1, max(0, (i + sh * .8 + .1 + r.uniform(-.14, .14)) / c)); g = VARY[(i * 5 + (sd > 0) + 3 * (sh > 0)) % 6] if H.q < 3 else 1; up_ = (1 - g) * .014; root = tuple(H.parting(px * (1 - smooth(.45, .85, k)) + sd * .006, lerp(z0, z1, k ** .9))); a = sd * lerp(t0, t1, k ** .85); P = arc(H, root, (a, lerp(y0, y1, smooth(0, .25, k))), curve(-.010, lf + rise, lf + rise + up_, lf + rise * .5 + up_, lf + up_), sway=sd * sway * (1 - k)); lock(H, hang(H, P, end(a) + r.uniform(-ends, ends * .4), **hk), w * f * lerp(1, g, .75), h, shape, tone=tn * (.98, 1.03, 1.0)[i % 3], n=n, v=v, stand=.45, point=point and H.q < 3)
def front_edge(H, ln, way, n=9, long=.24, w=.10, a=.80, lift=(-.004, .012, .012, .004), tone=.98, h=.018):
    """Locks that start at the hairline of the forehead and are combed away from it: no even edge."""
    r = H.r; c = cnt(H, n, (1, .6, .4, .3))
    for i in range(c): t = lerp(-a, a, (i + r.uniform(.3, .7)) / c); lock(H, stream(H, (t, ln(t) + r.uniform(-.014, .010)), (lambda u, k, t=t: way(t, k)), long * r.uniform(.85, 1.2), curve(*lift), 7), w * fat(H) * r.uniform(.8, 1.15), h, LEAF, "straight", tone * r.uniform(.96, 1.04), n=6, stand=.5)

@cut("curtain", seed=5)
def curtain(H):
    """Parted in the middle; two curtains swing away from the forehead, over the temples and the ears, and flick out at the ends."""
    r = H.r; ln = hairline(ear=.40, burn=.34, back=.06); H.meta["noears"] = 1; f = fat(H, (1, 1.35, 1.8, 2.5)); eg = egg(H, .352, .428, .420, .462, .030); X = lambda t, ph: math.sin(ph) * math.sin(t) * .345
    brow = toward((.55, 1.0), .30, .022); shell(H, ln, lambda t, ph: eg(t, ph) + brow(abs(t), ph) - (eg(t, ph) - .010) * .8 * gauss(X(t, ph), .030) * smooth(-.35, 0, math.cos(t) * math.sin(ph)), round_=.36)
    parted(H, 0, .245, -.17, lambda t: lerp(.300, .160, smooth(1.2, 2.5, abs(t))), .66, .52, ((.004, .95, 0, .205, 8), (.016, 1.03, .5, .130, 6)), f, t0=1.18, t1=2.9, sway=.18, rise=.022, shape=LEAF, hk=dict(bulge=.024, tuck=-.012, gap=.040)); behind(H, .14, f, hk=dict(bulge=.02, tuck=-.012, gap=.040))
    for j, (d, w, tn) in enumerate(((0, .125, .97), (.016, .105, 1.03), (.028, .085, 1.0), (.012, .080, .96))):      # the two curtains of the forehead
        if j > (3, 2, 1, 0)[H.q]: continue
        for sd in (1, -1): e = r.uniform(-.02, .02); y0 = .86 - .040 * j; lock(H, track(H, [(sd * .03, y0 + .06, .035), (sd * .22, y0 + .015, .062 + d), (sd * .52, y0 - .09 + e, .066 + d), (sd * .84, y0 - .23 + e, .064 + d), (sd * 1.02, y0 - .37 + e, .056 + d), (sd * 1.12, y0 - .49 + e - .02 * j, .078 + d)]), w * f, .022, curve(.55, .95, 1.05, 1, .75, .12), tone=tn, n=10, stand=.6)

@cut("bangs", seed=11)
def bangs(H):
    """A short round cut with a full fringe over the forehead, an even edge all round above the ears, a clipped nape."""
    r = H.r; ln = hairline(burn=.42, ear=.60, back=.12); f = fat(H, (1, 1.35, 1.8, 2.5)); shell(H, ln, egg(H, .335, .415, .405, .462, .030), round_=lambda t: lerp(.16, .30, smooth(.5, 1.1, abs(t))), jag=.004)
    if H.q < 2:
        for i in range(cnt(H, 9, (1, .55))): c = cnt(H, 9, (1, .55)); s = lerp(-1, 1, (i + .5) / c); lock(H, stream(H, (pi + s * 1.0, .40), DOWN, .24, curve(-.004, .006, .010), 6, stop=lambda t: ln(t)), .13 * f * VARY[(i * 5) % 6], .012, LEAF, "short", .90, n=5)      # the clipped nape
    c = cnt(H, 17, (1, .65, .5, .18)); w = curve(.36, .70, .95, 1.0, .94, .62)
    for i in range(c):      # round the back and over the ears
        g = VARY[(i * 5) % 6] if H.q < 3 else 1; t = pi + lerp(-2.22, 2.22, (i + .5 + r.uniform(-.12, .12)) / c); a = abs(wrap(t)); ye = lerp(.590, .37, smooth(1.7, 2.7, a)); P = arc(H, (t, .975), (t - .10, ye + r.uniform(-.045, .012)), curve(-.020, .000, .008, .016 + (1 - g) * .014, .023 + (1 - g) * .02), sway=.05, n=12); lock(H, P, .205 * f * g, .018, w, tone=(.97, 1.02, 1.0, 1.04, .95)[i % 5], n=8, stand=.45, point=False, v=(.05, .80))
    if H.q < 2:
        for sd in (1, -1):      # joins fringe and sides
            for a, e, d in ((.0, .0, .0), (-.12, .045, .008), (.12, -.01, .004))[:3 if H.q == 0 else 2]: sweep(H, [(sd * (.60 + a), .985, .042), (sd * (.86 + a), .90, .046 + d), (sd * (.97 + a), .76, .042 + d), (sd * (1.03 + a), .64 + e, .032 + d), (sd * (1.06 + a), .565 + e, .026 + d)], .16 * f, tone=1.0 + d, shape=w, n=7, point=False, v=(.05, .74))
    c = cnt(H, 12, (1, .65, .45, .24))
    for i in range(c):      # the fringe
        s = lerp(-1, 1, (i + .5) / c); lock(H, trim(stream(H, (s * .98, .975), lambda u, k: V3(s * .30, -.4 - .6 * k, 1.0 - .8 * k), .50, curve(.044, .064, .066, .046, .030, .021), 12, skin=True), .640 - .030 * s * s + r.uniform(-.026, .014)), .145 * f * (VARY[(i * 5) % 6] if H.q < 2 else 1), .020, curve(.40, .75, .98, 1.0, .90, .42), tone=(1.03, .97, 1.0)[i % 3], n=8, stand=.5, point=False, v=(.05, .84))

@cut("undercut", seed=12)
def undercut(H):
    """Shaved at the sides and the back up to a sharp line; the long top falls over to one side."""
    r = H.r; ln = hairline(burn=.48, ear=.655, back=.17); bd = BD(1.32, .86, .35, .85); f = fat(H, (1, 1.35, 1.6, 2.1)); eg = egg(H, .310, .428, .392, .468, .012); fall_ = toward((-.95, .72), .40, .045)
    shell(H, ln, capped(lambda t, ph: eg(t, ph) + fall_(t, ph), lambda t, ph: .008 + nape_room(t, ph), bd, .06), round_=lambda t: lerp(.14, .40, smooth(2.1, 2.6, abs(t))), tone=.84, kind="short", n=((5, 6, 5, 4, 7), (4, 5, 3, 3, 5), None, None)[H.q], rows=(9, 6, 4, 3)[H.q], edge=.99, us=.72, slot_v=(.25, .60), thin=(2, 1, 0, 0)[H.q], jag=.006)
    c = cnt(H, 9, (1, .7, .6, .5))
    for i in range(c):      # from the left edge over the top, hanging over the right side
        k = (i + .5) / c; g = VARY[(i * 5) % 6]; z = lerp(.250, -.215, k); fr = 1 - smooth(0, .55, k); P = arc(H, tuple(H.parting(lerp(.205, .165, abs(2 * k - 1) ** 2), z)), (-lerp(1.02, 2.62, k), lerp(.60, .56, k) + r.uniform(-.05, .03)), curve(-.024, .008 + .012 * fr, .020 + .014 * fr, .030 + (1 - g) * .02, .040, .044), sway=.24 * fr - .03); lock(H, P, .225 * f * lerp(1, g, .75), curve(.006, .016, .022, .022, .016), curve(.80, 1.0, 1.05, .95, .66, .12), tone=(.97, 1.02, 1.0, 1.04)[i % 4], cols=5, n=9, stand=.35)
    if H.q < 2:
        for k, l in ((.20, .040), (.44, .042))[::1 if H.q == 0 else 2]: fr = 1 - k; lock(H, arc(H, tuple(H.parting(.130, lerp(.250, -.215, k))), (-lerp(.86, 2.5, k), .66 + r.uniform(-.06, .05)), curve(-.022, l * .6, l * .9, l - .008, .044), sway=.28 * fr), .085 * f, .018, SPIKE, tone=1.07, n=7, stand=.6)

@cut("mullet", seed=13)
def mullet(H):
    """Short and feathery in front and at the sides, long and layered behind."""
    r = H.r; ln = hairline(burn=.40, ear=.62, back=.03); f = fat(H, (1, 1.35, 1.7, 2.3)); eg = egg(H, .325, .425, .405, .455, .028); shell(H, ln, eg, round_=.30, tone=.86); end = lambda t: lerp(-.02, -.225, smooth(1.95, 2.6, abs(wrap(t)))); mantle(H, lambda t: end(t) + (.10, .09, .05, .03)[H.q], lambda y: lerp(2.02, 2.18, smooth(.2, -.2, y)), top=.60, n=(16, 9, 6, 4)[H.q], k=(6, 5, 3, 2)[H.q], bulge=0, tuck=.10, gap=.030, inset=.035); H.front = None
    for y0, up_, dy, w, m, tn in ((.42, .020, 0, .16, 7, .95), (.52, .036, .06, .14, 7, 1.03), (.64, .040, .15, .13, 6, .99)):
        if y0 == .52 and H.q > 1 or H.q == 3 and y0 == .64: continue
        c = cnt(H, m, (1, .65, .55, .4))
        for i in range(c): s = lerp(-1, 1, (i + .5) / c); g = VARY[(i * 5 + int(y0 * 10)) % 6] if H.q < 3 else 1; t = pi + s * 1.02; e = end(t) + dy + r.uniform(-.05, .02); P = stream(H, (t, y0), V3(0, -1, 0), .16, curve(-.012, .010, .018), 4); lock(H, hang(H, P, e, bulge=0, tuck=.055 - dy * .2, gap=up_ + .012, drift=.10), w * f * g, .024, SPIKE, "wavy", tn, n=9, stand=.7, v=(.05, .84), roll=lambda k: .3 * s * k)
    fl = whorl(drc(pi, .40), .20, .10); whirl(H, (pi, .93), (8, 10, 10, 0)[H.q], .36, .145, .5)
    for t, y, ph in scatter(H, (29, 15, 5, 0)[H.q], lambda t, y, ph: y > max(ln(t) + .06, .56) and not (abs(t) < .7 and ph > .85) and ph > .45, 3):
        a = .4 * drift(drc(t, ph), 1); lock(H, stream(H, (t, y), lambda u, k: turned(fl(u, k), u, a) + V3(0, -.15, -.35 * smooth(.6, .0, abs(u[2]))), r.uniform(.26, .38), curve(-.012, .020, .032, .040 + r.uniform(0, .02)), 7, stop=lambda t: ln(t) - .02), .14 * f * r.uniform(.72, 1.22), .026, SPIKE, "straight", r.uniform(.96, 1.04), n=6, stand=.45)
    c = cnt(H, 9, (1, .75, .5, .34))
    for i in range(c): s = lerp(-1, 1, (i + .5) / c); lock(H, stream(H, (s * .85, .975 - .02 * (i % 2)), lambda u, k: V3(s * .8, -.55 - .4 * k, 1 - .6 * k), r.uniform(.27, .37), curve(.036, .070, .078, .068, .050, .038), 9, skin=True), .130 * f * r.uniform(.75, 1.2), .024, SPIKE, "straight", 1.02, n=8, stand=.6)

def m_line(peak=.865, deep=.965, burn=.44, ear=.63, back=.11):
    """The hairline of a receding forehead: a tongue of hair in the middle, deep bays above the temples."""
    f = table([(0, peak), (.16, peak + .008), (.42, deep - .02), (.66, deep), (.88, .895), (1.02, .74), (1.08, burn + .06), (1.12, burn), (1.16, burn + .01), (1.20, lerp(burn, ear, .7)), (1.27, ear), (1.60, ear), (1.78, ear - .05), (1.90, .50), (2.0, .39), (2.12, .29), (2.35, back + .12), (2.7, back + .02), (pi, back)]); return lambda t: float(f(abs(wrap(t)))[0])
@cut("receding", seed=14)
def receding(H):
    """The forehead has grown: deep bays above the temples, a thin tuft in the middle, combed back; the sides are still full."""
    r = H.r; ln = m_line(); f = fat(H, (1, 1.35, 1.8, 2.3)); shell(H, ln, lambda t, ph: lerp(.026, .034, smooth(.6, 1.4, ph)) * lerp(1, smooth(.90, 1.30, abs(t)) * .8 + .2, smooth(1.0, 1.3, ph)), round_=.24, n=((7, 6, 4, 3, 5), (5, 5, 2, 2, 3), None, None)[H.q])
    tress(H, ln, [(.72, 11, .34, .150), (.54, 11, .32, .145), (.38, 9, .24, .135)], bend=.16, h=.018, lift=(-.010, .010, .020, .026), phase=2.4, close=.35)
    c = cnt(H, 10, (1, .65, .5, .4))
    for i in range(c): s = lerp(-1, 1, (i + .5) / c); t = s * .98; g = VARY[(i * 5) % 6]; lock(H, arc(H, (t, ln(t) + .004 + r.uniform(-.008, .008)), (pi - s * 1.3, .64 + r.uniform(-.05, .05)), curve(-.006, .016, .018, .014 + (1 - g) * .01, .012), sway=.06), .130 * f * g, .014, LEAF, "straight", r.uniform(.96, 1.05), n=8, stand=.4, v=(.02, .86))
    for t, l in ((-.10, .20), (.0, .24), (.09, .21))[::1 if H.q < 2 else 2]: lock(H, stream(H, (t, ln(t) - .010), lambda u, k: V3(-.45 - t, 1 - 1.2 * k, -.5), l, curve(-.004, .036, .044, .030), 7), .075 * f, .020, SPIKE, "straight", 1.05, n=6, stand=.6)

def band(H, lo, hi, lift, n=None, rows=None, tone=.76):
    """Hair only round the sides and the back: a soft roll between two lines, open above. Ends in front of the ears."""
    B, q = H.B, H.q; up_ = LEAST[q] - LEAST[0]; a0 = 1.03; P = lambda t: (B.ph_of(t, hi(t)), B.ph_of(t, lo(t))); T = np.linspace(a0, 2 * pi - a0, 90); A = np.array([P(t) for t in T]); at_ = lambda t: (float(np.interp(t % (2 * pi), T, A[:, 0])), float(np.interp(t % (2 * pi), T, A[:, 1])))
    def vol(t, ph): a, b = at_(t); k = (ph - a) / max(b - a, .05); s = smooth(a0 - .06, a0 + .20, abs(wrap(t))); return up_ + lift * max(0, 1 - abs(2 * min(1, max(0, k)) - 1) ** 2.6) * s if 0 < k < 1 else up_
    H.vol = vol; K = rows or (6, 4, 3, 2)[q]; n = n or (32, 18, 12, 8)[q]; u0, u1 = sheets.STRIPS["short0"]; I = []
    for i in range(n + 1): t = a0 + (2 * pi - 2 * a0) * i / n; a, b = at_(t); I.append([H._v(B.at_ph(t, lerp(a, b, k / K), vol(t, lerp(a, b, k / K)) + LEAST[0] * (1 if 0 < k < K else .5)), B, t) for k in range(K + 1)])
    for i in range(n):
        for k in range(K): U = lambda j: lerp(u0, u1, .25 if j % 2 else .75); V = lambda j: lerp(.02, .97, j / K); H.m.face((I[i][k], I[i + 1][k], I[i + 1][k + 1], I[i][k + 1]), slot="hair", tone=tone, reg="under"); H.uv.append([(U(i), V(k)), (U(i + 1), V(k)), (U(i + 1), V(k + 1)), (U(i), V(k + 1))])
@cut("ring", seed=15)
def ring(H):
    """Bald on top, a thick soft wreath of hair from ear to ear."""
    r = H.r; lo = hairline(burn=.42, ear=.60, back=.12); hi = lambda t: lerp(lerp(.64, .80, smooth(1.0, 1.35, abs(wrap(t)))), .73, smooth(1.4, 2.3, abs(wrap(t)))); f = fat(H, (1, 1.4, 1.9, 2.6)); band(H, lo, hi, .050)
    for y, m, l, up_ in ((-.02, 14, .18, .022), (-.09, 13, .26, .032), (-.19, 12, .27, .034), (-.31, 11, .26, .030), (-.44, 9, .23, .022)):
        if H.q == 2 and y not in (-.09, -.31) or H.q == 3 and y != -.19: continue
        c = cnt(H, m, (1, .55, .5, .4))
        for i in range(c):
            t = pi + lerp(-2.08, 2.08, (i + r.uniform(.3, .7)) / c); y_ = hi(t) + y + r.uniform(-.015, .015); fr = smooth(1.02, 1.40, abs(wrap(t)))      # in front the wreath starts flat on the temple
            if y_ < lo(t) + .05: continue
            a = r.uniform(-.6, .6); lock(H, stream(H, (t, y_), lambda u, k: V3(a * .7 - u[0] * .1, -.8 - .3 * k, -.9 * smooth(-.6, .3, u[2])), l * r.uniform(.85, 1.2) * lerp(.7, 1, fr), curve(-.004 if y > -.05 else -.014, .010 * fr, .018 * fr, (up_ + r.uniform(0, .02)) * fr), 6, stop=lambda t: lo(t) - .03), .14 * f * r.uniform(.75, 1.2) * lerp(.7, 1, fr), .030 * lerp(.4, 1, fr), SPIKE, "wavy", r.uniform(.94, 1.05), n=6, stand=.40 * fr, v=(.02, .82))

@cut("pixie", seed=16)
def pixie(H):
    """Short and soft: layers from a full crown, a long fringe swept to one side, wisps before the ears, a slim nape."""
    r = H.r; ln = hairline(burn=.36, ear=.61, back=.05); f = fat(H, (1, 1.35, 1.8, 2.3)); eg = egg(H, .330, .428, .425, .458, .024); shell(H, ln, lambda t, ph: eg(t, ph) * lerp(1, .50, smooth(1.5, 2.2, ph)), round_=.32); fl = whorl(drc(pi + .2, .30), .12, .30); whirl(H, (pi + .2, .955), (8, 9, 10, 0)[H.q], .40, .165, .45)
    for y, m, l in ((.25, 8, .22), (.38, 10, .28), (.52, 12, .34), (.68, 12, .38), (.83, 10, .38)):
        if H.q == 2 and y not in (.52, .83) or H.q == 3 and y != .68: continue
        c = cnt(H, m, (1, .6, .6, .34))
        for i in range(c):
            t = pi + lerp(-2.15, 2.15, (i + r.uniform(.25, .75)) / c); g = VARY[(i * 5 + int(y * 10)) % 6] if H.q < 2 else 1
            if y < ln(t) + .06: continue
            lock(H, stream(H, (t, y + r.uniform(-.03, .03)), lambda u, k: fl(u, k) + V3(-u[0] * .45 * smooth(0, -.5, u[1]), -.6, -.5 * smooth(-.3, .4, u[2])) + east(u) * .22 * drift(u, 2), l * r.uniform(.85, 1.2), curve(-.022, .010, .016 + (1 - g) * .012, .020, .022 + r.uniform(0, .016)), 7, stop=lambda t: ln(t) - .03), .155 * f * g, .022, TRESS if y > .5 else SPIKE, "straight", r.uniform(.95, 1.04), n=7 if H.q < 1 else 6, stand=.42)
    c = cnt(H, 10, (1, .7, .55, .4))
    for i in range(c):      # the fringe: from the side parting over the forehead, every lock ends somewhere else
        k = (i + .5) / c; j = r.uniform(-.045, .045); g = (i % 2) * .010; lock(H, track(H, [(lerp(1.10, .15, k), lerp(.92, .995, k), .022), (lerp(.80, -.20, k), lerp(.895, .980, k), .050 + g), (lerp(.36, -.62, k), lerp(.83, .90, k), .062 + g), (lerp(-.06, -.92, k), lerp(.74, .77, k) + j * .5, .056 + g), (lerp(-.38, -1.08, k), lerp(.655, .64, k) + j, .046 + g), (lerp(-.60, -1.22, k), lerp(.575, .53, k) + j * 1.5, .040 + g)]), .140 * f * VARY[(i * 5) % 6], .020, curve(.40, .92, 1, .85, .48, .05), "straight", (1.04, .96, 1.0)[i % 3], n=9, stand=.45)
    if H.q < 2:
        for sd in (1, -1):
            for y, l, w in ((.68, .26, .10), (.62, .22, .080), (.57, .24, .062)): lock(H, stream(H, (sd * 1.03, y), lambda u, k: V3(sd * .10, -1, .12 - .5 * k), l, curve(0, .020, .022, .012), 6, skin=True), w * f, .014, SPIKE, "straight", 1.0, n=6, stand=.6)

@cut("bob", seed=2)
def bob(H):
    """To the jaw, a little longer in front, parted at the side and swept over the forehead, round at the back, the ends turned in."""
    r = H.r; ln = hairline(); lo = hairline(burn=.12, ear=.10, back=.02); H.meta["noears"] = 1; px = .13; f = fat(H, (1, 1.4, 1.9, 2.7)); eg = egg(H, .360, .432, .440, .470, .030); X = lambda t, ph: math.sin(ph) * math.sin(t) * .345
    brow = toward((-.45, 1.0), .34, .026); shell(H, ln, lambda t, ph: eg(t, ph) + brow(t, ph) - (eg(t, ph) - .010) * .75 * gauss(X(t, ph) - px, .032) * smooth(-.4, 0, math.cos(t) * math.sin(ph)), body=lambda t: lerp(ln(t), lo(t), smooth(.80, 1.05, abs(t))), round_=.36)
    end = lambda t: lerp(-.030, .110, smooth(1.2, 2.7, abs(wrap(t)))); fr = table([(-.40, 1.02), (-.10, 1.00), (.10, 1.04), (.30, 1.04), (.46, .97), (.7, .90)]); hk = dict(bulge=.026, tuck=.090, gap=.044, close=.68); mantle(H, lambda t: end(t) + .015, fr, bulge=.018, tuck=.085, gap=.038, close=.55)
    parted(H, px, .235, -.17, end, .62, .52, ((.004, .96, 0, .205, 8), (.016, 1.03, .5, .125, 6)), f, t0=1.20, t1=2.9, hk=hk, v=(.05, .80)); behind(H, .100, f, hk=hk, v=(.05, .80), w=.19); w = curve(.50, .92, 1.05, 1.0, .82, .28)
    for j, (d, wd_, tn) in enumerate(((0, .150, .98), (.007, .120, 1.02), (.013, .100, 1.0), (.005, .085, .97))):      # from the parting over the forehead to both temples
        if j > (3, 2, 1, 0)[H.q]: continue
        y = .885 - .035 * j; e = r.uniform(-.015, .015)
        sweep(H, [(.30, y + .02, .030), (.02, y + .010, .056 + d), (-.38, y - .050 + e, .064 + d), (-.74, y - .165 + e, .066 + d), (-.98, y - .31, .062 + d), (-1.06, y - .43, .056 + d)], wd_ * f, end(1.1) + .02 * j, tn, w, n=13, hk=hk, h=.018)
        if j < 3: sweep(H, [(.40, y + .02, .030), (.60, y - .055, .054 + d), (.84, y - .170 + e, .060 + d), (1.00, y - .30, .060 + d), (1.07, y - .42, .056 + d)], wd_ * f, end(1.1) + .02 * j, tn, w, n=11, hk=hk, h=.018)

@cut("bluntbob", seed=17)
def bluntbob(H):
    """The page-boy cut: one straight line round the head at the jaw, a full straight fringe, the ends rolled in."""
    r = H.r; ln = hairline(); lo = hairline(burn=.12, ear=.10, back=.02); H.meta["noears"] = 1; f = fat(H, (1, 1.45, 2.0, 3.2)); shell(H, ln, egg(H, .362, .425, .438, .472, .030), tone=.92, body=lambda t: lerp(ln(t), lo(t), smooth(.80, 1.05, abs(t))), round_=.34); end = lambda t: .035
    fr = table([(-.40, .98), (.0, .97), (.30, .97), (.46, .93), (.7, .88)]); mantle(H, lambda t: .045, fr, bulge=.020, tuck=.109, gap=.032, tip=.72, close=.80, inset=.006, tone=.84); w = curve(.40, .75, .95, 1.0, 1.0, .92); hk = dict(bulge=.026, tuck=.114, gap=.036, close=.80); c = cnt(H, 18, (1, .67, .5, .23))
    for i in range(c): g = VARY[(i * 5) % 6] if H.q < 3 else 1; t = pi + lerp(-2.18, 2.18, (i + .5 + r.uniform(-.12, .12)) / c); P = arc(H, (t, .992), (t, .55), curve(-.012, .008, .010 + (1 - g) * .010, .008 + (1 - g) * .012), sway=.02, n=10); lock(H, hang(H, P, end(t) + r.uniform(-.014, .008), **hk), .212 * f * lerp(1, g, .6), .015, curve(.62, .85, 1.0, 1.0, 1.0, .94), tone=(.97, 1.02, .99, 1.03, .96)[i % 5], n=10 if H.q < 2 else 8, stand=.45, point=False, v=(.06, .74))
    if H.q < 3:
        for sd in (1, -1):      # between fringe and side: closes the temple
            for a, d in ((.0, .0), (-.10, .012))[::1 if H.q < 2 else 2]: sweep(H, [(sd * (.52 + a), .985, .055), (sd * (.80 + a), .90, .072 + d), (sd * (.92 + a), .76, .060 + d * .7), (sd * (.97 + a * .6), .63, .046 + d * .5), (sd * (.99 + a * .4), .54, .036 + d * .4)], .150 * f, end(0), 1.0, w, n=9, hk=dict(hk, bulge=.016, tuck=.122, gap=.026, close=.92), point=False, v=(.06, .74), h=.018)
    c = cnt(H, 12, (1, .60, .40, .18))
    for i in range(c): s = lerp(-1, 1, (i + .5) / c); lock(H, trim(stream(H, (s * 1.00, .972), lambda u, k: V3(s * .25, -.4 - .7 * k, 1.0 - .9 * k), .52, curve(.050, .072, .070, .054, .042, .036), 13, skin=True), .610 + r.uniform(-.012, .008)), .145 * f * (VARY[(i * 5) % 6] if H.q < 2 else 1), .020, curve(.40, .75, .98, 1.0, .97, .80), tone=(1.02, .97, 1.0)[i % 3], n=9 if H.q < 2 else 7, stand=.5, point=False, v=(.06, .80))

@cut("perm", seed=18)
def perm(H):
    """Permanent waves: a soft round cloud of thick small curls, over the ears, free over the forehead."""
    r = H.r; ln = hairline(burn=.30, ear=.28, back=.08); H.meta["noears"] = 1; eg = egg(H, .372, .430, .432, .470, .030); far = H.q > 1; bump = lambda t, ph: (.055 * (grain(t, ph) - .5) if far else .012 * math.sin(6 * t) * math.sin(7 * ph)) * smooth(2.2, 1.6, ph)
    shell(H, ln, lambda t, ph: eg(t, ph) * (1.0 if far else .92) * lerp(1, .30, smooth(1.85, 2.35, ph)) + (0, 0, .004, .026)[H.q] * smooth(2.2, 1.7, ph) + bump(t, ph), round_=.30, tone=.92 if far else .80, kind="wavy", n=((4, 5, 3, 2, 5), None, (3, 2, 1, 1, 2), (2, 1, 1, 1, 2))[H.q], rows=(6, 5, 4, 4)[H.q])
    if H.q > 2: speckle(H, 2.2, .92, 1.08); return
    fl = whorl(drc(pi, .35), .15)
    for i, (t, y, ph) in enumerate(scatter(H, (76, 32, 12)[H.q], lambda t, y, ph: y > max(ln(t) + .05, .36) and ph < 2.0, 21) + [(pi + x * (.62, .38)[j], (.35, .27)[j] + r.uniform(-.02, .02), 1.8) for j in (0, 1) for x in np.linspace(-1, 1, ((7, 4, 3), (4, 3, 2))[j][H.q])]):
        a = r.uniform(-pi, pi) if ph < 1.7 else r.uniform(-.8, .8); ringlet(H, (t, y), heading(H, (t, y), fl, a), .185 * r.uniform(.80, 1.25) * (1, 1.30, 1.45)[H.q] * smooth(3.0, 1.7, ph), .112 * (1, 1.42, 2.0)[H.q] * r.uniform(.85, 1.15) * smooth(3.2, 1.7, ph), .018 * (1, 1.25, 1.0)[H.q], 1.0, (-.022, .010, .018, .010, -.024), .033, (7, 9, 9)[H.q], 1 if i % 2 else -1, r.uniform(0, 6.3), r.uniform(.93, 1.07), stop=lambda t: ln(t) - .05, mid=True)

def track(H, pts, n=14):
    """A line through chosen places (t, y, how far off the skin), never under the volume."""
    return [on(H, H._u((t, y)), d, True) for t, y, d in spline(pts, n)]

def whirl(H, place, n, long, w, spin=.6, lift=(-.012, .012, .020, .016), h=.024, shape=None, tone=1.0, kind="straight", a0=0.0, span=2 * pi):
    """Locks that all start at the crown and turn away from it: no bare middle."""
    r = H.r; c = H._u(place); e = unit(np.cross(c, V3(0, 0, 1))); g = np.cross(c, e); m = cnt(H, n, (1, .7, .6, .5)) if n else 0
    for i in range(m):
        a = a0 + span * (i + r.uniform(-.2, .2)) / m; d = e * math.cos(a) + g * math.sin(a); u = unit(c + d * .035); lock(H, stream(H, on(H, u, 0), whorl(c, spin), long * r.uniform(.85, 1.15), curve(*lift), 7), w * fat(H, (1, 1.3, 1.6, 2.0)), h, shape or SPIKE, kind, tone * r.uniform(.96, 1.04), n=6, stand=.4)

def behind(H, end, f, m=3, w=.16, hk={}, shape=curve(.62, .92, 1.0, 1.0, .86, .30), tone=1.0, v=(.05, .86), point=True):
    """Locks from the crown straight down the back of the head: no parting there."""
    c = m if H.q < 2 else 1
    for i in range(c): s = i - (c - 1) / 2; lock(H, hang(H, arc(H, (pi + .4 * s, .985), (pi + .26 * s, .52), curve(-.014, .034, .034, .026), sway=.0), end + H.r.uniform(-.02, .01), **hk), w * f, .026, shape, tone=tone * lerp(1.03, .97, i % 2), n=9, v=v, stand=.5, point=point)

def sweep(H, pts, w, end=None, tone=1.0, shape=None, h=.026, n=11, hk={}, v=(.05, .84), **kw):
    """A lock through chosen places (t, y, off the skin), that hangs on from the last one down to `end`."""
    P = track(H, pts, 12); P = P if end is None else hang(H, P, end, **hk); lock(H, P, w, h, shape or curve(.55, .95, 1.05, 1, .75, .12), tone=tone, n=n, v=v, stand=kw.pop("stand", .6), **kw)

THORN = curve(1.15, 1.05, .86, .60, .32, .04)

def trim(P, y):
    """The line P, cut off exactly at the height y (0 chin … 1 crown): an even edge."""
    Y = CHIN + y * CROWN; O = [P[0]]
    for a, b in zip(P, P[1:]):
        if b[1] < Y <= a[1]: return O + [a + (b - a) * (a[1] - Y) / max(1e-6, a[1] - b[1])]
        O.append(b)
    return O

def grain(a, b): return (math.sin(round(a, 2) * 12.9898 + round(b, 2) * 78.233) * 43758.5453) % 1
def speckle(H, top=9, a=.86, b=1.12):
    """Every face of the volume gets its own tone (down to the angle `top` from the crown)."""
    for k, f in enumerate(H.m.f):
        c = sum(H.m.v[i] for i in f) / len(f); s, t, g = H.m.a[k]
        if H.B.where(c)[1] < top: H.m.a[k] = (s, t * H.r.uniform(a, b), g)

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
def look(cells, path, w=330, h=360, cols=6, B=None, fov=20):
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
    X = lambda p: (p[0], -p[2], p[1]); made, bodies, info, capes = {}, {}, {}, {}; M0 = B.as_mesh(); SUIT = ("collar", "chest", "belly", "hips", "uparmA", "uparmB", "forearmA", "forearmB", "hand", "thighA", "thighB", "shinA", "shinB", "foot")
    def body(who):
        if who not in bodies:
            mix, face, col = FOLK[who]; V = B.shaped(M0.v, M0.w, mix, face); keep = [i for i, z in enumerate(B.zone) if z in ("head", "neck") or z == "collar" and B.C[i][1] > 4.93]; me = bpy.data.meshes.new(who); me.from_pydata([X(p) for p in V], [], [list(M0.f[i]) for i in keep]); ob = bpy.data.objects.new(who, me); bpy.context.collection.objects.link(ob)
            for n, c in (("skin", col), ("suit", (.10, .16, .30)), ("eye", (.10, .07, .05))): me.materials.append(mat(who + n, c, None))
            import bmesh; bm_ = bmesh.new(); bm_.from_mesh(me); bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces); bm_.to_mesh(me); bm_.free()
            for i, p in zip(keep, me.polygons): p.use_smooth = True; p.material_index = 1 if B.zone[i] in SUIT else 2 if B.slot and all(B.slot[j] != "skin" for j in M0.f[i]) else 0
            z0 = np.mean([p[2] for p, w in zip(M0.v, M0.w) if w[BI["neck"]] > .5]); ring_ = [(5.05, .21, .21), (4.98, .34, .32), (4.87, .58, .42), (4.72, .78, .50), (4.50, .89, .56), (4.10, .97, .64), (3.40, 1.10, .80), (2.60, 1.22, .92)]; C = [V3(math.sin(2 * pi * i / 40) * a, y, z0 + math.cos(2 * pi * i / 40) * b) for y, a, b in ring_ for i in range(40)]      # a hairdresser's cape hides the body: only the head matters here
            C = B.shaped(C, [W(chest=1)] * len(C), mix); cm = bpy.data.meshes.new(who + "cape"); cm.from_pydata([X(p) for p in C], [], [[k * 40 + i, k * 40 + (i + 1) % 40, k * 40 + 40 + (i + 1) % 40, k * 40 + 40 + i] for k in range(len(ring_) - 1) for i in range(40)]); cm.materials.append(me.materials[1]); [setattr(p, "use_smooth", True) for p in cm.polygons]; co_ = bpy.data.objects.new(who + "cape", cm); bpy.context.collection.objects.link(co_); capes[who] = co_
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
    S = np.ones((h * math.ceil(len(cells) / cols), w * cols, 4), "f4"); tx = bpy.data.curves.new("t", "FONT"); tx.size = .055 * fov / 20 * 360 / h if h > 200 else .10 * fov / 20; tx.align_x = "CENTER"; to = bpy.data.objects.new("t", tx); bpy.context.collection.objects.link(to); em = mat("ink", (0, 0, 0), None); em.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0; tx.materials.append(em); to.visible_shadow = False
    for n, (st, q, who, tint, a, el, *far) in enumerate(cells):
        b = body(who)
        try: hr = hair_(st, q, who, tint) if st != "bald" else None
        except Exception: import traceback; traceback.print_exc(); continue
        [setattr(o, "hide_render", o not in (b, hr, capes[who])) for o in bpy.data.objects if o.type == "MESH"]; mix = FOLK[who][0]; c = B.shaped([B.SC], [W(head=1)], mix)[0] - V3(0, .06, 0); a, el = math.radians(a), math.radians(el); d = V3(math.sin(a) * math.cos(el), math.sin(el), math.cos(a) * math.cos(el)); dist = far[0] if far else 4.4; cam.angle = math.radians(fov); e = c + d * dist; x = unit(np.cross(V3(0, 1, 0), d)); y = np.cross(d, x); co.matrix_world = Matrix([[*(X(x)[i], X(y)[i], X(d)[i], X(e)[i])] for i in range(3)] + [[0, 0, 0, 1]])
        tx.body = st + ("" if q == 0 else f"  {q}"); lp = e - d * 2 - y * .335 * math.tan(math.radians(fov / 2)) / math.tan(math.radians(10)); to.matrix_world = Matrix([[*(X(x)[i], X(y)[i], X(d)[i], X(lp)[i])] for i in range(3)] + [[0, 0, 0, 1]])      # the name of the style, written under every picture
        l = unit(V3(math.sin(a + .75) * .8, .8, math.cos(a + .75) * .8)); lx = unit(np.cross(V3(0, 1, 0), l)); ly = np.cross(l, lx); so.matrix_world = Matrix([[*(X(lx)[i], X(ly)[i], X(l)[i], 0)] for i in range(3)] + [[0, 0, 0, 1]])
        sc.render.filepath = os.path.join(OUT, "_v.png"); bpy.ops.render.render(write_still=True); pi_ = bpy.data.images.load(sc.render.filepath); buf = np.empty(w * h * 4, "f4"); pi_.pixels.foreach_get(buf); bpy.data.images.remove(pi_); r_, c_ = n // cols, n % cols; r_ = math.ceil(len(cells) / cols) - 1 - r_; S[r_ * h:(r_ + 1) * h, c_ * w:(c_ + 1) * w] = buf.reshape(h, w, 4)
    os.remove(os.path.join(OUT, "_v.png")); S[..., 3] = 1; o = bpy.data.images.new("o", S.shape[1], S.shape[0]); o.pixels.foreach_set(S.ravel()); o.filepath_raw = path; o.file_format = "JPEG"; o.save(); print("picture", os.path.basename(path), S.shape, flush=True)
if __name__ == "__main__":
    import time; a = sys.argv[sys.argv.index("--") + 1:]; opt = dict(x.split("=", 1) for x in a if "=" in x); ids = [x for x in a if "=" not in x] or [n[6:] for n in PARTS if OWNER[n] == ME] + ["bald"]; os.makedirs(OUT, exist_ok=True); kind = opt.get("see", "all")
    if kind == "dress":      # with collars, hats and glasses and in the middle of a movement: rows like bob+jacket:puffer, pose=walk@.25, name=NAME; the drawing is done by hair_coils and hair_long
        import hair_long; o_ = {k: v for k, v in opt.items() if k not in ("see", "name")}; hair_long.folk(opt.get("name", "x"), ids, o_); sys.exit(0)
    if kind == "skin":      # how far skin comes through the closed volume of a style, on every body: nothing may come through further than a millimetre or two
        import base; B = base.load()
        for s_ in [x for x in ids if x != "bald"]:
            for q in range(4):
                m, kw = PARTS["style:" + s_](B, q); row = []; F_ = [i for i, a_ in enumerate(m.a) if a_[2] == "under"]
                for w_, (mix, face, _) in FOLK.items():
                    V = B.shaped(m.v, m.w, mix, face); K = B.shaped(B.V, B.W, mix, face); c = B.shaped([B.SC], [W(head=1)], mix)[0]; hair_ = BVHTree.FromPolygons([tuple(p) for p in V], [tuple(f) for f in m.f]); vol_ = [V[i] for k in F_ for i in m.f[k]]; worst = (0, "")
                    for f, z, r_ in zip(B.F, B.zone, B.reg):
                        if z not in ("head", "neck") or r_ == "ear": continue
                        for wt in [[1 / len(f)] * len(f)] + [[float(j == i) for j in range(len(f))] for i in range(len(f))] + [[.5 if j in (i, (i + 1) % len(f)) else 0 for j in range(len(f))] for i in range(len(f))]:
                            p = sum(a_ * K[i] for a_, i in zip(wt, f)); o = unit(p - c); far = hair_.ray_cast(tuple(p + o * .4), tuple(-o), .8)
                            if far[0] is None or not 0 < far[3] - .4 < .06 or far[3] - .4 <= worst[0]: continue
                            t_, ph_, _r = B.where(sum(a_ * B.V[i] for a_, i in zip(wt, f)))
                            if ph_ < H_edge(B, s_, q, t_) - .10: worst = (far[3] - .4, "t %.1f ph %.2f" % (t_, ph_))
                    row.append(f"{w_} {worst[0]:.3f} {worst[1]}")
                print(" ", s_, q, " | ".join(row), flush=True)
        sys.exit(0)
    if kind == "poke":      # where hair comes through a hat, with the measures of fit.py: rows like bangs+hat:party; angle from the front (+ = left), angle from the crown, height, how far
        here = os.path.dirname(os.path.abspath(__file__)); text = open(os.path.join(here, "fit.py"), encoding="utf-8").read().split("\ncount = 0")[0]; rows_ = [x.split("+") for x in ids]; sys.argv = ["fit.py", "--"] + sorted({"style:" + x[0] for x in rows_} | {x[1] for x in rows_}); G = {"__file__": os.path.join(here, "fit.py"), "__name__": "fit"}; exec(compile(text, "fit.py", "exec"), G)
        for s_, h_ in rows_:
            tot = {}
            for who_, mix in G["AGES"].items():
                for face in G["head"].FACE_SHAPES:
                    c = G["warp"](mix)(G["B"].SC[None])[0]; e = G["lv"](G["H_"]["style:" + s_]); hat = G["lv"](G["H_"][h_]); M_ = G["shell"](G["tree"](G["shift"](hat, mix, face), hat["I"]), c); P = G["shift"](e, mix, face, G["press"](e["P"], hat.get("limit"))); o = G["over"](M_, P, c); t_, ph_, _ = G["polar"](P, c); bad = o > G["LIMITS"]["poke"]
                    for i in np.nonzero(bad)[0]: k = (round(((t_[i] * 2 + 1) % 2 - 1) * math.pi, 1), round(float(ph_[i]), 1)); w_ = tot.setdefault(k, [0, 0., set(), 0]); w_[0] += 1; w_[1] = max(w_[1], float(o[i])); w_[2].add(who_ + " " + face); w_[3] = round(float(e["P"][i][1]), 2)
            print(" ", s_, h_, "points of the style", e["n"], "hat presses down to", hat.get("limit", {}).get("max")); [print(f"    t {k[0]:+.1f} ph {k[1]:.1f}  y {v[3]}  {v[0]} points on {len(v[2])} heads, up to {v[1]:.3f}") for k, v in sorted(tot.items(), key=lambda x: -x[1][0])[:16]]
        sys.exit(0)
    if kind == "head":
        import base; B = base.load(); H = Hair(B, 0); ln = hairline(); print("radius per t (rows) and ph .2 .4 ..."); [print(f"  t {t:.2f}", " ".join(f"{B.radius(t, ph):.3f}" for ph in np.arange(0, 2.5, .2)), "  hairline at ph %.2f" % B.ph_of(t, ln(t)), "ear top ph %.2f" % B.ph_of(t, .66)) for t in (0, .3, .6, .9, 1.2, 1.57, 1.9, 2.3, 2.7, pi)]; print({k: np.round(v, 3).tolist() for k, v in B.mark.items()}, B.SC, "around neck", [round(H.around(t, 0), 3) for t in (1, 1.5, 2, 2.6, 3.1)], [round(H.around(t, .2), 3) for t in (1, 1.5, 2, 2.6, 3.1)], [round(H.around(t, .4), 3) for t in (1, 1.5, 2, 2.6, 3.1)]); sys.exit(0)
    ti = opt.get("hair", "brown").split(","); wh = opt.get("who", "man,woman").split(",")
    for kind in kind.split(","):
        C = []
        for i, s in enumerate(ids):
            w, t = wh[i % len(wh)], ti[i % len(ti)]
            if kind == "all": C += [(s, 0, w, t, 0, 4), (s, 0, w, t, 38, 8), (s, 0, w, t, 90, 4), (s, 0, w, t, 145, 12), (s, 0, w, t, 180, 8), (s, 0, w, t, 20, 40)]
            if kind == "levels": C += [(s, 1, w, t, 35, 6), (s, 1, w, t, 160, 8), (s, 2, w, t, 35, 6, 9), (s, 2, w, t, 160, 8, 9), (s, 3, w, t, 35, 6, 9), (s, 3, w, t, 160, 8, 9)]
            if kind == "folk": C += [(s, 0, k, t, a_, 8) for k, a_ in (("woman", 30), ("man", 300), ("child", 40), ("old", 330), ("heavy", 20), ("dark", 215))]
            if kind == "back": C += [(s, 1, w, t, 165, 14, 20)]      # six metres away, at the size of the game, cut out round the head
        N = int(opt.get("page", 24)); [look(C[k:k + N], os.path.join(OUT, f"hair_short_{opt.get('out', kind)}_{k // N}.jpg"), cols=int(opt.get("cols", 6)), **(dict(w=110, h=120, fov=20 / 3) if kind == "back" else {})) for k in range(0, len(C), N)]
