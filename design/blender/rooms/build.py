"""Builds the rooms' 3D models from the files rooms_*.py in this folder.
  python design/blender/rooms/build.py sofa buecherregal        these pieces (ids of js/town/catalog.js)
  python design/blender/rooms/build.py shell-wohnzimmer         the empty room (walls, window ...)
  python design/blender/rooms/build.py room:kueche | all | file:rooms_a       more at once
  python design/blender/rooms/build.py index                    only renews the list
Blender runs on GitHub's machines (../any.py --online); the finished files come back by themselves:
  js/town/assets/rooms/<id>.bin     shape, colours, soft shade, lamps: complete in itself
  js/town/assets/rooms/index.json   which pieces exist, and the surfaces (made here on this computer, so two designers can build at the same time)
Exit code 75: not finished after 9 minutes; do what the message says, then "build.py index"."""
import sys, os, json, gzip, struct
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "js", "town", "assets", "rooms")); sys.path.insert(0, HERE)
try: import bpy
except ImportError: bpy = None
Q = 5000   # steps per unit

def head(path):
    b = gzip.decompress(open(path, "rb").read()); n = struct.unpack("<I", b[:4])[0]; return json.loads(b[4:4 + n])
def index():
    import layers
    f = sorted(f for f in os.listdir(OUT) if f.endswith(".bin")); m = json.load(open(os.path.join(HERE, "surfaces.json"))); town = json.load(open(os.path.join(HERE, "..", "town", "surfaces.json"))); models = {}
    for n in f:
        h = head(os.path.join(OUT, n)); kb = os.path.getsize(os.path.join(OUT, n)) / 1024; models[n[:-4]] = dict(room=h["room"], tris=h["tris"], kb=round(kb)); warn = "" if n.startswith("shell") or 1500 <= h["tris"] <= 9000 else "   !! should have 1,500 to 9,000 triangles"; print(f"  {n[:-4]:18s} {h['tris']:6d} triangles {kb:5.0f} KB{warn}")
    mean = lambda S, n, L: (town.get(n) if S == "garden" and not L.get("inside") else m[n]["mean"]) if L.get("tint") else None
    sets = {S: [dict(n=n, size=L["size"], rough=L.get("rough", .8), bump=L.get("bump", 1), **({"mean": mean(S, n, L)} if L.get("tint") else {}), **({"inside": layers.INSIDE[n]["i"]} if S == "garden" and L.get("inside") else {})) for n, L in D.items()] for S, D in layers.SETS.items()}
    j = dict(sets=sets, floors={n: dict(L, mean=m["floor-" + n]["mean"]) for n, L in layers.FLOORS.items()}, models=models); open(os.path.join(OUT, "index.json"), "w", encoding="utf-8").write(json.dumps(j, separators=(",", ":")))
    size = lambda *e: sum(os.path.getsize(os.path.join(OUT, x)) for x in os.listdir(OUT) if x.endswith(e)) / 1024; print(f"index: {len(f)} models {size('.bin'):.0f} KB, pictures {size('.webp'):.0f} KB, together {size('.bin', '.webp', '.json') / 1024:.2f} MB (at most 2.5)")
if not bpy:
    import subprocess
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    c = 0 if a == ["index"] else subprocess.run([sys.executable, os.path.join(HERE, "..", "any.py"), "--online", "design/blender/rooms/build.py", *a], cwd=os.path.normpath(os.path.join(HERE, "..", "..", ".."))).returncode
    if c == 0: index()
    sys.exit(c)

# ---------- from here on: inside Blender ----------
import importlib, importlib.util, math, time, traceback
import numpy as np
from mathutils.bvhtree import BVHTree
import rkit, kit, layers, layout
_s = importlib.util.spec_from_file_location("townbuild", os.path.join(HERE, "..", "town", "build.py")); town = importlib.util.module_from_spec(_s); _s.loader.exec_module(town)
# parts: 0 solid, 1 cut-outs, 2 leaves, 3 clear glass, 4 cloth and leaves seen from both sides
KIND = {"cut": 1, "leaf": 2, "glass": 3}; SHEET = {"art": layers.ART_SIZE, "cut": layers.ART_SIZE, "leaf": layout.SIZE_L}
MAPS = [("floor", 96, 80), ("back", 72, 40), ("left", 60, 40)]   # soft shade on the floor and on the two walls
PLANES = {"floor": [(-3, 0, 3), (3, 0, 3), (3, 0, -3), (-3, 0, -3)], "back": [(-3, -1, -1), (3, -1, -1), (3, 3, -1), (-3, 3, -1)], "left": [(-1.2, -1, 3), (-1.2, -1, -3), (-1.2, 3, -3), (-1.2, 3, 3)]}
q16 = lambda v: round(max(0, min(1, v)) * 15) * 17

