"""Builds the town's 3D models: runs the model functions, bends them a little, works out soft shadows, dirt and moss, packs them.
  python design/blender/run.py design/blender/town/build.py <id> [<id> ...] | group:<name> | all | index
Every model gives js/town/assets/town/<id>.bin (middle and far), <id>.near.bin (near) and design/blender/town/heads/<id>.json;
all heads together are js/town/assets/town/index.json. Nothing in here depends on the computer: only on the files in this folder."""
import sys, os, math, json, gzip, time, importlib, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import kit, registry, layout
from textures_layout import LAYERS
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "js", "town", "assets", "town")); HEADS = os.path.join(HERE, "heads"); os.makedirs(OUT, exist_ok=True); os.makedirs(HEADS, exist_ok=True)
SHEET = {"boards": layout.SIZE_B, "windows": (1024, 1024), "shops": (1024, 1024), "art": layout.SIZE_B, "cut": layout.SIZE_B, "leaf": layout.SIZE_L}; KIND = {"cut": 1, "leaf": 2}; MOSSY = {"rooftile": 1.0, "shingle": .9, "stonewall": .75, "ashlar": .6, "paving": .7, "cobble": .5, "rock": 1.0, "straw": .7, "brick": .35, "planks": .4, "timber": .3, "plaster": .25, "bark": .9}
POS = 7000    # steps per unit; models that reach farther than 4.5 get a coarser step (stored as "q")

def blocked(name, k):
    """Warns when a door or a waiting place cannot be reached because something solid stands in the way."""
    for kind, far in (("door", (.14, .25, .36, .47)), ("queue", (0,)), ("work", ()), ("read", (0,))):
        for a in k.anchors.get(kind, []):
            for o in far:
                x, z = a["p"][0] + math.sin(a["ry"]) * o, a["p"][2] + math.cos(a["ry"]) * o
                for q in k.blocks:
                    if q["lv"][1] >= a["lv"] and q["x"][0] - .07 < x < q["x"][1] + .07 and q["z"][0] - .07 < z < q["z"][1] + .07: print(f"!! {name}: something solid blocks the {kind} at {round(x, 2)}, {round(z, 2)}: {q}"); break
                else: continue
                break

def bend(k, seed, wob):
    ph = [kit.rnd(seed * 3.1 + i) * 6.28 for i in range(12)]; S = math.sin
    def f(p):
        x, y, z = p; dy = 0
        for m, lx, rise, amt, y0 in k.sags:
            d = kit.sub(p, m.o); u, v = kit.dot(d, m.X), kit.dot(d, m.Y)
            if v > y0 and abs(u) < lx: dy -= amt * (1 - (u / lx) ** 2) * min(1, (v - y0) / max(.01, rise - y0))
        g = min(1, max(0, y / .30)); g = g * g * (3 - 2 * g); w = wob * g; h = w * .32
        return (x + w * (S(2.1 * y + 1.3 * z + ph[0]) + .5 * S(4.7 * y - 2.2 * x + ph[1])) + h * S(11 * y + 8 * z + ph[6]) * S(7 * z + ph[7]), y + dy + w * .64 * (S(2.6 * x + ph[2]) + .5 * S(3.9 * z + 1.1 * x + ph[3])), z + w * (S(2.3 * y + 1.6 * x + ph[4]) + .5 * S(5.2 * x + ph[5])) + h * S(10 * y + 9 * x + ph[8]) * S(8 * x + ph[9]))
    return f
def board(f, P):
    """Door leaves move as one stiff board: the bend of the four corners, spread evenly, so that glass and panels stay in front of the leaf."""
    lo, hi = [min(p[i] for p in P) for i in range(3)], [max(p[i] for p in P) for i in range(3)]; a = 0 if hi[0] - lo[0] > hi[2] - lo[2] else 2; c = 2 - a; mid = (lo[c] + hi[c]) / 2; K = {}
    for i, u in enumerate((lo[a], hi[a])):
        for j, y in enumerate((lo[1], hi[1])): q = [0, y, 0]; q[a], q[c] = u, mid; K[i, j] = kit.sub(f(q), q)
    def g(p):
        u, v = (p[a] - lo[a]) / max(1e-6, hi[a] - lo[a]), (p[1] - lo[1]) / max(1e-6, hi[1] - lo[1]); return tuple(p[i] + (K[0, 0][i] * (1 - u) + K[1, 0][i] * u) * (1 - v) + (K[0, 1][i] * (1 - u) + K[1, 1][i] * u) * v for i in range(3))
    return g
