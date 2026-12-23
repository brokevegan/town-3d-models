# Town people: does everything worn on the head sit where it should? Checks the FINISHED files in out/ exactly as the app
# puts them together (body shapes, face shapes, nose, hair pressed into the hat), for every head there is.
#   python design/blender/run.py design/blender/people/fit.py [part names …]        (none = all hats, glasses, beards, hairstyles)
# Things only ever touch in pairs (hat-skull, hat-hair, hat-glasses, glasses-face, beard-face, beard-glasses), so checking every pair
# on every head covers every combination of head × hairstyle × hat × glasses × beard × age.
# Prints a table, writes out/fit.json with the worst head for each pair. Lengths in body units: .01 = 3 mm.
import sys, os, json, zlib, struct, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from core import *
import base, head, importlib, core
TMP = tempfile.mkdtemp()
LIMITS = dict(sink=.012, rim=.115, poke=.010, share=.01, bridge=.035, temple=.045, lens=.0, beard_gap=.030, ear=.015, seat=.075, seat_max=.16, volume=.10)
LOOSE = {"cowboy", "sunhat", "bucket", "fedora", "wizard", "hood", "hijab"}
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def make(module):
    """On another computer there are no finished parts yet: builds them first."""
    if any(f.startswith("people-" + module) for f in (os.listdir(OUT) if os.path.isdir(OUT) else [])): return OUT
    B = base.load()
    for f in sorted(os.listdir(HERE)):
        if not f.endswith(".py") or f[:-3].split("_")[0] != module: continue
        M = importlib.import_module(f[:-3]); pk = Pack(f[:-3], B)
        for n, fn in M.PARTS.items():
            if OWNER.get(n, f[:-3]) != f[:-3]: continue
            for q in (1,): m = fn(B, q); pk.part(n, m[0], q, **{**m[1], "noao": True}) if m else None
        core.OUT = TMP; pk.write(); core.OUT = OUT
    return TMP
def read(module):
    D_ = make(module); P = {}
    for f in sorted(os.listdir(D_)):
        if not f.startswith("people-" + module) or not f.endswith(".bin") or f[7:-4].replace("-hi", "").split("_")[0] != module: continue
        p = os.path.join(D_, f)
        b = zlib.decompress(open(p, "rb").read()); n = struct.unpack("<I", b[4:8])[0]; h = json.loads(b[8:8 + n]); o = 8 + n
        for name, lv in h["parts"].items():
            for q, d in lv.items():
                a = lambda k, t, w, c: np.frombuffer(b, t, c * w, o + d[k]).reshape(c, w)
                e = dict(d, P=a("p", "<i2", 3, d["n"]) * 7.0 / 32767, I=a("i", "<u2", 3, d["t"]).astype(int), S=a("c", "u1", 3, d["n"])[:, 0], CI=a("ci", "<u2", 4, d["n"]).astype(int), CW=a("cw", "u1", 4, d["n"]) / 255.)
                r, t = np.zeros(d["t"], int), 0
                for s, c in d["seg"].items(): r[t:t + c] = {"updo": 1, "under": 2}.get(s, 0); t += c
                e["updo"], e["under"] = r == 1, r == 2; P.setdefault(name, {})[int(q)] = e
    return P
B = base.load(); H_ = read("headgear"); H_.update(read("hair")); N = head.NET
lv = lambda d: d.get(1) or d.get(0) or d.get(2)
AGES = {"woman": dict(fem=1), "man": dict(masc=1), "girl": dict(kid=1, fem=.25), "boy": dict(kid=1, masc=.1), "teen": dict(kid=.42, fem=.685), "old woman": dict(fem=1, elder=1), "old man": dict(masc=1, elder=1), "heavy man": dict(masc=1, heavy=1), "slim woman": dict(fem=1, slim=.8)}
X0 = head.X0; N0 = {k: round(float(head.moves("nose:" + k)[B.bridge][2]) * base.HEAD_K, 4) if "nose:" + k in head.ALL else 0. for k in head.NOSES}
T_ = [(f, s) for f, s in head.triangles(0)[0] if s in ("skin", "eye")]; inner = N.inner | N.tongue; tri_h = [f for f, s in T_ if not all(i in inner for i in f)]; FL = np.abs(head.moves("ears:flat")).max(axis=1); lobe = {i for i in N.ears if FL[i] > .012}; tri_ear = [f for f in tri_h if all(i in lobe for i in f)]; tri_h = [f for f in tri_h if not any(i in lobe for i in f)]; EAR_I = np.array(sorted(lobe))
def warp(mix):
    H = np.vstack([np.eye(3), np.zeros(3)])
    for k, v in mix.items(): H = H + v * (B.shapes[k]["H"] - np.vstack([np.eye(3), np.zeros(3)]))
    return lambda p: p @ H[:3] + H[3]
