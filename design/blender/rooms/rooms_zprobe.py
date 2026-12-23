from rkit import *
@piece("couchtisch", "wohnzimmer", at=(.15, 0, -.13, 0))
def couchtisch(k):
    k.board(.52, .026, .34, WALNUT, 0, .209, 0, b=.008)
    for sx in (-1, 1):
        for sz in (-1, 1): k.leg(sx * .22, sz * .13, .209, WALNUT, .015, lean=(sx * .012, sz * .010))
    k.mug(.10, .235, .05)
@piece("teppich", "wohnzimmer", at=(.25, 0, -.18, 0), flat=True)
def teppich(k):
    with k.having(flat=1, solid=False, finish="pile"):
        with k.at(0, .008, 0, rx=-math.pi / 2):
            for sx in (-1, 1):
                for sy in (-1, 1): k.pic(sx * .3125, 0 if sy > 0 else -.425, .625, .425, "rug", crop=(0 if sx < 0 else 1, 0 if sy > 0 else 1, 1 if sx < 0 else 0, 1 if sy > 0 else 0))
