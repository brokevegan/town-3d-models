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

def _hand():
    """The left hand and lower forearm of the dress form and a function that closes it. Hand space: x along the fingers, y towards the thumb, z out of the palm; origin = wrist."""
    import base, rig
    B = base.load(); m = B.as_mesh(["hand", "forearmB"]); m.a = [a for f, a in zip(m.f, m.a) if m.v[f[0]][0] > 0]; m.f = [f for f in m.f if m.v[f[0]][0] > 0]; X = J["handL"]; HN = unit(V3(1, 1, 0)); hv = sorted({i for f in m.f for i in f}); at = {j: i for i, j in enumerate(hv)}; m.f = [tuple(at[i] for i in f) for f in m.f]; m.v = [m.v[i] for i in hv]; m.w = [m.w[i] for i in hv]; P = np.array(m.v); W_ = np.array(m.w)
    def posed(c, ix=None):
        c = c if isinstance(c, tuple) else (c, c, c * .6); ix = ix or (c[0] * .82, c[1] * .85); ax = rig.axis; z = (0, 0, 1)
        L = {"fingL": ax(z, -c[0] * 1.45), "tipL": ax(z, -c[1] * 1.5), "indxL": ax(z, -ix[0] * 1.45), "indtL": ax(z, -ix[1] * 1.5), "thumbL": ax(AD, -c[2] * .5) @ ax(z, -c[2] * .6) @ ax(HN, c[2] * .55)}
        G, Y = rig.fk(L, V3(0, 0, 0)); out = np.zeros_like(P)
        for i, b in enumerate(BONES): out += W_[:, i:i + 1] * ((P - J[b]) @ G[b].T + Y[b])
        return np.stack([(out - X) @ AD, out[:, 2], (out - X) @ PN], axis=1)
    return m, W_, posed

def _measure(a):
    """Finds, for rods of several sizes, where they lie in the closed hand and how far the fingers close."""
    import rig
    m, W_, posed = _hand(); g = lambda *b: W_[:, [BI[k + "L"] for k in b]].sum(axis=1) > .6; TIP, FI, IT, IX, TH = g("tip"), g("fing", "tip"), g("indt"), g("indx", "indt"), g("thumb"); PALM = ~(FI | IX | TH); res = {}
    for r in (.012, .030, .045, .060, .085, .11, .14, .17):
        best = (9, None)
        for cf in np.arange(.2, 1.15, .1):
            for ct in np.arange(.2, 1.35, .1):
                q = posed((cf, ct, .6)); inn = np.abs(q[:, 1]) < .16
                for x in np.arange(.16, .44, .02):
                    for z in np.arange(.05 + r, .14 + r, .015):
                        d = np.hypot(q[:, 0] - x, q[:, 2] - z) - r; pen = max(0, -(d[inn & ~TH].min()) - .006); tip = d[TIP]; e = pen * 6 + abs(d[PALM & inn].min()) + abs(d[TIP].min()) + max(0, np.median(tip) - .05) + .5 * abs(d[FI & ~TIP].min()) + .2 * abs(x - .27)
                        if e < best[0]: best = (e, (round(float(cf), 2), round(float(ct), 2), round(float(x), 3), round(float(z), 3)))
        cf, ct, x, z = best[1]; th = (9, None); ib = (9, None)
        for c in np.arange(0, 2.6, .1): d = np.hypot(posed((cf, ct, c))[TH][:, 0] - x, posed((cf, ct, c))[TH][:, 2] - z) - r; e = max(0, -d.min() - .004) * 6 + abs(d.min()) + max(0, np.median(d)); th = min(th, (e, round(float(c), 2)))
        for i0 in np.arange(.1, 1.2, .1):
            for i1 in np.arange(.1, 1.3, .1): q = posed((cf, ct, 0), (i0, i1)); d = np.hypot(q[:, 0] - x, q[:, 2] - z) - r; e = max(0, -d[IX].min() - .005) * 6 + abs(d[IT].min()) + max(0, np.median(d[IT]) - .03); ib = min(ib, (e, (round(float(i0), 2), round(float(i1), 2))))
        res[r] = ((cf, ct, th[1]), ib[1], (x, z)); print("rod r=%.3f: curl %s index %s rod at along %.3f, out of the palm %.3f   errors %.3f %.3f %.3f" % (r, res[r][0], res[r][1], x, z, best[0], th[0], ib[0]))
    for c in ((-.1, -.05, .1), (-.2, -.1, 0), (-.3, -.15, -.2), (-.35, -.25, -.3)):
        q = posed(c); t = BVHTree.FromPolygons([Vector(p) for p in q], [list(f) for f in m.f]); print("flat", c, [[round(h[0].z, 3) if (h := t.ray_cast(Vector((x, y, .8)), Vector((0, 0, -1)), 2))[0] is not None else None for y in (-.12, -.06, 0, .06, .12)] for x in (.05, .15, .25, .35, .45, .55, .62)], "thumb", np.round(q[TH].max(axis=0), 3))
    out = Mesh()
    for i, r in enumerate((.012, .045, .085, .14, 0)):
        c, ix, at = res[r] if r else ((-.3, -.15, -.2), None, None)
        for k, turn in enumerate((np.eye(3), rig.rx(-1.2), rig.rx(math.pi / 2), rig.ry(math.pi), rig.ry(math.pi / 2))):
            h = Mesh(); h.v = [turn @ (p - V3(.35, 0, .05)) + V3(i * .95, -k * .95, 0) for p in posed(c, ix)]; h.f, h.a, h.w = list(m.f), list(m.a), list(m.w); out.add(h)
            if at: tb = tube([V3(at[0], -.3, at[1]), V3(at[0], .3, at[1])], r, 16, slot="red"); tb.v = [turn @ (p - V3(.35, 0, .05)) + V3(i * .95, -k * .95, 0) for p in tb.v]; out.add(tb)
    _render(out, os.path.join(OUT, "props-hand.jpg"), {"skin": "#E0A888", "red": "#C93A3A"}, (1.9, -1.9, 0), 4.9, up=0)

if __name__ == "__main__":
    print = __import__('functools').partial(print, flush=True); a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]; {"measure": _measure}[a[0]](a[1:])
