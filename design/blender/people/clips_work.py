# Town people: the tasks of the game (picking up, carrying, giving, garden, workshop, bakery, reading, paying, animals, eating …).
# HOW A CLIP IS WRITTEN HERE
#   act("name", seconds, (second, dict(channel=value, …)), …): key poses, each naming only the channels that change.
#     body    hips (x, height, z: 0 = standing, never higher than the legs reach), hipsR / spine / chest / neck / head (nod, turn, tilt), footL / footR = foot(…)
#     look    a place in the world: neck and head turn there by themselves; `head` is added to it
#     tool    tl(place, y, z): where the point `ref` of the thing is in the world and how it is turned. The hand is worked out from the
#             thing (props_all.seat), never the other way round, so the hand always lies where the thing is really held.
#     hL / hR hw("L", place, fingers, palm): a bare hand at a place in the world.   armL / armR = arm(…) / hung(…): an arm in the space of the chest.
#     onL / onR  1: the hand follows the world (tool, hL, hR), 0: it follows the chest (arm…)
#     grab=   the other hand on the shaft of the tool, free to turn round it
#   The elbows are found by themselves: for every moment the position in which wrist and forearm are bent least and the elbow stays out of the body.
#   hit(value): a key that is reached at full speed (a blow). thru(value): a key that is passed without slowing down.
#   Clips once begin and end in the lead's `idle`; loops start with what the task looks like, because the game often shows only one second.
# META for the app: at = second when a thing changes hands or the tool strikes; v = speed of a walking clip; tilt = the thing may lean (watering, drinking);
#   floor = the thing is pushed along its shaft until it touches the ground (a small child with a long broom).
# RUN (online)
#   any.py --online design/blender/people/build.py clips_work                                     -> out/people-clips_work.bin
#   any.py --online design/blender/people/clips_work.py look hammer,saw n=8 who=man turn=30       pictures of moments -> out/work-look.jpg
#   any.py --online design/blender/people/clips_work.py check all                                 joints, reach, ground, things and arms in the body, on five bodies
import sys, os, functools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from clips import *
import props_all as PR

# ====================================================================== tools ======================================================================
_FA, _FH = frame(ARM_DIR, ARM_H).T, frame(ARM_DIR, HAND_N).T; A_, B_ = float(np.linalg.norm(LU)), float(np.linalg.norm(LF)); LEN = A_ + B_; AD, PN, TH = ARM_DIR, -HAND_N, V3(0, 0, 1)
HANDPT = {"palm": AD * .30 + PN * .145, "fist": AD * .31 + PN * .120, "tips": AD * .60 + PN * .09, "wrist": AD * 0}      # places on the left hand, seen from the wrist
unq = PR.unquat
def smin(a, b, s=.03): return (a + b - math.sqrt((a - b) ** 2 + s * s)) / 2
def _fore(at, pole, clav):
    """How the forearm lies, exactly as rig.solve finds it for an upright chest."""
    r = at - SH; Rc = rz(.42 * smooth(-.1, 1.0, r[1]) + clav[0]) @ ry(-.22 * smooth(.2, 1.0, r[2]) - clav[1]); S = J["clavL"] + Rc @ (SH - J["clavL"]); E, T, h, e = two_bone(S, at, UPPER, FORE, pole); return frame(T - E, h) @ _FA, E
def arm(at, pole=(.3, -.4, -1), fing=None, back=None, wrist=(0, 0, 0), curl=.35, index=None, clav=(-.13, 0)):
    """An arm as 18 numbers that can be mixed: the way from the shoulder to the wrist (direction, length), where the elbow points, the hand against the forearm, fingers, shoulder blade."""
    at, pole = np.array(at, float), unit(np.array(pole, float)); c = tuple(curl) if isinstance(curl, tuple) else (curl, curl, curl * .6); ix = index or (c[0] * .82, c[1] * .85); Rf, _ = _fore(at, pole, clav)
    R = Rf.T @ (frame(np.array(fing, float), np.array(back, float)) @ _FH) if fing is not None else axis(ARM_DIR, wrist[2]) @ axis(ARM_H, wrist[0]) @ axis((0, 0, 1), wrist[1]); q = quat(R); d = at - SH
    return np.r_[unit(d), np.linalg.norm(d), pole, q * (1 if q[3] >= 0 else -1), c, ix, clav]
def arm_goal(a, b=None):
    """18 numbers -> what rig.solve wants. b: the same a little earlier: the hand comes after the arm."""
    b = a if b is None else b; at = SH + unit(a[:3]) * a[3]; pole = unit(a[4:7]); cl = tuple(a[16:18]); Rf, _ = _fore(at, pole, cl); R = Rf @ unq(b[7:11] / np.linalg.norm(b[7:11])); return dict(at=at, pole=pole, fing=R @ ARM_DIR, back=R @ HAND_N, curl=tuple(b[11:14]), index=tuple(b[14:16]), clav=cl)
def hung(sw=0.0, ab=.075, flex=.20, inw=.34, **k): return arm(**hang(sw, ab, flex, inw, **k))
def foot(x=0.0, z=0.0, yaw=.13, y=0.0, pitch=0.0, toe=None, roll=0.0):
    """Where the sole stands (x outwards). pitch > 0 lifts the heel (the ball stays where it is and the toes stay flat), < 0 lifts the toes. toe: bend of the toes in the air."""
    return np.array([x, y, z, yaw, pitch, 9 if toe is None else toe, roll], float)
def foot_goal(f):
    x, y, z, yaw, p, toe, roll = f; piv = BALL if p > 0 else HEEL; at = V3(x, y, z) + ry(yaw) @ (piv - rx(p) @ piv); tb = -max(p, 0) * .92; k = smooth(.0, .22, y); return dict(at=at, yaw=yaw, pitch=p, roll=roll, toe=lerp(tb, -.12 if toe > 5 else toe, k))
def fit(x, z, turn, fL, fR, k=.9985, s=.02):
    """How high the hips can be so that both feet reach the ground (k = 1: legs stretched out completely)."""
    H = []
    for m, l, f in ((1, "L", fL), (-1, "R", fR)): o = eul(turn) @ (J["leg" + l] - J["hips"]); a = np.array(f["at"], float) * V3(m, 1, 1) + J["foot" + l]; d = a - (J["hips"] + V3(x, 0, z) + o); H.append(a[1] + math.sqrt(max((LEN * k) ** 2 - d[0] ** 2 - d[2] ** 2, .04)) - o[1] - J["hips"][1])
    return smin(H[0], H[1], s)
def trunk(o):
    """The chest and the head of a pose: turn and joint in the world."""
    G = eul(o["hipsR"]); X = J["hips"] + np.array(o["hips"], float); X = X + G @ (J["spine"] - J["hips"]); G = G @ eul(o["spine"]); X = X + G @ (J["chest"] - J["spine"]); G = G @ eul(o["chest"]); C = G, X
    X = X + G @ (J["neck"] - J["chest"]); G = G @ eul(o["neck"]); X = X + G @ (J["head"] - J["neck"]); return C, (G @ eul(o["head"]), X)
