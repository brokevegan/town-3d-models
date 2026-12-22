"""Trees. broadleaf() grows a trunk, limbs and side branches and hangs drawn twigs on them; conifer() sets whorls of fir sprays.
All three detail levels come from the same skeleton: farther away there are fewer, larger twigs."""
import random
from registry import asset
from kit import *

def pathway(r, p, d, L, n, up=.25, wild=.35):
    """A branch: n + 1 points from p along d, bending towards the light and wandering a little."""
    P = [p]; d = norm(d)
    for i in range(n): d = norm(add(d, (r.uniform(-1, 1) * wild / n, up / n + r.uniform(-1, 1) * wild * .5 / n, r.uniform(-1, 1) * wild / n))); P.append(add(P[-1], mul(d, L / n)))
    return P
def along(P, t): i = min(len(P) - 2, int(t * (len(P) - 1))); f = t * (len(P) - 1) - i; return lerp(P[i], P[i + 1], f), norm(sub(P[i + 1], P[i]))

def broadleaf(k, seed, H, r0, first=.30, lean=.10, limbs=9, R=.62, top=.95, angle=(1.15, .35), pics=("beech0", "beech1"), size=.36, bark="#FFFFFF", barksurf="bark", tones=(.86, 1.12), density=1.0, squash=1.0, droop=0.0, roots=.55, crown=None, fruit=None):
    r = random.Random(seed); T_ = pathway(r, (0, -.03, 0), (r.uniform(-1, 1) * lean, 1, r.uniform(-1, 1) * lean), H * .80, 12, .3, .32); mid = (T_[7][0], H * (.62 if first < .3 else .66), T_[7][2]); crown = crown or (lambda t: math.sin(math.pi * min(1, max(0, (t - first * .7) / (1.02 - first * .7))) ** .80) ** .62)
    k.block(-r0 * 1.2, r0 * 1.2, -r0 * 1.2, r0 * 1.2); ph = r.uniform(0, 6); fl = lambda a, i: 1 + (roots * (.55 + .45 * math.cos(5 * a + ph) * (1 if i < 2 else .6))) * math.exp(-max(0, i - .4) * .95) if i < 5 else 1 + .05 * math.cos(3 * a + ph + i)
    with k.having(moss=1.2, dirt=.6): k.tube(T_, [r0 * (1 - .80 * (i / 12) ** .85) for i in range(13)], bark, 12, barksurf, flare=fl if k.lod < 2 else None, keep=True, wind=[.12 * (i / 12) ** 2 for i in range(13)])
    cards = []; a0 = r.uniform(0, 6)
    for i in range(limbs):
        f = i / max(1, limbs - 1); t = first + (top - first) * f ** .9; p, _ = along(T_, min(.985, t / .97)); a = a0 + i * 2.39996 + r.uniform(-.25, .25); inc = angle[0] + (angle[1] - angle[0]) * f; d = (math.sin(a) * math.sin(inc), math.cos(inc), math.cos(a) * math.sin(inc)); L = R * crown(p[1] / H) * r.uniform(.86, 1.12) * (1.0 if f < .9 else .8); br = r0 * (.46 - .28 * f)
        P = pathway(r, p, d, L, 6, .42 - droop, .75); k.tube(P, [br, br * .74, br * .56, br * .40, br * .28, br * .18, br * .08], bark, 7, barksurf, wind=[.1, .2, .3, .4, .5, .6, .7]); subs = 6 if L > .3 else 4
        for j in range(subs):
            u = .30 + .66 * j / max(1, subs - 1); q, dq = along(P, min(.99, u)); sd = 1 if (i + j) % 2 else -1; side = norm(cross(dq, (0, 1, 0))); dd = norm(add(mul(dq, .55), add(mul(side, sd * r.uniform(.6, 1.0)), (0, r.uniform(-.15, .55) - droop, 0)))); l = L * (.52 - .22 * u) * r.uniform(.8, 1.2) + .05; Q = pathway(r, q, dd, l, 3, .3 - droop, .6)
            if j % 2 == 0 or k.near: k.tube(Q, [br * .30, br * .22, br * .15, br * .06], bark, 5, barksurf, wind=[.4, .5, .65, .8])
            for m in range(3): z, dz = along(Q, .30 + .69 * m / 2); cards.append((z, norm(add(dz, (r.uniform(-.5, .5), r.uniform(-.3, .4) - droop * .8, r.uniform(-.5, .5)))), r.uniform(.85, 1.15)))
        z, dz = along(P, .98); cards += [(z, dz, 1.1), (lerp(P[3], P[4], .5), norm(add(dz, (r.uniform(-.8, .8), r.uniform(0, .8), r.uniform(-.8, .8)))), .95)]
    z, dz = along(T_, .97); cards += [(z, norm(add(dz, (r.uniform(-.5, .5), .4, r.uniform(-.5, .5)))), 1.1) for _ in range(5)]
    order = list(range(len(cards))); r.shuffle(order); keep = max(1, round(len(cards) * density * (1, .42, .12)[k.lod])); grow = (1, 1.42, 2.35)[k.lod]; far = max(math.dist(c[0], mid) for c in cards); low, high = min(c[0][1] for c in cards), max(c[0][1] for c in cards)
    for n in order[:keep]:
        p, d, s = cards[n]; e = math.dist(p, mid) / far; hh = (p[1] - low) / max(.01, high - low); ao = (.42 + .58 * e ** 1.2) * (.80 + .20 * hh); tone = tones[0] + (tones[1] - tones[0]) * rnd(n * 3.3 + seed) * (.75 + .25 * hh); ln = size * s * grow; back = mul(d, -ln * (.10 if k.lod < 2 else .45)); w = .25 + .75 * e
        k.spray(add(p, back), d, ln, pics[n % len(pics)], rnd(n * 7.7) * 6.28, (.10 + .22 * rnd(n * 5.1)), 1, mid, (min(1, ao * .74), min(1, ao * 1.10)), f"leaf*{round(tone, 2)}", (w * .45, w), soft=.55)
        if fruit and k.lod < 2 and n % fruit[2] == 0: q = add(p, (d[0] * .10, -.03, d[2] * .10)); k.ball(fruit[1], fruit[0], *q, seg=7, surf="painted", keep=True)

