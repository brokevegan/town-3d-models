# The smallest possible job: shows that sending, running and keeping a result work (python design/cloud/cloud.py run ping-1 design/blender/sources/ping.py).
import bpy, sys
print("Blender", bpy.app.version_string, sys.argv[sys.argv.index("--") + 1:])
