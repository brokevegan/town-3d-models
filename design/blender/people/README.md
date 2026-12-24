# People for the town: how to add hair, clothes, headgear, clips and things to hold

## News from the lead (newest first)

- **23 December 02:35, ART DIRECTOR, for the designers and above all for the second artists (critics).** Seen in people2-haut-haar.jpg, people2-baerte.jpg and the first people3 sheets:
  - The player sees people from BEHIND most of the time, at levels 0 and 1. Judge every hairstyle, top, jacket and bottom from behind first.
  - Long hair at level 1 has a step: the cap ends like a bowl over the lower strands (example `shoulder`). Level 1 must have the same outline and the same flow from crown to tips as level 0. Whoever makes the long styles repairs this for `shoulder` too, with a style of the same id in hair_long.py.
  - Short hair at levels 2 and 3 looks like folded paper from behind: fewer, larger, softer shapes.
  - Clips that bow the head or the back (sit, read, pick_up, harvest, pet, sad): try them with the beards long, wild and braided, and with a scarf: nothing may go through the chest.
  - Beards are untested with hoodies, turtlenecks, scarves and straps: try them when you make those.
  - Hats and glasses are approved as they sit now. The arms of the glasses must stay visible in front of short hair and go under long hair.
- **23 December 02:30, beards, stubble, skin, nape.** No kit and no measure has changed, nobody has to rebuild anything. What you will notice in the test page:
  - Hair at levels 2 and 3 is now as bright as at 0 and 1. The light flecks at the crown are gone: where the closed volume (`reg="under"`) meets in
    one point, figure.js lifts its picture height v to at least .41, because below about .25 the painted strands stand apart and the scalp shows. Between
    other sheets (partings, hairline) nothing is lifted: a volume that must be tight starts at v .30 or more, a soft edge at v 0.
  - Beards exist (see "Beards" below); hats, glasses, collars and scarves can be tried on with them.
  - Things to hold load a few seconds after the start or when somebody first holds one. In a test: `await loadProps()` (the test page does it by itself).
- **23 December 01:36, KITS FROZEN: hair, tops, outer layers, bottoms and movements can start.** Shoulders, sleeves, stance, leg length, hem,
  calm walk and hair edges are done. Read "What must not change" and "Who makes what" below. What is new since the last news:
  - Hair has a new kit: `H.cap` (closed smooth volume, makes the outline), `H.curtain` (its long-hair part), `H.edge` (locks out of the hairline).
    `H.under` and `H.fringe` no longer exist. `lift` counts from the volume, not from the skin.
  - Clothes: `m.relax(4, .5, where)` smooths the pinch where neck, shoulder and armpit meet (see `shirt`). A top with `covers=["waist"]` hides
    the trousers above pattern height 3.15, so it must reach down to 3.00.
  - The edge between face and neck is closed for every body; the head for people far away is a new clean net. No rebuild needed for either.
  - `fit.py` measures brimmed hats, hood and hijab at the head and no longer at the edge of the brim, and long hair only above the ears.
- **21:35, SKELETON DONE.** Shoulders, leg length, torso and hem are final; nothing in `core.py` (J, SH, UPPER, FORE, `up()`) moves any more.
  Please rebuild every file of yours once now (hats, shoes, bags, props that are worn). Real heights in body units: crotch 2.97, hips 3.38,
  waist 3.92, chest 4.25, shoulder joint 4.81 at .598 to the side, base of the neck 5.11, chin 5.20. A top ends below pattern height 3.15,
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
`install.py` joins all files of a family and copies them to `js/town/assets`, good for looking at a new part in the test page. `install.py clothes hair` does only these families. It stops when a calm stand (`rest_…`, `clips_rest.py`) is missing in `out/`.
**When you are done, and before every release: `python design/people59/pack.py`** (one minute; `--dry` tries it without changing the app). It installs all families, makes the files small (11.8 -> 7 MB), makes the small first files of a first visit out of them and writes the list in `sw.js`. After `install.py` alone the app works, but its files are large and the first visit still shows the parts as they were.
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
        ln = hairline(); lo = hairline(burn=.12, ear=.10, back=.02); H.meta["noears"] = 1
        H.cap(ln, lambda t, ph: .040, body=lambda t: lerp(ln(t), lo(t), smooth(.80, 1.05, abs(wrap(t)))))
        H.curtain(lambda t: -.20, .046)
        for sd in (1, -1):
            for i in range(14):
                k = i / 13; P = H.over(H.parting(.15 * (1 - k), lerp(.262, -.17, k)), (sd * lerp(1.03, 3.2, k), .60), .006)
                H.card(H.drop(P, -.20, .055, curl=.035), .12, "wavy", 1.0)
        H.edge(ln, lambda t: (.6, .25, -.1), a=.74, n=24)

