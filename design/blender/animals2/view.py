# Town animals: a small software picture of the finished animal (numpy only), close to the game's shader, to judge shape and
# paint without opening a browser.
import math, os
import numpy as np
from kit import F, unit, ss
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
def lin(h):
    if isinstance(h, str): h = h.lstrip("#"); h = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    h = np.asarray(h, dtype=np.float64); return np.where(h <= 0.04045, h / 12.92, ((h + 0.055) / 1.055) ** 2.4)
def samp(img, uv):
    H, W = img.shape[:2]; x = np.clip(uv[:, 0] - 0.5, 0, W - 1.001); y = np.clip(uv[:, 1] - 0.5, 0, H - 1.001); i, j = x.astype(int), y.astype(int); f, g = (x - i), (y - j)
    if img.ndim == 3: f, g = f[:, None], g[:, None]
    return (img[j, i] * (1 - f) + img[j, i + 1] * f) * (1 - g) + (img[j + 1, i] * (1 - f) + img[j + 1, i + 1] * f) * g
def coat(sh, m, co, fe, pal):
    """The same mixing as the shader in animal.js: sh shade, m (pattern, feature), co the four coat fields, fe feature number."""
    C = [lin(c) for c in pal["c"]]; f = np.array([lin(c) for c in pal["f"]]); j = (sh - 0.5) * pal.get("rag", 0.35); s = pal.get("soft", 0.06)
    k1 = ss(0.5 - s, 0.5 + s, co[:, 0] + j)[:, None]; k2 = ss(0.5 - s, 0.5 + s, co[:, 1] + j)[:, None]
    c = C[0] * (1 - k1) + C[1] * k1; c = c * (1 - k2) + C[2] * k2; k3 = co[:, 2:3]; c = c * (1 - k3) + C[3] * k3; k4 = (m[:, 0] * co[:, 3])[:, None]; c = c * (1 - k4) + C[4] * k4
    b = f[np.clip(fe, 0, len(f) - 1)]; g = m[:, 1:2]; e = m[:, :1] * g; return (c * (1 - g) + b * g) * (sh * 1.6)[:, None] * (1 - e) + e
