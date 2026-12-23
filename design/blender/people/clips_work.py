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
#   tool = the thing for it (id of props_all.py); floor = the thing is pushed along its shaft until it touches the ground (a small child with a long broom).
# RUN (online)
#   any.py --online design/blender/people/build.py clips_work                                     -> out/people-clips_work.bin
#   any.py --online design/blender/people/clips_work.py look hammer,saw n=8 who=man turn=30       pictures of moments -> out/work-look.jpg
#   any.py --online design/blender/people/clips_work.py check all                                 joints, reach, ground, things and arms in the body, on five bodies
import sys, os, functools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from clips import *
import props_all as PR
import rig as _rig
_quat = _rig.quat
def even(R, k=16):
    """A turn in steps of 1/2048 (three hundredths of a degree), a third of a millimetre at the hand. Nobody sees it, and the file packs a quarter smaller: the clips have more moments for the same size."""
    return np.round(_quat(R) * 32767 / k) * k / 32767
def packed(): _rig.quat = even      # build.py asks rig for the turns it writes; only when it builds this file
if "clips_work" in sys.argv: packed()

# ====================================================================== tools ======================================================================
_FA, _FH = frame(ARM_DIR, ARM_H).T, frame(ARM_DIR, HAND_N).T; A_, B_ = float(np.linalg.norm(LU)), float(np.linalg.norm(LF)); LEN = A_ + B_; AD, PN, TH = ARM_DIR, -HAND_N, V3(0, 0, 1)
HANDPT = {"palm": AD * .30 + PN * .145, "fist": AD * .31 + PN * .120, "tips": AD * .60 + PN * .09, "wrist": AD * 0}      # places on the left hand, seen from the wrist
unq = PR.unquat; FG = lambda n: (*PR.GRIP[n][0], *PR.GRIP[n][1])
MOUTH, EYE, EAR = V3(0, CHIN + .175, .45), V3(0, CHIN + .39, .42), V3(-.285, CHIN + .47, .04)      # on the average head: lips, between the eyes, the right ear
def smin(a, b, s=.03): return (a + b - math.sqrt((a - b) ** 2 + s * s)) / 2
def _fore(at, pole, clav):
    """How the forearm lies, exactly as rig.solve finds it for an upright chest."""
    r = at - SH; Rc = rz(.42 * smooth(-.1, 1.0, r[1]) + clav[0]) @ ry(-.22 * smooth(.2, 1.0, r[2]) - clav[1]); S = J["clavL"] + Rc @ (SH - J["clavL"]); E, T, h, e = two_bone(S, at, UPPER, FORE, pole); return frame(T - E, h) @ _FA, E
class Thumb(float):
    """The thumb with three turns of its own (the same helper as in clips_moves.py): rig.solve asks for -c * .5, -c * .6 and c * .55 and gets exactly these three."""
    def __new__(cls, a, b, g): s = super().__new__(cls, g / .55); s.t = (float(a), float(b), float(g)); return s
    def __mul__(s, k): return s.t[2]
    def __neg__(s): return _Neg(s.t)
class _Neg:
    def __init__(s, t): s.t = t
    def __mul__(s, k): return s.t[0] if k == .5 else s.t[1]
raw = lambda c: c if isinstance(c, Thumb) else Thumb(-.5 * c, -.6 * c, .55 * c)      # as the kit does it: across the palm, round a shaft or against the index finger
LIES = [(0, -.45, .30, .15), (.34, -.45, .30, .15), (.45, .15, .45, .0), (.72, .21, .25, .03), (1.20, 1.14, -.60, .36), (2, 1.14, -.60, .36)]      # how far the fingers are bent -> where the thumb lies: beside them, on a fist in front of them (values of clips_moves.py)
def bare(c, bend):
    """The thumb of a hand that holds nothing: it lies with the fingers. Above .8 it is meant to pinch."""
    if isinstance(c, Thumb): return c
    k = smooth(.13, .32, bend) * (1 - smooth(.62, .8, c)); return Thumb(*(lerp(x, float(np.interp(bend, [r[0] for r in LIES], [r[i + 1] for r in LIES])), k) for i, x in enumerate(raw(c).t)))
def arm(at, pole=(.3, -.4, -1), fing=None, back=None, wrist=(0, 0, 0), curl=.35, index=None, clav=(-.13, 0)):
    """An arm as 20 numbers that can be mixed: the way from the shoulder to the wrist (direction, length), where the elbow points, the hand against the forearm, fingers, shoulder blade."""
    at, pole = np.array(at, float), unit(np.array(pole, float)); c = tuple(curl) if isinstance(curl, tuple) else (curl, curl, curl * .6); ix = index or (c[0] * .82, c[1] * .85); Rf, _ = _fore(at, pole, clav)
    R = Rf.T @ (frame(np.array(fing, float), np.array(back, float)) @ _FH) if fing is not None else axis(ARM_DIR, wrist[2]) @ axis(ARM_H, wrist[0]) @ axis((0, 0, 1), wrist[1]); q = quat(R); d = at - SH
    th = bare(c[2], c[0]).t; return np.r_[unit(d), np.linalg.norm(d), pole, q * (1 if q[3] >= 0 else -1), c[:2], th[0], ix, clav, th[1:]]
def arm_goal(a, b=None):
    """20 numbers -> what rig.solve wants. b: the same a little earlier: the hand comes after the arm."""
    b = a if b is None else b; at = SH + unit(a[:3]) * a[3]; pole = unit(a[4:7]); cl = tuple(a[16:18]); Rf, _ = _fore(at, pole, cl); R = Rf @ unq(b[7:11] / np.linalg.norm(b[7:11])); return dict(at=at, pole=pole, fing=R @ ARM_DIR, back=R @ HAND_N, curl=(float(b[11]), float(b[12]), Thumb(b[13], b[18], b[19])), index=tuple(b[14:16]), clav=cl)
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
OPEN, RELAX, SOFTF, CLOSED, PINCH = (.05, .08, .05, .04, .07), (.30, .36, .22, .24, .30), (.18, .22, .12, .14, .18), (1.18, .72, .50, 1.12, .70), (.55, .5, .9, .55, .5)      # fingers, tips, thumb, index finger, its tip

PHI = np.linspace(-pi, pi, 48, endpoint=False)
def elbow(C, Xc, X, Rh, hint, clav):
    """The place of the elbow for a wrist X and a hand turned Rh (left-handed terms, world; C, Xc the chest): the least bent wrist and forearm, near `hint`, not inside the body. -> for 48 places round the arm: cost and direction; the wrist and the hand in the chest's space; by how much the arm is too short"""
    at = J["chest"] + C.T @ (X - Xc); R = C.T @ Rh; r = at - SH; Rc = rz(.42 * smooth(-.1, 1.0, r[1]) + clav[0]) @ ry(-.22 * smooth(.2, 1.0, r[2]) - clav[1]); S = J["clavL"] + Rc @ (SH - J["clavL"]); d = at - S; L = np.linalg.norm(d); D = min(max(L, .05), (UPPER + FORE) * .9995); dr = d / L
    x = (UPPER ** 2 - FORE ** 2 + D * D) / (2 * D); h = math.sqrt(max(0, UPPER ** 2 - x * x)); hi = unit(np.array(hint, float)); u = hi - dr * np.dot(hi, dr); u = unit(u) if np.linalg.norm(u) > .05 else unit(np.cross(dr, V3(1, .2, 0))); v = np.cross(dr, u); P = np.cos(PHI)[:, None] * u + np.sin(PHI)[:, None] * v; E = S + dr * x + P * h; T = S + dr * D
    f = (T - E) / FORE; H = np.cross(P, dr); f /= np.linalg.norm(f, axis=1)[:, None]; H = H - f * np.sum(H * f, axis=1)[:, None]; H /= np.linalg.norm(H, axis=1)[:, None]; F = np.stack([f, H, np.cross(f, H)], axis=2) @ _FA; Q = np.transpose(F, (0, 2, 1)) @ R
    tr = np.trace(Q, axis1=1, axis2=2); w = np.stack([Q[:, 2, 1] - Q[:, 1, 2], Q[:, 0, 2] - Q[:, 2, 0], Q[:, 1, 0] - Q[:, 0, 1]], axis=1) @ AD; tw = 2 * np.arctan2(w, 1 + tr); hd = Q @ AD; flex = np.arctan2(hd @ PN, hd @ AD); dev = np.arcsin(np.clip(hd @ TH, -1, 1))
    c = (tw / 1.55) ** 4 + .12 * tw ** 2 + (flex / 1.05) ** 4 + .10 * flex ** 2 + (dev / .55) ** 4 + .2 * dev ** 2 + .9 * (1 - np.cos(PHI)) * min(1, h / .25) + 60 * np.maximum(0, .66 - E[:, 0]) * np.maximum(0, .55 - E[:, 2]) * (E[:, 1] < 5.0) + 14 * np.maximum(0, .42 - E[:, 0]) ** 2
    return c, P, at, R, float(max(0, L - (UPPER + FORE) * .9995))
def best_path(C, step, loop):
    """The cheapest way through a table (moments x choices); step(i): cost of every change from moment i to i + 1. Nothing jumps and nothing is decided too early."""
    n, m = C.shape; n -= 1 if loop else 0; order = list(range(n)) * (3 if loop else 1); D, back = C[0].copy(), []
    for a, b in zip(order, order[1:]): t = D[:, None] + step(a, b); k = np.argmin(t, axis=0); back.append(k); D = t[k, np.arange(m)] + C[b]
    j = int(np.argmin(D)); way = [j]
    for k in reversed(back): j = int(k[j]); way.append(j)
    way = way[::-1]; return way[n:2 * n] + [way[n]] if loop else way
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

