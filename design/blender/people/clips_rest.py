# Town people: standing. Six quiet stands (one for every character) and the small things people do now and then while they stand.
# HOW IT WORKS
#   rest_NAME        the stand: a posture that stays, with breath, a very small slow shift of weight and a little life in the head. Loops.
#   rest_look …      small movements, once, 2 to 4 seconds. They hold only the DIFFERENCE to standing still (add=1), so one clip fits all six
#                    postures; js/town/figure.js lays them on the stand, keeps the feet (and hands that rest on the hips, in a pocket or behind the
#                    back) where they are, mirrors them, and decides when. They begin and end with no difference at all, so nothing can jump.
#   rest_NAME2       the one movement that belongs to this character alone.
# LIMITS (a person of 1.75 m, ten seconds): the stand: hips and chest turn and tilt 1.5 degrees at most, the chest nods 2.5 (that is the breath: seen when one looks), the head turns 4, hips travel 2 cm,
#   hands 2.5 cm, soles 0.15 cm. The small movements: hips turn 1.5 and tilt 6 (the weight over), the chest nods 8.5 (a deep breath), the head turns 36, nothing
#   quicker than 65 degrees a second (head and trunk). (The stands before: chest up to 55 degrees, hands 81 cm.) Measured with design/idle/tools/measure.mjs and small.mjs.
# META for the app, stands: own = its own movement, pin = hands that stay where they are, free = arms that hang and may be used, over = to which side the
#   weight can go (1: from its left leg to its right one, as rest_shift is written, -1: the other way, 0: either way) and how far.
#   small movements: hands = nothing may be in the hands, arm = needs an arm that hangs (the left one, mirrored the right one), over = goes where the stand
#   says, side = may be mirrored, eye = [second, eyes to its left, eyes up, lids closed] …
# RUN  in design/blender/people like the other clips: python design/blender/any.py --online design/blender/people/build.py clips_rest   -> out/people-clips_rest.bin
#      or without Blender and without the online machines: design/idle/build.py (says how at its top)
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from clips_moves import *
import rig as _rig
_quat, _solve = _rig.quat, _rig.solve
class Diff(dict):
    """What a small movement gives instead of goals: the turns are worked out already."""
def _through(P): return P.done if isinstance(P, Diff) else _solve(P)
_rig.solve = _through      # build.py asks rig.solve for every moment
def even(R, k=8):
    """Turns in steps of 1/4096: nobody sees it, and the file packs smaller. (Never up to 32768: as a number of 16 bits that is -32768, and the turn would go the wrong way.)"""
    return np.clip(np.round(_quat(R) * 32767 / k) * k, -32760, 32760) / 32767
if "clips_rest" in sys.argv: _rig.quat = even

# ====================================================================== the six stands ======================================================================
def breath(u):
    """0 empty, 1 full: in a little quicker than out."""
    u %= 1; return .5 - .5 * cos(pi * u / .42) if u < .42 else .5 + .5 * cos(pi * (u - .42) / .58)
def quiet(t, x, z, turn, fl, fr, spine, chest, neck, head, sway=.026):
    """A posture that stays. t: 0..1 for three breaths and one slow shift of weight (it begins at one end of it: build.py keeps
    joints still that never get further than .17 degrees from the first moment, and so the feet stand firmer). -> goals (without arms) and the breath."""
    br, s, late, d, e = breath(3 * t), S1(t, 1, .25), S1(t, 1, .20), .65 * S1(t, 1, .13) + .35 * S1(t, 2, .41), .6 * S1(t, 1, .57) + .4 * S1(t, 3, .22)
    o = stand_on(dict(tail=(0, 0, .012 * late)), x + sway * s, z, (turn[0], turn[1], turn[2] + .28 * sway * s), fl, fr)
    o["spine"] = (spine[0] - .008 * br, spine[1], spine[2] - .16 * sway * s); o["chest"] = (chest[0] - .030 * br, chest[1], chest[2] - .12 * sway * late)
    o["neck"] = (neck[0] + .014 * br, neck[1] + .012 * d, neck[2]); o["head"] = (head[0] + .016 * br + .007 * e, head[1] + .026 * d, head[2] + .007 * e); return o, br
