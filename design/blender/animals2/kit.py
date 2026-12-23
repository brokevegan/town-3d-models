# Town animals, part 1: the modelling kit (numpy only). An animal is a signed distance field: muscles, bones and skin
# are smooth-blended shapes, so the body is ONE continuous surface. Everything later (skin weights, fur direction,
# normals, contact shade) is read from the same field, so there is nothing heavy to bake.
# Frame: y up, the animal faces +z, +x is its left side. Units: metres. Fields are symmetric (evaluated at |x|).
import math
import numpy as np
F = np.float32

def V(*a): return np.array(a, dtype=F)
def unit(v): v = np.asarray(v, dtype=F); return v / max(float(np.linalg.norm(v)), 1e-9)
def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * t
def lerp3(a, b, t): return V(*a) * (1 - t) + V(*b) * t

class Table:
    """Smooth (monotone cubic) curves through rows (t, a, b, ...); vectorised."""
    def __init__(s, rows):
        R = np.array(sorted(rows), dtype=np.float64); s.t, s.y = R[:, 0], R[:, 1:]
        h = np.diff(s.t)[:, None]; d = np.diff(s.y, axis=0) / h; m = np.zeros_like(s.y); m[0], m[-1] = d[0], d[-1]
        a, b = d[:-1], d[1:]; ok = a * b > 0
        m[1:-1] = np.where(ok, 2 * a * b / np.where(ok, a + b, 1), 0); s.m = m
    def __call__(s, t):
        t = np.clip(np.asarray(t, dtype=np.float64), s.t[0], s.t[-1]); i = np.clip(np.searchsorted(s.t, t) - 1, 0, len(s.t) - 2)
        H = s.t[i + 1] - s.t[i]; u = (t - s.t[i]) / H; H = H[..., None]; u = u[..., None]; u2 = u * u; u3 = u2 * u
        return ((2 * u3 - 3 * u2 + 1) * s.y[i] + (u3 - 2 * u2 + u) * H * s.m[i] + (-2 * u3 + 3 * u2) * s.y[i + 1] + (u3 - u2) * H * s.m[i + 1]).astype(F)

def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * h * k / 6
def smax(a, b, k): return -smin(-a, -b, k)

# ---------- shapes: functions of points (N, 3) → distance ----------
def frame(fwd, up=(0, 1, 0)):
    f = unit(fwd); l = unit(np.cross(np.asarray(up, dtype=F), f)); u = np.cross(f, l).astype(F); return f, u, l
def cap(a, b, ra, rb, flat=None):
    """A tapered limb from a to b. flat=(direction, factor): thinner (<1) or wider (>1) along that direction."""
    a, b = V(*a), V(*b); ba = b - a; L = float(ba @ ba) or 1e-9
    fd = None if flat is None else (unit(flat[0]), float(flat[1]))
    def fn(P):
        q = P - a; t = np.clip(q @ ba / L, 0, 1); q = q - t[:, None] * ba; r = ra + (rb - ra) * t
        if fd is None: return np.sqrt((q * q).sum(1)) - r
        c = q @ fd[0]; e = q + (c * (1 / fd[1] - 1))[:, None] * fd[0]; k = np.sqrt((e * e).sum(1))
        g = q + (c * (1 / fd[1] ** 2 - 1))[:, None] * fd[0]; gl = np.sqrt((g * g).sum(1))
        return (k - r) * np.where(gl > 1e-7, k / np.maximum(gl, 1e-7), min(1.0, fd[1]))
    fn.bb = ((a + b) / 2, math.sqrt(L) / 2 + max(ra, rb) * max(1.0, fd[1] if fd else 1.0)); return fn
def ell(c, r, fwd=(0, 0, 1), up=(0, 1, 0)):
    """An ellipsoid; r = (half width, half height, half length) in its own frame."""
    c = V(*c); f, u, l = frame(fwd, up); M = np.stack([l, u, f], 1); r = V(*r)
    def fn(P):
        q = (P - c) @ M; k0 = np.sqrt(((q / r) ** 2).sum(1)); k1 = np.sqrt(((q / (r * r)) ** 2).sum(1))
        return np.where(k1 > 1e-7, k0 * (k0 - 1) / np.maximum(k1, 1e-7), -float(r.min()))
    fn.bb = (c, float(r.max())); return fn
