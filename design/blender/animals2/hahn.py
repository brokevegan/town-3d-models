# The rooster („der Hahn“): the hen's body with a longer neck, a big comb, spurs and a tail of sickle feathers (see huhn.py).
import os
ROOSTER = True
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "huhn.py"), encoding="utf-8").read(), "huhn.py", "exec"))
