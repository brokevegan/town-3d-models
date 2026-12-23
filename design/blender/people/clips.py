# Town people, part 5: the animation clips. Each clip is a function of its phase (0..1) returning goals for rig.solve.
from rig import *
CLIPS = {}
def clip(name, dur, loop=True, fps=24, **meta):
    def deco(fn): OWNER["clip:" + name] = fn.__module__; CLIPS[name] = dict(fn=fn, dur=dur, loop=loop, fps=fps, meta=meta); return fn
    return deco
S1 = lambda t, k=1, ph=0.0: sin(tau * (k * t + ph))

def hang(sw=0.0, ab=.075, flex=.20, inw=.34, wrist=(.10, 0, 0), curl=(.34, .40, .25), clav=(0, 0)):
    """An arm hanging down: swing forwards, out from the body, bend of the elbow. The shoulders hang too (clav 0 = relaxed)."""
    at, pole = fk_arm(sw, ab, flex, inw); return dict(at=at, pole=pole, wrist=wrist, curl=curl, clav=(clav[0] - .13, clav[1]))
def feet(l=(0, 0, 0), r=(0, 0, 0), yl=.16, yr=.16): return dict(footL=dict(at=l, yaw=yl), footR=dict(at=r, yaw=yr))
def stand(x, z, turn, foot, leg="L", k=.9990):
    """Where the hips have to be so that the standing leg is straight (k = 1 would be stretched out completely): (x, height, z)."""
    m = 1 if leg == "L" else -1; o = eul(turn) @ ((J["leg" + leg] - J["hips"])); a = np.array(foot["at"], float) * V3(m, 1, 1) + J["foot" + leg]; d = a - (J["hips"] + V3(x, 0, z) + o); n = (np.linalg.norm(LU) + np.linalg.norm(LF)) * k
    return (x, a[1] + math.sqrt(n * n - d[0] ** 2 - d[2] ** 2) - o[1] - J["hips"][1], z)

# ---------- standing ----------
@clip("idle", 5.0, fps=12)
def idle(t):
    """Example of a quiet clip: upright, the weight on the left leg, the right one a little forward and loose; breath, chest, arms and head follow one another."""
    br = S1(t, 2); sh = S1(t, 1); lag = S1(t, 1, -.08); lg2 = S1(t, 1, -.14); lb = S1(t, 2, -.07); fl, fr = dict(at=(-.075, 0, -.02), yaw=.13), dict(at=(-.02, 0, .15), yaw=.30)
    turn = (-.030, .04 + .02 * sh, .050 + .008 * sh); h = stand(.070 + .012 * sh, .012, turn, fl)
    return dict(hips=h, hipsR=turn, spine=(.020 - .008 * br, -.02 - .012 * sh, -.040 - .006 * sh), chest=(-.035 - .016 * br, -.015 - .015 * lag, -.028 - .010 * lag),
                neck=(.075, .02 * lg2, .012 + .006 * lag), head=(-.030 + .010 * lb, .03 + .06 * lg2, .008 - .012 * lg2), tail=(.02 * lb, 0, .03 * lag),
                armL=hang(-.02 + .02 * lg2, .085 - .006 * lb, .17 + .025 * lb, clav=(.014 * br, 0)), armR=hang(.03 - .02 * lg2, .070 - .006 * lb, .21 + .025 * lb, clav=(.014 * br, 0)), footL=fl, footR=fr)

