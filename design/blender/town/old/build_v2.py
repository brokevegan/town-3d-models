"""Builds the town's 3D models.
  blender --background --factory-startup --python design/blender/town/build.py -- [group or asset ids ...] [--blend]
Textures come first: textures.py (strips and ground, painted with numpy) and art.py (signs, windows, leaves, drawn as SVG
with Inkscape). Models: models_*.py, one function per building, both detail levels from the same function. This file joins
the polygons, bends them a little (nothing in the town is dead straight), bakes soft shadows into the corners (ambient
occlusion, by ray casting against the finished building) and packs each group into js/town/assets/town-<group>.bin."""
import sys, os, math, json, struct, zlib, gzip, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import kit, registry
import importlib
for f in sorted(os.listdir(HERE)):
    if f.startswith("models_") and f.endswith(".py"): importlib.import_module(f[:-3])
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "js", "town", "assets"))
MATS = ["A", "D", "G", "F", "PAVE", "PATH", "GRASS", "COBBLE"]

def bend(k, seed, wob):
    ph = [kit.rnd(seed * 3.1 + i) * 6.28 for i in range(9)]
    inv = [(m, lx, rise, amt, y0) for m, lx, rise, amt, y0 in k.sags]
    def f(p):
        x, y, z = p; dy = 0
        for m, lx, rise, amt, y0 in inv:
            d = kit.sub(p, m.o); u, v = kit.dot(d, m.X), kit.dot(d, m.Y)
            if v > y0 and abs(u) < lx: dy -= amt * (1 - (u / lx) ** 2) * min(1, (v - y0) / max(.01, rise - y0))
        g = min(1, max(0, y / .35)); g = g * g * (3 - 2 * g); w = wob * g
        return (x + w * (math.sin(2.1 * y + 1.3 * z + ph[0]) + .5 * math.sin(4.7 * y - 2.2 * x + ph[1])), y + dy + w * .8 * (math.sin(2.6 * x + ph[2]) + .5 * math.sin(3.9 * z + 1.1 * x + ph[3])) * .8, z + w * (math.sin(2.3 * y + 1.6 * x + ph[4]) + .5 * math.sin(5.2 * x + ph[5])))
    return f

N_RAYS = 44
RAYS = []
for i in range(N_RAYS):  # evenly spread, more towards the normal
    r = math.sqrt((i + .5) / N_RAYS); a = i * 2.39996; RAYS.append((r * math.cos(a), r * math.sin(a), math.sqrt(1 - r * r)))
def occlusion(tree, p, n, reach):
    nv = Vector(n); u = nv.cross(Vector((0, 1, 0)) if abs(n[1]) < .9 else Vector((1, 0, 0))).normalized(); v = nv.cross(u); o = Vector(p) + nv * .003; occ = 0
    for a, b, c in RAYS:
        d = u * a + v * b + nv * c; q = o; left = reach
        for _ in range(3):
            hit, hn, idx, dist = tree.ray_cast(q, d, left)
            if hit is None: break
            if hn.dot(d) < 0: occ += (1 - (reach - left + dist) / reach) ** .8; break
            left -= dist + .002; q = hit + d * .002
            if left <= 0: break
    return occ / N_RAYS

def bake(k, seed, reach=.42, ground=True, wob=None):
    f = bend(k, seed, k.wob if wob is None else wob); polys = []
    for node, mat, P, N, uv, color, ao, solid in k.polys: polys.append((node, mat, [f(p) for p in P], N, uv, color, ao, solid))
    levels = sorted({n["lv"][0] for n in k.nodes.values()}); trees = {}
    for L in levels:
        vs, fs = [], []
        for node, mat, P, N, uv, color, ao, solid in polys:
            lo, hi = k.nodes[node]["lv"]
            if not solid or not (lo <= L <= hi) or k.nodes[node].get("anim", {}).get("k") == "spin": continue
            b = len(vs); vs += P; fs.append(tuple(range(b, b + len(P))))
        if ground: b = len(vs); vs += [(-9, 0, 9), (9, 0, 9), (9, 0, -9), (-9, 0, -9)]; fs.append((b, b + 1, b + 2, b + 3))
        trees[L] = BVHTree.FromPolygons(vs, fs)
    cache = {}; out = {}; pal = []
    for node, mat, P, N, uv, color, ao, solid in polys:
        if color not in pal: pal.append(color)
        s = pal.index(color); lv = k.nodes[node]["lv"][0]; part = out.setdefault((node, mat), dict(v={}, V=[], I=[]))
        if mat == 0:
            m = math.floor(min(u[0] for u in uv) / 1024) * 1024; uv = [(u[0] - m, u[1]) for u in uv]
        elif mat >= 4: m0, m1 = (math.floor(min(u[i] for u in uv) / 512) * 512 for i in (0, 1)); uv = [(u[0] - m0, u[1] - m1) for u in uv]
        ids = []
        for i, (p, n, t) in enumerate(zip(P, N, uv)):
            if ao is None:
                key = (lv, tuple(round(c * 2048) for c in p), tuple(round(c * 24) for c in n))
                if key not in cache: cache[key] = max(.20, 1 - 1.02 * occlusion(trees[lv], p, n, reach) ** .92)
                a = cache[key]
            else: a = ao if isinstance(ao, (int, float)) else ao[i]
            vert = (tuple(round(c * 8192) for c in p), tuple(round(c * 127) for c in n), (round(t[0] * 8), round(t[1] * 8)), s, round(max(0, min(1, a)) * 255))
            j = part["v"].get(vert)
            if j is None: j = part["v"][vert] = len(part["V"]); part["V"].append(vert)
            ids.append(j)
        for i in range(1, len(ids) - 1):
            if len({ids[0], ids[i], ids[i + 1]}) == 3: part["I"] += [ids[0], ids[i], ids[i + 1]]
    return out, pal

