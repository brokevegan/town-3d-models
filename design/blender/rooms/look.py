"""Pictures of the rooms and of single pieces, drawn on GitHub's machines (private; no browser starts on this computer).
  python design/blender/rooms/look.py NAME file.json
NAME: a short name of your own (a1, b7 ...). file.json (in your temporary folder): what to draw, for example
  [{"name": "sofa", "room": "wohnzimmer", "items": ["sofa"], "at": [0.3, 0.25, -0.7], "zoom": 2.6, "yaw": 0.6},
   {"name": "abend", "room": "wohnzimmer", "hour": 21, "floor": "parkett", "wall": "#BFE3C9", "old": true},
   {"name": "karten", "pictures": ["sofa", "buecherregal"]}]
room, items (none: the first piece for every place), hour (11 day, 21 evening), floor, wall, old (true: former models where a new one is missing),
yaw (.12 .. 1.45), pitch (.6), at (point the camera looks at), zoom (1 = as in the game), w, h (440 wide as on the phone, drawn twice as fine), dpr.
The pictures go to design/blender/rooms/shots/NAME-<name>.jpg; draw calls and triangles are printed (main picture and shadows together)."""
import glob, json, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
if len(sys.argv) != 3: sys.exit(__doc__)
name, src = sys.argv[1:]; J = json.load(open(src, encoding="utf-8")); web = os.path.join(ROOT, "design", "cloud", "web.py"); out = os.path.join(open(os.path.join(ROOT, "design", "cloud", "out-folder.txt"), encoding="utf-8").read().strip(), "web", "rooms-" + name, f"rooms-{name}.1")
if os.path.isdir(out): shutil.rmtree(out)
with tempfile.TemporaryDirectory() as t:
    for f in (os.path.join(HERE, "look.mjs"), os.path.join(ROOT, "design", "rooms-test.html")): shutil.copy(f, t)
    json.dump(J, open(os.path.join(t, "look.json"), "w")); c = subprocess.run([sys.executable, web, "run", "rooms-" + name, "--site", ROOT, os.path.join(t, "look.mjs")], cwd=ROOT).returncode
os.makedirs(os.path.join(HERE, "shots"), exist_ok=True)
for f in sorted(glob.glob(os.path.join(out, "*.jpg"))): to = os.path.join(HERE, "shots", f"{name}-{os.path.basename(f)}"); shutil.copy(f, to); print(to)
sys.exit(c)