1. **The volume makes the outline.** `H.cap(line, lift)` is one closed, smooth shape from the crown to the hairline; `lift` is its height off the
   skull (.02 at the sides of short hair, .03 to .05 on top; a function of `(t, ph)` gives a quiff, a flat top, a crown).
   `H.curtain(end, lift, front=...)` goes on from it for long hair, round the back and beside the face.
2. **Locks lie on the volume** and only give it strands, a direction and soft ends. Lift .003 to .014, roots at -.010 (they come out without an edge):
   `H.over` (from the parting over the head), `H.lay` (short hair; `stop=` near the ears), `H.drop` (hangs on round neck and shoulders).
   `H.card(points, width, kind, tone)` puts painted strands on them. Kinds: straight, wavy, curly, coil, wisp, short (`STRIPS` in sheets.py).
3. **Few wide locks look better than many thin ones:** .09 to .13 wide, never thinner than half of that at the tip. Two layers are enough: lower one
   tone .92 and `fine=False`, upper one 1.0. No single hair may leave the outline; no light tile may show between two locks.
4. `H.edge(line, way)` ends the hair at forehead and temples. The hairline is frozen; `hairline(burn=…, ear=…, back=…)` may only change behind the temples.
5. Curls and coils: give the volume itself soft bumps through `lift(t, ph)`, then coil cards on it. Never one ball per curl.
6. Buns, tails and puffs that a hat must remove get `reg="updo"`. Hair over the ears sets `H.meta["noears"] = 1`.
7. `fn` is called for level 0 and 1 only (use fewer, wider cards at q 1); levels 2 and 3 are made by themselves.

## Clothes (examples in clothes.py)

1. `cage(B, torso=[heights], neck=[(h, off)], arms=[distances], legs=[heights], off=…, aoff=…, loff=…, drape=…)` wraps cloth round the body.
   Tops: lowest ring 3.00 (hem), highest 4.72, armhole rings 4.30 / 4.52 / 4.72; arms .05 to 1.93 for long sleeves, to about .62 for short ones.
2. `.subdiv()` at level 0, `B.lift(m, .018)` keeps it off the skin, `.hem()` gives the edges thickness. Then pockets, buttons, plackets.
3. `uv=cloth_uv`, `sheet=` a fold picture (torso, sleeve, trousers, jeans, jacket, jsleeve, skirt, knit),
   `meta=dict(hide=[skin zones it covers completely], covers=["waist"], mats={slot: [surface, roughness]})`.
   Surfaces: cotton, denim, wool, fleece, corduroy, canvas, leather come from photos; twill, knit, rib, suede, straw, quilt, wood are drawn.
4. Layers (distance off the body): trousers .024, top .080 at the hem, .056 at the waist, .022 at the chest, sleeve .012 to .034. A jacket or apron lies at
   least .03 further out than the shirt at every height and also covers its hem: .11 at the hem, .09 at the waist, .055 at the chest, sleeve .045 to .065.
   At levels 2 and 3 add another .03 (large triangles cut corners). `hide=` only zones that are covered completely:
   chest, belly, hips, uparmA, uparmB, forearmA, forearmB, collar, thighA, thighB, shinA, shinB. `covers=["waist"]` hides trousers above 3.15. On a bottom `covers` works on the SHOES: `"leg"` (all long trousers) takes away the shaft and sock above .46, `"under"` (also the leggings) the bare calf that boots and wellies bring with them at levels 2 and 3. Chinos, joggers and leggings bring the bare ankle below their hem themselves (`shin`) and hide the skin of the whole leg.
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

## What must not change

- `core.py`, `base.py`, `mh.py`, `head.py`, `rig.py`, `build.py` and `js/town/figure.js` belong to the lead: skeleton, joints, pattern heights, skin weights, head shape,
  eye size, nose, mouth, hairline at the forehead, stance, the `walk` clip, hats and glasses positions. Something missing in a kit? Write one line to the lead.
- Names are fixed: `style:`, `top:`, `jacket:`, `bottom:`, `beard:`, `moustache:`, `neck:`, `necklace:`, `earrings:`, `hairAcc:`, clips by their plain name.
  The id is exactly the one in `js/cast2/parts.js`. A missing id shows a relative until it exists, so half a file never breaks the game.
- Colour slots (never a fixed colour for what the player can choose): hair; top, top2, button; jacket, jacket2; bottom, bottom2; acc; neck; metal; plus the
  fixed ones in `SLOT_COL` of figure.js.
