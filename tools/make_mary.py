#!/usr/bin/env python3
"""Mary herself: a 67-year-old woman dying in a rented hospital bed, built from the MakeHuman
CC0 base mesh through the VICTUS character tools (VICTUS/tools/characters: the hm08 loaders,
the linear-blend skinning, the facial pose units, the UV rasteriser and the normal baker).

    python3 tools/make_mary.py [--victus ../VICTUS] [--size 1024] [--preview out.png]

Writes game/assets/models/mary.glb (one mesh per part, origin at the middle of the mattress top)
and game/assets/library/mary/mary_*/ (textures and .vmat per part). design/PRODUCTION_BIBLE.md
section 7.1 is the brief:

- Body: 1.58 m, 41 kg after six weeks of pneumonia. Macro: female, 67 years (the young targets
  from VICTUS blended with the old ones in third_party/makehuman_old), minimal muscle and weight,
  Caucasian (Slovak-American).
- Face: thin, cheeks hollowed (CheeksSuck), lips dry and a little parted (JawDrop), the right
  upper lid lower and the right mouth corner down since the stroke (RightUpperLidClosed,
  MouthRightPullDown), the nasolabial folds of a woman who laughed (NasolabialDeepener). Her
  dentures are out (they are in the cup on the nightstand), so there are no teeth: a dark mouth.
- Pose: on her back, head on a feather pillow (the neck flexed until the back of the head rests in
  it), arms outside the covers along her sides, hands palm down with the fingers a little curled.
- Cover: the quilt is draped from her real body (a height field over the mattress, hanging over the
  sides and the foot) with the sheet turned back over its top edge; the arms are lifted onto it.
- Gown: a flannel nightgown, a shell over the torso and the arms to the wrist.
- Hair: white and thin, set the week before by a parish volunteer, flattened where it meets the
  pillow; six alpha-tested shells (shell texturing) for its volume, so the scalp shows through.
- The oxygen cannula: prongs at the nose, tubing over both ears, joined under the chin.

The eyes are not part of the mesh: the scene keeps "Mary Eye L/R" and "Mary Iris L/R", which
mary.luau aims (her eyes are where it is). This tool writes their centres and radius to
game/assets/models/mary.json so build_house.py puts them in the sockets. The closed lids are a
separate part ("Lids"), shown when mary.luau closes her eyes.

Everything is procedural from the CC0 MakeHuman data; no scans, no photographs, no marketplace
assets (provenance.json in each library folder).
"""
from __future__ import annotations

import argparse
import gzip
import json
import math
import os
import struct
import sys
import uuid

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OLD = os.path.join(ROOT, "third_party", "makehuman_old")
MODELS = os.path.join(ROOT, "game", "assets", "models")
LIB = os.path.join(ROOT, "game", "assets", "library", "mary")
NS = uuid.UUID("6d617279-0000-4000-8000-000000196700")

UP = 2.758
BED_TOP = UP + 0.66
ORIGIN = np.array([0.705, BED_TOP, 1.615])  # mattress top centre (build_house.py hospital_bed)
MATTRESS = dict(x0=0.280, x1=1.130, z0=0.670, z1=2.560)
HEIGHT = 1.58
HAIR_SHELLS = 6
PART_MORPHS = {}  # part name -> {blend shape name: (position deltas, normal deltas)} (the "Breath" target)
VCOL = {}   # part name -> (V, 4) linear vertex colour, written as COLOR_0
MORPH_OUT = {}  # blend shape name -> (position deltas, normal deltas) on the Skin part
BREATH_DEPTH = 0.012   # metres at weight 1: the "Breath" target's peak lift over her ribs
BREATH_PARTS = ("Skin", "Gown", "Quilt", "Sheet")
AGE = 67


def vic(path):
    sys.path.insert(0, os.path.join(path, "tools", "characters"))
    global mh, meshops, bake, fit
    import mh  # noqa: F401
    import meshops  # noqa: F401
    import bake  # noqa: F401
    import fit  # noqa: F401


# ---- the body --------------------------------------------------------------------------------


def load_old(name):
    idx, d = [], []
    with gzip.open(os.path.join(OLD, name + ".target.gz"), "rt") as fh:
        for line in fh:
            if not line.strip() or line[0] == "#":
                continue
            s = line.split()
            idx.append(int(s[0]))
            d.append([float(x) for x in s[1:4]])
    return np.array(idx, dtype=np.int64), np.array(d).reshape(-1, 3)


def tri(x):
    lo = max(0.0, (0.5 - x) * 2.0)
    hi = max(0.0, (x - 0.5) * 2.0)
    return {"min": lo, "average": 1.0 - lo - hi, "max": hi}


def macro(nv, age=AGE, muscle=0.30, weight=0.10):
    """MakeHuman's macro weighting for a woman between 25 (young) and 90 (old)."""
    a = 0.5 + 0.5 * (age - 25) / 65.0
    w_old = (a - 0.5) * 2.0
    off = np.zeros((nv, 3))
    for key, aw in (("young", 1.0 - w_old), ("old", w_old)):
        for mk, b in tri(muscle).items():
            for wk, c in tri(weight).items():
                w = aw * b * c
                if w <= 1e-6:
                    continue
                name = f"universal-female-{key}-{mk}muscle-{wk}weight"
                i, d = mh.load_target(f"targets/{name}.target") if key == "young" else load_old(name)
                off[i] += w * d
        i, d = mh.load_target("targets/caucasian-female-young.target") if key == "young" else load_old("caucasian-female-old")
        off[i] += aw * d
    return off


FACE = {  # pose unit -> weight, baked into her resting face
    "CheeksSuck": 0.45, "NasolabialDeepener": 0.35, "JawDrop": 0.16,
    "RightUpperLidClosed": 0.42, "LeftUpperLidClosed": 0.14, "MouthRightPullDown": 0.40,
    "MouthLeftPullDown": 0.12, "LeftInnerBrowUp": 0.15, "RightInnerBrowUp": 0.10,
}
CLOSED = {"RightUpperLidClosed": 1.0 - FACE["RightUpperLidClosed"], "LeftUpperLidClosed": 1.0 - FACE["LeftUpperLidClosed"]}

# Her face rig (R16-6): blend shapes on the skin, ARKit names (VICTUS Expression, Eyes and lip sync
# read these), each one MakeHuman face units on top of the resting face above, skinned into the
# bedded pose. MakeHuman's Left is her left, as ARKit's is. A stroke of the left hemisphere (her
# aphasia) leaves the lower right face weak and the forehead spared (a central facial palsy), so
# the lower-face shapes on her right are not built: mary_face.luau moves her right mouth corner
# only through the shapes that cross the midline (jawOpen, mouthPucker, cheekPuff), and the
# right cheek puffs more than the left on each breath out, as a paralysed cheek does.
MORPHS = {
    "eyeBlink_L": {"LeftUpperLidClosed": CLOSED["LeftUpperLidClosed"]},
    "eyeBlink_R": {"RightUpperLidClosed": CLOSED["RightUpperLidClosed"]},
    "eyeSquint_L": {"LeftLowerLidUp": 0.8},
    "eyeSquint_R": {"RightLowerLidUp": 0.5},
    "eyeWide": {"LeftUpperLidOpen": 0.9, "RightUpperLidOpen": 0.9 + FACE["RightUpperLidClosed"] - FACE["LeftUpperLidClosed"]},
    "browInnerUp": {"LeftInnerBrowUp": 0.85, "RightInnerBrowUp": 0.9},
    "browDown_L": {"LeftBrowDown": 1.0},
    "browDown_R": {"RightBrowDown": 1.0},
    "noseSneer": {"NoseWrinkler": 0.8},
    "jawOpen": {"JawDrop": 1.0 - FACE["JawDrop"]},
    "mouthFrown_L": {"MouthLeftPullDown": 1.0 - FACE["MouthLeftPullDown"]},
    "mouthStretch_L": {"MouthLeftPullSide": 0.8},
    "mouthPucker": {"LipsKiss": 0.8},
    "mouthPress": {"lowerLipUp": 0.6},
    "cheekPuff_R": {"CheeksPump": 0.7},
}


def unit_deltas(v0, rig, names):
    bvh = mh.load_bvh()
    units = mh.face_unit_names()
    return {n: mh.pose_skin(v0, rig, bvh, units.index(n)) - v0 for n in names}


def head_of(v, rig, b):
    return rig.head_tail(v, b)[0]


def dorsal(v, rig, t, side):
    i1, p1 = head_of(v, rig, f"finger2-1.{t}"), head_of(v, rig, f"finger5-1.{t}")
    m1, wr = head_of(v, rig, f"finger3-1.{t}"), head_of(v, rig, f"wrist.{t}")
    n = np.cross(i1 - p1, m1 - wr)
    n /= np.linalg.norm(n)
    # The back of the hand faces away from the body's midline in MakeHuman's palms-down A-pose,
    # i.e. up (+Y) there; pick the sign that points up.
    return n if n[1] > 0 else -n


def pose(v, rig, neck_deg):
    """World-aligned bone rotations (MakeHuman rest frame) for lying in bed."""
    R = {}
    up = np.array([1.0, 0, 0])  # flexion: chin toward the chest
    k = neck_deg / 22.0
    for b, deg in (("neck01", 10 * k), ("neck02", 7 * k), ("neck03", 3 * k), ("head", 2 * k)):
        R[b] = fit.axis_angle(up, math.radians(deg))
    for t, side in (("L", 1.0), ("R", -1.0)):
        s, e, w = head_of(v, rig, f"upperarm01.{t}"), head_of(v, rig, f"lowerarm01.{t}"), head_of(v, rig, f"wrist.{t}")
        a = math.radians(11)
        t_up = np.array([side * math.sin(a), -math.cos(a), 0.06])
        t_up /= np.linalg.norm(t_up)
        R_up = fit.rot_between(e - s, t_up)
        R["upperarm01." + t] = R_up
        t_lo = np.array([side * 0.03, -1.0, 0.20])  # a little bent at the elbow, forearm on the quilt
        t_lo /= np.linalg.norm(t_lo)
        R_lo = fit.rot_between(R_up @ (w - e), t_lo)
        d0 = dorsal(v, rig, t, side)
        best, best_a = -9, 0.0
        for ang in np.linspace(-math.pi, math.pi, 721):
            d = fit.axis_angle(t_lo, ang) @ R_lo @ R_up @ d0
            score = d[2] - 0.25 * abs(d[0])  # back of the hand up toward the ceiling (+Z MakeHuman)
            if score > best:
                best, best_a = score, ang
        # Pronation happens along the forearm: half at the elbow, half mid-forearm (one 90-degree
        # twist at a single joint collapses the skin into a ring).
        half = fit.axis_angle(t_lo, 0.5 * best_a)
        W1 = half @ R_lo @ R_up
        R["lowerarm01." + t] = R_up.T @ W1
        R["lowerarm02." + t] = W1.T @ half @ W1
        # Fingers a little curled toward the palm (rest-frame axes).
        for f in range(2, 6):
            base, tip = head_of(v, rig, f"finger{f}-1.{t}"), head_of(v, rig, f"finger{f}-3.{t}")
            ax = np.cross(tip - base, d0)
            ax /= np.linalg.norm(ax)
            for seg, deg in ((1, 14), (2, 22), (3, 14)):
                Rf = fit.axis_angle(ax, math.radians(deg))
                # sign: the tip must move away from the back of the hand
                if np.dot(Rf @ (tip - base), d0) > np.dot(tip - base, d0):
                    Rf = Rf.T
                R[f"finger{f}-{seg}.{t}"] = Rf
        # Legs together, toes up and a little out.
        hip, ankle = head_of(v, rig, f"upperleg01.{t}"), head_of(v, rig, f"foot.{t}")
        leg = ankle - hip
        want = np.array([side * 0.45, leg[1], leg[2]])
        want *= np.linalg.norm(leg) / np.linalg.norm(want)
        R_leg = fit.rot_between(leg, want)
        R["upperleg01." + t] = R_leg
        # Feet fall: pointed a little (plantar flexion) and rolled outward, as they lie in bed.
        R["foot." + t] = R_leg.T @ fit.axis_angle(np.array([0, 1.0, 0]), math.radians(side * 18)) @ \
            fit.axis_angle(np.array([1.0, 0, 0]), math.radians(30))
    return R