def loft(rows, o=(0, 0, 0), fwd=(0, 0, 1), up=(0, 1, 0), ends=(0.02, 0.02)):
    """A body drawn like a blueprint: rows (t along fwd, top, bottom, half width, widest -1..1, squareness 2..4)."""
    o = V(*o); f, u, l = frame(fwd, up); R = [tuple(r) + (0.0, 2.0)[len(r) - 4:] if len(r) < 6 else tuple(r) for r in rows]
    T = Table(R); t0, t1 = R[0][0], R[-1][0]; e0, e1 = ends
    def fn(P):
        q = P - o; t = q @ f; y = q @ u; x = q @ l; tc = np.clip(t, t0, t1); c = T(tc)
        s = np.ones_like(tc)
        if e0: k = np.clip(1 - (tc - t0) / e0, 0, 1); s = s * np.sqrt(np.maximum(1 - k * k, 1e-4))
        if e1: k = np.clip(1 - (t1 - tc) / e1, 0, 1); s = s * np.sqrt(np.maximum(1 - k * k, 1e-4))
        cy = (c[:, 0] + c[:, 1]) / 2; h = (c[:, 0] - c[:, 1]) / 2; cy = cy + c[:, 3] * h
        hh = np.where(y > cy, c[:, 0] - cy, cy - c[:, 1]) * s; hh = np.maximum(hh, 1e-4); w = np.maximum(c[:, 2] * s, 1e-4); n = c[:, 4]
        a = np.maximum(np.abs(x) / w, 1e-6); b = np.maximum(np.abs(y - cy) / hh, 1e-6)
        k = (a ** n + b ** n) ** (1 / n); g = np.sqrt((a ** (n - 1) / w) ** 2 + (b ** (n - 1) / hh) ** 2) * k ** (1 - n)
        d = np.maximum((k - 1) / np.maximum(g, 1e-6), -np.minimum(w, hh)); dt = np.abs(t - tc)
        return np.where(dt > 0, np.sqrt(np.maximum(d, 0) ** 2 + dt * dt), d).astype(F)
    return fn
def tube(pts, radii, n=None, flat=None):
    """A soft curved tube through points (neck, tail); flat like cap()."""
    pts = np.array(pts, dtype=F); T = Table([(i, *p, r) for i, (p, r) in enumerate(zip(pts, radii))]); m = n or (len(pts) - 1) * 4
    N = len(pts) - 1; Q = T(np.linspace(0, N, m + 1)); fd = unit(flat[0]) if flat else V(1, 0, 0); ff = float(flat[1]) if flat else 1.0; fd2 = fd * (1 / ff - 1); fg = fd * (1 / ff ** 2 - 1)
    def fn(P):
        best = np.full(len(P), 1e9, F); at = np.zeros(len(P), F) # the nearest place on the line: first on a chain of straight pieces ...
        for i in range(m):
            a, ba = Q[i, :3], Q[i + 1, :3] - Q[i, :3]; q = P - a; t = np.clip(q @ ba / max(float(ba @ ba), 1e-12), 0, 1); q = q - t[:, None] * ba; q = q + (q @ fd)[:, None] * fd2; d = np.sqrt((q * q).sum(1)) - (Q[i, 3] + (Q[i + 1, 3] - Q[i, 3]) * t); w = d < best; best[w] = d[w]; at[w] = (i + t[w]) * N / m
        for _ in range(3): c = T(at); tn = (T(np.minimum(at + .02, N)) - T(np.maximum(at - .02, 0)))[:, :3] / np.maximum(np.minimum(at + .02, N) - np.maximum(at - .02, 0), 1e-6)[:, None]; at = np.clip(at + np.clip(((P - c[:, :3]) * tn).sum(1) / np.maximum((tn * tn).sum(1), 1e-12), -.3, .3) * .8, 0, N) # ... then on the curve itself, or every joint of the chain would show as a ring
        c = T(at); q = P - c[:, :3]; x = q @ fd; e = q + x[:, None] * fd2; k = np.sqrt((e * e).sum(1)); g = q + x[:, None] * fg; gl = np.sqrt((g * g).sum(1)); return ((k - c[:, 3]) * np.where(gl > 1e-7, k / np.maximum(gl, 1e-7), min(1.0, ff))).astype(F)
    fn.curve = Q; mid = Q[:, :3].mean(0); fn.bb = (mid, float(np.linalg.norm(Q[:, :3] - mid, axis=1).max() + Q[:, 3].max() * (flat[1] if flat and flat[1] > 1 else 1))); return fn
