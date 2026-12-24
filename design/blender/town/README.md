# Town models: how they are made

Buildings, trees, plants and street furniture of the town game town. Everything is a Python script: no hand-made files, no
downloaded models. The look: realistic materials and shapes a craftsman could have built, friendly German small town, tuned for
an iPhone 16 Pro Max. All designs are our own.

## Files

| File | What it does | Who changes it |
|---|---|---|
| `kit.py` | the modelling kit: walls, windows, doors, roofs, beams, lamps, plants | lead only |
| `registry.py`, `build.py`, `count.py` | list of models, builder, triangle counter | lead only |
| `textures_layout.py`, `materials.py` | the tiling surfaces | lead only |
| `foliage.py` | the sheet of leaves and plants | lead only |
| `layout.py`, `art.py` | places on the two sheets, signs and windows (drawn as SVG, needs Inkscape) | lead only |
| `models_core.py`, `models_trees.py`, `models_school.py` | the examples to copy: **bakery** (a shop with levels), **school** (a large house with a turret), **trees** | lead only |
| `models_<name>.py` | one per designer: only your own group | the designer |
| `heads/`, `work/` | written by the scripts | nobody |

Ask the lead for a missing kit part, a new sign or a new plant; until then put a small helper into your own file.

## News from the lead (newest first; look here before asking)

- **Final limits, kept by the build itself** (2026-12-22): near 20,000 (small things 4,000), middle 4,000, far 700 triangles at every level of a building. `build.py` first leaves out faces that no camera outside
  can see (`unseen`: backs of boards, what stands inside something else), then, only where a level is still over its limit, the smallest separate pieces (`trimmed`; the log says how many and how long they were). A piece that
  is too much only at level 3 stays at levels 1 and 2. Moving parts are never touched near.
- **Lit at night**: `with k.having(moss=-1):` marks a surface that a lamp shines on (back wall of the cow shelter, egg stall). Goods in shop windows get the mark by themselves.
- **Half-size surfaces**: `half=1` in `textures_layout.LAYERS` (brick, bark, painted, metal, straw, grass, soil, gravel) saves the colour at 512 points; the loader keeps them in a second array. The `town-r-*.webp` files are 1024
  wide because they hold FOUR pictures of 512 (slope across, slope down, roughness, shade): do not make them smaller.
- **Do not mix versions**: the loader refuses a `.bin` whose length does not fit `index.json` (after a build, reload open test pages).
- **Large near files**: if a `.near.bin` comes out above 180 KB, `build.py` stores the model once more with 4,000 instead of 7,000 steps per unit (0.65 mm; `q` in `index.json`, read by the loader). Today: baeckerei, cafe, gasthaus, kuhweide, muehle.
- **Small windows**: the loader shows a window that is small on the screen as one calm colour (no room, no curtains), glass-dark by day and lit at night.
- **New limits (decided 2026-12-22)**. Download: all town files together may be 14 MB (was 12), because the game fetches only the kinds that stand in the player's town, and near files only close up. New near files still aim at
  180 KB, props at 10 KB; `cafe`, `gasthaus` and `baeckerei` may stay as they are. Triangles: see the final limits above. What counts in the end is the street as a whole: 700,000 triangles and 150 draw calls.
- **Torn triangles across a model** (found by the farm designer, thank you): `build.py` counted points that no triangle uses. Repaired; the build says "n unused points removed". Build your models once more if any looked torn.
- **For the farm**: `sign:eier`, `sign:kuh`, `sign:schaf`, `sign:obstgarten`, `sign:huehner`, `sign:milch`, `sign:hofkaese` are there, painted by hand on cream or bare wood. They lie on a second sheet (layer `boards`);
  `k.sign`, `k.pic` and `k.cell` find them by themselves, only cut-outs (`surf="cut"`) cannot use them. The loader builds `bauernhof` with level = 1 + (can ? 1 : 0) + (tractor ? 2 : 0).