VIEWS = {}      # from which side a clip is best seen (for the pictures)
class flow:
    """@flow("carry", 1.2, …) on a function p (0..1) -> (pose, things in the world): the arms are worked out for the whole clip at once. The base of `act`."""
    RATE = 60
    def __init__(s, name, dur, raw=None, loop=True, fps=24, tool=None, ref=None, grab=None, hint=None, roll=None, clav=None, aids=(), ref2=None, view=35, **meta):
        s.name, s.dur, s.loop, s.tool, s.grab, s.roll, s.aids, s.T = name, dur, loop, tool, grab, roll, aids, None; s.ref_, s.ref2 = ref, ref2; s.tool2 = PR.THINGS[tool][4] if tool else None; s.hint = {"L": (.45, -.75, -.45), "R": (.45, -.75, -.45), **(hint or {})}; s.clav = {"L": (-.06, 0), "R": (-.06, 0), **(clav or {})}; s.raw = raw; s.__module__ = act.__module__ if "act" in globals() else __name__; s.meta = meta; clip(name, dur, loop=loop, fps=fps, **meta)(s)
        if tool: CLIPS[name]["tool"] = CLIPS[name]["meta"]["tool"] = tool      # (the app takes it into the hand when somebody does this)
        VIEWS[name] = view
    @property
    def ref(s): g = grip(s.tool); return g["h"] if s.ref_ is None else np.array(s.ref_(g) if callable(s.ref_) else s.ref_, float)
    def make(s):
        N = round(s.dur * s.RATE); P = [s.raw(i / N) for i in range(N + 1)]; arms, s.worst = {}, {}
        for a in "LR":
            M = np.eye(3) if a == "L" else MX; rows = []; g = grip(s.tool) if s.tool else None; mine = bool(g) and g["side"] == a; second = bool(g) and bool(s.grab) and not mine; key, ref = "tool", s.ref if g else None; ch = []
            if s.tool2 and "tool2" in P[0][1] and grip(s.tool2)["side"] == a: g, key, mine, second = grip(s.tool2), "tool2", True, False; ref = g["h"] if s.ref2 is None else np.array(s.ref2, float)
            for o, V in P: (Cg, Cx), _ = trunk(o); ch.append((M @ Cg @ M, M @ Cx))
            def cand(i, psi):
                """Wrist and hand of the tool, of the second hand on its shaft (turned psi round it), or of a bare hand."""
                o, V = P[i]
                if mine and key in V:
                    p, R = V[key]; R = R @ ry(psi); G = R @ g["Rg"].T; X = p + R @ (g["h"] - ref) - G @ g["c"]; return M @ X, M @ G @ M
                if second and "tool" in V and "h" + a not in V:
                    p, R = V["tool"]; q = s.grab.get("at"); q = q(g) if callable(q) else q; th = unit(M @ (R[:, 1] * s.grab.get("thumb", 1))); x = unit(np.cross(th, V3(0, .3, 1))); f = math.cos(psi) * x + math.sin(psi) * np.cross(th, x); Rh = frame(f, np.cross(th, f)) @ _FH; c = V.get("slide", 0); return M @ (p + R @ (np.array(q, float) + V3(0, c, 0) - s.ref)) - Rh @ HANDPT["fist"], Rh
                if "h" + a in V: h = V["h" + a]; return h if len(h) == 2 else (h[:3], unq(h[3:]))
                return None
            free = s.roll if mine else (1.0 if second and "tool" in P[0][1] and "h" + a not in P[0][1] else None); psis = None; idx = range(N + 1)
            has = cand(0, 0) is not None; wt = [max(.03, V.get("on" + a, 1.0)) for _, V in P]; hint = lambda i: P[i][1].get("hint" + a, s.hint[a])
            if free is not None:      # first: how the hand (or the tool in it) is turned round the shaft
                PS = np.linspace(-pi, pi, 32, endpoint=False); C = np.array([[wt[i] * (elbow(*ch[i], *cand(i, q), hint(i), s.clav[a])[0].min() + (free * math.sin(q) ** 2 if mine else 0)) for q in PS] for i in idx]); d = np.abs(PS[:, None] - PS[None]); d = np.minimum(d, tau - d) ** 2 * 14
                w = PS[best_path(C, lambda a, b: d, s.loop)]; psis = np.arctan2(blur(np.sin(w), .09, s.RATE, s.loop), blur(np.cos(w), .09, s.RATE, s.loop))
            poles, at, Rs = None, [None] * (N + 1), [None] * (N + 1); worst = [(0, 0)] * 4; tr = []
            if has:
                El = [elbow(*ch[i], *cand(i, psis[i] if psis is not None else 0.0), hint(i), s.clav[a]) for i in idx]; way = best_path(np.array([w * e[0] for w, e in zip(wt, El)]), lambda a, b: 22 * (2 - 2 * El[a][1] @ El[b][1].T), s.loop); poles = blur(np.array([e[1][j] for e, j in zip(El, way)]), .05, s.RATE, s.loop); at = [e[2] for e in El]; Rs = [(e[3], e[4]) for e in El]
            for i, (o, V) in enumerate(P):
                k = V.get("on" + a, 1.0 if at[i] is not None else 0.0); A = o.get("arm" + a)
                if at[i] is not None and k > 0:
                    cl = V.get("clav" + a, s.clav[a]); own = (mine and key in V) or (second and "h" + a not in V); fg = V["fg" + a] if not own else (*g["fg"][0], *g["fg"][1]) if mine else (*PR.GRIP[s.grab.get("grip", "fist")][0], *PR.GRIP[s.grab.get("grip", "fist")][1]); p = unit(poles[i]); W_ = arm(at[i], p, Rs[i][0] @ AD, Rs[i][0] @ HAND_N, curl=(fg[0], fg[1], raw(fg[2]) if own else fg[2]), index=tuple(fg[3:5]), clav=cl)
                    tw, fl, dv = bends(at[i], p, Rs[i][0], cl); tr.append((i / N, k, tw, fl, dv, Rs[i][1], psis[i] if psis is not None else 0, p)); worst = [max(w, (abs(x), i / N)) if k > .8 else w for w, x in zip(worst, (tw, fl, dv, Rs[i][1]))]
                    if k < 1:
                        A = np.array(A, float); W_[7:11] *= 1 if np.dot(W_[7:11], A[7:11]) >= 0 else -1; A = A * (1 - k) + W_ * k
                    else: A = W_
                A = np.array(A, float); rows.append(A)
                if i and np.dot(rows[i][7:11], rows[i - 1][7:11]) < 0: rows[i][7:11] *= -1
            arms[a] = np.array(rows); s.worst[a] = (worst, tr)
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
                    if used and c in s.base: last = b; rows.append((t, b, None))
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
        for a in "LR": o["foot" + a] = foot_goal(at("foot" + a)); A = at("arm" + a).copy(); B = at("arm" + a, h); q = B[7:11] * (1 if np.dot(A[7:11], B[7:11]) >= 0 else -1); A[7:11] = q; A[11:16] = B[11:16]; A[18:] = B[18:]; o["arm" + a] = A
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
BLOW = V3(-.10, 3.34, 1.64); HAM = lambda p, e, x=.22: tl(p, (x, cos(e), -sin(e)), (0, sin(e), cos(e)))      # e: how steeply the striking face looks up (it looks where the fingers look)
AT = lambda e, lift=0, back=0: HAM(BLOW + V3(0, lift, -back), e); NAIL = lambda y=0: hw("L", (.42, 3.33 + y, 1.50), (-.55, -.20, .82), (-.10, -1, -.10))
act("hammer", 2.0, (0, dict(tool=AT(-.50, .42, .10), hips=(-.02, -.10, .0), hipsR=(.06, -.20, .0), spine=(.10, .02, 0), chest=(.08, -.06, .02), hL=NAIL())),
    (.18, dict(tool=thru(HAM((-.80, 4.70, 1.20), .10, .05)))), (.333, dict(tool=HAM((-1.10, 6.00, -.08), .85, .0), hips=(-.14, -.06, -.12), hipsR=(-.02, -.36, -.03), spine=(.0, -.12, .03), chest=(-.12, -.28, .06))),
    (.417, dict(tool=HAM((-1.10, 6.00, -.24), 1.0, .0), hips=(-.13, -.07, -.12))),
    (.625, dict(tool=hit(AT(-1.02), 2.4), hips=hit((.03, -.17, .10)), hipsR=(.14, -.10, .01), spine=(.18, .06, 0), chest=(.14, .10, -.02), hL=NAIL())),
    (.708, dict(tool=AT(-.68, .24, .03), hL=NAIL(.05), hips=(.02, -.14, .08))), (.917, dict(tool=AT(-.88, .12), hipsR=(.12, -.14, 0), spine=(.16, .02, 0), chest=(.12, .02, 0), hL=NAIL())),
    (1.125, dict(tool=HAM((-.76, 4.98, 1.16), .20, .06), hips=(-.08, -.09, -.02), hipsR=(.06, -.24, 0), spine=(.09, -.05, .01), chest=(.0, -.12, .03))),
    (1.333, dict(tool=hit(AT(-1.0), 2.2), hips=(.03, -.16, .08), hipsR=(.13, -.12, 0), spine=(.17, .05, 0), chest=(.13, .08, -.02))), (1.417, dict(tool=AT(-.76, .18, .02))), (1.625, dict(tool=AT(-.86, .14), hips=(.0, -.15, .06), head=(.05, 0, .12), chest=(.16, .04, 0))), (1.83, dict(tool=AT(-.70, .26, .04), head=(.0, 0, .0))),
    base=dict(footL=foot(.06, .40, .10), footR=foot(.10, -.34, .62), head=(0, 0, 0)), loop=True, fps=26, tool="hammer", ref=FACE, soft=dict(hipsR=(6, .8), spine=(6, .7), chest=(5.5, .66)), hint=dict(R=(.85, -.55, -.45), L=(.7, -.6, -.3)), at=.625,
    fix=lambda o, V, t, p: gaze(o, BLOW, 1, .68), aids=[((-.1, 1.64, 1.95), (1.7, 3.28, .9), "#B98550")])

def sawing(o, V, t, p):
    """The blade runs through the cut: the hand moves along it. V["pull"]: 0 pushed out, 1 pulled back."""
    k = V["pull"]; z = unit(V3(.03, -.46, .86)); cut = V3(-.54, 2.50, 1.42); y = V3(0, .86, .46); V["tool"] = (cut - z * lerp(.42, 1.36, k) + y * .10, turned(y, z)); gaze(o, cut + V3(.1, .05, 0), .9)
act("saw", 2.2, (0, dict(pull=.35, hips=(-.02, -.30, -.10), hipsR=(.46, -.16, -.03), spine=(.20, -.02, 0), chest=(.12, .02, -.02), hL=hw("L", (.40, 2.56, 1.42), (-.35, -.10, .90), (0, -1, 0)))),
    (.22, dict(pull=1, hips=(-.05, -.27, -.18), hipsR=(.40, -.24, -.04), chest=(.08, -.16, .03))), (.60, dict(pull=0, hips=(.02, -.35, -.02), hipsR=(.50, -.08, -.02), chest=(.16, .16, -.04))), (.98, dict(pull=1, hips=(-.05, -.27, -.18), hipsR=(.40, -.24, -.04), chest=(.08, -.16, .03))),
    (1.36, dict(pull=0, hips=(.02, -.35, -.02), hipsR=(.50, -.08, -.02), chest=(.16, .16, -.04))), (1.70, dict(pull=.55, hips=(.0, -.31, -.08), head=(.06, 0, .16))), (1.95, dict(pull=.22, head=(.02, 0, .04))),
    base=dict(footL=foot(.06, .52, .16), footR=foot(.16, -.58, .55), head=(0, 0, 0)), loop=True, fps=22, tool="saw", hint=dict(R=(.6, .25, -1), L=(.6, -.6, -.3)), fix=sawing, at=.6, aids=[((-.1, 2.36, 1.42), (2.4, .14, .6), "#D6AE78"), ((.75, 1.15, 1.42), (.16, 2.3, .8), "#8C5A34")])

# ====================================================================== the bakery ======================================================================
PIN = lambda x, y, z, a=0.0: tl((x, 3.13 + y, z), (cos(a), 0, -sin(a)), (sin(a) * 1, -.25, cos(a)))
act("bake", 2.4, (0, dict(tool=PIN(0, 0, .98), hips=(0, -.12, -.10), hipsR=(.12, 0, 0), spine=(.12, 0, 0), chest=(.10, 0, 0), footL=foot(.04, .28, .16), footR=foot(.06, -.38, .34))),
    (.42, dict(tool=PIN(0, 0, 1.66), hips=(.02, -.10, .20), hipsR=(.24, .02, .01), spine=(.20, 0, 0), chest=(.15, .02, -.02), footR=foot(.06, -.38, .34, pitch=.42))), (.86, dict(tool=PIN(.02, 0, 1.00, .12), hips=(-.02, -.13, -.10), hipsR=(.12, -.02, 0), spine=(.12, 0, 0), chest=(.10, -.03, 0), footR=foot(.06, -.38, .34))),
    (1.28, dict(tool=PIN(.12, 0, 1.62, .42), hips=(.07, -.10, .18), hipsR=(.23, .10, .02), spine=(.20, .04, 0), chest=(.15, .08, -.03), footR=foot(.06, -.38, .34, pitch=.42))), (1.66, dict(tool=PIN(.02, 0, 1.08, .2), hips=(-.02, -.12, -.08), hipsR=(.12, .02, 0), chest=(.08, .0, 0), spine=(.12, 0, 0), footR=foot(.06, -.38, .34))),
    (1.90, dict(tool=PIN(.0, .42, 1.12, 0), hips=(-.02, -.06, -.06), hipsR=(.06, 0, 0), spine=(.06, 0, 0), chest=(.0, 0, 0))), (2.08, dict(tool=hit(PIN(0, 0, 1.12, 0)), hips=(0, -.17, .02), hipsR=(.16, 0, 0), chest=(.14, 0, 0))), (2.18, dict(tool=PIN(0, .05, 1.08))),
    base=dict(head=(0, 0, 0)), loop=True, fps=21, tool="rollingpin", ref=lambda g: (0, g["hi"][1] / 2, 0), roll=.15, grab=dict(at=lambda g: g["h2"], thumb=-1), hint=dict(R=(.85, -.5, -.3), L=(.85, -.5, -.3)), fix=lambda o, V, t, p: gaze(o, V["tool"][0] + V3(0, 0, .1), .8), at=.42, aids=[((0, 1.5, 1.60), (2.8, 3.0, 1.35), "#D6AE78")])

