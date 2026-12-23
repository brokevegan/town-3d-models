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
def arm(at, pole=(.3, -.4, -1), fing=None, back=None, wrist=(0, 0, 0), curl=.35, index=None, clav=(-.13, 0)):
    """An arm as 18 numbers that can be mixed: the way from the shoulder to the wrist (direction, length), where the elbow points, the hand against the forearm, fingers, shoulder blade."""
    at, pole = np.array(at, float), unit(np.array(pole, float)); c = tuple(curl) if isinstance(curl, tuple) else (curl, curl, curl * .6); ix = index or (c[0] * .82, c[1] * .85); Rf, _ = _fore(at, pole, clav)
    R = Rf.T @ (frame(np.array(fing, float), np.array(back, float)) @ _FH) if fing is not None else axis(ARM_DIR, wrist[2]) @ axis(ARM_H, wrist[0]) @ axis((0, 0, 1), wrist[1]); q = quat(R); d = at - SH
    return np.r_[unit(d), np.linalg.norm(d), pole, q * (1 if q[3] >= 0 else -1), c, ix, clav]
def arm_goal(a, b=None):
    """18 numbers -> what rig.solve wants. b: the same a little earlier: the hand comes after the arm."""
    b = a if b is None else b; at = SH + unit(a[:3]) * a[3]; pole = unit(a[4:7]); cl = tuple(a[16:18]); Rf, _ = _fore(at, pole, cl); R = Rf @ unq(b[7:11]); return dict(at=at, pole=pole, fing=R @ ARM_DIR, back=R @ HAND_N, curl=tuple(b[11:14]), index=tuple(b[14:16]), clav=cl)
def hung(sw=0.0, ab=.075, flex=.20, inw=.34, **k): return arm(**hang(sw, ab, flex, inw, **k))
def foot(x=0.0, z=0.0, yaw=.13, y=0.0, pitch=0.0, toe=None, roll=0.0):
    """Where the sole stands. pitch > 0 lifts the heel (the ball stays where it is and the toes stay flat), < 0 lifts the toes. toe: bend of the toes in the air."""
    return np.array([x, y, z, yaw, pitch, 9 if toe is None else toe, roll], float)
def foot_goal(f):
    x, y, z, yaw, p, toe, roll = f; piv = BALL if p > 0 else HEEL; at = V3(x, y, z) + ry(yaw) @ (piv - rx(p) @ piv); tb = -max(p, 0) * .92; k = smooth(.0, .22, y); return dict(at=at, yaw=yaw, pitch=p, roll=roll, toe=lerp(tb, -.12 if toe > 5 else toe, k))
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
            armL=hung(-.02, .085, .17), armR=hung(.03, .070, .21), footL=foot(-.075, -.02, .13), footR=foot(-.02, .15, .30))
LAG = dict(hips=0, hipsR=0, spine=.02, chest=.035, neck=.05, head=.06, tail=.10, armL=.03, armR=.03, footL=0, footR=0); HAND = .045      # seconds behind the hips; the hand behind its arm
SOFT = dict(hipsR=(5, .8), spine=(4.5, .72), chest=(4.2, .66), neck=(4, .66), head=(3.6, .60), armL=(4.6, .66), armR=(4.6, .66), tail=(2.2, .30))      # swings a second and how quickly they die away
class act:
    """@act("wave", 2.2, (seconds, dict(channel=value, …)), …): a move from key poses. A value HOLD keeps the last one; "base" instead of a dict brings every channel back."""
    RATE = 120
    def __init__(s, name, dur, *ks, base=None, loop=False, fps=20, lag=None, soft=None, breath=1, add=None, **meta):
        s.dur, s.loop, s.base, s.lag, s.soft, s.breath, s.add = dur, loop, {**BASE, **(base or {})}, {**LAG, **(lag or {})}, {**SOFT, **(soft or {})}, breath, add; s.ks = sorted(ks, key=lambda k: k[0]); s.C = None; s.__module__ = act.__module__; clip(name, dur, loop=loop, fps=fps, **meta)(s)
    def make(s):
        s.C = {}; N = round(s.dur * s.RATE); used = {c for _, d in s.ks if d != "base" for c in d}
        for c, b in s.base.items():
            b = np.array(b, float); rows, last = [] if s.loop else [(0.0, b)], b
            for t, d in s.ks:
                if d == "base":
                    if c in used: last = b; rows.append((t, b))
                elif c in d: last = last if isinstance(d[c], str) else np.array(d[c], float); rows.append((t, last))
            if not s.loop: rows = [r for r in rows if r[0] < s.dur - 1e-6] + [(s.dur, b)]
            if not rows: rows = [(0.0, b)]
            if c in ("armL", "armR"):      # the shorter way round for the turn of the hand
                for i in range(1, len(rows)):
                    if np.dot(rows[i][1][7:11], rows[i - 1][1][7:11]) < 0: r = rows[i][1].copy(); r[7:11] *= -1; rows[i] = (rows[i][0], r)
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
                    for i in range(N + 1): k = smooth(s.dur - .30, s.dur, i / s.RATE); out[i] = out[i] * (1 - k) + b * k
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
                  arms=lambda a, e, w, b: hang(.72 * a - .20, .17 + .05 * max(0, -a), 1.62 + .22 * e, .42, wrist=(.05 - .12 * w, 0, 0), curl=(.72, .78, .45), clav=(.05 + .03 * b, .20 * a)))
