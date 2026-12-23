# Town animals, part 5: puts all built kinds together.   python design/blender/run.py design/blender/animals2/pack.py
# → js/town/assets/animals.bin (meshes, bones, coats), animals-s.webp (shade), animals-n.webp (normals), animals-m.webp (marks)
# animals.bin (gzip): "ANM2", length of the head, head (JSON), then the numbers. Each kind has ONE set of points and ONE list of
# triangles with its three levels one after the other (lods: first corner, corners, corners without hair cards). To pack well every
# column is stored by itself as differences, low bytes before high bytes; the triangle list counts back from the newest point.
# The coats are pictures of 512 x 512 with four fields each (coat: a layer per variant, see build.py).
import sys, os, json, gzip, importlib, struct
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import bpy
import numpy as np
import view
WORK = os.path.join(HERE, "work"); OUT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "js", "town", "assets")); A = 2048
ARG = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if ARG: OUT = os.path.join(WORK, "try"); os.makedirs(OUT, exist_ok=True) # "try": only the kinds that are ready, into work/try/ (test page: ?base=/design/blender/animals2/work/try/)
ROWS = [["kuh", "hund", "schaf", "wellensittich"], ["ente", "huhn", "hahn"], ["katze", "kaninchen", "eichhoernchen", "reh"]]

