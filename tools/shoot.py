#!/usr/bin/env python3
"""Look at the house: render stills from fixed camera positions, scripts off.

    python3 tools/shoot.py [--victus PATH] [--out DIR] [--only NAME,...] [--frames 90] [--size 960x540]

The game is copied to a temp folder; the scene's scripts and HUD are removed and Paul's Eyes is
placed at each shot below. Lights, materials, fog and post are the shipping ones. This is for
art review (design/PRODUCTION_BIBLE.md §4), not a gameplay test (that is play_night.py).
Run under xvfb-run with lavapipe when there is no GPU.
"""
import argparse, json, math, os, shutil, subprocess, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UP = 0.197 * 14
CELLAR = -2.16
# Shots taken in Paul's body (R16-7): the player entity is put on the floor at (x, z) facing yaw,
# the eyes stay his own (1.68 m) and look down by pitch. In every other shot his headless body is
# hidden, since the camera is not in it.
BODY_SHOTS = {
    "paul_feet":   (6.0, UP, 2.6, 180, -76),        # looking down at himself in his room
    "paul_mirror": (3.65, UP, 4.35, 180, -2),       # in the hall mirror
    "paul_hands":  (3.6, 0.0, 6.6, 0, -40),         # front hall, looking down the length of him
    "paul_torch":  (3.6, 0.0, 6.6, 0, -24),         # the torch in his hand, lit, down the hall (D-82)
    # R16-7 (D-93, D-94): on the eighth tread looking down the stairs, and crouched in his room.
    # Optional: the clip his rigs hold and the eye height (scripts are off, so nothing crouches him).
    "paul_stairs": (3.5, 0.197 * 8, 2.805, 0, -62),
    "paul_crouch": (6.0, UP, 2.6, 180, -70, "Crouch_Idle", 1.08),
}
SHOTS = {
    # R16-8, windows that look out: 1416 through the front-room west window, the street from Mary's
    # front window, and the street itself (the Buick, the parkway elm, 1416's porch light).
    "west_window":  (1.2, 1.5, 2.4, 90, 0),
    "street_window": (1.5, UP + 1.5, 0.9, 0, -6),
    "street":       (6.0, 1.2, -6.0, 75, 2),
    "back_stoop": (5.2, 1.1, 13.4, 20, -12),          # D-95: the back stoop, steps and rail from the yard
    "storm_window": (5.6, UP + 1.45, 1.1, 0, -4),      # Paul's front window: the storm sash behind the wood one
    "hall_carpet":  (0.9, UP + 1.55, 4.75, -90, -30),   # the hall carpet and runner, looking east
    "sacred_heart": (1.3, 1.55, 3.49, 90, -4),       # the framed print on the front-room west wall
    "kitchen_back": (1.55, 1.55, 8.55, 180, -24),    # calendar, pill box, lunch pail by the back door
    # name: (x, y, z, yaw deg (0 faces -z, 90 faces -x, 180 faces +z), pitch deg)
    "marys_room":   (2.6, UP + 1.6, 3.8, 35, -12),
    "hall_up":      (3.5, UP + 1.6, 9.0, 0, -6),
    "marys_door":   (2.25, UP + 1.45, 5.2, 8, -14),    # the five-panel leaf, knob and hinges (research/17)
    "bathroom":     (2.2, UP + 1.6, 5.8, 160, -18),
    "stairs":       (3.5, 1.6, 5.2, 0, 22),
    "kitchen":      (5.3, 1.6, 7.2, 90, -12),
    "kitchen_light": (3.6, 1.5, 5.7, 180, 28),    # the ceiling fixture over the table (R16-3)
    "front_room":   (2.7, 1.6, 3.6, 17, -10),
    "concentrator": (2.40, UP + 1.10, 3.30, 70, -30),  # the oxygen concentrator by the bed (R16-4)
    "mary_bed":     (1.9, UP + 1.5, 2.9, 30, -25),
    # Bedside, from the chair: her face (tools/make_mary.py), the first close look the player gets.
    "mary_face":    (1.45, UP + 1.42, 1.25, 64, -31),
    "mary_wide":    (1.75, UP + 1.55, 2.55, 40, -30),
    "mary_close":   (0.95, UP + 1.19, 1.05, 55, -43),
    "mary_head":    (1.25, UP + 1.02, 1.0, 75, -22),     # from the bedside chair: her face, the lamp behind us
    "cellar":       (6.7, CELLAR + 1.6, 6.3, 140, -10),
    "furnace":      (6.2, CELLAR + 1.5, 6.0, 66, -12),   # the octopus furnace (R16-4)
    "radiator":     (5.0, UP + 1.45, 4.35, 225, -35),    # the upstairs hall radiator (R16-4)
    "exterior":     (3.6, 1.7, -9.0, 180, 4),
    # The opening (opening.luau): sitting on the edge of his bed, toward the door; standing, the pane.
    "pauls_room":   (6.30, UP + 1.22, 1.05, 126, -14),
    "pauls_window": (5.9, UP + 1.68, 1.4, 11, -8),
    # Set dressing (PRODUCTION_BIBLE §3.3): the crucifix and palm, her dresser, the kitchen back wall.
    "crucifix":     (1.5, UP + 1.55, 1.05, 90, -5),
    "dresser":      (1.7, UP + 1.5, 1.7, -55, -22),
    "kitchen_back": (2.85, 1.45, 8.3, 180, -14),
    "kitchen_clock": (2.9, 1.66, 9.35, 180, 6),     # the wall clock (glass casts no shadow)
    "pill_box":      (0.6, 1.25, 9.15, 180, -38),
    "sacred_heart": (1.7, 1.55, 3.5, 90, -4),
    "dining":       (6.9, 1.6, 0.4, 163, -12),      # the dining room and the china hutch (R16-4)
    "front_room_wide": (0.4, 1.6, 0.4, -144, -12),  # the sofa, the rug, the Zenith
    "tess_room":    (3.7, UP + 1.6, 5.6, -140, -14),
    # G-45 (design/SECRET_CONTENT_AND_VOID_ENDING.md): the salt canister, a tribute, the VOID room.
    "salt":         (1.55, 1.45, 9.05, 130, -30),
    "sink":         (1.25, 1.55, 8.95, 180, -50),     # the stainless sink and its faucet (R16-4)
    "fridge":       (3.9, 1.5, 7.8, 211, -22),        # the Kelvinator's cabinet (R16-4)
    "fuse_box":     (6.4, CELLAR + 1.65, 7.0, 258, -4),  # the cellar fuse panel (R16-4)
    "commode":      (1.45, UP + 1.3, 2.75, 135, -35),   # the bedside commode in Mary's room (R16-4)
    "eb_dining":    (6.10, 1.25, 1.50, 130, -35),
    "void_paul":    (38.70, -30 + 1.68, 0.35, -90, -12),
    # The second clutter pass and the registers (research/17 section 5 items 3 and 4).
    "rosary":       (2.05, UP + 1.25, 0.95, -60, -42),
    "bath_shelf":   (1.9, UP + 1.50, 9.15, 180, -18),
    "binder":       (6.55, 1.30, 1.45, 135, -38),
    "pauls_stand":  (5.55, UP + 1.15, 1.25, -35, -40),
    "laundry":      (3.70, UP + 1.50, 4.05, 180, -42),
    "walter_table": (2.25, 1.35, 2.75, 10, -32),
    "void_wide":    (41.80, -30 + 1.45, -1.50, 138, -12),
}


