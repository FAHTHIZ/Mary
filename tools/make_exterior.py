#!/usr/bin/env python3
"""R16-8, what the windows look out on: the street and yards at 2 AM in the November 1998 ice
storm, made from nothing (ours, CC0). They were greybox boxes.

    python3 tools/make_exterior.py

Writes game/assets/models/exterior/:
  elm.glb         a bare American elm, about 17 m: the trunk forks low into the vase of upright
                  limbs that arch out and droop at the tips under the glaze. Bark under a clear
                  coat of ice (a low-roughness bark tone; the lightning picks out every twig).
  maple.glb       a smaller bare silver maple, about 11 m, for the back yards.
  fallen_elm.glb  the elm across Ondrej Street to the east, down on its side along +z with its
                  crown smashed flat and the root plate torn up.
  buick.glb       Walter's 1992 Buick LeSabre, 5.08 x 1.85 x 1.39 m, along +x: a lofted sedan
                  body with its glass house, wheels, lamps and chrome, all under the glaze.
  ice_pane.glb    the glaze on a window: freezing rain that ran and froze in narrow runs, a crust
                  along the bottom rail and more in the lower corners. One
                  0.8 x 1.32 m quad facing +x (an RGBA texture: clear in the middle), placed on
                  every exterior pane by tools/build_house.py.
  downed_line.glb the service drop torn from the pole: a sagging cable from the crossarm to
                  the ice, then lying in coils along the gutter (local origin at the pole's foot).
  roof_1416.glb, roof_1420.glb, roof_1422.glb  the neighbours' hipped asphalt roofs with eaves,
                  sized to the houses in tools/build_house.py.
Local origin: the footprint's centre on the ground; +y up; metres; real sizes (scale 1).
"""
import os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from make_clutter import write, mat, box, moved, face_x  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "game", "assets", "models", "exterior")

ICED_BARK = mat("iced bark", (0.10, 0.085, 0.07), 0.12)