# ---------- walking and running ----------
HEEL, BALL = V3(0, -.27, -.24), V3(0, -.245, .40)  # from the ankle joint
def gait(t, v, T, stance=.62, lift=.30, width=-.150, y=-.150, bob=.038, ahead=.44, bobph=.0, yaw=.13, roll=.050, sway=.050, lean=.035, sw=.42, flex=(.28, .18), ab=.085, twist=.13, strike=-.30, push=.74, headb=.6, toe=.11, bounce=0, cl=0, arms=None, knee=0):
    out = {}; travel = v * T
    def foot(ph):
        ph %= 1; z0 = travel * stance * ahead
        def planted(p):
            zf = z0 - travel * p; q = p / stance
            pit = strike * (1 - smooth(0, .20, q)) + push * smooth(.58, 1.0, q) ** 1.25
            if pit < 0: h = V3(0, 0, zf) + HEEL; a = h - rx(pit) @ HEEL
            else: h = V3(0, 0, zf) + BALL; a = h - rx(pit) @ BALL
            return a, pit, -pit * .92 if pit > 0 else 0
        if ph <= stance: return planted(ph)
        q = (ph - stance) / (1 - stance); e = 1e-3; a0, p0, _ = planted(stance); a1, p1, _ = planted(0); Ts = 1 - stance
        v0 = (planted(stance)[0] - planted(stance - e)[0]) / e * Ts; v1 = (planted(e)[0] - planted(0)[0]) / e * Ts
        h = lambda a, b, va, vb: (2 * q ** 3 - 3 * q * q + 1) * a + (q ** 3 - 2 * q * q + q) * va + (-2 * q ** 3 + 3 * q * q) * b + (q ** 3 - q * q) * vb
        p = h(a0, a1, v0, v1); p[1] += lift * math.sin(pi * min(1, q * 1.02)) ** 2 * (1 - .45 * q)
        pit = float(np.interp(q, [0, .25, .5, .75, .9, 1], [p0, p0 * 1.02, p0 * .45, strike * .45, strike * 1.05, p1])); return p, pit, -push * .9 * (1 - smooth(0, .3, q))
    for s, o in (("L", 0), ("R", .5)):
        a, pit, tb = foot(t + o); a = a + V3(width, 0, 0); out["foot" + s] = dict(at=a, pitch=pit, toe=tb, yaw=toe, pole=(.10, 0, 1))
    c, s = cos(tau * t), sin(tau * t); mid = cos(tau * 2 * (t - stance / 2 - bobph)) # mid = 1 when one leg passes under the body
    out["hips"] = (sway * sin(tau * (t - stance / 2 + .25)), y + bob * mid, 0); out["hipsR"] = (lean * .4, yaw * -c, roll * -sin(tau * (t + .02)))
    out["spine"] = (lean * .4 - .015 * mid, yaw * .75 * c, roll * .55 * sin(tau * (t + .0))); lg = cos(tau * (t - .035)); out["chest"] = (lean * .35 + .018 * cos(tau * 2 * (t - .08)), (yaw * .25 + twist) * lg, roll * .45 * sin(tau * (t - .03)))
    out["neck"] = (-lean * .2 + .04, -twist * headb * .6 * lg, 0); out["head"] = (-lean * .7 - .02 - .022 * cos(tau * 2 * (t - .16)) * (1 + bounce), -twist * headb * .8 * lg, -roll * .5 * sin(tau * (t - .05)) + bounce * .05 * s)
    out["tail"] = (.10 * cos(tau * 2 * (t - .22)) + .04, 0, .12 * sin(tau * (t - .10)))
    for s, sg in (("L", -1), ("R", 1)):
        a = sg * cos(tau * (t - .03)); el = sg * cos(tau * (t - .10)); wr = sg * cos(tau * (t - .16)) # shoulder, then elbow, then wrist
        out["arm" + s] = hang(sw * a * (1 if a < 0 else .82) + .02, ab + .02 * abs(a), flex[0] + flex[1] * el, .34, wrist=(.12 - .16 * wr, 0, 0), curl=(.40, .46, .3), clav=(cl + .02 * mid, .10 * a))
    if arms: out.update(arms(t))
    return out
WALK_V, WALK_T = 4.20, 1.12      # 1.79 steps a second; one cycle is two steps
@clip("walk", WALK_T, fps=30, v=WALK_V)
def walk(t):
    """Example of a moving clip: v is the speed in body units per second at which the feet stand still on the ground."""
    return gait(t, WALK_V, WALK_T)