def on_head(o, p):
    """Where a place of the upright head is in this pose."""
    G, X = trunk(o)[1]; return X + G @ (np.array(p, float) - J["head"])
def gaze(o, g, k=1.0, share=.80):
    """Neck and head turn to a place in the world."""
    G, X = trunk({**o, "neck": (0, 0, 0), "head": (0, 0, 0)})[0]; v = G.T @ (np.array(g, float) - (X + G @ (J["head"] + V3(0, .22, 0) - J["chest"]))); t = max(-1.05, min(1.05, math.atan2(v[0], max(v[2], .05)))) * .85 * k; n = max(-.60, min(.95, math.atan2(-v[1], math.hypot(v[0], v[2])))) * share * k; a, h = o["neck"], o["head"]
    o["neck"] = (a[0] * (1 - k) + .42 * n + .045 * k, a[1] * (1 - k) + .45 * t, a[2]); o["head"] = (h[0] + .58 * n - .02 * k, h[1] + .55 * t, h[2]); return o

# ---------- things and hands in the world ----------
@functools.lru_cache(None)
def grip(id):
    """How the app holds a thing: hand, place in it, turn, fingers; its shape in body units."""
    fn, hold, turn, up, other, side = PR.THINGS[id]; k = fn(1); g = PR.seat(hold, k, turn, side); gn = PR.HOLDS[hold][2]; gn = gn if isinstance(gn, str) else gn[side or "R"]; Rg = unq(np.array(g["turn"]) / np.linalg.norm(g["turn"])); h = np.array(g["hand"]); V = np.array(k.v) * PR.CM
    return dict(g, side=g["bone"][-1], Rg=Rg, h=h, c=np.array(g["at"]) + Rg @ h, fg=PR.GRIP[gn][:2], up=up, lo=V.min(axis=0), hi=V.max(axis=0), h2=np.array(g.get("hand2", h)))
def turned(y, z): y = unit(np.array(y, float)); z = np.array(z, float); z = unit(z - y * np.dot(y, z)); return np.column_stack([np.cross(y, z), y, z])
def tl(p, y, z):
    """The thing's own up direction y (a tool: from the handle to its working end) and its front z, in the world; p: where its point `ref` is."""
    return np.r_[np.array(p, float), quat(turned(y, z))]
def hw(s, p, fing, palm, at="palm"):
    """A bare hand in the world: its middle ("palm"), its fingertips ("tips") or its fist at p, the fingers pointing to fing, the palm facing palm. -> wrist and turn (written for the left side)."""
    M = V3(1 if s == "L" else -1, 1, 1); R = frame(np.array(fing, float) * M, -np.array(palm, float) * M) @ _FH; return np.r_[np.array(p, float) * M - R @ HANDPT[at], quat(R)]
OPEN, RELAX, SOFTF, CLOSED, PINCH = (.05, .08, .05, .04, .07), (.30, .36, .22, .24, .30), (.18, .22, .12, .14, .18), (.95, .95, .75, .85, .9), (.55, .5, .9, .55, .5)      # fingers, tips, thumb, index finger, its tip

PHI = np.linspace(-pi, pi, 48, endpoint=False)
def elbow(C, Xc, X, Rh, hint, clav, prev=None):
    """The place of the elbow for a wrist X and a hand turned Rh (left-handed terms, world; C, Xc the chest): the least bent wrist and forearm, near `hint`, not inside the body. -> cost, place of the wrist in the chest's space, direction of the elbow, what bends how much"""
    at = J["chest"] + C.T @ (X - Xc); R = C.T @ Rh; r = at - SH; Rc = rz(.42 * smooth(-.1, 1.0, r[1]) + clav[0]) @ ry(-.22 * smooth(.2, 1.0, r[2]) - clav[1]); S = J["clavL"] + Rc @ (SH - J["clavL"]); d = at - S; L = np.linalg.norm(d); D = min(max(L, .05), (UPPER + FORE) * .9995); dr = d / L
    x = (UPPER ** 2 - FORE ** 2 + D * D) / (2 * D); h = math.sqrt(max(0, UPPER ** 2 - x * x)); hi = unit(np.array(hint, float)); u = hi - dr * np.dot(hi, dr); u = unit(u) if np.linalg.norm(u) > .05 else unit(np.cross(dr, V3(1, .2, 0))); v = np.cross(dr, u); P = np.cos(PHI)[:, None] * u + np.sin(PHI)[:, None] * v; E = S + dr * x + P * h; T = S + dr * D
    f = (T - E) / FORE; H = np.cross(P, dr); f /= np.linalg.norm(f, axis=1)[:, None]; H = H - f * np.sum(H * f, axis=1)[:, None]; H /= np.linalg.norm(H, axis=1)[:, None]; F = np.stack([f, H, np.cross(f, H)], axis=2) @ _FA; Q = np.transpose(F, (0, 2, 1)) @ R
    tr = np.trace(Q, axis1=1, axis2=2); w = np.stack([Q[:, 2, 1] - Q[:, 1, 2], Q[:, 0, 2] - Q[:, 2, 0], Q[:, 1, 0] - Q[:, 0, 1]], axis=1) @ AD; tw = 2 * np.arctan2(w, 1 + tr); hd = Q @ AD; flex = np.arctan2(hd @ PN, hd @ AD); dev = np.arcsin(np.clip(hd @ TH, -1, 1))
    c = (tw / 1.55) ** 4 + .12 * tw ** 2 + (flex / 1.05) ** 4 + .10 * flex ** 2 + (dev / .55) ** 4 + .2 * dev ** 2 + .9 * (1 - np.cos(PHI)) * min(1, h / .25) + 14 * np.maximum(0, .66 - E[:, 0]) * np.maximum(0, .42 - E[:, 2]) * (E[:, 1] < 5.0)
    if prev is not None: c = c + 1.2 * (1 - P @ prev)
    i = int(np.argmin(c)); return float(c[i]), at, P[i], R, (float(tw[i]), float(flex[i]), float(dev[i]), float(max(0, L - (UPPER + FORE) * .9995)))
def bends(at, pole, Rc_, clav):
    Rf, _ = _fore(at, pole, clav); Q = Rf.T @ Rc_; q = quat(Q); tw = 2 * math.atan2(np.dot(q[:3], AD), q[3]); tw = (tw + pi) % tau - pi; hd = Q @ AD; return tw, math.atan2(hd @ PN, hd @ AD), math.asin(max(-1, min(1, hd @ TH)))
def blur(X, sec, rate, loop):
    n = max(1, int(sec * rate * 2.5)); k = np.exp(-(np.arange(-n, n + 1) / (sec * rate)) ** 2 / 2); k /= k.sum(); X = np.asarray(X, float); m = len(X)
    ix = lambda i: (i % (m - 1)) if loop else min(max(i, 0), m - 1); return np.array([sum(k[j + n] * X[ix(i + j)] for j in range(-n, n + 1)) for i in range(m)])