- **Roofs far away**: `k.ridgetiles` is now laid in pieces at the middle and far level and follows a sagging roof (no slit of sky any more), and `k.hip` draws the edge of its lowest row of tiles there by itself
  (for mansards: `k.eaves(half length, half width, y, colour, surf)`). Own helpers for the same (`ruhig`, `traufe`) may stay.
- **Clock faces** glow at night by themselves (`k.disc(r, "#FFFFFF", pic="clock")`). **Corner stones** (`k.quoins`) have a back past the corner, so no sky shows through where only one face carries stones.
- **For small things**: `sign:wald` ("Zum Wald") and `sign:verkauf` ("Zu verkaufen") are on the sheet, and the plant labels `crop:<weizen|karotte|salat|kartoffel|tomate|erdbeere|mais|kohl|hafer|sonnenblume|kuerbis>`
  (88 x 32, no frame, `k.pic(0, y, w, w * 32 / 88, "crop:weizen", ...)`). The loader now reads `ripe` like `stage` (level = ripe + 1: `pilzstelle` 1-4, `beerenstrauch` 1-3) and `open` (`tor`: level 1 closed, 2 open).
  Blank boards with an anchor `sign` (w, h) for texts written by the game: good, keep them.
- **Goods in shop windows** are lit at night by themselves: everything made with `solid=False` (as in `shopwin(goods=...)`) less than .17 in front of the picture of a shop room. Nothing to do but build once more.
- **`with k.glazed(finish, only=("painted",))`**: china, tiles, enamel, tin and fine cloth without brush marks (the idea comes from `glazed()` in models_shops.py, which may stay as it is).
- **`k.bracketsign(..., picture="baeckerei")`** shows the emblem of that painted sign far away; without `picture` the board stays blank there.
- **Narrow wall strips** between two openings are built down to .04 (tested in all three levels of detail, with a window beside a window and beside a door). If one is missing, the openings overlap: compare x and w, a door counts with its frame.
- **Signs and boards** added: `sign:sandwichladen`, `sign:biergarten`, `sign:blumen`, `sign:obst` ("Obst & Gemüse"), `sign:kaese` ("Käse & Wurst"), `sign:baustelle`; boards 3:4 `menu:eis`, `menu:friseur`,
  `menu:kiosk`; door sign 3:2 `offen`. All names: `layout.SIGNS`, `layout.B`, `layout.W`.
- **Rooms behind windows**: `k.win(..., "win:<0-7>")` and `"shop:<brot|cafe|eis|buch|friseur|imbiss|klasse|bahn>"` show a furnished room that moves behind the glass when you walk past, and that glows at night.
  Do not build rooms yourself any more; a few low goods in front of or right behind the glass are welcome. The names work in `k.win`, `k.pic`, `k.arcpane` and `k.quad`; the right sheet is chosen by itself.
- **Roofs**: `k.slope` has dark boards right under the tiles near, so no light falls through the joints. **Flowers**: the third row of `k.flowers` now sits against the box.
- **Cheaper**: benches, frames, arches and thin glazing bars. Please rebuild finished models once.
- **Building sites**: `site` (2 x 2) and `site-3x2`; the loader maps `opts.site` to them (3 x 2 plots: `site-3x2`, all others: `site`, scaled to the plot). Anchor `door`: the gap in the fence; `read`: in front of the sign.
- **Light slits**: every opening now gets a dark joint behind its frame by itself (holes without a frame: pass `joint=False` in the hole). Where two walls meet in an INNER corner (porch against a wing), the
  wall that lies BEHIND must run on behind the one in front: `k.wall(pw / 2 - .05, bw / 2, ..., corners=(0, .016))`; walls that only touch open a slit in which sky and grass show. Look for thin
  white-over-green lines in your pictures, also with the camera close to the wall. Keep corner stones clear of window surrounds: `k.quoins(..., w=.11)`.
- **For homes, open fault**: `wohnhaus` (version with the new porch roof) has a hole in the roof between the porch and the dormer; from the street, camera (1.6, .9, 2.4) looking at (-.15, 1.05, .3), you see the sky
  through it. A narrow column of tiles hangs there alone. Please close it and check `wohnhaus2` for the same.