- Joints of the plain body: hips 3.38, chest 4.07, neck 5.11, head 5.44, shoulder .598 / 4.81, elbow 1.212 / 4.19, wrist 1.821 / 3.58 (arms rest 45 degrees out),
  hip joint .361 / 3.35, knee 1.85, ankle .25. Always write `J["armL"]`, `up(3.46)`, never the number.

## Who makes what

| file | ids |
|---|---|
| `hair_short.py` | short crop buzz fade slick quiff spiky messy undercut mullet receding ring pixie |
| `hair_long.py` | curtain bangs bob bluntbob wavy long longbangs sweptlong halfup pony highpony bun messybun bunlow manbun spacebuns braid braids crownbraid pigtails |
| `hair_coils.py` | curly coily afro hightop twists locs longlocs longcurly boxbraids cornrows puffs perm |
| `clothes_tops.py` | tee longsleeve polo henley scoop boat tank turtle hoodie sweater cable blouse ruffle peter shirt_rolled shirt_open mandarin jersey raglan wrap dress sundress tunic chef scrubs |
| `clothes_outer.py` | the 19 jackets, aprons and coats; neck: scarf knitscarf neckerchief bowtie tie lanyard stethoscope headphones_neck shawl whistle tape |
| `clothes_bottoms.py` | trousers chinos shorts cargo leggings joggers wide skirt longskirt pleated culottes overalls pinafore |
| `clips_moves.py` | run (first), walk_calm walk_bouncy wave talk listen think cheer sad sit dance point |
| `clips_rest.py` | the calm stands and their small movements: rest_calm rest_shy rest_proud rest_playful rest_cool rest_dreamy … (they replace the former idle_calm …) |
| `clips_work.py` | carry pick_up give harvest sow water hammer saw bake stir sweep paint fish read write phone |

Jewellery, hair clips and headbands (`earrings:`, `necklace:`, `hairAcc:`) go to whoever has finished the hats.
Beards and moustaches come from the lead (`beards.py`, see "Beards"): they have to move with the mouth.

## Beards (beards.py, by the lead)

- Levels 0 and 1: every point hangs on three points of the face net, so a beard follows smile, laugh and speech and every face shape. It is a mesh of its own
  (one more draw call for a bearded person) and uses the hair picture. Levels 2 and 3: a still shape inside the body mesh.
- `short full long wild braided circle` bring a moustache of their own (`moustache:_trim` and so on) unless the look names one; `goatee chinstrap chops` do not.
- Under a beard the skin is painted in its colour with single short hairs at the edge (`area`, `PAINT`); stubble uses the area of the short beard.
- On a bald head a beard ends lower and thins out beside the ear.
- `python beards.py near [names]` builds only levels 0 and 1, without Blender, in about 40 s, and prints how much of the mouth each beard hides
  (six moods, three directions; limits by eye: of the mouth line at most a third, never the whole lower lip). All levels: `any.py --online … beards.py`, then `install.py`.

## Budgets (triangles at level 0 / 1 / 2 / 3)

| part | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| hair | 7000 | 1100 | 340 | 110 |
| top or jacket | 3600 | 1000 | 360 | 200 |
| trousers, skirt | 2100 | 620 | 260 | 110 |
| shoes | 3000 | 840 | 260 | 170 |
| hat | 1200 | 550 | 180 | 90 |
| glasses | 1200 | 400 | 180 | 140 |

Beard with its moustache 2000 / 450 / 240 / 45, scarf or tie 600 / 250 / 80 / 0. File size (packed): about 45 kB for a hairstyle, 40 kB for a top or jacket, 25 kB for a bottom, 6 kB for a clip.
All people files together stay under 8 MB; a whole group (all long hair, all tops) should stay under 1 MB. Things of the same cut share one function
with options (`@part("top:tee", "top:scoop", …)` hands the id over as third argument).

## Test one piece

    python design/blender/any.py --online design/blender/people/build.py hair_long          (all of your file, 30 to 60 s)
    python design/blender/people/install.py                                                  (only when the job ended with "exit code 0")
    http://localhost:8765/design/figure-test.html?view=bust&look={"gender":"f","style":"wavy"}&ui=0&level=0&t=0

Then one sheet: front, side and back of a woman, a man, a child and an old heavy person at level 0, and the same at levels 1 to 3 (`view3.sheet`, above).
Movements: `view=one&clip=run` from the side and from the front; the build prints seam, leg length and foot speed.

## Before you say a part is done

- No box, ball or tube to be seen; edges have thickness; nothing pokes through in idle, walk and sit.
- It is recognisable from 6 metres at level 2 and has the same outline there.
- `fit.py` without failures for anything worn on the head.
- Original: no outfit, emblem or face from an existing game or brand. German words in pictures need an English gloss in the app.