# ---------- the pose that everything once starts from: the lead's idle at its beginning ----------
BASE = dict(hips=(.070, 0, .012), hipsR=(-.030, .04, .050), spine=(.020, -.02, -.040), chest=(-.035, -.015, -.028), neck=(.075, 0, .012), head=(-.030, .03, .008), tail=(0, 0, 0),
            armL=hung(-.02, .085, .17), armR=hung(.03, .070, .21), footL=foot(-.075, -.02, .13), footR=foot(-.02, .15, .30), lookk=(0,), onL=(0,), onR=(0,), fgL=RELAX, fgR=RELAX)
LAG = dict(spine=.02, chest=.035, neck=.05, head=.06, tail=.10, armL=.03, armR=.03); HAND = .045      # seconds behind the hips; the hand behind its arm
SOFT = dict(hipsR=(5, .8), spine=(4.5, .72), chest=(4.2, .66), neck=(4, .66), head=(3.6, .60), armL=(4.6, .66), armR=(4.6, .66), tail=(2.2, .30))      # swings a second and how quickly they die away
HOLD = "hold"
class hit:
    def __init__(s, v, k=2.0): s.v, s.k = v, k
class thru:
    def __init__(s, v): s.v = v
def track(rows, loop, dur, N, quats=()):
    """Smooth curves through keys (second, numbers, kind) at N + 1 moments: flat at every extreme; `hit` arrives at full speed, `thru` keeps moving."""
    rows = sorted(rows, key=lambda r: r[0]); rows = [r for i, r in enumerate(rows) if i == 0 or r[0] > rows[i - 1][0] + 1e-6]
    if len(rows) == 1: return np.tile(np.array(rows[0][1], float), (N + 1, 1))
    if loop: rows = [(t - dur, v, k) for t, v, k in rows] + rows + [(t + dur, v, k) for t, v, k in rows]
    T = np.array([r[0] for r in rows]); Y = np.array([r[1] for r in rows], float)
    for a in quats:
        for i in range(1, len(Y)):
            if np.dot(Y[i, a:a + 4], Y[i - 1, a:a + 4]) < 0: Y[i, a:a + 4] *= -1
    h = np.diff(T)[:, None]; d = np.diff(Y, axis=0) / h; n = len(T); mi, mo = np.zeros_like(Y), np.zeros_like(Y)
    for i in range(1, n - 1):
        a, b = d[i - 1], d[i]; ok = a * b > 0; m = np.where(ok, 2 * a * b / np.where(ok, a + b, 1), 0); mi[i] = mo[i] = m; k = rows[i][2]
        if isinstance(k, hit): mi[i], mo[i] = a * k.k, 0
        if k == "thru": mi[i] = mo[i] = (Y[i + 1] - Y[i - 1]) / (T[i + 1] - T[i - 1])
    out = []
    for q in range(N + 1):
        t = min(max(q * dur / N, T[0]), T[-1]); i = int(min(max(np.searchsorted(T, t, side="right") - 1, 0), n - 2)); H = T[i + 1] - T[i]; s = (t - T[i]) / H; s2, s3 = s * s, s ** 3; out.append((2 * s3 - 3 * s2 + 1) * Y[i] + (s3 - 2 * s2 + s) * H * mo[i] + (-2 * s3 + 3 * s2) * Y[i + 1] + (s3 - s2) * H * mi[i + 1])
    return np.array(out)