def still(o, br, sw, ab, flex, **k):
    """An arm that hangs: it stays upright while the chest breathes."""
    c = k.pop("clav", (0, 0)); return arm_goal(hung(sw - .038 * br, ab, flex, clav=(c[0] + .042 * br, c[1]), **k))

@clip("rest_calm", 12.6, fps=5, rest=1, own="rest_calm2", free="LR", over=1)
def rest_calm(t):
    """The weight on the left leg, the arms hang."""
    o, br = quiet(t, .070, .012, (-.030, .03, .042), foot(-.06, -.02, .15), foot(-.02, .13, .29), (.020, -.02, -.032), (-.032, .0, -.024), (.075, .0, .008), (-.030, .02, .020))
    o["armL"] = still(o, br, -.01, .160, .24, wrist=(-.06, 0, 0), curl=(.20, .24, .14)); o["armR"] = still(o, br, .03, .130, .25, wrist=(-.06, 0, 0), curl=(.22, .26, .15)); return o
@clip("rest_shy", 11.4, fps=5, rest=1, own="rest_shy2", free="", over=.7)
def rest_shy(t):
    """The toes turned in a little, the shoulders drawn up, one hand holds the other arm, the eyes on the ground."""
    o, br = quiet(t, .080, -.01, (.0, -.05, .050), foot(-.07, -.01, .0), foot(-.07, .07, -.08), (.065, .03, -.045), (.10, .05, -.018), (.14, .03, .0), (.12, .10, .08), sway=.021)
    o["armL"] = arm_goal(hung(.33, .15, .24, .08, curl=(.40, .45, .25), clav=(.12 + .028 * br, .16))); o["armR"] = arm_goal(arm((-.30, 3.98 + .012 * br, .70), (1, -.55, -.15), (-1, -.10, -.42), (-.25, .25, 1), curl=(.42, .40, .25), clav=(.09 + .028 * br, .20))); return o
@clip("rest_proud", 12.9, fps=5, rest=1, own="rest_proud2", pin="LR", free="", over=0)
def rest_proud(t):
    """Hands on the hips, feet apart, chest out, chin up."""
    o, br = quiet(t, .0, .02, (-.045, .0, .0), foot(.09, -.02, .34), foot(.09, .06, .40), (-.015, .0, .0), (-.085, .0, .0), (.06, .0, 0), (-.085, .02, .0))
    for s in "LR": o["arm" + s] = arm_goal(held(o, s, HIP, *ON_HIP, pole=(1, .0, -.45), curl=(.26, .34, .10), clav=(-.10 + .056 * br, -.14)))
    return o
@clip("rest_playful", 10.8, fps=5, rest=1, own="rest_playful2", pin="R", free="L", over=-1)
def rest_playful(t):
    """The weight on the right leg, the hip out and a hand on it, the other foot a step aside, the head on one side."""
    o, br = quiet(t, -.105, .02, (-.020, -.03, -.070), foot(.06, .17, .50), foot(-.06, -.03, .18), (.0, .03, .055), (-.055, .06, .050), (.05, .04, .02), (-.05, .06, .085), sway=.029)
    o["armR"] = arm_goal(held(o, "R", HIP, *ON_HIP, pole=(1, .0, -.45), curl=(.26, .34, .10), clav=(-.08 + .044 * br, -.12))); o["armL"] = still(o, br, -.02, .235, .34, wrist=(-.05, 0, 0), curl=(.26, .30, .18)); return o