def bone_weight(rig, nv, prefixes):
    w = np.zeros(nv)
    for b, (vi, ww) in rig.weights.items():
        if any(b.startswith(p) for p in prefixes):
            np.add.at(w, vi, ww)
    return np.clip(w, 0, 1)


class Body:
    pass


def build_body():
    obj = mh.load_obj("base.obj")
    nv = len(obj.v)
    rig = mh.load_rig()
    v0 = obj.v + macro(nv)
    body_faces = obj.group_faces("body")
    bf = np.array([[c[0] for c in obj.faces[i]] for i in body_faces])
    bfuv = np.array([[c[1] for c in obj.faces[i]] for i in body_faces])
    used = np.unique(bf)
    stand_h = v0[used, 1].max() - v0[used, 1].min()
    scale = HEIGHT / stand_h  # MakeHuman decimetres -> metres at her height
    D = unit_deltas(v0, rig, sorted(set(FACE) | set(CLOSED) | {u for m in MORPHS.values() for u in m}))
    vface = v0 + sum(w * D[n] for n, w in FACE.items())
    vclosed = vface + sum(w * D[n] for n, w in CLOSED.items())

    B = Body()
    B.obj, B.rig, B.nv, B.scale = obj, rig, nv, scale
    B.f, B.fuv, B.uv = bf, bfuv, obj.vt
    B.rest = vface * scale  # standing, metres (texture authoring space)
    B.rest_floor = v0[used, 1].min() * scale
    B.w_arm = bone_weight(rig, nv, ("upperarm", "lowerarm", "wrist", "finger", "metacarpal"))
    B.w_hand = bone_weight(rig, nv, ("wrist", "finger", "metacarpal"))
    B.w_head = bone_weight(rig, nv, ("head", "neck", "jaw", "eye", "special", "tongue", "levator", "orbicularis",
                                     "oris", "temporalis", "risorius", "tongue"))
    # Eye centres and radius from the eye helper geometry.
    B.eye_rest = {}
    for t, g in (("L", "helper-l-eye"), ("R", "helper-r-eye")):
        vi = obj.group_verts(g)
        c = vface[vi].mean(0)
        B.eye_rest[t] = (c, float(np.linalg.norm(vface[vi] - c, axis=1).mean()))

    # Neck flexion until the back of the head is 6.5 cm above the mattress (the pillow under it).
    def place(neck_deg, vsrc):
        rots = pose(vface, rig, neck_deg)
        vp = mh.skin(vsrc, rig, rots)
        T = mh.bone_transforms(vface, rig, rots)
        return vp, T, rots

    def to_house(p):
        p = np.asarray(p) * scale
        return np.stack([p[..., 0], p[..., 2], -p[..., 1]], -1)

    # The skull only (not the neck): its lowest point is the back of the head on the pillow.
    head_v = np.flatnonzero((B.w_head - bone_weight(rig, nv, ("neck",))) > 0.5)
    torso_v = np.flatnonzero((bone_weight(rig, nv, ("spine", "clavicle", "shoulder", "breast")) > 0.5))
    lo, hi = 0.0, 40.0
    for _ in range(14):
        mid = 0.5 * (lo + hi)
        vp, _, _ = place(mid, vface)
        H = to_house(vp)
        rise = H[head_v, 1].min() - H[torso_v, 1].min()
        if rise < 0.060:
            lo = mid
        else:
            hi = mid
    neck = 0.5 * (lo + hi)
    vp, T, rots = place(neck, vface)
    vcl = mh.skin(vclosed, rig, rots)
    H, Hc = to_house(vp), to_house(vcl)
    # Lying on the mattress (the back sinks 8 mm into the foam), crown 4 cm from the headboard.
    shift = np.array([ORIGIN[0] - 0.5 * (H[used, 0].max() + H[used, 0].min()),
                      BED_TOP - 0.008 - H[torso_v, 1].min(),
                      0.0])
    shift[2] = 0.705 - H[used, 2].min()
    B.H, B.Hc = H + shift, Hc + shift
    B.neck_deg = neck
    hR, hp, hrest = T["head"]

    def head_rigid(p):
        return to_house(((np.asarray(p) / scale) - hrest) @ hR.T + hp) + shift

    B.head_rigid = head_rigid
    B.eyes = {t: (head_rigid((c * scale)[None])[0], r * scale) for t, (c, r) in B.eye_rest.items()}
    B.used = used
    # Each blend shape as a displacement of the bedded body (the arm lift in assemble() adds to it).
    B.morph = {}
    for name, units in MORPHS.items():
        vm = mh.skin(vface + sum(w * D[n] for n, w in units.items()), rig, rots)
        B.morph[name] = to_house(vm) + shift - B.H
    if "cheekPuff_R" in B.morph:
        # One-sided: her right cheek only (the paralysed side billows on each breath out).
        side = np.clip((ORIGIN[0] - B.H[:, 0]) / 0.03 + 0.5, 0, 1)   # her right is -X in the house
        B.morph["cheekPuff_R"] *= side[:, None]
    return B



# ---- parts ------------------------------------------------------------------------------------


def breath_field(P, clav_z):
    """The "Breath" blend shape (D-97): how far each point rises at the top of a breath, in metres
    (house space). A dying woman breathes with her ribs and her belly, not with the bedspread:
    the lift peaks over the lower ribs 16 cm below the clavicles, a second smaller swell over the
    belly (diaphragm), nothing at the collarbones, the hips or the legs. Across, it fades to
    nothing 28 cm either side of her midline, so the arms lying on the quilt ride up a little and
    the quilt's sides and hem do not move. Skin, gown, sheet and quilt share the one field, so no
    layer moves through another."""
    P = np.asarray(P, float)
    u = P[:, 2] - clav_z
    def bump(x, c, h):
        t = np.clip(np.abs(x - c) / h, 0, 1)
        return np.cos(t * np.pi / 2) ** 2
    wz = np.maximum(bump(u, 0.16, 0.17), 0.7 * bump(u, 0.36, 0.14))
    wx = bump(P[:, 0] - ORIGIN[0], 0.0, 0.28)
    d = np.zeros_like(P)
    d[:, 1] = BREATH_DEPTH * wz * wx
    return d


def smooth01(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


class Grid:
    """A height field sampled on a regular x/z grid (house metres)."""

    def __init__(self, x0, x1, z0, z1, step):
        self.x = np.arange(x0, x1 + 1e-9, step)
        self.z = np.arange(z0, z1 + 1e-9, step)
        self.step = step
        self.h = np.full((len(self.z), len(self.x)), -np.inf)

    def splat_max(self, P):
        i = np.clip(np.round((P[:, 2] - self.z[0]) / self.step).astype(int), 0, len(self.z) - 1)
        j = np.clip(np.round((P[:, 0] - self.x[0]) / self.step).astype(int), 0, len(self.x) - 1)
        np.maximum.at(self.h, (i, j), P[:, 1])

    def sample(self, x, z):
        from scipy.ndimage import map_coordinates
        scalar = np.ndim(x) == 0
        fi = (np.atleast_1d(np.asarray(z, float)) - self.z[0]) / self.step
        fj = (np.atleast_1d(np.asarray(x, float)) - self.x[0]) / self.step
        out = map_coordinates(self.h, [fi.ravel(), fj.ravel()], order=1, mode="nearest").reshape(fi.shape)
        return float(out[0]) if scalar else out


def body_heightfield(B, verts):
    from scipy import ndimage
    G = Grid(MATTRESS["x0"], MATTRESS["x1"], MATTRESS["z0"], MATTRESS["z1"], 0.01)
    G.splat_max(B.H[verts])
    h = G.h
    h = np.where(np.isfinite(h), h, BED_TOP)
    # Cloth tents over what is under it: a cone dilation (slope 1.1) keeps every peak covered,
    # then a light blur rounds the folds.
    r = 8
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1] * 0.01
    cone = -1.1 * np.hypot(xx, yy)
    h = ndimage.grey_dilation(h, structure=cone)
    # A bedspread is not shrink-wrap: the weight hanging over both sides pulls it taut across her,
    # so in section it bridges from shin to shin (and thigh to thigh) and falls to the mattress in
    # a long slope, close to the upper convex hull of what is under it. Between the supports it
    # sags a little (a quarter of the gap, at most 2 cm) rather than following each leg down.
    hull = np.array([_upper_hull_row(G.x, row) for row in h])
    gap = hull - h
    h = hull - np.minimum(0.25 * gap, 0.02)
    # Along her length it is pulled by the foot hang the same way, more gently.
    h = np.maximum(h, ndimage.gaussian_filter(h, (3.0, 0.8)))
    h = ndimage.gaussian_filter(h, 1.2) + 0.004
    G.h = np.maximum(h, BED_TOP)
    return G


def _upper_hull_row(x, y):
    """The upper convex hull of the points (x[i], y[i]), sampled back at every x."""
    hull = []
    for p in zip(x, y):
        while len(hull) >= 2:
            (x1, y1), (x2, y2) = hull[-2], hull[-1]
            if (x2 - x1) * (p[1] - y1) - (y2 - y1) * (p[0] - x1) >= 0:
                hull.pop()
            else:
                break
        hull.append(p)
    hx, hy = zip(*hull)
    return np.interp(x, hx, hy)


def grid_mesh(nu, nv, pos_fn):
    """A (nv x nu) vertex grid -> positions, triangles, uv in [0,1]."""
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv))
    P = pos_fn(u, v)
    idx = np.arange(nu * nv).reshape(nv, nu)
    a, b, c, d = idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]
    tri = np.concatenate([np.stack([a, c, b], -1).reshape(-1, 3), np.stack([a, d, c], -1).reshape(-1, 3)])
    return P.reshape(-1, 3), tri, np.stack([u.reshape(-1), v.reshape(-1)], 1)


