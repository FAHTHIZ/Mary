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
  rosary        Mary's black wooden rosary, five decades and the pendant, dropped in a loose loop
                with the crucifix lying out of it (0 beads, 1 chain, 2 crucifix)
  ashtray       Walter's heavy round smoked-glass ashtray, washed and kept on his table since 1984
                (0 glass)
  tv_listings   the week's TV listings magazine (a regional "TV Week", ours: the cover is drawn
                here), 135 x 190 mm, a little curled (0 paper)
  denture_cup   a pale blue denture cup with its snap lid; Mary's dentures have been out since the
                stroke (0 cup, 1 lid)
  toothbrushes  a pressed-glass tumbler with two toothbrushes, his and hers (0 glass, 1 red brush,
                2 blue brush, 3 bristles)
  soap_dish     a white ceramic soap dish with a worn bar of pink soap (0 dish, 1 soap)
  binder        the hospice care binder: a blue three-ring binder with the agency's label, and a
                ballpoint lying on it (0 binder, 1 label, 2 pen)
  cassettes     three home-dubbed cassettes in their cases, stacked a little crooked, J-cards up
  paperback     a paperback lying open face down (0 cover, 1 pages)
  chux_pack     the hospice's underpads in their plastic sleeve, soft-cornered and a little
                pillowed, 380 x 110 x 330 mm, with the printed panel on top (0 sleeve, 1 panel)
  monitor_receiver the baby monitor's receiver on Paul's nightstand: a cream case 160 x 140 x 80 mm
                with soft corners, a speaker grille, the volume wheel and a telescoping antenna; the
                five sound lights stay separate boxes that baby_monitor.luau lights (0 case,
                1 grille, 2 antenna, 3 wheel)
  soft_block    a unit cushion (1 x 1 x 1, centred) with rounded corners and a slight crown, scaled
                per use for mattresses, blankets, turned sheets and pillows (0 cloth)
  laundry_basket a white plastic laundry basket with folded towels and a sheet (0 basket, 1 towels,
                2 sheet)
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


def sphere(r, c, seg=10):
    rows = [(-r, 0.0, 0.0)] + [(r * np.sin(t - np.pi / 2), r * np.cos(t - np.pi / 2), r * np.cos(t - np.pi / 2))
                               for t in np.linspace(0.35, np.pi - 0.35, 5)] + [(r, 0.0, 0.0)]
    p, i = loft(rows, 2.0, seg)
    return p + np.array(c), i


def strip(points, w, h):
    """A thin flat ribbon (width w, thickness h) along a polyline in the xz plane at y."""
    pts = np.array(points, float)
    P, I = [], []
    for k, q in enumerate(pts):
        d = pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]
        d[1] = 0
        d /= max(np.linalg.norm(d), 1e-9)
        n = np.array([-d[2], 0.0, d[0]]) * w / 2
        for off in (-n, n):
            P.append(q + off)
            P.append(q + off + np.array([0, h, 0]))
    for k in range(len(pts) - 1):
        a = 4 * k
        b = a + 4
        I += [[a + 1, b + 1, a + 3], [a + 3, b + 1, b + 3],      # top
              [a, a + 2, b], [a + 2, b + 2, b],                  # bottom
              [a, b, a + 1], [a + 1, b, b + 1],                  # side
              [a + 2, a + 3, b + 2], [a + 3, b + 3, b + 2]]      # other side
    return np.array(P, float), np.array(I)


