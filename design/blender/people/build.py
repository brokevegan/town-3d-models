# Town people: builds the files the app loads, one module at a time, so that a change to one part file costs only that part.
#   python design/blender/run.py design/blender/people/build.py body|hair|headgear|clothes|props [part names …]
#   python design/blender/run.py design/blender/people/build.py clips        (no Blender features needed)
# With part names (top:shirt …) only these are rebuilt and the rest comes from the cache out/<module>.cache.
# Results: out/people-<module>.bin and out/people-<module>-hi.bin; `python design/blender/people/install.py` copies them to the app.
import sys, os, time, pickle, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from core import *
T0 = time.time(); args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]; what, only = (args or ["body"])[0], args[1:]

OFFSETS = ("p", "nrm", "c", "i", "uv", "wi", "ww", "ci", "cw")
def build_parts(module):
    """Every part and level is packed on its own and kept in the cache as numbers, then all are joined."""
    import base
    M = importlib.import_module(module); B = base.load(); cf = os.path.join(OUT, module + ".cache"); done = pickle.load(open(cf, "rb")) if os.path.exists(cf) and only else {}; made = {}
    for name, fn in M.PARTS.items():
        if only and name in done and name not in only: made[name] = done[name]; continue
        t = time.time(); made[name] = {}
        for q in range(4):
            r = fn(B, q)
            if r: one = Pack(module, B); one.part(name, r[0], q, **r[1]); made[name][q] = (one.parts[int(q == 0)][name][q], bytes(one.buf[int(q == 0)]))
        print(f"  {name}: {' / '.join(str(d['t']) for d, _ in made[name].values())} triangles, {time.time() - t:.1f} s", flush=True); done[name] = made[name]; pickle.dump(done, open(cf, "wb"))
    pk = Pack(module, B)
    for name, lv in made.items():
        for q, (d, buf) in lv.items(): hi = int(q == 0); o = pk.put(np.frombuffer(buf, "u1"), hi); pk.parts[hi].setdefault(name, {})[q] = {k: v + o if k in OFFSETS else v for k, v in d.items()}
    pk.extra.update(getattr(M, "EXTRA", {})); print("written kB", [round(x / 1024) for x in pk.write()])

