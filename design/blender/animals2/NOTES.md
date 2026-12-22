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
