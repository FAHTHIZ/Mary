#!/usr/bin/env python3
"""Paul Orris, the player: one skinned body for his own eyes and for every mirror (R16-7, P8).

    python3 tools/make_paul.py [--victus PATH]

PRODUCTION_BIBLE section 7.2: "Seen only in mirrors and through his hands. 1.80 m,
heavy-shouldered, a flannel shirt over a Calder Works union T-shirt, jeans, work boots (he slept
in them). His reflection must match his body exactly."

Built from the CC0 MakeHuman base mesh through `victus human` (VICTUS MIMIC, ADR-0423/0425):
a 38-year-old man (tools/paul.mhm), 1.80 m, rigged with the VICTUS humanoid skeleton and the
starter clip library (Idle, Walk, Crouch_Idle, Crouch_Walk ...), so the engine's Animator, IK and
hand poses drive him like any VICTUS character. This tool then dresses him:

- every vertex is given to a region by the joint that weighs most on it (head and neck, hands,
  shirt, jeans, boots; the hips split at the belt line), and each region is one primitive with its
  own material;
- the clothes stand off the skin along the normal (shirt 9 mm, jeans 6 mm, boots 14 mm), shared
  boundary vertices take the smaller offset so the cuff, the collar, the waist and the boot tops
  close on the body without a crack;
- the cloth gets real-scale tiling UVs (the MakeHuman atlas is ~1.76 m per UV unit on the torso)
  and our own procedural textures: a faded green-and-navy flannel twill with nap (sheen), washed
  indigo denim twill, oiled brown boot leather, and skin with mottling and subsurface
  transmission. Normal maps come from the same height fields.

- the head and the eyes are painted in 3D on the rest pose and baked to their own UVs (no
  atlas, no photos): short dark-brown hair going back at the temples with a little grey, heavy
  brows, three days of stubble, tired under-eyes, weathered skin; brown irises, a dark pupil,
  sclera a little bloodshot;
- the neckline is cut by height (low at the throat, high at the nape) and the seam vertices put
  on that line, so the collar is one clean edge.

Writes game/assets/models/paul.glb. Flattened primitive order (the scene's mesh_index):
    0 head and neck (ARKit face shapes kept; mesh Paul_Body), then mesh Paul_Clothes:
    1 eyes, 2 hands, 3 shirt, 4 jeans, 5 boots, 6 collar cap.
build_house.py builds two rigs: 0-5 drawn only in reflections (the whole man), and 2-6 drawn only
in the main view (his own eyes see hands, sleeves, legs and boots; the cap closes the neck of the
shirt so looking straight down never shows its inside). Everything here is CC0 or ours (no scans,
no marketplace assets).
"""
from __future__ import annotations

import argparse
import base64
import io
import json
import os
import sys
import struct
import subprocess
import tempfile

import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "game", "assets", "models", "paul.glb")
MHM = os.path.join(ROOT, "tools", "paul.mhm")
DEFAULT_VICTUS = os.environ.get("VICTUS", "victus")

CT = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8, 5122: np.int16, 5120: np.int8}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}

M_PER_UV = 1.76         # measured on the torso of the MakeHuman atlas
WAIST_Y = 0.98          # belt line on a 1.80 m man (the hips joint sits at ~0.99)
BOOT_TOP_Y = 0.17       # 6 in work boots: the jeans end here
BOOT_SHAFT = 0.19       # the shaft top, inside the jeans hem
JEANS_HEM_Y = 0.115     # bootcut jeans break over the boot
OFFSET = {"head": 0.0, "hands": 0.0, "shirt": 0.009, "jeans": 0.006, "boots": 0.014}
COLLAR_FRONT = 1.475    # the open collar at the throat (m above the soles)
COLLAR_SIDE = 1.515
COLLAR_BACK = 1.555
COLLAR_CURVE = lambda F: ([F.mid[2] - 0.20, F.mid[2] - 0.11, F.mid[2] - 0.05], [COLLAR_BACK, COLLAR_SIDE, COLLAR_FRONT])
TILE_M = {"shirt": 0.16, "jeans": 0.09, "boots": 0.12, "hands": 0.05, "head": 0.05}


# The Strange Face (GAME_DESIGN 6.2, scripts/strange_face.luau): two more faces in his, as blend
# shapes on the head. Each is the same MakeHuman base mesh with other macro sliders, so the
# vertices correspond one to one; the shape is the difference of the two heads, measured from
# the eyes (so a shorter skull does not move his whole head) and faded out down the neck.
#   strangeWalter  his father at 68: Age 0.85, heavier, softer (seen at 30 % from 60 s)
#   strangeMother  an old woman, Mary's mother in the 1943 photograph: female, Age 0.92
STRANGE = {
    "strangeWalter": {"macrodetails/Age": 0.85, "macrodetails-universal/Weight": 0.75,
                      "macrodetails-universal/Muscle": 0.45},
    "strangeMother": {"macrodetails/Gender": 0.0, "macrodetails/Age": 0.92,
                      "macrodetails-universal/Weight": 0.45, "macrodetails-universal/Muscle": 0.30},
}


def strange_heads(victus, tmp):
    """{name: (body positions, eye positions)} for each STRANGE variant of tools/paul.mhm."""
    out = {}
    base = open(MHM).read().splitlines()
    for name, mods in STRANGE.items():
        lines = []
        for ln in base:
            parts = ln.split()
            if len(parts) == 3 and parts[0] == "modifier" and parts[1] in mods:
                ln = f"modifier {parts[1]} {mods[parts[1]]:.6f}"
            lines.append(ln)
        mhm = os.path.join(tmp, name + ".mhm")
        open(mhm, "w").write("\n".join(lines) + "\n")
        src = os.path.join(tmp, name + ".gltf")
        subprocess.run([victus, "human", mhm, "--out", src, "--name", "Paul", "--height", "1.80", "--no-clips"],
                       check=True, stdout=subprocess.DEVNULL)
        g, raw = load_gltf(src)
        prims = g["meshes"][0]["primitives"]
        out[name] = (accessor(g, raw, prims[0]["attributes"]["POSITION"]),
                     accessor(g, raw, prims[1]["attributes"]["POSITION"]))
    return out


