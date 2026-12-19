#!/usr/bin/env python3
"""Animation wiring, headless (D-97, D-98).

    python3 tools/check_anim.py [--victus PATH]

1. Mary breathes with a blend shape: "Mary Skin", "Mary Gown", "Mary Quilt" and "Mary Sheet" each
   take the "Breath" weight, and during a breath it rises above zero (scripts/mary.luau).
2. Paul's directional locomotion (anim/paul.vanim blend2d on vx/vz): with W, S, A or D held, the
   heaviest clip on "Paul Rig" is Walk, Walk_Back, Walk_Left or Walk_Right.
Boot screen and opening are skipped. Exit 1 on a failure.
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile, uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PROBE = r'''
local P = {}
function P:start() self.f = 0; self.peak = 0; self.ok = {} end
function P:update(dt)
    self.f += 1
    if self.f == 5 then
        for _, n in { "Mary Skin", "Mary Gown", "Mary Quilt", "Mary Sheet" } do
            local e = scene.find(n)
            table.insert(self.ok, n .. "=" .. tostring(e ~= nil and e:morph_weight("Breath") ~= nil))
        end
    end
    local sk = scene.find("Mary Skin")
    if sk then self.peak = math.max(self.peak, sk:morph_weight("Breath") or 0) end
    local r = scene.find("Paul Rig")
    local best, bw = "none", -1
    if r then
        local c = r:anim_controller()
        for _, w in c.weights or {} do if w.weight > bw then best, bw = w.clip, w.weight end end
    end
    -- The strongest moving clip seen in the run (he may walk into furniture and stop before the end).
    if best ~= "Idle" and best ~= "none" and bw > (self.mw or 0) then self.mclip, self.mw = best, bw end
    if self.mclip then best, bw = self.mclip, self.mw end
    local S = require("scripts/state")
    local pz = if S.paul and S.paul.valid then S.paul.position.z else 0
    local dbg = if r then string.format("vz=%s,sp=%s,st=%s,z=%.2f", tostring(r:anim_param("vz")), tostring(r:anim_param("speed")), tostring(r:anim_controller().state), pz) else "norig"
    self.entity.name = string.format("PROBE|%s|peak=%.3f|clip=%s|w=%.2f|dbg=%s", table.concat(self.ok, "|"), self.peak, best, bw, dbg)
end
return P
'''


def run(victus, hold, frames):
    with tempfile.TemporaryDirectory() as td:
        proj = Path(td) / "game"
        shutil.copytree(ROOT / "game", proj, ignore=shutil.ignore_patterns(".victus", "build"))
        (proj / "assets/scripts/animprobe.luau").write_text(PROBE)
        op = proj / "assets/scripts/opening.luau"
        op.write_text(op.read_text().replace("Opening.disabled", "true"))
        boot = proj / "assets/scripts/boot.luau"
        boot.write_text(boot.read_text().replace("Boot.disabled = false", "Boot.disabled = true", 1))
        sp = proj / "scenes/house.vscene"
        s = json.loads(sp.read_text())
        for e in s["entities"]:
            if e["name"] == "Paul":   # the middle of Paul's room upstairs: room to walk every way
                e["components"]["Transform"]["position"] = [6.0, 0.197 * 14, 2.4]
        s["entities"].append({"uuid": str(uuid.uuid4()), "name": "Probe", "components": {
            "Transform": {"position": [0, 0, 0], "rotation": [0, 0, 0, 1], "scale": [1, 1, 1]},
            "Script": {"script": "scripts/animprobe.luau", "enabled": True, "properties": {}}}})
        sp.write_text(json.dumps(s))
        subprocess.run([victus, "import", str(proj)], check=True, stdout=subprocess.DEVNULL)
        out = Path(td) / "o.vscene"
        cmd = [victus, "simulate", str(proj), "--frames", str(frames), "--save", str(out)]
        if hold:
            cmd += ["--hold", hold]
        r = subprocess.run(cmd, capture_output=True, text=True, env=dict(os.environ, VICTUS_NO_AUDIO="1"))
        errs = re.search(r"(\d+) script errors", r.stdout)
        name = next(e["name"] for e in json.loads(out.read_text())["entities"] if e["name"].startswith("PROBE|"))
        return (int(errs.group(1)) if errs else -1), dict(kv.split("=", 1) for kv in name[6:].split("|")), r.stdout[-800:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--victus", default=os.environ.get("VICTUS", shutil.which("victus") or "victus"))
    a = ap.parse_args()
    bad = 0
    errs, f, log = run(a.victus, None, 420) if not os.environ.get("SKIP_BREATH") else (0, {}, "")
    for n in () if os.environ.get("SKIP_BREATH") else ("Mary Skin", "Mary Gown", "Mary Quilt", "Mary Sheet"):
        ok = f.get(n) == "true"
        bad += not ok
        print(f"{'PASS' if ok else 'FAIL'} breath: {n} has the Breath target")
    ok = errs == 0 and float(f.get("peak", 1)) > 0.2
    bad += not ok
    if f: print(f"{'PASS' if ok else 'FAIL'} breath: weight peaks at {f['peak']} over 7 s ({errs} script errors)")
    for key, want in [k for k in (("W", "Walk"), ("S", "Walk_Back"), ("A", "Walk_Left"), ("D", "Walk_Right")) if k[0] in os.environ.get("KEYS", "WSAD")]:
        errs, f, log = run(a.victus, key, 90)
        ok = errs == 0 and f["clip"] == want
        bad += not ok
        print(f"{'PASS' if ok else 'FAIL'} walk: {key} held plays {f['clip']} (weight {f['w']}), want {want}  [{f.get('dbg')}]")
    if bad:
        print(log)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
