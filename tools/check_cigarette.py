#!/usr/bin/env python3
"""The cigarette on the back porch, headless (GAME_DESIGN 4.1; scripts/marlboros.luau).

    python3 tools/check_cigarette.py [--victus PATH]

Two runs, boot screen and opening skipped:
1. Steps: Paul starts in the back yard facing the house and walks (W held) up the two stoop steps.
   He must reach the stoop deck in the "back_porch" room with his feet at floor height (0 m),
   and walk on through the open back door into the kitchen.
2. Smoke: Paul stands on the stoop. The probe shortens the cigarette to 3 s, interacts with the
   pack (it must vanish into his pocket), then with the stoop rail (it must light: the ember on,
   "cigarette" fired). After it burns down Nerve must have risen by the full +25 less the cold,
   and "cigarette_finished" must be in the log. Exit 1 on a failure.
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile, uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PROBE = r'''
local S = require("scripts/state")
local C = require("scripts/cigarette")
local P = {}
function P:start() self.f = 0; self.out = {} end
function P:update(dt)
    self.f += 1
    local paul = S.paul
    if self.f == 20 then C.LENGTH = 3 end
    if self.f == 30 and P.SMOKE then
        S.nerve = 40; S.fatigue_ceiling = 100
        events.emit("interact", { name = "Marlboro Pack", tags = {}, clock = S.clock })
    end
    if self.f == 32 and P.SMOKE then
        local pk = scene.find("Marlboro Pack")
        table.insert(self.out, "pocketed=" .. tostring(S.has_cigarettes) .. ",tag=" .. tostring(pk:has_tag("interactable")))
        self.n0 = S.nerve
        events.emit("interact", { name = "Back Stoop Rail", tags = {}, clock = S.clock })
    end
    if self.f == 60 and P.SMOKE then
        local l = scene.find("Cigarette Ember"):get("Light")
        table.insert(self.out, string.format("lit=%s,ember=%.4f", tostring(S.fired.cigarette ~= nil), l.intensity))
    end
    if S.room == "back_porch" and paul and paul.valid and not self.seen and paul.position.z < 11.0 then
        self.seen = true
        table.insert(self.out, string.format("deck_y=%.3f", paul.position.y))
    end
    local done = S.fired and S.fired.cigarette_finished ~= nil
    local p = if paul and paul.valid then paul.position else vector.create(0, 0, 0)
    self.entity.name = string.format("PROBE|room=%s|y=%.3f|z=%.3f|dn=%.2f|fin=%s|%s", tostring(S.room), p.y, p.z,
        (S.nerve - (self.n0 or S.nerve)), tostring(done), table.concat(self.out, "|"))
end
return P
'''


def run(victus, pos, smoke, frames, hold=None):
    with tempfile.TemporaryDirectory() as td:
        proj = Path(td) / "game"
        shutil.copytree(ROOT / "game", proj, ignore=shutil.ignore_patterns(".victus", "build"))
        (proj / "assets/scripts/cigprobe.luau").write_text(PROBE.replace("local P = {}", "local P = {}\nP.SMOKE = %s" % ("true" if smoke else "false")))
        op = proj / "assets/scripts/opening.luau"
        op.write_text(op.read_text().replace("Opening.disabled", "true"))
        boot = proj / "assets/scripts/boot.luau"
        boot.write_text(boot.read_text().replace("Boot.disabled = false", "Boot.disabled = true", 1))
        sp = proj / "scenes/house.vscene"
        s = json.loads(sp.read_text())
        for e in s["entities"]:
            if e["name"] == "Paul":
                e["components"]["Transform"]["position"] = list(pos)
                e["components"]["Transform"]["rotation"] = [0, 0, 0, 1]   # facing -z: toward the house
        s["entities"].append({"uuid": str(uuid.uuid4()), "name": "Probe", "components": {
            "Transform": {"position": [0, 0, 0], "rotation": [0, 0, 0, 1], "scale": [1, 1, 1]},
            "Script": {"script": "scripts/cigprobe.luau", "enabled": True, "properties": {}}}})
        sp.write_text(json.dumps(s))
        subprocess.run([victus, "import", str(proj)], check=True, stdout=subprocess.DEVNULL)
        out = Path(td) / "o.vscene"
        cmd = [victus, "simulate", str(proj), "--frames", str(frames), "--save", str(out)]
        if hold:
            cmd += ["--hold", hold]
        r = subprocess.run(cmd, capture_output=True, text=True, env=dict(os.environ, VICTUS_NO_AUDIO="1"))
        errs = re.search(r"(\d+) script errors", r.stdout)
        name = next(e["name"] for e in json.loads(out.read_text())["entities"] if e["name"].startswith("PROBE|"))
        f = dict(kv.split("=", 1) for part in name[6:].split("|") for kv in part.split(",") if "=" in kv)
        return (int(errs.group(1)) if errs else -1), f, r.stdout[-600:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--victus", default=os.environ.get("VICTUS", shutil.which("victus") or "victus"))
    a = ap.parse_args()
    bad = 0

    errs, f, log = run(a.victus, (3.7, -0.58, 12.6), False, 300, "W")
    ok = errs == 0 and "deck_y" in f and abs(float(f["deck_y"])) < 0.08 and f["room"] == "kitchen"
    bad += not ok
    print(f"{'PASS' if ok else 'FAIL'} steps: on the deck at y {f.get('deck_y')}, then room {f['room']} at z {f['z']} ({errs} script errors)")

    errs, f, log = run(a.victus, (3.7, 0.02, 10.7), True, 360)
    checks = [
        ("no script errors", errs == 0),
        ("on the stoop", f.get("room") == "back_porch"),
        ("pack pocketed", f.get("pocketed") == "true" and f.get("tag") == "false"),
        ("lit, ember on", f.get("lit") == "true" and float(f.get("ember", 0)) > 0),
        ("finished", f.get("fin") == "true"),
        ("+25 Nerve less the cold", 22 <= float(f.get("dn", 0)) <= 25.5),
    ]
    for label, ok in checks:
        bad += not ok
        print(f"{'PASS' if ok else 'FAIL'} smoke: {label}  {f}" if not ok else f"PASS smoke: {label}")
    if bad:
        print(log)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