class flow:
    """@flow("carry", 1.2, …) on a function p (0..1) -> (pose, things in the world): the arms are worked out for the whole clip at once. The base of `act`."""
    RATE = 60
    def __init__(s, name, dur, raw=None, loop=True, fps=24, tool=None, ref=None, grab=None, hint=None, roll=None, clav=None, aids=(), **meta):
        s.name, s.dur, s.loop, s.tool, s.grab, s.roll, s.aids, s.T = name, dur, loop, tool, grab, roll, aids, None; s.ref_ = ref; s.hint = {"L": (.45, -.75, -.45), "R": (.45, -.75, -.45), **(hint or {})}; s.clav = {"L": (-.06, 0), "R": (-.06, 0), **(clav or {})}; s.raw = raw; s.__module__ = act.__module__ if "act" in globals() else __name__; s.meta = meta; clip(name, dur, loop=loop, fps=fps, **meta)(s)
        if tool: CLIPS[name]["tool"] = tool
    @property
    def ref(s): g = grip(s.tool); return g["h"] if s.ref_ is None else np.array(s.ref_(g) if callable(s.ref_) else s.ref_, float)
    def make(s):
        N = round(s.dur * s.RATE); P = [s.raw(i / N) for i in range(N + 1)]; arms, s.worst = {}, {}
        for a in "LR":
            M = np.eye(3) if a == "L" else MX; rows = []; g = grip(s.tool) if s.tool else None; mine = bool(g) and g["side"] == a; second = bool(g) and bool(s.grab) and not mine; ch = []
            for o, V in P: (Cg, Cx), _ = trunk(o); ch.append((M @ Cg @ M, M @ Cx))
            def cand(i, psi):
                """Wrist and hand of the tool, of the second hand on its shaft (turned psi round it), or of a bare hand."""
                o, V = P[i]
                if mine and "tool" in V:
                    p, R = V["tool"]; R = R @ ry(psi); G = R @ g["Rg"].T; X = p + R @ (g["h"] - s.ref) - G @ g["c"]; return M @ X, M @ G @ M
                if second and "tool" in V and "h" + a not in V:
                    p, R = V["tool"]; q = s.grab.get("at"); q = q(g) if callable(q) else q; th = unit(M @ (R[:, 1] * s.grab.get("thumb", 1))); x = unit(np.cross(th, V3(0, .3, 1))); f = math.cos(psi) * x + math.sin(psi) * np.cross(th, x); Rh = frame(f, np.cross(th, f)) @ _FH; c = V.get("slide", 0); return M @ (p + R @ (np.array(q, float) + V3(0, c, 0) - s.ref)) - Rh @ HANDPT["fist"], Rh
                if "h" + a in V: X, Rh = V["h" + a]; return X, Rh
                return None
            free = s.roll if mine else (1.0 if second and "tool" in P[0][1] and "h" + a not in P[0][1] else None); psis = None; idx = range(N + 1)
            if free is not None:      # first round: how the hand (or the tool in it) is turned round the shaft
                best, prev, pv = [], None, None
                for i in list(idx) * 2 if s.loop else idx:
                    opt = []
                    for psi in np.linspace(-pi, pi, 24, endpoint=False):
                        X, Rh = cand(i, psi); c, *_ , bd = elbow(*ch[i], X, Rh, s.hint[a], s.clav[a]); c += (free * math.sin(psi) ** 2 if mine else 0) + (2.5 * (1 - math.cos(psi - pv)) if pv is not None else 0); opt.append((c, psi))
                    pv = min(opt)[1]; best.append(pv)
                psis = np.unwrap(best[-(N + 1):]); psis[-1] = psis[0] + round((psis[-1] - psis[0]) / tau) * tau if s.loop else psis[-1]; psis = np.arctan2(blur(np.sin(psis), .07, s.RATE, s.loop), blur(np.cos(psis), .07, s.RATE, s.loop))
            poles, at, Rs, prev = [], [], [], None
            for i in (list(idx) * 2 if s.loop else idx):
                w = cand(i, psis[i] if psis is not None else 0.0)
                if w is None: poles.append(None); at.append(None); Rs.append(None); continue
                c, x, p, R, bd = elbow(*ch[i], *w, P[i][1].get("hint" + a, s.hint[a]), s.clav[a], prev); prev = p; poles.append(p); at.append(x); Rs.append((R, bd))
            poles, at, Rs = poles[-(N + 1):], at[-(N + 1):], Rs[-(N + 1):]; worst = [0, 0, 0, 0]
            if poles[0] is not None: poles = blur(np.array(poles), .06, s.RATE, s.loop)
            for i, (o, V) in enumerate(P):
                k = V.get("on" + a, 1.0 if at[i] is not None else 0.0); A = o.get("arm" + a)
                if at[i] is not None and k > 0:
                    cl = V.get("clav" + a, s.clav[a]); fg = V["fg" + a] if not (mine or (second and "h" + a not in V)) else (*g["fg"][0], *g["fg"][1]) if mine else (*PR.GRIP[s.grab.get("grip", "fist")][0], *PR.GRIP[s.grab.get("grip", "fist")][1]); p = unit(poles[i]); W_ = arm(at[i], p, Rs[i][0] @ AD, Rs[i][0] @ HAND_N, curl=tuple(fg[:3]), index=tuple(fg[3:5]), clav=cl)
                    if k > .9: tw, fl, dv = bends(at[i], p, Rs[i][0], cl); worst = [max(worst[0], abs(tw)), max(worst[1], abs(fl)), max(worst[2], abs(dv)), max(worst[3], Rs[i][1][3])]
                    if k < 1:
                        A = np.array(A, float); W_[7:11] *= 1 if np.dot(W_[7:11], A[7:11]) >= 0 else -1; A = A * (1 - k) + W_ * k
                    else: A = W_
                A = np.array(A, float); rows.append(A)
                if i and np.dot(rows[i][7:11], rows[i - 1][7:11]) < 0: rows[i][7:11] *= -1
            arms[a] = np.array(rows); s.worst[a] = worst
        s.T = dict(L=arms["L"], R=arms["R"], hips=np.array([o["hips"] for o, _ in P], float), fL=[o["footL"] for o, _ in P], fR=[o["footR"] for o, _ in P], **{c: np.array([o[c] for o, _ in P], float) for c in ("hipsR", "spine", "chest", "neck", "head", "tail")}); return s
    def __call__(s, p):
        if s.T is None: s.make()
        N = len(s.T["hips"]) - 1; u = (p % 1.0 if s.loop else min(max(p, 0), 1)) * N; i = min(int(u), N - 1); k = u - i; m = lambda X: X[i] + (X[i + 1] - X[i]) * k; o = {c: tuple(m(s.T[c])) for c in ("hips", "hipsR", "spine", "chest", "neck", "head", "tail")}
        def am(X):
            a, b = X[i], X[i + 1].copy(); b[7:11] *= 1 if np.dot(a[7:11], b[7:11]) >= 0 else -1; return a + (b - a) * k
        for a in "LR": o["arm" + a] = arm_goal(am(s.T[a])); f, g = s.T["f" + a][i], s.T["f" + a][i + 1]; o["foot" + a] = {q: (np.array(f[q], float) * (1 - k) + np.array(g[q], float) * k if isinstance(f[q], (tuple, np.ndarray)) else f[q] * (1 - k) + g[q] * k) for q in f}
        return o

QUATS = dict(armL=(7,), armR=(7,), tool=(3,), hL=(3,), hR=(3,))
class act(flow):
    """act("give", 1.6, (seconds, dict(channel=value, …)), …): a move from key poses. HOLD keeps the last value; "base" instead of a dict brings every channel back."""
    def __init__(s, name, dur, *ks, base=None, loop=False, fps=20, lag=None, soft=None, breath=1, fix=None, **meta):
        s.base, s.lag, s.soft, s.breath, s.fix, s.ks, s.C = {**BASE, **(base or {})}, {**LAG, **(lag or {})}, {**SOFT, **(soft or {})}, breath, fix, sorted(ks, key=lambda k: k[0]), None; super().__init__(name, dur, None, loop=loop, fps=fps, **meta); s.raw = s.moment
    def curves(s):
        s.C = {}; N = s.N = round(s.dur * s.RATE); first = {}
        for _, d in s.ks:
            if d != "base":
                for c, v in d.items():
                    if c not in first and not isinstance(v, str): first[c] = v
        val = lambda v: np.atleast_1d(np.array(v.v if isinstance(v, (hit, thru)) else v, float))
        for c in {**first, **s.base}:
            b = val(s.base[c] if c in s.base else first[c]); rows, last = [] if s.loop else [(0.0, b, None)], b; used = c in first
            for t, d in s.ks:
                if d == "base":
                    if used: last = b; rows.append((t, b, None))
                elif c in d: v = d[c]; last = last if isinstance(v, str) else val(v); rows.append((t, last, v if isinstance(v, hit) else "thru" if isinstance(v, thru) else None))
            if not s.loop and c in s.base: rows = [r for r in rows if r[0] < s.dur - 1e-6] + [(s.dur, b, None)]
            elif not s.loop: rows = rows[1:] if len(rows) > 1 else rows      # (things in the world have no resting place: they wait at their first key)
            if not rows: rows = [(0.0, b, None)]
            X = track(rows, s.loop, s.dur, N, QUATS.get(c, ())); lag = round(s.lag.get(c, 0) * s.RATE)
            if lag and len(rows) > 1: X = np.roll(X[:-1], lag, axis=0) if s.loop else np.vstack([np.tile(X[:1], (lag, 1)), X[:-lag]]); X = np.vstack([X, X[:1]]) if s.loop else X
            if len(rows) > 1 and s.soft.get(c):
                fr, z = s.soft[c]; om = tau * fr; x, v = X[0].copy(), X[0] * 0; dt = 1 / s.RATE; out = X.copy()
                for _ in range(4 if s.loop else 1):
                    for i in range(N + 1 if not s.loop else N):
                        out[i] = x; g = X[min(i + 1, N)] if not s.loop else X[(i + 1) % N]
                        for _ in range(4): v = v + (om * om * (g - x) - 2 * z * om * v) * dt / 4; x = x + v * dt / 4
                if s.loop: out[N] = out[0]
                elif c in s.base:
                    for i in range(N + 1): k = smooth(s.dur - .30, s.dur, i / s.RATE); out[i] = out[i] * (1 - k) + b * k
                X = out
            s.C[c] = X
    def moment(s, p):
        if s.C is None: s.curves()
        i = min(round(p * s.N), s.N); C = s.C; at = lambda c, back=0: C[c][(i - back) % s.N if s.loop else max(i - back, 0)]; o = {c: tuple(at(c)) for c in ("hipsR", "spine", "chest", "neck", "head", "tail")}; h = round(HAND * s.RATE)
        for a in "LR": o["foot" + a] = foot_goal(at("foot" + a)); A = at("arm" + a).copy(); B = at("arm" + a, h); q = B[7:11] * (1 if np.dot(A[7:11], B[7:11]) >= 0 else -1); A[7:11] = q; A[11:16] = B[11:16]; o["arm" + a] = A
        n = max(1, round(s.dur / 2.4)) * s.breath; br = sin(tau * n * p); o["chest"] = (o["chest"][0] - .012 * br, *o["chest"][1:]); o["spine"] = (o["spine"][0] - .006 * br, *o["spine"][1:]); x, y, z = at("hips"); o["hips"] = (x, smin(fit(x, z, o["hipsR"], o["footL"], o["footR"]), y + .012), z); V = {}
        for c in C:
            if c in o or c in ("hips", "footL", "footR"): continue
            v = at(c); V[c] = (v[:3], unq(v[3:] / np.linalg.norm(v[3:]))) if c in ("tool", "hL", "hR") else float(v[0]) if len(v) == 1 else tuple(v)
        k = V.pop("lookk"); k = 1.0 if "look" in V and s.loop and "lookk" not in s.keyed() else k
        if "look" in V and k > 0: gaze(o, V["look"], k)
        for a in "LR":
            if s.loop and "on" + a not in s.keyed(): V.pop("on" + a)
        if s.fix: s.fix(o, V, p * s.dur, p)
        return o, V
    def keyed(s): return {c for _, d in s.ks if d != "base" for c in d}