def flat(P):
    """Window panes stay flat when the house bends: the room behind the glass would jump where two triangles of a bent pane meet."""
    n = len(P); m = [sum(p[i] for p in P) / n for i in range(3)]; N = [0, 0, 0]
    for a, b in zip(P, P[1:] + P[:1]):
        for i in range(3): N[i] += (a[(i + 1) % 3] - m[(i + 1) % 3]) * (b[(i + 2) % 3] - m[(i + 2) % 3]) - (a[(i + 2) % 3] - m[(i + 2) % 3]) * (b[(i + 1) % 3] - m[(i + 1) % 3])
    l = math.sqrt(sum(v * v for v in N)) or 1; N = [v / l for v in N]; return [tuple(p[i] - sum((p[j] - m[j]) * N[j] for j in range(3)) * N[i] for i in range(3)) for p in P]
LIT = (12, 5, 3)   # dirt, moss, wear of goods in a lit shop window: a mark for the loader (all other values are multiples of 17)
def shown(polys):
    """The goods in shop windows (made with solid=False, less than .17 in front of the picture of a shop room): the app lights them at night, or they would stand black before the bright room."""
    panes = []
    for q in polys:
        if q[1] == "shops" and len(q[2]) > 3:
            o, X, Y = q[2][0], kit.sub(q[2][1], q[2][0]), kit.sub(q[2][-1], q[2][0]); n = kit.norm(kit.cross(X, Y)); n = n if kit.dot(n, q[3][0]) > 0 else kit.mul(n, -1); panes.append((o, X, Y, n, kit.dot(X, X), kit.dot(Y, Y)))
    def f(q):
        if q[7] or q[1] in ("leaf", "cut", "shops", "windows"): return False
        m = [sum(p[i] for p in q[2]) / len(q[2]) for i in range(3)]
        for o, X, Y, n, xx, yy in panes:
            d = kit.sub(m, o)
            if 0 < kit.dot(d, n) < .17 and 0 < kit.dot(d, X) < xx and 0 < kit.dot(d, Y) < yy: return True
        return False
    return [q if not f(q) else (*q[:11], -1, *q[12:]) for q in polys]
def rays(n): return [((r := math.sqrt((i + .5) / n)) * math.cos(i * 2.39996), r * math.sin(i * 2.39996), math.sqrt(1 - r * r)) for i in range(n)]
def occlusion(tree, p, n, reach, R):
    nv = Vector(n); u = nv.cross(Vector((0, 1, 0)) if abs(n[1]) < .9 else Vector((1, 0, 0))).normalized(); v = nv.cross(u); o = Vector(p) + nv * .004; occ = 0
    for a, b, c in R:
        d = u * a + v * b + nv * c; q = o; left = reach
        for _ in range(3):
            hit, hn, idx, dist = tree.ray_cast(q, d, left)
            if hit is None: break
            if hn.dot(d) < 0: occ += (1 - (reach - left + dist) / reach) ** .8; break
            left -= dist + .002; q = hit + d * .002
            if left <= 0: break
    return occ / len(R)