BOWL = V3(.12, 3.52, 1.02)
def stirring(o, V, t, p):
    """Three round strokes, then the spoon is knocked off at the rim. V["up"]: how high it is lifted."""
    q = min(1, t / 2.15); a = tau * 3 * (q + .035 * sin(tau * q)) + .6; u = V["up"]; r = .19 * (1 - .5 * u); B = BOWL + V3(0, .02 * sin(a), 0); tip = B + V3(-r * cos(a) - .16 * u, .13 + .30 * u, r * sin(a) - .05 * u); V["tool"] = (tip, turned(V3(-.34 - .24 * cos(a), 1, -.24 + .24 * sin(a)), V3(.5, .1, 1)))
    V["hL"] = (B - V3(0, 0, 0) - V["hL"][1] @ HANDPT["palm"], V["hL"][1]); k = (1 - u) * .11; o["hipsR"] = (o["hipsR"][0], o["hipsR"][1] + .06 * (1 - u) * cos(a), o["hipsR"][2]); o["chest"] = (o["chest"][0] + k * sin(a), o["chest"][1] - k * cos(a), o["chest"][2] + .5 * k * cos(a)); gaze(o, B + V3(0, .2 * u, 0), .85)
act("stir", 2.8, (0, dict(up=(0,), hL=hw("L", BOWL, (-.72, .04, .70), (0, 1, 0)), hips=(-.10, -.05, .0), hipsR=(-.02, -.06, -.06), spine=(.05, 0, .05), chest=(.05, -.04, -.02))), (.72, dict(hips=(.10, -.05, .0), hipsR=(-.02, .06, .06), spine=(.05, 0, -.05))), (1.35, dict(up=(0,))),
    (1.43, dict(hips=(-.10, -.05, .0), hipsR=(-.02, -.06, -.06), spine=(.05, 0, .05))), (2.02, dict(hips=(.08, -.04, .0), hipsR=(-.03, .05, .06), spine=(.04, 0, -.04), up=thru((.35,)))), (2.22, dict(up=(1,), head=(-.05, 0, .10), chest=(-.02, -.04, -.03))), (2.36, dict(up=hit((.62,)))), (2.46, dict(up=(.95,))), (2.58, dict(up=hit((.62,)), head=(.0, 0, .0))), 
    base=dict(footL=foot(.0, .04, .16), footR=foot(.02, .06, .26), fgL=FG("flat"), head=(0, 0, 0)), loop=True, fps=20, tool="spoon", ref=(0, 0, 0), roll=.25, hint=dict(R=(1, .05, -.35), L=(1, -.5, -.4)), fix=stirring, at=.35)

# ====================================================================== broom and brush ======================================================================
def sweeping(o, V, t, p):
    """The bristles are on the ground at `tip`, the other end is over (x, z) = `top`: its height follows from the length."""
    L = grip("broom")["hi"][1]; a, (x, z) = np.array(V["tip"]), V["top"]; h = math.sqrt(L * L - (a[0] - x) ** 2 - (a[2] - z) ** 2); y = unit(V3(a[0] - x, -h, a[2] - z)); V["tool"] = (a, turned(y, (1, .1, .1))); gaze(o, (a[0] * .7, .2, a[2]), .85)
act("sweep", 1.7, (0, dict(tip=(-1.62, .0, 2.86), top=(.58, .98), hips=(-.17, -.26, .02), hipsR=(.16, -.20, -.03), spine=(.13, -.06, .02), chest=(.11, -.12, .06), footL=foot(.16, .30, .20, pitch=.14), footR=foot(.16, -.14, .48))),
    (.38, dict(tip=thru((-.72, .0, 3.44)))), (.66, dict(tip=thru((.10, .02, 3.50)), top=(.88, 1.06), hips=(.05, -.28, .02), hipsR=(.12, .20, .03), spine=(.10, .10, -.02), chest=(.08, .20, -.06), footL=foot(.16, .30, .20), footR=foot(.16, -.14, .48, pitch=.20))), (.86, dict(tip=(.42, .42, 3.34), hips=(.10, -.23, .06))),
    (1.18, dict(tip=thru((-.72, .34, 3.24)), footR=foot(.16, -.14, .48))), (1.50, dict(tip=(-1.68, .20, 2.76), top=(.58, .98), hips=(-.16, -.21, .02), hipsR=(.14, -.22, -.03), chest=(.09, -.14, .07), spine=(.11, -.06, .02))),
    base=dict(footL=foot(.16, .30, .20), footR=foot(.16, -.14, .48), head=(0, 0, 0)), loop=True, fps=27, tool="broom", ref=lambda g: (0, g["hi"][1], 0), roll=.8, grab=dict(at=(0, .56, 0), thumb=-1), hint=dict(R=(.8, -.35, -.5), L=(1, -.35, -.3)), fix=sweeping, floor=1, at=.5)

def pen(p, d, f):
    """The brush: tip at p, pointing to d, the hand reaching to f (the brush lies in the fist at half a right angle, between fingers and thumb)."""
    d, f = unit(np.array(d, float)), unit(np.array(f, float)); return tl(p, d, f - .63 * d)
WALL = 1.98; BR = lambda x, y, a, z=0.0: pen((x, y, WALL - z), (.06, sin(a), cos(a)), (.10, sin(a - .89), cos(a - .89))); POT = lambda x=.92, y=3.72, z=.72: hw("L", (x, y, z), (-.10, -.45, .88), (0, -.88, -.45), "fist")
act("paint", 3.4, (0, dict(tool=BR(-.62, 5.72, .95), hL=POT(), hips=(-.06, -.02, .08), hipsR=(-.02, -.10, -.02), spine=(-.02, -.04, 0), chest=(-.05, -.08, .06), footL=foot(.04, .10, .16), footR=foot(.04, -.10, .30))),
    (.60, dict(tool=BR(-.62, 3.85, .55), hips=(-.02, -.22, .06), hipsR=(.08, -.06, 0), spine=(.10, -.02, 0), chest=(.10, -.02, .0))), (.70, dict(tool=BR(-.50, 3.85, .45))), (1.22, dict(tool=BR(-.36, 5.75, .90), hips=(-.04, .0, .10), hipsR=(-.02, -.08, -.02), spine=(-.02, -.02, 0), chest=(-.06, -.06, .06))),
    (1.32, dict(tool=BR(-.30, 5.75, .98))), (1.80, dict(tool=BR(-.22, 4.10, .55, .02), hips=(.02, -.16, .06), hipsR=(.06, -.02, 0), chest=(.08, .02, 0))), (2.06, dict(tool=pen((.34, 3.95, 1.30), (.70, -.30, .65), (.20, -.75, .60)), hL=POT(.70, 3.74, 1.02), hips=(.08, -.10, .0), hipsR=(.06, .12, .02), spine=(.08, .06, 0), chest=(.08, .18, -.04))),
    (2.32, dict(tool=pen((.60, 3.10, 1.06), (.70, -.58, .42), (.05, -.95, .28)), hipsR=(.08, .14, .02), chest=(.14, .24, -.06))), (2.50, dict(tool=pen((.54, 3.38, 1.06), (.70, -.58, .42), (.05, -.95, .28)))), (2.66, dict(tool=pen((.48, 3.30, 1.12), (.72, -.54, .43), (.05, -.94, .30)))), (3.02, dict(tool=pen((-.05, 4.60, 1.50), (.20, .30, .90), (.20, -.45, .85)), hL=POT(), hips=(.0, -.05, .04), spine=(.0, .0, 0), chest=(-.02, .0, .02), hipsR=(-.02, -.06, 0))),
    base=dict(head=(0, 0, 0)), loop=True, fps=15.5, tool="brush", ref=lambda g: (0, g["hi"][1], 0), hint=dict(R=(.8, -.6, -.3), L=(.7, -.6, -.5)), fix=lambda o, V, t, p: (V.update(fgL=FG("fist")), gaze(o, V["tool"][0], .85)), at=.4, view=125, aids=[((-.5, 3.3, 2.06), (1.9, 6.2, .10), "#E9DDC4")])

# ====================================================================== the garden ======================================================================
PULL = lambda s, y, z: (lambda m: hw(s, (.17 * m, y, z), (-.20 * m, -.75, .60), (-.85 * m, -.35, -.2), "fist"))(1 if s == "L" else -1)      # both hands round the leaves of one plant
act("harvest", 2.6, (0, dict(hR=PULL("R", 1.26, 1.34), hL=PULL("L", 1.36, 1.34), look=(0, .5, 1.6), fgL=OPEN, fgR=OPEN, hips=(0, -.92, -.52), hipsR=(.80, 0, 0), spine=(.30, 0, 0), chest=(.14, 0, 0))),
    (.20, dict(hR=PULL("R", .72, 1.42), hL=PULL("L", .86, 1.40), fgL=OPEN, fgR=OPEN, hips=(0, -1.24, -.48), hipsR=(.88, 0, 0), spine=(.36, 0, 0), chest=(.18, 0, 0))), (.30, dict(fgL=CLOSED, fgR=CLOSED)),
    (.44, dict(hR=PULL("R", .94, 1.32), hL=PULL("L", 1.08, 1.30), hips=(-.05, -1.10, -.62), hipsR=(.80, .0, .05), spine=(.28, 0, -.03), chest=(.06, 0, -.04), head=(-.08, 0, .08))), (.56, dict(hR=PULL("R", .80, 1.38), hL=PULL("L", .94, 1.36), hips=(.02, -1.20, -.54), hipsR=(.86, .0, -.02), spine=(.34, 0, .02), chest=(.15, 0, .02), head=(-.02, 0, -.04))),
    (.76, dict(hR=PULL("R", 1.06, 1.24), hL=PULL("L", 1.20, 1.22), hips=(-.02, -1.02, -.74), hipsR=(.76, .0, .02), spine=(.20, 0, 0), chest=(-.02, 0, 0), head=(-.14, 0, .06))), (.92, dict(hR=thru(hw("R", (-.20, 2.42, 1.42), (.32, -.20, .92), (.82, .25, -.3), "fist")), hL=thru(hw("L", (.20, 2.54, 1.42), (-.32, -.20, .92), (-.82, .25, -.3), "fist")), look=(0, 2.6, 1.8))),
    (1.08, dict(hR=hw("R", (-.19, 3.92, 1.24), (.35, .34, .88), (.80, .45, -.3), "fist"), hL=hw("L", (.19, 4.02, 1.24), (-.35, .34, .88), (-.80, .45, -.3), "fist"), look=(0, 4.2, 1.5), hips=(0, -.10, -.22), hipsR=(-.06, 0, 0), spine=(-.08, 0, 0), chest=(-.16, 0, 0), head=(-.04, 0, .04), footL=foot(.16, .10, .32, pitch=-.30), footR=foot(.16, -.02, .34, pitch=-.24))),
    (1.26, dict(hR=hw("R", (-.19, 3.66, 1.14), (.35, .30, .90), (.80, .45, -.3), "fist"), hL=hw("L", (.19, 3.74, 1.14), (-.35, .30, .90), (-.80, .45, -.3), "fist"), look=(.05, 3.9, 1.4), hips=(.04, -.16, -.04), hipsR=(.04, 0, .03), spine=(.02, 0, -.02), chest=(-.08, 0, -.02), head=(.02, 0, .16), footL=foot(.16, .10, .32), footR=foot(.16, -.02, .34))),
    (1.48, dict(hR=HOLD, hL=HOLD, look=(.1, 3.9, 1.4), hips=(.03, -.13, -.05), head=(.05, 0, -.08))), (1.88, dict(hR=hw("R", (.62, 1.98, 1.00), (.45, -.70, .5), (.6, .3, -.5), "fist"), hL=hw("L", (1.12, 1.94, .80), (-.05, -.85, .5), (-.75, -.1, -.4), "fist"), look=(1.25, 1.8, 1.9), hips=(.14, -.70, -.34), hipsR=(.52, .36, -.02), spine=(.20, .20, -.04), chest=(.12, .22, -.08), head=(0, 0, 0))),
    (2.00, dict(fgL=OPEN, fgR=OPEN)), (2.22, dict(hR=thru(hw("R", (.26, 2.20, 1.20), (.35, -.50, .75), (.6, -.3, -.5), "fist")), hL=thru(hw("L", (.80, 2.30, 1.12), (-.15, -.5, .8), (-.5, -.8, -.2), "fist")), look=(.35, 1.0, 1.8))),
    base=dict(footL=foot(.16, .10, .32), footR=foot(.16, -.02, .34), head=(0, 0, 0)), loop=True, fps=15, hint=dict(R=(.9, -.2, -.5), L=(.9, -.2, -.5)), soft=dict(hipsR=(5, .75), spine=(4.5, .66), chest=(4.2, .6)), at=.92)