@asset("baum", 1, 1, "core", seed=11, colors=dict(leaf="#FFFFFF"), kind="tree")
def baum(k): broadleaf(k, 11, 2.25, .068, limbs=11, R=.76, pics=("linden", "beech0", "linden"), size=.34)
@asset("baum2", 1, 1, "core", seed=12, colors=dict(leaf="#FFFFFF"), kind="tree")
def baum2(k): broadleaf(k, 27, 2.05, .088, first=.26, lean=.22, limbs=11, R=.86, angle=(1.35, .45), pics=("oak",), size=.38, roots=.75)
@asset("baum3", 1, 1, "core", seed=13, colors=dict(leaf="#FFFFFF"), kind="tree")
def baum3(k):
    broadleaf(k, 5, 2.55, .046, first=.30, lean=.12, limbs=13, R=.46, angle=(.85, .25), pics=("birch",), size=.34, bark="#D8D3C8", barksurf="plaster", droop=.35, roots=.25)
@asset("baum4", 1, 1, "core", seed=14, colors=dict(leaf="#FFFFFF"), kind="tree")
def baum4(k): broadleaf(k, 44, 2.60, .072, first=.34, lean=.08, limbs=12, R=.72, angle=(1.10, .30), pics=("beech1", "beech0"), size=.35)