- **Curtains** are a layer of their own close behind the glass (lower half of town-w-d.webp / town-s-d.webp; `cloth()` in interiors.py). Only walls, counters, sills and `card()` boards give a room its depth;
  small things count as painted on them. That is why nothing tears any more when you look in at a slant. To check a window: `T.angles(id, {level: 1}, "town2-x.jpg", [x, y, z of the window], turn)` in assets-test.html.
- **Corner stones** need both faces of a corner; on one face alone they look loose from the side.
- **Panes stay flat** (build.py), so that the room behind the glass does not jump. Please build each of your models once more at the end, so that it gets the flat panes and the dark joints.
- **Narrow room windows**: a "shop:" window that is narrower than 1.3 times its height shows a part of the room in the right proportions, not the whole room squashed.
- **Clocks**: `k.disc(r, pic="clock")` has no hands; add `k.clockhands(r)` in front (`name=` when a tower has several faces, e.g. "uhr1", "uhr2"). In the game they show the time.
- **Dressed stone** (`ashlar`) has no joints any more: sills, steps, corner stones and door frames look like single stones. For a wall of blocks use `stonewall`. **Panelled doors** are painted wood, board doors keep their planks.
- **Ridges** sag now as intended (`sag=`), the boards under the tiles follow every bend, and bricks are a bit larger. Thanks to both of you for the reports.
- **Tall models** (over 4.6 high or wide) now get their own scale: towers, cranes and spires may be as high as you like. Rebuild with queue.sh if yours was shown broken.
- `!!` in the build output: something solid stands in front of an anchor (door, queue, read). Move it.
- Surfaces come from photos now where these looked better (`textures_layout.PHOTOS`); names, tints and tile sizes stay the same, so models need no change.

## Building (new since 2026-12-22, 5:15 PM)

`sh design/blender/town/queue.sh design/blender/town/build.py <id>` runs on this laptop if nobody is waiting, otherwise on GitHub's machines (up to 12 jobs
at once, about 80 s each including the start). The files are copied into the project by themselves and `index.json` is joined, not overwritten. So several
builds may be started side by side. Only scripts are sent: a job sees this folder, but not `work/` or other ignored folders; what a build needs must be made by
the build. Never write a personal name, an e-mail address or a folder of this computer into a script: the repository is public.

## Units and frame

- 1 unit = 1 town cell = about 2.6 m. x right, y up, z towards the viewer. **The front of every building is +z**, the origin is the
  middle of its plot on the ground.
- People are 0.68 tall. Doors 0.72 to 0.78 high and 0.30 to 0.36 wide, storeys 0.90 to 1.00, window sills 0.40 to 0.46 above the floor,
  benches 0.17, tables 0.28, counters 0.38, fences 0.30 to 0.40, street lamps 1.5, trees 2.0 to 3.1.
- Keep the footprint (cells), the door side and the place of the walls of the old model with the same id (`js/town/models.js`). Heights are free.
  A roof may hang over by 0.13; nothing solid may leave the plot, tree crowns may.
- The player walks around at shoulder height and passes under the eaves: doors, signs, windows and roof edges are seen from 1 to 2.5 units away.

## A model

```python
from registry import asset
from kit import *

@asset("cafe", 2, 2, "shops", seed=7, colors=dict(roof="#8A5640"))
def cafe(k):
    ...
```

`id` as in `js/town/catalog.js` (several shapes of one thing: `busch`, `busch2`, `busch3`; fields: `feld-weizen` with one level per growth
stage). `colors` are the slots the player can repaint: `"wall"`, `"roof"`, `"door"`; use the slot name instead of a colour. Any slot or colour
may carry a factor: `"leaf*0.9"`.

The function runs three times: `k.lod` 0 near, 1 middle, 2 far (`k.near`, `k.far`). The kit already leaves small parts out, so mostly you write
the model once. Use `if k.near:` for things only seen close up.

