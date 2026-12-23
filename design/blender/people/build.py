# Town people: builds the files the app loads, one module at a time, so that a change to one part file costs only that part.
#   python design/blender/any.py design/blender/people/build.py body|hair|headgear|clothes|props|clips [part names …]
# A family may be spread over several files, so that several people can work at the same time: hair_long.py starts with
# `from hair import *`, clothes_work.py with `from clothes import *`, clips_farm.py with `from clips import *`, and is built by its own name
# (build.py hair_long). Only the parts that a file defines itself are built from it.
# With part names (top:shirt …) only these are rebuilt and the rest comes from the cache out/<module>.cache (on this laptop only).
# Results: out/people-<module>.bin and out/people-<module>-hi.bin; `python design/blender/people/install.py` joins them and copies them to the app.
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
        if OWNER.get(name, module) != module: continue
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
    """Skeleton, shapes, the skin that clothes leave free, and the head. The face net keeps its own full list of points, because faces and expressions move them."""
    import base, head, body, sdf
    B = base.load(); N = head.NET; pk = Pack("body", B); r4 = lambda a: [round(float(x), 4) for x in np.ravel(a)]
    pk.extra.update(bones=BONES, parent=[BONES.index(PARENT[b]) if PARENT[b] else -1 for b in BONES], joints=[r4(J[b]) for b in BONES], slots=[[k, MICRO.index(v[0]), v[1], v[2]] for k, v in SLOT.items()], micro=MICRO_SIZE, sheets=[SHEET_BOX[k] for k in SHEETS], zones=ZONES, scale=7.0, headAt=[base.HEAD_K, CHIN, head.ZH], skull=r4(B.SC), mark={k: r4(v) for k, v in B.mark.items()})
    pk.extra["shapes"] = {k: dict(A=pk.put(np.array(S["A"], "<f4")), r=pk.put(np.array(S["r"], "<f4")), j=r4(S["j"]), H=r4(S["H"])) for k, S in B.shapes.items()}; pk.extra["cps"] = len(B.cp); pk.extra["cp"] = pk.put(np.array(B.CP, "<f4"))
    pk.extra["heads"] = {k: pk.put(np.array(D, "<f4")) for k, D in B.heads.items()}
    # Skin: only the zones that some garment leaves free (chest, belly and hips are always covered and stay out of the app). The neck runs on under the edge of the face, a little inside.
    free = [z for z in ZONES if z not in ("head", "chest", "belly", "hips")]; ids = [i for i, z in enumerate(B.zone) if z in free and B.reg[i] not in ("head", "ear")]; on = {i for k in ids for i in B.F[k]}; rim = {int(N.src[i]) for i in N.rim}; n0 = len(N.src)
    net = {int(N.src[i]) for f, _ in N.faces[:N.nskin] for i in f}; row = [i for i, f in enumerate(B.F) if B.reg[i] == "head" and any(j in rim for j in f) and not (all(j in net for j in f) and sum(j in rim for j in f) > 2)]; more = {j for i in row for j in B.F[i]}; row2 = [i for i, f in enumerate(B.F) if B.reg[i] == "head" and i not in row and any(j in more for j in f)]; ids += row; nr = B.as_mesh().normals(); V = B.V.copy(); RV = B.V[sorted(rim)]; RN = np.array(nr)[sorted(rim)]; inside = {j for i in row for j in B.F[i]} - rim; V[sorted(inside)] -= np.array(nr)[sorted(inside)] * .032
    used = sorted({i for k in ids for i in B.F[k]}); at = {j: i for i, j in enumerate(used)}; m = Mesh(); m.v = [V[i] for i in used]; m.w = [B.W[i] for i in used]; m.f = [tuple(at[i] for i in B.F[k]) for k in ids]; m.a = [("skin", 1.0, "hand" if B.zone[k] == "hand" else "foot" if B.zone[k] == "foot" else "neck" if k in set(row + row2) or B.reg[k] == "neck" else "skin") for k in ids]; m.orient(); rp = {tuple(np.round(B.V[i], 5)) for i in rim}
    for q, (hand, foot, rest) in enumerate(((3000, 1000, 2000), (1200, 340, 900), (380, 90, 330), (100, 40, 130))):
        parts = []; s = Mesh()
        for name, n in (("hand", hand), ("foot", foot), ("rest", rest)):
            k = [i for i, a in enumerate(m.a) if (a[2] == name) or (name == "rest" and a[2] in ("neck", "skin"))]; u = sorted({i for j in k for i in m.f[j]}); t = {j: i for i, j in enumerate(u)}; w = Mesh(); w.v = [m.v[i] for i in u]; w.w = [m.w[i] for i in u]; w.f = [tuple(t[i] for i in m.f[j]) for j in k]; w.a = [m.a[j] for j in k]; s.add(sdf.reduce(w, n, keep=(lambda p: 1.0 if tuple(np.round(p, 5)) in rp else .0) if name == "rest" and q < 2 else None))
        C = [np.mean([s.v[i] for i in f], axis=0) for f in s.f]; rg = [base.region(int(np.argmax(np.sum([s.w[i] for i in f], axis=0)))) for f in s.f]; zn = [base.zone_of(c, r) if a[2] != "neck" else ("neck" if dn(c[1]) > 4.93 else "collar") for c, r, a in zip(C, rg, s.a)]; zn = ["neck" if z == "head" or (z == "collar" and c[1] > B.neck(math.atan2(c[0], c[2] + .01), -.045)[1]) else "collar" if z == "neck" and c[1] < B.neck(math.atan2(c[0], c[2] + .01), -.045)[1] else z for z, c in zip(zn, C)]; s.a = [("skin", 1.0, "torso" if r in ("neck", "head") else r) for r in rg]
        if q > 0: nn = s.normals(); s.v = [p - nn[i] * (.030 if q == 1 else .040) if abs(p[0]) < .62 and p[1] > 4.5 and p[1] < B.neck(math.atan2(p[0], p[2] + .01), .0)[1] else p for i, p in enumerate(s.v)]      # large faces must not come through a collar
        s.orient(); nn = np.array(s.normals())      # the light runs on over the edge of the face: at the seam the neck has the surface direction of the whole body, not that of the row tucked under the face
        for i, p in enumerate(s.v):
            e = np.linalg.norm(RV - p, axis=1); k = int(np.argmin(e)); f = smooth(.09, .0, e[k]) if q < 2 else 0
            if f > 0: v = nn[i] * (1 - f) + RN[k] * f; nn[i] = v / max(np.linalg.norm(v), 1e-9)
        pk.part("skin", s, q, uv=body.cloth_uv, zone=zn, normals=nn); print("  skin", q, len(s.f), flush=True)
    # the face: level 0 and level 1 use the same points
    X0 = head.X0; T0, ghost = head.triangles(0); T1, _ = head.triangles(1); q = lambda a: np.clip(np.round(np.asarray(a) / 1.6 * 32767), -32768, 32767).astype("<i2"); ro, sh = head.surface(); h = Mesh(); h.v = [x for x in X0]; h.f = [f for f, s in T0 if s != "lash"]; h.a = [("skin", 1, "")] * len(h.f); h.w = [W(head=1)] * len(X0); nn = np.array(h.normals()); ao = bake_ao(h, nn, dist=.16, strength=.62); ao[[i for b in N.balls for i in b]] = 1; ao[sorted(N.inner | N.tongue) + N.tth[0] + N.tth[1]] = 1      # what lies in the closed mouth gets its shade from surface()
    side = np.array([head.canon(p)[0] for p in X0]); TW = []; tw = {}
    def split(T):
        out = []
        for f, s in T:
            if s == "skin":
                x = sum(X0[i][0] for i in f)
                if max(abs(side[i]) for i in f) > 55 and max(side[i] for i in f) - min(side[i] for i in f) > 100:
                    f = list(f)
                    for c, i in enumerate(f):
                        if side[i] * x < 0:
                            if i not in tw: tw[i] = N.n + len(TW); TW.append(i)
                            f[c] = tw[i]
                    f = tuple(f)
            out.append((f, s))
        return out
    T0, T1 = split(T0), split(T1); print("  back seam", len(TW), "points twice", flush=True)
    F0 = [t for t in T0 if t[1] != "lash"] + [t for t in T0 if t[1] == "lash"]; F1 = [t for t in T1 if t[1] != "lash"] + [t for t in T1 if t[1] == "lash"]; tri = lambda T: pk.put(np.array([f for f, _ in T] + [f for f, _ in ghost], "<u2")); sl = np.zeros(N.n, "u1")
    for f, s in T0:
        for i in (i for i in f if i < N.n): sl[i] = SI[s] if s != "skin" or sl[i] == 0 else sl[i]
    x2 = lambda a: np.concatenate([np.asarray(a), np.asarray(a)[TW]]) if TW else np.asarray(a); UV2 = np.array(head.net_uv()); UV2 = np.vstack([UV2, np.column_stack([1 - UV2[TW, 0], UV2[TW, 1]])]) if TW else UV2
    fx = dict(n=N.n + len(TW), twin=[[t, N.n + k] for k, t in enumerate(TW)], p=pk.put(q(x2(X0))), uv=pk.put(np.array(UV2, "<f4")), nk=pk.put(np.round(x2(N.neck) * 255).astype("u1")), ro=pk.put(np.round(x2(ro) * 255).astype("u1")), sh=pk.put(np.round(x2(sh * ao) * 255).astype("u1")), sl=pk.put(x2(sl)), i=[tri(F0), tri(F1)], t=[len(F0), len(F1)], lash=[sum(s == "lash" for _, s in F) for F in (F0, F1)], ghost=len(ghost), sets={}, balls=[[b[0], len(b)] for b in N.balls])
    for name in head.ALL:
        D = x2(head.moves(name)); live = np.where(np.abs(D).max(axis=1) > 4e-4)[0]; top = max(float(np.abs(D).max()), 1e-6); fx["sets"][name] = [len(live), round(top, 5), pk.put(live.astype("<u2")), pk.put(np.round(D[live] / top * 127).astype("i1"))]
    ln = head.lines(); import hair; hl = hair.hairline(); hp = [head.canon((B.on_head(t, hl(t)) - head.O) / base.HEAD_K) for t in np.linspace(-1.2, 1.2, 65)]; fx["hair"] = r4([v for v in hp if abs(v[0]) < 88]); fx.update(lids=[r4(l) for l in ln["lids"]], lip=r4(ln["lip"]), line=r4(ln["line"])); gap = lambda k: float(np.ptp(N.lids[0][:, 1]) + (head.moves("eyes:" + k)[N.top_lid].mean(axis=0)[1] - head.moves("eyes:" + k)[N.bot_lid].mean(axis=0)[1] if "eyes:" + k in head.ALL else 0)); fx["open"] = {k: round(max(.4, gap(k) / gap("almond")), 3) for k in head.EYES}; fx["bridge"] = {k: round(float(head.moves("nose:" + k)[B.bridge][2]) * base.HEAD_K, 4) if "nose:" + k in head.ALL else 0 for k in head.NOSES}; pk.extra["face"] = fx
    # the head of people far away: one piece with the body
    F = head.far_faces() + [f for f, s in N.faces if s == "eye"]; used = sorted({i for f in F for i in f}); at = {j: i for i, j in enumerate(used)}; uv = head.net_uv(); fl = X0 + N.flat_ears() * .45; h = Mesh(); h.v = [base.head_at(fl[i]) for i in used]; h.w = [np.maximum(0, W(head=1) * (1 - N.neck[i]) + W(neck=1) * N.neck[i]) for i in used]; h.f = [tuple(at[i] for i in f) for f in F]; h.a = [("skin", 1.0, "head")] * len(F)
    tree = h.bvh(); nk = np.array([N.neck[i] for i in used]); hv = np.array(h.v); hf = [list(f) for f, _ in h.tris()]; rim = np.array([base.head_at(X0[i]) for i in N.rim])
    for lv in (2, 3):
        r = far_head(tree, hv, hf, nk, rim, lv); pk.part("farhead", r, lv, uv=lambda p, a, c: (lambda u, w: (1 - u, w) if (u - .5) * c[0] < 0 and abs(u - .5) > .3 else (u, w))(*head.pic((np.array(p) - head.O) / base.HEAD_K)), noao=True); print("  far head", lv, len(r.f))
    print("written kB", [round(x / 1024) for x in pk.write()], "face sets", len(fx["sets"]), "triangles", fx["t"])

