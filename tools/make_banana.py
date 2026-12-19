#!/usr/bin/env python3
"""The Evil Banana tributes (design/SECRET_CONTENT_AND_VOID_ENDING.md, ROADMAP G-45): small
physical objects in the mascot's shape, made from nothing here (ours, CC0).

    python3 tools/make_banana.py

Reference: game/assets/branding/evil_banana_studios_logo.webp. What has to survive at thumb
size: the upright curved yellow banana, the angular angry eye and brow, the dark stitch marks
across the peel. The logo has three stitches; each tribute carries its own count (1-8), which
is the order of the clue chain (scripts/collection.luau).

Writes game/assets/models/:
  evil_banana_figure.glb        a carved/painted figurine, 7.5 cm tall, standing on its base end
  evil_banana_flat.glb          the same silhouette as a 3 mm plate: pin, sticker, patch, cut-out
  evil_banana_marks_<n>.glb     the black marks for a figurine with n stitches (brow, eye, stitches)
  evil_banana_flat_marks_<n>.glb the same marks printed on the flat plate's front face
Local origin: the base on the floor (figure) or the plate's centre on its back face (flat); +y up;
the front (eye side) faces +z. Metres, real size: build_house.py places them with scale 1.
"""
import os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from make_props import write_glb, OUT  # noqa: E402

HEIGHT = 0.075     # thumb-sized
R_MAX = 0.0105     # half-thickness at the belly
ARC = np.radians(105)
N_S, SEG = 28, 14


_Y0 = 0.0


def centreline(s):
    """Point and tangent along the banana at s in [0, 1]: an arc bowing towards -x, base at 0."""
    radius = HEIGHT / (2 * np.sin(ARC / 2))
    a = -ARC / 2 + ARC * s
    x = radius * (np.cos(a) - np.cos(ARC / 2))
    y = radius * (np.sin(a) + np.sin(ARC / 2))
    t = np.array([-np.sin(a), np.cos(a), 0.0])
    return np.array([x, y - _Y0, 0.0]), t / np.linalg.norm(t)


S0 = 0.07          # the figure stands on a flat cut through the blunt flower end
_Y0 = centreline(S0)[0][1]   # ... which is the floor (y = 0)


def radius_at(s):
    # Fat belly, a blunt flower end at the base, a narrow stalk at the top.
    body = np.sin(np.pi * np.clip(s, 0, 1)) ** 0.55
    stalk = 0.32 if s > 0.88 else 0.0
    return R_MAX * max(body, stalk if s < 0.99 else 0.0)


def _settle():
    """Stand the figure on its cut: the lowest point of the first ring is the floor."""
    global _Y0
    c, t = centreline(S0)
    n = np.cross(t, [0, 0, 1.0]); n /= np.linalg.norm(n)
    _Y0 += min(c[1] + radius_at(S0) * 1.05 * np.cos(th) * n[1] for th in np.linspace(0, 2 * np.pi, 64))


_settle()


def figure():
    P, I = [], []
    rings = []
    for k in range(-1, N_S + 1):
        s = S0 + (1 - S0) * max(k, 0) / N_S
        c, t = centreline(s)
        n = np.cross(t, [0, 0, 1.0]); n /= np.linalg.norm(n)
        b = np.cross(n, t)
        r = 0.0 if k < 0 else radius_at(s)
        start = len(P)
        if r < 1e-5:
            P.append(c.tolist())
            rings.append(("pole", start))
            continue
        for j in range(SEG):
            th = 2 * np.pi * j / SEG
            # A banana is faintly five-sided: modulate the radius a little.
            rr = r * (1 + 0.05 * np.cos(5 * th))
            P.append((c + rr * (np.cos(th) * n + np.sin(th) * b)).tolist())
        rings.append(("ring", start))
    for (ka, sa), (kb, sb) in zip(rings, rings[1:]):
        for j in range(SEG):
            j1 = (j + 1) % SEG
            if ka == "pole":
                I.append([sa, sb + j, sb + j1])
            elif kb == "pole":
                I.append([sa + j, sb, sa + j1])
            else:
                I.append([sa + j, sb + j, sb + j1])
                I.append([sa + j, sb + j1, sa + j1])
    return np.array(P, np.float32), np.array(I, np.uint32)


def box(c, half, axes):
    """A small oriented box: centre c, half sizes, axes (3 unit vectors)."""
    ax = [np.asarray(a, float) * h for a, h in zip(axes, half)]
    P = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                P.append(c + sx * ax[0] + sy * ax[1] + sz * ax[2])
    F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    I = []
    for a, b, c2, d in F:
        I += [[a, b, c2], [a, c2, d]]
    return np.array(P, np.float32), np.array(I, np.uint32)


def surface(s, side):
    """Point on the figure's skin at s on the front (side=+z) and its frame."""
    c, t = centreline(s)
    n = np.cross(t, [0, 0, 1.0]); n /= np.linalg.norm(n)
    return c + np.array([0, 0, radius_at(s) * side]), t, n


