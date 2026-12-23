"""The surfaces of the town: number in the texture array (js/town/assets3d.js), size of one repeat in units (1 unit = 2.6 m).
hi: size of the relief picture (512 where fine relief does not matter, 1024 where the player stands close).
half: the colour picture has 512 points, not 1024 (it repeats often, or is soft).
tint: the picture is kept pale and even, the model gives the colour (see kit.py, colour slots). grid: tiles or boards across and down.
cc0: words to find a downloaded photo set in design/blender/town/cc0/<name>/ (see README.md); without one the surface is computed."""
# Photo surfaces (public domain, see ../src/SOURCES.md): folder name in ../src/ph/, part of the picture (x, y, size), quarter turns, brightness of red,
# green and blue, how much of the photo's own colour stays (1: all), strength of the relief. A folder cc0/<name>/ wins over this list. A surface that
# is not here is computed in materials.py (compared side by side: straw, planks, shingles, roof tiles and dressed stone look better or fit the models better).
PHOTOS = {
    "plaster": ("painted_plaster_wall", 0, 0, 1, 0, (1, 1, 1), 1, 1.7), "timber": ("rough_wood", 0, 0, 1, 1, (1, 1, 1), .8, 1), "stonewall": ("rustic_stone_wall_02", 0, 0, 1, 0, (1.12, 1.12, 1.12), .75, 1),
    "brick": ("red_brick_03", 0, 0, 1, 0, (1.42, 1.17, 1.02), .95, 1), "cobble": ("cobblestone_floor_04", 0, 0, 1, 0, (.95, .95, .95), .8, 1), "bark": ("bark_brown_02", 0, 0, 1, 0, (1.05, 1.05, 1.05), .7, 1),
    "soil": ("brown_mud_02", 0, 0, 1, 0, (1.22, 1.02, .84), 1, 1.2), "gravel": ("ganges_river_pebbles", 0, 0, 1, 0, (1.20, 1.13, 1.0), .5, 1), "rock": ("mossy_rock", 0, 0, 1, 0, (1.1, 1.1, 1.1), .8, 1), "grass": ("leafy_grass", 0, 0, 1, 0, (.80, .98, .66), .8, 1)}
LAYERS = {n: dict(i=i, size=s, **o) for i, (n, s, o) in enumerate([
    ("plaster", 1.0, dict(tint=1)), ("timber", .70, dict(tint=1)), ("planks", .80, dict(tint=1, grid=(1, 12))), ("rooftile", 1.0, dict(tint=1, grid=(12, 12))),
    ("shingle", 1.0, dict(tint=1, grid=(12, 10))), ("stonewall", 1.0, {}), ("ashlar", 1.0, {}), ("brick", .50, dict(half=1, grid=(5, 12))),
    ("cobble", 1.0, dict(grid=(14, 14))), ("paving", 1.0, {}), ("bark", .55, dict(half=1)), ("painted", .60, dict(half=1, tint=1)),
    ("metal", .50, dict(half=1, tint=1)), ("straw", .60, dict(half=1)), ("grass", .75, dict(half=1)), ("soil", 1.0, dict(half=1)),
    ("gravel", .55, dict(half=1)), ("rock", .90, {}), ("art", 1.0, dict(drawn=1)), ("windows", 1.0, dict(drawn=1)), ("shops", 1.0, dict(drawn=1)), ("boards", 1.0, dict(drawn=1))])}
