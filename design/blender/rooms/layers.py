"""The surfaces of the rooms: names, size of one repeat in room units (1 unit = 2.1 m), and which pictures belong together.
INSIDE: 16 surfaces for everything inside the house, 512 x 512 each, all in js/town/assets/rooms/rooms-m.webp (colour) and rooms-h.webp (height).
GARDEN: the town's own pictures (js/town/assets/town-m-*.webp), so the garden costs no new download, plus three cloths from INSIDE.
FLOORS: one large picture each (1024 x 1024), only the chosen floor is loaded.
tint: the picture is pale and even, the model gives the colour. Without tint the surface has its own colour: use "#FFFFFF"."""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__))
INSIDE = {n: dict(i=i, size=s, **o) for i, (n, s, o) in enumerate([
    ("painted", .50, dict(tint=1, rough=.52)),    # lacquer, enamel, china, plastic: almost even
    ("timber", .60, dict(tint=1, rough=.55)),     # planed furniture wood; the grain runs along u (k.bar and k.board do that by themselves)
    ("metal", .30, dict(tint=1, rough=.42)),      # brushed metal
    ("plaster", .60, dict(tint=1, rough=.92)),    # wall paint laid on with a roller
    ("linen", .34, dict(tint=1, rough=.92)),      # coarse linen: sofas, cushions, curtains
    ("wool", .16, dict(tint=1, rough=.96)),       # thick hand knitting: throws, jumpers
    ("corduroy", .22, dict(tint=1, rough=.90)),   # ribs run along v
    ("tweed", .30, dict(tint=1, rough=.94)),      # wool herringbone: cushions, armchairs
    ("leather", .34, dict(tint=1, rough=.50)),
    ("pile", .22, dict(tint=1, rough=1.0)),       # cut pile: rugs, towels, bath mats, plush
    ("walltile", .60, dict(tint=1, rough=.16)),   # glazed tiles, 8 across and down (one tile = .075); give v a start on a joint: k.tiles does
    ("wicker", .14, dict(tint=1, rough=.80)),     # basket weave
    ("paper", .10, dict(tint=1, rough=.90)),      # edges of book pages; lines run along u
    ("stone", .60, dict(tint=1, rough=.30)),      # speckled worktop stone
    ("jersey", .30, dict(tint=1, rough=.94)),     # smooth cotton: bed linen, shirts
    ("clay", .40, dict(tint=1, rough=.86))])}     # flower pots, earthenware, bread
GARDEN = {n: dict(i=i, size=s, **o) for i, (n, s, o) in enumerate([
    ("painted", .60, dict(tint=1)), ("timber", .70, dict(tint=1)), ("metal", .50, dict(tint=1)), ("plaster", 1.0, dict(tint=1)), ("planks", .80, dict(tint=1, grid=(1, 12))), ("rooftile", 1.0, dict(tint=1, grid=(12, 12))),
    ("stonewall", 1.0, {}), ("ashlar", 1.0, {}), ("paving", 1.0, {}), ("bark", .55, {}), ("grass", .75, {}), ("soil", 1.0, {}), ("gravel", .55, {}),
    ("linen", .34, dict(tint=1, inside=1)), ("wool", .16, dict(tint=1, inside=1)), ("wicker", .14, dict(tint=1, inside=1))])}
FLOORS = {"holz": dict(size=1.2, rough=.42), "parkett": dict(size=1.0, rough=.34), "fliesen": dict(size=1.0, rough=.20), "teppich": dict(size=.6, rough=1.0), "stein": dict(size=1.2, rough=.34)}
SETS = {"inside": INSIDE, "garden": GARDEN}
ART = {n: tuple(c) for n, c in json.load(open(os.path.join(HERE, "art.json"), encoding="utf-8"))["cells"].items()}
ART_SIZE = tuple(json.load(open(os.path.join(HERE, "art.json"), encoding="utf-8"))["size"])
