# Town people: quick pictures of parts without the app (Workbench, a few seconds).
#   python design/blender/run.py design/blender/people/show.py body                      the dress form, always in a plain body suit: front / three-quarter / side / back
#   python design/blender/run.py design/blender/people/show.py top:shirt bottom:jeans    parts of any module, worn
# options: q=1 level of detail, look=kid or look=fem,heavy shapes, near=head|torso|legs|hand|foot, pose=walk@0.25 a moment of a clip,
#          out=name (picture design/blender/people/out/<name>.png)
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import bpy, importlib
from core import *
COL = {"skin": (.80, .58, .46), "hair": (.20, .11, .07), "top": (.86, .84, .78), "top2": (.70, .30, .25), "bottom": (.16, .24, .38), "bottom2": (.12, .18, .30), "jacket": (.33, .40, .30), "jacket2": (.25, .30, .22), "shoes": (.30, .18, .11), "shoes2": (.20, .12, .08), "sole": (.88, .86, .82), "eye": (.95, .95, .95), "teeth": (.95, .93, .88), "maw": (.30, .08, .08), "lash": (.08, .06, .05), "metal": (.7, .7, .72), "steel": (.6, .62, .65), "gold": (.85, .65, .3), "straw": (.82, .68, .40), "white": (.95, .95, .93), "leather": (.40, .24, .14), "wood": (.55, .38, .22), "dark": (.12, .12, .13), "black": (.05, .05, .05), "apron": (.93, .92, .88), "hat": (.30, .30, .42), "neck": (.65, .25, .25), "bag": (.55, .45, .30), "glass": (.7, .8, .85), "frame": (.1, .1, .12), "button": (.9, .88, .82), "red": (.7, .1, .1), "green": (.2, .5, .2), "blue": (.2, .3, .6), "yellow": (.9, .7, .2), "cream": (.95, .9, .8)}
VIEW = {"body": ((0, 3.05, 0), 6.7), "head": ((0, 5.62, .05), 1.5), "torso": ((0, 4.0, 0), 2.9), "legs": ((0, 1.6, 0), 3.6), "hand": ((2.15, 3.03, .05), 1.0), "foot": ((.25, .3, .2), 1.4)}
def to_obj(m, name="part"):
    me = bpy.data.meshes.new(name); me.from_pydata([(p[0], -p[2], p[1]) for p in m.v], [], [list(f) for f in m.f]); me.validate(); ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); mats = {}
    for i, p in enumerate(me.polygons):
        sl = m.a[i][0] if i < len(m.a) else "skin"
        if sl not in mats: mt = bpy.data.materials.new(sl); mt.diffuse_color = (*COL.get(sl, (.6, .6, .6)), 1); mt.roughness = .6; me.materials.append(mt); mats[sl] = len(me.materials) - 1
        p.material_index = mats[sl]; p.use_smooth = True
    return ob
def render(m, path, near="body", views=(0, 35, 90, 180), size=(420, 760)):
    """One picture per direction, side by side (degrees round the figure; 0 = front)."""
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    to_obj(m); sc = bpy.context.scene; sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.cavity_type = "BOTH"; sh.show_shadows = False; sc.display.render_aa = "8"; sc.view_settings.view_transform = "Standard"
    c, h = VIEW[near]; w = size[0] if near in ("body",) else 560; hh = size[1] if near == "body" else 560; sc.render.resolution_x, sc.render.resolution_y = w, hh; cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.ortho_scale = h * max(1, w / hh) if hh >= w else h; co = bpy.data.objects.new("c", cam); bpy.context.collection.objects.link(co); sc.camera = co; ims = []
    from mathutils import Matrix
    for a in views:
        r = math.radians(a); el = math.radians(6 if near != "hand" else 30); d = V3(math.sin(r) * math.cos(el), math.sin(el), math.cos(r) * math.cos(el)); e = V3(*c) + d * 20; z = d; x = unit(np.cross(V3(0, 1, 0), z)); y = np.cross(z, x); B = lambda v: (v[0], -v[2], v[1]); M = Matrix([[*(B(x)[i], B(y)[i], B(z)[i], B(e)[i])] for i in range(3)] + [[0, 0, 0, 1]]); co.matrix_world = M
        sc.render.filepath = os.path.join(OUT, "_v.png"); sc.render.image_settings.file_format = "PNG"; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath); a_ = np.empty(w * hh * 4, "f4"); im.pixels.foreach_get(a_); ims.append(a_.reshape(hh, w, 4)); bpy.data.images.remove(im)
    os.remove(os.path.join(OUT, "_v.png")); A = np.concatenate(ims, axis=1); A[..., 3] = 1; im = bpy.data.images.new("o", A.shape[1], A.shape[0]); im.pixels.foreach_set(A.ravel()); im.filepath_raw = path; im.file_format = "PNG"; im.save(); print("picture", os.path.relpath(path))
def pose(m, spec):
    """spec: clip@moment (0..1)."""
    import rig, clips
    n, t = (spec.split("@") + ["0"])[:2]; c = clips.CLIPS[n]; L, hp, e = rig.solve(c["fn"](float(t))); G, X = rig.fk(L, hp); P = np.array(m.v); Wt = np.array(m.w); out = np.zeros_like(P)
    for i, b in enumerate(BONES): out += Wt[:, i:i + 1] * ((P - J[b]) @ G[b].T + X[b])
    m.v = list(out); return m
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; opt = dict(x.split("=", 1) for x in a if "=" in x); want = [x for x in a if "=" not in x]; import base
    B = base.load(); q = int(opt.get("q", 0)); hide = set(); add = []
    for name in want:
        if name == "body": continue
        for mod in sorted(f[:-3] for f in os.listdir(HERE) if f.endswith(".py") and f[:-3].split("_")[0] in ("clothes", "headgear", "hair", "props")):
            M = importlib.import_module(mod)
            if name in getattr(M, "PARTS", {}): m, kw = M.PARTS[name](B, q); add.append(m); hide |= set(kw.get("meta", {}).get("hide", ())); break
        else: print("unknown part", name)
    m = B.as_mesh([z for z in ZONES if z not in hide]); SUIT = ("collar", "chest", "belly", "hips", "uparmA", "uparmB", "thighA", "thighB", "shinA"); zones = [z for z in B.zone if z not in hide]
    m.a = [("dark", *a[1:]) if z in SUIT else a for a, z in zip(m.a, zones)]      # the body is always clothed, in every picture
    for i, f in enumerate(m.f):
        s = B.slot[f[0]]
        if s != "skin" and all(B.slot[j] != "skin" for j in f): m.a[i] = (s, *m.a[i][1:])
    for x in add: m.add(x); print("tris", sum(len(f) - 2 for f in x.f))
    if opt.get("look"): mix = {k: 1.0 for k in opt["look"].split(",")}; m.v = list(B.shaped(m.v, m.w, mix))
    if opt.get("pose"): pose(m, opt["pose"])
    render(m, os.path.join(OUT, opt.get("out", "show") + ".png"), opt.get("near", "body"))