# ---------- what nobody can see, and what is too small to matter ----------
MOVES = lambda k, n: bool(k.nodes[n].get("anim")) or n.startswith("door")
DIRS = [((r := math.sqrt(max(0, 1 - z * z))) * math.cos(i * 2.39996), r * math.sin(i * 2.39996), z) for i in range(52) for z in ((i + .35) / 52,)]
OUT14 = [Vector(q).normalized() for q in ((1, .02, 0), (-1, .02, 0), (0, .02, 1), (0, .02, -1), (1, .02, 1), (-1, .02, 1), (1, .02, -1), (-1, .02, -1), (0, 1, 0), (1, 1, 0), (-1, 1, 0), (0, 1, 1), (0, 1, -1), (.5, .3, 1))]
def unseen(k, polys, ground):
    """Leaves out faces that no camera outside the model can see: backs of boards on walls, what stands inside something else, undersides close to
    the ground. A face stays when from any of its test points a line reaches the open air, or a place where a camera could be. Moving parts always stay and hide nothing."""
    rng = lambda q: tuple(k.nodes[q[0]]["lv"]); fronts = {}; anyside = {}
    for r in {rng(q) for q in polys}:
        vs, fs = [], []
        for q in polys:
            lo, hi = rng(q)
            if not q[7] or q[1] in ("leaf", "cut") or lo > r[0] or hi < r[1] or MOVES(k, q[0]): continue
            b = len(vs); vs += q[2]; fs.append(tuple(range(b, b + len(q[2]))))
        fronts[r] = BVHTree.FromPolygons(vs, fs) if fs else None
    def outside(t, C, memo):
        key = tuple(round(c * 12) for c in C)
        if key not in memo: memo[key] = any(t.ray_cast(C, d, 40)[0] is None for d in OUT14)
        return memo[key]
    memo = {r: {} for r in fronts}; keep = []; X_ = random.Random(4)
    for q in polys:
        r = rng(q); t = fronts[r]
        if t is None or q[1] in ("leaf", "cut") or MOVES(k, q[0]): keep.append(q); continue
        P = [Vector(p) for p in q[2]]; n = len(P); nv = Vector((0, 0, 0))
        for a, b in zip(P[1:], P[2:]): nv += (a - P[0]).cross(b - P[0])
        area = nv.length / 2
        if area < 1e-9: continue   # a line
        nv.normalize(); m = sum(P, Vector((0, 0, 0))) / n; pts = [m] + [p + (m - p) * .05 for p in P] + [(a + b) / 2 + (m - (a + b) / 2) * .05 for a, b in zip(P, P[1:] + P[:1])]
        for _ in range(min(60, int(area / .006))): i = X_.randrange(1, n - 1); u, v = sorted((X_.random(), X_.random())); pts.append(P[0] * u + P[i] * (v - u) + P[i + 1] * (1 - v))
        ux = nv.cross(Vector((0, 1, 0)) if abs(nv.y) < .9 else Vector((1, 0, 0))).normalized(); vx = nv.cross(ux); D_ = [ux * a + vx * b + nv * c for a, b, c in DIRS]
        def sees(o):
            for d in D_:
                left = 40; at = o; go = 0; stop = False
                for _ in range(8):   # faces seen from behind are not drawn: look through them
                    hit, hn, idx, dist = t.ray_cast(at, d, left)
                    if hit is None: break
                    go += dist
                    if hn.dot(d) > 0: stop = True; break
                    at = hit + d * .0008; go += .0008; left -= dist + .0008
                if ground and d.y < 0:
                    g = (o.y - .10) / -d.y   # the camera is never lower than this
                    if g < go or not stop: go, stop = min(g, go) if stop else g, True
                if not stop: return True
                if go > .16 and outside(t, o + d * min(go - .03, .55), memo[r]): return True
            return False
        if any(sees(p + nv * .0004) for p in pts): keep.append(q)
    return keep
