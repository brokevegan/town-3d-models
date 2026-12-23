# Town animals, part 4: builds one kind.   python design/blender/run.py design/blender/animals2/build.py hund [fast] [look=side,front,...]
# → work/<kind>.npz (mesh in three levels, skin, its piece of the atlas, its coats as pictures) and work/<kind>.png (a contact sheet).
# Coats: every variant has four fields (kit: kind.coat). They are painted into a picture of a quarter of the size (tex_c: one layer
# per variant, a second one for the right side where the pattern is not the same), so no detail level can move a pattern.
import sys, os, math, time, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import bpy
import numpy as np
from kit import *
import mesh, skin, view
WORK = os.path.join(HERE, "work"); os.makedirs(WORK, exist_ok=True)
STRIP = 96 # the lowest rows of each piece: [eye 96][card a 128][card b 128][card c rest]

class Pts:
    """Points on the skin with everything the painter needs."""
    def __init__(s, kind, P, N, sid, solids):
        s.p, s.n = P, N; nb, nr = len(kind.BONES), len(kind.REGS); s.W = np.zeros((len(P), nb), F); s.Rg = np.zeros((len(P), nr), F); fl = np.zeros((len(P), 3), F); s.sid = sid
        bi = {b[0]: i for i, b in enumerate(kind.BONES)}; s.ri = {r: i for i, r in enumerate(kind.REGS)}
        for i, so in enumerate(solids):
            m = np.nonzero(sid == i)[0]
            for a in range(0, len(m), 50000):
                j = m[a:a + 50000]; s.W[j], s.Rg[j], fl[j] = so.parts(P[j], bi, s.ri)
        s.flow = skin.tangent(fl, N); s.x = np.abs(P[:, 0]); s.y = P[:, 1]; s.z = P[:, 2]
    def r(s, *names): return sum(s.Rg[:, s.ri[n]] for n in names)

def norm(v): return v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)
def vnormals(solids, sid, P, e):
    N = np.zeros_like(P)
    for i, so in enumerate(solids):
        m = sid == i
        if m.any(): N[m] = so.grad(P[m], e)[0]
        if so.half: N[m & (P[:, 0] == 0), 0] = 0
    return norm(N)

