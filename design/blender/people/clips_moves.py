# Town people: moving about, standing with character, greeting, talking, small emotions, sitting, turning on the spot.
# HOW A CLIP IS WRITTEN HERE
#   Loops (idles, gaits) are functions of the phase. Everything that happens once is an `act`: key poses at seconds, each naming only the
#   channels that change: hips (x, how far down, z), hipsR / spine / chest / neck / head (nod, turn, tilt), armL / armR = arm(...), footL / footR = foot(...).
#   Channels do not arrive together: hips first, then back, head and arms, the hands last (LAG); SOFT lets them swing a little past the goal and settle.
#   The height of the hips always follows from the feet (fit), so nobody sinks in, floats, or has legs that are too short.
#   Arms are written for the LEFT arm, x outwards, in the space of the upright chest, and mirrored for the right one.
#   Clips once begin and end in the pose of the lead's `idle`, so they fade in and out without a jump.
# RUN (online)
#   any.py --online design/blender/people/build.py clips_moves                                  -> out/people-clips_moves.bin
#   any.py --online design/blender/people/clips_moves.py look run,jog n=10 who=man turn=90      pictures of moments -> out/moves-look.jpg
#   any.py --online design/blender/people/clips_moves.py check run,wave                         sliding feet, ground, arms in the body, on five bodies
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from clips import *

# ====================================================================== tools ======================================================================
_FA, _FH = frame(ARM_DIR, ARM_H).T, frame(ARM_DIR, HAND_N).T; LEN = float(np.linalg.norm(LU) + np.linalg.norm(LF)); A_, B_ = float(np.linalg.norm(LU)), float(np.linalg.norm(LF))
def unq(q): x, y, z, w = np.array(q, float) / np.linalg.norm(q); return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def _fore(at, pole, clav):
    """How the forearm lies, exactly as rig.solve finds it for an upright chest."""
    r = at - SH; Rc = rz(.42 * smooth(-.1, 1.0, r[1]) + clav[0]) @ ry(-.22 * smooth(.2, 1.0, r[2]) - clav[1]); S = J["clavL"] + Rc @ (SH - J["clavL"]); E, T, h, e = two_bone(S, at, UPPER, FORE, pole); return frame(T - E, h) @ _FA, E
class Thumb(float):
    """The thumb with three turns of its own instead of the one number of the kit: round the length of the hand, down or up beside it, towards the palm (radians).
    rig.solve asks for -c * .5, -c * .6 and c * .55 and gets exactly these three. So a fist can close and a loose hand need not look like a claw."""
    def __new__(cls, a, b, g): s = super().__new__(cls, g / .55); s.t = (float(a), float(b), float(g)); return s
    def __mul__(s, k): return s.t[2]
    def __neg__(s): return _Neg(s.t)
class _Neg:
    def __init__(s, t): s.t = t
    def __mul__(s, k): return s.t[0] if k == .5 else s.t[1]
LIES = [(0, -.45, .30, .15), (.34, -.45, .30, .15), (.45, .15, .45, .0), (.72, .21, .25, .03), (1.20, 1.14, -.60, .36), (2, 1.14, -.60, .36)]      # how far the fingers are bent -> where the thumb lies: beside them, on a fist in front of them (found with `thumbs`)
def thumb_of(c, bend=0.0):
    """The three turns. A plain number spreads the thumb of an open hand; the more the fingers bend, the more it lies with them."""
    if isinstance(c, Thumb): return c.t
    k = smooth(.13, .32, bend); return tuple(lerp(x, float(np.interp(bend, [r[0] for r in LIES], [r[i + 1] for r in LIES])), k) for i, x in enumerate((-.5 * c, -.6 * c, .55 * c)))
def arm(at, pole=(.3, -.4, -1), fing=None, back=None, wrist=(0, 0, 0), curl=.35, index=None, clav=(-.13, 0)):
    """An arm as 20 numbers that can be mixed: the way from the shoulder to the wrist (direction, length), where the elbow points, the hand against the forearm, fingers, shoulder blade."""
    at, pole = np.array(at, float), unit(np.array(pole, float)); c = tuple(curl) if isinstance(curl, tuple) else (curl, curl, curl * .6); ix = index or (c[0] * .82, c[1] * .85); Rf, _ = _fore(at, pole, clav)
    R = Rf.T @ (frame(np.array(fing, float), np.array(back, float)) @ _FH) if fing is not None else axis(ARM_DIR, wrist[2]) @ axis(ARM_H, wrist[0]) @ axis((0, 0, 1), wrist[1]); q = quat(R); d = at - SH
    th = thumb_of(c[2], c[0]); return np.r_[unit(d), np.linalg.norm(d), pole, q * (1 if q[3] >= 0 else -1), c[:2], th[0], ix, clav, th[1:]]
def arm_goal(a, b=None):
    """20 numbers -> what rig.solve wants. b: the same a little earlier: the hand comes after the arm."""
    b = a if b is None else b; at = SH + unit(a[:3]) * a[3]; pole = unit(a[4:7]); cl = tuple(a[16:18]); Rf, _ = _fore(at, pole, cl); R = Rf @ unq(b[7:11]); return dict(at=at, pole=pole, fing=R @ ARM_DIR, back=R @ HAND_N, curl=(float(b[11]), float(b[12]), Thumb(b[13], b[18], b[19])), index=tuple(b[14:16]), clav=cl)
def natural(**k):
    """A goal of the kit (hang) with a thumb that lies as arm() lays it."""
    c = k["curl"]; k["curl"] = (c[0], c[1], Thumb(*thumb_of(c[2], c[0]))); return k
def turn_to(a, b, k):
    """From one direction to another at an even speed."""
    a, b = unit(np.array(a, float)), unit(np.array(b, float)); w = math.acos(max(-1, min(1, float(a @ b)))); return b if w < 1e-4 else (a * math.sin((1 - k) * w) + b * math.sin(k * w)) / max(math.sin(w), 1e-3)
ALONE = (1.22, .60, Thumb(.39, -.24, 1.15))      # the other fingers and the thumb while the index finger points (with index=ONE)
def amix(a, b, k):
    """An arm between two arms: it swings round the shoulder instead of cutting through it."""
    a, b = np.array(a, float), np.array(b, float); b = b.copy(); b[7:11] *= 1 if a[7:11] @ b[7:11] >= 0 else -1; m = a + (b - a) * k; m[:3] = turn_to(a[:3], b[:3], k); m[4:7] = turn_to(a[4:7], b[4:7], k); return m
CLEAR = .205      # radians a hanging arm stays away from the body so that no hand sinks into the hips of any body (measured with `reach`)
def hung(sw=0.0, ab=.0, flex=.20, inw=None, index=None, **k):
    """An arm hanging down; beside the hips it keeps its distance, in front of them and behind them it may come nearer: a hand a little in front of the thigh
    hangs close to the body and looks at ease, one straight beside it has to stand off like a doll's."""
    e = sw + .45 * flex; inw = .12 + .33 * smooth(.06, .30, e) if inw is None else inw
    return arm(**hang(sw, max(ab, CLEAR * (1 - smooth(.10, .62, abs(e)))), flex, inw, **k), index=index)
def foot(x=0.0, z=0.0, yaw=.13, y=0.0, pitch=0.0, toe=None, roll=0.0):
    """Where the sole stands. pitch > 0 lifts the heel (the ball stays where it is and the toes stay flat), < 0 lifts the toes. toe: bend of the toes in the air."""
    return np.array([x, y, z, yaw, pitch, -.12 if toe is None else toe, roll], float)
def foot_goal(f):
    x, y, z, yaw, p, toe, roll = f; piv = BALL if p > 0 else HEEL; at = V3(x, y, z) + ry(yaw) @ (piv - rx(p) @ piv); tb = -max(p, 0) * .92; k = smooth(.0, .60, y); return dict(at=at, yaw=yaw, pitch=p, roll=roll, toe=lerp(tb, toe, k))
def fit(x, z, turn, fL, fR, k=.9985, s=.02):
    """How high the hips can be so that both feet reach the ground (k = 1: legs stretched out completely)."""
    H = []
    for m, l, f in ((1, "L", fL), (-1, "R", fR)): o = eul(turn) @ (J["leg" + l] - J["hips"]); a = np.array(f["at"], float) * V3(m, 1, 1) + J["foot" + l]; d = a - (J["hips"] + V3(x, 0, z) + o); H.append(a[1] + math.sqrt(max((LEN * k) ** 2 - d[0] ** 2 - d[2] ** 2, .04)) - o[1] - J["hips"][1])
    return (H[0] + H[1] - math.sqrt((H[0] - H[1]) ** 2 + s * s)) / 2
def trunk(o):
    """The chest of a pose: its turn and its joint in the world."""
    G = eul(o["hipsR"]); X = J["hips"] + np.array(o["hips"], float); X = X + G @ (J["spine"] - J["hips"]); G2 = G @ eul(o["spine"]); X = X + G2 @ (J["chest"] - J["spine"]); return G2 @ eul(o["chest"]), X
def held(o, side, p, fing, back, on="hips", **k):
    """An arm whose hand stays on the hips (or at a place in the world) while the chest breathes and turns. p, fing, back: left-handed, at the upright body."""
    M = np.eye(3) if side == "L" else MX; Cg, Cx = trunk(o); R = eul(o["hipsR"]) if on == "hips" else np.eye(3); q = M @ np.array(p, float); q = J["hips"] + np.array(o["hips"], float) + R @ (q - J["hips"]) if on == "hips" else q; d = lambda v: M @ Cg.T @ R @ M @ np.array(v, float)
    pole = d(k.pop("pole", (1, 0, -.5))); return arm(M @ (J["chest"] + Cg.T @ (q - Cx)), pole, d(fing), d(back), **k)
def mirror(o):
    """The same pose for the other side."""
    r = dict(o); f = lambda v: (v[0], -v[1], -v[2]); r["hips"] = tuple(np.array(o["hips"], float) * (-1, 1, 1))
    for k in ("hipsR", "spine", "chest", "neck", "head", "tail"):
        if k in o: r[k] = f(o[k])
    for a in ("arm", "foot"): r[a + "L"], r[a + "R"] = o[a + "R"], o[a + "L"]
    return r
def curve(Q, Y, m0=None, m1=None):
    """The smoothest curve through points, with given slopes at both ends."""
    Q, Y = np.array(Q, float), np.array(Y, float); n = len(Q); h = np.diff(Q); s = np.diff(Y) / h; A = np.zeros((n, n)); b = np.zeros(n)
    for i in range(1, n - 1): A[i, i - 1], A[i, i], A[i, i + 1] = h[i], 2 * (h[i - 1] + h[i]), h[i - 1]; b[i] = 3 * (h[i] * s[i - 1] + h[i - 1] * s[i])
    A[0, 0] = A[-1, -1] = 1; b[0] = s[0] if m0 is None else m0; b[-1] = s[-1] if m1 is None else m1; M = np.linalg.solve(A, b)
    def f(q): i = int(min(max(np.searchsorted(Q, q) - 1, 0), n - 2)); t = (q - Q[i]) / h[i]; return (2 * t ** 3 - 3 * t * t + 1) * Y[i] + (t ** 3 - 2 * t * t + t) * h[i] * M[i] + (3 * t * t - 2 * t ** 3) * Y[i + 1] + (t ** 3 - t * t) * h[i] * M[i + 1]
    return f

# ---------- the pose that everything once starts from: the lead's idle at its beginning ----------
BASE = dict(hips=(.070, 0, .012), hipsR=(-.030, .04, .050), spine=(.020, -.02, -.040), chest=(-.035, -.015, -.028), neck=(.075, 0, .012), head=(-.030, .03, .008), tail=(0, 0, 0),
            armL=hung(.07, .165, .29, wrist=(-.10, 0, 0)), armR=hung(.10, .165, .33, wrist=(-.10, 0, 0)), footL=foot(-.075, -.02, .13), footR=foot(-.02, .15, .30))