@clip("jog", JOG_T, fps=30, v=JOG_V, step=round(JOG_V * JOG_T / 2, 3))
def jog(t):
    """How the player gets about: upright, light and unhurried; low knees, loose shoulders, half-open hands."""
    return runner(t, JOG_V, JOG_T, duty=.300, front=.92, y=-.165, rise=.070, lean=.115, strike=-.20, push=.98, width=-.175, yaw=.15, twist=.22, roll=.045, sway=.035, swing=[(.20, -20, 52), (.42, 6, 78), (.64, 33, 68), (.84, 37, 38)],
                  arms=lambda a, e, w, b: hang(.50 * a - .12, .14 + .04 * max(0, -a), 1.36 + .20 * e, .46, wrist=(.10 - .16 * w, 0, 0), curl=(.50, .56, .35), clav=(-.06 + .03 * b, .14 * a)))

# ====================================================================== standing with character ======================================================================
@clip("idle_proud", 6.0, fps=10)
def idle_proud(t):
    """Hands on the hips, feet apart, chest out, chin up; one deep breath, then a look to both sides."""
    br = S1(t, 2); big = .5 - .5 * cos(tau * t); lk = sin(tau * (t - .08)); sh = S1(t, 1); fl, fr = foot(.10, -.02, .34), foot(.10, .07, .40); L, R = foot_goal(fl), foot_goal(fr); tr = (-.045, .03 * sh, .012 * sh); x = .015 * sh; o = dict(hipsR=tr, hips=(x, fit(x, .02, tr, L, R), .02), footL=L, footR=R)
    o["spine"] = (-.015 - .010 * br, .02 * S1(t, 1, -.05), -.008 * sh); o["chest"] = (-.085 - .022 * br - .015 * big, .05 * S1(t, 1, -.09), -.006 * sh); o["neck"] = (.06, .10 * lk, 0); o["head"] = (-.085 - .02 * big, .20 * sin(tau * (t - .11)), -.03 * sin(tau * (t - .13))); o["tail"] = (0, 0, .02 * sh)
    for s in "LR": o["arm" + s] = arm_goal(held(o, s, (.83, 3.86, -.10), (-.50, -.42, .76), (.80, .20, .55), pole=(1, .05, -.50), curl=(.30, .30, .10), clav=(-.06 + .03 * br, -.14)))
    return o