def main():
    argv = sys.argv[sys.argv.index("--") + 1:]; name = argv[0]; fast = "fast" in argv; t0 = time.time(); say = lambda *a: print("  %5.1fs" % (time.time() - t0), *a, flush=True)
    kind = importlib.import_module(name); W, H = kind.SIZE; solids = kind.solids(); S = kind.SCALE # S: about the shoulder height in metres
    look = next((a[5:].split(",") for a in argv if a.startswith("look=")), kind.LOOK if hasattr(kind, "LOOK") else ["side", "front", "back", "q", "top", "head", "headf", "headq"])
    # ----- shape -----
    P, T, sid = [], [], []; n0 = 0
    for i, so in enumerate(solids):
        p, t, fine = mesh.half_lowpoly(so, so.tris[0] // 2); say(so.name, "grid", [len(a) for a in so.grid], "fine", fine, "→ half", len(t)); P.append(p); T.append(t + n0); sid.append(np.full(len(p), i)); n0 += len(p)
    P, T, sid = np.concatenate(P), np.concatenate(T), np.concatenate(sid); N = vnormals(solids, sid, P, S * 0.006); fs = sid[T[:, 0]]
    # ----- charts, unwrap, packing -----
    c = P[T].mean(1); fn = norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])); q = Pts(kind, c, fn, fs, solids); reg = q.Rg.argmax(1); names = list(kind.REGS); lab = np.zeros(len(T), np.int64); keys = {}
    ch = kind.chart(q, np.array(names)[reg])
    for i, k in enumerate(ch): lab[i] = keys.setdefault((int(fs[i]), str(k)), len(keys))
    isl, lab = mesh.charts(P, T, lab); U = mesh.unwrap(P, T, isl, getattr(kind, "IRON", 0)); inv = {v: k for k, v in keys.items()}
    gain = {int(i): kind.GAIN.get(inv[int(np.bincount(lab[isl == i]).argmax())][1], 1.0) for i in np.unique(isl)}
    U, ppm = mesh.pack(U, isl, gain, W, H - STRIP); U[..., 1] += STRIP; say("packed: %.0f texels per metre (%.2f mm)" % (ppm, 1000 / ppm))
    # ----- texels -----
    tid, bar = skin.raster(U, T, W, H); ys, xs = np.nonzero(tid >= 0); ti = tid[ys, xs]; B = bar[ys, xs]; I = lambda A: (A[T[ti]] * B[..., None]).sum(1)
    p0 = I(P); n0_ = norm(I(N)); ts = fs[ti]; p = p0.copy(); nh = n0_.copy(); say("texels", len(p))
    for i, so in enumerate(solids):
        m = ts == i
        if m.any(): p[m] = so.onto(p0[m], 2, e=S * 0.002, cap=S * 0.012); nh[m] = so.grad(p[m], S * 0.0022)[0]
    bad = (nh * n0_).sum(1) < 0.15; nh[bad] = n0_[bad]; p[bad] = p0[bad]
    field = lambda X: np.minimum.reduce([so.big_field(X) for so in solids]); some = np.nonzero((ys % 3 == 1) & (xs % 3 == 1))[0]; ao = np.zeros(len(some), F); tot = 0 # every ninth texel is enough for soft shade
    for h, w in ((0.012, 0.9), (0.03, 1.0), (0.07, 0.9), (0.14, 0.7)):
        d = field(p[some] + nh[some] * h * S); ao += w * np.clip(1 - d / (h * S), 0, 1.2); tot += w
    a_ = np.zeros((H, W), F); a_[ys[some], xs[some]] = np.clip(1 - 0.85 * ao / tot, 0.18, 1); k_ = (a_ > 0).astype(F)
    for ax in (0, 1):
        a_ = sum(np.roll(a_, i, ax) * w for i, w in ((-2, .5), (-1, 1), (0, 1), (1, 1), (2, .5))); k_ = sum(np.roll(k_, i, ax) * w for i, w in ((-2, .5), (-1, 1), (0, 1), (1, 1), (2, .5)))
    ao = a_[ys, xs] / np.maximum(k_[ys, xs], 1e-6); ao = np.where(k_[ys, xs] > 0, ao, 0.8); say("contact shade")
    px = Pts(kind, p, nh, ts, solids); px.ao = ao; px.ppm = ppm; say("regions"); out = kind.paint(px); say("painted")
    def plane(v, fill=0.0): a = np.full((H, W), fill, F); a[ys, xs] = v; return a
    im = np.full((H, W), -1); im[ys, xs] = isl[ti]; gx = np.zeros((H, W), F); hh = plane(out["h"]); du, dv = skin.slopes(hh, im, ppm); du, dv = [np.clip(a[ys, xs], -1.6, 1.6) for a in (du, dv)]
    e1, e2 = P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]; d1, d2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; g = np.sign(det)[:, None]
    tt = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) * g; bb = (e2 * d1[:, :1] - e1 * d2[:, :1]) * g
    # soft per-corner tangents, as the picture's derivative frame would see them
    tt, bb = tt[ti], bb[ti]; tt = norm(tt - n0_ * (tt * n0_).sum(1, keepdims=True)); bb = norm(bb - n0_ * (bb * n0_).sum(1, keepdims=True))
    nt = np.stack([(tt * nh).sum(1), (bb * nh).sum(1), np.maximum((n0_ * nh).sum(1), 0.05)], 1); nt = norm(nt); nt[:, 0] -= du * nt[:, 2]; nt[:, 1] -= dv * nt[:, 2]; nt = norm(nt)
    mask = tid >= 0; nimg = np.zeros((H, W, 3), F); nimg[..., 2] = 1; nimg[ys, xs] = nt; nimg = nimg * 0.5 + 0.5
    out["feat"] = np.asarray(out.get("feat", 0))
    for so in solids: # the hollow under the eyeball: dark, so that the far level (it has no ball) still has eyes
        for e in getattr(so, "eyes", []): q = ss(1.0, .90, np.linalg.norm(np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1) - e["c"], axis=1) / e["r"]); out["s"] = mix(out["s"], .13, q); out["feat"] = np.maximum(out["feat"], q)
    s_ = plane(np.clip(out["s"] * (0.30 + 0.70 * ao) / 1.6, 0, 1)); m_ = np.zeros((H, W, 3), F); m_[ys, xs, 0] = np.clip(out.get("pat", 0), 0, 1) * (np.asarray(out.get("feat", 0)) < .02); m_[ys, xs, 1] = np.clip(out.get("feat", 0), 0, 1); m_[..., 2] = 1
    body = mask.copy(); body[:STRIP] = True; nimg, s_, m_ = [skin.dilate(a, body, 14) for a in (nimg, s_, m_)]
    paint_strip(kind, nimg, s_, m_, W); tex = dict(n=np.clip(nimg, 0, 1), s=np.clip(s_, 0, 1), m=np.clip(m_, 0, 1)); say("maps")
    # ----- the coats as pictures -----
    pick = np.nonzero((ys % 2 == xs // 2 % 2) & (xs % 2 == 0))[0]; cell = (ys[pick] // 4) * (W // 4) + xs[pick] // 4; cw, chh = W // 4, H // 4; cnt = np.bincount(cell, minlength=cw * chh).astype(F); has = (cnt > 0).reshape(chh, cw); layers = []; which = []
    def field_layer(k, sx):
        v = Pts.__new__(Pts); v.p = px.p[pick] * np.array([sx, 1, 1], F); v.n = px.n[pick] * np.array([sx, 1, 1], F); v.W = px.W[pick]; v.Rg = px.Rg[pick]; v.ri = px.ri; v.sid = ts[pick]; v.lod = 0; v.x, v.y, v.z = np.abs(v.p[:, 0]), v.p[:, 1], v.p[:, 2]; c_ = np.clip(kind.coat(k, v), 0, 1).astype(F)
        return skin.fill(np.stack([np.bincount(cell, c_[:, i], cw * chh) / np.maximum(cnt, 1) for i in range(4)], 1).reshape(chh, cw, 4).astype(F), has)
    for k in kind.VARIANTS:
        a, b = field_layer(k, 1), field_layer(k, -1); a[:STRIP // 4] = 0; b[:STRIP // 4] = 0; same = np.abs(a - b)[has].max() < .06 or np.abs(a - b)[has].mean() < .0012; which.append([len(layers), len(layers) if same else len(layers) + 1]); layers += [a] if same else [a, b]
    tex["c"] = np.stack(layers); kind.LAYERS = which; say("coats", which); near = (P, T, U, isl); patch = lid_patch(kind, solids, near, tid, bar, isl, p, ys, xs, ti, out, ao, ppm, gain)
    # ----- three levels of detail -----
    lods = []; tot2 = sum(so.tris[0] for so in solids)
    for lv in range(3):
        if lv == 0: Pl, Tl, Ul, sl = P, T, U, fs
        else:
            A = [[], [], [], []]; k = 0
            for i, so in enumerate(solids):
                f = fs == i
                if not so.tris[lv]: continue
                us = np.unique(T[f]); mp = np.full(len(P), -1); mp[us] = np.arange(len(us)); w = np.maximum(so.detail(P[us]), 0) if so.detail else None
                a, b, c_ = mesh.seam_lod(P[us], mp[T[f]], U[f], isl[f], so.tris[lv] // 2, None if w is None else 1 + 1.5 * w) if lv == 1 else mesh.far_lod(P[us], mp[T[f]], U[f], isl[f], so.tris[lv] // 2, S, 1 + 3 * np.clip(.9 * ss(.62 * S, .42 * S, P[us][:, 1] - getattr(kind, "GROUND", 0)) + (0 if w is None else .3 * w) + (so.far(P[us]) if hasattr(so, "far") else 0), 0, 2.5)); A[0].append(a); A[1].append(b + k); A[2].append(c_); A[3].append(np.full(len(b), i)); k += len(a)
            Pl, Tl, Ul, sl = [np.concatenate(a) for a in A]
        # split at the picture's seams
        key = np.concatenate([Tl.reshape(-1, 1).astype(np.float64), np.round(Ul.reshape(-1, 2) * 8)], 1); uq, first, ix = np.unique(key, axis=0, return_index=True, return_inverse=True); ix = ix.reshape(-1, 3)
        vi = Tl.reshape(-1)[first]; p_, u_ = Pl[vi], Ul.reshape(-1, 2)[first]; sv = np.zeros(len(Pl), int); sv[Tl.ravel()] = np.repeat(sl, 3); sv = sv[vi]; hs = np.array([so.half for so in solids])
        n_ = vnormals(solids, sv, p_, S * (0.006, 0.015, 0.03)[lv]); mir = p_[:, 0] != 0; mp = np.where(mir, len(p_) + np.cumsum(mir) - 1, np.arange(len(p_)))
        PP = np.concatenate([p_, p_[mir] * [-1, 1, 1]]).astype(F); NN = np.concatenate([n_, n_[mir] * [-1, 1, 1]]).astype(F); UU = np.concatenate([u_, u_[mir]]); TT = np.concatenate([ix, mp[ix][:, ::-1]]); SV = np.concatenate([sv, sv[mir]])
        v = Pts(kind, PP, NN, SV, solids); w = v.W.copy(); right = PP[:, 0] < 0; sw = kind.MIRROR; w[right] = w[right][:, sw]
        v.lod = lv; fe = kind.feat(v).astype(np.uint8); CC = UU.copy()
        if lv == 0: fe0, uv0 = fe.copy(), UU.copy()
        else: # which part a point belongs to: as at the same place of the near level (the plain levels cut corners)
            j = np.concatenate([((q[:, None] - uv0[None]) ** 2).sum(2).argmin(1) for q in np.array_split(UU, len(UU) // 200 + 1)]); fe = fe0[j]
            for a_, b_ in getattr(kind, "FAR_FEAT", {}).items(): fe[fe == a_] = b_
        ex = []
        if lv < 2: ex += eyes(kind, solids, lv, patch)
        ex += sorted(cards(kind, solids, lv, near), key=lambda e: not e["cast"]) # those that throw a shadow first
        for e in ex:
            TT = np.concatenate([TT, e["T"] + len(PP)]); PP = np.concatenate([PP, e["P"]]); NN = np.concatenate([NN, e["N"]]); UU = np.concatenate([UU, e["U"]]); w = np.concatenate([w, e["W"]]); fe = np.concatenate([fe, np.full(len(e["P"]), e["fe"], np.uint8)]); CC = np.concatenate([CC, e["C"]])
        j4 = np.argsort(-w, 1)[:, :4]; w4 = np.take_along_axis(w, j4, 1); w4 = np.where(w4 < 0.02, 0, w4); w4 /= w4.sum(1, keepdims=True); wi = np.round(w4 * 255).astype(int); wi[:, 0] += 255 - wi.sum(1)
        lods.append(dict(cards=np.array(sum(len(e["T"]) for e in ex if e["fe"] != 0 and not e["cast"])), P=PP, N=NN, U=UU, T=TT.astype(np.int32), J=j4.astype(np.uint8), W=wi.astype(np.uint8), fe=fe, C=CC.astype(F))); say("level", lv, len(TT), "triangles", len(PP), "vertices")
    # ----- save and look -----
    G = getattr(kind, "GROUND", 0.0) # some kinds are drawn with their feet a little above 0
    for l in lods: l["P"] = (l["P"] - np.array([0, G, 0], F)) * getattr(kind, "UNIT", 1.0)
    kind.HEAD, kind.FOOT = [((np.array(c) - [0, G, 0]) * getattr(kind, "UNIT", 1.0), sp * getattr(kind, "UNIT", 1.0)) for c, sp in (kind.HEAD, kind.FOOT)]
    d = {f"tex_{k}": np.round(v * 255).astype(np.uint8) for k, v in tex.items()}
    for i, l in enumerate(lods):
        d[f"l{i}_cards"] = l["cards"]
        for k in ("P", "N", "U", "C", "T", "J", "W", "fe"): d[f"l{i}_{k}"] = l[k].astype(F) if l[k].dtype == np.float64 else l[k]
    d["layers"] = np.array(kind.LAYERS); un = getattr(kind, "UNIT", 1.0); e = next(e for so in solids for e in getattr(so, "eyes", [])); d["eye"] = np.concatenate([(e["c"] - V(0, G, 0)) * un, e["u"], e["v"], e["g"], [e["r"] * un, e["lid"], *e["gap"]]]).astype(F)
    np.savez(os.path.join(WORK, name + ".npz"), **d); say("saved"); sheet(kind, lods, tex, look, name, S); say("done")

def paint_strip(kind, n, s, m, W):
    """The eye (iris, pupil, light) and the hair or feather cards."""
    y, x = np.mgrid[0:96, 0:96] + 0.5; dx, dy = (x - 48) / 44, (y - 48) / 44; r = np.hypot(dx, dy); an = np.arctan2(dy, dx); E = kind.EYE; ir = E.get("iris", 0.66); pw, ph = E["pupil"]
    pr = np.hypot(dx / pw, dy / ph) if E.get("shape") != "slot" else np.maximum(np.abs(dx) / pw, np.abs(dy) / ph) * 0.5 + np.hypot(dx / pw, dy / ph) * 0.5
    fib = 0.5 + 0.5 * np.sin(an * 23 + 3 * np.sin(an * 7)) * np.sin(an * 41 + 1); v = 0.55 + 0.35 * ss(0.2, ir, r) + 0.16 * fib; v = v * (1 - 0.75 * ss(ir * 0.8, ir, r)); v = np.where(r > ir, mix(v, E.get("white", 0.16), ss(ir, ir + 0.05, r)), v)
    v = v * ss(0.88, 1.08, pr) + 0.012; v = v * (0.72 + 0.28 * ss(0.75, -0.2, dy)); s[:96, :96] = np.clip(v, 0, 1) # darker under the upper lid
    hl = E.get("light", (0.26, 0.30)); m[:96, :96, 0] = ss(1.0, 0.72, np.hypot(dx - hl[0], dy - hl[1]) / 0.135) + 0.5 * ss(1.0, 0.6, np.hypot(dx + hl[0] * 0.9, dy + hl[1] * 0.9) / 0.085); m[:96, :96, 1] = 1; m[:96, :96, 2] = 1; n[:96, :96] = (0.5, 0.5, 1)
    for k, (x0, w, kd) in kind.CARDS.items():
        a, h, nx, li = card_tex(kd, w, 96, sum(map(ord, k))); n[:96, x0:x0 + w] = nx; s[:96, x0:x0 + w] = h; m[:96, x0:x0 + w, 0] = li; m[:96, x0:x0 + w, 1] = 0; m[:96, x0:x0 + w, 2] = a
def card_tex(kd, w, h, seed):
    """A lock of hair, a soft fringe or feathers: along x from root (left) to tip, with its cut-out. → alpha, shade, normal, light strands"""
    y, x = np.mgrid[0:h, 0:w] + 0.5; t = x / w; b = (y / h) * 2 - 1; r = np.random.default_rng(seed); A = np.zeros((h, w)); Z = np.full((h, w), -1.0); S = np.full((h, w), 0.5); G = np.zeros((h, w)); B = np.zeros((h, w))
    n = dict(hair=78, fringe=70, feather=1, down=64, whisker=7)[kd]
    for i in range(n):
        if kd == "feather": c, wd, ln, cu = 0.0, 0.92, 0.99, 0.0
        elif kd == "whisker": c, wd, ln, cu = (i - 3) / 3.6, 0.034, 1 - .05 * abs(i - 3), (i - 3) * -.03
        elif kd == "down": c, wd, ln, cu = r.uniform(-0.86, 0.86), r.uniform(.06, .13), r.uniform(0.40, 0.98), r.uniform(-0.45, 0.45)
        else: c = r.uniform(-0.88, 0.88); wd = r.uniform(0.055, 0.15); ln = (1 - 0.46 * abs(c) ** 1.6) * r.uniform(0.55, 0.99) if kd == "hair" else r.uniform(0.40, 0.95); cu = r.uniform(-0.30, 0.30)
        if kd == "down": ln *= 1 - .4 * abs(c) ** 2
        cc = c * (1 - 0.30 * t * (kd == "hair")) + cu * t * t; u = t / ln; q = (b - cc) / wd
        lim = np.clip(1 - u, 0, 1) ** 0.7 if kd != "feather" else np.sqrt(np.clip(1 - np.clip((u - 0.5) / 0.5, 0, 1) ** 2.4, 0, 1)) * ss(-0.05, 0.16, u) * 0.96
        k = np.abs(q) < lim; z = r.random() - .35 * (ln if kd in ("hair", "down", "fringe") else 0); k &= z > Z; Z[k] = z; A[k] = 1; S[k] = (0.40 + 0.16 * (1 - (q / np.maximum(lim, 1e-3)) ** 2) + r.uniform(-0.05, 0.05))[k]; G[k] = (q / np.maximum(lim, 1e-3))[k]; B[k] = r.random()
    if kd == "feather":
        S = S + 0.05 * np.sin((t * 60 - np.abs(b) * 26)) - 0.10 * (np.abs(b) < 0.035) + 0.03; cut = np.sin(t * 9.0 + np.abs(b) * 3) > 0.985; A[cut & (np.abs(b) > 0.45)] = 0; B[:] = 0
    elif kd != "whisker": S = S * (.74 + .36 * ss(0, .75, t)); B = np.clip(.12 + .45 * B + .45 * ss(.25, 1, t), 0, 1) # the roots lie in the shade of the row above, the tips are lighter
    else: B[:] = 0
    A = np.maximum(A, (t < (0.4 if kd == "hair" else 0.2) * (1 - 0.6 * np.abs(b) ** 2)) * (np.abs(b) < 0.86) * (kd not in ("feather", "whisker"))); nx = np.zeros((h, w, 3)); nx[..., 1] = np.clip(G * 0.55, -0.7, 0.7); nx[..., 2] = np.sqrt(1 - nx[..., 1] ** 2); return A, np.clip(S, 0, 1), nx * 0.5 + 0.5, B

def lid_patch(kind, solids, near, tid, bar, isl, p, ys, xs, ti, out, ao, ppm, gain):
    """A clean, square piece of fur near the eye: the lids wear it when they close. → the picture coordinate of the cap's corners"""
    H, W = tid.shape; e = next(e for so in solids for e in getattr(so, "eyes", [])); q = p - e["c"]; d = np.linalg.norm(q, axis=1); k0 = int(isl[ti[d.argmin()]]); im = np.zeros((H, W), bool); bad = np.asarray(out.get("feat", 0) * np.ones(len(p))) > .03; im[ys, xs] = (isl[ti] == k0) & ~bad & (d > 1.25 * e["r"]) & (ao > .55); D = np.full((H, W), 9e9, F); D[ys, xs] = d * (1 + .5 * ((q @ e["v"]) < 0)) # above the eye rather than below it
    c = np.pad(np.cumsum(np.cumsum(im.astype(np.int64), 0), 1), ((1, 0), (1, 0))); sc = ppm * gain.get(k0, 1.0) * e["r"] / 43.5
    for _ in range(12):
        h = int(math.ceil(44 * sc)); y, x = np.mgrid[h:H - h, h:W - h]; full = (c[y + h, x + h] - c[y - h, x + h] - c[y + h, x - h] + c[y - h, x - h]) == 4 * h * h
        if full.any(): j = np.where(full, D[h:H - h, h:W - h], 9e9).argmin(); cy, cx = np.unravel_index(j, full.shape); print("  lid patch: %d texels wide, %.1f eye radii from the eye" % (2 * h, D[cy + h, cx + h] / e["r"])); return lambda uv: (uv - 48) * sc + np.array([cx + h, cy + h], F)
        sc *= .8
    raise SystemExit("no room for a lid patch")
def eyes(kind, solids, lv, patch):
    """The eyeballs: caps that sit behind the lids. animal.js pushes them out and dresses them in fur when the eye closes."""
    out = []; rg, sg = ((7, 18), (3, 9))[lv]; bi = {b[0]: i for i, b in enumerate(kind.BONES)}
    for so in solids:
        for e in getattr(so, "eyes", []):
            for side in (1, -1):
                P, N, U = [], [], []; mx = math.radians(84)
                for i in range(rg + 1):
                    a = mx * i / rg
                    for j in range(sg if i else 1):
                        t = j / sg * 2 * math.pi; n = e["g"] * math.cos(a) + (e["u"] * math.cos(t) + e["v"] * math.sin(t)) * math.sin(a); P.append(e["c"] + n * e["r"]); N.append(n); q = math.sin(a) / math.sin(mx) * 43.5; U.append((48 + math.cos(t) * q * kind.EYE.get("front", 1), 48 + math.sin(t) * q))
                T = [(0, 1 + j, 1 + (j + 1) % sg) for j in range(sg)]
                for i in range(1, rg):
                    for j in range(sg): a, b, c, d = 1 + (i - 1) * sg + j, 1 + (i - 1) * sg + (j + 1) % sg, 1 + i * sg + j, 1 + i * sg + (j + 1) % sg; T += [(a, c, d), (a, d, b)]
                P, N, T = np.array(P, F), np.array(N, F), np.array(T)
                if np.dot(np.cross(P[T[0][1]] - P[T[0][0]], P[T[0][2]] - P[T[0][0]]), N[0]) < 0: T = T[:, ::-1]
                if side < 0: P, N, T = P * [-1, 1, 1], N * [-1, 1, 1], T[:, ::-1]
                w = np.zeros((len(P), len(kind.BONES)), F); w[:, bi["head"]] = 1; U = np.array(U, F); out.append(dict(P=P.astype(F), N=N.astype(F), U=U, C=patch(U), T=T, W=w, fe=0))
    return out
def cards(kind, solids, lv, near):
    """Locks and feathers. kind.locks() → dicts: pts (curve), w (widths), side (along the width), card (which picture), both (mirror it),
    lod (the last level that has it) or lv (exactly these levels), n (normal, one or per point), round (the normal turns to the sides, as
    if the lock were a roll), fold (a feather: its middle is raised by this share of its width), two (own normals for the back),
    from (where it grows: that place gives its coat and its bones), bone, cast (part of the shadow, as a full strip), lay (heights over the skin, per point)."""
    out = []; bi = {b[0]: i for i, b in enumerate(kind.BONES)}; P0, T0, U0, I0 = near; L_ = [c for c in (kind.locks() if hasattr(kind, "locks") else []) if (lv in c["lv"] if "lv" in c else lv <= c.get("lod", 0))]
    if not L_: return out
    root = np.array([c.get("from", c["pts"][0]) for c in L_], F); root[:, 0] = np.abs(root[:, 0]); c3 = P0[T0].mean(1); aim = norm(root - np.array([0, 1, 0], F) * 0 + 1e-9); tn = norm(np.cross(P0[T0[:, 1]] - P0[T0[:, 0]], P0[T0[:, 2]] - P0[T0[:, 0]])); ti = np.array([((c3 - r) ** 2).sum(1).argmin() for r in root]); cu = U0[ti].mean(1)
    for c, r0, uv0 in zip(L_, root, cu):
        x0, wd, _ = kind.CARDS[c["card"]]; pts = np.array(c["pts"], F); n = len(pts); s = np.asarray(c["side"], F); s = norm(np.broadcast_to(s, pts.shape)); wv = np.broadcast_to(np.asarray(c["w"], F), (n,)); 
        if "lay" in c: # lies on the skin: every point at its height over the nearest place of the body
            for i, h_ in enumerate(c["lay"]): k = ((c3 - pts[i]) ** 2).sum(1).argmin(); pts[i] += tn[k] * (h_ - float((pts[i] - c3[k]) @ tn[k])); c["n"] = tn[k] if i == 1 else c.get("n")
        t = np.gradient(pts, axis=0); fnn = norm(np.cross(s, t)); N0 = c.get("n"); N0 = fnn if N0 is None else norm(np.broadcast_to(np.asarray(N0, F), fnn.shape).astype(F)); rd, fo = c.get("round", 0.0), c.get("fold", 0.0)
        cols = (-1, 0, 1) if fo else (-1, 1); P_, N_, U_ = [], [], []
        for k in cols: P_.append(pts + s * wv[:, None] * k / 2 + (fnn * wv[:, None] * fo * (1 - abs(k)) if fo else 0)); N_.append(norm(N0 + s * k * (rd or fo * 1.6))); U_.append(np.stack([x0 + 1.5 + np.linspace(0, 1, n) * (wd - 3), np.full(n, 48 + 46.5 * k)], 1))
        T1 = [q for a in range(len(cols) - 1) for i in range(n - 1) for q in ((a * n + i, a * n + i + 1, (a + 1) * n + i + 1), (a * n + i, (a + 1) * n + i + 1, (a + 1) * n + i))]
        for side in ((1, -1) if c.get("both", True) else (1,)):
            P, N, U, T = np.concatenate(P_), np.concatenate(N_), np.concatenate(U_), np.array(T1)
            if c.get("two"): T = np.concatenate([T, T[:, ::-1] + len(P)]); P, N, U = np.concatenate([P, P]), np.concatenate([N, -N]), np.concatenate([U, U])
            else: T = np.concatenate([T, T[:, ::-1]])
            q = Pts(kind, np.repeat(np.asarray(c.get("from", c["pts"][0]), F)[None], 1, 0), N[:1].astype(F), np.full(1, c.get("solid", 0)), solids); w = np.repeat(q.W, len(P), 0)
            if "bone" in c: w[:] = 0; w[:, bi[c["bone"]]] = 1
            if side < 0: P, N, T = P * [-1, 1, 1], N * [-1, 1, 1], T[:, ::-1]; w = w[:, kind.MIRROR]
            out.append(dict(P=P.astype(F), N=N.astype(F), U=U.astype(F), C=np.repeat(uv0[None], len(P), 0).astype(F), T=T, W=w, fe=1, cast=bool(c.get("cast", c.get("two", False)))))
    return out

VIEWS = dict(side=(90, 4), front=(0, 6), back=(180, 12), q=(38, 14), bq=(215, 22), top=(90, 80), under=(60, -35), head=(90, 2), headf=(0, 4), headq=(40, 12), headt=(20, 45), foot=(60, 20), lod1=(38, 14), lod2=(38, 14))
def sheet(kind, lods, tex, look, name, S):
    vs = list(kind.VARIANTS); big = "big" in sys.argv; w, h = (940, 760) if big else (470, 400); cells = []; cols = 2 if big else 4
    for i, v in enumerate(look):
        clay = v.startswith("clay_"); v = v[5:] if clay else v; var = None
        if "@" in v: v, var = v.split("@")
        yaw, pit = VIEWS[v]; l = lods[{"lod1": 1, "lod2": 2}.get(v, 0)]; k = vs.index(var) if var else 0; at = sp = None
        if v.startswith("head"): at, sp = kind.HEAD
        if v == "foot": at, sp = kind.FOOT
        cells.append(view.render((l["P"], l["N"], l["U"], l["T"], l["C"], l["fe"]), tex, None if clay else kind.VARIANTS[vs[k]], (w, h), yaw, pit, at, sp, layers=kind.LAYERS[k]))
    while len(cells) % cols: cells.append(np.ones((h, w, 3)) * 0.8)
    view.save(os.path.join(WORK, name + ".png"), np.concatenate([np.concatenate(cells[i:i + cols], 1) for i in range(0, len(cells), cols)], 0))
if __name__ == "__main__": main()