LAG = dict(hips=0, hipsR=0, spine=.02, chest=.035, neck=.05, head=.06, tail=.10, armL=.03, armR=.03, footL=0, footR=0); HAND = .045      # seconds behind the hips; the hand behind its arm
SOFT = dict(hipsR=(5, .8), spine=(4.5, .72), chest=(4.2, .66), neck=(4, .66), head=(3.6, .60), armL=(4.6, .66), armR=(4.6, .66), tail=(2.2, .30))      # swings a second and how quickly they die away
class act:
    """@act("wave", 2.2, (seconds, dict(channel=value, …)), …): a move from key poses. A value HOLD keeps the last one; "base" instead of a dict brings every channel back."""
    RATE = 120
    def __init__(s, name, dur, *ks, base=None, end=None, loop=False, fps=20, lag=None, soft=None, breath=1, add=None, **meta):
        s.dur, s.loop, s.base, s.end, s.lag, s.soft, s.breath, s.add = dur, loop, {**BASE, **(base or {})}, end, {**LAG, **(lag or {})}, {**SOFT, **(soft or {})}, breath, add; s.ks = sorted(ks, key=lambda k: k[0]); s.C = None; s.__module__ = act.__module__; clip(name, dur, loop=loop, fps=fps, **meta)(s)
    def make(s):
        s.C = {}; N = round(s.dur * s.RATE); used = {c for _, d in s.ks if d != "base" for c in d}
        for c, b in s.base.items():
            b = np.array(b, float); z_ = b if s.end is None else np.array({**BASE, **s.end}[c], float); rows, last = [] if s.loop else [(0.0, b)], b
            for t, d in s.ks:
                if d == "base":
                    if c in used or s.end: last = z_; rows.append((t, z_))
                elif c in d: last = last if isinstance(d[c], str) else np.array(d[c], float); rows.append((t, last))
            if not s.loop: rows = [r for r in rows if r[0] < s.dur - 1e-6] + [(s.dur, z_)]
            if not rows: rows = [(0.0, b)]
            if c in ("armL", "armR"):      # the shorter way round for the turn of the hand
                for i in range(1, len(rows)):
                    if np.dot(rows[i][1][7:11], rows[i - 1][1][7:11]) < 0: r = rows[i][1].copy(); r[7:11] *= -1; rows[i] = (rows[i][0], r)
                far = lambda a, b: max(math.acos(max(-1, min(1, unit(a[i:i + 3]) @ unit(b[i:i + 3])))) for i in (0, 4)); rows = [q for (t0, a), (t1, b) in zip(rows, rows[1:]) for q in [(t0, a)] + ([(t0 + (t1 - t0) * u, amix(a, b, smooth(0, 1, u))) for u in (.25, .5, .75)] if far(a, b) > .7 else [])] + rows[-1:]
            z_ = rows[-1][1]
            if len(rows) == 1: s.C[c] = np.tile(rows[0][1], (N + 1, 1)); continue
            f = keys([(t / s.dur, tuple(v)) for t, v in rows], loop=s.loop); lag = s.lag.get(c, 0) / s.dur; w = (lambda u: (u % 1.0)) if s.loop else (lambda u: min(max(u, 0), 1)); X = np.array([f(w(i / N - lag)) for i in range(N + 1)])
            if c in s.soft and s.soft[c]:
                fr, z = s.soft[c]; om = tau * fr; x, v = X[0].copy(), X[0] * 0; dt = 1 / s.RATE; out = X.copy()
                for _ in range(4 if s.loop else 1):
                    for i in range(N + 1 if not s.loop else N):
                        out[i] = x; g = X[min(i + 1, N)] if not s.loop else X[(i + 1) % N]
                        for _ in range(2): v = v + (om * om * (g - x) - 2 * z * om * v) * dt / 2; x = x + v * dt / 2
                if s.loop: out[N] = out[0]
                else:
                    for i in range(N + 1): k = smooth(s.dur - .30, s.dur, i / s.RATE); out[i] = out[i] * (1 - k) + z_ * k
                X = out
            s.C[c] = X
        return s
    def at(s, c, t):
        X = s.C[c]; N = len(X) - 1; u = (t / s.dur % 1.0) * N if s.loop else min(max(t / s.dur, 0), 1) * N; i = min(int(u), N - 1); return X[i] + (X[i + 1] - X[i]) * (u - i)
    def __call__(s, p):
        if s.C is None: s.make()
        t = p * s.dur; o = {c: tuple(s.at(c, t)) for c in ("hipsR", "spine", "chest", "neck", "head", "tail")}; x, dip, z = s.at("hips", t)
        for a in "LR": o["foot" + a] = foot_goal(s.at("foot" + a, t)); o["arm" + a] = arm_goal(s.at("arm" + a, t), s.at("arm" + a, t - HAND))
        o["hips"] = (x, 0, z); o["_dip"] = dip; n = max(1, round(s.dur / 2.4)) * s.breath; br = sin(tau * n * p); o["chest"] = (o["chest"][0] - .012 * br, *o["chest"][1:]); o["spine"] = (o["spine"][0] - .006 * br, *o["spine"][1:])
        if s.add: s.add(p, t, o)
        o["hips"] = (o["hips"][0], fit(o["hips"][0], o["hips"][2], o["hipsR"], o["footL"], o["footR"]) - o.pop("_dip"), o["hips"][2]); return o
HOLD = "hold"

# ====================================================================== running ======================================================================
def runner(t, v, T, duty=.30, front=.86, y=-.17, rise=.07, lean=.12, strike=-.16, push=1.05, width=-.185, swing=None, yaw=.15, twist=.22, roll=.045, sway=.03, arms=None, toe=.06, tilt=.45, head=.88, chin=0, puff=0):
    """Two running steps, the left foot lands at phase 0. v: body units a second, T: seconds, duty: how long a foot is on the ground (share of T).
    In the air each leg is led by its joints (swing: share of the way, thigh forwards, knee bent, in degrees), on the ground by the ground."""
    travel = v * T; d = duty * 2; dip = 4 * rise * d / (pi * (1 - d))
    def height(t): s = (2 * t) % 1; return y - dip * sin(pi * s / d) if s < d else y + rise * 4 * ((s - d) / (1 - d)) * (1 - (s - d) / (1 - d))
    def pelvis(t): return (sway * cos(tau * (t - duty / 2)), height(t), 0), (lean * tilt + .02 * cos(tau * 2 * (t - duty / 2)), -yaw * cos(tau * (t + .04)), roll * cos(tau * (t - duty / 2)))
    def socket(t, m): h, r = pelvis(t); return (J["hips"] + V3(*h) + eul(r) @ ((J["legL"] if m == 1 else J["legR"]) - J["hips"])) * V3(m, 1, 1)
    def planted(p):
        zf = front - travel * p; q = p / duty; pit = strike * (1 - smooth(0, .28, q)) + push * smooth(.42, 1.0, q) ** 1.15; piv = BALL if pit > 0 else HEEL; return V3(width, 0, zf) + piv - rx(pit) @ piv + J["footL"], pit
    def angles(p, m, o):
        a, pit = planted(p); d_ = a - socket(p + o, m); D = min(np.linalg.norm(d_), LEN * .9995); kn = pi - math.acos(max(-1, min(1, (A_ ** 2 + B_ ** 2 - D * D) / (2 * A_ * B_)))); th = math.atan2(d_[2], math.hypot(d_[0], d_[1])) + math.acos(max(-1, min(1, (A_ ** 2 + D * D - B_ ** 2) / (2 * A_ * D)))); return th, kn, pit
    out = {}
    for s, m, o in (("L", 1, 0), ("R", -1, .5)):
        ph = (t - o) % 1 if m == 1 else (t + .5) % 1
        if ph <= duty: a, pit = planted(ph); tb = -max(pit, 0) * .92
        else:
            e = .004; q = (ph - duty) / (1 - duty); k = (1 - duty) / e; th0, kn0, p0 = angles(duty, m, o); th1, kn1, p1 = angles(0, m, o); a_, b_, c_ = angles(duty - e, m, o), angles(e, m, o), None; R = [(x, math.radians(a), math.radians(b)) for x, a, b in swing]; Q = [0, *[r[0] for r in R], 1]
            th = curve(Q, [th0, *[r[1] for r in R], th1], (th0 - a_[0]) * k, (b_[0] - th1) * k)(q); kn = curve(Q, [kn0, *[r[2] for r in R], kn1], min(6, max(0, (kn0 - a_[1]) * k)), max(-2.5, min(0, (b_[1] - kn1) * k)))(q); kn = max(kn, .10)
            fl = curve([0, .22, .55, .85, 1], [p0 - (kn0 - th0), .42, .10, -.02, p1 - (kn1 - th1)])(q); pit = kn - th + fl; S = socket(t, m); x = lerp(width, width, q) + J["footL"][0]; dx = x - S[0]; g = math.sqrt(max(.2, 1 - (dx / 2.4) ** 2)); a = V3(x, S[1] - A_ * cos(th) * g - B_ * cos(th - kn) * g, S[2] + A_ * sin(th) + B_ * sin(th - kn)); tb = lerp(-push * .92, -.10, smooth(0, .22, q)) * (1 - smooth(.8, 1, q))
        out["foot" + s] = dict(at=a - J["footL"], pitch=pit, toe=tb, yaw=toe, pole=(.06, 0, 1))
    h, r = pelvis(t); out["hips"], out["hipsR"] = h, r; c = cos(tau * (t + .02)); b2 = cos(tau * 2 * (t - duty / 2 - .05)); lg = cos(tau * (t - .02))
    out["spine"] = (lean * .30 - .015 * b2, yaw * .85 * c, -roll * .8 * cos(tau * (t - duty / 2 - .02))); out["chest"] = (lean * (1 - tilt - .30) - puff - .022 * cos(tau * 2 * (t - duty / 2 - .10)), twist * lg, -roll * .5 * cos(tau * (t - duty / 2 - .05)))
    up_ = lean * head; out["neck"] = (-up_ * .45 + .05, -twist * .40 * lg, 0); out["head"] = (-up_ * .55 - .02 + chin + .020 * cos(tau * 2 * (t - duty / 2 - .16)), -twist * .45 * lg, .015 * cos(tau * (t - duty / 2 - .1))); out["tail"] = (.16 * cos(tau * 2 * (t - duty / 2 - .30)) + .10, 0, .20 * cos(tau * (t - .30)))
    for s, sg in (("L", -1), ("R", 1)): out["arm" + s] = arms(sg * cos(tau * (t - .01)), sg * cos(tau * (t - .07)), sg * cos(tau * (t - .13)), b2)
    return out
RUN_T, RUN_V = .695, 17.3        # 2.88 steps a second, 6.01 body units a step
JOG_T, JOG_V = .816, 10.9        # 2.45 steps a second, 4.45 body units a step
@clip("run", RUN_T, fps=30, v=RUN_V, step=round(RUN_V * RUN_T / 2, 3))
def run(t):
    """Fast: the body leans into it, the knee comes up in front, the heel behind, arms bent at a right angle and pulled well back."""
    return runner(t, RUN_V, RUN_T, duty=.235, front=1.02, y=-.20, rise=.075, lean=.24, strike=-.08, push=1.02, width=-.205, yaw=.20, twist=.30, roll=.05, sway=.02, swing=[(.20, -22, 72), (.42, 14, 108), (.64, 50, 92), (.84, 50, 48)],
                  arms=lambda a, e, w, b: natural(**hang(.72 * a - .20, .345 + .10 * max(0, -a) - .11 * max(0, a), 1.66 + .22 * e, lerp(.36, .54, smooth(-.35, .95, a)), wrist=(.05 - .12 * w, 0, 0), curl=(.85, .74, .45), clav=(.05 + .03 * b, .20 * a))))
@clip("jog", JOG_T, fps=30, v=JOG_V, step=round(JOG_V * JOG_T / 2, 3))
def jog(t):
    """How the player gets about: upright, light and unhurried; low knees, loose shoulders, half-open hands."""
    return runner(t, JOG_V, JOG_T, duty=.300, front=.92, y=-.165, rise=.070, lean=.115, strike=-.20, push=.98, width=-.175, yaw=.15, twist=.22, roll=.045, sway=.035, swing=[(.20, -20, 52), (.42, 6, 78), (.64, 33, 68), (.84, 37, 38)],
                  arms=lambda a, e, w, b: natural(**hang(.50 * a - .12, .31 + .09 * max(0, -a) - .09 * max(0, a), 1.42 + .20 * e, lerp(.34, .52, smooth(-.35, .95, a)), wrist=(.10 - .16 * w, 0, 0), curl=(.58, .62, .35), clav=(-.06 + .03 * b, .14 * a))))

# ====================================================================== walking with character ======================================================================
def swinging(t, sw, flex, ab, cl=0.0, curl=(.40, .46, .3), turn=.10, inw=(.06, .36)):
    """The arms of a walk: shoulder, elbow, wrist one after the other; the hand passes beside the hip and only comes inwards in front of the body."""
    o = {}; mid = cos(tau * 2 * (t - .31))
    for s, g in (("L", -1), ("R", 1)):
        a, e, w = (g * cos(tau * (t - x)) for x in (.03, .10, .16)); o["arm" + s] = natural(**hang(sw * a * (1 if a < 0 else .82) + .02, ab - .05 * abs(a), flex[0] + flex[1] * e, lerp(inw[0], inw[1], smooth(-.2, .95, a)), wrist=(.12 - .16 * w, 0, 0), curl=curl, clav=(cl + .02 * mid, turn * a)))
    return o
