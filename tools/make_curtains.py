#!/usr/bin/env python3
"""Generate the drapes: game/assets/models/curtains.glb (research/16 R16-4, set dressing).

    python3 tools/make_curtains.py

One glTF mesh per panel kind, in metres, hanging from the rod at y = 0 down to y = -height, the
cloth in the XY plane (x = 0 at the rod's end, +x along the rod) with its folds in z. Pleats are
the shape real cloth takes when it is gathered on a rod: a near-sine fold whose depth is set by
how much fabric is gathered (fullness), wider and deeper toward the hem where the weight pulls
the pleats open, with a slow irregularity so no two folds are alike (seeded, deterministic).
Both faces are written (the room sees the back of a panel at the window edge), so the material
need not be double-sided. UVs are in metres of flat cloth, so a tiling fabric texture keeps its
real scale whatever the fold. build_house.py hangs the panels at the windows.
"""
import json, math, random, struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "game" / "assets" / "models" / "curtains.glb"

# name: (width on the rod m, drop m, pleat pitch m, fullness (cloth / rod), hem flare, seed)
PANELS = {
    "drape_left":  (0.34, 1.78, 0.105, 2.2, 0.35, 11),   # a heavy damask drape, drawn to the side
    "drape_right": (0.34, 1.78, 0.105, 2.2, 0.35, 23),
    "cafe_left":   (0.30, 1.40, 0.075, 1.8, 0.15, 37),   # a cotton kitchen panel, to the sill
    "cafe_right":  (0.30, 1.40, 0.075, 1.8, 0.15, 41),
}
NX, NY = 72, 40


def panel(w, h, pitch, fullness, flare, seed):
    rnd = random.Random(seed)
    # Fold depth from fullness: a sine of amplitude a and wavelength p has arc length about
    # p * (1 + (pi a / p)^2) per wave for small a; solve for the cloth / rod ratio.
    a0 = pitch / math.pi * math.sqrt(max(fullness - 1.0, 0.0)) * 0.8
    phases = [rnd.uniform(-0.25, 0.25) for _ in range(64)]
    amps = [rnd.uniform(0.8, 1.2) for _ in range(64)]
    lean = rnd.uniform(-0.02, 0.02)
    P, N, UV = [], [], []

    def z_at(x, t):  # t: 0 at the rod, 1 at the hem
        k = x / pitch
        i = int(k) % 64
        f = k - int(k)
        amp = a0 * (amps[i] * (1 - f) + amps[(i + 1) % 64] * f) * (1.0 + flare * t ** 1.5)
        return amp * math.sin(2 * math.pi * (k + phases[i] * t)) + 0.012 * math.sin(3.1 * t + x * 7.0)

    grid = []
    for j in range(NY + 1):
        t = j / NY
        y = -h * t
        row = []
        for i in range(NX + 1):
            x = w * i / NX
            # Near the hem the folds spread a little (the panel is narrower at the rod).
            xs = x * (1.0 + 0.10 * t ** 2) + lean * t * h
            row.append((xs, y + 0.006 * math.sin(i * 0.9) * t ** 3, z_at(x, t)))
        grid.append(row)
    # Flat-cloth UV: arc length along x, drop along y.
    for j in range(NY + 1):
        s = 0.0
        for i in range(NX + 1):
            if i:
                a, b = grid[j][i - 1], grid[j][i]
                s += math.dist(a, b)
            UV.append((s / 0.5, j / NY * h / 0.5))
    for j in range(NY + 1):
        for i in range(NX + 1):
            P.append(grid[j][i])
    # Normals from the grid.
    def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
    def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    for j in range(NY + 1):
        for i in range(NX + 1):
            dx = sub(grid[j][min(i + 1, NX)], grid[j][max(i - 1, 0)])
            dy = sub(grid[max(j - 1, 0)][i], grid[min(j + 1, NY)][i])
            n = cross(dx, dy)
            l = math.sqrt(sum(c * c for c in n)) or 1.0
            N.append(tuple(c / l for c in n))
    idx = []
    for j in range(NY):
        for i in range(NX):
            a = j * (NX + 1) + i
            b, c, d = a + 1, a + NX + 1, a + NX + 2
            idx += [a, c, b, b, c, d]
    # Back face: the same cloth 3 mm behind, wound the other way.
    n0 = len(P)
    for k in range(n0):
        p, n = P[k], N[k]
        P.append((p[0] - n[0] * 0.003, p[1] - n[1] * 0.003, p[2] - n[2] * 0.003))
        N.append((-n[0], -n[1], -n[2]))
        UV.append(UV[k])
    m = len(idx)
    idx += [n0 + idx[k + o] for k in range(0, m, 3) for o in (0, 2, 1)]
    return P, N, UV, idx


def write_glb(meshes):
    bin_ = bytearray()
    views, accs, gm, nodes = [], [], [], []

    def add(data, fmt, count, typ, target, minmax=None, comp=5126):
        nonlocal bin_
        while len(bin_) % 4:
            bin_ += b"\0"
        off = len(bin_)
        bin_ += data
        views.append({"buffer": 0, "byteOffset": off, "byteLength": len(data), "target": target})
        a = {"bufferView": len(views) - 1, "componentType": comp, "count": count, "type": typ}
        if minmax:
            a["min"], a["max"] = minmax
        accs.append(a)
        return len(accs) - 1

    for name, (P, N, UV, idx) in meshes.items():
        lo = [min(p[k] for p in P) for k in range(3)]
        hi = [max(p[k] for p in P) for k in range(3)]
        ap = add(b"".join(struct.pack("<3f", *p) for p in P), None, len(P), "VEC3", 34962, (lo, hi))
        an = add(b"".join(struct.pack("<3f", *n) for n in N), None, len(N), "VEC3", 34962)
        au = add(b"".join(struct.pack("<2f", *u) for u in UV), None, len(UV), "VEC2", 34962)
        ai = add(b"".join(struct.pack("<I", i) for i in idx), None, len(idx), "SCALAR", 34963, comp=5125)
        gm.append({"name": name, "primitives": [{"attributes": {"POSITION": ap, "NORMAL": an, "TEXCOORD_0": au},
                                                  "indices": ai, "material": 0}]})
        nodes.append({"name": name, "mesh": len(gm) - 1})
    while len(bin_) % 4:
        bin_ += b"\0"
    g = {"asset": {"version": "2.0", "generator": "MARY tools/make_curtains.py"},
         "scene": 0, "scenes": [{"nodes": list(range(len(nodes)))}], "nodes": nodes, "meshes": gm,
         "materials": [{"name": "cloth", "pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1],
                                                                   "metallicFactor": 0, "roughnessFactor": 0.9}}],
         "accessors": accs, "bufferViews": views, "buffers": [{"byteLength": len(bin_)}]}
    js = json.dumps(g, separators=(",", ":")).encode()
    while len(js) % 4:
        js += b" "
    out = struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(bin_))
    out += struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(bin_), 0x004E4942) + bytes(bin_)
    OUT.write_bytes(out)


def main():
    write_glb({n: panel(*v) for n, v in PANELS.items()})
    print(f"wrote {OUT.relative_to(ROOT)}: {len(PANELS)} panels, {OUT.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
