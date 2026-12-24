"""The four rooms behind the windows of the supermarket: shelves, two checkouts with belts, the fruit corner, the cheese counter.
  python design/blender/any.py --online design/blender/town/interiors_supermarkt.py [regal kasse obst theke]
They use the workshop of interiors.py. The sheet "shops" is full, so they lie in the lower half of the sheet of boards (town-b2.webp).
Written to design/blender/town/sm/: rooms.png (1024 x 512) and rooms-d.png (512 x 256, how deep each point is).
design/blender/town/sm/sheet.py puts them, with the drawn signs, into the sheet."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import interiors as I, layout, numpy as np, random, math
from interiors import box, turn, ball, card, room, shelf, jar, bread, potted, pendant, words, lamp, SW, H
from paint import load, save, down2
OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sm"); os.makedirs(OUTDIR, exist_ok=True)
PLACE = {"shop:regal": (0, 0), "shop:kasse": (512, 0), "shop:obst": (0, 256), "shop:theke": (512, 256)}
for n in PLACE: layout.W[n] = (*PLACE[n], 512, 256)      # only while this script runs
TEAL, CREAM, WOOD, METAL, FLOOR = "#2C6462", "#E9DFC8", "#A9794A", "#B9BCBE", "#B9AE9A"
PACK = ("#B5432F", "#D9A441", "#3E6E8E", "#5F8A4A", "#E6DCC4", "#8A4E6E", "#C9743A", "#4E8A86", "#D8C06A", "#7A3E2E")
def strip(x0, x1, y, z): box((x0 + x1) / 2, y, z, x1 - x0, .030, .16, "#FFF3DC", .004, glow=5); lamp((x0 + x1) / 2, y - .03, z, 5, .5)      # a tube light
def hung(t, x, y, z, w, c=TEAL, size=.075, fg="#F6EBD0"): box(x, y, z, w, .13, .02, c, .006); words(t, x, y + .042, z + .014, size, fg); [box(x + s * w * .4, y + .13, z, .006, .5, .006, "#4A4E50", 0) for s in (-1, 1)]
def packs(x0, x1, y, z, h, kinds, seed=1):
    """A shelf full of goods: each kind stands there two to four times, as in a shop."""
    r = random.Random(seed); x = x0; i = seed
    while x < x1 - .05:
        kind = kinds[i % len(kinds)]; c = PACK[(i * 3 + seed) % 10]; c2 = PACK[(i * 7 + 2) % 10]; n = r.choice((2, 3, 3, 4)); i += 1; w = {"box": .085, "tin": .066, "bag": .092, "bottle": .056}[kind]
        for _ in range(n):
            if x + w > x1: break
            m = x + w / 2
            if kind == "box": q = h * (.72 + .22 * ((i * 5) % 4) / 3); box(m, y, z, w * .93, q, .09, c, .003); box(m, y + q * .52, z + .046, w * .66, q * .24, .003, c2, 0)
            elif kind == "tin": [(turn(m, y + k * .086, z, [(.029, 0), (.029, .082)], c, 14, rough=.35), turn(m, y + k * .086 + .080, z, [(.030, 0), (.030, .005), (0, .005)], METAL, 14, metal=1, rough=.3), turn(m, y + k * .086 + .022, z, [(.0296, 0), (.0296, .036)], c2, 14)) for k in range(2 if h > .19 else 1)]
            elif kind == "bag": ball(m, y + h * .36, z, w * .46, h * .38, .045, c, 0, .06, rough=.4); box(m, y + h * .66, z, w * .60, h * .12, .012, c, .003); box(m, y + h * .24, z + .043, w * .44, h * .20, .006, c2, .002)
            else: turn(m, y, z, [(.022, 0), (.024, .01), (.024, h * .56), (.010, h * .76), (.010, h * .88)], c, 12, rough=.18); turn(m, y + h * .87, z, [(.012, 0), (.012, .02), (0, .02)], c2, 10); turn(m, y + h * .18, z, [(.0245, 0), (.0245, h * .22)], "#EFE6CE", 12)
            x += w
        x += .008
def shop_regal():
    room(SW, H, CREAM, FLOOR, deep=1.65, low=-.42, high=.34, power=20, sill=False); W_ = 2.1
    shelf(W_, [-.12, .16, .44, .72], -1.48, .26, "#D9D2C2", h=1.02); box(0, 1.02, -1.46, W_ + .05, .10, .28, TEAL, .006); box(0, -.42, -1.46, W_, .27, .24, "#B9AC94", .006)
    for i, (y, k) in enumerate(((-.12, ("bag", "box", "bag")), (.16, ("tin", "box", "tin", "bottle")), (.44, ("box", "bag", "tin")), (.72, ("bottle", "box", "bottle", "tin")))): packs(-1.0, 1.0, y, -1.42, .23, k, i + 2); [box(-.92 + j * .23, y - .024, -1.345, .055, .026, .004, ("#F7F0DC", "#F2C24E")[(j + i) % 4 == 1], 0) for j in range(9)]
    hung("Nudeln und Reis", .22, .82, -.95, .86)
    box(-.66, -.42, -1.19, .66, .20, .24, TEAL, .01)      # the end of a shelf: tins piled up, this week's offer
    for r in range(5):
        for j in range(5 - r): x = -.66 + (j - (4 - r) / 2) * .122; turn(x, -.22 + r * .150, -1.19, [(.056, 0), (.056, .146)], "#B5432F", 18, rough=.35); turn(x, -.22 + r * .150 + .045, -1.19, [(.0566, 0), (.0566, .062)], "#F2DFB0", 18); turn(x, -.22 + r * .150 + .143, -1.19, [(.057, 0), (.057, .007), (0, .007)], METAL, 18, metal=1, rough=.3)
    strip(-.62, -.02, 1.22, -.62); strip(.18, .78, 1.22, -.62)
def groceries(x, y, z, k):
    if k == "milk": box(x, y, z, .062, .13, .062, "#F4F6F4", .004); box(x, y, z + .001, .064, .060, .064, "#5C93B8", .003); box(x, y + .13, z, .060, .03, .010, "#F4F6F4", .003)
    elif k == "bread": bread(x, y, z, .17, .045, "#B27A3E", .2)
    elif k == "apples": [ball(x + dx, y + .03 + dy, z + dz, .032, .030, .032, c, rough=.35) for dx, dy, dz, c in ((-.035, 0, 0, "#B5432F"), (.03, 0, .01, "#C2572F"), (0, .045, .0, "#A63A2E"))]
    elif k == "box": box(x, y, z, .10, .15, .05, "#D9A441", .004); box(x, y + .06, z + .027, .07, .05, .002, "#B5432F", 0)
    elif k == "bottle": turn(x, y, z, [(.026, 0), (.028, .01), (.028, .10), (.011, .14), (.011, .17)], "#3F6E4E", 14, rough=.15)
def shop_kasse():
    card(.112, .40, -.56, -.95, .95); card(-.45, .112, -.49, -.95, .95)      # what lies behind the upper edge of a card must be plain: the loader draws it out where it was hidden
    room(SW, H, CREAM, FLOOR, deep=1.75, low=-.42, high=.34, power=21, sill=False)
    shelf(2.1, [.46, .72], -1.62, .20, "#D9D2C2", h=.98); box(0, .98, -1.60, 2.15, .06, .24, TEAL, .006); [packs(-1.0, 1.0, y, -1.58, .22, k, i + 5) for i, (y, k) in enumerate(((.46, ("tin", "bottle", "box")), (.72, ("bag", "box"))))]
    box(0, -.42, -1.60, 2.24, .85, .24, "#B7A888", .006); box(0, -.42, -.50, .10, .53, .03, "#C9BBA0", .006)
    for s, num, goods in ((-1, "1", ("milk", "bread", "apples")), (1, "2", ("box", "bottle", "bread"))):
        X = s * .46; box(X, -.42, -.66, .84, .50, .34, TEAL, .015); box(X, -.36, -.485, .78, .06, .01, "#D9C9A0", .003); box(X, .08, -.66, .87, .035, .38, "#C9BBA0", .008, rough=.35)      # the body and its top
        by = lambda z: .122 + (-.52 - z) * .34; quad = lambda x0, x1, z0, z1, c, up=0: I.obj(I.mesh([(x0, by(z0) + up, z0), (x1, by(z0) + up, z0), (x1, by(z1) + up, z1), (x0, by(z1) + up, z1)], [(0, 1, 2, 3)]), c, rough=.45)      # the belt, tilted a little towards the window, or nobody would see it
        box(X - .10, .113, -.512, .63, .014, .014, METAL, .003, metal=1, rough=.3); quad(X - .41, X + .21, -.52, -.80, "#222427"); [quad(X - .39 + i * .075, X - .386 + i * .075, -.52, -.80, "#50545A", .001) for i in range(8)]; box(X - .10, .113, -.81, .63, .11, .012, METAL, .003, metal=1, rough=.3)
        [groceries(X - .33 + i * .16, by(-.63), -.63, g) for i, g in enumerate(goods)]; box(X + .12, by(-.60), -.60, .024, .030, .14, "#D8412F", .004)      # the bar between two customers
        box(X + .29, .113, -.70, .17, .05, .20, "#3A3F42", .008); box(X + .30, .163, -.72, .02, .12, .02, "#3A3F42", .003); box(X + .30, .25, -.72, .19, .14, .024, "#2B2F33", .008, ry=-.3); box(X + .302, .265, -.704, .165, .11, .004, "#A9D3D0", 0, ry=-.3, glow=.9)      # the till
        hung("Kasse " + num, X, 1.10, -1.30, .50, size=.090)
    strip(-.70, -.16, 1.22, -.50); strip(.16, .70, 1.22, -.50)
def shop_obst():
    card(.10, .34, -.52); card(-.12, .10, -.26)
    room(SW, H, "#C9D0A8", FLOOR, deep=1.35, low=-.40, high=.32, power=25, sill=False, back="#8FA47A"); box(0, -.40, -.62, 2.1, .50, .34, WOOD, .01); box(0, -.40, -.34, 2.1, .27, .34, WOOD, .01)
    rows = (((-.03, -.30), ("tomate", "gurke", "apfel", "karotte", "zitrone")), ((.21, -.60), ("salat", "orange", "traube", "apfel2", "paprika")))
    COL = dict(tomate="#C23A2A", apfel="#B5432F", apfel2="#A9B84E", zitrone="#E3C23E", orange="#DE8A2E", karotte="#D9752E", gurke="#4E7A3A", salat="#7FAE4E", traube="#6A4A78", paprika="#D8A62A"); COL2 = dict(tomate="#D0502F", apfel="#C9743A", apfel2="#C2C860", zitrone="#EBD05A", orange="#E89E44", paprika="#C23A2A")
    for (y, z), names in rows:
        for i, n in enumerate(names):
            x = -.80 + i * .40; box(x, y - .07, z, .37, .075, .26, "#8A6440", .004); box(x, y - .06, z + .132, .37, .085, .010, "#A9794A", .003); c = COL[n]; r = random.Random(i + 7)
            if n in ("gurke", "karotte"): [ball(x - .135 + j * .034, y + .022 + .014 * (j % 2), z + .02, .015, .016, .100, c if j % 3 else {"gurke": "#5E8A44", "karotte": "#E0883E"}[n], r.uniform(-.12, .12), .05, rough=.5) for j in range(9)]
            elif n == "salat": [ball(x - .115 + j * .115, y + .045, z - .05 + k * .11, .060, .048, .055, ("#7FAE4E", "#96BE62", "#6E9C42")[(j + k) % 3], j, .22, rough=.7) for j in range(3) for k in range(2)]
            elif n == "traube": [ball(x + r.uniform(-.14, .14), y + r.uniform(.01, .06), z + r.uniform(-.08, .10), .019, .019, .019, c if j % 4 else "#7E5C8C", rough=.25) for j in range(90)]
            else: s = .038 if n != "tomate" else .033; [ball(x - .14 + (j + .5 * (k % 2)) * .070, y + .020 + .026 * (k == 1), z - .075 + k * .070, s, s * .94, s, c if (j + k) % 3 else COL2[n], rough=.35) for j in range(5) for k in range(3)]
            box(x, y + .06, z + .142, .12, .055, .004, "#F7F0DC", 0); box(x, y + .065, z + .145, .09, .018, .002, "#B5432F", 0)
    hung("Obst und Gemüse", 0, .74, -1.0, 1.02, "#4E7A3A", .088); [ (box(x, .46, -1.30, .30, .018, .12, WOOD), box(x, .38, -1.24, .28, .10, .10, "#8A6440", .01), [ball(x - .10 + j * .05, .50, -1.23, .030, .028, .030, ("#B08E5E", "#C9743A")[q], rough=.8) for j in range(5)]) for q, x in enumerate((-.62, .62))]
    for i in range(7): a = (i - 3) * .28; turn(.0 + math.sin(a) * .05, .40, -1.18 + .02 * (i % 2), [(.004, 0), (.014, .03), (.016, .09), (.006, .15)], "#E0C23A", 10, rough=.5)      # bananas on their hook
    pendant(-.48, .80, -.55, .12, "#2C6462"); pendant(.48, .80, -.55, .12, "#2C6462")
def shop_theke():
    card(.10, .268, -.36)
    room(SW, H, CREAM, FLOOR, deep=1.35, low=-.40, high=.32, power=24, sill=False, back="#D9D8CC", dado=(.65, "#CFC4AC"))
    for i in range(15): [box(-1.05 + i * .15, y, -1.335, .143, .143, .012, ("#E9E4D6", "#DDE0D8", "#E4DFCF")[(i + j) % 3], .003, rough=.2) for j, y in enumerate((.28, .43))]; box(0, .252, -1.25, 2.20, .022, .18, "#D9D2C2", .005)      # plain below the worktop, because the cards lie before it
    box(0, .60, -1.24, 1.9, .025, .20, WOOD); [ball(-.80 + i * .27, .70, -1.22, .105, .075, .09, ("#D9A545", "#C98A3A", "#E0BE62", "#B5432F")[i % 4], 0, 0, rough=.5) for i in range(7)]      # whole cheeses on the board
    box(0, .985, -1.10, 1.9, .018, .018, METAL, .003, metal=1, rough=.3)
    for i in range(9): x = -.82 + i * .205; [turn(x, .985 - L, -1.10, [(.006, 0), (r_, .02), (r_ * 1.05, L * .5), (r_, L - .03), (.006, L)], c, 14, rough=.45) for r_, L, c in (((.034, .26, "#7A2E26"), (.042, .20, "#A8604A"), (.028, .30, "#8A3A2A"))[i % 3],)]
    box(0, -.40, -.50, 2.1, .50, .40, TEAL, .01); box(0, .10, -.50, 2.14, .030, .44, "#C9BBA0", .006, rough=.3); box(0, -.12, -.295, 2.1, .05, .01, "#D9C9A0", .003)
    C = ("#E0B44A", "#EBD48A", "#D9923A", "#F2E6C2", "#C9752E", "#E6C35E")
    for i in range(7):      # cheese, sausage, and little name cards
        x = -.81 + i * .27; box(x, .130, -.46, .25, .012, .28, "#EFE9DC", .003, rough=.25)
        if i % 3 == 2: [turn(x - .06 + j * .06, .142, -.40, [(.027, 0), (.027, .05), (0, .05)], ("#B5604A", "#A84E3E")[j % 2], 14, rough=.4) for j in range(3)]; ball(x, .185, -.52, .10, .040, .040, "#8A3A2A", .1, rough=.45)
        else: turn(x, .142, -.48, [(.090, 0), (.095, .02), (.095, .085), (.088, .095), (0, .095)], C[i % 6], 26, rough=.55); box(x + .02, .142, -.36, .13, .055, .06, C[(i + 2) % 6], .004, ry=.3)
        box(x, .150, -.31, .085, .050, .004, "#F7F0DC", 0, rz=0); box(x, .162, -.307, .060, .012, .002, "#2C6462", 0)
    x = .78; box(x, .274, -1.25, .22, .10, .15, "#E9E4D6", .012); box(x, .374, -1.25, .24, .012, .17, METAL, .003, metal=1, rough=.25); box(x, .389, -1.29, .20, .14, .02, "#2B2F33", .006); box(x, .414, -1.277, .15, .08, .003, "#A9D3D0", 0, glow=.9)      # the scales, on the worktop behind the counter
    lamp(0, .58, -.86, 3.0, .7).visible_camera = False      # a little light on the wall behind the counter
    hung("Käsetheke", 0, .80, -.72, .72, TEAL, .10); strip(-.80, -.42, 1.20, -.55); strip(.42, .80, 1.20, -.55)
for n in PLACE: setattr(I, n.replace(":", "_"), globals()[n.replace(":", "_")])
def main():
    import bpy; bpy.context.scene.world = None; a = ["shop:" + q for q in sys.argv[sys.argv.index("--") + 1:] if q != "pack"] if "--" in sys.argv else []
    for n in PLACE:
        if n in a or not a: I.render(n); q = os.path.join(I.DIR, n.replace(":", "_")); save(os.path.join(OUTDIR, n[5:] + ".png"), tone(load(q + ".png")[..., :3])); save(os.path.join(OUTDIR, n[5:] + "-d.png"), np.repeat(load(q + "-d.png")[..., :1], 3, -1))
def tone(p, mean=.46): p = np.clip(p, 0, None) ** .64; p = p * mean / max(.02, p.mean()); return p / (1 + p ** 4) ** .25      # as interiors.py, a little brighter: a shop with white light
if __name__ == "__main__":
    try: main()
    except Exception:
        import traceback; traceback.print_exc(); sys.exit(1)