def strange_delta(P, F, alt):
    """The difference of one STRANGE head from his, eye-anchored, fading out below the jaw."""
    Pa, Ea = alt
    Fa = Face(Ea)
    d = (Pa - Fa.mid) - (P - F.mid)
    # Full above the chin, nothing at the collar (the neck and the shirt stay his).
    y0 = F.mid[1] - 0.20
    k = np.clip((P[:, 1] - y0) / 0.08, 0, 1)
    k = k * k * (3 - 2 * k)
    return (d * k[:, None]).astype(np.float32)


def no_eyes_delta(P, F, body, names_t, A):
    """90 s and more: no eyes, smooth skin where they were. Worn with eyeBlink on both sides; this
    sinks the closed lids into one surface with the brow and the cheek (the lid crease and the
    bulge of the eyeball go), so the eyeballs can be hidden behind it."""
    tg = body.get("targets", [])
    blink = np.zeros_like(P)
    for side in ("eyeBlinkLeft", "eyeBlinkRight"):
        if side in names_t:
            blink += A(tg[names_t.index(side)]["POSITION"])
    Q = P + blink
    d = np.zeros_like(P)
    for c in (F.eL, F.eR):
        rho = np.hypot((Q[:, 0] - c[0]) / 1.25, Q[:, 1] - c[1])
        w = np.clip(1 - rho / (1.7 * F.r), 0, 1)
        w = w * w * (3 - 2 * w)
        front = Q[:, 2] > c[2] - 2.0 * F.r
        plane = c[2] - 0.25 * F.r - 0.6 * F.r * (rho / (1.7 * F.r)) ** 2
        d[:, 2] += np.where(front, (plane - Q[:, 2]) * w, 0)
    return d.astype(np.float32)


# ------------------------------------------------------------------ glTF in
def load_gltf(path):
    g = json.load(open(path))
    raw = base64.b64decode(g["buffers"][0]["uri"].split(",", 1)[1])
    return g, raw


def accessor(g, raw, i):
    a = g["accessors"][i]
    bv = g["bufferViews"][a["bufferView"]]
    dt = np.dtype(CT[a["componentType"]])
    n = NC[a["type"]]
    off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    stride = bv.get("byteStride") or dt.itemsize * n
    buf = np.frombuffer(raw, dtype=np.uint8, count=stride * (a["count"] - 1) + dt.itemsize * n, offset=off)
    arr = np.lib.stride_tricks.as_strided(buf, shape=(a["count"], dt.itemsize * n), strides=(stride, 1))
    arr = arr.copy().view(dt).reshape(a["count"], n)
    return arr if n > 1 else arr[:, 0]


# ------------------------------------------------------------------ textures (ours, CC0)
def _noise(n, scale, rng, octaves=4):
    """Tileable value noise: sums of bilinearly upsampled random grids that wrap."""
    out = np.zeros((n, n), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        c = max(2, int(scale * 2 ** o))
        grid = rng.random((c, c)).astype(np.float32)
        x = np.arange(n) * c / n
        i0 = np.floor(x).astype(int) % c
        i1 = (i0 + 1) % c
        f = (x - np.floor(x))[None, :]
        f = f * f * (3 - 2 * f)
        rows = grid[i0][:, i0] * (1 - f) + grid[i0][:, i1] * f
        rows2 = grid[i1][:, i0] * (1 - f) + grid[i1][:, i1] * f
        fy = f.T
        out += amp * (rows * (1 - fy) + rows2 * fy)
        tot += amp
        amp *= 0.5
    return out / tot


def _normal_from_height(h, strength):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5
    nx, ny, nz = -dx * strength, -dy * strength, np.ones_like(h)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.stack([nx / ln, ny / ln, nz / ln], -1) * 0.5 + 0.5


def _srgb(lin):
    lin = np.clip(lin, 0, 1)
    return np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)


def _png(arr):
    im = Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8))
    b = io.BytesIO()
    im.save(b, "PNG", optimize=True)
    return b.getvalue()