# ====================================================================== the workshop ======================================================================
FACE = lambda g: (0, 29.6 * PR.CM, g["hi"][2])      # the striking face of the hammer
BLOW = V3(.02, 3.02, 1.38); DOWN = lambda p, lift=0, back=0: tl(np.array(p) + V3(0, lift, 0), (.34, .12 + back, 1), (0, -1, .12 + back))
act("hammer", 2.0, (0, dict(tool=DOWN(BLOW, .42, .35), hips=(-.02, -.10, .02), hipsR=(.06, -.20, .0), spine=(.14, .02, 0), chest=(.10, -.04, .02), hL=hw("L", (.50, 2.98, 1.28), (-.55, -.20, .80), (-.25, -1, .0)))),
    (.36, dict(tool=tl((-.98, 5.92, -.62), (-.10, .62, -.78), (.05, .78, .62)), hips=(-.14, -.06, -.12), hipsR=(-.02, -.34, -.03), spine=(.02, -.12, .03), chest=(-.10, -.26, .05))),
    (.44, dict(tool=tl((-.98, 5.98, -.70), (-.10, .56, -.83), (.05, .83, .56)), hips=(-.13, -.07, -.12))),
    (.64, dict(tool=hit(DOWN(BLOW), 2.4), hips=hit((.03, -.17, .12)), hipsR=(.14, -.10, .01), spine=(.24, .06, 0), chest=(.18, .10, -.02), hL=hw("L", (.50, 2.98, 1.28), (-.55, -.20, .80), (-.25, -1, .0)))),
    (.72, dict(tool=DOWN(BLOW, .30, .30), hL=hw("L", (.51, 3.03, 1.28), (-.55, -.14, .80), (-.25, -1, .0)), hips=(.02, -.14, .10))), (.92, dict(tool=DOWN(BLOW, .10, .08), hipsR=(.12, -.14, 0), spine=(.22, .02, 0), chest=(.16, .02, 0), hL=hw("L", (.50, 2.98, 1.28), (-.55, -.20, .80), (-.25, -1, .0)))),
    (1.14, dict(tool=tl((-.80, 5.10, .10), (-.06, .86, -.50), (.05, .50, .86)), hips=(-.08, -.09, -.02), hipsR=(.06, -.24, 0), spine=(.12, -.05, .01), chest=(.02, -.12, .03))),
    (1.32, dict(tool=hit(DOWN(BLOW), 2.2), hips=(.03, -.16, .10), hipsR=(.13, -.12, 0), spine=(.22, .05, 0), chest=(.17, .08, -.02))), (1.40, dict(tool=DOWN(BLOW, .24, .25))), (1.62, dict(tool=DOWN(BLOW, .12, .10), hips=(.0, -.15, .08), head=(.05, 0, .10), chest=(.20, .04, 0))), (1.82, dict(tool=DOWN(BLOW, .30, .22), head=(.0, 0, .0))),
    base=dict(footL=foot(.06, .42, .10), footR=foot(.10, -.34, .62), head=(0, 0, 0)), loop=True, fps=24, tool="hammer", ref=FACE, soft=dict(hipsR=(6, .8), spine=(6, .7), chest=(5.5, .66)), hint=dict(R=(.75, -.45, -.5), L=(.6, -.7, -.3)), at=.64,
    fix=lambda o, V, t, p: gaze(o, BLOW, 1), aids=[((.05, 1.45, 1.55), (1.5, 2.8, .5), "#B98550")])

# ====================================================================== sweeping ======================================================================
def broom(o, V, t, p):
    """The bristles are on the ground at `tip`, the other end over (x, z) = `top`: the height follows from the length."""
    L = grip("broom")["hi"][1]; a, (x, z) = np.array(V["tip"]), V["top"]; h = math.sqrt(L * L - (a[0] - x) ** 2 - (a[2] - z) ** 2); y = unit(V3(a[0] - x, -h, a[2] - z)); V["tool"] = (a, turned(y, (1, .3, .25))); gaze(o, (a[0] * .8, .2, a[2]), .85)
act("sweep", 1.6, (0, dict(tip=(-1.55, .0, 1.70), top=(.34, .62), hips=(-.15, -.12, .0), hipsR=(.10, -.24, -.02), spine=(.10, -.10, .02), chest=(.12, -.20, .05))),
    (.36, dict(tip=thru((.0, .0, 2.05)))), (.62, dict(tip=thru((1.0, .02, 2.10)), top=(-.02, .66), hips=(.17, -.16, .06), hipsR=(.14, .16, .02), spine=(.12, .10, -.02), chest=(.14, .18, -.05))), (.80, dict(tip=(1.30, .36, 2.05), hips=(.18, -.13, .06))),
    (1.12, dict(tip=thru((-.10, .30, 1.95)))), (1.42, dict(tip=(-1.62, .16, 1.62), top=(.36, .62), hips=(-.13, -.09, .0), hipsR=(.08, -.26, -.02), chest=(.10, -.22, .06))),
    base=dict(footL=foot(.16, .18, .30), footR=foot(.16, -.12, .42), head=(0, 0, 0)), loop=True, fps=24, tool="broom", ref=lambda g: (0, g["hi"][1], 0), roll=.6, grab=dict(at=(0, .30, 0), thumb=-1), hint=dict(R=(.8, -.5, -.4), L=(.8, -.45, -.4)), fix=broom, floor=1, at=.5)

