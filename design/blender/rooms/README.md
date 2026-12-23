# The rooms in 3D: how to build a piece

The measure for everything: `design/shots/rooms-base.jpg` (living room, sofa, bookcase). Read `rooms_base.py` first; it is the shortest way to learn the kit.

**This file and all `.py` and `.json` files here go to a PUBLIC repository when something is built.** Never write the name of the app, names of persons, folders of this computer or addresses into them: the builder refuses to send anything then, for both designers.

## 1. In five steps

1. Work only in your own file: `rooms_a.py` or `rooms_b.py` (build.py finds every `rooms_*.py`). Never change `rkit.py`, `build.py`, `layers.py`, `rooms_base.py` or the town kit. A helper that you need goes into your own file as a function `def my_part(k, ...)`.
2. Write a piece:

       from rkit import *

       @piece("couchtisch", "wohnzimmer", at=(.15, 0, -.13, 0))       # id, room, place (x, y, z, turn)
       def couchtisch(k):                                             # draw round (0, 0, 0); front = +z, up = +y
           k.board(.52, .026, .34, WALNUT, 0, .209, 0, b=.008)
           for sx in (-1, 1):
               for sz in (-1, 1): k.leg(sx * .22, sz * .13, .209, WALNUT, .015, lean=(sx * .012, sz * .010))
           k.mug(.10, .235, .05)

3. Build (from the project folder): `python design/blender/rooms/build.py couchtisch`. About one minute. Several ids at once are cheaper than several calls. Blender runs online, never on this computer. Exit code 75: do what the message says, then `build.py index`.
   The result is `js/town/assets/rooms/couchtisch.bin`; the list `index.json` is renewed by itself.
4. Look: write a small list in your temporary folder and run `python design/blender/rooms/look.py a1 <file.json>` (a1: a short name of your own, start with a or b). Pictures: `design/blender/rooms/shots/a1-<name>.jpg`. Open every one with the Read tool.

       [{"name": "nah", "room": "wohnzimmer", "items": ["couchtisch", "sofa"], "at": [0.15, 0.15, -0.13], "zoom": 3, "yaw": 0.6},
        {"name": "raum", "room": "wohnzimmer", "old": true},
        {"name": "abend", "room": "wohnzimmer", "old": true, "hour": 21},
        {"name": "karten", "pictures": ["couchtisch", "sofa"]}]

   `old: true` shows the former models where a new one is missing. One call takes about a minute of the limited private minutes, so put all shots of a round into one file (ten shots cost hardly more than one).
5. Compare with the former model (`"items": ["x"]` with and without your .bin, or `old: true` before you build): same place, same outer size, same thing that a learner can name. Then the next round.

Several pictures on one sheet: `{"name": "blatt", "w": 1000, "h": 800, "cols": 3, "sheet": [["nah", "words under it", 2], ["raum", "..."]]}` after the shots it uses.

## 2. Numbers

- 1 unit = 2.1 m. A person is 0.8 high. Seat about .22, table .35, worktop .48, door .82, wall 1.35.
- Room: x -1.2 (left wall) to 1.2, z -1 (back wall) to 1 (open), floor y 0. The viewer looks from the front right and above (yaw .12 to 1.45): **the back, the left side against a wall and the underside are never seen**. Do not build them (`hide="-z"`, `"-y"`).
- A piece: 1,500 to 9,000 triangles, 15 to 45 KB. A shell: up to 12,000. build.py prints both and warns, also when something goes through a wall or the floor.
- All rooms together at most 2.5 MB; used now: 0.77 MB (0.67 MB of it shared pictures). That leaves about 38 KB for each of the 41 open pieces and 4 shells. Small things should be far below.
- Draw calls: a piece has 1 per kind of part it uses (solid, two-sided cloth, drawn cut-outs, leaves, clear glass). Room at most 60, 150,000 triangles. A finished room will have about 30 to 45. Use glass, cut-outs and leaves only where they are worth a call.

## 3. What makes it look right

- No bare boxes: `k.board`, `k.softbox`, `k.box(b=...)` have round edges. Real construction: legs, rails, feet, gaps between doors, a plinth, handles, seams.
- Colours muted and warm, as in even light; never pure. White = `"#EBE6DB"` to `"#F4F1E8"`. Wood: OAK WALNUT PINE BEECH DARKOAK. Metal colours (IRON STEEL CHROME BRASS COPPER) bring their own shine. `tone(c, 1.1)` lighter, `mixc(a, b, .3)` mixed.
- One or two things of daily life on every large piece (a cup, a book, a folded cloth), never clutter. Nothing may hide the thing the learner has to name.
- Soft things: cushions sag, corners differ, cloth falls. `k.throw` and `k.drape` are real cloth simulations.
- Shade between parts and the soft shade on floor and walls are worked out by build.py. Do not paint any.

