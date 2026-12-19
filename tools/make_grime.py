#!/usr/bin/env python3
"""Grime decals for a house lived in since 1923 (ours, CC0): what water, hands, heat and time leave.

    python3 tools/make_grime.py

Writes RGBA PNGs to game/assets/library/mary/grime/ for VICTUS `Decal` (multiply blend: rgb is
what the surface is multiplied by, alpha is coverage). Each one is drawn from how the mark forms,
not painted from a photograph:

  water_stain   a ceiling leak: an irregular blot whose edge is a dark tide line (dissolved tannin
                and dirt carried to the drying front, the coffee-ring effect; Deegan et al. 1997,
                Nature 389:827) with fainter nested rings from earlier wettings.
  mould         black mould where steam condenses (bathroom ceiling corner, window reveal):
                colonies grow from spores as clusters of dots that merge at their centres.
  hand_grime    skin oil and dirt round a light switch and on a door's latch side: a soft oval,
                darker where fingertips land.
  scuff         the foot of a wall over the baseboard: shoe marks (short dark strokes, mostly
                horizontal) and a grey dust shadow that fades upward.
  soot_ghost    the plume a radiator or a lamp draws on the wall above it: convection carries
                dust that deposits on the cooler plaster, darkest just above the source.
  bulb_ring     the same over a ceiling bulb: a soft ring of deposit round the canopy.
  damp          rising damp at the foot of a fieldstone cellar wall: a dark band with a ragged
                drying line, salts along it.
  grease        kitchen wall behind the stove: fine yellow-brown spatter densest at hob height.

Also copies three CC0 ambientCG leak decals (Leaking001, 003, 005) if they are under
/tmp/acg (tools fetch them from https://ambientcg.com; see provenance.json) for the cellar walls.
"""
import json, os, shutil
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "game", "assets", "library", "mary", "grime")
N = 512