# ====================================================================== lifting and handing over ======================================================================
KNEEL = dict(footL=foot(.02, .52, .16), footR=foot(.02, -.92, .12, pitch=.92))
act("pick_up", 1.6, (.14, dict(look=(-.45, .2, 1.1), lookk=.7, hips=(.05, .0, -.02), chest=(-.06, .0, -.03), armR=hung(-.12, .16, .35), armL=hung(-.10, .16, .3), footR=HOLD, footL=HOLD)), (.30, dict(footR=foot(.02, -.50, .14, y=.10, pitch=.55))),
    (.50, dict(**KNEEL, lookk=1, hips=(-.02, -1.62, -.20), hipsR=(.40, -.10, -.02), spine=(.26, -.06, 0), chest=(.16, -.10, .06), onR=.9, hR=hw("R", (-.46, .34, 1.06), (.12, -.92, .40), (.45, -.10, -.85), "fist"), fgR=OPEN, onL=1, hL=hw("L", (.40, 2.12, .92), (-.45, -.30, .85), (-.10, -1, -.25), "palm"), fgL=SOFTF)),
    (.64, dict(onR=1, hR=hw("R", (-.44, .26, 1.08), (.12, -.92, .40), (.45, -.10, -.85), "fist"), fgR=(.62, .85, .8, .5, .9), hips=(-.02, -1.68, -.18), footL=HOLD, footR=HOLD, hipsR=HOLD, chest=HOLD, spine=HOLD)),
    (.96, dict(look=(-.40, 3.2, 1.2), hR=thru(hw("R", (-.44, 2.55, 1.00), (.15, -.45, .88), (.75, -.2, -.6), "fist")), hips=(.02, -.42, -.04), hipsR=(.16, .02, 0), onL=0, footL=foot(.0, .30, .15), footR=foot(-.01, -.30, .20, pitch=.30))),
    (1.18, dict(hR=hw("R", (-.42, 3.66, .92), (.12, .05, 1), (.95, .1, -.15), "fist"), fgR=HOLD, onR=1, lookk=.9, hips=(.05, .02, .01), hipsR=(-.05, .03, .03), spine=(-.02, 0, -.02), chest=(-.08, .0, -.03), footL=foot(-.05, .06, .14), footR=foot(-.02, .06, .26))), (1.32, dict(onR=.8, lookk=.6, footL=BASE["footL"], footR=BASE["footR"])), (1.52, "base"),
    at=.64)

# ====================================================================== pictures and checks (for this file only) ======================================================================
WHO = {"woman": dict(fem=1), "man": dict(masc=1), "kid": dict(kid=1, masc=.1), "heavy": dict(masc=1, heavy=.9), "old": dict(fem=1, elder=1, heavy=.3), "tall": dict(masc=1, slim=.4)}; TALL = {"tall": 1.055}
DRESS = {"woman": ("#E9B48C", "#5A3520", "#E8E2D4", "#46597A", "#F1EDE4", "shoulder"), "man": ("#D9A07A", "#2E2019", "#4E6E8E", "#39424F", "#6A4A34", "side"), "kid": ("#F0C4A0", "#C08A48", "#E0A93A", "#3F5F8F", "#C93A3A", "side"), "heavy": ("#E6B090", "#8A8078", "#8A3A32", "#3F5F8F", "#4A4038", "side"), "old": ("#EFCDB2", "#D8D4CC", "#7A5A86", "#4A4A55", "#E8E2D8", "shoulder"), "tall": ("#7A4A30", "#1C1412", "#2F6A5A", "#B79B72", "#F1EDE4", "side")}
class People:
    """Dressed people, moved exactly as figure.js moves them."""
    def __init__(s, q=1, extra=()):
        import base, clothes, hair; s.B = B = base.load(); s.q = q; s.first = {}; hide = set(); G = []
        for n in ("top:shirt", "bottom:jeans", "shoes:sneakers"): m, kw = clothes.PARTS[n](B, q); hide |= set(kw["meta"].get("hide", ())); m = m.copy(); keep = [i for i, a in enumerate(m.a) if not (n[:6] == "bottom" and a[2] == "waist")]; m.f, m.a = [m.f[i] for i in keep], [m.a[i] for i in keep]; G.append(m)
        b = B.as_mesh([z for z in ZONES if z not in hide]); s.zone = [B.zone[i] for i, z in enumerate(B.zone) if z not in hide]; b.a = [("eye" if B.slot[f[0]] == "eye" else "skin", 1, "") for f in b.f]; s.body = Mesh().add(b)
        for m, n in zip(G, ("top", "bottom", "shoes")): s.zone += [n] * len(m.f); s.body.add(m)
        used = sorted({i for f in s.body.f for i in f}); at = {j: i for i, j in enumerate(used)}; s.body.v = [s.body.v[i] for i in used]; s.body.w = [s.body.w[i] for i in used]; s.body.f = [tuple(at[i] for i in f) for f in s.body.f]; s.hair = {n: hair.PARTS["style:" + n](B, 2)[0] for n in ("side", "shoulder")}
        if extra: import beards; s.hair.update({x: beards.PARTS[x](B, 2)[0] for x in extra})
    def shape(s, who):
        if who not in s.first: m = WHO[who]; J2 = s.B.joints(m); s.first[who] = dict(J=J2, leg=(J2["legL"][1] - J2["footL"][1]) / (J["legL"][1] - J["footL"][1]), P=s.B.shaped(s.body.v, s.body.w, m), H={k: s.B.shaped(h.v, h.w, m) for k, h in s.hair.items()})
        return s.first[who]
    def bones(s, who, L, hp):
        S = s.shape(who); J2 = S["J"]; e = WHO[who].get("elder", 0); L = dict(L)
        if e:
            for b, x in (("spine", .055), ("chest", .085), ("neck", -.02), ("head", -.10)): L[b] = L[b] @ rx(x * e)
        G, X = {"root": np.eye(3)}, {"root": V3(0, 0, 0)}
        for b in BONES[1:]: p = PARENT[b]; X[b] = X[p] + G[p] @ (J2[b] - J2[p]) + (np.array(hp) * S["leg"] if b == "hips" else 0); G[b] = G[p] @ L.get(b, np.eye(3))
        return G, X
    def skin(s, who, G, X, P, Wt): J2 = s.shape(who)["J"]; Wt = np.asarray(Wt); out = np.zeros_like(P); [np.add(out, Wt[:, i:i + 1] * ((P - J2[b]) @ G[b].T + X[b]), out=out) for i, b in enumerate(BONES)]; return out
