# People for the town: how to add hair, clothes, headgear, clips and things to hold

## News from the lead (newest first)

- **21:35, SKELETON DONE.** Shoulders, leg length, torso and hem are final; nothing in `core.py` (J, SH, UPPER, FORE, `up()`) moves any more.
  Please rebuild every file of yours once now (hats, shoes, bags, props that are worn). Real heights in body units: crotch 2.97, hips 3.38,
  waist 3.92, chest 4.25, shoulder joint 4.81 at .598 to the side, base of the neck 5.11, chin 5.20. A top ends below pattern height 3.26,
  because a top that covers `waist` hides the trousers above it. Hats and glasses: the head has not moved, only the hair under them will get smoother.
- **20:50, the skeleton is about to change once** (longer legs, narrower shoulders, shorter torso). A line "skeleton done" will appear here.
  - Will NOT move: the head and everything on it (`B.on_head`, `B.mark`, chin 5.20, crown 6.01: the faces are approved and frozen),
    the foot and the shoe coordinates, the hand, palm, fingers and grips, the length of the arm, all pattern heights.
  - Will move: the real heights of crotch, hips, waist, chest and shoulder, and how far out the shoulder sits. Bags, belts and straps: use
    `up(y)`, `SH` and `J` from core.py, never a number you measured, then they follow by themselves.
  - Everybody rebuilds their files once after "skeleton done", because clothes and hats are tied to points of the skin that may be chosen anew.
- Function names and arguments of the kits stay as they are.

Everybody in the town is put together at run time by `js/town/figure.js` from parts that these scripts build.
All designs are our own. The starting body is the free (CC0) MakeHuman base in `design/blender/src/body`; it is only a
dress form: people are always clothed, and the skin under clothes never reaches the app.

## Files

| file | what it holds | who edits it |
|---|---|---|
| `core.py`, `base.py`, `mh.py`, `head.py`, `body.py`, `rig.py`, `sdf.py`, `sheets.py`, `build.py`, `install.py`, `show.py`, `fit.py` | skeleton, body, face, fold and strand pictures, tools | lead only |
| `hair.py` | kit + examples `shoulder` (long), `side` (short) | new styles go to `hair_<yours>.py` |
| `clothes.py` | kit + examples `top:shirt`, `bottom:jeans`, `shoes:sneakers` | `clothes_<yours>.py` |
| `headgear.py` | kit + examples `hat:beanie`, `glasses:round` | `headgear_<yours>.py` |
| `clips.py` | kit + examples `idle`, `walk` | `clips_<yours>.py` |
| `props.py` | kit for things in the hand | `props_<yours>.py` |
| `out/` | results and caches, never edited | |

A file of your own starts with `from hair import *` (or `clothes`, `headgear`, `clips`, `props`) and then only defines new
parts. Several people can work at the same time, because everybody has their own file and their own output.
Part ids come from `js/cast2/parts.js`; `figure.js` falls back to a similar part while an id is missing.

## Build, install, look

    python design/blender/any.py --online design/blender/people/build.py hair_long
    python design/blender/people/install.py
    http://localhost:8765/design/figure-test.html?view=bust&look={"gender":"f","style":"wavy","hair":"#4A2A18"}

`any.py --online` runs on GitHub's machines (20 to 40 s, several jobs at once) and copies the result into `out/`.
Only `*.py` files are sent. The repository is public: no names of people, no e-mail, no folder of this computer in a script.
`install.py` joins all files of a family and copies them to `js/town/assets`.
If a job says "another helper is sending", run it again.

Test page: `view=one|face|bust|hands|feet|line|game`, `look=` a name or JSON, `clip=`, `mood=`, `hold=`, `level=0..3`,
`turn=` degrees, `t=` seconds (freezes), `ui=0`. Several pictures at once, in the page's console:

    await view3.sheet([{look:'Mia',view:'bust',turn:30},{look:{style:'wavy'},from:'Mia',view:'face',level:1}], {cols:2,to:'http://127.0.0.1:PORT/a.jpg'})

Look at every part from the front, side and back, on a woman, a man, a child, an old and a heavy person, at all four levels.

## Measures

Body units: the figure faces +z, x is ITS left, y is up. Feet 0, chin 5.20, crown 6.01. One unit is about 29 cm.

- Garments use **pattern heights**, the same number on every body: ankle .27, knee 1.64, crotch 2.84, waistband 3.46, waist 3.62,
  chest 4.30, armhole 4.30 to 4.72, foot of the neck 4.85. Along the arm: shoulder 0, elbow 1.10, wrist 2.02.
  `up(y)` gives the real height, `dn(y)` the pattern height.
- Head map `B.on_head(t, y, d)`: t = angle round the head (0 ahead, + = its left), y = 0 chin to 1 crown, d = distance off the skin.
  Ears lie at t 1.2 to 2.0, y .25 to .66. Landmarks: `B.mark["eyeL" | "bridge" | "earL" | "chin" | "crown"]`.
