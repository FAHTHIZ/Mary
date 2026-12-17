#!/usr/bin/env python3
"""The Sweetheart's body mesh: game/assets/models/sweetheart.glb.

    python3 tools/make_sweetheart.py

A tall, narrow, stooped figure in a long coat (GAME_DESIGN.md section 7, research/07 C6). It is
never described further than that, and it has no face: the mesh ends above the collar in a
smooth, slightly too long cap. 2.06 m tall (Paul is 1.80), shoulders a little too wide for the
waist, arms a little too long (the hands hang at the knee). Built as lofted elliptical rings
(a lathe with separate width and depth and a forward lean), with shallow vertical coat folds
below the waist. Origin at the feet, facing +Z. One mesh, one primitive, no material (the
scene sets the colour), smooth normals.
"""
import json, math, os, struct
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "game", "assets", "models", "sweetheart.glb")
SEG = 28  # around

# (height, half width x, half depth z, forward offset z, fold amplitude)
BODY = [
    (0.00, 0.000, 0.000, 0.00, 0.0),
    (0.00, 0.255, 0.200, 0.00, 0.012),   # coat hem (closed underneath)
    (0.06, 0.250, 0.195, 0.00, 0.012),
    (0.40, 0.230, 0.175, 0.00, 0.010),
    (0.75, 0.200, 0.150, 0.01, 0.006),   # waist
    (1.00, 0.215, 0.150, 0.02, 0.003),
    (1.28, 0.245, 0.150, 0.04, 0.0),     # chest
    (1.50, 0.280, 0.140, 0.07, 0.0),     # shoulders: a little too wide
    (1.58, 0.230, 0.125, 0.09, 0.0),
    (1.64, 0.110, 0.095, 0.11, 0.0),     # collar, turned up
    (1.73, 0.095, 0.090, 0.13, 0.0),
    (1.76, 0.080, 0.085, 0.14, 0.0),     # where a neck would be
    (1.82, 0.092, 0.110, 0.16, 0.0),     # the cap: no face, too long
    (1.92, 0.094, 0.115, 0.18, 0.0),
    (2.00, 0.075, 0.095, 0.19, 0.0),
    (2.05, 0.035, 0.050, 0.195, 0.0),
    (2.06, 0.000, 0.000, 0.197, 0.0),
]

# Arms: hanging from the shoulders to just above the knee, slightly forward.
def arm(side):
    x = side * 0.255
    return [
        (1.50, 0.000, 0.000, 0.06, 0.0),
        (1.50, 0.060, 0.060, 0.06, 0.0),
        (1.20, 0.055, 0.055, 0.07, 0.0),
        (0.90, 0.050, 0.050, 0.08, 0.0),
        (0.62, 0.042, 0.045, 0.09, 0.0),   # the hand, in the sleeve
        (0.56, 0.030, 0.032, 0.09, 0.0),
        (0.54, 0.000, 0.000, 0.09, 0.0),
    ], x


def loft(profile, x0=0.0):
    pos, idx = [], []
    for y, rx, rz, oz, fold in profile:
        for i in range(SEG):
            a = 2 * math.pi * i / SEG
            f = 1 + fold / max(rx, 1e-3) * math.sin(7 * a + y * 4) if fold else 1
            pos.append((x0 + math.sin(a) * rx * f, y, oz + math.cos(a) * rz * f))
    rings = len(profile)
    for r in range(rings - 1):
        for i in range(SEG):
            a, b = r * SEG + i, r * SEG + (i + 1) % SEG
            c, d = a + SEG, b + SEG
            idx += [a, c, b, b, c, d]
    return np.array(pos, np.float32), np.array(idx, np.uint32)


def normals(p, idx):
    n = np.zeros_like(p)
    t = idx.reshape(-1, 3)
    fn = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    for k in range(3):
        np.add.at(n, t[:, k], fn)
    ln = np.linalg.norm(n, axis=1, keepdims=True)
    ln[ln == 0] = 1
    return (n / ln).astype(np.float32)


def outward(p, idx, x0, profile):
    """Flip a lofted part's winding if its triangles face inward (checked on a middle ring)."""
    r = len(profile) // 2
    a, c, b = idx[(r * SEG) * 6 + 0], idx[(r * SEG) * 6 + 1], idx[(r * SEG) * 6 + 2]
    fn = np.cross(p[c] - p[a], p[b] - p[a])
    radial = p[a] - np.array([x0, p[a][1], profile[r][3]], np.float32)
    if np.dot(fn, radial) < 0:
        t = idx.reshape(-1, 3)[:, [0, 2, 1]]
        idx = t.reshape(-1).copy()
    return idx


def build():
    parts = []
    p, i = loft(BODY)
    parts.append((p, outward(p, i, 0.0, BODY)))
    for side in (-1, 1):
        prof, x = arm(side)
        p, i = loft(prof, x)
        parts.append((p, outward(p, i, x, prof)))
    P, I, base = [], [], 0
    for p, i in parts:
        P.append(p)
        I.append(i + base)
        base += len(p)
    p = np.concatenate(P)
    i = np.concatenate(I).astype(np.uint32)
    return p, normals(p, i), i


def write_glb(p, n, i, path):
    bin_ = p.tobytes() + n.tobytes() + i.tobytes()
    while len(bin_) % 4:
        bin_ += b"\0"
    lp, ln_, li = len(p.tobytes()), len(n.tobytes()), len(i.tobytes())
    gltf = {
        "asset": {"version": "2.0", "generator": "Mary tools/make_sweetheart.py"},
        "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0, "name": "Sweetheart"}],
        "meshes": [{"name": "Sweetheart", "primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1}, "indices": 2}]}],
        "buffers": [{"byteLength": len(bin_)}],
        "bufferViews": [
            {"buffer": 0, "byteOffset": 0, "byteLength": lp, "target": 34962},
            {"buffer": 0, "byteOffset": lp, "byteLength": ln_, "target": 34962},
            {"buffer": 0, "byteOffset": lp + ln_, "byteLength": li, "target": 34963},
        ],
        "accessors": [
            {"bufferView": 0, "componentType": 5126, "count": len(p), "type": "VEC3",
             "min": p.min(axis=0).tolist(), "max": p.max(axis=0).tolist()},
            {"bufferView": 1, "componentType": 5126, "count": len(n), "type": "VEC3"},
            {"bufferView": 2, "componentType": 5125, "count": len(i), "type": "SCALAR"},
        ],
    }
    js = json.dumps(gltf, separators=(",", ":")).encode()
    while len(js) % 4:
        js += b" "
    total = 12 + 8 + len(js) + 8 + len(bin_)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, total))
        f.write(struct.pack("<II", len(js), 0x4E4F534A) + js)
        f.write(struct.pack("<II", len(bin_), 0x004E4942) + bin_)
    print(f"wrote {path}: {len(p)} vertices, {len(i) // 3} triangles")


if __name__ == "__main__":
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    write_glb(*build(), OUT)