def leaf(base, tip, side, w, thick, cup=0.0, curve=0.0, wmid=0.45, base_w=0.45, point=1.0):
    """An ear or a wing: a curved, cupped sheet from base to tip. side: the direction of its width; +cup hollows the face."""
    base, tip = V(*base), V(*tip); f = unit(tip - base); L = float(np.linalg.norm(tip - base)); s = unit(np.asarray(side, F) - f * float(np.dot(side, f))); n = np.cross(s, f).astype(F)
    prof = Table([(0, base_w), (wmid * 0.5, (1 + base_w) / 2 + 0.08), (wmid, 1), ((1 + wmid) / 2, 0.80), (0.93, 0.38 / point), (1, 0.12 / point)])
    def fn(P):
        q = P - base; t = q @ f / L; x = q @ s; z = q @ n; tc = np.clip(t, 0, 1); ww = prof(tc)[:, 0] * w
        z = z - curve * L * (tc * (1 - tc) * 4) + cup * w * ((x / w) ** 2)
        a = x / np.maximum(ww, 1e-4); th = thick * (0.55 + 0.45 * np.sqrt(np.maximum(1 - tc, 0)))
        dx = np.maximum(np.abs(x) - ww, 0); dt = np.abs(t - tc) * L; e = np.sqrt(np.maximum(1 - np.clip(np.abs(a), 0, 1) ** 4, 0.08))
        return (np.sqrt(dx * dx + dt * dt + np.maximum(np.abs(z) - th * e * 0.5, 0) ** 2) - th * 0.5 + np.minimum(np.abs(z) - th * e * 0.5, 0) * 0.5).astype(F)
    fn.bb = ((base + tip) / 2, L / 2 + w + abs(curve) * L + abs(cup) * w); return fn
def seg_dist(P, pts):
    """Distance to a polyline and the place on it (0..1)."""
    pts = np.array(pts, dtype=F); best = np.full(len(P), 9e9, F); at = np.zeros(len(P), F); n = len(pts) - 1
    for i in range(n):
        a, b = pts[i], pts[i + 1]; ba = b - a; t = np.clip((P - a) @ ba / max(float(ba @ ba), 1e-9), 0, 1); d = ((P - a - t[:, None] * ba) ** 2).sum(1)
        m = d < best; best[m] = d[m]; at[m] = (i + t[m]) / n
    return np.sqrt(best), at
def bump(c, r, amp):
    """Pushes the skin out (+) or in (-) by amp around c; r: one number or (x, y, z)."""
    c = V(*c); r = np.asarray(r, F) * np.ones(3, F)
    def fn(P): return -amp * np.exp(-(((P - c) / r) ** 2).sum(1))
    fn.bb = (c, float(r.max()) * 2.4); return fn
def groove(pts, width, depth, fade=0.12):
    P3 = np.array(pts, dtype=F)
    def fn(P):
        d, t = seg_dist(P, P3); return depth * np.exp(-(d / width) ** 2) * ss(0, fade, t) * ss(0, fade, 1 - t)
    mid = P3.mean(0); fn.bb = (mid, float(np.linalg.norm(P3 - mid, axis=1).max()) + width * 2.4); return fn

