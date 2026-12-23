"""What you see through the windows: small furnished rooms, built from simple shapes and rendered with Cycles (processor only).
  js/town/assets/town-w.webp   8 house windows, 256 x 512 each        town-w-d.webp   how deep the room is at each point
  js/town/assets/town-s.webp   8 shop windows, 512 x 256 each         town-s-d.webp   the same for the shops
  python design/blender/run.py design/blender/town/interiors.py [name ...]    names: win:0 ... win:7, shop:brot ...; without: all
Single pictures are kept in work/interiors/. The loader shifts the pictures by their depth, so a room moves behind its window when you
walk past. The rooms are lit by their own lamps, so they also serve as the glow at night. The opening is the middle 80 % of a picture."""
import sys, os, math, random, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from paint import load, save, down2, OUT, WORK
import layout
DIR = os.path.join(WORK, "interiors"); os.makedirs(DIR, exist_ok=True); D = bpy.data; R = random.Random(1); MATS = {}; OPEN = [1.5]; OVER, DIST, DEEP = 1.25, 2.6, 2.0    # as in assets3d.js
def lin(h): return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)) + (1,)
def mat(c, rough=.7, metal=0, thin=0, glow=0):
    key = (c, rough, metal, thin, glow)
    if key in MATS: return MATS[key]
    m = D.materials.new("m"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = lin(c); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if glow: b.inputs["Emission Color"].default_value = lin(c); b.inputs["Emission Strength"].default_value = glow
    if thin: t = nt.nodes.new("ShaderNodeBsdfTranslucent"); t.inputs[0].default_value = lin(c); x = nt.nodes.new("ShaderNodeMixShader"); x.inputs[0].default_value = thin; nt.links.new(b.outputs[0], x.inputs[1]); nt.links.new(t.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], nt.nodes["Material Output"].inputs[0])
    MATS[key] = m; return m
# places: x right, y up, z towards the viewer; the window opening is z = 0, W wide and H high, x from the middle, y from its lower edge
V = lambda x, y, z: (x, -z, y)
def obj(me, c, smooth=False, **o):
    me.materials.append(mat(c, **o)); ob = D.objects.new("o", me); bpy.context.collection.objects.link(ob)
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return ob
def mesh(vs, fs): me = D.meshes.new("m"); me.from_pydata([V(*v) for v in vs], [], fs); me.update(); return me
def box(x, y, z, w, h, d, c, bev=.006, ry=0, rz=0, **o):
    """x, z: middle, y: lower edge."""
    vs = [(sx * w / 2, sy * h, sz * d / 2) for sx in (-1, 1) for sy in (0, 1) for sz in (-1, 1)]; ob = obj(mesh(vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]), c, **o); ob.location = V(x, y, z); ob.rotation_euler = (0, rz, ry)
    if bev: b = ob.modifiers.new("b", "BEVEL"); b.width = min(bev, w * .3, h * .3, d * .3); b.segments = 2
    if w > .75 * OPEN[0] and h > .15: ob["shape"] = 1   # counters belong to the shape of the room
    return ob
def turn(x, y, z, prof, c, n=24, **o):
    """A turned shape; prof: (radius, height) from below."""
    vs = [(r * math.sin(a), h, r * math.cos(a)) for r, h in prof for a in (2 * math.pi * i / n for i in range(n))]; fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]; ob = obj(mesh(vs, fs), c, True, **o); ob.location = V(x, y, z); return ob
def ball(x, y, z, rx, ry, rz, c, turn_=0, lump=0, **o):
    n, m = 20, 12; vs = []
    for j in range(m + 1):
        for i in range(n): a, b = 2 * math.pi * i / n, math.pi * j / m; k = 1 + lump * math.sin(a * 3 + x * 40) * math.sin(b * 2 + x * 9); vs.append((rx * math.sin(b) * math.cos(a) * k, -ry * math.cos(b) * k, rz * math.sin(b) * math.sin(a) * k))
    ob = obj(mesh(vs, [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(m) for i in range(n)]), c, True, **o); ob.location = V(x, y, z); ob.rotation_euler = (0, 0, turn_); return ob
def card(y0, y1, z, x0=-9, x1=9):
    """For the depth only: an upright board at z that carries small things standing there (a row of loaves, pots on the sill), so that they stay whole when they move."""
    ob = obj(mesh([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)]), "#FFFFFF"); ob["card"] = 1; ob.hide_render = True; return ob
