"""Fetches the free (CC0) source files listed in ci/sources.json into design/blender/src/ and checks every one by its checksum.
Nothing from the body package is run: only its data files (base mesh, shape targets, UV layers, mesh data, standard rigs) are unpacked."""
import concurrent.futures as cf, gzip, hashlib, io, json, os, re, sys, time, urllib.request, zipfile
L = json.load(open("ci/sources.json", encoding="utf-8")); PH = "design/blender/src/ph"; BODY = "design/blender/src/body"
HOSTS = r"https://(dl\.polyhaven\.org|([\w-]+\.)*blender\.org)/"
KEEP = re.compile(r"^data/(3dobjs/base\.obj|mesh_metadata/[^/]+|uv_layers/[^/]+|rigs/standard/[^/]+|targets/(macrodetails|head|face|forehead|cheek|cheeks|chin|ears|eyes|eyebrows|mouth|nose|neck|torso|arms|hands|legs|feet|hip|stomach|buttocks|asym|expression)/.+|targets/target\.json|README\.md|targets/README\.md)$")
def get(url):
    assert re.match(HOSTS, url), url
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "surface-fetch/1.0"}), timeout=60) as r:
                assert re.match(HOSTS, r.geturl()), r.geturl(); return r.read()
        except OSError:
            if i == 3: raise
            time.sleep(3 * (i + 1))
def surface(x):
    p = f"{PH}/{x['file']}"; assert re.fullmatch(r"[\w.-]+", x["file"])
    if os.path.exists(p) and hashlib.md5(open(p, "rb").read()).hexdigest() == x["md5"]: return 0
    b = get(x["url"]); assert hashlib.md5(b).hexdigest() == x["md5"], "wrong content: " + x["file"]; open(p, "wb").write(b); return 1
def body():
    if os.path.exists(BODY + "/complete"): return 0
    b = get(L["body"]["url"]); assert hashlib.sha256(b).hexdigest() == L["body"]["sha256"], "wrong body file"; n = 0; z = zipfile.ZipFile(io.BytesIO(b))
    for i in z.infolist():
        name = i.filename[5:]
        if i.is_dir() or not KEEP.match(i.filename) or ".." in name or not re.fullmatch(r"[\w./ +-]+", name): continue
        p = f"{BODY}/{name}"; os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "wb").write(z.read(i)); n += 1
    open(BODY + "/complete", "w").write(str(n)); return n
os.makedirs(PH, exist_ok=True); os.makedirs(BODY, exist_ok=True)
with cf.ThreadPoolExecutor(6) as ex: b = ex.submit(body); s = sum(ex.map(surface, L["surfaces"])); print(f"{s} surface files and {b.result()} body files fetched, all checked")
