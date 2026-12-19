"""Generate game/scenes/house.vscene: 1418 Ondrej Street, built to real dimensions.

Run:  python tools/build_house.py
Then: victus import game && victus check game

Why generated instead of hand-placed: every wall, floor, tread and piece of furniture is a box
whose collider is the same box as its mesh (Collider size [1,1,1] scaled by the Transform, a unit
cube mesh with the same scale), so collision matches what you see exactly (design/PHYSICAL_REALISM.md
rule 3.1). Dimensions come from that document. Units are metres; x is east, y is up, z is north
(towards the back of the house). The front door faces south onto Ondrej Street.

This is the greybox: correct sizes, correct collision, correct light values, placeholder materials.
Art replaces the meshes later without moving the colliders.
"""
import json
import struct
import math, random
import os
import re
import uuid

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "game", "scenes", "house.vscene")

# ---------------------------------------------------------------- real dimensions (PHYSICAL_REALISM.md)
RISER = 0.197            # 7 3/4 in
TREAD = 0.254            # 10 in
N_RISERS = 14
STOREY = RISER * N_RISERS            # 2.758 m floor to floor
CEIL = 2.54                          # 8 ft 4 in clear ceiling
JOIST = STOREY - CEIL                # 0.218 m floor structure (2x10 joists + boards)
UP = STOREY                          # upstairs floor level
PAUL_LAYER = 1   # his capsule: the feet's ground probes (FootPlacement mask) do not see it
CELLAR_RISER = 0.216
N_CELLAR = 10
CELLAR = -CELLAR_RISER * N_CELLAR    # -2.16 m
EXT = 0.15                           # exterior wall
INT = 0.11                           # interior partition
DOOR_W, DOOR_H = 0.83, 2.05          # 32 x 80 in leaf in its frame opening
FRONT_W = 0.93                       # 36 in exterior door
W, D = 7.3, 10.0                     # house footprint (24 x 33 ft)

MAT = {
    "planks": "d2db09c1-abda-4fb5-9ab7-65355bad2577",
    "rock": "41d1b30b-56c2-4579-aa04-8db688955042",
    "paving": "126386bf-b6d7-49b8-a925-f68faa031016",
    "metal": "9dd94911-8f3c-4fb8-87e3-c255a5b46baf",
    "grass": "0ff34adc-f86d-4dbb-b002-8fca7737a368",
    "bark": "a3e1f0c2-6b7d-4e58-9c14-2f8b5d7e0a33",
}
PLASTER = [0.62, 0.58, 0.50, 1]        # 1960s cream wallpaper gone yellow
PINK_TILE = [0.78, 0.55, 0.56, 1]
LINO = [0.42, 0.40, 0.33, 1]
ICE = [0.70, 0.74, 0.78, 1]

entities = []


# Stable ids: the same entity gets the same uuid on every build (save games and diffs rely on
# it). Derived from the entity name and how many earlier entities share that name.
_NS = uuid.UUID("6d617279-0000-4000-8000-141800000000")  # "mary", 1418 Ondrej Street
_seen = {}


def uid(name=""):
    n = _seen.get(name, 0)
    _seen[name] = n + 1
    return str(uuid.uuid5(_NS, f"{name}#{n}"))


def quat_y(deg):
    r = math.radians(deg) / 2
    return [0, math.sin(r), 0, math.cos(r)]


def ent(name, comps, pos=(0, 0, 0), rot=(0, 0, 0, 1), scale=(1, 1, 1), parent=None, tags=None):
    e = {"uuid": uid(name), "name": name, "components": dict(comps)}
    e["components"]["Transform"] = {"position": list(pos), "rotation": list(rot), "scale": list(scale)}
    if parent:
        e["parent"] = parent
    if tags:
        e["components"]["Tags"] = {"tags": " ".join(tags)}
    entities.append(e)
    return e["uuid"]


def collider(trigger=False, friction=0.6):
    return {"shape": "box", "size": [1, 1, 1], "radius": 0.5, "height": 1, "offset": [0, 0, 0],
            "friction": friction, "restitution": 0, "is_trigger": trigger, "layer": 0,
            "mask": 65535, "mesh_asset": None, "mesh_index": 0}


def asset_uuid(rel):
    with open(os.path.join(ROOT, "game", "assets", rel + ".meta")) as f:
        return json.load(f)["uuid"]


def renderer(color=PLASTER, mat=None, rough=0.85, metal=0.0, shadows=True, lightmapped=True):
    return {"primitive": "cube", "material": MAT.get(mat), "base_color": color, "metallic": metal,
            "roughness": rough, "cast_shadows": shadows, "visible": True, "lightmapped": lightmapped}


def box(name, x0, y0, z0, x1, y1, z1, color=PLASTER, mat=None, solid=True, rough=0.85, tags=None):
    """An axis-aligned box from corner to corner. Mesh and collider are the same box."""
    sx, sy, sz = abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)
    if min(sx, sy, sz) <= 1e-4:
        return None
    comps = {"MeshRenderer": renderer(color, mat, rough)}
    if solid:
        comps["Collider"] = collider()
        comps["RigidBody"] = {"type": "static", "mass": 0, "linear_damping": 0, "angular_damping": 0,
                              "gravity_scale": 1, "continuous": False, "lock_rotation": False,
                              "start_awake": False, "linear_velocity": [0, 0, 0], "angular_velocity": [0, 0, 0]}
    return ent(name, comps, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), scale=(sx, sy, sz), tags=tags)


WALLS = []  # every wall run, for the trim pass (baseboards, casings, picture rail)


def wall_x(name, z, x0, x1, y0, h, t, openings=(), color=PLASTER):
    """A wall along x at depth z (thickness t). openings: list of (x_start, width, sill, top)."""
    WALLS.append(("x", name, z, x0, x1, y0, h, t, tuple(openings)))
    xs = x0
    for (ox, ow, sill, top) in sorted(openings):
        box(f"{name} seg", xs, y0, z - t / 2, ox, y0 + h, z + t / 2, color)
        box(f"{name} below", ox, y0, z - t / 2, ox + ow, y0 + sill, z + t / 2, color)
        box(f"{name} above", ox, y0 + top, z - t / 2, ox + ow, y0 + h, z + t / 2, color)
        xs = ox + ow
    box(f"{name} seg", xs, y0, z - t / 2, x1, y0 + h, z + t / 2, color)


def wall_z(name, x, z0, z1, y0, h, t, openings=(), color=PLASTER):
    WALLS.append(("z", name, x, z0, z1, y0, h, t, tuple(openings)))
    zs = z0
    for (oz, ow, sill, top) in sorted(openings):
        box(f"{name} seg", x - t / 2, y0, zs, x + t / 2, y0 + h, oz, color)
        box(f"{name} below", x - t / 2, y0, oz, x + t / 2, y0 + sill, oz + ow, color)
        box(f"{name} above", x - t / 2, y0 + top, oz, x + t / 2, y0 + h, oz + ow, color)
        zs = oz + ow
    box(f"{name} seg", x - t / 2, y0, zs, x + t / 2, y0 + h, z1, color)


def door(name, hinge, along, y0, width=DOOR_W, open_deg=0.0, swing=1):
    """A real door: 20 kg slab on a hinge joint (PHYSICAL_REALISM.md section 4).
    hinge = (x, z) of the hinge edge; along = 'x' or 'z' for the wall direction."""
    # Hinged to the world (connected = the nil UUID): a joint connected to an entity with no body is never
    # created by the engine, which is how every door stood rigid until D-29.
    leaf_t = 0.044  # 1 3/4 in solid door
    # The hinge axis stands 3 cm inside the opening: a 44 mm leaf turning about its own edge
    # sweeps 22 mm, so it clears the jamb instead of jamming against it.
    gap = 0.03
    leaf_w = width - 2 * gap
    if along == "x":
        pos = (hinge[0] + swing * (gap + leaf_w / 2), y0 + DOOR_H / 2 + 0.005, hinge[1])
        scale = (leaf_w, DOOR_H - 0.02, leaf_t)
        anchor = [-swing * 0.5, 0, 0]
    else:
        pos = (hinge[0], y0 + DOOR_H / 2 + 0.005, hinge[1] + swing * (gap + leaf_w / 2))
        scale = (leaf_t, DOOR_H - 0.02, leaf_w)
        anchor = [0, 0, -swing * 0.5]
    comps = {
        "MeshRenderer": renderer([0.36, 0.25, 0.16, 1], "planks", 0.6),
        "Collider": collider(friction=0.4),
        "RigidBody": {"type": "dynamic", "mass": 20, "linear_damping": 0.6, "angular_damping": 2.5,
                      "gravity_scale": 1, "continuous": True, "lock_rotation": False, "start_awake": False,
                      "linear_velocity": [0, 0, 0], "angular_velocity": [0, 0, 0]},
        "Joint": {"type": "hinge", "connected": "00000000-0000-0000-0000-000000000000", "anchor": anchor, "axis": [0, 1, 0],
                  "connected_anchor": [0, 0, 0], "limits": True, "min_limit": -100, "max_limit": 100,
                  "motor": False, "motor_speed": 0, "motor_force": 40, "break_force": 0,
                  "collide_connected": False},
        "Script": {"script": "scripts/door.luau", "enabled": True, "properties": {"open_deg": open_deg}},
    }
    leaf = ent(name, comps, pos, scale=scale, tags=["door", "interactable"])
    door_leaf_detail(name, leaf, along, swing, leaf_w, DOOR_H - 0.02, leaf_t)
    return leaf


def door_leaf_detail(name, leaf, along, swing, w, h, t):
    """research/17 section 3: a stock 1920s fir door is five-cross-panel (five horizontal
    panels in a stile-and-rail frame), hung on two ball-tipped butts, with a mortise lock: a
    knob on a tall escutcheon with a keyhole. The slab stays the collider; these are children of
    the leaf (they swing with it), with no collider, shadow or lightmap. Offsets are in metres
    and divided by the leaf's scale because the child inherits it."""
    STILE, TOP, BOTTOM, MID, LOCK = 0.115, 0.115, 0.24, 0.075, 0.20
    PROUD = 0.007                     # the frame stands proud of the recessed panels
    FRAME = [0.33, 0.22, 0.13, 1]
    BRASS = [0.52, 0.40, 0.21, 1]
    IRON = [0.16, 0.14, 0.12, 1]
    sw = (w, h, t) if along == "x" else (t, h, w)

    def child(label, prim, u, y, n, su, sy, sn, color, mat=None, rough=0.55, metal=0.0):
        # u along the leaf (latch side +), y up from the leaf centre, n out of the face.
        lp = (u, y, n) if along == "x" else (n, y, u)
        ls = (su, sy, sn) if along == "x" else (sn, sy, su)
        mr = {"primitive": prim, "material": MAT.get(mat), "base_color": color, "metallic": metal,
              "roughness": rough, "cast_shadows": False, "visible": True, "lightmapped": False}
        ent(f"{name} {label}", {"MeshRenderer": mr},
            tuple(lp[i] / sw[i] for i in range(3)), scale=tuple(ls[i] / sw[i] for i in range(3)), parent=leaf)

    s_latch = swing        # +u toward the latch edge, in world-axis terms
    panel_h = (h - TOP - BOTTOM - 4 * MID) / 5
    rails = [(-h / 2 + BOTTOM / 2, BOTTOM)]
    y = -h / 2 + BOTTOM
    for i in range(5):
        y += panel_h
        if i < 4:
            rails.append((y + MID / 2, MID))
            y += MID
    rails.append((h / 2 - TOP / 2, TOP))
    for face in (1, -1):
        n = face * (t / 2 + PROUD / 2)
        tag = "Front" if face > 0 else "Back"
        for side in (-1, 1):
            child(f"{tag} Stile", "cube", side * (w / 2 - STILE / 2), 0, n, STILE, h, PROUD, FRAME, "planks")
        for (yc, rh) in rails:
            child(f"{tag} Rail", "cube", 0, yc, n, w - 2 * STILE, rh, PROUD, FRAME, "planks")
        # The sticking: a small bead where each panel meets the frame (a shadow line).
        for i in range(5):
            yb = -h / 2 + BOTTOM + i * (panel_h + MID)
            child(f"{tag} Panel Bead", "cube", 0, yb + panel_h - 0.004, face * (t / 2 + 0.002),
                  w - 2 * STILE, 0.006, 0.004, [0.24, 0.16, 0.10, 1], None, 0.6)
        # Mortise lock: escutcheon, knob on its shank, and a keyhole below it.
        ku = s_latch * (w / 2 - 0.065)
        ky = 0.91 - (h / 2 + 0.005)
        child(f"{tag} Escutcheon", "cube", ku, ky - 0.035, face * (t / 2 + PROUD + 0.002), 0.048, 0.19, 0.004,
              BRASS, None, 0.45, 1.0)
        child(f"{tag} Keyhole", "cube", ku, ky - 0.085, face * (t / 2 + PROUD + 0.0045), 0.008, 0.02, 0.002,
              [0.02, 0.02, 0.02, 1], None, 0.9)
        child(f"{tag} Knob Shank", "cube", ku, ky, face * (t / 2 + PROUD + 0.025), 0.016, 0.016, 0.045,
              BRASS, None, 0.4, 1.0)
        child(f"{tag} Knob", "sphere", ku, ky, face * (t / 2 + PROUD + 0.055), 0.056, 0.056, 0.046,
              BRASS, None, 0.32, 1.0)
        # Hand grime (research/16 R16-10): a century of hands on the lock rail round the knob, a
        # multiply decal parented to the leaf so it swings with it (scale undoes the leaf's).
        nrm = (0, 0, face) if along == "x" else (face, 0, 0)
        yaw = math.degrees(math.atan2(nrm[0], nrm[2]))
        lp = (ku, ky - 0.02, face * (t / 2 + PROUD)) if along == "x" else (face * (t / 2 + PROUD), ky - 0.02, ku)
        inv = [1 / sw[i] for i in range(3)]
        if abs(nrm[0]) > 0.5:
            inv = [inv[2], inv[1], inv[0]]
        rng = random.Random(f"{name}{tag}")
        ent(f"{name} {tag} Hand Grime", {"Decal": {
            "texture": asset_uuid("library/mary/grime/hand_grime.png"), "size": [0.26, 0.44, 0.05],
            "color": [1, 1, 1, rng.uniform(0.55, 0.85)], "blend": "multiply", "uv_min": [0, 0], "uv_max": [1, 1],
            "angle_fade": 0.4, "depth_fade": 0.2, "sort_order": 1, "visible": True}},
            tuple(lp[i] / sw[i] for i in range(3)), rot=quat_y(yaw), scale=tuple(inv), parent=leaf, tags=["grime"])
    # Two butts on the hinge edge, with their knuckles proud of the face the door swings to.
    for yh in (h / 2 - 0.18, -h / 2 + 0.28):
        child("Hinge Knuckle", "cylinder", -s_latch * (w / 2 + 0.006), yh, 0, 0.012, 0.09, 0.012, IRON, None, 0.5, 1.0)
        for tip in (1, -1):
            child("Hinge Tip", "sphere", -s_latch * (w / 2 + 0.006), yh + tip * 0.048, 0, 0.012, 0.01, 0.012,
                  IRON, None, 0.5, 1.0)


def fixture(name, x, y, z, kind, drop, kelvin, on):
    """What you see of a ceiling light (research/16 R16-3: every visible light has a visible
    source). A painted canopy on the ceiling `drop` metres above the bulb centre, a cord or stem,
    and the bulb itself: a bare pear-shaped A19 ("bare") or a frosted glass dish ("dome").
    The glass is "<name> Glass"; lamp.luau makes it glow with the filament. Nothing here casts a
    shadow or takes the lightmap, so the light inside it and the bake are unchanged."""
    def part(nm, prim, pos, scl, col, rough, metal=0.0):
        r = renderer(col, None, rough, metal, shadows=False, lightmapped=False)
        r["primitive"] = prim
        ent(nm, {"MeshRenderer": r}, pos, scale=scl)
        return entities[-1]
    top = y + drop
    part(name + " Canopy", "cylinder", (x, top - 0.012, z), (0.13, 0.024, 0.13), [0.80, 0.78, 0.72, 1], 0.45)
    stem = drop - (0.035 if kind == "bare" else 0.06)
    if stem > 0.03:
        part(name + " Cord", "cylinder", (x, top - 0.024 - stem / 2, z), (0.012, stem, 0.012), [0.10, 0.09, 0.08, 1], 0.6)
    if kind == "bare":
        part(name + " Holder", "cylinder", (x, y + 0.045, z), (0.034, 0.03, 0.034), [0.78, 0.74, 0.62, 1], 0.3)
        g = part(name + " Glass", "sphere", (x, y, z), (0.06, 0.075, 0.06), [0.92, 0.90, 0.86, 1], 0.15)
    else:
        part(name + " Holder", "cylinder", (x, y + 0.03, z), (0.07, 0.035, 0.07), [0.55, 0.47, 0.32, 1], 0.35, 0.8)
        g = part(name + " Glass", "sphere", (x, y - 0.01, z), (0.30, 0.12, 0.30), [0.93, 0.92, 0.88, 1], 0.3)
    # Lit at the start: glow in the saved scene too (scripts are stripped in tools/shoot.py stills).
    if on:
        r, gg, b = kelvin_rgb(kelvin)
        m = max(r, gg, b)
        g["components"]["MaterialOverrides"] = {"uv_offset": [0, 0], "uv_scroll": [0, 0],
                                                "override_emissive": True,
                                                "emissive": [r / m, gg / m, b / m, 1],
                                                "emissive_strength": 3.0 if kind == "bare" else 2.5}


SHADE_GLOW = 1.2   # emissive strength of a lit lampshade; scripts/lamp.luau SHADE_GLOW matches


def bulb(name, x, y, z, lumens=800, kelvin=2700, on=True, shadows=True, shade=False, switch=None,
         fixture_kind=None, drop=0.25):
    """A 60 W incandescent bulb: about 800 lm at about 2700 K (PHYSICAL_REALISM.md section 6).
    VICTUS point-light intensity is in engine units; LUMEN_TO_INTENSITY is calibrated so that
    800 lm gives about 150 lux at 1 m (800 / 4 pi sr = 64 cd plus inter-reflection in a small room
    is handled by the bake). Recalibrate once against the light meter in tools/ (planned)."""
    LUMEN_TO_INTENSITY = 0.015
    r, g, b = kelvin_rgb(kelvin)
    if shade:
        # A drum shade hides the bulb from the side. Its light leaves through the open bottom
        # (a pool on the nightstand and floor) and the open top (thrown on the ceiling, which
        # lights the room by bounce). VICTUS has no real-time bounce, so the top is modelled as
        # a softer point light at the ceiling-facing rim, high enough that a face on the pillow
        # beside the lamp is lit from above rather than glared at from 70 cm. Both halves are
        # lamps on the same circuit; their lumens add up to the bulb's.
        def half(nm, kind, py, lm, rot, cone):
            return ent(nm, {"Light": {"type": kind, "color": [r, g, b, 1],
                                      "intensity": lm * LUMEN_TO_INTENSITY if on else 0,
                                      "range": 9, "shadows": shadows, "radius": 0.06,
                                      "inner_angle_degrees": cone[0], "outer_angle_degrees": cone[1]},
                            "Script": {"script": "scripts/lamp.luau", "enabled": True,
                                       "properties": {"lumens": lm, "on": on, "switch": name + " Shade"}}},
                       (x, py, z), rot=rot, tags=["lamp"])
        lamp = half(name, "point", y + 0.45, lumens * 0.6, (0, 0, 0, 1), (20, 30))
        half(name + " Downlight", "spot", y, lumens * 0.4, (-0.70710678, 0, 0, 0.70710678), (50, 75))
        sr = renderer([0.85, 0.72, 0.52, 1], None, 0.95, shadows=False, lightmapped=False)
        sr["primitive"] = "cylinder"
        # Interact on the shade: the switch under it (lamp.luau).
        ent(name + " Shade", {"MeshRenderer": sr}, (x, y + 0.04, z), scale=(0.30, 0.22, 0.30),
            tags=["lampshade", "interactable", "light_switch"])
        shade = entities[-1]
        # A lit linen shade is the brightest surface in a lamp-lit room: the bulb shines through
        # the cloth (about 10-20 % transmission), so it reads several stops above the wall it
        # lights. lamp.luau drives it with the filament (SHADE_GLOW); lit in the saved scene too.
        if on:
            m = max(r, g, b)
            shade["components"]["MaterialOverrides"] = {"uv_offset": [0, 0], "uv_scroll": [0, 0],
                                                         "override_emissive": True,
                                                         "emissive": [r / m * 0.85, g / m * 0.72, b / m * 0.52, 1],
                                                         "emissive_strength": SHADE_GLOW}
        br = renderer([0.42, 0.36, 0.30, 1], None, 0.4, shadows=True, lightmapped=False)
        br["primitive"] = "cylinder"   # a turned-wood base from the table top up into the shade
        ent(name + " Base", {"MeshRenderer": br}, (x, y - 0.17, z), scale=(0.10, 0.20, 0.10))
        return lamp
    # switch: a wall plate or pull chain (x0, y0, z0, x1, y1, z1) named "<name> Switch", or
    # None (Paul cannot reach it).
    props = {"lumens": lumens, "on": on}
    if fixture_kind:
        fixture(name, x, y, z, fixture_kind, drop, kelvin, on)
        props["glow"] = 3.0 if fixture_kind == "bare" else 2.5
    tags = ["lamp"]
    if switch:
        props["switch"] = name + " Switch"
        box(name + " Switch", *switch, [0.86, 0.83, 0.74, 1], solid=False, rough=0.35,
            tags=["interactable", "light_switch"])
    return ent(name, {"Light": {"type": "point", "color": [r, g, b, 1], "intensity": lumens * LUMEN_TO_INTENSITY if on else 0,
                                "range": 9, "shadows": shadows, "radius": 0.03,
                                "inner_angle_degrees": 20, "outer_angle_degrees": 30},
                      "Script": {"script": "scripts/lamp.luau", "enabled": True, "properties": props}},
               (x, y, z), tags=tags)


def kelvin_rgb(k):
    """Approximate blackbody colour (Tanner Helland's fit), linearised."""
    t = k / 100
    r = 255 if t <= 66 else 329.7 * (t - 60) ** -0.1332
    g = 99.47 * math.log(t) - 161.12 if t <= 66 else 288.1 * (t - 60) ** -0.0755
    b = 255 if t >= 66 else (0 if t <= 19 else 138.5 * math.log(t - 10) - 305.04)
    c = [max(0, min(255, v)) / 255 for v in (r, g, b)]
    return [round(v ** 2.2, 4) for v in c]


def marker(name, x, y, z, tags, script=None, props=None, rot_y=0):
    comps = {}
    if script:
        comps["Script"] = {"script": script, "enabled": True, "properties": props or {}}
    return ent(name, comps, (x, y, z), rot=quat_y(rot_y), tags=tags)


def mirror(name, cx, cy, cz, facing, w, h, reflectance=0.9, tint=(0.95, 0.95, 0.93), haze=0.0,
           fallback=(0.02, 0.02, 0.022), tags=None):
    """A reflecting surface (VICTUS Mirror component, ADR-0282): a w x h rectangle centred at
    (cx, cy, cz) whose reflecting side faces `facing` ("+x", "-x", "+z", "-z"). Place it about
    5 mm in front of the glass or backing box so the backing never pokes through.
    Only the nearest mirror in view gets the true planar reflection each frame; the others show
    `fallback` (near black: a dark window, an unlit mirror), which is what a real dark pane does.
    The Sweetheart is drawn only in reflections (render layer reflection_only), so a mirror is the
    one place Paul can see it."""
    yaw = {"+z": 0, "-z": 180, "+x": 90, "-x": -90}[facing]
    comps = {"Mirror": {"size": [w, h], "tint": [tint[0], tint[1], tint[2], 1], "reflectance": reflectance,
                        "haze": haze, "fallback_color": [fallback[0], fallback[1], fallback[2], 1],
                        "planar_reflection": True, "visible": True}}
    return ent(name, comps, (cx, cy, cz), rot=quat_y(yaw), tags=(tags or []) + ["mirror"])


def clutter(name, rel, at, yaw=0.0):
    g = _gltf_nodes_glb(rel)
    for k, m in enumerate(g["meshes"]):
        mt = g["materials"][m["primitives"][0]["material"]]
        clear = mt.get("alphaMode") == "BLEND"
        ent(f"{name} {m['name'].title()}", {"MeshRenderer": {
            "mesh": asset_uuid(rel), "mesh_index": k, "material": None, "base_color": [1, 1, 1, 1],
            "metallic": mt["pbrMetallicRoughness"]["metallicFactor"],
            "roughness": mt["pbrMetallicRoughness"]["roughnessFactor"],
            "cast_shadows": not clear, "visible": True, "lightmapped": False}}, at, rot=quat_y(yaw))


def _gltf_nodes_glb(rel):
    with open(os.path.join(ROOT, "game", "assets", rel), "rb") as f:
        f.read(12)
        n, _ = struct.unpack("<II", f.read(8))
        return json.loads(f.read(n))


def trigger(name, x0, y0, z0, x1, y1, z1, room):
    comps = {"Collider": collider(trigger=True),
             "Script": {"script": "scripts/room_zone.luau", "enabled": True, "properties": {"room": room}}}
    return ent(name, comps, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
               scale=(x1 - x0, y1 - y0, z1 - z0), tags=["room_zone"])


def audio(name, clip, x, y, z, volume=1.0, loop=True, bus="ambient", min_d=0.5, max_d=12, start=True):
    return ent(name, {"AudioSource": {"clip": clip, "bus": bus, "volume": volume, "pitch": 1, "loop": loop,
                                      "play_on_start": start, "stream": False, "spatial": True,
                                      "attenuation": "inverse", "min_distance": min_d, "max_distance": max_d,
                                      "rolloff": 1, "priority": 160, "occlusion": True, "occlusion_radius": 0.2}},
               (x, y, z))


# ================================================================ the house
# Ground floor plan (z = 0 is the front wall):
#   Front room  x 0.0-3.0, z 0-5      Hall + stairs x 3.0-4.0, z 0-5      Dining x 4.0-7.3, z 0-5
#   Kitchen     x 0.0-7.3, z 5-10 (cellar stairs along the east wall)
# Upstairs:
#   Mary's room x 0.0-3.0, z 0-4.2    Stairwell x 3.0-4.0, z 0.9-4.2     Paul's room x 4.0-7.3, z 0-4.2
#   Hallway     x 0.0-7.3, z 4.2-5.3
#   Bathroom    x 0.0-2.4, z 5.3-10   Linen closet x 2.4-3.4, z 5.3-6.3  Back bedroom x 3.4-7.3, z 5.3-10

g0, g1 = 0.0, CEIL
# --- floors and ceilings
box("Ground Floor", 0, -JOIST, 0, W, 0, D, [0.45, 0.33, 0.22, 1], "planks", rough=0.7)
box("Kitchen Lino", 0, 0, 5, W, 0.004, D, LINO, solid=False, rough=0.5)
# Upstairs floor with the stairwell (x 3-4, z 0.9-4.2) and the cellar-stair well left open.
box("Upstairs Floor W", 0, CEIL, 0, 3.0, UP, D, [0.45, 0.33, 0.22, 1], "planks", rough=0.7)
box("Upstairs Floor E", 4.0, CEIL, 0, W, UP, D, [0.45, 0.33, 0.22, 1], "planks", rough=0.7)
box("Upstairs Floor Hall S", 3.0, CEIL, 0, 4.0, UP, 0.9, [0.45, 0.33, 0.22, 1], "planks")
box("Upstairs Floor Hall N", 3.0, CEIL, 4.2, 4.0, UP, D, [0.45, 0.33, 0.22, 1], "planks")
box("Roof Ceiling", 0, UP + CEIL, 0, W, UP + CEIL + 0.2, D, PLASTER)

# --- exterior walls, both storeys (windows: 0.76 m sill, 2.08 m head, 0.8 m wide)
for (y0, tag) in ((0.0, "G"), (UP, "U")):
    win = lambda a: (a, 0.8, 0.76, 2.08)
    front = [win(1.1), win(5.2)] + ([(3.5 - FRONT_W / 2, FRONT_W, 0.0, DOOR_H)] if tag == "G" else [win(3.1)])
    wall_x(f"Front Wall {tag}", 0 - EXT / 2, 0, W, y0, CEIL, EXT, front)
    # Upstairs the bathroom window is over the tub (x 0.25-1.05), clear of the sink and medicine
    # cabinet on the same wall; downstairs it is over the kitchen sink.
    back = [win(1.0 if tag == "G" else 0.25), win(5.5)] + ([(3.2, FRONT_W, 0.0, DOOR_H)] if tag == "G" else [])
    wall_x(f"Back Wall {tag}", D + EXT / 2, 0, W, y0, CEIL, EXT, back)
    wall_z(f"West Wall {tag}", 0 - EXT / 2, -EXT, D + EXT, y0, CEIL, EXT, [win(2.0), win(7.0)])
    wall_z(f"East Wall {tag}", W + EXT / 2, -EXT, D + EXT, y0, CEIL, EXT, [win(2.0)])
    # The rim joists between storeys, so the outside of the house is closed.
    if tag == "G":
        box("Rim S", -EXT, CEIL, -EXT, W + EXT, UP, 0, PLASTER)
        box("Rim N", -EXT, CEIL, D, W + EXT, UP, D + EXT, PLASTER)
        box("Rim W", -EXT, CEIL, 0, 0, UP, D, PLASTER)
        box("Rim E", W, CEIL, 0, W + EXT, UP, D, PLASTER)