def far_head(tree, hv, hf, nk, rim, lv):
    """The head for people further away: a clean grid laid over the real one, its rows on brow, eyes, nose, mouth and chin. (Leaving points out of the fine net folds the lids and lips.)"""
    import base; C = base.head_at((0, .50, .02)); pi = math.pi
    T = [0, .10, .24, .40, .60, .85, 1.15, 1.45, 1.80, 2.25, 2.70] if lv == 2 else [0, .22, .52, .95, 1.50, 2.25]; T = T + [pi] + [2 * pi - t for t in T[:0:-1]]
    F = [(.45, .45), (.80, .85), (None, .600, 1.15), (None, .520, 1.36), (None, .440, 1.55), (None, .345, 1.72), (None, .300, 1.84), (None, .255, 1.94), (None, .205, 2.04), (None, .135, 2.16), (None, .030, 2.30)] if lv == 2 else [(.60, .60), (None, .600, 1.10), (None, .470, 1.45), (None, .310, 1.75), (None, .205, 2.00), (None, .040, 2.25)]
    ang = np.arctan2(rim[:, 0], rim[:, 2] - C[2]); o = np.argsort(ang); m = Mesh(); I = []
    def hit(t, ph):
        d = V3(math.sin(ph) * math.sin(t), math.cos(ph), math.sin(ph) * math.cos(t)); h = tree.ray_cast(Vector(C + d * 2), Vector(-d), 2)
        if h[0] is None: return None
        p = np.array(h[0]); f = hf[h[2]]; w = 1 / (np.linalg.norm(hv[f] - p, axis=1) + 1e-4); k = float((nk[f] * w).sum() / w.sum()); return p, k
    def front(y):      # the angle at which the middle of the face is as low as y
        Y = CHIN + y * base.HEAD_K; best = min(np.linspace(.5, 2.7, 180), key=lambda ph: abs(hit(0.0, ph)[0][1] - Y) if hit(0.0, ph) else 9); return best
    W_ = lambda k: np.maximum(0, W(head=1) * (1 - k) + W(neck=1) * k); top = m.vert(hit(0, 0)[0], W(head=1)); rows = []
    for r in F:
        a, b = (r[0], r[1]) if r[0] is not None else (front(r[1]), r[2]); row = []
        for t in T:
            ph = lerp(a, b, (1 - math.cos(t)) / 2); h = hit(t, ph)
            while h is None and ph > .3: ph -= .04; h = hit(t, ph)
            row.append(m.vert(h[0], W_(h[1])))
        rows.append(row)
    e = lambda t: V3(*[np.interp(wrap_(t), np.r_[ang[o] - 2 * pi, ang[o], ang[o] + 2 * pi], np.tile(rim[o, c], 3)) for c in range(3)]); wrap_ = lambda t: (t + pi) % (2 * pi) - pi
    rows.append([m.vert(e(t), W_(1.0)) for t in T]); n = len(T)
    for i in range(n): m.face((top, rows[0][i], rows[0][(i + 1) % n]), slot="skin", reg="head")
    for x, y in zip(rows, rows[1:]):
        for i in range(n):
            j = (i + 1) % n; q = (x[i], y[i], y[j], x[j]); m.face((q[0], q[1], q[2]) if i < n / 2 else (q[0], q[1], q[3]), slot="skin", reg="head"); m.face((q[0], q[2], q[3]) if i < n / 2 else (q[1], q[2], q[3]), slot="skin", reg="head")
    return m

