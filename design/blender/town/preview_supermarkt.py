"""A quick look at a model without the app: rough pictures with Cycles (surfaces in their plain colours, leaves as green cards, no relief).
  python design/blender/any.py --online design/blender/town/preview_supermarkt.py supermarkt:1 supermarkt:3:2 street left back top      (id:level:detail, detail 0 near, 1 middle, 2 far; before build.py leaves out the smallest pieces)
Pictures: design/blender/town/sm/look/<id>-<level>.jpg. Only for shapes and the arrangement; the app decides how it really looks."""
import os, sys, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, kit, registry, layout, build
from paint import load, save
import models_supermarkt, models_core, models_shops
H = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(H, "sm"); LOOK = os.path.join(S, "look"); os.makedirs(LOOK, exist_ok=True); D = bpy.data
V = lambda p: (p[0], -p[2], p[1]); lin = lambda h: tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5))
CAM = dict(street=((1.45, .78, 3.7), (0, .78, 0), 50), front=((0, .9, 4.0), (0, .75, 0), 46), left=((-3.6, .95, 2.1), (0, .72, -.1), 42), right=((3.6, .95, 2.1), (0, .72, -.1), 42), back=((2.1, 1.05, -3.5), (0, .70, 0), 44), top=((3.2, 4.4, 4.1), (0, .45, 0), 32), door=((.45, .70, 1.95), (.14, .72, .3), 58), valley=((1.7, 2.1, 1.3), (.6, 1.2, .2), 34), carts=((-.85, .66, 1.95), (-1.0, .45, .3), 50), glass=((1.0, .62, 2.2), (.75, .45, .3), 48), roof=((.5, 2.1, 2.2), (.1, 1.55, 0), 40), fruit=((-.75, .75, 1.75), (-.72, .45, .3), 48))
FILL = dict(apfel="#B5432F", tomate="#B0392B", karotte="#D9752E", kartoffel="#A9885A", salat="#6E9C42", brot="#B27A3E", kaese="#D9A545", orange="#D98A33")
def sheet2():
    im = D.images.new("boards", 1024, 1024, alpha=False); px = np.ones((1024, 1024, 4), np.float32); px[..., :3] = (.65, .54, .38); up = load(os.path.join(S, "upper.png")); a = up[..., 3:]; px[:512, :, :3] = up[..., :3] * a + px[:512, :, :3] * (1 - a)
    for n, (x, y) in (("regal", (0, 512)), ("kasse", (512, 512)), ("obst", (0, 768)), ("theke", (512, 768))): px[y:y + 256, x:x + 512, :3] = load(os.path.join(S, n + ".png"))[..., :3]
    im.pixels.foreach_set(px[::-1].ravel()); im.pack(); return im
