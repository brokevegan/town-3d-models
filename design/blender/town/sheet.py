"""Contact sheet of texture files as one PNG in work/ (for looking at them).  -- out.png file1 file2 ..."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paint import *
a = sys.argv[sys.argv.index("--") + 1:]; bg = np.array([.35, .5, .4])
rows = []
for f in a[1:]:
    p = load(f if os.path.isabs(f) else os.path.join(OUT, f)); rows.append(p[..., :3] * p[..., 3:] + bg * (1 - p[..., 3:]))
h = max(r.shape[0] for r in rows); rows = [np.pad(r, ((0, h - r.shape[0]), (0, 8), (0, 0))) for r in rows]
save(a[0], np.concatenate(rows, 1))