def torch_pose(pitch, eye_y=1.68):
    """scripts/paul_rig.luau Rig.torch_pose: the lens for a hand pitch (degrees)."""
    def rx(v, d):
        r = math.radians(d)
        return (v[0], v[1] * math.cos(r) - v[2] * math.sin(r), v[1] * math.sin(r) + v[2] * math.cos(r))
    arm, lens = rx((0, -0.20, -0.26), pitch * 0.6), rx((0, 0, -0.15), pitch)
    return [0.21 + arm[0] + lens[0], eye_y - 0.23 + arm[1] + lens[1], 0.04 + arm[2] + lens[2]]


def quat(yaw, pitch):
    cy, sy = math.cos(math.radians(yaw) / 2), math.sin(math.radians(yaw) / 2)
    cp, sp = math.cos(math.radians(pitch) / 2), math.sin(math.radians(pitch) / 2)
    # yaw about Y then pitch about local X: q = qy * qx
    return [cy * sp, sy * cp, -sy * sp, cy * cp]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--victus", default="/home/user/workspace/VICTUS/build/release/bin/victus")
    ap.add_argument("--out", default="/tmp/mary_shots")
    ap.add_argument("--only", default="")
    ap.add_argument("--frames", type=int, default=90)
    ap.add_argument("--size", default="960x540")
    ap.add_argument("--quality", default="", help="low, medium, high, ultra (default: project setting)")
    ap.add_argument("--report", action="store_true", help="also write <shot>.json, the rendering path")
    ap.add_argument("--flash", action="store_true", help="hold a lightning flash (atmosphere.luau's peak, 3.5)")
    ap.add_argument("--torch", action="store_true", help="switch Paul's flashlight on (its 1:58 battery)")
    ap.add_argument("--lights-on", action="store_true", help="switch every house lamp on (art review)")
    a = ap.parse_args()
    w, h = a.size.split("x")
    os.makedirs(a.out, exist_ok=True)
    SHOTS.update({k: (v[0], v[1] + 1.68, v[2], v[3], v[4]) for k, v in BODY_SHOTS.items()})
    names = [n for n in SHOTS if not a.only or n in a.only.split(",")]
    with tempfile.TemporaryDirectory() as td:
        game = Path(td) / "game"
        shutil.copytree(ROOT / "game", game, ignore=shutil.ignore_patterns(".victus", "build"))
        # Reuse the imported-asset cache (run `victus import game` first): without it every still
        # re-imports about 1.2 GB of textures and models and takes many minutes on a software GPU.
        cache = ROOT / "game" / ".victus"
        if cache.is_dir():
            (game / ".victus").mkdir()
            for c in cache.iterdir():
                if c.name != "saves":
                    (game / ".victus" / c.name).symlink_to(c)
        scene_p = game / "scenes" / "house.vscene"
        base = json.loads(scene_p.read_text())
        for n in names:
            s = json.loads(json.dumps(base))
            hud = {e["uuid"] for e in s["entities"] if "UiRect" in e["components"] and "parent" not in e}
            keep = []
            for e in s["entities"]:
                c = e["components"]
                sc = c.pop("Script", None)
                if a.lights_on and "Light" in c and sc and "lumens" in sc.get("properties", {}):
                    c["Light"]["intensity"] = sc["properties"]["lumens"] * 0.015
                if a.flash and e["name"] == "Lightning":
                    c["Light"]["intensity"] = 0.02 + 3.5
                if "UiRect" in c or e.get("parent") in hud:
                    continue
                body = n in BODY_SHOTS
                if e["name"] == "Paul" and body:
                    x, y, z, yaw = BODY_SHOTS[n][:4]
                    c["Transform"]["position"] = [x, y, z]
                    c["Transform"]["rotation"] = quat(yaw, 0)
                if "MeshRenderer" in c and c["MeshRenderer"].get("layer") == "main_only" and not body \
                        and e["name"].startswith(("Paul_Body[", "Paul_Clothes[")):
                    c["MeshRenderer"]["visible"] = False
                if e["name"] == "Flashlight" and body:          # flashlight.luau's pose (paul_rig.luau)
                    c["Transform"]["position"] = torch_pose(BODY_SHOTS[n][4])
                    c["Transform"]["rotation"] = quat(0, BODY_SHOTS[n][4])
                if a.torch and e["name"] == "Torch Beam":
                    c["Light"]["intensity"] = 0.9 * (0.25 + 0.75 * 0.62 ** 3)
                if "Animator" in c and body and len(BODY_SHOTS[n]) > 5 and e["name"] in ("Paul Rig", "Paul FP Rig"):
                    c["Animator"]["controller"] = None
                    c["Animator"]["clip"] = BODY_SHOTS[n][5]
                if e["name"] == "Paul FP Body" and body and len(BODY_SHOTS[n]) > 6:   # paul_rig.luau Rig.fp_back
                    k = min(1, max(0, (1.68 - BODY_SHOTS[n][6]) / (1.68 - 1.08)))
                    d = min(1, max(0, (-BODY_SHOTS[n][4] - 20) / 50))
                    c["Transform"]["position"][2] += k * (0.065 + 0.055 * d * d * (3 - 2 * d))
                if e["name"] == "Paul's Eyes" and body:
                    c["Transform"]["rotation"] = quat(0, BODY_SHOTS[n][4])
                    if len(BODY_SHOTS[n]) > 6:
                        c["Transform"]["position"][1] = BODY_SHOTS[n][6]
                elif e["name"] == "Paul's Eyes":
                    x, y, z, yaw, pitch = SHOTS[n]
                    e.pop("parent", None)
                    c["Transform"]["position"] = [x, y, z]
                    c["Transform"]["rotation"] = quat(yaw, pitch)
                keep.append(e)
            s["entities"] = keep
            scene_p.write_text(json.dumps(s))
            png = os.path.join(a.out, f"{n}.png")
            r = subprocess.run([a.victus, "run", str(game), "--frames", str(a.frames), "--screenshot", png,
                                "--width", w, "--height", h, "--sync-assets", "--no-hot-reload"]
                               + (["--quality", a.quality] if a.quality else [])
                               + (["--render-report", png[:-4] + ".json"] if a.report else []),
                               capture_output=True, text=True, env=dict(os.environ, VICTUS_NO_AUDIO="1"))
            print(f"{n:12s} {'ok' if os.path.exists(png) else 'FAILED ' + r.stderr[-300:]}")


if __name__ == "__main__":
    main()
