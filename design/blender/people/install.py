# Brings the finished people files from design/blender/people/out to the app (js/town/assets) and lists their sizes.
# Families that are spread over several files (hair, hair_long, hair_short …) are joined to one file the app loads.
# install.py --to FOLDER : writes them there instead of into the app (design/people59/pack.py does that, makes them small and brings them into the app).
# install.py clothes hair : only these families; the files of the others stay as they are (without names: all of them. Careful with the clips then: people-clips_rest.bin has to be in out/, or the calm standing is lost).
import json, os, shutil, struct, sys, zlib
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, "out"); JS = os.path.normpath(os.path.join(H, "..", "..", "..", "js", "town")); A = os.path.join(JS, "assets"); ONLY = sys.argv[1:]; total = 0
if "--to" in ONLY: i = ONLY.index("--to"); A = ONLY[i + 1]; del ONLY[i:i + 2]; os.makedirs(A, exist_ok=True)
OFFSETS = ("p", "nrm", "c", "i", "uv", "wi", "ww", "ci", "cw"); CLIP = ("q", "f", "h")
def read(f): b = zlib.decompress(open(f, "rb").read()); n = struct.unpack("<I", b[4:8])[0]; return json.loads(b[8:8 + n]), b[8 + n:]
def join(files):
    """Headers and numbers of several files as one; a later file wins when two define the same part."""
    head, data = None, bytearray()
    for f in files:
        h, d = read(f); data += b"\0" * (-len(data) % 4); o = len(data); data += d
        for lv in h.get("parts", {}).values():
            for e in lv.values(): e.update({k: e[k] + o for k in OFFSETS if k in e})
        for c in h.get("clips", {}).values(): c.update({k: c[k] + o for k in CLIP if k in c})
        if head is None: head = h; continue
        for k in ("parts", "clips"):
            twice = set(head.get(k, {})) & set(h.get(k, {}))
            if twice: print("  defined twice:", ", ".join(sorted(twice)))
            if k in h: head.setdefault(k, {}).update(h[k])
    j = json.dumps(head, separators=(",", ":")).encode(); j += b" " * (-(len(j) + 8) % 4); return zlib.compress(b"BPPL" + struct.pack("<I", len(j)) + j + bytes(data), 9)
done = {}
for f in sorted(x for x in os.listdir(O) if not ONLY or x.startswith("people-") and x[7:].replace("-hi", "").split(".")[0].split("_")[0] in ONLY):
    if f.startswith("people-") and f.endswith(".webp"): shutil.copy(os.path.join(O, f), os.path.join(A, f)); done[f] = 1
    if f.startswith("people-") and f.endswith(".bin"):
        m = f[7:-4]; hi = "-hi" if m.endswith("-hi") else ""; fam = m[:len(m) - len(hi)].split("_")[0]; done.setdefault(f"people-{fam}{hi}.bin", []).append(os.path.join(O, f))
for f, L in sorted(done.items()):
    p = os.path.join(A, f)
    if L != 1:
        z = open(L[0], "rb").read() if len(L) == 1 else join(sorted(L, key=len))
        if f == "people-clips.bin": # the app stands in the plain clip idle, without a word, when one of these is missing
            import re, sys; b = zlib.decompress(z); have = json.loads(b[8:8 + struct.unpack("<I", b[4:8])[0]])["clips"]; js = open(os.path.join(JS, "figure.js"), encoding="utf-8").read(); lack = sorted(set(re.findall(r'"(rest_\w+)"', js)) - set(have))
            if lack: sys.exit("people-clips.bin is NOT written: figure.js asks for " + ", ".join(lack) + ". Build clips_rest.py first (design/idle/hand2/HOW.md).")
        with open(p, "wb") as o: o.write(z)
    s = os.path.getsize(p); total += s; print(f"{s / 1024:7.0f} kB  {f}" + (f"  ({len(L)} files)" if L != 1 and len(L) > 1 else ""))
print(f"{total / 1024:7.0f} kB  together")
