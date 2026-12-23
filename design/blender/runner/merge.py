"""Puts single pieces that were built again (world.py NAME ... writes out/world-part.bin and .json) into out/world.bin and world.json.
  python design/blender/runner/merge.py        needs no Blender"""
import gzip, json, os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
def read(tag):
    H = json.load(open(os.path.join(OUT, f"world{tag}.json"))); blob = gzip.decompress(open(os.path.join(OUT, f"world{tag}.bin"), "rb").read())
    ends = sorted([l["at"] for p in H.values() for l in p["l"]] + [len(blob)]); return H, {(n, i): blob[l["at"]:ends[ends.index(l["at"]) + 1]] for n, p in H.items() for i, l in enumerate(p["l"])}
A, a = read(""); B, b = read("-part"); out = b""; old = len(gzip.compress(b"".join(a.values()), 9))
for n in B: A[n] = B[n]
for n, p in A.items():
    for i, l in enumerate(p["l"]): d = (b if n in B else a)[n, i]; l["at"] = len(out); out += d
z = gzip.compress(out, 9, mtime=0); open(os.path.join(OUT, "world.bin"), "wb").write(z); json.dump(A, open(os.path.join(OUT, "world.json"), "w"), separators=(",", ":"))
print("put in:", ", ".join(B), "| all:", len(A), "pieces,", old // 1024, "->", len(z) // 1024, "KB")
