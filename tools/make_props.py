#!/usr/bin/env python3
"""Props the house needs that no CC0 library has: lofted meshes, made from nothing (ours, CC0).

    python3 tools/make_props.py

Writes game/assets/models/:
  claw_tub.glb      the 1920s cast-iron roll-rim tub (research/16 R16-4: it was a white box). One
                    continuous enamel sheet: the outside swells from the feet to the rolled rim,
                    turns over it and runs down into the basin. The basin at the water line
                    (0.44 m) is the Tub Water plane in build_house.py, 0.59 x 1.54 m.
  radiator.glb      a cast-iron column radiator, 1.0 x 0.12 x 0.65: sixteen rounded sections on
                    two header tubes, on two feet (Paul's room).
  oxygen_cylinder.glb an E-size steel oxygen cylinder (0.11 m, US medical green when coloured) with
                    its shoulder and valve neck, for the cart by Mary's bed.
  octopus_furnace.glb the cellar's gravity "octopus" furnace: a round cast-iron body with a domed
                    bonnet and six leader ducts rising from it at 40 degrees, then up into the joists.
  pedestal_sink.glb the bathroom's vitreous-china pedestal basin: a flat-topped rim with a rolled
                    edge, the bowl, the drain, and the pedestal that flares to the floor.
Local origin: the footprint's centre on the floor; +y up; metres. Real sizes, so build_house.py
places them with scale 1. Superellipse sections (exponent ROUND) give the soft-cornered oval of
cast enamel; one ring per profile row, shared vertices, smooth normals.
"""
import json, os, struct
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "game", "assets", "models")
SEG = 96


def ring(a, b, y, n, cz=0.0, seg=SEG):
    t = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    c, s = np.cos(t), np.sin(t)
    x = a * np.sign(c) * np.abs(c) ** (2 / n)
    z = b * np.sign(s) * np.abs(s) ** (2 / n) + cz
    return np.stack([x, np.full(seg, y), z], axis=1)


def loft(profile, n, seg=SEG):
    """profile: rows (y, a, b[, cz]); a row with a == 0 is a pole. Returns positions, indices."""
    P, I = [], []
    rows = []
    for r in profile:
        y, a, b = r[:3]
        cz = r[3] if len(r) > 3 else 0.0
        if a == 0:
            rows.append(("pole", len(P)))
            P.append([0.0, y, cz])
        else:
            rows.append(("ring", len(P)))
            P.extend(ring(a, b, y, n, cz, seg).tolist())
    for (ka, sa), (kb, sb) in zip(rows, rows[1:]):
        for k in range(seg):
            k1 = (k + 1) % seg
            if ka == "pole":
                I.append([sa, sb + k1, sb + k])
            elif kb == "pole":
                I.append([sa + k, sa + k1, sb])
            else:
                I.append([sa + k, sa + k1, sb + k1])
                I.append([sa + k, sb + k1, sb + k])
    # (a, b, c) above winds clockwise seen from outside; flip so the faces look out of the shell.
    return np.array(P, np.float32), np.array(I, np.uint32)[:, [0, 2, 1]]


def normals(p, i, flip=False):
    n = np.zeros_like(p)
    f = np.cross(p[i[:, 1]] - p[i[:, 0]], p[i[:, 2]] - p[i[:, 0]])
    for c in range(3):
        np.add.at(n, i[:, c], f)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    return (-n if flip else n).astype(np.float32)