def planes16(a):
    a = np.asarray(a, np.int64); d = np.diff(a, prepend=0) & 0xffff; return (d & 255).astype(np.uint8).tobytes() + (d >> 8).astype(np.uint8).tobytes()
def pack(part):
    V = part["V"]; b = b""
    for c in range(3): b += planes16([v[0][c] for v in V])
    n = np.array([v[1] for v in V], float); n /= np.maximum(1e-6, np.abs(n).sum(1, keepdims=True)); ox, oy, nz = n[:, 0], n[:, 1], n[:, 2]
    fx = np.where(nz < 0, (1 - np.abs(oy)) * np.where(ox >= 0, 1, -1), ox); fy = np.where(nz < 0, (1 - np.abs(ox)) * np.where(oy >= 0, 1, -1), oy)
    b += np.round(fx * 127).astype(np.int8).tobytes() + np.round(fy * 127).astype(np.int8).tobytes()
    for c in range(2): b += planes16([v[2][c] for v in V])
    b += bytes(v[3] for v in V) + bytes(v[4] for v in V) + planes16(part["I"]); return b

def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; only = [a for a in args if not a.startswith("--")]
    groups = {}; 
    for a in registry.ASSETS.values(): groups.setdefault(a["group"], []).append(a)
    total = 0
    for g, items in groups.items():
        cachef = os.path.join(HERE, "work", f"{g}.cache"); store = {}
        if only and not (g in only or any(a["id"] in only for a in items)): continue
        if os.path.exists(cachef):
            import pickle; store = pickle.load(open(cachef, "rb"))
        head = {}; blob = b""
        for a in items:
            if not only or g in only or a["id"] in only or a["id"] not in store:
                t0 = time.time(); entry = dict(w=a["w"], d=a["d"], parts=[], nodes=[]); names = []; data = []
                for lod in (0, 1):
                    k = kit.Kit(far=bool(lod), seed=a["seed"]); a["fn"](k); parts, pal = bake(k, a["seed"], reach=a["reach"], ground=a["ground"])
                    if lod == 0:
                        names = list(k.nodes); entry["nodes"] = [dict(n=n, **{q: v for q, v in d.items() if q != "pivot" or any(v)}) for n, d in k.nodes.items()]; entry["pal"] = pal; entry["anchors"] = k.anchors
                        entry["h"] = round(max(v[0][1] for p in parts.values() for v in p["V"]) / 8192, 3)
                    else: entry["pal2"] = pal
                    for (node, mat), p in parts.items():
                        if not p["I"]: continue
                        if node not in names: names.append(node); entry["nodes"].append(dict(n=node, lv=k.nodes[node]["lv"]))
                        entry["parts"].append([names.index(node), mat, lod, len(p["V"]), len(p["I"])]); data.append(pack(p))
                if a["colors"]: entry["colors"] = a["colors"]
                tri = [[sum(p[4] for p in entry["parts"] if p[2] == lod and entry["nodes"][p[0]]["lv"][0] <= L <= entry["nodes"][p[0]]["lv"][1]) // 3 for lod in (0, 1)] for L in range(1, 1 + max(n["lv"][0] for n in entry["nodes"]))]
                entry["tris"] = tri; store[a["id"]] = (entry, b"".join(data)); print(f"  {a['id']:16s} near/far {tri}  {len(b''.join(data)) // 1024} KB raw  {time.time() - t0:.1f}s", flush=True)
            entry, data = store[a["id"]]; entry = dict(entry); entry["o"] = len(blob); head[a["id"]] = entry; blob += data
        import pickle; pickle.dump(store, open(cachef, "wb"))
        j = json.dumps(head, separators=(",", ":"), ensure_ascii=False).encode(); raw = struct.pack("<4sI", b"TWN1", len(j)) + j + blob
        z = gzip.compress(raw, 9, mtime=0); path = os.path.join(OUT, f"town-{g}.bin"); open(path, "wb").write(z); total += len(z); print(f"{g}: {len(items)} models, {len(raw) // 1024} KB -> {len(z) // 1024} KB")
    print("models total", total // 1024, "KB; folder", sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT) if f.startswith("town")) // 1024, "KB")
if __name__ == "__main__":
    try: main()
    except Exception:
        import traceback; traceback.print_exc(); sys.exit(1)