@clip("rest_cool", 13.2, fps=5, rest=1, own="rest_cool2", pin="R", free="L", over=.8)
def rest_cool(t):
    """Leans back on one leg, the other foot in front, a hand in the pocket, the chin up."""
    o, br = quiet(t, .160, -.05, (-.075, -.10, .085), foot(-.05, -.06, .22), foot(.11, .32, .50), (-.070, .04, -.072), (.045, .06, -.043), (.09, .02, .01), (-.055, .04, .05), sway=.021)
    o["armR"] = arm_goal(held(o, "R", (.70, 3.44, .06), (-.42, -1, .22), (.90, -.35, .30), pole=(.75, .1, -1), curl=(.34, .40, .05), clav=(-.04 + .040 * br, -.04))); o["armL"] = arm_goal(hung(-.03 - .038 * br, .235, .30, .30, curl=(.28, .34, .2), clav=(.040 * br, -.06))); return o
@clip("rest_dreamy", 13.8, fps=5, rest=1, own="rest_dreamy2", pin="LR", free="", over=0)
def rest_dreamy(t):
    """Hands behind the back, the head on one side, the eyes a little above everything."""
    o, br = quiet(t, .025, .02, (-.03, .02, .020), foot(-.05, .0, .12), foot(-.05, .06, .17), (-.02, .0, -.010), (-.070, .0, -.008), (-.01, .02, .015), (-.10, .05, .085))
    o["armL"] = arm_goal(held(o, "L", (.29, 3.47, -.64), (-.95, -.30, .02), (.02, -.05, 1), pole=(1, .1, -.7), curl=(.34, .40, .2), clav=(-.08 + .050 * br, -.16))); o["armR"] = arm_goal(held(o, "R", (.31, 3.49, -.745), (-.95, -.24, .02), (.02, .0, 1), pole=(1, .1, -.7), curl=(.62, .66, .3), clav=(-.08 + .050 * br, -.16))); return o

# ====================================================================== small movements, once ======================================================================
TRUNK = ("hips", "spine", "chest", "neck", "head", "tail"); ARMS = ("clav", "arm", "fore", "hand", "thumb", "indx", "indt", "fing", "tip")
def once(name, dur, *ks, fps=10, soft=None, lag=None, **meta):
    """A small movement from key poses, written on the pose BASE (weight on the left leg, arms hanging) and kept as the difference to it."""
    a = act(name, dur, *ks, breath=0, fps=fps, soft=soft, lag=lag); del CLIPS[name]; first = []
    def fn(p):
        if not first: first.append(solve(a(0.0))[0])
        L, t, R0 = solve(a(p))[0], p * dur, first[0]; d = Diff(); D = {}
        for b in TRUNK + tuple(x + s for x in ARMS for s in "LR"): D[b] = L[b] @ R0[b].T
        for s in "LR": D["foot" + s] = rx(float(a.at("foot" + s, t)[4] - BASE["foot" + s][4]))
        h = a.at("hips", t) - np.array(BASE["hips"]); d.done = (D, V3(h[0], -h[1], h[2]), 0.0); return d
    fn.__module__ = __name__; clip(name, dur, loop=False, fps=fps, add=1, **meta)(fn)
def by(**d):
    """A key pose: how far every channel moves away from BASE."""
    return {c: tuple(np.array(BASE[c], float) + np.array(v, float)) for c, v in d.items()}
def shoulders(up=0.0, back=0.0, only="LR"):
    """Both shoulders up (+) and back (+), the arms go on hanging from them."""
    def one(sw, ab, flex):
        S = lambda c: J["clavL"] + rz(c[0]) @ ry(-c[1]) @ (SH - J["clavL"]); g = hung(sw, ab, flex, wrist=(-.10, 0, 0), clav=(up, -back)); at = SH + unit(g[:3]) * g[3] + S((up - .13, -back)) - S((-.13, 0)) - SH; g = g.copy(); g[:3], g[3] = unit(at), np.linalg.norm(at); return g
    r = dict(armL=one(.07, .165, .29), armR=one(.10, .165, .33)); return {k: v for k, v in r.items() if k[-1] in only}
