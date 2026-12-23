# Town animals, part 3: painting. Every texel knows its place on the animal, so fur, feathers, contact shade and markings
# are computed in 3D (no seams, no bakes) and the normal map comes from the exact field plus a painted height.
import math
import numpy as np
from kit import F, ss, unit, mix

_perm = np.random.default_rng(5).permutation(4096).astype(np.int64); _val = np.random.default_rng(9).random(4096).astype(F)
def noise3(P, freq=1.0, seed=0):
    """Smooth 3D noise 0..1 (value noise); freq: one number or (x, y, z), in 1/m."""
    q = P * np.asarray(freq, F) + seed * 7.13; i = np.floor(q).astype(np.int64); f = (q - i).astype(F); f = f * f * (3 - 2 * f)
    def h(dx, dy, dz): return _val[(_perm[(_perm[(i[:, 0] + dx) & 4095] + i[:, 1] + dy) & 4095] + i[:, 2] + dz) & 4095]
    a = mix(mix(h(0, 0, 0), h(1, 0, 0), f[:, 0]), mix(h(0, 1, 0), h(1, 1, 0), f[:, 0]), f[:, 1])
    b = mix(mix(h(0, 0, 1), h(1, 0, 1), f[:, 0]), mix(h(0, 1, 1), h(1, 1, 1), f[:, 0]), f[:, 1]); return mix(a, b, f[:, 2])
def fbm3(P, freq, seed=0, oct=3, gain=0.5):
    s = 0; a = 1; t = 0
    for o in range(oct): s = s + a * noise3(P, np.asarray(freq, F) * 2 ** o, seed + o * 3); t += a; a *= gain
    return s / t
def cells3(P, freq, seed=0):
    """Distance to the nearest jittered cell point (0 centre .. ~1 edge) and a random number per cell."""
    q = P * np.asarray(freq, F) + seed * 3.7; i = np.floor(q).astype(np.int64); best = np.full(len(P), 9.0, F); rid = np.zeros(len(P), F)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                h = _perm[(_perm[(_perm[(i[:, 0] + dx) & 4095] + i[:, 1] + dy) & 4095] + i[:, 2] + dz) & 4095]
                c = np.stack([_val[h], _val[(h + 97) & 4095], _val[(h + 211) & 4095]], 1) * 0.8 + 0.1 + i + np.array([dx, dy, dz]); d = ((q - c) ** 2).sum(1); m = d < best; best[m] = d[m]; rid[m] = _val[(h[m] + 31) & 4095]
    return np.sqrt(best), rid
def tangent(v, n):
    t = v - n * (v * n).sum(1, keepdims=True); l = np.linalg.norm(t, axis=1, keepdims=True); return t / np.maximum(l, 1e-6)
_a = np.linalg.qr(np.random.default_rng(12).normal(size=(3, 3)))[0].astype(F) # the grid of the noise is turned: along an axis it would show as a weave
def strands(P, flow, width, length, seed=0, k=None):
    """Fur strands: fine noise smeared along the fur direction, 0..1. width/length may vary per point."""
    w = np.broadcast_to(np.asarray(width, F), (len(P),)); L = np.broadcast_to(np.asarray(length, F), (len(P),)); s = np.zeros(len(P), F)
    fr = 1 / np.median(w); L = L * (.65 + .7 * noise3(P, fr * .22, seed + 11)); side = tangent(np.stack([noise3(P, fr * .13, seed + 20 + i) for i in range(3)], 1) - .5, flow); flow = flow + side * .16 # no two locks run quite the same way
    if k is None: k = int(np.clip(math.ceil(float(np.percentile(L / w, 80)) * .55), 3, 10)) # steps shorter than a strand is wide: otherwise it falls into beads, which look woven
    for j in range(-k, k + 1): s += noise3((P + flow * (L * j / (2 * k))[:, None]) @ _a, fr, seed)
    s /= 2 * k + 1; m, d = s.mean(), s.std(); return np.clip(0.5 + (s - m) / (d * 4.5), 0, 1)

def scatter(P, spacing, seed=0):
    """Picks well spread points (indices); spacing per point."""
    r = np.random.default_rng(seed); n = len(P); c = r.permutation(n)[:min(n, 40000)]; h = float(spacing.min()); grid = {}; out = []; big = int(math.ceil(float(spacing.max()) / h))
    Q = P[c]; K = np.floor(Q / h).astype(int); S = spacing[c]
    for i in range(len(c)):
        k = K[i]; s2 = S[i] ** 2; ok = True; b = min(big, int(math.ceil(S[i] / h)))
        for x in range(k[0] - b, k[0] + b + 1):
            for y in range(k[1] - b, k[1] + b + 1):
                for z in range(k[2] - b, k[2] + b + 1):
                    g = grid.get((x, y, z))
                    if g is not None and ((Q[g] - Q[i]) ** 2).sum() < s2: ok = False; break
                if not ok: break
            if not ok: break
        if ok: grid[tuple(k)] = i; out.append(c[i])
    return np.array(out)
