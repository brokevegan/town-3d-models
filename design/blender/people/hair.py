# Town people: hair. HOW TO ADD A HAIRSTYLE
#   Hair is made of cards: narrow, slightly arched strips that carry painted strands (sheets.py STRIPS) and lie over each
#   other in layers, on top of a thin opaque under-layer that hides the scalp.
#   1. @style("shoulder") names it (ids: PARTS2.style in js/cast2/parts.js).  fn(H, q) gets a Hair kit H and the level q.
#   2. H.under(line)            the under-layer down to the hairline (hairline() gives a normal one)
#   3. Every lock is a line of points, made from these pieces, then H.card(points, width, …) lays a card along it:
#        H.over(root, (t, y))      from the parting over the head to a place on its side (lift, bulge, sway)
#        H.lay((t, y), way, long)  a lock lying on the head, for short hair and for the lower layers
#        H.drop(points, end)       lets it hang on from there, round neck and shoulders, down to `end` (body units above the chin)
#        H.parting(x, z)           a point on top of the head (x to the side, z forward from the middle of the skull)
#      Several layers with a growing lift; the lower ones darker (tone), the top one lighter. Roots start at the parting or the hairline.
#   4. Hair that covers the ears sets H.meta["noears"] = 1 (the app presses the ears flat under it).
#   Levels 2 and 3 are made by themselves (one closed shape round all cards; fn is only called with q 0 and 1). Cards that a hat must remove (buns, tails on
#   top of the head) get reg="updo"; everything else is pressed flat under a hat by the app.
# Goals: level 0 up to 5000 triangles, 1 up to 1500, 2 about 350, 3 about 90.
from core import *
import sheets, sdf
PARTS = {}; pi = math.pi
def make(fn):
    def go(B, q):
        H = Hair(B, q if q < 2 else 0); fn(H, H.q); H.clear(); return H.done() if q < 2 else H.far(q)
    return go
def style(*names):
    def deco(fn):
        for n in names: PARTS["style:" + n] = make(fn); OWNER["style:" + n] = fn.__module__
        return fn
    return deco
def wrap(t): return (t + pi) % (2 * pi) - pi
def hairline(front=.778, temple=.695, burn=.40, ear=.625, back=.10):
    """Height of the edge of the hair, all the way round (chin 0, crown 1). The ears lie between 1.2 and 2.0 round and from .25 to .66 high; the sideburns end in front of them at `burn`."""
    f = table([(0, front - .012), (.28, front), (.55, front - .035), (.80, temple), (.92, lerp(temple, burn, .30)), (1.0, lerp(temple, burn, .68)), (1.05, burn + .01), (1.09, burn), (1.15, burn + .005), (1.18, burn + .04), (1.22, lerp(burn, ear, .75)), (1.27, ear), (1.60, ear), (1.78, ear - .05), (1.90, .50), (2.0, .39), (2.12, .29), (2.35, back + .12), (2.7, back + .02), (pi, back)]); return lambda t: float(f(abs(wrap(t)))[0])
