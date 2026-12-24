# Town people: hair. HOW TO ADD A HAIRSTYLE
#   Hair is made of cards: narrow, slightly arched strips that carry painted strands (sheets.py STRIPS) and lie over each
#   other in layers, on top of a thin opaque under-layer that hides the scalp.
#   1. @style("shoulder") names it (ids: PARTS2.style in js/cast2/parts.js).  fn(H, q) gets a Hair kit H and the level q.
#   2. H.cap(line, lift)        the closed, smooth volume of the hair down to the hairline (hairline() gives a normal one). It makes the outline.
#      H.curtain(end, lift)     for long hair: the closed sheet that hangs on from it, round the back and beside the face
#   3. Locks lie ON that volume and hug it; they only give it strands, a direction and soft ends. "lift" now counts from the volume (0 = on it,
#      .004 to .014 is plenty; roots at -.010 come out of it without an edge). Every lock is a line of points, then H.card(points, width, ...) lays a card:
#        H.over(root, (t, y))      from the parting over the head to a place on its side (lift, bulge, sway; sink=.012 lets the tip dive in again)
#        H.lay((t, y), way, long)  a lock lying on the head, for short hair and for the lower layers
#        H.drop(points, end)       lets it hang on from there, round neck and shoulders, down to `end` (body units above the chin)
#        H.edge(line, way)         locks that grow out of the hairline
#        H.parting(x, z)           a point on top of the head (x to the side, z forward from the middle of the skull)
#      Few wide locks look better than many thin ones: 0.09 to 0.13 wide, never thinner than half of that at the tip.
#      Several layers with a growing lift; the lower ones darker (tone), the top one lighter. Roots start at the parting or the hairline.
#   4. Hair that covers the ears sets H.meta["noears"] = 1 (the app presses the ears flat under it).
#   Levels 2 and 3 are made by themselves (one closed shape round all cards; fn is only called with q 0 and 1). Cards that a hat must remove (buns, tails on
#   top of the head) get reg="updo"; everything else is pressed flat under a hat by the app.
# Goals: level 0 up to 5000 triangles, 1 up to 1500, 2 about 350, 3 about 90.
from core import *
import sheets, sdf
from base import CROWN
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
def fewer(H, limit=110):
    """Far away a style may have `limit` triangles. Too many: the shortest edge between two four-sided faces inside a surface is drawn together to one point, which costs nothing one could see
    (two triangles each time). Faces and points keep their numbers."""
    m = H.m; size = lambda: sum(len(f) - 2 for f in m.f)
    while size() > limit:
        E = {}
        for k, f in enumerate(m.f):
            for i in range(len(f)): E.setdefault(tuple(sorted((f[i], f[(i + 1) % len(f)]))), []).append(k)
        rim = {i for e, F in E.items() if len(F) != 2 for i in e}; C = [(float(np.linalg.norm(np.subtract(m.v[a], m.v[b]))) * (2 - float(np.dot(H.N[a], H.N[b]))), a, b) for (a, b), F in E.items() if len(F) == 2 and all(len(m.f[k]) == 4 for k in F) and a not in rim and b not in rim]
        if not C: print("  ", size(), "triangles, limit", limit); return
        _, a, b = min(C); m.v[a] = (np.array(m.v[a]) + m.v[b]) / 2; n = np.array(H.N[a]) + H.N[b]; H.N[a] = n / np.linalg.norm(n); m.w[a] = (np.array(m.w[a]) + m.w[b]) / 2
        for k, f in enumerate(m.f):
            if b not in f: continue
            if a in f: j = f.index(b); m.f[k] = f[:j] + f[j + 1:]; H.uv[k] = [u for i, u in enumerate(H.uv[k]) if i != j]
            else: m.f[k] = tuple(a if i == b else i for i in f)