def quilt_parts(B, G, z_edge, seed=7):
    """The chenille bedspread over her (draped from the body height field, hanging over both sides
    and the foot) and the cotton sheet turned back over its top edge."""
    rng = np.random.default_rng(seed)
    hang = 0.26
    X0, X1, Z1 = MATTRESS["x0"] - 0.012, MATTRESS["x1"] + 0.012, MATTRESS["z1"] + 0.012
    W, L = X1 - X0, Z1 - z_edge
    tot_u = W + 2 * hang
    tot_v = L + hang

    def pos(u, v):
        s = u * tot_u - hang          # -hang..W+hang across
        t = v * tot_v                 # 0..L+hang along (from the top edge to the foot hem)
        sx = np.clip(s, 0, W)
        tz = np.clip(t, 0, L)
        x = X0 + sx
        z = z_edge + tz
        top = G.sample(x, z) + 0.014
        # A loose sag between the body and the mattress edges, and slow waves in the cloth.
        top += 0.004 * np.sin(z * 9.0 + 1.3) * np.sin(x * 7.0)
        over = np.maximum(np.maximum(-s, s - W), t - L)
        drop = np.clip(over, 0, None)
        # Over the edge: the cloth rolls over a 3 cm radius, then hangs.
        roll = np.minimum(drop, 0.03)
        y = top - (0.03 - np.sqrt(np.maximum(0.03 ** 2 - (0.03 - roll) ** 2, 0))) - np.maximum(drop - 0.03, 0)
        out = 0.012 + 0.006 * np.sin(drop * 23 + x * 5) * smooth01(drop / 0.08)
        x = x + np.where(s < 0, -1, np.where(s > W, 1, 0)) * np.minimum(drop, 0.03) + np.sign(np.clip(s - W, 0, None) - np.clip(-s, 0, None)) * out * (drop > 0.03)
        z = z + (t > L) * (np.minimum(drop, 0.03) + out * (drop > 0.03))
        return np.stack([x, y, z], -1)

    nu, nv = int(tot_u / 0.016), int(tot_v / 0.02)
    P, tri, uv = grid_mesh(nu, nv, pos)
    uvm = np.stack([uv[:, 0] * tot_u, uv[:, 1] * tot_v], 1) / 0.60   # texture tile: 0.60 m
    # The sheet turned back over the top 17 cm, with a rolled lip at the edge.
    def spos(u, v):
        s = u * tot_u - hang
        t = v * 0.19 - 0.02
        q = pos(u, np.clip(t, 0, None) / tot_v)
        lip = t < 0
        q[..., 1] = q[..., 1] + 0.005 - lip * (0.012 * smooth01(-t / 0.02))
        q[..., 2] = np.where(lip, z_edge - 0.004 + 0.0 * s, q[..., 2])
        return q
    SP, stri, suv = grid_mesh(nu, 14, spos)
    suvm = np.stack([suv[:, 0] * tot_u, suv[:, 1] * 0.19], 1) / 0.60
    return (P, tri, uvm), (SP, stri, suvm)


