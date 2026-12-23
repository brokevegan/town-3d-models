"""The street world of the running game: takes models of the town kit (design/blender/town) at their middle and far level, and the
running game's own things (props.py, same kit), leaves out every face that a runner on the road can never see, and packs all
pieces into one small file.
  python design/blender/any.py --online design/blender/runner/world.py [piece ...]      without names: all pieces
writes design/blender/runner/out/world.bin (gzip) and world.json (list of the pieces). Lengths in the file are metres (1 kit unit = 2.6 m)."""
import sys, os, math, json, gzip, time, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); TOWN = os.path.join(HERE, "..", "town"); sys.path[:0] = [HERE, TOWN]
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import kit, registry, layout
import build as T
from textures_layout import LAYERS
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True); UNIT = 2.6
for f in sorted(os.listdir(TOWN)):
    if f.startswith("models_") and f.endswith(".py"):
        try: importlib.import_module(f[:-3])
        except Exception as e: print("!! left out", f, repr(e))
import props
MEAN = json.load(open(os.path.join(TOWN, "surfaces.json"))); NAMES = list(LAYERS)
SLOTS = {"wall": 1, "roof": 2, "door": 3, "leaf": 4}
# name: (model, level, view, which levels of detail). view: "side" stands beside the road with its front to it, "front" faces the runner, "all" everything stays
PIECES = {}
def piece(name, model=None, level=1, view="side", lods=(1, 2), **o): PIECES[name] = dict(model=model or name, level=level, view=view, lods=lods, **o)
for n in ("fachwerk", "wohnhaus", "wohnhaus2", "altbau", "stadtvilla", "baeckerei", "cafe", "gasthaus", "friseur", "sandwichladen", "buecherei", "eisdiele", "rathaus"): piece(n)
for n in ("laterne", "bank", "zaun", "blumenbeet", "blumenbeet4", "stein", "stein2", "stein3"): piece(n, view="all", lods=(1,))
for n in ("busch", "busch2", "busch3", "obstbaum"): piece(n, view="all", lods=(1,))
for n in ("baum", "baum2", "baum3", "baum4", "tanne", "tanne2", "tanne3"): piece(n, view="all", lods=(1, 2))
for n, o in props.LIST.items(): piece(n, **o)

def eyes(view):
    """Where the camera can be, seen from the piece (metres in the piece's own frame)."""
    if view == "hill": return [(-12 + a, -10 + b, 88) for a in (-4, 0, 4) for b in (0, 6, 13)]      # the castle: far below and to the left of it
    E = []
    for d in (.4, 1.5, 3, 5, 8, 12, 18, 28, 45, 80, 130):
        for c in (-1.1, 1.1):
            if view == "front": E += [(c - o, 3.05, d) for o in (0,)]
            else: E += [(s * d, 3.05, x + c) for s in (-1, 1) for x in (6.6, 8.6)]
    return E
def seen(view, P, tri):
    """True for the triangles that some camera place can see (nothing solid in between)."""
    E = [Vector(e) for e in eyes(view)]; tree = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(t) for t in tri]); ok = np.zeros(len(tri), bool)
    for i, t in enumerate(tri):
        a, b, c = (Vector(P[j]) for j in t); n = (b - a).cross(c - a); l = n.length
        if l < 1e-9: continue
        n /= l; spots = [a * u + b * v + c * w for u, v, w in ((.34, .33, .33), (.8, .1, .1), (.1, .8, .1), (.1, .1, .8))]
        for e in E:
            if n.dot(e - spots[0]) <= 0: continue
            for p in spots:
                d = e - p; L = d.length; d /= L; o = p + n * .004 + d * .004; hit = tree.ray_cast(o, d, L)[0]
                if hit is None: ok[i] = True; break
            if ok[i]: break
    return ok