DIP = lambda y, z=.86: hw("L", (-.76, y, z), (-.62, -.72, .30), (-.50, .30, -.75), "tips"); THROW = lambda x, y, z, f, palm: hw("L", (x, y, z), f, palm, "tips")
act("sow", 2.4, (0, dict(tool=tl((-1.12, 3.42, .74), (0, 1, 0), (.10, 0, 1)), hL=DIP(2.90), fgL=CLOSED, look=(-1.0, 2.7, 1.7), hips=(-.08, -.16, .0), hipsR=(.08, -.28, .02), spine=(.12, -.18, .02), chest=(.14, -.30, .08), footL=foot(.02, .24, .20), footR=foot(.04, -.24, .40))),
    (.26, dict(hL=thru(THROW(-.05, 3.62, 1.30, (-.25, -.10, .95), (-.90, .10, -.25))), look=(.6, 2.0, 2.6))), (.50, dict(hL=thru(THROW(1.05, 3.98, 1.72, (.45, .06, .90), (-.60, .75, .15))), fgL=(.30, .3, .2, .25, .2), hips=(.12, -.05, .10), hipsR=(-.02, .16, -.02), spine=(-.02, .10, -.02), chest=(-.05, .22, -.05), footR=foot(.04, -.24, .40, pitch=.45))),
    (.68, dict(hL=THROW(2.05, 4.32, .95, (.92, .14, .36), (-.10, .92, .25)), fgL=(-.10, -.05, -.4, -.12, -.05), look=(1.6, 1.0, 3.2))), (1.0, dict(hL=THROW(2.02, 4.08, .66, (.95, -.12, .26), (.0, .90, .35)), hips=(.13, -.06, .10), chest=(-.05, .26, -.05), head=(.0, .0, .06), look=(1.4, .6, 3.2))),
    (1.50, dict(hL=thru(THROW(.70, 3.52, 1.42, (-.10, -.30, .94), (-.90, .10, -.10))), fgL=RELAX, hips=(.0, -.10, .04), footR=foot(.04, -.24, .40), head=(0, 0, 0))), (1.92, dict(hL=DIP(3.02), fgL=OPEN, look=(-1.0, 2.7, 1.7), hips=(-.08, -.15, .0), hipsR=(.08, -.28, .02), spine=(.11, -.18, .02), chest=(.13, -.30, .08))),
    (2.14, dict(hL=DIP(2.78), fgL=CLOSED)), base=dict(head=(0, 0, 0)), loop=True, fps=18, tool="feedbucket", hint=dict(R=(.7, -.4, -.8), L=(.6, -.7, -.3)), at=.68)

FEED = lambda x, y, z, a=.05: hw("L", (x, y, z), (a, -.40, .90 - .3 * abs(a)), (-.5 * a, .80, .45), "tips")
act("feed", 2.6, (0, dict(tool=tl((-1.10, 2.92, .84), (0, 1, 0), (.15, 0, 1)), hL=FEED(-.16, 2.78, 1.26, -.2), fgL=(.6, .5, .4, .55, .5), look=(.3, .2, 2.6), hips=(-.05, -.30, -.24), hipsR=(.36, -.16, .0), spine=(.20, -.08, 0), chest=(.10, -.12, .03), footL=foot(.12, .34, .24), footR=foot(.10, -.24, .40))),
    (.16, dict(hL=FEED(-.24, 2.66, 1.10, -.2), hips=(-.05, -.34, -.27))), (.36, dict(hL=hit(FEED(.40, 2.92, 2.02, .1), 1.7), fgL=(-.05, 0, -.2, -.05, 0), head=(.0, .04, .08), hips=(.02, -.50, -.26), hipsR=(.46, .02, .0), chest=(.16, .06, -.01))), (.60, dict(hL=FEED(.16, 2.66, 1.22, .1), fgL=(.35, .3, .2, .3, .3), hips=(.0, -.34, -.24), hipsR=(.38, .0, .0), chest=(.10, -.02, .0))),
    (.86, dict(hL=hit(FEED(1.32, 3.02, 1.62, .55), 1.7), fgL=(-.05, 0, -.2, -.05, 0), head=(.0, .08, -.08), look=(1.2, .2, 2.4), hips=(.10, -.48, -.24), hipsR=(.42, .18, -.02), spine=(.20, .08, 0), chest=(.14, .18, -.05))), (1.00, dict(hL=FEED(1.26, 2.90, 1.56, .5))), (1.12, dict(hL=FEED(1.32, 3.02, 1.60, .55))), (1.24, dict(hL=FEED(1.24, 2.92, 1.54, .5), look=(.9, .2, 2.4))),
    (1.46, dict(hips=(.03, -.26, -.20), hipsR=(.32, .02, .02), spine=(.18, .0, 0), chest=(.08, .02, .0), look=(.4, .2, 2.4), head=(.02, 0, .14))), (1.94, dict(hL=hw("L", (-.70, 2.62, .92), (-.55, -.75, .36), (-.50, .30, -.75), "tips"), fgL=OPEN, look=(-.4, 2.2, 1.2), hips=(-.08, -.30, -.26), hipsR=(.38, -.18, .0), chest=(.16, -.24, .06), spine=(.22, -.12, 0), head=(0, 0, 0))), (2.14, dict(hL=hw("L", (-.72, 2.38, .92), (-.55, -.75, .36), (-.50, .30, -.75), "tips"), fgL=CLOSED)), (2.38, dict(look=(.2, .4, 2.4))),
    base=dict(head=(0, 0, 0)), loop=True, fps=17, tool="feedbucket", hint=dict(R=(.8, -.3, -.7), L=(.8, -.4, -.5)), at=.36)

POUR = lambda x, y, z, a, yaw=0.0: tl((x, y, z), ry(yaw) @ V3(0, cos(a), sin(a)), ry(yaw) @ V3(0, -sin(a), cos(a)))
act("water", 3.2, (0, dict(tool=POUR(-1.18, 3.42, .80, .28, -.22), look=(-1.2, .3, 2.6), hips=(.06, -.08, .0), hipsR=(.04, -.14, -.04), spine=(.06, -.06, -.05), chest=(.08, -.10, -.06), armL=hung(-.12, .50, .35, curl=.18))),
    (.30, dict(tool=POUR(-1.14, 3.56, .98, .56, -.22), chest=(.10, -.10, -.08))), (1.10, dict(tool=POUR(-.84, 3.60, 1.26, .58, -.02), look=(-.6, .3, 2.9), hips=(.09, -.10, .04), hipsR=(.06, -.02, -.05), armL=hung(-.02, .58, .30, curl=.18))), (1.95, dict(tool=POUR(-.52, 3.58, 1.32, .55, .18), look=(.3, .3, 2.8), hips=(.06, -.11, .03), hipsR=(.06, .12, -.03), spine=(.08, .08, -.04), chest=(.10, .14, -.06), armL=hung(-.30, .52, .40, curl=.2))),
    (2.35, dict(tool=POUR(-.76, 3.42, 1.14, .05, .04), look=(-.2, .5, 2.6), hips=(.0, -.05, .0), chest=(.02, .04, -.04))), (2.80, dict(tool=POUR(-1.14, 3.30, .74, .0, -.18), look=(-1.0, .4, 2.5), hips=(.04, -.06, -.02), hipsR=(.02, -.12, -.03), spine=(.04, -.06, -.04), chest=(.03, -.08, -.05), armL=hung(.06, .42, .30, curl=.2))),
    base=dict(footL=foot(.10, .10, .22), footR=foot(.08, -.08, .36), head=(0, 0, 0)), loop=True, fps=15, tool="wateringcan", hint=dict(R=(.8, -.3, -.6)), soft=dict(armL=(2.5, .5)), tilt=1, at=.4)

# ====================================================================== the river ======================================================================
ROD = lambda x, y, z, e, a=-.11: tl((x, y, z), (sin(a) * cos(e), sin(e), cos(a) * cos(e)), (sin(a) * sin(e), -cos(e), cos(a) * sin(e)))      # e: how steeply the rod stands; the reel hangs below it
FLOAT = V3(-.6, .3, 6.5); REST = ROD(-.36, 3.36, .84, .80)
act("fish", 4.8, (0, dict(tool=REST, onL=1, armL=hung(.55, .30, .55, curl=.2), look=FLOAT, hips=(-.04, -.04, -.02), hipsR=(-.02, -.16, .0), spine=(.03, .02, 0), chest=(.0, .02, .0))), (.10, dict(onL=1)), (.30, dict(onL=0)),
    (.50, dict(tool=ROD(-.84, 5.02, .30, 2.10, .12), hips=(-.13, -.02, -.16), hipsR=(-.05, -.34, -.03), spine=(-.03, -.12, .03), chest=(-.12, -.24, .06), footL=foot(.02, .34, .08, pitch=-.18))), (.62, dict(tool=ROD(-.84, 5.04, .22, 2.24, .12))),
    (.873, dict(tool=hit(ROD(-.36, 4.10, 1.22, .52, -.07), 2.0), onL=0, hips=(.05, -.12, .14), hipsR=(.10, -.06, .01), spine=(.12, .06, 0), chest=(.12, .10, -.02), footL=foot(.02, .34, .08))), (1.05, dict(tool=ROD(-.36, 3.96, 1.14, .68, -.07))), (1.22, dict(onL=1)), (1.44, dict(tool=ROD(-.36, 3.40, .86, .78), hips=(-.02, -.05, .0), hipsR=(-.02, -.14, .0), spine=(.03, .02, 0), chest=(-.02, .02, 0))),
    (2.0, dict(tool=ROD(-.36, 3.36, .85, .76), hips=(-.09, -.05, -.02), hipsR=(-.02, -.18, .04), spine=(.04, .02, -.03), chest=(.02, .02, -.01), head=(.0, 0, .08))), (2.44, dict(tool=ROD(-.36, 3.36, .85, .80), head=(.02, .0, -.04), look=FLOAT)), (2.60, dict(tool=hit(ROD(-.35, 3.34, .92, .64), 1.4), head=(.06, 0, 0), chest=(.06, .04, 0))), (2.74, dict(tool=ROD(-.36, 3.36, .88, .76), hips=(-.02, -.10, .02))),
    (2.95, dict(tool=hit(ROD(-.38, 3.80, .66, 1.22), 1.7), hips=(-.06, -.24, -.22), hipsR=(-.10, -.16, 0), spine=(-.08, 0, 0), chest=(-.14, .02, 0), head=(0, 0, 0), footL=foot(.02, .34, .08, pitch=-.12))), (3.22, dict(tool=ROD(-.38, 3.54, .76, 1.0), hips=(-.02, -.18, -.10), chest=(-.04, .06, -.04))), (3.54, dict(tool=ROD(-.38, 3.80, .66, 1.24), hips=(-.08, -.22, -.22), chest=(-.14, -.04, .05), look=(-.5, 1.5, 5.5))),
    (3.92, dict(tool=ROD(-.36, 3.50, .80, .94), hips=(-.04, -.05, -.03), hipsR=(-.03, -.16, 0), spine=(.0, .02, 0), chest=(-.05, .02, 0), look=(-.5, 1.8, 5.0), head=(-.02, 0, .10), footL=foot(.02, .34, .08))), (4.50, dict(look=FLOAT, head=(0, 0, 0), tool=REST, chest=(.0, .02, .0), spine=(.03, .02, 0))),
    base=dict(footL=foot(.02, .34, .08), footR=foot(.06, -.16, .55), head=(0, 0, 0)), loop=True, fps=11.5, tool="fishingrod", roll=.35, grab=dict(at=lambda g: g["h2"], thumb=1), hint=dict(R=(.6, -.6, -.7), L=(.6, -.8, -.4)), at=.87)