# ====================================================================== greeting ======================================================================
UP_OUT, UP_IN = arm((1.30, 5.36, .36), (.5, -1, -.15), (.62, 1, .05), (.10, .05, -1), curl=(.06, .08, .05), clav=(-.02, 0)), arm((.92, 5.62, .40), (.7, -1, -.15), (-.30, 1, .08), (-.05, .08, -1), curl=(.10, .12, .10), clav=(-.02, 0))
act("wave", 2.2, (.14, dict(hips=(.085, .05, .0), chest=(.03, -.10, -.06), head=(.02, -.04, -.04), armR=hung(-.05, .20, .45))),
    (.44, dict(hips=(.10, .0, .02), hipsR=(-.03, .02, .07), spine=(.0, -.02, .03), chest=(-.06, .06, .08), head=(-.06, -.05, -.12), armR=UP_OUT, armL=hung(-.08, .13, .24))), (.66, dict(armR=UP_IN, head=(-.05, -.03, -.09))), (.88, dict(armR=UP_OUT, head=(-.07, -.06, -.13), chest=HOLD, spine=HOLD, hips=HOLD, hipsR=HOLD)),
    (1.10, dict(armR=UP_IN, head=(-.05, -.03, -.09))), (1.32, dict(armR=UP_OUT, head=(-.06, -.05, -.12), chest=HOLD, spine=HOLD, hips=HOLD, hipsR=HOLD, armL=HOLD)), (1.50, dict(armR=UP_IN)), (1.92, "base"), at=.66)

# ====================================================================== small emotions ======================================================================
FIST = (1.0, 1.0, .75)
VUP = arm((1.05, 6.18, .22), (1, -.1, -.5), (.25, 1, .05), (.55, -.1, -.85), curl=FIST, clav=(.02, 0))
act("cheer", 2.1, (.24, dict(hips=(.02, .52, -.10), hipsR=(.26, 0, .01), spine=(.14, 0, 0), chest=(.16, 0, 0), neck=(-.05, 0, 0), head=(-.22, 0, 0), armL=hung(-.62, .24, .62, curl=FIST), armR=hung(-.62, .24, .62, curl=FIST))),
    (.44, dict(hips=(0, .0, .06), hipsR=(-.05, 0, 0), spine=(-.05, 0, 0), chest=(-.12, 0, 0), head=(-.12, 0, 0), footL=foot(-.02, 0, .14, pitch=.85), footR=foot(-.02, .10, .20, pitch=.85), armL=arm((.95, 5.10, .62), (1, -.6, -.4), (.2, 1, .2), (.6, 0, -.7), curl=FIST), armR=arm((.95, 5.10, .62), (1, -.6, -.4), (.2, 1, .2), (.6, 0, -.7), curl=FIST))),
    (.62, dict(hips=(0, .06, .04), footL=foot(.0, -.10, .14, y=.62, pitch=.75, toe=.10), footR=foot(.0, -.22, .16, y=.66, pitch=.95, toe=.10), armL=VUP, armR=VUP, chest=(-.16, 0, 0), head=(-.20, 0, 0))),
    (.80, dict(hips=(0, .04, .02), footL=foot(0, 0, .15), footR=foot(0, .08, .20), chest=(-.05, 0, 0))), (.94, dict(hips=(0, .34, -.04), hipsR=(.12, 0, 0), spine=(.08, 0, 0), chest=(.06, 0, 0), head=(-.18, 0, 0), armL=arm((1.0, 5.72, .42), (1, -.5, -.4), (.1, 1, .1), (.55, 0, -.8), curl=FIST), armR=arm((1.0, 5.72, .42), (1, -.5, -.4), (.1, 1, .1), (.55, 0, -.8), curl=FIST), footL=HOLD, footR=HOLD)),
    (1.16, dict(hips=(0, .0, .02), hipsR=(-.04, 0, .02), spine=(-.03, 0, 0), chest=(-.13, 0, 0), head=(-.16, 0, .05), armL=VUP, armR=VUP)), (1.42, dict(hips=(.03, .03, .02), chest=HOLD, head=(-.14, 0, -.04), armL=HOLD, armR=HOLD, footL=HOLD, footR=HOLD)), (1.86, "base"), soft=dict(armL=(5.2, .7), armR=(5.2, .7)), at=.62)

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
        f = (ph % 1) * fr if c["loop"] else min(max(ph, 0), 1) * (fr - 1); a = int(f) % fr; b = (a + 1) % fr if c["loop"] else min(a + 1, fr - 1); t = f - int(f); s = np.where(np.sum(Q[a] * Q[b], axis=1) < 0, -1, 1)[:, None]; q = Q[a] * (1 - t) + Q[b] * s * t; return {b_: unq(q[BI[b_]]) for b_ in BONES}, H[a] * (1 - t) + H[b] * t
    return at, Q, worst