## 4. The kit (`k.`)

All lengths in room units; x, y, z = middle of the foot of the part unless said otherwise. The head of each function in `rkit.py` says more.

| for | functions |
|---|---|
| moving | `with k.at(x, y, z, ry, rx, rz, s):` draw in a moved or turned frame. `with k.on("+z", -1):` on the back wall, `with k.on("+x", -1.2):` on the left wall (x along the wall = minus z of the room, z = out of the wall) |
| settings | `with k.having(finish="varnish"):` also `flat=1` (lies flat on floor or wall: takes the shade of other pieces, throws no shadow), `solid=False` (does not shade others), `ao=1` (no shade of its own) |
| wood | `board` planed board, `leg` (taper square turned sabre bun), `panel` door or drawer front (frame slab raised glass slats; knob, `("bar", c)`, `("cup", c)`), `box`, `bar` from point to point, `plaque` flat board on a face |
| upholstery | `softbox` any soft or rounded body, `cushion` with crown, piping and dent, `upholster` any outline (arm rests, headboards), `pillow` throw pillow (plain or with a cloth picture), `cord` piping |
| cloth | `throw` blanket over an arm or rail, `drape` falling cloth (table cloth, bed cover), `curtain`, `rod`, `fringe` |
| round things | `turned` china and lathe work (list of (radius, height)), `lathe` with any surface, `vase` (0 round 1 bottle 2 wide), `mug`, `pottery`, `ball`, `tube` (use `curve(points)` for soft bends), `ring`, `disc_` round plate on a wall, `cyl` |
| glass | `glassware` (a glass, a jar), `pane_` a clear sheet. Mirror: `with k.having(finish="mirror"): k.pic(x, y, w, h, "white")` |
| pictures | `pic(x, y, w, h, name)` on a face (x middle, y lower edge), `frame` with a picture in it, `book`, `books` a whole row |
| lamps | `shade` a lamp shade that glows, `light(x, y, z, power)` where its light starts (floor lamp 1, table lamp .5), `lantern`, `walllamp` |
| plants | `rubberplant`, `fernplant`, `trailing`, `leafblade`, `spray` and `plant` (drawn twigs: grass0-2 fern ivy tulip daisy lavender leafy oats wheat corn sunflower reed tomato hop moss) |
| shells | `wallface` with holes, `window`, `skirting`, `wallcaps` (contains the floor edge), `slab`, `tiles` |
| garden (town kit) | tried and good: `slope` roof tiles, `gutter`, `timber`, `flowerbox`, `patch` paving, `tufts`, `bench`, `pot`, `rock`, `walllamp`. `win` and `door` (lamp=False) run, but nobody has looked at them here yet: they need a hole in `wallface`. Not usable: `wall`, signs and everything with window or shop pictures (those are not loaded here) |

**Things that cost an hour if you do not know them**

- `drape` falls on what is already built in this piece: build the bed first, then the cover. A cloth that lies half over an edge slides off when anything changes: use `throw` or `pin=("row=0.5",)`.
- `drape`: 2 · nx² · d/w triangles. nx 13 for a small throw, 24 to 30 for a bed.
- `pic="karo"` and the other small cloth pictures show one small piece of cloth. Repeat them: `pillow(..., repeat=3)` (n must be a multiple), `drape(..., pic="karo", repeat=6, nx=24)`.
- A rug or a mat (these may have few triangles):

      with k.having(flat=1, solid=False, finish="pile"), k.at(0, .008, 0, rx=-math.pi / 2):      # @piece(..., flat=True); import math
          for sx in (-1, 1):
              for sy in (-1, 1): k.pic(sx * .3125, 0 if sy > 0 else -.425, .625, .425, "rug", crop=(0 if sx < 0 else 1, 0 if sy > 0 else 1, 1 if sx < 0 else 0, 1 if sy > 0 else 0))

  Give it a thick edge (`k.cord`) and fringes (`k.fringe`).
- `two=True` (leaves, thin cloth seen from both sides) costs one draw call for the piece, no triangles.
- Things on another piece (`kuscheltier` on the bed, `obstschale` on the table, `kaffeemaschine`): build at their height and give `on=.35` (height of what they stand on), so the shade falls there and not on the floor.
- Lamps: only the three strongest of a room are lit.
- A piece on the wall: `at=(x, 0, z, 0)` and heights in y inside; `flat=True` for pictures, rugs and mats.
- Give tiles a start on a joint: `k.tiles` does it; one tile = .075.

### Surfaces (`surf=`)
Inside: painted timber metal plaster linen wool corduroy tweed leather pile walltile wicker paper stone jersey clay.
Garden (room "garten"): painted timber metal plaster planks rooftile stonewall ashlar paving bark grass soil gravel linen wool wicker. rooftile, stonewall, ashlar, paving, bark, grass, soil and gravel have their own colour: use `"#FFFFFF"` (rooftile: the colour of the roof).
Look at them: `shots/inside-m.jpg`. A name of the other set is replaced by the nearest one.