# ====================================================================== paper ======================================================================
ASIDE = .42      # how far to its left somebody reads and writes: from behind the player sees the book beside the body
def aside(o, k=.36):
    s, c = o["spine"], o["chest"]; o["spine"] = (s[0], s[1] + k * .45, s[2]); o["chest"] = (c[0], c[1] + k * .55, c[2])
def reading(o, V, t, p):
    """The book lies on both palms; the eyes go along the lines."""
    B = np.array(V["book"]); a = V["lean"]; aside(o)
    for s, m in (("L", 1), ("R", -1)): T = ry(ASIDE * m); Rh = T @ frame(V3(-.16, .05 + a, 1), V3(.10, -1, .05)) @ _FH; V["h" + s] = (T @ (B * V3(m, 1, 1) + V3(.215, 0, 0)) - Rh @ HANDPT["palm"], Rh); V["fg" + s] = FG("flat")
    x = V["line"]; gaze(o, ry(ASIDE) @ (B + V3(x, .35, .15)), .95, .66); o["head"] = (o["head"][0], o["head"][1] + x * .35, o["head"][2])
act("read", 6.0, (0, dict(book=(0, 4.22, 1.06), lean=.10, line=.26, hips=(.07, .0, .01), hipsR=(-.02, .03, .05), spine=(.03, 0, -.03), chest=(.0, 0, -.02))), (1.1, dict(line=-.26)), (1.4, dict(line=.26, hips=(.08, .0, .01))), (2.3, dict(line=-.26, head=(0, 0, .0), book=(0, 4.19, 1.06))), (2.6, dict(line=.24)), (3.0, dict(line=.0, book=(0, 4.22, 1.06), head=(0, 0, .02))),
    (3.35, dict(book=(0, 4.50, .98), lean=.24, line=.0, head=(-.10, 0, .16), chest=(-.09, 0, .02), hips=(-.02, .0, -.02), hipsR=(-.04, -.02, -.03), spine=(.0, 0, .02), footR=foot(-.03, .12, .28))), (3.50, dict(chest=(.01, 0, .02), head=(.04, 0, .12))), (3.66, dict(chest=(-.08, 0, .02), head=(-.08, 0, .14))), (3.82, dict(line=.10, chest=(.01, 0, .02), head=(.04, 0, .10))), (3.98, dict(chest=(-.07, 0, .03), head=(-.06, 0, .14), footR=foot(-.03, .12, .28))), (4.16, dict(line=-.10, chest=(.0, 0, .02), hips=(-.05, .0, .0), footR=foot(.02, .20, .30, y=.05, pitch=.25))), (4.5, dict(footR=foot(.05, .24, .36), book=(0, 4.22, 1.04), lean=.10, line=.26, head=(.02, 0, .0), hips=(-.06, .0, .01), hipsR=(-.02, -.03, -.05), spine=(.03, 0, .03), chest=(.0, 0, .02))), (5.45, dict(line=-.26, hips=(-.05, 0, .01), footR=foot(.05, .24, .36))), (5.72, dict(footR=foot(.0, .17, .32, y=.05, pitch=.2))),
    base=dict(footL=foot(-.05, -.02, .15), footR=foot(-.03, .12, .28), head=(0, 0, 0)), loop=True, fps=9.5, tool="book", hint=dict(R=(1, -.6, -.3), L=(1, -.6, -.3)), fix=reading, soft=dict(line=None), at=1.1)

def writing(o, V, t, p):
    """The point of the pencil is on the page: V["pen"] = (along the line, up the page, height) in centimetres of the notebook."""
    T = ry(ASIDE); aside(o); X, Rh = V["hL"]; X, Rh = T @ X, T @ Rh; V["hL"] = X, Rh; g = grip("notebook"); O = X + Rh @ np.array(g["at"]); Rp = Rh @ g["Rg"]; x, z, h = V["pen"]; busy = V["busy"]; tip = O + Rp @ (V3(x + .25 * busy * sin(tau * 11 * p), 1.25 + h, z + .85 * busy * sin(tau * 14 * p)) * PR.CM); V["tool2"] = (tip, T @ turned(V3(-.42, .80, -.42) + V3(.05, 0, .1) * busy * sin(tau * 14 * p), V3(.3, .2, .9))); V["fgL"] = FG("flat"); gaze(o, V["look"] if V["think"] > .99 else np.array(V["look"]) * V["think"] + tip * (1 - V["think"]), .9)
act("write", 3.6, (0, dict(hL=hw("L", (.12, 4.08, 1.06), (-.55, .16, .82), (-.25, 1, -.20)), pen=(4.8, 3, 0), busy=1, think=0, hips=(.07, .0, .01), hipsR=(-.02, .0, .05), spine=(.04, 0, -.03), chest=(.04, .0, -.02))), (.80, dict(pen=(-4.5, 3, 0), busy=1)), (.88, dict(busy=0, pen=(-4.5, 3, .6))), (1.08, dict(pen=(4.8, .8, .6), busy=0)), (1.16, dict(pen=(4.8, .8, 0), busy=1)), (1.75, dict(pen=(-2.4, .8, 0), busy=.8)), (1.85, dict(busy=0, pen=(-2.8, .8, 1.0))), (1.95, dict(pen=hit((-2.8, .8, 0)), think=0, look=(-1.8, 6.6, 3.0))),
    (2.30, dict(pen=(-3.5, 1.0, 5.0), think=1, look=(-1.8, 6.6, 3.0), head=(0, 0, .12), hips=(.04, .02, .0), chest=(-.05, -.05, .03))), (2.62, dict(footL=foot(-.05, -.02, .15), footR=foot(-.03, .12, .28), hips=(.0, .0, -.02))), (2.85, dict(think=1, pen=(-3.0, 1.2, 6.4), head=(-.08, 0, .04), look=(-1.2, 6.6, 3.2), chest=(-.12, .05, .0), hips=(.02, .20, .04), footL=foot(-.05, -.02, .15, pitch=.34), footR=foot(-.03, .12, .28, pitch=.34))), (3.05, dict(head=(-.06, 0, 0), hips=(.05, .0, .02), footL=foot(-.05, -.02, .15), footR=foot(-.03, .12, .28))), (3.30, dict(pen=(4.8, 3, 1.2), busy=0, think=0, chest=(.04, .0, -.02), head=(0, 0, 0))), (3.52, dict(pen=(4.8, 3, 0), busy=1)),
    base=dict(footL=foot(-.05, -.02, .15), footR=foot(-.03, .12, .28), head=(0, 0, 0)), loop=True, fps=17, tool="notebook", ref2=(0, 0, 0), hint=dict(R=(1, -.35, -.3), L=(1, -.6, -.4)), fix=writing, at=.5)

def phoning(o, V, t, p):
    """The phone stays at the ear, whatever the head does."""
    G, X = trunk(o)[1]; V["tool"] = (on_head(o, EAR + V3(-.165, -.17, .13)), G @ turned(V3(-.14, .80, -.56), V3(-1, -.10, .10)))
act("phone", 4.4, (0, dict(hips=(-.07, .0, .01), hipsR=(-.02, .02, -.05), spine=(.02, 0, .03), chest=(-.02, .02, .03), neck=(.06, .04, .02), head=(.02, .06, .08), armL=PR and hung(-.02, .10, .25), onL=1, hL=hw("L", (.80, 3.50, .05), (-.36, -.52, .78), (-.90, -.10, -.42), "palm"), fgL=RELAX)), (.7, dict(head=(.10, .0, .10), chest=(.0, .0, .03))), (1.0, dict(head=(.0, -.04, .08))),
    (1.30, dict(hL=HOLD, head=(.0, .02, .06), hips=(-.05, .0, .01))), (1.62, dict(hL=hw("L", (.95, 4.05, 1.10), (.30, .25, .92), (-.25, .95, .10), "palm"), fgL=OPEN, chest=(-.05, .10, -.02), hips=(.06, .0, .03), hipsR=(-.02, .08, .04), spine=(.02, 0, -.03), head=(-.06, .10, -.02))), (1.86, dict(hL=hw("L", (1.02, 3.92, 1.05), (.35, .10, .92), (-.25, .95, .10), "palm"), head=(.05, .10, .0))), (2.10, dict(hL=hw("L", (1.06, 4.16, 1.10), (.40, .28, .90), (-.25, .92, .15), "palm"), head=(-.05, .14, -.04), chest=(-.06, .12, -.03))),
    (2.40, dict(hL=hw("L", (1.02, 3.95, 1.02), (.35, .10, .92), (-.25, .95, .10), "palm"), head=(.06, .10, .02))), (2.85, dict(hL=HOLD, head=(.02, .06, .04))), (3.35, dict(hL=hw("L", (.80, 3.50, .05), (-.36, -.52, .78), (-.90, -.10, -.42), "palm"), fgL=RELAX, hips=(-.07, .0, .01), hipsR=(-.02, .02, -.05), spine=(.02, 0, .03), chest=(-.02, .02, .03))), (3.7, dict(head=(.12, .06, .08))), (3.95, dict(head=(.02, .06, .08))),
    base=dict(footL=foot(-.03, .12, .28), footR=foot(-.06, -.02, .14)), loop=True, fps=12, tool="phone", hint=dict(R=(.55, -.8, .0), L=(1, -.25, -.6)), fix=phoning, at=.5)

# ====================================================================== lifting, carrying, handing over ======================================================================
KNEEL = dict(footL=foot(.02, .52, .16), footR=foot(.02, -.92, .12, y=.08, pitch=.92))
act("pick_up", 1.6, (.14, dict(look=(-.45, .2, 1.1), lookk=.7, hips=(.05, .0, -.02), chest=(-.06, .0, -.03), armR=hung(-.12, .16, .35), armL=hung(.20, .34, .5), footR=HOLD, footL=HOLD)), (.30, dict(footR=foot(.02, -.50, .14, y=.10, pitch=.55), armR=hung(.70, .34, .25))),
    (.38, dict(onR=.5, hR=hw("R", (-.62, 1.70, 1.12), (.12, -.80, .55), (.55, -.30, -.75), "fist"), fgR=OPEN)), (.50, dict(**KNEEL, lookk=1, hips=(-.02, -1.66, -.20), hipsR=(.50, -.10, -.02), spine=(.34, -.06, 0), chest=(.20, -.10, .08), onR=.9, hR=hw("R", (-.46, .42, 1.02), (.12, -.85, .50), (.55, -.30, -.75), "fist"), fgR=OPEN, onL=1, hL=hw("L", (.50, 2.08, 1.24), (-.62, -.40, .68), (-.10, -1, -.35), "palm"), fgL=SOFTF)),
    (.64, dict(onR=1, hR=hw("R", (-.44, .30, 1.04), (.12, -.85, .50), (.55, -.30, -.75), "fist"), fgR=(.62, .85, .8, .5, .9), hips=(-.02, -1.74, -.18), footL=HOLD, footR=HOLD, hipsR=HOLD, chest=HOLD, spine=HOLD, hL=HOLD, onL=1)), (.80, dict(hL=hw("L", (.68, 2.98, 1.22), (-.55, -.50, .66), (-.10, -1, -.35), "palm"), onL=.9)),
    (.96, dict(look=(-.40, 3.2, 1.2), hR=thru(hw("R", (-.44, 2.55, 1.00), (.15, -.45, .88), (.75, -.2, -.6), "fist")), hips=(.02, -.42, -.04), hipsR=(.16, .02, 0), onL=0, footL=foot(.0, .30, .15), footR=foot(-.01, -.30, .20, pitch=.30))),
    (1.18, dict(hR=hw("R", (-.42, 3.66, .92), (.12, .05, 1), (.95, .1, -.15), "fist"), fgR=HOLD, onR=1, lookk=.9, hips=(.05, .02, .01), hipsR=(-.05, .03, .03), spine=(-.02, 0, -.02), chest=(-.08, .0, -.03), footL=foot(-.05, .06, .14), footR=foot(-.02, .06, .26))), (1.32, dict(onR=.8, lookk=.6, footL=BASE["footL"], footR=BASE["footR"])), (1.52, "base"),
    hint=dict(L=(1, -.45, -.15)), at=.64)

