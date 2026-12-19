#!/usr/bin/env python3
"""The developer in the VOID room (design/SECRET_CONTENT_AND_VOID_ENDING.md section 7): an
anonymous, fictional Evil Banana developer at a desk. Not modelled on anyone real.

    python3 tools/make_developer.py [--victus ../VICTUS] [--preview out.png]

Built from the MakeHuman CC0 base mesh with the same VICTUS character tools as Mary
(tools/make_mary.py): a man of about 34, average build, 1.78 m, sitting in a desk chair. Five
static poses, one mesh each in game/assets/models/developer.glb, shown one at a time by
scripts/epilogue.luau's "dev" step (the VOID script in scripts/endings.luau):

    typing    hunched at the keyboard, both hands on the keys
    rubbing   elbows on the desk, the heels of both hands in his eyes (tired, not hurt)
    slumped   leaning right back in the chair, arms hanging, head back
    noticing  turned in the chair toward Paul (to his left), one hand still on the desk
    looking   leaning toward the eight Evil Banana figures at the left end of the desk

No head impacts or injury in any pose (section 7). Clothing is split out of the body by bone
region into its own meshes (PARTS), each lifted a little off the skin: a charcoal hoodie, dark jeans, dark trainers; short dark hair over the scalp. The skin is
an even, slightly sallow tone (he has not been outside). Origin: the floor under the middle of the
seat, facing +Z (the desk). The chair seat is at SEAT metres.
"""
import argparse, math, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_mary as M  # noqa: E402

ROOT = M.ROOT
OUT = os.path.join(ROOT, "game", "assets", "models", "developer.glb")
HEIGHT = 1.78
SEAT = 0.47          # top of the chair cushion
DESK = 0.74          # desk top (build_house.py void_room)
KEYS = (0.0, DESK + 0.025, 0.42)    # keyboard centre, relative to the origin
POSES = ("typing", "rubbing", "slumped", "noticing", "looking")

SKIN = np.array([0.58, 0.45, 0.37])
HOODIE = np.array([0.075, 0.08, 0.085])
JEANS = np.array([0.08, 0.10, 0.15])
SHOE = np.array([0.05, 0.05, 0.05])
HAIR = np.array([0.06, 0.045, 0.035])
EYE_WHITE = np.array([0.70, 0.68, 0.64])
IRIS = np.array([0.12, 0.08, 0.05])

# One mesh per pose per part, so each part gets its own colour as a MeshRenderer base_color
# (build_house.py void_room). glb mesh index = pose * len(PARTS) + part. Cloth stands off the
# skin by `lift` metres along the normal so the hoodie and jeans read as clothes, not paint.
PARTS = (  # name, colour, roughness, lift
    ("skin", SKIN, 0.62, 0.0),
    ("hoodie", HOODIE, 0.92, 0.014),
    ("jeans", JEANS, 0.88, 0.007),
    ("shoes", SHOE, 0.55, 0.006),
    ("hair", HAIR, 0.85, 0.009),
    ("eye", EYE_WHITE, 0.25, 0.0),
    ("iris", IRIS, 0.25, 0.0005),
)


def male_macro(mh, nv):
    off = np.zeros((nv, 3))
    for name in ("universal-male-young-averagemuscle-averageweight", "caucasian-male-young"):
        i, d = mh.load_target(f"targets/{name}.target")
        off[i] += d
    return off


def ik(S, E0, W0, S0, target, pole):
    """Two-bone IK: world rotations for the upper and lower arm so the wrist reaches `target`."""
    fit = M.fit
    L1, L2 = np.linalg.norm(E0 - S0), np.linalg.norm(W0 - E0)
    d_vec = target - S
    d = min(np.linalg.norm(d_vec), L1 + L2 - 1e-3)
    u = d_vec / np.linalg.norm(d_vec)
    a = (L1 * L1 - L2 * L2 + d * d) / (2 * d)
    h = math.sqrt(max(L1 * L1 - a * a, 0.0))
    p = pole - np.dot(pole, u) * u
    p /= np.linalg.norm(p)
    E = S + a * u + h * p
    W = S + d * u
    W_up = fit.rot_between(E0 - S0, E - S)
    W_lo = fit.rot_between(W_up @ (W0 - E0), W - E) @ W_up
    return W_up, W_lo