CALM_T, CALM_V = 1.38, 3.30       # 1.45 steps a second, 2.28 body units a step
BOUNCY_T, BOUNCY_V = 1.02, 4.60   # 1.96 steps a second, 2.35 body units a step
HURRY_T, HURRY_V = .85, 6.40      # 2.35 steps a second, 2.72 body units a step
@clip("walk_calm", CALM_T, fps=24, v=CALM_V, step=round(CALM_V * CALM_T / 2, 3))
def walk_calm(t):
    """A stroll: long soft steps, the weight rolls from side to side, chest open, loose arms that swing late."""
    o = gait(t, CALM_V, CALM_T, stance=.645, lift=.25, y=-.172, bob=.050, sway=.095, roll=.062, lean=-.030, twist=.12, yaw=.14, strike=-.32, push=.62, headb=.5, arms=lambda t: swinging(t, .36, (.22, .16), .215, -.03)); s = sin(tau * (t - .02)); o["head"] = (o["head"][0] - .03, o["head"][1], o["head"][2] + .035 * s); o["chest"] = (o["chest"][0] - .035, *o["chest"][1:]); return o
@clip("walk_bouncy", BOUNCY_T, fps=30, v=BOUNCY_V, step=round(BOUNCY_V * BOUNCY_T / 2, 3))
def walk_bouncy(t):
    """In a good mood: up on the toes with every step, knees high, bent arms that swing wide, the head bobs along."""
    st = .59; b2 = cos(tau * 2 * (t - st / 2 - .055)); o = gait(t, BOUNCY_V, BOUNCY_T, stance=st, lift=.46, y=-.150, bob=.115, bobph=.045, sway=.055, roll=.055, lean=.0, twist=.19, yaw=.15, strike=-.34, push=.88, headb=.8, bounce=1.4, arms=lambda t: swinging(t, .60, (.62, .34), .235))
    o["chest"] = (o["chest"][0] - .05 - .03 * b2, *o["chest"][1:]); o["head"] = (o["head"][0] - .035 * cos(tau * 2 * (t - st / 2 - .13)), o["head"][1], o["head"][2] + .07 * sin(tau * (t - .05)))
    for a in ("armL", "armR"): o[a]["clav"] = (o[a]["clav"][0] + .05 * b2, o[a]["clav"][1])
    return o
@clip("walk_hurry", HURRY_T, fps=30, v=HURRY_V, step=round(HURRY_V * HURRY_T / 2, 3))
def walk_hurry(t):
    """Late for something: the body leans ahead of the feet, long flat steps, bent arms that pump, the chin in front."""
    def ar(t): return {"arm" + s: natural(**hang(.50 * a - .10, .29 + .07 * max(0, -a) - .08 * max(0, a), 1.30 + .16 * e, lerp(.30, .50, smooth(-.35, .95, a)), wrist=(.10 - .14 * w, 0, 0), curl=(.70, .72, .45), clav=(-.02, .12 * a))) for s, sg in (("L", -1), ("R", 1)) for a, e, w in [(sg * cos(tau * (t - .03)), sg * cos(tau * (t - .09)), sg * cos(tau * (t - .15)))]}
    o = gait(t, HURRY_V, HURRY_T, stance=.565, lift=.26, y=-.262, bob=.050, bobph=.02, sway=.025, roll=.050, lean=.17, twist=.16, yaw=.20, strike=-.30, push=.76, headb=.7, ahead=.43, width=-.18, arms=ar); o["neck"] = (.10, *o["neck"][1:]); o["head"] = (o["head"][0] - .05, *o["head"][1:]); return o

# ====================================================================== standing with character ======================================================================
def stand_on(o, x, z, turn, fl, fr, dip=0.0): L, R = foot_goal(fl), foot_goal(fr); o.update(hipsR=turn, footL=L, footR=R, hips=(x, fit(x, z, turn, L, R) - dip, z)); return o
def go(t, *ks): return keys(ks)(t % 1)      # a loop through a few values
def idle_calm(t):      # (no clip any more: clips_rest.py has the stands; the picture tools below still use the poses)
    """Quiet standing for a long time: the weight goes slowly over to the other leg and back, the eyes wander, the arms hang and follow."""
    x = go(t, (0, .075), (.36, .070), (.50, -.050), (.84, -.045), (.97, .075)); k = (x - .0125) / .0625; br = S1(t, 3); g = go(t - .02, (.05, .03), (.20, .20), (.34, .12), (.52, -.06), (.68, -.20), (.82, -.05)); up_ = go(t, (.36, 0), (.43, .035), (.50, 0), (.84, 0), (.90, .035), (.97, 0))
    o = stand_on(dict(tail=(0, 0, .03 * S1(t, 1))), x, .012, (-.030, .03, .045 * k), foot(-.06, -.02, .15), foot(-.02, .13, .29), dip=up_); o["spine"] = (.020 - .008 * br, -.02, -.034 * k); o["chest"] = (-.035 - .018 * br, .20 * g, -.026 * k); o["neck"] = (.075, .25 * g, .01 * k); o["head"] = (-.030 + .02 * S1(t, 1, .2) + .010 * S1(t, 3, -.07), .55 * g, .025 * k)
    for s, m in (("L", 1), ("R", -1)): o["arm" + s] = arm_goal(hung(.10 + .02 * m * S1(t, 1, -.1) - .02 * m, .155 + .02 * m * k - .006 * br, .31 + .03 * S1(t, 3, -.08), wrist=(-.10, 0, 0), clav=(.016 * br, 0)))
    return o
def idle_shy(t):      # (no clip any more: clips_rest.py has the stands; the picture tools below still use the poses)
    """Toes turned in, shoulders drawn up, one hand holds the other arm, eyes on the ground; a short look up, and the tip of the foot turns."""
    br = S1(t, 3); lk = go(t, (0, 0), (.46, 0), (.54, 1), (.66, 1), (.76, 0)); tw = go(t, (.10, 0), (.20, 1), (.30, 0), (.40, 1), (.48, 0)); sh = S1(t, 1)
    o = stand_on(dict(tail=(0, 0, .02 * sh)), .085 + .008 * sh, -.02, (.0, -.05, .055), foot(-.07, -.01, -.03), foot(-.07, .10, -.24 + .34 * tw, pitch=.30 + .05 * tw), dip=.015); o["spine"] = (.075 - .006 * br, .03, -.05); o["chest"] = (.115 - .016 * br - .04 * lk, .05, -.02 + .015 * sh); o["neck"] = (.15 - .05 * lk, .03, .0); o["head"] = (.15 - .20 * lk, .16 - .12 * lk, .10 + .04 * lk)
    o["armL"] = arm_goal(hung(.33, .15, .24, .08, curl=(.40, .45, .25), clav=(.13 + .02 * br, .16))); o["armR"] = arm_goal(arm((-.30, 3.98 + .008 * br, .70), (1, -.55, -.15), (-1, -.10, -.42), (-.25, .25, 1), curl=(.42, .40, .25), clav=(.10 + .02 * br, .20))); return o
HIP, ON_HIP = (.87, 3.71, -.13), ((-.42, -.26, .87), (.88, .16, .45))      # a hand on the hip: the wrist beside the bone, the fingers in front, the thumb behind, the elbow no higher than the chest
def idle_proud(t):      # (no clip any more: clips_rest.py has the stands; the picture tools below still use the poses)
    """Hands on the hips, feet apart, chest out, chin up; one deep breath, then a look to both sides."""
    br = S1(t, 2); big = .5 - .5 * cos(tau * t); lk = sin(tau * (t - .08)); sh = S1(t, 1); o = stand_on(dict(tail=(0, 0, .02 * sh)), .015 * sh, .02, (-.045, .03 * sh, .012 * sh), foot(.10, -.02, .34), foot(.10, .07, .40))
    o["spine"] = (-.015 - .010 * br, .02 * S1(t, 1, -.05), -.008 * sh); o["chest"] = (-.085 - .022 * br - .015 * big, .05 * S1(t, 1, -.09), -.006 * sh); o["neck"] = (.06, .10 * lk, 0); o["head"] = (-.085 - .02 * big, .20 * sin(tau * (t - .11)), -.03 * sin(tau * (t - .13)))
    for s in "LR": o["arm" + s] = arm_goal(held(o, s, HIP, *ON_HIP, pole=(1, .0, -.45), curl=(.26, .34, .10), clav=(-.10 + .03 * br, -.14)))
    return o
def idle_playful(t):      # (no clip any more: clips_rest.py has the stands; the picture tools below still use the poses)
    """Cannot stand still: springs from foot to foot, twists, lets the arms fly round and tilts the head."""
    s1 = S1(t, 3); b = .5 - .5 * cos(tau * 6 * t); tw = S1(t, 3, -.05); al = S1(t, 3, -.11); hd = S1(t, 3, -.13); hop = go(t, (.60, 0), (.70, 1), (.80, 0)); hl = max(0, -s1); hr = max(0, s1)
    o = stand_on(dict(tail=(.05 * b, 0, .12 * S1(t, 3, -.2))), .085 * s1, .03, (-.01, .24 * tw, .070 * s1), foot(.0, -.02, .18, pitch=.42 * max(hl, .9 * hop)), foot(.01, .06, .24, pitch=.42 * max(hr, .9 * hop)), dip=.060 * (1 - b) * (1 - hop)); o["spine"] = (-.01, .10 * tw, -.055 * s1); o["chest"] = (-.055 - .02 * b, .15 * S1(t, 3, -.08), -.035 * s1); o["neck"] = (.05, -.16 * tw, 0); o["head"] = (-.05 - .03 * S1(t, 6, -.1), -.24 * tw, .17 * hd)
    for s, m in (("L", 1), ("R", -1)): o["arm" + s] = arm_goal(hung(-.52 * m * al + .02, .26 + .10 * abs(al), .40 + .22 * S1(t, 6, -.05), .10 + .62 * max(0, -m * al), curl=(.30, .36, .2), clav=(.06 * b, -.12 * m * al)))
    return o
def idle_cool(t):      # (no clip any more: clips_rest.py has the stands; the picture tools below still use the poses)
    """Leans back on one leg, the other foot in front, a hand in the pocket; the head and the tip of the foot keep a slow beat."""
    bt = .5 - .5 * cos(tau * 7 * t); tap = max(0, sin(tau * 7 * (t - .02))) * go(t, (.05, 1), (.45, 1), (.55, 0), (.92, 0)); br = S1(t, 2); lk = go(t, (0, .10), (.30, .14), (.44, -.30), (.70, -.28), (.86, .10)); sh = S1(t, 1)
    o = stand_on(dict(tail=(.03 * bt, 0, 0)), .165 + .01 * sh, -.05, (-.075, -.10, .090), foot(-.05, -.06, .22), foot(.12, .34, .52, pitch=-.26 * tap)); o["spine"] = (-.070 - .006 * br, .04, -.075); o["chest"] = (.045 - .014 * br, .06, -.045); o["neck"] = (.09, .25 * lk, .01); o["head"] = (-.085 + .045 * bt, .62 * lk, .05 - .03 * lk)
    o["armR"] = arm_goal(held(o, "R", (.70, 3.44, .06), (-.42, -1, .22), (.90, -.35, .30), pole=(.75, .1, -1), curl=(.20, .25, .15), clav=(-.04 + .02 * br, -.04))); o["armL"] = arm_goal(hung(.04 + .015 * sh, .25, .34 + .02 * br, .30, curl=(.42, .48, .3), clav=(.01 * br, -.06))); return o
def idle_dreamy(t):      # (no clip any more: clips_rest.py has the stands; the picture tools below still use the poses)
    """Hands behind the back, eyes in the sky: sways like a tree, rises on the toes and sinks back again."""
    s1 = S1(t, 1); s2 = S1(t, 1, -.06); s3 = S1(t, 1, -.12); br = S1(t, 3); up_ = go(t, (.0, 0), (.30, 0), (.42, 1), (.50, 1), (.62, 0))
    o = stand_on(dict(tail=(.02, 0, .06 * s3)), .075 * s1, .02, (-.03, .06 * s2, .050 * s1), foot(-.05, .0, .12, pitch=.34 * up_), foot(-.05, .05, .16, pitch=.34 * up_)); o["spine"] = (-.02 - .006 * br, .03 * s2, -.015 * s2); o["chest"] = (-.075 - .014 * br, .04 * s3, .035 * s3); o["neck"] = (-.01, .06 * s3, .02 * s3); o["head"] = (-.20 - .03 * S1(t, 1, .2), .20 * s3, .15 * S1(t, 1, -.16))
    o["armL"] = arm_goal(held(o, "L", (.29, 3.47, -.64), (-.95, -.30, .02), (.02, -.05, 1), pole=(1, .1, -.7), curl=(.34, .40, .2), clav=(-.08 + .015 * br, -.16))); o["armR"] = arm_goal(held(o, "R", (.31, 3.49, -.745), (-.95, -.24, .02), (.02, .0, 1), pole=(1, .1, -.7), curl=(.62, .66, .3), clav=(-.08 + .015 * br, -.16))); return o