CARRY_T, CARRY_V = 1.18, 3.35
def carrying(p):
    """A load in front of the body: short soft steps, the back leans against the weight, the trunk stays quiet."""
    o = gait(p, CARRY_V, CARRY_T, stance=.65, lift=.24, width=-.10, y=-.185, bob=.045, ahead=.46, yaw=.07, roll=.045, sway=.085, lean=-.06, twist=.02, strike=-.22, push=.62, headb=.4); b = cos(tau * 2 * (p - .40))
    for s in "LR": d = PR._front(p); o["arm" + s] = arm(**{**d, "at": d["at"] + V3(0, .025 * b, 0), "clav": (.02 - .02 * b, 0), "curl": (*d["curl"][:2], raw(d["curl"][2]))})
    return o, {}
flow("carry", CARRY_T, carrying, fps=24, v=CARRY_V)
PUSH_T, PUSH_V = 1.24, 3.5
def pushing(p):
    """Both hands on the bar of a cart, the body leans into it, long steps push it on."""
    o = gait(p, PUSH_V, PUSH_T, stance=.64, lift=.24, width=-.11, y=-.27, bob=.04, ahead=.30, yaw=.10, roll=.045, sway=.05, lean=.42, twist=.03, strike=-.14, push=.74, headb=.4); o["armL"] = o["armR"] = hung(); j = .012 * cos(tau * 2 * (p - .1)); f = lambda s, m: hw(s, (m * .46, 3.22, 1.34 + j), (-m * .05, -.18, 1), (0, -1, -.18), "fist")
    return o, dict(hL=f("L", 1), hR=f("R", -1), fgL=FG("fist"), fgR=FG("fist"))
flow("push", PUSH_T, pushing, fps=24, hint=dict(L=(.8, -.6, -.4), R=(.8, -.6, -.4)), v=PUSH_V, bar=[0, 3.22, 1.34], aids=[((0, 3.22, 1.34), (1.5, .10, .10), "#8C5A34"), ((0, 2.1, 2.5), (1.5, 1.1, 1.7), "#B98550")])

WIDE = dict(L=(1, -.35, -.35), R=(1, -.35, -.35)); G2 = lambda s, x, y, z, up=.0: hw(s, (x if s == "L" else -x, y, z), (0, .04 + up, 1), (-.12 if s == "L" else .12, 1, 0)); both = lambda x, y, z, up=.0: dict(hL=G2("L", x, y, z, up), hR=G2("R", x, y, z, up))
act("give", 1.8, (.16, dict(hips=(.05, -.03, -.04), chest=(.02, .0, -.02), look=(0, 5.4, 6), lookk=0)), (.40, dict(**both(.30, 3.72, .98), onL=1, onR=1, fgL=OPEN, fgR=OPEN, hips=(.05, -.03, -.05), hipsR=(-.03, .02, .03), spine=(-.01, 0, -.02), chest=(-.05, 0, -.01), look=(0, 4.0, 2.0), lookk=.7, footR=foot(-.02, .15, .22))),
    (.58, dict(footR=foot(-.02, .42, .16, y=.13, pitch=.12), look=(0, 5.0, 5.0))), (.80, dict(**both(.27, 4.12, 1.86, .05), hips=(.03, -.19, .24), hipsR=(.20, .02, .03), spine=(.13, 0, .03), chest=(.05, .0, .03), look=(0, 5.3, 6), lookk=1, head=(.02, .03, .15), footR=foot(-.02, .62, .14), footL=foot(-.06, -.02, .16, pitch=.22))),
    (1.02, dict(hL=HOLD, hR=HOLD, hips=(.03, -.20, .25), hipsR=(.22, .02, .03), chest=HOLD, spine=HOLD, head=(.14, .03, .08), footR=HOLD, footL=HOLD, onL=1, onR=1, lookk=1)), (1.24, dict(onL=.75, onR=.75, head=(.0, .03, .04))), (1.34, dict(footR=foot(-.02, .36, .24, y=.10, pitch=.1), footL=BASE["footL"], armL=hung(-.04, .20, .30, inw=.20), armR=hung(-.04, .20, .30, inw=.20))), (1.52, dict(footR=BASE["footR"], onL=0, onR=0, lookk=.4, armL=HOLD, armR=HOLD)), (1.66, "base"), fps=22, hint=WIDE, at=.88)
act("take", 1.8, (.16, dict(look=(0, 4.6, 3.0), lookk=.6, hips=(.06, -.03, -.03), chest=(-.05, 0, -.03))), (.34, dict(footL=foot(-.06, .28, .13, y=.12, pitch=.1), footR=HOLD)), (.56, dict(hL=G2("L", .52, 4.02, 1.72, .10), hR=G2("R", .52, 4.02, 1.72, .10), onL=1, onR=1, fgL=(-.12, -.05, -.5, -.12, -.05), fgR=(-.12, -.05, -.5, -.12, -.05), footL=foot(-.06, .46, .13), footR=foot(-.02, .15, .30, pitch=.18), hips=(.04, -.09, .22), hipsR=(.13, -.02, .0), spine=(.10, 0, 0), chest=(.06, 0, .0), look=(0, 4.2, 2.4), lookk=1)),
    (.76, dict(**both(.28, 4.10, 1.70, .06), fgL=OPEN, fgR=OPEN, hips=(.04, -.10, .23), hipsR=HOLD, spine=HOLD, chest=HOLD, footL=HOLD, footR=HOLD)), (1.08, dict(**both(.27, 3.86, .96, .05), onL=1, onR=1, hips=(.05, -.02, -.02), hipsR=(-.05, .02, .03), spine=(-.03, 0, -.02), chest=(-.10, 0, -.02), look=(0, 3.9, 1.3), footL=foot(-.07, .20, .13, y=.08), footR=foot(-.02, .15, .30), head=(0, 0, .10))), (1.24, dict(footL=BASE["footL"])),
    (1.36, dict(hL=HOLD, hR=HOLD, look=(0, 5.2, 5), lookk=1, head=(.16, .03, .06), chest=(-.03, 0, -.02))), (1.48, dict(onL=.85, onR=.85, lookk=.6)), (1.72, "base"), fps=21, hint=WIDE, at=.76)
act("serve", 2.2, (.12, dict(hips=(.03, -.02, -.02), hipsR=(-.02, .02, .03), look=(-.2, 4.4, 1.6), lookk=.2)), (.32, dict(hL=G2("L", .02, 4.18, .98), hR=G2("R", .54, 4.18, .92), onL=1, onR=1, fgL=OPEN, fgR=OPEN, hips=(-.02, .0, -.02), hipsR=(-.04, -.10, .02), chest=(-.08, -.12, .04), look=(-.2, 4.4, 1.6), lookk=.5, footR=HOLD)), (.52, dict(footR=foot(-.02, .36, .20, y=.12, pitch=.1), look=(0, 3.4, 2.2))),
    (.72, dict(**both(.28, 3.62, 1.72), hips=(-.02, -.10, .20), hipsR=(.26, .0, .0), spine=(.16, 0, 0), chest=(.10, .0, .0), footR=foot(-.02, .56, .16), footL=foot(-.06, -.02, .16, pitch=.45), look=(0, 3.2, 1.8), lookk=1)), (1.0, dict(**both(.28, 3.22, 1.84), hips=(-.02, -.16, .20), hipsR=(.42, .0, .0), spine=(.20, 0, 0), chest=(.14, .0, .0), footR=HOLD, footL=HOLD)),
    (1.12, dict(hL=G2("L", .42, 3.26, 1.70), hR=G2("R", .42, 3.26, 1.70), fgL=OPEN, fgR=OPEN, hipsR=(.40, 0, 0), onL=1, armL=arm((1.02, 3.52, .10), (1, .1, -.8), (-.30, -.80, .45), (.75, -.25, .30), curl=.3))), (1.32, dict(onL=0, armL=arm((1.16, 3.60, -.30), (1, .1, -.8), (-.45, -.75, .10), (.70, -.20, -.10), curl=.3))), (1.54, dict(armL=arm((.12, 3.62, -.66), (1, .1, -.6), (-1, -.15, -.10), (0, .15, 1), curl=.3), hR=hw("R", (-.72, 3.95, 1.42), (-.25, .05, .96), (-.10, 1, .05)), hips=(.02, -.04, .02), hipsR=(.10, -.04, .02), spine=(.08, 0, 0), chest=(.06, -.06, .03), look=(0, 5.2, 5), head=(.0, .03, .10), footL=BASE["footL"], footR=foot(-.02, .34, .24))),
    (1.66, dict(armL=HOLD)), (1.70, dict(hR=hw("R", (-.80, 3.92, 1.36), (-.32, .02, .95), (-.10, 1, .05)), onR=1, hipsR=(.16, -.04, .02), head=(.12, .03, .08), lookk=1, footR=foot(-.02, .20, .28))), (1.90, dict(armL=arm((1.18, 3.42, -.30), (1, .1, -.8), (-.45, -.80, .10), (.70, -.20, -.10), curl=.3))), (2.04, dict(armL=hung(.06, .40, .35))), (1.84, dict(footR=BASE["footR"], head=(.0, .03, .04))), (2.10, "base"), fps=19, hint=WIDE, at=1.0)
act("pay", 2.3, (.14, dict(armR=hung(-.30, .40, .30), onR=.1, hips=(.09, -.02, .0), chest=(-.02, -.06, -.04), look=(-.7, 3.4, -.1), lookk=.4)), (.40, dict(onR=1, hR=hw("R", (-.50, 3.10, -.48), (.05, -.92, .25), (.05, .15, 1), "tips"), fgR=SOFTF, hips=(.12, -.04, .02), hipsR=(.02, -.20, .06), spine=(.02, -.10, .02), chest=(.02, -.16, .10), look=(-.8, 3.2, .1), lookk=.8)), (.54, dict(hR=hw("R", (-.52, 2.92, -.46), (.05, -.95, .18), (.05, .15, 1), "tips"), fgR=PINCH)),
    (.78, dict(hR=thru(hw("R", (-.72, 3.70, .55), (.25, .10, .95), (.85, -.1, .3), "tips")), hipsR=(-.02, .0, .04), spine=(.02, 0, -.02), hL=hw("L", (.06, 3.72, 1.00), (-.60, .06, .78), (-.05, 1, .05)), onL=.8, fgL=OPEN)), (.96, dict(onL=1, hR=hw("R", (-.10, 4.02, 1.12), (.45, -.35, .80), (.35, -.80, -.4), "tips"), fgR=PINCH, look=(0, 3.8, 1.2), lookk=1, chest=(.06, .02, .0), hips=(.07, .0, .01))),
    (1.06, dict(hR=hit(hw("R", (-.06, 3.84, 1.10), (.45, -.35, .80), (.35, -.80, -.4), "tips"), 1.4))), (1.18, dict(hR=hw("R", (-.12, 4.02, 1.10), (.45, -.35, .80), (.35, -.80, -.4), "tips"))), (1.28, dict(hR=hit(hw("R", (-.04, 3.84, 1.14), (.45, -.35, .80), (.35, -.80, -.4), "tips"), 1.4), hL=HOLD, head=(.08, .03, .06))), (1.40, dict(onL=1, footR=HOLD, look=(0, 5.0, 4.5), armL=hung(.06, .34, .34, inw=.12))),
    (1.66, dict(hR=hw("R", (-.22, 4.18, 2.12), (.08, .02, 1), (.55, -.80, .0), "tips"), onL=.2, onR=1, fgR=(.35, .4, .5, .3, .4), hips=(.03, -.08, .18), hipsR=(.12, .10, .0), spine=(.08, .06, 0), chest=(.06, .12, -.02), look=(0, 5.3, 6), lookk=1, head=(.05, .0, .08), footR=foot(-.02, .15, .30), footL=foot(-.075, -.02, .13, pitch=.25))), (1.84, dict(hR=HOLD, fgR=OPEN, onR=1, head=(.12, .0, .06), onL=0, hips=HOLD, footL=HOLD, armL=HOLD)), (2.16, "base"), fps=17, at=1.72)
