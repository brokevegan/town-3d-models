# Town people, part 4: posing. A pose is written as goals (where the hips, wrists and ankles are, how the back and head
# turn); two-bone inverse kinematics finds the joint turns. All bones have the identity as their rest frame, so a
# local turn is simply parent^T * global.
from core import *

def rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def eul(v): return ry(v[1]) @ rx(v[0]) @ rz(v[2])  # (nod, turn, tilt)
def axis(n, a):
    x, y, z = unit(np.array(n, float)); c, s = math.cos(a), math.sin(a); t = 1 - c
    return np.array([[t * x * x + c, t * x * y - s * z, t * x * z + s * y], [t * x * y + s * z, t * y * y + c, t * y * z - s * x], [t * x * z - s * y, t * y * z + s * x, t * z * z + c]])
def quat(R):
    t = np.trace(R)
    if t > 0: s = math.sqrt(t + 1) * 2; q = [(R[2, 1] - R[1, 2]) / s, (R[0, 2] - R[2, 0]) / s, (R[1, 0] - R[0, 1]) / s, s / 4]
    else:
        i = int(np.argmax(np.diag(R))); j, k = (i + 1) % 3, (i + 2) % 3; s = math.sqrt(max(1e-12, 1 + R[i, i] - R[j, j] - R[k, k])) * 2
        q = [0, 0, 0, (R[k, j] - R[j, k]) / s]; q[i] = s / 4; q[j] = (R[j, i] + R[i, j]) / s; q[k] = (R[k, i] + R[i, k]) / s
    q = np.array(q); return q / np.linalg.norm(q)
def frame(d, h): d = unit(d); h = unit(h - d * np.dot(h, d)); return np.column_stack([d, h, np.cross(d, h)])

MX = np.diag([-1.0, 1, 1])
HAND_N = unit(V3(1, 1, 0))          # the back of the left hand in the rest pose
ARM_H = unit(V3(-1, -1, 0))         # the elbow's hinge in the rest pose
LU, LF = J["shinL"] - J["legL"], J["footL"] - J["shinL"]
REST = {"hips": (0, 0, 0), "hipsR": (0, 0, 0), "spine": (0, 0, 0), "chest": (0, 0, 0), "neck": (0, 0, 0), "head": (0, 0, 0), "tail": (0, 0, 0)}

def two_bone(S, T, a, b, pole):
    d = T - S; L = np.linalg.norm(d); D = min(max(L, abs(a - b) + .02), (a + b) * .9995); dr = unit(d)
    p = unit(pole - dr * np.dot(pole, dr)); x = (a * a - b * b + D * D) / (2 * D); h = math.sqrt(max(0, a * a - x * x))
    E = S + dr * x + p * h; T2 = S + dr * D; return E, T2, np.cross(p, dr), L - D

def fk_arm(swing=0.0, ab=.10, flex=.25, inw=.18):
    """A hanging arm: swing forwards (+), out from the body, elbow bend. -> (wrist, elbow pole) for the LEFT arm, in the chest's rest space."""
    u = V3(math.sin(ab), -math.cos(ab) * math.cos(swing), math.cos(ab) * math.sin(swing)); f0 = V3(-inw, 0, 1); p = unit(f0 - u * np.dot(f0, u)); f = u * math.cos(flex) + p * math.sin(flex)
    return SH + u * UPPER + f * FORE, -p