def conifer(k, seed, H, R, r0, y0=.16, tiers=21, pic="fir", bark="#FFFFFF", tones=(.80, 1.14), power=.80, droop=.25, ragged=.22):
    """A spruce: uneven whorls of branches that hang and lift again at the tip, each with side twigs; the crown gets thicker towards the ground."""
    k.block(-r0 * 1.2, r0 * 1.2, -r0 * 1.2, r0 * 1.2); r = random.Random(seed); T_ = [(r.uniform(-1, 1) * .014 * i / 8, -.03 + (H + .01) * i / 8, r.uniform(-1, 1) * .014 * i / 8) for i in range(9)]
    k.tube(T_, [r0 * (1 - .93 * i / 8) for i in range(9)], bark, 10, "bark", flare=lambda a, i: 1 + .5 * math.exp(-i * 2.2) * (1 + .5 * math.cos(5 * a)), keep=True, wind=[.1 * (i / 8) ** 2 for i in range(9)])
    cards = []; lop = [r.uniform(1 - ragged, 1 + ragged * .5) for _ in range(7)]   # some sides grew better than others
    for i in range(tiers):
        f = min(1, max(0, (i + r.uniform(-.3, .3)) / (tiers - 1))); y = y0 + (H - y0) * f ** .92 * .955; l0 = R * (1 - f) ** power + .05; n = max(3, round(7.5 * (1 - f * .6))); a0 = r.uniform(0, 6.3)
        for j in range(n):
            a = a0 + 6.2832 * (j + r.uniform(-.32, .32)) / n; l = l0 * r.uniform(1 - ragged, 1.10) * lop[int((a % 6.2832) / 6.2832 * 7) % 7]; up = -.10 - droop * (1 - f) * r.uniform(.6, 1.5) + .95 * f ** 2.4; d = norm((math.sin(a), up, math.cos(a))); p = (0, y + r.uniform(-.05, .05), 0)
            cards.append((p, d, l, f, 0, 1.0))
            if l > .16:
                side = norm(cross(d, (0, 1, 0)))
                for u, sg in ((.34, 1), (.42, -1), (.62, 1), (.68, -1))[:4 if l > .34 else 2]:
                    q = add(p, mul(d, l * u)); q = (q[0], q[1] - .10 * l * u * u, q[2]); e = norm(add(mul(d, .80), add(mul(side, sg * r.uniform(.45, .85)), (0, -r.uniform(.10, .55) * (1 - f * .8), 0)))); cards.append((q, e, l * (.62 - .25 * u) * r.uniform(.8, 1.2), f, 1, u))
    cards += [((0, H * .93, 0), norm((r.uniform(-.1, .1), 1, r.uniform(-.1, .1))), .17, 1, 0, 1)] * 1 + [((0, H * .90, 0), norm((math.sin(q), 1.5, math.cos(q))), .13, 1, 0, 1) for q in (0, 2.1, 4.2)]
    for n, (p, d, l, f, kind, u) in enumerate(cards):
        if k.lod == 1 and (kind and n % 3 or (not kind and n % 2 and f < .9)) or k.lod == 2 and (kind or (n * 7) % 3 and f < .9): continue
        tone = tones[0] + (tones[1] - tones[0]) * rnd(n * 3.1 + seed); sh = .50 + .50 * f; axis = (0, p[1] - l * .8, 0) if not kind else (0, p[1] - .25, 0); inner = (.26 if not kind else .26 + .5 * u) * sh + .08; g = (1, 1.16, 1.40)[k.lod]
        k.spray(p, d, l * g, pic, r.uniform(-.5, .5) if f < .97 else r.uniform(0, 3), -.10 - droop * .35 if f < .9 else 0, (.80 if not kind else .92) * (1, 1.2, 1.5)[k.lod], axis, (inner, min(1, sh + .24)), f"leaf*{round(tone, 2)}", (.12 + .3 * kind * u, .55 + .3 * f), soft=.35)
@asset("tanne", 1, 1, "core", seed=21, colors=dict(leaf="#FFFFFF"), kind="tree")
def tanne(k): conifer(k, 21, 2.70, .70, .060)
@asset("tanne2", 1, 1, "core", seed=22, colors=dict(leaf="#FFFFFF"), kind="tree")
def tanne2(k): conifer(k, 34, 3.10, .54, .056, y0=.34, tiers=22, power=.92, droop=.42, ragged=.32)
@asset("tanne3", 1, 1, "core", seed=23, colors=dict(leaf="#FFFFFF"), kind="tree")
def tanne3(k): broadleaf(k, 71, 2.75, .058, first=.52, lean=.16, limbs=10, R=.56, angle=(1.35, .5), pics=("pine",), size=.30, bark="#FFFFFF", density=1.15, roots=.4)

@asset("grasbueschel", 1, 1, "core", seed=9, kind="prop", ground=False)
def grasbueschel(k): [k.plant(("grass0", "grass1", "grass2")[i % 3], (k.R.random() - .5) * .12, 0, (k.R.random() - .5) * .12, .20, .15 + .04 * i, n=2) for i in range(2 if k.near else 1)]
