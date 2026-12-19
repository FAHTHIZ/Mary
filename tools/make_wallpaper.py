#!/usr/bin/env python3
"""The house's wallpapers, made from nothing (CC0, ours). research/17 section 3.

    python3 tools/make_wallpaper.py

Writes game/assets/library/mary/wallpaper_<name>/ (colour, normal, ORM at 1024 px, a .vmat and
.meta files). Each texture is one American roll width square (20.5 in, 0.521 m) so the seam
between two drops falls on the texture edge, every 52 cm along a wall, as it does on a real wall.
The patterns repeat (the texture is periodic); they are drawn at twice the size and filtered down
so the edges of the ink are soft like a surface print.

  rose     Mary's room: a 1950s rose-sprig on a cream ground with tone-on-tone stripes, the paper
           Mary chose when she furnished the house in the 1950s.
  trellis  Front room and dining room: a 1962 gold leaf trellis on a sage ground.
  stripe   Stair and upstairs hall: a faded brown regency stripe with a small dot.

Every paper has the same ageing: forty years of yellowing, a slightly darker, lifted seam, a
mottle of uneven fading and a few foxing spots. Roughness is paper (0.8), the inks a little less.
"""
import json, math, os, uuid
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LIB = os.path.join(ROOT, "game", "assets", "library", "mary")
N = 1024
SS = 2                          # supersampling for the drawn pattern
ROLL_M = 0.5207                 # 20.5 in
NS = uuid.UUID("6d617279-0000-4000-8000-141800000000")


def noise(rng, scale_px, power=1.0):
    """Periodic band-limited noise in [0, 1]."""
    f = np.fft.fftfreq(N)
    fx, fy = np.meshgrid(f, f)
    r = np.hypot(fx, fy) + 1e-9
    f0 = 1.0 / scale_px
    filt = np.exp(-((np.log(r / f0)) ** 2) / (2 * 0.5 ** 2)) / r ** (power - 1)
    filt[0, 0] = 0
    n = np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((N, N))) * filt))
    n -= n.min()
    return n / max(n.max(), 1e-9)


def srgb(lin):
    return np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.power(np.clip(lin, 0, 1), 1 / 2.4) - 0.055)


def to_srgb8(c):
    return tuple(int(round(float(v) * 255)) for v in srgb(np.array(c)))


def tiled_draw(fn):
    """Draw on a 3x3 tiled canvas so shapes that cross the edge wrap, then crop the middle."""
    M = N * SS
    im = Image.new("L", (M * 3, M * 3), 0)
    d = ImageDraw.Draw(im)
    for ox in (0, M, 2 * M):
        for oy in (0, M, 2 * M):
            fn(d, ox, oy, M)
    im = im.crop((M, M, 2 * M, 2 * M)).filter(ImageFilter.GaussianBlur(SS * 0.6))
    return np.asarray(im.resize((N, N), Image.LANCZOS), dtype=float) / 255.0


def ellipse_rot(d, cx, cy, rx, ry, ang, fill=255, n=24):
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + x * math.cos(ang) - y * math.sin(ang), cy + x * math.sin(ang) + y * math.cos(ang)))
    d.polygon(pts, fill=fill)