def tree(polys, planes=()):
    vs, fs = [], []
    for P in [q[2] for q in polys] + [PLANES[p] for p in planes]: b = len(vs); vs += P; fs.append(tuple(range(b, b + len(P))))
    return BVHTree.FromPolygons(vs, fs) if vs else None
def shade(t, polys, reach, planes=False):
    """How dark the piece makes the floor and the walls round it: three small pictures, 255 = nothing."""
    out = {}; R = town.rays(36); lo, hi = ([f(p[i] for q in polys for p in q[2]) for i in range(3)] for f in (min, max))
    for name, W, H in MAPS:
        a = np.full((H, W), 255, np.uint8)
        for j in range(H):
            for i in range(W):
                u, v = (i + .5) / W, (j + .5) / H; p, n = {"floor": ((-1.2 + 2.4 * u, 0, -1 + 2 * v), (0, 1, 0)), "back": ((-1.2 + 2.4 * u, 1.35 * v, -1), (0, 0, 1)), "left": ((-1.2, 1.35 * v, -1 + 2 * u), (1, 0, 0))}[name]
                if not planes and any(p[c] < lo[c] - reach or p[c] > hi[c] + reach for c in range(3)): continue
                a[j, i] = round(255 * max(.12, 1 - 1.05 * town.occlusion(t, p, n, reach, R) ** .90) / 6) * 6 if True else 255
        if a.min() < 246: out[name] = np.minimum(a, 255)
    return out
def bake(k, a):
    t0 = time.time(); polys = k.polys; inside = a["set"] == "inside"; planes = (["floor"] if not a["on"] else []) + (["back", "left"] if inside and a["walls"] else ["back"] if a["walls"] else [])
    solid = [q for q in polys if q[7] and not q[12] & 1]; caster = [q for q in polys if not q[12] & 1 and KIND.get(q[1], 0) == 0 and q[10] not in (12, 13)]; pl = dict(PLANES); T = tree(solid, planes)
    if a["on"]: y = a["on"]; vs = [(-3, y, 3), (3, y, 3), (3, y, -3), (-3, y, -3)]; T = tree(solid + [(0, 0, vs)], planes)
    R = town.rays(30); cache = {}; parts = {}; pal = []
    for node, surf, P, N, uv, color, ao, sol, wear, wind, fin, tone, flat in polys:
        kind = KIND.get(surf, 4 if flat & 4 else 0); s = pal.index(color) if color in pal else (pal.append(color), len(pal) - 1)[1]; part = parts.setdefault(kind, dict(v={}, V=[], I=[])); lay = kit.LAYERS[surf]["i"] if surf not in SHEET and surf != "glass" else 0
        if surf in SHEET: W, H = SHEET[surf]; tc = [(u / W * 16384, v / H * 16384) for u, v in uv]
        else: m0, m1 = math.floor(min(u for u, _ in uv)), math.floor(min(v for _, v in uv)); tc = [((u - m0) * 1024, -(v - m1) * 1024) for u, v in uv]
        ids = []
        for i, (p, n, t) in enumerate(zip(P, N, tc)):
            if ao is None:
                key = (tuple(round(c * 1024) for c in p), tuple(round(c * 10) for c in n))
                if key not in cache: cache[key] = max(.12, 1 - 1.05 * town.occlusion(T, p, n, a["reach"], R) ** .90) if T else 1
                A = cache[key]
            else: A = ao if isinstance(ao, (int, float)) else ao[i]
            vert = (tuple(round(c * Q) for c in p), tuple(round(c * 127) for c in n), (round(t[0]), round(t[1])), s, round(max(0, min(1, A)) * 63) * 4, lay + 16 * fin, q16(wind[i] if kind == 2 else wear[i]), max(0, min(255, round(tone * 16) * 8)), (1 if flat & 1 or a["flat"] else 0) + (2 if surf == "art" else 0)); j = part["v"].get(vert)
            if j is None: j = part["v"][vert] = len(part["V"]); part["V"].append(vert)
            ids.append(j)
        for i in range(1, len(ids) - 1):
            if len({ids[0], ids[i], ids[i + 1]}) == 3: part["I"] += [ids[0], ids[i], ids[i + 1]]
    for p in parts.values():
        used = sorted(set(p["I"]))
        if len(used) < len(p["V"]): new = {o: i for i, o in enumerate(used)}; p["V"] = [p["V"][o] for o in used]; p["I"] = [new[i] for i in p["I"]]
    maps = {} if a["flat"] else shade(tree(caster, [p[0] for p in MAPS] if a["shell"] and inside else ["back", "floor"] if a["shell"] else []), caster, a["reach"], a["shell"]) if caster else {}; return parts, pal, maps
