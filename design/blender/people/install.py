# Copies finished people files from design/blender/people/out to the app (js/town/assets) and lists their sizes.
import os, shutil
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.normpath(os.path.join(H, "..", "..", "..", "js", "town", "assets")); n = 0
for f in sorted(os.listdir(os.path.join(H, "out"))):
    if f.startswith("people-") and f.endswith((".bin", ".webp")): shutil.copy(os.path.join(H, "out", f), os.path.join(A, f)); s = os.path.getsize(os.path.join(A, f)); n += s; print(f"{s / 1024:7.0f} kB  {f}")
print(f"{n / 1024:7.0f} kB  together")
