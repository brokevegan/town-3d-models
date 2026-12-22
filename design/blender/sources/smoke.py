"""A quick look at the machine: Blender version, cores, memory, and whether a small Cycles bake works without a graphics card."""
import bpy, os, sys, time
print("Blender", bpy.app.version_string, "Python", sys.version.split()[0], "cores", os.cpu_count())
if os.path.exists("/proc/meminfo"): print(open("/proc/meminfo").readline().strip())
t = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = 16
bpy.ops.mesh.primitive_monkey_add(); o = bpy.context.object; bpy.ops.object.modifier_add(type="SUBSURF"); o.modifiers[0].levels = 2; bpy.ops.object.modifier_apply(modifier=o.modifiers[0].name)
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(); bpy.ops.object.mode_set(mode="OBJECT")
m = bpy.data.materials.new("m"); m.use_nodes = True; o.data.materials.append(m); im = bpy.data.images.new("ao", 512, 512); n = m.node_tree.nodes.new("ShaderNodeTexImage"); n.image = im; m.node_tree.nodes.active = n
bpy.ops.object.bake(type="AO", margin=4); out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "smoke.png"); im.filepath_raw = out; im.file_format = "PNG"; im.save(); print("bake done in %.1f s" % (time.time() - t))