def cloth(x0, x1, y0, y1, z, c, folds=7, deep=.022, tie=None, thin=.45, wave=0):
    """A curtain with folds; tie: (height, share of the width there, side it is drawn to)."""
    n, m = folds * 10, 24; vs = []; ph = R.random() * 6
    for j in range(m + 1):
        t = j / m; y = y1 + (y0 - y1) * t; k, s = 1, 0
        if tie: q = math.exp(-((y - tie[0]) / ((y1 - y0) * .22)) ** 2); k = 1 - (1 - tie[1]) * q - (.12 * (1 - q) if y < tie[0] else 0); s = tie[2]
        for i in range(n + 1): u = i / n; xm = x0 + (x1 - x0) * ((u * k) if s < 0 else (1 - (1 - u) * k) if s > 0 else u); f = math.sin(u * folds * 6.283 + ph + .5 * math.sin(u * 9 + t * 2)) * deep * (.35 + .65 * min(1, t * 3)) * (1.4 - .4 * k); vs.append((xm, y + (wave * abs(math.sin(u * folds * 3.14)) if j == m else 0), z + f + .006 * math.sin(t * 7 + u * 20)))
    ob = obj(mesh(vs, [(j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1) for j in range(m) for i in range(n)]), c, True, thin=thin, rough=.9); ob["cloth"] = 1; return ob   # curtains are a layer of their own, close behind the glass
def lamp(x, y, z, power, size=.25, col="#FFE6C8", down=True):
    l = D.lights.new("l", "AREA" if down else "POINT"); l.energy = power; l.color = lin(col)[:3]
    if down: l.shape = "DISK"; l.size = size
    else: l.shadow_soft_size = size
    ob = D.objects.new("l", l); ob.location = V(x, y, z); bpy.context.collection.objects.link(ob); return ob
def pendant(x, y, z, r, c="#D9B36A", top=1.3): turn(x, y, z, [(r, 0), (r * .92, r * .35), (r * .45, r * .75), (.015, r * .85), (.015, r)], c, rough=.45); ball(x, y + r * .22, z, r * .32, r * .32, r * .32, "#FFE3B0", glow=9); box(x, y + r, z, .006, max(.01, top - y - r), .006, "#33302C", 0); lamp(x, y + r * .1, z, 2.2, r, down=False)
def room(W, H, wall="#CDB88F", floor="#7A5B40", deep=1.5, low=-.45, high=.30, wide=1.5, power=16, back=None, dado=None, sill=True):
    """Floor, three walls and a ceiling around the opening."""
    OPEN[0] = W; x = W * wide / 2; y0, y1 = low, H + high; z = -deep
    for vs, c in (([(-x, y0, .02), (x, y0, .02), (x, y0, z), (-x, y0, z)], floor), ([(-x, y0, z), (x, y0, z), (x, y1, z), (-x, y1, z)], back or wall), ([(-x, y0, .02), (-x, y0, z), (-x, y1, z), (-x, y1, .02)], wall), ([(x, y0, z), (x, y0, .02), (x, y1, .02), (x, y1, z)], wall), ([(-x, y1, z), (x, y1, z), (x, y1, .02), (-x, y1, .02)], "#D8D0BF")): obj(mesh(vs, [(0, 1, 2, 3)]), c, rough=.9)["shape"] = 1
    if dado: box(0, y0, z + .01, 2 * x, dado[0], .02, dado[1], .004)
    if sill: box(0, -.045, -.10, 2 * x, .04, .22, "#CFC6B2", .006)["shape"] = 1; box(0, y0, -.10, 2 * x, -.045 - y0, .19, wall, .004)["shape"] = 1   # and the wall below it, or you look under the sill from above
    lamp(0, y1 - .04, -deep * .55, power, W * .5)
def book(x, y, z, h, w, c, lean=0): box(x, y, z, w, h, .15 + R.random() * .03, c, .004, rz=lean, rough=.65)
BOOKS = ["#7A2E2A", "#2F4A5E", "#8A6A32", "#3F5A3E", "#5B3A55", "#B49A6A", "#A5502F", "#30363F", "#C7B58A", "#476B73"]
def books(x0, x1, y, z, h=.20, fill=.94):
    x = x0
    while x < x1 - .02:
        w = .018 + R.random() * .030
        if R.random() < fill: book(x + w / 2, y, z, h * (.72 + .28 * R.random()), w * .92, R.choice(BOOKS), .10 if R.random() < .05 else 0)
        x += w
def shelf(W, ys, z, d=.22, c="#6B4B32", sides=True, h=None):
    card(min(ys) - .03, h or max(ys) + .30, z + .02, -W / 2, W / 2)
    for y in ys: box(0, y - .022, z, W, .022, d, c, .004)
    if sides: [box(s * W / 2, min(ys) - .02, z, .03, (h or max(ys) + .30) - min(ys), d, c, .004) for s in (-1, 1)]