def render(mesh, tex, pal, size=(560, 460), yaw=90, pitch=8, at=None, span=None, bg=(0.80, 0.86, 0.78), flat=False, layers=(0, 0)):
    """mesh: P, N, U (pixels), T, the place of the coat in the picture (pixels), feat; tex: n, s, m. yaw 90 = its left side, 0 = from the front."""
    P, N, U, T, CO, FE = mesh; w, h = size; ya, pi_ = math.radians(yaw), math.radians(pitch)
    f = np.array([math.sin(ya) * math.cos(pi_), math.sin(pi_), math.cos(ya) * math.cos(pi_)]); r = unit(np.cross([0, 1, 0], f)); u = np.cross(f, r); M = np.stack([r, u, f], 1); Q = P @ M
    lo, hi = Q[:, :2].min(0), Q[:, :2].max(0); c = (lo + hi) / 2 if at is None else (np.asarray(at) @ M)[:2]; sp = span or max((hi - lo)[0] / w, (hi - lo)[1] / h) * w * 1.08; k = w / sp
    S = np.stack([(Q[:, 0] - c[0]) * k + w / 2, (Q[:, 1] - c[1]) * k + h / 2], 1); z = np.full((h, w), -1e9); tid = np.full((h, w), -1); bar = np.zeros((h, w, 3)); fn = np.cross(Q[T[:, 1]] - Q[T[:, 0]], Q[T[:, 2]] - Q[T[:, 0]])[:, 2]
    for i in np.nonzero(fn > 0)[0]:
        t = S[T[i]]; zz = Q[T[i], 2]; a = np.maximum(np.floor(t.min(0)).astype(int), 0); b = np.minimum(np.ceil(t.max(0)).astype(int) + 1, [w, h])
        if (b <= a).any(): continue
        x = np.arange(a[0], b[0]) + 0.5; y = (np.arange(a[1], b[1]) + 0.5)[:, None]; det = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1])
        if abs(det) < 1e-9: continue
        b1 = ((x - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (y - t[0, 1])) / det; b2 = ((t[1, 0] - t[0, 0]) * (y - t[0, 1]) - (x - t[0, 0]) * (t[1, 1] - t[0, 1])) / det; b0 = 1 - b1 - b2
        sl = (slice(a[1], b[1]), slice(a[0], b[0])); d = b0 * zz[0] + b1 * zz[1] + b2 * zz[2]; m = (b0 >= -1e-4) & (b1 >= -1e-4) & (b2 >= -1e-4) & (d > z[sl])
        if m.any() and U[T[i]][:, 1].max() < 96 and U[T[i]][:, 0].min() > 95:
            ub = b0[..., None] * U[T[i][0]] + b1[..., None] * U[T[i][1]] + b2[..., None] * U[T[i][2]]; ok = np.zeros_like(m); ok[m] = samp(tex["m"][..., 2], ub[m]) > 0.5; m = ok
        z[sl][m] = d[m]; tid[sl][m] = i; bar[sl][m] = np.stack(np.broadcast_arrays(b0, b1, b2), -1)[m]
    img = np.ones((h, w, 3)) * np.array(bg) * np.linspace(0.92, 1.05, h)[:, None, None]; ys, xs = np.nonzero(tid >= 0); ti = tid[ys, xs]; B = bar[ys, xs]; V = T[ti]; I = lambda A: (A[V] * B[..., None]).sum(1)
    n = I(N); n /= np.linalg.norm(n, axis=1, keepdims=True); uv = I(U); sh = samp(tex["s"], uv); mm = samp(tex["m"], uv)
    if not flat:
        e1, e2 = P[V[:, 1]] - P[V[:, 0]], P[V[:, 2]] - P[V[:, 0]]; d1, d2 = U[V[:, 1]] - U[V[:, 0]], U[V[:, 2]] - U[V[:, 0]]; det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; g = np.sign(det)[:, None]
        t = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) * g; b = (e2 * d1[:, :1] - e1 * d2[:, :1]) * g; t -= n * (t * n).sum(1, keepdims=True); b -= n * (b * n).sum(1, keepdims=True)
        t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); b /= np.maximum(np.linalg.norm(b, axis=1, keepdims=True), 1e-9); q = samp(tex["n"], uv) * 2 - 1; n = t * q[:, :1] + b * q[:, 1:2] + n * q[:, 2:3]; n /= np.linalg.norm(n, axis=1, keepdims=True)
    cq = I(CO) / 4; cf = np.where((I(P)[:, :1] < 0), samp(tex["c"][layers[1]], cq), samp(tex["c"][layers[0]], cq)); a = coat(sh, mm, cf, FE[V[:, 0]], pal) if pal else np.ones((len(n), 3)) * 0.55 * (sh * 1.6)[:, None]
    L = unit([0.5 * r[i] + 0.9 * (i == 1) + 0.45 * f[i] for i in range(3)]); d = np.clip(n @ L, 0, 1); H = unit(L + f); sp_ = np.clip(n @ H, 0, 1) ** 30 * 0.05 + (np.clip(n @ H, 0, 1) ** 250) * mm[:, 1] * 0.8; rim = (1 - np.clip(n @ f, 0, 1)) ** 3
    col = a * (d[:, None] * np.array([2.5, 2.35, 2.1]) * 0.8 + (0.5 + 0.5 * n[:, 1:2]) * np.array([0.55, 0.62, 0.72]) + 0.22) * (1 + 0.5 * rim[:, None]) + sp_[:, None]; col = col / (1 + col * 0.18)
    img[ys, xs] = srgb(col); return img[::-1]
def save(path, img):
    import bpy
    h, w = img.shape[:2]; px = np.ones((h, w, 4), F); px[..., :3] = np.clip(img if img.ndim == 3 else img[..., None], 0, 1); im = bpy.data.images.new("t", w, h); im.colorspace_settings.name = "sRGB"
    im.pixels.foreach_set(px[::-1].ravel()); im.filepath_raw = path; im.file_format = "PNG"; im.save(); bpy.data.images.remove(im); print("picture", path)