def build_body():
    """Skeleton, shapes, the skin and the head. The face net keeps its own full list of points, because faces and expressions move them."""
    import base, head, body
    B = base.load(); pk = Pack("body", B); r4 = lambda a: [round(float(x), 4) for x in np.ravel(a)]
    pk.extra.update(bones=BONES, parent=[BONES.index(PARENT[b]) if PARENT[b] else -1 for b in BONES], joints=[r4(J[b]) for b in BONES], slots=[[k, MICRO.index(v[0]), v[1], v[2]] for k, v in SLOT.items()], micro=MICRO_SIZE, sheets=[SHEET_BOX[k] for k in SHEETS], zones=ZONES, scale=7.0, headAt=[HEAD_K_ := base.HEAD_K, CHIN, -.015], skull=r4(B.SC))
    pk.extra["shapes"] = {k: dict(A=pk.put(np.array(S["A"], "<f4")), r=pk.put(np.array(S["r"], "<f4")), j=r4(S["j"]), H=r4(S["H"])) for k, S in B.shapes.items()}; pk.extra["cps"] = len(B.cp)
    pk.extra["heads"] = {k: pk.put(np.array(D, "<f4")) for k, D in B.heads.items()}
    # skin below the head, reduced where nothing bends
    full = B.as_mesh([z for z in ZONES if z not in ("head", "hand", "foot")]); used = sorted({i for f in full.f for i in f}); at = {j: i for i, j in enumerate(used)}; m = Mesh(); m.v = [full.v[i] for i in used]; m.w = [full.w[i] for i in used]; m.f = [tuple(at[i] for i in f) for f in full.f]; m.a = full.a
    import sdf
    for q, n in enumerate((5200, 2000, 640, 170)):
        s = sdf.reduce(m, n); s.add(body.hand(q)).add(body.barefoot(q)); C = [np.mean([s.v[i] for i in f], axis=0) for f in s.f]; rg = [base.region(int(np.argmax(np.sum([s.w[i] for i in f], axis=0)))) for f in s.f]; zn = [base.zone_of(c, r) for c, r in zip(C, rg)]; s.a = [("skin", 1.0, r) for r in rg]; pk.part("skin", s, q, uv=body.cloth_uv, zone=[z if z != "head" else "neck" for z in zn]); print("  skin", q, len(s.f), flush=True)
    # the face
    X0 = head.places({}); uv = head.net_uv(); tri, slot = [], []
    for f, sl, r in head.NET.faces:
        for i in range(1, len(f) - 1): tri.append((f[0], f[i], f[i + 1])); slot.append(SI[sl])
    ids = lambda pre, k=None: [i for i, kd in enumerate(head.NET.kind) if kd[0] == pre and (k is None or kd[1] == k)]; q = lambda a: np.clip(np.round(np.asarray(a) / 1.6 * 32767), -32768, 32767).astype("<i2")
    fx = dict(n=len(X0), p=pk.put(q(X0)), uv=pk.put(np.array(uv, "<f4")), t=len(tri), i=pk.put(np.array(tri, "<u2")), s=pk.put(np.array(slot, "u1")), sets={})
    for grp, sets in (("face", head.FACE_SHAPES), ("nose", head.NOSES), ("eyes", head.EYES), ("mouth", head.MOUTHS), ("who", head.WHO), ("x", head.FACES)):
        for k, P in sets.items():
            if not P: continue
            D = head.places(P) - X0; live = np.where(np.abs(D).max(axis=1) > 4e-4)[0]; top = max(float(np.abs(D).max()), 1e-6); fx["sets"][grp + ":" + k] = [len(live), round(top, 5), pk.put(live.astype("<u2")), pk.put(np.round(D[live] / top * 127).astype("i1"))]
    fx["lids"] = [[ids(e, k) for k in range(7)] for e in ("eL", "eR")]; fx["balls"] = [ids("bL"), ids("bR")]; fx["lips"] = [ids("m", k) for k in range(8)]; fx["teeth"] = [ids("tu"), ids("tl")]; fx["ballR"] = [head.BASE["ball"], head.BASE["eye_x"], head.BASE["eye_y"], head.BASE["ball_z"]]; fx["open"] = {k: round((P.get("eye_up", b_["eye_up"]) + .8 * P.get("eye_lo", b_["eye_lo"])) / (1.8 * .0305), 3) for b_ in (head.BASE,) for k, P in head.EYES.items()}; fx["bridge"] = {k: round(float(head.places(P)[head.NET.id[("g", head.RW[.488], head.C0)]][2] - X0[head.NET.id[("g", head.RW[.488], head.C0)]][2]) * base.HEAD_K, 4) for k, P in head.NOSES.items()}; pk.extra["mark"] = {k: r4(v) for k, v in B.mark.items()}; pk.extra["face"] = fx
    put = lambda p: base.head_at(p - V3(0, CHIN, 0))
    for k in ("normal", "small", "big", "long"):
        for lv in range(3): e = head.ear(lv, "ear" if k == "normal" else k); e.v = [put(p) for p in e.v]; e.bone("head"); pk.part("ears:" + k, e, lv, uv=lambda p, a, c: (p[2] * .3, p[1] * .3))
    for lv in (2, 3): h, fu = head.far_head(lv); P = list(h.v); h.v = [put(p) for p in h.v]; back = {tuple(np.round(a, 5)): b for a, b in zip(h.v, P)}; pk.part("farhead", h, lv, uv=lambda p, a, c: fu(back[tuple(np.round(p, 5))], a, (c - V3(0, CHIN, -.015)) / base.HEAD_K + V3(0, CHIN, 0)), noao=True); print("  far head", lv, len(h.f))
    print("written kB", [round(x / 1024) for x in pk.write()], "face sets", len(fx["sets"]))

def build_clips():
    import clips, rig
    b = bytearray(); info = {}
    def put(a):
        while len(b) % 4: b.append(0)
        o = len(b); b.extend(np.ascontiguousarray(a).tobytes()); return o
    for name, c in clips.CLIPS.items():
        n = max(2, round(c["dur"] * c["fps"])); fr = n if c["loop"] else n + 1; Q = np.zeros((fr, NB, 4)); H = np.zeros((fr, 3)); worst = 0
        for i in range(fr):
            L, hp, e = rig.solve(c["fn"](i / n)); worst = max(worst, e); H[i] = hp
            for k in BONES: Q[i, BI[k]] = rig.quat(L[k]) if k in L else (0, 0, 0, 1)
        for i in range(1, fr): fl = np.sum(Q[i] * Q[i - 1], axis=1) < 0; Q[i][fl] *= -1
        jump = np.degrees(2 * np.arccos(np.clip(np.abs(np.sum(Q[0] * Q[-1], axis=1)), 0, 1))).max() if c["loop"] else 0; step = np.degrees(2 * np.arccos(np.clip(np.abs(np.sum(Q[1:] * Q[:-1], axis=2)), 0, 1))).max()
        live = [k for k in range(NB) if np.abs(Q[:, k] - Q[:1, k]).max() > .0015]; fixed = [k for k in range(NB) if k not in live and abs(Q[0, k, 3]) < .99999]
        info[name] = {"n": fr, "d": c["dur"], "loop": int(c["loop"]), "live": live, "fixed": fixed, "q": put(np.round(Q[:, live] * 32767).astype("<i2")), "f": put(np.round(Q[0, fixed] * 32767).astype("<i2")), "h": put(np.round(H * 8192).astype("<i2")), **c["meta"]}
        print(f"  {name}: {c['dur']} s, legs too short by {worst:.3f}, step at the seam {jump:.1f} degrees (largest inside {step:.1f})")
    print("written kB", round(save("people-clips.bin", {"module": "clips", "clips": info}, b) / 1024))

{"body": build_body, "clips": build_clips}.get(what, lambda: build_parts(what))(); print("time", round(time.time() - T0, 1))