def write_glb(parts, path, name):
    """parts: list of (positions, indices) merged into one mesh."""
    P, N, I, base = [], [], [], 0
    for p, i in parts:
        n = normals(p, i)
        # Outward: on a closed-ish shell most normals point away from the vertical axis or up.
        P.append(p), N.append(n), I.append(i + base)
        base += len(p)
    p, n, i = np.concatenate(P), np.concatenate(N), np.concatenate(I).astype(np.uint32).ravel()
    bin_ = p.tobytes() + n.tobytes() + i.tobytes()
    while len(bin_) % 4:
        bin_ += b"\0"
    lp, ln_, li = len(p.tobytes()), len(n.tobytes()), len(i.tobytes())
    gltf = {
        "asset": {"version": "2.0", "generator": "Mary tools/make_props.py"},
        "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0, "name": name}],
        "meshes": [{"name": name, "primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1}, "indices": 2}]}],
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


# The tub: rows run from the centre of the underside, up the outside, over the roll rim and down
# the inside to the centre of the basin floor, so the one sheet's winding faces out of the iron
# everywhere (outside: away from the tub; inside: into the basin).
TUB = [
    (0.120, 0.0, 0.0),
    (0.125, 0.22, 0.62), (0.135, 0.30, 0.74), (0.20, 0.34, 0.80), (0.35, 0.365, 0.84),
    (0.50, 0.372, 0.85), (0.555, 0.376, 0.852),
    # the roll rim: out, over, and in
    (0.572, 0.386, 0.862), (0.590, 0.384, 0.860), (0.600, 0.374, 0.850), (0.600, 0.360, 0.836),
    (0.590, 0.350, 0.826), (0.574, 0.346, 0.822),
    # the basin: the water line at 0.44 is 0.59 x 1.54 (Tub Water)
    (0.50, 0.326, 0.800), (0.44, 0.296, 0.771), (0.30, 0.262, 0.715), (0.21, 0.215, 0.630),
    (0.180, 0.160, 0.520), (0.172, 0.080, 0.300), (0.170, 0.0, 0.0),
]

# The pedestal basin: from the centre of the bowl's underside, out under the rim, over its flat
# top and rolled front, and down into the bowl to the drain. 0.60 x 0.45, rim at 0.84.
SINK = [
    (0.655, 0.0, 0.0),
    (0.660, 0.18, 0.13), (0.700, 0.255, 0.185), (0.780, 0.288, 0.212), (0.822, 0.298, 0.222),
    (0.836, 0.300, 0.225), (0.842, 0.294, 0.219), (0.842, 0.250, 0.180),
    (0.832, 0.236, 0.166), (0.790, 0.205, 0.140), (0.735, 0.150, 0.100), (0.705, 0.080, 0.055),
    (0.698, 0.022, 0.018), (0.690, 0.0, 0.0),
]
# The pedestal: a flared foot, a waist, and a bell up under the bowl (set 4 cm towards the wall).
PEDESTAL = [
    (0.000, 0.0, 0.0, 0.04),
    (0.002, 0.135, 0.115, 0.04), (0.030, 0.130, 0.110, 0.04), (0.10, 0.092, 0.080, 0.04),
    (0.40, 0.072, 0.064, 0.04), (0.56, 0.084, 0.074, 0.04), (0.64, 0.130, 0.105, 0.04),
    (0.662, 0.150, 0.115, 0.04), (0.664, 0.0, 0.0, 0.04),
]


def place(part, origin=(0, 0, 0), swap_xy=False, tilt=None):
    """Move a loft: swap_xy lays it along x; tilt=(deg, yaw_deg) leans its axis from vertical by deg
    towards the direction yaw_deg (about y, 0 = +x); origin then translates."""
    p, i = part
    p = p.copy()
    if swap_xy:
        p = p[:, [1, 0, 2]]
        i = i[:, [0, 2, 1]]                     # a mirror: keep the winding facing out
    if tilt:
        t, yw = np.radians(tilt[0]), np.radians(tilt[1])
        rz = np.array([[np.cos(t), -np.sin(t), 0], [np.sin(t), np.cos(t), 0], [0, 0, 1]])
        ry = np.array([[np.cos(yw), 0, np.sin(yw)], [0, 1, 0], [-np.sin(yw), 0, np.cos(yw)]])
        p = p @ (ry @ rz).T
    return (p + np.array(origin, np.float32)).astype(np.float32), i


def tube(r, y0, y1, n=2.0, cap=True, seg=32):
    rows = [(y0, 0.0, 0.0)] if cap else []
    rows += [(y0, r, r), (y1, r, r)]
    rows += [(y1, 0.0, 0.0)] if cap else []
    return loft(rows, n, seg)


def radiator():
    parts = []
    for k in range(16):
        x = -0.469 + k * 0.0625
        sec = [(0.060, 0.0, 0.0), (0.064, 0.016, 0.038), (0.080, 0.025, 0.055), (0.11, 0.027, 0.058),
               (0.60, 0.027, 0.058), (0.625, 0.025, 0.055), (0.641, 0.016, 0.038), (0.645, 0.0, 0.0)]
        parts.append(place(loft(sec, 2.4, 20), (x, 0, 0)))
    for y in (0.095, 0.61):                     # the headers: along x, through every section
        parts.append(place(tube(0.022, -0.5, 0.5, seg=16), (0, y, 0), swap_xy=True))
    for x in (-0.44, 0.44):                     # the feet
        parts.append(place(loft([(0.0, 0.0, 0.0), (0.0, 0.03, 0.05), (0.07, 0.022, 0.045), (0.07, 0.0, 0.0)], 2.2, 16), (x, 0, 0)))
    return parts


def oxygen_cylinder():
    body = [(0.0, 0.0, 0.0), (0.0, 0.050, 0.050), (0.012, 0.0545, 0.0545), (0.60, 0.0545, 0.0545),
            (0.635, 0.050, 0.050), (0.660, 0.038, 0.038), (0.678, 0.020, 0.020), (0.682, 0.015, 0.015),
            (0.72, 0.015, 0.015), (0.72, 0.0, 0.0)]
    return [loft(body, 2.0, 40)]


def octopus_furnace():
    parts = []
    body = [(0.0, 0.0, 0.0), (0.0, 0.62, 0.62), (0.10, 0.62, 0.62), (0.13, 0.58, 0.58), (0.95, 0.58, 0.58),
            (1.0, 0.60, 0.60), (1.05, 0.60, 0.60), (1.18, 0.52, 0.52), (1.30, 0.36, 0.36), (1.36, 0.18, 0.18),
            (1.38, 0.0, 0.0)]
    parts.append(loft(body, 2.0))
    for k in range(6):                          # leaders: out of the bonnet, leaning 40 degrees
        yaw = k * 60 + 30
        a = np.radians(yaw)
        start = (0.30 * np.cos(a), 1.22, -0.30 * np.sin(a))
        parts.append(place(tube(0.085, 0.0, 0.55, cap=False), start, tilt=(-40, yaw)))
        # ...then a short elbow-less riser up into the joists (1.94 m clear in the cellar)
        r = 0.30 + 0.55 * np.sin(np.radians(40))
        parts.append(place(tube(0.085, 1.58, 1.94, cap=False), (r * np.cos(a), 0, -r * np.sin(a))))
    parts.append(place(tube(0.12, 1.30, 1.94, cap=False)))   # the warm-air stack to the floor above
    return parts


def infant_robe():
    """The Infant of Prague's robe and cape, 0.20 m: a bell from the hem up to the shoulders and
    the collar (the head, crown and plinth are primitives in build_house.py)."""
    return [loft([(0.0, 0.0, 0.0), (0.0, 0.040, 0.036), (0.012, 0.044, 0.040), (0.03, 0.041, 0.037),
                  (0.08, 0.036, 0.032), (0.13, 0.031, 0.027), (0.165, 0.030, 0.024), (0.180, 0.026, 0.020),
                  (0.190, 0.016, 0.014), (0.196, 0.010, 0.010), (0.20, 0.0, 0.0)], 2.0, 48)]


def main():
    os.makedirs(OUT, exist_ok=True)
    write_glb([loft(TUB, 2.6)], os.path.join(OUT, "claw_tub.glb"), "Claw-foot Tub")
    write_glb(radiator(), os.path.join(OUT, "radiator.glb"), "Radiator")
    write_glb(oxygen_cylinder(), os.path.join(OUT, "oxygen_cylinder.glb"), "Oxygen Cylinder")
    write_glb(octopus_furnace(), os.path.join(OUT, "octopus_furnace.glb"), "Octopus Furnace")
    write_glb(infant_robe(), os.path.join(OUT, "infant_robe.glb"), "Infant of Prague Robe")
    write_glb([loft(SINK, 2.4), loft(PEDESTAL, 2.2)], os.path.join(OUT, "pedestal_sink.glb"), "Pedestal Sink")


if __name__ == "__main__":
    main()
