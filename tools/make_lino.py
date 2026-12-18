#!/usr/bin/env python3
"""Mary's kitchen floor: 1979 embossed sheet vinyl, made from nothing (CC0, ours).

    python3 tools/make_lino.py

Writes game/assets/library/mary/lino_1979/ (colour, normal, ORM at 1024 px, a .vmat and .meta
files). The texture covers 4 x 4 twelve-inch squares (1.219 m), seamless: every noise field is
made in the frequency domain, so it wraps. The look (design/PRODUCTION_BIBLE.md §3.2): a cream
1970s vinyl with harvest-gold and brown chips, an embossed warm-grey "grout", a faint gloss
that is worn off in broad patches, and the yellowing of twenty years of wax.
The Poly Haven terracotta tile it replaces could not be tinted back to lino.
"""
import json, os, uuid
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "game", "assets", "library", "mary", "lino_1979")
N = 1024
TILES = 4
NS = uuid.UUID("6d617279-0000-4000-8000-141800000000")
rng = np.random.default_rng(1979)


def noise(scale_px, power=1.0):
    """Periodic band-limited noise in [0, 1]: white noise filtered around 1/scale_px."""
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


y, x = np.mgrid[0:N, 0:N].astype(float)
cell = N / TILES
# Distance to the nearest seam, in px (the emboss is about 3 mm on a 305 mm square).
dx = np.minimum(x % cell, cell - x % cell)
dy = np.minimum(y % cell, cell - y % cell)
seam = np.minimum(dx, dy)
groove = np.clip(1 - seam / 4.5, 0, 1) ** 1.5            # 1 at the seam
# A rounded emboss inside each square: an inset border 18 % in, the 1970s "Solarian" look.
ix, iy = (x % cell) / cell, (y % cell) / cell
inset = np.minimum(np.minimum(ix, 1 - ix), np.minimum(iy, 1 - iy))
ring = np.exp(-((inset - 0.16) / 0.012) ** 2)

# Each square is a slightly different batch of colour.
tid = (np.floor(x / cell) + TILES * np.floor(y / cell)).astype(int)
shade = rng.normal(0, 0.025, TILES * TILES)[tid]

cream = np.array([0.62, 0.55, 0.40])      # linear, after the wax has yellowed
gold = np.array([0.55, 0.36, 0.08])       # harvest gold chips
brown = np.array([0.20, 0.13, 0.07])
grout = np.array([0.30, 0.27, 0.22])

mottle = noise(90) * 0.6 + noise(22) * 0.4
col = cream[None, None, :] * (0.88 + 0.22 * mottle[..., None] + shade[..., None])
cg, cb = noise(5, 0.5), noise(4, 0.5)
chips_g = cg > np.quantile(cg, 0.90)
chips_b = cb > np.quantile(cb, 0.95)
col[chips_g] = col[chips_g] * 0.4 + gold * 0.6
col[chips_b] = col[chips_b] * 0.35 + brown * 0.65
col = col * (1 - 0.10 * ring[..., None])
col = col * (1 - groove[..., None]) + grout * groove[..., None]
# Dirt that collects in the seams and the emboss, and a darker traffic path down the middle.
dirt = noise(40)
path = noise(160)            # wear in broad, unrepeating-looking patches (the texture repeats every 1.2 m)
grime = np.clip(0.14 * dirt + 0.22 * groove + 0.08 * ring + 0.10 * path, 0, 0.5)
col = col * (1 - grime[..., None])
col = np.clip(col, 0, 1)

# Height: the seams pressed in, the inset ring raised slightly, a fine orange-peel texture.
h = -groove * 1.0 + ring * 0.25 + (noise(3, 0.5) - 0.5) * 0.08
gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5
gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5
s = 2.2
nrm = np.stack([-gx * s, -gy * s, np.ones_like(h)], -1)
nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)

# ORM: occlusion in the seams; the wax gloss is worn off where people walked.
occ = 1 - 0.55 * groove - 0.1 * ring
rough = np.clip(0.38 + 0.25 * path * noise(30) + 0.35 * groove + 0.1 * dirt, 0.2, 0.95)
orm = np.stack([occ, rough, np.zeros_like(h)], -1)

os.makedirs(OUT, exist_ok=True)


def save(name, arr, srgb_tex):
    p = os.path.join(OUT, name)
    Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8)).save(p, optimize=True)
    u = str(uuid.uuid5(NS, "lino_1979/" + name))
    json.dump({"victus_meta": 1, "uuid": u, "importer": "texture",
               "settings": {"srgb": srgb_tex, "mipmaps": True, "max_size": 4096, "flip_y": False,
                            "filter": "linear", "compression": "auto"}},
              open(p + ".meta", "w"), indent=2)
    return u


uc = save("lino_1979_color.png", srgb(col), True)
un = save("lino_1979_normal.png", nrm * 0.5 + 0.5, False)
uo = save("lino_1979_orm.png", orm, False)
mat = {"victus_material": 1, "base_color": [1, 1, 1, 1], "base_color_texture": uc,
       "metallic": 1, "roughness": 1, "metallic_roughness_texture": uo, "normal_texture": un,
       "normal_scale": 1, "emissive": [0, 0, 0], "emissive_strength": 1, "emissive_texture": None,
       "alpha_cutoff": 0, "uv_scale": [1, 1], "uv_offset": [0, 0], "filter": "linear", "unlit": False,
       "double_sided": False, "shader": None, "shader_params": [], "vertex_alpha": "opacity",
       "coverage_response": 1, "blend": "opaque", "occlusion_strength": 1}
json.dump(mat, open(os.path.join(OUT, "lino_1979.vmat"), "w"), indent=2)
json.dump({"victus_meta": 1, "uuid": str(uuid.uuid5(NS, "lino_1979/vmat")), "importer": "", "settings": {}},
          open(os.path.join(OUT, "lino_1979.vmat.meta"), "w"), indent=2)
json.dump({"name": "1979 embossed sheet vinyl", "author": "Mary (tools/make_lino.py)", "license": "CC0-1.0",
           "size_m": 0.3048 * TILES, "note": "procedural, no source images"},
          open(os.path.join(OUT, "provenance.json"), "w"), indent=2)
print("wrote", OUT)