- `B.neck(t, h, off)`: h above the foot of the neck, for collars, scarves and necklaces.

Never type a point number or a measured position. Body shapes, face shapes and age move every part by themselves.

## Hair (example `side` and `shoulder` in hair.py)

    from hair import *
    @style("wavy")
    def wavy(H, q):
        ln = hairline(); H.under(ln, tone=.8); H.meta["noears"] = 1
        for i in range(24): H.card(H.drop(H.over(H.parting(.1, .25 - .02 * i), (1 + .09 * i, .5), .06), -.4, .06), .12, "wavy", 1.0)

1. `H.under(line)` is an opaque layer that hides the scalp, down to the hairline.
2. Locks are lines of points: `H.over` (from the parting over the head), `H.lay` (lying on the head; `stop=ln` near the ears),
   `H.drop` (hanging on, round neck and shoulders). `H.card(points, width, kind, tone)` lays a strip of painted strands on them.
   Kinds: straight, wavy, curly, coil, wisp, short (see `STRIPS` in sheets.py).
3. Three layers, lower ones darker and `fine=False`. The top layer decides the outline: many narrow cards, no single long ones.
4. `H.fringe(line, way)` ends the hair in single short hairs. Buns and tails get `reg="updo"` so that hats can drop them.
5. Levels 2 and 3 are made by themselves.

## Clothes (examples in clothes.py)

1. `cage(B, torso=[heights], neck=[(h, off)], arms=[distances], legs=[heights], off=…, aoff=…, loff=…, drape=…)` wraps cloth round the body.
2. `.subdiv()` at level 0, `B.lift(m, .018)` keeps it off the skin, `.hem()` gives the edges thickness. Then pockets, buttons, plackets.
3. `uv=cloth_uv`, `sheet=` a fold picture (torso, sleeve, trousers, jeans, jacket, jsleeve, skirt, knit),
   `meta=dict(hide=[skin zones it covers completely], covers=["waist"], mats={slot: [surface, roughness]})`.
   Surfaces: cotton, denim, wool, fleece, corduroy, canvas, leather come from photos; twill, knit, rib, suede, straw, quilt, wood are drawn.
4. Layers: top .055 off the body at the waist, jackets at least .03 more than the top, trousers under the hem of the top.
5. Shoes: `sole`, `upper`, `outline` loft the shoe from the edge of the sole to its opening. Trouser hems lie on the shoe, higher in front.

## Hats, glasses, beards (examples in headgear.py)

Hats sit `HAT` off the skull and carry `limit=limit_of(B, inner)`: the app presses any hairstyle into the hat. Glasses rest on
`bridge` and end at `earL`, with `meta=dict(nose=1)`. After every change run the check; it must report no failure:

    python design/blender/any.py --online design/blender/people/fit.py

It builds what it needs by itself, tries every hat, glasses and hairstyle on 108 heads and prints a "why" line for each fault.
`spectacles(..., lens="slot")` adds tinted lenses (sunglasses); clear lenses are left out, they only cost time.
`Hair.clear()` keeps cards out of the skin; use it for sideburns and short hair.

## Clips (examples in clips.py)

`@clip("name", seconds, fps=…, loop=True)` on a function of 0..1 that returns goals for `rig.solve`: hips, spine, chest, head, wrists, feet.
Hips lead, chest and head follow a little later. Loops must close: the build prints the step at the seam (under 2 degrees for quiet clips)
and by how much legs are too short (must be 0). Walking clips give `v`, the speed at which the feet do not slide.

**Calm walking (a wish of the user, fixed rule).** One full cycle is two steps. Go further with a longer, softer stride, not with more steps:

| clip | steps a second | one cycle |
|---|---|---|
| `walk` | 1.7 to 1.9 | 1.05 to 1.18 s |
| `walk_calm` | 1.4 to 1.5 | 1.33 to 1.43 s |
| `walk_bouncy` | at most 2.0 | at least 1.0 s |
| hurry | at most 2.4 | at least 0.84 s |
| `run` | at most 2.9 | at least 0.69 s |

The arms swing in the same calm rhythm; head and body do not bob quickly. figure.js never plays a walk faster than 2.1 steps a second:
who has to get ahead faster takes longer strides, and after that runs.

## Budgets (triangles at level 0 / 1 / 2 / 3)

| part | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| hair | 7000 | 1100 | 340 | 110 |
| top or jacket | 3600 | 1000 | 360 | 200 |
| trousers, skirt | 2100 | 620 | 260 | 110 |
| shoes | 3000 | 840 | 260 | 170 |
| hat | 1200 | 550 | 180 | 90 |
| glasses | 1200 | 400 | 180 | 140 |

All people files together stay under 8 MB.

## Before you say a part is done

- No box, ball or tube to be seen; edges have thickness; nothing pokes through in idle, walk and sit.
- It is recognisable from 6 metres at level 2 and has the same outline there.
- `fit.py` without failures for anything worn on the head.
- Original: no outfit, emblem or face from an existing game or brand. German words in pictures need an English gloss in the app.
