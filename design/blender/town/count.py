"""Where the triangles of a model go.  python design/blender/run.py design/blender/town/count.py <id> [lod 0|1|2]"""
import sys, os, collections, traceback; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit, registry, importlib
for f in sorted(os.listdir(os.path.dirname(os.path.abspath(__file__)))):
    if f.startswith("models_") and f.endswith(".py"): importlib.import_module(f[:-3])
a = sys.argv[sys.argv.index("--") + 1:]; lod = int(a[1]) if len(a) > 1 else 0; C = collections.Counter(); D = collections.Counter(); depth = []
names = [n for n in dir(kit.Kit) if callable(getattr(kit.Kit, n)) and n not in ("poly", "at", "on", "part", "level", "having", "cell", "anchor", "anim") and not n.startswith("__")]
orig = kit.Kit.poly
def poly(k, pts, *r, **o):
    n = max(0, len(pts) - 2) * (2 if o.get("two") else 1); C[depth[0] if depth else "-"] += n; D[depth[-1] if depth else "-"] += n; return orig(k, pts, *r, **o)
kit.Kit.poly = poly
for n in names:
    if isinstance(kit.Kit.__dict__.get(n), staticmethod): continue
    def wrap(f, n):
        def g(k, *a, **o):
            depth.append(n)
            try: return f(k, *a, **o)
            finally: depth.pop()
        return g
    setattr(kit.Kit, n, wrap(getattr(kit.Kit, n), n))
k = kit.Kit(lod, registry.ASSETS[a[0]]["seed"]); registry.ASSETS[a[0]]["fn"](k); print("total", sum(C.values())); print("called by the model:", C.most_common(18)); print("made by:", D.most_common(12))