### Finishes (`finish=`; every surface has a fitting one, change it only when needed)
dull satin varnish glass iron chrome brass cloth pile china mirror lamp (glows in the evening) bulb screen (always bright) sky (view from a window) water.

### Pictures (`pic`; the sheet is `js/town/assets/rooms/rooms-art.webp`, open it with the Read tool)
rug (**one quarter** of a carpet, corner at the top left: draw it four times mirrored, crop=(1,0,0,1) turns it round), view, painting, tv, laptop, screen, clock (without hands), alarm, panel:wash, panel:oven, pic0-2, photo0-3, mag0-1, cover0-2, spine0-19, calendar, notes, patchwork, quilt, floral, karo, stripes, dots, ticking, towel, lace, fringe, net, wallflower, ball, globe, label0-7 (packets and bottles), wood, white, paperwhite, black.
If you need another picture, write it in your report; do not make your own sheet.

## 5. The shells

    @shell("kueche")
    def kueche(k): ...

Wall colour `"wall"`, floor `"floor"` (the player's choice; `"wall*.9"` darker). The app draws the floor itself. In the garden also `"roof"`, `"door"`, `"frame"` (colours of the player's house), and you draw the ground.
Every shell: walls with skirting, window (`k.window` also tells the app where the sun comes in), `k.wallcaps()`, and `k.light(-.05, 1.30, .10, .9, "#FFD9A8", "room")` for the ceiling light in the evening. Garden: `k.lantern` or `k.walllamp` at the terrace.
In the picture list a shell needs no id: it is there when its .bin exists.

## 6. All pieces: ids, places, sizes

From `js/town/interior.js`. x, z = middle on the floor, w × h × d, turn in brackets. **These stay exactly**; the sentences of the game depend on them. On the left wall "front" is +x: turn π/2.

### Living room (wohnzimmer), shell done
| id | English | place | size, notes |
|---|---|---|---|
| sofa | sofa | .30, -.74 | **done** (example) |
| ecksofa | corner sofa | .32, -.74 | 1.08 wide, d .46, h .5, with a long part at .71, -.29 (.42 × .92); grey |
| teppich | rug | .25, -.18 | 1.25 × .85, fringes at the two long edges (z ± .45); red and yellow; flat=True |
| couchtisch | coffee table | .15, -.13 | .52 × .235 × .34, with a magazine and a cup |
| sessel | armchair | .98, .22 (turn -π/2 - .35) | .44 × .46 × .42; yellow |
| schaukelstuhl | rocking chair | same as sessel | .40 wide, h .7 |
| stehlampe | floor lamp | -1.04, -.86 | h 1.06, shade r .15 from y .86 to 1.06; k.light power 1 |
| buecherregal | bookshelf | -.55, -.87 | **done** (example) |
| fernseher | TV | -1.03, .52 (faces +x) | stand .32 deep × .24 × .84 long; screen .74 × .42, lower edge y .32, at x -1.09; finish "screen" |
| bild | picture | .32 on the back wall | y .72 to 1.10, .52 × .38; flat=True |
| pflanze | plant | -1.03, -.25 | pot r .085, h .16, all h .6 |

### Bedroom (schlafzimmer)
Shell: window on the left wall at z .35, y .86, .50 × .42, curtains muted rose; three small pictures on the back wall at x .5, .7, .9, y about .98 to 1.04 (.16 × .20).
| id | English | place | size, notes |
|---|---|---|---|
| bett | bed | .12, -.35 | .98 × 1.30 long, headboard at the back wall 1.02 wide h .62, top of the mattress .32 to .38 |
| himmelbett | four-poster bed | .12, -.35 | same bed, posts h 1.3 at x ± .49, z ± .63, cloth above |
| nachttisch | bedside table | .86, -.84 | .34 × .34 × .30, lamp (k.light power .5) and alarm clock |
| kleiderschrank | wardrobe | -.88, -.83 | .60 × 1.10 × .34, suitcase and box on top |
| schreibtisch | desk | -1.00, .36 (turn π/2) | .76 × .46 × .38; chair at -.70, .36 (turn -π/2) .32 wide; laptop, lamp |
| spiegel | mirror | left wall, z -.28 | y .32 to 1.06, .34 wide; flat=True |
| kuscheltier | cuddly toy | .36, -.25 | sits at y .38, h .25; on=.38 |