class Hair:
    def __init__(s, B, q, seed=1): s.B, s.q, s.m, s.uv, s.N, s.r, s.pts, s.meta = B, q, Mesh(), [], [], np.random.default_rng(seed), [], dict(card=1)
    def _strip(s, kind): k = [n for n in sheets.STRIPS if n.rstrip("0123456789") == kind]; return sheets.STRIPS[k[int(s.r.integers(len(k)))]]
    def under(s, line, lift=.014, kind="straight", tone=.62):
        """The opaque under-layer. Its edge ends in painted tips."""
        n, rows = [(44, 7), (28, 5), (20, 4), (10, 3)][s.q]; B = s.B; G = []; T = [2 * pi * i / n for i in range(n)] if s.q else [x for a, b, k in ((0, .84, 6), (.84, 1.30, 10), (1.30, 1.84, 5), (1.84, 2.14, 4), (2.14, pi, 7)) for x in np.linspace(a, b, k, endpoint=False)]; T = T if s.q else T + [pi] + [2 * pi - x for x in T[:0:-1]]; n = len(T); u0, u1 = sheets.STRIPS[kind + "0"]; a, b = lerp(u0, u1, .28), lerp(u0, u1, .72)
        for k in range(rows + 1): G.append([s._v(B.at_ph(t, max(.03, B.ph_of(t, line(t)) * (k / rows) ** .85), (lift * lerp(1, .70, gauss(abs(wrap(t)) - 1.08, .16) * smooth(.45, .8, k / rows))) if k < rows else .004), B, t) for t in T])
        top = s._v(B.at_ph(0, 0.0) + V3(0, lift * 1.1, 0), B, 0)
        for i in range(n): u = (a, b) if i % 2 else (b, a); s.m.face((top, G[0][i], G[0][(i + 1) % n]), slot="hair", tone=tone, reg="under"); s.uv.append([(u[0], .02), (u[0], .06), (u[1], .06)])
        for k in range(rows):
            for i in range(n): j = (i + 1) % n; u = (a, b) if i % 2 else (b, a); v = lambda q: .06 + .66 * q / (rows - 1) if q < rows else .985; ve = lambda t: .985 - .22 * smooth(1.16, 1.24, abs(wrap(t))) * smooth(2.25, 2.0, abs(wrap(t))); s.m.face((G[k][i], G[k][j], G[k + 1][j], G[k + 1][i]), slot="hair", tone=tone * (.8 if k == rows - 1 else 1), reg="under"); s.uv.append([(u[0], v(k)), (u[1], v(k)), (u[1], v(k + 1) if k < rows - 1 else ve(T[j])), (u[0], v(k + 1) if k < rows - 1 else ve(T[i]))])
    def _v(s, p, B, t=None, n=None):
        k = .72 * smooth(.02, -.38, p[1] - CHIN); s.N.append(unit(p - B.SC) if n is None else n); return s.m.vert(p, W(head=1 - k, neck=k * .45, chest=k * .55))      # what lies on the shoulders stays there when the head turns
    AX = -.01   # hanging hair is measured from an upright line through the neck
    def _around(s):
        """How far skin reaches from that line, per angle and height, with shoulders."""
        if not hasattr(s.B, "_ar"):
            M = np.zeros((41, 48)); T = s.B.tree(("head", "neck", "torso"))[0]
            for j in range(41):
                for i in range(48): t = 2 * pi * i / 48; d = V3(math.sin(t), 0, math.cos(t)); h = T.ray_cast(Vector(V3(0, CHIN + .6 - .04 * j, s.AX) + d * 2), Vector(-d), 2); M[j, i] = 2 - h[3] if h[0] is not None else .12
            for _ in range(2): M = np.maximum(M, (np.roll(M, 1, 1) + np.roll(M, -1, 1) + M) / 3)
            s.B._ar = M
        return s.B._ar
    def around(s, t, y):
        M = s._around(); a = (t / (2 * pi) * 48) % 48; b = min(max((.6 - y) / .04, 0), 39.999); i, j = int(a) % 48, int(b); u, v = a - int(a), b - j; k = (i + 1) % 48; return lerp(lerp(M[j, i], M[j, k], u), lerp(M[j + 1, i], M[j + 1, k], u), v)
    def parting(s, x, z):
        z = z + s.B.SC[2]; h = s.B.tree(("head",))[0].ray_cast(Vector((x, 9, z)), Vector((0, -1, 0))); return np.array(h[0]) if h[0] is not None else s.B.on_head(pi if z < 0 else 0, .92)
    def _u(s, a): return unit((s.B.on_head(*a) if len(a) == 2 else np.array(a, float)) - s.B.SC)
    def _on(s, u, d): return s.B.at_ph(math.atan2(u[0], u[2]), math.acos(max(-1, min(1, u[1]))), d)
    def over(s, a, b, lift=.05, start=.006, rise=.30, bulge=0.0, n=10, sway=0.0):
        """The shortest way over the head from a to b; lift: how far off the skin at the end, bulge: more in the middle, sway: to the side."""
        u, v = s._u(a), s._u(b); w = math.acos(max(-1, min(1, float(np.dot(u, v))))); P = []; sd = unit(np.cross(u, v)) if w > .02 else V3(0, 0, 0)
        for i in range(n + 1): k = i / n; q = (u * math.sin((1 - k) * w) + v * math.sin(k * w)) / math.sin(w) if w > .02 else u; q = unit(q + sd * sway * math.sin(k * pi)); P.append(s._on(q, lerp(start, lift, smooth(0, rise, k)) + bulge * math.sin(k * pi)))
        return P
    def lay(s, root, way, long=.3, lift=(.006, .035), n=6, bend=0.0, stop=None):
        """A lock lying on the head, from root in direction way. stop: a hairline it does not grow past (needed round the ears)."""
        u = s._u(root); w = np.array(way, float); P = [s._on(u, lift[0])]; R = np.linalg.norm(P[0] - s.B.SC)
        for i in range(n):
            if stop and len(P) > 2 and (P[-1][1] - CHIN) / .81 < stop(math.atan2(P[-1][0], P[-1][2] - s.B.SC[2])): break
            if P[-1][1] < s.B.SC[1] - .16:   # below the ears the head is a neck: go straight down round it
                p = P[-1]; a = math.atan2(p[0], p[2] - s.AX) + way[0] * long / n * .5; y = p[1] - long / n; k = lerp(*lift, smooth(0, 1, (i + 1) / n)); r = s.around(a, y - CHIN) + k; r0 = math.hypot(p[0], p[2] - s.AX); r = max(r, lerp(r0, r, .75)); P.append(V3(math.sin(a) * r, y, s.AX + math.cos(a) * r)); continue
            t = w - u * np.dot(w, u); t = unit(t) if np.linalg.norm(t) > 1e-6 else V3(0, 0, -1); t = unit(t + np.cross(u, t) * bend * (i + 1) / n); u = unit(u + t * long / n / R); w = t; P.append(s._on(u, lerp(*lift, smooth(0, 1, (i + 1) / n))))
        return P
    def drop(s, P, end, lift=.05, close=.6, drift=0.0, curl=0.0, step=.075):
        """Hangs on from the last point. end: body units above the chin; close: how much it is drawn to the neck; curl: the tips turn in."""
        p = P[-1]; a = math.atan2(p[0], p[2] - s.AX); r0 = math.hypot(p[0], p[2] - s.AX); y0 = y = p[1] - CHIN; L = []; last = r0; sg = 1 if a > 0 else -1
        while y > end + step * .4 and len(L) < 40:
            y = max(end, y - step); a += drift * step * sg; b = s.around(a, y) + lift + .050 * smooth(.04, -.08, y); r = max(b, lerp(r0, min(r0, b), close * smooth(0, .75, y0 - y)))
            if b > last + .075 and abs(math.sin(a)) > .6: break      # it has reached the shoulder
            last = r; L.append([a, y, r])
        n = len(L)
        for _ in range(2):
            for i in range(1, n - 1): L[i][2] = max(s.around(L[i][0], L[i][1]) + lift * .8 + .045 * smooth(.04, -.08, L[i][1]), (L[i - 1][2] + 2 * L[i][2] + L[i + 1][2]) / 4)
        return list(P) + [V3(math.sin(a) * (r - curl * smooth(.6, 1, (i + 1) / n)), CHIN + y, s.AX + math.cos(a) * (r - curl * smooth(.6, 1, (i + 1) / n))) for i, (a, y, r) in enumerate(L)]
    def fringe(s, line, way, a=1.25, n=64, tone=.80):
        """Fine short hair along the hairline, tips towards the face, so that it never ends in a hard edge. way(t): direction the hair is combed in."""
        for i in range(n): t = lerp(-a, a, (i + s.r.uniform(.1, .9)) / n); s.card(s.lay((t - .05 * np.sign(way(t)[0]), line(t) + s.r.uniform(.05, .10)), way(t), s.r.uniform(.07, .11), (.014, .006), 3), .040, "short", tone * s.r.uniform(.85, 1.1))
    def card(s, P, width, kind="straight", tone=1.0, reg="", bone=None, tip=1.0, face=None, fine=True):
        """Lays a card along points P. width: a number or a function of 0 root … 1 tip. face: direction its flat side looks (default: away from the head). fine=False: a lower layer that is hardly seen (a third of the triangles)."""
        n = max(3, [min(len(P), 9) if fine else min(len(P), 5), 5, 4, 3][s.q]); Q = spline(P, n) if len(P) < 15 or s.q > 1 else spline(P[:11], (9 if fine else 5, 4)[s.q])[:-1] + spline(P[10:], (6 if fine else 4, 3)[s.q]); n = len(Q); B = s.B; s.pts += Q; w = F(width); a, b = s._strip(kind); fr = []; side0 = None
        for i, p in enumerate(Q):
            t = unit(Q[min(i + 1, n - 1)] - Q[max(i - 1, 0)]); c = B.SC + V3(0, min(0, p[1] - B.SC[1] + .25), 0); o = unit(p - c) if face is None else np.array(face, float); sd = np.cross(t, o); sd = unit(sd) if np.linalg.norm(sd) > .05 else side0; sd = -sd if side0 is not None and np.dot(sd, side0) < 0 else sd; side0 = sd; fr.append((unit(np.cross(sd, t)) if np.dot(np.cross(sd, t), o) > 0 else -unit(np.cross(sd, t)), sd))
        cols = [(-1, 0), (0, 1), (1, 0)] if s.q == 0 and fine else [(-1, 0), (1, 0)]; R = []
        for i, p in enumerate(Q): k = i / (n - 1); h = w(k); o, sd = fr[i]; R.append([s._v(p + sd * h * x / 2 + o * h * .16 * c, B, n=unit(o * 1.0 + sd * x * .55)) for x, c in cols]); [s.m.w.__setitem__(j, bone(p) if callable(bone) else W(**{bone: 1})) for j in R[-1] if bone]
        for i in range(n - 1):
            for j in range(len(cols) - 1): f = lambda jj: lerp(a, b, jj / (len(cols) - 1)); g = lambda ii: ii / (n - 1) * tip; s.m.face((R[i][j], R[i][j + 1], R[i + 1][j + 1], R[i + 1][j]), slot="hair", tone=tone * lerp(.74, 1.0, smooth(0, .35, (i + .5) / n)), reg=reg); s.uv.append([(f(j), g(i)), (f(j + 1), g(i)), (f(j + 1), g(i + 1)), (f(j), g(i + 1))])
    def clear(s, least=.007):
        """Nothing sinks into the skin: corners and the middles of all faces stay `least` off the head."""
        head_ = lambda p: s.B.near(p, ("head", "neck"))
        for i, p in enumerate(s.m.v):
            q, n, d, _ = head_(p)
            if -.06 < d < least: s.m.v[i] = q + n * least
        for _ in range(2):
            for f, a in zip(s.m.f, s.m.a):
                if a[2] != "under": continue
                c = np.mean([s.m.v[i] for i in f], axis=0); q, n, d, _ = head_(c)
                if -.06 < d < least * .7:
                    for i in f: s.m.v[i] = s.m.v[i] + n * (least - d) * .8
    def done(s): return s.m, dict(corner=s.uv, normals=s.N, asis=True, noao=True, meta=s.meta)
    def far(s, q):
        """Levels 2 and 3: one closed shape drawn over all cards of level 0. Columns run from the crown down to where the hair ends."""
        up_ = {i for f, a in zip(s.m.f, s.m.a) if a[2] == "updo" for i in f}; X = np.array([p for i, p in enumerate(s.m.v) if i not in up_]); SC, B = s.B.SC, s.B; nt, K, H = ((20, 5, 4), (12, 3, 2))[q - 2]; D = X - SC; R = np.linalg.norm(D, axis=1); U = D / R[:, None]; ph = np.arccos(np.clip(U[:, 1], -1, 1)); hz = np.hypot(X[:, 0], X[:, 2] - s.AX); ta = np.arctan2(X[:, 0], X[:, 2] - s.AX); th = np.arctan2(D[:, 0], D[:, 2]); win = pi / nt * 1.15; m = Mesh(); C = []
        def polar(t, p):
            d = V3(math.sin(p) * math.sin(t), math.cos(p), math.sin(p) * math.cos(t)); c = U @ d; k = c > math.cos(.24 if q == 2 else .34); return max(np.percentile(R[k], 88) if k.sum() > 2 else 0, B.radius(t, min(p, 2.8)) + (.020 if q == 2 else .045)), d
        for i in range(nt):
            t = -pi + 2 * pi * i / nt; kt = np.abs((ta - t + pi) % (2 * pi) - pi) < win; low = np.percentile(X[kt, 1], 4) if kt.sum() > 3 else SC[1]; kp = (np.abs((th - t + pi) % (2 * pi) - pi) < win) & (ph > .3); end = np.percentile(ph[kp], 97) if kp.sum() > 3 else .8; col = []
            if low > SC[1] - .28:      # short here: down to the hairline, where it meets the skin
                for k in range(1, K + H + 1): p = end * (k / (K + H)) ** .9; r, d = polar(t, p); r = B.radius(t, min(p, 2.8)) + .012 if k == K + H else r; col.append(SC + d * r)
            else:
                for k in range(1, K + 1): r, d = polar(t, 1.50 * k / K); col.append(SC + d * r)
                y0 = col[-1][1]
                for k in range(1, H + 1): y = lerp(y0, low, k / H); kk = kt & (np.abs(X[:, 1] - y) < (y0 - low) / H * .6); r = np.percentile(hz[kk], 85) if kk.sum() > 2 else math.hypot(col[-1][0], col[-1][2] - s.AX) * .96; col.append(V3(math.sin(t) * r, y, s.AX + math.cos(t) * r))
            C.append(col)
        C = np.array(C); S = C.copy(); S[:, :-1] = (np.roll(C, 1, 0)[:, :-1] + 2 * C[:, :-1] + np.roll(C, -1, 0)[:, :-1]) / 4; S = (S + C) / 2; r = np.random.default_rng(3); w = lambda p: (lambda k: W(head=1 - k, neck=k * .45, chest=k * .55))(.72 * smooth(.02, -.38, p[1] - CHIN)); top = m.vert(SC + V3(0, polar(0, 0)[0], 0), "head"); I = [[m.vert(p, w(p)) for p in col] for col in S]; tn = [r.uniform(.78, 1.06) for _ in range(nt)]
        for i in range(nt):
            a, b = I[i], I[(i + 1) % nt]; m.face((top, a[0], b[0]), slot="hair", tone=tn[i])
            for k in range(len(a) - 1): m.face((a[k], a[k + 1], b[k + 1], b[k]), slot="hair", tone=tn[i] * lerp(1, .86, k / len(a)))
        if up_:      # buns and tails: a soft shape of their own
            P = np.array([s.m.v[i] for i in sorted(up_)]); P = P[::max(1, len(P) // 160)]; f = lambda x: np.sqrt(((x[:, None] - P[None]) ** 2).sum(axis=2)).min(axis=1) - .05; o = sdf.organic(f, P.min(axis=0) - .12, P.max(axis=0) + .12, .05, (120, 40)[q - 2], slot="hair", reg="updo"); o.weigh(w); m.add(o)
        m.orient(); u0, u1 = sheets.STRIPS["straight0"]; return m, dict(corner=[[(lerp(u0, u1, .3 + .4 * (j % 2)), .3) for j in range(len(f))] for f in m.f], asis=False, noao=True, meta=s.meta)
def F(v): return v if callable(v) else (lambda t: v)


@style("shoulder")
def shoulder(H, q):
    """Example of long hair: a side parting, combed to both sides and back from the crown, ending on the shoulders."""
    r = H.r; ln = hairline(); H.under(ln, tone=.80); H.meta["noears"] = 1; m = [1.0, .42, .5, .4][q]; k_ = [1, 1.75, 1.5, 1.6][q]; wd = lambda w: (lambda t: w * k_ * lerp(.80, 1, smooth(0, .25, t)) * lerp(1, .20, smooth(.60, 1, t))); px = .15
    end = lambda t: lerp(-.46, -.36, smooth(2.9, 2.0, abs(t))) if abs(t) > 1.9 else lerp(-.27, -.20, smooth(1.5, 1.05, abs(t)))
    for y, c, lift, tn in ((.22, 15, .022, .66), (.40, 17, .034, .72)):     # the nape, hidden but dense
        for i in range(int(c * m)): t = pi + lerp(-1.45, 1.45, (i + r.uniform(.2, .8)) / int(c * m)); H.card(H.drop([H.B.on_head(t, max(y, ln(t) + .03), .008)], end(wrap(t)) + r.uniform(-.05, .06), lift, close=.8), wd(.150), tone=tn, fine=False)
    c = int(24 * m)
    for lift, tn, sh, fine in ((.040, .82, 0, False), (.054, .93, .5, False), (.068, 1.04, .25, True)):     # three layers from the parting; behind it everything starts at the crown and crosses the middle
        for sd in (1, -1):
            for i in range(c):
                k = min(1, max(0, (i + sh + r.uniform(-.2, .2)) / c)); root = H.parting(px * (1 - smooth(.45, .85, k)) + sd * .006, lerp(.265, -.17, k ** .9)); t1 = sd * lerp(.98, 3.30, k ** .85); near = 1 if sd > 0 else 0      # the short side of the parting lies flatter
                P = H.over(root, (t1, .50), lift, rise=lerp(.42, .70, near), bulge=.016 * (1 - k) * (1 - near), sway=sd * .10 * (1 - k)); a = abs(t1)
                H.card(H.drop(P, end(min(a, 3.1)) + r.uniform(-.10, .06) * smooth(.95, 1.4, a), lift, close=lerp(.10, .60, smooth(1.4, 2.4, a)), drift=lerp(.50, 0, smooth(1.1, 1.9, a)), curl=.035), wd(.125), tone=tn * r.uniform(.90, 1.06), fine=fine)
    if q == 0:
        for sd in (1, -1):     # a few loose strands by the face
            for i in range(6): t1 = sd * r.uniform(.90, 1.1); H.card(H.drop(H.over(H.parting(px + sd * .01, .255 - .03 * i), (t1, .52), .066, rise=.6, bulge=.004, sway=sd * .08), r.uniform(-.20, -.06), .060, close=.10, drift=.40), .085, "wisp", 1.10)
        H.fringe(ln, lambda t: (.9 * (1 if t > .16 else -1), -.55, 0))

@style("side")
def side(H, q):
    """Example of short hair: sides and back in short rows, the top combed over from a parting."""
    r = H.r; ln = hairline(burn=.48, back=.13); H.under(ln, lift=.018, tone=.80); m = [1.0, .5, .5, .4][q]; k_ = [1, 1.55, 1.5, 1.6][q]; px = .165; w = lambda x: (lambda t: x * k_ * lerp(.85, 1, smooth(0, .3, t)) * lerp(1, .7, smooth(.7, 1, t)))
    for y, c in ((.20, 13), (.27, 16), (.34, 18), (.42, 20), (.50, 24), (.58, 26), (.66, 26), (.73, 24)):
        for i in range(int(c * m)):
            t = pi + lerp(-2.10, 2.10, (i + r.uniform(.2, .8)) / int(c * m)); a = abs(wrap(t))
            if y + .05 < ln(t): continue
            H.card(H.lay((t, y + .06 + r.uniform(-.015, .015)), (math.sin(t) * .2, -1, -.55 * smooth(2.4, 1.6, a)), r.uniform(.15, .20), (.006, lerp(.014, .034, y)), 5, stop=ln), w(.120), "short", lerp(.80, .98, y / .75) * r.uniform(.95, 1.04))
    for sg in (1, -1):      # sideburns in front of the ears
        for i in range(int(9 * m)): k = (i + r.uniform(.2, .8)) / int(9 * m); t = sg * lerp(1.00, 1.19, k); y0 = r.uniform(.62, .68); H.card(H.lay((t, y0), (sg * .10, -1, 0), (y0 - lerp(.55, .49, k)) * .81 + r.uniform(-.02, .02), (.010, .012), 4, stop=lambda a: .41), w(.075), "short", r.uniform(.82, .95))
    c = int([15, 9, 7, 5][q])
    for lift, tn, sh in ((.030, .90, 0), (.044, 1.0, .5), (.056, 1.07, .25)):
        for i in range(c):
            k = min(1, max(0, (i + sh + r.uniform(-.2, .2)) / c)); z = lerp(.255, -.300, k); fr = 1 - smooth(0, .55, k); lift_ = lift * lerp(.55, 1, smooth(0, .22, k)) * lerp(1, .75, smooth(.6, 1, k)); root = H.parting(px + .005, z); H.card(H.over(root, (-lerp(.92, 2.55, k), lerp(.70, .56, k) + r.uniform(-.03, .03)), lift_, start=.010, rise=.32, bulge=.024 * fr * smooth(0, .15, k), sway=.12 * fr), w(.140), "short", tn * r.uniform(.94, 1.05))
        for i in range(max(3, c - 5)): k = (i + sh + .3) / max(3, c - 5); H.card(H.over(H.parting(px + .012, lerp(.262, -.300, k)), (lerp(1.05, 2.6, k), .60 + r.uniform(-.03, .03)), lift * .55, rise=.5), w(.130), "short", tn * r.uniform(.92, 1.02))
    if q == 0: H.fringe(ln, lambda t: (-.9, .30, .1) if abs(t) < .62 else (0, -.62, -.62), a=1.12, n=60, tone=.92)