**Colours are what the eye should see in even light.** Tinted surfaces (plaster, timber, planks, rooftile, shingle, painted, metal) take the colour
exactly; stonewall, ashlar, brick, cobble, paving, bark, straw, grass, soil, gravel, rock have their own colours: give them `"#FFFFFF"`
(or a light tint). Choose muted, natural colours; strong ones only for flowers, awnings and shutters.

### The kit in short

- Places: `with k.at(x, y, z, ry=...)`, `with k.on("+z", distance, middle)` to work on a wall (x along it, y up, z outwards).
- Body: `k.plinth(w, d, h)`, `k.wall(x0, x1, y0, y1, colour, [openings], surf=, gable=(middle, top, half width), ground=)`, `k.quoins`, `k.timber(p, q)`
  (half-timbering), `k.bare` (missing plaster), `k.gable`, `k.hip`, `k.dormer`, `k.chimney`.
- Openings, put into the list of a wall: `k.win(x, y, w, h, look, trim=, shutters=, box="red", bars=(2, 2), arch=)`, `k.door(x, y, w, h, colour, kind="panel" | "board", ...)`.
- Parts: `k.bar(p, q, w, h, colour, surf)` (beams, posts, boards: always better than `box` for long things), `k.box`, `k.plaque` (flat on a wall), `k.lathe` (turned),
  `k.tube` (pipes, branches, rails), `k.ball`, `k.rock`, `k.mesh` (any sculpted shape with soft normals), `k.patch` (paving).
- Things: `k.sign`, `k.bracketsign`, `k.awning`, `k.crate`, `k.heap`, `k.pot`, `k.bench`, `k.walllamp`, `k.flowerbox`, `k.plant`, `k.spray`, `k.tufts`, `k.seam` (weeds along the walls).
- Levels: `with k.level(2):` shows from level 2 on, `k.level(1, 1)` only at level 1. An upgrade must be seen from the street: an extension, a dormer, a sign, a terrace.
- Moving parts: `with k.part("fluegel", pivot):` then `k.anim("fluegel", "spin", "z", 0.5)`; kinds `spin`, `sway`, `bob`, and `free` (stands still until the game turns it, like the school bell). The leaf made by `k.door` is the part `door` already.
- `with k.having(moss=1.5, dirt=1, finish="varnish")`: more or less moss and dirt, another shine (`satin`, `varnish`, `glass`, `iron`, `zinc`, `brass`, `wet`).

Rubbed edges, dirt near the ground, rain streaks, moss, soft shadows in corners and the slight crookedness come from `build.py`; do not paint them. Never put a light direction into colours.

### Anchors and walls (needed by the game)

`k.anchor(kind, x, y, z, ry, ...)`, in the current place. `door` (made by `k.door`), `sign` (by `k.sign`), `smoke` (by `k.chimney`), `light` (by lamps),
`seat` (by benches). Set by hand: `work` (where the shopkeeper stands; at least one), `queue` (where a customer waits, in front of the shop, facing it: `ry=math.pi`), `shelf` (goods on show), `read` (where somebody stands to read a noticeboard, facing it).
In the game: `userData.anchors = { door: [{ p: [x, y, z], ry, lv, w, h, out }], ... }`; `lv` is the level from which it exists.

`k.block(x0, x1, z0, z1)`: nobody can walk through here (`userData.blocks`). `k.plinth` and `k.bench` do it themselves; add blocks for sheds, ovens, wells, counters, tree trunks.
Leave the way to the door, the queue and the seats free. Small things (pots, crates) need none.

## Budgets (triangles near / middle / far)

| | near | middle | far | file near + rest |
|---|---|---|---|---|
| building | 15,000 (at most 20,000) | 3,000 (at most 4,000) | 400 (at most 700) | 180 + 60 KB |
| tree | 5,000 | 1,200 | 150 | 50 + 20 KB |
| prop, bush, crop cell | 1,000 (at most 4,000) | 300 | 60 | 10 + 5 KB |

The whole picture may have 150 draw calls and 700,000 triangles with shadows. `python design/blender/run.py design/blender/town/count.py <id> 0` shows where the triangles of a model go.