BIG = 1e3
class Solid:
    """One closed skin. add(): blended in with softness k; sub(): carved out; disp(): pushes the skin in or out."""
    def __init__(s, name="body", half=True): s.ops = []; s.name = name; s.half = half; s.tris = (6000, 1500, 300); s.detail = None; s.grid = None
    def add(s, fn, bone, k=0.02, reg="body", flow=None, soft=None, wt=1.0):
        s.ops.append(dict(kind="add", fn=fn, bone=bone, k=k, reg=reg, flow=None if flow is None else unit(flow), soft=soft or max(k * 0.6, 0.004), wt=wt)); return fn
    def sub(s, fn, k=0.004): s.ops.append(dict(kind="sub", fn=fn, k=k)); return fn
    def disp(s, fn): s.ops.append(dict(kind="disp", fn=fn, k=0)); return fn
    def field(s, P, only=None):
        Q = P.astype(F).copy(); Q[:, 0] = np.abs(Q[:, 0]) if s.half else Q[:, 0]; d = np.full(len(Q), BIG, F)
        for o in s.ops:
            if only and o["kind"] not in only: continue
            bb = getattr(o["fn"], "bb", None); idx = None
            if bb is not None:
                m = ((Q - bb[0]) ** 2).sum(1) < (bb[1] + max(o["k"], 0.0) * 1.3 + 0.03) ** 2 if o["kind"] != "add" else None
                if m is not None:
                    idx = np.nonzero(m)[0]
                    if not len(idx): continue
            q = Q if idx is None else Q[idx]; v = o["fn"](q); c = d if idx is None else d[idx]
            c = smin(c, v, o["k"]) if o["kind"] == "add" else smax(c, -v, o["k"]) if o["kind"] == "sub" else c + v
            if idx is None: d = c.astype(F)
            else: d[idx] = c
        return d
    def big_field(s, P, n=60000, **k): return np.concatenate([s.field(P[i:i + n], **k) for i in range(0, len(P), n)]) if len(P) else np.zeros(0, F)
    def grad(s, P, e=0.0015):
        K = np.array([[1, -1, -1], [-1, -1, 1], [-1, 1, -1], [1, 1, 1]], F); g = np.zeros((len(P), 3), F)
        for k in K: g += k * s.big_field(P + k * e)[:, None]
        l = np.linalg.norm(g, axis=1, keepdims=True); return g / np.maximum(l, 1e-9), l[:, 0] / (4 * e)
    def onto(s, P, steps=3, e=0.0015, cap=None):
        """Moves points onto the skin."""
        P = P.astype(F).copy(); P0 = P.copy()
        for _ in range(steps):
            d = s.big_field(P); n, g = s.grad(P, e); P -= n * (np.clip(d / np.maximum(g, 0.3), -0.02, 0.02))[:, None]
        if cap:
            v = P - P0; l = np.linalg.norm(v, axis=1, keepdims=True); P = P0 + v * np.minimum(1, cap / np.maximum(l, 1e-9))
        return P
    def parts(s, P, bones, regs):
        """Per point: bone weights (N, bones), region weights (N, regs) and the fur direction."""
        Q = P.astype(F).copy(); sx = np.sign(Q[:, 0]); sx[sx == 0] = 1; Q[:, 0] = np.abs(Q[:, 0]) if s.half else Q[:, 0]
        A = [o for o in s.ops if o["kind"] == "add"]; D = np.stack([o["fn"](Q) for o in A], 1); m = D.min(1, keepdims=True)
        W = np.zeros((len(P), len(bones)), F); Rg = np.zeros((len(P), len(regs)), F); fl = np.zeros((len(P), 3), F)
        for i, o in enumerate(A):
            w = np.exp(-np.minimum((D[:, i] - m[:, 0]) / o["soft"], 40)) * o["wt"]
            b = o["bone"]
            if callable(b):
                for name, ww in b(Q).items(): W[:, bones[name]] += w * ww
            else: W[:, bones[b]] += w
            Rg[:, regs[o["reg"]]] += w
            if o["flow"] is not None: fl += w[:, None] * o["flow"]
        W /= np.maximum(W.sum(1, keepdims=True), 1e-9); Rg /= np.maximum(Rg.sum(1, keepdims=True), 1e-9)
        return W, Rg, fl
def along(axis, stops, soft):
    """Bone weights that change along a line: stops [(bone, start position), ...] in rising order of the axis."""
    ax = unit(axis)
    def fn(Q):
        t = Q @ ax; out = {}; left = np.ones(len(Q), F)
        for i in range(len(stops) - 1, 0, -1):
            w = ss(stops[i][1] - soft, stops[i][1] + soft, t) * left; out[stops[i][0]] = out.get(stops[i][0], 0) + w; left = left - w
        out[stops[0][0]] = out.get(stops[0][0], 0) + left; return out
    return fn

def eye(s, c, r, gaze, up=(0, 1, 0), slit=(1.25, 0.72), tilt=0.0, lid=0.17, k=0.45, low=0.0):
    """Lids round an eyeball at c (the ball itself is added by the builder). slit = half width and half height of the opening
    in ball radii, tilt lifts the outer corner."""
    c = V(*c); g, v, u = frame(gaze, up); a, b = slit[1] * r, slit[0] * r
    def parts(P):
        q = P - c; qu, qv, qg = q @ u, q @ v, q @ g; l = np.sqrt((q * q).sum(1)); return qu, qv - tilt * qu - low * r, qg, l
    def ball(P): return parts(P)[3] - r * (1 + lid)
    ball.bb = (c, r * 1.3)
    def open_(P):
        qu, qv, qg, l = parts(P); A = (np.abs(qv) - a * (1 - np.clip(np.abs(qu) / b, 0, 1.2) ** 2.2)) * 0.8
        return np.maximum(np.maximum(A, r * 0.93 - l), np.maximum(-qg + 0.1 * r, l - r * 1.75))
    open_.bb = (c, r * 1.8); s.sub_eye = getattr(s, "sub_eye", []) + [(open_, r * 0.10)]
    s.eyes = getattr(s, "eyes", []) + [dict(c=c, r=r, g=g, u=u, v=v, lid=lid, gap=(slit[1], slit[0], tilt, low))]
    return ball, k * r