def fbm(n, octaves=5, seed=0, base=4):
    """Fractal value noise in 0..1 on an n x n grid (tileable not needed)."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((n, n))
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        g = base * 2 ** o
        grid = rng.random((g + 1, g + 1))
        img = Image.fromarray((grid * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC)
        acc += amp * np.asarray(img, np.float64) / 255
        tot += amp
        amp *= 0.5
    return acc / tot


def coords(n=N):
    y, x = np.mgrid[0:n, 0:n]
    return (x + 0.5) / n * 2 - 1, (y + 0.5) / n * 2 - 1


def blur(a, r):
    img = Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8))
    from PIL import ImageFilter
    return np.asarray(img.filter(ImageFilter.GaussianBlur(r)), np.float64) / 255


def save(name, rgb, alpha):
    a = np.clip(alpha, 0, 1)
    img = np.dstack([np.clip(rgb, 0, 1), a[..., None]]) if rgb.ndim == 3 else None
    Image.fromarray((img * 255 + 0.5).astype(np.uint8), "RGBA").save(os.path.join(OUT, name + ".png"))
    print(f"wrote {name}.png  coverage {a.mean():.3f}")


def tint(color, n=N):
    return np.ones((n, n, 3)) * np.array(color)


def water_stain(seed=1):
    x, y = coords()
    r = np.hypot(x, y)
    th = np.arctan2(y, x)
    warp = fbm(N, 5, seed) - 0.5
    edge = 0.78 + 0.22 * np.sin(3 * th + 1.3) * 0.4 + warp * 0.55        # the blot's outline radius
    d = r / edge                                                          # < 1 inside
    inside = 1 - np.clip((d - 0.985) / 0.03, 0, 1)
    tide = np.exp(-((d - 0.975) / 0.013) ** 2) * (0.35 + 0.9 * fbm(N, 5, seed + 11))  # the drying front
    rings = sum(w * np.exp(-((d - k) / 0.016) ** 2) for k, w in ((0.80, 0.45), (0.62, 0.30), (0.47, 0.22)))
    rings *= 0.6 + 0.8 * fbm(N, 4, seed + 7)
    body = 0.18 + 0.20 * fbm(N, 5, seed + 3) * (1 - d.clip(0, 1) ** 2)
    a = np.clip(inside * body * 0.8 + tide * 0.55 + rings * inside * 0.6, 0, 0.85)
    color = tint([0.76, 0.64, 0.46])                                      # tannin brown on white paint
    color = color * (1 - 0.22 * np.clip(tide, 0, 1)[..., None])                          # the line itself is darker
    save("water_stain", color, a)


def mould(seed=2):
    rng = np.random.default_rng(seed)
    acc = np.zeros((N, N))
    x, y = coords()
    for _ in range(26):                                                   # colonies
        cx, cy = rng.normal(0, 0.42, 2)
        s = rng.uniform(0.03, 0.14)
        k = int(s * 2600)
        px = cx + rng.normal(0, s, k)
        py = cy + rng.normal(0, s, k)
        ix = ((px + 1) / 2 * N).astype(int)
        iy = ((py + 1) / 2 * N).astype(int)
        ok = (ix >= 0) & (ix < N) & (iy >= 0) & (iy < N)
        np.add.at(acc, (iy[ok], ix[ok]), rng.uniform(0.6, 1.0, ok.sum()))
    dots = np.clip(blur(np.clip(acc, 0, 1), 1.1) * 3.0, 0, 1)
    haze = blur(np.clip(acc * 0.4, 0, 1), 9) * 2.2
    fade = np.clip(1.25 - np.hypot(x, y), 0, 1)
    a = np.clip((dots * 0.95 + haze * 0.35) * fade, 0, 1)
    color = tint([0.16, 0.17, 0.13])
    save("mould", color, a)


def hand_grime(seed=3):
    x, y = coords()
    oval = np.exp(-((x / 0.55) ** 2 + (y / 0.75) ** 2) * 2.2)
    rng = np.random.default_rng(seed)
    tips = np.zeros((N, N))
    for _ in range(60):                                                   # fingertip presses
        cx, cy = rng.normal(0.15, 0.28), rng.normal(-0.05, 0.38)
        tips += np.exp(-(((x - cx) / 0.07) ** 2 + ((y - cy) / 0.09) ** 2)) * rng.uniform(0.2, 0.6)
    n = fbm(N, 5, seed)
    a = np.clip(oval * (0.22 + 0.25 * n) + tips * 0.18 * oval, 0, 0.75)
    save("hand_grime", tint([0.55, 0.50, 0.44]), a)


def scuff(seed=4):
    """Wide strip: u along the wall, v up it (0 at the bottom of the texture = floor)."""
    rng = np.random.default_rng(seed)
    x, y = coords()
    up = (y + 1) / 2                                                     # 0 at top .. 1 at bottom
    dust = np.clip(up, 0, 1) ** 3 * (0.35 + 0.4 * fbm(N, 5, seed))
    marks = np.zeros((N, N))
    for _ in range(22):
        cx, cy = rng.uniform(-1, 1), rng.uniform(0.45, 0.95)
        L, ang = rng.uniform(0.03, 0.16), rng.normal(0, 0.25)
        t = np.clip(((x - cx) * np.cos(ang) + (y - cy) * np.sin(ang)) / L, -1, 1)
        px, py = cx + t * L * np.cos(ang), cy + t * L * np.sin(ang)
        d = np.hypot(x - px, y - py)
        marks += np.exp(-(d / rng.uniform(0.006, 0.016)) ** 2) * rng.uniform(0.15, 0.5)
    marks = blur(np.clip(marks, 0, 1), 1.5) * (0.5 + fbm(N, 4, seed + 5))
    a = np.clip(dust + marks * 0.35, 0, 0.8)
    color = tint([0.42, 0.40, 0.37]) * (1 - 0.3 * np.clip(marks, 0, 1)[..., None])
    save("scuff", color, a)


def soot_ghost(seed=5):
    """A plume: the source at the bottom centre, rising and widening; darkest just above it."""
    x, y = coords()
    h = (1 - y) / 2                                                       # 0 at bottom .. 1 at top
    width = 0.55 + 0.35 * h
    n = fbm(N, 5, seed)
    core = np.exp(-(x / width) ** 2 * 2.5) * np.clip(1 - h, 0, 1) ** 1.3 * np.clip(h * 8, 0, 1)
    streak = 0.7 + 0.6 * (fbm(N, 4, seed + 2, base=3) - 0.5)
    a = np.clip(core * streak * (0.55 + 0.3 * n), 0, 0.7)
    save("soot_ghost", tint([0.38, 0.36, 0.34]), a)


def bulb_ring(seed=6):
    x, y = coords()
    r = np.hypot(x, y)
    n = fbm(N, 4, seed)
    ring = np.exp(-((r - 0.42) / 0.22) ** 2) * (0.6 + 0.6 * n) + np.exp(-(r / 0.25) ** 2) * 0.25
    a = np.clip(ring * 0.45 * np.clip(1.05 - r, 0, 1), 0, 0.6)
    save("bulb_ring", tint([0.42, 0.39, 0.35]), a)


def damp(seed=7):
    """Rising damp: v = 0 at the floor (bottom of the texture)."""
    x, y = coords()
    h = (1 - y) / 2
    line = 0.55 + 0.18 * (fbm(N, 5, seed, base=3) - 0.5) * 2               # the drying line's height
    below = 1 - np.clip((h - line) / 0.015, 0, 1)
    salt = np.exp(-((h - line) / 0.012) ** 2)
    n = fbm(N, 5, seed + 1)
    a = np.clip(below * (0.30 + 0.35 * n) * (0.6 + 0.4 * (1 - h)) + salt * 0.25, 0, 0.8)
    color = tint([0.46, 0.44, 0.40])
    color = color + salt[..., None] * 0.5                                 # salts are pale (multiply ~1)
    save("damp", np.clip(color, 0, 1), a)


def grease(seed=8):
    rng = np.random.default_rng(seed)
    x, y = coords()
    acc = np.zeros((N, N))
    k = 9000
    px, py = rng.normal(0, 0.45, k), rng.normal(0.15, 0.42, k)             # densest low (hob height)
    ix, iy = ((px + 1) / 2 * N).astype(int), ((py + 1) / 2 * N).astype(int)
    ok = (ix >= 0) & (ix < N) & (iy >= 0) & (iy < N)
    np.add.at(acc, (iy[ok], ix[ok]), rng.uniform(0.3, 1.0, ok.sum()))
    dots = np.clip(blur(np.clip(acc, 0, 1), 0.8) * 2.5, 0, 1)
    film = np.exp(-(x / 0.7) ** 2) * np.clip((y + 0.6) / 1.4, 0, 1) * 0.30 * (0.6 + 0.6 * fbm(N, 4, seed))
    a = np.clip(dots * 0.6 + film, 0, 0.7)
    save("grease", tint([0.62, 0.52, 0.30]), a)


ACG = ("Leaking001", "Leaking003", "Leaking005")


def ambientcg():
    prov = []
    for n in ACG:
        src = f"/tmp/acg/{n}/{n}_1K-PNG_Color.png"
        op = f"/tmp/acg/{n}/{n}_1K-PNG_Opacity.png"
        if not (os.path.exists(src) and os.path.exists(op)):
            print(f"skip {n}: not downloaded")
            continue
        c = np.asarray(Image.open(src).convert("RGB"), np.float64) / 255
        a = np.asarray(Image.open(op).convert("L"), np.float64) / 255
        # Multiply wants a tint near white where the mark is faint: lift the albedo towards 1.
        c = 0.25 + 0.75 * c
        Image.fromarray((np.dstack([c, a[..., None]]) * 255 + 0.5).astype(np.uint8), "RGBA") \
            .resize((512, 512), Image.LANCZOS).save(os.path.join(OUT, n.lower() + ".png"))
        prov.append({"asset": n, "source": f"https://ambientcg.com/view?id={n}", "license": "CC0 1.0",
                     "files": [f"{n}_1K-PNG_Color.png", f"{n}_1K-PNG_Opacity.png"],
                     "processing": "colour lifted 0.25 + 0.75 c for multiply, opacity as alpha, 512 px"})
        print(f"wrote {n.lower()}.png (ambientCG CC0)")
    if prov:
        with open(os.path.join(OUT, "provenance.json"), "w") as f:
            json.dump({"made_by": "tools/make_grime.py", "ambientcg": prov,
                       "procedural": "the rest are ours, CC0"}, f, indent=2)


def main():
    os.makedirs(OUT, exist_ok=True)
    water_stain(); mould(); hand_grime(); scuff(); soot_ghost(); bulb_ring(); damp(); grease()
    ambientcg()


if __name__ == "__main__":
    main()