def material(key, img, night):
    surf, color, fin = key; m = D.materials.new("m"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; c, _, f = color.partition("*"); c = lin(c if c.startswith("#") else COLORS.get(c, "#888888")); c = tuple(min(1, v * float(f or 1)) for v in c); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = {0: .85, 1: .5, 2: .25, 3: .08}.get(fin, .4); b.inputs["Metallic"].default_value = .8 if surf == "metal" and fin > 3 else 0
    if surf == "boards":
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = img; nt.links.new(t.outputs[0], b.inputs["Base Color"]); room = fin == 3
        if room: nt.links.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.4 if night else .12
    if surf == "art" and color == "#FFF1C4": b.inputs["Emission Color"].default_value = (1, .85, .5, 1); b.inputs["Emission Strength"].default_value = 12 if night else .3
    if surf == "cut": b.inputs["Alpha"].default_value = .45
    return m
def scene(name, level, night, lod=0):
    global COLORS
    for c in (D.objects, D.meshes, D.materials, D.lights, D.cameras): [c.remove(o) for o in list(c)]
    a = registry.ASSETS[name]; COLORS = a["colors"] or {}; k = kit.Kit(lod, a["seed"]); a["fn"](k); f = build.bend(k, a["seed"], k.wob); G = {}; tris = {}
    for node, surf, P, N, uv, color, ao, solid, wear, wind, fin, mo, di in k.polys:
        lo, hi = k.nodes[node]["lv"]
        if not lo <= level <= hi: continue
        if surf == "leaf": P = [kit.lerp(P[i], P[(i + 1) % len(P)], .5) for i in range(len(P))]; uv = [(0, 0)] * len(P); color = "#6E8E4A"
        if surf == "art":
            for n, (x, y, w, h) in layout.B.items():
                if n.startswith("fill:") and x <= uv[0][0] <= x + w and y <= uv[0][1] <= y + h: color = FILL[n[5:]]
        g = G.setdefault((surf, color, fin), ([], [], [])); o = len(g[0]); g[0].extend(V(f(p)) for p in P); g[1].append(tuple(range(o, o + len(P)))); g[2].extend((u / 1024, 1 - v / 1024) for u, v in uv)
    img = sheet2()
    for key, (v, fs, uv) in G.items():
        me = D.meshes.new("m"); me.from_pydata(v, [], fs); L = me.uv_layers.new(); L.data.foreach_set("uv", [c for q in uv for c in q]); me.materials.append(material(key, img, night)); ob = D.objects.new("o", me); bpy.context.collection.objects.link(ob)
    me = D.meshes.new("g"); me.from_pydata([V(p) for p in ((-9, 0, 9), (9, 0, 9), (9, 0, -9), (-9, 0, -9))], [], [(0, 1, 2, 3)]); m = D.materials.new("g"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.16, .22, .07, 1); me.materials.append(m); bpy.context.collection.objects.link(D.objects.new("g", me))
    s = D.lights.new("s", "SUN"); s.energy = .05 if night else 3.6; s.angle = .02; s.color = (1, .93, .82); o = D.objects.new("s", s); o.rotation_euler = (math.radians(48), 0, math.radians(38)); bpy.context.collection.objects.link(o)
    w = D.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.03, .04, .08, 1) if night else (.55, .68, .85, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1; bpy.context.scene.world = w
    r = bpy.context.scene.render; r.engine = "CYCLES"; sc = bpy.context.scene; sc.cycles.device = "CPU"; sc.cycles.samples = 40; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.view_settings.view_transform = "Standard"; r.resolution_x, r.resolution_y = 800, 600; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"
def shoot(view):
    from mathutils import Vector
    p, t, fov = CAM[view]; c = D.cameras.new("c"); c.sensor_fit = "VERTICAL"; c.angle = math.radians(fov); o = D.objects.new("c", c); o.location = V(p); o.rotation_euler = (Vector(V(t)) - Vector(V(p))).to_track_quat("-Z", "Y").to_euler(); bpy.context.collection.objects.link(o); sc = bpy.context.scene; sc.camera = o; sc.render.filepath = os.path.join(LOOK, "one.png"); bpy.ops.render.render(write_still=True); return load(sc.render.filepath)[..., :3]
def main():
    a = sys.argv[sys.argv.index("--") + 1:]; views = [q for q in a if q.replace("night-", "") in CAM] or ["street", "left", "back", "top"]
    for s in [q for q in a if q.split(":")[0] in registry.ASSETS]:
        n, lv, lod = (s.split(":") + ["1", "0"])[:3] if s.count(":") else (s, "1", "0"); P = []; was = None
        for v in views:
            night = v.startswith("night-")
            if night != was: scene(n, int(lv), night, int(lod)); was = night
            P.append(shoot(v.replace("night-", "")))
        cols = 2 if len(P) > 1 else 1; P += [P[0] * 0] * (-len(P) % cols); save(os.path.join(LOOK, f"{n}-{lv}{('', '-mid', '-far')[int(lod)]}.jpg"), np.concatenate([np.concatenate(P[i:i + cols], 1) for i in range(0, len(P), cols)]), quality=88)
    if os.path.exists(os.path.join(LOOK, "one.png")): os.remove(os.path.join(LOOK, "one.png"))
if __name__ == "__main__":
    try: main()
    except Exception:
        import traceback; traceback.print_exc(); sys.exit(1)