def spine_rots(lean_fwd, twist=0.0, neck_pitch=0.0, neck_yaw=0.0):
    """World-aligned local rotations of the spine chain and neck (degrees). +lean = forward."""
    fit = M.fit
    R = {}
    X, Y = np.array([1.0, 0, 0]), np.array([0, 1.0, 0])
    for b, k in (("spine05", 0.15), ("spine04", 0.25), ("spine03", 0.25), ("spine02", 0.2), ("spine01", 0.15)):
        R[b] = fit.axis_angle(Y, math.radians(twist * k)) @ fit.axis_angle(X, math.radians(lean_fwd * k))
    for b, k in (("neck01", 0.4), ("neck02", 0.35), ("head", 0.25)):
        R[b] = fit.axis_angle(Y, math.radians(neck_yaw * k)) @ fit.axis_angle(X, math.radians(neck_pitch * k))
    return R


def pose(v, rig, name, shift=None, arms=True):
    fit, mh = M.fit, M.mh
    hd = lambda b: rig.head_tail(v, b)[0]  # noqa: E731
    lean, twist, npitch, nyaw = {
        "typing": (14, 0, 10, 0), "rubbing": (24, 0, 22, 0), "slumped": (-22, 0, -18, 0),
        "noticing": (2, -18, -4, -45), "looking": (20, -22, 30, -20),
    }[name]
    R = spine_rots(lean, twist, npitch, nyaw)
    # Seated: thighs forward and level, shins down, feet flat, knees a little apart.
    for t, side in (("L", 1.0), ("R", -1.0)):
        hip, knee, ankle = hd(f"upperleg01.{t}"), hd(f"lowerleg01.{t}"), hd(f"foot.{t}")
        spread = 0.14 if name != "slumped" else 0.22
        W_th = fit.rot_between(knee - hip, np.array([side * spread, -0.06 if name != "slumped" else -0.18, 1.0]))
        R[f"upperleg01.{t}"] = W_th
        shin_to = np.array([side * 0.02, -1.0, 0.12 if name != "slumped" else 0.45])
        W_sh = fit.rot_between(W_th @ (ankle - knee), shin_to) @ W_th
        R[f"lowerleg01.{t}"] = W_th.T @ W_sh
        R[f"foot.{t}"] = W_sh.T @ fit.axis_angle(np.array([1.0, 0, 0]), math.radians(-8 if name == "slumped" else 0))
    if not arms:
        return R
    off = np.zeros(3) if shift is None else shift   # targets are in seated (final) coordinates
    T = mh.bone_transforms(v, rig, R)
    eye_c = 0.5 * (hd("oculi01.L") + hd("oculi01.R"))
    Rh, th, hh = T["head"]
    eye_w = th + Rh @ (eye_c - hh)
    head_fwd = Rh @ np.array([0, 0, 1.0])
    for t, side in (("L", 1.0), ("R", -1.0)):
        S = T[f"upperarm01.{t}"][1]
        S0, E0, W0 = hd(f"upperarm01.{t}"), hd(f"lowerarm01.{t}"), hd(f"wrist.{t}")
        Rp = T[f"shoulder01.{t}"][0]
        if name == "typing" or (name == "noticing" and t == "R"):
            tgt = np.array([side * 0.11, KEYS[1] + 0.04, KEYS[2] - 0.08])
            pole = np.array([side * 0.8, -0.6, -0.2])
            palm = np.array([0, -1.0, 0])
        elif name == "rubbing":
            tgt = eye_w + head_fwd * 0.045 + np.array([side * 0.035, -0.06, 0])
            pole = np.array([side * 0.4, -1.0, 0.3])
            palm = -head_fwd
        elif name == "slumped":
            tgt = S + np.array([side * 0.10, -0.52, 0.06])
            pole = np.array([side * 0.5, 0, -1.0])
            palm = np.array([-side * 1.0, 0, 0])
        elif name == "noticing":   # left hand on his thigh, turned toward Paul
            tgt = np.array([side * 0.12, SEAT + 0.17, 0.30])
            pole = np.array([side * 1.0, -0.3, -0.3])
            palm = np.array([0, -1.0, 0])
        else:   # looking: left hand reaching toward the figures, right on the desk edge
            tgt = np.array([0.36, DESK + 0.06, 0.44]) if t == "L" else np.array([-0.05, DESK + 0.04, 0.30])
            pole = np.array([side * 0.8, -0.6, -0.2])
            palm = np.array([0, -1.0, 0])
        if name not in ("rubbing", "slumped"):
            tgt = tgt - off
        W_up, W_lo = ik(S, E0, W0, S0, tgt, pole)
        # Pronation: turn the forearm about itself until the palm faces `palm`.
        d0 = M.dorsal(v, rig, t, side)
        fa = W_lo @ (W0 - E0)
        fa /= np.linalg.norm(fa)
        best, best_a = -9, 0.0
        for ang in np.linspace(-math.pi, math.pi, 361):
            dd = fit.axis_angle(fa, ang) @ W_lo @ d0
            sc = -np.dot(dd, palm / np.linalg.norm(palm))
            if sc > best:
                best, best_a = sc, ang
        half = fit.axis_angle(fa, 0.5 * best_a)
        W1 = half @ W_lo
        R[f"upperarm01.{t}"] = Rp.T @ W_up
        R[f"lowerarm01.{t}"] = W_up.T @ W1
        R[f"lowerarm02.{t}"] = W1.T @ half @ W1
        for f in range(2, 6):
            base, tip = hd(f"finger{f}-1.{t}"), hd(f"finger{f}-3.{t}")
            ax = np.cross(tip - base, d0)
            ax /= np.linalg.norm(ax)
            curl = 18 if name in ("typing", "looking") else 26
            for seg, deg in ((1, curl * 0.7), (2, curl), (3, curl * 0.6)):
                Rf = fit.axis_angle(ax, math.radians(deg))
                if np.dot(Rf @ (tip - base), d0) > np.dot(tip - base, d0):
                    Rf = Rf.T
                R[f"finger{f}-{seg}.{t}"] = Rf
    return R