class Hair:
    def __init__(s, B, q, seed=1):
        if "nape" not in B._h:      # the map of the head is measured from outside; near the nape the shoulders are in the way, so there it is measured from inside
            R = B._map().copy(); np_, nt = R.shape[0] - 1, R.shape[1]; T = B.tree(("head", "neck"))[0]
            for j in range(np_ + 1):
                p = pi * .92 * j / np_
                if p < 1.75: continue
                for i in range(nt):
                    t = 2 * pi * i / nt
                    if abs(wrap(t)) < 1.7: continue
                    h = T.ray_cast(Vector(B.SC), Vector(V3(math.sin(p) * math.sin(t), math.cos(p), math.sin(p) * math.cos(t))), 1.2); R[j, i] = min(R[j, i], h[3]) if h[0] is not None else R[j - 1, i]
            B._h["map"] = R; B._h["nape"] = 1
        s.B, s.q, s.m, s.uv, s.N, s.r, s.pts, s.meta = B, q, Mesh(), [], [], np.random.default_rng(seed), [], dict(card=1)
    def _strip(s, kind): k = [n for n in sheets.STRIPS if n.rstrip("0123456789") == kind]; return sheets.STRIPS[k[int(s.r.integers(len(k)))]]
    vol = None      # how far the closed volume stands off the skin: vol(t, ph)
    def cap(s, line, lift=.034, round_=.42, kind="straight", tone=.82, body=None):
        """The closed volume of the hair. lift: a number or f(t, ph), how far it stands off the skin; it rises from the hairline within `round_` (an angle seen from the middle of the head).
        body: another line for this rise, where hair goes on over the hairline (long hair passes the ears without a dent)."""
        B = s.B; f = lift if callable(lift) else (lambda t, ph: lift); A = [2 * pi * i / 120 for i in range(121)]; 
        def find(t, y):      # the first place from the crown down that is as low as y (the neck comes back in under the skull)
            for ph in np.linspace(.2, pi * .91, 110):
                if B.SC[1] + math.cos(ph) * B.radius(t, ph) <= CHIN + y * CROWN: return ph
            return pi * .80
        E = np.array([find(t, line(t)) for t in A]); Eb = E if body is None else np.array([find(t, body(t)) for t in A]); edge = lambda t: float(np.interp(t % (2 * pi), A, E)); rise = lambda t: float(np.interp(t % (2 * pi), A, Eb))
        s.vol = lambda t, ph: f(t, ph) * (lambda e: 1 - (1 - e) ** 2.2)(min(1, max(0, (rise(t) - ph) / round_)))
        rows = (11, 7, 4, 3)[s.q]; parts = [((0, .84, 9), (.84, 1.30, 11), (1.30, 1.84, 6), (1.84, 2.14, 5), (2.14, pi, 9)), ((0, .84, 5), (.84, 1.30, 6), (1.30, 1.84, 3), (1.84, 2.14, 3), (2.14, pi, 5))][min(s.q, 1)]; T = [x for a, b, k in parts for x in np.linspace(a, b, k, endpoint=False)]; T = T + [pi] + [2 * pi - x for x in T[:0:-1]]; n = len(T); u0, u1 = sheets.STRIPS[kind + "0"]; a, b = lerp(u0, u1, .26), lerp(u0, u1, .74); G = []
        for k in range(rows + 1): g = 1 - (1 - k / rows) ** 1.45; G.append([s._v(B.at_ph(t, max(.03, edge(t) * g), s.vol(t, edge(t) * g) + (.007 if k < rows else .003)), B, t) for t in T])
        top = s._v(B.at_ph(0, 0.0, s.vol(0, 0) + .007), B, 0); V = [min(.72, .05 + .67 * (1 - (1 - k / rows) ** 1.45)) for k in range(rows)]; ve = lambda t: lerp(.985, .945, smooth(.85, 1.05, abs(wrap(t))))
        mid = (u0 + u1) / 2; calm = lambda k: lerp(.10, 1, smooth(.62, .95, k / rows)); U = lambda i, k: lerp(mid, a if i % 2 else b, calm(k) * lerp(.30, 1, smooth(.75, 1.0, abs(wrap(T[i % n])))))      # quiet above, where locks lie on it: strands only towards its edge
        for i in range(n): u = (U(i, 0), U(i + 1, 0)); s.m.face((top, G[0][i], G[0][(i + 1) % n]), slot="hair", tone=tone, reg="under"); s.uv.append([(u[0], .02), (u[0], .05), (u[1], .05)])
        for k in range(rows):
            for i in range(n): j = (i + 1) % n; s.m.face((G[k][i], G[k][j], G[k + 1][j], G[k + 1][i]), slot="hair", tone=tone * (.88 if k == rows - 1 else 1), reg="under"); s.uv.append([(U(i, k), V[k]), (U(i + 1, k), V[k]), (U(i + 1, k + 1), V[k + 1] if k < rows - 1 else ve(T[j])), (U(i, k + 1), V[k + 1] if k < rows - 1 else ve(T[i]))])
    front = None      # for hanging hair: the angle of its front edge beside the face at a height (body units above the chin)
    def curtain(s, end, lift=.040, front=None, top=.80, close=.6, curl=.030, tone=.84, kind="straight"):
        """A closed sheet of hanging hair, from inside the cap down to end(t), round the back from the front edge on one side to the other."""
        fr = front or (lambda y: 1.0); s.front = lambda y: float(np.ravel(fr(y))[0]); n, K = ((48, 13), (26, 7))[min(s.q, 1)]; a0 = s.front(.40); u0, u1 = sheets.STRIPS[kind + "0"]; a, b = lerp(u0, u1, .24), lerp(u0, u1, .76); C = []
        for i in range(n + 1):
            t = wrap(lerp(a0, 2 * pi - a0, i / n)); P = [s.B.on_head(t, y, s.vol(t, s.B.ph_of(t, y)) + lerp(-.012, .004, smooth(top, .62, y))) for y in np.linspace(top, .50, 5)]; P = s.drop(P, end(t), lift, close, curl=curl); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; C.append(np.column_stack([np.interp(np.linspace(0, L[-1], K + 1), L, np.array(P)[:, c]) for c in range(3)]))
        C = np.array(C)
        for _ in range(2): C[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4
        I = [[s._v(p, s.B, n=unit(V3(p[0], (p[1] - s.B.SC[1]) * .5 if p[1] > s.B.SC[1] else 0, p[2] - s.AX))) for p in c] for c in C]
        for i in range(n):
            for k in range(K): u = (a, b) if i % 2 else (b, a); g = lambda j: .06 + .92 * j / K; s.m.face((I[i][k], I[i + 1][k], I[i + 1][k + 1], I[i][k + 1]), slot="hair", tone=tone * lerp(1, .9, k / K), reg="under"); s.uv.append([(u[0], g(k)), (u[1], g(k)), (u[1], g(k + 1)), (u[0], g(k + 1))])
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
    def _on(s, u, d): t, ph = math.atan2(u[0], u[2]), math.acos(max(-1, min(1, u[1]))); return s.B.at_ph(t, ph, d + (s.vol(t, ph) if s.vol else 0))
    def over(s, a, b, lift=.010, start=-.016, rise=.18, bulge=0.0, n=12, sway=0.0, sink=0.0):
        """The shortest way over the head from a to b; lift: how far off the skin at the end, bulge: more in the middle, sway: to the side, sink: how deep the tip dives back into the volume."""
        u, v = s._u(a), s._u(b); w = math.acos(max(-1, min(1, float(np.dot(u, v))))); P = []; sd = unit(np.cross(u, v)) if w > .02 else V3(0, 0, 0)
        for i in range(n + 1): k = i / n; q = (u * math.sin((1 - k) * w) + v * math.sin(k * w)) / math.sin(w) if w > .02 else u; q = unit(q + sd * sway * math.sin(k * pi)); P.append(s._on(q, lerp(start, lift, smooth(0, rise, k)) + bulge * math.sin(k * pi) - sink * smooth(.70, 1, k)))
        return P
    def lay(s, root, way, long=.3, lift=(-.008, .008, -.003), n=6, bend=0.0, stop=None):
        """A lock lying on the head, from root in direction way. lift: root, middle, tip. stop: a hairline it does not grow past (needed round the ears)."""
        u = s._u(root); w = np.array(way, float); li = lambda i: float(np.interp((i + 1) / n, np.linspace(0, 1, len(lift)), lift)); P = [s._on(u, lift[0])]; R = np.linalg.norm(P[0] - s.B.SC)
        for i in range(n):
            if stop and len(P) > 2 and (P[-1][1] - CHIN) / .81 < stop(math.atan2(P[-1][0], P[-1][2] - s.B.SC[2])): break
            if P[-1][1] < s.B.SC[1] - .16:   # below the ears the head is a neck: go straight down round it
                p = P[-1]; a = math.atan2(p[0], p[2] - s.AX) + way[0] * long / n * .5; y = p[1] - long / n; k = li(i) + .012; r = s.around(a, y - CHIN) + k; r0 = math.hypot(p[0], p[2] - s.AX); r = max(r, lerp(r0, r, .75)); P.append(V3(math.sin(a) * r, y, s.AX + math.cos(a) * r)); continue
            t = w - u * np.dot(w, u); t = unit(t) if np.linalg.norm(t) > 1e-6 else V3(0, 0, -1); t = unit(t + np.cross(u, t) * bend * (i + 1) / n); u = unit(u + t * long / n / R); w = t; P.append(s._on(u, li(i)))
        return P
    def drop(s, P, end, lift=.05, close=.6, drift=0.0, curl=0.0, step=.075):
        """Hangs on from the last point. end: body units above the chin; close: how much it is drawn to the neck; curl: the tips turn in."""
        p = P[-1]; a = math.atan2(p[0], p[2] - s.AX); r0 = math.hypot(p[0], p[2] - s.AX); y0 = y = p[1] - CHIN; L = []; last = r0; sg = 1 if a > 0 else -1; a0, da, wf = abs(a), 0.0, smooth(1.9, 1.05, abs(a))
        while y > end + step * .4 and len(L) < 40:
            y = max(end, y - step); da += drift * step; a = sg * (a0 + da + ((s.front(y) - s.front(y0)) * wf if s.front else 0)); b = s.around(a, y) + lift + .050 * smooth(.04, -.08, y); r = max(b, lerp(r0, min(r0, b), close * smooth(0, .75, y0 - y)))
            if b > last + .075 and abs(math.sin(a)) > .6: break      # it has reached the shoulder
            last = r; L.append([a, y, r])
        n = len(L)
        for _ in range(2):
            for i in range(1, n - 1): L[i][2] = max(s.around(L[i][0], L[i][1]) + lift * .8 + .045 * smooth(.04, -.08, L[i][1]), (L[i - 1][2] + 2 * L[i][2] + L[i + 1][2]) / 4)
        return list(P) + [V3(math.sin(a) * (r - curl * smooth(.6, 1, (i + 1) / n)), CHIN + y, s.AX + math.cos(a) * (r - curl * smooth(.6, 1, (i + 1) / n))) for i, (a, y, r) in enumerate(L)]
    def edge(s, line, way, a=1.0, n=26, long=.24, width=.080, kind="short", tone=.92, lift=(.002, .008, -.004), rows=2):
        """Locks that grow out of the hairline and are combed away from it, so that it never ends in a hard edge. way(t): direction the hair is combed in. rows: a second row further up covers the volume where the top locks start."""
        n = max(6, int(n * (1, .5, .4, .4)[s.q]))
        for i, h in ((i, h) for h in ([.075, 0] if rows > 1 and s.q == 0 else [0]) for i in range(n)): t = lerp(-a, a, (i + s.r.uniform(.3, .7)) / n); w_ = np.array(way(t), float); s.card(s.lay((t, line(t) + h + s.r.uniform(-.006, .010) + width * .30 * math.hypot(w_[0], w_[2]) / np.linalg.norm(w_)), way(t), long * s.r.uniform(.85, 1.15), lift, 6, stop=lambda t: line(t) + .02), lambda k: width * lerp(.9, .55, smooth(.4, 1, k)), kind, tone * s.r.uniform(.94, 1.05))
    def card(s, P, width, kind="straight", tone=1.0, reg="", bone=None, tip=1.0, face=None, fine=True):
        """Lays a card along points P. width: a number or a function of 0 root … 1 tip. face: direction its flat side looks (default: away from the head). fine=False: a lower layer that is hardly seen (a third of the triangles)."""
        n = max(3, [min(len(P), 9) if fine else min(len(P), 5), 5, 4, 3][s.q]); Q = spline(P, n) if len(P) < 15 or s.q > 1 else spline(P[:11], (9 if fine else 5, 4)[s.q])[:-1] + spline(P[10:], (6 if fine else 4, 3)[s.q]); n = len(Q); B = s.B; s.pts += Q; w = F(width); a, b = s._strip(kind); fr = []; side0 = None
        for i, p in enumerate(Q):
            t = unit(Q[min(i + 1, n - 1)] - Q[max(i - 1, 0)]); c = B.SC + V3(0, min(0, p[1] - B.SC[1] + .25), 0); o = unit(p - c) if face is None else np.array(face, float); sd = np.cross(t, o); sd = unit(sd) if np.linalg.norm(sd) > .05 else side0; sd = -sd if side0 is not None and np.dot(sd, side0) < 0 else sd; side0 = sd; fr.append((unit(np.cross(sd, t)) if np.dot(np.cross(sd, t), o) > 0 else -unit(np.cross(sd, t)), sd))
        cols = [(-1, 0), (0, 1), (1, 0)] if s.q == 0 and fine else [(-1, 0), (1, 0)]; R = []; wrap_on = s.vol is not None and not bone and face is None and reg != "updo"
        def hug(p, d, c, h):      # the same height over the volume as the middle of the card, a little lower at the sides: no edge stands off
            g = p + d + 0; k = smooth(SC1 - .34, SC1 - .06, p[1]) if wrap_on else 0; flat = g + o * h * .16 * c
            if k <= 0: return flat
            t0, p0, r0 = B.where(p); t1, p1, _ = B.where(g); dr = V3(math.sin(p1) * math.sin(t1), math.cos(p1), math.sin(p1) * math.cos(t1)); off = r0 - s.vol(t0, p0); return lerp(flat, B.SC + dr * (B.radius(t1, p1) + s.vol(t1, p1) + off + h * (.05 * c - .05 * (1 - c))), k)
        SC1 = B.SC[1]
        for i, p in enumerate(Q): k = i / (n - 1); h = w(k); o, sd = fr[i]; R.append([s._v(hug(p, sd * h * x / 2, c, h), B, n=unit(o * 1.0 + sd * x * .42)) for x, c in cols]); [s.m.w.__setitem__(j, bone(p) if callable(bone) else W(**{bone: 1})) for j in R[-1] if bone]
        for i in range(n - 1):
            for j in range(len(cols) - 1): f = lambda jj: lerp(a, b, jj / (len(cols) - 1)); g = lambda ii: ii / (n - 1) * tip; s.m.face((R[i][j], R[i][j + 1], R[i + 1][j + 1], R[i + 1][j]), slot="hair", tone=tone * lerp(.93 if wrap_on else .74, 1.0, smooth(0, .35, (i + .5) / n)), reg=reg); s.uv.append([(f(j), g(i)), (f(j + 1), g(i)), (f(j + 1), g(i + 1)), (f(j), g(i + 1))])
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
            d = V3(math.sin(p) * math.sin(t), math.cos(p), math.sin(p) * math.cos(t)); c = U @ d; k = c > math.cos(.24 if q == 2 else .34); return max(np.percentile(R[k], 88) if k.sum() > 2 else 0, B.radius(t, min(p, 2.8)) + (.026 if q == 2 else .062)), d
        for i in range(nt):
            t = -pi + 2 * pi * i / nt; kt = np.abs((ta - t + pi) % (2 * pi) - pi) < win; low = np.percentile(X[kt, 1], 4) if kt.sum() > 3 else SC[1]; kp = (np.abs((th - t + pi) % (2 * pi) - pi) < win) & (ph > .3); end = np.percentile(ph[kp], 97) if kp.sum() > 3 else .8; col = []
            if low > SC[1] - .28:      # short here: down to the hairline, where it meets the skin
                for k in range(1, K + H + 1): p = end * (k / (K + H)) ** .9; r, d = polar(t, p); r = B.radius(t, min(p, 2.8)) + (.020 if q == 2 else .034) if k == K + H else r; col.append(SC + d * r)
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
    r = H.r; ln = hairline(); lo = hairline(burn=.12, ear=.10, back=.02); px = .15; H.meta["noears"] = 1; m = [1.0, .5, .5, .4][q]; k_ = [1, 1.7, 1.5, 1.6][q]; wd = lambda w: (lambda t: w * k_ * lerp(.85, 1, smooth(0, .25, t)) * lerp(1, .62, smooth(.62, 1, t)))
    H.cap(ln, lambda t, ph: lerp(.046, .034, smooth(.5, 1.5, ph)) - .010 * smooth(0, .5, math.sin(t) * ph) * smooth(1.6, .4, abs(wrap(t))), body=lambda t: lerp(ln(t), lo(t), smooth(.80, 1.05, abs(wrap(t)))))
    end = lambda t: lerp(-.30, -.13, smooth(2.9, 2.1, abs(t))) if abs(t) > 1.9 else lerp(-.13, -.20, smooth(1.6, 1.05, abs(t)))
    H.curtain(end, .046, front=table([(-.40, .98), (-.15, 1.01), (.12, 1.10), (.30, 1.10), (.46, .98), (.7, .90)]), close=.45)
    c = int(17 * m)
    for lift, tn, sh, w, fine in ((.003, .92, 0, .135, False), (.009, 1.0, .5, .115, True)):     # two layers from the parting; behind it everything starts at the crown and crosses the middle
        for sd in (1, -1):
            for i in range(c):
                k = min(1, max(0, (i + sh + r.uniform(-.15, .15)) / c)); root = H.parting(px * (1 - smooth(.45, .85, k)) + sd * .004, lerp(.262, -.17, k ** .9)); t1 = sd * lerp(1.03, 3.22, k ** .85)
                P = H.over(root, (t1, lerp(.67, .50, smooth(0, .22, k))), lift, sway=sd * .12 * (1 - k)); a = abs(t1); H.card(H.drop(P, end(min(a, 3.1)) + r.uniform(-.05, .03), .050 + lift, close=.45, curl=.035), wd(w), tone=tn * r.uniform(.93, 1.05), fine=fine)
    H.edge(ln, lambda t: (lerp(.85, .25, smooth(.5, .85, abs(t))) * (1 if math.sin(t) * .6 > px * .9 else -1), lerp(.30, -.25, smooth(.45, .90, abs(t))), lerp(-.1, -1, smooth(.45, .85, abs(t)))), a=.74, n=26)

@style("side")
def side(H, q):
    """Example of short hair: sides and back in long soft rows, the top combed over from a parting."""
    r = H.r; ln = hairline(burn=.48, back=.13); m = [1.0, .5, .5, .4][q]; k_ = [1, 1.45, 1.5, 1.6][q]; px = .165; w = lambda x: (lambda t: x * k_ * lerp(.85, 1, smooth(0, .3, t)) * lerp(1, .60, smooth(.6, 1, t)))
    H.cap(ln, lambda t, ph: lerp(.050, .020, smooth(.70, 1.45, ph)) + .022 * gauss(ph - .80, .30) * smooth(1.3, .3, abs(wrap(t) + .25)) - .014 * smooth(.05, .5, math.sin(t) * ph) * smooth(2.4, 1.4, abs(wrap(t))) * smooth(1.6, .9, ph), round_=.36, tone=.90)
    for y, c, l, w0 in ((.74, 18, .30, .115), (.62, 20, .30, .115), (.50, 20, .28, .115), (.39, 20, .26, .120), (.30, 19, .20, .120)):
        for i in range(int(c * m)):
            t = pi + lerp(-2.02, 2.02, (i + r.uniform(.25, .75)) / int(c * m)); a = abs(wrap(t)); y_ = y + r.uniform(-.03, .03)
            if y_ < ln(t) + .06 or (y > .55 and a < 2.45): continue      # further up the combed-over top lies there
            H.card(H.lay((t, y_), (math.sin(t) * .1 + .16, -1, -.55 * smooth(2.4, 1.6, a)), l * r.uniform(.9, 1.1), (-.010, .006, -.004), 6, stop=lambda t: ln(t) + .015), w(w0), "short", r.uniform(.90, 1.02))
    c = int([14, 8, 7, 5][q])
    for lift, tn, sh in ((.003, .94, 0), (.009, 1.02, .5)):
        for i in range(c):
            k = min(1, max(0, (i + sh + r.uniform(-.15, .15)) / c)); z = lerp(.255, -.300, k); fr = 1 - smooth(0, .55, k)
            H.card(H.over(H.parting(px - .004, z), (-lerp(.96, 2.7, k), lerp(.68, .56, k) + r.uniform(-.03, .03)), lift, sway=.12 * fr, sink=.003), w(.130), "short", tn * r.uniform(.95, 1.04))
        for i in range(max(3, c - 5)): k = (i + sh + .3) / max(3, c - 5); H.card(H.over(H.parting(px + .006, lerp(.262, -.300, k)), (lerp(1.05, 2.6, k), .60 + r.uniform(-.03, .03)), lift * .7, sink=.003), w(.120), "short", tn * r.uniform(.94, 1.02))
    H.edge(ln, lambda t: (-.9 if math.sin(t) * .6 < px else .9, .28, .05) if abs(t) < .62 else (0, -.40, -.90), a=.80, n=22, long=.34, width=.112)
