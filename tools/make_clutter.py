#!/usr/bin/env python3
"""The small things on every surface (research/17 section 2: clutter density). Made from nothing
(ours, CC0), real sizes in metres, origin at the centre of the footprint on the surface, +y up.

    python3 tools/make_clutter.py

Writes game/assets/models/clutter/<name>.glb. Each part with its own finish is its own glTF mesh
with an embedded material (mesh index = part), so build_house.py places one renderer per part:

  pill_bottle   amber prescription vial (40 dram is too big; this is the 13 dram, 33 x 68 mm),
                a white push-and-turn cap and a paper label (0 body, 1 cap, 2 label)
  tumbler       a pressed-glass tumbler with an inch of water (0 glass, 1 water)
  mug           a 1970s stoneware mug, avocado glaze, with cold coffee (0 mug, 1 coffee)
  saucer        white ironstone saucer (0)
  bowl          white ironstone cereal bowl (0)
  candy_dish    a footed amber pressed-glass dish with ribbon candy, the old ashtray era (0 glass,
                1 candy)
  vigil_candle  a glass vigil light, white wax, burned a third of the way (0 glass, 1 wax)
  call_bell     a brass desk bell on a black base, for calling Paul (0 dome, 1 base, 2 plunger)
  lotion        a pink lotion bottle with a white flip cap (0 bottle, 1 cap)
  newspaper     the Valley Daily News folded in half, 300 x 390 mm, eight sheets thick; the front
                page is drawn here (masthead, headline, halftone photo, six columns) (0 paper)
  envelopes     three letters fanned on top of each other: a white bill, a manila one from the
                county, a blue window envelope (0 white, 1 manila, 2 blue)
  tissue_box    a flat tissue box, pale blue, with a tuft of tissue standing out of it (0 box,
                1 tissue)
"""
import json, os, struct, sys
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from make_props import loft, normals, place, tube  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "game", "assets", "models", "clutter")


def mat(name, rgb, rough, metal=0.0, alpha=1.0):
    m = {"name": name, "pbrMetallicRoughness": {"baseColorFactor": list(rgb) + [alpha],
                                                "metallicFactor": metal, "roughnessFactor": rough},
         "doubleSided": True}
    if alpha < 1:
        m["alphaMode"] = "BLEND"
        m["doubleSided"] = True
    return m


def write(path, parts):
    """parts: list of (name, [(positions, indices[, uvs])], material dict[, png bytes]); one glTF
    mesh each. A part with a png gets it as its base colour map (and needs uvs on every piece)."""
    bin_ = b""
    views, accs, meshes, nodes, mats, images, textures = [], [], [], [], [], [], []
    for k, part in enumerate(parts):
        name, geo, m = part[:3]
        png = part[3] if len(part) > 3 else None
        P, N, I, U, base = [], [], [], [], 0
        for g in geo:
            p, i = g[0], g[1]
            P.append(p), N.append(normals(p, i)), I.append(i + base)
            U.append(g[2] if len(g) > 2 else np.zeros((len(p), 2)))
            base += len(p)
        p, n = np.concatenate(P).astype(np.float32), np.concatenate(N).astype(np.float32)
        i = np.concatenate(I).astype(np.uint32).ravel()
        uv = np.concatenate(U).astype(np.float32)
        if png is not None:
            views.append({"buffer": 0, "byteOffset": len(bin_), "byteLength": len(png)})
            bin_ += png
            while len(bin_) % 4:
                bin_ += b"\0"
            images.append({"bufferView": len(views) - 1, "mimeType": "image/png", "name": name})
            textures.append({"source": len(images) - 1})
            m = dict(m, pbrMetallicRoughness=dict(m["pbrMetallicRoughness"], baseColorTexture={"index": len(textures) - 1}))
        a, av = len(accs), len(views)
        for arr, target in ((p, 34962), (n, 34962), (i, 34963), (uv, 34962)):
            views.append({"buffer": 0, "byteOffset": len(bin_), "byteLength": arr.nbytes, "target": target})
            bin_ += arr.tobytes()
            while len(bin_) % 4:
                bin_ += b"\0"
        accs += [{"bufferView": av, "componentType": 5126, "count": len(p), "type": "VEC3",
                  "min": p.min(axis=0).tolist(), "max": p.max(axis=0).tolist()},
                 {"bufferView": av + 1, "componentType": 5126, "count": len(n), "type": "VEC3"},
                 {"bufferView": av + 2, "componentType": 5125, "count": len(i), "type": "SCALAR"},
                 {"bufferView": av + 3, "componentType": 5126, "count": len(uv), "type": "VEC2"}]
        mats.append(m)
        meshes.append({"name": name, "primitives": [{"attributes": {"POSITION": a, "NORMAL": a + 1, "TEXCOORD_0": a + 3},
                                                      "indices": a + 2, "material": k}]})
        nodes.append({"mesh": k, "name": name})
    gltf = {"asset": {"version": "2.0", "generator": "Mary tools/make_clutter.py"}, "scene": 0,
            "scenes": [{"nodes": list(range(len(nodes)))}], "nodes": nodes, "meshes": meshes,
            "materials": mats, "buffers": [{"byteLength": len(bin_)}], "bufferViews": views, "accessors": accs}
    if images:
        gltf["images"], gltf["textures"] = images, textures
    js = json.dumps(gltf, separators=(",", ":")).encode()
    while len(js) % 4:
        js += b" "
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(bin_)))
        f.write(struct.pack("<II", len(js), 0x4E4F534A) + js)
        f.write(struct.pack("<II", len(bin_), 0x004E4942) + bin_)
    print(f"wrote {os.path.relpath(path, ROOT)}: {len(parts)} parts")


