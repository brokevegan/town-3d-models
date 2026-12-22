# Town animals, part 5: puts all built kinds together.   python design/blender/run.py design/blender/animals2/pack.py
# → js/town/assets/animals.bin (meshes, bones, coats), animals-s.webp (shade), animals-n.webp (normals), animals-m.webp (marks)
import sys, os, json, gzip, importlib, struct
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import bpy
import numpy as np
import view
WORK = os.path.join(HERE, "work"); OUT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "js", "town", "assets")); A = 2048
ROWS = [["kuh", "hund", "schaf", "wellensittich"], ["ente", "huhn", "hahn"], ["katze", "kaninchen", "eichhoernchen", "reh"]]

def save(path, img, q):
    h, w = img.shape[:2]; px = np.ones((h, w, 4), np.float32); px[..., :3] = img if img.ndim == 3 else img[..., None]; im = bpy.data.images.new("t", w, h); im.colorspace_settings.name = "sRGB"
    im.pixels.foreach_set(px.ravel()); im.filepath_raw = path; im.file_format = "WEBP"; im.save(filepath=path, quality=q); bpy.data.images.remove(im); print(os.path.basename(path), w, h, os.path.getsize(path) // 1024, "KB"); return os.path.getsize(path)

S = np.full((A, A), 0.45, np.float32); N = np.zeros((A, A, 3), np.float32) + np.array([.5, .5, 1], np.float32); M = np.zeros((A, A, 3), np.float32); M[..., 2] = 1
head = {"atlas": A, "kinds": {}}; blob = bytearray(); total = 0
def put(a):
    while len(blob) % 4: blob.append(0)
    o = len(blob); blob.extend(a.tobytes()); return o
y0 = 0; table = []
for row in ROWS:
    x0 = 0; hmax = 680
    for name in row:
        f = os.path.join(WORK, name + ".npz"); mod = importlib.import_module(name) if os.path.exists(os.path.join(HERE, name + ".py")) else None
        w, h = mod.SIZE if mod else (512, 680); assert x0 + w <= A, name
        if mod and os.path.exists(f):
            G = getattr(mod, "GROUND", 0.0); un = getattr(mod, "UNIT", 1.0); z = np.load(f); S[y0:y0 + h, x0:x0 + w] = z["tex_s"] / 255; N[y0:y0 + h, x0:x0 + w] = z["tex_n"] / 255; M[y0:y0 + h, x0:x0 + w] = z["tex_m"] / 255
            P0 = z["l0_P"]; lo, hi = P0.min(0), P0.max(0)
            for i in (1, 2): lo = np.minimum(lo, z[f"l{i}_P"].min(0)); hi = np.maximum(hi, z[f"l{i}_P"].max(0))
            off = (lo + hi) / 2; sc = float((hi - lo).max() / 2 * 1.0001); bones = [[b[0], next((i for i, c in enumerate(mod.BONES) if c[0] == b[1]), -1), *[round(float(v), 5) for v in (np.array(b[2]) - ([0, G, 0] if b[0] != "root" else [0, 0, 0])) * un]] for b in mod.BONES]
            k = dict(bones=bones, off=[round(float(v), 6) for v in off], sc=round(sc, 7), height=round(float(hi[1]), 4), len=round(float(hi[2] - lo[2]), 4), lo=[round(float(v), 4) for v in lo], hi=[round(float(v), 4) for v in hi], marks={a: [round(float(v), 4) for v in (np.array(b) - [0, G, 0]) * un] for a, b in mod.MARKS.items()}, rig=getattr(mod, "RIG", "quad"), shapes=getattr(mod, "SHAPES", {}), lods=[], coats={})
            for v, c in mod.VARIANTS.items(): k["coats"][v] = {a: b for a, b in c.items()}
            tr = []
            for i in range(3):
                P, Nn, U, T, J, W, fe, co = [z[f"l{i}_{a}"] for a in ("P", "N", "U", "T", "J", "W", "fe", "co")]
                # vertices in the order they are drawn: kinder to the graphics chip and to the packer
                order = np.full(len(P), -1); n = 0; T = T[np.argsort(T.min(1), kind="stable")] if False else T
                for t in T.ravel():
                    if order[t] < 0: order[t] = n; n += 1
                inv = np.argsort(np.where(order < 0, 1 << 30, order), kind="stable")[:n]; T = order[T]; P, Nn, U, J, W, fe = [a[inv] for a in (P, Nn, U, J, W, fe)]; co = co[:, inv]
                q = np.zeros((n, 4), np.int16); q[:, :3] = np.round((P - off) / sc * 32767); q[:, 3] = fe; nn = np.zeros((n, 4), np.int8); nn[:, :3] = np.round(np.clip(Nn, -1, 1) * 127)
                uv = np.round(np.clip((U + [x0, y0]) / A, 0, 1) * 65535).astype(np.uint16); assert n < 65536
                k["lods"].append(dict(nv=n, ni=int(T.size), nc=int(z[f"l{i}_cards"]) * 3 if f"l{i}_cards" in z else 0, p=put(q), n=put(nn), u=put(uv), j=put(J), w=put(W), c=[put(c) for c in co], i=put(T.astype(np.uint16)))); tr.append(len(T))
            head["kinds"][name] = k; table.append((name, tr, list(k["coats"])))
        x0 += w
    y0 += hmax
while len(blob) % 4: blob.append(0)
js = json.dumps(head, separators=(",", ":")).encode(); js += b" " * (-len(js) % 4); raw = b"ANM1" + struct.pack("<I", len(js)) + js + bytes(blob)
gz = gzip.compress(raw, 9, mtime=0); open(os.path.join(OUT, "animals.bin"), "wb").write(gz); print("animals.bin", len(raw) // 1024, "KB raw", len(gz) // 1024, "KB"); total += len(gz)
M2 = (M[0::2, 0::2] + M[1::2, 0::2] + M[0::2, 1::2] + M[1::2, 1::2]) / 4
total += save(os.path.join(OUT, "animals-s.webp"), S, 78); total += save(os.path.join(OUT, "animals-n.webp"), N, 80); total += save(os.path.join(OUT, "animals-m.webp"), M2, 92)
for t in table: print(*t)
print("all files %.2f MB" % (total / 1048576))