def baked(name):
    """The clip as the file has it: frames, rounded numbers; and between the frames as figure.js mixes them."""
    c = CLIPS[name]; n = max(2, round(c["dur"] * c["fps"])); fr = n if c["loop"] else n + 1; Q = np.zeros((fr, NB, 4)); Q[:, :, 3] = 1; H = np.zeros((fr, 3)); worst = 0
    for i in range(fr):
        L, hp, e = solve(c["fn"](i / n)); worst = max(worst, e); H[i] = hp
        for b in L: Q[i, BI[b]] = quat(L[b])
    Q, H = np.round(Q * 32767) / 32767, np.round(H * 8192) / 8192
    def at(ph):
        f = (ph % 1) * fr if c["loop"] else min(max(ph, 0), 1) * (fr - 1); a = int(f) % fr; b = (a + 1) % fr if c["loop"] else min(a + 1, fr - 1); t = f - int(f); s = np.where(np.sum(Q[a] * Q[b], axis=1) < 0, -1, 1)[:, None]; q = Q[a] * (1 - t) + Q[b] * s * t; q /= np.linalg.norm(q, axis=1)[:, None]; return {b_: unq(q[BI[b_]]) for b_ in BONES}, H[a] * (1 - t) + H[b] * t
    return at, Q, worst
@functools.lru_cache(None)
def thing_(id): return PR.make(id, 1)
def tool_of(name, o): t = o.get("hold", CLIPS[name].get("tool") or "").replace("none", ""); return t.split("+")[0] if t else ""
def holds(id, G, X, meta, plain=False):
    """The things in the hands: [(kit, points)], as figure.js seats them; with the two wishes of this file (tilt, floor) unless plain."""
    out = []
    while id:
        k = thing_(id); g = grip(id); up = 0 if meta.get("tilt") and not plain else g["up"]; V = np.array(k.v) * PR.CM; V = PR.place(V, g, G, X, up)
        if meta.get("floor") and not plain: y = G[g["bone"]] @ g["Rg"][:, 1]; V = V - y * (V[:, 1].min() / y[1])
        out.append((k, V)); id = PR.THINGS[id][4]
    return out
