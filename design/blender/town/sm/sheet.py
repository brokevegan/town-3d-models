"""Puts the supermarket's pictures into the second sheet of boards (plain Python with Pillow; may be run again at any time):
  python design/blender/town/sm/sheet.py FOLDER      FOLDER/town-b2.webp is read and written (without FOLDER: js/town/assets)
upper.png: signs, posters and price cards, only where something is drawn (the signs of the farms stay as they are)
regal, kasse, obst, theke .png: the four rooms, lower half;  ...-d.png: how deep they are -> town-b2-d.webp (512 x 256)
Run it after art.py: art.py draws the sheet anew, without these pictures."""
import os, sys
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); ROOMS = {"regal": (0, 512), "kasse": (512, 512), "obst": (0, 768), "theke": (512, 768)}
def main(folder):
    f = os.path.join(folder, "town-b2.webp"); im = Image.open(f).convert("RGB"); assert im.size == (1024, 1024), im.size; before = im.copy()
    up = Image.open(os.path.join(H, "upper.png")).convert("RGBA"); im.paste(up.convert("RGB"), (0, 0), up.getchannel("A").point(lambda v: 255 if v > 127 else 0)); d = Image.new("RGB", (512, 256))
    for n, (x, y) in ROOMS.items(): im.paste(Image.open(os.path.join(H, n + ".png")).convert("RGB"), (x, y)); d.paste(Image.open(os.path.join(H, n + "-d.png")).convert("RGB").resize((256, 128), Image.BOX), (x // 2, (y - 512) // 2))
    if all(a == b for a, b in zip(im.resize((64, 64)).tobytes(), before.resize((64, 64)).tobytes())): print("already there: town-b2.webp stays as it is")
    else: im.save(f, quality=80, method=6)
    d.save(os.path.join(folder, "town-b2-d.webp"), quality=92, method=6); print({n: os.path.getsize(os.path.join(folder, n)) for n in ("town-b2.webp", "town-b2-d.webp")})
if __name__ == "__main__": main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(H, "..", "..", "..", "..", "js", "town", "assets"))