KN = lambda y, z, x=-.30: hw("R", (x, y, z), (.10, .72, .68), (.75, -.30, .20), "fist")
act("knock", 1.7, (.14, dict(look=(-.2, 5.2, 3), lookk=.5, hips=(.04, -.02, .0))), (.36, dict(onR=1, hR=KN(5.02, 1.02), fgR=CLOSED, hips=(.04, -.02, .06), hipsR=(.02, .06, .03), spine=(.03, .02, -.02), chest=(.0, .06, -.04), look=(-.3, 5.1, 2.2), lookk=1, footL=HOLD, armL=hung(-.04, .20, .30, inw=.20))), (.46, dict(hR=hit(KN(4.98, 1.30), 1.8), chest=(.03, .10, -.04))), (.56, dict(hR=KN(5.03, 1.04))), (.66, dict(hR=hit(KN(4.98, 1.30), 1.8))), (.76, dict(hR=KN(5.03, 1.02))), (.88, dict(hR=hit(KN(4.98, 1.32), 1.9), chest=(.04, .12, -.04))),
    (1.04, dict(onR=1, hR=KN(4.72, 1.02), hips=(.05, -.04, .10), look=(-.6, 5.3, 3), lookk=1)), (1.22, dict(onR=.5, hips=(.07, -.05, .12), hipsR=(.06, .22, .02), spine=(.05, .06, 0), chest=(.04, .10, -.08), head=(.0, .30, -.16), lookk=.4)), (1.34, dict(armL=HOLD, hips=HOLD, hipsR=HOLD, chest=HOLD, spine=HOLD, head=HOLD, lookk=HOLD, onR=.15)), (1.60, "base"), at=.46, view=125, aids=[((-.3, 2.95, 1.62), (1.7, 5.9, .10), "#8C5A34")])

# ====================================================================== animals, eating and drinking ======================================================================
PET = lambda x, y, z=1.42, t=0.0: hw("R", (x - .20, y, z), (.28 - t, -.16, .92), (0, -1, -.10))
act("pet", 3.0, (0, dict(hR=PET(.42, 1.92), look=(.35, 1.7, 1.7), hips=(.0, -1.64, -.05), hipsR=(.16, .02, .0), spine=(.22, .06, 0), chest=(.18, .12, -.04), head=(0, 0, .14))), (.14, dict(hR=thru(PET(.32, 1.66)))), (.80, dict(hR=thru(PET(-.52, 1.60, 1.42, .35)), hips=(-.03, -1.62, -.05), chest=(.18, -.10, .05), spine=(.22, -.06, 0), look=(-.1, 1.6, 1.7), head=(0, 0, .04))), (.98, dict(hR=PET(-.72, 1.95, 1.36, .4))),
    (1.36, dict(hR=PET(.40, 2.05, 1.40), chest=(.17, .12, -.04), spine=(.22, .06, 0), look=(.35, 1.7, 1.7), hips=(.0, -1.64, -.05), head=(0, 0, .16))), (1.52, dict(hR=PET(.36, 1.72, 1.50), fgR=(.35, .4, .2, .3, .4))), (1.66, dict(hR=PET(.42, 1.70, 1.42), fgR=(.10, .15, .1, .1, .15))), (1.80, dict(hR=PET(.34, 1.72, 1.52), fgR=(.35, .4, .2, .3, .4), head=(.03, 0, -.04))), (1.94, dict(hR=PET(.42, 1.70, 1.42), fgR=(.10, .15, .1, .1, .15))), (2.08, dict(hR=PET(.32, 1.68, 1.48))),
    (2.62, dict(hR=thru(PET(-.45, 1.60, 1.42, .30)), fgR=SOFTF, chest=(.18, -.08, .05), spine=(.22, -.05, 0), look=(-.05, 1.6, 1.7))), (2.80, dict(hR=thru(PET(-.35, 1.98, 1.36, .25)))),
    base=dict(footL=foot(.06, .62, .20), footR=foot(-.02, -2.06, .06, y=.08, pitch=1.06), hL=hw("L", (.44, 2.11, .98), (-.30, -.42, .85), (-.05, -.92, -.40)), fgL=SOFTF, fgR=SOFTF), loop=True, fps=17, hint=dict(R=(.9, -.3, -.4), L=(.9, -.2, -.5)), at=.4, aids=[((-.38, .80, 1.55), (1.25, 1.45, .52), "#B07A45")])

def sipping(o, V, t, p):
    """The cup goes from in front of the chest to the lips and back: V["near"] = 1 at the mouth."""
    k = V["near"]; a = V["tip"]; r = grip("kaffee")["hi"]; G, X = trunk(o)[1]; M = on_head(o, MOUTH + V3(0, -.01, .03)); y = V["yaw"]; ax = V3(sin(y), 0, cos(y)); up_ = V3(0, cos(a), 0) - V3(0, 0, 1) * sin(a); rim = M + V3(-.02, -.01, .25); C = V3(-.44, 4.18, 1.02); b = sin(pi * min(1, max(0, k))); V["tool"] = (C * (1 - k) + rim * k + V3(-.12, .0, .16) * b, turned(up_, ax))
act("drink", 3.8, (0, dict(near=0, tip=0, yaw=.15, hips=(.07, .0, .01), hipsR=(-.03, .03, .05), spine=(.02, 0, -.03), chest=(-.02, .0, -.02), look=(-.3, 4.4, 1.5))), (.62, dict(near=.97, yaw=1.15, tip=.14, head=(.10, .02, .0), look=(0, 5.0, 3))), (.86, dict(near=1, tip=.30, head=(-.04, .02, .0), chest=(-.05, 0, -.02))), (1.30, dict(near=1, tip=.46, head=(-.12, .02, .0), chest=(-.08, 0, -.02))), (1.52, dict(near=1, tip=.05, yaw=1.15, head=(.02, .02, 0))),
    (2.06, dict(near=0, yaw=.15, tip=0, chest=(.02, .0, -.02), hips=(.08, -.02, .01), look=(0, 5.2, 5), head=(-.06, .0, .10))), (2.40, dict(head=(-.08, .02, .14), chest=(.0, .0, -.02))), (3.0, dict(look=(.8, 5.2, 5), head=(.0, .0, .04), hips=(.07, .0, .01))), (3.5, dict(look=(-.2, 4.7, 2))),
    base=dict(head=(0, 0, 0), hL=hw("L", (.80, 3.50, .05), (-.36, -.52, .78), (-.90, -.10, -.42), "palm"), fgL=RELAX), loop=True, fps=15, tool="kaffee", ref=lambda g: (0, g["hi"][1] * .96, 0), hint=dict(R=(.8, -.6, .05), L=(1, -.25, -.6)), fix=sipping, tilt=1, at=1.0)

def biting(o, V, t, p):
    """The hand with the food goes to the lips; the other hand waits underneath for the crumbs."""
    k = V["near"]; M = on_head(o, MOUTH); b = sin(pi * min(1, max(0, k))); F = V3(-.36, 3.98, 1.10) * (1 - k) + (M + V3(-.10, -.52, .50)) * k + V3(-.06, 0, .14) * b + V3(*V["tug"]); f, q = V3(.45, .10 + .30 * k, .85), V3(.85, .05, -.45); V["hR"] = hw("R", F, f, q, "fist"); V["hL"] = hw("L", F * V3(.4, 0, .75) + V3(.10, 3.56 + .52 * k, .26 + .06 * k), (-.70, .05, .70), (-.05, 1, .05)); V["fgR"] = FG("fist"); V["fgL"] = (.12, .2, .1, .08, .16)
act("eat", 3.2, (0, dict(near=thru((.55,)), tug=(0, 0, 0), look=(0, 4.8, 2.0), hips=(.07, .0, .01), hipsR=(-.02, .04, .05), spine=(.03, 0, -.03), chest=(.04, .0, -.02))), (.24, dict(near=1, head=(.12, .0, .0), chest=(.12, 0, -.02), hips=(.07, -.02, .03))), (.42, dict(near=1, head=(.22, .0, .05), chest=(.12, 0, -.02))), (.58, dict(near=1, tug=(-.03, -.09, .20), head=(-.02, 0, -.10))), (.92, dict(near=0, tug=(0, 0, 0), chest=(-.03, .0, -.02), look=(-.8, 5.0, 4), head=(.02, 0, .08), hips=(.07, .0, .01))),
    (1.08, dict(head=(.10, .02, .10))), (1.24, dict(head=(.0, .02, .12))), (1.40, dict(head=(.10, .0, .06), hips=(.0, -.02, .01))), (1.56, dict(near=thru((.12,)), head=(.02, -.02, .0), look=(0, 4.8, 2.0), hips=(-.05, .0, .01), hipsR=(-.02, -.03, -.05), spine=(.03, 0, .03), chest=(.02, .0, .03))),
    (1.88, dict(near=1, head=(.12, .0, .0), chest=(.12, 0, .02))), (2.02, dict(near=1, head=(.22, .0, -.05), look=(0, 4.8, 2.0))), (2.16, dict(near=1, tug=(.03, -.08, .18), head=(-.02, 0, .10), chest=(.10, 0, .02))), (2.50, dict(near=0, tug=(0, 0, 0), chest=(-.07, .0, .02), look=(.6, 5.7, 5), head=(-.04, 0, .14), hips=(-.04, .0, .0))), (2.64, dict(head=(.06, 0, .14))), (2.78, dict(near=0, head=(-.03, 0, .06), look=(.5, 5.6, 5))), (2.92, dict(head=(.05, 0, .0), chest=(-.03, .0, .0), hips=(.02, -.02, .01))),
    base=dict(head=(0, 0, 0)), loop=True, fps=16, tool="erdbeereis", hint=dict(R=(1, -.35, -.1), L=(.8, -.7, -.2)), fix=biting, tilt=1, at=.42)