def potted(x, y, z, s=1, leaf="#4E6B34", pot="#9A5A40", n=26, bloom=None):
    turn(x, y, z, [(.045 * s, 0), (.060 * s, .09 * s), (.066 * s, .09 * s), (.066 * s, .105 * s), (.052 * s, .10 * s)], pot)
    for i in range(n):
        a, e, l = R.random() * 6.28, .35 + R.random() * 1.0, (.09 + .08 * R.random()) * s; p = (x + math.cos(a) * math.cos(e) * l, y + .10 * s + math.sin(e) * l * 1.35, z + math.sin(a) * math.cos(e) * l); q = math.cos(a), math.sin(a); w = .020 * s; m = (x + (p[0] - x) * .5, (p[1] + y + .10 * s) / 2 + .015, z + (p[2] - z) * .5); obj(mesh([(x, y + .10 * s, z), (m[0] - q[1] * w, m[1], m[2] + q[0] * w), p, (m[0] + q[1] * w, m[1], m[2] - q[0] * w)], [(0, 1, 2, 3)]), leaf, thin=.35, rough=.5)
        if bloom and i % 3 == 0: ball(*p, .022 * s, .018 * s, .022 * s, bloom, lump=.2)
def jar(x, y, z, r, h, c, lid="#8A7A5A"): turn(x, y, z, [(r * .9, 0), (r, .01), (r, h * .8), (r * .7, h * .92), (r * .7, h)], c, rough=.2); turn(x, y + h, z, [(r * .75, 0), (r * .75, .02), (0, .022)], lid)
def bread(x, y, z, l, r, c, a=0, cuts=3):
    ball(x, y + r * .8, z, l / 2, r, r * 1.05, c, a, .03, rough=.75)
    for i in range(cuts): u = (i - (cuts - 1) / 2) * l / (cuts + 1); ball(x + u * math.cos(a), y + r * 1.66, z - u * math.sin(a), .012, r * .13, r * .62, "#E3C48E", a + .5, rough=.9)
def words(t, x, y, z, size, c, align="CENTER"):
    cu = D.curves.new("t", "FONT"); cu.body = t; cu.size = size; cu.align_x = align; cu.materials.append(mat(c, .9)); ob = D.objects.new("t", cu); ob.location = V(x, y, z); ob.rotation_euler = (math.pi / 2, 0, 0); bpy.context.collection.objects.link(ob)
def frame(x, y, z, w, h, c="#6B4B32", pic="#7E93A0"):
    box(x, y, z, w, h, .02, c, .004); box(x, y + .02, z + .008, w - .04, h - .04, .012, "#E8E0CE", 0); box(x, y + .05, z + .010, w - .10, h - .10, .012, pic, 0)