### Kitchen (kueche)
Shell: base cabinets from x -.72 to 1.20 (1.92 × .44 × .40, middle x .24, z -.80), worktop top y .48 (1.95 × .04 × .44), 6 doors from x -.56 every .32; tiles y .48 to .78; wall cupboard .66 × .36 × .30 at x .86, y .86; window on the back wall x .10, y .94, .48 × .38; door on the left wall at z .45, .38 × .82, wood. The cooker and the sink stand in the cabinets: leave their places free or let their fronts lie .005 in front.
| id | English | place | size, notes |
|---|---|---|---|
| kuehlschrank | fridge | -.95, -.79 | .44 × 1.06 × .42, basket with bread on top, notes and magnets |
| herd | cooker | -.45, -.79 | .44 wide, hob y .48 to .50, oven door at z -.583, pot and pan |
| spuele | sink | .10, -.80 | .44 × .32 in the worktop, tap at z -.97 |
| kaffeemaschine | coffee machine | .76, -.83 | .20 × .30 × .20 on the worktop (y .48), a cup at x + .20; on=.48 |
| esstisch | dining table | .25, .36 | .82 × .48 × .56, two chairs at x ± .52, plates, runner |
| obstschale | fruit bowl | .25, .36 | y .484, r .13; on=.484 |
| uhr | clock | left wall, z .45 | y .98 (middle), r .13, red; flat=True |

### Bathroom (bad)
Shell: tiles up to y .62 on both walls with a blue border; window with frosted glass on the back wall x .65, y 1.04, .36 × .30; towel hook at x -.30, y .88 on the back wall.
| id | English | place | size, notes |
|---|---|---|---|
| badewanne | bath | .64, -.74 | 1.04 × .38 × .50, water (finish "water") |
| dusche | shower | .88, -.69 | .62 × 1.15 × .62, clear glass |
| waschbecken | washbasin | -1.03, -.30 (faces +x) | top y .56, mirror y .68 to 1.06 above it |
| toilette | toilet | x -1.13 to -.79, z .36 (faces +x) | h .625; paper roll at z .66, y .45 |
| waschmaschine | washing machine | -.95, -.79 | .42 × .50 × .42, laundry basket at -.59, -.69 |
| handtuch | towel | -.30 on the back wall | y .42 to .88, .26 wide |
| badematte | bath mat | .62, -.20 | .56 × .32; flat=True |
| badeente | rubber duck | .50, -.76 and a small one .72, -.68 | y .30; on=.30 |

### Garden (garten)
Shell: back wall of the house with timber frame (colours "wall", "roof", "door"), terrace door x .12 (.36 × .84), windows x -.60 and .85 (y .76, .30 × .34), flower box under the right one, eaves; terrace x -.16 to 1.18, z -1 to -.30; hedge along x -1.27 (.20 wide, h .50); apple trees at -.92, -.68 and -.92, .22; lawn. Pets walk along (.49, -.18) (.49, .92) (-.45, .92) (-.60, .55) (-.42, -.20) and the bird cage stands at 1.06, -.88: keep these free.
| id | English | place | size, notes |
|---|---|---|---|
| gartenbank | garden bench | -.42, -.84 | .54 wide |
| gartentisch | garden table | .60, -.62 | r .22, h .425, chairs at x .24 and .96 |
| grill | barbecue | 1.00, -.22 | h .55 |
| trampolin | trampoline | 0, .38 | r .38, h .30 |
| planschbecken | paddling pool | 0, .38 | r .335, h .26 |
| haengematte | hammock | between the trees, x -.92 | z -.52 to .06, y .40 to .60 |
| schaukel | swing | on the tree at -.92, .22; seat x -.55 | seat y .42 |
| vogelhaus | bird house | -.79, -.68 | y .49 to .70 |
| blumenbeet | flower bed | -1.04, .72 | .24 × .50 |
| gemuesebeet | vegetable bed | .85, .58 | .50 × .14 × .56 |

Pets and people stay as they are.

## 7. How it works (only if something is wrong)

`rkit.py` collects polygons → `build.py` adds shade and packs them into one `.bin` → `js/town/rooms3d.js` draws them with 16 shared surfaces, one picture sheet, warm light and one shadow shape per room. `layers.py` lists the surfaces and floors, `surfaces.py` made their pictures from free sources (`python design/blender/any.py --online design/blender/rooms/surfaces.py inside floors`), `art/` paints the picture sheet, `design/rooms-test.html` is the test page.

## 8. After a piece was changed

- Shop cards: `python design/cloud/web.py run pictures --site design/trial-3d design/blender/rooms/pictures.mjs`, then `python design/blender/rooms/pictures.py FOLDER/pictures.png` (one sheet, order: `SHEET` in js/town/rooms3d.js). What the room camera can never see has been left out of the shapes: look only from the front right.
- Tools that also stand in the streets (scarecrow, delivery bike): `node design/blender/rooms/to_town.mjs [ids]` makes town models with three levels of detail from the finished .bin files. traktor, lieferwagen, handwagen and giesskanne can be made the same way; world.js (`TOOLS`) says where they stand.