def make(name, o, lod):
    a = registry.ASSETS[o["model"]]; T.POS = 7000; k = kit.Kit(lod, a["seed"]); a["fn"](k); parts, pal = T.bake(k, a, lod); cols = {**(a["colors"] or {}), **o.get("colors", {})}; geo = []
    lin = lambda h: [(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in kitrgb(h)]
    P, N, UV, C, AO, LK, SL, KIND = [], [], [], [], [], [], [], []; I = []
    for (node, kind), p in parts.items():
        lo, hi = k.nodes[node]["lv"]
        if not lo <= o["level"] <= hi or node.startswith("uhr"): continue
        b = len(P)
        for v in p["V"]:
            pos, n, uv, s, ao, lay, di, mo, we = v; nm, _, f = pal[s].partition("*"); f = math.prod(float(x) for x in f.split("*") if x); c = [x * f for x in lin(cols.get(nm, "#FFFFFF") if nm[0] != "#" else nm)]; L = lay & 31; nl = NAMES[L]
            if kind == 0 and LAYERS[nl].get("tint"): c = [x / m for x, m in zip(c, MEAN[nl])]
            if kind == 1: u, w = uv[0] / 16, uv[1] / 16; uv = (round(u * 1.5 * 8), round((1536 + (w - 896) * 1.5) * 8)); lay = 0    # the cut-out pictures sit on the leaf sheet (see sheets.py)
            if kind == 0 and nl == "art" and uv[1] < 608 * 16 + 8 and uv[0] < 912 * 16 + 8:    # a painted name board: the sheet "signs" has them larger (sheets.mjs), its number is 22
                px, py = uv[0] / 16, uv[1] / 16; cx, cy = int(min(911, max(0, px)) // 304), int(min(607, max(0, py)) // 76)
                if name != "x": i_ = cy * 3 + cx; uv = (round(((i_ % 2) * 256 + 1 + (px - cx * 304) / 304 * 254) * 32), round(((i_ // 2) * 42 + 1 + (py - cy * 76) / 76 * 40) * 32)); lay = 22 + (lay >> 5) * 32
            P.append([q / 7000 * UNIT for q in pos]); N.append(n); UV.append(uv); C.append([min(255, round(math.sqrt(max(0, x) / 2.5) * 255)) for x in c]); AO.append(ao); LK.append((lay if kind == 0 else 0, di, mo, we)); SL.append(SLOTS.get(nm, 0)); KIND.append(1 if kind else 0)
        t = np.asarray(p["I"], int).reshape(-1, 3) + b; I.append(t)
    return [np.array(x) for x in (P, N, UV, C, AO, LK, SL, KIND)], np.concatenate(I)
def kitrgb(h): h = h.lstrip("#"); return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
def pack(A, I, view):
    P, N, UV, C, AO, LK, SL, K = A; n0 = len(I)
    if view != "all":
        solid = K[I[:, 0]] == 0; S = I[solid]; ok = seen(view, P, S); I = np.concatenate([S[ok], I[~solid]])
    I = I[np.argsort(K[I[:, 0]], kind="stable")]; order = {}; 
    for i in I.ravel(): order.setdefault(int(i), len(order))
    J = np.array(list(order), int); I = np.array([order[int(i)] for i in I.ravel()]); ns = int((K[J][I[::3]] == 0).sum()) * 3
    q = 32000 / max(.01, float(np.abs(P[J]).max())); b = b"".join(T.planes16(np.round(P[J][:, c] * q).astype(int)) for c in range(3))
    n = N[J].astype(float); n /= np.maximum(1e-6, np.abs(n).sum(1, keepdims=True)); ox, oy, nz = n.T; fx = np.where(nz < 0, (1 - np.abs(oy)) * np.where(ox >= 0, 1, -1), ox); fy = np.where(nz < 0, (1 - np.abs(ox)) * np.where(oy >= 0, 1, -1), oy)
    b += np.round(fx * 127).astype(np.int8).tobytes() + np.round(fy * 127).astype(np.int8).tobytes() + b"".join(T.planes16(UV[J][:, c]) for c in range(2))
    for pl in (C[J][:, 0], C[J][:, 1], C[J][:, 2], AO[J], LK[J][:, 0], LK[J][:, 1], LK[J][:, 2], LK[J][:, 3], SL[J]): b += np.asarray(pl, np.uint8).tobytes()
    b += T.planes16(I); lo, hi = P[J].min(0), P[J].max(0); return b, dict(v=len(J), i=len(I), s=ns, q=round(q, 4), lo=[round(float(x), 3) for x in lo], hi=[round(float(x), 3) for x in hi]), n0
def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; H = {}; blob = b""; tot = [0, 0]
    for name, o in PIECES.items():
        if args and name not in args: continue
        if o["model"] not in registry.ASSETS: print("!! unknown", o["model"]); continue
        t = time.time(); H[name] = {"l": []}
        for lod in o["lods"]:
            A, I = make(name, o, lod); b, h, n0 = pack(A, I, o["view"]); h["at"] = len(blob); h["lod"] = lod; blob += b; H[name]["l"].append(h)
        a = registry.ASSETS[o["model"]]; H[name]["w"] = round(a["w"] * UNIT, 2); H[name]["d"] = round(a["d"] * UNIT, 2)
        col = {s: c for s, c in {**(a["colors"] or {}), **o.get("colors", {})}.items() if s in ("wall", "roof", "door")}
        if col: H[name]["c"] = col
        print(f"  {name:14s} {[(h['i'] // 3, h['v']) for h in H[name]['l']]} of {n0}, {len(gzip.compress(blob[H[name]['l'][0]['at']:], 9)) // 1024} KB, {time.time() - t:.1f} s", flush=True)
    z = gzip.compress(blob, 9, mtime=0); tag = "" if not args else "-part"; open(os.path.join(OUT, f"world{tag}.bin"), "wb").write(z); json.dump(H, open(os.path.join(OUT, f"world{tag}.json"), "w"), separators=(",", ":")); print("all:", len(z) // 1024, "KB,", len(H), "pieces")
try: main()
except Exception:
    import traceback; traceback.print_exc(); sys.exit(1)