def regions(rig, nv, v):
    bw = lambda p: M.bone_weight(rig, nv, p)  # noqa: E731
    w_leg = bw(("upperleg", "lowerleg", "pelvis"))
    w_foot = bw(("foot", "toe"))
    w_hand = bw(("wrist", "finger", "metacarpal"))
    w_head = bw(("head", "neck03", "jaw", "eye", "special", "tongue", "levator", "orbicularis", "oris",
                 "temporalis", "risorius", "oculi"))
    col = np.tile(HOODIE, (nv, 1))
    col = np.where((w_leg > 0.5)[:, None], JEANS, col)
    col = np.where((w_foot > 0.5)[:, None], SHOE, col)
    # Sleeves to just above the wrist; skin on hands, head and the front of the neck.
    col = np.where((w_hand > 0.35)[:, None], SKIN, col)
    col = np.where((w_head > 0.5)[:, None], SKIN, col)
    # Hair: the scalp above the brow line and behind the ears, cut short.
    eye = 0.5 * (rig.head_tail(v, "oculi01.L")[0] + rig.head_tail(v, "oculi01.R")[0])
    rel = v - eye
    hair = (w_head > 0.5) & ((rel[:, 1] > 0.042) | ((rel[:, 2] < -0.035) & (rel[:, 1] > -0.045)))
    col = np.where(hair[:, None], HAIR, col)
    return col


def eyes(obj, vface, rig):
    out = []
    for g in ("helper-l-eye", "helper-r-eye"):
        out.extend(obj.group_faces(g))
    return out


MATS = os.path.join(ROOT, "game", "assets", "materials", "developer")


