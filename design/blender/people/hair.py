# Town people: hair. HOW TO ADD A HAIRSTYLE
#   Hair is made of cards: narrow, slightly arched strips that carry painted strands (sheets.py STRIPS) and lie over each
#   other in layers, on top of a thin opaque under-layer that hides the scalp.
#   1. @style("shoulder")
def shoulder(H, q):
    """Example of long hair: a side parting, combed to both sides and back from the crown, ending on the shoulders."""
    r = H.r; ln = hairline(); px = .15; H.meta["noears"] = 1; m = [1.0, .5, .5, .4][q]; k_ = [1, 1.7, 1.5, 1.6][q]; wd = lambda w: (lambda t: w * k_ * lerp(.85, 1, smooth(0, .25, t)) * lerp(1, .62, smooth(.62, 1, t)))
    H.cap(ln, lambda t, ph: lerp(.046, .034, smooth(.5, 1.5, ph)) - .010 * smooth(0, .5, math.sin(t) * ph) * smooth(1.6, .4, abs(wrap(t))))
    end = lambda t: lerp(-.44, -.36, smooth(2.9, 2.0, abs(t))) if abs(t) > 1.9 else lerp(-.30, -.24, smooth(1.5, 1.05, abs(t)))
    H.curtain(end, .046, front=table([(-.40, .98), (-.15, 1.01), (.12, 1.10), (.30, 1.10), (.46, .98), (.7, .90)]), close=.45)
    c = int(17 * m)
    for lift, tn, sh, w, fine in ((.004, .90, 0, .135, False), (.012, 1.0, .5, .115, True)):     # two layers from the parting; behind it everything starts at the crown and crosses the middle
        for sd in (1, -1):
            for i in range(c):
                k = min(1, max(0, (i + sh + r.uniform(-.15, .15)) / c)); root = H.parting(px * (1 - smooth(.45, .85, k)) + sd * .004, lerp(.262, -.17, k ** .9)); t1 = sd * lerp(1.00, 3.22, k ** .85)
                P = H.over(root, (t1, .50), lift, sway=sd * .10 * (1 - k)); a = abs(t1); H.card(H.drop(P, end(min(a, 3.1)) + r.uniform(-.07, .04), .050 + lift, close=.45, curl=.035), wd(w), tone=tn * r.uniform(.93, 1.05), fine=fine)
    H.edge(ln, lambda t: (.85 * (1 if math.sin(t) * .6 > px * .9 else -1), lerp(.25, -.75, smooth(.35, .95, abs(t))), -.1), a=.98, n=24)

@style("side")
def side(H, q):
    """Example of short hair: sides and back in long soft rows, the top combed over from a parting."""
    r = H.r; ln = hairline(burn=.48, back=.13); m = [1.0, .5, .5, .4][q]; k_ = [1, 1.6, 1.5, 1.6][q]; px = .165; w = lambda x: (lambda t: x * k_ * lerp(.85, 1, smooth(0, .3, t)) * lerp(1, .60, smooth(.6, 1, t)))
    H.cap(ln, lambda t, ph: lerp(.050, .020, smooth(.70, 1.45, ph)) + .012 * gauss(ph - .75, .35) * smooth(1.2, .3, abs(wrap(t))) - .014 * smooth(.05, .5, math.sin(t) * ph) * smooth(2.4, 1.4, abs(wrap(t))) * smooth(1.6, .9, ph), round_=.36)
    for y, c, l in ((.74, 18, .30), (.62, 20, .30), (.50, 18, .28), (.38, 15, .26), (.27, 12, .20)):
        for i in range(int(c * m)):
            t = pi + lerp(-2.02, 2.02, (i + r.uniform(.25, .75)) / int(c * m)); a = abs(wrap(t)); y_ = y + r.uniform(-.03, .03)
            if y_ < ln(t) + .06: continue
            H.card(H.lay((t, y_), (math.sin(t) * .1 + .16, -1, -.55 * smooth(2.4, 1.6, a)), l * r.uniform(.9, 1.1), (-.010, .006, -.004), 6, stop=lambda t: ln(t) + .015), w(.115), "short", r.uniform(.90, 1.02))
    c = int([14, 8, 7, 5][q])
    for lift, tn, sh in ((.004, .93, 0), (.012, 1.03, .5)):
        for i in range(c):
            k = min(1, max(0, (i + sh + r.uniform(-.15, .15)) / c)); z = lerp(.255, -.300, k); fr = 1 - smooth(0, .55, k)
            H.card(H.over(H.parting(px - .004, z), (-lerp(.96, 2.7, k), lerp(.68, .56, k) + r.uniform(-.03, .03)), lift, sway=.12 * fr, sink=.016), w(.130), "short", tn * r.uniform(.95, 1.04))
        for i in range(max(3, c - 5)): k = (i + sh + .3) / max(3, c - 5); H.card(H.over(H.parting(px + .006, lerp(.262, -.300, k)), (lerp(1.05, 2.6, k), .60 + r.uniform(-.03, .03)), lift * .7, sink=.016), w(.120), "short", tn * r.uniform(.94, 1.02))
    H.edge(ln, lambda t: (-.9 if math.sin(t) * .6 < px else .9, .28, .05) if abs(t) < .62 else (0, -.55, -.75), a=.95, n=24)