def build_clips(module="clips"):
    import rig; clips = importlib.import_module(module)
    b = bytearray(); info = {}
    def put(a):
        while len(b) % 4: b.append(0)
        o = len(b); b.extend(np.ascontiguousarray(a).tobytes()); return o
    for name, c in clips.CLIPS.items():
        if OWNER.get("clip:" + name, module) != module: continue
        n = max(2, round(c["dur"] * c["fps"])); fr = n if c["loop"] else n + 1; Q = np.zeros((fr, NB, 4)); H = np.zeros((fr, 3)); worst = 0
        for i in range(fr):
            L, hp, e = rig.solve(c["fn"](i / n)); worst = max(worst, e); H[i] = hp
            for k in BONES: Q[i, BI[k]] = rig.quat(L[k]) if k in L else (0, 0, 0, 1)
        for i in range(1, fr): fl = np.sum(Q[i] * Q[i - 1], axis=1) < 0; Q[i][fl] *= -1
        jump = np.degrees(2 * np.arccos(np.clip(np.abs(np.sum(Q[0] * Q[-1], axis=1)), 0, 1))).max() if c["loop"] else 0; step = np.degrees(2 * np.arccos(np.clip(np.abs(np.sum(Q[1:] * Q[:-1], axis=2)), 0, 1))).max()
        live = [k for k in range(NB) if np.abs(Q[:, k] - Q[:1, k]).max() > .0015]; fixed = [k for k in range(NB) if k not in live and abs(Q[0, k, 3]) < .99999]
        info[name] = {"n": fr, "d": c["dur"], "loop": int(c["loop"]), "live": live, "fixed": fixed, "q": put(np.round(Q[:, live] * 32767).astype("<i2")), "f": put(np.round(Q[0, fixed] * 32767).astype("<i2")), "h": put(np.round(H * 8192).astype("<i2")), **c["meta"]}
        print(f"  {name}: {c['dur']} s, legs too short by {worst:.3f}, step at the seam {jump:.1f} degrees (largest inside {step:.1f})")
    print("written kB", round(save(f"people-{module}.bin", {"module": module, "clips": info}, b) / 1024))

build_body() if what == "body" else build_clips(what) if what.startswith("clips") else build_parts(what); print("time", round(time.time() - T0, 1))
