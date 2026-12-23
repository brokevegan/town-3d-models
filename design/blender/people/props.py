# Town people: things to hold and to carry. HOW TO ADD ONE: @part("prop:basket"), fn(B, q) -> (mesh, options), like clothes.py.
# A prop is modelled in the hand's own space: origin = middle of the closed left fist, +y = along the fist towards the thumb,
# +z = away from the back of the hand, +x = towards the fingertips. options: meta=dict(hold="L" | "R" | "both", grip=how far the fingers close 0..1).
from core import *
from sdf import *
PARTS = {}
def part(*names):
    def deco(fn):
        for n in names: PARTS[n] = (lambda B, q, n=n: fn(B, q, n.split(":")[1])) if len(names) > 1 else fn; OWNER[n] = fn.__module__
        return fn
    return deco