def face_pts(mix, face, more=()):
    """The head as figure.js `Face` draws it."""
    at_ = lambda X: X * base.HEAD_K + head.O; h0 = at_(X0); out = h0 + sum(v * (warp({k: 1})(at_(X0 + head.moves("who:" + k))) - h0) for k, v in mix.items()); H = np.eye(3) + sum(v * (B.shapes[k]["H"][:3] - np.eye(3)) for k, v in mix.items())
    return out + ((head.points([("face:" + face, 1)] + list(more)) - X0) * base.HEAD_K) @ H
def shift(e, mix, face, P=None):
    """A worn part on this head, the way figure.js `weave` moves it (everything here hangs on the head bone or the neck)."""
    P = e["P"] if P is None else P; X = P - (B.CP[e["CI"]] * e["CW"][..., None]).sum(axis=1); out = P.copy(); hb = BI["head"]
    for k, v in mix.items(): S = B.shapes[k]; out = out + v * (X @ S["A"][hb][:3] + (S["r"][e["CI"]] * e["CW"][..., None]).sum(axis=1))
    return out + (B.heads[face][e["CI"]] * e["CW"][..., None]).sum(axis=1) if face in B.heads else out
def press(P, L):
    if not L: return P
    d = P - B.SC; R = np.maximum(np.linalg.norm(d, axis=1), 1e-6); ph = np.arccos(np.clip(d[:, 1] / R, -1, 1)); a = (np.arctan2(d[:, 0], d[:, 2]) / (2 * math.pi) % 1) * L["t"]; b = np.clip(ph / L["max"] * (L["p"] - 1), 0, L["p"] - 1.001); i, j = np.floor(a).astype(int) % L["t"], np.floor(b).astype(int); u, v = a - np.floor(a), b - j; k = (i + 1) % L["t"]; r = np.array(L["r"]).reshape(L["p"], L["t"]); m = (r[j, i] * (1 - u) + r[j, k] * u) * (1 - v) + (r[j + 1, i] * (1 - u) + r[j + 1, k] * u) * v
    q = np.where((R > m) & (ph <= L["max"]), (m - .012 * (1 - m / R)) / R, 1); return B.SC + d * q[:, None]
tree = lambda P, I: BVHTree.FromPolygons([Vector(p) for p in P], [tuple(int(i) for i in t) for t in I])
def sd(t, P):
    out = np.zeros(len(P))
    for i, p in enumerate(P):
        q, n, k, d = t.find_nearest(Vector(p)); v = Vector(p); inside = (v - q).dot(n) < 0
        if inside: w = v - Vector((0, v.y if v.y < B.SC[1] + .2 else B.SC[1] + .2, B.SC[2])); h = t.ray_cast(v, w.normalized(), .6); inside = h[0] is not None      # at an edge the nearest face alone cannot tell: from inside, the way out meets the skin
        out[i] = -d if inside else d
    return out
def polar(P, c): d = P - c; r = np.linalg.norm(d, axis=1); return (np.arctan2(d[:, 0], d[:, 2]) / (2 * math.pi)) % 1, np.arccos(np.clip(d[:, 1] / np.maximum(r, 1e-9), -1, 1)), r
NT, NP = 48, 26; PH = np.linspace(.03, 2.35, NP)
def shell(t, c):
    """Outer distance of a hat from the middle of the skull per direction (0 = the hat does not reach there)."""
    M = np.zeros((NP, NT))
    for j, p in enumerate(PH):
        for i in range(NT):
            a = 2 * math.pi * i / NT; d = Vector((math.sin(p) * math.sin(a), math.cos(p), math.sin(p) * math.cos(a))); h = t.ray_cast(Vector(c) + d * 2.2, -d, 2.1); M[j, i] = 2.2 - h[3] if h[0] is not None else 0
    return M