def vessel(outer, wall, floor, seg=48):
    """An open vessel from an outer profile [(y, r)]: up the outside, over the lip, down the
    inside to a floor `floor` thick. One continuous shell, faces outward everywhere."""
    rows = [(outer[0][0], 0.0, 0.0)] + [(y, r, r) for y, r in outer]
    top_y, top_r = outer[-1]
    rows.append((top_y + wall * 0.3, top_r - wall * 0.5, top_r - wall * 0.5))
    inner = [(y, max(r - wall, 0.001)) for y, r in reversed(outer) if y >= outer[0][0] + floor]
    rows += [(y, r, r) for y, r in inner]
    rows.append((outer[0][0] + floor, 0.0, 0.0))
    return loft(rows, 2.0, seg)


def disc(r, y, seg=40):
    return loft([(y, 0.0, 0.0), (y, r, r), (y + 0.0005, r, r), (y + 0.0005, 0.0, 0.0)], 2.0, seg)


def torus_arc(R, r, a0, a1, n=16, seg=12, origin=(0, 0, 0)):
    """A handle: a tube of radius r swept round an arc of radius R in the xy plane."""
    P, I = [], []
    ts = np.linspace(a0, a1, n)
    for t in ts:
        c = np.array([R * np.cos(t), R * np.sin(t), 0.0])
        nrm = np.array([np.cos(t), np.sin(t), 0.0])
        for k in range(seg):
            u = 2 * np.pi * k / seg
            P.append(c + r * (np.cos(u) * nrm + np.sin(u) * np.array([0, 0, 1.0])))
    for j in range(n - 1):
        for k in range(seg):
            a, b = j * seg + k, j * seg + (k + 1) % seg
            c, d = a + seg, b + seg
            I += [[a, c, b], [b, c, d]]
    return np.array(P, np.float32) + np.array(origin, np.float32), np.array(I, np.uint32)