# Window glass: solid (you cannot walk through a window), and tagged as a reflective surface,
# because at night a window is a mirror (the kitchen-window reflection in Stage II).
GLASS = [0.05, 0.06, 0.07, 1]
for (y0, tag) in ((0.0, "G"), (UP, "U")):
    for a in (1.1, 5.2) + ((3.1,) if tag == "U" else ()):
        box(f"Window Front {tag} {a}", a, y0 + 0.76, -EXT / 2 - 0.003, a + 0.8, y0 + 2.08, -EXT / 2 + 0.003, GLASS, rough=0.02, tags=["glass"])
    for a in ((1.0, 5.5) if tag == "G" else (1.0, 5.5)):
        box(f"Window Back {tag} {a}", a, y0 + 0.76, D + EXT / 2 - 0.003, a + 0.8, y0 + 2.08, D + EXT / 2 + 0.003, GLASS, rough=0.02, tags=["glass"])
    for a in (2.0, 7.0):
        box(f"Window West {tag} {a}", -EXT / 2 - 0.003, y0 + 0.76, a, -EXT / 2 + 0.003, y0 + 2.08, a + 0.8, GLASS, rough=0.02, tags=["glass"])
    box(f"Window East {tag}", W + EXT / 2 - 0.003, y0 + 0.76, 2.0, W + EXT / 2 + 0.003, y0 + 2.08, 2.8, GLASS, rough=0.02, tags=["glass"])
# R16-8: the glass boxes keep their colliders and "glass" tags but stop drawing, so the windows
# look out on the yard; the Pane mirrors below blend their reflection over it by reflectance, the
# way a real pane does. On the outside of each, the freezing rain's glaze (models/exterior/ice_pane.glb).
for _e in entities:
    if _e["name"].startswith("Window ") and "glass" in _e["components"].get("Tags", {}).get("tags", ""):
        _e["components"]["MeshRenderer"]["visible"] = False
ICE_PANES = []
for (y0, tag) in ((0.0, "G"), (UP, "U")):
    for a in (1.1, 5.2) + ((3.1,) if tag == "U" else ()):
        ICE_PANES.append((f"Ice Front {tag} {a}", (a + 0.4, y0 + 0.76, -EXT / 2 - 0.007), 90))
    for a in (1.0, 5.5):
        ICE_PANES.append((f"Ice Back {tag} {a}", (a + 0.4, y0 + 0.76, D + EXT / 2 + 0.007), -90))
    for a in (2.0, 7.0):
        ICE_PANES.append((f"Ice West {tag} {a}", (-EXT / 2 - 0.007, y0 + 0.76, a + 0.4), 180))
    ICE_PANES.append((f"Ice East {tag}", (W + EXT / 2 + 0.007, y0 + 0.76, 2.4), 0))
# At night, with the lights on inside, each pane is a dark mirror: about 4 % from the glass at
# normal incidence plus the black outside, so a faint, greenish reflection over near black.
NIGHT_PANE = dict(reflectance=0.22, tint=(0.80, 0.86, 0.84), haze=0.08, fallback=(0.006, 0.007, 0.009))
WIN_CY = 0.76 + (2.08 - 0.76) / 2
for (y0, tag) in ((0.0, "G"), (UP, "U")):
    gz = -EXT / 2 + 0.003 + 0.005
    for a in (1.1, 5.2) + ((3.1,) if tag == "U" else ()):
        mirror(f"Pane Front {tag} {a}", a + 0.4, y0 + WIN_CY, gz, "+z", 0.8, 1.32, **NIGHT_PANE, tags=["window"])
    for a in (1.0, 5.5):
        mirror(f"Pane Back {tag} {a}", a + 0.4, y0 + WIN_CY, D + EXT / 2 - 0.003 - 0.005, "-z", 0.8, 1.32, **NIGHT_PANE, tags=["window"])
    for a in (2.0, 7.0):
        mirror(f"Pane West {tag} {a}", -EXT / 2 + 0.003 + 0.005, y0 + WIN_CY, a + 0.4, "+x", 0.8, 1.32, **NIGHT_PANE, tags=["window"])
    mirror(f"Pane East {tag}", W + EXT / 2 - 0.003 - 0.005, y0 + WIN_CY, 2.4, "-x", 0.8, 1.32, **NIGHT_PANE, tags=["window"])

# --- ground-floor partitions
wall_z("Front Room E Wall", 3.0, 0, 5.0, g0, CEIL, INT, [(0.15, DOOR_W, 0, DOOR_H)])        # front room <-> hall
wall_z("Dining W Wall", 4.0, 0, 5.0, g0, CEIL, INT, [(3.9, DOOR_W, 0, DOOR_H)])             # dining <-> hall
wall_x("Kitchen S Wall W", 5.0, 0, 3.0, g0, CEIL, INT, [(1.0, DOOR_W, 0, DOOR_H)])          # kitchen <-> front room
wall_x("Kitchen S Wall Hall", 5.0, 3.0, 4.0, g0, CEIL, INT, [(3.085, DOOR_W, 0, DOOR_H)])   # hall <-> kitchen
wall_x("Kitchen S Wall E", 5.0, 4.0, W, g0, CEIL, INT)

# --- the stairs: 14 risers of 0.197 m, treads of 0.254 m, rising north from z 0.9 in the hall
for i in range(N_RISERS - 1):
    z0 = 0.9 + i * TREAD
    box(f"Stair Tread {i + 1:02d}", 3.0 + INT / 2, 0, z0, 4.0 - INT / 2, RISER * (i + 1), z0 + TREAD,
        [0.40, 0.28, 0.18, 1], "planks", rough=0.6, tags=["stair"])
# Top landing is the upstairs hall floor at z 4.2 (0.9 + 13 * 0.254 = 4.20).
# Stairwell side walls run full height on both storeys (Mary's room / Paul's room walls).
wall_z("Stairwell W", 3.0, 0, 4.2, UP, CEIL, INT, [])
wall_z("Stairwell E", 4.0, 0, 4.2, UP, CEIL, INT, [])
# Handrail on the open side (36 in), and headroom: the stairwell is open to the upstairs ceiling.
box("Upstairs Rail", 3.0, UP, 0.9, 3.06, UP + 0.91, 4.2, [0.30, 0.2, 0.12, 1], "planks", solid=False)

# --- upstairs partitions
wall_x("Hall S Wall W", 4.2, 0, 3.0, UP, CEIL, INT, [(1.6, DOOR_W, 0, DOOR_H)])     # Mary's door
wall_x("Hall S Wall E", 4.2, 4.0, W, UP, CEIL, INT, [(5.0, DOOR_W, 0, DOOR_H)])     # Paul's door
wall_x("Hall N Wall", 5.3, 0, W, UP, CEIL, INT,
       [(1.3, DOOR_W, 0, DOOR_H), (2.55, 0.7, 0, DOOR_H), (4.6, DOOR_W, 0, DOOR_H)])  # bath, linen, back
wall_z("Bath E Wall", 2.4, 5.3, D, UP, CEIL, INT)
wall_z("Linen E Wall", 3.4, 5.3, D, UP, CEIL, INT)
wall_x("Linen N Wall", 6.3, 2.4, 3.4, UP, CEIL, INT)
box("Bathroom Tile", 0, UP, 5.3, 2.4, UP + 0.004, D, PINK_TILE, solid=False, rough=0.3)

# --- doors (every door opens; nothing is locked: PHYSICAL_REALISM.md rule 3.2)
door("Front Door", (3.5 - FRONT_W / 2, 0), "x", 0, FRONT_W)
door("Back Door", (3.2, D), "x", 0, FRONT_W)
door("Front Room Door", (3.0, 0.15), "z", 0)
door("Kitchen Door W", (1.0, 5.0), "x", 0)
door("Kitchen Door Hall", (3.085, 5.0), "x", 0, open_deg=80)
door("Mary's Door", (1.6, 4.2), "x", UP, open_deg=0)
door("Paul's Door", (5.0, 4.2), "x", UP, open_deg=70)
door("Bathroom Door", (1.3, 5.3), "x", UP, open_deg=25)
door("Back Bedroom Door", (4.6, 5.3), "x", UP)

# --- cellar: fieldstone, 1.94 m clear under the joists (Paul is 1.80 m: he does not stoop, barely)
box("Cellar Floor", 0, CELLAR - 0.1, 0, W, CELLAR, D, [0.35, 0.34, 0.32, 1], "rock")
for (n, a) in (("S", (-0.4, CELLAR, -0.4, W + 0.4, -JOIST, 0)), ("N", (-0.4, CELLAR, D, W + 0.4, -JOIST, D + 0.4)),
               ("W", (-0.4, CELLAR, 0, 0, -JOIST, D)), ("E", (W, CELLAR, 0, W + 0.4, -JOIST, D))):
    box(f"Cellar Wall {n}", *a, color=[0.40, 0.38, 0.34, 1], mat="rock", rough=0.95)
# Cellar stairs (1943): 10 risers of 0.216, open, steep, along the kitchen's east wall going down north.
# The kitchen floor has a 0.9 x 2.6 m opening for them.
for i in range(N_CELLAR - 1):
    z0 = 6.0 + i * 0.23
    y = -CELLAR_RISER * (i + 1)
    box(f"Cellar Tread {i + 1:02d}", 6.25, y - 0.04, z0, 7.15, y, z0 + 0.23, [0.33, 0.25, 0.17, 1], "planks",
        tags=["stair", "cellar_stair"])
box("Cellar Stair Wall", 6.15, CELLAR, 6.0, 6.25, 1.0, 8.6, PLASTER)       # wall + kitchen guard
wall_x("Cellar Door Wall", 6.0, 6.25, W, 0, CEIL, INT, [(6.27, 0.80, 0, DOOR_H)])
door("Cellar Door", (6.27, 6.0), "x", 0, 0.80, open_deg=0)
# Kitchen floor around the cellar opening: replace the ground floor slab locally.
# (The Ground Floor box above is cut by re-adding it in pieces.)
entities[:] = [e for e in entities if e["name"] != "Ground Floor"]
P = [0.45, 0.33, 0.22, 1]
box("Ground Floor A", 0, -JOIST, 0, W, 0, 6.0, P, "planks", rough=0.7)
box("Ground Floor B", 0, -JOIST, 6.0, 6.25, 0, D, P, "planks", rough=0.7)
box("Ground Floor C", 6.25, -JOIST, 8.6, W, 0, D, P, "planks", rough=0.7)
box("Ground Floor D", 7.15, -JOIST, 6.0, W, 0, 8.6, P, "planks", rough=0.7)

# --- furniture (real sizes; colliders match)
# Mary's room
box("Hospital Bed", 0.25, 0, 0.6, 1.16, 0.66, 2.63, [0.85, 0.85, 0.82, 1], "metal", rough=0.5, tags=["bed"])
box("Nightstand", 1.25, 0, 0.6, 1.70, 0.70, 1.05, [0.35, 0.25, 0.15, 1], "planks", tags=["nightstand"])
box("Oxygen Concentrator", 1.3, 0, 2.7, 1.68, 0.68, 3.0, [0.88, 0.88, 0.86, 1], rough=0.4)
box("Oxygen Cylinder Cart", 0.3, 0, 3.0, 0.55, 1.0, 3.25, [0.25, 0.55, 0.30, 1], "metal", rough=0.4,
    tags=["interactable", "oxygen_cylinder"])
box("Recliner", 2.0, 0, 2.6, 2.85, 1.0, 3.5, [0.42, 0.30, 0.24, 1], rough=0.9, tags=["interactable", "seat", "pillow_spot"])
# Move them up a storey (Mary's room is upstairs).
for e in entities[-5:]:
    p = e["components"]["Transform"]["position"]
    p[1] += UP

# The oxygen concentrator, a rented 1979 floor unit (research/16 R16-4: it was a plain white box,
# the nearest thing to the camera in Mary's room). Beige enamel cabinet with a
# woodgrain vinyl lid, its controls on the side facing the room: a flowmeter (a glass tube and
# its ball), the flow knob, a rocker switch, an hour meter, and a bubble humidifier bottle; the
# intake louvres face the door. The box above stays as its collider. The parts are probe-lit, not
# lightmapped, and occupy the same volume, so the bake still holds.
# The original lightmapped box stays as the cabinet so its baked bounce is kept; it is lifted
# A dark kick band wraps its foot.
_oc = next(e for e in entities if e["name"] == "Oxygen Concentrator")["components"]["MeshRenderer"]
_oc["base_color"] = [0.74, 0.68, 0.56, 1]   # beige enamel
_oc["roughness"] = 0.45


def concentrator_part(name, x0, y0, z0, x1, y1, z1, col, rough, prim="cube", metal=0.0, shadows=True):
    box("Oxygen Concentrator " + name, x0, UP + y0, z0, x1, UP + y1, z1, col, solid=False, rough=rough)
    m = entities[-1]["components"]["MeshRenderer"]
    m["lightmapped"] = False
    m["primitive"] = prim
    m["metallic"] = metal
    m["cast_shadows"] = shadows


BEIGE, DARK, CHROME = [0.74, 0.68, 0.56, 1], [0.08, 0.08, 0.08, 1], [0.80, 0.80, 0.82, 1]
concentrator_part("Lid", 1.295, 0.68, 2.695, 1.685, 0.70, 3.005, [0.30, 0.21, 0.13, 1], 0.55)
concentrator_part("Plinth", 1.295, 0.0, 2.695, 1.685, 0.045, 3.005, DARK, 0.7)
# The control panel on the room side (+x): a black fascia with the instruments.
concentrator_part("Panel", 1.680, 0.40, 2.75, 1.686, 0.63, 2.95, [0.11, 0.11, 0.11, 1], 0.35)
concentrator_part("Flowmeter", 1.686, 0.47, 2.785, 1.708, 0.60, 2.807, [0.70, 0.76, 0.76, 1], 0.08, "cylinder", shadows=False)
concentrator_part("Flowmeter Ball", 1.689, 0.515, 2.788, 1.705, 0.531, 2.804, CHROME, 0.2, "sphere", metal=1.0, shadows=False)
concentrator_part("Flow Knob", 1.686, 0.602, 2.782, 1.710, 0.622, 2.810, CHROME, 0.25, "cylinder", metal=1.0)
concentrator_part("Switch", 1.686, 0.545, 2.885, 1.698, 0.575, 2.925, [0.62, 0.12, 0.06, 1], 0.4)
concentrator_part("Hour Meter", 1.686, 0.44, 2.87, 1.690, 0.465, 2.935, [0.86, 0.84, 0.78, 1], 0.3)
concentrator_part("Label", 1.686, 0.33, 2.76, 1.688, 0.38, 2.94, [0.82, 0.80, 0.74, 1], 0.6)
# The bubble humidifier hangs on the panel: a water bottle with a white cap, the tubing up and away.
concentrator_part("Humidifier", 1.690, 0.41, 2.835, 1.760, 0.53, 2.905, [0.78, 0.84, 0.86, 1], 0.12, "cylinder", shadows=False)
concentrator_part("Humidifier Cap", 1.690, 0.53, 2.835, 1.760, 0.56, 2.905, [0.90, 0.90, 0.88, 1], 0.4, "cylinder")
# Intake louvres on the door side (+z): six slats over a dark grille.
concentrator_part("Grille", 1.36, 0.10, 3.000, 1.62, 0.34, 3.004, DARK, 0.8)
for k in range(6):
    y = 0.115 + k * 0.04
    concentrator_part(f"Louvre {k + 1}", 1.36, y, 3.004, 1.62, y + 0.012, 3.012, BEIGE, 0.45)

# Paul's room
box("Paul's Bed", 6.2, UP, 0.3, 7.2, UP + 0.55, 2.3, [0.3, 0.35, 0.5, 1], rough=0.9, tags=["seat", "bed"])
box("Paul's Nightstand", 5.6, UP, 0.3, 6.05, UP + 0.6, 0.75, [0.35, 0.25, 0.15, 1], "planks")
# Bathroom
box("Claw-foot Tub", 0.1, UP, 8.2, 0.85, UP + 0.6, 9.9, [0.92, 0.92, 0.9, 1], rough=0.15, tags=["tub", "interactable"])
box("Sink", 1.6, UP, 9.5, 2.2, UP + 0.84, 9.95, [0.92, 0.92, 0.9, 1], rough=0.15, tags=["sink", "interactable"])
box("Medicine Cabinet", 1.6, UP + 1.35, 9.85, 2.2, UP + 2.0, 9.95, [0.5, 0.6, 0.55, 1], rough=0.05,
    tags=["interactable", "medicine_cabinet"])
# Its door is a mirror (1960s chrome-framed cabinet): faces south into the bathroom.
mirror("Medicine Cabinet Mirror", 1.9, UP + 1.675, 9.85 - 0.005, "-z", 0.54, 0.6, reflectance=0.88,
       tint=(0.93, 0.93, 0.9), haze=0.04, tags=["medicine_cabinet", "interactable", "coverable"])
# Linen closet shelves
for i, h in enumerate((0.5, 1.0, 1.5, 1.9)):
    box(f"Linen Shelf {i + 1}", 2.48, UP + h, 5.4, 3.34, UP + h + 0.02, 6.25, [0.7, 0.68, 0.6, 1], "planks")
hb = box("Hat Boxes", 2.55, UP + 1.92, 5.5, 3.25, UP + 2.2, 6.1, [0.55, 0.3, 0.3, 1], tags=["interactable", "hat_boxes"])
next(e for e in entities if e["uuid"] == hb)["components"]["Script"] = {
    "script": "scripts/hat_boxes.luau", "enabled": True, "properties": {}}
# Hall mirror (covered with a dish towel at the start)
box("Hall Mirror Frame", 3.3, UP + 1.2, 5.235, 4.0, UP + 1.9, 5.245, [0.30, 0.22, 0.14, 1], "planks", rough=0.6,
    solid=False, tags=["interactable", "hall_mirror"])
# Old silvering: slightly warm and hazed at the edges of age (haze is uniform for now).
mirror("Hall Mirror", 3.65, UP + 1.55, 5.235 - 0.005, "-z", 0.64, 0.64, reflectance=0.85,
       tint=(0.92, 0.90, 0.85), haze=0.12, tags=["interactable", "hall_mirror", "coverable"])
# Five framed photos on the hall wall past Paul's door (GAME_DESIGN.md section 19). Each frame
# is a different size so a change of order can be seen; scripts/house_memory.luau may swap two.
PHOTOS = [("Hall Photo Wedding", 0.20, 0.26, [0.62, 0.52, 0.30, 1]),
          ("Hall Photo Crane", 0.24, 0.18, [0.22, 0.16, 0.10, 1]),
          ("Hall Photo Communion", 0.16, 0.22, [0.85, 0.83, 0.78, 1]),
          ("Hall Photo Tess", 0.22, 0.17, [0.55, 0.15, 0.12, 1]),
          ("Hall Photo Mother", 0.18, 0.24, [0.12, 0.10, 0.09, 1])]
_px = 5.98
for (pname, pw, ph, pcol) in PHOTOS:
    _cy = UP + 1.55
    box(pname, _px, _cy - ph / 2, 4.2 + INT / 2, _px + pw, _cy + ph / 2, 4.2 + INT / 2 + 0.02, pcol,
        solid=False, rough=0.45, tags=["interactable", "hall_photo"])
    # The print, behind glass in a 2 cm border: faded silver-gelatin greys going to sepia.
    _tone = 0.42 + 0.06 * (len(pname) % 4)
    box(f"{pname} Print", _px + 0.02, _cy - ph / 2 + 0.02, 4.2 + INT / 2 + 0.02, _px + pw - 0.02, _cy + ph / 2 - 0.02,
        4.2 + INT / 2 + 0.0215, [_tone, _tone * 0.9, _tone * 0.74, 1], solid=False, rough=0.25)
    _px += pw + 0.04
memory = ent("House Memory", {"Script": {"script": "scripts/house_memory.luau", "enabled": True, "properties": {}}},
             (3.65, UP + 1.5, 4.8))
# Mary's five dish towels (scripts/towel.luau, towels.luau): one rule each, embroidered in 1968.
# Two still cover glass at 1:58; the hall one slips off in Stage II (GAME_DESIGN.md section 6, the
# towel). The other three are folded on the linen-closet shelves.
def towel(name, rule, pos, glass="", forced_stage=0):
    r = renderer([0.74, 0.70, 0.62], None, 0.95, shadows=True, lightmapped=False)   # old linen
    # Folded cloth, not a slab (R16-4): the soft cushion mesh, scaled by the towel's transform.
    r.pop("primitive", None)
    r["mesh"], r["mesh_index"] = asset_uuid("models/clutter/soft_block.glb"), 0
    return ent(name, {"MeshRenderer": r,
                      "Script": {"script": "scripts/towel.luau", "enabled": True,
                                 "properties": {"rule": rule, "glass": glass, "forced_stage": forced_stage}}},
               pos, scale=(0.30, 0.03, 0.22), tags=["interactable", "towel"])
towel("Towel (a back)", 1, (3.65, UP + 1.55, 5.2), glass="Hall Mirror", forced_stage=2)
towel("Towel (a cellar stair)", 5, (1.9, UP + 1.675, 9.8), glass="Medicine Cabinet Mirror")
for i, (rule, pic) in enumerate(((2, "a face"), (3, "a window"), (4, "a mouth"))):
    towel(f"Towel ({pic})", rule, (2.75 + 0.02 * i, UP + 0.52 + 0.5 * i + 0.015, 5.8 - 0.05 * i))
box("Radiator", 5.6, UP, 5.12, 6.6, UP + 0.65, 5.24, [0.55, 0.52, 0.48, 1], "metal", rough=0.6)
# Kitchen
box("Counter", 0.0, 0, 9.35, 2.6, 0.914, 10.0, [0.75, 0.72, 0.64, 1], rough=0.5)
box("Kitchen Sink", 0.9, 0.914, 9.45, 1.6, 0.93, 9.95, [0.8, 0.8, 0.8, 1], "metal", solid=False, tags=["sink", "interactable"])
box("Kelvinator Fridge", 4.4, 0, 9.25, 5.15, 1.62, 9.95, [0.62, 0.45, 0.14, 1], rough=0.3, tags=["fridge", "interactable"])
box("Kitchen Table", 1.6, 0, 6.6, 2.8, 0.76, 7.5, [0.5, 0.36, 0.22, 1], "planks")


def kitchen_1979():
    """The kitchen as it was done in 1979 (PRODUCTION_BIBLE §3.2): painted wood base cabinets
    with drawers and doors, a harvest-gold laminate top with a steel edge band, a top-freezer
    Kelvinator with chrome handles, and two chrome-and-vinyl dinette chairs. The "Counter" box
    stays as the collider; everything here is the look of it."""
    find("Counter")["components"]["MeshRenderer"]["visible"] = False
    PAINT = [0.64, 0.60, 0.48, 1]          # cream enamel over pine, gone ivory
    GOLD = [0.60, 0.44, 0.13, 1]           # harvest gold laminate
    CHROME = [0.80, 0.80, 0.78, 1]
    DARK = [0.08, 0.07, 0.06, 1]
    F = 9.40                               # cabinet face (z); the room is on the -z side
    box("Counter Toe Kick", 0.0, 0, F + 0.07, 2.6, 0.10, 10.0, DARK, solid=False, rough=0.9)
    # The carcass, hollow under the sink so the bowl (0.20 m deep) has room.
    SX, SZ, HX, HZ = 1.25, 9.70, 0.305, 0.215
    for nm, x0, z0, x1, z1, top in (("W", 0.0, F, SX - HX, 10.0, 0.876), ("E", SX + HX, F, 2.6, 10.0, 0.876),
                                    ("Front", SX - HX, F, SX + HX, SZ - HZ, 0.876),
                                    ("Back", SX - HX, SZ + HZ, SX + HX, 10.0, 0.876),
                                    ("Under Sink", SX - HX, SZ - HZ, SX + HX, SZ + HZ, 0.69)):
        box(f"Counter Carcass {nm}", x0, 0.10, z0, x1, top, z1, PAINT, "planks", solid=False, rough=0.6)
    # Bays: (x0, x1, drawer?) ; the sink bay has a false front instead of a drawer.
    bays = ((0.0, 0.6, True), (0.6, 0.9, True), (0.9, 1.6, False), (1.6, 2.1, True), (2.1, 2.6, True))
    g = 0.004
    for i, (x0, x1, drawer) in enumerate(bays):
        top = 0.70 if drawer else 0.72
        box(f"Counter Drawer {i + 1}", x0 + g, top + g, F - 0.018, x1 - g, 0.866, F, PAINT, "planks", solid=False, rough=0.55)
        if drawer:
            mx = (x0 + x1) / 2
            box(f"Counter Drawer Pull {i + 1}", mx - 0.05, 0.775, F - 0.034, mx + 0.05, 0.79, F - 0.018, CHROME, "metal", solid=False, rough=0.25)
        doors = 2 if x1 - x0 > 0.55 else 1
        w = (x1 - x0) / doors
        for d in range(doors):
            a, b = x0 + d * w, x0 + (d + 1) * w
            box(f"Counter Door {i + 1}{'ab'[d]}", a + g, 0.13, F - 0.018, b - g, top - g, F, PAINT, "planks", solid=False, rough=0.55)
            kx = b - 0.05 if (doors == 2 and d == 0) or (doors == 1 and i % 2 == 0) else a + 0.05
            box(f"Counter Knob {i + 1}{'ab'[d]}", kx - 0.012, top - 0.09, F - 0.04, kx + 0.012, top - 0.066, F - 0.018, CHROME, "metal", solid=False, rough=0.25)
    # The laminate runs round the sink's cut-out (the flange covers 3 cm of it on every side).
    for nm, x0, z0, x1, z1 in (("W", 0.0, F - 0.035, SX - HX, 10.0), ("E", SX + HX, F - 0.035, 2.6, 10.0),
                               ("Front", SX - HX, F - 0.035, SX + HX, SZ - HZ), ("Back", SX - HX, SZ + HZ, SX + HX, 10.0)):
        box(f"Counter Laminate {nm}", x0, 0.876, z0, x1, 0.914, z1, GOLD, solid=False, rough=0.35)
    # The sink (tools/make_props.py kitchen_sink): brushed steel, its strainer, the chrome faucet.
    find("Kitchen Sink")["components"]["MeshRenderer"]["visible"] = False
    for _i, (_nm, _col, _met, _rough) in enumerate((("Basin", [0.60, 0.60, 0.59, 1], 1.0, 0.32),
                                                    ("Strainer", [0.42, 0.42, 0.41, 1], 1.0, 0.45),
                                                    ("Faucet", CHROME, 1.0, 0.12))):
        ent(f"Kitchen Sink {_nm}", {"MeshRenderer": {"mesh": asset_uuid("models/kitchen_sink.glb"), "mesh_index": _i,
                                                     "material": None, "base_color": _col, "metallic": _met,
                                                     "roughness": _rough, "cast_shadows": True, "visible": True,
                                                     "lightmapped": False}}, (SX, 0.914, SZ))
    box("Counter Edge Band", 0.0, 0.874, F - 0.041, 2.6, 0.916, F - 0.035, CHROME, "metal", solid=False, rough=0.3)
    box("Counter Backsplash", 0.0, 0.914, 9.98, 2.6, 1.02, 10.0, GOLD, solid=False, rough=0.35)
    # A small bag of rice against the backsplash (last offices, scripts/rice_bag.luau).
    rb = box("Rice Bag", 2.20, 0.914, 9.80, 2.31, 0.964, 9.88, [0.86, 0.83, 0.74, 1], solid=False, rough=0.95,
             tags=["interactable", "rice"])
    find("Rice Bag")["components"]["Script"] = {"script": "scripts/rice_bag.luau", "enabled": True, "properties": {}}

    # The Kelvinator: the lofted cabinet (tools/make_props.py), then the top freezer's door seam,
    # chrome handles, the kick grille, the badge.
    glb_in("Kelvinator Model", "models/kelvinator.glb", "Kelvinator Fridge", (4.775, 0.0, 9.60), [0.62, 0.45, 0.14, 1], 0.28)
    FZ = 9.25
    box("Fridge Door Seam", 4.40, 1.17, FZ - 0.002, 5.15, 1.18, FZ, DARK, solid=False, rough=0.9)
    box("Fridge Gasket", 4.402, 0.11, FZ - 0.001, 5.148, 1.618, FZ, [0.12, 0.10, 0.08, 1], solid=False, rough=0.9)
    box("Fridge Freezer Handle", 4.46, 1.24, FZ - 0.045, 4.485, 1.52, FZ - 0.002, CHROME, "metal", solid=False, rough=0.2)
    box("Fridge Door Handle", 4.46, 0.62, FZ - 0.045, 4.485, 1.10, FZ - 0.002, CHROME, "metal", solid=False, rough=0.2)
    box("Fridge Kick Grille", 4.42, 0.02, FZ - 0.006, 5.13, 0.10, FZ, DARK, "metal", solid=False, rough=0.6)
    box("Fridge Badge", 4.98, 1.50, FZ - 0.004, 5.10, 1.52, FZ, CHROME, "metal", solid=False, rough=0.3)

    # Two pressed-back oak kitchen chairs (PRODUCTION_BIBLE section 2.6) facing the table from its
    # two ends: each box is the chair's collider, the model (Poly Haven "Wooden Chair 01", CC0) is
    # placed over it (research/16 R16-4; they were vinyl boxes).
    for i, (cx, cz, face) in enumerate(((1.36, 7.05, 1), (3.04, 7.05, -1))):
        box(f"Dinette Chair {i + 1}", cx - 0.22, 0.0, cz - 0.22, cx + 0.22, 0.92, cz + 0.22, [0.45, 0.32, 0.2, 1], "planks")
        model_in(f"Dinette Chair {i + 1} Model", PH + "woodenchair_01/WoodenChair_01.gltf", 90 * face,
                 f"Dinette Chair {i + 1}", fit="height")


# On the wall beside the hall door (it hung 10 cm into the doorway at x 3.0).
box("Wall Phone", 2.76, 1.45, 5.06, 2.94, 1.7, 5.12, [0.85, 0.8, 0.6, 1], tags=["phone", "interactable"])
box("Answering Machine", 2.2, 0.914, 9.5, 2.45, 0.97, 9.7, [0.15, 0.15, 0.15, 1], solid=False,
    tags=["answering_machine", "interactable"])