def finish_eyes(s):
    for fn, k in getattr(s, "sub_eye", []): s.sub(fn, k)

# ---------- meshing ----------
def axis(lo, hi, h, fine=()):
    """Grid lines from lo to hi, spacing h, finer inside the ranges fine = [(a, b, spacing)]."""
    x = [lo]
    while x[-1] < hi:
        t = x[-1]; st = h
        for a, b, hf in fine:
            gap = max(a - t, t - b, 0.0); st = min(st, hf + gap * 0.35)
        x.append(t + st)
    return np.array(x, dtype=F)
def surface(solid, X, Y, Z, block=4):
    """Surface nets on a grid with uneven lines; only blocks near the skin are computed."""
    nx, ny, nz = len(X), len(Y), len(Z); D = np.empty((nx, ny, nz), F)
    ix, iy, iz = [np.unique(np.append(np.arange(0, n, block), n - 1)) for n in (nx, ny, nz)]
    G = np.stack(np.meshgrid(X[ix], Y[iy], Z[iz], indexing="ij"), -1).reshape(-1, 3); C = solid.big_field(G).reshape(len(ix), len(iy), len(iz))
    cx, cy, cz = [np.searchsorted(i, np.arange(n), side="right") - 1 for i, n in ((ix, nx), (iy, ny), (iz, nz))]
    cx, cy, cz = np.minimum(cx, len(ix) - 1), np.minimum(cy, len(iy) - 1), np.minimum(cz, len(iz) - 1)
    size = max(np.diff(X).max(), np.diff(Y).max(), np.diff(Z).max()) * block * 1.8
    near = np.abs(C) < size * 1.6; nb = near.copy()
    for ax in range(3):
        a = np.roll(nb, 1, ax) | np.roll(nb, -1, ax); nb = nb | a
    D[:] = C[np.ix_(cx, cy, cz)]; M = nb[np.ix_(cx, cy, cz)]; I = np.nonzero(M.ravel())[0]
    ii, jj, kk = np.unravel_index(I, D.shape); D.ravel()[I] = solid.big_field(np.stack([X[ii], Y[jj], Z[kk]], 1))
    S = D < 0; cnt = np.zeros((nx - 1, ny - 1, nz - 1), np.int8)
    cr = [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]
    for a, b, c in cr: cnt += S[a:nx - 1 + a, b:ny - 1 + b, c:nz - 1 + c]
    act = np.nonzero((cnt > 0) & (cnt < 8)); n = len(act[0]); idx = np.full(cnt.shape, -1, np.int32); idx[act] = np.arange(n)
    A = np.stack(act, 1); P = np.zeros((n, 3), F); w = np.zeros(n, F)
    for a in cr:
        for ax in range(3):
            if a[ax]: continue
            b = list(a); b[ax] = 1; p0 = A + np.array(a); p1 = A + np.array(b); d0 = D[tuple(p0.T)]; d1 = D[tuple(p1.T)]; m = (d0 < 0) != (d1 < 0)
            t = np.where(m, d0 / np.where(m, d0 - d1, 1), 0)[:, None]
            q0 = np.stack([X[p0[:, 0]], Y[p0[:, 1]], Z[p0[:, 2]]], 1); q1 = np.stack([X[p1[:, 0]], Y[p1[:, 1]], Z[p1[:, 2]]], 1)
            P += np.where(m[:, None], q0 + (q1 - q0) * t, 0); w += m
    P /= w[:, None]; quads = []
    for ax in range(3):
        o1, o2 = [(1, 2), (2, 0), (0, 1)][ax]; sl = [slice(None)] * 3; sl2 = [slice(None)] * 3; sl[ax] = slice(0, -1); sl2[ax] = slice(1, None)
        a, b = S[tuple(sl)], S[tuple(sl2)]; e = np.stack(np.nonzero(a != b), 1); flip = a[tuple(e.T)]
        ok = (e[:, o1] > 0) & (e[:, o2] > 0) & (e[:, o1] < D.shape[o1] - 1) & (e[:, o2] < D.shape[o2] - 1); e, flip = e[ok], flip[ok]
        q = []
        for d1, d2 in ((-1, -1), (0, -1), (0, 0), (-1, 0)):
            c = e.copy(); c[:, o1] += d1; c[:, o2] += d2; q.append(idx[tuple(c.T)])
        q = np.stack(q, 1); q[~flip] = q[~flip][:, ::-1]; quads.append(q)
    return P, np.concatenate(quads)