def marks(n_stitches, flat=False):
    """The eye, its brow and n stitches. On the figure they sit on the front of the peel; on the
    flat plate they are printed 0.2 mm proud of its front face."""
    parts = []
    z_front = 0.0032 if flat else None

    def at(s, lift=0.0006):
        c, t, nrm = surface(s, 1)
        if flat:
            c = centreline(s)[0].copy(); c[2] = z_front + lift
        else:
            c = c + np.array([0, 0, lift])
        return c, t, nrm

    # The angry eye: a slanted wedge-like slit, and a heavy brow cutting down towards the centre.
    c, t, nrm = at(0.70)
    d_eye = nrm * 0.95 - t * 0.3; d_eye /= np.linalg.norm(d_eye)
    parts.append(box(c, (0.0028, 0.0011, 0.0006), (d_eye, np.cross([0, 0, 1.0], d_eye), [0, 0, 1])))
    brow_c = c + t * 0.0034
    d = (t * 0.45 + nrm * 0.9); d /= np.linalg.norm(d)
    e = np.cross([0, 0, 1.0], d)
    parts.append(box(brow_c, (0.0036, 0.0007, 0.0007), (d, e, [0, 0, 1])))
    # The stitches: short dark bars across the peel, evenly spaced over the belly.
    if n_stitches > 0:
        for k in range(n_stitches):
            s = 0.22 + 0.40 * (k + 0.5) / n_stitches
            c, t, nrm = at(s)
            parts.append(box(c, (0.0030, 0.00045, 0.0005), (nrm, t, [0, 0, 1])))
    return [(p.astype(np.float32), i) for p, i in parts]


def flat_plate():
    """The silhouette as a 3.2 mm plate (pin, sticker, patch or paper cut-out), front at +z."""
    top, bot = [], []
    S = 40
    for k in range(S + 1):
        s = k / S
        c, t = centreline(s)
        n = np.cross(t, [0, 0, 1.0]); n /= np.linalg.norm(n)
        r = max(radius_at(s), 0.0004)
        top.append(c + n * r)
        bot.append(c - n * r)
    outline = top + bot[::-1]
    m = len(outline)
    front = [np.array([p[0], p[1], 0.0032]) for p in outline]
    back = [np.array([p[0], p[1], 0.0]) for p in outline]
    P = front + back + [np.mean(front, axis=0), np.mean(back, axis=0)]
    cf, cb = 2 * m, 2 * m + 1
    I = []
    for k in range(m):
        k1 = (k + 1) % m
        I.append([cf, k, k1])                # front cap (+z)
        I.append([cb, m + k1, m + k])        # back cap
        I.append([k, m + k, m + k1])         # rim
        I.append([k, m + k1, k1])
    P = np.array(P, np.float32)
    # The silhouette is concave, so a fan from the centroid can fold over itself near the tips at
    # this curvature (70 deg); it stays inside the outline, which is all a 3 mm plate needs.
    return P, np.array(I, np.uint32)


def fix_winding(p, i, inside_point):
    """Turn every triangle to face away from a point inside the solid."""
    i = i.copy()
    for k, (a, b, c) in enumerate(i):
        n = np.cross(p[b] - p[a], p[c] - p[a])
        if np.dot(n, (p[a] + p[b] + p[c]) / 3 - inside_point) < 0:
            i[k] = [a, c, b]
    return p, i


def main():
    os.makedirs(OUT, exist_ok=True)
    p, i = figure()
    # Per-ring centres are inside; use the nearest centreline point for each face.
    cl = np.array([centreline(k / 200)[0] for k in range(201)])
    i2 = i.copy()
    for k, (a, b, c) in enumerate(i):
        m = (p[a] + p[b] + p[c]) / 3
        q = cl[np.argmin(np.linalg.norm(cl - m, axis=1))]
        if np.dot(np.cross(p[b] - p[a], p[c] - p[a]), m - q) < 0:
            i2[k] = [a, c, b]
    write_glb([(p, i2)], os.path.join(OUT, "evil_banana_figure.glb"), "Evil Banana Figure")
    fp, fi = flat_plate()
    write_glb([fix_winding(fp, fi, np.array([0.0, HEIGHT / 2, 0.0016]))], os.path.join(OUT, "evil_banana_flat.glb"),
              "Evil Banana Flat")
    for n in range(1, 9):
        for flat, tag in ((False, ""), (True, "flat_")):
            parts = []
            for mp, mi in marks(n, flat):
                parts.append(fix_winding(mp, mi, mp.mean(axis=0)))
            write_glb(parts, os.path.join(OUT, f"evil_banana_{tag}marks_{n}.glb"), f"Evil Banana {tag}Marks {n}")


if __name__ == "__main__":
    main()