def cover_png(kind):
    """Printed covers, ours. kind: 'tv' (the week's listings) or 'binder' (the agency label)."""
    import io
    from PIL import Image, ImageDraw, ImageFont
    F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    rng = np.random.default_rng(1121)
    if kind == "tv":
        W, H = 270, 380
        im = Image.new("RGB", (W, H), (226, 220, 204))
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, W, 66], fill=(168, 32, 30))
        d.text((W / 2, 34), "TV WEEK", font=ImageFont.truetype(F, 40), fill=(245, 240, 228), anchor="mm")
        d.text((W / 2, 82), "NOV. 21 - 27, 1998   CALUMET EDITION", font=ImageFont.truetype(R, 11), fill=(40, 36, 34), anchor="mm")
        # the cover photo: a smiling sitcom family, seen as soft colour blobs
        ph = Image.new("RGB", (230, 210), (70, 92, 128))
        pd = ImageDraw.Draw(ph)
        for k in range(4):
            cx = 30 + k * 56 + rng.uniform(-6, 6)
            pd.ellipse([cx - 18, 40, cx + 18, 84], fill=(196, 150, 120))
            pd.rectangle([cx - 26, 84, cx + 26, 210], fill=tuple(int(v) for v in rng.uniform(60, 200, 3)))
        im.paste(ph, (20, 96))
        d.text((W / 2, 330), "THANKSGIVING", font=ImageFont.truetype(F, 22), fill=(168, 32, 30), anchor="mm")
        d.text((W / 2, 356), "Parades, football, and the movies", font=ImageFont.truetype(R, 12), fill=(40, 36, 34), anchor="mm")
    elif kind == "chux":
        W, H = 300, 260
        im = Image.new("RGB", (W, H), (236, 240, 244))
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, W, 54], fill=(40, 92, 150))
        d.text((W / 2, 28), "UNDERPADS", font=ImageFont.truetype(F, 30), fill=(245, 248, 250), anchor="mm")
        d.text((W / 2, 86), "Disposable  -  Heavy Absorbency", font=ImageFont.truetype(R, 15), fill=(30, 40, 60), anchor="mm")
        d.text((W / 2, 128), "23 x 36 in", font=ImageFont.truetype(F, 26), fill=(40, 92, 150), anchor="mm")
        d.text((W / 2, 170), "10 PADS", font=ImageFont.truetype(F, 20), fill=(30, 40, 60), anchor="mm")
        d.text((W / 2, 220), "Single patient use. Lakeshore Medical Supply", font=ImageFont.truetype(R, 11), fill=(70, 80, 90), anchor="mm")
    else:
        W, H = 220, 120
        im = Image.new("RGB", (W, H), (238, 236, 226))
        d = ImageDraw.Draw(im)
        d.rectangle([4, 4, W - 5, H - 5], outline=(40, 60, 110), width=2)
        d.text((W / 2, 30), "LAKESHORE HOSPICE", font=ImageFont.truetype(F, 17), fill=(30, 50, 100), anchor="mm")
        d.text((W / 2, 56), "Plan of Care", font=ImageFont.truetype(R, 14), fill=(30, 30, 30), anchor="mm")
        d.text((W / 2, 86), "ORRIS, MARY   NURSE: LORRAINE", font=ImageFont.truetype(R, 11), fill=(30, 30, 30), anchor="mm")
    arr = np.asarray(im, float) + rng.normal(0, 3, (H, W, 1))
    arr[0:3, 0:3] = arr[H // 2, 2]
    out = io.BytesIO()
    Image.fromarray(arr.clip(0, 255).astype(np.uint8)).save(out, "PNG", optimize=True)
    return out.getvalue()


def cassette_png(k):
    """Paul's tapes, ours: three home-dubbed cassettes, the J-cards in his marker hand."""
    import io
    from PIL import Image, ImageDraw, ImageFont
    R = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf"
    W, H = 330, 210
    paper = [(232, 226, 205), (205, 216, 230), (236, 214, 200)][k]
    ink = [(25, 25, 80), (20, 20, 20), (130, 20, 20)][k]
    title = ["MIX  OCT 98", "DAD'S CAR", "SIDE A: NIGHT"][k]
    sub = ["drive back to Calder", "WJOB polka hr '79", "do not tape over"][k]
    im = Image.new("RGB", (W, H), (40, 42, 44))           # the smoked edge
    d = ImageDraw.Draw(im)
    d.rectangle([8, 8, W - 9, H - 9], fill=paper)
    for y in range(70, H - 20, 22):                         # ruled lines
        d.line([20, y, W - 20, y], fill=(170, 170, 190), width=1)
    d.text((24, 22), title, font=ImageFont.truetype(R, 30), fill=ink)
    d.text((26, 74), sub, font=ImageFont.truetype(R, 18), fill=ink)
    d.rectangle([8, 8, 24, H - 9], fill=tuple(int(c * 0.8) for c in paper))   # the spine fold
    rng = np.random.default_rng(30 + k)
    arr = np.asarray(im, float) + rng.normal(0, 2.5, (H, W, 1))
    out = io.BytesIO()
    Image.fromarray(arr.clip(0, 255).astype(np.uint8)).save(out, "PNG", optimize=True)
    return out.getvalue()


def pillow_bag(n=36, seed=11):
    """Unit pillow (x, z in -0.5..0.5, y in -0.5..0.5): two quilted halves meeting at a seam."""
    rng = np.random.default_rng(seed)
    u = np.linspace(-0.5, 0.5, n)
    X, Z = np.meshgrid(u, u, indexing="ij")
    full = np.sqrt(np.clip(1 - np.abs(2 * X) ** 3, 0, 1)) * np.sqrt(np.clip(1 - np.abs(2 * Z) ** 3, 0, 1))
    lumps = np.zeros_like(X)
    for _ in range(7):
        cx, cz, r, a = rng.uniform(-0.35, 0.35), rng.uniform(-0.35, 0.35), rng.uniform(0.08, 0.2), rng.uniform(-0.12, 0.16)
        lumps += a * np.exp(-((X - cx) ** 2 + (Z - cz) ** 2) / (2 * r * r))
    dent = 0.35 * np.exp(-((X - 0.06) ** 2 / 0.03 + (Z + 0.04) ** 2 / 0.05))
    top = np.clip(full * (1 + lumps) - dent * full, 0.02 * full, None) * 0.5
    bot = -full * (1 + 0.3 * lumps) * 0.42
    P, I = [], []
    for k, H in enumerate((top, bot)):
        base = len(P)
        P += [[X[i, j], H[i, j] + (0.04 if k == 1 else 0.0), Z[i, j]] for i in range(n) for j in range(n)]
        for i in range(n - 1):
            for j in range(n - 1):
                a, b, c, d = base + i * n + j, base + i * n + j + 1, base + (i + 1) * n + j + 1, base + (i + 1) * n + j
                I += [[a, b, c], [a, c, d]] if k == 0 else [[a, c, b], [a, d, c]]
    P = np.array(P, float)
    P[:, 1] -= (P[:, 1].max() + P[:, 1].min()) / 2
    P[:, 1] /= (P[:, 1].max() - P[:, 1].min())
    return P, np.array(I)


def second_pass(W):
    """research/17 section 5 item 4, second clutter pass: Mary's rosary, Walter's ashtray, the TV
    listings, the bathroom shelf, the hospice binder, Paul's tapes and paperback, the laundry."""
    rng = np.random.default_rng(1943)
    # The rosary: 59 beads of 6 mm on a loose oval loop (a dropped chain lies as an irregular
    # closed curve), the centre medal, five pendant beads and a 38 mm crucifix.
    t = np.linspace(0, 2 * np.pi, 160, endpoint=False)
    loop = np.stack([0.085 * np.cos(t) + 0.012 * np.sin(3 * t), np.zeros_like(t),
                     0.050 * np.sin(t) + 0.008 * np.cos(2 * t)], 1)
    seg_len = np.linalg.norm(np.diff(np.vstack([loop, loop[:1]]), axis=0), axis=1)
    s_ = np.concatenate([[0], np.cumsum(seg_len)])[:-1]
    L = s_[-1] + seg_len[-1]
    beads, big = [], set([0]) | {1 + 11 * k for k in range(1, 5)}
    for k in range(59):
        q = loop[np.searchsorted(s_, L * k / 59.0) % len(loop)]
        r = 0.0042 if k in big else 0.0031
        beads.append(sphere(r, (q[0], r, q[2])))
    tail = [(0.085 + 0.012 * k, 0, 0.004 * k) for k in range(1, 6)]
    for k, q in enumerate(tail):
        beads.append(sphere(0.0042 if k in (0, 4) else 0.0031, (q[0], 0.0035, q[2])))
    chain = strip(np.vstack([loop, loop[:1], np.array(tail)]) + np.array([0, 0.0028, 0]), 0.0012, 0.0008)
    cx = 0.085 + 0.012 * 5 + 0.022
    crucifix = [box(0.038, 0.003, 0.007, 0.0)[:2], box(0.007, 0.003, 0.022, 0.0)[:2]]
    crucifix = [(crucifix[0][0] + np.array([cx, 0, 0.026 * 0.0]), crucifix[0][1]),
                (crucifix[1][0] + np.array([cx + 0.006, 0, 0.0]), crucifix[1][1])]
    medal = loft([(0.0, 0.0, 0.0), (0.0, 0.007, 0.009), (0.0018, 0.007, 0.009), (0.0018, 0.0, 0.0)], 2.0, 20)
    write(W("rosary"), [
        ("beads", beads, mat("black wood beads", (0.035, 0.028, 0.024), 0.35)),
        ("chain", [chain, place(medal, (0.085, 0, 0))], mat("silvered chain", (0.62, 0.62, 0.60), 0.35, metal=1.0)),
        ("crucifix", crucifix, mat("silvered crucifix", (0.62, 0.62, 0.60), 0.3, metal=1.0)),
    ])
    write(W("ashtray"), [("glass", [vessel([(0.0, 0.050), (0.004, 0.058), (0.030, 0.062), (0.034, 0.060)], 0.012, 0.016, seg=64)],
                          mat("smoked glass", (0.30, 0.26, 0.20), 0.05, alpha=0.7))])
    write(W("tv_listings"), [("paper", [box(0.135, 0.003, 0.190, uv_side=(0.003, 0.003))],
                              mat("magazine stock", (1, 1, 1), 0.6), cover_png("tv"))])
    write(W("denture_cup"), [
        ("cup", [vessel([(0.0, 0.034), (0.004, 0.037), (0.070, 0.039)], 0.002, 0.003)], mat("blue plastic", (0.52, 0.66, 0.78), 0.4)),
        ("lid", [tube(0.0415, 0.068, 0.080, seg=40)], mat("white plastic", (0.86, 0.86, 0.84), 0.45)),
    ])

    def brush(lean_yaw):
        """A toothbrush standing in the glass, leaning on its rim: a flattened handle, a neck, and
        a head with its bristle block on the side facing out (vertical in local space, then tilted)."""
        T = dict(tilt=(11, lean_yaw))
        handle = place(loft([(0.0, 0.0, 0.0), (0.0, 0.0050, 0.0035), (0.005, 0.0062, 0.0045), (0.105, 0.0060, 0.0042),
                             (0.130, 0.0032, 0.0026), (0.150, 0.0040, 0.0028), (0.178, 0.0042, 0.0028),
                             (0.181, 0.0, 0.0)], 2.6, 16), (0, 0.008, 0), **T)
        p_, i_ = box(0.0045, 0.026, 0.010, 0.0)[:2]
        bristles = place((p_ + np.array([0.0055, 0.155, 0.0]), i_), (0, 0.008, 0), **T)
        return handle, bristles
    red_h, red_b = brush(30)
    blue_h, blue_b = brush(200)
    write(W("toothbrushes"), [
        ("glass", [vessel([(0.0, 0.028), (0.004, 0.030), (0.095, 0.034)], 0.0028, 0.010)], mat("glass", (0.78, 0.86, 0.82), 0.04, alpha=0.5)),
        ("red brush", [red_h], mat("red plastic", (0.55, 0.08, 0.07), 0.3)),
        ("blue brush", [blue_h], mat("blue plastic", (0.10, 0.22, 0.50), 0.3)),
        ("bristles", [red_b, blue_b], mat("nylon bristles", (0.90, 0.90, 0.88), 0.7)),
    ])
    write(W("soap_dish"), [
        ("dish", [loft([(0.0, 0.0, 0.0), (0.0, 0.050, 0.035), (0.004, 0.058, 0.042), (0.014, 0.064, 0.047),
                        (0.016, 0.060, 0.043), (0.008, 0.050, 0.034), (0.006, 0.0, 0.0)], 2.6, 48)],
         mat("white ceramic", (0.86, 0.85, 0.82), 0.12)),
        ("soap", [loft([(0.006, 0.0, 0.0), (0.006, 0.036, 0.022), (0.012, 0.040, 0.025), (0.020, 0.036, 0.022),
                        (0.022, 0.0, 0.0)], 2.6, 32)], mat("pink soap", (0.78, 0.52, 0.50), 0.45)),
    ])
    write(W("binder"), [
        ("binder", [box(0.290, 0.042, 0.305)], mat("blue vinyl", (0.10, 0.16, 0.34), 0.45)),
        ("label", [box(0.150, 0.0006, 0.082, 0.042)], mat("label", (1, 1, 1), 0.8), cover_png("binder")),
        ("pen", [place(tube(0.0042, -0.07, 0.07, seg=12), (0.04, 0.0462, 0.11), swap_xy=True)],
         mat("white ballpoint", (0.82, 0.82, 0.80), 0.35)),
    ])
    # The engine alpha-tests blended glTF (cutoff 0.5), so a 45 % clear case vanished and left
    # three brown cards. Each case is now one glossy box whose top is the J-card seen through
    # the lid (cassette_png) and whose edges are the smoked hinge and spine.
    cases = []
    for k in range(3):
        c = turned(box(0.109, 0.017, 0.070, 0.017 * k, uv_side=(0.004, 0.004)), rng.uniform(-8, 8),
                   (rng.uniform(-0.006, 0.006), 0, rng.uniform(-0.004, 0.004)))
        cases.append(c)
    write(W("cassettes"), [(f"case {k + 1}", [c], mat("cassette case", (1, 1, 1), 0.1), cassette_png(k))
                           for k, c in enumerate(cases)])
    # A paperback open face down: two halves tented 8 degrees off the bed, the page block between.
    halves, pages = [], []
    for sgn in (-1, 1):
        b = box(0.108, 0.004, 0.175, 0.0)[:2]
        p = b[0] + np.array([sgn * 0.054, 0, 0])
        a = np.radians(8) * sgn
        x = p[:, 0]
        p = np.stack([x * np.cos(a), p[:, 1] + np.abs(x) * np.sin(abs(a)), p[:, 2]], 1)
        halves.append((p, b[1]))
        q = box(0.104, 0.010, 0.170, 0.002)[:2]
        qq = q[0] + np.array([sgn * 0.052, 0, 0])
        qq = np.stack([qq[:, 0] * np.cos(a), qq[:, 1] + np.abs(qq[:, 0]) * np.sin(abs(a)) - 0.008, qq[:, 2]], 1)
        pages.append((qq + np.array([0, 0.004, 0]), q[1]))
    write(W("paperback"), [("cover", halves, mat("cover", (0.55, 0.12, 0.08), 0.5)),
                           ("pages", pages, mat("pages", (0.86, 0.82, 0.70), 0.9))])
    # The baby monitor receiver: origin at the centre of its footprint, front to +z.
    case = loft([(0.0, 0.0, 0.0), (0.0, 0.074, 0.034), (0.006, 0.080, 0.040), (0.128, 0.080, 0.040),
                 (0.137, 0.074, 0.034), (0.140, 0.060, 0.022), (0.140, 0.0, 0.0)], 6.0, 48)
    slots = [box(0.090, 0.004, 0.002, 0.0)[:2] for _ in range(6)]
    slots = [(sl[0] + np.array([-0.012, 0.022 + 0.011 * k, 0.0405]), sl[1]) for k, sl in enumerate(slots)]
    antenna = [tube(0.0045, 0.138, 0.150, seg=12), tube(0.0028, 0.150, 0.300, seg=10)]
    antenna = [(a[0] + np.array([0.060, 0.0, -0.020]), a[1]) for a in antenna]
    wheel = place(tube(0.014, -0.003, 0.003, seg=24), (0.081, 0.050, 0.010), swap_xy=True)
    write(W("monitor_receiver"), [("case", [case], mat("cream plastic", (0.80, 0.77, 0.68), 0.5)),
                                  ("grille", slots, mat("grille", (0.03, 0.03, 0.03), 0.6)),
                                  ("antenna", antenna, mat("chrome", (0.75, 0.75, 0.74), 0.2, metal=1.0)),
                                  ("wheel", [wheel], mat("wheel", (0.25, 0.24, 0.22), 0.5))])
    # The cushion: rounded in plan (superellipse 8) and crowned, so scaled flat it is a mattress or a
    # blanket, scaled tall it is a pillow.
    rows = [(-0.5, 0.0, 0.0), (-0.5, 0.42, 0.42), (-0.47, 0.485, 0.485), (-0.38, 0.5, 0.5), (0.30, 0.5, 0.5),
            (0.42, 0.48, 0.48), (0.48, 0.42, 0.42), (0.50, 0.30, 0.30), (0.50, 0.0, 0.0)]
    write(W("soft_block"), [("cloth", [loft(rows, 8.0, 64)], mat("cloth", (1, 1, 1), 0.9))])
    # A slept-on pillow (R16-4: the pillows were the same tidy cushion as the mattress): a unit
    # bag, full in the middle and pinched to the seam all round, with uneven lumps in the fill and
    # the hollow of a head off-centre. Scaled to the pillow box, like soft_block.
    write(W("pillow"), [("cloth", [pillow_bag()], mat("cloth", (1, 1, 1), 0.9))])
    # The underpads: a pillowed sleeve (a superellipse loft, fuller in the middle of its height)
    # and the printed panel lying on its top.
    sleeve = loft([(0.0, 0.0, 0.0), (0.0, 0.180, 0.155), (0.012, 0.188, 0.163), (0.055, 0.192, 0.167),
                   (0.098, 0.188, 0.163), (0.110, 0.180, 0.155), (0.110, 0.0, 0.0)], 5.0, 64)
    write(W("chux_pack"), [("sleeve", [sleeve], mat("plastic sleeve", (0.80, 0.84, 0.90), 0.28)),
                           ("panel", [box(0.300, 0.0006, 0.260, 0.110)], mat("printed panel", (1, 1, 1), 0.35), cover_png("chux"))])
    # The laundry basket: a rounded-rectangle tub, 0.58 x 0.40 x 0.27, flared, and inside it towels
    # folded in thirds and a sheet folded on top.
    basket = loft([(0.0, 0.0, 0.0), (0.0, 0.26, 0.17), (0.012, 0.27, 0.18), (0.25, 0.29, 0.20), (0.27, 0.295, 0.205),
                   (0.272, 0.28, 0.19), (0.03, 0.255, 0.165), (0.025, 0.0, 0.0)], 4.0, 64)
    def folded(w, h, d, y0):
        """Folded cloth: a soft-cornered, slightly crowned slab (the cushion profile, sized)."""
        rows = [(0.0, 0.0, 0.0), (0.0, 0.46, 0.46), (0.06, 0.49, 0.49), (0.25, 0.5, 0.5), (0.70, 0.5, 0.5),
                (0.90, 0.47, 0.47), (1.0, 0.36, 0.36), (1.0, 0.0, 0.0)]
        p_, i_ = loft([(y, a, b) for y, a, b in rows], 7.0, 48)
        return p_ * np.array([w, h, d]) + np.array([0, y0, 0]), i_
    towels = [turned(folded(0.34, 0.045, 0.22, 0.03 + 0.045 * k), rng.uniform(-6, 6), (-0.08 + 0.02 * k, 0, 0.0))[:2] for k in range(3)]
    sheet = turned(folded(0.40, 0.06, 0.26, 0.165), 4, (0.06, 0, 0.0))[:2]
    write(W("laundry_basket"), [("basket", [basket], mat("white plastic", (0.84, 0.84, 0.80), 0.45)),
                                ("towels", towels, mat("terry towel", (0.62, 0.70, 0.62), 0.95)),
                                ("sheet", [sheet], mat("cotton sheet", (0.86, 0.85, 0.80), 0.9))])


def moved(geo, d):
    return (geo[0] + np.array(d),) + tuple(geo[1:])


def face_x(w, h, x, y0=0.0):
    """A quad facing +x (a print on a west wall), w along z, h up, uvs upright to a viewer."""
    p = np.array([[x, y0, w / 2], [x, y0, -w / 2], [x, y0 + h, -w / 2], [x, y0 + h, w / 2]], float)
    uv = np.array([[0, 1], [1, 1], [1, 0], [0, 0]], float)
    return p, np.array([[0, 1, 2], [0, 2, 3]]), uv


def frame_x(w, h, bar, depth, y0=0.0):
    """Four moulding bars of a picture frame lying in the x = 0..depth slab, facing +x."""
    out = []
    for (cz, cy, bw, bh) in ((0, y0 + bar / 2, w, bar), (0, y0 + h - bar / 2, w, bar),
                             (-w / 2 + bar / 2, y0 + h / 2, bar, h), (w / 2 - bar / 2, y0 + h / 2, bar, h)):
        g = box(depth, bh, bw, cy - bh / 2)
        out.append(moved(g, (depth / 2, 0, cz)))
    return out


def print_png(kind):
    """Printed paper, ours. 'heart': a parish-shop Sacred Heart lithograph; 'calendar': the
    funeral-home parish calendar on November 1998, with her notes; 'tape': embossed label tape."""
    import io
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    S = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
    rng = np.random.default_rng(1998)
    if kind == "heart":
        W, H = 300, 400
        yy, xx = np.mgrid[0:H, 0:W]
        r = np.hypot(xx - W / 2, yy - H * 0.30) / (W * 0.62)
        bg = np.stack([200 - 120 * r, 160 - 110 * r, 90 - 70 * r], -1).clip(20, 255)
        im = Image.fromarray(bg.astype(np.uint8))
        d = ImageDraw.Draw(im)
        cx = W / 2
        for k in range(28):     # the rays behind the head
            a = k / 28 * 2 * np.pi
            d.line([cx, H * 0.30, cx + 260 * np.cos(a), H * 0.30 + 260 * np.sin(a)], fill=(232, 204, 130), width=2)
        d.ellipse([cx - 62, H * 0.30 - 70, cx + 62, H * 0.30 + 60], fill=(236, 214, 150))   # halo
        d.polygon([(cx - 150, H), (cx - 120, 250), (cx - 60, 196), (cx + 60, 196), (cx + 120, 250), (cx + 150, H)],
                  fill=(150, 34, 30))                                                       # red robe
        d.polygon([(cx - 150, H), (cx - 125, 262), (cx - 70, 210), (cx - 30, 300), (cx - 60, H)], fill=(40, 62, 120))
        d.polygon([(cx + 150, H), (cx + 125, 262), (cx + 70, 210), (cx + 40, 320), (cx + 80, H)], fill=(40, 62, 120))
        d.ellipse([cx - 44, 70, cx + 44, 200], fill=(92, 58, 34))                            # hair
        d.ellipse([cx - 30, 86, cx + 30, 170], fill=(222, 178, 140))                         # face
        d.polygon([(cx - 26, 150), (cx + 26, 150), (cx + 12, 192), (cx - 12, 192)], fill=(104, 66, 38))   # beard
        for ex in (-12, 12):
            d.ellipse([cx + ex - 5, 118, cx + ex + 5, 124], fill=(70, 46, 30))
        hx, hy = cx, 262                                                                     # the heart
        d.ellipse([hx - 24, hy - 14, hx + 2, hy + 10], fill=(200, 30, 26))
        d.ellipse([hx - 2, hy - 14, hx + 24, hy + 10], fill=(200, 30, 26))
        d.polygon([(hx - 23, hy + 2), (hx + 23, hy + 2), (hx, hy + 30)], fill=(200, 30, 26))
        d.arc([hx - 22, hy - 6, hx + 22, hy + 14], 0, 360, fill=(70, 90, 40), width=3)      # thorns
        d.polygon([(hx - 6, hy - 14), (hx, hy - 42), (hx + 6, hy - 14)], fill=(250, 200, 60))   # flame
        d.line([hx, hy - 12, hx, hy - 30], fill=(120, 80, 40), width=2)                     # the cross
        d.line([hx - 6, hy - 24, hx + 6, hy - 24], fill=(120, 80, 40), width=2)
        d.ellipse([cx - 92, 300, cx - 58, 326], fill=(222, 178, 140))                        # the hand
        im = im.filter(ImageFilter.GaussianBlur(1.6))
        d = ImageDraw.Draw(im)
        d.rectangle([0, H - 36, W, H], fill=(228, 216, 186))
        d.text((W / 2, H - 18), "SACRED HEART OF JESUS", font=ImageFont.truetype(S, 16), fill=(60, 40, 30), anchor="mm")
        arr = np.asarray(im, float)
        arr[int(H * 0.82):H - 36] *= np.linspace(1.0, 0.82, H - 36 - int(H * 0.82))[:, None, None]   # the dusty foot of the glass
    elif kind == "calendar":
        W, H = 340, 450
        im = Image.new("RGB", (W, H), (238, 234, 222))
        d = ImageDraw.Draw(im)
        ph = np.zeros((190, 320, 3))                                      # the picture: a church in snow
        ph[:] = np.linspace([120, 150, 190], [200, 210, 225], 190)[:, None, :]
        ph[140:] = [236, 238, 242]
        pi = Image.fromarray(ph.astype(np.uint8)); pd = ImageDraw.Draw(pi)
        pd.rectangle([110, 70, 210, 150], fill=(150, 70, 56))
        pd.polygon([(100, 72), (160, 34), (220, 72)], fill=(70, 60, 60))
        pd.rectangle([182, 10, 204, 80], fill=(150, 70, 56)); pd.polygon([(178, 12), (193, -16), (208, 12)], fill=(70, 60, 60))
        for wx in (126, 150, 174):
            pd.rectangle([wx, 96, wx + 12, 126], fill=(250, 214, 120))
        pd.rectangle([153, 128, 167, 150], fill=(60, 40, 30))
        im.paste(pi.filter(ImageFilter.GaussianBlur(0.8)), (10, 10))
        d.text((W / 2, 214), "ST. JOHN THE BAPTIST  -  CALDER, IND.", font=ImageFont.truetype(F, 12), fill=(40, 40, 60), anchor="mm")
        d.text((W / 2, 230), "Compliments of Novak & Sons Funeral Home", font=ImageFont.truetype(R, 10), fill=(70, 70, 80), anchor="mm")
        d.text((W / 2, 254), "NOVEMBER 1998", font=ImageFont.truetype(F, 18), fill=(150, 30, 30), anchor="mm")
        x0, y0, cw, ch = 10, 270, 320 / 7, 31
        for k, dn in enumerate("SMTWTFS"):
            d.text((x0 + cw * k + cw / 2, y0 + 6), dn, font=ImageFont.truetype(F, 10), fill=(40, 40, 40), anchor="mm")
        hand = (32, 44, 120)
        for day in range(1, 31):          # Nov 1 1998 was a Sunday
            col, row = (day - 1) % 7, (day - 1) // 7
            bx, by = x0 + col * cw, y0 + 14 + row * ch
            d.rectangle([bx, by, bx + cw, by + ch], outline=(150, 150, 150))
            d.text((bx + 4, by + 2), str(day), font=ImageFont.truetype(R, 10), fill=(150, 30, 30) if col == 0 else (40, 40, 40))
            if col == 1:
                d.text((bx + 3, by + 18), "Lorraine 10", font=ImageFont.truetype(R, 7), fill=hand)
            if day == 26:
                d.text((bx + 6, by + 16), "Tess?", font=ImageFont.truetype(R, 10), fill=hand)
            if day < 8:                    # crossed off in her hand, the first week only
                d.line([bx + 3, by + 3, bx + cw - 3, by + ch - 3], fill=hand, width=1)
        arr = np.asarray(im, float)
    else:   # label tape: white letters raised out of black vinyl
        W, H = 240, 40
        im = Image.new("RGB", (W, H), (22, 22, 24))
        d = ImageDraw.Draw(im)
        d.text((W / 2, H / 2), "CALDER WORKS", font=ImageFont.truetype(F, 22), fill=(222, 222, 216), anchor="mm")
        arr = np.asarray(im, float)
    arr = arr + rng.normal(0, 3, arr.shape[:2] + (1,))
    out = io.BytesIO()
    Image.fromarray(arr.clip(0, 255).astype(np.uint8)).save(out, "PNG", optimize=True)
    return out.getvalue()


def third_pass(W):
    """R16-4, the keepsakes that were still boxes: the Sacred Heart in its frame, the parish
    calendar, Walter's lunch pail and her pill organiser."""
    # Sacred Heart: 0.30 x 0.40 m print behind glass in a dark oak frame, 25 mm deep, facing +x.
    fw, fh, bar = 0.38, 0.48, 0.035
    write(W("sacred_heart"), [
        ("frame", frame_x(fw, fh, bar, 0.025), mat("dark oak", (0.20, 0.12, 0.06), 0.45)),
        ("print", [face_x(fw - 2 * bar + 0.004, fh - 2 * bar + 0.004, 0.012, bar - 0.002)], mat("litho paper", (1, 1, 1), 0.8),
         print_png("heart")),
        ("glass", [face_x(fw - 2 * bar + 0.004, fh - 2 * bar + 0.004, 0.018, bar - 0.002)],
         mat("picture glass", (0.9, 0.92, 0.9), 0.08, alpha=0.12)),
        ("back", [moved(box(0.004, fh, fw, 0.0), (0.002, 0, 0))], mat("backing board", (0.35, 0.28, 0.2), 0.9)),
    ])
    # Parish calendar: 0.34 x 0.45 m card on a nail, the bottom curling 1 cm off the wall.
    cw, chh = 0.34, 0.45
    p, i, uv = face_x(cw, chh, 0.0)
    rows = 12
    ys = np.linspace(0, chh, rows + 1)
    P, U, I = [], [], []
    for k, y in enumerate(ys):
        off = 0.004 + 0.010 * (1 - y / chh) ** 3
        P += [[off, y, cw / 2], [off, y, -cw / 2]]
        U += [[0, 1 - y / chh], [1, 1 - y / chh]]
        if k:
            a = 2 * (k - 1)
            I += [[a, a + 1, a + 3], [a, a + 3, a + 2]]
    sheet = (np.array(P), np.array(I), np.array(U))
    write(W("parish_calendar"), [
        ("card", [sheet], mat("calendar card", (1, 1, 1), 0.85), print_png("calendar")),
        ("nail", [moved(turned(tube_x(0.0015, 0.012), 0), (0.0, chh + 0.006, 0))], mat("nail", (0.4, 0.4, 0.38), 0.4, metal=1.0)),
    ])
    # Walter's lunch pail: a black dome-top box, 0.28 x 0.17 x 0.18 m, wire handle, the label tape.
    L, Wd, Hb = 0.28, 0.18, 0.13
    base = box(L, Hb, Wd, 0.0)
    th = np.linspace(0, np.pi, 17)
    P, I = [], []
    for k, t in enumerate(th):        # the half-cylinder lid along x
        y, z = Hb + 0.065 * np.sin(t), (Wd / 2) * np.cos(t)
        P += [[-L / 2, y, z], [L / 2, y, z]]
        if k:
            a = 2 * (k - 1)
            I += [[a, a + 2, a + 3], [a, a + 3, a + 1]]
    n = len(P)
    for sx in (-L / 2, L / 2):        # the two lid ends
        c = len(P)
        P.append([sx, Hb, 0.0])
        for t in th:
            P.append([sx, Hb + 0.065 * np.sin(t), (Wd / 2) * np.cos(t)])
        for k in range(len(th) - 1):
            I.append([c, c + 1 + k, c + 2 + k] if sx > 0 else [c, c + 2 + k, c + 1 + k])
    lid = (np.array(P), np.array(I))
    handle = [moved(box(0.006, 0.03, 0.006, Hb + 0.064), (sx, 0, 0)) for sx in (-0.08, 0.08)] + \
        [moved(box(0.166, 0.006, 0.006, Hb + 0.094), (0, 0, 0))]
    tape = face_x(0.13, 0.022, 0.0)
    tape = (tape[0] @ np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]]) + np.array([0, Hb * 0.5, Wd / 2 + 0.0015]),) + tape[1:]
    write(W("lunch_pail"), [
        ("pail", [base, lid], mat("black enamel", (0.03, 0.03, 0.035), 0.42, metal=0.6)),
        ("handle", handle, mat("wire", (0.55, 0.55, 0.52), 0.35, metal=1.0)),
        ("tape", [tape], mat("label tape", (1, 1, 1), 0.3), print_png("tape")),
    ])
    # Pill organiser: seven wells under hinged lids, raised S M T W T F S. Sunday shut.
    WELL, D, Hh = 0.034, 0.06, 0.02
    wells, lids = [], []
    for k in range(7):
        cx = (3 - k) * WELL      # Sunday on the viewer's left (the organiser faces -z)
        wells.append(moved(box(WELL - 0.003, Hh, D, 0.0), (cx, 0, 0)))
        if k == 0:
            lids.append(moved(box(WELL - 0.002, 0.004, D - 0.002, Hh), (cx, 0, 0)))
        else:
            lids.append(moved(box(WELL - 0.002, 0.048, 0.004, Hh), (cx, 0, D / 2 - 0.002)))
    letters = [moved(box(0.008, 0.0012, 0.010, Hh + 0.004), (3 * WELL, 0, 0))]
    write(W("pill_organiser"), [
        ("wells", wells, mat("lilac plastic", (0.62, 0.52, 0.74), 0.3)),
        ("lids", lids, mat("lilac lid", (0.70, 0.60, 0.82), 0.25, alpha=0.82)),
        ("sunday", letters, mat("raised letter", (0.50, 0.40, 0.62), 0.3)),
    ])