def save(path, img, q):
    h, w = img.shape[:2]; px = np.ones((h, w, 4), np.float32); px[..., :3] = img if img.ndim == 3 else img[..., None]; im = bpy.data.images.new("t", w, h); im.colorspace_settings.name = "sRGB"
    im.pixels.foreach_set(px.ravel()); im.filepath_raw = path; im.file_format = "WEBP"; im.save(filepath=path, quality=q); bpy.data.images.remove(im); print(os.path.basename(path), w, h, os.path.getsize(path) // 1024, "KB"); return os.path.getsize(path)

S = np.full((A, A), 0.45, np.float32); N = np.zeros((A, A, 3), np.float32) + np.array([.5, .5, 1], np.float32); M = np.zeros((A, A, 3), np.float32); M[..., 2] = 1
CO = np.zeros((8, A // 4, A // 4, 4), np.uint8); used = 0
head = {"atlas": A, "kinds": {}}; blob = bytearray(); total = 0
def put(a):
    """Columns as differences; 16-bit numbers as low bytes, then high bytes. → where it starts"""
    o = len(blob); a = a.reshape(len(a), -1)
    for c in range(a.shape[1]):
        if a.itemsize == 2: d = np.diff(a[:, c].astype(np.int64), prepend=0) & 0xFFFF; blob.extend((d & 255).astype(np.uint8).tobytes()); blob.extend((d >> 8).astype(np.uint8).tobytes())
        else: blob.extend((np.diff(a[:, c].astype(np.int64), prepend=0) & 255).astype(np.uint8).tobytes())
    return o
def put_index(t):
    """0: a new point, n: the point n places before the newest one."""
    o = len(blob); top = 0; d = np.zeros(len(t), np.uint16)
    for i, v in enumerate(t.tolist()):
        if v == top: top += 1
        else: d[i] = top - v
    blob.extend((d & 255).astype(np.uint8).tobytes()); blob.extend((d >> 8).astype(np.uint8).tobytes()); return o
y0 = 0; table = []
for row in ROWS:
    x0 = 0; hmax = 680
    for name in row:
        f = os.path.join(WORK, name + ".npz"); mod = importlib.import_module(name) if os.path.exists(os.path.join(HERE, name + ".py")) else None
        w, h = mod.SIZE if mod else (512, 680); assert x0 + w <= A, name
        if mod and os.path.exists(f) and not (ARG and "tex_c" not in np.load(f).files):
            G = getattr(mod, "GROUND", 0.0); un = getattr(mod, "UNIT", 1.0); z = np.load(f); S[y0:y0 + h, x0:x0 + w] = z["tex_s"] / 255; N[y0:y0 + h, x0:x0 + w] = z["tex_n"] / 255; M[y0:y0 + h, x0:x0 + w] = z["tex_m"] / 255
            P0 = z["l0_P"]; lo, hi = P0.min(0), P0.max(0)
            for i in (1, 2): lo = np.minimum(lo, z[f"l{i}_P"].min(0)); hi = np.maximum(hi, z[f"l{i}_P"].max(0))
            off = (lo + hi) / 2; sc = float((hi - lo).max() / 2 * 1.0001); bones = [[b[0], next((i for i, c in enumerate(mod.BONES) if c[0] == b[1]), -1), *[round(float(v), 5) for v in (np.array(b[2]) - ([0, G, 0] if b[0] != "root" else [0, 0, 0])) * un]] for b in mod.BONES]
            k = dict(bones=bones, off=[round(float(v), 6) for v in off], sc=round(sc, 7), height=round(float(hi[1]), 4), len=round(float(hi[2] - lo[2]), 4), lo=[round(float(v), 4) for v in lo], hi=[round(float(v), 4) for v in hi], marks={a: [round(float(v), 4) for v in (np.array(b) - [0, G, 0]) * un] for a, b in mod.MARKS.items()}, rig=getattr(mod, "RIG", "quad"), shapes=getattr(mod, "SHAPES", {}), lods=[], coats={})
            for v, c in mod.VARIANTS.items(): k["coats"][v] = {a: b for a, b in c.items()}
            C_ = np.clip(np.round(z["tex_c"] / 4.0) * 4, 0, 255).astype(np.uint8); CO[:len(C_), y0 // 4:(y0 + h) // 4, x0 // 4:(x0 + w) // 4] = C_; used = max(used, len(C_)); k["layers"] = z["layers"].tolist(); ey = z["eye"]; k["eye"] = [round(float(v), 6) for v in ey]
            bi = {b[0]: i for i, b in enumerate(mod.BONES)}; J0, W0 = z["l0_J"], z["l0_W"]; k["feet"] = {} # how far each foot reaches from its last joint: x, z back, z front, sole, half width
            for l in ("f", "h"):
                if l + "4L" not in bi: continue
                m = (J0[:, 0] == bi[l + "4L"]) & (W0[:, 0] > 150); q = P0[m]; k["feet"][l] = [round(float(v), 4) for v in ((q[:, 0].min() + q[:, 0].max()) / 2, q[:, 2].min(), q[:, 2].max(), q[:, 1].min(), (q[:, 0].max() - q[:, 0].min()) / 2)]
            tr = []; S_ = {a: [] for a in "pnucjw"}; idx = []; n0 = 0
            for i in range(3):
                P, Nn, U, C, T, J, W, fe = [z[f"l{i}_{a}"] for a in ("P", "N", "U", "C", "T", "J", "W", "fe")]
                # vertices in the order they are drawn: kinder to the graphics chip and to the packer
                order = np.full(len(P), -1); n = 0
                for t in T.ravel():
                    if order[t] < 0: order[t] = n; n += 1
                inv = np.argsort(np.where(order < 0, 1 << 30, order), kind="stable")[:n]; T = order[T]; P, Nn, U, C, J, W, fe = [a[inv] for a in (P, Nn, U, C, J, W, fe)]
                q = np.zeros((n, 4), np.int16); q[:, :3] = np.round((P - off) / sc * 32767); q[:, 3] = fe.astype(int) + 16 * i; nn = np.zeros((n, 4), np.int8); nn[:, :3] = np.round(np.clip(Nn, -1, 1) * 127)
                uv, cu = [np.round(np.clip((a + [x0, y0]) / A, 0, 1) * 65535).astype(np.uint16) for a in (U, C)]; J = np.where(W > 0, J, 0)
                for a, v in zip("pnucjw", (q, nn, uv, (cu.astype(int) - uv).astype(np.uint16), J, W)): S_[a].append(v)
                k["lods"].append([sum(len(a) for a in idx), int(T.size), int(T.size) - int(z[f"l{i}_cards"]) * 3]); idx.append(T.ravel() + n0); n0 += n; tr.append(len(T))
            assert n0 < 65536; k["nv"] = n0; k["ni"] = sum(len(a) for a in idx); k["at"] = {a: put(np.concatenate(v)) for a, v in S_.items()}; k["at"]["i"] = put_index(np.concatenate(idx))
            head["kinds"][name] = k; table.append((name, tr, list(k["coats"])))
        x0 += w
    y0 += hmax
head["coat"] = [A // 4, used, put(CO[:used].reshape(-1, 4))]
js = json.dumps(head, separators=(",", ":")).encode(); js += b" " * (-len(js) % 4); raw = b"ANM2" + struct.pack("<I", len(js)) + js + bytes(blob)
gz = gzip.compress(raw, 9, mtime=0); open(os.path.join(OUT, "animals.bin"), "wb").write(gz); print("animals.bin", len(raw) // 1024, "KB raw", len(gz) // 1024, "KB"); total += len(gz)
M2 = (M[0::2, 0::2] + M[1::2, 0::2] + M[0::2, 1::2] + M[1::2, 1::2]) / 4
total += save(os.path.join(OUT, "animals-s.webp"), S, 83); total += save(os.path.join(OUT, "animals-n.webp"), N, 87); total += save(os.path.join(OUT, "animals-m.webp"), M2, 92)
for t in table: print(*t)
print("all files %.2f MB" % (total / 1048576))
