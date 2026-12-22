# Town 3D models

Scripts that build original low-polygon models for a small town game with Blender, and the free source material they use.
A file in `jobs/` starts a build; the results are kept on the branch `results`.

The scripts and the finished models are original work. The free source material is public domain (CC0) and not stored here:
`ci/sources.py` fetches it from Poly Haven and from the MakeHuman add-on on extensions.blender.org and checks every file
(list and checksums in `ci/sources.json`). Only data files of the add-on are used, none of its program code.