## Making and looking

1. `sh design/blender/town/queue.sh design/blender/town/build.py <id> [<id> ...]` (also `group:<name>`, `all`, `index`). A building takes about 10 seconds. Exit code 75: not finished yet, see above;
   Start builds in the background and write on meanwhile.
2. The dev server runs at http://localhost:8765. Open `design/assets-test.html?bare=1&still=1&scene=new&id=<id>` in **your own** Browser tab and close the tab when you are not looking.
3. Pictures: start `node design/blender/town/saver.mjs design/shots` once (port 8791; if it already answers, use it). Then in the page: `await T.four("cafe", { level: 1 }, "town2-<name>-cafe.jpg")`
   gives four views: from the street at eye level, close to the door, from the side, and the build view, in the light of the game (`js/town/gfx.js`; `&gfx=0` in the address: a plain light). `T.look(px, py, pz, tx, ty, tz, fov)` with `T.shot(name)` for any other view, `T.street()` for the street scene.
4. Judge hard, at eye level first: would it pass in a good mobile game? No visible boxes, cones, cylinders or flat empty walls. Does each side of the house have something to look at? Is the silhouette uneven?
   Do things stand on the ground (plinth, weeds, paving) instead of ending on it? Then look at levels 2 and 3, lod `mid` and `far`, and hour 23 (`T.set("hour", 23)`).

## How it reaches the game

`js/town/assets3d.js` (lead only) loads `js/town/assets/town/index.json` and per model `<id>.bin` (middle and far) and `<id>.near.bin`. One material draws all solid parts from a texture array,
so a building costs one draw call (plus one for its shadow), one for leaves and one for cut-outs (railings, wheels). Use cut-outs only where real bars would cost too much.

Surfaces: `textures_layout.LAYERS`. Each surface is one height field in `materials.py`, from which colour, relief, roughness and crack shade are made
(`town-m-<name>.webp`, `town-r-<name>.webp`). **Photo surfaces can replace them without touching a model:** put a public-domain set into `cc0/<name>/`
(files with `color`/`diff`, `nor_gl`, `rough`, `ao` in their names; optional `crop.txt` with "x y size quarter-turns") and run `materials.py <name>`. The scale of a repeat, the number of boards or tiles
(`grid`) and whether it is tinted stay in `textures_layout.py`; the roof tiles lie exactly on their picture, so set `grid` to what the photo shows.

Nothing here depends on this computer except `art.py` (Inkscape) and `saver.mjs`; the finished sheets are stored, so a build elsewhere needs only Blender 5.3 and this folder.

## The supermarket (its own files; 2026-12-24)

- `models_supermarkt.py`: the model. `build_supermarkt.py` builds it into the folder `sm/` and touches nothing the app uses; `build.py supermarkt` builds it straight into the app like every other house (only after its installation, see design/life/supermarkt3d/hand/HOW.md).
- `interiors_supermarkt.py`: its four rooms (shelves, tills, fruit corner, cheese counter). The sheets "windows" and "shops" are full, so these rooms lie in the **lower half of the second sheet of boards** (`town-b2.webp`, y 512 to 1024) and its signs and posters in the free places of the upper half. How deep the rooms are is in `town-b2-d.webp` (512 x 256, only that lower half); `js/town/assets3d.js` knows it. A rule for every room with a counter: what lies just above the upper edge of a `card` must be plain, because the loader draws it out where the counter had hidden it. `python design/life/supermarkt3d/room_sim.py OUT.jpg kasse theke shops:0,0` shows any room from the side in seconds, without a browser.
- **After `art.py`** (it draws `town-b2.webp` anew, without all this) run `python design/blender/town/sm/sheet.py`. Free in the upper half now: only narrow strips (x 0 to 290, y 480 to 512; right of x 964 below y 208).
- `preview_supermarkt.py <id>:<level> ... street left back top night-street`: rough pictures of any model without the app and without a browser, about 3 minutes online (plain colours, signs of the second sheet only).