def flannel(n=512, seed=7):
    """One repeat of a 1990s work flannel: faded hunter green and navy over a dark ground, with
    a red-brown overcheck, woven as a 2/2 twill (the bands alternate warp and weft per thread),
    brushed (low-frequency nap) and washed (fading on the high spots)."""
    rng = np.random.default_rng(seed)
    t = np.arange(n) / n
    # Thread colour along one axis: a sett of stripes (fractions of the repeat).
    def sett(x):
        c = np.zeros((len(x), 3), np.float32) + np.array([0.035, 0.045, 0.040])  # dark ground
        c[(x < 0.34)] = [0.055, 0.115, 0.075]                                     # green block
        c[(x >= 0.46) & (x < 0.80)] = [0.030, 0.042, 0.090]                       # navy block
        c[(x >= 0.385) & (x < 0.41)] = [0.21, 0.055, 0.035]                       # red overcheck
        c[(x >= 0.88) & (x < 0.895)] = [0.30, 0.26, 0.16]                         # thin ochre line
        return c
    warp = sett(t)[None, :, :]
    weft = sett(t)[:, None, :]
    threads = 96
    yy, xx = np.mgrid[0:n, 0:n]
    tw = ((xx * threads // n) + (yy * threads // n)) % 4 < 2          # 2/2 twill
    col = np.where(tw[..., None], warp, weft) * 0.62 + (warp + weft) * 0.19
    fine = ((xx * threads * 2 // n + yy * threads * 2 // n) % 2).astype(np.float32)
    nap = _noise(n, 6, rng)
    fade = _noise(n, 3, rng)
    h = 0.55 * tw + 0.15 * fine + 0.3 * nap
    col = col * (0.82 + 0.3 * nap[..., None]) + 0.018 * fade[..., None]
    return _srgb(col), _normal_from_height(h, 1.6)


def denim(n=512, seed=11):
    """Washed indigo 3/1 twill: indigo warp over a white weft, faded on the ridges."""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:n, 0:n]
    threads = 160
    tw = ((xx * threads // n) - (yy * threads // n)) % 4 != 0
    slub = _noise(n, 24, rng, 2)
    fade = _noise(n, 3, rng)
    indigo = np.array([0.040, 0.065, 0.135])
    white = np.array([0.42, 0.44, 0.47])
    col = np.where(tw[..., None], indigo, white * 0.55 + indigo * 0.45)
    col = col * (0.85 + 0.35 * slub[..., None]) + np.array([0.05, 0.06, 0.07]) * fade[..., None]
    h = 0.7 * tw + 0.3 * slub
    return _srgb(col), _normal_from_height(h, 2.2)


def leather(n=512, seed=13):
    rng = np.random.default_rng(seed)
    grain = _noise(n, 40, rng, 3)
    scuff = _noise(n, 4, rng, 3)
    col = np.array([0.105, 0.060, 0.032])[None, None, :] * (0.75 + 0.5 * grain[..., None])
    col = col + np.array([0.06, 0.05, 0.04]) * np.clip(scuff - 0.55, 0, 1)[..., None] * 2
    return _srgb(col), _normal_from_height(grain, 3.0)


def skin(n=512, seed=17):
    """A man's skin at 38 who works outside in winter: warm base, redder blotches, fine pores."""
    rng = np.random.default_rng(seed)
    blot = _noise(n, 5, rng, 4)
    pores = _noise(n, 90, rng, 1)
    base = np.array([0.50, 0.33, 0.25])
    col = base[None, None, :] * (0.92 + 0.12 * blot[..., None])
    col = col + np.array([0.06, -0.01, -0.01]) * (blot[..., None] - 0.5)
    col = col * (0.97 + 0.06 * pores[..., None])
    return _srgb(col), _normal_from_height(pores, 0.8)



# ------------------------------------------------------------------ painted in 3D, baked to UV
def noise3(Q, freq, seed=0, octaves=3):
    """Value noise on 3D points (metres): hashed lattice, smooth trilinear, octaves summed, 0..1."""
    out, amp, tot = np.zeros(len(Q), np.float32), 1.0, 0.0
    for o in range(octaves):
        X = Q * (freq * 2 ** o) + seed * 17.13
        i = np.floor(X).astype(np.int64)
        f = X - i
        f = f * f * (3 - 2 * f)

        def h(dx, dy, dz):
            n = (i[:, 0] + dx) * 73856093 ^ (i[:, 1] + dy) * 19349663 ^ (i[:, 2] + dz) * 83492791 ^ (seed + o) * 2654435761
            n = (n ^ (n >> 13)) * 1274126177
            return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0

        acc = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                    acc = acc + w * h(dx, dy, dz)
        out += amp * acc
        tot += amp
        amp *= 0.5
    return out / tot


def smooth01(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def bake(P, T, UV, paint, size):
    """Rasterise the triangles in UV space (UVs rescaled to fill the image), find the rest-pose
    point under every texel, and let paint(points) -> (rgb linear, height) colour it there. Returns
    (srgb image, normal image, new UVs). Gutters are grown outward so mips do not bleed black."""
    lo, hi = UV.min(0), UV.max(0)
    uv = (UV - lo) / np.maximum(hi - lo, 1e-9) * 0.96 + 0.02
    px = uv * size - 0.5
    tri_id = np.full((size, size), -1, np.int32)
    bary = np.zeros((size, size, 3), np.float32)
    for k, (a, b, c) in enumerate(T):
        A, B, C = px[a], px[b], px[c]
        x0, y0 = np.floor(np.minimum(np.minimum(A, B), C)).astype(int)
        x1, y1 = np.ceil(np.maximum(np.maximum(A, B), C)).astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, size - 1), min(y1, size - 1)
        if x1 < x0 or y1 < y0:
            continue
        yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]
        d = (B[1] - C[1]) * (A[0] - C[0]) + (C[0] - B[0]) * (A[1] - C[1])
        if abs(d) < 1e-12:
            continue
        w0 = ((B[1] - C[1]) * (xx - C[0]) + (C[0] - B[0]) * (yy - C[1])) / d
        w1 = ((C[1] - A[1]) * (xx - C[0]) + (A[0] - C[0]) * (yy - C[1])) / d
        w2 = 1 - w0 - w1
        m = (w0 >= -0.02) & (w1 >= -0.02) & (w2 >= -0.02)
        tri_id[yy[m], xx[m]] = k
        bary[yy[m], xx[m]] = np.stack([w0[m], w1[m], w2[m]], -1)
    filled = tri_id >= 0
    t = T[tri_id[filled]]
    w = bary[filled]
    Q = (P[t] * w[..., None]).sum(1)
    rgb, height = paint(Q)
    col = np.zeros((size, size, 3), np.float32)
    hmap = np.zeros((size, size), np.float32)
    col[filled], hmap[filled] = rgb, height
    for _ in range(8):   # grow the islands into the gutters
        grow = ~filled
        acc, cnt, hacc = np.zeros_like(col), np.zeros((size, size), np.float32), np.zeros_like(hmap)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            sf = np.roll(filled, (dy, dx), (0, 1))
            acc += np.roll(col, (dy, dx), (0, 1)) * sf[..., None]
            hacc += np.roll(hmap, (dy, dx), (0, 1)) * sf
            cnt += sf
        g = grow & (cnt > 0)
        col[g] = acc[g] / cnt[g][:, None]
        hmap[g] = hacc[g] / cnt[g]
        filled = filled | g
    return _srgb(col), _normal_from_height(hmap, 2.5), uv.astype(np.float32)


class Face:
    """Landmarks in the rest pose, from the eyes (MakeHuman faces +Z)."""
    def __init__(self, eyes_P):
        L, R = eyes_P[eyes_P[:, 0] > 0], eyes_P[eyes_P[:, 0] < 0]
        self.eL = np.array([(L[:, 0].min() + L[:, 0].max()) / 2, (L[:, 1].min() + L[:, 1].max()) / 2, L[:, 2].max()])
        self.eR = self.eL * [-1, 1, 1]
        self.mid = (self.eL + self.eR) / 2
        self.r = (L[:, 0].max() - L[:, 0].min()) / 2   # eyeball radius


def paint_head(F):
    """Paul at 38, 2 AM, fourteen months sober and three days unshaven: short dark-brown hair going
    at the temples with a little grey, heavy brows, stubble on the jaw and lip, tired under-eyes,
    a working man's weathered skin, a sunburnt neck."""
    def paint(Q):
        rel = Q - F.mid
        x, y, z = rel[:, 0], rel[:, 1], rel[:, 2]
        ax = np.abs(x)
        blot = noise3(Q, 22, 1, 3)
        pores = noise3(Q, 900, 2, 1)
        col = np.array([0.50, 0.33, 0.25])[None, :] * (0.90 + 0.16 * blot[:, None])
        col += np.array([0.05, -0.012, -0.012]) * (noise3(Q, 60, 3, 2)[:, None] - 0.5)
        col *= (0.96 + 0.07 * pores[:, None])
        # Weather: redder on the nose, cheeks and the back of the neck.
        red = smooth01(1 - np.hypot(x / 0.05, (y + 0.035) / 0.03)) * (z > -0.02)
        red += smooth01((-z - 0.06) / 0.04) * smooth01((-y - 0.08) / 0.04)
        col = col * (1 - 0.25 * red[:, None]) + col * np.array([1.18, 0.86, 0.80]) * 0.25 * red[:, None]
        # Tired: the skin under the eyes is darker and cooler.
        for e in (F.eL, F.eR):
            d = np.hypot((Q[:, 0] - e[0]) / 0.020, (Q[:, 1] - (e[1] - 0.016)) / 0.009) * (Q[:, 2] > e[2] - 0.03)
            und = smooth01(1 - d) * 0.6
            col *= (1 - und[:, None] * np.array([0.22, 0.30, 0.24]))
        # Brows: heavy, dark brown, hair grown along the brow.
        brow = np.zeros(len(Q), np.float32)
        for e, sgn in ((F.eL, 1), (F.eR, -1)):
            dx = (Q[:, 0] - e[0]) * sgn
            by = e[1] + 0.020 + 0.004 * np.cos(np.clip(dx / 0.03, -1, 1) * 1.3) - 0.004 * np.clip(dx / 0.03, 0, 1)
            band = smooth01(1 - np.abs(Q[:, 1] - by) / 0.0062) * smooth01((dx + 0.022) / 0.006) * smooth01((0.030 - dx) / 0.008)
            brow = np.maximum(brow, band * (Q[:, 2] > e[2] - 0.02))
        strands = np.clip(noise3(Q * [1, 5, 1], 1400, 4, 1) * 1.6 - 0.2, 0, 1)
        hairc = np.array([0.060, 0.043, 0.032])
        b = (brow * (0.55 + 0.45 * strands))[:, None]
        col = col * (1 - 0.85 * b) + hairc * 0.85 * b
        # Stubble: jaw, chin, upper lip and under the jaw, a blue-grey shadow speckled with hairs.
        beard = smooth01((-0.030 - y) / 0.012) * smooth01((0.012 + z) / 0.025) * smooth01((y + 0.17) / 0.02)
        cheek = smooth01((ax - 0.040) / 0.01) * smooth01((-0.050 - y) / 0.01)   # high cheeks stay bare
        beard *= np.where(ax > 0.040, cheek, 1.0)
        lipzone = smooth01(1 - np.hypot(x / 0.024, (y + 0.073) / 0.0075)) * (z > 0.0)
        beard *= (1 - lipzone)
        dots = smooth01((noise3(Q, 2600, 5, 1) - 0.45) / 0.15)
        st = beard * (0.45 + 0.55 * dots)
        col = col * (1 - 0.55 * st[:, None]) + np.array([0.075, 0.062, 0.058]) * 0.55 * st[:, None]
        # Lips: a little darker and redder than the face.
        col = col * (1 - 0.5 * lipzone[:, None]) + col * np.array([1.05, 0.72, 0.70]) * 0.5 * lipzone[:, None]
        # Hair: a short cut. Hairline at the brow ridge, gone back at the temples, down to the nape.
        lim = np.interp(z, [-0.22, -0.14, -0.06, -0.02, 0.02, 0.10], [-0.075, -0.060, -0.010, 0.030, 0.068, 0.066])
        lim = lim + 0.012 * smooth01((ax - 0.022) / 0.02) * smooth01((z + 0.01) / 0.03)   # temples recede
        hair = smooth01((y - lim) / 0.008)
        # Sideburns: the hairline drops in front of the ear, blended in x and z (no hard corner).
        burn = smooth01((ax - 0.056) / 0.008) * smooth01((z + 0.060) / 0.012) * smooth01((-0.012 - z) / 0.012)
        hair = np.maximum(hair, burn * smooth01((y - (lim - 0.050)) / 0.008))
        ear = smooth01((ax - 0.064) / 0.004) * (y < 0.030) * (y > -0.050) * smooth01((-0.058 - z) / 0.006) * (z > -0.11)
        hair *= 1 - ear
        lock = noise3(Q * [1, 0.35, 1], 380, 6, 2)
        fine = noise3(Q * [1, 0.25, 1], 2200, 7, 1)
        grey = (noise3(Q, 3000, 8, 1) > 0.80) * smooth01((ax - 0.05) / 0.02) * 0.6
        hc = hairc * (0.65 + 0.7 * lock[:, None]) * (0.8 + 0.4 * fine[:, None])
        hc = hc * (1 - grey[:, None]) + np.array([0.30, 0.29, 0.27]) * grey[:, None]
        cover = hair * np.clip(0.80 + 0.25 * fine, 0, 1)
        col = col * (1 - cover[:, None]) + hc * cover[:, None]
        height = 0.3 * pores + hair * (0.4 * lock + 0.6 * fine) + 0.4 * brow * strands + 0.2 * st
        return col, height
    return paint


def paint_eyes(F):
    """A brown iris with a darker limbal ring and a dark pupil, sclera off-white and a little
    bloodshot (he has not slept), for each eye about its own centre."""
    def paint(Q):
        e = np.where((Q[:, 0] > 0)[:, None], F.eL, F.eR)
        d = np.hypot(Q[:, 0] - e[:, 0], Q[:, 1] - e[:, 1]) / F.r    # 0 at the pupil, 1 at the rim
        front = Q[:, 2] > e[:, 2] - 0.6 * F.r
        sclera = np.array([0.62, 0.56, 0.52]) * (1 - 0.15 * smooth01((d - 0.55) / 0.4))[:, None]
        vein = smooth01((noise3(Q * [1, 1, 1], 700, 9, 2) - 0.62) / 0.06) * smooth01((d - 0.45) / 0.3)
        sclera = sclera * (1 - 0.35 * vein[:, None]) + np.array([0.45, 0.10, 0.08]) * 0.35 * vein[:, None]
        rad = noise3(np.stack([np.arctan2(Q[:, 1] - e[:, 1], Q[:, 0] - e[:, 0]) * 0.02, d * 0.002, Q[:, 2] * 0], 1), 600, 10, 2)
        iris = np.array([0.13, 0.075, 0.035]) * (0.6 + 0.8 * rad[:, None])
        iris = iris * (1 - 0.6 * smooth01((d - 0.36) / 0.06))[:, None]          # limbal ring
        IR, PR = 0.42, 0.15
        col = np.where(((d < IR) & front)[:, None], iris, sclera)
        col = np.where(((d < PR) & front)[:, None], np.array([0.012, 0.010, 0.010]), col)
        height = np.where((d < IR) & front, 0.2 * rad, 0.0)
        return col, height
    return paint


# ------------------------------------------------------------------ the body
def regions(names, P, J, W):
    dom = np.array([names[j] for j in J[np.arange(len(J)), W.argmax(1)]])
    reg = np.full(len(P), "shirt", dtype=object)
    head = np.isin(dom, ["Head", "Jaw", "Neck", "Eye.L", "Eye.R"])
    hand = np.array([d.startswith(("Hand", "Thumb", "Index", "Middle", "Ring", "Pinky")) for d in dom])
    legs = np.array([d.startswith(("UpperLeg", "LowerLeg")) for d in dom])
    feet = np.array([d.startswith(("Foot", "Toe")) for d in dom])
    hips = dom == "Hips"
    reg[head] = "head"
    reg[hand] = "hands"
    reg[legs | (hips & (P[:, 1] < WAIST_Y))] = "jeans"
    reg[feet | (legs & (P[:, 1] < JEANS_HEM_Y))] = "boots"
    return reg


def compact(g, blob):
    """Drop the buffer views nothing uses any more (the undressed body), so the .glb carries only
    the dressed primitives, the eyes, the skin, the clips and the images."""
    used_acc = set()
    for m in g["meshes"]:
        for p in m["primitives"]:
            used_acc.update(p["attributes"].values())
            if "indices" in p:
                used_acc.add(p["indices"])
            for t in p.get("targets", []):
                used_acc.update(t.values())
    for s in g.get("skins", []):
        if "inverseBindMatrices" in s:
            used_acc.add(s["inverseBindMatrices"])
    for a in g.get("animations", []):
        for sm in a["samplers"]:
            used_acc.update((sm["input"], sm["output"]))
    acc_map, new_acc = {}, []
    for i in sorted(used_acc):
        acc_map[i] = len(new_acc)
        new_acc.append(g["accessors"][i])
    used_views = sorted({a["bufferView"] for a in new_acc} | {im["bufferView"] for im in g.get("images", [])})
    out, view_map, new_views = bytearray(), {}, []
    for v in used_views:
        bv = dict(g["bufferViews"][v])
        while len(out) % 4:
            out.append(0)
        start = bv.get("byteOffset", 0)
        chunk = blob[start:start + bv["byteLength"]]
        bv["byteOffset"] = len(out)
        out.extend(chunk)
        view_map[v] = len(new_views)
        new_views.append(bv)
    while len(out) % 4:
        out.append(0)
    for a in new_acc:
        a["bufferView"] = view_map[a["bufferView"]]
    for im in g.get("images", []):
        im["bufferView"] = view_map[im["bufferView"]]
    g["accessors"], g["bufferViews"] = new_acc, new_views
    for m in g["meshes"]:
        for p in m["primitives"]:
            p["attributes"] = {k: acc_map[v] for k, v in p["attributes"].items()}
            if "indices" in p:
                p["indices"] = acc_map[p["indices"]]
            p["targets"] = [{k: acc_map[v] for k, v in t.items()} for t in p.get("targets", [])]
            if not p["targets"]:
                del p["targets"]
    for s in g.get("skins", []):
        if "inverseBindMatrices" in s:
            s["inverseBindMatrices"] = acc_map[s["inverseBindMatrices"]]
    for a in g.get("animations", []):
        for sm in a["samplers"]:
            sm["input"], sm["output"] = acc_map[sm["input"]], acc_map[sm["output"]]
    return out


def boots_prim(P, T, tri_reg, names, add, material):
    """A pair of six-inch leather work boots, lofted along each foot: superellipse sections from a
    squared heel through a tall shaft round the ankle to a rounded, lower toe box, a welt standing
    proud at the sole, the sole flat on the floor. Skinned to Foot, Toe and LowerLeg."""
    pos_all, tri_all, uv_all, j_all, w_all = [], [], [], [], []
    N, M = 36, 28
    for side, sgn in (("L", 1), ("R", -1)):
        foot = np.unique(T[tri_reg == "boots"])
        foot = foot[(P[foot, 0] * sgn) > 0]
        B = P[foot]
        low = B[B[:, 1] < 0.035]
        c = low[:, [0, 2]].mean(0)
        cov = np.cov((low[:, [0, 2]] - c).T)
        w_, v_ = np.linalg.eigh(cov)
        ax = v_[:, -1] if v_[1, -1] > 0 else -v_[:, -1]            # toward the toes (+Z)
        lat = np.array([ax[1], -ax[0]])
        tt = (low[:, [0, 2]] - c) @ ax
        ll = (low[:, [0, 2]] - c) @ lat
        t0, t1 = tt.min() - 0.014, tt.max() + 0.020
        W = (ll.max() - ll.min()) + 0.026
        lc = (ll.max() + ll.min()) / 2
        ank = P[((P[:, 0] * sgn) > 0.05) & (P[:, 1] > 0.12) & (P[:, 1] < 0.16)]
        ac = ank[:, [0, 2]].mean(0)
        at = (ac - c) @ ax
        aw = max(np.ptp((ank[:, [0, 2]] - ac) @ lat), np.ptp((ank[:, [0, 2]] - ac) @ ax)) / 2 + 0.017
        L = t1 - t0
        base = len(pos_all) and sum(len(p) for p in pos_all)
        pts, uvs, js, ws = [], [], [], []
        jf, jt, jl = names.index(f"Foot.{side}"), names.index(f"Toe.{side}"), names.index(f"LowerLeg.{side}")
        for i in range(N + 1):
            u = i / N
            tpos = t0 + u * L
            e = 2 * u - 1
            plan = (1 - abs(e) ** (3.6 if e < 0 else 2.6)) ** (1 / (3.6 if e < 0 else 2.6))
            ua = (at - t0) / L                                      # the ankle's place along the boot
            shaft = smooth01((ua + 0.36 - u) / 0.42)                  # 1 over the heel and ankle
            hgt = 0.085 + (BOOT_SHAFT - 0.085) * shaft
            hgt *= (0.55 + 0.45 * plan ** 0.5) if u > 0.5 else 1.0
            hw = (W / 2) * plan * (1 - 0.18 * shaft) + aw * 0.18 * shaft * plan
            centre_l = lc * (1 - shaft) + ((ac - c) @ lat) * shaft
            for k in range(M):
                th = 2 * np.pi * k / M
                cx, cy = np.cos(th), np.sin(th)
                xx = np.sign(cx) * abs(cx) ** (2 / 3.2) * hw
                yy = hgt / 2 + np.sign(cy) * abs(cy) ** (2 / 3.2) * hgt / 2
                if yy < 0.022:
                    xx *= 1.06                                       # the welt
                yy = max(yy, 0.0)
                xz = c + ax * tpos + lat * (centre_l + xx)
                pts.append((xz[0], yy, xz[1]))
                uvs.append((tpos / TILE_M["boots"] * 1.0, k / M * 0.35 / TILE_M["boots"]))
                toe = smooth01((u - 0.62) / 0.14)
                leg = smooth01((yy - 0.10) / 0.07) * shaft
                wf, wt, wl = (1 - toe) * (1 - leg), toe * (1 - leg), leg
                js.append((jf, jt, jl, 0))
                ws.append((wf, wt, wl, 0))
        tris = []
        for i in range(N):
            for k in range(M):
                a, b = i * M + k, i * M + (k + 1) % M
                c2, d = a + M, b + M
                tris += [(a, c2, b), (b, c2, d)]
        pts = np.array(pts, np.float32)
        tris = np.array(tris)
        cen = pts.mean(0)
        fn = np.cross(pts[tris[:, 1]] - pts[tris[:, 0]], pts[tris[:, 2]] - pts[tris[:, 0]])
        if (np.einsum("ij,ij->i", fn, pts[tris].mean(1) - cen) < 0).mean() > 0.5:
            tris = tris[:, [0, 2, 1]]
        pos_all.append(pts); tri_all.append(tris + base); uv_all.append(np.array(uvs, np.float32))
        j_all.append(np.array(js, np.uint16)); w_all.append(np.array(ws, np.float32))
    pos, tri = np.vstack(pos_all), np.vstack(tri_all)
    nrm = vertex_normals(pos, tri)
    tan = np.zeros((len(pos), 4), np.float32); tan[:, 0] = 1; tan[:, 3] = 1
    print(f"boots  {len(pos):6d} vertices {len(tri):6d} triangles (lofted)")
    return {"attributes": {
        "POSITION": add(pos, 5126, "VEC3", 34962, minmax=True),
        "NORMAL": add(nrm.astype(np.float32), 5126, "VEC3", 34962),
        "TEXCOORD_0": add(np.vstack(uv_all), 5126, "VEC2", 34962),
        "TANGENT": add(tan, 5126, "VEC4", 34962),
        "JOINTS_0": add(np.vstack(j_all), 5123, "VEC4", 34962),
        "WEIGHTS_0": add(np.vstack(w_all), 5126, "VEC4", 34962),
    }, "indices": add(tri.reshape(-1).astype(np.uint32), 5125, "SCALAR", 34963), "material": material}


def collar_cap(P, T, tri_reg, J, W, neck, add, material):
    head, shirt = tri_reg == "head", tri_reg == "shirt"
    owner = {}
    for t, h, sh in zip(T, head, shirt):
        if not (h or sh):
            continue
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            owner.setdefault((min(a, b), max(a, b)), []).append(("h" if h else "s", a, b))
    edges = [next(o for o in v if o[0] == "s")[1:] for v in owner.values()
             if len(v) == 2 and {o[0] for o in v} == {"h", "s"}]
    ring = np.unique(np.array(edges).reshape(-1))
    c = P[ring].mean(0)
    pos = np.vstack([P[ring], c[None]]).astype(np.float32)
    at = {v: i for i, v in enumerate(ring)}
    tris = []
    for a, b in edges:
        ia, ib, ic = at[a], at[b], len(ring)
        if np.cross(pos[ib] - pos[ia], pos[ic] - pos[ia])[1] < 0:
            ia, ib = ib, ia
        tris.append((ia, ib, ic))
    jj = np.vstack([J[ring], [[neck, 0, 0, 0]]]).astype(np.uint16)
    ww = np.vstack([W[ring], [[1, 0, 0, 0]]]).astype(np.float32)
    n = len(pos)
    print(f"collar {len(ring):4d} ring vertices")
    return {"attributes": {
        "POSITION": add(pos, 5126, "VEC3", 34962, minmax=True),
        "NORMAL": add(np.tile([0, 1, 0], (n, 1)).astype(np.float32), 5126, "VEC3", 34962),
        "TEXCOORD_0": add((pos[:, [0, 2]] * 6).astype(np.float32), 5126, "VEC2", 34962),
        "TANGENT": add(np.tile([1, 0, 0, 1], (n, 1)).astype(np.float32), 5126, "VEC4", 34962),
        "JOINTS_0": add(jj, 5123, "VEC4", 34962),
        "WEIGHTS_0": add(ww, 5126, "VEC4", 34962),
    }, "indices": add(np.array(tris, np.uint32).reshape(-1), 5125, "SCALAR", 34963), "material": material}


def vertex_normals(P, T):
    n = np.zeros_like(P)
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    for k in range(3):
        np.add.at(n, T[:, k], fn)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--victus", default=DEFAULT_VICTUS)
    args = ap.parse_args()

    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, "paul.gltf")
        subprocess.run([args.victus, "human", MHM, "--out", src, "--name", "Paul", "--height", "1.80"],
                       check=True)
        g, raw = load_gltf(src)
        alts = strange_heads(args.victus, tmp)

    A = lambda i: accessor(g, raw, i)
    mesh = g["meshes"][0]
    body, eyes = mesh["primitives"][0], mesh["primitives"][1]
    at = body["attributes"]
    P, N, UV = A(at["POSITION"]), A(at["NORMAL"]), A(at["TEXCOORD_0"])
    TAN, J, W = A(at["TANGENT"]), A(at["JOINTS_0"]), A(at["WEIGHTS_0"])
    T = A(body["indices"]).reshape(-1, 3)
    names = [g["nodes"][j]["name"] for j in g["skins"][0]["joints"]]

    reg = regions(names, P, J, W)
    F = Face(A(eyes["attributes"]["POSITION"]))
    # The collar: by height, not by joint, so the neckline is one clean line (the joint weights
    # make a ragged edge). Low at the throat, high at the nape, as a work shirt sits open.
    neckish = (np.abs(P[:, 0]) < 0.085) & (P[:, 1] > F.mid[1] - 0.30) & np.isin(reg, ["head", "shirt"])
    collar = np.interp(P[:, 2], *COLLAR_CURVE(F))
    reg[neckish] = np.where(P[neckish, 1] > collar[neckish], "head", "shirt")
    # A triangle belongs to the region most of its corners are in (head wins ties at the collar
    # so the main view never shows the inside of the neck).
    order = ["head", "hands", "shirt", "jeans", "boots"]
    tri_reg = []
    for t in T:
        r = [reg[i] for i in t]
        best = max(set(r), key=lambda x: (r.count(x), x == "head"))
        tri_reg.append(best)
    tri_reg = np.array(tri_reg, dtype=object)
    # At the neckline go by the triangle's centre instead (corner votes leave a sawtooth), then put
    # the vertices of the seam on the collar line itself.
    cen = P[T].mean(1)
    tn = neckish[T].all(1)
    ccol = np.interp(cen[:, 2], *COLLAR_CURVE(F))
    tri_reg[tn] = np.where(cen[tn, 1] > ccol[tn], "head", "shirt")
    seam = np.intersect1d(T[tri_reg == "head"], T[tri_reg == "shirt"])
    P = P.copy()
    P[seam, 1] = np.interp(P[seam, 2], *COLLAR_CURVE(F))
    # The jeans hem the same way: one straight edge at JEANS_HEM_Y.
    legish = np.isin(reg, ["jeans", "boots"])[T].all(1) & (np.abs(cen[:, 1] - JEANS_HEM_Y) < 0.05)
    tri_reg[legish] = np.where(cen[legish, 1] > JEANS_HEM_Y, "jeans", "boots")
    hseam = np.intersect1d(T[tri_reg == "jeans"], T[tri_reg == "boots"])
    P[hseam, 1] = JEANS_HEM_Y

    # Offsets: each vertex takes the smallest offset of the regions whose triangles use it, so a
    # shirt cuff closes on the wrist and the collar on the neck.
    off = np.full(len(P), 1.0, np.float32)
    for r in order:
        idx = np.unique(T[tri_reg == r])
        off[idx] = np.minimum(off[idx], OFFSET[r])
    # Then soften the step one ring in, so the hem reads as cloth turning onto the body.
    nrm = vertex_normals(P, T)
    P2 = P + nrm * off[:, None]
    # Bootcut jeans: the leg opens out over the boot shaft below the calf.
    hem = np.isin(np.arange(len(P)), np.unique(T[tri_reg == "jeans"])) & (P[:, 1] < 0.34)
    flare = np.clip((0.34 - P[:, 1]) / (0.34 - JEANS_HEM_Y), 0, 1) ** 1.4 * 0.034
    P2[hem] += nrm[hem] * flare[hem, None]

    # ---- new buffer: the original (skins, animations, eyes) plus our primitives and images.
    blob = bytearray(raw)
    views, accs = g["bufferViews"], g["accessors"]

    def pad():
        while len(blob) % 4:
            blob.append(0)

    def add(arr, comp, typ, target=None, minmax=False):
        pad()
        arr = np.ascontiguousarray(arr)
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": arr.nbytes, **({"target": target} if target else {})})
        blob.extend(arr.tobytes())
        a = {"bufferView": len(views) - 1, "componentType": comp, "count": int(arr.shape[0]), "type": typ}
        if minmax:
            a["min"] = arr.min(0).tolist()
            a["max"] = arr.max(0).tolist()
        accs.append(a)
        return len(accs) - 1

    def add_image(png, name):
        pad()
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(png)})
        blob.extend(png)
        g.setdefault("images", []).append({"name": name, "mimeType": "image/png", "bufferView": len(views) - 1})
        g.setdefault("textures", []).append({"source": len(g["images"]) - 1, "sampler": 0})
        return len(g["textures"]) - 1

    g["samplers"] = [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}]
    mats = g["materials"]          # 0 Paul_Skin, 1 Paul_Eye
    tex = {}
    for key, fn in (("shirt", flannel), ("jeans", denim), ("boots", leather), ("skin", skin)):
        c, n = fn()
        tex[key] = (add_image(_png(c), f"paul_{key}_color"), add_image(_png(n), f"paul_{key}_normal"))

    head_T = T[tri_reg == "head"]
    head_vid, head_inv = np.unique(head_T, return_inverse=True)
    hc, hn, head_uv = bake(P2[head_vid], head_inv.reshape(-1, 3), UV[head_vid], paint_head(F), 1024)
    tex["face"] = (add_image(_png(hc), "paul_face_color"), add_image(_png(hn), "paul_face_normal"))
    eat = eyes["attributes"]
    eT = A(eyes["indices"]).reshape(-1, 3)
    ec, en, eye_uv = bake(A(eat["POSITION"]), eT, A(eat["TEXCOORD_0"]), paint_eyes(F), 256)
    tex["eye"] = (add_image(_png(ec), "paul_eye_color"), add_image(_png(en), "paul_eye_normal"))

    def material(name, key, rough, sheen=None, transmission=None):
        m = {"name": name, "pbrMetallicRoughness": {"baseColorTexture": {"index": tex[key][0]},
                                                    "metallicFactor": 0, "roughnessFactor": rough},
             "normalTexture": {"index": tex[key][1], "scale": 1.0}}
        ext = {}
        if sheen:
            ext["KHR_materials_sheen"] = {"sheenColorFactor": sheen, "sheenRoughnessFactor": 0.6}
        if transmission:
            ext["KHR_materials_diffuse_transmission"] = {"diffuseTransmissionFactor": transmission[0],
                                                         "diffuseTransmissionColorFactor": transmission[1]}
        if ext:
            m["extensions"] = ext
        mats.append(m)
        return len(mats) - 1

    mat = {
        "head": material("Paul_Skin", "face", 0.50, transmission=(0.25, [0.9, 0.35, 0.22])),
        "eye": material("Paul_Eye", "eye", 0.12),
        "hands": material("Paul_Hands", "skin", 0.55, transmission=(0.3, [0.9, 0.35, 0.22])),
        "shirt": material("Paul_Flannel", "shirt", 0.92, sheen=[0.22, 0.24, 0.22]),
        "jeans": material("Paul_Denim", "jeans", 0.88, sheen=[0.10, 0.12, 0.16]),
        "boots": material("Paul_Boot_Leather", "boots", 0.55),
    }
    used = set()
    for e in ("KHR_materials_sheen", "KHR_materials_diffuse_transmission"):
        if any(e in m.get("extensions", {}) for m in mats):
            used.add(e)
    g["extensionsUsed"] = sorted(set(g.get("extensionsUsed", [])) | used)

    prims = []
    for r in order:
        if r == "boots":
            # Work boots are lofted over the foot (the MakeHuman foot has toes and reads as a sock).
            prims.append((r, boots_prim(P, T, tri_reg, names, add, mat[r])))
            continue
        tris = T[tri_reg == r]
        if not len(tris):
            raise SystemExit(f"region {r} is empty")
        vid, inv = np.unique(tris, return_inverse=True)
        k = M_PER_UV / TILE_M[r]
        uv = UV[vid] * (k if r in ("shirt", "jeans", "boots") else 1.0)
        if r == "hands":
            uv = UV[vid] * (M_PER_UV / TILE_M[r])
        if r == "head":
            assert np.array_equal(vid, head_vid)
            uv = head_uv
        attrs = {
            "POSITION": add(P2[vid].astype(np.float32), 5126, "VEC3", 34962, minmax=True),
            "NORMAL": add(nrm[vid].astype(np.float32), 5126, "VEC3", 34962),
            "TEXCOORD_0": add(uv.astype(np.float32), 5126, "VEC2", 34962),
            "TANGENT": add(TAN[vid].astype(np.float32), 5126, "VEC4", 34962),
            "JOINTS_0": add(J[vid].astype(np.uint16), 5123, "VEC4", 34962),
            "WEIGHTS_0": add(W[vid].astype(np.float32), 5126, "VEC4", 34962),
        }
        prim = {"attributes": attrs, "indices": add(inv.reshape(-1).astype(np.uint32), 5125, "SCALAR", 34963),
                "material": mat[r]}
        if r == "head":
            # Keep the ARKit face shapes on the head (Expression, Eyes, lip sync), restricted to
            # the head's vertices.
            tg = []
            for t in body.get("targets", []):
                tg.append({k: add(A(v)[vid].astype(np.float32), 5126, "VEC3", 34962, minmax=(k == "POSITION"))
                           for k, v in t.items()})
            # The Strange Face shapes, after the ARKit ones (their normals left to the engine: zero).
            names_t = g["meshes"][0].get("extras", {}).get("targetNames", [])
            for nm in list(STRANGE) + ["strangeNoEyes"]:
                if nm == "strangeNoEyes":
                    dP = no_eyes_delta(P2, F, body, names_t, A)
                else:
                    dP = strange_delta(P2, F, alts[nm])
                tg.append({"POSITION": add(dP[vid], 5126, "VEC3", 34962, minmax=True),
                           "NORMAL": add(np.zeros((len(vid), 3), np.float32), 5126, "VEC3", 34962)})
            prim["targets"] = tg
        prims.append((r, prim))
        print(f"{r:6s} {len(vid):6d} vertices {len(tris):6d} triangles")
    # The eyes: same mesh, the baked iris and sclera on their own UVs.
    eyes = dict(eyes, attributes=dict(eat, TEXCOORD_0=add(eye_uv, 5126, "VEC2", 34962)), material=mat["eye"])
    eyes.pop("targets", None)

    # The collar cap (primitive 6, the first-person copy only): with the head not drawn in his own
    # view, looking straight down would show the inside of the shirt through the neck. A fan of
    # flannel across the neckline, skinned like the collar and the neck, closes it.
    cap_prim = collar_cap(P2, T, tri_reg, J, W, names.index("Neck"), add, mat["shirt"])

    # glTF wants every primitive of a mesh to carry the same morph targets, so the head (with the
    # face shapes) is one mesh on the Paul_Body node (the Face_* clips animate its weights) and the
    # rest a second skinned mesh on a sibling node. Flattened: 0 head and neck, 1 eyes, 2 hands,
    # 3 shirt, 4 jeans, 5 boots.
    mesh["primitives"] = [prims[0][1]]
    mesh["name"] = "Paul_Body"
    tn = mesh.setdefault("extras", {}).setdefault("targetNames", [])
    tn += [nm for nm in list(STRANGE) + ["strangeNoEyes"] if nm not in tn]
    if "weights" in mesh:
        mesh["weights"] = list(mesh["weights"]) + [0.0] * (len(tn) - len(mesh["weights"]))
    # The Face_* clips key every target's weight per frame: widen them with zeros for the new ones
    # (glTF: sampler output = keys x targets).
    n_old = len(body.get("targets", []))
    for an in g.get("animations", []):
        for ch in an["channels"]:
            if ch["target"]["path"] != "weights":
                continue
            s = an["samplers"][ch["sampler"]]
            keys = g["accessors"][s["input"]]["count"]
            w = np.asarray(A(s["output"]), np.float32).reshape(keys, n_old)
            w = np.concatenate([w, np.zeros((keys, len(tn) - n_old), np.float32)], axis=1)
            s["output"] = add(w.reshape(-1), 5126, "SCALAR", None)
    g["meshes"].append({"name": "Paul_Clothes", "primitives": [eyes] + [p for _, p in prims[1:]] + [cap_prim]})
    body_node = next(i for i, n in enumerate(g["nodes"]) if n.get("mesh") == 0)
    g["nodes"].append({"name": "Paul_Clothes", "mesh": len(g["meshes"]) - 1, "skin": g["nodes"][body_node]["skin"]})
    rig = next(n for n in g["nodes"] if body_node in n.get("children", []))
    rig["children"].insert(rig["children"].index(body_node) + 1, len(g["nodes"]) - 1)

    blob = compact(g, blob)
    g["buffers"] = [{"byteLength": len(blob)}]
    g.setdefault("asset", {})["generator"] = "MARY tools/make_paul.py on VICTUS MIMIC"
    js = json.dumps(g, separators=(",", ":")).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    out = struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(blob))
    out += struct.pack("<II", len(js), 0x4E4F534A) + js
    out += struct.pack("<II", len(blob), 0x004E4942) + bytes(blob)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "wb") as f:
        f.write(out)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import level_crouch  # the stock kneel floats one boot; plant both (D-99)
    level_crouch.level(OUT, "R")
    print(f"wrote {os.path.relpath(OUT, ROOT)} ({len(out) / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