# ====================================================================== greeting ======================================================================
FIST, FLAT, SOFTH, ONE = (1.28, .62, .60), (.02, .05, .02), (.14, .20, .12), (-.13, -.10)      # finger bends: closed, flat, loose; ONE: the index finger alone
UP_OUT, UP_IN = arm((1.52, 5.54, .36), (.42, -1, -.22), (.62, 1, .05), (.12, .05, -1), curl=(.06, .08, .05), clav=(0, 0)), arm((1.10, 5.62, .40), (.42, -1, -.22), (-.30, 1, .08), (-.06, .08, -1), curl=(.12, .14, .10), clav=(0, 0))
act("wave", 2.3, (.14, dict(hips=(.085, .05, .0), chest=(.03, -.10, -.06), head=(.02, -.04, -.04), armR=hung(-.05, .20, .45))),
    (.44, dict(hips=(.10, .0, .02), hipsR=(-.03, .02, .07), spine=(.0, -.02, .03), chest=(-.06, .06, .08), head=(-.06, -.05, -.12), armR=UP_OUT, armL=hung(-.08, .13, .24))), (.67, dict(armR=UP_IN, head=(-.05, -.03, -.09))), (.90, dict(armR=UP_OUT, head=(-.07, -.06, -.13), chest=HOLD, spine=HOLD, hips=HOLD, hipsR=HOLD)),
    (1.13, dict(armR=UP_IN, head=(-.05, -.03, -.09))), (1.36, dict(armR=UP_OUT, head=(-.06, -.05, -.12), chest=HOLD, spine=HOLD, hips=HOLD, hipsR=HOLD, armL=HOLD)), (1.56, dict(armR=UP_IN)), (1.80, dict(armR=arm((1.02, 4.45, .60), (.8, -.8, -.5), (.2, .3, 1), (.5, .8, -.2), curl=SOFTH))), (2.05, "base"), at=.67)
act("greet", 1.6, (.12, dict(chest=(.0, .02, -.03), head=(.03, .03, 0), armR=hung(-.06, .13, .40))), (.40, dict(hips=(.08, 0, .02), chest=(-.07, .05, .04), neck=(.04, 0, 0), head=(-.10, .02, -.08), armR=arm((1.06, 4.98, .62), (.5, -1, -.3), (.16, 1, .06), (.12, .05, -1), curl=(.08, .12, .08), clav=(-.05, 0)))),
    (.66, dict(armR=arm((1.12, 5.04, .60), (.5, -1, -.3), (.28, 1, .06), (.12, .05, -1), curl=(.06, .10, .05), clav=(-.05, 0)), head=(.06, .02, -.06), chest=(-.03, .04, .03))), (.92, dict(armR=arm((1.05, 4.98, .62), (.5, -1, -.3), (.14, 1, .06), (.12, .05, -1), curl=(.10, .14, .08), clav=(-.05, 0)), head=(-.04, .02, -.07), chest=HOLD, hips=HOLD)), (1.38, "base"), at=.40)
act("nod", 1.4, (.26, dict(spine=(.05, -.02, -.03), chest=(.05, 0, -.02), neck=(.16, 0, 0), head=(.27, .02, .03))), (.50, dict(chest=(-.05, 0, -.02), neck=(.05, 0, 0), head=(-.09, .02, .02), spine=(.01, -.02, -.03))), (.76, dict(chest=(.02, 0, -.02), neck=(.13, 0, 0), head=(.21, .02, .01))), (1.10, "base"), at=.26)
_BO, _BI = arm((1.46, 6.26, .12), (1, -.5, -.3), (.55, 1, .0), (.10, .0, -1), curl=FLAT, clav=(.03, 0)), arm((.86, 6.58, .22), (1, -.2, -.3), (-.30, 1, .05), (-.05, .05, -1), curl=(.08, .10, .05), clav=(.05, 0)); _up = lambda y=.55: dict(footL=foot(-.02, 0, .14, pitch=y), footR=foot(-.02, .10, .22, pitch=y))
act("bigwave", 2.8, (.18, dict(hips=(.03, .26, -.05), hipsR=(.12, 0, .01), spine=(.08, 0, 0), chest=(.10, 0, 0), head=(-.10, 0, 0), armL=hung(-.25, .28, .55), armR=hung(-.25, .28, .55), footL=foot(-.02, 0, .14), footR=foot(-.02, .10, .22))),
    (.50, dict(hips=(0, .0, .04), hipsR=(-.03, 0, 0), spine=(-.02, 0, 0), chest=(-.10, 0, .0), head=(-.10, 0, .05), armL=_BO, armR=_BO, **_up())), (.78, dict(hips=(.03, .10, .02), chest=(-.07, 0, .05), head=(-.08, 0, -.05), armL=_BI, armR=_BI, **_up(.05))), (1.06, dict(hips=(0, 0, .04), chest=(-.10, 0, 0), head=(-.10, 0, .05), armL=_BO, armR=_BO, **_up())),
    (1.34, dict(hips=(-.03, .10, .02), chest=(-.07, 0, -.05), head=(-.08, 0, .06), armL=_BI, armR=_BI, **_up(.05))), (1.62, dict(hips=(0, 0, .04), chest=(-.10, 0, 0), head=(-.10, 0, -.04), armL=_BO, armR=_BO, **_up())), (1.88, dict(hips=(.03, .08, .02), chest=(-.06, 0, .03), armL=_BI, armR=_BI, **_up(.0))),
    (2.16, dict(armL=arm((.78, 4.36, .80), (.6, -1, -.5), (.05, .25, 1), (.6, .8, -.2), curl=SOFTH), armR=arm((.78, 4.36, .80), (.6, -1, -.5), (.05, .25, 1), (.6, .8, -.2), curl=SOFTH))), (2.46, "base"), fps=13, at=.50)
_BOWA = hung(.62, .10, .16, .30)
act("bow", 2.3, (.20, dict(hips=(.04, .0, .03), spine=(-.03, 0, -.02), chest=(-.09, 0, -.01), head=(-.05, 0, 0), footL=foot(-.10, .02, .10), footR=foot(-.10, .06, .12))),
    (.82, dict(hips=(.0, .02, -.24), hipsR=(.46, 0, .0), spine=(.17, 0, 0), chest=(.11, 0, 0), neck=(.06, 0, 0), head=(.08, 0, 0), armL=_BOWA, armR=_BOWA)), (1.18, dict(hips=(.0, .03, -.25), hipsR=(.48, 0, .0), spine=(.18, 0, 0), chest=(.12, 0, 0), neck=(.07, 0, 0), head=(.09, 0, 0), armL=HOLD, armR=HOLD, footL=HOLD, footR=HOLD)),
    (1.66, dict(hips=(.05, 0, .01), hipsR=(-.03, .02, .03), spine=(.0, 0, -.02), chest=(-.06, 0, -.02), neck=(.08, 0, .01), head=(-.02, .02, 0))), (2.02, "base"), at=.82)
_HB, _HF = arm((1.12, 5.46, -.08), (1, -.7, -.3), (.05, 1, -.25), (.0, -.15, -1), curl=(.10, .16, .05), clav=(-.02, -.10)), arm((.54, 5.84, .92), (.9, -.8, -.1), (-.04, 1, .14), (.0, .14, -1), curl=FLAT, clav=(.02, .14))
act("highfive", 1.6, (.28, dict(hips=(.03, .06, -.08), hipsR=(-.04, -.10, .03), spine=(-.04, -.06, 0), chest=(-.08, -.22, .03), head=(-.02, .24, -.03), armR=_HB, armL=hung(.12, .15, .45))),
    (.50, dict(hips=(.0, .02, .20), hipsR=(.06, .10, .0), spine=(.05, .06, 0), chest=(.03, .24, -.02), head=(-.08, -.22, .0), armR=_HF, armL=hung(-.22, .16, .40), footL=foot(-.075, -.02, .13, pitch=.45), footR=foot(-.02, .15, .25))), (.62, dict(armR=arm((.74, 5.52, .66), (.9, -1, -.2), (.08, 1, -.05), (.0, .0, -1), curl=(.14, .18, .10), clav=(-.05, .05)), hips=(.01, .04, .14), chest=(-.02, .14, 0), footL=HOLD, footR=HOLD)),
    (.86, dict(armR=arm((.86, 4.55, .72), (.9, -1, -.3), (.1, .5, 1), (.5, .7, -.4), curl=SOFTH), head=(-.05, 0, .06), footL=foot(-.075, -.02, .13))), (1.28, "base"), soft=dict(armR=(6.5, .72)), at=.50)
_HE = arm((.24, 4.30, .65), (1, -.55, .10), (-1, .34, .04), (.08, .10, 1), curl=(.10, .12, .05), clav=(-.10, .10))
act("heart", 2.2, (.16, dict(chest=(-.05, -.04, -.02), head=(-.04, .02, 0), armR=arm((.95, 3.9, .62), (.8, -.8, -.4), (.1, .1, 1), (.5, .8, 0), curl=SOFTH))), (.50, dict(hips=(.07, .02, .0), spine=(.05, 0, -.02), chest=(.04, .03, -.02), neck=(.10, 0, 0), head=(.07, .02, -.10), armR=_HE)),
    (.86, dict(hipsR=(.06, .03, .04), hips=(.07, .03, -.06), spine=(.10, 0, -.02), chest=(.09, .03, -.02), neck=(.14, 0, 0), head=(.13, .0, -.12), armR=HOLD)), (1.34, dict(hipsR=(-.02, .03, .05), hips=(.07, .0, .01), spine=(.03, 0, -.03), chest=(-.03, .02, -.02), neck=(.08, 0, 0), head=(-.03, .02, -.09), armR=HOLD)), (1.60, dict(armR=arm((.80, 4.05, .80), (.9, -.8, -.3), (.0, .15, 1), (.3, -.9, .1), curl=SOFTH))), (1.98, "base"), at=.50)

# ====================================================================== talking and listening ======================================================================
def both(a): return dict(armL=a, armR=a)
LOWH = arm((.52, 3.78, .66), (.50, -1, -.6), (-.40, .02, 1), (.60, .75, .30), curl=(.26, .20, .10)); OPEN = arm((.86, 4.10, .74), (.7, -1, -.5), (.35, .22, 1), (.30, -.95, .15), curl=(.10, .20, .10)); WIDE = arm((1.08, 4.16, .62), (.6, -1, -.6), (.70, .20, .75), (.15, -.95, .05), curl=(.06, .20, .10)); MEET = arm((.30, 4.02, .82), (.55, -1, -.5), (-.42, .30, 1), (.90, .25, .20), curl=(.20, .20, .10)); BEAT = arm((.80, 3.90, .80), (.7, -1, -.5), (.25, -.05, 1), (.40, -.90, .05), curl=(.14, .20, .10))
act("talk", 5.2, (0, dict(hips=(.07, 0, .012), chest=(-.03, .0, -.02), head=(-.03, .02, .02), **both(LOWH))), (.62, dict(hips=(.09, .01, .03), chest=(-.02, .10, .02), head=(.05, -.03, -.05), armR=OPEN)), (.98, dict(armR=BEAT, chest=(.01, .10, .02), head=(.10, -.02, -.05))), (1.40, dict(armR=OPEN, head=(-.03, -.03, -.06), armL=LOWH, chest=(-.02, .08, .02))),
    (2.02, dict(hips=(.04, 0, .02), chest=(-.05, .0, -.01), head=(-.05, .0, .07), **both(WIDE))), (2.50, dict(head=(.05, .02, .04), **both(OPEN))), (3.06, dict(hips=(.09, 0, .0), chest=(-.02, -.10, -.04), head=(.0, .06, .05), armL=WIDE, armR=LOWH)), (3.44, dict(armL=BEAT, head=(.09, .04, .04))), (4.00, dict(hips=(.06, .01, .02), chest=(.0, -.02, -.02), head=(-.02, .0, -.03), **both(MEET))), (4.40, dict(head=(.07, .0, -.02), **both(arm((.32, 3.92, .84), (.55, -1, -.5), (-.42, .20, 1), (.90, .25, .20), curl=(.24, .20, .10))))), loop=True, fps=8.3)