def over(M, P, c):
    """How far points stick out of the shell (only where all four neighbours are covered)."""
    t, p, r = polar(P, c); a = t * NT; b = np.clip((p - PH[0]) / (PH[-1] - PH[0]) * (NP - 1), 0, NP - 1.001); i, j = np.floor(a).astype(int) % NT, np.floor(b).astype(int); k = (i + 1) % NT; u, v = a - np.floor(a), b - j; Q = np.stack([M[j, i], M[j, k], M[j + 1, i], M[j + 1, k]]); w = np.stack([(1 - u) * (1 - v), u * (1 - v), (1 - u) * v, u * v]); ok = (Q > 0).all(axis=0) & (p < PH[-1]); return np.where(ok, r - (Q * w).sum(axis=0), -1)
want = [n for n in H_ if not args or n in args]; kind = lambda k: [n for n in H_ if n.startswith(k + ":")]
hats, glasses, styles = kind("hat"), kind("glasses"), kind("style"); beards = kind("beard") + kind("moustache"); worst = {}
def note(pair, what, value, bad, where):
    """Keeps the worst value per pair and measure; bad = larger is worse and over the limit."""
    k = (pair, what); w = worst.get(k)
    if w is None or value > w[0]: worst[k] = [float(value), bool(bad), where, (w[3] if w else 0) + int(bad), (w[4] if w else 0) + 1]
    else: w[3] += int(bad); w[4] += 1; w[1] = w[1] or bool(bad)