def box(w, h, d, y0=0.0, uv_top=((0, 0), (1, 1)), uv_side=(0.02, 0.02)):
    """An axis box, footprint centred, from y0 up h. The top face takes the uv rectangle uv_top;
    every other face samples one texel (uv_side), the paper edge."""
    x, z = w / 2, d / 2
    y1 = y0 + h
    faces = [  # four corners each, counter-clockwise seen from outside
        [(-x, y1, z), (x, y1, z), (x, y1, -z), (-x, y1, -z)],        # top
        [(-x, y0, -z), (x, y0, -z), (x, y0, z), (-x, y0, z)],        # bottom
        [(-x, y0, z), (x, y0, z), (x, y1, z), (-x, y1, z)],          # +z
        [(x, y0, -z), (-x, y0, -z), (-x, y1, -z), (x, y1, -z)],      # -z
        [(x, y0, z), (x, y0, -z), (x, y1, -z), (x, y1, z)],          # +x
        [(-x, y0, -z), (-x, y0, z), (-x, y1, z), (-x, y1, -z)],      # -x
    ]
    (u0, v0), (u1, v1) = uv_top
    P, I, U = [], [], []
    for k, f in enumerate(faces):
        P += f
        I.append([4 * k, 4 * k + 1, 4 * k + 2, 4 * k, 4 * k + 2, 4 * k + 3])
        U += [(u0, v1), (u1, v1), (u1, v0), (u0, v0)] if k == 0 else [uv_side] * 4
    return np.array(P, float), np.array(I).reshape(-1, 3), np.array(U, float)


def turned(geo, deg, at=(0, 0, 0)):
    a = np.radians(deg)
    c, s_ = np.cos(a), np.sin(a)
    p = geo[0] @ np.array([[c, 0, -s_], [0, 1, 0], [s_, 0, c]]) + np.array(at)
    return (p,) + tuple(geo[1:])


def newsprint_png():
    """The front page, ours: masthead, a two-line headline, a halftone photo, six columns of
    grey type. Read from a metre away, which is as close as anyone gets."""
    import io
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    W, H = 600, 780                      # 300 x 390 mm at 2 px/mm
    rng = np.random.default_rng(1998)
    im = Image.new("RGB", (W, H), (205, 198, 178))
    d = ImageDraw.Draw(im)
    F = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
    ink = (38, 36, 34)
    mast = ImageFont.truetype(F, 46)
    d.text((W / 2, 52), "The Valley Daily News", font=mast, fill=ink, anchor="mm")
    d.line([(24, 86), (W - 24, 86)], fill=ink, width=3)
    d.line([(24, 106), (W - 24, 106)], fill=ink, width=1)
    d.text((28, 96), "FINAL", font=ImageFont.truetype(F, 12), fill=ink, anchor="lm")
    d.text((W - 28, 96), "35 CENTS", font=ImageFont.truetype(F, 12), fill=ink, anchor="rm")
    hf = ImageFont.truetype(F, 34)
    d.text((W / 2, 140), "MILL HEARINGS RESUME", font=hf, fill=ink, anchor="mm")
    d.text((W / 2, 180), "AS PENSION FUND SHRINKS", font=hf, fill=ink, anchor="mm")
    # the halftone photo: soft blobs, then dots
    ph = Image.new("L", (300, 210), 150)
    pd = ImageDraw.Draw(ph)
    for _ in range(14):
        x, y, r = rng.uniform(0, 300), rng.uniform(0, 210), rng.uniform(20, 70)
        pd.ellipse([x - r, y - r, x + r, y + r], fill=int(rng.uniform(40, 220)))
    pd.rectangle([0, 150, 300, 210], fill=70)
    ph = ph.filter(ImageFilter.GaussianBlur(14))
    a = np.asarray(ph, float) / 255
    yy, xx = np.mgrid[0:210, 0:300]
    cell = 4
    fx, fy = (xx % cell) - cell / 2 + 0.5, (yy % cell) - cell / 2 + 0.5
    dots = (fx ** 2 + fy ** 2) < ((1 - a) * cell * 0.75) ** 2
    halftone = np.where(dots, 40, 205).astype(np.uint8)
    im.paste(Image.fromarray(np.stack([halftone, halftone - 6, halftone - 20], -1).clip(0, 255).astype(np.uint8)), (28, 212))
    # columns of type
    cols, x0, gap = 6, 24, 10
    cw = (W - 2 * x0 - (cols - 1) * gap) / cols
    for c in range(cols):
        cx = x0 + c * (cw + gap)
        y = 212 + (220 if c < 3 else 0)
        if c >= 3:
            d.text((cx, y), "Hospice", font=ImageFont.truetype(F, 14), fill=ink)
            y += 22
        while y < H - 20:
            if rng.random() < 0.06:          # paragraph break
                y += 8
            x = cx + (6 if rng.random() < 0.06 else 0)
            while x < cx + cw - 4:
                wl = rng.uniform(6, 22)
                wl = min(wl, cx + cw - x)
                d.rectangle([x, y, x + wl, y + 3], fill=(92, 88, 82))
                x += wl + 3
            y += 7
        if c < cols - 1:
            d.line([(cx + cw + gap / 2, 212), (cx + cw + gap / 2, H - 20)], fill=(120, 115, 105), width=1)
    d.line([(24, 200), (W - 24, 200)], fill=ink, width=1)
    # newsprint: grain and a yellowed edge
    g = rng.normal(0, 5, (H, W, 1))
    arr = np.asarray(im, float) + g
    yy, xx = np.mgrid[0:H, 0:W]
    edge = np.minimum.reduce([xx, yy, W - 1 - xx, H - 1 - yy]) / 30.0
    arr *= (0.93 + 0.07 * np.clip(edge, 0, 1))[..., None]
    arr[0:4, 0:4] = (200, 193, 172)       # the edge texel sampled by the sides
    out = io.BytesIO()
    Image.fromarray(arr.clip(0, 255).astype(np.uint8)).save(out, "PNG", optimize=True)
    return out.getvalue()