# ---------------------------------------------------------------- patterns (masks in [0, 1])
def rose_masks(rng):
    # A half-drop repeat: four columns, four sprigs a column, every other column dropped half a step.
    spots = [((c + 0.5) / 4, (r + 0.25 + 0.5 * (c % 2)) / 4, float(rng.uniform(0, 2 * math.pi)))
             for c in range(4) for r in range(4)]
    jitter = rng.normal(0, 0.006, (len(spots), 2))

    def petals(d, ox, oy, M):
        for (u, v, a), (ju, jv) in zip(spots, jitter):
            cx, cy = ox + (u + ju) * M, oy + (v + jv) * M
            r = 0.022 * M
            for k in range(7):
                t = a + k * 2 * math.pi / 7
                ellipse_rot(d, cx + math.cos(t) * r * 0.55, cy + math.sin(t) * r * 0.55, r * 0.62, r * 0.45, t)
            d.ellipse((cx - r * 0.55, cy - r * 0.55, cx + r * 0.55, cy + r * 0.55), fill=255)

    def hearts(d, ox, oy, M):
        for (u, v, a), (ju, jv) in zip(spots, jitter):
            cx, cy = ox + (u + ju) * M, oy + (v + jv) * M
            r = 0.022 * M
            d.arc((cx - r * 0.5, cy - r * 0.5, cx + r * 0.5, cy + r * 0.5), 20, 300, fill=255, width=int(r * 0.13))
            d.arc((cx - r * 0.25, cy - r * 0.25, cx + r * 0.25, cy + r * 0.25), 200, 120, fill=255, width=int(r * 0.12))

    def leaves(d, ox, oy, M):
        for (u, v, a), (ju, jv) in zip(spots, jitter):
            cx, cy = ox + (u + ju) * M, oy + (v + jv) * M
            r = 0.022 * M
            for s, la in ((1, a + 0.9), (-1, a + 2.6), (1, a - 1.2)):
                lx, ly = cx + math.cos(la) * r * 1.55, cy + math.sin(la) * r * 1.55
                ellipse_rot(d, lx, ly, r * 0.85, r * 0.32, la)
            # the stem, curving away
            sa = a + 1.9
            pts = [(cx + math.cos(sa + 0.25 * k) * r * (1 + 0.45 * k), cy + math.sin(sa + 0.25 * k) * r * (1 + 0.45 * k))
                   for k in range(6)]
            d.line(pts, fill=255, width=int(r * 0.12))
        # small buds between the sprigs
        for (u, v, _) in spots:
            u, v = u + 0.125, v + 0.125
            cx, cy = ox + u * M, oy + v * M
            d.ellipse((cx - 0.008 * M, cy - 0.008 * M, cx + 0.008 * M, cy + 0.008 * M), fill=255)

    def stripes(d, ox, oy, M):
        for k in range(8):
            x = ox + (k + 0.5) / 8 * M
            d.rectangle((x - 0.0025 * M, oy, x + 0.0025 * M, oy + M), fill=255)
            d.rectangle((x + 0.008 * M, oy, x + 0.0105 * M, oy + M), fill=255)

    return {"petal": tiled_draw(petals), "heart": tiled_draw(hearts), "leaf": tiled_draw(leaves),
            "stripe": tiled_draw(stripes)}


def trellis_masks(rng):
    def lattice(d, ox, oy, M):
        n = 3
        w = int(0.006 * M)
        for i in range(-1, n + 2):
            x0 = ox + i * M / n
            d.line((x0, oy, x0 + M / n * n, oy + M), fill=255, width=w)
            d.line((x0, oy, x0 - M / n * n, oy + M), fill=255, width=w)

    def leaves(d, ox, oy, M):
        n = 3
        for i in range(n):
            for j in range(n):
                cx, cy = ox + (i + 0.5) * M / n, oy + (j + 0.5) * M / n
                r = 0.05 * M
                for t in (0.0, math.pi / 2, math.pi, 3 * math.pi / 2):
                    ellipse_rot(d, cx + math.cos(t) * r * 0.55, cy + math.sin(t) * r * 0.55, r * 0.55, r * 0.2, t)
                d.ellipse((cx - r * 0.14, cy - r * 0.14, cx + r * 0.14, cy + r * 0.14), fill=255)

    return {"lattice": tiled_draw(lattice), "leaf": tiled_draw(leaves)}


def stripe_masks(rng):
    def wide(d, ox, oy, M):
        for k in range(4):
            x = ox + (k + 0.25) / 4 * M
            d.rectangle((x, oy, x + 0.045 * M, oy + M), fill=255)

    def thin(d, ox, oy, M):
        for k in range(4):
            x = ox + (k + 0.25) / 4 * M
            for dx in (-0.012, 0.057):
                d.rectangle((x + dx * M, oy, x + (dx + 0.004) * M, oy + M), fill=255)

    def dots(d, ox, oy, M):
        for k in range(4):
            x = ox + (k + 0.25 + 0.125 + 0.0225 / 1) / 4 * M
            for j in range(8):
                y = oy + (j + 0.5 + 0.5 * (k % 2)) / 8 * M
                d.ellipse((x - 0.005 * M, y - 0.005 * M, x + 0.005 * M, y + 0.005 * M), fill=255)

    return {"wide": tiled_draw(wide), "thin": tiled_draw(thin), "dot": tiled_draw(dots)}


PAPERS = {
    # name: (seed, ground linear rgb, [(mask, ink linear rgb, coverage)], mask fn)
    "rose": (1958, [0.60, 0.54, 0.40], rose_masks,
             [("stripe", [0.54, 0.48, 0.35], 0.5), ("leaf", [0.30, 0.34, 0.20], 0.6),
              ("petal", [0.52, 0.22, 0.19], 0.8), ("heart", [0.30, 0.10, 0.09], 0.6)]),
    "trellis": (1962, [0.33, 0.34, 0.22], trellis_masks,
                [("lattice", [0.42, 0.31, 0.11], 0.75), ("leaf", [0.47, 0.36, 0.13], 0.8)]),
    "stripe": (1966, [0.55, 0.49, 0.36], stripe_masks,
               [("wide", [0.40, 0.32, 0.22], 0.55), ("thin", [0.24, 0.17, 0.11], 0.7),
                ("dot", [0.30, 0.20, 0.13], 0.7)]),
}