# ----- house windows: the opening is 0.68 x 1.0 -----
W, H = .68, 1.0
def drapes(c, thin=.45, k=.30, y=.42): cloth(-W * .66, -W * .02, -.05, H + .16, -.07, c, 7, .020, (y, k, -1), thin); cloth(W * .02, W * .66, -.05, H + .16, -.07, c, 7, .020, (y, k, 1), thin)
def halfnet(c="#F1ECDF", h=.46, z=-.05): cloth(-W * .66, W * .66, -.03, h, z, c, 15, .012, None, .6, .012); box(0, h, z, W * 1.34, .010, .010, "#A88B4A", 0, metal=1, rough=.3)["cloth"] = 1
def win_0(): card(-.01, .34, -.12, -.14, .18); room(W, H, "#C9B083"); drapes("#E9E1CF"); pendant(.02, .66, -.75, .15); frame(-.20, .42, -1.46, .26, .30); frame(.22, .36, -1.46, .20, .38, pic="#9A8A5E"); potted(.02, 0, -.12, .9)
def win_1(): card(-.01, .40, -.20); room(W, H, "#B9C0A6", power=13); halfnet(h=.36, z=-.04); potted(-.17, .0, -.20, 1.25, bloom="#B23A3F"); potted(.16, 0, -.20, 1.2, "#5B7A3F", bloom="#D9C9D2"); shelf(1.0, [.62, .88], -1.38, .18, h=1.1); [jar(-.36 + i * .12, .62, -1.36, .042, .13 + .04 * (i % 3), ("#A56A3A", "#8F9A6A", "#C9B48A", "#7A4A3A")[i % 4]) for i in range(7)]; pendant(.05, .72, -.8, .12, "#7F9A8E")
def win_2(): card(-.01, .44, -.50, .02, .30); room(W, H, "#8D7A66", power=17); shelf(1.0, [-.10, .18, .46, .74], -1.36, .22, h=1.2); [books(-.47, .47, y, -1.34, .23) for y in (-.10, .18, .46, .74)]; drapes("#52687C", .25, .24); turn(.16, 0, -.55, [(.05, 0), (.012, .02), (.012, .28)], "#8A6B3A", metal=1, rough=.35); turn(.16, .26, -.55, [(.13, 0), (.075, .15)], "#F0DDB4", thin=.6, glow=1.3); lamp(.16, .32, -.55, 1.5, .04, down=False)
def win_3(): card(-.01, .34, -.13); room(W, H, "#D6CBB0", power=18, dado=(.75, "#9FB0A8")); shelf(.9, [.50, .78], -1.40, .16, "#8A6844", h=1.0); [jar(-.34 + i * .115, .50, -1.38, .04, .10 + .05 * (i % 2), ("#B8512F", "#D8C49A", "#5B7A4A")[i % 3]) for i in range(7)]; [turn(-.30 + i * .15, .78, -1.38, [(.03, 0), (.055, .03), (.06, .06)], ("#D9D2C2", "#6F8FA5")[i % 2], rough=.25) for i in range(5)]; cloth(-W * .66, W * .66, H - .26, H + .16, -.05, "#B9584A", 10, .016, None, .3, .02); potted(-.18, 0, -.13, .85, "#5E7C3C"); potted(.02, 0, -.13, .7, "#6F8C4A"); jar(.19, 0, -.13, .045, .15, "#7FA0B4"); pendant(0, .78, -.8, .11, "#B8B2A2")
def win_4(): room(W, H, "#BFA98A"); cloth(-W * .66, -.02, -.05, H + .16, -.07, "#DCCFB2", 9, .022, None, .55); cloth(.05, W * .66, -.05, H + .16, -.08, "#DCCFB2", 9, .022, None, .55); pendant(.0, .60, -.7, .14, "#C9A05A")
def win_5(): room(W, H, "#8F8672", power=5, deep=1.9); cloth(-W * .66, W * .66, .0, H + .16, -.03, "#E4DDCC", 17, .009, None, .8); frame(-.1, .4, -1.86, .3, .36)
def win_6(): card(-.01, .36, -.18); room(W, H, "#A9B4B8", power=15); box(0, .58, -.05, W * 1.34, .58, .006, "#E3D7B8", 0, thin=.6); box(0, .565, -.05, W * 1.34, .022, .016, "#B8A67E", .004); turn(-.14, 0, -.2, [(.055, 0), (.016, .02), (.016, .20)], "#5A4A3A"); turn(-.14, .19, -.2, [(.115, 0), (.07, .14)], "#F2E2BE", thin=.6, glow=1.2); lamp(-.14, .25, -.2, 1.0, .04, down=False); books(.04, .27, 0, -.17, .19); frame(.12, .30, -1.46, .4, .28)
def win_7():
    card(-.01, .42, -.12)
    room(W, H, "#C8A98C"); drapes("#C9D0C2", .5, .22, .5); pendant(.0, .74, -.85, .13)
    c = "#5B4636"; ball(.11, .13, -.13, .085, .135, .075, c); ball(.09, .315, -.10, .062, .056, .056, c); [turn(.09 + s * .036, .345, -.10, [(.020, 0), (0, .046)], c, 8) for s in (-1, 1)]; ball(.20, .025, -.10, .085, .017, .017, c, .3); ball(.10, .10, -.07, .045, .085, .035, "#D9CDBB")
    [ball(.09 + s * .022, .322, -.050, .0085, .010, .005, "#C9B23A", rough=.1) for s in (-1, 1)]; jar(-.17, 0, -.14, .042, .13, "#6F8CA0"); [ball(-.17 + math.cos(i * 2.4) * .06, .22 + .03 * (i % 3), -.14 + math.sin(i * 2.4) * .05, .034, .030, .034, ("#C96A78", "#E0B04A", "#E9E2D6")[i % 3], lump=.25) for i in range(9)]

# ----- shop windows: the opening is 1.5 x 1.0 -----
SW = 1.5
def tray(x, y, z, w, d, c="#8A6844"): box(x, y, z, w, .018, d, c, .004); box(x, y, z + d / 2, w, .035, .012, c, .003)
def shop_brot():
    card(-.01, .11, -.16); card(-.01, .25, -.41)
    room(SW, H, "#C2A06E", power=26, deep=1.3, low=-.2, sill=False); C = ("#9A5F2C", "#B27A3E", "#83502A", "#C08F52")
    shelf(2.1, [.33, .66, .95], -1.12, .26, "#7A5636", h=1.3); box(0, -.2, -.34, 2.1, .20, .46, "#7A5636")
    for y in (.33, .66): [bread(-.89 + i * .178, y, -1.08, .165, .056, C[(i * 7 + int(y * 9)) % 4], R.uniform(-.2, .2)) for i in range(11)]
    for i in range(14): box(-.62 + i * .045, .95, -1.06, .040, .30, .040, C[i % 3], .016, rz=.12)
    for i in range(8): bread(.20 + i * .085, .95, -1.08, .08, .05, C[i % 4], 0, 0)
    for lv, (y, z) in enumerate(((.02, -.22), (.12, -.46))):
        for q in (-.705, -.235, .235, .705):
            tray(q, y, z, .44, .20); round_ = (round(q * 2) + lv) % 2
            for i in range(5):
                for j in range(2): x_, z_ = q - .165 + i * .082, z - .045 + j * .085; (ball(x_, y + .045, z_, .037, .030, .036, ("#B9823F", "#C99650", "#A36B30")[(i + j + lv) % 3], 0, .05, rough=.6) if round_ else bread(x_, y + .015, z_, .078, .030, C[(i + j) % 4], 1.2, 1))
    pendant(-.42, .80, -.62, .11, "#4B5A50"); pendant(.42, .80, -.62, .11, "#4B5A50")