def label_png(kind):
    """Printed plastic and card, ours. 'machine': the top of a 1990s microcassette answering
    machine (counter window, keys, speaker grille), turned so it reads from the front;
    'gauze', 'abd': the hospice supply cartons' fronts."""
    import io
    from PIL import Image, ImageDraw, ImageFont
    F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    rng = np.random.default_rng(10)
    if kind == "machine":
        W, H = 500, 400                       # 0.25 x 0.20 m
        im = Image.new("RGB", (W, H), (26, 26, 28))
        d = ImageDraw.Draw(im)
        d.rectangle([24, 24, 250, 170], fill=(14, 14, 16), outline=(60, 60, 62), width=3)     # cassette lid
        d.rectangle([60, 70, 214, 124], fill=(40, 34, 30))                                     # the tape behind it
        for cx in (100, 174):
            d.ellipse([cx - 16, 81, cx + 16, 113], fill=(225, 222, 210))
        d.rectangle([300, 30, 470, 80], fill=(8, 8, 8), outline=(70, 70, 72), width=2)       # the counter
        for k in range(14):                                                                    # speaker grille
            d.line([300, 110 + k * 7, 470, 110 + k * 7], fill=(12, 12, 13), width=3)
        keys = ["PLAY", "MEMO", "ANNC", "SKIP", "ERASE"]
        for k, t in enumerate(keys):
            x = 40 + k * 90
            d.text((x + 30, 330), t, font=ImageFont.truetype(F, 18), fill=(190, 190, 186), anchor="mm")
        d.text((136, 200), "TeleMate 1700", font=ImageFont.truetype(R, 20), fill=(150, 150, 150), anchor="mm")
        im = im.rotate(180)
    else:
        W, H = 280, 160
        im = Image.new("RGB", (W, H), (236, 236, 230))
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, W, 30], fill=(30, 70, 140))
        d.text((W / 2, 15), "MERIDIAN MEDICAL", font=ImageFont.truetype(F, 16), fill=(240, 240, 240), anchor="mm")
        big, small = (("STERILE GAUZE", "4 in x 4 in  12-ply  25 pads") if kind == "gauze"
                      else ("ABD PADS", "5 in x 9 in  sterile  20 pads"))
        d.text((W / 2, 74), big, font=ImageFont.truetype(F, 26), fill=(30, 30, 30), anchor="mm")
        d.text((W / 2, 112), small, font=ImageFont.truetype(R, 15), fill=(60, 60, 60), anchor="mm")
        d.text((W / 2, 140), "Lakeshore Hospice  M. ORRIS", font=ImageFont.truetype(R, 12), fill=(120, 40, 40), anchor="mm")
    arr = np.asarray(im, float) + rng.normal(0, 2.5, (im.size[1], im.size[0], 1))
    out = io.BytesIO()
    Image.fromarray(arr.clip(0, 255).astype(np.uint8)).save(out, "PNG", optimize=True)
    return out.getvalue()