# Front room
box("Zenith TV", 0.2, 0, 4.2, 0.95, 0.85, 4.75, [0.25, 0.18, 0.12, 1], "planks", tags=["tv"])
# The switched-off picture tube: a curved, dusty dark mirror facing the room (south).
mirror("Zenith Screen", 0.575, 0.52, 4.2 - 0.005, "-z", 0.48, 0.36, reflectance=0.3,
       tint=(0.75, 0.8, 0.78), haze=0.35, fallback=(0.01, 0.012, 0.012), tags=["tv", "interactable", "coverable"])
box("Walter's Recliner", 1.6, 0, 1.0, 2.5, 1.0, 1.9, [0.36, 0.30, 0.20, 1], rough=0.9, tags=["seat"])
box("Side Table", 2.6, 0, 1.25, 2.95, 0.55, 1.6, [0.35, 0.25, 0.15, 1], "planks")
nb = box("Walter's Notebook", 2.70, 0.55, 1.36, 2.80, 0.565, 1.51, [0.30, 0.10, 0.08, 1], solid=False,
         tags=["interactable", "notebook"])
next(e for e in entities if e["uuid"] == nb)["components"]["Script"] = {
    "script": "scripts/notebook.luau", "enabled": True, "properties": {}}
# The house's ordinary things (sinks, fridge, medicine cabinet, recliner, TV): one behaviour
# answers their interact by tag (scripts/fixtures.luau).
marker("House Fixtures", 0, 0, 0, [], script="scripts/fixtures.luau")
# Cellar
box("Gravity Furnace", 2.6, CELLAR, 4.0, 4.2, CELLAR + 1.6, 5.6, [0.35, 0.33, 0.3, 1], "metal", rough=0.7)
box("Fuse Box", 7.24, CELLAR + 1.4, 7.0, 7.3, CELLAR + 1.8, 7.35, [0.3, 0.3, 0.3, 1], "metal",
    tags=["fuse_box", "interactable"])
box("Canning Shelves", 0.0, CELLAR, 7.5, 0.4, CELLAR + 1.8, 9.8, [0.4, 0.3, 0.2, 1], "planks")
box("Canning Shelf Board", 0.4, CELLAR + 1.06, 7.5, 0.62, CELLAR + 1.1, 9.8, [0.4, 0.3, 0.2, 1], "planks", solid=False)

# --- lights (60 W bulbs; the upstairs hall bulb is dead, as written in the story)
bulb("Mary's Room Lamp", 1.45, UP + 0.95, 0.85, lumens=450, shade=True)   # 40 W bedside lamp
bulb("Hall Bulb (dead)", 3.6, UP + CEIL - 0.25, 4.75, on=False, fixture_kind="bare")
# Wall switches (GAME_DESIGN section 17: turning a light off closes every window in its room),
# a plate at 1.2 m on the latch side of each door, on the room side of the wall.
bulb("Bathroom Bulb", 1.2, UP + CEIL - 0.2, 7.5, on=False, fixture_kind="dome", drop=0.2,
     switch=(2.20, UP + 1.14, 5.355, 2.27, UP + 1.255, 5.365))
bulb("Paul's Room Bulb", 5.6, UP + CEIL - 0.25, 2.0, on=False, fixture_kind="dome",
     switch=(5.90, UP + 1.14, 4.135, 5.97, UP + 1.255, 4.145))
bulb("Kitchen Bulb", 3.6, CEIL - 0.25, 7.5, on=True, fixture_kind="dome",
     switch=(3.96, 1.14, 5.055, 4.03, 1.255, 5.065))
# The dining room's ceiling dome and Tess's room's, both off at 1:58 (nobody has eaten in the
# dining room since the stroke; Tess's room has been shut since 1987). Switch plates by the doors.
bulb("Dining Bulb", 5.65, CEIL - 0.25, 2.4, on=False, fixture_kind="dome",
     switch=(4.055, 1.14, 3.73, 4.065, 1.255, 3.80))
bulb("Back Bedroom Bulb", 5.35, UP + CEIL - 0.25, 7.65, on=False, fixture_kind="dome",
     switch=(5.50, UP + 1.14, 5.355, 5.57, UP + 1.255, 5.365))
# Walter's reading lamp on the side table by his recliner (it used to be a bare light in mid-air
# by the front door, with nothing to see and nothing to switch). Off at 1:58; the shade is its switch.
bulb("Front Room Lamp", 2.84, 0.82, 1.33, lumens=800, on=False, shade=True)
bulb("Cellar Bulb", 3.5, -JOIST - 0.15, 6.5, on=False, shadows=True, fixture_kind="bare", drop=0.15, switch=(3.494, -0.95, 6.494, 3.506, -0.38, 6.506))   # its pull chain
# Its plate is at the top of the flight, on the stairwell's east wall, where a hand coming up finds it.
bulb("Stair Light", 3.5, UP + CEIL - 0.25, 2.5, on=False, fixture_kind="dome",
     switch=(3.935, UP + 1.14, 3.93, 3.945, UP + 1.255, 4.00))
# Paul's room at 1:58: his bulb is off and the hall bulb is dead, so the only light that reaches
# him is Mary's lamp, down the hall and through his open door, bounced off the hall walls. VICTUS
# has no real-time bounce, so the bounce is a dim, warm, shadowless lamp just inside his door on
# the upstairs circuit (it goes out with her lamp when the fuse blows). PRODUCTION_BIBLE §8: every
# lit surface has a visible source; this one's source is the lit doorway.
bulb("Paul's Room Door Spill", 4.85, UP + 2.05, 3.7, lumens=160, kelvin=2700, on=True, shadows=False)
# Calder Works floodlights: low-pressure sodium through the back windows (589 nm, orange).
ent("Mill Floodlight", {"Light": {"type": "spot", "color": [1.0, 0.42, 0.04, 1], "intensity": 6, "range": 60,
                                  "shadows": True, "radius": 0.5, "inner_angle_degrees": 25,
                                  "outer_angle_degrees": 40}},
    (3.5, 9, D + 40), rot=[0.0, 0.0, 0.0, 1.0])
# The overcast night sky is the "Lightning" light at rest (below): VICTUS draws only the first
# directional light in a scene, so a separate night light here kept the strobe from ever lighting
# the yard (found by the R16-8 flash stills).

# --- outside: porch, Ondrej Street, the boundaries (PHYSICAL_REALISM.md rule 3.2)
box("Porch", 1.8, -0.4, -2.4, 5.2, 0.0, -EXT, [0.4, 0.38, 0.36, 1], "planks")
for i in range(2):
    box(f"Porch Step {i + 1}", 2.6, -0.4, -2.4 - 0.254 * (i + 1), 4.4, -0.4 + 0.197 * (1 - i) - 0.197, -2.4 - 0.254 * i,
        [0.4, 0.38, 0.36, 1], "paving")
# The back stoop (GAME_DESIGN 4.1, the cigarette): the kitchen door let out onto a 60 cm drop.
# A 1.9 x 1.2 m deck of painted planks at floor height on the back of the foundation, two
# 20 cm steps down to the yard, and a 2x4 rail on its open east side that he leans on to smoke
# (scripts/marlboros.luau: "Back Stoop Rail" is the interactable).
STOOP_Z0 = D + EXT / 2 + 0.012          # out from the clapboard skin
STOOP_Z1 = STOOP_Z0 + 1.2
STOOP_X0, STOOP_X1 = 2.75, 4.65
box("Back Stoop", STOOP_X0, -0.6, STOOP_Z0, STOOP_X1, 0.0, STOOP_Z1, [0.4, 0.38, 0.36, 1], "planks")
for i in range(2):
    box(f"Back Stoop Step {i + 1}", 3.0, -0.6, STOOP_Z1 + 0.254 * i, 4.35, -0.2 * (i + 1), STOOP_Z1 + 0.254 * (i + 1),
        [0.4, 0.38, 0.36, 1], "planks")
for k, z in enumerate((STOOP_Z0 + 0.05, STOOP_Z1 - 0.05)):
    box(f"Back Stoop Post {k + 1}", STOOP_X1 - 0.09, 0.0, z - 0.045, STOOP_X1, 0.92, z + 0.045, [0.78, 0.76, 0.70, 1], "planks")
box("Back Stoop Rail", STOOP_X1 - 0.095, 0.92, STOOP_Z0, STOOP_X1 + 0.005, 0.96, STOOP_Z1, [0.78, 0.76, 0.70, 1], "planks",
    tags=["interactable", "stoop_rail"])
# His ashtray out here: a 13 oz Folgers can by the corner post, half full of butts and rainwater
# gone to ice. 10.3 cm across, 14 cm tall; red, with a lid ring of bare tin.
ent("Stoop Coffee Can", {"MeshRenderer": {**renderer([0.55, 0.08, 0.06, 1], "metal", 0.45, 0.6, lightmapped=False),
                                          "primitive": "cylinder"}},
    (STOOP_X1 - 0.19, 0.07, STOOP_Z1 - 0.16), scale=(0.103, 0.14, 0.103))
ent("Stoop Coffee Can Rim", {"MeshRenderer": {**renderer([0.70, 0.70, 0.68, 1], "metal", 0.3, 0.9, lightmapped=False,
                                                         shadows=False), "primitive": "cylinder"}},
    (STOOP_X1 - 0.19, 0.137, STOOP_Z1 - 0.16), scale=(0.105, 0.008, 0.105))
box("Back Stoop Mid Rail", STOOP_X1 - 0.07, 0.45, STOOP_Z0 + 0.09, STOOP_X1 - 0.02, 0.54, STOOP_Z1 - 0.09,
    [0.78, 0.76, 0.70, 1], "planks")
# The yard is cut around the foundation walls' outer faces (0.4 m beyond the house): a single
# slab ran through the cellar at -0.6 m and left 1.54 m of headroom (tools/validate_scene.py).
FOUND = 0.4
YARD_C = [0.25, 0.27, 0.22, 1]
box("Yard", -15, -0.62, -8, 22, -0.6, -FOUND, YARD_C, "grass")
box("Yard N", -15, -0.62, D + FOUND, 22, -0.6, D + 8, YARD_C, "grass")
box("Yard W", -15, -0.62, -FOUND, -FOUND, -0.6, D + FOUND, YARD_C, "grass")
box("Yard E", W + FOUND, -0.62, -FOUND, 22, -0.6, D + FOUND, YARD_C, "grass")
box("Sidewalk", -15, -0.6, -9.5, 22, -0.55, -8, ICE, "paving", rough=0.1)
box("Ondrej Street", -15, -0.75, -17, 22, -0.6, -9.5, [0.12, 0.12, 0.13, 1], "paving", rough=0.08)
# Walter's 1992 LeSabre at the kerb, nose east (5.08 x 1.85 m): the box is its collider and the
# thing Paul interacts with; models/exterior/buick.glb is what draws (tools/make_exterior.py).
box("Buick LeSabre (iced)", -6.04, -0.6, -11.45, -0.96, 0.79, -9.6, [0.42, 0.10, 0.10, 1], "metal", rough=0.05,
    tags=["car", "interactable"])
entities[-1]["components"]["MeshRenderer"]["visible"] = False
# East: the fallen elm across the street, and the downed line arcing on the ice.
box("Fallen Elm", 17.0, -0.6, -18.0, 18.2, 0.8, D + 6, [0.25, 0.2, 0.15, 1], "bark", tags=["boundary"])
marker("Downed Line", 16.4, -0.5, -13.0, ["boundary", "hazard_arc"], "scripts/arcing_line.luau")
# West: the stalled Calder Works freight on the crossing.
box("Freight Train", -16.5, -0.6, -40.0, -13.5, 3.9, 40.0, [0.20, 0.16, 0.13, 1], "metal", rough=0.8, tags=["boundary"])
# Fences between yards; the Pruitt house two doors down.
box("Fence W", -13.4, -0.6, -8.0, -13.35, 0.62, D + 8, [0.6, 0.6, 0.62, 1], "metal")
box("Fence N", -13.4, -0.6, D + 8, 17.0, 0.62, D + 8.05, [0.6, 0.6, 0.62, 1], "metal")
# The neighbours (R16-8): clapboard boxes under hipped asphalt roofs, with cased windows, a front
# door and a porch light left on at 1416. Siding goes on in the material pass below.
NEIGHBOURS = [("Neighbour House 1416", "1416", -10.5, -3.0, [0.78, 0.76, 0.70, 1], ["boundary"]),
              ("Neighbour House 1420", "1420", 9.5, 13.0, [0.62, 0.68, 0.74, 1], ["boundary"]),
              ("Pruitt House 1422", "1422", 13.6, 16.8, [0.80, 0.72, 0.58, 1], ["boundary", "pruitt"])]
for _nm, _no, _x0, _x1, _col, _tg in NEIGHBOURS:
    box(_nm, _x0, -0.6, 0, _x1, 5.5, 10, _col, tags=_tg)
    clutter(f"Roof {_no}", f"models/exterior/roof_{_no}.glb", ((_x0 + _x1) / 2, 5.5, 5.0))
    _faces = [("E", _x1, +1), ("W", _x0, -1)]
    for _f, _x, _s in _faces:          # side windows: two storeys, three bays
        for _z in (2.0, 5.0, 8.0):
            for _y in (0.3, 3.0):
                box(f"{_nm} Window {_f} {_z} {_y}", _x, _y, _z - 0.4, _x + _s * 0.03, _y + 1.3, _z + 0.4,
                    [0.015, 0.017, 0.02, 1], solid=False, rough=0.05)
                for _a, _b, _c, _d in ((-0.48, -0.4, 0, 1.3), (0.4, 0.48, 0, 1.3), (-0.48, 0.48, -0.1, 0), (-0.48, 0.48, 1.3, 1.38)):
                    box(f"{_nm} Casing {_f} {_z} {_y}", _x, _y + _c, _z + _a, _x + _s * 0.05, _y + _d, _z + _b,
                        [0.7, 0.7, 0.68, 1], solid=False, rough=0.5)
    _cx = (_x0 + _x1) / 2
    for _xx in ((_cx - 1.6, _cx + 0.8) if _x1 - _x0 > 5 else (_cx - 0.4,)):   # front windows (facing -z)
        for _y in (0.3, 3.0):
            box(f"{_nm} Window S {_xx} {_y}", _xx - 0.4, _y, -0.03, _xx + 0.4, _y + 1.3, 0.0,
                [0.015, 0.017, 0.02, 1], solid=False, rough=0.05)
    box(f"{_nm} Front Door", _cx - 0.45 if _x1 - _x0 > 5 else _cx + 0.6, -0.4, -0.04,
        (_cx - 0.45 if _x1 - _x0 > 5 else _cx + 0.6) + 0.9, 1.65, 0.0, [0.22, 0.10, 0.08, 1], solid=False, rough=0.3)
# 1416's porch light, left on for the storm: a 60 W bulb in a frosted jelly jar by the door.
bulb("Porch Light 1416", -6.75 + 0.75, 1.75, -0.18, lumens=700, kelvin=2700, on=True, shadows=False)
# The trees, bare in November and glazed: the parkway elm, the back-yard maples, the one that came
# down across the east end of Ondrej Street. Trunks are colliders; the crowns are only drawn.
for _nm, _rel, _x, _z, _yw in (("Parkway Elm", "elm", -1.8, -8.8, 30), ("Back Maple", "maple", 5.5, 15.0, 110),
                               ("Back Maple 1416", "maple", -6.5, 14.0, 250), ("Parkway Elm 1420", "elm", 11.5, -8.8, 200)):
    clutter(_nm, f"models/exterior/{_rel}.glb", (_x, -0.6, _z), _yw)
    _r = 0.42 if _rel == "elm" else 0.27
    box(f"{_nm} Trunk", _x - _r, -0.6, _z - _r, _x + _r, 2.5, _z + _r, [0.1, 0.085, 0.07, 1], rough=0.2)
    entities[-1]["components"]["MeshRenderer"]["visible"] = False
clutter("Fallen Elm Crown", "models/exterior/fallen_elm.glb", (17.6, -0.6, -16.0), 0)
entities[[e["name"] for e in entities].index("Fallen Elm")]["components"]["MeshRenderer"]["visible"] = False
# The utility pole on the east parkway, its crossarm, and the service drop down on the ice where
# the Downed Line marker arcs (scripts/arcing_line.luau).
box("Utility Pole", 16.2, -0.6, -9.0, 16.5, 9.6, -8.7, [0.22, 0.17, 0.12, 1], "bark", rough=0.25)
box("Utility Pole Crossarm", 15.1, 8.9, -8.92, 17.6, 9.05, -8.78, [0.24, 0.19, 0.13, 1], "bark", solid=False, rough=0.25)
clutter("Downed Service Drop", "models/exterior/downed_line.glb", (16.35, -0.6, -8.85), 0)