def shop_cafe():
    card(.36, .72, -.98)
    room(SW, H, "#7E8F84", power=20, deep=1.7, low=-.35, dado=(.55, "#5E4634"), sill=False); box(.25, -.35, -1.0, 1.3, .72, .34, "#6A4A33"); box(.25, .37, -1.0, 1.36, .035, .40, "#C9BBA0", rough=.3)
    box(.52, .405, -1.02, .36, .26, .24, "#B9BCBE", .02, metal=1, rough=.28); box(.52, .665, -1.02, .40, .03, .27, "#8A2F2A", .01); [turn(.44 + .16 * i, .43, -.87, [(.02, 0), (.03, .05)], "#EDE6D8", rough=.2) for i in range(2)]
    for x, c in ((-.10, "#6B3F2A"), (.18, "#D9B98A")): turn(x, .405, -.95, [(.03, 0), (.02, .05), (.10, .06)], "#D9D4C8", rough=.25); turn(x, .465, -.95, [(.085, 0), (.085, .06), (0, .062)], c); [ball(x + .06 * math.cos(i), .53, -.95 + .06 * math.sin(i), .012, .012, .012, "#A3262F") for i in range(0, 6)]
    shelf(1.0, [.68, .92], -1.62, .16, "#5E4634", h=1.1); [turn(-.42 + i * .09, y, -1.6, [(.025, 0), (.035, .06)], ("#E9E2D2", "#A9C0B8", "#C98A5A")[i % 3], rough=.25) for y in (.68, .92) for i in range(10)]
    for x in (-.45, .05, .50): pendant(x, .70, -.72, .10, "#A9743A")
    turn(-.45, -.35, -.35, [(.14, 0), (.02, .02), (.02, .50), (.21, .51), (.21, .53), (0, .531)], "#5A4030", rough=.4); turn(-.47, .18, -.33, [(.03, 0), (.04, .055)], "#EDE6D8", rough=.2); potted(-.36, .18, -.38, .6, bloom="#D8A33A")
