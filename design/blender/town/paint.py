"""Small numpy painting helpers shared by the texture scripts (all noise is periodic, so strips and tiles wrap)."""
import bpy, numpy as np, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "js", "town", "assets")
WORK = os.path.join(HERE, "work"); os.makedirs(WORK, exist_ok=True)

def sm(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * t

def vnoise(h, w, cy, cx, seed):
    """Periodic value noise, cx cells across and cy down, 0..1."""
    g = np.random.default_rng(seed).random((cy, cx)).astype(np.float32)
    y = np.arange(h, dtype=np.float32) / h * cy; x = np.arange(w, dtype=np.float32) / w * cx
    yi = y.astype(int); xi = x.astype(int); fy = y - yi; fx = x - xi
    fy = (fy * fy * (3 - 2 * fy))[:, None]; fx = (fx * fx * (3 - 2 * fx))[None, :]
    y1 = (yi + 1) % cy; x1 = (xi + 1) % cx
    a = g[np.ix_(yi, xi)]; b = g[np.ix_(yi, x1)]; c = g[np.ix_(y1, xi)]; d = g[np.ix_(y1, x1)]
    return mix(mix(a, b, fx), mix(c, d, fx), fy)

def fbm(h, w, cy, cx, seed, octaves=4, gain=0.5):
    s = np.zeros((h, w), np.float32); amp = 1; tot = 0
    for o in range(octaves):
        if cy > h or cx > w: break
        s += amp * vnoise(h, w, max(1, cy), max(1, cx), seed + o * 17); tot += amp; amp *= gain; cy *= 2; cx *= 2
    return s / tot

def voronoi(h, w, cy, cx, seed, jitter=0.8, aspect=1.0):
    """Periodic jittered cells: (edge distance F2-F1, cell id, dx, dy) in cell units."""
    r = np.random.default_rng(seed); jx = ((r.random((cy, cx)) - 0.5) * jitter).astype(np.float32); jy = ((r.random((cy, cx)) - 0.5) * jitter).astype(np.float32)
    y, x = np.meshgrid(np.arange(h, dtype=np.float32) / h * cy, np.arange(w, dtype=np.float32) / w * cx, indexing="ij")
    yi = np.floor(y).astype(np.int32); xi = np.floor(x).astype(np.int32)
    z = lambda v=0: np.full((h, w), v, np.float32); f1, f2, bx, by = z(9), z(9), z(), z(); ident = np.zeros((h, w), np.int32)
    for oy in (-1, 0, 1):
        for ox in (-1, 0, 1):
            cyi = yi + oy; cxi = xi + ox; a = cyi % cy; b = cxi % cx
            dx = x - (cxi + 0.5 + jx[a, b]); dy = (y - (cyi + 0.5 + jy[a, b])) * aspect
            d = np.sqrt(dx * dx + dy * dy); closer = d < f1
            f2 = np.where(closer, f1, np.minimum(f2, d)); ident = np.where(closer, a * cx + b, ident)
            bx = np.where(closer, dx, bx); by = np.where(closer, dy, by); f1 = np.where(closer, d, f1)
    return f2 - f1, ident, bx, by

def blur(a, r, wrap_y=False):
    """Box-ish blur (3 passes), wrapping across x and optionally y."""
    r = int(r)
    if r < 1: return a
    for _ in range(3):
        for ax in (0, 1):
            wrap = ax == 1 or wrap_y
            p = np.concatenate([np.take(a, range(-r - 1, 0), ax), a, np.take(a, range(0, r), ax)], ax) if wrap else \
                np.concatenate([np.repeat(np.take(a, [0], ax), r + 1, ax), a, np.repeat(np.take(a, [-1], ax), r, ax)], ax)
            c = np.cumsum(p, ax); n = a.shape[ax]
            a = (np.take(c, range(2 * r + 1, 2 * r + 1 + n), ax) - np.take(c, range(0, n), ax)) / (2 * r + 1)
    return a

def normal_from_height(hgt, strength, wrap_y=False):
    gx = (np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1)) * 0.5
    if wrap_y: gy = (np.roll(hgt, -1, 0) - np.roll(hgt, 1, 0)) * 0.5
    else:
        gy = np.zeros_like(hgt); gy[1:-1] = (hgt[2:] - hgt[:-2]) * 0.5
    nx = -gx * strength; ny = gy * strength; nz = np.ones_like(hgt)  # y down in the picture, up in tangent space
    l = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.stack([nx / l * .5 + .5, ny / l * .5 + .5, nz / l * .5 + .5], -1)

def down2(a):
    return (a[0::2, 0::2] + a[1::2, 0::2] + a[0::2, 1::2] + a[1::2, 1::2]) / 4

def hexc(h): h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])

def save(path, rgb, alpha=None, quality=82):
    """rgb rows top to bottom, values 0..1 as they should look on screen."""
    h, w = rgb.shape[:2]
    px = np.ones((h, w, 4), np.float32); px[..., :3] = np.clip(rgb, 0, 1)
    if alpha is not None: px[..., 3] = np.clip(alpha, 0, 1)
    img = bpy.data.images.new("t", w, h, alpha=alpha is not None); img.alpha_mode = "CHANNEL_PACKED"
    img.colorspace_settings.name = "Non-Color" if False else "sRGB"
    img.pixels.foreach_set(px[::-1].ravel())
    ext = os.path.splitext(path)[1].lower()
    img.filepath_raw = path; img.file_format = {".webp": "WEBP", ".png": "PNG", ".jpg": "JPEG"}[ext]
    img.save(filepath=path, quality=quality) if ext != ".png" else img.save()
    bpy.data.images.remove(img)
    print("saved", os.path.basename(path), w, h, os.path.getsize(path) // 1024, "KB")

def load(path):
    img = bpy.data.images.load(path); w, h = img.size
    img.alpha_mode = "CHANNEL_PACKED"
    px = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(px); bpy.data.images.remove(img)
    return px.reshape(h, w, 4)[::-1].astype(float)