_CH = arm((.26, 4.20, .69), (.75, -1, .0), (-1, .30, .06), (.10, .10, 1), curl=(.16, .20, .10), clav=(-.10, .10)); _WG = lambda d: arm((.80 + d * .5, 4.42, .86), (.7, -1, -.4), (.05 + d, 1, .35), (.55, -.10, .85), curl=(1.22, .60, .40), index=(.04, .06))
act("talk2", 5.2, (0, dict(hips=(.08, 0, .0), hipsR=(-.03, .04, .055), chest=(-.05, .02, -.03), head=(-.04, .03, .05), armR=_CH, armL=hung(-.02, .10, .42, curl=(.34, .20, .10)))), (.46, dict(armR=HOLD, head=(.06, .02, .03), chest=(-.01, .03, -.03))), (1.00, dict(hips=(.05, .01, .07), hipsR=(.02, .05, .03), chest=(.02, .12, -.01), head=(-.02, -.06, -.04), armR=OPEN, armL=hung(.0, .12, .50, curl=(.34, .20, .10)))), (1.40, dict(armR=BEAT, head=(.07, -.05, -.04))),
    (1.96, dict(hips=(.09, 0, .0), hipsR=(-.04, .02, .06), chest=(-.06, .02, .02), head=(-.05, .0, -.10), armR=_WG(.10), armL=hung(-.03, .10, .38, curl=(.34, .20, .10)))), (2.24, dict(armR=_WG(-.16), head=(-.03, .03, -.08))), (2.52, dict(armR=_WG(.14), head=(-.03, -.03, -.08))), (2.80, dict(armR=_WG(-.10))), (3.36, dict(hips=(.03, .02, .03), hipsR=(.0, .03, .02), chest=(-.02, -.04, -.02), head=(.0, .02, .09), armR=WIDE, armL=arm((.95, 3.92, .52), (.6, -1, -.6), (.6, .1, .8), (.2, -.95, .05), curl=(.10, .20, .10), clav=(.04, 0)))),
    (3.80, dict(armR=HOLD, armL=HOLD, head=(.07, .02, .08))), (4.50, dict(armR=arm((.42, 4.05, .80), (1, -.6, -.2), (-.6, .3, .8), (.6, .4, .7), curl=(.14, .20, .10)), armL=hung(.0, .10, .45, curl=(.34, .20, .10)), head=(.0, .02, .05))), loop=True, fps=7.8)
_F1, _F2 = arm((.20, 3.62, .68), (.90, -.85, -.5), (-.95, -.25, .10), (.20, .15, 1), curl=(.24, .20, .10), clav=(-.12, .06)), arm((.25, 3.66, .79), (.90, -.85, -.5), (-.95, -.22, .02), (.12, .20, 1), curl=(.30, .20, .10), clav=(-.12, .06))
act("listen", 4.8, (0, dict(hips=(.08, 0, .01), chest=(.0, .0, -.03), neck=(.08, 0, .01), head=(-.02, .03, .07), armL=_F1, armR=_F2)), (.80, dict(head=(.15, .03, .07), neck=(.13, 0, .01))), (1.06, dict(head=(-.03, .03, .07), neck=(.08, 0, .01))), (1.34, dict(head=(.13, .03, .08), neck=(.11, 0, .01))), (1.66, dict(head=(-.02, .02, .08), chest=(.02, .01, -.03), hips=(.08, 0, .04))),
    (2.70, dict(hips=(.02, .01, .04), hipsR=(-.02, .02, .01), chest=(.03, -.01, .01), head=(-.03, -.03, -.07), armL=HOLD, armR=HOLD)), (3.30, dict(head=(.16, -.03, -.07), neck=(.12, 0, 0))), (3.70, dict(head=(-.03, -.02, -.05), chest=(-.01, 0, -.01), hips=HOLD)), loop=True, fps=12)
def _hip(o, s, **k): return held(o, s, HIP, *ON_HIP, pole=(1, .0, -.45), curl=(.26, .34, .10), clav=(-.12, -.06), **k)
def _l2(p, t, o): o["armR"] = arm_goal(_hip(o, "R"))
act("listen2", 5.0, (0, dict(hips=(-.09, 0, .02), hipsR=(-.02, -.06, -.060), spine=(.03, .02, .040), chest=(.01, .02, .035), neck=(.08, 0, 0), head=(-.03, -.04, -.10), armL=hung(.02, .10, .26), footL=foot(.02, .12, .32), footR=foot(-.07, .0, .16))), (1.00, dict(head=(.13, -.04, -.10))), (1.50, dict(head=(-.08, -.02, -.12), chest=(-.03, .02, .035), spine=(.01, .02, .04))), (2.10, dict(head=(-.02, .02, -.06), chest=(.03, .01, .03), hips=(-.09, .01, .05))),
    (3.00, dict(head=(.0, .05, .04), chest=HOLD, hips=(-.08, 0, .04))), (3.40, dict(head=(.17, .05, .04))), (3.72, dict(head=(-.02, .04, .03))), (4.02, dict(head=(.13, .03, .0), chest=(.0, .02, .03))), loop=True, fps=12, add=_l2)

# ====================================================================== small emotions ======================================================================
VUP = arm((1.52, 6.42, .10), (1, -.2, -.4), (.46, .88, .05), (.42, -.22, -.88), curl=FIST, index=(1.18, .66), clav=(.03, 0)); PUMP = arm((1.02, 5.62, .46), (1, -.7, -.4), (.05, 1, .10), (.60, -.05, -.80), curl=FIST, index=(1.18, .66)); DOWN = arm((.74, 4.34, .82), (.6, -1, -.5), (-.05, .35, 1), (.75, .60, -.1), curl=(.5, .55, .3)); TAKE = arm((.78, 4.75, .98), (.8, -1, -.4), (.0, 1, .7), (.7, .2, -.7), curl=FIST, index=(1.18, .66))
act("cheer", 2.2, (.10, both(hung(-.05, .34, .42, curl=(.7, .5, .3)))), (.24, dict(hips=(.02, .52, -.10), hipsR=(.26, 0, .01), spine=(.14, 0, 0), chest=(.16, 0, 0), neck=(-.05, 0, 0), head=(-.22, 0, 0), **both(hung(-.62, .24, .62, curl=FIST, index=(1.18, .66))))),
    (.33, both(hung(.30, .20, 1.0, curl=FIST, index=(1.18, .66)))), (.44, dict(hips=(0, .0, .06), hipsR=(-.05, 0, 0), spine=(-.05, 0, 0), chest=(-.12, 0, 0), head=(-.12, 0, 0), footL=foot(-.02, 0, .14, pitch=.85), footR=foot(-.02, .10, .20, pitch=.85), **both(TAKE))),
    (.62, dict(hips=(0, .06, .04), footL=foot(.0, -.10, .14, y=.62, pitch=.75, toe=.10), footR=foot(.0, -.22, .16, y=.66, pitch=.95, toe=.10), chest=(-.16, 0, 0), head=(-.20, 0, 0), **both(VUP))),
    (.80, dict(hips=(0, .04, .02), footL=foot(0, 0, .15), footR=foot(0, .08, .20), chest=(-.05, 0, 0))), (.95, dict(hips=(0, .34, -.04), hipsR=(.12, 0, 0), spine=(.08, 0, 0), chest=(.06, 0, 0), head=(-.18, 0, 0), footL=HOLD, footR=HOLD, **both(PUMP))),
    (1.18, dict(hips=(0, .0, .02), hipsR=(-.04, 0, .02), spine=(-.03, 0, 0), chest=(-.13, 0, 0), head=(-.16, 0, .05), **both(VUP))), (1.44, dict(hips=(.03, .03, .02), chest=HOLD, head=(-.14, 0, -.04), armL=HOLD, armR=HOLD, footL=HOLD, footR=HOLD)), (1.66, both(DOWN)), (1.95, "base"), soft=dict(armL=(7, .75), armR=(7, .75)), fps=17.5, at=.62)
_BE = arm((.20, 3.86, .72), (1, -.5, -.2), (-1, .02, .16), (.10, .15, 1), curl=(.30, .34, .2), clav=(-.05, .10))
def _ha(p, t, o):
    e = smooth(.35, .6, t) * (1 - smooth(1.7, 2.2, t)); a, b = sin(tau * 3.7 * t) * e, sin(tau * (3.7 * t - .12)) * e; o["chest"] = (o["chest"][0] + .032 * a, *o["chest"][1:]); o["head"] = (o["head"][0] + .035 * b, *o["head"][1:]); o["_dip"] += .018 * a
    for k in ("armL", "armR"): g = o[k]; g["clav"] = (g["clav"][0] + .055 * a, g["clav"][1])
act("laugh", 2.8, (.24, dict(hips=(.05, .02, .02), spine=(-.05, 0, -.02), chest=(-.12, 0, 0), neck=(.02, 0, 0), head=(-.20, .02, .04), armR=arm((.75, 3.95, .72), (1, -.6, -.3), (-.4, .1, 1), (.5, .8, .1), curl=SOFTH), armL=hung(.05, .16, .55))), (.68, dict(hips=(.03, .10, -.12), hipsR=(.20, .03, .02), spine=(.16, 0, -.02), chest=(.14, .04, .03), neck=(.04, 0, 0), head=(-.06, .04, .06), armR=_BE, armL=hung(.40, .12, .42))),
    (1.10, dict(hips=(.05, .06, -.04), hipsR=(.06, .03, .03), spine=(.05, 0, -.02), chest=(.0, .0, -.05), neck=(.02, 0, 0), head=(-.20, -.06, -.09), armR=HOLD, armL=hung(.10, .18, .60))), (1.62, dict(hips=(.03, .09, -.10), hipsR=(.17, .03, .02), spine=(.14, 0, -.02), chest=(.10, .03, .02), neck=(.04, 0, 0), head=(-.04, .04, .05), armR=HOLD, armL=hung(.36, .12, .40))),
    (2.10, dict(hips=(.07, .01, .0), hipsR=(-.02, .03, .05), spine=(.03, 0, -.03), chest=(-.04, 0, -.02), neck=(.06, 0, 0), head=(-.08, .02, .02), armR=arm((.62, 3.85, .74), (1, -.6, -.3), (-.4, .0, 1), (.5, .8, .2), curl=SOFTH))), (2.50, "base"), fps=14, add=_ha)
THUMB = (1.28, .62, Thumb(-.99, -.99, -.21)); _TU = arm((1.10, 4.86, .92), (.8, -1, -.35), (-.62, .12, .80), (.80, .0, .62), curl=THUMB, index=(1.18, .66), clav=(-.02, .04))
act("thumbs", 2.0, (.18, dict(hips=(.08, .05, -.03), chest=(.02, -.10, -.03), head=(.04, .06, 0), armR=arm((.80, 3.92, .28), (.5, -.6, -1), (-.2, .1, 1), (1, .1, .1), curl=FIST, index=(1.18, .66)))), (.44, dict(hips=(.06, .0, .06), spine=(.0, .02, -.01), chest=(-.08, .12, .05), head=(-.02, -.08, -.10), armR=_TU, armL=hung(-.10, .12, .28))),
    (.62, dict(head=(.10, -.07, -.11), armR=arm((1.08, 4.70, .98), (.8, -1, -.35), (-.62, .06, .80), (.80, .0, .62), curl=THUMB, index=(1.18, .66), clav=(-.02, .04)))), (.86, dict(head=(-.05, -.07, -.10), armR=_TU, chest=HOLD, hips=HOLD)), (1.30, dict(armR=HOLD, chest=HOLD, hips=HOLD, head=(-.03, -.06, -.09), armL=HOLD)), (1.50, dict(armR=arm((.95, 4.25, .70), (.7, -1, -.5), (.0, .1, 1), (.9, .4, .1), curl=(.5, .55, .2)))), (1.80, "base"), soft=dict(armR=(5.4, .60)), at=.44)
_CHIN = arm((.20, 4.80, .74), (.42, -1, -.05), (-.22, 1, .02), (.80, .10, .62), curl=(.78, .70, .35), index=(.30, .35), clav=(-.06, .08)); _TAP = arm((.20, 4.80, .74), (.42, -1, -.05), (-.22, 1, .02), (.80, .10, .62), curl=(.78, .70, .35), index=(.58, .55), clav=(-.06, .08)); _SUP = arm((-.16, 3.86, .74), (1, -.45, -.1), (-1, .06, -.12), (.10, -.45, 1), curl=(.35, .40, .2), clav=(-.10, .12))
act("think", 5.0, (0, dict(hips=(.09, 0, .0), hipsR=(-.03, .06, .06), spine=(.03, 0, -.03), chest=(-.01, .03, -.04), neck=(.05, .02, 0), head=(-.09, -.14, -.10), armR=_CHIN, armL=_SUP)), (1.10, dict(head=(-.12, -.18, -.08), armR=HOLD)), (1.32, dict(armR=_TAP)), (1.52, dict(armR=_CHIN)), (1.74, dict(armR=_TAP)), (1.96, dict(armR=_CHIN, head=(-.10, -.10, -.06))),
    (2.90, dict(hips=(.02, .01, .02), hipsR=(-.02, .03, .01), chest=(.02, .0, .01), head=(.03, .10, .07), armR=HOLD, armL=HOLD)), (3.90, dict(head=(.0, .14, .05), chest=HOLD, hips=HOLD, hipsR=HOLD)), loop=True, fps=12)