def main():
    os.makedirs(OUT, exist_ok=True)
    W = lambda n: os.path.join(OUT, n + ".glb")  # noqa: E731
    AMBER = (0.42, 0.16, 0.03)
    write(W("pill_bottle"), [
        ("body", [vessel([(0.0, 0.0150), (0.003, 0.0165), (0.060, 0.0165), (0.064, 0.0155)], 0.0012, 0.0015)],
         mat("amber plastic", AMBER, 0.22, alpha=0.85)),
        ("cap", [tube(0.0182, 0.058, 0.076, seg=40)], mat("white cap", (0.86, 0.86, 0.84), 0.45)),
        ("label", [loft([(0.012, 0.0168, 0.0168), (0.050, 0.0168, 0.0168)], 2.0, 40)],
         mat("label", (0.82, 0.80, 0.72), 0.8)),
    ])
    write(W("tumbler"), [
        ("glass", [vessel([(0.0, 0.029), (0.004, 0.031), (0.105, 0.037)], 0.0022, 0.009)],
         mat("glass", (0.86, 0.90, 0.88), 0.04, alpha=0.22)),
        ("water", [disc(0.0315, 0.035)], mat("water", (0.70, 0.78, 0.80), 0.02, alpha=0.35)),
    ])
    mug_r = 0.041
    write(W("mug"), [
        ("mug", [vessel([(0.0, 0.034), (0.005, 0.039), (0.090, mug_r)], 0.004, 0.007),
                 torus_arc(0.026, 0.0055, -1.35, 1.35, origin=(mug_r + 0.004, 0.048, 0))],
         mat("avocado glaze", (0.30, 0.33, 0.12), 0.18)),
        ("coffee", [disc(0.036, 0.060)], mat("cold coffee", (0.05, 0.025, 0.01), 0.05)),
    ])
    write(W("saucer"), [("saucer", [vessel([(0.0, 0.035), (0.004, 0.045), (0.012, 0.068), (0.017, 0.074)], 0.003, 0.004)],
                         mat("ironstone", (0.82, 0.80, 0.74), 0.15))])
    write(W("bowl"), [("bowl", [vessel([(0.0, 0.035), (0.005, 0.040), (0.035, 0.068), (0.055, 0.078)], 0.004, 0.006)],
                       mat("ironstone", (0.82, 0.80, 0.74), 0.15))])
    candy = []
    rng = np.random.default_rng(1418)
    for k in range(9):
        a, rr = rng.uniform(0, 2 * np.pi), rng.uniform(0, 0.045)
        candy.append(place(loft([(0.0, 0.0, 0.0), (0.004, 0.010, 0.007), (0.009, 0.010, 0.007), (0.013, 0.0, 0.0)], 2.0, 16),
                           (rr * np.cos(a), 0.040 + rng.uniform(0, 0.012), rr * np.sin(a))))
    write(W("candy_dish"), [
        ("dish", [vessel([(0.0, 0.030), (0.018, 0.026), (0.022, 0.035), (0.040, 0.065), (0.052, 0.078)], 0.005, 0.026)],
         mat("amber pressed glass", AMBER, 0.08, alpha=0.6)),
        ("candy", candy, mat("ribbon candy", (0.62, 0.10, 0.08), 0.12)),
    ])
    write(W("vigil_candle"), [
        ("glass", [vessel([(0.0, 0.028), (0.205, 0.028)], 0.002, 0.006)], mat("glass", (0.86, 0.88, 0.86), 0.04, alpha=0.25)),
        ("wax", [tube(0.0255, 0.006, 0.135, seg=40)], mat("wax", (0.85, 0.83, 0.76), 0.55)),
    ])
    write(W("call_bell"), [
        ("dome", [loft([(0.030, 0.0, 0.0), (0.030, 0.040, 0.040), (0.040, 0.039, 0.039), (0.055, 0.032, 0.032),
                        (0.065, 0.020, 0.020), (0.069, 0.008, 0.008), (0.070, 0.0, 0.0)], 2.0, 48)],
         mat("brass", (0.62, 0.46, 0.20), 0.25, metal=1.0)),
        ("base", [tube(0.046, 0.0, 0.030, seg=48)], mat("black base", (0.03, 0.03, 0.03), 0.4)),
        ("plunger", [tube(0.004, 0.069, 0.082, seg=16), place(loft([(0.0, 0.0, 0.0), (0.0, 0.006, 0.006),
                                                                   (0.003, 0.006, 0.006), (0.004, 0.0, 0.0)], 2.0, 16), (0, 0.081, 0))],
         mat("brass", (0.62, 0.46, 0.20), 0.25, metal=1.0)),
    ])
    write(W("lotion"), [
        ("bottle", [loft([(0.0, 0.0, 0.0), (0.0, 0.030, 0.018), (0.004, 0.032, 0.020), (0.13, 0.030, 0.019),
                          (0.155, 0.020, 0.013), (0.162, 0.013, 0.013), (0.162, 0.0, 0.0)], 2.4, 48)],
         mat("pink plastic", (0.70, 0.40, 0.40), 0.35)),
        ("cap", [tube(0.0145, 0.160, 0.185, seg=32)], mat("white cap", (0.86, 0.86, 0.84), 0.4)),
    ])
    write(W("newspaper"), [("paper", [box(0.300, 0.006, 0.390, uv_side=(0.002, 0.002))],
                            mat("newsprint", (1, 1, 1), 0.92), newsprint_png())])
    write(W("envelopes"), [
        ("white", [box(0.241, 0.0015, 0.105)], mat("bond paper", (0.86, 0.85, 0.82), 0.85)),
        ("manila", [turned(box(0.229, 0.0015, 0.162, 0.0015), 14, (0.02, 0, -0.01))], mat("manila", (0.72, 0.60, 0.40), 0.88)),
        ("blue", [turned(box(0.241, 0.0015, 0.105, 0.003), -9, (-0.015, 0, 0.02))], mat("blue envelope", (0.62, 0.68, 0.76), 0.85)),
    ])
    tuft = loft([(0.0, 0.0, 0.0), (0.0, 0.030, 0.012), (0.03, 0.035, 0.010), (0.06, 0.020, 0.006), (0.075, 0.0, 0.0)], 1.0, 14)
    write(W("tissue_box"), [
        ("box", [box(0.235, 0.090, 0.120)], mat("printed card", (0.58, 0.66, 0.74), 0.7)),
        ("tissue", [place(tuft, (0, 0.085, 0))], mat("tissue", (0.92, 0.92, 0.90), 0.95)),
    ])


if __name__ == "__main__":
    main()