def look(P, names, o):
    """Moments of clips in rows: n = how many moments, who = woman,man,kid,heavy,old,tall, turn = degrees (0 front, 90 its left side, 180 back), from / to = part of the clip, hold = another thing, plain = 1: without tilt and floor, aid = 0: without the board, table …"""
    import bpy; from mathutils import Matrix
    n = int(o.get("n", 8)); who = o.get("who", "man").split(","); turns = [float(x) for x in o.get("turn", "35").split(",")]; px = int(o.get("px", 150)); cw, ch = float(o.get("cw", 4.0)), float(o.get("ch", 7.8)); t0, t1 = float(o.get("from", 0)), float(o.get("to", 1)); el = math.radians(float(o.get("up", 7))); per = int(o.get("per", 1)); cells = [(c, w, r) for c in names for w in who for r in turns]; lab = []
    lin = lambda h: [(lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)]; V, F, C = [], [], []; base_ = 0; nr = -(-len(cells) // per); gap = .5 if per > 1 else 0
    for ci, (c, w, r) in enumerate(cells):
        ri, co = divmod(ci, per); at = baked(c)[0]; loop = CLIPS[c]["loop"]; S = P.shape(w); skin, hc, top, bot, sho, sty = DRESS[w]; col = {"skin": skin, "eye": "#F4F0EA", "top": top, "top2": top, "bottom": bot, "bottom2": bot, "shoes": sho, "shoes2": sho, "sole": "#EFE8DA", "button": "#EFE9DC", "white": "#FBF8F1", "gold": "#E8B437", "hair": hc}; R = ry(math.radians(-r)); hh = [sty] + [x for x in P.hair if ":" in x]; id = tool_of(c, o); meta = CLIPS[c]["meta"]; aids = CLIPS[c]["fn"].aids if o.get("aid", "1") == "1" and isinstance(CLIPS[c]["fn"], flow) else (); x00 = co * (n * cw + gap)
        for k in range(n):
            ph = t0 + (t1 - t0) * (k / n if loop and t1 - t0 >= 1 else k / max(1, n - 1)); G, X = P.bones(w, *at(ph)); D = [(P.skin(w, G, X, S["P"], P.body.w), P.body.f, [col.get(a[0], hc) for a in P.body.a])] + [(P.skin(w, G, X, S["H"][h], P.hair[h].w), P.hair[h].f, [col.get(a[0], hc) for a in P.hair[h].a]) for h in hh]
            D += [(q, kt.f, [PR.PAL[a[0]][0] for a in kt.a]) for kt, q in holds(id, G, X, meta, o.get("plain") == "1")]
            for b in aids: m = PR.box((0, 0, 0), b[1], .04); D.append((np.array(m.v) * 1.0 + np.array(b[0]), m.f, [b[2]] * len(m.f)))
            for pts, f, cl in D: q = pts * TALL.get(w, 1) @ R.T + V3(x00 + k * cw, -ri * ch / cos(el), 0); V.append(np.column_stack([q[:, 0], -q[:, 2], q[:, 1]])); F += [tuple(i + base_ for i in g) for g in f]; C += cl; base_ += len(q)
        x0, x1, y = x00 - cw / 2, x00 + (n - .5) * cw, -ri * ch / cos(el); V.append(np.array([(x0, 2.6, y - .005), (x1, 2.6, y - .005), (x1, -2.6, y - .005), (x0, -2.6, y - .005)])); F.append((base_, base_ + 3, base_ + 2, base_ + 1)); C.append("#9FAE94"); base_ += 4; lab.append((o.get("label", "{c}  {w}").format(c=c, w=w, d=CLIPS[c]["dur"], t=int(r)), x0, y))
    [bpy.data.objects.remove(x) for x in list(bpy.data.objects)]; sc = bpy.context.scene; me = bpy.data.meshes.new("p"); me.from_pydata(np.concatenate(V).tolist(), [], F); mats, ix = {}, []
    def mat(h):
        if h not in mats: m = bpy.data.materials.new(h); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*lin(h), 1); b.inputs["Roughness"].default_value = .75; me.materials.append(m); mats[h] = len(me.materials) - 1
        return mats[h]
    me.polygons.foreach_set("material_index", [mat(h) for h in C]); me.polygons.foreach_set("use_smooth", [True] * len(F)); me.update(); ob = bpy.data.objects.new("p", me); bpy.context.collection.objects.link(ob); w_, h_ = per * n * cw + (per - 1) * gap, nr * ch
    d = V3(0, sin(el), cos(el)); ctr = V3(w_ / 2 - cw / 2, -(nr - 1) * ch / cos(el) / 2 + ch / 2 - .95, 0); e = ctr + d * 60; bx = lambda v: (v[0], -v[2], v[1]); xx, yy = V3(1, 0, 0), np.cross(d, V3(1, 0, 0)); M = Matrix([[bx(xx)[i], bx(yy)[i], bx(d)[i], bx(e)[i]] for i in range(3)] + [[0, 0, 0, 1]]); cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.clip_end = 200; co = bpy.data.objects.new("c", cam); bpy.context.collection.objects.link(co); co.matrix_world = M; sc.camera = co; W_, H_ = int(w_ / cw * px), int(px * h_ / cw); cam.ortho_scale = max(w_, h_)
    ink = bpy.data.materials.new("ink"); ink.use_nodes = True; ink.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.01, .015, .03, 1)
    for s, x, y in lab: cu = bpy.data.curves.new("t", "FONT"); cu.body = s; cu.size = float(o.get("ink", .42)); cu.materials.append(ink); tx = bpy.data.objects.new("t", cu); bpy.context.collection.objects.link(tx); p = V3(x + .15, y, 0) - yy * .66 + d * 4; tx.matrix_world = Matrix([[bx(xx)[i], bx(yy)[i], bx(d)[i], bx(p)[i]] for i in range(3)] + [[0, 0, 0, 1]])
    wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*lin("#C4D2DE"), 1); bg.inputs[1].default_value = .85; sun = bpy.data.lights.new("s", "SUN"); sun.energy = 2.6; sun.angle = .08; so = bpy.data.objects.new("s", sun); bpy.context.collection.objects.link(so); so.rotation_euler = (math.radians(48), 0, math.radians(32))
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = int(o.get("spp", 8)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 2; sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y = W_, H_; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 88; f = os.path.join(OUT, f"work-{o.get('out', 'look')}.jpg"); sc.render.filepath = f; os.makedirs(OUT, exist_ok=True); bpy.ops.render.render(write_still=True); print("picture", os.path.basename(f), W_, H_, flush=True)
def check(P, names, o):
    """Per clip: how far wrist and forearm bend, whether the arms reach; per body: ground, how deep lower arms and the thing are in the body, how far the second hand is from the shaft."""
    zone = P.zone; W_ = np.array(P.body.w); near = W_[:, [BI[b + s] for b in ("arm", "fore", "hand", "thumb", "indx", "indt", "fing", "tip") for s in "LR"]].sum(axis=1); isarm = W_[:, [BI[b + s] for b in ("fore", "hand", "thumb", "indx", "indt", "fing", "tip") for s in "LR"]].sum(axis=1) > .9; Fb = [f for f, z in zip(P.body.f, zone) if not any(near[i] > .3 for i in f)]; shoes = np.array(sorted({i for f, z in zip(P.body.f, zone) if z == "shoes" for i in f})); D4 = [Vector(v) for v in ((0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0))]
    for name in names:
        c = CLIPS[name]; at, Q, short = baked(name); lp = c["loop"]; D = Q if not lp else np.vstack([Q, Q[:1]]); st = np.degrees(2 * np.arccos(np.clip(np.abs(np.sum(D[1:] * D[:-1], axis=2)), 0, 1))) * c["fps"]; fast = np.unravel_index(np.argmax(st), st.shape); seam = st[-1].max() / c["fps"] if lp else 0; inner = st[:-1].max() / c["fps"] if lp else 0; fn, meta, id = c["fn"], c["meta"], tool_of(name, o)
        print(f"{name}: {c['dur']} s, legs too short {short:.3f}, seam {seam:.1f} (inside {inner:.1f}) degrees, quickest {BONES[fast[1]]} {st.max():.0f} degrees a second at {fast[0] / c['fps'] / c['dur']:.2f}", flush=True)
        for a, w in getattr(fn, "worst", {}).items(): print(f"   arm {a}: forearm turned {math.degrees(w[0]):.0f}, wrist bent {math.degrees(w[1]):.0f}, sideways {math.degrees(w[2]):.0f}, too short by {w[3]:.2f}" if any(w) else f"   arm {a}: free")
        for w in o.get("who", "woman,man,kid,heavy,old").split(","):
            S = P.shape(w); n = int(o.get("n", 16)); low = 9; deep, tdeep, tlow, off = (0, ""), (0, ""), 9, 0
            for k in range(n):
                ph = k / n if lp else k / (n - 1); G, X = P.bones(w, *at(ph)); Pt = P.skin(w, G, X, S["P"], P.body.w); low = min(low, float(Pt[:, 1].min())); T = BVHTree.FromPolygons([Vector(p) for p in Pt], Fb); inside = lambda p: all(T.ray_cast(p, v, 3)[0] is not None for v in D4)
                for i in np.where(isarm)[0][::3]:
                    p = Vector(Pt[i]); h = T.find_nearest(p, .5)
                    if h[0] is not None and h[3] > deep[0] and (p - h[0]).dot(h[1]) < 0 and inside(p): deep = (h[3], f"{ph:.2f} {'L' if W_[i][[BI[b + 'L'] for b in ('fore', 'hand', 'fing', 'tip', 'thumb', 'indx', 'indt')]].sum() > .4 else 'R'} y{Pt[i][1]:.1f} z{Pt[i][2]:.1f}")
                for j, (kt, q) in enumerate(holds(id, G, X, meta)):
                    tlow = min(tlow, float(q[:, 1].min()))
                    for p in q[::max(1, len(q) // 160)]:
                        p = Vector(p); h = T.find_nearest(p, .8)
                        if h[0] is not None and h[3] > tdeep[0] and (p - h[0]).dot(h[1]) < 0 and inside(p): tdeep = (h[3], f"{ph:.2f} y{p[1]:.1f} z{p[2]:.1f}")
                    if j == 0 and isinstance(fn, flow) and fn.grab:
                        g = grip(id); s2 = "L" if g["side"] == "R" else "R"; M = V3(1 if s2 == "L" else -1, 1, 1); f2 = X["hand" + s2] + G["hand" + s2] @ (HANDPT["fist"] * M); A = X[g["bone"]] + G[g["bone"]] @ np.array(g["at"]); y = G[g["bone"]] @ g["Rg"][:, 1]; off = max(off, float(np.linalg.norm((f2 - A) - y * np.dot(f2 - A, y))))
            print(f"   {w}: lowest {low:.3f}" + (f", arm {deep[0]:.2f} in the body ({deep[1]})" if deep[0] > .03 else "") + (f", thing {tdeep[0]:.2f} in the body ({tdeep[1]})" if tdeep[0] > .03 else "") + (f", thing lowest {tlow:.2f}" if id else "") + (f", second hand {off:.2f} beside the shaft" if off else ""), flush=True)
if __name__ == "__main__":
    import clips_work as me, time; a = sys.argv[sys.argv.index("--") + 1:]; t_ = time.time(); opt = dict(x.split("=", 1) for x in a if "=" in x); do, names = a[0].split("+"), a[1].split(","); names = [n for n in me.CLIPS if OWNER["clip:" + n] == "clips_work"] if names == ["all"] else names; P_ = me.People(int(opt.get("q", 1)), [x for x in opt.get("beard", "").split(",") if x]); print("people ready", round(time.time() - t_, 1), flush=True)
    for n in names: me.CLIPS[n]["fn"](0); print("  made", n, round(time.time() - t_, 1), flush=True)
    if "check" in do: me.check(P_, names, opt); print("checked", round(time.time() - t_, 1), flush=True)
    if "look" in do: me.look(P_, names, opt)
    print("time", round(time.time() - t_, 1))
