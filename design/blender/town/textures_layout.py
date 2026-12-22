"""The surfaces of the town: number in the texture array (js/town/assets3d.js), size of one repeat in units (1 unit = 2.6 m).
hi: size of the relief picture (512 where fine relief does not matter, 1024 where the player stands close).
tint: the picture is kept pale and even, the model gives the colour (see kit.py, colour slots). grid: tiles or boards across and down.
cc0: words to find a downloaded photo set in design/blender/town/cc0/<name>/ (see README.md); without one the surface is computed."""
# Photo surfaces (public domain, see ../src/SOURCES.md): folder name in ../src/ph/, part of the picture (x, y, size), quarter turns, brightness, how much of
# the photo's own colour stays (1: all). A folder cc0/<name>/ wins over this list. A surface that is not here is computed in materials.py.
PHOTOS = {
    "plaster": ("painted_plaster_wall", 0, 0, 1, 0, 1, 1), "timber": ("rough_wood", 0, 0, 1, 1, 1, .8), "stonewall": ("rustic_stone_wall_02", 0, 0, 1, 0, 1.15, .75),
    "brick": ("red_brick_03", 0, 0, 1, 0, 1.25, .95), "cobble": ("cobblestone_floor_04", 0, 0, 1, 0, .95, .8), "bark": ("bark_brown_02", 0, 0, 1, 0, 1.05, .7), "soil": ("brown_mud_02", 0, 0, 1, 0, 1.25, 1),
    "gravel": ("ganges_river_pebbles", 0, 0, 1, 0, 1.1, .7), "rock": ("mossy_rock", 0, 0, 1, 0, 1.1, .8), "straw": ("thatch_roof_angled", 0, 0, 1, 0, 1.8, .6)}
LAYERS = {n: dict(i=i, size=s, **o) for i, (n, s, o) in enumerate([
    ("plaster", 1.0, dict(tint=1)), ("timber", .70, dict(tint=1)), ("planks", .80, dict(tint=1, grid=(1, 12))), ("rooftile", 1.0, dict(tint=1, hi=1024, grid=(12, 12))),
    ("shingle", 1.0, dict(tint=1, grid=(12, 10))), ("stonewall", 1.0, dict(hi=1024)), ("ashlar", 1.0, {}), ("brick", .72, dict(grid=(7, 20))),
    ("cobble", 1.0, dict(hi=1024, grid=(14, 14))), ("paving", 1.0, {}), ("bark", .55, {}), ("painted", .60, dict(tint=1)),
    ("metal", .50, dict(tint=1)), ("straw", .60, {}), ("grass", .75, {}), ("soil", 1.0, {}),
    ("gravel", 1.0, {}), ("rock", .90, {}), ("art", 1.0, dict(drawn=1)), ("windows", 1.0, dict(drawn=1)), ("shops", 1.0, dict(drawn=1))])}
