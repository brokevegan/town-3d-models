"""The hero of the running game: a freshly baked pretzel with a graduation cap, thin limbs and canvas shoes. No Blender scene is needed;
the shape is computed here: a rope of dough swept along the outline of the drawn figure (120 x 120 units, ground at y = 114).
  python design/blender/any.py --online design/blender/runner/hero.py
writes out/hero.bin + hero.json (one mesh, every point belongs to a bone), out/hero-c.webp (colour), out/hero-h.webp (height)."""
import sys, os, math, json, gzip
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "town")]
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import paint as P
from paint import fbm, vnoise, voronoi, blur, sm, mix, hexc
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True); W, H = 2048, 512
SEG = [[[89,69],[80,64.6],[68,53],[60,47]], [[60,47],[52.8,41.6],[47.5,26],[38.5,26]], [[38.5,26],[28.5,26],[21,42],[21,60]], [[21,60],[21,82],[37,101],[60,101]], [[60,101],[83,101],[99,82],[99,60]], [[99,60],[99,42],[91.5,26],[81.5,26]], [[81.5,26],[72.5,26],[67.2,41.6],[60,47]], [[60,47],[52,53],[40,64.6],[31,69]]]
R0 = 6.3
ease = lambda t: t * t * (3 - 2 * t)
def curve(n=1600):
    pts = []; r = R0
    for si, s in enumerate(SEG):
        for i in range(n // 8 + (si == 7)):
            t = i / (n // 8); a = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3; x = sum(q * p[0] for q, p in zip(a, s)); y = sum(q * p[1] for q, p in zip(a, s))
            z = 0
            if si == 0: z = r * (1.7 - .8 * ease(t))
            elif si == 1: z = r * .9 * (1 - ease(min(1, t * 1.6)))
            elif si == 6: z = -r * .9 * ease(max(0, (t - .4) / .6))
            elif si == 7: z = r * (-.9 + 2.6 * ease(t))
            pts.append((x - 60, 114 - y, z))
    p = np.array(pts); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; L = d[-1]
    q = np.stack([np.interp(np.linspace(0, L, n + 1), d, p[:, i]) for i in range(3)], 1)
    for _ in range(6): q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
    return q, L
C, LEN = curve(); NC = len(C) - 1
def at(u):   # centre, tangent, side (in the plane of the pretzel, outwards), front
    f = np.clip(u, 0, 1) * NC; i = np.minimum(NC - 1, f.astype(int)); t = (f - i)[:, None]; c = C[i] * (1 - t) + C[i + 1] * t
    T = C[np.minimum(NC, i + 6)] - C[np.maximum(0, i - 6)]; T /= np.linalg.norm(T, axis=1, keepdims=True); Z = np.array([0, 0, 1.0]) - T * T[:, 2:3]; Z /= np.linalg.norm(Z, axis=1, keepdims=True); S = np.cross(T, Z); return c, T, S, Z
def radius(u):
    """Thin arms, a thick belly, as a baker rolls it; the ends are rounded."""
    x = np.abs(u - .5) * 2; r = R0 * (.84 + .80 * np.exp(-(x / .25) ** 2) + .12 * np.exp(-((x - .62) / .2) ** 2)); e = np.minimum(u, 1 - u) * LEN; return r * np.sqrt(np.clip(1 - (1 - np.clip(e / (R0 * .8), 0, 1)) ** 2, .0004, 1))
# v = 0: outside of the ring, .25: front (z+)? see ring(): angle a = 2 pi v; point = c + S cos a + Z sin a, S points out of the ring
def split(U, V, big=1):
    """The place where the crust burst open while baking: on the belly, at the back. 1 inside, 0 outside, and the soft edge."""
    c = .755 + .012 * np.sin(U * 60) + .010 * (P.fbm(1, U.shape[1], 1, 90, 5) - .5) * 4 if big else .755; env = np.clip(1 - ((U - .5) / .118) ** 2, 0, 1) ** .5
    w = .098 * env * (1 + .25 * (fbm(1, U.shape[1], 1, 60, 8, 3) - .5) * 2); d = np.abs(V - c); return w - d, env

# ---------- the painted crust ----------
def crust():
    h, w = 256, W; v, u = np.meshgrid((np.arange(h) + .5) / h, (np.arange(w) + .5) / w, indexing="ij"); u = u.astype(np.float32); v = v.astype(np.float32)
    big = fbm(h, w, 3, 24, 1, 4); mid = fbm(h, w, 8, 64, 2, 4); fine = fbm(h, w, 48, 384, 3, 3); streak = fbm(h, w, 40, 40, 4, 3)
    x = np.abs(u - .5) * 2; a = v * 2 * math.pi; face = np.abs(np.sin(a))    # 1 = front and back, 0 = inner and outer edge
    t = .47 + .75 * (big - .5) + .45 * (mid - .5) + .18 * (streak - .5) + .13 * face * (1 - .5 * x) - .12 * np.exp(-((u % 1 - .125) / .05) ** 2) + .24 * (x - .46)   # the belly golden, the thin arms baked darker
    c0, c1, c2, c3 = (hexc(q) for q in ("#E2A04A", "#C67526", "#9C4C14", "#6E300C")); t = np.clip(t, 0, 1)[..., None]
    col = np.where(t < .33, mix(c0, c1, t / .33), np.where(t < .70, mix(c1, c2, (t - .33) / .37), mix(c2, c3, (t - .70) / .30)))
    H_ = .5 + .22 * (mid - .5) + .10 * (fine - .5) + .16 * (streak - .5)
    # blisters: small round bubbles of the lye crust, some burst; darker on top, a light ring
    for cy, cx, seed, amt, hi in ((20, 160, 11, .42, .10), (38, 304, 12, .30, .06)):
        f, i, dx, dy = voronoi(h, w, cy, cx, seed, .9); r = np.random.default_rng(seed + 50).random(cy * cx).astype(np.float32); on = (r[i] > 1 - amt) & (vnoise(h, w, 5, 40, seed + 3) > .36); q = .20 + .22 * ((r[i] * 97) % 1); d = np.sqrt(dx * dx + dy * dy) / q; b = np.where(on, np.clip(1 - d, 0, 1) ** .7, 0); ring = np.where(on, np.exp(-((d - 1) / .22) ** 2), 0)
        col = mix(col, hexc("#6B2E0C"), (b * .50)[..., None]); col = mix(col, hexc("#E6A552"), (ring * .38)[..., None]); H_ += hi * 1.6 * b
    f, _, _, _ = voronoi(h, w, 14, 112, 31, .95); crack = np.exp(-(f / .035) ** 2) * sm(.55, .75, vnoise(h, w, 6, 48, 32)); col = mix(col, hexc("#E9B868"), (crack * .34)[..., None]); H_ -= .05 * crack
    # the split: ragged pale crumb with a toasted rim
    s, env = split(u, v); s = s + .016 * (fbm(h, w, 20, 160, 41, 3) - .5) * 2 * (env > 0); ins = sm(-.004, .010, s) * (env > .02); rim = np.exp(-((s + .012) / .020) ** 2) * (env > .02); por = fbm(h, w, 40, 320, 42, 3); f2, i2, dx, dy = voronoi(h, w, 30, 240, 43, .95); pore = np.clip(1 - np.sqrt(dx * dx + dy * dy) / .42, 0, 1) * (np.random.default_rng(44).random(30 * 240)[i2] > .42)
    crumb = mix(hexc("#F6E2B4"), hexc("#E3B46C"), (np.clip(.55 * por + .55 * (1 - sm(.0, .05, s)), 0, 1))[..., None]); crumb = mix(crumb, hexc("#B9803C"), (pore * .55)[..., None]); col = mix(col, hexc("#E0A048"), (rim * .62)[..., None]); col = mix(col, crumb, ins[..., None]); H_ = mix(H_, .52 + .24 * (por - .5) - .20 * pore, ins) + .10 * rim
    # rosy cheeks left and right of the mouth, on the front of the belly
    for cu in (.5 - .055, .5 + .055): d = ((u - cu) * LEN / 4.6) ** 2 + ((v - .225) * 2 * math.pi * 10 / 3.7) ** 2; col = mix(col, hexc("#F26A5C"), (np.exp(-d * 1.2) * .72)[..., None])
    flour = sm(.60, .80, fbm(h, w, 10, 80, 61, 4)) * np.clip(-np.cos(a) * .6, 0, 1); col = mix(col, hexc("#F2DDB0"), (flour * .22)[..., None]); return np.clip(col, 0, 1), np.clip(H_, 0, 1), ins
def tile(kind, n=256):
    a = fbm(n, n, 4, 4, 70, 4); b = fbm(n, n, 32, 32, 71, 3); y, x = np.meshgrid(np.arange(n), np.arange(n), indexing="ij")
    if kind == "felt": m = .90 + .22 * (a - .5) + .16 * (b - .5); return np.repeat(np.clip(m, 0, 1)[..., None], 3, 2), np.clip(.5 + .16 * (b - .5) + .05 * (a - .5), 0, 1)
    if kind == "canvas": q = np.sin(x * math.pi / 4) * np.sin(y * math.pi / 4); m = .90 + .07 * q + .18 * (a - .5) + .10 * (b - .5); return np.repeat(np.clip(m, 0, 1)[..., None], 3, 2), np.clip(.5 + .10 * q + .06 * (b - .5), 0, 1)
    if kind == "dough":
        t = np.clip(.46 + .9 * (a - .5) + .35 * (b - .5), 0, 1)[..., None]; col = np.where(t < .5, mix(hexc("#DB9440"), hexc("#B8641F"), t / .5), mix(hexc("#B8641F"), hexc("#7E390F"), (t - .5) / .5)); f, i, dx, dy = voronoi(n, n, 18, 18, 72, .9); on = np.random.default_rng(73).random(324)[i] > .62; s = np.where(on, np.clip(1 - np.sqrt(dx * dx + dy * dy) / .34, 0, 1), 0); return mix(col, hexc("#6B2E0C"), (s * .45)[..., None]), np.clip(.5 + .3 * (a - .5) + .18 * s + .1 * (b - .5), 0, 1)
    if kind == "eye":   # iris and pupil, seen from the front, filling the square; the corners are the dark edge
        X, Y = (x + .5) / n * 2 - 1, (y + .5) / n * 2 - 1; r = np.sqrt(X * X + Y * Y); an = np.arctan2(Y, X); ray = .5 + .5 * np.sin(an * 46 + 5 * a) * (.5 + b); col = mix(hexc("#3A1D0C"), hexc("#9A5A22"), np.clip(1.25 * sm(.98, .55, r) * (.60 + .55 * ray) * (1 + .5 * Y), 0, 1)[..., None]); col = mix(col, hexc("#120A08"), sm(.60, .55, r)[..., None]); col = mix(col, hexc("#1E0F08"), sm(.88, .99, r)[..., None])
        for hx, hy, hr, k in ((-.32, -.36, .24, 1.0), (.30, .34, .11, .75)): col = mix(col, np.ones(3), (sm(hr, hr * .75, np.sqrt((X - hx) ** 2 + (Y - hy) ** 2)) * k)[..., None])
        return col, np.full((n, n), .5)
    if kind == "mouth":   # inside of the smile: dark, a row of teeth above, the tongue below
        X, Y = (x + .5) / n * 2 - 1, (y + .5) / n; col = np.tile(mix(hexc("#4A130E"), hexc("#260806"), .4), (n, n, 1)); col = mix(col, hexc("#D9605A"), (sm(.62, .70, Y + .18 * X * X))[..., None]); col = mix(col, hexc("#B24842"), (sm(.62, .70, Y + .18 * X * X) * np.exp(-(X / .05) ** 2) * .5)[..., None]); col = mix(col, hexc("#FBF4E6"), (sm(.30, .24, Y - .10 * X * X))[..., None]); return col, np.full((n, n), .5)
    return np.ones((n, n, 3)), np.full((n, n), .5)
CELLS = {"felt": 0, "canvas": 256, "dough": 512, "eye": 768, "mouth": 1024, "plain": 1280}
def textures():
    col = np.ones((H, W, 3)); hgt = np.full((H, W), .5); c, h_, ins = crust(); pad = 8; rows = np.round((np.arange(256) - pad + .5) / (256 - 2 * pad) * 256 - .5).astype(int) % 256; col[:256] = c[rows]; hgt[:256] = h_[rows]
    for k, x in CELLS.items(): a, b = tile(k); col[256:512, x:x + 256] = a; hgt[256:512, x:x + 256] = b
    P.save(os.path.join(OUT, "hero-c.webp"), col, quality=86); P.save(os.path.join(OUT, "hero-h.webp"), np.repeat(hgt[..., None], 3, 2), quality=60); return h_
def cell(k, s, t): return ((CELLS[k] + 6 + 244 * s) / W, (256 + 6 + 244 * t) / H)

# ---------- the mesh ----------
V, N_, UV, COL, MAT, F = [], [], [], [], [], []     # MAT: bone, gloss, soft light through it, ao
def lin(h): return [min(255, round(math.sqrt((c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)) * 255)) for c in hexc(h)]
def add(v, n, uv, faces, bone=0, col="#FFFFFF", gloss=.3, soft=0.0, ao=1.0):
    b = len(V); c = lin(col); m = len(v)
    for i in range(m): V.append(tuple(v[i])); N_.append(tuple(n[i])); UV.append(tuple(uv[i])); COL.append(c); MAT.append([bone, round(gloss * 255), round(soft * 255), round(255 * (ao if np.isscalar(ao) else ao[i]))])
    F.extend(tuple(b + j for j in f) for f in faces)
def grid(nu, nv, fn, wrap_v=False, flip=False):
    """fn(i / nu, j / nv) -> point, uv. Normals from the surface itself."""
    p = np.zeros((nu + 1, nv + 1, 3)); t = np.zeros((nu + 1, nv + 1, 2))
    for i in range(nu + 1):
        for j in range(nv + 1): p[i, j], t[i, j] = fn(i / nu, j / nv)
    du = np.gradient(p, axis=0); dv = np.gradient(p, axis=1)
    if wrap_v: dv[:, 0] = dv[:, -1] = p[:, 1] - p[:, -2]
    n = np.cross(du, dv) * (-1 if flip else 1); l = np.linalg.norm(n, axis=2, keepdims=True); bad = l[..., 0] < 1e-6; n = n / np.maximum(l, 1e-9); f = []
    for i, j in zip(*np.where(bad)): q = [n[a, b] for a in (i - 1, i, i + 1) for b in range(nv + 1) if 0 <= a <= nu and not bad[a, b]]; m = np.mean(q, 0) if q else np.array([0, 0, 1.0]); n[i, j] = m / max(1e-6, np.linalg.norm(m))
    for i in range(nu):
        for j in range(nv):
            a, b, c, d = i * (nv + 1) + j, (i + 1) * (nv + 1) + j, (i + 1) * (nv + 1) + j + 1, i * (nv + 1) + j + 1
            f += [(a, c, b), (a, d, c)] if flip else [(a, b, c), (a, c, d)]
    return p.reshape(-1, 3), n.reshape(-1, 3), t.reshape(-1, 2), [q for q in f if len(set(tuple(np.round(p.reshape(-1, 3)[k], 5)) for k in q)) == 3]
def rope(h_):
    nu, nv = 260, 26; e = np.linspace(0, 1, nu + 1); u = e + .0 ; ends = 5
    u[:ends + 1] = (1 - np.cos(np.linspace(0, math.pi / 2, ends + 1))) * R0 * .8 / LEN; u[-ends - 1:] = 1 - u[:ends + 1][::-1]; u[ends:-ends] = np.linspace(u[ends], u[-ends - 1], nu + 1 - 2 * ends)
    v = np.linspace(0, 1, nv + 1); c, T, S, Z = at(u); r = radius(u); U_, V_ = np.meshgrid(u, v, indexing="ij"); a = V_ * 2 * math.pi
    lump = np.stack([fbm(nu + 1, nv, 3, 24, 90, 3)[:, j % nv] for j in range(nv + 1)], 1) if False else np.stack([fbm(nv, nu + 1, 3, 30, 90, 3)[j % nv] for j in range(nv + 1)], 1)
    tex = np.stack([[h_[int((j % nv + .5) / nv * 256) % 256, min(W - 1, int(x * W))] for x in u] for j in range(nv + 1)], 1)
    env = np.clip(1 - ((U_ - .5) / .118) ** 2, 0, 1) ** .5; d = np.abs(V_ - .755); w = .098 * env; ins = sm(-.012, .012, w - d) * (env > 0); lip = np.exp(-((d - w - .010) / .024) ** 2) * env
    k = 1 + .10 * (lump - .5) * 2 * .7 + .05 * (tex - .5) - .085 * ins + .070 * lip; rr = r[:, None] * k
    P_ = c[:, None, :] + S[:, None, :] * (np.cos(a) * rr)[..., None] + Z[:, None, :] * (np.sin(a) * rr * .96)[..., None]
    n = np.cross(np.gradient(P_, axis=0), np.concatenate([(P_[:, 1:2] - P_[:, -2:-1]), P_[:, 2:] - P_[:, :-2], (P_[:, 1:2] - P_[:, -2:-1])], 1)); s = np.sign((n * (P_ - c[:, None, :])).sum(2, keepdims=True)); s[s == 0] = 1; n = n * s; n /= np.maximum(1e-9, np.linalg.norm(n, axis=2, keepdims=True)); n[0] = -T[0]; n[-1] = T[-1]
    f = []; q = nv + 1
    for i in range(nu):
        for j in range(nv): a0, b0, c0, d0 = i * q + j, (i + 1) * q + j, (i + 1) * q + j + 1, i * q + j + 1; f += [(a0, b0, c0), (a0, c0, d0)]
    pp = P_.reshape(-1, 3); nn = n.reshape(-1, 3); g = f[len(f) // 2]; fl = np.dot(np.cross(pp[g[1]] - pp[g[0]], pp[g[2]] - pp[g[0]]), nn[g[0]]) < 0; f = [t[::-1] for t in f] if fl else f
    uv = np.stack([U_, (8 + V_ * 240) / H], 2).reshape(-1, 2); return pp, nn, uv, f, ins.reshape(-1)
def box(w, h, d, x=0, y=0, z=0, b=.25, bone=0, col="#FFFFFF", gloss=.3, mat="plain", n=3, bend=None):
    """A block with rounded edges."""
    for ax in range(3):
        for sg in (-1, 1):
            def fn(s, t, ax=ax, sg=sg):
                q = [0, 0, 0]; q[ax] = sg; q[(ax + 1) % 3] = 2 * s - 1; q[(ax + 2) % 3] = 2 * t - 1; S = np.array((w, h, d)) / 2; v = np.array(q) * S; inn = np.clip(v, -(S - b), S - b); o = v - inn; l = np.linalg.norm(o); v = inn + o / l * b if l > b else v
                if bend: v = np.array(bend(*v))
                return v + (x, y, z), cell(mat, s, t)
            p, n_, uv, f = grid(n, n, fn, flip=sg < 0); add(p, n_, uv, f, bone, col, gloss)
def ball(r, x, y, z, bone=0, col="#FFFFFF", gloss=.6, mat="plain", nu=10, nv=16, sx=1, sy=1, sz=1, soft=0, t0=0, t1=math.pi, tilt=0):
    def fn(s, t): a = t0 + (t1 - t0) * s; b = -2 * math.pi * t; q = np.array((math.sin(a) * math.sin(b) * sx, math.cos(a) * sy, math.sin(a) * math.cos(b) * sz)) * r; return q + (x, y, z), cell(mat, t, s)
    p, n, uv, f = grid(nu, nv, fn, True, True); add(p, n, uv, f, bone, col, gloss, soft)
def tube(pts, r, bone=0, col="#FFFFFF", gloss=.3, mat="plain", nv=8, soft=0, rep=1):
    pts = np.array(pts, float); n = len(pts); T = np.gradient(pts, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); ref = np.array((0, 1.0, 0)) if abs(T[0][1]) < .9 else np.array((1.0, 0, 0)); A = np.cross(T[0], ref); A /= np.linalg.norm(A); fr = []
    for t in T: A = A - t * A.dot(t); A /= np.linalg.norm(A); fr.append((A, np.cross(t, A)))
    rr = [r] * n if np.isscalar(r) else r
    def fn(s, t): i = round(s * (n - 1)); a = 2 * math.pi * t; d = fr[i][0] * math.cos(a) + fr[i][1] * math.sin(a); return pts[i] + d * rr[i], cell(mat, t, (s * rep) % 1.0001)
    p, nn, uv, f = grid(n - 1, nv, fn, True)
    q = f[len(f) // 2]; o = p[q[0]] - pts[min(n - 1, q[0] // (nv + 1))]
    if nn[q[0]].dot(o) < 0: nn = -nn; f = [t[::-1] for t in f]
    add(p, nn, uv, f, bone, col, gloss, soft)
VIO, VIO2, GOLD, SOLE = "#663C92", "#7C52B0", "#F0B53A", "#F3EDDF"
def cap():
    """Pivot (bone 1): the middle of the head at y = 80. Felt, a stiff board with worn corners, a golden button and a cord; the tassel is bone 2."""
    def skull(s, t): a = -2 * math.pi * t; q = s * 1.25; r = 13.4 - .9 * q if q < 1 else 12.5 * math.cos((q - 1) / .25 * math.pi / 2 * .98) ; y = 11.6 * q if q < 1 else 11.6 + 1.6 * math.sin((q - 1) / .25 * math.pi / 2); w = 1 + .012 * math.sin(3 * a + 1) * (1 - q); return np.array((math.sin(a) * r * w, y, math.cos(a) * r * .92 * w)), cell("felt", (t * 3) % 1.0001, min(1, s))
    p, n, uv, f = grid(10, 30, skull, True); add(p, n, uv, f, 1, VIO, .12)
    def rim(s, t): a = -2 * math.pi * t; b = 2 * math.pi * s; return np.array((math.sin(a) * (13.45 + .55 * math.cos(b)), .7 + 1.0 * math.sin(b), math.cos(a) * (13.45 + .55 * math.cos(b)) * .92)), cell("felt", (t * 3) % 1.0001, s)
    p, n, uv, f = grid(6, 30, rim, True); add(p, n, uv, f, 1, "#4A2F7C", .15)
    e = 22.4; th = .75; yb = 13.6; droop = lambda x, z: -.055 * (max(0, abs(x) + abs(z) - 14) ** 1.35) * .35 + .25 * math.sin(x * .13 + .4)
    def lid(s, t, top):   # a square with rounded corners, its corners at x = +-, z = +-
        a, b = 2 * s - 1, 2 * t - 1; k = 1 - .10 * (a * a * b * b) ** 1.2; X, Z = a * e * k, b * e * k; c = math.sqrt(.5); x, z = (X - Z) * c, (X + Z) * c; ed = max(abs(a), abs(b)); y = yb + droop(x, z) + (th if top else -th) * (1 if ed < .985 else .0); return np.array((x, y, z)), cell("felt", s, t)
    p, n, uv, f = grid(12, 12, lambda s, t: lid(s, t, True), flip=True); add(p, n, uv, f, 1, VIO2, .16)
    p, n, uv, f = grid(12, 12, lambda s, t: lid(s, t, False)); add(p, n, uv, f, 1, "#432A70", .10)
    ball(1.7, 0, yb + th + .2, 0, 1, GOLD, .9, nu=6, nv=12, sy=.62)
    y = lambda x, z: yb + th + droop(x, z) + .32; tube([(x, y(x, z), z) for x, z in ((0, 0), (5, 1.2), (12, 2.0), (20, 1.4), (27, .4), (30.2, 0))] + [(31.2, yb - .5, 0)], .42, 1, GOLD, .5, nv=6)
    # tassel, pivot (31.2, 13 above the pivot of the cap)
    tube([(0, 0, 0), (0, -2, 0), (0, -4.2, 0)], .42, 2, GOLD, .5, nv=6); ball(1.25, 0, -4.9, 0, 2, GOLD, .6, nu=6, nv=10); tube([(0, -5.7, 0), (0, -6.6, 0)], 1.15, 2, "#C98E22", .5, nv=10)
    r = np.random.default_rng(4)
    for i in range(13): a = i * 2.4; q = .95 * math.sqrt((i + .5) / 13); l = 7.4 + r.random() * 1.0; tube([(math.sin(a) * q, -6.2, math.cos(a) * q), (math.sin(a) * q * 1.5, -9.0, math.cos(a) * q * 1.5), (math.sin(a) * q * 1.75, -6.2 - l, math.cos(a) * q * 1.75)], [.42, .44, .30], 2, GOLD if i % 3 else "#D99A28", .4, nv=5)
def face():
    """Eyes (bone 3; pupils 4, 5; lids 6, 7; brows 8, 9; all relative to the middle of their eye) and the mouth (bones 14 and 15, on the belly)."""
    for i, s in ((0, -1), (1, 1)): ball(8.4, 0, 0, 0, 20 + i, "#FBF6EC", .95, nu=12, nv=20)
    for i in (0, 1):
        def ir(s, t): a = s * .74; b = 2 * math.pi * t; q = np.array((math.sin(a) * math.sin(b), math.sin(a) * math.cos(b), math.cos(a))); return q * (8.52 + .25 * math.cos(s * math.pi / 2)), cell("eye", .5 + .49 * s * math.sin(b), .5 - .49 * s * math.cos(b))
        p, n, uv, f = grid(5, 22, ir, True); n = p / np.linalg.norm(p, axis=1, keepdims=True); add(p, n, uv, [t[::-1] for t in f] if np.dot(np.cross(p[f[0][1]] - p[f[0][0]], p[f[0][2]] - p[f[0][0]]), n[f[0][0]]) < 0 else f, 4 + i, "#FFFFFF", 1.0)
        ball(9.05, 0, 0, 0, 6 + i, "#FFFFFF", .55, "dough", nu=9, nv=20, t0=0, t1=math.pi / 2)            # the lid: half a shell, turned back when open
        tube([(-5.8, -.8, 0), (-3, .6, .5), (0, 1.1, .7), (3, .7, .5), (5.6, -.5, 0)], [.7, 1.25, 1.4, 1.2, .55], 8 + i, "#4E2C14", .2, "felt", nv=8, rep=2)
    # the mouth, laid on the belly. Bone 14: shut, a wide soft smile whose corners run out to the sides; bone 15: laughing, for the moments of joy
    def zs(x, y): u = .5 + x / LEN; c, T, S, Z = at(np.array([u])); r = float(radius(np.array([u]))[0]); return float(c[0][2]) + math.sqrt(max(.3, (r * 1.02) ** 2 - (y - float(c[0][1])) ** 2)) * .97
    w, cy, n = 9.4, 11.6, 25; curve_ = lambda q: 3.1 * sm(0, 1, abs(q)) ** 1.05
    line = [(w * q, cy + curve_(q)) for q in np.linspace(-1, 1, n)]
    tube([(x, y, zs(x, y) - .10) for x, y in line], [.24 + .58 * math.sin(math.pi * i / (n - 1)) ** .6 for i in range(n)], 14, "#4A1C0C", .55, "plain", nv=7)
    for sg in (-1, 1): tube([(sg * (w + .5 + .45 * math.sin(math.pi * i / 6)), cy + 1.5 + 3.2 * i / 6, zs(sg * (w + .5), cy + 1.5 + 3.2 * i / 6) - .12) for i in range(7)], [.10 + .32 * math.sin(math.pi * i / 6) for i in range(7)], 14, "#7A3413", .4, "plain", nv=6)      # a small fold beside each corner
    def lips(s, t): x = (2 * s - 1); top = .9 * x * x + 1.5; bot = -5.0 * (1 - abs(x) ** 2.2) + 2.4 * x * x; y = top + (bot - top) * t; X = x * 7.0; return np.array((X, y, zs(X, cy + 1.4 + y) + .28)), cell("mouth", s, t)
    p, n, uv, f = grid(16, 6, lips, flip=True); q = n[len(n) // 2]; p = p + (0, cy + 1.4, 0)
    if q[2] < 0: n = -n; f = [t[::-1] for t in f]
    add(p, n, uv, f, 15, "#FFFFFF", .35)
    for t in (0, 1): tube([tuple(lips(i / 14, t)[0] + (0, cy + 1.4, .05)) for i in range(15)], [.30 + .22 * math.sin(math.pi * i / 14) for i in range(15)], 15, "#7A3413", .5, "plain", nv=6)
def hand(bone, s, fist):
    """A small dough hand; wrist at the origin, fingers along -y, thumb towards s."""
    k = dict(mat="dough", col="#FFFFFF", gloss=.55)
    if fist: ball(4.3, 0, -3.6, 0, bone, nu=9, nv=14, sx=.95, sy=.90, sz=.92, **k); [tube([(x, -2.6 - .2 * abs(x), 3.0), (x, -4.6, 4.3), (x, -6.2, 3.3), (x, -6.6, 1.4)], [1.15, 1.25, 1.25, 1.0], bone, nv=8, **k) for x in (-2.2, 0, 2.2)]; tube([(s * 3.2, -2.2, .6), (s * 4.3, -3.6, 2.2), (s * 2.6, -4.6, 4.4), (s * .6, -4.4, 5.0)], [1.2, 1.35, 1.3, .8], bone, nv=8, **k)
    else:
        ball(3.9, 0, -3.3, 0, bone, nu=9, nv=14, sx=1.0, sy=1.02, sz=.66, **k)
        for x, l, a in ((-2.5, 4.4, -.26), (0, 5.2, 0), (2.5, 4.4, .26)): tube([(x * .8, -4.4, 0), (x + math.sin(a) * l * .5, -5.6 - l * .5 * math.cos(a), .25), (x + math.sin(a) * l * .9, -5.6 - l * .9 * math.cos(a), .1), (x + math.sin(a) * l * 1.05, -5.6 - l * 1.06 * math.cos(a), 0)], [1.35, 1.40, 1.15, .45], bone, nv=9, **k)
        tube([(s * 2.0, -2.0, .3), (s * 4.4, -2.9, .8), (s * 6.0, -4.6, 1.0), (s * 6.5, -5.5, 1.0)], [1.45, 1.40, 1.15, .4], bone, nv=9, **k)
    tube([(0, 1.2, 0), (0, -.4, 0), (0, -1.6, 0)], [2.5, 2.75, 2.5], bone, nv=12, mat="canvas", col="#F3EDDF", gloss=.1)      # a white cuff
def shoe(bone, s):
    """A canvas shoe; the ankle at the origin, the ground at y = -7, the toe towards +z."""
    Lz, zb = 17.5, -5.6; half = lambda t: 4.0 + 1.0 * math.sin(min(1, t * 1.25) * math.pi * .5) - 2.6 * max(0, (t - .80) / .20) ** 2.2 - 1.5 * max(0, (.10 - t) / .10) ** 2
    shut = lambda t: math.sqrt(max(0, 1 - (1 - min(1, t / .10, (1 - t) / .10)) ** 2))     # rounds and closes the heel and the tip
    def body(q, v):   # q: heel .. toe, v: around, from the left bottom over the top to the right bottom
        t = q; z = zb + Lz * t; w = half(t) * shut(t); top = -7 + 2.2 + (8.4 - 3.4 * sm(.18, .55, t) - 1.9 * sm(.55, .95, t)) * max(.02, math.sqrt(max(0, 1 - max(0, (t - .72) / .28) ** 2.4))) * (1 - .32 * max(0, (.08 - t) / .08) ** 2); a = math.pi * v; x = -math.cos(a) * w * (abs(math.sin(a)) ** .12 if v not in (0, 1) else 1); y = -7 + 2.0 + (top + 7 - 2.0) * abs(math.sin(a)) ** .72; hollow = 1.0 * max(0, 1 - abs(t - .24) / .13) * max(0, math.sin(a)) ** 6; return np.array((x + s * .7 * math.sin(math.pi * t), y - hollow, z)), cell("canvas", q, v)
    p, n, uv, f = grid(18, 14, lambda a, b: body(a, b)); m = p[f[100][0]]; add(p, n, uv, f, bone, VIO2, .16) if n[(19 // 2) * 15 + 7][1] > 0 else add(p, -n, uv, [t[::-1] for t in f], bone, VIO2, .16)
    def sole(q, v):
        t = q; z = zb - .35 + (Lz + .75) * t; w = (half(t) + .42) * shut(t); a = 2 * math.pi * v; cx, cy = math.cos(a), math.sin(a); return np.array((cx / max(abs(cx), abs(cy), .72) * .9 * w + s * .7 * math.sin(math.pi * t), -7 + 1.25 + cy / max(abs(cx), abs(cy), .72) * 1.25 + .7 * max(0, (t - .8) / .2) ** 2, z)), cell("plain", q, v)
    p, n, uv, f = grid(20, 12, sole, True); k = 10 * 13 + 0; 
    if n[k][0] < 0: n = -n; f = [t[::-1] for t in f]
    add(p, n, uv, f, bone, SOLE, .35)
    tc = [body(.80 + .2 * i / 5, .5)[0] for i in range(6)]
    def toe(a, b): q = .775 + .225 * a; v = .06 + .88 * b; p = body(q, v)[0]; c = np.array((s * .7 * math.sin(math.pi * q), -4.6, p[2])); return c + (p - c) * 1.055 + (0, 0, .28 * a), cell("plain", a, b)
    p, n, uv, f = grid(6, 12, toe); up = n[3 * 13 + 6][1] > 0; add(p, n if up else -n, uv, f if up else [t[::-1] for t in f], bone, SOLE, .4)
    tube([body(.955, .30 + .4 * i / 6)[0] * 1 + (0, .15, .3) for i in range(7)], .30, bone, "#D8573E", .4, nv=5)
    for i in range(4):   # laces
        q = .40 + i * .095; a, b, c = body(q, .34)[0], body(q + .012, .5)[0], body(q, .66)[0]; tube([a + (0, .25, 0), lerp3(a, b, .5) + (0, .62, 0), b + (0, .55, 0), lerp3(b, c, .5) + (0, .62, 0), c + (0, .25, 0)], .36, bone, SOLE, .2, nv=6)
    b = body(.34, .5)[0]; [tube([b + (0, .5, .5), b + (sg * 1.6, 1.7, .2), b + (sg * 3.1, 1.2, .4), b + (sg * 2.3, .3, .9), b + (sg * .3, .45, .7)], .30, bone, SOLE, .2, nv=5) for sg in (-1, 1)]
    def coll(a, b): t = 2 * math.pi * b; r = .62; q = 2 * math.pi * a; R = 3.55 + r * math.cos(q); return np.array((math.sin(t) * R + s * .4, 1.0 + r * math.sin(q) + .7 * -math.cos(t), math.cos(t) * R * 1.10 - .9)), cell("canvas", (b * 3) % 1.0001, a)
    p, n, uv, f = grid(7, 18, coll, True); o = n[0].dot(p[0] - np.array((s * .4, 1, -.9))) > 0; add(p, n if o else -n, uv, f if o else [t[::-1] for t in f], bone, "#4E3380", .15)
def lerp3(a, b, t): return np.array(a) * (1 - t) + np.array(b) * t
def limbs():
    """Arms (bones 16, 17) and legs (18, 19): only (t along, angle) is stored; the game bends them in the vertex shader."""
    for b in (16, 17, 18, 19):
        n, m = 12, 10; v = [(i / n, j / m, 0) for i in range(n + 1) for j in range(m + 1)]; f = []
        for i in range(n):
            for j in range(m): a0, b0, c0, d0 = i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1; f += [(a0, c0, b0), (a0, d0, c0)]
        add([(x * 30, y * 30, 0) for x, y, _ in v], [(0, 0, 1)] * len(v), [cell("dough", y * .5, x * 1.0) for x, y, _ in v], f, b, "#B57A4C", .5, .1)
def salt(pp, nn, uv, ins):
    r = np.random.default_rng(12); g = 0; used = []
    for _ in range(6000):
        i = r.integers(len(pp)); u, v = uv[i][0], (uv[i][1] * H - 8) / 240; w = .30 + .70 * math.exp(-((u - .5) / .11) ** 2) + .55 * math.exp(-((abs(u - .5) - .29) / .07) ** 2)
        if u < .02 or u > .98 or r.random() > w or ins[i] > .1: continue
        fr = math.sin(2 * math.pi * v)
        if abs(fr) < .30 and r.random() < .6 or (fr > .55 and abs(u - .5) < .085): continue     # not on the edges, and not on the mouth
        if any(np.linalg.norm(pp[i] - q) < 2.1 for q in used): continue
        used.append(pp[i]); s = .42 + r.random() * .50; n = nn[i]; A = np.cross(n, (.3, .5, .81)); A /= np.linalg.norm(A); B = np.cross(n, A); an = r.random() * 6.3; A, B = A * math.cos(an) + B * math.sin(an), B * math.cos(an) - A * math.sin(an); sx, sy, sz = s * (1 + r.random() * .6), s, s * (.7 + r.random() * .5); vs, fs = [], []
        base = pp[i] + n * sz * .45; tl = (r.random(2) - .5) * .5
        for dx, dy, dz in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)): k = .72 if dz > 0 else 1; j1, j2, j3 = r.random(3) * .5 - .25; vs.append(base + A * dx * sx * (k + j1) + B * dy * sy * (k + j2) + n * (dz * sz * (1 + j3) + tl[0] * dx * sz * .5 + tl[1] * dy * sz * .5))
        for q in ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            p = [vs[j] for j in q]; fn = np.cross(p[1] - p[0], p[2] - p[0]); fn /= np.linalg.norm(fn); q2 = [(0, 1, 2), (0, 2, 3)]
            if fn.dot(np.mean(p, 0) - base) < 0: fn = -fn; q2 = [(0, 2, 1), (0, 3, 2)]
            add(p, [fn] * 4, [cell("plain", .3 + .2 * j, .5) for j in range(4)], q2, 0, "#FFFDF6", 1.0, .5, .95)
        g += 1
        if g >= 150: break
    print("salt", g)
def main():
    h_ = textures(); pp, nn, uv, f, ins = rope(h_); T = BVHTree.FromPolygons([tuple(p) for p in pp], f); d = np.random.default_rng(1).normal(size=(40, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); ao = []
    for p, n in zip(pp, nn): o = Vector(p + n * .25); ao.append(1 - .92 * sum((lambda h: 0 if h[0] is None else 1 - h[3] / 16)(T.ray_cast(o, Vector(q if q.dot(n) > 0 else -q), 16)) * abs(q.dot(n)) for q in d) / sum(abs(q.dot(n)) for q in d))
    add(pp, nn, uv, f, 0, "#FFFFFF", .85, .15, np.clip(ao, .15, 1)); m = [MAT[i] for i in range(len(pp))]
    for i in range(len(pp)):
        if ins[i] > .5: MAT[i][1] = 20
    k = [len(F)]; salt(pp, nn, uv, ins); k.append(len(F)); cap(); k.append(len(F)); face(); k.append(len(F))
    for i, s in ((0, -1), (1, 1)): hand(10 + i, s, False); hand(22 + i, s, True); shoe(12 + i, s)
    k.append(len(F)); limbs(); k.append(len(F)); print("triangles:", len(F), "points:", len(V), "parts:", k)
    Vv, Nn, Uv, Cc, Mm, Ff = np.array(V), np.array(N_), np.array(UV), np.array(COL), np.array(MAT), np.array(F); q = 32000 / np.abs(Vv).max(); import build as T_
    b = b"".join(T_.planes16(np.round(Vv[:, c] * q).astype(int)) for c in range(3)); l = np.abs(Nn).sum(1, keepdims=True); o = Nn / np.maximum(l, 1e-6); ox, oy, oz = o.T; fx = np.where(oz < 0, (1 - np.abs(oy)) * np.where(ox >= 0, 1, -1), ox); fy = np.where(oz < 0, (1 - np.abs(ox)) * np.where(oy >= 0, 1, -1), oy)
    b += np.round(fx * 127).astype(np.int8).tobytes() + np.round(fy * 127).astype(np.int8).tobytes() + b"".join(T_.planes16(np.round(Uv[:, c] * 32767).astype(int)) for c in range(2)) + b"".join(np.asarray(x, np.uint8).tobytes() for x in (*Cc.T, *Mm.T)) + T_.planes16(Ff.ravel())
    z = gzip.compress(b, 9, mtime=0); open(os.path.join(OUT, "hero.bin"), "wb").write(z); json.dump(dict(v=len(V), i=len(F) * 3, q=round(float(q), 4), len=round(LEN, 2)), open(os.path.join(OUT, "hero.json"), "w")); print("hero.bin", len(z) // 1024, "KB")
try: main()
except Exception:
    import traceback; traceback.print_exc(); sys.exit(1)