once("rest_look", 3.6, (.85, by(neck=(.02, .13, .0), head=(.02, .29, .01), chest=(0, .040, 0), spine=(0, .015, 0))), (1.30, by(neck=(.025, .14, .0), head=(.035, .32, .01), chest=(0, .045, 0), spine=(0, .015, 0))), (2.05, by(neck=(.02, .13, .0), head=(.02, .27, .01), chest=(0, .040, 0), spine=(0, .015, 0))), (3.05, "base"),
     side=1, eye=[[0, 0, 0, 0], [.14, .9, 0, 0], [.75, .25, 0, 0], [1.2, .45, -.1, 0], [2.1, .2, 0, 0], [2.3, -.5, 0, 0], [3.0, 0, 0, 0]])      # a look to one side
once("rest_shift", 4.0, (1.05, by(hips=(-.130, 0, .0), hipsR=(0, -.02, -.085), spine=(0, .01, .064), chest=(0, .01, .048), head=(0, .0, -.040))), (2.45, by(hips=(-.138, 0, .0), hipsR=(0, -.02, -.089), spine=(0, .01, .066), chest=(0, .01, .050), head=(.01, .0, -.045))), (3.55, "base"), soft=dict(hipsR=None), over=1)      # the weight over to the other leg
once("rest_roll", 2.7, (.42, dict(shoulders(.085, -.075), **by(chest=(.018, 0, 0), head=(.015, 0, 0)))), (.86, dict(shoulders(.150, .030), **by(chest=(-.015, 0, 0)))), (1.28, dict(shoulders(.050, .150), **by(chest=(-.055, 0, 0), head=(-.02, 0, 0)))), (1.72, dict(shoulders(-.025, .085), **by(chest=(-.035, 0, 0)))), (2.25, "base"), hands=1)      # the shoulders rolled back once
once("rest_breath", 3.8, (1.35, dict(shoulders(.070, .050), **by(spine=(-.018, 0, 0), chest=(-.070, 0, 0), neck=(.015, 0, 0), head=(-.030, 0, 0)))), (1.70, dict(shoulders(.072, .052), **by(spine=(-.018, 0, 0), chest=(-.072, 0, 0), neck=(.015, 0, 0), head=(-.032, 0, 0)))), (2.85, dict(shoulders(-.022, .0), **by(spine=(.006, 0, 0), chest=(.018, 0, 0), head=(.030, 0, 0)))), (3.45, "base"))      # a deep breath
once("rest_nape", 3.3, (.90, by(neck=(.02, .0, .085), head=(.03, -.05, .150), chest=(0, 0, .010))), (1.75, by(neck=(.025, .0, .095), head=(.04, -.06, .170), chest=(0, 0, .010))), (2.70, "base"), side=1, eye=[[0, 0, 0, 0], [.5, 0, -.4, 0], [1.8, 0, -.4, 0], [2.4, 0, 0, 0]])      # the neck stretched to one side
_SL = lambda back, fing=(-.80, .10, .62), y=0.0: arm((.36, 4.12 + y, 1.00), (.75, -1, -.25), fing, back, curl=(.42, .46, .20), clav=(-.10, .06))
once("rest_sleeve", 3.7, (.85, dict(armL=_SL((.20, .90, .30)), **by(neck=(.05, .05, 0), head=(.20, .12, .0), chest=(.015, -.02, 0)))), (1.45, dict(armL=_SL((.45, .75, .45), y=.02), **by(neck=(.06, .06, 0), head=(.23, .13, -.02), chest=(.015, -.02, 0)))), (2.05, dict(armL=_SL((.10, .92, .15)), **by(neck=(.05, .05, 0), head=(.21, .12, .0), chest=(.015, -.02, 0)))), (3.10, "base"),
     hands=1, arm=1, eye=[[0, 0, 0, 0], [.2, .2, -.8, 0], [2.1, .2, -.8, 0], [2.5, 0, 0, 0]])      # a glance at the sleeve
