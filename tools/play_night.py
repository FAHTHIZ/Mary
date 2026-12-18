#!/usr/bin/env python3
"""Play the whole night headless, once per ending, and check each one reaches the credits.

    python3 tools/play_night.py [--victus PATH] [--scale 60] [-k PALKO]

For each ending the game is copied to a temp folder and patched for testing only:
Night.time_scale is raised (default 60: the 72-minute night in 72 s of game time), and
Night.resolve_ending is wrapped so that, at 3:10, the state that ending needs is written into
the real game state before the real resolver runs. ENOUGH is set up the way the game does it,
by marking the 2.0 mL dose at 2:30, so Mary dies on her own schedule.

Everything else is the shipping game: the real scene, all 65 scripts, the schedule (phone
dies at 2:23, the fuse at 2:47, the shotgun at 2:52...), the epilogue and the credits. A probe
entity writes what happened into its own name, read back from the saved scene (simulate does
not print script logs). Reported per ending: the ending resolved, whether the credits came,
the scheduled events that fired, the Sweetheart's acts and the house changes they made (an
ending fails if any change had no act: research/08 C11), the posture beats (X02: the probe gives
her a 4 s care task every 20 s from Stage III), script errors, and the wall time.
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile, time, uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SCENARIOS = {
    "ENOUGH":     {"early": "S.mary.enough = true; S.mary.enough_t = S.clock", "late": "S.room = 'marys_room'"},
    "SWEETHEART": {"late": "S.room = 'hall'; S.looking_at_mirror = true; S.gaze = 80"},
    "ALONE":      {"late": "S.room = 'kitchen'; S.holding_hand = false; S.lost_seconds = 0"},
    "VIGIL":      {"late": "S.room = 'marys_room'; S.holding_hand = true; S.looking_at_face = true; S.looking_at_mirror = false; "
                           "S.tenderness = 70; S.gaze = 10; S.lost_seconds = 0; S.mic = true; S.answer = 'SPOKE_NAME'; S.hummed_stage5 = 30"},
    "PALKO":      {"late": "S.room = 'marys_room'; S.holding_hand = true; S.looking_at_face = true; S.looking_at_mirror = false; "
                           "S.tenderness = 70; S.gaze = 10; S.lost_seconds = 0; S.mic = false"},
    "STRANGER":   {"late": "S.room = 'marys_room'; S.holding_hand = false; S.looking_at_face = false; S.looking_at_mirror = false; "
                           "S.tenderness = 20; S.gaze = 10; S.lost_seconds = 0"},
}

WRAP = r'''
-- [play_night.py] testing patch: force the state for {NAME} at 3:10, then resolve for real
local __real_resolve = Night.resolve_ending
Night.resolve_ending = function()
    {LATE}
    S.__probe_ending = __real_resolve()
    return S.__probe_ending
end
'''

PROBE = r'''
local S = require("scripts/state")
local Probe = {}
function Probe:start() self.t = 0; self.early_done = false; self.credits_at = -1; self.errs = 0 end
function Probe:update(dt)
    self.t += dt
    if not self.early_done and S.clock >= S.at(2, 30) then
        self.early_done = true
        {EARLY}
    end
    -- He tends her every 20 s of game time from Stage III (a 4 s care task, posture.luau), so the
    -- posture beat (X02) has its tasks to land in, as a player who keeps caring would give it.
    if not S.over and (S.stage or 0) >= 3 and (S.stage or 0) < 6 and self.t - (self.cared_t or -99) >= 20 then
        self.cared_t = self.t
        local m = scene.find("Mary")
        S.posture = { until_t = time.now() + 4, at = if m and m.valid then m.world_position else nil }
    end
    -- In Stage IV he sits holding her hand between tasks, so her hand can close (X03).
    S.__probe_hold = not S.over and S.stage == 4
    if S.over and self.credits_at < 0 then self.credits_at = self.t end
    local fired = {}
    for k, v in S.fired do if v then table.insert(fired, k) end end
    table.sort(fired)
    self.entity.name = "PROBE|" .. tostring(S.ending or S.__probe_ending or "none") .. "|" .. tostring(S.over == true)
        .. "|" .. string.format("%.1f", self.credits_at) .. "|" .. S.clock_text() .. "|" .. tostring(S.mary.alive)
        .. "|" .. table.concat(fired, ",") .. "|" .. self:backstage()
end
-- research/08 C11: every consequence in the night's log has its act (scripts/acts.luau).
function Probe:backstage()
    local acts, cons, beats, grips = 0, 0, 0, 0
    for _, e in S.events_log do
        if e.id == "act_done" then acts += 1 elseif e.id == "consequence" then cons += 1
        elseif e.id == "posture_beat" then beats += 1 elseif e.id == "grip" then grips += 1 end
    end
    return acts .. "," .. cons .. "," .. #require("scripts/acts").verify(S.events_log) .. "," .. beats .. "," .. grips
end
return Probe
'''


def run(victus, name, sc, scale, frames):
    with tempfile.TemporaryDirectory(prefix="mary_night_") as tmp:
        proj = Path(tmp) / "game"
        shutil.copytree(ROOT / "game", proj, ignore=shutil.ignore_patterns(".victus"))
        night = proj / "assets/scripts/night.luau"
        src = night.read_text()
        src, n = re.subn(r"Night\.time_scale = 1\b", f"Night.time_scale = {scale}", src)
        assert n == 1, "time_scale line not found"
        src = src.replace("\nfunction Night:finish()", WRAP.replace("{NAME}", name).replace("{LATE}", sc.get("late", "")) + "\nfunction Night:finish()", 1)
        night.write_text(src)
        # Nobody is there to press Begin on the pre-night screen (boot.luau).
        boot = proj / "assets/scripts/boot.luau"
        bsrc, n = re.subn(r"Boot\.disabled = false\b", "Boot.disabled = true", boot.read_text())
        assert n == 1, "Boot.disabled line not found"
        boot.write_text(bsrc)
        # The probe's hand on hers (X03): Hold, as the player would press it, at her bedside.
        paul = proj / "assets/scripts/paul.luau"
        psrc = paul.read_text()
        old = 'if hold and (at_mary or S.holding_hand) and S.room == "marys_room" then'
        assert old in psrc, "hand-hold line not found"
        paul.write_text(psrc.replace(old, "if S.__probe_hold or (" + old[3:-5] + ") then", 1))
        (proj / "assets/scripts/probe.luau").write_text(PROBE.replace("{EARLY}", sc.get("early", "")))
        scene_path = proj / "scenes/house.vscene"
        scene = json.loads(scene_path.read_text())
        scene["entities"].append({"uuid": str(uuid.uuid4()), "name": "Probe", "components": {
            "Transform": {"position": [0, 0, 0], "rotation": [0, 0, 0, 1], "scale": [1, 1, 1]},
            "Script": {"script": "scripts/probe.luau", "enabled": True, "properties": {}}}})
        scene_path.write_text(json.dumps(scene))
        subprocess.run([victus, "import", str(proj)], check=True, stdout=subprocess.DEVNULL)
        out = Path(tmp) / "out.vscene"
        t0 = time.time()
        env = dict(os.environ, VICTUS_NO_AUDIO="1")
        r = subprocess.run([victus, "simulate", str(proj), "--frames", str(frames), "--save", str(out),
                            "--saves", str(Path(tmp) / "saves")], capture_output=True, text=True, env=env)
        wall = time.time() - t0
        m = re.search(r"(\d+) script errors", r.stdout)
        errors = int(m.group(1)) if m else -1
        if not out.exists():
            return {"ending": "?", "credits": False, "errors": errors, "wall": wall, "log": r.stdout + r.stderr}
        probe = next((e["name"] for e in json.loads(out.read_text())["entities"] if e["name"].startswith("PROBE|")), None)
        if not probe:
            return {"ending": "?", "credits": False, "errors": errors, "wall": wall, "log": r.stdout + r.stderr}
        _, ending, over, cat, clock, alive, fired, backstage = probe.split("|")
        acts, cons, missing, beats, grips = (int(x) for x in backstage.split(","))
        return {"ending": ending, "credits": over == "true", "credits_at": float(cat), "clock": clock,
                "acts": acts, "consequences": cons, "unacted": missing, "posture_beats": beats, "grips": grips,
                "mary_alive": alive, "fired": fired.split(","), "errors": errors, "wall": wall, "log": r.stdout.strip()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--victus", default=os.environ.get("VICTUS", shutil.which("victus") or
                    str(ROOT.parent / "VICTUS/build/release/bin/victus")))
    ap.add_argument("--scale", type=float, default=60)
    ap.add_argument("--frames", type=int, default=0, help="default: the night plus 120 s of epilogue")
    ap.add_argument("-k", default="")
    a = ap.parse_args()
    frames = a.frames or int((72 * 60 / a.scale + 120) * 60)
    bad = 0
    for name, sc in SCENARIOS.items():
        if a.k and a.k not in name: continue
        r = run(a.victus, name, sc, a.scale, frames)
        ok = r["ending"] == name and r["credits"] and r["errors"] == 0 and r.get("unacted", 1) == 0
        bad += not ok
        print(f"{'PASS' if ok else 'FAIL'} {name:10s} -> {r['ending']:10s} credits={r['credits']} "
              f"at {r.get('credits_at', -1):.0f}s clock={r.get('clock')} mary_alive={r.get('mary_alive')} "
              f"acts={r.get('acts')} changes={r.get('consequences')} unacted={r.get('unacted')} beats={r.get('posture_beats')} grips={r.get('grips')} "
              f"errors={r['errors']} wall={r['wall']:.0f}s")
        if not ok or os.environ.get("VERBOSE"):
            print("   fired:", ",".join(r.get("fired", [])))
            print("  ", r["log"][-1500:])
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