def write_materials():
    """One .vmat per part (a model mesh draws with its material; the MeshRenderer base_color tints
    primitives only). build_house.py reads the uuids from the .meta files."""
    import json, uuid
    os.makedirs(MATS, exist_ok=True)
    ns = uuid.UUID("6d617279-0000-4000-8000-000000000dee")
    for name, col, rough, _lift in PARTS:
        mat = {"victus_material": 1, "base_color": [float(c) for c in col] + [1.0], "base_color_texture": None,
               "metallic": 0, "roughness": rough, "metallic_roughness_texture": None, "normal_texture": None,
               "normal_scale": 1, "emissive": [0, 0, 0], "emissive_strength": 1, "emissive_texture": None,
               "alpha_cutoff": 0, "uv_scale": [1, 1], "uv_offset": [0, 0], "filter": "linear", "unlit": False,
               "double_sided": False, "shader": None, "shader_params": [], "vertex_alpha": "opacity",
               "coverage_response": 1, "blend": "opaque"}
        if name in ("hoodie", "jeans"):
            mat["sheen_color"], mat["sheen_roughness"] = [float(c) * 2.5 for c in col], 0.6
        if name == "skin":
            mat["subsurface_color"], mat["subsurface_thickness"] = [0.8, 0.35, 0.25], 0.3
        p = os.path.join(MATS, name + ".vmat")
        with open(p, "w") as fh:
            json.dump(mat, fh, indent=2)
        with open(p + ".meta", "w") as fh:
            json.dump({"victus_meta": 1, "uuid": str(uuid.uuid5(ns, name)), "importer": "", "settings": {}}, fh, indent=2)


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--victus", default=os.path.join(ROOT, "..", "VICTUS"))
    ap.add_argument("--preview", default=None)
    a = ap.parse_args(argv)
    M.vic(a.victus)
    mh, meshops = M.mh, M.meshops
    obj = mh.load_obj("base.obj")
    nv = len(obj.v)
    rig = mh.load_rig()
    v0 = obj.v + male_macro(mh, nv)
    body_faces = obj.group_faces("body")
    eye_faces = eyes(obj, v0, rig)
    used = np.unique([c[0] for i in body_faces for c in obj.faces[i]])
    scale = HEIGHT / (v0[used, 1].max() - v0[used, 1].min())
    v = v0 * scale                      # metres, standing
    v[:, 1] -= v[used, 1].min()
    col = regions(rig, nv, v)
    for i in eye_faces:                 # eyeballs: white, with an iris toward +Z
        for c in obj.faces[i]:
            col[c[0]] = EYE_WHITE
    for g in ("helper-l-eye", "helper-r-eye"):
        vi = np.array(obj.group_verts(g))
        c = v[vi].mean(0)
        r = np.linalg.norm(v[vi] - c, axis=1).mean()
        front = (v[vi, 2] - c[2]) > 0.72 * r
        col[vi[front]] = IRIS

    label = np.zeros(nv, int)
    for pi, pp in enumerate(PARTS):
        label[np.all(np.isclose(col, pp[1]), axis=1)] = pi
    faces = body_faces + eye_faces
    f = np.array([[c[0] for c in obj.faces[i]] for i in faces])
    fuv = np.array([[c[1] for c in obj.faces[i]] for i in faces])
    meshes, prev = [], []
    for k, name in enumerate(POSES):
        # Seat him: the lowest point of the buttocks on the cushion (sinking 1.5 cm), hips over
        # the seat centre. The legs and spine decide that; the arms then reach in seated space.
        hips = np.flatnonzero(M.bone_weight(rig, nv, ("pelvis", "spine05", "upperleg01")) > 0.4)
        vl = mh.skin(v, rig, pose(v, rig, name, arms=False))
        shift = np.array([0.0, SEAT - 0.015 - vl[hips, 1].min(), -0.5 * (vl[hips, 2].min() + vl[hips, 2].max()) + 0.02])
        rots = pose(v, rig, name, shift)
        vp = mh.skin(v, rig, rots) + shift
        q = meshops.Quads(vp, f, obj.vt, fuv)
        r = meshops.renderable(q)
        lab = label[r.src]                               # part of each renderable vertex
        lift = np.array([pp[3] for pp in PARTS])[lab]
        pos = r.pos + r.nrm * lift[:, None]
        # A triangle across a hem goes to the part lifted furthest, so the step reads as the
        # cloth's edge (a cuff, a collar), not a ragged fringe of skin.
        lifts = np.array([pp[3] for pp in PARTS])
        tl = lab[r.tri]
        tlab = tl[np.arange(len(tl)), lifts[tl].argmax(1)]
        for pi, (pname, _c, _r, _l) in enumerate(PARTS):
            tri = r.tri[tlab == pi]
            nm = f"Developer {name} {pname}"
            if len(tri) == 0:                            # keep the index layout: a degenerate stub
                meshes.append((nm, pos[:3], r.nrm[:3], r.tan[:3], r.uv[:3], np.array([[0, 1, 2]], np.uint32)))
                continue
            used_v, inv_v = np.unique(tri.reshape(-1), return_inverse=True)
            meshes.append((nm, pos[used_v], r.nrm[used_v], r.tan[used_v], r.uv[used_v],
                           inv_v.reshape(-1, 3).astype(r.tri.dtype)))
        c = col[r.src][r.tri[:, 0]]
        keys, inv = np.unique(np.round(c, 3), axis=0, return_inverse=True)
        for j, kc in enumerate(keys):
            prev.append((r.pos + np.array([(k - 2) * 0.9, 0, 0]), r.tri[inv.reshape(-1) == j], kc * 2.2))
        desk = np.array([[-0.7, DESK, 0.30], [0.7, DESK, 0.30], [0.7, DESK, 1.0], [-0.7, DESK, 1.0]]) + np.array([(k - 2) * 0.9, 0, 0])
        prev.append((desk, np.array([[0, 2, 1], [0, 3, 2]]), np.array([0.35, 0.25, 0.15])))
        print(name, "height", round(float(vp[:, 1].max()), 3), "verts", len(r.pos))
    M.write_glb(OUT, meshes)
    write_materials()
    print("wrote", OUT)
    if a.preview:
        M.preview(a.preview, prev, eye=(0.0, 1.3, 4.2), target=(0.0, 0.8, 0.0), w=1100, h=420, fov=45)
        print("preview", a.preview)


if __name__ == "__main__":
    main(sys.argv[1:])