def trimmed(k, polys, limit, near=False):
    """Leaves out the smallest separate pieces (hinges, twigs, bottles ...) until no level has more triangles than `limit`.
    near: a piece that is too much at level 3 stays at the levels before it (its node gets a twin that ends there, "lv1~2")."""
    top = max(n["lv"][0] for n in k.nodes.values()); tri = lambda q: len(q[2]) - 2; count = lambda Q, L: sum(tri(q) for q in Q if k.nodes[q[0]]["lv"][0] <= L <= k.nodes[q[0]]["lv"][1])
    if max(count(polys, L) for L in range(1, top + 1)) <= limit: return polys
    par = list(range(len(polys)))
    def find(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    at = {}
    for i, q in enumerate(polys):
        for p in q[2]: key = (q[0], q[1], q[5], *(round(c * 2000) for c in p)); j = at.setdefault(key, i); a, b = find(i), find(j); par[a] = b
    G = {}
    for i in range(len(polys)): G.setdefault(find(i), []).append(i)
    def size(I):
        V = [p for i in I for p in polys[i][2]]; return sum((max(p[c] for p in V) - min(p[c] for p in V)) ** 2 for c in range(3)) ** .5 * (1.6 if polys[I[0]][1] == "leaf" else 1) + (9 if polys[I[0]][1] in ("windows", "shops", "boards") else 0)
    order = sorted((size(I), I) for I in G.values()); gone = set(); big = part = 0; polys = list(polys)
    for L in range(1, top + 1):
        n = count([q for i, q in enumerate(polys) if i not in gone], L)
        for z, I in order:
            if n <= limit: break
            lo, hi = k.nodes[polys[I[0]][0]]["lv"]
            if I[0] in gone or not lo <= L <= hi or (near and MOVES(k, polys[I[0]][0])): continue
            if near and lo < L:
                n0 = polys[I[0]][0]; twin = f"{n0}~{L - 1}"; k.nodes.setdefault(twin, dict(k.nodes[n0], lv=(lo, L - 1)))
                for i in I: polys[i] = (twin, *polys[i][1:])
                n -= sum(tri(polys[i]) for i in I); big = max(big, z); part += len(I); continue
            gone |= set(I); n -= sum(tri(polys[i]) for i in I); big = max(big, z)
        else:
            if n > limit: print(f"!! level {L}: still {n} triangles, limit {limit}")
    print(f"  small pieces left out for the limit of {limit}: {len(gone)} faces{f', and {part} at the higher levels' if part else ''}, up to {big:.2f} long", flush=True); return [q for i, q in enumerate(polys) if i not in gone]
LIMIT = {0: 20000, 1: 4000, 2: 700}   # triangles for near, middle and far, at every level of a building (near for small things: 4000)
def bake(k, a, lod):
    seed, reach = a["seed"], a["reach"]; f = bend(k, seed, k.wob); stiff = {n: board(f, [p for q in k.polys if q[0] == n for p in q[2]]) for n, d in k.nodes.items() if n.startswith("door") and any(q[0] == n for q in k.polys)}; polys = [(q[0], q[1], [stiff.get(q[0], f)(p) for p in q[2]], *q[3:]) for q in k.polys]; polys = [(q[0], q[1], flat(q[2]), *q[3:]) if q[1] in ("windows", "shops") else q for q in polys]; polys = shown(polys); whole = polys; polys = unseen(k, polys, a["ground"]); polys = trimmed(k, polys, 4000 if not lod and a["group"] == "small" else LIMIT[lod], not lod); print(f"  detail {lod}: {len(whole) - len(polys)} of {len(whole)} faces left out", flush=True); R = rays((30, 24, 20)[lod]); n3 = kit.noise3
    levels = sorted({n["lv"][0] for n in k.nodes.values()}); trees = {}
    for L in levels:
        vs, fs = [], []
        for q in whole:
            lo, hi = k.nodes[q[0]]["lv"]
            if not q[7] or not (lo <= L <= hi) or k.nodes[q[0]].get("anim", {}).get("k") == "spin": continue
            b = len(vs); vs += q[2]; fs.append(tuple(range(b, b + len(q[2]))))
        if a["ground"]: b = len(vs); vs += [(-9, 0, 9), (9, 0, 9), (9, 0, -9), (-9, 0, -9)]; fs.append((b, b + 1, b + 2, b + 3))
        trees[L] = BVHTree.FromPolygons(vs, fs) if vs else None
    cache = {}; out = {}; pal = []; q16 = lambda v: round(max(0, min(1, v)) * 15) * 17
    for node, surf, P, N, uv, color, ao, solid, wear, wind, fin, mo, di in polys:
        if color not in pal: pal.append(color)
        s = pal.index(color); lv = k.nodes[node]["lv"][0]; kind = KIND.get(surf, 0); part = out.setdefault((node, kind), dict(v={}, V=[], I=[])); lay = LAYERS[surf]["i"] if kind == 0 else 0
        if surf in SHEET: W, H = SHEET[surf]; T = [(u / W * 16384, v / H * 16384) for u, v in uv]
        else: m0, m1 = math.floor(min(u for u, _ in uv)), math.floor(min(v for _, v in uv)); T = [((u - m0) * 1024, -(v - m1) * 1024) for u, v in uv]
        ids = []
        for i, (p, n, t) in enumerate(zip(P, N, T)):
            if ao is None:
                key = (lv, tuple(round(c * 1024) for c in p), tuple(round(c * 12) for c in n))
                if key not in cache: cache[key] = max(.16, 1 - 1.05 * occlusion(trees[lv], p, n, reach, R) ** .90) if trees[lv] else 1
                A = cache[key]
            else: A = ao if isinstance(ao, (int, float)) else ao[i]
            if kind == 2: b3 = (0, 0, q16(wind[i]))
            else:
                x, y, z = p; ns = n3(x * 6, y * 6, z * 6, seed); dirt = max(0, 1 - y / .34) ** 1.6 * (.55 + .5 * ns) + (1 - A) * .30 + (.28 * max(0, n3(x * 17, y * 1.3, z * 17, 3)) if abs(n[1]) < .4 else 0); moss = 0
                if surf in MOSSY: up = min(1, max(0, n[1] + .15)); patch = .5 + .5 * n3(x * 2.6, y * 2.6, z * 2.6, seed + 9); moss = MOSSY[surf] * (up * (.20 + .80 * patch) * .72 + max(0, 1 - y / .20) * patch * .55 + (1 - A) * .22 * patch)
                b3 = (q16(dirt * di), q16(moss * mo), q16(wear[i]))
                if surf in ("art", "boards", "windows", "shops"): b3 = (q16(dirt * di * .5), 0, 0)
                if mo < 0: b3 = LIT
            vert = (tuple(round(c * POS) for c in p), tuple(round(c * 127) for c in n), (round(t[0]), round(t[1])), s, round(max(0, min(1, A)) * 63) * 4, lay + 32 * fin, *b3); j = part["v"].get(vert)
            if j is None: j = part["v"][vert] = len(part["V"]); part["V"].append(vert)
            ids.append(j)
        for i in range(1, len(ids) - 1):
            if len({ids[0], ids[i], ids[i + 1]}) == 3: part["I"] += [ids[0], ids[i], ids[i + 1]]
    for p in out.values():   # a small triangle can shrink to a line when it is rounded: its points must go too, or all later ones shift
        used = sorted(set(p["I"]))
        if len(used) < len(p["V"]): new = {o: i for i, o in enumerate(used)}; print(f"  {len(p['V']) - len(used)} unused points removed", flush=True); p["V"] = [p["V"][o] for o in used]; p["I"] = [new[i] for i in p["I"]]
    return out, pal

def planes16(a): a = np.asarray(a, np.int64); d = np.diff(a, prepend=0) & 0xffff; return (d & 255).astype(np.uint8).tobytes() + (d >> 8).astype(np.uint8).tobytes()
def pack(part):
    V = part["V"]; I = np.asarray(part["I"], np.int64).reshape(-1, 3); order = np.full(len(V), -1); nx = 0   # vertices in the order they are used: smaller files, faster drawing
    for i in I.ravel():
        if order[i] < 0: order[i] = nx; nx += 1
    inv = np.argsort(order); V = [V[i] for i in inv]; I = order[I].ravel(); b = b""
    for c in range(3): b += planes16([v[0][c] for v in V])
    n = np.array([v[1] for v in V], float); n /= np.maximum(1e-6, np.abs(n).sum(1, keepdims=True)); ox, oy, nz = n[:, 0], n[:, 1], n[:, 2]; fx = np.where(nz < 0, (1 - np.abs(oy)) * np.where(ox >= 0, 1, -1), ox); fy = np.where(nz < 0, (1 - np.abs(ox)) * np.where(oy >= 0, 1, -1), oy)
    b += np.round(fx * 127).astype(np.int8).tobytes() + np.round(fy * 127).astype(np.int8).tobytes()
    for c in range(2): b += planes16([v[2][c] for v in V])
    for c in range(3, 9): b += bytes(v[c] & 255 for v in V)
    return b + planes16(I)
def index():
    head = {f[:-5]: json.load(open(os.path.join(HEADS, f), encoding="utf-8")) for f in sorted(os.listdir(HEADS)) if f.endswith(".json")}; mf = os.path.join(HERE, "surfaces.json"); means = json.load(open(mf)) if os.path.exists(mf) else {}
    j = dict(surfaces=[dict(n=n, size=L["size"], hi=L.get("hi", 512), **({"tint": means.get(n, [.5, .5, .5])} if L.get("tint") else {}), **({k: 1 for k in ("drawn", "half") if L.get(k)})) for n, L in LAYERS.items()], models=head); t = json.dumps(j, separators=(",", ":"), ensure_ascii=False); open(os.path.join(OUT, "index.json"), "w", encoding="utf-8").write(t)
    size = lambda *e: sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT) if f.endswith(e)); n = size(".near.bin"); print(f"index: {len(head)} models, {len(t) // 1024} KB; middle and far {(size('.bin') - n) // 1024} KB, near {n // 1024} KB")