def make(name):
    seed, ground, masks_fn, inks = PAPERS[name]
    rng = np.random.default_rng(seed)
    masks = masks_fn(rng)
    y, x = np.mgrid[0:N, 0:N].astype(float)
    # Ink: each colour printed with a slight registration offset and uneven take-up.
    col = np.ones((N, N, 3)) * np.array(ground)
    ink_total = np.zeros((N, N))
    for mname, ink, cov in inks:
        m = masks[mname]
        m = np.roll(m, int(rng.integers(-2, 3)), axis=1) * (0.85 + 0.15 * noise(rng, 6))
        a = np.clip(m * cov, 0, 1)[..., None]
        col = col * (1 - a) + np.array(ink) * a
        ink_total = np.maximum(ink_total, a[..., 0])
    # Paper: fine fibre grain, broad fading, yellowing, foxing.
    grain = noise(rng, 2.5, 0.5)
    fade = noise(rng, 220)
    col = col * (0.94 + 0.08 * grain[..., None])
    col = col * (1 - 0.10 * fade[..., None]) + np.array([0.62, 0.52, 0.30]) * 0.10 * fade[..., None]
    fox = noise(rng, 7)
    spots = np.clip((fox - np.quantile(fox, 0.996)) * 40, 0, 1)
    col = col * (1 - 0.35 * spots[..., None]) + np.array([0.32, 0.22, 0.10]) * 0.35 * spots[..., None]
    # The seam: the next drop overlaps 1 mm, catches dirt and lifts at the edge.
    px_per_mm = N / (ROLL_M * 1000)
    dx = np.minimum(x, N - x)
    seam = np.exp(-(dx / (0.8 * px_per_mm)) ** 2)
    col = col * (1 - 0.18 * seam[..., None])
    col = np.clip(col, 0, 1)
    # Height: the grain, ink sits a hair proud, the seam ridge.
    h = (grain - 0.5) * 0.25 + ink_total * 0.25 + seam * 1.2 * (0.7 + 0.3 * noise(rng, 40))
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5
    s = 1.6
    nrm = np.stack([-gx * s, -gy * s, np.ones_like(h)], -1)
    nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
    occ = 1 - 0.25 * seam
    rough = np.clip(0.84 - 0.10 * ink_total + 0.04 * (grain - 0.5), 0.5, 0.95)
    orm = np.stack([occ, rough, np.zeros_like(h)], -1)

    out = os.path.join(LIB, f"wallpaper_{name}")
    os.makedirs(out, exist_ok=True)

    def save(fn, arr, srgb_tex):
        p = os.path.join(out, fn)
        Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8)).save(p, optimize=True)
        u = str(uuid.uuid5(NS, f"wallpaper_{name}/{fn}"))
        json.dump({"victus_meta": 1, "uuid": u, "importer": "texture",
                   "settings": {"srgb": srgb_tex, "mipmaps": True, "max_size": 4096, "flip_y": False,
                                "filter": "linear", "compression": "auto"}},
                  open(p + ".meta", "w"), indent=2)
        return u

    uc = save(f"wallpaper_{name}_color.png", srgb(col), True)
    un = save(f"wallpaper_{name}_normal.png", nrm * 0.5 + 0.5, False)
    uo = save(f"wallpaper_{name}_orm.png", orm, False)
    mat = {"victus_material": 1, "base_color": [1, 1, 1, 1], "base_color_texture": uc,
           "metallic": 1, "roughness": 1, "metallic_roughness_texture": uo, "normal_texture": un,
           "normal_scale": 1, "emissive": [0, 0, 0], "emissive_strength": 1, "emissive_texture": None,
           "alpha_cutoff": 0, "uv_scale": [1, 1], "uv_offset": [0, 0], "filter": "linear", "unlit": False,
           "double_sided": False, "shader": None, "shader_params": [], "vertex_alpha": "opacity",
           "coverage_response": 1, "blend": "opaque", "occlusion_strength": 1}
    json.dump(mat, open(os.path.join(out, f"wallpaper_{name}.vmat"), "w"), indent=2)
    json.dump({"victus_meta": 1, "uuid": str(uuid.uuid5(NS, f"wallpaper_{name}/vmat")), "importer": "", "settings": {}},
              open(os.path.join(out, f"wallpaper_{name}.vmat.meta"), "w"), indent=2)
    json.dump({"name": f"{name} wallpaper", "author": "Mary (tools/make_wallpaper.py)", "license": "CC0-1.0",
               "size_m": ROLL_M, "note": "procedural, no source images"},
              open(os.path.join(out, "provenance.json"), "w"), indent=2)
    print("wrote", out)


if __name__ == "__main__":
    for n in PAPERS:
        make(n)