# ---------- one for every character ----------
once("rest_calm2", 3.9, (1.15, dict(shoulders(-.015, .030), **by(spine=(-.010, 0, 0), chest=(-.045, 0, 0), neck=(-.035, 0, 0), head=(-.115, .04, 0)))), (2.40, by(neck=(-.040, 0, 0), head=(-.125, .05, .01), chest=(-.050, 0, 0))), (3.40, "base"), eye=[[0, 0, 0, 0], [.5, 0, .2, 0], [.9, 0, .2, 1], [2.6, 0, .2, 1], [2.85, 0, 0, 0]])      # the face to the sun, eyes closed
once("rest_shy2", 3.3, (.62, by(chest=(-.035, 0, 0), neck=(-.055, -.02, 0), head=(-.150, -.10, -.05))), (1.55, by(chest=(-.035, 0, 0), neck=(-.055, -.02, 0), head=(-.160, -.12, -.03))), (2.10, by(chest=(.010, 0, 0), neck=(.015, .01, 0), head=(.030, .06, .03))), (2.85, "base"), eye=[[0, 0, -.6, 0], [.25, -.2, .4, 0], [1.5, -.2, .3, 0], [1.75, .3, -.8, 0], [2.9, 0, -.5, 0]])      # a short look up, and down again
once("rest_proud2", 3.4, (.75, by(spine=(-.010, 0, 0), chest=(-.045, 0, 0), neck=(-.02, 0, 0), head=(-.060, 0, 0))), (1.30, by(chest=(-.045, 0, 0), neck=(.02, 0, 0), head=(.060, 0, 0))), (1.72, by(chest=(-.045, 0, 0), neck=(-.01, 0, 0), head=(-.030, 0, 0))), (2.15, by(chest=(-.040, 0, 0), neck=(.02, 0, 0), head=(.045, 0, 0))), (2.90, "base"))      # content with it all: chest out, a slow nod, another one
_UP = lambda p: dict(footL=foot(-.075, -.02, .13, pitch=p), footR=foot(-.02, .15, .30, pitch=p))
once("rest_playful2", 2.2, (.36, dict(_UP(.0), **by(hips=(0, .050, 0), chest=(.020, 0, 0), head=(.010, 0, 0)))), (.74, dict(_UP(.29), **by(hips=(0, .0, 0), chest=(-.035, 0, 0), head=(-.030, 0, -.05)))), (.90, dict(_UP(.29), **by(hips=(0, .0, 0), chest=(-.035, 0, 0), head=(-.030, 0, -.06)))), (1.30, dict(_UP(.0), **by(hips=(0, .036, 0), chest=(.010, 0, 0), head=(.015, 0, .02)))), (1.72, "base"), fps=12, soft=dict(hipsR=None))      # up on the toes and down again, once
once("rest_cool2", 3.2, (.45, by(neck=(-.01, 0, 0), head=(-.075, 0, .02))), (.92, by(neck=(.02, 0, 0), head=(.060, 0, .02), chest=(.012, 0, 0))), (1.24, by(neck=(.0, 0, 0), head=(-.020, 0, .02), chest=(.0, 0, 0))), (1.58, by(neck=(.02, 0, 0), head=(.055, 0, .02), chest=(.012, 0, 0))), (1.90, by(neck=(.0, 0, 0), head=(-.015, 0, .02), chest=(.0, 0, 0))), (2.60, "base"), fps=12)      # the head keeps the beat of a song for two bars
once("rest_dreamy2", 4.0, (1.15, by(spine=(-.030, 0, 0), chest=(-.050, .02, 0), neck=(-.015, .03, 0), head=(-.055, .12, -.05))), (2.50, by(spine=(-.032, 0, 0), chest=(-.054, .03, 0), neck=(-.015, .05, 0), head=(-.060, .17, -.03))), (3.50, "base"), eye=[[0, 0, .2, 0], [.3, .3, .9, 0], [2.6, .5, .9, 0], [3.2, 0, .1, 0]])      # a look up at the sky, after something that flies there