_SH = arm((1.12, 4.12, .60), (.35, -1, -.6), (.85, .22, .55), (.05, -.98, .05), curl=(.06, .12, .0), clav=(.34, .02))
act("shrug", 1.7, (.14, dict(chest=(.02, 0, -.02), head=(.05, 0, 0), **both(hung(.02, .12, .60, clav=(-.06, 0))))), (.40, dict(hips=(.05, .04, -.02), spine=(.02, 0, -.02), chest=(-.03, .0, .02), neck=(.10, 0, .02), head=(-.05, .04, .20), **both(_SH))), (.62, dict(head=(-.02, -.06, .20))), (.90, dict(head=(-.03, .06, .17), armL=HOLD, armR=HOLD, chest=HOLD, hips=HOLD, neck=HOLD)), (1.10, both(hung(.10, .16, .75, clav=(-.20, 0)))), (1.45, "base"), at=.40)
_PD = lambda y: unit(V3(.50, .11 + y, .86)); _PO = lambda y=0, z=0: arm(SH + _PD(y) * (1.83 + z), (.7, -1, -.1), unit(_PD(y) + V3(0, .10, 0)), (.10, 1, -.28), curl=ALONE, index=ONE, clav=(-.04, .10))
act("point", 2.1, (.18, dict(hips=(.08, .05, -.07), hipsR=(-.02, -.08, .04), chest=(-.02, -.20, -.02), head=(.0, .20, .0), armR=arm((.86, 4.62, .42), (.8, -.9, -.6), (-.1, .5, 1), (.75, .55, -.1), curl=(1.0, .6, .3), index=(.5, .4)))), (.46, dict(hips=(.0, .03, .16), hipsR=(.03, .06, .02), spine=(.03, .04, -.02), chest=(-.01, .14, .0), neck=(.05, -.10, 0), head=(-.06, -.38, .02), armR=_PO(), armL=hung(-.16, .22, .30), footL=foot(-.075, -.02, .13, pitch=.28))),
    (.90, dict(armR=_PO(-.02, -.06), head=(-.03, -.08, .02), hips=HOLD, chest=HOLD, footL=HOLD)), (1.06, dict(armR=_PO(.03, .02), head=(-.06, -.28, .02))), (1.42, dict(armR=HOLD, hips=HOLD, hipsR=HOLD, chest=HOLD, spine=HOLD, footL=HOLD, head=HOLD, armL=HOLD)), (1.62, dict(armR=arm((.90, 4.30, .85), (.8, -1, -.4), (.0, .1, 1), (.5, .85, 0), curl=(.45, .5, .3)))), (1.92, "base"), soft=dict(armR=(6, .66)), at=.46)
_c = lambda x, y=0: arm((x, 4.30 + y, .84), (1, -.8, -.3), (.75 * (x - .07), .72, .70), (1, -.2 * (x - .07), .0), curl=(.06, .10, .05), clav=(-.06, .06)); _k = lambda x, y=0: arm((x, 4.36 + y, .82), (1, -.8, -.3), (.75 * (x - .07), .92, .40), (1, -.2 * (x - .07), .0), curl=(.06, .10, .05), clav=(-.06, .06)); _T = [.38 + .34 * i for i in range(5)]
act("clap", 2.4, (.19, dict(hips=(.06, .02, .02), chest=(-.05, 0, -.01), head=(-.05, .02, .04), armL=_c(.52), armR=_k(.52))), *[(t, dict(armL=_c(.062, -.02), armR=_k(.062, -.02), hips=(.05 - .03 * (i % 2), .05, .02), chest=(-.02, 0, .02 * (-1) ** i), head=(.02, .02, .05 * (-1) ** i))) for i, t in enumerate(_T)], *[(t + .17, dict(armL=_c(.46, .02), armR=_k(.46, .03), hips=(.05, .0, .02), chest=(-.06, 0, 0), head=(-.07, .02, 0))) for t in _T], (2.12, "base"), fps=19.5, soft=dict(armL=None, armR=None), lag=dict(armL=0, armR=0), at=_T[0])
_SA = hung(.46, .13, .14, .10, clav=(-.10, .20)); _SB = hung(.42, .13, .10, .10, clav=(-.12, .22))
act("sad", 3.4, (.38, dict(spine=(-.02, 0, -.02), chest=(-.10, 0, -.01), head=(-.05, .02, .02), **both(hung(-.02, .08, .16, clav=(.06, 0))))), (1.05, dict(hips=(.05, .07, -.05), hipsR=(.05, .03, .04), spine=(.12, 0, -.03), chest=(.17, 0, -.01), neck=(.17, 0, .01), head=(.19, .03, .05), armL=_SA, armR=_SA)), (1.50, dict(head=(.20, .15, .04), armL=_SB, armR=_SB)), (1.98, dict(head=(.20, -.11, .05), armL=_SA, armR=_SA)), (2.36, dict(head=(.21, .02, .07), chest=(.19, 0, -.02), hips=(.04, .08, -.05), spine=HOLD, neck=HOLD, hipsR=HOLD, armL=_SB, armR=_SB)), (3.05, "base"), fps=13, soft=dict(armL=(1.6, .35), armR=(1.6, .35)), at=1.05)

def _groove(p):
    """Eight beats: four of hips and elbows, two with the right hand up, two with the left."""
    b = p * 8; side = cos(pi * b); dn_ = .5 - .5 * cos(tau * b); ups = dict(R=go(p, (.02, 0), (.42, 0), (.53, 1), (.68, 1), (.79, 0)), L=go(p, (.05, 0), (.68, 0), (.79, 1), (.93, 1))); lag_ = cos(pi * (b - .18)); lg2 = cos(pi * (b - .30)); hl, hr = smooth(-.2, -1, side), smooth(.2, 1, side)
    o = stand_on(dict(tail=(.10 * dn_, 0, -.20 * lg2)), .21 * side, .0, (.02 + .05 * dn_, .20 * lag_, .085 * side), foot(.12, .0, .26 - .25 * hl, pitch=.62 * hl), foot(.12, .04, .30 - .25 * hr, pitch=.62 * hr), dip=.05 + .13 * dn_); o["spine"] = (.03, -.12 * lag_, -.10 * side); o["chest"] = (-.05 + .06 * dn_, -.20 * lag_, -.05 * lag_); o["neck"] = (.04, .10 * lag_, 0); o["head"] = (-.05 + .10 * (.5 - .5 * cos(tau * (b - .12))), .12 * lag_, .12 * lg2)
    for s, m in (("L", 1), ("R", -1)):
        w = m * lag_; w2 = m * lg2; low = arm((.80 + .10 * w2, 4.05 + .20 * w, .66 + .14 * w2), (1, -.7, -.7), (-.35, .20 + .35 * w2, 1), (.75, .65, .0), curl=(1.05, .60, .30), clav=(-.02 + .05 * dn_, .10 * w))
        o["arm" + s] = arm_goal(amix(low, arm((1.16 + .10 * lag_ * m, 6.20 - .16 * dn_, .34), (1, -.5, -.3), (.30 + .25 * lag_ * m, 1, .10), (.30, .10, -.95), curl=ALONE, index=ONE, clav=(.03, .05)), ups[s]))
    return o
clip("dance", 4.0, fps=15)(_groove)

# ====================================================================== sitting ======================================================================
SEAT, BACK = 1.33, 1.20      # the seat is SEAT above the ground (0.177 in the town at size 1.3: benches and most chairs), its middle BACK behind the feet
def on_thigh(o, side, f=.66, h=.50, out=.05, **k):
    """A hand flat on its own thigh, wherever that thigh is: f = share of the way to the knee, h = height of the wrist above the bone."""
    M = np.eye(3) if side == "L" else MX; g = o["foot" + side]; H = M @ (J["hips"] + np.array(o["hips"], float) + eul(o["hipsR"]) @ (J["leg" + side] - J["hips"])); y = g.get("yaw", .12); p = V3(math.sin(y) * .9, 0, 1); K = two_bone(H, np.array(g["at"], float) + J["footL"], A_, B_, p)[0]; d = unit(K - H); n = V3(p[0], 1, 1); n = unit(n - d * (n @ d))
    return held(o, side, H + d * f * A_ + n * h + V3(out, 0, 0), unit(d + V3(-.18, 0, 0) - n * .10), n, on="world", pole=(1, .1, -.6), **{**dict(curl=(.18, .26, .12), clav=(-.12, .06)), **k})
def leaning(w):
    """For act(add=…): the hands go to the thighs as far as w(seconds) says, round the outside, not through them."""
    def f(p, t, o):
        k = w(t)
        if k <= 0: return
        q = dict(o); x, _, z = o["hips"]; q["hips"] = (x, fit(x, z, o["hipsR"], o["footL"], o["footR"]) - o["_dip"], z); b = sin(pi * k)
        for s in "LR": a = o["arm" + s]; o["arm" + s] = arm_goal(amix(arm(a["at"], a["pole"], a["fing"], a["back"], curl=a["curl"], index=a["index"], clav=a["clav"]), on_thigh(q, s, THIGH[s], .50 + .26 * b, .05 + .20 * b), k))
    return f
THIGH = dict(L=.62, R=.70)
SITF = dict(footL=foot(-.05, .02, .16), footR=foot(-.02, .15, .24))
def sitting(t=0.0):
    br = S1(t, 2); lk = S1(t, 1, -.05); o = dict(hips=(.01 * S1(t, 1), SEAT + .345 - J["legL"][1], -BACK - .06), hipsR=(-.13, .02, .0), spine=(.12 - .008 * br, .0, .01 * lk), chest=(.025 - .016 * br, .05 * lk, .012 * S1(t, 1, -.1)), neck=(.05, .08 * lk, 0), head=(-.055 + .025 * S1(t, 2, .1), .22 * S1(t, 1, -.09), .04 * S1(t, 1, -.2)), tail=(0, 0, .02 * lk), footL=foot_goal(SITF["footL"]), footR=foot_goal(SITF["footR"]))
    for s in "LR": o["arm" + s] = arm_goal(on_thigh(o, s, THIGH[s], clav=(-.12 + .012 * br, .06)))
    return o
clip("sit", 6.0, fps=9, seat=SEAT, back=BACK)(sitting)
def _seated():
    """The sitting pose as key values."""
    o = sitting(0); L, R = foot_goal(SITF["footL"]), foot_goal(SITF["footR"]); d = {k: o[k] for k in ("hipsR", "spine", "chest", "neck", "head", "tail")}; h = o["hips"]; d["hips"] = (h[0], fit(h[0], h[2], o["hipsR"], L, R) - h[1], h[2]); d.update(SITF)
    for s in "LR": a = o["arm" + s]; d["arm" + s] = arm(a["at"], a["pole"], a["fing"], a["back"], curl=a["curl"], index=a["index"], clav=a["clav"])
    return d
SITD = _seated(); _down = lambda z, h, tr, x=.02: (x, fit(x, z, tr, foot_goal(SITF["footL"]), foot_goal(SITF["footR"])) - (h - J["hips"][1]), z)      # hips at this height
act("sit_down", 1.7, (.24, dict(hips=(.04, .03, -.05), hipsR=(.10, .02, .02), chest=(.02, -.06, 0), neck=(.09, 0, 0), head=(.10, -.16, 0), **SITF)), (.66, dict(hips=_down(-.72, 2.62, (.46, 0, 0)), hipsR=(.46, .0, .0), spine=(.16, 0, 0), chest=(.10, 0, 0), neck=(-.02, 0, 0), head=(-.10, 0, 0), **both(hung(.10, .24, .45)), **SITF)), (1.02, dict(hips=_down(-1.24, SEAT + .345 + .02, (.16, 0, 0)), hipsR=(.16, 0, 0), spine=(.16, 0, 0), chest=(.10, 0, 0), neck=(.02, 0, 0), head=(-.02, .0, 0))),
    (1.14, dict(hips=_down(-1.26, SEAT + .345 - .035, (.02, 0, 0)))), (1.34, "base"), end=SITD, fps=20, soft=dict(spine=(4, .8), chest=(4, .75)), breath=0, add=leaning(lambda t: smooth(.34, .78, t)), at=1.04, seat=SEAT, back=BACK)
act("stand_up", 1.6, (.30, dict(hips=_down(-1.20, SEAT + .345, (.30, 0, 0)), hipsR=(.30, 0, 0), spine=(.20, 0, 0), chest=(.12, 0, 0), neck=(.0, 0, 0), head=(-.10, 0, 0))), (.46, dict(hips=_down(-1.02, SEAT + .43, (.52, 0, 0)), hipsR=(.52, 0, 0), spine=(.20, 0, 0), chest=(.12, 0, 0), head=(-.12, 0, 0))), (.78, dict(hips=_down(-.40, 2.86, (.34, 0, 0)), hipsR=(.34, 0, 0), spine=(.12, 0, 0), chest=(.06, 0, 0), head=(-.08, 0, 0), **both(hung(.18, .24, .40)), **SITF)),
    (1.06, dict(hips=(.05, .0, .04), hipsR=(-.05, .03, .03), spine=(-.01, 0, -.02), chest=(-.07, 0, -.02), neck=(.06, 0, 0), head=(-.05, 0, 0), **both(hung(-.12, .10, .24)))), (1.36, "base"), base=SITD, end=BASE, fps=20, breath=0, add=leaning(lambda t: 1 - smooth(.62, 1.02, t)), at=.46, seat=SEAT, back=BACK)