count = 0
for who, mix in AGES.items():
    for face in head.FACE_SHAPES:
        at = f"{who}, {face}"; count += 1; c = warp(mix)(B.SC[None])[0]; F0 = face_pts(mix, face); FF = face_pts(mix, face, [("ears:flat", 1)]); skull = tree(FF, tri_h + tri_ear); ear = tree(F0, tri_ear); shells = {}
        for n in hats:
            e = lv(H_[n]); P = shift(e, mix, face); d = sd(skull, P); note(n + " on the skull", "sinks in", max(0, -d.min()), -d.min() > LIMITS["sink"], at); shells[n] = shell(tree(P, e["I"]), c)
            FE = FF if e.get("noears") else F0; o = over(shells[n], FE[EAR_I], c); note(n + " on the skull", "ear through the hat", float(np.sort(o)[-3]), np.sort(o)[-3] > LIMITS["ear"], at)
            t, ph, r = polar(P, c); g = [d[(np.floor(t * 12) == k)][np.argsort(-ph[np.floor(t * 12) == k])[:3]].min() for k in range(12) if (np.floor(t * 12) == k).sum() > 2]; gap = float(np.median(g))
            if n.split(":")[1] in LOOSE:      # the lowest points are the outer edge of a brim or hood; what counts is how close the hat comes to the head all round
                s12 = np.floor(t * 12); near = [d[s12 == k].min() for k in range(12) if (s12 == k).any()]; note(n + " on the skull", "brim or hood: gap at the seat (median)", float(np.median(near)), np.median(near) > LIMITS["seat"], at); note(n + " on the skull", "brim or hood: gap at the seat (widest side)", float(np.max(near)), np.max(near) > LIMITS["seat_max"], at)
            else: note(n + " on the skull", "gap at the rim (median)", gap, gap > LIMITS["rim"], at)
        for s in styles:
            e = lv(H_[s]); U = np.unique(e["I"][e["under"]]) if e["under"].any() else []
            if len(U): d = sd(skull, shift(e, mix, face)[U]); share = float((d < -.004).mean()); note(s + " on the skull", "under layer in the skin (share)", share, share > .02, at); Pu = shift(e, mix, face)[U]; up_ = d[polar(Pu, c)[1] < 1.35]; note(s + " on the skull", "volume above the ears stands off (top tenth)", float(np.percentile(up_, 90)), np.percentile(up_, 90) > LIMITS["volume"], at)
            keep = np.zeros(e["n"], bool); keep[e["I"][~e["updo"]].ravel()] = True
            for n in hats:
                P = shift(e, mix, face, press(e["P"], lv(H_[n]).get("limit")))[keep]; o = over(shells[n], P, c); share = float((o > LIMITS["poke"]).mean()); note(f"{s} under {n}", "hair through the hat (share)", share, share > LIMITS["share"], at)
        for g in glasses:
            e = lv(H_[g]); z0, z1 = B.mark["earL"][2] + .05, B.mark["bridge"][2] - .06; w = np.clip((e["P"][:, 2] - z0) / (z1 - z0), 0, 1); w = w * w * (3 - 2 * w); lens = e["S"] == SI["glass"]; front = e["P"][:, 2] > z1
            for nose, dz in N0.items():
                P = shift(e, mix, face, e["P"] + np.outer(w * dz, [0, 0, 1])); f = tree(face_pts(mix, face, [("nose:" + nose, 1), ("ears:flat", 1)]), tri_h + tri_ear); d = sd(f, P[front]); a2 = f"{at}, nose {nose}"; mid = np.abs(P[front][:, 0]) < .13
                note(g + " on the face", "frame sinks in", max(0, -d.min()), -d.min() > LIMITS["sink"], a2); note(g + " on the face", "gap at the bridge", float(d[mid].min()), d[mid].min() > LIMITS["bridge"], a2)
                if lens.any(): dl = sd(f, P[lens]); note(g + " on the face", "lens touches the eye", max(0, -dl.min()), -dl.min() > LIMITS["lens"], a2)
            arm = (e["P"][:, 2] < z1) & (np.abs(e["P"][:, 0]) > .15); d = sd(skull, P[arm]); note(g + " on the face", "arm sinks into the head", max(0, -np.percentile(d, 3)), -np.percentile(d, 3) > LIMITS["sink"], at); note(g + " on the face", "arm stands off (middle)", float(np.median(d)), np.median(d) > .10, at)
            back = np.argsort(P[:, 2])[:max(3, len(P) // 20)]; note(g + " on the face", "gap at the ear", float(min(ear.find_nearest(Vector(p))[3] for p in P[back])), min(ear.find_nearest(Vector(p))[3] for p in P[back]) > LIMITS["temple"], at)
            for n in hats: o = over(shells[n], P[front], c); hit = float(((o > -.03) & (o < .2)).mean()); note(f"{g} with {n}", "front inside the hat (share)", hit, hit > .02, at)
        for b in beards:
            e = lv(H_[b]); P = shift(e, mix, face); d = sd(skull, P); note(b + " on the face", "gap to the skin", float(np.percentile(d, 5)), np.percentile(d, 5) > LIMITS["beard_gap"], at)
    print("checked", who, flush=True)
if "why" in os.environ or 1:      # where do the worst points lie?
    for who, mix in (("mean", {}), ("man", AGES["man"]), ("old woman", AGES["old woman"]), ("heavy man", AGES["heavy man"])):
        FF = face_pts(mix, "long", [("nose:straight", 1)] + [("ears:flat", 1)]); sk = tree(FF, tri_h + tri_ear)
        for n in hats + glasses + styles:
            e = lv(H_[n]); P = shift(e, mix, "long"); d = sd(sk, P); k = np.argsort(d)[:4]
            if n in styles: U = np.unique(e["I"][e["under"]]); k = U[np.argsort(d[U])[:4]]
            print("   why", who, n, " | ".join(f"{d[i]:.3f} at {np.round(P[i], 2).tolist()}" for i in k))
rows = [(p, w, *v) for (p, w), v in worst.items()]; json.dump([dict(pair=r[0], what=r[1], worst=round(r[2], 4), failed=r[3], where=r[4], failures=r[5], heads=r[6]) for r in rows], open(os.path.join(OUT, "fit.json"), "w"), indent=1)
print(f"\n{count} heads, {sum(r[6] for r in rows)} checks, {sum(r[5] for r in rows)} failures"); by = {}
for r in rows: k = (r[0].split(" ")[0].split(":")[0] + " " + " ".join(x.split(":")[0] for x in r[0].split(" ")[1:]), r[1]); by.setdefault(k, []).append(r)
for (p, w), L in by.items(): m = max(L, key=lambda r: r[2]); print(f"  {p:24s} {w:30s} worst {m[2]:.3f}  ({m[0]}; {m[4]})  failures {sum(r[5] for r in L)} of {sum(r[6] for r in L)}")
for r in rows:
    if r[5]: print("  FAILS", r[0], "|", r[1], round(r[2], 3), "|", r[4], f"| {r[5]} heads")
