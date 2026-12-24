"""Builds the supermarket into a folder of its own (design/blender/town/supermarkt/) and touches nothing the app uses.
  python design/blender/any.py --online design/blender/town/build_supermarkt.py [supermarkt]
To build it straight into the app instead, like every other house:  ... build.py supermarkt"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build, registry
if __name__ == "__main__":
    try:
        build.OUT = build.HEADS = os.path.join(build.HERE, "supermarkt"); os.makedirs(build.OUT, exist_ok=True); import models_supermarkt
        for i in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []) or ["supermarkt"]: build.build(registry.ASSETS[i])
    except Exception:
        import traceback; traceback.print_exc(); sys.exit(1)