def shingles(P, N, roots, rn, rd, rl, rw, shape="feather", seed=0):
    """Overlapping feathers or tufts: each has a root, a direction, a length and a width; those in front lie on top.
    → a (0 root .. 1 tip), b (-1..1 across), the number of the tuft, inside or not."""
    A = np.zeros(len(P), F); B = np.zeros(len(P), F); I = np.full(len(P), -1, np.int64); rs = np.cross(rn, rd); r = np.random.default_rng(seed); wob = r.random(len(roots)).astype(F)
    size = float(np.max(rl)); key = np.floor(P / (size * 0.8)).astype(np.int64); key = key[:, 0] * 73856093 ^ key[:, 1] * 19349663 ^ key[:, 2] * 83492791; order = np.argsort(key, kind="stable"); ks = key[order]
    cuts = np.concatenate([[0], np.nonzero(np.diff(ks))[0] + 1, [len(P)]])
    for s, e in zip(cuts[:-1], cuts[1:]):
        for s2 in range(s, e, 6000):
            ix = order[s2:min(e, s2 + 6000)]; p = P[ix]; lo, hi = p.min(0) - size, p.max(0) + size; c = np.nonzero(((roots > lo) & (roots < hi)).all(1))[0]
            if not len(c): continue
            d = p[:, None] - roots[c][None]; a = (d * rd[c]).sum(2) / rl[c]; b = (d * rs[c]).sum(2) / rw[c]; h = np.abs((d * rn[c]).sum(2)); a = a + 0.06 * (wob[c] - 0.5)
            if shape == "feather": lim = np.sqrt(np.clip(1 - np.clip((a - 0.45) / 0.55, 0, 1) ** 2.2, 0, 1)) * np.clip(0.45 + a * 1.6, 0, 1)
            else: b = b + 0.35 * np.sin(a * 3.2 + wob[c] * 6.28) * a; lim = np.clip(1 - a, 0, 1) ** 0.62 * np.clip(0.5 + a * 2.2, 0, 1)
            ok = (a > 0) & (a < 1) & (np.abs(b) < lim) & (h < rl[c] * 0.45) & ((N[ix][:, None] * rn[c][None]).sum(2) > 0.1); sc = np.where(ok, a, -1); j = sc.argmax(1); g = np.arange(len(ix)); m = ok[g, j]
            A[ix[m]] = a[g, j][m]; B[ix[m]] = (b / np.maximum(lim, 1e-3))[g, j][m]; I[ix[m]] = c[j][m]
    return A, B, I

def raster(U, T, W, H):
    """Which triangle covers each texel (picture row 0 = bottom), with the corner weights."""
    tid = np.full((H, W), -1, np.int32); bar = np.zeros((H, W, 3), F); edge = np.full((H, W), -9.0, F)
    for i, t in enumerate(U):
        lo = np.maximum(np.floor(t.min(0) - 1.0).astype(int), 0); hi = np.minimum(np.ceil(t.max(0) + 1.0).astype(int), [W, H])
        if hi[0] <= lo[0] or hi[1] <= lo[1]: continue
        x = np.arange(lo[0], hi[0]) + 0.5; y = (np.arange(lo[1], hi[1]) + 0.5)[:, None]; (x0, y0), (x1, y1), (x2, y2) = t; det = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(det) < 1e-9: continue
        b1 = ((x - x0) * (y2 - y0) - (x2 - x0) * (y - y0)) / det; b2 = ((x1 - x0) * (y - y0) - (x - x0) * (y1 - y0)) / det; b0 = 1 - b1 - b2
        s = math.sqrt(abs(det)); e = np.minimum(np.minimum(b0, b1), b2) * s; sl = (slice(lo[1], hi[1]), slice(lo[0], hi[0])); m = (e > -0.8) & (e > edge[sl]) & (edge[sl] < 0)
        tid[sl][m] = i; edge[sl][m] = e[m]; bb = np.stack(np.broadcast_arrays(b0, b1, b2), -1); bb = np.clip(bb, 0, 1); bb /= bb.sum(-1, keepdims=True); bar[sl][m] = bb[m]
    return tid, bar
def dilate(img, mask, n=12):
    """Spreads the colours past the island edges, so that small mip levels don't pick up the background."""
    img = img.copy(); m = mask.copy()
    for _ in range(n):
        acc = np.zeros_like(img); c = np.zeros(m.shape, F)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            mm = np.roll(m, (dy, dx), (0, 1)); acc += np.roll(img, (dy, dx), (0, 1)) * (mm[..., None] if img.ndim == 3 else mm); c += mm
        new = ~m & (c > 0); img[new] = acc[new] / (c[new][:, None] if img.ndim == 3 else c[new]); m |= new
    return fill(img, m)
def fill(img, m):
    """Fills what is still empty smoothly from what is there (coarser and coarser copies), so that no triangle or small copy meets a foreign colour."""
    if m.all(): return img
    if min(m.shape) < 3 or not m.any(): out = img.copy(); out[~m] = img[m].mean(0) if m.any() else 0; return out
    h, w = m.shape; H, W = (h + 1) // 2, (w + 1) // 2; a = np.zeros((H, W) + img.shape[2:], F); c = np.zeros((H, W), F)
    for y in (0, 1):
        for x in (0, 1): q = img[y::2, x::2]; k = m[y::2, x::2]; a[:q.shape[0], :q.shape[1]] += q * (k[..., None] if img.ndim == 3 else k); c[:q.shape[0], :q.shape[1]] += k
    g = c > 0; a[g] /= c[g][:, None] if img.ndim == 3 else c[g]; a = fill(a, g); big = np.repeat(np.repeat(a, 2, 0), 2, 1)[:h, :w]; out = img.copy(); out[~m] = big[~m]; return out
def slopes(h, isl, ppm):
    """Height in metres → slope along u and v, never across island edges."""
    out = []
    for ax in (1, 0):
        a, b = np.roll(h, 1, ax), np.roll(h, -1, ax); ia, ib = np.roll(isl, 1, ax) == isl, np.roll(isl, -1, ax) == isl
        out.append(np.where(ia & ib, (b - a) / 2, np.where(ib, b - h, np.where(ia, h - a, 0))) * ppm)
    return out