# ====================================================================== turning on the spot ======================================================================
TURN_T, TURN_A = 1.0, 1.75       # one round of two steps takes 1 s and turns by 100 degrees
def turning(t):
    """Small steps round to its left: the eyes go first, then the chest, the hips follow the feet. `turn`: radians a second at which the soles stand still."""
    duty = .62; o, fs = {}, {}; sw = {}
    for s, m, off in (("L", 1, .0), ("R", -1, .5)):
        ph = (t + off) % 1; half = TURN_A * duty / 2
        if ph < duty: a, y, pit = half - TURN_A * ph, 0.0, .55 * smooth(.66, 1, ph / duty)
        else: q = (ph - duty) / (1 - duty); e = curve([0, .5, 1], [-half, .02, half], -TURN_A * (1 - duty), -TURN_A * (1 - duty)); a, y, pit = e(q), .24 * sin(pi * q) ** 1.3, .55 * (1 - smooth(0, .5, q)) - .10 * sin(pi * q)
        p = ry(a) @ V3(m * (J["footL"][0] - .07), 0, .05); fs[s] = foot(p[0] * m - J["footL"][0], p[2], m * (a + m * .10), y=y, pitch=pit); sw[s] = y
    c = cos(tau * (t - duty / 2)); stand_on(o, .055 * c, .01, (.02, .10 + .05 * sin(tau * 2 * t), .030 * c), fs["L"], fs["R"], dip=.045 - .02 * cos(tau * 2 * (t - duty / 2))); lg = sin(tau * (t - .10)); o["spine"] = (.02, .10, -.02 * c); o["chest"] = (-.02, .13 + .05 * lg, -.02 * cos(tau * (t - .37))); o["neck"] = (.05, .13, 0); o["head"] = (-.02, .24, -.03); o["tail"] = (.03 * cos(tau * 2 * t), -.10, .05 * lg)
    o["armL"] = arm_goal(hung(-.16 + .10 * lg, .17, .34 + .04 * lg, .30, clav=(0, -.06))); o["armR"] = arm_goal(hung(.18 + .10 * lg, .16, .40 + .04 * lg, .36, clav=(0, .06))); return o
clip("turn_l", TURN_T, fps=24, turn=round(TURN_A / TURN_T, 3))(turning); clip("turn_r", TURN_T, fps=24, turn=-round(TURN_A / TURN_T, 3))(lambda t: mirror(turning(t)))

# ====================================================================== pictures and checks (for this file only) ======================================================================
WHO = {"woman": dict(fem=1), "man": dict(masc=1), "kid": dict(kid=1, masc=.1), "heavy": dict(masc=1, heavy=.9), "old": dict(fem=1, elder=1, heavy=.3), "tall": dict(masc=1, slim=.4)}; TALL = {"tall": 1.055}
DRESS = {"woman": ("#E9B48C", "#5A3520", "#E8E2D4", "#46597A", "#F1EDE4", "shoulder"), "man": ("#D9A07A", "#2E2019", "#4E6E8E", "#39424F", "#6A4A34", "side"), "kid": ("#F0C4A0", "#C08A48", "#E0A93A", "#3F5F8F", "#C93A3A", "side"), "heavy": ("#E6B090", "#8A8078", "#8A3A32", "#3F5F8F", "#4A4038", "side"), "old": ("#EFCDB2", "#D8D4CC", "#7A5A86", "#4A4A55", "#E8E2D8", "shoulder"), "tall": ("#7A4A30", "#1C1412", "#2F6A5A", "#B79B72", "#F1EDE4", "side")}
class People:
    """Dressed people, moved exactly as figure.js moves them."""
    def __init__(s, q=1, extra=()):
        import base, clothes, hair; s.B = B = base.load(); s.q = q; s.first = {}; hide = set(); G = []
        for n in ("top:shirt", "bottom:jeans", "shoes:sneakers"): m, kw = clothes.PARTS[n](B, q); hide |= set(kw["meta"].get("hide", ())); m = m.copy(); keep = [i for i, a in enumerate(m.a) if not (n[:6] == "bottom" and a[2] == "waist")]; m.f, m.a = [m.f[i] for i in keep], [m.a[i] for i in keep]; G.append(m)
        b = B.as_mesh([z for z in ZONES if z not in hide]); s.zone = [B.zone[i] for i, z in enumerate(B.zone) if z not in hide]; b.a = [("eye" if B.slot[f[0]] == "eye" else "skin", 1, "") for f in b.f]; s.body = Mesh().add(b)
        for m, n in zip(G, ("top", "bottom", "shoes")): s.zone += [n] * len(m.f); s.body.add(m.orient())
        used = sorted({i for f in s.body.f for i in f}); at = {j: i for i, j in enumerate(used)}; s.body.v = [s.body.v[i] for i in used]; s.body.w = [s.body.w[i] for i in used]; s.body.f = [tuple(at[i] for i in f) for f in s.body.f]; s.hair = {n: hair.PARTS["style:" + n](B, 2)[0] for n in ("side", "shoulder")}
        if extra: import beards, clothes_outer; s.hair.update({x: (clothes_outer.PARTS[x](B, 1) if x[:5] == "neck:" else beards.far(x, 2, B))[0] for x in extra})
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
        f = (ph % 1) * fr if c["loop"] else min(max(ph, 0), 1) * (fr - 1); a = int(f) % fr; b = (a + 1) % fr if c["loop"] else min(a + 1, fr - 1); t = f - int(f); s = np.where(np.sum(Q[a] * Q[b], axis=1) < 0, -1, 1)[:, None]; q = Q[a] * (1 - t) + Q[b] * s * t; return {b_: unq(q[BI[b_]]) for b_ in BONES}, H[a] * (1 - t) + H[b] * t
    return at, Q, worst
