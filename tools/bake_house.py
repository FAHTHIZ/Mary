#!/usr/bin/env python3
"""Bake the house's bounce light (VICTUS lightmaps, ADR-0122/0125) for one or more lamp states.

    python3 tools/bake_house.py [--victus PATH] [--state NAME ...] [--samples N] [--density D]

VICTUS has no real-time bounce: without a bake, a lamp lights only what it sees directly and every
other surface falls to the flat ambient, which is the single biggest reason the rooms read as a
game (research/12 §3, §4). The bake stores sky light and every bounce of the house lamps (not
their direct light, which stays real-time with its shadows) and SH9 probes for Mary, Paul, the
doors and the props.

Two corrections are made in a temporary copy of the game before baking; the shipping scene and
materials are not changed:

1. The baker reads a `.vmat` as its constant base colour, which for the scanned house materials is
   a tint relative to the scan (PRODUCTION_BIBLE §4.3, usually white). Each `.vmat` with an albedo
   texture gets base colour x the texture's mean linear colour, so plaster bounces like plaster.
2. The lamps are set to the state being baked (Bounce.STATES in scripts/bounce.luau): on at their
   lumens, or off. The stand-in bounce lights are switched off.

The lamps change during the night (switches, the fuse), so there is one bake per state and
`scripts/bounce.luau` switches the Environment's lightmap to the bake that matches the lamps.
Output: game/lighting/<state>.vlightmap.
"""
import argparse, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GAME = ROOT / "game"
LUMEN_TO_INTENSITY = 0.015   # lamp.luau: 800 lm -> 12

# Lights that only stand in for bounce (build_house.py): not baked, the bake replaces them.
STAND_INS = ["Paul's Room Door Spill"]
BOUNCE = GAME / "assets" / "scripts" / "bounce.luau"


def states():
    """Bounce.STATES from scripts/bounce.luau: {name: set of lamp names}."""
    import re
    src = BOUNCE.read_text()
    out = {}
    for m in re.finditer(r'\{ name = "(\w+)", lamps = \{([^}]*)\} \}', src):
        out[m.group(1)] = set(re.findall(r'"([^"]+)"', m.group(2)))
    assert out, "no Bounce.STATES in " + str(BOUNCE)
    return out


def mean_linear(path):
    from PIL import Image
    im = Image.open(path).convert("RGB").resize((64, 64))
    px = list(im.get_flattened_data()) if hasattr(im, "get_flattened_data") else list(im.getdata())
    def lin(c):
        c /= 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    n = len(px)
    return [sum(lin(p[i]) for p in px) / n for i in range(3)]


def uuid_paths(game):
    out = {}
    for meta in game.rglob("*.meta"):
        try:
            u = json.loads(meta.read_text()).get("uuid")
        except Exception:
            continue
        if u:
            out[u] = meta.with_suffix("")
    return out


def correct_materials(game):
    paths = uuid_paths(game)
    n = 0
    for vm in game.rglob("*.vmat"):
        m = json.loads(vm.read_text())
        tex = m.get("base_color_texture")
        if not tex or tex not in paths or not paths[tex].exists():
            continue
        mean = mean_linear(paths[tex])
        bc = m.get("base_color", [1, 1, 1, 1])
        m["base_color"] = [bc[i] * mean[i] for i in range(3)] + [bc[3] if len(bc) > 3 else 1]
        vm.write_text(json.dumps(m, indent=2))
        n += 1
    return n


def set_lamps(scene, on):
    lumens = {}
    for e in scene["entities"]:
        s = e["components"].get("Script", {})
        if s.get("script") == "scripts/lamp.luau":
            lumens[e["name"]] = s.get("properties", {}).get("lumens", 800)
    by_name = {e["name"]: e for e in scene["entities"]}
    for n in on:
        assert n in lumens, f"bounce.luau names '{n}', which is not a lamp"
    for n in lumens:   # a shaded lamp's Downlight follows its switch
        L = by_name[n]["components"]["Light"]
        lit = n in on or n.replace(" Downlight", "") in on
        L["intensity"] = lumens[n] * LUMEN_TO_INTENSITY if lit else 0
    for n in STAND_INS:
        by_name[n]["components"]["Light"]["intensity"] = 0


def bake(victus, state, samples, density, bounces, keep):
    with tempfile.TemporaryDirectory() as t:
        g = Path(t) / "game"
        shutil.copytree(GAME, g, ignore=shutil.ignore_patterns(".victus", "lighting"))
        print(f"{state}: corrected {correct_materials(g)} materials")
        sp = g / "scenes" / "house.vscene"
        scene = json.loads(sp.read_text())
        set_lamps(scene, states()[state])
        sp.write_text(json.dumps(scene))
        subprocess.run([victus, "import", str(g)], check=True, stdout=subprocess.DEVNULL)
        out = f"lighting/{state}.vlightmap"
        r = subprocess.run([victus, "bake-lighting", str(g), "--out", out, "--samples", str(samples),
                            "--density", str(density), "--bounces", str(bounces)],
                           capture_output=True, text=True)
        print(r.stdout[-3000:], r.stderr[-3000:])
        if r.returncode != 0:
            sys.exit(r.returncode)
        dst = GAME / "lighting"
        dst.mkdir(exist_ok=True)
        shutil.copy(g / out, dst / f"{state}.vlightmap")
        if keep:
            shutil.copytree(g, keep, dirs_exist_ok=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--victus", default=os.path.expanduser("~/workspace/VICTUS/build/rel/bin/victus"))
    ap.add_argument("--state", action="append")
    ap.add_argument("--samples", type=int, default=128)
    ap.add_argument("--density", type=float, default=8)
    ap.add_argument("--bounces", type=int, default=3)
    ap.add_argument("--keep", help="also keep the corrected temporary game here (debugging)")
    a = ap.parse_args()
    for s in a.state or list(states()):
        bake(a.victus, s, a.samples, a.density, a.bounces, a.keep)


if __name__ == "__main__":
    main()