def shop_eis():
    card(.08, .29, -.42)
    room(SW, H, "#C9D6D2", power=26, deep=1.4, low=-.2, back="#D9A9A4", sill=False); box(0, -.2, -.42, 2.0, .32, .50, "#D8D2C4", .02); I = ("#E3C9A0", "#D98A92", "#6A4632", "#B9CF9A", "#EFE8D4", "#C2577A", "#E0B24A", "#9A7FB0", "#A9713E", "#8FBFC4")
    for i in range(12): x_, z_ = -.75 + (i % 6) * .30, -.30 - .23 * (i // 6); box(x_, .10, z_, .27, .035, .20, "#B9BCBE", .008, metal=1, rough=.3); ball(x_, .125, z_, .115, .070, .082, I[i % 10], 0, .10, rough=.45); ball(x_ + .03, .165, z_ + .01, .060, .050, .050, I[i % 10], 0, .16, rough=.45)
    shelf(1.3, [.62, .88], -1.28, .16, "#EDE6D6", h=1.1); [turn(-.55 + i * .12, .62, -1.26, [(.018, 0), (.045, .10), (.05, .14)], ("#D8E4E6", "#E6C9C4")[i % 2], rough=.12) for i in range(10)]
    for s in (-.5, .1, .55): [turn(s, .88 + j * .035, -1.26, [(.008, 0), (.045, .13)], "#C99650") for j in range(3)]
    pendant(-.4, .78, -.6, .10, "#D98A92"); pendant(.4, .78, -.6, .10, "#8FBFC4")
def shop_buch():
    card(.0, .29, -.38)
    room(SW, H, "#9A8468", power=22, deep=1.4, low=-.25, sill=False); shelf(2.1, [-.05, .22, .49, .76], -1.22, .24, "#5E4330", h=1.3); [books(-1.02, 1.02, y, -1.20, .22) for y in (-.05, .22, .49, .76)]
    box(0, -.25, -.40, 1.9, .28, .40, "#7A5A3E")
    for i in range(8): x_ = -.77 + i * .22; c = BOOKS[(i * 3) % 10]; box(x_, .05, -.36, .15, .20, .022, c, .003, ry=R.uniform(-.15, .15)); box(x_, .11, -.347, .10, .05, .004, "#E6DCC2", 0)
    for i in range(3): [box(-.38 + i * .4, .03 + j * .028, -.50, .17, .026, .13, BOOKS[(i * 4 + j) % 10], .003, ry=R.uniform(-.2, .2)) for j in range(5)]
    pendant(-.38, .78, -.75, .11, "#3F5A4E"); pendant(.38, .78, -.75, .11, "#3F5A4E")
def shop_friseur():
    room(SW, H, "#B9C4C0", power=26, deep=1.4, low=-.45, sill=False)
    for x in (-.42, .30): box(x, .18, -1.37, .46, .66, .02, "#8A6B4A"); box(x, .20, -1.36, .41, .61, .02, "#9FB4BC", 0, metal=1, rough=.12); box(x, .10, -1.28, .52, .03, .20, "#D8CDB8"); [jar(x - .18 + i * .075, .13, -1.28, .020, .09 + .03 * (i % 2), ("#B8512F", "#D8C49A", "#476B73", "#C9708E")[i % 4]) for i in range(5)]; box(x, .86, -1.33, .30, .035, .05, "#FFE9C8", glow=6)
    for x in (-.42, .30): turn(x, -.45, -.82, [(.16, 0), (.03, .03), (.03, .28)], "#B9BCBE", metal=1, rough=.25); box(x, -.18, -.82, .32, .08, .32, "#7A2E2A", .03); box(x, -.10, -.67, .32, .36, .07, "#7A2E2A", .03)
    potted(.62, .0, -.25, 1.5); box(.62, -.45, -.25, .22, .45, .22, "#8A6B4A"); cloth(-1.0, -.60, -.15, H + .16, -.08, "#E4DDCC", 6, .02)
def shop_imbiss():
    card(.12, .33, -.38)
    room(SW, H, "#C9A878", power=24, deep=1.3, low=-.2, back="#8A9A8E", sill=False); box(0, -.2, -.42, 2.1, .30, .36, "#6A4A33"); box(0, .10, -.42, 2.14, .03, .42, "#C9BBA0", rough=.3)
    for i in range(6): x_ = -.72 + i * .20; ball(x_, .175, -.36, .085, .030, .042, "#C08F52"); box(x_, .165, -.36, .15, .010, .10, "#7FA04A", .003); box(x_, .175, -.36, .14, .012, .085, "#C2584A" if i % 2 else "#E0B85A", .003); ball(x_, .20, -.36, .083, .034, .042, "#B27A3E")
    for i, c in enumerate(("#A8261E", "#D8A62A", "#E9E2D2")): turn(.50 + i * .085, .13, -.36, [(.030, 0), (.030, .11), (.010, .15), (.005, .19)], c, rough=.3)
    box(-.05, .46, -1.27, 1.2, .42, .02, "#2F3A34"); box(-.05, .44, -1.265, 1.26, .02, .03, "#7A5636"); [words(t, -.58 + (i % 2) * .62, .76 - (i // 2) * .11, -1.255, .085, "#E6E2D6", "LEFT") for i, t in enumerate(("Käsebrot 3 €", "Suppe 4 €", "Salat 4 €", "Saft 2 €", "Tee 2 €", "Wasser 1 €"))]
    pendant(-.66, .84, -.7, .09, "#A8472E"); pendant(.66, .84, -.7, .09, "#A8472E")
def shop_klasse():
    card(-.01, .31, -.13)
    room(SW, H, "#D3C7A6", "#8A6844", 1.95, -.55, .35, power=34); box(-.05, .20, -1.92, 1.15, .56, .02, "#2F4A40"); [box(-.05, y, -1.91, 1.21, .03, .04, "#8A6844", .004) for y in (.17, .76)]
    words("Guten Morgen!", -.05, .56, -1.905, .13, "#EDEBE2"); words("A  B  C  D  E", -.05, .38, -1.905, .10, "#E6D9A6"); words("1 + 2 = 3", -.05, .25, -1.905, .08, "#E3C2C0"); box(.78, .22, -1.91, .32, .44, .01, "#B9C9B0"); ball(.76, .46, -1.90, .08, .10, .004, "#C9A86A", 0, .3); ball(.83, .36, -1.90, .06, .07, .004, "#8FA86A", 0, .3)
    for z in (-1.45, -1.0, -.55):
        for x in (-.50, .05, .60): box(x, -.18, z, .42, .025, .24, "#B08A56"); [box(x + s * .18, -.55, z, .022, .37, .022, "#4A4E52", 0) for s in (-1, 1)]; box(x, -.32, z + .22, .24, .02, .20, "#A67C4A"); box(x, -.30, z + .31, .24, .25, .018, "#A67C4A"); box(x + .08, -.155, z, .10, .012, .13, R.choice(BOOKS), .002, ry=.2)
    potted(-.60, 0, -.12, 1.1); potted(.62, 0, -.12, .9, "#6F8C4A"); ball(.42, .10, -.14, .07, .07, .07, "#5E86A0", rough=.3); turn(.42, 0, -.14, [(.05, 0), (.012, .015), (.012, .04)], "#8A6B3A"); books(-.38, .05, 0, -.12, .17)
    for x in (-.4, .4): pendant(x, .98, -1.1, .13, "#E3DCCB", 1.35)
def shop_bahn():
    room(SW, H, "#B8AB8C", "#6A5D50", 1.7, -.45, power=24, dado=(.70, "#5E6F66"), sill=False); box(-.32, -.02, -1.66, .72, .62, .05, "#6A4A33"); box(-.32, .06, -1.63, .60, .46, .03, "#E9D9A8", glow=1.2); box(-.32, .0, -1.58, .80, .035, .16, "#8A6844")
    box(.42, .12, -1.67, .52, .62, .02, "#E9E2CE"); box(.42, .66, -1.655, .52, .09, .01, "#2F4A6E", 0); words("Abfahrt", .42, .682, -1.645, .07, "#F2EEDF"); [box(.42 + (j - 1) * .15, .17 + i * .055, -1.655, .11, .014, .004, "#4A4A48", 0) for i in range(8) for j in range(3)]
    ob = turn(0, 0, 0, [(.13, 0), (.13, .03), (.115, .035), (0, .033)], "#EFE9DA"); ob.location = V(.05, .86, -1.66); ob.rotation_euler = (math.pi / 2, 0, 0); box(.05, .86, -1.62, .010, .09, .004, "#222222", 0); box(.05, .85, -1.62, .010, .07, .004, "#222222", 0, rz=2.0)
    box(0, -.24, -1.0, 1.1, .035, .26, "#8A6844"); box(0, -.10, -1.12, 1.1, .20, .025, "#8A6844"); [box(s * .45, -.45, -1.0, .04, .22, .22, "#3A3F42") for s in (-1, 1)]
    box(.35, -.205, -1.0, .24, .19, .11, "#7A4A2E", .02); box(.35, -.02, -1.0, .08, .02, .02, "#3A2A20"); pendant(0, .84, -.8, .13, "#4B5A50")

def depth_material():
    m = D.materials.new("depth"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); c = nt.nodes.new("ShaderNodeCameraData"); s = nt.nodes.new("ShaderNodeMath"); s.operation = "SUBTRACT"; s.inputs[1].default_value = DIST; d = nt.nodes.new("ShaderNodeMath"); d.operation = "DIVIDE"; d.inputs[1].default_value = DEEP; d.use_clamp = True
    e = nt.nodes.new("ShaderNodeEmission"); o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(c.outputs["View Z Depth"], s.inputs[0]); nt.links.new(s.outputs[0], d.inputs[0]); nt.links.new(d.outputs[0], e.inputs["Strength"]); nt.links.new(e.outputs[0], o.inputs[0]); return m
def render(name):
    global R; t = time.time(); R = random.Random(sum(map(ord, name)))
    for c in (D.objects, D.meshes, D.lights, D.curves, D.cameras): [c.remove(o) for o in list(c)]
    globals()[name.replace(":", "_")](); w = SW if name.startswith("shop") else W; _, _, pw, ph = layout.W[name]; sc = bpy.context.scene; vl = bpy.context.view_layer; f = os.path.join(DIR, name.replace(":", "_"))
    day = D.lights.new("d", "AREA"); day.shape = "RECTANGLE"; day.size, day.size_y = w, H; day.energy = 11 * w; day.color = (.80, .90, 1); ob = D.objects.new("d", day); ob.location = V(0, H / 2, .05); ob.rotation_euler = (math.pi / 2, 0, 0); bpy.context.collection.objects.link(ob); ob.visible_camera = False
    cam = D.cameras.new("c"); cam.sensor_fit = "HORIZONTAL"; cam.sensor_width = 36; cam.lens = 36 * DIST / (w * OVER); co = D.objects.new("c", cam); co.location = V(0, H * .5, DIST); co.rotation_euler = (math.pi / 2, 0, 0); bpy.context.collection.objects.link(co); sc.camera = co
    r = sc.render; r.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.max_bounces = 5; r.resolution_x, r.resolution_y, r.resolution_percentage = pw, ph, 100; k = (w / H) / (pw / ph); r.pixel_aspect_x, r.pixel_aspect_y = (k, 1) if k >= 1 else (1, 1 / k)
    sc.view_settings.view_transform = "Standard"; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.image_settings.color_depth = "16"
    vl.material_override = None; sc.view_settings.exposure = -1.6; sc.cycles.samples = 96; sc.cycles.use_denoising = True; r.filepath = f + ".png"
    hang = [o for o in D.objects if o.get("cloth")]
    for o in hang: o.hide_render = True
    bpy.ops.render.render(write_still=True)
    if hang:   # the curtains alone, on nothing
        rest = [o for o in D.objects if o.type in ("MESH", "FONT", "CURVE") and not o.get("cloth")]
        for o in rest: o.hide_render = True
        for o in hang: o.hide_render = False
        r.film_transparent = True; r.image_settings.color_mode = "RGBA"; r.filepath = f + "-c.png"; bpy.ops.render.render(write_still=True); r.film_transparent = False; r.image_settings.color_mode = "RGB"
    for o in D.objects:
        if o.type in ("MESH", "FONT", "CURVE"): o.hide_render = not (o.get("shape") or o.get("card"))
    vl.material_override = depth_material(); sc.view_settings.exposure = 0; sc.cycles.samples = 8; sc.cycles.use_denoising = False; r.filepath = f + "-d.png"; bpy.ops.render.render(write_still=True); vl.material_override = None
    p, d = load(f + ".png")[..., :3], load(f + "-d.png")[..., 0] * DEEP; print(f"  {name}: mean brightness {p.mean():.2f}, depth {d.min():.2f} to {d.max():.2f}, {time.time() - t:.0f} s", flush=True)
def slide(a, n, f):
    """Largest or smallest value within n points, both ways."""
    for ax in (0, 1): q = np.pad(a, [(n, n) if i == ax else (0, 0) for i in (0, 1)], mode="edge"); a = f(np.lib.stride_tricks.sliding_window_view(q, 2 * n + 1, ax), -1)
    return a
def shell(d):
    """The depth of the room itself: small things (lamps, cups) count as painted on what is behind them, rows of things stand on cards.
    With their own depth their edges would tear and flicker when you look in at an angle. Edges stay sharp: the app needs to find them."""
    return d
def main():
    bpy.context.scene.world = None; a = [q.replace("_", ":") for q in sys.argv[sys.argv.index("--") + 1:]] if "--" in sys.argv else []
    for n in layout.W:
        if n in a or not a: render(n)    # "pack": only puts the finished pictures together again
    for q in a:
        if q != "pack" and q not in layout.W: sys.exit(f"there is no room {q}; rooms: {', '.join(layout.W)}")
    for f, pre in (("town-w", "win"), ("town-s", "shop")):
        gone = [n for n in layout.W if n.startswith(pre) and not os.path.exists(os.path.join(DIR, n.replace(":", "_")) + "-d.png")]
        if gone: print(f"{f} stays as it is, because these rooms are not rendered here: {', '.join(gone)} (without names all rooms are rendered)"); continue
        img = np.zeros((1024, 1024, 3), np.float32) + .1; dep = np.zeros((1024, 1024, 3), np.float32) + .5; cur = np.zeros((1024, 1024, 3), np.float32)
        for n, (x, y, w, h) in layout.W.items():
            q = os.path.join(DIR, n.replace(":", "_"))
            if not n.startswith(pre) or not os.path.exists(q + "-d.png"): continue
            p = np.clip(load(q + ".png")[..., :3], 0, None) ** .64; p = p * .40 / max(.02, p.mean());   # 16-bit pictures load as linear light; a little more contrast than exact, because glass takes some away
            img[y:y + h, x:x + w] = p / (1 + p ** 4) ** .25; d = load(q + "-d.png")[..., 0]; dep[y:y + h, x:x + w] = shell(d)[..., None]
            if os.path.exists(q + "-c.png"): c = load(q + "-c.png"); on = np.clip(c[..., 3:4], 0, 1); p = np.clip(c[..., :3], 0, None) ** .64; p = p * .52 / max(.02, (p * on).sum() / max(1, on.sum() * 3)); cur[y:y + h, x:x + w] = p / (1 + p ** 4) ** .25 * on   # all rooms equally bright
        save(os.path.join(OUT, f + ".webp"), img, quality=80); save(os.path.join(OUT, f + "-d.webp"), np.concatenate([down2(dep), down2(cur)]), quality=92)   # above: how deep the room is; below: the curtains
if __name__ == "__main__":
    try: main()
    except Exception:
        import traceback; traceback.print_exc(); sys.exit(1)