def look(P, names, o):
    """Moments of clips in rows: n = how many moments, who = woman,man,kid,heavy,old,tall, turn = degrees (0 front, 90 its left side, 180 back), from / to = part of the clip."""
    import bpy; from mathutils import Matrix
    n = int(o.get("n", 8)); who = o.get("who", "man").split(","); turns = [float(x) for x in o.get("turn", "90").split(",")]; px = int(o.get("px", 150)); cw, ch = float(o.get("cw", 3.3)), float(o.get("ch", 7.8)); t0, t1 = float(o.get("from", 0)), float(o.get("to", 1)); el = math.radians(float(o.get("up", 5))); rows = [(c, w, r) for c in names for w in who for r in turns]; lab = []
    lin = lambda h: [(lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)]; V, F, C = [], [], []; base_ = 0
    for ri, (c, w, r) in enumerate(rows):
        at = baked(c)[0]; loop = CLIPS[c]["loop"]; S = P.shape(w); skin, hc, top, bot, sho, sty = DRESS[w]; col = {"skin": skin, "eye": "#F4F0EA", "top": top, "top2": top, "bottom": bot, "bottom2": bot, "shoes": sho, "shoes2": sho, "sole": "#EFE8DA", "button": "#EFE9DC", "white": "#FBF8F1", "gold": "#E8B437", "hair": hc}; R = ry(math.radians(-r)); hh = [sty] + [x for x in P.hair if ":" in x]
        for k in range(n):
            ph = t0 + (t1 - t0) * (k / n if loop and t1 - t0 >= 1 else k / max(1, n - 1)); G, X = P.bones(w, *at(ph)); D = [(P.skin(w, G, X, S["P"], P.body.w), P.body)] + [(P.skin(w, G, X, S["H"][h], P.hair[h].w), P.hair[h]) for h in hh]
            for pts, m in D: q = pts * TALL.get(w, 1) @ R.T + V3(k * cw, -ri * ch / cos(el), 0); V.append(np.column_stack([q[:, 0], -q[:, 2], q[:, 1]])); F += [tuple(i + base_ for i in f) for f in m.f]; C += [col.get(a[0], hc) for a in m.a]; base_ += len(q)
        x0, x1, y = -cw / 2, (n - .5) * cw, -ri * ch / cos(el); V.append(np.array([(x0, 1.6, y - .005), (x1, 1.6, y - .005), (x1, -1.6, y - .005), (x0, -1.6, y - .005)])); F.append((base_, base_ + 3, base_ + 2, base_ + 1)); C.append("#9FAE94"); base_ += 4; lab.append((f"{c}  {w}  {CLIPS[c]['dur']} s" + (f"  {2 / CLIPS[c]['dur']:.2f} steps a second, step {CLIPS[c]['meta']['step']:.2f}" if "step" in CLIPS[c]["meta"] else ""), y))
    [bpy.data.objects.remove(x) for x in list(bpy.data.objects)]; sc = bpy.context.scene; me = bpy.data.meshes.new("p"); me.from_pydata(np.concatenate(V).tolist(), [], F); mats, ix = {}, []
    def mat(h):
        if h not in mats: m = bpy.data.materials.new(h); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*lin(h), 1); b.inputs["Roughness"].default_value = .75; me.materials.append(m); mats[h] = len(me.materials) - 1
        return mats[h]
    me.polygons.foreach_set("material_index", [mat(h) for h in C]); me.polygons.foreach_set("use_smooth", [True] * len(F)); me.update(); ob = bpy.data.objects.new("p", me); bpy.context.collection.objects.link(ob); w_, h_ = n * cw, len(rows) * ch
    d = V3(0, sin(el), cos(el)); ctr = V3((n - 1) * cw / 2, -(len(rows) - 1) * ch / cos(el) / 2 + ch / 2 - .95, 0); e = ctr + d * 60; bx = lambda v: (v[0], -v[2], v[1]); xx, yy = V3(1, 0, 0), np.cross(d, V3(1, 0, 0)); M = Matrix([[bx(xx)[i], bx(yy)[i], bx(d)[i], bx(e)[i]] for i in range(3)] + [[0, 0, 0, 1]]); cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.clip_end = 200; co = bpy.data.objects.new("c", cam); bpy.context.collection.objects.link(co); co.matrix_world = M; sc.camera = co; W_, H_ = int(n * px), int(px * h_ / cw); cam.ortho_scale = max(w_, h_)
    ink = bpy.data.materials.new("ink"); ink.use_nodes = True; ink.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.01, .015, .03, 1)
    for s, y in lab: cu = bpy.data.curves.new("t", "FONT"); cu.body = s; cu.size = .42; cu.materials.append(ink); tx = bpy.data.objects.new("t", cu); bpy.context.collection.objects.link(tx); p = V3(-cw / 2 + .15, y, 0) - yy * .62 + d * 3; tx.matrix_world = Matrix([[bx(xx)[i], bx(yy)[i], bx(d)[i], bx(p)[i]] for i in range(3)] + [[0, 0, 0, 1]])
    wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*lin("#C4D2DE"), 1); bg.inputs[1].default_value = .85; sun = bpy.data.lights.new("s", "SUN"); sun.energy = 2.6; sun.angle = .08; so = bpy.data.objects.new("s", sun); bpy.context.collection.objects.link(so); so.rotation_euler = (math.radians(48), 0, math.radians(32))
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = int(o.get("spp", 8)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 2; sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y = W_, H_; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 88; f = os.path.join(OUT, f"moves-{o.get('out', 'look')}.jpg"); sc.render.filepath = f; os.makedirs(OUT, exist_ok=True); bpy.ops.render.render(write_still=True); print("picture", os.path.basename(f), W_, H_, flush=True)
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
                        if h[0] is not None and (p - h[0]).dot(h[1]) < 0 and h[3] > deep[0] and T.ray_cast(p, Vector((0, 0, 1)), 3)[0] is not None and T.ray_cast(p, Vector((0, 0, -1)), 3)[0] is not None and T.ray_cast(p, Vector((1, 0, 0)), 3)[0] is not None and T.ray_cast(p, Vector((-1, 0, 0)), 3)[0] is not None: deep = (h[3], f"{ph:.2f} {'L' if Pt[i][0] > 0 else 'R'} y{Pt[i][1]:.1f} z{Pt[i][2]:.1f}")
            dt = c["dur"] / (n if lp else n - 1)
            for a, b in zip(track, track[1:]):
                on = (a[:, 1] < .035) & (b[:, 1] < .035)
                if on.any(): dd = b[on] - a[on]; dd[:, 2] += v * S["leg"] * dt; slide.append(float(np.linalg.norm(dd[:, [0, 2]], axis=1).mean() / dt))
            sl = sorted(slide) or [0]; res.append(f"{w}: lowest {low:.3f}, standing soles slide {sl[len(sl) // 2]:.2f}, at worst {sl[-1]:.2f} a second" + (f" ({sl[len(sl) // 2] / (v * S['leg']) * 100:.0f} and {sl[-1] / (v * S['leg']) * 100:.0f} %)" if v else "") + (f", arm {deep[0]:.2f} in the body ({deep[1]})" if deep[0] > .03 else ""))
        print("   " + "\n   ".join(res), flush=True)
if __name__ == "__main__":
    import clips_moves as me, time; a = sys.argv[sys.argv.index("--") + 1:]; t_ = time.time(); opt = dict(x.split("=", 1) for x in a if "=" in x); do, names = a[0].split("+"), a[1].split(","); P_ = me.People(int(opt.get("q", 1)), [x for x in opt.get("beard", "").split(",") if x]); print("people ready", round(time.time() - t_, 1), flush=True); names = [n for n in me.CLIPS if OWNER["clip:" + n] == "clips_moves"] if names == ["all"] else names
    if "check" in do: me.check(P_, names, opt); print("checked", round(time.time() - t_, 1), flush=True)
    if "look" in do: me.look(P_, names, opt)
    print("time", round(time.time() - t_, 1))