def pack_png():
    """A red-roof flip-top pack face (the chevron, no wordmark): 55 x 87 mm."""
    import io
    from PIL import Image, ImageDraw
    W, H = 110, 174
    im = Image.new("RGB", (W, H), (236, 234, 228))
    d = ImageDraw.Draw(im)
    d.polygon([(0, 0), (W, 0), (W, 52), (W / 2, 82), (0, 52)], fill=(176, 22, 26))
    d.line([(0, 40), (W, 40)], fill=(150, 150, 150), width=1)         # the lid line
    d.rectangle([22, 120, 88, 150], outline=(60, 60, 60), width=2)    # the warning box
    rng = np.random.default_rng(3)
    arr = np.asarray(im, float) + rng.normal(0, 2.5, (H, W, 1))
    out = io.BytesIO()
    Image.fromarray(arr.clip(0, 255).astype(np.uint8)).save(out, "PNG", optimize=True)
    return out.getvalue()


def fourth_pass(W):
    """R16-4: the answering machine on the kitchen counter and the hospice dressing supplies on
    the linen-closet shelf, both still plain boxes."""
    # The machine: 0.25 x 0.054 x 0.20, front to -z; the printed top, a smoked lid over the
    # cassette, and five raised keys along the front. The red LED stays the scene's own box.
    w, h, d = 0.25, 0.054, 0.20
    keys = [moved(box(0.05, 0.006, 0.018, h), (-w / 2 + 0.031 + k * 0.045, 0, -d / 2 + 0.032)) for k in range(5)]
    write(W("answering_machine"), [
        ("body", [box(w, h, d, 0.0, uv_side=(0.995, 0.995))], mat("black plastic", (1, 1, 1), 0.45), label_png("machine")),
        ("lid", [moved(box(0.112, 0.003, 0.072, h), (0.0612, 0, 0.0515))], mat("smoked lid", (0.03, 0.03, 0.035), 0.08)),
        ("keys", keys, mat("grey keys", (0.30, 0.30, 0.31), 0.5)),
        ("feet", [moved(box(0.02, 0.003, 0.02, -0.003), (sx * 0.1, 0, sz * 0.08)) for sx in (-1, 1) for sz in (-1, 1)],
         mat("rubber", (0.02, 0.02, 0.02), 0.9)),
    ])
    # Paul's pack on the back-porch rail, lying face up (the face to +y, top of the pack to -z),
    # and Walter's coffee can with the butts of a month of nights in it.
    write(W("cigarette_pack"), [
        ("pack", [box(0.055, 0.022, 0.087, 0.0, uv_top=((0, 0), (1, 1)), uv_side=(0.5, 0.98))],
         mat("pack card", (1, 1, 1), 0.55), pack_png()),
    ])
    rng = np.random.default_rng(1998)
    butts = [place(tube(0.0038, -0.012, 0.012, seg=10), (rng.uniform(-0.03, 0.03), 0.10, rng.uniform(-0.03, 0.03)),
                   tilt=(rng.uniform(70, 90), rng.uniform(0, 360))) for _ in range(9)]
    write(W("coffee_can"), [
        ("can", [vessel([(0.0, 0.050), (0.004, 0.052), (0.15, 0.052), (0.153, 0.051)], 0.0015, 0.004)],
         mat("rusted tin", (0.30, 0.18, 0.10), 0.7, metal=0.6)),
        ("ash", [disc(0.049, 0.09)], mat("ash", (0.22, 0.21, 0.20), 0.95)),
        ("butts", butts, mat("filter", (0.78, 0.60, 0.38), 0.8)),
    ])
    # The supplies: two cartons with their printed fronts to -z, a roll of paper tape on its side,
    # and a saline bottle. 0.3 x 0.1 x 0.25 m of shelf.
    def carton(cw, ch, cd, at, kind):
        b = moved(box(cw, ch, cd, 0.0), at)
        f = face_x(cw - 0.002, ch - 0.002, 0.0, 0.001)
        f = turned(f, 90, (at[0], at[1], at[2] - cd / 2 - 0.0008))
        return b, f, kind
    c1 = carton(0.14, 0.085, 0.10, (-0.07, 0.0, -0.04), "gauze")
    c2 = carton(0.13, 0.06, 0.09, (-0.065, 0.085, -0.035), "abd")
    write(W("dressing_supplies"), [
        ("cartons", [c1[0], c2[0]], mat("white card", (0.86, 0.86, 0.82), 0.8)),
        ("gauze label", [c1[1]], mat("printed card", (1, 1, 1), 0.7), label_png("gauze")),
        ("abd label", [c2[1]], mat("printed card", (1, 1, 1), 0.7), label_png("abd")),
        ("tape", [place(tube(0.025, -0.0125, 0.0125, seg=24), (0.065, 0.025, -0.06), swap_xy=False, tilt=(90, 90))],
         mat("paper tape", (0.88, 0.86, 0.80), 0.85)),
        ("saline", [place(tube(0.022, 0.0, 0.11, seg=24), (0.11, 0, 0.05)), place(tube(0.009, 0.11, 0.13, seg=16), (0.11, 0, 0.05))],
         mat("saline bottle", (0.80, 0.84, 0.86), 0.3)),
    ])


def tube_x(r, length, seg=10):
    """A thin rod along +x from 0 to length (a nail)."""
    t = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    P = [[x, r * np.cos(a), r * np.sin(a)] for x in (0.0, length) for a in t]
    I = []
    for k in range(seg):
        a, b = k, (k + 1) % seg
        I += [[a, b, seg + b], [a, seg + b, seg + a]]
    return np.array(P, float), np.array(I)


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
    second_pass(W)
    third_pass(W)
    fourth_pass(W)


if __name__ == "__main__":
    main()