def limb(p0, p1, r0, r1, seg=7):
    """A tapered cylinder from p0 (radius r0) to p1 (radius r1), open-ended."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    ax = p1 - p0
    ax /= max(np.linalg.norm(ax), 1e-9)
    ref = np.array([1.0, 0, 0]) if abs(ax[1]) > 0.9 else np.array([0, 1.0, 0])
    u = np.cross(ax, ref)
    u /= np.linalg.norm(u)
    v = np.cross(ax, u)
    t = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    ring = np.cos(t)[:, None] * u + np.sin(t)[:, None] * v
    P = np.concatenate([p0 + r0 * ring, p1 + r1 * ring])
    I = []
    for k in range(seg):
        a, b = k, (k + 1) % seg
        I += [[a, b, seg + b], [a, seg + b, seg + a]]
    return P, np.array(I)


def rot(v, axis, ang):
    axis = axis / np.linalg.norm(axis)
    return v * np.cos(ang) + np.cross(axis, v) * np.sin(ang) + axis * np.dot(axis, v) * (1 - np.cos(ang))


def tree(seed, height, fork_y, n_limbs, spread, depth, droop):
    """Recursive bare crown. Each branch is a few bent segments; children split off at its end
    and along it. Radii follow da Vinci's rule (the children's areas sum to the parent's)."""
    rng = np.random.default_rng(seed)
    parts = []
    r_trunk = height * 0.022
    # the trunk, with a flared root collar
    parts.append(limb((0, -0.1, 0), (0, 0.4, 0), r_trunk * 1.6, r_trunk * 1.1, 10))
    parts.append(limb((0, 0.4, 0), (0, fork_y, 0), r_trunk * 1.1, r_trunk, 10))

    def grow(p, d, r, length, level):
        n = 3 if level < 2 else 4
        pts = [p]
        for k in range(n):       # bend along the way; the glaze pulls the outer limbs down
            d = d + rng.normal(0, 0.12, 3)
            d[1] -= droop * (level / depth) ** 2 * 0.35
            d /= np.linalg.norm(d)
            pts.append(pts[-1] + d * length / n)
        rs = np.linspace(r, r * 0.72, n + 1)
        for k in range(n):
            parts.append(limb(pts[k], pts[k + 1], rs[k], rs[k + 1], 7 if level < 3 else 5))
        if level >= depth or r < 0.004:
            return
        kids = 2 if level > 2 else rng.integers(2, 4)
        rk = rs[-1] / np.sqrt(kids) * 1.05
        for c in range(kids):
            side = np.cross(d, [0, 1.0, 0])
            if np.linalg.norm(side) < 1e-3:
                side = np.array([1.0, 0, 0])
            side = rot(side, d, rng.uniform(0, 2 * np.pi))
            nd = rot(d, side, rng.uniform(0.35, 0.7))
            grow(pts[-1], nd, rk, length * rng.uniform(0.62, 0.78), level + 1)
        if level < depth - 1:     # a side shoot from mid-branch
            side = rot(np.cross(d, [0, 1.0, 0]) + 1e-3, d, rng.uniform(0, 2 * np.pi))
            grow(pts[n // 2], rot(d, side, 0.9), rs[n // 2] * 0.45, length * 0.5, level + 2)

    top = np.array([0, fork_y, 0.0])
    for k in range(n_limbs):
        a = 2 * np.pi * k / n_limbs + rng.uniform(-0.3, 0.3)
        d = np.array([np.cos(a) * spread, 1.0, np.sin(a) * spread])
        d /= np.linalg.norm(d)
        grow(top, d, r_trunk / np.sqrt(n_limbs) * 1.1, (height - fork_y) * 0.42, 1)
    return parts


def laid_down(parts, crush=0.55):
    """Fell a tree towards +z: y up becomes z along; the crown flattens where it hit the road."""
    out = []
    for p, i in parts:
        q = np.stack([p[:, 0], p[:, 2], p[:, 1]], axis=1)
        q[:, 1] = np.where(q[:, 1] > 0, q[:, 1] * crush, q[:, 1] * 0.2) + 0.25 * (q[:, 2] < 1.0)
        q[:, 1] = np.maximum(q[:, 1], 0.02)
        out.append((q, i[:, [0, 2, 1]]))
    return out


def section_loft(st, seg=28):
    """A body along +x from stations (x, y0, y1, half_width, roundness): superellipse rings in
    the yz plane, closed with poles at both ends."""
    P, I = [], []
    t = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    for x, y0, y1, hw, n in st:
        cy, hh = (y0 + y1) / 2, (y1 - y0) / 2
        c, s = np.cos(t), np.sin(t)
        z = hw * np.sign(c) * np.abs(c) ** (2 / n)
        y = cy + hh * np.sign(s) * np.abs(s) ** (2 / n)
        P += [[x, yy, zz] for yy, zz in zip(y, z)]
    m = len(st)
    for j in range(m - 1):
        for k in range(seg):
            a, b = j * seg + k, j * seg + (k + 1) % seg
            I += [[a, b + seg, b], [a, a + seg, b + seg]]
    for j, flip in ((0, False), (m - 1, True)):
        c = len(P)
        x, y0, y1 = st[j][:3]
        P.append([x, (y0 + y1) / 2, 0.0])
        for k in range(seg):
            a, b = j * seg + k, j * seg + (k + 1) % seg
            I.append([c, b, a] if not flip else [c, a, b])
    return np.array(P, float), np.array(I)


def buick():
    L = 5.08
    hx = L / 2
    # the lower body: bumper to bumper, sill 0.28, beltline ~0.86, hood 0.80, deck 0.90
    body = section_loft([
        (-hx, 0.34, 0.66, 0.84, 4), (-hx + 0.08, 0.28, 0.82, 0.90, 6), (-hx + 0.9, 0.26, 0.90, 0.925, 8),
        (-0.55, 0.26, 0.88, 0.925, 8), (0.9, 0.26, 0.84, 0.925, 8), (hx - 0.35, 0.28, 0.78, 0.90, 6),
        (hx - 0.06, 0.34, 0.70, 0.86, 4), (hx, 0.40, 0.62, 0.80, 3)])
    # the glass house: windshield from x 0.95 to the roof at 0.05; backlight down to -1.55
    glass = section_loft([
        (-1.62, 0.84, 0.90, 0.80, 6), (-1.05, 0.84, 1.36, 0.74, 6), (0.05, 0.84, 1.39, 0.74, 6),
        (0.98, 0.84, 0.88, 0.80, 6)])
    roof = section_loft([
        (-1.08, 1.30, 1.375, 0.70, 8), (0.02, 1.32, 1.395, 0.70, 8), ], seg=28)
    wheels = []
    for x in (-hx + 1.12, hx - 1.18):
        for z in (-0.80, 0.80):
            th = np.linspace(0, 2 * np.pi, 20, endpoint=False)
            P = [[x + 0.345 * np.cos(a), 0.345 + 0.345 * np.sin(a), zz] for zz in (z - 0.11, z + 0.11) for a in th]
            P += [[x, 0.345, z - 0.11], [x, 0.345, z + 0.11]]
            I = []
            for k in range(20):
                a, b = k, (k + 1) % 20
                I += [[a, b, 20 + b], [a, 20 + b, 20 + a], [40, b, a], [41, 20 + a, 20 + b]]
            wheels.append((np.array(P), np.array(I)))
    chrome = [moved(box(L - 0.5, 0.025, 1.87, 0.55), (0, 0, 0)),
              moved(box(0.05, 0.12, 1.60, 0.46), (hx + 0.005, 0, 0)), moved(box(0.05, 0.12, 1.60, 0.42), (-hx - 0.005, 0, 0))]
    heads = [moved(box(0.04, 0.12, 0.42, 0.56), (hx - 0.02, 0, z)) for z in (-0.55, 0.55)]
    tails = [moved(box(0.04, 0.10, 0.60, 0.68), (-hx + 0.03, 0, z)) for z in (-0.50, 0.50)]
    return [
        ("body", [body, roof], mat("glazed maroon", (0.22, 0.03, 0.04), 0.06, metal=0.3)),
        ("glass", [glass], mat("frosted glass", (0.42, 0.46, 0.50), 0.35)),
        ("wheels", wheels, mat("tyre", (0.03, 0.03, 0.03), 0.4)),
        ("chrome", chrome, mat("chrome", (0.7, 0.7, 0.72), 0.12, metal=1.0)),
        ("headlamps", heads, mat("lens", (0.75, 0.75, 0.7), 0.1)),
        ("taillamps", tails, mat("red lens", (0.35, 0.02, 0.02), 0.1)),
    ]


def hip_roof(w, d, rise, eave=0.45):
    """A hipped roof over a w x d (x by z) house, centred: the eave overhangs by `eave`, the
    ridge runs along the longer side. Plus a 0.18 m fascia board under the eaves."""
    x, z = w / 2 + eave, d / 2 + eave
    rl = max(0.0, (d - w) / 2) if d > w else max(0.0, (w - d) / 2)
    if d >= w:
        r0, r1 = np.array([0, rise, -rl]), np.array([0, rise, rl])
    else:
        r0, r1 = np.array([-rl, rise, 0]), np.array([rl, rise, 0])
    A, B, C, Dd = [-x, 0, -z], [x, 0, -z], [x, 0, z], [-x, 0, z]
    if d >= w:
        faces = [(A, B, r0), (C, Dd, r1), (B, C, r1, r0), (Dd, A, r0, r1)]
    else:
        faces = [(Dd, A, r0), (B, C, r1), (A, B, r1, r0), (C, Dd, r0, r1)]
    P, I = [], []
    for f in faces:
        base = len(P)
        P += [list(map(float, v)) for v in f]
        I += [[base, base + 2, base + 1]] if len(f) == 3 else [[base, base + 2, base + 1], [base, base + 3, base + 2]]
    shingles = (np.array(P), np.array(I))
    fascia = [moved(box(2 * x, 0.18, 0.03, -0.18), (0, 0, s * z)) for s in (-1, 1)] + \
        [moved(box(0.03, 0.18, 2 * z, -0.18), (s * x, 0, 0)) for s in (-1, 1)]
    return [("shingles", [shingles], mat("iced shingle", (0.10, 0.10, 0.11), 0.2)),
            ("fascia", fascia, mat("white fascia", (0.62, 0.62, 0.60), 0.5))]


def ice_png():
    """The engine alpha-tests glTF blending (cutoff 0.5), so the glaze is drawn as solid ice where it
    is and nothing where it is not: a thin crust along the bottom rail with a wavering top edge,
    narrow frozen runs above it, and a little in the lower corners. Clear ice at night reads dark
    and glossy (it shows the lamp's highlight), not white."""
    import io
    from PIL import Image
    W, H = 256, 420
    rng = np.random.default_rng(1122)
    alpha = np.zeros((H, W))
    xs = np.arange(W)
    top = H - (10 + 6 * np.sin(xs / 9.0) + 4 * np.sin(xs / 3.7 + 1) + rng.normal(0, 1.2, W).cumsum() * 0.15)
    for x in range(W):
        alpha[int(max(0, top[x])):, x] = 1
    for x0 in (0, W - 1):                     # the corners hold more
        for y in range(H - 90, H):
            w = int(14 * ((y - (H - 90)) / 90) ** 2)
            alpha[y, max(0, x0 - w):x0 + w + 1] = 1
    for _ in range(14):                        # frozen runs, 2-4 mm wide, ending in a bead
        x = rng.uniform(4, W - 4)
        y0 = int(rng.uniform(0, H * 0.75))
        for y in range(y0, H):
            x += rng.normal(0, 0.25)
            w = 0.6 + 0.9 * (y - y0) / H
            alpha[y, int(x - w):int(x + w) + 1] = 1
        alpha[max(0, y0 - 3):y0 + 3, int(x) - 2:int(x) + 3] = 1
    img = np.zeros((H, W, 4), np.uint8)
    img[..., 0], img[..., 1], img[..., 2] = 92, 104, 116
    img[..., 3] = (alpha * 255).astype(np.uint8)
    buf = io.BytesIO()
    Image.fromarray(img, "RGBA").save(buf, "PNG")
    return buf.getvalue()


def downed_line():
    """From the crossarm (9 m up, 0.7 m out towards -x) sagging down to the road 4 m south,
    then 6 m of cable in loose loops on the ice."""
    pts = []
    a, b = np.array([-0.7, 9.0, 0.0]), np.array([-0.4, 0.06, -4.2])
    for t in np.linspace(0, 1, 24):
        p = a + (b - a) * t
        p[1] = a[1] + (b[1] - a[1]) * t ** 0.55 - 0.6 * np.sin(np.pi * t)
        pts.append(p)
    rng = np.random.default_rng(7)
    p = b.copy()
    for k in range(40):
        p = p + np.array([0.12 * np.sin(k * 0.45) + rng.normal(0, 0.03), 0.0, -0.16])
        p[1] = 0.03 + 0.03 * abs(np.sin(k * 0.7))
        pts.append(p.copy())
    return [limb(pts[k], pts[k + 1], 0.011, 0.011, 6) for k in range(len(pts) - 1)]


def main():
    os.makedirs(OUT, exist_ok=True)
    W = lambda n: os.path.join(OUT, n + ".glb")  # noqa: E731
    write(W("elm"), [("bark", tree(1418, 17.0, 3.2, 5, 0.55, 5, 1.0), ICED_BARK)])
    write(W("maple"), [("bark", tree(1998, 11.0, 2.2, 4, 0.75, 5, 0.8), ICED_BARK)])
    write(W("fallen_elm"), [("bark", laid_down(tree(1122, 18.0, 3.4, 5, 0.55, 5, 0.6)), ICED_BARK)])
    write(W("buick"), buick())
    write(W("ice_pane"), [("glaze", [face_x(0.8, 1.32, 0.0)], mat("glaze", (1, 1, 1), 0.04, alpha=0.99), ice_png())])
    write(W("downed_line"), [("cable", downed_line(), mat("iced cable", (0.05, 0.05, 0.05), 0.15))])
    for n, w, d in (("1416", 7.5, 10.0), ("1420", 3.5, 10.0), ("1422", 3.2, 10.0)):
        write(W("roof_" + n), hip_roof(w, d, 2.4 if w > 5 else 1.6))


if __name__ == "__main__":
    main()
