"""The surfaces of the town: number in the texture array (js/town/assets3d.js), size of one repeat in units (1 unit = 2.6 m).
hi: size of the relief picture (512 where fine relief does not matter, 1024 where the player stands close).
tint: the picture is kept pale and even, the model gives the colour (see kit.py, colour slots). grid: tiles or boards across and down.
cc0: words to find a downloaded photo set in design/blender/town/cc0/<name>/ (see README.md); without one the surface is computed."""
LAYERS = {n: dict(i=i, size=s, **o) for i, (n, s, o) in enumerate([
    ("plaster", 1.0, dict(tint=1)), ("timber", .70, dict(tint=1)), ("planks", .80, dict(tint=1, grid=(1, 12))), ("rooftile", 1.0, dict(tint=1, hi=1024, grid=(12, 12))),
    ("shingle", 1.0, dict(tint=1, grid=(12, 10))), ("stonewall", 1.0, dict(hi=1024)), ("ashlar", 1.0, {}), ("brick", .72, dict(grid=(7, 20))),
    ("cobble", 1.0, dict(hi=1024, grid=(14, 14))), ("paving", 1.0, {}), ("bark", .55, {}), ("painted", .60, dict(tint=1)),
    ("metal", .50, dict(tint=1)), ("straw", .60, {}), ("grass", .75, {}), ("soil", 1.0, {}),
    ("gravel", 1.0, {}), ("rock", .90, {}), ("art", 1.0, dict(drawn=1)), ("windows", 1.0, dict(drawn=1)), ("shops", 1.0, dict(drawn=1))])}
