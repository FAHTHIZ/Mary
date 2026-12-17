#!/usr/bin/env python3
"""Run the Luau unit tests in tests/luau/ inside the real game project with VICTUS.

Each tests/luau/test_*.luau returns a table of functions (name -> fn). The runner copies the
game to a temporary folder, adds the tests under assets/scripts/tests/, a one-entity scene that
runs them, and calls `victus simulate`. Results come back through the saved scene (the runner
entity's name), because simulate does not print script logs.

    python3 tools/test_luau.py [--victus PATH] [-k substring]
"""
import argparse, json, os, shutil, subprocess, sys, tempfile, uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

RUNNER = r'''
local list = {LIST}
local Run = {}
function Run:start()
    local passed, failed, lines = 0, 0, {}
    for _, mod in list do
        local ok, suite = pcall(require, "scripts/tests/" .. mod)
        if not ok then
            failed += 1
            table.insert(lines, tostring(mod) .. ": load: " .. tostring(suite))
        else
            local names = {}
            for name, fn in suite do
                if type(fn) == "function" and string.sub(name, 1, 2) ~= "__" then table.insert(names, name) end
            end
            table.sort(names)
            for _, name in names do
                local ok2, err = pcall(suite[name])
                if ok2 then passed += 1 else
                    failed += 1
                    table.insert(lines, mod .. "." .. name .. ": " .. tostring(err))
                end
            end
        end
    end
    self.entity.name = "RESULT " .. passed .. " " .. failed .. "\n" .. table.concat(lines, "\n")
end
return Run
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--victus", default=os.environ.get("VICTUS", shutil.which("victus") or
                    str(ROOT.parent / "VICTUS/build/dev/bin/victus")))
    ap.add_argument("-k", default="", help="only test files whose name contains this")
    a = ap.parse_args()
    tests = sorted(p for p in (ROOT / "tests/luau").glob("test_*.luau") if a.k in p.name)
    if not tests:
        print("no tests"); return 1
    with tempfile.TemporaryDirectory(prefix="mary_luau_") as tmp:
        proj = Path(tmp) / "game"
        shutil.copytree(ROOT / "game", proj, ignore=shutil.ignore_patterns(".victus"))
        tdir = proj / "assets/scripts/tests"
        tdir.mkdir(parents=True)
        for t in tests:
            shutil.copy(t, tdir / t.name)
        (tdir / "run.luau").write_text(RUNNER.replace("{LIST}", "{" + ", ".join(f'"{t.stem}"' for t in tests) + "}"))
        scene = {"format": "victus.scene", "version": 1, "name": "Luau tests", "entities": [{
            "uuid": str(uuid.uuid4()), "name": "Runner", "components": {
                "Transform": {"position": [0, 0, 0], "rotation": [0, 0, 0, 1], "scale": [1, 1, 1]},
                "Script": {"script": "scripts/tests/run.luau", "enabled": True, "properties": {}}}}]}
        (proj / "scenes/luau_tests.vscene").write_text(json.dumps(scene, indent=1))
        out = Path(tmp) / "out.vscene"
        subprocess.run([a.victus, "import", str(proj)], check=True, stdout=subprocess.DEVNULL)
        r = subprocess.run([a.victus, "simulate", str(proj), "--scene", "scenes/luau_tests.vscene", "--frames", "2",
                            "--save", str(out), "--saves", str(Path(tmp) / "saves")], capture_output=True, text=True)
        print(r.stdout.strip())
        if r.returncode != 0 or not out.exists():
            print(r.stderr); return 1
        name = next(e["name"] for e in json.loads(out.read_text())["entities"] if e["name"].startswith(("RESULT", "Runner")))
        if not name.startswith("RESULT"):
            print("the runner did not finish (script error?)"); print(r.stderr); return 1
        head, *lines = name.split("\n")
        _, passed, failed = head.split()
        for line in lines:
            if line.strip():
                print("FAIL", line)
        print(f"{passed} passed, {failed} failed ({len(tests)} files)")
        return 0 if failed == "0" else 1


if __name__ == "__main__":
    sys.exit(main())
