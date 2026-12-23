"""Packs the pictures of the shop cards (taken by pictures.mjs) into js/town/assets/rooms/pictures.webp.
   python design/blender/rooms/pictures.py FOLDER/pictures.png"""
import sys, pathlib
from PIL import Image
out = pathlib.Path(__file__).resolve().parents[3] / "js/town/assets/rooms/pictures.webp"
im = Image.open(sys.argv[1]).convert("RGBA"); assert im.width % 8 == 0
im.save(out, quality=84, alpha_quality=90, method=6); print(out.name, im.size, round(out.stat().st_size / 1024), "KB")