ORDER = "pick_up carry give take serve pay knock push harvest sow water feed pet hammer saw paint sweep bake stir fish read write phone drink eat".split()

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
        if extra: import beards, clothes_outer; s.hair.update({x: (beards.far(x, 2, B) if x in beards.B_ else clothes_outer.PARTS[x](B, 2))[0] for x in extra})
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
        for b in L: Q[i, BI[b]] = even(L[b])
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
def me_view(c): import clips_work; return clips_work.VIEWS.get(c, 35)
def look(P, names, o):
    """Moments of clips in rows: n = how many moments, who = woman,man,kid,heavy,old,tall, turn = degrees (0 front, 90 its left side, 180 back), from / to = part of the clip, hold = another thing, plain = 1: without tilt and floor, aid = 0: without the board, table …, low / ch / cw = lower edge, height and width of a picture (near: low=-2.6 ch=3.6 cw=2.6 per=12 in one row), at = one moment for each clip"""
    import bpy; from mathutils import Matrix
    n = int(o.get("n", 8)); who = o.get("who", "man").split(","); turns = [float(x) for x in o.get("turn", "999").split(",")]; px = int(o.get("px", 150)); cw, ch = float(o.get("cw", 4.0)), float(o.get("ch", 7.8)); t0, t1 = float(o.get("from", 0)), float(o.get("to", 1)); el = math.radians(float(o.get("up", 7))); per = int(o.get("per", 1)); low = float(o.get("low", .95)); cells = [(c, w, me_view(c) if r == 999 else r) for c in names for w in who for r in turns]; lab = []
    lin = lambda h: [(lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)]; V, F, C = [], [], []; base_ = 0; nr = -(-len(cells) // per); gap = .5 if per > 1 else 0
    for ci, (c, w, r) in enumerate(cells):
        ri, co = divmod(ci, per); at = baked(c)[0]; loop = CLIPS[c]["loop"]; S = P.shape(w); skin, hc, top, bot, sho, sty = DRESS[w]; col = {"skin": skin, "eye": "#F4F0EA", "top": top, "top2": top, "bottom": bot, "bottom2": bot, "shoes": sho, "shoes2": sho, "sole": "#EFE8DA", "button": "#EFE9DC", "white": "#FBF8F1", "gold": "#E8B437", "hair": hc}; R = ry(math.radians(-r)); hh = [sty] + [x for x in o.get("beard", "").split(",") if x]; id = tool_of(c, o); meta = CLIPS[c]["meta"]; aids = CLIPS[c]["fn"].aids if o.get("aid", "1") == "1" and isinstance(CLIPS[c]["fn"], flow) else (); x00 = co * (n * cw + gap)
        for k in range(n):
            ph = float(o["at"].split(",")[ci // (len(who) * len(turns))]) if "at" in o else t0 + (t1 - t0) * (k / n if loop and t1 - t0 >= 1 else k / max(1, n - 1)); G, X = P.bones(w, *at(ph)); D = [(P.skin(w, G, X, S["P"], P.body.w), P.body.f, [col.get(a[0], hc) for a in P.body.a])] + [(P.skin(w, G, X, S["H"][h], P.hair[h].w), P.hair[h].f, [col.get(a[0], hc) for a in P.hair[h].a]) for h in hh]
            D += [(q, kt.f, [PR.PAL[a[0]][0] for a in kt.a]) for kt, q in holds(id, G, X, meta, o.get("plain") == "1")]
            for b in aids: m = PR.box((0, 0, 0), b[1], .04); D.append((np.array(m.v) * 1.0 + np.array(b[0]), m.f, [b[2]] * len(m.f)))
            for pts, f, cl in D:
                q = pts * TALL.get(w, 1) @ R.T
                if low < 0: hq = q[:, 1] - q[:, 2] * math.tan(el) + low; kf = [i for i, g in enumerate(f) if all(0 < hq[j] < ch / cos(el) and abs(q[j, 0]) < cw / 2 for j in g)]; f, cl = [f[i] for i in kf], [cl[i] for i in kf]      # (a near picture ends at its edges)
                q = q + V3(x00 + k * cw, -ri * ch / cos(el), 0); V.append(np.column_stack([q[:, 0], -q[:, 2], q[:, 1]])); F += [tuple(i + base_ for i in g) for g in f]; C += cl; base_ += len(q)
        x0, x1, y = x00 - cw / 2, x00 + (n - .5) * cw, -ri * ch / cos(el); gy = 0 if low >= 0 else 40; V.append(np.array([(x0, 2.6, y - .005 - gy), (x1, 2.6, y - .005 - gy), (x1, -2.6, y - .005 - gy), (x0, -2.6, y - .005 - gy)])); F.append((base_, base_ + 3, base_ + 2, base_ + 1)); C.append("#9FAE94"); base_ += 4; lab.append((o.get("label", "{c}  {w}").format(c=c, w=w, d=CLIPS[c]["dur"], t=int(r)), x0, y))
    [bpy.data.objects.remove(x) for x in list(bpy.data.objects)]; sc = bpy.context.scene; me = bpy.data.meshes.new("p"); me.from_pydata(np.concatenate(V).tolist(), [], F); mats, ix = {}, []
    def mat(h):
        if h not in mats: m = bpy.data.materials.new(h); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*lin(h), 1); b.inputs["Roughness"].default_value = .75; me.materials.append(m); mats[h] = len(me.materials) - 1
        return mats[h]
    me.polygons.foreach_set("material_index", [mat(h) for h in C]); me.polygons.foreach_set("use_smooth", [True] * len(F)); me.update(); ob = bpy.data.objects.new("p", me); bpy.context.collection.objects.link(ob); w_, h_ = per * n * cw + (per - 1) * gap, nr * ch
    d = V3(0, sin(el), cos(el)); ctr = V3(w_ / 2 - cw / 2, -(nr - 1) * ch / cos(el) / 2 + ch / 2 - low, 0); e = ctr + d * 60; bx = lambda v: (v[0], -v[2], v[1]); xx, yy = V3(1, 0, 0), np.cross(d, V3(1, 0, 0)); M = Matrix([[bx(xx)[i], bx(yy)[i], bx(d)[i], bx(e)[i]] for i in range(3)] + [[0, 0, 0, 1]]); cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.clip_end = 200; co = bpy.data.objects.new("c", cam); bpy.context.collection.objects.link(co); co.matrix_world = M; sc.camera = co; W_, H_ = int(w_ / cw * px), int(px * h_ / cw); cam.ortho_scale = max(w_, h_)
    ink = bpy.data.materials.new("ink"); ink.use_nodes = True; ink.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.01, .015, .03, 1)
    for s, x, y in lab: cu = bpy.data.curves.new("t", "FONT"); cu.body = s; cu.size = float(o.get("ink", .42)); cu.materials.append(ink); tx = bpy.data.objects.new("t", cu); bpy.context.collection.objects.link(tx); p = V3(x + .15, y, 0) - yy * (low - .29) + d * 4; tx.matrix_world = Matrix([[bx(xx)[i], bx(yy)[i], bx(d)[i], bx(p)[i]] for i in range(3)] + [[0, 0, 0, 1]])
    wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*lin("#C4D2DE"), 1); bg.inputs[1].default_value = .85; sun = bpy.data.lights.new("s", "SUN"); sun.energy = 2.6; sun.angle = .08; so = bpy.data.objects.new("s", sun); bpy.context.collection.objects.link(so); so.rotation_euler = (math.radians(48), 0, math.radians(32))
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = int(o.get("spp", 8)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 2; sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y = W_, H_; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 88; f = os.path.join(OUT, f"work-{o.get('out', 'look')}.jpg"); sc.render.filepath = f; os.makedirs(OUT, exist_ok=True); bpy.ops.render.render(write_still=True); print("picture", os.path.basename(f), W_, H_, flush=True)
def check(P, names, o):
    """Per clip: how far wrist and forearm bend, whether the arms reach; per body: ground, how deep lower arms and the thing are in the body, how far the second hand is from the shaft."""
    zone = P.zone; W_ = np.array(P.body.w); near = W_[:, [BI[b + s] for b in ("arm", "fore", "hand", "thumb", "indx", "indt", "fing", "tip") for s in "LR"]].sum(axis=1); isarm = W_[:, [BI[b + s] for b in ("fore", "hand", "thumb", "indx", "indt", "fing", "tip") for s in "LR"]].sum(axis=1) > .9; Fb = [f for f, z in zip(P.body.f, zone) if not any(near[i] > .3 for i in f)]; shoes = np.array(sorted({i for f, z in zip(P.body.f, zone) if z == "shoes" for i in f})); D4 = [Vector(v) for v in ((0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0))]
    for name in names:
        c = CLIPS[name]; at, Q, short = baked(name); lp = c["loop"]; D = Q if not lp else np.vstack([Q, Q[:1]]); st = np.degrees(2 * np.arccos(np.clip(np.abs(np.sum(D[1:] * D[:-1], axis=2)), 0, 1))) * c["fps"]; fast = np.unravel_index(np.argmax(st), st.shape); seam = st[-1].max() / c["fps"] if lp else 0; inner = st[:-1].max() / c["fps"] if lp else 0; fn, meta, id = c["fn"], c["meta"], tool_of(name, o)
        print(f"{name}: {c['dur']} s, legs too short {short:.3f}, seam {seam:.1f} (inside {inner:.1f}) degrees, quickest {BONES[fast[1]]} {st.max():.0f} degrees a second at {fast[0] / c['fps'] / c['dur']:.2f}", flush=True)
        for a, w in getattr(fn, "worst", {}).items(): 
            (w, tr), dg = w, math.degrees; print(f"   arm {a}: forearm turned {dg(w[0][0]):.0f} at {w[0][1]:.2f}, wrist bent {dg(w[1][0]):.0f} at {w[1][1]:.2f}, sideways {dg(w[2][0]):.0f} at {w[2][1]:.2f}" + (f", TOO SHORT by {w[3][0]:.2f} at {w[3][1]:.2f}" if w[3][0] > .01 else "") if tr else f"   arm {a}: free", flush=True)
            if o.get("trace"): [print(f"      {t:.2f} weight {k:.1f}: turned {dg(x):.0f} bent {dg(y):.0f} sideways {dg(z):.0f} short {e:.2f} roll {dg(r):.0f} elbow {np.round(pp, 1)}") for t, k, x, y, z, e, r, pp in tr[::max(1, len(tr) // 12)]]
        for w in o.get("who", "woman,man,kid,heavy,old").split(","):
            S = P.shape(w); n = int(o.get("n", 16)); low = 9; deep, tdeep, tlow, off, hair_ = (0, ""), (0, ""), 9, 0, {}
            for k in range(n):
                ph = k / n if lp else k / (n - 1); G, X = P.bones(w, *at(ph)); Pt = P.skin(w, G, X, S["P"], P.body.w); low = min(low, float(Pt[:, 1].min())); T = BVHTree.FromPolygons([Vector(p) for p in Pt], Fb); inside = lambda p: all(T.ray_cast(p, v, 3)[0] is not None for v in D4)
                for i in np.where(isarm)[0][::3]:
                    p = Vector(Pt[i]); h = T.find_nearest(p, .5)
                    if h[0] is not None and h[3] > deep[0] and (p - h[0]).dot(h[1]) < 0 and inside(p): deep = (h[3], f"{ph:.2f} {'L' if W_[i][[BI[b + 'L'] for b in ('fore', 'hand', 'fing', 'tip', 'thumb', 'indx', 'indt')]].sum() > .4 else 'R'} y{Pt[i][1]:.1f} z{Pt[i][2]:.1f}")
                for b in [x for x in o.get("beard", "").split(",") if x]:
                    for p in P.skin(w, G, X, S["H"][b], P.hair[b].w)[::4]:
                        p = Vector(p); h = T.find_nearest(p, .5)
                        if h[0] is not None and h[3] > hair_.get(b, (0,))[0] and p[1] < X["head"][1] - .25 and (p - h[0]).dot(h[1]) < 0 and inside(p): hair_[b] = (h[3], f"{ph:.2f}")
                for j, (kt, q) in enumerate(holds(id, G, X, meta)):
                    tlow = min(tlow, float(q[:, 1].min()))
                    for p in q[::max(1, len(q) // 160)]:
                        p = Vector(p); h = T.find_nearest(p, .8)
                        if h[0] is not None and h[3] > tdeep[0] and (p - h[0]).dot(h[1]) < 0 and inside(p): tdeep = (h[3], f"{ph:.2f} y{p[1]:.1f} z{p[2]:.1f}")
                    if j == 0 and isinstance(fn, flow) and fn.grab and min((x[1] for x in fn.worst["L" if grip(id)["side"] == "R" else "R"][1] if abs(x[0] - ph) < .04), default=0) > .97:
                        g = grip(id); s2 = "L" if g["side"] == "R" else "R"; M = V3(1 if s2 == "L" else -1, 1, 1); f2 = X["hand" + s2] + G["hand" + s2] @ (HANDPT["fist"] * M); A = X[g["bone"]] + G[g["bone"]] @ np.array(g["at"]); y = G[g["bone"]] @ g["Rg"][:, 1]; off = max(off, float(np.linalg.norm((f2 - A) - y * np.dot(f2 - A, y))))
            print(f"   {w}: lowest {low:.3f}" + (f", arm {deep[0]:.2f} in the body ({deep[1]})" if deep[0] > .03 else "") + (f", thing {tdeep[0]:.2f} in the body ({tdeep[1]})" if tdeep[0] > .03 else "") + (f", thing lowest {tlow:.2f}" if id else "") + (f", second hand {off:.2f} beside the shaft" if off else "") + "".join(f", {b.split(':')[1]} {v[0]:.2f} ({v[1]})" for b, v in hair_.items()), flush=True)
if __name__ == "__main__":
    # several orders in one run: … look hammer out=a then check all then look read hold=buch out=b
    import clips_work as me, time; t_ = time.time(); orders = [x.split() for x in " ".join(sys.argv[sys.argv.index("--") + 1:]).split(" then ")]; every = [dict(x.split("=", 1) for x in a[2:]) for a in orders]; P_ = me.People(int(every[0].get("q", 1)), sorted({x for o in every for x in o.get("beard", "").split(",") if x})); print("people ready", round(time.time() - t_, 1), flush=True)
    for a, opt in zip(orders, every):
        names = [n for n in me.ORDER if n in me.CLIPS] if a[1] == "all" else a[1].split(",")
        for do in a[0].split("+"): getattr(me, do)(P_, names, opt); print(do, "done", round(time.time() - t_, 1), flush=True)