def pillow_part(B):
    """A feather pillow in a cotton case, dented where her head and shoulders press it down.

    A standard pillow (about 64 x 42 cm here) is not a box: the case is two cotton panels sewn at
    a seam, so its section is a lens, full in the middle and tapering to the seam all round, with
    the corners (the "ears") thinnest. It sits flat on the mattress, and where her head presses in
    the cloth pulls into soft creases that run out from the dent toward the edges."""
    from scipy.spatial import cKDTree
    head_v = np.flatnonzero(B.w_head > 0.5)
    occ = B.H[head_v][np.argmin(B.H[head_v, 1])]
    cx, cz = ORIGIN[0], max(occ[2] + 0.06, MATTRESS["z0"] + 0.20)
    a, c = 0.32, 0.21          # half width and half depth of the case
    T = 0.15                   # loft through the middle, top seam to bottom seam, unpressed
    y0 = BED_TOP + 0.30 * T    # the seam plane: the bottom panel is pressed flatter than the top
    nu, nv = 192, 96

    def pos(u, v):
        th = u * 2 * math.pi
        ph = (v - 0.5) * math.pi
        rho = np.cos(ph)                      # 0 at the middle of a panel, 1 at the seam
        up = np.sign(np.sin(ph))
        cs, sn = np.cos(th), np.sin(th)
        bx = a * np.sign(cs) * np.abs(cs) ** 0.5   # a squircle outline (exponent 4)
        bz = c * np.sign(sn) * np.abs(sn) ** 0.5
        # Ears: the corners pull in a little and are thinner (the filling cannot reach them).
        corner = (np.abs(cs) * np.abs(sn) * 2) ** 2
        x = cx + rho * bx * (1 - 0.05 * corner)
        z = cz + rho * bz * (1 - 0.05 * corner)
        g = (1 - rho ** 2.5) ** 0.55 * (1 - 0.45 * corner * rho)
        y = y0 + np.where(up > 0, 0.70, 0.30) * T * g * up
        return np.stack([x, np.maximum(y, BED_TOP + 0.002), z], -1)

    P, tri, uv = grid_mesh(nu, nv, pos)
    vv = np.repeat(np.linspace(0, 1, nv), nu)
    top = vv > 0.5
    near = np.flatnonzero(B.H[:, 2] < cz + c + 0.02)   # head, neck and shoulders (and upper arms)
    near = near[np.isin(near, B.used)]
    Tq = cKDTree(B.H[near][:, [0, 2]])
    lim = np.full(len(P), np.inf)
    for k, idx in enumerate(Tq.query_ball_point(P[:, [0, 2]], r=0.014)):
        if idx:
            lim[k] = B.H[near[idx], 1].min() - 0.009   # under the skin and the flannel over it
    target = np.where(top, np.minimum(P[:, 1], lim), P[:, 1])
    target = np.maximum(target, BED_TOP + 0.012)
    d = target - P[:, 1]
    # Spread the dent so the cloth slopes into it (Jacobi smoothing on the grid, keeping the minimum).
    D = d.reshape(nv, nu)
    for _ in range(40):
        S = 0.25 * (np.roll(D, 1, 1) + np.roll(D, -1, 1) + np.roll(D, 1, 0) + np.roll(D, -1, 0))
        D = np.minimum(D, 0.6 * D + 0.4 * S)
    dent = -D.reshape(-1) * top
    P[:, 1] -= dent
    # Creases: the case is pulled toward the dent, so folds radiate from it, deepest near it and
    # gone at the seam; plus the slack ripples of a case a size too big along the seam.
    dx, dz = P[:, 0] - occ[0], P[:, 2] - occ[2]
    ang = np.arctan2(dz, dx)
    r = np.hypot(dx, dz)
    wob = bake.fbm(P, 9, 2, seed=91)
    fold = (1 - np.abs(np.sin(5.5 * ang + 2.2 * wob))) ** 5
    pull = dent / max(float(dent.max()), 1e-6)
    reach = smooth01((r - 0.06) / 0.05) * smooth01((0.30 - r) / 0.12)
    rho_v = np.cos((vv - 0.5) * math.pi)
    edge = smooth01((rho_v - 0.80) / 0.15) * (1 - smooth01((rho_v - 0.985) / 0.015))
    slack = (0.5 + 0.5 * np.sin(np.repeat(np.linspace(0, 1, nu)[None], nv, 0).reshape(-1) * 2 * math.pi * 23 + 3 * wob)) ** 3
    P[:, 1] += top * (0.0045 * fold * reach * (0.35 + 0.65 * smooth01(pull * 4 + 0.2)) + 0.0025 * slack * edge)
    P[:, 1] = np.where(top, np.minimum(P[:, 1], np.maximum(lim, BED_TOP + 0.012)), P[:, 1])  # creases stay under her
    # Where the dent reaches the seam, the bottom panel must give way under the top one, or the top
    # panel sinks through it and the case shows a torn notch: keep every bottom-panel vertex just
    # under its mirror on the top panel.
    Y = P[:, 1].reshape(nv, nu)
    Y = np.minimum(Y, Y[::-1] - 0.004 * (np.arange(nv) < nv // 2)[:, None] + 1.0 * (np.arange(nv) >= nv // 2)[:, None])
    P[:, 1] = np.maximum(Y.reshape(-1), BED_TOP + 0.002)
    return P, tri, uv * np.array([2.0, 1.0])


def tube(path, radius, seg=6):
    path = np.asarray(path, float)
    # Catmull-Rom resample to 1 cm.
    pts = [path[0]]
    for i in range(len(path) - 1):
        p0, p1, p2, p3 = path[max(i - 1, 0)], path[i], path[i + 1], path[min(i + 2, len(path) - 1)]
        n = max(2, int(np.linalg.norm(p2 - p1) / 0.012))
        for t in np.linspace(0, 1, n + 1)[1:]:
            t2, t3 = t * t, t * t * t
            pts.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    pts = np.array(pts)
    tng = np.gradient(pts, axis=0)
    tng /= np.linalg.norm(tng, axis=1, keepdims=True)
    ref = np.array([0, 1.0, 0])
    V, UV = [], []
    n = np.cross(tng[0], ref)
    if np.linalg.norm(n) < 1e-6:
        n = np.cross(tng[0], [1.0, 0, 0])
    for k, (p, t) in enumerate(zip(pts, tng)):
        n = n - t * np.dot(n, t)  # parallel transport: no twist
        n /= np.linalg.norm(n)
        bvec = np.cross(t, n)
        for j in range(seg):
            a = 2 * math.pi * j / seg
            V.append(p + radius * (math.cos(a) * n + math.sin(a) * bvec))
            UV.append((j / seg, k * 0.05))
    V = np.array(V)
    tri = []
    for k in range(len(pts) - 1):
        for j in range(seg):
            a, b = k * seg + j, k * seg + (j + 1) % seg
            c, d = a + seg, b + seg
            tri += [(a, b, d), (a, d, c)]
    return V, np.array(tri), np.array(UV)


def ellipsoid(c, r, R=np.eye(3), nu=16, nv=10):
    def pos(u, v):
        th, ph = u * 2 * math.pi, (v - 0.5) * math.pi
        q = np.stack([np.cos(ph) * np.cos(th) * r[0], np.sin(ph) * r[1], np.cos(ph) * np.sin(th) * r[2]], -1)
        return q @ R.T + c
    return grid_mesh(nu, nv, pos)


# ---- landmarks (rest, standing, metres: y up, +z forward, +x her left) ------------------------


class Marks:
    def __init__(self, B):
        R, rig = B.rest, B.rig
        self.eL, self.eR = B.eye_rest["L"][0] * B.scale, B.eye_rest["R"][0] * B.scale
        self.eye_mid = 0.5 * (self.eL + self.eR)
        e = self.eye_mid
        used = B.used
        mid = used[(np.abs(R[used, 0]) < 0.005) & (R[used, 2] > e[2] - 0.02)]
        nz = mid[(R[mid, 1] < e[1] - 0.015) & (R[mid, 1] > e[1] - 0.065)]
        self.nose = R[nz[np.argmax(R[nz, 2])]]
        # Stomion: the deepest point of the front profile between the lips.
        lp = mid[(R[mid, 1] < e[1] - 0.060) & (R[mid, 1] > e[1] - 0.105)]
        ys = np.arange(e[1] - 0.105, e[1] - 0.060, 0.002)
        prof = np.array([R[lp][np.abs(R[lp, 1] - y) < 0.0015, 2].max() if (np.abs(R[lp, 1] - y) < 0.0015).any() else -1 for y in ys])
        ok = prof > -1
        ys, prof = ys[ok], prof[ok]
        k0, k1 = np.argmax(prof[: len(prof) // 2]), len(prof) // 2 + np.argmax(prof[len(prof) // 2:])
        lo, hi = sorted((k0, k1))
        k = lo + int(np.argmin(prof[lo:hi + 1])) if hi > lo else len(prof) // 2
        self.mouth = np.array([0.0, ys[k], prof[k]])
        ch = mid[(R[mid, 1] < self.mouth[1] - 0.02) & (R[mid, 1] > self.mouth[1] - 0.075) & (R[mid, 2] > self.mouth[2] - 0.035)]
        self.chin = R[ch[np.argmin(R[ch, 1])]]  # menton: the lowest point of the chin
        self.neck = rig.head_tail(R, "neck01")[0]
        self.clav = 0.5 * (rig.head_tail(R, "clavicle.L")[0] + rig.head_tail(R, "clavicle.R")[0])
        self.fingers = {}
        self.dors = {}
        for t, side in (("L", 1.0), ("R", -1.0)):
            self.dors[t] = dorsal(R, rig, t, side)
            self.fingers[t] = [rig.head_tail(R, f"finger{f}-3.{t}")[1] for f in range(1, 6)]
            self.fingers[t + "k"] = [rig.head_tail(R, f"finger{f}-1.{t}")[0] for f in range(2, 6)]
            self.fingers[t + "w"] = rig.head_tail(R, f"wrist.{t}")[0]
            self.fingers[t + "e"] = rig.head_tail(R, f"lowerarm01.{t}")[0]


def hairness(P, M):
    rel = P - M.eye_mid
    zr, yr = rel[:, 2], rel[:, 1]
    lim = np.interp(zr, [-0.20, -0.115, -0.085, -0.055, -0.025, 0.05], [-0.060, -0.050, 0.030, 0.035, 0.060, 0.062])
    h = smooth01((yr - lim) / 0.012)
    ear = (np.abs(rel[:, 0]) > 0.060) & (yr < 0.035) & (yr > -0.045) & (zr < -0.045) & (zr > -0.115)
    return np.where(ear, 0.0, h)


def gown_flag(P, M, B, src=None):
    """Covered by the nightgown: the torso and the arms to 4 cm above the wrist; a round neck that
    covers her shoulders, with a shallow scoop at the front (research/16 R16-6: the old line sat
    below the shoulder tops, an off-the-shoulder neckline that left her shoulders and upper chest
    bare - from the bedside chair it read as a gown open down the front)."""
    y, z = P[:, 1], P[:, 2]
    sh = smooth01((np.abs(P[:, 0]) - 0.055) / 0.03)          # 0 round the neck, 1 out on the shoulders
    front = smooth01((z - (M.neck[2] + 0.01)) / 0.04) * (1 - sh)
    line = M.clav[1] + 0.035 + 0.035 * sh - 0.045 * front + 0.012 * smooth01(((M.neck[2] - 0.02) - z) / 0.03)
    g = y < line
    for t in ("L", "R"):
        e, w = M.fingers[t + "e"], M.fingers[t + "w"]
        d = w - e
        tt = ((P - e) @ d) / (d @ d)
        side = np.sign(P[:, 0]) == (1 if t == "L" else -1)
        g &= ~(side & (B.w_arm > 0.5) & (tt > 0.86))
    return g


# ---- textures --------------------------------------------------------------------------------

SKIN = np.array([0.52, 0.45, 0.40])   # R16-6: ashen (was 0.60/0.45/0.385, which read salmon under 2700 K)
LIPS = np.array([0.36, 0.25, 0.285])   # mauve: a little cyanosis, she is on oxygen
BROW = np.array([0.42, 0.40, 0.38])
NAIL = np.array([0.52, 0.46, 0.50])   # pale, faintly blue nail beds


def line(x, width=0.12):
    f = x - np.floor(x)
    return np.exp(-((f - 0.5) / width) ** 2)


def skin_maps(tx, P, N, M):
    n = len(P)
    rel = P - M.eye_mid
    front = np.clip(N[:, 2], 0, 1)
    f1 = bake.fbm(P, 40, 4, seed=1)
    f2 = bake.fbm(P, 420, 3, seed=2)
    f3 = bake.value_noise(P, 2600, seed=3)
    col = np.tile(SKIN, (n, 1)) * (1 + 0.07 * f1)[:, None]
    # Real skin is never one colour: blotches of redder (capillaries) and sallower (yellow, grey)
    # tone a few centimetres across, and finer mottling inside them.
    hue = bake.fbm(P, 18, 3, seed=11)
    mot = bake.fbm(P, 90, 2, seed=12)
    col *= (1 + 0.06 * hue[:, None] * np.array([1.0, -0.35, -0.55]) + 0.035 * mot[:, None] * np.array([0.5, -0.2, -0.6]))
    hair = hairness(P, M)
    head = P[:, 1] > M.clav[1] + 0.02
    # Colour zones.
    red = sum(bake.soft(bake.dist_to(P, M.eye_mid + [s * 0.036, -0.032, -0.004]), 0.006, 0.03) for s in (1, -1)) * 0.6
    red += bake.soft(bake.dist_to(P, M.nose + [0, 0.002, -0.004]), 0.004, 0.018)
    red += 0.6 * ((np.abs(rel[:, 0]) > 0.062) & head & (rel[:, 2] < -0.04)) * smooth01((np.abs(rel[:, 0]) - 0.062) / 0.01)
    cap = 0.5 + 0.5 * bake.fbm(P, 300, 2, seed=5)
    col = col * (1 - 0.35 * np.clip(red * cap, 0, 1))[:, None] + (col * [1.12, 0.86, 0.84]) * (0.35 * np.clip(red * cap, 0, 1))[:, None]
    for e in (M.eL, M.eR):
        und = bake.soft(bake.dist_to(P, e + [0, -0.017, 0.004]), 0.004, 0.017)
        col *= (1 - und[:, None] * (1 - np.array([0.80, 0.73, 0.79])))
        lid = bake.soft(bake.dist_to(P, e + [0, 0.004, 0.006]), 0.008, 0.02) * (rel[:, 1] > e[1] - M.eye_mid[1] - 0.002)
        col *= (1 - lid[:, None] * (1 - np.array([0.93, 0.83, 0.83])))
    m = M.mouth
    dx = P[:, 0] / 0.0245
    up = np.clip((P[:, 1] - m[1]) / 0.0095, 0, None)
    dn = np.clip((m[1] - P[:, 1]) / 0.011, 0, None)
    bow = 1 - 0.18 * np.exp(-(dx * 6) ** 2)
    lips = bake.soft(np.sqrt(dx ** 2 + (up / bow) ** 2 + dn ** 2), 0.80, 1.02) * (P[:, 2] > m[2] - 0.014) * head
    col = col * (1 - lips[:, None]) + LIPS * (1 + 0.08 * f2)[:, None] * lips[:, None]
    # Age spots (solar lentigines): forehead, temples, cheekbones, the backs of the hands.
    spots_where = np.clip(bake.soft(np.abs(rel[:, 1] - 0.02), 0.03, 0.07) * head + (P[:, 1] < M.clav[1] - 0.25) * 1.0, 0, 1)
    w = bake.worley(P, 0.011, seed=4)
    spot = bake.soft(w, 0.08, 0.2) * (bake.value_noise(P, 55, seed=6) > 0.15) * spots_where * (1 - lips)
    col *= (1 - 0.32 * spot[:, None] * np.array([0.6, 0.8, 1.0]))
    # Brows: thin, grey, a few strands.
    for e, s in ((M.eL, 1), (M.eR, -1)):
        ddx = (P[:, 0] - e[0]) * s
        by = e[1] + 0.019 + 0.005 * np.cos(np.clip(ddx / 0.028, -1, 1) * 1.4) - 0.004 * np.clip(ddx / 0.028, 0, 1)
        brow = bake.band(P[:, 1] - by, -0.0035, 0.0035, 0.002) * bake.band(ddx, -0.020, 0.026, 0.004) * (P[:, 2] > e[2] - 0.005)
        strands = np.clip((bake.value_noise(P * [1, 6, 1], 900, seed=7) + 0.1) * 2, 0, 1)
        col = col * (1 - 0.55 * (brow * strands)[:, None]) + BROW * 0.55 * (brow * strands)[:, None]
    # Scalp under the hair shell: painted with the hair itself (white set hair over pink scalp),
    # so where the alpha-tested shell lets the skin through it reads as thin hair, not a bald head.
    st = (0.6 * bake.value_noise(P * [1.0, 0.10, 1.0], 520, seed=21) + 0.4 * bake.value_noise(P * [1.0, 0.16, 1.0], 160, seed=23)) * 0.5 + 0.5
    hc = np.array([0.62, 0.60, 0.56]) * (0.7 + 0.3 * st)[:, None]
    scalp = np.array([0.60, 0.43, 0.39])
    mixh = np.clip(0.35 + 0.6 * st, 0, 1) * hair
    col = col * (1 - hair[:, None]) + (scalp * (1 - mixh / np.maximum(hair, 1e-6))[:, None] * hair[:, None] + hc * mixh[:, None])
    # Hands: knuckles, veins, nails.
    nails = np.zeros(n)
    knuck = np.zeros(n)
    veins = np.zeros(n)
    for t in ("L", "R"):
        d = M.dors[t]
        for tip in M.fingers[t]:
            nails = np.maximum(nails, bake.soft(bake.dist_to(P, tip - d * 0.003), 0.006, 0.010) * (N @ d > 0.35))
        for k in M.fingers[t + "k"]:
            knuck = np.maximum(knuck, bake.soft(bake.dist_to(P, k + d * 0.008), 0.004, 0.013))
        wr = M.fingers[t + "w"]
        dors = bake.soft(bake.dist_to(P, wr + d * 0.01), 0.02, 0.07) * (N @ d > 0.2)
        rid = 1 - np.abs(bake.value_noise(P * [1, 0.35, 1], 140, seed=8))
        veins = np.maximum(veins, smooth01((rid - 0.90) / 0.06) * dors)
    col *= (1 - 0.25 * knuck[:, None] * np.array([-0.2, 0.5, 0.5]))
    col *= (1 - 0.22 * veins[:, None] * np.array([0.6, 0.35, 0.0]))
    col = col * (1 - nails[:, None]) + NAIL * nails[:, None]
    # She is dying: grey under the colour.
    col = col * 0.70 + np.array([0.50, 0.48, 0.45]) * 0.30   # R16-6: more pallor (was 0.16)
    # Height (metres).
    H = 0.00006 * f2 - 0.00003 * (f3 > 0.5)
    fh = bake.band(rel[:, 1], 0.030, 0.078, 0.008) * bake.band(rel[:, 0], -0.050, 0.050, 0.012) * front * (1 - hair)
    H -= 0.00030 * fh * line(rel[:, 1] / 0.0085 + 0.6 * f1, 0.13)
    for e, s in ((M.eL, 1), (M.eR, -1)):
        oc = e + [s * 0.021, -0.001, -0.007]
        q = P - oc
        r = np.linalg.norm(q[:, :2], axis=1)
        ang = np.arctan2(q[:, 1], np.abs(q[:, 0]) + 1e-6)
        cf = bake.band(r, 0.004, 0.026, 0.004) * (q[:, 0] * s > -0.002) * (np.abs(ang) < 1.2)
        H -= 0.00024 * cf * line(ang * 7 / math.pi + 0.4 * f1, 0.16)
        rr = bake.dist_to(P, e)
        ue = bake.band(rr, 0.0145, 0.024, 0.002) * (P[:, 1] < e[1] - 0.006) * (np.abs(P[:, 0] - e[0]) < 0.018)
        H -= 0.00016 * ue * line(rr / 0.0032, 0.18)
    pl = bake.band(P[:, 1] - m[1], 0.002, 0.016, 0.002) * (np.abs(P[:, 0]) < 0.021) * (P[:, 2] > m[2] - 0.01) * (1 - lips)
    H -= 0.00014 * pl * line(P[:, 0] / 0.0034 + 0.3 * f1, 0.14)
    H -= 0.00010 * lips * line(P[:, 0] / 0.0016 + 0.5 * f1, 0.2)
    nk = bake.band(P[:, 1] - M.chin[1], -0.075, -0.012, 0.006) * front * (np.abs(P[:, 0]) < 0.06)
    H -= 0.00035 * nk * line(P[:, 1] / 0.013 + 0.25 * f1, 0.12)
    H -= 0.00012 * knuck * line(bake.dist_to(P, P * 0) / 0.0016, 0.2)
    H += 0.00025 * veins
    nrm = bake.height_to_normal(tx, H, 1.0)
    rough = 0.56 + 0.06 * f1 - 0.08 * bake.soft(bake.dist_to(P, M.nose), 0.008, 0.03) \
        - 0.05 * fh + 0.06 * lips - 0.26 * nails
    from scipy import ndimage
    Himg = tx.image(H)[..., 0]
    cav = np.clip((Himg - ndimage.gaussian_filter(Himg, 3)) / 0.00025, -1, 0)
    ao = 1 + 0.35 * cav[tx.ij[:, 1], tx.ij[:, 0]]
    return col, nrm, np.stack([ao, np.clip(rough, 0.25, 0.9), np.zeros(n)], 1)


def loose_sleeves(Gp, H, B):
    """research/15 P7: a flannel nightgown's sleeves are not a second skin. Cut for a looser arm,
    they stand 1-1.6 cm off it (most at the elbow), lying on the bedspread they slump: snug along
    the top where the cloth hangs from, full at the sides, flattened underneath; the extra length
    gathers in soft rings at the inside of the elbow and above the cuff, and the cuff itself closes
    in to the wrist. Measured from each arm bone's axis in the posed body (arms on the quilt)."""
    out = Gp.copy()
    rig = B.rig
    up = np.array([0.0, 1.0, 0.0])
    for t in ("L", "R"):
        sh = rig.head_tail(H, f"upperarm01.{t}")[0]
        el = rig.head_tail(H, f"lowerarm01.{t}")[0]
        wr = rig.head_tail(H, f"wrist.{t}")[0]
        side = np.sign(sh[0] - ORIGIN[0])
        av = np.flatnonzero((B.w_arm > 0.35) & (np.sign(H[:, 0] - ORIGIN[0]) == side))
        if not len(av):
            continue
        L1, L2 = np.linalg.norm(el - sh), np.linalg.norm(wr - el)
        best = None
        for a, b, s0 in ((sh, el, 0.0), (el, wr, L1)):
            d = b - a
            u = np.clip(((H[av] - a) @ d) / (d @ d), 0, 1)
            q = a + u[:, None] * d
            dist = np.linalg.norm(H[av] - q, axis=1)
            cand = (dist, q, s0 + u * np.linalg.norm(d))
            if best is None:
                best = cand
            else:
                m = cand[0] < best[0]
                best = (np.where(m, cand[0], best[0]), np.where(m[:, None], cand[1], best[1]),
                        np.where(m, cand[2], best[2]))
        dist, q, sl = best
        r = Gp[av] - q
        rl = np.maximum(np.linalg.norm(r, axis=1), 1e-6)
        rn = r / rl[:, None]
        cuff = L1 + L2 - 0.04                       # the hem (gown_flag: 4 cm above the wrist)
        taper = smooth01((cuff - sl) / 0.05)        # the cuff closes in
        elbow = np.exp(-((sl - L1) / 0.07) ** 2)
        loose = (0.010 + 0.006 * elbow) * (0.6 + 0.4 * smooth01((sl - 0.03) / 0.08))   # snug at the shoulder seam
        h = rn @ up
        slump = 0.35 + 0.65 * (1 - np.abs(h)) ** 0.7 # snug on top, full at the sides
        slump = np.where(h < -0.3, slump * 0.55, slump)                                  # flattened on the quilt
        ang = np.arctan2(rn @ np.cross(up, (wr - sh) / np.linalg.norm(wr - sh)), h)
        gather = (0.35 * elbow + 0.25 * np.exp(-((sl - (cuff - 0.06)) / 0.05) ** 2) + 0.12)
        folds = 0.0035 * gather * np.sin(sl * 2 * np.pi / 0.042 + 1.6 * ang + 0.8 * side)
        extra = (loose * slump + folds) * taper
        w = smooth01((B.w_arm[av] - 0.35) / 0.3)
        out[av] = Gp[av] + rn * (extra * w)[:, None]
    return out


def gown_maps(tx, P, N):
    """Cotton flannel, washed-out powder blue, a small white sprig print, soft fuzz. Not rose: under
    the warm lamp a pink gown read as bare skin (design/PRODUCTION_BIBLE.md section 7.1)."""
    n = len(P)
    f1 = bake.fbm(P, 25, 3, seed=11)
    base = np.array([0.36, 0.42, 0.50]) * (1 + 0.05 * f1)[:, None]
    w = bake.worley(P, 0.022, seed=12)
    sprig = bake.soft(w, 0.10, 0.17)
    w2 = bake.worley(P + 0.011, 0.022, seed=13)
    leaf = bake.soft(w2, 0.06, 0.11)
    col = base * (1 - sprig[:, None]) + np.array([0.70, 0.66, 0.60]) * sprig[:, None]
    col = col * (1 - leaf[:, None]) + np.array([0.30, 0.36, 0.26]) * leaf[:, None]
    H = 0.00012 * bake.fbm(P, 1100, 2, seed=14) + 0.0009 * bake.fbm(P, 30, 3, seed=15)
    nrm = bake.height_to_normal(tx, H, 1.0)
    return col, nrm, np.stack([np.ones(n), np.full(n, 0.9), np.zeros(n)], 1)


def hair_maps(tx, P, N, M):
    n = len(P)
    h = hairness(P, M)
    rel = P - M.eye_mid
    # Strands, roughly front to back: long and coherent (an isotropic noise at texel scale, cut at
    # the alpha threshold, read as white dots on a bald scalp). Two scales: locks and hairs.
    flow = 0.6 * bake.value_noise(P * [1.0, 0.10, 1.0], 520, seed=21) + 0.4 * bake.value_noise(P * [1.0, 0.16, 1.0], 160, seed=23)
    curl = bake.worley(P, 0.016, seed=22)                         # the set: flattened pin curls
    dens = 0.80 + 0.35 * smooth01((rel[:, 1] - 0.02) / 0.06) - 0.30 * (1 - h)
    alpha = np.clip((flow * 0.5 + 0.5) * 1.5 * dens + 0.22 * (1 - curl), 0, 1) * smooth01(h * 1.6)
    col = np.array([0.66, 0.64, 0.60]) * (0.75 + 0.25 * (flow * 0.5 + 0.5))[:, None] * (0.85 + 0.15 * curl)[:, None]
    H = 0.0009 * (1 - curl) + 0.00015 * flow
    nrm = bake.height_to_normal(tx, H, 1.0)
    orm = np.stack([0.75 + 0.25 * curl, np.full(n, 0.62), np.zeros(n)], 1)
    return np.concatenate([col, alpha[:, None]], 1), nrm, orm


def chenille_tile(N_px=1024, seed=31):
    """A 0.60 m seamless tile of a 1950s chenille bedspread: tufted rows and a diamond medallion
    lattice on a flat cotton ground, faded blue-grey, with twenty years of washing in it."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:N_px, 0:N_px] / N_px   # 0..1 over 0.60 m
    rows = 40
    tufts = np.exp(-(((x * rows) % 1 - 0.5) / 0.22) ** 2) * (0.6 + 0.4 * np.sin(y * 2 * math.pi * 120) ** 2)
    u, v = (x + y) % (1 / 3) * 3, (x - y) % (1 / 3) * 3
    diamond = np.exp(-((u - 0.5) / 0.06) ** 2) + np.exp(-((v - 0.5) / 0.06) ** 2)
    cx, cy = (x * 3) % 1 - 0.5, (y * 3) % 1 - 0.5
    rr = np.hypot(cx, cy)
    medal = np.exp(-((rr - 0.22) / 0.03) ** 2) + np.exp(-((rr - 0.10) / 0.025) ** 2)
    pile = np.clip(0.55 * tufts * (rr > 0.28) + 0.9 * np.clip(diamond, 0, 1) + 0.9 * medal, 0, 1)
    f = np.fft.fftfreq(N_px)
    FX, FY = np.meshgrid(f, f)
    nz = np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((N_px, N_px))) * np.exp(-(np.hypot(FX, FY) * 40) ** 2)))
    nz = (nz - nz.mean()) / (nz.std() + 1e-9)
    ground = np.array([0.40, 0.45, 0.52])
    tuft = np.array([0.52, 0.56, 0.62])
    col = ground * (1 - pile[..., None]) + tuft * pile[..., None]
    col *= (1 + 0.05 * nz)[..., None]
    H = 0.0018 * pile
    texel = 0.60 / N_px
    gx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / (2 * texel)
    gy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) / (2 * texel)
    nrm = np.stack([-gx, gy, np.ones_like(gx)], -1)
    nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
    orm = np.stack([1 - 0.25 * (1 - pile), 0.95 - 0.05 * pile, np.zeros_like(pile)], -1)
    return col, nrm, orm


def srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def save_png(folder, name, arr, is_srgb):
    from PIL import Image
    os.makedirs(folder, exist_ok=True)
    p = os.path.join(folder, name)
    a = np.clip(arr, 0, 1)
    Image.fromarray((a * 255 + 0.5).astype(np.uint8)).save(p, optimize=True)
    rel = os.path.relpath(p, LIB)
    u = str(uuid.uuid5(NS, rel))
    with open(p + ".meta", "w") as fh:
        json.dump({"victus_meta": 1, "uuid": u, "importer": "texture",
                   "settings": {"srgb": is_srgb, "mipmaps": True, "max_size": 4096, "flip_y": False,
                                "filter": "linear", "compression": "auto"}}, fh, indent=2)
    return u


def save_vmat(folder, name, color=(1, 1, 1, 1), tex=None, rough=1.0, alpha_cutoff=0.0, double=False, note="",
              sheen=None, sss=None):
    """sheen = (linear rgb, roughness): the retro-reflective fuzz of cloth (VICTUS ADR-0231).
    sss = (linear rgb, thickness 0..1): light scattering under the surface (ADR-0233)."""
    os.makedirs(folder, exist_ok=True)
    uc = un = uo = None
    if tex is not None:
        c, nrm, orm = tex
        uc = save_png(folder, f"{name}_color.png", np.concatenate([srgb(c[..., :3]), c[..., 3:]], -1) if c.shape[-1] == 4 else srgb(c), True)
        un = save_png(folder, f"{name}_normal.png", nrm * 0.5 + 0.5, False)
        uo = save_png(folder, f"{name}_orm.png", orm, False)
    mat = {"victus_material": 1, "base_color": list(color), "base_color_texture": uc,
           "metallic": 1 if uo else 0, "roughness": 1 if uo else rough, "metallic_roughness_texture": uo,
           "normal_texture": un, "normal_scale": 1, "emissive": [0, 0, 0], "emissive_strength": 1,
           "emissive_texture": None, "alpha_cutoff": alpha_cutoff, "uv_scale": [1, 1], "uv_offset": [0, 0],
           "filter": "linear", "unlit": False, "double_sided": double, "shader": None, "shader_params": [],
           "vertex_alpha": "opacity", "coverage_response": 1, "blend": "opaque", "occlusion_strength": 1}
    if sheen:
        mat["sheen_color"], mat["sheen_roughness"] = list(sheen[0]), sheen[1]
    if sss:
        mat["subsurface_color"], mat["subsurface_thickness"] = list(sss[0]), sss[1]
    with open(os.path.join(folder, f"{name}.vmat"), "w") as fh:
        json.dump(mat, fh, indent=2)
    with open(os.path.join(folder, f"{name}.vmat.meta"), "w") as fh:
        json.dump({"victus_meta": 1, "uuid": str(uuid.uuid5(NS, os.path.relpath(os.path.join(folder, name), LIB) + "/vmat")),
                   "importer": "", "settings": {}}, fh, indent=2)
    # One provenance file per folder, one entry per material in it (mary_flat holds several).
    pp = os.path.join(folder, "provenance.json")
    prov = json.load(open(pp)) if os.path.exists(pp) else {}
    if "materials" not in prov:
        prov = {"author": "Mary (tools/make_mary.py)", "license": "CC0-1.0", "materials": {}}
    prov["materials"][name] = note or "procedural; geometry from the MakeHuman CC0 base mesh"
    prov["materials"] = dict(sorted(prov["materials"].items()))
    with open(pp, "w") as fh:
        json.dump(prov, fh, indent=2)


def bake_maps(r_house, r_rest, size, fn):
    tx = bake.rasterize(r_rest, size)
    P = tx.interp(r_rest.pos)
    Nr = tx.interp(r_rest.nrm)
    Nr /= np.maximum(np.linalg.norm(Nr, axis=1, keepdims=True), 1e-9)
    tx.r = r_house  # the normal map lives in the house-space tangent frame the mesh carries
    col, nrm, orm = fn(tx, P, Nr)
    m = tx.mask()
    out = []
    for vals in (col, bake.encode_normal(nrm), orm):
        img = bake.dilate(tx.image(vals), m, steps=10)
        out.append(img)
    out[1] = out[1] * 2 - 1
    return out


# ---- assembly --------------------------------------------------------------------------------


def repack(q, density=None, padding=0.008):
    """meshops.repack_islands, but tall islands are turned on their side first so the shelves fill
    (the MakeHuman head island is twice as tall as it is wide and left two thirds of the atlas empty)."""
    lab = meshops.uv_islands(q.fuv, len(q.uv))
    uv = q.uv.copy()
    for i in range(lab.max() + 1):
        ids = np.unique(q.fuv[lab == i])
        ext = uv[ids].max(0) - uv[ids].min(0)
        if ext[1] > ext[0] * 1.15:
            c = uv[ids].mean(0)
            d = uv[ids] - c
            uv[ids] = c + np.stack([d[:, 1], -d[:, 0]], 1)
    return meshops.repack_islands(meshops.Quads(q.v, q.f, uv, q.fuv), density, padding)


def write_glb(path, meshes):
    """meshes: list of (name, pos, nrm, tan, uv, tri), positions relative to ORIGIN."""
    bin_ = bytearray()
    views, accs, jm, nodes = [], [], [], []

    def add(arr, comp, typ, target, minmax=False):
        nonlocal bin_
        while len(bin_) % 4:
            bin_.append(0)
        data = arr.tobytes()
        views.append({"buffer": 0, "byteOffset": len(bin_), "byteLength": len(data), "target": target})
        bin_ += data
        a = {"bufferView": len(views) - 1, "componentType": comp, "count": len(arr), "type": typ}
        if minmax:
            a["min"], a["max"] = arr.min(0).tolist(), arr.max(0).tolist()
        accs.append(a)
        return len(accs) - 1

    def sparse(count, idx, vals, minmax=False):
        """A sparse VEC3 accessor (glTF 2.0 3.6.2.3) with no base view: zero except at idx."""
        nonlocal bin_
        vals = np.asarray(vals[idx], np.float32)
        while len(bin_) % 4:
            bin_.append(0)
        ib = np.asarray(idx, np.uint32).tobytes()
        views.append({"buffer": 0, "byteOffset": len(bin_), "byteLength": len(ib)})
        bin_ += ib
        iv = len(views) - 1
        while len(bin_) % 4:
            bin_.append(0)
        vb = vals.tobytes()
        views.append({"buffer": 0, "byteOffset": len(bin_), "byteLength": len(vb)})
        bin_ += vb
        a = {"componentType": 5126, "count": count, "type": "VEC3",
             "sparse": {"count": len(idx), "indices": {"bufferView": iv, "componentType": 5125},
                        "values": {"bufferView": len(views) - 1}}}
        if minmax:
            a["min"] = np.minimum(vals.min(0), 0).tolist() if len(idx) else [0, 0, 0]
            a["max"] = np.maximum(vals.max(0), 0).tolist() if len(idx) else [0, 0, 0]
        accs.append(a)
        return len(accs) - 1

    for k, (name, pos, nrm, tan, uv, tri) in enumerate(meshes):
        attrs = {"POSITION": add(np.asarray(pos, np.float32), 5126, "VEC3", 34962, True),
                 "NORMAL": add(np.asarray(nrm, np.float32), 5126, "VEC3", 34962),
                 "TANGENT": add(np.asarray(tan, np.float32), 5126, "VEC4", 34962),
                 "TEXCOORD_0": add(np.asarray(uv, np.float32), 5126, "VEC2", 34962)}
        if name in VCOL:
            attrs["COLOR_0"] = add(np.asarray(VCOL[name], np.float32), 5126, "VEC4", 34962)
        ind = add(np.asarray(tri, np.uint32).reshape(-1), 5125, "SCALAR", 34963)
        prim = {"attributes": attrs, "indices": ind}
        mesh = {"name": name, "primitives": [prim]}
        targets = dict(MORPH_OUT) if name == "Skin" else {}
        targets.update(PART_MORPHS.get(name, {}))
        if targets:
            prim["targets"] = []
            for tname, (dp, dn) in targets.items():
                moved = np.flatnonzero((np.abs(dp).max(1) > 1e-6) | (np.abs(dn).max(1) > 1e-4))
                prim["targets"].append({"POSITION": sparse(len(pos), moved, dp, True),
                                        "NORMAL": sparse(len(pos), moved, dn)})
            mesh["extras"] = {"targetNames": list(targets)}
            mesh["weights"] = [0.0] * len(targets)
        jm.append(mesh)
        nodes.append({"mesh": k, "name": name})
    gl = {"asset": {"version": "2.0", "generator": "Mary tools/make_mary.py"}, "scene": 0,
          "scenes": [{"nodes": list(range(len(nodes)))}], "nodes": nodes, "meshes": jm,
          "buffers": [{"byteLength": len(bin_)}], "bufferViews": views, "accessors": accs}
    js = json.dumps(gl, separators=(",", ":")).encode()
    while len(js) % 4:
        js += b" "
    while len(bin_) % 4:
        bin_.append(0)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(bin_)))
        f.write(struct.pack("<II", len(js), 0x4E4F534A) + js)
        f.write(struct.pack("<II", len(bin_), 0x004E4942) + bytes(bin_))


def rend(pos, tri, uv):
    nrm = meshops.vertex_normals(pos, tri)
    return meshops.Renderable(pos, nrm, uv, meshops.tangents(pos, nrm, uv, tri), tri, np.arange(len(pos)))


def quads_rend(v, f, uv, fuv, normals=None):
    return meshops.renderable(meshops.Quads(v, f, uv, fuv), normals)


def assemble(B, size):
    M = Marks(B)
    nv, rig = B.nv, B.rig
    tri_all = meshops.triangulate(B.f)
    w_neck = bone_weight(rig, nv, ("neck",))
    head_only = (B.w_head - w_neck) > 0.5
    # The quilt: over everything below the armpits except the arms.
    clav_z = 0.5 * (rig.head_tail(B.H, "clavicle.L")[0][2] + rig.head_tail(B.H, "clavicle.R")[0][2])
    z_edge = clav_z + 0.11   # the quilt up over her chest, turned down under the arms
    under = np.flatnonzero((B.w_arm < 0.3) & (B.w_head < 0.3))
    under = under[np.isin(under, B.used)]
    G = body_heightfield(B, under)
    # Lift the arms onto the quilt (per side, a smooth lift along the arm).
    H = B.H.copy()
    Hc = B.Hc.copy()
    for side in (1, -1):
        av = np.flatnonzero((B.w_arm > 0.05) & (np.sign(H[:, 0] - ORIGIN[0]) == side))
        av = av[np.isin(av, B.used)]
        zb = np.arange(MATTRESS["z0"], MATTRESS["z1"], 0.01)
        need = np.zeros(len(zb))
        core = av[B.w_arm[av] > 0.5]
        k = np.clip(((H[core, 2] - zb[0]) / 0.01).astype(int), 0, len(zb) - 1)
        q = G.sample(H[core, 0], H[core, 2]) + 0.014 + 0.004 - H[core, 1]
        q = np.where(H[core, 2] > z_edge - 0.02, q, 0)
        np.maximum.at(need, k, q)
        from scipy.ndimage import gaussian_filter1d, maximum_filter1d
        need = gaussian_filter1d(maximum_filter1d(np.clip(need, 0, None), 9), 4)
        lift = np.interp(H[av, 2], zb, need) * B.w_arm[av]
        H[av, 1] += lift
        Hc[av, 1] += lift
    Q = lambda x, z: G.sample(x, z) + 0.014  # noqa: E731

    # Region flags per vertex.
    gown = gown_flag(B.rest, M, B) & ~head_only
    inside = (H[:, 2] > z_edge + 0.01) & (H[:, 0] > MATTRESS["x0"]) & (H[:, 0] < MATTRESS["x1"])
    hidden = inside & (H[:, 1] < Q(H[:, 0], H[:, 2]) - 0.004) & (B.w_arm < 0.5)
    fused = np.isin(B.f, B.used).all(1)
    covered = gown | hidden
    skin_faces = np.flatnonzero(fused & ~covered[B.f].all(1))
    print("skin quads", len(skin_faces), "head", int(head_only[B.f[skin_faces]].any(1).sum()), "gown quads", int((fused & gown[B.f].all(1)).sum()))
    below = (H[:, 2] > z_edge + 0.03) & (B.w_arm < 0.5)
    gown_faces = np.flatnonzero(fused & gown[B.f].all(1) & ~hidden[B.f].all(1) & ~below[B.f].all(1))
    hair_v = hairness(B.rest, M) > 0.02
    hair_faces = np.flatnonzero(fused & hair_v[B.f].all(1))

    Nh = meshops.vertex_normals(H, tri_all)
    parts = {}
    # Skin: subdivided once, the head given twice the texel density of the hands.
    q = meshops.Quads(H, B.f[skin_faces], B.uv, B.fuv[skin_faces])
    qs, used = q.subset(np.arange(len(skin_faces)))
    qd, S = meshops.catmull_clark(qs)
    rest_d, closed_d = S @ B.rest[used], S @ Hc[used]
    whead = S @ B.w_head[used]
    dens = np.where(whead[qd.f].mean(1) > 0.5, 2.3, 1.0)
    qd = repack(qd, dens)
    r_h = meshops.renderable(qd)
    r_r = meshops.renderable(meshops.Quads(rest_d, qd.f, qd.uv, qd.fuv))
    col, nrm, orm = bake_maps(r_h, r_r, size, lambda tx, P, N: skin_maps(tx, P, N, M))
    save_vmat(os.path.join(LIB, "mary_skin"), "mary_skin", tex=(col, nrm, orm), note="aged skin, procedural",
              sss=((0.72, 0.32, 0.22), 0.45))   # blood under thin old skin: the shadow edge softens and reddens
    # (R16-6: less saturated and thinner than D-48's 0.80/0.24/0.16 at 0.55, which read orange under 2700 K)
    parts["Skin"] = r_h
    # Blend shapes on the skin: the same subdivision and vertex split as the base, so every
    # renderable vertex has its delta; normals are taken from the morphed surface.
    MORPH_OUT.clear()
    for name, d in B.morph.items():
        dv = S @ d[used]
        rm = meshops.renderable(meshops.Quads(qd.v + dv, qd.f, qd.uv, qd.fuv))
        assert len(rm.pos) == len(r_h.pos) and (rm.src == r_h.src).all()
        MORPH_OUT[name] = (rm.pos - r_h.pos, rm.nrm - r_h.nrm)
    info_morphs = {n: float(np.abs(MORPH_OUT[n][0]).max()) for n in MORPH_OUT}
    print("blend shapes (max displacement, mm):", {n: round(v * 1000, 1) for n, v in info_morphs.items()})
    # Lids: the faces the closing moves, at their closed positions, over the open ones.
    moved = np.linalg.norm(closed_d - qd.v, axis=1) > 0.0004
    near_eye = np.minimum(np.linalg.norm(qd.v - B.eyes["L"][0], axis=1), np.linalg.norm(qd.v - B.eyes["R"][0], axis=1)) < 0.03
    lf = np.flatnonzero((moved & near_eye)[qd.f].sum(1) >= 3)
    ql, lu = meshops.Quads(closed_d, qd.f[lf], qd.uv, qd.fuv[lf]).subset(np.arange(len(lf)))
    rl = meshops.renderable(ql)
    rl.pos = rl.pos + rl.nrm * 0.0003
    parts["Lids"] = rl
    # Gown: a shell 4-7 mm off the skin, with soft folds; sleeves looser.
    rng_f = bake.fbm(B.rest, 22, 3, seed=41)
    off = 0.0045 + 0.0035 * (rng_f * 0.5 + 0.5) + 0.003 * (B.w_arm > 0.5)
    Gp = H + Nh * off[:, None]
    Gp = loose_sleeves(Gp, H, B)
    # Flannel does not follow the anatomy: relax the shell (Laplacian smoothing over the gown faces).
    gv = np.unique(B.f[gown_faces])
    nb = [[] for _ in range(nv)]
    for f4 in B.f[gown_faces]:
        for a_, b_ in ((0, 1), (1, 2), (2, 3), (3, 0)):
            nb[f4[a_]].append(f4[b_])
            nb[f4[b_]].append(f4[a_])
    # Smoothing with a floor: the cloth bridges hollows (between the breasts, under the
    # collarbones) instead of shrink-wrapping them, and never sinks back into the skin.
    torso = B.w_arm[gv] < 0.5
    # The floor is a smoothed body on the torso (the skin under the gown is not drawn, so the
    # flannel need not show every form of it), the real skin at the edges where skin shows.
    edge = np.zeros(nv, bool)
    cnt = np.zeros(nv, int)
    np.add.at(cnt, B.f[gown_faces].ravel(), 1)
    edge[gv] = cnt[gv] < 4
    for _ in range(2):
        e2 = edge.copy()
        for v in np.flatnonzero(edge):
            e2[nb[v]] = True
        edge = e2
    Hs = H.copy()
    for _ in range(25):
        avg = np.array([Hs[nb[v]].mean(0) if nb[v] else Hs[v] for v in gv])
        Hs[gv] = np.where((torso & ~edge[gv])[:, None], 0.4 * Hs[gv] + 0.6 * avg, Hs[gv])
    for it in range(36):
        avg = np.array([Gp[nb[v]].mean(0) if nb[v] else Gp[v] for v in gv])
        k = np.where(torso, 0.6, 0.2 if it < 4 else 0.0)   # sleeves: keep the folds (loose_sleeves)
        # The hems: smoothed only along themselves (a clean line, not pulled off the skin).
        rim = cnt[gv] < 4
        ravg = np.array([Gp[[u for u in nb[v] if cnt[u] < 4]].mean(0) if rim[i] and any(cnt[u] < 4 for u in nb[v]) else Gp[v]
                         for i, v in enumerate(gv)])
        avg = np.where(rim[:, None], ravg, avg)
        k = np.where(rim, 0.5, k)[:, None]
        Gp[gv] = (1 - k) * Gp[gv] + k * avg
        out = np.einsum("ij,ij->i", Gp[gv] - Hs[gv], Nh[gv])
        Gp[gv] += Nh[gv] * np.clip(0.004 - out, 0, None)[:, None]
    qg, gu = meshops.Quads(Gp, B.f[gown_faces], B.uv, B.fuv[gown_faces]).subset(np.arange(len(gown_faces)))
    qg = repack(qg)
    rg = meshops.renderable(qg)
    rgr = meshops.renderable(meshops.Quads(B.rest[gu], qg.f, qg.uv, qg.fuv))
    save_vmat(os.path.join(LIB, "mary_gown"), "mary_gown", tex=bake_maps(rg, rgr, size // 2, gown_maps), double=True,
              note="cotton flannel nightgown, procedural",
              sheen=((0.26, 0.25, 0.24), 0.55))
    parts["Gown"] = rg
    # Hair: thin white set hair, flattened where it rests on the pillow.
    head_low = H[head_only, 1].min()
    h = hairness(B.rest, M)
    top = smooth01((B.rest[:, 1] - M.eye_mid[1] - 0.02) / 0.08)
    flat = 0.15 + 0.85 * smooth01((H[:, 1] - head_low) / 0.045)
    hoff = (0.0035 + 0.010 * top * h + 0.002 * bake.fbm(B.rest, 60, 2, seed=42)) * flat
    Hp = H + Nh * hoff[:, None]
    qh, hu = meshops.Quads(Hp, B.f[hair_faces], B.uv, B.fuv[hair_faces]).subset(np.arange(len(hair_faces)))
    qh, Sh = meshops.catmull_clark(qh)   # 200 base quads are visibly faceted on a skull
    qh = repack(qh)
    rh = meshops.renderable(qh)
    # Volume: set hair stands off the scalp (about 2 cm at the crown, 1 cm at the temples, pressed
    # flat into the pillow), and one shell gave her the outline of a bare skull. Shell texturing:
    # HAIR_SHELLS copies of the shell between the scalp and the outer surface, all on the same
    # texture; vertex alpha falls outward so only the densest strands reach the outer shells (a
    # soft, broken silhouette), and vertex colour darkens toward the roots (hair shadows itself).
    hout = np.maximum((0.006 + 0.016 * top * h + 0.004 * bake.fbm(B.rest, 60, 2, seed=43)) * flat ** 1.5, hoff + 0.001)
    P1 = Sh @ (H + Nh * hout[:, None])[hu]
    shells, cols, nv0 = [], [], 0
    for k in range(HAIR_SHELLS):
        t = k / (HAIR_SHELLS - 1)
        rk = meshops.renderable(meshops.Quads(qh.v + (P1 - qh.v) * t, qh.f, qh.uv, qh.fuv))
        shells.append((rk, nv0))
        nv0 += len(rk.pos)
        cols.append(np.tile([0.50 + 0.50 * t, 0.50 + 0.50 * t, 0.50 + 0.50 * t, 1.0 - 0.42 * t], (len(rk.pos), 1)))
    hair_all = meshops.Renderable(np.vstack([r.pos for r, _ in shells]), np.vstack([r.nrm for r, _ in shells]),
                                  np.vstack([r.uv for r, _ in shells]), np.vstack([r.tan for r, _ in shells]),
                                  np.vstack([r.tri + o for r, o in shells]), np.concatenate([r.src for r, _ in shells]))
    VCOL["Hair"] = np.vstack(cols)
    rhr = meshops.renderable(meshops.Quads(Sh @ B.rest[hu], qh.f, qh.uv, qh.fuv))
    save_vmat(os.path.join(LIB, "mary_hair"), "mary_hair", tex=bake_maps(rh, rhr, size, lambda tx, P, N: hair_maps(tx, P, N, M)),
              alpha_cutoff=0.5, double=True, note="thin white hair shell, alpha tested, procedural")
    parts["Hair"] = hair_all
    # Mouth: no dentures tonight; a dark cavity behind the lips.
    mp, mt, muv = ellipsoid(M.mouth + [0, -0.004, -0.028], (0.024, 0.016, 0.026))
    parts["Mouth"] = rend(B.head_rigid(mp), mt, muv)
    save_vmat(os.path.join(LIB, "mary_flat"), "mary_mouth", color=(0.09, 0.035, 0.035, 1), rough=0.45,
              note="the mouth cavity, no dentures: dark, wet, not black")
    # The cannula: prongs at the nostrils, over both ears, joined under the chin, then down.
    from scipy.spatial import cKDTree
    hv = np.flatnonzero((B.w_head > 0.3) & np.isin(np.arange(nv), B.used))
    tree = cKDTree(H[hv])

    def onskin(p, lift=0.0032):
        d, k = tree.query(p)
        return H[hv[k]] + Nh[hv[k]] * lift

    e, n, c = M.eye_mid, M.nose, M.chin
    paths = []
    for s_ in (1, -1):
        pts = [n + [s_ * 0.006, -0.016, -0.010], n + [s_ * 0.018, -0.020, -0.018], e + [s_ * 0.045, -0.040, -0.010],
               e + [s_ * 0.066, -0.012, -0.050], e + [s_ * 0.074, 0.022, -0.082], e + [s_ * 0.070, -0.022, -0.110],
               e + [s_ * 0.052, -0.085, -0.085], c + [s_ * 0.014, -0.020, -0.040]]
        hp = B.head_rigid(np.array(pts))
        hp = np.array([hp[0]] + [onskin(p) for p in hp[1:]])
        paths.append(hp)
    join = B.head_rigid((c + [0, -0.032, -0.050])[None])[0]
    join = onskin(join, 0.004)
    chest = lambda x, z: G.sample(x, z) + 0.010  # noqa: E731
    z1 = join[2] + 0.10
    tail = [join, np.array([join[0] + 0.03, chest(join[0] + 0.03, z1), z1]),
            np.array([ORIGIN[0] + 0.16, Q(ORIGIN[0] + 0.16, z_edge + 0.06) + 0.006, z_edge + 0.06]),
            np.array([MATTRESS["x1"] - 0.02, Q(MATTRESS["x1"] - 0.02, z_edge + 0.16) + 0.006, z_edge + 0.16]),
            np.array([MATTRESS["x1"] + 0.035, BED_TOP - 0.05, z_edge + 0.22]),
            np.array([MATTRESS["x1"] + 0.06, BED_TOP - 0.50, z_edge + 0.35])]
    V, T, U = [], [], []
    for pth, rad in ((paths[0], 0.0021), (paths[1], 0.0021), (np.array(tail), 0.0028)):
        if pth is not tail:
            pth = np.vstack([pth, join[None]]) if pth.shape[0] < 20 else pth
        tv, tt, tu = tube(pth, rad)
        T.append(tt + sum(len(x) for x in V))
        V.append(tv)
        U.append(tu)
    parts["Cannula"] = rend(np.vstack(V), np.vstack(T), np.vstack(U))
    save_vmat(os.path.join(LIB, "mary_flat"), "mary_cannula", color=(0.62, 0.70, 0.66, 1), rough=0.22)
    # Pillow, quilt, sheet.
    pp, pt, pu = pillow_part(B)
    parts["Pillow"] = rend(pp, pt, pu)
    (qp, qt, qu), (sp_, st, su) = quilt_parts(B, G, z_edge)
    parts["Quilt"] = rend(qp, qt, qu)
    parts["Sheet"] = rend(sp_, st, su)
    save_vmat(os.path.join(LIB, "mary_chenille"), "mary_chenille", tex=chenille_tile(size), double=True,
              note="1950s chenille bedspread tile (0.60 m), procedural",
              sheen=((0.40, 0.39, 0.36), 0.45))   # tufted pile: bright at grazing angles
    save_vmat(os.path.join(LIB, "mary_flat"), "mary_cotton", color=(0.80, 0.79, 0.75, 1), rough=0.85, double=True,
              sheen=((0.16, 0.16, 0.15), 0.70))
    save_vmat(os.path.join(LIB, "mary_flat"), "mary_pillow", color=(0.84, 0.83, 0.79, 1), rough=0.8,
              sheen=((0.16, 0.16, 0.15), 0.70))
    info = {"eyes": {t: {"centre": (c - ORIGIN + ORIGIN).tolist(), "radius": r} for t, (c, r) in B.eyes.items()},
            "face": B.head_rigid(M.eye_mid[None] + [0, -0.03, 0.04])[0].tolist(),
            "hand_L": H[np.flatnonzero(B.w_hand > 0.5)][H[np.flatnonzero(B.w_hand > 0.5), 0] > ORIGIN[0]].mean(0).tolist(),
            "chest": [ORIGIN[0], float(chest(ORIGIN[0], z_edge - 0.02)), float(z_edge - 0.02)],
            "clav_z": float(clav_z), "breath_depth": BREATH_DEPTH,
            "z_edge": float(z_edge), "origin": ORIGIN.tolist(), "neck_flexion_deg": B.neck_deg,
            "triangles": {k: int(len(r.tri)) for k, r in parts.items()}}
    return parts, info


# ---- preview (a quick software render, for iteration without the engine) --------------------


def preview(path, parts, eye, target, w=640, h=480, fov=35):
    from PIL import Image
    eye, target = np.asarray(eye, float), np.asarray(target, float)
    fwd = target - eye
    fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, [0, 1, 0])
    right /= np.linalg.norm(right)
    upv = np.cross(right, fwd)
    f = 0.5 * h / math.tan(math.radians(fov) / 2)
    zb = np.full((h, w), np.inf)
    img = np.zeros((h, w, 3))
    L = np.array([0.4, 0.8, 0.45])
    L /= np.linalg.norm(L)
    for pos, tri, col in parts:
        p = pos - eye
        x, y, z = p @ right, p @ upv, p @ fwd
        sx, sy = w / 2 + f * x / np.maximum(z, 1e-3), h / 2 - f * y / np.maximum(z, 1e-3)
        n = np.cross(pos[tri[:, 1]] - pos[tri[:, 0]], pos[tri[:, 2]] - pos[tri[:, 0]])
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        shade = 0.25 + 0.75 * np.abs(n @ L)
        for k in range(len(tri)):
            a, b, c = tri[k]
            if min(z[a], z[b], z[c]) < 0.05:
                continue
            xs, ys = np.array([sx[a], sx[b], sx[c]]), np.array([sy[a], sy[b], sy[c]])
            x0, x1 = int(max(0, np.floor(xs.min()))), int(min(w - 1, np.ceil(xs.max())))
            y0, y1 = int(max(0, np.floor(ys.min()))), int(min(h - 1, np.ceil(ys.max())))
            if x0 > x1 or y0 > y1:
                continue
            X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            d = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
            if abs(d) < 1e-9:
                continue
            l0 = ((ys[1] - ys[2]) * (X - xs[2]) + (xs[2] - xs[1]) * (Y - ys[2])) / d
            l1 = ((ys[2] - ys[0]) * (X - xs[2]) + (xs[0] - xs[2]) * (Y - ys[2])) / d
            l2 = 1 - l0 - l1
            m = (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
            if not m.any():
                continue
            zz = l0 * z[a] + l1 * z[b] + l2 * z[c]
            sub = zb[y0:y1 + 1, x0:x1 + 1]
            m &= zz < sub
            sub[m] = zz[m]
            img[y0:y1 + 1, x0:x1 + 1][m] = np.asarray(col)[:3] * shade[k]
    Image.fromarray((np.clip(img, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(path)


FACE_POSES = {  # what mary_face.luau asks of the face, for the contact sheet
    "rest": {},
    "pain": {"browInnerUp": 0.8, "browDown_L": 0.35, "browDown_R": 0.35, "noseSneer": 0.5, "eyeSquint_L": 0.7,
             "eyeSquint_R": 0.5, "mouthStretch_L": 0.5, "mouthFrown_L": 0.4},
    "whos": {"jawOpen": 0.25, "mouthPucker": 0.7, "browInnerUp": 0.4},
    "that": {"jawOpen": 0.45, "browInnerUp": 0.5, "eyeWide": 0.4},
    "agonal gasp": {"jawOpen": 0.8, "browInnerUp": 0.3, "cheekPuff_R": 0.0},
    "breath out": {"cheekPuff_R": 0.9, "mouthPress": 0.2},
    "blink": {"eyeBlink_L": 1.0, "eyeBlink_R": 1.0},
    "dead": {"jawOpen": 0.55, "eyeBlink_L": 0.6, "eyeBlink_R": 0.7},
}


def face_sheet(path, parts, info):
    from PIL import Image, ImageDraw
    import tempfile
    eye, target = (0.98, BED_TOP + 0.62, 1.30), (0.705, BED_TOP + 0.2, 0.84)
    names = list(MORPH_OUT)
    sk = parts["Skin"]
    near = np.linalg.norm(sk.pos - np.asarray(info["eyes"]["L"]["centre"]) - ORIGIN * 0, axis=1) < 0.16 \
        if "eyes" in info and "L" in info["eyes"] else np.ones(len(sk.pos), bool)
    keep = near[sk.tri].all(1)
    tiles = []
    with tempfile.TemporaryDirectory() as td:
        for label, ws in FACE_POSES.items():
            P = sk.pos.copy()
            for n, w in ws.items():
                if n in MORPH_OUT:
                    P = P + w * MORPH_OUT[n][0]
            pl = [(P, sk.tri[keep], (0.8, 0.62, 0.52)), (parts["Mouth"].pos, parts["Mouth"].tri, (0.05, 0.02, 0.02)),
                  (parts["Cannula"].pos, parts["Cannula"].tri, (0.6, 0.8, 0.7))]
            f = os.path.join(td, label + ".png")
            preview(f, pl, eye=eye, target=target, w=320, h=240, fov=16)
            im = Image.open(f).convert("RGB")
            ImageDraw.Draw(im).text((6, 6), label, fill=(255, 255, 255))
            tiles.append(im)
    cols = 4
    sheet = Image.new("RGB", (320 * cols, 240 * ((len(tiles) + cols - 1) // cols)))
    for i, t in enumerate(tiles):
        sheet.paste(t, (320 * (i % cols), 240 * (i // cols)))
    sheet.save(path)
    print("face sheet", path, "shapes", names)


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--victus", default=os.path.join(ROOT, "..", "VICTUS"))
    ap.add_argument("--size", type=int, default=1024)
    ap.add_argument("--preview")
    ap.add_argument("--face-sheet", help="PNG contact sheet of her face under the blend-shape poses")
    a = ap.parse_args(argv)
    vic(os.path.abspath(a.victus))
    B = build_body()
    print(f"neck flexion {B.neck_deg:.1f} deg")
    parts, info = assemble(B, a.size)
    order = ["Skin", "Lids", "Gown", "Hair", "Mouth", "Cannula", "Pillow", "Quilt", "Sheet"]
    PART_MORPHS.clear()
    for k in BREATH_PARTS:
        dp = breath_field(parts[k].pos, info["clav_z"])
        PART_MORPHS[k] = {"Breath": (dp, np.zeros_like(dp))}
    print("breath: moved vertices", {k: int((PART_MORPHS[k]["Breath"][0][:, 1] > 1e-5).sum()) for k in BREATH_PARTS})
    meshes = [(k, parts[k].pos - ORIGIN, parts[k].nrm, parts[k].tan, parts[k].uv, parts[k].tri) for k in order]
    os.makedirs(MODELS, exist_ok=True)
    write_glb(os.path.join(MODELS, "mary.glb"), meshes)
    info["meshes"] = order
    with open(os.path.join(MODELS, "mary.json"), "w") as fh:
        json.dump(info, fh, indent=2)
    meta = os.path.join(MODELS, "mary.glb.meta")
    if not os.path.exists(meta):
        with open(meta, "w") as fh:
            json.dump({"victus_meta": 1, "uuid": str(uuid.uuid5(NS, "models/mary.glb")), "importer": "gltf",
                       "settings": {"scale": 1, "generate_tangents": False, "import_textures": False, "max_texture_size": 4096}}, fh, indent=2)
    print(json.dumps(info["triangles"]), "total", sum(info["triangles"].values()))
    if a.preview:
        root, ext = os.path.splitext(a.preview)
        cols = {"Skin": (0.8, 0.62, 0.52), "Lids": (0.8, 0.62, 0.52), "Gown": (0.6, 0.38, 0.38), "Hair": (0.85, 0.85, 0.82),
                "Mouth": (0.05, 0.02, 0.02), "Cannula": (0.6, 0.8, 0.7), "Pillow": (0.9, 0.9, 0.88), "Quilt": (0.5, 0.56, 0.64),
                "Sheet": (0.92, 0.92, 0.9)}
        pl = [(parts[k].pos, parts[k].tri, cols[k]) for k in order if k != "Lids"]
        preview(a.preview, pl, eye=(1.6, BED_TOP + 0.9, 2.2), target=(0.7, BED_TOP + 0.1, 1.4))
        preview(root + "_face" + ext, pl, eye=(0.98, BED_TOP + 0.62, 1.30), target=(0.705, BED_TOP + 0.2, 0.84), fov=20)
        preview(root + "_chest" + ext, pl, eye=(0.72, BED_TOP + 0.75, 1.25), target=(0.705, BED_TOP + 0.1, 1.05), fov=30)
        preview(root + "_door" + ext, pl, eye=(2.6, BED_TOP + 0.95, 2.9), target=(0.7, BED_TOP + 0.15, 1.2), fov=40)
    if a.face_sheet:
        face_sheet(a.face_sheet, parts, info)
    if False:
        tri = meshops.triangulate(B.f)
        head = B.H[B.used]
        print("bounds", B.H[B.used].min(0), B.H[B.used].max(0))
        root, ext = os.path.splitext(a.preview)
        preview(a.preview, [(B.H, tri, (0.8, 0.65, 0.55))], eye=(1.6, BED_TOP + 0.9, 2.2), target=(0.7, BED_TOP + 0.1, 1.4))
        preview(root + "_side" + ext, [(B.H, tri, (0.8, 0.65, 0.55))], eye=(1.75, BED_TOP + 0.2, 0.95), target=(0.7, BED_TOP + 0.15, 0.95), fov=22)
        preview(root + "_face" + ext, [(B.H, tri, (0.8, 0.65, 0.55))], eye=(0.95, BED_TOP + 0.75, 1.35), target=(0.705, BED_TOP + 0.22, 0.86), fov=18)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
