#!/usr/bin/env python3
"""R16-7: Paul's boots stand on what is under them (VICTUS foot placement on both rigs).

    python3 tools/check_feet.py [--victus PATH]

Headless: Paul is placed on the upstairs floor and on the eighth stair tread (facing down), the
opening is skipped, and after three seconds every Foot bone of "Paul FP Rig" and "Paul Rig" must be
7.5 cm (+-3 cm: the ankle above the sole) over the top of the floor or tread straight under it
(crouched, the kneeling back foot may instead stand on its toes: toe joint on the floor, heel up),
and within 30 cm of its body sideways. Crouched, the eyes drop to 1.08 m and, as standing,
stay at least 15 cm from every torso joint of the body they look down at. Exit 1 on a failure.
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile, uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RISER, TREAD, Z0, UP = 0.197, 0.254, 0.9, 0.197 * 14
ANKLE = 0.075

PROBE = r'''
local P = {}
local function find(e, name, out)
    if e.name == name then table.insert(out, e) end
    for _, c in e:children() do find(c, name, out) end
end
function P:update(dt)
    local out = {}
    for _, rn in { "Paul FP Rig", "Paul Rig" } do
        local r = scene.find(rn)
        local f = {}
        find(r, "Foot.L", f); find(r, "Foot.R", f)
        local rp = r.world_position
        for _, e in f do
            local p = e.world_position
            local toe = {}
            find(e, "Toe" .. string.sub(e.name, 5), toe)
            local ty = if toe[1] then toe[1].world_position.y else p.y
            table.insert(out, string.format("%s,%.4f,%.4f,%.4f,%.4f,%.4f", rn, p.x - rp.x, p.y, p.z, p.z - rp.z, ty))
        end
    end
    -- Crouched or not, the camera is never inside his torso: the nearest of these joints.
    local eye = scene.find("Paul's Eyes").world_position
    local near = 9
    local f = {}
    for _, n in { "Spine", "Chest", "Neck", "UpperArm.L", "UpperArm.R" } do find(scene.find("Paul FP Rig"), n, f) end
    for _, e in f do near = math.min(near, vector.magnitude(e.world_position - eye)) end
    table.insert(out, string.format("EYE,%.4f,%.4f,0,0,0", near, eye.y))
    self.entity.name = "PROBE|" .. table.concat(out, ";")
end
return P
'''


def ground(x, z):
    """Top of the floor or stair tread under (x, z) (the stairs: x 3-4, z 0.9-4.2)."""
    if 3.0 < x < 4.0 and Z0 <= z < 4.2:
        return RISER * (int((z - Z0) / TREAD) + 1)
    return UP


def run(victus, pos, crouch=False):
    with tempfile.TemporaryDirectory() as td:
        proj = Path(td) / "game"
        shutil.copytree(ROOT / "game", proj, ignore=shutil.ignore_patterns(".victus", "build"))
        (proj / "assets/scripts/feetprobe.luau").write_text(PROBE)
        op = proj / "assets/scripts/opening.luau"
        op.write_text(op.read_text().replace("Opening.disabled", "true"))
        boot = proj / "assets/scripts/boot.luau"   # nobody is there to press Begin
        boot.write_text(boot.read_text().replace("Boot.disabled = false", "Boot.disabled = true", 1))
        if crouch:   # he presses C once, as a player would (a held key in simulate is not one press)
            pp = proj / "assets/scripts/paul.luau"
            old = 'if free and Controls.pressed("crouch") then'
            src = pp.read_text()
            assert old in src, old
            pp.write_text(src.replace(old, 'if free and (Controls.pressed("crouch") or not self.crouched) then', 1))
        sp = proj / "scenes/house.vscene"
        s = json.loads(sp.read_text())
        for e in s["entities"]:
            if e["name"] == "Paul":
                e["components"]["Transform"]["position"] = list(pos)
                e["components"]["Transform"]["rotation"] = [0, 0, 0, 1]   # facing -z: down the stairs
        s["entities"].append({"uuid": str(uuid.uuid4()), "name": "Probe", "components": {
            "Transform": {"position": [0, 0, 0], "rotation": [0, 0, 0, 1], "scale": [1, 1, 1]},
            "Script": {"script": "scripts/feetprobe.luau", "enabled": True, "properties": {}}}})
        sp.write_text(json.dumps(s))
        subprocess.run([victus, "import", str(proj)], check=True, stdout=subprocess.DEVNULL)
        out = Path(td) / "o.vscene"
        r = subprocess.run([victus, "simulate", str(proj), "--frames", "180", "--save", str(out)],
                           capture_output=True, text=True, env=dict(os.environ, VICTUS_NO_AUDIO="1"))
        errs = re.search(r"(\d+) script errors", r.stdout)
        name = next(e["name"] for e in json.loads(out.read_text())["entities"] if e["name"].startswith("PROBE|"))
        return int(errs.group(1)) if errs else -1, [l.split(",") for l in name[6:].split(";")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--victus", default=os.environ.get("VICTUS", shutil.which("victus") or "victus"))
    a = ap.parse_args()
    bad = 0
    for label, pos, hold in (("floor", (6.0, UP, 2.6), None), ("stairs", (3.5, RISER * 8 + 0.02, Z0 + 7.5 * TREAD), None),
                             ("crouch", (6.0, UP, 2.6), True)):
        errs, feet = run(a.victus, pos, hold)
        bad += errs != 0
        for rig, dx, y, z, dz, ty in feet:
            if rig == "EYE":
                near, eye_h = float(dx), float(y) - pos[1]
                want = 1.08 if hold else 1.68
                ok = near > 0.15 and abs(eye_h - want) < 0.10
                bad += not ok
                print(f"{'PASS' if ok else 'FAIL'} {label:6s} eyes {eye_h:.2f} m up, {near:.2f} m from the nearest torso joint")
                continue
            dx, y, z = float(dx), float(y), float(z)
            g = ground(pos[0] + dx, z)
            ty = float(ty)
            flat = abs(y - g - ANKLE) < 0.03
            # Kneeling (Crouch_Idle), the back foot stands on its toes, heel up: the toe joint is on
            # the floor and the ankle 10-20 cm over it.
            toes = hold and abs(ty - g - 0.03) < 0.03 and 0.08 < y - g < 0.20
            ok = (flat or toes) and abs(dx) < 0.3
            bad += not ok
            how = "on its toes" if toes and not flat else "flat"
            print(f"{'PASS' if ok else 'FAIL'} {label:6s} {rig:12s} foot {y:.3f} over ground {g:.3f} (+{y - g:.3f}) toe +{ty - g:.3f} {how} dx {dx:+.2f}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
