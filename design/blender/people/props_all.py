# Town people: the things they hold and carry.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from props import *
AD, PN = ARM_DIR, -unit(V3(1, 1, 0))      # left hand at rest: towards the fingertips, out of the palm

def _render(m, path, cols, centre, width, size=(1400, 1400), spp=24, up=8):
    """A picture of a mesh (front view, a little from above) with Blender's own renderer on the processor. cols: slot -> "#rrggbb" or (colour, roughness, metal)."""
    import bpy
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    m.orient(); N = m.normals(); me = bpy.data.meshes.new("m"); me.from_pydata([(p[0], -p[2], p[1]) for p in m.v], [], [list(f) for f in m.f]); ob = bpy.data.objects.new("m", me); bpy.context.collection.objects.link(ob); mats = {}; lin = lambda c: (c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)
    for i, q in enumerate(me.polygons):
        sl, tone, _ = m.a[i]; k = (sl, round(tone, 1))
        if k not in mats:
            c = cols.get(sl, "#B0A090"); c = c if isinstance(c, tuple) else (c, .6, 0); mt = bpy.data.materials.new(str(k)); mt.use_nodes = True; b = mt.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*[lin(int(c[0][j:j + 2], 16) / 255) * min(1.2, .45 + .55 * tone) for j in (1, 3, 5)], 1); b.inputs["Roughness"].default_value = c[1]; b.inputs["Metallic"].default_value = c[2]; me.materials.append(mt); mats[k] = len(me.materials) - 1
        q.material_index = mats[k]; q.use_smooth = True
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = spp; sc.cycles.max_bounces = 3; sc.cycles.use_denoising = False; sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y = size; sc.render.resolution_percentage = 100
    w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.62, .70, .80, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .75; sc.world = w
    L = bpy.data.lights.new("s", "SUN"); L.energy = 2.6; L.angle = .05; lo = bpy.data.objects.new("s", L); lo.rotation_euler = (math.radians(48), 0, math.radians(35)); bpy.context.collection.objects.link(lo)
    cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.ortho_scale = width; co = bpy.data.objects.new("c", cam); bpy.context.collection.objects.link(co); sc.camera = co; e = math.radians(up); co.location = (centre[0], -centre[2] - 30 * math.cos(e), centre[1] + 30 * math.sin(e)); co.rotation_euler = (math.pi / 2 - e, 0, 0)
    sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 90; sc.render.filepath = path; bpy.ops.render.render(write_still=True); print("picture", os.path.relpath(path), flush=True)

def _measure(a):
    import base, rig, bpy
    B = base.load(); ids = [i for i, z in enumerate(B.zone) if z in ("hand", "forearmB") and B.C[i][0] > 0]; m = B.as_mesh(["hand", "forearmB"]); m.f = [f for f in m.f if m.v[f[0]][0] > 0]; m.a = m.a[:len(m.f)]; X = J["handL"]
    def posed(c, ix=None):
        c = c if isinstance(c, tuple) else (c, c, c * .6); ix = ix or (c[0] * .82, c[1] * .85); ax = rig.axis; z = (0, 0, 1)
        L = {"fingL": ax(z, -c[0] * 1.45), "tipL": ax(z, -c[1] * 1.5), "indxL": ax(z, -ix[0] * 1.45), "indtL": ax(z, -ix[1] * 1.5), "thumbL": ax(AD, -c[2] * .5) @ ax(z, -c[2] * .6) @ ax(HN, c[2] * .55)}
        G, Y = rig.fk(L, V3(0, 0, 0)); P = np.array(m.v); W_ = np.array(m.w); out = np.zeros_like(P)
        for i, b in enumerate(BONES): out += W_[:, i:i + 1] * ((P - J[b]) @ G[b].T + Y[b])
        return np.stack([(out - X) @ AD, out[:, 2], (out - X) @ PN], axis=1)
    HN = unit(V3(1, 1, 0)); hv = sorted({i for f in m.f for i in f})
    r = posed(0.0)[hv]; print("open hand: along %.3f..%.3f  thumb side %.3f..%.3f  palm %.3f..%.3f" % (r[:, 0].min(), r[:, 0].max(), r[:, 1].min(), r[:, 1].max(), r[:, 2].min(), r[:, 2].max()))
    for b in ("fingL", "tipL", "indxL", "indtL", "thumbL"): d = J[b] - X; print(b, np.round([d @ AD, d[2], d @ PN], 3))
    for c in (.0, .2, .3, .4, .5, .6, .7, .8, .9, 1.0, 1.1):
        q = posed((c, c, .5)); t = BVHTree.FromPolygons([Vector(p) for p in q], [list(f) for f in m.f]); best = (0, None)
        for x in np.arange(.15, .62, .015):
            for z in np.arange(.03, .42, .015):
                d = min(t.find_nearest(Vector((x, y, z)))[3] for y in (-.10, -.04, .02)); hit = [t.ray_cast(Vector((x, -.03, z)), Vector(v), .5)[3] for v in ((0, 0, -1), (1, 0, 0), (0, 0, 1))]
                if hit[0] is None or hit[1] is None: continue
                if t.ray_cast(Vector((x, -.03, z)), Vector((1, 0, 0)), .6)[1].x > 0: continue
                if d > best[0]: best = (d, (round(x, 3), round(z, 3)))
        s = q[hv]; mid = s[(s[:, 1] > -.09) & (s[:, 1] < .02)]; print("curl %.1f  room for a rod r=%.3f at along %s, palm depth %s   knuckle line reaches %.3f, palm out %.3f" % (c, best[0], *(best[1] or ("-", "-")), mid[:, 0].max(), mid[:, 2].max()))
    # palm surface height along the open hand
    q = posed((.1, .1, .2)); t = BVHTree.FromPolygons([Vector(p) for p in q], [list(f) for f in m.f])
    for x in (.05, .15, .25, .35, .45, .55, .65): print("palm at", x, [round(h[0].z, 3) if (h := t.ray_cast(Vector((x, y, .8)), Vector((0, 0, -1)), 2))[0] is not None else None for y in (-.14, -.07, 0, .07, .14)])
    ims = []
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    out = Mesh()
    for i, (c, r_, at) in enumerate((((.0, .0, .0), 0, None), ((.35, .35, .3), .13, (.36, .22)), ((.6, .6, .5), .08, (.36, .15)), ((.85, .85, .6), .05, (.36, .12)), ((1.0, 1.0, .7), .045, (.36, .11)))):
        for k, turn in enumerate((np.eye(3), rig.rx(-1.2), rig.rx(math.pi / 2), rig.ry(math.pi) )):
            h = Mesh(); h.v = [turn @ (p - V3(.35, 0, .05)) + V3(i * .95, -k * .95, 0) for p in posed(c)]; h.f, h.a, h.w = list(m.f), list(m.a), list(m.w); out.add(h)
            if at: tb = tube([V3(at[0], -.35, at[1]), V3(at[0], .35, at[1])], r_, 10, slot="red"); tb.v = [turn @ (p - V3(.35, 0, .05)) + V3(i * .95, -k * .95, 0) for p in tb.v]; out.add(tb)
    _render(out, os.path.join(OUT, "props-hand.jpg"), {"skin": "#E0A888", "red": "#C93A3A"}, (1.9, -1.4, 0), 4.9, up=0)

if __name__ == "__main__":
    print = __import__('functools').partial(print, flush=True); a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]; {"measure": _measure}[a[0]](a[1:])
