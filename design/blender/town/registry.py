"""The list of models. A model:  @asset(id, w, d, group, colors={...})  def make(k): ...     (k: kit.Kit)
id: the name in js/town/catalog.js; w, d: cells it covers; group: which designer looks after it; colors: what the slots "wall", "roof",
"door", "leaf" look like when the player has not chosen; reach: how far soft shadows reach; ground: False for things that hang."""
ASSETS = {}
def asset(id, w=1, d=1, group="core", seed=None, colors=None, reach=.42, ground=True, kind="building"):
    def reg(fn): ASSETS[id] = dict(id=id, w=w, d=d, group=group, seed=seed if seed is not None else sum(map(ord, id)) % 97 + 1, colors=colors, reach=reach, ground=ground, kind=kind, fn=fn); return fn
    return reg