# --- room zones (for Nerve, the Director, audio and endings)
trigger("Zone Mary's Room", 0, UP, 0, 3.0, UP + CEIL, 4.2, "marys_room")
trigger("Zone Paul's Room", 4.0, UP, 0, W, UP + CEIL, 4.2, "pauls_room")
trigger("Zone Upstairs Hall", 0, UP, 4.2, W, UP + CEIL, 5.3, "hall")
trigger("Zone Bathroom", 0, UP, 5.3, 2.4, UP + CEIL, D, "bathroom")
trigger("Zone Linen", 2.4, UP, 5.3, 3.4, UP + CEIL, 6.3, "linen")
trigger("Zone Back Bedroom", 3.4, UP, 5.3, W, UP + CEIL, D, "back_bedroom")
trigger("Zone Stairs", 3.0, 0, 0.9, 4.0, UP, 4.2, "stairs")
trigger("Zone Front Room", 0, 0, 0, 3.0, CEIL, 5.0, "front_room")
trigger("Zone Dining", 4.0, 0, 0, W, CEIL, 5.0, "dining")
trigger("Zone Kitchen", 0, 0, 5.0, W, CEIL, D, "kitchen")
trigger("Zone Cellar", 0, CELLAR, 0, W, -JOIST, D, "cellar")
# Box-projected reflection probes, one per room (VICTUS ADR-0044, Lagarde and Zanuttini 2012):
# varnished floors, glass, the mirror-backed dresser and the kettle reflect the room they are in
# instead of the sky. Captured once at load with the lamps as they start; the box is the room.
def room_probe(name, x0, y0, z0, x1, y1, z1, res=128):
    eye = min(1.5, (y1 - y0) * 0.6)
    ent(name, {"ReflectionProbe": {"size": [x1 - x0, y1 - y0, z1 - z0],
                                   "capture_offset": [0, y0 + eye - (y0 + y1) / 2, 0],
                                   "intensity": 1.0, "resolution": res, "revision": 1}},
        ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


for _n, _b in (("Mary's Room", (0, UP, 0, 3.0, UP + CEIL, 4.2)), ("Paul's Room", (4.0, UP, 0, W, UP + CEIL, 4.2)),
               ("Upstairs Hall", (0, UP, 4.2, W, UP + CEIL, 5.3)), ("Bathroom", (0, UP, 5.3, 2.4, UP + CEIL, D)),
               ("Back Bedroom", (3.4, UP, 5.3, W, UP + CEIL, D)), ("Stairs", (3.0, 0, 0.9, 4.0, UP, 4.2)),
               ("Front Room", (0, 0, 0, 3.0, CEIL, 5.0)), ("Dining", (4.0, 0, 0, W, CEIL, 5.0)),
               ("Kitchen", (0, 0, 5.0, W, CEIL, D)), ("Cellar", (0, CELLAR, 0, W, -JOIST, D))):
    room_probe("Reflection Probe " + _n, *_b)
trigger("Zone Outside", -15, -1, -17, 22, 6, -EXT - 0.01, "outside")
# Out the back door: the stoop is its own room (the cigarette); the rest of the back yard is outside.
trigger("Zone Back Porch", STOOP_X0, -1, STOOP_Z0, STOOP_X1 + 0.3, 3, STOOP_Z1, "back_porch")
trigger("Zone Back Yard", -15, -1, STOOP_Z1 + 0.01, 22, 6, D + 8, "outside")
trigger("Zone Back Yard W", -15, -1, STOOP_Z0, STOOP_X0 - 0.01, 6, STOOP_Z1 + 0.01, "outside")
trigger("Zone Back Yard E", STOOP_X1 + 0.31, -1, STOOP_Z0, 22, 6, STOOP_Z1 + 0.01, "outside")

# --- ambience emitters (placeholders until the field recordings exist: AUDIO_DESIGN.md)
audio("Concentrator Hum", "audio/amb/concentrator.wav", 1.5, UP + 0.4, 2.85, 0.6)
audio("Mary Breathing", "audio/amb/mary_breath_normal.wav", 0.7, UP + 0.8, 1.0, 0.5, min_d=0.3, max_d=6)
audio("Monitor Receiver", "audio/amb/monitor_hiss.wav", 5.8, UP + 0.65, 0.5, 0.25, bus="voice", min_d=0.2, max_d=4)

# --- gameplay markers
marker("Mary", 0.7, UP + 0.75, 1.6, ["mary", "interactable"], "scripts/mary.luau")
# Mary herself, lying on her back in the hospital bed (top at UP + 0.66), head at the wall end:
# tools/make_mary.py's figure (the MakeHuman CC0 base mesh, aged to 67, posed, dressed, under
# her quilt; design/PRODUCTION_BIBLE.md section 7.1). One entity per part of models/mary.glb, all
# at the mattress-top origin. The eyes are real and separate: two whites and two irises in the
# sockets, which mary.luau aims (her eyes are where it is, GAME_DESIGN.md section 3.4); the closed
# lids are their own part, shown when she closes them.
BED_TOP = UP + 0.66
MARY = json.load(open(os.path.join(ROOT, "game", "assets", "models", "mary.json")))
MARY_LIB = os.path.join(ROOT, "game", "assets", "library", "mary")


def lib_mat(rel):
    return json.load(open(os.path.join(MARY_LIB, rel + ".meta")))["uuid"]


MARY_PARTS = {  # mesh name -> (material, casts shadows, tags)
    "Skin": ("mary_skin/mary_skin.vmat", True, ["mary_skin"]),
    "Lids": ("mary_skin/mary_skin.vmat", False, ["mary_lids"]),
    "Gown": ("mary_gown/mary_gown.vmat", True, ["mary_gown"]),
    "Hair": ("mary_hair/mary_hair.vmat", False, ["mary_hair"]),   # a shell millimetres off the scalp: its own shadow is acne
    "Mouth": ("mary_flat/mary_mouth.vmat", False, []),
    "Cannula": ("mary_flat/mary_cannula.vmat", False, ["cannula"]),
    "Pillow": ("mary_flat/mary_pillow.vmat", True, []),
    "Quilt": ("mary_chenille/mary_chenille.vmat", True, ["mary_quilt"]),
    "Sheet": ("mary_flat/mary_cotton.vmat", True, []),
}
mary_mesh = None
for k, mesh_name in enumerate(MARY["meshes"]):
    mat, shadows, tags = MARY_PARTS[mesh_name]
    r = renderer([1, 1, 1, 1], None, 1.0, shadows=shadows, lightmapped=False)
    del r["primitive"]
    r["material"] = lib_mat(mat)
    r["mesh"] = mary_mesh or json.load(open(os.path.join(ROOT, "game", "assets", "models", "mary.glb.meta")))["uuid"]
    mary_mesh = r["mesh"]
    r["mesh_index"] = k
    r["visible"] = mesh_name != "Lids"   # mary.luau shows them when she closes her eyes
    ent(f"Mary {mesh_name}", {"MeshRenderer": r}, tuple(MARY["origin"]), tags=tags)
# The face and the hand as points (eyes.luau and the epilogue look at her face).
ent("Mary Head", {}, tuple(MARY["face"]), tags=["mary_face"])
ent("Mary Hand", {}, tuple(MARY["hand_L"]), tags=["mary_hand"])
# Her hair as strands (VICTUS MIMIC Groom, ADR-0370) over the painted scalp and the alpha shell:
# thin, short, white going yellow at the roots, a set gone soft (curl 5 mm). The groom grows on
# the engine's procedural head, placed on the sphere fitted to her hair shell (centre and radius
# from models/mary.glb, r = 0.095 m) and turned to her pose: lying on her back, the crown toward
# the headboard, the chin flexed 21 degrees. Scalp only: brows and lashes on a sphere would not
# meet her real eyes. No simulation: her head is on the pillow and does not move.
_flex = math.radians(-90 + MARY["neck_flexion_deg"])
ent("Mary Groom", {"Groom": {"enabled": False, "regions": "scalp", "seed": 1943, "head_radius": 0.091,
                            "length_scale": 0.38, "density_scale": 0.45, "width_scale": 0.8,
                            "root_color": [0.40, 0.37, 0.31, 1], "tip_color": [0.66, 0.64, 0.60, 1],
                            "curl": 5.0, "simulate": False, "stiffness": 1.0, "wind": [0, 0, 0],
                            "gravity": 1.0, "quality": 1.0, "roughness": 0.45, "shift": 0.05,
                            "scatter": 0.8}},
    (0.705, 3.5945, 0.7854), rot=(math.sin(_flex / 2), 0, 0, math.cos(_flex / 2)))


def soft(name, prim, pos, scale, color, rough=0.9, tags=None):
    r = renderer(color, None, rough, shadows=False, lightmapped=False)
    r["primitive"] = prim
    return ent(name, {"MeshRenderer": r}, pos, scale=scale, tags=tags)


for side in ("L", "R"):
    eye = MARY["eyes"][side]
    c, rad = eye["centre"], eye["radius"] * 0.93
    soft(f"Mary Eye {side}", "sphere", tuple(c), (2 * rad,) * 3, [0.80, 0.77, 0.72, 1], rough=0.12)
    # The iris: a flattened sphere sitting into the front of the eyeball (mary.luau keeps it on
    # the surface along her gaze; pale grey-blue, design/PRODUCTION_BIBLE.md section 7.1).
    soft(f"Mary Iris {side}", "sphere", (c[0], c[1] + rad * 0.80, c[2]), (0.0118, 0.0118, 0.0118),
         [0.20, 0.25, 0.30, 1], rough=0.08, tags=["mary_iris"])
# Backstage (section 3.4): the head of her bed, against the front wall, facing into the room.
marker("Backstage", 0.95, UP, 0.30, ["backstage"])  # beside the front window: seen in it when her lamp is on
marker("Baby Monitor", 5.8, UP + 0.62, 0.5, ["monitor", "interactable"], "scripts/baby_monitor.luau")
# The receiver's power LED, green, on its own battery: the one light in his room he can always see.
ent("Baby Monitor LED", {"Light": {"type": "point", "color": [0.25, 1.0, 0.35, 1], "intensity": 0.02, "range": 1.6,
                                   "shadows": False, "radius": 0.005, "inner_angle_degrees": 20, "outer_angle_degrees": 30}},
    (5.8, UP + 0.70, 0.46))
# The receiver: a 1986 Fisher-Price style unit on Paul's nightstand, five sound-level LEDs on its
# face (baby_monitor.luau lights them from sound picked up at Mary's bedside; GAME_DESIGN.md s26).
box("Monitor Receiver Body", 5.72, UP + 0.6, 0.46, 5.88, UP + 0.74, 0.54, [0.86, 0.84, 0.78, 1], solid=False, rough=0.6)
for i in range(5):
    x = 5.752 + i * 0.024
    led = box(f"Monitor LED {i + 1}", x - 0.006, UP + 0.705, 0.540, x + 0.006, UP + 0.717, 0.546,
              [0.05, 0.05, 0.04, 1], solid=False, rough=0.3, tags=["monitor_led"])
kit = marker("Comfort Kit", 4.75, 1.35, 9.22, ["comfort_kit", "interactable"])   # on the fridge door shelf
next(e for e in entities if e["uuid"] == kit)["components"]["Script"] = {
    "script": "scripts/comfort_kit.luau", "enabled": True, "properties": {}}
marker("Lorraine's Note", 1.7, UP + 1.2, 4.14, ["note", "interactable"], props=None)
sweet = marker("Sweetheart", 0, -50, 0, ["sweetheart"], "scripts/sweetheart.luau")
# Its body: drawn only in reflections (render layer reflection_only, ADR-0282). The main camera
# never shows it until the SWEETHEART ending switches the layer to "all". A tall, narrow,
# slightly stooped figure: no detail, the shape of someone standing too close behind you.
SKIN = [0.30, 0.27, 0.25, 1]
def figure_part(name, prim, pos, scale):
    r = renderer(SKIN, None, 0.95, shadows=False, lightmapped=False)  # no shadow to give it away
    r["primitive"] = prim
    r["layer"] = "reflection_only"
    return ent(name, {"MeshRenderer": r}, pos, scale=scale, parent=sweet, tags=["sweetheart_body"])
# The body is tools/make_sweetheart.py's mesh (2.06 m, a long coat, no face). Origin at the feet.
body = figure_part("Sweetheart Body", "cube", (0, 0, 0), (1, 1, 1))
for e in entities:
    if e["uuid"] == body:
        mr = e["components"]["MeshRenderer"]
        del mr["primitive"]
        mr["mesh"] = asset_uuid("models/sweetheart.glb")
        mr["mesh_index"] = 0
        mr["base_color"] = [0.11, 0.10, 0.10, 1]   # dark wool, and the cap the same: no face to light

# --- director, player, camera
ent("Night", {"Script": {"script": "scripts/night.luau", "enabled": True, "properties": {}}}, (0, 0, 0))
ent("Director", {"Script": {"script": "scripts/director.luau", "enabled": True, "properties": {}}}, (0, 0, 0))
player = ent("Paul", {
    "CharacterController": {"radius": 0.23, "height": 1.80, "max_slope": 40, "step_height": 0.22,
                            "gravity_scale": 1, "mass": 82, "push_force": 60, "air_control": 0.0,
                            "layer": PAUL_LAYER, "mask": 65535},
    "Script": {"script": "scripts/paul.luau", "enabled": True, "properties": {}},
}, (6.0, UP + 0.02, 2.6), rot=quat_y(180), tags=["player"])
eyes = ent("Paul's Eyes", {
    "Camera": {"projection": "perspective", "fov_y": 62, "ortho_height": 10, "near": 0.05, "far": 200, "primary": True},
    "AudioListener": {"enabled": True},
    "Script": {"script": "scripts/eyes.luau", "enabled": True, "properties": {}},
}, (0, 1.68, 0), parent=player)  # controller origin is at the feet
# Zuzana's hand mirror (scripts/hand_mirror.luau, GAME_DESIGN.md section 18): a child of the eyes,
# below the view until raised. Its glass faces back at the eye, tilted so the reflection is the
# room behind his left shoulder: the normal bisects the line to the eye and the line over the
# shoulder (about (-0.33, 0.05, 0.94) in eye space; +Z is behind him).
def quat_mul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return [aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz]
def quat_x(deg):
    r = math.radians(deg) / 2
    return [math.sin(r), 0, 0, math.cos(r)]
_m = (-0.21, -0.09, -0.44)
_e = [-c for c in _m]; _el = math.sqrt(sum(c * c for c in _e)); _e = [c / _el for c in _e]
_b = (-0.33, 0.05, 0.94); _bl = math.sqrt(sum(c * c for c in _b)); _b = [c / _bl for c in _b]
_n = [a + b for a, b in zip(_e, _b)]; _nl = math.sqrt(sum(c * c for c in _n)); _n = [c / _nl for c in _n]
_yaw = math.degrees(math.atan2(_n[0], _n[2]))
_pitch = -math.degrees(math.asin(_n[1]))      # Rx(t) takes +Z to (0, -sin t, cos t)
hand_mirror = ent("Hand Mirror", {
    "Mirror": {"size": [0.10, 0.13], "tint": [0.90, 0.88, 0.84, 1], "reflectance": 0.8, "haze": 0.1,
               "fallback_color": [0.02, 0.02, 0.022, 1], "planar_reflection": True, "visible": False},
    "Script": {"script": "scripts/hand_mirror.luau", "enabled": True, "properties": {}},
}, (-0.20, -0.48, -0.24), rot=quat_mul(quat_y(_yaw), quat_x(_pitch)), parent=eyes,
    tags=["mirror", "hand_mirror", "covered"])
_hb = renderer([0.32, 0.20, 0.10, 1], None, 0.35, shadows=False, lightmapped=False)   # tortoiseshell
_hb["visible"] = False
ent("Hand Mirror Back", {"MeshRenderer": _hb}, (0, 0, -0.006), scale=(0.12, 0.15, 0.008), parent=hand_mirror)
# The flashlight is in Paul's right hand (research/16 R16-7, D-82). "Flashlight" is the torch's own
# frame: its origin is the lens, the beam runs down -z and flashlight.luau swings it with the view's
# pitch (a hand lags the eyes). The Eveready mesh (tools/make_props.py) hangs under it; the spot sits
# just ahead of the lens so the barrel never shadows its own beam. "Torch Grip" is where the right
# hand must be: both of Paul's rigs carry a two-bone IKConstraint on Hand.R aimed at it with
# match_rotation, so the hand turns with the torch, tremor and all.
TORCH_GRIP = (0.0, 0.0, 0.150)            # the socket (grip centre) on the barrel, behind the lens
torch = ent("Flashlight", {"Script": {"script": "scripts/flashlight.luau", "enabled": True, "properties": {}}},
            (0.21, 1.68 - 0.43, -0.37), parent=player, tags=["torch"])
ent("Torch Beam", {"Light": {"type": "spot", "color": kelvin_rgb(2900) + [1], "intensity": 0, "range": 12,
                             "shadows": True, "radius": 0.01, "inner_angle_degrees": 8, "outer_angle_degrees": 22}},
    (0, 0, -0.012), parent=torch, tags=["torch_beam"])
TORCH_GLB = "models/eveready_torch.glb"
for _i, (_nm, _col, _rough, _metal) in enumerate((
        ("Barrel", [0.035, 0.034, 0.033, 1], 0.55, 0.0),      # black moulded plastic, hand-worn
        ("Bezel", [0.80, 0.78, 0.74, 1], 0.28, 1.0),          # bright plated ring, scuffed
        ("Lens", [0.86, 0.85, 0.80, 1], 0.05, 0.0),
        ("Switch", [0.62, 0.50, 0.12, 1], 0.5, 0.0))):         # the yellow slide
    ent(f"Torch {_nm}", {"MeshRenderer": {"mesh": asset_uuid(TORCH_GLB), "mesh_index": _i, "base_color": _col,
                                          "metallic": _metal, "roughness": _rough, "cast_shadows": False,
                                          "visible": True, "lightmapped": False}},
        parent=torch, tags=["torch_mesh"])


def _qmat(q):
    x, y, z, w = q
    return [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]


def _matq(m):
    t = m[0][0] + m[1][1] + m[2][2]
    if t > 0:
        s = math.sqrt(t + 1) * 2
        return [(m[2][1] - m[1][2]) / s, (m[0][2] - m[2][0]) / s, (m[1][0] - m[0][1]) / s, s / 4]
    i = max(range(3), key=lambda k: m[k][k])
    j, k = (i + 1) % 3, (i + 2) % 3
    s = math.sqrt(1 + m[i][i] - m[j][j] - m[k][k]) * 2
    q = [0, 0, 0, 0]
    q[i] = s / 4
    q[j] = (m[j][i] + m[i][j]) / s
    q[k] = (m[k][i] + m[i][k]) / s
    q[3] = (m[k][j] - m[j][k]) / s
    return q


def _norm(v):
    l = math.sqrt(sum(c * c for c in v))
    return [c / l for c in v]


def _cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def torch_grip_pose():
    """The right hand's frame in the torch's frame. VICTUS Socket.Hand.R is the grip centre (+Y
    along the fingers, +Z out of the palm, +X towards the thumb and index side). A power grip lays
    the barrel diagonally across the palm (pinky end near the wrist), so the beam runs GRIP_ANGLE
    from socket +X towards +Y; the metacarpals point down and in, the thumb rides on top."""
    a = math.radians(35)
    f = [0, 0, -1]
    h = _norm([-0.55, -0.83, 0])                  # metacarpal direction, square to the barrel
    X = [math.cos(a) * fc - math.sin(a) * hc for fc, hc in zip(f, h)]
    Y = [math.sin(a) * fc + math.cos(a) * hc for fc, hc in zip(f, h)]
    Z = _cross(X, Y)
    sock = [[X[r], Y[r], Z[r]] for r in range(3)]          # socket axes as columns, torch frame
    g = glb_json(PAUL_GLB)
    sn = next(n for n in g["nodes"] if n.get("name") == "Socket.Hand.R")
    sl = _qmat(sn["rotation"])                              # socket in hand
    hand = [[sum(sock[r][k] * sl[c][k] for k in range(3)) for c in range(3)] for r in range(3)]  # sock * sl^T
    t = sn["translation"]
    pos = [TORCH_GRIP[r] - sum(hand[r][k] * t[k] for k in range(3)) for r in range(3)]
    return pos, _matq(hand)



# --- HUD: no UI except a 2 px interaction dot and optional subtitles (GAME_DESIGN.md pillar 5)
hud = ent("HUD", {"Script": {"script": "scripts/hud.luau", "enabled": True, "properties": {}},
                  "UiCanvas": {"visible": True, "scale_mode": "scale_with_screen", "reference_size": [1280, 720],
                               "match": 1, "sort_order": 0, "keyboard_navigation": False, "blocks_input": False}})
# Eyelids: full-screen black, faded in when Paul falls asleep (the Hag sequence, scripts/paralysis.luau).
ent("Eyelids", {"UiPanel": {"color": [0, 0, 0, 1], "corner_radius": 0, "border_color": [0, 0, 0, 0], "border_width": 0},
                "UiRect": {"anchor_min": [0, 0], "anchor_max": [1, 1], "pivot": [0.5, 0.5], "position": [0, 0],
                           "size": [0, 0], "visible": False, "opacity": 0, "clip_children": False}}, parent=hud)
ent("Dot", {"UiPanel": {"color": [0.9, 0.88, 0.82, 0.55], "corner_radius": 2, "border_color": [0, 0, 0, 0], "border_width": 0},
            "UiRect": {"anchor_min": [0.5, 0.5], "anchor_max": [0.5, 0.5], "pivot": [0.5, 0.5], "position": [0, 0],
                       "size": [4, 4], "visible": False, "opacity": 1, "clip_children": False}}, parent=hud)
# UI space is +y down from the top-left (VICTUS gameui.hpp): anchored to the bottom edge, 48 px up.
ent("Subtitle", {"UiRect": {"anchor_min": [0.5, 1], "anchor_max": [0.5, 1], "pivot": [0.5, 1], "position": [0, -48],
                            "size": [1000, 80], "visible": False, "opacity": 1, "clip_children": False},
                 "UiText": {"text": "", "key": "", "font_size": 26, "color": [0.92, 0.9, 0.85, 1], "align": "center",
                            "vertical_align": "bottom", "wrap": True, "bold": False, "shadow_color": [0, 0, 0, 0.8],
                            "shadow_offset": [0, 2], "font": "", "rich": False, "direction": "auto"}}, parent=hud)

# --- the storm (scripts/storm.luau + scripts/atmosphere.luau; design/AUDIO_DESIGN.md section 12)
# Rain is six beds, not one: the roof over the upstairs, one per side of the house (heard through
# the glass of that side) and the open street. atmosphere.luau sets each one's level from the
# storm's band and from where Paul is. They start silent and are faded in on the first frame.
for name, clip, x, y, z, mx in (
        ("Rain Roof", "audio/amb/rain_roof.wav", 3.65, UP + CEIL + 0.6, 5.0, 9),
        ("Rain Front", "audio/amb/rain_window.wav", 3.65, 1.6, -0.15, 7),
        ("Rain Back", "audio/amb/rain_window.wav", 3.65, 1.6, D + 0.15, 7),
        ("Rain West", "audio/amb/rain_window.wav", -0.15, UP + 1.4, 5.0, 7),
        ("Rain East", "audio/amb/rain_window.wav", W + 0.15, UP + 1.4, 5.0, 7),
        ("Rain Outside", "audio/amb/rain_open.wav", 3.65, 1.0, -6.0, 30)):
    audio(name, clip, x, y, z, 0.0, max_d=mx, min_d=1.0)
audio("Wind Bed", "audio/amb/wind_bed.wav", 3.65, UP + 3.5, 5.0, 0.0, min_d=4, max_d=40)
audio("Wind Eaves", "audio/amb/wind_eaves.wav", 6.9, UP + CEIL + 0.2, 9.8, 0.0, min_d=1, max_d=10)
audio("Gutter Drip", "audio/amb/gutter_drip.wav", 7.35, 1.9, 9.9, 0.0, min_d=0.5, max_d=8)
# Lightning: the scene's one directional light. At rest it is the storm's faint sky glow (0.02);
# atmosphere.luau strobes it up by 3.5 per unit of flash.
ent("Lightning", {"Light": {"type": "directional", "color": [0.78, 0.84, 1.0, 1], "intensity": 0.02,
                            "range": 10, "shadows": True}}, (0, 30, 0), rot=quat_mul(quat_y(35), quat_x(-62)))
ent("Atmosphere", {"Script": {"script": "scripts/atmosphere.luau", "enabled": True, "properties": {}}}, (0, 0, 0))

# --- directed sequences: the opening take and the endings (scripts/opening.luau, epilogue.luau)
ent("Opening", {"Script": {"script": "scripts/opening.luau", "enabled": True, "properties": {}}}, (0, 0, 0))
ent("Epilogue", {"Script": {"script": "scripts/epilogue.luau", "enabled": True, "properties": {}}}, (0, 0, 0))
ent("Beats", {"Script": {"script": "scripts/beats.luau", "enabled": True, "properties": {}}}, (0, 0, 0))

# --- the night's objects that had no behaviour until the overhaul
def scripted(eid, script, props=None):
    next(e for e in entities if e["uuid"] == eid)["components"]["Script"] = {
        "script": script, "enabled": True, "properties": props or {}}
def find(name):
    return next(e for e in entities if e["name"] == name)
for name, script in (("Wall Phone", "scripts/telephone.luau"), ("Answering Machine", "scripts/answering_machine.luau"),
                     ("Fuse Box", "scripts/fuse_box.luau"), ("Oxygen Cylinder Cart", "scripts/oxygen.luau"),
                     ("Claw-foot Tub", "scripts/tub.luau")):
    scripted(find(name)["uuid"], script)
# The cylinder's hiss at 2 L/min, played by oxygen.luau when the valve is open.
find("Oxygen Cylinder Cart")["components"]["AudioSource"] = {
    "clip": "audio/sfx/o2_hiss.wav", "bus": "sfx", "volume": 0.18, "pitch": 1, "loop": True, "play_on_start": False,
    "stream": False, "spatial": True, "attenuation": "inverse", "min_distance": 0.3, "max_distance": 4, "rolloff": 1,
    "priority": 120, "occlusion": True, "occlusion_radius": 0.2}
led = box("Machine LED", 2.42, 0.97, 9.52, 2.432, 0.976, 9.532, [0.25, 0.02, 0.02, 1], solid=False, rough=0.3)
next(e for e in entities if e["uuid"] == led)["parent"] = find("Answering Machine")["uuid"]
# A child keeps its world box: re-express it in the machine's local space (unit-box scale).
_m = find("Answering Machine")["components"]["Transform"]; _l = find("Machine LED")["components"]["Transform"]
_l["position"] = [(_l["position"][i] - _m["position"][i]) / _m["scale"][i] for i in range(3)]
_l["scale"] = [_l["scale"][i] / _m["scale"][i] for i in range(3)]
box("Folgers Can", 0.41, CELLAR + 1.1, 8.1, 0.55, CELLAR + 1.26, 8.24, [0.55, 0.12, 0.08, 1], "metal", solid=False,
    rough=0.4, tags=["interactable", "fuse_can"])
# (fuse_box.luau answers Interact on the can by name)
box("Dressing Supplies", 2.6, UP + 1.02, 5.5, 2.9, UP + 1.12, 5.75, [0.86, 0.86, 0.82, 1], solid=False,
    tags=["interactable", "dressing"])
# The tub's water (hidden until it runs) and the bracelet on the mat.
box("Tub Water", 0.18, UP + 0.44, 8.28, 0.77, UP + 0.45, 9.82, [0.55, 0.6, 0.62, 1], solid=False, rough=0.02)
find("Tub Water")["components"]["AudioSource"] = {
    "clip": "audio/sfx/tap_running.wav", "bus": "sfx", "volume": 0.5, "pitch": 1, "loop": True, "play_on_start": False,
    "stream": False, "spatial": True, "attenuation": "inverse", "min_distance": 0.5, "max_distance": 9, "rolloff": 1,
    "priority": 150, "occlusion": True, "occlusion_radius": 0.2}
# The bathroom tap, left running by no one (house_memory.luau, GAME_DESIGN section 19).
audio("Bathroom Tap Water", "audio/sfx/tap_running.wav", 1.9, UP + 0.95, 9.8, volume=0.3, bus="sfx",
      max_d=10, start=False)
box("Hospital Bracelet", 1.0, UP + 0.005, 8.9, 1.09, UP + 0.012, 8.94, [0.9, 0.9, 0.86, 1], solid=False,
    tags=["interactable", "bracelet"])
# Lorraine's notes (scripts/notes.luau): the door note is real paper now, the others wait.
NOTE = [0.93, 0.92, 0.84, 1]
for name, (x0, y0, z0, x1, y1, z1), nid in (
        ("Lorraine's Note", (1.62, UP + 1.10, 4.13, 1.78, UP + 1.30, 4.135), "door"),
        ("Note on the Fridge", (4.65, 1.30, 9.245, 4.80, 1.45, 9.25), "fridge"),
        ("Note on the Nightstand", (1.27, UP + 0.70, 0.92, 1.42, UP + 0.705, 1.03), "nightstand"),   # clear of the alarm clock
        ("Note on the Fuse Box", (7.235, CELLAR + 1.48, 7.05, 7.24, CELLAR + 1.62, 7.18), "fuse_box"),
        # research/08 C13: taped to the corner of the bathroom cabinet glass; by the swabs.
        ("Note on the Medicine Cabinet", (1.62, UP + 1.38, 9.838, 1.74, UP + 1.50, 9.843), "lamps"),
        ("Note by the Swabs", (1.55, UP + 0.70, 0.62, 1.68, UP + 0.705, 0.72), "mouth")):
    entities[:] = [e for e in entities if e["name"] != name]
    nb = box(name, x0, y0, z0, x1, y1, z1, NOTE, solid=False, rough=0.95, tags=["note", "interactable"])
    scripted(nb, "scripts/notes.luau", {"id": nid})
# 1943: the girl, her candle, her mother's mirror (scripts/cellar_1943.luau); the fallback mirror.
marker("1943", 6.7, -1.0, 7.0, ["scene_1943"], "scripts/cellar_1943.luau")
ymr = renderer([0.20, 0.16, 0.13, 1], None, 0.95, shadows=True, lightmapped=False)   # dark wool coat
del ymr["primitive"]
ymr["mesh"] = asset_uuid("models/young_mary.glb")
ymr["mesh_index"] = 0
ym = ent("Young Mary", {"MeshRenderer": ymr}, (0, -50, 0), tags=["young_mary"])
ent("Young Mary Mirror", {"Mirror": {"size": [0.09, 0.09], "tint": [0.9, 0.88, 0.82, 1], "reflectance": 0.85,
                                    "haze": 0.12, "fallback_color": [0.03, 0.02, 0.01, 1], "planar_reflection": True,
                                    "visible": True}}, (0.135, 1.465, -0.012), rot=quat_y(180), parent=ym,
    tags=["mirror", "young_mary_mirror"])
ent("Candle 1943", {"Light": {"type": "point", "color": kelvin_rgb(1850) + [1], "intensity": 0, "range": 5,
                              "shadows": True, "radius": 0.02}}, (0, -50, 0))
box("Hand Mirror On Bed", 0.62, BED_TOP + 0.105, 2.05, 0.74, BED_TOP + 0.112, 2.2, [0.32, 0.20, 0.10, 1], solid=False,
    rough=0.3, tags=["hand_mirror_bed"])
# Paul's body (tools/make_paul.py, R16-7): a MakeHuman man on the engine skeleton, skinned and
# driven by anim/paul.vanim from scripts/paul.lua. Two copies of the rig: "Paul Body" is the whole
# man, head and all, drawn only into mirrors (paul.luau turns this pivot for the reflection's lag);
# "Paul FP Body" is hands, shirt, jeans and boots without the head (a flannel cap closes the
# neckline), drawn only by his own eyes and set a little behind the camera so looking down shows
# the chest and boots. Neither casts a shadow: the shadow on the stairs that is not quite his stays a scare.
PAUL_GLB = "models/paul.glb"
PAUL_FACING = 180   # MakeHuman faces +Z; VICTUS forward is -Z
PAUL_FP_BACK = 0.24  # metres behind the eyes: looking down shows the shirt front and the boots


def glb_json(rel):
    with open(os.path.join(ROOT, "game", "assets", rel), "rb") as f:
        data = f.read()
    n = struct.unpack_from("<I", data, 12)[0]
    return json.loads(data[20:20 + n])


def skinned_rig(name, rel, parent, pos, rot, parts, layer, tags=None, joints=None):
    """Animator entity plus one entity per glTF node, like the template's characters. joints: extra
    components by node name (the IK on Hand.R)."""
    joints = joints or {}
    g = glb_json(rel)
    model = asset_uuid(rel)
    root = ent(name, {"Animator": {"model": model, "clip_source": None, "clip": "Idle",
                                   "controller": "anim/paul.vanim", "playing": True, "loop": True,
                                   "speed": 1, "crossfade": 0.2, "time": 0, "apply_root_motion": False,
                                   "detail_lod_tier": 2, "detail_fade": 0.3},
                       # The right hand closes round the torch (D-82); the left hangs relaxed.
                       "HandPose": {"enabled": True, "left": "relaxed", "right": "grip", "left_weight": 1,
                                    "right_weight": 1, "transition": 0.15, "thumb": 0, "index": 0, "middle": 0,
                                    "ring": 0, "pinky": 0, "spread": 0}},
               pos, rot=rot, parent=parent, tags=tags)
    flat = []  # (mesh index, primitive index) in flattened order
    for mi, m in enumerate(g["meshes"]):
        flat += [mi] * len(m["primitives"])

    def node(i, par):
        n = g["nodes"][i]
        e = ent(n.get("name", f"node{i}"), dict(joints.get(n.get("name"), {})), tuple(n.get("translation", (0, 0, 0))),
                rot=list(n.get("rotation", (0, 0, 0, 1))), scale=tuple(n.get("scale", (1, 1, 1))), parent=par)
        if "mesh" in n:
            for fi, mi in enumerate(flat):
                if mi != n["mesh"] or fi not in parts:
                    continue
                mr = {"mesh": model, "mesh_index": fi, "base_color": [1, 1, 1, 1], "metallic": 0,
                      "roughness": 0.5, "cast_shadows": False, "visible": True, "layer": layer}
                ent(f"{n['name']}[{fi}]", {"MeshRenderer": mr,
                                           "SkinnedMesh": {"skeleton": root, "skin": n.get("skin", 0),
                                                           "method": "linear"}}, parent=e)
        for c in n.get("children", []):
            node(c, e)

    for i in g["scenes"][g.get("scene", 0)]["nodes"]:
        node(i, root)
    return root


_gp, _gq = torch_grip_pose()
torch_grip = ent("Torch Grip", {}, tuple(_gp), rot=_gq, parent=torch)
# The elbow bends out, down and back, as an arm does holding a torch at the chest.
elbow_pole = ent("Paul Elbow Pole", {}, (0.55, 0.85, 0.35), parent=player)
TORCH_IK = {"Hand.R": {"IKConstraint": {
    "solver": "two_bone", "enabled": True, "weight": 1, "target": torch_grip, "target_position": [0, 0, 0],
    "pole": elbow_pole, "match_rotation": True, "chain_length": 2, "iterations": 10, "tolerance": 0.001,
    "max_extension": 0.995, "aim_axis": [0, 0, 1], "max_angle": 90, "max_bend": 180}}}
pbody = ent("Paul Body", {}, (0, 0, 0), parent=player, tags=["paul_body"])
# The Strange Face (scripts/reflection_face.luau): at the end the reflection's head turns to look behind
# itself. Only this copy has the constraint, off until the script gives it a target.
HEAD_TURN = {"Head": {"IKConstraint": {
    "solver": "look_at", "enabled": False, "weight": 0, "target": None, "target_position": [0, 0, 0],
    "pole": None, "match_rotation": False, "chain_length": 1, "iterations": 1, "tolerance": 0.001,
    "max_extension": 0.995, "aim_axis": [0, 0, 1], "max_angle": 75, "max_bend": 180}}}
# R16-7: his feet on the ground he stands on (VICTUS foot placement, ADR-0163). On the stairs the
# headless body stands 24 cm behind his eyes, over the next tread: the probes find that tread and the
# legs bend to it instead of the boots sinking in. The capsule is on PAUL_LAYER, outside the mask.
LEG_IK = {"IKConstraint": {
    "solver": "two_bone", "enabled": True, "weight": 1, "target": None, "target_position": [0, 0, 0],
    "pole": None, "match_rotation": False, "chain_length": 2, "iterations": 10, "tolerance": 0.001,
    "max_extension": 0.995, "aim_axis": [0, 0, 1], "max_angle": 90, "max_bend": 180},
    "FootContact": {"enabled": True, "lock": True}}
FEET = {"Foot.L": LEG_IK, "Foot.R": LEG_IK}


def plant_feet(root):
    hips = next(e["uuid"] for e in entities if e["name"] == "Hips" and ancestor(e, root))
    find_uuid(root)["components"]["FootPlacement"] = {
        "enabled": True, "pelvis": hips, "probe_up": 0.45, "probe_down": 0.45, "max_pelvis_drop": 0.25,
        "smoothing": 12, "align_to_ground": True, "max_slope": 40, "lock_feet": True, "lock_speed": 0.3,
        "lock_height": 0.12, "release_distance": 0.25, "mask": 65535 & ~(1 << PAUL_LAYER)}


def find_uuid(u):
    return next(e for e in entities if e["uuid"] == u)


def ancestor(e, root):
    while e.get("parent"):
        if e["parent"] == root:
            return True
        e = find_uuid(e["parent"])
    return False


prig = skinned_rig("Paul Rig", PAUL_GLB, pbody, (0, 0, 0), quat_y(PAUL_FACING), range(6), "reflection_only",
                   tags=["paul_rig"], joints={**TORCH_IK, **HEAD_TURN, **FEET})
plant_feet(prig)
scripted(prig, "scripts/reflection_face.luau")
fpbody = ent("Paul FP Body", {}, (0, 0, PAUL_FP_BACK), parent=player, tags=["paul_fp_body"])
plant_feet(skinned_rig("Paul FP Rig", PAUL_GLB, fpbody, (0, 0, 0), quat_y(PAUL_FACING), range(2, 7), "main_only",
                       tags=["paul_rig"], joints={**TORCH_IK, **FEET}))

# --- HUD additions: the fade and the title cards (scripts/ui_fx.luau)
ent("Fade", {"UiPanel": {"color": [0, 0, 0, 1], "corner_radius": 0, "border_color": [0, 0, 0, 0], "border_width": 0},
             "UiRect": {"anchor_min": [0, 0], "anchor_max": [1, 1], "pivot": [0.5, 0.5], "position": [0, 0],
                        "size": [0, 0], "visible": True, "opacity": 1, "clip_children": False}}, parent=hud)
for name, y, size, col in (("Card Title", -20, 44, [0.86, 0.84, 0.78, 1]), ("Card Sub", 52, 20, [0.62, 0.60, 0.56, 1])):
    ent(name, {"UiRect": {"anchor_min": [0.5, 0.5], "anchor_max": [0.5, 0.5], "pivot": [0.5, 0.5], "position": [0, y],
                          "size": [1100, 120], "visible": False, "opacity": 0, "clip_children": False},
               "UiText": {"text": "", "key": "", "font_size": size, "color": col, "align": "center",
                          "vertical_align": "middle", "wrap": True, "bold": False, "shadow_color": [0, 0, 0, 0],
                          "shadow_offset": [0, 0], "font": "", "rich": False, "direction": "auto"}}, parent=hud)

# --- before the night (scripts/boot.luau): the content warning and the settings, over black.
# Drawn after the fade so it is on top; boot.luau shows it on the first frame.
ent("Boot Panel", {"UiPanel": {"color": [0, 0, 0, 1], "corner_radius": 0, "border_color": [0, 0, 0, 0], "border_width": 0},
                   "UiRect": {"anchor_min": [0, 0], "anchor_max": [1, 1], "pivot": [0.5, 0.5], "position": [0, 0],
                              "size": [0, 0], "visible": False, "opacity": 1, "clip_children": False},
                   "Script": {"script": "scripts/boot.luau", "enabled": True, "properties": {}}}, parent=hud)
def boot_text(name, y, size, col, h, text="", w=1000):
    ent(name, {"UiRect": {"anchor_min": [0.5, 0.5], "anchor_max": [0.5, 0.5], "pivot": [0.5, 0.5], "position": [0, y],
                          "size": [w, h], "visible": False, "opacity": 1, "clip_children": False},
               "UiText": {"text": text, "key": "", "font_size": size, "color": col, "align": "center",
                          "vertical_align": "middle", "wrap": True, "bold": False, "shadow_color": [0, 0, 0, 0],
                          "shadow_offset": [0, 0], "font": "", "rich": False, "direction": "auto"}}, parent=hud)
# Under the credits (epilogue.luau, GAME_DESIGN section 16): where to find help.
boot_text("Credits Resources", 250, 17, [0.58, 0.56, 0.52, 1], 70,
          "If you are caring for someone who is dying, or grieving someone: caringinfo.org\n"
          "If you need someone to talk to tonight, wherever you are: findahelpline.com", w=1000)
# The pause screen (hud.luau): the frozen house under a veil.
ent("Pause Panel", {"UiPanel": {"color": [0, 0, 0, 1], "corner_radius": 0, "border_color": [0, 0, 0, 0], "border_width": 0},
                    "UiRect": {"anchor_min": [0, 0], "anchor_max": [1, 1], "pivot": [0.5, 0.5], "position": [0, 0],
                               "size": [0, 0], "visible": False, "opacity": 0.6, "clip_children": False}}, parent=hud)
boot_text("Pause Title", -190, 40, [0.86, 0.84, 0.78, 1], 60, "Paused")
boot_text("Pause Controls", 0, 19, [0.80, 0.78, 0.73, 1], 260, w=1100)   # hud.luau fills it in
boot_text("Pause Hint", 190, 18, [0.62, 0.60, 0.56, 1], 60, w=900)
boot_text("Boot Title", -270, 40, [0.86, 0.84, 0.78, 1], 60, "MARY")
boot_text("Boot Warning", -180, 19, [0.70, 0.68, 0.64, 1], 100)
for i, y in enumerate((-96, -58, -20, 18, 56, 116), 1):      # boot.luau Boot.ROW_Y
    boot_text("Boot Row %d" % i, y, 24, [0.55, 0.53, 0.50, 1], 34, w=900)
boot_text("Boot Say", 180, 18, [0.62, 0.60, 0.56, 1], 70, w=900)
boot_text("Boot Hint", 300, 16, [0.45, 0.44, 0.41, 1], 30,
          "Up and down to choose.  Interact (E, or the left face button) to change or begin.  On a phone, tap a row, then tap it again.")

# --- the title screen, the options screen and the toy (scripts/menu.luau, scripts/toy.luau),
# drawn by boot.luau over the Boot Panel's black. Rows are 40 px apart (boot.luau Boot.TITLE_Y,
# Boot.OPT_Y), tappable.
for i, y in enumerate((-40, 0, 40, 80, 120), 1):              # boot.luau Boot.TITLE_Y
    boot_text("Title Row %d" % i, y, 26, [0.55, 0.53, 0.50, 1], 36, w=900)
boot_text("Title Say", 210, 18, [0.62, 0.60, 0.56, 1], 60, w=900)
boot_text("Opt Title", -280, 30, [0.86, 0.84, 0.78, 1], 44, "Options")
boot_text("Opt Tabs", -220, 22, [0.75, 0.73, 0.69, 1], 34, w=1000)
for i in range(1, 9):                                         # boot.luau Boot.OPT_Y
    boot_text("Opt Row %d" % i, -170 + 40 * (i - 1), 22, [0.55, 0.53, 0.50, 1], 34, w=900)
boot_text("Opt Say", 190, 18, [0.62, 0.60, 0.56, 1], 60, w=900)
# The toy: a dark disc and four lights in a ring (up, right, down, left), 1978 plastic colours.
ent("Toy Body", {"UiPanel": {"color": [0.045, 0.043, 0.04, 1], "corner_radius": 190, "border_color": [0.12, 0.115, 0.11, 1],
                             "border_width": 3},
                 "UiRect": {"anchor_min": [0.5, 0.5], "anchor_max": [0.5, 0.5], "pivot": [0.5, 0.5], "position": [0, -40],
                            "size": [380, 380], "visible": False, "opacity": 1, "clip_children": False}}, parent=hud)
for i, (x, y) in enumerate(((0, -135), (135, 0), (0, 135), (-135, 0)), 1):   # toy.luau light n
    ent("Toy Light %d" % i, {"UiPanel": {"color": [0.2, 0.2, 0.2, 1], "corner_radius": 18, "border_color": [0, 0, 0, 0.6],
                                         "border_width": 2},
                             "UiRect": {"anchor_min": [0.5, 0.5], "anchor_max": [0.5, 0.5], "pivot": [0.5, 0.5],
                                        "position": [x, y - 40], "size": [104, 104], "visible": False, "opacity": 1,
                                        "clip_children": False}}, parent=hud)
boot_text("Toy Caption", 200, 22, [0.75, 0.73, 0.69, 1], 34, w=900)
boot_text("Toy Tape", 240, 16, [0.62, 0.60, 0.56, 1], 26, w=900)
boot_text("Menu Credits", -40, 17, [0.70, 0.68, 0.64, 1], 460, w=1000)
boot_text("Menu Hint", 300, 16, [0.45, 0.44, 0.41, 1], 30, w=1100)

# --- environment: a night in an ice storm
env = {
    "sky_zenith": [0.004, 0.005, 0.008, 1], "sky_horizon": [0.03, 0.02, 0.012, 1],
    "ground": [0.01, 0.01, 0.01, 1], "ambient_intensity": 0.015, "draw_sky": True,
    "clear_color": [0.005, 0.005, 0.007, 1], "tonemapper": "aces", "exposure": 1.6,
    "exposure_compensation": -0.7, "auto_exposure": True, "auto_exposure_min_ev": -3, "auto_exposure_max_ev": 2,
    # White balance (VICTUS ADR-0403): the camera is balanced for 3300 K, as a film crew shoots
    # tungsten interiors, so 2700 K bulbs read warm-but-white and the window light reads blue
    # (research/16, R16-1). Saturation returns towards neutral now the orange cast is gone.
    "white_balance": 3300, "white_balance_tint": 0.0,
    "saturation": 0.95, "contrast": 1.05, "vignette": 0.35, "lens_distortion": 0, "chromatic_aberration": 0.002,
    "film_grain": 0.06, "bloom_intensity": 0.05, "bloom_threshold": 1, "ao_intensity": 1.2, "ao_radius": 0.5,
    "contact_shadow_length": 0.3, "contact_shadow_thickness": 0.25, "shadow_distance": 25,
    "fog": "exponential_squared", "fog_color": [0.04, 0.03, 0.02, 1], "fog_start": 2, "fog_end": 80,
    "fog_density": 0.03, "fog_max_opacity": 0.9, "fog_from_sky": False,
    # Bounce light baked by tools/bake_house.py (re-run it after any change to the house);
    # scripts/bounce.luau swaps it for the bake that matches the lamps that are lit.
    "lightmap": "lighting/night.vlightmap",
    # Dust in the lamp light (research/16 R16-9, research/17 §5 item 7): a thin, even volumetric
    # haze lit by the point and spot lights, broken into slow drifting patches; the FogVolumes
    # below thicken it where a nursed-in room has stale air. The exp² fog above stays for distance.
    "volumetric_fog": True, "volumetric_density": 0.01, "volumetric_height": 0, "volumetric_falloff": 0,
    "volumetric_albedo": [0.9, 0.85, 0.78, 1], "volumetric_anisotropy": 0.55, "volumetric_distance": 24,
    "volumetric_sun": 1.0, "volumetric_ambient": 0.4, "volumetric_local_lights": 1.0,
    "volumetric_temporal": 0.9, "volumetric_noise": 0.6, "volumetric_noise_scale": 0.6,
    "volumetric_wind": [0.025, 0.008, 0.012],
}
ent("Environment", {"Environment": env, "Script": {"script": "scripts/bounce.luau", "enabled": True, "properties": {}}},
    (0, 0, 0))

# Stale air: a box of thicker dust per lived-in room (centre, size, density). Eight at most are
# drawn, nearest the camera first.
DUST = [
    ("Dust Mary's Room", (1.5, UP + 1.25, 2.1), (3.0, 2.5, 4.2), 0.14),
    ("Dust Front Room", (1.5, 1.25, 2.5), (3.0, 2.5, 5.0), 0.08),
    ("Dust Kitchen", (3.65, 1.25, 7.5), (7.3, 2.5, 5.0), 0.08),
    ("Dust Paul's Room", (5.65, UP + 1.25, 2.1), (3.3, 2.5, 4.2), 0.06),
    ("Dust Cellar", (3.65, -1.1, 5.0), (7.3, 2.1, 10.0), 0.2)]
for _nm, _c, _sz, _d in DUST:
    ent(_nm, {"FogVolume": {"size": list(_sz), "density": _d, "albedo": [0.9, 0.84, 0.75, 1],
                            "edge_fade": 0.15, "visible": True}}, _c)

# --- furniture: photoscanned CC0 models (Poly Haven) where the greybox had boxes. The box keeps
# its collider and stops drawing; the model is fitted inside it (uniform scale, standing on its
# floor, turned to face the room). glTF nodes become child entities, as instantiate_model does.
LIB = os.path.join(ROOT, "game", "assets", "library")


def _gltf_nodes(rel):
    """(nodes, first cooked mesh index per glTF mesh, local bounds min/max) of a library glTF."""
    import numpy as np
    g = json.load(open(os.path.join(LIB, rel)))
    first, k = [], 0
    for m in g["meshes"]:
        first.append(k)
        k += len(m["primitives"])

    def mat(n):
        t = np.array(n.get("translation", [0, 0, 0]), float)
        x, y, z, w = n.get("rotation", [0, 0, 0, 1])
        r = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                      [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                      [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        M = np.eye(4)
        M[:3, :3] = r * np.array(n.get("scale", [1, 1, 1]), float)
        M[:3, 3] = t
        return M
    lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    parent = {c: i for i, n in enumerate(g["nodes"]) for c in n.get("children", [])}

    def world(i):
        M = mat(g["nodes"][i])
        while i in parent:
            i = parent[i]
            M = mat(g["nodes"][i]) @ M
        return M
    for i, n in enumerate(g["nodes"]):
        if "mesh" not in n:
            continue
        M = world(i)
        for p in g["meshes"][n["mesh"]]["primitives"]:
            a = g["accessors"][p["attributes"]["POSITION"]]
            for cx in (a["min"][0], a["max"][0]):
                for cy in (a["min"][1], a["max"][1]):
                    for cz in (a["min"][2], a["max"][2]):
                        v = M @ np.array([cx, cy, cz, 1.0])
                        lo, hi = np.minimum(lo, v[:3]), np.maximum(hi, v[:3])
    return g, first, parent, lo, hi


def _glass(g, mesh, k):
    """A see-through primitive (glTF alphaMode BLEND: a clock's glass, a lamp chimney). It must
    not cast a shadow, or it darkens what it covers (the kitchen clock's face went black)."""
    m = g["meshes"][mesh]["primitives"][k].get("material")
    return m is not None and g.get("materials", [{}] * (m + 1))[m].get("alphaMode") == "BLEND"


def model_in(name, rel, yaw=0.0, box_name=None, at=None, size=None, fit="all", lightmapped=False, tags=None,
             pivots=()):
    """Put the glTF `rel` (under assets/library) in place of the box `box_name`, or at `at`
    (x, floor y, z) sized `size` (sx, sy, sz). yaw: degrees about Y (0 = the model's own front,
    +z in Poly Haven files, faces +z). fit: 'all' fits inside every box dimension, 'height' or
    'footprint' fit only those. pivots: node names that get a parent "<name> / <node> Pivot" at
    the node's position with no rotation, so a script can turn them about the model's own axes
    (a clock's hands, scripts/clock_hands.luau)."""
    g, first, parent, lo, hi = _gltf_nodes(rel)
    if box_name:
        b = find(box_name)
        t = b["components"]["Transform"]
        (cx, cy, cz), (sx, sy, sz) = t["position"], t["scale"]
        b["components"]["MeshRenderer"]["visible"] = False
        at, size = (cx, cy - sy / 2, cz), (sx, sy, sz)
    ext = hi - lo
    q = abs(round(yaw / 90)) % 2 == 1          # turned a quarter: the footprint swaps
    mx, mz = (ext[2], ext[0]) if q else (ext[0], ext[2])
    fits = {"height": [size[1] / ext[1]], "footprint": [size[0] / mx, size[2] / mz]}
    sc = min(sum(fits.values(), []) if fit == "all" else fits[fit])
    # Root at the box's floor centre; the model's own bounds centred on it.
    centre = (lo + hi) / 2
    r = math.radians(yaw)
    ox, oz = centre[0] * sc, centre[2] * sc
    off = (ox * math.cos(r) + oz * math.sin(r), -ox * math.sin(r) + oz * math.cos(r))
    root = ent(name, {}, (at[0] - off[0], at[1] - lo[1] * sc, at[2] - off[1]), rot=quat_y(yaw),
               scale=(sc, sc, sc), tags=tags)
    model = asset_uuid("library/" + rel)
    made = {}

    def node(i):
        if i in made:
            return made[i]
        n = g["nodes"][i]
        par = node(parent[i]) if i in parent else root
        comps = {}
        prims = len(g["meshes"][n["mesh"]]["primitives"]) if "mesh" in n else 0
        if prims == 1:
            comps["MeshRenderer"] = {"mesh": model, "mesh_index": first[n["mesh"]], "base_color": [1, 1, 1, 1],
                                     "metallic": 0, "roughness": 0.5, "cast_shadows": not _glass(g, n["mesh"], 0), "visible": True,
                                     "lightmapped": lightmapped}
        pos = n.get("translation", (0, 0, 0))
        if n.get("name") in pivots:
            par = ent(f"{name} / {n['name']} Pivot", {}, pos, parent=par)
            pos = (0, 0, 0)
        e = ent(f"{name} / {n.get('name', i)}", comps, pos,
                rot=n.get("rotation", (0, 0, 0, 1)), scale=n.get("scale", (1, 1, 1)), parent=par)
        for k in range(prims if prims > 1 else 0):
            ent(f"{name} / {n.get('name', i)}[{k}]",
                {"MeshRenderer": {"mesh": model, "mesh_index": first[n["mesh"]] + k, "base_color": [1, 1, 1, 1],
                                  "metallic": 0, "roughness": 0.5, "cast_shadows": not _glass(g, n["mesh"], k), "visible": True,
                                  "lightmapped": lightmapped}}, parent=e)
        made[i] = e
        return e
    for i in range(len(g["nodes"])):
        node(i)
    return root


def clock_hands(root, hands):
    """Drive a clock model's hands from the night's clock. hands: {"hour"|"minute"|"second":
    (node name, the angle it was modelled at in degrees clockwise from 12, seen from the front)}.
    Measured from the glTF geometry about the model's +z, which is the dial's normal."""
    props = {}
    for kind, (node, base) in hands.items():
        props[kind + "_node"] = node
        props[kind + "_base"] = base
    r = next(e for e in entities if e["uuid"] == root)
    r["components"]["Script"] = {"script": "scripts/clock_hands.luau", "enabled": True, "properties": props}


# The hospital bed: a rented 1990s home-care bed (Invacare-style), built from parts. The
# greybox box keeps the collider; what you see is a mattress in blue vinyl, a beige enamel steel
# frame, wood-grain laminate head and foot boards, chrome side rails (down on the chair side, up
# on the wall side), and casters.
def hospital_bed():
    b = find("Hospital Bed")
    t = b["components"]["Transform"]
    (cx, cy, cz), (sx, sy, sz) = t["position"], t["scale"]
    b["components"]["MeshRenderer"]["visible"] = False
    x0, x1, y0, z0, z1 = cx - sx / 2, cx + sx / 2, cy - sy / 2, cz - sz / 2, cz + sz / 2
    ENAMEL, CHROME = [0.70, 0.66, 0.58, 1], [0.80, 0.80, 0.82, 1]

    def part(name, prim, pos, scale, color, rough, metal=0.0, mat=None, rot=(0, 0, 0, 1)):
        r = renderer(color, mat, rough, shadows=True, lightmapped=False)
        r["primitive"], r["metallic"] = prim, metal
        return ent(f"Hospital Bed {name}", {"MeshRenderer": r}, pos, rot=rot, scale=scale)
    along_z = [math.sin(math.radians(45)), 0, 0, math.cos(math.radians(45))]   # cylinder Y -> Z
    along_x = [0, 0, math.sin(math.radians(45)), math.cos(math.radians(45))]   # cylinder Y -> X
    L = z1 - z0 - 0.10
    # Mattress: 0.15 m of vinyl over the deck, a little narrower than the frame.
    part("Mattress", "cube", (cx, y0 + 0.585, cz), (sx - 0.06, 0.15, L - 0.04), [0.42, 0.48, 0.52, 1], 0.55)
    part("Deck", "cube", (cx, y0 + 0.495, cz), (sx - 0.04, 0.03, L), ENAMEL, 0.45, 0.6)
    for x in (x0 + 0.03, x1 - 0.03):
        part("Frame Rail", "cube", (x, y0 + 0.46, cz), (0.04, 0.06, L), ENAMEL, 0.45, 0.6)
    part("Under Frame", "cube", (cx, y0 + 0.22, cz), (0.08, 0.06, L - 0.3), ENAMEL, 0.5, 0.6)
    # Head and foot boards: laminate panels in steel tube frames.
    for nm, z, h in (("Headboard", z0 + 0.03, 0.98), ("Footboard", z1 - 0.03, 0.84)):
        part(f"{nm} Panel", "cube", (cx, y0 + 0.35 + (h - 0.35) / 2, z), (sx - 0.10, h - 0.40, 0.025),
             [0.85, 0.66, 0.48, 1], 0.5, mat=HOUSE_UUID.get("wood"))
        for x in (x0 + 0.025, x1 - 0.025):
            part(f"{nm} Post", "cylinder", (x, y0 + h / 2, z), (0.035, h, 0.035), ENAMEL, 0.4, 0.7)
        part(f"{nm} Top Tube", "cylinder", (cx, y0 + h, z), (0.035, sx, 0.035), ENAMEL, 0.4, 0.7, rot=along_x)
    # Side rails: chrome, two bars on posts. Wall side (x0) up; chair side (x1) down.
    for side, x, top in (("W", x0 - 0.01, 0.98), ("E", x1 + 0.01, 0.70)):
        for k, y in enumerate((top - 0.14, top)):
            part(f"Side Rail {side}{k}", "cylinder", (x, y0 + y, cz - 0.2), (0.025, 1.05, 0.025), CHROME, 0.18, 1.0, rot=along_z)
        for dz in (-0.65, 0.25):
            part(f"Side Rail {side} Post", "cylinder", (x, y0 + top - 0.12, cz + dz), (0.022, 0.30, 0.022), CHROME, 0.18, 1.0)
    # Legs and casters.
    for x in (x0 + 0.06, x1 - 0.06):
        for z in (z0 + 0.08, z1 - 0.08):
            part("Leg", "cylinder", (x, y0 + 0.24, z), (0.045, 0.38, 0.045), ENAMEL, 0.45, 0.6)
            part("Caster", "sphere", (x, y0 + 0.04, z), (0.075, 0.075, 0.04), [0.08, 0.08, 0.08, 1], 0.6)
    # The hand crank at the foot (turned down: the motor bed was not covered).
    part("Crank", "cylinder", (cx + 0.2, y0 + 0.30, z1 + 0.06), (0.02, 0.14, 0.02), CHROME, 0.2, 1.0, rot=along_z)


PH = "polyhaven/"
model_in("Nightstand Model", PH + "painted_wooden_nightstand/painted_wooden_nightstand.gltf", 90, "Nightstand")
model_in("Paul's Nightstand Model", PH + "painted_wooden_nightstand/painted_wooden_nightstand.gltf", 180, "Paul's Nightstand")
model_in("Paul's Bed Model", PH + "old_bed_frame/old_bed_frame.gltf", 0, "Paul's Bed", fit="footprint")
model_in("Zenith TV Model", PH + "television_01/Television_01.gltf", 90, "Zenith TV", fit="footprint")
model_in("Kitchen Table Model", PH + "round_wooden_table_01/round_wooden_table_01.gltf", 0, "Kitchen Table", fit="height")
model_in("Walter's Recliner Model", PH + "armchair_01/ArmChair_01.gltf", 180, "Walter's Recliner")
model_in("Recliner Model", PH + "rockingchair_01/Rockingchair_01.gltf", 225, "Recliner")
model_in("Side Table Model", PH + "side_table_01/side_table_01.gltf", 90, "Side Table")


def glb_in(name, rel, box_name, at, color, rough, yaw=0.0, metal=0.0):
    """One of our own lofted meshes (tools/make_props.py, real size, scale 1) in place of the box
    `box_name`, which stays hidden as its collider. at: the mesh origin (footprint centre, floor)."""
    find(box_name)["components"]["MeshRenderer"]["visible"] = False
    return ent(name, {"MeshRenderer": {"mesh": asset_uuid(rel), "mesh_index": 0, "material": None,
                                       "base_color": color, "metallic": metal, "roughness": rough,
                                       "cast_shadows": True, "visible": True, "lightmapped": False}},
               at, rot=quat_y(yaw))


# The bathroom's enamel (research/16 R16-4): the roll-rim tub on four iron claw feet, and the
# pedestal basin under the medicine cabinet. Both were white boxes.
ENAMEL = [0.88, 0.87, 0.82, 1]
glb_in("Claw-foot Tub Model", "models/claw_tub.glb", "Claw-foot Tub", (0.475, UP, 9.05), ENAMEL, 0.12)
for fx in (-1, 1):
    for fz in (-1, 1):
        x, z = 0.475 + fx * 0.24, 9.05 + fz * 0.62
        for part, prim, pos, sc in (("Ball", "sphere", (x + fx * 0.02, UP + 0.035, z + fz * 0.02), (0.07, 0.07, 0.07)),
                                    ("Leg", "cylinder", (x, UP + 0.085, z), (0.05, 0.09, 0.05))):
            ent(f"Claw-foot Tub Foot {part} {fx:+d}{fz:+d}",
                {"MeshRenderer": {**renderer([0.16, 0.15, 0.14, 1], "metal", 0.45, 0.6, lightmapped=False),
                                  "primitive": prim}}, pos, scale=sc)
glb_in("Sink Model", "models/pedestal_sink.glb", "Sink", (1.9, UP, 9.725), ENAMEL, 0.1)
# Paul's room radiator: sixteen cast-iron columns in old silver paint, on its feet.
glb_in("Radiator Model", "models/radiator.glb", "Radiator", (6.1, UP, 5.18), [0.55, 0.53, 0.49, 1], 0.55, metal=0.3)
# The cellar's gravity "octopus" furnace: round cast-iron body, bonnet, six leaders into the joists.
glb_in("Gravity Furnace Model", "models/octopus_furnace.glb", "Gravity Furnace", (3.4, CELLAR, 4.8),
       [0.22, 0.21, 0.2, 1], 0.75, metal=0.4)
# The oxygen cart by her bed: an E cylinder in medical green on a two-wheel steel dolly, a brass
# valve and a chrome regulator with its gauge turned to the room.
OX, OZ = 0.425, 3.125
glb_in("Oxygen Cylinder Model", "models/oxygen_cylinder.glb", "Oxygen Cylinder Cart", (OX, UP + 0.04, OZ),
       [0.16, 0.42, 0.22, 1], 0.35, metal=0.5)


def part(name, prim, pos, sc, color, rough=0.5, metal=0.0, rot=(0, 0, 0, 1)):
    return ent(name, {"MeshRenderer": {**renderer(color, None, rough, metal, lightmapped=False), "primitive": prim}},
               pos, rot=rot, scale=sc)


STEEL, CHROME = [0.08, 0.08, 0.085, 1], [0.75, 0.75, 0.74, 1]
VALVE, DIAL = [0.62, 0.48, 0.24, 1], [0.86, 0.84, 0.78, 1]
ZX = (0, 0, 0.7071, 0.7071)                 # a cylinder laid along x
# The cellar fuse panel (research/16 R16-4; it was a grey cube): a painted steel cabinet with its
# cover door's seam, two hinges, a turn latch, and the service conduit and cable rising to the joists.
FB = find("Fuse Box")["components"]["MeshRenderer"]
FB["base_color"], FB["roughness"], FB["metallic"] = [0.36, 0.37, 0.35, 1], 0.6, 0.55
_fy, _fz = CELLAR + 1.6, 7.175
for nm, pos, sc in (("Top", (7.2385, _fy + 0.188, _fz), (0.003, 0.004, 0.33)),
                    ("Bottom", (7.2385, _fy - 0.188, _fz), (0.003, 0.004, 0.33)),
                    ("Left", (7.2385, _fy, 7.012), (0.003, 0.376, 0.004)),
                    ("Right", (7.2385, _fy, 7.338), (0.003, 0.376, 0.004))):
    part(f"Fuse Box Seam {nm}", "cube", pos, sc, [0.05, 0.05, 0.05, 1], 0.9)
for k, y in enumerate((_fy + 0.13, _fy - 0.13)):
    part(f"Fuse Box Hinge {k + 1}", "cylinder", (7.236, y, 7.344), (0.008, 0.05, 0.008), [0.30, 0.30, 0.29, 1], 0.5, 0.8)
part("Fuse Box Latch", "cube", (7.233, _fy, 7.03), (0.012, 0.05, 0.016), [0.22, 0.22, 0.21, 1], 0.45, 0.85)
part("Fuse Box Conduit", "cylinder", (7.27, (CELLAR + 1.8 + (-JOIST)) / 2, 7.12),
     (0.022, (-JOIST) - (CELLAR + 1.8), 0.022), [0.48, 0.48, 0.46, 1], 0.45, 0.9)
part("Fuse Box Service Cable", "cylinder", (7.265, (CELLAR + 1.8 + (-JOIST)) / 2, 7.27),
     (0.03, (-JOIST) - (CELLAR + 1.8), 0.03), [0.10, 0.09, 0.08, 1], 0.85)
part("Oxygen Cart Base", "cube", (OX, UP + 0.03, OZ), (0.18, 0.02, 0.2), STEEL, 0.6, 0.6)
for dx in (-0.075, 0.075):
    part(f"Oxygen Cart Upright {dx:+.2f}", "cube", (OX + dx, UP + 0.46, OZ + 0.085), (0.014, 0.86, 0.014), STEEL, 0.6, 0.6)
    part(f"Oxygen Cart Wheel {dx:+.2f}", "cylinder", (OX + dx * 1.25, UP + 0.05, OZ + 0.08), (0.10, 0.025, 0.10),
         [0.05, 0.05, 0.05, 1], 0.9, rot=ZX)
part("Oxygen Cart Handle", "cylinder", (OX, UP + 0.89, OZ + 0.085), (0.02, 0.17, 0.02), STEEL, 0.6, 0.6, rot=ZX)
part("Oxygen Cart Strap", "cube", (OX, UP + 0.45, OZ), (0.12, 0.03, 0.12), [0.1, 0.1, 0.1, 1], 0.8)
part("Oxygen Cylinder Valve", "cube", (OX, UP + 0.785, OZ), (0.03, 0.05, 0.03), VALVE, 0.35, 0.9)
part("Oxygen Regulator", "cylinder", (OX + 0.03, UP + 0.79, OZ), (0.055, 0.025, 0.055), CHROME, 0.25, 0.9, rot=ZX)
part("Oxygen Regulator Face", "cylinder", (OX + 0.044, UP + 0.79, OZ), (0.045, 0.003, 0.045), DIAL, 0.4, rot=ZX)

# The hat boxes on the top linen shelf: three round pasteboard boxes with lids, faded rose, sage
# and cream, one stacked on the big one (the box stays as the interact volume).
find("Hat Boxes")["components"]["MeshRenderer"]["visible"] = False
for nm, (x, y0, z, d, h, col) in {"Rose": (2.75, 0, 5.78, 0.40, 0.17, [0.58, 0.40, 0.38, 1]),
                                  "Sage": (3.10, 0, 5.70, 0.30, 0.15, [0.50, 0.55, 0.45, 1]),
                                  "Cream": (2.76, 0.205, 5.79, 0.30, 0.07, [0.78, 0.72, 0.60, 1])}.items():
    y = UP + 1.92 + y0
    part(f"Hat Box {nm}", "cylinder", (x, y + h / 2, z), (d, h, d), col, 0.9)
    part(f"Hat Box {nm} Lid", "cylinder", (x, y + h + 0.0175, z), (d + 0.012, 0.035, d + 0.012),
         [c * 0.9 for c in col[:3]] + [1], 0.9)
# The medicine cabinet: white-enamelled steel with a chrome frame round its mirror door.
mc = find("Medicine Cabinet")["components"]["MeshRenderer"]
mc["base_color"], mc["roughness"] = [0.86, 0.86, 0.83, 1], 0.3
for nm, pos, sc in (("Top", (1.9, UP + 1.983, 9.842), (0.6, 0.022, 0.012)),
                    ("Bottom", (1.9, UP + 1.367, 9.842), (0.6, 0.022, 0.012)),
                    ("Left", (1.611, UP + 1.675, 9.842), (0.022, 0.62, 0.012)),
                    ("Right", (2.189, UP + 1.675, 9.842), (0.022, 0.62, 0.012))):
    part(f"Medicine Cabinet Frame {nm}", "cube", pos, sc, CHROME, 0.2, 0.95)
model_in("Canning Shelves Model", PH + "shelf_01/Shelf_01.gltf", 90, "Canning Shelves", fit="height")
# Set dressing with no gameplay box of its own.
clock_hands(model_in("Alarm Clock", PH + "alarm_clock_01/alarm_clock_01.gltf", 120, at=(1.40, 3.11 + 0.35, 0.72), size=(0.12, 0.13, 0.12),
                     pivots=("houd_hand", "minute_hand", "second_hand")),
            {"hour": ("houd_hand", 158.6), "minute": ("minute_hand", 299.2), "second": ("second_hand", 24.6)})
# On the back wall between the counter and the back door (it hung half over the doorway, 10 cm
# off the wall), flush to the plaster.
clock_hands(model_in("Kitchen Wall Clock", PH + "wall_clock/wall_clock.gltf", 180, at=(2.9, 1.75, 9.97), size=(0.3, 0.3, 0.05),
                     pivots=("wall_clock_hours_hand", "wall_clock_minute_hand", "wall_clock_second_hand")),
            {"hour": ("wall_clock_hours_hand", 302.7), "minute": ("wall_clock_minute_hand", 57.0),
             "second": ("wall_clock_second_hand", 170.5)})
# (The Poly Haven "wooden stool" was a carved gothic chair; kitchen_1979() builds dinette chairs.)
kitchen_1979()


def devotion_and_care():
    """PRODUCTION_BIBLE §3.3: the objects that make this one family's house. Slovak-American
    Catholic, Lake County steel town; the hospice things beside the holy ones. Each is tagged
    `keepsake` so fixtures.luau can say what Paul knows about it."""
    WOOD = [0.24, 0.15, 0.08, 1]
    BRASS = [0.66, 0.52, 0.24, 1]
    IVORY = [0.86, 0.82, 0.72, 1]
    K = ["keepsake", "interactable"]
    # The crucifix over her bed (west wall at the head), a dried Palm Sunday palm behind it.
    y = UP + 1.40
    box("Crucifix", 0.0, y, 0.985, 0.022, y + 0.32, 1.015, WOOD, "planks", solid=False, rough=0.5, tags=K)
    box("Crucifix Arm", 0.0, y + 0.20, 0.915, 0.022, y + 0.226, 1.085, WOOD, "planks", solid=False, rough=0.5)
    box("Crucifix Corpus", 0.022, y + 0.07, 0.993, 0.030, y + 0.215, 1.007, IVORY, solid=False, rough=0.4)
    box("Crucifix Palm", 0.0, y + 0.12, 1.016, 0.006, y + 0.46, 1.034, [0.62, 0.55, 0.32, 1], solid=False, rough=0.9)
    # Her dresser on the stairwell wall, the Infant of Prague on it in green (ordinary time),
    # and the chux pads Lorraine brought, still in their sleeve.
    box("Mary's Dresser", 2.45, UP, 0.30, 2.94, UP + 0.86, 1.35, [0.33, 0.23, 0.14, 1], "planks", rough=0.6)
    # The box is its collider; what you see is a dark-stained chest of drawers with turned
    # pulls (Poly Haven "Gothic Commode 01", CC0), its front to the room (research/16 R16-4).
    model_in("Mary's Dresser Model", PH + "gothiccommode_01/GothicCommode_01.gltf", -90, "Mary's Dresser")
    top = UP + 0.86
    box("Infant of Prague", 2.62, top, 0.50, 2.76, top + 0.04, 0.64, BRASS, "metal", solid=False, rough=0.35, tags=K)
    box("Infant of Prague Robe", 2.645, top + 0.04, 0.525, 2.735, top + 0.24, 0.615, [0.12, 0.36, 0.18, 1], solid=False, rough=0.6)
    box("Infant of Prague Face", 2.668, top + 0.24, 0.548, 2.712, top + 0.285, 0.592, [0.88, 0.74, 0.62, 1], solid=False, rough=0.5)
    box("Infant of Prague Crown", 2.66, top + 0.285, 0.54, 2.72, top + 0.33, 0.60, BRASS, "metal", solid=False, rough=0.3)
    # A statue, not stacked boxes (R16-4): the robe a lofted bell (tools/make_props.py), the
    # head a sphere, the crown a flared band.
    for nm in ("Infant of Prague Robe", "Infant of Prague Face", "Infant of Prague Crown"):
        find(nm)["components"]["MeshRenderer"]["visible"] = False
    ent("Infant of Prague Robe Model", {"MeshRenderer": {"mesh": asset_uuid("models/infant_robe.glb"),
        "mesh_index": 0, "material": None, "base_color": [0.12, 0.36, 0.18, 1], "metallic": 0,
        "roughness": 0.45, "cast_shadows": True, "visible": True, "lightmapped": False}}, (2.69, top + 0.04, 0.57))
    for nm, prim, dy, sc, col, rg, mt in (("Head", "sphere", 0.262, (0.042, 0.046, 0.042), [0.88, 0.74, 0.62, 1], 0.5, 0),
                                          ("Crown", "cylinder", 0.300, (0.046, 0.028, 0.046), BRASS, 0.3, 0.9),
                                          ("Orb", "sphere", 0.16, (0.022, 0.022, 0.022), BRASS, 0.3, 0.9)):
        ent(f"Infant of Prague {nm} Model", {"MeshRenderer": {"primitive": prim, "material": None, "base_color": col,
            "metallic": mt, "roughness": rg, "cast_shadows": True, "visible": True, "lightmapped": False}},
            (2.69 - (0.035 if nm == "Orb" else 0), top + dy, 0.57), scale=sc)
    box("Chux Pads", 2.50, top, 0.95, 2.88, top + 0.11, 1.28, [0.80, 0.86, 0.92, 1], solid=False, rough=0.35, tags=K)
    # The box stays as the interact volume; what you see is the sleeve (tools/make_clutter.py).
    find("Chux Pads")["components"]["MeshRenderer"]["visible"] = False
    # Get-well cards from the parish, standing open on her dresser behind the Infant.
    for k, (cx, cz, cw) in enumerate(((2.86, 0.50, 0.11), (2.87, 0.66, 0.13), (2.85, 0.82, 0.10))):
        box(f"Get-well Card {k + 1}", cx - 0.004, top, cz - cw / 2, cx + 0.004, top + 0.15, cz + cw / 2,
            [(0.92, 0.88, 0.80, 1), (0.80, 0.86, 0.90, 1), (0.92, 0.84, 0.86, 1)][k], solid=False, rough=0.9,
            tags=K if k == 1 else None)
    # Her wedding portrait in an oval walnut frame over the dresser, and a framed print of the
    # Tatra foothills beside the west window (scanned Poly Haven frames).
    model_in("Mary's Wedding Portrait", PH + "hanging_picture_frame_03/hanging_picture_frame_03.gltf", -90,
             at=(2.93, UP + 1.22, 0.83), size=(0.035, 0.46, 0.36))
    model_in("Mary's Room Print", PH + "fancy_picture_frame_01/fancy_picture_frame_01.gltf", 90,
             at=(0.012, UP + 1.30, 3.55), size=(0.025, 0.42, 0.55))
    # The rented bedside commode in the corner by the cylinder cart: grey steel, a plastic seat.
    GREY = [0.62, 0.63, 0.62, 1]
    box("Commode", 0.28, UP, 3.45, 0.74, UP + 0.47, 3.92, GREY, "metal", rough=0.5, tags=K)
    find("Commode")["components"]["MeshRenderer"]["visible"] = False   # collider; parts below
    # The model (tools/make_props.py bedside_commode): an aluminium tube frame, a moulded seat, lid
    # and back, rubber tips and arm pads, the grey pail; the folded sheets on the lid.
    for _i, (_nm, _col, _rough, _met) in enumerate((("Frame", [0.70, 0.71, 0.70, 1], 0.38, 1.0),
                                                    ("Seat", [0.86, 0.85, 0.80, 1], 0.32, 0.0),
                                                    ("Rubber", [0.07, 0.07, 0.07, 1], 0.85, 0.0),
                                                    ("Pail", [0.52, 0.53, 0.52, 1], 0.45, 0.0))):
        ent(f"Commode {_nm}", {"MeshRenderer": {"mesh": asset_uuid("models/bedside_commode.glb"), "mesh_index": _i,
                                                "material": None, "base_color": _col, "metallic": _met,
                                                "roughness": _rough, "cast_shadows": True, "visible": True,
                                                "lightmapped": False}}, (0.51, UP, 3.685))
    box("Commode Folded Sheets", 0.37, UP + 0.485, 3.54, 0.65, UP + 0.565, 3.80, [0.93, 0.93, 0.90, 1], solid=False, rough=0.9)
    # The Sacred Heart in the front room (west wall, north of the window).
    box("Sacred Heart", 0.0, 1.38, 3.30, 0.025, 1.86, 3.68, [0.42, 0.30, 0.12, 1], "planks", solid=False, rough=0.4, tags=K)
    box("Sacred Heart Print", 0.025, 1.42, 3.34, 0.03, 1.82, 3.64, [0.55, 0.18, 0.14, 1], solid=False, rough=0.7)
    # St. John the Baptist's parish calendar, still on November 1998 (kitchen back wall).
    box("Parish Calendar", 1.90, 1.25, 9.992, 2.24, 1.70, 10.0, [0.90, 0.88, 0.80, 1], solid=False, rough=0.9, tags=K)
    box("Parish Calendar Picture", 1.93, 1.50, 9.990, 2.21, 1.67, 9.992, [0.30, 0.38, 0.55, 1], solid=False, rough=0.8)
    # Walter's Calder Works lunch pail by the back door, never moved since 1984.
    box("Walter's Lunch Pail", 2.70, 0.0, 9.68, 2.98, 0.17, 9.86, [0.20, 0.22, 0.22, 1], "metal", rough=0.45, tags=K)
    box("Walter's Lunch Pail Lid", 2.71, 0.17, 9.69, 2.97, 0.23, 9.85, [0.22, 0.24, 0.24, 1], "metal", solid=False, rough=0.45)
    box("Walter's Lunch Pail Handle", 2.80, 0.23, 9.765, 2.88, 0.25, 9.775, [0.6, 0.6, 0.58, 1], "metal", solid=False, rough=0.3)
    # Her weekly pill box on the counter left of the sink, S M T W T F S. She stopped swallowing
    # on Sunday: six lids stand open on empty wells, Sunday's is shut on her pills.
    x0, z0, z1, top = 0.40, 9.60, 9.66, 0.914
    WELL = 0.034
    box("Pill Organiser", x0, top, z0, x0 + 7 * WELL, top + 0.02, z1, [0.80, 0.74, 0.86, 1], solid=False, rough=0.35, tags=K)
    for k in range(7):
        a, b = x0 + k * WELL + 0.002, x0 + (k + 1) * WELL - 0.002
        if k == 0:   # Sunday, shut
            box("Pill Organiser Lid Sunday", a, top + 0.02, z0 + 0.002, b, top + 0.024, z1 - 0.002, [0.70, 0.62, 0.80, 1], solid=False, rough=0.3)
        else:        # open, standing up off the back hinge
            box(f"Pill Organiser Lid {k + 1}", a, top + 0.02, z1 - 0.004, b, top + 0.075, z1, [0.70, 0.62, 0.80, 1], solid=False, rough=0.3)
    # The plastic runner on the upstairs hall carpet, from her door to the bathroom's.
    # The 1998 layer (research/17 §5 item 6): harvest-gold cut-pile carpet laid over the oak of
    # the upstairs hall in the 1970s, and the plastic runner on it. Solid and tagged so his steps
    # go soft (paul.luau surface "carpet").
    box("Hall Carpet", 0.0, UP, 4.2, W, UP + 0.012, 5.3, [0.55, 0.44, 0.22, 1], "carpet", rough=0.98, tags=["carpet"])
    entities[-1]["components"]["MeshRenderer"]["lightmapped"] = False
    # Clear vinyl, so what shows is the carpet under it with the vinyl's sheen: the carpet texture,
    # a touch lighter, at vinyl roughness (it was an opaque pale slab, research/17 §5 item 6).
    box("Hall Runner", 0.4, UP + 0.012, 4.45, 7.0, UP + 0.015, 5.05, [0.60, 0.49, 0.26, 1], "carpet", solid=False, rough=0.22)
    entities[-1]["components"]["MeshRenderer"]["lightmapped"] = False


devotion_and_care()


def drapes():
    """Curtains at the windows people lived by (research/16 R16-4): a bare black pane in a lit room
    is the first thing that reads as a game set. tools/make_curtains.py makes the pleated panels;
    each hangs from a wooden rod 7.5 cm off the wall, above the casing head, drawn back to cover
    the casing and the edge of the glass, so the pane stays a window (and a mirror) in the middle.
    Mary's room and the front room have the damask she chose in the 1960s (Poly Haven quatrefoil
    jacquard, tinted); the kitchen has plain cotton to the sill. Paul's windows are bare: the
    opening is shot through them. Cloth casts shadows; nothing is solid or lightmapped."""
    mesh = asset_uuid("models/curtains.glb")
    damask = asset_uuid("materials/house/damask/damask.vmat")
    cotton = lib_mat("mary_flat/mary_cotton.vmat")
    ROD = [0.30, 0.20, 0.12, 1]
    # (name, wall, centre along the wall, window centre height, kind, material, tint)
    WINDOWS = [
        ("Mary's Front Window", "front", 1.5, 4.18, "drape", damask, [0.52, 0.36, 0.32, 1]),
        ("Mary's West Window", "west", 2.4, 4.18, "drape", damask, [0.52, 0.36, 0.32, 1]),
        ("Front Room Window", "front", 1.5, 1.42, "drape", damask, [0.50, 0.43, 0.28, 1]),
        ("Front Room West Window", "west", 2.4, 1.42, "drape", damask, [0.50, 0.43, 0.28, 1]),
        ("Kitchen Back Window", "back", 1.4, 1.42, "cafe", cotton, [0.93, 0.91, 0.84, 1]),
        ("Kitchen West Window", "west", 7.4, 1.42, "cafe", cotton, [0.93, 0.91, 0.84, 1]),
    ]
    IDX = {"drape_left": 0, "drape_right": 1, "cafe_left": 2, "cafe_right": 3}
    OFF = 0.075
    for name, wall, c, yc, kind, mat, tint in WINDOWS:
        rod_y = yc + 0.66 + 0.13
        w = 0.34 if kind == "drape" else 0.30
        outer = 0.62 if kind == "drape" else 0.56
        # wall -> (yaw, point at distance u along the wall's +local-x from the rod's centre)
        if wall == "front":
            yaw, at = 0, (lambda u: (c + u, OFF))
        elif wall == "back":
            yaw, at = 180, (lambda u: (c - u, D - OFF))
        elif wall == "west":
            yaw, at = -90, (lambda u: (OFF, c + u))
        else:
            yaw, at = 90, (lambda u: (W - OFF, c - u))
        for side, u0 in (("left", -outer), ("right", outer - w)):
            x, z = at(u0)
            r = renderer(tint, None, 0.9, shadows=True, lightmapped=False)
            del r["primitive"]
            r["mesh"], r["mesh_index"], r["material"] = mesh, IDX[f"{kind}_{side}"], mat
            ent(f"{name} Curtain {side.title()}", {"MeshRenderer": r}, (x, rod_y - 0.03, z), rot=quat_y(yaw))
        # The rod and its two finials.
        x, z = at(0)
        rr = renderer(ROD, "planks", 0.45, shadows=True, lightmapped=False)
        rr["primitive"] = "cylinder"
        ent(f"{name} Curtain Rod", {"MeshRenderer": rr}, (x, rod_y, z),
            rot=quat_mul(quat_y(yaw), (0, 0, 0.70710678, 0.70710678)), scale=(0.022, outer * 2 + 0.06, 0.022))
        for u in (-outer - 0.04, outer + 0.04):
            fx, fz = at(u)
            fr = renderer(ROD, "planks", 0.4, shadows=False, lightmapped=False)
            fr["primitive"] = "sphere"
            ent(f"{name} Curtain Finial {'L' if u < 0 else 'R'}", {"MeshRenderer": fr}, (fx, rod_y, fz), scale=(0.045, 0.045, 0.045))


drapes()


def radiator(name, x_wall, z0, z1, h):
    """A two-column cast-iron steam radiator against a west wall (x = x_wall), z0..z1, h tall:
    one pair of round columns per 6.4 cm section, top and bottom headers, two feet. The box is
    its collider."""
    IRON = [0.52, 0.51, 0.48, 1]
    d = 0.17
    box(name, x_wall, 0, z0, x_wall + d, h, z1, IRON, "metal", rough=0.5)
    find(name)["components"]["MeshRenderer"]["visible"] = False
    n = max(2, int((z1 - z0) / 0.064))
    pitch = (z1 - z0) / n

    def part(label, prim, pos, scale):
        r = renderer(IRON, "metal", 0.5, 0.55, shadows=True, lightmapped=False)
        r["primitive"] = prim
        ent(f"{name} {label}", {"MeshRenderer": r}, pos, scale=scale)
    for i in range(n):
        z = z0 + pitch * (i + 0.5)
        for j, x in enumerate((x_wall + 0.05, x_wall + 0.12)):
            part(f"Column {i}.{j}", "cylinder", (x, 0.06 + (h - 0.08) / 2, z), (0.045, h - 0.10, 0.05))
    for label, y in (("Top Header", h - 0.035), ("Bottom Header", 0.085)):
        part(label, "cube", (x_wall + 0.085, y, (z0 + z1) / 2), (0.13, 0.04, z1 - z0 - 0.01))
    for k, z in enumerate((z0 + 0.04, z1 - 0.04)):
        part(f"Foot {k}", "cube", (x_wall + 0.085, 0.03, z), (0.12, 0.06, 0.04))
    part("Valve", "cylinder", (x_wall + 0.085, 0.10, z1 + 0.03), (0.04, 0.06, 0.04))


def dress_rooms():
    """Every room the player walks into is furnished (R16-4, the lived-in pass). A 1922 Foursquare
    downstairs is front room, dining room and kitchen around the stair hall; upstairs, a bedroom in
    each corner and the bath over the kitchen (research/16 §R16-4 sources). Mary stopped buying in
    1984, so nothing here is newer: an overstuffed tapestry sofa, a china hutch with the good tea
    set, a stove beside the counter, Paul's suitcase at the foot of his bed, Tess's room kept as she
    left it in 1987 and filled since with boxes. Scanned Poly Haven CC0 models; each solid piece
    keeps an invisible box collider sized to the model, as everywhere else in the house."""
    def piece(name, rel, yaw, x0, y0, z0, x1, y1, z1, solid=True, tags=None):
        if solid:
            box(name, x0, y0, z0, x1, y1, z1, [0.4, 0.3, 0.2, 1], tags=tags)
            return model_in(name + " Model", PH + rel, yaw, name)
        return model_in(name, PH + rel, yaw, at=((x0 + x1) / 2, y0, (z0 + z1) / 2),
                        size=(x1 - x0, y1 - y0, z1 - z0), tags=tags)

    def rug(name, x0, y, z0, x1, z1, tint):
        box(name, x0, y + 0.001, z0, x1, y + 0.009, z1, tint, solid=False, rough=0.95)
        mr = entities[-1]["components"]["MeshRenderer"]
        mr["material"] = asset_uuid("materials/house/wool_rug/wool_rug.vmat")
        mr["lightmapped"] = False

    # --- Front room: the sofa on the hall wall facing the window, a lamp table at its end, the
    # good rug, and the photographs and the mantel clock on top of the Zenith console.
    piece("Front Room Sofa", "sofa_03/sofa_03.gltf", -90, 2.08, 0, 2.15, 2.97, 1.05, 4.45, tags=["seat"])
    piece("Front Room Lamp Table", "side_table_tall_01/side_table_tall_01.gltf", -90, 2.56, 0, 4.52, 2.94, 0.64, 4.90)
    piece("Front Room Vase", "ceramic_vase_01/ceramic_vase_01.gltf", 0, 2.66, 0.64, 4.62, 2.84, 0.98, 4.80, solid=False)
    rug("Front Room Rug", 0.55, 0, 1.95, 2.05, 4.10, [0.62, 0.42, 0.36, 1])
    piece("Front Room Ottoman", "ottoman_01/Ottoman_01.gltf", 0, 1.78, 0, 0.30, 2.32, 0.42, 0.72)
    top = 0.85
    piece("Mantel Clock", "mantel_clock_01/mantel_clock_01.gltf", 90, 0.50, top, 4.30, 0.62, top + 0.20, 4.65, solid=False,
          tags=["keepsake"])
    piece("Photo of Paul", "standing_picture_frame_01/standing_picture_frame_01.gltf", 0, 0.30, top, 4.56, 0.40, top + 0.22, 4.74,
          solid=False)
    piece("Photo of Tess", "standing_picture_frame_02/standing_picture_frame_02.gltf", 0, 0.70, top, 4.26, 0.80, top + 0.22, 4.44,
          solid=False)

    # --- Dining room: the table and four chairs under a cloth-less top, the china hutch against
    # the kitchen wall with the tea set, brass candlesticks on the table.
    piece("Dining Table", "round_wooden_table_01/round_wooden_table_01.gltf", 0, 5.00, 0, 1.75, 6.30, 0.76, 3.05)
    for k, (cx, cz, yaw) in enumerate(((5.65, 1.30, 0), (5.65, 3.50, 180), (4.72, 2.40, 90), (6.58, 2.40, -90))):
        piece(f"Dining Chair {k + 1}", "painted_wooden_chair_01/painted_wooden_chair_01.gltf", yaw,
              cx - 0.24, 0, cz - 0.24, cx + 0.24, 0.96, cz + 0.24)
    piece("Dining Candlesticks", "brass_candleholders/brass_candleholders.gltf", 0, 5.50, 0.76, 2.25, 5.80, 1.10, 2.55, solid=False)
    piece("China Hutch", "vintage_cabinet_01/vintage_cabinet_01.gltf", 180, 4.75, 0, 4.48, 6.55, 2.10, 4.94, tags=["keepsake"])
    rug("Dining Rug", 4.55, 0, 0.95, 6.75, 3.85, [0.50, 0.44, 0.40, 1])

    # --- Kitchen: the range on the west wall beside the counter, the kettle, a cutting board, the
    # enamel pot on the back burner, the trash can by the back door, a basket on the Kelvinator.
    piece("Kitchen Kettle", "vintage_electric_kettle/vintage_electric_kettle.gltf", 180, 2.28, 0.914, 9.55, 2.56, 1.18, 9.82, solid=False)
    piece("Kitchen Cutting Board", "wooden_cutting_board/wooden_cutting_board.gltf", 0, 1.85, 0.914, 9.62, 2.24, 0.95, 9.86, solid=False)
    piece("Kitchen Trash Can", "metal_trash_can/metal_trash_can.gltf", 180, 4.15, 0, 9.60, 4.40, 0.42, 9.88)
    piece("Kitchen Basket", "wicker_basket_01/wicker_basket_01.gltf", 0, 4.50, 1.62, 9.40, 4.95, 1.76, 9.80, solid=False)
    piece("Kitchen Jug", "jug_01/jug_01.gltf", 30, 2.05, 0.76, 6.85, 2.30, 0.95, 7.05, solid=False)
    piece("Kitchen Broom", "wooden_broom/wooden_broom.gltf", 90, 7.12, 0, 9.40, 7.26, 1.45, 9.90, solid=False)
    piece("Kitchen Bleach", "bleach_bottle/bleach_bottle.gltf", 0, 2.50, 0, 9.20, 2.58, 0.28, 9.30, solid=False)

    # The range: a white 1970s electric stove on the west wall beside the counter, the enamel pot
    # on a back ring; a step stool; and the cast-iron radiator under the west window (every
    # Foursquare of 1922 was steam-heated), two-column, painted with aluminium bronze.
    piece("Kitchen Stove", "electric_stove/electric_stove.gltf", 90, 0.02, 0, 8.56, 0.63, 0.88, 9.29)
    piece("Kitchen Pot", "pot_enamel_01/pot_enamel_01.gltf", 0, 0.12, 0.88, 8.66, 0.34, 1.04, 8.88, solid=False)
    piece("Kitchen Stool", "wooden_stool_01/wooden_stool_01.gltf", 20, 0.85, 0, 8.00, 1.25, 0.44, 8.40)
    radiator("Kitchen Radiator", 0.06, 6.98, 7.82, 0.62)
    piece("Dining Tea Set", "tea_set_01/tea_set_01.gltf", 30, 5.15, 0.76, 1.95, 5.40, 0.92, 2.25, solid=False)
    piece("Back Bedroom Shelves", "painted_wooden_shelves/painted_wooden_shelves.gltf", 90, 3.47, UP, 8.60, 3.85, UP + 1.13, 9.12)

    # --- Mary's room: the hospice wheelchair folded against the wall between the dresser and the
    # recliner, her glasses on the nightstand.
    piece("Wheelchair", "wheelchair_01/wheelchair_01.gltf", -90, 2.20, UP, 1.40, 2.98, UP + 0.95, 2.45)
    # A dining chair carried up and set at the bedside (PRODUCTION_BIBLE 3.3, G-41), facing her
    # pillow. No collider: the gap to the wheelchair is the way to her face. Sitting in it ends the
    # last offices (last_offices.luau).
    piece("Bedside Chair", "painted_wooden_chair_01/painted_wooden_chair_01.gltf", -60, 1.45, UP, 1.80, 1.93, UP + 0.96, 2.28,
          solid=False, tags=["interactable", "bedside_chair"])
    piece("Mary's Glasses", "round_spectacles/round_spectacles.gltf", 20, 1.30, UP + 0.70, 0.92, 1.44, UP + 0.735, 1.03, solid=False,
          tags=["keepsake"])

    # --- Paul's room: his suitcase at the foot of the bed with the Walkman on it, his boxes from
    # the basement stacked by the window, the old chest of drawers on the stairwell wall.
    piece("Paul's Suitcase", "vintage_suitcase/vintage_suitcase.gltf", 0, 6.35, UP, 2.45, 6.95, UP + 0.22, 2.78)
    piece("Paul's Walkman", "portable_cassette_player/portable_cassette_player.gltf", 0, 6.55, UP + 0.22, 2.55, 6.68, UP + 0.26, 2.67,
          solid=False)
    piece("Paul's Box 1", "cardboard_box_01/cardboard_box_01.gltf", 0, 4.15, UP, 0.15, 4.65, UP + 0.34, 0.55)
    piece("Paul's Box 2", "cardboard_box_01/cardboard_box_01.gltf", 15, 4.20, UP + 0.34, 0.18, 4.62, UP + 0.62, 0.52)
    piece("Paul's Chest of Drawers", "vintage_wooden_drawer_01/vintage_wooden_drawer_01.gltf", 90, 4.06, UP, 1.71, 4.56, UP + 0.63, 2.69)
    model_in("Paul's Room Picture", PH + "hanging_picture_frame_02/hanging_picture_frame_02.gltf", 90,
             at=(4.065, UP + 1.45, 2.2), size=(0.03, 0.40, 0.50))

    def bedding(who, x0, x1, zh, zf, ticking, blanket, vmat=None):
        """A made bed on a bare scanned frame: a ticking mattress on the spring deck, a blanket
        turned down from the pillow end and hanging a little over the sides, one pillow.
        zh: headboard end, zf: foot end (either order)."""
        d = 1 if zf > zh else -1
        y0, y1 = UP + 0.40, UP + 0.56
        box(f"{who} Mattress", x0 + 0.05, y0, min(zh, zf) + 0.07, x1 - 0.05, y1, max(zh, zf) - 0.07,
            ticking, solid=False, rough=0.92)
        bz0, bz1 = zh + d * 0.55, zf - d * 0.04
        box(f"{who} Blanket", x0 + 0.02, y1 - 0.10, min(bz0, bz1), x1 - 0.02, y1 + 0.025, max(bz0, bz1),
            blanket, solid=False, rough=0.95)
        if vmat:
            mr = entities[-1]["components"]["MeshRenderer"]
            mr["material"] = asset_uuid(vmat)
        box(f"{who} Turned Sheet", x0 + 0.04, y1, min(zh + d * 0.50, zh + d * 0.62), x1 - 0.04, y1 + 0.03,
            max(zh + d * 0.50, zh + d * 0.62), [0.86, 0.84, 0.78, 1], solid=False, rough=0.9)
        box(f"{who} Pillow", x0 + 0.18, y1, min(zh + d * 0.12, zh + d * 0.45), x1 - 0.18, y1 + 0.12,
            max(zh + d * 0.12, zh + d * 0.45), [0.88, 0.86, 0.80, 1], solid=False, rough=0.9)
        # Cloth, not boxes (research/16 R16-4): each piece draws the rounded, crowned cushion mesh
        # (tools/make_clutter.py soft_block) scaled to its box; probe-lit like the other soft goods.
        # (A blanket with a woven material keeps its box: the cushion has no UVs for the pattern.)
        for part in ("Mattress", "Turned Sheet", "Pillow") + (() if vmat else ("Blanket",)):
            mr = find(f"{who} {part}")["components"]["MeshRenderer"]
            mr.pop("primitive", None)
            mr["mesh"], mr["mesh_index"], mr["lightmapped"] = asset_uuid("models/clutter/soft_block.glb"), 0, False

    # --- Tess's room (the back bedroom): her bed made up since 1987, and twelve years of storage.
    piece("Tess's Bed", "old_bed_frame/old_bed_frame.gltf", 180, 6.15, UP, 7.75, 7.20, UP + 1.10, 9.90)
    bedding("Tess's", 6.15, 7.20, 9.90, 7.75, [0.80, 0.78, 0.72, 1], [0.42, 0.47, 0.40, 1],
            "materials/house/damask/damask.vmat")
    bedding("Paul's", 6.20, 7.20, 0.30, 2.30, [0.80, 0.78, 0.72, 1], [0.34, 0.38, 0.46, 1])
    model_in("Tess's Room Picture", PH + "hanging_picture_frame_02/hanging_picture_frame_02.gltf", 180,
             at=(4.4, UP + 1.35, 9.985), size=(0.50, 0.40, 0.03))
    piece("Tess's Nightstand", "painted_wooden_nightstand/painted_wooden_nightstand.gltf", 180, 5.55, UP, 9.40, 6.05, UP + 0.62, 9.90)
    piece("Back Bedroom Box 1", "cardboard_box_01/cardboard_box_01.gltf", 0, 3.55, UP, 9.30, 4.05, UP + 0.34, 9.85)
    piece("Back Bedroom Box 2", "cardboard_box_01/cardboard_box_01.gltf", -10, 3.60, UP + 0.34, 9.35, 4.00, UP + 0.62, 9.80)
    piece("Back Bedroom Box 3", "cardboard_box_01/cardboard_box_01.gltf", 5, 4.10, UP, 9.35, 4.55, UP + 0.30, 9.85)
    piece("Back Bedroom Crate", "wooden_crate_01/wooden_crate_01.gltf", 90, 3.50, UP, 7.60, 3.92, UP + 0.36, 8.45)
    piece("Back Bedroom Chair", "painted_wooden_chair_01/painted_wooden_chair_01.gltf", 90, 3.55, UP, 6.40, 4.05, UP + 0.96, 6.90)
    piece("Back Bedroom Medical Box", "medical_box/medical_box.gltf", 0, 3.50, UP + 0.36, 7.70, 3.92, UP + 0.46, 8.30, solid=False)
    rug("Back Bedroom Rug", 4.30, UP, 7.30, 6.05, 9.20, [0.55, 0.50, 0.55, 1])
    # Paul's room and Mary's room rugs at the bedsides.
    rug("Mary's Bedside Rug", 1.20, UP, 1.15, 1.95, 2.50, [0.60, 0.52, 0.46, 1])
    rug("Paul's Bedside Rug", 5.30, UP, 0.80, 6.15, 2.10, [0.45, 0.48, 0.55, 1])


dress_rooms()


# --- the small things (research/17 section 2): every reference house has 20 to 60 objects on its
# surfaces; Mary's had a handful. Our own meshes (tools/make_clutter.py), one renderer per part, no
# collider (nothing here is in the way), no lightmap; see-through parts cast no shadow.
def clutter_pass():
    C = "models/clutter/"
    # Mary's nightstand (top 0.70): the lamp in the middle, her glasses and Paul's note at the
    # front. Behind them, the water glass, three of her prescriptions, and the bell she rings.
    y = UP + 0.70
    clutter("Nightstand Tumbler", C + "tumbler.glb", (1.33, y, 0.70))
    for k, (x, z, yw) in enumerate(((1.60, 0.655, 0), (1.645, 0.69, 40), (1.598, 0.725, 110))):
        clutter(f"Nightstand Pill Bottle {k + 1}", C + "pill_bottle.glb", (x, y, z), yw)
    clutter("Call Bell", C + "call_bell.glb", (1.62, y, 0.955))
    # Her dresser (top 0.86): the vigil light in front of the Infant of Prague, lotion, two more
    # bottles from the hospice pharmacy.
    y = UP + 0.86
    clutter("Dresser Vigil Candle", C + "vigil_candle.glb", (2.69, y, 0.39))
    clutter("Dresser Lotion", C + "lotion.glb", (2.60, y, 0.78), 75)
    clutter("Dresser Pill Bottle 1", C + "pill_bottle.glb", (2.80, y, 0.74), 15)
    clutter("Dresser Pill Bottle 2", C + "pill_bottle.glb", (2.845, y, 0.79), 200)
    # The kitchen table (top 0.76): Paul's breakfast he never finished, and more of her pills.
    y = 0.76
    clutter("Kitchen Saucer", C + "saucer.glb", (2.55, y, 7.25))
    clutter("Kitchen Mug", C + "mug.glb", (2.55, y + 0.006, 7.25), 120)
    clutter("Kitchen Bowl", C + "bowl.glb", (1.88, y, 7.22))
    for k, (x, z, yw) in enumerate(((2.45, 6.72, 0), (2.50, 6.76, 70), (2.55, 6.71, 150))):
        clutter(f"Kitchen Pill Bottle {k + 1}", C + "pill_bottle.glb", (x, y, z), yw)
    # The front room: the candy dish on the Zenith, a second mug on the ottoman.
    clutter("Front Room Candy Dish", C + "candy_dish.glb", (0.82, 0.85, 4.62))
    clutter("Front Room Mug", C + "mug.glb", (2.24, 0.42, 0.39), -30)
    clutter("Front Room Newspaper", C + "newspaper.glb", (1.95, 0.42, 0.52), 10)
    # The day's paper at Paul's end of the kitchen table, the mail by the answering machine, and
    # the tissues on the oxygen concentrator where Mary can reach them.
    clutter("Kitchen Newspaper", C + "newspaper.glb", (2.245, 0.76, 7.30), 85)
    clutter("Kitchen Mail", C + "envelopes.glb", (1.73, 0.914, 9.56), 80)
    clutter("Tissue Box", C + "tissue_box.glb", (1.49, UP + 0.70, 2.845), 3)

    # Second pass (research/17 section 5 item 4). Her rosary in a loose loop at the front of the
    # dresser, before the Infant of Prague, where Paul set it down after the priest's visit; the
    # crucifix lies out towards the vigil light.
    clutter("Chux Pads Sleeve", C + "chux_pack.glb", (2.69, UP + 0.86, 1.115))
    clutter("Dresser Rosary", C + "rosary.glb", (2.52, UP + 0.86, 0.69), 90)
    # Walter's ashtray, washed and never used again, by his reading lamp; the week's listings on
    # the floor by his recliner, where they slid off the arm.
    clutter("Walter's Ashtray", C + "ashtray.glb", (2.70, 0.55, 1.50))
    clutter("Front Room TV Listings", C + "tv_listings.glb", (1.45, 0.0, 1.55), 32)
    # The bathroom: a glass shelf on chrome brackets under the medicine cabinet (the sink's rim is
    # too narrow to hold anything but the soap) with her denture cup and the toothbrushes.
    sy = UP + 1.20
    box("Bathroom Shelf Glass", 1.62, sy, 9.83, 2.18, sy + 0.006, 9.945, [0.80, 0.86, 0.84, 1], solid=False, rough=0.05)
    mr = entities[-1]["components"]["MeshRenderer"]
    mr["cast_shadows"], mr["lightmapped"] = False, False
    for k, x in enumerate((1.66, 2.14)):
        box(f"Bathroom Shelf Bracket {k + 1}", x - 0.004, sy - 0.05, 9.86, x + 0.004, sy, 9.945, [0.72, 0.72, 0.70, 1],
            "metal", solid=False, rough=0.25)
        entities[-1]["components"]["MeshRenderer"]["lightmapped"] = False
    clutter("Denture Cup", C + "denture_cup.glb", (1.76, sy + 0.006, 9.89))
    clutter("Bathroom Toothbrushes", C + "toothbrushes.glb", (2.03, sy + 0.006, 9.89))
    clutter("Sink Soap", C + "soap_dish.glb", (2.17, UP + 0.842, 9.725), 90)
    # The dining table, which nobody eats at now: the hospice binder and its pen, open to the
    # medication sheet the nurse fills in, at the place nearest the kitchen.
    clutter("Hospice Binder", C + "binder.glb", (5.72, 0.76, 2.10), 0)   # corners inside the 0.53 m top
    # The baby monitor receiver is a modelled case (the box stays for its scripts, hidden).
    find("Monitor Receiver Body")["components"]["MeshRenderer"]["visible"] = False
    clutter("Monitor Receiver", C + "monitor_receiver.glb", (5.80, UP + 0.6, 0.4995))
    # Paul's room: three tapes by the baby monitor, the paperback face down on his blanket.
    clutter("Paul's Cassettes", C + "cassettes.glb", (5.96, UP + 0.60, 0.65), 10)
    clutter("Paul's Paperback", C + "paperback.glb", (6.62, UP + 0.585, 1.55), 74)
    # The upstairs hall: the clean laundry between the linen closet and Tess's door, never put away.
    box("Laundry Basket", 3.42, UP, 4.97, 4.02, UP + 0.28, 5.24, [0.8, 0.8, 0.8, 1])
    find("Laundry Basket")["components"]["MeshRenderer"]["visible"] = False
    clutter("Laundry", C + "laundry_basket.glb", (3.72, UP + 0.006, 5.105))
    # R16-4 keepsakes that were boxes: the boxes stay (interact volumes, the pail's collider)
    # and stop drawing; the meshes are tools/make_clutter.py third_pass().
    for nm in ("Sacred Heart", "Sacred Heart Print", "Parish Calendar", "Parish Calendar Picture",
               "Walter's Lunch Pail", "Walter's Lunch Pail Lid", "Walter's Lunch Pail Handle",
               "Pill Organiser", "Pill Organiser Lid Sunday") + tuple(f"Pill Organiser Lid {k}" for k in range(2, 8)):
        find(nm)["components"]["MeshRenderer"]["visible"] = False
    clutter("Sacred Heart Frame", C + "sacred_heart.glb", (0.0, 1.38, 3.49))
    clutter("Parish Calendar Card", C + "parish_calendar.glb", (2.07, 1.25, 10.0), 90)
    clutter("Lunch Pail", C + "lunch_pail.glb", (2.84, 0.0, 9.77), 180)
    clutter("Pill Box", C + "pill_organiser.glb", (0.519, 0.914, 9.63))


clutter_pass()
for _nm, _at, _yw in ICE_PANES:
    clutter(_nm, "models/exterior/ice_pane.glb", _at, _yw)


def switches_and_outlets():
    """research/17 section 5: a 1920s house was wired with push-button switches (pearl button on
    top for on, black below for off) on a brass plate 70 x 114 mm, 48 in up beside the latch side
    of each door, and a few duplex outlets 12 in up. Interior partitions only; both faces. Plates
    are flat on the plaster, over the wallpaper; no collider, no shadow, not lightmapped."""
    BRASS, IVORY, PEARL, BLACK = [0.50, 0.39, 0.22, 1], [0.78, 0.74, 0.64, 1], [0.88, 0.86, 0.80, 1], [0.04, 0.04, 0.04, 1]
    n_sw = n_out = 0

    def plate(label, axis, w, u, y, side, pw, ph, color, metal, parts):
        # u along the wall, side = +1/-1 face; parts: (du, dy, size, depth, color)
        off = side * (INT / 2 + 0.0035)
        for k, (du, dy, sz_u, sz_y, dep, col, met) in enumerate([(0, 0, pw, ph, 0.006, color, metal)] + parts):
            n = off + side * (0.003 + dep / 2) if k else off
            pos = (u + du, y + dy, n + w) if axis == "x" else (n + w, y + dy, u + du)
            sc = (sz_u, sz_y, dep) if axis == "x" else (dep, sz_y, sz_u)
            ent(f"{label} {'Plate' if k == 0 else 'Part ' + str(k)}", {"MeshRenderer": {
                "primitive": "cube", "material": None, "base_color": col, "metallic": met,
                "roughness": 0.35 if met else 0.5, "cast_shadows": False, "visible": True,
                "lightmapped": False}}, pos, scale=sc)

    for axis, name, w, a0, a1, y0, h, t, openings in WALLS:
        if abs(t - INT) > 1e-6:
            continue
        for (o, ow, sill, top) in openings:
            if sill != 0 or abs(top - DOOR_H) > 1e-6:
                continue
            for u in (o + ow + 0.16, o - 0.16):
                if a0 + 0.06 < u < a1 - 0.06:
                    for side in (1, -1):
                        n_sw += 1
                        plate(f"Switch {n_sw}", axis, w, u, y0 + 1.22, side, 0.070, 0.114, BRASS, 0.9,
                              [(0, 0.016, 0.014, 0.014, 0.008, PEARL, 0.0),
                               (0, -0.016, 0.014, 0.014, 0.008, BLACK, 0.0)])
                    break
        # one duplex outlet per wall run, a third of the way along, on the +side face, clear of doors
        u = a0 + (a1 - a0) / 3
        if a1 - a0 > 1.2 and not any(o - 0.2 < u < o + ow + 0.2 for (o, ow, _, _) in openings):
            n_out += 1
            plate(f"Outlet {n_out}", axis, w, u, y0 + 0.30, 1, 0.070, 0.114, IVORY, 0.0,
                  [(0, 0.020, 0.030, 0.026, 0.004, IVORY, 0.0), (0, -0.020, 0.030, 0.026, 0.004, IVORY, 0.0)])
    print(f"switches and outlets: {n_sw} switch plates, {n_out} outlets")


switches_and_outlets()


def grime():
    """D-83: what a house lived in since 1923 has on it (tools/make_grime.py; research/16 R16-10).
    VICTUS Decals in multiply blend, projected along their local -Z onto the surface they sit on,
    a few centimetres deep so they touch only that face. Placed by rule from the walls, plates,
    fixtures and radiators already built, plus a handful of story marks:
      - the foot of every interior wall face: scuffs and the dust shadow over the baseboard,
      - every switch plate: hand grime round it,
      - every ceiling fixture: a soft deposit ring on the ceiling,
      - both radiators: the soot ghost they draw on the wall above them,
      - the kitchen ceiling under the tub: the old overflow stain; Paul's room's north-east
        corner under the roof: a leak stain,
      - the bathroom: mould over the window head and along the tub's wall line,
      - the kitchen wall behind the stove: grease,
      - the cellar's fieldstone: rising damp at the foot of every wall, leak streaks from the sill.
    Deterministic (seeded) so the scene regenerates the same."""
    import random
    rnd = random.Random(1923)
    tex = {n: asset_uuid(f"library/mary/grime/{n}.png") for n in (
        "water_stain", "mould", "hand_grime", "scuff", "soot_ghost", "bulb_ring", "damp", "grease",
        "leaking001", "leaking003", "leaking005")}
    count = {}

    def decal(kind, pos, normal, w, h, depth=0.06, opacity=1.0, uv=((0, 0), (1, 1)), sort=0, angle_fade=0.4,
              tex_name=None, roll=0.0):
        nx, ny, nz = normal
        if abs(ny) > 0.5:          # ceiling (normal down: project up) or floor
            rot = quat_x(90 if ny < 0 else -90)
            if roll:
                rot = quat_mul(quat_y(roll), rot)
        else:
            rot = quat_y(math.degrees(math.atan2(nx, nz)))
        count[kind] = count.get(kind, 0) + 1
        ent(f"Grime {kind} {count[kind]}", {"Decal": {
            "texture": tex[tex_name or kind], "size": [w, h, depth], "color": [1, 1, 1, opacity],
            "blend": "multiply", "uv_min": list(uv[0]), "uv_max": list(uv[1]), "angle_fade": angle_fade,
            "depth_fade": 0.2, "sort_order": sort, "visible": True}}, pos, rot=rot, tags=["grime"])

    def inside(x, z):
        return -0.01 < x < W + 0.01 and -0.01 < z < D + 0.01

    # The foot of every wall face that faces into the house, between door openings.
    for axis, name, wpos, a0, a1, y0, h, t, openings in WALLS:
        doors = sorted((o, o + ow) for (o, ow, sill, top) in openings if sill == 0)
        for side in (1, -1):
            face = wpos + side * t / 2
            probe = face + side * 0.1
            mid = (max(a0, 0) + min(a1, W if axis == "x" else D)) / 2
            if not (inside(mid, probe) if axis == "x" else inside(probe, mid)):
                continue
            lo, hi = max(a0, 0.0), min(a1, W if axis == "x" else D)
            runs, cur = [], lo
            for (d0, d1) in doors:
                if d0 > cur:
                    runs.append((cur, min(d0, hi)))
                cur = max(cur, d1)
            if cur < hi:
                runs.append((cur, hi))
            for (r0, r1) in runs:
                n = max(1, int(math.ceil((r1 - r0) / 1.6)))
                step = (r1 - r0) / n
                for k in range(n):
                    u = r0 + (k + 0.5) * step
                    u0 = rnd.uniform(0, 0.45)
                    pos = (u, y0 + 0.16, face) if axis == "x" else (face, y0 + 0.16, u)
                    nrm = (0, 0, side) if axis == "x" else (side, 0, 0)
                    decal("scuff", pos, nrm, step + 0.04, 0.32, opacity=rnd.uniform(0.55, 0.85),
                          uv=((u0, 0), (u0 + 0.55 * step / 1.6, 1)))

    # Hand grime round every switch: the push-button plates and the lamp switches.
    for e in list(entities):
        nm = e["name"]
        if not ((nm.startswith("Switch ") and nm.endswith(" Plate")) or (nm.endswith(" Switch") and "Cellar" not in nm)):
            continue
        tr = e["components"]["Transform"]
        p, sc = tr["position"], tr["scale"]
        thin = min(range(3), key=lambda i: sc[i])
        if thin == 1:
            continue
        # The wall it is on: the plane closest along the thin axis.
        best = None
        for axis, _n, wpos, a0, a1, y0, h, t, _o in WALLS:
            if (axis == "x") != (thin == 2):
                continue
            along = p[0] if axis == "x" else p[2]
            if not (a0 - 0.05 <= along <= a1 + 0.05 and y0 <= p[1] <= y0 + h):
                continue
            d = p[thin] - wpos
            if abs(d) < 0.12 and (best is None or abs(d) < abs(best[0])):
                best = (d, wpos, t)
        if not best:
            continue
        d, wpos, t = best
        side = 1 if d > 0 else -1
        face = wpos + side * t / 2
        pos = list(p)
        pos[thin] = face
        nrm = [0, 0, 0]
        nrm[thin] = side
        decal("hand_grime", tuple(pos), tuple(nrm), 0.30, 0.34, opacity=rnd.uniform(0.6, 0.9), sort=1)

    # Ceiling fixtures: the deposit ring.
    for e in list(entities):
        c = e["components"]
        if "Light" not in c or "Script" not in c or c["Light"].get("type") != "point":
            continue
        props = c["Script"].get("properties", {})
        if "glow" not in props:            # only bulbs with a ceiling fixture
            continue
        x, y, z = c["Transform"]["position"]
        if y < 0:
            continue                       # the cellar bulb hangs from bare joists
        ceil = (UP + CEIL) if y > UP else CEIL
        decal("bulb_ring", (x, ceil, z), (0, -1, 0), 0.9, 0.9, opacity=0.8, roll=rnd.uniform(0, 360))

    # Radiators: the plume on the wall above.
    decal("soot_ghost", (6.1, UP + 0.65 + 0.62, 5.245), (0, 0, -1), 1.35, 1.25, opacity=0.85)
    decal("soot_ghost", (0.0, 0.62 + 0.62, 7.40), (1, 0, 0), 1.15, 1.25, opacity=0.85)

    # Water: the tub overflowed once (the kitchen ceiling under it), and the roof leaks over
    # Paul's room's north-east corner (a stain on the ceiling and the streak it left down the wall).
    decal("water_stain", (0.95, CEIL, 9.05), (0, -1, 0), 1.05, 0.95, opacity=0.9, roll=20)
    decal("water_stain", (6.85, UP + CEIL, 0.45), (0, -1, 0), 0.75, 0.70, opacity=0.85, roll=-35)
    decal("leak", (7.3, UP + CEIL - 0.45, 0.45), (-1, 0, 0), 0.45, 0.9, opacity=0.55, tex_name="leaking005",
          uv=((0.30, 0), (0.62, 1)))

    # Bathroom mould: over the window head (steam condenses on the cold sash) and along the tub.
    decal("mould", (0.65, UP + 2.22, D), (0, 0, -1), 0.95, 0.38, opacity=0.8, uv=((0.1, 0.25), (0.9, 0.6)))
    decal("mould", (0.0, UP + 0.70, 9.05), (1, 0, 0), 1.7, 0.30, opacity=0.55, uv=((0, 0.3), (1, 0.62)))
    decal("mould", (0.15, UP + CEIL, 9.85), (0, -1, 0), 0.55, 0.45, opacity=0.75, roll=10)

    # The kitchen wall behind the stove.
    decal("grease", (0.0, 1.20, 8.92), (1, 0, 0), 1.15, 1.0, opacity=0.8)

    # The cellar: rising damp along the foot of every fieldstone wall; leak streaks from the sill.
    for nrm, fixed, span, along_x in (((0, 0, 1), 0.0, W, True), ((0, 0, -1), D, W, True),
                                      ((1, 0, 0), 0.0, D, False), ((-1, 0, 0), W, D, False)):
        n = int(math.ceil(span / 1.8))
        step = span / n
        for k in range(n):
            u = (k + 0.5) * step
            pos = (u, CELLAR + 0.5, fixed) if along_x else (fixed, CELLAR + 0.5, u)
            u0 = rnd.uniform(0, 0.4)
            decal("damp", pos, nrm, step + 0.05, 1.0, depth=0.12, opacity=rnd.uniform(0.7, 0.95),
                  uv=((u0, 0), (u0 + 0.6, 1)))
        for k in range(2):
            u = rnd.uniform(0.6, span - 0.6)
            pos = (u, -JOIST - 0.55, fixed) if along_x else (fixed, -JOIST - 0.55, u)
            decal("leak", pos, nrm, 0.9, 1.1, depth=0.12, opacity=0.8,
                  tex_name=rnd.choice(("leaking001", "leaking003")))
    print("grime: " + ", ".join(f"{v} {k}" for k, v in sorted(count.items())))


grime()


def registers():
    """research/17 section 5 item 3: the warm-air registers the cellar's gravity furnace feeds
    through its leaders (story bible: the furnace and the radiators both heat the house). A
    cast-iron floor register of the period: a 10 x 14 in face with a raised frame and louvres, the
    dark duct below seen between them. Flush on the floor, no collider (it is walked over), not
    lightmapped, no shadow."""
    IRON, DUCT = [0.10, 0.09, 0.085, 1], [0.008, 0.008, 0.008, 1]

    def part(label, pos, sc, col, rough, metal):
        ent(label, {"MeshRenderer": {"primitive": "cube", "material": None, "base_color": col,
                                     "metallic": metal, "roughness": rough, "cast_shadows": False,
                                     "visible": True, "lightmapped": False}}, pos, scale=sc)

    def register(name, cx, y, cz, w=0.254, d=0.356, along="z"):
        # w across the louvres, d along them; along: the axis the louvres run on
        sw, sd = (w, d) if along == "z" else (d, w)
        part(f"{name} Duct", (cx, y + 0.0012, cz), (sw - 0.03, 0.002, sd - 0.03), DUCT, 1.0, 0.0)
        f = 0.018
        for k, (dx, dz, ex, ez) in enumerate(((0, (sd - f) / 2, sw, f), (0, -(sd - f) / 2, sw, f),
                                             ((sw - f) / 2, 0, f, sd), (-(sw - f) / 2, 0, f, sd))):
            part(f"{name} Frame {k + 1}", (cx + dx, y + 0.004, cz + dz), (ex, 0.008, ez), IRON, 0.55, 0.6)
        n = 9
        for k in range(n):
            u = -(w - 2 * f) / 2 + (k + 0.5) * (w - 2 * f) / n
            pos = (cx + u, y + 0.003, cz) if along == "z" else (cx, y + 0.003, cz + u)
            sc = (0.006, 0.006, d - 2 * f) if along == "z" else (d - 2 * f, 0.006, 0.006)
            part(f"{name} Louvre {k + 1}", pos, sc, IRON, 0.55, 0.6)

    register("Front Room Register", 2.84, 0.0, 0.62)
    register("Dining Room Register", 4.24, 0.0, 4.05)
    register("Paul's Room Register", 4.26, UP, 3.40, along="x")
    print("registers: 3")


registers()


# --- the Evil Banana tributes (ROADMAP G-45; design/SECRET_CONTENT_AND_VOID_ENDING.md). Eight
# small mascot objects from tools/make_banana.py: a yellow body (the interactable, scripts/
# collectible.luau) with its black marks as a child. Three upstairs, three on the ground floor,
# two in the cellar; never on Mary, in medical equipment or among care supplies. Placement map:
# design/SECRET_CONTENT_AND_VOID_ENDING.md section 11.
def _quat_mul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return [aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz]


def _quat_x(deg):
    r = math.radians(deg) / 2
    return [math.sin(r), 0, 0, math.cos(r)]


BANANA_YELLOW = [0.86, 0.66, 0.06, 1]
BANANA_MARKS = [0.015, 0.013, 0.012, 1]


def evil_banana(eid, stitches, form, pos, yaw=0.0, lie=False, rough=0.5, metal=0.0, color=BANANA_YELLOW):
    rot = quat_y(yaw)
    if lie:   # lying face up on a surface: the front (+z) turned to +y
        rot = _quat_mul(rot, _quat_x(-90))
    flat = form == "flat"
    body = asset_uuid("models/evil_banana_flat.glb" if flat else "models/evil_banana_figure.glb")
    marks = asset_uuid(f"models/evil_banana_{'flat_' if flat else ''}marks_{stitches}.glb")
    name = f"Evil Banana {eid}"
    mr = {"mesh": body, "mesh_index": 0, "material": None, "base_color": color, "metallic": metal,
          "roughness": rough, "cast_shadows": True, "visible": True, "lightmapped": False}
    root = ent(name, {"MeshRenderer": mr, "Script": {"script": "scripts/collectible.luau", "enabled": True,
                                                       "properties": {"id": eid}}},
               pos, rot=rot, tags=["interactable", "evil_banana"])
    mk = dict(mr, mesh=marks, base_color=BANANA_MARKS, roughness=0.7, metallic=0.0, cast_shadows=False)
    ent(name + " Marks", {"MeshRenderer": mk}, (0, 0, 0), parent=root)
    return root


# Cellar (2)
evil_banana("eb_cellar_shelf", 1, "figure", (0.50, CELLAR + 1.10, 9.00), yaw=90, rough=0.6)
evil_banana("eb_furnace", 2, "figure", (3.40, CELLAR, 5.74), yaw=0, rough=0.3, metal=0.2)
# Ground floor (3)
evil_banana("eb_kitchen_counter", 3, "flat", (2.6005, 0.36, 9.75), yaw=90, rough=0.4)
evil_banana("eb_front_clock", 4, "figure", (0.43, 0.85, 4.47), yaw=90, rough=0.6)
evil_banana("eb_dining_tea", 5, "figure", (5.47, 0.76, 2.06), yaw=-30, rough=0.15, color=[0.90, 0.74, 0.20, 1])
# Upstairs (3): Tess's shelf, the linen closet (shelf 3's front edge, clear of the dressing
# supplies on shelf 2), Paul's box of old things.
evil_banana("eb_tess_shelf", 6, "flat", (3.62, UP + 1.1305, 8.90), yaw=90, lie=True, rough=0.95)
evil_banana("eb_linen_closet", 7, "flat", (3.15, UP + 1.445, 5.3995), yaw=180, rough=0.9)
evil_banana("eb_pauls_box", 8, "figure", (4.42, UP + 0.62, 0.35), yaw=90, rough=0.6)
model_in("Cellar Oil Lamp", PH + "vintage_oil_lamp/vintage_oil_lamp.gltf", 0, at=(0.3, CELLAR + 1.26, 9.3), size=(0.15, 0.32, 0.15), fit="height")


# --- The VOID ritual (design/SECRET_CONTENT_AND_VOID_ENDING.md section 6; scripts/salt.luau).
# Her salt: a round 26 oz canister of table salt (blue paper, white lid with a metal pour spout),
# the kind every American kitchen had, on the counter between the pill box and the sink. It is
# the only salt in the house; nothing spawns salt into his hand. 8.4 cm across, 13.7 cm tall.
SALT_AT = (0.76, 0.914, 9.80)
salt = ent("Salt Canister", {"MeshRenderer": {**renderer([0.10, 0.22, 0.52, 1], None, 0.6, lightmapped=False),
                                              "primitive": "cylinder"},
                             "Script": {"script": "scripts/salt.luau", "enabled": True, "properties": {}}},
           (SALT_AT[0], SALT_AT[1] + 0.0685, SALT_AT[2]), scale=(0.084, 0.137, 0.084), tags=["interactable", "salt"])
ent("Salt Canister Label", {"MeshRenderer": {**renderer([0.86, 0.84, 0.78, 1], None, 0.7, lightmapped=False, shadows=False),
                                             "primitive": "cylinder"}},
    (0, 0.0, 0), scale=(1.006, 0.42, 1.006), parent=salt)
ent("Salt Canister Lid", {"MeshRenderer": {**renderer([0.88, 0.88, 0.86, 1], None, 0.5, lightmapped=False, shadows=False),
                                           "primitive": "cylinder"}},
    (0, 0.51, 0), scale=(1.0, 0.03, 1.0), parent=salt)
ent("Salt Canister Spout", {"MeshRenderer": {**renderer([0.62, 0.62, 0.60, 1], "metal", 0.3, 0.8, lightmapped=False,
                                                        shadows=False), "primitive": "cube"}},
    (0.28, 0.53, 0), scale=(0.22, 0.02, 0.16), parent=salt)
# Paul's Marlboros (GAME_DESIGN 4.1; scripts/marlboros.luau): a soft pack of Reds lying flat at
# the back-door end of the counter, a red Bic on it. 5.5 x 8.8 x 2.2 cm; the red flip-top band
# covers the top 40% of the pack's face. The ember is a tiny warm point light, off until lit.
pack = ent("Marlboro Pack", {"MeshRenderer": {**renderer([0.93, 0.92, 0.88, 1], None, 0.6, lightmapped=False),
                                              "primitive": "cube"},
                             "Script": {"script": "scripts/marlboros.luau", "enabled": True, "properties": {}}},
           (2.50, 0.914 + 0.011, 9.84), rot=quat_y(14), scale=(0.055, 0.022, 0.088), tags=["interactable", "cigarettes"])
ent("Marlboro Pack Top", {"MeshRenderer": {**renderer([0.62, 0.06, 0.07, 1], None, 0.55, lightmapped=False, shadows=False),
                                           "primitive": "cube"}},
    (0, 0.02, 0.30), scale=(1.01, 1.0, 0.40), parent=pack)
ent("Marlboro Pack Bic", {"MeshRenderer": {**renderer([0.70, 0.08, 0.06, 1], None, 0.3, lightmapped=False, shadows=False),
                                           "primitive": "cube"}},
    (0.1, 0.8, -0.05), scale=(0.45, 0.6, 0.92), parent=pack)
ent("Cigarette Ember", {"Light": {"type": "point", "color": [1.0, 0.45, 0.12, 1], "intensity": 0, "range": 1.5,
                                  "shadows": False, "radius": 0.004, "inner_angle_degrees": 20, "outer_angle_degrees": 30}},
    (3.7, 1.5, STOOP_Z0 + 0.6))
# One grain of the trail (a flat white fleck, 1.6 x 1.2 cm, 2 mm high), hidden: salt.luau copies
# its renderer for every point it pours. No collider, no shadow, not lightmapped.
ent("Salt Grain", {"MeshRenderer": {**renderer([0.92, 0.92, 0.90, 1], None, 0.8, lightmapped=False, shadows=False),
                                    "primitive": "sphere", "visible": False}},
    (SALT_AT[0], SALT_AT[1] + 0.001, SALT_AT[2]), scale=(0.07, 0.004, 0.05))


def void_room():
    """The VOID room (SECRET_CONTENT_AND_VOID_ENDING.md section 7): one ordinary small office
    in nothing, far from the house. A desk, a monitor, a keyboard, a chair, and an anonymous
    developer (tools/make_developer.py), five poses as children of "Developer", one shown at a
    time by the VOID script. The eight Evil Banana figures stand in a row at the desk's left end.
    Lit by the monitor and a desk lamp only; the walls are lost in the dark beyond them."""
    O = (40.0, -30.0, 0.0)                      # developer origin: floor under the seat, facing +z
    ox, oy, oz = O
    DARKW = [0.10, 0.10, 0.11, 1]
    box("Void Floor", ox - 2.5, oy - 0.2, oz - 2.5, ox + 2.5, oy, oz + 2.5, [0.16, 0.15, 0.14, 1], rough=0.8)
    box("Void Wall N", ox - 2.5, oy, oz + 1.6, ox + 2.5, oy + 2.6, oz + 1.7, DARKW)
    box("Void Wall S", ox - 2.5, oy, oz - 2.5, ox + 2.5, oy + 2.6, oz - 2.4, DARKW)
    box("Void Wall E", ox + 2.4, oy, oz - 2.5, ox + 2.5, oy + 2.6, oz + 2.5, DARKW)
    box("Void Wall W", ox - 2.5, oy, oz - 2.5, ox - 2.4, oy + 2.6, oz + 2.5, DARKW)
    box("Void Ceiling", ox - 2.5, oy + 2.6, oz - 2.5, ox + 2.5, oy + 2.7, oz + 2.5, DARKW)
    DESK_TOP = 0.74
    box("Void Desk", ox - 0.75, oy + DESK_TOP - 0.03, oz + 0.30, ox + 0.75, oy + DESK_TOP, oz + 1.05,
        [0.30, 0.22, 0.15, 1], "planks", rough=0.55)
    for fx in (-1, 1):
        box(f"Void Desk Leg {fx:+d}", ox + fx * 0.72 - 0.025, oy, oz + 0.33, ox + fx * 0.72 + 0.025, oy + DESK_TOP - 0.03,
            oz + 1.02, [0.12, 0.12, 0.12, 1], "metal", solid=False, rough=0.4)
    # The monitor: a 24-inch panel on a stand, its screen lit (the code editor, seen as light).
    box("Void Monitor Stand", ox - 0.10, oy + DESK_TOP, oz + 0.82, ox + 0.10, oy + DESK_TOP + 0.012, oz + 0.96,
        [0.08, 0.08, 0.08, 1], solid=False, rough=0.4)
    box("Void Monitor Neck", ox - 0.025, oy + DESK_TOP, oz + 0.90, ox + 0.025, oy + DESK_TOP + 0.16, oz + 0.93,
        [0.08, 0.08, 0.08, 1], solid=False, rough=0.4)
    box("Void Monitor", ox - 0.29, oy + DESK_TOP + 0.10, oz + 0.86, ox + 0.29, oy + DESK_TOP + 0.45, oz + 0.89,
        [0.05, 0.05, 0.05, 1], solid=False, rough=0.35)
    scr = box("Void Monitor Screen", ox - 0.275, oy + DESK_TOP + 0.115, oz + 0.858, ox + 0.275, oy + DESK_TOP + 0.435,
              oz + 0.861, [0.02, 0.02, 0.03, 1], solid=False, rough=0.2)
    mr = next(e for e in entities if e["uuid"] == scr)["components"]["MeshRenderer"]
    mr.update({"override_emissive": True, "emissive": [0.55, 0.65, 0.85, 1], "emissive_strength": 1.6, "lightmapped": False})
    ent("Void Monitor Light", {"Light": {"type": "point", "color": [0.62, 0.72, 0.95, 1], "intensity": 1.6, "range": 3.0,
                                         "shadows": False, "radius": 0.2}}, (ox, oy + DESK_TOP + 0.28, oz + 0.75))
    box("Void Keyboard", ox - 0.22, oy + DESK_TOP, oz + 0.36, ox + 0.22, oy + DESK_TOP + 0.022, oz + 0.50,
        [0.10, 0.10, 0.11, 1], solid=False, rough=0.5)
    box("Void Mouse", ox + 0.30, oy + DESK_TOP, oz + 0.40, ox + 0.36, oy + DESK_TOP + 0.03, oz + 0.50,
        [0.10, 0.10, 0.11, 1], solid=False, rough=0.4)
    ent("Void Mug", {"MeshRenderer": {**renderer([0.80, 0.78, 0.74, 1], None, 0.3, lightmapped=False), "primitive": "cylinder"}},
        (ox - 0.48, oy + DESK_TOP + 0.05, oz + 0.55), scale=(0.08, 0.10, 0.08))
    box("Void Papers", ox - 0.70, oy + DESK_TOP, oz + 0.62, ox - 0.42, oy + DESK_TOP + 0.01, oz + 0.98,
        [0.85, 0.84, 0.80, 1], solid=False, rough=0.9)
    # The desk lamp: a warm 40 W bulb low over the left end, on the figures.
    bulb("Void Desk Lamp", ox + 0.55, oy + DESK_TOP + 0.42, oz + 0.85, lumens=450, kelvin=3000, on=True, shadows=True)
    # The chair: an ordinary office chair, five-star base, gas column, seat and back.
    SEAT = 0.47
    box("Void Chair Seat", ox - 0.24, oy + SEAT - 0.07, oz - 0.24, ox + 0.24, oy + SEAT, oz + 0.22, [0.08, 0.08, 0.09, 1],
        solid=False, rough=0.8)
    box("Void Chair Back", ox - 0.22, oy + SEAT + 0.08, oz - 0.30, ox + 0.22, oy + SEAT + 0.62, oz - 0.24, [0.08, 0.08, 0.09, 1],
        solid=False, rough=0.8)
    box("Void Chair Column", ox - 0.025, oy + 0.08, oz - 0.025, ox + 0.025, oy + SEAT - 0.07, oz + 0.025, [0.2, 0.2, 0.2, 1],
        "metal", solid=False, rough=0.3)
    for k in range(5):
        a = math.radians(k * 72)
        cx, cz = ox + 0.15 * math.sin(a), oz + 0.15 * math.cos(a)
        ent(f"Void Chair Leg {k + 1}", {"MeshRenderer": {**renderer([0.12, 0.12, 0.12, 1], None, 0.4, lightmapped=False),
                                                      "primitive": "cube"}},
            (cx, oy + 0.06, cz), rot=quat_y(math.degrees(a)), scale=(0.04, 0.03, 0.30))
    # The developer (five poses; the VOID script shows one at a time).
    dev = ent("Developer", {}, O, tags=["developer"])
    dev_mesh = asset_uuid("models/developer.glb")
    # One entity per pose per part (tools/make_developer.py PARTS): mesh index pose * 7 + part.
    parts = (("skin", [0.58, 0.45, 0.37], 0.62), ("hoodie", [0.075, 0.08, 0.085], 0.92),
             ("jeans", [0.08, 0.10, 0.15], 0.88), ("shoes", [0.05, 0.05, 0.05], 0.55),
             ("hair", [0.06, 0.045, 0.035], 0.85), ("eye", [0.70, 0.68, 0.64], 0.25),
             ("iris", [0.12, 0.08, 0.05], 0.25))
    dev_mat = {part: json.load(open(os.path.join(ROOT, "game", "assets", "materials", "developer", part + ".vmat.meta")))["uuid"]
               for part, _c, _r in parts}
    for k, pose in enumerate(("typing", "rubbing", "slumped", "noticing", "looking")):
        for p, (part, col, rough) in enumerate(parts):
            ent(f"Developer {pose} {part}", {"MeshRenderer": {
                "mesh": dev_mesh, "mesh_index": k * len(parts) + p, "material": dev_mat[part],
                "base_color": col + [1], "metallic": 0.0, "roughness": rough,
                "cast_shadows": part not in ("eye", "iris"), "visible": pose == "typing",
                "lightmapped": False}}, (0, 0, 0), parent=dev)
    # The eight, in a row at the left end of the desk (his left, +x), facing him.
    for k in range(8):
        evil_banana_prop(f"Void Banana {k + 1}", k + 1, (ox + 0.30 + 0.05 * k, oy + DESK_TOP, oz + 0.62 + 0.012 * (k % 2)))
    # Paul's mark: standing to the developer's right (-x), facing him, 1.3 m away.
    marker("Void Paul Mark", ox - 1.30, oy, oz + 0.35, ["void_mark"], rot_y=-90)
    # Nothing here is in the house's lightmaps (bake_house.py): lit live, by its own two lights.
    for e in entities:
        mr = e["components"].get("MeshRenderer")
        if mr and e["name"].startswith("Void "):
            mr["lightmapped"] = False


def evil_banana_prop(name, stitches, pos, yaw=180.0):
    """A plain display figure (no script, no interaction): the void room's eight."""
    rot = quat_y(yaw)
    body = asset_uuid("models/evil_banana_figure.glb")
    marks = asset_uuid(f"models/evil_banana_marks_{stitches}.glb")
    mr = {"mesh": body, "mesh_index": 0, "material": None, "base_color": BANANA_YELLOW, "metallic": 0.0,
          "roughness": 0.5, "cast_shadows": True, "visible": True, "lightmapped": False}
    root = ent(name, {"MeshRenderer": mr}, pos, rot=rot)
    ent(name + " Marks", {"MeshRenderer": dict(mr, mesh=marks, base_color=BANANA_MARKS, roughness=0.7, cast_shadows=False)},
        (0, 0, 0), parent=root)


void_room()

# --- architectural trim (research/15 P2). A 1920s Foursquare has stained fir trim: baseboards with a
# cap and a shoe, flat casings with a head and a cap around every door and window, window stools
# and aprons, double-hung sashes (three-over-one) and a picture rail. None of it is solid, lightmapped
# or shadow-casting: the colliders are untouched, the lightmap charts are unchanged, and SSAO and
# the probes ground the pieces. Kitchen, bathroom and linen trim is painted enamel.
def architectural_trim():
    STAIN = [0.30, 0.20, 0.12, 1]
    ENAMEL = [0.70, 0.67, 0.58, 1]
    BASE_H, CAP_H, BASE_T, CAP_T, SHOE_H, SHOE_T = 0.17, 0.02, 0.019, 0.026, 0.016, 0.013
    CASE_W, CASE_T, HEAD_H, HCAP_H, HCAP_T = 0.09, 0.022, 0.12, 0.02, 0.034
    RAIL_Y, RAIL_H, RAIL_T = CEIL - 0.31, 0.04, 0.022
    solids, zones = [], []
    for e in entities:
        c, t = e["components"], e["components"].get("Transform")
        if not t or t["rotation"] != [0, 0, 0, 1]:
            continue
        (px, py, pz), (sx, sy, sz) = t["position"], t["scale"]
        bb = (px - sx / 2, py - sy / 2, pz - sz / 2, px + sx / 2, py + sy / 2, pz + sz / 2)
        col = c.get("Collider")
        if col and col.get("is_trigger") and e["name"].startswith("Zone "):
            zones.append((bb, c["Script"]["properties"]["room"]))
        elif col and not col.get("is_trigger") and c.get("RigidBody", {}).get("type") == "static":
            solids.append(bb)

    def inside(p, boxes):
        return any(b[0] < p[0] < b[3] and b[1] < p[1] < b[4] and b[2] < p[2] < b[5] for b in boxes)

    def zone_at(p):
        return next((r for b, r in zones if inside(p, [b])), None)

    n_pieces, n_papered = [0], [0.0]
    PAPER = {"marys_room": "rose", "front_room": "trellis", "dining": "trellis", "hall": "stripe", "stairs": "stripe"}
    for (axis, wname, c, a0, a1, y0, h, t, openings) in WALLS:
        if wname.startswith("Cellar"):
            if not wname.startswith("Cellar Door Wall"):
                continue
        ext = wname.split(" Wall")[0] in ("Front", "Back", "West", "East") and " Wall " in wname + " "
        if ext:
            s = {"Front": 1, "Back": -1, "West": 1, "East": -1}[wname.split()[0]]
            faces = [s]
        else:
            faces = [1, -1]
        for s in faces:
            f = c + s * t / 2

            def P(u, y, d):
                n = f + s * d
                return (u, y, n) if axis == "x" else (n, y, u)

            def piece(label, u0, u1, ya, yb, d0, d1, color, mat=None, rough=0.5):
                if u1 - u0 < 0.005:
                    return
                p0, p1 = P(u0, ya, d0), P(u1, yb, d1)
                box(f"Trim {label} {wname} {'+' if s > 0 else '-'}", min(p0[0], p1[0]), ya, min(p0[2], p1[2]),
                    max(p0[0], p1[0]), yb, max(p0[2], p1[2]), color, mat, solid=False, rough=rough)
                mr = entities[-1]["components"]["MeshRenderer"]
                mr["cast_shadows"], mr["lightmapped"] = False, False
                n_pieces[0] += 1

            def free(u, y, d=0.01):
                return not inside(P(u, y, d), solids)

            def room_at(u):
                # A long wall (the back wall, the hall) runs past several rooms: style each
                # stretch by the room it faces, not by the wall's midpoint.
                return zone_at(P(min(max(u, a0 + 0.3), a1 - 0.3), y0 + 1.2, 0.4))

            def style(room):
                return (ENAMEL, None, 0.35) if room in ("kitchen", "bathroom", "linen") else (STAIN, "planks", 0.5)

            blocked = []  # (u0, u1) spans the baseboard and picture rail must skip
            for (ou, ow, sill, top) in openings:
                e0, e1 = ou, ou + ow
                col, mat, rough = style(room_at((e0 + e1) / 2))

                def leg(edge, sign, y):
                    w = 0.0
                    while w < CASE_W and free(edge + sign * (w + 0.005), y):
                        w += 0.005
                    return w if w >= 0.03 else 0.0
                door_like = sill <= 0.01
                ymid = y0 + (sill + top) / 2
                wl, wr = leg(e0, -1, ymid), leg(e1, 1, ymid)
                lo = y0 + sill + (0 if door_like else 0.025)
                if wl:
                    piece("Casing", e0 - wl, e0, lo, y0 + top, 0, CASE_T, col, mat, rough)
                if wr:
                    piece("Casing", e1, e1 + wr, lo, y0 + top, 0, CASE_T, col, mat, rough)
                hl = e0 - wl - (0.012 if wl and free(e0 - wl - 0.012, y0 + top + 0.06) else 0)
                hr = e1 + wr + (0.012 if wr and free(e1 + wr + 0.012, y0 + top + 0.06) else 0)
                piece("Head", hl, hr, y0 + top, y0 + top + HEAD_H, 0, CASE_T, col, mat, rough)
                piece("Head Cap", hl - 0.01, hr + 0.01, y0 + top + HEAD_H, y0 + top + HEAD_H + HCAP_H, 0, HCAP_T, col, mat, rough)
                blocked.append((e0 - wl - 0.001, e1 + wr + 0.001) if door_like else (1e9, 1e9))
                if door_like:
                    # Jamb boards line the reveal, thin enough to clear the leaf's swing.
                    if s == faces[0]:
                        for (u_a, u_b) in ((e0, e0 + 0.008), (e1 - 0.008, e1)):
                            piece("Jamb", u_a, u_b, y0, y0 + top, -t, 0, col, mat, rough)
                        piece("Head Jamb", e0, e1, y0 + top - 0.004, y0 + top, -t, 0, col, mat, rough)
                    continue
                # Window: liners to the sash, the stool and its horns, the apron, two sashes.
                gd = -t / 2  # glass plane, from this face
                for (u_a, u_b) in ((e0, e0 + 0.012), (e1 - 0.012, e1)):
                    piece("Window Liner", u_a, u_b, y0 + sill, y0 + top, gd + 0.006, 0, col, mat, rough)
                piece("Window Head Liner", e0, e1, y0 + top - 0.012, y0 + top, gd + 0.006, 0, col, mat, rough)
                piece("Window Stool", e0 - wl - 0.02, e1 + wr + 0.02, y0 + sill, y0 + sill + 0.025, gd + 0.04, CASE_T + 0.045,
                      col, mat, rough)
                piece("Window Apron", e0 - wl, e1 + wr, y0 + sill - 0.09, y0 + sill, 0, 0.02, col, mat, rough)
                mid = y0 + (sill + top) / 2
                i0, i1 = e0 + 0.012, e1 - 0.012
                for (name, ya, yb, d0, d1, bottom, topr) in (
                        ("Lower Sash", y0 + sill, mid + 0.015, gd + 0.040, gd + 0.070, 0.07, 0.03),
                        ("Upper Sash", mid - 0.015, y0 + top - 0.012, gd + 0.006, gd + 0.036, 0.03, 0.05)):
                    piece(name + " Stile", i0, i0 + 0.05, ya, yb, d0, d1, col, mat, rough)
                    piece(name + " Stile", i1 - 0.05, i1, ya, yb, d0, d1, col, mat, rough)
                    piece(name + " Rail", i0 + 0.05, i1 - 0.05, ya, ya + bottom, d0, d1, col, mat, rough)
                    piece(name + " Rail", i0 + 0.05, i1 - 0.05, yb - topr, yb, d0, d1, col, mat, rough)
                # Three-over-one: two muntins in the upper sash.
                span = (i1 - i0 - 0.10) / 3
                for k in (1, 2):
                    um = i0 + 0.05 + k * span
                    piece("Muntin", um - 0.01, um + 0.01, mid + 0.015, y0 + top - 0.062, gd + 0.012, gd + 0.030, col, mat, rough)
                if ext:
                    # The 1998 layer (research/17 §5 item 6): a triple-track aluminium storm
                    # window screwed over the outside casing, mill finish gone chalky, its two
                    # sashes meeting a little above the wood sash's meeting rail.
                    AL = [0.60, 0.61, 0.60, 1]
                    so, si = -t - 0.044, -t - 0.012   # its depth, out from the 1 cm siding skin
                    piece("Storm Frame", e0 - 0.03, e0 + 0.012, y0 + sill - 0.02, y0 + top + 0.03, so, si, AL, "metal", 0.5)
                    piece("Storm Frame", e1 - 0.012, e1 + 0.03, y0 + sill - 0.02, y0 + top + 0.03, so, si, AL, "metal", 0.5)
                    piece("Storm Frame Head", e0 + 0.012, e1 - 0.012, y0 + top - 0.012, y0 + top + 0.03, so, si, AL, "metal", 0.5)
                    piece("Storm Frame Sill", e0 + 0.012, e1 - 0.012, y0 + sill - 0.02, y0 + sill + 0.012, so - 0.012, si, AL, "metal", 0.5)
                    piece("Storm Meeting Rail", e0 + 0.012, e1 - 0.012, mid + 0.02, mid + 0.06, so + 0.004, si - 0.004, AL, "metal", 0.45)
                um = (i0 + i1) / 2
                piece("Sash Lock", um - 0.03, um + 0.03, mid + 0.015, mid + 0.03, gd + 0.045, gd + 0.075,
                      [0.55, 0.42, 0.20, 1], "metal", 0.35)

            def runs(y, need_floor):
                # Runs of free wall, split where the room in front of the wall changes.
                out, start, u, cur = [], None, a0, None
                step = 0.02
                while u <= a1 + 1e-6:
                    ok = free(u, y) and not any(b0 <= u <= b1 for b0, b1 in blocked)
                    if ok and need_floor:
                        ok = inside(P(u, y0 - 0.02, 0.05), solids)
                    r = room_at(u) if ok else None
                    if ok and start is not None and r is not None and cur is not None and r != cur:
                        out.append((start, u - step, cur))
                        start = None
                    if ok and start is None:
                        start, cur = u, r
                    elif ok and cur is None:
                        cur = r
                    if not ok and start is not None:
                        out.append((start, u - step, cur))
                        start = None
                    u += step
                if start is not None:
                    out.append((start, a1, cur))
                return [(r0 - 0.01 if r0 > a0 else r0, r1 + 0.01 if r1 < a1 else r1, rm)
                        for r0, r1, rm in out if r1 - r0 >= 0.04]

            for (r0, r1, rm) in runs(y0 + 0.08, True):
                col, mat, rough = style(rm)
                piece("Baseboard", r0, r1, y0, y0 + BASE_H, 0, BASE_T, col, mat, rough)
                piece("Base Cap", r0, r1, y0 + BASE_H, y0 + BASE_H + CAP_H, 0, CAP_T, col, mat, rough)
                piece("Base Shoe", r0, r1, y0, y0 + SHOE_H, BASE_T, BASE_T + SHOE_T, col, mat, rough)
            if not wname.startswith("Cellar"):
                blocked[:] = []
                for (r0, r1, rm) in runs(y0 + RAIL_Y + RAIL_H / 2, False):
                    if rm in ("kitchen", "bathroom", "linen", "cellar"):
                        continue
                    col, mat, rough = style(rm)
                    piece("Picture Rail", r0, r1, y0 + RAIL_Y, y0 + RAIL_Y + RAIL_H, 0, RAIL_T, col, mat, rough)
                # Wallpaper (research/17 section 3; tools/make_wallpaper.py): papered from the base cap
                # to the picture rail, painted plaster above it, as these rooms were. Two bands, so
                # the windows (stool and apron down to 0.67 m) and the doors are each cut around.
                win = [(ou - CASE_W - 0.03, ou + ow + CASE_W + 0.03) for (ou, ow, sill, top) in openings]
                doors = [(ou - CASE_W - 0.01, ou + ow + CASE_W + 0.01) for (ou, ow, sill, top) in openings if sill <= 0.01]
                lo, mid_y, hi = y0 + BASE_H + CAP_H, y0 + 0.66, y0 + RAIL_Y
                for (ya, yb, spans) in ((lo, mid_y, doors), (mid_y, hi, win)):
                    blocked[:] = spans
                    for (r0, r1, rm) in runs((ya + yb) / 2, False):
                        if rm in PAPER:
                            piece(f"Wallpaper {PAPER[rm]}", r0, r1, ya, yb, 0.0005, 0.0025, [1, 1, 1, 1], None, 1.0)
                            entities[-1]["components"]["MeshRenderer"]["lightmapped"] = True
                            n_papered[0] += r1 - r0
    print(f"architectural trim: {n_pieces[0]} pieces, {n_papered[0]:.1f} m of wallpaper bands")


architectural_trim()

# --- surfaces: photoscanned CC0 materials (ambientCG, Poly Haven) in world-space triplanar
# (ADR-0197) so a 7 m wall and a 0.3 m strip show the same plaster at the same scale. Each house
# material is written here as a .vmat that points at the library's textures; the per-entity
# base_color is a tint relative to the scan's own average colour (design/PRODUCTION_BIBLE.md §4).
LIB = os.path.join(ROOT, "game", "assets", "library")
HOUSE_MATS = {
    # name: (library vmat, repeats per metre, roughness, normal strength, anti-tiling)
    "plaster":  ("polyhaven/plastered_wall_04/plastered_wall_04.vmat", 0.45, 0.9, 0.6, 0.5),
    "ceiling":  ("ambientcg/paintedplaster017/paintedplaster017.vmat", 0.5, 0.92, 0.4, 0.4),
    "floor":    ("ambientcg/woodfloor051/woodfloor051.vmat", 0.55, 0.78, 1.0, 0.5),
    "wood":     ("ambientcg/wood095/wood095.vmat", 1.2, 0.55, 0.8, 0.0),
    "stone":    ("polyhaven/rustic_stone_wall_02/rustic_stone_wall_02.vmat", 0.5, 0.95, 1.4, 0.6),
    "concrete": ("polyhaven/concrete_floor/concrete_floor.vmat", 0.35, 0.9, 1.0, 0.6),
    "tile":     ("polyhaven/square_tiles_02/square_tiles_02.vmat", 1.0, 0.35, 1.0, 0.0),
    "lino":     ("mary/lino_1979/lino_1979.vmat", 1 / 1.2192, 0.45, 1.0, 0.0),   # tools/make_lino.py
    "carpet":   ("ambientcg/carpet012/carpet012.vmat", 1.6, 0.98, 0.7, 0.5),     # the 1970s hall carpet
    "siding":   ("ambientcg/woodsiding008/woodsiding008.vmat", 0.6, 0.8, 1.2, 0.4),
    "brick":    ("ambientcg/bricks085/bricks085.vmat", 0.8, 0.9, 1.0, 0.3),
    # tools/make_wallpaper.py: one texture is one 20.5 in roll width, so the seams fall every 52 cm.
    "paper_rose":    ("mary/wallpaper_rose/wallpaper_rose.vmat", 1 / 0.5207, 1.0, 0.8, 0.0),
    "paper_trellis": ("mary/wallpaper_trellis/wallpaper_trellis.vmat", 1 / 0.5207, 1.0, 0.8, 0.0),
    "paper_stripe":  ("mary/wallpaper_stripe/wallpaper_stripe.vmat", 1 / 0.5207, 1.0, 0.8, 0.0),
}
MAT_DIR = os.path.join(ROOT, "game", "assets", "materials", "house")


def _albedo(vmat_path, tex_uuid):
    """Mean linear albedo of a library colour texture (to turn a target colour into a tint)."""
    try:
        from PIL import Image
    except ImportError:
        return [0.5, 0.5, 0.5]
    d = os.path.dirname(vmat_path)
    for fn in os.listdir(d):
        if fn.endswith(".meta") and json.load(open(os.path.join(d, fn))).get("uuid") == tex_uuid:
            im = Image.open(os.path.join(d, fn[:-5])).convert("RGB").resize((64, 64))
            px = list(im.get_flattened_data()) if hasattr(im, "get_flattened_data") else list(im.getdata())
            return [sum(((p[i] / 255) ** 2.2) for p in px) / len(px) for i in range(3)]
    return [0.5, 0.5, 0.5]


HOUSE_UUID, HOUSE_ALBEDO = {}, {}
os.makedirs(MAT_DIR, exist_ok=True)
for key, (src, rep, rough, nrm, anti) in HOUSE_MATS.items():
    path = os.path.join(LIB, src)
    lib = json.load(open(path))
    m = dict(lib)
    m.update({"base_color": [1, 1, 1, 1], "metallic": 0, "roughness": rough, "normal_scale": nrm,
              "uv_scale": [rep, rep], "triplanar": True, "triplanar_sharpness": 8, "anti_tiling": anti})
    with open(os.path.join(MAT_DIR, f"{key}.vmat"), "w") as f:
        json.dump(m, f, indent=2)
    u = str(uuid.uuid5(_NS, f"material/{key}"))
    with open(os.path.join(MAT_DIR, f"{key}.vmat.meta"), "w") as f:
        json.dump({"victus_meta": 1, "uuid": u, "importer": "", "settings": {}}, f, indent=2)
    HOUSE_UUID[key], HOUSE_ALBEDO[key] = u, _albedo(path, lib["base_color_texture"])


def surface_for(name, mr):
    n = name.lower()
    col = tuple(round(v, 2) for v in mr["base_color"][:3])
    if n.startswith("cellar wall"):
        return "stone"
    if n.startswith("cellar floor"):
        return "concrete"
    if n.startswith(("ground floor", "upstairs floor", "porch")) and "step" not in n:
        return "floor"
    if n.startswith("bathroom tile"):
        return "tile"
    if n.startswith("trim wallpaper "):
        return "paper_" + n.split()[2]
    if n.startswith("kitchen lino"):
        return "lino"
    if n.startswith(("roof ceiling", "rim ")):
        return "ceiling"
    if col == tuple(PLASTER[:3]):
        return "plaster"
    if mr.get("material") == MAT["planks"]:
        return "wood"
    return None


for e in entities:
    mr = e["components"].get("MeshRenderer")
    if not mr or mr.get("primitive") != "cube" or mr.get("layer") == "reflection_only":
        continue
    key = surface_for(e["name"], mr)
    if not key:
        continue
    # The tint: the colour the greybox asked for, divided by the scan's own mean albedo.
    alb = HOUSE_ALBEDO[key]
    want = {"plaster": [0.62, 0.56, 0.45], "ceiling": [0.60, 0.57, 0.50], "stone": [0.30, 0.28, 0.25],
            "concrete": [0.30, 0.29, 0.27], "tile": [0.78, 0.55, 0.56], "lino": [0.40, 0.36, 0.27],
            "floor": [0.22, 0.15, 0.09]}.get(key, mr["base_color"][:3])
    mr["base_color"] = [round(min(1.6, max(0.05, w / max(a, 1e-3))), 3) for w, a in zip(want, alb)] + [1]
    if key.startswith("paper_"):
        mr["base_color"] = [1, 1, 1, 1]   # the paper's own colours, no tint
    mr["material"] = HOUSE_UUID[key]
    mr["roughness"] = HOUSE_MATS[key][2]

hospital_bed()

# Ceilings: the underside of the upstairs floor is plaster on lath, not floorboards. A 1 cm
# skin under each upstairs floor box (the cellar keeps its exposed subfloor).
for e in list(entities):
    if not e["name"].startswith("Upstairs Floor") or "MeshRenderer" not in e["components"]:
        continue
    t = e["components"]["Transform"]
    (cx, cy, cz), (sx, sy, sz) = t["position"], t["scale"]
    box(f"Ceiling under {e['name']}", cx - sx / 2, cy - sy / 2 - 0.01, cz - sz / 2, cx + sx / 2, cy - sy / 2, cz + sz / 2,
        color=[1, 1, 1, 1], solid=False)
    mr = entities[-1]["components"]["MeshRenderer"]
    alb = HOUSE_ALBEDO["ceiling"]
    mr["material"], mr["roughness"] = HOUSE_UUID["ceiling"], 0.92
    mr["base_color"] = [round(min(1.6, w / max(a, 1e-3)), 3) for w, a in zip([0.55, 0.52, 0.46], alb)] + [1]

# Painted clapboard on the outside faces of the exterior walls: a 1 cm skin, not solid, so the
# collision boxes are untouched and the inside stays plaster.
SKIN = 0.01
for e in list(entities):
    n = e["name"]
    side = next((s for s in ("Front Wall", "Back Wall", "West Wall", "East Wall") if n.startswith(s)), None)
    if not side or "MeshRenderer" not in e["components"]:
        continue
    t = e["components"]["Transform"]
    (cx, cy, cz), (sx, sy, sz) = t["position"], t["scale"]
    if side == "Front Wall":
        b = (cx - sx / 2, cy - sy / 2, cz - sz / 2 - SKIN, cx + sx / 2, cy + sy / 2, cz - sz / 2)
    elif side == "Back Wall":
        b = (cx - sx / 2, cy - sy / 2, cz + sz / 2, cx + sx / 2, cy + sy / 2, cz + sz / 2 + SKIN)
    elif side == "West Wall":
        b = (cx - sx / 2 - SKIN, cy - sy / 2, cz - sz / 2, cx - sx / 2, cy + sy / 2, cz + sz / 2)
    else:
        b = (cx + sx / 2, cy - sy / 2, cz - sz / 2, cx + sx / 2 + SKIN, cy + sy / 2, cz + sz / 2)
    sid = box(f"Siding {n}", *b, color=[1.0, 1.0, 1.0, 1], solid=False, rough=0.8)
    mr = entities[-1]["components"]["MeshRenderer"]
    mr["material"], mr["lightmapped"] = HOUSE_UUID["siding"], False

# The neighbours' houses take the same clapboard, tinted to their paint (the box is the house).
_by_name = {e["name"]: e for e in entities}
for _nm, _no, _x0, _x1, _col, _tg in NEIGHBOURS:
    mr = _by_name[_nm]["components"]["MeshRenderer"]
    alb = HOUSE_ALBEDO["siding"]
    mr["material"], mr["lightmapped"], mr["roughness"] = HOUSE_UUID["siding"], False, 0.35
    mr["base_color"] = [round(min(1.6, w / max(a, 1e-3)), 3) for w, a in zip(_col[:3], alb)] + [1]

scene = {"format": "victus.scene", "version": 1, "name": "1418 Ondrej Street", "entities": entities}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as f:
    json.dump(scene, f, indent=1)
print(f"wrote {OUT}: {len(entities)} entities")

# --- the other lamp-state bakes (scripts/bounce.luau). `victus export` ships only lightmaps a
# scene's Environment names, so this scene, never loaded, names the ones the script switches to.
_states = re.findall(r'\{ name = "(\w+)", lamps = ', open(os.path.join(ROOT, "game", "assets", "scripts", "bounce.luau")).read())
entities = []
for _s in _states:
    if "lighting/%s.vlightmap" % _s != env["lightmap"]:
        ent("Lightmap " + _s, {"Environment": {"lightmap": "lighting/%s.vlightmap" % _s}})
_refs = os.path.join(os.path.dirname(OUT), "lightmaps.vscene")
with open(_refs, "w") as f:
    json.dump({"format": "victus.scene", "version": 1, "name": "Lightmap bakes (not loaded)", "entities": entities}, f, indent=1)
print(f"wrote {_refs}: {len(entities)} lightmaps")