def build(a, steps=7000):
    global POS; POS = steps; t0 = time.time(); H = dict(w=a["w"], d=a["d"], parts=[], nodes=[], pal=[], tris=[]); names = []; blobs = {}; 
    if a["colors"]: H["colors"] = a["colors"]
    if a["kind"] != "building": H["kind"] = a["kind"]
    if steps != 7000: H["q"] = steps
    for lod in (0, 1, 2):
        k = kit.Kit(lod, a["seed"]); a["fn"](k); parts, pal = bake(k, a, lod); far = max(abs(c) for p in parts.values() for v in p["V"] for c in v[0])
        if lod and far > 32700: print("!!", a["id"], "level of detail", lod, "is much larger than the near shape")
        if lod == 0 and far > 30500: POS = int(POS * 30000 / far); print(f"!! {far / 7000:.2f} high or wide: more than 4.35, so this model is stored in larger steps ({POS} per unit)", flush=True); H["q"] = POS; k = kit.Kit(lod, a["seed"]); a["fn"](k); parts, pal = bake(k, a, lod)
        H["pal"].append(pal); blob = b""
        if lod == 0:
            names = list(k.nodes); H["nodes"] = [dict(n=n, **{q: v for q, v in d.items() if q != "pivot" or any(v)}) for n, d in k.nodes.items()]; blocked(a["id"], k); H["anchors"] = k.anchors; H["blocks"] = k.blocks; allp = [v[0] for p in parts.values() for v in p["V"]]; H["h"] = round(max(p[1] for p in allp) / POS, 3); H["r"] = round(max(math.hypot(*p) for p in allp) / POS, 3)
        for (node, kind), p in parts.items():
            if not p["I"]: continue
            if node not in names: names.append(node); H["nodes"].append(dict(n=node, lv=k.nodes[node]["lv"]))
            H["parts"].append([names.index(node), kind, lod, len(p["V"]), len(p["I"])]); blob += pack(p)
        blobs[lod] = blob
    top = max(n["lv"][0] for n in H["nodes"]); H["tris"] = [[sum(p[4] for p in H["parts"] if p[2] == lod and H["nodes"][p[0]]["lv"][0] <= L <= H["nodes"][p[0]]["lv"][1]) // 3 for lod in (0, 1, 2)] for L in range(1, 1 + top)]
    z = [gzip.compress(b, 9, mtime=0) for b in (blobs[1] + blobs[2], blobs[0])]
    if len(z[1]) > 180 * 1024 and POS == 7000: print(f"  near {len(z[1]) // 1024} KB: once more with 4000 steps per unit (.65 mm instead of .37)", flush=True); return build(a, 4000)
    open(os.path.join(OUT, a["id"] + ".bin"), "wb").write(z[0]); open(os.path.join(OUT, a["id"] + ".near.bin"), "wb").write(z[1]); H["kb"] = [round(len(b) / 1024) for b in z]
    json.dump(H, open(os.path.join(HEADS, a["id"] + ".json"), "w", encoding="utf-8"), separators=(",", ":"), ensure_ascii=False); print(f"  {a['id']:16s} triangles near/middle/far {H['tris']}  near {H['kb'][1]} KB, rest {H['kb'][0]} KB, height {H['h']}, {time.time() - t0:.0f} s", flush=True)
def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for f in sorted(os.listdir(HERE)):
        if f.startswith("models_") and f.endswith(".py"):
            try: importlib.import_module(f[:-3])
            except Exception as e:   # another designer's file may be half finished
                print(f"!! {f} left out: {e!r}")
    A = registry.ASSETS; want = [i for x in args for i in (list(A) if x == "all" else [i for i, a in A.items() if a["group"] == x[6:]] if x.startswith("group:") else [] if x == "index" else [x])]; bad = [i for i in want if i not in A]
    if bad or not args: print("unknown:", bad, "\nknown:", " ".join(A)); sys.exit(2)
    for i in want: build(A[i])
    index()
if __name__ == "__main__":
    try: main()
    except Exception:
        import traceback; traceback.print_exc(); sys.exit(1)