def build(a):
    t0 = time.time(); rkit.use(a["set"]); k = rkit.Room(a["seed"], a["set"] == "inside"); x, y, z, ry = a["at"]
    with k.at(x, y, z, ry): a["fn"](k)
    t1 = time.time(); parts, pal, maps = bake(k, a); parts = {n: p for n, p in sorted(parts.items()) if p["I"]}; allp = [v[0] for p in parts.values() for v in p["V"]]
    H = dict(q=Q, id=a["id"], room=a["room"], set=a["set"], at=list(a["at"]), flat=int(a["flat"]), parts=[[n, len(p["V"]), len(p["I"])] for n, p in parts.items()], pal=pal, lights=k.lights, maps=[n for n, _, _ in MAPS if n in maps], box=[[round(f(p[i] for p in allp) / Q, 3) for i in range(3)] for f in (min, max)], tris=sum(len(p["I"]) for p in parts.values()) // 3)
    far = max(abs(c) for p in allp for c in p)
    if far > 32700: raise ValueError("something lies more than 6.5 units away")
    h = json.dumps(H, separators=(",", ":")).encode(); h += b" " * (-len(h) % 4); blob = struct.pack("<I", len(h)) + h + b"".join(town.pack(p) for p in parts.values()) + b"".join(maps[n].tobytes() for n in H["maps"]); f = os.path.join(OUT, a["id"] + ".bin"); open(f, "wb").write(gzip.compress(blob, 9, mtime=0))
    print(f"  {a['id']:18s} {H['tris']} triangles, {sum(len(p['V']) for p in parts.values())} points, {len(parts)} parts, {len(pal)} colours, {os.path.getsize(f) / 1024:.0f} KB, box {H['box']}, {t1 - t0:.0f} + {time.time() - t1:.0f} s", flush=True)
    if not a["shell"] and not 1500 <= H["tris"] <= 9000: print(f"!! {a['id']}: a piece should have 1,500 to 9,000 triangles")
    lo, hi = H["box"]
    if not a["shell"] and a["set"] == "inside" and (lo[0] < -1.203 or lo[2] < -1.003 or lo[1] < -.003 or hi[0] > 1.21 or hi[2] > 1.01): print(f"!! {a['id']}: goes through a wall or the floor: {H['box']}")
def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; os.makedirs(OUT, exist_ok=True); src = {}
    for f in sorted(os.listdir(HERE)):
        if f.startswith("rooms_") and f.endswith(".py"):
            before = set(rkit.PIECES)
            try: importlib.import_module(f[:-3]); src[f[:-3]] = [i for i in rkit.PIECES if i not in before]
            except Exception as e: print(f"!! {f} left out: {e!r}"); traceback.print_exc()   # another designer's file may be half finished
    P = rkit.PIECES; want = [i for x in args for i in (list(P) if x == "all" else [i for i, a in P.items() if a["room"] == x[5:]] if x.startswith("room:") else src.get(x[5:], []) if x.startswith("file:") else [x])]; bad = [i for i in want if i not in P]
    if bad or not want: print("unknown:", bad, "\nknown:", " ".join(P)); sys.exit(2)
    fails = 0
    for i in want:
        try: build(P[i])
        except Exception: fails += 1; print("!!", i, "failed"); traceback.print_exc()
    if fails: sys.exit(1)
try: main()
except Exception: traceback.print_exc(); sys.exit(1)