def solve(P):
    """P: goals -> {bone: local 3x3}, hips offset, foot error."""
    g = {**REST, **P}; G, X = {}, {}  # global turns and joint positions
    G["root"] = np.eye(3); X["root"] = V3(0, 0, 0)
    G["hips"] = eul(g["hipsR"]); X["hips"] = J["hips"] + np.array(g["hips"], float)
    def child(b, R): p = PARENT[b]; G[b] = G[p] @ R; X[b] = X[p] + G[p] @ (J[b] - J[p])
    child("spine", eul(g["spine"])); child("chest", eul(g["chest"])); child("neck", eul(g["neck"])); child("head", eul(g["head"])); child("tail", eul(g["tail"]))
    err = 0
    for s in "LR":
        M = np.eye(3) if s == "L" else MX
        # ---- arm: work in left-handed terms, mirrored for the right
        A = g["arm" + s]; toChest = lambda v: M @ v
        Cg = M @ G["chest"] @ M; Cx = M @ X["chest"]; J0 = J["chest"]
        w2 = lambda p: Cx + Cg @ (np.array(p, float) - J0)
        if A.get("space") == "world": T = M @ np.array(A["at"], float) if not A.get("side") else np.array(A["at"], float); pole = np.array(A.get("pole", (0.3, -.4, -1)), float); D = lambda v: np.array(v, float)
        else: T = w2(A["at"]); pole = Cg @ np.array(A.get("pole", (.3, -.4, -1)), float); D = lambda v: Cg @ np.array(v, float)
        # the shoulder blade helps when the arm goes up or far forward
        rel = Cg.T @ (T - w2(SH)); up = smooth(-.1, 1.0, rel[1]); fwd = smooth(.2, 1.0, rel[2]); cl = np.array(A.get("clav", (0, 0)), float)
        Rc = rz(.42 * up + cl[0]) @ ry(-.22 * fwd - cl[1]); Gc = Cg @ Rc; xc = w2(J["clavL"]); S = xc + Gc @ (SH - J["clavL"])
        E, T2, h, e = two_bone(S, T, UPPER, FORE, pole)
        Ru = frame(E - S, h) @ frame(ARM_DIR, ARM_H).T; Rf = frame(T2 - E, h) @ frame(ARM_DIR, ARM_H).T
        if "fing" in A: Rh = frame(D(A["fing"]), D(A["back"])) @ frame(ARM_DIR, HAND_N).T
        else: q = A.get("wrist", (0, 0, 0)); Rh = Rf @ axis(ARM_DIR, q[2]) @ axis(ARM_H, q[0]) @ rz(0) @ axis((0, 0, 1), q[1])
        rl = Rf.T @ Rh; qx = quat(rl); tw = 2 * math.atan2(np.dot(qx[:3], ARM_DIR), qx[3]); tw = (tw + math.pi) % (2 * math.pi) - math.pi; Rf = Rf @ axis(ARM_DIR, tw * .6)
        c = A.get("curl", .35); c = (c, c, c * .6) if not isinstance(c, tuple) else c; ix = A.get("index", (c[0] * .82, c[1] * .85)) # fingers, tips, thumb; the index finger on its own
        loc = {"clav": Rc, "arm": Gc.T @ Ru, "fore": Ru.T @ Rf, "hand": Rf.T @ Rh, "fing": axis((0, 0, 1), -c[0] * 1.45), "tip": axis((0, 0, 1), -c[1] * 1.5), "indx": axis((0, 0, 1), -ix[0] * 1.45), "indt": axis((0, 0, 1), -ix[1] * 1.5),
               "thumb": axis(ARM_DIR, -c[2] * .5) @ axis((0, 0, 1), -c[2] * .6) @ axis(HAND_N, c[2] * .55)}
        for b, R in loc.items(): G[b + s] = None; P_ = M @ R @ M; g["L_" + b + s] = P_
        # ---- leg: the ankle's place is in the world
        F = g["foot" + s]; hipx = M @ (X["hips"] + G["hips"] @ (J["leg" + s] - J["hips"])); at = np.array(F.get("at", (0, 0, 0)), float) + J["footL"]; yaw = F.get("yaw", .12); pit = F.get("pitch", 0); toe = F.get("toe", 0)
        pole = np.array(F.get("pole", (math.sin(yaw) * .9, 0, 1)), float); a, b = np.linalg.norm(LU), np.linalg.norm(LF); K, T2, h, e = two_bone(hipx, at, a, b, pole); err = max(err, max(0, e))
        Ru = frame(K - hipx, h) @ frame(LU, V3(1, 0, 0)).T; Rs = frame(T2 - K, h) @ frame(LF, V3(1, 0, 0)).T; Rt = ry(yaw) @ rx(pit) @ rz(F.get("roll", 0)); Gh = M @ G["hips"] @ M
        for b, R in {"leg": Gh.T @ Ru, "shin": Ru.T @ Rs, "foot": Rs.T @ Rt, "toe": rx(toe)}.items(): g["L_" + b + s] = M @ R @ M
    L = {b: eul(g[b]) for b in ("spine", "chest", "neck", "head", "tail")}; L["hips"] = eul(g["hipsR"])
    for k, v in g.items():
        if k[:2] == "L_": L[k[2:]] = v
    return L, np.array(g["hips"], float), err

def fk(L, hips):
    G, X = {"root": np.eye(3)}, {"root": V3(0, 0, 0)}
    for b in BONES[1:]:
        p = PARENT[b]; X[b] = X[p] + G[p] @ (J[b] - J[p]) + (hips if b == "hips" else 0); G[b] = G[p] @ L.get(b, np.eye(3))
    return G, X

# ---------- keys: smooth curves through a few values ----------
def keys(ks, loop=True):
    """[(time 0..1, value or tuple), …] -> function; flat at every extreme, so moves ease in and out."""
    ks = sorted(ks, key=lambda k: k[0]); one = not isinstance(ks[0][1], (tuple, list, np.ndarray)); rows = [(k[0], *((k[1],) if one else k[1])) for k in ks]
    if loop: rows = [(r[0] - 1, *r[1:]) for r in rows] + rows + [(r[0] + 1, *r[1:]) for r in rows]; rows = [r for i, r in enumerate(rows) if i == 0 or r[0] > rows[i - 1][0] + 1e-6]
    f = table(rows) if len(rows) > 1 else (lambda t: np.array(rows[0][1:], float))
    return (lambda t: float(f(t)[0])) if one else (lambda t: f(t))
sin, cos, pi, tau = math.sin, math.cos, math.pi, 2 * math.pi