def look(P, names, o):
    """Moments of clips in rows: n = how many moments, who = woman,man,kid,heavy,old,tall, turn = degrees (0 front, 90 its left side, 180 back), from / to = part of the clip."""
    import bpy; from mathutils import Matrix
    n = int(o.get("n", 8)); who = o.get("who", "man").split(","); turns = [float(x) for x in o.get("turn", "90").split(",")]; px = int(o.get("px", 150)); cw, ch = float(o.get("cw", 3.3)), float(o.get("ch", 7.8)); t0, t1 = float(o.get("from", 0)), float(o.get("to", 1)); el = math.radians(float(o.get("up", 5))); rows = [(c, w, r) for c in names for w in who for r in turns]; lab = []
    lin = lambda h: [(lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)]; V, F, C = [], [], []; base_ = 0
    for ri, (c, w, r) in enumerate(rows):
        at = baked(c)[0]; loop = CLIPS[c]["loop"]; S = P.shape(w); skin, hc, top, bot, sho, sty = DRESS[w]; col = {"skin": skin, "eye": "#F4F0EA", "top": top, "top2": top, "bottom": bot, "bottom2": bot, "shoes": sho, "shoes2": sho, "sole": "#EFE8DA", "button": "#EFE9DC", "white": "#FBF8F1", "gold": "#E8B437", "hair": hc}; R = ry(math.radians(-r)); hh = [sty] + [x for x in P.hair if x in o.get("beard", "").split(",")]
        for k in range(n):
            ph = t0 + (t1 - t0) * (k / n if loop and t1 - t0 >= 1 else k / max(1, n - 1)); G, X = P.bones(w, *at(ph)); D = [(P.skin(w, G, X, S["P"], P.body.w), P.body)] + [(P.skin(w, G, X, S["H"][h], P.hair[h].w), P.hair[h]) for h in hh]
            for pts, m in D:
                keep = range(len(m.f)); shift = 0
                if "focus" in o: c0 = X[o["focus"]] + G[o["focus"]] @ (ARM_DIR * (.35 if o["focus"][:4] == "hand" else 0) * (V3(1, 1, 1) if o["focus"][-1] == "L" else V3(-1, 1, 1))); near_ = np.linalg.norm(pts - c0, axis=1) < float(o.get("r", .8)); keep = [i for i, f in enumerate(m.f) if all(near_[j] for j in f)]; shift = V3(0, ch / 2 - .55, 0) - R @ c0 * TALL.get(w, 1)
                q = pts * TALL.get(w, 1) @ R.T + shift + V3(k * cw, -ri * ch / cos(el), 0); V.append(np.column_stack([q[:, 0], -q[:, 2], q[:, 1]])); F += [tuple(i + base_ for i in m.f[f]) for f in keep]; C += [col.get(m.a[i][0], hc) for i in keep]; base_ += len(q)
        x0, x1, y = -cw / 2, (n - .5) * cw, -ri * ch / cos(el); V.append(np.array([(x0, 1.6, y - .005), (x1, 1.6, y - .005), (x1, -1.6, y - .005), (x0, -1.6, y - .005)])); F.append((base_, base_ + 3, base_ + 2, base_ + 1)); C.append("#9FAE94"); base_ += 4; lab.append((f"{c}  {w}  {CLIPS[c]['dur']} s" + (f"  {2 / CLIPS[c]['dur']:.2f} steps a second, step {CLIPS[c]['meta']['step']:.2f}" if "step" in CLIPS[c]["meta"] else ""), y))
    [bpy.data.objects.remove(x) for x in list(bpy.data.objects)]; sc = bpy.context.scene; me = bpy.data.meshes.new("p"); me.from_pydata(np.concatenate(V).tolist(), [], F); mats, ix = {}, []
    def mat(h):
        if h not in mats: m = bpy.data.materials.new(h); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*lin(h), 1); b.inputs["Roughness"].default_value = .75; me.materials.append(m); mats[h] = len(me.materials) - 1
        return mats[h]
    me.polygons.foreach_set("material_index", [mat(h) for h in C]); me.polygons.foreach_set("use_smooth", [True] * len(F)); me.update(); ob = bpy.data.objects.new("p", me); bpy.context.collection.objects.link(ob); w_, h_ = n * cw, len(rows) * ch
    d = V3(0, sin(el), cos(el)); ctr = V3((n - 1) * cw / 2, -(len(rows) - 1) * ch / cos(el) / 2 + ch / 2 - .95, 0); e = ctr + d * 60; bx = lambda v: (v[0], -v[2], v[1]); xx, yy = V3(1, 0, 0), np.cross(d, V3(1, 0, 0)); M = Matrix([[bx(xx)[i], bx(yy)[i], bx(d)[i], bx(e)[i]] for i in range(3)] + [[0, 0, 0, 1]]); cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.clip_end = 200; co = bpy.data.objects.new("c", cam); bpy.context.collection.objects.link(co); co.matrix_world = M; sc.camera = co; W_, H_ = int(n * px), int(px * h_ / cw); cam.ortho_scale = max(w_, h_)
    ink = bpy.data.materials.new("ink"); ink.use_nodes = True; ink.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.01, .015, .03, 1)
    for s, y in lab: cu = bpy.data.curves.new("t", "FONT"); cu.body = s; cu.size = float(o.get("text", .42)); cu.materials.append(ink); tx = bpy.data.objects.new("t", cu); bpy.context.collection.objects.link(tx); p = V3(-cw / 2 + .15, y, 0) - yy * .62 + d * 3; tx.matrix_world = Matrix([[bx(xx)[i], bx(yy)[i], bx(d)[i], bx(p)[i]] for i in range(3)] + [[0, 0, 0, 1]])
    wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*lin("#C4D2DE"), 1); bg.inputs[1].default_value = .85; sun = bpy.data.lights.new("s", "SUN"); sun.energy = 2.6; sun.angle = .08; so = bpy.data.objects.new("s", sun); bpy.context.collection.objects.link(so); so.rotation_euler = (math.radians(48), 0, math.radians(32))
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = int(o.get("spp", 8)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 2; sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y = W_, H_; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 88; f = os.path.join(OUT, f"moves-{o.get('out', 'look')}.jpg"); sc.render.filepath = f; os.makedirs(OUT, exist_ok=True); bpy.ops.render.render(write_still=True); print("picture", os.path.basename(f), W_, H_, flush=True)
def deepest(P, Pt, step=3):
    """How deep hands and lower arms are inside the body and its clothes, and where."""
    zone = P.zone; arms_ = {"hand", "forearmA", "forearmB", "uparmA", "uparmB"}; W_ = np.array(P.body.w); near = W_[:, [BI[b + s] for b in ("arm", "fore", "hand", "thumb", "indx", "indt", "fing", "tip") for s in "LR"]].sum(axis=1); isarm = W_[:, [BI[b + s] for b in ("fore", "hand", "thumb", "indx", "indt", "fing", "tip") for s in "LR"]].sum(axis=1) > .9; Fb = [f for f, z in zip(P.body.f, zone) if not any(near[i] > .3 for i in f)]; side = np.sign(np.array(P.body.v)[:, 0]); shoe = sorted({i for f, z in zip(P.body.f, zone) if z == "shoes" for i in f})
    T = BVHTree.FromPolygons([Vector(p) for p in Pt], Fb); best = (0, V3(0, 0, 0))
    for i in np.where(isarm)[0][::step]:
        p = Vector(Pt[i]); h = T.find_nearest(p, .5)
        if h[0] is not None and (p - h[0]).dot(h[1]) < 0 and h[3] > best[0] and all(T.ray_cast(p, Vector(d), 3)[0] is not None for d in ((0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0))): best = (h[3], Pt[i])
    return best
def scan(P, o):
    """How far the arms have to hang from the body, for every body."""
    for w in WHO:
        for inw in (.34, .12):
            row = []
            for flex in (.17, .30):
                for ab in (.08, .12, .16, .20, .24, .28): L, hp, _ = solve({**idle_calm(0), "armL": arm_goal(hung(0, ab, flex, inw)), "armR": arm_goal(hung(0, ab, flex, inw))}); G, X = P.bones(w, L, hp); row.append(f"{ab}: {deepest(P, P.skin(w, G, X, P.shape(w)['P'], P.body.w))[0]:.2f}")
                row.append("|")
            print(w, "inwards", inw, " ".join(row), flush=True)
def thumbs(P, o):
    """Looks for the turns of the thumb that lay it on the closed fingers (fist, one) or loosely beside them (loose); prints them and shows the hands."""
    B = P.body; W_ = np.array(B.w); own = W_[:, [BI[b + "L"] for b in ("hand", "thumb", "fing", "tip", "indx", "indt")]].sum(axis=1); th = W_[:, BI["thumbL"]]; V = np.array(B.v); HN = [f for f in B.f if all(own[i] > .5 and th[i] < .30 for i in f)]; T = V[(th > .80)]; Jt = J["thumbL"]; far = np.linalg.norm(T - Jt, axis=1); tip0 = T[far > np.percentile(far, 85)].mean(axis=0); ax = unit(tip0 - Jt); along = (T - Jt) @ ax; T, along = T[along > .02], along[along > .02]; out = []; print("thumb at rest points", np.round([ax @ ARM_DIR, ax @ HAND_N, ax[2]], 2), "length", round(float(along.max()), 3), len(T), "points")
    TURN = lambda a, b, g: axis(ARM_DIR, a) @ axis((0, 0, 1), b) @ axis(HAND_N, g)
    for name, c, ix, want in (("loose", (.34, .40), (.28, .34), (.93, -.14, .33)), ("easy", (.45, .50), (.37, .42), (.92, -.20, .33)), ("half", (.72, .78), (.60, .66), (.86, -.40, .25)), ("side", (1.28, .62), (1.18, .66), (.90, -.32, .20)), ("wrap", (1.28, .62), (1.18, .66), (.38, -.45, -.80)), ("one", (1.22, .60), ONE, (.45, -.45, -.75)), ("up", (1.28, .62), (1.18, .66), (-.08, -.05, 1))):
        L = {"fingL": axis((0, 0, 1), -c[0] * 1.45), "tipL": axis((0, 0, 1), -c[1] * 1.5), "indxL": axis((0, 0, 1), -ix[0] * 1.45), "indtL": axis((0, 0, 1), -ix[1] * 1.5)}; G, X = fk(L, V3(0, 0, 0)); Q = np.zeros_like(V); [np.add(Q, W_[:, i:i + 1] * ((V - J[b]) @ G[b].T + X[b]), out=Q) for i, b in enumerate(BONES)]
        tree = BVHTree.FromPolygons([Vector(p) for p in Q], HN);
        def cost(t):
            R = TURN(*t); S_ = (T - Jt) @ R.T + Jt; d = []
            for p in S_: h = tree.find_nearest(Vector(p)); d.append((h[3] if (Vector(p) - h[0]).dot(h[1]) >= 0 else -h[3]) if h[0] is not None else .3)
            d = np.array(d); low = d[along > along.max() * .45].min(); hug = 4 * float(np.clip(d[along > along.max() * .6], 0, 1).mean()) if name in ("wrap", "one") else 0      # on a fist the thumb lies on the fingers
            return hug + math.acos(max(-1, min(1, float((R @ ax) @ (unit(ARM_DIR * want[0] + HAND_N * want[1] + V3(0, 0, want[2]))))))) + 25 * max(0, -.012 - low) + .05 * float(np.linalg.norm(t))
        best = min(((cost((a, b, g)), (a, b, g)) for a in np.arange(-1.8, 1.81, .3) for b in np.arange(-1.5, .91, .3) for g in np.arange(-1.2, 1.81, .3)), key=lambda x: x[0]); st = .15
        while st > .02: best = min([best] + [(cost(tuple(np.array(best[1]) + np.array(d) * st)), tuple(np.array(best[1]) + np.array(d) * st)) for d in __import__("itertools").product((-1, 0, 1), repeat=3)], key=lambda x: x[0]); st *= .6
        print(name, "Thumb(%.2f, %.2f, %.2f)" % best[1], "cost", round(best[0], 3), flush=True); out.append(((*c, Thumb(*best[1])), ix))
    return out
def reach(P, o):
    """Hanging arms: how far the hand sinks in on every body, and how wide the arms then look."""
    who = ("woman", "kid", "heavy", "man", "old"); print("swing flex inw ab: hand x | depth", *who)
    for sw in (0, .10, .20):
        for fl in (.20, .34):
            for inw in (.15, .45, .80):
                for ab in (.10, .15, .20):
                    a = arm_goal(arm(**hang(sw, ab, fl, inw))); L, hp, _ = solve({**idle_calm(0), "armL": a, "armR": a}); r = []
                    for w in who: G, X = P.bones(w, L, hp); r.append(f"{deepest(P, P.skin(w, G, X, P.shape(w)['P'], P.body.w))[0]:.2f}")
                    print(sw, fl, inw, ab, "x", round(float(a["at"][0]), 2), "|", *r, flush=True)
def check(P, names, o):
    """Per clip and body: how far standing feet slide and sink in, how deep hands and lower arms are in the body, how quickly joints turn, the seam."""
    zone = P.zone; arms_ = {"hand", "forearmA", "forearmB", "uparmA", "uparmB"}; W_ = np.array(P.body.w); near = W_[:, [BI[b + s] for b in ("arm", "fore", "hand", "thumb", "indx", "indt", "fing", "tip") for s in "LR"]].sum(axis=1); isarm = W_[:, [BI[b + s] for b in ("fore", "hand", "thumb", "indx", "indt", "fing", "tip") for s in "LR"]].sum(axis=1) > .9; Fb = [f for f, z in zip(P.body.f, zone) if not any(near[i] > .3 for i in f)]; side = np.sign(np.array(P.body.v)[:, 0]); shoe = sorted({i for f, z in zip(P.body.f, zone) if z == "shoes" for i in f})
    for name in names:
        c = CLIPS[name]; at, Q, short = baked(name); lp = c["loop"]; D = Q if not lp else np.vstack([Q, Q[:1]]); st = np.degrees(2 * np.arccos(np.clip(np.abs(np.sum(D[1:] * D[:-1], axis=2)), 0, 1))) * c["fps"]; fast = np.unravel_index(np.argmax(st), st.shape); seam = st[-1].max() / c["fps"] if lp else 0; inner = st[:-1].max() / c["fps"] if lp else 0; v = c["meta"].get("v", 0); turn_ = c["meta"].get("turn", 0)
        print(f"{name}: legs too short {short:.3f}, seam {seam:.1f} (inside {inner:.1f}) degrees, quickest {BONES[fast[1]]} {st.max():.0f} degrees a second at {fast[0] / c['fps'] / c['dur']:.2f}" + (f", v {v}" if v else ""), flush=True); res = []
        for w in o.get("who", "woman,man,kid,heavy,old").split(","):
            S = P.shape(w); n = int(o.get("n", 24)); low = 9; slide = []; deep = (0, ""); prev = None; gap = 9; shoes = np.array(shoe); track = []
            for k in range(n + (1 if lp else 0)):
                ph = k / n if lp else k / (n - 1); G, X = P.bones(w, *at(ph)); Pt = P.skin(w, G, X, S["P"], P.body.w); low = min(low, float(Pt[shoes, 1].min())); track.append(Pt[shoes])
                if k < n:
                    T = BVHTree.FromPolygons([Vector(p) for p in Pt], Fb); hits = []
                    for i in np.where(isarm)[0][::3]:
                        p = Vector(Pt[i]); h = T.find_nearest(p, .5)
                        if h[0] is not None and (p - h[0]).dot(h[1]) < 0 and h[3] > deep[0] and T.ray_cast(p, Vector((0, 0, 1)), 3)[0] is not None and T.ray_cast(p, Vector((0, 0, -1)), 3)[0] is not None and T.ray_cast(p, Vector((1, 0, 0)), 3)[0] is not None and T.ray_cast(p, Vector((-1, 0, 0)), 3)[0] is not None: deep = (h[3], f"{ph:.2f} {'L' if Pt[i][0] > 0 else 'R'} x{Pt[i][0]:.2f} y{Pt[i][1]:.1f} z{Pt[i][2]:.1f}")
            dt = c["dur"] / (n if lp else n - 1)
            for a, b in zip(track, track[1:]):
                on = (a[:, 1] < .035) & (b[:, 1] < .035)
                if on.any(): dd = b[on] - a[on]; dd[:, 2] += v * S["leg"] * dt; dd[:, 0] += turn_ * dt * a[on][:, 2]; dd[:, 2] -= turn_ * dt * a[on][:, 0]; slide.append(float(np.linalg.norm(dd[:, [0, 2]], axis=1).mean() / dt))
            sl = sorted(slide) or [0]; res.append(f"{w}: lowest {low:.3f}, standing soles slide {sl[len(sl) // 2]:.2f}, at worst {sl[-1]:.2f} a second" + (f" ({sl[len(sl) // 2] / (v * S['leg']) * 100:.0f} and {sl[-1] / (v * S['leg']) * 100:.0f} %)" if v else "") + (f", arm {deep[0]:.2f} in the body ({deep[1]})" if deep[0] > .03 else ""))
        print("   " + "\n   ".join(res), flush=True)
if __name__ == "__main__":      # check NAMES | look NAMES options | hands x; several one after the other with "/" between them; NAMES: ids with commas, or all
    import clips_moves as me, time, traceback; a = sys.argv[sys.argv.index("--") + 1:]; t_ = time.time(); jobs = [[]]
    for x in a: jobs.append([]) if x == "/" else jobs[-1].append(x)
    ob_ = lambda j: dict(x.split("=", 1) for x in j if "=" in x); P_ = me.People(int(ob_(a).get("q", 1)), sorted({x for j in jobs for x in ob_(j).get("beard", "").split(",") if x})); print("people ready", round(time.time() - t_, 1), flush=True); bad = 0
    for j in jobs:
        try:
            opt, names = ob_(j), j[1].split(","); names = [n for n in me.CLIPS if OWNER.get("clip:" + n) == "clips_moves"] if names == ["all"] else names
            if j[0] == "hands":      # finger bends close up
                HS = [arm((.95, 4.6, .85), (.5, -1, -.4), (-.05, .72, 1), (1, .05, .05), curl=c, index=i) for c, i in ([((1.28, .62, float(x)), (1.18, .66)) for x in opt["thumb"].split(",")] if "thumb" in opt else ((me.FIST, (1.18, .66)), (me.THUMB, (1.18, .66)), (ALONE, ONE), (FLAT, None), (SOFTH, None), ((.34, .40, .25), None)))]
                CLIPS["hands"] = dict(fn=lambda t: {**me.idle_calm(0), "armR": me.arm_goal(HS[int(t * len(HS) + .5) % len(HS)])}, dur=len(HS), loop=True, fps=1, meta={}); me.look(P_, ["hands"], {**dict(n=len(HS), focus="handR", cw=1.5, ch=1.9, turn="0,-90,90", px=190, text=.12, out="hands"), **opt})
            elif j[0] == "thumbs":
                HS = [me.arm((.95, 4.9, .85), (.5, -1, -.4), (0, 1, 0), (.35, 0, -1), curl=c, index=i) for c, i in me.thumbs(P_, opt)]; CLIPS["hands"] = dict(fn=lambda t: {**me.idle_calm(0), "armR": me.arm_goal(HS[int(t * len(HS) + .5) % len(HS)])}, dur=len(HS), loop=True, fps=1, meta={}); me.look(P_, ["hands"], {**dict(n=len(HS), focus="handR", cw=1.5, ch=1.9, turn="0,-90,90,180", px=230, text=.12, out="thumbs"), **opt})
            elif j[0] == "reach": me.reach(P_, opt)
            elif j[0] == "check": me.check(P_, names, opt)
            elif j[0] == "scan": me.scan(P_, opt)
            else: me.look(P_, names, opt)
        except Exception: traceback.print_exc(); bad = 1
        print("time", round(time.time() - t_, 1), flush=True)
    if bad: sys.exit(1)
