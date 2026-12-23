# Notes from the lead (2026-12-22, 5:20 PM). Whoever works on, reviews or improves the animals: read this first

**The user saw the dog and wrote: "the dogs have weird saggy butts, please fix this".** Done for the dog (hund.py): the egg-shaped muscle behind the
thigh is now one tapered muscle from the seat bone to the hock, the pale long coat there is gone, the toes are closer. Keep it that way.

Still to do, the same fault on others:
- **reh**: in the side view the rump ends in a bag behind the thigh, below the white patch; the thigh itself is missing as a muscle. The leg must grow out of the croup.
- **katze**: the rump overhangs the hind leg with a sharp step; the thigh must cover it. Its farthest version (last picture of the sheet) is torn into pieces.
- **kuh, schaf, kaninchen, eichhoernchen**: check from the side, from behind and three-quarter, standing, walking and sitting.
Test: the outline from the root of the tail to the hock is one clean, slightly curved line in every pose; nothing hangs.

**Builds no longer wait for the laptop:** `python design/blender/any.py design/blender/animals2/build.py <kind>` runs here if nobody is waiting, otherwise
online (several kinds at once, about 2 minutes; work/<kind>.npz and .png are copied back by themselves). `pack.py` stays on the laptop, it needs work/.


# State after the second round (2026-12-22, evening)

Done: the rumps of deer, cat, cow, sheep, rabbit and squirrel; the far cat is whole; new tails (squirrel, dog, rabbit, cow, hen, rooster); format "ANM2" (animal.js refuses the old one).
- Levels: near 6.8-9.7k, middle 2.3-2.9k, far about 0.3k triangles. The coat pattern is a picture (fields in layers), never per point.
- `cast` hair cards also throw a shadow; `s.detail` steers where triangles go (below 0: hidden under hair), `s.far` adds weight on the far level only.
- Closed lids: fur from a plain patch (`lid_patch`), coat colour from the skin just above the eye (animal.js, `mesh()`).
- `pack.py try` writes to work/try/ (test page: ?base=/design/blender/animals2/work/try/), without argument to js/town/assets/.
- run.py and any.py send jobs to a public GitHub repository when memory is short. BLENDER_HERE=1 keeps them on this laptop.
